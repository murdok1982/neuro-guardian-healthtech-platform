import asyncio
import json
import logging
import time
import uuid as uuid_lib

import jwt
from fastapi import WebSocket, WebSocketDisconnect

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.geo import haversine_meters
from app.core.push_notifications import notify_geofence_alert
from app.core.redis_client import add_geolocation, set_patient_location
from app.models import Patient

logger = logging.getLogger("neuroguardian.ws")

_last_geofence_alert: dict[str, float] = {}


async def websocket_location(websocket: WebSocket, patient_id: str):
    await websocket.accept()

    try:
        uuid_lib.UUID(patient_id)
    except ValueError:
        await websocket.close(code=4004)
        return

    try:
        auth_raw = await asyncio.wait_for(websocket.receive_text(), timeout=5.0)
        auth_data = json.loads(auth_raw)
        token = auth_data.get("token", "")
    except asyncio.TimeoutError:
        await websocket.close(code=4001)
        return
    except json.JSONDecodeError:
        await websocket.close(code=4001)
        return

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
            options={"verify_exp": True},
        )
        user_email: str = payload.get("sub")
        user_id: str = payload.get("id")
        if not user_email or not user_id:
            await websocket.close(code=4001)
            return
    except jwt.InvalidTokenError:
        await websocket.close(code=4001)
        return

    caregiver_device_token: str | None = None
    home_lat: float | None = None
    home_lng: float | None = None
    safe_radius: int = 500
    with SessionLocal() as db:
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        if patient is None:
            await websocket.close(code=4004)
            return
        if str(patient.caregiver_id) != str(user_id):
            await websocket.close(code=4003)
            return
        home_lat = patient.home_lat
        home_lng = patient.home_lng
        safe_radius = patient.safe_radius_meters or 500
        caregiver_device_token = getattr(patient.caregiver, "device_token", None)

    await websocket.send_text(json.dumps({"status": "auth_ok"}))
    logger.info("WebSocket autenticado correctamente")

    last_msg_time = 0.0
    try:
        while True:
            raw = await websocket.receive_text()

            if len(raw) > 1024:
                await websocket.send_text(
                    json.dumps({"status": "error", "detail": "payload_too_large"})
                )
                continue

            now = time.monotonic()
            if now - last_msg_time < 1.0:
                await websocket.send_text(
                    json.dumps({"status": "error", "detail": "rate_limit"})
                )
                continue
            last_msg_time = now

            try:
                data = json.loads(raw)
                lat: float = float(data["lat"])
                lng: float = float(data["lng"])
            except (json.JSONDecodeError, KeyError, ValueError):
                await websocket.send_text(
                    json.dumps({"status": "error", "detail": "payload_invalido"})
                )
                continue

            try:
                await add_geolocation(patient_id, lat, lng)
            except Exception:
                logger.error(
                    "Redis fallo al guardar ubicacion paciente=%s", patient_id
                )
                await websocket.send_text(
                    json.dumps({"status": "error", "detail": "storage_failure"})
                )
                continue

            geo_status = "DENTRO"
            if home_lat is not None and home_lng is not None:
                distance = haversine_meters(home_lat, home_lng, lat, lng)
                if distance > safe_radius:
                    geo_status = "FUERA"
                    now_ts = time.time()
                    last_alert = _last_geofence_alert.get(patient_id, 0.0)
                    if now_ts - last_alert < 300:
                        still_outside = " (debounced)"
                    else:
                        still_outside = ""
                        _last_geofence_alert[patient_id] = now_ts
                    logger.warning(
                        "ALERTA geocerca activada para paciente_id=%s%s",
                        patient_id[:8], still_outside,
                    )
                    if caregiver_device_token and not still_outside:
                        task = asyncio.create_task(
                            notify_geofence_alert(caregiver_device_token, patient_id)
                        )
                        task.add_done_callback(
                            lambda t: logger.exception(
                                "Geofence notification failed",
                                exc_info=t.exception(),
                            ) if t.cancelled() is False and t.exception() is not None else None
                        )

            await websocket.send_text(
                json.dumps({"status": "ok", "patient_id": patient_id, "geo": geo_status})
            )
    except WebSocketDisconnect:
        logger.info("WebSocket desconectado")
    except Exception as exc:
        logger.error("Error en WebSocket: tipo=%s", type(exc).__name__)

import asyncio
import logging
import os
from typing import Optional

logger = logging.getLogger(__name__)

_fcm_initialized = False


def _ensure_fcm_initialized() -> bool:
    global _fcm_initialized
    if _fcm_initialized:
        return True
    creds_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if not creds_path:
        logger.warning(
            "FCM no configurado: GOOGLE_APPLICATION_CREDENTIALS no definida"
        )
        return False
    if not os.path.exists(creds_path):
        logger.warning(
            "FCM no configurado: archivo de credenciales no existe: %s", creds_path
        )
        return False
    try:
        import firebase_admin
        from firebase_admin import credentials

        if not firebase_admin._apps:
            cred = credentials.Certificate(creds_path)
            firebase_admin.initialize_app(cred)
        _fcm_initialized = True
        return True
    except ImportError:
        logger.error(
            "FCM: firebase-admin no está instalado"
        )
        return False
    except FileNotFoundError:
        logger.error(
            "FCM: archivo de credenciales no encontrado: %s", creds_path
        )
        return False
    except ValueError as exc:
        logger.error(
            "FCM: archivo de credenciales invalido: %s", exc
        )
        return False
    except Exception as exc:
        logger.error(
            "Error inicializando Firebase Admin: tipo=%s detalle=%s",
            type(exc).__name__, exc,
        )
        return False


async def send_push_notification(
    device_token: str,
    title: str,
    body: str,
    data: Optional[dict] = None,
) -> bool:
    if not _ensure_fcm_initialized():
        return False
    try:
        from firebase_admin import messaging

        msg = messaging.Message(
            notification=messaging.Notification(title=title, body=body),
            data={k: str(v) for k, v in (data or {}).items()},
            token=device_token,
        )
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, messaging.send, msg)
        return True
    except ImportError:
        logger.error("FCM: firebase_admin.messaging no disponible")
        return False
    except Exception as exc:
        logger.error(
            "Error enviando push notification: tipo=%s detalle=%s",
            type(exc).__name__, exc,
        )
        return False


async def notify_geofence_alert(
    caregiver_device_token: str, patient_id: str
) -> None:
    await send_push_notification(
        device_token=caregiver_device_token,
        title="Alerta de ubicacion",
        body="Tu familiar puede haberse alejado del area segura",
        data={"type": "geofence_alert", "patient_id": patient_id},
    )


async def notify_medication_reminder(patient_device_token: str) -> None:
    await send_push_notification(
        device_token=patient_device_token,
        title="Hora de tu medicacion",
        body="Recuerda tomar tu medicacion",
        data={"type": "medication_reminder"},
    )


async def notify_sos(
    caregiver_device_token: str, patient_id: str
) -> None:
    await send_push_notification(
        device_token=caregiver_device_token,
        title="SOS activado",
        body="Tu familiar ha solicitado ayuda urgente",
        data={"type": "sos", "patient_id": patient_id, "priority": "high"},
    )

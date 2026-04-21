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
    if not creds_path or not os.path.exists(creds_path):
        logger.warning(
            "FCM no configurado: GOOGLE_APPLICATION_CREDENTIALS no definida o archivo no existe"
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
    except Exception as exc:
        logger.error(
            "Error inicializando Firebase Admin: tipo=%s", type(exc).__name__
        )
        return False


async def send_push_notification(
    device_token: str,
    title: str,
    body: str,
    data: Optional[dict] = None,
) -> bool:
    """
    Envía notificación push via FCM.
    Returns True si se envió correctamente, False si falló o FCM no está configurado.

    PRIVACIDAD: no loguear device_token ni datos del paciente (PHI).
    """
    if not _ensure_fcm_initialized():
        return False
    try:
        from firebase_admin import messaging

        msg = messaging.Message(
            notification=messaging.Notification(title=title, body=body),
            data={k: str(v) for k, v in (data or {}).items()},
            token=device_token,
        )
        # firebase_admin.messaging.send es síncrono — ejecutar en threadpool
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, messaging.send, msg)
        return True
    except Exception as exc:
        logger.error(
            "Error enviando push notification: tipo=%s", type(exc).__name__
        )
        return False


async def notify_geofence_alert(
    caregiver_device_token: str, patient_id: str
) -> None:
    """Notifica al cuidador que el paciente puede haber salido del área segura."""
    await send_push_notification(
        device_token=caregiver_device_token,
        title="Alerta de ubicacion",
        body="Tu familiar puede haberse alejado del area segura",
        data={"type": "geofence_alert", "patient_id": patient_id},
    )


async def notify_medication_reminder(patient_device_token: str) -> None:
    """
    Recuerda al paciente que tome su medicación.
    El nombre del medicamento no se incluye en el body por privacidad (PHI).
    """
    await send_push_notification(
        device_token=patient_device_token,
        title="Hora de tu medicacion",
        body="Recuerda tomar tu medicacion",
        data={"type": "medication_reminder"},
    )


async def notify_sos(
    caregiver_device_token: str, patient_id: str
) -> None:
    """Notifica al cuidador que el paciente activó SOS."""
    await send_push_notification(
        device_token=caregiver_device_token,
        title="SOS activado",
        body="Tu familiar ha solicitado ayuda urgente",
        data={"type": "sos", "patient_id": patient_id, "priority": "high"},
    )

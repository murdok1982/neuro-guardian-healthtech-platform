import json
import logging
from typing import Optional

import redis.asyncio as aioredis

from app.core.config import settings

logger = logging.getLogger(__name__)

_redis_instance: Optional[aioredis.Redis] = None

_LOCATION_TTL_SECONDS = 300  # 5 minutos — dato efímero, no persistir


def _location_key(patient_id: str) -> str:
    return f"location:{patient_id}"


async def get_redis() -> aioredis.Redis:
    """Devuelve el singleton de conexión Redis (asyncio)."""
    global _redis_instance
    if _redis_instance is None:
        _redis_instance = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
    return _redis_instance


async def set_patient_location(patient_id: str, lat: float, lng: float) -> None:
    """
    Persiste la ubicación del paciente en Redis con TTL de 5 min.
    Las coordenadas reales nunca se loguean (HIPAA/GDPR).
    """
    client = await get_redis()
    payload = json.dumps({"lat": lat, "lng": lng})
    await client.setex(_location_key(patient_id), _LOCATION_TTL_SECONDS, payload)
    logger.info("Ubicación actualizada en Redis: paciente=%s ttl=%ds", patient_id, _LOCATION_TTL_SECONDS)


async def get_patient_location(patient_id: str) -> Optional[dict]:
    """
    Recupera la última ubicación del paciente desde Redis.
    Devuelve dict con keys 'lat' y 'lng', o None si no existe / expiró.
    """
    client = await get_redis()
    raw = await client.get(_location_key(patient_id))
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, ValueError):
        logger.error("Redis: payload de ubicación corrupto para paciente=%s", patient_id)
        return None

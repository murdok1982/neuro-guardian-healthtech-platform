import json
import logging
from typing import List, Optional, Tuple

import redis.asyncio as aioredis

from app.core.circuit_breaker import CircuitBreaker, CircuitBreakerOpenError
from app.core.config import settings

logger = logging.getLogger(__name__)


class GeofenceCheckError(Exception):
    pass


_redis_instance: Optional[aioredis.Redis] = None
_redis_cb = CircuitBreaker(name="redis", failure_threshold=3, recovery_timeout=15.0)

LOCATION_GEO_KEY = "patient_locations"


def _location_key(patient_id: str) -> str:
    return f"location:{patient_id}"


async def get_redis() -> aioredis.Redis:
    global _redis_instance
    if _redis_instance is None:
        try:
            _redis_instance = aioredis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
            )
        except Exception as exc:
            logger.error("Error creando conexion Redis: tipo=%s", type(exc).__name__)
            raise
    return _redis_instance


async def add_geolocation(patient_id: str, lat: float, lng: float) -> None:
    try:
        client = await get_redis()
        await _redis_cb.call_async(
            client.geoadd, LOCATION_GEO_KEY, lng, lat, patient_id
        )
        await _redis_cb.call_async(
            client.expire, LOCATION_GEO_KEY, settings.LOCATION_TTL_SECONDS
        )
    except CircuitBreakerOpenError:
        logger.warning("Redis circuit breaker OPEN, usando fallback setex")
        await set_patient_location(patient_id, lat, lng)
    except Exception as exc:
        logger.error(
            "Error en add_geolocation Redis: tipo=%s",
            type(exc).__name__,
        )
        raise


async def check_geofence(
    patient_id: str,
    home_lat: float,
    home_lng: float,
    safe_radius_meters: int,
) -> bool:
    try:
        client = await get_redis()
        distance = await _redis_cb.call_async(
            client.geodist, LOCATION_GEO_KEY, patient_id, "home", "m"
        )
        if distance is None:
            return True
        return float(distance) <= safe_radius_meters
    except (CircuitBreakerOpenError, Exception) as exc:
        logger.error(
            "Error en check_geofence Redis: tipo=%s paciente=%s",
            type(exc).__name__, patient_id,
        )
        raise GeofenceCheckError(f"Redis no disponible para geocerca: {exc}") from exc


async def get_nearby_patients(
    lat: float, lng: float, radius_meters: int
) -> List[Tuple[str, float]]:
    try:
        client = await get_redis()
        results = await _redis_cb.call_async(
            client.geosearch,
            LOCATION_GEO_KEY,
            longitude=lng,
            latitude=lat,
            radius=radius_meters,
            unit="m",
            withdist=True,
        )
        return [(r[0], float(r[1])) for r in results] if results else []
    except (CircuitBreakerOpenError, Exception) as exc:
        logger.error(
            "Error en get_nearby_patients Redis: tipo=%s", type(exc).__name__,
        )
        return []


async def set_patient_location(patient_id: str, lat: float, lng: float) -> None:
    try:
        client = await get_redis()
        payload = json.dumps({"lat": lat, "lng": lng})
        await client.setex(
            _location_key(patient_id), settings.LOCATION_TTL_SECONDS, payload
        )
    except Exception as exc:
        logger.error(
            "Error guardando ubicacion en Redis: tipo=%s",
            type(exc).__name__,
        )
        raise


async def get_patient_location(patient_id: str) -> Optional[dict]:
    try:
        client = await get_redis()
        raw = await client.get(_location_key(patient_id))
        if raw is None:
            return None
        try:
            return json.loads(raw)
        except (json.JSONDecodeError, ValueError):
            logger.error("Redis: payload de ubicacion corrupto para paciente=%s", patient_id)
            return None
    except Exception as exc:
        logger.error(
            "Error leyendo ubicacion de Redis: paciente=%s tipo=%s",
            patient_id, type(exc).__name__,
        )
        return None

import asyncio
import json
import logging
import hispan_shield_guardian
import math
import os
import uuid as uuid_lib
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from jose import JWTError, jwt

from app.api import router as api_router
from app.core.config import settings
from app.core.database import engine, Base, SessionLocal
from app.core.limiter import limiter
from app.core.push_notifications import notify_geofence_alert
from app.core.redis_client import set_patient_location
from app.models import Patient

# ---------------------------------------------------------------------------
# Logging estructurado
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("neuroguardian")


# ---------------------------------------------------------------------------
# Lifespan: crear tablas al arrancar (dev). En prod usar Alembic migrations.
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Iniciando NeuroGuardian AI API...")
    if os.getenv("ENVIRONMENT", "development") != "production":
        Base.metadata.create_all(bind=engine)
    yield
    logger.info("Cerrando NeuroGuardian AI API.")


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
app = FastAPI(
    title="NeuroGuardian AI API",
    description="Backend API para la plataforma NeuroGuardian HealthTech",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Rate limiting — limiter importado desde app.core.limiter (módulo compartido)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS — cabeceras explícitas, no wildcard
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
)


@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


app.include_router(api_router, prefix=settings.API_V1_STR)


# ---------------------------------------------------------------------------
# Endpoints base
# ---------------------------------------------------------------------------
@app.get("/", tags=["Root"])
def read_root():
    return {"message": "NeuroGuardian AI API activa", "version": "1.0.0"}


@app.get("/health", tags=["Root"])
def health_check():
    """Health check para Docker/K8s."""
    return {"status": "healthy", "service": settings.PROJECT_NAME}


# ---------------------------------------------------------------------------
# Haversine — distancia en metros entre dos coordenadas GPS
# ---------------------------------------------------------------------------
def _haversine_meters(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Calcula la distancia en metros entre dos puntos usando la fórmula de Haversine."""
    R = 6_371_000  # radio de la Tierra en metros
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


# ---------------------------------------------------------------------------
# WebSocket — ubicación en tiempo real
# Autenticación via primer frame (JSON con {"token": "<JWT>"}),
# no como query param, para evitar exponer el token en logs del servidor.
# ---------------------------------------------------------------------------
@app.websocket("/ws/patient/{patient_id}/location")
async def websocket_location(websocket: WebSocket, patient_id: str):
    # 1. Aceptar conexión antes de cualquier validación (protocolo WS lo requiere)
    await websocket.accept()

    # 2. Validar formato UUID del patient_id
    try:
        uuid_lib.UUID(patient_id)
    except ValueError:
        await websocket.close(code=4004)
        return

    # 3. Esperar frame de autenticación con timeout de 5 segundos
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

    # 4. Validar firma JWT
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_email: str = payload.get("sub")
        user_id: str = payload.get("id")
        if not user_email or not user_id:
            await websocket.close(code=4001)
            return
    except JWTError:
        await websocket.close(code=4001)
        return

    # 5. Verificar ownership: el user_id del JWT debe ser el caregiver_id del paciente
    db = SessionLocal()
    caregiver_device_token: str | None = None
    try:
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        if patient is None:
            await websocket.close(code=4004)
            return
        if str(patient.caregiver_id) != str(user_id):
            await websocket.close(code=4003)
            return
        home_lat: float | None = patient.home_lat
        home_lng: float | None = patient.home_lng
        safe_radius: int = patient.safe_radius_meters or 500
        # device_token del cuidador para notificaciones FCM (puede ser None si no registrado)
        caregiver_device_token = getattr(patient.caregiver, "device_token", None)
    finally:
        db.close()

    # 6. Autenticación OK — notificar al cliente
    await websocket.send_text(json.dumps({"status": "auth_ok"}))
    logger.info("WebSocket autenticado: paciente=%s", patient_id)

    # 7. Loop principal de recepción de ubicaciones
    try:
        while True:
            raw = await websocket.receive_text()

            try:
                data = json.loads(raw)
                lat: float = float(data["lat"])
                lng: float = float(data["lng"])
            except (json.JSONDecodeError, KeyError, ValueError):
                await websocket.send_text('{"status":"error","detail":"payload invalido"}')
                continue

            # Guardar en Redis con TTL 300s — coordenadas nunca se loguean
            await set_patient_location(patient_id, lat, lng)

            # Verificar geocerca
            geo_status = "DENTRO"
            if home_lat is not None and home_lng is not None:
                distance = _haversine_meters(home_lat, home_lng, lat, lng)
                if distance > safe_radius:
                    geo_status = "FUERA"
                    logger.warning(
                        "ALERTA geocerca: paciente=%s estado=%s distancia=%.0fm radio=%dm",
                        patient_id, geo_status, distance, safe_radius,
                    )
                    if caregiver_device_token:
                        asyncio.create_task(
                            notify_geofence_alert(caregiver_device_token, patient_id)
                        )
                else:
                    logger.info("Geocerca OK: paciente=%s estado=%s", patient_id, geo_status)

            await websocket.send_text(
                json.dumps({"status": "ok", "patient_id": patient_id, "geo": geo_status})
            )
    except WebSocketDisconnect:
        logger.info("WebSocket desconectado: paciente=%s", patient_id)
    except Exception as exc:
        logger.error("Error WebSocket paciente=%s tipo=%s", patient_id, type(exc).__name__)

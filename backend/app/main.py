import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from jose import JWTError, jwt

from app.api import router as api_router
from app.core.config import settings
from app.core.database import engine, Base

# ---------------------------------------------------------------------------
# Logging estructurado
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("neuroguardian")

# ---------------------------------------------------------------------------
# Rate Limiter (slowapi)
# ---------------------------------------------------------------------------
limiter = Limiter(key_func=get_remote_address, default_limits=["60/minute"])

# ---------------------------------------------------------------------------
# Lifespan: crear tablas al arrancar (dev). En prod usar Alembic migrations.
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Iniciando NeuroGuardian AI API...")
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

# Rate limiting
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
# WebSocket — ubicación en tiempo real (con autenticación por token en query)
# ---------------------------------------------------------------------------
@app.websocket("/ws/patient/{patient_id}/location")
async def websocket_location(
    websocket: WebSocket,
    patient_id: str,
    token: str = Query(..., description="JWT de acceso"),
):
    # Validar JWT antes de aceptar la conexión
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_email: str = payload.get("sub")
        if not user_email:
            await websocket.close(code=4001)
            return
    except JWTError:
        await websocket.close(code=4001)
        return

    await websocket.accept()
    logger.info("WebSocket conectado: paciente=%s usuario=%s", patient_id, user_email)

    try:
        while True:
            data = await websocket.receive_text()
            # TODO: parsear JSON, actualizar Redis, verificar geocerca y emitir alerta
            logger.info("Ubicación recibida: paciente=%s data=%s", patient_id, data)
            await websocket.send_text(
                f'{{"status":"ok","patient_id":"{patient_id}"}}'
            )
    except WebSocketDisconnect:
        logger.info("WebSocket desconectado: paciente=%s", patient_id)
    except Exception as e:
        logger.error("Error WebSocket paciente=%s: %s", patient_id, e)

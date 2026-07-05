import json
import logging
import re
import uuid
from contextlib import asynccontextmanager
from typing import Any, Dict

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.v1_router import router as api_v1_router
from app.api.v2.router import router as api_v2_router
from app.api.ws import websocket_location
from app.core.config import settings
from app.core.database import engine, Base
from app.core.limiter import limiter
from app.core.metrics import setup_metrics
from app.core.problem_details import ProblemDetail, problem_detail_response, as_problem_detail
from app.core.tracing import setup_tracing

_UUID_PATTERN = re.compile(
    r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}',
    re.IGNORECASE,
)


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: Dict[str, Any] = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for key in (
            "event", "method", "path", "status_code", "environment",
            "correlation_id", "duration_ms", "user_id",
        ):
            if hasattr(record, key):
                payload[key] = getattr(record, key)
        return json.dumps(payload, default=str)


logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))
for handler in logging.getLogger().handlers:
    handler.setFormatter(JsonFormatter())
logger = logging.getLogger("neuroguardian")


def _log_audit_event(request: Request, status_code: int, **extra: Any) -> None:
    if request.url.path.startswith("/api/v1/auth"):
        return
    sanitized_path = _UUID_PATTERN.sub(":id", request.url.path)
    logger.info(
        "audit",
        extra={
            "event": "phi_access",
            "method": request.method,
            "path": sanitized_path,
            "status_code": status_code,
            "environment": settings.ENVIRONMENT,
            "correlation_id": getattr(request.state, "correlation_id", None),
            **extra,
        },
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Iniciando NeuroGuardian AI API...")
    if settings.ENVIRONMENT != "production":
        Base.metadata.create_all(bind=engine)
    yield
    logger.info("Cerrando NeuroGuardian AI API.")


show_docs = settings.ENVIRONMENT != "production"

app = FastAPI(
    title="NeuroGuardian AI API",
    description="Backend API para la plataforma NeuroGuardian HealthTech.\n\n"
    "## Autenticación\n"
    "- **JWT Bearer Token**: acceso estándar con tokens de corta duración\n"
    "- **API Key**: para integraciones máquina-a-máquina (header `X-API-Key`)\n\n"
    "## Versiones\n"
    "- `/api/v1/` — Versión estable actual\n"
    "- `/api/v2/` — Nuevos endpoints con mejoras\n\n"
    "## Formato de Errores (RFC 7807)\n"
    "Todos los errores siguen el formato Problem Details con `type`, `title`, `status`, `detail`, `trace_id`.",
    version=settings.API_VERSION,
    docs_url="/docs" if show_docs else None,
    redoc_url="/redoc" if show_docs else None,
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


@app.exception_handler(ProblemDetail)
async def problem_detail_handler(request: Request, exc: ProblemDetail):
    return problem_detail_response(exc)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    problem = as_problem_detail(exc)
    return problem_detail_response(problem)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["Authorization", "Content-Type", "Accept", "X-API-Key", "X-Correlation-ID"],
)


@app.middleware("http")
async def correlation_id_middleware(request: Request, call_next):
    correlation_id = request.headers.get(
        settings.CORRELATION_ID_HEADER, str(uuid.uuid4())
    )
    request.state.correlation_id = correlation_id
    response = await call_next(request)
    response.headers[settings.CORRELATION_ID_HEADER] = correlation_id
    return response


@app.middleware("http")
async def api_version_header(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-API-Version"] = settings.API_VERSION
    return response


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; font-src 'self'; connect-src 'self'"
    )
    _log_audit_event(request, response.status_code)
    return response


app.include_router(api_v1_router, prefix=settings.API_V1_STR)
app.include_router(api_v2_router, prefix=settings.API_V2_STR)

app.add_api_websocket_route("/ws/patient/{patient_id}/location", websocket_location)

setup_metrics(app)
setup_tracing(app, engine=engine)


@app.get("/", tags=["Root"])
def read_root():
    return {
        "message": "NeuroGuardian AI API activa",
        "version": settings.API_VERSION,
        "docs": "/docs",
    }


@app.get("/health", tags=["Root"])
def health_check():
    return {"status": "healthy", "service": settings.PROJECT_NAME, "version": settings.API_VERSION}

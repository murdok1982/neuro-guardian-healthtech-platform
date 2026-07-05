from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.instrumentation.redis import RedisInstrumentor
from opentelemetry.sdk.resources import SERVICE_NAME, Resource

from app.core.config import settings

def setup_tracing(app, engine=None):
    resource = Resource(attributes={
        SERVICE_NAME: settings.PROJECT_NAME,
        "environment": settings.ENVIRONMENT,
        "service.version": settings.API_VERSION,
    })

    otlp_exporter = OTLPSpanExporter(
        endpoint=f"{settings.JAEGER_URL}/v1/traces" if hasattr(settings, "JAEGER_URL") else "http://jaeger:4318/v1/traces",
    )

    provider = TracerProvider(resource=resource)
    processor = BatchSpanProcessor(otlp_exporter)
    provider.add_span_processor(processor)
    trace.set_tracer_provider(provider)

    FastAPIInstrumentor.instrument_app(
        app,
        tracer_provider=provider,
        excluded_urls="/health,/metrics",
        request_hook=None,
    )

    SQLAlchemyInstrumentor().instrument(
        engine=engine,
        tracer_provider=provider,
    )

    RedisInstrumentor().instrument(
        tracer_provider=provider,
    )

    return provider

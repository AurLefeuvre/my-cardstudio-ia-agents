"""Instrumentation simplifiée pour ADK agents"""

from functools import wraps

from opentelemetry import trace
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.trace import Status, StatusCode

from app.settings import settings


def get_trace_id() -> str:
    """Récupère la trace_id actuelle ou None"""
    span = trace.get_current_span()
    if span and span.get_span_context().is_valid:
        return format(span.get_span_context().trace_id, "032x")
    return None


def setup_telemetry():
    """Configure OpenTelemetry"""
    project_id = settings.google_cloud_project
    service_name = settings.otel_service_name

    resource = Resource(attributes={SERVICE_NAME: service_name})
    provider = TracerProvider(resource=resource)

    # Export vers Google Cloud Trace uniquement si configuré
    if project_id:
        try:
            from opentelemetry.exporter.cloud_trace import CloudTraceSpanExporter

            exporter = CloudTraceSpanExporter(project_id=project_id)
            provider.add_span_processor(BatchSpanProcessor(exporter))
        except Exception:
            pass  # Pas d'export si Cloud Trace n'est pas disponible
    # Sinon : pas d'export (silence en local)

    trace.set_tracer_provider(provider)
    return trace.get_tracer(__name__)


def trace_agent(func):
    """
    Décorateur simple pour tracer les fonctions async.

    Usage:
        @trace_agent
        async def my_method(...):
            ...
    """

    @wraps(func)
    async def wrapper(*args, **kwargs):
        tracer = trace.get_tracer(__name__)

        with tracer.start_as_current_span(func.__name__) as span:
            try:
                result = await func(*args, **kwargs)
                span.set_status(Status(StatusCode.OK))
                return result
            except Exception as e:
                span.set_status(Status(StatusCode.ERROR, str(e)))
                span.record_exception(e)
                raise

    return wrapper

import logging
import time
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from django.http import HttpResponse
from .metrics import HTTP_ERRORS, HTTP_LATENCY, HTTP_REQUESTS

logger = logging.getLogger("reservas.http")

class ObservabilityMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == "/metrics":
            return HttpResponse(generate_latest(), content_type=CONTENT_TYPE_LATEST)
        started = time.perf_counter()
        status = 500
        try:
            response = self.get_response(request)
            status = response.status_code
            return response
        except Exception:
            logger.exception("application_error path=%s method=%s", request.path, request.method)
            raise
        finally:
            elapsed = time.perf_counter() - started
            # Use Django's route pattern (e.g. reservas/<int:reserva_id>/cancelar/)
            # to keep metric labels bounded instead of creating one series per ID.
            match = getattr(request, "resolver_match", None)
            path = (match.route if match else request.path)[:100]
            method = request.method[:12]
            HTTP_REQUESTS.labels(method, path, str(status)).inc()
            HTTP_LATENCY.labels(method, path).observe(elapsed)
            if status >= 400:
                HTTP_ERRORS.labels(path, str(status)).inc()

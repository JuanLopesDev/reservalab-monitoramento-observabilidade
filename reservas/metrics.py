from prometheus_client import Counter, Histogram, Gauge

HTTP_REQUESTS = Counter("reservas_http_requests_total", "Requisicoes HTTP", ["method", "path", "status"])
HTTP_ERRORS = Counter("reservas_http_errors_total", "Respostas HTTP de erro", ["path", "status"])
HTTP_LATENCY = Histogram("reservas_http_request_duration_seconds", "Duracao das requisicoes HTTP", ["method", "path"], buckets=(.05, .1, .25, .5, 1, 2, 3, 5, 10))
RESERVATIONS_CREATED = Counter("reservas_created_total", "Reservas criadas")
RESERVATIONS_CANCELLED = Counter("reservas_cancelled_total", "Reservas canceladas")
RESERVATIONS_CONFLICTS = Counter("reservas_conflicts_total", "Tentativas de reserva conflitante")
RESERVATIONS_COMPLETED = Counter("reservas_completed_total", "Reservas finalizadas")
APP_UP = Gauge("reservas_application_up", "Aplicacao Django inicializada")
APP_UP.set(1)

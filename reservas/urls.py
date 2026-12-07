from django.urls import path
from . import views

urlpatterns = [
    path("", views.painel, name="painel"),
    path("reservas/nova/", views.criar_reserva, name="criar_reserva"),
    path("recursos/novo/", views.criar_recurso, name="criar_recurso"),
    path("reservas/<int:reserva_id>/cancelar/", views.cancelar_reserva, name="cancelar_reserva"),
    path("reservas/<int:reserva_id>/finalizar/", views.finalizar_reserva, name="finalizar_reserva"),
    path("healthz", views.healthz, name="healthz"),
    path("demo/erro/", views.demo_erro, name="demo_erro"),
    path("demo/lento/", views.demo_lento, name="demo_lento"),
]

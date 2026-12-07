import logging
import time
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .forms import RecursoForm, ReservaForm
from .metrics import RESERVATIONS_CANCELLED, RESERVATIONS_COMPLETED, RESERVATIONS_CONFLICTS, RESERVATIONS_CREATED
from .models import Recurso, Reserva

logger = logging.getLogger("reservas.negocio")

def painel(request):
    reservas = Reserva.objects.select_related("recurso").all()
    status = request.GET.get("status")
    if status in Reserva.Status.values:
        reservas = reservas.filter(status=status)
    return render(request, "reservas/painel.html", {
        "reservas": reservas,
        "recursos": Recurso.objects.filter(ativo=True),
        "ativas": Reserva.objects.filter(status=Reserva.Status.ATIVA).count(),
        "hoje": timezone.localdate(),
        "filtro": status or "",
    })

def criar_reserva(request):
    if request.method == "POST":
        form = ReservaForm(request.POST)
        if form.is_valid():
            reserva = form.save(commit=False)
            with transaction.atomic():
                conflito = Reserva.objects.select_for_update().filter(
                    recurso=reserva.recurso, status=Reserva.Status.ATIVA,
                    inicio__lt=reserva.fim, fim__gt=reserva.inicio,
                ).exists()
                if conflito:
                    RESERVATIONS_CONFLICTS.inc()
                    logger.warning("reservation_conflict resource_id=%s start=%s end=%s", reserva.recurso_id, reserva.inicio, reserva.fim)
                    form.add_error(None, "Este laboratório já possui uma reserva ativa nesse intervalo.")
                else:
                    reserva.save()
                    RESERVATIONS_CREATED.inc()
                    logger.info("reservation_created reservation_id=%s resource_id=%s", reserva.pk, reserva.recurso_id)
                    messages.success(request, "Reserva criada com sucesso.")
                    return redirect("painel")
    else:
        form = ReservaForm()
    return render(request, "reservas/form.html", {"form": form, "titulo": "Nova reserva", "voltar": "painel"})

def criar_recurso(request):
    if request.method == "POST":
        form = RecursoForm(request.POST)
        if form.is_valid():
            recurso = form.save()
            logger.info("resource_created resource_id=%s", recurso.pk)
            messages.success(request, "Laboratório cadastrado.")
            return redirect("painel")
    else:
        form = RecursoForm()
    return render(request, "reservas/form.html", {"form": form, "titulo": "Cadastrar laboratório", "voltar": "painel"})

def cancelar_reserva(request, reserva_id):
    if request.method == "POST":
        reserva = get_object_or_404(Reserva, pk=reserva_id)
        if reserva.status == Reserva.Status.ATIVA:
            reserva.status = Reserva.Status.CANCELADA
            reserva.save(update_fields=["status"])
            RESERVATIONS_CANCELLED.inc()
            logger.info("reservation_cancelled reservation_id=%s", reserva.pk)
            messages.success(request, "Reserva cancelada.")
    return redirect("painel")

def finalizar_reserva(request, reserva_id):
    if request.method == "POST":
        reserva = get_object_or_404(Reserva, pk=reserva_id)
        if reserva.status == Reserva.Status.ATIVA:
            reserva.status = Reserva.Status.CONCLUIDA
            reserva.save(update_fields=["status"])
            RESERVATIONS_COMPLETED.inc()
            logger.info("reservation_completed reservation_id=%s", reserva.pk)
            messages.success(request, "Reserva finalizada.")
    return redirect("painel")

def healthz(request):
    return HttpResponse("ok", content_type="text/plain")

def demo_lento(request):
    time.sleep(3)
    return render(request, "reservas/demo_lento.html")

def demo_erro(request):
    logger.error("planned_error_demo triggered=true")
    return render(request, "reservas/demo_erro.html", status=500)

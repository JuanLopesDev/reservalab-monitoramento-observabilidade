from django.contrib import admin
from .models import Recurso, Reserva

@admin.register(Recurso)
class RecursoAdmin(admin.ModelAdmin):
    list_display = ("nome", "capacidade", "ativo")
    search_fields = ("nome",)

@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ("recurso", "responsavel", "inicio", "fim", "status")
    list_filter = ("status", "recurso")
    search_fields = ("responsavel", "email")

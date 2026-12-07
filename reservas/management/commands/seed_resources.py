from django.core.management.base import BaseCommand
from reservas.models import Recurso

class Command(BaseCommand):
    help = "Cria laboratórios de exemplo sem duplicar registros."

    def handle(self, *args, **options):
        for nome, descricao, capacidade in [
            ("Laboratório 01", "20 computadores — Bloco A", 20),
            ("Laboratório 02", "30 computadores — Bloco B", 30),
            ("Laboratório 03", "15 computadores — Bloco C", 15),
        ]:
            Recurso.objects.get_or_create(nome=nome, defaults={"descricao": descricao, "capacidade": capacidade})

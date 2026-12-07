from django.db import models

class Recurso(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    descricao = models.CharField(max_length=240, blank=True)
    capacidade = models.PositiveIntegerField(default=1)
    ativo = models.BooleanField(default=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome

class Reserva(models.Model):
    class Status(models.TextChoices):
        ATIVA = "ativa", "Ativa"
        CANCELADA = "cancelada", "Cancelada"
        CONCLUIDA = "concluida", "Concluída"

    recurso = models.ForeignKey(Recurso, on_delete=models.PROTECT, related_name="reservas")
    responsavel = models.CharField(max_length=120)
    email = models.EmailField(blank=True)
    inicio = models.DateTimeField()
    fim = models.DateTimeField()
    finalidade = models.CharField(max_length=240, blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.ATIVA)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["inicio"]

    def __str__(self):
        return f"{self.recurso} — {self.responsavel} ({self.inicio:%d/%m/%Y %H:%M})"

# Generated for the initial ReservaLab schema.
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Recurso",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nome", models.CharField(max_length=100, unique=True)),
                ("descricao", models.CharField(blank=True, max_length=240)),
                ("capacidade", models.PositiveIntegerField(default=1)),
                ("ativo", models.BooleanField(default=True)),
            ],
            options={"ordering": ["nome"]},
        ),
        migrations.CreateModel(
            name="Reserva",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("responsavel", models.CharField(max_length=120)),
                ("email", models.EmailField(blank=True, max_length=254)),
                ("inicio", models.DateTimeField()),
                ("fim", models.DateTimeField()),
                ("finalidade", models.CharField(blank=True, max_length=240)),
                ("status", models.CharField(choices=[("ativa", "Ativa"), ("cancelada", "Cancelada"), ("concluida", "Concluída")], default="ativa", max_length=12)),
                ("criada_em", models.DateTimeField(auto_now_add=True)),
                ("recurso", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="reservas", to="reservas.recurso")),
            ],
            options={"ordering": ["inicio"]},
        ),
    ]

from datetime import datetime

from django import forms
from django.utils import timezone

from .models import Recurso, Reserva


class RecursoForm(forms.ModelForm):
    class Meta:
        model = Recurso
        fields = ["nome", "descricao", "capacidade"]
        widgets = {
            "nome": forms.TextInput(attrs={"placeholder": "Ex.: Laboratório 04"}),
            "descricao": forms.TextInput(attrs={"placeholder": "Ex.: Bloco A · 20 computadores"}),
            "capacidade": forms.NumberInput(attrs={"min": "1", "placeholder": "20"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "field"


class ReservaForm(forms.ModelForm):
    data_inicio = forms.DateField(
        label="Data",
        input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(attrs={"type": "date", "class": "field date-field", "autocomplete": "off"}, format="%Y-%m-%d"),
    )
    hora_inicio = forms.TimeField(
        label="Horário",
        input_formats=["%H:%M"],
        widget=forms.TimeInput(attrs={"type": "time", "class": "field time-field", "step": "300", "autocomplete": "off"}, format="%H:%M"),
    )
    data_fim = forms.DateField(
        label="Data",
        input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(attrs={"type": "date", "class": "field date-field", "autocomplete": "off"}, format="%Y-%m-%d"),
    )
    hora_fim = forms.TimeField(
        label="Horário",
        input_formats=["%H:%M"],
        widget=forms.TimeInput(attrs={"type": "time", "class": "field time-field", "step": "300", "autocomplete": "off"}, format="%H:%M"),
    )

    class Meta:
        model = Reserva
        fields = ["recurso", "responsavel", "email", "finalidade"]
        widgets = {
            "responsavel": forms.TextInput(attrs={"placeholder": "Nome de quem ficará responsável", "autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"placeholder": "nome@instituicao.edu.br", "autocomplete": "email"}),
            "finalidade": forms.TextInput(attrs={"placeholder": "Ex.: aula prática, prova ou revisão"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["recurso"].queryset = Recurso.objects.filter(ativo=True)
        self.fields["recurso"].empty_label = "Selecione um laboratório"
        self.fields["recurso"].widget.attrs["class"] = "field"
        self.order_fields(["recurso", "responsavel", "email", "data_inicio", "hora_inicio", "data_fim", "hora_fim", "finalidade"])
        for field in (self.fields["responsavel"], self.fields["email"], self.fields["finalidade"]):
            field.widget.attrs["class"] = "field"

    def clean(self):
        data = super().clean()
        inicio_parts = (data.get("data_inicio"), data.get("hora_inicio"))
        fim_parts = (data.get("data_fim"), data.get("hora_fim"))

        inicio = fim = None
        if all(inicio_parts):
            inicio = timezone.make_aware(
                datetime.combine(*inicio_parts), timezone.get_current_timezone()
            )
            self.instance.inicio = inicio
        if all(fim_parts):
            fim = timezone.make_aware(
                datetime.combine(*fim_parts), timezone.get_current_timezone()
            )
            self.instance.fim = fim

        if inicio and fim and fim <= inicio:
            self.add_error("hora_fim", "O término precisa ser posterior ao início.")
        return data

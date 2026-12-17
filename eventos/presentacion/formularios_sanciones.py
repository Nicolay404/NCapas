"""Formularios para sanciones e incidencias"""
from django import forms

from .forms import _area, _texto


class SancionForm(forms.Form):
    TIPO_OPCIONES = [
        ('amonestacion', 'Amonestación'),
        ('suspension', 'Suspensión'),
        ('descalificacion', 'Descalificación'),
        ('incidencia', 'Incidencia'),
    ]

    GRAVEDAD_OPCIONES = [
        ('leve', 'Leve'),
        ('moderada', 'Moderada'),
        ('grave', 'Grave'),
    ]

    evento = forms.TypedChoiceField(
        label='Evento',
        coerce=int,
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    participante = forms.TypedChoiceField(
        label='Participante',
        coerce=int,
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    tipo = forms.ChoiceField(
        label='Tipo',
        choices=TIPO_OPCIONES,
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    gravedad = forms.ChoiceField(
        label='Gravedad',
        choices=GRAVEDAD_OPCIONES,
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    motivo = _texto('Motivo', 'Ingrese el motivo de la sanción o incidencia', 200)
    descripcion = _area('Descripción', 'Detalles adicionales (opcional)')
    activa = forms.BooleanField(
        label='Sanción activa',
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )

    def __init__(self, *args, eventos=(), participantes=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['evento'].choices = [('', '---------')] + [
            (e.pk, f"{e.nombre} ({e.deporte.nombre})") for e in eventos
        ]
        self.fields['participante'].choices = [('', '---------')] + [
            (p.pk, p.nombre_completo) for p in participantes
        ]

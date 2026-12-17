"""Modelo de datos para sanciones e incidencias"""
from django.db import models

from .models import Evento, Participante


class Sancion(models.Model):
    """Modelo para representar una sanción o incidencia de un participante en un evento"""

    TIPO_AMONESTACION = 'amonestacion'
    TIPO_SUSPENSION = 'suspension'
    TIPO_DESCALIFICACION = 'descalificacion'
    TIPO_INCIDENCIA = 'incidencia'

    TIPO_CHOICES = [
        (TIPO_AMONESTACION, 'Amonestación'),
        (TIPO_SUSPENSION, 'Suspensión'),
        (TIPO_DESCALIFICACION, 'Descalificación'),
        (TIPO_INCIDENCIA, 'Incidencia'),
    ]

    GRAVEDAD_LEVE = 'leve'
    GRAVEDAD_MODERADA = 'moderada'
    GRAVEDAD_GRAVE = 'grave'

    GRAVEDAD_CHOICES = [
        (GRAVEDAD_LEVE, 'Leve'),
        (GRAVEDAD_MODERADA, 'Moderada'),
        (GRAVEDAD_GRAVE, 'Grave'),
    ]

    evento = models.ForeignKey(
        Evento,
        on_delete=models.CASCADE,
        related_name='sanciones',
        verbose_name="Evento",
    )
    participante = models.ForeignKey(
        Participante,
        on_delete=models.CASCADE,
        related_name='sanciones',
        verbose_name="Participante",
    )
    tipo = models.CharField(
        max_length=20,
        choices=TIPO_CHOICES,
        default=TIPO_INCIDENCIA,
        verbose_name="Tipo",
    )
    gravedad = models.CharField(
        max_length=15,
        choices=GRAVEDAD_CHOICES,
        default=GRAVEDAD_LEVE,
        verbose_name="Gravedad",
    )
    motivo = models.CharField(max_length=200, verbose_name="Motivo")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    activa = models.BooleanField(default=True, verbose_name="Activa")
    fecha_registro = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Registro")

    class Meta:
        verbose_name = "Sanción"
        verbose_name_plural = "Sanciones"
        ordering = ['-fecha_registro']

    def __str__(self):
        return f"{self.get_tipo_display()} - {self.participante.nombre_completo} ({self.evento.nombre})"

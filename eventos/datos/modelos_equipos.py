from django.db import models

from .modelos_sedes import Sede
from .models import Deporte, Participante


class Equipo(models.Model):
    """Equipo o club deportivo"""
    nombre = models.CharField(max_length=100, verbose_name="Nombre")
    deporte = models.ForeignKey(Deporte, on_delete=models.PROTECT, related_name='equipos', verbose_name="Deporte")
    ciudad = models.CharField(max_length=100, verbose_name="Ciudad")
    entrenador = models.CharField(max_length=150, blank=True, verbose_name="Entrenador")
    fecha_fundacion = models.DateField(blank=True, null=True, verbose_name="Fecha de Fundación")
    sede = models.ForeignKey(
        Sede, on_delete=models.SET_NULL, blank=True, null=True, related_name='equipos', verbose_name="Sede"
    )
    integrantes = models.ManyToManyField(Participante, blank=True, related_name='equipos', verbose_name="Integrantes")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Equipo"
        verbose_name_plural = "Equipos"
        ordering = ['nombre']
        constraints = [
            models.UniqueConstraint(fields=['nombre', 'deporte'], name='equipo_unico_por_deporte'),
        ]

    def __str__(self):
        return self.nombre

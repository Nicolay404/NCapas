from django.db import models

from .models import EventoParticipante


class Asistencia(models.Model):
    """Check-in de un participante inscrito en un evento (uno por inscripción)"""
    inscripcion = models.OneToOneField(
        EventoParticipante,
        on_delete=models.CASCADE,
        related_name='asistencia',
        verbose_name="Inscripción"
    )
    fecha_checkin = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Check-in")

    class Meta:
        verbose_name = "Asistencia"
        verbose_name_plural = "Asistencias"
        ordering = ['fecha_checkin']

    def __str__(self):
        return f"Check-in: {self.inscripcion}"

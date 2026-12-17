from django.db import models

from .models import Deporte


class Sede(models.Model):
    """Sede o escenario deportivo"""

    TIPOS = [
        ('estadio', 'Estadio'),
        ('coliseo', 'Coliseo'),
        ('cancha', 'Cancha'),
        ('piscina', 'Piscina'),
        ('pista', 'Pista'),
        ('otro', 'Otro'),
    ]

    nombre = models.CharField(max_length=150, verbose_name="Nombre")
    tipo = models.CharField(max_length=20, choices=TIPOS, verbose_name="Tipo")
    direccion = models.CharField(max_length=200, verbose_name="Dirección")
    ciudad = models.CharField(max_length=100, verbose_name="Ciudad")
    capacidad = models.PositiveIntegerField(verbose_name="Capacidad")
    disponible = models.BooleanField(default=True, verbose_name="Disponible")
    deportes = models.ManyToManyField(Deporte, blank=True, related_name='sedes', verbose_name="Deportes")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Sede"
        verbose_name_plural = "Sedes"
        ordering = ['ciudad', 'nombre']
        constraints = [
            models.UniqueConstraint(fields=['nombre', 'ciudad'], name='sede_unica_por_ciudad'),
        ]

    def __str__(self):
        return f"{self.nombre} ({self.ciudad})"

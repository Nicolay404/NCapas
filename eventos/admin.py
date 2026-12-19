from django.contrib import admin
from .datos.models import Deporte, Evento, Participante, EventoParticipante
from .datos.modelos_asistencia import Asistencia
from .datos.modelos_sanciones import Sancion
from .datos.modelos_calendario import Encuentro


class SoloLecturaAdmin(admin.ModelAdmin):
    """El panel solo consulta: escribir por aquí saltaría las reglas de Negocio (ADR-0004)"""

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Deporte)
class DeporteAdmin(SoloLecturaAdmin):
    list_display = ('id', 'nombre', 'fecha_creacion')
    list_filter = ('fecha_creacion',)
    search_fields = ('nombre', 'descripcion')
    ordering = ('nombre',)


@admin.register(Participante)
class ParticipanteAdmin(SoloLecturaAdmin):
    list_display = ('id', 'nombre', 'apellido', 'email', 'telefono', 'fecha_creacion')
    list_filter = ('fecha_creacion',)
    search_fields = ('nombre', 'apellido', 'email')
    ordering = ('apellido', 'nombre')


@admin.register(Evento)
class EventoAdmin(SoloLecturaAdmin):
    list_display = ('id', 'nombre', 'deporte', 'fecha', 'lugar', 'fecha_creacion')
    list_filter = ('deporte', 'fecha', 'fecha_creacion')
    search_fields = ('nombre', 'lugar', 'descripcion')
    ordering = ('-fecha',)
    date_hierarchy = 'fecha'


@admin.register(EventoParticipante)
class EventoParticipanteAdmin(SoloLecturaAdmin):
    list_display = ('id', 'evento', 'participante', 'fecha_inscripcion', 'numero_inscripcion')
    list_filter = ('fecha_inscripcion', 'evento')
    search_fields = ('evento__nombre', 'participante__nombre', 'participante__apellido', 'numero_inscripcion')
    ordering = ('-fecha_inscripcion',)



@admin.register(Asistencia)
class AsistenciaAdmin(SoloLecturaAdmin):
    list_display = ('id', 'inscripcion', 'fecha_checkin')
    list_filter = ('fecha_checkin',)
    ordering = ('-fecha_checkin',)


from .datos.modelos_sedes import Sede


@admin.register(Sede)
class SedeAdmin(SoloLecturaAdmin):
    list_display = ('nombre', 'tipo', 'ciudad', 'capacidad', 'disponible')
    list_filter = ('tipo', 'disponible')
    search_fields = ('nombre', 'ciudad')


@admin.register(Sancion)
class SancionAdmin(SoloLecturaAdmin):
    list_display = ('id', 'participante', 'evento', 'tipo', 'gravedad', 'activa', 'fecha_registro')
    list_filter = ('tipo', 'gravedad', 'activa', 'fecha_registro')
    search_fields = ('participante__nombre', 'participante__apellido', 'evento__nombre', 'motivo')
    ordering = ('-fecha_registro',)

from .datos.modelos_equipos import Equipo


@admin.register(Equipo)
class EquipoAdmin(SoloLecturaAdmin):
    list_display = ('nombre', 'deporte', 'ciudad', 'sede')
    list_filter = ('deporte',)
    search_fields = ('nombre', 'ciudad')
    filter_horizontal = ('integrantes',)


@admin.register(Encuentro)
class EncuentroAdmin(SoloLecturaAdmin):
    list_display = ('id', 'evento', 'fecha', 'hora', 'lugar', 'fecha_creacion')
    list_filter = ('evento', 'fecha')
    search_fields = ('evento__nombre', 'lugar', 'descripcion')
    ordering = ('fecha', 'hora')
    date_hierarchy = 'fecha'

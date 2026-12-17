from typing import Optional
from django.db.models import QuerySet

from .models import EventoParticipante
from .modelos_asistencia import Asistencia


class AsistenciaRepository:
    """Repositorio para operaciones de acceso a datos de Asistencia"""

    @staticmethod
    def get_inscripcion(evento_id: int, participante_id: int) -> Optional[EventoParticipante]:
        """Obtener la inscripción de un participante en un evento"""
        return EventoParticipante.objects.filter(
            evento_id=evento_id, participante_id=participante_id
        ).first()

    @staticmethod
    def existe_checkin(inscripcion_id: int) -> bool:
        """Indicar si la inscripción ya tiene check-in"""
        return Asistencia.objects.filter(inscripcion_id=inscripcion_id).exists()

    @staticmethod
    def crear_checkin(inscripcion_id: int):
        """Registrar el check-in; devuelve (asistencia, creada). No duplica."""
        return Asistencia.objects.get_or_create(inscripcion_id=inscripcion_id)

    @staticmethod
    def get_inscripciones_evento(evento_id: int) -> QuerySet[EventoParticipante]:
        """Inscripciones del evento con su asistencia (si existe)"""
        return (EventoParticipante.objects.filter(evento_id=evento_id)
                .select_related('participante', 'asistencia')
                .order_by('participante__apellido', 'participante__nombre'))

    @staticmethod
    def get_asistentes_evento(evento_id: int) -> QuerySet[Asistencia]:
        """Check-ins registrados en un evento"""
        return (Asistencia.objects.filter(inscripcion__evento_id=evento_id)
                .select_related('inscripcion__participante'))

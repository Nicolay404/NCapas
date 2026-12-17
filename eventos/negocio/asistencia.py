"""Reglas de negocio del check-in de asistencia"""
from ..logica.asistencia import AsistenciaLogica
from ..logica.eventos import EventoLogica
from ..logica.participantes import ParticipanteLogica
from .errores import ReglaNegocioError


class AsistenciaNegocio:

    @staticmethod
    def obtener_evento(evento_id):
        return EventoLogica.buscar(evento_id)

    @staticmethod
    def obtener_inscripciones(evento_id):
        """Inscritos del evento; cada uno con su check-in si lo tiene"""
        return AsistenciaLogica.listar_inscripciones(evento_id)

    @staticmethod
    def obtener_asistentes(evento_id):
        """Quienes ya hicieron check-in"""
        return AsistenciaLogica.listar_asistentes(evento_id)

    @staticmethod
    def marcar_checkin(evento_id, participante_id):
        if not EventoLogica.buscar(evento_id):
            raise ReglaNegocioError(f"No se encontró el evento con ID {evento_id}")
        participante = ParticipanteLogica.buscar(participante_id)
        if not participante:
            raise ReglaNegocioError(f"No se encontró el participante con ID {participante_id}")
        inscripcion = AsistenciaLogica.buscar_inscripcion(evento_id, participante_id)
        if not inscripcion:
            raise ReglaNegocioError(
                f"El participante '{participante.nombre_completo}' no está inscrito en este evento"
            )
        if not AsistenciaLogica.registrar(inscripcion.pk):
            raise ReglaNegocioError(
                f"El participante '{participante.nombre_completo}' ya hizo check-in en este evento"
            )
        return True

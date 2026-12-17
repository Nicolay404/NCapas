"""Operaciones sobre el check-in de asistencia"""
from ..datos.repositorio_asistencia import AsistenciaRepository


class AsistenciaLogica:

    @staticmethod
    def buscar_inscripcion(evento_id, participante_id):
        return AsistenciaRepository.get_inscripcion(evento_id, participante_id)

    @staticmethod
    def tiene_checkin(inscripcion_id) -> bool:
        return AsistenciaRepository.existe_checkin(inscripcion_id)

    @staticmethod
    def registrar(inscripcion_id) -> bool:
        """True si se registró; False si ya existía"""
        return AsistenciaRepository.crear_checkin(inscripcion_id)[1]

    @staticmethod
    def listar_inscripciones(evento_id):
        return AsistenciaRepository.get_inscripciones_evento(evento_id)

    @staticmethod
    def listar_asistentes(evento_id):
        return AsistenciaRepository.get_asistentes_evento(evento_id)

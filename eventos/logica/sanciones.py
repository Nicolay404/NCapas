"""Operaciones sobre sanciones e incidencias"""
from ..datos.repositorio_sanciones import SancionRepository
from .utilidades import limpiar


class SancionLogica:

    @staticmethod
    def preparar(
        evento_id=None,
        participante_id=None,
        tipo=None,
        gravedad=None,
        motivo=None,
        descripcion=None,
        activa=True,
    ) -> dict:
        return {
            'evento_id': evento_id,
            'participante_id': participante_id,
            'tipo': limpiar(tipo),
            'gravedad': limpiar(gravedad),
            'motivo': limpiar(motivo),
            'descripcion': limpiar(descripcion),
            'activa': bool(activa),
        }

    @staticmethod
    def listar():
        return SancionRepository.get_all()

    @staticmethod
    def buscar(sancion_id):
        return SancionRepository.get_by_id(sancion_id)

    @staticmethod
    def listar_por_evento(evento_id):
        return SancionRepository.get_by_evento(evento_id)

    @staticmethod
    def listar_por_participante(participante_id):
        return SancionRepository.get_by_participante(participante_id)

    @staticmethod
    def crear(datos: dict):
        return SancionRepository.create(**datos)

    @staticmethod
    def actualizar(sancion, datos: dict):
        return SancionRepository.update(sancion, **datos)

    @staticmethod
    def eliminar(sancion_id) -> bool:
        return SancionRepository.delete(sancion_id)

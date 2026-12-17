"""Operaciones sobre equipos"""
from ..datos.repositorio_equipos import EquipoRepository
from .utilidades import limpiar


class EquipoLogica:

    @staticmethod
    def preparar(nombre, deporte_id, ciudad, entrenador='', fecha_fundacion=None, sede_id=None, integrantes=()):
        return {
            'nombre': limpiar(nombre),
            'deporte_id': deporte_id,
            'ciudad': limpiar(ciudad),
            'entrenador': limpiar(entrenador) or '',
            'fecha_fundacion': fecha_fundacion,
            'sede_id': sede_id,
            'integrantes': list(integrantes),
        }

    @staticmethod
    def listar(texto=None, deporte_id=None):
        return EquipoRepository.get_all(limpiar(texto), deporte_id)

    @staticmethod
    def buscar(equipo_id):
        return EquipoRepository.get_by_id(equipo_id)

    @staticmethod
    def ya_existe(nombre, deporte_id, excluir_id=None):
        return EquipoRepository.existe(nombre, deporte_id, excluir_id)

    @staticmethod
    def hay_equipos_del_deporte(deporte_id):
        return EquipoRepository.existe_con_deporte(deporte_id)

    @staticmethod
    def integrante_ocupado(participante_ids, deporte_id, excluir_id=None):
        return EquipoRepository.integrante_en_otro_equipo(participante_ids, deporte_id, excluir_id)

    @staticmethod
    def crear(datos):
        return EquipoRepository.create(**datos)

    @staticmethod
    def actualizar(equipo, datos):
        return EquipoRepository.update(equipo, **datos)

    @staticmethod
    def eliminar(equipo_id):
        EquipoRepository.delete(equipo_id)

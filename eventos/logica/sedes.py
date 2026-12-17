"""Operaciones sobre sedes"""
from ..datos.repositorio_sedes import SedeRepository
from .utilidades import limpiar


class SedeLogica:

    @staticmethod
    def preparar(nombre, tipo, direccion, ciudad, capacidad, disponible=True, deportes=()):
        return {
            'nombre': limpiar(nombre),
            'tipo': tipo,
            'direccion': limpiar(direccion),
            'ciudad': limpiar(ciudad),
            'capacidad': capacidad,
            'disponible': disponible,
            'deportes': list(deportes),
        }

    @staticmethod
    def listar(texto=None, tipo=None):
        return SedeRepository.get_all(limpiar(texto), tipo)

    @staticmethod
    def buscar(sede_id):
        return SedeRepository.get_by_id(sede_id)

    @staticmethod
    def ya_existe(nombre, ciudad, excluir_id=None):
        return SedeRepository.existe(nombre, ciudad, excluir_id)

    @staticmethod
    def crear(datos):
        return SedeRepository.create(**datos)

    @staticmethod
    def actualizar(sede, datos):
        return SedeRepository.update(sede, **datos)

    @staticmethod
    def eliminar(sede_id):
        SedeRepository.delete(sede_id)

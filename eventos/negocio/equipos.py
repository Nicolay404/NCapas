"""Reglas de negocio de equipos"""
from django.utils import timezone

from ..logica.deportes import DeporteLogica
from ..logica.equipos import EquipoLogica
from ..logica.sedes import SedeLogica
from .errores import ReglaNegocioError


class EquipoNegocio:

    @staticmethod
    def obtener_todos(texto=None, deporte_id=None):
        return EquipoLogica.listar(texto, deporte_id)

    @staticmethod
    def obtener_por_id(equipo_id):
        return EquipoLogica.buscar(equipo_id)

    @staticmethod
    def _existente(equipo_id):
        equipo = EquipoLogica.buscar(equipo_id)
        if not equipo:
            raise ReglaNegocioError(f"No se encontró el equipo con ID {equipo_id}")
        return equipo

    @staticmethod
    def _validar(datos, excluir_id=None):
        if not datos['nombre'] or not datos['ciudad']:
            raise ReglaNegocioError("El nombre y la ciudad del equipo son obligatorios")
        deporte = DeporteLogica.buscar(datos['deporte_id'])
        if not deporte:
            raise ReglaNegocioError("El deporte seleccionado no existe")
        if EquipoLogica.ya_existe(datos['nombre'], deporte.pk, excluir_id):
            raise ReglaNegocioError(f"Ya existe el equipo '{datos['nombre']}' en {deporte.nombre}")
        if datos['fecha_fundacion'] and datos['fecha_fundacion'] > timezone.localdate():
            raise ReglaNegocioError("La fecha de fundación no puede ser futura")
        if datos['sede_id']:
            sede = SedeLogica.buscar(datos['sede_id'])
            if not sede:
                raise ReglaNegocioError("La sede seleccionada no existe")
            admitidos = [d.pk for d in sede.deportes.all()]
            if admitidos and deporte.pk not in admitidos:
                raise ReglaNegocioError(f"La sede '{sede.nombre}' no admite {deporte.nombre}")
        ocupado = EquipoLogica.integrante_ocupado(datos['integrantes'], deporte.pk, excluir_id)
        if ocupado:
            raise ReglaNegocioError(f"{ocupado[0]} ya pertenece al equipo '{ocupado[1]}' de {deporte.nombre}")

    @classmethod
    def crear(cls, **campos):
        datos = EquipoLogica.preparar(**campos)
        cls._validar(datos)
        return EquipoLogica.crear(datos)

    @classmethod
    def actualizar(cls, equipo_id, **campos):
        equipo = cls._existente(equipo_id)
        datos = EquipoLogica.preparar(**campos)
        cls._validar(datos, excluir_id=equipo.pk)
        return EquipoLogica.actualizar(equipo, datos)

    @classmethod
    def eliminar(cls, equipo_id):
        cls._existente(equipo_id)
        EquipoLogica.eliminar(equipo_id)

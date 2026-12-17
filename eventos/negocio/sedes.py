"""Reglas de negocio de sedes"""
from ..logica.sedes import SedeLogica
from .errores import ReglaNegocioError


class SedeNegocio:

    @staticmethod
    def obtener_todos(texto=None, tipo=None):
        return SedeLogica.listar(texto, tipo)

    @staticmethod
    def obtener_por_id(sede_id):
        return SedeLogica.buscar(sede_id)

    @staticmethod
    def _existente(sede_id):
        sede = SedeLogica.buscar(sede_id)
        if not sede:
            raise ReglaNegocioError(f"No se encontró la sede con ID {sede_id}")
        return sede

    @staticmethod
    def _validar(datos, excluir_id=None):
        for campo, etiqueta in (('nombre', 'nombre'), ('tipo', 'tipo'),
                                ('direccion', 'dirección'), ('ciudad', 'ciudad')):
            if not datos[campo]:
                raise ReglaNegocioError(f"Falta un dato obligatorio: {etiqueta}")
        if not datos['capacidad'] or datos['capacidad'] <= 0:
            raise ReglaNegocioError("La capacidad debe ser mayor que cero")
        if SedeLogica.ya_existe(datos['nombre'], datos['ciudad'], excluir_id):
            raise ReglaNegocioError(f"Ya existe la sede '{datos['nombre']}' en {datos['ciudad']}")

    @classmethod
    def crear(cls, **campos):
        datos = SedeLogica.preparar(**campos)
        cls._validar(datos)
        return SedeLogica.crear(datos)

    @classmethod
    def actualizar(cls, sede_id, **campos):
        sede = cls._existente(sede_id)
        datos = SedeLogica.preparar(**campos)
        cls._validar(datos, excluir_id=sede.pk)
        return SedeLogica.actualizar(sede, datos)

    @classmethod
    def eliminar(cls, sede_id):
        cls._existente(sede_id)
        SedeLogica.eliminar(sede_id)

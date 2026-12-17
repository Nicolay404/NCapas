"""Reglas de negocio de sanciones e incidencias"""
from ..logica.eventos import EventoLogica
from ..logica.participantes import ParticipanteLogica
from ..logica.sanciones import SancionLogica
from .errores import ReglaNegocioError


class SancionNegocio:

    TIPOS_VALIDOS = {'amonestacion', 'suspension', 'descalificacion', 'incidencia'}
    GRAVEDADES_VALIDAS = {'leve', 'moderada', 'grave'}

    @staticmethod
    def obtener_todos():
        return SancionLogica.listar()

    @staticmethod
    def obtener_por_id(sancion_id):
        return SancionLogica.buscar(sancion_id)

    @staticmethod
    def obtener_por_evento(evento_id):
        return SancionLogica.listar_por_evento(evento_id)

    @staticmethod
    def obtener_por_participante(participante_id):
        return SancionLogica.listar_por_participante(participante_id)

    @staticmethod
    def _existente(sancion_id):
        sancion = SancionLogica.buscar(sancion_id)
        if not sancion:
            raise ReglaNegocioError(f"No se encontró la sanción con ID {sancion_id}")
        return sancion

    @classmethod
    def _validar_datos(cls, datos):
        if not datos['evento_id'] or not EventoLogica.buscar(datos['evento_id']):
            raise ReglaNegocioError(f"No se encontró el evento con ID {datos['evento_id']}")
        if not datos['participante_id'] or not ParticipanteLogica.buscar(datos['participante_id']):
            raise ReglaNegocioError(f"No se encontró el participante con ID {datos['participante_id']}")
        if not datos['motivo']:
            raise ReglaNegocioError("El motivo de la sanción es obligatorio")
        if datos['tipo'] not in cls.TIPOS_VALIDOS:
            raise ReglaNegocioError("El tipo de sanción no es válido")
        if datos['gravedad'] not in cls.GRAVEDADES_VALIDAS:
            raise ReglaNegocioError("La gravedad de la sanción no es válida")

    @classmethod
    def crear(cls, evento_id, participante_id, tipo, gravedad, motivo, descripcion=None, activa=True):
        datos = SancionLogica.preparar(
            evento_id=evento_id,
            participante_id=participante_id,
            tipo=tipo,
            gravedad=gravedad,
            motivo=motivo,
            descripcion=descripcion,
            activa=activa,
        )
        cls._validar_datos(datos)
        return SancionLogica.crear(datos)

    @classmethod
    def actualizar(
        cls,
        sancion_id,
        evento_id=None,
        participante_id=None,
        tipo=None,
        gravedad=None,
        motivo=None,
        descripcion=None,
        activa=True,
    ):
        sancion = cls._existente(sancion_id)
        datos = SancionLogica.preparar(
            evento_id=evento_id if evento_id is not None else sancion.evento_id,
            participante_id=participante_id if participante_id is not None else sancion.participante_id,
            tipo=tipo if tipo is not None else sancion.tipo,
            gravedad=gravedad if gravedad is not None else sancion.gravedad,
            motivo=motivo if motivo is not None else sancion.motivo,
            descripcion=descripcion,
            activa=activa,
        )
        cls._validar_datos(datos)
        return SancionLogica.actualizar(sancion, datos)

    @classmethod
    def eliminar(cls, sancion_id):
        cls._existente(sancion_id)
        return SancionLogica.eliminar(sancion_id)

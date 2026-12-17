"""Vistas para la gestión de sanciones e incidencias"""
from ..negocio.eventos import EventoNegocio
from ..negocio.participantes import ParticipanteNegocio
from ..negocio.sanciones import SancionNegocio
from .formularios_sanciones import SancionForm
from .views import DetalleView, EliminarView, FormularioView, ListaView


class SancionListView(ListaView):
    negocio = SancionNegocio
    plantilla = 'eventos/sanciones/lista_sanciones.html'
    nombre_contexto = 'sanciones'


class SancionDetailView(DetalleView):
    negocio = SancionNegocio
    plantilla = 'eventos/sanciones/detalle_sancion.html'
    nombre_contexto = 'sancion'


class SancionFormView(FormularioView):
    negocio = SancionNegocio
    formulario = SancionForm
    plantilla = 'eventos/sanciones/crear_sancion.html'
    url_exito = 'eventos:lista_sanciones'
    mensaje_creado = 'Sanción registrada exitosamente.'
    mensaje_actualizado = 'Sanción actualizada exitosamente.'

    def opciones_formulario(self):
        return {
            'eventos': EventoNegocio.obtener_todos(),
            'participantes': ParticipanteNegocio.obtener_todos(),
        }

    def valores_iniciales(self, sancion):
        return {
            'evento': sancion.evento_id,
            'participante': sancion.participante_id,
            'tipo': sancion.tipo,
            'gravedad': sancion.gravedad,
            'motivo': sancion.motivo,
            'descripcion': sancion.descripcion,
            'activa': sancion.activa,
        }

    def datos_para_negocio(self, datos):
        datos['evento_id'] = datos.pop('evento')
        datos['participante_id'] = datos.pop('participante')
        return datos


class SancionDeleteView(EliminarView):
    negocio = SancionNegocio
    plantilla = 'eventos/sanciones/eliminar_sancion.html'
    url_exito = 'eventos:lista_sanciones'
    mensaje = 'Sanción eliminada exitosamente.'

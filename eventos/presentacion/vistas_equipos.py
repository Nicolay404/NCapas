from django.http import Http404
from django.shortcuts import render

from ..negocio.deportes import DeporteNegocio
from ..negocio.equipos import EquipoNegocio
from ..negocio.participantes import ParticipanteNegocio
from ..negocio.sedes import SedeNegocio
from .formularios_equipos import EquipoForm
from .views import DetalleView, EliminarView, FormularioView, ListaView


class EquipoListView(ListaView):
    def get(self, request):
        texto = request.GET.get('q', '')
        deporte = request.GET.get('deporte', '')
        deporte_id = int(deporte) if deporte.isdecimal() else None
        return render(request, 'eventos/equipos/lista.html', {
            'equipos': EquipoNegocio.obtener_todos(texto, deporte_id),
            'deportes': DeporteNegocio.obtener_todos(),
            'q': texto,
            'deporte_id': deporte_id,
        })


class EquipoDetailView(DetalleView):
    negocio = EquipoNegocio
    plantilla = 'eventos/equipos/detalle.html'
    nombre_contexto = 'equipo'

    def get(self, request, pk):
        if not EquipoNegocio.obtener_por_id(pk):
            raise Http404
        return super().get(request, pk)


class EquipoFormView(FormularioView):
    negocio = EquipoNegocio
    formulario = EquipoForm
    plantilla = 'eventos/equipos/formulario.html'
    url_exito = 'eventos:lista_equipos'
    mensaje_creado = 'Equipo creado exitosamente.'
    mensaje_actualizado = 'Equipo actualizado exitosamente.'

    def opciones_formulario(self):
        return {
            'deportes': DeporteNegocio.obtener_todos(),
            'sedes': SedeNegocio.obtener_todos(),
            'participantes': ParticipanteNegocio.obtener_todos(),
        }

    def valores_iniciales(self, equipo):
        return {
            'nombre': equipo.nombre, 'deporte': equipo.deporte_id, 'ciudad': equipo.ciudad,
            'entrenador': equipo.entrenador, 'fecha_fundacion': equipo.fecha_fundacion,
            'sede': equipo.sede_id, 'integrantes': [p.pk for p in equipo.integrantes.all()],
        }

    def datos_para_negocio(self, datos):
        datos['deporte_id'] = datos.pop('deporte')
        datos['sede_id'] = datos.pop('sede')
        return datos


class EquipoDeleteView(EliminarView):
    negocio = EquipoNegocio
    plantilla = 'eventos/equipos/eliminar.html'
    url_exito = 'eventos:lista_equipos'
    mensaje = 'Equipo eliminado exitosamente.'

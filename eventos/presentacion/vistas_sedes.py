from django.http import Http404
from django.shortcuts import render

from ..negocio.deportes import DeporteNegocio
from ..negocio.sedes import SedeNegocio
from .formularios_sedes import TIPOS, SedeForm
from .views import DetalleView, EliminarView, FormularioView, ListaView


class SedeListView(ListaView):
    def get(self, request):
        texto = request.GET.get('q', '')
        tipo = request.GET.get('tipo', '')
        return render(request, 'eventos/sedes/lista.html', {
            'sedes': SedeNegocio.obtener_todos(texto, tipo),
            'tipos': TIPOS,
            'q': texto,
            'tipo': tipo,
        })


class SedeDetailView(DetalleView):
    negocio = SedeNegocio
    plantilla = 'eventos/sedes/detalle.html'
    nombre_contexto = 'sede'

    def get(self, request, pk):
        if not SedeNegocio.obtener_por_id(pk):
            raise Http404
        return super().get(request, pk)


class SedeFormView(FormularioView):
    negocio = SedeNegocio
    formulario = SedeForm
    plantilla = 'eventos/sedes/formulario.html'
    url_exito = 'eventos:lista_sedes'
    mensaje_creado = 'Sede creada exitosamente.'
    mensaje_actualizado = 'Sede actualizada exitosamente.'

    def opciones_formulario(self):
        return {'deportes': DeporteNegocio.obtener_todos()}

    def valores_iniciales(self, sede):
        iniciales = {campo: getattr(sede, campo) for campo in SedeForm.base_fields if campo != 'deportes'}
        iniciales['deportes'] = [deporte.pk for deporte in sede.deportes.all()]
        return iniciales


class SedeDeleteView(EliminarView):
    negocio = SedeNegocio
    plantilla = 'eventos/sedes/eliminar.html'
    url_exito = 'eventos:lista_sedes'
    mensaje = 'Sede eliminada exitosamente.'

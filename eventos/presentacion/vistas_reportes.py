"""Vistas para reportes y estadísticas del sistema"""
from django.contrib import messages
from django.shortcuts import render
from django.views import View

from ..negocio.deportes import DeporteNegocio
from ..negocio.errores import ReglaNegocioError
from ..negocio.reportes import ReportesNegocio


class ReportesDashboardView(View):
    plantilla = 'eventos/reportes/panel_reportes.html'

    def get(self, request):
        deporte_param = request.GET.get('deporte', '').strip()
        deporte_id = None

        if deporte_param:
            try:
                deporte_id = int(deporte_param)
            except ValueError:
                messages.error(request, 'El filtro de deporte debe ser un identificador numérico válido.')
                deporte_id = None

        try:
            reporte = ReportesNegocio.obtener_reporte_general(deporte_id=deporte_id)
        except ReglaNegocioError as error:
            messages.error(request, str(error))
            reporte = ReportesNegocio.obtener_reporte_general(deporte_id=None)

        contexto = {
            **reporte,
            'deportes': DeporteNegocio.obtener_todos(),
            'deporte_id_filtro': deporte_id,
        }
        return render(request, self.plantilla, contexto)

"""Vistas del check-in de asistencia"""
from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.views import View

from ..negocio.asistencia import AsistenciaNegocio
from ..negocio.errores import ReglaNegocioError


class AsistenciaEventoView(View):
    """Lista los inscritos del evento y quién asistió"""

    def get(self, request, pk):
        evento = AsistenciaNegocio.obtener_evento(pk)
        if not evento:
            raise Http404
        inscripciones = AsistenciaNegocio.obtener_inscripciones(pk)
        total = len(inscripciones)
        asistentes = sum(1 for i in inscripciones if hasattr(i, 'asistencia'))
        return render(request, 'eventos/asistencia/asistencia_evento.html', {
            'evento': evento,
            'inscripciones': inscripciones,
            'total': total,
            'asistentes': asistentes,
        })


class CheckinView(View):
    def post(self, request, pk, participante_id):
        try:
            AsistenciaNegocio.marcar_checkin(pk, participante_id)
            messages.success(request, 'Check-in registrado exitosamente.')
        except ReglaNegocioError as error:
            messages.error(request, str(error))
        return redirect('eventos:asistencia_evento', pk=pk)

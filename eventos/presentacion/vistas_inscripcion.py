"""Vistas para inscribir y quitar participantes de un evento"""
from django.contrib import messages
from django.shortcuts import redirect
from django.views import View

from ..negocio.errores import ReglaNegocioError
from ..negocio.eventos import EventoNegocio


class InscribirView(View):
    def post(self, request, pk):
        participante_id = request.POST.get('participante')
        try:
            if not participante_id or not participante_id.isdigit():
                raise ReglaNegocioError("Seleccione un participante")
            EventoNegocio.inscribir_participante(pk, int(participante_id))
            messages.success(request, 'Participante inscrito exitosamente.')
        except ReglaNegocioError as error:
            messages.error(request, str(error))
        return redirect('eventos:detalle_evento', pk=pk)


class DesinscribirView(View):
    def post(self, request, pk, participante_id):
        try:
            EventoNegocio.desinscribir_participante(pk, participante_id)
            messages.success(request, 'Participante retirado del evento.')
        except ReglaNegocioError as error:
            messages.error(request, str(error))
        return redirect('eventos:detalle_evento', pk=pk)

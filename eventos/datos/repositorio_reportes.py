"""Repositorio para consultas de reportes y estadísticas sin modelos nuevos"""
from django.db.models import Count
from django.utils import timezone

from .models import Deporte, Evento, EventoParticipante, Participante


class ReportesRepository:
    """Consultas agregadas sobre deportes, eventos, participantes e inscripciones"""

    @staticmethod
    def contar_deportes() -> int:
        return Deporte.objects.count()

    @staticmethod
    def contar_eventos() -> int:
        return Evento.objects.count()

    @staticmethod
    def contar_eventos_futuros() -> int:
        return Evento.objects.filter(fecha__gte=timezone.now()).count()

    @staticmethod
    def contar_eventos_pasados() -> int:
        return Evento.objects.filter(fecha__lt=timezone.now()).count()

    @staticmethod
    def contar_participantes() -> int:
        return Participante.objects.count()

    @staticmethod
    def contar_inscripciones() -> int:
        return EventoParticipante.objects.count()

    @staticmethod
    def eventos_por_deporte():
        return Deporte.objects.annotate(total_eventos=Count('eventos')).order_by('-total_eventos', 'nombre')

    @staticmethod
    def inscripciones_por_evento(deporte_id=None):
        queryset = Evento.objects.select_related('deporte').annotate(
            total_inscripciones=Count('participantes')
        )
        if deporte_id is not None:
            queryset = queryset.filter(deporte_id=deporte_id)
        return queryset.order_by('-total_inscripciones', '-fecha')

    @staticmethod
    def participantes_con_mas_eventos(limite: int = 10):
        return (
            Participante.objects.annotate(total_eventos=Count('eventos'))
            .order_by('-total_eventos', 'apellido', 'nombre')[:limite]
        )

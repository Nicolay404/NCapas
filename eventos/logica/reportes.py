"""Operaciones de cálculo y consolidación de reportes"""
from ..datos.repositorio_reportes import ReportesRepository


class ReportesLogica:

    @staticmethod
    def resumen_totales() -> dict:
        total_eventos = ReportesRepository.contar_eventos()
        total_inscripciones = ReportesRepository.contar_inscripciones()
        return {
            'total_deportes': ReportesRepository.contar_deportes(),
            'total_eventos': total_eventos,
            'eventos_futuros': ReportesRepository.contar_eventos_futuros(),
            'eventos_pasados': ReportesRepository.contar_eventos_pasados(),
            'total_participantes': ReportesRepository.contar_participantes(),
            'total_inscripciones': total_inscripciones,
            'promedio_inscripciones': ReportesLogica.promedio_inscripciones_por_evento(
                total_inscripciones, total_eventos
            ),
        }

    @staticmethod
    def promedio_inscripciones_por_evento(total_inscripciones: int, total_eventos: int) -> float:
        if total_eventos <= 0:
            return 0.0
        return round(total_inscripciones / total_eventos, 2)

    @staticmethod
    def listar_eventos_por_deporte():
        return ReportesRepository.eventos_por_deporte()

    @staticmethod
    def listar_inscripciones_por_evento(deporte_id=None):
        return ReportesRepository.inscripciones_por_evento(deporte_id=deporte_id)

    @staticmethod
    def listar_participantes_destacados(limite: int = 10):
        return ReportesRepository.participantes_con_mas_eventos(limite=limite)

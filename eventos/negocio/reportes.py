"""Reglas de negocio para reportes y estadísticas"""
from ..logica.deportes import DeporteLogica
from ..logica.reportes import ReportesLogica
from .errores import ReglaNegocioError


class ReportesNegocio:

    @staticmethod
    def obtener_reporte_general(deporte_id=None) -> dict:
        deporte_seleccionado = None
        if deporte_id is not None:
            deporte_seleccionado = DeporteLogica.buscar(deporte_id)
            if not deporte_seleccionado:
                raise ReglaNegocioError(f"No se encontró el deporte con ID {deporte_id}")

        totales = ReportesLogica.resumen_totales()
        return {
            'totales': totales,
            'deportes_resumen': ReportesLogica.listar_eventos_por_deporte(),
            'eventos_resumen': ReportesLogica.listar_inscripciones_por_evento(deporte_id=deporte_id),
            'participantes_resumen': ReportesLogica.listar_participantes_destacados(),
            'deporte_seleccionado': deporte_seleccionado,
        }

import datetime

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .negocio.deportes import DeporteNegocio
from .negocio.errores import ReglaNegocioError
from .negocio.eventos import EventoNegocio
from .negocio.participantes import ParticipanteNegocio
from .negocio.reportes import ReportesNegocio


class ReportesTests(TestCase):

    def setUp(self):
        self.futbol = DeporteNegocio.crear('Fútbol')
        self.natacion = DeporteNegocio.crear('Natación')

        self.p1 = ParticipanteNegocio.crear('Ana', 'Paz', 'ana@correo.com')
        self.p2 = ParticipanteNegocio.crear('Luis', 'Vera', 'luis@correo.com')

        self.e1 = EventoNegocio.crear(
            'Torneo Apertura',
            self.futbol.pk,
            timezone.now() + datetime.timedelta(days=4),
            'Estadio Norte',
        )
        self.e2 = EventoNegocio.crear(
            'Copa Acuática',
            self.natacion.pk,
            timezone.now() + datetime.timedelta(days=8),
            'Piscina Olímpica',
        )

        EventoNegocio.inscribir_participante(self.e1.pk, self.p1.pk, 'INS-01')
        EventoNegocio.inscribir_participante(self.e1.pk, self.p2.pk, 'INS-02')
        EventoNegocio.inscribir_participante(self.e2.pk, self.p1.pk, 'INS-03')

    def test_totales_generales_en_negocio(self):
        reporte = ReportesNegocio.obtener_reporte_general()
        totales = reporte['totales']
        self.assertEqual(totales['total_deportes'], 2)
        self.assertEqual(totales['total_eventos'], 2)
        self.assertEqual(totales['eventos_futuros'], 2)
        self.assertEqual(totales['eventos_pasados'], 0)
        self.assertEqual(totales['total_participantes'], 2)
        self.assertEqual(totales['total_inscripciones'], 3)
        self.assertEqual(totales['promedio_inscripciones'], 1.5)

    def test_filtro_por_deporte_y_validacion(self):
        reporte = ReportesNegocio.obtener_reporte_general(deporte_id=self.futbol.pk)
        self.assertEqual(reporte['deporte_seleccionado'].pk, self.futbol.pk)
        self.assertEqual(reporte['eventos_resumen'].count(), 1)
        self.assertEqual(reporte['eventos_resumen'].first().total_inscripciones, 2)

        with self.assertRaises(ReglaNegocioError):
            ReportesNegocio.obtener_reporte_general(deporte_id=9999)

    def test_vista_reportes_responde_y_filtra(self):
        respuesta = self.client.get(reverse('eventos:panel_reportes'))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'Reportes y Estadísticas')
        self.assertContains(respuesta, 'Torneo Apertura')
        self.assertContains(respuesta, 'Copa Acuática')

        filtrada = self.client.get(reverse('eventos:panel_reportes'), {'deporte': self.natacion.pk})
        self.assertEqual(filtrada.status_code, 200)
        self.assertContains(filtrada, 'Copa Acuática')
        self.assertNotContains(filtrada, 'Torneo Apertura')

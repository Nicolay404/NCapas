import datetime

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .datos.modelos_asistencia import Asistencia
from .negocio.asistencia import AsistenciaNegocio
from .negocio.deportes import DeporteNegocio
from .negocio.errores import ReglaNegocioError
from .negocio.eventos import EventoNegocio
from .negocio.participantes import ParticipanteNegocio


class AsistenciaTests(TestCase):

    def setUp(self):
        deporte = DeporteNegocio.crear('Fútbol')
        self.evento = EventoNegocio.crear('Final', deporte.pk, timezone.now() + datetime.timedelta(days=2), 'Estadio')
        self.ana = ParticipanteNegocio.crear('Ana', 'Paz', 'ana@correo.com')
        self.luis = ParticipanteNegocio.crear('Luis', 'Gil', 'luis@correo.com')
        EventoNegocio.inscribir_participante(self.evento.pk, self.ana.pk)

    def test_marca_checkin_de_inscrito(self):
        self.assertTrue(AsistenciaNegocio.marcar_checkin(self.evento.pk, self.ana.pk))
        asistentes = AsistenciaNegocio.obtener_asistentes(self.evento.pk)
        self.assertEqual([a.inscripcion.participante for a in asistentes], [self.ana])

    def test_no_duplica_checkin(self):
        AsistenciaNegocio.marcar_checkin(self.evento.pk, self.ana.pk)
        with self.assertRaises(ReglaNegocioError):
            AsistenciaNegocio.marcar_checkin(self.evento.pk, self.ana.pk)
        self.assertEqual(Asistencia.objects.count(), 1)

    def test_no_marca_a_no_inscrito(self):
        with self.assertRaises(ReglaNegocioError):
            AsistenciaNegocio.marcar_checkin(self.evento.pk, self.luis.pk)
        self.assertEqual(Asistencia.objects.count(), 0)

    def test_evento_o_participante_inexistente(self):
        with self.assertRaises(ReglaNegocioError):
            AsistenciaNegocio.marcar_checkin(9999, self.ana.pk)
        with self.assertRaises(ReglaNegocioError):
            AsistenciaNegocio.marcar_checkin(self.evento.pk, 9999)

    def test_pagina_y_checkin_por_vista(self):
        url = reverse('eventos:asistencia_evento', args=[self.evento.pk])
        self.assertContains(self.client.get(url), 'Pendiente')
        self.client.post(reverse('eventos:checkin', args=[self.evento.pk, self.ana.pk]))
        self.assertContains(self.client.get(url), 'Asistió')
        respuesta = self.client.post(reverse('eventos:checkin', args=[self.evento.pk, self.ana.pk]), follow=True)
        self.assertContains(respuesta, 'ya hizo check-in')
        self.assertEqual(Asistencia.objects.count(), 1)

    def test_pagina_de_evento_inexistente_da_404(self):
        self.assertEqual(self.client.get(reverse('eventos:asistencia_evento', args=[9999])).status_code, 404)

import datetime

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import EventoParticipante
from .negocio.deportes import DeporteNegocio
from .negocio.eventos import EventoNegocio
from .negocio.participantes import ParticipanteNegocio


class InscripcionTests(TestCase):

    def setUp(self):
        deporte = DeporteNegocio.crear('Fútbol')
        self.evento = EventoNegocio.crear('Final', deporte.pk, timezone.now() + datetime.timedelta(days=2), 'Estadio')
        self.ana = ParticipanteNegocio.crear('Ana', 'Paz', 'ana@correo.com')

    def test_inscribe_desde_la_pagina(self):
        self.client.post(reverse('eventos:inscribir_participante', args=[self.evento.pk]), {'participante': self.ana.pk})
        self.assertTrue(EventoParticipante.objects.filter(evento=self.evento, participante=self.ana).exists())
        self.assertContains(self.client.get(reverse('eventos:detalle_evento', args=[self.evento.pk])), 'ana@correo.com')

    def test_no_inscribe_dos_veces(self):
        url = reverse('eventos:inscribir_participante', args=[self.evento.pk])
        self.client.post(url, {'participante': self.ana.pk})
        respuesta = self.client.post(url, {'participante': self.ana.pk}, follow=True)
        self.assertContains(respuesta, 'ya está inscrito')
        self.assertEqual(EventoParticipante.objects.count(), 1)

    def test_sin_seleccion_muestra_error(self):
        respuesta = self.client.post(reverse('eventos:inscribir_participante', args=[self.evento.pk]), {}, follow=True)
        self.assertContains(respuesta, 'Seleccione un participante')

    def test_quita_inscripcion(self):
        EventoNegocio.inscribir_participante(self.evento.pk, self.ana.pk)
        self.client.post(reverse('eventos:desinscribir_participante', args=[self.evento.pk, self.ana.pk]))
        self.assertEqual(EventoParticipante.objects.count(), 0)

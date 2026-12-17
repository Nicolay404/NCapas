import datetime

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Sancion
from .negocio.deportes import DeporteNegocio
from .negocio.errores import ReglaNegocioError
from .negocio.eventos import EventoNegocio
from .negocio.participantes import ParticipanteNegocio
from .negocio.sanciones import SancionNegocio


class SancionesTests(TestCase):

    def setUp(self):
        self.deporte = DeporteNegocio.crear('Atletismo')
        self.participante = ParticipanteNegocio.crear('Carlos', 'Ruiz', 'carlos@correo.com')
        self.evento = EventoNegocio.crear(
            'Maratón 10K',
            self.deporte.pk,
            timezone.now() + datetime.timedelta(days=5),
            'Parque Central',
        )
        self.sancion = SancionNegocio.crear(
            evento_id=self.evento.pk,
            participante_id=self.participante.pk,
            tipo='amonestacion',
            gravedad='leve',
            motivo='  Salida en falso  ',
            descripcion='  Primer aviso  ',
        )

    def test_crea_y_limpia_sancion(self):
        self.assertEqual(self.sancion.motivo, 'Salida en falso')
        self.assertEqual(self.sancion.descripcion, 'Primer aviso')
        self.assertTrue(self.sancion.activa)

    def test_valida_reglas_de_negocio(self):
        with self.assertRaises(ReglaNegocioError):
            SancionNegocio.crear(self.evento.pk, self.participante.pk, 'amonestacion', 'leve', '   ')
        with self.assertRaises(ReglaNegocioError):
            SancionNegocio.crear(9999, self.participante.pk, 'amonestacion', 'leve', 'Falta')
        with self.assertRaises(ReglaNegocioError):
            SancionNegocio.crear(self.evento.pk, 9999, 'amonestacion', 'leve', 'Falta')
        with self.assertRaises(ReglaNegocioError):
            SancionNegocio.crear(self.evento.pk, self.participante.pk, 'invalido', 'leve', 'Falta')
        with self.assertRaises(ReglaNegocioError):
            SancionNegocio.crear(self.evento.pk, self.participante.pk, 'amonestacion', 'extrema', 'Falta')

    def test_actualiza_y_elimina_en_negocio(self):
        actualizada = SancionNegocio.actualizar(
            self.sancion.pk,
            tipo='suspension',
            gravedad='grave',
            motivo='Conducta antideportiva',
            descripcion='',
            activa=False,
        )
        self.assertEqual(actualizada.tipo, 'suspension')
        self.assertEqual(actualizada.gravedad, 'grave')
        self.assertEqual(actualizada.motivo, 'Conducta antideportiva')
        self.assertFalse(actualizada.activa)

        self.assertTrue(SancionNegocio.eliminar(self.sancion.pk))
        self.assertFalse(Sancion.objects.filter(pk=self.sancion.pk).exists())

    def test_vistas_sanciones_crud(self):
        for nombre, args in [
            ('lista_sanciones', []),
            ('crear_sancion', []),
            ('detalle_sancion', [self.sancion.pk]),
            ('editar_sancion', [self.sancion.pk]),
            ('eliminar_sancion', [self.sancion.pk]),
        ]:
            with self.subTest(nombre):
                resp = self.client.get(reverse(f'eventos:{nombre}', args=args))
                self.assertEqual(resp.status_code, 200)

        self.client.post(
            reverse('eventos:crear_sancion'),
            {
                'evento': self.evento.pk,
                'participante': self.participante.pk,
                'tipo': 'incidencia',
                'gravedad': 'moderada',
                'motivo': 'Retraso en partida',
                'descripcion': 'Llegó 5 minutos tarde',
                'activa': 'on',
            },
        )
        nueva = Sancion.objects.get(motivo='Retraso en partida')

        self.client.post(
            reverse('eventos:editar_sancion', args=[nueva.pk]),
            {
                'evento': self.evento.pk,
                'participante': self.participante.pk,
                'tipo': 'descalificacion',
                'gravedad': 'grave',
                'motivo': 'Retraso reiterado',
                'descripcion': '',
            },
        )
        nueva.refresh_from_db()
        self.assertEqual(nueva.tipo, 'descalificacion')
        self.assertFalse(nueva.activa)

        self.client.post(reverse('eventos:eliminar_sancion', args=[nueva.pk]))
        self.assertFalse(Sancion.objects.filter(pk=nueva.pk).exists())

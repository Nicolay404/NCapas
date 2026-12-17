import datetime

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .datos.modelos_equipos import Equipo
from .negocio.deportes import DeporteNegocio
from .negocio.equipos import EquipoNegocio
from .negocio.errores import ReglaNegocioError
from .negocio.participantes import ParticipanteNegocio
from .negocio.sedes import SedeNegocio


class EquipoTests(TestCase):

    def setUp(self):
        self.futbol = DeporteNegocio.crear('Fútbol')
        self.persona = ParticipanteNegocio.crear('Ana', 'Paz', 'ana@correo.com')
        self.datos = {'nombre': 'Los Andes', 'deporte_id': self.futbol.pk, 'ciudad': 'Loja',
                      'integrantes': [self.persona.pk]}
        self.equipo = EquipoNegocio.crear(**self.datos)

    def assertRechaza(self, **cambios):
        with self.assertRaises(ReglaNegocioError):
            EquipoNegocio.crear(**{**self.datos, 'nombre': 'Otro', 'integrantes': [], **cambios})

    def test_reglas(self):
        self.assertRechaza(nombre='los andes')
        self.assertRechaza(integrantes=[self.persona.pk])
        self.assertRechaza(fecha_fundacion=timezone.localdate() + datetime.timedelta(days=1))

    def test_la_sede_debe_admitir_el_deporte(self):
        natacion = DeporteNegocio.crear('Natación')
        piscina = SedeNegocio.crear(nombre='P', tipo='piscina', direccion='x', ciudad='Loja',
                                    capacidad=10, deportes=[natacion.pk])
        self.assertRechaza(sede_id=piscina.pk)

    def test_no_elimina_un_deporte_con_equipos(self):
        with self.assertRaises(ReglaNegocioError):
            DeporteNegocio.eliminar(self.futbol.pk)

    def test_paginas(self):
        self.assertContains(self.client.get(reverse('eventos:lista_equipos')), 'Los Andes')
        self.assertContains(self.client.get(reverse('eventos:detalle_equipo', args=[self.equipo.pk])), 'Ana Paz')
        self.assertEqual(self.client.get(reverse('eventos:crear_equipo')).status_code, 200)
        for nombre in ('editar_equipo', 'eliminar_equipo'):
            self.assertEqual(self.client.get(reverse(f'eventos:{nombre}', args=[self.equipo.pk])).status_code, 200)

    def test_crear_editar_y_eliminar_desde_la_web(self):
        datos = {'nombre': 'Club Sur', 'deporte': self.futbol.pk, 'ciudad': 'Quito', 'entrenador': '',
                 'fecha_fundacion': '2000-01-01', 'sede': ''}
        self.client.post(reverse('eventos:crear_equipo'), datos)
        equipo = Equipo.objects.get(nombre='Club Sur')
        self.client.post(reverse('eventos:editar_equipo', args=[equipo.pk]), {**datos, 'entrenador': 'Luis'})
        equipo.refresh_from_db()
        self.assertEqual(equipo.entrenador, 'Luis')
        self.client.post(reverse('eventos:eliminar_equipo', args=[equipo.pk]))
        self.assertFalse(Equipo.objects.filter(pk=equipo.pk).exists())

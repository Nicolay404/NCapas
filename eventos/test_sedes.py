from django.test import TestCase
from django.urls import reverse

from .datos.modelos_sedes import Sede
from .negocio.deportes import DeporteNegocio
from .negocio.errores import ReglaNegocioError
from .negocio.sedes import SedeNegocio


class SedeTests(TestCase):

    def setUp(self):
        self.deporte = DeporteNegocio.crear('Fútbol')
        self.datos = {'nombre': 'Estadio Central', 'tipo': 'estadio', 'direccion': 'Av. 1',
                      'ciudad': 'Loja', 'capacidad': 500, 'disponible': True, 'deportes': [self.deporte.pk]}
        self.sede = SedeNegocio.crear(**self.datos)

    def test_no_repite_nombre_en_la_misma_ciudad(self):
        with self.assertRaises(ReglaNegocioError):
            SedeNegocio.crear(**{**self.datos, 'nombre': ' estadio central '})
        SedeNegocio.crear(**{**self.datos, 'ciudad': 'Quito'})

    def test_capacidad_mayor_que_cero(self):
        with self.assertRaises(ReglaNegocioError):
            SedeNegocio.crear(**{**self.datos, 'nombre': 'Otra', 'capacidad': 0})

    def test_busca_y_filtra(self):
        self.assertEqual(SedeNegocio.obtener_todos('loja').count(), 1)
        self.assertEqual(SedeNegocio.obtener_todos('nada').count(), 0)
        self.assertEqual(SedeNegocio.obtener_todos(tipo='piscina').count(), 0)

    def test_paginas(self):
        self.assertContains(self.client.get(reverse('eventos:lista_sedes')), 'Estadio Central')
        self.assertContains(self.client.get(reverse('eventos:detalle_sede', args=[self.sede.pk])), 'Fútbol')
        for nombre in ('editar_sede', 'eliminar_sede'):
            self.assertEqual(self.client.get(reverse(f'eventos:{nombre}', args=[self.sede.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('eventos:crear_sede')).status_code, 200)
        self.assertEqual(self.client.get(reverse('eventos:detalle_sede', args=[999])).status_code, 404)

    def test_crear_editar_y_eliminar_desde_la_web(self):
        datos = {'nombre': 'Coliseo', 'tipo': 'coliseo', 'direccion': 'Calle 2', 'ciudad': 'Loja',
                 'capacidad': 100, 'deportes': [self.deporte.pk], 'disponible': 'on'}
        self.client.post(reverse('eventos:crear_sede'), datos)
        sede = Sede.objects.get(nombre='Coliseo')
        self.assertEqual(list(sede.deportes.all()), [self.deporte])

        del datos['disponible'], datos['deportes']
        self.client.post(reverse('eventos:editar_sede', args=[sede.pk]), {**datos, 'capacidad': 200})
        sede.refresh_from_db()
        self.assertEqual((sede.capacidad, sede.disponible, sede.deportes.count()), (200, False, 0))

        self.client.post(reverse('eventos:eliminar_sede', args=[sede.pk]))
        self.assertFalse(Sede.objects.filter(pk=sede.pk).exists())

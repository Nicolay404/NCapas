"""Fitness functions: comprueban en cada ejecución las decisiones registradas en docs/adr"""
import ast
import re
from pathlib import Path

from django.conf import settings
from django.contrib import admin
from django.db import IntegrityError, transaction
from django.test import RequestFactory, SimpleTestCase, TestCase

from .models import Deporte

RAIZ = Path(__file__).parent
PROYECTO = RAIZ.parent


def importaciones(capa):
    """(archivo, módulo, nivel) de cada import de una capa"""
    for archivo in (RAIZ / capa).rglob('*.py'):
        for nodo in ast.walk(ast.parse(archivo.read_text(encoding='utf-8'))):
            if isinstance(nodo, ast.ImportFrom):
                yield archivo.name, nodo.module or '', nodo.level
            elif isinstance(nodo, ast.Import):
                for alias in nodo.names:
                    yield archivo.name, alias.name, 0


class CapasTests(SimpleTestCase):
    """ADR-0003"""

    def test_las_capas_no_se_importan_con_rutas_absolutas(self):
        # Un import absoluto esquivaría la comprobación de dependencias de tests.py
        for capa in ('presentacion', 'negocio', 'logica', 'datos'):
            for archivo, modulo, nivel in importaciones(capa):
                with self.subTest(f'{capa}/{archivo}: {modulo}'):
                    self.assertFalse(nivel == 0 and modulo.split('.')[0] == 'eventos')

    def test_solo_datos_usa_el_orm(self):
        for capa in ('presentacion', 'negocio', 'logica'):
            for archivo, modulo, _ in importaciones(capa):
                with self.subTest(f'{capa}/{archivo}: {modulo}'):
                    self.assertFalse(modulo.startswith('django.db'))
            for ruta in (RAIZ / capa).rglob('*.py'):
                with self.subTest(f'{capa}/{ruta.name}: .objects'):
                    self.assertNotIn('.objects.', ruta.read_text(encoding='utf-8'))


class AdminSoloLecturaTests(SimpleTestCase):
    """ADR-0004"""

    def test_el_panel_no_puede_saltarse_las_reglas(self):
        peticion = RequestFactory().get('/admin/')
        propios = [m for modelo, m in admin.site._registry.items() if modelo._meta.app_label == 'eventos']
        self.assertTrue(propios)
        for modelo_admin in propios:
            with self.subTest(type(modelo_admin).__name__):
                self.assertFalse(modelo_admin.has_add_permission(peticion))
                self.assertFalse(modelo_admin.has_change_permission(peticion))
                self.assertFalse(modelo_admin.has_delete_permission(peticion))


def servicios_compose():
    texto = (PROYECTO / 'docker-compose.yml').read_text(encoding='utf-8')
    bloque = texto.split('\nservices:\n')[1].split('\nnetworks:\n')[0]
    partes = re.split(r'^  (\w+):\n', bloque, flags=re.M)
    return dict(zip(partes[1::2], partes[2::2]))


class TresNodosTests(SimpleTestCase):
    """ADR-0005"""

    def test_solo_el_nodo_web_se_expone(self):
        servicios = servicios_compose()
        self.assertEqual(set(servicios), {'web', 'app', 'db'})
        self.assertEqual([n for n, cuerpo in servicios.items() if 'ports:' in cuerpo], ['web'])

    def test_el_nodo_web_no_alcanza_la_base(self):
        servicios = servicios_compose()
        self.assertNotIn('backend', servicios['web'])
        self.assertNotIn('frontend', servicios['db'])
        self.assertIn('internal: true', (PROYECTO / 'docker-compose.yml').read_text(encoding='utf-8'))


class IntegridadTests(TestCase):
    """ADR-0006"""

    def test_cada_peticion_es_una_transaccion(self):
        self.assertTrue(settings.DATABASES['default']['ATOMIC_REQUESTS'])

    def test_la_base_impide_duplicados_aunque_se_salte_la_regla(self):
        Deporte.objects.create(nombre='Tenis')
        with self.assertRaises(IntegrityError), transaction.atomic():
            Deporte.objects.create(nombre='Tenis')


class RegistroDeDecisionesTests(SimpleTestCase):
    """ADR-0001"""

    def test_cada_adr_tiene_metadatos_y_esta_en_el_indice(self):
        carpeta = PROYECTO / 'docs' / 'adr'
        indice = (carpeta / 'README.md').read_text(encoding='utf-8')
        registros = sorted(carpeta.glob('[0-9]*.md'))
        self.assertGreaterEqual(len(registros), 5)
        for adr in registros:
            texto = adr.read_text(encoding='utf-8')
            with self.subTest(adr.name):
                self.assertIn(adr.name, indice)
                for campo in ('status', 'date', 'decision-makers', 'consulted', 'informed'):
                    self.assertRegex(texto, rf'(?m)^{campo}: \S')
                self.assertIn('### Confirmation', texto)

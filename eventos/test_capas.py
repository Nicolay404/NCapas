"""Pruebas de las capas en nodos distintos (ADR-0007). El recorrido completo con cuatro procesos
se prueba con docker-compose.capas.yml; aquí se comprueba cada pieza."""
import datetime
import pickle

from django.test import SimpleTestCase, TestCase
from django.utils import timezone

from .models import Deporte, Evento, Participante
from .negocio.errores import ReglaNegocioError
from .remoto.cliente import REEMPLAZOS, Reemplazo
from .remoto.instantanea import Instantanea, ListaRemota, convertir, restaurar
from .remoto.servidor import despachar, firmar


class InstantaneaTests(TestCase):

    def setUp(self):
        self.deporte = Deporte.objects.create(nombre='Tenis')
        self.persona = Participante.objects.create(nombre='Ana', apellido='Paz', email='ana@correo.com')
        self.evento = Evento.objects.create(
            nombre='Final', deporte=self.deporte, lugar='Club', fecha=timezone.now() + datetime.timedelta(days=2))
        self.evento.participantes.add(self.persona)

    def test_lleva_campos_relaciones_y_propiedades_sin_tocar_la_base(self):
        copia = pickle.loads(pickle.dumps(convertir(Evento.objects.get(pk=self.evento.pk))))
        with self.assertNumQueries(0):
            self.assertEqual(copia.nombre, 'Final')
            self.assertEqual(copia.deporte.nombre, 'Tenis')
            self.assertEqual(copia.deporte_id, self.deporte.pk)
            self.assertEqual([p.nombre_completo for p in copia.participantes.all()], ['Ana Paz'])
            self.assertEqual(copia.participantes.count(), 1)
            self.assertEqual(str(copia), 'Final - Tenis')

    def test_la_relacion_inversa_viaja_cargada(self):
        copia = convertir(Deporte.objects.get(pk=self.deporte.pk))
        self.assertEqual([e.nombre for e in copia.eventos.all()], ['Final'])

    def test_una_consulta_se_comporta_como_queryset(self):
        lista = convertir(Deporte.objects.all())
        self.assertIsInstance(lista, ListaRemota)
        self.assertEqual((lista.count(), lista.exists(), lista.first().nombre), (1, True, 'Tenis'))
        self.assertFalse(ListaRemota().exists())

    def test_al_volver_hacia_abajo_se_restaura_el_objeto_real(self):
        copia = convertir(self.evento)
        real = restaurar({'evento': copia, 'otros': [copia]})
        self.assertEqual(real['evento'], self.evento)
        self.assertIsNotNone(real['evento']._state)
        self.assertNotIsInstance(real['otros'][0], Instantanea)


class DespachoTests(TestCase):
    SECRETO = 'secreto-de-prueba'

    def llamar(self, modulo, clase, metodo, *args, firma=None, **kwargs):
        cuerpo = pickle.dumps((modulo, clase, metodo, args, kwargs))
        return despachar(cuerpo, firma or firmar(cuerpo, self.SECRETO), 'negocio', self.SECRETO)

    def respuesta(self, *llamada, **kwargs):
        cuerpo, firma = self.llamar(*llamada, **kwargs)
        self.assertEqual(firma, firmar(cuerpo, self.SECRETO))
        return pickle.loads(cuerpo)

    def test_ejecuta_la_llamada_y_devuelve_una_instantanea(self):
        estado, deporte = self.respuesta('eventos.negocio.deportes', 'DeporteNegocio', 'crear', ' Vóley ')
        self.assertEqual((estado, deporte.nombre), ('ok', 'Vóley'))
        self.assertTrue(Deporte.objects.filter(nombre='Vóley').exists())

    def test_una_regla_de_negocio_viaja_como_error_con_su_mensaje(self):
        Deporte.objects.create(nombre='Tenis')
        resultado = self.respuesta('eventos.negocio.deportes', 'DeporteNegocio', 'crear', 'Tenis')
        self.assertEqual(resultado[:2], ('error', ReglaNegocioError.__name__))
        self.assertIn('Ya existe', resultado[2])

    def test_rechaza_una_firma_incorrecta(self):
        with self.assertRaises(PermissionError):
            self.llamar('eventos.negocio.deportes', 'DeporteNegocio', 'obtener_todos', firma='0' * 64)

    def test_solo_atiende_clases_publicas_de_su_propia_capa(self):
        casos = [('eventos.logica.deportes', 'DeporteLogica', 'listar'),
                 ('eventos.negocio.deportes', 'DeporteNegocio', '_existente'),
                 ('eventos.negocio.deportes', 'ReglaNegocioError', 'mensaje'),
                 ('os', 'path', 'join')]
        for caso in casos:
            with self.subTest(caso), self.assertRaises(PermissionError):
                self.llamar(*caso)


class ReemplazoTests(SimpleTestCase):

    def test_cada_nodo_reemplaza_solo_la_capa_de_abajo(self):
        esperado = {
            'presentacion': {'eventos.negocio.eventos': True, 'eventos.negocio.errores': False,
                             'eventos.logica.eventos': False},
            'negocio': {'eventos.logica.eventos': True, 'eventos.logica.utilidades': False,
                        'eventos.negocio.eventos': False},
            'logica': {'eventos.datos.repositories': True, 'eventos.datos.repositorio_sedes': True,
                       'eventos.datos.models': False, 'eventos.datos.modelos_sedes': False,
                       'eventos.logica.eventos': False},
        }
        for rol, casos in esperado.items():
            reemplazo = Reemplazo(*REEMPLAZOS[rol])
            for modulo, debe in casos.items():
                with self.subTest(f'{rol}: {modulo}'):
                    self.assertEqual(reemplazo._reemplaza(modulo), debe)

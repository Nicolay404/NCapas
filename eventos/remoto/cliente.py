"""Lado cliente: cuando la capa de abajo vive en otro nodo, sus clases se reemplazan por proxies

El código de las capas no cambia: sigue haciendo `from ..negocio.eventos import EventoNegocio`.
Según el rol del nodo, ese import entrega la clase real o un proxy que envía la llamada por la red.
"""
import importlib.abc
import importlib.machinery
import json
import pickle
import sys
import types
import urllib.error
import urllib.request

from django.conf import settings

# rol del nodo -> (capa que se reemplaza, módulos que se dejan locales)
REEMPLAZOS = {
    'presentacion': ('negocio', ('errores',)),
    'negocio': ('logica', ('utilidades',)),
    'logica': ('datos', ('models', 'modelos_')),
}
ABAJO = {'presentacion': 'negocio', 'negocio': 'logica', 'logica': 'datos'}


class ErrorRemoto(Exception):
    """Una excepción ocurrida en otro nodo que no es una regla de negocio"""


def _url(capa):
    url = getattr(settings, f'CAPA_URL_{capa.upper()}', '')
    if not url:
        raise ErrorRemoto(f'Falta CAPA_URL_{capa.upper()}: no se sabe dónde está la capa {capa}')
    return url.rstrip('/') + '/_capa/'


def llamar(capa, modulo, clase, metodo, args, kwargs):
    from .servidor import firmar
    cuerpo = pickle.dumps((modulo, clase, metodo, args, kwargs))
    peticion = urllib.request.Request(
        _url(capa), data=cuerpo, headers={'X-Capa-Firma': firmar(cuerpo, settings.CAPA_SECRETO)})
    print(f'[{settings.CAPA_ROL}] -> {capa}: {clase}.{metodo}', flush=True)
    try:
        with urllib.request.urlopen(peticion, timeout=20) as respuesta:
            datos, firma = respuesta.read(), respuesta.headers.get('X-Capa-Firma')
    except urllib.error.URLError as error:
        raise ErrorRemoto(f'No se pudo llegar a la capa {capa} ({_url(capa)}): {error}') from error
    if firma != firmar(datos, settings.CAPA_SECRETO):
        raise ErrorRemoto(f'La respuesta de la capa {capa} no está firmada con el secreto compartido')
    resultado = pickle.loads(datos)
    if resultado[0] == 'ok':
        return resultado[1]
    _, tipo, mensaje = resultado
    if tipo == 'ReglaNegocioError':
        from ..negocio.errores import ReglaNegocioError
        raise ReglaNegocioError(mensaje)
    raise ErrorRemoto(f'{tipo}: {mensaje}')


def sondear(capa):
    """¿Responde la capa de abajo?"""
    try:
        with urllib.request.urlopen(_url(capa), timeout=5) as respuesta:
            return json.load(respuesta).get('capa') == capa
    except (ErrorRemoto, urllib.error.URLError, ValueError, OSError):
        return False


class ClaseRemota:
    def __init__(self, capa, modulo, clase):
        self._capa, self._modulo, self._clase = capa, modulo, clase

    def __getattr__(self, metodo):
        if metodo.startswith('__'):
            raise AttributeError(metodo)
        return lambda *args, **kwargs: llamar(self._capa, self._modulo, self._clase, metodo, args, kwargs)

    def __repr__(self):
        return f'<{self._clase} remota en la capa {self._capa}>'


class Reemplazo(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def __init__(self, capa, locales):
        self.capa, self.locales = capa, locales

    def _reemplaza(self, nombre):
        partes = nombre.split('.')
        if len(partes) != 3 or partes[:2] != ['eventos', self.capa]:
            return False
        ultimo = partes[2]
        return not any(ultimo == l or (l.endswith('_') and ultimo.startswith(l)) for l in self.locales) \
            and (self.capa != 'datos' or ultimo.startswith('repositor'))

    def find_spec(self, nombre, ruta=None, destino=None):
        return importlib.machinery.ModuleSpec(nombre, self) if self._reemplaza(nombre) else None

    def create_module(self, spec):
        modulo, capa, nombre = types.ModuleType(spec.name), self.capa, spec.name
        cache = {}

        def obtener(clase):
            if clase.startswith('__'):
                raise AttributeError(clase)
            return cache.setdefault(clase, ClaseRemota(capa, nombre, clase))

        modulo.__getattr__ = obtener
        return modulo

    def exec_module(self, modulo):
        pass


def instalar():
    """Se llama al arrancar el nodo. Sin rol (o con rol "todo") el programa funciona como siempre."""
    rol = settings.CAPA_ROL
    if rol not in REEMPLAZOS:
        return
    if not settings.CAPA_SECRETO:
        raise RuntimeError('CAPA_SECRETO es obligatorio cuando las capas se ejecutan en nodos distintos')
    capa, locales = REEMPLAZOS[rol]
    for nombre in [n for n in sys.modules if n.startswith(f'eventos.{capa}.')]:
        if Reemplazo(capa, locales)._reemplaza(nombre):
            del sys.modules[nombre]
    sys.meta_path.insert(0, Reemplazo(capa, locales))

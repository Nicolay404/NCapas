"""Lado servidor: recibe la llamada de la capa de arriba y ejecuta el método en la capa propia"""
import hashlib
import hmac
import importlib
import inspect
import pickle

from django.conf import settings
from django.db import connection, transaction
from django.http import Http404, HttpResponse, HttpResponseForbidden, JsonResponse
from django.views.decorators.csrf import csrf_exempt

from . import cliente
from .instantanea import convertir, restaurar

PREFIJOS = {
    'negocio': 'eventos.negocio.',
    'logica': 'eventos.logica.',
    'datos': 'eventos.datos.repositor',
}


def firmar(cuerpo, secreto):
    return hmac.new(secreto.encode(), cuerpo, hashlib.sha256).hexdigest()


def despachar(cuerpo, firma, rol, secreto):
    """Devuelve (cuerpo, firma) de la respuesta. Falla con PermissionError si la firma no coincide."""
    if not hmac.compare_digest(firma or '', firmar(cuerpo, secreto)):
        raise PermissionError('firma inválida')
    modulo, clase, metodo, args, kwargs = pickle.loads(cuerpo)
    try:
        if not modulo.startswith(PREFIJOS[rol]) or metodo.startswith('_'):
            raise PermissionError(f'{modulo}.{clase}.{metodo} no pertenece a la capa {rol}')
        objetivo = getattr(importlib.import_module(modulo), clase)
        if not inspect.isclass(objetivo) or objetivo.__module__ != modulo:
            raise PermissionError(f'{clase} no es una clase de {modulo}')
        if rol == 'datos':
            args, kwargs = restaurar(args), restaurar(kwargs)
        print(f'[{rol}] {clase}.{metodo}', flush=True)
        respuesta = ('ok', convertir(getattr(objetivo, metodo)(*args, **kwargs)))
    except PermissionError:
        raise
    except Exception as error:
        if rol == 'datos' and connection.in_atomic_block:
            transaction.set_rollback(True)
        print(f'[{rol}] {clase}.{metodo} -> {type(error).__name__}: {error}', flush=True)
        respuesta = ('error', type(error).__name__, str(error))
    salida = pickle.dumps(respuesta)
    return salida, firmar(salida, secreto)


@csrf_exempt
def capa(request):
    """GET: estado del nodo y de la capa de abajo. POST: ejecutar una llamada."""
    rol = settings.CAPA_ROL
    if rol not in PREFIJOS:
        raise Http404
    if request.method == 'GET':
        abajo = {'negocio': 'logica', 'logica': 'datos'}.get(rol)
        return JsonResponse({'capa': rol, 'abajo': abajo, 'abajo_responde': cliente.sondear(abajo) if abajo else None})
    if request.method != 'POST':
        return HttpResponse(status=405)
    try:
        cuerpo, firma = despachar(request.body, request.headers.get('X-Capa-Firma'), rol, settings.CAPA_SECRETO)
    except PermissionError as error:
        return HttpResponseForbidden(str(error))
    respuesta = HttpResponse(cuerpo, content_type='application/octet-stream')
    respuesta['X-Capa-Firma'] = firma
    return respuesta

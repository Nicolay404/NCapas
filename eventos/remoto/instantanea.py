"""Objetos que viajan entre nodos.

Un objeto del ORM no puede salir del nodo de Datos tal cual: al pedirle una relación intentaría
consultar una base que el otro nodo no tiene. Antes de enviarlo se convierte en una Instantanea,
un objeto simple con sus campos, sus relaciones ya cargadas y sus propiedades ya calculadas.
Cuando una Instantanea vuelve hacia abajo, el nodo de Datos la reemplaza por el objeto real.
"""
import functools

from django.apps import apps
from django.db import models

NIVEL = 2  # cuántas relaciones seguidas se cargan (objeto, sus relaciones y las de estas)


class ListaRemota(list):
    """Resultado de una consulta: se comporta como el QuerySet que usan las plantillas y las reglas"""

    def count(self, *valor):
        return list.count(self, *valor) if valor else len(self)

    def exists(self):
        return bool(self)

    def all(self):
        return self

    def first(self):
        return self[0] if self else None

    def last(self):
        return self[-1] if self else None


class Instantanea:
    def __str__(self):
        return self.__dict__.get('_texto', object.__repr__(self))

    def __repr__(self):
        return f"<Instantanea {self.__dict__.get('_modelo')} pk={self.__dict__.get('pk')}>"

    def __eq__(self, otra):
        return isinstance(otra, Instantanea) and self._modelo == otra._modelo and self.pk == otra.pk

    def __hash__(self):
        return hash((self._modelo, self.pk))


def _de_modelo(objeto, nivel):
    meta = objeto._meta
    datos = {clave: valor for clave, valor in vars(objeto).items() if not clave.startswith('_')}
    datos.update(pk=objeto.pk, _modelo=meta.label, _texto=str(objeto))
    for campo in meta.concrete_fields:
        if campo.choices:
            datos[f'get_{campo.name}_display'] = getattr(objeto, f'get_{campo.name}_display')()
    if nivel > 0:
        for campo in meta.concrete_fields:
            if campo.is_relation:
                relacionado = getattr(objeto, campo.name)
                datos[campo.name] = None if relacionado is None else _de_modelo(relacionado, nivel - 1)
        for campo in meta.many_to_many:
            datos[campo.name] = ListaRemota(_de_modelo(o, nivel - 1) for o in getattr(objeto, campo.name).all())
        for relacion in meta.related_objects:
            nombre = relacion.get_accessor_name()
            if not nombre:
                continue
            if relacion.one_to_one:
                try:
                    datos[nombre] = _de_modelo(getattr(objeto, nombre), nivel - 1)
                except relacion.related_model.DoesNotExist:
                    datos[nombre] = None
            else:
                datos[nombre] = ListaRemota(_de_modelo(o, nivel - 1) for o in getattr(objeto, nombre).all())
    for clase in type(objeto).__mro__:
        if clase in (models.Model, object):
            continue
        for nombre, atributo in vars(clase).items():
            if isinstance(atributo, (property, functools.cached_property)) and not nombre.startswith('_'):
                try:
                    datos.setdefault(nombre, getattr(objeto, nombre))
                except Exception:  # una propiedad que falla no debe impedir enviar el objeto
                    pass
    instantanea = Instantanea()
    instantanea.__dict__.update(datos)
    return instantanea


def convertir(valor, nivel=NIVEL):
    """Prepara un resultado para enviarlo a otro nodo"""
    if isinstance(valor, models.Model):
        return _de_modelo(valor, nivel)
    if isinstance(valor, models.QuerySet):
        return ListaRemota(convertir(v, nivel) for v in valor)
    if isinstance(valor, ListaRemota):
        return ListaRemota(convertir(v, nivel) for v in valor)
    if isinstance(valor, (list, tuple, set)):
        return type(valor)(convertir(v, nivel) for v in valor)
    if isinstance(valor, dict):
        return {clave: convertir(v, nivel) for clave, v in valor.items()}
    return valor


def restaurar(valor):
    """Solo en el nodo de Datos: devuelve el objeto real de cada Instantanea recibida"""
    if isinstance(valor, Instantanea):
        return apps.get_model(valor._modelo).objects.get(pk=valor.pk)
    if isinstance(valor, (list, tuple, set)):
        return type(valor)(restaurar(v) for v in valor)
    if isinstance(valor, dict):
        return {clave: restaurar(v) for clave, v in valor.items()}
    return valor

"""Repositorio para operaciones de acceso a datos de Sancion"""
from typing import Optional
from django.db.models import QuerySet

from .modelos_sanciones import Sancion


class SancionRepository:
    """Repositorio para gestionar sanciones e incidencias en base de datos"""

    @staticmethod
    def get_all() -> QuerySet[Sancion]:
        """Obtener todas las sanciones con sus relaciones"""
        return Sancion.objects.select_related('evento', 'evento__deporte', 'participante').all()

    @staticmethod
    def get_by_id(sancion_id: int) -> Optional[Sancion]:
        """Obtener una sanción por su ID"""
        return (
            Sancion.objects.select_related('evento', 'evento__deporte', 'participante')
            .filter(pk=sancion_id)
            .first()
        )

    @staticmethod
    def get_by_evento(evento_id: int) -> QuerySet[Sancion]:
        """Obtener sanciones asociadas a un evento"""
        return (
            Sancion.objects.filter(evento_id=evento_id)
            .select_related('evento', 'participante')
        )

    @staticmethod
    def get_by_participante(participante_id: int) -> QuerySet[Sancion]:
        """Obtener sanciones asociadas a un participante"""
        return (
            Sancion.objects.filter(participante_id=participante_id)
            .select_related('evento', 'participante')
        )

    @staticmethod
    def create(**datos) -> Sancion:
        """Crear una nueva sanción"""
        return Sancion.objects.create(**datos)

    @staticmethod
    def update(sancion: Sancion, **datos) -> Sancion:
        """Actualizar una sanción existente"""
        for campo, valor in datos.items():
            if valor is not None or campo == 'descripcion':
                setattr(sancion, campo, valor)
        sancion.save()
        return sancion

    @staticmethod
    def delete(sancion_id: int) -> bool:
        """Eliminar una sanción por su ID"""
        eliminadas, _ = Sancion.objects.filter(pk=sancion_id).delete()
        return eliminadas > 0

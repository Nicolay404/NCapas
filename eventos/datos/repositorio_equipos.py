from .modelos_equipos import Equipo


class EquipoRepository:
    """Acceso a datos de los equipos"""

    @staticmethod
    def get_all(texto=None, deporte_id=None):
        equipos = Equipo.objects.select_related('deporte', 'sede').prefetch_related('integrantes')
        if texto:
            equipos = equipos.filter(nombre__icontains=texto) | equipos.filter(ciudad__icontains=texto)
        if deporte_id:
            equipos = equipos.filter(deporte_id=deporte_id)
        return equipos

    @staticmethod
    def get_by_id(equipo_id):
        return EquipoRepository.get_all().filter(pk=equipo_id).first()

    @staticmethod
    def existe(nombre, deporte_id, excluir_id=None):
        return Equipo.objects.filter(nombre__iexact=nombre, deporte_id=deporte_id).exclude(pk=excluir_id).exists()

    @staticmethod
    def existe_con_deporte(deporte_id):
        return Equipo.objects.filter(deporte_id=deporte_id).exists()

    @staticmethod
    def integrante_en_otro_equipo(participante_ids, deporte_id, excluir_id=None):
        """Devuelve (participante_id, nombre del equipo) si alguno ya juega ese deporte en otro equipo"""
        return (Equipo.integrantes.through.objects
                .filter(participante_id__in=participante_ids, equipo__deporte_id=deporte_id)
                .exclude(equipo_id=excluir_id)
                .values_list('participante__nombre', 'equipo__nombre')
                .first())

    @staticmethod
    def create(integrantes=(), **datos):
        equipo = Equipo.objects.create(**datos)
        equipo.integrantes.set(integrantes)
        return equipo

    @staticmethod
    def update(equipo, integrantes=(), **datos):
        for campo, valor in datos.items():
            setattr(equipo, campo, valor)
        equipo.save()
        equipo.integrantes.set(integrantes)
        return equipo

    @staticmethod
    def delete(equipo_id):
        Equipo.objects.filter(pk=equipo_id).delete()

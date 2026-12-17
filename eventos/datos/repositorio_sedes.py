from .modelos_sedes import Sede


class SedeRepository:
    """Acceso a datos de las sedes"""

    @staticmethod
    def get_all(texto=None, tipo=None):
        sedes = Sede.objects.prefetch_related('deportes')
        if texto:
            sedes = sedes.filter(nombre__icontains=texto) | sedes.filter(ciudad__icontains=texto)
        if tipo:
            sedes = sedes.filter(tipo=tipo)
        return sedes

    @staticmethod
    def get_by_id(sede_id):
        return Sede.objects.prefetch_related('deportes').filter(pk=sede_id).first()

    @staticmethod
    def existe(nombre, ciudad, excluir_id=None):
        return Sede.objects.filter(nombre__iexact=nombre, ciudad__iexact=ciudad).exclude(pk=excluir_id).exists()

    @staticmethod
    def create(deportes=(), **datos):
        sede = Sede.objects.create(**datos)
        sede.deportes.set(deportes)
        return sede

    @staticmethod
    def update(sede, deportes=None, **datos):
        for campo, valor in datos.items():
            setattr(sede, campo, valor)
        sede.save()
        if deportes is not None:
            sede.deportes.set(deportes)
        return sede

    @staticmethod
    def delete(sede_id):
        Sede.objects.filter(pk=sede_id).delete()

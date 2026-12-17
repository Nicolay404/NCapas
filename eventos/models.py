"""Django busca los modelos en este archivo. Están definidos en la capa de Acceso a Datos."""
from .datos.modelos_equipos import Equipo
from .datos.modelos_sedes import Sede
from .datos.models import Deporte, Evento, EventoParticipante, Participante
from .datos.modelos_asistencia import Asistencia
from .datos.modelos_sanciones import Sancion
from .datos.modelos_calendario import Encuentro

__all__ = ['Deporte', 'Evento', 'EventoParticipante', 'Participante', 'Sede', 'Sancion', 'Equipo', 'Asistencia', 'Encuentro']

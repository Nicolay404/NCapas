from django.urls import path
from . import views, vistas_asistencia, vistas_calendario, vistas_equipos, vistas_inscripcion, vistas_reportes, vistas_sanciones, vistas_sedes

app_name = 'eventos'

urlpatterns = [
    # Home
    path('', views.home, name='home'),

    # Deportes
    path('deportes/', views.DeporteListView.as_view(), name='lista_deportes'),
    path('deportes/crear/', views.DeporteFormView.as_view(), name='crear_deporte'),
    path('deportes/<int:pk>/', views.DeporteDetailView.as_view(), name='detalle_deporte'),
    path('deportes/<int:pk>/editar/', views.DeporteFormView.as_view(), name='editar_deporte'),
    path('deportes/<int:pk>/eliminar/', views.DeporteDeleteView.as_view(), name='eliminar_deporte'),

    # Participantes
    path('participantes/', views.ParticipanteListView.as_view(), name='lista_participantes'),
    path('participantes/crear/', views.ParticipanteFormView.as_view(), name='crear_participante'),
    path('participantes/<int:pk>/', views.ParticipanteDetailView.as_view(), name='detalle_participante'),
    path('participantes/<int:pk>/editar/', views.ParticipanteFormView.as_view(), name='editar_participante'),
    path('participantes/<int:pk>/eliminar/', views.ParticipanteDeleteView.as_view(), name='eliminar_participante'),

    # Eventos
    path('eventos/', views.EventoListView.as_view(), name='lista_eventos'),
    path('eventos/crear/', views.EventoFormView.as_view(), name='crear_evento'),
    path('eventos/<int:pk>/', views.EventoDetailView.as_view(), name='detalle_evento'),
    path('eventos/<int:pk>/editar/', views.EventoFormView.as_view(), name='editar_evento'),
    path('eventos/<int:pk>/eliminar/', views.EventoDeleteView.as_view(), name='eliminar_evento'),

    # Sedes
    path('sedes/', vistas_sedes.SedeListView.as_view(), name='lista_sedes'),
    path('sedes/crear/', vistas_sedes.SedeFormView.as_view(), name='crear_sede'),
    path('sedes/<int:pk>/', vistas_sedes.SedeDetailView.as_view(), name='detalle_sede'),
    path('sedes/<int:pk>/editar/', vistas_sedes.SedeFormView.as_view(), name='editar_sede'),
    path('sedes/<int:pk>/eliminar/', vistas_sedes.SedeDeleteView.as_view(), name='eliminar_sede'),

    # Sanciones
    path('sanciones/', vistas_sanciones.SancionListView.as_view(), name='lista_sanciones'),
    path('sanciones/crear/', vistas_sanciones.SancionFormView.as_view(), name='crear_sancion'),
    path('sanciones/<int:pk>/', vistas_sanciones.SancionDetailView.as_view(), name='detalle_sancion'),
    path('sanciones/<int:pk>/editar/', vistas_sanciones.SancionFormView.as_view(), name='editar_sancion'),
    path('sanciones/<int:pk>/eliminar/', vistas_sanciones.SancionDeleteView.as_view(), name='eliminar_sancion'),

    # Equipos
    path('equipos/', vistas_equipos.EquipoListView.as_view(), name='lista_equipos'),
    path('equipos/crear/', vistas_equipos.EquipoFormView.as_view(), name='crear_equipo'),
    path('equipos/<int:pk>/', vistas_equipos.EquipoDetailView.as_view(), name='detalle_equipo'),
    path('equipos/<int:pk>/editar/', vistas_equipos.EquipoFormView.as_view(), name='editar_equipo'),
    path('equipos/<int:pk>/eliminar/', vistas_equipos.EquipoDeleteView.as_view(), name='eliminar_equipo'),

    # Reportes
    path('reportes/', vistas_reportes.ReportesDashboardView.as_view(), name='panel_reportes'),
    # Asistencia (check-in)
    path('eventos/<int:pk>/asistencia/', vistas_asistencia.AsistenciaEventoView.as_view(), name='asistencia_evento'),
    path('eventos/<int:pk>/asistencia/<int:participante_id>/checkin/', vistas_asistencia.CheckinView.as_view(), name='checkin'),

    # Calendario y encuentros
    path('calendario/', vistas_calendario.EncuentroListView.as_view(), name='lista_encuentros'),
    path('calendario/crear/', vistas_calendario.EncuentroFormView.as_view(), name='crear_encuentro'),
    path('calendario/<int:pk>/', vistas_calendario.EncuentroDetailView.as_view(), name='detalle_encuentro'),
    path('calendario/<int:pk>/editar/', vistas_calendario.EncuentroFormView.as_view(), name='editar_encuentro'),
    path('calendario/<int:pk>/eliminar/', vistas_calendario.EncuentroDeleteView.as_view(), name='eliminar_encuentro'),

    # Inscripción de participantes en eventos
    path('eventos/<int:pk>/inscribir/', vistas_inscripcion.InscribirView.as_view(), name='inscribir_participante'),
    path('eventos/<int:pk>/desinscribir/<int:participante_id>/', vistas_inscripcion.DesinscribirView.as_view(), name='desinscribir_participante'),
]

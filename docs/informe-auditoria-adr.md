# Informe de auditoría de ADR

**Sistema de Eventos Deportivos** · Arquitectura de Software · Taller #3

| | |
|---|---|
| Fecha | 17 de diciembre de 2026 |
| Equipo | Nicolay Jiménez (`nicolay404`), Rafaella (`rafapalacios5`), María Paula (`mpguallo`), Hugo (`Ado0104`) |
| Repositorio | github.com/Nicolay404/NCapas |
| Referencia | *ADRs: fundamentos, metodologías y batería por estilo* (UTPL, DSOF_4069) |
| Línea base auditada | rama `main`, commit `6ec46e3`, más las correcciones descritas en la sección 4 |

## 1. Resumen ejecutivo

Al iniciar la auditoría el proyecto **no tenía ningún ADR** y presentaba ocho incumplimientos entre lo que declaraba su arquitectura y lo que hacía el código o el despliegue. Se corrigieron los ocho y se registraron **seis ADR** en formato MADR 4.0.0, con un reemplazo de por medio y con pruebas automáticas que verifican las decisiones.

| Indicador | Antes | Después |
|---|---|---|
| ADR registrados | 0 | 6 (uno reemplazado) |
| Fitness functions de arquitectura | 1 parcial | 6 grupos de pruebas |
| Pruebas automáticas | 45 | 53, todas en verde |
| Nodos en el despliegue | 1 proceso y una base sin usar | 3 nodos en 2 redes |
| Caminos de escritura que saltan las reglas desde la web | 1 (`/admin/`) | 0 |

**Dictamen: cumple, con observaciones.** La nota media de los cinco ADR vigentes es **21,8 / 25** (nivel *bueno*, a 0,2 de *sobresaliente*). La diferencia se debe a algo que no puede resolverse escribiendo más texto: **ningún ADR ha pasado todavía por revisión cruzada** de otra persona. La sección 9 indica cómo cerrarlo.

## 2. Alcance y método

1. Revisión del código, la configuración de despliegue, la integración continua y el historial de Git.
2. Comparación con el volumen mínimo del curso (§9.1): de 5 a 7 ADR, al menos uno que reemplace a otro y al menos uno con fitness function real.
3. Calificación de cada ADR con la rúbrica de 25 puntos (§9.2) y la lista de cierre (§7.3).
4. Verificación ejecutando las pruebas en local (SQLite) y dentro de Docker (PostgreSQL).

**Independencia:** los ADR y este informe se redactaron con apoyo de Claude (Anthropic), que además implementó las correcciones. Es por tanto una autoevaluación, con el sesgo que eso implica; las notas deben confirmarse en la revisión cruzada.

## 3. Hallazgos iniciales

| Id | Severidad | Hallazgo | Evidencia |
|---|---|---|---|
| H1 | Alta | No existían ADR ni registro de decisiones. | No había carpeta `docs/`. |
| H2 | Alta | `/admin/` permitía crear, editar y borrar sin pasar por las reglas de Negocio. | Nueve modelos registrados con `ModelAdmin` sin restricciones. |
| H3 | Alta | El despliegue era un solo proceso `runserver` con SQLite; el contenedor de PostgreSQL no se usaba y publicaba el puerto 5432. | `docker-compose.yml`, `settings.py`. |
| H4 | Media | `SECRET_KEY` escrita en el código, `DEBUG=True` fijo y variables de entorno ignoradas. | `settings.py`. |
| H5 | Media | La prueba de dependencias entre capas solo revisaba imports relativos: un import absoluto la esquivaba. | `eventos/tests.py`. |
| H6 | Media | CI no fallaba cuando fallaban las pruebas. | `continue-on-error: true` en `ci.yml`. |
| H7 | Media | Las operaciones de una petición no eran transaccionales. | Sin `ATOMIC_REQUESTS` ni bloques atómicos. |
| H8 | Baja | `.gitignore` excluía `.dockerignore` y `/static`, así que archivos necesarios podían quedar fuera del repositorio. | `.gitignore`. |

## 4. Correcciones aplicadas

| Hallazgo | Corrección | ADR |
|---|---|---|
| H1 | Seis ADR MADR 4.0.0 e índice en `docs/adr/`. | 0001 |
| H2 | Administración en solo lectura. | 0004 |
| H3 | `web` (nginx), `app` (gunicorn) y `db` (PostgreSQL) en dos redes; solo `web` publica puerto. | 0005 |
| H4 | Configuración leída del entorno; `DEBUG=0` en Docker. | 0005 |
| H5 | Nuevas comprobaciones: sin imports absolutos entre capas y ORM solo en Datos. | 0003 |
| H6 | Se eliminó `continue-on-error` del paso de pruebas. | 0001, 0003 |
| H7 | `ATOMIC_REQUESTS` activado y comprobado. | 0006 |
| H8 | Se quitaron ambas exclusiones y se añadió `.dockerignore`. | 0005 |

## 5. Inventario de ADR

| ADR | Decisión | Estado | Fitness function |
|---|---|---|---|
| [0001](adr/0001-registrar-decisiones-con-adr.md) | Registrar decisiones con ADR | proposed | `RegistroDeDecisionesTests` |
| [0002](adr/0002-organizar-en-tres-capas.md) | Tres capas | superseded by ADR-0003 | No tiene |
| [0003](adr/0003-usar-cuatro-capas-cerradas.md) | Cuatro capas cerradas | accepted | `DependenciasEntreCapasTests`, `CapasTests` |
| [0004](adr/0004-aplicar-reglas-en-negocio.md) | Reglas solo en Negocio; admin en lectura | proposed | `AdminSoloLecturaTests` |
| [0005](adr/0005-desplegar-en-tres-nodos.md) | Tres nodos Docker | proposed | `TresNodosTests` |
| [0006](adr/0006-proteger-integridad-con-transacciones.md) | Transacciones y restricciones | proposed | `IntegridadTests` |

Se cumple el volumen de §9.1: seis ADR, un reemplazo (0002 → 0003) y varias fitness functions.

ADR-0002 se escribió **retrospectivamente** para dejar trazado el cambio de tres a cuatro capas; así lo declara su texto.

## 6. Calificación con la rúbrica (§9.2)

C1 significancia y contexto · C2 drivers y opciones · C3 justificación y trade-offs · C4 verificación y trazabilidad · C5 forma, proceso y ciclo de vida.

| ADR | C1 | C2 | C3 | C4 | C5 | Total | Nivel |
|---|---|---|---|---|---|---|---|
| 0001 | 5 | 4 | 5 | 5 | 3 | **22** | Sobresaliente |
| 0002 (reemplazado) | 4 | 3 | 3 | 2 | 3 | **15** | Suficiente |
| 0003 | 5 | 5 | 5 | 5 | 3 | **23** | Sobresaliente |
| 0004 | 4 | 4 | 5 | 5 | 3 | **21** | Bueno |
| 0005 | 5 | 5 | 5 | 5 | 3 | **23** | Sobresaliente |
| 0006 | 4 | 4 | 5 | 4 | 3 | **20** | Bueno |

**Media de vigentes (sin 0002): 21,8. Media de los seis: 20,7.**

Motivos de los puntos descontados:

* **C5 en todos:** no hay revisión cruzada ni consejo recibido; en la mayoría `consulted` es «sin consulta registrada».
* **0002:** registro histórico, sin Confirmation y con drivers poco medibles. Al estar reemplazado no se reescribe.
* **0004 y 0006:** no todos los drivers están expresados como escenarios medibles; en 0006 la prueba cubre un caso de duplicado, no todas las restricciones.

## 7. Lista de cierre (§7.3)

✔ cumple · ◐ parcial · ✘ no cumple

| Criterio | 0001 | 0002 | 0003 | 0004 | 0005 | 0006 |
|---|---|---|---|---|---|---|
| Significancia justificada | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ |
| Contexto neutral; drivers trazables a escenarios o ISO 25010 | ✔ | ◐ | ✔ | ✔ | ✔ | ✔ |
| Dos o más opciones reales del mismo nivel | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ |
| Evidencia para la opción elegida | ◐ | ◐ | ✔ | ✔ | ✔ | ◐ |
| Consecuencias positivas, negativas y trade-off | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ |
| Confirmation accionable | ✔ | ✘ | ✔ | ✔ | ✔ | ✔ |
| Vistas 4+1 y ADR relacionados | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ |
| Metadatos completos | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ |
| Revisado por un par externo | ✘ | ✘ | ✘ | ✘ | ✘ | ✘ |
| Condición o fecha de revisión | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ |

**Antipatrones (§7.2):** no se encontraron alternativas ficticias ni opción única, y todos los ADR vigentes registran consecuencias negativas. No se usaron puntuaciones ponderadas.

## 8. Evidencia de conformidad entre ADR y código

| Comprobación | Resultado |
|---|---|
| `python manage.py test eventos` (local, SQLite) | 53 pruebas, todas correctas |
| La misma suite dentro del nodo `app` (PostgreSQL) | 53 pruebas, todas correctas |
| `python manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes |
| Violación introducida a propósito en una copia: Presentación importa Datos | 2 pruebas fallan, como se esperaba |
| `docker compose ps` | `db` y `app` en estado *healthy*, `web` activo |
| `web` intenta resolver `db` | No resuelve (aislamiento correcto) |
| `app` intenta resolver `db` | Resuelve |
| Motor y modo en `app` | `postgresql`, `DEBUG=False` |
| Páginas principales y archivos estáticos por `localhost:8000` | HTTP 200 |

Para reproducirlo:

```bash
docker compose up -d --build
docker compose ps
docker compose exec app python manage.py test eventos
docker compose exec web getent hosts db    # no debe devolver nada
docker compose exec app getent hosts db    # debe devolver una IP
```

### Relación con la batería del curso

| ADR del curso | Cómo se trata |
|---|---|
| CAP-001 (cuatro capas con inversión de dependencias) | Se evaluó como opción en ADR-0003 y se descartó por costo; queda registrado el trade-off. |
| CAP-002 y CAP-003 (capas cerradas o abiertas) | Capas cerradas, con condición explícita para reconsiderarlo. |
| CAP-005 (frontera transaccional y bloqueo optimista) | Transacción por petición; bloqueo optimista descartado en ADR-0006. |
| NC-001 (tres niveles en subredes separadas) | Aplicado con redes de Docker en ADR-0005. |

## 9. Observaciones abiertas y plan de acción

| Prioridad | Acción | Efecto | Responsable |
|---|---|---|---|
| 1 | Que un integrante distinto del autor revise el pull request con la lista de §7.3 y deje comentarios. | Cambia 0001, 0004, 0005 y 0006 a `accepted`; C5 puede subir a 5 y la media a unos 23,8. | Por asignar |
| 2 | Registrar en `consulted` a quienes opinen en esa revisión. | Metadatos completos. | Por asignar |
| 3 | Avisar al equipo de que `/admin/` quedó en solo lectura también para sus modelos. | Evita sorpresas en la demostración. | Nicolay |
| 4 | Restricción única de fecha, hora y lugar en los encuentros. | Cierra la carrera descrita en ADR-0006. | Rafaella |
| 5 | Decidir si `Evento.lugar` pasa a referirse a una sede y registrarlo en un ADR. | Elimina una inconsistencia de datos. | Nicolay y Rafaella |
| 6 | Añadir autenticación y roles. | Hoy cualquiera que alcance el nodo web puede escribir. | Por decidir |
| 7 | Retirar `venv/` del repositorio. | Reduce el tamaño y el ruido. | Por decidir |

**Límites de esta auditoría:** los tres nodos son contenedores en una sola máquina; no se hicieron pruebas de carga ni de seguridad; las claves de `docker-compose.yml` son de demostración y no hay HTTPS. La rama `feature/inscripcion-eventos`, publicada durante la auditoría y todavía sin integrar en `main`, quedó fuera del alcance.

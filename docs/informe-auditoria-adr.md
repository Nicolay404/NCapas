<div class="portada">

<p class="inst">Universidad Técnica Particular de Loja</p>
<p class="inst">Arquitectura de Software (DSOF_4069)</p>

<h1 class="titulo-portada">Informe de auditoría de ADR</h1>
<p class="sub">Sistema de Eventos Deportivos<br>Taller #3</p>

<p class="etq">Grupo 1</p>
<p class="integrantes">Jiménez Carrión Diego Nicolay<br>Palacios Hidalgo Rafaella Eduarda<br>Guallo Zhapa María Paula<br>Paz Moncayo Hugo Ernesto</p>

<p class="etq">Docente</p>
<p>Mgtr. Wayner Xavier Bustamante Granda</p>

<p class="etq">Repositorio</p>
<p>github.com/Nicolay404/NCapas</p>

<p class="etq">Fecha</p>
<p>18 de diciembre de 2026</p>

</div>

[TOC]

## 1. Introducción

Un ADR (*Architecture Decision Record*) deja por escrito una decisión de arquitectura significativa: el contexto que la motivó, las opciones que se evaluaron, la elegida, sus consecuencias y la forma de comprobar que el código la respeta. El material del curso propone la plantilla MADR 4.0.0 con un Y-statement de resumen y una rúbrica de 25 puntos para evaluarlos.

Este informe audita el cumplimiento de ese enfoque en el Sistema de Eventos Deportivos. Antes de calificar, se corrigió el proyecto en lo que no cumplía, de modo que el informe describe tanto el estado inicial como el final, con la evidencia de cada cambio.

**Convención de lectura.** Los términos dentro de un recuadro, como `settings.py`, son código: nombres de archivos, clases, campos, comandos o valores tal como aparecen en el proyecto. Cuando un nombre lleva un punto, como `Evento.lugar`, la primera parte es el modelo (Evento) y la segunda uno de sus campos (lugar).

## 2. Objetivos

**Objetivo general.** Verificar que el proyecto cumple con las decisiones de arquitectura registradas como ADR y evaluar la calidad de esos registros.

**Objetivos específicos.**

1. Identificar las decisiones arquitectónicas significativas del sistema y registrarlas en formato MADR 4.0.0.
2. Detectar las diferencias entre lo que declara la arquitectura y lo que hacen el código y el despliegue, y corregirlas.
3. Automatizar la comprobación de las decisiones con pruebas (*fitness functions*) que se ejecuten en cada cambio.
4. Calificar cada ADR con la rúbrica del curso e indicar qué falta para alcanzar el nivel sobresaliente.

## 3. Marco de referencia

### 3.1. Plantilla y ciclo de vida

Se usa MADR 4.0.0: contexto y problema, impulsores de la decisión, opciones consideradas, resultado, consecuencias, confirmación, pros y contras, y más información.

Cada ADR empieza con cinco metadatos. Sus nombres van en inglés porque así los define la plantilla:

| Metadato | Qué indica |
|---|---|
| `status` | Estado de la decisión (ver la tabla siguiente). |
| `date` | Fecha de la última actualización. |
| `decision-makers` | Personas que toman la decisión. |
| `consulted` | Personas a las que se pidió opinión antes de decidir. |
| `informed` | Personas a las que se comunica la decisión, sin que opinen sobre ella. |

El estado puede tomar estos valores:

| Estado | Significado |
|---|---|
| `proposed` | Redactado y en revisión. |
| `accepted` | Acordado; desde ese momento no se edita. |
| `superseded by` | Lo sustituye un ADR posterior; ambos se enlazan. |

Un ADR aceptado es inmutable: si la decisión cambia se escribe otro que lo reemplace y solo se actualiza el estado del anterior.

### 3.2. Criterios de evaluación

* **Rúbrica de 25 puntos (§9.2 del material):** cinco criterios de 0 a 5. C1 significancia y contexto; C2 drivers y opciones; C3 justificación y trade-offs; C4 verificación y trazabilidad; C5 forma, proceso y ciclo de vida. Escala: 22 a 25 sobresaliente, 17 a 21 bueno, 12 a 16 suficiente, menos de 12 a rehacer.
* **Lista de cierre (§7.3):** diez comprobaciones por ADR, entre ellas evidencia, confirmación accionable, revisión por un par externo y condición de revisión.
* **Volumen (§9.1):** de cinco a siete ADR por equipo, al menos uno que reemplace a otro y al menos uno con una *fitness function* real.
* **Antipatrones (§7.2):** Fairy Tale, Free Lunch Coupon, Dummy Alternative, Sprint, entre otros.

## 4. Descripción del sistema

### 4.1. Funcionalidad y reparto

Aplicación web en Django 4.2 para gestionar eventos deportivos. Cada funcionalidad la desarrolló una persona en su propia rama y se integró mediante pull request.

| Funcionalidad | Responsable |
|---|---|
| Sedes y escenarios deportivos | Jiménez Carrión Diego Nicolay |
| Equipos y clubes | Jiménez Carrión Diego Nicolay |
| Calendario y programación de encuentros | Palacios Hidalgo Rafaella Eduarda |
| Control de asistencia y acreditación (check-in) | Guallo Zhapa María Paula |
| Inscripción de participantes desde el evento | Guallo Zhapa María Paula |
| Sanciones e incidencias | Paz Moncayo Hugo Ernesto |
| Reportes y estadísticas | Paz Moncayo Hugo Ernesto |

### 4.2. Arquitectura lógica: cuatro capas

La estructura es `Presentación → Negocio → Lógica → Acceso a Datos`, y cada capa solo puede usar la que está justo debajo.

| Capa | Responsabilidad |
|---|---|
| Presentación | Recibe peticiones, procesa formularios y muestra páginas. Solo llama a Negocio. |
| Negocio | Decide si una operación se permite y lanza `ReglaNegocioError`. |
| Lógica | Limpia datos, busca y ejecuta las operaciones. |
| Acceso a Datos | Modelos y consultas. |

### 4.3. Arquitectura física: tres nodos

El despliegue se hace con Docker Compose en tres contenedores. Las cuatro capas lógicas viven dentro del nodo de aplicación; no deben confundirse con los niveles físicos.

| Nodo | Tecnología | Función | Red |
|---|---|---|---|
| Web | nginx | Único puerto publicado (8000); sirve archivos estáticos | frontend |
| Aplicación | Django y gunicorn | Ejecuta las cuatro capas | frontend y backend |
| Datos | PostgreSQL 15 | Persistencia, con volumen | backend (interna) |

### 4.4. Modo con cada capa en su propio nodo

El taller también pide que cada integrante ejecute una capa. Para ello, cada nodo arranca con un rol (`CAPA_ROL`) y sustituye las clases de la capa inmediatamente inferior por proxies que envían la llamada por la red. El código de las capas y de las funcionalidades no cambia. La cadena resultante es:

| Integrante (propuesta) | Capa | Puerto | Llama a |
|---|---|---|---|
| Palacios Hidalgo Rafaella Eduarda | Presentación | 8000 | Negocio |
| Jiménez Carrión Diego Nicolay | Negocio | 8001 | Lógica |
| Guallo Zhapa María Paula | Lógica | 8002 | Datos |
| Paz Moncayo Hugo Ernesto | Acceso a Datos y PostgreSQL | 8003 | Base de datos |

Las llamadas viajan firmadas con un secreto compartido, y los equipos se conectan con una red privada gratuita (ZeroTier). Sin `CAPA_ROL` el programa funciona como antes. El procedimiento está en `docs/capas-distribuidas.md` y la decisión en el ADR-0007.

## 5. Metodología

1. Revisión del código, la configuración de despliegue, la integración continua y el historial de Git.
2. Comparación con el volumen mínimo del curso (§9.1).
3. Registro de las decisiones en ADR y corrección de los incumplimientos.
4. Calificación de cada ADR con la rúbrica (§9.2) y la lista de cierre (§7.3).
5. Verificación ejecutando las pruebas en local (SQLite) y dentro de Docker (PostgreSQL), y provocando una violación para comprobar que las pruebas la detectan.
6. Prueba del modo de capas separadas: cuatro procesos y luego cinco contenedores, recorriendo las funcionalidades principales a través de toda la cadena.

**Independencia.** Los ADR y este informe se redactaron con apoyo de Claude (Anthropic), que además implementó las correcciones. Se trata por tanto de una autoevaluación y las notas deben confirmarse en la revisión cruzada. La decisión y la responsabilidad son del equipo.

## 6. Hallazgos iniciales

La línea base fue la rama `main` en el commit `6ec46e3`.

| Id | Severidad | Hallazgo | Evidencia |
|---|---|---|---|
| H1 | Alta | No existían ADR ni registro de decisiones. | No había carpeta `docs/`. |
| H2 | Alta | El panel `/admin/` permitía crear, editar y borrar sin pasar por las reglas de Negocio. | Nueve modelos registrados sin restricciones. |
| H3 | Alta | El despliegue era un solo proceso `runserver` con SQLite; el contenedor de PostgreSQL no se usaba y publicaba el puerto 5432. | `docker-compose.yml`, `settings.py`. |
| H4 | Media | Clave secreta escrita en el código, `DEBUG=True` fijo y variables de entorno ignoradas. | `settings.py`. |
| H5 | Media | La prueba de dependencias entre capas solo revisaba imports relativos; uno absoluto la esquivaba. | `eventos/tests.py`. |
| H6 | Media | La integración continua no fallaba cuando fallaban las pruebas. | `continue-on-error: true` en `ci.yml`. |
| H7 | Media | Las operaciones de una petición no se agrupaban en una transacción. | Sin `ATOMIC_REQUESTS`. |
| H8 | Baja | `.gitignore` excluía `.dockerignore` y `/static`, de modo que archivos necesarios podían quedar fuera del repositorio. | `.gitignore`. |
| H9 | Media | Las cuatro capas no podían ejecutarse por separado, aunque el taller pide que cada integrante ejecute una capa. | Un solo proceso Django contenía las cuatro. |

## 7. Correcciones aplicadas

| Hallazgo | Corrección | ADR |
|---|---|---|
| H1 | Siete ADR en formato MADR 4.0.0 con su índice en `docs/adr/`. | 0001 |
| H2 | Administración en solo lectura para todos los modelos de la aplicación. | 0004 |
| H3 | Tres contenedores en dos redes; solo el nodo web publica un puerto y la red de datos es interna. | 0005 |
| H4 | Configuración leída del entorno; `DEBUG=0` en Docker. | 0005 |
| H5 | Nuevas pruebas: sin imports absolutos entre capas y ORM solo en Acceso a Datos. | 0003 |
| H6 | Se eliminó `continue-on-error` del paso de pruebas. | 0001 y 0003 |
| H7 | `ATOMIC_REQUESTS` activado y comprobado. | 0006 |
| H8 | Se quitaron ambas exclusiones y se añadió `.dockerignore`. | 0005 |
| H9 | Cada nodo sustituye la capa de abajo por proxies firmados; nuevo archivo de despliegue por capa y guía para el equipo. | 0007 |

Además, la integración continua se ajustó para dejar de usar Python 3.9, que el ejecutor de GitHub (Ubuntu 26.04) ya no ofrece.

## 8. Registro de decisiones

Ubicación: `docs/adr/`. Resumen de cada ADR.

| ADR | Decisión | Estado | Fecha | Prueba que lo verifica |
|---|---|---|---|---|
| 0001 | Registrar las decisiones con ADR | proposed | 2026-12-17 | `RegistroDeDecisionesTests` |
| 0002 | Organizar el sistema en tres capas | superseded by ADR-0003 | 2025-12-16 | No tiene |
| 0003 | Usar cuatro capas estrictamente cerradas | accepted | 2026-12-17 | `DependenciasEntreCapasTests` y `CapasTests` |
| 0004 | Reglas solo en Negocio; administración en solo lectura | proposed | 2026-12-17 | `AdminSoloLecturaTests` |
| 0005 | Desplegar en tres nodos Docker | proposed | 2026-12-17 | `TresNodosTests` |
| 0006 | Una transacción por petición y restricciones en la base | proposed | 2026-12-17 | `IntegridadTests` |
| 0007 | Ejecutar cada capa en su propio nodo, conectadas por red | proposed | 2026-12-18 | `InstantaneaTests`, `DespachoTests`, `ReemplazoTests` |

Se cumple el volumen del curso: siete ADR, un reemplazo (0002 por 0003) y varias *fitness functions*. El ADR-0007 complementa al 0005 en lugar de reemplazarlo, porque el despliegue de tres nodos sigue disponible. El ADR-0002 se escribió retrospectivamente para dejar trazado el cambio de tres a cuatro capas, y así lo declara su texto.

### 8.1. ADR-0001: Registrar las decisiones con ADR

**Contexto.** Cuatro personas, cada una con su asistente de IA, trabajan en paralelo y las decisiones vivían en conversaciones. **Opciones:** no registrar, MADR en el repositorio, documento arc42 completo. **Decisión:** MADR 4.0.0 junto al código. **Consecuencias negativas:** añade un paso a cada cambio estructural y un registro desactualizado puede engañar. **Confirmación:** la prueba falla si hay menos de cinco ADR, si falta un metadato o la sección de confirmación, o si un ADR no está en el índice.

### 8.2. ADR-0002: Organizar el sistema en tres capas (reemplazado)

**Contexto.** Estructura del proyecto base, anterior al equipo de cuatro. **Decisión:** presentación, negocio y acceso a datos. **Motivo del reemplazo:** la capa de negocio mezclaba reglas con limpieza de datos y ejecución, y con cuatro integrantes no permitía que cada uno representara una capa.

### 8.3. ADR-0003: Usar cuatro capas estrictamente cerradas

**Contexto.** Cuatro integrantes, seis funcionalidades en ramas paralelas y una entrega en la que cada persona representa una capa. **Drivers priorizados:** modularidad sin violaciones en integración continua; trabajo en paralelo con archivos propios por funcionalidad; capacidad de prueba; simplicidad. **Opciones:** mantener tres capas, cuatro capas cerradas, cuatro capas con inversión de dependencias. **Decisión:** cuatro capas cerradas. **Trade-off nombrado:** no hay objetos de transferencia (DTO), así que los objetos del ORM llegan hasta las plantillas. **Consecuencias negativas:** métodos pasamanos, las reglas no se prueban sin base de datos y un cambio de modelo puede romper plantillas. **Confirmación:** dos baterías de pruebas, una de dependencias entre capas y otra que prohíbe imports absolutos y el uso del ORM fuera de Acceso a Datos. **Revisión:** si más de la mitad de las consultas de Negocio siguen siendo pasamanos.

### 8.4. ADR-0004: Reglas solo en Negocio y administración en lectura

**Contexto.** Reglas como no inscribir dos veces o no programar en el pasado viven en Negocio, pero el panel de administración escribía directo en los modelos. **Opciones:** repetir las reglas en el panel, dejarlo en solo lectura, eliminarlo. **Decisión:** solo lectura. **Consecuencias negativas:** ya no se corrige un dato desde el panel; la consola de Django sigue pudiendo saltarse las reglas; la aplicación aún no tiene autenticación. **Confirmación:** la prueba recorre todos los modelos registrados y falla si alguno permite crear, cambiar o borrar.

### 8.5. ADR-0005: Desplegar en tres nodos Docker

**Contexto.** El taller exige ejecutar el sistema desde Docker simulando tres nodos. **Drivers:** requisito del taller, seguridad (solo un nodo expuesto), portabilidad y costo nulo. **Opciones:** un solo contenedor, tres contenedores en dos redes, tres máquinas. **Decisión:** tres contenedores en dos redes, siguiendo la idea de niveles separados del catálogo del curso. **Consecuencias negativas:** los tres nodos comparten anfitrión, hay más piezas que depurar, las claves por defecto son de demostración y falta HTTPS. **Confirmación:** prueba sobre la configuración y comprobación manual de que el nodo web no resuelve el nombre de la base.

### 8.6. ADR-0006: Transacción por petición y restricciones en la base

**Contexto.** Las reglas comprueban y luego escriben, de modo que una operación podía quedar a medias y dos peticiones simultáneas podían pasar la misma comprobación. **Opciones:** confiar solo en Negocio, transacción por petición con restricciones de unicidad, bloqueo optimista. **Decisión:** la segunda. **Consecuencias negativas:** el choque de horario de un encuentro no tiene restricción en la base; dos ediciones simultáneas del mismo registro se resuelven con la última; un duplicado detectado solo por la base produce un error 500. **Confirmación:** la prueba exige la transacción por petición y verifica que la base rechaza un duplicado aunque se salte Negocio.

### 8.7. ADR-0007: Ejecutar cada capa en su propio nodo

**Contexto.** El taller pide que cada integrante sea una capa y la ejecute; el equipo está en lugares y redes distintos. Con el ADR-0005 las cuatro capas corren dentro del mismo programa. **Drivers priorizados:** que cada capa se ejecute por separado y la cadena funcione de punta a punta; no reescribir las funcionalidades de otras personas; costo cero; seguridad razonable; que cada persona vea lo que hace su capa. **Opciones:** narrar el reparto sin separar nada, proxies en cada frontera, rehacer cada capa como API REST con objetos de transferencia, gRPC. **Decisión:** proxies en cada frontera, con llamadas firmadas y objetos del ORM convertidos en instantáneas. **Consecuencias negativas:** los mensajes usan `pickle`, de modo que quien conozca el secreto puede ejecutar código en un nodo (solo es aceptable en una red privada de confianza); no hay TLS entre nodos; cada pantalla encadena varias llamadas; la transacción por petición del ADR-0006 pasa a ser una transacción por llamada al nodo de Datos; los nodos de arriba no tienen panel de administración. **Confirmación:** pruebas de la conversión de objetos, del rechazo de firmas falsas y de qué capa reemplaza cada rol, más una prueba de integración con `docker compose`. **Evidencia:** se recorrió la cadena completa con PostgreSQL (crear, editar, borrar, regla rechazada, inscripción, check-in, sedes y reportes).

## 9. Calificación con la rúbrica

| ADR | C1 | C2 | C3 | C4 | C5 | Total | Nivel |
|---|---|---|---|---|---|---|---|
| 0001 | 5 | 4 | 5 | 5 | 3 | 22 | Sobresaliente |
| 0002 (reemplazado) | 4 | 3 | 3 | 2 | 3 | 15 | Suficiente |
| 0003 | 5 | 5 | 5 | 5 | 3 | 23 | Sobresaliente |
| 0004 | 4 | 4 | 5 | 5 | 3 | 21 | Bueno |
| 0005 | 5 | 5 | 5 | 5 | 3 | 23 | Sobresaliente |
| 0006 | 4 | 4 | 5 | 4 | 3 | 20 | Bueno |
| 0007 | 5 | 5 | 5 | 4 | 3 | 22 | Sobresaliente |

**Media de los seis ADR vigentes (sin el 0002): 21,8 sobre 25. Media de los siete: 20,9.**

Motivos de los puntos descontados:

* **C5 en todos:** no hay revisión cruzada ni consejo recibido, y en la mayoría el metadato `consulted` (personas consultadas) dice «sin consulta registrada». El pull request n.º 6, que incorporó los ADR 0001 a 0006, lo fusionó otra integrante, y el n.º 9 (ADR-0007) lo fusionó su propio autor; en ninguno hay reseñas ni comentarios registrados, así que no se toman como evidencia de revisión cruzada.
* **0002:** registro histórico, sin confirmación y con drivers poco medibles. Al estar reemplazado no se reescribe.
* **0004 y 0006:** no todos los drivers se expresan como escenarios medibles; en el 0006 la prueba cubre un caso de duplicado y no todas las restricciones.
* **0007:** la prueba de punta a punta es manual (se ejecuta con `docker compose`) y todavía no se ha probado entre equipos distintos por red; por eso C4 vale 4.

## 10. Lista de cierre (§7.3)

| Criterio | 0001 | 0002 | 0003 | 0004 | 0005 | 0006 | 0007 |
|---|---|---|---|---|---|---|---|
| Significancia justificada | Sí | Sí | Sí | Sí | Sí | Sí | Sí |
| Drivers trazables a escenarios o ISO 25010 | Sí | Parcial | Sí | Sí | Sí | Sí | Sí |
| Dos o más opciones reales del mismo nivel | Sí | Sí | Sí | Sí | Sí | Sí | Sí |
| Evidencia para la opción elegida | Parcial | Parcial | Sí | Sí | Sí | Parcial | Sí |
| Consecuencias positivas y negativas, trade-off | Sí | Sí | Sí | Sí | Sí | Sí | Sí |
| Confirmación accionable | Sí | No | Sí | Sí | Sí | Sí | Parcial |
| Vistas 4+1 y ADR relacionados | Sí | Sí | Sí | Sí | Sí | Sí | Sí |
| Metadatos completos | Sí | Sí | Sí | Sí | Sí | Sí | Sí |
| Revisado por un par externo | No | No | No | No | No | No | No |
| Condición o fecha de revisión | Sí | Sí | Sí | Sí | Sí | Sí | Sí |

**Antipatrones (§7.2).** No se encontraron alternativas ficticias ni opciones únicas, todos los ADR vigentes registran consecuencias negativas y no se usaron puntuaciones ponderadas.

## 11. Verificación y evidencia

Se verificó sobre `main` en el commit `fb568b4`, que ya incluye la inscripción de participantes, los ajustes de integración continua y el modo de capas separadas.

| Comprobación | Resultado |
|---|---|
| Pruebas locales (SQLite) | 66 pruebas, todas correctas |
| Las mismas pruebas dentro de un contenedor (PostgreSQL) | 66 pruebas, todas correctas |
| Verificación de Django y de migraciones pendientes | Sin problemas ni cambios pendientes |
| Violación introducida a propósito en una copia: Presentación importa de Datos | Fallan 2 pruebas, como se esperaba |
| Estado de los contenedores | Base y aplicación en estado saludable, web activo |
| El nodo web intenta resolver el nombre de la base | No resuelve |
| El nodo de aplicación intenta resolver el nombre de la base | Resuelve |
| Motor de base de datos y modo de depuración en la aplicación | PostgreSQL, depuración desactivada |
| Nueve páginas principales y archivos estáticos por el puerto 8000 | Todas responden 200 |
| Integración continua del pull request de las correcciones | Las siete comprobaciones pasaron |
| Modo de capas separadas, cuatro procesos y cinco contenedores con PostgreSQL | Crear, editar y borrar, regla rechazada, inscripción, check-in, sedes y reportes funcionan a través de la cadena |
| Una llamada entre capas sin firma o con firma falsa | Responde 403 |
| Modo de capas separadas entre equipos distintos por red | No probado todavía |

Para reproducirlo:

```
docker compose up -d --build
docker compose ps
docker compose exec app python manage.py test eventos
docker compose exec web getent hosts db
docker compose exec app getent hosts db
```

El cuarto comando no debe devolver nada y el quinto debe devolver una dirección.

### 11.1. Relación con el catálogo del curso

| ADR del catálogo | Tratamiento en este proyecto |
|---|---|
| CAP-001: cuatro capas con inversión de dependencias | Evaluada como opción en el ADR-0003 y descartada por su costo; el trade-off queda registrado. |
| CAP-002 y CAP-003: capas cerradas o abiertas | Capas cerradas, con condición explícita para reconsiderarlo. |
| CAP-005: frontera transaccional y bloqueo optimista | Transacción por petición; el bloqueo optimista se descartó en el ADR-0006. |
| NC-001: tres niveles en subredes separadas | Aplicado con redes de Docker en el ADR-0005. |

## 12. Conclusiones

1. El proyecto no cumplía: carecía de ADR y presentaba nueve diferencias entre lo declarado y lo ejecutado. Las nueve se corrigieron y se verificaron en una máquina.
2. El registro cumple el volumen del curso y su ciclo de vida: siete ADR, un reemplazo y pruebas automáticas para seis de ellos.
3. La nota media de los ADR vigentes es 21,8 sobre 25, a 0,2 del nivel sobresaliente. La diferencia no se resuelve con más texto: falta la revisión cruzada y el consejo de los afectados.
4. Las decisiones dejaron de ser solo documentación: una violación de las capas hace fallar la suite, y la integración continua ya no oculta los fallos.
5. Quedan riesgos conocidos y registrados: no hay autenticación, los tres nodos comparten anfitrión, no hay HTTPS y existe una carrera posible al programar encuentros en el mismo lugar y hora. El modo de capas separadas usa `pickle` y solo es adecuado dentro de una red privada de confianza.

## 13. Recomendaciones y plan de acción

| Prioridad | Acción | Efecto esperado |
|---|---|---|
| 1 | Que un integrante distinto del autor revise cada ADR con la lista de §7.3 y deje comentarios en el pull request. | Los ADR 0001, 0004, 0005, 0006 y 0007 pasan a `accepted`; C5 puede subir a 5 y la media a unos 23,8. |
| 2 | Anotar en cada ADR los nombres de quienes opinen en esa revisión, en el metadato `consulted` (personas consultadas). | Queda constancia del consejo recibido. |
| 3 | Añadir una restricción única de fecha, hora y lugar a los encuentros, coordinada con quien desarrolló el calendario. | Cierra la carrera descrita en el ADR-0006. |
| 4 | Decidir si el lugar de un evento debe elegirse de la lista de sedes registradas y dejarlo en un ADR. Hoy es texto libre (campo `Evento.lugar` en el código). | Evita eventos en lugares que no existen como sede o escritos de varias formas. |
| 5 | Añadir autenticación y roles. | Hoy cualquiera que alcance el nodo web puede escribir. |
| 6 | Retirar la carpeta `venv/` del repositorio. | Menos tamaño y ruido. |
| 7 | Ensayar el modo de capas separadas con los cuatro integrantes conectados por la red privada. | Confirma el ADR-0007 fuera de una sola máquina. |
| 8 | Si el sistema se publica, sustituir `pickle` por una API con objetos de transferencia y TLS, y registrarlo en un ADR que reemplace al 0007. | Elimina el riesgo de ejecución remota de código. |

**Límites de esta auditoría.** Los tres nodos son contenedores en una sola máquina; no se hicieron pruebas de carga ni de seguridad; las claves de `docker-compose.yml` son de demostración y no hay HTTPS.

## 14. Referencias

1. Bustamante Granda, W. X. *ADRs: fundamentos, metodologías y batería por estilo*. Material de la asignatura Arquitectura de Software (DSOF_4069), Universidad Técnica Particular de Loja.
2. MADR 4.0.0: *Markdown Architectural Decision Records*, plantilla oficial.
3. Nygard, M. (2011). *Documenting Architecture Decisions*.
4. Zimmermann, O. (2023). Artículos sobre buenas prácticas, antipatrones y revisión de ADR, citados en el material del curso.
5. ISO/IEC 25010: modelo de calidad del producto de software.

## Anexo A. Archivos entregados

| Ruta | Contenido |
|---|---|
| `docs/adr/README.md` | Registro de decisiones (índice). |
| `docs/adr/0001` a `0006` | Los seis ADR. |
| `eventos/test_arquitectura.py` | *Fitness functions* nuevas. |
| `eventos/tests.py` | Prueba original de dependencias entre capas. |
| `docker-compose.yml`, `deploy/nginx.conf`, `Dockerfile` | Despliegue en tres nodos. |
| `docker-compose.capas.yml`, `deploy/nginx.capas.conf`, `deploy/capas.env.ejemplo` | Despliegue con cada capa en su nodo. |
| `eventos/remoto/` y `eventos/test_capas.py` | Proxies, servidor de capa, conversión de objetos y sus pruebas. |
| `docs/capas-distribuidas.md` | Guía para que cada integrante ejecute su capa. |
| `.github/workflows/ci.yml` | Integración continua. |

---
status: proposed
date: 2026-12-17
decision-makers: Nicolay Jiménez (Nicolay404)
consulted: sin consulta registrada
informed: Rafaella (rafapalacios5), María Paula (mpguallo), Hugo (Ado0104)
---

# ADR-0006: Proteger la integridad con una transacción por petición y restricciones en la base

## Context and Problem Statement

Las reglas de Negocio comprueban y luego escriben (por ejemplo, si ya existe una inscripción). Una operación de varios pasos podía quedar a medias y dos peticiones simultáneas podían pasar la misma comprobación. **Significancia:** integridad de datos, costosa de reparar. **Reversibilidad:** la configuración es reversible; los datos duplicados no. **Interesados:** organizadores y participantes.

## Decision Drivers

1. Fiabilidad: una petición que falla no deja cambios parciales.
2. Integridad: los duplicados de deporte, email, inscripción, sede y equipo son imposibles aun con peticiones simultáneas.
3. Sin tocar el código de cada funcionalidad.

## Considered Options

1. Confiar solo en las comprobaciones de Negocio.
2. `ATOMIC_REQUESTS` más restricciones `UNIQUE` en la base.
3. Bloqueo optimista con número de versión en cada entidad (CAP-005).

## Decision Outcome

Opción elegida: **opción 2, transacción por petición y restricciones de unicidad.**

Cumple los drivers 1 y 2 con una línea de configuración y las restricciones que ya declaran los modelos. La opción 3 detecta además actualizaciones perdidas, pero obliga a cambiar todos los modelos y formularios de las seis funcionalidades (driver 3).

### Consequences

* Good, porque las escrituras de una petición se confirman o se deshacen juntas.
* Good, porque la base es la última barrera frente a duplicados.
* Bad, porque `ATOMIC_REQUESTS` abre una transacción también en las lecturas.
* Bad, porque el choque de horario de un encuentro no tiene restricción en la base: dos peticiones simultáneas aún podrían programar el mismo lugar y hora.
* Bad, porque dos ediciones simultáneas del mismo registro: gana la última.
* Bad, porque un duplicado detectado solo por la base produce un error 500 en vez de un mensaje.

### Confirmation

Fitness function `IntegridadTests`: exige `ATOMIC_REQUESTS` y comprueba que la base rechaza un duplicado aunque se salte Negocio.

## Pros and Cons of the Options

* Solo Negocio: Good, porque no cambia nada. Bad, porque tiene condiciones de carrera.
* Transacción y restricciones: Good, porque es barato. Bad, porque no cubre reglas entre filas.
* Bloqueo optimista: Good, porque evita actualizaciones perdidas. Bad, porque es invasivo.

## More Information

**Y-statement:** En el contexto de reglas que comprueban y luego escriben, frente a cambios parciales y peticiones simultáneas, decidimos usar una transacción por petición y restricciones en la base y no bloqueo optimista, para lograr integridad sin modificar cada funcionalidad, aceptando que algunas carreras siguen sin cubrir.

* **Evidencia:** `IntegridadTests` comprueba que la base rechaza un nombre de deporte duplicado.
* **Nivel de confianza:** media.
* **Condición de revisión:** revisar si varias personas programan a la vez: añadir una restricción única de (fecha, hora, lugar) al encuentro, coordinada con su responsable.
* **Vistas 4+1 afectadas:** de procesos y lógica.
* **ADR relacionados:** ADR-0004 y ADR-0005.
* **Uso de IA:** el borrador de este ADR y de su Confirmation se redactó con Claude (Anthropic) a partir del código y del historial del repositorio. La decisión y la responsabilidad son del equipo.

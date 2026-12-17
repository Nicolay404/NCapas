---
status: proposed
date: 2026-12-17
decision-makers: Nicolay Jiménez (Nicolay404)
consulted: sin consulta registrada
informed: Rafaella (rafapalacios5), María Paula (mpguallo), Hugo (Ado0104)
---

# ADR-0004: Aplicar las reglas solo en la capa de Negocio y dejar el panel de administración en lectura

## Context and Problem Statement

Reglas como «no inscribir dos veces» o «no programar en el pasado» viven en Negocio. El panel `/admin/` de Django escribía directamente en los modelos y permitía saltarlas. **Significancia:** integridad de los datos en todas las funcionalidades. **Reversibilidad:** puerta de dos vías. **Interesados:** organizadores (datos correctos) y equipo.

## Decision Drivers

1. Corrección funcional: el 100 % de las escrituras de la aplicación pasa por Negocio.
2. Seguridad (integridad): validar siempre en el servidor, no solo en el formulario.
3. Esfuerzo: sin duplicar reglas.

## Considered Options

1. Repetir las reglas en `Model.clean()` y en el admin.
2. Panel de administración de solo lectura; escritura solo por las pantallas de la aplicación.
3. Eliminar el panel de administración.

## Decision Outcome

Opción elegida: **opción 2, administración de solo lectura.**

Cierra el camino que evitaba las reglas sin duplicarlas y conserva la consulta y la búsqueda para soporte. La opción 1 duplica reglas que acabarían divergiendo; la 3 pierde una herramienta útil.

### Consequences

* Good, porque hay un único camino de escritura.
* Good, porque una regla nueva se programa una sola vez.
* Bad, porque ya no se corrige un dato desde el panel: hay que hacerlo por la aplicación o por consola.
* Bad, porque comandos como `manage.py shell` siguen pudiendo saltarse las reglas; el control es organizativo.
* Bad, porque la aplicación no tiene todavía autenticación: cualquiera que alcance el nodo web puede escribir.

### Confirmation

Fitness function `AdminSoloLecturaTests`: recorre todos los modelos registrados de la app y falla si alguno permite crear, cambiar o borrar. Las reglas se prueban en `eventos/test*.py`.

## Pros and Cons of the Options

* Duplicar reglas: Good, porque el panel seguiría siendo editable. Bad, porque dos copias divergen.
* Solo lectura: Good, porque es pequeño y comprobable. Bad, porque resta comodidad.
* Sin panel: Good, porque reduce superficie. Bad, porque se pierde la consulta.

## More Information

**Y-statement:** En el contexto de reglas centralizadas en Negocio, frente a un panel de administración que las saltaba, decidimos dejarlo en solo lectura y no duplicar las reglas, para lograr integridad, aceptando menos comodidad para corregir datos.

* **Evidencia:** `AdminSoloLecturaTests` pasa sobre los nueve modelos registrados.
* **Nivel de confianza:** alta.
* **Condición de revisión:** revisar al añadir autenticación y roles: un rol de soporte podría necesitar escritura.
* **Vistas 4+1 afectadas:** lógica y escenarios.
* **ADR relacionados:** ADR-0003 (capa de Negocio) y ADR-0006 (integridad en la base).
* **Uso de IA:** el borrador de este ADR y de su Confirmation se redactó con Claude (Anthropic) a partir del código y del historial del repositorio. La decisión y la responsabilidad son del equipo.

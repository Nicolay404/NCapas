---
status: proposed
date: 2026-12-17
decision-makers: Nicolay Jiménez (Nicolay404)
consulted: sin consulta registrada
informed: Rafaella (rafapalacios5), María Paula (mpguallo), Hugo (Ado0104)
---

# ADR-0001: Registrar las decisiones de arquitectura con ADR

## Context and Problem Statement

Cuatro personas, cada una con su asistente de IA, desarrollan en paralelo sobre el mismo repositorio. Las decisiones vivían en conversaciones y en el README, sin alternativas ni razones. **Significancia:** afecta a todo el equipo y a la forma de cambiar la arquitectura. **Reversibilidad:** puerta de dos vías. **Interesados:** integrantes del equipo y docente evaluador.

## Decision Drivers

1. Trazabilidad (ISO 25010, analizabilidad): de cualquier decisión estructural se encuentran contexto, alternativas y consecuencias en menos de 2 minutos sin preguntar a su autor.
2. Costo de mantenimiento: el registro vive junto al código y se revisa en el mismo pull request.
3. Legible por personas y por asistentes de IA.

## Considered Options

1. Sin registro formal: README y conversaciones.
2. MADR 4.0.0 en `docs/adr/`.
3. Documento arc42 completo.

## Decision Outcome

Opción elegida: **opción 2, MADR 4.0.0 en el repositorio.**

Cumple los tres drivers con poco esfuerzo: es texto plano, se versiona con el código y es la plantilla del curso. La opción 1 falla en trazabilidad; la 3 cuesta más de lo que un proyecto de este tamaño puede mantener.

### Consequences

* Good, porque cada decisión queda con sus alternativas y su costo.
* Good, porque el historial de Git muestra quién la cambió y cuándo.
* Bad, porque añade un paso a cada cambio estructural.
* Bad, porque un registro desactualizado puede engañar más que no tener ninguno.

### Confirmation

Fitness function `RegistroDeDecisionesTests` en `eventos/test_arquitectura.py`: falla si hay menos de 5 ADR, si falta un metadato o la sección Confirmation, o si un ADR no está en el índice. Se ejecuta en CI.

## Pros and Cons of the Options

* Sin registro: Good, porque no cuesta nada. Bad, porque las razones se pierden.
* MADR: Good, porque es breve y verificable. Bad, porque exige disciplina.
* arc42: Good, porque da una visión completa. Bad, porque es extenso y se desactualiza.

## More Information

**Y-statement:** En el contexto de un equipo de cuatro personas que trabaja en paralelo, frente a decisiones que se perdían en conversaciones, decidimos registrar ADR en formato MADR dentro del repositorio y no un documento arc42, para lograr trazabilidad, aceptando un paso más en cada cambio estructural.

* **Evidencia:** la plantilla y el ciclo de vida son los del material del curso (secciones 6 y 9); la comprobación del registro corre en la suite de pruebas.
* **Nivel de confianza:** alta.
* **Condición de revisión:** revisar al terminar el periodo académico o si el equipo deja de actualizar el índice.
* **Vistas 4+1 afectadas:** desarrollo.
* **ADR relacionados:** base de todos los demás.
* **Uso de IA:** el borrador de este ADR y de su Confirmation se redactó con Claude (Anthropic) a partir del código y del historial del repositorio. La decisión y la responsabilidad son del equipo.

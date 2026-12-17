---
status: superseded by ADR-0003
date: 2025-12-16
decision-makers: Nicolay Jiménez (Nicolay404)
consulted: sin consulta registrada
informed: Rafaella (rafapalacios5), María Paula (mpguallo), Hugo (Ado0104)
---

# ADR-0002: Organizar el sistema en tres capas

## Context and Problem Statement

*Registrado retrospectivamente el 2026-12-17: describe la estructura del proyecto base (commits `5a8d42e` a `1fab4f1`).* El proyecto base de eventos deportivos necesitaba separar las páginas del acceso a la base. **Significancia:** define la estructura de todo el código. **Reversibilidad:** cambiarla obliga a mover todos los módulos. **Interesados:** estudiantes y docente.

## Decision Drivers

1. Mantenibilidad (modularidad): cambiar una página no obliga a tocar consultas.
2. Facilidad de aprendizaje: un estudiante ubica dónde va cada cosa siguiendo una guía.

## Considered Options

1. MVT de Django sin capas adicionales.
2. Tres capas: presentación, negocio y acceso a datos.

## Decision Outcome

Opción elegida: **opción 2, tres capas.**

Separa las reglas de las vistas con pocos archivos, algo suficiente para un proyecto base.

### Consequences

* Good, porque las reglas dejan de estar en las vistas.
* Bad, porque la capa de negocio mezclaba reglas con limpieza de datos y ejecución de operaciones.
* Bad, porque con cuatro integrantes, tres capas no permiten que cada uno represente una.

### Confirmation

Sin verificación automática en su momento; esa carencia se corrige en ADR-0003.

## Pros and Cons of the Options

* MVT: Good, porque es lo habitual en Django. Bad, porque las reglas acaban en vistas o modelos.
* Tres capas: Good, porque es simple. Bad, porque la capa de negocio concentra dos responsabilidades.

## More Information

**Y-statement:** En el contexto del proyecto base, frente a la necesidad de separar responsabilidades, se decidió usar tres capas y no el MVT por defecto, para lograr mantenibilidad, aceptando una capa de negocio con dos responsabilidades.

* **Evidencia:** el proyecto base funcionaba con esta estructura (commits `5a8d42e` a `1fab4f1`).
* **Nivel de confianza:** media (decisión heredada).
* **Condición de revisión:** cumplida: el equipo pasó a ser de cuatro personas (ver ADR-0003).
* **Vistas 4+1 afectadas:** lógica y desarrollo.
* **ADR relacionados:** reemplazado por ADR-0003.
* **Uso de IA:** el borrador de este ADR y de su Confirmation se redactó con Claude (Anthropic) a partir del código y del historial del repositorio. La decisión y la responsabilidad son del equipo.

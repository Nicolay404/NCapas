---
status: accepted
date: 2026-12-17
decision-makers: Nicolay Jiménez (Nicolay404)
consulted: sin consulta registrada
informed: Rafaella (rafapalacios5), María Paula (mpguallo), Hugo (Ado0104)
---

# ADR-0003: Usar cuatro capas estrictamente cerradas

## Context and Problem Statement

Reemplaza a ADR-0002. El equipo tiene cuatro integrantes, cada uno representa una capa en la entrega, y seis funcionalidades se desarrollan en ramas paralelas. **Significancia:** determina la estructura de todo el código y el reparto del trabajo. **Reversibilidad:** puerta de una vía en la práctica, porque todas las funcionalidades dependen de ella. **Interesados:** los cuatro integrantes (conflictos de fusión, claridad) y el docente (cumplimiento del taller).

## Decision Drivers

Priorizados:

1. Modularidad: ningún import salta ni sube de capa (0 violaciones en CI).
2. Trabajo en paralelo: cada funcionalidad usa archivos propios; en archivos compartidos solo se agregan líneas.
3. Capacidad de prueba: las reglas se prueban llamando a Negocio, sin HTTP.
4. Simplicidad: sin interfaces ni mapeadores que el equipo no vaya a mantener.

## Considered Options

1. Mantener las tres capas (ADR-0002).
2. Cuatro capas cerradas: Presentación → Negocio → Lógica → Acceso a Datos.
3. Cuatro capas con inversión de dependencias (variante de CAP-001 del curso).

## Decision Outcome

Opción elegida: **opción 2, cuatro capas cerradas.**

Negocio decide si algo se permite (`ReglaNegocioError`); Lógica limpia datos, busca y ejecuta. Cumple el driver 1 con una regla simple y comprobable y el 2 con la convención de un archivo por funcionalidad en cada capa. La opción 3 aísla mejor las reglas de la persistencia, pero exige interfaces, DTO y mapeo que superan el plazo y la experiencia del equipo (driver 4).

**Decisión de mapeo (trade-off):** no hay DTO. Los objetos del ORM que devuelve Datos llegan hasta las plantillas. Presentación no importa los modelos, pero sí conoce sus atributos.

### Consequences

* Good, porque cada integrante tiene una capa con responsabilidad definida.
* Good, porque la regla de dependencias se comprueba sola en cada ejecución.
* Bad, porque hay métodos pasamanos (sinkhole): las consultas simples atraviesan las cuatro capas sin lógica.
* Bad, porque las reglas siguen dependiendo del ORM de forma indirecta: no se prueban sin base de datos.
* Bad, porque cambiar un campo de un modelo puede romper plantillas, porque no hay DTO.

### Confirmation

Fitness functions, ejecutadas en CI:

* `DependenciasEntreCapasTests` (`eventos/tests.py`): cada capa solo importa de la que está debajo.
* `CapasTests` (`eventos/test_arquitectura.py`): sin imports absolutos entre capas; `django.db` y `.objects` solo en Datos.

## Pros and Cons of the Options

* Tres capas: Good, porque no hay que migrar nada. Bad, porque no resuelve el reparto y mezcla responsabilidades.
* Cuatro cerradas: Good, porque la regla es trivial de explicar y verificar. Bad, porque genera pasamanos.
* Con inversión de dependencias: Good, porque el dominio se prueba con dobles. Bad, porque añade indirección que este equipo no alcanza a mantener.

## More Information

**Y-statement:** En el contexto de un equipo de cuatro personas, frente a la necesidad de repartir el trabajo sin mezclar responsabilidades, decidimos usar cuatro capas cerradas y no tres ni una variante con inversión de dependencias, para lograr modularidad verificable, aceptando métodos pasamanos y la falta de DTO.

* **Evidencia:** las seis funcionalidades se integraron en `main` siguiendo las cuatro capas; al introducir a propósito un import de Presentación a Datos, dos pruebas fallaron.
* **Nivel de confianza:** alta para el alcance actual; media si el sistema crece.
* **Condición de revisión:** revisar si más de la mitad de los métodos de consulta de Negocio siguen siendo pasamanos al final del periodo (evaluar capas abiertas para lecturas, como CAP-003), o si se necesita probar reglas sin base de datos.
* **Vistas 4+1 afectadas:** lógica (capas), desarrollo (paquetes) y escenarios.
* **ADR relacionados:** reemplaza a ADR-0002; condiciona ADR-0004 y ADR-0005.
* **Uso de IA:** el borrador de este ADR y de su Confirmation se redactó con Claude (Anthropic) a partir del código y del historial del repositorio. La decisión y la responsabilidad son del equipo.

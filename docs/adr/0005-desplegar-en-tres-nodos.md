---
status: proposed
date: 2026-12-17
decision-makers: Nicolay Jiménez (Nicolay404)
consulted: Docente del curso (enunciado del Taller #3)
informed: Rafaella (rafapalacios5), María Paula (mpguallo), Hugo (Ado0104)
---

# ADR-0005: Desplegar en tres nodos Docker: web, aplicación y datos

## Context and Problem Statement

El taller pide ejecutar el proyecto desde Docker simulando el trabajo en tres nodos. La configuración anterior levantaba `runserver` con SQLite y un PostgreSQL que nadie usaba, con el puerto 5432 publicado. **Significancia:** despliegue, seguridad y operación. **Reversibilidad:** puerta de dos vías mientras no haya datos reales. **Interesados:** docente (demostración), equipo (ejecución local) y organizadores (disponibilidad).

Las capas lógicas de ADR-0003 (*layers*) no son niveles físicos (*tiers*): las cuatro capas viven en el nodo de aplicación.

```mermaid
flowchart LR
  N([Navegador]) -->|:8000| W[web · nginx]
  subgraph frontend
    W -->|:8000| A[app · Django + gunicorn]
  end
  subgraph backend · interna
    A -->|:5432| D[(db · PostgreSQL)]
  end
```

## Decision Drivers

Priorizados:

1. Requisito del taller: tres nodos que se puedan ver con `docker compose ps`.
2. Seguridad (confidencialidad): solo un nodo publica puertos; el nodo web no alcanza la base.
3. Portabilidad: arranca en un equipo limpio con `docker compose up --build`.
4. Costo: sin servicios de pago ni equipos adicionales.

## Considered Options

1. Un solo contenedor con `runserver` y SQLite.
2. Tres contenedores (nginx, Django con gunicorn, PostgreSQL) en dos redes.
3. Tres máquinas virtuales o físicas.

## Decision Outcome

Opción elegida: **opción 2, tres contenedores en dos redes.**

Sigue la idea de NC-001 (niveles separados, solo el web expuesto) con Docker Compose. La opción 1 no cumple los drivers 1 y 2; la 3 da aislamiento real, pero exige infraestructura que el equipo no tiene.

### Consequences

* Good, porque la base de datos no es accesible desde fuera ni desde el nodo web.
* Good, porque los estáticos los sirve nginx y Django corre con `DEBUG=0`.
* Good, porque PostgreSQL se usa de verdad y los datos persisten en un volumen.
* Bad, porque los tres nodos son contenedores en una misma máquina: no hay tolerancia a fallos del equipo anfitrión.
* Bad, porque hay más piezas que configurar y depurar que con `runserver`.
* Bad, porque hay un salto de red más por petición.
* Bad, porque las claves por defecto de `docker-compose.yml` son de demostración; en un entorno real deben venir de variables de entorno o secretos, y falta HTTPS.
* Bad, porque los cambios de código requieren reconstruir la imagen (`--build`).

### Confirmation

Fitness function `TresNodosTests`: hay exactamente `web`, `app` y `db`, solo `web` declara puertos, `web` no está en la red `backend` y esta es interna.

Comprobación manual: `docker compose up -d --build`, `docker compose ps`, y `docker compose exec web getent hosts db` no debe resolver.

## Pros and Cons of the Options

* Un contenedor: Good, porque es simple. Bad, porque no hay nodos y `runserver` no es para producción.
* Tres contenedores: Good, porque separa responsabilidades y redes sin costo. Bad, porque comparten anfitrión.
* Tres máquinas: Good, porque el aislamiento es real. Bad, porque cuesta infraestructura y tiempo.

## More Information

**Y-statement:** En el contexto de una entrega que exige tres nodos desde Docker, frente a una configuración de un solo proceso con la base expuesta, decidimos separar nginx, Django y PostgreSQL en dos redes y no usar máquinas independientes, para lograr aislamiento demostrable sin costo, aceptando que todos comparten anfitrión.

* **Evidencia:** prueba de concepto del 2026-12-17: los tres contenedores arrancan sanos, la aplicación usa PostgreSQL con `DEBUG=0`, las páginas responden 200 y el nodo web no resuelve el nombre `db`.
* **Nivel de confianza:** media: verificado en una sola máquina y sin pruebas de carga.
* **Condición de revisión:** revisar si se necesita más de una instancia de aplicación (ver NC-002) o si el sistema se publica en internet (HTTPS, secretos).
* **Vistas 4+1 afectadas:** física (despliegue), de procesos y desarrollo.
* **ADR relacionados:** ADR-0003 (capas) y ADR-0006 (PostgreSQL y transacciones).
* **Uso de IA:** el borrador de este ADR y de su Confirmation se redactó con Claude (Anthropic) a partir del código y del historial del repositorio. La decisión y la responsabilidad son del equipo.

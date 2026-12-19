---
status: proposed
date: 2026-12-18
decision-makers: Nicolay Jiménez (Nicolay404)
consulted: sin consulta registrada
informed: Rafaella (rafapalacios5), María Paula (mpguallo), Hugo (Ado0104)
---

# ADR-0007: Ejecutar cada capa en su propio nodo, conectadas por red

## Context and Problem Statement

El taller pide que cada integrante sea una capa y que el proyecto se ejecute simulando el trabajo del equipo en nodos. Los cuatro integrantes están en lugares y redes distintos, y cada uno debe ejecutar *su* capa en *su* equipo. Con el ADR-0005 las cuatro capas corren dentro del mismo programa (nodo de aplicación), de modo que nadie puede ejecutar solo una capa.

**Significancia:** cambia la forma de ejecutar todo el sistema y afecta a las siete funcionalidades. **Reversibilidad:** puerta de dos vías, porque el modo anterior se conserva. **Interesados:** los cuatro integrantes (cada uno opera una capa) y el docente (demostración).

## Decision Drivers

Priorizados:

1. Cumplir el requisito: cada capa se ejecuta por separado y la cadena completa funciona de punta a punta.
2. No reescribir las seis funcionalidades de otras personas (ver `AGENTS.md`).
3. Costo cero: solo herramientas gratuitas.
4. Seguridad razonable: una capa no debe aceptar llamadas de cualquiera.
5. Que cada persona vea en su equipo qué hace su capa.

## Considered Options

1. Mantener el despliegue del ADR-0005 y narrar el reparto de capas en el video.
2. Sustituir, en cada nodo, las clases de la capa de abajo por proxies que envían la llamada por red, sin cambiar el código de las capas.
3. Rehacer cada capa como una API REST con objetos de transferencia (DTO).
4. Usar gRPC con contratos y código generado.

## Decision Outcome

Opción elegida: **opción 2, proxies en cada frontera**.

Cada nodo arranca con un rol (`CAPA_ROL`): `presentacion`, `negocio`, `logica` o `datos`. Al arrancar, el nodo sustituye las clases de la capa inmediatamente inferior por proxies. El código sigue haciendo `from ..negocio.eventos import EventoNegocio`; lo que cambia es lo que ese import entrega. La capa de abajo recibe la llamada en `/_capa/`, la ejecuta y devuelve el resultado.

* Las llamadas viajan firmadas con un secreto compartido (HMAC); una firma incorrecta se rechaza antes de procesar nada.
* Un nodo solo atiende clases públicas de su propia capa.
* Los objetos del ORM salen del nodo de Datos como *instantáneas*: sus campos, relaciones y propiedades ya cargados. Al volver hacia abajo se restauran.
* Una regla de negocio rechazada recorre la cadena de vuelta y llega a la pantalla con su mensaje.
* Sin `CAPA_ROL`, el programa funciona como antes. El despliegue del ADR-0005 sigue vigente.

La opción 1 no cumple el driver 1. La 3 y la 4 obligan a reescribir las vistas y las plantillas de todas las funcionalidades (driver 2). Esta es la que menos código ajeno toca.

### Consequences

* Good, porque cada persona ejecuta una capa real en su equipo y ve en sus registros las llamadas que recibe y las que envía.
* Good, porque ninguna funcionalidad cambió: las capas, las vistas y las plantillas son las mismas.
* Good, porque la regla de dependencias entre capas se mantiene y sus pruebas siguen en verde.
* Bad, porque los mensajes se serializan con `pickle`: quien conozca el secreto podría ejecutar código en un nodo. Solo es aceptable dentro de una red privada entre personas de confianza.
* Bad, porque no hay TLS entre nodos; el cifrado lo aporta la red privada (VPN).
* Bad, porque una pantalla provoca varias llamadas encadenadas y cada una añade latencia.
* Bad, porque las instantáneas cargan relaciones hasta dos niveles; una plantilla que pida un tercer nivel mostrará un valor vacío, y cargar relaciones genera consultas adicionales.
* Bad, porque la transacción por petición del ADR-0006 pasa a ser una transacción por llamada al nodo de Datos: una operación de varios pasos puede quedar a medias si falla entre llamadas.
* Bad, porque los nodos de arriba no tienen base de datos: el panel `/admin/` solo funciona en el nodo de Datos, y las sesiones y mensajes van en cookies firmadas.

### Confirmation

* `eventos/test_capas.py`: la instantánea viaja sin consultar la base; el despacho rechaza firmas falsas, métodos privados y clases ajenas a la capa; una regla de negocio viaja con su mensaje; cada rol reemplaza solo la capa de abajo.
* `DependenciasEntreCapasTests` y `CapasTests` siguen pasando, porque el código nuevo está fuera de las cuatro capas.
* Prueba de integración manual: `docker compose -f docker-compose.capas.yml --profile todos up -d --build` y `GET /_capa/` en cada nodo, que indica si responde la capa de abajo.

## Pros and Cons of the Options

* Narrar el reparto: Good, porque no cuesta nada. Bad, porque no hay capas ejecutándose por separado.
* Proxies en cada frontera: Good, porque no toca las funcionalidades. Bad, porque usa `pickle` y es una solución a medida.
* API REST con DTO: Good, porque es el diseño estándar y más seguro. Bad, porque exige reescribir casi toda la presentación.
* gRPC: Good, porque tiene contratos tipados. Bad, porque añade dependencias y generación de código sin ganancia para el taller.

## More Information

**Y-statement:** En el contexto de un equipo a distancia en el que cada integrante debe ejecutar una capa, frente a un programa que corría las cuatro en un solo proceso, decidimos sustituir en cada nodo la capa de abajo por proxies firmados y no reescribir las funcionalidades como APIs, para lograr capas realmente separadas sin tocar el trabajo ajeno, aceptando `pickle`, latencia extra y transacciones por llamada.

* **Evidencia:** prototipo del 2026-12-18: cuatro procesos y luego cinco contenedores con PostgreSQL; se crearon, editaron y rechazaron deportes, se inscribió y acreditó a un participante, se crearon sedes y se consultaron los reportes, todo a través de la cadena. Una regla rechazada llegó a la pantalla.
* **Nivel de confianza:** media: probado en una máquina; la conexión entre equipos distintos depende de la red privada de cada integrante.
* **Condición de revisión:** si el sistema va a producción o a una red no confiable, reemplazar este ADR por uno de API con DTO y TLS.
* **Vistas 4+1 afectadas:** física (cuatro nodos), de procesos (llamadas encadenadas), lógica y desarrollo (paquete `eventos/remoto/`).
* **ADR relacionados:** complementa a ADR-0005 (no lo reemplaza: ese modo sigue disponible); condiciona a ADR-0006 (transacciones); respeta a ADR-0003 (capas cerradas).
* **Uso de IA:** el borrador de este ADR y el prototipo se desarrollaron con Claude (Anthropic). La decisión y la responsabilidad son del equipo.

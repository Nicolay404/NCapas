# Cada capa en su propio equipo

Cada integrante ejecuta **una capa** en su computador. Las cuatro se conectan por una red privada gratuita y forman una cadena:

```
Rafaella          Nicolay           María Paula       Hugo
Presentación  →   Negocio       →   Lógica        →   Datos + PostgreSQL
(navegador)       :8001             :8002             :8003
```

Es una propuesta de reparto; se puede intercambiar. Lo importante: cada nodo solo conoce **la dirección de la capa que tiene debajo**.

## Herramientas (todas gratuitas)

* Docker Desktop.
* ZeroTier One, para unir los cuatro equipos en una red privada. Comprueba en su página los límites vigentes del plan gratuito. Si fallara, Tailscale funciona igual.
* Git, para clonar el proyecto.

## Antes de empezar (una sola vez)

1. **Nicolay** crea una cuenta en my.zerotier.com y una red (*Create A Network*). Copia el *Network ID* y lo comparte.
2. Los cuatro instalan ZeroTier One, eligen *Join Network* con ese ID y marcan la red como **privada**.
3. Nicolay autoriza a los cuatro en la página de la red (casilla *Auth*). Cada uno ve su IP, parecida a `10.147.17.x`. Apúntenlas.
4. Cada uno clona el proyecto y cambia a la rama:

   ```bash
   git clone https://github.com/Nicolay404/NCapas.git
   cd NCapas
   git checkout feature/capas-distribuidas
   ```
5. Cada uno copia `deploy/capas.env.ejemplo` como `.env` en la raíz y lo completa:
   * `CAPA_SECRETO`: **la misma frase en los cuatro**.
   * `CAPA_BIND`: su propia IP de ZeroTier (excepto Rafaella).
   * La dirección de la capa de abajo, según la tabla.

| Quién | Capa | Perfil | `CAPA_URL_...` que necesita |
|---|---|---|---|
| Hugo | Datos | `datos` | ninguna; además `POSTGRES_PASSWORD` |
| María Paula | Lógica | `logica` | `CAPA_URL_DATOS=http://IP_DE_HUGO:8003` |
| Nicolay | Negocio | `negocio` | `CAPA_URL_LOGICA=http://IP_DE_MARIA_PAULA:8002` |
| Rafaella | Presentación | `presentacion` | `CAPA_URL_NEGOCIO=http://IP_DE_NICOLAY:8001` |

## El día de la demostración

Se levanta de abajo hacia arriba. Cada uno ejecuta **solo su perfil**:

```bash
docker compose -f docker-compose.capas.yml --profile datos up -d --build          # Hugo
docker compose -f docker-compose.capas.yml --profile logica up -d --build         # María Paula
docker compose -f docker-compose.capas.yml --profile negocio up -d --build        # Nicolay
docker compose -f docker-compose.capas.yml --profile presentacion up -d --build   # Rafaella
```

**Comprobar la conexión.** Desde cualquier equipo de la red:

```bash
curl http://IP_DE_NICOLAY:8001/_capa/
```

Debe responder `"abajo_responde": true`. Si es `false`, la capa de abajo no es alcanzable desde ese nodo.

**Usar el sistema.** Rafaella abre http://localhost:8000 y trabaja con normalidad: crea un deporte, un evento, inscribe a alguien.

**Qué mostrar cada uno.** Cada capa registra lo que recibe y lo que envía:

```bash
docker compose -f docker-compose.capas.yml --profile NOMBRE_DE_TU_CAPA logs -f NOMBRE_DE_TU_CAPA
```

Verás, por ejemplo, `[negocio] EventoNegocio.crear` seguido de `[negocio] -> logica: EventoLogica.crear`. Para mostrar los datos guardados, Hugo puede ejecutar:

```bash
docker compose -f docker-compose.capas.yml --profile datos exec db psql -U eventos_user -d eventos_db -c "select id, nombre from eventos_deporte;"
```

**Una regla de negocio.** Creen dos veces el mismo deporte: el rechazo nace en Negocio, recorre la cadena de vuelta y aparece en la pantalla de Rafaella.

## Ensayo en una sola máquina

Sin red ni compañeros, para probar o como plan B:

```bash
docker compose -f docker-compose.capas.yml --profile todos up -d --build
```

Levanta las cuatro capas y la base en contenedores separados. La página queda en http://localhost:8000. Para apagar: `docker compose -f docker-compose.capas.yml --profile todos down`.

Nota: este modo y el despliegue de tres nodos (`docker-compose.yml`) usan el mismo puerto 8000; no pueden estar encendidos a la vez.

## Problemas frecuentes

| Síntoma | Causa probable |
|---|---|
| `abajo_responde: false` | La IP del `.env` está mal, el equipo de abajo no ha levantado su capa o el cortafuegos bloquea el puerto. En Windows, la red de ZeroTier debe estar como *privada*. |
| Error al arrancar: `Bind for ... failed` | `CAPA_BIND` es una IP que el equipo no tiene todavía (ZeroTier no está conectado) o el puerto está ocupado. |
| La pantalla dice «No se pudo llegar a la capa ...» | La dirección del `.env` de ese nodo no es correcta. |
| «La respuesta ... no está firmada con el secreto» o error 403 | `CAPA_SECRETO` no es igual en los cuatro equipos. Tras cambiarlo, `docker compose ... up -d --force-recreate`. |
| `.env` ignorado | Debe estar en la raíz del proyecto, junto a `docker-compose.capas.yml`. |

## Seguridad

Las llamadas entre capas llevan una firma con el secreto compartido y solo se aceptan métodos públicos de la propia capa. Aun así, los mensajes usan `pickle`: **quien conozca el secreto puede ejecutar código en los otros nodos**. Por eso solo se usa dentro de la red privada del equipo, y el archivo `.env` nunca se sube a Git. Está explicado en el [ADR-0007](adr/0007-ejecutar-cada-capa-en-su-nodo.md).

# Registro de decisiones (decision log)

Formato MADR 4.0.0. Un ADR aceptado no se edita: si la decisión cambia, se escribe otro que lo reemplace. Uno `proposed` pasa a `accepted` cuando otro integrante aprueba el pull request que lo incluye.

| N.º | Decisión | Estado | Fecha |
|---|---|---|---|
| [0001](0001-registrar-decisiones-con-adr.md) | Registrar las decisiones de arquitectura con ADR | proposed | 2026-12-17 |
| [0002](0002-organizar-en-tres-capas.md) | Organizar el sistema en tres capas | superseded by ADR-0003 | 2025-12-16 |
| [0003](0003-usar-cuatro-capas-cerradas.md) | Usar cuatro capas estrictamente cerradas | accepted | 2026-12-17 |
| [0004](0004-aplicar-reglas-en-negocio.md) | Aplicar las reglas solo en Negocio; administración en lectura | proposed | 2026-12-17 |
| [0005](0005-desplegar-en-tres-nodos.md) | Desplegar en tres nodos Docker | proposed | 2026-12-17 |
| [0006](0006-proteger-integridad-con-transacciones.md) | Transacción por petición y restricciones en la base | proposed | 2026-12-17 |
| [0007](0007-ejecutar-cada-capa-en-su-nodo.md) | Ejecutar cada capa en su propio nodo | proposed | 2026-12-18 |

Informe de auditoría: [../informe-auditoria-adr.md](../informe-auditoria-adr.md).

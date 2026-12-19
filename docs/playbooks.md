# Playbooks de triaje

La columna EDR/XDR relaciona cada paso con funciones habituales de plataformas como CrowdStrike Falcon. Es una equivalencia conceptual: el laboratorio no usa ni ha probado CrowdStrike.

## Fuerza bruta SSH (T1110)

| # | Paso en Wazuh | Equivalente EDR/XDR |
|---|---|---|
| 1 | Abrir el *finding* `Failed authentication attempt` y anotar agente, usuario e IP | Detección y su severidad |
| 2 | Contar los fallos por `source.ip` y `user.name` en la última hora | Búsqueda de eventos |
| 3 | Buscar un login correcto de la misma IP después de los fallos | Cronología del equipo |
| 4 | Comprobar si la IP aparece en otros agentes | Alcance en todos los equipos |
| 5 | Consultar la reputación de la IP si es pública | Inteligencia de amenazas |
| 6 | Si hubo acceso, aislar el equipo | *Network containment* |
| 7 | Cerrar sesiones y rotar contraseña y claves SSH | Respuesta de identidad |
| 8 | Documentar la causa, limitar SSH y cerrar el caso | Cierre y ajuste de la detección |

## Cambio en un archivo vigilado (T1565.001)

| # | Paso en Wazuh | Equivalente EDR/XDR |
|---|---|---|
| 1 | Abrir el *finding* `File modified` y anotar ruta, hora y agente | Detección de integridad |
| 2 | Revisar `file.diff` para ver qué cambió | Detalle del cambio |
| 3 | Comparar `file.hash.sha256` con el valor conocido | Búsqueda por hash |
| 4 | Comprobar propietario, permisos y `file.mtime` | Metadatos del archivo |
| 5 | Confirmar si hubo un cambio autorizado a esa hora | Control de cambios |
| 6 | Buscar accesos y procesos alrededor de esa hora | Árbol de procesos |
| 7 | Si no está autorizado, conservar una copia y restaurar | Sesión de respuesta remota |
| 8 | Buscar el mismo hash en otros agentes y cerrar el caso | Alcance en todos los equipos |

## Servicio detenido (T1489)

| # | Paso en Wazuh | Equivalente EDR/XDR |
|---|---|---|
| 1 | Abrir el *finding* `Lab - cron detenido` y anotar agente y hora | Detección personalizada |
| 2 | Confirmar el estado actual en el siguiente evento | Consulta al equipo |
| 3 | Preguntar si hay mantenimiento en curso | Control de cambios |
| 4 | Revisar `/var/log/cron` y el arranque del servicio | Recogida de evidencias |
| 5 | Buscar accesos SSH y cambios de archivos previos | Cronología del equipo |
| 6 | Revisar si cambió `/etc/cron.d` | Búsqueda de persistencia |
| 7 | Arrancar el servicio; aislar el equipo si hay indicios de ataque | Respuesta remota o contención |
| 8 | Documentar la causa y ajustar la regla si fue un falso positivo | Ajuste de la detección |

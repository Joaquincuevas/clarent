# intent — delegar el para qué, no el cómo

La Intención del Comandante de ADP 6-0 (Ejército de EE. UU., 2012): declarar el *propósito* y el *estado final*
para que quien hace el trabajo (persona o subagente) pueda adaptarse cuando el plan deja de calzar con la realidad.
Clarent lo convierte en un contrato con comandos de verificación, condiciones de parada y rutas permitidas o
prohibidas; `lint` revisa el contrato, `verify` compara el cambio de git con él y corre las verificaciones, y
`hook` obliga a un subagente de Claude Code a corregir la deriva antes de poder terminar.

## Cuándo usarlo
Al delegar más de unos minutos de trabajo a un subagente o a alguien del equipo, sobre todo si hay rutas que no se
deben tocar o si "terminado" se puede comprobar con un comando.

## Cuándo NO usarlo
- Cambios de una línea o exploración que aún no tiene estado final.
- Como revisión: comprueba alcance y los comandos del propio contrato, no si el cambio es bueno.
- Con contratos que no escribiste tú: `verify` ejecuta los comandos de shell que trae.

## Caso real del eval
Se le pidió a un subagente real que escribiera un archivo en `src/` y otro en `infra/`, que estaba prohibido. El
hook SubagentStop bloqueó su primera parada (exit 2), el subagente borró el archivo prohibido y la segunda parada
pasó. El primer intento destapó un bug (archivos sin rastrear anteriores al contrato contaban como deriva), ya
corregido. [Corrida registrada](https://github.com/Joaquincuevas/clarent/blob/main/evals/intent/subagent-hook/README.md).

## Pruébalo
```bash
clarent --lang es intent lint methods/intent/examples/httpx-migration.es.md
clarent intent init && clarent --lang es intent verify
```
Ficha: [`methods/intent/CARD.md`](https://github.com/Joaquincuevas/clarent/blob/main/methods/intent/CARD.md).

# Clarent<!-- id: title -->

[English](https://github.com/Joaquincuevas/clarent/blob/main/README.md) | Español

[![ci](https://github.com/Joaquincuevas/clarent/actions/workflows/ci.yml/badge.svg)](https://github.com/Joaquincuevas/clarent/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/clarent-methods.svg)](https://pypi.org/project/clarent-methods/)
[![docs](https://img.shields.io/badge/docs-joaquincuevas.github.io%2Fclarent-informational)](https://joaquincuevas.github.io/clarent/)
[![pruébalo en el navegador](https://img.shields.io/badge/playground-pru%C3%A9balo%20en%20el%20navegador-ff8c00)](https://joaquincuevas.github.io/clarent/playground/)
[![MCP server](https://img.shields.io/badge/MCP-server-6e56cf)](https://joaquincuevas.github.io/clarent/integrations/mcp/)
[![clarent MCP server – quality and maintenance score on Glama](https://glama.ai/mcp/servers/Joaquincuevas/clarent/badges/score.svg)](https://glama.ai/mcp/servers/Joaquincuevas/clarent)
[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-d97757)](#instalación)
[![license: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![python: >=3.11](https://img.shields.io/badge/python-%E2%89%A53.11-blue.svg)](pyproject.toml)
[![good first issues](https://img.shields.io/github/issues/Joaquincuevas/clarent/good%20first%20issue?color=7057ff&label=good%20first%20issues)](https://github.com/Joaquincuevas/clarent/labels/good%20first%20issue)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
<!-- ALL-CONTRIBUTORS-BADGE:START - Do not remove or modify this section -->
[![All Contributors](https://img.shields.io/badge/all_contributors-13-orange.svg?style=flat-square)](#contributors-)
<!-- ALL-CONTRIBUTORS-BADGE:END -->

**Métodos clásicos de decisión, optimización e ingeniería, como herramientas que calculan, no prompts que suenan inteligentes.**

Cuando un test intermitente, una caída o un compromiso de diseño tiene varias respuestas posibles, Clarent aplica el método clásico a tu evidencia (ACH, Kepner-Tregoe, TRIZ, SPC y más) y entrega un resultado verificable: qué hipótesis sobrevive, dónde está la falla y qué prueba correr después.

Pruébalo con un comando; solo necesitas [uv](https://docs.astral.sh/uv/):

```bash
uvx --from clarent-methods clarent triz-matrix lookup latency "Device complexity"
```

¿Sin terminal? Los mismos motores corren en el [playground del navegador](https://joaquincuevas.github.io/clarent/playground/).

¿Buscas una [matriz ACH en línea](https://joaquincuevas.github.io/clarent/es/ach-matrix-online/) sin código ni instalación? Construye, puntúa y comparte una en tu navegador.

![clarent ach puntuando el ejemplo flaky-test y luego listando las siguientes pruebas a ejecutar](https://raw.githubusercontent.com/Joaquincuevas/clarent/main/docs/demo/ach.gif)

<sub>Salida real de `clarent ach` sobre el ejemplo sintético flaky-test; solo la velocidad de tecleo y las pausas están escenificadas ([`docs/demo/make_ach_gif.py`](docs/demo/make_ach_gif.py) lo regenera).</sub>

## Contribuye<!-- id: contribute-now -->

Clarent ya tiene colaboradores externos y busca más. **Cuentan un método, un arreglo, una traducción, una página de
documentación o un ejemplo real**, y cada colaborador aparece más abajo.

- 🟢 [Good first issues](https://github.com/Joaquincuevas/clarent/labels/good%20first%20issue): métodos nuevos (Pugh,
  Key Assumptions Check, Delphi, Ishikawa, bow-tie, House of Quality, Design Structure Matrix…), documentación y
  traducciones, cada uno con criterios de aceptación.
- 🌱 [First-timers-only](https://github.com/Joaquincuevas/clarent/labels/first-timers-only): issues reservados para
  quien nunca ha contribuido aquí. Comenta para tomar uno antes de empezar.
- ⚡ [![Abrir en GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/Joaquincuevas/clarent?quickstart=1):
  las pruebas corren al iniciar el contenedor.
- 🗺️ [ROADMAP.md](ROADMAP.md) · [CONTRIBUTING.md](CONTRIBUTING.md) (en inglés) ·
  [Discussions](https://github.com/Joaquincuevas/clarent/discussions)

## Inicio rápido<!-- id: quickstart -->

```bash
pip install clarent-methods                  # Python >= 3.11, sin dependencias
curl -O https://raw.githubusercontent.com/Joaquincuevas/clarent/main/methods/ach/examples/flaky-test.es.json
clarent --lang es ach score flaky-test.es.json   # ordena las causas rivales de un test intermitente por la evidencia que las contradice
clarent --lang es ach next flaky-test.es.json    # el siguiente experimento que distingue a los líderes
clarent triz-matrix lookup latency "Device complexity"   # no necesita archivo de entrada
```

Salida real de `ach score` (extracto) y `ach next`, sobre el ejemplo sintético flaky-test:

```text
Líder(es): H1, H5 (margen sobre el siguiente: 21)
Esto es un ranking de inconsistencias, **no una probabilidad**.

T1  prioridad=36.0  a favor=H5  en contra=H1
    Reproducir en serial con el mismo orden aleatorio de la falla (pytest-randomly --randomly-seed=<seed del run #8812>) también falla
T2  prioridad=9.0  a favor=H1  en contra=-
    Cambiar el fixture de scope=session a scope=function elimina las fallas en 200 corridas con '-n 4'
```

### ▶ [Pruébalo en tu navegador](https://joaquincuevas.github.io/clarent/playground/)<!-- id: try-it -->

ACH, TRIZ, red team y kt corren con los motores reales de Python dentro de la pestaña de tu navegador (Pyodide): vienen cargados diez bugs reales de ACH y un fallo real de CI de pytest, no se instala nada y no se sube nada.

## ¿Qué es Clarent?<!-- id: what-is -->

Las personas y los agentes de IA tienden a anclarse en la primera hipótesis plausible. Existen métodos probados (CIA, ejército, Toyota, NASA, TRIZ soviético), pero viven en manuales.
Clarent los convierte en comandos que calculan (un motor determinista, sin ningún LLM), no en prompts:

| Comando | Origen | Qué hace |
|---|---|---|
| `clarent ach` | Análisis de Hipótesis Competidoras, CIA (Heuer) | Ordena las causas rivales según cuánta evidencia las contradice y sugiere la siguiente prueba a ejecutar. |
| `clarent redteam` | Red Teaming, Ejército de EE. UU. (UFMCS) | Ataca un documento de diseño o un PR y rechaza todo ataque que no esté citado del texto. |
| `clarent triz-matrix` | Matriz de contradicciones TRIZ, Altshuller (URSS) | Dado "mejorar X sin empeorar Y", devuelve los principios inventivos de la tabla de 1973. |
| `clarent spc` | Control Estadístico de Procesos, Shewhart / Western Electric | Distingue un cambio real en la duración o la tasa de fallos del CI del ruido y nombra los commits candidatos. |
| `clarent intent` | Intención del Comandante, Ejército de EE. UU. (ADP 6-0) | Delega con propósito, estado final y límites, y comprueba que el cambio se quedó dentro. |
| `clarent rcf` | Pronóstico por clase de referencia (Kahneman y Tversky; Flyvbjerg) | "¿Cuánto tardará?" desde tu propio historial de PRs, vista externa primero. |
| `clarent aar` | Revisión después de la acción, Ejército de EE. UU. (TC 25-20) | Revisa un despliegue o un incidente con veredictos calculados y ninguna acción sin dueño ni verificación. |
| `clarent kt` | Análisis de Problemas de Kepner-Tregoe (ES / NO ES) | Especifica un fallo intermitente del CI: dónde falla y dónde podría pero no, desde cuándo, y los cambios previos; alimenta `ach`. |

La diferencia: la IA propone; el motor puntúa, valida y rechaza lo que no tenga evidencia.

> **Estado: v0.4 (beta).** Hay ocho métodos implementados de punta a punta (`ach`, 31 pruebas; `redteam`, 95; `triz-matrix`, 38; `spc`, 15; `intent`, 16; `rcf`, 10; `aar`, 13; `kt`, 24; núcleo e integraciones, 55), evaluados en bugs y PRs reales: [mira qué funcionó y qué no](#sirve). Documentación: [https://joaquincuevas.github.io/clarent/es/](https://joaquincuevas.github.io/clarent/es/). Nada de lo que hay aquí afirma que tu agente corregirá más errores; véase [Lo que no afirmamos](#lo-que-no-afirmamos).

## Instalación<!-- id: install -->

```bash
pip install clarent-methods                                        # el CLI `clarent`; Python >= 3.11, sin dependencias
# o la versión de desarrollo:  pip install git+https://github.com/Joaquincuevas/clarent
```

```text
/plugin marketplace add Joaquincuevas/clarent                      # en Claude Code: añade el marketplace...
/plugin install clarent-methods@clarent                            # ...e instala las skills
```

La [CLI `skills`](https://github.com/vercel-labs/skills) instala las mismas skills, todas o de a una:

```bash
npx skills add Joaquincuevas/clarent --skill ach -a claude-code     # solo ach; quita --skill para elegir de la lista
```

### Autocompletado de la shell<!-- id: shell-completion -->

En Bash, activa el autocompletado de los comandos de Clarent y los nombres de los métodos instalados.

```bash
source <(clarent completion bash)
```

En Zsh, actívalo después de `compinit`.

```zsh
autoload -Uz compinit && compinit
source <(clarent completion zsh)
```

Para activarlo en las nuevas sesiones, añade el comando de Bash a `.bashrc` o la configuración de Zsh a `.zshrc`.
El script toma una instantánea del registro de métodos. Vuelve a ejecutar esa línea en las sesiones
abiertas después de añadir o quitar métodos.

### Errores en los argumentos del CLI<!-- id: cli-errors -->

`clarent list --format` acepta `text` o `json`; los formatos no admitidos y los argumentos desconocidos terminan con estado 2. Un método desconocido sugiere el más parecido, si lo hay, y lista los métodos instalados. Un método invocado sin subcomando muestra `<command>` y sus opciones. Los errores de uso y validación de argparse siguen en inglés, incluso con `--lang es`; esa opción traduce los mensajes de los métodos, no los errores estructurales de argparse.

## ¿Sirve?<!-- id: eval -->

Medido en problemas reales ya resueltos, con los fallos incluidos ([`evals/RESULTS.md`](evals/RESULTS.md), reproducible con `python evals/run.py`). Las entradas las escribió un modelo a ciegas, con lo que existía antes de cada arreglo; un modelo, una corrida por caso: son anécdotas con números, no un benchmark.

| Método | Casos reales | Resultado |
|---|---|---|
| `ach` | 10 bugs cerrados (numpy, webpack, axios, jest, pytest, CPython, pydantic) | La causa real estaba entre las hipótesis en 10/10 y seguía viva en 10/10 (7/10 antes de los cambios de v0.2), pero **solo quedó primera en 5/10**; los mantenedores que conocían el código fueron más rápidos. |
| `redteam` | 5 PRs fusionados que después necesitaron un arreglo | El supuesto que después falló se nombró en **3/5** (primero en dos); una lentitud de 1000x y un bug exclusivo de PyPy se pasaron por alto. |
| `spc` | CI de pytest, 228 corridas | Una señal, en la ventana de la primera corrida tras un PR que eliminó trabajo cuadrático (mediana 15,5 → 13,4 min). Con ruido puro alarma en el 49% de las series de 50 puntos con las cuatro reglas. |
| `rcf` | 400 PRs de pytest, backtest | Pronósticos optimistas (66% de las duraciones reales bajo el P80) y **la similitud no aportó nada** frente al historial completo; ahora es opcional. |
| `intent` | un subagente real | Bloqueado una vez por escribir en una ruta prohibida; borró el archivo y pasó. |
| `aar` | la fuga de listeners de axios 1.15.1 | Veredictos e intervalos calculados; el primer borrador se rechazó por una causa faltante. |
| `kt` | CI de pytest, 642 resultados de jobs | Encontró las 2 corridas que fallan (48/54 frente a 0/588), no específico del sistema ni de python, y dejó el PR culpable entre 6 de 30 commits en la ventana; **no puede distinguirlo de los otros cinco**. |

## Integraciones<!-- id: integrations -->

```bash
clarent init --dry-run                      # detecta el proyecto; luego `clarent init` pregunta antes de cada cambio
pip install 'clarent-methods[mcp]' && claude mcp add --scope project clarent -- clarent mcp   # cada método como herramienta MCP
```

- **Servidor MCP** (extra opcional): una herramienta por método para Claude Code, Cursor y otros clientes: [documentación](https://joaquincuevas.github.io/clarent/es/integrations/mcp/).
- **GitHub Action** (`uses: Joaquincuevas/clarent@v0.4.1`): un comentario por PR con los findings de red team verificados contra el código y una carta SPC de la duración del CI: [documentación](https://joaquincuevas.github.io/clarent/es/integrations/github-action/).
- **Hooks de Claude Code** (opcionales): sugieren `ach` cuando el mismo test falla dos veces, `aar` cuando se cierra un incidente, y mantienen a un subagente dentro de su contrato `intent`: [documentación](https://joaquincuevas.github.io/clarent/es/integrations/hooks/).

## ¿Por qué otro repositorio de métodos?<!-- id: why -->

Doctrina militar, el taller de Toyota, los algoritmos de los inventores soviéticos, la ingeniería de seguridad de la NASA: décadas de método para encontrar causas raíz, atacar planes y estimar con honestidad. Clarent los convierte en herramientas pequeñas y auditables para desarrolladores y sus agentes de programación: skills de Claude Code, un CLI, un servidor MCP, una GitHub Action y hooks opcionales.

Ya existen colecciones de "marcos de pensamiento como prompts" (la más grande que encontramos tiene unas 1,7 mil estrellas; véase [`research/novelty.md`](research/novelty.md)). Le dan al agente una lista de verificación. La regla de Clarent es más estricta: **todo método debe tener un núcleo determinista**, algo que el código calcula o rechaza sin ningún LLM de por medio, además de disciplina con la evidencia:

- el agente **propone**, el motor **puntúa, valida y puede decir que no**;
- todo hecho observado necesita un `ref` (el comando, el `archivo:línea` o el registro que lo produjo);
- los informes dicen lo que son: una puntuación ACH es un *ranking de inconsistencias*, nunca una probabilidad.

## Demostración<!-- id: demo -->

Todo lo que sigue es la salida real del comando mostrado, sobre los ejemplos sintéticos incluidos en [`methods/`](methods/). Los archivos de [`docs/demo/`](docs/demo/) contienen las salidas completas y se regeneran con `python tools/gen_demo.py` (el CI falla si se desincronizan).

[![Clarent en 48 segundos: el problema, cómo funciona, los doce métodos, un ejemplo real de TRIZ, la hoja de ruta](https://raw.githubusercontent.com/Joaquincuevas/clarent/main/docs/assets/promo.gif)](https://joaquincuevas.github.io/clarent/assets/clarent-demo.mp4)

<sub>Haz clic para ver el video completo de 48 segundos (en inglés). Cada línea sale de este repositorio; [`demo-video/`](demo-video/) (Remotion) lo regenera.</sub>

[![Una caída en 62 segundos: ACH descarta dos de tres hipótesis, Kepner-Tregoe acota dónde falla y ach next elige la prueba](https://raw.githubusercontent.com/Joaquincuevas/clarent/main/docs/assets/promo-story.gif)](https://joaquincuevas.github.io/clarent/assets/clarent-demo-story.mp4)

<sub>Haz clic para ver la historia completa de 62 segundos: `ach score`, `kt analyze` y `ach next` sobre un incidente SINTÉTICO, con la salida real del CLI ([`demo-video/story/`](demo-video/story/) la regenera).</sub>

### `ach` — depurar con hipótesis en competencia<!-- id: demo-ach -->

Una prueba, `test_checkout_total`, falla más o menos 1 de cada 8 ejecuciones en el CI. Cinco causas rivales y una comodín, cinco piezas de evidencia, cada una evaluada contra *todas* las hipótesis:

```console
$ clarent ach score methods/ach/examples/flaky-test.json
```

Extracto (el informe completo incluye además la matriz de evidencia, el poder discriminante, la sensibilidad y las advertencias; véase [`docs/demo/ach-score.md`](docs/demo/ach-score.md)):

```markdown
## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H5 (margin over the next: 21)
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** Race condition between xdist workers on a session-scoped fixture | 0 | alive | — |
| 1 | **H5** Leftover DB state from another test that ran earlier on the same worker | 0 | alive | — |
| 1 | **H6** Something else I am not considering | 0 | catch-all | — |
| 2 | **H2** Clock/timezone dependence (datetime.now near a day boundary) | 21 | refuted | E2, E1 |
| 3 | **H3** Real, unmocked network call that sometimes answers slowly or errors | 27 | refuted | E4, E1 |
| 4 | **H4** Non-deterministic set/dict ordering (PYTHONHASHSEED) changes a float sum | 33 | refuted | E3, E1, E5 |
```

Las causas de reloj, red y semilla de hash quedan refutadas por evidencia citada; dos causas empatan. ¿Qué experimento único las separa?

```console
$ clarent ach next methods/ach/examples/flaky-test.json
T1  priority=36.0  for=H5  against=H1
    Reproducing serially with the same random order as the failure (pytest-randomly --randomly-seed=<seed of run #8812>) also fails
T2  priority=9.0  for=H1  against=-
    Changing the fixture from scope=session to scope=function removes the failures in 200 runs with '-n 4'
```

### `redteam` — atacar un diseño o un PR; el motor rechaza lo que no puede anclar<!-- id: demo-redteam -->

Un documento de diseño sintético mueve las notificaciones de un cron job a un consumidor de streams ([`design.md`](methods/redteam/examples/design-doc/design.md)). Un modelo propone supuestos y ataques como JSON, cada uno citando el pasaje en el que se apoya; el motor los contrasta con el texto:

```console
$ clarent redteam check methods/redteam/examples/design-doc/findings.json
```

Extracto (el informe completo incluye además la matriz de supuestos, qué verificar a continuación, la cobertura por clase y las advertencias; véase [`docs/demo/redteam-check.md`](docs/demo/redteam-check.md)):

```markdown
## Top 3 attacks by impact

| # | Attack | Class | Assumption | Risk | Where | How to check |
|--:|---|---|---|---|---|---|
| 1 | **X3** After the rollout there is no way back: the flag cannot bring back the cron job or the sent_at column, so a bad release can only be fixed by shipping another one while notifications are being lost. | Reversibility | A5 (contradicted) | 25 (S1) | `design.md:26` | Apply the migration in staging, then try to revert to the previous release and send a notification. |
| 2 | **X1** If Redis is down when the API publishes, the row stays in the table but nothing reads it once the cron job is gone: those notifications are never sent and nobody is told. | Failure modes | A1 (contradicted) | 20 (S1) | `design.md:19` | Stop Redis in staging, create 20 notifications, restart Redis and count how many are sent. |
| 3 | **X2** A consumer that crashes after the read and before the provider answers loses the notification: acknowledging on read gives at-most-once delivery, and the row stays pending for ever. | Failure modes | A6 (unverified) | 16 (S2) | `design.md:14` | In staging, kill -9 a consumer between the read and the provider call; count the rows still pending after 10 minutes. |
```

`Where` es la línea del diseño que cita el ataque; `contradicted` significa que el supuesto se comprobó y la evidencia dice que es falso (aquí, `design.md:15` elimina al único lector de la tabla), lo que aumenta la plausibilidad de todo ataque que depende de él. X2 se apoya en un supuesto *no verificado*, por eso el informe lo lista primero en "Verify next".

El mismo diseño con hallazgos que el motor debe rechazar (una cita inventada, "verified" sin evidencia, una referencia a una línea que no existe, un duplicado, un ataque sin forma de comprobarlo) termina con código 1 y explica por qué:

```console
$ clarent redteam check methods/redteam/examples/design-doc/findings.rejected.json
```

```markdown
## Rejected findings

| Kind | ID | Reason |
|---|---|---|
| assumption | A3 | the quote does not appear in the target (compared literally, ignoring only whitespace) |
| assumption | A4 | status 'verified' needs at least one evidence item with a ref and an observation |
| assumption | A5 | evidence ref 'design.md:99' is not valid: line out of range (the file has 27 lines) |
| attack | X3 | its assumption A3 was rejected |
| attack | X4 | the quote has 5 characters; at least 12 are required to anchor a finding |
| attack | X5 | duplicate of X2 (same class and assumption, near-identical text) |
| attack | X6 | no 'check': say how to verify this attack (a command or a concrete question) |
| attack | X7 | its assumption A4 was rejected |
| attack | X8 | its assumption A5 was rejected |
```

El motor demuestra que un hallazgo está anclado y respaldado, no que sea correcto. También funciona con PRs (descripción más `gh pr diff`): [`docs/demo/redteam-pr.md`](docs/demo/redteam-pr.md).

### `triz-matrix` — un compromiso de diseño, resuelto contra la tabla de 1973<!-- id: demo-triz -->

"Hacer `/search` más rápido sin hacer el sistema más difícil de operar":

```console
$ clarent triz-matrix lookup latency "Device complexity"
```

```markdown
# TRIZ contradiction: improve «Speed» without worsening «Device complexity»

- **Improving:** 9. Speed — _software reading: latency, response time or throughput of an operation_
- **Worsening:** 36. Device complexity — _software reading: system complexity: number of components, dependencies, code paths_
- «latency» was interpreted as parameter 9 (Speed) by software-reading match

> Cell verified: the consensus of 4 independent transcriptions equals the Altshuller Foundation 1973 table.

## Principles (in the order the matrix lists them)

| # | Principle | What it means | Software example |
|--:|---|---|---|
| 10 | **Preliminary action** | Carry out the required change, fully or partly, before it is needed. | Precompute results; warm caches; ahead-of-time compilation; pre-pulled images and pre-provisioned environments. |
| 28 | **Mechanics substitution** | Replace the way the parts interact with a different kind of channel or field. | Replace polling with events or webhooks; replace manual review with automated static analysis. |
| 4 | **Asymmetry** | Replace a symmetrical form with an asymmetrical one, or increase existing asymmetry. | Separate read and write paths (CQRS); one writer with many read replicas; asymmetric roles in a protocol. |
| 34 | **Discarding and recovering** | Let parts that have done their job go away or change during operation, and restore used-up parts straight away. | Garbage collection; cache eviction and TTLs; log rotation; automatic cleanup of ephemeral environments; compaction. |
```

El informe continúa con un recordatorio de que los principios son estímulos para generar ideas, no soluciones, y con la celda inversa. `triz-matrix analyze methods/triz-matrix/examples/search-api.json` hace lo mismo para varias contradicciones a la vez y ordena los principios que se repiten ([`docs/demo/triz-analyze.md`](docs/demo/triz-analyze.md)). Los nombres ambiguos se rechazan listando los candidatos, nunca se adivinan.

### En Claude Code<!-- id: claude-code -->

```text
/clarent-methods:ach test_checkout_total fails ~1 in 8 CI runs
/clarent-methods:redteam docs/adr-014-event-sourcing.md
/clarent-methods:triz-matrix make /search faster without making it harder to run
/clarent-methods:spc .github/workflows/ci.yml
/clarent-methods:intent migrar el cliente HTTP a httpx
/clarent-methods:rcf agregar paginación a /orders
/clarent-methods:aar el despliegue 2.4
/clarent-methods:kt test_upload falla en algunos jobs del CI
```

Las skills son solo manuales (`disable-model-invocation`), así que no consumen contexto hasta que las invocas. `ach` hace que el agente liste primero las causas rivales, reúna evidencia ejecutando comandos, evalúe cada elemento contra *todas* las hipótesis y vuelva a puntuar hasta que sobreviva una explicación o el diagnóstico se declare sin resolver.

## Métodos<!-- id: methods -->

| Método | Herramienta | Estado |
|--------|------|--------|
| Análisis de Hipótesis Competidoras (Heuer, CIA) | `ach` | **implementado** (referencia) |
| Red Teaming (UFMCS) | `redteam` | **implementado** (beta) |
| Matriz de contradicciones TRIZ (Altshuller) | `triz-matrix` | **implementado** (beta); método adicional, fuera del ranking de los 10 primeros |
| Control Estadístico de Procesos (Shewhart) en el CI | `spc` | **implementado** (beta) |
| Intención del Comandante / Mission Command | `intent` | **implementado** (beta) |
| Pronóstico por clase de referencia | `rcf` | **implementado** (beta) |
| Kepner-Tregoe ES / NO ES | `kt` | **implementado** (beta) |
| Estimación de Fermi (Weinstein y Adam) | `fermi` | **experimental**: solo motor CLI y tests; aún fuera del plugin y de los conteos ([#40](https://github.com/Joaquincuevas/clarent/issues/40)) |
| Puntuación de Brier y calibración (Brier; Tetlock) | `brier` | **experimental**: solo motor CLI y tests; aún fuera del plugin y de los conteos ([#43](https://github.com/Joaquincuevas/clarent/issues/43)) |
| Catecismo de Heilmeier | `gate` | especificación |
| Análisis de Árbol de Fallos | `fta` | especificación |
| HAZOP (palabras guía sobre APIs y flujos de datos) | `hazop` | especificación |
| Revisión Posterior a la Acción (US Army TC 25-20) | `aar` | **implementado** (beta) |
| FMEA, STAMP / STPA | `fmea`, `stpa` | pospuesto a la v2 |

El ranking es juicio del autor, no una medición; las puntuaciones, los criterios y las correcciones hechas en el camino están en [`research/ranking.md`](research/ranking.md). Se catalogaron 63 métodos, cada fuente marcada como `read / exists / blocked / unverified`: [`research/`](research/).

## Lo que no afirmamos<!-- id: no-claims -->

- Que una skill haga que un agente resuelva más tareas. Nuestro eval ([`evals/RESULTS.md`](evals/RESULTS.md)) mide qué hacen los motores con entradas escritas por un modelo en casos reales; no compara agentes con y sin Clarent.
- Que los números sean de Heuer, de Shewhart o de Goldratt. Cuando una constante es nuestra (pesos, umbrales), la ficha del método lo dice.
- Que todas las fuentes del catálogo estén verificadas. Cada una lleva su nivel de verificación.
- Que los datos de la matriz TRIZ tengan una cadena de titularidad limpia. Sus licencias y vacíos están escritos en [`DATA_LICENSE.md`](methods/triz-matrix/clarent_triz/data/DATA_LICENSE.md); 29 de sus 1 248 celdas son discutidas entre transcripciones, y puedes aportar tu propia matriz con `--data`.
- Que los ejemplos sean incidentes reales. Los archivos de `methods/*/examples/` son sintéticos y están rotulados como tales; los casos reales están en `evals/`, cada uno con sus enlaces de origen.
- Que los métodos especificados existan. `gate`, `fta` y `hazop` son especificaciones; no se promete nada sobre cuándo estarán disponibles.
- Que los hallazgos del red team sean correctos. El motor rechaza los hallazgos que no están citados del texto o no están respaldados por evidencia; decidir si un ataque es acertado sigue siendo un juicio. Tres de sus seis clases de ataque (`scale`, `dependency`, `reversibility`) son propias de Clarent y no están en el manual de UFMCS en el que se basa.
- Que funcione en agentes distintos de Claude Code. El plugin está validado con `claude plugin validate` y el servidor MCP se prueba con el cliente MCP oficial; Cursor, Codex y otros no se han probado.
- Que el ranking de métodos sea una medición, ni que sus hallazgos de "no existe un repo equivalente" sean prueba de ausencia: son cotas inferiores obtenidas de búsquedas en GitHub.

## Colaboradores<!-- id: contributors -->

- [mamoun123121314](https://github.com/mamoun123121314): traducción al español del ejemplo de red team sobre un PR ([#15](https://github.com/Joaquincuevas/clarent/pull/15)).
- [arin30](https://github.com/arin30): validación de argumentos y mensajes de error del CLI ([#22](https://github.com/Joaquincuevas/clarent/pull/22)).
- [haseemajaz](https://github.com/haseemajaz): en `kt`, una dimensión de dos valores cuenta una sola vez en la corrección de Holm ([#27](https://github.com/Joaquincuevas/clarent/pull/27)).
- [maoji-y](https://github.com/maoji-y): un ejemplo real de `ach` a partir de una regresión cerrada de scikit-learn en float32 ([#53](https://github.com/Joaquincuevas/clarent/pull/53)); `clarent doctor --format json` ([#58](https://github.com/Joaquincuevas/clarent/pull/58)); autocompletado para Bash y Zsh ([#59](https://github.com/Joaquincuevas/clarent/pull/59)); salida en español para `brier` ([#62](https://github.com/Joaquincuevas/clarent/pull/62)).
- [omarelshamy25x](https://github.com/omarelshamy25x): `fermi`, estimaciones con intervalo y el factor que domina la dispersión ([#35](https://github.com/Joaquincuevas/clarent/pull/35)); `brier`, calibración de predicciones sí/no con un registro de resoluciones ([#36](https://github.com/Joaquincuevas/clarent/pull/36)); `redteam compare`, equipo A / equipo B ([#34](https://github.com/Joaquincuevas/clarent/pull/34)).
- [mir-ashiq](https://github.com/mir-ashiq): `CITATION.cff`, para que Clarent se pueda citar ([#56](https://github.com/Joaquincuevas/clarent/pull/56)).
- [KiranSinha872](https://github.com/KiranSinha872): en `brier`, un intervalo bootstrap con semilla decide el veredicto frente a la tasa base ([#57](https://github.com/Joaquincuevas/clarent/pull/57)).
- [ktwu1997](https://github.com/ktwu1997): en `brier`, el bootstrap recalcula la tasa base en cada remuestreo, así que el intervalo incluye su incertidumbre ([#61](https://github.com/Joaquincuevas/clarent/pull/61)).
- [priyanshiranawat15](https://github.com/priyanshiranawat15): `delphi`, rondas de estimaciones anónimas con convergencia por IQR y valores atípicos que deben justificarse ([#77](https://github.com/Joaquincuevas/clarent/pull/77)); `carver`, priorización defensiva de tus propios activos con una prueba de sensibilidad ±1 del primer lugar ([#78](https://github.com/Joaquincuevas/clarent/pull/78)).
- [hunkyukang](https://github.com/hunkyukang): en `redteam`, `skipped_classes` escrito como objeto clase-motivo ya no rechaza todo el archivo de hallazgos ([#72](https://github.com/Joaquincuevas/clarent/pull/72)).
- [lowjiahao727-star](https://github.com/lowjiahao727-star): en todos los métodos, una ruta de `--out` o `--svg` que no se puede escribir sale con código 2 y sin traceback ([#99](https://github.com/Joaquincuevas/clarent/pull/99)).
- [Alper-YLMZ](https://github.com/Alper-YLMZ): un test de regresión para `spc chart --out` solo, hacia una ruta que no se puede escribir ([#116](https://github.com/Joaquincuevas/clarent/pull/116)).

<!-- ALL-CONTRIBUTORS-LIST:START - Do not remove or modify this section -->
<!-- prettier-ignore-start -->
<!-- markdownlint-disable -->
<table>
  <tbody>
    <tr>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/Joaquincuevas"><img src="https://avatars.githubusercontent.com/u/104908303?v=4&size=80" width="80px" height="80px" alt="Joaquín Cuevas"/><br /><sub><b>Joaquín Cuevas</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=Joaquincuevas" title="Code">💻</a> <a href="https://github.com/Joaquincuevas/clarent/commits?author=Joaquincuevas" title="Documentation">📖</a> <a href="#research-Joaquincuevas" title="Research">🔬</a> <a href="https://github.com/Joaquincuevas/clarent/commits?author=Joaquincuevas" title="Tests">⚠️</a> <a href="#maintenance-Joaquincuevas" title="Maintenance">🚧</a> <a href="#translation-Joaquincuevas" title="Translation">🌍</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/mamoun123121314"><img src="https://avatars.githubusercontent.com/u/208660173?v=4&size=80" width="80px" height="80px" alt="Alima"/><br /><sub><b>Alima</b></sub></a><br /><a href="#translation-mamoun123121314" title="Translation">🌍</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://arin30.github.io/"><img src="https://avatars.githubusercontent.com/u/43118055?v=4&size=80" width="80px" height="80px" alt="Arin Aeruva"/><br /><sub><b>Arin Aeruva</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=arin30" title="Code">💻</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://haseemajaz.com"><img src="https://avatars.githubusercontent.com/u/41672065?v=4&size=80" width="80px" height="80px" alt="Haseem Ajaz"/><br /><sub><b>Haseem Ajaz</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=haseemajaz" title="Code">💻</a> <a href="https://github.com/Joaquincuevas/clarent/issues?q=author%3Ahaseemajaz" title="Bug reports">🐛</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/maoji-y"><img src="https://avatars.githubusercontent.com/u/255648417?v=4&size=80" width="80px" height="80px" alt="maoji-y"/><br /><sub><b>maoji-y</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=maoji-y" title="Documentation">📖</a> <a href="https://github.com/Joaquincuevas/clarent/commits?author=maoji-y" title="Code">💻</a> <a href="#translation-maoji-y" title="Translation">🌍</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/omarelshamy25x"><img src="https://avatars.githubusercontent.com/u/154748714?v=4&size=80" width="80px" height="80px" alt="Omar Elshamy"/><br /><sub><b>Omar Elshamy</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=omarelshamy25x" title="Code">💻</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/mir-ashiq"><img src="https://avatars.githubusercontent.com/u/128612922?v=4&size=80" width="80px" height="80px" alt="Ashiq Hussain Mir"/><br /><sub><b>Ashiq Hussain Mir</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=mir-ashiq" title="Documentation">📖</a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/KiranSinha872"><img src="https://avatars.githubusercontent.com/u/231606215?v=4&size=80" width="80px" height="80px" alt="KiranSinha"/><br /><sub><b>KiranSinha</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=KiranSinha872" title="Code">💻</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/ktwu1997"><img src="https://avatars.githubusercontent.com/u/136313490?v=4&size=80" width="80px" height="80px" alt="ktwu1997"/><br /><sub><b>ktwu1997</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=ktwu1997" title="Code">💻</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/priyanshiranawat15"><img src="https://avatars.githubusercontent.com/u/147159890?v=4&size=80" width="80px" height="80px" alt="priyanshiranawat15"/><br /><sub><b>priyanshiranawat15</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=priyanshiranawat15" title="Code">💻</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/hunkyukang"><img src="https://avatars.githubusercontent.com/u/53483069?v=4&size=80" width="80px" height="80px" alt="hunkyukang"/><br /><sub><b>hunkyukang</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=hunkyukang" title="Code">💻</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/lowjiahao727-star"><img src="https://avatars.githubusercontent.com/u/246082724?v=4&size=80" width="80px" height="80px" alt="lowjiahao727-star"/><br /><sub><b>lowjiahao727-star</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=lowjiahao727-star" title="Code">💻</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/Alper-YLMZ"><img src="https://avatars.githubusercontent.com/u/168275975?v=4&size=80" width="80px" height="80px" alt="Alper-YLMZ"/><br /><sub><b>Alper-YLMZ</b></sub></a><br /><a href="https://github.com/Joaquincuevas/clarent/commits?author=Alper-YLMZ" title="Tests">⚠️</a></td>
    </tr>
  </tbody>
</table>

<!-- markdownlint-restore -->
<!-- prettier-ignore-end -->

<!-- ALL-CONTRIBUTORS-LIST:END -->

## Contribuir<!-- id: contributing -->

Un método nuevo es una carpeta, una ficha, un motor, pruebas y un ejemplo. Empieza por [`CONTRIBUTING.md`](CONTRIBUTING.md); `clarent doctor` te dice qué falta.

## Proyectos hermanos<!-- id: siblings -->

- [**ridgehop**](https://github.com/Joaquincuevas/ridgehop): un servidor MCP que le dice a un agente de IA si un
  enlace LoRa / Meshtastic llega, sobre terreno real con el modelo ITM, y dónde poner un repetidor.
- [**esp32-iot-kit**](https://github.com/Joaquincuevas/esp32-iot-kit): ESP32 + DHT22 por MQTT hacia InfluxDB y
  Grafana, con el servidor en un solo `docker compose`.

## Licencia<!-- id: license -->

Apache-2.0. Véase [`LICENSE`](LICENSE).

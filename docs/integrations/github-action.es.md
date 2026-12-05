# GitHub Action

Un comentario fijo por pull request con verificaciones deterministas. Nada de lo que contiene lo escribe un modelo
durante el CI.

```yaml
# .github/workflows/clarent.yml
on: pull_request
permissions:
  contents: read
  actions: read          # spc lee el historial de corridas
  pull-requests: write   # un comentario, actualizado en cada push
jobs:
  clarent:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: Joaquincuevas/clarent@v0.3.0
        with:
          methods: redteam,spc
          spc-workflow: ci.yml
          redteam-fail-on: S1      # opcional: falla con un ataque S1 o un finding rechazado
```

## Qué hace cada método en el CI

- **redteam**: verifica cada archivo de findings que el PR incluya (`.clarent/redteam/*.json` por defecto) contra
  el código y publica el informe. Los findings se generan localmente con `/clarent-methods:redteam`; la Action no
  ataca el diff por sí sola. Sin archivo de findings, publica las seis clases de ataque como lista de control.
- **spc**: grafica la duración de las corridas exitosas de `spc-workflow` en `spc-branch` con `beyond-3sigma,run` y
  ventanas de 5. Con menos de unas 100 corridas dice que todavía no hay nada que decir.

Todos los inputs están en [`action.yml`](https://github.com/Joaquincuevas/clarent/blob/main/action.yml).

## Probada aquí

Este repositorio corre la Action en sus propios PRs (`.github/workflows/clarent.yml`): el job `clarent` verifica
`docs/redteam/mcp-server.json` (un red team del servidor MCP, cuyo primer ataque llevó a marcar la herramienta
`intent` como capaz de ejecutar comandos) e informa que este repositorio aún tiene pocas corridas para una carta;
el job `spc-demo` grafica el `test.yml` de pytest en el resumen del job.

## Agregar un método (punto de extensión)

`tools/action.py` tiene una tabla `HANDLERS`: un handler es una función que devuelve `(markdown, failed)`. Para
sumar `gate` (issue #5) cuando exista: escribir `handle_gate()` que corra `clarent gate check`, agregar
`"gate": handle_gate` a `HANDLERS` y listarlo en `methods`. Mientras tanto, `methods: gate` informa que no hay
handler en vez de fallar.

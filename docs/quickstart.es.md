# Guía rápida

Python 3.11 o superior. El núcleo y todos los métodos usan solo la biblioteca estándar.

```bash
pip install clarent-methods
clarent list
clarent ach init analysis.json && clarent ach score analysis.json
```

## En Claude Code

```text
/plugin marketplace add Joaquincuevas/clarent
/plugin install clarent-methods@clarent
```

Luego `/clarent-methods:ach el test de checkout falla 1 de cada 8 corridas`, `/clarent-methods:redteam docs/adr-014.md`,
`/clarent-methods:spc .github/workflows/ci.yml`, etc. Las skills son manuales (`disable-model-invocation`): no
consumen contexto hasta que las invocas.

## Configurar las integraciones en un proyecto

```bash
clarent init --dry-run      # muestra lo que haría
clarent init                # pregunta antes de cada cambio; --yes para aceptar todo
```

Puede agregar los [hooks](integrations/hooks.md) opcionales, registrar el [servidor MCP](integrations/mcp.md)
(`pip install 'clarent-methods[mcp]'`) y escribir el workflow de la [GitHub Action](integrations/github-action.md).

## Cada método desde la línea de comandos

```bash
clarent ach init analysis.json && clarent ach score analysis.json
clarent redteam check findings.json
clarent spc chart --from-gh-runs ci.yml --window 5
clarent intent init && clarent intent verify
clarent rcf build history.json --gh OWNER/REPO && clarent rcf forecast history.json --exclude-author 'app/*'
clarent aar init aar.json --kind release && clarent aar report aar.json
clarent triz-matrix lookup latency "Device complexity"
```

Agrega `--lang es` antes del nombre del método para salida en español.

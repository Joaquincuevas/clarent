# Servidor MCP

Cada método de Clarent como herramienta MCP, para Claude Code, Cursor y otros clientes. Es opcional: el núcleo
sigue usando solo la biblioteca estándar y únicamente este servidor necesita una dependencia.

```bash
pip install 'clarent-methods[mcp]'      # agrega mcp>=2,<3
clarent mcp                              # servidor stdio
```

## Herramientas

- `list_methods`: ids, estado y resumen.
- Una herramienta por método (`ach`, `aar`, `intent`, `rcf`, `redteam`, `spc`, `triz_matrix`). Recibe `args` (la
  línea de comandos después de `clarent <método>`, como lista), `cwd` (donde se resuelven las rutas relativas) y
  `lang` opcional (`en` o `es`). Devuelve `exit_code`, `stdout` y `stderr` del CLI real. La descripción incluye el
  `--help` del método.

Las herramientas corren el CLI en un subproceso. `intent verify` ejecuta los comandos de verificación escritos en
el contrato (la herramienta se marca como capaz de efectos): úsalo solo con contratos de confianza.

## Claude Code

```bash
claude mcp add --scope project clarent -- clarent mcp
```

Probado el 2026-11-28 con Claude Code 2.1.332: el wheel instalado con el extra `mcp` en un entorno virtual limpio,
registrado con el comando de arriba, y `claude -p` llamó a `ach` con `["next", "flaky-test.json"]` y obtuvo
`T1  priority=36.0  for=H5  against=H1`, lo mismo que el CLI.

## Cursor y otros clientes

El mismo comando stdio en la configuración MCP del cliente, por ejemplo `.cursor/mcp.json`:

```json
{ "mcpServers": { "clarent": { "command": "clarent", "args": ["mcp"] } } }
```

No probado en Cursor; el servidor habla MCP estándar por stdio y se prueba con el cliente oficial de Python
(`tests/test_mcp.py`).

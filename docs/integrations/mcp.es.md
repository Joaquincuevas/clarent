# Servidor MCP

El servidor MCP opcional ofrece métodos de Clarent a Claude Code, Cursor y otros clientes MCP.
Solo el servidor necesita una dependencia adicional.

```bash
pip install 'clarent-methods[mcp]'      # agrega mcp>=2,<3
clarent mcp                              # servidor stdio
```

## Herramientas

Por defecto, el servidor ofrece los métodos que tienen `mcp = true` en la sección `[surfaces]` de
`method.toml` y cuyo estado no es `experimental`. Con `clarent mcp --include-experimental` también se
incluyen los métodos experimentales que tengan `mcp = true`. Actualmente ninguno lo tiene activado.

- `list_methods` devuelve el identificador, el estado y el resumen de cada método disponible en el servidor.
- Una herramienta por método (`ach`, `aar`, `intent`, `rcf`, `redteam`, `spc`, `triz_matrix`, `kt`). Recibe `args` (la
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

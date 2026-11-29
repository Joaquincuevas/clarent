# Hooks de Claude Code (opcionales)

Tres hooks. Ninguno bloquea tu trabajo salvo `intent`, que está pensado para eso: los otros dos solo agregan una
sugerencia al contexto de Claude (`additionalContext`, exit 0). Todos necesitan `clarent` en el PATH.

| Hook | Evento | Qué hace |
|---|---|---|
| `clarent hook ach-on-repeat-failure` | `PostToolUse` + `PostToolUseFailure`, matcher `Bash` | Cuando el mismo comando de tests falla dos veces seguidas, sugiere `/clarent-methods:ach` una vez. Un éxito reinicia la cuenta. |
| `clarent hook aar-on-incident-close` | `UserPromptSubmit` | Cuando un mensaje dice que un incidente se resolvió o pide un postmortem (inglés o español), sugiere `/clarent-methods:aar`. |
| `clarent intent hook` | `SubagentStop` | Verifica `.clarent/intent.md` cuando un subagente termina; exit 2 le devuelve el informe (hasta 3 veces). |

En `.claude/settings.json` (proyecto) o `~/.claude/settings.json` (usuario):

```json
{
  "hooks": {
    "PostToolUse":        [{"matcher": "Bash", "hooks": [{"type": "command", "command": "clarent hook ach-on-repeat-failure"}]}],
    "PostToolUseFailure": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "clarent hook ach-on-repeat-failure"}]}],
    "UserPromptSubmit":   [{"hooks": [{"type": "command", "command": "clarent hook aar-on-incident-close"}]}],
    "SubagentStop":       [{"hooks": [{"type": "command", "command": "clarent intent hook"}]}]
  }
}
```

El hook de `ach` necesita ambos eventos: Claude Code envía los Bash que fallan a `PostToolUseFailure` y los
exitosos a `PostToolUse` (que reinicia la cuenta). `clarent init` puede escribir esto por ti.

## Probado

El 2026-11-28 con Claude Code 2.1.332: una sesión corrió dos veces un test que falla y, tras la segunda, Claude
informó haber recibido la sugerencia de `ach`; el mensaje "INC-2210 is resolved now" llegó con la sugerencia de
`aar`; y `intent hook` con un subagente real está en [`evals/intent/subagent-hook/`](https://github.com/Joaquincuevas/clarent/blob/main/evals/intent/subagent-hook/README.md).

Límites: el patrón de comandos de test es una expresión regular, el de incidentes busca palabras clave (con falsos
positivos), y no se midió si estas sugerencias cambian lo que hace el agente después.

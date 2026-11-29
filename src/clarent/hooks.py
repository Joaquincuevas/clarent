"""Optional Claude Code hooks. Each reads the hook JSON on stdin and, when it has something to suggest, prints
`{"hookSpecificOutput": {"hookEventName": ..., "additionalContext": ...}}` (exit 0: never blocks).

    clarent hook ach-on-repeat-failure   PostToolUse + PostToolUseFailure (matcher Bash): after the same test
                                          command fails twice in a row, suggest /clarent-methods:ach
    clarent hook aar-on-incident-close    UserPromptSubmit: when the prompt says an incident is resolved or asks for
                                          a postmortem, suggest /clarent-methods:aar
(`clarent intent hook` is the SubagentStop hook of the intent method.) Setup: docs/integrations/hooks.md.
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

TEST_CMD = re.compile(r"(?:^|[\s;&|(/])(?:pytest|py\.test|python3?\s+-m\s+(?:pytest|unittest)|tox|nox|"
                      r"(?:npm|pnpm|yarn|bun)\s+(?:run\s+)?test|npx\s+(?:jest|vitest)|jest|vitest|go\s+test|"
                      r"cargo\s+(?:test|nextest)|mvn\s+(?:\S+\s+)*test|gradlew?\s+test|rspec|phpunit|make\s+test|"
                      r"dotnet\s+test|mix\s+test)(?=$|[\s;&|)])")
REPEAT = 2   # Clarent's constant: suggest ach on the second consecutive failure of the same command
INCIDENT = re.compile(r"\b(?:incident|outage|sev[-\s]?[0-9]|inc-\d+|incidente|ca[ií]da)\b.{0,80}?"
                      r"\b(?:resolved|closed|over|mitigated|fixed|done|resuelto|cerrado|mitigado|terminado)\b|"
                      r"\b(?:post-?mortem|after[- ]action review|retro(?:spective)?)\b", re.I | re.S)

ACH_MSG = ("Clarent: `{cmd}` has now failed {n} times in a row. Before another fix attempt, consider "
           "/clarent-methods:ach to list competing causes and pick the test that separates them, instead of "
           "patching the first plausible one.")
AAR_MSG = ("Clarent: this looks like the end of an incident or a request for a postmortem. /clarent-methods:aar "
           "builds an After Action Review from git, CI and the incident timeline, with a verdict for each "
           "expectation and no action without an owner and a check.")


def _state(session: str) -> Path:
    d = Path(tempfile.gettempdir()) / "clarent-hooks"
    d.mkdir(exist_ok=True)
    return d / f"{re.sub(r'[^A-Za-z0-9_-]', '_', session or 'default')}.json"


def _emit(event: str, text: str) -> None:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}))


def ach_on_repeat_failure(data: dict) -> str | None:
    if data.get("tool_name") != "Bash":
        return None
    cmd = " ".join(str((data.get("tool_input") or {}).get("command", "")).split())
    if not TEST_CMD.search(cmd):
        return None
    event = data.get("hook_event_name", "")
    resp = data.get("tool_response") or {}
    failed = event == "PostToolUseFailure" or (isinstance(resp, dict) and (resp.get("is_error") or resp.get("interrupted")))
    path = _state(data.get("session_id", ""))
    try:
        counts = json.loads(path.read_text()) if path.is_file() else {}
    except (OSError, json.JSONDecodeError):
        counts = {}
    counts[cmd] = counts.get(cmd, 0) + 1 if failed else 0
    path.write_text(json.dumps(counts))
    if failed and counts[cmd] == REPEAT:
        return ACH_MSG.format(cmd=cmd if len(cmd) <= 80 else cmd[:77] + "...", n=counts[cmd])
    return None


def aar_on_incident_close(data: dict) -> str | None:
    prompt = str(data.get("prompt", ""))
    if "/clarent-methods:aar" in prompt or not INCIDENT.search(prompt):
        return None
    return AAR_MSG


HOOKS = {"ach-on-repeat-failure": ach_on_repeat_failure, "aar-on-incident-close": aar_on_incident_close}


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in HOOKS:
        print("usage: clarent hook {" + ",".join(HOOKS) + "}  (reads the Claude Code hook JSON on stdin)",
              file=sys.stderr)
        return 2
    try:
        data = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        return 0   # never break the session over a malformed payload
    msg = HOOKS[argv[0]](data)
    if msg:
        _emit(data.get("hook_event_name", ""), msg)
    return 0

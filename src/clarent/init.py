"""`clarent init`: look at the project and set up the integrations, asking before each one.

    clarent init [--yes] [--dry-run] [--only hooks,mcp,action] [--dir PATH]

It never overwrites: JSON settings are merged (an entry that is already there is left alone) and the workflow file
is written only if it does not exist. Without a terminal and without --yes it only prints the plan.
"""
from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ACTION_REF = "Joaquincuevas/clarent@v0.4.0"
HOOKS = {
    "PostToolUse": ("Bash", "clarent hook ach-on-repeat-failure"),
    "PostToolUseFailure": ("Bash", "clarent hook ach-on-repeat-failure"),
    "UserPromptSubmit": (None, "clarent hook aar-on-incident-close"),
    "SubagentStop": (None, "clarent intent hook"),
}
WORKFLOW = """name: clarent
on:
  pull_request:
permissions:
  contents: read
  actions: read
  pull-requests: write
jobs:
  clarent:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: {ref}
        with:
          methods: redteam,spc
          spc-workflow: {workflow}
          spc-branch: {branch}
"""


@dataclass
class Project:
    root: Path
    git: bool
    branch: str
    github: str          # OWNER/REPO or ""
    workflows: list[str]
    claude_dir: bool
    claude_cli: bool
    mcp_extra: bool
    markers: list[str]


def _run(args, cwd) -> str:
    try:
        r = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    except OSError:
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def detect(root: Path) -> Project:
    git = bool(_run(["git", "rev-parse", "--is-inside-work-tree"], root))
    url = _run(["git", "remote", "get-url", "origin"], root) if git else ""
    m = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", url)
    head = _run(["git", "symbolic-ref", "--short", "refs/remotes/origin/HEAD"], root) if git else ""
    branch = head.split("/", 1)[1] if "/" in head else (_run(["git", "branch", "--show-current"], root) or "main")
    wf_dir = root / ".github" / "workflows"
    workflows = sorted(p.name for p in wf_dir.glob("*.y*ml")) if wf_dir.is_dir() else []
    markers = [f for f in ("pyproject.toml", "package.json", "go.mod", "Cargo.toml", "pom.xml", "build.gradle")
               if (root / f).exists()]
    return Project(root, git, branch, m.group(1) if m else "", [w for w in workflows if w != "clarent.yml"],
                   (root / ".claude").is_dir(), shutil.which("claude") is not None,
                   importlib.util.find_spec("mcp") is not None, markers)


def ci_workflow(p: Project) -> str:
    for name in ("ci.yml", "ci.yaml", "test.yml", "tests.yml", "build.yml", "main.yml"):
        if name in p.workflows:
            return name
    return p.workflows[0] if p.workflows else ""


def _load(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise SystemExit(f"error: {path} is not valid JSON ({e}); fix it or move it, nothing was changed")
    return d if isinstance(d, dict) else {}


def merge_hooks(settings: dict) -> tuple[dict, list[str]]:
    """Add the Clarent hooks that are missing; never touch existing entries."""
    added = []
    hooks = settings.setdefault("hooks", {})
    for event, (matcher, command) in HOOKS.items():
        groups = hooks.setdefault(event, [])
        present = any(h.get("command") == command for g in groups for h in g.get("hooks", []))
        if present:
            continue
        group = {"hooks": [{"type": "command", "command": command}]}
        if matcher:
            group = {"matcher": matcher, **group}
        groups.append(group)
        added.append(f"{event}: {command}")
    return settings, added


def merge_mcp(cfg: dict) -> tuple[dict, bool]:
    servers = cfg.setdefault("mcpServers", {})
    if "clarent" in servers:
        return cfg, False
    servers["clarent"] = {"type": "stdio", "command": "clarent", "args": ["mcp"], "env": {}}
    return cfg, True


def _ask(question: str, yes: bool, interactive: bool) -> bool:
    if yes:
        return True
    if not interactive:
        return False
    return input(f"{question} [y/N] ").strip().lower() in ("y", "yes", "s", "si", "sí")


def main(argv: list[str]) -> int:
    yes, dry = "--yes" in argv, "--dry-run" in argv
    only = set()
    root = Path.cwd()
    for i, a in enumerate(argv):
        if a == "--only" and i + 1 < len(argv):
            only = set(argv[i + 1].split(","))
        if a == "--dir" and i + 1 < len(argv):
            root = Path(argv[i + 1]).resolve()
    want = lambda k: not only or k in only  # noqa: E731
    interactive = sys.stdin.isatty() and not dry
    p = detect(root)
    print(f"project: {root}")
    print(f"  git: {'yes, default branch ' + p.branch if p.git else 'no'} · GitHub: {p.github or 'no'} · "
          f"CI workflows: {', '.join(p.workflows) or 'none'}")
    print(f"  Claude Code: {'yes' if p.claude_cli else 'not on PATH'} · .claude/: {'yes' if p.claude_dir else 'no'} · "
          f"MCP extra: {'installed' if p.mcp_extra else 'not installed'} · {', '.join(p.markers) or 'no build files'}")
    if not interactive and not yes and not dry:
        print("(no terminal and no --yes: showing the plan only)")
    changes = []

    if want("hooks"):
        path = root / ".claude" / "settings.json"
        settings, added = merge_hooks(_load(path))
        if not added:
            print("hooks: already set up")
        elif dry or not _ask(f"Add {len(added)} Clarent hooks to {path.relative_to(root)}?", yes, interactive):
            print("hooks: would add " + "; ".join(added))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
            changes.append(f"{path.relative_to(root)}: + " + "; ".join(added))

    if want("mcp"):
        path = root / ".mcp.json"
        cfg, add = merge_mcp(_load(path))
        if not add:
            print("mcp: 'clarent' already in .mcp.json")
        elif dry or not _ask("Register the Clarent MCP server in .mcp.json?", yes, interactive):
            print("mcp: would add the 'clarent' server to .mcp.json")
        else:
            path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
            changes.append(".mcp.json: + clarent (stdio: clarent mcp)")
        if not p.mcp_extra:
            print("  note: the server needs  pip install 'clarent-methods[mcp]'")

    if want("action"):
        path = root / ".github" / "workflows" / "clarent.yml"
        wf = ci_workflow(p)
        if path.exists():
            print("action: .github/workflows/clarent.yml already exists")
        elif not p.github:
            print("action: skipped (no GitHub remote named origin)")
        elif dry or not _ask(f"Write .github/workflows/clarent.yml (spc on {wf or 'ci.yml'})?", yes, interactive):
            print(f"action: would write .github/workflows/clarent.yml (redteam, spc on {wf or 'ci.yml'})")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(WORKFLOW.format(ref=ACTION_REF, workflow=wf or "ci.yml", branch=p.branch), encoding="utf-8")
            changes.append(".github/workflows/clarent.yml: new")

    print("\n".join(["changed:"] + [f"  {c}" for c in changes]) if changes else "nothing changed")
    return 0

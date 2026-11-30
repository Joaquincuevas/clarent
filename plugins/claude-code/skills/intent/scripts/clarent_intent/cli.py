"""intent command line.
  - standalone:  python -m clarent_intent lint intent.md
  - via core:    clarent intent verify .clarent/intent.md

Exit codes: 0 ok · 1 lint errors · 2 drift or a failed verification (also what a SubagentStop hook needs to keep
the subagent working) or invalid input.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from . import engine, i18n
from .i18n import t
from .model import IntentError, load

DEFAULT_PATH = ".clarent/intent.md"
HOOK_MAX_ATTEMPTS = 3   # Clarent's constant: after this many blocked stops the hook lets the subagent finish


def _toml_list(xs) -> str:
    return "[" + ", ".join(json.dumps(x, ensure_ascii=False) for x in xs) + "]"


def _template(base: str, purpose: str) -> str:
    return (f"+++\npurpose = {json.dumps(purpose or t('t_purpose'), ensure_ascii=False)}\n"
            f"end_state = {json.dumps(t('t_end'), ensure_ascii=False)}\n"
            f"verification = {_toml_list(['python -m pytest'])}\n"
            f"stop_conditions = {_toml_list([t('t_stop')])}\n"
            f"base = {json.dumps(base)}\n\n[constraints]\nallowed_paths = []\nforbidden_paths = []\n"
            f"must = []\nmust_not = []\n+++\n\n<!-- context for whoever does the work: links, decisions, what was tried -->\n")


def _head(root: Path) -> str:
    r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def _root(start: Path) -> Path:
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=start, capture_output=True, text=True)
    return Path(r.stdout.strip()) if r.returncode == 0 else start


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("init", help="write a contract template (records the current commit as base)")
    p.add_argument("path", nargs="?", default=DEFAULT_PATH)
    p.add_argument("--purpose", default="")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=_init)

    p = sub.add_parser("lint", help="check the contract before delegating")
    p.add_argument("path", nargs="?", default=DEFAULT_PATH)
    p.add_argument("--strict", action="store_true", help="exit 1 on warnings too")
    p.set_defaults(func=_lint)

    p = sub.add_parser("verify", help="compare the change with the contract and run its verification commands")
    p.add_argument("path", nargs="?", default=DEFAULT_PATH)
    p.add_argument("--base", help="diff base (default: the contract's base, else HEAD)")
    p.add_argument("--no-run", action="store_true", help="check paths only; do not run verification commands")
    p.add_argument("--format", choices=("md", "json"), default="md")
    p.set_defaults(func=_verify)

    p = sub.add_parser("hook", help="SubagentStop hook: verify the active contract; exit 2 sends the subagent back")
    p.add_argument("--path", default=DEFAULT_PATH)
    p.set_defaults(func=_hook)


def _init(a) -> int:
    path = Path(a.path)
    if path.exists() and not a.force:
        print("error: " + t("err_exists", path=path), file=sys.stderr)
        return 2
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_template(_head(Path.cwd()), a.purpose), encoding="utf-8")
    print(t("template_created", path=path))
    return 0


def _lint(a) -> int:
    it = load(a.path)
    found = engine.lint(it)
    for f in found:
        print(f"{f.level}: [{f.code}] {f.text}")
    errors = [f for f in found if f.level == "error"]
    if not errors:
        print(t("lint_ok", w=len(found)))
    return 1 if errors or (a.strict and found) else 0


def report(it, v) -> str:
    out = [f"# {t('h_verify')}", "", f"**{t('h_purpose')}:** {it.purpose}", "", f"**{t('h_end')}:** {it.end_state}", "",
           t("base", base=v.base, n=len(v.files)), "", f"## {t('h_drift')}", ""]
    out += [f"- {t('forbidden', f=x.path, p=x.pattern) if x.state == 'forbidden' else t('outside', f=x.path)}"
            for x in v.drift] or [t("no_drift")]
    out += ["", f"## {t('h_cmds')}", ""]
    if not v.commands:
        out.append(t("not_run"))
    for c in v.commands:
        out.append(f"- `{c.command}`: {t('cmd_ok') if c.exit_code == 0 else t('cmd_fail', c=c.exit_code)}")
        if c.exit_code and c.tail:
            out += ["  ```", *("  " + line for line in c.tail.splitlines()), "  ```"]
    if v.reviewer:
        out += ["", f"## {t('h_review')}", ""] + [f"- {r}" for r in v.reviewer]
    out += ["", t("verdict_ok") if v.ok else t("verdict_bad")]
    return "\n".join(out) + "\n"


def _check(path: str, base: str | None, run: bool):
    it = load(path)
    p = Path(path).resolve()
    root = _root(p.parent)
    try:
        rel = p.relative_to(root).as_posix()
    except ValueError:
        rel = ""
    ignore = tuple(x for x in (rel, ".clarent/**") if x)
    try:
        v = engine.verify(it, root, base=base, run=run, ignore=ignore, since=p.stat().st_mtime)
    except ValueError as e:
        raise IntentError(str(e))
    return it, v


def _verify(a) -> int:
    it, v = _check(a.path, a.base, not a.no_run)
    if a.format == "json":
        from dataclasses import asdict
        print(json.dumps({"ok": v.ok, **asdict(v)}, indent=2, ensure_ascii=False))
    else:
        print(report(it, v), end="")
    return 0 if v.ok else 2


def _hook(a) -> int:
    """Claude Code SubagentStop hook. Reads the hook JSON on stdin (uses `cwd`). Exit 2 + stderr = keep working."""
    try:
        data = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        data = {}
    cwd = Path(data.get("cwd") or os.getcwd())
    path = cwd / a.path
    if not path.is_file():
        return 0                                  # no active contract: nothing to enforce
    counter = path.with_suffix(".attempts")
    it, v = _check(str(path), None, True)
    if v.ok:
        counter.unlink(missing_ok=True)
        return 0
    n = int(counter.read_text() or 0) + 1 if counter.is_file() else 1
    if n > HOOK_MAX_ATTEMPTS:
        counter.unlink(missing_ok=True)
        print(t("hook_giveup", n=HOOK_MAX_ATTEMPTS), file=sys.stderr)
        return 0
    counter.write_text(str(n))
    print(report(it, v), file=sys.stderr, end="")
    return 2


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="clarent-intent", description="Commander's Intent delegation contract")
    ap.add_argument("--lang", choices=sorted(i18n.M), default=i18n.get_lang(),
                    help="output language (default: $CLARENT_LANG or en)")
    commands = ap.add_subparsers(dest="cmd", required=True)
    register(commands)
    commands.metavar = "<command> {" + ",".join(commands.choices) + "}"
    args = ap.parse_args(argv)
    i18n.set_lang(args.lang)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        return args.func(args)
    except IntentError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

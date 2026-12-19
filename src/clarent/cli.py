"""`clarent` command: list methods, check their health, and delegate to a method's own CLI.

    clarent list [--format json]
    clarent doctor [method ...] [--fail-on-stale] [--format json]
    clarent [--lang CODE] <method> <args...>     e.g.  clarent ach score analysis.json
    clarent completion {bash,zsh}
"""
from __future__ import annotations

import argparse
import difflib
import importlib
import json
import os
import shlex
import sys

from . import __version__, registry

_BUILTIN_COMMANDS = ("list", "doctor", "init", "hook", "mcp", "completion")

USAGE = """usage: clarent [--lang CODE] {list,doctor,init,hook,mcp,completion,<method>} ...

commands:
  list [--format json]     show the available methods
  doctor [method ...] [--fail-on-stale] [--format json]
                           validate manifests, cards, skills and sources
  init [--yes] [--dry-run] set up hooks, the MCP server and the GitHub Action for this project
  hook <name>              optional Claude Code hooks (see docs/integrations/hooks.md)
  mcp                      start the MCP server (needs: pip install 'clarent-methods[mcp]')
  completion {bash,zsh}     print a shell completion script
  <method> ...             run a method's own CLI (try: clarent list)
"""

_COMPLETION_CHOICES = """\
# Populate the caller's local candidates from the words before the cursor.
_clarent_choices() {
    while [[ ${1-} == --lang ]]; do
        if (( $# == 1 )); then
            candidates=(en es)
            return
        fi
        shift 2
    done
    case "$#:${1-}" in
        0:) candidates=(--help --version --lang @COMMANDS@) ;;
        1:completion) candidates=(bash zsh) ;;
    esac
}
"""

_SHELL_COMPLETIONS = {
    "bash": """\
_clarent_complete() {
    local -a candidates=()
    local current=${COMP_WORDS[COMP_CWORD]} candidate
    _clarent_choices "${COMP_WORDS[@]:1:COMP_CWORD-1}"
    COMPREPLY=()
    for candidate in "${candidates[@]}"; do
        if [[ $candidate == "$current"* ]]; then
            COMPREPLY+=("$candidate")
        fi
    done
}
complete -o default -F _clarent_complete clarent
""",
    "zsh": """\
_clarent_complete() {
    local -a candidates=()
    _clarent_choices "${(@)words[2,CURRENT-1]}"
    if (( ${#candidates[@]} )); then
        compadd -a candidates
    else
        _files
    fi
}
compdef _clarent_complete clarent
""",
}


def _pop_lang(argv: list[str]) -> list[str]:
    out, i = [], 0
    while i < len(argv):
        if argv[i] == "--lang" and i + 1 < len(argv):
            os.environ["CLARENT_LANG"] = argv[i + 1]
            i += 2
        else:
            out.append(argv[i])
            i += 1
    return out


def _apply_lang(method: registry.Method, lang: str) -> None:
    name = f"{method.module}.i18n"
    try:
        i18n = importlib.import_module(name)
    except ModuleNotFoundError as exc:
        if exc.name != name:
            raise
        return
    if lang not in i18n.M:
        print(f"warning: {method.id} has no {lang!r} messages; using English", file=sys.stderr)
        os.environ["CLARENT_LANG"] = lang = "en"
    # Some methods cache CLARENT_LANG when their package is imported.
    if hasattr(i18n, "set_lang"):
        i18n.set_lang(lang)


def _list(args: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="clarent list", description="Show the available methods.")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    options = parser.parse_args(args)
    methods = registry.discover()
    if options.format == "json":
        print(json.dumps([{"id": m.id, "status": m.manifest.get("status"), "family": m.manifest.get("family"),
                           "summary": m.manifest.get("summary")} for m in methods], indent=2))
        return 0
    if not methods:
        print("no methods found (set CLARENT_METHODS_DIR?)", file=sys.stderr)
        return 1
    width = max(len(m.id) for m in methods)
    for m in methods:
        print(f"{m.id:<{width}}  {m.manifest.get('status', '?'):<12}  {m.manifest.get('summary', '')}")
    return 0


def _doctor(args: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="clarent doctor",
                                     description="Validate manifests, cards, skills and sources.")
    parser.add_argument("methods", nargs="*", metavar="method", help="methods to check (default: all)")
    parser.add_argument("--fail-on-stale", action="store_true",
                        help=f"also fail on novelty claims older than {registry.NOVELTY_MAX_AGE_DAYS} days")
    parser.add_argument("--format", choices=("text", "json"), default="text",
                        help="json prints [{method, ok, problems: [{level, message}]}], level is error or warning")
    options = parser.parse_intermixed_args(args)   # options may come before, between or after method ids
    methods = registry.discover()
    if options.methods:
        methods = [m for m in methods if m.id in options.methods]
        unknown = set(options.methods) - {m.id for m in methods}
        if unknown:
            print(f"error: unknown method(s): {', '.join(sorted(unknown))}", file=sys.stderr)
            return 2
    report = []
    for m in methods:
        problems, stale = registry.doctor(m), registry.stale_claims(m)
        ok = not problems and not (stale and options.fail_on_stale)
        report.append({"method": m.id, "ok": ok,
                       "problems": [{"level": "error", "message": p} for p in problems]
                       + [{"level": "warning", "message": w} for w in stale]})
        if options.format == "text":
            tag = " (experimental)" if m.manifest.get("status") == "experimental" else ""
            print(f"{'ok  ' if ok else 'FAIL'} {m.id}{tag}")
            for p in problems:
                print(f"     - {p}")
            for w in stale:
                print(f"     ! {w}")
    if options.format == "json":
        print(json.dumps(report, indent=2))
    return 0 if all(r["ok"] for r in report) else 1


def _completion(args: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="clarent completion", description="Print a shell completion script.")
    parser.add_argument("shell", choices=_SHELL_COMPLETIONS)
    shell = parser.parse_args(args).shell
    method_ids = [method.id for method in registry.discover()]
    commands = " ".join(shlex.quote(command) for command in (*_BUILTIN_COMMANDS, *method_ids))
    print(_COMPLETION_CHOICES.replace("@COMMANDS@", commands) + _SHELL_COMPLETIONS[shell], end="")
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = _pop_lang(list(sys.argv[1:] if argv is None else argv))
    if not argv or argv[0] in ("-h", "--help"):
        print(USAGE)
        return 0
    if argv[0] == "--version":
        print(__version__)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "list":
        return _list(rest)
    if cmd == "doctor":
        return _doctor(rest)
    if cmd == "completion":
        return _completion(rest)
    if cmd == "init":
        from . import init
        return init.main(rest)
    if cmd == "hook":
        from . import hooks
        return hooks.main(rest)
    if cmd == "mcp":
        from . import mcp_server
        return mcp_server.main(rest)
    methods = registry.discover()
    for m in methods:
        if m.id == cmd:
            method_main = registry.get_main(m)
            lang = os.environ.get("CLARENT_LANG")
            if lang is not None:
                _apply_lang(m, lang)
            return method_main(rest)
    method_ids = sorted(m.id for m in methods)
    matches = difflib.get_close_matches(cmd, [*_BUILTIN_COMMANDS, *method_ids], n=1)
    suggestion = f"; did you mean {matches[0]!r}?" if matches else ""
    installed = ", ".join(method_ids) if method_ids else "(none)"
    print(f"error: unknown command or method {cmd!r}{suggestion}\n"
          f"Installed methods: {installed}\n{USAGE}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())

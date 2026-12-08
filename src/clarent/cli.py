"""`clarent` command: list methods, check their health, and delegate to a method's own CLI.

    clarent list [--format json]
    clarent doctor [method ...] [--fail-on-stale] [--format json]
    clarent [--lang en|es] <method> <args...>     e.g.  clarent ach score analysis.json
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import sys

from . import __version__, registry

USAGE = """usage: clarent [--lang en|es] {list,doctor,<method>} ...

commands:
  list [--format json]     show the available methods
  doctor [method ...] [--fail-on-stale] [--format json]
                           validate manifests, cards, skills and sources
  init [--yes] [--dry-run] set up hooks, the MCP server and the GitHub Action for this project
  hook <name>              optional Claude Code hooks (see docs/integrations/hooks.md)
  mcp                      start the MCP server (needs: pip install 'clarent-methods[mcp]')
  <method> ...             run a method's own CLI (try: clarent list)
"""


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
            return registry.get_main(m)(rest)
    method_ids = sorted(m.id for m in methods)
    matches = difflib.get_close_matches(cmd, ["list", "doctor", "init", "hook", "mcp", *method_ids], n=1)
    suggestion = f"; did you mean {matches[0]!r}?" if matches else ""
    installed = ", ".join(method_ids) if method_ids else "(none)"
    print(f"error: unknown command or method {cmd!r}{suggestion}\n"
          f"Installed methods: {installed}\n{USAGE}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())

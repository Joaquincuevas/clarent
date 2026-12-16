"""MCP server: each enabled Clarent method as a tool, for Claude Code, Cursor and other MCP clients.

    pip install 'clarent-methods[mcp]'
    clarent mcp                      # stdio transport

Optional: the core stays stdlib-only; this module imports `mcp` only when the server starts.
Each tool runs the method's own CLI in a subprocess (`python -m clarent <method> ...`) from the directory the
client passes, so a method's output never mixes with the protocol on stdout, and results are exactly the CLI's.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

from . import __version__, registry

TIMEOUT = 600
INSTALL_HINT = "the MCP server needs the optional extra: pip install 'clarent-methods[mcp]'"


def run_method(method: str, args: list[str], cwd: str | None = None, lang: str | None = None) -> dict:
    """Run `clarent <method> <args>` and return exit code, stdout and stderr. Pure function: no MCP needed."""
    if method not in {m.id for m in registry.discover()}:
        return {"exit_code": 2, "stdout": "", "stderr": f"unknown method {method!r}"}
    if not isinstance(args, list) or not all(isinstance(a, str) for a in args):
        return {"exit_code": 2, "stdout": "", "stderr": "args must be a list of strings"}
    workdir = Path(cwd or os.getcwd())
    if not workdir.is_dir():
        return {"exit_code": 2, "stdout": "", "stderr": f"not a directory: {workdir}"}
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONPATH": os.pathsep.join(
        p for p in (str(Path(__file__).resolve().parent.parent), os.environ.get("PYTHONPATH", "")) if p)}
    if lang:
        env["CLARENT_LANG"] = lang
    try:
        r = subprocess.run([sys.executable, "-m", "clarent", method, *args], cwd=workdir, env=env,
                           capture_output=True, text=True, encoding="utf-8", timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return {"exit_code": 124, "stdout": "", "stderr": f"timed out after {TIMEOUT} s"}
    return {"exit_code": r.returncode, "stdout": r.stdout, "stderr": r.stderr}


def tool_description(m: registry.Method) -> str:
    """Manifest summary plus the method's own --help, so a client knows the subcommands."""
    help_text = run_method(m.id, ["--help"])["stdout"].strip()
    return (f"{m.manifest.get('name', m.id)} ({m.manifest.get('status', '')}). {m.manifest.get('summary', '')}\n\n"
            f"Call with `args`, the command line after `clarent {m.id}` (e.g. [\"score\", \"analysis.json\"]), and "
            f"`cwd`, the directory that relative paths refer to. Exit code 0 = ok; 1 = the method found something "
            f"actionable (see its help); 2 = invalid input.\n\n{help_text}")


def _make_tool(method_id: str):
    def tool(args: list[str], cwd: str | None = None, lang: str | None = None) -> dict:
        return run_method(method_id, args, cwd, lang)
    tool.__name__ = method_id.replace("-", "_")
    return tool


SHELL_WARNING = ("\n\nWARNING: `intent verify` and `intent hook` run the shell commands listed in the contract's "
                 "`verification`. Only verify contracts you trust.")


def served_methods(include_experimental: bool = False) -> list[registry.Method]:
    """Return methods enabled for MCP, excluding experimental methods by default."""
    return [m for m in registry.discover()
            if m.manifest.get("surfaces", {}).get("mcp") is True
            and (include_experimental or m.manifest.get("status") != "experimental")]


def build_server(include_experimental: bool = False):
    try:
        from mcp.server.mcpserver import MCPServer
        from mcp.types import ToolAnnotations
    except ImportError as e:   # mcp missing, or a 1.x install without MCPServer
        raise SystemExit(f"{INSTALL_HINT} ({e})")
    server = MCPServer(name="clarent", version=__version__,
                       instructions="Classic decision and engineering methods with deterministic engines. "
                                    "Each tool runs one method's CLI; read its description for the subcommands.")

    methods = served_methods(include_experimental)

    def list_methods() -> list[dict]:
        """List the served Clarent methods with their status and summary."""
        return [{"id": m.id, "status": m.manifest.get("status"), "summary": m.manifest.get("summary")}
                for m in methods]

    server.add_tool(list_methods, name="list_methods")
    for m in methods:
        desc = tool_description(m) + (SHELL_WARNING if m.id == "intent" else "")
        # not read-only: init/collect/log write files, and intent runs commands (found by this PR's own red team)
        server.add_tool(_make_tool(m.id), name=m.id.replace("-", "_"), description=desc,
                        annotations=ToolAnnotations(read_only_hint=False, destructive_hint=m.id == "intent",
                                                    open_world_hint=False))
    return server


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="clarent mcp", description="Start the MCP server over stdio.")
    parser.add_argument("--include-experimental", action="store_true",
                        help="also serve experimental methods with MCP enabled in their manifests")
    options = parser.parse_args(argv)
    build_server(include_experimental=options.include_experimental).run("stdio")
    return 0


if __name__ == "__main__":
    sys.exit(main())

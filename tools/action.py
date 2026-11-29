"""Body of the Clarent GitHub Action (action.yml). Stdlib only; uses the `gh` CLI that GitHub runners ship.

Each method is a *handler*: a function that returns (markdown, failed). To add a method (for example `gate`, issue
#5), write a handler and add it to HANDLERS; nothing else changes. Inputs arrive as INPUT_* environment variables.
"""
from __future__ import annotations

import glob
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

MARKER = "<!-- clarent-action -->"
MAX_SECTION = 20000   # GitHub comments are capped at 65536 characters


def env(name: str, default: str = "") -> str:
    return os.environ.get(f"INPUT_{name.upper().replace('-', '_')}", default).strip()


def clarent(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-m", "clarent", *args], capture_output=True, text=True, encoding="utf-8")


def _cut(text: str) -> str:
    return text if len(text) <= MAX_SECTION else text[:MAX_SECTION] + "\n\n_(cut; the full report is in the job log)_\n"


def handle_redteam() -> tuple[str, bool]:
    files = sorted(glob.glob(env("redteam-findings", ".clarent/redteam/*.json")))
    fail_on = env("redteam-fail-on")
    if not files:
        cat = clarent("redteam", "catalog").stdout
        return (f"### redteam\n\nNo findings file in this PR (`{env('redteam-findings', '.clarent/redteam/*.json')}`). "
                "Run `/clarent-methods:redteam` on the change and commit its findings to get a checked report. "
                f"The six questions to ask meanwhile:\n\n<details><summary>attack classes</summary>\n\n```\n{cat}```\n</details>\n",
                False)
    out, failed = ["### redteam"], False
    for f in files:
        args = ["redteam", "check", f] + (["--fail-on", fail_on] if fail_on else [])
        r = clarent(*args)
        print(r.stdout)
        failed |= r.returncode == 2 or (bool(fail_on) and r.returncode == 1)   # invalid file, or --fail-on reached
        out.append(f"<details><summary><code>{f}</code> (exit {r.returncode})</summary>\n\n{_cut(r.stdout or r.stderr)}\n</details>")
    return "\n\n".join(out) + "\n", failed


def handle_spc() -> tuple[str, bool]:
    wf = env("spc-workflow", "ci.yml")
    branch = env("spc-branch", "main")
    repo = ["--repo", env("spc-repo")] if env("spc-repo") else []
    r = subprocess.run(["gh", "run", "list", "--workflow", wf, "--branch", branch, "--limit", env("spc-limit", "200"),
                        "--json", "databaseId,startedAt,updatedAt,headSha,conclusion,status,number", *repo],
                       capture_output=True, text=True)
    if env("spc-repo"):
        wf = f"{env('spc-repo')}: {wf}"
    if r.returncode:
        return f"### spc\n\nCould not read runs of `{wf}` on `{branch}`: `{r.stderr.strip()}`\n", False
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
        fh.write(r.stdout)
    n = sum(1 for x in json.loads(r.stdout) if x.get("conclusion") == "success")
    window = int(env("spc-window", "5") or 1)
    if n < 20 * window:   # fewer than 20 charted points: limits would be noise (see methods/spc/CARD.md)
        return (f"### spc — duration of `{wf}` on `{branch}`\n\nOnly {n} successful runs; a chart needs about "
                f"{20 * window} (20 points of {window}). Nothing to say yet.\n"), False
    args = ["spc", "chart", "--gh-json", fh.name, "--rules", env("spc-rules", "beyond-3sigma,run"),
            "--window", env("spc-window", "5")]
    if env("spc-baseline"):
        args += ["--baseline", env("spc-baseline")]
    c = clarent(*args)
    print(c.stdout or c.stderr)
    if c.returncode == 2:   # too few runs is the common case in a young repository
        return f"### spc\n\n`{wf}` on `{branch}`: {n} successful runs, not enough to chart (`{c.stderr.strip()}`).\n", False
    body = c.stdout.split("## Points")[0].strip()
    signal = "No signal" not in body
    return (f"### spc — duration of `{wf}` on `{branch}` ({n} successful runs)\n\n"
            + body.split("\n", 1)[1].strip() + "\n"), signal and env("spc-fail-on-signal") == "true"


# The extension point. gate (issue #5): def handle_gate() -> tuple[str, bool]: run `clarent gate check <file>`
# on the PR description or the proposal files and return its report; then add "gate": handle_gate below.
HANDLERS = {"redteam": handle_redteam, "spc": handle_spc}


def post(body: str) -> None:
    pr = env("pr-number") or os.environ.get("CLARENT_PR", "")
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    if not pr or not repo or env("comment", "true") != "true":
        return
    existing = subprocess.run(["gh", "api", f"repos/{repo}/issues/{pr}/comments", "--paginate", "--jq",
                               f'.[] | select(.body | startswith("{MARKER}")) | .id'], capture_output=True, text=True)
    ids = existing.stdout.split()
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
        json.dump({"body": body}, fh)
    if ids:
        cmd = ["gh", "api", "-X", "PATCH", f"repos/{repo}/issues/comments/{ids[0]}", "--input", fh.name]
    else:
        cmd = ["gh", "api", "-X", "POST", f"repos/{repo}/issues/{pr}/comments", "--input", fh.name]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(f"::warning::could not post the PR comment: {r.stderr.strip()}")


def main() -> int:
    methods = [m.strip() for m in env("methods", "redteam,spc").split(",") if m.strip()]
    sections, failed = [], False
    for m in methods:
        h = HANDLERS.get(m)
        if h is None:
            sections.append(f"### {m}\n\nNo handler for `{m}` in this action yet (see `tools/action.py`, HANDLERS).\n")
            continue
        text, bad = h()
        sections.append(text)
        failed |= bad
    body = f"{MARKER}\n## Clarent\n\n" + "\n".join(sections) + "\n<sub>Deterministic engines; nothing here was written by a model at CI time.</sub>\n"
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        Path(os.environ["GITHUB_STEP_SUMMARY"]).write_text(body, encoding="utf-8")
    post(body)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

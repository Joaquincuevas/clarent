"""intent engine: `lint` the contract before delegating, `verify` the result after. Deterministic.

From ADP 6-0 (2012): intent is the *purpose* and the *end state*. Everything else here is Clarent's own:
the verification commands, stop conditions, path constraints and every lint heuristic below.

lint
  E  a required field is missing or empty (purpose, end_state, verification, stop_conditions)
  E  a path is both allowed and forbidden by the same literal pattern
  W  end_state names nothing observable (no number, comparison, backticked command or file path) — the
     verification commands still count, so this is a warning, not an error
  W  micromanagement: 4 or more numbered or imperative step-like key_tasks (Clarent's threshold), which tells
     *how* instead of *what for*
  W  allowed_paths is empty: verify cannot detect out-of-scope changes, only forbidden ones
verify
  - changed files = `git diff --name-only <base>` + untracked files (`git ls-files --others --exclude-standard`)
    modified after the contract file was written (older untracked files were there before the delegation)
  - each file: forbidden (matches forbidden_paths) > outside (allowed_paths given and none matches) > ok
  - every verification command is run with the shell, from the repository root; exit 0 = passed
  - must / must_not cannot be checked by a program: they are listed for the reviewer, never "passed"
"""
from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .i18n import t
from .model import REQUIRED, Intent, matches

MICRO_STEPS = 4
OBSERVABLE = re.compile(r"`[^`]+`|\d|[<>]=?|==|\bexit\b|\bpasses?\b|\bfails?\b|\breturns?\b|[\w.-]+/[\w./-]+|\.\w{1,5}\b",
                        re.I)
STEP = re.compile(r"^\s*(?:\d+[.)]\s|(?:step\s*\d+|first|then|next|after that|finally)\b)", re.I)


@dataclass(frozen=True)
class Finding:
    level: str      # "error" | "warning"
    code: str
    text: str


def lint(it: Intent) -> list[Finding]:
    out = []
    for k in REQUIRED:
        if not getattr(it, k):
            out.append(Finding("error", f"missing-{k}", t("e_missing", key=k)))
    clash = sorted(set(it.allowed_paths) & set(it.forbidden_paths))
    if clash:
        out.append(Finding("error", "path-clash", t("e_clash", p=", ".join(clash))))
    if it.end_state and not OBSERVABLE.search(it.end_state):
        out.append(Finding("warning", "end-state-not-observable", t("w_observable")))
    steps = [k for k in it.key_tasks if STEP.match(k)]
    if len(steps) >= MICRO_STEPS:
        out.append(Finding("warning", "micromanagement", t("w_micro", n=len(steps))))
    if not it.allowed_paths:
        out.append(Finding("warning", "no-allowed-paths", t("w_no_allowed")))
    return out


@dataclass(frozen=True)
class FileCheck:
    path: str
    state: str      # "ok" | "forbidden" | "outside"
    pattern: str    # the forbidden pattern that matched, or ""


@dataclass(frozen=True)
class CommandCheck:
    command: str
    exit_code: int
    tail: str       # last lines of output, for the report


@dataclass(frozen=True)
class Verification:
    base: str
    files: tuple[FileCheck, ...]
    commands: tuple[CommandCheck, ...]
    reviewer: tuple[str, ...]          # must / must_not, for a human or the agent to confirm

    @property
    def drift(self) -> tuple[FileCheck, ...]:
        return tuple(f for f in self.files if f.state != "ok")

    @property
    def failed(self) -> tuple[CommandCheck, ...]:
        return tuple(c for c in self.commands if c.exit_code != 0)

    @property
    def ok(self) -> bool:
        return not self.drift and not self.failed


def _git(root: Path, *args: str) -> str:
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if r.returncode:
        raise ValueError(t("e_git", cmd="git " + " ".join(args), e=r.stderr.strip()))
    return r.stdout


def changed_files(root: Path, base: str, since: float | None = None) -> list[str]:
    """Tracked changes since `base`, plus untracked files. With `since` (the contract's mtime), untracked files
    last modified before it are left out: they were there before the work was delegated."""
    tracked = _git(root, "diff", "--name-only", base).splitlines()
    untracked = [p for p in _git(root, "ls-files", "--others", "--exclude-standard").splitlines()
                 if p and (since is None or (root / p).stat().st_mtime >= since)]
    return sorted({p for p in tracked + untracked if p})


def check_files(it: Intent, files: list[str], ignore: tuple[str, ...] = ()) -> tuple[FileCheck, ...]:
    out = []
    for f in files:
        if matches(f, ignore):
            continue
        bad = matches(f, it.forbidden_paths)
        if bad:
            out.append(FileCheck(f, "forbidden", bad))
        elif it.allowed_paths and not matches(f, it.allowed_paths):
            out.append(FileCheck(f, "outside", ""))
        else:
            out.append(FileCheck(f, "ok", ""))
    return tuple(out)


def run_commands(it: Intent, root: Path, timeout: int = 600) -> tuple[CommandCheck, ...]:
    out = []
    for cmd in it.verification:
        try:
            r = subprocess.run(cmd, shell=True, cwd=root, capture_output=True, text=True, timeout=timeout)
            tail = "\n".join((r.stdout + r.stderr).strip().splitlines()[-5:])
            out.append(CommandCheck(cmd, r.returncode, tail))
        except subprocess.TimeoutExpired:
            out.append(CommandCheck(cmd, 124, t("timeout", s=timeout)))
    return tuple(out)


def verify(it: Intent, root: Path, *, base: str | None = None, run: bool = True,
           ignore: tuple[str, ...] = (), since: float | None = None) -> Verification:
    b = base or it.base or "HEAD"
    files = check_files(it, changed_files(root, b, since), ignore)
    cmds = run_commands(it, root) if run else ()
    reviewer = tuple(f"must: {m}" for m in it.must) + tuple(f"must not: {m}" for m in it.must_not)
    return Verification(b, files, cmds, reviewer)

"""The intent contract: an `intent.md` file with TOML front matter between `+++` lines, then free Markdown.

    +++
    purpose = "Why this is being done"                       # required (ADP 6-0: purpose)
    end_state = "What is observably true when it is done"    # required (ADP 6-0: end state)
    verification = ["python -m pytest tests/http"]          # required: commands that check the end state
    stop_conditions = ["the public API would change"]       # required: when to stop and ask
    key_tasks = ["..."]                                      # optional (Clarent's addition)
    freedom = ["choose the retry library"]                   # optional: what may be decided without asking
    base = "<commit>"                                        # optional: diff base for `verify` (init sets it)

    [constraints]                                            # optional (Clarent's addition)
    allowed_paths = ["src/http/**", "tests/http/**"]
    forbidden_paths = ["infra/**"]
    must = ["keep the retry behaviour"]
    must_not = ["add a dependency"]
    +++

TOML instead of the YAML the spec sketched: the standard library parses TOML (tomllib) and not YAML.
"""
from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from .i18n import t

REQUIRED = ("purpose", "end_state", "verification", "stop_conditions")
LISTS = ("verification", "stop_conditions", "key_tasks", "freedom")
CONSTRAINT_LISTS = ("allowed_paths", "forbidden_paths", "must", "must_not")


class IntentError(ValueError):
    """Invalid input (reported without a traceback)."""


@dataclass(frozen=True)
class Intent:
    purpose: str
    end_state: str
    verification: tuple[str, ...]
    stop_conditions: tuple[str, ...]
    key_tasks: tuple[str, ...] = ()
    freedom: tuple[str, ...] = ()
    allowed_paths: tuple[str, ...] = ()
    forbidden_paths: tuple[str, ...] = ()
    must: tuple[str, ...] = ()
    must_not: tuple[str, ...] = ()
    base: str = ""
    body: str = ""
    raw: dict = field(default_factory=dict)


def split(text: str) -> tuple[str, str]:
    m = re.match(r"\A﻿?\+\+\+[ \t]*\r?\n(.*?)\r?\n\+\+\+[ \t]*(?:\r?\n|\Z)(.*)\Z", text, re.S)
    if not m:
        raise IntentError(t("no_front_matter"))
    return m.group(1), m.group(2)


def _strs(v, key: str) -> tuple[str, ...]:
    if v is None:
        return ()
    if isinstance(v, str):
        v = [v]
    if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
        raise IntentError(t("not_str_list", key=key))
    return tuple(x.strip() for x in v if x.strip())


def parse(text: str) -> Intent:
    front, body = split(text)
    try:
        d = tomllib.loads(front)
    except tomllib.TOMLDecodeError as e:
        raise IntentError(t("bad_toml", e=e))
    unknown = set(d) - set(REQUIRED) - set(LISTS) - {"constraints", "base"}
    if unknown:
        raise IntentError(t("unknown_keys", keys=", ".join(sorted(unknown))))
    c = d.get("constraints", {})
    if not isinstance(c, dict):
        raise IntentError(t("constraints_table"))
    unknown_c = set(c) - set(CONSTRAINT_LISTS)
    if unknown_c:
        raise IntentError(t("unknown_keys", keys=", ".join(f"constraints.{k}" for k in sorted(unknown_c))))
    for k in ("purpose", "end_state", "base"):
        if k in d and not isinstance(d[k], str):
            raise IntentError(t("not_str", key=k))
    return Intent(
        purpose=str(d.get("purpose", "")).strip(), end_state=str(d.get("end_state", "")).strip(),
        verification=_strs(d.get("verification"), "verification"),
        stop_conditions=_strs(d.get("stop_conditions"), "stop_conditions"),
        key_tasks=_strs(d.get("key_tasks"), "key_tasks"), freedom=_strs(d.get("freedom"), "freedom"),
        allowed_paths=_strs(c.get("allowed_paths"), "constraints.allowed_paths"),
        forbidden_paths=_strs(c.get("forbidden_paths"), "constraints.forbidden_paths"),
        must=_strs(c.get("must"), "constraints.must"), must_not=_strs(c.get("must_not"), "constraints.must_not"),
        base=str(d.get("base", "")).strip(), body=body, raw=d)


def load(path: str) -> Intent:
    try:
        return parse(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise IntentError(t("err_no_file", path=path))


def glob_re(pattern: str) -> re.Pattern:
    """Git-style path glob: `**` any depth, `*` and `?` within one segment, a trailing `/` or a bare directory name
    matches everything below it."""
    p = pattern.strip()
    p = p[2:] if p.startswith("./") else p
    if p.endswith("/"):
        p += "**"
    out, i = "", 0
    while i < len(p):
        if p.startswith("**/", i):
            out += "(?:.*/)?"; i += 3
        elif p.startswith("**", i):
            out += ".*"; i += 2
        elif p[i] == "*":
            out += "[^/]*"; i += 1
        elif p[i] == "?":
            out += "[^/]"; i += 1
        else:
            out += re.escape(p[i]); i += 1
    return re.compile(rf"\A{out}(?:/.*)?\Z")


def matches(path: str, patterns) -> str | None:
    """The first pattern that matches `path`, or None."""
    for pat in patterns:
        if glob_re(pat).match(path):
            return pat
    return None

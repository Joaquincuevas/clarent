"""History of finished work items (PRs or merges) and how to build it. Stdlib only.

history.json: {"schema": "clarent.rcf/1", "source": "...", "items": [
    {"id": "#123", "start": ISO, "end": ISO, "paths": ["src/a.py", ...], "labels": [...], "size": 42, "author": "x"}]}
Duration = end - start in days. From gh: PR opened -> merged. From git: first commit of the merged branch -> merge.
"""
from __future__ import annotations

import datetime as dt
import json
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .i18n import t

SCHEMA = "clarent.rcf/1"


class RCFError(ValueError):
    """Invalid input (reported without a traceback)."""


@dataclass(frozen=True)
class Item:
    id: str
    start: dt.datetime
    end: dt.datetime
    paths: tuple[str, ...]
    labels: tuple[str, ...]
    size: int
    author: str

    @property
    def days(self) -> float:
        return max(0.0, (self.end - self.start).total_seconds() / 86400)


def ts(s: str) -> dt.datetime:
    try:
        d = dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        raise RCFError(t("bad_date", v=s))
    return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)


def from_dict(d: dict) -> Item:
    for k in ("id", "start", "end"):
        if not d.get(k):
            raise RCFError(t("missing", key=k, id=d.get("id", "?")))
    return Item(str(d["id"]), ts(d["start"]), ts(d["end"]), tuple(d.get("paths") or ()), tuple(d.get("labels") or ()),
                int(d.get("size") or 0), str(d.get("author") or ""))


def to_dict(i: Item) -> dict:
    return {"id": i.id, "start": i.start.isoformat(), "end": i.end.isoformat(), "paths": list(i.paths),
            "labels": list(i.labels), "size": i.size, "author": i.author}


def load(path: str) -> list[Item]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise RCFError(t("err_no_file", path=path))
    except json.JSONDecodeError as e:
        raise RCFError(t("err_bad_json", path=path, e=e))
    if not isinstance(data, dict) or data.get("schema") != SCHEMA or not isinstance(data.get("items"), list):
        raise RCFError(t("bad_history", schema=SCHEMA))
    return [from_dict(x) for x in data["items"]]


def save(path: str, items: list[Item], source: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps({"schema": SCHEMA, "source": source, "items": [to_dict(i) for i in items]},
                                     indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def from_gh_prs(prs: list[dict]) -> list[Item]:
    """`gh pr list --state merged --json number,createdAt,mergedAt,additions,deletions,labels,author,files`."""
    out = []
    for p in prs:
        if not p.get("mergedAt"):
            continue
        out.append(Item(f"#{p['number']}", ts(p["createdAt"]), ts(p["mergedAt"]),
                        tuple(f["path"] for f in p.get("files") or ()),
                        tuple(lb["name"] for lb in p.get("labels") or ()),
                        int(p.get("additions", 0)) + int(p.get("deletions", 0)),
                        (p.get("author") or {}).get("login", "")))
    return sorted(out, key=lambda i: i.end)


def _git(root: Path, *args: str) -> str:
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if r.returncode:
        raise RCFError(t("git_failed", cmd=" ".join(args), e=r.stderr.strip()))
    return r.stdout


def from_git(root: Path, limit: int = 500) -> list[Item]:
    """Merge commits: start = oldest author date in merge^1..merge^2, end = merge committer date."""
    out = []
    for line in _git(root, "log", "--merges", f"-n{limit}", "--format=%H%x09%cI%x09%an").splitlines():
        sha, end, author = line.split("\t")
        dates = _git(root, "log", "--format=%aI", f"{sha}^1..{sha}^2").split()
        if not dates:
            continue
        stat = _git(root, "diff", "--numstat", f"{sha}^1", sha).splitlines()
        paths, size = [], 0
        for s in stat:
            a, d, p = s.split("\t", 2)
            paths.append(p)
            size += (int(a) if a.isdigit() else 0) + (int(d) if d.isdigit() else 0)
        out.append(Item(sha[:12], min(ts(x) for x in dates), ts(end), tuple(paths), (), size, author))
    return sorted(out, key=lambda i: i.end)

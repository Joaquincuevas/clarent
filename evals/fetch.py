"""Rebuild each ACH case's pre-fix context from GitHub. Needs the `gh` CLI (authenticated); not needed by run.py.

    python evals/fetch.py [case-id ...]

For every evals/ach/<id>/case.json it downloads the issue thread and writes:
  context.md   the issue body and every comment created strictly before `cutoff`, verbatim, each with its URL
  case.json    adds "thread": how many comments and hours the real thread needed to reach `cause_comment`
"""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "ach"
MAX_CHARS = 4000  # per post; long logs are cut and marked


def _ts(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def _thread(repo: str, n: int) -> dict:
    out = subprocess.run(["gh", "issue", "view", str(n), "-R", repo, "--json",
                          "title,body,url,createdAt,author,comments"], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def _cut(text: str) -> str:
    text = (text or "").replace("\r\n", "\n").strip()
    return text if len(text) <= MAX_CHARS else text[:MAX_CHARS] + "\n\n[... cut by evals/fetch.py ...]"


def build(case_dir: Path) -> None:
    case = json.loads((case_dir / "case.json").read_text(encoding="utf-8"))
    th = _thread(case["repo"], case["number"])
    cutoff = _ts(case["cutoff"])
    parts = [f"# {th['title']}\n", f"Source: {th['url']} (opened {th['createdAt']}). "
             f"Everything below is copied verbatim from the thread, up to {case['cutoff']} (exclusive).\n",
             f"## Issue body\n\n{_cut(th['body'])}\n"]
    kept = 0
    for c in th["comments"]:
        if _ts(c["createdAt"]) >= cutoff:
            break
        kept += 1
        parts.append(f"## Comment {kept} — {c['createdAt']} — {c['url']}\n\n{_cut(c['body'])}\n")
    (case_dir / "context.md").write_text("\n".join(parts), encoding="utf-8")

    # thread cost to reach the cause: comments up to and including cause_comment
    cause = case["cause_comment"]
    idx = next((i + 1 for i, c in enumerate(th["comments"]) if c["url"] == cause), 0)  # 0 = stated in the body
    at = th["comments"][idx - 1]["createdAt"] if idx else th["createdAt"]
    case["thread"] = {"comments_before_cutoff": kept, "comments_to_cause": idx,
                      "hours_to_cause": round((_ts(at) - _ts(th["createdAt"])).total_seconds() / 3600, 1)}
    (case_dir / "case.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{case['id']}: {kept} comments before cutoff, cause at comment {idx}, {case['thread']['hours_to_cause']} h")


if __name__ == "__main__":
    wanted = set(sys.argv[1:])
    for d in sorted(p for p in ROOT.iterdir() if (p / "case.json").is_file()):
        if not wanted or d.name in wanted:
            build(d)

"""Fail if CITATION.cff disagrees with the release metadata.

    python tools/check_citation.py

CITATION.cff `version` must equal `version` in pyproject.toml, and its `date-released` must be the date of that
version's heading in CHANGELOG.md (`## [X.Y.Z] - YYYY-MM-DD`). Stdlib only: the two keys are read with a regex, not a
YAML parser.
"""
from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _key(cff: str, key: str) -> str | None:
    m = re.search(rf"^{key}:\s*[\"']?([^\"'\s#]+)", cff, re.M)
    return m.group(1) if m else None


def problems(root: Path = ROOT) -> list[str]:
    cff_path = root / "CITATION.cff"
    if not cff_path.is_file():
        return ["CITATION.cff is missing"]
    cff = cff_path.read_text(encoding="utf-8")
    version = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    out = []
    if _key(cff, "version") != version:
        out.append(f"CITATION.cff version is {_key(cff, 'version')!r}, pyproject.toml says {version!r}")
    m = re.search(rf"^## \[{re.escape(version)}\] - (\d{{4}}-\d{{2}}-\d{{2}})", (root / "CHANGELOG.md").read_text(encoding="utf-8"), re.M)
    if not m:
        out.append(f"CHANGELOG.md has no dated '## [{version}] - YYYY-MM-DD' heading")
    elif _key(cff, "date-released") != m.group(1):
        out.append(f"CITATION.cff date-released is {_key(cff, 'date-released')!r}, CHANGELOG.md dates {version} {m.group(1)!r}")
    return out


if __name__ == "__main__":
    found = problems()
    for p in found:
        print(p, file=sys.stderr)
    if not found:
        print("CITATION.cff matches pyproject.toml and CHANGELOG.md")
    sys.exit(1 if found else 0)

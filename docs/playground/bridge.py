"""Transport adapter only; every calculation and validation uses the real engines."""
import json
from pathlib import Path
import shutil
import sys

for method in ("ach", "triz-matrix", "redteam"):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "methods" / method))

from clarent_ach import engine as ach, i18n as ach_i18n, model as ach_model
from clarent_triz import engine as triz, i18n as triz_i18n, model as triz_model
from clarent_redteam import engine as redteam, i18n as redteam_i18n, model as redteam_model

_matrix = triz_model.load()


def dispatch(raw):
    request = json.loads(raw)
    lang = request.get("lang", "en")
    for module in (ach_i18n, triz_i18n, redteam_i18n):
        module.set_lang(lang)
    method = request["method"]
    if method == "catalog":
        result = [{"id": p.id, "name": p.name(), "software": p.software()} for p in _matrix.params.values()]
    elif method == "ach":
        result = ach.to_dict(ach.score(ach_model.parse(request["data"])))
    elif method == "triz":
        result = triz.lookup_dict(triz.lookup(_matrix, str(request["improving"]), str(request["worsening"])))
    elif method == "redteam":
        # Each run gets a clean virtual filesystem. Never synthesize quote evidence.
        root = Path("/playground-input")
        if root.exists():
            shutil.rmtree(root)
        root.mkdir()
        files = request["files"]
        if not isinstance(files, dict) or not files:
            raise ValueError("Supply target files as a JSON object: {\"path\": \"file contents\"}.")
        for name, content in files.items():
            path = root / name
            if not name or Path(name).is_absolute() or ".." in Path(name).parts or not isinstance(content, str):
                raise ValueError("Target filenames must be relative paths and contents must be text.")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        findings = redteam_model.parse(request["data"], root, root=root)
        result = redteam.to_dict(redteam.analyze(findings), findings.title)
    else:
        raise ValueError("Unknown method")
    return json.dumps(result, ensure_ascii=False)

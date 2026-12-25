"""Transport adapter only; every calculation and validation uses the real engines."""
import json
from pathlib import Path
import shutil
import sys

for method in ("ach", "triz-matrix", "redteam", "kt"):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "methods" / method))

from clarent_ach import engine as ach, i18n as ach_i18n, model as ach_model
from clarent_triz import engine as triz, i18n as triz_i18n, model as triz_model
from clarent_redteam import engine as redteam, i18n as redteam_i18n, model as redteam_model
from clarent_kt import bridge as kt_bridge, engine as kt, i18n as kt_i18n, model as kt_model

_matrix = triz_model.load()


def _run_kt(request):
    root = Path("/playground-kt")
    if root.exists():
        shutil.rmtree(root)
    root.mkdir()
    raw_name = Path(str(request.get("name") or "runs.csv")).name
    name = raw_name if raw_name and raw_name not in (".", "..") else "runs.csv"
    runs_text = request.get("runs")
    if not isinstance(runs_text, str) or not runs_text.strip():
        raise kt_model.KTError(kt_i18n.t("empty"))
    runs_path = root / name
    runs_path.write_text(runs_text, encoding="utf-8")
    outcome = (request.get("outcome") or "").strip()
    if not outcome:
        msg = "Elige una columna de resultado del encabezado." if request.get("lang") == "es" else "Choose an outcome column from the table header."
        raise kt_model.KTError(msg)
    time_col = (request.get("time_col") or "").strip() or None
    dims_raw = request.get("dims")
    if isinstance(dims_raw, list):
        dims = ",".join(str(x) for x in dims_raw) if dims_raw else None
    else:
        dims = (str(dims_raw).strip() or None) if dims_raw is not None else None
    when = (request.get("when") or "").strip() or None
    tab = kt_model.load(str(runs_path), outcome=outcome, time_col=time_col, dims=dims, when=when)
    changes_text = request.get("changes")
    changes = ()
    if isinstance(changes_text, str) and changes_text.strip():
        changes_path = root / "changes.json"
        changes_path.write_text(changes_text, encoding="utf-8")
        changes = kt_model.load_changes(str(changes_path))
    return kt.to_dict(kt.analyze(tab, changes=changes))


def dispatch(raw):
    request = json.loads(raw)
    lang = request.get("lang", "en")
    for module in (ach_i18n, triz_i18n, redteam_i18n, kt_i18n):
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
    elif method == "kt":
        result = _run_kt(request)
    elif method == "kt_to_ach":
        rep = request.get("report") if isinstance(request.get("report"), dict) else _run_kt(request)
        result = kt_bridge.to_ach(rep)
    else:
        raise ValueError("Unknown method")
    return json.dumps(result, ensure_ascii=False)

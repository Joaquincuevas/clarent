"""Run the real Clarent CLI on the SYNTHETIC story inputs and save its output for the video.

    pip install clarent-methods        # or pip install -e . from the repo root
    python make_data.py && python run_story.py

Writes ../src/story/outputs.json: each command exactly as the video types it, and its stdout, unedited.
The scenes only pick lines out of this file; no output in the video is typed by hand.
"""
import json, os, shlex, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMANDS = {
    "achScore": "clarent ach score outage.json",
    "kt": "clarent kt analyze health-checks.csv --outcome failed --time at --changes changes.json",
    "achNext": "clarent ach next outage.json",
}
env = dict(os.environ, CLARENT_LANG="es")
out = {"env": "export CLARENT_LANG=es", "version": subprocess.run(["clarent", "--version"], capture_output=True, text=True).stdout.strip()}
for key, cmd in COMMANDS.items():
    r = subprocess.run(shlex.split(cmd), cwd=HERE, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"{cmd} exited {r.returncode}:\n{r.stderr}")
    out[key] = {"cmd": cmd, "stdout": r.stdout}
dest = HERE.parent / "src" / "story" / "outputs.json"
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("wrote", dest, "with clarent", out["version"])

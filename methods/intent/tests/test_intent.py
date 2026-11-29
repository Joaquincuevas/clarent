"""intent tests. Stdlib only: `python -m unittest discover -s methods/intent/tests` (from any directory)."""
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from clarent_intent import IntentError, engine, i18n, main, parse
from clarent_intent.model import glob_re, matches

EX = Path(__file__).resolve().parent.parent / "examples"

GOOD = """+++
purpose = "Stop timeouts from losing webhook events"
end_state = "`python -m pytest tests/http` passes and no module under src/ imports requests"
verification = ["PY -V"]
stop_conditions = ["a public function signature would change"]
[constraints]
allowed_paths = ["src/http/**", "tests/http/**"]
forbidden_paths = ["infra/**"]
must_not = ["add a dependency"]
+++
Context goes here.
""".replace("PY", '\\"' + sys.executable.replace("\\", "\\\\") + '\\"')   # TOML-escaped, quoted for cmd.exe and sh


def setUpModule():
    i18n.set_lang("en")


def run(*argv, stdin=""):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err), mock.patch("sys.stdin", io.StringIO(stdin)):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


def git(root, *args):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def repo(tmp: Path, contract: str = GOOD) -> Path:
    git(tmp, "init", "-q")
    git(tmp, "config", "user.email", "t@example.com")
    git(tmp, "config", "user.name", "t")
    for f in ("src/http/client.py", "infra/main.tf", "README.md"):
        (tmp / f).parent.mkdir(parents=True, exist_ok=True)
        (tmp / f).write_text("x\n")
    git(tmp, "add", ".")
    git(tmp, "commit", "-qm", "init")
    (tmp / ".clarent").mkdir()
    (tmp / ".clarent" / "intent.md").write_text(contract, encoding="utf-8")
    return tmp


class Parse(unittest.TestCase):
    def test_good_contract(self):
        it = parse(GOOD)
        self.assertEqual(it.forbidden_paths, ("infra/**",))
        self.assertEqual(it.body.strip(), "Context goes here.")

    def test_needs_front_matter_and_valid_toml(self):
        for bad in ("no front matter", "+++\npurpose = \n+++\n", "+++\nwhat = 1\n+++\n", "+++\nverification = 3\n+++\n"):
            with self.assertRaises(IntentError):
                parse(bad)


class Lint(unittest.TestCase):
    def codes(self, text):
        return {f.code: f.level for f in engine.lint(parse(text))}

    def test_good_contract_has_no_findings(self):
        self.assertEqual(self.codes(GOOD), {})

    def test_the_four_required_fields(self):
        c = self.codes("+++\npurpose = \"p\"\n+++\n")
        for k in ("end_state", "verification", "stop_conditions"):
            self.assertEqual(c[f"missing-{k}"], "error")
        self.assertNotIn("missing-purpose", c)

    def test_unobservable_end_state_warns(self):
        c = self.codes(GOOD.replace("`python -m pytest tests/http` passes and no module under src/ imports requests",
                                    "the code is cleaner and better"))
        self.assertEqual(c["end-state-not-observable"], "warning")

    def test_micromanagement_warns(self):
        steps = 'key_tasks = ["1. open the file", "2. edit line 3", "3. run tests", "4. commit"]\n'
        self.assertEqual(self.codes(GOOD.replace("[constraints]", steps + "[constraints]"))["micromanagement"], "warning")
        three = 'key_tasks = ["1. a", "2. b", "3. c"]\n'
        self.assertNotIn("micromanagement", self.codes(GOOD.replace("[constraints]", three + "[constraints]")))

    def test_clash_is_an_error_and_cli_exit(self):
        bad = GOOD.replace('forbidden_paths = ["infra/**"]', 'forbidden_paths = ["src/http/**"]')
        self.assertEqual(self.codes(bad)["path-clash"], "error")
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "i.md"
            p.write_text(bad, encoding="utf-8")
            self.assertEqual(run("lint", str(p))[0], 1)
            p.write_text(GOOD, encoding="utf-8")
            self.assertEqual(run("lint", str(p))[0], 0)


class Globs(unittest.TestCase):
    def test_glob_semantics(self):
        self.assertTrue(glob_re("infra/**").match("infra/terraform/main.tf"))
        self.assertTrue(glob_re("infra").match("infra/x"))
        self.assertTrue(glob_re("src/*.py").match("src/a.py"))
        self.assertFalse(glob_re("src/*.py").match("src/sub/a.py"))
        self.assertTrue(glob_re("**/*.md").match("README.md"))
        self.assertTrue(glob_re("./.github/").match(".github/workflows/ci.yml"))
        self.assertIsNone(matches("srcx/a.py", ["src/**"]))


class Verify(unittest.TestCase):
    def test_forbidden_outside_and_untracked_are_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = repo(Path(tmp))
            (root / "infra" / "main.tf").write_text("changed\n")        # forbidden
            (root / "README.md").write_text("changed\n")                # outside allowed_paths
            (root / "src" / "http" / "client.py").write_text("ok\n")    # allowed
            (root / "src" / "http" / "new.py").write_text("new\n")      # untracked, allowed
            it, v = parse(GOOD), None
            v = engine.verify(it, root, run=False, ignore=(".clarent/**",))
            states = {f.path: f.state for f in v.files}
            self.assertEqual(states, {"infra/main.tf": "forbidden", "README.md": "outside",
                                      "src/http/client.py": "ok", "src/http/new.py": "ok"})
            self.assertFalse(v.ok)
            code, out, _ = run("verify", str(root / ".clarent" / "intent.md"))
            self.assertEqual(code, 2)
            self.assertIn("`infra/main.tf` is forbidden (matches `infra/**`)", out)
            self.assertIn("must not: add a dependency", out)

    def test_clean_change_passes_and_failed_command_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = repo(Path(tmp))
            (root / "src" / "http" / "client.py").write_text("ok\n")
            self.assertEqual(run("verify", str(root / ".clarent" / "intent.md"))[0], 0)
            (root / ".clarent" / "intent.md").write_text(GOOD.replace(" -V", " -m json.tool no-such-file.json"))
            code, out, _ = run("verify", str(root / ".clarent" / "intent.md"))
            self.assertEqual(code, 2)
            self.assertIn("FAILED (exit", out)


class Preexisting(unittest.TestCase):
    def test_untracked_files_older_than_the_contract_are_not_drift(self):
        import os
        with tempfile.TemporaryDirectory() as tmp:
            root = repo(Path(tmp))
            old = root / "notes.log"
            old.write_text("mine\n")
            c = root / ".clarent" / "intent.md"
            os.utime(old, (c.stat().st_mtime - 60,) * 2)
            self.assertEqual(run("verify", str(c))[0], 0)
            (root / "later.log").write_text("agent\n")
            self.assertEqual(run("verify", str(c))[0], 2)


class Hook(unittest.TestCase):
    def test_blocks_then_gives_up_after_three_attempts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = repo(Path(tmp))
            (root / "infra" / "main.tf").write_text("changed\n")
            payload = json.dumps({"cwd": str(root), "hook_event_name": "SubagentStop"})
            codes = [run("hook", stdin=payload)[0] for _ in range(4)]
            self.assertEqual(codes, [2, 2, 2, 0])
            self.assertIn("Intent drift", run("hook", stdin=payload)[2])

    def test_no_contract_means_no_opinion(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run("hook", stdin=json.dumps({"cwd": tmp}))[0], 0)


class Cli(unittest.TestCase):
    def test_init_writes_a_contract_that_lints(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "c" / "intent.md"
            self.assertEqual(run("init", str(p), "--purpose", "make X faster")[0], 0)
            self.assertEqual(run("init", str(p))[0], 2)
            code, out, _ = run("lint", str(p))
            self.assertEqual(code, 0, out)

    def test_examples_lint(self):
        for f in sorted(EX.glob("*.md")):
            code, out, err = run("lint", str(f))
            self.assertEqual(code, 0, f.name + out + err)

    def test_spanish(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "i.md"
            p.write_text("+++\npurpose = \"p\"\n+++\n", encoding="utf-8")
            out = run("--lang", "es", "lint", str(p))[1]
            i18n.set_lang("en")
            self.assertIn("es obligatorio", out)


if __name__ == "__main__":
    unittest.main()

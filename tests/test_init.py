"""clarent init: detection, merging without overwriting, idempotence."""
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from clarent import init  # noqa: E402


def run(*argv):
    out = io.StringIO()
    with redirect_stdout(out):
        code = init.main(list(argv))
    return code, out.getvalue()


class Init(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=self.root, check=True)
        subprocess.run(["git", "remote", "add", "origin", "git@github.com:acme/widgets.git"], cwd=self.root, check=True)
        (self.root / ".github" / "workflows").mkdir(parents=True)
        (self.root / ".github" / "workflows" / "tests.yml").write_text("on: push\n")
        (self.root / ".claude").mkdir()
        (self.root / ".claude" / "settings.json").write_text(json.dumps(
            {"permissions": {"allow": ["Bash(ls)"]},
             "hooks": {"PostToolUse": [{"matcher": "Edit", "hooks": [{"type": "command", "command": "fmt"}]}]}}))

    def tearDown(self):
        self.tmp.cleanup()

    def test_detects_the_project(self):
        p = init.detect(self.root)
        self.assertEqual((p.github, p.workflows, p.claude_dir), ("acme/widgets", ["tests.yml"], True))
        self.assertEqual(init.ci_workflow(p), "tests.yml")

    def test_dry_run_changes_nothing(self):
        before = (self.root / ".claude" / "settings.json").read_text()
        code, out = run("--dry-run", "--dir", str(self.root))
        self.assertIn("hooks: would add", out)
        self.assertEqual((self.root / ".claude" / "settings.json").read_text(), before)
        self.assertFalse((self.root / ".mcp.json").exists())
        self.assertIn("nothing changed", out)

    def test_yes_merges_keeps_existing_and_is_idempotent(self):
        run("--yes", "--dir", str(self.root))
        s = json.loads((self.root / ".claude" / "settings.json").read_text())
        self.assertEqual(s["permissions"], {"allow": ["Bash(ls)"]})
        cmds = [h["command"] for g in s["hooks"]["PostToolUse"] for h in g["hooks"]]
        self.assertEqual(cmds, ["fmt", "clarent hook ach-on-repeat-failure"])
        self.assertIn("clarent intent hook", json.dumps(s["hooks"]["SubagentStop"]))
        self.assertEqual(json.loads((self.root / ".mcp.json").read_text())["mcpServers"]["clarent"]["args"], ["mcp"])
        wf = (self.root / ".github" / "workflows" / "clarent.yml").read_text()
        self.assertIn("spc-workflow: tests.yml", wf)
        snapshot = s
        code, out = run("--yes", "--dir", str(self.root))
        self.assertEqual(json.loads((self.root / ".claude" / "settings.json").read_text()), snapshot)
        self.assertIn("nothing changed", out)

    def test_only_and_no_github(self):
        subprocess.run(["git", "remote", "remove", "origin"], cwd=self.root, check=True)
        code, out = run("--yes", "--only", "action", "--dir", str(self.root))
        self.assertIn("skipped (no GitHub remote", out)
        self.assertFalse((self.root / ".mcp.json").exists())

    def test_broken_settings_are_not_touched(self):
        (self.root / ".claude" / "settings.json").write_text("{not json")
        with self.assertRaises(SystemExit):
            run("--yes", "--only", "hooks", "--dir", str(self.root))
        self.assertEqual((self.root / ".claude" / "settings.json").read_text(), "{not json")


if __name__ == "__main__":
    unittest.main()

"""Optional Claude Code hooks (src/clarent/hooks.py)."""
import io
import json
import sys
import unittest
import uuid
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from clarent import hooks  # noqa: E402


def call(name, payload):
    out = io.StringIO()
    with redirect_stdout(out), mock.patch("sys.stdin", io.StringIO(json.dumps(payload))):
        code = hooks.main([name])
    text = out.getvalue().strip()
    return code, (json.loads(text)["hookSpecificOutput"]["additionalContext"] if text else None)


def bash(event, cmd, session):
    return {"hook_event_name": event, "tool_name": "Bash", "tool_input": {"command": cmd}, "session_id": session,
            "tool_response": {"stdout": "", "stderr": ""}}


class AchHook(unittest.TestCase):
    def test_second_consecutive_failure_suggests_ach_once(self):
        s = uuid.uuid4().hex
        cmd = "python -m pytest tests/test_x.py"
        self.assertEqual(call("ach-on-repeat-failure", bash("PostToolUseFailure", cmd, s)), (0, None))
        code, msg = call("ach-on-repeat-failure", bash("PostToolUseFailure", cmd, s))
        self.assertIn("failed 2 times in a row", msg)
        self.assertIn("/clarent-methods:ach", msg)
        self.assertIsNone(call("ach-on-repeat-failure", bash("PostToolUseFailure", cmd, s))[1])   # no spam

    def test_a_success_resets_and_other_commands_are_ignored(self):
        s = uuid.uuid4().hex
        cmd = "npm test"
        call("ach-on-repeat-failure", bash("PostToolUseFailure", cmd, s))
        call("ach-on-repeat-failure", bash("PostToolUse", cmd, s))
        self.assertIsNone(call("ach-on-repeat-failure", bash("PostToolUseFailure", cmd, s))[1])
        for c in ("ls -la", "git status"):
            call("ach-on-repeat-failure", bash("PostToolUseFailure", c, s))
            self.assertIsNone(call("ach-on-repeat-failure", bash("PostToolUseFailure", c, s))[1])

    def test_recognises_common_runners(self):
        for c in ("pytest -q", "go test ./...", "cargo test", "yarn test", "npx vitest run", "./gradlew test",
                  "cd app && python3 -m unittest discover"):
            self.assertTrue(hooks.TEST_CMD.search(c), c)
        self.assertFalse(hooks.TEST_CMD.search("cat pytest.ini"))


class AarHook(unittest.TestCase):
    def test_incident_language_in_english_and_spanish(self):
        for p in ("The outage is resolved, let's write it up", "INC-2210 is closed now", "Let's do a postmortem",
                  "el incidente quedó resuelto"):
            self.assertIn("/clarent-methods:aar", call("aar-on-incident-close", {"hook_event_name": "UserPromptSubmit", "prompt": p})[1])
        for p in ("fix the login bug", "/clarent-methods:aar INC-1"):
            self.assertIsNone(call("aar-on-incident-close", {"hook_event_name": "UserPromptSubmit", "prompt": p})[1])

    def test_unknown_hook_and_bad_input(self):
        self.assertEqual(hooks.main(["nope"]), 2)
        with mock.patch("sys.stdin", io.StringIO("not json")):
            self.assertEqual(hooks.main(["aar-on-incident-close"]), 0)


if __name__ == "__main__":
    unittest.main()

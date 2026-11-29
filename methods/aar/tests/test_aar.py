"""aar tests. Stdlib only: `python -m unittest discover -s methods/aar/tests` (from any directory)."""
import copy
import datetime as dt
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from clarent_aar import AARError, engine, i18n, main, parse

EX = Path(__file__).resolve().parent.parent / "examples"
ENV = {"GIT_AUTHOR_NAME": "Dana Reyes", "GIT_AUTHOR_EMAIL": "d@e", "GIT_COMMITTER_NAME": "Dana Reyes",
       "GIT_COMMITTER_EMAIL": "d@e", "PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin"}
INCIDENT = {"schema": "clarent.incident/1", "id": "INC-1", "started_at": "2026-03-01T10:00:00Z",
            "detected_at": "2026-03-01T10:38:00Z", "mitigated_at": "2026-03-01T11:08:00Z",
            "resolved_at": "2026-03-01T14:00:00Z",
            "timeline": [{"at": "2026-03-01T10:40:00Z", "text": "rolled back", "ref": "chat", "by": "Sam Ortiz"}]}


def setUpModule():
    i18n.set_lang("en")


def base():
    return {"schema": "clarent.aar/1", "event": {"id": "E", "title": "release 2.4", "kind": "release"},
            "expectations": [
                {"id": "X1", "text": "p95 under 300 ms", "source": "ADR-7", "metric": {"name": "p95", "op": "<", "value": 300}},
                {"id": "X2", "text": "error rate at most 1%", "source": "ADR-7", "metric": {"name": "err", "op": "<=", "value": 1.0}}],
            "observations": [
                {"id": "O1", "text": "p95 410 ms", "metric": "p95", "value": 410, "source": {"kind": "manual", "ref": "grafana"}},
                {"id": "O2", "text": "error rate 0.5%", "metric": "err", "value": 0.5, "source": {"kind": "manual", "ref": "grafana"}}],
            "differences": [{"id": "D1", "expectation": "X1", "observations": ["O1"], "text": "p95 over budget",
                             "cause": {"category": "plan", "text": "no cache on search", "evidence": ["grafana"]}}],
            "actions": [{"id": "A1", "kind": "improve", "differences": ["D1"], "text": "add cache", "owner": "search team",
                         "due": "2026-04-01", "verification": "p95 < 300 in the load test"},
                        {"id": "A2", "kind": "sustain", "differences": [], "text": "flag rollback", "owner": "sre",
                         "due": "2026-04-01", "verification": "rollback drill"}],
            "people": [], "timeline": []}


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


def codes(data, **kw):
    return {i.code: i.level for i in engine.review(parse(data), **kw).issues}


class Verdicts(unittest.TestCase):
    def test_met_missed_exceeded(self):
        r = engine.review(parse(base()))
        self.assertEqual(r.verdicts["X1"][0], "missed")
        self.assertEqual(r.verdicts["X2"][0], "exceeded")   # 0.5 beats 1.0 by more than 10%
        self.assertEqual(engine.verdict({"op": "<=", "value": 1.0}, 0.95)[0], "met")

    def test_expectation_without_metric_is_unassessed(self):
        d = base()
        d["expectations"].append({"id": "X3", "text": "users happy", "source": "?"})
        self.assertEqual(engine.review(parse(d)).verdicts["X3"][0], "unassessed")
        self.assertEqual(codes(d)["unassessed"], "warning")


class Completeness(unittest.TestCase):
    def test_complete_file_has_no_errors(self):
        self.assertEqual([k for k, v in codes(base()).items() if v == "error"], [])

    def test_missed_without_cause_is_an_error_and_exit_1(self):
        d = base()
        del d["differences"][0]["cause"]
        self.assertEqual(codes(d)["no-cause"], "error")
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "a.json"
            p.write_text(json.dumps(d))
            self.assertEqual(run("validate", str(p))[0], 1)
            d["differences"][0]["cause"] = {"category": "unknown", "text": "not known yet"}
            p.write_text(json.dumps(d))
            self.assertEqual(run("validate", str(p))[0], 0)

    def test_missed_without_any_difference(self):
        d = base()
        d["differences"], d["actions"][0]["differences"] = [], []
        self.assertEqual(codes(d)["missed-without-difference"], "error")

    def test_action_without_verification_and_no_sustain(self):
        d = base()
        del d["actions"][0]["verification"]
        d["actions"] = d["actions"][:1]
        c = codes(d)
        self.assertEqual(c["incomplete-action"], "error")
        self.assertEqual(c["no-sustain"], "warning")

    def test_bad_shape_is_refused(self):
        for bad in ({}, {**base(), "event": {"id": "E", "title": "t", "kind": "party"}}):
            with self.assertRaises(AARError):
                parse(copy.deepcopy(bad))
        d = base()
        d["actions"][0]["differences"] = ["D9"]
        with self.assertRaises(AARError):
            parse(d)


class WithRepo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        g = lambda *a, **kw: subprocess.run(["git", *a], cwd=self.root, check=True, capture_output=True,  # noqa: E731
                                            env={**ENV, **kw}, text=True).stdout
        g("init", "-q", "-b", "main")
        (self.root / "src").mkdir()
        (self.root / "src" / "search.py").write_text("a\nb\nc\n")
        g("add", ".")
        g("commit", "-qm", "init", GIT_AUTHOR_DATE="2026-03-01T09:00:00Z", GIT_COMMITTER_DATE="2026-03-01T09:00:00Z")
        g("tag", "v1")
        (self.root / "src" / "search.py").write_text("a\nb\nc\nd\n")
        g("commit", "-qam", "Add search timeout", GIT_AUTHOR_DATE="2026-03-01T09:30:00Z",
          GIT_COMMITTER_DATE="2026-03-01T09:30:00Z")
        self.sha = g("rev-parse", "HEAD").strip()

    def tearDown(self):
        self.tmp.cleanup()

    def test_collect_orders_the_timeline_and_computes_intervals(self):
        a = self.root / "aar.json"
        a.write_text(json.dumps(base()))
        inc = self.root / "inc.json"
        inc.write_text(json.dumps(INCIDENT))
        ci = self.root / "ci.json"
        ci.write_text(json.dumps([{"databaseId": 9, "number": 9, "startedAt": "2026-03-01T09:35:00Z",
                                   "conclusion": "failure", "status": "completed"}]))
        code, out, err = run("collect", str(a), "--repo", str(self.root), "--since", "v1", "--ci", str(ci),
                             "--incident", str(inc))
        self.assertEqual(code, 0, err)
        data = json.loads(a.read_text())
        ats = [e["at"] for e in data["timeline"]]
        self.assertEqual(ats, sorted(ats, key=lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00"))))
        self.assertEqual(data["timeline"][0]["text"], "commit: Add search timeout")
        r = engine.review(parse(data))
        self.assertEqual(r.intervals, {"to_detect": 0.63, "to_mitigate": 0.5, "to_resolve": 4.0})
        self.assertEqual(sorted(data["people"]), ["Dana Reyes", "Sam Ortiz"])

    def test_unknown_sha_and_file_line_are_rejected(self):
        d = base()
        d["differences"][0]["cause"]["evidence"] = [self.sha[:12], "src/search.py:3"]
        self.assertNotIn("unknown-sha", codes(d, repo=self.root))
        d["differences"][0]["cause"]["evidence"] = ["deadbeef1234", "src/search.py:99"]
        c = codes(d, repo=self.root)
        self.assertEqual((c["unknown-sha"], c["unknown-file-line"]), ("error", "error"))

    def test_cause_that_names_a_person_warns(self):
        d = base()
        d["people"] = ["Dana Reyes"]
        d["differences"][0]["cause"]["text"] = "dana reyes forgot the cache"
        self.assertEqual(codes(d)["names-a-person"], "warning")


class Followup(unittest.TestCase):
    def test_overdue_and_unverified(self):
        d = base()
        d["actions"][1]["done"] = True
        due = dict(engine.followup(parse(d), dt.date(2026, 5, 1)))
        self.assertIn("overdue", due["A1"])
        self.assertIn("without a verification result", due["A2"])
        self.assertEqual(engine.followup(parse(base()), dt.date(2026, 3, 2)), [])


class Cli(unittest.TestCase):
    def test_examples_validate_and_report(self):
        for f in sorted(EX.glob("*.json")):
            code, out, err = run("validate", str(f))
            self.assertEqual(code, 0, f.name + out + err)
            self.assertIn("## 4.", run("report", str(f))[1] if ".es." not in f.name else run("--lang", "es", "report", str(f))[1])
            i18n.set_lang("en")

    def test_init_and_spanish(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "a.json"
            self.assertEqual(run("init", str(p), "--title", "x")[0], 0)
            self.assertEqual(run("init", str(p))[0], 2)
            out = run("--lang", "es", "validate", str(p))[1]
            i18n.set_lang("en")
            self.assertIn("sin evaluar", out)


if __name__ == "__main__":
    unittest.main()

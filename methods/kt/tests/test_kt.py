"""KT tests. Stdlib only: `python -m unittest discover -s methods/kt/tests` (from any directory)."""
import io
import json
import random
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))                               # clarent_kt
sys.path.insert(0, str(HERE.parent.parent / "ach"))                # clarent_ach, for the bridge tests

from clarent_kt import KTError, analyze, fisher_two_sided, holm, i18n, main, to_ach  # noqa: E402
from clarent_kt.engine import to_dict  # noqa: E402
from clarent_kt.model import from_rows, load, load_changes  # noqa: E402
from clarent_kt.render import markdown  # noqa: E402

EX = HERE.parent / "examples"
CSV = EX / "flaky-shard.csv"


def setUpModule():
    i18n.set_lang("en")


def run_cli(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


def known_cause(seed=7, n=400):
    """Failures only where shard=3 and the new image meet; every other column is noise."""
    rnd = random.Random(seed)
    rows = []
    for i in range(n):
        shard, image = rnd.choice("1234"), rnd.choice(["old", "new"])
        bad = shard == "3" and image == "new"
        rows.append({"shard": shard, "runner_image": image, "os": rnd.choice(["linux", "mac", "win"]),
                     "python": rnd.choice(["3.11", "3.12", "3.13"]), "hour": str(rnd.randrange(24)),
                     "failed": int(rnd.random() < (0.9 if bad else 0.01))})
    return rows


def noise(seed, n=300, rate=0.1):
    rnd = random.Random(seed)
    return [{"shard": rnd.choice("1234"), "os": rnd.choice(["linux", "mac", "win"]),
             "python": rnd.choice(["3.11", "3.12", "3.13"]), "branch": rnd.choice(["main", "dev"]),
             "failed": int(rnd.random() < rate)} for _ in range(n)]


class Fisher(unittest.TestCase):
    def test_lady_tasting_tea(self):
        self.assertAlmostEqual(fisher_two_sided(3, 1, 1, 3), 0.4857142857, places=9)

    def test_r_reference_value(self):
        # R: fisher.test(matrix(c(1, 11, 9, 3), 2))$p.value = 0.002759456
        self.assertAlmostEqual(fisher_two_sided(1, 9, 11, 3), 0.002759456, places=8)

    def test_symmetric_and_bounded(self):
        self.assertAlmostEqual(fisher_two_sided(14, 1, 0, 200), fisher_two_sided(0, 200, 14, 1))
        self.assertEqual(fisher_two_sided(2, 2, 2, 2), 1.0)
        self.assertEqual(fisher_two_sided(0, 0, 0, 0), 1.0)
        with self.assertRaises(ValueError):
            fisher_two_sided(-1, 0, 0, 0)


class TinyPValues(unittest.TestCase):
    def test_json_keeps_very_small_p_values_with_three_significant_digits(self):
        rows = [{"shard": "3", "failed": 1}] * 60 + [{"shard": str(k), "failed": 0} for k in (1, 2, 4)] * 200
        d = to_dict(analyze(from_rows(rows, outcome="failed")))
        p = d["distinctions"][0]["p_holm"]
        self.assertGreater(p, 0)            # with round(x, 6) this was 0.0
        self.assertLess(p, 1e-50)
        self.assertEqual(float(f"{p:.3g}"), p)


class Holm(unittest.TestCase):
    def test_reference_values(self):
        # R: p.adjust(c(0.01, 0.04, 0.03, 0.005), "holm") = 0.03 0.06 0.06 0.02
        got = holm([0.01, 0.04, 0.03, 0.005])
        for g, w in zip(got, [0.03, 0.06, 0.06, 0.02]):
            self.assertAlmostEqual(g, w)

    def test_monotone_and_capped(self):
        self.assertEqual(holm([0.5, 0.9]), [1.0, 1.0])
        self.assertEqual(holm([]), [])


class Engine(unittest.TestCase):
    def test_known_cause_is_found_and_only_on_the_is_side(self):
        r = analyze(from_rows(known_cause(), outcome="failed"))
        got = {(c.dim, c.value) for c in r.distinctions}
        self.assertIn(("shard", "3"), got)
        self.assertIn(("runner_image", "new"), got)
        self.assertFalse({d for d, _ in got} & {"os", "python", "hour"})
        self.assertTrue(all(c.rate_is > c.rate_not for c in r.distinctions))
        self.assertIn(("runner_image", "old"), {(c.dim, c.value) for c in r.spared})
        self.assertEqual({d for d, _ in r.joint.clauses}, {"shard", "runner_image"})

    def test_two_valued_dimension_counted_once_in_holm(self):
        rows = []
        for i in range(100):
            if i < 50:
                os_v, failed = ("mac", 1) if i < 40 else ("mac", 0)
            else:
                os_v, failed = ("linux", 1) if i < 55 else ("linux", 0)
            rows.append({"os": os_v, "branch": "main" if i % 2 == 0 else "dev", "failed": failed})
        r = analyze(from_rows(rows, outcome="failed"))
        by_os = {c.value: c for c in r.comparisons if c.dim == "os"}
        self.assertEqual(by_os["mac"].p_adj, by_os["linux"].p_adj)
        self.assertEqual(by_os["mac"].verdict, "distinction")
        self.assertEqual(by_os["linux"].verdict, "spared")
        # the Holm family holds one comparison per two-valued dimension, not
        # two: the branch twins share one adjusted p as well, and the twins'
        # adjusted p comes from the deduped two-value family
        by_branch = {c.value: c for c in r.comparisons if c.dim == "branch"}
        self.assertEqual(by_branch["main"].p_adj, by_branch["dev"].p_adj)
        self.assertEqual(by_os["mac"].p_adj, holm([by_os["mac"].p, by_branch["main"].p])[0])

    def test_two_tested_values_with_a_refused_third_are_not_twins(self):
        # win has 3 rows (< min_n), so it is refused but stays in "the rest": mac-vs-rest and linux-vs-rest are
        # different tables, and linux must keep its own Holm p instead of inheriting mac's
        rows = ([{"os": "mac", "failed": int(i < 40)} for i in range(50)]
                + [{"os": "linux", "failed": int(i < 5)} for i in range(50)]
                + [{"os": "win", "failed": 1} for _ in range(3)])
        by_os = {c.value: c for c in analyze(from_rows(rows, outcome="failed")).comparisons}
        self.assertEqual(by_os["win"].verdict, "refused")
        self.assertNotEqual(by_os["linux"].p_adj, by_os["mac"].p_adj)
        self.assertEqual(holm([by_os["mac"].p, by_os["linux"].p]), [by_os["mac"].p_adj, by_os["linux"].p_adj])
        self.assertAlmostEqual(by_os["linux"].p_adj / 1.7497390779721924e-13, 1, places=6)

    def test_pure_noise_rarely_flags_anything(self):
        flagged = sum(bool(analyze(from_rows(noise(s), outcome="failed")).distinctions) for s in range(40))
        self.assertLessEqual(flagged, 4)   # Holm holds the family-wise rate near alpha = 5%

    def test_min_n_refuses_small_values(self):
        rows = [{"os": "linux", "failed": 0}] * 30 + [{"os": "bsd", "failed": 1}] * 3
        r = analyze(from_rows(rows, outcome="failed"))
        self.assertEqual(r.distinctions, ())
        self.assertEqual({c.verdict for c in r.comparisons}, {"refused"})
        self.assertTrue(any("not tested" in w for w in r.warnings))
        r2 = analyze(from_rows(rows, outcome="failed"), min_n=3)
        self.assertEqual([(c.dim, c.value) for c in r2.distinctions], [("os", "bsd")])

    def test_example_reproduces_the_spec_line(self):
        r = analyze(load(str(CSV), outcome="failed", time_col="started"),
                    changes=load_changes(str(EX / "changes.json")))
        j = r.joint
        self.assertEqual((j.f_is, j.n_is, j.f_not, j.n_not), (14, 15, 0, 200))
        self.assertEqual([c.id for c in r.window_changes], ["image-2026-11-02"])
        self.assertEqual([(c.dim, c.value) for c in r.new_values], [("runner_image", "2026-11-02")])
        self.assertEqual(r.plain_dims("where"), ("os", "python"))
        md = markdown(r)
        for s in ("WHAT", "WHERE", "WHEN", "MAGNITUDE", "IS NOT", "Fails 14/15", "0/200 elsewhere",
                  "not a cause", "whole specification"):
            self.assertIn(s, md)

    def test_confounded_dimensions_are_flagged(self):
        rows = [{"image": "new" if i >= 40 else "old", "kernel": "6.8" if i >= 40 else "6.5",
                 "failed": int(i >= 40 and i % 5 != 0)} for i in range(60)]
        r = analyze(from_rows(rows, outcome="failed"))
        self.assertEqual({c.dim for c in r.distinctions}, {"image", "kernel"})
        self.assertEqual(len(r.overlaps), 1)
        self.assertTrue(any("cannot tell" in w for w in r.warnings))

    def test_change_window_and_no_time(self):
        rows = [{"started": f"2026-01-0{d}T10:00:00Z", "os": o, "failed": int(d >= 5 and o == "win")}
                for d in range(1, 10) for o in ("win", "linux") for _ in range(3)]
        ch = load_changes_from([{"id": "a", "at": "2026-01-03T12:00:00Z"}, {"id": "b", "at": "2026-01-04T12:00:00Z"},
                                {"id": "c", "at": "2026-01-06T00:00:00Z"}])
        r = analyze(from_rows(rows, outcome="failed", time_col="started"), changes=ch)
        self.assertEqual(r.first_failure, "2026-01-05T10:00:00Z")
        self.assertEqual(r.last_pass_before, "2026-01-04T10:00:00Z")
        self.assertEqual([c.id for c in r.window_changes], ["b"])
        r2 = analyze(from_rows(rows, outcome="failed"), changes=ch)
        self.assertEqual(r2.window_changes, ())
        self.assertTrue(any("no --time" in w for w in r2.warnings))

    def test_ids_and_constants_are_skipped(self):
        rows = [{"id": str(i), "repo": "x", "os": "a" if i % 2 else "b", "failed": i % 3 == 0} for i in range(20)]
        tab = from_rows(rows, outcome="failed")
        self.assertEqual(tab.dims, ("os",))
        self.assertEqual(dict(tab.skipped), {"id": "unique", "repo": "constant"})

    def test_bad_input(self):
        with self.assertRaises(KTError):
            from_rows([], outcome="failed")
        with self.assertRaises(KTError):
            from_rows([{"os": "a", "failed": "maybe"}], outcome="failed")
        with self.assertRaises(KTError):
            from_rows([{"os": "a", "failed": 1}], outcome="result")
        with self.assertRaises(ValueError):
            analyze(from_rows(noise(1), outcome="failed"), alpha=2)

    def test_deterministic(self):
        a = to_dict(analyze(from_rows(known_cause(), outcome="failed")))
        b = to_dict(analyze(from_rows(known_cause(), outcome="failed")))
        self.assertEqual(a, b)


def load_changes_from(items):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "c.json"
        p.write_text(json.dumps(items), encoding="utf-8")
        return load_changes(str(p))


class Bridge(unittest.TestCase):
    def setUp(self):
        self.rep = to_dict(analyze(load(str(CSV), outcome="failed", time_col="started"),
                                   changes=load_changes(str(EX / "changes.json"))))

    def test_new_ach_analysis_parses_and_scores(self):
        from clarent_ach import engine as ach_engine, parse
        ach = to_ach(self.rep)
        an = parse(ach)
        self.assertTrue(any(h.catch_all for h in an.hypotheses))
        self.assertTrue(any("image-2026-11-02" in h.text for h in an.hypotheses))
        self.assertTrue(all(e.status == "observed" and e.ref for e in an.evidence))
        texts = " ".join(e.text for e in an.evidence)
        self.assertIn("shard=3", texts)
        self.assertIn("not specific to os", texts)
        self.assertIn("between the last pass and the first failure", texts)
        self.assertTrue(any("rating" in w for w in an.warnings))   # the analyst still rates every row
        ach_engine.score(an)

    def test_into_existing_analysis_appends_evidence_only(self):
        base = json.loads((HERE.parent.parent / "ach" / "examples" / "flaky-test.json").read_text(encoding="utf-8"))
        out = to_ach(self.rep, base)
        self.assertEqual(len(out["hypotheses"]), len(base["hypotheses"]))
        added = out["evidence"][len(base["evidence"]):]
        self.assertTrue(added and all(e["id"].startswith("KT-E") for e in added))
        again = to_ach(self.rep, out)
        self.assertEqual(len(again["evidence"]), len(out["evidence"]))   # idempotent
        more = to_ach(self.rep, base, add_hypotheses=True)
        self.assertGreater(len(more["hypotheses"]), len(base["hypotheses"]))

    def test_nothing_to_import(self):
        rep = to_dict(analyze(from_rows(noise(3, rate=0.0) + [{"shard": "1", "os": "mac", "python": "3.11",
                                                               "branch": "dev", "failed": 1}], outcome="failed")))
        with self.assertRaises(KTError):
            to_ach(rep)
        with self.assertRaises(KTError):
            to_ach({"hypotheses": []})


class CLI(unittest.TestCase):
    def test_analyze_md_and_json(self):
        code, out, _ = run_cli("analyze", str(CSV), "--outcome", "failed", "--time", "started",
                               "--changes", str(EX / "changes.json"))
        self.assertEqual(code, 0)
        self.assertIn("Fails 14/15", out)
        code, out, _ = run_cli("analyze", str(CSV), "--outcome", "failed", "--format", "json")
        self.assertEqual(json.loads(out)["method"], "kt")

    def test_to_ach_from_report_and_from_table(self):
        with tempfile.TemporaryDirectory() as d:
            rep = Path(d) / "kt.json"
            run_cli("analyze", str(CSV), "--outcome", "failed", "--time", "started", "--format", "json",
                    "--out", str(rep))
            code, out, _ = run_cli("to-ach", str(rep))
            self.assertEqual(code, 0)
            a = json.loads(out)
            code, out, _ = run_cli("to-ach", str(CSV), "--outcome", "failed", "--time", "started")
            self.assertEqual(json.loads(out), a)
            sys.path.insert(0, str(HERE.parent.parent / "ach"))
            from clarent_ach import main as ach_main
            p = Path(d) / "ach.json"
            p.write_text(json.dumps(a), encoding="utf-8")
            with redirect_stdout(io.StringIO()) as o:
                self.assertEqual(ach_main(["score", str(p)]), 0)
            self.assertIn("KT-H1", o.getvalue())

    def test_errors_exit_2(self):
        self.assertEqual(run_cli("analyze", "nope.csv", "--outcome", "failed")[0], 2)
        self.assertEqual(run_cli("analyze", str(CSV), "--outcome", "nope")[0], 2)
        self.assertEqual(run_cli("to-ach", str(CSV))[0], 2)

    def test_spanish_example(self):
        try:
            code, out, _ = run_cli("--lang", "es", "analyze", str(EX / "flaky-shard.es.json"), "--outcome", "fallo",
                                   "--time", "inicio", "--changes", str(EX / "changes.es.json"))
        finally:
            i18n.set_lang("en")
        self.assertEqual(code, 0)
        for s in ("QUÉ", "DÓNDE", "CUÁNDO", "MAGNITUD", "Falla 14/15", "imagen_runner=2026-11-02"):
            self.assertIn(s, out)


if __name__ == "__main__":
    unittest.main()

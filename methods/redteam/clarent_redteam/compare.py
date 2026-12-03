"""Team A / Team B: compare two independent findings files made on the same target.

No LLM here. Each file must already pass `check` (no rejected finding) and both must attack the same target text.
Then the engine pairs what the two runs found:

* **Assumptions** are paired when they anchor on the same line of the target (`where`), or their texts are similar.
* **Attacks** are paired when they are of the same class and their quotes overlap (word Jaccard >= MATCH_JACCARD).
  Pairing is one to one, best match first, so one attack in A never counts for two in B.
* A **disagreement** is a paired assumption whose status differs. `contradicted` in one run and `verified` in the
  other is flagged as a conflict: it is the most useful one, because one team has evidence the other missed.

The pairing threshold is Clarent's own constant (see the card). The engine never judges who is right.
"""
from __future__ import annotations

from dataclasses import dataclass

from .engine import AssumptionRow, AttackRow, Result, _jaccard, analyze
from .i18n import t
from .model import Findings, RedTeamError

MATCH_JACCARD = 0.5
LINE_TIE_BREAK = 1e-6   # only orders equal text similarities; never lifts a pair over MATCH_JACCARD


@dataclass(frozen=True)
class AttackPair:
    a: str
    b: str
    class_id: str
    similarity: float


@dataclass(frozen=True)
class Disagreement:
    a: str                          # assumption id in file A
    b: str                          # assumption id in file B
    where: str                      # file:line of the anchoring quote (file A's)
    status_a: str
    status_b: str
    conflict: bool                  # contradicted in one run, verified in the other


@dataclass
class Comparison:
    both: list[AttackPair]
    only_a: list[str]
    only_b: list[str]
    disagreements: list[Disagreement]
    assumptions_only_a: list[str]
    assumptions_only_b: list[str]

    @property
    def conflicts(self) -> list[Disagreement]:
        return [d for d in self.disagreements if d.conflict]


def _same_target(a: Findings, b: Findings) -> bool:
    key = lambda f: sorted((x.name, x.text) for x in f.files)  # noqa: E731
    return key(a) == key(b)


def _pair(left, right, score):
    """One-to-one pairing, best score first; ties go to the earlier ids. Returns (pairs, left_rest, right_rest)."""
    scored = sorted(((score(x, y), i, j) for i, x in enumerate(left) for j, y in enumerate(right)),
                    key=lambda s: (-s[0], s[1], s[2]))
    used_l, used_r, pairs = set(), set(), []
    for s, i, j in scored:
        if s < MATCH_JACCARD or i in used_l or j in used_r:
            continue
        used_l.add(i)
        used_r.add(j)
        pairs.append((left[i], right[j], s))
    return (pairs, [x for i, x in enumerate(left) if i not in used_l],
            [y for j, y in enumerate(right) if j not in used_r])


def _assumption_score(x: AssumptionRow, y: AssumptionRow) -> float:
    """Text similarity, with the anchoring line only as a tie-breaker.

    A shared line is not a match by itself: two different assumptions can anchor on the same line, and scoring
    that 1.0 pairs them crosswise and reports conflicts that are not there.
    """
    score = _jaccard(x.text, y.text)
    return score + LINE_TIE_BREAK if x.where == y.where else score


def _attack_score(x: AttackRow, y: AttackRow) -> float:
    return _jaccard(x.quote, y.quote) if x.class_id == y.class_id else 0.0


def compare(fa: Findings, fb: Findings, ra: Result | None = None, rb: Result | None = None) -> Comparison:
    """Compare two parsed findings files. Raises RedTeamError if they do not describe the same target or if
    either has rejected findings."""
    if not _same_target(fa, fb):
        raise RedTeamError(t("cmp_diff_target"))
    ra = ra or analyze(fa)
    rb = rb or analyze(fb)
    for label, res in (("A", ra), ("B", rb)):
        if res.rejections:
            raise RedTeamError(t("cmp_not_clean", which=label, n=len(res.rejections)))

    pairs, only_a, only_b = _pair(ra.attacks, rb.attacks, _attack_score)
    both = [AttackPair(x.id, y.id, x.class_id, round(s, 2)) for x, y, s in pairs]

    apairs, a_rest, b_rest = _pair(ra.assumptions, rb.assumptions, _assumption_score)
    dis = []
    for x, y, _ in apairs:
        if x.status != y.status:
            conflict = {x.status, y.status} == {"contradicted", "verified"}
            dis.append(Disagreement(x.id, y.id, x.where, x.status, y.status, conflict))
    dis.sort(key=lambda d: (not d.conflict, d.a))
    return Comparison(both, [x.id for x in only_a], [y.id for y in only_b], dis,
                      [x.id for x in a_rest], [y.id for y in b_rest])


def to_dict(c: Comparison) -> dict:
    """Stable JSON form (schema clarent.redteam.compare/1)."""
    return {
        "schema": "clarent.redteam.compare/1",
        "counts": {"both": len(c.both), "only_a": len(c.only_a), "only_b": len(c.only_b),
                   "disagreements": len(c.disagreements), "conflicts": len(c.conflicts)},
        "both": [vars(p) for p in c.both],
        "only_a": list(c.only_a),
        "only_b": list(c.only_b),
        "disagreements": [vars(d) for d in c.disagreements],
        "assumptions_only_a": list(c.assumptions_only_a),
        "assumptions_only_b": list(c.assumptions_only_b),
    }


def text(c: Comparison) -> str:
    L = [t("cmp_summary", both=len(c.both), a=len(c.only_a), b=len(c.only_b), d=len(c.disagreements))]
    if c.only_a:
        L.append(t("cmp_only_a", ids=", ".join(c.only_a)))
    if c.only_b:
        L.append(t("cmp_only_b", ids=", ".join(c.only_b)))
    for d in c.disagreements:
        key = "cmp_conflict" if d.conflict else "cmp_differs"
        L.append(t(key, a=d.a, b=d.b, sa=d.status_a, sb=d.status_b, where=d.where))
    if c.assumptions_only_a:
        L.append(t("cmp_asm_only_a", ids=", ".join(c.assumptions_only_a)))
    if c.assumptions_only_b:
        L.append(t("cmp_asm_only_b", ids=", ".join(c.assumptions_only_b)))
    return "\n".join(L)

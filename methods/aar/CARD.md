# After Action Review — methodology card

## Origin
The US Army developed the After Action Review in the 1970s to learn from training exercises. TC 25-20 (1993) is
the leader's guide used here: a structured discussion of what was supposed to happen, what happened, why, and
what to sustain and improve, led by a facilitator, with no grading.

## Sources
- **TC 25-20, *A Leader's Guide to After-Action Reviews* (Department of the Army, 30 Sep 1993)** — `read`
  (chapter 1, Figure 1-2 *AAR Format*, Figure 4-1 *Sequence for Conducting AARs*). Chapter 1: "An after-action
  review (AAR) is a professional discussion of an event, focused on performance standards, that enables soldiers to
  discover for themselves what happened, why it happened, and how to sustain strengths and improve on weaknesses."
  And: "An AAR is not a critique."
  <http://www.victoryprinciples.com/wp-content/uploads/2009/07/tc-25-20-ldrs-guide-aars.pdf>
- Morrison & Meliza, *Foundations of the After Action Review Process* (ARI, 1999) — `exists`; not opened.

## Problem it solves
Postmortems drift into narratives: expectations nobody wrote down, causes with no evidence, actions with no owner
that nobody checks again. The AAR's four questions are simple; keeping them honest is the hard part.

## When to use / when NOT to use
Use after a release, migration, incident or sprint that matters enough to change how you work. Do not use it to
assign blame, for an event with nothing measurable or observable to compare, or as a substitute for the
conversation: TC 25-20 depends on a facilitator and on candour, and no file creates either.

## How it maps to software work
Planned → expectations taken from the PR, ADR or ticket, ideally with a metric. Happened → observations from
`git log`, CI runs and an incident file, plus manual ones with a source. Why → differences with a cause category
and evidence. Sustain/improve → actions with owner, due date and verification, and a `followup` that lists what is
overdue. Clarent's additions: everything computed (verdicts, intervals, completeness, reference checks, the
blameless warning).

## Inputs and outputs
`aar.json` (`clarent.aar/1`), optionally `clarent.incident/1` and saved `gh run list` JSON. `report` prints the
four sections with the timeline and intervals; `validate` exits 1 when something is incomplete.

```
| X1 | Socket error listeners are removed after each keep-alive request (listeners_after_5000_requests <= 2) | **missed** | 5001 (+4999) |
**Intervals:** to detect 25.94 h; detected to mitigated 22.39 h; to resolve 48.75 h
```

## Algorithm (what is deterministic)
1. Verdicts: for each expectation with a metric, the last observation with that metric name decides `met`,
   `missed` or `exceeded` (beats a bound by more than 10% of the target); no metric or no observation → `unassessed`.
2. Completeness: a missed expectation needs a difference; a missed or unplanned difference needs a cause with
   evidence or category `unknown`; every difference needs an action or a `no_action` reason; every action needs
   owner, due and verification; no `sustain` action → warning.
3. References (with `--repo`): every SHA-like token must be a commit (`git cat-file -e`), every `file:line` must exist.
4. Blameless: a warning when a difference or cause names someone listed in `people` (commit authors, incident
   responders collected by `collect`).
5. Timeline and intervals: observations sorted by time; to detect, detected to mitigated, to resolve.
6. `followup --on DATE`: actions past due and not done, or done without `verified`.

## Limitations
- `git log` is a poor record of "what happened" under squash and rebase; manual observations are first class.
- The blameless check is a name match: it misses pronouns and nicknames and flags innocent mentions.
- The verdict uses the last observation of a metric; repeated measurements are not aggregated.
- Clarent's constants: the 10% "exceeded" margin, the SHA pattern (7–40 hex characters with a digit).
- No tool creates a blameless culture; this one only refuses some of the easy ways to skip the work.

## Prior art (GitHub scan)
Scanned 2026-11-28 with short queries (`research/data/github-scan-aar.json`). `coopersimson96/aar-loop` (125★)
runs an AAR after an AI session; `Ultra-Smashed/reflexion-skill` (9★) asks the four questions as a prompt;
`smartsmiledev/PostmortemForge` (23★) reconstructs incident timelines from exported evidence. READMEs were not read
in full. None found computes verdicts for measurable expectations or refuses causes and actions without
evidence, owner or verification.

## Worked example
`examples/release.json` (and `.es.json`), SYNTHETIC: a release with a missed p95 and an exceeded error budget.

```bash
clarent aar report methods/aar/examples/release.json
```

Real: [`evals/aar/axios-10576/`](../../evals/aar/axios-10576/) reconstructs the axios 1.15.1 listener leak from
public sources (every observation cites its URL). It is Clarent's reconstruction, not the axios team's review.

## Evaluation
On the axios case the engine computed the missed expectation (5001 listeners against "constant"), the intervals
(26 h to detect, 49 h to resolve), refused the first draft because an unplanned strength had no cause, and
`followup` flagged a suggested action as overdue and a fix marked done without a confirmed verification. That
shows the checks work on real material; it does not show that teams learn more with it.

# CARVER target prioritization — methodology card

## Origin
CARVER is a target-analysis matrix documented in US Army FM 34-36 (1991), Appendix D. Its name expands to
Criticality, Accessibility, Recuperability, Vulnerability, Effect and Recognizability. The source assigns each
factor a value from 1 to 10, adds the six values, and places higher-total targets first.

Clarent uses the same adversary-view ranking only as a defensive exercise for systems the analyst owns or is
authorized to assess: a high-ranked service is a priority for hardening, recovery planning and validation. The
engine does not discover targets, provide access guidance or perform any action against a system.

## Sources
- US Army, *FM 34-36 Special Operations Forces Intelligence and Electronic Warfare Operations* (1991),
  Appendix D, “Target Analysis Process,” <https://irp.fas.org/doddir/army/fm34-36/appd.htm> — `read`. The
  appendix was opened and read for the six definitions, the 1–10 factor bands, equal-weight sum and
  highest-total-first matrix rule.

The source does not require written reasons or define Clarent's dominant-factor, tie or sensitivity rules. Those
come from issue #47 or this implementation and are identified under Limitations.

## Problem it solves
Threat models often identify many valuable services but do not make the protection order explicit. CARVER asks
the team to adopt a defined threat viewpoint, justify six separate scores, and compare the resulting totals. The
rank is a reviewable prioritization aid rather than whichever asset someone remembered first.

## When to use / when NOT to use
Use this method to prioritize hardening, redundancy, recovery exercises or design review across your own or an
explicitly authorized set of assets. Set the scores from one stated threat model and review the reasons together.

Do not use it to select real-world targets, assess systems without authorization, replace a full threat model, or
turn ordinal scores into expected loss. Do not combine scores made from different adversary assumptions. A high
total says “attractive under these judgments,” not “an incident will occur.”

## How it maps to software work
Targets are services, data stores, deployment systems or other owned components. Criticality asks how strongly a
loss interrupts the mission; Accessibility how readily the stated threat can reach the boundary; Recuperability
how hard and slow restoration is; Vulnerability whether that threat has a plausible way to cause harm; Effect
the wider consequence; and Recognizability how readily the component and its role can be identified. High scores
mean greater defensive concern on every factor, including high Recuperability for slow or difficult recovery.

## Inputs and outputs
Input is one JSON file with a `title` and at least two `targets`. Each target has a unique one-line `name` and a
`factors` object containing all six lowercase factor names. Every factor is an object with an integer `score`
from 1 through 10 and a non-blank one-line `reason`.

```bash
clarent carver rank methods/carver/examples/services.synthetic.json
clarent carver rank methods/carver/examples/services.synthetic.json --format json
```

Text output lists competition ranks, totals, dominant factors, ties and whether a valid ±1 change to any single
score can change the top-ranked set. JSON also preserves all reasons and lists every top-changing perturbation.
Exit 2 means the input was rejected.

## Algorithm (what is deterministic)
1. Require at least two targets with unique names. Reject an absent or unknown factor, non-integer or out-of-range
   score, and absent, blank or multi-line reason.
2. Add the six factor scores with equal weight. Sort by descending total and then case-insensitive target name,
   using the original name as the final deterministic key.
3. Assign competition ranks: equal totals share a rank and the following rank skips the occupied positions
   (`1, 1, 3`). Report every tied group explicitly.
4. Show every factor in the source's highest 9–10 band as dominant, ordered by score and then the canonical CARVER
   order. If no factor reaches that band, show all factors tied for the target's maximum score.
5. Record the complete baseline top set. For every target and factor, independently subtract and add one where the
   result remains within 1–10, recompute totals, and compare the resulting top set with the baseline.
6. Call the top rank stable only when none of those single-score perturbations changes that set. Joining or leaving
   a tie counts as a change; changes to the order below the top do not.

## Limitations
- **The defensive software mapping is Clarent's adaptation.** FM 34-36 describes target selection for military
  planning. This tool is restricted by its documentation and example to owned or authorized assets, but it cannot
  verify ownership, authorization or intent.
- **Reasons and strict validation come from issue #47 and Clarent, not the source.** Requiring at least two
  targets, unique case-sensitive names, all six exact lowercase keys, integer 1–10 scores and one-line reasons are
  input-contract choices. The engine checks that a reason exists, not that it is true or supported by evidence.
- **Dominance is a display convention.** Showing all 9–10 factors, or the maximum-scoring factors when none reach
  9, uses the source's top score band but is not a rule stated in FM 34-36.
- **Tie and sensitivity semantics are Clarent constants.** Competition ranks, comparing the complete top set,
  a one-point step, respecting the 1–10 bounds and treating a new or broken tie as change are not in the source.
- **Sensitivity is local.** Stability to one score moving by one does not cover two simultaneous changes, larger
  judgment errors, omitted targets, a different threat model or stale reasons.
- **Six ordinal scores are added equally.** That is the source's matrix rule, but the difference between 8 and 9
  is not measured evidence and may not equal the difference between 4 and 5. Totals are priorities, not
  probabilities, currency, severity or expected loss.
- **One analyst can encode bias six times.** There is no independent scoring, disagreement measure, confidence,
  weighting or uncertainty interval. Teams should retain the reasons and challenge them.
- **The assessment is time-sensitive.** Controls, dependencies, recovery capability and threat access change; the
  engine has no freshness check and should not turn an old matrix into a standing decision.

## Prior art (GitHub scan)
Re-ran `tools/github_scan2.py` on 2026-12-15. Its fixed query list contains no CARVER query, so focused repository
searches were also performed for `CARVER matrix threat modeling tool`, `CARVER target analysis Python`, and the
six expanded factor names.

- [`mnshakoor/quanta-analytica-carver-matrix`](https://github.com/mnshakoor/quanta-analytica-carver-matrix)
  (README read; 0 stars; updated 2026-05-27; no repository license reported) is a substantial React browser app
  with required rationales, 1–5 scores, risk bands, exports and an audit trail. Its documented calculation does
  not include a stdlib CLI, 1–10 validation or exhaustive one-point top-rank sensitivity.
- Other focused results were explanatory tradecraft documents, a Markdown software template, and unrelated
  projects about trading author Robert Carver rather than executable CARVER target ranking.

CARVER software therefore exists, and the overlap is recorded as `exists-but-weak`; Clarent's narrower addition
is a dependency-free, testable JSON engine whose distinctive output is explicit ties and bounded local
sensitivity of the top rank.

## Worked example
`examples/services.synthetic.json` is labelled `SYNTHETIC EXAMPLE`. It evaluates two fictional owned services.
The payments API totals 47, with Effect 10 and Criticality 9 in the dominant band. The authentication service
totals 44, with Accessibility 9 dominant. A single valid one-point score change cannot alter the payments API's
sole top rank.

```bash
clarent carver rank methods/carver/examples/services.synthetic.json
```

## Evaluation
No outcome evaluation and no performance claim. Unit tests independently reproduce totals, ordering, dominant
factors, competition ranks, ties and stable/unstable top sets, including malformed inputs and CLI behavior. Not
measured: whether the six judgments predict incidents, whether the ordering improves defensive allocation, or
whether different analysts agree on scores.

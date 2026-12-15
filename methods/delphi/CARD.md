# Delphi estimation — methodology card

## Origin
Entry D01 in `research/catalog.md` identifies the Delphi method with RAND and Dalkey & Helmer's 1963 paper. The
paper's DOI and bibliographic record exist, but the paper itself was not opened for this contribution. This card
therefore makes no claim that Clarent's quartile, outlier or stopping rules come from that paper.

## Sources
- Dalkey & Helmer, “An Experimental Application of the DELPHI Method to the Use of Experts,” *Management
  Science* 9(3):458–467 (1963), <https://doi.org/10.1287/mnsc.9.3.458> — `exists` (entry D01 in
  `research/catalog.md`; the paper was not opened).

The issue specification defines the deterministic behavior implemented here. The quantile convention,
validation rules, 1.5×IQR fences and convergence boundary are Clarent choices and are listed under Limitations.

## Problem it solves
Group estimates anchor on the first confident number. Delphi keeps each panelist behind a stable anonymous ID,
shows the group's center and spread after each round, and makes a previously extreme estimate explain itself in
the next round. The result is a visible convergence trail rather than a meeting-room average.

## When to use / when NOT to use
Use it when several independent people or agents can estimate the same numeric quantity in repeated rounds and a
facilitator can choose a meaningful IQR threshold in the same unit. Do not use it to manufacture agreement, when
panelists are not independent, when the quantity has a cheap direct measurement, or when an estimate can affect
life, safety or rights without expert review. A narrow IQR is agreement, not correctness.

## How it maps to software work
Panelists can estimate migration duration, incident recovery time, delivery effort or capacity. Each uses a
stable pseudonym (`A`, `B`, …), submits one number per round, then sees the median and IQR. An estimate outside
the 1.5×IQR fences is not deleted or winsorized: its panelist must attach a one-line rationale to the next-round
estimate so the unusual assumption becomes reviewable.

## Inputs and outputs
Input is one JSON file with `question`, optional `unit`, required non-negative `convergence_threshold`, and
`rounds`. Every round is a list of `{ "id": <stable anonymous id>, "estimate": <finite number> }`; `rationale`
is optional unless that ID was an outlier in the preceding round.

```bash
clarent delphi summary methods/delphi/examples/migration-estimate.json
clarent delphi summary methods/delphi/examples/migration-estimate.json --format json
```

The text report gives the median, IQR bounds and width, full range, IQR change, convergence status and outliers.
JSON returns the same values and the outlier fences. Exit 2 means the input was rejected.

## Algorithm (what is deterministic)
1. Reject a missing question, missing threshold, negative or non-finite threshold, fewer than two estimates in a
   round, duplicate/blank IDs, non-finite estimates and multi-line rationales.
2. Sort each round's estimates. Compute the 25th, 50th and 75th percentiles with linear interpolation at position
   `(n - 1) × p`; the median is p=0.5 and IQR width is Q3−Q1.
3. Report the full range and its width. From round two onward, report `current IQR width − previous IQR width`, so
   a negative change means the panel narrowed.
4. Mark a round converged when its IQR width is strictly less than the required threshold. Report the first
   converged round but continue summarizing any supplied later rounds.
5. Flag estimates strictly outside `[Q1 − 1.5×IQR, Q3 + 1.5×IQR]`. Keep their original values in every statistic.
6. If another round exists, require the same anonymous ID and a non-blank one-line rationale there; otherwise
   reject the file. An outlier in the last supplied round is reported as pending rationale in the next round.

## Limitations
- **The paper was not read.** The issue requested these mechanics, but they are not attributed to Dalkey & Helmer.
- **Linear-interpolation quartiles are Clarent's convention.** Other software uses hinges or other quantile types,
  especially for small panels, and can produce different IQRs and outlier flags.
- **At least two estimates, `IQR < threshold`, and strict 1.5×IQR fences are Clarent validation choices.** The
  multiplier came from the issue specification; it was not verified against the original source.
- **The threshold has no default.** Its scale depends on the question and unit, and the engine cannot decide what
  amount of disagreement matters.
- **IDs are pseudonyms, not anonymity infrastructure.** The JSON author can correlate IDs and rounds. Clarent does
  not collect submissions, hide identities, randomize order or prevent panelists from coordinating.
- **Rationales are required but not judged.** Any non-blank one-line text satisfies the engine; a facilitator must
  decide whether it explains the estimate.
- **IQR convergence is not accuracy.** A panel can converge tightly on a wrong number, and a changing panel can
  create apparent convergence. Only prior-round outliers are required to remain for the next rationale.
- **No weighting, confidence intervals or dropout analysis.** Every estimate has equal weight and the result is a
  descriptive summary, not a probability statement.

## Prior art (GitHub scan)
Ran `tools/github_scan2.py` on 2026-12-15. Its query `delphi method llm agents estimation` returned no repository
results, so focused searches for `delphi estimation`, `delphi method` and `delphi consensus` were also inspected.

- `snay2/delphi-facilitator` (README read) is a PHP/MySQL mobile UI for anonymous multi-round estimates; users
  inspect results and decide manually whether consensus has been reached.
- `axiotic-ai/consensus` (README read) performs LLM-assisted qualitative synthesis with traceable sources; it is
  not a numeric estimate aggregator.
- `yangpluszhu/delphir` (README read) is a broad R toolkit for protocol-locked Delphi studies and includes median
  and IQR analysis, questionnaires, reports and multiple consensus protocols.
- `patriktuka-ucl/DELPHI` appeared in search results, but its README endpoint returned 404 and was not inspected.

The method itself is well established and comprehensive software exists. Clarent's narrower contribution is a
stdlib-only JSON CLI that enforces an explicit IQR threshold and next-round rationales for 1.5×IQR outliers.

## Worked example
`examples/migration-estimate.json` is labelled `SYNTHETIC EXAMPLE`. Five anonymous panelists estimate a service
migration. Round 1 has median 6 weeks and IQR 4–10; panelist E's 20-week estimate lies above the upper fence of
19. Round 2 supplies E's rationale, narrows to median 7 and IQR 6–8, and converges under the 3-week threshold.

```bash
clarent delphi summary methods/delphi/examples/migration-estimate.json
```

## Evaluation
No outcome evaluation. Unit tests independently assert the expected medians, interpolated quartiles, ranges,
IQR change, fences, convergence and rationale enforcement, plus malformed inputs and CLI behavior. Not measured:
whether repeated feedback improves estimate accuracy, whether the threshold is decision-useful, or whether the
rationale rule reduces anchoring.

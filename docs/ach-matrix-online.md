---
title: ACH matrix online — Analysis of Competing Hypotheses in your browser
description: Build and score an Analysis of Competing Hypotheses (ACH) matrix in your browser. No account, no upload; share a matrix as a link or export CSV and Markdown.
---

# ACH matrix online

Build an Analysis of Competing Hypotheses matrix in your browser. No account, no upload: the scoring engine runs in your tab, and you can send the matrix to a colleague as a link.

<p><a class="md-button md-button--primary" href="../playground/?method=ach&amp;start=blank">Start a blank matrix</a></p>

1. List rival explanations — the blank table starts with four (the engine requires at least two and warns below three), plus a "something else" catch-all.
2. Add each piece of evidence with where it came from (`ref`). Leaving the source blank on an observation triggers a warning, not a refusal (only the CLI `--strict` flag refuses it); an item with neither `status` nor `ref` is treated as a proposed test.
3. Rate each piece against every hypothesis, one row at a time (`CC`, `C`, `N`, `I`, `II`; unrated cells count as `N`).
4. Read the ranking: the specific hypothesis with the least inconsistent evidence leads (the catch-all never leads).

Unlike a spreadsheet, it also tests how fragile the result is when any single piece of evidence is removed, and recommends which proposed test to run next (the CLI report also lists per-evidence diagnosticity).

**What it does not do:** the score is a ranking of inconsistencies, not a probability. On ten real, already solved bugs ([evaluation](eval.md)), the true cause was still standing in all ten and led (alone or tied) in five.

**Method:** Richards J. Heuer Jr., *Psychology of Intelligence Analysis* (CIA, 1999). Numeric weights and the two-item refutation rule are Clarent's own choices. See also the [ACH method page](methods/ach.md).

## Worked example (invented)

*Question:* why did three Friday bakery deliveries arrive an hour late this month?

This small, invented matrix compares four explanations (highway roadwork, oven warm-up, loading dock key handoff, and "something else") against four cited observations and one proposed test. Roadwork (`H1`) and oven warm-up (`H2`) are refuted by two contradicting observations each; the dock key handoff (`H3`) leads with zero inconsistency, and `E5` is recommended as the next test.

[Open this worked example in the playground](../playground/#ach=v1.tZRPaxsxEMW_yqBTCw44_lPK9tBDmrSG4JYGmkMJRV7NWsJayZW0dkzwd--T3V2vIZRS0pu8u-9pfvNm_CSSSZZFIW5lYroJRskdKbZmw8FwpFfGbdglVsSPsl5bfi0G4mfDMRnvILvX-NwoSjpwp1_IFYczGxkCjiQdad8EsvmypE2k2ruk38NT79Y-aY4cRfH9SRgF80-XeJH4MeWzWeotvIOXauvDKrvLXYQL0_BNMRzSRjqxH7TS0Un6GQS0laG-aNYUGheP93v3u97Yk41PslvcZNySlC9XtOIdaemUryqKSVp7vFllrNDTT076O18zGOHANjKelzKV-ge0okih4f3DQPDGKHYln5ive8zf0C_LVTpexWgQTadUG9cBwOys9XGQv3Woy-d2J3I-1NJSXDMrGAeu4ItO0ccvd2T9ctAK6fIis4MtNYhA-EXksDmIysDKLIw1aYcXGkEcnCzDJ5fePZIJtBA_5eQKMZvhIYIoxFU-jNvDBIe52HdNu-5l9dU3IJucYkZBIY9flxaN351qxkQpGtGWA1NpWYaOsUS1lIKsKlPSorGWUdx_A5y3gPNnAXtTdWNCTNgQjAJVxpmoAYeFyXOCvIbTYjTswY4QKPJE5uhLJBDaXcd42DOK2mBE4MPphfnmLd7sz3i9of9wWAhsm8mhyePoRi6bkPNQHFdU-XAc6HavetF2aOeSw6Biyydv_4qwxo-m_lfGq-eHdNr7Z2CZtwtbJUOPY2uSPpAdc3H4uAXLYwqIvMQY5waqZGruaPtU6-DXPr5wbudMD_tf)

![ACH matrix editor in the playground showing the invented Late Friday deliveries example with four hypotheses H1 to H4, five evidence rows E1 to E5, and color-coded consistency and inconsistency ratings](assets/ach-matrix-online.png)

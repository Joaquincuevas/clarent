# Clarent

Classic decision and engineering methods (CIA analysis, US Army doctrine, Toyota, Shewhart, Soviet TRIZ) as
**commands that compute**. A model or a person proposes; a deterministic engine scores, validates and refuses what
has no evidence. No model runs inside the engines.

<video controls muted playsinline preload="metadata" poster="assets/social-preview.png" width="100%" src="assets/clarent-demo.mp4"></video>

<sub>Clarent in 48 seconds. Every line in the video comes from this repository.</sub>

| Method | Origin | What it does |
|---|---|---|
| [`ach`](methods/ach.md) | Heuer, CIA | Ranks rival causes of a bug by contradicting evidence and picks the next test. |
| [`redteam`](methods/redteam.md) | US Army UFMCS | Attacks a design or PR and rejects attacks not quoted from the text. |
| [`spc`](methods/spc.md) | Shewhart, Western Electric | Tells a real shift in CI duration or failure rate from noise. |
| [`intent`](methods/intent.md) | US Army ADP 6-0 | Delegates with purpose and limits, then checks the change stayed inside them. |
| [`rcf`](methods/rcf.md) | Kahneman & Tversky; Flyvbjerg | "How long will this take?" from your own PR history, outside view first. |
| [`aar`](methods/aar.md) | US Army TC 25-20 | After Action Review with computed verdicts and no action without an owner. |
| [`kt`](methods/kt.md) | Kepner-Tregoe | Specifies an intermittent CI failure as IS / IS NOT and hands the distinctions to `ach`. |
| [`triz-matrix`](methods/triz-matrix.md) | Altshuller | Inventive principles for "improve X without worsening Y". |

*Experimental* (CLI engine and tests only, no skill or docs page yet): `fermi`, interval estimates with the factor that dominates the spread; `brier`, a ledger of yes/no predictions scored for calibration.

**Does it help?** Measured on real bugs and PRs, with the failures included: see [Evaluation](eval.md). In short:
`ach` kept the real cause alive in 10 of 10 bugs but led with it in only 5; `redteam` named the assumption that
later failed in 3 of 5 PRs; `rcf`'s similarity added nothing over the whole history.

Start with the [quick start](quickstart.md).

**Try it without installing anything:** the [Playground](playground/index.html) runs ACH,
TRIZ, redteam, and kt in your browser, using the same Python engines. No backend or tracking.

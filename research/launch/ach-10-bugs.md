# What happened when I ran the CIA's ACH on 10 real bugs

*Draft, not published. Every number comes from `python evals/run.py` in the Clarent repository; the cases,
inputs and outputs are in `evals/`.*

Richards Heuer wrote *Psychology of Intelligence Analysis* for CIA analysts in 1999. Its eighth chapter,
Analysis of Competing Hypotheses (ACH), is a procedure against a failure every developer knows: you find a
plausible cause, you stop looking, and you fix the wrong thing. ACH makes you list rival hypotheses first, rate
every piece of evidence against all of them, and count only the evidence that *contradicts* a hypothesis, because
evidence that fits one cause usually fits three.

I built a small deterministic engine for it (`clarent ach`): no model inside, just the arithmetic of the matrix,
a fragility check and a recommendation for the next test. Then I wanted to know if it does anything useful on
bugs that were not invented to make it look good.

## The setup

I picked ten closed bugs from public repositories where the thread discussed more than one cause and a fix
landed: numpy, webpack, axios, jest, pytest (two), CPython (two) and pydantic (two). For each one I fixed a
*cutoff*: the moment just before someone in the thread found the real cause. A script copied the issue and every
comment before the cutoff, verbatim.

Then I removed myself from the part I could bias. A model (`claude -p`, no tools, no network, no settings) got
only the ACH skill and that pre-cutoff text, and wrote the matrix: hypotheses, observations cited to the comment
they came from, and proposed tests with what each hypothesis predicts. It never saw the rest of the thread or the
fix. Only afterwards did I mark which of its hypotheses matched what really happened, writing down why for each.

That leaves bias in two places, both written down: I chose the cases and the cutoffs, and I judged the matches.
One model, one run per case. Ten anecdotes with numbers, not a benchmark.

## The first run

| | |
|---|:-:|
| The real cause is among the hypotheses | 10/10 |
| The real cause leads (alone or tied) | 5/10 |
| The real cause is still alive (not "refuted") | 7/10 |
| The top recommended test separates the real cause from its best rival | 7/10 |

The first line is the good news, with a caveat: in several threads someone had already *suggested* the right
cause before the cutoff, so a careful reader would have listed it too. ACH's discipline of writing everything
down does not invent causes; it keeps them on the table.

The third line is the bad news, and it was the engine's fault.

## Three bugs in my engine, found by real bugs

**One heavy observation could "refute" the truth.** In CPython #115634, jest #15712 and numpy #30816, the real
cause was declared *refuted*. Each time, a single observation rated against it, with high credibility and
relevance, pushed it over the threshold on its own. In jest the observation was "`yarn jest` works and `npx
jest` does not" — the model read that as evidence against a resolver bug, when the resolver bug was exactly why
the two differed. One misread observation should not end a hypothesis. Heuer warns against this; my threshold
ignored it. Now refuting needs at least two contradicting observations; with one, the hypothesis is *contested*
and the report names the observation to re-check.

**Predictions were scored as facts.** In numpy, the model wrote five proposed tests without a `status` field. My
parser defaulted missing status to "observed", so the *predictions* of those tests were scored as things that had
happened, and one of them, together with a misread observation, buried the real cause. Now an item with no status and no citation is a proposed test,
with a warning.

**The recommended tests broke the wrong ties.** ACH ranks tests by how well they separate the live hypotheses.
But when three hypotheses tie for the lead, a test that separates the fourth and fifth changes nothing. Tests that
separate the current leaders now rank first, and the report says when no proposed test can break the tie, with a
question to ask: *what would I observe if A were true and B false?*

After those three changes, on the same frozen inputs:

| | before | after |
|---|:-:|:-:|
| Still alive | 7/10 | 10/10 |
| Top test separates the real cause from its best rival | 7/10 | 9/10 |
| Leads | 5/10 | 5/10 |

## What did not improve

**ACH was not faster than the people who knew the code.** I simulated running the recommended tests in order,
taking as each test's outcome what the real cause predicted, until only true hypotheses led. In the two CPython
bugs a maintainer reached the cause in one comment after the cutoff; the simulation needed two or three tests.
In five of ten cases the simulated tests never isolated the cause at all: they were good at eliminating weak
hypotheses and bad at separating the strong ones.

**One apparent win was an artefact.** In numpy, the simulation reached the truth in one test, against 44 comments
in the real thread. It looks great and it is not real: the model predicted that the true cause would *not* depend
on the CPU core type, the simulation took that prediction as the outcome, and in the real thread the same test
showed the opposite. The real thread was long because the first fix was wrong and the bug turned out to be a
compiler interaction inside OpenBLAS. Nothing in the matrix would have found that.

**The control case did nothing.** In axios #10780 the reporter wrote the root cause in the issue body. ACH could
not separate it from two other timing stories, because nothing in the issue contradicted them.

## What I take from it

ACH, as a tool, is a checklist that keeps the real cause on the table. In these ten bugs it never lost it once the
engine stopped refuting on a single observation. It is not a way to find the cause faster than someone who knows
the code, and its weakest part is the tests a model proposes, which mostly separate the hypotheses that do not
matter. The engine now says so; whether a better skill prompt fixes it needs another run, which I have not done.

The other methods in the same eval had their own surprises. My reference class forecaster's similarity filter
turned out to add nothing over using the whole PR history, and my red team engine refused three of five
model-written files because the model left out an id field. Both are in `evals/RESULTS.md` with the rest.

If you want to argue with a judgment, each case has a `case.json` with the cutoff, the truth, the fix and the
reason for every mapping. That is the point of publishing it.

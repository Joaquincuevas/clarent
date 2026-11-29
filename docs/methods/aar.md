# aar — After Action Review

The four questions of TC 25-20 (US Army, 1993): what was supposed to happen, what happened, why it differed, what
to sustain and what to improve. Clarent collects a timeline from git, CI runs and an incident file, computes a
verdict (met, missed, exceeded) for every expectation with a metric, and refuses a review where a miss has no
cause, a cause has no evidence, or an action has no owner, due date or verification. It warns when a cause names a
person.

## When to use
After a release, migration, incident or sprint that matters enough to change how you work.

## When NOT to use this
- To assign blame. TC 25-20: "An AAR is not a critique."
- When nothing was written down beforehand and nothing can be measured: everything comes out "unassessed".
- As a replacement for the conversation: the method depends on a facilitator and candour, which no file provides.

## Real case from the eval
The axios 1.15.1 keep-alive listener leak, reconstructed from public sources (not the axios team's own review).
The engine computed the missed expectation (5001 listeners after 5000 requests, against "constant"), the intervals
(26 h to detect, 49 h to resolve), refused the first draft because an unplanned strength had no cause, and
`followup` flagged a fix marked done whose verification was never confirmed. Details: [evaluation](../eval.md).

## Try it
```bash
clarent aar report evals/aar/axios-10576/aar.json
clarent aar validate methods/aar/examples/release.json
```
Card: [`methods/aar/CARD.md`](https://github.com/Joaquincuevas/clarent/blob/main/methods/aar/CARD.md).

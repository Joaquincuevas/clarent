# Show HN

**Title**

```
Show HN: Clarent – CIA's ACH, Kepner-Tregoe and TRIZ as CLI tools that compute
```

**URL:** https://github.com/Joaquincuevas/clarent

**First comment**

```
Hi HN. Clarent turns classic methods (Heuer's Analysis of Competing Hypotheses from the CIA, Kepner-Tregoe's IS / IS
NOT, Altshuller's TRIZ matrix, Shewhart's control charts, the US Army's red-team catalog and After Action Review,
reference-class forecasting) into small stdlib-only Python commands. They also work as Claude Code skills, an MCP
server and a GitHub Action, but the CLI works without any agent.

The rule: every method needs a deterministic core that computes or rejects something without an LLM. A model (or you)
proposes hypotheses and evidence; the engine scores them, checks that each claim is anchored, and can say no.

    pip install clarent-methods
    clarent ach init a.json && clarent ach score a.json

What it did on real, already-solved problems (inputs written blind from what existed before each fix; one model,
one run per case, so anecdotes with numbers, failures included):
- ach, 10 closed bugs (numpy, webpack, jest, CPython…): the real cause was among the hypotheses 10/10 but led only
  5/10; maintainers who knew the code were faster.
- redteam, 5 merged PRs that later needed a fix: named the assumption that failed in 3/5.
- kt on pytest's CI (642 job results): found the 2 failing runs and narrowed the culprit to 6 of 30 commits; it
  cannot pick it out of the six.
- rcf on 400 pytest PRs: forecasts were optimistic, and the "similar PRs" idea added nothing over the full history.

Eight methods plus four experimental ones, ~390 tests, Apache-2.0, Python ≥ 3.11 with no dependencies. Ten people
outside the project have contributed fixes, a translation, real examples and four experimental methods; new methods
(Pugh, Key Assumptions Check, bow-tie, House of Quality…) are open as good first issues with acceptance criteria.

48-second video: https://joaquincuevas.github.io/clarent/assets/clarent-demo.mp4

[Disclose here how the project was built, including any use of Claude Code.]

I'd like to hear where the "deterministic core" idea breaks down, and which method you'd want next.
```

**Prepared answers**
- *"Isn't this just a prompt?"* No: the engines are plain Python with tests; the skills only call them. `ach`
  ranks by inconsistency and refuses evidence without a reference, with no model involved.
- *"Why CIA/Army methods?"* They were designed against confirmation bias and anchoring, which is exactly how
  debugging (human or agent) goes wrong.
- *"Does it make agents better?"* We don't claim that; see "What we do not claim" and `evals/RESULTS.md`.

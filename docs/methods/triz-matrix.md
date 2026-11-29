# triz-matrix — the 1973 contradiction matrix

Altshuller's TRIZ contradiction matrix with software examples: given "improve X without worsening Y", it returns
the inventive principles the 1973 table lists for that cell, with the reverse cell and ranked recurrences when you
analyse several contradictions at once. Ambiguous parameter names are rejected with the candidates, never guessed.

## When to use
A design trade-off where every option seems to make something else worse, and you want structured prompts for
ideas.

## When NOT to use this
- To get a solution: principles are prompts, not answers.
- When the data's provenance matters to you more than the prompts: 29 of the 1 248 cells are contested between
  transcriptions (see the data license notes).

## Evaluation
Not evaluated. There is no real case in the eval for this method; treat it as an idea generator.

## Try it
```bash
clarent triz-matrix lookup latency "Device complexity"
clarent triz-matrix analyze methods/triz-matrix/examples/search-api.json
```
Card: [`methods/triz-matrix/CARD.md`](https://github.com/Joaquincuevas/clarent/blob/main/methods/triz-matrix/CARD.md).

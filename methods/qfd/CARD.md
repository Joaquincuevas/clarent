# House of Quality — methodology card

## Origin
Quality Function Deployment and the House of Quality were developed and promoted by Yoji Akao (ed., 1990).

## Sources
- Akao, *Quality Function Deployment* (Productivity Press, 1990) — ISBN-10 0915299410 — `exists`.

## Problem it solves
Ranks technical requirements according to weighted user needs and relationship strengths.

## When to use / when NOT to use
- Use: product priorities must be derived from explicit user needs.
- Do not use: need weights or relationships cannot be justified by evidence.

## How it maps to software work
User needs are requirements, and technical requirements are implementation work items.

## Inputs and outputs
- Input: JSON needs, technical requirements, relationship cells, and optional roof correlations.
- Output: absolute importance, relative percentage, unserved needs, empty requirements, and negative roof pairs in the top three.

## Algorithm (what is deterministic)
Importance is the sum of need weight × relationship value (9, 3, or 1). Percentages use the sum of all positive importance values.

## Limitations
Weights and relationship values follow the traditional QFD scale. This implementation does not claim to capture every House of Quality correlation or uncertainty.

## Prior art (GitHub scan)
Not performed for this initial implementation.

## Worked example
`examples/search-feature.json` is synthetic.

## Evaluation
No performance claims are made.

# Axiomatic Design — methodology card

## Origin
Nam P. Suh's Independence Axiom for axiomatic design, described in *The Principles of Design* (1990).

## Sources
- Suh, *The Principles of Design* (1990) — ISBN-10 0195043456 — `exists`.

## Problem it solves
Checks whether functional requirements can be varied independently through design parameters.

## When to use / when NOT to use
- Use: a design has explicit functional requirements and design parameters.
- Do not use: matrix relationships are not binary or have not been agreed by the design team.

## How it maps to software work
Functional requirements are software qualities or behaviors; design parameters are implementation choices.

## Inputs and outputs
- Input: JSON with `frs`, `dps`, and non-zero matrix `cells`, each with a reason.
- Output: `uncoupled`, `decoupled`, or `coupled`, with an order or couplings to break.

## Algorithm (what is deterministic)
Each row/column is checked against the 0/1 design matrix. A triangular dependency graph is decoupled; diagonal is uncoupled; remaining cycles or multiple dependencies are coupled.

## Limitations
The output is based only on the supplied binary matrix and reasons. It does not infer missing relationships. The dependency ordering is a Clarent implementation detail, not a Suh threshold or weight.

## Prior art (GitHub scan)
Not performed for this initial implementation.

## Worked example
`examples/cache-design.json` is synthetic and demonstrates a decoupled design.

## Evaluation
No performance or accuracy claims are made.

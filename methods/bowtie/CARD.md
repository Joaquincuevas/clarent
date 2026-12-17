# Bow-tie Barrier Validation — methodology card

## Origin
Bow-tie risk analysis became widely used in process safety after major industrial incidents. The issue traces its entry to 1979 ICI course notes and later Shell use, but the exact origin is uncertain.

## Sources
- ICI course notes, 1979 — `unverified`.
- Shell practice referenced after Piper Alpha — `unverified`.

## Problem it solves
Identifies threats and consequences that lack barriers and barriers that share a common dependency.

## When to use / when NOT to use
- Use: a bad event has identifiable threats and consequences.
- Do not use: barriers cannot be tied to a path or ownership/check evidence cannot be specified.

## How it maps to software work
Use for incident and resilience reviews: threats are causes, consequences are impacts, barriers are controls.

## Inputs and outputs
- Input: JSON with top event, threats, consequences, and barriers with owner, check, paths, and dependencies.
- Output: unguarded paths, single-barrier paths, and shared dependencies.

## Algorithm (what is deterministic)
Counts barriers tied to each threat/consequence path and intersects barrier dependency lists.

## Limitations
This engine counts barrier presence; it does not judge barrier strength or estimate probability. The issue's no-specific-threshold constants are intentionally absent.

## Prior art (GitHub scan)
Not performed for this initial implementation.

## Worked example
`examples/db-deletion.json` is synthetic.

## Evaluation
No performance claims are made.

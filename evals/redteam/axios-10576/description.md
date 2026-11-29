# fix(http): handle socket-only request errors without leaking keep-alive listeners

Source: https://github.com/axios/axios/pull/10576 (merged 2026-04-08, author raashish1601). Text copied verbatim from the pull request description for evaluation.

## Summary
- route request socket-only failures through eq.destroy(err) so Axios rejects instead of leaving the error outside the request promise chain
- remove the per-request socket error listener on eq.close so reused keep-alive sockets do not accumulate listeners
- add focused adapter regressions for socket-only request errors and keep-alive listener cleanup

## Notes
- Alternative to #10561 for issue #10558; this version addresses the unresolved review concern about leaking socket.error listeners on keep-alive reuse.
- Direct behavioral validation passed locally with targeted inline Node checks covering socket-only rejection, listener cleanup across reused sockets, and the existing keep-alive timeout path.

Closes #10558

<!-- This is an auto-generated description by cubic. -->
---
## Summary by cubic
Ensure `axios` rejects when a request’s socket emits an error, and prevent keep-alive listener leaks by removing per-request socket error listeners on close. Adds unit tests for the socket-only error path and listener cleanup. Addresses #10558.

**Description**
- Route socket-only errors through `req.destroy(err)` so requests reject.
- Add a per-request `socket.on('error', ...)` and remove it on `req.once('close', ...)` to avoid leaks on reused keep-alive sockets.
- Matches Node keep-alive behavior and prevents unhandled socket errors during reuse.

**Testing**
- Added tests in `tests/unit/adapters/http.test.js`:
  - Rejects when only the request socket emits an error.
  - Confirms socket error listeners are removed after each keep-alive request (listener count stays constant).

<sup>Written for commit 77eef873bc6979837d0cdb42e144333dfcca5a00. Summary will update on new commits.</sup>

<!-- End of auto-generated description by cubic. -->



# test_runner: change ts default glob

Source: https://github.com/nodejs/node/pull/57359 (merged 2025-03-09, author marco-ippolito). Text copied verbatim from the pull request description for evaluation.

This PR changes the default glob for matching.ts files.
Basically will match only `*test.{ts,mts,cts}` inside the test folder.
This is the safest and middle ground to avoid breaking users.
I'd not consider a breaking change in v23 since typescript support is experimental.

Fixes: https://github.com/nodejs/node/issues/56546

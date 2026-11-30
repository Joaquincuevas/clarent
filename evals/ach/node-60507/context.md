# readline regression since v24.2.0 on >= 1026 lines in input

Source: https://github.com/nodejs/node/issues/60507 (opened 2025-10-31T09:28:12Z). Everything below is copied verbatim from the thread, up to 2025-11-02T12:03:30Z (exclusive).

## Issue body

To reproduce, apply the following diff to benchmarks:
```diff
diff --git a/benchmark/readline/readline-iterable.js b/benchmark/readline/readline-iterable.js
index 9be4ea1f52b..a023424edd3 100644
--- a/benchmark/readline/readline-iterable.js
+++ b/benchmark/readline/readline-iterable.js
@@ -20,7 +20,7 @@ Amet nisl suscipit adipiscing bibendum est ultricies integer.
 Sit amet dictum sit amet justo donec enim diam.
 Condimentum mattis pellentesque id nibh tortor id aliquet lectus proin.
 Diam in arcu cursus euismod quis viverra nibh.
-Rest of line`;
+Rest of line`.repeat(900);
 
 function oldWay() {
   const readable = new Readable({
```

Observed behavior:
```
readline/readline-iterable.js type="old" n=10: 3,372,871.300286141
node:internal/readline/interface:579
      throw new ERR_USE_AFTER_CLOSE('readline');
            ^

Error [ERR_USE_AFTER_CLOSE]: readline was closed
    at Interface.resume (node:internal/readline/interface:579:13)
    at Object.next (node:events:1074:19)
    at main (benchmark/readline/readline-iterable.js:78:20)
    at process.processTicksAndRejections (node:internal/process/task_queues:105:5) {
  code: 'ERR_USE_AFTER_CLOSE'
}

Node.js v24.10.0
```

Simplified testcase:
```js
import readline from 'node:readline'
import { Readable } from 'node:stream'

const input = Readable.from([`Line\n`.repeat(1e4)])
const iterable = readline.createInterface({ input })
for await (const _ of iterable);
```

Any number of lines higher than 1025 (i.e. `> highWaterMark + 1`) reproduces this

`main`, 25, and 24 latest are affected.

First affected version is v24.2.0.

v24.1.0 was fine, v22 latest is fine.

https://github.com/nodejs/node/issues/59431 might be related with a common cause, but that involves terminal, and this doesn't
I.e. after fixing this #59431 should be rechecked. The error is different though.

## Comment 1 — 2025-11-02T11:12:04Z — https://github.com/nodejs/node/issues/60507#issuecomment-3477873801

Bisect shows at 462c4b0c2459110326f8e20c908a8e1c62e69825
Caused by https://github.com/nodejs/node/pull/58283

## Comment 2 — 2025-11-02T11:54:16Z — https://github.com/nodejs/node/issues/60507#issuecomment-3477899945

This iterates through all of lines _except the last one_, and then panics on the last one

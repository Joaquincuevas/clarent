# lib: optimize writable stream buffer clearing

Source: https://github.com/nodejs/node/pull/59406 (merged 2025-08-11, author ri7116). Text copied verbatim from the pull request description for evaluation.

Improved the `clearBuffer` function in `lib/internal/streams/writable.js` by replacing `buffered.splice(0, i)` with `ArrayPrototypeSlice(buffered, i)`. This change eliminates the O(N) shifting overhead of `splice` when clearing the buffer, especially for large buffers, leading to better CPU utilization and reduced garbage collection overhead.

Profiling before and after the change showed a significant reduction in 10 CPU ticks attributed to the `clearBuffer` function, from 90 ticks to 1 tick.

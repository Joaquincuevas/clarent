# Build takes twice as long with >=5.92.0 compared to 5.91.0

Source: https://github.com/webpack/webpack/issues/18694 (opened 2024-08-19T05:31:00Z). Everything below is copied verbatim from the thread, up to 2024-09-03T14:07:08Z (exclusive).

## Issue body

<!-- Please don't delete this template because we'll close your issue -->
<!-- Before creating an issue please make sure you are using the latest version of webpack. -->

# Bug report

<!-- Please ask questions on StackOverflow or the GitHub Discussions. -->
<!-- https://github.com/webpack/webpack/discussions -->
<!-- https://stackoverflow.com/questions/ask?tags=webpack -->
<!-- Issues which contain questions or support requests will be closed. -->

**What is the current behavior?**

Our project takes around 55 sec to build with Webpack versions 5.92.0 and later (tested up to 5.93.0), compared to 24 sec on 5.91.0 and earlier with no other changes.

```
⬡ webpack: 673 assets
  runtime modules 1.9 MiB 1835 modules
  orphan modules 408 KiB [orphan] 209 modules
  built modules 14.5 MiB (javascript) 5.88 MiB (asset) [built]
    javascript modules 13.4 MiB
      modules by path ./node_modules/ 2.76 MiB 753 modules
      modules by path ./src/ 10.6 MiB 559 modules
      ./languages/ lazy ^\.\/.*\.json$ namespace object 160 bytes [optional] [built] [code generated]
    asset modules 9.56 KiB (javascript) 5.88 MiB (asset) 233 modules
    json modules 1.11 MiB
      optional modules 929 KiB [optional] 7 modules
      modules by path ./src/ 78.4 KiB
        …
  webpack 5.92.0 compiled successfully in 55360 ms
```

A very long time seems to be spent at this stage:

```
● Webpack █████████████████████████ sealing (89%)
 after hashing
```


**If the current behavior is a bug, please provide the steps to reproduce.**

<!-- A great way to do this is to provide your configuration via a GitHub repository -->
<!-- The most helpful is a minimal reproduction with instructions on how to reproduce -->
<!-- Repositories with too many files or large `webpack.config.js` files are not suitable -->
<!-- Please only add small code snippets directly into this issue -->
<!-- https://gist.github.com is a good place for longer code snippets -->
<!-- If your issue is caused by a plugin or loader, please create an issue on the loader/plugin repository instead -->

**What is the expected behavior?**

Build times similar to the previous version:

```
⬡ webpack: 673 assets
  runtime modules 1.9 MiB 1835 modules
  orphan modules 408 KiB [orphan] 209 modules
  built modules 14.5 MiB (javascript) 5.88 MiB (asset) [built]
    javascript modules 13.4 MiB
      modules by path ./node_modules/ 2.76 MiB 753 modules
      modules by path ./src/ 10.6 MiB 559 modules
      ./languages/ lazy ^\.\/.*\.json$ namespace object 160 bytes [optional] [built] [code generated]
    asset modules 9.56 KiB (javascript) 5.88 MiB (asset) 233 modules
    json modules 1.11 MiB
      optional modules 929 KiB [optional] 7 modules
      modules by path ./src/ 78.4 KiB
        …
  webpack 5.91.0 compiled successfully in 24074 ms
```

**Other relevant information:**
webpack version:  See above
Node.js version: 20.16.0
Operating System: macOS 14.6.1
Additional tools: Svelte project (predominantly compiled static HTML/JS)

Let me know how I can help diagnose.

## Comment 1 — 2024-08-19T11:39:35Z — https://github.com/webpack/webpack/issues/18694#issuecomment-2296367323

HM, can you profile or provide reproducible test repo? I don't see any regressions, even more we are a little bit faster https://webpack.github.io/benchmark/ since June

## Comment 2 — 2024-08-19T11:40:44Z — https://github.com/webpack/webpack/issues/18694#issuecomment-2296369205

The latest perf regression was on `terser` side. Do you have a problem for producation mode or both?

## Comment 3 — 2024-08-19T22:00:55Z — https://github.com/webpack/webpack/issues/18694#issuecomment-2297532621

Production seems fine. Looks like it's only affecting development mode (sits at "sealing (89%)" for a long time).

How do I profile?

## Comment 4 — 2024-08-20T11:20:11Z — https://github.com/webpack/webpack/issues/18694#issuecomment-2298612899

https://webpack.js.org/plugins/profiling-plugin/ or more deeply - https://developer.chrome.com/docs/devtools/performance/nodejs

## Comment 5 — 2024-08-20T22:43:21Z — https://github.com/webpack/webpack/issues/18694#issuecomment-2299883106

After dragging the events `.json` into Chrome, it thinks for a bit then says this:

![Screenshot 2024-08-21 at 08 37 22](https://github.com/user-attachments/assets/20321466-7913-4cd3-b789-3ce9c290d326)

Not sure how to troubleshoot that.

## Comment 6 — 2024-08-21T10:02:35Z — https://github.com/webpack/webpack/issues/18694#issuecomment-2301658388

@mandykoh Can you put the file here?

## Comment 7 — 2024-08-22T02:12:45Z — https://github.com/webpack/webpack/issues/18694#issuecomment-2303543521

It's quite large, at 293 MB. Maybe I'll see if I can come up with a minimal repro instead.

## Comment 8 — 2024-08-22T17:08:29Z — https://github.com/webpack/webpack/issues/18694#issuecomment-2305248010

@mandykoh can you try https://github.com/webpack/webpack/issues/18458 

> It's quite large, at 293 MB. Maybe I'll see if I can come up with a minimal repro instead.

Feel free to upload it in any place

## Comment 9 — 2024-08-25T05:00:08Z — https://github.com/webpack/webpack/issues/18694#issuecomment-2308655862

No minimal repro just yet but I've narrowed it down to using `devtool: 'source-map'`. Without it, 5.92.0 is very comparable to 5.91.0. So it seems like the difference is in sourcemap generation.

## Comment 10 — 2024-08-25T12:08:04Z — https://github.com/webpack/webpack/issues/18694#issuecomment-2308806014

Weird, we don't have changes in source maps for these versions, maybe you update other tools too and enable source map generation?

## Comment 11 — 2024-08-25T21:22:49Z — https://github.com/webpack/webpack/issues/18694#issuecomment-2308998638

Don't think so—I can trigger the difference in build times by literally only changing the Webpack version. It may be related to general bundling format rather than specifically source maps (I'm not sure how all that is implemented internally).

Using `eval` bundling/source maps still seems to be fast, but other options (eg inline) result in the large build time difference.

## Comment 12 — 2024-08-27T14:33:14Z — https://github.com/webpack/webpack/issues/18694#issuecomment-2312742737

@mandykoh We don't have any changes for devtools - https://github.com/webpack/webpack/compare/v5.91.0...v5.92.0 (except types for typescript and they are for `eval`).

I see this `json modules 1.11 MiB` and https://github.com/webpack/webpack/issues/18458 is about JSON files, it was slow before, but now we handle more destructuring patterns.

> after hashing

https://github.com/webpack/webpack/compare/v5.91.0...v5.92.0#diff-80ac9a306b3cf98810b51158b9f9eef4ba452d8a2e5f3ea6f266e7f0df646812

please try to provide the steps to reproduce or profile file, at least please provide configuration file, otherwise we can't help you and we will need to move it to dicussions, thank you

## Comment 13 — 2024-08-28T04:09:32Z — https://github.com/webpack/webpack/issues/18694#issuecomment-2314192640

Minimal repro:

[webpack-slowness.tar.gz](https://github.com/user-attachments/files/16776152/webpack-slowness.tar.gz)

```
webpack 5.94.0 compiled successfully in 637 ms
…
webpack 5.91.0 compiled successfully in 390 ms
```

Expected: build time for 5.94.0 and 5.91.0 to be much closer.

Steps to reproduce:
```
> tar zxvf webpack-slowness.tar.gz
> cd webpack-slowness
> npm install
> npm run build

…

> npm install --save-dev webpack@5.91.0
> npm run build
```

If your system runs too fast to show a difference, add more dummy code to `src/index.js`.

When `{ devtool: 'source-map' }` is changed to `{ devtool: 'eval' }` in `webpack.config.js`:

```
webpack 5.94.0 compiled successfully in 367 ms
…
webpack 5.91.0 compiled successfully in 340 ms
```

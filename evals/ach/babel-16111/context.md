# [Bug]: Babel removes parenthesis at place where are required.

Source: https://github.com/babel/babel/issues/16111 (opened 2023-11-20T10:33:28Z). Everything below is copied verbatim from the thread, up to 2023-11-24T11:09:19Z (exclusive).

## Issue body

### 💻

- [ ] Would you like to work on a fix?

### How are you using Babel?

Programmatic API (`babel.transform`, `babel.parse`)

### Input code

```js
import something from 'something';

export function myfunction(bool) {
    return /** @type {SomeType} */ (
        bool ? something.a() : something.b()
    )
}
```

### Configuration file name

_No response_

### Configuration

_No response_

### Current and expected behavior

```js
const something = require('something');

exports.myfunction = myfunction;

function myfunction(bool) {
    return; /** @type {SomeType} */ 
        bool ? something.a() : something.b()
}
```

### Environment

  System:
    OS: Windows 11 10.0.22621
  Binaries:
    Node: 18.6.0 - C:\Program Files\nodejs\node.EXE
    npm: 8.15.0 - C:\Program Files\nodejs\npm.CMD
  npmPackages:
    @babel/cli: ^7.23.0 => 7.23.0 
    @babel/core: ^7.23.2 => 7.23.2 
    @babel/plugin-transform-modules-commonjs: ^7.23.3 => 7.23.3 
    @babel/preset-env: ^7.23.3 => 7.23.3 
    @babel/traverse: ^7.23.3 => 7.23.3 
    eslint: ^8.53.0 => 8.53.0 
    jest: ^29.7.0 => 29.7.0 

### Possible solution

_No response_

### Additional context

The issue happens when there is `/** @type {SomeType} */` in return statement, or in assigment. Causing either in invalid return, or even if code itself works, in output files, TypeScript throws error because of invalid types (as without parenthesis it doesn't apply type cast on whole expression).

### reproduction in comment below:
https://github.com/babel/babel/issues/16111#issuecomment-1825331645

## Comment 1 — 2023-11-20T10:33:46Z — https://github.com/babel/babel/issues/16111#issuecomment-1818785113

Hey @GabrielGorta! We really appreciate you taking the time to report an issue. The collaborators on this project attempt to help as many people as possible, but we're a limited number of volunteers, so it's possible this won't be addressed swiftly.

If you need any help, or just have general Babel or JavaScript questions, we have a vibrant [Slack community](https://babeljs.slack.com) that typically always has someone willing to help. You can sign-up [here](https://slack.babeljs.io/) for an invite.

## Comment 2 — 2023-11-20T11:01:18Z — https://github.com/babel/babel/issues/16111#issuecomment-1818830377

I'm releasing a patch right now that might fix this issue

## Comment 3 — 2023-11-20T11:02:03Z — https://github.com/babel/babel/issues/16111#issuecomment-1818831632

https://github.com/babel/babel/pull/16104

## Comment 4 — 2023-11-20T11:07:43Z — https://github.com/babel/babel/issues/16111#issuecomment-1818840949

I'm worried this PR might not be helpful.
Also can you provide a way to reproduce it? I can't reproduce it in repl.

[repl](https://babeljs.io/repl#?browsers=defaults%2C%20not%20ie%2011%2C%20not%20ie_mob%2011&build=&builtIns=false&corejs=3.21&spec=false&loose=false&code_lz=JYWwDg9gTgLgBAZwiApjAFsAdgczgMymTgHIlUNscSBuAKDpQA9JYCBXLAYxmAizggAnvk48-WABQAjCBAA2ASjgBvOnA1woadlAEB6AFSG4AARhCwKVQGVkKACqWUAXziH9cSes2_ZCuAB-RHtKXAA6AENJZQAuEIpMCOkYnw1FOhcgA&debug=false&forceAllTransforms=false&modules=false&shippedProposals=false&circleciRepo=&evaluate=true&fileSize=false&timeTravel=true&sourceType=module&lineWrap=false&presets=&prettier=false&targets=&version=7.23.3&externalPlugins=%40babel%2Fplugin-transform-modules-commonjs%407.23.3&assumptions=%7B%7D
)

## Comment 5 — 2023-11-20T11:13:51Z — https://github.com/babel/babel/issues/16111#issuecomment-1818850613

Checking tests in PR #16104 and it really seems it will fix the issue.

## Comment 6 — 2023-11-20T11:15:50Z — https://github.com/babel/babel/issues/16111#issuecomment-1818853574

That test isn't actually what's being fixed, but I'm concerned it's a regression.

Sorry for not stating this in the PR before.

## Comment 7 — 2023-11-20T13:57:54Z — https://github.com/babel/babel/issues/16111#issuecomment-1819113086

Isn't this because `createParenthesizedExpressions` is `false` by default (for whatever reason, AST vs. CST story)?

I wanted to test this in REPL, but I can't find a way to set `{createParenthesizedExpressions: true}`. Is there any way to set `parse` options in REPL?

## Comment 8 — 2023-11-20T14:03:33Z — https://github.com/babel/babel/issues/16111#issuecomment-1819122200

> Isn't this because `createParenthesizedExpressions` is `false` by default (for whatever reason, AST vs. CST story)?
> 
> I wanted to test this in REPL, but I can't find a way to set `{createParenthesizedExpressions: true}`. Is there any way to set `parse` options in REPL?

No, even this is unexpected when `creatingParenthesizedExpressions: false`. This is different in AST.

> I wanted to test this in REPL, but I can't find a way to set {createParenthesizedExpressions: true}. Is there any way to set parse options in REPL?

Unfortunately there is currently no easy way.

## Comment 9 — 2023-11-20T15:28:00Z — https://github.com/babel/babel/issues/16111#issuecomment-1819284539

> Unfortunately there is currently no easy way.

Too bad, I would also like a "Show AST" option to quickly judge what's going on.

> Checking tests in PR #16104 and it really seems it will fix the issue.

Try a single-line type cast comment, it doesn't work: [REPL](https://babeljs.io/repl/build/55832/#?browsers=defaults%2C%20not%20ie%2011%2C%20not%20ie_mob%2011&build=&builtIns=false&corejs=3.21&spec=false&loose=false&code_lz=GYVwdgxgLglg9mABFApgZygCgEZzgG0QF5FgBDfNFASkQG8AoRRAJxShBaQHoAqXxAAEoATwAOKemBABbbChYBfRL26IceQgH5EARkQAuRACZqAbgaKgA&debug=false&forceAllTransforms=false&modules=false&shippedProposals=false&circleciRepo=&evaluate=true&fileSize=false&timeTravel=false&sourceType=module&lineWrap=false&presets=&prettier=false&targets=&version=7.23.3%2Bpr.16104&externalPlugins=&assumptions=%7B%7D)

Output:

```js
function test(bool = false) {
  return /** @type {number} */bool ? 1 : 2;
}
```

## Comment 10 — 2023-11-20T15:31:38Z — https://github.com/babel/babel/issues/16111#issuecomment-1819291386

You can view them via `astexplorer`. 
https://astexplorer.net/#/gist/c8fa290417825f5efb7f858da5be9f14/28b66f5d63d27c90887e83d09ab237b9d9aa34e1

## Comment 11 — 2023-11-20T15:34:59Z — https://github.com/babel/babel/issues/16111#issuecomment-1819297438

@liuxingbaoyu Thank you, I mean integrated into the PR build, because some plugins or options could manipulate the AST (e.g. `createParenthesizedExpressions`)

## Comment 12 — 2023-11-20T15:39:04Z — https://github.com/babel/babel/issues/16111#issuecomment-1819305177

To be honest, I even doubt whether the plugins have good support for such an option. :)
I personally think that such an AST is more suitable for scenarios where only parser/generator are used.

## Comment 13 — 2023-11-23T09:41:54Z — https://github.com/babel/babel/issues/16111#issuecomment-1824077895

Hi @GabrielGorta! This issue is missing some important information we'll need to be able to reproduce this issue.

Please understand that we receive a high volume of issues, and there are only a limited number of volunteers that help maintain this project. The easier it is for us to decipher an issue with the info provided, the more likely it is that we'll be able to help.

Please make sure you have the following information documented in this ticket:
1. Your Babel configuration (typically from `.babelrc` or `babel.config.js`)
2. The current (incorrect) behavior you're seeing
3. The behavior you expect
4. A [short, self-contained example](http://sscce.org/)

Please provide either a link to the problem via the [`repl`](https://babeljs.io/repl/), or if the `repl` is insufficient, a new and minimal repository with instructions on how to build/replicate the issue.

## Comment 14 — 2023-11-24T08:51:35Z — https://github.com/babel/babel/issues/16111#issuecomment-1825331645

This appears to be cause of https://github.com/openlayers/openlayers/issues/15358. A reproduction can be found at https://github.com/bjornharrtell/ol-issue-15358.

## Comment 15 — 2023-11-24T09:04:00Z — https://github.com/babel/babel/issues/16111#issuecomment-1825348418

> This appears to be cause of https://github.com/openlayers/openlayers/issues/15358. A reproduction can be found at https://github.com/bjornharrtell/ol-issue-15358.

Looks like this is a regression in `@babel/parser`. Downgrading to `@babel/parser@7.19.0` (by manually editing the lockfile) makes the problem go away:
```diff
diff --git a/package-lock.json b/package-lock.json
index c84d63d..3f3903c 100644
--- a/package-lock.json
+++ b/package-lock.json
@@ -115,7 +115,7 @@
         "@babel/helper-compilation-targets": "^7.22.15",
         "@babel/helper-module-transforms": "^7.23.3",
         "@babel/helpers": "^7.23.2",
-        "@babel/parser": "^7.23.3",
+        "@babel/parser": "^7.19.0",
         "@babel/template": "^7.22.15",
         "@babel/traverse": "^7.23.3",
         "@babel/types": "^7.23.3",
@@ -500,7 +500,7 @@
       }
     },
     "node_modules/@babel/parser": {
-      "version": "7.23.4",
+      "version": "7.19.0",
       "resolved": "https://registry.npmjs.org/@babel/parser/-/parser-7.23.4.tgz",
       "integrity": "sha512-vf3Xna6UEprW+7t6EtOmFpHNAuxw3xqPZghy+brsnusscJRW5BMUzzHZc5ICjULee81WeUV2jjakG09MDglJXQ==",
       "dev": true,
@@ -1849,7 +1849,7 @@
       "dev": true,
       "dependencies": {
         "@babel/code-frame": "^7.22.13",
-        "@babel/parser": "^7.22.15",
+        "@babel/parser": "^7.19.0",
         "@babel/types": "^7.22.15"
       },
       "engines": {
@@ -1868,7 +1868,7 @@
         "@babel/helper-function-name": "^7.23.0",
         "@babel/helper-hoist-variables": "^7.22.5",
         "@babel/helper-split-export-declaration": "^7.22.6",
-        "@babel/parser": "^7.23.4",
+        "@babel/parser": "^7.19.0",
         "@babel/types": "^7.23.4",
         "debug": "^4.1.0",
         "globals": "^11.1.0"
```

## Comment 16 — 2023-11-24T10:54:27Z — https://github.com/babel/babel/issues/16111#issuecomment-1825496629

@bjornharrtell

Amazing job! I've just donwgraded the `@babel/parser` and now it works correctly at least in runtime (e.g. return statement, still type casts are lost). It's exactly same issue. Thank you @ahocevar too, for finding solution.

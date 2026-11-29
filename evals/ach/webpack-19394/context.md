# Regression on v5.99.0, [something] not defined

Source: https://github.com/webpack/webpack/issues/19394 (opened 2025-04-07T18:04:47Z). Everything below is copied verbatim from the thread, up to 2025-04-07T18:27:34Z (exclusive).

## Issue body

<!-- Please don't delete this template because we'll close your issue -->
<!-- Before creating an issue please make sure you are using the latest version of webpack. -->

# Bug report

<!-- Please ask questions on StackOverflow or the GitHub Discussions. -->
<!-- https://github.com/webpack/webpack/discussions -->
<!-- https://stackoverflow.com/questions/ask?tags=webpack -->
<!-- Issues which contain questions or support requests will be closed. -->

**What is the current behavior?**

Webpack builds the artefact just fine. When running the app, there is a reference error, which prevents the app from running.

I've verified version 5.99.0 is affected by downgrading to 5.98.0, on which the app works as expected. The same behaviour is observed in a production and development build (including the hot-reload setup).

![Image](https://github.com/user-attachments/assets/ed495f05-38bf-49c8-b3f3-7b3346be554e)

**If the current behavior is a bug, please provide the steps to reproduce.**

Reporting this as soon as confirmed, but root cause is not detected just yet. Not enough time (yet) to provide a minimal reproduction.

<!-- A great way to do this is to provide your configuration via a GitHub repository -->
<!-- The most helpful is a minimal reproduction with instructions on how to reproduce -->
<!-- Repositories with too many files or large `webpack.config.js` files are not suitable -->
<!-- Please only add small code snippets directly into this issue -->
<!-- https://gist.github.com is a good place for longer code snippets -->
<!-- If your issue is caused by a plugin or loader, please create an issue on the loader/plugin repository instead -->

**What is the expected behavior?**

<!-- "It should work" is not a helpful explanation -->
<!-- Explain exactly how it should behave -->

**Other relevant information:**
webpack version:  5.99.0
Node.js version: v22.14.0
Operating System: MacOS and Ubuntu
Additional tools: n/a

## Comment 1 — 2025-04-07T18:08:34Z — https://github.com/webpack/webpack/issues/19394#issuecomment-2784165886

@frankdejonge I was just investigating the same issue in my app and came to the same conclusion - you beat me to the issue report!

## Comment 2 — 2025-04-07T18:15:31Z — https://github.com/webpack/webpack/issues/19394#issuecomment-2784182692

@sgilberg Please create a reproducible test repository, there were many changes, it is difficult to track down where the problem is

## Comment 3 — 2025-04-07T18:16:43Z — https://github.com/webpack/webpack/issues/19394#issuecomment-2784185242

@frankdejonge Just for configuration it is only for `production` mode? Because screenshot like you done minification

## Comment 4 — 2025-04-07T18:24:16Z — https://github.com/webpack/webpack/issues/19394#issuecomment-2784201092

@alexander-akait it's in dev and prod mode, I'll to make something that reproduces it. It's a pretty sizeable app though, so will be hard to pin down what's causing this.

## Comment 5 — 2025-04-07T18:27:02Z — https://github.com/webpack/webpack/issues/19394#issuecomment-2784206761

@sgilberg are you using any tanstack components by any chance?

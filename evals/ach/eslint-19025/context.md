# Bug: Performance Regression in ESLint 9.12.0

Source: https://github.com/eslint/eslint/issues/19025 (opened 2024-10-17T14:17:07Z). Everything below is copied verbatim from the thread, up to 2024-10-22T18:16:47Z (exclusive).

## Issue body

### Environment

Node version: v20.17.0
npm version: yarn v1.22.22
Local ESLint version: v9.12.0
Global ESLint version: -
Operating System: Ubuntu 22.04



### What parser are you using?

Default (Espree)

### What did you do?

The whole configuration cannot be shared. ESLint is run with the recommended preset and the following plugins:
- "eslint-plugin-css-modules": "^2.12.0"
- "eslint-plugin-import": "^2.31.0",
-  "eslint-plugin-jasmine": "^4.2.2",
-  "eslint-plugin-jest": "^28.8.3",
-  "eslint-plugin-jsx-a11y": "^6.10.0",
-  "eslint-plugin-promise": "^7.1.0",
-  "eslint-plugin-qunit": "^8.1.2",
-  "eslint-plugin-react": "^7.37.1",
-  "eslint-plugin-react-hooks": "^4.6.2",
-  "eslint-plugin-rxjs": "^5.0.3",
-  "eslint-plugin-storybook": "^0.9.0",
-  "eslint-plugin-testing-library": "^6.3.0",



### What did you expect to happen?

Performance remains the same when upgrading ESLint from v9.11.1 to v9.12.0

### What actually happened?

We noticed a significant (+20-30%) performance degradation upgrading ESLint from v9.11.1 to v9.12.0. For our large-scale project (~7M LOC), there's an increase in execution time of about 5-6 min:

![Image](https://github.com/user-attachments/assets/8f06913c-4416-4276-97e6-36cebf92d10f)

### Link to Minimal Reproducible Example

Not available

### Participation

- [ ] I am willing to submit a pull request for this issue.

### Additional comments

A preliminary analysis of the rules execution time hasn't revealed specific rules that could lead to such degradation. Instead, all rules on average work slower, which ultimately leads to an overall increase in execution time.

## Comment 1 — 2024-10-17T15:16:28Z — https://github.com/eslint/eslint/issues/19025#issuecomment-2419835331

It's somewhat hard to reproduce, sharing the results I'm getting for this repository. 
|  v9.11.1 | v9.12.0   |
|---|---|
|  ![Image](https://github.com/user-attachments/assets/2c99fc7d-0c79-4bfc-a78a-7f6ac7a988cb) |  ![Image](https://github.com/user-attachments/assets/c9ae3023-0e82-411c-87d1-b785f451beb3) |

@sergei-startsev Can you to share a stackblitz link for minimal reproduction? Maybe just a basic project with an ESLint config setup with all those plugins?

## Comment 2 — 2024-10-17T15:43:24Z — https://github.com/eslint/eslint/issues/19025#issuecomment-2419898891

I suspect https://github.com/eslint/eslint/pull/18742 might be the culprit. However, I see that `npx eslint --flag unstable_config_lookup_from_file .` is relatively faster

 ![Image](https://github.com/user-attachments/assets/a296f629-8ee4-4d98-a120-5774b64b7413)


@sergei-startsev Can you once try running `npx eslint --flag unstable_config_lookup_from_file .` in your project and see if it's still slower?

## Comment 3 — 2024-10-17T16:58:05Z — https://github.com/eslint/eslint/issues/19025#issuecomment-2420050794

> I suspect [#18742](https://github.com/eslint/eslint/pull/18742) might be the culprit. However, I see that `npx eslint --flag unstable_config_lookup_from_file .` is relatively faster
> [@sergei-startsev](https://github.com/sergei-startsev) Can you once try running `npx eslint --flag unstable_config_lookup_from_file .` in your project and see if it's still slower?

@snitin315 At first glance, it appears that the time has gone back to the results of v9.11.1 with `unstable_config_lookup_from_file` flag. I'll continue monitoring to rule out statistical deviations and will inform you of the results. Thanks!

## Comment 4 — 2024-10-18T15:14:39Z — https://github.com/eslint/eslint/issues/19025#issuecomment-2422706135

@snitin315 I can confirm that the linting time is back to normal with `unstable_config_lookup_from_file` flag:

![Image](https://github.com/user-attachments/assets/6191404a-b688-4b24-bad8-9dfe6acb63f1)

@nzakas / @mdjermanovic any ideas on how adding the new config loader could cause performance degradation of the current loader?

## Comment 5 — 2024-10-18T15:32:23Z — https://github.com/eslint/eslint/issues/19025#issuecomment-2422740463

@sergei-startsev No clue. I also can't imagine why the unstable approach would be any faster considering that it does more file system lookups than the current stable approach. 

A couple of followups:

1. How many files do you have in your repo?
2. How are you producing the graph that you're posting? Having repro steps for that would help a lot.
3. Can you verify that you're using the same version of `eslint-plugin-import` in both cases?

## Comment 6 — 2024-10-18T16:50:20Z — https://github.com/eslint/eslint/issues/19025#issuecomment-2422872805

1. \>30K files. The nesting depth is quite large.
2. We use an internal pipeline monitoring system. Simple ways to reproduce the problem haven't been successful. I guess that in order to reproduce the issue, you need to have a relatively large number of deeply nested files.
3. Yes, the same `eslint-plugin-import` version is specified in the lock file.

## Comment 7 — 2024-10-22T15:19:09Z — https://github.com/eslint/eslint/issues/19025#issuecomment-2429576407

@sergei-startsev how did you generate the graphs that you're showing?

## Comment 8 — 2024-10-22T16:06:13Z — https://github.com/eslint/eslint/issues/19025#issuecomment-2429689826

> [@sergei-startsev](https://github.com/sergei-startsev) how did you generate the graphs that you're showing?

It's based on the collected GH job performance metrics.

# [Bug]: "Runner is not a constructor" when using nested relative path and Yarn

Source: https://github.com/jestjs/jest/issues/15712 (opened 2025-06-30T19:38:22Z). Everything below is copied verbatim from the thread, up to 2025-07-01T10:09:34Z (exclusive).

## Issue body

### Version

30.0.3

### Steps to reproduce

1. Clone https://github.com/G-Rath/jest-runner-bug
2. Run `yarn install`
3. `cd` into `foo/bar/dip`
4. Run `npx jest`

Alternatively, see the CI: https://github.com/G-Rath/jest-runner-bug/blob/main/.github/workflows/ci.yml & https://github.com/G-Rath/jest-runner-bug/actions/runs/15981985791/job/45078225921

### Expected behavior

Jest to be happy

### Actual behavior

Jest errors about "Runner is not a constructor"

### Additional context

This was found via https://github.com/jest-community/jest-runner-eslint/pull/291 where I've already done some digging, and spoken to @JounQin about - originally we were not sure if this is actually something Jest officially supports, but now that I know it only seems to happen on Yarn and when nested more than two directories I think it's clearly a bug.

The issue seems to lie with `jest-resolve` and/or `unrs-resolver` - see [this comment for the work I've done so far](https://github.com/jest-community/jest-runner-eslint/pull/291#issuecomment-3014503780)

### Environment

```shell
System:
    OS: Linux 6.6 Ubuntu 22.04.5 LTS 22.04.5 LTS (Jammy Jellyfish)
    CPU: (20) x64 13th Gen Intel(R) Core(TM) i7-13700H
  Binaries:
    Node: 20.19.0 - ~/.nodenv/versions/20.19.0/bin/node
    Yarn: 1.22.22 - ~/.nodenv/versions/20.19.0/bin/yarn
    npm: 10.8.2 - ~/.nodenv/versions/20.19.0/bin/npm
```

## Comment 1 — 2025-06-30T19:41:15Z — https://github.com/jestjs/jest/issues/15712#issuecomment-3020480196

Note that @ljharb considers this a blocker to release Jest v30 support for `jest-runner-eslint`

## Comment 2 — 2025-06-30T20:12:33Z — https://github.com/jestjs/jest/issues/15712#issuecomment-3020553025

Technically I don't think it's a _blocker_ but it'd be nice to not have to work around this bug forever :-)

## Comment 3 — 2025-07-01T06:32:21Z — https://github.com/jestjs/jest/issues/15712#issuecomment-3022048279

I agree with Jordan, fwiw (as in - this is a bug that should be fixed, not worked around downstream)

## Comment 4 — 2025-07-01T06:42:21Z — https://github.com/jestjs/jest/issues/15712#issuecomment-3022090981

To be clear, this bug only affects the test suite for `jest-runner-eslint`, it does not impact using the runner with Jest v30 downstream.

I agree that it would be good to get it resolved in Jest but I don't think it should block the actual release of Jest v30 support in the meantime

## Comment 5 — 2025-07-01T06:44:45Z — https://github.com/jestjs/jest/issues/15712#issuecomment-3022098051

I'll take a look soon later.

## Comment 6 — 2025-07-01T09:24:51Z — https://github.com/jestjs/jest/issues/15712#issuecomment-3022939123

<img width="927" alt="Image" src="https://github.com/user-attachments/assets/f0860b5e-386e-4495-bc2a-97e7e18cd24e" />

<img width="1031" alt="Image" src="https://github.com/user-attachments/assets/fc434bdf-ea4c-40ef-a123-42aa8f2d27a1" />

@G-Rath I have no idea with what's happening, `yarn jest` works, `npx jest` doesn't work, the `path` are different between them: `jest-runner-./` vs `jest-runner-../../../`.

I even don't where `../../../` is generated with `npx`.

---

<img width="1012" alt="Image" src="https://github.com/user-attachments/assets/80d5239f-fc0c-47ab-a67c-515f67c67fe4" />

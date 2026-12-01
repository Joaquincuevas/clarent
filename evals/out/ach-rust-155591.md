# ACH: [1.94+] Build error on windows-gnu when absolute path includes whitespace (dlltool import library creation fails)

**Question:** Why does rustc 1.94+ on x86_64-pc-windows-gnu fail to create import libraries with dlltool when the project's absolute path contains a space, when 1.93 built the same project fine?

## Conclusion

- Tie: several hypotheses share the lowest inconsistency score.
- Leader(s): H1, H5 (margin over the next: 10)
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** Since 1.94 the dlltool temp files (.def, .lib, --temp-prefix) are placed in the build directory (target/debug/deps/rustcXXXX) instead of the system TEMP directory, so a space in the project path now reaches dlltool and breaks it (PR #150311). | 0 | alive | — |
| 1 | **H5** The user's TEMP/TMP path has no spaces, so 1.93 worked because temp files lived there; the regression is purely the move away from TEMP and not a rustc quoting bug (a narrower variant of H1 that excludes H2). | 0 | alive | — |
| 2 | **H2** The --temp-prefix argument (or other path arguments) is passed to dlltool without correct quoting/escaping, so dlltool or its child 'as' splits the path at the space; the quoting bug lies in how rustc builds the command line for dlltool. | 10 | refuted | E8, E6 |
| 2 | **H3** dlltool/as in MinGW (Brecht Sanders build) internally re-invokes the assembler through a shell/command line without quoting the temp prefix, so it cannot handle spaces regardless of how rustc quotes; rustc only newly exposes this by using a path with spaces. | 10 | refuted | E2, E4 |
| 2 | **H4** Rust 1.94+ picks up a different dlltool.exe (different PATH resolution or default name) than 1.93, and that one mishandles spaces. | 10 | refuted | E7, E4 |
| 3 | **H6** Something else (e.g. a change in the Rust std Command argument quoting on Windows, a getrandom/windows-sys raw-dylib change, or an environment-specific problem). | 15 | catch-all | E3, E7 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 | H6 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|:-:|
| **E1** Error output shows dlltool invoked with unquoted-looking paths containing 'Code Workspace'; the assembler then reports it cannot open 'Workspace\rs_test\target\debug\deps\rustcuRynkC\bcryptprimitives.dllh.o' and 'C:\Users\NAME\Desktop\Code:' as separate files, i.e. the path is split at the space inside the as invocation. The temp dir is under target/debug/deps. _(https://github.com/rust-lang/rust/issues/155591)_ | 9 | C | C | C | N | C | N |
| **E2** Same project builds fine on rustc 1.93 and fails on 1.94.1 (reporter's claim, same MinGW install). _(https://github.com/rust-lang/rust/issues/155591)_ | 6 | C | C | I | C | C | N |
| **E3** Reporter verified the problem disappears when all whitespace is removed from the project path. _(https://github.com/rust-lang/rust/issues/155591#issuecomment-4288705394)_ | 9 | C | C | C | N | C | I |
| **E4** Reporter states the occurrence depends only on the rustc version, not the mingw version. _(https://github.com/rust-lang/rust/issues/155591#issuecomment-4288705394)_ | 4 | C | C | I | I | C | N |
| **E5** The same getrandom project does not fail on Linux with rustc 1.95.0 and a path containing spaces (/home/.../test rust issue/reproduce); note this is a different target and does not use dlltool. _(https://github.com/rust-lang/rust/issues/155591#issuecomment-4288567905)_ | 3 | N | N | N | N | N | N |
| **E6** A rustc maintainer reports that the last change to the relevant archive.rs code was in 1.93 and does not seem related to the failure. _(https://github.com/rust-lang/rust/issues/155591#issuecomment-4328733022)_ | 4 | N | I | N | C | N | C |
| **E7** A maintainer says the symptom matches PR #150311 (dlltool temp files moved from the temp directory to the build directory) and that quoting paths given to dlltool should suffice. _(https://github.com/rust-lang/rust/issues/155591#issuecomment-4330121759)_ | 6 | CC | C | N | I | C | I |
| **E8** A maintainer notes that rustc uses the Command API, which already quotes arguments containing spaces on Windows, so paths should already be quoted; force_quotes would only matter for glob characters. _(https://github.com/rust-lang/rust/issues/155591#issuecomment-4330483456)_ | 6 | C | I | CC | N | C | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E3 | diagnostic | 1 | 9 |
| E2 | diagnostic | 1 | 6 |
| E7 | diagnostic | 1 | 6 |
| E8 | diagnostic | 1 | 6 |
| E4 | diagnostic | 1 | 4 |
| E6 | diagnostic | 1 | 4 |
| E1 | supports-only | 0 | 0 |
| E5 | non-diagnostic | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E5. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- No single evidence item changes the leader.

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T2** Proposed: check whether the reporter's TEMP/TMP path contains spaces; if it does, 1.93 should also have failed, which would contradict H5 and the premise that the temp dir avoided spaces. | 3.0 | — | H1, H5 |

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._

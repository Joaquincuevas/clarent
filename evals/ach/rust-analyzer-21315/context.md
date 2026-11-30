# Type inference fails with braces in const generics

Source: https://github.com/rust-lang/rust-analyzer/issues/21315 (opened 2025-12-21T12:38:04Z). Everything below is copied verbatim from the thread, up to 2026-01-20T04:14:56Z (exclusive).

## Issue body

<!--
Troubleshooting guide: https://rust-analyzer.github.io/book/troubleshooting.html
Forum for questions: https://users.rust-lang.org/c/ide/14

Before submitting, please make sure that you're not running into one of these known issues:

 1. on-the-fly diagnostics are mostly unimplemented (`cargo check` diagnostics will be shown when saving a file): #3107

Otherwise please try to provide information which will help us to fix the issue faster. Minimal reproducible examples with few dependencies are especially lovely <3.
-->

**rust-analyzer version**: (eg. output of "rust-analyzer: Show RA Version" command, accessible in VSCode via <kbd>Ctrl/⌘</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd>)

`0.3.2719-standalone (87cf6631c6 2025-12-14)`

**rustc version**: (eg. output of `rustc -V`) 

`rustc 1.92.0 (ded5c06cf 2025-12-08)`

**editor or extension**: (eg. VSCode, Vim, Emacs, etc. For VSCode users, specify your extension version; for users of other editors, provide the distribution if applicable) 

`VScode`

**relevant settings**: (eg. client settings, or environment variables like `CARGO`, `RUSTC`, `RUSTUP_HOME` or `CARGO_HOME`)

**repository link (if public, optional)**: (eg. [rust-analyzer](https://github.com/rust-lang/rust-analyzer))

`https://github.com/araraloren/example`

**code snippet to reproduce**:

`https://github.com/araraloren/example/blob/main/src/main.rs`

```rust
// add your code here
// trait definition 
    fn at_least<const M: usize>(self) -> Between<M, { usize::MAX }, C, Self> {
        self.between::<M, { usize::MAX }>()
    }

    fn at_most<const N: usize>(self) -> Between<0, N, C, Self> {
        self.between::<0, N>()
    }
// code
    let num = '9'.at_least::<1>();
    let ver = num.sep_once(".", num); // type inference failure

    let mut ctx = CharsCtx::new("");

    ctx.ctor(&ver)?;

    let num = '9'.at_most::<1>();
    let ver = num.sep_once(".", num); // okay

```

<img width="1482" height="1288" alt="Image" src="https://github.com/user-attachments/assets/547e7a20-c70c-4a88-998e-2653c9ca1d72" />

## Comment 1 — 2025-12-21T12:50:37Z — https://github.com/rust-lang/rust-analyzer/issues/21315#issuecomment-3678768494

This is the same issue as https://github.com/rust-lang/rust-analyzer/issues/21162: somehow, the presence of the unevalutated const prevents method resolution from picking the method.

However I will close that one as a duplicate of this, and not the opposite, because this one has a nicer MRE (thank you for that!)

## Comment 2 — 2025-12-23T05:30:48Z — https://github.com/rust-lang/rust-analyzer/issues/21315#issuecomment-3685169664

Can I take a stab at this if you're not working on this? (I want to go over the const lowering as well)

## Comment 3 — 2025-12-23T15:44:07Z — https://github.com/rust-lang/rust-analyzer/issues/21315#issuecomment-3687088741

I'm not working on this currently, so feel free.

## Comment 4 — 2025-12-23T20:54:30Z — https://github.com/rust-lang/rust-analyzer/issues/21315#issuecomment-3687937834

@dfireBird Also note that there are two separate things: making us to be able to infer & compute this constant, which is part of the larger work of unifying `TyLoweringContext` and `InferenceContext`, and figuring out why when the constant is not inferred we can't resolve the method.

# artifact-dir was not locked crash since nightly-2025-11-21

Source: https://github.com/rust-lang/cargo/issues/16297 (opened 2025-11-25T10:33:04Z). Everything below is copied verbatim from the thread, up to 2025-11-25T14:02:12Z (exclusive).

## Issue body

### Problem

While checking my workspace, cargo crashes immediately:

```
thread 'main' (107096802) panicked at src/tools/cargo/src/cargo/core/compiler/build_runner/compilation_files.rs:467:18:
artifact-dir was not locked
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

This is also causing rust-analyzer to crash on launch in VS Code.

`cargo build` and `cargo run` appear to be unaffected, as is `cargo check` (without --workspace).

### Steps

```sh
$ cargo clean
$ VERSION=2025-11-20; rustup install nightly-$VERSION && rustup override set nightly-$VERSION
$ cargo check --workspace
   Compiling serde_derive v1.0.228
   Compiling bytemuck_derive v1.10.2
   Compiling thiserror-impl v2.0.17
   Compiling derive_more-impl v2.0.1
   Compiling variadics_please v1.1.
...

$ cargo clean
$ VERSION=2025-11-21; rustup install nightly-$VERSION && rustup override set nightly-$VERSION
$ cargo check --workspace

thread 'main' (107096802) panicked at src/tools/cargo/src/cargo/core/compiler/build_runner/compilation_files.rs:467:18:
artifact-dir was not locked
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

### Possible Solution(s)

Downgrade to nightly-2025-11-20 or earlier.

### Notes

_No response_

### Version

```text
cargo 1.93.0-nightly (5c0343317 2025-11-18)
release: 1.93.0-nightly
commit-hash: 5c0343317ce45d2ec17ecf41eaa473a02d73e29c
commit-date: 2025-11-18
host: aarch64-apple-darwin
libgit2: 1.9.1 (sys:0.20.2 vendored)
libcurl: 8.7.1 (sys:0.4.83+curl-8.15.0 system ssl:(SecureTransport) LibreSSL/3.3.6)
ssl: OpenSSL 3.5.4 30 Sep 2025
os: Mac OS 26.1.0 [64-bit]
```

## Comment 1 — 2025-11-25T10:44:42Z — https://github.com/rust-lang/cargo/issues/16297#issuecomment-3574990357

This might be related to my complex workspace setup, in which I am using the codegen-backend unstable feature for cranelift and have per-package overrides for it since not all my workspace packages are compatible with cranelift (due to https://github.com/rust-lang/rustc_codegen_cranelift/issues/1588)

## Comment 2 — 2025-11-25T13:21:58Z — https://github.com/rust-lang/cargo/issues/16297#issuecomment-3575635292

CC @ranger-ross

## Comment 3 — 2025-11-25T13:25:14Z — https://github.com/rust-lang/cargo/issues/16297#issuecomment-3575651415

Do you have a public repo to run these reproduction steps on?

Can you re-run with backtraces enabled? The location of the panic is a fairly generic one
https://github.com/rust-lang/cargo/blob/b0896a0c330009034ac8b403c4fa35c23e167337/src/cargo/core/compiler/build_runner/compilation_files.rs#L467

## Comment 4 — 2025-11-25T13:39:49Z — https://github.com/rust-lang/cargo/issues/16297#issuecomment-3575718038

Interesting, looking in the function where the panic is, a few lines above we return if the build is a `check` build

https://github.com/rust-lang/cargo/blob/b0896a0c330009034ac8b403c4fa35c23e167337/src/cargo/core/compiler/build_runner/compilation_files.rs#L427-L430

So there is probably something about the workspace in question that calls `uplift_to` with `CompileMode::Build` even though `cargo check` was ran

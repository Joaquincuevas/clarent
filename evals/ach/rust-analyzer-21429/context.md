# `E0308` false positive regression

Source: https://github.com/rust-lang/rust-analyzer/issues/21429 (opened 2026-01-09T08:39:22Z). Everything below is copied verbatim from the thread, up to 2026-01-09T09:39:08Z (exclusive).

## Issue body

Basically, since a recent version (0.3.2735-standalone ) there was a regression in which Rust Analyzer started to raise `EO308` errors on all `borrow` types, raising false positive errors such as the following in [`sql-traits`](https://github.com/earth-metabolome-initiative/sql-traits). There are a few much older closed issues from 2023/2024 describing the same issue, so I believe this is a regression. These issues are of course not present in `cargo check`, in either stable or nightly.

```rust
expected &<&'db <<Self as TableLike>::DB as DatabaseLike>::CheckConstraint as CheckConstraintLike>::DB, found &'db <Self as TableLike>::DB
expected &<<&<<Self as ColumnLike>::DB as DatabaseLike>::CheckConstraint as CheckConstraintLike>::DB as DatabaseLike>::Column, found &<<Self as ColumnLike>::DB as DatabaseLike>::Column
```

**most recent tested versions that work**:

* 0.3.2711-standalone [~/.vscode-server/extensions/rust-lang.rust-analyzer-0.3.2711-linux-x64/server/rust-analyzer] - 1 month ago
* 0.3.2719-standalone [~/.vscode-server/extensions/rust-lang.rust-analyzer-0.3.2719-linux-x64/server/rust-analyzer] - 3 weeks ago
* 0.3.2727-standalone [~/.vscode-server/extensions/rust-lang.rust-analyzer-0.3.2727-linux-x64/server/rust-analyzer] - 2 weeks ago

**broken rust-analyzer versions**:

* 0.3.2735-standalone [~/.vscode-server/extensions/rust-lang.rust-analyzer-0.3.2735-linux-x64/server/rust-analyzer] - 1 week ago
* 0.3.2743-standalone [~/.vscode-server/extensions/rust-lang.rust-analyzer-0.3.2743-linux-x64/server/rust-analyzer] - 4 days ago
* 0.4.2747-standalone [~/.vscode-server/extensions/rust-lang.rust-analyzer-0.4.2747-linux-x64/server/rust-analyzer] - pre-release version

**rustc version**: rustc 1.92.0 (ded5c06cf 2025-12-08)

**editor or extension**: VSCode

**relevant settings**: unsure whether there are any relevant settings in this context

**repository link (if public, optional)**: the repository present this issue is [sql-traits](https://github.com/earth-metabolome-initiative/sql-traits)

## Comment 1 — 2026-01-09T09:19:39Z — https://github.com/rust-lang/rust-analyzer/issues/21429#issuecomment-3728015581

Do you have experimental diagnostics enabled? If not, that's not a regression, we just enabled the diagnostic by default.

## Comment 2 — 2026-01-09T09:21:41Z — https://github.com/rust-lang/rust-analyzer/issues/21429#issuecomment-3728025770

Where exactly are the errors?

## Comment 3 — 2026-01-09T09:23:32Z — https://github.com/rust-lang/rust-analyzer/issues/21429#issuecomment-3728033976

> Do you have experimental diagnostics enabled? If not, that's not a regression, we just enabled the diagnostic by default.

I am not sure what that is. How can I verify whether it is enabled or disabled? Are you referring to these? BTW, I am currently running `0.3.2727-standalone` as it was the most recent version which did not raise false positives.

<img width="1156" height="210" alt="Image" src="https://github.com/user-attachments/assets/f590e434-5d7c-470b-a15f-34ff18ad13d2" />

## Comment 4 — 2026-01-09T09:24:56Z — https://github.com/rust-lang/rust-analyzer/issues/21429#issuecomment-3728039989

Yes, they are disabled for you.

<s>Does the error also reproduce in prerelease?</s> Just saw you said not.

## Comment 5 — 2026-01-09T09:30:31Z — https://github.com/rust-lang/rust-analyzer/issues/21429#issuecomment-3728063604

> Where exactly are the errors?

Basically, in version `0.3.2735-standalone` and later, Rust Analyzer raises `E0308` errors in several cases where it fails to match two associated types, while `cargo check` succeeds. **The failure is also present in the pre-released version 0.4.2747-standalone.**

Here is an example of a complete error as produced in version 0.3.2743-standalone [~/.vscode-server/extensions/rust-lang.rust-analyzer-0.3.2743-linux-x64/server/rust-analyzer], raise on [this code here](https://github.com/earth-metabolome-initiative/sql-traits/blob/28363f9369607f703c3973c4c51e336986b623d9/src/traits/column.rs#L352-L362):

```rust
expected &<&<<Self as ColumnLike>::DB as DatabaseLike>::ForeignKey as ForeignKeyLike>::DB, found &'db <Self as ColumnLike>::DBrust-analyzer[E0308](https://doc.rust-lang.org/stable/error_codes/E0308.html)
database: &'db <Self as ColumnLike>::DB
```

On code:

```rust
fn foreign_keys<'db>(
        &'db self,
        database: &'db Self::DB,
    ) -> impl Iterator<Item = &'db <Self::DB as DatabaseLike>::ForeignKey>
    where
        Self: 'db,
    {
        ColumnLike::table(self, database).foreign_keys(database).filter(move |fk| {
            fk.host_columns(database).map(Borrow::borrow).any(|col: &Self| col == self)
        })
    }
```

Where specifically it fails to resolve that `database` is, [by trait bound in `DatabaseLike`](https://github.com/earth-metabolome-initiative/sql-traits/blob/28363f9369607f703c3973c4c51e336986b623d9/src/traits/database.rs#L16-L28), the same type.

<img width="1259" height="251" alt="Image" src="https://github.com/user-attachments/assets/f1939bf4-3a35-4f97-ba5b-0519a741a037" />

## Comment 6 — 2026-01-09T09:32:44Z — https://github.com/rust-lang/rust-analyzer/issues/21429#issuecomment-3728072918

> Does the error also reproduce in prerelease?

Yes, it also does reproduce in the pre-release version `0.4.2747-standalone`

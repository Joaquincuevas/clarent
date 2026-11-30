# Use the OS thread name by default if `THREAD_INFO` has not been initialized

Source: https://github.com/rust-lang/rust/pull/121666 (merged 2024-03-02, author ChrisDenton). Text copied verbatim from the pull request description for evaluation.

Currently if `THREAD_INFO` hasn't been initialized then the name will be set to `None`.  This PR changes it to use the OS thread name by default. This mostly affects foreign threads at the moment but we could expand this to make more use of the OS thread name in the future.

Note: I've only implemented `Thread::get_name` for windows, linux and macos (and macos adjacent) targets. The rest just return `None`.

# Provide the available definitions when applying discriminated unions

Source: https://github.com/pydantic/pydantic/pull/11670 (merged 2025-04-02, author Viicos). Text copied verbatim from the pull request description for evaluation.

It seems that we forgot to do so, and as almost all discriminated unions involves referenceable schemas (such as models, typed dicts, etc), the deferred metadata key was almost always set.

This fixes some issues in the schema cleaning process, although it is still theoretically unsound (see the added tests).

Fixes https://github.com/pydantic/pydantic/issues/11661.

<!-- Thank you for your contribution! -->
<!-- Unless your change is trivial, please create an issue to discuss the change before creating a PR -->

## Change Summary

<!-- Please give a short summary of the changes. -->

## Related issue number

<!-- WARNING: please use "fix #123" style references so the issue is closed when this PR is merged. -->

## Checklist

* [ ] The pull request title is a good summary of the changes - it will be used in the changelog
* [ ] Unit tests for the changes exist
* [ ] Tests pass on CI
* [ ] Documentation reflects the changes where applicable
* [ ] My PR is ready to review, **please add a comment including the phrase "please review" to assign reviewers**


# Improve helm dependency update performance

Source: https://github.com/helm/helm/pull/11726 (merged 2024-08-24, author JvD-Ericsson). Text copied verbatim from the pull request description for evaluation.

What this PR does / why we need it:
This PR was created to improve performance of the dependency update command by skipping unnecessary downloading and loading of index files that have already been downloaded and loaded

I believe this would close refs #9865

Signed-off-by: Jeff van Dam <jeff.van.dam@est.tech>

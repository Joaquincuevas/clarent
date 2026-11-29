+++
purpose = "Replace requests with httpx in the HTTP client so the service can share one async client (SYNTHETIC EXAMPLE)"
end_state = "`python -m pytest tests/http` passes and `git grep -n 'import requests' -- src` finds nothing"
verification = ["python -m pytest tests/http", "! git grep -n 'import requests' -- src"]
stop_conditions = ["a public function in src/http would change its signature", "a new dependency other than httpx is needed"]
freedom = ["how to structure the client inside src/http", "which httpx timeouts to use, if they match the old ones"]

[constraints]
allowed_paths = ["src/http/**", "tests/http/**", "pyproject.toml"]
forbidden_paths = ["infra/**", ".github/**"]
must = ["keep the current retry behaviour"]
must_not = ["change timeouts silently"]
+++

Context: requests is the last sync dependency in the request path; the retry wrapper lives in src/http/retry.py.

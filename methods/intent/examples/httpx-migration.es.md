+++
purpose = "Reemplazar requests por httpx en el cliente HTTP para que el servicio comparta un cliente async (EJEMPLO SINTÉTICO)"
end_state = "`python -m pytest tests/http` pasa y `git grep -n 'import requests' -- src` no encuentra nada"
verification = ["python -m pytest tests/http", "! git grep -n 'import requests' -- src"]
stop_conditions = ["una función pública de src/http cambiaría su firma", "se necesita una dependencia nueva distinta de httpx"]
freedom = ["cómo estructurar el cliente dentro de src/http", "qué timeouts de httpx usar, si equivalen a los anteriores"]

[constraints]
allowed_paths = ["src/http/**", "tests/http/**", "pyproject.toml"]
forbidden_paths = ["infra/**", ".github/**"]
must = ["mantener el comportamiento actual de reintentos"]
must_not = ["cambiar timeouts sin decirlo"]
+++

Contexto: requests es la última dependencia síncrona en el camino de la petición; el envoltorio de reintentos vive en src/http/retry.py.

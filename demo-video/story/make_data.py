"""Write the SYNTHETIC inputs of the story video: health checks of checkout-api (KT) and the ACH analysis.

    python make_data.py      # writes health-checks.csv, changes.json, outage.json

Deterministic (fixed seed). Nothing here is real data.
"""
import csv, json, random
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
rng = random.Random(2026)
start = datetime(2026, 12, 17, 12, 0, tzinfo=timezone.utc)
deploy = datetime(2026, 12, 17, 14, 3, tzinfo=timezone.utc)
pods = [("a", "us-east-1a"), ("b", "us-east-1b"), ("c", "us-east-1c"), ("d", "us-east-1a"), ("e", "us-east-1b"), ("f", "us-east-1c")]
rows = []
for k in range(37):                       # a check every 5 minutes, 12:00 to 15:00
    t = start + timedelta(minutes=5 * k)
    for pod, zone in pods:
        version = "2.14" if (t > deploy and pod != "f") else "2.13"   # pod f stays on 2.13 (control)
        for endpoint in ("/cart", "/pay"):
            failed = int(version == "2.14" and endpoint == "/pay" and rng.random() < 0.8)
            rows.append({"check": f"{t:%H%M}-{pod}-{endpoint.strip('/')}", "at": t.strftime("%Y-%m-%dT%H:%M:%SZ"),
                         "pod": f"checkout-{pod}", "zone": zone, "version": version, "endpoint": endpoint, "failed": failed})
with open(HERE / "health-checks.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)

changes = {"note": "SYNTHETIC EXAMPLE", "changes": [
    {"id": "tls-rotation", "at": "2026-12-17T13:20:00Z", "text": "Rotación de certificados TLS del balanceador", "ref": "change log #3312"},
    {"id": "v2.14", "at": "2026-12-17T14:03:00Z", "text": "Deploy v2.14: nuevo cliente de pagos con timeout de 2 s", "ref": "git show v2.14"},
    {"id": "dashboards", "at": "2026-12-17T14:40:00Z", "text": "Nuevos dashboards de latencia", "ref": "change log #3318"},
]}
(HERE / "changes.json").write_text(json.dumps(changes, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

ach = {
    "title": "checkout-api responde 503 desde las 14:05 (EJEMPLO SINTÉTICO)",
    "question": "¿Por qué se cayó checkout-api?",
    "hypotheses": [
        {"id": "H1", "text": "El deploy v2.14 introdujo una regresión"},
        {"id": "H2", "text": "El pool de conexiones a Postgres se agotó"},
        {"id": "H3", "text": "Se cayó la zona us-east-1b"},
        {"id": "H4", "text": "Otra causa que no estoy considerando", "catch_all": True},
    ],
    "evidence": [
        {"id": "E1", "status": "observed", "credibility": "high", "relevance": "high",
         "text": "Los 503 empiezan a las 14:05, dos minutos después del deploy v2.14 (14:03)",
         "ref": "health-checks.csv columna at; changes.json", "ratings": {"H1": "C", "H2": "N", "H3": "N", "H4": "N"}},
        {"id": "E2", "status": "observed", "credibility": "high", "relevance": "high",
         "text": "Las tres zonas fallan en la misma proporción, no solo us-east-1b",
         "ref": "health-checks.csv columna zone", "ratings": {"H1": "C", "H2": "N", "H3": "II", "H4": "N"}},
        {"id": "E3", "status": "observed", "credibility": "high", "relevance": "high",
         "text": "El pool de Postgres está al 35 % de uso, sin esperas de conexión",
         "ref": "dashboard de Postgres 14:00-15:00", "ratings": {"H1": "N", "H2": "II", "H3": "N", "H4": "N"}},
        {"id": "E4", "status": "observed", "credibility": "high", "relevance": "high",
         "text": "El pod checkout-f, que sigue en v2.13 y usa la misma base de datos, no falla",
         "ref": "health-checks.csv filas de checkout-f", "ratings": {"H1": "CC", "H2": "I", "H3": "I", "H4": "N"}},
        {"id": "T1", "status": "proposed", "cost": "low", "credibility": "high", "relevance": "high",
         "text": "Volver un pod de v2.14 a v2.13 y medir los 503 durante 10 minutos",
         "ratings": {"H1": "CC", "H2": "N", "H3": "N", "H4": "N"}},
    ],
}
(HERE / "outage.json").write_text(json.dumps(ach, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(rows), "rows")

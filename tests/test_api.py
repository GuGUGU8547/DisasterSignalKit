"""REST API 整合測試。"""

import json
from pathlib import Path

from fastapi.testclient import TestClient

from disaster_signal_kit.api.main import app

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "sample_reports.csv"
SAMPLE_REPORT = {
    "report_id": "API-001",
    "reported_at": "2026-05-20 08:15",
    "latitude": 25.033,
    "longitude": 121.5654,
    "hazard_type": "flood",
    "severity": 4,
    "needs": ["water", "medical"],
}


client = TestClient(app)


def test_health() -> None:
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_openapi_docs() -> None:
    r = client.get("/openapi.json")
    assert r.status_code == 200
    assert "/api/v1/reports/validate" in r.json()["paths"]


def test_validate_reports_json() -> None:
    r = client.post("/api/v1/reports/validate", json={"reports": [SAMPLE_REPORT]})
    assert r.status_code == 200
    body = r.json()
    assert body["valid"] is True
    assert body["report_count"] == 1


def test_validate_invalid_severity() -> None:
    bad = {**SAMPLE_REPORT, "severity": 9}
    r = client.post("/api/v1/reports/validate", json={"reports": [bad]})
    assert r.status_code == 200
    assert r.json()["valid"] is False


def test_validate_csv_upload() -> None:
    with DATA.open("rb") as f:
        r = client.post(
            "/api/v1/reports/validate",
            files={"file": ("sample_reports.csv", f, "text/csv")},
        )
    assert r.status_code == 200
    assert r.json()["valid"] is True
    assert r.json()["report_count"] == 16


def test_normalize_json() -> None:
    r = client.post("/api/v1/reports/normalize", json={"reports": [SAMPLE_REPORT]})
    assert r.status_code == 200
    body = r.json()
    assert body["report_count"] == 1
    assert body["reports"][0]["needs"] == ["water", "medical"]
    assert "+08:00" in body["reports"][0]["reported_at"]


def test_normalize_csv_upload() -> None:
    with DATA.open("rb") as f:
        r = client.post(
            "/api/v1/reports/normalize",
            files={"file": ("sample_reports.csv", f, "text/csv")},
        )
    assert r.status_code == 200
    assert r.json()["report_count"] == 16


def test_hotspots_from_reports() -> None:
    with DATA.open(encoding="utf-8") as f:
        import csv

        reader = csv.DictReader(f)
        reports = list(reader)
    r = client.post(
        "/api/v1/analysis/hotspots",
        json={"reports": reports, "options": {"grid_size_m": 500}},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["meta"]["report_count"] == 16
    assert len(body["cells"]) >= 1


def test_export_geojson() -> None:
    reports = [
        SAMPLE_REPORT,
        {**SAMPLE_REPORT, "report_id": "API-002", "latitude": 25.0332, "longitude": 121.5658},
    ]
    hs = client.post("/api/v1/analysis/hotspots", json={"reports": reports})
    assert hs.status_code == 200
    gj = client.post("/api/v1/export/geojson", json=hs.json())
    assert gj.status_code == 200
    assert gj.json()["type"] == "FeatureCollection"

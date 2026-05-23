"""Demo 管線整合測試。"""

import json
import shutil
from pathlib import Path

from typer.testing import CliRunner

from disaster_signal_kit.cli.main import app

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "sample_reports.csv"
OUT = ROOT / "output_test_demo"


def test_demo_pipeline() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    runner = CliRunner()
    result = runner.invoke(
        app,
        ["demo", "--input", str(DATA), "--output", str(OUT)],
    )
    assert result.exit_code == 0, result.stdout + result.stderr

    normalized = OUT / "normalized_reports.json"
    hotspots = OUT / "hotspots.json"
    geojson = OUT / "hotspots.geojson"
    csv_out = OUT / "hotspots.csv"

    for p in (normalized, hotspots, geojson, csv_out):
        assert p.exists(), f"missing {p}"

    with normalized.open(encoding="utf-8") as f:
        norm = json.load(f)
    assert norm["report_count"] == 16
    assert "HLA-001" in {r["report_id"] for r in norm["reports"]}
    assert "needs" in norm["reports"][0]
    assert isinstance(norm["reports"][0]["needs"], list)

    with hotspots.open(encoding="utf-8") as f:
        hs = json.load(f)
    assert "cells" in hs
    assert hs["meta"]["scoring_rules_version"] == "1.1.0"

    with geojson.open(encoding="utf-8") as f:
        gj = json.load(f)
    assert gj["type"] == "FeatureCollection"

    shutil.rmtree(OUT)

"""熱區分析測試。"""

from pathlib import Path

from disaster_signal_kit.services.analyze import analyze_bundle
from disaster_signal_kit.services.normalize import normalize_csv

DATA = Path(__file__).resolve().parent.parent / "data" / "sample_reports.csv"


def test_analyze_produces_cells() -> None:
    bundle, _ = normalize_csv(DATA)
    analysis = analyze_bundle(bundle)
    assert analysis.meta.report_count == 16
    assert analysis.meta.cell_count >= 1
    assert all(0 <= c.risk_score <= 100 for c in analysis.cells)
    assert all(c.risk_level in ("green", "yellow", "orange", "red") for c in analysis.cells)


def test_taipei_cluster_hotspot() -> None:
    bundle, _ = normalize_csv(DATA)
    analysis = analyze_bundle(bundle)
    hot = [c for c in analysis.cells if c.is_hotspot]
    assert len(hot) >= 1
    top = analysis.cells[0]
    assert top.report_count >= 2

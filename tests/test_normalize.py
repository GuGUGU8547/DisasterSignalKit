"""正規化服務測試。"""

from pathlib import Path

from disaster_signal_kit.services.normalize import normalize_csv

DATA = Path(__file__).resolve().parent.parent / "data" / "sample_reports.csv"


def test_normalize_pipe_needs_to_array() -> None:
    bundle, _ = normalize_csv(DATA)
    rpt001 = next(r for r in bundle.reports if r.report_id == "HLA-001")
    assert rpt001.needs == ["water", "rescue", "shelter"]
    assert rpt001.hazard_type == "flood"
    assert rpt001.severity == 5
    assert "+08:00" in rpt001.reported_at


def test_normalize_dedup() -> None:
    import csv
    import tempfile

    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "report_id",
                "reported_at",
                "latitude",
                "longitude",
                "hazard_type",
                "severity",
                "needs",
            ],
        )
        writer.writeheader()
        row = {
            "report_id": "DUP",
            "reported_at": "2026-05-20 08:00",
            "latitude": "25.0",
            "longitude": "121.0",
            "hazard_type": "flood",
            "severity": "3",
            "needs": "food",
        }
        writer.writerow(row)
        writer.writerow({**row, "severity": "5"})
        path = Path(f.name)

    bundle, warnings = normalize_csv(path)
    path.unlink()
    assert bundle.report_count == 1
    assert bundle.reports[0].severity == 5
    assert any("重複" in w for w in warnings)

"""驗證服務測試。"""

import csv
import tempfile
from pathlib import Path

from disaster_signal_kit.services.validate import validate_csv, validate_file

DATA = Path(__file__).resolve().parent.parent / "data" / "sample_reports.csv"


def test_sample_csv_valid() -> None:
    result = validate_csv(DATA)
    assert result.valid, [e.message for e in result.errors]
    assert result.report_count == 16


def test_invalid_severity() -> None:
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
        writer.writerow(
            {
                "report_id": "X1",
                "reported_at": "2026-05-20 08:00",
                "latitude": "25.0",
                "longitude": "121.0",
                "hazard_type": "flood",
                "severity": "9",
                "needs": "water",
            }
        )
        path = Path(f.name)

    result = validate_file(path)
    path.unlink()
    assert not result.valid
    assert any("severity" in e.message for e in result.errors)

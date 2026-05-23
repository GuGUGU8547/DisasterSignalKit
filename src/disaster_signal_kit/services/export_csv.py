"""熱區 CSV 匯出服務。"""

from __future__ import annotations

import csv
from pathlib import Path

from disaster_signal_kit.models.hotspot import HotspotAnalysis
from disaster_signal_kit.utils import load_json


def hotspots_to_csv_rows(analysis: HotspotAnalysis) -> list[dict[str, str | int | float | bool]]:
    rows = []
    for cell in analysis.cells:
        rows.append(
            {
                "cell_id": cell.cell_id,
                "center_lat": cell.center_lat,
                "center_lon": cell.center_lon,
                "report_count": cell.report_count,
                "avg_severity": cell.avg_severity,
                "risk_score": cell.risk_score,
                "risk_level": cell.risk_level,
                "is_hotspot": cell.is_hotspot,
                "severity_score": cell.severity_score,
                "report_density_score": cell.report_density_score,
                "need_intensity_score": cell.need_intensity_score,
                "freshness_score": cell.freshness_score,
                "hazard_types": ";".join(cell.hazard_types),
                "all_needs": ";".join(cell.all_needs),
            }
        )
    return rows


def export_csv_file(input_path: Path, output_path: Path) -> int:
    data = load_json(input_path)
    analysis = HotspotAnalysis(**data)
    rows = hotspots_to_csv_rows(analysis)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        fieldnames = [
            "cell_id",
            "center_lat",
            "center_lon",
            "report_count",
            "avg_severity",
            "risk_score",
            "risk_level",
            "is_hotspot",
            "severity_score",
            "report_density_score",
            "need_intensity_score",
            "freshness_score",
            "hazard_types",
            "all_needs",
        ]
        with output_path.open("w", encoding="utf-8", newline="") as f:
            csv.DictWriter(f, fieldnames=fieldnames).writeheader()
        return 0

    fieldnames = list(rows[0].keys())
    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)

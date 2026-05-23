"""GeoJSON 匯出服務。"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from disaster_signal_kit.config import DEFAULT_GRID_SIZE_M
from disaster_signal_kit.models.hotspot import HotspotAnalysis
from disaster_signal_kit.utils import cell_bounds_polygon, load_json, write_json


def hotspots_to_geojson(analysis: HotspotAnalysis) -> dict[str, Any]:
    grid_size_m = analysis.meta.grid_size_m
    features = []
    for cell in analysis.cells:
        if not cell.is_hotspot:
            continue
        features.append(
            {
                "type": "Feature",
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [cell_bounds_polygon(cell.cell_id, grid_size_m)],
                },
                "properties": {
                    "cell_id": cell.cell_id,
                    "center_lat": cell.center_lat,
                    "center_lon": cell.center_lon,
                    "report_count": cell.report_count,
                    "avg_severity": cell.avg_severity,
                    "risk_score": cell.risk_score,
                    "risk_level": cell.risk_level,
                    "is_hotspot": cell.is_hotspot,
                    "hazard_types": cell.hazard_types,
                    "all_needs": cell.all_needs,
                    "severity_score": cell.severity_score,
                    "report_density_score": cell.report_density_score,
                    "need_intensity_score": cell.need_intensity_score,
                    "freshness_score": cell.freshness_score,
                },
            }
        )
    return {"type": "FeatureCollection", "features": features}


def export_geojson_file(input_path: Path, output_path: Path) -> dict[str, Any]:
    data = load_json(input_path)
    analysis = HotspotAnalysis(**data)
    geojson = hotspots_to_geojson(analysis)
    write_json(output_path, geojson)
    return geojson


def load_hotspot_analysis(path: Path) -> HotspotAnalysis:
    return HotspotAnalysis(**load_json(path))

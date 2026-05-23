"""熱區分析服務（Lite Rule）。"""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from pathlib import Path

from disaster_signal_kit.config import DEFAULT_GRID_SIZE_M
from disaster_signal_kit.constants import SCORING_RULES_VERSION
from disaster_signal_kit.models.hotspot import HotspotAnalysis, HotspotAnalysisMeta, HotspotCell
from disaster_signal_kit.models.report import DisasterReport, NormalizedReportBundle
from disaster_signal_kit.scoring import (
    compute_risk_score,
    density_component,
    freshness_component,
    is_hotspot,
    need_intensity_component,
    risk_level_from_score,
    severity_component,
)
from disaster_signal_kit.services.normalize import load_normalized_bundle
from disaster_signal_kit.utils import (
    cell_center_from_id,
    cell_id_from_coords,
    now_iso,
    parse_datetime,
    write_json,
)


def analyze_reports(
    reports: list[DisasterReport],
    grid_size_m: int = DEFAULT_GRID_SIZE_M,
    source: str | None = None,
) -> HotspotAnalysis:
    if not reports:
        return HotspotAnalysis(
            meta=HotspotAnalysisMeta(
                generated_at=now_iso(),
                scoring_rules_version=SCORING_RULES_VERSION,
                grid_size_m=grid_size_m,
                report_count=0,
                cell_count=0,
                hotspot_count=0,
                source=source,
            ),
            cells=[],
        )

    reference = max(parse_datetime(r.reported_at) for r in reports)
    buckets: dict[str, list[DisasterReport]] = defaultdict(list)

    for report in reports:
        cid = cell_id_from_coords(report.latitude, report.longitude, grid_size_m)
        buckets[cid].append(report)

    cells: list[HotspotCell] = []
    for cell_id, group in sorted(buckets.items()):
        center_lat, center_lon = cell_center_from_id(cell_id, grid_size_m)
        severities = [r.severity for r in group]
        avg_severity = round(sum(severities) / len(severities), 2)
        hazard_types = sorted({r.hazard_type for r in group})
        all_needs = sorted({n for r in group for n in r.needs})
        needs_counts = [len(r.needs) for r in group]
        timestamps = [parse_datetime(r.reported_at) for r in group]

        sev_score = severity_component(avg_severity)
        den_score = density_component(len(group))
        need_score = need_intensity_component(needs_counts)
        fresh_score = freshness_component(timestamps, reference)
        risk_score = compute_risk_score(sev_score, den_score, need_score, fresh_score)
        level = risk_level_from_score(risk_score)

        cells.append(
            HotspotCell(
                cell_id=cell_id,
                center_lat=center_lat,
                center_lon=center_lon,
                report_count=len(group),
                avg_severity=avg_severity,
                hazard_types=hazard_types,
                all_needs=all_needs,
                severity_score=round(sev_score, 2),
                report_density_score=round(den_score, 2),
                need_intensity_score=round(need_score, 2),
                freshness_score=round(fresh_score, 2),
                risk_score=risk_score,
                risk_level=level,
                is_hotspot=is_hotspot(risk_score, len(group)),
                report_ids=[r.report_id for r in group],
            )
        )

    cells.sort(key=lambda c: (-c.risk_score, -c.report_count, c.cell_id))
    hotspot_count = sum(1 for c in cells if c.is_hotspot)

    return HotspotAnalysis(
        meta=HotspotAnalysisMeta(
            generated_at=now_iso(),
            scoring_rules_version=SCORING_RULES_VERSION,
            grid_size_m=grid_size_m,
            report_count=len(reports),
            cell_count=len(cells),
            hotspot_count=hotspot_count,
            source=source,
        ),
        cells=cells,
    )


def analyze_bundle(
    bundle: NormalizedReportBundle,
    grid_size_m: int = DEFAULT_GRID_SIZE_M,
) -> HotspotAnalysis:
    return analyze_reports(bundle.reports, grid_size_m=grid_size_m, source=bundle.source)


def analyze_file(
    input_path: Path,
    grid_size_m: int = DEFAULT_GRID_SIZE_M,
) -> HotspotAnalysis:
    bundle = load_normalized_bundle(input_path)
    return analyze_bundle(bundle, grid_size_m=grid_size_m)


def write_hotspot_analysis(analysis: HotspotAnalysis, output_path: Path) -> None:
    write_json(output_path, analysis.model_dump())

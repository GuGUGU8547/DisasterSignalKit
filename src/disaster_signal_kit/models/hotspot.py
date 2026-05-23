"""熱區分析 Pydantic 模型。"""

from __future__ import annotations

from pydantic import BaseModel, Field


class HotspotCell(BaseModel):
    cell_id: str
    center_lat: float
    center_lon: float
    report_count: int
    avg_severity: float
    hazard_types: list[str]
    all_needs: list[str]
    severity_score: float
    report_density_score: float
    need_intensity_score: float
    freshness_score: float
    risk_score: int = Field(ge=0, le=100)
    risk_level: str
    is_hotspot: bool
    report_ids: list[str] = Field(default_factory=list)


class HotspotAnalysisMeta(BaseModel):
    schema_version: str = "1.1.0"
    generated_at: str
    scoring_rules_version: str
    grid_size_m: int
    report_count: int
    cell_count: int
    hotspot_count: int
    source: str | None = None


class HotspotAnalysis(BaseModel):
    meta: HotspotAnalysisMeta
    cells: list[HotspotCell]

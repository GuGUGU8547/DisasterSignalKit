"""災害通報 Pydantic 模型。"""

from __future__ import annotations

from pydantic import BaseModel, Field


class DisasterReport(BaseModel):
    report_id: str
    reported_at: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    hazard_type: str
    severity: int = Field(ge=1, le=5)
    needs: list[str] = Field(default_factory=list)
    description: str | None = None
    reporter_role: str = "unknown"
    status: str = "open"
    source: str | None = None


class NormalizedReportBundle(BaseModel):
    schema_version: str = "1.1.0"
    generated_at: str
    source: str
    report_count: int
    reports: list[DisasterReport]

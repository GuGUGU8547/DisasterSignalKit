"""透明 Lite Rule 計分（可手算）。"""

from __future__ import annotations

from datetime import datetime

from disaster_signal_kit.constants import (
    RISK_LEVELS,
    WEIGHT_DENSITY,
    WEIGHT_FRESHNESS,
    WEIGHT_NEED_INTENSITY,
    WEIGHT_SEVERITY,
)


def severity_component(avg_severity: float) -> float:
    """平均嚴重度 1~5 → 0~100。"""
    return min(100.0, (avg_severity / 5.0) * 100.0)


def density_component(report_count: int) -> float:
    """通報密度：每多一筆 +15，上限 100。"""
    return min(100.0, report_count * 15.0)


def need_intensity_component(needs_per_report: list[int]) -> float:
    """需求強度：平均每筆 needs 數量，3 項視為滿分。"""
    if not needs_per_report:
        return 0.0
    avg_needs = sum(needs_per_report) / len(needs_per_report)
    return min(100.0, (avg_needs / 3.0) * 100.0)


def freshness_component(
    timestamps: list[datetime],
    reference: datetime,
) -> float:
    """新鮮度：格內最新通報越接近 reference 分數越高。"""
    if not timestamps:
        return 0.0
    newest = max(timestamps)
    hours = max(0.0, (reference - newest).total_seconds() / 3600.0)
    return max(0.0, min(100.0, 100.0 - hours * 15.0))


def compute_risk_score(
    severity_score: float,
    report_density_score: float,
    need_intensity_score: float,
    freshness_score: float,
) -> int:
    raw = (
        severity_score * WEIGHT_SEVERITY
        + report_density_score * WEIGHT_DENSITY
        + need_intensity_score * WEIGHT_NEED_INTENSITY
        + freshness_score * WEIGHT_FRESHNESS
    )
    return int(min(100, max(0, round(raw))))


def risk_level_from_score(risk_score: int) -> str:
    if risk_score >= 80:
        return "red"
    if risk_score >= 60:
        return "orange"
    if risk_score >= 40:
        return "yellow"
    return "green"


def is_hotspot(risk_score: int, report_count: int) -> bool:
    return risk_score >= 40 and report_count >= 2


def risk_level_rank(level: str) -> int:
    try:
        return RISK_LEVELS.index(level)
    except ValueError:
        return -1

"""Lite Rule 計分單元測試。"""

from datetime import datetime, timedelta, timezone

import pytest

from disaster_signal_kit.scoring import (
    compute_risk_score,
    density_component,
    freshness_component,
    need_intensity_component,
    risk_level_from_score,
    severity_component,
)

TAIPEI = timezone(timedelta(hours=8))


def test_severity_component_full() -> None:
    assert severity_component(5.0) == 100.0
    assert severity_component(2.5) == 50.0


def test_density_component_cap() -> None:
    assert density_component(1) == 15.0
    assert density_component(7) == 100.0


def test_need_intensity_component() -> None:
    assert need_intensity_component([3, 3, 3]) == 100.0
    assert need_intensity_component([1]) == pytest.approx(33.33, rel=0.01)


def test_risk_score_weighted_formula() -> None:
    score = compute_risk_score(80.0, 45.0, 60.0, 100.0)
    expected = round(80 * 0.35 + 45 * 0.25 + 60 * 0.25 + 100 * 0.15)
    assert score == expected


def test_risk_levels() -> None:
    assert risk_level_from_score(39) == "green"
    assert risk_level_from_score(40) == "yellow"
    assert risk_level_from_score(60) == "orange"
    assert risk_level_from_score(80) == "red"


def test_freshness_newest_gets_high_score() -> None:
    ref = datetime(2026, 5, 20, 16, 0, tzinfo=TAIPEI)
    recent = [datetime(2026, 5, 20, 15, 30, tzinfo=TAIPEI)]
    assert freshness_component(recent, ref) == pytest.approx(92.5, rel=0.01)

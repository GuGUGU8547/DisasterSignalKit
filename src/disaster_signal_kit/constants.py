"""領域常數與合法值（對齊 validate / normalize）。"""

from typing import Final

HAZARD_TYPES: Final[frozenset[str]] = frozenset(
    {
        "flood",
        "landslide",
        "road_blocked",
        "shelter",
        "medical",
        "communication_outage",
        "earthquake",
        "fire",
        "wind",
        "other",
    }
)

NEEDS_VALUES: Final[frozenset[str]] = frozenset(
    {
        "water",
        "food",
        "medical",
        "shelter",
        "rescue",
        "road_clearance",
        "communication",
        "information",
        "equipment",
        "volunteer",
        "other",
    }
)

REPORTER_ROLES: Final[frozenset[str]] = frozenset(
    {"citizen", "volunteer", "field_staff", "unknown"}
)

REPORT_STATUSES: Final[frozenset[str]] = frozenset({"open", "in_progress", "resolved"})

RISK_LEVELS: Final[tuple[str, ...]] = ("green", "yellow", "orange", "red")

# Lite Rule 權重
WEIGHT_SEVERITY: Final[float] = 0.35
WEIGHT_DENSITY: Final[float] = 0.25
WEIGHT_NEED_INTENSITY: Final[float] = 0.25
WEIGHT_FRESHNESS: Final[float] = 0.15

SCORING_RULES_VERSION: Final[str] = "1.1.0"

# CSV 欄位別名 → 標準欄位
CSV_FIELD_ALIASES: Final[dict[str, str]] = {
    "disaster_type": "hazard_type",
    "need_level": "severity",
    "need_category": "needs",
}

REQUIRED_CSV_FIELDS: Final[tuple[str, ...]] = (
    "report_id",
    "reported_at",
    "latitude",
    "longitude",
    "hazard_type",
    "severity",
)

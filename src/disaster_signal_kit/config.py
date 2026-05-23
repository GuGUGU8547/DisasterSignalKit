"""專案路徑與預設常數（對齊 docs/scoring-rules.md）。"""

from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = PACKAGE_ROOT.parent.parent
SCHEMAS_DIR = PROJECT_ROOT / "schemas"
DATA_DIR = PROJECT_ROOT / "data"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "output"

SCORING_RULES_VERSION = "1.1.0"
SCHEMA_VERSION = "1.1.0"
DEFAULT_GRID_SIZE_M = 500

DISASTER_REPORT_SCHEMA = SCHEMAS_DIR / "disaster-report.schema.json"
HOTSPOT_ANALYSIS_SCHEMA = SCHEMAS_DIR / "hotspot-analysis.schema.json"
SAMPLE_REPORTS_CSV = DATA_DIR / "sample_reports.csv"

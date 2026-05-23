"""CSV / JSON 正規化服務。"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from disaster_signal_kit.config import PROJECT_ROOT
from disaster_signal_kit.constants import CSV_FIELD_ALIASES
from disaster_signal_kit.models.report import DisasterReport, NormalizedReportBundle
from disaster_signal_kit.services.validate import _alias_row, _parse_needs_raw, validate_report_dict
from disaster_signal_kit.utils import (
    extract_reports_from_json,
    format_datetime_iso,
    load_json,
    now_iso,
    parse_datetime,
    read_csv_rows,
    round_coord,
    write_json,
)


def _needs_from_row(row: dict[str, str]) -> list[str]:
    raw = row.get("needs", "").strip()
    if raw:
        return _parse_needs_raw(raw)
    # 舊欄位 need_category 單一值
    cat = row.get("need_category", "").strip().lower()
    return [cat] if cat else []


def normalize_csv_row(row: dict[str, str], warnings: list[str]) -> DisasterReport:
    aliased = _alias_row(row)
    report_id = aliased.get("report_id", "").strip()
    if not report_id:
        raise ValueError("report_id 不可為空")

    dt = parse_datetime(aliased["reported_at"])
    needs = _needs_from_row(aliased)

    report = DisasterReport(
        report_id=report_id,
        reported_at=format_datetime_iso(dt),
        latitude=round_coord(float(aliased["latitude"])),
        longitude=round_coord(float(aliased["longitude"])),
        hazard_type=aliased["hazard_type"].strip().lower(),
        severity=int(aliased["severity"]),
        needs=needs,
        description=aliased.get("description") or None,
        reporter_role=(aliased.get("reporter_role") or "unknown").strip().lower(),
        status=(aliased.get("status") or "open").strip().lower(),
        source="csv_import",
    )
    return report


def _source_label(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(PROJECT_ROOT.resolve()))
    except ValueError:
        return path.name


def normalize_csv(path: Path) -> tuple[NormalizedReportBundle, list[str]]:
    rows = read_csv_rows(path)
    warnings: list[str] = []
    seen: dict[str, DisasterReport] = {}

    for idx, row in enumerate(rows, start=2):
        aliased = _alias_row(row)
        payload: dict[str, Any] = {
            "report_id": aliased.get("report_id"),
            "reported_at": aliased.get("reported_at"),
            "latitude": aliased.get("latitude"),
            "longitude": aliased.get("longitude"),
            "hazard_type": aliased.get("hazard_type"),
            "severity": aliased.get("severity"),
            "needs": aliased.get("needs", ""),
            "reporter_role": aliased.get("reporter_role", "unknown"),
            "status": aliased.get("status", "open"),
        }
        errs = validate_report_dict(payload, f"row{idx}")
        if errs:
            raise ValueError(f"第 {idx} 列驗證失敗：{errs[0].message}")

        report = normalize_csv_row(row, warnings)
        if report.report_id in seen:
            warnings.append(f"重複 report_id {report.report_id}，保留最後一筆（列 {idx}）")
        seen[report.report_id] = report

    reports = list(seen.values())
    bundle = NormalizedReportBundle(
        generated_at=now_iso(),
        source=_source_label(path),
        report_count=len(reports),
        reports=reports,
    )
    return bundle, warnings


def normalize_reports(
    raw_reports: list[dict[str, Any]],
    source: str = "api",
) -> NormalizedReportBundle:
    """將通報 dict 列表正規化為標準 bundle（API / 程式化呼叫）。"""
    reports: list[DisasterReport] = []
    for item in raw_reports:
        needs = item.get("needs", [])
        if isinstance(needs, str):
            needs = _parse_needs_raw(needs)
        dt = parse_datetime(str(item["reported_at"]))
        reports.append(
            DisasterReport(
                report_id=str(item["report_id"]),
                reported_at=format_datetime_iso(dt),
                latitude=round_coord(float(item["latitude"])),
                longitude=round_coord(float(item["longitude"])),
                hazard_type=str(item["hazard_type"]).strip().lower(),
                severity=int(item["severity"]),
                needs=[str(n).lower() for n in needs],
                description=item.get("description"),
                reporter_role=str(item.get("reporter_role", "unknown")).lower(),
                status=str(item.get("status", "open")).lower(),
                source=item.get("source", source),
            )
        )
    return NormalizedReportBundle(
        generated_at=now_iso(),
        source=source,
        report_count=len(reports),
        reports=reports,
    )


def normalize_json_reports(path: Path) -> NormalizedReportBundle:
    data = load_json(path)
    raw_reports = extract_reports_from_json(data)
    return normalize_reports(raw_reports, source=_source_label(path))


def normalize_file(path: Path) -> tuple[NormalizedReportBundle, list[str]]:
    if path.suffix.lower() == ".csv":
        return normalize_csv(path)
    return normalize_json_reports(path), []


def write_normalized_bundle(bundle: NormalizedReportBundle, output_path: Path) -> None:
    payload = bundle.model_dump()
    write_json(output_path, payload)


def load_normalized_bundle(path: Path) -> NormalizedReportBundle:
    from disaster_signal_kit.utils import load_json

    data = load_json(path)
    if "reports" in data and "schema_version" not in data:
        # 相容僅含 meta 欄位名稱的舊包裝
        pass
    if "reports" in data and isinstance(data["reports"], list):
        if "generated_at" in data:
            return NormalizedReportBundle(**data)
        return NormalizedReportBundle(
            generated_at=data.get("meta", {}).get("generated_at", now_iso()),
            source=data.get("meta", {}).get("source", str(path)),
            report_count=len(data["reports"]),
            reports=[DisasterReport(**r) for r in data["reports"]],
        )
    raise ValueError("normalized_reports.json 格式不正確")

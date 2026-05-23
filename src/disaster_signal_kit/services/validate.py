"""通報驗證服務。"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from disaster_signal_kit.constants import (
    CSV_FIELD_ALIASES,
    HAZARD_TYPES,
    NEEDS_VALUES,
    REPORT_STATUSES,
    REPORTER_ROLES,
    REQUIRED_CSV_FIELDS,
)
from disaster_signal_kit.utils import extract_reports_from_json, load_json, read_csv_rows


@dataclass
class ValidationError:
    location: str
    message: str


@dataclass
class ValidationResult:
    valid: bool
    errors: list[ValidationError] = field(default_factory=list)
    report_count: int = 0


def _alias_row(row: dict[str, str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for key, value in row.items():
        if key is None:
            continue
        k = key.strip()
        k = CSV_FIELD_ALIASES.get(k, k)
        out[k] = value.strip() if value else ""
    return out


def _parse_needs_raw(raw: str) -> list[str]:
    if not raw or not raw.strip():
        return []
    parts = raw.replace(",", "|").split("|")
    return [p.strip().lower() for p in parts if p.strip()]


def validate_report_dict(data: dict[str, Any], location: str) -> list[ValidationError]:
    errors: list[ValidationError] = []
    required = ("report_id", "reported_at", "latitude", "longitude", "hazard_type", "severity")
    for field_name in required:
        if field_name not in data or data[field_name] in (None, ""):
            errors.append(ValidationError(location, f"缺少必要欄位：{field_name}"))

    if errors:
        return errors

    try:
        lat = float(data["latitude"])
        if not -90 <= lat <= 90:
            errors.append(ValidationError(location, f"latitude 超出範圍：{lat}"))
    except (TypeError, ValueError):
        errors.append(ValidationError(location, "latitude 必須為數字"))

    try:
        lon = float(data["longitude"])
        if not -180 <= lon <= 180:
            errors.append(ValidationError(location, f"longitude 超出範圍：{lon}"))
    except (TypeError, ValueError):
        errors.append(ValidationError(location, "longitude 必須為數字"))

    hazard = str(data.get("hazard_type", "")).strip().lower()
    if hazard not in HAZARD_TYPES:
        errors.append(
            ValidationError(
                location,
                f"hazard_type 不合法：{hazard!r}，允許 {sorted(HAZARD_TYPES)}",
            )
        )

    try:
        severity = int(data["severity"])
        if not 1 <= severity <= 5:
            errors.append(ValidationError(location, f"severity 須為 1~5：{severity}"))
    except (TypeError, ValueError):
        errors.append(ValidationError(location, "severity 必須為整數 1~5"))

    needs_raw = data.get("needs", [])
    if isinstance(needs_raw, str):
        needs_list = _parse_needs_raw(needs_raw)
    elif isinstance(needs_raw, list):
        needs_list = [str(n).strip().lower() for n in needs_raw]
    else:
        needs_list = []

    for need in needs_list:
        if need not in NEEDS_VALUES:
            errors.append(
                ValidationError(
                    location,
                    f"needs 含不合法值：{need!r}，允許 {sorted(NEEDS_VALUES)}",
                )
            )

    role = str(data.get("reporter_role", "unknown")).strip().lower()
    if role and role not in REPORTER_ROLES:
        errors.append(ValidationError(location, f"reporter_role 不合法：{role!r}"))

    status = str(data.get("status", "open")).strip().lower()
    if status and status not in REPORT_STATUSES:
        errors.append(ValidationError(location, f"status 不合法：{status!r}"))

    return errors


def validate_csv(path: Path) -> ValidationResult:
    rows = read_csv_rows(path)
    errors: list[ValidationError] = []
    if not rows:
        return ValidationResult(valid=False, errors=[ValidationError(path.name, "CSV 無資料列")])

    aliased = [_alias_row(r) for r in rows]
    headers = set(aliased[0].keys())
    for req in REQUIRED_CSV_FIELDS:
        if req not in headers:
            errors.append(
                ValidationError(
                    path.name,
                    f"缺少必要欄位（或別名）：{req}",
                )
            )

    for idx, row in enumerate(aliased, start=2):
        loc = f"{path.name}:row{idx}"
        payload = {
            "report_id": row.get("report_id"),
            "reported_at": row.get("reported_at"),
            "latitude": row.get("latitude"),
            "longitude": row.get("longitude"),
            "hazard_type": row.get("hazard_type"),
            "severity": row.get("severity"),
            "needs": row.get("needs", ""),
            "reporter_role": row.get("reporter_role", "unknown"),
            "status": row.get("status", "open"),
        }
        errors.extend(validate_report_dict(payload, loc))

    return ValidationResult(valid=len(errors) == 0, errors=errors, report_count=len(rows))


def validate_reports(reports: list[dict[str, Any]]) -> ValidationResult:
    """驗證記憶體中的通報列表（API / 程式化呼叫）。"""
    errors: list[ValidationError] = []
    for idx, report in enumerate(reports, start=1):
        errors.extend(validate_report_dict(report, f"report[{idx}]"))
    return ValidationResult(valid=len(errors) == 0, errors=errors, report_count=len(reports))


def validate_json(path: Path) -> ValidationResult:
    data = load_json(path)
    reports = extract_reports_from_json(data)
    errors: list[ValidationError] = []
    for idx, report in enumerate(reports, start=1):
        loc = f"{path.name}:report[{idx}]"
        errors.extend(validate_report_dict(report, loc))
    return ValidationResult(valid=len(errors) == 0, errors=errors, report_count=len(reports))


def validate_file(path: Path) -> ValidationResult:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return validate_csv(path)
    if suffix in (".json", ".jsonl"):
        if suffix == ".jsonl":
            return _validate_jsonl(path)
        return validate_json(path)
    return ValidationResult(
        valid=False,
        errors=[ValidationError(str(path), "僅支援 .csv、.json、.jsonl")],
    )


def _validate_jsonl(path: Path) -> ValidationResult:
    import json

    errors: list[ValidationError] = []
    count = 0
    with path.open(encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            count += 1
            try:
                report = json.loads(line)
            except json.JSONDecodeError as exc:
                errors.append(ValidationError(f"{path.name}:L{line_no}", str(exc)))
                continue
            errors.extend(validate_report_dict(report, f"{path.name}:L{line_no}"))
    return ValidationResult(valid=len(errors) == 0, errors=errors, report_count=count)

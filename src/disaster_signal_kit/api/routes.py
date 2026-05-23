"""API 路由 — 僅委派至既有 service。"""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any

import json

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field, ValidationError as PydanticValidationError

from disaster_signal_kit.config import DEFAULT_GRID_SIZE_M
from disaster_signal_kit.models.hotspot import HotspotAnalysis
from disaster_signal_kit.models.report import NormalizedReportBundle
from disaster_signal_kit.services.analyze import analyze_bundle
from disaster_signal_kit.services.export_geojson import hotspots_to_geojson
from disaster_signal_kit.services.normalize import normalize_file, normalize_reports
from disaster_signal_kit.services.validate import validate_file, validate_reports

router = APIRouter()


# --- Request / Response schemas（API 專用，非業務邏輯）---


class ValidationErrorItem(BaseModel):
    location: str
    message: str


class ValidateReportsRequest(BaseModel):
    reports: list[dict[str, Any]] = Field(
        ...,
        description="通報列表；亦可傳入單筆物件包在陣列中",
        min_length=1,
    )


class ValidateReportsResponse(BaseModel):
    valid: bool
    report_count: int
    errors: list[ValidationErrorItem] = Field(default_factory=list)


class NormalizeReportsRequest(BaseModel):
    reports: list[dict[str, Any]] = Field(..., min_length=1)


class HotspotAnalysisOptions(BaseModel):
    grid_size_m: int = Field(default=DEFAULT_GRID_SIZE_M, ge=50, le=5000)


class HotspotAnalysisRequest(BaseModel):
    reports: list[dict[str, Any]] | None = Field(
        default=None,
        description="原始通報列表（將先正規化再分析）",
    )
    normalized: NormalizedReportBundle | None = Field(
        default=None,
        description="已正規化 bundle（與 reports 二擇一）",
    )
    options: HotspotAnalysisOptions = Field(default_factory=HotspotAnalysisOptions)


def _validation_response(result) -> ValidateReportsResponse:
    return ValidateReportsResponse(
        valid=result.valid,
        report_count=result.report_count,
        errors=[
            ValidationErrorItem(location=e.location, message=e.message) for e in result.errors
        ],
    )


async def _save_bytes(content: bytes, suffix: str) -> Path:
    if not content:
        raise HTTPException(status_code=400, detail="上傳檔案為空")
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    path = Path(tmp.name)
    tmp.write(content)
    tmp.close()
    return path


async def _read_upload_from_request(request: Request) -> tuple[bytes, str] | None:
    content_type = request.headers.get("content-type", "")
    if "multipart/form-data" not in content_type:
        return None
    form = await request.form()
    upload = form.get("file")
    if upload is None:
        return None
    filename = getattr(upload, "filename", "") or "upload.bin"
    data = await upload.read()
    return data, Path(filename).suffix.lower()


# --- Endpoints ---


@router.get("/health", tags=["system"])
def health() -> dict[str, str]:
    from disaster_signal_kit import __version__

    return {"status": "ok", "version": __version__}


@router.post(
    "/api/v1/reports/validate",
    response_model=ValidateReportsResponse,
    tags=["reports"],
    summary="驗證通報",
)
async def api_validate_reports(request: Request) -> ValidateReportsResponse:
    """
    驗證通報欄位與合法值。

    - **JSON body**：`{"reports": [...]}`
    - **檔案上傳**：`multipart/form-data` 欄位 `file`
    """
    upload = await _read_upload_from_request(request)
    if upload is not None:
        data, suffix = upload
        if suffix not in (".csv", ".json", ".jsonl"):
            raise HTTPException(status_code=400, detail="檔案須為 .csv、.json 或 .jsonl")
        path = await _save_bytes(data, suffix)
        try:
            result = validate_file(path)
        finally:
            path.unlink(missing_ok=True)
        return _validation_response(result)

    try:
        payload = await request.json()
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail="無效的 JSON") from exc

    try:
        body = ValidateReportsRequest.model_validate(payload)
    except PydanticValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors()) from exc

    result = validate_reports(body.reports)
    return _validation_response(result)


@router.post(
    "/api/v1/reports/normalize",
    tags=["reports"],
    summary="正規化通報",
)
async def api_normalize_reports(request: Request) -> dict[str, Any]:
    """
    將通報轉為標準 `DisasterReport` JSON bundle。

    - **JSON body**：`{"reports": [...]}`
    - **檔案上傳**：CSV / JSON
    """
    warnings: list[str] = []

    upload = await _read_upload_from_request(request)
    if upload is not None:
        data, suffix = upload
        if suffix not in (".csv", ".json"):
            raise HTTPException(status_code=400, detail="檔案須為 .csv 或 .json")
        path = await _save_bytes(data, suffix)
        try:
            bundle, warnings = normalize_file(path)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        finally:
            path.unlink(missing_ok=True)
    else:
        try:
            payload = await request.json()
        except json.JSONDecodeError as exc:
            raise HTTPException(status_code=400, detail="無效的 JSON") from exc
        try:
            body = NormalizeReportsRequest.model_validate(payload)
        except PydanticValidationError as exc:
            raise HTTPException(status_code=422, detail=exc.errors()) from exc

        val = validate_reports(body.reports)
        if not val.valid:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "通報驗證失敗",
                    "errors": [
                        {"location": e.location, "message": e.message} for e in val.errors
                    ],
                },
            )
        try:
            bundle = normalize_reports(body.reports, source="api")
        except (ValueError, KeyError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    payload = bundle.model_dump()
    if warnings:
        payload["warnings"] = warnings
    return payload


@router.post(
    "/api/v1/analysis/hotspots",
    response_model=HotspotAnalysis,
    tags=["analysis"],
    summary="熱區與風險分析",
)
def api_analyze_hotspots(body: HotspotAnalysisRequest) -> HotspotAnalysis:
    """
    執行 Lite Rule 熱區分析。

    提供 `reports`（將正規化）或 `normalized` bundle 其一即可。
    """
    grid_m = body.options.grid_size_m

    if body.normalized is not None:
        bundle = body.normalized
    elif body.reports:
        val = validate_reports(body.reports)
        if not val.valid:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "通報驗證失敗",
                    "errors": [{"location": e.location, "message": e.message} for e in val.errors],
                },
            )
        try:
            bundle = normalize_reports(body.reports, source="api")
        except (ValueError, KeyError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    else:
        raise HTTPException(status_code=400, detail="請提供 reports 或 normalized")

    return analyze_bundle(bundle, grid_size_m=grid_m)


@router.post(
    "/api/v1/export/geojson",
    tags=["export"],
    summary="匯出 GeoJSON",
)
def api_export_geojson(analysis: HotspotAnalysis) -> dict[str, Any]:
    """將 `hotspots.json` 結構轉為 GeoJSON FeatureCollection（僅含 is_hotspot 格網）。"""
    return hotspots_to_geojson(analysis)

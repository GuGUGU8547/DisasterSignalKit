"""共用工具：時間、網格、檔案讀寫。"""

from __future__ import annotations

import csv
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

TAIPEI_TZ = timezone(timedelta(hours=8))

# 台灣區域近似：1 度緯度 ≈ 111320 m；經度依緯度縮放
METERS_PER_DEG_LAT = 111_320.0


def parse_datetime(value: str) -> datetime:
    value = value.strip()
    for fmt in (
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M",
    ):
        try:
            dt = datetime.strptime(value.replace("+08:00", "").strip(), fmt.replace("%z", ""))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=TAIPEI_TZ)
            return dt
        except ValueError:
            continue
    raise ValueError(f"無法解析時間：{value!r}")


def format_datetime_iso(dt: datetime) -> str:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=TAIPEI_TZ)
    else:
        dt = dt.astimezone(TAIPEI_TZ)
    return dt.strftime("%Y-%m-%dT%H:%M:%S+08:00")


def now_iso() -> str:
    return format_datetime_iso(datetime.now(TAIPEI_TZ))


def round_coord(value: float) -> float:
    return round(value, 6)


def cell_id_from_coords(lat: float, lon: float, grid_size_m: int) -> str:
    lat_m = lat * METERS_PER_DEG_LAT
    lon_m = lon * METERS_PER_DEG_LAT * math.cos(math.radians(lat))
    gx = int(math.floor(lat_m / grid_size_m))
    gy = int(math.floor(lon_m / grid_size_m))
    return f"cell_{gx}_{gy}"


def cell_center_from_id(cell_id: str, grid_size_m: int) -> tuple[float, float]:
    parts = cell_id.replace("cell_", "").split("_")
    gx, gy = int(parts[0]), int(parts[1])
    center_lat_m = (gx + 0.5) * grid_size_m
    center_lon_m = (gy + 0.5) * grid_size_m
    center_lat = center_lat_m / METERS_PER_DEG_LAT
    # 以格心緯度反算經度比例
    center_lon = center_lon_m / (METERS_PER_DEG_LAT * math.cos(math.radians(center_lat)))
    return round_coord(center_lat), round_coord(center_lon)


def cell_bounds_polygon(
    cell_id: str,
    grid_size_m: int,
) -> list[list[float]]:
    """回傳 GeoJSON Polygon 座標環 [lon, lat]。"""
    parts = cell_id.replace("cell_", "").split("_")
    gx, gy = int(parts[0]), int(parts[1])
    lat_m0 = gx * grid_size_m
    lat_m1 = (gx + 1) * grid_size_m
    lon_m0 = gy * grid_size_m
    lon_m1 = (gy + 1) * grid_size_m
    center_lat = ((lat_m0 + lat_m1) / 2) / METERS_PER_DEG_LAT
    scale = METERS_PER_DEG_LAT * math.cos(math.radians(center_lat))
    corners = [
        (lat_m0 / METERS_PER_DEG_LAT, lon_m0 / scale),
        (lat_m0 / METERS_PER_DEG_LAT, lon_m1 / scale),
        (lat_m1 / METERS_PER_DEG_LAT, lon_m1 / scale),
        (lat_m1 / METERS_PER_DEG_LAT, lon_m0 / scale),
        (lat_m0 / METERS_PER_DEG_LAT, lon_m0 / scale),
    ]
    return [[round_coord(lon), round_coord(lat)] for lat, lon in corners]


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return [dict(row) for row in reader]


def load_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def extract_reports_from_json(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        if "reports" in data:
            return data["reports"]
        if "report_id" in data:
            return [data]
    raise ValueError("JSON 格式須為陣列、{reports: [...]} 或單筆通報物件")

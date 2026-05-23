# Input / Process / Output

DisasterSignalKit MVP 資料流與欄位對照。  
**規格以 [SDD_DisasterSignalKit_MVP_v0.1.md](./SDD_DisasterSignalKit_MVP_v0.1.md) 為準**（v1.1.0）。

---

## 總覽

```mermaid
flowchart LR
    A[sample_reports.csv] --> B[normalize]
    B --> C[normalized_reports.json]
    C --> D[analyze]
    D --> E[hotspots.json]
    E --> F[export-geojson]
    F --> G[hotspots.geojson]
    E --> H[export-csv]
    H --> I[hotspots.csv]
    E --> V[viewer/ Demo]
    G --> V
    C --> V
```

---

## Input

### 1. 原始 CSV（`data/sample_reports.csv`）

| 欄位 | 型別 | 必填 | 說明 |
|------|------|------|------|
| `report_id` | string | 是 | 唯一識別 |
| `reported_at` | string | 是 | `YYYY-MM-DD HH:MM` 或 ISO 8601 |
| `latitude` | number | 是 | WGS84 緯度 -90～90 |
| `longitude` | number | 是 | WGS84 經度 -180～180 |
| `hazard_type` | string | 是 | 見下方枚舉 |
| `severity` | integer | 是 | 嚴重度 1～5 |
| `needs` | string | 否 | 以 `\|` 分隔，如 `water\|food` |
| `description` | string | 否 | 自由文字 |
| `reporter_role` | string | 否 | citizen / volunteer / field_staff |
| `status` | string | 否 | open / in_progress / resolved |

**情境**：2025 年 9 月花蓮馬太鞍溪堰塞湖模擬通報（光復鄉、馬太鞍溪、萬榮、鳳林一帶）。

**`hazard_type` 枚舉（主軸）**：`flood`, `landslide`, `road_blocked`, `shelter`, `medical`, `communication_outage`（另相容 `earthquake`, `fire`, `wind`, `other`）

**`needs` 合法值**（正規化後為陣列）：`water`, `food`, `medical`, `shelter`, `rescue`, `road_clearance`, `communication`, `information`（另相容 `equipment`, `volunteer`, `other`）

**欄位別名**：`disaster_type`→`hazard_type`、`need_level`→`severity`、`need_category`→單一 needs

### 2. 其他輸入

- JSON：`{"reports": [...]}` 或 `normalized_reports.json` bundle
- API / CLI：CSV、JSON、JSONL

---

## Process

### P1 — Validate

- 必填欄位、lat/lng、`severity` 1–5、`hazard_type`、`needs` 合法值

### P2 — Normalize

| 步驟 | 說明 |
|------|------|
| 欄位對應 | 別名 → 標準欄位 |
| `needs` | `water\|food` → `["water","food"]` |
| 時間 | ISO 8601 `+08:00` |
| 座標 | 小數第 6 位 |
| 去重 | 相同 `report_id` 保留最後一筆（CSV） |

### P3 — Analyze

| 步驟 | 說明 |
|------|------|
| 網格化 | 預設 `grid_size_m=500` |
| 分量 | severity / density / need_intensity / freshness |
| `risk_score` | 加權合計（見 [scoring-rules.md](./scoring-rules.md)） |
| `risk_level` | green / yellow / orange / red |
| `is_hotspot` | `risk_score >= 40` 且 `report_count >= 2` |

### P4 — Export

- **GeoJSON**：僅 `is_hotspot=true` 之 Polygon
- **CSV**：所有 grid cells

---

## Output

### 1. `normalized_reports.json`

```json
{
  "schema_version": "1.1.0",
  "generated_at": "2026-05-20T08:15:00+08:00",
  "source": "data/sample_reports.csv",
  "report_count": 12,
  "reports": [ /* DisasterReport[] */ ]
}
```

### 2. `hotspots.json`

`meta` + `cells[]`（含 `risk_score`、`risk_level`、四項分量分數）

### 3. `hotspots.geojson`

`FeatureCollection`，熱區 Polygon + properties

### 4. `hotspots.csv`

| 欄位 | 說明 |
|------|------|
| `cell_id` | 網格識別 |
| `center_lat`, `center_lon` | 格心 |
| `report_count` | 通報數 |
| `avg_severity` | 平均嚴重度 |
| `risk_score` | 0–100 |
| `risk_level` | green / yellow / orange / red |
| `is_hotspot` | 是否熱區 |
| `hazard_types`, `all_needs` | 分號分隔 |

---

## 檔案路徑慣例

| 階段 | 路徑 |
|------|------|
| 輸入 | `data/sample_reports.csv` |
| 正規化 | `output/normalized_reports.json` |
| 分析 | `output/hotspots.json` |
| GeoJSON | `output/hotspots.geojson` |
| CSV | `output/hotspots.csv` |
| 靜態檢視 | `viewer/index.html`（需 `http.server`） |

```bash
python -m disaster_signal_kit.cli.main demo --input data/sample_reports.csv --output output/
python -m http.server 8080
# http://localhost:8080/viewer/
```

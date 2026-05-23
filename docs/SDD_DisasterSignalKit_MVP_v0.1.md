# SDD_DisasterSignalKit_MVP_v0.1

| 項目 | 內容 |
|------|------|
| 專案名稱 | DisasterSignalKit |
| 文件版本 | MVP v0.1（規格 v1.1.1） |
| 程式版本 | 0.1.0 |
| 計分規則 | 1.1.0 |
| 最後更新 | 2026-05-23 |
| 狀態 | **已對齊目前 MVP 實作與 GitHub 提交策略** |

---

## 1. 文件目的

本軟體設計文件（SDD）定義 DisasterSignalKit **MVP v0.1** 之完整規格，作為開發、驗收、參賽提交與 README 之**單一依據**，涵蓋：

| 範疇 | 說明 |
|------|------|
| **系統定位** | 防災通報標準化與風險熱區分析**元件**（非平台） |
| **功能邊界** | In Scope / Out of Scope |
| **資料流** | Source → Process → Generated Output → Viewer |
| **CLI / API / Viewer** | 介面與行為規格 |
| **產出檔案** | 四種 Generated Output 契約 |
| **GitHub 提交規則** | Source vs Generated vs Submission Artifacts |
| **驗收條件** | DoD（功能、可重現、文件、安全） |
| **開源與智財** | Clean-room、MIT、中英文聲明 |

**相關文件**： [input-process-output.md](./input-process-output.md)、[scoring-rules.md](./scoring-rules.md)、[ai-usage-and-limitations.md](./ai-usage-and-limitations.md)、[PUBLIC_REPO_SECURITY.md](./PUBLIC_REPO_SECURITY.md)、[RELEASE_CHECKLIST_DisasterSignalKit_v0.1.md](./RELEASE_CHECKLIST_DisasterSignalKit_v0.1.md)

---

## 2. 作品定位

**DisasterSignalKit** 是「**防災通報標準化與風險熱區分析元件**」，**不是**完整防災平台、官方災情發布系統或派工調度系統。

### 2.1 核心價值

1. 接收民眾、志工、現場人員或上游系統匯出之災情資料（CSV / JSON）
2. 將資料**標準化**為 `DisasterReport` JSON（統一時間、座標、`hazard_type`、`severity`、`needs[]`）
3. 依地點（網格）、時間、災害類型、嚴重度、通報密度與需求強度進行 **Lite 風險分析**（可手算、可稽核）
4. 輸出 **JSON / GeoJSON / CSV**，供地圖、儀表板、試算表或下游系統串接
5. 提供 **Demo Viewer**（靜態展示層），協助評審與開發者快速理解分析結果
6. 可被其他防災流程、GIS 工具或公民科技專案**拼裝**整合

### 2.2 核心 vs 展示層（重要）

| 層級 | 內容 | 是否核心 |
|------|------|----------|
| **核心元件** | CLI、`dsk` 指令、FastAPI、`services/`、Lite Rule、`schemas/`、標準輸出契約 | **是** |
| **Demo Viewer** | `viewer/` 靜態 HTML/JS，讀取 `output/` 展示圖表與地圖 | **否**（展示層） |

> **Demo Viewer 是展示層，不是核心平台。** 移除 Viewer 不影響通報標準化與熱區分析能力；評審驗收應以 `dsk demo` 產出與 Schema 為準，Viewer 為輔助理解。

---

## 3. 競賽情境與問題描述

### 3.1 參考情境：2025 年 9 月花蓮馬太鞍溪堰塞湖災害

堰塞湖、溢流、淹水、道路中斷與通訊受阻等情況下，第一時間與持續 72 小時內通報量激增，且來源高度分散。

### 3.2 現場痛點

| 痛點 | 說明 |
|------|------|
| 通報來源分散 | LINE、電話、試算表、空拍圖文字並存 |
| 資料格式不一致 | 災害類型、嚴重度、需求欄位各團隊自定義 |
| 難以彙整 | 災情、需求、資源資訊無法機器合併 |
| 缺少標準交換格式 | 難以餵給地圖、BI、下游系統 |
| 缺少輕量熱區工具 | 難以客觀說明支援先後（且需可解釋） |

### 3.3 本專案如何回應

| 回應 | 實作 |
|------|------|
| 統一欄位 | `DisasterReport` + JSON Schema |
| 標準化輸出 | `normalized_reports.json` |
| 可解釋風險評分 | Lite Rule v1.1.0（[scoring-rules.md](./scoring-rules.md)） |
| GeoJSON 地圖資料 | `hotspots.geojson` |
| CSV 試算表／系統 | `hotspots.csv` |
| 快速展示驗證 | Demo Viewer（讀取 `output/`） |

> `data/sample_reports.csv` 為**花蓮馬太鞍溪情境模擬資料**（光復鄉、馬太鞍溪、萬榮、鳳林一帶），**不含真實個資、電話或精確住址**，**不代表**官方災情紀錄。

---

## 4. Persona

### 4.1 在地居民／受災戶

| 項目 | 內容 |
|------|------|
| 主要任務 | 回報災情、撤離與物資需求 |
| 面臨問題 | 不知回報是否被採用、格式不明 |
| 協助方式 | 上游表單對齊 Schema 即可進入標準管線；**MVP 不提供**居民端 App |

### 4.2 志工／現場協作人員

| 項目 | 內容 |
|------|------|
| 主要任務 | 勘災、登打試算表、彙整通報 |
| 面臨問題 | CSV 欄位混亂、`water\|food\|medical` 難以解析 |
| 協助方式 | `dsk validate` / `dsk normalize`；`needs` 管線分隔轉陣列 |

### 4.3 地方公所／應變中心人員

| 項目 | 內容 |
|------|------|
| 主要任務 | 掌握熱點區域與支援優先順序 |
| 面臨問題 | 缺乏客觀排序、難接軌地圖 |
| 協助方式 | `hotspots.json` / GeoJSON；Viewer 圖表與地圖；**非官方災區認定** |

### 4.4 公民科技開發者／系統整合者

| 項目 | 內容 |
|------|------|
| 主要任務 | 嵌入既有通報、地圖、儀表板流程 |
| 面臨問題 | 每案自建格式、整合成本高 |
| 協助方式 | Schema、CLI、REST API、`dsk demo` 可重現管線 |

---

## 5. 元件功能邊界

### 5.1 In Scope（MVP 已完成）

| 功能 | 狀態 |
|------|------|
| CSV 匯入 | ✅ |
| 通報資料標準化 | ✅ |
| 欄位驗證 | ✅ |
| `needs` 欄位解析（`\|` → array） | ✅ |
| Lite 風險評分 | ✅ |
| Grid-based hotspot 分析（500 m） | ✅ |
| JSON 輸出 | ✅ |
| GeoJSON 輸出 | ✅ |
| CSV 輸出 | ✅ |
| CLI `demo` 一鍵管線 | ✅ |
| 靜態 Demo Viewer | ✅ |
| README Quick Start | ✅ |
| JSON Schema v1.1.0 | ✅ |
| REST API（5 端點） | ✅ |
| 花蓮情境 `sample_reports.csv` | ✅ |
| pytest 整合測試 | ✅ |

### 5.2 Out of Scope（明確排除）

- 完整防災指揮平台（**含**正式營運級前端應變系統）
- 官方災情判定、政府系統自動對接認定
- 自動派工、物資調度、志工排班
- 身分認證與權限管理
- 資料庫、訊息佇列持久化
- 即時通訊機器人（LINE Bot 等）
- 即時資料串流（streaming）
- 黑箱 AI／ML 風險決策
- 私有 DLL、商用核心原始碼、私有演算法、內部模型、商用實作
- **Demo Viewer 不代表正式應變平台**（僅展示已產生之 `output/`）

---

## 6. 系統架構概述

### 6.1 產物分類（四類）

| 類別 | 說明 | 是否提交 GitHub |
|------|------|-----------------|
| **Source Files** | 原始碼、文件、樣本 CSV、Schema、Viewer 原始檔 | **是** |
| **Generated Output** | `dsk demo` 產生之 `output/*.{json,geojson,csv}` | **否** |
| **Demo Viewer** | `viewer/` 靜態頁（讀取 Generated Output） | **是**（原始檔） |
| **Submission Artifacts** | README、SDD、可選截圖、LICENSE | **是** |

### 6.2 端到端流程（文字）

```
data/sample_reports.csv          [Source File — 提交]
    → CLI validate / normalize
    → output/normalized_reports.json    [Generated — 不提交]
    → CLI analyze
    → output/hotspots.json              [Generated — 不提交]
    → export geojson / csv
    → output/hotspots.geojson           [Generated — 不提交]
    → output/hotspots.csv               [Generated — 不提交]
    → viewer/index.html 讀取 output     [Viewer — 提交原始檔]
    → 圖表 / 地圖 / 表格展示
    → 外部系統 / 地圖 / 儀表板（可選整合）
```

### 6.3 Mermaid 架構圖

```mermaid
flowchart LR
    CSV["CSV Input\nsample_reports.csv\n(Source File)"]
    VAL["Validate"]
    NORM["Normalize"]
    ANA["Analyze Hotspot\nLite Rule"]
    EXP["Export JSON\nGeoJSON CSV"]
    GEN["Generated Output\noutput/"]
    VWR["Demo Viewer\nviewer/"]
    EXT["External System\nMap Dashboard"]

    CSV --> VAL --> NORM --> ANA --> EXP --> GEN
    GEN --> VWR
    GEN --> EXT
    EXP --> EXT
```

### 6.4 邏輯分層

```
┌─────────────────────────────────────────────────────────┐
│  Visualization：viewer/（讀取 output，無業務邏輯）       │
├─────────────────────────────────────────────────────────┤
│  介面層：CLI (Typer)  │  REST API (FastAPI)            │
├─────────────────────────────────────────────────────────┤
│  服務層：validate │ normalize │ analyze │ export_*     │
├─────────────────────────────────────────────────────────┤
│  領域層：scoring.py │ models (Pydantic)                  │
├─────────────────────────────────────────────────────────┤
│  契約層：schemas/*.json │ Generated Output（本機）      │
└─────────────────────────────────────────────────────────┘
```

---

## 7. Input / Process / Output

### 7.1 Input

#### Source File（提交至 GitHub）

| 檔案 | 說明 |
|------|------|
| `data/sample_reports.csv` | **Source File**；16 筆花蓮馬太鞍溪**模擬**通報 |

| 欄位 | 型別 | 必填 | 說明 |
|------|------|------|------|
| `report_id` | string | 是 | 如 `HLA-001` |
| `reported_at` | string | 是 | `YYYY-MM-DD HH:MM` 或 ISO 8601 |
| `latitude` | number | 是 | WGS84 |
| `longitude` | number | 是 | WGS84 |
| `hazard_type` | enum | 是 | 見 §11 / Schema |
| `severity` | int 1–5 | 是 | 嚴重度 |
| `needs` | string | 否 | `water\|food\|medical` 等 |
| `description` | string | 否 | 區域級描述，無精確住址 |
| `reporter_role` | enum | 否 | citizen / volunteer / field_staff |
| `status` | enum | 否 | open / in_progress / resolved |

另支援 JSON / JSONL（CLI、API）。

### 7.2 Process

| # | 步驟 | 模組 |
|---|------|------|
| 1 | 讀取 CSV | `read_csv_rows` |
| 2 | 欄位驗證 | `validate_report_dict` |
| 3 | `needs` 拆分為 array | `normalize_csv_row` |
| 4 | 時間 ISO 8601 `+08:00` | `parse_datetime` / `format_datetime_iso` |
| 5 | 座標合法性 | validate |
| 6 | 空間分群 `grid_size_m` | `cell_id_from_coords`（預設 500 m） |
| 7–10 | 四項分量分數 | `scoring.py` |
| 11 | `risk_score` 加權 | `compute_risk_score` |
| 12 | `risk_level` | `risk_level_from_score` |
| 13 | `is_hotspot` | `is_hotspot` |
| 14 | 產出 JSON / GeoJSON / CSV | `write_json` / `export_*` |
| 15 | Viewer 讀取展示 | `viewer/app.js`（無寫入） |

### 7.3 Output（Generated Output — 不提交）

下列檔案為 **Generated Artifacts**，由評審／開發者在本機執行 `demo` **自行產生**，**不納入公開 Git 版本庫**：

| 檔案 | 格式 | 用途 |
|------|------|------|
| `output/normalized_reports.json` | JSON | 標準化通報 bundle |
| `output/hotspots.json` | JSON | 熱區分析完整結果 |
| `output/hotspots.geojson` | GeoJSON | 熱區 Polygon（`is_hotspot=true`） |
| `output/hotspots.csv` | CSV | 全 grid cells 扁平表 |

**保留於 repo**：`output/.gitkeep`（提示目錄用途，不含資料）。

**原因**：見 §8.2。

---

## 8. GitHub 提交策略與產物管理

### 8.1 Source Files — 需要提交

| 路徑 | 說明 |
|------|------|
| `README.md` | 專案說明、Quick Start |
| `LICENSE` | MIT |
| `pyproject.toml` | 依賴與 `dsk` 入口 |
| `src/disaster_signal_kit/` | 核心原始碼 |
| `data/sample_reports.csv` | 花蓮情境 Source File |
| `schemas/` | JSON Schema 契約 |
| `docs/` | SDD、規則、安全、Release 清單 |
| `viewer/` | Demo Viewer 原始檔 |
| `tests/` | pytest |
| `output/.gitkeep` | 保留空目錄 |
| `.gitignore` | 含 Generated Output 排除規則 |

### 8.2 Generated Output — 不提交

```
output/*.json
output/*.geojson
output/*.csv
```

（實作上 `.gitignore` 使用 `output/*` + `!output/.gitkeep`）

**原因**：

1. 避免產出檔與程式版本不同步、誤導評審
2. 證明 MVP **可重現**（評審自行 `demo`）
3. 符合 generated artifacts 不提交的開源實務
4. 保持 repo 精簡、避免本機路徑殘留

### 8.3 Demo Screenshot — 可選（Submission Artifacts）

| 路徑 | 用途 |
|------|------|
| `docs/screenshots/demo-viewer.png` | 評審未執行前快速理解 Viewer（**可選**，非必要） |

### 8.4 `.gitignore` 最低要求

專案 `.gitignore` **應**包含（與本 SDD 一致）：

```gitignore
output/*
!output/.gitkeep

__pycache__/
.pytest_cache/
*.pyc
.venv/
venv/

*.dll
*.pdb
*.exe
*.nupkg
bin/
obj/
.vs/

.env
*.key
*.pem
```

---

## 9. Demo Reproducibility 規格

評審或開發者依下列步驟**必可**在本機重現 `output/` 與 Viewer。

### Step 1：安裝依賴

```bash
python -m venv .venv
.venv\Scripts\activate    # Windows
pip install -e ".[dev]"
```

（專案以 `pyproject.toml` 管理；無獨立 `requirements.txt`。）

### Step 2：執行 demo

```bash
python -m disaster_signal_kit.cli.main demo --input data/sample_reports.csv --output output/
```

### Step 3：確認產物

應產生：

- `output/normalized_reports.json`
- `output/hotspots.json`
- `output/hotspots.geojson`
- `output/hotspots.csv`

**查核參考**（花蓮情境，2026-05-23）：16 筆通報、約 6 個 grid cells、數個 `is_hotspot=true`（實際數值以本機執行為準）。

### Step 4：啟動 Viewer

於**專案根目錄**：

```bash
python -m http.server 8080
```

開啟：**http://localhost:8080/viewer/**

> 不可使用 `file://` 直接開啟 HTML（瀏覽器 CORS 會阻擋 `fetch`）。

### Step 5：Viewer 驗收畫面

應可見：

- [x] Summary Cards（通報數、cell 數、hotspot 數、最高 risk_score / risk_level）
- [x] 風險等級分布長條圖（grid cells）
- [x] 災害類型分布長條圖（通報）
- [x] 需求類型分布長條圖（通報 needs）
- [x] Leaflet 熱區地圖（GeoJSON Polygon + 格心標記）
- [x] Hotspot / Grid Cell 表格（含 `priority_rank` 展示欄）

若 `output/` 不存在，Viewer 顯示錯誤提示：請先執行 demo。

---

## 10. Demo Viewer 規格

### 10.1 定位

| 項目 | 說明 |
|------|------|
| 類型 | **Visualization / Demo Layer** |
| 路徑 | `viewer/index.html`, `viewer/app.js`, `viewer/style.css` |
| 技術 | Chart.js、Leaflet（CDN）；無 bundler、無後端 |

### 10.2 資料來源（執行期 fetch）

| 路徑 | 必載 | 用途 |
|------|------|------|
| `../output/hotspots.json` | 是 | 摘要、圖表、表格 |
| `../output/normalized_reports.json` | 是 | 災害類型、needs 圖表 |
| `../output/hotspots.geojson` | 是（失敗則空圖層） | Leaflet 熱區 |
| `../output/hotspots.csv` | **否** | Viewer **未**載入；請用試算表開啟 |

### 10.3 功能清單

- 總通報數、grid cell 數、hotspot 數
- 最高 `risk_score`、最高 `risk_level`
- 風險等級分布圖（cells）
- 災害類型分布圖（reports）
- 需求類型分布圖（reports）
- Leaflet 顯示 GeoJSON 熱區多邊形（依 `risk_level` 著色）
- Grid Cell 表格；`priority_rank` 為 **Viewer 依 `risk_score` 降序編號**，**不**寫入 `hotspots.json`

### 10.4 限制

- 不寫入、不修改資料
- 不連接資料庫、不登入
- 不做派工、不做官方判定
- 僅讀取本機 `output/`（HTTP 服務下）

### 10.5 錯誤處理

當 `fetch` 失敗或 `output/` 缺失時，顯示橫幅提示：請先執行 demo 並以 `python -m http.server 8080` 開啟。

---

## 11. 資料模型

### 11.1 DisasterReport

| 欄位 | 型別 | 必填 | 說明 | 範例 |
|------|------|------|------|------|
| `report_id` | string | 是 | 唯一 ID | `HLA-001` |
| `reported_at` | string | 是 | ISO 8601 | `2025-09-23T06:30:00+08:00` |
| `latitude` | float | 是 | -90~90 | `23.6552` |
| `longitude` | float | 是 | -180~180 | `121.3985` |
| `hazard_type` | string | 是 | 見 Schema | `flood` |
| `severity` | int | 是 | 1–5 | `5` |
| `needs` | string[] | 否 | 需求列表 | `["water","rescue"]` |
| `description` | string | 否 | ≤500 字 | 區域災情描述 |
| `reporter_role` | string | 否 | 角色 | `field_staff` |
| `status` | string | 否 | 狀態 | `open` |
| `source` | string | 否 | 來源標記 | `csv_import` |

**`hazard_type`（情境主軸）**：`flood`, `landslide`, `road_blocked`, `shelter`, `medical`, `communication_outage`；另相容 `earthquake`, `fire`, `wind`, `other`。

**`needs`**：`water`, `food`, `medical`, `shelter`, `rescue`, `road_clearance`, `communication`, `information` 等。

### 11.2 HotspotCell

| 欄位 | 型別 | 說明 |
|------|------|------|
| `cell_id` | string | 網格 ID |
| `center_lat` | float | 格心緯度 |
| `center_lon` | float | 格心經度 |
| `report_count` | int | 通報數 |
| `avg_severity` | float | 平均嚴重度 |
| `hazard_types` | string[] | 不重複災害類型 |
| `all_needs` | string[] | 需求聯集 |
| `severity_score` | float | 分量 0–100 |
| `report_density_score` | float | 分量 0–100 |
| `need_intensity_score` | float | 分量 0–100 |
| `freshness_score` | float | 分量 0–100 |
| `risk_score` | int | 0–100 |
| `risk_level` | string | green / yellow / orange / red |
| `is_hotspot` | bool | 熱區標記 |
| `report_ids` | string[] | 落入該格之 ID |
| `priority_rank` | int | **僅 Viewer 展示**；**未**實作於 JSON 輸出（Planned：v0.2 可選寫入） |

---

## 12. JSON Schema 規格

| 檔案 | 狀態 | 用途 |
|------|------|------|
| `schemas/disaster-report.schema.json` | ✅ v1.1.0 | 單筆通報契約 |
| `schemas/hotspot-analysis.schema.json` | ✅ v1.1.0 | 熱區分析輸出 |

用途：資料交換、外部整合、評審理解 I/O。

### 12.1 TODO

| ID | 項目 | 版本 |
|----|------|------|
| SCH-1 | CLI/API 可選 `--schema-validate` 強制 JSON Schema | v0.2 |
| SCH-2 | `priority_rank` 是否納入 HotspotCell schema | v0.2 討論 |

執行期主要使用 Pydantic + `validate_report_dict`，與 Schema **已對齊** hazard_type / needs 擴充。

---

## 13. Lite Scoring Rules

權威公式見 [scoring-rules.md](./scoring-rules.md)。以下與 **程式一致**。

### 13.1 risk_score

```
risk_score = round(
  severity_score       × 0.35
+ report_density_score × 0.25
+ need_intensity_score × 0.25
+ freshness_score      × 0.15
)
```

| 分量 | 含義 |
|------|------|
| `severity_score` | 格內平均 `severity`（1–5）線性轉 0–100 |
| `report_density_score` | 同格通報數 × 15，上限 100 |
| `need_intensity_score` | 平均每筆 `needs` 數量，3 項視為滿分 |
| `freshness_score` | 相對資料集最新通報之時間新鮮度 |

### 13.2 risk_level

| risk_score | risk_level |
|------------|------------|
| 0–39 | `green` |
| 40–59 | `yellow` |
| 60–79 | `orange` |
| 80–100 | `red` |

### 13.3 is_hotspot（實作）

```
is_hotspot = (risk_score >= 40) AND (report_count >= 2)
```

**非**「report_count >= 3 且 risk_level >= orange」。單點高風險但僅 1 筆通報 → `is_hotspot = false`。

---

## 14. API Endpoint 規劃

**整體狀態：MVP 已實作**（`api/main.py`、`api/routes.py`）

| 方法 | 路徑 | 狀態 | 用途 |
|------|------|------|------|
| GET | `/health` | **Implemented** | 健康檢查 |
| POST | `/api/v1/reports/validate` | **Implemented** | 驗證通報 |
| POST | `/api/v1/reports/normalize` | **Implemented** | 正規化 |
| POST | `/api/v1/analysis/hotspots` | **Implemented** | 熱區分析 |
| POST | `/api/v1/export/geojson` | **Implemented** | 匯出 GeoJSON |

啟動：`uvicorn disaster_signal_kit.api.main:app --reload --port 8000`  
文件：http://127.0.0.1:8000/docs

**備註**：API **不**產 `hotspots.csv`；完整四檔請用 CLI `demo`。API 不寫入 `output/` 目錄。

---

## 15. CLI 指令規格

| 指令 | 狀態 | 說明 |
|------|------|------|
| `dsk validate` | ✅ | 驗證 CSV/JSON |
| `dsk normalize` | ✅ | 正規化 |
| `dsk analyze` | ✅ | 熱區分析 |
| `dsk export-geojson` | ✅ | 匯出 GeoJSON |
| `dsk demo` | ✅ | 完整管線 |

### 15.1 Demo 指令（正式）

```bash
python -m disaster_signal_kit.cli.main demo --input data/sample_reports.csv --output output/
```

產生（Generated Output，不提交）：

- `output/normalized_reports.json`
- `output/hotspots.json`
- `output/hotspots.geojson`
- `output/hotspots.csv`

---

## 16. MVP 驗收條件（DoD）

### 16.1 功能驗收

- [x] `data/sample_reports.csv` → `output/normalized_reports.json`
- [x] → `output/hotspots.json`
- [x] → `output/hotspots.geojson`
- [x] → `output/hotspots.csv`
- [x] Viewer 可讀取 output 並展示圖表與地圖
- [x] 每 cell 具 `risk_score`、`risk_level`、`is_hotspot`

### 16.2 可重現驗收

- [x] 刪除 `output/*.{json,geojson,csv}` 後重新 `demo` 可產生同類型產物
- [x] **不提交** Generated Output 至 GitHub
- [x] README 有明確 demo 與 Viewer 指令

### 16.3 文件驗收

- [x] README Quick Start
- [x] 本 SDD 完成
- [x] JSON Schema
- [x] Scoring Rules、AI 限制、Viewer 說明
- [x] Limitations

### 16.4 安全驗收

- [x] 無 DLL / bin / obj
- [x] 無 private key / token / password
- [x] 無真實個資（模擬 sample）
- [x] 無私有商用核心
- [x] **不提交** output generated files

---

## 17. 智財與開源保護策略

本專案採 **Clean-room** 獨立實作，**不**從任何私有商用專案複製原始碼、DLL、介面、內部架構或命名空間。MIT 授權。

**中文：**

DisasterSignalKit 為獨立開源的防災資料標準化與熱區分析元件。本專案不包含、不依賴、不揭露任何私有 DLL、商用核心原始碼、私有演算法、內部模型或商用實作。本專案所有風險評分邏輯皆為重新實作之簡單、透明、可解釋規則，僅作為公民科技防災 MVP 使用。

**English:**

DisasterSignalKit is an independent open-source civic-tech component for disaster report standardization and hotspot analysis. This repository does not include, depend on, or expose any proprietary DLL, commercial source code, private algorithm, internal model, or commercial implementation. All scoring logic is independently implemented as simple, transparent, and explainable rules for a disaster response MVP.

> README「IP protection notice」可提及 **Flex.EntropyKernel** **一次**（否定聲明），見 [PUBLIC_REPO_SECURITY.md](./PUBLIC_REPO_SECURITY.md)。

---

## 18. AI 使用說明與限制

| 允許 | 禁止（執行期） |
|------|----------------|
| 文件、README、測試資料、程式草稿 | LLM 決定 risk_score / risk_level |
| 欄位結構化建議 | 黑箱模型取代 Lite Rule |
| 人工審查後合併 | 自動派工、官方判定 |

詳見 [ai-usage-and-limitations.md](./ai-usage-and-limitations.md)。**所有 risk_score 由透明規則產生。**

---

## 19. 風險與限制

- `sample_reports.csv` 為**模擬資料**，不代表官方災情
- `risk_score` 僅供排序**參考**
- `hotspot` ≠ 官方災區認定
- 無即時資料源、無 DB、無 IAM、無派遣
- GeoJSON 需 Viewer 或外部 GIS 呈現
- **Viewer 只是展示層**，非應變平台
- Generated Output **必須**本機 demo 產生，repo 內不提供

---

## 20. Roadmap

### v0.2

- [ ] 執行期 JSON Schema 強制驗證
- [ ] OpenAPI 匯出與契約測試
- [ ] `docs/screenshots/demo-viewer.png`
- [ ] Viewer 載入失敗時更細緻指引
- [ ] `priority_rank` 寫入 `hotspots.json` 與 HotspotCell schema
- [ ] GitHub Actions CI

### v0.3

- [ ] Google Sheet 匯入
- [ ] LINE / Email parser adapter
- [ ] 地圖互動強化
- [ ] 多語系欄位
- [ ] AI-assisted summary（optional，不覆寫 risk_score）

---

## 21. 附錄

### 21.1 範例 Input（CSV）

```csv
HLA-001,2025-09-23 06:30,23.6552,121.3985,flood,5,water|rescue|shelter,馬太鞍溪堰塞湖溢流致下游道路淹水需撤離,field_staff,open
```

### 21.2 範例 normalized_reports.json 片段

```json
{
  "schema_version": "1.1.0",
  "report_count": 16,
  "reports": [{
    "report_id": "HLA-001",
    "hazard_type": "flood",
    "severity": 5,
    "needs": ["water", "rescue", "shelter"]
  }]
}
```

### 21.3 範例 hotspots.json 片段

```json
{
  "meta": { "report_count": 16, "hotspot_count": 4, "grid_size_m": 500 },
  "cells": [{
    "cell_id": "cell_5266_24757",
    "risk_score": 72,
    "risk_level": "orange",
    "is_hotspot": true
  }]
}
```

### 21.4 GeoJSON 用途

`hotspots.geojson` 供 Leaflet／QGIS 顯示約 500 m 網格 Polygon；Viewer 與外部系統共用。

### 21.5 Demo Viewer 操作流程

1. `pip install -e ".[dev]"`
2. `python -m disaster_signal_kit.cli.main demo ...`
3. `python -m http.server 8080`
4. 開啟 http://localhost:8080/viewer/

### 21.6 Mermaid（提交策略）

```mermaid
flowchart TB
    subgraph submit [提交 GitHub]
        SRC[Source Files\nsrc data schemas docs viewer tests]
        SUB[Submission Artifacts\nREADME LICENSE SDD]
        KEEP[output/.gitkeep]
    end
    subgraph local [本機產生 不提交]
        GEN[Generated Output\njson geojson csv]
    end
    SRC --> GEN
    GEN --> VWR[Demo Viewer 讀取]
    SUB --> VWR
```

---

## 修訂紀錄

| 版本 | 日期 | 說明 |
|------|------|------|
| 1.1.0 | 2026-05-23 | MVP 實作對齊 |
| 1.1.1 | 2026-05-23 | 花蓮情境、Viewer、GitHub 提交策略、Generated Output 不提交、DoD 可重現 |

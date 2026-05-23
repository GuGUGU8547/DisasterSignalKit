# DisasterSignalKit

**防災通報標準化與風險熱區分析元件** — 參加「防災積木元件創新賽：公民科技拼出韌性臺灣」

將民眾、志工或現場人員回報的災情、需求、資源資訊，轉成標準 **JSON / GeoJSON / CSV**，並依時間、地點、災害類型、通報密度與需求強度，輸出**可解釋**的風險等級、熱區標記與支援優先順序。

## 專案定位

**DisasterSignalKit** 是防災通報**標準化**與風險**熱區分析**的公民科技元件（building block），供其他系統以 JSON / GeoJSON / CSV 串接。核心為 **CLI + API + 透明 Lite Rule**，`viewer/` 僅為展示層，**不是**正式防災平台。

## 問題情境

以 **2025 年 9 月花蓮馬太鞍溪堰塞湖**為參考：通報來源分散（LINE、試算表、公所紀錄），欄位不一致、需求難以彙整、缺少可串接地圖的標準格式，難以客觀排序支援優先順序。本元件提供中間層：驗證 → 正規化 → 網格熱區分析 → 標準輸出。

## 定位與邊界

| 本專案做 | 本專案不做 |
|---------|-----------|
| 通報格式驗證與正規化 | 完整防災指揮平台 |
| 透明規則的熱區與優先序分析 | 自動派工 / 調度 |
| JSON Schema、REST API、CLI | 官方災情判定 |
| 可重現的示範資料流 | 黑箱 AI 決策 |

## Input / Process / Output

| 階段 | 說明 |
|------|------|
| **Input** | `data/sample_reports.csv`（16 筆花蓮情境模擬通報）或 JSON |
| **Process** | Validate → Normalize → Analyze（500 m 網格 + Lite Rule）→ Export |
| **Output** | 見下方四種檔案 |

詳見 [docs/input-process-output.md](docs/input-process-output.md)、[docs/scoring-rules.md](docs/scoring-rules.md)。

## 技術棧

- Python 3.11+
- [FastAPI](https://fastapi.tiangolo.com/) — HTTP API
- [Typer](https://typer.tiangolo.com/) — CLI（指令：`dsk`）
- [Pydantic](https://docs.pydantic.dev/) — 資料模型與驗證
- [pytest](https://docs.pytest.org/) — 測試

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -e ".[dev]"

# 一鍵 demo
python -m disaster_signal_kit.cli.main demo --input data/sample_reports.csv --output output/

# 靜態 Viewer（專案根目錄另開終端）
python -m http.server 8080
# 瀏覽器：http://localhost:8080/viewer/
```

## MVP 資料流

```
data/sample_reports.csv
    → normalized_reports.json
    → hotspots.json
    → hotspots.geojson
    → hotspots.csv
```

示範一鍵執行：

```bash
python -m disaster_signal_kit.cli.main demo --input data/sample_reports.csv --output output/
```

### Demo Viewer（Visualization / Demo 展示層）

**核心元件**為 CLI／API 與標準化輸出（JSON / GeoJSON / CSV）。`viewer/` 僅為**靜態展示層**，用於參賽 demo 與評審理解分析結果，**不是**正式防災平台，不執行分析、不連線資料庫。

示範情境：`data/sample_reports.csv` 為 **2025 年 9 月花蓮馬太鞍溪堰塞湖**模擬通報（光復鄉、馬太鞍溪、萬榮、鳳林一帶），**不含真實個資**。

```bash
# 1. 產生分析結果
python -m disaster_signal_kit.cli.main demo --input data/sample_reports.csv --output output/

# 2. 專案根目錄啟動本機 HTTP（必要：file:// 無法 fetch JSON）
python -m http.server 8080

# 3. 瀏覽器開啟
# http://localhost:8080/viewer/
```

Viewer 讀取下列檔案（皆由 `dsk demo` 產生）：

| 檔案 | 用途 |
|------|------|
| `output/normalized_reports.json` | 通報摘要、圖表（災害類型、needs） |
| `output/hotspots.json` | 摘要卡片、熱區表、priority_rank |
| `output/hotspots.geojson` | Leaflet 熱區地圖 |
| `output/hotspots.csv` | 可另於試算表開啟（viewer 未直接載入） |

技術：Chart.js + Leaflet（CDN），無後端、無登入。

#### Demo Viewer Preview

> 執行 demo 與 `python -m http.server 8080` 後，於 http://localhost:8080/viewer/ 可見花蓮情境熱區地圖與圖表。

<!-- 可選：將截圖存為 docs/screenshots/demo-viewer-hualien.png 後取消下行註解 -->
<!-- ![DisasterSignalKit Demo Viewer — 花蓮馬太鞍溪情境](docs/screenshots/demo-viewer-hualien.png) -->

## 輸出說明（JSON / GeoJSON / CSV）

| 檔案 | 格式 | 內容 |
|------|------|------|
| `output/normalized_reports.json` | JSON | 標準化通報 bundle（`reports[]`） |
| `output/hotspots.json` | JSON | 網格熱區、`risk_score`、`risk_level`、`is_hotspot` |
| `output/hotspots.geojson` | GeoJSON | 熱區 Polygon（`is_hotspot=true`） |
| `output/hotspots.csv` | CSV | 所有 grid cells 扁平表，供試算表 |

契約：[schemas/](schemas/)。

## CLI 指令

| 指令 | 說明 |
|------|------|
| `dsk validate` | 驗證通報是否符合 Schema |
| `dsk normalize` | 將 CSV/JSON 轉為標準通報 JSON |
| `dsk analyze` | 執行熱區與風險分析 |
| `dsk export-geojson` | 匯出 GeoJSON |
| `dsk demo` | 執行完整示範管線 |

## API 端點

| 方法 | 路徑 | 說明 |
|------|------|------|
| `GET` | `/health` | 健康檢查 |
| `POST` | `/api/v1/reports/validate` | 驗證通報 |
| `POST` | `/api/v1/reports/normalize` | 正規化通報 |
| `POST` | `/api/v1/analysis/hotspots` | 熱區分析 |
| `POST` | `/api/v1/export/geojson` | 匯出 GeoJSON |

### 啟動 API

```bash
# 安裝後於專案根目錄執行
uvicorn disaster_signal_kit.api.main:app --reload --host 0.0.0.0 --port 8000
```

- **Swagger UI**：http://127.0.0.1:8000/docs  
- **ReDoc**：http://127.0.0.1:8000/redoc  
- **OpenAPI JSON**：http://127.0.0.1:8000/openapi.json  

（亦可使用 `disaster_signal_kit.api.app:app`，與 `main:app` 相同）

### curl 範例

健康檢查：

```bash
curl -s http://127.0.0.1:8000/health
```

驗證 JSON 通報：

```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/reports/validate \
  -H "Content-Type: application/json" \
  -d "{\"reports\":[{\"report_id\":\"T1\",\"reported_at\":\"2026-05-20 08:00\",\"latitude\":25.03,\"longitude\":121.56,\"hazard_type\":\"flood\",\"severity\":3,\"needs\":[\"water\"]}]}"
```

驗證 CSV 檔案：

```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/reports/validate \
  -F "file=@data/sample_reports.csv"
```

正規化 JSON：

```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/reports/normalize \
  -H "Content-Type: application/json" \
  -d "{\"reports\":[{\"report_id\":\"T1\",\"reported_at\":\"2026-05-20 08:00\",\"latitude\":25.03,\"longitude\":121.56,\"hazard_type\":\"flood\",\"severity\":4,\"needs\":\"water|food\"}]}"
```

正規化 CSV：

```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/reports/normalize \
  -F "file=@data/sample_reports.csv"
```

熱區分析（使用已正規化 bundle，PowerShell 可先讀檔組 JSON）：

```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/analysis/hotspots \
  -H "Content-Type: application/json" \
  -d "{\"normalized\":<貼上 normalized_reports.json 內容>,\"options\":{\"grid_size_m\":500}}"
```

從原始通報分析（範例精簡）：

```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/analysis/hotspots \
  -H "Content-Type: application/json" \
  -d "{\"reports\":[{\"report_id\":\"T1\",\"reported_at\":\"2026-05-20 08:00\",\"latitude\":25.033,\"longitude\":121.5654,\"hazard_type\":\"flood\",\"severity\":4,\"needs\":[\"water\"]}],\"options\":{\"grid_size_m\":500}}"
```

匯出 GeoJSON（body 為 hotspots 分析結果）：

```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/export/geojson \
  -H "Content-Type: application/json" \
  -d @output/hotspots.json
```

## 專案結構

```
DisasterSignalKit/
├── README.md
├── pyproject.toml
├── docs/                    # 設計與規則文件
├── schemas/                 # JSON Schema（契約）
├── data/                    # 範例與示範輸入
├── viewer/                  # 靜態 Demo Viewer（需 http.server）
├── src/disaster_signal_kit/ # 原始碼
└── tests/                   # 測試
```

詳細設計請見 [docs/SDD_DisasterSignalKit_MVP_v0.1.md](docs/SDD_DisasterSignalKit_MVP_v0.1.md)。

## 文件索引

| 文件 | 內容 |
|------|------|
| [SDD MVP v0.1](docs/SDD_DisasterSignalKit_MVP_v0.1.md) | 軟體設計說明（完整） |
| [Input / Process / Output](docs/input-process-output.md) | 資料流與欄位對照 |
| [Scoring rules](docs/scoring-rules.md) | 熱區與優先序計分規則 |
| [AI usage](docs/ai-usage-and-limitations.md) | AI 使用聲明與限制 |
| [Public repo security](docs/PUBLIC_REPO_SECURITY.md) | 公開儲存庫安全檢查清單 |
| [Release checklist v0.1](docs/RELEASE_CHECKLIST_DisasterSignalKit_v0.1.md) | 提交前發布查核 |

## Schema

- [disaster-report.schema.json](schemas/disaster-report.schema.json) — 單筆通報
- [hotspot-analysis.schema.json](schemas/hotspot-analysis.schema.json) — 熱區分析結果

## 授權

本專案以 **MIT License** 開源（見 `LICENSE`）。參賽與整合時請保留著作權聲明。

## AI 使用限制

- AI **可**協助文件、測試資料與程式草稿；**不可**參與最終 `risk_score` / `risk_level` 決策。
- 執行期不使用黑箱 ML／LLM 評分；所有分數由 [docs/scoring-rules.md](docs/scoring-rules.md) 可手算規則產生。
- 詳見 [docs/ai-usage-and-limitations.md](docs/ai-usage-and-limitations.md)。

## 開源與智財保護聲明

本專案以 **MIT License** 釋出（見 [LICENSE](LICENSE)）。**Clean-room** 獨立實作，不包含、不依賴私有 DLL、商用核心原始碼或黑箱模型。

**中文：** DisasterSignalKit 為獨立開源防災資料標準化與熱區分析元件；風險評分皆為可解釋之 Lite Rule，僅供公民科技 MVP 與整合參考。

**English:** Independent open-source component; all scoring is transparent and explainable; not an official disaster declaration system.

### IP protection notice

本公開儲存庫**不包含、不依賴、不揭露**任何第三方專有商用系統之原始碼、介面、命名空間、專案結構或二進位產物。本專案為 Clean-room 獨立實作，詳見 [docs/PUBLIC_REPO_SECURITY.md](docs/PUBLIC_REPO_SECURITY.md)。

## Limitations

- `sample_reports.csv` 為**模擬資料**，不代表官方災情。
- `risk_score` / `is_hotspot` 僅供**排序參考**，非官方災區或派工指令。
- 無即時資料源、無資料庫、無身分驗證、無自動派遣。
- Viewer 需 `http.server` 載入 JSON；`file://` 無法使用。
- 網格 500 m 為簡化平面近似，山區誤差可能較大。

## 開發狀態

- **CLI MVP**：`validate` / `normalize` / `analyze` / `export-geojson` / `demo` 已實作
- **API MVP**：五個端點已實作（委派 `services`，無資料庫／無登入）
- **Demo Viewer**：`viewer/` 靜態儀表板（Chart.js + Leaflet）
- 計分規則見 [docs/scoring-rules.md](docs/scoring-rules.md) v1.1.0

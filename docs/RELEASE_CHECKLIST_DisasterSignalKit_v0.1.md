# RELEASE_CHECKLIST_DisasterSignalKit_v0.1

| 項目 | 內容 |
|------|------|
| 版本 | MVP v0.1 |
| 查核日期 | 2026-05-23 |
| 結論 | **可進行 GitHub 首次提交**（完成 §7 Final Git Check 後） |

---

## 1. Release Scope

| 項目 | 納入 v0.1 Release |
|------|-------------------|
| CLI demo | ✅ `dsk demo` 完整管線 |
| `data/sample_reports.csv` | ✅ 花蓮馬太鞍溪模擬情境（Source File） |
| JSON Schema | ✅ `schemas/*.schema.json` v1.1.0 |
| Lite Scoring Rules | ✅ [scoring-rules.md](./scoring-rules.md) v1.1.0 |
| Generated Output by demo | ✅ 本機產生；**不提交** git |
| Static Demo Viewer | ✅ `viewer/` |
| README / SDD | ✅ 含 Quick Start、提交策略、DoD |
| REST API | ✅ 五端點（MVP 已實作） |
| tests | ✅ pytest 23 項 |

---

## 2. Functional Verification

| 檢查項 | 狀態 | 查核方式 / 備註 |
|--------|------|----------------|
| demo 指令可執行 | ✅ | `python -m disaster_signal_kit.cli.main demo --input data/sample_reports.csv --output output/` → exit 0 |
| `output/normalized_reports.json` 可產生 | ✅ | 16 筆通報 |
| `output/hotspots.json` 可產生 | ✅ | 含 `meta` + `cells` |
| `output/hotspots.geojson` 可產生 | ✅ | FeatureCollection |
| `output/hotspots.csv` 可產生 | ✅ | 6 列（grid cells） |
| Viewer `http://localhost:8080/viewer/` | ✅ | 需 `python -m http.server 8080` 於專案根目錄 |
| Summary Cards | ✅ | report / cell / hotspot 數、最高 risk |
| 風險等級 / 災害類型 / 需求圖表 | ✅ | Chart.js |
| Leaflet 熱區地圖 | ✅ | 花蓮區域 GeoJSON |
| Hotspot / Grid Cell 表格 | ✅ | 含 Viewer `priority_rank`（排序顯示） |

**查核日執行**：2026-05-23，demo + pytest 23 passed。

---

## 3. Reproducibility Verification

| 項目 | 狀態 |
|------|------|
| output 產物**不提交** GitHub | ✅ `.gitignore`: `output/*` + `!output/.gitkeep` |
| 評審可依 README 自行產生 | ✅ Quick Start + SDD §9 |
| 刪除 output 產物後可重新 demo | ✅ 刪除 `*.json` / `*.geojson` / `*.csv` 後重跑 demo 即可 |

**正式交付規格**（見 [SDD §8](./SDD_DisasterSignalKit_MVP_v0.1.md)）：Generated Output 為本機可重現證明，非原始碼一部分。

---

## 4. Documentation Verification

| 文件 / 章節 | 狀態 |
|-------------|------|
| README — Quick Start | ✅ |
| README — Demo Viewer 使用方式 | ✅ |
| README — Input / Process / Output | ✅ |
| README — Limitations | ✅ |
| README — AI usage notice | ✅ |
| README — IP / Open Source notice | ✅ |
| SDD — 同步目前實作 | ✅ v1.1.1 |
| SDD §9 — 可重現步驟 | ✅ |
| RELEASE_CHECKLIST（本文件） | ✅ |
| PUBLIC_REPO_SECURITY | ✅ |

---

## 5. Security / IP Verification

| 檢查項 | 狀態 |
|--------|------|
| 不包含 DLL | ✅ 專案內未發現 |
| 不包含 PDB | ✅ |
| 不包含 EXE | ✅ |
| 不包含 NUPKG | ✅ |
| 不包含 `.venv` | ✅ gitignore |
| 不包含 `bin/` `obj/` `.vs/` | ✅ gitignore |
| 不包含 private key / token / password | ✅ 原始碼掃描無 |
| 不包含真實個資 | ✅ 模擬 sample |
| 不包含私有商用核心演算法 | ✅ Clean-room Lite Rule |
| **不提交** output generated files | ✅ gitignore + §7 驗證 |

---

## 6. Known Limitations

| 限制 | 說明 |
|------|------|
| 模擬資料 | `sample_reports.csv` 非官方災情 |
| risk_score | 僅供排序**參考** |
| hotspot | 不代表官方災區認定 |
| Demo Viewer | **僅**展示層，非應變平台 |
| REST API | **已實作**（非 Planned）；但不寫入 `output/`、不產 CSV |
| `priority_rank` | **僅 Viewer** 依 `risk_score` 排序顯示；**未**寫入 `hotspots.json` → **v0.2 Roadmap** |
| Viewer 不載入 `hotspots.csv` | 請用試算表或自行整合 |
| `file://` 無法開 Viewer | 必須 `http.server` |

---

## 7. Final Git Check

### 7.1 建議指令（首次提交前）

```bash
cd DisasterSignalKit

# 確認忽略規則生效（可選）
git init
git check-ignore -v output/hotspots.json
# 預期：.gitignore output/*

git status
git add .
git status
```

### 7.2 必須 **不可** 出現在 staged 的檔案

- `output/normalized_reports.json`
- `output/hotspots.json`
- `output/hotspots.geojson`
- `output/hotspots.csv`
- `.venv/` 底下任何檔案
- `.pytest_cache/`
- `__pycache__/`

### 7.3 建議 **應** 納入 staged 的檔案（摘要）

- `README.md`, `LICENSE`, `pyproject.toml`, `.gitignore`
- `src/`, `tests/`, `data/sample_reports.csv`
- `schemas/`, `docs/`, `viewer/`
- `output/.gitkeep`
- `docs/screenshots/.gitkeep`（截圖可後補）

### 7.4 查核日模擬（`git init` + `git add .` 乾跑）

| 項目 | 結果 |
|------|------|
| `output/*.json` 是否被 ignore | ✅ 是（`git check-ignore`） |
| `.venv` 是否被 ignore | ✅ 是 |
| 工作目錄可保留本機 output | ✅ 不影響 ignore |

> 查核時工作區**尚未** `git init` 者，首次提交前請執行 §7.1。

---

## 8. 提交前必要修正（P0）

| 優先 | 項目 | 狀態 |
|------|------|------|
| P0 | `.gitignore` 含 `output/*` `!output/.gitkeep` | ✅ 已完成 |
| P0 | 勿 `git add` Generated Output | ⚠️ 提交前人工確認 `git status` |
| P0 | 勿提交 `.venv` | ⚠️ 提交前人工確認 |
| P1 | 可選截圖 `docs/screenshots/demo-viewer-hualien.png` | ⏳ 未建立；README 已預留位置 |

**無需**修改核心分析邏輯或 `hotspots.json` 結構。

---

## 9. GitHub 發布建議

- **Tag**：`v0.1.0-mvp`
- **Release notes**：花蓮情境 sample、`dsk demo` 可重現、Viewer URL、Generated Output 不附檔
- **評審腳本**：見 [SDD §9](./SDD_DisasterSignalKit_MVP_v0.1.md)

---

## 修訂紀錄

| 版本 | 日期 | 說明 |
|------|------|------|
| 1.0.0 | 2026-05-23 | Release Readiness 收斂版 |

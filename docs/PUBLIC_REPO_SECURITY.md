# 公開儲存庫安全檢查清單

本文件供 **DisasterSignalKit** 推送至公開 GitHub（或類似平台）前後查核使用。  
最後查核日期：**2026-05-23**

---

## 1. 檢查範圍

| 包含 | 排除 |
|------|------|
| `src/`、`tests/`、`docs/`、`schemas/`、`data/` | `.venv/`（本機虛擬環境，僅開發用） |
| `README.md`、`LICENSE`、`pyproject.toml`、`.gitignore` | 第三方套件原始碼（site-packages） |
| `output/`（應僅保留 `.gitkeep`） | — |

---

## 2. 禁止納入版本庫的檔案類型

以下類型**不得**出現在公開 repo 的追蹤檔案中（已列於 `.gitignore`）：

| 類別 | 路徑／副檔名 |
|------|----------------|
| 建置輸出 | `bin/`、`obj/`、`.vs/` |
| Python 快取 | `__pycache__/`、`.pytest_cache/`、`.coverage`、`htmlcov/` |
| 二進位 | `*.dll`、`*.exe`、`*.pdb`、`*.nupkg` |
| .NET 殘留 | `*.deps.json`、`*.runtimeconfig.json` |
| 本機環境 | `.venv/`、`venv/`、`env/` |
| 執行產物 | `output/*`（除 `output/.gitkeep`） |
| 機密設定 | `.env`、`.env.*`、`secrets.json`、`*.local` |

### 推送前指令（建議）

```bash
git status
# 確認未 staged：.venv/、.pytest_cache/、output/*.json 等
```

---

## 3. 機密與個資掃描

推送前應確認 repo 內**不存在**：

- API Key、Bearer token、密碼、私鑰
- `.env` 或含真實連線字串的設定檔
- 真實姓名、電話、身分證、住家地址等非必要個資
- 本機絕對路徑（如 `C:\Users\...`、`D:\ProgramProject\...`）出現在**會被提交的** JSON 產物中

### 本專案慣例

- `data/sample_reports.csv` 為**虛構**通報與公開地標級座標，不代表真實個案。
- `normalize` 輸出的 `source` 欄位使用**相對路徑**（例如 `data/sample_reports.csv`），避免洩漏開發者本機目錄。

### 若曾執行 demo

`output/` 下產生的 JSON／GeoJSON／CSV 已列入 `.gitignore`。推送前請勿 `git add output/*.json`。

---

## 4. 禁止識別性命名（Clean-room）

以下字串**不得**出現在程式碼、測試、架構文件（SDD、IPO 等）中，作為本專案或依賴系統之名稱、模組、介面或架構描述：

| 禁止字 |
|--------|
| Flex、EntropyKernel、Entropy、EKDS、GraphValue、SimCore |
| HeuristicGate、SignalKernel、Diffusion、MathEngine |
| ATJP、GEL、Governance、Workbench |

### 唯一例外（README 聲明）

`README.md` 的 **IP protection notice** 段落可出現 **Flex.EntropyKernel** **一次**，僅用於說明：

> 本公開儲存庫不包含、不依賴、不揭露任何 Flex.EntropyKernel 系統資產。

除此之外，全 repo 不應再出現上述字串。

### 手動複查指令

```bash
# 於專案根目錄（排除 .venv）
rg -i "Flex|EntropyKernel|EKDS|GraphValue|SimCore|HeuristicGate|SignalKernel|Diffusion|MathEngine|ATJP|GEL|Governance|Workbench" \
  --glob "!.venv/**" .
```

預期：僅 `README.md` 的 IP 段落含 `Flex.EntropyKernel`。

---

## 5. 依賴與供應鏈

| 項目 | 狀態 |
|------|------|
| 私有 DLL／bin／nupkg | 不使用、不提交 |
| 依賴來源 | 僅 PyPI 開源套件（見 `pyproject.toml`） |
| 黑箱 AI 決策 | 執行期不使用；見 [ai-usage-and-limitations.md](./ai-usage-and-limitations.md) |

主要依賴：`fastapi`、`uvicorn`、`typer`、`pydantic`、`jsonschema`、`pytest`（開發）。

---

## 6. API 與部署安全（MVP）

本 MVP **刻意不包含**：

- 使用者登入／OAuth
- 資料庫連線
- API Key 閘道

若未來部署至公網，請自行加上 HTTPS、速率限制與反向代理，勿將含個資的 CSV 直接暴露於無防護端點。

---

## 7. 查核紀錄

| 日期 | 項目 | 結果 |
|------|------|------|
| 2026-05-23 | 移除 `.pytest_cache/`、`output/` 產物 | 完成 |
| 2026-05-23 | 二進位／機密檔掃描 | 未發現 |
| 2026-05-23 | 禁止字掃描（排除 `.venv`） | 通過（README 聲明 1 次除外） |
| 2026-05-23 | `.gitignore` 補強 | 完成 |
| 2026-05-23 | `source` 改相對路徑 | 完成 |

---

## 8. 相關文件

- [SDD MVP v0.1](./SDD_DisasterSignalKit_MVP_v0.1.md) — §12 智財與開源保護策略
- [AI 使用與限制](./ai-usage-and-limitations.md)
- [README IP protection notice](../README.md#ip-protection-notice)

---

## 9. 修訂紀錄

| 版本 | 日期 | 說明 |
|------|------|------|
| 1.0.0 | 2026-05-23 | 初版公開 repo 安全清單 |

# Lite Scoring Rules — 熱區與風險評分 v1.1

本文件為 DisasterSignalKit **權威**計分說明（MVP 實作版本）。

**原則**：規則簡單、透明、可手算；不使用機器學習或 LLM。

---

## 1. 網格化

- 座標系：WGS84
- 預設格距：`grid_size_m = 500`（公尺）
- `cell_id = cell_{gx}_{gy}`，由經緯度換算平面座標後 `floor(coord / grid_size_m)` 取得

---

## 2. 分量分數（每格 0~100）

| 分量 | 公式 |
|------|------|
| **severity_score** | `min(100, avg_severity / 5 × 100)` |
| **report_density_score** | `min(100, report_count × 15)` |
| **need_intensity_score** | `min(100, avg_needs_per_report / 3 × 100)` |
| **freshness_score** | `max(0, min(100, 100 - hours_since_newest × 15))`，`hours_since_newest` 為格內最新通報與全資料集最新通報時間差 |

---

## 3. 綜合風險分數 risk_score

```
risk_score = round(
  severity_score       × 0.35
+ report_density_score × 0.25
+ need_intensity_score × 0.25
+ freshness_score      × 0.15
)
```

封頂 100、下限 0。

---

## 4. 風險等級 risk_level

| risk_score | risk_level |
|------------|------------|
| 0–39 | `green` |
| 40–59 | `yellow` |
| 60–79 | `orange` |
| 80–100 | `red` |

---

## 5. 熱區標記 is_hotspot

```
is_hotspot = (risk_score >= 40) AND (report_count >= 2)
```

---

## 6. 版本

| scoring_rules_version | 日期 | 變更 |
|-----------------------|------|------|
| 1.1.0 | 2026-05-23 | MVP CLI 實作：risk_score 四分量加權 |
| 1.0.0 | 2026-05-23 | 初版（已取代） |

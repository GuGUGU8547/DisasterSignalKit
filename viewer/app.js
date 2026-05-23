/**
 * DisasterSignalKit — 靜態 Demo Viewer
 * 僅讀取 output/ JSON／GeoJSON，不呼叫後端、不修改評分邏輯。
 */

const DATA = {
  hotspots: "../output/hotspots.json",
  normalized: "../output/normalized_reports.json",
  geojson: "../output/hotspots.geojson",
};

const RISK_ORDER = ["green", "yellow", "orange", "red"];
const RISK_COLORS = {
  green: "#22c55e",
  yellow: "#eab308",
  orange: "#f97316",
  red: "#ef4444",
};

let chartInstances = [];

function showError(message) {
  const el = document.getElementById("error-banner");
  el.textContent = message;
  el.classList.remove("hidden");
}

async function loadJson(url) {
  const res = await fetch(url);
  if (!res.ok) {
    throw new Error(`無法載入 ${url}（HTTP ${res.status}）`);
  }
  return res.json();
}

function highestRiskLevel(cells) {
  let maxIdx = -1;
  for (const cell of cells) {
    const idx = RISK_ORDER.indexOf(cell.risk_level);
    if (idx > maxIdx) maxIdx = idx;
  }
  return maxIdx >= 0 ? RISK_ORDER[maxIdx] : "—";
}

function renderSummaryCards(meta, cells) {
  const maxScore = cells.length ? Math.max(...cells.map((c) => c.risk_score)) : 0;
  const topLevel = highestRiskLevel(cells);
  const items = [
    { label: "通報筆數", value: meta.report_count },
    { label: "網格數", value: meta.cell_count },
    { label: "熱區數", value: meta.hotspot_count },
    { label: "最高 risk_score", value: maxScore },
    { label: "最高 risk_level", value: topLevel, level: topLevel },
  ];

  const container = document.getElementById("summary-cards");
  container.innerHTML = items
    .map(
      (item) => `
    <div class="card">
      <div class="label">${item.label}</div>
      <div class="value${item.level ? ` level ${item.level}` : ""}">${item.value}</div>
    </div>`
    )
    .join("");
}

function countByKey(items, keyFn) {
  const counts = {};
  for (const item of items) {
    const key = keyFn(item);
    counts[key] = (counts[key] || 0) + 1;
  }
  return counts;
}

function destroyCharts() {
  for (const ch of chartInstances) {
    ch.destroy();
  }
  chartInstances = [];
}

function barChart(canvasId, labels, data, colors) {
  const ctx = document.getElementById(canvasId);
  const chart = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          label: "數量",
          data,
          backgroundColor: colors,
          borderRadius: 4,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
      },
      scales: {
        x: {
          ticks: { color: "#8b9cb3" },
          grid: { color: "#2d3a4f" },
        },
        y: {
          beginAtZero: true,
          ticks: { color: "#8b9cb3", stepSize: 1 },
          grid: { color: "#2d3a4f" },
        },
      },
    },
  });
  chartInstances.push(chart);
}

function renderCharts(cells, reports) {
  destroyCharts();

  const riskCounts = countByKey(cells, (c) => c.risk_level);
  const riskLabels = RISK_ORDER.filter((l) => riskCounts[l]);
  barChart(
    "chart-risk-level",
    riskLabels,
    riskLabels.map((l) => riskCounts[l]),
    riskLabels.map((l) => RISK_COLORS[l])
  );

  const hazardCounts = countByKey(reports, (r) => r.hazard_type);
  const hazardLabels = Object.keys(hazardCounts).sort();
  barChart(
    "chart-hazard-type",
    hazardLabels,
    hazardLabels.map((k) => hazardCounts[k]),
    hazardLabels.map(() => "#3b82f6")
  );

  const needCounts = {};
  for (const r of reports) {
    for (const n of r.needs || []) {
      needCounts[n] = (needCounts[n] || 0) + 1;
    }
  }
  const needLabels = Object.keys(needCounts).sort();
  barChart(
    "chart-needs",
    needLabels,
    needLabels.map((k) => needCounts[k]),
    needLabels.map(() => "#6366f1")
  );
}

function levelTag(level) {
  return `<span class="tag ${level}">${level}</span>`;
}

function renderTable(cells) {
  const tbody = document.getElementById("hotspot-table-body");
  const sorted = [...cells].sort((a, b) => b.risk_score - a.risk_score);
  tbody.innerHTML = sorted
    .map(
      (c, index) => `
    <tr>
      <td><strong>${index + 1}</strong></td>
      <td><code>${c.cell_id}</code></td>
      <td>${levelTag(c.risk_level)}</td>
      <td>${c.risk_score}</td>
      <td>${c.report_count}</td>
      <td>${c.avg_severity}</td>
      <td>${(c.hazard_types || []).join(", ")}</td>
      <td>${(c.all_needs || []).join(", ")}</td>
      <td>${c.is_hotspot ? '<span class="tag hotspot">是</span>' : "否"}</td>
    </tr>`
    )
    .join("");
}

function renderMap(geojson, cells) {
  const map = L.map("map").setView([23.67, 121.4], 11);
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: "&copy; OpenStreetMap contributors",
    maxZoom: 18,
  }).addTo(map);

  if (geojson?.features?.length) {
    L.geoJSON(geojson, {
      style: (feature) => {
        const level = feature.properties?.risk_level || "green";
        return {
          color: RISK_COLORS[level] || "#3b82f6",
          weight: 2,
          fillColor: RISK_COLORS[level] || "#3b82f6",
          fillOpacity: 0.35,
        };
      },
      onEachFeature: (feature, layer) => {
        const p = feature.properties;
        layer.bindPopup(
          `<strong>${p.cell_id}</strong><br/>
           risk: ${p.risk_score} (${p.risk_level})<br/>
           通報: ${p.report_count}`
        );
      },
    }).addTo(map);
  }

  const hotspotCells = cells.filter((c) => c.is_hotspot);
  for (const c of hotspotCells) {
    L.circleMarker([c.center_lat, c.center_lon], {
      radius: 10,
      color: "#fff",
      weight: 2,
      fillColor: RISK_COLORS[c.risk_level] || "#3b82f6",
      fillOpacity: 0.9,
    })
      .addTo(map)
      .bindPopup(`<strong>${c.cell_id}</strong><br/>熱區 · ${c.risk_level}`);
  }

  let combined = null;
  if (geojson?.features?.length) {
    combined = L.geoJSON(geojson).getBounds();
  }
  if (hotspotCells.length) {
    const pts = L.latLngBounds(hotspotCells.map((c) => [c.center_lat, c.center_lon]));
    combined = combined ? combined.extend(pts) : pts;
  }
  if (combined?.isValid()) {
    map.fitBounds(combined, { padding: [24, 24] });
  }
}

function setMetaLine(meta, normalized) {
  const line = document.getElementById("meta-line");
  line.textContent = `產生時間：${meta.generated_at} · 規則版本：${meta.scoring_rules_version} · 網格：${meta.grid_size_m} m · 來源：${meta.source || normalized.source || "—"}`;
}

async function init() {
  if (window.location.protocol === "file:") {
    showError(
      "偵測到 file:// 開啟方式，瀏覽器可能阻擋 fetch。請在專案根目錄執行：python -m http.server 8080，再開啟 http://localhost:8080/viewer/"
    );
  }

  try {
    const [hotspots, normalized, geojson] = await Promise.all([
      loadJson(DATA.hotspots),
      loadJson(DATA.normalized),
      loadJson(DATA.geojson).catch(() => ({ type: "FeatureCollection", features: [] })),
    ]);

    const meta = hotspots.meta;
    const cells = hotspots.cells || [];
    const reports = normalized.reports || [];

    setMetaLine(meta, normalized);
    renderSummaryCards(meta, cells);
    renderCharts(cells, reports);
    renderTable(cells);
    renderMap(geojson, cells);
  } catch (err) {
    showError(
      `${err.message}。請先執行 demo 產生 output/，並以 python -m http.server 8080 從專案根目錄啟動。`
    );
    console.error(err);
  }
}

init();

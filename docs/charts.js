// Interactive Plotly.js charts, linked scenario filter pills, and sortable results table.
// Reads single-source-of-truth data from ./data/chart_data.json (exported by scripts/plot_psi.py).
// Keeps static PNGs inside each chart container as automatic fallback when JS is unavailable.

(function () {
  const SANS = '-apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif';
  const PLOTLY_CFG = {
    responsive: true,
    displaylogo: false,
    displayModeBar: false,
  };

  let DATA = null;
  let ACTIVE_ID = "all";
  let SORT_COL = "psi_x2025";
  let SORT_ASC = false;
  let SEARCH_Q = "";

  function hexToRgba(hex, alpha) {
    const clean = hex.replace("#", "");
    const r = parseInt(clean.slice(0, 2), 16);
    const g = parseInt(clean.slice(2, 4), 16);
    const b = parseInt(clean.slice(4, 6), 16);
    return `rgba(${r}, ${g}, ${b}, ${alpha})`;
  }

  function isFocused(sid) {
    return ACTIVE_ID === "all" || sid === ACTIVE_ID;
  }

  function lineOpacity(sid) {
    return isFocused(sid) ? 1.0 : 0.14;
  }

  function bandAlpha(sid, baseAlpha) {
    if (ACTIVE_ID === "all") return baseAlpha;
    return sid === ACTIVE_ID ? Math.min(0.24, baseAlpha * 1.6) : 0.02;
  }

  function lineWidth(sid, baseWidth) {
    if (ACTIVE_ID === "all") return baseWidth;
    return sid === ACTIVE_ID ? baseWidth + 0.9 : Math.max(1.2, baseWidth - 0.8);
  }

  function dashStyle(dash) {
    if (dash === "dash") return "dash";
    if (dash === "dot") return "dot";
    return "solid";
  }

  // --- 1. Small-multiples 3-panel interactive overview (all 2025-2035, all UP = WORSE) ---
  function renderSmallMultiples() {
    const el = document.getElementById("chart-agreement");
    if (!el || !DATA) return;
    el.innerHTML = "";

    const traces = [];
    const eras = DATA.benchmarks.us_era_psi_x2025;
    const parity = DATA.benchmarks.us_parity_loss_pct;
    const glut = DATA.benchmarks.us_1970s_glut_loss_pct;

    // Panel 1: Turchin PSI
    DATA.turchin.forEach((s) => {
      traces.push({
        type: "scatter",
        mode: "lines",
        xaxis: "x",
        yaxis: "y",
        x: s.years.concat(s.years.slice().reverse()),
        y: s.high.concat(s.low.slice().reverse()),
        fill: "toself",
        fillcolor: hexToRgba(s.color, bandAlpha(s.id, 0.09)),
        line: { color: "transparent" },
        showlegend: false,
        hoverinfo: "skip",
      });
      traces.push({
        type: "scatter",
        mode: "lines+markers",
        xaxis: "x",
        yaxis: "y",
        name: s.name,
        x: s.years,
        y: s.central,
        opacity: lineOpacity(s.id),
        line: { color: s.color, width: lineWidth(s.id, 2.3), dash: dashStyle(s.dash) },
        marker: { size: 5, color: s.color },
        customdata: s.years.map((_, i) => [s.low[i].toFixed(2), s.high[i].toFixed(2)]),
        hovertemplate: `<b>${s.name}</b> (%{x})<br>Turchin PSI: <b>%{y:.2f}x</b> of 2025<br>Debt range: %{customdata[0]}x–%{customdata[1]}x<extra></extra>`,
        showlegend: false,
      });
    });

    // Panel 2: Campante & Chor educated pay loss
    DATA.campante_chor.forEach((s) => {
      if (s.id === "us_no_div" && ACTIVE_ID !== "us_no_div") return;
      traces.push({
        type: "scatter",
        mode: "lines+markers",
        xaxis: "x2",
        yaxis: "y2",
        name: s.name,
        x: s.years,
        y: s.loss_pct,
        opacity: lineOpacity(s.id),
        line: { color: s.color, width: lineWidth(s.id, 2.3), dash: dashStyle(s.dash) },
        marker: { size: 5, color: s.color },
        hovertemplate: `<b>${s.name}</b> (%{x})<br>Educated-pay loss: <b>%{y:.0f}%</b><extra></extra>`,
        showlegend: false,
      });
    });

    // Panel 3: Rentier-State non-human share of GDP
    DATA.rentier.forEach((s) => {
      if (s.id === "us_no_div" && ACTIVE_ID !== "us_no_div") return;
      traces.push({
        type: "scatter",
        mode: "lines+markers",
        xaxis: "x3",
        yaxis: "y3",
        name: s.name,
        x: s.years,
        y: s.nonhuman_pct,
        opacity: lineOpacity(s.id),
        line: { color: s.color, width: lineWidth(s.id, 2.3), dash: dashStyle(s.dash) },
        marker: { size: 5, color: s.color },
        hovertemplate: `<b>${s.name}</b> (%{x})<br>Non-human GDP: <b>%{y:.1f}%</b><extra></extra>`,
        showlegend: false,
      });
    });

    const shapes = [
      { type: "line", xref: "x", yref: "y", x0: 2025, x1: 2035, y0: 1.0, y1: 1.0, line: { color: "#d0d0d0", width: 1 } },
      { type: "line", xref: "x", yref: "y", x0: 2025, x1: 2035, y0: eras["2020"], y1: eras["2020"], line: { color: "#dcdcdc", width: 1, dash: "dot" } },
      { type: "line", xref: "x", yref: "y", x0: 2025, x1: 2035, y0: eras["2010"], y1: eras["2010"], line: { color: "#dcdcdc", width: 1, dash: "dot" } },
      { type: "line", xref: "x2", yref: "y2", x0: 2025, x1: 2035, y0: glut, y1: glut, line: { color: "#dcdcdc", width: 1, dash: "dot" } },
      { type: "line", xref: "x2", yref: "y2", x0: 2025, x1: 2035, y0: parity, y1: parity, line: { color: "#dcdcdc", width: 1, dash: "dot" } },
      { type: "line", xref: "x3", yref: "y3", x0: 2025, x1: 2035, y0: 54.2, y1: 54.2, line: { color: "#dcdcdc", width: 1, dash: "dot" } },
      { type: "line", xref: "x3", yref: "y3", x0: 2025, x1: 2035, y0: 72.5, y1: 72.5, line: { color: "#dcdcdc", width: 1, dash: "dot" } },
      { type: "line", xref: "x3", yref: "y3", x0: 2025, x1: 2035, y0: 90.3, y1: 90.3, line: { color: "#dcdcdc", width: 1, dash: "dot" } },
    ];

    const annotations = [
      { xref: "x domain", yref: "paper", x: 0, y: 1.11, text: "<b>1. Turchin unrest</b>", showarrow: false, xanchor: "left", font: { size: 12 } },
      { xref: "x2 domain", yref: "paper", x: 0, y: 1.11, text: "<b>2. Educated pay loss</b>", showarrow: false, xanchor: "left", font: { size: 12 } },
      { xref: "x3 domain", yref: "paper", x: 0, y: 1.11, text: "<b>3. Non-human GDP share</b>", showarrow: false, xanchor: "left", font: { size: 12 } },
      { xref: "x", yref: "y", x: 2025.1, y: Math.log10(eras["2020"]), yshift: -9, text: "US 2020", showarrow: false, xanchor: "left", font: { size: 9.5, color: "#737373" } },
      { xref: "x", yref: "y", x: 2025.1, y: Math.log10(eras["2010"]), yshift: -9, text: "US 2010", showarrow: false, xanchor: "left", font: { size: 9.5, color: "#737373" } },
      { xref: "x2", yref: "y2", x: 2025.1, y: parity + 4.5, text: "US parity", showarrow: false, xanchor: "left", font: { size: 9.5, color: "#737373" } },
      { xref: "x2", yref: "y2", x: 2034.9, y: glut + 4.5, text: "1970s glut", showarrow: false, xanchor: "right", font: { size: 9.5, color: "#737373" } },
      { xref: "x3", yref: "y3", x: 2025.1, y: 57.5, text: "Norway", showarrow: false, xanchor: "left", font: { size: 9.5, color: "#737373" } },
      { xref: "x3", yref: "y3", x: 2025.1, y: 75.8, text: "Qatar", showarrow: false, xanchor: "left", font: { size: 9.5, color: "#737373" } },
      { xref: "x3", yref: "y3", x: 2025.1, y: 93.6, text: "Venezuela", showarrow: false, xanchor: "left", font: { size: 9.5, color: "#737373" } },
    ];

    const layout = {
      paper_bgcolor: "#ffffff",
      plot_bgcolor: "#ffffff",
      font: { family: SANS, color: "#14202e", size: 11 },
      margin: { l: 48, r: 14, t: 44, b: 36 },
      height: 360,
      hovermode: "closest",
      shapes,
      annotations,
      xaxis: { domain: [0.0, 0.28], range: [2024.7, 2035.4], tickvals: [2025, 2030, 2035], showgrid: false },
      yaxis: { type: "log", range: [Math.log10(0.04), Math.log10(38)], tickvals: [0.1, 1, 10], ticktext: ["0.1x", "1x", "10x"], gridcolor: "#f0f0f0" },
      xaxis2: { domain: [0.36, 0.64], range: [2024.7, 2035.4], tickvals: [2025, 2030, 2035], showgrid: false },
      yaxis2: { anchor: "x2", range: [-4, 105], tickvals: [0, 50, 100], ticksuffix: "%", gridcolor: "#f0f0f0" },
      xaxis3: { domain: [0.72, 1.0], range: [2024.7, 2035.4], tickvals: [2025, 2030, 2035], showgrid: false },
      yaxis3: { anchor: "x3", range: [35, 105], tickvals: [40, 60, 80, 100], ticksuffix: "%", gridcolor: "#f0f0f0" },
    };

    Plotly.newPlot(el, traces, layout, PLOTLY_CFG);
  }

  // --- 2. Model 1 detail (Turchin PSI) ---
  function renderTurchin() {
    const el = document.getElementById("chart-turchin");
    if (!el || !DATA) return;
    el.innerHTML = "";

    const traces = [];
    DATA.turchin.forEach((s) => {
      traces.push({
        type: "scatter",
        mode: "lines",
        x: s.years.concat(s.years.slice().reverse()),
        y: s.high.concat(s.low.slice().reverse()),
        fill: "toself",
        fillcolor: hexToRgba(s.color, bandAlpha(s.id, 0.11)),
        line: { color: "transparent" },
        showlegend: false,
        hoverinfo: "skip",
      });
      traces.push({
        type: "scatter",
        mode: "lines+markers",
        name: s.name,
        x: s.years,
        y: s.central,
        opacity: lineOpacity(s.id),
        line: { color: s.color, width: lineWidth(s.id, 2.5), dash: dashStyle(s.dash) },
        marker: { size: 6, color: s.color },
        customdata: s.years.map((_, i) => [s.low[i].toFixed(2), s.high[i].toFixed(2)]),
        hovertemplate: `<b>${s.name}</b><br>Central: <b>%{y:.2f}x</b> of 2025<br>Debt-guess range: %{customdata[0]}x–%{customdata[1]}x<extra></extra>`,
      });
    });

    const eras = DATA.benchmarks.us_era_psi_x2025;
    const layout = {
      paper_bgcolor: "#ffffff",
      plot_bgcolor: "#ffffff",
      font: { family: SANS, color: "#14202e", size: 11.5 },
      margin: { l: 62, r: 16, t: 18, b: 68 },
      height: 410,
      hovermode: "x unified",
      legend: { orientation: "h", y: -0.2, x: 0, font: { size: 11 } },
      shapes: [
        { type: "line", x0: 2025, x1: 2035, y0: 1.0, y1: 1.0, line: { color: "#d0d0d0", width: 1 } },
        { type: "line", x0: 2025, x1: 2035, y0: eras["2020"], y1: eras["2020"], line: { color: "#dcdcdc", width: 1, dash: "dot" } },
        { type: "line", x0: 2025, x1: 2035, y0: eras["2010"], y1: eras["2010"], line: { color: "#dcdcdc", width: 1, dash: "dot" } },
        { type: "line", x0: 2025, x1: 2035, y0: eras["2000"], y1: eras["2000"], line: { color: "#dcdcdc", width: 1, dash: "dot" } },
        { type: "line", x0: 2032, x1: 2032, y0: 0.04, y1: 36, line: { color: "#e5e5e5", width: 1, dash: "dot" } },
      ],
      annotations: [
        { x: 2025.1, y: Math.log10(eras["2020"]), yshift: -9, text: "US 2020 (0.67x)", showarrow: false, xanchor: "left", font: { size: 10, color: "#737373" } },
        { x: 2025.1, y: Math.log10(eras["2010"]), yshift: -9, text: "US 2010 (0.28x)", showarrow: false, xanchor: "left", font: { size: 10, color: "#737373" } },
        { x: 2025.1, y: Math.log10(eras["2000"]), yshift: -9, text: "US 2000 (0.08x)", showarrow: false, xanchor: "left", font: { size: 10, color: "#737373" } },
        { x: 2032.12, y: Math.log10(27), text: "2032 permits", showarrow: false, xanchor: "left", font: { size: 10, color: "#737373" } },
      ],
      xaxis: { range: [2024.8, 2035.3], tickvals: [2025, 2027, 2029, 2031, 2033, 2035], showgrid: false },
      yaxis: {
        type: "log",
        range: [Math.log10(0.04), Math.log10(38)],
        tickvals: [0.1, 0.5, 1, 5, 20],
        ticktext: ["0.1x", "0.5x", "1x", "5x", "20x"],
        title: "Multiple of 2025 PSI (log, up = worse)",
        gridcolor: "#f0f0f0",
      },
    };

    Plotly.newPlot(el, traces, layout, PLOTLY_CFG);
  }

  // --- 3. Model 2 detail (Campante & Chor) ---
  function renderCampante() {
    const el = document.getElementById("chart-cognitive");
    if (!el || !DATA) return;
    el.innerHTML = "";

    const traces = DATA.campante_chor
      .filter((s) => s.id !== "us_no_div" || ACTIVE_ID === "us_no_div")
      .map((s) => ({
        type: "scatter",
        mode: "lines+markers",
        name: s.name,
        x: s.years,
        y: s.loss_pct,
        opacity: lineOpacity(s.id),
        line: { color: s.color, width: lineWidth(s.id, 2.5), dash: dashStyle(s.dash) },
        marker: { size: 6, color: s.color },
        hovertemplate: `<b>${s.name}</b><br>Educated-pay loss: <b>%{y:.1f}%</b><extra></extra>`,
      }));

    const parity = DATA.benchmarks.us_parity_loss_pct;
    const glut = DATA.benchmarks.us_1970s_glut_loss_pct;
    const layout = {
      paper_bgcolor: "#ffffff",
      plot_bgcolor: "#ffffff",
      font: { family: SANS, color: "#14202e", size: 11.5 },
      margin: { l: 62, r: 16, t: 18, b: 68 },
      height: 390,
      hovermode: "x unified",
      legend: { orientation: "h", y: -0.2, x: 0, font: { size: 11 } },
      shapes: [
        { type: "line", x0: 2025, x1: 2035, y0: glut, y1: glut, line: { color: "#dcdcdc", width: 1, dash: "dot" } },
        { type: "line", x0: 2025, x1: 2035, y0: parity, y1: parity, line: { color: "#dcdcdc", width: 1, dash: "dot" } },
      ],
      annotations: [
        { x: 2034.9, y: glut + 3.8, text: "1970s US glut (10%)", showarrow: false, xanchor: "right", font: { size: 10, color: "#737373" } },
        { x: 2025.1, y: parity + 3.8, text: "US parity (45%)", showarrow: false, xanchor: "left", font: { size: 10, color: "#737373" } },
      ],
      xaxis: { range: [2024.8, 2035.3], tickvals: [2025, 2027, 2029, 2031, 2033, 2035], showgrid: false },
      yaxis: { range: [-3, 104], tickvals: [0, 25, 50, 75, 100], ticksuffix: "%", title: "Educated wage-advantage loss (%, up = worse)", gridcolor: "#f0f0f0" },
    };

    Plotly.newPlot(el, traces, layout, PLOTLY_CFG);
  }

  // --- 4. Model 3 detail (Rentier State) ---
  function renderRentier() {
    const el = document.getElementById("chart-rentier");
    if (!el || !DATA) return;
    el.innerHTML = "";

    const traces = DATA.rentier
      .filter((s) => s.id !== "us_no_div" || ACTIVE_ID === "us_no_div")
      .map((s) => ({
        type: "scatter",
        mode: "lines+markers",
        name: s.name,
        x: s.years,
        y: s.nonhuman_pct,
        opacity: lineOpacity(s.id),
        line: { color: s.color, width: lineWidth(s.id, 2.5), dash: dashStyle(s.dash) },
        marker: { size: 6, color: s.color },
        hovertemplate: `<b>${s.name}</b><br>Non-human GDP: <b>%{y:.1f}%</b><extra></extra>`,
      }));

    const refs = [
      { y: 41.8, text: "Australia (42%)", dy: -3.4 },
      { y: 54.2, text: "Norway (54%)", dy: 2.2 },
      { y: 63.2, text: "UAE (63%)", dy: 2.2 },
      { y: 72.5, text: "Qatar (73%)", dy: 2.2 },
      { y: 90.3, text: "Venezuela (90%)", dy: 2.2 },
    ];
    const shapes = refs.map((r) => ({ type: "line", x0: 2025, x1: 2035, y0: r.y, y1: r.y, line: { color: "#dcdcdc", width: 1, dash: "dot" } }));
    shapes.push({ type: "line", x0: 2032, x1: 2032, y0: 36, y1: 100, line: { color: "#e5e5e5", width: 1, dash: "dot" } });

    const annotations = refs.map((r) => ({ x: 2025.1, y: r.y + r.dy, text: r.text, showarrow: false, xanchor: "left", font: { size: 10, color: "#737373" } }));
    annotations.push({ x: 2032.12, y: 37.5, text: "2032: 80% AI permits", showarrow: false, xanchor: "left", font: { size: 10, color: "#737373" } });

    const layout = {
      paper_bgcolor: "#ffffff",
      plot_bgcolor: "#ffffff",
      font: { family: SANS, color: "#14202e", size: 11.5 },
      margin: { l: 62, r: 16, t: 18, b: 68 },
      height: 410,
      hovermode: "x unified",
      legend: { orientation: "h", y: -0.2, x: 0, font: { size: 11 } },
      shapes,
      annotations,
      xaxis: { range: [2024.8, 2035.3], tickvals: [2025, 2027, 2029, 2031, 2033, 2035], showgrid: false },
      yaxis: { range: [35, 104], tickvals: [40, 60, 80, 100], ticksuffix: "%", title: "Non-human GDP share (%, up = worse)", gridcolor: "#f0f0f0" },
    };

    Plotly.newPlot(el, traces, layout, PLOTLY_CFG);
  }

  // --- 5. Interactive sortable & searchable scenario/sensitivity table ---
  function renderTable() {
    const host = document.getElementById("scenario-table-host");
    if (!host || !DATA) return;

    const cols = [
      { key: "scenario", label: "Scenario" },
      { key: "year", label: "Year" },
      { key: "psi_x2025", label: "PSI (vs 2025)" },
      { key: "psi_central", label: "PSI score" },
      { key: "psi_2025_fiscal", label: "2025 debt" },
      { key: "psi_const_debt", label: "$37T debt" },
      { key: "cog_peak_loss", label: "Ed. pay loss" },
      { key: "nonhuman_gdp_pct", label: "Non-human GDP" },
    ];

    const q = SEARCH_Q.trim().toLowerCase();
    const filtered = DATA.table_rows.filter((r) => {
      if (!q) return true;
      return r.scenario.toLowerCase().includes(q) || r.note.toLowerCase().includes(q);
    });

    const sorted = filtered.slice().sort((a, b) => {
      const va = a[SORT_COL];
      const vb = b[SORT_COL];
      if (va === null || va === undefined) return 1;
      if (vb === null || vb === undefined) return -1;
      if (typeof va === "string") return SORT_ASC ? va.localeCompare(vb) : vb.localeCompare(va);
      return SORT_ASC ? va - vb : vb - va;
    });

    const fmt = (v, suffix = "") => (v === null || v === undefined ? "—" : `${v}${suffix}`);
    const arrow = (k) => (k === SORT_COL ? (SORT_ASC ? " ▲" : " ▼") : "");

    const thead = `<thead><tr>${cols
      .map((c) => `<th data-col="${c.key}">${c.label}${arrow(c.key)}</th>`)
      .join("")}</tr></thead>`;

    const tbody = `<tbody>${sorted
      .map((r) => {
        const cls = ACTIVE_ID === "all" ? "" : r.id === ACTIVE_ID ? "highlighted" : "dimmed";
        const rng = `${r.psi_lo_x2025}x–${r.psi_hi_x2025}x`;
        return `<tr class="${cls}" title="${r.note.replace(/"/g, "&quot;")}">
          <td>${r.scenario}</td>
          <td>${r.year}</td>
          <td title="Full range: ${rng}"><b>${r.psi_x2025}x</b></td>
          <td>${fmt(r.psi_central)}</td>
          <td>${fmt(r.psi_2025_fiscal)}</td>
          <td>${fmt(r.psi_const_debt)}</td>
          <td>${fmt(r.cog_peak_loss, "%")}</td>
          <td>${fmt(r.nonhuman_gdp_pct, "%")}</td>
        </tr>`;
      })
      .join("")}</tbody>`;

    host.innerHTML = `<table class="interactive-table">${thead}${tbody}</table>`;

    host.querySelectorAll("th[data-col]").forEach((th) => {
      th.addEventListener("click", () => {
        const col = th.getAttribute("data-col");
        if (SORT_COL === col) {
          SORT_ASC = !SORT_ASC;
        } else {
          SORT_COL = col;
          SORT_ASC = col === "scenario";
        }
        renderTable();
      });
    });
  }

  function renderScenarioBar() {
    const bar = document.getElementById("scenario-bar");
    if (!bar || !DATA) return;
    bar.innerHTML =
      '<span class="scenario-bar-label">Highlight path:</span>' +
      DATA.scenarios
        .map((s) => {
          const active = s.id === ACTIVE_ID ? " active" : "";
          const dot = s.id === "all" ? "" : `<span class="scenario-dot" style="background:${s.color}"></span>`;
          return `<button type="button" class="scenario-pill${active}" data-sid="${s.id}">${dot}${s.label}</button>`;
        })
        .join("");

    bar.querySelectorAll("button[data-sid]").forEach((btn) => {
      btn.addEventListener("click", () => {
        ACTIVE_ID = btn.getAttribute("data-sid");
        renderScenarioBar();
        renderAllViews();
      });
    });
  }

  function renderAllViews() {
    renderSmallMultiples();
    renderTurchin();
    renderCampante();
    renderRentier();
    renderTable();
  }

  async function init() {
    if (typeof Plotly === "undefined") return;
    try {
      const resp = await fetch("./data/chart_data.json");
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      DATA = await resp.json();
      renderScenarioBar();
      renderAllViews();

      const search = document.getElementById("table-search");
      if (search) {
        search.addEventListener("input", (ev) => {
          SEARCH_Q = ev.target.value || "";
          renderTable();
        });
      }
    } catch (err) {
      console.error("Interactive viewer load failed; keeping static PNG fallback.", err);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();

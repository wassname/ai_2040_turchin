// Interactive Plotly.js charts for AI 2040 political instability report.
// Reads single-source-of-truth data from ./data/chart_data.json (exported by scripts/plot_psi.py).
// Keeps static PNGs inside each container as automatic fallback when offline or if JS is disabled.

(function () {
  const FONT = 'Georgia, Charter, "Times New Roman", serif';
  const SANS = '-apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif';
  const PLOTLY_CFG = {
    responsive: true,
    displaylogo: false,
    displayModeBar: "hover",
    modeBarButtonsToRemove: ["select2d", "lasso2d", "autoScale2d"],
  };

  function clearFallback(el) {
    el.innerHTML = "";
  }

  function hexToRgba(hex, alpha) {
    const clean = hex.replace("#", "");
    const r = parseInt(clean.slice(0, 2), 16);
    const g = parseInt(clean.slice(2, 4), 16);
    const b = parseInt(clean.slice(4, 6), 16);
    return `rgba(${r}, ${g}, ${b}, ${alpha})`;
  }

  function renderAgreement(data) {
    const el = document.getElementById("chart-agreement");
    if (!el) return;
    clearFallback(el);

    const SHORT_LABELS = {
      plan_d_race_us: "US Race / Default<br>(2031–32)",
      plan_a_us_no_reform: "US without dividend<br>(2035)",
      plan_a_row_aid_only: "Service non-hubs<br>(foreign aid, 2035)",
      plan_a_resource_exporter: "Resource exporter<br>(Australia, illust.)",
      plan_a_us_total: "US Plan A + Dividend<br>(2035)",
      baseline_no_ai: "No-AI / Plan S pause<br>(2035)",
    };
    const rows = data.agreement.slice().reverse();
    const yLabels = rows.map((r) => SHORT_LABELS[r.key] || r.label);
    const traces = [];

    // Column 1: Turchin PSI central dot + debt-guess range bars
    traces.push({
      type: "scatter",
      mode: "markers+text",
      xaxis: "x",
      yaxis: "y",
      x: rows.map((r) => r.psi_central),
      y: yLabels,
      text: rows.map((r) =>
        r.psi_central < 1
          ? `${r.psi_central.toFixed(2)}x`
          : r.psi_central < 10
          ? `${r.psi_central.toFixed(1)}x`
          : `${r.psi_central.toFixed(0)}x`
      ),
      textposition: "top center",
      textfont: { family: SANS, size: 11, color: rows.map((r) => r.color) },
      error_x: {
        type: "data",
        symmetric: false,
        array: rows.map((r) => Math.max(0, r.psi_high - r.psi_central)),
        arrayminus: rows.map((r) => Math.max(0, r.psi_central - r.psi_low)),
        color: "#888888",
        thickness: 2,
        width: 5,
      },
      marker: { size: 11, color: rows.map((r) => r.color) },
      customdata: rows.map((r) => [r.psi_low.toFixed(2), r.psi_high.toFixed(2), r.tag]),
      hovertemplate:
        "<b>%{y}</b><br>Turchin PSI: <b>%{x:.2f}x</b> of 2025<br>Debt-guess range: %{customdata[0]}x - %{customdata[1]}x<br>Model pattern: %{customdata[2]}<extra></extra>",
      showlegend: false,
    });

    // Column 2: Campante & Chor peak loss
    traces.push({
      type: "scatter",
      mode: "markers+text",
      xaxis: "x2",
      yaxis: "y",
      x: rows.map((r) => r.cog_peak_loss),
      y: yLabels,
      text: rows.map((r) => `${Math.round(r.cog_peak_loss)}%`),
      textposition: "middle right",
      textfont: { family: SANS, size: 11, color: rows.map((r) => r.color) },
      marker: { size: 11, color: rows.map((r) => r.color) },
      hovertemplate:
        "<b>%{y}</b><br>Peak educated-premium loss: <b>%{x:.0f}%</b><br>(45% = US educated pay drops below manual pay)<extra></extra>",
      showlegend: false,
    });

    // Column 3: Rentier-State non-human GDP share
    traces.push({
      type: "scatter",
      mode: "markers+text",
      xaxis: "x3",
      yaxis: "y",
      x: rows.map((r) => r.nonhuman_gdp_pct),
      y: yLabels,
      text: rows.map((r) => `${Math.round(r.nonhuman_gdp_pct)}% (${r.tag})`),
      textposition: "middle right",
      textfont: { family: SANS, size: 10.5, color: rows.map((r) => r.color) },
      marker: { size: 11, color: rows.map((r) => r.color) },
      hovertemplate:
        "<b>%{y}</b><br>Non-human share of GDP: <b>%{x:.1f}%</b><br>Compare: Australia 42%, Norway 54%, UAE 63%, Qatar 73%, Venezuela 90%<extra></extra>",
      showlegend: false,
    });

    const shapes = [
      // Highlight US Plan A + Dividend row (index 1 in reversed list)
      {
        type: "rect",
        xref: "paper",
        yref: "y",
        x0: 0,
        x1: 1,
        y0: 0.55,
        y1: 1.45,
        fillcolor: "rgba(29, 78, 216, 0.07)",
        line: { width: 0 },
        layer: "below",
      },
      // Reference dotted lines: 2020 US turmoil, 2025 baseline, US parity, Norway, Qatar
      { type: "line", xref: "x", yref: "paper", x0: 0.67, x1: 0.67, y0: 0, y1: 1, line: { color: "#c8c8c8", width: 1, dash: "dot" } },
      { type: "line", xref: "x", yref: "paper", x0: 1.0, x1: 1.0, y0: 0, y1: 1, line: { color: "#b5b5b5", width: 1 } },
      { type: "line", xref: "x2", yref: "paper", x0: 44.7, x1: 44.7, y0: 0, y1: 1, line: { color: "#c8c8c8", width: 1, dash: "dot" } },
      { type: "line", xref: "x3", yref: "paper", x0: 54.2, x1: 54.2, y0: 0, y1: 1, line: { color: "#c8c8c8", width: 1, dash: "dot" } },
      { type: "line", xref: "x3", yref: "paper", x0: 72.5, x1: 72.5, y0: 0, y1: 1, line: { color: "#c8c8c8", width: 1, dash: "dot" } },
    ];

    // Add thin neutral stems for Columns 2 & 3
    rows.forEach((r, idx) => {
      shapes.push({
        type: "line",
        xref: "x2",
        yref: "y",
        x0: 0,
        x1: r.cog_peak_loss,
        y0: idx,
        y1: idx,
        line: { color: "#dddddd", width: 1.5 },
        layer: "below",
      });
      shapes.push({
        type: "line",
        xref: "x3",
        yref: "y",
        x0: 40,
        x1: r.nonhuman_gdp_pct,
        y0: idx,
        y1: idx,
        line: { color: "#dddddd", width: 1.5 },
        layer: "below",
      });
    });

    const layout = {
      paper_bgcolor: "#ffffff",
      plot_bgcolor: "#ffffff",
      font: { family: SANS, color: "#14202e", size: 11.5 },
      margin: { l: 158, r: 16, t: 74, b: 56 },
      height: 460,
      hovermode: "closest",
      shapes,
      yaxis: {
        showgrid: false,
        zeroline: false,
        tickfont: { size: 11, color: "#14202e" },
      },
      xaxis: {
        domain: [0.0, 0.27],
        type: "log",
        range: [Math.log10(0.04), Math.log10(65)],
        tickvals: [0.1, 1, 10],
        ticktext: ["0.1x", "1x", "10x"],
        title: { text: "Multiple of 2025 (log)", font: { size: 10.5 } },
        gridcolor: "#f0f0f0",
      },
      xaxis2: {
        domain: [0.33, 0.60],
        range: [0, 124],
        tickvals: [0, 25, 50, 75, 100],
        ticktext: ["0%", "25%", "50%", "75%", "100%"],
        title: { text: "Educated premium loss", font: { size: 10.5 } },
        gridcolor: "#f0f0f0",
      },
      xaxis3: {
        domain: [0.66, 1.0],
        range: [40, 178],
        tickvals: [40, 60, 80, 100],
        ticktext: ["40%", "60%", "80%", "100%"],
        title: { text: "Non-human GDP share", font: { size: 10.5 } },
        gridcolor: "#f0f0f0",
      },
      annotations: [
        { xref: "x domain", yref: "paper", x: 0, y: 1.18, text: "<b>1. Turchin unrest</b><br>(bars = debt range)", align: "left", showarrow: false, xanchor: "left", font: { size: 11 } },
        { xref: "x2 domain", yref: "paper", x: 0, y: 1.18, text: "<b>2. Campante & Chor</b><br>(no debt guesses)", align: "left", showarrow: false, xanchor: "left", font: { size: 11 } },
        { xref: "x3 domain", yref: "paper", x: 0, y: 1.18, text: "<b>3. Rentier state</b><br>(no debt guesses)", align: "left", showarrow: false, xanchor: "left", font: { size: 11 } },
        { xref: "x2", yref: "paper", x: 44.7, y: 1.03, text: "US parity", showarrow: false, font: { size: 9.5, color: "#666" } },
        { xref: "x3", yref: "paper", x: 52.5, y: 1.03, text: "Norway", xanchor: "right", showarrow: false, font: { size: 9.5, color: "#666" } },
        { xref: "x3", yref: "paper", x: 74.0, y: 1.03, text: "Qatar", xanchor: "left", showarrow: false, font: { size: 9.5, color: "#666" } },
      ],
    };

    Plotly.newPlot(el, traces, layout, PLOTLY_CFG);
  }

  function renderTurchin(data) {
    const el = document.getElementById("chart-turchin");
    if (!el) return;
    clearFallback(el);

    const traces = [];
    data.turchin.forEach((s) => {
      // Uncertainty band (hover skipped; toggled with main line via legendgroup)
      traces.push({
        type: "scatter",
        mode: "lines",
        x: s.years.concat(s.years.slice().reverse()),
        y: s.high.concat(s.low.slice().reverse()),
        fill: "toself",
        fillcolor: hexToRgba(s.color, 0.11),
        line: { color: "transparent" },
        legendgroup: s.key,
        showlegend: false,
        hoverinfo: "skip",
      });
      traces.push({
        type: "scatter",
        mode: "lines+markers",
        name: s.name,
        legendgroup: s.key,
        x: s.years,
        y: s.central,
        line: { color: s.color, width: 2.6, dash: s.dash === "dash" ? "dash" : "solid" },
        marker: { size: 6, color: s.color },
        customdata: s.years.map((_, i) => [s.low[i].toFixed(2), s.high[i].toFixed(2)]),
        hovertemplate:
          `<b>${s.name}</b><br>Year: %{x}<br>Central: <b>%{y:.2f}x</b> of 2025<br>Debt-guess range: %{customdata[0]}x - %{customdata[1]}x<extra></extra>`,
      });
    });

    const eras = data.benchmarks.us_era_psi_x2025;
    const shapes = [
      { type: "line", x0: 2025, x1: 2035, y0: 1.0, y1: 1.0, line: { color: "#cccccc", width: 1 } },
      { type: "line", x0: 2025, x1: 2035, y0: eras["2020"], y1: eras["2020"], line: { color: "#d4d4d4", width: 1, dash: "dot" } },
      { type: "line", x0: 2025, x1: 2035, y0: eras["2010"], y1: eras["2010"], line: { color: "#d4d4d4", width: 1, dash: "dot" } },
      { type: "line", x0: 2025, x1: 2035, y0: eras["2000"], y1: eras["2000"], line: { color: "#d4d4d4", width: 1, dash: "dot" } },
      { type: "line", x0: 2032, x1: 2032, y0: 0.04, y1: 35, line: { color: "#e0e0e0", width: 1, dash: "dot" } },
    ];

    const annotations = [
      { x: 2025.1, y: Math.log10(eras["2020"]), yshift: -10, text: "US 2020 turmoil (0.67x; 31x above 1980)", showarrow: false, xanchor: "left", font: { size: 10.5, color: "#666" } },
      { x: 2025.1, y: Math.log10(eras["2010"]), yshift: -10, text: "US 2010 Occupy / Tea Party (0.28x)", showarrow: false, xanchor: "left", font: { size: 10.5, color: "#666" } },
      { x: 2025.1, y: Math.log10(eras["2000"]), yshift: -10, text: "US 2000 (0.08x; calm 1980 = 0.02x)", showarrow: false, xanchor: "left", font: { size: 10.5, color: "#666" } },
      { x: 2032.1, y: Math.log10(26), text: "2032: AI permits start<br>(Race breaks model)", showarrow: false, xanchor: "left", font: { size: 10.5, color: "#666" } },
    ];

    const layout = {
      paper_bgcolor: "#ffffff",
      plot_bgcolor: "#ffffff",
      font: { family: SANS, color: "#14202e", size: 12 },
      margin: { l: 64, r: 20, t: 24, b: 86 },
      height: 455,
      hovermode: "x unified",
      shapes,
      annotations,
      legend: { orientation: "h", y: -0.22, x: 0, font: { size: 11 } },
      xaxis: { range: [2024.8, 2035.3], tickvals: [2025, 2027, 2029, 2031, 2033, 2035], title: "Year", showgrid: false },
      yaxis: {
        type: "log",
        range: [Math.log10(0.04), Math.log10(38)],
        tickvals: [0.1, 0.5, 1, 5, 20],
        ticktext: ["0.1x", "0.5x", "1x", "5x", "20x"],
        title: "Unrest pressure (multiple of 2025; up = worse)",
        gridcolor: "#f0f0f0",
      },
    };

    Plotly.newPlot(el, traces, layout, PLOTLY_CFG);
  }

  function renderCampante(data) {
    const el = document.getElementById("chart-cognitive");
    if (!el) return;
    clearFallback(el);

    const traces = data.campante_chor.map((s) => ({
      type: "scatter",
      mode: "lines+markers",
      name: s.name,
      x: s.years,
      y: s.loss_pct,
      line: { color: s.color, width: 2.7, dash: s.dash === "dash" ? "dash" : "solid" },
      marker: { size: 6, color: s.color },
      hovertemplate: `<b>${s.name}</b><br>Year: %{x}<br>Loss of educated premium: <b>%{y:.1f}%</b><extra></extra>`,
    }));

    const parity = data.benchmarks.us_parity_loss_pct;
    const layout = {
      paper_bgcolor: "#ffffff",
      plot_bgcolor: "#ffffff",
      font: { family: SANS, color: "#14202e", size: 12 },
      margin: { l: 64, r: 20, t: 24, b: 80 },
      height: 430,
      hovermode: "x unified",
      legend: { orientation: "h", y: -0.22, x: 0, font: { size: 11 } },
      shapes: [
        { type: "line", x0: 2025, x1: 2035, y0: parity, y1: parity, line: { color: "#c8c8c8", width: 1.2, dash: "dot" } },
      ],
      annotations: [
        { x: 2025.1, y: parity + 4.5, text: "US breaking point (45%): educated pay falls below manual pay", showarrow: false, xanchor: "left", font: { size: 10.5, color: "#666" } },
      ],
      xaxis: { range: [2024.8, 2035.3], tickvals: [2025, 2027, 2029, 2031, 2033, 2035], title: "Year", showgrid: false },
      yaxis: { range: [-3, 104], tickvals: [0, 25, 50, 75, 100], ticksuffix: "%", title: "Loss of educated wage advantage (up = worse)", gridcolor: "#f0f0f0" },
    };

    Plotly.newPlot(el, traces, layout, PLOTLY_CFG);
  }

  function renderRentier(data) {
    const el = document.getElementById("chart-rentier");
    if (!el) return;
    clearFallback(el);

    const traces = data.rentier.map((s) => ({
      type: "scatter",
      mode: "lines+markers",
      name: s.name,
      x: s.years,
      y: s.nonhuman_pct,
      line: { color: s.color, width: 2.7, dash: s.dash === "dash" ? "dash" : "solid" },
      marker: { size: 6, color: s.color },
      hovertemplate: `<b>${s.name}</b><br>Year: %{x}<br>Non-human share of GDP: <b>%{y:.1f}%</b><extra></extra>`,
    }));

    const countryRefs = [
      { y: 41.8, text: "Australia today (42% - taxpayer democracy)", dy: -3.6 },
      { y: 54.2, text: "Norway today (54% - oil + broad taxes)", dy: 2.1 },
      { y: 63.2, text: "UAE today (63% - Gulf rentier)", dy: 2.1 },
      { y: 72.5, text: "Qatar today (73% - extreme rentier)", dy: 2.1 },
      { y: 90.3, text: "Venezuela today (90% - petrostate)", dy: 2.1 },
    ];
    const shapes = countryRefs.map((c) => ({
      type: "line",
      x0: 2025,
      x1: 2035,
      y0: c.y,
      y1: c.y,
      line: { color: "#d8d8d8", width: 1, dash: "dot" },
    }));
    shapes.push({ type: "line", x0: 2032, x1: 2032, y0: 36, y1: 100, line: { color: "#e0e0e0", width: 1, dash: "dot" } });

    const annotations = countryRefs.map((c) => ({
      x: 2025.1,
      y: c.y + c.dy,
      text: c.text,
      showarrow: false,
      xanchor: "left",
      font: { size: 10.5, color: "#666" },
    }));
    annotations.push({
      x: 2032.15,
      y: 38.5,
      text: "2032 (Plan A): US federal revenue<br>crosses 80% AI permits (~100% by 2034)",
      showarrow: false,
      xanchor: "left",
      yanchor: "bottom",
      font: { size: 10, color: "#666" },
    });

    const layout = {
      paper_bgcolor: "#ffffff",
      plot_bgcolor: "#ffffff",
      font: { family: SANS, color: "#14202e", size: 12 },
      margin: { l: 64, r: 20, t: 24, b: 80 },
      height: 455,
      hovermode: "x unified",
      legend: { orientation: "h", y: -0.22, x: 0, font: { size: 11 } },
      shapes,
      annotations,
      xaxis: { range: [2024.8, 2035.3], tickvals: [2025, 2027, 2029, 2031, 2033, 2035], title: "Year", showgrid: false },
      yaxis: { range: [35, 104], tickvals: [40, 60, 80, 100], ticksuffix: "%", title: "Non-human share of GDP (up = less citizen leverage)", gridcolor: "#f0f0f0" },
    };

    Plotly.newPlot(el, traces, layout, PLOTLY_CFG);
  }

  async function init() {
    if (typeof Plotly === "undefined") return;
    try {
      const resp = await fetch("./data/chart_data.json");
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      renderAgreement(data);
      renderTurchin(data);
      renderCampante(data);
      renderRentier(data);
    } catch (err) {
      console.error("Interactive chart load failed; keeping static PNG fallback.", err);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();

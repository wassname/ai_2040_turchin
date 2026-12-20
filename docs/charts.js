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

  // In models 2 and 3 the two fiscal variants share the same economic inputs.
  function sharedPaths(series) {
    const pairs = [
      ["non_us_services", "non_us_resources", "Plan A: Non-US (services & resources)"],
      ["us_plan_a", "us_no_div", "Plan A: US (with & without dividend)"],
    ];
    return series.flatMap((s) => {
      const pair = pairs.find(([a, b]) => s.id === a || s.id === b);
      if (!pair) return [s];
      const [a, b, name] = pair;
      const selected = ACTIVE_ID === b ? b : a;
      return s.id === selected ? [{ ...s, name }] : [];
    });
  }

  function detailTraces(series, metric, label) {
    const psi = metric === "central";
    const unit = psi ? "x" : "%";
    const sensitivity = psi ? "Fiscal & wage checks" : "Adoption ±1 year";
    return series.map((s) => ({
      type: "scatter", mode: "lines+markers", name: s.name, legendgroup: s.id,
      x: s.years, y: s[metric], opacity: lineOpacity(s.id),
      line: { color: s.color, width: lineWidth(s.id, 2.5), dash: dashStyle(s.dash) },
      marker: { size: 6, color: s.color, symbol: s.id === "non_us_resources" ? "diamond" : "circle" },
      customdata: s.low.map((lo, i) => [lo, s.high[i]]),
      hovertemplate: `<b>${s.name}</b><br>${label}: <b>%{y:.2f}${unit}</b>` +
        `<br>${sensitivity}: %{customdata[0]:.2f}${unit}–%{customdata[1]:.2f}${unit}<extra></extra>`,
    }));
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

  const REF_HOVER = {
    bgcolor: "#14202e",
    bordercolor: "#14202e",
    font: { family: SANS, color: "#fffff8", size: 11.5 },
  };

  function refNote(opts, tip) {
    return {
      showarrow: false,
      captureevents: true,
      hovertext: tip,
      hoverlabel: REF_HOVER,
      ...opts,
    };
  }

  // Labels where PSI lines leave the 0-6.6x chart, computed in scripts/plot_psi.py.
  // After a model break, continue the last observed slope to 2040 as a dotted trend.
  function trendTo2040(s) {
    const n = s.central.length, slope = s.central[n - 1] - s.central[n - 2], x0 = s.years[n - 1];
    return { x: [x0, 2040], y: [s.central[n - 1], s.central[n - 1] + slope * (2040 - x0)] };
  }

  function capNotes(xref, yref, size) {
    return DATA.turchin
      .filter((s) => s.cap && s.id !== "us_race")
      .map((s) => {
        const pos = s.cap.broken
          ? { x: s.cap.x - 0.15, y: 5.35, xanchor: "right" }
          : s.id === "non_us_resources"
            ? { x: s.cap.x + 0.25, y: 5.72, xanchor: "left" }
            : { x: s.cap.x + 0.18, y: 6.22, xanchor: "left" };
        return {
          xref, yref, showarrow: false, ...pos,
          text: `<b>↑ ${s.cap.text.replace(" (2040)", "")}</b>`, font: { size, color: s.color },
        };
      });
  }

  const TIPS = {
    us2025:
      "<b>US 2025 baseline (aligned across both panels)</b><br>" +
      "Panel 1: 1.0x stress · Panel 2: 45.6% non-labor GDP (54.4% human wages).<br>" +
      "Curves rising above this line worsen relative to today's United States.",
    us2020:
      "<b>US 2020 turmoil (0.67x of 2025)</b><br>" +
      "Already ~31x above calm 1980 US, right beside UK 2016 Brexit (~0.7x),<br>" +
      "France Yellow Vests (~0.7x), and Chile 2019 (~0.8x). More in Section 1.",
    us2010:
      "<b>US 2010 post-GFC (0.28x of 2025)</b><br>" +
      "Post-2008 financial crisis baseline (PSI 33.4), before the 2010s polarization surge.",
    us1860:
      "<b>US 1860 Civil War (2.9x–4.3x)</b><br>" +
      "Fitted assuming calm 1980 US ≈ calm 1830 US on Turchin's worker-and-elite<br>" +
      "formula (Bleeding Kansas to outbreak). More in Section 1.",
    earlyModern:
      "<b>England 1640 & France 1789 (~2.7x)</b><br>" +
      "Fitted assuming early-modern revolution rarity (+3.5 SD in Goldstone 1991)<br>" +
      "matches +3.5 SD on US log-stress. More in Section 1.",
    stateDep50:
      "<b>50% majority state-funded</b><br>" +
      "Above this line, more than half of adult wage-plus-dividend<br>" +
      "income comes from government checks rather than earned work.",
    permits2032:
      "<b>2032 AI compute permits</b><br>" +
      "In AI 2040 Plan A, US federal compute permit fees kick in at scale,<br>" +
      "funding dividends and replacing ~80% of federal tax revenue.",
    raceBreak:
      "<b>US Race breaks in 2032 (wages → 0.01% of GDP)</b><br>" +
      "Human wages plunge from 21% to 0.01% of GDP in 2032, blowing up<br>" +
      "Turchin's 1/wage term past thousands of times 2025.<br>" +
      "The dotted line only continues the 2030–31 slope.",
    glut1970s:
      "<b>1970s US graduate glut (~10% pay-advantage loss)</b><br>" +
      "When baby-boomer college grads flooded the market, the US college wage<br>" +
      "premium fell ~10% (Katz & Murphy 1992): the biggest modern US dip, tiny beside AI 2040.",
    manualPay:
      "<b>Manual pay parity (45% loss)</b><br>" +
      "In 2025 cognitive work pays ~1.8x manual labor in AI 2040.<br>" +
      "Crossing 45% means educated cognitive work earns no more than manual labor.",
    australia:
      "<b>Australia today (41.8% non-labor GDP)</b><br>" +
      "Official ILO labor share is 58.2%: human wages still fund most of the economy and tax base.",
    norway:
      "<b>Norway today (54.2% non-labor GDP)</b><br>" +
      "North Sea oil raises capital share (ILO 2026), yet high broad taxes and<br>" +
      "sovereign-fund rules kept democratic accountability strong.",
    uae:
      "<b>UAE today (63.2% non-labor GDP)</b><br>" +
      "Oil-rent state (ILO 2026): generous citizen benefits keep streets calm<br>" +
      "alongside non-democratic rule and tight speech controls.",
    qatar:
      "<b>Qatar today (72.5% non-labor GDP)</b><br>" +
      "Rentier petrostate (ILO 2026): state revenue comes overwhelmingly from<br>" +
      "concentrated resource rents rather than broad citizen income taxes.",
    venezuela:
      "<b>Venezuela today (90.3% non-labor GDP)</b><br>" +
      "Extreme rentier collapse (ILO 2026): human wages fall under 10% of GDP,<br>" +
      "leaving ordinary citizens with minimal economic bargaining power.",
  };

  // --- 1. Small-multiples 2-panel interactive hero (all 2025-2040, all UP = WORSE) ---
  function renderSmallMultiples() {
    const el = document.getElementById("chart-agreement");
    if (!el || !DATA) return;
    el.innerHTML = "";

    const traces = [];
    const eras = DATA.benchmarks.us_era_psi_x2025;

    // Panel 1: Turchin PSI
    DATA.turchin.forEach((s) => {
      traces.push({
        type: "scatter",
        mode: "lines+markers",
        xaxis: "x",
        yaxis: "y",
        name: s.name,
        x: s.years,
        y: s.central,
        opacity: lineOpacity(s.id),
        line: { color: s.color, width: lineWidth(s.id, 2.5), dash: dashStyle(s.dash) },
        marker: { size: 5.5, color: s.color, symbol: s.id === "non_us_resources" ? "diamond" : "circle" },
        hovertemplate: `<b>${s.name}</b> (%{x})<br>Turchin PSI: <b>%{y:.2f}x</b> of 2025<extra></extra>`,
        showlegend: false,
      });
      if (s.cap && s.cap.broken) {
        traces.push({
          type: "scatter",
          mode: "lines",
          xaxis: "x",
          yaxis: "y",
          name: `${s.name} (${s.cap.broken} break)`,
          x: [s.years[s.years.length - 1], s.years[s.years.length - 1] + 0.45],
          y: [s.central[s.central.length - 1], 6.7],
          opacity: lineOpacity(s.id),
          line: { color: s.color, width: lineWidth(s.id, 2.1), dash: "dot" },
          hoverinfo: "skip",
          showlegend: false,
        });
      }
    });

    // Panel 2: Lost human economic power (Non-labor GDP share, Ross 2001)
    sharedPaths(DATA.rentier).forEach((s) => {
      traces.push({
        type: "scatter",
        mode: "lines+markers",
        xaxis: "x2",
        yaxis: "y2",
        name: s.name,
        x: s.years,
        y: s.nonhuman_pct,
        opacity: lineOpacity(s.id),
        line: { color: s.color, width: lineWidth(s.id, 2.5), dash: dashStyle(s.dash) },
        marker: { size: 5.5, color: s.color },
        hovertemplate: `<b>${s.name}</b> (%{x})<br>Non-human GDP: <b>%{y:.1f}%</b><extra></extra>`,
        showlegend: false,
      });
    });

    const shapes = [
      { type: "line", xref: "paper", yref: "paper", x0: 0, x1: 1, y0: 1/6, y1: 1/6, layer: "below", line: { color: "#9ca6af", width: 1.3 } },
      { type: "line", xref: "x", yref: "y", x0: 2025, x1: 2040, y0: eras["2020"], y1: eras["2020"], line: { color: "#dcdcdc", width: 1, dash: "dot" } },
      { type: "rect", xref: "x", yref: "y", x0: 2025, x1: 2040, y0: 2.9, y1: 4.3, layer: "below", fillcolor: "rgba(156,163,175,0.11)", line: { width: 0 } },
      { type: "line", xref: "x", yref: "y", x0: 2025, x1: 2040, y0: 2.9, y1: 2.9, line: { color: "#d4d4d4", width: 0.9, dash: "dot" } },
      { type: "line", xref: "x", yref: "y", x0: 2025, x1: 2040, y0: 4.3, y1: 4.3, line: { color: "#d4d4d4", width: 0.9, dash: "dot" } },
      { type: "line", xref: "x", yref: "y", x0: 2025, x1: 2040, y0: 2.7, y1: 2.7, line: { color: "#d4d4d4", width: 0.9, dash: "dot" } },
      { type: "line", xref: "x2", yref: "y2", x0: 2025, x1: 2040, y0: 54.2, y1: 54.2, line: { color: "#dcdcdc", width: 1, dash: "dot" } },
      { type: "line", xref: "x2", yref: "y2", x0: 2025, x1: 2040, y0: 72.5, y1: 72.5, line: { color: "#dcdcdc", width: 1, dash: "dot" } },
      { type: "line", xref: "x2", yref: "y2", x0: 2025, x1: 2040, y0: 90.3, y1: 90.3, line: { color: "#dcdcdc", width: 1, dash: "dot" } },
    ];

    const annotations = [
      { xref: "x domain", yref: "paper", x: 0, y: 1.15, align: "left", text: "<b>1. Street unrest</b><br><span style='font-size:10.5px;color:#555555'>(PSI, Turchin 2020)</span>", showarrow: false, xanchor: "left", font: { size: 12 } },
      { xref: "x2 domain", yref: "paper", x: 0, y: 1.15, align: "left", text: "<b>2. Lost human economic power</b><br><span style='font-size:10.5px;color:#555555'>(Non-labor GDP, Ross 2001)</span>", showarrow: false, xanchor: "left", font: { size: 12 } },
      refNote({ xref: "x", yref: "paper", x: 2039.8, y: 1/6, yshift: -7, text: "US 2025 ⓘ", xanchor: "right", font: { size: 10, color: "#555555" } }, TIPS.us2025),
      refNote({ xref: "x", yref: "y", x: 2025.2, y: eras["2020"] - 0.25, text: "US 2020 ⓘ", xanchor: "left", font: { size: 10, color: "#737373" } }, TIPS.us2020),
      refNote({ xref: "x", yref: "y", x: 2025.2, y: 4.52, text: "US 1860 Civil War ⓘ", xanchor: "left", font: { size: 9.5, color: "#737373" } }, TIPS.us1860),
      refNote({ xref: "x", yref: "y", x: 2025.2, y: 2.52, text: "England 1640 / France 1789 ⓘ", xanchor: "left", font: { size: 9.0, color: "#737373" } }, TIPS.earlyModern),
      refNote({ xref: "x", yref: "y", x: 2031.1, y: 5.95, text: "<b>↑ breaks<br>2032 ⓘ</b>", xanchor: "right", font: { size: 9.2, color: "#b45309" } }, TIPS.raceBreak),
      ...capNotes("x", "y", 9.5),
      refNote({ xref: "x2", yref: "y2", x: 2025.2, y: 57.5, text: "Norway ⓘ", xanchor: "left", font: { size: 10, color: "#737373" } }, TIPS.norway),
      refNote({ xref: "x2", yref: "y2", x: 2025.2, y: 75.8, text: "Qatar ⓘ", xanchor: "left", font: { size: 10, color: "#737373" } }, TIPS.qatar),
      refNote({ xref: "x2", yref: "y2", x: 2025.2, y: 93.6, text: "Venezuela ⓘ", xanchor: "left", font: { size: 10, color: "#737373" } }, TIPS.venezuela),
    ];

    const layout = {
      paper_bgcolor: "#ffffff",
      plot_bgcolor: "#ffffff",
      font: { family: SANS, color: "#14202e", size: 11.5 },
      margin: { l: 46, r: 20, t: 54, b: 34 },
      height: 415,
      hovermode: "closest",
      shapes,
      annotations,
      xaxis: { domain: [0.0, 0.44], range: [2024.7, 2040.6], tickvals: [2025, 2030, 2035, 2040], showgrid: false },
      yaxis: { range: DATA.overview_limits[0], zeroline: false, tickvals: [0, 2, 4, 6], ticktext: ["0x", "2x", "4x", "6x"], gridcolor: "#f0f0f0" },
      xaxis2: { domain: [0.56, 1.0], range: [2024.7, 2040.6], tickvals: [2025, 2030, 2035, 2040], showgrid: false },
      yaxis2: { anchor: "x2", range: DATA.overview_limits[2], tickvals: [40, 60, 80, 100], ticktext: ["40%", "60%", "80%", "100%"], gridcolor: "#f0f0f0" },
    };

    Plotly.newPlot(el, traces, layout, PLOTLY_CFG);
  }

  // --- 2. Model 1 detail (Turchin PSI) ---
  function renderTurchin() {
    const el = document.getElementById("chart-turchin");
    if (!el || !DATA) return;
    el.innerHTML = "";

    const traces = detailTraces(DATA.turchin, "central", "PSI relative to 2025");
    const race = DATA.turchin.find((s) => s.id === "us_race");
    if (race) {
      traces.push({
        type: "scatter",
        mode: "lines",
        name: "Plan D (Race): US (2032 break)",
        x: [race.years[race.years.length - 1], 2031.42],
        y: [race.central[race.central.length - 1], 6.65],
        opacity: lineOpacity("us_race"),
        line: { color: race.color, width: lineWidth("us_race", 2.2), dash: "dot" },
        hoverinfo: "skip",
        showlegend: false,
      });
    }

    const eras = DATA.benchmarks.us_era_psi_x2025;
    const layout = {
      paper_bgcolor: "#ffffff",
      plot_bgcolor: "#ffffff",
      font: { family: SANS, color: "#14202e", size: 11.5 },
      margin: { l: 62, r: 16, t: 18, b: 68 },
      height: 520,
      hovermode: "x unified",
      legend: { orientation: "h", y: -0.12, x: 0, font: { size: 11 } },
      shapes: [
        { type: "line", x0: 2025, x1: 2040, y0: 1.0, y1: 1.0, line: { color: "#d0d0d0", width: 1 } },
        { type: "line", x0: 2025, x1: 2040, y0: eras["2020"], y1: eras["2020"], line: { color: "#dcdcdc", width: 1, dash: "dot" } },
        { type: "line", x0: 2025, x1: 2040, y0: eras["2010"], y1: eras["2010"], line: { color: "#dcdcdc", width: 1, dash: "dot" } },
        { type: "rect", x0: 2025, x1: 2040, y0: 2.9, y1: 4.3, layer: "below", fillcolor: "rgba(156,163,175,0.11)", line: { width: 0 } },
        { type: "line", x0: 2025, x1: 2040, y0: 2.9, y1: 2.9, line: { color: "#d4d4d4", width: 0.9, dash: "dot" } },
        { type: "line", x0: 2025, x1: 2040, y0: 4.3, y1: 4.3, line: { color: "#d4d4d4", width: 0.9, dash: "dot" } },
        { type: "line", x0: 2025, x1: 2040, y0: 2.7, y1: 2.7, line: { color: "#d4d4d4", width: 0.9, dash: "dot" } },
        { type: "line", x0: 2032, x1: 2032, y0: 0, y1: 6.4, line: { color: "#e5e5e5", width: 1, dash: "dot" } },
      ],
      annotations: [
        refNote({ x: 2025.2, y: eras["2020"] - 0.16, text: "US 2020 (0.67x) ⓘ", xanchor: "left", font: { size: 10, color: "#737373" } }, TIPS.us2020),
        refNote({ x: 2025.2, y: eras["2010"] - 0.15, text: "US 2010 (0.28x) ⓘ", xanchor: "left", font: { size: 10, color: "#737373" } }, TIPS.us2010),
        refNote({ x: 2025.2, y: 4.48, text: "US 1860 Civil War (2.9x–4.3x) ⓘ", xanchor: "left", font: { size: 10, color: "#737373" } }, TIPS.us1860),
        refNote({ x: 2025.2, y: 2.52, text: "England 1640 / France 1789 (~2.7x) ⓘ", xanchor: "left", font: { size: 9.5, color: "#737373" } }, TIPS.earlyModern),
        refNote({ x: 2031.2, y: 5.55, text: "<b>Plan D (Race) breaks 2032; dotted = trend ⓘ</b>", xanchor: "right", font: { size: 10, color: "#b45309" } }, TIPS.raceBreak),
        refNote({ x: 2032.15, y: 0.35, text: "2032 permits ⓘ", xanchor: "left", font: { size: 10, color: "#737373" } }, TIPS.permits2032),
        ...capNotes("x", "y", 10),
      ],
      xaxis: { range: [2024.8, 2040.5], tickvals: [2025, 2028, 2031, 2034, 2037, 2040], showgrid: false },
      yaxis: {
        range: [-0.25, 6.6],
        tickvals: [0, 1, 2, 3, 4, 5, 6],
        ticktext: ["0x", "1x", "2x", "3x", "4x", "5x", "6x"],
        title: "Multiple of 2025 PSI (linear, up = worse)",
        gridcolor: "#f0f0f0",
      },
    };

    Plotly.newPlot(el, traces, layout, PLOTLY_CFG);
  }

  // --- 2b. Appendix: 1-to-1 twin of Turchin PSI with wages and handouts separated ---
  function renderTurchinSeparated() {
    const el = document.getElementById("chart-turchin-sep");
    if (!el || !DATA || !DATA.turchin_separated) return;
    el.innerHTML = "";

    const traces = [];
    // Faint dotted Figure 1 baselines behind the 3 handout curves that shift
    DATA.turchin_separated.forEach((s) => {
      if (s.changed && s.orig) {
        traces.push({
          type: "scatter",
          mode: "lines",
          name: `${s.name} (orig)`,
          x: s.years,
          y: s.orig,
          opacity: lineOpacity(s.id) * 0.35,
          line: { color: s.color, width: 1.4, dash: "dot" },
          hoverinfo: "skip",
          showlegend: false,
        });
      }
      traces.push({
        type: "scatter",
        mode: "lines+markers",
        name: s.name,
        legendgroup: s.id,
        x: s.years,
        y: s.central,
        opacity: lineOpacity(s.id),
        line: { color: s.color, width: lineWidth(s.id, 2.5), dash: dashStyle(s.dash) },
        marker: { size: 5.5, color: s.color, symbol: s.id === "non_us_resources" ? "diamond" : "circle" },
        hovertemplate: s.changed
          ? `<b>${s.name}</b><br>%{x}: <b>%{y:.2f}x</b> (2040: ${s.orig_2040}x → ${s.sep_2040}x)<extra></extra>`
          : `<b>${s.name}</b><br>%{x}: <b>%{y:.2f}x</b> (unchanged, no handouts)<extra></extra>`,
      });
    });

    const race = DATA.turchin_separated.find((s) => s.id === "us_race");
    if (race) {
      traces.push({
        type: "scatter",
        mode: "lines",
        name: "Plan D (Race): US (2032 break)",
        x: [race.years[race.years.length - 1], 2031.42],
        y: [race.central[race.central.length - 1], 6.65],
        opacity: lineOpacity("us_race"),
        line: { color: race.color, width: lineWidth("us_race", 2.2), dash: "dot" },
        hoverinfo: "skip",
        showlegend: false,
      });
    }

    const eras = DATA.benchmarks.us_era_psi_x2025;
    const sepCapNotes = [
      { x: 2034.35, y: 6.42, text: "<b>↑ 147x</b>", color: "#b91c1c" },
      { x: 2036.45, y: 6.42, text: "<b>↑ 83x</b>", color: "#7c3aed" },
      { x: 2037.35, y: 6.42, text: "<b>↑ 37x</b>", color: "#0f766e" },
    ].map((c) => ({
      x: c.x, y: c.y, text: c.text, showarrow: false, xanchor: "left",
      font: { size: 10, color: c.color },
    }));

    const layout = {
      paper_bgcolor: "#ffffff",
      plot_bgcolor: "#ffffff",
      font: { family: SANS, color: "#14202e", size: 11.5 },
      margin: { l: 62, r: 16, t: 18, b: 68 },
      height: 520,
      hovermode: "x unified",
      legend: { orientation: "h", y: -0.12, x: 0, font: { size: 11 } },
      shapes: [
        { type: "line", x0: 2025, x1: 2040, y0: 1.0, y1: 1.0, line: { color: "#d0d0d0", width: 1 } },
        { type: "line", x0: 2025, x1: 2040, y0: eras["2020"], y1: eras["2020"], line: { color: "#dcdcdc", width: 1, dash: "dot" } },
        { type: "line", x0: 2025, x1: 2040, y0: eras["2010"], y1: eras["2010"], line: { color: "#dcdcdc", width: 1, dash: "dot" } },
        { type: "rect", x0: 2025, x1: 2040, y0: 2.9, y1: 4.3, layer: "below", fillcolor: "rgba(156,163,175,0.11)", line: { width: 0 } },
        { type: "line", x0: 2025, x1: 2040, y0: 2.9, y1: 2.9, line: { color: "#d4d4d4", width: 0.9, dash: "dot" } },
        { type: "line", x0: 2025, x1: 2040, y0: 4.3, y1: 4.3, line: { color: "#d4d4d4", width: 0.9, dash: "dot" } },
        { type: "line", x0: 2025, x1: 2040, y0: 2.7, y1: 2.7, line: { color: "#d4d4d4", width: 0.9, dash: "dot" } },
        { type: "line", x0: 2032, x1: 2032, y0: 0, y1: 6.4, line: { color: "#e5e5e5", width: 1, dash: "dot" } },
      ],
      annotations: [
        refNote({ x: 2025.2, y: eras["2020"] - 0.16, text: "US 2020 (0.67x) ⓘ", xanchor: "left", font: { size: 10, color: "#737373" } }, TIPS.us2020),
        refNote({ x: 2025.2, y: eras["2010"] - 0.15, text: "US 2010 (0.28x) ⓘ", xanchor: "left", font: { size: 10, color: "#737373" } }, TIPS.us2010),
        refNote({ x: 2025.2, y: 4.48, text: "US 1860 Civil War (2.9x–4.3x) ⓘ", xanchor: "left", font: { size: 10, color: "#737373" } }, TIPS.us1860),
        refNote({ x: 2025.2, y: 2.52, text: "England 1640 / France 1789 (~2.7x) ⓘ", xanchor: "left", font: { size: 9.5, color: "#737373" } }, TIPS.earlyModern),
        refNote({ x: 2031.2, y: 5.55, text: "<b>Plan D (Race) breaks 2032 ⓘ</b>", xanchor: "right", font: { size: 10, color: "#b45309" } }, TIPS.raceBreak),
        refNote({ x: 2032.15, y: 0.35, text: "2032 permits ⓘ", xanchor: "left", font: { size: 10, color: "#737373" } }, TIPS.permits2032),
        ...sepCapNotes,
      ],
      xaxis: { range: [2024.8, 2040.5], tickvals: [2025, 2028, 2031, 2034, 2037, 2040], showgrid: false },
      yaxis: {
        range: [-0.25, 6.6],
        tickvals: [0, 1, 2, 3, 4, 5, 6],
        ticktext: ["0x", "1x", "2x", "3x", "4x", "5x", "6x"],
        title: "Multiple of 2025 PSI (linear, up = worse)",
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

    const traces = detailTraces(sharedPaths(DATA.campante_chor), "loss_pct", "Educated-pay loss");

    const parity = DATA.benchmarks.us_parity_loss_pct;
    const glut = DATA.benchmarks.us_1970s_glut_loss_pct;
    const layout = {
      paper_bgcolor: "#ffffff",
      plot_bgcolor: "#ffffff",
      font: { family: SANS, color: "#14202e", size: 11.5 },
      margin: { l: 62, r: 16, t: 18, b: 68 },
      height: 520,
      hovermode: "x unified",
      legend: { orientation: "h", y: -0.12, x: 0, font: { size: 11 } },
      shapes: [
        { type: "line", x0: 2025, x1: 2035, y0: glut, y1: glut, line: { color: "#dcdcdc", width: 1, dash: "dot" } },
        { type: "line", x0: 2025, x1: 2035, y0: parity, y1: parity, line: { color: "#dcdcdc", width: 1, dash: "dot" } },
      ],
      annotations: [
        refNote({ x: 2034.9, y: glut + 3.8, text: "1970s US glut (10%) ⓘ", xanchor: "right", font: { size: 10, color: "#737373" } }, TIPS.glut1970s),
        refNote({ x: 2025.1, y: parity + 3.8, text: "Manual pay (45%) ⓘ", xanchor: "left", font: { size: 10, color: "#737373" } }, TIPS.manualPay),
      ],
      xaxis: { range: [2024.8, 2035.3], tickvals: [2025, 2027, 2029, 2031, 2033, 2035], showgrid: false },
      yaxis: { range: [-3, 104], tickvals: [0, 25, 50, 75, 100], ticktext: ["0%", "25%", "50%", "75%", "100%"], title: "Educated wage-advantage loss (%, up = worse)", gridcolor: "#f0f0f0" },
    };

    Plotly.newPlot(el, traces, layout, PLOTLY_CFG);
  }

  // --- 4. Model 3 detail (Rentier State) ---
  function renderRentier() {
    const el = document.getElementById("chart-rentier");
    if (!el || !DATA) return;
    el.innerHTML = "";

    const traces = detailTraces(sharedPaths(DATA.rentier), "nonhuman_pct", "Non-human GDP");

    const refs = [
      { y: 41.8, text: "Australia (42%) ⓘ", dy: -3.4, tip: TIPS.australia },
      { y: 54.2, text: "Norway (54%) ⓘ", dy: 2.2, tip: TIPS.norway },
      { y: 63.2, text: "UAE (63%) ⓘ", dy: 2.2, tip: TIPS.uae },
      { y: 72.5, text: "Qatar (73%) ⓘ", dy: 2.2, tip: TIPS.qatar },
      { y: 90.3, text: "Venezuela (90%) ⓘ", dy: 2.2, tip: TIPS.venezuela },
    ];
    const shapes = refs.map((r) => ({ type: "line", x0: 2025, x1: 2040, y0: r.y, y1: r.y, line: { color: "#dcdcdc", width: 1, dash: "dot" } }));
    shapes.push({ type: "line", x0: 2032, x1: 2032, y0: 36, y1: 100, line: { color: "#e5e5e5", width: 1, dash: "dot" } });

    const annotations = refs.map((r) => refNote({ x: 2025.2, y: r.y + r.dy, text: r.text, xanchor: "left", font: { size: 10, color: "#737373" } }, r.tip));
    annotations.push(refNote({ x: 2032.2, y: 37.5, text: "2032: 80% AI permits ⓘ", xanchor: "left", font: { size: 10, color: "#737373" } }, TIPS.permits2032));

    const layout = {
      paper_bgcolor: "#ffffff",
      plot_bgcolor: "#ffffff",
      font: { family: SANS, color: "#14202e", size: 11.5 },
      margin: { l: 62, r: 16, t: 18, b: 68 },
      height: 520,
      hovermode: "x unified",
      legend: { orientation: "h", y: -0.12, x: 0, font: { size: 11 } },
      shapes,
      annotations,
      xaxis: { range: [2024.8, 2040.5], tickvals: [2025, 2028, 2031, 2034, 2037, 2040], showgrid: false },
      yaxis: { range: [35, 104], tickvals: [40, 60, 80, 100], ticktext: ["40%", "60%", "80%", "100%"], title: "Non-human GDP share (%, up = worse)", gridcolor: "#f0f0f0" },
    };

    Plotly.newPlot(el, traces, layout, PLOTLY_CFG);
  }

  // --- 4b. Model 3 detail (Selectorate 3-panel 2025-2040 stacked-area timeline) ---
  function renderStateDep() {
    const el = document.getElementById("chart-statedep");
    if (!el || !DATA || !DATA.gdp_timeline) return;
    el.innerHTML = "";

    const panels = DATA.gdp_timeline;
    const buckets = [
      { key: "wages", name: "Earned human wages", color: "#1e293b" },
      { key: "handouts", name: "State / aid handouts", color: "#b8654b" },
      { key: "private", name: "Private AI & capital rents", color: "#64748b" },
    ];
    const domains = [
      [0.0, 0.295],
      [0.352, 0.648],
      [0.705, 1.0],
    ];

    const traces = [];
    panels.forEach((p, idx) => {
      const xa = idx === 0 ? "x" : `x${idx + 1}`;
      const ya = idx === 0 ? "y" : `y${idx + 1}`;
      const alpha = isFocused(p.id) ? 0.95 : 0.22;
      buckets.forEach((b) => {
        traces.push({
          type: "scatter",
          mode: "none",
          stackgroup: `g${idx}`,
          xaxis: xa,
          yaxis: ya,
          name: b.name,
          legendgroup: b.key,
          showlegend: idx === 0,
          x: p.years,
          y: p[b.key],
          fillcolor: hexToRgba(b.color, alpha),
          hovertemplate: `<b>${p.title}</b> (%{x})<br>${b.name}: <b>%{y:.1f}%</b><extra></extra>`,
        });
      });
    });

    const annotations = [
      { xref: "x domain", yref: "paper", x: 0, y: 1.09, text: `<b>${panels[0].title}</b>`, showarrow: false, xanchor: "left", font: { size: 11.5 } },
      { xref: "x2 domain", yref: "paper", x: 0, y: 1.09, text: `<b>${panels[1].title}</b>`, showarrow: false, xanchor: "left", font: { size: 11.5 } },
      { xref: "x3 domain", yref: "paper", x: 0, y: 1.09, text: `<b>${panels[2].title}</b>`, showarrow: false, xanchor: "left", font: { size: 11.5 } },
      { xref: "x", yref: "y", x: 2028.8, y: 24, text: "<b>Earned wages<br>54% → 5%</b>", showarrow: false, font: { size: 9.4, color: "#ffffff" } },
      { xref: "x", yref: "y", x: 2028.8, y: 77, text: "<b>Private AI & capital<br>46% → 53%</b>", showarrow: false, font: { size: 9.2, color: "#ffffff" } },
      { xref: "x", yref: "y", x: 2035.8, y: 52, text: "<b>State handouts<br>90% (2036) → 42%</b>", showarrow: false, font: { size: 9.2, color: "#ffffff" } },
      { xref: "x2", yref: "y2", x: 2028.8, y: 26, text: "<b>Earned wages<br>60% → 3%</b>", showarrow: false, font: { size: 9.4, color: "#ffffff" } },
      { xref: "x2", yref: "y2", x: 2035.4, y: 68, text: "<b>Private AI & capital<br>40% → 79%</b>", showarrow: false, font: { size: 9.4, color: "#ffffff" } },
      { xref: "x2", yref: "y2", x: 2037.6, y: 13, text: "<b>Aid 18%</b>", showarrow: false, font: { size: 9.0, color: "#ffffff" } },
      { xref: "x3", yref: "y3", x: 2028.3, y: 24, text: "<b>Wages<br>54% → 0%</b>", showarrow: false, font: { size: 9.0, color: "#ffffff" } },
      { xref: "x3", yref: "y3", x: 2028.3, y: 77, text: "<b>Private AI<br>46% → 100%</b>", showarrow: false, font: { size: 9.0, color: "#ffffff" } },
      { xref: "x3", yref: "y3", x: 2032.45, y: 52, xanchor: "left", text: "Model ends 2032<br>(0% wages,<br>100% private AI)", showarrow: false, font: { size: 9.2, color: "#555555" } },
    ];

    const layout = {
      paper_bgcolor: "#ffffff",
      plot_bgcolor: "#ffffff",
      font: { family: SANS, color: "#14202e", size: 11 },
      margin: { l: 48, r: 12, t: 38, b: 36 },
      height: 350,
      hovermode: "closest",
      showlegend: false,
      shapes: [
        { type: "line", xref: "x3", yref: "y3", x0: 2032, x1: 2032, y0: 0, y1: 100, line: { color: "#737373", width: 1.4, dash: "dot" } },
      ],
      annotations,
      xaxis: { domain: domains[0], range: [2025, 2040], tickvals: [2025, 2030, 2035, 2040], showgrid: false },
      yaxis: { range: [0, 100], tickvals: [0, 25, 50, 75, 100], ticktext: ["0%", "25%", "50%", "75%", "100%"], showgrid: false },
      xaxis2: { domain: domains[1], range: [2025, 2040], tickvals: [2025, 2030, 2035, 2040], showgrid: false },
      yaxis2: { anchor: "x2", range: [0, 100], showticklabels: false, showgrid: false },
      xaxis3: { domain: domains[2], range: [2025, 2040], tickvals: [2025, 2030, 2035, 2040], showgrid: false },
      yaxis3: { anchor: "x3", range: [0, 100], showticklabels: false, showgrid: false },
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
      '<span class="scenario-bar-label">Filter:</span>' +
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
    renderTurchinSeparated();
    renderCampante();
    renderRentier();
    renderStateDep();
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

"""Generate four standalone, matching Tufte figures (all UP / RIGHT = WORSE, identical 2025-2035 x-axis)
AND export docs/data/chart_data.json for the interactive Quarto/Plotly GitHub Pages site.

Figure 1 (docs/figures/model_agreement.png):
  Meta-uncertainty across all three models (3 aligned columns x 6 scenarios, RIGHT = WORSE),
  anchored by real historical US eras and verified ILOSTAT country benchmarks.

Figure 2 (docs/figures/psi_instability.png):
  Model 1: Turchin PSI instability (UP = worse, multiple of 2025, anchored to 2000/2010/2020 US eras).

Figure 3 (docs/figures/cognitive_premium.png):
  Model 2: Campante & Chor educated wage-premium loss (UP = worse, % drop from 2025 wc/wp).

Figure 4 (docs/figures/citizen_leverage.png):
  Model 3: Rentier-state non-human share of GDP (UP = worse, anchored to Australia, Norway, UAE, Qatar, Venezuela).
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from ai_2040_turchin.scenarios import (
    ILO_NONHUMAN_GDP_BENCHMARKS,
    build_scenarios,
    evaluate_all,
    evaluate_structural_sensitivities,
)
from ai_2040_turchin.turchin import load_turchin_historical

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RAW_XLSX = ROOT / "data" / "raw" / "turchin2020" / "PSImodel2020.xlsx"
DEFAULT_INTERIM_ECON = ROOT / "data" / "interim" / "econ_explorer_outputs.json"
DEFAULT_ECON_CSV = ROOT / "data" / "processed" / "econ_explorer_series.csv"
DEFAULT_FIG_DIR = ROOT / "docs" / "figures"
DEFAULT_THUMB_DIR = ROOT / "outputs"
DEFAULT_CHART_JSON = ROOT / "docs" / "data" / "chart_data.json"

# Shared colourblind-safe palette consistent across all static PNGs and interactive Plotly charts
C_NORF = "#b91c1c"   # crimson: US without dividend
C_ROW = "#7c3aed"    # purple: Service-heavy non-hub countries (foreign aid only)
C_RACE = "#d97706"   # amber: US Race / Default World
C_AUS = "#0f766e"    # teal: Resource exporter (e.g., Australia, illustrative)
C_PLANA = "#1d4ed8"  # blue: US Plan A + Dividend
C_GREY = "#737373"   # grey: No-AI trend / Plan S pause


def load_hum_share(path: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    raw = defaultdict(lambda: ([], []))
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            yr = int(r["year"])
            if 2025 <= yr <= 2035:
                raw[r["series"]][0].append(yr)
                raw[r["series"]][1].append(float(r["human_share"]) * 100.0)
    return {k: (np.array(v[0]), np.array(v[1])) for k, v in raw.items()}


def assert_no_clip(fig: plt.Figure) -> None:
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    fig_bbox = fig.bbox
    for text in fig.findobj(matplotlib.text.Text):
        if not text.get_visible() or not text.get_text().strip():
            continue
        bb = text.get_window_extent(renderer=renderer)
        if bb.x0 < fig_bbox.x0 - 2 or bb.x1 > fig_bbox.x1 + 2 or bb.y0 < fig_bbox.y0 - 2 or bb.y1 > fig_bbox.y1 + 2:
            raise RuntimeError(f"Clipped text detected: {text.get_text()!r} bbox={bb} fig={fig_bbox}")


def _full_range_ratio(
    runs_exact: dict,
    sens: dict,
    key: str,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return (years, central_x2025, min_x2025, max_x2025) over 2025..eval_year (excluding domain breaks)."""
    c = runs_exact[key]["central"]
    yrs = c["year"]
    mask = (yrs >= 2025) & (~c["domain_broken"])
    idx_2025 = int(np.where(yrs == 2025)[0][0])
    base_2025 = float(c["psi"][idx_2025])

    candidates = [
        runs_exact[key]["low"]["psi"][mask] / base_2025,
        c["psi"][mask] / base_2025,
        runs_exact[key]["high"]["psi"][mask] / base_2025,
    ]
    for sname in ("const_real_debt", "fixed_2025_fiscal", "worker_wage"):
        sr = sens[key].get(sname)
        if sr is not None:
            candidates.append(sr["psi"][mask] / base_2025)
    stack = np.vstack(candidates)
    return yrs[mask], c["psi"][mask] / base_2025, stack.min(axis=0), stack.max(axis=0)


def _cog_loss_series(econ: dict, key: str, max_yr: int = 2035) -> tuple[np.ndarray, np.ndarray]:
    """Return (years, % drop in cognitive/physical wage ratio from 2025). UP = WORSE."""
    yrs, rats = [], []
    for r in econ[key]["rows"]:
        yr = int(r["year"])
        if 2025 <= yr <= max_yr:
            wc = float(r.get("wc") or 0.0)
            wp = float(r.get("wp") or 1.0)
            yrs.append(yr)
            rats.append(wc / wp)
    rats_arr = np.array(rats)
    loss_pct = (1.0 - rats_arr / rats_arr[0]) * 100.0
    return np.array(yrs), loss_pct


def _save_with_thumb(fig: plt.Figure, out_png: Path, thumb_png: Path) -> None:
    assert_no_clip(fig)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=200)
    plt.close(fig)

    thumb_png.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(out_png)
    im.thumbnail((480, 480))
    im.save(thumb_png)
    full_sz = Image.open(out_png).size
    print(f"Wrote {out_png} ({full_sz[0]}x{full_sz[1]} px) and {thumb_png}")


def make_instability_figure(
    runs_exact: dict,
    sens: dict,
    us_era_x: dict[int, float],
    out_png: Path,
    thumb_png: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(10.4, 5.8), dpi=200)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color="#f0f0f0", linewidth=0.7, zorder=0)

    # Historical US era benchmarks from PSI2020.R (makes log scale immediately meaningful)
    ax.axhline(1.0, color="#cccccc", linestyle="-", linewidth=0.9, zorder=1)
    for yr_h, lbl, va, dy in [
        (2020, f"US 2020 turmoil ({us_era_x[2020]:.2f}x; 31x above 1980)", "top", 0.90),
        (2010, f"US 2010 Occupy / Tea Party ({us_era_x[2010]:.2f}x)", "top", 0.88),
        (2000, f"US 2000 ({us_era_x[2000]:.2f}x; calm 1980 = 0.02x)", "top", 0.86),
    ]:
        ax.axhline(us_era_x[yr_h], color="#d8d8d8", linestyle=":", linewidth=1.0, zorder=1)
        ax.text(2025.15, us_era_x[yr_h] * dy, lbl, color="#666666", fontsize=8.4, va=va)

    ax.plot([2032, 2032], [0.05, 30], color="#e5e5e5", linestyle=":", linewidth=1.1, zorder=1)
    ax.text(2032.15, 29.0, "2032: AI permits start\n(Race breaks model)", color="#777777", fontsize=8.5, va="top", ha="left")

    # 1. Grey control: No-AI fitted trend / Plan S pause
    y_b, c_b, _, _ = _full_range_ratio(runs_exact, sens, "baseline_no_ai")
    ax.plot(y_b, c_b, color=C_GREY, lw=1.8, ls="--", zorder=3)
    ax.scatter([y_b[-1]], [c_b[-1]], color=C_GREY, s=22, zorder=4)
    ax.text(2035.35, c_b[-1] * 1.07, f"No-AI trend / Plan S pause ({c_b[-1]:.1f}x)", color="#555555", fontsize=9.6, va="center")

    # 2. Resource exporter (e.g., Australia, illustrative split)
    y_au, c_au, lo_au, hi_au = _full_range_ratio(runs_exact, sens, "plan_a_resource_exporter")
    ax.fill_between(y_au, lo_au, hi_au, color=C_AUS, alpha=0.10, lw=0, zorder=2)
    ax.plot(y_au, c_au, color=C_AUS, lw=2.2, ls=(0, (6, 2.5)), zorder=4)
    ax.scatter([y_au[-1]], [c_au[-1]], color=C_AUS, s=26, zorder=5)
    ax.text(
        2035.35,
        c_au[-1] * 0.72,
        f"Resource exporter, e.g. Australia ({c_au[-1]:.1f}x)\nillustrative mining/energy buffer ({lo_au[-1]:.1f}x–{hi_au[-1]:.1f}x)",
        color="#0f766e",
        fontsize=9.4,
        fontweight="bold",
        va="center",
    )

    # 3. US without dividend
    y_nr, c_nr, lo_nr, hi_nr = _full_range_ratio(runs_exact, sens, "plan_a_us_no_reform")
    ax.fill_between(y_nr, lo_nr, hi_nr, color=C_NORF, alpha=0.11, lw=0, zorder=2)
    ax.plot(y_nr, c_nr, color=C_NORF, lw=2.5, zorder=5)
    ax.scatter([y_nr[-1]], [c_nr[-1]], color=C_NORF, s=28, zorder=6)
    ax.text(
        2035.35,
        c_nr[-1],
        f"US without dividend ({c_nr[-1]:.0f}x)\nrange {lo_nr[-1]:.1f}x–{hi_nr[-1]:.0f}x across debt guesses",
        color="#991b1b",
        fontsize=9.8,
        fontweight="bold",
        va="center",
    )

    # 4. Non-hub countries (service-heavy, foreign aid only)
    y_rw, c_rw, lo_rw, hi_rw = _full_range_ratio(runs_exact, sens, "plan_a_row_aid_only")
    ax.fill_between(y_rw, lo_rw, hi_rw, color=C_ROW, alpha=0.14, lw=0, zorder=3)
    ax.plot(y_rw, c_rw, color=C_ROW, lw=2.6, zorder=5)
    ax.scatter([y_rw[-1]], [c_rw[-1]], color=C_ROW, s=28, zorder=6)
    ax.text(
        2035.35,
        c_rw[-1] * 1.12,
        f"Service-heavy non-hubs ({c_rw[-1]:.1f}x)\nforeign aid only (range {lo_rw[-1]:.1f}x–{hi_rw[-1]:.1f}x)",
        color="#5b21b6",
        fontsize=9.8,
        fontweight="bold",
        va="center",
    )

    # 5. US Race / Default World
    y_d, c_d, lo_d, hi_d = _full_range_ratio(runs_exact, sens, "plan_d_race_us")
    ax.fill_between(y_d, lo_d, hi_d, color=C_RACE, alpha=0.15, lw=0, zorder=3)
    ax.plot(y_d, c_d, color=C_RACE, lw=2.5, zorder=5)
    ax.scatter([y_d[-1]], [c_d[-1]], facecolor="#ffffff", edgecolor=C_RACE, s=50, lw=2.1, zorder=6)
    ax.annotate(
        f"US Race / Default World\n({c_d[-1]:.1f}x in 2031; breaks in 2032)",
        xy=(y_d[-1] - 0.1, c_d[-1] * 1.06),
        xytext=(2029.0, 14.5),
        color="#b45309",
        fontsize=9.6,
        fontweight="bold",
        ha="center",
        va="center",
        arrowprops={"arrowstyle": "->", "color": C_RACE, "lw": 1.4, "connectionstyle": "arc3,rad=-0.12"},
    )

    # 6. US Plan A + Citizen's Dividend
    y_pa, c_pa, lo_pa, hi_pa = _full_range_ratio(runs_exact, sens, "plan_a_us_total")
    ax.fill_between(y_pa, lo_pa, hi_pa, color=C_PLANA, alpha=0.16, lw=0, zorder=3)
    ax.plot(y_pa, c_pa, color=C_PLANA, lw=2.7, zorder=5)
    ax.scatter([y_pa[-1]], [c_pa[-1]], color=C_PLANA, s=28, zorder=6)
    ax.text(
        2035.35,
        c_pa[-1] * 1.02,
        f"US Plan A + Dividend ({c_pa[-1]:.2f}x)\nrange {lo_pa[-1]:.2f}x–{hi_pa[-1]:.1f}x (needs debt drop)",
        color="#1e3a8a",
        fontsize=9.8,
        fontweight="bold",
        va="center",
    )

    ax.set_yscale("log")
    ax.set_xlim(2024.7, 2042.8)
    ax.set_ylim(0.035, 42.0)
    ax.set_xticks([2025, 2027, 2029, 2031, 2033, 2035])
    ax.set_yticks([0.1, 0.5, 1, 5, 20])
    ax.set_yticklabels(["0.1x", "0.5x", "1x", "5x", "20x"])
    ax.minorticks_off()
    ax.spines["left"].set_bounds(0.05, 30)
    ax.spines["bottom"].set_bounds(2025, 2035)

    ax.set_ylabel("Unrest pressure (multiple of 2025, log; up = worse)", fontsize=10.3, color="#222222", labelpad=8)
    ax.set_xlabel("Year", fontsize=10.4, color="#222222", labelpad=6, x=(2030 - 2024.7) / (2042.8 - 2024.7))

    fig.suptitle(
        "Model 1 (Turchin): Unrest climbs in service non-hubs; resource booms cushion debt",
        x=0.085,
        y=0.955,
        ha="left",
        fontsize=12.1,
        fontweight="bold",
        color="#111111",
    )
    ax.set_title(
        "Up = higher unrest pressure vs 2025; dotted lines mark past US turmoil eras (PSI2020.R)",
        loc="left",
        fontsize=9.4,
        color="#555555",
        pad=10,
    )

    fig.subplots_adjust(left=0.085, right=0.985, top=0.84, bottom=0.12)
    _save_with_thumb(fig, out_png, thumb_png)


def make_cognitive_premium_figure(
    interim_econ: Path,
    out_png: Path,
    thumb_png: Path,
) -> None:
    """Plot educated wage-premium LOSS (% drop from 2025 wc/wp). UP = WORSE."""
    econ = json.loads(interim_econ.read_text(encoding="utf-8"))

    fig, ax = plt.subplots(figsize=(10.4, 5.8), dpi=200)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color="#f0f0f0", linewidth=0.7, zorder=0)

    # US parity breaking point: 1 - (1.0 / 1.807) = 44.7% loss => educated pay falls below manual pay
    us_parity_loss = (1.0 - 1.0 / (120.9 / 66.9)) * 100.0
    ax.plot([2025, 2035], [us_parity_loss, us_parity_loss], color="#c8c8c8", linestyle=":", linewidth=1.1, zorder=1)
    ax.text(
        2025.15,
        us_parity_loss + 2.0,
        "US breaking point (45%):\neducated pay < manual pay",
        color="#666666",
        fontsize=8.8,
        va="bottom",
    )

    # 1. US Plan S 2029 pause
    yrs_s = np.arange(2025, 2036)
    loss_s = np.interp(yrs_s, [2025, 2029, 2035], [0.0, 22.5, 22.5])
    ax.plot(yrs_s, loss_s, color=C_GREY, lw=1.9, ls="--", zorder=3)
    ax.scatter([2035], [loss_s[-1]], color=C_GREY, s=22, zorder=4)
    ax.text(
        2035.35,
        loss_s[-1],
        "US Plan S 2029 pause (~22% loss)\neducated wage premium survives",
        color="#555555",
        fontsize=9.7,
        va="center",
    )

    # 2. US Plan A (wider trunk underneath so shared 2025-2029 path with Race stays visible)
    yr_pa, loss_pa = _cog_loss_series(econ, "plan_a_us", 2035)
    ax.plot(yr_pa, loss_pa, color=C_PLANA, lw=3.6, zorder=4)
    ax.scatter([2035], [loss_pa[-1]], color=C_PLANA, s=30, zorder=6)
    ax.scatter([2032], [loss_pa[yr_pa == 2032][0]], color=C_PLANA, s=22, zorder=6)
    ax.text(
        2035.35,
        loss_pa[-1] + 2.0,
        f"US Plan A ({loss_pa[-1]:.0f}% loss; 61% in 2032)\neducated pay falls below manual pay",
        color="#1e3a8a",
        fontsize=9.8,
        fontweight="bold",
        va="center",
    )

    # 3. Rest of World Plan A (applies to both service non-hubs and urban white-collar workers in resource exporters)
    yr_rw, loss_rw = _cog_loss_series(econ, "plan_a_row", 2035)
    ax.plot(yr_rw, np.maximum(0.0, loss_rw), color=C_ROW, lw=2.6, zorder=5)
    ax.scatter([2035], [loss_rw[-1]], color=C_ROW, s=28, zorder=6)
    ax.text(
        2035.35,
        loss_rw[-1] - 2.0,
        f"Non-US / RoW Plan A ({loss_rw[-1]:.0f}% loss)\nincludes urban white-collar workers\nin resource exporters like Australia",
        color="#5b21b6",
        fontsize=9.6,
        fontweight="bold",
        va="center",
    )

    # 4. US Race / Default World
    yr_d, loss_d = _cog_loss_series(econ, "default_world_us", 2031)
    ax.plot(yr_d, loss_d, color=C_RACE, lw=1.9, zorder=6)
    ax.scatter([2031], [loss_d[-1]], facecolor="#ffffff", edgecolor=C_RACE, s=50, lw=2.1, zorder=7)
    ax.annotate(
        f"US Race / Default World\n({loss_d[-1]:.0f}% loss in 2031;\nseries ends as all wages collapse)",
        xy=(2030.86, loss_d[-1] - 1.2),
        xytext=(2027.7, 79.0),
        color="#b45309",
        fontsize=9.5,
        fontweight="bold",
        ha="center",
        va="center",
        arrowprops={"arrowstyle": "->", "color": C_RACE, "lw": 1.4, "connectionstyle": "arc3,rad=-0.16"},
    )

    ax.set_xlim(2024.7, 2042.8)
    ax.set_ylim(-4, 105)
    ax.set_xticks([2025, 2027, 2029, 2031, 2033, 2035])
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.spines["left"].set_bounds(0, 100)
    ax.spines["bottom"].set_bounds(2025, 2035)

    ax.set_ylabel("Loss of educated wage advantage (%; up = worse)", fontsize=10.3, color="#222222", labelpad=8)
    ax.set_xlabel("Year", fontsize=10.4, color="#222222", labelpad=6, x=(2030 - 2024.7) / (2042.8 - 2024.7))

    fig.suptitle(
        "Model 2 (Campante & Chor): Educated wage advantage collapses with no debt guesses",
        x=0.085,
        y=0.955,
        ha="left",
        fontsize=12.1,
        fontweight="bold",
        color="#111111",
    )
    ax.set_title(
        "Up = bigger % drop in cognitive-to-physical wage ratio from 2025 (AI 2040)",
        loc="left",
        fontsize=9.4,
        color="#555555",
        pad=10,
    )

    fig.subplots_adjust(left=0.085, right=0.985, top=0.84, bottom=0.12)
    _save_with_thumb(fig, out_png, thumb_png)


def make_leverage_figure(
    hum: dict[str, tuple[np.ndarray, np.ndarray]],
    out_png: Path,
    thumb_png: Path,
) -> None:
    """Plot NON-HUMAN share of GDP (100% - human earned wage share), anchored to ILOSTAT countries."""
    fig, ax = plt.subplots(figsize=(10.4, 5.8), dpi=200)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color="#f0f0f0", linewidth=0.7, zorder=0)

    # Verified ILOSTAT SDG 10.4.1 country benchmarks (100% - labor share of GDP)
    country_lines = [
        (41.8, "Australia today (42% — taxpayer democracy)", 2025.15, "top", -3.0),
        (54.2, "Norway today (54% — oil + broad taxes)", 2025.15, "bottom", 0.7),
        (63.2, "UAE today (63% — Gulf rentier)", 2025.15, "bottom", 0.7),
        (72.5, "Qatar today (73% — extreme rentier)", 2025.15, "bottom", 0.7),
        (90.3, "Venezuela today (90% — petrostate)", 2025.15, "bottom", 0.7),
    ]
    for pct, lbl, x_txt, va, dy in country_lines:
        ax.plot([2025, 2035], [pct, pct], color="#d8d8d8", linestyle=":", linewidth=1.0, zorder=1)
        ax.text(x_txt, pct + dy, lbl, color="#666666", fontsize=8.3, va=va, ha="left")

    # 2032 vertical breaking point in Plan A: US federal revenue crosses 80% AI permits (~100% by 2034)
    ax.plot([2032, 2032], [35, 100], color="#e5e5e5", linestyle=":", linewidth=1.1, zorder=1)
    ax.text(
        2032.15,
        36.0,
        "2032 (Plan A): US federal tax\nbase shifts to 80% AI permits\n(~100% by 2034)",
        color="#666666",
        fontsize=8.3,
        va="bottom",
        ha="left",
    )

    # 1. US Plan S 2029 pause
    yrs_s = np.arange(2025, 2036)
    nonhum_s = 100.0 - np.interp(yrs_s, [2025, 2029, 2035], [54.4, 51.2, 45.5])
    ax.plot(yrs_s, nonhum_s, color=C_GREY, lw=1.9, ls="--", zorder=3)
    ax.scatter([2035], [nonhum_s[-1]], color=C_GREY, s=22, zorder=4)
    ax.text(
        2035.35,
        nonhum_s[-1],
        f"US Plan S pause ({nonhum_s[-1]:.0f}%)\nstays near Norway; broad tax base",
        color="#555555",
        fontsize=9.6,
        va="center",
    )

    # 2. Non-hub & Resource-exporter countries (both cross Qatar as AI + resource rents dominate)
    yr_hrw, val_hrw = hum["plan_a_row"]
    nonhum_rw = 100.0 - val_hrw
    ax.plot(yr_hrw, nonhum_rw, color=C_ROW, lw=2.6, zorder=5)
    ax.scatter([yr_hrw[-1]], [nonhum_rw[-1]], color=C_ROW, s=28, zorder=6)
    ax.text(
        2035.35,
        nonhum_rw[-1],
        f"Non-US / Resource exporters ({nonhum_rw[-1]:.0f}%)\ncrosses UAE and Qatar by 2035",
        color="#5b21b6",
        fontsize=9.7,
        fontweight="bold",
        va="center",
    )

    # 3. US Plan A (wider trunk underneath so shared 2025-2029 path with Race stays visible)
    yr_hus, val_hus = hum["plan_a_us"]
    nonhum_us = 100.0 - val_hus
    ax.plot(yr_hus, nonhum_us, color=C_PLANA, lw=3.6, zorder=4)
    ax.scatter([yr_hus[-1]], [nonhum_us[-1]], color=C_PLANA, s=30, zorder=6)
    ax.text(
        2035.35,
        nonhum_us[-1] - 0.5,
        f"US Plan A ({nonhum_us[-1]:.1f}% non-human)\npast Qatar & Venezuela (even w/ dividend)",
        color="#1e3a8a",
        fontsize=9.7,
        fontweight="bold",
        va="center",
    )

    # 4. US Race / Default World
    yr_hd, val_hd = hum["default_world_us"]
    m_d = yr_hd <= 2032
    nonhum_d = 100.0 - val_hd[m_d]
    ax.plot(yr_hd[m_d], nonhum_d, color=C_RACE, lw=1.9, zorder=6)
    ax.scatter([2032], [nonhum_d[-1]], facecolor="#ffffff", edgecolor=C_RACE, s=50, lw=2.1, zorder=7)
    ax.annotate(
        "US Race / Default World\n(99.99% in 2032; series ends)",
        xy=(2031.85, 98.8),
        xytext=(2028.4, 83.0),
        color="#b45309",
        fontsize=9.5,
        fontweight="bold",
        ha="center",
        va="center",
        arrowprops={"arrowstyle": "->", "color": C_RACE, "lw": 1.4, "connectionstyle": "arc3,rad=-0.14"},
    )

    ax.set_xlim(2024.7, 2042.8)
    ax.set_ylim(34, 105)
    ax.set_xticks([2025, 2027, 2029, 2031, 2033, 2035])
    ax.set_yticks([40, 60, 80, 100])
    ax.set_yticklabels(["40%", "60%", "80%", "100%"])
    ax.spines["left"].set_bounds(40, 100)
    ax.spines["bottom"].set_bounds(2025, 2035)

    ax.set_ylabel("Non-human share of GDP (%; up = less citizen leverage)", fontsize=10.2, color="#222222", labelpad=8)
    ax.set_xlabel("Year", fontsize=10.4, color="#222222", labelpad=6, x=(2030 - 2024.7) / (2042.8 - 2024.7))

    fig.suptitle(
        "Model 3 (Rentier State): AI pushes democracies past Norway and Qatar into rentier territory",
        x=0.085,
        y=0.955,
        ha="left",
        fontsize=11.8,
        fontweight="bold",
        color="#111111",
    )
    ax.set_title(
        "Up = higher non-human share of GDP; dotted benchmarks from ILOSTAT SDG 10.4.1",
        loc="left",
        fontsize=9.4,
        color="#555555",
        pad=10,
    )

    fig.subplots_adjust(left=0.085, right=0.985, top=0.84, bottom=0.12)
    _save_with_thumb(fig, out_png, thumb_png)


def make_model_agreement_figure(
    runs_exact: dict,
    sens: dict,
    interim_econ: Path,
    hum: dict[str, tuple[np.ndarray, np.ndarray]],
    us_era_x: dict[int, float],
    out_png: Path,
    thumb_png: Path,
) -> list[dict]:
    """Three-column aligned comparison showing meta-uncertainty across all three models (RIGHT = WORSE)."""
    econ = json.loads(interim_econ.read_text(encoding="utf-8"))

    def psi_stats(key: str) -> tuple[float, float, float]:
        _, c, lo, hi = _full_range_ratio(runs_exact, sens, key)
        return float(c[-1]), float(lo[-1]), float(hi[-1])

    def peak_cog_loss(key: str, max_yr: int) -> float:
        _, loss = _cog_loss_series(econ, key, max_yr)
        return float(np.max(loss))

    rows = [
        {
            "key": "plan_d_race_us",
            "label": "US Race / Default World\n(2031–32)",
            "color": C_RACE,
            "psi": psi_stats("plan_d_race_us"),
            "cog": peak_cog_loss("default_world_us", 2031),
            "nonhum": 99.99,
            "tag": "All 3 agree",
        },
        {
            "key": "plan_a_us_no_reform",
            "label": "US without dividend\n(2035)",
            "color": C_NORF,
            "psi": psi_stats("plan_a_us_no_reform"),
            "cog": peak_cog_loss("plan_a_us", 2035),
            "nonhum": 100.0 - float(hum["plan_a_us"][1][-1]),
            "tag": "All 3 agree",
        },
        {
            "key": "plan_a_row_aid_only",
            "label": "Service-heavy non-hubs\n(foreign aid only, 2035)",
            "color": C_ROW,
            "psi": psi_stats("plan_a_row_aid_only"),
            "cog": peak_cog_loss("plan_a_row", 2035),
            "nonhum": 100.0 - float(hum["plan_a_row"][1][-1]),
            "tag": "All 3 agree",
        },
        {
            "key": "plan_a_resource_exporter",
            "label": "Resource exporter\n(e.g., Australia, illustrative)",
            "color": C_AUS,
            "psi": psi_stats("plan_a_resource_exporter"),
            "cog": peak_cog_loss("plan_a_row", 2035),
            "nonhum": 100.0 - float(hum["plan_a_row"][1][-1]),
            "tag": "Fiscal cushion only",
        },
        {
            "key": "plan_a_us_total",
            "label": "US Plan A + Dividend\n(2035)",
            "color": C_PLANA,
            "psi": psi_stats("plan_a_us_total"),
            "cog": peak_cog_loss("plan_a_us", 2035),
            "nonhum": 100.0 - float(hum["plan_a_us"][1][-1]),
            "tag": "Models split",
        },
        {
            "key": "baseline_no_ai",
            "label": "No-AI / Plan S pause\n(2035)",
            "color": C_GREY,
            "psi": psi_stats("baseline_no_ai"),
            "cog": 22.5,
            "nonhum": 54.5,
            "tag": "Near Norway",
        },
    ]

    fig, axes = plt.subplots(1, 3, figsize=(12.4, 5.9), dpi=200, sharey=True)
    fig.patch.set_facecolor("#ffffff")
    y_pos = np.arange(len(rows))[::-1]

    for ax in axes:
        ax.set_facecolor("none")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="x", color="#f0f0f0", linewidth=0.7, zorder=0)

    # Column 1: Turchin PSI
    ax0 = axes[0]
    ax0.axvline(us_era_x[2020], color="#d4d4d4", linestyle=":", linewidth=1.0, zorder=1)
    ax0.axvline(1.0, color="#c0c0c0", linestyle="-", linewidth=0.9, zorder=1)
    ax0.text(us_era_x[2020] * 0.85, len(rows) - 0.35, "2020", color="#555555", fontsize=8.1, ha="right", va="bottom")
    ax0.text(1.12, len(rows) - 0.35, "2025", color="#555555", fontsize=8.1, ha="left", va="bottom")
    for yp, r in zip(y_pos, rows):
        c, lo, hi = r["psi"]
        ax0.plot([lo, hi], [yp, yp], color=r["color"], lw=2.4, alpha=0.45, solid_capstyle="butt", zorder=3)
        ax0.plot([lo, lo], [yp - 0.11, yp + 0.11], color=r["color"], lw=1.4, alpha=0.65, zorder=3)
        ax0.plot([hi, hi], [yp - 0.11, yp + 0.11], color=r["color"], lw=1.4, alpha=0.65, zorder=3)
        ax0.scatter([c], [yp], color=r["color"], s=62, zorder=5)
        txt = f"{c:.2f}x" if c < 1 else f"{c:.1f}x" if c < 10 else f"{c:.0f}x"
        ax0.annotate(
            txt,
            xy=(hi, yp),
            xytext=(7, 0),
            textcoords="offset points",
            color=r["color"],
            fontsize=9.0,
            fontweight="bold",
            va="center",
            ha="left",
        )
    ax0.set_xscale("log")
    ax0.set_xlim(0.04, 150)
    ax0.set_ylim(-0.55, len(rows) - 0.05)
    ax0.set_xticks([0.1, 1, 10])
    ax0.set_xticklabels(["0.1x", "1x", "10x"])
    ax0.minorticks_off()
    ax0.spines["bottom"].set_bounds(0.05, 30)
    ax0.set_yticks(y_pos)
    ax0.set_yticklabels([r["label"] for r in rows], fontsize=9.4, color="#222222")
    ax0.set_xlabel("Multiple of 2025 PSI (log; right = worse)", fontsize=9.0, color="#333333", labelpad=8)
    ax0.set_title("1. Turchin unrest\n(bars = debt-guess range)", loc="left", fontsize=10.0, fontweight="bold", color="#111111", pad=8)

    # Column 2: Campante & Chor
    ax1 = axes[1]
    ax1.axvline(44.7, color="#c8c8c8", linestyle=":", linewidth=1.0, zorder=1)
    ax1.text(44.7, len(rows) - 0.35, "US parity", color="#555555", fontsize=8.1, ha="center", va="bottom")
    for yp, r in zip(y_pos, rows):
        v = r["cog"]
        ax1.plot([0, v], [yp, yp], color="#dddddd", lw=1.3, zorder=2)
        ax1.scatter([v], [yp], color=r["color"], s=62, zorder=5)
        ax1.annotate(
            f"{v:.0f}%",
            xy=(v, yp),
            xytext=(7, 0),
            textcoords="offset points",
            color=r["color"],
            fontsize=9.0,
            fontweight="bold",
            va="center",
            ha="left",
        )
    ax1.set_xlim(0, 122)
    ax1.set_xticks([0, 25, 50, 75, 100])
    ax1.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax1.spines["bottom"].set_bounds(0, 100)
    ax1.set_xlabel("Peak loss of educated premium (right = worse)", fontsize=9.0, color="#333333", labelpad=8)
    ax1.set_title("2. Campante & Chor\n(no debt guesses)", loc="left", fontsize=10.0, fontweight="bold", color="#111111", pad=8)

    # Column 3: Rentier-State non-human GDP share anchored to Norway (54%) and Qatar (73%)
    ax2 = axes[2]
    ax2.axvline(54.2, color="#c8c8c8", linestyle=":", linewidth=1.0, zorder=1)
    ax2.axvline(72.5, color="#c8c8c8", linestyle=":", linewidth=1.0, zorder=1)
    ax2.text(54.2, len(rows) - 0.35, "Norway", color="#555555", fontsize=8.0, ha="center", va="bottom")
    ax2.text(72.5, len(rows) - 0.35, "Qatar", color="#555555", fontsize=8.0, ha="center", va="bottom")
    for yp, r in zip(y_pos, rows):
        v = r["nonhum"]
        ax2.plot([40, v], [yp, yp], color="#dddddd", lw=1.3, zorder=2)
        ax2.scatter([v], [yp], color=r["color"], s=62, zorder=5)
        label_v = "100%" if v > 99.5 else f"{v:.0f}%"
        ax2.annotate(
            f"{label_v} ({r['tag']})",
            xy=(v, yp),
            xytext=(7, 0),
            textcoords="offset points",
            color=r["color"],
            fontsize=8.7,
            fontweight="bold",
            va="center",
            ha="left",
        )
    ax2.set_xlim(40, 162)
    ax2.set_xticks([40, 60, 80, 100])
    ax2.set_xticklabels(["40%", "60%", "80%", "100%"])
    ax2.spines["bottom"].set_bounds(40, 100)
    ax2.set_xlabel("Non-human share of GDP (right = worse)", fontsize=9.0, color="#333333", labelpad=8)
    ax2.set_title("3. Rentier state\n(no debt guesses)", loc="left", fontsize=10.0, fontweight="bold", color="#111111", pad=8)

    for ax in axes:
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)

    fig.suptitle(
        "Where the three models agree vs split (Plan A calms streets; resource booms cushion debt only)",
        x=0.035,
        y=0.955,
        ha="left",
        fontsize=12.0,
        fontweight="bold",
        color="#111111",
    )
    fig.text(
        0.035,
        0.898,
        "Right = worse across all three columns; dotted benchmarks anchor 2020 US turmoil, US wage parity, Norway (54%), and Qatar (73%)",
        fontsize=9.3,
        color="#555555",
    )

    fig.subplots_adjust(left=0.20, right=0.985, top=0.77, bottom=0.15, wspace=0.13)

    # Draw continuous figure-level highlight behind the "US Plan A + Dividend" row (index 4)
    fig.canvas.draw()
    y_lo_fig = fig.transFigure.inverted().transform(ax0.transData.transform((1.0, y_pos[4] - 0.43)))[1]
    y_hi_fig = fig.transFigure.inverted().transform(ax0.transData.transform((1.0, y_pos[4] + 0.43)))[1]
    band = matplotlib.patches.Rectangle(
        (0.02, y_lo_fig),
        0.965,
        y_hi_fig - y_lo_fig,
        transform=fig.transFigure,
        facecolor="#eff6ff",
        edgecolor="none",
        zorder=-1,
    )
    fig.patches.append(band)

    _save_with_thumb(fig, out_png, thumb_png)
    return rows


def export_chart_json(
    runs_exact: dict,
    sens: dict,
    interim_econ: Path,
    hum: dict[str, tuple[np.ndarray, np.ndarray]],
    us_era_x: dict[int, float],
    agreement_rows: list[dict],
    out_json: Path,
) -> None:
    """Export single-source-of-truth JSON for interactive Plotly.js charts on GitHub Pages."""
    econ = json.loads(interim_econ.read_text(encoding="utf-8"))

    def pack_psi(key: str, name: str, color: str, dash: str = "solid") -> dict:
        yrs, c, lo, hi = _full_range_ratio(runs_exact, sens, key)
        return {
            "key": key,
            "name": name,
            "color": color,
            "dash": dash,
            "years": [int(y) for y in yrs],
            "central": [round(float(v), 4) for v in c],
            "low": [round(float(v), 4) for v in lo],
            "high": [round(float(v), 4) for v in hi],
        }

    yr_pa, loss_pa = _cog_loss_series(econ, "plan_a_us", 2035)
    yr_rw, loss_rw = _cog_loss_series(econ, "plan_a_row", 2035)
    yr_d, loss_d = _cog_loss_series(econ, "default_world_us", 2031)
    yrs_s = np.arange(2025, 2036)
    loss_s = np.interp(yrs_s, [2025, 2029, 2035], [0.0, 22.5, 22.5])
    nonhum_s = 100.0 - np.interp(yrs_s, [2025, 2029, 2035], [54.4, 51.2, 45.5])

    yr_hus, val_hus = hum["plan_a_us"]
    yr_hrw, val_hrw = hum["plan_a_row"]
    yr_hd, val_hd = hum["default_world_us"]
    m_d = yr_hd <= 2032

    payload = {
        "agreement": [
            {
                "key": r["key"],
                "label": r["label"].replace("\n", " "),
                "color": r["color"],
                "psi_central": round(r["psi"][0], 4),
                "psi_low": round(r["psi"][1], 4),
                "psi_high": round(r["psi"][2], 4),
                "cog_peak_loss": round(r["cog"], 2),
                "nonhuman_gdp_pct": round(r["nonhum"], 2),
                "tag": r["tag"],
            }
            for r in agreement_rows
        ],
        "benchmarks": {
            "us_era_psi_x2025": {str(k): round(v, 4) for k, v in us_era_x.items()},
            "us_parity_loss_pct": round((1.0 - 1.0 / (120.9 / 66.9)) * 100.0, 2),
            "ilo_nonhuman_gdp": list(ILO_NONHUMAN_GDP_BENCHMARKS),
        },
        "turchin": [
            pack_psi("plan_a_us_no_reform", "US without dividend", C_NORF),
            pack_psi("plan_a_row_aid_only", "Service-heavy non-hubs (aid only)", C_ROW),
            pack_psi("plan_d_race_us", "US Race / Default World (ends 2031)", C_RACE),
            pack_psi("baseline_no_ai", "No-AI trend / Plan S pause", C_GREY, "dash"),
            pack_psi("plan_a_resource_exporter", "Resource exporter (e.g. Australia, illustrative)", C_AUS, "dash"),
            pack_psi("plan_a_us_total", "US Plan A + Dividend", C_PLANA),
        ],
        "campante_chor": [
            {
                "name": "US Race / Default World (ends 2031)",
                "color": C_RACE,
                "dash": "solid",
                "years": [int(y) for y in yr_d],
                "loss_pct": [round(float(v), 2) for v in loss_d],
            },
            {
                "name": "Non-US / RoW Plan A (incl. urban Australia)",
                "color": C_ROW,
                "dash": "solid",
                "years": [int(y) for y in yr_rw],
                "loss_pct": [round(float(max(0.0, v)), 2) for v in loss_rw],
            },
            {
                "name": "US Plan A",
                "color": C_PLANA,
                "dash": "solid",
                "years": [int(y) for y in yr_pa],
                "loss_pct": [round(float(v), 2) for v in loss_pa],
            },
            {
                "name": "US Plan S 2029 pause",
                "color": C_GREY,
                "dash": "dash",
                "years": [int(y) for y in yrs_s],
                "loss_pct": [round(float(v), 2) for v in loss_s],
            },
        ],
        "rentier": [
            {
                "name": "US Race / Default World (ends 2032)",
                "color": C_RACE,
                "dash": "solid",
                "years": [int(y) for y in yr_hd[m_d]],
                "nonhuman_pct": [round(float(100.0 - v), 2) for v in val_hd[m_d]],
            },
            {
                "name": "US Plan A (with or without dividend)",
                "color": C_PLANA,
                "dash": "solid",
                "years": [int(y) for y in yr_hus],
                "nonhuman_pct": [round(float(100.0 - v), 2) for v in val_hus],
            },
            {
                "name": "Non-US / Resource exporters (Plan A)",
                "color": C_ROW,
                "dash": "solid",
                "years": [int(y) for y in yr_hrw],
                "nonhuman_pct": [round(float(100.0 - v), 2) for v in val_hrw],
            },
            {
                "name": "US Plan S 2029 pause",
                "color": C_GREY,
                "dash": "dash",
                "years": [int(y) for y in yrs_s],
                "nonhuman_pct": [round(float(v), 2) for v in nonhum_s],
            },
        ],
    }

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_json}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-xlsx", type=Path, default=DEFAULT_RAW_XLSX)
    parser.add_argument("--interim-econ", type=Path, default=DEFAULT_INTERIM_ECON)
    parser.add_argument("--econ-csv", type=Path, default=DEFAULT_ECON_CSV)
    parser.add_argument("--fig-dir", type=Path, default=DEFAULT_FIG_DIR)
    parser.add_argument("--thumb-dir", type=Path, default=DEFAULT_THUMB_DIR)
    parser.add_argument("--chart-json", type=Path, default=DEFAULT_CHART_JSON)
    args = parser.parse_args()

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10.2,
            "axes.edgecolor": "#444444",
            "axes.linewidth": 0.8,
        }
    )

    hist = load_turchin_historical(args.raw_xlsx)
    scenarios = build_scenarios(hist, args.interim_econ)
    runs_exact = evaluate_all(hist, scenarios, elite_mode="exact")
    sens = evaluate_structural_sensitivities(hist, scenarios)
    hum = load_hum_share(args.econ_csv)

    us_2025_psi = float(
        runs_exact["baseline_no_ai"]["central"]["psi"][
            runs_exact["baseline_no_ai"]["central"]["year"] == 2025
        ][0]
    )
    us_era_x: dict[int, float] = {}
    for yr_h in (1980, 2000, 2010, 2020):
        idx = int(np.where(hist["year"] == yr_h)[0][0])
        us_era_x[yr_h] = float(hist["psi"][idx]) / us_2025_psi

    agreement_rows = make_model_agreement_figure(
        runs_exact,
        sens,
        args.interim_econ,
        hum,
        us_era_x,
        args.fig_dir / "model_agreement.png",
        args.thumb_dir / "model_agreement.thumb.png",
    )
    make_instability_figure(
        runs_exact,
        sens,
        us_era_x,
        args.fig_dir / "psi_instability.png",
        args.thumb_dir / "psi_instability.thumb.png",
    )
    make_cognitive_premium_figure(
        args.interim_econ,
        args.fig_dir / "cognitive_premium.png",
        args.thumb_dir / "cognitive_premium.thumb.png",
    )
    make_leverage_figure(
        hum,
        args.fig_dir / "citizen_leverage.png",
        args.thumb_dir / "citizen_leverage.thumb.png",
    )
    export_chart_json(
        runs_exact,
        sens,
        args.interim_econ,
        hum,
        us_era_x,
        agreement_rows,
        args.chart_json,
    )


if __name__ == "__main__":
    main()

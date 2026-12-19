"""Generate four Tufte-minimal, visually uniform figures (all 2025-2035, all UP = WORSE)
and export docs/data/chart_data.json for the interactive Quarto/Plotly GitHub Pages site.

All four figures share one color palette, one scenario vocabulary, and concrete historical
or real-country reference landmarks on every y-axis:
  - docs/figures/model_agreement.png  : 3-panel small-multiple overview across all 3 models
  - docs/figures/psi_instability.png  : Model 1 (Turchin PSI, anchored to US 2000/2010/2020)
  - docs/figures/cognitive_premium.png: Model 2 (Campante & Chor, anchored to 1970s glut & US parity)
  - docs/figures/citizen_leverage.png : Model 3 (Rentier State, anchored to Australia..Venezuela ILOSTAT)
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

# Shared colourblind-safe palette (identical across all 4 static PNGs and interactive HTML)
C_NORF = "#b91c1c"   # crimson : US no dividend
C_ROW = "#7c3aed"    # purple  : Non-US (services)
C_RACE = "#d97706"   # amber   : US Race
C_AUS = "#0f766e"    # teal    : Non-US (resources)
C_PLANA = "#1d4ed8"  # blue    : US Plan A
C_GREY = "#737373"   # grey    : Plan S pause

# Verified historical reference on Model 2:
# Katz & Murphy (1992, QJE 107(1): 35-78) / Goldin & Katz: US college wage premium fell
# 10.4 log points (~9.9% ratio drop) from 1971 to 1979 during the 1970s graduate glut.
US_1970S_GLUT_LOSS_PCT = 10.0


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
    """Return (years, central_x2025, min_x2025, max_x2025) over 2025..eval_year."""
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
    loss_pct = np.maximum(0.0, (1.0 - rats_arr / rats_arr[0]) * 100.0)
    return np.array(yrs), loss_pct


def _timing_range(values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Shift adoption by ±1 year within each path, retaining the observed starting point."""
    delayed = np.r_[values[0], values[:-1]]
    earlier = np.r_[values[0], values[2:], values[-1]]
    paths = np.stack([delayed, values, earlier])
    return paths.min(axis=0), paths.max(axis=0)


def _timing_bands(ax: plt.Axes, paths: list[tuple]) -> None:
    for years, values, color in paths:
        ax.fill_between(years, *_timing_range(values), color=color, alpha=0.065, lw=0, zorder=2)
    ax.text(0, -0.18, "Shading: adoption one year earlier or later, within the years shown.",
            transform=ax.transAxes, fontsize=8.8, color="#555555")


def _overview_limits(today: float, top: float) -> tuple[float, float]:
    # Place the US 2025 reference one sixth of the way up every linear axis.
    return today - (top - today) / 5, top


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


def _style_axis(ax: plt.Axes) -> None:
    ax.set_facecolor("#ffffff")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color="#f0f0f0", linewidth=0.7, zorder=0)


def make_small_multiples_figure(
    runs_exact: dict,
    sens: dict,
    econ: dict,
    hum: dict[str, tuple[np.ndarray, np.ndarray]],
    us_era_x: dict[int, float],
    us_parity_loss: float,
    out_png: Path,
    thumb_png: Path,
) -> None:
    """Tufte 2-panel small-multiple hero: identical 2025-2035 x-axes, UP = WORSE, matching colors."""
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 5.2), dpi=200)
    fig.patch.set_facecolor("#ffffff")

    yrs_s = np.arange(2025, 2036)
    nonhum_s = 100.0 - np.interp(yrs_s, [2025, 2029, 2035], [54.4, 51.2, 45.5])

    # Panel 1: Turchin PSI (LINEAR 0x-6.5x matching Panel 2; US no dividend climbs off-top to 21x)
    ax0 = axes[0]
    _style_axis(ax0)
    ax0.text(2034.85, 0.94, "US 2025", color="#555555", fontsize=8.2, va="top", ha="right")
    ax0.axhline(us_era_x[2020], color="#dcdcdc", ls=":", lw=0.9, zorder=1)
    ax0.text(2025.15, us_era_x[2020] - 0.14, "US 2020", color="#737373", fontsize=8.2, va="top")
    ax0.axhline(2.9, color="#dcdcdc", ls=":", lw=0.9, zorder=1)
    ax0.text(2025.15, 2.9 + 0.12, "US 1860 (~3x, rescaled)", color="#737373", fontsize=8.0, va="bottom")

    for key, col, lw, ls in [
        ("plan_s_shutdown_us", C_GREY, 1.7, "--"),
        ("plan_a_resource_exporter", C_AUS, 2.2, (0, (3.5, 1.8))),
        ("plan_a_us_no_reform", C_NORF, 2.4, "-"),
        ("plan_a_row_aid_only", C_ROW, 2.4, "-"),
        ("plan_d_race_us", C_RACE, 2.2, "-"),
        ("plan_a_us_total", C_PLANA, 2.7, "-"),
    ]:
        yr, c, _, _ = _full_range_ratio(runs_exact, sens, key)
        ax0.plot(yr, c, color=col, lw=lw, ls=ls, zorder=4)
        if key == "plan_d_race_us":
            ax0.scatter([yr[-1]], [c[-1]], facecolor="#ffffff", edgecolor=col, s=40, lw=1.8, zorder=6)
            ax0.plot([yr[-1], 2031.48], [c[-1], 6.65], color=col, lw=2.0, ls=":", zorder=5)
            ax0.text(2031.52, 6.25, "↑ breaks\n2032", color="#b45309", fontsize=8.4, fontweight="bold", ha="left", va="top")
        elif key != "plan_a_us_no_reform":
            ax0.scatter([yr[-1]], [c[-1]], marker="D" if col == C_AUS else "o", color=col, s=24, zorder=5)

    ax0.text(2033.75, 6.25, "↑ 21x", color=C_NORF, fontsize=9.0, fontweight="bold", ha="left", va="top")
    ax0.set_ylim(*_overview_limits(1.0, 6.6))
    ax0.set_yticks([0, 2, 4, 6])
    ax0.set_yticklabels(["0x", "2x", "4x", "6x"])
    ax0.spines["left"].set_bounds(0, 6)
    ax0.set_title("1. Street unrest\n(PSI, Turchin 2020)", loc="left", fontsize=10.6, fontweight="bold", pad=9)
    ax0.set_ylabel("Multiple of 2025 (up = worse)", fontsize=9.5, color="#333333")

    # Panel 2: Lost human economic power (Non-labor GDP share, Ross 2001)
    ax1 = axes[1]
    _style_axis(ax1)
    for pct, lbl, dy in [(54.2, "Norway", 1.3), (72.5, "Qatar", 1.3), (90.3, "Venezuela", 1.3)]:
        ax1.axhline(pct, color="#dcdcdc", ls=":", lw=0.9, zorder=1)
        ax1.text(2025.15, pct + dy, lbl, color="#737373", fontsize=8.2, va="bottom")

    yr_hus, val_hus = hum["plan_a_us"]
    yr_hrw, val_hrw = hum["plan_a_row"]
    yr_hd, val_hd = hum["default_world_us"]
    m_d = yr_hd <= 2032
    dep = _state_dep_series(econ)
    ax1.plot(yrs_s, nonhum_s, color=C_GREY, lw=1.7, ls="--", zorder=3)
    ax1.plot(yr_hus, 100.0 - val_hus, color=C_PLANA, lw=3.0, zorder=4)
    ax1.plot(yr_hrw, 100.0 - val_hrw, color=C_ROW, lw=2.4, zorder=5)
    ax1.plot(yr_hd[m_d], 100.0 - val_hd[m_d], color=C_RACE, lw=2.0, zorder=7)
    ax1.scatter([2035, 2035, 2035], [nonhum_s[-1], 100.0 - val_hus[-1], 100.0 - val_hrw[-1]], color=[C_GREY, C_PLANA, C_ROW], s=24, zorder=8)
    ax1.scatter([2032], [100.0 - val_hd[m_d][-1]], facecolor="#ffffff", edgecolor=C_RACE, s=40, lw=1.8, zorder=8)

    ax1.set_ylim(*_overview_limits(100.0 - val_hus[0], 105))
    ax1.set_yticks([40, 60, 80, 100])
    ax1.set_yticklabels(["40%", "60%", "80%", "100%"])
    ax1.spines["left"].set_bounds(40, 100)
    ax1.set_title("2. Lost human economic power\n(Non-labor GDP, Ross 2001)", loc="left", fontsize=10.6, fontweight="bold", pad=9)
    ax1.set_ylabel("Non-human GDP (%, up = worse)", fontsize=9.5, color="#333333")

    for ax, today in zip(axes, (1, 100 - val_hus[0]), strict=True):
        ax.axhline(today, color="#a2abb5", lw=1, zorder=1)
        ax.set_xlim(2024.7, 2035.5)
        ax.set_xticks([2025, 2030, 2035])
        ax.spines["bottom"].set_bounds(2025, 2035)
        ax.tick_params(labelsize=9.4)

    # Single shared legend strip across the top (6 short labels, zero on-chart text clutter)
    handles = [
        plt.Line2D([0], [0], color=C_RACE, lw=2.4, label="US Race"),
        plt.Line2D([0], [0], color=C_NORF, lw=2.4, label="US no dividend"),
        plt.Line2D([0], [0], color=C_ROW, lw=2.4, label="Non-US (services)"),
        plt.Line2D([0], [0], color=C_AUS, lw=2.2, ls=(0, (3.5, 1.8)), marker="D", ms=4, label="Non-US (resources)"),
        plt.Line2D([0], [0], color=C_PLANA, lw=2.6, label="US Plan A"),
        plt.Line2D([0], [0], color=C_GREY, lw=1.9, ls="--", label="Plan S pause"),
    ]
    fig.legend(
        handles=handles,
        loc="upper left",
        bbox_to_anchor=(0.055, 0.895),
        ncol=6,
        frameon=False,
        fontsize=9.1,
        handlelength=2.2,
        columnspacing=1.0,
    )
    fig.suptitle(
        "US Plan A calms modeled street unrest while human economic power still collapses",
        x=0.06,
        y=0.96,
        ha="left",
        fontsize=12.2,
        fontweight="bold",
        color="#111111",
    )

    fig.subplots_adjust(left=0.075, right=0.975, top=0.74, bottom=0.15, wspace=0.26)
    fig.text(0.075, 0.035, "Panel 2: Non-US paths share purple; US Plan A and US no dividend share blue. Dotted orange = US Race blows up in 2032.",
             fontsize=9.0, color="#444444")
    _save_with_thumb(fig, out_png, thumb_png)


def make_instability_figure(
    runs_exact: dict,
    sens: dict,
    us_era_x: dict[int, float],
    out_png: Path,
    thumb_png: Path,
) -> None:
    """Model 1 detail on linear 0x-6.5x scale (matching Models 2 & 3); US no dividend rises off-top to 21x."""
    fig, ax = plt.subplots(figsize=(9.8, 5.2), dpi=200)
    fig.patch.set_facecolor("#ffffff")
    _style_axis(ax)

    # Minimal 1-2 word historical US era landmarks (linear scale)
    ax.axhline(1.0, color="#d0d0d0", lw=0.8, zorder=1)
    ax.axhline(us_era_x[2020], color="#dcdcdc", ls=":", lw=0.9, zorder=1)
    ax.text(2025.15, us_era_x[2020] - 0.12, "US 2020 (0.67x)", color="#737373", fontsize=8.4, va="top")
    ax.axhline(us_era_x[2010], color="#dcdcdc", ls=":", lw=0.9, zorder=1)
    ax.text(2025.15, us_era_x[2010] - 0.10, "US 2010 (0.28x)", color="#737373", fontsize=8.4, va="top")
    ax.axhline(2.9, color="#dcdcdc", ls=":", lw=0.9, zorder=1)
    ax.text(2025.15, 2.9 + 0.12, "US 1860 Civil War (~3x, rescaled)", color="#737373", fontsize=8.4, va="bottom")

    ax.plot([2032, 2032], [0, 6.2], color="#e5e5e5", ls=":", lw=1.0, zorder=1)
    ax.text(2032.12, 6.15, "2032 permits", color="#737373", fontsize=8.3, va="top", ha="left")

    # Series with crisp 2-3 word direct labels
    specs = [
        ("plan_s_shutdown_us", C_GREY, 1.8, "--", "Plan S pause", 0.06, False),
        ("plan_a_resource_exporter", C_AUS, 2.2, (0, (3.5, 1.8)), "Non-US (resources)", -0.08, True),
        ("plan_a_row_aid_only", C_ROW, 2.5, "-", "Non-US (services)", 0.0, True),
        ("plan_a_us_total", C_PLANA, 2.6, "-", "US Plan A", 0.02, True),
    ]
    for key, col, lw, ls, lbl, yoff, bold in specs:
        yr, c, _, _ = _full_range_ratio(runs_exact, sens, key)
        ax.plot(yr, c, color=col, lw=lw, ls=ls, zorder=4)
        ax.scatter([yr[-1]], [c[-1]], marker="D" if col == C_AUS else "o", color=col, s=26, zorder=5)
        val_s = f"{c[-1]:.2f}x" if c[-1] < 1 else f"{c[-1]:.1f}x"
        ax.text(
            2035.3,
            c[-1] + yoff,
            f"{lbl} · {val_s}",
            color=col,
            fontsize=9.8,
            fontweight="bold" if bold else "normal",
            va="center",
        )

    # US no dividend climbs cleanly off the linear 6.5x cap to 21x in 2035
    y_nr, c_nr, _, _ = _full_range_ratio(runs_exact, sens, "plan_a_us_no_reform")
    ax.plot(y_nr, c_nr, color=C_NORF, lw=2.4, zorder=4)
    ax.annotate(
        "US no dividend · ↑ 21x\n(climbs off scale after 2033)",
        xy=(2033.6, 6.35),
        xytext=(2035.3, 6.1),
        color=C_NORF,
        fontsize=9.6,
        fontweight="bold",
        va="center",
        ha="left",
        arrowprops={"arrowstyle": "->", "color": C_NORF, "lw": 1.3},
    )

    # US Race (ends 2031, dotted line shoots off top in 2032 as human wages -> 0.01% of GDP)
    y_d, c_d, _, _ = _full_range_ratio(runs_exact, sens, "plan_d_race_us")
    ax.plot(y_d, c_d, color=C_RACE, lw=2.4, zorder=5)
    ax.plot([y_d[-1], 2031.42], [c_d[-1], 6.65], color=C_RACE, lw=2.2, ls=":", zorder=5)
    ax.scatter([y_d[-1]], [c_d[-1]], facecolor="#ffffff", edgecolor=C_RACE, s=48, lw=2.0, zorder=6)
    ax.annotate(
        f"US Race · {c_d[-1]:.1f}x\n(↑ breaks 2032)",
        xy=(2030.92, c_d[-1] + 0.14),
        xytext=(2028.7, 5.25),
        color="#b45309",
        fontsize=9.6,
        fontweight="bold",
        ha="center",
        va="center",
        arrowprops={"arrowstyle": "->", "color": C_RACE, "lw": 1.3, "connectionstyle": "arc3,rad=-0.12"},
    )

    ax.set_xlim(2024.7, 2040.2)
    ax.set_ylim(-0.25, 6.65)
    ax.set_xticks([2025, 2027, 2029, 2031, 2033, 2035])
    ax.set_yticks([0, 1, 2, 3, 4, 5, 6])
    ax.set_yticklabels(["0x", "1x", "2x", "3x", "4x", "5x", "6x"])
    ax.spines["left"].set_bounds(0, 6)
    ax.spines["bottom"].set_bounds(2025, 2035)

    ax.set_ylabel("Multiple of 2025 PSI (linear, up = worse)", fontsize=10.0, color="#222222", labelpad=8)
    ax.set_xlabel("Year", fontsize=10.0, color="#222222", labelpad=6, x=(2030 - 2024.7) / (2040.2 - 2024.7))
    ax.set_title("1. Street unrest (PSI, Turchin 2020)", loc="left", fontsize=12.0, fontweight="bold", color="#111111", pad=12)

    fig.subplots_adjust(left=0.09, right=0.98, top=0.88, bottom=0.13)
    _save_with_thumb(fig, out_png, thumb_png)
def make_cognitive_premium_figure(
    econ: dict,
    us_parity_loss: float,
    out_png: Path,
    thumb_png: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(9.8, 5.2), dpi=200)
    fig.patch.set_facecolor("#ffffff")
    _style_axis(ax)

    # Verified reference landmarks: 1970s US graduate glut (10%) and US parity (45%)
    ax.plot([2025, 2035], [US_1970S_GLUT_LOSS_PCT, US_1970S_GLUT_LOSS_PCT], color="#d4d4d4", ls=":", lw=1.0, zorder=1)
    ax.text(2034.85, US_1970S_GLUT_LOSS_PCT + 1.8, "1970s US glut (10%)", color="#737373", fontsize=8.5, va="bottom", ha="right")
    ax.plot([2025, 2035], [us_parity_loss, us_parity_loss], color="#d4d4d4", ls=":", lw=1.0, zorder=1)
    ax.text(2025.15, us_parity_loss + 1.8, "Manual pay (45%)", color="#737373", fontsize=8.5, va="bottom", ha="left")

    yrs_s = np.arange(2025, 2036)
    loss_s = np.interp(yrs_s, [2025, 2029, 2035], [0.0, 22.5, 22.5])
    yr_pa, loss_pa = _cog_loss_series(econ, "plan_a_us", 2035)
    yr_rw, loss_rw = _cog_loss_series(econ, "plan_a_row", 2035)
    yr_d, loss_d = _cog_loss_series(econ, "default_world_us", 2031)

    ax.plot(yrs_s, loss_s, color=C_GREY, lw=1.8, ls="--", zorder=3)
    ax.scatter([2035], [loss_s[-1]], color=C_GREY, s=22, zorder=4)
    ax.text(2035.3, loss_s[-1], "Plan S pause · 22%", color=C_GREY, fontsize=9.8, va="center")

    ax.plot(yr_pa, loss_pa, color=C_PLANA, lw=3.4, zorder=4)
    ax.scatter([2035], [loss_pa[-1]], color=C_PLANA, s=28, zorder=6)
    ax.text(2035.3, loss_pa[-1], "US Plan A · 51%\n(61% peak)", color=C_PLANA, fontsize=9.8, fontweight="bold", va="center")

    ax.plot(yr_rw, loss_rw, color=C_ROW, lw=2.8, zorder=5)
    ax.scatter([2035], [loss_rw[-1]], color=C_ROW, s=28, zorder=7)
    ax.text(2035.3, loss_rw[-1], f"Non-US · {loss_rw[-1]:.0f}%\n(services & resources)",
            color=C_ROW, fontsize=9.8, fontweight="bold", va="center")

    ax.plot(yr_d, loss_d, color=C_RACE, lw=1.9, zorder=7)
    ax.scatter([2031], [loss_d[-1]], facecolor="#ffffff", edgecolor=C_RACE, s=48, lw=2.0, zorder=8)
    ax.annotate(
        f"US Race · {loss_d[-1]:.0f}%\n(ends 2031)",
        xy=(2030.86, loss_d[-1] - 1.2),
        xytext=(2028.0, 82.0),
        color="#b45309",
        fontsize=9.6,
        fontweight="bold",
        ha="center",
        va="center",
        arrowprops={"arrowstyle": "->", "color": C_RACE, "lw": 1.3, "connectionstyle": "arc3,rad=-0.14"},
    )

    ax.set_xlim(2024.7, 2039.8)
    ax.set_ylim(-4, 105)
    ax.set_xticks([2025, 2027, 2029, 2031, 2033, 2035])
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.spines["left"].set_bounds(0, 100)
    ax.spines["bottom"].set_bounds(2025, 2035)

    ax.set_ylabel("Educated wage-advantage loss (%, up = worse)", fontsize=10.0, color="#222222", labelpad=8)
    ax.set_xlabel("Year", fontsize=10.0, color="#222222", labelpad=6, x=(2030 - 2024.7) / (2039.8 - 2024.7))
    ax.set_title("2. Graduate backlash (Educated pay, Campante 2014)", loc="left", fontsize=12.0, fontweight="bold", color="#111111", pad=12)

    fig.subplots_adjust(left=0.09, right=0.98, top=0.88, bottom=0.13)
    _save_with_thumb(fig, out_png, thumb_png)
def make_leverage_figure(
    hum: dict[str, tuple[np.ndarray, np.ndarray]],
    out_png: Path,
    thumb_png: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(9.8, 5.2), dpi=200)
    fig.patch.set_facecolor("#ffffff")
    _style_axis(ax)

    # Short 1-2 word ILOSTAT country landmarks
    for pct, lbl, va, dy in [
        (41.8, "Australia (42%)", "top", -2.8),
        (54.2, "Norway (54%)", "bottom", 0.9),
        (63.2, "UAE (63%)", "bottom", 0.9),
        (72.5, "Qatar (73%)", "bottom", 0.9),
        (90.3, "Venezuela (90%)", "bottom", 0.9),
    ]:
        ax.plot([2025, 2035], [pct, pct], color="#d8d8d8", ls=":", lw=0.9, zorder=1)
        ax.text(2025.15, pct + dy, lbl, color="#737373", fontsize=8.4, va=va)

    ax.plot([2032, 2032], [35, 100], color="#e5e5e5", ls=":", lw=1.0, zorder=1)
    ax.text(2032.12, 36.2, "2032: 80% AI permits", color="#737373", fontsize=8.2, va="bottom")

    yrs_s = np.arange(2025, 2036)
    nonhum_s = 100.0 - np.interp(yrs_s, [2025, 2029, 2035], [54.4, 51.2, 45.5])
    yr_hrw, val_hrw = hum["plan_a_row"]
    yr_hus, val_hus = hum["plan_a_us"]
    yr_hd, val_hd = hum["default_world_us"]
    m_d = yr_hd <= 2032

    ax.plot(yrs_s, nonhum_s, color=C_GREY, lw=1.8, ls="--", zorder=3)
    ax.scatter([2035], [nonhum_s[-1]], color=C_GREY, s=22, zorder=4)
    ax.text(2035.3, nonhum_s[-1], f"Plan S pause · {nonhum_s[-1]:.0f}%", color=C_GREY, fontsize=9.8, va="center")

    nonhum_rw = 100.0 - val_hrw
    ax.plot(yr_hrw, nonhum_rw, color=C_ROW, lw=2.8, zorder=5)
    ax.scatter([2035], [nonhum_rw[-1]], color=C_ROW, s=28, zorder=7)
    ax.text(2035.3, nonhum_rw[-1], f"Non-US · {nonhum_rw[-1]:.0f}%\n(services & resources)",
            color=C_ROW, fontsize=9.8, fontweight="bold", va="center")

    nonhum_us = 100.0 - val_hus
    ax.plot(yr_hus, nonhum_us, color=C_PLANA, lw=3.4, zorder=4)
    ax.scatter([2035], [nonhum_us[-1]], color=C_PLANA, s=28, zorder=6)
    ax.text(2035.3, nonhum_us[-1], f"US Plan A · {nonhum_us[-1]:.0f}%", color=C_PLANA, fontsize=9.8, fontweight="bold", va="center")

    nonhum_d = 100.0 - val_hd[m_d]
    ax.plot(yr_hd[m_d], nonhum_d, color=C_RACE, lw=1.9, zorder=7)
    ax.scatter([2032], [nonhum_d[-1]], facecolor="#ffffff", edgecolor=C_RACE, s=48, lw=2.0, zorder=8)
    ax.annotate(
        "US Race · 100%\n(ends 2032)",
        xy=(2031.85, 98.8),
        xytext=(2028.7, 83.5),
        color="#b45309",
        fontsize=9.6,
        fontweight="bold",
        ha="center",
        va="center",
        arrowprops={"arrowstyle": "->", "color": C_RACE, "lw": 1.3, "connectionstyle": "arc3,rad=-0.14"},
    )

    ax.set_xlim(2024.7, 2039.8)
    ax.set_ylim(34, 105)
    ax.set_xticks([2025, 2027, 2029, 2031, 2033, 2035])
    ax.set_yticks([40, 60, 80, 100])
    ax.set_yticklabels(["40%", "60%", "80%", "100%"])
    ax.spines["left"].set_bounds(40, 100)
    ax.spines["bottom"].set_bounds(2025, 2035)

    ax.set_ylabel("Non-human GDP share (%, up = worse)", fontsize=10.0, color="#222222", labelpad=8)
    ax.set_xlabel("Year", fontsize=10.0, color="#222222", labelpad=6, x=(2030 - 2024.7) / (2039.8 - 2024.7))
    ax.set_title("2. Lost human economic power (Non-labor GDP, Ross 2001)", loc="left", fontsize=12.0, fontweight="bold", color="#111111", pad=12)

    fig.subplots_adjust(left=0.09, right=0.98, top=0.88, bottom=0.13)
    _save_with_thumb(fig, out_png, thumb_png)


def _state_dep_series(econ: dict) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Compute adult transfer dependence = transfer / (earned_wage + transfer) in % (2025-2035)."""
    def rows_25_35(key: str) -> list[dict]:
        return [r for r in econ[key]["rows"] if 2025 <= r["year"] <= 2035]

    us_rows = rows_25_35("plan_a_us")
    yrs = np.array([r["year"] for r in us_rows])
    us_dep = np.array([
        100.0 * r.get("ubi_per_person", 0.0) / (r["wage_per_worker"] + r.get("ubi_per_person", 0.0))
        if (r["wage_per_worker"] + r.get("ubi_per_person", 0.0)) > 0 else 0.0
        for r in us_rows
    ])

    row_rows = rows_25_35("plan_a_row")
    row_aid_dep = []
    row_res_dep = []
    for r in row_rows:
        aid_pc = (r.get("foreign_aid_in_us", 0.0) + r.get("foreign_aid_in_china", 0.0)) / r["WorkingAgePop"]
        w_pc = r["wage_per_worker"]
        row_aid_dep.append(100.0 * aid_pc / (w_pc + aid_pc) if (w_pc + aid_pc) > 0 else 0.0)
        # Illustrative resource exporter: domestic commodity royalty transfer ramps 0% -> 15% of GDP (2032-2035)
        yr = r["year"]
        roy_share = 0.0 if yr < 2032 else 0.15 * min(1.0, (yr - 2031) / 4.0)
        hum_share = r["human_cog_share"] + r["human_phys_share"]
        row_res_dep.append(100.0 * roy_share / (hum_share + roy_share) if (hum_share + roy_share) > 0 else 0.0)

    zeros = np.zeros_like(yrs, dtype=float)
    return {
        "us_plan_a": (yrs, us_dep),
        "non_us_services": (yrs, np.array(row_aid_dep)),
        "non_us_resources": (yrs, np.array(row_res_dep)),
        "us_race": (yrs[yrs <= 2032], np.zeros(int(np.sum(yrs <= 2032)))),
        "us_no_div": (yrs, zeros),
        "plan_s": (yrs, zeros),
    }


def make_state_dep_figure(
    econ: dict,
    out_png: Path,
    thumb_png: Path,
) -> None:
    """Model 3 detail: Selectorate state dependence (dividend share of adult wage+dividend income)."""
    fig, ax = plt.subplots(figsize=(9.8, 5.2), dpi=200)
    fig.patch.set_facecolor("#ffffff")
    _style_axis(ax)

    dep = _state_dep_series(econ)
    ax.plot([2025, 2035], [50, 50], color="#dcdcdc", ls=":", lw=0.9, zorder=1)
    ax.text(2025.15, 51.8, "50% (majority state-funded)", color="#737373", fontsize=8.4, va="bottom")

    for key, col, lw, ls, lbl, yoff, bold in [
        ("us_plan_a", C_PLANA, 3.0, "-", "US Plan A · 91%", 0.0, True),
        ("non_us_resources", C_AUS, 2.3, (0, (3.5, 1.8)), "Non-US (resources) · 40%", 2.2, True),
        ("non_us_services", C_ROW, 2.5, "-", "Non-US (services, aid) · 32%", -2.4, True),
    ]:
        yr, val = dep[key]
        ax.plot(yr, val, color=col, lw=lw, ls=ls, zorder=4)
        ax.scatter([yr[-1]], [val[-1]], marker="D" if col == C_AUS else "o", color=col, s=28, zorder=6)
        ax.text(2035.3, val[-1] + yoff, lbl, color=col, fontsize=9.8, fontweight="bold" if bold else "normal", va="center")

    # US Race / no dividend / Plan S sit at 0% state dividend (opposite trap: private capture, not state checks)
    yr0, val0 = dep["us_no_div"]
    ax.plot(yr0, val0, color=C_GREY, lw=1.8, ls="--", zorder=3)
    ax.scatter([2035], [0.0], color=C_GREY, s=22, zorder=4)
    ax.text(2035.3, 1.5, "US Race / no div / Plan S · 0%\n(private capture, not state checks)", color="#555555", fontsize=9.1, va="center")

    ax.set_xlim(2024.7, 2040.6)
    ax.set_ylim(-5, 104)
    ax.set_xticks([2025, 2027, 2029, 2031, 2033, 2035])
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.spines["left"].set_bounds(0, 100)
    ax.spines["bottom"].set_bounds(2025, 2035)
    ax.set_ylabel("State transfer share of adult wages + dividend (%)", fontsize=9.8, color="#222222", labelpad=8)
    ax.set_xlabel("Year", fontsize=10.0, color="#222222", labelpad=6, x=(2030 - 2024.7) / (2040.6 - 2024.7))
    ax.set_title("3. State dependence (Selectorate theory, Bueno de Mesquita 2010)", loc="left", fontsize=11.8, fontweight="bold", color="#111111", pad=12)

    fig.subplots_adjust(left=0.09, right=0.98, top=0.88, bottom=0.13)
    _save_with_thumb(fig, out_png, thumb_png)


def export_chart_json(
    scenarios: list,
    runs_exact: dict,
    sens: dict,
    econ: dict,
    hum: dict[str, tuple[np.ndarray, np.ndarray]],
    us_era_x: dict[int, float],
    us_parity_loss: float,
    out_json: Path,
) -> None:
    """Export single-source-of-truth JSON for interactive Plotly charts, scenario pills, and table."""
    def pack_psi(key: str, sid: str, name: str, color: str, dash: str = "solid") -> dict:
        yrs, c, lo, hi = _full_range_ratio(runs_exact, sens, key)
        return {
            "id": sid,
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
    dep = _state_dep_series(econ)

    # Interactive table rows (every scenario with numeric columns for clean client-side sorting)
    by_key = {s.key: s for s in scenarios}
    def val_at(run: dict | None, yr: int) -> float | None:
        if run is None:
            return None
        idx = int(np.where(run["year"] == yr)[0][0])
        return round(float(run["psi"][idx]), 1)

    table_specs = [
        ("plan_d_race_us", "us_race", "US Race", 97, 100.0),
        ("plan_a_us_no_reform", "us_no_div", "US no dividend", 61, round(100.0 - float(val_hus[-1]), 1)),
        ("plan_a_row_aid_only", "non_us_services", "Non-US (services)", 91, round(100.0 - float(val_hrw[-1]), 1)),
        ("plan_a_resource_exporter", "non_us_resources", "Non-US (resources)", 91, round(100.0 - float(val_hrw[-1]), 1)),
        ("plan_a_us_total", "us_plan_a", "US Plan A", 61, round(100.0 - float(val_hus[-1]), 1)),
        ("plan_a_us_wage_only", "us_plan_a", "US Plan A (earned wages only)", 61, round(100.0 - float(val_hus[-1]), 1)),
        ("plan_a_row_full_treaty", "non_us_services", "Non-US (full domestic permit UBI)", 91, round(100.0 - float(val_hrw[-1]), 1)),
        ("plan_b_sabotage_us", "other", "Plan B: Sabotage (prose prior)", None, None),
        ("plan_s_shutdown_us", "plan_s", "Plan S pause (prose prior)", 22, 54.5),
        ("baseline_no_ai", "plan_s", "US No-AI trend (control)", None, 54.5),
    ]
    table_rows = []
    for key, sid, short_name, cog_pk, nonhum_end in table_specs:
        sc = by_key[key]
        yr = sc.eval_year
        _, c_rat, lo_rat, hi_rat = _full_range_ratio(runs_exact, sens, key)
        table_rows.append(
            {
                "id": sid,
                "key": key,
                "scenario": short_name,
                "year": yr,
                "psi_central": val_at(runs_exact[key]["central"], yr),
                "psi_x2025": round(float(c_rat[-1]), 2),
                "psi_lo_x2025": round(float(lo_rat[-1]), 2),
                "psi_hi_x2025": round(float(hi_rat[-1]), 2),
                "psi_2025_fiscal": val_at(sens[key]["fixed_2025_fiscal"], yr),
                "psi_const_debt": val_at(sens[key]["const_real_debt"], yr),
                "psi_worker_w": val_at(sens[key]["worker_wage"], yr),
                "cog_peak_loss": cog_pk,
                "nonhuman_gdp_pct": nonhum_end,
                "note": sc.assumption_note,
            }
        )

    payload = {
        "scenarios": [
            {"id": "all", "label": "All paths", "color": "#14202e"},
            {"id": "us_race", "label": "US Race", "color": C_RACE},
            {"id": "us_no_div", "label": "US no dividend", "color": C_NORF},
            {"id": "non_us_services", "label": "Non-US (services)", "color": C_ROW},
            {"id": "non_us_resources", "label": "Non-US (resources)", "color": C_AUS},
            {"id": "us_plan_a", "label": "US Plan A", "color": C_PLANA},
            {"id": "plan_s", "label": "Plan S pause", "color": C_GREY},
        ],
        "benchmarks": {
            "us_era_psi_x2025": {str(k): round(v, 4) for k, v in us_era_x.items()},
            "us_1970s_glut_loss_pct": US_1970S_GLUT_LOSS_PCT,
            "us_parity_loss_pct": round(us_parity_loss, 2),
            "ilo_nonhuman_gdp": list(ILO_NONHUMAN_GDP_BENCHMARKS),
        },
        "turchin": [
            pack_psi("plan_a_us_no_reform", "us_no_div", "US no dividend", C_NORF),
            pack_psi("plan_a_row_aid_only", "non_us_services", "Non-US (services)", C_ROW),
            pack_psi("plan_d_race_us", "us_race", "US Race", C_RACE),
            pack_psi("plan_s_shutdown_us", "plan_s", "Plan S pause", C_GREY, "dash"),
            pack_psi("plan_a_resource_exporter", "non_us_resources", "Non-US (resources)", C_AUS, "dash"),
            pack_psi("plan_a_us_total", "us_plan_a", "US Plan A", C_PLANA),
        ],
        "campante_chor": [
            {"id": "us_race", "name": "US Race", "color": C_RACE, "dash": "solid", "years": [int(y) for y in yr_d], "loss_pct": [round(float(v), 2) for v in loss_d]},
            {"id": "non_us_services", "name": "Non-US (services)", "color": C_ROW, "dash": "solid", "years": [int(y) for y in yr_rw], "loss_pct": [round(float(v), 2) for v in loss_rw]},
            {"id": "non_us_resources", "name": "Non-US (resources)", "color": C_AUS, "dash": "dash", "years": [int(y) for y in yr_rw], "loss_pct": [round(float(v), 2) for v in loss_rw]},
            {"id": "us_plan_a", "name": "US Plan A", "color": C_PLANA, "dash": "solid", "years": [int(y) for y in yr_pa], "loss_pct": [round(float(v), 2) for v in loss_pa]},
            {"id": "us_no_div", "name": "US no dividend", "color": C_NORF, "dash": "dot", "years": [int(y) for y in yr_pa], "loss_pct": [round(float(v), 2) for v in loss_pa]},
            {"id": "plan_s", "name": "Plan S pause", "color": C_GREY, "dash": "dash", "years": [int(y) for y in yrs_s], "loss_pct": [round(float(v), 2) for v in loss_s]},
        ],
        "rentier": [
            {"id": "us_race", "name": "US Race", "color": C_RACE, "dash": "solid", "years": [int(y) for y in yr_hd[m_d]], "nonhuman_pct": [round(float(100.0 - v), 2) for v in val_hd[m_d]]},
            {"id": "us_plan_a", "name": "US Plan A", "color": C_PLANA, "dash": "solid", "years": [int(y) for y in yr_hus], "nonhuman_pct": [round(float(100.0 - v), 2) for v in val_hus]},
            {"id": "us_no_div", "name": "US no dividend", "color": C_NORF, "dash": "dot", "years": [int(y) for y in yr_hus], "nonhuman_pct": [round(float(100.0 - v), 2) for v in val_hus]},
            {"id": "non_us_services", "name": "Non-US (services)", "color": C_ROW, "dash": "solid", "years": [int(y) for y in yr_hrw], "nonhuman_pct": [round(float(100.0 - v), 2) for v in val_hrw]},
            {"id": "non_us_resources", "name": "Non-US (resources)", "color": C_AUS, "dash": "dash", "years": [int(y) for y in yr_hrw], "nonhuman_pct": [round(float(100.0 - v), 2) for v in val_hrw]},
            {"id": "plan_s", "name": "Plan S pause", "color": C_GREY, "dash": "dash", "years": [int(y) for y in yrs_s], "nonhuman_pct": [round(float(v), 2) for v in nonhum_s]},
        ],
        "state_dep": [
            {"id": "us_plan_a", "name": "US Plan A (Citizen's Dividend)", "color": C_PLANA, "dash": "solid", "years": [int(y) for y in dep["us_plan_a"][0]], "dep_pct": [round(float(v), 1) for v in dep["us_plan_a"][1]]},
            {"id": "non_us_resources", "name": "Non-US (resources, royalty UBI)", "color": C_AUS, "dash": "dash", "years": [int(y) for y in dep["non_us_resources"][0]], "dep_pct": [round(float(v), 1) for v in dep["non_us_resources"][1]]},
            {"id": "non_us_services", "name": "Non-US (services, foreign aid)", "color": C_ROW, "dash": "solid", "years": [int(y) for y in dep["non_us_services"][0]], "dep_pct": [round(float(v), 1) for v in dep["non_us_services"][1]]},
            {"id": "us_race", "name": "US Race (0% state dividend)", "color": C_RACE, "dash": "dot", "years": [int(y) for y in dep["us_race"][0]], "dep_pct": [round(float(v), 1) for v in dep["us_race"][1]]},
            {"id": "us_no_div", "name": "US no dividend (0%)", "color": C_NORF, "dash": "dot", "years": [int(y) for y in dep["us_no_div"][0]], "dep_pct": [round(float(v), 1) for v in dep["us_no_div"][1]]},
            {"id": "plan_s", "name": "Plan S pause (0%)", "color": C_GREY, "dash": "dash", "years": [int(y) for y in dep["plan_s"][0]], "dep_pct": [round(float(v), 1) for v in dep["plan_s"][1]]},
        ],
        "table_rows": table_rows,
    }

    payload["overview_limits"] = [
        _overview_limits(1.0, 6.6), _overview_limits(0, 105), _overview_limits(100 - val_hus[0], 105),
    ]
    for model, metric in [("campante_chor", "loss_pct"), ("rentier", "nonhuman_pct"), ("state_dep", "dep_pct")]:
        for series in payload[model]:
            low, high = _timing_range(np.array(series[metric]))
            series.update(low=low.tolist(), high=high.tolist())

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
            "font.size": 10.0,
            "axes.edgecolor": "#444444",
            "axes.linewidth": 0.8,
        }
    )

    hist = load_turchin_historical(args.raw_xlsx)
    scenarios = build_scenarios(hist, args.interim_econ)
    runs_exact = evaluate_all(hist, scenarios, elite_mode="exact")
    sens = evaluate_structural_sensitivities(hist, scenarios)
    hum = load_hum_share(args.econ_csv)
    econ = json.loads(args.interim_econ.read_text(encoding="utf-8"))

    us_2025_psi = float(
        runs_exact["baseline_no_ai"]["central"]["psi"][
            runs_exact["baseline_no_ai"]["central"]["year"] == 2025
        ][0]
    )
    us_era_x: dict[int, float] = {}
    for yr_h in (1980, 2000, 2010, 2020):
        idx = int(np.where(hist["year"] == yr_h)[0][0])
        us_era_x[yr_h] = float(hist["psi"][idx]) / us_2025_psi
    us_parity_loss = (1.0 - 1.0 / (120.9 / 66.9)) * 100.0

    make_small_multiples_figure(
        runs_exact,
        sens,
        econ,
        hum,
        us_era_x,
        us_parity_loss,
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
        econ,
        us_parity_loss,
        args.fig_dir / "cognitive_premium.png",
        args.thumb_dir / "cognitive_premium.thumb.png",
    )
    make_leverage_figure(
        hum,
        args.fig_dir / "citizen_leverage.png",
        args.thumb_dir / "citizen_leverage.thumb.png",
    )
    make_state_dep_figure(
        econ,
        args.fig_dir / "state_dependence.png",
        args.thumb_dir / "state_dependence.thumb.png",
    )
    export_chart_json(
        scenarios,
        runs_exact,
        sens,
        econ,
        hum,
        us_era_x,
        us_parity_loss,
        args.chart_json,
    )


if __name__ == "__main__":
    main()

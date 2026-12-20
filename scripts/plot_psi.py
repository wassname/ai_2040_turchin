"""Generate Tufte-minimal, visually uniform figures (all 2025-2040, all UP = WORSE)
and export docs/data/chart_data.json for the interactive Quarto/Plotly GitHub Pages site.

All figures share one color palette, one scenario vocabulary, and concrete historical
or real-country reference landmarks on every y-axis:
  - docs/figures/model_agreement.png  : 2-panel small-multiple hero (Turchin PSI + Non-labor GDP)
  - docs/figures/psi_instability.png  : Model 1 detail (Turchin PSI, US 2010/2020 & 1860 Civil War band)
  - docs/figures/citizen_leverage.png : Model 2 detail (Rentier State, Australia..Venezuela ILOSTAT)
  - docs/figures/state_dependence.png : Model 3 detail (Selectorate 3-bucket GDP split)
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
            if 2025 <= yr <= 2040:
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
    for sname in ("const_real_debt", "fixed_2025_fiscal", "wage_share"):
        sr = sens[key].get(sname)
        if sr is not None:
            candidates.append(sr["psi"][mask] / base_2025)
    stack = np.vstack(candidates)
    return yrs[mask], c["psi"][mask] / base_2025, stack.min(axis=0), stack.max(axis=0)


def _trend_to_2040(yr: np.ndarray, c: np.ndarray) -> tuple[list[float], list[float]]:
    """After a model break, continue the last observed slope to 2040 (drawn dotted)."""
    slope = float(c[-1] - c[-2])
    return [float(yr[-1]), 2040.0], [float(c[-1]), float(c[-1]) + slope * (2040.0 - float(yr[-1]))]


def _cap_label(runs_exact: dict, sens: dict, key: str, cap: float = 6.6) -> dict:
    """Where a PSI line leaves the 0-6.6x chart, and what to print there."""
    run = runs_exact[key]["central"]
    after = run["year"] >= 2025
    broken = run["year"][after & run["domain_broken"]]
    yr, c, _, _ = _full_range_ratio(runs_exact, sens, key)
    if len(broken):
        return {"x": float(yr[-1]) + 0.3, "text": f"breaks {int(broken[0])}", "broken": int(broken[0])}
    i = int(np.argmax(c > cap))
    assert c[i] > cap, f"{key} never leaves the chart"
    x = yr[i - 1] + (cap - c[i - 1]) / (c[i] - c[i - 1])
    return {"x": round(float(x), 2), "text": f"{c[-1]:.0f}x (2040)", "broken": None}


def _cog_loss_series(econ: dict, key: str, max_yr: int = 2040) -> tuple[np.ndarray, np.ndarray]:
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
    """Tufte 2-panel small-multiple hero: identical 2025-2040 x-axes, UP = WORSE, matching colors."""
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 5.2), dpi=200)
    fig.patch.set_facecolor("#ffffff")

    yrs_s = np.arange(2025, 2041)
    nonhum_s = 100.0 - np.interp(yrs_s, [2025, 2029, 2035, 2040], [54.4, 51.2, 45.5, 42.8])

    # Panel 1: Turchin PSI (LINEAR 0x-6.6x matching Panel 2; fast paths climb off top cleanly)
    ax0 = axes[0]
    _style_axis(ax0)
    ax0.text(2039.85, 0.94, "US 2025", color="#555555", fontsize=8.2, va="top", ha="right")
    ax0.axhline(us_era_x[2020], color="#dcdcdc", ls=":", lw=0.9, zorder=1)
    ax0.text(2025.2, us_era_x[2020] - 0.14, "US 2020", color="#737373", fontsize=8.2, va="top")
    ax0.axhspan(2.9, 4.3, color="#9ca3af", alpha=0.10, zorder=1)
    ax0.axhline(2.9, color="#d4d4d4", ls=":", lw=0.8, zorder=1)
    ax0.axhline(4.3, color="#d4d4d4", ls=":", lw=0.8, zorder=1)
    ax0.text(2025.2, 4.36, "US 1860 Civil War (2.9x–4.3x)", color="#737373", fontsize=7.9, va="bottom")
    ax0.axhline(2.7, color="#d4d4d4", ls=":", lw=0.8, zorder=1)
    ax0.text(2025.2, 2.58, "England 1640 / France 1789 (~2.7x)", color="#737373", fontsize=7.6, va="top")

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
            ax0.plot([yr[-1], 2031.45], [c[-1], 6.65], color=col, lw=2.0, ls=":", zorder=5)
            ax0.text(2031.2, 6.25, "↑ breaks\n2032", color="#b45309", fontsize=8.1, fontweight="bold", ha="right", va="top")
        elif key in ("plan_s_shutdown_us", "plan_a_us_total"):
            ax0.scatter([yr[-1]], [c[-1]], color=col, s=24, zorder=5)

    for key, col, y_top in [("plan_a_us_no_reform", C_NORF, 6.32), ("plan_a_row_aid_only", C_ROW, 6.32), ("plan_a_resource_exporter", C_AUS, 5.72)]:
        lab = _cap_label(runs_exact, sens, key)
        text = "↑ " + lab["text"].replace(" (2040)", "")
        if lab["broken"]:
            yr, c, _, _ = _full_range_ratio(runs_exact, sens, key)
            ax0.plot([yr[-1], yr[-1] + 0.45], [c[-1], 6.65], color=col, lw=2.0, ls=":", zorder=5)
            ax0.text(lab["x"] - 0.15, 5.35, text, color=col, fontsize=8.3, fontweight="bold", ha="right", va="top")
        else:
            ax0.text(lab["x"] + 0.35, y_top, text, color=col, fontsize=8.3, fontweight="bold", ha="left", va="top")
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
        ax1.text(2025.2, pct + dy, lbl, color="#737373", fontsize=8.2, va="bottom")

    yr_hus, val_hus = hum["plan_a_us"]
    yr_hrw, val_hrw = hum["plan_a_row"]
    yr_hd, val_hd = hum["default_world_us"]
    m_d = yr_hd <= 2032
    ax1.plot(yrs_s, nonhum_s, color=C_GREY, lw=1.7, ls="--", zorder=3)
    ax1.plot(yr_hus, 100.0 - val_hus, color=C_PLANA, lw=3.0, zorder=4)
    ax1.plot(yr_hrw, 100.0 - val_hrw, color=C_ROW, lw=2.4, zorder=5)
    ax1.plot(yr_hd[m_d], 100.0 - val_hd[m_d], color=C_RACE, lw=2.0, zorder=7)
    ax1.scatter([2040, 2040, 2040], [nonhum_s[-1], 100.0 - val_hus[-1], 100.0 - val_hrw[-1]], color=[C_GREY, C_PLANA, C_ROW], s=24, zorder=8)
    ax1.scatter([2032], [100.0 - val_hd[m_d][-1]], facecolor="#ffffff", edgecolor=C_RACE, s=40, lw=1.8, zorder=8)

    ax1.set_ylim(*_overview_limits(100.0 - val_hus[0], 105))
    ax1.set_yticks([40, 60, 80, 100])
    ax1.set_yticklabels(["40%", "60%", "80%", "100%"])
    ax1.spines["left"].set_bounds(40, 100)
    ax1.set_title("2. Lost human economic power\n(Non-labor GDP, Ross 2001)", loc="left", fontsize=10.6, fontweight="bold", pad=9)
    ax1.set_ylabel("Non-human GDP (%, up = worse)", fontsize=9.5, color="#333333")

    for ax, today in zip(axes, (1, 100 - val_hus[0]), strict=True):
        ax.axhline(today, color="#a2abb5", lw=1, zorder=1)
        ax.set_xlim(2024.7, 2040.6)
        ax.set_xticks([2025, 2030, 2035, 2040])
        ax.spines["bottom"].set_bounds(2025, 2040)
        ax.tick_params(labelsize=9.4)

    # Single shared legend strip across the top (consistent Plan: Region labels, 2 clean rows of 3)
    handles = [
        plt.Line2D([0], [0], color=C_RACE, lw=2.4, label="Plan D (Race): US"),
        plt.Line2D([0], [0], color=C_NORF, lw=2.4, label="Plan A: US (no dividend)"),
        plt.Line2D([0], [0], color=C_ROW, lw=2.4, label="Plan A: Non-US (services)"),
        plt.Line2D([0], [0], color=C_AUS, lw=2.2, ls=(0, (3.5, 1.8)), marker="D", ms=4, label="Plan A: Non-US (resources)"),
        plt.Line2D([0], [0], color=C_PLANA, lw=2.6, label="Plan A: US"),
        plt.Line2D([0], [0], color=C_GREY, lw=1.9, ls="--", label="Plan S (Pause): US"),
    ]
    fig.legend(
        handles=handles,
        loc="upper left",
        bbox_to_anchor=(0.055, 0.905),
        ncol=3,
        frameon=False,
        fontsize=9.0,
        handlelength=2.2,
        columnspacing=1.5,
    )
    fig.suptitle(
        "Plan A: US calms modeled street unrest while human economic power still collapses",
        x=0.06,
        y=0.965,
        ha="left",
        fontsize=12.0,
        fontweight="bold",
        color="#111111",
    )

    fig.subplots_adjust(left=0.075, right=0.975, top=0.71, bottom=0.145, wspace=0.26)
    fig.text(0.075, 0.032, "Panel 2: Plan A Non-US paths share purple; Plan A US variants share blue. Dotted orange = Plan D (Race) blows up off scale in 2032.",
             fontsize=8.9, color="#444444")
    _save_with_thumb(fig, out_png, thumb_png)


def make_instability_figure(
    runs_exact: dict,
    sens: dict,
    us_era_x: dict[int, float],
    out_png: Path,
    thumb_png: Path,
) -> None:
    """Model 1 detail on linear 0x-6.6x scale through 2040; fast paths climb off top with end labels."""
    fig, ax = plt.subplots(figsize=(9.8, 5.2), dpi=200)
    fig.patch.set_facecolor("#ffffff")
    _style_axis(ax)

    # Minimal historical US era landmarks (linear scale)
    ax.axhline(1.0, color="#d0d0d0", lw=0.8, zorder=1)
    ax.axhline(us_era_x[2020], color="#dcdcdc", ls=":", lw=0.9, zorder=1)
    ax.text(2025.2, us_era_x[2020] - 0.12, "US 2020 (0.67x)", color="#737373", fontsize=8.4, va="top")
    ax.axhline(us_era_x[2010], color="#dcdcdc", ls=":", lw=0.9, zorder=1)
    ax.text(2025.2, us_era_x[2010] - 0.10, "US 2010 (0.28x)", color="#737373", fontsize=8.4, va="top")
    ax.axhspan(2.9, 4.3, color="#9ca3af", alpha=0.10, zorder=1)
    ax.axhline(2.9, color="#d4d4d4", ls=":", lw=0.8, zorder=1)
    ax.axhline(4.3, color="#d4d4d4", ls=":", lw=0.8, zorder=1)
    ax.text(2025.2, 4.36, "US 1860 Civil War (2.9x–4.3x)", color="#737373", fontsize=8.3, va="bottom")
    ax.axhline(2.7, color="#d4d4d4", ls=":", lw=0.8, zorder=1)
    ax.text(2025.15, 2.58, "England 1640 / France 1789 (~2.7x)", color="#737373", fontsize=7.5, va="top")

    ax.plot([2032, 2032], [0, 6.2], color="#e5e5e5", ls=":", lw=1.0, zorder=1)
    ax.text(2032.15, 0.92, "2032 permits", color="#737373", fontsize=8.2, va="bottom", ha="left")

    # Series remaining inside 0-6.6x through 2040
    for key, col, lw, ls, lbl, yoff, bold in [
        ("plan_s_shutdown_us", C_GREY, 1.8, "--", "Plan S (Pause): US", 0.0, False),
        ("plan_a_us_total", C_PLANA, 2.6, "-", "Plan A: US", 0.04, True),
    ]:
        yr, c, _, _ = _full_range_ratio(runs_exact, sens, key)
        ax.plot(yr, c, color=col, lw=lw, ls=ls, zorder=4)
        ax.scatter([yr[-1]], [c[-1]], color=col, s=26, zorder=5)
        val_s = f"{c[-1]:.2f}x" if c[-1] < 1 else f"{c[-1]:.1f}x"
        ax.text(2040.35, c[-1] + yoff, f"{lbl} · {val_s}", color=col, fontsize=9.4, fontweight="bold" if bold else "normal", va="center")

    # Series climbing off the 6.6x cap before 2040 (staggered so zero labels touch lines or each other)
    # Lines that leave the chart are labelled in the right margin with their 2040 value or break year.
    for key, col, lw, ls, y_lbl, name in [
        ("plan_a_us_no_reform", C_NORF, 2.4, "-", 6.30, "Plan A: US (no dividend)"),
        ("plan_a_row_aid_only", C_ROW, 2.5, "-", 5.75, "Plan A: Non-US (services)"),
        ("plan_a_resource_exporter", C_AUS, 2.2, (0, (3.5, 1.8)), 5.20, "Plan A: Non-US (resources)"),
    ]:
        yr, c, _, _ = _full_range_ratio(runs_exact, sens, key)
        ax.plot(yr, c, color=col, lw=lw, ls=ls, zorder=4)
        lab = _cap_label(runs_exact, sens, key)
        if lab["broken"]:
            ax.plot([yr[-1], yr[-1] + 0.45], [c[-1], 6.65], color=col, lw=2.2, ls=":", zorder=5)
        ax.text(2040.35, y_lbl, f"{name} · ↑ {lab['text']}", color=col, fontsize=8.5, fontweight="bold", va="center")

    # US Race (ends 2031, dotted line shoots off top in 2032 as human wages -> 0.01% of GDP)
    y_d, c_d, _, _ = _full_range_ratio(runs_exact, sens, "plan_d_race_us")
    ax.plot(y_d, c_d, color=C_RACE, lw=2.4, zorder=5)
    ax.plot([y_d[-1], 2031.42], [c_d[-1], 6.65], color=C_RACE, lw=2.2, ls=":", zorder=5)
    ax.scatter([y_d[-1]], [c_d[-1]], facecolor="#ffffff", edgecolor=C_RACE, s=48, lw=2.0, zorder=6)
    ax.annotate(
        f"Plan D (Race): US\n{c_d[-1]:.1f}x in 2031, breaks 2032",
        xy=(2031.32, 5.55),
        xytext=(2030.45, 5.55),
        color="#b45309",
        fontsize=8.9,
        fontweight="bold",
        ha="right",
        va="center",
        arrowprops={"arrowstyle": "->", "color": C_RACE, "lw": 1.3},
    )

    ax.set_xlim(2024.7, 2049.8)
    ax.set_ylim(-0.25, 6.65)
    ax.set_xticks([2025, 2028, 2031, 2034, 2037, 2040])
    ax.set_yticks([0, 1, 2, 3, 4, 5, 6])
    ax.set_yticklabels(["0x", "1x", "2x", "3x", "4x", "5x", "6x"])
    ax.spines["left"].set_bounds(0, 6)
    ax.spines["bottom"].set_bounds(2025, 2040)

    ax.set_ylabel("Multiple of 2025 PSI (linear, up = worse)", fontsize=10.0, color="#222222", labelpad=8)
    ax.set_xlabel("Year", fontsize=10.0, color="#222222", labelpad=6, x=(2032.5 - 2024.7) / (2045.2 - 2024.7))
    ax.set_title("1. Street unrest (PSI, Turchin 2020)", loc="left", fontsize=12.0, fontweight="bold", color="#111111", pad=12)

    fig.subplots_adjust(left=0.09, right=0.98, top=0.88, bottom=0.13)
    _save_with_thumb(fig, out_png, thumb_png)


def _ratio_from_run(run: dict[str, np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    yrs = run["year"]
    mask = (yrs >= 2025) & (~run["domain_broken"])
    base_2025 = float(run["psi"][yrs == 2025][0])
    return yrs[mask], run["psi"][mask] / base_2025


def make_turchin_separated_figure(
    runs_exact: dict,
    sens: dict,
    us_era_x: dict[int, float],
    out_png: Path,
    thumb_png: Path,
) -> None:
    """Appendix 1-to-1 twin of Figure 1: same 6 scenarios, colors, and axes when handouts do not slow elite crowding."""
    fig, ax = plt.subplots(figsize=(9.8, 5.2), dpi=200)
    fig.patch.set_facecolor("#ffffff")
    _style_axis(ax)

    # Identical historical landmarks to Figure 1 for direct comparison
    ax.axhline(1.0, color="#d0d0d0", lw=0.8, zorder=1)
    ax.axhline(us_era_x[2020], color="#dcdcdc", ls=":", lw=0.9, zorder=1)
    ax.text(2025.2, us_era_x[2020] - 0.12, "US 2020 (0.67x)", color="#737373", fontsize=8.4, va="top")
    ax.axhline(us_era_x[2010], color="#dcdcdc", ls=":", lw=0.9, zorder=1)
    ax.text(2025.2, us_era_x[2010] - 0.10, "US 2010 (0.28x)", color="#737373", fontsize=8.4, va="top")
    ax.axhspan(2.9, 4.3, color="#9ca3af", alpha=0.10, zorder=1)
    ax.axhline(2.9, color="#d4d4d4", ls=":", lw=0.8, zorder=1)
    ax.axhline(4.3, color="#d4d4d4", ls=":", lw=0.8, zorder=1)
    ax.text(2025.2, 4.36, "US 1860 Civil War (2.9x–4.3x)", color="#737373", fontsize=8.3, va="bottom")
    ax.axhline(2.7, color="#d4d4d4", ls=":", lw=0.8, zorder=1)
    ax.text(2025.15, 2.58, "England 1640 / France 1789 (~2.7x)", color="#737373", fontsize=7.5, va="top")
    ax.plot([2032, 2032], [0, 6.2], color="#e5e5e5", ls=":", lw=1.0, zorder=1)
    ax.text(2032.15, 0.92, "2032 permits", color="#737373", fontsize=8.2, va="bottom", ha="left")

    # Faint dotted Figure 1 baselines behind the 3 handout paths that shift upward
    for key, col in [
        ("plan_a_row_aid_only", C_ROW),
        ("plan_a_resource_exporter", C_AUS),
        ("plan_a_us_total", C_PLANA),
    ]:
        yr0, c0 = _ratio_from_run(runs_exact[key]["central"])
        ax.plot(yr0, c0, color=col, lw=1.3, ls=":", alpha=0.35, zorder=2)

    # On-chart 2040 series (exact same colors and styles as Figure 1)
    yr_s, c_s = _ratio_from_run(runs_exact["plan_s_shutdown_us"]["central"])
    ax.plot(yr_s, c_s, color=C_GREY, lw=1.8, ls="--", zorder=4)
    ax.scatter([yr_s[-1]], [c_s[-1]], color=C_GREY, s=26, zorder=5)
    ax.text(2040.35, c_s[-1], f"Plan S (Pause): US · {c_s[-1]:.1f}x", color=C_GREY, fontsize=9.2, va="center")

    yr_pa, c_pa = _ratio_from_run(sens["plan_a_us_total"]["separated_elite"])
    ax.plot(yr_pa, c_pa, color=C_PLANA, lw=2.6, ls="-", zorder=4)
    ax.scatter([yr_pa[-1]], [c_pa[-1]], color=C_PLANA, s=26, zorder=5)
    ax.text(2040.35, c_pa[-1] + 0.04, f"Plan A: US · {c_pa[-1]:.2f}x (was 0.08x)", color=C_PLANA, fontsize=9.2, fontweight="bold", va="center")

    # Off-chart 2040 series ordered strictly top-to-bottom by 2040 value (147x > 83x > 37x)
    off_specs = [
        ("plan_a_us_no_reform", None, C_NORF, 2.4, "-", 6.30, "Plan A: US (no dividend) · ↑ 147x"),
        ("plan_a_row_aid_only", "separated_elite", C_ROW, 2.5, "-", 5.75, "Plan A: Non-US (services) · ↑ 83x (was 12x)"),
        ("plan_a_resource_exporter", "separated_elite", C_AUS, 2.2, (0, (3.5, 1.8)), 5.20, "Plan A: Non-US (resources) · ↑ 37x (was 7.4x)"),
    ]
    for key, sname, col, lw, ls, y_lbl, label_text in off_specs:
        run = runs_exact[key]["central"] if sname is None else sens[key][sname]
        yr, c = _ratio_from_run(run)
        ax.plot(yr, c, color=col, lw=lw, ls=ls, zorder=4)
        ax.text(2040.35, y_lbl, label_text, color=col, fontsize=8.4, fontweight="bold", va="center")

    # Plan D (Race): identical to Figure 1 (zero handouts); label sits cleanly left of dotted blow-up line
    y_d, c_d = _ratio_from_run(runs_exact["plan_d_race_us"]["central"])
    ax.plot(y_d, c_d, color=C_RACE, lw=2.4, zorder=5)
    ax.plot([y_d[-1], 2031.42], [c_d[-1], 6.65], color=C_RACE, lw=2.2, ls=":", zorder=5)
    ax.scatter([y_d[-1]], [c_d[-1]], facecolor="#ffffff", edgecolor=C_RACE, s=48, lw=2.0, zorder=6)
    ax.annotate(
        f"Plan D (Race): US\n{c_d[-1]:.1f}x in 2031, breaks 2032",
        xy=(2031.32, 5.55),
        xytext=(2030.45, 5.55),
        color="#b45309",
        fontsize=8.9,
        fontweight="bold",
        ha="right",
        va="center",
        arrowprops={"arrowstyle": "->", "color": C_RACE, "lw": 1.3},
    )

    ax.text(2040.35, 1.45, "Faint dotted lines:\noriginal Fig. 1 baselines", color="#737373", fontsize=8.0, va="center")

    ax.set_xlim(2024.7, 2051.8)
    ax.set_ylim(-0.25, 6.65)
    ax.set_xticks([2025, 2028, 2031, 2034, 2037, 2040])
    ax.set_yticks([0, 1, 2, 3, 4, 5, 6])
    ax.set_yticklabels(["0x", "1x", "2x", "3x", "4x", "5x", "6x"])
    ax.spines["left"].set_bounds(0, 6)
    ax.spines["bottom"].set_bounds(2025, 2040)

    ax.set_ylabel("Multiple of 2025 PSI (linear, up = worse)", fontsize=10.0, color="#222222", labelpad=8)
    ax.set_xlabel("Year", fontsize=10.0, color="#222222", labelpad=6, x=(2032.5 - 2024.7) / (2051.8 - 2024.7))
    ax.set_title("Appendix: Turchin PSI with wages and handouts separated", loc="left", fontsize=12.0, fontweight="bold", color="#111111", pad=12)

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
        ax.plot([2025, 2040], [pct, pct], color="#d8d8d8", ls=":", lw=0.9, zorder=1)
        ax.text(2025.2, pct + dy, lbl, color="#737373", fontsize=8.4, va=va)

    ax.plot([2032, 2032], [35, 100], color="#e5e5e5", ls=":", lw=1.0, zorder=1)
    ax.text(2032.15, 36.2, "2032: 80% AI permits", color="#737373", fontsize=8.2, va="bottom")

    yrs_s = np.arange(2025, 2041)
    nonhum_s = 100.0 - np.interp(yrs_s, [2025, 2029, 2035, 2040], [54.4, 51.2, 45.5, 42.8])
    yr_hrw, val_hrw = hum["plan_a_row"]
    yr_hus, val_hus = hum["plan_a_us"]
    yr_hd, val_hd = hum["default_world_us"]
    m_d = yr_hd <= 2032

    ax.plot(yrs_s, nonhum_s, color=C_GREY, lw=1.8, ls="--", zorder=3)
    ax.scatter([2040], [nonhum_s[-1]], color=C_GREY, s=22, zorder=4)
    ax.text(2040.35, nonhum_s[-1], f"Plan S (Pause): US · {nonhum_s[-1]:.0f}%", color=C_GREY, fontsize=9.3, va="center")

    nonhum_rw = 100.0 - val_hrw
    ax.plot(yr_hrw, nonhum_rw, color=C_ROW, lw=2.8, zorder=5)
    ax.scatter([2040], [nonhum_rw[-1]], color=C_ROW, s=28, zorder=7)
    ax.text(2040.35, nonhum_rw[-1] + 2.2, f"Plan A: Non-US · {nonhum_rw[-1]:.0f}%",
            color=C_ROW, fontsize=9.4, fontweight="bold", va="center")

    nonhum_us = 100.0 - val_hus
    ax.plot(yr_hus, nonhum_us, color=C_PLANA, lw=3.4, zorder=4)
    ax.scatter([2040], [nonhum_us[-1]], color=C_PLANA, s=28, zorder=6)
    ax.text(2040.35, nonhum_us[-1] - 2.6, f"Plan A: US · {nonhum_us[-1]:.0f}%", color=C_PLANA, fontsize=9.4, fontweight="bold", va="center")

    nonhum_d = 100.0 - val_hd[m_d]
    ax.plot(yr_hd[m_d], nonhum_d, color=C_RACE, lw=1.9, zorder=7)
    ax.scatter([2032], [nonhum_d[-1]], facecolor="#ffffff", edgecolor=C_RACE, s=48, lw=2.0, zorder=8)
    ax.annotate(
        "Plan D (Race): US · 100%\n(ends 2032)",
        xy=(2031.85, 98.8),
        xytext=(2028.7, 83.5),
        color="#b45309",
        fontsize=9.3,
        fontweight="bold",
        ha="center",
        va="center",
        arrowprops={"arrowstyle": "->", "color": C_RACE, "lw": 1.3, "connectionstyle": "arc3,rad=-0.14"},
    )

    ax.set_xlim(2024.7, 2046.8)
    ax.set_ylim(34, 105)
    ax.set_xticks([2025, 2028, 2031, 2034, 2037, 2040])
    ax.set_yticks([40, 60, 80, 100])
    ax.set_yticklabels(["40%", "60%", "80%", "100%"])
    ax.spines["left"].set_bounds(40, 100)
    ax.spines["bottom"].set_bounds(2025, 2040)

    ax.set_ylabel("Non-human GDP share (%, up = worse)", fontsize=10.0, color="#222222", labelpad=8)
    ax.set_xlabel("Year", fontsize=10.0, color="#222222", labelpad=6, x=(2032.5 - 2024.7) / (2046.8 - 2024.7))
    ax.set_title("2. Lost human economic power (Non-labor GDP, Ross 2001)", loc="left", fontsize=12.0, fontweight="bold", color="#111111", pad=12)

    fig.subplots_adjust(left=0.09, right=0.98, top=0.88, bottom=0.13)
    _save_with_thumb(fig, out_png, thumb_png)


def _gdp_split_bars(econ: dict) -> list[dict]:
    """Compute exact 3-bucket income split (Earned wages + State/aid handouts + Private AI/capital = 100%).

    For Plan A: Non-US (services), external US+China foreign aid comes from outside RoW GDP, so we
    divide by (RoW GDP + external aid) rather than subtracting external aid from domestic capital.
    """
    def row(sc: str, yr: int) -> dict:
        return next(r for r in econ[sc]["rows"] if r["year"] == yr)

    specs = [
        ("other", "US today (2025)", "plan_a_us", 2025, "none"),
        ("plan_s", "Plan S (Pause): US (2040)", "plan_a_us", 2025, "plan_s"),
        ("us_plan_a", "Plan A: US (2035 peak)", "plan_a_us", 2035, "ubi"),
        ("us_plan_a", "Plan A: US (2040)", "plan_a_us", 2040, "ubi"),
        ("non_us_services", "Plan A: Non-US services (2040)", "plan_a_row", 2040, "aid"),
        ("non_us_resources", "Plan A: Non-US resources (2040)", "plan_a_row", 2040, "res"),
        ("us_no_div", "Plan A: US no dividend (2040)", "plan_a_us", 2040, "none"),
        ("us_race", "Plan D (Race): US (2032)", "default_world_us", 2032, "none"),
    ]
    out = []
    for sid, label, sc, yr, mode in specs:
        r = row(sc, yr)
        if mode == "plan_s":
            wages, handouts, private = 42.8, 0.0, 57.2
        else:
            hum_frac = float(r["human_cog_share"]) + float(r["human_phys_share"])
            Y = float(r["Y"])
            if mode == "aid":
                aid_in = float(r["foreign_aid_in_us"]) + float(r["foreign_aid_in_china"])
                denom = Y + aid_in
                wages = 100.0 * (hum_frac * Y) / denom
                handouts = 100.0 * aid_in / denom
                private = 100.0 * ((1.0 - hum_frac) * Y) / denom
            elif mode == "ubi":
                wages = 100.0 * hum_frac
                handouts = 100.0 * (float(r["ubi_per_person"]) * float(r["WorkingAgePop"])) / Y
                private = max(0.0, 100.0 - wages - handouts)
            elif mode == "res":
                wages = 100.0 * hum_frac
                handouts = 15.0
                private = max(0.0, 100.0 - wages - handouts)
            else:
                wages = 100.0 * hum_frac
                handouts = 0.0
                private = 100.0 - wages
        out.append({
            "id": sid,
            "label": label,
            "wages": round(wages, 1),
            "handouts": round(handouts, 1),
            "private": round(private, 1),
        })
    return out


def _gdp_timeline_panels(econ: dict) -> list[dict]:
    """Yearly 2025-2040 3-bucket output split for Plan A: US, Plan A: Non-US (services), and Plan D (Race): US."""
    specs = [
        ("us_plan_a", "Plan A: US (dividends)", "plan_a_us", "ubi", 2040),
        ("non_us_services", "Plan A: Non-US (services)", "plan_a_row", "aid", 2040),
        ("us_race", "Plan D (Race): US", "default_world_us", "none", 2032),
    ]
    panels = []
    for sid, title, sc_key, mode, max_yr in specs:
        yrs, wages, handouts, private = [], [], [], []
        for r in econ[sc_key]["rows"]:
            yr = int(r["year"])
            if 2025 <= yr <= max_yr:
                hum = float(r["human_cog_share"]) + float(r["human_phys_share"])
                Y = float(r["Y"])
                if mode == "ubi":
                    w = 100.0 * hum
                    h = 100.0 * (float(r.get("ubi_per_person") or 0.0) * float(r["WorkingAgePop"])) / Y
                    p = max(0.0, 100.0 - w - h)
                elif mode == "aid":
                    aid_in = float(r["foreign_aid_in_us"]) + float(r["foreign_aid_in_china"])
                    denom = Y + aid_in
                    w = 100.0 * (hum * Y) / denom
                    h = 100.0 * aid_in / denom
                    p = 100.0 * ((1.0 - hum) * Y) / denom
                else:
                    w = 100.0 * hum
                    h = 0.0
                    p = 100.0 - w
                yrs.append(yr)
                wages.append(round(w, 1))
                handouts.append(round(h, 1))
                private.append(round(p, 1))
        panels.append({
            "id": sid,
            "title": title,
            "years": yrs,
            "wages": wages,
            "handouts": handouts,
            "private": private,
        })
    return panels


def make_state_dep_figure(
    econ: dict,
    out_png: Path,
    thumb_png: Path,
) -> None:
    """Model 3 detail: 3-panel 2025-2040 stacked-area timeline with direct labels (no redundant legend)."""
    panels = _gdp_timeline_panels(econ)
    fig, axes = plt.subplots(1, 3, figsize=(10.8, 3.85), dpi=200, sharey=True)
    fig.patch.set_facecolor("#ffffff")

    # Distinct neutral/earth bucket palette (never reuses scenario line colors)
    colors = ["#1e293b", "#b8654b", "#64748b"]

    for idx, (ax, pan) in enumerate(zip(axes, panels, strict=True)):
        yrs = np.array(pan["years"])
        ax.stackplot(
            yrs,
            np.array(pan["wages"]),
            np.array(pan["handouts"]),
            np.array(pan["private"]),
            colors=colors,
            alpha=0.95,
        )
        ax.set_title(pan["title"], loc="left", fontsize=10.2, fontweight="bold", color="#14202e", pad=8)
        ax.set_xlim(2025, 2040)
        ax.set_ylim(0, 100)
        ax.set_xticks([2025, 2030, 2035, 2040])
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        if idx == 0:
            ax.set_ylabel("Share of output (%)", fontsize=9.5, color="#222222")
            ax.set_yticks([0, 25, 50, 75, 100])
            ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
            ax.text(2028.8, 24, "Earned wages\n54% → 5%", color="#ffffff", fontsize=8.2, fontweight="bold", ha="center", va="center")
            ax.text(2028.8, 77, "Private AI & capital\n46% → 53%", color="#ffffff", fontsize=8.0, fontweight="bold", ha="center", va="center")
            ax.text(2035.8, 52, "State handouts\n90% (2036)\n→ 42% (2040)", color="#ffffff", fontsize=8.0, fontweight="bold", ha="center", va="center")
        elif idx == 1:
            ax.text(2028.8, 26, "Earned wages\n60% → 3%", color="#ffffff", fontsize=8.2, fontweight="bold", ha="center", va="center")
            ax.text(2035.4, 68, "Private AI & capital\n40% → 79%", color="#ffffff", fontsize=8.1, fontweight="bold", ha="center", va="center")
            ax.text(2037.6, 13, "Aid 18%\n(2040)", color="#ffffff", fontsize=7.8, fontweight="bold", ha="center", va="center")
        else:
            ax.text(2028.3, 24, "Wages\n54% → 0%", color="#ffffff", fontsize=7.9, fontweight="bold", ha="center", va="center")
            ax.text(2028.3, 77, "Private AI\n46% → 100%", color="#ffffff", fontsize=7.9, fontweight="bold", ha="center", va="center")
            ax.axvline(2032, color="#737373", ls=":", lw=1.3)
            ax.text(2032.45, 52, "Model ends 2032\n(0% wages,\n100% private AI)", color="#555555", fontsize=8.2, va="center")

    fig.suptitle("3. Earned wages vanish as state handouts or private AI take over (2025–2040)", x=0.068, y=0.955, ha="left", fontsize=11.4, fontweight="bold", color="#111111")
    fig.subplots_adjust(left=0.068, right=0.965, top=0.80, bottom=0.14, wspace=0.18)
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
            # Where the line leaves the 0-6.6x chart, or the year the model's wage input hits zero.
            "cap": _cap_label(runs_exact, sens, key) if c.max() > 6.6 or len(yrs) < 16 else None,
        }

    yr_pa, loss_pa = _cog_loss_series(econ, "plan_a_us", 2040)
    yr_rw, loss_rw = _cog_loss_series(econ, "plan_a_row", 2040)
    yr_d, loss_d = _cog_loss_series(econ, "default_world_us", 2031)
    yrs_s = np.arange(2025, 2041)
    loss_s = np.interp(yrs_s, [2025, 2029, 2040], [0.0, 22.5, 22.5])
    nonhum_s = 100.0 - np.interp(yrs_s, [2025, 2029, 2035, 2040], [54.4, 51.2, 45.5, 42.8])

    yr_hus, val_hus = hum["plan_a_us"]
    yr_hrw, val_hrw = hum["plan_a_row"]
    yr_hd, val_hd = hum["default_world_us"]
    m_d = yr_hd <= 2032
    gdp_split = _gdp_split_bars(econ)

    # Interactive table rows (every scenario with numeric columns for clean client-side sorting)
    by_key = {s.key: s for s in scenarios}
    def val_at(run: dict | None, yr: int) -> float | None:
        if run is None:
            return None
        idx = int(np.where(run["year"] == yr)[0][0])
        return round(float(run["psi"][idx]), 1)

    table_specs = [
        ("plan_d_race_us", "us_race", "Plan D (Race): US", 97, 100.0),
        ("plan_a_us_no_reform", "us_no_div", "Plan A: US (no dividend)", 61, round(100.0 - float(val_hus[-1]), 1)),
        ("plan_a_row_aid_only", "non_us_services", "Plan A: Non-US (services)", 91, round(100.0 - float(val_hrw[-1]), 1)),
        ("plan_a_resource_exporter", "non_us_resources", "Plan A: Non-US (resources)", 91, round(100.0 - float(val_hrw[-1]), 1)),
        ("plan_a_us_total", "us_plan_a", "Plan A: US", 61, round(100.0 - float(val_hus[-1]), 1)),
        ("plan_a_us_wage_only", "us_plan_a", "Plan A: US (earned wages only)", 61, round(100.0 - float(val_hus[-1]), 1)),
        ("plan_a_row_full_treaty", "non_us_services", "Plan A: Non-US (full domestic permit UBI)", 91, round(100.0 - float(val_hrw[-1]), 1)),
        ("plan_b_sabotage_us", "other", "Plan B (Sabotage): US (prose prior)", None, None),
        ("plan_s_shutdown_us", "plan_s", "Plan S (Pause): US (prose prior)", 22, 57.2),
        ("baseline_no_ai", "plan_s", "No-AI trend: US (control)", None, 57.2),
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
                "psi_wage_share": val_at(sens[key]["wage_share"], yr),
                "cog_peak_loss": cog_pk,
                "nonhuman_gdp_pct": nonhum_end,
                "note": sc.assumption_note,
            }
        )

    payload = {
        "scenarios": [
            {"id": "all", "label": "All paths", "color": "#14202e"},
            {"id": "us_race", "label": "Plan D (Race): US", "color": C_RACE},
            {"id": "us_no_div", "label": "Plan A: US (no dividend)", "color": C_NORF},
            {"id": "non_us_services", "label": "Plan A: Non-US (services)", "color": C_ROW},
            {"id": "non_us_resources", "label": "Plan A: Non-US (resources)", "color": C_AUS},
            {"id": "us_plan_a", "label": "Plan A: US", "color": C_PLANA},
            {"id": "plan_s", "label": "Plan S (Pause): US", "color": C_GREY},
        ],
        "benchmarks": {
            "us_era_psi_x2025": {str(k): round(v, 4) for k, v in us_era_x.items()},
            "us_1970s_glut_loss_pct": US_1970S_GLUT_LOSS_PCT,
            "us_parity_loss_pct": round(us_parity_loss, 2),
            "ilo_nonhuman_gdp": list(ILO_NONHUMAN_GDP_BENCHMARKS),
        },
        "turchin": [
            pack_psi("plan_a_us_no_reform", "us_no_div", "Plan A: US (no dividend)", C_NORF),
            pack_psi("plan_a_row_aid_only", "non_us_services", "Plan A: Non-US (services)", C_ROW),
            pack_psi("plan_d_race_us", "us_race", "Plan D (Race): US", C_RACE),
            pack_psi("plan_s_shutdown_us", "plan_s", "Plan S (Pause): US", C_GREY, "dash"),
            pack_psi("plan_a_resource_exporter", "non_us_resources", "Plan A: Non-US (resources)", C_AUS, "dash"),
            pack_psi("plan_a_us_total", "us_plan_a", "Plan A: US", C_PLANA),
        ],
        "turchin_separated": [
            {
                "id": sid,
                "name": name,
                "color": color,
                "dash": dash,
                "changed": sname is not None,
                "years": [int(y) for y in _ratio_from_run(runs_exact[key]["central"] if sname is None else sens[key][sname])[0]],
                "central": [round(float(v), 4) for v in _ratio_from_run(runs_exact[key]["central"] if sname is None else sens[key][sname])[1]],
                "orig": [round(float(v), 4) for v in _ratio_from_run(runs_exact[key]["central"])[1]],
                "orig_2040": round(float(_ratio_from_run(runs_exact[key]["central"])[1][-1]), 2),
                "sep_2040": round(float(_ratio_from_run(runs_exact[key]["central"] if sname is None else sens[key][sname])[1][-1]), 2),
            }
            for key, sname, sid, name, color, dash in [
                ("plan_a_us_no_reform", None, "us_no_div", "Plan A: US (no dividend)", C_NORF, "solid"),
                ("plan_a_row_aid_only", "separated_elite", "non_us_services", "Plan A: Non-US (services)", C_ROW, "solid"),
                ("plan_d_race_us", None, "us_race", "Plan D (Race): US", C_RACE, "solid"),
                ("plan_s_shutdown_us", None, "plan_s", "Plan S (Pause): US", C_GREY, "dash"),
                ("plan_a_resource_exporter", "separated_elite", "non_us_resources", "Plan A: Non-US (resources)", C_AUS, "dash"),
                ("plan_a_us_total", "separated_elite", "us_plan_a", "Plan A: US", C_PLANA, "solid"),
            ]
        ],
        "campante_chor": [
            {"id": "us_race", "name": "Plan D (Race): US", "color": C_RACE, "dash": "solid", "years": [int(y) for y in yr_d], "loss_pct": [round(float(v), 2) for v in loss_d]},
            {"id": "non_us_services", "name": "Plan A: Non-US (services)", "color": C_ROW, "dash": "solid", "years": [int(y) for y in yr_rw], "loss_pct": [round(float(v), 2) for v in loss_rw]},
            {"id": "non_us_resources", "name": "Plan A: Non-US (resources)", "color": C_AUS, "dash": "dash", "years": [int(y) for y in yr_rw], "loss_pct": [round(float(v), 2) for v in loss_rw]},
            {"id": "us_plan_a", "name": "Plan A: US", "color": C_PLANA, "dash": "solid", "years": [int(y) for y in yr_pa], "loss_pct": [round(float(v), 2) for v in loss_pa]},
            {"id": "us_no_div", "name": "Plan A: US (no dividend)", "color": C_NORF, "dash": "dot", "years": [int(y) for y in yr_pa], "loss_pct": [round(float(v), 2) for v in loss_pa]},
            {"id": "plan_s", "name": "Plan S (Pause): US", "color": C_GREY, "dash": "dash", "years": [int(y) for y in yrs_s], "loss_pct": [round(float(v), 2) for v in loss_s]},
        ],
        "rentier": [
            {"id": "us_race", "name": "Plan D (Race): US", "color": C_RACE, "dash": "solid", "years": [int(y) for y in yr_hd[m_d]], "nonhuman_pct": [round(float(100.0 - v), 2) for v in val_hd[m_d]]},
            {"id": "us_plan_a", "name": "Plan A: US", "color": C_PLANA, "dash": "solid", "years": [int(y) for y in yr_hus], "nonhuman_pct": [round(float(100.0 - v), 2) for v in val_hus]},
            {"id": "us_no_div", "name": "Plan A: US (no dividend)", "color": C_NORF, "dash": "dot", "years": [int(y) for y in yr_hus], "nonhuman_pct": [round(float(100.0 - v), 2) for v in val_hus]},
            {"id": "non_us_services", "name": "Plan A: Non-US (services)", "color": C_ROW, "dash": "solid", "years": [int(y) for y in yr_hrw], "nonhuman_pct": [round(float(100.0 - v), 2) for v in val_hrw]},
            {"id": "non_us_resources", "name": "Plan A: Non-US (resources)", "color": C_AUS, "dash": "dash", "years": [int(y) for y in yr_hrw], "nonhuman_pct": [round(float(100.0 - v), 2) for v in val_hrw]},
            {"id": "plan_s", "name": "Plan S (Pause): US", "color": C_GREY, "dash": "dash", "years": [int(y) for y in yrs_s], "nonhuman_pct": [round(float(v), 2) for v in nonhum_s]},
        ],
        "gdp_split": gdp_split,
        "gdp_timeline": _gdp_timeline_panels(econ),
        "table_rows": table_rows,
    }

    payload["overview_limits"] = [
        _overview_limits(1.0, 6.6), _overview_limits(0, 105), _overview_limits(100 - val_hus[0], 105),
    ]
    for model, metric in [("campante_chor", "loss_pct"), ("rentier", "nonhuman_pct")]:
        for series in payload[model]:
            low, high = _timing_range(np.array(series[metric]))
            series.update(low=low.tolist(), high=high.tolist())

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_json}")


CONTROLLERS = {
    # Short paraphrases of the authors' "Distribution of power" rationale (plans_comparison.xlsx).
    "a": ("Plan A: deal", "Many companies in many countries"),
    "b": ("Plan B: sabotage", "One US project, nationalised or picked by the government"),
    "cplus": ("Plan C+: regulation", "A few US companies under domestic regulation"),
    "c": ("Plan C: slowdown", "A few companies; the leader pauses briefly"),
    "d": ("Plan D: race", "One company far ahead"),
}


def write_plan_risks(csv_path: Path, out_md: Path) -> None:
    """Markdown table of the authors' own P(doom) and power-concentration estimates."""
    pct = lambda v: "not stated" if v == "" else f"{100 * float(v):.0f}%".replace(".0%", "%")
    with csv_path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    lines = [
        "| Plan | Who controls the strongest AI | P(doom): AI takeover | P(Orwell, US): extreme power concentration | Power spread (1-5, US) |",
        "|:--|:--|--:|--:|--:|",
    ]
    for r in rows:
        name, who = CONTROLLERS[r["plan"]]
        cop = "" if r["p_extreme_cop"] == "" else f"{100 * float(r['p_extreme_cop']):.1f}%".replace(".0%", "%")
        mis = pct(r["p_misaligned"])
        cop_s = cop or "not stated"
        if r["plan"] == "b":
            name, mis, cop_s = f"**{name}**", f"**{mis}**", f"**{cop_s}**"
        lines.append(f"| {name} | {who} | {mis} | {cop_s} | {r['power_score']} |")
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out_md}")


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
    make_turchin_separated_figure(
        runs_exact,
        sens,
        us_era_x,
        args.fig_dir / "turchin_separated.png",
        args.thumb_dir / "turchin_separated.thumb.png",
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
    write_plan_risks(ROOT / "data" / "processed" / "plan_risks.csv", args.chart_json.parent / "plan_risks.md")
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

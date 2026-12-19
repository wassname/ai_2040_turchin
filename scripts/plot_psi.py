"""Generate three standalone, matching Tufte figures from the AI 2040 / Turchin pipeline.

Figure 1 (docs/figures/psi_instability.png):
  Modeled political instability (Turchin PSI relative to each region's 2025 baseline, log scale),
  with full assumption ranges (fixed $37T real debt to deficit-spiral and per-worker wage priors).

Figure 2 (docs/figures/cognitive_premium.png):
  Educated cognitive-to-physical wage ratio (wc / wp) directly from ai-2040.com/econ-explorer,
  testing Campante & Chor's (2012, 2014) collapsing returns-to-education mechanism with zero debt priors.

Figure 3 (docs/figures/citizen_leverage.png):
  Citizen economic leverage (human earned wage share of GDP, %) from ai-2040.com/econ-explorer,
  plus US federal permit-revenue shift from AI 2040 p. 18 (Ross / Selectorate rentier-state metric).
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

from ai_2040_turchin.scenarios import build_scenarios, evaluate_all, evaluate_structural_sensitivities
from ai_2040_turchin.turchin import load_turchin_historical

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RAW_XLSX = ROOT / "data" / "raw" / "turchin2020" / "PSImodel2020.xlsx"
DEFAULT_INTERIM_ECON = ROOT / "data" / "interim" / "econ_explorer_outputs.json"
DEFAULT_ECON_CSV = ROOT / "data" / "processed" / "econ_explorer_series.csv"
DEFAULT_FIG_DIR = ROOT / "docs" / "figures"
DEFAULT_THUMB_DIR = ROOT / "outputs"

# Shared colourblind-safe palette consistent across both standalone figures
C_NORF = "#b91c1c"   # crimson: US no dividend
C_ROW = "#7c3aed"    # purple: Non-hub countries (foreign aid only)
C_RACE = "#d97706"   # amber: US Race / Default World
C_PLANA = "#1d4ed8"  # blue: US Plan A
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
    us_2020_x: float,
    out_png: Path,
    thumb_png: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(10.2, 5.6), dpi=200)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color="#f0f0f0", linewidth=0.7, zorder=0)

    # Reference baselines and 2032 inflection line
    ax.axhline(1.0, color="#cccccc", linestyle="-", linewidth=0.9, zorder=1)
    ax.axhline(us_2020_x, color="#d4d4d4", linestyle=":", linewidth=1.1, zorder=1)
    ax.text(2025.15, us_2020_x * 0.86, "US 2020 crisis level (0.67x)", color="#666666", fontsize=9.0, va="top")
    ax.plot([2032, 2032], [0.05, 30], color="#e5e5e5", linestyle=":", linewidth=1.1, zorder=1)
    ax.text(2032.15, 29.0, "2032: AI permits start\n(Race breaks model)", color="#777777", fontsize=8.6, va="top", ha="left")

    # 1. Grey control: No-AI fitted trend / Plan S pause
    y_b, c_b, _, _ = _full_range_ratio(runs_exact, sens, "baseline_no_ai")
    ax.plot(y_b, c_b, color=C_GREY, lw=1.8, ls="--", zorder=3)
    ax.scatter([y_b[-1]], [c_b[-1]], color=C_GREY, s=22, zorder=4)
    ax.text(2035.35, c_b[-1], f"No-AI trend / Plan S pause ({c_b[-1]:.1f}x)", color="#555555", fontsize=9.8, va="center")

    # 2. US without permit dividend (full range: $37T real debt -> deficit spiral)
    y_nr, c_nr, lo_nr, hi_nr = _full_range_ratio(runs_exact, sens, "plan_a_us_no_reform")
    ax.fill_between(y_nr, lo_nr, hi_nr, color=C_NORF, alpha=0.11, lw=0, zorder=2)
    ax.plot(y_nr, c_nr, color=C_NORF, lw=2.5, zorder=5)
    ax.scatter([y_nr[-1]], [c_nr[-1]], color=C_NORF, s=28, zorder=6)
    ax.text(
        2035.35,
        c_nr[-1],
        f"US without dividend ({c_nr[-1]:.0f}x)\nrange {lo_nr[-1]:.1f}x–{hi_nr[-1]:.0f}x across debt priors",
        color="#991b1b",
        fontsize=10.0,
        fontweight="bold",
        va="center",
    )

    # 3. Non-datacenter Rest of World (foreign aid only)
    y_rw, c_rw, lo_rw, hi_rw = _full_range_ratio(runs_exact, sens, "plan_a_row_aid_only")
    ax.fill_between(y_rw, lo_rw, hi_rw, color=C_ROW, alpha=0.14, lw=0, zorder=3)
    ax.plot(y_rw, c_rw, color=C_ROW, lw=2.6, zorder=5)
    ax.scatter([y_rw[-1]], [c_rw[-1]], color=C_ROW, s=28, zorder=6)
    ax.text(
        2035.35,
        c_rw[-1] * 1.04,
        f"Non-hub countries ({c_rw[-1]:.1f}x)\nforeign aid only (range {lo_rw[-1]:.1f}x–{hi_rw[-1]:.1f}x)",
        color="#5b21b6",
        fontsize=10.0,
        fontweight="bold",
        va="center",
    )

    # 4. US Race / Default World (breaks domain in 2032)
    y_d, c_d, lo_d, hi_d = _full_range_ratio(runs_exact, sens, "plan_d_race_us")
    ax.fill_between(y_d, lo_d, hi_d, color=C_RACE, alpha=0.15, lw=0, zorder=3)
    ax.plot(y_d, c_d, color=C_RACE, lw=2.5, zorder=5)
    ax.scatter([y_d[-1]], [c_d[-1]], facecolor="#ffffff", edgecolor=C_RACE, s=50, lw=2.1, zorder=6)
    ax.annotate(
        f"US Race / Default World\n({c_d[-1]:.1f}x in 2031; model breaks in 2032)",
        xy=(y_d[-1] - 0.1, c_d[-1] * 1.06),
        xytext=(2029.1, 14.5),
        color="#b45309",
        fontsize=9.8,
        fontweight="bold",
        ha="center",
        va="center",
        arrowprops={"arrowstyle": "->", "color": C_RACE, "lw": 1.4, "connectionstyle": "arc3,rad=-0.12"},
    )

    # 5. US Plan A + Citizen's Dividend (0.05x to 1.3x across debt assumptions)
    y_pa, c_pa, lo_pa, hi_pa = _full_range_ratio(runs_exact, sens, "plan_a_us_total")
    ax.fill_between(y_pa, lo_pa, hi_pa, color=C_PLANA, alpha=0.16, lw=0, zorder=3)
    ax.plot(y_pa, c_pa, color=C_PLANA, lw=2.7, zorder=5)
    ax.scatter([y_pa[-1]], [c_pa[-1]], color=C_PLANA, s=28, zorder=6)
    ax.text(
        2035.35,
        c_pa[-1] * 1.05,
        f"US Plan A + Dividend ({c_pa[-1]:.2f}x)\nrange {lo_pa[-1]:.2f}x–{hi_pa[-1]:.1f}x (needs debt drop)",
        color="#1e3a8a",
        fontsize=10.0,
        fontweight="bold",
        va="center",
    )

    ax.set_yscale("log")
    ax.set_xlim(2024.7, 2042.2)
    ax.set_ylim(0.04, 42.0)
    ax.set_xticks([2025, 2027, 2029, 2031, 2033, 2035])
    ax.set_yticks([0.1, 0.5, 1, 5, 20])
    ax.set_yticklabels(["0.1x", "0.5x", "1x", "5x", "20x"])
    ax.minorticks_off()
    ax.spines["left"].set_bounds(0.05, 30)
    ax.spines["bottom"].set_bounds(2025, 2035)

    ax.set_ylabel("Modeled instability (multiple of 2025 PSI, log)", fontsize=10.8, color="#222222", labelpad=8)
    ax.set_xlabel("Year", fontsize=10.5, color="#222222", labelpad=6, x=(2030 - 2024.7) / (2042.2 - 2024.7))

    fig.suptitle(
        "AI displacement raises Turchin instability in non-hub countries and unmanaged US paths",
        x=0.09,
        y=0.955,
        ha="left",
        fontsize=12.4,
        fontweight="bold",
        color="#111111",
    )
    ax.set_title(
        "Turchin instability score vs 2025 (shaded bands show debt assumptions)",
        loc="left",
        fontsize=9.6,
        color="#555555",
        pad=10,
    )

    fig.subplots_adjust(left=0.09, right=0.985, top=0.84, bottom=0.12)
    _save_with_thumb(fig, out_png, thumb_png)


def make_leverage_figure(
    hum: dict[str, tuple[np.ndarray, np.ndarray]],
    out_png: Path,
    thumb_png: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(10.2, 5.6), dpi=200)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color="#f0f0f0", linewidth=0.7, zorder=0)

    # 1. Plan S 2029 pause / No-AI baseline
    yrs_s = np.arange(2025, 2036)
    hum_s = np.interp(yrs_s, [2025, 2029, 2035], [54.4, 51.2, 45.5])
    ax.plot(yrs_s, hum_s, color=C_GREY, lw=1.9, ls="--", zorder=3)
    ax.scatter([2035], [hum_s[-1]], color=C_GREY, s=22, zorder=4)
    ax.text(
        2035.35,
        hum_s[-1],
        "No-AI trend / Plan S 2029 pause (~46%)\ncitizens stay the main tax base",
        color="#555555",
        fontsize=9.8,
        va="center",
    )

    # 2. Non-hub countries (Rest of World human earned wage share)
    yr_hrw, val_hrw = hum["plan_a_row"]
    ax.plot(yr_hrw, val_hrw, color=C_ROW, lw=2.6, zorder=5)
    ax.scatter([yr_hrw[-1]], [val_hrw[-1]], color=C_ROW, s=28, zorder=6)
    ax.text(
        2035.35,
        val_hrw[-1],
        f"Non-hub countries ({val_hrw[-1]:.0f}% in 2035)\nfalls to 4% by 2037 without compute hubs",
        color="#5b21b6",
        fontsize=10.0,
        fontweight="bold",
        va="center",
    )

    # 3. US Plan A (earned wage share collapses even with Citizen's Dividend!)
    yr_hus, val_hus = hum["plan_a_us"]
    ax.plot(yr_hus, val_hus, color=C_PLANA, lw=2.7, zorder=5)
    ax.scatter([yr_hus[-1]], [val_hus[-1]], color=C_PLANA, s=28, zorder=6)
    ax.text(
        2035.35,
        val_hus[-1] + 0.5,
        f"US Plan A ({val_hus[-1]:.1f}%, with or without dividend)\n91% of wages + dividend is state transfer",
        color="#1e3a8a",
        fontsize=10.0,
        fontweight="bold",
        va="center",
    )

    # 4. US Race / Default World (stops cleanly at 2032 open circle)
    yr_hd, val_hd = hum["default_world_us"]
    m_d = yr_hd <= 2032
    ax.plot(yr_hd[m_d], val_hd[m_d], color=C_RACE, lw=2.5, zorder=5)
    ax.scatter([2032], [val_hd[yr_hd == 2032][0]], facecolor="#ffffff", edgecolor=C_RACE, s=50, lw=2.1, zorder=6)
    ax.annotate(
        "US Race / Default World\n(collapses to 0.01% in 2032)",
        xy=(2031.9, 1.5),
        xytext=(2027.7, 17.5),
        color="#b45309",
        fontsize=9.8,
        fontweight="bold",
        ha="center",
        va="center",
        arrowprops={"arrowstyle": "->", "color": C_RACE, "lw": 1.4, "connectionstyle": "arc3,rad=0.14"},
    )

    # Subtle marker of AI 2040 p. 18 rentier transition (US federal revenue: 87% income tax 2030 -> ~100% permits 2034)
    ax.axvline(2032, color="#e5e5e5", linestyle=":", linewidth=1.1, zorder=1)
    ax.text(
        2032.15,
        59.5,
        "2032: US federal revenue crosses\n80% compute/robot permits (~100% by 2034)",
        color="#666666",
        fontsize=8.8,
        va="top",
        ha="left",
    )

    ax.set_xlim(2024.7, 2042.2)
    ax.set_ylim(-2.5, 65)
    ax.set_xticks([2025, 2027, 2029, 2031, 2033, 2035])
    ax.set_yticks([0, 20, 40, 60])
    ax.set_yticklabels(["0%", "20%", "40%", "60%"])
    ax.spines["left"].set_bounds(0, 60)
    ax.spines["bottom"].set_bounds(2025, 2035)

    ax.set_ylabel("Human earned wage share of GDP (%)", fontsize=10.8, color="#222222", labelpad=8)
    ax.set_xlabel("Year", fontsize=10.5, color="#222222", labelpad=6, x=(2030 - 2024.7) / (2042.2 - 2024.7))

    fig.suptitle(
        "Even under Plan A, citizens shift from tax contributors to state-transfer dependents",
        x=0.09,
        y=0.955,
        ha="left",
        fontsize=12.4,
        fontweight="bold",
        color="#111111",
    )
    ax.set_title(
        "Share of GDP earned by human workers (AI 2040)",
        loc="left",
        fontsize=9.6,
        color="#555555",
        pad=10,
    )

    fig.subplots_adjust(left=0.09, right=0.985, top=0.84, bottom=0.12)
    _save_with_thumb(fig, out_png, thumb_png)


def make_cognitive_premium_figure(
    interim_econ: Path,
    out_png: Path,
    thumb_png: Path,
) -> None:
    econ = json.loads(interim_econ.read_text(encoding="utf-8"))

    def series_ratio(key: str, max_yr: int = 2035) -> tuple[np.ndarray, np.ndarray]:
        yrs, rats = [], []
        for r in econ[key]["rows"]:
            yr = int(r["year"])
            if 2025 <= yr <= max_yr:
                wc = float(r.get("wc") or 0.0)
                wp = float(r.get("wp") or 1.0)
                yrs.append(yr)
                rats.append(wc / wp)
        return np.array(yrs), np.array(rats)

    fig, ax = plt.subplots(figsize=(10.2, 5.6), dpi=200)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color="#f0f0f0", linewidth=0.7, zorder=0)

    # Horizontal parity reference: cognitive wage = physical wage (1.0x)
    ax.axhline(1.0, color="#cccccc", linestyle=":", linewidth=1.1, zorder=1)
    ax.text(2025.15, 0.92, "1.0x breaking point:\neducated = manual pay", color="#666666", fontsize=9.0, va="top")

    # 1. Grey control: No-AI trend / Plan S 2029 pause (stays near pre-AI ~1.8x -> ~1.4x)
    yrs_s = np.arange(2025, 2036)
    rat_s = np.interp(yrs_s, [2025, 2029, 2035], [1.81, 1.40, 1.40])
    ax.plot(yrs_s, rat_s, color=C_GREY, lw=1.9, ls="--", zorder=3)
    ax.scatter([2035], [rat_s[-1]], color=C_GREY, s=22, zorder=4)
    ax.text(
        2035.35,
        rat_s[-1],
        "Plan S 2029 pause (~1.4x)\neducated wage premium survives",
        color="#555555",
        fontsize=9.8,
        va="center",
    )

    # 2. US Plan A (inverts to 0.71x in 2032, ends 0.88x in 2035)
    yr_pa, rat_pa = series_ratio("plan_a_us", 2035)
    ax.plot(yr_pa, rat_pa, color=C_PLANA, lw=2.7, zorder=5)
    ax.scatter([2035], [rat_pa[-1]], color=C_PLANA, s=28, zorder=6)
    ax.scatter([2032], [rat_pa[yr_pa == 2032][0]], color=C_PLANA, s=20, zorder=6)
    ax.text(
        2035.35,
        rat_pa[-1],
        "US Plan A (0.88x in 2035)\ninverts to 0.71x in 2032",
        color="#1e3a8a",
        fontsize=10.0,
        fontweight="bold",
        va="center",
    )

    # 3. Rest of World / Non-hub countries (Plan A: drops 1.04x -> 0.09x by 2035)
    yr_rw, rat_rw = series_ratio("plan_a_row", 2035)
    ax.plot(yr_rw, rat_rw, color=C_ROW, lw=2.6, zorder=5)
    ax.scatter([2035], [rat_rw[-1]], color=C_ROW, s=28, zorder=6)
    ax.text(
        2035.35,
        rat_rw[-1],
        "Rest of World Plan A (0.09x in 2035)\ncognitive share falls 37% to 1.8%",
        color="#5b21b6",
        fontsize=10.0,
        fontweight="bold",
        va="center",
    )

    # 4. US Race / Default World (crashes to 0.06x in 2031 before 2032 full labor collapse)
    yr_d, rat_d = series_ratio("default_world_us", 2031)
    ax.plot(yr_d, rat_d, color=C_RACE, lw=2.5, zorder=5)
    ax.scatter([2031], [rat_d[-1]], facecolor="#ffffff", edgecolor=C_RACE, s=50, lw=2.1, zorder=6)
    ax.annotate(
        "US Race / Default World\n(0.06x in 2031; physical wages\ncollapse next in 2032)",
        xy=(2030.88, 0.063),
        xytext=(2027.7, 0.22),
        color="#b45309",
        fontsize=9.6,
        fontweight="bold",
        ha="center",
        va="center",
        arrowprops={"arrowstyle": "->", "color": C_RACE, "lw": 1.4, "connectionstyle": "arc3,rad=0.16"},
    )

    ax.set_yscale("log")
    ax.set_xlim(2024.7, 2042.2)
    ax.set_ylim(0.04, 2.7)
    ax.set_xticks([2025, 2027, 2029, 2031, 2033, 2035])
    ax.set_yticks([0.05, 0.1, 0.25, 0.5, 1.0, 2.0])
    ax.set_yticklabels(["0.05x", "0.1x", "0.25x", "0.5x", "1x", "2x"])
    ax.minorticks_off()
    ax.spines["left"].set_bounds(0.05, 2.0)
    ax.spines["bottom"].set_bounds(2025, 2035)

    ax.set_ylabel("Cognitive / physical wage ratio (log scale)", fontsize=10.8, color="#222222", labelpad=8)
    ax.set_xlabel("Year", fontsize=10.5, color="#222222", labelpad=6, x=(2030 - 2024.7) / (2042.2 - 2024.7))

    fig.suptitle(
        "Educated cognitive wages fall below physical wages with zero debt assumptions",
        x=0.09,
        y=0.955,
        ha="left",
        fontsize=12.4,
        fontweight="bold",
        color="#111111",
    )
    ax.set_title(
        "Educated cognitive wage divided by physical labor wage (AI 2040)",
        loc="left",
        fontsize=9.6,
        color="#555555",
        pad=10,
    )

    fig.subplots_adjust(left=0.09, right=0.985, top=0.84, bottom=0.12)
    _save_with_thumb(fig, out_png, thumb_png)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-xlsx", type=Path, default=DEFAULT_RAW_XLSX)
    parser.add_argument("--interim-econ", type=Path, default=DEFAULT_INTERIM_ECON)
    parser.add_argument("--econ-csv", type=Path, default=DEFAULT_ECON_CSV)
    parser.add_argument("--fig-dir", type=Path, default=DEFAULT_FIG_DIR)
    parser.add_argument("--thumb-dir", type=Path, default=DEFAULT_THUMB_DIR)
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

    psi_2020_us = float(hist["psi"][-1])
    us_2025_psi = float(
        runs_exact["baseline_no_ai"]["central"]["psi"][
            runs_exact["baseline_no_ai"]["central"]["year"] == 2025
        ][0]
    )
    us_2020_x = psi_2020_us / us_2025_psi

    make_instability_figure(
        runs_exact,
        sens,
        us_2020_x,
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


if __name__ == "__main__":
    main()

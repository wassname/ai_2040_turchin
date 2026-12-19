"""Generate two-panel Tufte figure: modeled instability (Turchin PSI) vs citizen economic leverage.

Panel A (left): Modeled Political Instability (multiple of each region's 2025 PSI, log scale),
  showing central trajectories and full assumption ranges (fixed legacy real debt to deficit priors),
  including Non-datacenter Rest of World alongside US paths.
Panel B (right): Citizen Economic Leverage (human earned wage share of GDP, %), directly from
  ai-2040.com/econ-explorer, showing how fast-AI paths shift citizens from tax contributors to dependents.

Reads data/processed/econ_explorer_series.csv and outputs/psi_trajectories.csv,
and writes docs/figures/psi_ai2040.png (+ outputs/psi_ai2040.thumb.png).
"""
from __future__ import annotations

import argparse
import csv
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
DEFAULT_OUT_PNG = ROOT / "docs" / "figures" / "psi_ai2040.png"
DEFAULT_THUMB_PNG = ROOT / "outputs" / "psi_ai2040.thumb.png"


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


def make_figure(
    raw_xlsx: Path,
    interim_econ: Path,
    econ_csv: Path,
    out_png: Path,
    thumb_png: Path,
) -> None:
    hist = load_turchin_historical(raw_xlsx)
    scenarios = build_scenarios(hist, interim_econ)
    runs_exact = evaluate_all(hist, scenarios, elite_mode="exact")
    sens = evaluate_structural_sensitivities(hist, scenarios)
    hum = load_hum_share(econ_csv)

    psi_2020_us = float(hist["psi"][-1])
    us_2025_psi = float(runs_exact["baseline_no_ai"]["central"]["psi"][runs_exact["baseline_no_ai"]["central"]["year"] == 2025][0])
    us_2020_x = psi_2020_us / us_2025_psi  # 80.6 / 120.3 = 0.67x of 2025

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10.0,
            "axes.edgecolor": "#444444",
            "axes.linewidth": 0.8,
        }
    )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.7), dpi=200)
    fig.patch.set_facecolor("#ffffff")
    for ax in (ax1, ax2):
        ax.set_facecolor("#ffffff")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="y", color="#f0f0f0", linewidth=0.7, zorder=0)

    # Palette: 4 distinct series (+ grey control) shared consistently across BOTH panels
    C_NORF = "#b91c1c"  # crimson: Plan A US no dividend / deficit prior
    C_ROW = "#7c3aed"   # purple: Non-datacenter Rest of World (foreign aid only)
    C_RACE = "#d97706"  # amber: Plan D Race / Default World (US)
    C_PLANA = "#1d4ed8" # blue: Plan A US (with Citizen's Dividend)
    C_GREY = "#737373"  # grey: No-AI trend / Plan S pause

    # ============================================================
    # PANEL A: Modeled Political Instability (multiple of 2025 PSI)
    # ============================================================
    ax1.axhline(1.0, color="#cccccc", linestyle="-", linewidth=0.9, zorder=1)
    ax1.axhline(us_2020_x, color="#d4d4d4", linestyle=":", linewidth=1.0, zorder=1)
    ax1.text(2025.1, us_2020_x * 0.84, "US 2020 crisis (0.67x)", color="#666666", fontsize=8.4, va="top")

    # 1. Grey control: No-AI fitted trend / Plan S 2029 pause (2.45x vs 2.48x)
    y_b, c_b, lo_b, hi_b = _full_range_ratio(runs_exact, sens, "baseline_no_ai")
    ax1.plot(y_b, c_b, color=C_GREY, lw=1.7, ls="--", zorder=3)
    ax1.scatter([y_b[-1]], [c_b[-1]], color=C_GREY, s=20, zorder=4)
    ax1.text(2035.4, c_b[-1] * 0.96, f"No-AI / Plan S pause ({c_b[-1]:.1f}x)", color="#555555", fontsize=9.1, va="center")

    # 2. Plan A US without permit dividend (full range: $37T real debt -> deficit spiral)
    y_nr, c_nr, lo_nr, hi_nr = _full_range_ratio(runs_exact, sens, "plan_a_us_no_reform")
    ax1.fill_between(y_nr, lo_nr, hi_nr, color=C_NORF, alpha=0.12, lw=0, zorder=2)
    ax1.plot(y_nr, c_nr, color=C_NORF, lw=2.3, zorder=5)
    ax1.scatter([y_nr[-1]], [c_nr[-1]], color=C_NORF, s=24, zorder=6)
    ax1.text(
        2035.4,
        c_nr[-1],
        f"US no dividend ({c_nr[-1]:.0f}x)\nrange {lo_nr[-1]:.1f}x–{hi_nr[-1]:.0f}x",
        color="#991b1b",
        fontsize=9.2,
        fontweight="bold",
        va="center",
    )

    # 3. Non-datacenter Rest of World (foreign aid only)
    y_rw, c_rw, lo_rw, hi_rw = _full_range_ratio(runs_exact, sens, "plan_a_row_aid_only")
    ax1.fill_between(y_rw, lo_rw, hi_rw, color=C_ROW, alpha=0.14, lw=0, zorder=3)
    ax1.plot(y_rw, c_rw, color=C_ROW, lw=2.4, zorder=5)
    ax1.scatter([y_rw[-1]], [c_rw[-1]], color=C_ROW, s=24, zorder=6)
    ax1.text(
        2035.4,
        c_rw[-1] * 1.04,
        f"Non-hub countries ({c_rw[-1]:.1f}x)\nforeign aid only ({lo_rw[-1]:.1f}x–{hi_rw[-1]:.1f}x)",
        color="#5b21b6",
        fontsize=9.2,
        fontweight="bold",
        va="center",
    )

    # 4. Plan D Race / Default World (US) — stops at 2031
    y_d, c_d, lo_d, hi_d = _full_range_ratio(runs_exact, sens, "plan_d_race_us")
    ax1.fill_between(y_d, lo_d, hi_d, color=C_RACE, alpha=0.15, lw=0, zorder=3)
    ax1.plot(y_d, c_d, color=C_RACE, lw=2.3, zorder=5)
    ax1.scatter([y_d[-1]], [c_d[-1]], facecolor="#ffffff", edgecolor=C_RACE, s=44, lw=2.0, zorder=6)
    ax1.annotate(
        f"US Race / Default World\n({c_d[-1]:.1f}x in 2031; breaks 2032)",
        xy=(y_d[-1] - 0.12, c_d[-1] * 1.06),
        xytext=(2029.6, 15.0),
        color="#b45309",
        fontsize=9.0,
        fontweight="bold",
        ha="center",
        va="center",
        arrowprops={"arrowstyle": "->", "color": C_RACE, "lw": 1.3, "connectionstyle": "arc3,rad=-0.12"},
    )

    # 5. Plan A US (with Citizen's Dividend) — full range 0.10x (debt paid) to 1.3x (2025 debt)
    y_pa, c_pa, lo_pa, hi_pa = _full_range_ratio(runs_exact, sens, "plan_a_us_total")
    ax1.fill_between(y_pa, lo_pa, hi_pa, color=C_PLANA, alpha=0.16, lw=0, zorder=3)
    ax1.plot(y_pa, c_pa, color=C_PLANA, lw=2.5, zorder=5)
    ax1.scatter([y_pa[-1]], [c_pa[-1]], color=C_PLANA, s=24, zorder=6)
    ax1.text(
        2035.4,
        c_pa[-1] * 1.05,
        f"US Plan A + Dividend ({c_pa[-1]:.2f}x)\nrange {lo_pa[-1]:.2f}x–{hi_pa[-1]:.1f}x",
        color="#1e3a8a",
        fontsize=9.2,
        fontweight="bold",
        va="center",
    )

    ax1.set_yscale("log")
    ax1.set_xlim(2024.7, 2042.8)
    ax1.set_ylim(0.04, 45.0)
    ax1.set_xticks([2025, 2027, 2029, 2031, 2033, 2035])
    ax1.set_yticks([0.1, 0.5, 1, 5, 20])
    ax1.set_yticklabels(["0.1x", "0.5x", "1x", "5x", "20x"])
    ax1.minorticks_off()
    ax1.spines["left"].set_bounds(0.05, 30)
    ax1.spines["bottom"].set_bounds(2025, 2035)
    ax1.set_ylabel("Modeled instability (multiple of 2025 PSI, log)", fontsize=10.0, color="#222222")
    ax1.set_xlabel("Year", fontsize=9.8, color="#222222", x=(2030 - 2024.7) / (2042.5 - 2024.7))
    ax1.set_title("A. Political instability (higher = more unrest)", loc="left", fontsize=10.8, fontweight="bold", color="#111111", pad=8)

    # ============================================================
    # PANEL B: Citizen Economic Leverage (Human Earned Wage Share of GDP)
    # ============================================================
    # 1. Plan S pause / No-AI baseline (~54.4% -> ~45.5%)
    yrs_s = np.arange(2025, 2036)
    hum_s = np.interp(yrs_s, [2025, 2029, 2035], [54.4, 51.2, 45.5])
    ax2.plot(yrs_s, hum_s, color=C_GREY, lw=1.7, ls="--", zorder=3)
    ax2.scatter([2035], [hum_s[-1]], color=C_GREY, s=20, zorder=4)
    ax2.text(2035.4, hum_s[-1], "No-AI / Plan S pause (~46%)\nhuman tax base preserved", color="#555555", fontsize=9.1, va="center")

    # 2. Plan A Rest of World (human earned wage share)
    yr_hrw, val_hrw = hum["plan_a_row"]
    ax2.plot(yr_hrw, val_hrw, color=C_ROW, lw=2.4, zorder=5)
    ax2.scatter([yr_hrw[-1]], [val_hrw[-1]], color=C_ROW, s=24, zorder=6)
    ax2.text(
        2035.4,
        val_hrw[-1],
        f"Non-hub countries ({val_hrw[-1]:.0f}%)\n(falls to 4% by 2037)",
        color="#5b21b6",
        fontsize=9.2,
        fontweight="bold",
        va="center",
    )

    # 3. Plan A US (earned wage share — same whether dividend exists or not!)
    yr_hus, val_hus = hum["plan_a_us"]
    ax2.plot(yr_hus, val_hus, color=C_PLANA, lw=2.5, zorder=5)
    ax2.scatter([yr_hus[-1]], [val_hus[-1]], color=C_PLANA, s=24, zorder=6)
    ax2.text(
        2035.4,
        val_hus[-1] + 0.8,
        f"US Plan A ({val_hus[-1]:.1f}%, ± dividend)\n91% of wages + dividend\nis state transfer",
        color="#1e3a8a",
        fontsize=9.1,
        fontweight="bold",
        va="center",
    )

    # 4. Plan D Race / Default World (US) — stop cleanly at 2032 open circle
    yr_hd, val_hd = hum["default_world_us"]
    m_d = yr_hd <= 2032
    ax2.plot(yr_hd[m_d], val_hd[m_d], color=C_RACE, lw=2.3, zorder=5)
    ax2.scatter([2032], [val_hd[yr_hd == 2032][0]], facecolor="#ffffff", edgecolor=C_RACE, s=44, lw=2.0, zorder=6)
    ax2.annotate(
        "US Race / Default World\n(hits 0.01% in 2032)",
        xy=(2031.9, 1.5),
        xytext=(2027.7, 17.0),
        color="#b45309",
        fontsize=9.0,
        fontweight="bold",
        ha="center",
        va="center",
        arrowprops={"arrowstyle": "->", "color": C_RACE, "lw": 1.3, "connectionstyle": "arc3,rad=0.14"},
    )

    ax2.set_xlim(2024.7, 2042.5)
    ax2.set_ylim(-2, 65)
    ax2.set_xticks([2025, 2027, 2029, 2031, 2033, 2035])
    ax2.set_yticks([0, 20, 40, 60])
    ax2.set_yticklabels(["0%", "20%", "40%", "60%"])
    ax2.spines["left"].set_bounds(0, 60)
    ax2.spines["bottom"].set_bounds(2025, 2035)
    ax2.set_ylabel("Human earned wage share of GDP (%)", fontsize=10.0, color="#222222")
    ax2.set_xlabel("Year", fontsize=9.8, color="#222222", x=(2030 - 2024.7) / (2042.5 - 2024.7))
    ax2.set_title("B. Citizen economic leverage (lower = state dependence)", loc="left", fontsize=10.8, fontweight="bold", color="#111111", pad=8)

    fig.suptitle(
        "AI 2040 shifts instability to non-hub nations and replaces earned citizen leverage with state transfers",
        x=0.055,
        y=0.96,
        ha="left",
        fontsize=12.4,
        fontweight="bold",
        color="#111111",
    )
    fig.text(
        0.055,
        0.905,
        "Left: Turchin PSI relative to 2025 (shaded bands span fixed $37T real debt to deficit-spiral & wage-measure priors). Right: published AI 2040 Economic Growth Explorer human wage share.",
        fontsize=9.0,
        color="#555555",
    )

    fig.subplots_adjust(left=0.065, right=0.985, top=0.81, bottom=0.12, wspace=0.16)
    assert_no_clip(fig)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=200)
    plt.close(fig)

    thumb_png.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(out_png)
    im.thumbnail((480, 480))
    im.save(thumb_png)
    print(f"Wrote {out_png} ({Image.open(out_png).size[0]}x{Image.open(out_png).size[1]} px) and {thumb_png}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-xlsx", type=Path, default=DEFAULT_RAW_XLSX)
    parser.add_argument("--interim-econ", type=Path, default=DEFAULT_INTERIM_ECON)
    parser.add_argument("--econ-csv", type=Path, default=DEFAULT_ECON_CSV)
    parser.add_argument("--out-png", type=Path, default=DEFAULT_OUT_PNG)
    parser.add_argument("--thumb-png", type=Path, default=DEFAULT_THUMB_PNG)
    args = parser.parse_args()
    make_figure(args.raw_xlsx, args.interim_econ, args.econ_csv, args.out_png, args.thumb_png)


if __name__ == "__main__":
    main()

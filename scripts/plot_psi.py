"""Generate Tufte-style figure of Turchin PSI across historical US and AI 2040/2027 paths.

Reads data/processed/turchin_historical.csv and outputs/psi_trajectories.csv
and writes docs/figures/psi_ai2040.png (plus outputs/psi_ai2040.thumb.png for inspection).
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

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_HIST_CSV = ROOT / "data" / "processed" / "turchin_historical.csv"
DEFAULT_TRAJ_CSV = ROOT / "outputs" / "psi_trajectories.csv"
DEFAULT_OUT_PNG = ROOT / "docs" / "figures" / "psi_ai2040.png"
DEFAULT_THUMB_PNG = ROOT / "outputs" / "psi_ai2040.thumb.png"


def load_hist(path: Path) -> tuple[np.ndarray, np.ndarray]:
    years, psi = [], []
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            yr = int(r["year"])
            if yr >= 1960:
                years.append(yr)
                psi.append(float(r["psi"]))
    return np.array(years), np.array(psi)


def load_traj(path: Path) -> dict[tuple[str, str], dict[str, np.ndarray]]:
    raw = defaultdict(lambda: {"year": [], "psi": [], "broken": []})
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["elite_mode"] != "exact":
                continue
            key = (r["scenario"], r["band"])
            raw[key]["year"].append(int(r["year"]))
            raw[key]["psi"].append(float(r["psi"]))
            raw[key]["broken"].append(int(r["domain_broken"]))
    return {
        k: {
            "year": np.array(v["year"]),
            "psi": np.array(v["psi"]),
            "broken": np.array(v["broken"], dtype=bool),
        }
        for k, v in raw.items()
    }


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


def make_figure(hist_csv: Path, traj_csv: Path, out_png: Path, thumb_png: Path) -> None:
    h_yr, h_psi = load_hist(hist_csv)
    traj = load_traj(traj_csv)

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10.5,
            "axes.edgecolor": "#444444",
            "axes.linewidth": 0.8,
        }
    )

    fig, ax = plt.subplots(figsize=(11.4, 5.8), dpi=200)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")

    # Subtle horizontal reference line for US 2020 historical benchmark
    psi_2020 = float(h_psi[-1])
    ax.axhline(psi_2020, color="#d4d4d4", linestyle=":", linewidth=1.0, zorder=1)
    ax.text(1961, psi_2020 * 1.13, f"US 2020 benchmark ({psi_2020:.0f})", color="#666666", fontsize=9.2, va="bottom")

    # Vertical divider at 2025 (bounded to match left y-spine height)
    ax.plot([2025, 2025], [1.1, 3000], color="#e5e5e5", linestyle="-", linewidth=1.0, zorder=1)
    ax.text(2025.5, 1.35, "AI 2040 model\nstarts (2025)", color="#777777", fontsize=8.8, va="bottom")

    # Historical US PSI (1960-2020)
    ax.plot(h_yr, h_psi, color="#222222", linewidth=2.2, zorder=4)
    ax.scatter([2020], [psi_2020], color="#222222", s=24, zorder=5)
    ax.text(1972, 6.2, "Historical US\n(Turchin 2020)", color="#222222", fontsize=9.8, fontweight="bold")

    # Bridge 2020->2025 (shared across US scenarios; FRED debt + Pew distrust actuals)
    bridge = traj[("baseline_no_ai", "central")]
    m_bridge = bridge["year"] <= 2025
    ax.plot(bridge["year"][m_bridge], bridge["psi"][m_bridge], color="#666666", linewidth=1.6, linestyle="-", zorder=3)
    ax.text(2022.5, 62, "2020–25\nbridge", color="#777777", fontsize=8.4, ha="center", va="top")

    def plot_series(
        key: str,
        color: str,
        lw: float = 2.3,
        ls: str = "-",
        band_alpha: float = 0.14,
        zorder: int = 4,
    ) -> tuple[int, float]:
        c = traj[(key, "central")]
        lo = traj[(key, "low")]
        hi = traj[(key, "high")]
        valid = (c["year"] >= 2025) & (~c["broken"])
        yrs = c["year"][valid]
        ax.plot(yrs, c["psi"][valid], color=color, linewidth=lw, linestyle=ls, zorder=zorder)
        if band_alpha > 0:
            ax.fill_between(
                yrs,
                lo["psi"][valid],
                hi["psi"][valid],
                color=color,
                alpha=band_alpha,
                linewidth=0,
                zorder=zorder - 1,
            )
        return int(yrs[-1]), float(c["psi"][valid][-1])

    # 1. Recessive grey control: No-AI fitted-slope continuation
    y_end_base, p_end_base = plot_series("baseline_no_ai", "#888888", lw=1.7, ls="--", band_alpha=0.0, zorder=3)
    ax.scatter([y_end_base], [p_end_base], color="#888888", s=20, zorder=4)
    ax.text(
        2036.5,
        p_end_base * 1.02,
        f"No-AI fitted trend ({p_end_base:.0f})",
        color="#555555",
        fontsize=9.8,
        va="center",
    )

    # 2. Plan A without permit tax reform (p. 17 warning, deficit-spiral debt prior)
    y_end_nr, p_end_nr = plot_series("plan_a_us_no_reform", "#b91c1c", lw=2.5, band_alpha=0.22, zorder=5)
    ax.scatter([y_end_nr], [p_end_nr], color="#b91c1c", s=26, zorder=6)
    ax.text(
        2036.5,
        p_end_nr,
        f"Plan A without tax reform ({p_end_nr:,.0f})\ndeficit-spiral prior; 143 at fixed $37T debt",
        color="#991b1b",
        fontsize=9.8,
        fontweight="bold",
        va="center",
    )

    # 3. Plan D: Race / AI 2040 Default World (cutoff w < 0.05 hit in 2032)
    y_end_d, p_end_d = plot_series("plan_d_race_us", "#d97706", lw=2.4, band_alpha=0.15, zorder=5)
    ax.scatter([y_end_d], [p_end_d], facecolor="#ffffff", edgecolor="#d97706", s=46, linewidth=2.0, zorder=6)
    ax.annotate(
        f"Plan D Race / Default World ({p_end_d:.0f} in 2031;\nHumShr hits 0.01% in 2032; 84 at fixed $37T debt)",
        xy=(y_end_d - 0.3, p_end_d * 1.05),
        xytext=(2022.0, 1250),
        color="#b45309",
        fontsize=9.3,
        fontweight="bold",
        ha="right",
        va="center",
        arrowprops={"arrowstyle": "->", "color": "#d97706", "lw": 1.4, "connectionstyle": "arc3,rad=-0.18"},
    )

    # 4. Plan A with Citizen's Dividend + companion dotted line for earned wage share only
    y_end_w, p_end_w = plot_series("plan_a_us_wage_only", "#1d4ed8", lw=1.7, ls=":", band_alpha=0.0, zorder=4)
    ax.scatter([y_end_w], [p_end_w], color="#1d4ed8", s=20, zorder=5)
    ax.text(
        2036.5,
        p_end_w * 0.96,
        f"Plan A: earned wage share only ({p_end_w:.0f})",
        color="#1e40af",
        fontsize=9.8,
        va="center",
    )

    y_end_tot, p_end_tot = plot_series("plan_a_us_total", "#1d4ed8", lw=2.6, ls="-", band_alpha=0.20, zorder=5)
    ax.scatter([y_end_tot], [p_end_tot], color="#1d4ed8", s=26, zorder=6)
    ax.text(
        2036.5,
        p_end_tot,
        f"Plan A + Dividend ({p_end_tot:.0f}; 156 at 2025 debt)\n91% of wages + dividend is state transfer",
        color="#1e3a8a",
        fontsize=9.8,
        fontweight="bold",
        va="center",
    )

    ax.set_yscale("log")
    ax.set_xlim(1959, 2076)
    ax.set_ylim(1.1, 5500)
    ax.set_xticks([1960, 1970, 1980, 1990, 2000, 2010, 2020, 2030, 2035])
    ax.set_yticks([2, 10, 100, 1000])
    ax.set_yticklabels(["2", "10", "100", "1,000"])
    ax.minorticks_off()

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_bounds(2, 3000)
    ax.spines["bottom"].set_bounds(1960, 2035)
    ax.grid(axis="y", color="#f0f0f0", linewidth=0.7, zorder=0)

    ax.set_ylabel("Political Stress Indicator (PSI, log scale)", fontsize=10.8, color="#222222", labelpad=8)
    ax.set_xlabel("Year", fontsize=10.5, color="#222222", labelpad=6, x=(1997.5 - 1959) / (2076 - 1959))

    fig.suptitle(
        "Turchin stress depends heavily on debt assumptions; Plan A calms it via debt drop & transfers",
        x=0.09,
        y=0.955,
        ha="left",
        fontsize=11.9,
        fontweight="bold",
        color="#111111",
    )
    ax.set_title(
        "US Political Stress Indicator (exact PSI2020.R equations) on AI 2040 Economic Growth Explorer trajectories; bands show low–high fiscal/trust priors",
        loc="left",
        fontsize=9.2,
        color="#555555",
        pad=10,
    )

    fig.subplots_adjust(left=0.09, right=0.98, top=0.84, bottom=0.12)
    assert_no_clip(fig)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=200)
    plt.close(fig)

    # Thumbnail for tufte-viz LOOK check
    thumb_png.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(out_png)
    im.thumbnail((480, 480))
    im.save(thumb_png)
    print(f"Wrote {out_png} ({Image.open(out_png).size[0]}x{Image.open(out_png).size[1]} px) and {thumb_png}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hist-csv", type=Path, default=DEFAULT_HIST_CSV)
    parser.add_argument("--traj-csv", type=Path, default=DEFAULT_TRAJ_CSV)
    parser.add_argument("--out-png", type=Path, default=DEFAULT_OUT_PNG)
    parser.add_argument("--thumb-png", type=Path, default=DEFAULT_THUMB_PNG)
    args = parser.parse_args()
    make_figure(args.hist_csv, args.traj_csv, args.out_png, args.thumb_png)


if __name__ == "__main__":
    main()

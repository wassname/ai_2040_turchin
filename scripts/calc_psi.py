"""Reproduce Turchin & Korotayev (2020, PLoS ONE) PSI2020.R and project 2021-2035 AI scenarios.

Exact upstream source:
  Turchin & Korotayev (2020), PLoS ONE 15(8): e0237458, S1 File (PSI2020.R + PSImodel2020.xlsx).
  PSI = 100 * (1 / RelWage) * Urbanization * (Age20_29 / 60) * (elite / epsilon) * RelDebt * Distrust
  elite[t] = elite[t-1] + mu_0 * (w_0 - RelWage[t-1]) / RelWage[t-1],  elite[1945] = 1
  epsilon[t] = ((1 - lambda * RelWage[t]) * (1 - leak[t]) / elite[t]) / ((1 - lambda * RelWage[1945]) / 1)
  w_0 = 1.0, mu_0 = 0.1, lambda = 0.5.
"""
from pathlib import Path
import numpy as np
import openpyxl
from tabulate import tabulate

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "turchin2020" / "PSImodel2020.xlsx"


def load_turchin_historical(xlsx_path: Path) -> dict[str, np.ndarray]:
    """Load and reproduce PSI2020.R exactly from Turchin's PSImodel2020.xlsx."""
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    ws = wb["data"]
    rows = []
    for r in range(2, ws.max_row + 1):
        vals = [ws.cell(r, c).value for c in range(1, 10)]
        if vals[0] is not None:
            rows.append(vals)

    years = np.array([int(r[0]) for r in rows])
    prod = np.array([np.nan if r[1] is None else float(r[1]) for r in rows])
    unsk = np.array([np.nan if r[2] is None else float(r[2]) for r in rows])
    gdppc = np.array([np.nan if r[3] is None else float(r[3]) for r in rows])
    urb = np.array([float(r[5]) for r in rows])
    a20 = np.array([float(r[6]) for r in rows])
    debt = np.array([np.nan if r[7] is None else float(r[7]) for r in rows])
    distrust = np.array([np.nan if r[8] is None else float(r[8]) for r in rows])

    # Exact RelWage from PSI2020.R (scaled to 1 in 1980)
    idx_1980 = np.where(years == 1980)[0][0]
    rw1 = prod / gdppc
    rw1 = rw1 / rw1[idx_1980]
    rw2 = unsk / gdppc
    rw2 = rw2 / rw2[idx_1980]
    rel_wage = (rw1 + rw2) / 2.0

    # Linear extrapolations exactly as in PSI2020.R
    def extrap(y_arr, start_yr, cut_yr):
        mask = (years > start_yr) & (~np.isnan(y_arr))
        slope, _ = np.polyfit(years[mask], y_arr[mask], 1)
        idx_cut = np.where(years == cut_yr)[0][0]
        for i in range(idx_cut + 1, len(years)):
            y_arr[i] = y_arr[idx_cut] + slope * (years[i] - cut_yr)

    extrap(rel_wage, 1960, 2011)
    extrap(debt, 1980, 2012)
    idx_1958 = np.where(years == 1958)[0][0]
    distrust[:idx_1958] = distrust[idx_1958]
    extrap(distrust, 1980, 2012)

    w_0, mu_0, lam = 1.0, 0.1, 0.5
    elite = np.zeros_like(rel_wage)
    elite[0] = 1.0
    for t in range(1, len(years)):
        elite[t] = elite[t - 1] + mu_0 * (w_0 - rel_wage[t - 1]) / rel_wage[t - 1]

    eps_raw = (1.0 - lam * rel_wage) / elite
    eps0 = eps_raw[0]
    epsilon = eps_raw / eps0

    urb_p = urb / 100.0
    a20_p = a20 / 60.0  # Exact PSI2020.R divisor (matches Fig 2 in PLoS ONE)
    debt_p = debt / 100.0
    dist_p = distrust / 100.0

    psi = 100.0 * (1.0 / rel_wage) * urb_p * a20_p * (elite / epsilon) * debt_p * dist_p
    return {
        "year": years,
        "rel_wage": rel_wage,
        "urb": urb_p,
        "a20": a20_p,
        "debt": debt_p,
        "distrust": dist_p,
        "elite": elite,
        "epsilon": epsilon,
        "eps0": eps0,
        "psi": psi,
    }


def simulate_scenario(
    hist: dict[str, np.ndarray],
    rel_wage_2026_2035: dict[int, float],
    debt_2026_2035: dict[int, float],
    distrust_2026_2035: dict[int, float],
    *,
    urb_const: float = 0.835,
    a20_const: float = 13.0 / 60.0,
    leak_2026_2035: dict[int, float] | None = None,
    debt_2020_override: float | None = None,
    distrust_2020_override: float | None = None,
) -> dict[str, np.ndarray]:
    """Continue Turchin's exact ODE from 2020 through 2035 under interpolated scenario paths."""
    w_0, mu_0, lam = 1.0, 0.1, 0.5
    eps0 = float(hist["eps0"])
    years = np.arange(2020, 2036)
    n = len(years)

    def interp_path(anchors: dict[int, float], val_2020: float) -> np.ndarray:
        pts = {2020: val_2020, **anchors}
        xs = np.array(sorted(pts.keys()), dtype=float)
        ys = np.array([pts[int(x)] for x in xs], dtype=float)
        return np.interp(years.astype(float), xs, ys)

    rw = interp_path(rel_wage_2026_2035, float(hist["rel_wage"][-1]))
    debt = interp_path(
        debt_2026_2035,
        debt_2020_override if debt_2020_override is not None else float(hist["debt"][-1]),
    )
    dist = interp_path(
        distrust_2026_2035,
        distrust_2020_override if distrust_2020_override is not None else float(hist["distrust"][-1]),
    )
    leak = interp_path(leak_2026_2035 or {2035: 0.0}, 0.0)

    elite = np.zeros(n)
    elite[0] = float(hist["elite"][-1])
    for t in range(1, n):
        elite[t] = max(0.1, elite[t - 1] + mu_0 * (w_0 - rw[t - 1]) / rw[t - 1])

    eps_raw = ((1.0 - lam * rw) * (1.0 - leak)) / elite
    epsilon = eps_raw / eps0

    urb = np.full(n, urb_const)
    a20 = np.full(n, a20_const)
    mmp = (1.0 / rw) * urb * a20
    emp = elite / epsilon
    sfd = debt * dist
    psi = 100.0 * mmp * emp * sfd
    return {
        "year": years,
        "rel_wage": rw,
        "debt": debt,
        "distrust": dist,
        "elite": elite,
        "epsilon": epsilon,
        "mmp": mmp,
        "emp": emp,
        "sfd": sfd,
        "psi": psi,
    }


def main():
    hist = load_turchin_historical(DATA_PATH)
    hist_rows = []
    for yr in [1960, 1965, 1970, 1980, 1990, 2000, 2010, 2020]:
        i = np.where(hist["year"] == yr)[0][0]
        hist_rows.append([
            yr,
            f"{hist['rel_wage'][i]:.3f}",
            f"{hist['elite'][i]:.2f}",
            f"{hist['epsilon'][i]:.2f}",
            f"{hist['debt'][i]:.2f}",
            f"{hist['distrust'][i]:.2f}",
            f"{hist['psi'][i]:.1f}",
        ])
    print("### Historical US PSI (exact reproduction of Turchin PSI2020.R)\n")
    print(tabulate(hist_rows, headers=["Year", "RelWage", "e", "eps", "Debt/GDP", "Distrust", "PSI"], tablefmt="pipe"))

    scenarios = {
        "US AI 2040 Plan A (with Citizen's Dividend)": simulate_scenario(
            hist,
            rel_wage_2026_2035={2026: 0.58, 2030: 0.56, 2032: 0.72, 2035: 0.90},
            debt_2026_2035={2026: 1.22, 2030: 1.30, 2032: 0.55, 2035: 0.15},
            distrust_2026_2035={2026: 0.78, 2030: 0.80, 2032: 0.72, 2035: 0.65},
        ),
        "US Baseline Continuation (no AI shock)": simulate_scenario(
            hist,
            rel_wage_2026_2035={2026: 0.56, 2030: 0.53, 2035: 0.49},
            debt_2026_2035={2026: 1.22, 2030: 1.32, 2035: 1.45},
            distrust_2026_2035={2026: 0.78, 2030: 0.80, 2035: 0.82},
        ),
        "Resource Exporter (Australia, minerals boom)": simulate_scenario(
            hist,
            rel_wage_2026_2035={2026: 0.58, 2030: 0.52, 2032: 0.46, 2035: 0.40},
            debt_2026_2035={2026: 0.50, 2030: 0.52, 2032: 0.50, 2035: 0.48},
            distrust_2026_2035={2026: 0.65, 2030: 0.70, 2032: 0.72, 2035: 0.75},
            debt_2020_override=0.50,
            distrust_2020_override=0.62,
        ),
        "UK / Service-Heavy Non-US (GO-Science Sc. 4, 0% leak)": simulate_scenario(
            hist,
            rel_wage_2026_2035={2026: 0.58, 2030: 0.48, 2032: 0.38, 2035: 0.30},
            debt_2026_2035={2026: 1.02, 2030: 1.20, 2032: 1.35, 2035: 1.55},
            distrust_2026_2035={2026: 0.75, 2030: 0.80, 2032: 0.84, 2035: 0.87},
            debt_2020_override=1.00,
            distrust_2020_override=0.74,
        ),
        "UK / Service-Heavy Non-US (GO-Science Sc. 4, 35% leak)": simulate_scenario(
            hist,
            rel_wage_2026_2035={2026: 0.58, 2030: 0.48, 2032: 0.38, 2035: 0.30},
            debt_2026_2035={2026: 1.02, 2030: 1.20, 2032: 1.35, 2035: 1.55},
            distrust_2026_2035={2026: 0.75, 2030: 0.80, 2032: 0.84, 2035: 0.87},
            leak_2026_2035={2026: 0.05, 2030: 0.15, 2032: 0.25, 2035: 0.35},
            debt_2020_override=1.00,
            distrust_2020_override=0.74,
        ),
        "US AI 2040 No Permit Tax / No Dividend (p. 17)": simulate_scenario(
            hist,
            rel_wage_2026_2035={2026: 0.58, 2030: 0.52, 2032: 0.38, 2035: 0.20},
            debt_2026_2035={2026: 1.22, 2030: 1.40, 2032: 1.65, 2035: 2.00},
            distrust_2026_2035={2026: 0.78, 2030: 0.83, 2032: 0.88, 2035: 0.92},
        ),
    }

    psi_2020_us = float(hist["psi"][-1])
    rows = []
    for name, s in scenarios.items():
        vals = {int(y): float(p) for y, p in zip(s["year"], s["psi"])}
        rows.append([
            name,
            f"{vals[2026]:.1f}",
            f"{vals[2030]:.1f}",
            f"{vals[2032]:.1f}",
            f"{vals[2035]:.1f}",
            f"{vals[2035] / vals[2026]:.2f}x",
            f"{vals[2035] / psi_2020_us:.2f}x",
        ])
    print("\n### Projected PSI Trajectories (2026-2035)\n")
    print(
        tabulate(
            rows,
            headers=["Scenario", "2026", "2030", "2032", "2035", "2035/2026", "vs US 2020"],
            tablefmt="pipe",
        )
    )


if __name__ == "__main__":
    main()

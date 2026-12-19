"""Exact reproduction of Turchin & Korotayev (2020, PLoS ONE) PSI2020.R plus forward ODE runner.

Upstream equations (data/raw/turchin2020/PSI2020.R):
  PSI_t      = 100 * (1 / w_t) * U_t * (A20_29_t / 60) * (e_t / eps_t) * Debt_t * Distrust_t
  e_t        = e_{t-1} + mu_0 * (w_0 - w_{t-1}) / w_{t-1},   e_{1945} = 1.0
  eps_raw_t  = (1 - lambda * w_t) / e_t
  eps_t      = eps_raw_t / eps_raw_{1945}
  Constants: w_0 = 1.0, mu_0 = 0.1, lambda = 0.5.
"""
from __future__ import annotations

from pathlib import Path
from typing import Literal

import numpy as np
import openpyxl

W_0 = 1.0
MU_0 = 0.1
LAMBDA = 0.5
W_DOMAIN_MIN = 0.05  # Below 5% of 1980 relative wage, 1/w leaves Turchin's historical calibration domain
DAMPED_DE_MAX = 0.15  # ~2x fastest historical US annual elite accumulation rate (2010-2020)

EliteMode = Literal["exact", "damped", "frozen"]


def load_turchin_historical(xlsx_path: Path) -> dict[str, np.ndarray | float]:
    """Reproduce PSI2020.R exactly from data/raw/turchin2020/PSImodel2020.xlsx."""
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    ws = wb["data"]
    rows = []
    for r in range(2, ws.max_row + 1):
        vals = [ws.cell(r, c).value for c in range(1, 10)]
        if vals[0] is not None:
            rows.append(vals)

    years = np.array([int(r[0]) for r in rows], dtype=int)
    prod = np.array([np.nan if r[1] is None else float(r[1]) for r in rows], dtype=float)
    unsk = np.array([np.nan if r[2] is None else float(r[2]) for r in rows], dtype=float)
    gdppc = np.array([np.nan if r[3] is None else float(r[3]) for r in rows], dtype=float)
    urb = np.array([float(r[5]) for r in rows], dtype=float)
    a20 = np.array([float(r[6]) for r in rows], dtype=float)
    debt = np.array([np.nan if r[7] is None else float(r[7]) for r in rows], dtype=float)
    distrust = np.array([np.nan if r[8] is None else float(r[8]) for r in rows], dtype=float)

    idx_1980 = int(np.where(years == 1980)[0][0])
    rw1 = prod / gdppc
    rw1 = rw1 / rw1[idx_1980]
    rw2 = unsk / gdppc
    rw2 = rw2 / rw2[idx_1980]
    rel_wage = (rw1 + rw2) / 2.0

    def extrap(y_arr: np.ndarray, start_yr: int, cut_yr: int) -> float:
        mask = (years > start_yr) & (~np.isnan(y_arr))
        slope, _ = np.polyfit(years[mask], y_arr[mask], 1)
        idx_cut = int(np.where(years == cut_yr)[0][0])
        for i in range(idx_cut + 1, len(years)):
            y_arr[i] = y_arr[idx_cut] + slope * (years[i] - cut_yr)
        return float(slope)

    rw_slope = extrap(rel_wage, 1960, 2011)
    debt_slope = extrap(debt, 1980, 2012)
    idx_1958 = int(np.where(years == 1958)[0][0])
    distrust[:idx_1958] = distrust[idx_1958]
    dist_slope = extrap(distrust, 1980, 2012)

    # PSI2020.R filters `data <- data[data$year > 1944,]` (sheet starts at 1945)
    mask_1945 = years > 1944
    years = years[mask_1945]
    rel_wage = rel_wage[mask_1945]
    urb = urb[mask_1945]
    a20 = a20[mask_1945]
    debt = debt[mask_1945]
    distrust = distrust[mask_1945]

    elite = np.zeros_like(rel_wage)
    elite[0] = 1.0
    for t in range(1, len(years)):
        elite[t] = elite[t - 1] + MU_0 * (W_0 - rel_wage[t - 1]) / rel_wage[t - 1]

    eps_raw = (1.0 - LAMBDA * rel_wage) / elite
    eps0 = float(eps_raw[0])
    epsilon = eps_raw / eps0

    urb_p = urb / 100.0
    a20_p = a20 / 60.0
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
        "rw_slope": rw_slope,
        "debt_slope": debt_slope / 100.0,
        "dist_slope": dist_slope / 100.0,
    }


def simulate_psi(
    years: np.ndarray,
    rel_wage: np.ndarray,
    debt: np.ndarray,
    distrust: np.ndarray,
    urb: np.ndarray,
    a20: np.ndarray,
    *,
    e_init: float,
    eps0: float,
    elite_mode: EliteMode = "exact",
    freeze_year: int = 2025,
    elite_rel_wage: np.ndarray | None = None,
) -> dict[str, np.ndarray]:
    """Run Turchin's PSI equations on aligned yearly arrays.

    Sets `domain_broken` True whenever rel_wage falls below W_DOMAIN_MIN (0.05),
    preventing silent division-by-zero blowups from being read as calibrated stress.
    If `elite_rel_wage` is supplied (earned wages without transfers), mass living
    standards (MMP) and post-transfer surplus (1 - lambda*w) still use `rel_wage`,
    while elite aspirant accumulation (de/dt) uses `elite_rel_wage` alone.
    """
    n = len(years)
    rw_eff = np.maximum(rel_wage, 1e-4)
    rw_elite_raw = rel_wage if elite_rel_wage is None else elite_rel_wage
    rw_elite = np.maximum(rw_elite_raw, 1e-4)
    domain_broken = (rel_wage < W_DOMAIN_MIN) | np.r_[False, rw_elite_raw[:-1] < W_DOMAIN_MIN]

    elite = np.zeros(n, dtype=float)
    elite[0] = float(e_init)
    for t in range(1, n):
        if elite_mode == "frozen" and years[t] > freeze_year:
            elite[t] = elite[t - 1]
            continue
        de = MU_0 * (W_0 - rw_elite[t - 1]) / rw_elite[t - 1]
        if elite_mode == "damped":
            de = float(np.clip(de, -DAMPED_DE_MAX, DAMPED_DE_MAX))
        elite[t] = max(0.1, elite[t - 1] + de)

    # Guard against 1 - lambda*w <= 0 if transfer-inclusive w ever exceeded 2.0
    surplus_share = np.maximum(0.05, 1.0 - LAMBDA * rw_eff)
    eps_raw = surplus_share / elite
    epsilon = eps_raw / float(eps0)

    mmp = (1.0 / rw_eff) * urb * a20
    emp = elite / epsilon
    sfd = debt * distrust
    psi = 100.0 * mmp * emp * sfd

    return {
        "year": years.astype(int),
        "rel_wage": rel_wage.astype(float),
        "debt": debt.astype(float),
        "distrust": distrust.astype(float),
        "urb": urb.astype(float),
        "a20": a20.astype(float),
        "elite": elite,
        "epsilon": epsilon,
        "mmp": mmp,
        "emp": emp,
        "sfd": sfd,
        "psi": psi,
        "domain_broken": domain_broken,
    }

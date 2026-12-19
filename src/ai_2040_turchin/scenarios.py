"""Scenario definitions mapped strictly from published AI 2040 and AI 2027 sources.

Sources:
  - data/interim/econ_explorer_outputs.json (exported from ai-2040.com/econ-explorer)
  - data/raw/ai2040/ai-2040-plan-a.md (Plan A pp. 17-28; Plans B, C, D, S pp. 78-89)
  - data/raw/ai2040/plans_comparison.xlsx (author P(extreme COP | alignment) & P(great | alignment))
  - data/raw/ai2027/ai-2027-{main,race,slowdown}.md (OpenBrain net approval -35%, power concentration)

Every unpublished input (Debt/GDP, Distrust, and wage share in prose-only branches B and S)
carries explicit Low-stress / Central / High-stress uncertainty paths.
Sensitivity helpers also expose:
  - per-employed-worker wage (HumShr / LFP, matching PSI2020.R wage-rate numerator)
  - constant real 2025 US debt stock ($37.3T / Y_t, testing GDP-growth dilution vs deficit spiral)
  - constant 2025 Debt/GDP (1.22) and Distrust (0.78) to isolate pure wage/transfer effects
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .turchin import EliteMode, simulate_psi

YEARS_2020_2035 = np.arange(2020, 2036, dtype=int)

# 2020->2025 US macro bridge anchored to Turchin 2020 endpoints and 2025 actuals:
#   w[2025] = 0.585 (US labor share ~54.4% in PARAMS_US vs 56% in 2020)
#   Debt/GDP[2025] = 1.22 (FRED GFDEGDQ188S federal debt/GDP ~122%; ~$37.3T on $30.6T GDP)
#   Distrust[2025] = 0.78 (Pew Research US government distrust ~78%)
US_W_2025 = 0.585
US_DEBT_2025 = 1.22
US_DIST_2025 = 0.78
US_REAL_DEBT_2025_USD = US_DEBT_2025 * 30.6e12  # $37.33T in 2025 dollars

# Verified real-world country benchmarks for Model 3 (non-human share of GDP = 100% - labor share).
# Source: ILOSTAT SDG indicator 10.4.1 (LAP_2GDP_NOC_RT_A / SDG_1041_NOC_RT_A, 2026 modelled estimates,
# fetched directly from rplumber.ilo.org on 2026-12-19).
ILO_NONHUMAN_GDP_BENCHMARKS: tuple[dict[str, float | str], ...] = (
    {"code": "AUS", "label": "Australia (today)", "nonhuman_pct": 41.8, "note": "Taxpayer democracy (ILOSTAT 58.2% labor share)"},
    {"code": "USA", "label": "US (today)", "nonhuman_pct": 44.2, "note": "Taxpayer democracy (ILOSTAT 55.8% labor share)"},
    {"code": "NOR", "label": "Norway (today)", "nonhuman_pct": 54.2, "note": "Oil exporter with broad democratic taxes (ILOSTAT 45.8%)"},
    {"code": "ARE", "label": "UAE (today)", "nonhuman_pct": 63.2, "note": "Stable Gulf rentier state (ILOSTAT 36.8%)"},
    {"code": "QAT", "label": "Qatar (today)", "nonhuman_pct": 72.5, "note": "Extreme Gulf rentier state (ILOSTAT 27.5%)"},
    {"code": "VEN", "label": "Venezuela (today)", "nonhuman_pct": 90.3, "note": "Collapsed petrostate (ILOSTAT 9.7%)"},
)


@dataclass(frozen=True)
class ScenarioSpec:
    key: str
    label: str
    group: str  # "econ_explorer", "prose_branch", "control"
    region: str  # "US" or "RoW"
    eval_year: int  # 2035 for most; 2031 for Plan D (cutoff w < 0.05 hit in 2032)
    is_subrow: bool
    is_control: bool
    author_cop_note: str  # Published plans_comparison.xlsx estimate (metric named explicitly)
    transfer_share_eval: float  # UBI / (wage + UBI) at eval_year (excludes capital/land income)
    provenance: str
    assumption_note: str
    bands: dict[str, dict[str, np.ndarray]]
    # Optional sensitivity paths (central Debt/Distrust, alternative wage or debt assumptions)
    worker_rel_wage: np.ndarray | None = None
    const_real_debt: np.ndarray | None = None
    const_2025_debt: np.ndarray | None = None
    const_2025_distrust: np.ndarray | None = None


def _interp(years: np.ndarray, anchors: dict[int, float]) -> np.ndarray:
    xs = np.array(sorted(anchors.keys()), dtype=float)
    ys = np.array([anchors[int(x)] for x in xs], dtype=float)
    return np.interp(years.astype(float), xs, ys)


def _econ_year_map(econ: dict, series_key: str) -> dict[int, dict]:
    return {int(r["year"]): r for r in econ[series_key]["rows"]}


def _us_rel_wage_from_econ(
    years: np.ndarray,
    w_2020: float,
    econ_rows: dict[int, dict],
    *,
    include_ubi: bool,
    worker_only: bool = False,
) -> tuple[np.ndarray, float]:
    """Map published econ-explorer yearly series onto Turchin's RelWage scale (anchored at 2025)."""
    base = econ_rows[2025]
    base_hum = float(base["human_cog_share"]) + float(base["human_phys_share"])
    base_lfp = float(base["participation_rate"])
    base_ratio = (base_hum / base_lfp) if worker_only else base_hum

    out = np.zeros(len(years), dtype=float)
    xfer_share_2035 = 0.0
    for i, yr in enumerate(years):
        y = int(yr)
        if y < 2025:
            t = (y - 2020) / 5.0
            out[i] = w_2020 + t * (US_W_2025 - w_2020)
            continue
        if y not in econ_rows:
            out[i] = np.nan
            continue
        r = econ_rows[y]
        hum = float(r["human_cog_share"]) + float(r["human_phys_share"])
        gdp = float(r["Y"])
        wap = float(r["WorkingAgePop"])
        ubi = float(r.get("ubi_per_person") or 0.0)
        ubi_gdp = (ubi * wap / gdp) if gdp > 0 else 0.0
        wage_ad = float(r.get("wage_per_worker") or 0.0)
        if y == 2035 and include_ubi and (wage_ad + ubi) > 0:
            xfer_share_2035 = ubi / (wage_ad + ubi)
        if worker_only:
            lfp = max(float(r["participation_rate"]), 1e-4)
            ratio = (hum + (ubi_gdp if include_ubi else 0.0)) / lfp
        else:
            ratio = hum + (ubi_gdp if include_ubi else 0.0)
        out[i] = US_W_2025 * (ratio / base_ratio)
    return out, xfer_share_2035


def _us_const_real_debt_ratio(years: np.ndarray, d_2020: float, econ_rows: dict[int, dict]) -> np.ndarray:
    """Debt/GDP if US real debt stays fixed at 2025 stock ($37.3T) while Explorer GDP grows."""
    out = np.zeros(len(years), dtype=float)
    last_valid = US_DEBT_2025
    for i, yr in enumerate(years):
        y = int(yr)
        if y < 2025:
            t = (y - 2020) / 5.0
            out[i] = d_2020 + t * (US_DEBT_2025 - d_2020)
        elif y in econ_rows and float(econ_rows[y]["Y"]) > 0:
            last_valid = US_REAL_DEBT_2025_USD / float(econ_rows[y]["Y"])
            out[i] = last_valid
        else:
            out[i] = last_valid
    return out


def _row_rel_wage_from_econ(
    years: np.ndarray,
    econ_rows: dict[int, dict],
    *,
    mode: str,  # "aid_only" or "full_treaty"
) -> tuple[np.ndarray, float]:
    """Map published econ-explorer plan_a_row onto Turchin's RelWage scale (anchored at 0.65 in 2025)."""
    row_w_2025 = 0.65
    base = econ_rows[2025]
    base_hum = float(base["human_cog_share"]) + float(base["human_phys_share"])

    out = np.zeros(len(years), dtype=float)
    xfer_share_2035 = 0.0
    for i, yr in enumerate(years):
        y = int(yr)
        if y < 2025:
            out[i] = row_w_2025
            continue
        r = econ_rows[y]
        hum = float(r["human_cog_share"]) + float(r["human_phys_share"])
        gdp = float(r["Y"])
        wap = float(r["WorkingAgePop"])
        wage_ad = float(r.get("wage_per_worker") or 0.0)
        if mode == "full_treaty":
            ubi_ad = float(r.get("ubi_per_person") or 0.0)
            xfer_gdp = (ubi_ad * wap / gdp) if gdp > 0 else 0.0
        else:
            aid_tot = float(r.get("foreign_aid_in_us") or 0.0) + float(r.get("foreign_aid_in_china") or 0.0)
            ubi_ad = aid_tot / wap if wap > 0 else 0.0
            xfer_gdp = (aid_tot / gdp) if gdp > 0 else 0.0
        if y == 2035 and (wage_ad + ubi_ad) > 0:
            xfer_share_2035 = ubi_ad / (wage_ad + ubi_ad)
        out[i] = row_w_2025 * ((hum + xfer_gdp) / base_hum)
    return out, xfer_share_2035


def build_scenarios(hist: dict[str, np.ndarray | float], econ_json_path: Path) -> list[ScenarioSpec]:
    """Construct all published AI 2040 / AI 2027 scenarios plus fitted-slope control baseline."""
    econ = json.loads(econ_json_path.read_text(encoding="utf-8"))
    plan_a_us = _econ_year_map(econ, "plan_a_us")
    plan_a_row = _econ_year_map(econ, "plan_a_row")
    default_us = _econ_year_map(econ, "default_world_us")

    years = YEARS_2020_2035
    w_2020 = float(hist["rel_wage"][-1])
    d_2020 = float(hist["debt"][-1])
    t_2020 = float(hist["distrust"][-1])
    u_2020 = float(hist["urb"][-1])
    a_2020 = float(hist["a20"][-1])

    # Shared US demographic paths (2020->2035): US Census aging (A20_29 slowly falling 13.1% -> 12.5%)
    us_urb = _interp(years, {2020: u_2020, 2025: 0.836, 2035: 0.840})
    us_a20 = _interp(years, {2020: a_2020, 2025: 12.8 / 60.0, 2035: 12.5 / 60.0})

    # Fixed-2025 US fiscal/trust paths for isolating pure wage/transfer effects
    us_const_debt = _interp(years, {2020: d_2020, 2025: US_DEBT_2025, 2035: US_DEBT_2025})
    us_const_dist = _interp(years, {2020: t_2020, 2025: US_DIST_2025, 2035: US_DIST_2025})
    pa_real_debt = _us_const_real_debt_ratio(years, d_2020, plan_a_us)
    def_real_debt = _us_const_real_debt_ratio(years, d_2020, default_us)

    # Shared RoW demographic paths (single RoW aggregate; UN WPP 2025-2035)
    row_urb = _interp(years, {2020: 0.56, 2025: 0.58, 2035: 0.62})
    row_a20 = _interp(years, {2020: 16.5 / 60.0, 2025: 16.0 / 60.0, 2035: 15.2 / 60.0})

    def make_us_bands(
        rw_low: np.ndarray,
        rw_cen: np.ndarray,
        rw_high: np.ndarray,
        debt_anchors: dict[str, dict[int, float]],
        dist_anchors: dict[str, dict[int, float]],
    ) -> dict[str, dict[str, np.ndarray]]:
        rw_map = {"low": rw_low, "central": rw_cen, "high": rw_high}
        return {
            b: {
                "rel_wage": rw_map[b],
                "debt": _interp(years, {2020: d_2020, 2025: US_DEBT_2025, **debt_anchors[b]}),
                "distrust": _interp(years, {2020: t_2020, 2025: US_DIST_2025, **dist_anchors[b]}),
                "urb": us_urb,
                "a20": us_a20,
            }
            for b in ("low", "central", "high")
        }

    scenarios: list[ScenarioSpec] = []

    # 1. Plan A (US, Total Income = Wages + Citizen's Dividend)
    rw_pa_tot, xfer_pa = _us_rel_wage_from_econ(years, w_2020, plan_a_us, include_ubi=True)
    rw_pa_tot_w, _ = _us_rel_wage_from_econ(years, w_2020, plan_a_us, include_ubi=True, worker_only=True)
    scenarios.append(
        ScenarioSpec(
            key="plan_a_us_total",
            label="Plan A: US (wages + Citizen's Dividend)",
            group="econ_explorer",
            region="US",
            eval_year=2035,
            is_subrow=False,
            is_control=False,
            author_cop_note="38% non-great given align (not COP alone)",
            transfer_share_eval=xfer_pa,
            provenance="econ-explorer plan_a_us (HumShr + UBI/GDP)",
            assumption_note="Assumes permit revenue ($390T in 2035) or GDP growth cuts Debt/GDP to 0.15 [0.08-0.35], Distrust 0.65 [0.50-0.82]; at fixed 2025 Debt/Distrust, PSI is 156.",
            bands=make_us_bands(
                rw_pa_tot,
                rw_pa_tot,
                rw_pa_tot,
                debt_anchors={
                    "low": {2031: 1.28, 2032: 0.35, 2035: 0.08},
                    "central": {2031: 1.30, 2032: 0.55, 2035: 0.15},
                    "high": {2031: 1.35, 2032: 0.80, 2035: 0.35},
                },
                dist_anchors={
                    "low": {2031: 0.76, 2035: 0.50},
                    "central": {2031: 0.80, 2035: 0.65},
                    "high": {2031: 0.84, 2035: 0.82},
                },
            ),
            worker_rel_wage=None,
            const_real_debt=pa_real_debt,
            const_2025_debt=us_const_debt,
            const_2025_distrust=us_const_dist,
        )
    )

    # 2. Sub-row: Plan A (US, Earned Wage Share Only — same Plan A macro, excluding dividend from metric)
    rw_pa_wage, _ = _us_rel_wage_from_econ(years, w_2020, plan_a_us, include_ubi=False)
    rw_pa_wage_w, _ = _us_rel_wage_from_econ(years, w_2020, plan_a_us, include_ubi=False, worker_only=True)
    scenarios.append(
        ScenarioSpec(
            key="plan_a_us_wage_only",
            label="Plan A: US (earned wage share only)",
            group="econ_explorer",
            region="US",
            eval_year=2035,
            is_subrow=True,
            is_control=False,
            author_cop_note="38% non-great given align",
            transfer_share_eval=0.0,
            provenance="econ-explorer plan_a_us (HumShr only; 54.4%->8.5%)",
            assumption_note="Same Plan A macro and Debt/Distrust, omitting dividend from RelWage (91% of wages+dividend is state transfer; excludes asset income). Per-worker wage gives 68.",
            bands=make_us_bands(
                rw_pa_wage,
                rw_pa_wage,
                rw_pa_wage,
                debt_anchors={
                    "low": {2031: 1.28, 2032: 0.35, 2035: 0.08},
                    "central": {2031: 1.30, 2032: 0.55, 2035: 0.15},
                    "high": {2031: 1.35, 2032: 0.80, 2035: 0.35},
                },
                dist_anchors={
                    "low": {2031: 0.76, 2035: 0.50},
                    "central": {2031: 0.80, 2035: 0.65},
                    "high": {2031: 0.84, 2035: 0.82},
                },
            ),
            worker_rel_wage=rw_pa_wage_w,
            const_real_debt=pa_real_debt,
            const_2025_debt=us_const_debt,
            const_2025_distrust=us_const_dist,
        )
    )

    # 3. Sub-row: Plan A (US, No Permit Tax / No Dividend — p. 17 tax-base warning, deficit-spiral debt prior)
    scenarios.append(
        ScenarioSpec(
            key="plan_a_us_no_reform",
            label="Plan A: US (no permit tax, deficit-spiral debt, p. 17)",
            group="econ_explorer",
            region="US",
            eval_year=2035,
            is_subrow=True,
            is_control=False,
            author_cop_note="n/a",
            transfer_share_eval=0.0,
            provenance="econ-explorer plan_a_us HumShr (holds Plan A LFP fixed) + p. 17 tax-base warning",
            assumption_note="Deficit-spiral prior Debt/GDP 1.95 [1.60-2.40], Distrust 0.90 [0.82-0.96]. If real debt stays fixed at $37.3T as GDP grows 11x, Debt/GDP=0.11 and PSI=143.",
            bands=make_us_bands(
                rw_pa_wage,
                rw_pa_wage,
                rw_pa_wage,
                debt_anchors={
                    "low": {2030: 1.30, 2035: 1.60},
                    "central": {2030: 1.35, 2035: 1.95},
                    "high": {2030: 1.42, 2035: 2.40},
                },
                dist_anchors={
                    "low": {2030: 0.79, 2035: 0.82},
                    "central": {2030: 0.82, 2035: 0.90},
                    "high": {2030: 0.85, 2035: 0.96},
                },
            ),
            worker_rel_wage=rw_pa_wage_w,
            const_real_debt=pa_real_debt,
            const_2025_debt=us_const_debt,
            const_2025_distrust=us_const_dist,
        )
    )

    # 4. Plan D: Race / AI 2040 Default World (US) — exact econ-explorer default_world_us
    rw_def_us, _ = _us_rel_wage_from_econ(years, w_2020, default_us, include_ubi=False)
    rw_def_us_w, _ = _us_rel_wage_from_econ(years, w_2020, default_us, include_ubi=False, worker_only=True)
    rw_def_us = np.where(np.isnan(rw_def_us), rw_def_us[years == 2034][0], rw_def_us)
    rw_def_us_w = np.where(np.isnan(rw_def_us_w), rw_def_us_w[years == 2034][0], rw_def_us_w)
    scenarios.append(
        ScenarioSpec(
            key="plan_d_race_us",
            label="Plan D: Race / AI 2040 Default World (US)",
            group="econ_explorer",
            region="US",
            eval_year=2031,
            is_subrow=False,
            is_control=False,
            author_cop_note="35% extreme COP given align",
            transfer_share_eval=0.0,
            provenance="econ-explorer default_world_us (AI 2040 p. 85 shifts AI 2027 takeoff to 2030)",
            assumption_note="Evaluated 2031 (same-year control=203; HumShr hits 0.01% in 2032, below w=0.05 cutoff). Deficit prior Debt/GDP=1.45; fixed $37.3T real debt on $139.5T Y gives PSI=84.",
            bands=make_us_bands(
                rw_def_us,
                rw_def_us,
                rw_def_us,
                debt_anchors={
                    "low": {2030: 1.28, 2031: 1.30, 2035: 1.55},
                    "central": {2030: 1.32, 2031: 1.45, 2035: 1.90},
                    "high": {2030: 1.38, 2031: 1.65, 2035: 2.40},
                },
                dist_anchors={
                    "low": {2030: 0.78, 2031: 0.78, 2035: 0.85},
                    "central": {2030: 0.82, 2031: 0.85, 2035: 0.92},
                    "high": {2030: 0.86, 2031: 0.92, 2035: 0.96},
                },
            ),
            worker_rel_wage=rw_def_us_w,
            const_real_debt=def_real_debt,
            const_2025_debt=us_const_debt,
            const_2025_distrust=us_const_dist,
        )
    )

    # 5. Plan A (Rest of World — counterfactual foreign-aid-only allocation on RoW aggregate)
    rw_row_aid, xfer_row_aid = _row_rel_wage_from_econ(years, plan_a_row, mode="aid_only")
    scenarios.append(
        ScenarioSpec(
            key="plan_a_row_aid_only",
            label="Plan A: RoW aggregate (counterfactual: foreign aid only)",
            group="econ_explorer",
            region="RoW",
            eval_year=2035,
            is_subrow=False,
            is_control=False,
            author_cop_note="n/a",
            transfer_share_eval=xfer_row_aid,
            provenance="econ-explorer plan_a_row (HumShr + US/CN aid; excludes domestic permit UBI)",
            assumption_note="Not US-calibrated; ratio is vs own 2025 baseline (5.33x). Single RoW aggregate with US+CN aid ($14.5K/adult, 10.5% of Y) and Debt/GDP prior 0.65->1.05 [0.80-1.35].",
            bands={
                b: {
                    "rel_wage": rw_row_aid,
                    "debt": _interp(years, debt_a),
                    "distrust": _interp(years, dist_a),
                    "urb": row_urb,
                    "a20": row_a20,
                }
                for b, debt_a, dist_a in [
                    ("low", {2020: 0.60, 2025: 0.65, 2035: 0.80}, {2020: 0.70, 2025: 0.72, 2035: 0.74}),
                    ("central", {2020: 0.60, 2025: 0.65, 2035: 1.05}, {2020: 0.70, 2025: 0.72, 2035: 0.84}),
                    ("high", {2020: 0.60, 2025: 0.65, 2035: 1.35}, {2020: 0.70, 2025: 0.72, 2035: 0.92}),
                ]
            },
        )
    )

    # 6. Sub-row: Plan A (Rest of World — full RoW aggregate including domestic treaty permit UBI)
    rw_row_full, xfer_row_full = _row_rel_wage_from_econ(years, plan_a_row, mode="full_treaty")
    scenarios.append(
        ScenarioSpec(
            key="plan_a_row_full_treaty",
            label="Plan A: RoW aggregate (with domestic permit UBI)",
            group="econ_explorer",
            region="RoW",
            eval_year=2035,
            is_subrow=True,
            is_control=False,
            author_cop_note="n/a",
            transfer_share_eval=xfer_row_full,
            provenance="econ-explorer plan_a_row (HumShr + full domestic permit UBI)",
            assumption_note="Ratio is vs own 2025 baseline (0.52x). Counterfactual assuming full 45% RoW permit pool ($103.6K/adult UBI) is redistributed and Debt/GDP falls to 0.25 [0.15-0.45].",
            bands={
                b: {
                    "rel_wage": rw_row_full,
                    "debt": _interp(years, debt_a),
                    "distrust": _interp(years, dist_a),
                    "urb": row_urb,
                    "a20": row_a20,
                }
                for b, debt_a, dist_a in [
                    ("low", {2020: 0.60, 2025: 0.65, 2031: 0.68, 2035: 0.15}, {2020: 0.70, 2025: 0.72, 2035: 0.55}),
                    ("central", {2020: 0.60, 2025: 0.65, 2031: 0.70, 2035: 0.25}, {2020: 0.70, 2025: 0.72, 2035: 0.68}),
                    ("high", {2020: 0.60, 2025: 0.65, 2031: 0.72, 2035: 0.45}, {2020: 0.70, 2025: 0.72, 2035: 0.80}),
                ]
            },
        )
    )

    # 6b. Sub-row: Resource & energy exporter (e.g., Australia, Canada, Chile — illustrative split)
    # Grounded in AI 2040 economics supplement (8.4x global energy buildout + mining boom) + ILOSTAT/ABS Australia baseline:
    # Earned labor share follows plan_a_row's automation curve, cushioned by +15% GDP commodity-royalty transfers by 2035,
    # keeping Debt/GDP contained (0.45 -> 0.35 [0.20-0.65]) vs service-heavy non-hub deficit stress.
    rw_res = np.zeros(len(years), dtype=float)
    base_row_hum = float(plan_a_row[2025]["human_cog_share"]) + float(plan_a_row[2025]["human_phys_share"])
    royalty_gdp_path = _interp(years, {2020: 0.0, 2025: 0.0, 2029: 0.03, 2032: 0.10, 2035: 0.15})
    for i, yr in enumerate(years):
        y = int(yr)
        if y < 2025:
            rw_res[i] = 0.65
        else:
            r = plan_a_row[y]
            hum = float(r["human_cog_share"]) + float(r["human_phys_share"])
            rw_res[i] = 0.65 * ((hum + royalty_gdp_path[i]) / base_row_hum)
    res_urb = _interp(years, {2020: 0.86, 2025: 0.87, 2035: 0.88})
    res_a20 = _interp(years, {2020: 13.5 / 60.0, 2025: 13.2 / 60.0, 2035: 12.6 / 60.0})
    scenarios.append(
        ScenarioSpec(
            key="plan_a_resource_exporter",
            label="Plan A: Resource exporter (e.g., Australia, illustrative)",
            group="econ_explorer",
            region="RoW",
            eval_year=2035,
            is_subrow=True,
            is_control=False,
            author_cop_note="n/a",
            transfer_share_eval=0.15 / (0.23 + 0.15),
            provenance="Illustrative split: plan_a_row automation + AI 2040 8.4x energy/mining buildout royalties",
            assumption_note="Illustrative (not an Explorer region). Ratio vs own 2025 baseline. Commodity boom cushions Debt/GDP 0.45->0.35 [0.20-0.65] and funds 15% GDP royalty transfers, yet non-human GDP still reaches ~77%.",
            bands={
                b: {
                    "rel_wage": rw_res,
                    "debt": _interp(years, debt_a),
                    "distrust": _interp(years, dist_a),
                    "urb": res_urb,
                    "a20": res_a20,
                }
                for b, debt_a, dist_a in [
                    ("low", {2020: 0.40, 2025: 0.45, 2035: 0.20}, {2020: 0.62, 2025: 0.65, 2035: 0.58}),
                    ("central", {2020: 0.40, 2025: 0.45, 2035: 0.35}, {2020: 0.62, 2025: 0.65, 2035: 0.72}),
                    ("high", {2020: 0.40, 2025: 0.45, 2035: 0.65}, {2020: 0.62, 2025: 0.65, 2035: 0.84}),
                ]
            },
        )
    )

    # 7. Plan S: Shutdown / 2029 Global Moratorium (prose branch, pp. 86-89)
    rw_s_low = _interp(years, {2020: w_2020, 2025: US_W_2025, 2029: 0.550, 2035: 0.53})
    rw_s_cen = _interp(years, {2020: w_2020, 2025: US_W_2025, 2029: 0.550, 2035: 0.49})
    rw_s_high = _interp(years, {2020: w_2020, 2025: US_W_2025, 2029: 0.550, 2035: 0.43})
    scenarios.append(
        ScenarioSpec(
            key="plan_s_shutdown_us",
            label="Plan S: 2029 Global Moratorium (US, prose prior)",
            group="prose_branch",
            region="US",
            eval_year=2035,
            is_subrow=False,
            is_control=False,
            author_cop_note="qualitative: lower near-term, deal-collapse risk",
            transfer_share_eval=0.0,
            provenance="AI 2040 pp. 86-89 (unquantified pause + scaffolding branch)",
            assumption_note="Prose prior (not in Explorer): RelWage 0.49 [0.53-0.43] (~45.5% implied HumShr), Debt/GDP 1.45 [1.30-1.60], Distrust 0.80 [0.72-0.88].",
            bands=make_us_bands(
                rw_s_low,
                rw_s_cen,
                rw_s_high,
                debt_anchors={
                    "low": {2030: 1.26, 2035: 1.30},
                    "central": {2030: 1.32, 2035: 1.45},
                    "high": {2030: 1.38, 2035: 1.60},
                },
                dist_anchors={
                    "low": {2030: 0.76, 2035: 0.72},
                    "central": {2030: 0.79, 2035: 0.80},
                    "high": {2030: 0.83, 2035: 0.88},
                },
            ),
            const_2025_debt=us_const_debt,
            const_2025_distrust=us_const_dist,
        )
    )

    # 8. Plan B: Sabotage / Nationalized US Project (prose branch, pp. 78-80; forks to handoff/war in 2031)
    rw_b_low = _interp(years, {2020: w_2020, 2025: US_W_2025, 2030: 0.547, 2035: 0.40})
    rw_b_cen = _interp(years, {2020: w_2020, 2025: US_W_2025, 2030: 0.547, 2035: 0.30})
    rw_b_high = _interp(years, {2020: w_2020, 2025: US_W_2025, 2030: 0.547, 2035: 0.18})
    scenarios.append(
        ScenarioSpec(
            key="plan_b_sabotage_us",
            label="Plan B: Sabotage / Nationalized Project (US, prose prior)",
            group="prose_branch",
            region="US",
            eval_year=2035,
            is_subrow=False,
            is_control=False,
            author_cop_note="35% extreme COP given align",
            transfer_share_eval=0.0,
            provenance="AI 2040 pp. 78-80 (forks to handoff/war in 2031; 2035 conditional)",
            assumption_note="Conditional prose prior (not in Explorer): RelWage 0.30 [0.40-0.18] with no permit dividend; war/subsidy Debt/GDP 1.85 [1.55-2.25], secrecy Distrust 0.88 [0.80-0.95].",
            bands=make_us_bands(
                rw_b_low,
                rw_b_cen,
                rw_b_high,
                debt_anchors={
                    "low": {2030: 1.32, 2035: 1.55},
                    "central": {2030: 1.38, 2035: 1.85},
                    "high": {2030: 1.45, 2035: 2.25},
                },
                dist_anchors={
                    "low": {2030: 0.79, 2035: 0.80},
                    "central": {2030: 0.83, 2035: 0.88},
                    "high": {2030: 0.88, 2035: 0.95},
                },
            ),
            const_2025_debt=us_const_debt,
            const_2025_distrust=us_const_dist,
        )
    )

    # 9. Control: US Baseline Continuation using EXACT fitted PSI2020.R linear slopes from 2025
    rw_slope = float(hist["rw_slope"])       # -0.01070 / yr
    debt_slope = float(hist["debt_slope"])   # +0.01424 / yr
    dist_slope = float(hist["dist_slope"])   # +0.00371 / yr
    w_base_35 = US_W_2025 + 10.0 * rw_slope       # 0.478
    d_base_35 = US_DEBT_2025 + 10.0 * debt_slope  # 1.362
    t_base_35 = US_DIST_2025 + 10.0 * dist_slope  # 0.817

    rw_base_low = _interp(years, {2020: w_2020, 2025: US_W_2025, 2035: w_base_35 + 0.04})
    rw_base_cen = _interp(years, {2020: w_2020, 2025: US_W_2025, 2035: w_base_35})
    rw_base_high = _interp(years, {2020: w_2020, 2025: US_W_2025, 2035: w_base_35 - 0.04})
    scenarios.append(
        ScenarioSpec(
            key="baseline_no_ai",
            label="US Baseline Continuation (fitted PSI2020.R slopes, control)",
            group="control",
            region="US",
            eval_year=2035,
            is_subrow=False,
            is_control=True,
            author_cop_note="n/a",
            transfer_share_eval=0.0,
            provenance="Exact PSI2020.R fitted slopes (1960-2011 w, 1980-2012 debt & distrust)",
            assumption_note=f"Control using fitted linear slopes from 2025: RelWage {w_base_35:.3f} (+/-0.04), Debt/GDP {d_base_35:.2f} (+/-0.10), Distrust {t_base_35:.2f} (+/-0.05).",
            bands=make_us_bands(
                rw_base_low,
                rw_base_cen,
                rw_base_high,
                debt_anchors={
                    "low": {2035: d_base_35 - 0.10},
                    "central": {2035: d_base_35},
                    "high": {2035: d_base_35 + 0.10},
                },
                dist_anchors={
                    "low": {2035: t_base_35 - 0.05},
                    "central": {2035: t_base_35},
                    "high": {2035: t_base_35 + 0.05},
                },
            ),
            const_2025_debt=us_const_debt,
            const_2025_distrust=us_const_dist,
        )
    )

    return scenarios


def _region_inits(hist: dict[str, np.ndarray | float], region: str) -> tuple[float, float]:
    if region == "US":
        return float(hist["elite"][-1]), float(hist["eps0"])
    # For RoW (not calibrated on 1945 US): normalize epsilon[2020] = 1.0 exactly
    e_2020_row = 1.50
    eps0_row = (1.0 - 0.5 * 0.65) / e_2020_row
    return e_2020_row, eps0_row


def evaluate_all(
    hist: dict[str, np.ndarray | float],
    scenarios: list[ScenarioSpec],
    *,
    elite_mode: EliteMode = "exact",
) -> dict[str, dict[str, dict[str, np.ndarray]]]:
    """Run Turchin's PSI forward for every scenario across low / central / high bands."""
    out: dict[str, dict[str, dict[str, np.ndarray]]] = {}
    for sc in scenarios:
        e_init, eps0 = _region_inits(hist, sc.region)
        out[sc.key] = {}
        for band_name in ("low", "central", "high"):
            b = sc.bands[band_name]
            out[sc.key][band_name] = simulate_psi(
                YEARS_2020_2035,
                b["rel_wage"],
                b["debt"],
                b["distrust"],
                b["urb"],
                b["a20"],
                e_init=e_init,
                eps0=eps0,
                elite_mode=elite_mode,
            )
    return out


def evaluate_structural_sensitivities(
    hist: dict[str, np.ndarray | float],
    scenarios: list[ScenarioSpec],
) -> dict[str, dict[str, dict[str, np.ndarray] | None]]:
    """Run targeted structural sensitivity checks on central paths:
      - worker_wage: per-employed-worker wage (HumShr / LFP) instead of per-adult HumShr
      - const_real_debt: fixed 2025 real US debt ($37.3T) diluted by Explorer GDP growth
      - fixed_2025_fiscal: fixed 2025 Debt/GDP (1.22) and Distrust (0.78)
    """
    out: dict[str, dict[str, dict[str, np.ndarray] | None]] = {}
    for sc in scenarios:
        e_init, eps0 = _region_inits(hist, sc.region)
        c = sc.bands["central"]
        res: dict[str, dict[str, np.ndarray] | None] = {
            "worker_wage": None,
            "const_real_debt": None,
            "fixed_2025_fiscal": None,
        }
        if sc.worker_rel_wage is not None:
            res["worker_wage"] = simulate_psi(
                YEARS_2020_2035,
                sc.worker_rel_wage,
                c["debt"],
                c["distrust"],
                c["urb"],
                c["a20"],
                e_init=e_init,
                eps0=eps0,
                elite_mode="exact",
            )
        if sc.const_real_debt is not None:
            res["const_real_debt"] = simulate_psi(
                YEARS_2020_2035,
                c["rel_wage"],
                sc.const_real_debt,
                c["distrust"],
                c["urb"],
                c["a20"],
                e_init=e_init,
                eps0=eps0,
                elite_mode="exact",
            )
        if sc.const_2025_debt is not None and sc.const_2025_distrust is not None:
            res["fixed_2025_fiscal"] = simulate_psi(
                YEARS_2020_2035,
                c["rel_wage"],
                sc.const_2025_debt,
                sc.const_2025_distrust,
                c["urb"],
                c["a20"],
                e_init=e_init,
                eps0=eps0,
                elite_mode="exact",
            )
        out[sc.key] = res
    return out

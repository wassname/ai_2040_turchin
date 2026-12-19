"""Scenario definitions mapped strictly from published AI 2040 and AI 2027 sources.

Sources:
  - data/interim/econ_explorer_outputs.json (exported from ai-2040.com/econ-explorer)
  - data/raw/ai2040/ai-2040-plan-a.md (Plan A pp. 17-28; Plans B, C, D, S pp. 78-89)
  - data/raw/ai2040/plans_comparison.xlsx (author P(extreme COP | alignment) estimates)
  - data/raw/ai2027/ai-2027-{main,race,slowdown}.md (OpenBrain net approval -35%, power concentration)

Every unpublished input (Debt/GDP, Distrust, and wage share in prose-only branches B and S)
carries explicit Low-stress / Central / High-stress uncertainty paths.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .turchin import EliteMode, simulate_psi

YEARS_2020_2035 = np.arange(2020, 2036, dtype=int)

# 2020->2025 US macro bridge anchored to Turchin 2020 endpoints and 2025 actuals:
#   w[2025] = 0.585 (US labor share ~54.4% in PARAMS_US vs 56% in 2020; Turchin linear trend gives 0.548)
#   Debt/GDP[2025] = 1.22 (FRED GFDEGDQ188S federal debt/GDP ~122%)
#   Distrust[2025] = 0.78 (Pew Research US government distrust ~78%)
US_W_2025 = 0.585
US_DEBT_2025 = 1.22
US_DIST_2025 = 0.78


@dataclass(frozen=True)
class ScenarioSpec:
    key: str
    label: str
    group: str  # "econ_explorer", "prose_branch", "control"
    region: str  # "US" or "RoW"
    eval_year: int  # 2035 for most; 2031 for Plan D (domain breaks in 2032)
    is_subrow: bool
    is_control: bool
    p_cop_given_align: str  # Author estimate from plans_comparison.xlsx where published
    transfer_share_eval: float  # Share of adult income from state transfers at eval_year
    provenance: str
    assumption_note: str
    # Uncertainty bands: keys "low", "central", "high" (low = lower PSI stress, high = higher PSI stress)
    bands: dict[str, dict[str, np.ndarray]]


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
    """Construct all published AI 2040 / AI 2027 scenarios plus control baseline."""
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

    # Shared RoW demographic paths (non-hub developing/middle-income baseline; UN WPP 2025-2035)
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
    scenarios.append(
        ScenarioSpec(
            key="plan_a_us_total",
            label="Plan A: US (wages + Citizen's Dividend)",
            group="econ_explorer",
            region="US",
            eval_year=2035,
            is_subrow=False,
            is_control=False,
            p_cop_given_align="38% non-great|align",
            transfer_share_eval=xfer_pa,
            provenance="econ-explorer plan_a_us (HumShr + UBI/GDP)",
            assumption_note="Published permit tax ($52T in 2032, $390T in 2035) cuts Debt/GDP to 0.15 [0.08-0.35]; Distrust prior 0.65 [0.50-0.82].",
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
        )
    )

    # 2. Sub-row: Plan A (US, Earned Wage Share Only — isolating citizen economic leverage)
    rw_pa_wage, _ = _us_rel_wage_from_econ(years, w_2020, plan_a_us, include_ubi=False)
    scenarios.append(
        ScenarioSpec(
            key="plan_a_us_wage_only",
            label="Plan A: US (earned wage share only)",
            group="econ_explorer",
            region="US",
            eval_year=2035,
            is_subrow=True,
            is_control=False,
            p_cop_given_align="38% non-great|align",
            transfer_share_eval=0.0,
            provenance="econ-explorer plan_a_us (HumShr only; 54.4%->8.5%)",
            assumption_note="Holds Plan A Debt/GDP and Distrust fixed; removes Citizen's Dividend from RelWage to isolate earned bargaining power (91% transfer-dependent in 2035).",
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
        )
    )

    # 3. Sub-row: Plan A (US, No Permit Tax / No Dividend — p. 17 tax-base collapse warning)
    scenarios.append(
        ScenarioSpec(
            key="plan_a_us_no_reform",
            label="Plan A: US (no permit tax / no dividend, p. 17)",
            group="econ_explorer",
            region="US",
            eval_year=2035,
            is_subrow=True,
            is_control=False,
            p_cop_given_align="n/a",
            transfer_share_eval=0.0,
            provenance="econ-explorer plan_a_us HumShr + AI 2040 p. 17 tax warning",
            assumption_note="Same HumShr collapse (54.4%->8.5%) without permit tax reform; Debt/GDP rises to 1.95 [1.60-2.40], Distrust to 0.90 [0.82-0.96].",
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
        )
    )

    # 4. Plan A (Rest of World — non-hub nations receiving foreign aid only)
    rw_row_aid, xfer_row_aid = _row_rel_wage_from_econ(years, plan_a_row, mode="aid_only")
    scenarios.append(
        ScenarioSpec(
            key="plan_a_row_aid_only",
            label="Plan A: Rest of World (non-hub, foreign aid only)",
            group="econ_explorer",
            region="RoW",
            eval_year=2035,
            is_subrow=False,
            is_control=False,
            p_cop_given_align="n/a",
            transfer_share_eval=xfer_row_aid,
            provenance="econ-explorer plan_a_row (HumShr + US/CN aid; no domestic permits)",
            assumption_note="US+CN aid is $14.5K/adult (10.5% of RoW GDP) in 2035 while HumShr drops 59.9%->22.8% (4.4% by 2037); Debt/GDP prior 0.65->1.05 [0.80-1.35].",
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

    # 5. Sub-row: Plan A (Rest of World — permit-holding treaty hubs with full domestic UBI)
    rw_row_full, xfer_row_full = _row_rel_wage_from_econ(years, plan_a_row, mode="full_treaty")
    scenarios.append(
        ScenarioSpec(
            key="plan_a_row_full_treaty",
            label="Plan A: Rest of World (treaty hubs w/ domestic permits)",
            group="econ_explorer",
            region="RoW",
            eval_year=2035,
            is_subrow=True,
            is_control=False,
            p_cop_given_align="n/a",
            transfer_share_eval=xfer_row_full,
            provenance="econ-explorer plan_a_row (HumShr + full domestic permit UBI)",
            assumption_note="Assumes domestic 45% treaty permit revenue ($103.6K/adult UBI in 2035) is collected and redistributed; Debt/GDP falls to 0.25 [0.15-0.45].",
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

    # 6. Plan D: Race / AI 2027 Default World (US) — exact econ-explorer default_world_us
    rw_def_us, _ = _us_rel_wage_from_econ(years, w_2020, default_us, include_ubi=False)
    # Fill 2035 with 2034 singularity value (0.0001) so arrays have uniform length; eval_year=2031
    rw_def_us = np.where(np.isnan(rw_def_us), rw_def_us[years == 2034][0], rw_def_us)
    scenarios.append(
        ScenarioSpec(
            key="plan_d_race_us",
            label="Plan D: Race / AI 2027 Default World (US)",
            group="econ_explorer",
            region="US",
            eval_year=2031,
            is_subrow=False,
            is_control=False,
            p_cop_given_align="35%",
            transfer_share_eval=0.0,
            provenance="econ-explorer default_world_us (HumShr 54.4%->21.2% in 2031, 0.01% in 2032)",
            assumption_note="Evaluated at 2031 (last valid year before HumShr hits 0.01% in 2032 and breaks PSI domain); no UBI, Debt/GDP 1.45 [1.30-1.65], Distrust 0.85 [0.78-0.92].",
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
        )
    )

    # 7. Plan B: Sabotage / Nationalized US Project (prose branch, pp. 78-80)
    rw_b_low = _interp(years, {2020: w_2020, 2025: US_W_2025, 2030: 0.547, 2035: 0.40})
    rw_b_cen = _interp(years, {2020: w_2020, 2025: US_W_2025, 2030: 0.547, 2035: 0.30})
    rw_b_high = _interp(years, {2020: w_2020, 2025: US_W_2025, 2030: 0.547, 2035: 0.18})
    scenarios.append(
        ScenarioSpec(
            key="plan_b_sabotage_us",
            label="Plan B: Sabotage / Nationalized Project (US, prose branch)",
            group="prose_branch",
            region="US",
            eval_year=2035,
            is_subrow=False,
            is_control=False,
            p_cop_given_align="35%",
            transfer_share_eval=0.0,
            provenance="AI 2040 pp. 78-80 + plans_comparison.xlsx (not in econ-explorer)",
            assumption_note="Prose-mapped prior: military/R&D priority slows civilian automation vs Plan D (w 0.30 [0.40-0.18]) with no permit dividend; war/subsidy Debt/GDP 1.85 [1.55-2.25], secrecy Distrust 0.88 [0.80-0.95].",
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
        )
    )

    # 8. Plan S: Shutdown / 2029 Global Moratorium (prose branch, pp. 86-89)
    rw_s_low = _interp(years, {2020: w_2020, 2025: US_W_2025, 2029: 0.550, 2035: 0.53})
    rw_s_cen = _interp(years, {2020: w_2020, 2025: US_W_2025, 2029: 0.550, 2035: 0.49})
    rw_s_high = _interp(years, {2020: w_2020, 2025: US_W_2025, 2029: 0.550, 2035: 0.43})
    scenarios.append(
        ScenarioSpec(
            key="plan_s_shutdown_us",
            label="Plan S: 2029 Global Moratorium (US, prose branch)",
            group="prose_branch",
            region="US",
            eval_year=2035,
            is_subrow=False,
            is_control=False,
            p_cop_given_align="low (near-term); deal collapse risk",
            transfer_share_eval=0.0,
            provenance="AI 2040 pp. 86-89 (automation frontier frozen at 2029 20% level)",
            assumption_note="Prose-mapped prior: scaffolding gently lowers w to 0.49 [0.53-0.43] preserving human labor share; baseline Debt/GDP 1.45 [1.30-1.60], Distrust 0.80 [0.72-0.88].",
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
        )
    )

    # 9. Control: US Baseline Continuation (No AI Shock — Turchin PSI2020.R linear trends)
    rw_base_low = _interp(years, {2020: w_2020, 2025: US_W_2025, 2035: 0.54})
    rw_base_cen = _interp(years, {2020: w_2020, 2025: US_W_2025, 2035: 0.50})
    rw_base_high = _interp(years, {2020: w_2020, 2025: US_W_2025, 2035: 0.46})
    scenarios.append(
        ScenarioSpec(
            key="baseline_no_ai",
            label="US Baseline Continuation (no AI shock, control)",
            group="control",
            region="US",
            eval_year=2035,
            is_subrow=False,
            is_control=True,
            p_cop_given_align="n/a",
            transfer_share_eval=0.0,
            provenance="Turchin PSI2020.R 1960-2011 / 1980-2012 linear slopes",
            assumption_note="Control trajectory without AI displacement or permit taxes: w drifts to 0.50 [0.54-0.46], Debt/GDP to 1.45 [1.35-1.55], Distrust to 0.82 [0.76-0.86].",
            bands=make_us_bands(
                rw_base_low,
                rw_base_cen,
                rw_base_high,
                debt_anchors={
                    "low": {2030: 1.28, 2035: 1.35},
                    "central": {2030: 1.33, 2035: 1.45},
                    "high": {2030: 1.38, 2035: 1.55},
                },
                dist_anchors={
                    "low": {2030: 0.77, 2035: 0.76},
                    "central": {2030: 0.80, 2035: 0.82},
                    "high": {2030: 0.82, 2035: 0.86},
                },
            ),
        )
    )

    return scenarios


def evaluate_all(
    hist: dict[str, np.ndarray | float],
    scenarios: list[ScenarioSpec],
    *,
    elite_mode: EliteMode = "exact",
) -> dict[str, dict[str, dict[str, np.ndarray]]]:
    """Run Turchin's PSI forward for every scenario across low / central / high bands."""
    e_2020_us = float(hist["elite"][-1])
    eps0_us = float(hist["eps0"])
    # For RoW (not calibrated on 1945 US), anchor e[2020]=1.50 and eps0=0.675 (1 - 0.5*0.65)
    e_2020_row = 1.50
    eps0_row = 1.0 - 0.5 * 0.65

    out: dict[str, dict[str, dict[str, np.ndarray]]] = {}
    for sc in scenarios:
        e_init = e_2020_us if sc.region == "US" else e_2020_row
        eps0 = eps0_us if sc.region == "US" else eps0_row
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

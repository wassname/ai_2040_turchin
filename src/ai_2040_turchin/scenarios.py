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

YEARS_2020_2040 = np.arange(2020, 2041, dtype=int)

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
    share_rel_wage: np.ndarray | None = None
    earned_rel_wage: np.ndarray | None = None
    const_real_debt: np.ndarray | None = None
    const_2025_debt: np.ndarray | None = None
    const_2025_distrust: np.ndarray | None = None


def _interp(years: np.ndarray, anchors: dict[int, float]) -> np.ndarray:
    xs = np.array(sorted(anchors.keys()), dtype=float)
    ys = np.array([anchors[int(x)] for x in xs], dtype=float)
    return np.interp(years.astype(float), xs, ys)


def _econ_year_map(econ: dict, series_key: str) -> dict[int, dict]:
    return {int(r["year"]): r for r in econ[series_key]["rows"]}


def _transfer_gdp(years: np.ndarray, econ_rows: dict[int, dict], kind: str) -> np.ndarray:
    """Transfers paid to adults as a share of GDP: 'none', 'dividend' (Explorer UBI) or 'aid' (US + China aid received)."""
    out = np.full(len(years), np.nan)
    for i, yr in enumerate(years):
        r = econ_rows.get(int(yr))
        if r is None:
            continue
        if kind == "none":
            out[i] = 0.0
        elif kind == "dividend":
            out[i] = float(r.get("ubi_per_person") or 0.0) * float(r["WorkingAgePop"]) / float(r["Y"])
        elif kind == "aid":
            out[i] = (float(r["foreign_aid_in_us"]) + float(r["foreign_aid_in_china"])) / float(r["Y"])
        else:
            raise ValueError(kind)
    return out


def _rel_wage_paths(
    years: np.ndarray,
    econ_rows: dict[int, dict],
    transfer_gdp: np.ndarray,
    *,
    anchor_2025: float,
    pre_2025: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Two RelWage paths scaled so 2025 equals `anchor_2025`.

    typical: income of a typical adult relative to GDP per adult. Turchin used production and
      unskilled wages so that top pay would not count; we pay each employed adult the Explorer's
      physical-worker wage, weight by the share of adults in work, and add transfers. Unlike a
      median this has no cliff when half of adults stop working.
    share: human share of GDP plus transfers (the average adult; counts AI-oversight pay).
    """
    base = econ_rows[2025]
    base_typ = float(base["participation_rate"]) * float(base["wp"]) * float(base["WorkingAgePop"]) / float(base["Y"])
    base_hum = float(base["human_cog_share"]) + float(base["human_phys_share"])
    typical = np.full(len(years), np.nan)
    share = np.full(len(years), np.nan)
    for i, yr in enumerate(years):
        y = int(yr)
        if y < 2025:
            typical[i] = share[i] = pre_2025[i]
            continue
        r = econ_rows.get(y)
        if r is None:
            continue
        typ = float(r["participation_rate"]) * float(r["wp"]) * float(r["WorkingAgePop"]) / float(r["Y"])
        hum = float(r["human_cog_share"]) + float(r["human_phys_share"])
        typical[i] = anchor_2025 * (typ + transfer_gdp[i]) / base_typ
        share[i] = anchor_2025 * (hum + transfer_gdp[i]) / base_hum
    return typical, share


def _transfer_share(econ_rows: dict[int, dict], transfer_gdp: np.ndarray, years: np.ndarray, year: int) -> float:
    """Transfers as a share of the average adult's wages plus transfers in `year`."""
    r = econ_rows[year]
    t = transfer_gdp[years == year][0] * float(r["Y"]) / float(r["WorkingAgePop"])
    return t / (float(r["wage_per_worker"]) + t)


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


def build_scenarios(hist: dict[str, np.ndarray | float], econ_json_path: Path) -> list[ScenarioSpec]:
    """Construct all published AI 2040 / AI 2027 scenarios plus fitted-slope control baseline."""
    econ = json.loads(econ_json_path.read_text(encoding="utf-8"))
    plan_a_us = _econ_year_map(econ, "plan_a_us")
    plan_a_row = _econ_year_map(econ, "plan_a_row")
    default_us = _econ_year_map(econ, "default_world_us")

    years = YEARS_2020_2040
    w_2020 = float(hist["rel_wage"][-1])
    d_2020 = float(hist["debt"][-1])
    t_2020 = float(hist["distrust"][-1])
    u_2020 = float(hist["urb"][-1])
    a_2020 = float(hist["a20"][-1])

    # Shared US demographic paths (2020->2040): US Census aging (A20_29 slowly falling 13.1% -> 12.2%)
    us_urb = _interp(years, {2020: u_2020, 2025: 0.836, 2035: 0.840, 2040: 0.842})
    us_a20 = _interp(years, {2020: a_2020, 2025: 12.8 / 60.0, 2035: 12.5 / 60.0, 2040: 12.2 / 60.0})

    # Fixed-2025 US fiscal/trust paths for isolating pure wage/transfer effects
    us_const_debt = _interp(years, {2020: d_2020, 2025: US_DEBT_2025, 2040: US_DEBT_2025})
    us_const_dist = _interp(years, {2020: t_2020, 2025: US_DIST_2025, 2040: US_DIST_2025})
    pa_real_debt = _us_const_real_debt_ratio(years, d_2020, plan_a_us)
    def_real_debt = _us_const_real_debt_ratio(years, d_2020, default_us)

    # Shared RoW demographic paths (single RoW aggregate; UN WPP 2025-2040)
    row_urb = _interp(years, {2020: 0.56, 2025: 0.58, 2035: 0.62, 2040: 0.64})
    row_a20 = _interp(years, {2020: 16.5 / 60.0, 2025: 16.0 / 60.0, 2035: 15.2 / 60.0, 2040: 14.8 / 60.0})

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

    us_pre = _interp(years, {2020: w_2020, 2025: US_W_2025})
    row_pre = np.full(len(years), 0.65)
    us_div = _transfer_gdp(years, plan_a_us, "dividend")
    us_none = _transfer_gdp(years, plan_a_us, "none")
    rw_pa_tot, rw_pa_tot_s = _rel_wage_paths(years, plan_a_us, us_div, anchor_2025=US_W_2025, pre_2025=us_pre)
    rw_pa_wage, rw_pa_wage_s = _rel_wage_paths(years, plan_a_us, us_none, anchor_2025=US_W_2025, pre_2025=us_pre)

    scenarios: list[ScenarioSpec] = []

    # 1. Plan A (US, Total Income = Wages + Citizen's Dividend)
    xfer_pa = _transfer_share(plan_a_us, us_div, years, 2040)
    scenarios.append(
        ScenarioSpec(
            key="plan_a_us_total",
            label="Plan A: US (wages + Citizen's Dividend)",
            group="econ_explorer",
            region="US",
            eval_year=2040,
            is_subrow=False,
            is_control=False,
            author_cop_note="38% non-great given align (not COP alone)",
            transfer_share_eval=xfer_pa,
            provenance="econ-explorer plan_a_us (HumShr + UBI/GDP through 2040)",
            assumption_note="Assumes permit revenue or GDP growth cuts Debt/GDP to 0.12 [0.05-0.30] by 2040 (0.15 in 2035), Distrust 0.65 [0.50-0.84]; UBI/GDP peaks 89.5% in 2036 then slips to 41.5% in 2040.",
            bands=make_us_bands(
                rw_pa_tot,
                rw_pa_tot,
                rw_pa_tot,
                debt_anchors={
                    "low": {2031: 1.28, 2032: 0.35, 2035: 0.08, 2040: 0.05},
                    "central": {2031: 1.30, 2032: 0.55, 2035: 0.15, 2040: 0.12},
                    "high": {2031: 1.35, 2032: 0.80, 2035: 0.35, 2040: 0.30},
                },
                dist_anchors={
                    "low": {2031: 0.76, 2035: 0.50, 2040: 0.50},
                    "central": {2031: 0.80, 2035: 0.65, 2040: 0.65},
                    "high": {2031: 0.84, 2035: 0.82, 2040: 0.84},
                },
            ),
            share_rel_wage=rw_pa_tot_s,
            earned_rel_wage=rw_pa_wage,
            const_real_debt=pa_real_debt,
            const_2025_debt=us_const_debt,
            const_2025_distrust=us_const_dist,
        )
    )

    # 2. Sub-row: Plan A (US, Earned Wage Share Only — same Plan A macro, excluding dividend from metric)
    scenarios.append(
        ScenarioSpec(
            key="plan_a_us_wage_only",
            label="Plan A: US (earned wage share only)",
            group="econ_explorer",
            region="US",
            eval_year=2040,
            is_subrow=True,
            is_control=False,
            author_cop_note="38% non-great given align",
            transfer_share_eval=0.0,
            provenance="econ-explorer plan_a_us (HumShr only; 54.4%->8.5% in 2035->5.4% in 2040)",
            assumption_note="Same Plan A macro and Debt/Distrust, omitting dividend from RelWage (earned wages fall to 5.4% of GDP by 2040).",
            bands=make_us_bands(
                rw_pa_wage,
                rw_pa_wage,
                rw_pa_wage,
                debt_anchors={
                    "low": {2031: 1.28, 2032: 0.35, 2035: 0.08, 2040: 0.05},
                    "central": {2031: 1.30, 2032: 0.55, 2035: 0.15, 2040: 0.12},
                    "high": {2031: 1.35, 2032: 0.80, 2035: 0.35, 2040: 0.30},
                },
                dist_anchors={
                    "low": {2031: 0.76, 2035: 0.50, 2040: 0.50},
                    "central": {2031: 0.80, 2035: 0.65, 2040: 0.65},
                    "high": {2031: 0.84, 2035: 0.82, 2040: 0.84},
                },
            ),
            share_rel_wage=rw_pa_wage_s,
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
            eval_year=2040,
            is_subrow=True,
            is_control=False,
            author_cop_note="n/a",
            transfer_share_eval=0.0,
            provenance="econ-explorer plan_a_us HumShr (holds Plan A LFP fixed) + p. 17 tax-base warning",
            assumption_note="Deficit-spiral prior Debt/GDP 1.95 (2035) -> 2.30 (2040) [1.85-2.85], Distrust 0.92 [0.85-0.97]. Fixed $37.3T real debt dilutes to ~0% on $8,085T GDP.",
            bands=make_us_bands(
                rw_pa_wage,
                rw_pa_wage,
                rw_pa_wage,
                debt_anchors={
                    "low": {2030: 1.30, 2035: 1.60, 2040: 1.85},
                    "central": {2030: 1.35, 2035: 1.95, 2040: 2.30},
                    "high": {2030: 1.42, 2035: 2.40, 2040: 2.85},
                },
                dist_anchors={
                    "low": {2030: 0.79, 2035: 0.82, 2040: 0.85},
                    "central": {2030: 0.82, 2035: 0.90, 2040: 0.92},
                    "high": {2030: 0.85, 2035: 0.96, 2040: 0.97},
                },
            ),
            share_rel_wage=rw_pa_wage_s,
            const_real_debt=pa_real_debt,
            const_2025_debt=us_const_debt,
            const_2025_distrust=us_const_dist,
        )
    )

    # 4. Plan D: Race / AI 2040 Default World (US) — exact econ-explorer default_world_us
    rw_def_us, rw_def_us_s = _rel_wage_paths(
        years, default_us, _transfer_gdp(years, default_us, "none"), anchor_2025=US_W_2025, pre_2025=us_pre
    )
    rw_def_us = np.where(np.isnan(rw_def_us), rw_def_us[years == 2034][0], rw_def_us)
    rw_def_us_s = np.where(np.isnan(rw_def_us_s), rw_def_us_s[years == 2034][0], rw_def_us_s)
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
            assumption_note="Evaluated 2031 (same-year control=203; HumShr hits 0.01% in 2032, below w=0.05 cutoff). Deficit prior Debt/GDP=1.45; fixed $37.3T real debt on $139.5T Y gives PSI=38.",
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
            share_rel_wage=rw_def_us_s,
            const_real_debt=def_real_debt,
            const_2025_debt=us_const_debt,
            const_2025_distrust=us_const_dist,
        )
    )

    # 5. Plan A (Rest of World — counterfactual foreign-aid-only allocation on RoW aggregate)
    row_aid = _transfer_gdp(years, plan_a_row, "aid")
    row_none = _transfer_gdp(years, plan_a_row, "none")
    rw_row_aid, rw_row_aid_s = _rel_wage_paths(years, plan_a_row, row_aid, anchor_2025=0.65, pre_2025=row_pre)
    rw_row_wage, _ = _rel_wage_paths(years, plan_a_row, row_none, anchor_2025=0.65, pre_2025=row_pre)
    xfer_row_aid = _transfer_share(plan_a_row, row_aid, years, 2040)
    scenarios.append(
        ScenarioSpec(
            key="plan_a_row_aid_only",
            label="Plan A: RoW aggregate (counterfactual: foreign aid only)",
            group="econ_explorer",
            region="RoW",
            eval_year=2040,
            is_subrow=False,
            is_control=False,
            author_cop_note="n/a",
            transfer_share_eval=xfer_row_aid,
            provenance="econ-explorer plan_a_row (HumShr + US/CN aid through 2040; excludes domestic permit UBI)",
            assumption_note="Not US-calibrated; ratio is vs own 2025 baseline. Single RoW aggregate with US+CN aid (10.5% of Y in 2035, 22.3% in 2040) as earned wages fall to 3.2%; Debt/GDP 0.65->1.25 [0.90-1.60].",
            share_rel_wage=rw_row_aid_s,
            earned_rel_wage=rw_row_wage,
            bands={
                b: {
                    "rel_wage": rw_row_aid,
                    "debt": _interp(years, debt_a),
                    "distrust": _interp(years, dist_a),
                    "urb": row_urb,
                    "a20": row_a20,
                }
                for b, debt_a, dist_a in [
                    ("low", {2020: 0.60, 2025: 0.65, 2035: 0.80, 2040: 0.90}, {2020: 0.70, 2025: 0.72, 2035: 0.74, 2040: 0.76}),
                    ("central", {2020: 0.60, 2025: 0.65, 2035: 1.05, 2040: 1.25}, {2020: 0.70, 2025: 0.72, 2035: 0.84, 2040: 0.88}),
                    ("high", {2020: 0.60, 2025: 0.65, 2035: 1.35, 2040: 1.60}, {2020: 0.70, 2025: 0.72, 2035: 0.92, 2040: 0.95}),
                ]
            },
        )
    )

    # 6. Sub-row: Plan A (Rest of World — full RoW aggregate including domestic treaty permit UBI)
    row_div = _transfer_gdp(years, plan_a_row, "dividend")
    rw_row_full, rw_row_full_s = _rel_wage_paths(years, plan_a_row, row_div, anchor_2025=0.65, pre_2025=row_pre)
    xfer_row_full = _transfer_share(plan_a_row, row_div, years, 2040)
    scenarios.append(
        ScenarioSpec(
            key="plan_a_row_full_treaty",
            label="Plan A: RoW aggregate (with domestic permit UBI)",
            group="econ_explorer",
            region="RoW",
            eval_year=2040,
            is_subrow=True,
            is_control=False,
            author_cop_note="n/a",
            transfer_share_eval=xfer_row_full,
            provenance="econ-explorer plan_a_row (HumShr + full domestic permit UBI through 2040)",
            assumption_note="Ratio is vs own 2025 baseline. Counterfactual assuming full 45% RoW permit pool is redistributed and Debt/GDP falls to 0.22 [0.12-0.40] by 2040.",
            share_rel_wage=rw_row_full_s,
            earned_rel_wage=rw_row_wage,
            bands={
                b: {
                    "rel_wage": rw_row_full,
                    "debt": _interp(years, debt_a),
                    "distrust": _interp(years, dist_a),
                    "urb": row_urb,
                    "a20": row_a20,
                }
                for b, debt_a, dist_a in [
                    ("low", {2020: 0.60, 2025: 0.65, 2031: 0.68, 2035: 0.15, 2040: 0.12}, {2020: 0.70, 2025: 0.72, 2035: 0.55, 2040: 0.55}),
                    ("central", {2020: 0.60, 2025: 0.65, 2031: 0.70, 2035: 0.25, 2040: 0.22}, {2020: 0.70, 2025: 0.72, 2035: 0.68, 2040: 0.68}),
                    ("high", {2020: 0.60, 2025: 0.65, 2031: 0.72, 2035: 0.45, 2040: 0.40}, {2020: 0.70, 2025: 0.72, 2035: 0.80, 2040: 0.82}),
                ]
            },
        )
    )

    # 6b. Sub-row: Resource & energy exporter (e.g., Australia, Canada, Chile — illustrative split)
    # Grounded in AI 2040 economics supplement (8.4x global energy buildout + mining boom) + ILOSTAT/ABS Australia baseline:
    # Earned labor share follows plan_a_row's automation curve, cushioned by +15% GDP commodity-royalty transfers by 2035,
    # keeping Debt/GDP contained (0.45 -> 0.35 [0.20-0.65]) vs service-heavy non-hub deficit stress.
    royalty_gdp_path = _interp(years, {2020: 0.0, 2025: 0.0, 2029: 0.03, 2032: 0.10, 2035: 0.15, 2040: 0.15})
    rw_res, rw_res_s = _rel_wage_paths(years, plan_a_row, royalty_gdp_path, anchor_2025=0.65, pre_2025=row_pre)
    res_urb = _interp(years, {2020: 0.86, 2025: 0.87, 2035: 0.88, 2040: 0.89})
    res_a20 = _interp(years, {2020: 13.5 / 60.0, 2025: 13.2 / 60.0, 2035: 12.6 / 60.0, 2040: 12.3 / 60.0})
    scenarios.append(
        ScenarioSpec(
            key="plan_a_resource_exporter",
            label="Plan A: Resource exporter (e.g., Australia, illustrative)",
            group="econ_explorer",
            region="RoW",
            eval_year=2040,
            is_subrow=True,
            is_control=False,
            author_cop_note="n/a",
            transfer_share_eval=0.15 / (0.0323 + 0.15),
            provenance="Illustrative split: plan_a_row automation + AI 2040 8.4x energy/mining buildout royalties",
            assumption_note="Illustrative (not an Explorer region). Ratio vs own 2025 baseline. Commodity boom cushions Debt/GDP 0.45->0.32 [0.18-0.65] and funds 15% GDP royalty transfers, yet earned wages still drop to 3.2% by 2040.",
            share_rel_wage=rw_res_s,
            earned_rel_wage=rw_row_wage,
            bands={
                b: {
                    "rel_wage": rw_res,
                    "debt": _interp(years, debt_a),
                    "distrust": _interp(years, dist_a),
                    "urb": res_urb,
                    "a20": res_a20,
                }
                for b, debt_a, dist_a in [
                    ("low", {2020: 0.40, 2025: 0.45, 2035: 0.20, 2040: 0.18}, {2020: 0.62, 2025: 0.65, 2035: 0.58, 2040: 0.60}),
                    ("central", {2020: 0.40, 2025: 0.45, 2035: 0.35, 2040: 0.32}, {2020: 0.62, 2025: 0.65, 2035: 0.72, 2040: 0.76}),
                    ("high", {2020: 0.40, 2025: 0.45, 2035: 0.65, 2040: 0.65}, {2020: 0.62, 2025: 0.65, 2035: 0.84, 2040: 0.88}),
                ]
            },
        )
    )

    # 7. Plan S: Shutdown / 2029 Global Moratorium (prose branch, pp. 86-89)
    rw_s_low = _interp(years, {2020: w_2020, 2025: US_W_2025, 2029: 0.550, 2035: 0.53, 2040: 0.51})
    rw_s_cen = _interp(years, {2020: w_2020, 2025: US_W_2025, 2029: 0.550, 2035: 0.49, 2040: 0.46})
    rw_s_high = _interp(years, {2020: w_2020, 2025: US_W_2025, 2029: 0.550, 2035: 0.43, 2040: 0.39})
    scenarios.append(
        ScenarioSpec(
            key="plan_s_shutdown_us",
            label="Plan S: 2029 Global Moratorium (US, prose prior)",
            group="prose_branch",
            region="US",
            eval_year=2040,
            is_subrow=False,
            is_control=False,
            author_cop_note="qualitative: lower near-term, deal-collapse risk",
            transfer_share_eval=0.0,
            provenance="AI 2040 pp. 86-89 (unquantified pause + scaffolding branch)",
            assumption_note="Prose prior (not in Explorer): RelWage 0.49 (2035) -> 0.46 (2040) [0.51-0.39] (~42.8% implied HumShr), Debt/GDP 1.52 [1.34-1.72], Distrust 0.82 [0.72-0.90].",
            bands=make_us_bands(
                rw_s_low,
                rw_s_cen,
                rw_s_high,
                debt_anchors={
                    "low": {2030: 1.26, 2035: 1.30, 2040: 1.34},
                    "central": {2030: 1.32, 2035: 1.45, 2040: 1.52},
                    "high": {2030: 1.38, 2035: 1.60, 2040: 1.72},
                },
                dist_anchors={
                    "low": {2030: 0.76, 2035: 0.72, 2040: 0.72},
                    "central": {2030: 0.79, 2035: 0.80, 2040: 0.82},
                    "high": {2030: 0.83, 2035: 0.88, 2040: 0.90},
                },
            ),
            const_2025_debt=us_const_debt,
            const_2025_distrust=us_const_dist,
        )
    )

    # 8. Plan B: Sabotage / Nationalized US Project (prose branch, pp. 78-80; forks to handoff/war in 2031)
    rw_b_low = _interp(years, {2020: w_2020, 2025: US_W_2025, 2030: 0.547, 2035: 0.40, 2040: 0.35})
    rw_b_cen = _interp(years, {2020: w_2020, 2025: US_W_2025, 2030: 0.547, 2035: 0.30, 2040: 0.24})
    rw_b_high = _interp(years, {2020: w_2020, 2025: US_W_2025, 2030: 0.547, 2035: 0.18, 2040: 0.12})
    scenarios.append(
        ScenarioSpec(
            key="plan_b_sabotage_us",
            label="Plan B: Sabotage / Nationalized Project (US, prose prior)",
            group="prose_branch",
            region="US",
            eval_year=2040,
            is_subrow=False,
            is_control=False,
            author_cop_note="35% extreme COP given align",
            transfer_share_eval=0.0,
            provenance="AI 2040 pp. 78-80 (forks to handoff/war in 2031; 2035-2040 conditional)",
            assumption_note="Conditional prose prior (not in Explorer): RelWage 0.30 (2035) -> 0.24 (2040) [0.35-0.12] with no permit dividend; Debt/GDP 2.05 [1.70-2.55], Distrust 0.90 [0.82-0.96].",
            bands=make_us_bands(
                rw_b_low,
                rw_b_cen,
                rw_b_high,
                debt_anchors={
                    "low": {2030: 1.32, 2035: 1.55, 2040: 1.70},
                    "central": {2030: 1.38, 2035: 1.85, 2040: 2.05},
                    "high": {2030: 1.45, 2035: 2.25, 2040: 2.55},
                },
                dist_anchors={
                    "low": {2030: 0.79, 2035: 0.80, 2040: 0.82},
                    "central": {2030: 0.83, 2035: 0.88, 2040: 0.90},
                    "high": {2030: 0.88, 2035: 0.95, 2040: 0.96},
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
    w_base_40 = US_W_2025 + 15.0 * rw_slope       # 0.425
    d_base_40 = US_DEBT_2025 + 15.0 * debt_slope  # 1.434
    t_base_40 = US_DIST_2025 + 15.0 * dist_slope  # 0.836

    rw_base_low = _interp(years, {2020: w_2020, 2025: US_W_2025, 2035: w_base_35 + 0.04, 2040: w_base_40 + 0.05})
    rw_base_cen = _interp(years, {2020: w_2020, 2025: US_W_2025, 2035: w_base_35, 2040: w_base_40})
    rw_base_high = _interp(years, {2020: w_2020, 2025: US_W_2025, 2035: w_base_35 - 0.04, 2040: w_base_40 - 0.05})
    scenarios.append(
        ScenarioSpec(
            key="baseline_no_ai",
            label="US Baseline Continuation (fitted PSI2020.R slopes, control)",
            group="control",
            region="US",
            eval_year=2040,
            is_subrow=False,
            is_control=True,
            author_cop_note="n/a",
            transfer_share_eval=0.0,
            provenance="Exact PSI2020.R fitted slopes (1960-2011 w, 1980-2012 debt & distrust)",
            assumption_note=f"Control using fitted linear slopes from 2025 to 2040: RelWage {w_base_40:.3f} (+/-0.05), Debt/GDP {d_base_40:.2f} (+/-0.12), Distrust {t_base_40:.2f} (+/-0.06).",
            bands=make_us_bands(
                rw_base_low,
                rw_base_cen,
                rw_base_high,
                debt_anchors={
                    "low": {2035: d_base_35 - 0.10, 2040: d_base_40 - 0.12},
                    "central": {2035: d_base_35, 2040: d_base_40},
                    "high": {2035: d_base_35 + 0.10, 2040: d_base_40 + 0.12},
                },
                dist_anchors={
                    "low": {2035: t_base_35 - 0.05, 2040: t_base_40 - 0.06},
                    "central": {2035: t_base_35, 2040: t_base_40},
                    "high": {2035: t_base_35 + 0.05, 2040: t_base_40 + 0.06},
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
                YEARS_2020_2040,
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
      - wage_share: human share of GDP plus transfers (average adult) instead of the typical adult
      - const_real_debt: fixed 2025 real US debt ($37.3T) diluted by Explorer GDP growth
      - fixed_2025_fiscal: fixed 2025 Debt/GDP (1.22) and Distrust (0.78)
    """
    out: dict[str, dict[str, dict[str, np.ndarray] | None]] = {}
    for sc in scenarios:
        e_init, eps0 = _region_inits(hist, sc.region)
        c = sc.bands["central"]
        res: dict[str, dict[str, np.ndarray] | None] = {
            "wage_share": None,
            "const_real_debt": None,
            "fixed_2025_fiscal": None,
            "separated_elite": None,
            "separated_elite_damped": None,
            "separated_elite_fixed_fiscal": None,
        }
        if sc.share_rel_wage is not None:
            res["wage_share"] = simulate_psi(
                YEARS_2020_2040,
                sc.share_rel_wage,
                c["debt"],
                c["distrust"],
                c["urb"],
                c["a20"],
                e_init=e_init,
                eps0=eps0,
                elite_mode="exact",
            )
        if sc.earned_rel_wage is not None:
            res["separated_elite"] = simulate_psi(
                YEARS_2020_2040,
                c["rel_wage"],
                c["debt"],
                c["distrust"],
                c["urb"],
                c["a20"],
                e_init=e_init,
                eps0=eps0,
                elite_mode="exact",
                elite_rel_wage=sc.earned_rel_wage,
            )
            res["separated_elite_damped"] = simulate_psi(
                YEARS_2020_2040,
                c["rel_wage"],
                c["debt"],
                c["distrust"],
                c["urb"],
                c["a20"],
                e_init=e_init,
                eps0=eps0,
                elite_mode="damped",
                elite_rel_wage=sc.earned_rel_wage,
            )
            if sc.const_2025_debt is not None and sc.const_2025_distrust is not None:
                res["separated_elite_fixed_fiscal"] = simulate_psi(
                    YEARS_2020_2040,
                    c["rel_wage"],
                    sc.const_2025_debt,
                    sc.const_2025_distrust,
                    c["urb"],
                    c["a20"],
                    e_init=e_init,
                    eps0=eps0,
                    elite_mode="exact",
                    elite_rel_wage=sc.earned_rel_wage,
                )
        if sc.const_real_debt is not None:
            res["const_real_debt"] = simulate_psi(
                YEARS_2020_2040,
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
                YEARS_2020_2040,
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

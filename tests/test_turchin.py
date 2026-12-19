"""End-to-end verification of Turchin PSI2020.R reproduction and AI 2040/2027 scenario DAG."""
from __future__ import annotations

from pathlib import Path

import numpy as np

from ai_2040_turchin.scenarios import build_scenarios, evaluate_all, evaluate_structural_sensitivities
from ai_2040_turchin.turchin import load_turchin_historical

ROOT = Path(__file__).resolve().parents[1]
RAW_XLSX = ROOT / "data" / "raw" / "turchin2020" / "PSImodel2020.xlsx"
INTERIM_ECON = ROOT / "data" / "interim" / "econ_explorer_outputs.json"


def test_exact_turchin_2020_reproduction():
    """Reproduce Turchin & Korotayev (2020, PLoS ONE, Fig. 2) historical PSI anchors."""
    hist = load_turchin_historical(RAW_XLSX)
    by_year = {int(y): float(p) for y, p in zip(hist["year"], hist["psi"])}
    expected = {1960: 2.0, 1965: 1.5, 1980: 2.6, 2000: 9.6, 2010: 33.4, 2020: 80.6}
    for yr, target in expected.items():
        assert abs(by_year[yr] - target) < 0.1, f"{yr}: got {by_year[yr]:.3f}, expected {target}"


def test_scenario_ordering_and_uncertainty_bands():
    """Verify low <= central <= high PSI bands, Plan D domain break, and Plan A transfer divergence."""
    hist = load_turchin_historical(RAW_XLSX)
    scenarios = build_scenarios(hist, INTERIM_ECON)
    runs = evaluate_all(hist, scenarios, elite_mode="exact")
    by_key = {s.key: s for s in scenarios}

    for sc in scenarios:
        yr = sc.eval_year
        idx = int(np.where(runs[sc.key]["central"]["year"] == yr)[0][0])
        lo = float(runs[sc.key]["low"]["psi"][idx])
        cen = float(runs[sc.key]["central"]["psi"][idx])
        hi = float(runs[sc.key]["high"]["psi"][idx])
        assert lo <= cen <= hi, f"{sc.key} band out of order: {lo}, {cen}, {hi}"

    # Plan D (default_world_us) must flag domain_broken by 2032 when human wage share hits 0.01%
    d_run = runs["plan_d_race_us"]["central"]
    idx_2032 = int(np.where(d_run["year"] == 2032)[0][0])
    assert bool(d_run["domain_broken"][idx_2032]), "Expected Plan D domain_broken=True in 2032"

    # Plan A US total income (with Citizen's Dividend) must have lower PSI than earned-wage-only and no-reform
    idx_2033 = int(np.where(runs["plan_a_us_total"]["central"]["year"] == 2033)[0][0])
    psi_total = float(runs["plan_a_us_total"]["central"]["psi"][idx_2033])
    psi_wage_only = float(runs["plan_a_us_wage_only"]["central"]["psi"][idx_2033])
    psi_no_reform = float(runs["plan_a_us_no_reform"]["central"]["psi"][idx_2033])
    assert psi_total < psi_wage_only < psi_no_reform

    # Without transfers the typical adult's income keeps falling as jobs go; with the dividend it rises
    idx_2040 = idx_2033 + 7
    assert runs["plan_a_us_wage_only"]["central"]["rel_wage"][idx_2040] < 0.1
    assert runs["plan_a_us_total"]["central"]["rel_wage"][idx_2040] > 0.5
    assert by_key["plan_a_us_total"].transfer_share_eval > 0.85


def test_ode_damping_preserves_qualitative_signal():
    """Even when elite accumulation is damped, no-reform and Plan D remain well above Plan A total income."""
    hist = load_turchin_historical(RAW_XLSX)
    scenarios = build_scenarios(hist, INTERIM_ECON)
    runs_damped = evaluate_all(hist, scenarios, elite_mode="damped")
    idx_2035 = int(np.where(runs_damped["plan_a_us_total"]["central"]["year"] == 2035)[0][0])
    idx_2031 = int(np.where(runs_damped["plan_d_race_us"]["central"]["year"] == 2031)[0][0])
    idx_2033 = idx_2035 - 2
    assert runs_damped["plan_a_us_no_reform"]["central"]["psi"][idx_2033] > runs_damped["plan_a_us_total"]["central"]["psi"][idx_2033] * 3
    assert runs_damped["plan_d_race_us"]["central"]["psi"][idx_2031] > runs_damped["plan_a_us_total"]["central"]["psi"][idx_2035] * 10


def test_row_normalization_and_structural_sensitivities():
    """Verify RoW epsilon[2020] == 1.0 and debt/wage-share structural sensitivities."""
    hist = load_turchin_historical(RAW_XLSX)
    scenarios = build_scenarios(hist, INTERIM_ECON)
    runs = evaluate_all(hist, scenarios, elite_mode="exact")
    sens = evaluate_structural_sensitivities(hist, scenarios)

    # RoW epsilon must start at exactly 1.0 in 2020
    assert abs(float(runs["plan_a_row_aid_only"]["central"]["epsilon"][0]) - 1.0) < 1e-12

    # At fixed 2025 Debt/GDP (1.22) and Distrust (0.78), Plan A + Dividend PSI is much higher than 16
    idx_2035 = int(np.where(runs["plan_a_us_total"]["central"]["year"] == 2035)[0][0])
    psi_pa_fixed_fiscal = float(sens["plan_a_us_total"]["fixed_2025_fiscal"]["psi"][idx_2035])
    assert 140 < psi_pa_fixed_fiscal < 170

    # At fixed $37.3T real debt diluted by Explorer GDP growth, Race (2031) drops sharply vs deficit prior
    idx_2031 = int(np.where(runs["plan_d_race_us"]["central"]["year"] == 2031)[0][0])
    psi_race_diluted = float(sens["plan_d_race_us"]["const_real_debt"]["psi"][idx_2031])
    psi_race = float(runs["plan_d_race_us"]["central"]["psi"][idx_2031])
    assert psi_race_diluted < 0.6 * psi_race

    # Separating handouts out of elite crowding raises 2040 Plan A stress sharply without hitting domain break
    idx_2040 = int(np.where(runs["plan_a_us_total"]["central"]["year"] == 2040)[0][0])
    for key in ("plan_a_us_total", "plan_a_row_full_treaty", "plan_a_resource_exporter", "plan_a_row_aid_only"):
        orig_2040 = float(runs[key]["central"]["psi"][idx_2040])
        sep = sens[key]["separated_elite"]
        assert sep is not None
        assert not bool(sep["domain_broken"][idx_2040]), f"{key} unexpectedly hit domain break in 2040"
        assert float(sep["psi"][idx_2040]) > 4.0 * orig_2040



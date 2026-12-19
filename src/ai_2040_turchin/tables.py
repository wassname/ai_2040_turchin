"""Markdown results table formatting following the markdown-tables skill."""
from __future__ import annotations

import numpy as np
from tabulate import tabulate

from .scenarios import ScenarioSpec


def _val_at(arr: np.ndarray, years: np.ndarray, yr: int) -> float:
    idx = int(np.where(years == yr)[0][0])
    return float(arr[idx])


def build_results_markdown(
    hist: dict[str, np.ndarray | float],
    scenarios: list[ScenarioSpec],
    runs_exact: dict[str, dict[str, dict[str, np.ndarray]]],
    runs_damped: dict[str, dict[str, dict[str, np.ndarray]]],
    runs_frozen: dict[str, dict[str, dict[str, np.ndarray]]],
) -> str:
    """Render generator-owned results.md (no interpretive claims; pure tables and provenance)."""
    psi_2020 = float(hist["psi"][-1])

    # Column order follows markdown-tables rule: key | main score(s) | auxiliary | notes
    # Sort comparable primary rows by central PSI at eval_year (lowest stress first),
    # keeping sub-rows nested right beneath their parent and control at the bottom.
    by_key = {s.key: s for s in scenarios}
    ordered_keys = [
        "plan_a_us_total",
        "plan_a_us_wage_only",
        "plan_a_us_no_reform",
        "plan_a_row_aid_only",
        "plan_a_row_full_treaty",
        "plan_s_shutdown_us",
        "plan_b_sabotage_us",
        "plan_d_race_us",
        "baseline_no_ai",
    ]

    # Find lowest central PSI among non-control US scenarios for bold-best
    us_non_ctrl = [
        k for k in ordered_keys if by_key[k].region == "US" and not by_key[k].is_control
    ]
    best_exact_key = min(
        us_non_ctrl,
        key=lambda k: _val_at(
            runs_exact[k]["central"]["psi"],
            runs_exact[k]["central"]["year"],
            by_key[k].eval_year,
        ),
    )

    main_rows = []
    separator_before = {"plan_a_row_aid_only", "plan_s_shutdown_us", "baseline_no_ai"}
    for k in ordered_keys:
        sc = by_key[k]
        if k in separator_before:
            main_rows.append(["", "", "", "", "", "", "", ""])
        yr = sc.eval_year
        c = runs_exact[k]["central"]
        lo = runs_exact[k]["low"]
        hi = runs_exact[k]["high"]
        dm = runs_damped[k]["central"]

        psi_c = _val_at(c["psi"], c["year"], yr)
        psi_lo = _val_at(lo["psi"], lo["year"], yr)
        psi_hi = _val_at(hi["psi"], hi["year"], yr)
        psi_dm = _val_at(dm["psi"], dm["year"], yr)
        rw_c = _val_at(c["rel_wage"], c["year"], yr)

        name = sc.label
        if sc.is_subrow:
            name = f"&nbsp;&nbsp;↳ {name}"
        elif sc.is_control:
            name = f"*{name}*"

        psi_str = f"**{psi_c:.0f}**" if k == best_exact_key else f"{psi_c:.0f}"
        range_str = f"{psi_lo:.0f}–{psi_hi:.0f}"
        ratio_str = f"{psi_c / psi_2020:.2f}x"
        dm_str = f"{psi_dm:.0f}"
        rw_str = f"{rw_c:.2f}"
        xfer_str = f"{sc.transfer_share_eval * 100:.0f}%" if sc.transfer_share_eval > 0 else "0%"

        note = f"Eval {yr}. {sc.assumption_note}"
        main_rows.append([name, psi_str, range_str, ratio_str, dm_str, rw_str, xfer_str, note])

    main_headers = [
        "Scenario",
        "PSI↓",
        "Range (lo–hi)",
        "vs US 2020↓",
        "Damped ODE↓",
        "RelWage↑",
        "Transfer %",
        "Notes and assumptions",
    ]
    main_table = tabulate(
        main_rows,
        headers=main_headers,
        tablefmt="pipe",
        colalign=("left", "right", "right", "right", "right", "right", "right", "left"),
        disable_numparse=True,
    )

    # Sensitivity table: exact vs damped vs frozen elite stock (e)
    sens_rows = []
    for k in ordered_keys:
        sc = by_key[k]
        yr = sc.eval_year
        ex = runs_exact[k]["central"]
        dm = runs_damped[k]["central"]
        fr = runs_frozen[k]["central"]
        sens_rows.append(
            [
                sc.label,
                str(yr),
                f"{_val_at(ex['psi'], ex['year'], yr):.0f}",
                f"{_val_at(dm['psi'], dm['year'], yr):.0f}",
                f"{_val_at(fr['psi'], fr['year'], yr):.0f}",
                f"{_val_at(ex['elite'], ex['year'], yr):.2f}",
                f"{_val_at(dm['elite'], dm['year'], yr):.2f}",
                sc.p_cop_given_align,
            ]
        )
    sens_table = tabulate(
        sens_rows,
        headers=[
            "Scenario",
            "Year",
            "Exact ODE↓",
            "Damped ODE↓",
            "Frozen e↓",
            "e (exact)",
            "e (damped)",
            "Author P(COP|align)",
        ],
        tablefmt="pipe",
        colalign=("left", "right", "right", "right", "right", "right", "right", "left"),
        disable_numparse=True,
    )

    # Historical reproduction anchor table
    hist_rows = []
    for yr in [1960, 1970, 1980, 1990, 2000, 2010, 2020]:
        i = int(np.where(hist["year"] == yr)[0][0])
        hist_rows.append(
            [
                str(yr),
                f"{hist['psi'][i]:.1f}",
                f"{hist['rel_wage'][i]:.3f}",
                f"{hist['elite'][i]:.2f}",
                f"{hist['debt'][i]:.2f}",
                f"{hist['distrust'][i]:.2f}",
            ]
        )
    hist_table = tabulate(
        hist_rows,
        headers=["Year", "PSI", "RelWage", "e", "Debt/GDP", "Distrust"],
        tablefmt="pipe",
        colalign=("right", "right", "right", "right", "right", "right"),
        disable_numparse=True,
    )

    return f"""<!-- Generated by scripts/main.py. Do not hand-edit. -->
# Turchin PSI across AI 2040 and AI 2027 scenarios

*Comparison of Turchin & Korotayev (2020) Political Stress Indicator (PSI) evaluated on published Economic Growth Explorer series and AI 2040 branch priors. Lower PSI means lower modeled structural instability; US 2020 historical benchmark is {psi_2020:.1f}.*

## Scenario comparison at evaluation year

{main_table}

<sub>Table: PSI computed with exact `PSI2020.R` equations (`data/raw/turchin2020/PSI2020.R`). `Range (lo–hi)` spans low-stress to high-stress priors on unpublished Debt/GDP, Distrust, and prose-branch wages. `Damped ODE` caps annual elite-aspirant accumulation at 0.15/yr (~2x fastest 2010–2020 US historical rate). `Transfer %` is the Citizen's Dividend share of average adult income. Plan D (`default_world_us`) is evaluated at 2031 because human wage share drops to 0.01% in 2032, exiting the model's domain.</sub>

## Elite-overproduction ODE sensitivity and power-concentration priors

*Tests how much each PSI projection depends on Turchin's `de/dt = 0.1 * (1 - w) / w` amplification when `w` falls rapidly over 3–5 years, beside AI Futures Project published `P(extreme COP | alignment)` from `plans_comparison.xlsx`.*

{sens_table}

<sub>Table: `Exact ODE` uses unmodified `PSI2020.R` elite dynamics. `Damped ODE` caps `|de/dt| <= 0.15/yr`. `Frozen e` holds `e` fixed at its 2025 level after 2025, isolating mass mobilization and fiscal distress alone.</sub>

## Historical US PSI reproduction (`PSI2020.R`)

*Exact reproduction of Turchin & Korotayev (2020, PLoS ONE, Fig. 2) from `data/raw/turchin2020/PSImodel2020.xlsx`.*

{hist_table}
"""

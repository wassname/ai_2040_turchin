"""Markdown results table formatting following the markdown-tables skill."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from tabulate import tabulate

from .scenarios import ILO_NONHUMAN_GDP_BENCHMARKS, ScenarioSpec


def _val_at(arr: np.ndarray, years: np.ndarray, yr: int) -> float:
    idx = int(np.where(years == yr)[0][0])
    return float(arr[idx])


def _fmt_opt(run: dict[str, np.ndarray] | None, yr: int) -> str:
    if run is None:
        return "—"
    return f"{_val_at(run['psi'], run['year'], yr):.0f}"


def build_results_markdown(
    hist: dict[str, np.ndarray | float],
    scenarios: list[ScenarioSpec],
    runs_exact: dict[str, dict[str, dict[str, np.ndarray]]],
    runs_damped: dict[str, dict[str, dict[str, np.ndarray]]],
    runs_frozen: dict[str, dict[str, dict[str, np.ndarray]]],
    sens_struct: dict[str, dict[str, dict[str, np.ndarray] | None]],
    econ_json_path: Path | None = None,
) -> str:
    """Render generator-owned results.md (no interpretive claims; pure tables and provenance)."""
    psi_2020 = float(hist["psi"][-1])
    by_key = {s.key: s for s in scenarios}
    ctrl = runs_exact["baseline_no_ai"]["central"]

    ordered_keys = [
        "plan_a_us_total",
        "plan_a_us_wage_only",
        "plan_a_us_no_reform",
        "plan_d_race_us",
        "plan_a_row_aid_only",
        "plan_a_resource_exporter",
        "plan_a_row_full_treaty",
        "plan_s_shutdown_us",
        "plan_b_sabotage_us",
        "baseline_no_ai",
    ]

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

        # Compare US scenarios against same-year fitted control (and US 2020=80.6);
        # compare RoW counterfactuals against their own 2025 baseline (not US 2020!).
        if sc.region == "US":
            ctrl_same_yr = _val_at(ctrl["psi"], ctrl["year"], yr)
            ratio_str = f"{psi_c / ctrl_same_yr:.2f}x"
        else:
            row_2025 = _val_at(c["psi"], c["year"], 2025)
            ratio_str = f"{psi_c / row_2025:.2f}x (vs 2025)"

        dm_str = f"{psi_dm:.0f}"
        rw_str = f"{rw_c:.2f}"
        xfer_str = f"{sc.transfer_share_eval * 100:.0f}%" if sc.transfer_share_eval > 0 else "0%"

        note = f"Eval {yr}. {sc.assumption_note}"
        main_rows.append([name, psi_str, range_str, ratio_str, dm_str, rw_str, xfer_str, note])

    main_headers = [
        "Scenario",
        "PSI↓",
        "Range (lo–hi)",
        "vs control↓",
        "Damped ODE↓",
        "RelWage↑",
        "Dividend %",
        "Notes and assumptions",
    ]
    main_table = tabulate(
        main_rows,
        headers=main_headers,
        tablefmt="pipe",
        colalign=("left", "right", "right", "right", "right", "right", "right", "left"),
        disable_numparse=True,
    )

    # Structural sensitivity table: debt-stock dilution, fixed-2025 fiscal, wage-share measure, ODE damping
    sens_rows = []
    for k in ordered_keys:
        sc = by_key[k]
        yr = sc.eval_year
        ex = runs_exact[k]["central"]
        dm = runs_damped[k]["central"]
        fr = runs_frozen[k]["central"]
        st = sens_struct[k]
        sens_rows.append(
            [
                sc.label,
                str(yr),
                f"{_val_at(ex['psi'], ex['year'], yr):.0f}",
                _fmt_opt(st["fixed_2025_fiscal"], yr),
                _fmt_opt(st["const_real_debt"], yr),
                _fmt_opt(st["wage_share"], yr),
                f"{_val_at(dm['psi'], dm['year'], yr):.0f}",
                f"{_val_at(fr['psi'], fr['year'], yr):.0f}",
                sc.author_cop_note,
            ]
        )
    sens_table = tabulate(
        sens_rows,
        headers=[
            "Scenario",
            "Year",
            "Central↓",
            "2025 fiscal↓",
            "$37T real debt↓",
            "Wage-share w↓",
            "Damped e↓",
            "Frozen e↓",
            "AI 2040 author note",
        ],
        tablefmt="pipe",
        colalign=("left", "right", "right", "right", "right", "right", "right", "right", "left"),
        disable_numparse=True,
    )

    # Appendix table: separating earned wages (elite crowding de/dt) from handouts (mass income MMP)
    sep_keys = [
        "plan_a_us_total",
        "plan_a_row_full_treaty",
        "plan_a_resource_exporter",
        "plan_a_row_aid_only",
    ]
    sep_rows = []
    for k in sep_keys:
        sc = by_key[k]
        yr = sc.eval_year
        ex = runs_exact[k]["central"]
        dm = runs_damped[k]["central"]
        st = sens_struct[k]
        base25 = _val_at(ex["psi"], ex["year"], 2025)
        orig_x = _val_at(ex["psi"], ex["year"], yr) / base25
        orig_d_x = _val_at(dm["psi"], dm["year"], yr) / _val_at(dm["psi"], dm["year"], 2025)
        sep_run = st["separated_elite"]
        sep_d_run = st["separated_elite_damped"]
        orig_ff_run = st["fixed_2025_fiscal"]
        sep_ff_run = st["separated_elite_fixed_fiscal"]
        sep_x = _val_at(sep_run["psi"], sep_run["year"], yr) / _val_at(sep_run["psi"], sep_run["year"], 2025)
        sep_d_x = _val_at(sep_d_run["psi"], sep_d_run["year"], yr) / _val_at(sep_d_run["psi"], sep_d_run["year"], 2025)
        if orig_ff_run is not None and sep_ff_run is not None:
            orig_ff_x = _val_at(orig_ff_run["psi"], orig_ff_run["year"], yr) / _val_at(orig_ff_run["psi"], orig_ff_run["year"], 2025)
            sep_ff_x = _val_at(sep_ff_run["psi"], sep_ff_run["year"], yr) / _val_at(sep_ff_run["psi"], sep_ff_run["year"], 2025)
            ff_s = f"{orig_ff_x:.2f}x → {sep_ff_x:.2f}x"
        else:
            ff_s = "—"
        sep_rows.append(
            [
                sc.label,
                f"{orig_x:.2f}x → {sep_x:.2f}x",
                f"{orig_d_x:.2f}x → {sep_d_x:.2f}x",
                ff_s,
            ]
        )
    sep_table = tabulate(
        sep_rows,
        headers=[
            "Transfer scenario (2040 vs own 2025)",
            "Exact (orig → sep)↓",
            "Damped e (orig → sep)↓",
            "Fixed 2025 debt (orig → sep)↓",
        ],
        tablefmt="pipe",
        colalign=("left", "right", "right", "right"),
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

    # Companion debt-free indicators: Campante & Chor (2012, 2014) cognitive wage-premium inversion
    cog_section = ""
    if econ_json_path is not None and econ_json_path.exists():
        econ = json.loads(econ_json_path.read_text(encoding="utf-8"))
        cog_rows = []
        specs_cog = [
            ("plan_a_us", "US Plan A", 2032, 2040),
            ("default_world_us", "US Race / Default World", 2031, 2031),
            ("plan_a_row", "Rest of World (Plan A)", 2035, 2040),
        ]
        for s_key, label, trough_yr, share_yr in specs_cog:
            by_y = {int(r["year"]): r for r in econ[s_key]["rows"]}
            r0 = by_y[2025]
            rt = by_y[trough_yr]
            rs = by_y[share_yr]
            rat0 = float(r0["wc"]) / float(r0["wp"])
            ratt = float(rt["wc"]) / float(rt["wp"])
            cs0 = float(r0["human_cog_share"]) * 100.0
            css = float(rs["human_cog_share"]) * 100.0
            cog_rows.append(
                [
                    label,
                    f"{rat0:.2f}x",
                    f"{ratt:.2f}x ({trough_yr})",
                    f"{cs0:.1f}%",
                    f"{css:.1f}% ({share_yr})",
                ]
            )
        cog_table = tabulate(
            cog_rows,
            headers=[
                "AI 2040 trajectory",
                "2025 cog/phys wage",
                "Trough cog/phys wage",
                "2025 cog share",
                "End cog share",
            ],
            tablefmt="pipe",
            colalign=("left", "right", "right", "right", "right"),
            disable_numparse=True,
        )
        ilo_table = tabulate(
            [
                [b["label"], f"{100.0 - float(b['nonhuman_pct']):.1f}%", f"{float(b['nonhuman_pct']):.1f}%", b["note"]]
                for b in ILO_NONHUMAN_GDP_BENCHMARKS
            ],
            headers=["Country benchmark", "Labor share", "Non-human GDP", "Institutional context"],
            tablefmt="pipe",
            colalign=("left", "right", "right", "left"),
            disable_numparse=True,
        )
        cog_section = f"""
## Debt-free companion indicators (Campante & Chor; Rentier / Selectorate)

*Cognitive-to-physical wage ratio (`wc / wp`) and cognitive labor share (`human_cog_share`) computed directly from `data/interim/econ_explorer_outputs.json` with zero debt or distrust priors, alongside US federal permit-revenue share from AI 2040 p. 18 (0% in 2030, 80% in 2032, ~100% in 2034).*

{cog_table}

### Verified real-world rentier benchmarks (ILOSTAT SDG 10.4.1)

*Official ILO modelled labor income share of GDP (`SDG_1041_NOC_RT_A`, fetched from `rplumber.ilo.org`, 2026 release) expressed as non-human GDP share (`100% - labor share`) to anchor Model 3.*

{ilo_table}
"""

    return f"""<!-- Generated by scripts/main.py. Do not hand-edit. -->
# Turchin PSI across AI 2040 and AI 2027 scenarios

*Conditional stress tests of Turchin & Korotayev (2020) Political Stress Indicator (PSI) on published Economic Growth Explorer series and prose branch priors. US 2020 historical benchmark is {psi_2020:.1f} (`PSI2020.R`, using `Age20_29 / 60`; the Excel workbook calculations sheet uses `/ 50`, giving 96.7, i.e. exactly 1.20x throughout).*

## Scenario comparison at evaluation year

{main_table}

<sub>Table: PSI computed with exact `PSI2020.R` equations (`data/raw/turchin2020/PSI2020.R`). `vs control` compares each US scenario to the same-year fitted-slope no-AI control (2031 = {_val_at(ctrl['psi'], ctrl['year'], 2031):.0f}, 2035 = {_val_at(ctrl['psi'], ctrl['year'], 2035):.0f}, 2040 = {_val_at(ctrl['psi'], ctrl['year'], 2040):.0f}); RoW rows compare against their own 2025 baseline (normalized so `epsilon[2020] = 1.0`). `Dividend %` is `UBI / (wage + UBI)` (excludes capital and land income). Plan D (`default_world_us`) is evaluated at 2031 because human wage share hits 0.01% in 2032, below the `w = 0.05` reporting cutoff.</sub>

## Structural sensitivity: debt assumptions, wage numerator, and ODE damping

*Tests how sensitive central PSI is to the two largest modeling choices—Debt/GDP under AI hypergrowth and the typical adult's income vs the average adult's (`HumShr` plus transfers) as relative wage—alongside elite-accumulation ODE damping and AI Futures Project published power-concentration notes from `plans_comparison.xlsx`.*

{sens_table}

<sub>Table: `2025 fiscal` holds Debt/GDP at 1.22 and Distrust at 0.78 (isolating pure wage/transfer effects). `$37T real debt` holds 2025 US real debt stock ($37.3T) fixed while Explorer GDP grows (`Debt/GDP = $37.3T / Y_t`). Main runs use a typical adult's income: the share of adults in work times the Explorer's physical-worker wage, plus transfers. `Wage-share w` uses the human share of GDP plus transfers instead, which counts the pay of the few remaining (mostly AI-oversight) workers. `Damped e` caps `|de/dt| <= 0.15/yr`. `Frozen e` holds `e` fixed at 2025 (`epsilon = (1 - 0.5*w)/e` still varies with `w`).</sub>

## Appendix sensitivity: Turchin with wages and handouts separated

*Modifies one line of `PSI2020.R`: mass living standards (`MMP = 1/w_total * U * A20`) and post-transfer elite surplus (`1 - 0.5 * w_total`) still include dividends and aid, while elite aspirant crowding (`de/dt = 0.1 * (1 - w_earned) / w_earned`) is driven by earned wages alone (`src/ai_2040_turchin/turchin.py`, `elite_rel_wage`).*

{sep_table}
{cog_section}
## Historical US PSI reproduction (`PSI2020.R`)

*Exact reproduction of Turchin & Korotayev (2020, PLoS ONE, Fig. 2) from `data/raw/turchin2020/PSImodel2020.xlsx`. Note that in upstream `PSI2020.R`, wages after 2011 and debt/distrust after 2012 are linear extrapolations rather than observations.*

{hist_table}
"""

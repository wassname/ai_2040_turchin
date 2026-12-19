# Research Journal

<!-- Oldest entry first. -->

## 2026-12-19 — Exact AI 2040 Economic Growth Explorer export + Turchin PSI evaluation

**Question:** What does Peter Turchin and Andrey Korotayev's (2020, *PLoS ONE*) exact Political Stress Indicator (`PSI2020.R`) output when evaluated directly on published *AI 2040* (`ai-2040.com/econ-explorer`) and *AI 2027* trajectories, with explicit priors for unpublished `Debt/GDP` and `Distrust`?

**Data source:** Exported all 8 published trajectories (`plan_a` and `default_world` across US, China, RoW, World) directly from `https://ai-2040.com/econ-explorer/index.html` via `scripts/data/02_export_econ_explorer.mjs` -> `data/interim/econ_explorer_outputs.json` (verified exact match to *AI 2040: Plan A* PDF dashboard: 2032 US UBI `$44.6K`, 2035 US UBI `$978K`, 2035 employment `31.9%`, 2035 human labor share `8.48%`).

**Evidence (`results.md`, `outputs/psi_trajectories.csv`):**
- Historical US PSI reproduction matches Fig. 2 of Turchin & Korotayev (2020) within `< 0.1` (`1960=2.0`, `1980=2.6`, `2000=9.6`, `2010=33.4`, `2020=80.6`).
- **Control (`baseline_no_ai`, 2035):** PSI = `299` (`236–370`, `3.71×` US 2020) under continued pre-AI trends because US `RelWage` is already below `w_0 = 1.0`.
- **Plan D Race / *AI 2027* (`default_world_us`):** PSI reaches `453` (`373–558`, `5.63×` US 2020) in **2031** (`314` even with frozen `e`); in **2032**, published human wage share drops from `21.2%` to `0.01%`, exiting Turchin's mathematical domain (`1/w` singularity).
- **Plan A without permit tax reform / dividend (*AI 2040* p. 17 warning):** PSI reaches `2,569` (`1,920–3,372`, `31.9×` US 2020) in 2035 (`2,056` under damped ODE `|de/dt| <= 0.15/yr`, `1,029` even with frozen `e`).
- **Plan A with Citizen's Dividend (`plan_a_us_total`):** PSI peaks at `199` in 2031 before permits launch, then drops to **`16`** (`7–47`, `0.20×` US 2020) in 2035 — **because 91% of average adult income (`$978K / $1,075K`) is a state-administered permit transfer** while earned human wage share falls from `54.4%` to `8.5%`.
- **Plan A earned-wage leverage only (`plan_a_us_wage_only`):** Holding Plan A debt payoff and distrust fixed, removing state transfers leaves PSI at `143` (`59–420`, `1.77×` US 2020; `114` damped) — a 9× wedge between transfer-cushioned stability and earned citizen bargaining power.
- **Plan A Rest of World (`plan_a_row`):** Non-hub countries receiving only US+China foreign aid (`$14.5K/adult` = `10.5%` of RoW GDP in 2035) rise from `35` (2025) to `186` (`125–262`) in 2035; treaty hubs collecting domestic permit revenue fall to `18` (`9–38`) with `77%` transfer dependence.
- **Prose branches (wide priors):** Plan S (2029 Global Moratorium) tracks the no-AI control (`298`, `223–411`) while preserving ~49% human labor share; Plan B (Sabotage / Nationalized Project) reaches `676` (`383–1,552`) alongside the AI Futures Project's own `35%` `P(extreme COP | alignment)` estimate.

**Belief update & caveats:**
1. The instability spike under unmanaged displacement (Plan D, Plan A without tax reform, Plan B) is **not** an artifact of Turchin's `de/dt` ODE blowup: it persists strongly under damped and frozen-elite sensitivity checks.
2. Under Plan A, Turchin's PSI actually **falls** after 2032 once permit dividends start, after a 6-year pre-dividend peak (`120 -> 199` in 2025–2031). That sharpens the `P(doom)` vs `P(Orwell)` thesis: state transfers can suppress structural unrest while leaving citizens 91% financially dependent on the state (*AI 2040* p. 28, *The Intelligence Curse*).
3. Major omissions outside PSI: AI-driven price deflation in physical/cognitive goods (partially offset by land/positional inflation noted in *AI 2040* fn. 43), aging demographics, entertainment pacification, and the fact that PSI measures structural stress rather than calibrated coup or revolution probability.

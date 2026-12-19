# ai_2040_turchin

## Goal

Show quantitatively (using Peter Turchin's published Political Stress Indicator, PSI) why AI governance and pauses must aim for maximum stability and broad citizen participation without undoing the balance of power between citizens and government as citizens' economic power is removed.

In wassname's words: reduce `P(doom)` without increasing `P(Orwell)`, which naive government power concentration or emergency measures would do.

## Modeling rules

- **Use published *AI 2040* and *AI 2027* scenarios directly, with minimum ad-libbing.** Do not invent custom country scenarios where published numbers exist; map directly from *AI 2040* (Plan A US vs Rest-of-World, Plan S Shutdown, Plan B Sabotage/Government Consolidation, Plan C Slowdown, Plan D Race / *AI 2027*) and the `ai-2040.com` economics supplement.
- **Explicit priors and visible uncertainty:** When a variable (e.g. government distrust or debt/GDP in a branch) is not published, state the assumption explicitly and show sensitivity ranges rather than hiding uncertainty or refusing to estimate.
- **Keep raw upstream data immutable** under `data/`.
- **Flag countervailing forces honestly:** PSI is a structural stress index, not a calibrated coup probability; keep AI deflation, aging demographics, profit leakage, and power-concentration risks explicit.
- **Python stack:** `uv` (`just run`), never bare `pip`.

## Layout

- `data/turchin2020/`: immutable upstream files (`PSI2020.R`, `PSImodel2020.xlsx`) from [Turchin & Korotayev (2020, PLoS ONE)](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0237458) S1 File.
- `data/ai2040/`: extracted text of [AI 2040: Plan A](https://ai-2040.com/AI-2040.pdf) (`ai-2040-plan-a.md`, 90 pages).
- `docs/arab_spring_unrest_review.md`: literature review of youth unemployment, food prices, elite overproduction, and unrest (from `gpt-6.2-sol`).
- `scripts/calc_psi.py`: exact Python reproduction of `PSI2020.R` plus scenario projections (currently contains first-pass ad-hoc trajectories — see `HANDOVER.md` for refactoring plan).
- `HANDOVER.md`: current state and exact next steps for a fresh agent.

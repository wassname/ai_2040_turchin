# ai_2040_turchin

## Goal

Reproduce Peter Turchin's published Political Stress Indicator (PSI) model from [Turchin & Korotayev (2020, PLoS ONE)](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0237458) and project it forward across concrete AI transition scenarios ([AI 2040: Plan A](https://ai-2040.com/AI-2040.pdf), [UK GO-Science AI Scenarios 2030](https://www.gov.uk/government/publications/ai-scenarios-2030-helping-policymakers-plan-for-the-future-of-ai/ai-scenarios-2030-helping-policymakers-plan-for-the-future-of-ai), and resource-exporting economies) as an explicit, inspectable directional prior.

## Layout

- `data/turchin2020/`: immutable upstream files (`PSI2020.R`, `PSImodel2020.xlsx`) from PLoS ONE S1 File (`10.1371/journal.pone.0237458.s002`).
- `scripts/calc_psi.py`: exact Python reproduction of `PSI2020.R` plus 2021-2035 scenario extensions.
- `docs/`: notes and figures.

## Rules

- Keep raw upstream data immutable in `data/turchin2020/`.
- Treat PSI outputs as structural stress indices and directional comparisons, not calibrated coup probabilities; always keep countervailing forces (AI deflation, aging demographics, profit leakage, starting debt) explicit.
- Run with `uv` (`just run`), never bare `pip`.

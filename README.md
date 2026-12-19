# Turchin's Political Stress Indicator in AI 2040 Scenarios

<!-- PI/Gemini-4-Neon: initial scaffold and reproduction of Turchin & Korotayev (2020) PSI2020.R with AI 2040 / UK AI Scenarios 2030 extensions. -->

This repository reproduces Peter Turchin's published Political Stress Indicator (PSI) model from [Turchin & Korotayev (2020, *PLoS ONE*)](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0237458) directly from its supplementary R code (`data/turchin2020/PSI2020.R`) and Excel dataset (`data/turchin2020/PSImodel2020.xlsx`), and projects it through 2035 across AI transition scenarios:

- **US *AI 2040: Plan A*** ([AI Futures Project, 2026](https://ai-2040.com/AI-2040.pdf), pp. 17-19): compute/robot permit fees ($65T in 2032, $180T in 2034) fund a US Citizen's Dividend ($44K-$45K in 2032, $1M in 2035).
- **US *AI 2040* without tax reform / dividend** (p. 17 warning): human wage share falls sharply while personal income and payroll tax bases collapse.
- **Service-heavy non-US democracy** ([UK GO-Science *AI Scenarios 2030*, Scenario 4](https://www.gov.uk/government/publications/ai-scenarios-2030-helping-policymakers-plan-for-the-future-of-ai/ai-scenarios-2030-helping-policymakers-plan-for-the-future-of-ai); [Windfall Trust, 2026](https://windfalltrust.org/publications/mapping-tax-risks-from-labour-displacing-ai)): labour taxes decline while AI profits leak overseas to foreign frontier labs.
- **Resource-exporting democracy (e.g. Australia)**: minerals and energy exports into the datacenter/robot buildout cushion public debt even as white-collar labour share falls.

## Quick start

```bash
just run
```

## Model equations (exact from `PSI2020.R`)

- `PSI = 100 * (1 / w) * U * (A_20_29 / 60) * (e / epsilon) * (Debt / GDP) * Distrust`
- `e[t] = e[t-1] + 0.1 * (1 - w[t-1]) / w[t-1]`, anchored at `e[1945] = 1`
- `epsilon[t] = ((1 - 0.5 * w[t]) * (1 - leak[t])) / e[t]`, normalized to `epsilon[1945] = 1` (`leak = 0` in Turchin's original model; nonzero `leak` tests overseas profit leakage in non-frontier economies)

## Caveats

PSI is a structural stress index, not a calibrated revolution probability. Historical models leave out countervailing AI forces such as falling living costs (deflation), aging demographics, and pacification from cheap entertainment.

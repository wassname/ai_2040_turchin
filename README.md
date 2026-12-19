<!-- Drafted by Gemini, 2026-12-19 -->
# Turchin's Political Stress Indicator on AI 2040 and AI 2027 Scenarios

This repository reproduces Peter Turchin and Andrey Korotayev's (2020, *PLoS ONE*) Political Stress Indicator (PSI) from upstream R code and runs conditional stress tests on published *AI 2040* economic trajectories to test whether AI labor displacement drives structural instability and how state transfers change the balance of power between citizens and government.

![US Political Stress Indicator across historical data and AI 2040 scenarios](docs/figures/psi_ai2040.png)

## Quick start

```bash
uv sync
just all    # rebuild processed data, run PSI scenarios, render figure, run tests, check layout
```

Run individual pipeline stages with `just data`, `just run`, `just plot`, `just test`, and `just layout`. To re-fetch upstream texts or re-run the *AI 2040* Economic Growth Explorer in headless Chrome, run `just fetch` and `just export-econ`.

## What the model produces

The model reproduces Turchin's upstream R series (`PSI2020.R`, US 2020 = 80.6 using `Age20_29 / 60`; the Excel calculations sheet uses `/ 50`, giving 96.7) and continues it using exported yearly series from the [AI 2040 Economic Growth Explorer](https://ai-2040.com/supplements/econ-explorer) in `data/interim/econ_explorer_outputs.json`. Unpublished inputs such as debt-to-GDP and government distrust carry explicit low-stress, central, and high-stress priors, alongside structural sensitivity checks for fixed 2025 fiscal ratios, real-debt dilution under hypergrowth, per-employed-worker wages, and damped elite accumulation.

Full tables and sensitivity checks are generated into [results.md](results.md).

- Under deficit-spiral fiscal priors, unmanaged displacement drives structural stress far past same-year controls and breaks the model's calibration range. In the published no-deal race path (Plan D / *AI 2040* Default World, which shifts *AI 2027*'s takeoff to 2030), stress reaches 453 in 2031 (versus 206 for the 2031 fitted-slope control) before human wage share drops to 0.01% in 2032. In Plan A without permit tax reform (the tax-base collapse warned of on page 17 of *AI 2040*), stress climbs to 2,569 in 2035 under a deficit-spiral prior.
- Debt-to-GDP assumptions are the single largest lever because Turchin's formula is linear in `Debt/GDP` while *AI 2040* real output jumps 4x to 11x. If legacy real US debt stays fixed at $37.3T as Explorer GDP grows, `Debt/GDP` shrinks by denominator dilution, cutting 2031 Race stress from 453 to 84 and 2035 no-reform stress from 2,569 to 143. Conversely, holding 2025 fiscal ratios constant leaves Plan A + Dividend at 156 rather than 16, showing that debt paydown accounts for most of Plan A's headline drop.
- Under Plan A with both debt paydown and the Citizen's Dividend, stress peaks at 199 in 2031 before permits launch and falls to 16 in 2035. That calm resembles a rentier-state pacification equilibrium: earned human wage share still collapses from 54.4% to 8.5%, leaving 91% of average adult wages plus dividend (excluding capital and land income) as a state-administered transfer.
- Measuring per-employed-worker relative wage (`HumShr / LFP`, matching `PSI2020.R`'s wage-rate numerator) lowers earned-only Plan A stress in 2035 from 143 to 68 (as labor participation falls to 32%) while raising 2031 Race stress from 453 to 554. Outside frontier permit hubs, a Rest of World counterfactual receiving only US and China foreign aid rises 5.3x above its 2025 baseline by 2035.

## Model limits and policy reading

Turchin's indicator is a structural stress index fit to slow multi-decade shifts in one country, rather than an identified causal estimate or calibrated coup probability. Aging is included via the 20–29 age-cohort share (`13.1%` to `12.5%`), while AI-driven goods deflation, entertainment pacification, and elite surplus concentration inside a handful of frontier labs or state agencies are omitted. Crucially, low PSI under heavy state transfers does not measure democratic legitimacy: governance designs that reduce `P(doom)` by concentrating compute, emergency powers, or regulatory carveouts inside government, intelligence, or military institutions can raise `P(Orwell)` even when headline unrest appears low.

## Data provenance and citation

- Upstream data DAG and rebuild instructions: [data/README.md](data/README.md)
- Source checksums and retrieval URLs: [data/raw/manifest.json](data/raw/manifest.json)
- License: [LICENSE](LICENSE) (MIT)
- Citation metadata: [CITATION.cff](CITATION.cff)

<!-- Drafted by Gemini, 2026-12-19 -->
# Turchin's Political Stress Indicator on AI 2040 and AI 2027 Scenarios

This repository reproduces Peter Turchin and Andrey Korotayev's (2020, *PLoS ONE*) Political Stress Indicator (PSI) from upstream R code and evaluates it directly on published *AI 2040* and *AI 2027* economic forecasts to test whether AI labor displacement drives structural instability and how state transfers change the balance of power between citizens and government.

![US Political Stress Indicator across historical data and AI 2040 scenarios](docs/figures/psi_ai2040.png)

## Quick start

```bash
uv sync
just all    # rebuild processed data, run PSI scenarios, render figure, run tests, check layout
```

Run individual pipeline stages with `just data`, `just run`, `just plot`, `just test`, and `just layout`. To re-fetch upstream texts or re-run the *AI 2040* Economic Growth Explorer in headless Chrome, run `just fetch` and `just export-econ`.

## What the model produces

The model reproduces Turchin's historical United States series through 2020 and continues it using exported yearly series from the [AI 2040 Economic Growth Explorer](https://ai-2040.com/supplements/econ-explorer) in `data/interim/econ_explorer_outputs.json`. Unpublished inputs such as debt-to-GDP and government distrust carry explicit low-stress, central, and high-stress priors, and every scenario is checked under exact, damped, and frozen elite-accumulation dynamics.

Full tables and sensitivity checks are generated into [results.md](results.md).

- Under unmanaged displacement, structural stress surges well past historical levels and breaks the model's mathematical domain. In the published no-deal race path (Plan D / *AI 2027*), stress reaches 453 in 2031 before human wage share collapses to 0.01% in 2032. In Plan A without permit tax reform (the tax-base collapse warned of on page 17 of *AI 2040*), stress climbs to 2,569 in 2035 and remains above 1,000 even if elite overproduction is frozen.
- Under Plan A with permit auctions and a Citizen's Dividend, stress peaks at 199 in 2031 before permits launch and then drops to 16 in 2035. That calm comes with a structural tradeoff: earned human wage share still collapses from 54% to 8.5%, leaving 91% of average adult income as a state-administered transfer.
- Outside frontier permit hubs, non-hub Rest of World countries relying only on foreign aid dividends see stress climb more than fivefold between 2025 and 2035, while a 2029 global moratorium (Plan S) keeps stress on the pre-AI United States trajectory while preserving nearly half of national income as human wages.

## Model limits and policy reading

Turchin's indicator is a structural stress index calibrated on slow multi-decade shifts, rather than a calibrated probability of coup or revolution. It omits AI-driven price deflation in manufactured goods, aging demographics, and entertainment pacification, and it cannot capture how concentrating AI oversight inside emergency state agencies, oligopolies, or military-intelligence carveouts shifts political risk (`P(Orwell)`) even when material transfers calm headline unrest.

## Data provenance and citation

- Upstream data DAG and rebuild instructions: [data/README.md](data/README.md)
- Source checksums and retrieval URLs: [data/raw/manifest.json](data/raw/manifest.json)
- License: [LICENSE](LICENSE) (MIT)
- Citation metadata: [CITATION.cff](CITATION.cff)

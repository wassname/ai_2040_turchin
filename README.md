<!-- Drafted by Gemini, 2026-12-19 -->
# Turchin's Instability Model on AI 2040 and AI 2027 Forecasts

In *AI 2040*, they say:

> "The rest of the world's allocation primarily goes to nuclear powers and countries with datacenters or semiconductor manufacturing, e.g., the UK, France, Germany, Israel, Russia, India, Pakistan, South Korea, and Taiwan."
>
> "In 2032 they begin distributing an average of $1,200 per person per year to the rest of the world's adult population (around 4 billion people, excluding China since they're experiencing a similar AI wealth boom). This reaches $10k by 2035."
>
> Source: AI Futures Project, [*AI 2040: Plan A*](https://ai-2040.com/AI-2040.pdf), pp. 18–19.

How would that look in practice? Would it cause instability?

Let's combine the forecasts from *AI 2027* and *AI 2040* with Peter Turchin's model of political instability and see how it goes.

![Modeled political instability versus citizen economic leverage across AI 2040 trajectories](docs/figures/psi_ai2040.png)

## What Turchin's model measures

Peter Turchin and Andrey Korotayev's Political Stress Indicator (PSI) estimates structural political instability from three pressures: declining worker pay relative to national output, growing competition among elite aspirants, and rising government debt paired with public distrust. Higher scores mean higher instability, read against United States history where calm years like 1980 sit in the single digits and the turbulent 2020 peak sits dozens of times higher. This repository reproduces Turchin's upstream R code (`PSI2020.R`) directly and feeds it the published yearly series from the [AI 2040 Economic Growth Explorer](https://ai-2040.com/supplements/econ-explorer), paired with explicit assumption ranges for unpublished debt and distrust paths.

## Instability outside frontier datacenter hubs

When AI automates cognitive and physical work, compute profits and permit revenues concentrate in countries that host frontier datacenters and semiconductor supply chains. In non-hub countries that rely only on foreign aid dividends, human earned wage share drops sharply while local labor tax bases erode, pushing modeled instability more than five times above its starting level. Under an unmanaged AI race (Plan D / *AI 2040* Default World, which shifts *AI 2027*'s takeoff to 2030), United States instability surges before human wage share collapses toward zero and exits Turchin's calibrated range altogether.

## Where Turchin's model goes blind: citizen power

Turchin's equation was built for economies where citizens fund the state through wages, so it treats a state handout the same as earned pay and has no term for who holds political leverage. Even in the international treaty path where permit revenues and a Citizen's Dividend pull United States instability below recent crisis levels, human earned wage share still collapses from over half of national output to less than a tenth. Citizens shift from tax contributors with independent leverage to transfer dependents whose livelihood rests on state discretion, a shift that *AI 2040* itself flags as a path toward oligarchy:

> "These AIs say that normal people no longer have significant economic leverage over the future; human labor is largely obsolete. This puts their political leverage in jeopardy. There's still a chance that things will trend towards techno-oligarchy as corporations, politicians, and wealthy shareholders get in bed with each other and gradually disempower the common folk."
>
> Source: AI Futures Project, [*AI 2040: Plan A*](https://ai-2040.com/AI-2040.pdf), p. 28.

## Debt assumptions and the `P(doom)` versus `P(Orwell)` tradeoff

Because Turchin's formula scales linearly with debt-to-GDP while *AI 2040* projects rapid output growth, the exact instability score depends heavily on whether governments run deficit spirals or let output growth dilute existing debt. Across that full assumption range, the governance risk remains clear: rising instability tempts states toward emergency measures, lab consolidation, oligopoly, and creeping AI restrictions that exempt government, intelligence, military, and defense actors. Reducing existential risk (`P(doom)`) requires governance designs that avoid concentrating economic and coercive power in ways that raise authoritarian risk (`P(Orwell)`).

| Scenario (vs 2025 starting level) | Instability PSI (full range) | Earned human wage share | State transfer share |
|:---|---:|---:|---:|
| US Plan A + Citizen's Dividend (2035) | **0.05x–1.3x** | 8.5% | 91% of wages + dividend |
| US Plan D Race / Default World (2031; breaks 2032) | 0.7x–4.6x | 21% (0.01% in 2032) | 0% |
| Non-hub countries, foreign aid only (2035) | 3.6x–7.5x | 23% (4% in 2037) | 32% of wages + aid |
| US Plan A without permit dividend (2035) | 1.2x–28x | 8.5% | 0% |

Full tables across all nine scenarios, fixed-debt and per-worker wage sensitivities, and elite-accumulation damping checks are generated into [results.md](results.md).

## Caveats

Turchin's indicator is a structural stress index fit to slow multi-decade shifts in one country, rather than an identified causal estimate or calibrated probability of unrest. Population aging is included through the 20–29 age-cohort share, while AI-driven goods deflation, entertainment pacification, and the concentration of non-wage surplus inside frontier labs or state agencies are omitted.

## Quick start

```bash
uv sync
just all    # rebuild processed data, run PSI scenarios, render figure, run tests, check layout
```

Run individual pipeline stages with `just data`, `just run`, `just plot`, `just test`, and `just layout`. Upstream sources, checksums, and rebuild commands are documented in [data/README.md](data/README.md), [RESEARCH_JOURNAL.md](RESEARCH_JOURNAL.md), [LICENSE](LICENSE), and [CITATION.cff](CITATION.cff).

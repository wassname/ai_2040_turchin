<!-- Drafted by Gemini, 2026-12-19 -->
# Turchin's Instability Model on AI 2040 and AI 2027 Forecasts

*AI 2027* by the superforecasters at the [AI Futures Project](https://ai-futures.org/) (Daniel Kokotajlo, Eli Lifland, Scott Alexander, Thomas Larsen, and Romeo Dean) has tracked reality closely so far, so I use their [*AI 2040*](https://ai-2040.com/) forecasts here and apply Peter Turchin's social stability model.

In *AI 2040*, they say:

> "The rest of the world's allocation primarily goes to nuclear powers and countries with datacenters or semiconductor manufacturing, e.g., the UK, France, Germany, Israel, Russia, India, Pakistan, South Korea, and Taiwan."
>
> "In 2032 they begin distributing an average of $1,200 per person per year to the rest of the world's adult population (around 4 billion people, excluding China since they're experiencing a similar AI wealth boom). This reaches $10k by 2035."
>
> Source: AI Futures Project, [*AI 2040: Plan A*](https://ai-2040.com/AI-2040.pdf), pp. 18–19.

How would that look in practice? Would it cause instability?

Turchin's Political Stress Indicator (PSI) was fitted on historical United States worker pay, government debt, and public distrust from 1945 to 2020. To generalize it to AI, we map *AI 2040*'s published human wage share (with and without state dividends) into Turchin's relative wage, show the full assumption range for unpublished debt and distrust paths, and cross-check the result with two debt-free companion models from political science. We think this is a reasonable working assumption and better than no model, though you can decide for yourself. The straightforward results of combining *AI 2040* with Turchin's model of instability are below.

## 1. Modeled political instability (Turchin PSI)

![Modeled political instability across AI 2040 trajectories relative to 2025](docs/figures/psi_instability.png)

Turchin's index multiplies three pressures: falling worker pay relative to national output, growing competition among elite aspirants, and rising government debt paired with public distrust. Higher numbers mean higher structural instability, scaled here relative to each region's 2025 starting level so United States paths and non-hub countries share one axis. Shaded bands span the full range from fixed legacy real debt diluted by rapid output growth up to deficit-spiral and per-worker wage priors.

Across that full range, modeled instability climbs sharply wherever human wages fall without massive local compute dividends. In non-hub countries relying only on foreign aid, local labor tax bases erode while compute profits accrue to datacenter hubs, pushing instability more than five times above its starting level. Under an unmanaged AI race (Plan D / *AI 2040* Default World, which shifts *AI 2027*'s takeoff to 2030), United States instability surges before human wage share collapses toward zero and leaves Turchin's calibrated range altogether.

## 2. Citizen leverage, rentier states, and the stability fork

![Citizen earned wage share of GDP and US federal permit share across AI 2040 trajectories](docs/figures/citizen_leverage.png)

High structural stress does not guarantee revolution; states usually try to stay stable through either massive wealth redistribution or authoritarian suppression of unrest. Political scientists studying oil states (Michael Ross, Kevin Morrison, and Bruce Bueno de Mesquita and Alastair Smith) call this the rentier-state dynamic: when a government earns its revenue from concentrated non-tax rents rather than citizen wages, handouts calm street unrest while taxpayers lose bargaining power and rulers can easily fund security agencies. *AI 2040* publishes that exact fiscal shift on page 18: United States federal revenue flips from 87% income tax in 2030 to 80% compute and robot permits in 2032 and nearly all permits by 2034.

That explains why Turchin's formula scores the United States treaty path as calm once debt drops and dividends arrive, even as human earned wage share collapses from over half of national output to under a tenth. Frontier datacenter hubs can buy calm through transfers that leave citizens financially dependent on the state, while non-hub countries without compute windfalls face stronger pressure to hold order through emergency powers, lab consolidation, oligopoly, or creeping AI restrictions that exempt government, intelligence, military, and defense agencies. *AI 2040* flags this loss of democratic leverage directly on page 28 (citing *The Intelligence Curse*, fn. 70):

> "These AIs say that normal people no longer have significant economic leverage over the future; human labor is largely obsolete. This puts their political leverage in jeopardy. There's still a chance that things will trend towards techno-oligarchy as corporations, politicians, and wealthy shareholders get in bed with each other and gradually disempower the common folk."
>
> Source: AI Futures Project, [*AI 2040: Plan A*](https://ai-2040.com/AI-2040.pdf), p. 28 and fn. 70.

| Scenario (vs 2025 starting level) | Instability PSI (full range) | Earned human wage share | State transfer share |
|:---|---:|---:|---:|
| US Plan A + Citizen's Dividend (2035) | **0.05x–1.3x** | 8.5% | 91% of wages + dividend |
| US Plan D Race / Default World (2031; breaks 2032) | 0.7x–4.6x | 21% (0.01% in 2032) | 0% |
| Non-hub countries, foreign aid only (2035) | 3.6x–7.5x | 23% (4% in 2037) | 32% of wages + aid |
| US Plan A without permit dividend (2035) | 1.2x–28x | 8.5% | 0% |

## 3. Companion unrest models beyond Turchin

Cross-country survey studies by Filipe Campante and Davin Chor (2012, 2014) find that bare unemployment is a weak predictor of protests, whereas educated workers whose earnings drop sharply below what their schooling promised mobilize much more strongly. Because the *AI 2040* Economic Growth Explorer models cognitive and physical wages separately, we can inspect that exact mechanism directly with zero debt or distrust assumptions. Across every fast-AI trajectory, the cognitive wage premium collapses and inverts before large dividends arrive.

| AI 2040 trajectory | 2025 cog/phys wage | Trough cog/phys wage | 2025 cog share | End cog share |
|:---|---:|---:|---:|---:|
| US Plan A | 1.81x | 0.71x (2032) | 39.2% | 4.4% (2035) |
| US Race / Default World | 1.81x | 0.06x (2031) | 39.2% | 0.9% (2031) |
| Rest of World (Plan A) | 1.04x | 0.09x (2035) | 36.6% | 1.8% (2035) |

Two other empirical findings temper how to read these projections. Food-price shock studies (Lagi, Bertrand, and Bar-Yam, 2011; Bellemare, 2015) highlight essential living costs as short-run riot triggers, and *AI 2040* (fn. 43) notes that automation makes food and physical goods cheaper while land and housing spike sharply. Finally, the Political Instability Task Force global model (Goldstone et al., 2010) finds that polarized factionalism outweighs raw economics in triggering state crises, underscoring why AI governance that lowers existential risk (`P(doom)`) must avoid concentrating emergency or coercive power in ways that raise authoritarian risk (`P(Orwell)`).

Full tables across all nine scenarios, debt-dilution and per-worker wage sensitivities, and elite-accumulation damping checks are generated into [results.md](results.md).

## Caveats

Turchin's indicator is a structural stress index fit to slow multi-decade shifts in one country, rather than an identified causal estimate or calibrated probability of revolt. Population aging is included through the 20–29 age-cohort share, while AI-driven goods deflation, entertainment pacification, and the concentration of non-wage surplus inside frontier labs or state agencies are omitted from the formula.

## Quick start

```bash
uv sync
just all    # rebuild processed data, run PSI scenarios, render figures, run tests, check layout
```

Run individual pipeline stages with `just data`, `just run`, `just plot`, `just test`, and `just layout`. Upstream sources, checksums, and rebuild commands are documented in [data/README.md](data/README.md), [RESEARCH_JOURNAL.md](RESEARCH_JOURNAL.md), [LICENSE](LICENSE), and [CITATION.cff](CITATION.cff).

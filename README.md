<!-- Drafted by Gemini, 2026-12-19 -->
# Political Instability and Citizen Power in AI 2040

*AI 2027* by the superforecasters at the [AI Futures Project](https://ai-futures.org/) (Daniel Kokotajlo, Eli Lifland, Scott Alexander, Thomas Larsen, and Romeo Dean) has tracked reality closely so far, so I use their [*AI 2040*](https://ai-2040.com/) forecasts here.

In *AI 2040*, they say:

> "The rest of the world's allocation primarily goes to nuclear powers and countries with datacenters or semiconductor manufacturing, e.g., the UK, France, Germany, Israel, Russia, India, Pakistan, South Korea, and Taiwan."
>
> "In 2032 they begin distributing an average of $1,200 per person per year to the rest of the world's adult population (around 4 billion people, excluding China since they're experiencing a similar AI wealth boom). This reaches $10k by 2035."
>
> Source: AI Futures Project, [*AI 2040: Plan A*](https://ai-2040.com/AI-2040.pdf), pp. 18–19.

How would that look in practice? Would it cause instability?

Let's combine the forecasts from *AI 2027* and *AI 2040* with three models of political instability and see how it goes. All three are rough working assumptions, better than guessing with no model, and you can check every number and assumption in [results.md](results.md).

### 1. Turchin's instability model

![Modeled political instability across AI 2040 trajectories relative to 2025](docs/figures/psi_instability.png)

Peter Turchin's Political Stress Indicator rises when worker pay falls behind the economy, elites crowd over top jobs, and government debt and public distrust grow. It was fitted on United States data from 1945 to 2020, so applying it to AI requires debt and distrust assumptions (shown as shaded bands). Even across that full range, instability climbs sharply in non-hub countries and in unmanaged United States paths, while the race path breaks the model when human wages approach zero.

### 2. Educated workers losing out (Campante & Chor)

![Cognitive-to-physical wage ratio across AI 2040 trajectories](docs/figures/cognitive_premium.png)

Survey research by Filipe Campante and Davin Chor finds that bare joblessness weakly predicts protest, whereas educated people whose pay falls below expectations mobilize strongly. Because *AI 2040* models cognitive and physical wages separately, this test needs zero debt or distrust guesses. Across every fast-AI path, educated cognitive wages drop below manual labor wages before large dividends arrive.

### 3. Citizens losing taxpayer power (Rentier-State Theory)

![Citizen earned wage share of GDP and US federal permit share across AI 2040 trajectories](docs/figures/citizen_leverage.png)

States usually stay stable under stress through either huge wealth transfers or authoritarian suppression. Rentier-state theory (Michael Ross, Kevin Morrison, and Bruce Bueno de Mesquita and Alastair Smith) shows that when a state earns its money from concentrated rents instead of worker taxes, handouts calm streets while citizens lose democratic leverage and security forces grow stronger. *AI 2040* warns of this exact risk on page 28 (citing *The Intelligence Curse*):

> "These AIs say that normal people no longer have significant economic leverage over the future; human labor is largely obsolete. This puts their political leverage in jeopardy. There's still a chance that things will trend towards techno-oligarchy as corporations, politicians, and wealthy shareholders get in bed with each other and gradually disempower the common folk."
>
> Source: AI Futures Project, [*AI 2040: Plan A*](https://ai-2040.com/AI-2040.pdf), p. 28 and fn. 70.

Frontier datacenter hubs can fund dividends that make citizens state dependents, while non-hub countries face pressure to use emergency rules, oligopolies, or AI restrictions that exempt government, intelligence, military, and defense agencies. Cutting existential risk (`P(doom)`) must avoid concentrating power in ways that raise authoritarian risk (`P(Orwell)`).

## Details, code, and reproduction

- Full scenario tables, debt-assumption checks, and sensitivity runs: [results.md](results.md)
- Model code and scenario priors: [src/ai_2040_turchin/](src/ai_2040_turchin/) and [scripts/](scripts/)
- Research notes, oracle critique, and unrest literature review: [RESEARCH_JOURNAL.md](RESEARCH_JOURNAL.md) and [docs/arab_spring_unrest_review.md](docs/arab_spring_unrest_review.md)
- Data sources and checksums: [data/README.md](data/README.md), [LICENSE](LICENSE), and [CITATION.cff](CITATION.cff)

```bash
uv sync && just all
```

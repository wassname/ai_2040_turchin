<!-- Drafted by Gemini, 2026-12-19 -->
# Political Instability and Citizen Power in AI 2040

*AI 2027* by the superforecasters at the [AI Futures Project](https://ai-futures.org/) (Daniel Kokotajlo, Eli Lifland, Scott Alexander, Thomas Larsen, and Romeo Dean) has tracked reality closely so far, so I use their [*AI 2040*](https://ai-2040.com/) forecasts here.

In *AI 2040*, they say:

> "The rest of the world's allocation primarily goes to nuclear powers and countries with datacenters or semiconductor manufacturing, e.g., the UK, France, Germany, Israel, Russia, India, Pakistan, South Korea, and Taiwan."
>
> "In 2032 they begin distributing an average of $1,200 per person per year to the rest of the world's adult population (around 4 billion people, excluding China since they're experiencing a similar AI wealth boom). This reaches $10k by 2035."
>
> Source: AI Futures Project, [*AI 2040: Plan A*](https://ai-2040.com/AI-2040.pdf), pp. 18-19.

How would that look in practice? Would it cause instability?

Let's combine the forecasts from *AI 2027* and *AI 2040* with three models of political instability and see how it goes. Every chart below puts worse outcomes toward the right or top, and all three time-series plots share the same 2025 to 2035 window so you can compare them directly.

## Where the models agree and where they split

![Comparison across all three instability models showing agreement on unmanaged paths and disagreement on US Plan A with dividends](docs/figures/model_agreement.png)

All three models agree on the worst paths and the calmest path. An unmanaged AI race, a United States path without dividends, and non-hub countries relying on foreign aid score badly across every model, while a 2029 pause (Plan S) keeps shocks smallest.

The models split sharply on the optimistic United States Plan A with a Citizen's Dividend (shaded blue row). Turchin's model sees calm streets if compute revenue pays down public debt, while the other two models still flash red because educated pay drops below manual pay and citizens lose their earned share of the economy.

### 1. Turchin's instability model

![Modeled political instability across AI 2040 trajectories relative to 2025](docs/figures/psi_instability.png)

Peter Turchin's Political Stress Indicator rises when worker pay falls behind the economy, elites crowd over top jobs, and government debt and public distrust grow. Because it was fitted on United States data from 1945 to 2020, applying it to AI requires debt and distrust guesses (shown as shaded bands). Across that full range, unrest pressure climbs in non-hub countries and unmanaged United States paths, while the race path breaks the model once human wages approach zero.

### 2. Educated workers losing out (Campante & Chor)

![Loss of educated wage advantage across AI 2040 trajectories](docs/figures/cognitive_premium.png)

Survey research by Filipe Campante and Davin Chor finds that bare joblessness weakly predicts protest, whereas educated workers whose pay falls below expectations mobilize strongly. Because *AI 2040* models cognitive and manual wages separately, this chart needs zero debt or distrust guesses. Across every fast-AI path, the educated wage advantage collapses past the United States breaking point where cognitive pay falls below manual pay.

### 3. Citizens losing taxpayer power (Rentier-State Theory)

![Non-human share of GDP across AI 2040 trajectories](docs/figures/citizen_leverage.png)

States usually stay stable under stress through either large wealth transfers or authoritarian suppression. Rentier-state theory (Michael Ross, Kevin Morrison, and Bruce Bueno de Mesquita and Alastair Smith) shows that when a state gets its money from concentrated rents instead of worker taxes, handouts can calm streets while citizens lose democratic leverage and security agencies grow stronger. *AI 2040* flags this exact risk on page 28 (citing *The Intelligence Curse*):

> "These AIs say that normal people no longer have significant economic leverage over the future; human labor is largely obsolete. This puts their political leverage in jeopardy. There's still a chance that things will trend towards techno-oligarchy as corporations, politicians, and wealthy shareholders get in bed with each other and gradually disempower the common folk."
>
> Source: AI Futures Project, [*AI 2040: Plan A*](https://ai-2040.com/AI-2040.pdf), p. 28 and fn. 70.

Frontier datacenter hubs can fund dividends that leave citizens dependent on the state, while service-heavy non-hub countries face pressure to keep order with emergency rules, oligopolies, or AI restrictions that exempt government, intelligence, military, and defense agencies. Resource and energy exporters (such as Australia) get a fiscal buffer during the AI energy and mining buildout, though they still face white-collar wage inversion and rentier dependence. Cutting existential risk (`P(doom)`) must avoid concentrating power in ways that raise authoritarian risk (`P(Orwell)`).

## Details, code, and reproduction

- Full scenario tables, debt-assumption checks, and sensitivity runs: [results.md](results.md)
- Model code and scenario priors: [src/ai_2040_turchin/](src/ai_2040_turchin/) and [scripts/](scripts/)
- Research notes, oracle critique, and unrest literature review: [RESEARCH_JOURNAL.md](RESEARCH_JOURNAL.md) and [docs/arab_spring_unrest_review.md](docs/arab_spring_unrest_review.md)
- Data sources and checksums: [data/README.md](data/README.md), [LICENSE](LICENSE), and [CITATION.cff](CITATION.cff)

```bash
uv sync && just all
```

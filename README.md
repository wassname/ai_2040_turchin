<!-- Drafted by Gemini, 2026-12-19 -->
# Political Instability and Citizen Power on AI 2040 and AI 2027 Forecasts

*AI 2027* by the superforecasters at the [AI Futures Project](https://ai-futures.org/) (Daniel Kokotajlo, Eli Lifland, Scott Alexander, Thomas Larsen, and Romeo Dean) has tracked reality closely so far, so I use their [*AI 2040*](https://ai-2040.com/) forecasts here and apply Peter Turchin's social stability model alongside two simpler political-science models.

In *AI 2040*, they say:

> "The rest of the world's allocation primarily goes to nuclear powers and countries with datacenters or semiconductor manufacturing, e.g., the UK, France, Germany, Israel, Russia, India, Pakistan, South Korea, and Taiwan."
>
> "In 2032 they begin distributing an average of $1,200 per person per year to the rest of the world's adult population (around 4 billion people, excluding China since they're experiencing a similar AI wealth boom). This reaches $10k by 2035."
>
> Source: AI Futures Project, [*AI 2040: Plan A*](https://ai-2040.com/AI-2040.pdf), pp. 18–19.

How would that look in practice? Would it cause instability?

Turchin's model was fitted on past United States wages, debt, and distrust from 1945 to 2020. To generalize it to AI, we feed it *AI 2040*'s published wage paths and show the full range of debt assumptions, then check the same data under two simpler models that need zero debt guesses. We think this is a reasonable working assumption and better than no model, though you can decide for yourself.

## Comparing three models by how far we stretch their assumptions

| Model | Core question | Extra assumptions needed for AI 2040 |
|:---|:---|:---|
| Turchin PSI (2020) | Does structural unrest pressure rise? | High: needs debt and distrust priors; breaks near zero wages |
| Campante & Chor (2012, 2014) | Do returns to education collapse? | Low: uses cognitive and physical wages directly |
| Rentier / Selectorate (Ross 2001; BdM & Smith 2010) | Do citizens lose taxpayer leverage? | Lowest: uses human wage share and permit-revenue share directly |

## 1. Modeled political instability (Turchin PSI)

![Modeled political instability across AI 2040 trajectories relative to 2025](docs/figures/psi_instability.png)

Turchin's score rises when worker pay falls behind the economy, elite competition grows, and government debt and public distrust climb. Higher scores mean higher unrest pressure, scaled here against each region's 2025 starting level so United States and non-hub paths sit on one axis. Shaded bands show the full range from fixed legacy debt up to deficit spirals.

Instability jumps wherever human wages fall without massive local compute dividends. In non-hub countries that receive only foreign aid, local wage taxes shrink while compute profits go to datacenter hubs, pushing stress more than five times higher. In an unmanaged AI race (Plan D / *AI 2040* Default World), United States stress surges before human wages drop near zero and break the model.

## 2. Collapsing returns to education (Campante & Chor)

![Cognitive-to-physical wage ratio across AI 2040 trajectories](docs/figures/cognitive_premium.png)

Survey research by Filipe Campante and Davin Chor finds that bare joblessness weakly predicts protest, whereas educated workers whose pay drops below expectations mobilize strongly. Because the *AI 2040* Economic Growth Explorer models cognitive and physical wages separately, we can read this directly with zero debt or distrust guesses. Across every fast-AI path, educated cognitive wages fall below physical wages before large dividends arrive.

## 3. Citizen leverage and the stability fork (Rentier-State Theory)

![Citizen earned wage share of GDP and US federal permit share across AI 2040 trajectories](docs/figures/citizen_leverage.png)

High stress does not always end in revolution, because states stay stable through either broad wealth redistribution or authoritarian suppression. Rentier-state theory (Michael Ross, Kevin Morrison, and Bruce Bueno de Mesquita and Alastair Smith) shows that when governments earn revenue from concentrated non-tax rents instead of worker taxes, handouts calm street unrest while citizens lose democratic leverage and security agencies grow stronger. *AI 2040* (p. 18) shows that exact shift: United States federal revenue flips from 87% income tax in 2030 to 80% compute and robot permits in 2032 and nearly all permits by 2034.

Frontier datacenter hubs can fund dividends that leave citizens dependent on state transfers, while non-hub countries without compute windfalls face stronger pressure to hold order through emergency rules, oligopoly, and AI restrictions that exempt government, intelligence, military, and defense actors. *AI 2040* flags this citizen-leverage loss on page 28 (citing *The Intelligence Curse*, fn. 70):

> "These AIs say that normal people no longer have significant economic leverage over the future; human labor is largely obsolete. This puts their political leverage in jeopardy. There's still a chance that things will trend towards techno-oligarchy as corporations, politicians, and wealthy shareholders get in bed with each other and gradually disempower the common folk."
>
> Source: AI Futures Project, [*AI 2040: Plan A*](https://ai-2040.com/AI-2040.pdf), p. 28 and fn. 70.

Governance that cuts existential risk (`P(doom)`) must avoid concentrating economic or coercive power in ways that raise authoritarian risk (`P(Orwell)`).

## Limits

These are directional stress tests, rather than calibrated odds of a coup or revolution. Turchin's score was fitted to one country over slow decades and omits cheaper AI goods, entertainment pacification, and the rising land and housing costs noted in *AI 2040* (fn. 43). Full tables across all nine scenarios, debt-dilution checks, per-worker wage checks, and elite-ODE damping live in [results.md](results.md).

## Quick start

```bash
uv sync
just all    # rebuild data, run models, render all three figures, run tests, check layout
```

Source provenance, checksums, and rebuild notes are in [data/README.md](data/README.md), [RESEARCH_JOURNAL.md](RESEARCH_JOURNAL.md), [LICENSE](LICENSE), and [CITATION.cff](CITATION.cff).

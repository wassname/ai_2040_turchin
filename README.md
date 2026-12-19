# Political Instability and Citizen Power in AI 2040

<!-- Generated from docs/index.qmd by `just docs`; edit docs/index.qmd, not this file. -->

*Interactive HTML version with hoverable plots and full BibTeX citations: [wassname.github.io/ai_2040_turchin](https://wassname.github.io/ai_2040_turchin/)*

*AI 2027* ([Kokotajlo *et al.*, 2025](<https://ai-2027.com/>)) by the superforecasters at the AI Futures Project has tracked reality closely so far, so I use their *AI 2040* ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)) forecasts here.

In *AI 2040*, they say:

> "The rest of the world's allocation primarily goes to nuclear powers and countries with datacenters or semiconductor manufacturing, e.g., the UK, France, Germany, Israel, Russia, India, Pakistan, South Korea, and Taiwan."
>
> "In 2032 they begin distributing an average of \$1,200 per person per year to the rest of the world's adult population (around 4 billion people, excluding China since they're experiencing a similar AI wealth boom). This reaches \$10k by 2035."
>
> Source: AI Futures Project, *AI 2040: Plan A* ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)), pp. 18-19.

How would that look in practice? Would it cause instability?

Let's combine the forecasts from *AI 2027* and *AI 2040* with three published models of political instability and see how it goes. Every chart below puts worse outcomes toward the right or top, anchors the y-axes against real historical eras and real countries, and shares the same 2025 to 2035 timeline so you can compare them directly.

## Where the three models agree and where they split

<img src="docs/figures/model_agreement.png" data-fig-alt="Three-column dot plot comparing six AI 2040 scenarios across Turchin PSI, Campante &amp; Chor peak loss of educated wage premium, and Rentier-State non-human share of GDP, with right = worse across all three columns." alt="Where the three models agree (high risk on unmanaged paths) vs split (Plan A calms streets while eroding leverage; resource booms cushion debt only)." />

All three models agree on the worst paths and the calmest path. An unmanaged race, a United States path without dividends, and service-heavy non-hub countries score badly across every model, while a 2029 pause (Plan S) keeps shocks smallest and stays near present-day Norway.

The models split sharply on the optimistic United States Plan A with a Citizen's Dividend (shaded blue row). Turchin's model predicts calm streets if compute permits pay down public debt, while the other two models flash red because educated pay drops below manual pay and citizens lose their earned share of the economy.

**Note for Australian and resource-exporter policy readers:** *AI 2040* projects global primary energy growing more than eightfold by 2040 alongside heavy demand for iron, copper, lithium, rare earths, uranium, and solar land ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)). Adding an explicit illustrative resource-exporter track (teal) shows that an export boom cushions public debt and fiscal unrest compared with service-heavy non-hub countries, yet urban white-collar wage inversion (91% drop) and Gulf-style rentier concentration (crossing past Norway and Qatar to 77% non-human GDP) still hit hard.

## 1. Turchin's structural-demographic model

> "The key output variable in the model is the Political Stress Indicator (PSI or $`\Psi`$), which summarizes the structural-demographic pressures for instability (or, equivalently, the loss of social resilience of the modeled state)."
>
> Source: Peter Turchin and Andrey Korotayev ([Turchin and Korotayev, 2020](<https://doi.org/10.1371/journal.pone.0237458>)).

Turchin and Korotayev's model multiplies declining worker pay relative to the economy, rising competition among elite aspirants, and growing government debt paired with public distrust ([Turchin and Korotayev, 2020](<https://doi.org/10.1371/journal.pone.0237458>)). Because it was fitted on United States history from 1945 to 2020 (`PSI2020.R`), applying it to *AI 2040* requires explicit debt and distrust guesses (shown as shaded bands). Dotted lines anchor the log scale to real United States turmoil eras: 2020 sat at 80.6 (about 31x calmer 1980 levels), so a further 2x to 5x jump above 2025 represents an extreme structural shock, while the race path breaks the model once human wages approach zero.

<img src="docs/figures/psi_instability.png" data-fig-alt="Log-scale line chart of Turchin PSI from 2025 to 2035 (up = worse). US without dividend reaches 21x, service-heavy non-hubs 5.3x, US Race 3.8x in 2031 before breaking in 2032, No-AI/Plan S 2.5x, illustrative resource exporter 1.9x, and US Plan A + Dividend 0.13x if debt drops." alt="Turchin PSI unrest pressure across AI 2040 paths relative to 2025, anchored to historical US turmoil eras (2000, 2010, 2020)." />

## 2. Educated workers losing out (Campante & Chor)

> "Using the World Values Survey, we find that individuals with higher levels of schooling, but whose income outcomes fall short of that predicted by their biographical characteristics, in turn display a greater propensity to engage in protest activities."
>
> Source: Filipe Campante and Davin Chor ([Campante and Chor, 2012](<https://doi.org/10.1257/jep.26.2.167>)), ([2014](<https://doi.org/10.1016/j.jce.2014.04.010>)).

Survey studies of the Arab Spring and global protests find that bare joblessness weakly predicts protest, whereas educated workers watching their schooling returns collapse mobilize strongly ([Campante and Chor, 2012](<https://doi.org/10.1257/jep.26.2.167>)), ([2014](<https://doi.org/10.1016/j.jce.2014.04.010>)). Because *AI 2040* models cognitive and physical wages separately, this test needs zero debt or distrust guesses. Across every fast-AI path, the educated wage advantage collapses past the 45% United States breaking point where educated cognitive pay drops below manual pay, including for urban white-collar workers in resource-exporting countries like Australia.

<img src="docs/figures/cognitive_premium.png" data-fig-alt="Line chart of percentage loss in cognitive-to-physical wage ratio from 2025 to 2035 (up = worse). US Race reaches 97% loss in 2031, Non-US Plan A 91% in 2035, US Plan A 61% in 2032 and 51% in 2035, and Plan S pause stays near 22%." alt="Loss of educated (cognitive-to-physical) wage advantage across AI 2040 paths with zero debt guesses." />

## 3. Citizens losing taxpayer power (Rentier-State Theory)

> "...a 'rentier effect,' which suggests that resource-rich governments use low tax rates and patronage to dampen democratic pressures..."
>
> Source: Michael L. Ross ([Ross, 2001](<https://doi.org/10.1353/wp.2001.0011>)); ([Morrison, 2009](<https://doi.org/10.1017/S0020818309090043>)); ([Bueno de Mesquita and Smith, 2010](<https://doi.org/10.1111/j.1540-5907.2010.00463.x>)).

States usually hold stability under stress through either large wealth transfers or authoritarian suppression. Rentier-state and selectorate theory shows that when a state funds itself from concentrated rents instead of broad worker taxes, generous spending can calm streets while citizens lose democratic bargaining power and internal security agencies grow stronger ([Ross, 2001](<https://doi.org/10.1353/wp.2001.0011>)); ([Morrison, 2009](<https://doi.org/10.1017/S0020818309090043>)); ([Bueno de Mesquita and Smith, 2010](<https://doi.org/10.1111/j.1540-5907.2010.00463.x>)). Anchoring the non-human share of GDP to official ILO labor-share data ([International Labour Organization, 2026](<https://ilostat.ilo.org/topics/labour-income/>)) makes the shift concrete: Plan S keeps democracies near present-day **Norway (54%)**, while fast AI pushes non-hub countries and resource exporters past **UAE (63%)** and **Qatar (73%)** and pushes United States Plan A past **Venezuela (90%)** as federal revenue flips almost completely to AI permits.

<img src="docs/figures/citizen_leverage.png" data-fig-alt="Line chart of non-human share of GDP from 2025 to 2035 (up = less citizen taxpayer leverage). Plan S stays near Norway at 54%, Non-US / resource exporters reach 77% past UAE and Qatar, US Plan A reaches 91.5% past Venezuela, and US Race hits 99.99% in 2032." alt="Non-human share of GDP across AI 2040 paths anchored to ILOSTAT real-world benchmarks (Australia, Norway, UAE, Qatar, Venezuela)." />

*AI 2040* explicitly flags this exact citizen-leverage danger on page 28 (citing *The Intelligence Curse* ([Drago and Laine, 2025](<https://intelligence-curse.ai/>))):

> "These AIs say that normal people no longer have significant economic leverage over the future; human labor is largely obsolete. This puts their political leverage in jeopardy. There's still a chance that things will trend towards techno-oligarchy as corporations, politicians, and wealthy shareholders get in bed with each other and gradually disempower the common folk."
>
> Source: AI Futures Project, *AI 2040: Plan A* ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)), p. 28 and fn. 70.

Frontier datacenter hubs can fund dividends that make citizens state dependents, while service-heavy non-hub countries face pressure to keep order with emergency rules, oligopolies, or AI restrictions that exempt government, intelligence, military, and defense agencies. Cutting existential risk (`P(doom)`) must avoid concentrating power in ways that raise authoritarian risk (`P(Orwell)`).

## See related work

- [*The Intelligence Curse*](https://intelligence-curse.ai/) ([Drago and Laine, 2025](<https://intelligence-curse.ai/>)) argues that post-AGI states face the same rentier trap as petrostates: *"The states and companies that earn rents mostly or entirely from AI won't need to rely on people for revenue. This problem looks a lot like the plague that affects rentier states, or states that predominantly rely on rents from a resource for their wealth instead of taxes from their citizens."*
- [*AI 2040*](https://ai-2040.com/) and [*AI 2027*](https://ai-2027.com/) ([Kokotajlo *et al.*, 2025](<https://ai-2027.com/>)); ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)) publish the Economic Growth Explorer and scenario trajectories analyzed here.
- Unrest and rentier-state literature ([Ross, 2001](<https://doi.org/10.1353/wp.2001.0011>)); ([Morrison, 2009](<https://doi.org/10.1017/S0020818309090043>)); ([Bueno de Mesquita and Smith, 2010](<https://doi.org/10.1111/j.1540-5907.2010.00463.x>)); ([Campante and Chor, 2012](<https://doi.org/10.1257/jep.26.2.167>)), ([2014](<https://doi.org/10.1016/j.jce.2014.04.010>)); ([Turchin and Korotayev, 2020](<https://doi.org/10.1371/journal.pone.0237458>)), alongside our empirical check of Arab Spring unrest models in [arab_spring_unrest_review.md](https://github.com/wassname/ai_2040_turchin/blob/main/docs/arab_spring_unrest_review.md).

## Details, code, and reproduction

- Full scenario tables, debt-assumption checks, ILO benchmarks, and sensitivity runs: [results.md](https://github.com/wassname/ai_2040_turchin/blob/main/results.md)
- Model code and scenario priors: [src/ai_2040_turchin/](https://github.com/wassname/ai_2040_turchin/tree/main/src/ai_2040_turchin) and [scripts/](https://github.com/wassname/ai_2040_turchin/tree/main/scripts)
- Research notes and independent code/oracle reviews: [RESEARCH_JOURNAL.md](https://github.com/wassname/ai_2040_turchin/blob/main/RESEARCH_JOURNAL.md)
- Data sources and checksums: [data/README.md](https://github.com/wassname/ai_2040_turchin/blob/main/data/README.md), [LICENSE](https://github.com/wassname/ai_2040_turchin/blob/main/LICENSE), and [CITATION.cff](https://github.com/wassname/ai_2040_turchin/blob/main/CITATION.cff)

``` bash
uv sync && just all
```

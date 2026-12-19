# Political Instability and Citizen Power in AI 2040

<!-- Generated from docs/index.qmd by `just docs`; edit docs/index.qmd, not this file. -->

*Interactive HTML site with linked scenario filters, hoverable charts, sortable table, and full BibTeX citations: [wassname.github.io/instability-2040](https://wassname.github.io/instability-2040/)*

AI alignment faces two dangers: misaligned AI taking power (`P(doom)`), and obedient AI concentrating power in the hands of authoritarians ([`P(Orwell)`](https://wassname.com/agenda-character.html)). What happens to political stability and citizen power if fast AI turns workers from taxpayers into dependents, especially outside United States datacenter hubs?

> "The states and companies that earn rents mostly or entirely from AI won't need to rely on people for revenue. This problem looks a lot like the plague that affects rentier states, or states that predominantly rely on rents from a resource for their wealth instead of taxes from their citizens."
>
> Source: Luke Drago and Rudolf Laine, *The Intelligence Curse* ([Drago and Laine, 2025](<https://intelligence-curse.ai/>)).

*AI 2027* ([Kokotajlo *et al.*, 2025](<https://ai-2027.com/>)) by the superforecasters at the AI Futures Project has tracked reality closely so far, so I use their *AI 2040* ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)) forecasts here to test what three published models of political instability predict.

In *AI 2040*, they say:

> "The rest of the world's allocation primarily goes to nuclear powers and countries with datacenters or semiconductor manufacturing..."
>
> "In 2032 they begin distributing an average of **\$1,200 per person per year** to the rest of the world's adult population... This reaches **\$10k by 2035**."
>
> Source: AI Futures Project, *AI 2040: Plan A* ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)), pp. 18-19 (emphasis added).

How would that look in practice? Would it cause instability?

Since I am Australian and work in the resources sector, I noticed that a big slice of AI buildout spending flows straight to energy and mineral exporters, with global primary energy projected to climb more than eightfold by 2040 ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)). That means resource-rich countries like Australia (my home) differ from service-heavy non-hubs like New Zealand (my birth country) in both the **size** and the **reliability** of household support. Foreign charity (\$1,200 to \$10k per year) depends on American voter goodwill, whereas even a conservative 4x Australian export boom (under half *AI 2040*'s 8.9x Rest of World GDP growth, assuming automated mining does not crash commodity prices) could scale Australia's existing ~\$27,230/yr welfare baseline roughly 4x to ~\$109k/yr under domestic control, cushioning Model 1's budget crunch while leaving urban white-collar wage collapse (Model 2) and rentier dependence (Model 3) untouched. To help policy planners in both countries, I separate non-US countries into **Non-US (resources)** and **Non-US (services)** below.

## Three models side by side (two unrest + one power concentration)

<img src="docs/figures/model_agreement.png" data-fig-alt="Three-panel linear small-multiple time chart from 2025 to 2035 with US 2025 aligned horizontally across all three panels: Turchin unrest (0x to 6x, US no dividend climbs to 21x), Campante &amp; Chor educated pay loss (0% to 100%), and Ross Rentier non-human GDP share (40% to 100%)." alt="Three side-by-side linear time charts from 2025 to 2035 (two unrest models plus one power-concentration model, US 2025 baseline aligned): US Plan A lowers modeled unrest while white-collar pay loss and non-human GDP share still climb." />

All three models agree on the worst paths and the calmest path. **US Race**, **US no dividend**, and **Non-US (services)** climb sharply in every panel, while **Plan S pause** stays closest to today and near present-day Norway.

The models split sharply on **US Plan A** (blue), the only path that diverges across panels. Huge Citizen's Dividends plus permit-funded debt paydown push Turchin's street-unrest score down to 0.13x, whereas white-collar pay and citizen taxpayer share still collapse.

## Model assumptions and limits

All models are wrong, and some are useful (George Box). Extrapolating historical political models onto an AI boom requires real leaps, yet an explicit imperfect model still beats guessing with no model at all (which is still a model, just one with hidden assumptions). Each model below rests on one main leap:

- Turchin and Korotayev ([2020](<https://doi.org/10.1371/journal.pone.0237458>)) modeled slow income shifts between human workers, rival elites, and state budgets. Applying it to AI assumes falling human wage share drives street unrest even when 9x to 11x GDP growth dilutes old debt and dividends replace paychecks.
- Campante and Chor ([2014](<https://doi.org/10.1016/j.jce.2014.04.010>)) found that university graduates whose expected careers collapse have the networks and skills to organize backlash, even when manual wages look more equal. Because *AI 2040* automates cognitive (mostly university-educated white-collar) work before manual work, applying it to AI assumes falling relative educated pay still sparks protest even if cheap AI goods lift absolute living standards.
- Rentier-state theory ([Ross, 2001](<https://doi.org/10.1353/wp.2001.0011>)); ([Morrison, 2009](<https://doi.org/10.1017/S0020818309090043>)); ([Bueno de Mesquita and Smith, 2010](<https://doi.org/10.1111/j.1540-5907.2010.00463.x>)) tracks power concentration (`P(Orwell)`) rather than bare street unrest. *The Intelligence Curse* ([Drago and Laine, 2025](<https://intelligence-curse.ai/>)) already laid out this qualitative argument for AI using Ross, selectorate theory, and Norway before *AI 2040* existed; here we put *AI 2040*'s 2026 numbers and real ILOSTAT country benchmarks onto that argument. The core leap is assuming that without an explicit plan for broadly held citizen equity or Norway-style democratic oversight, rising non-human GDP drifts toward narrow state or corporate rent capture.
- Because *AI 2040* models Rest of World as one aggregate, the teal **Non-US (resources)** path (Australia, Canada, Chile) is an illustrative Model 1 split assuming domestic commodity royalties fund up to 15% of GDP in transfers (roughly scaling Australia's ~\$27k welfare baseline 4x under a 4x boom). Distributing royalties from existing rents does not raise non-labor GDP share without a separate added-output model, so both non-US paths share one purple line in Models 2 and 3; national economic independence is not citizen economic independence, because a resource exporter can fund domestic UBI while still drifting toward a rentier state.

## 1. Unrest: Turchin & Korotayev (2020)

> "The key output variable in the model is the Political Stress Indicator (PSI or $`\Psi`$), which summarizes the structural-demographic pressures for instability (or, equivalently, the loss of social resilience of the modeled state)."
>
> Source: Peter Turchin and Andrey Korotayev ([Turchin and Korotayev, 2020](<https://doi.org/10.1371/journal.pone.0237458>)).

Turchin and Korotayev's stress score rises when worker pay falls behind the economy, elites crowd over top jobs, and government debt and public distrust climb ([Turchin and Korotayev, 2020](<https://doi.org/10.1371/journal.pone.0237458>)). Past United States turmoil eras anchor the linear scale (2020 sat at 80.6, about 31x calmer 1980 levels), showing severe stress in unmanaged paths and service-heavy non-hubs, a softer debt cushion in resource exporters, and a drop in **US Plan A** only if compute permits pay down debt.

Technical details and code: reproduces upstream `PSI2020.R` verbatim in [turchin.py](https://github.com/wassname/instability-2040/blob/main/src/ai_2040_turchin/turchin.py), maps *AI 2040* Economic Growth Explorer series and explicit Low/Central/High debt priors in [scenarios.py](https://github.com/wassname/instability-2040/blob/main/src/ai_2040_turchin/scenarios.py), and audits fixed-2025 debt, fixed `$37T` real debt, and per-worker wages in [results.md](https://github.com/wassname/instability-2040/blob/main/results.md).

<img src="docs/figures/psi_instability.png" data-fig-alt="Linear-scale line chart of Turchin PSI from 2025 to 2035 (up = worse, capped at 6x). US no dividend climbs off scale to 21x, Non-US (services) reaches 5.3x, US Race hits 3.8x in 2031 before breaking in 2032, Plan S pause 2.5x, Non-US (resources) 1.9x, and US Plan A drops to 0.13x if debt drops." alt="Turchin structural unrest pressure from 2025 to 2035 relative to 2025 (linear scale), anchored to US 2010 and 2020." />

## 2. Educated pay loss: Campante & Chor (2014)

> "Using the World Values Survey, we find that individuals with higher levels of schooling, but whose income outcomes fall short of that predicted by their biographical characteristics, in turn display a greater propensity to engage in protest activities."
>
> Source: Filipe Campante and Davin Chor ([Campante and Chor, 2012](<https://doi.org/10.1257/jep.26.2.167>)), ([2014](<https://doi.org/10.1016/j.jce.2014.04.010>)).

Survey research finds that bare joblessness weakly predicts protest, whereas educated workers watching their schooling returns fall mobilize strongly ([Campante and Chor, 2012](<https://doi.org/10.1257/jep.26.2.167>)), ([2014](<https://doi.org/10.1016/j.jce.2014.04.010>)). Compared with the 1970s United States graduate glut (about a 10% drop in the college wage ratio ([Katz and Murphy, 1992](<https://doi.org/10.2307/2118323>))), every fast-AI path pushes educated cognitive pay past the 45% parity mark where cognitive work earns less than manual labor.

Technical details and code: computes the percentage drop in `wc / wp` from 2025 with zero debt or distrust guesses directly from [econ_explorer_outputs.json](https://github.com/wassname/instability-2040/blob/main/data/interim/econ_explorer_outputs.json) inside [plot_psi.py](https://github.com/wassname/instability-2040/blob/main/scripts/plot_psi.py) (with `±1 yr` adoption-timing ranges shown on hover).

<img src="docs/figures/cognitive_premium.png" data-fig-alt="Line chart of educated wage-advantage loss from 2025 to 2035 (up = worse). US Race reaches 97% in 2031, Non-US reaches 91% in 2035, US Plan A hits 61% peak (51% in 2035), and Plan S pause stays near 22%." alt="Educated wage-advantage loss from 2025 to 2035 with zero debt guesses, anchored to the 1970s US glut (10%) and US parity (45%)." />

## 3. Rentier GDP share: Ross (2001)

> "...a 'rentier effect,' which suggests that resource-rich governments use low tax rates and patronage to dampen democratic pressures..."
>
> Source: Michael L. Ross ([Ross, 2001](<https://doi.org/10.1353/wp.2001.0011>)); ([Morrison, 2009](<https://doi.org/10.1017/S0020818309090043>)); ([Bueno de Mesquita and Smith, 2010](<https://doi.org/10.1111/j.1540-5907.2010.00463.x>)).

When a state funds itself from concentrated rents instead of worker taxes, handouts can calm streets while citizens lose democratic bargaining power and security agencies grow stronger ([Ross, 2001](<https://doi.org/10.1353/wp.2001.0011>)); ([Morrison, 2009](<https://doi.org/10.1017/S0020818309090043>)); ([Bueno de Mesquita and Smith, 2010](<https://doi.org/10.1111/j.1540-5907.2010.00463.x>)). Anchoring non-human GDP share to official ILO labor-share data ([International Labour Organization, 2026](<https://ilostat.ilo.org/topics/labour-income/>)) makes the shift concrete: **Plan S pause** stays near **Norway (54%)**, **Non-US** crosses **UAE (63%)** and **Qatar (73%)**, and **US Plan A** crosses **Venezuela (90%)** as federal revenue shifts to AI permits.

Technical details and code: plots `100% - (human_cog_share + human_phys_share)` directly from [econ_explorer_outputs.json](https://github.com/wassname/instability-2040/blob/main/data/interim/econ_explorer_outputs.json) via [03_build_processed.py](https://github.com/wassname/instability-2040/blob/main/scripts/data/03_build_processed.py) and [plot_psi.py](https://github.com/wassname/instability-2040/blob/main/scripts/plot_psi.py), with verified ILOSTAT SDG 10.4.1 country anchors stored in [scenarios.py](https://github.com/wassname/instability-2040/blob/main/src/ai_2040_turchin/scenarios.py).

<img src="docs/figures/citizen_leverage.png" data-fig-alt="Line chart of non-human share of GDP from 2025 to 2035 (up = worse). Plan S pause stays near Norway at 54%, Non-US reaches 77% past UAE and Qatar, US Plan A reaches 92% past Venezuela, and US Race hits 100% in 2032." alt="Non-human share of GDP from 2025 to 2035 anchored to ILOSTAT data for Australia, Norway, UAE, Qatar, and Venezuela." />

*AI 2040* flags this exact citizen-leverage danger on page 28 (citing *The Intelligence Curse* ([Drago and Laine, 2025](<https://intelligence-curse.ai/>))):

> "These AIs say that normal people no longer have significant economic leverage over the future; human labor is largely obsolete. This puts their political leverage in jeopardy. There's still a chance that things will trend towards techno-oligarchy as corporations, politicians, and wealthy shareholders get in bed with each other and gradually disempower the common folk."
>
> Source: AI Futures Project, *AI 2040: Plan A* ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)), p. 28 and fn. 70.

Frontier datacenter hubs can fund dividends that leave citizens dependent on the state, while service-heavy non-hub countries face pressure to use emergency rules, oligopolies, or AI restrictions that exempt government, intelligence, military, and defense agencies. Cutting existential risk (`P(doom)`) must avoid concentrating power in ways that raise authoritarian risk (`P(Orwell)`).

## See related work

- [*The Intelligence Curse*](https://intelligence-curse.ai/) ([Drago and Laine, 2025](<https://intelligence-curse.ai/>)) develops the AI rentier-state parallel quoted at the top of this page.
- Forethought's [*AI-Enabled Coups*](https://www.forethought.org/research/ai-enabled-coups-how-a-small-group-could-use-ai-to-seize-power#42-conventional-coups-and-backsliding) ([Davidson, Finnveden and Hadshar, 2025](<https://www.forethought.org/research/ai-enabled-coups-how-a-small-group-could-use-ai-to-seize-power#42-conventional-coups-and-backsliding>)) warns in section 4.2 that *"if governments can generate massive revenue from taxing AI projects rather than citizens, heads of state may lose their economic incentive to ensure citizens prosper,"* while Philip Trammell's [*Is labor a luxury in the long run?*](https://www.forethought.org/research/is-labor-a-luxury-in-the-long-run#typical-wage-share-low-vs-labor-share-zero) ([Trammell, 2026](<https://www.forethought.org/research/is-labor-a-luxury-in-the-long-run#typical-wage-share-low-vs-labor-share-zero>)) examines why typical wages as a share of GDP fall sharply under automation.
- 80,000 Hours' [*Extreme power concentration*](https://80000hours.org/problem-profiles/extreme-power-concentration/#this-could-lead-to-unprecedented-concentration-of-political-power) profile ([Hadshar, 2025](<https://80000hours.org/problem-profiles/extreme-power-concentration/#this-could-lead-to-unprecedented-concentration-of-political-power>)) and interviews contrast [Daniel Kokotajlo](https://80000hours.org/podcast/episodes/daniel-kokotajlo-ai-2040-plan-a/#how-plan-a-addresses-concentration-of-power-011218) ([Kokotajlo, 2026](<https://80000hours.org/podcast/episodes/daniel-kokotajlo-ai-2040-plan-a/#how-plan-a-addresses-concentration-of-power-011218>)) (expecting permit dividends to *"shift some power around"*) with [Rose Hadshar](https://80000hours.org/podcast/episodes/rose-hadshar-ai-extreme-power-concentration/#dynamic-2-when-ai-labour-means-governments-no-longer-need-their-citizens-003206) ([Hadshar, 2026](<https://80000hours.org/podcast/episodes/rose-hadshar-ai-extreme-power-concentration/#dynamic-2-when-ai-labour-means-governments-no-longer-need-their-citizens-003206>)) (*"even if there is redistribution, I'm still concerned about what the political ramifications of this would be"*) and [Anton Leicht](https://80000hours.org/podcast/episodes/anton-leicht-middle-powers-agi-left-behind/#policies-to-avoid-mass-ai-layoffs-004747) ([Leicht, 2026](<https://80000hours.org/podcast/episodes/anton-leicht-middle-powers-agi-left-behind/#policies-to-avoid-mass-ai-layoffs-004747>)) on how middle powers lose their labor tax base.
- [*AI 2040*](https://ai-2040.com/) and [*AI 2027*](https://ai-2027.com/) ([Kokotajlo *et al.*, 2025](<https://ai-2027.com/>)); ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)) publish the Economic Growth Explorer and scenario trajectories analyzed here.
- Unrest and rentier-state literature ([Katz and Murphy, 1992](<https://doi.org/10.2307/2118323>)); ([Ross, 2001](<https://doi.org/10.1353/wp.2001.0011>)); ([Morrison, 2009](<https://doi.org/10.1017/S0020818309090043>)); ([Bueno de Mesquita and Smith, 2010](<https://doi.org/10.1111/j.1540-5907.2010.00463.x>)); ([Campante and Chor, 2012](<https://doi.org/10.1257/jep.26.2.167>)), ([2014](<https://doi.org/10.1016/j.jce.2014.04.010>)); ([Turchin and Korotayev, 2020](<https://doi.org/10.1371/journal.pone.0237458>)), alongside our empirical check of Arab Spring unrest models in [arab_spring_unrest_review.md](https://github.com/wassname/instability-2040/blob/main/docs/arab_spring_unrest_review.md).

## Details, code, and reproduction

- Full scenario tables, debt-assumption checks, ILO benchmarks, and sensitivity runs: [results.md](https://github.com/wassname/instability-2040/blob/main/results.md)
- Model code and scenario priors: [src/ai_2040_turchin/](https://github.com/wassname/instability-2040/tree/main/src/ai_2040_turchin) and [scripts/](https://github.com/wassname/instability-2040/tree/main/scripts)
- Research notes and independent code/oracle reviews: [RESEARCH_JOURNAL.md](https://github.com/wassname/instability-2040/blob/main/RESEARCH_JOURNAL.md)
- Data sources and checksums: [data/README.md](https://github.com/wassname/instability-2040/blob/main/data/README.md), [LICENSE](https://github.com/wassname/instability-2040/blob/main/LICENSE), and [CITATION.cff](https://github.com/wassname/instability-2040/blob/main/CITATION.cff)

``` bash
uv sync && just all
```

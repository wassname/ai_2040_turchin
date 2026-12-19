# Political Instability and Citizen Power in AI 2040

<!-- Generated from docs/index.qmd by `just docs`; edit docs/index.qmd, not this file. -->

*Interactive HTML site with linked scenario filters, hoverable charts, sortable table, and full BibTeX citations: [wassname.github.io/ai_2040_turchin](https://wassname.github.io/ai_2040_turchin/)*

AI alignment faces two dangers: misaligned AI taking power (`P(doom)`), and obedient AI concentrating power in the hands of authoritarians ([`P(Orwell)`](https://wassname.com/agenda-character.html)). What happens to political stability and citizen power if fast AI turns workers from taxpayers into dependents, especially outside United States datacenter hubs?

> "The states and companies that earn rents mostly or entirely from AI won't need to rely on people for revenue. This problem looks a lot like the plague that affects rentier states, or states that predominantly rely on rents from a resource for their wealth instead of taxes from their citizens."
>
> Source: Luke Drago and Rudolf Laine, *The Intelligence Curse* ([Drago and Laine, 2025](<https://intelligence-curse.ai/>)).

*AI 2027* ([Kokotajlo *et al.*, 2025](<https://ai-2027.com/>)) by the superforecasters at the AI Futures Project has tracked reality closely so far, so I use their *AI 2040* ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)) forecasts here to test what published models of political instability predict.

In *AI 2040*, they say:

> "The rest of the world's allocation primarily goes to nuclear powers and countries with datacenters or semiconductor manufacturing..."
>
> "In 2032 they begin distributing an average of **\$1,200 per person per year** to the rest of the world's adult population... This reaches **\$10k by 2035**."
>
> Source: AI Futures Project, *AI 2040: Plan A* ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)), pp. 18-19 (emphasis added).

How would that look in practice? Would it cause instability?

Since I am Australian and work in the resources sector, I noticed that a big slice of AI buildout spending flows straight to energy and mineral exporters, with global primary energy projected to climb more than eightfold by 2040 in *AI 2040* ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)). That means resource-rich countries like Australia (my home) get a real fiscal buffer compared with service-heavy non-hub countries like New Zealand (my birth country). To help policy planners in both countries, I separate non-US countries into **Non-US (resources)** and **Non-US (services)** across all three linear charts below (every chart runs from 2025 to 2035, points upward for worse outcomes, and anchors its scale to real historical eras or countries).

## Three models side by side

<img src="docs/figures/model_agreement.png" data-fig-alt="Three-panel linear small-multiple time chart from 2025 to 2035 with no shading and US 2025 aligned horizontally across all three panels: Turchin unrest (0x to 6x, US no dividend climbs to 21x), Campante &amp; Chor educated pay loss (0% to 100%), and Ross Rentier non-human GDP share (40% to 100%)." alt="Three side-by-side linear time charts from 2025 to 2035 (all up = worse, US 2025 baseline aligned across all three panels, no shading): US Plan A lowers modeled unrest while educated pay loss and non-human GDP share still climb." />

All three models agree on the worst paths and the calmest path. **US Race**, **US no dividend**, and **Non-US (services)** climb sharply in every panel, while **Plan S pause** keeps shocks smallest and stays near present-day Norway.

The models split sharply on **US Plan A** (blue), the only path that diverges across panels. In Turchin's equations, huge Citizen's Dividends plus permit-funded debt paydown push street-unrest pressure down to 0.13x, whereas Campante & Chor and Rentier-State Theory look at earned wages and who funds the state, which still collapse even when dividends are generous.

## Model assumptions and limits

All models are wrong, and some are useful (George Box). Extrapolating historical political models onto an AI boom requires real liberties, yet an explicit imperfect model still beats guessing with no model at all (which is still a model, just one with hidden assumptions).

- Turchin and Korotayev ([2020](<https://doi.org/10.1371/journal.pone.0237458>)) originally modeled slow shifts of income and power between human workers, rival elites, and state budgets in one economy. Here we treat AI and robot capital as an automated class taking labor's share of output, and we test both dividend and no-dividend cases across wide debt guesses.
- Campante and Chor ([2014](<https://doi.org/10.1016/j.jce.2014.04.010>)) originally measured educated graduates whose incomes fell below what their schooling predicted (such as pre-2011 Egypt and Tunisia). Here we map that onto *AI 2040*'s drop in cognitive wages relative to manual wages, treating white-collar workers as the educated class losing its return first.
- Rentier-state theory ([Ross, 2001](<https://doi.org/10.1353/wp.2001.0011>)); ([Morrison, 2009](<https://doi.org/10.1017/S0020818309090043>)); ([Bueno de Mesquita and Smith, 2010](<https://doi.org/10.1111/j.1540-5907.2010.00463.x>)) originally studied petrostates funded by oil wells instead of citizen taxes. Here we treat AI compute permits and booming mineral or energy exports as the same kind of concentrated non-tax rent that erodes taxpayer bargaining power even when handouts keep streets calm.
- Because *AI 2040* models the Rest of World as one aggregate, the teal **Non-US (resources)** track (Australia, Canada, Chile) is an illustrative split in Model 1 assuming commodity royalties cushion public debt and fund up to 15% of GDP in transfers. Distributing royalties from existing rents does not raise non-labor GDP share without a separate added-output model, so both non-US paths share one purple line in Models 2 and 3. The broader lesson holds either way: national economic independence is not citizen economic independence, because a resource exporter could afford domestic UBI while still drifting toward a rentier state whose government no longer relies on taxpayers.

## 1. Unrest: Turchin & Korotayev (2020)

> "The key output variable in the model is the Political Stress Indicator (PSI or $`\Psi`$), which summarizes the structural-demographic pressures for instability (or, equivalently, the loss of social resilience of the modeled state)."
>
> Source: Peter Turchin and Andrey Korotayev ([Turchin and Korotayev, 2020](<https://doi.org/10.1371/journal.pone.0237458>)).

Turchin and Korotayev multiply declining worker pay, rising competition among elite aspirants, and rising government debt paired with public distrust ([Turchin and Korotayev, 2020](<https://doi.org/10.1371/journal.pone.0237458>)). Because it was fitted on United States history from 1945 to 2020 (`PSI2020.R`), applying it to *AI 2040* requires explicit debt and distrust guesses (shaded bands). Dotted lines anchor the linear scale to past United States turmoil eras: 2020 sat at 80.6 (about 31x calmer 1980 levels), so a further 2x to 5x jump above 2025 is a huge structural shift, while **US no dividend** climbs off the top of the 6x cap to 21x and **US Race** breaks the model once human wages near zero in 2032.

<img src="docs/figures/psi_instability.png" data-fig-alt="Linear-scale line chart of Turchin PSI from 2025 to 2035 (up = worse, capped at 6x). US no dividend climbs off scale to 21x, Non-US (services) reaches 5.3x, US Race hits 3.8x in 2031 before breaking in 2032, Plan S pause 2.5x, Non-US (resources) 1.9x, and US Plan A drops to 0.13x if debt drops." alt="Turchin structural unrest pressure from 2025 to 2035 relative to 2025 (linear scale), anchored to US 2010 and 2020." />

## 2. Educated pay loss: Campante & Chor (2014)

> "Using the World Values Survey, we find that individuals with higher levels of schooling, but whose income outcomes fall short of that predicted by their biographical characteristics, in turn display a greater propensity to engage in protest activities."
>
> Source: Filipe Campante and Davin Chor ([Campante and Chor, 2012](<https://doi.org/10.1257/jep.26.2.167>)), ([2014](<https://doi.org/10.1016/j.jce.2014.04.010>)).

Survey studies of the Arab Spring and global protests find that bare joblessness weakly predicts protest, whereas educated people watching their schooling returns fall mobilize strongly ([Campante and Chor, 2012](<https://doi.org/10.1257/jep.26.2.167>)), ([2014](<https://doi.org/10.1016/j.jce.2014.04.010>)). Because *AI 2040* models cognitive and manual wages separately, this test needs zero debt or distrust guesses. Historical reference: during the 1970s United States graduate glut, the college wage ratio dropped about 10% ([Katz and Murphy, 1992](<https://doi.org/10.2307/2118323>)); across every fast-AI path here, educated pay drops past the 45% United States parity mark where cognitive pay falls below manual pay.

<img src="docs/figures/cognitive_premium.png" data-fig-alt="Line chart of educated wage-advantage loss from 2025 to 2035 (up = worse) with +/-1 year adoption-timing shading (not confidence intervals). US Race reaches 97% in 2031, Non-US reaches 91% in 2035, US Plan A hits 61% peak (51% in 2035), and Plan S pause stays near 22%." alt="Educated wage-advantage loss from 2025 to 2035 with zero debt guesses, anchored to the 1970s US glut (10%) and US parity (45%)." />

## 3. Rentier GDP share: Ross (2001)

> "...a 'rentier effect,' which suggests that resource-rich governments use low tax rates and patronage to dampen democratic pressures..."
>
> Source: Michael L. Ross ([Ross, 2001](<https://doi.org/10.1353/wp.2001.0011>)); ([Morrison, 2009](<https://doi.org/10.1017/S0020818309090043>)); ([Bueno de Mesquita and Smith, 2010](<https://doi.org/10.1111/j.1540-5907.2010.00463.x>)).

States usually hold stability under stress through either large wealth transfers or authoritarian suppression. Rentier-state and selectorate theory shows that when a state funds itself from concentrated rents instead of worker taxes, handouts can calm streets while citizens lose democratic leverage and security agencies grow stronger ([Ross, 2001](<https://doi.org/10.1353/wp.2001.0011>)); ([Morrison, 2009](<https://doi.org/10.1017/S0020818309090043>)); ([Bueno de Mesquita and Smith, 2010](<https://doi.org/10.1111/j.1540-5907.2010.00463.x>)). Anchoring non-human GDP share to official ILO labor-share data ([International Labour Organization, 2026](<https://ilostat.ilo.org/topics/labour-income/>)) makes the levels concrete: **Plan S pause** stays near **Norway (54%)**, **Non-US** paths cross **UAE (63%)** and **Qatar (73%)**, and **US Plan A** crosses **Venezuela (90%)** as federal revenue shifts to AI permits.

<img src="docs/figures/citizen_leverage.png" data-fig-alt="Line chart of non-human share of GDP from 2025 to 2035 (up = worse) with +/-1 year adoption-timing shading (not confidence intervals). Plan S pause stays near Norway at 54%, Non-US reaches 77% past UAE and Qatar, US Plan A reaches 92% past Venezuela, and US Race hits 100% in 2032." alt="Non-human share of GDP from 2025 to 2035 anchored to ILOSTAT data for Australia, Norway, UAE, Qatar, and Venezuela." />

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
- Unrest and rentier-state literature ([Katz and Murphy, 1992](<https://doi.org/10.2307/2118323>)); ([Ross, 2001](<https://doi.org/10.1353/wp.2001.0011>)); ([Morrison, 2009](<https://doi.org/10.1017/S0020818309090043>)); ([Bueno de Mesquita and Smith, 2010](<https://doi.org/10.1111/j.1540-5907.2010.00463.x>)); ([Campante and Chor, 2012](<https://doi.org/10.1257/jep.26.2.167>)), ([2014](<https://doi.org/10.1016/j.jce.2014.04.010>)); ([Turchin and Korotayev, 2020](<https://doi.org/10.1371/journal.pone.0237458>)), alongside our empirical check of Arab Spring unrest models in [arab_spring_unrest_review.md](https://github.com/wassname/ai_2040_turchin/blob/main/docs/arab_spring_unrest_review.md).

## Details, code, and reproduction

- Full scenario tables, debt-assumption checks, ILO benchmarks, and sensitivity runs: [results.md](https://github.com/wassname/ai_2040_turchin/blob/main/results.md)
- Model code and scenario priors: [src/ai_2040_turchin/](https://github.com/wassname/ai_2040_turchin/tree/main/src/ai_2040_turchin) and [scripts/](https://github.com/wassname/ai_2040_turchin/tree/main/scripts)
- Research notes and independent code/oracle reviews: [RESEARCH_JOURNAL.md](https://github.com/wassname/ai_2040_turchin/blob/main/RESEARCH_JOURNAL.md)
- Data sources and checksums: [data/README.md](https://github.com/wassname/ai_2040_turchin/blob/main/data/README.md), [LICENSE](https://github.com/wassname/ai_2040_turchin/blob/main/LICENSE), and [CITATION.cff](https://github.com/wassname/ai_2040_turchin/blob/main/CITATION.cff)

``` bash
uv sync && just all
```

# Political Instability and Citizen Power in AI 2040

Michael J. Clark 2026-12-20

<!-- Generated from docs/index.qmd by `just docs`; edit docs/index.qmd, not this file. -->

*Interactive HTML site with scenario filters, hoverable charts, sortable table, and BibTeX citation: [wassname.github.io/instability-2040](https://wassname.github.io/instability-2040/) · Animated dashboard: [wassname.github.io/instability-2040/dashboard](https://wassname.github.io/instability-2040/dashboard/)*

How do the plans in *AI 2040* ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)) affect political instability and citizen power ([P(Orwell)](https://wassname.com/agenda-character.html)) when plugged straight into historical models of unrest?

<img src="docs/figures/model_agreement.png" data-fig-alt="Two-panel linear small-multiple time chart from 2025 to 2040 with US 2025 aligned horizontally across both panels: Street unrest (PSI, Turchin 2020) and Lost human economic power (Non-labor GDP, Ross 2001)." alt="Handouts calm modeled US street unrest (left, blue) while human economic power collapses past Venezuela across every fast-AI path (right)." />

## Key findings

- Only **Plan A: US** (blue) splits the two models: large dividends and debt paydown calm modeled street unrest (0.08x by 2040), while earned worker share collapses below Venezuela (95% non-human GDP).
- Without generous domestic transfers, modeled street unrest explodes: **Plan D (Race): US** breaks the model in 2032, **Plan A: US (no dividend)** climbs off scale, and **Plan A: Non-US (services)** rises twelvefold by 2040.
- Resource exporters like Australia can fund larger, steadier domestic transfers from the energy and mining boom than foreign aid provides, softening budget stress while still losing worker leverage.
- **Plan S (Pause): US** is the only path that preserves broad worker leverage (staying near Norway), though pre-AI wage erosion and debt still push unrest gradually upward.
- Cutting AI takeover risk by nationalising one US project (**Plan B**) doubles the *AI 2040* authors' own probability of extreme power concentration.

## Framing

The forecasts in *AI 2027* ([Kokotajlo *et al.*, 2025](<https://ai-2027.com/>)) tracked reality closely, and the authors' follow-up *AI 2040* ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)) is strong, yet it leaves a big gap: we want actions that cut P(doom) without raising [P(Orwell)](https://wassname.com/agenda-character.html). Standard models of political stability generalize reasonably well to these scenarios, so I plugged the published *AI 2040* numbers straight into three of them. Essentially you treat AI as a new class of workers replacing humans and concentrating power into a small slice of elites, or replacing the elites too if misaligned.

The core mechanism is simple: handouts can keep streets quiet, yet once wages are replaced by state checks, citizens cannot strike and rulers no longer depend on taxpayers. In *AI 2040*, foreign aid pays non-US adults **"\$1,200 per person per year... reaching \$10k by 2035"** against **\$1M** in the United States, setting up the rentier trap from *The Intelligence Curse*:

> "The states and companies that earn rents mostly or entirely from AI **won't need to rely on people for revenue**... like the plague that affects **rentier states**." (*The Intelligence Curse*, Drago and Laine ([2025](<https://intelligence-curse.ai/>)))

Since I live in Australia and work in resources (and was born in New Zealand), I split non-US countries into **Non-US (resources)** and **Non-US (services)**. With *AI 2040* projecting global primary energy climbing more than eightfold by 2040 ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)), resource exporters like Australia can fund far larger, steadier domestic transfers than service economies like New Zealand (a 4x boom could scale Australia's ~\$27k welfare baseline toward ~\$109k), though we still lose worker leverage.

["All models are wrong, but some are useful"](https://en.wikipedia.org/wiki/All_models_are_wrong) (George Box). Plugging AI forecasts into historical models takes real leaps (see [Model assumptions and limits](#model-assumptions-and-limits)), yet an explicit model still beats guessing with hidden assumptions.

## 1. Street unrest (PSI, Turchin 2020)

Large dividends calm modeled street unrest in the United States, while missing dividends or small foreign aid drive severe pressure.

> "The Political Stress Indicator (PSI or $`\Psi`$)... summarizes the **structural-demographic pressures for instability** (or, equivalently, the **loss of social resilience** of the modeled state)." (Turchin and Korotayev ([2020](<https://doi.org/10.1371/journal.pone.0237458>)))

Turchin and Korotayev's score rises when typical adult income falls behind the economy, elites crowd over top roles, and debt and distrust climb ([Turchin and Korotayev, 2020](<https://doi.org/10.1371/journal.pone.0237458>)). Historical lines are rescaled structural analogies rather than fixed revolution cutoffs: **US 1860 Civil War** sits at 2.9x to 4.3x ([Turchin, 2013](<https://escholarship.org/uc/item/6qp8x28p>)), and **England 1640 / France 1789** sits underneath at ~2.7x. **Plan S (Pause): US** still climbs to 3.8x because pre-AI wage erosion and rising debt continue without dividends, tracking Turchin's no-AI US trend (4.0x).

<img src="docs/figures/psi_instability.png" data-fig-alt="Linear-scale line chart of Turchin PSI from 2025 to 2040 (up = worse, capped at 6x). US Race breaks in 2032, US no dividend climbs off scale to 147x, Non-US (services) to 12x, Non-US (resources) to 7x by 2040, Plan S pause reaches 3.8x, and US Plan A stays at 0.08x if debt drops." alt="Only US Plan A with dividends (blue) stays calm; every no-dividend or aid-only path crosses Civil War stress levels." />

<details class="tech-note">

<summary>

Technical details and code (Model 1)

</summary>

Reproduces upstream `PSI2020.R` verbatim in [turchin.py](https://github.com/wassname/instability-2040/blob/main/src/ai_2040_turchin/turchin.py), maps *AI 2040* Economic Growth Explorer series and Low/Central/High debt priors in [scenarios.py](https://github.com/wassname/instability-2040/blob/main/src/ai_2040_turchin/scenarios.py), tests separating handouts out of elite crowding in the [Appendix](#appendix-turchin-with-wages-and-handouts-separated), and audits fixed-2025 debt, fixed \$37T real debt, and the average-adult wage share in [results.md](https://github.com/wassname/instability-2040/blob/main/results.md). Cross-country historical benchmark audit is in [RESEARCH_JOURNAL.md](https://github.com/wassname/instability-2040/blob/main/RESEARCH_JOURNAL.md).

</details>

## 2. Lost human economic power (Non-labor GDP, Ross 2001)

Every fast-AI path pushes human labor's share of the economy below modern petrostates, even when dividends keep streets quiet.

> "...a **'rentier effect,'** which suggests that resource-rich governments use **low tax rates and patronage to dampen democratic pressures**..." (Ross ([2001](<https://doi.org/10.1353/wp.2001.0011>)); Morrison ([2009](<https://doi.org/10.1017/S0020818309090043>)); Bueno de Mesquita and Smith ([2010](<https://doi.org/10.1111/j.1540-5907.2010.00463.x>)))

When states fund themselves from concentrated AI or resource rents instead of worker taxes, citizens lose taxpayer and strike leverage while security agencies grow stronger ([Ross, 2001](<https://doi.org/10.1353/wp.2001.0011>)); ([Morrison, 2009](<https://doi.org/10.1017/S0020818309090043>)); ([Bueno de Mesquita and Smith, 2010](<https://doi.org/10.1111/j.1540-5907.2010.00463.x>)). Anchoring *AI 2040* against official ILO labor-share data ([International Labour Organization, 2026](<https://ilostat.ilo.org/topics/labour-income/>)) shows **Plan S (Pause): US** staying near **Norway**, while both **Plan A: US** and **Plan A: Non-US** cross **Venezuela** by 2040.

<img src="docs/figures/citizen_leverage.png" data-fig-alt="Line chart of non-human share of GDP from 2025 to 2040 (up = worse). Plan S pause stays near Norway at 57%, US Plan A reaches 95% past Venezuela, Non-US overtakes the US in 2037 to reach 97%, and US Race hits 100% in 2032." alt="Non-human GDP share passes Qatar and Venezuela across all fast-AI paths, while Plan S pause stays near Norway." />

<details class="tech-note">

<summary>

Technical details and code (Model 2)

</summary>

Plots `100% - (human_cog_share + human_phys_share)` directly from [econ_explorer_outputs.json](https://github.com/wassname/instability-2040/blob/main/data/interim/econ_explorer_outputs.json) via [03_build_processed.py](https://github.com/wassname/instability-2040/blob/main/scripts/data/03_build_processed.py) and [plot_psi.py](https://github.com/wassname/instability-2040/blob/main/scripts/plot_psi.py), with verified ILOSTAT SDG 10.4.1 country anchors stored in [scenarios.py](https://github.com/wassname/instability-2040/blob/main/src/ai_2040_turchin/scenarios.py).

</details>

## 3. Who controls the pie (Selectorate theory, Bueno de Mesquita 2010)

Earned human wages shrink to a sliver everywhere, leaving either state handouts or private AI owners in control of almost all output.

Selectorate theory ([Morrison, 2009](<https://doi.org/10.1017/S0020818309090043>)); ([Bueno de Mesquita and Smith, 2010](<https://doi.org/10.1111/j.1540-5907.2010.00463.x>)) asks whether rulers still need working taxpayers for revenue. Under **Plan A: US**, state handouts peak in 2035 and then fall in half by 2040 as permit caps loosen and private AI owners rebound above half of GDP. Household wealth Gini still drops under Plan A because the Explorer assumes households save dividends, yet control over the underlying AI-producing economy remains concentrated.

<img src="docs/figures/state_dependence.png" data-fig-alt="Horizontal stacked bar chart splitting 100% of GDP into Earned human wages, State/aid handouts, and Private AI &amp; capital rents across US today, Plan S pause (2040), US Plan A (2035 peak), US Plan A (2040), Non-US services (2040), Non-US resources (2040), US no dividend (2040), and US Race (2032)." alt="Earned wages (dark ink) shrink below 9% across every fast-AI path, shifting control to state checks (terracotta) or private AI owners (slate)." />

*AI 2040* notes this exact leverage trap on page 28 (citing *The Intelligence Curse* ([Drago and Laine, 2025](<https://intelligence-curse.ai/>))):

> "Normal people **no longer have significant economic leverage** over the future; human labor is largely obsolete. This **puts their political leverage in jeopardy**... things will trend towards **techno-oligarchy**..." (*AI 2040: Plan A*, Larsen *et al.* ([2026](<https://ai-2040.com/AI-2040.pdf>)), p. 28 & fn. 70)

We should aim for AI governance that reduces both AI takeover risk (P(doom)) and unrest or authoritarianism (P(Orwell)).

## 4. The AI 2040 authors' own trade-off between P(doom) and P(Orwell)

In the *AI 2040* authors' own plan comparison, centralising AI into one US national project cuts AI takeover risk while doubling extreme power concentration.

The *AI 2040* supplement "Comparing possible plans" ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)) scores each plan for the race to superintelligence (without economic series for our unrest models). Column four multiplies the *AI 2040* authors' chance of aligned AI by their chance of "extreme concentration of power" given alignment (stated only for Plans B, C, and D).

| Plan | Who would control the strongest AI | Misaligned AI takes over | Aligned AI, extreme power concentration | Power spread (1-5) |
|:---|:---|---:|---:|---:|
| Plan A: deal | Many companies in many countries | 28% | not stated | 5 |
| Plan B: sabotage | One US project, nationalised or picked by the government | 50% | 17.5% | 1 |
| Plan C+: regulation | A few US companies under domestic regulation | 55% | not stated | 2 |
| Plan C: slowdown | A few companies; the leader pauses briefly | 60% | 10% | 2 |
| Plan D: race | One company far ahead | 75% | 8.8% | 1 |

Sabotaging China and nationalising one US project (**Plan B**) cuts AI takeover risk from 75% to 50%, while doubling extreme power concentration from 8.8% to 17.5%. For readers outside the United States, like me in Australia, the table still understates the problem: Plans B, C, and D leave the strongest AI inside a single US government or company that non-US citizens cannot vote for. Only **Plan A** spreads control across many countries.

## Model assumptions and limits

Extrapolating historical models onto an AI boom rests on three explicit leaps:

- Model 1 tracks typical adult pay rather than average pay. Turchin and Korotayev ([2020](<https://doi.org/10.1371/journal.pone.0237458>)) fitted their index on 1945–2020 US production and unskilled wages to exclude top earners; because AI leaves a small group of highly paid AI-oversight workers skewing average pay ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)), we use the share of adults in work times the Explorer's physical-worker wage, plus transfers, relative to GDP per adult. Because Turchin never observed mass job loss or AI hypergrowth, outputs are conditional stress tests rather than revolution probabilities (debt and wage-share checks are in [results.md](https://github.com/wassname/instability-2040/blob/main/results.md)).
- Models 2 and 3 extend oil-rent theory to AI rents. Rentier-state studies ([Ross, 2001](<https://doi.org/10.1353/wp.2001.0011>)); ([Morrison, 2009](<https://doi.org/10.1017/S0020818309090043>)); ([Bueno de Mesquita and Smith, 2010](<https://doi.org/10.1111/j.1540-5907.2010.00463.x>)) show non-tax rents reliably entrench existing regimes and block democratization, while wealthy democracies show weaker historical evidence of reversing from oil alone. *The Intelligence Curse* ([Drago and Laine, 2025](<https://intelligence-curse.ai/>)) mapped this argument onto AI before *AI 2040* existed; here we attach *AI 2040*'s numbers and ILO benchmarks, assuming rising non-human GDP drifts toward narrow rent capture without explicit citizen-equity safeguards.
- Resource exporters are an illustrative split of the Rest of World aggregate. Our teal **Non-US (resources)** path (Australia, Canada, Chile) assumes 15% of GDP in domestic royalty transfers and lower debt in Model 1, while sharing the non-US labor curve in Model 2 because national export wealth still leaves citizens without wage-based leverage.

## Appendix: Turchin with wages and handouts separated

What changes here is one rule: handouts still feed ordinary households, but they no longer stop displaced professionals from crowding into elite competition.

In Turchin and Korotayev's original `PSI2020.R`, one wage series drives both mass living standards and elite crowding. Under *AI 2040*, dividends pay for food and rent, yet they do not restore earned careers or status. We keep this variant in the appendix because no past United States period had mass dividends to calibrate a separate elite-growth parameter.

<details class="tech-note">

<summary>

Show the exact one-line code change in turchin.py

</summary>

[turchin.py](https://github.com/wassname/instability-2040/blob/main/src/ai_2040_turchin/turchin.py) adds an optional `elite_rel_wage` argument to `simulate_psi` (all inputs stay above the `w = 0.05` domain floor through 2040):

``` python
# Mass living standards (MMP) and post-transfer elite surplus still include handouts:
mmp = (1.0 / w_total) * urb * a20
surplus_share = np.maximum(0.05, 1.0 - 0.5 * w_total)

# Elite aspirant crowding (de/dt) is driven by earned wages alone (no handouts):
de = 0.1 * (1.0 - w_earned[t - 1]) / w_earned[t - 1]
```

</details>

<img src="docs/figures/turchin_separated.png" data-fig-alt="Linear-scale 1-to-1 twin of Figure 1 with the exact same six scenarios, colors, and axes. No-handout paths (US Race, US no dividend at 147x, Plan S pause at 3.8x) stay unchanged; Non-US services climbs from 12x to 83x, Non-US resources climbs from 7.4x to 37x (leaving 6x two years earlier in 2037), and Plan A US rises eightfold from 0.08x to 0.64x." alt="Same six scenarios and colors as Figure 1: no-handout curves stay fixed, while all three handout paths rise sharply above their faint dotted Figure 1 baselines." />

| Transfer path (2040 vs. own 2025) | Exact (`orig → sep`) | Damped elite (`orig → sep`) | Fixed 2025 debt (`orig → sep`) |
|:---|:---|:---|:---|
| Plan A: US (debt falls with permits) | 0.08x → 0.64x | 0.08x → 0.18x | 1.0x → 7.8x |
| Plan A: Non-US (full domestic UBI) | 0.44x → 6.1x | 0.44x → 0.93x | — |
| Plan A: Non-US (resources, e.g. Australia) | 7.4x → 37x | 5.0x → 5.6x | — |
| Plan A: Non-US (services, aid-only) | 12x → 83x | 12x → 13x | — |

Every transfer path rises under both exact and damped elite growth. Full domestic overseas dividends flip from calm past the Civil War band, and United States Plan A stays below 1x only because permit revenue cuts federal debt twelvefold (holding 2025 debt fixed flips it past the Civil War band too).

## See related work

- [*The Intelligence Curse*](https://intelligence-curse.ai/) ([Drago and Laine, 2025](<https://intelligence-curse.ai/>)) develops the AI rentier-state argument quoted above.
- Forethought's [*AI-Enabled Coups*](https://www.forethought.org/research/ai-enabled-coups-how-a-small-group-could-use-ai-to-seize-power#42-conventional-coups-and-backsliding) ([Davidson, Finnveden and Hadshar, 2025](<https://www.forethought.org/research/ai-enabled-coups-how-a-small-group-could-use-ai-to-seize-power#42-conventional-coups-and-backsliding>)) warns that taxing AI instead of citizens weakens rulers' incentive to serve the public, and [*Is labor a luxury in the long run?*](https://www.forethought.org/research/is-labor-a-luxury-in-the-long-run#typical-wage-share-low-vs-labor-share-zero) ([Trammell, 2026](<https://www.forethought.org/research/is-labor-a-luxury-in-the-long-run#typical-wage-share-low-vs-labor-share-zero>)) models why typical wage shares fall.
- Forethought's [*Should There Be Just One Western AGI Project?*](https://www.forethought.org/research/should-there-be-just-one-western-agi-project) critiques Plan B centralization, [*Preparing for the Intelligence Explosion*](https://www.forethought.org/research/preparing-for-the-intelligence-explosion) flags capital-rent concentration, and [*Paths to extreme power concentration*](https://newsletter.forethought.org/p/paths-extreme-power-concentration) puts a ~23% chance on fewer than 25 people controlling the future.
- 80,000 Hours' [*Extreme power concentration*](https://80000hours.org/problem-profiles/extreme-power-concentration/#this-could-lead-to-unprecedented-concentration-of-political-power) ([Hadshar, 2025](<https://80000hours.org/problem-profiles/extreme-power-concentration/#this-could-lead-to-unprecedented-concentration-of-political-power>)) and interviews with [Daniel Kokotajlo](https://80000hours.org/podcast/episodes/daniel-kokotajlo-ai-2040-plan-a/#how-plan-a-addresses-concentration-of-power-011218) ([Kokotajlo, 2026](<https://80000hours.org/podcast/episodes/daniel-kokotajlo-ai-2040-plan-a/#how-plan-a-addresses-concentration-of-power-011218>)), [Rose Hadshar](https://80000hours.org/podcast/episodes/rose-hadshar-ai-extreme-power-concentration/#dynamic-2-when-ai-labour-means-governments-no-longer-need-their-citizens-003206) ([Hadshar, 2026](<https://80000hours.org/podcast/episodes/rose-hadshar-ai-extreme-power-concentration/#dynamic-2-when-ai-labour-means-governments-no-longer-need-their-citizens-003206>)), and [Anton Leicht](https://80000hours.org/podcast/episodes/anton-leicht-middle-powers-agi-left-behind/#policies-to-avoid-mass-ai-layoffs-004747) ([Leicht, 2026](<https://80000hours.org/podcast/episodes/anton-leicht-middle-powers-agi-left-behind/#policies-to-avoid-mass-ai-layoffs-004747>)) debate redistribution and middle-power tax bases.
- Kulveit et al.'s [*Gradual Disempowerment*](https://arxiv.org/abs/2501.16946) extends the same loss-of-citizen-leverage dynamic across states, markets, and culture.
- Roko's [*Plan R: AI Safety by ASICs*](https://www.lesswrong.com/posts/n8u3BfqFoGh4jnzpo/plan-r-ai-safety-by-asics) proposes capping lab equity and shipping fixed-function chips to prevent unbounded ownership claims (no economic model to score here).
- [*AI 2040*](https://ai-2040.com/) and [*AI 2027*](https://ai-2027.com/) ([Kokotajlo *et al.*, 2025](<https://ai-2027.com/>)); ([Larsen *et al.*, 2026](<https://ai-2040.com/AI-2040.pdf>)) publish the forecasts evaluated here; underlying unrest and rentier literature is cited in ([Katz and Murphy, 1992](<https://doi.org/10.2307/2118323>)); ([Ross, 2001](<https://doi.org/10.1353/wp.2001.0011>)); ([Morrison, 2009](<https://doi.org/10.1017/S0020818309090043>)); ([Bueno de Mesquita and Smith, 2010](<https://doi.org/10.1111/j.1540-5907.2010.00463.x>)); ([Campante and Chor, 2012](<https://doi.org/10.1257/jep.26.2.167>)), ([2014](<https://doi.org/10.1016/j.jce.2014.04.010>)); ([Turchin and Korotayev, 2020](<https://doi.org/10.1371/journal.pone.0237458>)).

## Details, code, and reproduction

- Full scenario tables and sensitivity runs: [results.md](https://github.com/wassname/instability-2040/blob/main/results.md)
- Model code and scenario priors: [src/ai_2040_turchin/](https://github.com/wassname/instability-2040/tree/main/src/ai_2040_turchin) and [scripts/](https://github.com/wassname/instability-2040/tree/main/scripts)
- Research notes, oracle reviews, and data provenance: [RESEARCH_JOURNAL.md](https://github.com/wassname/instability-2040/blob/main/RESEARCH_JOURNAL.md), [data/README.md](https://github.com/wassname/instability-2040/blob/main/data/README.md), [LICENSE](https://github.com/wassname/instability-2040/blob/main/LICENSE), and [CITATION.cff](https://github.com/wassname/instability-2040/blob/main/CITATION.cff)

``` bash
uv sync && just all
```

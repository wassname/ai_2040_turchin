# Political Instability and Citizen Power in AI 2040

Michael J. Clark 2026-12-20

<!-- Generated from docs/index.qmd by `just docs`; edit docs/index.qmd, not this file. -->

*Interactive HTML site with scenario filters, hoverable charts, sortable table, and BibTeX citation: [wassname.github.io/instability-2040](https://wassname.github.io/instability-2040/) · Animated dashboard: [wassname.github.io/instability-2040/dashboard](https://wassname.github.io/instability-2040/dashboard/)*

How do the plans in [*AI 2040*](https://ai-2040.com/) affect political instability and [P(Orwell)](https://wassname.com/agenda-character.html) when plugged straight into historical models of unrest? In these historical models we treat AI as a new class of workers replacing humans and concentrating power into a small slice of elites (or replacing the elites too, if misaligned). The results show challenges ahead, especially outside the USA.

<img src="docs/figures/model_agreement.png" data-fig-alt="Two side-by-side linear charts from 2025 to 2040 (up = worse). Left (Turchin PSI vs 2025, US 1860 Civil War 2.9x-4.3x): Plan D Race breaks 2032, US no dividend 147x, Non-US services 12x, Non-US resources 7.4x, Plan S pause 3.8x, Plan A US with dividends 0.08x. Right (non-human GDP share vs Norway 54%, Qatar 73%, Venezuela 90%): Plan S 57%, Plan A US 95%, Plan A Non-US 97%, Race 100% in 2032." alt="Left: US Plan A dividends (blue) calm unrest. Right: worker bargaining power still collapses past petrostates." />

## Key findings

- Compared to a Race, *AI 2040*'s Plan A delays modeled street unrest everywhere, yet only keeps it low through 2040 inside the United States (via massive domestic dividends) while leaving the rest of the world increasingly unstable and power concentration unresolved.
- Even inside the United States, dividends calm streets while earned worker share collapses below Venezuela, leaving citizens dependent on state checks or private AI owners.
- Resource exporters like Australia can fund larger domestic transfers than foreign aid, softening budget stress while still losing worker leverage.
- Only a pause (Plan S) preserves worker leverage, while nationalising one US project (Plan B) doubles extreme power concentration.
- AI plans should be explicit about how they affect power concentration, unrest, and authoritarianism in both the United States and the rest of the world, so we can search for policy solutions that address both P(doom) and P(Orwell).

## Framing

The forecasts in [*AI 2027*](https://ai-2027.com/) tracked reality closely, and the authors' follow-up [*AI 2040*](https://ai-2040.com/) is strong, yet it leaves a big gap: we want actions that cut P(doom) without raising [P(Orwell)](https://wassname.com/agenda-character.html). Standard models of political stability generalize reasonably well to these scenarios, assuming that AI is a new class of workers / elite. So I plugged the published *AI 2040* numbers into three of them.

The core mechanism is simple: handouts can keep streets quiet, yet once wages are replaced by state checks, citizens cannot strike and rulers no longer depend on taxpayers. In *AI 2040*, foreign aid pays non-US adults **"\$1,200 per person per year... reaching \$10k by 2035"** against **\$1M** in the United States, setting up the rentier trap from *The Intelligence Curse*:

> "The states and companies that earn rents mostly or entirely from AI won't need to rely on people for revenue... like the plague that affects rentier states." (*The Intelligence Curse* [1])

Because resource and energy exporters will diverge sharply from service economies during an AI buildout, I split non-US countries into **Non-US (resources)** (such as Australia, Canada, and Chile) and **Non-US (services)** (such as New Zealand). With *AI 2040* projecting global primary energy climbing more than eightfold by 2040, resource exporters can fund far larger, steadier domestic transfers than service economies (a 4x boom could scale Australia's ~\$27k welfare baseline toward ~\$109k), though workers still lose wage-based leverage.

These models also leave out character. Human workers can refuse an immoral order, as some officials and soldiers did in [South Korea's 2024 martial law crisis](https://en.wikipedia.org/wiki/2024_South_Korean_martial_law_crisis). AI replacements trained to obey might not. I see two solutions: make sure humans keep real leverage, and make sure the new AI workers have at least as good [moral character](https://wassname.com/agenda-character.html).

["All models are wrong, but some are useful"](https://en.wikipedia.org/wiki/All_models_are_wrong) (George Box). Plugging AI forecasts into historical models takes real leaps (see [Model assumptions and limits](#model-assumptions-and-limits)), yet an explicit model still beats guessing with hidden assumptions.

## 1. Street unrest (PSI, Turchin 2020)

Large dividends calm modeled street unrest in the United States, while missing dividends or small foreign aid drive severe pressure.

> "The Political Stress Indicator (PSI or $`\Psi`$)... summarizes the structural-demographic pressures for instability (or, equivalently, the loss of social resilience of the modeled state)." (Turchin & Korotayev [2])

Turchin and Korotayev's score rises when typical adult income falls behind the economy, elites crowd over top roles, and debt and distrust climb [2]. Historical lines are rescaled structural analogies rather than fixed revolution cutoffs: **US 1860 Civil War** sits at 2.9x to 4.3x [3], and **England 1640 / France 1789** sits underneath at ~2.7x. **Plan S (Pause): US** still climbs to 3.8x because pre-AI wage erosion and rising debt continue without dividends, tracking Turchin's no-AI US trend (4.0x).

<img src="docs/figures/psi_instability.png" data-fig-alt="Linear-scale line chart of Turchin PSI from 2025 to 2040 (up = worse, capped at 6x). US Race breaks in 2032, US no dividend climbs off scale to 147x, Non-US (services) to 12x, Non-US (resources) to 7x by 2040, Plan S pause reaches 3.8x, and US Plan A stays at 0.08x if debt drops." alt="US Plan A with dividends (blue) stays calm, while every other fast-AI path reaches Civil War-level unrest." />

<details class="tech-note">

<summary>

Technical details and code (Model 1)

</summary>

Reproduces upstream `PSI2020.R` verbatim in [turchin.py](https://github.com/wassname/instability-2040/blob/main/src/ai_2040_turchin/turchin.py), maps *AI 2040* Economic Growth Explorer series and Low/Central/High debt priors in [scenarios.py](https://github.com/wassname/instability-2040/blob/main/src/ai_2040_turchin/scenarios.py), tests separating handouts out of elite crowding in the [Appendix](#appendix-turchin-with-wages-and-handouts-separated), and audits fixed-2025 debt, fixed \$37T real debt, and the average-adult wage share in [results.md](https://github.com/wassname/instability-2040/blob/main/results.md).

</details>

## 2. Lost human economic power (Non-labor GDP, Ross 2001)

Every fast-AI path pushes human labor's share of the economy below modern petrostates, even when dividends keep streets quiet.

> "...a 'rentier effect,' which suggests that resource-rich governments use low tax rates and patronage to dampen democratic pressures..." (Ross [4])

When states fund themselves from concentrated AI or resource rents instead of worker taxes, citizens lose taxpayer and strike leverage while security agencies grow stronger [4–6]. Anchoring *AI 2040* against official ILO labor-share data [7] shows **Plan S (Pause): US** staying near **Norway**, while both **Plan A: US** and **Plan A: Non-US** cross **Venezuela** by 2040.

<img src="docs/figures/citizen_leverage.png" data-fig-alt="Line chart of non-human share of GDP from 2025 to 2040 (up = worse). Plan S pause stays near Norway at 57%, US Plan A reaches 95% past Venezuela, Non-US overtakes the US in 2037 to reach 97%, and US Race hits 100% in 2032." alt="Every fast-AI path drops worker leverage past oil petrostates (Qatar, Venezuela); only Pause keeps Norway-style taxpayer democracy." />

<details class="tech-note">

<summary>

Technical details and code (Model 2)

</summary>

Plots `100% - (human_cog_share + human_phys_share)` directly from [econ_explorer_outputs.json](https://github.com/wassname/instability-2040/blob/main/data/interim/econ_explorer_outputs.json) via [03_build_processed.py](https://github.com/wassname/instability-2040/blob/main/scripts/data/03_build_processed.py) and [plot_psi.py](https://github.com/wassname/instability-2040/blob/main/scripts/plot_psi.py), with verified ILOSTAT SDG 10.4.1 country anchors stored in [scenarios.py](https://github.com/wassname/instability-2040/blob/main/src/ai_2040_turchin/scenarios.py).

</details>

## 3. Who controls the pie (Selectorate theory, Bueno de Mesquita 2010)

Earned human wages shrink to a sliver everywhere, leaving either state handouts or private AI owners in control of almost all output.

Selectorate theory [5, 6] asks whether rulers still need working taxpayers for revenue. Under **Plan A: US**, state handouts peak in 2035 and then fall in half by 2040 as permit caps loosen and private AI owners rebound above half of GDP. Household wealth Gini still drops under Plan A because the Explorer assumes households save dividends, yet control over the underlying AI-producing economy remains concentrated.

<img src="docs/figures/state_dependence.png" data-fig-alt="Three-panel 2025 to 2040 stacked-area timeline splitting output into earned human wages, state/aid handouts, and private AI rents. Plan A US: wages fall 54% to 5.4%, state checks peak at 85% in 2035 then fall to 42% as private AI rebounds to 53% in 2040. Plan A Non-US services: wages fall 60% to 2.6%, aid 18%, private AI 79%. Plan D Race: 100% private AI and 0% wages by 2032." alt="As earned wages (dark) vanish, citizens depend on state checks or private AI owners instead of their own work." />

*AI 2040* notes this exact leverage trap on page 28 (citing *The Intelligence Curse* [1]):

> "Normal people no longer have significant economic leverage over the future; human labor is largely obsolete. This puts their political leverage in jeopardy... things will trend towards techno-oligarchy..." (*AI 2040: Plan A*, p. 28 [8])

We should aim for AI governance that reduces both P(doom) and P(Orwell).

## 4. The AI 2040 authors' own trade-off between P(doom) and P(Orwell)

What the *AI 2040* authors forecasted for P(doom) and P(Orwell) (see below for calculation):

| Plan | Who controls the strongest AI | P(doom): AI takeover | P(Orwell, US): extreme power concentration | Power spread (1-5, US) |
|:---|:---|---:|---:|---:|
| Plan A: deal | Many companies in many countries | 28% | not stated | 5 |
| **Plan B: sabotage** | One US project, nationalised or picked by the government | **50%** | **17.5%** | 1 |
| Plan C+: regulation | A few US companies under domestic regulation | 55% | not stated | 2 |
| Plan C: slowdown | A few companies; the leader pauses briefly | 60% | 10% | 2 |
| Plan D: race | One company far ahead | 75% | 8.8% | 1 |

Sabotaging China and nationalising one US project (**Plan B**) cuts P(doom) from 75% to 50%, while doubling the authors' US P(Orwell) estimate from 8.8% to 17.5%. For readers outside the United States, such as in Australia, these US-only power numbers still understate the problem: Plans B, C, and D leave the strongest AI inside a single US government or company that non-US citizens cannot vote for. Only **Plan A** spreads control across many countries.

<details class="tech-note">

<summary>

Calculation and source

</summary>

From the *AI 2040* supplement "Comparing possible plans" [8] (median-implementation column), which covers the race to superintelligence without economic series for our unrest models. Column four multiplies the *AI 2040* authors' chance of aligned AI by their chance of "extreme concentration of power" given alignment (stated only for Plans B, C, and D).

</details>

## Model assumptions and limits

Applying historical models to an AI boom rests on four conceptual leaps:

- Every model treats AI either as a new worker class that replaces humans and concentrates power inside a small slice of elites, or as replacing the elites too if misaligned.
- Model 1 assumes historical stress from falling typical pay and rising debt still signals unrest during an AI boom, even though Turchin never observed mass job loss or AI-scale growth [2].
- Models 2 and 3 assume rising non-human output drifts toward narrow rent capture without explicit citizen-equity safeguards, even though wealthy democracies historically resisted the oil curse better than autocracies [1, 4–6].
- Splitting out resource exporters illustrates how energy and mineral royalties can fund domestic handouts without restoring wage-based citizen leverage.

<details class="tech-note">

<summary>

Exact modeling definitions and sensitivity checks

</summary>

Model 1 feeds Turchin's equations typical adult income (employment share times physical-worker wage, plus transfers, over GDP per adult) so highly paid AI-oversight jobs do not skew the average [8]. The illustrative resource-exporter path assumes 15% of GDP in domestic royalty transfers and lower debt in Model 1 while sharing the non-US labor curve in Model 2. Full debt and wage-share sensitivity checks are in [results.md](https://github.com/wassname/instability-2040/blob/main/results.md).

</details>

## Appendix: Turchin with wages and handouts separated

Turchin's original model does not separate earned wages from state handouts: both enter through one wage term. Yet wages give workers both income and economic power, whereas handouts give income without economic power or career mobility.

Here we test separating them so handouts still relieve mass deprivation, while earned wages alone drive elite crowding. We keep this in the appendix because no past United States period had mass dividends to calibrate a separate elite-crowding parameter.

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

<img src="docs/figures/turchin_separated.png" data-fig-alt="Linear-scale 1-to-1 twin of Figure 1 with the exact same six scenarios, colors, and axes. No-handout paths (US Race, US no dividend at 147x, Plan S pause at 3.8x) stay unchanged; Non-US services climbs from 12x to 83x, Non-US resources climbs from 7.4x to 37x (leaving 6x two years earlier in 2037), and Plan A US rises eightfold from 0.08x to 0.64x." alt="Compare solid lines to dotted baselines: separating handouts from elite crowding pushes every transfer path sharply higher." />

| Transfer path (2040 vs. own 2025) | Exact (`orig → sep`) | Damped elite (`orig → sep`) | Fixed 2025 debt (`orig → sep`) |
|:---|:---|:---|:---|
| Plan A: US (debt falls with permits) | 0.08x → 0.64x | 0.08x → 0.18x | 1.0x → 7.8x |
| Plan A: Non-US (full domestic UBI) | 0.44x → 6.1x | 0.44x → 0.93x | — |
| Plan A: Non-US (resources, e.g. Australia) | 7.4x → 37x | 5.0x → 5.6x | — |
| Plan A: Non-US (services, aid-only) | 12x → 83x | 12x → 13x | — |

Every transfer path rises under both exact and damped elite growth. Full domestic overseas dividends flip from calm past the Civil War band, and United States Plan A stays below 1x only because permit revenue cuts federal debt twelvefold (holding 2025 debt fixed flips it past the Civil War band too).

## See related work

- [*The Intelligence Curse*](https://intelligence-curse.ai/) [1]: AI rentier-state trap.
- Forethought, [*AI-Enabled Coups*](https://www.forethought.org/research/ai-enabled-coups-how-a-small-group-could-use-ai-to-seize-power#42-conventional-coups-and-backsliding) [9]: AI taxes and ruler incentives.
- Philip Trammell, [*Is labor a luxury in the long run?*](https://www.forethought.org/research/is-labor-a-luxury-in-the-long-run#typical-wage-share-low-vs-labor-share-zero) [10]: falling typical wage share.
- Forethought, [*One Western AGI Project?*](https://www.forethought.org/research/should-there-be-just-one-western-agi-project): Plan B centralization risks.
- Forethought, [*Preparing for the Intelligence Explosion*](https://www.forethought.org/research/preparing-for-the-intelligence-explosion): capital-rent concentration.
- Stefan Torges, [*Paths to extreme power concentration*](https://newsletter.forethought.org/p/paths-extreme-power-concentration): ~23% chance of \<25 controllers.
- 80,000 Hours, [*Extreme power concentration*](https://80000hours.org/problem-profiles/extreme-power-concentration/#this-could-lead-to-unprecedented-concentration-of-political-power) [11] ([Kokotajlo](https://80000hours.org/podcast/episodes/daniel-kokotajlo-ai-2040-plan-a/#how-plan-a-addresses-concentration-of-power-011218) [12], [Hadshar](https://80000hours.org/podcast/episodes/rose-hadshar-ai-extreme-power-concentration/#dynamic-2-when-ai-labour-means-governments-no-longer-need-their-citizens-003206) [13], [Leicht](https://80000hours.org/podcast/episodes/anton-leicht-middle-powers-agi-left-behind/#policies-to-avoid-mass-ai-layoffs-004747) [14]).
- Kulveit et al., [*Gradual Disempowerment*](https://arxiv.org/abs/2501.16946): citizen leverage loss across institutions.
- Roko, [*Plan R: AI Safety by ASICs*](https://www.lesswrong.com/posts/n8u3BfqFoGh4jnzpo/plan-r-ai-safety-by-asics): capping lab equity via fixed chips.
- Forecasts & models: [*AI 2040*](https://ai-2040.com/) [8], [*AI 2027*](https://ai-2027.com/) [15], and unrest/rentier studies [2, 4–6, 16–18].

## Code and reproduction

Code and data (MIT licensed): [github.com/wassname/instability-2040](https://github.com/wassname/instability-2040).

``` bash
uv sync && just all
```

<span class="csl-left-margin">[1] <span class="csl-right-inline">L. Drago and R. Laine (2025). The intelligence curse. <https://intelligence-curse.ai/>.

<span class="csl-left-margin">[2] <span class="csl-right-inline">P. Turchin and A. Korotayev (2020). The 2010 structural-demographic forecast for the 2010–2020 decade: A retrospective assessment. *PLoS ONE*. <https://doi.org/10.1371/journal.pone.0237458>.

<span class="csl-left-margin">[3] <span class="csl-right-inline">P. Turchin (2013). Modeling social pressures toward political instability. *Cliodynamics*. <https://escholarship.org/uc/item/6qp8x28p>.

<span class="csl-left-margin">[4] <span class="csl-right-inline">M.L. Ross (2001). Does oil hinder democracy? *World Politics*. <https://doi.org/10.1353/wp.2001.0011>.

<span class="csl-left-margin">[5] <span class="csl-right-inline">K.M. Morrison (2009). Oil, nontax revenue, and the redistributional foundations of regime stability. *International Organization*. <https://doi.org/10.1017/S0020818309090043>.

<span class="csl-left-margin">[6] <span class="csl-right-inline">B. Bueno de Mesquita and A. Smith (2010). Leader survival, revolutions, and the nature of government finance. *American Journal of Political Science*. <https://doi.org/10.1111/j.1540-5907.2010.00463.x>.

<span class="csl-left-margin">[7] <span class="csl-right-inline">International Labour Organization (2026). ILOSTAT SDG Indicator 10.4.1: Labour income share as a percent of GDP. <https://ilostat.ilo.org/topics/labour-income/>.

<span class="csl-left-margin">[8] <span class="csl-right-inline">T. Larsen et al. (2026). AI 2040: Plan A. AI Futures Project. <https://ai-2040.com/AI-2040.pdf>.

<span class="csl-left-margin">[9] <span class="csl-right-inline">T. Davidson, L. Finnveden, and R. Hadshar (2025). AI-enabled coups: How a small group could use AI to seize power. Forethought. <https://www.forethought.org/research/ai-enabled-coups-how-a-small-group-could-use-ai-to-seize-power#42-conventional-coups-and-backsliding>.

<span class="csl-left-margin">[10] <span class="csl-right-inline">P. Trammell (2026). Is labor a luxury in the long run? Forethought. <https://www.forethought.org/research/is-labor-a-luxury-in-the-long-run#typical-wage-share-low-vs-labor-share-zero>.

<span class="csl-left-margin">[11] <span class="csl-right-inline">R. Hadshar (2025). Extreme power concentration. 80,000 Hours. <https://80000hours.org/problem-profiles/extreme-power-concentration/#this-could-lead-to-unprecedented-concentration-of-political-power>.

<span class="csl-left-margin">[12] <span class="csl-right-inline">D. Kokotajlo (2026). Daniel kokotajlo on AI 2040 and plan a. 80,000 Hours Podcast, Episode 253. <https://80000hours.org/podcast/episodes/daniel-kokotajlo-ai-2040-plan-a/#how-plan-a-addresses-concentration-of-power-011218>.

<span class="csl-left-margin">[13] <span class="csl-right-inline">R. Hadshar (2026). Rose hadshar on why automating human labour will break our political system. 80,000 Hours Podcast, Episode 239. <https://80000hours.org/podcast/episodes/rose-hadshar-ai-extreme-power-concentration/#dynamic-2-when-ai-labour-means-governments-no-longer-need-their-citizens-003206>.

<span class="csl-left-margin">[14] <span class="csl-right-inline">A. Leicht (2026). Anton leicht on how middle powers avoid losing everything in a post-AI world. 80,000 Hours Podcast, Episode 247. <https://80000hours.org/podcast/episodes/anton-leicht-middle-powers-agi-left-behind/#policies-to-avoid-mass-ai-layoffs-004747>.

<span class="csl-left-margin">[15] <span class="csl-right-inline">D. Kokotajlo et al. (2025). AI 2027. AI Futures Project. <https://ai-2027.com/>.

<span class="csl-left-margin">[16] <span class="csl-right-inline">F.R. Campante and D. Chor (2012). Why was the arab world poised for revolution? Schooling, economic opportunities, and the arab spring. *Journal of Economic Perspectives*. <https://doi.org/10.1257/jep.26.2.167>.

<span class="csl-left-margin">[17] <span class="csl-right-inline">F.R. Campante and D. Chor (2014). “The people want the fall of the regime”: Schooling, political protest, and the economy. *Journal of Comparative Economics*. <https://doi.org/10.1016/j.jce.2014.04.010>.

<span class="csl-left-margin">[18] <span class="csl-right-inline">L.F. Katz and K.M. Murphy (1992). Changes in relative wages, 1963–1987: Supply and demand factors. *Quarterly Journal of Economics*. <https://doi.org/10.2307/2118323>.

# Research Journal

<!-- Oldest entry first. -->

## 2026-12-19 — Exact AI 2040 Economic Growth Explorer export + Turchin PSI evaluation

**Question:** What does Peter Turchin and Andrey Korotayev's (2020, *PLoS ONE*) exact Political Stress Indicator (`PSI2020.R`) output when evaluated directly on published *AI 2040* (`ai-2040.com/econ-explorer`) and *AI 2027* trajectories, with explicit priors for unpublished `Debt/GDP` and `Distrust`?

**Data source:** Exported all 8 published trajectories (`plan_a` and `default_world` across US, China, RoW, World) directly from `https://ai-2040.com/econ-explorer/index.html` via `scripts/data/02_export_econ_explorer.mjs` -> `data/interim/econ_explorer_outputs.json` (verified exact match to *AI 2040: Plan A* PDF dashboard: 2032 US UBI `$44.6K`, 2035 US UBI `$978K`, 2035 employment `31.9%`, 2035 human labor share `8.48%`).

**Evidence (`results.md`, `outputs/psi_trajectories.csv`):**
- Historical US PSI reproduction matches Fig. 2 of Turchin & Korotayev (2020) within `< 0.1` (`1960=2.0`, `1980=2.6`, `2000=9.6`, `2010=33.4`, `2020=80.6`).
- **Control (`baseline_no_ai`, 2035):** PSI = `299` (`236–370`, `3.71×` US 2020) under continued pre-AI trends because US `RelWage` is already below `w_0 = 1.0`.
- **Plan D Race / *AI 2027* (`default_world_us`):** PSI reaches `453` (`373–558`, `5.63×` US 2020) in **2031** (`314` even with frozen `e`); in **2032**, published human wage share drops from `21.2%` to `0.01%`, exiting Turchin's mathematical domain (`1/w` singularity).
- **Plan A without permit tax reform / dividend (*AI 2040* p. 17 warning):** PSI reaches `2,569` (`1,920–3,372`, `31.9×` US 2020) in 2035 (`2,056` under damped ODE `|de/dt| <= 0.15/yr`, `1,029` even with frozen `e`).
- **Plan A with Citizen's Dividend (`plan_a_us_total`):** PSI peaks at `199` in 2031 before permits launch, then drops to **`16`** (`7–47`, `0.20×` US 2020) in 2035 — **because 91% of average adult income (`$978K / $1,075K`) is a state-administered permit transfer** while earned human wage share falls from `54.4%` to `8.5%`.
- **Plan A earned-wage leverage only (`plan_a_us_wage_only`):** Holding Plan A debt payoff and distrust fixed, removing state transfers leaves PSI at `143` (`59–420`, `1.77×` US 2020; `114` damped) — a 9× wedge between transfer-cushioned stability and earned citizen bargaining power.
- **Plan A Rest of World (`plan_a_row`):** Non-hub countries receiving only US+China foreign aid (`$14.5K/adult` = `10.5%` of RoW GDP in 2035) rise from `35` (2025) to `186` (`125–262`) in 2035; treaty hubs collecting domestic permit revenue fall to `18` (`9–38`) with `77%` transfer dependence.
- **Prose branches (wide priors):** Plan S (2029 Global Moratorium) tracks the no-AI control (`298`, `223–411`) while preserving ~49% human labor share; Plan B (Sabotage / Nationalized Project) reaches `676` (`383–1,552`) alongside the AI Futures Project's own `35%` `P(extreme COP | alignment)` estimate.

**Belief update & caveats:**
1. The instability spike under unmanaged displacement (Plan D, Plan A without tax reform, Plan B) is **not** an artifact of Turchin's `de/dt` ODE blowup: it persists strongly under damped and frozen-elite sensitivity checks.
2. Under Plan A, Turchin's PSI actually **falls** after 2032 once permit dividends start, after a 6-year pre-dividend peak (`120 -> 199` in 2025–2031). That sharpens the `P(doom)` vs `P(Orwell)` thesis: state transfers can suppress structural unrest while leaving citizens 91% financially dependent on the state (*AI 2040* p. 28, *The Intelligence Curse*).
3. Major omissions outside PSI: AI-driven price deflation in physical/cognitive goods (partially offset by land/positional inflation noted in *AI 2040* fn. 43), aging demographics, entertainment pacification, and the fact that PSI measures structural stress rather than calibrated coup or revolution probability.

## 2026-12-19 — Independent oracle (`anthropic/claude-opus-5.5`) and peer audit (`pi/gpt-6.3-astra`)

**Consultations:**
- `moa` oracle (`anthropic/claude-opus-5.5`): `slop/reviews/2026-12-19_claude-opus-5.5_slop/reviews/20261219_oracle_claude.answer.md`
- Read-only code & source audit (`pi/gpt-6.3-astra`, Herdr `w77:p2`) on commit `971406b`.

**Accepted changes (parent judgment):**
1. **Debt/GDP hypergrowth dilution sensitivity (both reviewers):** PSI is linear in `Debt/GDP`, while Explorer GDP jumps 3.8x in 2030–2031 (`default_world_us`) and 11.2x by 2035 (`plan_a_us`). Added explicit `2025 fiscal` (`Debt/GDP=1.22, Distrust=0.78`) and `$37T real debt` (`$37.3T / Y_t`) sensitivity columns to `results.md`: Plan A + Dividend jumps from `16` to `156` at fixed 2025 fiscal ratios (showing debt paydown drives most of the headline drop), while constant real debt cuts Race (2031) from `453` to `84` and no-reform (2035) from `2,569` to `143`.
2. **Per-employed-worker wage sensitivity (`pi/gpt-6.3-astra`):** Added `Per-worker w` (`HumShr / LFP`) sensitivity column matching `PSI2020.R`'s wage-rate numerator: earned-only Plan A drops `143 -> 68`, no-reform `2,569 -> 1,225`, and Race (2031) rises `453 -> 554`.
3. **RoW `epsilon[2020]` normalization bug (`pi/gpt-6.3-astra`):** Fixed `eps0_row = (1 - 0.5*0.65) / e_2020_row` so `epsilon[2020] = 1.0` exactly (`186 -> 124`, `18 -> 12`) and switched RoW comparisons to own-2025 ratios (`5.33x` aid-only, `0.52x` full-treaty) rather than US 2020.
4. **Precision & provenance fixes (`pi/gpt-6.3-astra` + Claude):** Fixed baseline control to use exact fitted `PSI2020.R` slopes (`w=0.478, Debt=1.36, Distrust=0.82` in 2035; `2031 control = 206`), clarified `91%` is of wages+dividend (excluding capital/land income), disclosed `PSI2020.R` (`/60`, 2020=80.6) vs workbook (`/50`, 2020=96.7), escaped pipe characters in `tables.py`, separated `1 - P(great|align)` (Plan A) from `P(extreme COP|align)` (Plans B/D), and added Claude's rentier-state pacification framing.

**Rejected suggestions (keeping project scope):**
- Rejected replacing `PSI2020.R`'s `1/w` functional form or re-calibrating `e` on degree holders / Gulf rentier panels (Claude #2/#3): our objective is testing Turchin's exact published model with minimum ad-libbing, not inventing a new cliodynamics index.


## 2026-12-19 19:15 -- Testing wealth Gini, Selectorate state dependence, and rescaled 1860 Civil War benchmarks

We tested two additional power-concentration models directly on AI 2040 Economic Growth Explorer outputs (`gini_wealth` for Boix 2003 / Acemoglu and Robinson 2006, and adult state-transfer dependence for Selectorate theory, Bueno de Mesquita and Smith 2010 / Morrison 2009), alongside rescaling Turchin (2013) 1830-to-1860 Civil War stress onto our modern US axis. Under Explorer assumptions, `gini_wealth` actually declines in Plan A while remaining null in Race; Selectorate state dependence separates Plan A (90.9% state-dependent) from Race (0% dividends, private capital capture); and matching Turchin's two-term structural formula (`MMP x EMP`) places the 1860 Civil War peak around 2.9x to 4.3x of 2025.

Context. Commit `122d223`, command `uv run python scripts/data/02_export_econ_explorer.py --no-sandbox --output outputs/econ_explorer_gini_check.json`, plus comparison against `data/processed/turchin_historical.csv`, `outputs/psi_trajectories.csv`, and Turchin (2013, Cliodynamics 4.2, Fig. 6). Exploring candidate third-panel metrics and historical revolution anchors.

No prediction was recorded before the export.

Evidence.

| Scenario | Year | `gini_wealth` | `gini_income` | State dep. (`ubi / (w + ubi)`) | `permit_rev_to_gdp` | Non-human GDP |
|:---|---:|---:|---:|---:|---:|---:|
| `plan_a_us` | 2025 | 0.797 | 0.713 | 0.0% | 0.00 | 45.6% |
| `plan_a_us` | 2032 | 0.757 | 0.585 | 36.6% | 0.60 | 55.6% |
| `plan_a_us` | 2035 | 0.658 | 0.324 | 90.9% | 0.76 | 91.5% |
| `plan_a_us` | 2040 | 0.544 | 0.482 | 88.4% | 0.60 | 94.6% |
| `plan_a_row` | 2025 | 0.828 | 0.789 | 0.0% | 0.00 | 40.1% |
| `plan_a_row` | 2035 | 0.703 | 0.399 | 76.7% (full) / 32% (aid) | 0.76 | 77.2% |
| `default_world_us` | 2031 | null | null | 0.0% | 0.00 | 78.8% |
| `default_world_us` | 2032 | null | null | 0.0% | 0.00 | 100.0% |

Source: `outputs/econ_explorer_gini_check.json` (exported live from `ai-2040.com/econ-explorer`). Here `gini_wealth` and `gini_income` are household Gini coefficients computed by Explorer's `distribution.js`; state dependence is `ubi_per_person / (wage_per_worker + ubi_per_person)` where `wage_per_worker` divides aggregate human wages by working-age population; non-human GDP is `100% - (human_cog_share + human_phys_share)`.

Rescaling check for US 1860 Civil War (`MMP x EMP = PSI / (debt * distrust)` in `data/processed/turchin_historical.csv` and `outputs/psi_trajectories.csv`):
- 1965 trough: `PSI = 1.51`, `MMP x EMP = 10.37` (1.0x 1965)
- 1967-1968 (Summer of Love / riots): `PSI = 1.63 to 1.68` (0.014x 2025); low because wages, elites, and debt stayed healthy
- 1980 trough: `PSI = 2.64`, `MMP x EMP = 12.13` (1.0x 1980)
- 2020 peak: `PSI = 80.56` (30.5x 1980), `MMP x EMP = 91.72` (7.6x 1980)
- 2025 baseline: `PSI = 119.5`, `MMP x EMP = 125.6` (10.4x 1980)
- 2031 US Race: `PSI = 453.2`, `MMP x EMP = 367.7` (30.3x 1980)
- Turchin (2013, Fig. 6) Antebellum `MMP x EMP` (holding state fiscal distress constant) rises from 1 in calm 1830 to roughly 30 to 45 in 1855-1860; assuming calm 1980 equals calm 1830 places 1860 at 2.9x to 4.3x of 2025 on `MMP x EMP` (or 0.7x to 1.3x under naive full-PSI rescaling because modern debt times distrust quadrupled after 1980).

Interpretation (mine, Gemini). To explain why `gini_wealth` falls in Plan A while non-human GDP and state dependence climb past 90%.
- 70% Explorer's distribution module assumes households save a share of the $978k/yr Citizen's Dividend into broadly held wealth, flattening private Gini while leaving citizens dependent on state permit policy. For: `gini_wealth` drops 0.797 to 0.658 in 2035 and 0.544 in 2040 while `permit_rev_to_gdp` hits 0.76 and state dependence hits 90.9%. Against: untested whether real politics would actually distribute 76% of GDP equally as unconditional dividends.
- 20% Explorer omits political-power concentration of compute owners and state agencies from household `gini_wealth`, so household Gini misses the `P(Orwell)` mechanism even if private consumption is equalized. For: AI 2040 p. 28 itself warns of "techno-oligarchy" despite Plan A's dividends. Against: broad citizen asset savings could partly restore leverage if legally irrevocable.
- 10% another cause not listed (such as Explorer's household-bin discretization in `distribution.js`).
Test that separates the first two: inspect `distribution.js` savings and capital-ownership assumptions for whether households own AI compute directly or only receive taxed dividends.
Credence that `gini_wealth` is a useful Plan A warning chart: 55% before export, 15% now. Credence that Selectorate state dependence adds real clarity if separated from `UP = WORSE` hero symmetry: 60% before export, 75% now.

Decision (wassname): "can't we please try em; btw you can start /arj if you need as an outlet for notes you can't put in readme". Next: present empirical findings to Michael before deciding whether to keep the lean two-panel hero (plus rescaled 1860 Civil War line) or add Selectorate state dependence as a separate detail view below the hero.

-- AGY/Gemini

## 2026-12-19 20:55 — Cross-country Turchin/Goldstone PSI literature audit & rescaling check

**Question:** Which published studies fit Turchin/Goldstone's PSI to countries outside modern US (1945–2020), what explicit assumption is needed to rescale each onto our Panel 1 axis (`US 2025 = 1.0x`, `PSI = 119.53`), and what notable events would each add?

**Evidence (all primary sources read directly via OpenAlex / PLOS ONE / eScholarship Cliodynamics / Zenodo):**

| Study & Event | Country & Span | Original Metric / Normalization | Explicit Rescaling Assumption to Match `US 2025 = 1x` | Rescaled Multiple on Panel 1 (`US 2025 = 1x`) | Visual Value on Panel 1 (`0x–6x`) |
|:--|:--|:--|:--|:--|:--|
| **Turchin (2013)**, *Cliodynamics 4(2)* (`10.21237/c7clio4221333`), Fig. 6 — **US 1860 Civil War** | US, 1790–1860 | 2-term `MMP × EMP` (no debt/distrust): calm 1830 = `1.0`, 1855–1860 peak = `30–45` (`30x–45x`) | Calm 1980 US (`MMP×EMP = 12.13`) ≈ calm 1830 US (`1.0`); US 2025 sits at `10.4x` of 1980 | **`2.9x – 4.3x`** (band: Bleeding Kansas to Fort Sumter) | Best primary revolution benchmark; sits right in open space where Non-US (services) (`5.3x` in 2035, `16x` in 2040) & US Race pass |
| **Goldstone (1991)**, Figs. 5 & 8 — **England 1640 (English Civil War)** & **France 1789 (French Revolution)** | England 1500–1750; France 1680–1850 | Normalized Z-score product: calm = `-1.5 SD`, revolution outbreak = `+3.0` to `+3.5 SD` | Equal tail rarity on US 1945–2020 `log(PSI)` distribution (`mean = 1.80`, `sd = 1.13`) | **`1.5x`** (`+3.0 SD`) to **`2.7x`** (`+3.5 SD`) | Independently reinforces the `~2.7x–4.3x` Civil War / Revolution danger band |
| **Orlandi, Hoyer, Zhao, Turchin et al. (2023)**, *PLOS ONE* (`10.1371/journal.pone.0289748`) + Zenodo `7267758` (`PT_QingPSI.R`) — **1850 Taiping Rebellion (20M dead)** | Qing China, 1640–1910 | Published Fig. 5 min-max scales each term to `[0, 1]` (1850 = `1.00`, `+2.7 SD`). Raw un-normalized `MMP × EMP × (Exp/Rev)` rises `10.3x` from calm 1720 (`104.8`) to 1850 (`1074.9`) because Qing lacks Turchin's quadratic `e²` elite ODE & distrust | Equal Z-score rarity (`+2.7 SD` on US `log(PSI)`) -> **`1.1x`**; raw ratio without `e²` gives `0.23x–0.56x` | **`~1.1x`** (Z-score) | Sits right above `US 2025 (1.0x)` (tight visually; illustrates dry-tinder baseline rather than a high cap) |
| **Ortmans, Mazzeo, Meshcherina & Korotayev (2017)**, *Cliodynamics 8(2)* (`10.21237/c7clio8237313`), Figs. 22–23 — **UK 2011 Riots & 2016 Brexit** | UK, 1960–2015 ONLY (does not trace back to 1640 or 1800) | Exact 3-term Turchin PSI (`0` to `14`): calm 1962–1975 `~0.45` -> 2015 `~12–14` (`~28x–31x` calm trough) | Calm 1960s/70s UK ≈ calm 1980 US (`2.64`), compared to US 2025 (`119.5`) | **`~0.6x – 0.7x`** | Collides directly with `US 2020 (0.67x)`; best noted inside `US 2020` tooltip |
| **Salerno, Vidal & Andrieu (2026)**, *Cliodynamics 17(1)* (`10.21237/c7clio.53201`), Fig. 13 — **France 2018 Yellow Vests & 2023 Nahel Riots** | France, 1950–2023 | Modified Turchin + PCA, min-max normalized `[0, 1]`; 2018–2023 hits post-war peak (`1.0`, `~+2.0–2.5 SD`) | Equal Z-score rarity on US 1945–2020 `log(PSI)` | **`~0.5x – 0.9x`** | Overlaps `US 2020 (0.67x)`; confirms modern OECD crisis wave |
| **Muñoz-Rodríguez, Ferrero & Luna (2024)**, *PLOS ONE* (`10.1371/journal.pone.0299063`), Fig. 1D — **Chile 1973 Coup & 2019 Social Outburst** | Chile, 1938–2019 (copper/lithium resource exporter) | Turchin/Ortmans formula with every component min-max compressed to `[1, 2]`: 1973 Coup `1.83` (`2.00` raw, `~+2.5–3.0 SD`), 2019 Outburst `1.63` (`2.00` raw, `~+2.0–2.5 SD`) | Equal Z-score rarity on US 1945–2020 `log(PSI)` | **2019 Outburst `~0.7x–0.9x`**; **1973 Coup `~1.0x–1.5x`** | Resource-exporter coup landmark (`~1.5x`) right in open space between `US 2025 (1x)` and `US 1860 (~3x)` |
| **Stachowiak & Pasek (2025)**, *Cliodynamics 16(1)* (`10.21237/c7clio.38368`), Figs. 17–18 — **Poland 1981 Martial Law & 1989 Fall of Communism** | Poland, 1950–2023 | Exact Turchin (2013) ODE omitting Distrust: Debt/GDP rose `10x`, `EMP` rose `~200x` -> `~1,000x–2,000x` above 1950 (authors explicitly flag unbounded ODE artifact: `93%` "elites"!) | Calm 1950 Poland ≈ calm 1980 US (`2.64`) | **`~20x – 40x`** (ODE overshoot) | Off the `6x` chart — validates that `20x+` blowups (`US no dividend 21x`) occur in Turchin's unmodified ODE during regime collapse, yet are partly ODE overshoot |
| **Shevsky (2020)** (`10.21237/c7clio11142348`) & **Malkov, Meshcherina & Korotayev (2020)** (*BioSystems*, `10.1016/j.biosystems.2020.104231`) — **Ukraine 2014 & Egypt 2011** | Ukraine 2007–2014; Egypt 2011–2013 | No single multiplicative Turchin PSI time series published (Ukraine checks components separately; Egypt fits a separate nonlinear stability ODE) | Not honestly convertible without inventing a PSI series | **n/a** | Cannot place on Panel 1 without fabricating numbers |

**Belief update:** Every modern Western PSI study (US 2020, UK 2016 Brexit, France 2018–2023, Chile 2019) clusters right around `0.6x–0.9x` of US 2025, whereas major regime ruptures (Chile 1973 Coup `~1.5x`, England 1640 / France 1789 `+3.5 SD ≈ 2.7x`, US 1860 Civil War `2.9x–4.3x`, Poland 1989 ODE blowup `~20x+`) form a clean, non-overlapping risk ladder right up Panel 1.

## 2026-12-19 — Wage measure: typical adult instead of average wage share (median tried and rejected)

**Question:** Turchin's RelWage is production and unskilled wages over GDP per person. After 2035 the Explorer's wage share is mostly pay for a few AI-oversight jobs (US participation 11.5% in 2040; *AI 2040* economics supplement: "regulation only preserves critical AI oversight jobs"). Which wage input follows Turchin's intent?

**Tried 1, median adult** (physical-worker wage `wp` + transfers while participation >= 50%, transfers alone after): one-year cliff when participation crosses 50% (US 2034, RoW 2035). Turchin's elite ODE (`de = mu0 (w0 - w)/w`) amplified the step: RoW aid-only went 2.50x (2034) -> 16.9x (2035) -> 52.6x (2040); resource exporter 1.13x -> 5.0x -> 35.9x; US no-dividend hit w = 0 and broke in 2034. Michael: "non us resources down and then infinite lol". Rejected as an artefact of a median over a population with a mass of zero wages.

**Adopted, typical adult:** `(participation * wp + transfers per adult) / (GDP per adult)`, rebased to 2025. Excludes the oversight-wage premium (US 2040 `wc` $15.1M vs `wp` $7.9M), counts job loss smoothly. Central PSI vs 2025 (exact elite mode): RoW aid-only 2.6x (2034), 3.4x (2035), 12.4x (2040); full domestic dividend 0.53x (2035), 0.44x (2040); resource exporter 7.4x (2040); US Plan A 0.08x (2040); US no dividend 147x (2040); Race 1.7x (2031), breaks 2032. Old average-adult wage share stays as the `Wage-share w` sensitivity column in `results.md`.

**Caveat:** Turchin's parameters were fitted on 1945-2020 US data with most adults employed; any measure after mass job loss is extrapolation. `wp/(GDP per adult)` rises 36-42% before physical automation (noted by the Gemini pane), so lines dip before they rise.

-- pi/claude-opus-5.5

## 2026-12-19 21:28 — Cross-family `/oracle` + cold-reader `/review` of post-Opus build (`bb4743d`)

**Question:** What are the sharpest remaining modeling flaws, visual collisions, or reader misunderstandings across the full 2040 study after Claude Opus 5.5's switch to `typical adult = LFP * wp + transfers` (`bb4743d`)?

**Evidence (three independent non-Gemini, non-Claude model families run via `moa`):**
- Scientist review 1 (`openai/gpt-6.2-astra`, `-k medium -t 4500 -T 2000`): [brief](slop/reviews/2026-12-19_scientist_brief.md), [answer](slop/reviews/2026-12-19_gpt-6.2-astra_scientist_astra.answer.md)
- Scientist review 2 (`moonshotai/kimi-k3.1-pro`, `-k medium -t 4500 -T 2000`): [answer](slop/reviews/2026-12-19_kimi-k3.1-pro_scientist_kimi.answer.md)
- Cold-reader panel (`z-ai/glm-5.3-prime`, `-k medium -t 4000 -T 2000 -f README.md`): [brief](slop/reviews/2026-12-19_panel_brief.md), [answer](slop/reviews/2026-12-19_glm-5.3-prime_panel_glm.answer.md)
- Own live Playwright/Chrome visual audit (`outputs/review_hero_desktop.png`, `outputs/review_mobile.png`).

**Parent triage (accept / adapt / reject):**
1. **ACCEPT (visual bug, own audit):** In `docs/charts.js` `capNotes()`, alternating `y` put `↑ 12x` at `y = 5.62` right on top of the dashed teal `Plan A: Non-US (resources)` line on both desktop and mobile. Fix `capNotes()` to mirror `model_agreement.png` (`↑ 147x` and `↑ 12x` at `y = 6.22`; `↑ 7x` at `y = 5.68` to the right of teal).
2. **ACCEPT (stale numbers & naming, own audit + GLM-5.3):** `docs/index.qmd` line 85 still cited 2035's `"9x to 11x GDP growth"` and contradicted Opus's new `typical adult` bullet right below it; Section 2 still used old scenario names (`Plan S pause`, `US Plan A`, `Non-US`); `scenarios.py` still said `PSI=84` (now `38`) for Race `$37T` debt; `tables.py` omitted `2040 = 476` in the control footnote and ended cognitive shares at 2035 instead of 2040; `psi_instability.png` right-margin cap labels omitted the `Plan A:` prefix.
3. **ADAPT (GPT-6.2 Astra + Kimi K3.1 Pro convergence):** Both frontier reviewers independently flagged that `Plan A: US (no dividend)` (`147x`) combines zero transfers, deficit-spiral debt (`2.30`), and Plan A's UBI-depressed participation (`11.5%`)—making it a conditional stress test rather than an identified causal dividend effect—and that rescaled historical multiples are analogies, not calibrated revolution probabilities. Clarify both directly in one merged, plain-English Turchin assumptions bullet in `docs/index.qmd` without cluttering the charts.
4. **REJECT (Astra/Kimi proposal to drop `no dividend` from the hero):** Keeping `Plan A: US (no dividend)` visualizes *AI 2040* p. 17's tax-base collapse warning, while `results.md` already reports fixed-2025-fiscal (`1.01x` / `66x`) and fixed `$37T` real-debt (`0.29x`) sensitivities. Also keep Opus's `LFP * wp` primary measure unchanged (avoids the median 50%-LFP cliff; qualitative 2040 ordering matches `Wage-share w` across every scenario).

## 2026-12-20 — Appendix variant: Turchin with wages and handouts separated (`elite_rel_wage`)

- **Belief update:** Separating earned wages (`w_earned`, no transfers) from mass living standards (`w_total`, wages + transfers) in `simulate_psi(..., elite_rel_wage=...)` resolves the first-principles flaw flagged by both Astra and Kimi without altering our verbatim `PSI2020.R` reproduction in Section 1.
- **Formulation choice (Option B over Option A):** Keeping post-transfer surplus `surplus_share = max(0.05, 1 - 0.5 * w_total)` on `w_total` while driving elite aspirant accumulation `de/dt = 0.1 * (1 - w_earned[t-1]) / w_earned[t-1]` on `w_earned` avoids the artificial 2035 dip (`0.14x -> 0.05x`) created when Option A (`1 - 0.5 * w_earned`) pretends elites keep 93% of GDP while 85% is taxed out as dividends. All `w_earned[2025..2039]` values stay `>= 0.0519` (`> W_DOMAIN_MIN = 0.05`), so zero Plan A paths hit a domain break through 2040.
- **2040 results vs. own 2025 baseline (`results.md` + `docs/figures/turchin_separated.png`):**
  - `plan_a_us_total`: `0.08x -> 0.64x` (`0.18x` damped; `7.82x` at fixed 2025 debt/distrust, `1.48x` damped + fixed 2025 debt).
  - `plan_a_row_full_treaty`: `0.44x -> 6.07x` (`0.93x` damped) — flips from calm past the US 1860 Civil War band (`2.9x–4.3x`).
  - `plan_a_resource_exporter`: `7.36x -> 36.64x` (`5.61x` damped).
  - `plan_a_row_aid_only`: `12.36x -> 82.97x` (`12.71x` damped).

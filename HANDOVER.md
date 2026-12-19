# Handover: `ai_2040_turchin`

<!-- PI/Gemini-4-Neon, 2026-12-19 -->

## Context and goal

wassname wants to evaluate **Peter Turchin's Political Stress Indicator (PSI)** directly on the published **[AI 2040](https://ai-2040.com/AI-2040.pdf)** and **[AI 2027](https://ai-2027.com/)** scenarios, with **minimum ad-libbing**, to examine a specific policy question:

> How do we regulate and pause AI in a way that maximizes stability and citizen participation without undoing the balance of power between citizens and government as citizens' economic power is removed — i.e., reducing `P(doom)` without increasing `P(Orwell)` through naive government power concentration or emergency measures?

Related blog draft (in sibling repo): `/media/wassname/SGIronWolf/projects5/homepage_blogposts/blog_drafts/blogs_qmd/posts/p_orwell/p_orwell.qmd`.

## What is already done and verified

1. **Exact reproduction of Turchin & Korotayev (2020, PLoS ONE):**
   - Upstream files downloaded verbatim into `data/turchin2020/PSI2020.R` and `data/turchin2020/PSImodel2020.xlsx`.
   - `scripts/calc_psi.py` reproduces Turchin's `PSI2020.R` historical series (1960=2.0, 1965=1.5, 1980=2.6, 2000=9.6, 2010=33.4, 2020=80.6 — exact match to Fig 2 of PLoS ONE).
   - Verified `just run` works cleanly via `uv`.
2. **Primary text cached locally:**
   - `data/ai2040/ai-2040-plan-a.md` (extracted from `https://ai-2040.com/AI-2040.pdf`, 90 pages).
   - Key published numbers already extracted from `ai-2040-plan-a.md`:
     - Year-by-year Plan A dashboard (`2027`-`2040`): Employment Rate (`62%` in 2027 -> `61%` in 2030 -> `62%` in 2032 -> `52%` in 2033 -> `44%` in 2034 -> `32%` in 2035 -> `12%` in 2040) and US Median Income (`$47K` -> `$52K` -> `$104K` -> `$193K` -> `$429K` -> `$1.1M` -> `$13M`).
     - Page 17-18: US tax base collapses without reform (personal income + payroll taxes ~10x corporate tax; 87% income tax in 2030). With compute/robot permits: `$10T` (2030) -> `$65T` (2032) -> `$180T` (2034).
     - Page 18-19 & fn 50-51: Human wage bill drops from `~55%` to `~10%` of the US economy by 2035 (`$120K/person` wage bill => `~$1.2M` GDP/capita, `~$410T` US GDP). US Citizen's Dividend: `$44K-$45K` (2032) -> `$1M` (2035). US foreign aid dividend to Rest of World (~4-5B adults excl. China): `$1,200/yr` (2032) -> `$9K-$10K/yr` (2035). Global permit split: 35% US / 20% China / 45% ROW (mostly nuclear powers and semiconductor/datacenter hubs).
     - Pages 78-89: Alternative branches — Plan B (Sabotage / US government consolidates & securitizes AI), Plan C (Slowdown), Plan D (Race = AI 2027), Plan S (Shutdown / 2029 indefinite halt).
3. **Unrest literature review saved:** `docs/arab_spring_unrest_review.md` (covers Bar-Yam/NECSI, Korotayev & Zinkina, Tsirel, Turchin, Paasonen 2020/2025, Campante & Chor 2012/2014, Bellemare 2015).

## What needs to be done next

1. **Fetch the `ai-2040.com` economics supplement** (referenced in `ai-2040-plan-a.md` footnotes 46-48, e.g. `ai-2040.com` economics / compute supplements) and *AI 2027* economic figures so every possible input (`RelWage`, `GDPpc`, `Debt/GDP`, employment, dividend) comes directly from published scenario tables rather than hand-picked anchors. Save immutable copies under `data/ai2040/`.
2. **Refactor `scripts/calc_psi.py` strictly around published *AI 2040* / *AI 2027* plans** (minimal ad-libbing!):
   - Replace the current ad-hoc UK/Australia numbers with cleanly separated trajectories mapped directly from published plans:
     - **Plan A (US — with Citizen's Dividend & permit reform)**
     - **Plan A (US — wage-only vs total-income decomposition)** — shows citizen *economic leverage* (`w_wage` dropping 55% -> 10%) vs *transfer income* (`w_total` recovering via dividend), directly measuring the balance of power between citizens and government!
     - **Plan A (Rest of World — non-hub countries receiving only the $1.2K -> $9K-$10K foreign dividend)**
     - **Plan S (Shutdown — 2029 pause, preserving human labour share and slower transition)**
     - **Plan B (Sabotage / Government Consolidation)** and **Plan D (Race / AI 2027)** — documenting clearly what the text specifies vs where minimal assumptions (with explicit uncertainty bands!) are needed for `Debt/GDP` and `Distrust`.
   - Separate any external country stress-tests (e.g., UK GO-Science *AI Scenarios 2030* Scenario 4, or Ortmans et al. 2017 UK PSI) into an optional secondary section rather than mixing them into *AI 2040*.
3. **Inspect model sensitivity & limits honestly:**
   - Check how sensitive PSI is to Turchin's `de/dt = mu_0 * (w_0 - w) / w` ODE when `w` drops fast over 5 years, and to whether `w` counts wages alone (citizen bargaining power!) vs wages + government transfers (consumption buffer).
   - Keep explicit uncertainty intervals (low / central / high) on any assumed parameter (especially `Distrust` and `Debt/GDP` in non-Plan-A branches).
   - Flag countervailing forces absent from PSI (deflation / cheaper goods, aging demographics, superstimuli, and the fact that **Plan A's Citizen's Dividend lowers PSI while still stripping citizens' independent economic leverage** — which *AI 2040* itself notes on p. 28!).
4. **Produce a clean Tufte-style plot (`docs/psi_ai2040.png`)** following the `tufte-viz` skill (inspect at full size + fresh-eyes review before showing to wassname) and update `README.md` with exact numbers and provenance.

# ai_2040_turchin

## Goal

Evaluate Peter Turchin's published Political Stress Indicator (PSI) directly on published *AI 2040* and *AI 2027* forecasts, with minimum ad-libbing, to test what structural instability looks like across scenarios and inform why AI governance must reduce `P(doom)` without increasing `P(Orwell)` through power concentration, oligopoly, emergency measures, or creeping restrictions that carve out government/intelligence/military actors.

## Modeling rules

- **Use published *AI 2040* and *AI 2027* data directly:** economic inputs (`RelWage`, human wage share, Citizen's Dividend, permit tax revenue, foreign aid) come straight from `data/interim/econ_explorer_outputs.json` (exported from `ai-2040.com/econ-explorer`). Prose-only branches (Plan B, Plan S) are separated and labeled explicitly.
- **Explicit priors and visible uncertainty:** every unpublished parameter (`Debt/GDP`, `Distrust`, and prose-branch wage paths) has explicit Low / Central / High paths and is audited under Exact, Damped (`|de/dt| <= 0.15/yr`), and Frozen-elite ODE variants.
- **Immutable raw data and executable DAG:** raw upstream files stay untouched in `data/raw/`; `just all` rebuilds `data/processed/`, `outputs/`, `results.md`, and the four figures in `docs/figures/` deterministically offline.
- **Flag model limits honestly:** PSI is a structural stress index, not a calibrated coup probability; flag domain breaks (`w < 0.05` in Plan D 2032), countervailing forces (deflation, aging, pacification), and the distinction between material transfers and citizen political leverage.
- **Python stack:** `uv` (`just run`, `just test`), never bare `pip`. Supply-chain hold `exclude-newer = "8 days"` in `pyproject.toml` stays intact.

## Repository layout (`repo-setup` + `data-dag`)

At most 8 code/doc files per directory (`just layout` checks this).

| Kind | Place |
|:--|:--|
| Reusable model & formatting code | `src/ai_2040_turchin/` (`turchin.py`, `scenarios.py`, `tables.py`) |
| Data DAG scripts | `scripts/data/` (`01_fetch_sources.py`, `02_export_econ_explorer.py`, `03_build_processed.py` in Polars) |
| Primary entry points | `scripts/main.py`, `scripts/plot_psi.py` |
| Maintained tests | `tests/test_turchin.py` |
| One-off scripts & tests (gitignored) | `scripts/scratch/`, `tests/tdd/` |
| Immutable raw upstream sources | `data/raw/` (`turchin2020/`, `manifest.json` tracked; bulky downloads gitignored) |
| Exported model trajectories | `data/interim/econ_explorer_outputs.json` (tracked for offline rebuilds) |
| Processed tables & run outputs (gitignored) | `data/processed/`, `outputs/` |
| Figures, site & literature notes | `docs/index.qmd` -> `docs/index.html` + `README.md`, `docs/figures/`, `docs/arab_spring_unrest_review.md` |
| Agent drafts & handovers (gitignored) | `slop/handovers/` |

## Commands

```bash
just data     # rebuild data/processed/ from tracked raw + interim inputs
just run      # run PSI scenarios + ODE sensitivity -> outputs/ + results.md
just plot     # render 4 PNG figures + docs/data/chart_data.json
just docs     # render Quarto GitHub Pages site (docs/index.html) + synced README.md
just test     # run pytest verification suite
just layout   # check <= 8 files per directory
just all      # run full offline pipeline + tests + layout check
```

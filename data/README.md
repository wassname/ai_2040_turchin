# Data Pipeline (DAG)

All raw upstream files stay immutable under `data/raw/`. Downstream stages read upstream files and write derived outputs without mutating inputs.

## Stages

1. `data/raw/` (immutable upstream inputs):
   - `turchin2020/PSI2020.R` and `turchin2020/PSImodel2020.xlsx` from [Turchin & Korotayev (2020, PLoS ONE)](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0237458) S1 File. Tracked in git.
   - `ai2040/` and `ai2027/` upstream text, spreadsheets, and Economic Growth Explorer sources from [ai-2040.com](https://ai-2040.com/) and [ai-2027.com](https://ai-2027.com/). Ignored in git; fetched by `just fetch` and verified via `data/raw/manifest.json`.
2. `data/interim/`:
   - `econ_explorer_outputs.json`: exact yearly trajectories exported from `https://ai-2040.com/econ-explorer/index.html` by `scripts/data/02_export_econ_explorer.mjs` (`just export-econ`). Tracked in git so `just data` and `just run` work offline.
3. `data/processed/` (gitignored, rebuilt by `just data`):
   - `turchin_historical.csv`: exact 1945-2020 reproduction of `PSI2020.R`.
   - `econ_explorer_series.csv`: flat yearly table of GDP, working-age population, labor participation, human wage share, Citizen's Dividend, permit tax revenue, and foreign aid across all eight published `econ-explorer` combos.

## Rebuild

```bash
just data   # rebuild data/processed/ from tracked raw + interim inputs (offline)
just fetch  # re-download immutable upstream sources and refresh manifest hashes
just export-econ  # re-run ai-2040.com/econ-explorer in headless Chrome
```

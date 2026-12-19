set shell := ["bash", "-euo", "pipefail", "-c"]

# Full reproducible pipeline (offline using tracked raw + interim inputs)
all: data run plot test layout

# Stage 1: fetch raw upstream text/spreadsheets and refresh data/raw/manifest.json
fetch:
    uv run python scripts/data/01_fetch_sources.py

# Refresh manifest hashes from local raw + interim files without downloading
manifest:
    uv run python scripts/data/01_fetch_sources.py --manifest-only

# Stage 2: re-export all 8 trajectories from ai-2040.com/econ-explorer (requires Chrome + Node)
export-econ:
    node scripts/data/02_export_econ_explorer.mjs

# Stage 3: build data/processed/ CSV tables from immutable raw + interim files
data:
    uv run python scripts/data/03_build_processed.py

# Stage 4: compute PSI trajectories, uncertainty bands, ODE sensitivity, and results.md
run: data
    uv run python scripts/main.py

# Stage 5: generate Tufte figure from outputs/psi_trajectories.csv
plot: run
    uv run python scripts/plot_psi.py

# Run test suite (reproduction + DAG invariants)
test:
    uv run pytest -q

# Check repository layout (<= 8 code/doc files per directory)
layout:
    python3 ~/.agents/skills/repo-setup/scripts/check_layout.py .

default: run

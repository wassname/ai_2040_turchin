set shell := ["bash", "-euo", "pipefail", "-c"]

# Full reproducible pipeline (offline using tracked raw + interim inputs)
all: data run plot docs test layout

# Stage 1: fetch raw upstream text/spreadsheets and refresh data/raw/manifest.json
fetch:
    uv run python scripts/data/01_fetch_sources.py

# Refresh manifest hashes from local raw + interim files without downloading
manifest:
    uv run python scripts/data/01_fetch_sources.py --manifest-only

# Stage 2: re-export all 8 trajectories from ai-2040.com/econ-explorer (requires Chrome)
export-econ:
    uv run python scripts/data/02_export_econ_explorer.py

# Stage 3: build data/processed/ CSV tables from immutable raw + interim files
data:
    uv run python scripts/data/03_build_processed.py

# Stage 4: compute PSI trajectories, sensitivity, results.md and dashboard inputs
run: data
    uv run python scripts/main.py
    uv run python scripts/render_dashboard.py --data-only

# Stage 5: generate 4 Tufte PNGs + docs/data/chart_data.json for interactive HTML
plot: run
    uv run python scripts/plot_psi.py

# Stage 6: render Quarto GitHub Pages site (docs/index.html) and synced README.md
docs: plot
    quarto render docs/index.qmd --to all
    quarto pandoc docs/index.md -f gfm -t gfm --wrap=none --lua-filter docs/flatten-xref.lua | sed 's/\\\[/[/g; s/\\\]/]/g; s|src="figures/|src="docs/figures/|g; s|](figures/|](docs/figures/|g' > README.md
    rm -f docs/index.md

# Run test suite (reproduction + DAG invariants)
test:
    uv run pytest -q

# Check repository layout (<= 8 code/doc files per directory)
layout:
    python3 ~/.agents/skills/repo-setup/scripts/check_layout.py .

default: run

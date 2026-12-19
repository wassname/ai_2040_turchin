set shell := ["zsh", "-cu"]

# Run Turchin PSI reproduction + AI 2040 / 2030 scenario table
run:
    uv run python scripts/calc_psi.py

default: run

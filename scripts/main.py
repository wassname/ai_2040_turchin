"""Run Turchin PSI across published AI 2040 and AI 2027 scenarios and write outputs + results.md."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np

from ai_2040_turchin.scenarios import build_scenarios, evaluate_all, evaluate_structural_sensitivities
from ai_2040_turchin.tables import build_results_markdown
from ai_2040_turchin.turchin import load_turchin_historical

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RAW_XLSX = ROOT / "data" / "raw" / "turchin2020" / "PSImodel2020.xlsx"
DEFAULT_INTERIM_ECON = ROOT / "data" / "interim" / "econ_explorer_outputs.json"
DEFAULT_OUTPUT_DIR = ROOT / "outputs"
DEFAULT_RESULTS_MD = ROOT / "results.md"


def write_trajectories_csv(
    out_path: Path,
    scenarios,
    runs_by_mode: dict[str, dict[str, dict[str, dict[str, np.ndarray]]]],
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "scenario",
        "label",
        "group",
        "region",
        "elite_mode",
        "band",
        "year",
        "rel_wage",
        "debt",
        "distrust",
        "elite",
        "epsilon",
        "mmp",
        "emp",
        "sfd",
        "psi",
        "domain_broken",
    ]
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(fields)
        for mode_name, runs in runs_by_mode.items():
            for sc in scenarios:
                for band in ("low", "central", "high"):
                    r = runs[sc.key][band]
                    for i in range(len(r["year"])):
                        writer.writerow(
                            [
                                sc.key,
                                sc.label,
                                sc.group,
                                sc.region,
                                mode_name,
                                band,
                                int(r["year"][i]),
                                f"{r['rel_wage'][i]:.6f}",
                                f"{r['debt'][i]:.6f}",
                                f"{r['distrust'][i]:.6f}",
                                f"{r['elite'][i]:.6f}",
                                f"{r['epsilon'][i]:.6f}",
                                f"{r['mmp'][i]:.6f}",
                                f"{r['emp'][i]:.6f}",
                                f"{r['sfd'][i]:.6f}",
                                f"{r['psi'][i]:.4f}",
                                int(bool(r["domain_broken"][i])),
                            ]
                        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-xlsx", type=Path, default=DEFAULT_RAW_XLSX)
    parser.add_argument("--interim-econ", type=Path, default=DEFAULT_INTERIM_ECON)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--results-md", type=Path, default=DEFAULT_RESULTS_MD)
    args = parser.parse_args()

    hist = load_turchin_historical(args.raw_xlsx)
    scenarios = build_scenarios(hist, args.interim_econ)

    runs_exact = evaluate_all(hist, scenarios, elite_mode="exact")
    runs_damped = evaluate_all(hist, scenarios, elite_mode="damped")
    runs_frozen = evaluate_all(hist, scenarios, elite_mode="frozen")
    sens_struct = evaluate_structural_sensitivities(hist, scenarios)

    traj_path = args.out_dir / "psi_trajectories.csv"
    write_trajectories_csv(
        traj_path,
        scenarios,
        {"exact": runs_exact, "damped": runs_damped, "frozen": runs_frozen},
    )

    md = build_results_markdown(
        hist, scenarios, runs_exact, runs_damped, runs_frozen, sens_struct, args.interim_econ
    )
    args.results_md.write_text(md, encoding="utf-8")
    print(md)
    print(f"\nWrote {traj_path} and {args.results_md}")


if __name__ == "__main__":
    main()

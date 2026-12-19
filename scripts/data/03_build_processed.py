"""Stage 3 of data DAG: build processed CSV tables from raw Turchin + interim econ-explorer data."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from ai_2040_turchin.turchin import load_turchin_historical

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RAW_XLSX = ROOT / "data" / "raw" / "turchin2020" / "PSImodel2020.xlsx"
DEFAULT_INTERIM_ECON = ROOT / "data" / "interim" / "econ_explorer_outputs.json"
DEFAULT_PROCESSED_DIR = ROOT / "data" / "processed"


def build_processed(raw_xlsx: Path, interim_econ: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Exact Turchin historical series (1945-2020)
    hist = load_turchin_historical(raw_xlsx)
    hist_path = out_dir / "turchin_historical.csv"
    hist_fields = ["year", "rel_wage", "urb", "a20", "elite", "epsilon", "debt", "distrust", "psi"]
    with hist_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(hist_fields)
        for i in range(len(hist["year"])):
            writer.writerow(
                [
                    int(hist["year"][i]),
                    f"{hist['rel_wage'][i]:.6f}",
                    f"{hist['urb'][i]:.6f}",
                    f"{hist['a20'][i]:.6f}",
                    f"{hist['elite'][i]:.6f}",
                    f"{hist['epsilon'][i]:.6f}",
                    f"{hist['debt'][i]:.6f}",
                    f"{hist['distrust'][i]:.6f}",
                    f"{hist['psi'][i]:.6f}",
                ]
            )

    # 2. Flat econ-explorer series (all 8 published combos)
    econ = json.loads(interim_econ.read_text(encoding="utf-8"))
    econ_path = out_dir / "econ_explorer_series.csv"
    econ_fields = [
        "series",
        "preset",
        "region",
        "year",
        "gdp_usd",
        "working_age_pop",
        "participation_rate",
        "human_share",
        "capital_share",
        "ai_robot_share",
        "wage_per_adult_usd",
        "ubi_per_adult_usd",
        "ubi_share_of_gdp",
        "foreign_aid_share_of_gdp",
        "transfer_share_of_adult_income",
        "cap_trade_tax_usd",
        "singularity_cutoff",
    ]
    with econ_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(econ_fields)
        for key, payload in econ.items():
            meta = payload["meta"]
            for r in payload["rows"]:
                y = float(r.get("Y") or 0.0)
                wap = float(r.get("WorkingAgePop") or 1.0)
                hum_share = float(r.get("human_cog_share") or 0.0) + float(r.get("human_phys_share") or 0.0)
                cap_share = float(r.get("capital_share") or 0.0)
                air_share = float(r.get("ai_share") or 0.0) + float(r.get("robot_share") or 0.0)
                wage_ad = float(r.get("wage_per_worker") or 0.0)
                ubi_ad = float(r.get("ubi_per_person") or 0.0)
                ubi_gdp = (ubi_ad * wap / y) if y > 0 else 0.0
                fa_gdp = ((float(r.get("foreign_aid_in_us") or 0.0) + float(r.get("foreign_aid_in_china") or 0.0)) / y) if y > 0 else 0.0
                tot_ad = wage_ad + ubi_ad
                xfer_share = (ubi_ad / tot_ad) if tot_ad > 0 else 0.0
                writer.writerow(
                    [
                        key,
                        meta["preset"],
                        meta["region"],
                        int(r["year"]),
                        f"{y:.3e}",
                        f"{wap:.0f}",
                        f"{float(r.get('participation_rate') or 0.0):.6f}",
                        f"{hum_share:.6f}",
                        f"{cap_share:.6f}",
                        f"{air_share:.6f}",
                        f"{wage_ad:.2f}",
                        f"{ubi_ad:.2f}",
                        f"{ubi_gdp:.6f}",
                        f"{fa_gdp:.6f}",
                        f"{xfer_share:.6f}",
                        f"{float(r.get('cap_trade_tax') or 0.0):.3e}",
                        int(bool(r.get("singularity_cutoff"))),
                    ]
                )

    print(f"Wrote {hist_path} and {econ_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-xlsx", type=Path, default=DEFAULT_RAW_XLSX)
    parser.add_argument("--interim-econ", type=Path, default=DEFAULT_INTERIM_ECON)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_PROCESSED_DIR)
    args = parser.parse_args()
    build_processed(args.raw_xlsx, args.interim_econ, args.out_dir)


if __name__ == "__main__":
    main()

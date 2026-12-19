"""Stage 3: build processed CSV tables from the Turchin workbook and Explorer export."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import openpyxl

import polars as pl

from ai_2040_turchin.turchin import load_turchin_historical

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RAW_XLSX = ROOT / "data" / "raw" / "turchin2020" / "PSImodel2020.xlsx"
DEFAULT_INTERIM_ECON = ROOT / "data" / "interim" / "econ_explorer_outputs.json"
DEFAULT_PROCESSED_DIR = ROOT / "data" / "processed"
DEFAULT_PLANS_XLSX = ROOT / "data" / "raw" / "ai2040" / "plans_comparison.xlsx"


def explorer_series(path: Path) -> pl.DataFrame:
    econ = json.loads(path.read_text(encoding="utf-8"))
    rows = pl.from_dicts(
        [
            {"series": key, **payload["meta"], **row}
            for key, payload in econ.items()
            for row in payload["rows"]
        ],
        infer_schema_length=None,
    )
    # The Explorer omits world wages and default-world UBI; retain the CSV's zero convention.
    wage = pl.col("wage_per_worker").fill_null(0.0)
    ubi = pl.col("ubi_per_person").fill_null(0.0)
    aid = pl.col("foreign_aid_in_us") + pl.col("foreign_aid_in_china")
    gdp = pl.col("Y")
    pop = pl.col("WorkingAgePop")
    return rows.select(
        "series", "preset", "region", "year",
        gdp_usd=pl.format("{:.3e}", gdp),
        working_age_pop=pop.cast(pl.Int64),
        participation_rate=pl.col("participation_rate"),
        human_share=pl.col("human_cog_share") + pl.col("human_phys_share"),
        capital_share=pl.col("capital_share"),
        ai_robot_share=pl.col("ai_share") + pl.col("robot_share"),
        wage_per_adult_usd=pl.format("{:.2f}", wage),
        ubi_per_adult_usd=pl.format("{:.2f}", ubi),
        ubi_share_of_gdp=pl.when(gdp > 0).then(ubi * pop / gdp).otherwise(0.0),
        foreign_aid_share_of_gdp=pl.when(gdp > 0).then(aid / gdp).otherwise(0.0),
        transfer_share_of_adult_income=pl.when(wage + ubi > 0).then(ubi / (wage + ubi)).otherwise(0.0),
        cap_trade_tax_usd=pl.format("{:.3e}", pl.col("cap_trade_tax")),
        singularity_cutoff=pl.col("singularity_cutoff").cast(pl.Int64),
    )


def plan_risks(path: Path) -> pl.DataFrame:
    """Authors' median-implementation estimates from the 'Comparing possible plans' supplement."""
    sheet = openpyxl.load_workbook(path, read_only=True, data_only=True)["All info (for scraping)"]
    cells = {}
    for row in sheet.iter_rows(values_only=True):
        if row and row[0] in ("power", "p_align", "p_great_given_align"):
            cells[row[0], row[1]] = row
    pct = lambda v: float(str(v).rstrip("%")) / (100 if str(v).endswith("%") else 1)
    rows = []
    for plan in ["a", "b", "cplus", "c", "d"]:
        # Only B, C and D state P(extreme concentration of power | alignment), in the rationale text.
        note = cells["p_great_given_align", plan][8] or ""
        cop = re.search(r"P\(extreme COP \| alignment\)(?: in Plan \S+)? is (\d+)%", note)
        rows.append(dict(
            plan=plan,
            p_align=pct(cells["p_align", plan][6]),
            p_cop_given_align=int(cop[1]) / 100 if cop else None,
            power_score=int(cells["power", plan][7]),
            power_note=cells["power", plan][8],
        ))
    frame = pl.DataFrame(rows).with_columns(
        p_misaligned=1 - pl.col("p_align"),
        p_extreme_cop=pl.col("p_align") * pl.col("p_cop_given_align"),
    )
    assert frame.filter(pl.col("plan").is_in(["b", "c", "d"]))["p_cop_given_align"].null_count() == 0
    return frame


def build_processed(raw_xlsx: Path, interim_econ: Path, out_dir: Path) -> None:
    hist = load_turchin_historical(raw_xlsx)
    fields = ["year", "rel_wage", "urb", "a20", "elite", "epsilon", "debt", "distrust", "psi"]
    historical = pl.DataFrame({field: hist[field] for field in fields})
    series = explorer_series(interim_econ)
    out_dir.mkdir(parents=True, exist_ok=True)
    risks = plan_risks(DEFAULT_PLANS_XLSX)
    for name, frame in [("turchin_historical", historical), ("econ_explorer_series", series), ("plan_risks", risks)]:
        path = out_dir / f"{name}.csv"
        frame.write_csv(path, float_precision=6, line_terminator="\r\n")
        print(f"Wrote {path} ({frame.height} rows)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-xlsx", type=Path, default=DEFAULT_RAW_XLSX)
    parser.add_argument("--interim-econ", type=Path, default=DEFAULT_INTERIM_ECON)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_PROCESSED_DIR)
    args = parser.parse_args()
    build_processed(args.raw_xlsx, args.interim_econ, args.out_dir)


if __name__ == "__main__":
    main()

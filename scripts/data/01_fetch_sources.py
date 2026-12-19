"""Stage 1 of data DAG: fetch immutable upstream sources and record SHA-256 manifest.

Run via `just fetch`. Existing raw files in data/raw/ are preserved unless --force is passed.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html as html_lib
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"

SOURCES = [
    {
        "relpath": "ai2040/economics-of-plan-a.md",
        "url": "https://ai-2040.com/supplements/economics-of-plan-a",
        "kind": "html_to_md",
    },
    {
        "relpath": "ai2040/comparing-possible-plans.md",
        "url": "https://ai-2040.com/supplements/comparing-possible-plans",
        "kind": "html_to_md",
    },
    {
        "relpath": "ai2040/plans_comparison.xlsx",
        "url": "https://docs.google.com/spreadsheets/d/1FDyYPky6VeIs81ujssgQKyv-yIZc8iOZQrZv6KlJCNk/export?format=xlsx",
        "kind": "binary",
    },
    {
        "relpath": "ai2027/ai-2027-main.md",
        "url": "https://ai-2027.com/",
        "kind": "html_to_md",
    },
    {
        "relpath": "ai2027/ai-2027-race.md",
        "url": "https://ai-2027.com/race",
        "kind": "html_to_md",
    },
    {
        "relpath": "ai2027/ai-2027-slowdown.md",
        "url": "https://ai-2027.com/slowdown",
        "kind": "html_to_md",
    },
]

STATIC_SOURCES = [
    {
        "relpath": "turchin2020/PSI2020.R",
        "url": "https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0237458 (S1 File)",
    },
    {
        "relpath": "turchin2020/PSImodel2020.xlsx",
        "url": "https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0237458 (S1 File)",
    },
    {
        "relpath": "ai2040/ai-2040-plan-a.md",
        "url": "https://ai-2040.com/AI-2040.pdf (extracted text)",
    },
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def html_to_markdown(raw_html: str, title: str, url: str) -> str:
    clean = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw_html, flags=re.S | re.I)
    clean = re.sub(r"<(br|p|div|h[1-6]|li|tr)[^>]*>", "\n", clean, flags=re.I)
    clean = re.sub(r"<[^>]+>", " ", clean)
    clean = html_lib.unescape(clean)
    clean = re.sub(r"[ \t]+", " ", clean)
    clean = re.sub(r"\n{3,}", "\n\n", clean).strip()
    return f"# {title}\n\n> Source: {url}\n\n{clean}\n"


def fetch_one(src: dict, force: bool) -> None:
    dest = RAW_DIR / src["relpath"]
    if dest.exists() and not force:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(src["url"], headers={"User-Agent": "Mozilla/5.0"})
    raw = urllib.request.urlopen(req, timeout=30).read()
    if src["kind"] == "binary":
        dest.write_bytes(raw)
    else:
        text = html_to_markdown(raw.decode("utf-8", "replace"), dest.stem, src["url"])
        dest.write_text(text, encoding="utf-8")


def write_manifest() -> Path:
    entries = []
    all_specs = STATIC_SOURCES + [{"relpath": s["relpath"], "url": s["url"]} for s in SOURCES]
    for spec in all_specs:
        p = RAW_DIR / spec["relpath"]
        if p.exists():
            entries.append(
                {
                    "path": f"data/raw/{spec['relpath']}",
                    "url": spec["url"],
                    "bytes": p.stat().st_size,
                    "sha256": sha256_file(p),
                }
            )
    interim_econ = ROOT / "data" / "interim" / "econ_explorer_outputs.json"
    if interim_econ.exists():
        entries.append(
            {
                "path": "data/interim/econ_explorer_outputs.json",
                "url": "https://ai-2040.com/econ-explorer/index.html (exported via scripts/data/02_export_econ_explorer.mjs)",
                "bytes": interim_econ.stat().st_size,
                "sha256": sha256_file(interim_econ),
            }
        )
    manifest = {
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "files": entries,
    }
    out = RAW_DIR / "manifest.json"
    out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="Re-download files that already exist")
    parser.add_argument("--manifest-only", action="store_true", help="Only refresh manifest.json from local files")
    args = parser.parse_args()

    if not args.manifest_only:
        for src in SOURCES:
            fetch_one(src, force=args.force)
    manifest_path = write_manifest()
    print(f"Wrote {manifest_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Split full SACX CSVs into chunks sized to fit within SLURM's 72h walltime.

Reads existing data/{seg}/{pos}/{lang}.csv files and writes
data/{seg}/{pos}/{lang}_c{k}.csv for each chunk k.

Prints new param-grid-antti.txt rows to stdout (6 TAB-separated columns):
    model_path  seg_type  position  lang  sacx_lang  chunk_id

Usage (from sacx-antti project dir):
    python3 make_chunks.py [--source-data-n-chunks N] [--dry-run] > param-grid-antti.txt

Run without --source-data-n-chunks first (segmented files only) to generate the
bulk of the grid. Add source_data rows after the source_data timing test.
"""

import argparse
import csv
import math
import os
import sys

csv.field_size_limit(10**7)

_WORK = os.environ.get("WORK", "/scratch/project_462001491/tlundber")
MODEL = f"{_WORK}/models/bge-m3-retromae_2048"
WORKDIR = f"{_WORK}/projects/sacx-antti"

# All 24 (seg_type, position, lang, sacx_lang) combos — order matches kws grid
COMBOS = [
    ("halves",      "beginning", "eng", "en"),
    ("halves",      "beginning", "fin", "fi"),
    ("halves",      "beginning", "fra", "fr"),
    ("halves",      "end",       "eng", "en"),
    ("halves",      "end",       "fin", "fi"),
    ("halves",      "end",       "fra", "fr"),
    ("pars",        "beginning", "eng", "en"),
    ("pars",        "beginning", "fin", "fi"),
    ("pars",        "beginning", "fra", "fr"),
    ("pars",        "end",       "eng", "en"),
    ("pars",        "end",       "fin", "fi"),
    ("pars",        "end",       "fra", "fr"),
    ("thirds",      "beginning", "eng", "en"),
    ("thirds",      "beginning", "fin", "fi"),
    ("thirds",      "beginning", "fra", "fr"),
    ("thirds",      "middle",    "eng", "en"),
    ("thirds",      "middle",    "fin", "fi"),
    ("thirds",      "middle",    "fra", "fr"),
    ("thirds",      "end",       "eng", "en"),
    ("thirds",      "end",       "fin", "fi"),
    ("thirds",      "end",       "fra", "fr"),
    ("source_data", "fulltext",  "eng", "en"),
    ("source_data", "fulltext",  "fin", "fi"),
    ("source_data", "fulltext",  "fra", "fr"),
]

# Chunk counts for segmented files (measured throughput):
#   English ~2.8 s/doc → 4 chunks ≈ 18h each  (23K docs/chunk)
#   Finnish ~13.6 s/doc → 10 chunks ≈ 35h each (9.3K docs/chunk)
#   French  ~2.8 s/doc (estimated) → 4 chunks ≈ 18h each
# 21 segmented combos → 126 tasks; safely under MaxSubmit=210.
N_CHUNKS_SEGMENTED = {"eng": 4, "fin": 10, "fra": 4}

# Chunk counts for source_data (100K docs each; measured/estimated throughput):
#   English ~8.2 s/doc (measured) → 5 chunks ≈ 46h each (20K docs/chunk)
#   Finnish throughput unknown — run sl-time-sourcedata-fin.bash first
#   French  assumed similar to English → 5 chunks
# Set via --source-data-n-chunks-{eng,fin,fra}; omit a lang to skip it.
N_CHUNKS_SOURCE_DATA_DEFAULT = {"eng": 5, "fra": 5}  # fin TBD


def count_rows(path: str) -> int:
    with open(path, newline="", encoding="utf-8") as f:
        return sum(1 for _ in csv.reader(f, delimiter="\t"))


def write_chunk(src: str, dst: str, offset: int, limit: int) -> int:
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    written = 0
    with open(src, newline="", encoding="utf-8") as fin, \
         open(dst, "w", newline="", encoding="utf-8") as fout:
        reader = csv.reader(fin, delimiter="\t")
        writer = csv.writer(fout, delimiter="\t")
        for i, row in enumerate(reader):
            if i < offset:
                continue
            if i >= offset + limit:
                break
            writer.writerow(row)
            written += 1
    return written


def main():
    ap = argparse.ArgumentParser(description="Split SACX CSVs into walltime-fitting chunks")
    ap.add_argument("--source-data-n-chunks-eng", type=int, default=None,
                    help="Chunks for source_data/eng (default 5; omit to skip)")
    ap.add_argument("--source-data-n-chunks-fin", type=int, default=None,
                    help="Chunks for source_data/fin (no default — run timing test first)")
    ap.add_argument("--source-data-n-chunks-fra", type=int, default=None,
                    help="Chunks for source_data/fra (default 5; omit to skip)")
    ap.add_argument("--dry-run", action="store_true",
                    help="Print grid rows and stats without writing any files")
    args = ap.parse_args()

    source_data_n_chunks = {
        "eng": args.source_data_n_chunks_eng or N_CHUNKS_SOURCE_DATA_DEFAULT.get("eng"),
        "fin": args.source_data_n_chunks_fin,  # no default — must be explicit
        "fra": args.source_data_n_chunks_fra or N_CHUNKS_SOURCE_DATA_DEFAULT.get("fra"),
    }

    grid_rows = []

    for seg_type, position, lang, sacx_lang in COMBOS:
        src = f"{WORKDIR}/data/{seg_type}/{position}/{lang}.csv"

        if not os.path.exists(src):
            print(f"SKIP (missing): {src}", file=sys.stderr)
            continue

        if seg_type == "source_data":
            n_chunks = source_data_n_chunks.get(lang)
            if n_chunks is None:
                print(f"SKIP (n_chunks not set for source_data/{lang}): {src}", file=sys.stderr)
                continue
        else:
            n_chunks = N_CHUNKS_SEGMENTED[lang]

        total = count_rows(src)
        chunk_size = math.ceil(total / n_chunks)
        print(f"  {seg_type}/{position}/{lang}: {total} docs → {n_chunks}×{chunk_size} chunks", file=sys.stderr)

        for k in range(n_chunks):
            offset = k * chunk_size
            actual_limit = min(chunk_size, total - offset)
            if actual_limit <= 0:
                break
            dst = f"{WORKDIR}/data/{seg_type}/{position}/{lang}_c{k}.csv"
            if not args.dry_run:
                n = write_chunk(src, dst, offset, actual_limit)
                print(f"    c{k}: {dst} ({n} docs)", file=sys.stderr)
            else:
                print(f"    c{k}: {dst} ({actual_limit} docs) [dry-run]", file=sys.stderr)
            grid_rows.append(f"{MODEL}\t{seg_type}\t{position}\t{lang}\t{sacx_lang}\t{k}")

    for row in grid_rows:
        print(row)

    print(f"\nTotal grid rows: {len(grid_rows)}", file=sys.stderr)


if __name__ == "__main__":
    main()

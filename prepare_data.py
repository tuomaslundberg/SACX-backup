"""
Convert _exploded.jsonl files to the CSV format expected by SACX explain-only.py.

Input format:  {"text": "...", "url": "..."}  (one JSON object per line)
Output format: labels,text  CSV with placeholder labels

Usage:
    python3 prepare_data.py --input <path>.jsonl --output <path>.csv [--limit N]
"""

import argparse
import csv
import json
import sys


def convert(input_path: str, output_path: str, limit: int | None = None) -> int:
    written = 0
    with open(input_path, encoding="utf-8") as fin, \
         open(output_path, "w", newline="", encoding="utf-8") as fout:
        # TAB delimiter: matches SACX default (--delimiter '\t'); web text rarely contains tabs.
        # No header row: column_names=['labels','text'] is passed to load_dataset explicitly.
        # Label 'IN': plain string so wrap_preprocess keeps it after replace/split/filter.
        writer = csv.writer(fout, delimiter="\t")
        for i, line in enumerate(fin):
            if limit is not None and written >= limit:
                break
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                print(f"Warning: skipping malformed JSON on line {i + 1}", file=sys.stderr)
                continue
            text = obj.get("text", "").strip()
            if not text:
                continue
            writer.writerow(["IN", text])
            written += 1
    return written


def main():
    parser = argparse.ArgumentParser(description="Convert exploded JSONL to SACX CSV")
    parser.add_argument("--input", required=True, help="Input .jsonl path")
    parser.add_argument("--output", required=True, help="Output .csv path")
    parser.add_argument("--limit", type=int, default=None, help="Max documents to write")
    args = parser.parse_args()

    n = convert(args.input, args.output, args.limit)
    print(f"Wrote {n} documents to {args.output}")


if __name__ == "__main__":
    main()

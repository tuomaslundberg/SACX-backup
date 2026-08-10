#!/usr/bin/env python3
"""
Pervasive vs. position-specific SACX keywords across document thirds.

For each language x main register, compare the stable keyword lists of the three
document thirds (beginning / middle / end):
  - pervasive          = token stable in ALL three segments
  - partial            = stable in exactly two
  - position-specific  = stable in exactly one

Cross-checks the pervasive set against the full-document (source_data/fulltext)
keyword list, which is the strongest available evidence of a register-level
(rather than position-level) signal.
"""
import pandas as pd
from pathlib import Path
import sys

BASE = Path("/scratch/project_462001491/tlundber/projects/sacx-antti/keywords/antti-seg")
MAIN = ["IN", "NA", "OP", "HI", "IP", "MT", "SP", "ID", "LY"]
LANGS = ["en", "fi", "fr"]
POS = ["beginning", "middle", "end"]
COLS = ["token", "score_mean", "score_std", "source_number"]
CAP = 200  # save_n


def load(seg, pos, lang, label):
    f = BASE / seg / pos / "style-all" / "threshold-04" / lang / f"{lang}_{label}_stable.csv"
    if not f.exists():
        return None
    try:
        df = pd.read_csv(f, usecols=COLS)
    except (ValueError, pd.errors.EmptyDataError):
        return None
    if df.empty:
        return df
    df = df.dropna(subset=["token"])
    df["token"] = df["token"].astype(str).str.strip()
    df = df[df["token"] != ""]
    return df.drop_duplicates(subset=["token"])


out = []
W = out.append
summary_rows = []

for lang in LANGS:
    W(f"\n{'='*78}\n### {lang.upper()}\n{'='*78}")
    for label in MAIN:
        segs = {p: load("thirds", p, lang, label) for p in POS}
        missing = [p for p, d in segs.items() if d is None]
        empty = [p for p, d in segs.items() if d is not None and d.empty]
        if missing or empty:
            W(f"\n-- {label}: SKIPPED (missing: {missing or '-'}, empty: {empty or '-'})")
            summary_rows.append((lang, label, 0, 0, 0, 0, 0.0, 0, False))
            continue

        sets = {p: set(segs[p]["token"]) for p in POS}
        capped = all(len(segs[p]) >= CAP for p in POS)

        pervasive = sets["beginning"] & sets["middle"] & sets["end"]
        counts = {}
        for tok in set().union(*sets.values()):
            counts[tok] = sum(tok in sets[p] for p in POS)
        n_partial = sum(1 for v in counts.values() if v == 2)
        n_specific = sum(1 for v in counts.values() if v == 1)
        union = len(counts)

        # rank pervasive tokens by mean score across the three segments
        score = {}
        for p in POS:
            d = segs[p].set_index("token")["score_mean"]
            for tok in pervasive:
                score.setdefault(tok, []).append(float(d.get(tok, 0.0)))
        ranked = sorted(pervasive, key=lambda t: -sum(score[t]) / len(score[t]))

        # cross-check against full-document keywords
        ft = load("source_data", "fulltext", lang, label)
        ft_set = set(ft["token"]) if ft is not None and not ft.empty else set()
        in_ft = pervasive & ft_set
        ft_rate = 100 * len(in_ft) / len(pervasive) if pervasive else 0.0

        pct = 100 * len(pervasive) / union if union else 0.0
        summary_rows.append((lang, label, len(segs["beginning"]), len(segs["middle"]),
                             len(segs["end"]), len(pervasive), pct, len(in_ft), capped))

        W(f"\n-- {label}  (stable per segment: {len(segs['beginning'])}/{len(segs['middle'])}/{len(segs['end'])}"
          f"{'  [ALL AT 200 CAP]' if capped else ''})")
        W(f"   union {union} | pervasive(3/3) {len(pervasive)} ({pct:.0f}%) | "
          f"partial(2/3) {n_partial} | position-specific(1/3) {n_specific}")
        W(f"   pervasive also in full-doc list: {len(in_ft)}/{len(pervasive)} ({ft_rate:.0f}%)"
          f"{'   [no full-doc list]' if not ft_set else ''}")
        W(f"   PERVASIVE top 25: {', '.join(ranked[:25])}")
        for p in POS:
            only = sorted(t for t in sets[p] if counts[t] == 1)
            d = segs[p].set_index("token")["score_mean"]
            only = sorted(only, key=lambda t: -float(d.get(t, 0.0)))
            W(f"   {p.upper()}-only top 12: {', '.join(only[:12])}")

W(f"\n\n{'='*78}\n### SUMMARY\n{'='*78}")
W(f"{'lang':5} {'reg':4} {'beg':>4} {'mid':>4} {'end':>4} {'perv':>5} {'%':>5} {'inFT':>5} cap")
for r in summary_rows:
    lang, label, b, m, e, p, pct, ift, capped = r
    W(f"{lang:5} {label:4} {b:4} {m:4} {e:4} {p:5} {pct:5.0f} {ift:5} {'Y' if capped else '.'}")

# aggregate pervasiveness per language over non-skipped registers
W("")
for lang in LANGS:
    rows = [r for r in summary_rows if r[0] == lang and r[5] > 0]
    if not rows:
        continue
    W(f"{lang}: mean pervasive share = {sum(r[6] for r in rows)/len(rows):.0f}% "
      f"over {len(rows)} registers; mean full-doc confirmation = "
      f"{sum(100*r[7]/r[5] for r in rows)/len(rows):.0f}%")

text = "\n".join(out)
Path(sys.argv[1]).write_text(text)
print(text)

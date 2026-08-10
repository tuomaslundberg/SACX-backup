import pandas as pd
from pathlib import Path
BASE = Path("/scratch/project_462001491/tlundber/projects/sacx-antti/keywords/antti-seg")
MAIN = ["IN","NA","OP","HI","IP","MT","SP","ID"]
LANGS = ["en","fi","fr"]; POS = ["beginning","middle","end"]
COLS = ["token","score_mean","score_std","source_number"]
def load(pos, lang, label):
    f = BASE/"thirds"/pos/"style-all"/"threshold-04"/lang/f"{lang}_{label}_stable.csv"
    if not f.exists(): return None
    try: df = pd.read_csv(f, usecols=COLS)
    except Exception: return None
    if df.empty: return df
    df = df.dropna(subset=["token"]); df["token"]=df["token"].astype(str).str.strip()
    return df[df["token"]!=""].drop_duplicates(subset=["token"])
print(f"{'lang':5} {'reg':4} {'beg-only':>9} {'mid-only':>9} {'end-only':>9}")
agg = {l:{p:0 for p in POS} for l in LANGS}
for lang in LANGS:
    for label in MAIN:
        segs = {p: load(p,lang,label) for p in POS}
        if any(d is None or d.empty for d in segs.values()): continue
        sets = {p:set(segs[p]["token"]) for p in POS}
        cnt = {}
        for t in set().union(*sets.values()): cnt[t]=sum(t in sets[p] for p in POS)
        only = {p: sum(1 for t in sets[p] if cnt[t]==1) for p in POS}
        for p in POS: agg[lang][p]+=only[p]
        print(f"{lang:5} {label:4} {only['beginning']:9} {only['middle']:9} {only['end']:9}")
print()
for lang in LANGS:
    tot = sum(agg[lang].values())
    print(f"{lang}: beginning-only {agg[lang]['beginning']} ({100*agg[lang]['beginning']/tot:.0f}%), "
          f"middle-only {agg[lang]['middle']} ({100*agg[lang]['middle']/tot:.0f}%), "
          f"end-only {agg[lang]['end']} ({100*agg[lang]['end']/tot:.0f}%)  [n={tot}]")

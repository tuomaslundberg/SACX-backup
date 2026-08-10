"""Emit LaTeX rows: highest-scoring pervasive / beginning-only / end-only keywords (English)."""
import pandas as pd
from pathlib import Path
BASE=Path("/scratch/project_462001491/tlundber/projects/sacx-antti/keywords/antti-seg")
MAIN=["IN","NA","OP","HI","IP","MT","SP","ID"];POS=["beginning","middle","end"]
COLS=["token","score_mean"]
LANG="en"; NP, NB, NE = 6, 4, 4
def scores(pos,label):
    """token -> score_mean, as a plain dict (built once per file)."""
    f=BASE/"thirds"/pos/"style-all"/"threshold-04"/LANG/f"{LANG}_{label}_stable.csv"
    if not f.exists(): return None
    df=pd.read_csv(f,usecols=COLS).dropna(subset=["token"])
    df["token"]=df["token"].astype(str).str.strip()
    df=df[df["token"]!=""]
    return dict(zip(df["token"],df["score_mean"].astype(float)))
def esc(t):
    for a,b in [("\\","\\textbackslash "),("&","\\&"),("%","\\%"),("$","\\$"),
                ("#","\\#"),("_","\\_"),("{","\\{"),("}","\\}")]:
        t=t.replace(a,b)
    return t
flagged=[]
for label in MAIN:
    S={p:scores(p,label) for p in POS}
    if any(d is None or not d for d in S.values()): continue
    cnt={}
    for p in POS:
        for t in S[p]: cnt[t]=cnt.get(t,0)+1
    perv=[t for t,v in cnt.items() if v==3]
    pv=[esc(t) for t in sorted(perv,key=lambda t:-sum(S[p][t] for p in POS)/3)[:NP]]
    def only(p,n):
        c=[t for t in S[p] if cnt[t]==1]
        return [esc(t) for t in sorted(c,key=lambda t:-S[p][t])[:n]]
    bo,eo=only("beginning",NB),only("end",NE)
    for nm,lst,want in [("beg",bo,NB),("end",eo,NE)]:
        if len(lst)<want: flagged.append(f"{label}: only {len(lst)} {nm}-only")
    print(f"{label} & {', '.join(pv)} & {', '.join(bo) or '---'} & {', '.join(eo) or '---'} \\\\")
if flagged: print("% thin cells: "+"; ".join(flagged))

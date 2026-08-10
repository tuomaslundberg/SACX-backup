"""Strict top-N pervasive / beginning-only / end-only keywords per register, all 3 languages."""
import pandas as pd
from pathlib import Path
BASE=Path("/scratch/project_462001491/tlundber/projects/sacx-antti/keywords/antti-seg")
MAIN=["IN","NA","OP","HI","IP","MT","SP","ID"];POS=["beginning","middle","end"]
LANGS=[("en","English"),("fi","Finnish"),("fr","French")];N=10
WATCH={"penis","viagra","sex","sexuelle","porn","casino","casinos","tinder","meetic","dating","cialis","xxx"}
def scores(lang,pos,label):
    f=BASE/"thirds"/pos/"style-all"/"threshold-04"/lang/f"{lang}_{label}_stable.csv"
    if not f.exists(): return None
    df=pd.read_csv(f,usecols=["token","score_mean"]).dropna(subset=["token"])
    df["token"]=df["token"].astype(str).str.strip()
    df=df[df["token"]!=""]
    return dict(zip(df["token"],df["score_mean"].astype(float)))
def esc(t):
    for a,b in [("\\","\\textbackslash "),("&","\\&"),("%","\\%"),("$","\\$"),
                ("#","\\#"),("_","\\_"),("{","\\{"),("}","\\}")]: t=t.replace(a,b)
    return t
flags=[]
out=[]
for lang,name in LANGS:
    rows=[]
    for label in MAIN:
        S={p:scores(lang,p,label) for p in POS}
        if any(d is None or not d for d in S.values()): continue
        cnt={}
        for p in POS:
            for t in S[p]: cnt[t]=cnt.get(t,0)+1
        perv=sorted([t for t,v in cnt.items() if v==3],key=lambda t:-sum(S[p][t] for p in POS)/3)[:N]
        bo=sorted([t for t in S["beginning"] if cnt[t]==1],key=lambda t:-S["beginning"][t])[:N]
        eo=sorted([t for t in S["end"] if cnt[t]==1],key=lambda t:-S["end"][t])[:N]
        for cls,lst in [("pervasive",perv),("beginning-only",bo),("end-only",eo)]:
            hit=WATCH & {w.lower() for w in lst}
            if hit: flags.append(f"{lang}/{label}/{cls}: {sorted(hit)}")
        rows.append(f"{label} & {', '.join(esc(t) for t in perv) or '---'} & "
                    f"{', '.join(esc(t) for t in bo) or '---'} & {', '.join(esc(t) for t in eo) or '---'} \\\\")
    out.append((lang,name,rows))
frag=[]
for lang,name,rows in out:
    frag.append(r"\begin{table*}[t]"); frag.append(r"\centering"); frag.append(r"\footnotesize")
    frag.append(r"\renewcommand{\arraystretch}{1.15}")
    frag.append(r"\begin{tabular}{lp{0.26\textwidth}p{0.26\textwidth}p{0.26\textwidth}}")
    frag.append(r"\toprule")
    frag.append(r"Register & Pervasive (all three segments) & Beginning-only & End-only \\")
    frag.append(r"\midrule")
    for i,r in enumerate(rows):
        if i: frag.append(r"\midrule[0.03em]")   # thin rule delimits wrapped cells
        frag.append(r)
    frag.append(r"\bottomrule")
    frag.append(r"\end{tabular}")
    frag.append(rf"\caption{{{name}: the ten highest-scoring keywords in each class, per main register, ordered by mean SACX importance. No manual selection was applied. LY (Lyrical) is omitted, as its keyword lists are empty.}}")
    frag.append(rf"\label{{tab:kw-{lang}}}"); frag.append(r"\end{table*}"); frag.append("")
Path("appendix-tables.tex").write_text("\n".join(frag))
print("wrote appendix-tables.tex", len(frag), "lines")
print("\n=== WATCHLIST HITS ===")
print("\n".join(flags) if flags else "none")

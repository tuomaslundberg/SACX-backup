import pandas as pd
from pathlib import Path
BASE = Path("/scratch/project_462001491/tlundber/projects/sacx-antti/keywords/antti-seg")
MAIN = ["IN","NA","OP","HI","IP","MT","SP","ID"]
LANGS=["en","fi","fr"]; POS=["beginning","middle","end"]; COLS=["token","score_mean","score_std","source_number"]
CAP=200
def load(seg,pos,lang,label):
    f=BASE/seg/pos/"style-all"/"threshold-04"/lang/f"{lang}_{label}_stable.csv"
    if not f.exists(): return None
    try: df=pd.read_csv(f,usecols=COLS)
    except Exception: return None
    if df.empty: return df
    df=df.dropna(subset=["token"]); df["token"]=df["token"].astype(str).str.strip()
    return df[df["token"]!=""].drop_duplicates(subset=["token"])

rows=[]; absent_tot={p:0 for p in POS}
print(f"{'lang':4} {'reg':4} {'union':>6} {'3/3':>5} {'%':>4} {'2/3':>5} {'%':>4} {'>=2/3':>6} {'1/3':>5} {'%':>4} {'cap':>4}")
for lang in LANGS:
    for label in MAIN:
        segs={p:load("thirds",p,lang,label) for p in POS}
        if any(d is None or d.empty for d in segs.values()): continue
        sets={p:set(segs[p]["token"]) for p in POS}
        capped=all(len(segs[p])>=CAP for p in POS)
        cnt={}
        for t in set().union(*sets.values()): cnt[t]=sum(t in sets[p] for p in POS)
        u=len(cnt); p3=sum(1 for v in cnt.values() if v==3); p2=sum(1 for v in cnt.values() if v==2); p1=sum(1 for v in cnt.values() if v==1)
        # for 2/3 tokens: which segment are they absent from?
        absent={p:0 for p in POS}
        for t,v in cnt.items():
            if v==2:
                for p in POS:
                    if t not in sets[p]: absent[p]+=1; absent_tot[p]+=1
        ft=load("source_data","fulltext",lang,label)
        ftset=set(ft["token"]) if ft is not None and not ft.empty else set()
        atleast2={t for t,v in cnt.items() if v>=2}
        ft2=len(atleast2&ftset)
        rows.append(dict(lang=lang,reg=label,u=u,p3=p3,p2=p2,p1=p1,capped=capped,
                         s3=100*p3/u,s2=100*p2/u,s23=100*(p3+p2)/u,s1=100*p1/u,
                         ft23=100*ft2/len(atleast2) if atleast2 else 0, absent=absent))
        print(f"{lang:4} {label:4} {u:6} {p3:5} {100*p3/u:4.0f} {p2:5} {100*p2/u:4.0f} {100*(p3+p2)/u:6.0f} {p1:5} {100*p1/u:4.0f} {'Y' if capped else '.':>4}")

print()
for lang in LANGS:
    r=[x for x in rows if x["lang"]==lang]
    print(f"{lang}: mean 3/3 {sum(x['s3'] for x in r)/len(r):.0f}%  mean 2/3 {sum(x['s2'] for x in r)/len(r):.0f}%  "
          f"mean >=2/3 {sum(x['s23'] for x in r)/len(r):.0f}%  mean 1/3 {sum(x['s1'] for x in r)/len(r):.0f}%  "
          f"| >=2/3 confirmed in full-doc {sum(x['ft23'] for x in r)/len(r):.0f}%")
print()
print("=== CAP TEST: does the 3/3 -> >=2/3 jump differ for capped vs untruncated registers? ===")
for grp,flag in [("capped (all 3 lists at 200)",True),("untruncated",False)]:
    r=[x for x in rows if x["capped"]==flag]
    if not r: continue
    print(f"  {grp:30} n={len(r):2}  mean 3/3 {sum(x['s3'] for x in r)/len(r):.0f}%  "
          f"mean >=2/3 {sum(x['s23'] for x in r)/len(r):.0f}%  jump +{sum(x['s23']-x['s3'] for x in r)/len(r):.0f} pts")
print()
tot=sum(absent_tot.values())
print("=== For 2/3 keywords, which segment is the missing one? (uniform ~33% each = consistent with cap noise) ===")
for p in POS: print(f"  absent from {p:10} {absent_tot[p]:5} ({100*absent_tot[p]/tot:.0f}%)")

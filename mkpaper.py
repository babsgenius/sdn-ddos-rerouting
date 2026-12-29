import json,numpy as np,re
A=json.load(open("resA.json")); B=json.load(open("resB.json")); Wt=json.load(open("resW.json"))
M=["static","util","dmmd","widest","bottleneck"]; L=["Static","Utilisation-only","DMMD","Widest path","Bottleneck-aware"]
f2=lambda x:"%.2f"%x
T1=[["Attack load","Attack (Mbps)"]+L]
T1=[["Condition"]+L]+[[c]+[f2(A["base"][c][m]["pdr"]) for m in M] for c in ["Normal","Low","Moderate","High"]]
T2=[["Alt. attack (Mbps)"]+L+["Best single∗"]]+[[b]+[f2(A["back"][b][m]["pdr"]) for m in M]+[f2(A["back"][b]["best_single"])] for b in A["back"]]
def row(t,m):
    S=B[t]; g=lambda k:np.mean([s[m][k] for s in S])
    return [L[M.index(m)],f2(g("pdr")),"%.1f"%g("delay"),"%.1f"%g("changes"),"%.1f"%(100*np.mean([s[m]["changes"]>8 for s in S])),
            "%.1f"%(100*np.mean([s[m]["pdr"]<s["static"]["pdr"]-.5 for s in S])) if m!="static" else "–"]
hdr=["Method","PDR (%)","Delay (ms)","Route changes","Frequent switching (%)","Below static (%)"]
T3=[hdr]+[row("Abilene",m) for m in M]; T4=[hdr]+[row("NSFNET",m) for m in M]
rng=np.random.default_rng(1)
def diff(t,a,b):
    d=np.array([s[a]["pdr"]-s[b]["pdr"] for s in B[t]]); bt=d[rng.integers(0,len(d),(10000,len(d)))].mean(1)
    return "%.2f [%.2f, %.2f]"%(d.mean(),*np.percentile(bt,[2.5,97.5])),int((d>.5).sum()),int((d<-.5).sum())
T5=[["Comparison","Abilene: mean [95% CI]","W/L","NSFNET: mean [95% CI]","W/L"]]
for n,a,b in [("DMMD − static","dmmd","static"),("DMMD − utilisation-only","dmmd","util"),("Widest path − DMMD","widest","dmmd"),("Bottleneck-aware − DMMD","bottleneck","dmmd"),("Bottleneck-aware − widest","bottleneck","widest")]:
    x=diff("Abilene",a,b);y=diff("NSFNET",a,b); T5.append([n,x[0],f"{x[1]}/{x[2]}",y[0],f"{y[1]}/{y[2]}"])
T6=[["Method","Abilene: noisy PDR","changes","5 s lag PDR","NSFNET: noisy PDR","changes","5 s lag PDR"]]
for m,l in zip(M,L):
    r=[l]
    for t in B:
        r+= [f2(np.mean([s["noisy"][m]["pdr"] for s in B[t]])),"%.1f"%np.mean([s["noisy"][m]["changes"] for s in B[t]]),f2(np.mean([s["lag5"][m]["pdr"] for s in B[t]]))]
    T6.append(r)
extra={t:{"degraded":sum(s["static"]["pdr"]<99 for s in B[t]),"best":float(np.mean([s["best_fixed"] for s in B[t]]))} for t in B}
json.dump({"T1":T1,"T2":T2,"T3":T3,"T4":T4,"T5":T5,"T6":T6},open("tables.json","w"))
for k,v in json.load(open("tables.json")).items():
    print(k); [print(" | ".join(r)) for r in v]
print(extra, Wt)
print([ (s,{m:A["noise"][f"0.2|{s}"][m][0] for m in M}) for s in (0,10,15)])

import json, numpy as np
from engine import run,METHODS
from topoA import *
R={"base":{},"back":{},"lag":{},"noise":{}}
for name,x in [("Normal",0),("Low",18),("Moderate",32),("High",48)]:
    R["base"][name]={m:run(NET,FLOWS,attack(x),m) for m in METHODS}
for b in [0,4,7,8,10,15,20,30]:
    row={m:run(NET,FLOWS,attack(48,b),m) for m in METHODS}
    a=attack(48,b)
    row["best_single"]=100*max(np.min(np.minimum(1,NET.cap[p]/np.maximum((a+18*p)[p],1e-12))) for p in NET.paths("S","D"))
    R["back"][b]=row
for k in [0,1,2,5,10]: R["lag"][k]={m:run(NET,FLOWS,attack(48),m,lag=k)["pdr"] for m in METHODS}
for s in [0.05,0.1,0.2]:
    for b in [0,10,15]:
        R["noise"][f"{s}|{b}"]={m:[float(np.mean([run(NET,FLOWS,attack(48,b),m,noise=s,seed=i)[k] for i in range(30)])) for k in ("pdr","changes")] for m in METHODS}
json.dump(R,open("resA.json","w"),indent=1)
for k,v in R["base"].items(): print("base",k,{m:(round(v[m]["pdr"],2),round(v[m]["delay"],1),v[m]["changes"]) for m in METHODS})
for k,v in R["back"].items(): print("back",k,{m:(round(v[m]["pdr"],2),v[m]["changes"]) for m in METHODS},round(v["best_single"],2))
for k,v in R["lag"].items(): print("lag",k,{m:round(x,2) for m,x in v.items()})
for k,v in R["noise"].items(): print("noise",k,{m:(round(x[0],2),round(x[1],1)) for m,x in v.items()})

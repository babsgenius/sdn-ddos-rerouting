import json,numpy as np
from multiprocessing import Pool
from engine import run
from expB import TOPO,net,scenario
W={"equal":(1/3,1/3,1/3),"delay":(.5,.25,.25),"queue":(.25,.5,.25),"utilisation":(.25,.25,.5)}
def one(job):
    t,i=job;N=net(t);f,a=scenario(N,20261020+i)
    return t,{k:run(N,f,a,"dmmd",w=v) for k,v in W.items()}
if __name__=="__main__":
    with Pool(2) as p: res=p.map(one,[(t,i) for t in TOPO for i in range(200)],chunksize=4)
    out={t:{k:{"pdr":round(float(np.mean([r[k]["pdr"] for n,r in res if n==t])),2),"changes":round(float(np.mean([r[k]["changes"] for n,r in res if n==t])),2),
        "osc":round(100*float(np.mean([r[k]["changes"]>8 for n,r in res if n==t])),1)} for k in W} for t in TOPO}
    json.dump(out,open("resW.json","w"));print(out)

"""Random multi-flow scenarios on Abilene (11 nodes) and NSFNET (14 nodes)."""
import json, itertools, numpy as np, networkx as nx
from multiprocessing import Pool
from engine import Net,run,METHODS
AB=[(a,b) for a,b in [("SEA","SNV"),("SEA","DEN"),("SNV","LAX"),("SNV","DEN"),("LAX","HOU"),("DEN","KC"),("KC","HOU"),("KC","IND"),
    ("HOU","ATL"),("ATL","IND"),("ATL","WDC"),("IND","CHI"),("CHI","NYC"),("NYC","WDC")]]
NSF=[(1,2),(1,3),(1,8),(2,3),(2,4),(3,6),(4,5),(4,11),(5,6),(5,7),(6,10),(6,14),(7,8),(8,9),(9,10),(9,12),(9,13),(11,12),(11,13),(12,14),(13,14)]
TOPO={"Abilene":AB,"NSFNET":NSF}
def net(name): return Net([(u,v,30,5,1) for u,v in TOPO[name]])
def scenario(N,seed):
    rng=np.random.default_rng(seed); nodes=list(N.G)
    while True:
        flows=[]
        while len(flows)<4:
            s,d=rng.choice(len(nodes),2,replace=False); s,d=nodes[s],nodes[d]
            if not N.G.has_edge(s,d) and (s,d) not in [(f[0],f[1]) for f in flows]:
                flows.append((s,d,float(rng.uniform(5,10))))
        L=sum(f[2]*N.paths(f[0],f[1])[0] for f in flows)
        if (L/N.cap).max()<0.8: break            # no congestion before the attack
    total=float(rng.uniform(30,90)); a=np.zeros(N.m)
    for _ in range(3):
        dst=flows[rng.integers(4)][1]; src=nodes[rng.integers(len(nodes))]
        while src==dst: src=nodes[rng.integers(len(nodes))]
        a+=total/3*N.paths(src,dst)[0]
    return flows,a
def best_fixed(N,flows,a,K=12):
    """Best delivery over all fixed combinations of each flow's K shortest paths."""
    P=[N.paths(s,d)[:K] for s,d,_ in flows]; d=np.array([f[2] for f in flows])
    idx=np.array(list(itertools.product(*[range(len(p)) for p in P])))
    best=0
    for chunk in np.array_split(idx,max(1,len(idx)//4000)):
        M=np.stack([P[k][chunk[:,k]] for k in range(4)],1)          # combos x flows x links
        L=a+(M*d[None,:,None]).sum(1)
        f=np.where(M,np.minimum(1,N.cap/np.maximum(L,1e-12))[:,None,:],np.inf).min(2)
        best=max(best,float((f@d).max()/d.sum()))
    return 100*best
def one(job):
    name,i=job; N=net(name); flows,a=scenario(N,20261020+i)
    r={m:run(N,flows,a,m) for m in METHODS}
    r["best_fixed"]=best_fixed(N,flows,a)
    r["noisy"]={m:run(N,flows,a,m,noise=0.1,seed=i) for m in METHODS}
    r["lag5"]={m:run(N,flows,a,m,lag=5) for m in METHODS}
    return name,r
if __name__=="__main__":
    with Pool(2) as p: res=p.map(one,[(t,i) for t in TOPO for i in range(200)],chunksize=4)
    out={t:[r for n,r in res if n==t] for t in TOPO}
    json.dump(out,open("resB.json","w"))

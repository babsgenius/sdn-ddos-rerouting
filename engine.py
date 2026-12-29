"""Deterministic flow-level simulator: any topology, several legitimate flows, five routing methods."""
import numpy as np, networkx as nx
LAM,DMAX,TRIG_U,TRIG_Q,HYST,HOLD,REC=0.35,100.0,0.80,0.15,0.10,10,15
MARGIN=0.02                      # bottleneck-aware: minimum gain in predicted delivery
METHODS=["static","util","dmmd","widest","bottleneck"]

class Net:
    def __init__(self,edges):    # (u,v,capacity,base_delay,static_cost)
        self.G=nx.Graph()
        for i,(u,v,c,d,s) in enumerate(edges): self.G.add_edge(u,v,i=i,s=s)
        self.cap=np.array([e[2] for e in edges],float); self.base=np.array([e[3] for e in edges],float)
        self.sw=np.array([e[4] for e in edges],float); self.m=len(edges); self.cache={}
    def vec(self,path):
        x=np.zeros(self.m,bool)
        for u,v in zip(path[:-1],path[1:]): x[self.G[u][v]["i"]]=True
        return x
    def paths(self,s,d,exclude=()):
        if (s,d) not in self.cache:
            H=self.G.subgraph([n for n in self.G if not (str(n).startswith("A") and n not in (s,d))])
            P=[p for p in nx.all_simple_paths(H,s,d)]
            M=np.array([self.vec(p) for p in P])
            order=np.lexsort((M.sum(1),M@self.base,M@self.sw))   # static cost, delay, hops
            self.cache[(s,d)]=M[order]
        return self.cache[(s,d)]

def link_state(cap,base,load,prev):
    raw=load/cap; U=LAM*raw+(1-LAM)*prev
    Q=np.minimum(1,.65*np.maximum(0,raw-1)+.35*np.minimum(1,np.maximum(0,raw-.7)/.3))
    D=base*(1+2*np.minimum(1,U)+8*Q)
    return U,Q,D

def run(net,flows,attack,method,T=300,on=(60,240),lag=0,noise=0.0,seed=0,trace=False,w=(1/3,1/3,1/3)):
    """flows: [(src,dst,demand)]; attack: per-link attack load vector (Mbps) while active."""
    rng=np.random.default_rng(seed); cap,base=net.cap,net.base; n=len(flows)
    P=[net.paths(s,d) for s,d,_ in flows]; dem=[f[2] for f in flows]
    home=[0]*n; cur=[0]*n; last=[-10**9]*n; healthy=[None]*n; pend=[None]*n
    ema=np.zeros(net.m); bg_s=[None]*n; changes=0; out=[]; dl=[]; hist=[]
    for t in range(T):
        atk=attack if on[0]<=t<=on[1] else 0*attack
        for k in range(n):
            if pend[k] and t>=pend[k][0]: cur[k]=pend[k][1]; last[k]=t; pend[k]=None; changes+=1
        meas=np.exp(rng.normal(0,noise,net.m)) if noise else 1.0      # link-load measurement error
        def loads():
            L=atk.copy()
            for k in range(n): L=L+dem[k]*P[k][cur[k]]
            return L
        for k in range(n):
            if method=="static": break
            L=loads(); Lm=L*meas; U,Q,D=link_state(cap,base,Lm,ema)
            own=P[k][cur[k]]; d=dem[k]
            bg=np.maximum(0,Lm-d*own)                                 # load other than this flow
            bg_s[k]=bg if bg_s[k] is None else LAM*bg+(1-LAM)*bg_s[k]
            eligible=t-last[k]>=HOLD and pend[k] is None
            new=None
            if method in ("dmmd","util"):
                cost=np.minimum(1,U) if method=="util" else w[0]*np.minimum(1,D/DMAX)+w[1]*Q+w[2]*np.minimum(1,U)
                act=own
                if eligible and (U[act].max()>=TRIG_U or Q[act].max()>=TRIG_Q):
                    c=P[k]@cost; j=int(np.argmin(c))
                    if j!=cur[k] and c[j]<c[cur[k]]*(1-HYST): new=j
                h=P[k][home[k]]
                hu=np.minimum(1.5,U[h]+d/cap[h]).max()
                hq=np.minimum(1,Q[h]+.35*np.maximum(0,(Lm[h]+d)/cap[h]-.7)/.3).max()
                if cur[k]!=home[k]:
                    healthy[k]=(t if healthy[k] is None else healthy[k]) if (hu<TRIG_U and hq<TRIG_Q) else None
                    if new is None and healthy[k] is not None and t-healthy[k]>=REC and eligible:
                        if P[k][home[k]]@cost < (own@cost)*(1-HYST): new=home[k]; healthy[k]=None
            elif eligible:
                M=P[k]
                if method=="widest":          # largest available bandwidth at the bottleneck
                    score=np.where(M,cap-bg_s[k],np.inf).min(1)
                    j=int(np.argmax(score))   # first maximum = cheapest static path
                    ref=score[cur[k]]
                    if score[j]>ref+HYST*max(abs(ref),1.0): new=j
                    elif cur[k]!=home[k] and score[home[k]]>=score[j]-1e-9: new=home[k]
                else:                         # predicted delivery with this flow placed on the path
                    score=np.where(M,np.minimum(1,cap/(bg_s[k]+d)),np.inf).min(1)
                    j=int(np.argmax(score>=score.max()-1e-9))
                    if score[j]>score[cur[k]]+MARGIN: new=j
                    elif cur[k]!=home[k] and score[home[k]]>=score[cur[k]]-1e-9 and score[home[k]]>=1-1e-9: new=home[k]
                if new==cur[k]: new=None
            if new is not None:
                if lag: pend[k]=(t+lag,new)
                else: cur[k]=new; last[k]=t; changes+=1
        L=loads(); U,Q,D=link_state(cap,base,L,ema); ema=U
        frac=[np.minimum(1,cap[P[k][cur[k]]]/np.maximum(L[P[k][cur[k]]],1e-12)).min() for k in range(n)]
        out.append(sum(f*d for f,d in zip(frac,dem))/sum(dem))
        dl.append(sum(D[P[k][cur[k]]].sum()*dem[k] for k in range(n))/sum(dem))
        if trace: hist.append(list(cur))
    w=slice(on[0],on[1]+1) if attack.any() else slice(None)
    r={"pdr":100*float(np.mean(out[w])),"delay":float(np.mean(dl[w])),"changes":changes}
    if trace: r["hist"]=hist; r["series"]=out
    return r

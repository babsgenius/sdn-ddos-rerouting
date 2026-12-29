import json,numpy as np,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from engine import run; from topoA import *
plt.rcParams.update({"font.family":"serif","font.size":9})
M=["static","util","dmmd","widest","bottleneck"]; L=["Static","Utilisation-only","DMMD","Widest path","Bottleneck-aware"]
ST=[("0.5",":","x"),("tab:orange","--","s"),("tab:blue","-","o"),("tab:green","-","^"),("tab:red","--","v")]
A=json.load(open("resA.json")); B=json.load(open("resB.json"))
bs=[0,4,7,8,10,15,20,30]
fig,ax=plt.subplots(1,2,figsize=(6.6,2.7))
for m,l,(c,ls,mk) in zip(M,L,ST):
    ax[0].plot(bs,[A["back"][str(b)][m]["pdr"] for b in bs],color=c,ls=ls,marker=mk,ms=4,label=l)
ax[0].set(xlabel="Attack on alternative corridor (Mbps)",ylabel="PDR (%)",title="(a) Delivery"); ax[0].legend(fontsize=7)
for m,l,(c,ls,_),off in [("dmmd","DMMD",ST[2],0),("widest","Widest path",ST[3],0)]:
    h=run(NET,FLOWS,attack(48,10),m,trace=True)["hist"]
    # 1 = traffic on the alternative corridor
    alt=NET.paths("S","D"); v=NET.vec(["S","R3","R4","D"])
    ax[1].step(range(300),[int((alt[x[0]]==v).all()) for x in h],color=c,ls=ls,label=l,where="post")
ax[1].set(xlabel="Time (s)",title="(b) Active path, 10 Mbps",yticks=[0,1],ylim=(-.1,1.35)); ax[1].set_yticklabels(["Primary","Alternative"]); ax[1].legend(fontsize=7,ncol=2,loc="upper center")
fig.tight_layout(); fig.savefig("f2.png",dpi=250)
fig,ax=plt.subplots(1,2,figsize=(6.6,2.7)); x=np.arange(2); w=.16
for i,(m,l,(c,_,_)) in enumerate(zip(M,L,ST)):
    for a,k in zip(ax,["pdr","changes"]):
        a.bar(x+(i-2)*w,[np.mean([s[m][k] for s in B[t]]) for t in B],w,color=c,label=l)
for a in ax: a.set_xticks(x,list(B))
ax[0].set(ylim=(60,122),ylabel="Mean PDR (%)",title="(a) Delivery (axis starts at 60%)"); ax[0].legend(fontsize=6.5,ncol=2)
ax[1].set(ylabel="Mean route changes per run",title="(b) Route changes")
fig.tight_layout(); fig.savefig("f3.png",dpi=250)

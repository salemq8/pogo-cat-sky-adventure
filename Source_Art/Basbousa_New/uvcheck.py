"""counts texels claimed by two faces, and says whether they lie in one island (bad projection) or two (bad packing)"""
import numpy as np, json
from collections import Counter
D=np.load('build/model.npz'); U=np.load('build/uv.npz'); N=1024; own=np.full((N,N),-1); names=json.loads(str(D['names'])); bad=Counter(); tot=0; F=[]
for i,(g,n,_) in enumerate(names):
    if f'{i}_luv' not in U: continue
    uv=U[f'{i}_luv']*N; q=D[f'{i}_q']; k=0; par=list(range(len(q)))
    def find(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    E={}; base=len(F)
    for fi,f in enumerate(q):
        m=4 if f[3]>=0 else 3; P=uv[k:k+m]; k+=m
        for j in range(m):
            a,b=int(f[j]),int(f[(j+1)%m]); key=(min(a,b),max(a,b)); s=tuple(np.round((P[j] if a<b else P[(j+1)%m]),1))+tuple(np.round((P[(j+1)%m] if a<b else P[j]),1))
            if key in E and E[key][1]==s: par[find(fi)]=find(E[key][0])
            else: E[key]=(fi,s)
        for t in ((0,1,2),(0,2,3))[:m-2]:
            a,b,c=P[list(t)]; x0,y0=np.floor(np.minimum(np.minimum(a,b),c)).astype(int); x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int); X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); e=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
            if abs(e)<1e-9: continue
            w1=((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/e; w2=((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/e; s=(w1>.01)&(w2>.01)&(w1+w2<.99); yy,xx=Y[s].astype(int),X[s].astype(int); tot+=len(yy); o=own[yy,xx]
            for v in o[o>=0]: bad[(int(v),base+fi)]+=1
            own[yy,xx]=base+fi
    F+=[(n,base+find(a)) for a in range(len(q))]
same=sum(c for (a,b),c in bad.items() if F[a]==F[b]); two=Counter()
for (a,b),c in bad.items():
    if F[a]!=F[b]: two[(F[a],F[b])]+=c
print('texels',tot,'claimed twice',sum(bad.values()),'inside one island',same,'two islands',two.most_common(3),'islands',len(set(F)))

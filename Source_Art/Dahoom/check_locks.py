"""lists lock ends that stand open above the head (they would show as cut tubes)"""
import numpy as np, dah_shape as S, dah_hair as HH
from scipy.spatial import cKDTree
h=np.load('build/hair.npz'); V=h['locks_v']; meta=h['locks_meta']; off=np.concatenate([[0],np.cumsum(meta[:,0]*meta[:,1])]); F=np.float32; n=0
for k,(m,s) in enumerate(meta):
    R=V[off[k]:off[k+1]].reshape(m,s,3)
    for e,i in (('start',0),('end',m-1)):
        d=S.head(R[i].astype(F)); w=np.ptp(R[i],axis=0).max()
        if d.max()>.0015 and w>.0075: L=HH.LOCKS[k]; c=R[i].mean(0); n+=1; print(k,L['view'],e,'open',round(float(d.max())*1000,1),'mm wide',round(w*1000,1),'at x,y,z',c.round(3),'px front',round(174.3+c[0]/.0038),round(497.5-c[2]/.0038),str(L['pts'][0 if i==0 else -1]))
print(n,'open ends')

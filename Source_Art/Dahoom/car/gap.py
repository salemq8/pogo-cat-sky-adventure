# gap between Dahoom (all clips, body turned) and the parked car for different places of the car; Dahoom looks along -y, his left is +x
import numpy as np, sys
from scipy.spatial import cKDTree
B='E:/PogoCat/Source_Art/Dahoom/car/build/'; h=np.load(B+'him.npz'); m=np.load(B+'model.npz',allow_pickle=True)
V=np.concatenate([m[k] for k in m.files if k.endswith('_v')]).astype(float); 
if np.abs(V).max()>50: V=V*.0062
R=lambda a:np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
print('car',V.min(0).round(2),V.max(0).round(2)); V=V[(V[:,1]<1.2)&(V[:,2]<1.9)]; V=np.unique(np.round(V/.01).astype(int),axis=0)*.01
H={k:np.unique(np.round(h[k][::2]/.03).astype(int),axis=0)*.03 for k in h.files}
still=np.concatenate([H[k] for k in ('Idle','Neutral','Rock','Laugh')]); act=np.concatenate([H[k] for k in ('Back','Hold','Offer','Lean')])
cars=[(2.55,2.35,34),(2.4,2.1,34),(2.4,1.9,34),(2.3,1.9,34),(2.3,1.7,34),(2.4,1.7,34),(2.4,1.9,28),(2.5,1.8,40)]
for s,b,t in cars:
    a=np.radians(t); C=V@R(-a if False else a).T   # nose (-y) turned towards his right (-x): see below
    best=None
    for sign in (1,-1):
        C=V@R(sign*a).T+np.array([s,b,0]); nose=(np.array([0,-2.24,0])@R(sign*a).T+np.array([s,b,0]))
        if best is None or nose[0]<best[1][0]: best=(C,nose)
    C,nose=best; T=cKDTree(C); g=lambda P,w:[round(float(T.query(P@R(np.radians(y)).T,distance_upper_bound=3)[0].min()),2) for y in w]
    yy=range(-180,180,30); print((s,b,t),'nose',nose.round(2),'still',dict(zip(yy,g(still,yy))),'offer',dict(zip(yy,g(act,yy))))

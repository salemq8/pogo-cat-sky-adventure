"""touch.py : where the driver touches or cuts into the car (Blender). For every pose file: triangles of the car that cross his skin, by part and place.
blender -b --factory-startup -P touch.py -- driver_seated.npz driver_left.npz …"""
import bpy, sys, os, numpy as np
from mathutils.bvhtree import BVHTree
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from size import BACK,UP
D=np.load(os.path.join(H,'race.npz')); C=[(k,D[k+'_v'],D[k+'_t']) for k in ('Paint','Trim','Dark')]; cab=np.load(os.path.join(H,'cabin_parts.npz')) if os.path.exists(os.path.join(H,'cabin_parts.npz')) else None
for f in sys.argv[sys.argv.index('--')+1:]:
    d=np.load(os.path.join(H,f)); v=d['v'].astype(float)+[0,BACK,UP]; t=d['t']; A=BVHTree.FromPolygons(v.tolist(),t.tolist()); print('==',f)
    for k,cv,ct in C:
        q=cv[ct]; near=((q.max(1)>v.min(0))&(q.min(1)<v.max(0))).all(1); ct=ct[near]
        if not len(ct): continue
        ov=np.array(A.overlap(BVHTree.FromPolygons(cv.tolist(),ct.tolist()))).reshape(-1,2)
        if not len(ov): print('  ',k,'free'); continue
        p=v[t[ov[:,0]]].mean(1); lab=np.round(p/.09).astype(int); u,i,n=np.unique(lab,axis=0,return_inverse=True,return_counts=True); print('  ',k,len(ov),'crossings')
        for j in np.argsort(-n)[:14]: w=p[i.reshape(-1)==j]; print('     %4d  x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f'%(n[j],w[:,0].min(),w[:,0].max(),w[:,1].min(),w[:,1].max(),w[:,2].min(),w[:,2].max()))

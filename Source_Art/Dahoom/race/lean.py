"""lean.py : the same check as touch.py while he leans, nods and turns his head as in KartDriverRig.Pose (spine ±5 nod, +4 forward, chest ±7 sideways, head ±26 turn ±5 tilt)
blender -b --factory-startup -P lean.py -- driver_seated.npz …"""
import bpy, sys, os, numpy as np
from math import radians, sin, cos
from mathutils.bvhtree import BVHTree
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from size import BACK,UP
D=np.load(os.path.join(H,'race.npz')); C=[(k,D[k+'_v'],D[k+'_t']) for k in ('Paint','Trim','Dark')]
def rot(ax,a):
    c,s=cos(radians(a)),sin(radians(a)); return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
def turn(v,w,piv,ax,a): return v+w[:,None]*((v-piv)@rot(ax,a).T+piv-v)
smooth=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
for f in sys.argv[sys.argv.index('--')+1:]:
    d=np.load(os.path.join(H,f)); v0=d['v'].astype(float); t=d['t']; worst={}
    # weights: trunk from the hips up, arms less because the hands stay on the wheel, head above the neck
    hip=np.array([0,.145,.445]); neck=np.array([0,.12,.86]); trunk=smooth(v0[:,2],.47,.72)*(1-smooth(-v0[:,1],.02,.17)*(v0[:,2]<.90)); head=smooth(v0[:,2],.86,.93)
    for lean in (-7,0,7):
        for nod in (-5,0,5):
            for yaw in (-26,0,26):
                v=turn(v0,head,neck,'z',yaw); v=turn(v,head,neck,'y',np.sign(lean)*5); v=turn(v,trunk,hip,'x',nod); v=turn(v,trunk,hip,'y',lean); v=v+[0,BACK,UP]; A=BVHTree.FromPolygons(v.tolist(),t.tolist())
                for k,cv,ct in C:
                    q=cv[ct]; near=((q.max(1)>v.min(0))&(q.min(1)<v.max(0))).all(1)
                    if not near.any(): continue
                    ov=np.array(A.overlap(BVHTree.FromPolygons(cv.tolist(),ct[near].tolist()))).reshape(-1,2)
                    if len(ov): p=v[t[ov[:,0]]].mean(1); worst[(k,lean,nod,yaw)]=(len(ov),p.min(0).round(2).tolist(),p.max(0).round(2).tolist())
    print('==',f,'free in all 27' if not worst else ''); [print('   ',k,w) for k,w in sorted(worst.items(),key=lambda q:-q[1][0])[:12]]

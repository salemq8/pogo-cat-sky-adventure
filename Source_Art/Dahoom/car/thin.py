"""thin.py : bed of the head lamps welded for the reduction in Blender -> build/weld.npz"""
import numpy as np, car_shape as S
from car_parts import weld
M=np.load(S.B('more.npz')); o={}
for k in ('lamp_dark',):
    v,t=weld(M[k+'_v'].astype(float),M[k+'_t']); o[k+'_v']=v.astype(np.float32); o[k+'_t']=t.astype(np.int32)
F=np.load(S.B('fine.npz')); o.update({k:F[k] for k in F.files}); np.savez(S.B('fine_all.npz'),**o); print({k:len(o[k]) for k in o if k.endswith('_v')})

"""cut_all.py [voxel] : fine bodywork with its openings (before the walls) and the cut-out panes -> build/fine.npz (half car)"""
import sys, time, numpy as np, car_shape as S, car_parts as P
from car_parts import clip, OPEN, nrm, bodywork
F=np.float32; h=float(sys.argv[1]) if len(sys.argv)>1 else 2.0; t0=time.time(); v,t=bodywork(h); o={}
s=np.where(v[:,0]>107,S.arches(*v.T),99.); v,t,_=clip(v,t,-s); body=(v,t)
for k,q in OPEN.items():
    s=q['s'](body[0],nrm(body[0])); pv,pt,_=clip(*body,s); o[k]=(pv,pt); bv,bt,_=clip(*body,-s); body=(bv,bt)
o['body']=body
a,b=S.mesh(S.mirror,(112,-100,170),(186,-34,214),1.4); a=P.onto(S.mirror,a,3); g=np.where(a[:,1]>-52,P.pdist(P.MGL,a[:,0],a[:,2]),9.); o['mirror']=clip(a,b,-g)[:2]; o['mglass']=clip(a,b,g)[:2]
a,b=S.mesh(S.fin,(-15,130,244),(15,192,274),1.3); o['fin']=(P.onto(S.fin,a,3),b)
np.savez(S.B('fine.npz'),**{k+'_v':q[0].astype(F) for k,q in o.items()},**{k+'_t':q[1].astype(np.int32) for k,q in o.items()}); print('%.1f s'%(time.time()-t0),{k:len(q[0]) for k,q in o.items()})

"""assemble.py : body (parts_rough.npz) + every other part (more.npz) as one half model with its four wheels in place -> build/all.npz (for carview.py parts=all)"""
import numpy as np, car_shape as S
F=np.float32; a=np.load(S.B('parts_rough.npz')); m=np.load(S.B('more.npz')); P=[(a['v'],a['t'],a['n'],a['c'],a['g'])]; HUB=151.
for k in ('lamp_light','lamp_dark','grille','detail','reflect','mirror','mirror_glass','fin'): P.append(tuple(m[k+'_'+q] for q in 'vtncg'))
for y,c in ((S.WF,'cal_f'),(S.WR,'cal_r')):
    for k in ('wheel',c): P.append((m[k+'_v']+[HUB,y,S.WZ],)+tuple(m[k+'_'+q] for q in 'tncg'))
P=[p for p in P if len(p[0])]; mir=np.array([-1.,1,1]); P+=[(p[0]*mir,p[1][:,::-1],p[2]*mir,p[3],p[4]) for p in P]; P.append(tuple(m['centre_'+q] for q in 'vtncg'))
off=np.cumsum([0]+[len(p[0]) for p in P]); np.savez(S.B('all.npz'),v=np.concatenate([p[0] for p in P]).astype(F),t=np.concatenate([p[1]+o for p,o in zip(P,off)]).astype(np.int32),n=np.concatenate([p[2] for p in P]).astype(F),c=np.concatenate([p[3] for p in P]).astype(F),g=np.concatenate([p[4] for p in P]).astype(F),whole=1); print('all',off[-1])

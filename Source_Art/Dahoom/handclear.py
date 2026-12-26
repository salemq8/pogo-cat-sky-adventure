"""how far the fists, cuffs and forearms sit from the back of the sweater in a pose: negative = inside"""
import json, sys, numpy as np, dah_pose as DP, dah_clips as DC
from scipy.spatial import cKDTree
D=np.load('build/model.npz'); B=json.loads(str(D['bones'])); BL=list(B); DP.setup(B); N=json.loads(str(D['names'])); ix={n:i for i,(g,n,s) in enumerate(N)}
arm=[j for j,b in enumerate(BL) if b[:-2] in('upperarm','uptwist','elbow','lowerarm','lowtwist','wrist','hand','deltoid')]
def nrm(v,q):
    a=np.cross(v[q[:,1]]-v[q[:,0]],v[q[:,2]]-v[q[:,0]]); n=np.zeros_like(v)
    for k in range(3): np.add.at(n,q[:,k],a)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def look(f,t):
    p=DP.Pose(); getattr(DC,f)(p,t); G=lambda n:(p.skin(D[f'{ix[n]}_v'].astype(float),D[f'{ix[n]}_w']),D[f'{ix[n]}_q'],D[f'{ix[n]}_w']); v,q,w=G('sweater'); body=w[:,arm].sum(1)<.02; nn=nrm(v,q); bv=[v[body]]; bn=[nn[body]]
    for n in ('hem','trousers'): a,qq,_=G(n); bv.append(a); bn.append(nrm(a,qq))
    bv,bn=np.concatenate(bv),np.concatenate(bn); T=cKDTree(bv); r=[]
    for n in ('handR','handL','cuffR','cuffL'): a,_,_=G(n); d,j=T.query(a); s=((a-bv[j])*bn[j]).sum(1); r.append(f'{n} {s.min()*1000:.0f}')
    fa=w[:,[j for j,b in enumerate(BL) if b[:-2] in('lowerarm','lowtwist','wrist')]].sum(1)>.9; d,j=T.query(v[fa]); s=((v[fa]-bv[j])*bn[j]).sum(1); r.append(f'forearms {s.min()*1000:.0f}')
    a,_,_=G('handR'); b,_,_=G('handL'); d,_=cKDTree(a).query(b); r.append(f'between fists {d.min()*1000:.0f}'); return ' '.join(r)
if __name__=='__main__':
    for x in sys.argv[1:]: f,_,t=x.partition(':'); print(f'{x:12s}',look(f,float(t or 0)),'mm')

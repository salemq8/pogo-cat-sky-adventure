"""Noni, step 6b: fits the cloth to the sculpted body: drapes the lace scarf over neck and shoulders, lays the strap over chest and back -> build/wear.npz (tables read by noni_gear.py)"""
import numpy as np, os, json
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
import noni_shape as S, noni_model as M
H=os.path.dirname(os.path.abspath(__file__)); B=lambda n:os.path.join(H,'build',n); F=np.float32; D=np.load(B('model.npz')); NB=list(json.loads(str(D['bones']))); V0=D['0_v']; W0=D['0_w']; tree=cKDTree(V0)
sd=lambda p:S.body(np.asarray(p,F).reshape(-1,3)).astype(float)
def grad(p): p=np.asarray(p,float).reshape(-1,3); e=.003; g=np.stack([sd(p+np.eye(3)[i]*e)-sd(p-np.eye(3)[i]*e) for i in range(3)],-1); return g/np.linalg.norm(g,axis=1,keepdims=True)
def skin(p,k=6): d,i=tree.query(p,k=k); w=1/np.maximum(d,1e-4)**2; w/=w.sum(1,keepdims=True); return (W0[i]*w[...,None]).sum(1)
# ---- scarf: every column slides down its neck side and is pushed outwards wherever the body is in the way
NT,NS,LEN=120,45,.090; th=np.arange(NT)*2*np.pi/NT; AX=np.array([0,.1045]); dirs=np.stack([np.cos(th),np.sin(th)],1); r=np.full(NT,.0800); z=np.full(NT,1.3000)-.004*np.sin(th); R=[r.copy()]; Zs=[z.copy()]; ds=LEN/(NS-1); CL=.0085
def pt(r,z): return np.concatenate([AX+dirs*r[:,None],z[:,None]],1)
for k in range(1,NS):
    ang=np.full(NT,np.radians(8+17*k/NS)); ok=np.zeros(NT,bool)
    for _ in range(40):
        nr,nz=r+np.sin(ang)*ds,z-np.cos(ang)*ds; bad=sd(pt(nr,nz))<CL; ang[bad]+=np.radians(2.5)
        if not bad.any(): break
    r,z=nr,nz; r=np.maximum(gaussian_filter1d(r,2.0,mode='wrap'),r); R.append(r.copy()); Zs.append(z.copy())
R=gaussian_filter1d(np.array(R),2.2,axis=1,mode='wrap'); Zs=gaussian_filter1d(np.array(Zs),2.2,axis=1,mode='wrap'); R[3:]=gaussian_filter1d(R,1.5,axis=0)[3:]; pos=np.stack([pt(R[k],Zs[k]) for k in range(NS)])        # (along the drop, around the neck, xyz)
for _ in range(6): c=sd(pos.reshape(-1,3)).reshape(NS,NT); pos+=(np.maximum(CL*.85-c,0)[...,None])*grad(pos).reshape(NS,NT,3)
du=np.roll(pos,-1,1)-np.roll(pos,1,1); dv=np.gradient(pos,axis=0); nor=np.cross(dv,du); nor/=np.linalg.norm(nor,axis=-1,keepdims=True); s=np.sign((nor[...,:2]*dirs[None]).sum(-1)); nor*=s[...,None]
w=skin(pos.reshape(-1,3)); one=np.zeros(len(NB)); one[NB.index('scarf')]=1; f=(np.linspace(0,1,NS)**1.3*.75).repeat(NT)[:,None]; sw=(1-f)*one+f*w; print('scarf r',R[0].min().round(3),R[-1].min().round(3),R[-1].max().round(3),'z',Zs[-1].min().round(3),Zs[-1].max().round(3),'clearance',sd(pos.reshape(-1,3)).min().round(4))
# ---- strap: from the upper ring of the case over the RIGHT shoulder, across the chest to the LEFT hip and back to the lower ring
ax=S.nz(M.CB-M.CA); fw=S.nz(np.array([0,-1,0])-ax*(np.array([0,-1,0])@ax)); RA=M.CA+ax*.052+fw*.0400; RB=M.CB-ax*.052+fw*.0400
ctl=np.array([RA,RA+[.010,-.020,.020],(-.080,.112,1.252),(-.077,.040,1.214),(-.046,.004,1.176),(.000,-.004,1.136),(.046,.0,1.095),(.087,.020,1.052),(.116,.060,1.018),(.130,.115,.998),(.128,.165,.988),RB+[.004,-.016,.004],RB]); c=S.spline(ctl,24); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]); n=110; u=np.linspace(0,L[-1],n); c=np.stack([np.interp(u,L,c[:,i]) for i in range(3)],1); free=np.clip(np.minimum(u,L[-1]-u)/.030,0,1); free=free*free*(3-2*free); OFF=.0042
for _ in range(30): c=c-(grad(c)*(sd(c)-OFF)[:,None])*free[:,None]*.7; q=gaussian_filter1d(c,1.6,axis=0,mode='nearest'); c=c+(q-c)*np.minimum(1,np.minimum(np.arange(n),np.arange(n)[::-1])/4)[:,None]*.8
c=c-(grad(c)*np.minimum(sd(c)-OFF,0)[:,None]); T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); N=grad(c); N=gaussian_filter1d(N,2.5,axis=0,mode='nearest'); N-=T*(N*T).sum(1,keepdims=True); N/=np.linalg.norm(N,axis=1,keepdims=True); X=np.cross(N,T); hw=.0165; K=7; g=np.linspace(-1,1,K); lay=c[:,None]+X[:,None]*(g*hw)[None,:,None]
for _ in range(8): q=sd(lay.reshape(-1,3)).reshape(n,K); lay=lay-(grad(lay).reshape(n,K,3)*np.clip(q-OFF,-.02,.006)[...,None])*free[:,None,None]*.6
lay=gaussian_filter1d(lay,1.2,axis=0,mode='nearest'); q=sd(lay.reshape(-1,3)).reshape(n,K); lay-=grad(lay).reshape(n,K,3)*np.minimum(q-.0030,0)[...,None]
wS=skin(lay.reshape(-1,3)).reshape(n,K,-1); one=np.zeros(len(NB)); one[NB.index('case')]=1; wS=wS*free[:,None,None]+one*(1-free)[:,None,None]; wS=gaussian_filter1d(wS,2,axis=0,mode='nearest'); wS=wS.mean(1,keepdims=True)*.5+wS*.5
i=int(np.argmin(np.linalg.norm(c-np.array([.004,-.004,1.134]),axis=1))); print('strap',round(L[-1],3),'m, clearance',q.min().round(4),'buckle',c[i].round(3))
np.savez(B('wear.npz'),pos=pos,nor=nor,sw=sw.reshape(NS,NT,-1),length=LEN,lay=lay,ln=np.stack([N]*K,1),lw=wS,lt=T,lc=c,buckle=i,RA=RA,RB=RB,bones=json.dumps(NB))

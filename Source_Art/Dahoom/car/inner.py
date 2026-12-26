"""inner.py [fit]: places seen in a straight drawing are put on the model by a ray, then looked up in the three-quarter drawings: how far are they from where they are drawn?  'fit' first refits the four cameras on them and on the outlines"""
import sys, numpy as np, car_shape as S, silfit as F, carfit_cams as CC, carfit as CF
from car_shape import FV, RV, SV
SKIP={('tlI','225'),('tlI','135'),('tlO','225'),('tlO','135'),('sp0','315'),('sp0','045'),('spL0','315'),('spL0','045'),('drT','315'),('drT','045'),('wsT0','315'),('wsT0','045'),('gndF',''),('hdE1','')}
def hit(o,d,fn=S.skin,far=900.,n=451):
    """first point of the bodywork on each ray"""
    t=np.linspace(0,far,n); P=o[:,None]+d[:,None]*t[None,:,None]; f=fn(np.abs(P[...,0]),P[...,1],P[...,2]); k=np.argmax(f<0,1); ok=(f<0).any(1)&(k>0); a,b=t[np.maximum(k-1,0)],t[k]
    for _ in range(14): m=(a+b)/2; q=o+d*m[:,None]; g=fn(np.abs(q[:,0]),q[:,1],q[:,2]); a=np.where(g<0,a,m); b=np.where(g<0,m,b)
    return o+d*((a+b)/2)[:,None],ok
def place():
    X={}
    for n,ob in CF.M.items():
        by={}
        for v,s,u,w in ob: by.setdefault(v,[]).append((s,u,w))
        if '000' in by and n[:2] not in('mi','ro','gn','ws') or n in('wsTC','wsBC'):
            s,u,w=by['000'][0]; x=np.mean([abs(u-385.5)/CC.K for s,u,w in by['000']]) if s else 0; z=np.mean([(447-w)/CC.K for s,u,w in by['000']]); p,ok=hit(np.array([[x,-450.,z]]),np.array([[0,1.,0]]))
        elif '180' in by and n[:2] not in('mi','ro','fi'):
            s,u,w=by['180'][0]; x=np.mean([abs(u-374)/CC.K for s,u,w in by['180']]) if s else 0; z=np.mean([(447.5-w)/CC.K for s,u,w in by['180']]); p,ok=hit(np.array([[x,450.,z]]),np.array([[0,-1.,0]]))
        elif ('090' in by or '270' in by) and n[:2] not in('mi','fi','gn','hu'):
            y=np.mean([382.2-u for s,u,w in by.get('090',[])]+[u-387.2 for s,u,w in by.get('270',[])]); z=np.mean([376.5-w for v in('090','270') for s,u,w in by.get(v,[])]); s=by.get('090',by.get('270'))[0][0]; p,ok=hit(np.array([[0. if s==0 else 260.,y,z if s else 400.]]),np.array([[-1.,0,0]] if s else [[0,0,-1.]]))
        else: continue
        if ok[0]: X[n]=p[0]
    X['hubF']=np.array([188.,S.WF,67]); X['hubR']=np.array([188.,S.WR,67]); return X
def refit(v,X,H,wl=.8,ws=1.0):
    c=CC._C[v].copy(); uv,_=H; ks=[(X[m],s,u,w) for m,ob in CF.M.items() if m in X for vv,s,u,w in ob if vv==v and (m,v) not in SKIP]; P=np.array([p*np.array([s if s else 1,1,1]) for p,s,u,w in ks]); ob=np.array([(u,w) for *_,u,w in ks]); h=np.array([.05,.05,.05,5,5,.5,.5,.002])
    for it in range(5):
        F._C[v]=CC._C[v]=c; o,d,s=F.rays(v,uv); f,p=F.closest(S.whole,o,d); g=F.grad(S.whole,p); g[:,0]*=np.where(p[:,0]<0,-1,1); t=((p-o)*d).sum(1); J=np.zeros((len(uv),8))
        for k in range(8): e=c.copy(); e[k]+=h[k]; F._C[v]=e; o2,d2,_=F.rays(v,uv); J[:,k]=((o2+d2*t[:,None]-p)*g).sum(1)/h[k]
        F._C[v]=c
        def pr(cc): CC._C[v]=cc; return np.stack(CC.project(v,P)[:2],1)
        r0=(pr(c)-ob).ravel(); JL=np.stack([((pr(c+np.eye(8)[k]*h[k])-ob).ravel()-r0)/h[k] for k in range(8)],1); CC._C[v]=c; w=ws/np.sqrt(1+(f/3)**2)/np.sqrt(len(f)); q=wl/np.sqrt(1+(r0/5)**2)/np.sqrt(len(r0)/2)
        A=np.vstack([J*w[:,None],JL*q[:,None],np.diag([1e-4,1e-4,1e-2,3e-5,3e-5,1e-4,1e-4,.3])]); b=-np.concatenate([f*w,r0*q,[0,0,c[2]*1e-2,0,0,0,0,(c[7]-1)*.3]]); st=np.linalg.lstsq(A,b,rcond=None)[0]; c=c+np.clip(st,[-3,-1.5,-1,-400,-400,-20,-20,-.03],[3,1.5,1,400,400,20,20,.03]); c[4]=np.clip(c[4],1100,6000)
    F._C[v]=CC._C[v]=c; return c,np.abs(f).mean(),np.median(np.hypot(*r0.reshape(-1,2).T))
if __name__=='__main__':
    S.tables(); X=place(); PV=['315','045','225','135']
    if 'fit' in sys.argv:
        Z=dict(np.load(S.B('fit.npz')))
        for i,v in enumerate(PV): c,a,b=refit(v,X,F.contour(v,4)); Z['C'][i]=c; print(v,'yaw %.1f pitch %.1f roll %.1f f %.0f dist %.0f shift %.0f %.0f stretch %.3f'%tuple(c),'| outline %.2f places %.1f px'%(a,b))
        np.savez(S.B('fit.npz'),**Z)
    print('place      x      y      z     model minus drawing (px)')
    for n,p in X.items():
        o=[]
        for v,s,u,w in CF.M[n]:
            if v in PV: q=CC.project(v,(p*np.array([s if s else 1,1,1]))[None]); o.append(f'{v}{"RCL"[int(s)+1]}:{q[0][0]-u:+.0f},{q[1][0]-w:+.0f}'+('*' if (n,v) in SKIP else ''))
        print(f'{n:5s} {p[0]:6.0f} {p[1]:6.0f} {p[2]:6.0f}   ','  '.join(o))

"""carsolve.py [rounds]: moves the four three-quarter cameras and bends the height fields a little until the outline of the model lies on the outline of all eight drawings
-> build/fit.npz (cameras) and build/fix.npz (smooth corrections of the tables)"""
import numpy as np, sys, os, time
from scipy.sparse import lil_matrix, csr_matrix, vstack, identity
from scipy.sparse.linalg import lsqr
from scipy.ndimage import map_coordinates
import silfit as F, car_shape as S, carfit_cams as CC, carfit as CF
B=S.B; PV=['315','045','225','135']; ST=['000','180','090','270']; NAMES=list(S.GRID); FX={n:np.load(B('fix.npz'))[n] if os.path.exists(B('fix.npz')) else np.zeros((S.GRID[n][0][2],S.GRID[n][1][2])) for n in NAMES}
Z=np.load(B('fit.npz')); X,names,C=Z['X'],list(Z['names']),Z['C']; H={v:F.contour(v,4) for v in PV+ST}
# places on the corners known from two drawings at once (front or rear view gives x, side view gives y): the running lights and the tail lamps
ON=np.array([(164.5,-272,151),(166,-281,146),(166,-291,141),(165.3,-298,136),(165,-302,131.5),(164.7,-305.5,124.5),(163.7,-309.5,111),(163,-311,100),(162.2,-313,90),(161,-315,75),(159.2,-316.6,56),
 (163,-278.8,149.4),(159.3,-298.4,142.4),(157.7,-305.6,137.4),(157.2,-311.5,130),(156.6,-315.9,113),(156,-317.9,100),(155.2,-319.4,87),(154.3,-321.4,68),(153.6,-322.5,56),
 (142.3,-322.4,130),(142,-326.4,110),(141.3,-328.2,99),(133.5,344,117),(134.3,343,126),(135,341,140),(136,338,160),(147,335.2,119.5),(149.5,330.2,126.5),(152.3,324.2,141.5),(154.5,316.2,160.5),
 (126,-339,46),(143,-335,40),(139.2,340.5,120),(144.8,334.4,120),(141.4,338,140),(147,330.5,140),(143.5,336,157),(148.8,327.5,157),
 # top of the doors and handles: where the three-quarter drawings want them, inside the outline of the front drawing
 (160,-118,169),(154.5,51,180),(147,195,186),(167,18,159),(169.5,161,162),(130,349,72),(68,355,68)],float)
def soft(r,c): return 1/np.sqrt(1+(r/c)**2)
def rebuild(): np.savez(B('fix.npz'),**FX); S.T.clear(); S.tables()
def cams():
    for i,v in enumerate(PV):
        c=C[i].copy(); uv,n=H[v]
        for it in range(3):
            CC._C[v]=c; F._C[v]=c; o,d,s=F.rays(v,uv); f,p=F.closest(S.whole,o,d); g=F.grad(S.whole,p); g[:,0]*=np.sign(p[:,0])+(p[:,0]==0); t=((p-o)*d).sum(1); J=np.zeros((len(uv),8)); h=np.array([.05,.05,.05,5,5,.5,.5,.002])
            for k in range(8): e=c.copy(); e[k]+=h[k]; F._C[v]=e; o2,d2,_=F.rays(v,uv); J[:,k]=((o2+d2*t[:,None]-p)*g).sum(1)/h[k]
            F._C[v]=c; ks=[(names.index(m),s_,u,w) for m,ob in CF.M.items() for vv,s_,u,w in ob if vv==v]; P=X[[a for a,*_ in ks]]*np.array([[1.,1,1]]); P[:,0]*=[1 if s_==0 else s_ for _,s_,*_ in ks]; ob=np.array([(u,w) for *_,u,w in ks]); pr=lambda cc:(CC._C.__setitem__(v,cc),np.stack(CC.project(v,P)[:2],1))[1]; r0=(pr(c)-ob).ravel(); JL=np.stack([((pr(c+np.eye(8)[k]*h[k])-ob).ravel()-r0)/h[k] for k in range(8)],1); CC._C[v]=c
            w=soft(f,3.)*1.0; wl=soft(r0,4.)*.33; pri=np.diag([0,0,3.,.0,.0,0,0,12.]); rp=np.array([0,0,c[2]*3,0,0,0,0,(c[7]-1)*12]); lf=np.array([[0,0,0,1/c[3],-1/c[4],0,0,0]])*0; A=np.vstack([J*w[:,None],JL*wl[:,None],pri,np.diag([1e-3,1e-3,1e-3,2e-3,2e-3,1e-3,1e-3,1e-3])]); b=-np.concatenate([f*w,r0*wl,rp,np.zeros(8)]); st=np.linalg.lstsq(A,b,rcond=None)[0]; st=np.clip(st,[-3,-1.5,-1,-400,-400,-20,-20,-.03],[3,1.5,1,400,400,20,20,.03]); c=c+st; c[4]=np.clip(c[4],1100,6000)
        C[i]=c; CC._C[v]=c; F._C[v]=c; print(v,'yaw %.1f pitch %.1f roll %.1f f %.0f dist %.0f shift %.0f %.0f stretch %.3f'%tuple(c),'| outline %.2f'%np.abs(f).mean(),'landmarks %.1f'%np.median(np.hypot(*r0.reshape(-1,2).T)))
def basis(name,a,b):
    (a0,a1,na),(b0,b1,nb)=S.GRID[name]; u=(np.clip(a,a0,a1)-a0)/(a1-a0)*(na-1); w=(np.clip(b,b0,b1)-b0)/(b1-b0)*(nb-1); i=np.minimum(u.astype(int),na-2); j=np.minimum(w.astype(int),nb-2); fu,fw=u-i,w-j; return [(i*nb+j,(1-fu)*(1-fw)),(i*nb+j+1,(1-fu)*fw),((i+1)*nb+j,fu*(1-fw)),((i+1)*nb+j+1,fu*fw)]
OFF=np.cumsum([0]+[S.GRID[n][0][2]*S.GRID[n][1][2] for n in NAMES])
def smooth(na,nb,even=False):
    rows=[]; idx=lambda i,j:i*nb+j
    for i in range(na):
        for j in range(nb):
            if 0<i<na-1: rows.append([(idx(i-1,j),1),(idx(i,j),-2),(idx(i+1,j),1)])
            if i==0 and even: rows.append([(idx(0,j),-2.),(idx(1,j),2.)])                   # no ridge on the centre line
            if 0<j<nb-1: rows.append([(idx(i,j-1),1),(idx(i,j),-2),(idx(i,j+1),1)])
    A=lil_matrix((len(rows),na*nb))
    for k,q in enumerate(rows):
        for c,v in q: A[k,c]=v
    return A.tocsr()
def tables(ws=1.6,w0=.10):
    t=S.tables(); R,I,V,b=[],[],[],[]; n=0
    for v in ST+PV:
        uv,_=H[v]; o,d,s=F.rays(v,uv); f,p=F.closest(S.whole,o,d); x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; w=soft(f,2.5 if v in ST else 3.)*(1.15 if v in ST else .42); keep=(np.abs(f)<(14 if v in ST else 22))&~((np.abs(p[:,0])<16)&(z>246)&(y>120)&(y<205))
        ab=dict(side=(y,z),deck=(x,y),nose=(x,z),tail=(x,z),roof=(x,y),house=(y,z))
        for q,nm in enumerate(NAMES):
            t[nm].v+=1.0; g=(S.whole(x,y,z)-f)*w*keep; t[nm].v-=1.0; k=np.abs(g)>1e-4
            for c,m in basis(nm,*ab[nm]): R.append(n+np.nonzero(k)[0]); I.append(OFF[q]+c[k]); V.append((g*m)[k])
        b.append(-f*w*keep); n+=len(uv)
    x,y,z=ON.T; f=S.body(x,y,z); w=soft(f,3.)*1.0; ab=dict(side=(y,z),deck=(x,y),nose=(x,z),tail=(x,z),roof=(x,y),house=(y,z))
    for q,nm in enumerate(NAMES):
        t[nm].v+=1.0; g=(S.body(x,y,z)-f)*w; t[nm].v-=1.0; k=np.abs(g)>1e-4
        for c,m in basis(nm,*ab[nm]): R.append(n+np.nonzero(k)[0]); I.append(OFF[q]+c[k]); V.append((g*m)[k])
    b.append(-f*w); n+=len(ON); A=csr_matrix((np.concatenate(V),(np.concatenate(R),np.concatenate(I))),(n,OFF[-1])); x0=np.concatenate([FX[m].ravel() for m in NAMES]); mats=[A]; rhs=[np.concatenate(b)]
    for q,nm in enumerate(NAMES):
        (a0,a1,na),(b0,b1,nb)=S.GRID[nm]; L=smooth(na,nb,nm in('deck','nose','tail','roof'))*ws; Z0=csr_matrix((L.shape[0],OFF[-1])).tolil(); Z0[:,OFF[q]:OFF[q+1]]=L; Z0=Z0.tocsr(); mats.append(Z0); rhs.append(-Z0@x0)
    mats.append(identity(OFF[-1])*w0); rhs.append(-x0*w0); dx=lsqr(vstack(mats).tocsr(),np.concatenate(rhs),iter_lim=600)[0]; dx=np.clip(dx,-8,8)
    for q,nm in enumerate(NAMES): FX[nm]=FX[nm]+dx[OFF[q]:OFF[q+1]].reshape(FX[nm].shape)
    rebuild()
def score():
    out=[]
    for v in ST+PV: uv,_=H[v]; o,d,s=F.rays(v,uv); f,p=F.closest(S.whole,o,d); out.append(f'{v}:{np.abs(f).mean():.2f}/{np.percentile(np.abs(f),90):.1f}')
    f=S.body(*ON.T); print('outline misfit mean/90%:',' '.join(out),'lamps %.2f/%.1f'%(np.abs(f).mean(),np.abs(f).max()),'| largest correction',' '.join(f'{n} {np.abs(FX[n]).max():.1f}' for n in NAMES))
if __name__=='__main__':
    t0=time.time(); rebuild(); score()
    for k in range(int(sys.argv[1]) if len(sys.argv)>1 else 3): cams(); tables(); score()
    np.savez(B('fit.npz'),C=C,X=X,names=np.array(names)); print('%.1f s'%(time.time()-t0))

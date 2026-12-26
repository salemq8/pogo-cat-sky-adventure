"""carfit.py: one car for all eight drawings: solves the place of every landmark and the camera of the four three-quarter views -> build/fit.npz, prints the misfit"""
import numpy as np, json
from scipy.optimize import least_squares
from marks import M
PV=['315','045','225','135']; YAW={'315':-40.,'045':40.,'225':-140.,'135':140.}          # 0 = we look at the nose; + = towards his right side
K=1.521; names=list(M); I={n:i for i,n in enumerate(names)}; OBS=[(I[n],v,s,u,w) for n in names for v,s,u,w in M[n]]; CEN=(384.,256.)
def ortho(v,x,y,z):
    if v=='090': return 382.2-y,376.5-z
    if v=='270': return 387.2+y,376.5-z
    if v=='000': return 385.5+x*K,447-z*K
    if v=='180': return 374-x*K,447.5-z*K
def cam(c):
    yaw,pit,rol,f,d,tx,ty,as_=c; a,b=np.radians(yaw),np.radians(pit)
    fw=np.array([np.sin(a)*np.cos(b),np.cos(a)*np.cos(b),-np.sin(b)]); r=np.array([np.cos(a),-np.sin(a),0.]); up=np.cross(r,fw); q=np.radians(rol); r,up=r*np.cos(q)+up*np.sin(q),up*np.cos(q)-r*np.sin(q); return r,up,fw,f,d,tx,ty,as_
def persp(c,x,y,z,o=(0,0,130.)):
    r,up,fw,f,d,tx,ty,as_=cam(c); q=np.stack([x-o[0],y-o[1],z-o[2]],-1); a,b,w=q@r-tx,q@up-ty,q@fw+d; return CEN[0]+f*a/w,CEN[1]-f*as_*b/w
def unpack(p): return p[:32].reshape(4,8),p[32:].reshape(-1,3)
oi=np.array([o[0] for o in OBS]); ov=np.array([o[1] for o in OBS]); os_=np.array([o[2] for o in OBS],float); ou=np.array([o[3] for o in OBS]); ow=np.array([o[4] for o in OBS])
def project(p):
    C,X=unpack(p); x,y,z=X[oi].T; x=np.where(os_==0,0,x*os_); U,V=np.empty(len(oi)),np.empty(len(oi))
    for v in ('090','270','000','180'):
        k=ov==v; a,b=ortho(v,x[k],y[k],z[k]); U[k],V[k]=a,b
    for i,v in enumerate(PV):
        k=ov==v; a,b=persp(C[i],x[k],y[k],z[k]); U[k],V[k]=a,b
    return U,V
# what an orthographic view cannot see must not pull: 090/270 give u,v; 000/180 give u,v; every view gives two equations
W=np.where(np.isin(ov,['090','270']),1/1.6,np.where(np.isin(ov,['000','180']),1/2.2,1/2.6))
X0=np.zeros((len(names),3))
for n,i in I.items():
    x=[abs(u-385.5)/K for v,s,u,w in M[n] if v=='000' and s]+[abs(u-374)/K for v,s,u,w in M[n] if v=='180' and s]; y=[382.2-u for v,s,u,w in M[n] if v=='090']+[u-387.2 for v,s,u,w in M[n] if v=='270']; z=[376.5-w for v,s,u,w in M[n] if v in('090','270')]+[(447-w)/K for v,s,u,w in M[n] if v in('000','180')]
    fr=any(v in('315','045','000') for v,*_ in M[n]) and not any(v in('225','135','180') for v,*_ in M[n]); X0[i]=(np.mean(x) if x else (0 if all(s==0 for _,s,_,_ in M[n]) else 175)),(np.mean(y) if y else (-330 if fr else 320)),(np.mean(z) if z else 100)
C0=np.array([[YAW[v],5,0,1700,1700,0,0,1.] for v in PV],float)
def res(p):
    U,V=project(p); C,X=unpack(p); return np.concatenate([(U-ou)*W,(V-ow)*W,(X-X0).ravel()*.004,(C[:,2])*.5,(C[:,1]-5)*.05,(np.log(C[:,3]/C[:,4])-np.log(1700/1700))*2,(C[:,4]/1700-1)*2.,(C[:,7]-1)*6.])
p=np.concatenate([C0.ravel(),X0.ravel()]); xs=np.concatenate([np.tile([10,3,1,300,300,40,40,.05],4),np.full(X0.size,20.)])
if __name__=="__main__":
    for loss in ('linear','soft_l1'): r=least_squares(res,p,x_scale=xs,loss=loss,f_scale=1.5,max_nfev=400); p=r.x
    U,V=project(p); C,X=unpack(p); e=np.hypot(U-ou,V-ow)
    for i,v in enumerate(PV): k=ov==v; print(v,'yaw %.1f pitch %.1f roll %.1f f %.0f dist %.0f shift %.0f %.0f stretch %.3f | misfit median %.1f max %.1f px'%(*C[i],np.median(e[k]),e[k].max()))
    for v in ('090','270','000','180'): k=ov==v; print(v,'misfit median %.1f max %.1f px'%(np.median(e[k]),e[k].max()))
    for n,i in I.items(): k=oi==i; print(f'{n:6s} x {X[i,0]:7.1f} y {X[i,1]:7.1f} z {X[i,2]:7.1f}   ',' '.join(f'{v}{"RCL"[int(s)+1]}:{a:+.0f},{b:+.0f}' for v,s,a,b in zip(ov[k],os_[k],(U-ou)[k],(V-ow)[k])))
    np.savez('build/fit.npz',C=C,X=X,names=np.array(names));

"""silfit.py: how far the model's outline is from the outline of the eight drawings.
Every point of the drawn contour (middle of the ink) is a ray; the smallest value of the body's field along the ray says how much the model is short (+) or sticks out (-) and where."""
import numpy as np, cv2, sys
from PIL import Image
from scipy.ndimage import label, distance_transform_edt
from carfit_cams import D, NN, K, CEN, _C, axes
INK=2.4
def mask(v):
    a=np.asarray(Image.open(D+NN[v]+'.png').convert('RGB')).astype(float); m=a.max(-1)<112; l,n=label(m); s=np.bincount(l.ravel()); s[0]=0; m=l==s.argmax(); return ~(label(~m)[0]==label(~m)[0][0,0])       # filled
def contour(v,step=3):
    m=mask(v); d=distance_transform_edt(np.kron(m,np.ones((3,3)))).astype(np.float32)/3; c=(d>INK).astype(np.uint8); cs,_=cv2.findContours(c,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); q=max(cs,key=len)[:,0].astype(float)/3; k=11; e=np.concatenate([q[-k:],q,q[:k]]); s=np.stack([np.convolve(e[:,i],np.ones(7)/7,'same') for i in (0,1)],1)[k:-k]; t=np.roll(s,-4,0)-np.roll(s,4,0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; n=np.stack([-t[:,1],t[:,0]],1); a=np.asarray(m,float)
    pu,pv=(s+n*5).astype(int).T; ins=a[np.clip(pv,0,a.shape[0]-1),np.clip(pu,0,a.shape[1]-1)]; n=np.where(ins.mean()>.5,-n,n); return s[::step*3],n[::step*3]
def rays(v,uv):
    u,w=uv.T
    if v in('090','270'):
        y=382.2-u if v=='090' else u-387.2; z=376.5-w; o=np.stack([np.zeros_like(y),y,z],1); d=np.tile([1.,0,0],(len(u),1)); return o,d,1.
    if v in('000','180'):
        x=(u-385.5)/K if v=='000' else (374-u)/K; z=((447 if v=='000' else 447.5)-w)/K; o=np.stack([x,np.zeros_like(x),z],1); d=np.tile([0,1.,0],(len(u),1)); return o,d,1/K
    c=_C[v]; r,up,fw=axes(c); f,ds,tx,ty,as_=c[3:]; cen=np.array([0,0,130.])+r*tx+up*ty-fw*ds; d=fw+np.outer((u-CEN[0])/f,r)-np.outer((w-CEN[1])/f/as_,up); d/=np.linalg.norm(d,axis=1,keepdims=True); return cen+d*ds,d,ds/f
def closest(fn,o,d,R=440.,n=177):
    t=np.linspace(-R,R,n); P=o[:,None]+d[:,None]*t[None,:,None]; f=fn(np.abs(P[...,0]),P[...,1],P[...,2]); k=f.argmin(1)
    for h in (R/n,R/n/4,R/n/16):
        tt=t[k] if np.ndim(k) and h==R/n else tb; s=tt[:,None]+np.linspace(-h*1.0,h*1.0,9)[None]; Q=o[:,None]+d[:,None]*s[...,None]; g=fn(np.abs(Q[...,0]),Q[...,1],Q[...,2]); j=g.argmin(1); tb=s[np.arange(len(s)),j]; best=g[np.arange(len(s)),j]
    p=o+d*tb[:,None]; return best,p
def grad(fn,p,h=.75):
    p=np.stack([np.abs(p[:,0]),p[:,1],p[:,2]],1); g=np.zeros_like(p)
    for i in range(3): e=np.zeros(3); e[i]=h; a,b=p+e,p-e; g[:,i]=fn(np.abs(a[:,0]),a[:,1],a[:,2])-fn(np.abs(b[:,0]),b[:,1],b[:,2])
    return g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-9)
def report(fn,views,thr=2.0):
    for v in views:
        uv,n=contour(v); o,d,s=rays(v,uv); f,p=closest(fn,o,d); print(f'--- {v}: contour {len(uv)} points, misfit mean {np.abs(f).mean():.2f}, over {thr}: {(np.abs(f)>thr).mean()*100:.0f}%')
        for i in range(0,len(uv),9): print(f'({uv[i,0]:.0f},{uv[i,1]:.0f}) {f[i]:+.1f} @ {abs(p[i,0]):.0f},{p[i,1]:.0f},{p[i,2]:.0f}',end=' | ' if (i//9)%5!=4 else '\n')
        print()
def overlay(fn,views,out,w=960):
    cs=[]
    for v in views:
        im=cv2.imread(D+NN[v]+'.png'); z=2; im=cv2.resize(im,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC); im=(255*(im/255.)**.62).astype(np.uint8); uv,n=contour(v,2); o,d,s=rays(v,uv); f,p=closest(fn,o,d); q=uv-n*f[:,None]/s*(1 if v in('090','270') else 1)
        cv2.polylines(im,[np.round(uv*z*8).astype(np.int32)],True,(255,120,0),1,cv2.LINE_AA,3)
        for a,b,e in zip(uv,q,f): col=(0,0,255) if e>0 else (0,200,0); cv2.line(im,tuple(np.round(a*z*8).astype(int).tolist()),tuple(np.round((a+(b-a)*3)*z*8).astype(int).tolist()),col,1,cv2.LINE_AA,3)
        cv2.putText(im,v+'  lines x3: red = model too small, green = too big',(8,1000),0,.7,(200,0,0),1,cv2.LINE_AA); cs.append(im)
    rows=[np.hstack(cs[i:i+2]) for i in range(0,len(cs),2)]; s=np.vstack(rows); s=cv2.resize(s,None,fx=w/1536,fy=w/1536,interpolation=cv2.INTER_AREA); cv2.imwrite('E:/PogoCat/Tests/dahoom/car/'+out,s); print(out,s.shape)
if __name__=='__main__':
    import car_shape as S
    fn=S.whole; vs=['000','180','090','270','315','045','225','135']
    if len(sys.argv)>1 and sys.argv[1]=='text': report(fn,sys.argv[2].split() if len(sys.argv)>2 else vs)
    overlay(fn,vs,'sil.png')

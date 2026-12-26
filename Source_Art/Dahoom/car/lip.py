"""lip.py : the boot lip as a strip. Its rows run exactly along the drawn edges (crease T, dark line A, trailing edge E, foot D), so that these stay clean from every side;
as part of the voxel model they had steps. mesh() -> left half: v, t, n, w (w: x station and row coordinate, for the paint: 0 front, 1 crease T, 1.5 to 2.5 the band of the dark line A, 3 edge E, 4 foot D, 5 inside)"""
import numpy as np, car_shape as S
from car_shape import YE,ZE,ZT,EX,ZB,pc
XS=np.array([0,12,24,36,48,60,70,79,87,94,100,105,109.5,113.5,117,120.2,123,125.6,128,130.4,132.6,134.8,137,139.4])
AL=pc([(0,201.9),(48.7,201.4),(74.4,200.1),(81.5,199.5),(99.9,198.1),(107.3,197.1),(111,196.),(114.4,194.7),(118.4,192.4),(122,189.9),(124,188.)])                        # height of the dark line on the lip (180 and 225 drawings)
def top(x,y): return np.minimum(ZT(x)-.070*np.maximum(YE(x)-y,0),EX(x)-.09*(y-332.))
def under(x,y):
    """height of the bodywork below the lip"""
    z=np.linspace(212,150,1241); return np.array([z[np.argmax(S.bare(np.full(len(z),a),np.full(len(z),b),z)<0)] for a,b in zip(np.ravel(x),np.ravel(y))]).reshape(np.shape(x))
def rows(x):
    """the points of the section at x (y,z) and their row coordinate"""
    ye,ze=YE(x),ZE(x); d=np.minimum((ZT(x)-ze)/(1/.95+.07),(EX(x)-.09*(ye-332.)-ze)/(1/.95-.09)); yt,zt=ye-d,ze+d/.95; ys=np.linspace(292,min(yt,314),56); g=top(x,ys)-under(np.full(56,x),ys); k=np.flatnonzero(g>0); yi=ys[k[0]] if len(k) and k[0] else ys[-1]-6
    q=np.array([ye-yt,ze-zt]); l=np.hypot(*q); q/=l; la=np.clip((zt-float(AL(x)))/-q[1],1.05,l-1.6) if x<124 else l/2; h=min(1.,l*.3); zd=ZB(x)-.6; at=lambda t:(yt+q[0]*t,zt+q[1]*t); P=[(yi-3.,0.),(yi+.5,.12),((yi+yt)/2,.5)]
    return np.array([(y,float(top(x,y)),w) for y,w in P]+[(yt,zt,1.),(*at(la-h),1.5),(*at(la+h),2.5),(ye,ze,3.),(ye-.48*(ze-zd),zd,4.),(ye-.48*(ze-zd)-6.,zd+1.,5.)],float)
def mesh():
    R=np.stack([rows(x) for x in XS]); m,k=R.shape[:2]; X=np.repeat(XS[:,None],k,1); P=np.stack([X,R[...,0],R[...,1]],-1); V,T,N,W=[],[],[],[]; o=0; un=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
    def face(a,b):                                                               # normals of the strip between the rows a and b, smooth along the lip
        q=P[:,a:b+1]; du=np.gradient(q,XS,axis=0); dv=np.gradient(q,axis=1); n=np.cross(du,dv); n=un(n); return n*np.sign(n[...,2:3].sum() if a<4 else 1)
    up,be,un_=face(0,3),face(3,6),face(6,8)
    if be[...,1].sum()<0: be=-be
    if un_[...,1].sum()<0: un_=-un_
    be[:,0]=un(be[:,0]+up[:,-1]*.8); up[:,-1]=un(up[:,-1]+be[:,1]*.45); g=np.stack([S.bare(*(P[:,1]+e).T)-S.bare(*(P[:,1]-e).T) for e in np.eye(3)*.8],-1); up[:,0]=up[:,1]=un(un(g)+up[:,1]*.5)      # the crease on top is soft; in front the strip takes the light of the boot
    for (a,b),n in (((0,3),up),((3,6),be),((6,8),un_)):
        c=b-a+1; q=P[:,a:b+1]; i=np.arange(m-1)[:,None]*c+np.arange(c-1)[None]; i=i.ravel()+o; V.append(q.reshape(-1,3)); N.append(n.reshape(-1,3)); W.append(np.stack([X[:,a:b+1],R[:,a:b+1,2]],-1).reshape(-1,2)); t=np.concatenate([np.stack([i,i+1,i+c],1),np.stack([i+1,i+c+1,i+c],1)]); T.append(t); o+=m*c
    V,T,N,W=np.concatenate(V),np.concatenate(T),np.concatenate(N),np.concatenate(W); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); a=(f*N[T].mean(1)).sum(1)<0; T[a]=T[a][:,::-1]; ok=np.linalg.norm(f,axis=1)>1e-6; return V,T[ok],N,W
if __name__=='__main__':
    np.set_printoptions(precision=1,suppress=True,linewidth=200); v,t,n,w=mesh(); print(len(v),len(t))
    for x in XS[::3]: print(x,rows(x)[:,:2].ravel())

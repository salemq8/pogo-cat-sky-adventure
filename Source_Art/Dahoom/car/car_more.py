"""Dahoom's car, step 3: everything that is not bodywork: lamps, grilles, plate, exhausts, reflectors, mirrors, fin, handles, wheels, brakes, glass.
Units as in car_shape.py; only the left half is built (x>=0) unless a part says 'whole'."""
import numpy as np, car_shape as S, car_parts as P, numba as nb
from car_shape import FV,RV,SV,pdist,sym,smin,st,pc
from car_parts import unit,grad,onto,clip,loops,nrm,corner,LMF,LMS,lightbar,headlamp
from scipy.spatial import Delaunay
C=lambda r,g,b:(r/255.,g/255.,b/255.)
INK=C(13,11,10); BASE=C(45,41,39); LIGHT=C(66,61,58); DARK=C(31,28,27)
class Part:
    """collects pieces: vertices, triangles, normals, colours, glow"""
    def __init__(s): s.p=[]
    def add(s,v,t,c,n=None,g=0.,ang=38.):
        v=np.asarray(v,float); t=np.asarray(t,int).reshape(-1,3); c=np.asarray(c,float); c=np.tile(c,(len(v),1)) if c.ndim==1 else c; g=np.full(len(v),g) if np.isscalar(g) else np.asarray(g)
        if n is None: v,t,n,m=autonorm(v,t,ang); c,g=c[m],g[m]
        s.p.append((v,t,np.asarray(n,float),c,g)); return s
    def mesh(s): off=np.cumsum([0]+[len(p[0]) for p in s.p]); return (np.concatenate([p[0] for p in s.p]),np.concatenate([p[1]+o for p,o in zip(s.p,off)]),np.concatenate([p[2] for p in s.p]),np.concatenate([p[3] for p in s.p]),np.concatenate([p[4] for p in s.p]))
@nb.njit(cache=True)
def _corner(t,fn,ar,ptr,adj,cosa):
    out=np.zeros((len(t),3,3))
    for f in range(len(t)):
        for k in range(3):
            v=t[f,k]; s=np.zeros(3)
            for j in range(ptr[v],ptr[v+1]):
                g=adj[j]
                if fn[f,0]*fn[g,0]+fn[f,1]*fn[g,1]+fn[f,2]*fn[g,2]>=cosa: s+=fn[g]*ar[g]
            l=np.sqrt((s*s).sum()); out[f,k]=s/l if l>0 else fn[f]
    return out
def autonorm(v,t,ang):
    """smooth normals, but edges sharper than ang degrees stay sharp"""
    e=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); l=np.linalg.norm(e,axis=1); ok=l>1e-9; t=t[ok]; fn=e[ok]/l[ok][:,None]; o=np.argsort(t.ravel(),kind='stable'); adj=o//3; ptr=np.concatenate([[0],np.cumsum(np.bincount(t.ravel(),minlength=len(v)))]); n=_corner(t,fn,l[ok],ptr,adj,np.cos(np.radians(ang))).reshape(-1,3); k=np.concatenate([t.ravel()[:,None],np.round(n*200)],1).astype(np.int64); _,i,r=np.unique(k,axis=0,return_index=True,return_inverse=True); m=t.ravel()[i]; return v[m],r.reshape(-1,3),n[i],m
def dense(poly,step):
    o=[]
    for a,b in zip(poly,np.roll(poly,-1,0)): k=max(int(np.ceil(np.linalg.norm(b-a)/step)),1); o.append(a+(b-a)*(np.arange(k)/k)[:,None])
    return np.concatenate(o)
def ccw(p): return p if (p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]).sum()>0 else p[::-1]
def rounded(poly,r,k=4):
    """polygon with rounded corners"""
    o=[]; n=len(poly)
    for i in range(n):
        a,b,c=poly[i-1],poly[i],poly[(i+1)%n]; u,w=a-b,c-b; lu,lw=np.linalg.norm(u),np.linalg.norm(w); d=min(r,lu*.45,lw*.45); p,q=b+u/lu*d,b+w/lw*d
        for s in np.linspace(0,1,k+1): o.append((1-s)**2*p+2*s*(1-s)*b+s*s*q)
    return np.array(o)
def inset(b,d):
    t=np.roll(b,-1,0)-np.roll(b,1,0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; return b+np.stack([-t[:,1],t[:,0]],1)*d                            # ccw: inwards
def tri2(b,step):
    """triangles inside the closed line b (ccw); returns points (b first) and triangles"""
    lo,hi=b.min(0),b.max(0); g=np.stack(np.meshgrid(np.arange(lo[0]+step/2,hi[0],step),np.arange(lo[1]+step/2,hi[1],step)),-1).reshape(-1,2); s=pdist(b,g[:,0],g[:,1]) if len(g) else np.zeros(0); q=np.concatenate([b,g[s<-step*.45]])
    if len(q)==3: return q,np.array([[0,1,2]])
    t=Delaunay(q,qhull_options='QJ Pp').simplices; c=q[t].mean(1); t=t[pdist(b,c[:,0],c[:,1])<1e-6]; e,w=q[t[:,1]]-q[t[:,0]],q[t[:,2]]-q[t[:,0]]; a=e[:,0]*w[:,1]-e[:,1]*w[:,0]; t=t[np.abs(a)>1e-7]; a=a[np.abs(a)>1e-7]; t[a<0]=t[a<0][:,::-1]; return q,t
def hit(o,d,fn=S.skin,far=900.,n=361):
    t=np.linspace(0,far,n); A=o[:,None]+d[:,None]*t[None,:,None]; f=fn(np.abs(A[...,0]),A[...,1],A[...,2]); k=np.argmax(f<0,1); a,b=t[np.maximum(k-1,0)],t[k]
    for _ in range(12): m=(a+b)/2; q=o+d*m[:,None]; g=fn(np.abs(q[:,0]),q[:,1],q[:,2]); a=np.where(g<0,a,m); b=np.where(g<0,m,b)
    return o+d*((a+b)/2)[:,None]
def lay(kind,q,fn=S.skin):
    """places points of a straight drawing on the bodywork: 3D point and the outward normal there"""
    k=len(q); a,b=q.T
    if kind=='front': o,d=np.stack([a,np.full(k,-460.),b],1),np.tile([0,1.,0],(k,1))
    elif kind=='rear': o,d=np.stack([a,np.full(k,460.),b],1),np.tile([0,-1.,0],(k,1))
    elif kind=='top': o,d=np.stack([a,b,np.full(k,400.)],1),np.tile([0,0,-1.],(k,1))
    else: o,d=np.stack([np.full(k,300.),a,b],1),np.tile([-1.,0,0],(k,1))
    p=hit(o,d,fn); n=grad(fn,p); return p,unit(n)
def slab(part,poly,kind,top,bot,ctop,cside=None,bevel=.5,step=6.,g=0.,smooth_n=None,flat=None,fn=S.skin):
    """a plate cut along poly that follows the bodywork: its face lies 'top' above the surface, its sides go down to 'bot'"""
    b=ccw(dense(poly,step)); q,t=tri2(inset(b,bevel),step); m=len(b); p,n=lay(kind,q,fn)
    if flat is not None: n=np.tile(unit(np.array(flat,float)),(len(q),1))
    pb,nb_=lay(kind,b,fn); nb_=n[:m] if flat is not None else nb_
    mir=kind in('front',); v=np.concatenate([p+n*top,pb+nb_*(top-bevel),pb+nb_*bot]); i=np.arange(m); j=(i+1)%m; o=len(q); T=[t]
    for A,B in (((0),(o)),((o),(o+m))): T.append(np.stack([i+A,i+B,j+A],1)); T.append(np.stack([j+A,i+B,j+B],1))
    T=np.concatenate(T); fc=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); 
    if (fc*n[t[:,0]]).sum()<0: T=T[:,::-1]
    cs=ctop if cside is None else cside; c=np.concatenate([np.tile(ctop,(o,1)),np.tile(np.array(ctop)*.5+np.array(cs)*.5,(m,1)),np.tile(cs,(m,1))]); part.add(v,T,c,g=np.concatenate([np.full(o+m,g),np.full(m,g*.6)])); return v
def local(lo,hi,h):
    """fine piece of the bodywork in a box"""
    v,t=S.mesh(S.solid0,lo,hi,h); v=onto(S.solid0,v,3); return v,t
def raised(part,v,t,n,s,top,bot,c,cs=None,g=0.,bevel=.45):
    """the part of the local piece with s<0, lifted to 'top' above the surface, with sides down to 'bot'"""
    k=len(v); W=np.concatenate([v,n],1); a,tt,_=clip(W,t,s); p,nn=a[:,:3],unit(a[:,3:]); i0=len(p); vs,ts,cc,gg,ns=[p+nn*top],[tt],[np.tile(c,(i0,1))],[np.full(i0,g)],[nn]; o=i0; cs=c if cs is None else cs
    for l in loops(tt):
        cl=l[0]==l[-1]; l=np.array(l[:-1] if cl else l); m=len(l)
        if m<4: continue
        q,qn=p[l],nn[l]; tg=np.roll(q,-1,0)-np.roll(q,1,0)
        if not cl: tg[0]=q[1]-q[0]; tg[-1]=q[-1]-q[-2]
        out=unit(np.cross(tg,qn)); i=np.arange(m if cl else m-1); j=(i+1)%m; r0=q+qn*top; r1=q+out*bevel+qn*(top-bevel); r2=q+out*bevel+qn*bot; vs.append(np.concatenate([r0,r1,r1,r2])); ns.append(np.concatenate([unit(qn+out*.5),unit(qn*.5+out),out,out])); cc.append(np.concatenate([np.tile(c,(m,1)),np.tile(c,(m,1)),np.tile(cs,(2*m,1))])); gg.append(np.concatenate([np.full(2*m,g),np.full(2*m,g*.6)]))
        for A,B in ((0,m),(2*m,3*m)): ts.append(np.stack([i+A,i+B,j+A],1)+o); ts.append(np.stack([j+A,i+B,j+B],1)+o)
        o+=4*m
    part.add(np.concatenate(vs),np.concatenate(ts),np.concatenate(cc),n=np.concatenate(ns),g=np.concatenate(gg)); return p,tt,nn
# ================================================================ lamps
DRLF=np.array([(165.6,154.6),(166.3,143),(165.6,138),(164.4,119),(163.1,104),(162.3,91),(160.6,66),(159.6,57.5),(157.7,52.4),(155,52.4),(153.4,55),(154.1,65),(155,82),(156,100),(156.8,118),(157.5,136.5),(159.5,143),(164.2,154.6)])
DRLS=np.array([(-268,153.5),(-279.5,149.6),(-298.6,142.6),(-305.8,137.6),(-311.8,130),(-316.2,113),(-318.2,100),(-319.7,87),(-321.7,68),(-322.8,56),(-321,53.4),(-316.8,54.2),(-315.2,75),(-313,90),(-311,100),(-309.3,111),(-305.2,124.5),(-302,131.5),(-297.8,136),(-290.8,141),(-280.8,146.2)])
PL1=FV((583.5,222),(630,202),(621,255.5),(573,264.5)); PL2=FV((587.5,267.5),(620,262),(616,305),(583.7,311))
LED=[np.array([(151.9,136.7),(135.,132.3),(131.8,123.6),(150.5,127.3)]),np.array([(148.9,115.2),(134.8,111.9),(134.1,104.7),(148.1,107.8)]),np.array([(148.4,103.4),(133.8,100.5),(134.1,94.),(147.7,97.)])]                     # the three white blocks
SLT=[FV((580.8,316.2),(613.1,309.8),(613.1,314.4),(580.8,320.2)),FV((587.8,329.4),(612.8,324.3),(612.8,327.9),(589.4,332.7)),FV((595.6,341.1),(612.2,337.6),(612.2,341.2),(598,344.3))]
def span(P_,z):
    """from where to where the outline reaches at the height z"""
    q=[a[0]+(b[0]-a[0])*(z-a[1])/(b[1]-a[1]) for a,b in zip(P_,np.roll(P_,-1,0)) if (a[1]<=z)!=(b[1]<=z)]; return min(q),max(q)
def blade(light,rim):
    """the white running light stands on the corner as a bar with a front and a side face: outline of the front drawing in x,z and of the side drawing in y,z; swept upwards, so its edges are clean.
    behind it, a little wider, a thin grey frame"""
    from scipy.ndimage import gaussian_filter1d
    zf=np.arange(53.6,153.4,.25); E4=gaussian_filter1d(np.array([span(DRLF,z)+span(DRLS,z) for z in zf]),7.,axis=0,mode='nearest'); zs=np.concatenate([[53.6,53.9,54.5,55.4,57.4,60.5],np.linspace(66,118,8),np.linspace(123,141,9),np.linspace(143,151,7),[152.,152.7]])
    for part,wide,c,g in ((light,0.,C(255,255,255),1.),(rim,1.,C(98,98,107),0.)):
        V=[]
        for z in zs[zs<(148.6 if wide else 999.)]:
            x0,x1,y0,y1=[np.interp(z,zf,E4[:,k]) for k in range(4)]; q=1.7-np.sqrt(max(1.7**2-max(1.7-(z-53.6),0)**2,0)); tp=.8*st(146.5,153.2,z); x0+=q+(x1-x0)*tp; x1-=q; y0+=q*.5; y1-=q*.5+(y1-y0)*tp*.5; x0-=1.*wide; x1-=.9*wide; y0+=.55*wide; y1+=1.*wide; w,d=x1-x0,y1-y0; r=min(1.7,w*.42,d*.42); e=min(.35,w*.12,d*.12); Z=z+wide*np.interp(z,[53.5,58,147,153.5],[-1.,0,0,.9])
            V.append([(x0,y0+min(d*.8,3.4),Z),(x0,y0+e,Z),(x0+e,y0,Z),(x1-r,y0,Z),(x1-r*.3,y0+r*.3,Z),(x1,y0+r,Z),(x1,y1-e,Z),(x1-e,y1,Z),(x1-min(w*.8,3.4),y1,Z)])
        V=np.array(V,float); m=V.shape[1]; n=len(V); i=(np.arange(n-1)[:,None]*m+np.arange(m-1)).ravel(); T=np.concatenate([np.stack([i,i+1,i+m],1),np.stack([i+1,i+m+1,i+m],1)]); W=V.reshape(-1,3); f=np.cross(W[T[:,1]]-W[T[:,0]],W[T[:,2]]-W[T[:,0]]); T=T if (f*[1.,-1.,0]).sum()>0 else T[:,::-1]
        o=(n-1)*m; k=np.arange(1,m-1); E=[]
        for b,up in ((0,-1.),(o,1.)): q=np.stack([np.full(m-2,b),b+k,b+k+1],1); h=np.cross(W[q[:,1]]-W[q[:,0]],W[q[:,2]]-W[q[:,0]])[:,2].sum(); E.append(q if h*up>0 else q[:,::-1])
        part.add(W,np.concatenate([T]+E),c,g=g,ang=50.)
def pline2(P,a,b):
    d=np.full(a.shape,1e9)
    for (x0,y0),(x1,y1) in zip(P[:-1],P[1:]): ex,ey=x1-x0,y1-y0; t=np.clip(((a-x0)*ex+(b-y0)*ey)/(ex*ex+ey*ey+1e-12),0,1); d=np.minimum(d,np.hypot(a-x0-ex*t,b-y0-ey*t))
    return d
def lamps(h=1.4):
    """white lights; grey frames of the lights; dark bed of the lamp (this one is thinned in Blender)"""
    A,R,D=Part(),Part(),Part(); v,t=local((95,-352,38),(184,-240,168),h); n=nrm(v); L=headlamp(v,n); d=lightbar(v,n); f=lambda q:pdist(q,v[:,0],v[:,2]); face=np.where(v[:,1]<-250,-99.,99.); inside=lambda s,m=.8:np.maximum(np.maximum(s,L+m),face)
    raised(D,v,t,n,L-.6,-3.3,-3.4,C(20,18,17))                                                                                   # floor
    for q,k in ((PL1,1.),(PL2,.8)): raised(D,v,t,n,np.maximum(inside(f(q),k),v[:,1]+291.),-1.35,-3.4,C(50,51,59),C(28,29,34))
    for q in SLT: raised(D,v,t,n,inside(np.maximum(f(q),2.4-d)),-1.5,-3.4,C(47,44,42),C(24,21,20))
    for q,c in zip(LED,((236,237,238),(222,224,227),(222,224,227))): q=ccw(q); slab(R,rounded(inset(q,-.75),1.9),'front',-1.,-2.4,C(34,35,42),bevel=.3,step=40.); slab(A,rounded(q,1.4),'front',-.55,-1.6,C(251,251,251),C(188,192,202),bevel=.3,step=40.,g=1.); slab(A,rounded(inset(q,1.15),.9),'front',-.35,-.8,C(*c),C(*c),bevel=.15,step=40.,g=1.)
    blade(A,R)
    return A,R,D
def vn(p,t): e=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); n=np.zeros_like(p); [np.add.at(n,t[:,k],e) for k in range(3)]; return unit(n)
# ================================================================ grilles, intakes, plate, reflectors, exhausts
def wires(part,poly,cw=18.6,ch=8.7,w=.95,deep=3.2,x0=0.,z0=0.,c=C(50,46,43)):
    """crossed wires of the mesh inside poly (front view); they follow the nose, a little behind the surface, and end behind the frame"""
    k=ch/cw; lo,hi=poly.min(0),poly.max(0)
    for sg in (1,-1):
        for i in range(-60,61):
            x=np.linspace(-hi[0]-2,hi[0]+2,241); z=z0+i*ch+sg*k*(x-x0); s=pdist(poly,x,z); ok=s<3.2; e=np.flatnonzero(np.diff(np.concatenate([[0],ok.astype(int),[0]])))
            for a,b in zip(e[::2],e[1::2]):
                if b-a<3: continue
                xs=np.linspace(x[a],x[b-1],max(int((x[b-1]-x[a])/9)+2,3)); zs=z0+i*ch+sg*k*(xs-x0); keep=xs.max()>-.01
                if not keep: continue
                if xs.min()<0: xs=np.linspace(0,xs.max(),max(int(xs.max()/9)+2,3)) if xs.max()>1 else None
                if xs is None: continue
                zs=z0+i*ch+sg*k*(xs-x0); p,n=lay('front',np.stack([xs,zs],1)); d=unit(np.array([1,0,sg*k])); sd=np.array([-d[2],0,d[0]]); y=-deep-(.5 if sg<0 else 0); m=len(xs); q=p.copy(); q[:,1]-=y; V=np.concatenate([q+sd*w+[0,.9,0],q+sd*w*.35-[0,.45,0],q-sd*w*.35-[0,.45,0],q-sd*w+[0,.9,0]]); j=np.arange(m-1); T=[]
                for r in range(3): T+= [np.stack([j+r*m,j+(r+1)*m,j+1+r*m],1),np.stack([j+1+r*m,j+(r+1)*m,j+1+(r+1)*m],1)]
                T=np.concatenate(T); N=np.concatenate([np.tile(unit(a_),(m,1)) for a_ in (sd*.9+[0,-.45,0],sd*.35+[0,-1,0],-sd*.35+[0,-1,0],-sd*.9+[0,-.45,0])]); f=np.cross(V[T[0,1]]-V[T[0,0]],V[T[0,2]]-V[T[0,0]]); T=T if (f*N[T[0,0]]).sum()>0 else T[:,::-1]; part.add(V,T,np.concatenate([np.tile(np.array(c)*.72,(m,1)),np.tile(np.array(c)*1.08,(m,1)),np.tile(c,(m,1)),np.tile(np.array(c)*.6,(m,1))]),n=N)
def grilles():
    G=Part(); wires(G,P.GRU,z0=108.); wires(G,P.GRL,z0=53.5)
    for q in (FV((526,354),(566,351.5),(570,357.5),(520,360)),FV((519,374),(579,370),(584,376),(519,379.5))): slab(G,q,'front',-2.6,-9.,C(60,55,52),C(24,21,20),bevel=.8)
    return G
def details():
    D=Part(); L=Part(); Z=Part()                                                     # grille, boot, wings and hub caps are plain: the car carries no badge
    f=rounded(ccw(np.array([(-37.8,122.6),(37.8,122.6),(37.8,160.4),(-37.8,160.4)],float)),4.2); slab(Z,f,'rear',.7,-1.5,C(14,12,11),bevel=.3,step=8.); f=rounded(ccw(np.array([(-34.9,125.4),(34.9,125.4),(34.9,157.6),(-34.9,157.6)],float)),3.0); slab(Z,f,'rear',1.5,.5,C(39,36,34),C(24,21,20),bevel=.5,step=8.)
    slab(D,P.REFL(.85),'rear',.3,-1.,C(17,13,12),bevel=.2,step=8.); slab(L,P.REFL(0.),'rear',.9,.2,C(184,20,17),C(96,9,9),bevel=.35,step=8.,g=.6)
    # exhaust tips: a rounded chrome frame, standing in the slope of the bumper, a grey sleeve in it that ends at a black hole
    T1=RV((476.5,362.3),(522.7,362.3),(534.5,400.6),(490.1,400.6)); T2=RV((528.8,362.3),(573.5,362.3),(585.2,400.6),(539.9,400.6)); yf=lambda q:349.6-.5*(57.-q[:,1])
    def frame(T,d,r):
        q=ccw(T); e=unit(np.roll(q,-1,0)-q); n=np.stack([-e[:,1],e[:,0]],1); m=n+np.roll(n,1,0); return P.bend(q+m/(m*n).sum(1)[:,None]*d,r,5)
    for T in (T1,T2):
        rings=[(0.,-22.,5.6,C(12,10,9)),(0.,-1.6,5.6,C(15,13,11)),(0.,-1.5,5.6,C(40,35,31)),(.2,-.30,5.5,C(92,83,75)),(.6,0.,5.2,C(136,125,113)),(1.4,.05,4.8,C(150,138,126)),(1.95,0.,4.4,C(186,174,161)),(2.4,-.35,4.2,C(128,117,106)),(2.65,-1.,4.,C(40,35,31)),(2.8,-1.4,4.,C(47,42,38)),(5.4,-6.5,3.8,C(36,32,28)),(5.65,-7.0,3.7,C(13,10,8)),(6.1,-19.,3.4,C(7,5,4))]; V=[]; cc=[]; b=frame(T,0.,5.6); m=len(b)
        for ins,dy,r,col in rings: q=frame(T,ins,r); V.append(np.stack([q[:,0],yf(q)+dy,q[:,1]],1)); cc.append(np.tile(col,(m,1)))
        V=np.concatenate(V); i=np.arange(m); j=(i+1)%m; Tt=[]
        for k in range(len(rings)-1): Tt+= [np.stack([i+k*m,j+k*m,i+(k+1)*m],1),np.stack([j+k*m,j+(k+1)*m,i+(k+1)*m],1)]
        q=V[-m:]; o=len(V); V=np.concatenate([V,q.mean(0)[None]]); cc=np.concatenate(cc+[np.array([C(5,4,4)])]); Tt.append(np.stack([i+o-m,j+o-m,np.full(m,o)],1)); Tt=np.concatenate(Tt); a=V[Tt[len(i)*8]]; fn=np.cross(a[1]-a[0],a[2]-a[0]); D.add(V,Tt if fn[1]>0 else Tt[:,::-1],cc,ang=50.)
    D.add([(58,317,30.8),(140,317,30.8),(149,312,33.),(149,312,50),(140,317,60),(58,317,60)],[(0,4,1),(0,5,4),(1,3,2),(1,4,3)],C(12,10,9),n=np.tile([0,1.,0],(6,1)))                                       # dark wall behind the tips, so that the wheel does not show under the bumper
    # blades of the diffuser
    Y=lambda z:float(lay('rear',np.array([[30.,z]]))[0][0,1])
    for x,w0,w1,tl,part in ((0.,2.7,3.4,0.,Z),(41.,2.3,2.9,-1.6,D)):
        pr=np.array([(Y(57.)-3,57.6),(Y(56.)+.9,57.),(Y(52.)+2.,52.),(Y(45.)+2.8,45.),(Y(39.)+3.2,38.6),(Y(36.)+2.4,34.),(Y(36.)-2.5,32.6),(Y(36.)-9,32.8)]); m=len(pr); k=(57.6-pr[:,1])/25.; hw=w0+(w1-w0)*k; xc=x+tl*(1-k); cL,cD=C(56,51,48),C(27,25,23); bv=.9
        V=np.concatenate([np.stack([xc-hw,pr[:,0]-bv,pr[:,1]],1),np.stack([xc-hw+bv,pr[:,0],pr[:,1]],1),np.stack([xc+hw-bv,pr[:,0],pr[:,1]],1),np.stack([xc+hw,pr[:,0]-bv,pr[:,1]],1)]); i=np.arange(m-1); T=[]
        for a in range(3): T+= [np.stack([i+a*m,i+(a+1)*m,i+1+a*m],1),np.stack([i+1+a*m,i+(a+1)*m,i+1+(a+1)*m],1)]
        T=np.concatenate(T); f=np.cross(V[T[14,1]]-V[T[14,0]],V[T[14,2]]-V[T[14,0]]); T=T if f[1]>0 else T[:,::-1]; part.add(V,T,np.array([cD]*m+[cL]*(2*m)+[cD]*m),ang=30.)
        for sd in (0,3*m): F_=np.array([(sd,sd+a,sd+a+1) for a in range(1,m-1)]); f=np.cross(V[F_[2,1]]-V[F_[2,0]],V[F_[2,2]]-V[F_[2,0]]); F_=F_ if f[0]*(1 if sd else -1)>0 else F_[:,::-1]; part.add(V,F_,cD,ang=30.)
    # handles
    for yc,zc in ((16.6,159.9),(160.9,162.6)): grip(D,yc,zc)
    return D,L,Z
def grip(part,yc,zc,hl=16.4,hh=3.2):
    """door handle as drawn: a flat bar, light above and dark below, standing in front of a black surround with a deep shadow under it"""
    R=lambda a,b,c,d,r:ccw(dense(np.concatenate([np.stack([yc+X+r*np.cos(t),zc+Z+r*np.sin(t)],1) for X,Z,t in ((c-r,b+r,_Q-np.pi/2),(c-r,d-r,_Q),(a+r,d-r,_Q+np.pi/2),(a+r,b+r,_Q+np.pi))]),7.)); K=C(14,12,11)
    slab(part,R(-hl-2.6,-hh-3.7,hl+2.6,hh+2.3,6.0),'side',.8,-1.4,K,K,bevel=.4,step=40.)
    o=R(-hl,-hh,hl,hh,2.9); zb=zc-.25; cut=lambda f:ccw(np.array([q for q in _clipz(o,zb,f)]))
    slab(part,cut(1),'side',2.7,.4,C(68,63,60),C(52,48,45),bevel=.85,step=40.); slab(part,cut(-1),'side',2.5,.4,C(36,33,31),C(18,16,15),bevel=.5,step=40.)
_Q=np.linspace(0,np.pi/2,6)
def _clipz(o,zb,f):
    r=[]
    for a,b in zip(o,np.roll(o,-1,0)):
        A,B=(a[1]-zb)*f,(b[1]-zb)*f
        if A>=0: r.append(a)
        if A*B<0: r.append(a+(b-a)*A/(A-B))
    return r
def blobs():
    """mirrors and roof fin"""
    M=Part(); v,t=S.mesh(S.mirror,(112,-98,172),(184,-36,214),1.5); v=onto(S.mirror,v,3); n=unit(grad(S.mirror,v)); low=st(185.6,184.2,v[:,2]); c=np.array(C(58,54,51))*(1-low)[:,None]+np.array(C(24,21,20))*low[:,None]; c=c*(1-.38*st(200,188,v[:,2])*(1-low))[:,None]*(1+.22*st(202,207,v[:,2]))[:,None]
    gl=np.maximum(pdist(rounded(ccw(RV((581.5,135.5),(620,136),(625.5,146),(616,159),(604,163.5),(592.5,155.5))),3.),v[:,0],v[:,2]),np.where((v[:,1]>-60)&(n[:,1]>.3),-9.,9.)); M.add(v,t,c,n=n); G=Part(); raised(G,v,t,n,gl,.35,-.4,C(58,70,84),C(20,20,22),bevel=.3)
    v,t=S.mesh(S.fin,(-15,130,244),(15,192,274),1.3); v=onto(S.fin,v,3); n=unit(grad(S.fin,v)); k=st(250,268,v[:,2]); F_=Part(); F_.add(v,t,np.array(C(26,23,22))*(1-k)[:,None]+np.array(C(58,54,51))*k[:,None],n=n); return M,G,F_
# ================================================================ wheel (left side: its face looks to +x), hub at (0,0,0), whole
def lathe(part,prof,seg,cols,ang=40.,a0=0.,flip=False):
    """prof: (axial, radius) points; cols: one colour per point"""
    k=len(prof); a=a0+np.linspace(0,2*np.pi,seg+1)[:-1]; prof=np.array(prof,float); V=np.stack([np.repeat(prof[:,0],seg),np.outer(prof[:,1],np.cos(a)).ravel(),np.outer(prof[:,1],np.sin(a)).ravel()],1); i=np.arange(seg); j=(i+1)%seg; T=[]
    for r in range(k-1): T+= [np.stack([i+r*seg,j+r*seg,i+(r+1)*seg],1),np.stack([j+r*seg,j+(r+1)*seg,i+(r+1)*seg],1)]
    T=np.concatenate(T); part.add(V,T[:,::-1] if flip else T,np.repeat(np.array(cols,float),seg,0),ang=ang)
def wheel(seg=60):
    W=Part(); R=S.TR; g=lambda x,d=1.5:[(x+1.0,R),(x+.7,R-d),(x-.7,R-d),(x-1.0,R)]; TI,TR_,TL,TH=C(12,10,9),C(31,27,25),C(51,47,45),C(64,60,57)
    side=[(29.8,50.2,TI),(31.4,51.0,TI),(33.4,51.9,C(30,27,25)),(35.6,53.2,TL),(37.3,55.6,TH),(37.4,57.6,TH),(36.8,59.0,TL),(36.2,59.9,C(26,23,22)),(34.6,62.6,C(20,17,16)),(31.8,65.6,C(22,19,18)),(28.4,66.8,TR_)]; W2=[(a,r) for a,r,_ in side]; cc=[c for *_,c in side]
    for x in (20.6,9.6,-2.2,-13.6): W2+= g(x); cc+= [TR_,TI,TI,TR_]
    W2+= [(-28.4,66.8),(-32,65.6),(-36.4,61),(-37.5,57),(-35,52.4),(-30,50.4)]; cc+= [TR_,C(24,21,19),TL,TL,TI,TI]; lathe(W,W2,seg,cc,ang=34.,flip=True)
    for k in range(30):                                                                                                                     # cuts on the tyre shoulder
        a=2*np.pi*(k+.5)/30; e=np.array([0,-np.sin(a),np.cos(a)]); f=np.array([0,np.cos(a),np.sin(a)]); V=[]
        for x,r in ((22.4,R+.10),(28.4,66.92),(31.2,65.95),(32.6,64.75)): V+= [np.array([x,0,0])+f*r-e*.75,np.array([x,0,0])+f*r+e*.75]
        T=[]; [T.extend([(2*i,2*i+1,2*i+2),(2*i+1,2*i+3,2*i+2)]) for i in range(3)]; V=np.array(V); T=np.array(T); fn=np.cross(V[1]-V[0],V[2]-V[0]); W.add(V,T if fn@f>0 else T[:,::-1],C(11,9,8),n=np.tile(f,(8,1)))
    RM,RL=C(36,33,31),C(50,46,44)
    lathe(W,[(28.4,50.6),(30.0,50.1),(30.9,48.9),(30.4,47.4),(28.8,46.4),(25.4,45.4),(21.6,44.8),(20.2,44.6),(6.0,44.2),(-6.,44.)],seg,[TI,C(16,14,13),C(27,24,23),C(46,43,41),C(41,38,36),C(37,34,32),C(28,25,24),C(8,6,6),C(8,6,6),C(7,5,5)],ang=45.); lathe(W,[(-5.5,44.4),(-5.5,.3)],36,[C(10,8,7)]*2)
    lathe(W,[(3.0,33.4),(6.2,33.4),(6.4,32.6),(6.4,17.),(3.,15.)],44,[C(16,14,13),C(26,24,23),C(47,45,43),C(43,41,39),C(14,12,11)],ang=30.)
    ax=pc([(9,16.2),(14,15.6),(22,16.6),(30,19.6),(38,24.2),(44,28.2),(47.4,30.4)]); wd=pc([(9,7.0),(14,6.5),(24,6.4),(36,6.9),(44,7.6),(47.4,8.6)]); dp=pc([(9,8),(24,7),(40,7.5),(47.4,9.)]); rs=np.array([9,14,20,26,32,38,43,46.9])
    for k in range(8):
        a=np.radians(22.5+45*k); f=np.array([0,np.cos(a),np.sin(a)]); e=np.array([0,-np.sin(a),np.cos(a)]); V=[]; cs=[]
        for r in rs:
            w,x,d=wd(r)/2,ax(r),dp(r); b=min(1.25,w*.4)
            for s,dx,c in ((-w-.5,-d,C(11,9,8)),(-w,-b,C(28,25,23)),(-w+b,0,C(50,46,44)),(w-b,0,C(39,36,34)),(w,-b,C(26,23,21)),(w+.5,-d,C(10,8,7))): V.append(f*r+e*s+np.array([x+dx,0,0])); cs.append(c)
        V=np.array(V); T=[]; m=6
        for i in range(len(rs)-1):
            for j in range(m-1): A,B,Cc,Dd=i*m+j,i*m+j+1,(i+1)*m+j,(i+1)*m+j+1; T+= [(A,B,Cc),(B,Dd,Cc)]
        T=np.array(T); fn=np.cross(V[T[4,1]]-V[T[4,0]],V[T[4,2]]-V[T[4,0]]); W.add(V,T if fn[0]>0 else T[:,::-1],np.array(cs),ang=32.)
    lathe(W,[(8.,13.4),(15.4,13.2),(17.2,12.0),(17.6,9.2),(16.6,8.6),(16.8,7.6),(19.2,7.2),(20.0,6.2),(20.0,5.0),(19.4,4.7),(19.9,4.2),(20.3,2.4),(20.4,.02)],36,[C(10,8,8),C(24,21,20),C(34,31,29),C(28,25,24),C(11,9,9),C(13,11,10),C(50,46,44),C(66,62,59),C(60,56,53),C(20,18,17),C(30,28,26),C(35,32,30),C(37,34,32)],ang=40.)
    for k in range(5):
        a=np.radians(90+72*k); c0=np.array([17.4,10.6*np.cos(a),10.6*np.sin(a)]); b=np.linspace(0,2*np.pi,7)[:-1]; V=np.concatenate([np.stack([np.zeros(6),1.35*np.cos(b),1.35*np.sin(b)],1)+c0,np.stack([np.full(6,1.3),1.0*np.cos(b),1.0*np.sin(b)],1)+c0,[c0+[1.4,0,0]]]); i=np.arange(6); j=(i+1)%6; T=np.concatenate([np.stack([i,j,i+6],1),np.stack([j,j+6,i+6],1),np.stack([i+6,j+6,np.full(6,12)],1)]); W.add(V,T,C(58,54,51),ang=30.)
    return W
def wheel_far(seg=22):
    """the same wheel for the distance: plain tyre, rim, eight spokes, hub (about 900 triangles)"""
    W=Part(); R=S.TR; TI,TR_,TL,TH=C(12,10,9),C(27,24,22),C(51,47,45),C(64,60,57); s=1/np.cos(np.pi/seg)**.5                                          # the polygon as large as the circle
    P=[(29.0,50.0,TI),(33.4,51.9,C(30,27,25)),(36.4,54.4,TL),(37.4,57.0,TH),(36.6,59.4,C(40,36,34)),(34.4,62.8,C(20,17,16)),(28.4,66.9,TR_),(20.6,R,TR_),(-13.6,R,TR_),(-28.4,66.9,TR_),(-36.4,61,TL),(-37.5,57,TL),(-30,50.4,TI)]; lathe(W,[(a,q*s) for a,q,_ in P],seg,[c for *_,c in P],ang=60.,flip=True)
    P=[(28.4,50.6,C(16,14,13)),(30.8,48.9,C(35,32,30)),(25.4,45.4,C(37,34,32)),(20.2,44.6,C(8,6,6)),(2.,44.,C(8,6,6)),(2.,33.4,C(12,10,9)),(5.8,33.2,C(34,31,29)),(6.4,31.,C(45,43,41)),(6.4,15.,C(40,38,36))]; lathe(W,[(a,q) for a,q,_ in P],seg,[c for *_,c in P],ang=50.)
    for k in range(8):
        a=np.radians(22.5+45*k); f=np.array([0,np.cos(a),np.sin(a)]); e=np.array([0,-np.sin(a),np.cos(a)]); V=[]; cs=[]
        for q,x,w in ((9.,16.2,3.5),(30.,19.6,3.3),(47.2,30.4,4.2)):
            for t,dx,c in ((-w-.4,-7.,C(11,9,8)),(-w,0.,C(44,40,38)),(w,0.,C(38,35,33)),(w+.4,-7.,C(10,8,7))): V.append(f*q+e*t+np.array([x+dx,0,0])); cs.append(c)
        T=[(i*4+j,i*4+j+1,i*4+j+4) for i in range(2) for j in range(3)]+[(i*4+j+1,i*4+j+5,i*4+j+4) for i in range(2) for j in range(3)]; V=np.array(V); T=np.array(T); fn=np.cross(V[T[1,1]]-V[T[1,0]],V[T[1,2]]-V[T[1,0]]); W.add(V,T if fn[0]>0 else T[:,::-1],np.array(cs),ang=40.)
    lathe(W,[(8.,13.4),(15.4,13.0),(17.4,9.),(20.0,5.6),(20.2,4.2),(20.4,.02)],10,[C(10,8,8),C(26,23,22),C(18,16,15),C(56,52,50),C(32,29,27),C(36,33,31)],ang=50.); return W
def caliper(sign):
    """red brake caliper, a slim crescent: sign +1 behind the hub (front wheels), -1 in front of it (rear wheels)"""
    K=Part(); u=np.linspace(-1,1,17); RD,RL,RS=C(152,25,19),C(186,37,28),C(84,11,9); prof=[(6.6,1.,RS),(11.6,1.,RD),(13.2,.90,RL),(13.9,.50,RL),(13.2,.12,RD),(11.6,0.,RD),(6.6,0.,RS)]; V=[]; c=[]                       # x, position between the inner (0) and outer (1) edge
    for q in u:
        a0,a1=np.radians(42.)*q,np.radians(52.)*q; I=np.array([np.cos(a0),np.sin(a0)])*23.6; O=np.array([np.cos(a1),np.sin(a1)])*33.8
        for x,k,col in prof: p=I+(O-I)*k; V.append((x,sign*p[0],p[1])); c.append(col)
    V=np.array(V); m=len(prof); T=[]
    for i in range(len(u)-1):
        for j in range(m-1): A=i*m+j; T+= [(A,A+1,A+m),(A+1,A+m+1,A+m)]
    n=len(V); T+= [(0,j+1,j) for j in range(1,m-1)]+[(n-m,n-m+j,n-m+j+1) for j in range(1,m-1)]; T=np.array(T); k0=V.mean(0)*[1,.86,1]; f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); ce=V[T].mean(1); ax=np.stack([np.full(len(T),9.),sign*27.5*np.cos(np.arctan2(ce[:,2],sign*ce[:,1])),27.5*np.sin(np.arctan2(ce[:,2],sign*ce[:,1]))],1); s=((ce-ax)*f).sum(1)<0; T[s]=T[s][:,::-1]
    for e,o in ((n and slice(-2*(m-2),-(m-2)),-1.),(slice(-(m-2),None),1.)): q=T[e]; fz=np.cross(V[q[:,1]]-V[q[:,0]],V[q[:,2]]-V[q[:,0]])[:,2]; w=fz*o<0; q[w]=q[w][:,::-1]; T[e]=q
    K.add(V,T,np.array(c),ang=35.); return K
if __name__=='__main__':
    import time; t0=time.time(); out={}
    LA,LR,LD=lamps(); import tail; TA,TB_=tail.build(Part); G=grilles(); D,RL,CZ=details(); M,MG,FN=blobs(); W=wheel(); out.update(light=LA,frame=LR,lamp_dark=LD,tbase=TA,tbar=TB_,grille=G,detail=D,centre=CZ,reflect=RL,mirror=M,mirror_glass=MG,fin=FN,wheel=W,wheel_far=wheel_far(),cal_f=caliper(1),cal_r=caliper(-1)); d={}
    for k,p in out.items():
        for a,b in zip('vtncg',p.mesh()): d[k+'_'+a]=b
    np.savez(S.B('more.npz'),**d); print('%.1f s'%(time.time()-t0),{k:len(d[k+'_v']) for k in out})

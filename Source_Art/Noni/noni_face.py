"""Noni, step 4: eyes, eyeliner with lash, eyelids, nose, mouth as clean patches that lie on the finished head mesh, with expression targets -> build/face.npz
Every outline is traced from ref/Noni/Outfit/Front.png and written down in its pixels (px, py); her RIGHT eye is the one on the left of the picture."""
import numpy as np, os
from scipy.ndimage import gaussian_filter, map_coordinates, minimum_filter
from scipy.interpolate import PchipInterpolator
import noni_shape as S
H=os.path.dirname(os.path.abspath(__file__)); out={}; K=.001209; X_=lambda px:(317.3-np.asarray(px,float))*K; Z_=lambda py:1.7113-np.asarray(py,float)*K
A=lambda *p:np.array(p,float)
# ---- depth maps of the front of the head mesh, one for each expression that moves it
Q0=np.load(os.path.join(H,'build','quad_head.npz')); HV=Q0['v'].astype(float); q=Q0['q']; T0=np.concatenate([q[:,:3],q[q[:,3]>=0][:,[0,2,3]]]); GX,GZ,GH=-.21,1.27,.0010; NX,NZ=421,400
def depth(v):
    D=np.full((NZ,NX),.12); t=v[T0]; t=t[t[:,:,1].min(1)<.10]; g=np.stack([(t[:,:,0]-GX)/GH,(t[:,:,2]-GZ)/GH],-1)
    for (a,b,c),y in zip(g,t[:,:,1]):
        x0,z0=np.maximum(np.ceil(np.minimum(np.minimum(a,b),c)-1e-6).astype(int),0); x1,z1=np.minimum(np.floor(np.maximum(np.maximum(a,b),c)+1e-6).astype(int),(NX-1,NZ-1)); e=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if x1<x0 or z1<z0 or abs(e)<1e-9: continue
        X,Z=np.meshgrid(np.arange(x0,x1+1),np.arange(z0,z1+1)); w1=((X-a[0])*(c[1]-a[1])-(Z-a[1])*(c[0]-a[0]))/e; w2=((b[0]-a[0])*(Z-a[1])-(b[1]-a[1])*(X-a[0]))/e; m=(w1>-1e-6)&(w2>-1e-6)&(w1+w2<1+1e-6); d=D[z0:z1+1,x0:x1+1]; d[m]=np.minimum(d[m],(y[0]+(y[1]-y[0])*w1+(y[2]-y[0])*w2)[m])
    return D
E_=S.expr(HV); DM={k:depth(v) for k,v in dict(Basis=HV,**E_).items()}; SM={k:gaussian_filter(np.minimum(d,gaussian_filter(d,2.0)),1.2) for k,d in DM.items()}
def surf(x,z,off=0,shape='Basis',flat=0):
    """points on the head at (x,z), lifted by off along the smoothed normal; never below the mesh by more than a negative off asks for"""
    d=SM[shape] if not flat else gaussian_filter(minimum_filter(DM[shape],size=flat),flat*.5); s=lambda a,b:map_coordinates(d,[(np.ravel(b)-GZ)/GH,(np.ravel(a)-GX)/GH],order=1,mode='nearest'); x=np.ravel(np.asarray(x,float)); z=np.ravel(np.asarray(z,float)); y=s(x,z); e=.0045
    n=np.stack([(s(x+e,z)-s(x-e,z))/(2*e),-np.ones(len(x)),(s(x,z+e)-s(x,z-e))/(2*e)],-1); n/=np.linalg.norm(n,axis=1,keepdims=True); return np.stack([x,y,z],-1)+n*np.broadcast_to(np.ravel(np.asarray(off,float)),x.shape)[:,None],n
def grid(n,m): return np.array([[j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i] for j in range(m-1) for i in range(n-1)])
def put(name,v,q,uv,**t):
    out[name+'_v']=v; out[name+'_q']=q; out[name+'_uv']=uv
    for k,x in t.items(): out[f'{name}_{k}']=x
def poly(pts,n=600):
    """smooth curve through the traced points, evenly spaced"""
    c=S.spline([(*p,0) for p in pts],24)[:,:2]; L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]); u=np.linspace(0,L[-1],n); return np.stack([np.interp(u,L,c[:,0]),np.interp(u,L,c[:,1])],1)
def at(c,t): t=np.clip(np.asarray(t,float),0,1)*(len(c)-1); i=np.minimum(t.astype(int),len(c)-2); f=(t-i)[...,None]; return c[i]*(1-f)+c[i+1]*f
near=lambda c,p:np.argmin(((c-np.asarray(p,float))**2).sum(1))/(len(c)-1)
# ---------------------------------------------------------------- traced outlines
EYE=poly([(275,240),(276,232),(274.7,222),(271.5,212),(266.5,203),(260,195),(253,189),(246.5,185.7),(239,184),(230,185.5),(221,189.5),(214.5,196),(211.7,203.5),(211,212),(212.7,221),(216.7,230),(223,237),(232,242),(243,244.9),(254,245.3),(265,243.3),(275,240)],1200)
LU=poly([(276.8,242.2),(278.6,232),(278.2,220),(276,209),(272,198),(265.5,187.5),(256.5,179),(246,174.2),(236,172.2),(227,172.8),(218,176.0),(210,180.8),(204.5,183.0),(200,181.8),(196.2,177.4),(194.6,170.6)]); LD=poly([(194.6,170.6),(192.0,177.0),(191.8,184.5),(194.0,191.8),(197.8,198.0),(202.5,202.5)]); LB=poly([(202.5,202.5),(202.3,209),(204.2,217.5),(208.3,226),(214.2,233.5),(222,239.8),(232,244.5),(243,247.2),(254,247.6),(266,245.4),(276.8,242.2)])
CREASE=poly([(278.6,214),(276.0,199),(271,186),(263,174.5),(252,167),(240,164),(228.5,165.2),(218,170.6),(209.5,179.6)])
# matching points: (on the eye, curve and point on the outer edge, columns up to the next one)
MATCH=[((275,240),LU,(276.8,242.2),5),((274.7,222),LU,(278.2,220),5),((266.5,203),LU,(272,198),5),((253,189),LU,(256.5,179),5),((239,184),LU,(236,172.2),4),((230,185.5),LU,(227,172.8),4),((221,189.5),LU,(210,180.6),3),((217,193),LU,(200,181.8),3),((214.2,196.6),LU,(194.6,170.6),4),((212.6,200.4),LD,(194.0,191.8),3),((211.3,206),LD,(202.5,202.5),2),((211.1,213),LB,(202.8,212),3),((216.7,230),LB,(212.5,231.7),4),((232,242),LB,(231,244.2),4),((254,245.3),LB,(254,247.6),4),((275,240),LB,(276.8,242.2),0)]
I,O,tag,par=[],[],[],[]                                                                           # inner and outer point of every column; tag 0 top, 1 lash, 2 below; par = 0 nose side .. 1 outer side
te=[near(EYE,m[0]) for m in MATCH]; te[0],te[-1]=0,1
for k,(a,b) in enumerate(zip(MATCH,MATCH[1:])):
    cv=b[1]; t0=0 if a[1] is not cv else near(cv,a[2]); t1=near(cv,b[2]); n=a[3]
    for j in range(n+(k==len(MATCH)-2)): f=j/n; I.append(at(EYE,te[k]+(te[k+1]-te[k])*f)); O.append(at(cv,t0+(t1-t0)*f) if a[1] is cv or j or k==0 else a[1][-1]); tag.append(0 if k<6 else 1 if k<10 else 2)
I,O,tag=np.array(I),np.array(O),np.array(tag); nc=len(I); c_=np.arange(nc)
top,las,low=np.flatnonzero(tag==0),np.flatnonzero(tag==1),np.flatnonzero(tag==2)
arc=lambda p:np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))])
pt=arc(I[np.append(top,las[0])]); pt=pt/pt[-1]; pb=arc(I[np.concatenate([[las[-1]],low])]); pb=1-pb/pb[-1]
def closed(line,thick,root):
    """eyeliner on a closed eye: a line with the lash hanging on its outer end"""
    L=poly(line); I2,O2=I.copy(),O.copy(); nrm=lambda t:(lambda d:np.stack([d[:,1],-d[:,0]],1)/np.linalg.norm(d,axis=1,keepdims=True))(at(L,t+.01)-at(L,t-.01)); up=lambda t:(lambda n:n*np.where(n[:,1:]>0,-1,1))(nrm(t)); th=thick*(.18+.82*np.sin(np.pi*np.clip(pt[:-1]*.62,0,1))**1.2)
    I2[top]=at(L,pt[:-1]*.96); O2[top]=I2[top]+up(pt[:-1]*.96)*th[:,None]; e=np.array(root,float); f=np.linspace(.96,1,len(las)); I2[las]=at(L,f); O2[las]=L[-1]+(O[las]-e)*.92; I2[low]=at(L,pb[1:]); O2[low]=I2[low]-up(pb[1:])*.9; return L,I2,O2
BLINK=closed([(276.0,229.0),(268,235.0),(256,239.0),(243,239.8),(230,236.8),(219,230.0),(209.5,218.5)],9.5,(205.5,193)); HAPPY=closed([(275.5,226.0),(268.5,213.5),(258,204.5),(245,200.6),(231,202.0),(219.5,208.6),(209.0,221.0)],9.5,(205.5,196))
# ---------------------------------------------------------------- eyes
C0=A(246.5,214.5); NR,NA=9,44
def disc(k=1.0): th=np.linspace(0,1,NA,endpoint=False); b=at(EYE,th); r=np.linspace(0,1,NR+1)[1:]; return np.concatenate([C0[None]]+[C0+(b-C0)*q*k for q in r]),np.concatenate([[0]]+[np.full(NA,q) for q in r])
P,rad=disc(); eq=[[0,1+(j+1)%NA,1+j,-1] for j in range(NA)]+[[1+i*NA+j,1+i*NA+(j+1)%NA,1+(i+1)*NA+(j+1)%NA,1+(i+1)*NA+j] for i in range(NR-1) for j in range(NA)]; eq=np.array(eq)
dome=.0010+.0070*np.sqrt(np.maximum(0,1-rad**2)); lay=np.linspace(0,1,7); LH=np.array([.0016,.0042,.0056,.0060,.0052,.0030,-.0010])                 # profile of the liner from the eye outwards
PL=np.interp(P[:,0],[211,276],[1,0]); squash=lambda L,y=0:at(L,PL)+(P-C0)*[0,.04]+[0,y]
for s,N in ((1,'L'),(-1,'R')):
    m3=lambda p,off,**k:surf(s*X_(p[...,0]),Z_(p[...,1]),off,**k)[0]
    uv=np.stack([.5-s*(P[:,0]-245)/90,.5-(P[:,1]-215)/90],1)                                       # 90 reference pixels fill the texture tile
    put('eye'+N,m3(P,dome),eq,uv,**{'Blink'+N:m3(squash(BLINK[0],1.5),-.0045),'Happy':m3(squash(HAPPY[0],2.5),-.0045,shape='Happy'),'Wide':m3(C0+(P-C0)*1.07,dome),'Smile':m3(P,dome,shape='Smile'),'Open':m3(P,dome,shape='Open')})
    # eyeliner: closed shell, so that the lash can stand off the head
    lift=np.zeros(nc); tip=np.linalg.norm(O-A(194.6,170.6),axis=1); lift=np.where(tag==1,.0150*np.clip(1-tip/24,0,1)**1.1,0)
    def shell(I,O,hk=1.0,lk=1.0,**k):
        V=[]; th=np.clip(np.linalg.norm(O-I,axis=1)/9,.35,1)
        for side in (0,1):
            for w,h in zip(lay,LH): e=.5*(1-np.cos(np.pi*w)) if 0 else w; hh=h*th*hk+lift*lk*w**1.5; V.append(m3(I+(O-I)*e,hh if side==0 else np.where(tag==1,np.minimum(hh-.0009,hh-.0030*(1-w)-.0004),-.0035),**k))
        return np.concatenate(V)
    g=grid(nc,len(lay)); f=np.concatenate([g,g[:,::-1]+nc*len(lay)]); e=(len(lay)-1)*nc; L2=nc*len(lay); f=np.concatenate([f,[[e+i,e+i+1,L2+e+i+1,L2+e+i] for i in range(nc-1)]]); Ow=C0+(O-C0)*1.07; Iw=C0+(I-C0)*1.07
    put('lash'+N,shell(I,O),f,np.zeros((L2*2,2)),**{'Blink'+N:shell(BLINK[1],BLINK[2],1.35),'Happy':shell(HAPPY[1],HAPPY[2],1.35,shape='Happy'),'Wide':shell(Iw,Ow),'Smile':shell(I,O,shape='Smile'),'Open':shell(I,O,shape='Open')})
    # upper lid: soft raised band between crease and liner; it closes over the eye
    ti=np.concatenate([np.linspace(.03,1,26)]); cr=at(CREASE,ti); U=np.concatenate([O[top],O[las[:1]]]); lt=(pt-pt[0]); lo=np.stack([np.interp(ti,lt,U[:,0]),np.interp(ti,lt,U[:,1])],1); rows=np.linspace(0,1,6); bul=np.array([-.0012,.0022,.0036,.0040,.0038,.0030])
    def lid(low_,ex=0,dy=0,**k): return np.concatenate([m3(cr+[0,dy]+(low_-cr-[0,dy])*r,b+ex*np.sin(np.pi*r)**.8*np.sin(np.pi*np.clip(ti,.02,.98)),**k) for r,b in zip(rows,bul)])
    clo=lambda B_:at(B_[0],ti*.96)-[0,4.5]; put('lid'+N,lid(lo),grid(len(ti),6),np.stack([np.tile(ti,6),1-np.repeat(rows,len(ti))],1),**{'Blink'+N:lid(clo(BLINK),.0040,2),'Happy':lid(clo(HAPPY),.0022,-1,shape='Happy'),'Wide':lid(C0+(lo-C0)*1.07,0,-3),'Smile':lid(lo,shape='Smile'),'Open':lid(lo,shape='Open')})
# ---------------------------------------------------------------- mouth: the smile is the lower edge of the muzzle; opening underneath
HL=poly([(317.3,285.6),(311,289.4),(303,292.4),(293,293.2),(282,291.2),(273,286.6),(266,279.6),(262,272),(260.4,266.6)],200); MW=X_(260.4)                                             # half of the lip line, from the middle to the corner
def lipline(u,up=0,wide=1.0): h=at(HL,np.abs(u)); return np.sign(u)*X_(h[:,0])*wide,Z_(h[:,1])+up*np.abs(u)**1.6
def tube(x,z,r,flat=.55,off=.0004,seg=8,**k):
    p,n=surf(x,z,off,**k); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; b=np.cross(n,t); b/=np.linalg.norm(b,axis=1,keepdims=True)+1e-9; a=np.arange(seg)*2*np.pi/seg; r=np.broadcast_to(r,(len(p),))
    return (p[:,None]+b[:,None]*(np.cos(a)[None,:,None]*r[:,None,None])+n[:,None]*(np.sin(a)[None,:,None]*(r*flat+.0010)[:,None,None])).reshape(-1,3)
tubeq=lambda n,seg=8:np.array([[i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j] for i in range(n-1) for j in range(seg)])
SH3=('Smile','Happy','Open'); upk=dict(Basis=0,Smile=.0050,Happy=.0055,Open=.0040); wdk=dict(Basis=1,Smile=1.045,Happy=1.04,Open=1.0)
u=np.concatenate([-np.linspace(1,0,20),np.linspace(0,1,20)[1:]]); r=.0023+.0004*np.sin(np.pi*np.abs(u)); r[[0,-1]]=.0016; f=lambda k:tube(*lipline(u,upk[k],wdk[k]),r,shape=k); put('lip',f('Basis'),tubeq(len(u)),np.zeros((len(u)*8,2)),**{k:f(k) for k in SH3})
for s,N in ((1,'L'),(-1,'R')):                                                                    # dimple at each corner
    d=poly([(266.0,268.2),(263.4,265.8),(259.8,265.6),(256.4,267.6),(253.8,271.6)],9)
    def dim(k): x,z=lipline(np.array([s*1.0]),upk[k],wdk[k]); return tube(x+s*(X_(d[:,0])-MW),z+Z_(d[:,1])-Z_(266.6),np.array([.0006,.0016,.0021,.0023,.0023,.0021,.0017,.0012,.0004]),shape=k)
    put('dim'+N,dim('Basis'),tubeq(9),np.zeros((72,2)),**{k:dim(k) for k in SH3})
z=np.linspace(Z_(268),Z_(286.2),6); put('phil',tube(z*0,z,np.full(6,.0020)),tubeq(6),np.zeros((48,2)),**{k:tube(z*0,z,np.full(6,.0020),shape=k) for k in SH3})
nu,nv=29,11; U,W=np.meshgrid(np.linspace(-1,1,nu),np.linspace(0,1,nv)); uu,ww=U.ravel(),W.ravel()
def mouth(w0,deep,k,off,p=2.3): x,z=lipline(uu*w0,upk[k],wdk[k]); e=np.maximum(0,1-np.abs(uu)**p)**.60; mid=Z_(289)+upk[k]*.2; zb=z-deep*e; return surf(x*(1-.10*ww*np.abs(uu)),z+(zb-z)*ww,off+(.0008*np.sin(np.pi*ww) if off>0 else 0),shape=k,flat=9 if off>0 else 0)[0]
put('mouth',mouth(.80,.0010,'Basis',-.0030),grid(nu,nv),np.stack([.5+.5*uu,1-ww],1),Smile=mouth(.80,.0010,'Smile',-.0030),Happy=mouth(.80,.0010,'Happy',-.0030),Open=mouth(.82,.0400,'Open',.0016))
def lower(k,w0,deep,off): uq=np.linspace(-1,1,31); x,z=lipline(uq*w0,upk[k],wdk[k]); e=np.maximum(0,1-np.abs(uq)**2.3)**.60; return tube(x*(1-.10*np.abs(uq)),z-deep*e,.0019*np.ones(31),off=off,shape=k)
put('lowlip',lower('Basis',.80,.0008,-.0035),tubeq(31),np.zeros((31*8,2)),Smile=lower('Smile',.80,.0008,-.0035),Happy=lower('Happy',.80,.0008,-.0035),Open=lower('Open',.82,.0400,.0016))
# ---------------------------------------------------------------- nose: inflated outline with a flat front, and two nostrils
NH=poly([(317.3,248.6),(309,247.6),(300,246.6),(293,247.2),(289.3,251.0),(291.0,256.6),(297,261.0),(305,265.2),(311.5,268.8),(317.3,271.2)],24); full=np.concatenate([NH,(NH*[-1,1]+[634.6,0])[-2:0:-1]]); nn=len(full); c=A(317.3,256.0)
def nose(k='Basis'):
    rr=[0,.35,.62,.82,.94,1.0,1.03]; P=np.concatenate([[c]]+[c+(full-c)*q for q in rr[1:]]); q=np.concatenate([[0]]+[np.full(nn,x) for x in rr[1:]]); v,_=surf(X_(P[:,0]),Z_(P[:,1]),0,shape=k); base=surf([0],[Z_(258)],0,shape=k)[0][0,1]; h=.0105*np.maximum(0,1-np.minimum(q,1)**3.2)**.55; v[:,1]=np.minimum(v[:,1]*.45+base*.55,v[:,1])-h-.0010; v[:,1]+=.16*(v[:,2]-Z_(258)); v[q>1,1]+=.0060; return v
nq=[[0,1+(j+1)%nn,1+j,-1] for j in range(nn)]+[[1+i*nn+j,1+i*nn+(j+1)%nn,1+(i+1)*nn+(j+1)%nn,1+(i+1)*nn+j] for i in range(5) for j in range(nn)]; rk=np.concatenate([[0]]+[np.full(nn,x) for x in (.35,.62,.82,.94,1,1)]); zz=nose()[:,2]; put('nose',nose(),np.array(nq),np.stack([.5+0*zz,np.clip((zz-Z_(271.2))/(Z_(246.6)-Z_(271.2)),0,1)],1),**{k:nose(k) for k in SH3})
from scipy.interpolate import LinearNDInterpolator
for s,N in ((1,'L'),(-1,'R')):
    g=poly([(298.4,256.6),(301.6,257.2),(304.4,259.4),(306.2,262.0),(307.4,265.0)],8)
    def nos(k):
        v=nose(k); L=LinearNDInterpolator(v[:,[0,2]],v[:,1]); x,z=s*X_(g[:,0]),Z_(g[:,1]); y=L(np.stack([x,z],1)); p=np.stack([x,y-.0004,z],1); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); n=np.tile([0,-1.,0],(8,1)); b=np.cross(n,t); b/=np.linalg.norm(b,axis=1,keepdims=True); a=np.arange(8)*np.pi/4; r=np.array([.0008,.0022,.0028,.0029,.0027,.0023,.0016,.0006]); return (p[:,None]+b[:,None]*(np.cos(a)[None,:,None]*r[:,None,None])+n[:,None]*(np.sin(a)[None,:,None]*(r*.22)[:,None,None])).reshape(-1,3)
    put('nos'+N,nos('Basis'),tubeq(8),np.zeros((64,2)),**{k:nos(k) for k in SH3})
# ---------------------------------------------------------------- whiskers: root, middle and end in the picture; they bow forward and lie clear of the cheeks
for s,N in ((1,'L'),(-1,'R')):
    W_=[]
    for a,b,e in (((243,254.5),(182,243.6),(121,257)),((242,261.2),(182,260.6),(125,287)),((241,268.6),(190,279.5),(148,314))):
        P3=[]
        for t in np.linspace(0,1,12):
            p=(1-t)*(1-2*t)*A(*a)+4*t*(1-t)*A(*b)+t*(2*t-1)*A(*e); x,z=X_(p[0]),Z_(p[1]); r0=surf([X_(a[0])],[Z_(a[1])],-.002)[0][0]; y=r0[1]-.014*np.sin(np.pi*t*.6)+.105*t**1.8; P3.append((s*x,y,z))
        W_.append(P3)
    out['wh'+N]=np.array(W_)
np.savez(os.path.join(H,'build','face.npz'),**out); print('face',len(out),'columns',nc)

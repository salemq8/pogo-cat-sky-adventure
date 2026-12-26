"""Basbousa (rework), step 4: eyes, eyeliner with winged lash, eyelids, nose, mouth and whiskers as clean patches that lie on the finished head mesh, with expression targets -> build/face.npz
Every outline is traced from the front view of reference/basbousa_reference.png and written down in its pixels (px, py), both eyes averaged; her RIGHT eye is the one on the left of the picture."""
import numpy as np, os
from scipy.ndimage import gaussian_filter, map_coordinates, minimum_filter
from scipy.interpolate import LinearNDInterpolator
import bas_shape as S
H=os.path.dirname(os.path.abspath(__file__)); out={}; M=2.4; K=.0035/M; X_=lambda v:(158.5*M-np.asarray(v,float))*K; Z_=lambda v:1.761-np.asarray(v,float)*K      # work in fine pixels: 2.4 of them are one pixel of the picture
R=lambda *p:[(a*M,b*M) for a,b in p]; A=lambda x,y:np.array([x*M,y*M],float)
# ---- depth maps of the front of the head mesh, one for each expression that moves it
Q0=np.load(os.path.join(H,'build','quad_head.npz')); HV=Q0['v'].astype(float); q=Q0['q']; T0=np.concatenate([q[:,:3],q[q[:,3]>=0][:,[0,2,3]]]); GX,GZ,GH=-.255,1.095,.00125; NX,NZ=409,392
def depth(v):
    D=np.full((NZ,NX),.14); t=v[T0]; t=t[t[:,:,1].min(1)<.12]; g=np.stack([(t[:,:,0]-GX)/GH,(t[:,:,2]-GZ)/GH],-1)
    for (a,b,c),y in zip(g,t[:,:,1]):
        x0,z0=np.maximum(np.ceil(np.minimum(np.minimum(a,b),c)-1e-6).astype(int),0); x1,z1=np.minimum(np.floor(np.maximum(np.maximum(a,b),c)+1e-6).astype(int),(NX-1,NZ-1)); e=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if x1<x0 or z1<z0 or abs(e)<1e-9: continue
        X,Z=np.meshgrid(np.arange(x0,x1+1),np.arange(z0,z1+1)); w1=((X-a[0])*(c[1]-a[1])-(Z-a[1])*(c[0]-a[0]))/e; w2=((b[0]-a[0])*(Z-a[1])-(b[1]-a[1])*(X-a[0]))/e; m=(w1>-1e-6)&(w2>-1e-6)&(w1+w2<1+1e-6); d=D[z0:z1+1,x0:x1+1]; d[m]=np.minimum(d[m],(y[0]+(y[1]-y[0])*w1+(y[2]-y[0])*w2)[m])
    return D
E_=S.expr(HV); DM={k:depth(v) for k,v in dict(Basis=HV,**E_).items()}; SM={k:gaussian_filter(np.minimum(d,gaussian_filter(d,2.0)),1.2) for k,d in DM.items()}
def surf(x,z,off=0,shape='Basis',flat=0):
    """points on the head at (x,z), lifted by off along the smoothed normal; never below the mesh by more than a negative off asks for"""
    d=SM[shape] if not flat else gaussian_filter(minimum_filter(DM[shape],size=flat),flat*.5); s=lambda a,b:map_coordinates(d,[(np.ravel(b)-GZ)/GH,(np.ravel(a)-GX)/GH],order=1,mode='nearest'); x=np.ravel(np.asarray(x,float)); z=np.ravel(np.asarray(z,float)); y=s(x,z); e=.0055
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
EYE=poly(R((141.7,136.2),(142.3,133.4),(141.9,130.4),(140.9,127.4),(139.3,124.4),(137.1,121.4),(134.3,118.7),(131.0,116.7),(127.4,115.7),(123.8,115.8),(120.4,116.8),(117.4,118.4),(115.2,120.5),(113.9,123.0),(113.8,125.8),(114.8,128.9),(116.6,131.8),(119.0,134.5),(122.0,136.8),(125.7,138.4),(130.0,138.9),(134.5,138.6),(138.6,137.7),(141.7,136.2)),1200)
LU=poly(R((144.4,139.4),(145.9,137.4),(146.2,134.8),(145.7,132.2),(144.6,129),(143.3,126),(141.7,123),(139.8,120),(137.5,117.2),(135,115),(132,113.1),(129,112.0),(125.5,111.5),(121.7,111.8),(118.2,112.7),(115.2,114.0),(112.4,115.5),(109.6,116.6),(106.8,116.9),(103.9,116.5)))
LD=poly(R((103.9,116.5),(105.6,118.8),(107.6,120.8),(109.6,122.7),(110.8,124.9))); LB=poly(R((110.8,124.9),(111.5,127.3),(112.6,130.0),(114.2,132.7),(116.4,135.2),(119.1,137.3),(122.4,139.1),(126.1,140.2),(130.5,140.6),(135.0,140.2),(138.8,139.3),(141.6,138.6),(144.4,139.4)))
CREASE=poly(R((148.0,133.5),(147.3,129),(145.6,124.5),(142.8,119.6),(138.8,114.8),(133.4,110.6),(126.8,108.6),(120.3,108.8),(114.6,110.6),(110,113.2)))
# matching points: (on the eye, curve and point on the outer edge, columns up to the next one)
r=lambda a,b:(a*M,b*M)
MATCH=[(r(141.7,136.2),LU,r(144.4,139.4),5),(r(142.3,133.4),LU,r(146.1,134.3),5),(r(140.9,127.4),LU,r(144.1,127.8),5),(r(137.1,121.4),LU,r(139.8,120),5),(r(131.0,116.7),LU,r(132.4,113.3),5),(r(123.8,115.8),LU,r(123.6,111.6),4),(r(119.2,117.3),LU,r(116.8,113.3),3),(r(117.2,118.6),LU,r(111.8,115.8),3),(r(115.4,120.2),LU,r(103.9,116.5),4),(r(114.5,121.6),LD,r(107.6,120.8),3),(r(113.9,123.2),LD,r(110.8,124.9),2),(r(113.7,125.4),LB,r(111.3,126.7),3),(r(115.6,130.3),LB,r(113.2,131.1),4),(r(122.0,136.8),LB,r(121.3,138.6),5),(r(130.0,138.9),LB,r(130.4,140.6),5),(r(141.7,136.2),LB,r(144.4,139.4),0)]
I,O,tag=[],[],[]                                                                                  # inner and outer point of every column; tag 0 top, 1 lash, 2 below
te=[near(EYE,m[0]) for m in MATCH]; te[0],te[-1]=0,1
for k,(a,b) in enumerate(zip(MATCH,MATCH[1:])):
    cv=b[1]; t0=0 if a[1] is not cv else near(cv,a[2]); t1=near(cv,b[2]); n=a[3]
    for j in range(n+(k==len(MATCH)-2)): f=j/n; I.append(at(EYE,te[k]+(te[k+1]-te[k])*f)); O.append(at(cv,t0+(t1-t0)*f) if a[1] is cv or j or k==0 else a[1][-1]); tag.append(0 if k<6 else 1 if k<10 else 2)
I,O,tag=np.array(I),np.array(O),np.array(tag); nc=len(I)
top,las,low=np.flatnonzero(tag==0),np.flatnonzero(tag==1),np.flatnonzero(tag==2)
arc=lambda p:np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))])
pt=arc(I[np.append(top,las[0])]); pt=pt/pt[-1]; pb=arc(I[np.concatenate([[las[-1]],low])]); pb=1-pb/pb[-1]
ROOT=A(112.6,120.0)
def closed(line,thick):
    """eyeliner on a closed eye: a line with the lash hanging on its outer end"""
    L=poly(line); I2,O2=I.copy(),O.copy(); nrm=lambda t:(lambda d:np.stack([d[:,1],-d[:,0]],1)/np.linalg.norm(d,axis=1,keepdims=True))(at(L,t+.01)-at(L,t-.01)); up=lambda t:(lambda n:n*np.where(n[:,1:]>0,-1,1))(nrm(t)); th=thick*(.18+.82*np.sin(np.pi*np.clip(pt[:-1]*.62,0,1))**1.2)
    I2[top]=at(L,pt[:-1]*.96); O2[top]=I2[top]+up(pt[:-1]*.96)*th[:,None]; f=np.linspace(.96,1,len(las)); I2[las]=at(L,f); O2[las]=L[-1]+(O[las]-ROOT)*.92; I2[low]=at(L,pb[1:]); O2[low]=I2[low]-up(pb[1:])*.9; return L,I2,O2
BLINK=closed(R((143.4,132.6),(140.2,135.4),(135.2,137.4),(129.0,137.8),(122.6,136.0),(116.8,132.0),(112.2,126.2)),8.6); HAPPY=closed(R((143.2,133.2),(140.4,128.0),(135.8,124.2),(130.0,122.3),(123.8,122.8),(117.8,125.8),(112.6,131.0)),8.6)
# ---------------------------------------------------------------- eyes
C0=A(127.6,127.3); NR,NA=9,44
def disc(k=1.0): th=np.linspace(0,1,NA,endpoint=False); b=at(EYE,th); r=np.linspace(0,1,NR+1)[1:]; return np.concatenate([C0[None]]+[C0+(b-C0)*q*k for q in r]),np.concatenate([[0]]+[np.full(NA,q) for q in r])
P,rad=disc(); eq=[[0,1+(j+1)%NA,1+j,-1] for j in range(NA)]+[[1+i*NA+j,1+i*NA+(j+1)%NA,1+(i+1)*NA+(j+1)%NA,1+(i+1)*NA+j] for i in range(NR-1) for j in range(NA)]; eq=np.array(eq)
dome=.0010+.0082*np.sqrt(np.maximum(0,1-rad**2)); lay=np.linspace(0,1,7); LH=np.array([.0018,.0042,.0054,.0057,.0050,.0030,-.0010])                 # profile of the liner from the eye outwards
PL=np.interp(P[:,0],[113.7*M,142.3*M],[1,0]); squash=lambda L,y=0:at(L,PL)+(P-C0)*[0,.04]+[0,y]; WIDE=1.09
for s,N in ((1,'L'),(-1,'R')):
    m3=lambda p,off,**k:surf(s*X_(p[...,0]),Z_(p[...,1]),off,**k)[0]
    uv=np.stack([.5-s*(P[:,0]-128*M)/90,.5-(P[:,1]-127.3*M)/90],1)                                   # 90 fine pixels fill the texture tile
    put('eye'+N,m3(P,dome),eq,uv,**{'Blink'+N:m3(squash(BLINK[0],1.5),-.0055),'Happy':m3(squash(HAPPY[0],2.5),-.0055,shape='Happy'),'Wide':m3(C0+(P-C0)*WIDE,dome),'Smile':m3(P,dome,shape='Smile'),'Open':m3(P,dome,shape='Open')})
    # eyeliner: closed shell, so that the wing can stand off the head
    tip=np.linalg.norm(O-A(103.9,116.5),axis=1); lift=np.where(tag==1,.0110*np.clip(1-tip/24,0,1)**1.1,0)
    def shell(I,O,hk=1.0,lk=1.0,**k):
        V=[]; th=np.clip(np.linalg.norm(O-I,axis=1)/9,.35,1)
        for side in (0,1):
            for w,h in zip(lay,LH): hh=h*th*hk+lift*lk*w**1.5; V.append(m3(I+(O-I)*w,hh if side==0 else np.where(tag==1,np.minimum(hh-.0009,hh-.0030*(1-w)-.0004),-.0040),**k))
        return np.concatenate(V)
    g=grid(nc,len(lay)); f=np.concatenate([g,g[:,::-1]+nc*len(lay)]); e=(len(lay)-1)*nc; L2=nc*len(lay); f=np.concatenate([f,[[e+i,e+i+1,L2+e+i+1,L2+e+i] for i in range(nc-1)]]); Ow=C0+(O-C0)*WIDE; Iw=C0+(I-C0)*WIDE
    put('lash'+N,shell(I,O),f,np.zeros((L2*2,2)),**{'Blink'+N:shell(BLINK[1],BLINK[2],1.35),'Happy':shell(HAPPY[1],HAPPY[2],1.35,shape='Happy'),'Wide':shell(Iw,Ow),'Smile':shell(I,O,shape='Smile'),'Open':shell(I,O,shape='Open')})
    # eyelid: lies under the fur while the eye is open and comes out when it closes, painted like the fur round it
    ti=np.linspace(.0,1,26); cr=at(CREASE,ti); U=np.concatenate([O[top],O[las[:1]]]); lt=(pt-pt[0]); lo=np.stack([np.interp(ti,lt,U[:,0]),np.interp(ti,lt,U[:,1])],1); rows=np.linspace(0,1,7); hid=np.full(7,-.0045); bul=np.array([-.0016,.0010,.0032,.0046,.0050,.0044,.0030])
    def lid(low_,b,**k): return np.concatenate([m3(cr+(low_-cr)*r,q,**k) for r,q in zip(rows,b)])
    clo=lambda B_:at(B_[0],ti*.97)-[0,4.0]; put('lid'+N,lid(lo,hid),grid(len(ti),7),np.stack([np.tile(ti,7),1-np.repeat(rows,len(ti))],1),**{'Blink'+N:lid(clo(BLINK),bul),'Happy':lid(clo(HAPPY),bul*.8,shape='Happy'),'Wide':lid(C0+(lo-C0)*WIDE,hid),'Smile':lid(lo,hid,shape='Smile'),'Open':lid(lo,hid,shape='Open')})
# ---------------------------------------------------------------- mouth: a soft cat smile; opening underneath
HL=poly(R((158.5,155.9),(156.7,157.1),(154.3,158.2),(151.3,159.0),(148.4,158.9),(145.6,157.8),(143.4,156.2),(142.0,154.3),(141.4,152.9)),200); MW=X_(141.4*M)                      # half of the lip line, from the middle to the corner
def lipline(u,up=0,wide=1.0): h=at(HL,np.abs(u)); return np.sign(u)*X_(h[:,0])*wide,Z_(h[:,1])+up*np.abs(u)**1.6
def tube(x,z,r,flat=.55,off=.0004,seg=8,**k):
    p,n=surf(x,z,off,**k); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; b=np.cross(n,t); b/=np.linalg.norm(b,axis=1,keepdims=True)+1e-9; a=np.arange(seg)*2*np.pi/seg; r=np.broadcast_to(r,(len(p),))
    return (p[:,None]+b[:,None]*(np.cos(a)[None,:,None]*r[:,None,None])+n[:,None]*(np.sin(a)[None,:,None]*(r*flat+.0010)[:,None,None])).reshape(-1,3)
tubeq=lambda n,seg=8:np.array([[i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j] for i in range(n-1) for j in range(seg)])
# the fine hair that branches off above the wing
for s,N in ((1,'L'),(-1,'R')):
    fl=poly(R((115.4,114.2),(112.8,113.9),(110.6,113.3),(108.7,112.4)),8); rf=np.array([.0016,.0017,.0015,.0013,.0011,.0008,.0006,.0002])
    def fk(L=None,wd=1,**k): p=C0+(fl-C0)*wd if L is None else fl-ROOT+L[-1]; return tube(s*X_(p[:,0]),Z_(p[:,1]),rf,off=.0012,**k)
    put('flick'+N,fk(),tubeq(8),np.zeros((64,2)),**{'Blink'+N:fk(BLINK[0]),'Happy':fk(HAPPY[0],shape='Happy'),'Wide':fk(None,WIDE),'Smile':fk(shape='Smile'),'Open':fk(shape='Open')})
SH3=('Smile','Happy','Open'); upk=dict(Basis=0,Smile=.0065,Happy=.0072,Open=.0045); wdk=dict(Basis=1,Smile=1.06,Happy=1.05,Open=1.05)
u=np.concatenate([-np.linspace(1,0,20),np.linspace(0,1,20)[1:]]); r_=.0025-.0013*np.abs(u)**3; r_[[0,-1]]=.0004; f=lambda k:tube(*lipline(u,upk[k],wdk[k]),r_,off=-.0004,shape=k); put('lip',f('Basis'),tubeq(len(u)),np.zeros((len(u)*8,2)),**{k:f(k) for k in SH3})
z=np.linspace(Z_(150.6*M),Z_(156.2*M),6); put('phil',tube(z*0,z,np.full(6,.0022),off=-.0004),tubeq(6),np.zeros((48,2)),**{k:tube(z*0,z,np.full(6,.0022),off=-.0004,shape=k) for k in SH3})
nu,nv=29,13; U,W=np.meshgrid(np.linspace(-1,1,nu),np.linspace(0,1,nv)); uu,ww=U.ravel(),W.ravel(); NAR=.20
def under(u,w0,k,deep): x,z=lipline(u*w0,upk[k],wdk[k]); e=np.maximum(0,1-np.abs(u)**2.2)**.62; return x,z,z-deep*e
def mouth(w0,deep,k,off): x,z,zb=under(uu,w0,k,deep); return surf(x*(1-NAR*ww**1.4*np.abs(uu)),z+(zb-z)*ww,off+(.0008*np.sin(np.pi*ww) if off>0 else 0),shape=k,flat=9 if off>0 else 0)[0]
W0,DP=.72,.0560
put('mouth',mouth(W0,.0010,'Basis',-.0034),grid(nu,nv),np.stack([.5+.5*uu,1-ww],1),Smile=mouth(W0,.0010,'Smile',-.0034),Happy=mouth(W0,.0010,'Happy',-.0034),Open=mouth(W0,DP,'Open',.0018))
def lower(k,deep,off): uq=np.linspace(-1,1,31); x,z,zb=under(uq,W0,k,deep); e=np.maximum(0,1-np.abs(uq)**2.2)**.62; return tube(x*(1-NAR*np.abs(uq)*np.minimum(1,e*1.2)),zb,.0021*np.ones(31),off=off,shape=k)
put('lowlip',lower('Basis',.0008,-.0042),tubeq(31),np.zeros((31*8,2)),Smile=lower('Smile',.0008,-.0042),Happy=lower('Happy',.0008,-.0042),Open=lower('Open',DP,.0016))
# ---------------------------------------------------------------- nose: inflated outline with a flat front, and two nostrils
NH=poly(R((158.5,140.9),(155.6,140.9),(152.7,141.1),(150.7,141.9),(150.0,143.3),(150.8,145.0),(152.8,146.5),(154.8,148.1),(156.5,149.9),(157.7,151.2),(158.5,151.7)),26); full=np.concatenate([NH,(NH*[-1,1]+[317.0*M,0])[-2:0:-1]]); nn=len(full); c=A(158.5,145.0)
def nose(k='Basis'):
    rr=[0,.35,.62,.82,.94,1.0,1.03]; P=np.concatenate([[c]]+[c+(full-c)*q for q in rr[1:]]); q=np.concatenate([[0]]+[np.full(nn,x) for x in rr[1:]]); v,_=surf(X_(P[:,0]),Z_(P[:,1]),0,shape=k); base=surf([0],[Z_(145*M)],0,shape=k)[0][0,1]; h=.0110*np.maximum(0,1-np.minimum(q,1)**3.2)**.55; v[:,1]=np.minimum(v[:,1]*.55+base*.45,v[:,1])-h-.0010; v[:,1]+=.10*(v[:,2]-Z_(145*M)); v[q>1,1]+=.0070; return v
nq=[[0,1+(j+1)%nn,1+j,-1] for j in range(nn)]+[[1+i*nn+j,1+i*nn+(j+1)%nn,1+(i+1)*nn+(j+1)%nn,1+(i+1)*nn+j] for i in range(5) for j in range(nn)]; zz=nose()[:,2]; put('nose',nose(),np.array(nq),np.stack([.5+0*zz,np.clip((zz-Z_(151.7*M))/(Z_(140.9*M)-Z_(151.7*M)),0,1)],1),**{k:nose(k) for k in SH3})
for s,N in ((1,'L'),(-1,'R')):
    g=poly(R((151.7,143.9),(153.0,144.5),(154.2,145.3),(155.1,146.3),(155.6,147.4)),8)
    def nos(k):
        v=nose(k); L=LinearNDInterpolator(v[:,[0,2]],v[:,1]); x,z=s*X_(g[:,0]),Z_(g[:,1]); y=L(np.stack([x,z],1)); p=np.stack([x,y-.0004,z],1); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); n=np.tile([0,-1.,0],(8,1)); b=np.cross(n,t); b/=np.linalg.norm(b,axis=1,keepdims=True); a=np.arange(8)*np.pi/4; r=np.array([.0008,.0024,.0032,.0034,.0031,.0025,.0017,.0006]); return (p[:,None]+b[:,None]*(np.cos(a)[None,:,None]*r[:,None,None])+n[:,None]*(np.sin(a)[None,:,None]*(r*.22)[:,None,None])).reshape(-1,3)
    put('nos'+N,nos('Basis'),tubeq(8),np.zeros((64,2)),**{k:nos(k) for k in SH3})
# ---------------------------------------------------------------- whiskers: root, middle and end in the picture; they bow forward and lie clear of the cheeks
for s,N in ((1,'L'),(-1,'R')):
    W_=[]
    for a,b,e in ((A(138.5,150.0),A(108,146.2),A(71,154.5)),(A(138.0,152.2),A(107,153.2),A(71,168.5)),(A(139.0,154.4),A(111,159.6),A(82,176.5))):
        P3=[]
        for t in np.linspace(0,1,14):
            p=(1-t)*(1-2*t)*a+4*t*(1-t)*b+t*(2*t-1)*e; x,z=X_(p[0]),Z_(p[1]); r0=surf([X_(a[0])],[Z_(a[1])],-.002)[0][0]; y=r0[1]-.016*np.sin(np.pi*t*.6)+.120*t**1.8
            if t>0: y=min(y,surf([x],[z],.007)[0][0,1]) if x<.205 else y                              # never inside the cheek
            P3.append((s*x,y,z))
        W_.append(P3)
    out['wh'+N]=np.array(W_)
# ---------------------------------------------------------------- arms of the sunglasses: height and depth from the side view, sideways as far out as the fur asks for
T=[]
for y,z,x0,o in ((.0905,1.5340,.1770,.012),(.1090,1.4950,.1830,.0095),(.1290,1.4530,.1880,.0070),(.1460,1.4170,.1900,.0015),(.1540,1.4000,.1900,-.0050)):
    x=np.arange(.10,.26,.0005); d=S.HEAD(np.stack([x,0*x+y,0*x+z],-1).astype(np.float32)); i=np.flatnonzero(d>=o); T.append((max(x0 if o>.005 else 0,x[i[0]]),y,z))
out['temple']=np.array(T)
# ---------------------------------------------------------------- fur of the chest in front, for the pendant
import bas_shape
zz=np.linspace(1.00,1.12,13); yy=np.linspace(-.08,.10,361); out['chest']=np.array([(yy[np.flatnonzero(S.body(np.stack([0*yy,yy,0*yy+q],-1).astype(np.float32))<=0)[0]],q) for q in zz])
# ---------------------------------------------------------------- little tufts on the outline of the cheeks (front view: x 85..89, y 114..139)
# As drawn: broad locks that lie along the outline and lift off it only at the pointed end, which looks up. (tip px, length px, lift, y)
rows=((117.0,8.5,.0085,.098),(124.6,5.0,.0045,.122),(129.6,9.0,.0100,.104),(137.4,8.0,.0085,.090),(143.5,5.5,.0050,.114))
def side_x(y,z): x=np.arange(.10,.27,.0004); d=S.HEAD(np.stack([x,0*x+y,0*x+z],-1).astype(np.float32)); return x[np.flatnonzero(d>=0)[0]]
for s,N in ((1,'L'),(-1,'R')):
    vv=[]; nq=0; qq=[]; nu,nv=11,9
    for p_,ln,lift,y0 in rows:
        z1=1.761-.0035*p_; z0=z1-.0035*ln; u=np.linspace(0,1,nu); w=np.linspace(-1,1,nv); hw=.0135*(1-u**2.6)+.0004; g=np.zeros((nu,nv,3)); yc=y0+.010*u
        for i in range(nu):
            for j in range(nv):
                y=yc[i]+w[j]*hw[i]; z=z0+(z1-z0)*u[i]; g[i,j]=(side_x(y,z)-.0022+(lift+.0022)*u[i]**1.35*(1-.55*w[j]**2*(1-u[i]))-.0016*abs(w[j])**3,y,z)
        back=g.copy(); back[...,0]=np.minimum(back[...,0]-.0012-.0050*(1-abs(w))[None]*(1-u[:,None]**3),back[...,0]-.0004); V=np.concatenate([g.reshape(-1,3),back.reshape(-1,3)]); V[:,0]*=s; ix=lambda i,j,k:nq+k*nu*nv+i*nv+j
        f=[[ix(i,j,0),ix(i,j+1,0),ix(i+1,j+1,0),ix(i+1,j,0)] for i in range(nu-1) for j in range(nv-1)]; f+=[[ix(i,j,1),ix(i+1,j,1),ix(i+1,j+1,1),ix(i,j+1,1)] for i in range(nu-1) for j in range(nv-1)]
        rim=[(0,j) for j in range(nv)]+[(i,nv-1) for i in range(1,nu)]+[(nu-1,j) for j in range(nv-2,-1,-1)]+[(i,0) for i in range(nu-2,0,-1)]; f+=[[ix(*rim[k],0),ix(*rim[k],1),ix(*rim[(k+1)%len(rim)],1),ix(*rim[(k+1)%len(rim)],0)] for k in range(len(rim))]
        vv.append(V); qq+=f; nq+=len(V)
    qq=np.array(qq); out['tuft'+N]=np.concatenate(vv); out['tuftq'+N]=qq if s>0 else qq[:,::-1]
np.savez(os.path.join(H,'build','face.npz'),**out); print('face',len(out),'columns',nc)

"""Dahoom, step 3: eyes, lashes, brows, moustache, mouth with teeth as clean patches that lie on the finished head mesh, with their expression targets -> build/face.npz
Every outline is traced from ref/Dahoom/Details/Smile.png, enlarged 6x from its point (170,150): pixels (X,Y) of build/z_face.png. His RIGHT side is the left of the picture; it is traced and mirrored."""
import numpy as np, os
from scipy.ndimage import gaussian_filter, map_coordinates, minimum_filter
import dah_shape as S
H=os.path.dirname(os.path.abspath(__file__)); CH=S.CH; K=.00033778; MID=701.5; out={}
X_=lambda X:(np.asarray(X,float)-MID)*K; Z_=lambda Y:1.57078-np.asarray(Y,float)*K; PX=lambda x:np.asarray(x,float)/K+MID; PY=lambda z:(1.57078-np.asarray(z,float))/K
A=lambda *p:np.array(p,float)
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
expr=S.expr
# ---- depth maps of the front of the head mesh, one for each expression that moves it
Q0=np.load(os.path.join(H,'build','quad_head.npz')); HV=Q0['v'].astype(float); q=Q0['q']; T0=np.concatenate([q[:,:3],q[q[:,3]>=0][:,[0,2,3]]]); GX,GZ,GH=-.25,1.09,.0010; NX,NZ=501,480
def depth(v):
    D=np.full((NZ,NX),.12); t=v[T0]; t=t[t[:,:,1].min(1)<.10]; g=np.stack([(t[:,:,0]-GX)/GH,(t[:,:,2]-GZ)/GH],-1)
    for (a,b,c),y in zip(g,t[:,:,1]):
        x0,z0=np.maximum(np.ceil(np.minimum(np.minimum(a,b),c)-1e-6).astype(int),0); x1,z1=np.minimum(np.floor(np.maximum(np.maximum(a,b),c)+1e-6).astype(int),(NX-1,NZ-1)); e=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if x1<x0 or z1<z0 or abs(e)<1e-9: continue
        X,Z=np.meshgrid(np.arange(x0,x1+1),np.arange(z0,z1+1)); w1=((X-a[0])*(c[1]-a[1])-(Z-a[1])*(c[0]-a[0]))/e; w2=((b[0]-a[0])*(Z-a[1])-(b[1]-a[1])*(X-a[0]))/e; m=(w1>-1e-6)&(w2>-1e-6)&(w1+w2<1+1e-6); d=D[z0:z1+1,x0:x1+1]; d[m]=np.minimum(d[m],(y[0]+(y[1]-y[0])*w1+(y[2]-y[0])*w2)[m])
    return D
E_=expr(HV); DM={k:depth(v) for k,v in dict(Basis=HV,**E_).items()}; SM={k:gaussian_filter(np.minimum(d,gaussian_filter(d,2.0)),1.6) for k,d in DM.items()}
def surf(x,z,off=0,shape='Basis',flat=0):
    """points on the head at (x,z), lifted by off along the smoothed normal"""
    shape=shape if shape in SM else 'Basis'; d=SM[shape] if not flat else gaussian_filter(minimum_filter(DM[shape],size=flat),flat*.5); s=lambda a,b:map_coordinates(d,[(np.ravel(b)-GZ)/GH,(np.ravel(a)-GX)/GH],order=1,mode='nearest'); x=np.ravel(np.asarray(x,float)); z=np.ravel(np.asarray(z,float)); y=s(x,z); e=.006
    n=np.stack([(s(x+e,z)-s(x-e,z))/(2*e),-np.ones(len(x)),(s(x,z+e)-s(x,z-e))/(2*e)],-1); n/=np.linalg.norm(n,axis=1,keepdims=True); return np.stack([x,y,z],-1)+n*np.broadcast_to(np.ravel(np.asarray(off,float)),x.shape)[:,None],n
def grid(n,m,skip=()): return np.array([[j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i] for j in range(m-1) if j not in skip for i in range(n-1)])
def put(name,v,q,uv,**t):
    out[name+'_v']=v; out[name+'_q']=np.asarray(q); out[name+'_uv']=uv
    for k,x in t.items(): out[f'{name}_{k}']=x
def poly(pts,n=600):
    """smooth curve through the traced points, evenly spaced"""
    c=S.spline([(*p,0) for p in pts],24)[:,:2]; L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]); u=np.linspace(0,L[-1],n); return np.stack([np.interp(u,L,c[:,0]),np.interp(u,L,c[:,1])],1)
def at(c,t): t=np.clip(np.asarray(t,float),0,1)*(len(c)-1); i=np.minimum(t.astype(int),len(c)-2); f=(t-i)[...,None]; return c[i]*(1-f)+c[i+1]*f
near=lambda c,p:np.argmin(((c-np.asarray(p,float))**2).sum(1))/(len(c)-1)
def columns(A_,B_,match,n):
    """n matching points on two curves, from pairs of points that belong together"""
    ta=np.maximum.accumulate([near(A_,a) for a,_ in match]); tb=np.maximum.accumulate([near(B_,b) for _,b in match]); ta[0]=tb[0]=0; ta[-1]=tb[-1]=1; m=(at(A_,ta)+at(B_,tb))/2; L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(m,axis=0),axis=1)+.5*np.abs(np.diff(ta))*200)]); u=np.linspace(0,1,n); s=L/L[-1]; return at(A_,np.interp(u,s,ta)),at(B_,np.interp(u,s,tb)),u
# ---------------------------------------------------------------- traced outlines
EYE=poly([(219,590),(214,562),(215,535),(221,505),(233,475),(251,449),(275,428),(302,412),(332,401),(363,394),(400,390),(440,394),(478,406),(508,427),(530,453),(546,482),(553,512),(552,542),(545,570),(530,597),(505,622),(470,638),(425,647),(385,646),(345,641),(300,634),(268,624),(240,609),(219,590)],1200)
LASHO=poly([(216,594),(204,580),(193,560),(185,532),(183,500),(190,468),(203,440),(222,415),(245,395),(270,378),(300,362),(332,352),(370,346),(410,349),(450,360),(482,375),(510,395),(531,418),(546,446),(554,473),(558,497)])
LASHI=poly([(219,592),(214,562),(215,535),(221,505),(233,475),(251,449),(275,428),(302,412),(332,401),(363,394),(400,390),(440,394),(478,406),(508,427),(530,453),(546,480),(557,497)])
LM=[((216,594),(219,592)),((193,560),(214,562)),((183,500),(221,505)),((203,440),(251,449)),((245,395),(290,418)),((300,362),(332,401)),((370,346),(375,392)),((450,360),(440,394)),((510,395),(490,413)),((546,446),(532,456)),((558,497),(557,497))]
# closed eyes: middle line from the outer to the inner corner and half its thickness
SHUT=poly([(207,556),(250,582),(310,598),(375,602),(440,597),(500,580),(550,550)],200); ARC=poly([(206,582),(232,522),(280,472),(345,447),(412,447),(472,469),(518,508),(548,556)],200)
BROWU=poly([(116,368),(118,330),(125,290),(140,255),(165,222),(195,195),(230,172),(270,158),(310,150),(345,149),(390,153),(440,162),(490,177),(530,193),(560,212),(585,240),(600,270),(607,302)]); BROWL=poly([(116,368),(145,342),(175,318),(205,300),(240,287),(280,281),(320,281),(370,287),(420,297),(470,308),(520,320),(560,331),(585,340),(600,337),(607,322),(607,302)])
BM=[((116,368),(116,368)),((125,290),(145,342)),((165,222),(180,315)),((230,172),(228,291)),((310,150),(300,281)),((390,153),(380,289)),((490,177),(470,308)),((560,212),(545,327)),((595,258),(592,339)),((607,302),(607,302))]
MUSU=poly([(295,959),(284,952),(269,939),(257,918),(252,895),(255,872),(265,850),(280,832),(300,818),(325,808),(345,805),(368,808),(395,805),(420,797),(450,786),(480,776),(520,769),(560,764),(600,761),(630,762),(655,768),(680,778),(701.5,785)]); MUSL=poly([(295,959),(297,945),(300,930),(312,918),(328,911),(350,908),(385,907),(420,905),(470,899),(520,893),(560,888),(600,880),(640,868),(670,855),(690,840),(698,826),(701.5,812)])
MM=[((295,959),(295,959)),((257,918),(300,930)),((262,856),(320,914)),((300,818),(350,908)),((345,805),(388,907)),((395,805),(434,904)),((450,786),(482,897)),((520,769),(544,890)),((600,761),(612,877)),((655,768),(664,858)),((685,780),(694,834)),((701.5,785),(701.5,812))]
MT=poly([(336,905),(350,903),(385,902),(425,899),(470,893),(520,886),(560,881),(605,876),(655,871),(701.5,868)]); MB=poly([(336,906),(346,925),(370,957),(400,987),(440,1018),(490,1047),(540,1069),(600,1087),(655,1097),(701.5,1099)])
# ---------------------------------------------------------------- how the lower face moves in the picture plane: moustache and mouth share it, so they stay together
def warp(P,k,lip=1):
    """P in picture pixels of the traced side; lip: 0 upper lip and moustache .. 1 lower lip"""
    X,Y=P[...,0].copy(),P[...,1].copy(); u=np.clip((MID-X)/365,0,1.35); r={'Smile':(1.045,20,.030,0),'Laugh':(1.055,27,.10,0),'WinkL':(1.04,20,.04,0),'Calm':(.900,-15,-.40,0),'Open':(.975,-4,0,1)}.get(k)
    if r is None: return P
    X=MID-(MID-X)*r[0]; ym=884+0*Y; dn=np.maximum(0,Y-ym); Y=Y-r[1]*u**1.7+np.where(lip>0,dn*r[2],0); Y=Y-(5 if k in('Open','Laugh') else 0)*(1-u)*(1-np.asarray(lip)*1.0)
    return np.stack([X,Y],-1)
# ---------------------------------------------------------------- eyes
C0=A(384,518); NR,NA=9,48; IR=A(419,521); LAY=np.linspace(0,1,6); LH=np.array([.0010,.0042,.0054,.0054,.0040,.0006])
th=np.linspace(0,1,NA,endpoint=False); b=at(EYE,th); rr=np.linspace(0,1,NR+1)[1:]; P=np.concatenate([C0[None]]+[C0+(b-C0)*k for k in rr]); rad=np.concatenate([[0]]+[np.full(NA,k) for k in rr]); eq=np.array([[0,1+(j+1)%NA,1+j,-1] for j in range(NA)]+[[1+i*NA+j,1+i*NA+(j+1)%NA,1+(i+1)*NA+(j+1)%NA,1+(i+1)*NA+j] for i in range(NR-1) for j in range(NA)])
dome=.0008+.0070*np.sqrt(np.maximum(0,1-rad**2)); PL=np.interp(P[:,0],[214,553],[.03,.97])
LO_,LI_,lu=columns(LASHO,LASHI,LM,42); nl=len(lu)
def line(L,th0):
    """closed lash: band of half thickness th0 round the line L, rounded ends"""
    c=at(L,lu*.98+.01); d=at(L,lu*.98+.02)-at(L,lu*.98); n=np.stack([d[:,1],-d[:,0]],1); n/=np.linalg.norm(n,axis=1,keepdims=True); n*=np.where(n[:,1:]>0,-1,1); t=th0*np.minimum(1,np.interp(lu,[0,.05,.16,.5,.84,.95,1],[.05,.50,.80,1.0,.80,.50,.05]))[:,None]; return c+n*t,c-n*t
def shell(O,I,m3,hk=1.0,**k):
    V=[]
    for side in (0,1):
        for w,h in zip(LAY,LH): V.append(m3(I+(O-I)*w,h*hk*np.clip(np.linalg.norm(O-I,axis=1)/26,.25,1) if side==0 else -.0030,**k))
    return np.concatenate(V)
def shellq(n,m): g=grid(n,m); o=n*m; e=(m-1)*n; return np.concatenate([g,g[:,::-1]+o,[[e+i,e+i+1,o+e+i+1,o+e+i] for i in range(n-1)],[[i+1,i,o+i,o+i+1] for i in range(n-1)]])
for s,N in ((1,'L'),(-1,'R')):
    m3=lambda p,off,**k:surf(s*-X_(p[...,0]),Z_(p[...,1]),off,**k)[0]; bl='Blink'+N
    uv=np.stack([.5-s*(P[:,0]-C0[0])/480,.5-(P[:,1]-C0[1])/480],1)                                # 480 traced pixels fill the texture tile
    dn=lambda L:at(L,PL)+(P-C0)*[0,.02]; up=lambda k:P+[0,{'Laugh':0,'Smile':-0}.get(k,0)]; T={bl:m3(dn(SHUT),-.0050),'Laugh':m3(dn(ARC),-.0050,shape='Laugh'),'Smile':m3(P-[0,0]+np.stack([0*rad,-10*st(560,650,P[:,1])],1),dome,shape='Smile'),'BrowUp':m3(P,dome,shape='BrowUp')}
    if s>0: T['WinkL']=m3(dn(ARC),-.0050,shape='WinkL')
    else: T['WinkL']=m3(P,dome,shape='WinkL')
    put('eye'+N,m3(P,dome),eq,uv,**T)
    f=shellq(nl,len(LAY)); T={bl:shell(*line(SHUT,19),m3,1.1),'Laugh':shell(*line(ARC,31),m3,1.2,shape='Laugh'),'Smile':shell(LO_,LI_,m3,shape='Smile'),'BrowUp':shell(LO_,LI_,m3,shape='BrowUp')}; T['WinkL']=shell(*line(ARC,31),m3,1.2,shape='WinkL') if s>0 else shell(LO_,LI_,m3,shape='WinkL')
    put('lash'+N,shell(LO_,LI_,m3),f,np.zeros((2*nl*len(LAY),2)),**T)
    # brow: full, raised in the middle; the hairs are painted
    U,L_,bu=columns(BROWU,BROWL,BM,30); nb=len(bu); rows=np.linspace(0,1,7); prof=np.sqrt(np.maximum(0,1-(2*rows-1)**2))
    def brow(f=None,**k):
        V=[]
        for side in (0,1):
            for w,h in zip(rows,prof): p=U+(L_-U)*w; p=p if f is None else f(p); V.append(m3(p,.0012+.0062*h*np.clip(np.linalg.norm(U-L_,axis=1)/80,.15,1) if side==0 else -.0030,**k))
        return np.concatenate(V)
    p0=np.concatenate([U+(L_-U)*w for w in rows]); uv=np.stack([(p0[:,0]-105)/520,(355-p0[:,1])/215],1); raise_=lambda a,b:(lambda p:p-np.stack([0*p[...,0],a+b*np.sin(np.pi*np.clip((p[...,0]-110)/500,0,1))],-1)); T={'BrowUp':brow(raise_(30,16),shape='BrowUp'),'Laugh':brow(raise_(14,18),shape='Laugh'),'Smile':brow(raise_(5,5),shape='Smile'),'Calm':brow(raise_(4,4),shape='Calm')}
    T['WinkL']=brow(raise_(-14,-6),shape='WinkL') if s>0 else brow(raise_(26,16),shape='WinkL'); put('brow'+N,brow(),shellq(nb,7),np.concatenate([uv,uv]),**T)
# ---------------------------------------------------------------- moustache: one full piece, thick, with a groove under the nose; its lower rim lies on the upper lip
U,L_,mu=columns(MUSU,MUSL,MM,40); nm=len(mu); rows=np.linspace(0,1,9); prof=np.sqrt(np.maximum(0,1-np.abs(2*rows-1)**2.4)); both=lambda P:np.concatenate([P,(P*[-1,1]+[2*MID,0])[-2::-1]])
thick=np.interp(mu,[0,.06,.16,.35,.62,.86,.95,1],[.0010,.0045,.0095,.0130,.0145,.0125,.0085,.0050])
def must(k='Basis'):
    V=[]; sgn=np.concatenate([-np.ones(nm),np.ones(nm-1)]); hh=np.concatenate([thick,thick[-2::-1]])
    for side in (0,1):
        for w,h in zip(rows,prof):
            p=U+(L_-U)*w; r=warp(p,k,0)
            if k=='WinkL': r=np.concatenate([warp(p,'WinkL',0)*.35+p*.65,(warp(p,'WinkL',0)*1.1-p*.1)[-2::-1]*[-1,1]+[2*MID,0]])
            else: r=both(r)
            V.append(surf(X_(r[:,0]),Z_(r[:,1]),(.0006+h*hh) if side==0 else -.0040,shape=k,flat=11)[0])
    return np.concatenate(V)
p0=np.concatenate([both(U+(L_-U)*w) for w in rows]); hu=np.abs(p0[:,0]-MID); uv=np.stack([1-hu/460,(970-p0[:,1])/220],1); put('must',must(),shellq(2*nm-1,9),np.concatenate([uv,uv]),**{k:must(k) for k in ('Laugh','Smile','Calm','Open','WinkL')})
# ---------------------------------------------------------------- mouth: upper teeth | dark gap, folded away while the teeth are closed | lower teeth and lip
nu=45; uq=np.linspace(-1,1,nu); uq=np.sign(uq)*np.sin(np.abs(uq)*np.pi/2)**.92; Xc=MID-np.abs(uq)*(MID-336); mt=np.interp(Xc,MT[:,0],MT[:,1]); mb=np.interp(Xc,MB[:,0],MB[:,1]); split=np.interp(Xc,[336,425,455,500,560,701.5],[906,945,974,985,992,1000]); split=np.clip(split,mt+.35*(mb-mt),mt+.72*(mb-mt))
RU=[0,.10,.25,.5,.8,1]; RG=[0,.33,.67,1]; RL=[0,.25,.5,.72,.88,1]; nr=len(RU)+len(RG)+len(RL)
def mouth(k='Basis'):
    drop=np.maximum(0,1-np.abs(uq)**2.4)**.7*62 if k=='Open' else 0*uq; R=[]
    f=lambda p,lip:(lambda a,b:np.where((uq>0)[:,None],a*1.1-p*.1,b*.35+p*.65))(warp(p,'WinkL',lip),warp(p,'WinkL',lip)) if k=='WinkL' else warp(p,k,lip); put_=lambda p,off:R.append((p,off))
    a=f(np.stack([Xc,mt],1),0); m=f(np.stack([Xc,split],1),1); c=f(np.stack([Xc,mb],1),1); m2=m+np.stack([0*drop,drop],1); c=c+np.stack([0*drop,drop],1)
    for w in RU: put_(a+(m-a)*w,.0010+.0016*np.sin(np.pi*min(w*.6,1)))
    for w in RG: put_(m+(m2-m)*w,.0006-.0*w)
    for w in RL: put_(m2+(c-m2)*w,.0010+.0014*np.sin(np.pi*(.5+.5*w)))
    P_=np.concatenate([p for p,_ in R]); off=np.concatenate([np.full(nu,o) for _,o in R]); sx=np.tile(np.sign(uq),nr); return surf(sx*(MID-P_[:,0])*K,Z_(P_[:,1]),off,shape=k,flat=9)[0]
Y0=np.concatenate([mt+(split-mt)*w for w in RU]+[split*0+w for w in RG]+[split+(mb-split)*w for w in RL]); X0=np.tile(MID-uq*-(MID-336)*1.0,nr); lay=np.repeat(np.arange(nr),nu); inn=(lay>=len(RU))&(lay<len(RU)+len(RG)); uvm=np.stack([(X0-330)/743,np.where(inn,0,(1105-Y0)/240)],1); uvc=np.stack([.5+.5*np.tile(uq,nr),1-Y0],1); uv=np.where(inn[:,None],uvc,uvm)
put('mouth',mouth(),grid(nu,nr,(len(RU)-1,len(RU)+len(RG)-1)),uv,**{k:mouth(k) for k in ('Laugh','Smile','Calm','Open','WinkL')}); out['mouth_in']=inn
np.savez(os.path.join(H,'build','face.npz'),**out); print('face',{k[:-2]:len(v) for k,v in out.items() if k.endswith('_v')})

"""Basbousa, step 4: eyes, eyeliner with lashes and mouth as clean patches on the head surface, with expression targets -> build/face.npz"""
import numpy as np, os
import bas_shape as S
H=os.path.dirname(os.path.abspath(__file__)); out={}; F=np.float32
def surf(x,z,off=0):
    x=np.asarray(x,F).ravel(); z=np.asarray(z,F).ravel(); y=np.full(x.shape,-.24,F); f=lambda yy,dx=0,dz=0:S.head(np.stack([x+dx,yy,z+dz],-1))
    for _ in range(60): y+=np.clip(f(y),-.02,.02)*.8
    e=.004; n=np.stack([f(y,e)-f(y,-e),f(y+e)-f(y-e),f(y,0,e)-f(y,0,-e)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return np.stack([x,y,z],-1)+n*np.asarray(off).reshape(-1,1),n
def grid(n,m): return np.array([[j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i] for j in range(m-1) for i in range(n-1)])
def put(name,v,q,uv,**t):
    out[name+'_v']=v; out[name+'_q']=q; out[name+'_uv']=uv
    for k,x in t.items(): out[f'{name}_{k}']=x
def tube(path,rad,flat,seg=8,off=.002):
    p,n=surf(path[:,0],path[:,1],off); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; b=np.cross(n,t); b/=np.linalg.norm(b,axis=1,keepdims=True)+1e-9; a=np.arange(seg)*2*np.pi/seg
    return (p[:,None]+b[:,None]*(np.cos(a)[None,:,None]*rad[:,None,None])+n[:,None]*(np.sin(a)[None,:,None]*(rad*flat+.0010)[:,None,None])).reshape(-1,3)
def tubeq(n,seg=8): return np.array([[i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j] for i in range(n-1) for j in range(seg)])
# ---- eyes: almond, outer corner lifted. d = (-1 nose side .. +1 outside), e = (-1 low .. +1 high) on the unit disc
EX,EZ,EW,EHH=.0905,1.3135,.0640,.0500
def almond(d,e,k=1.0): return EX+EW*d*k, EZ+k*(EHH*e*(1-.20*np.abs(d)**2.4)+.0085*d-.0070*np.minimum(d,0)**2*1.0+np.where(e>0,.0030*e*(1-d),0))
bl=lambda d:EZ-.0185-.0110*(1-np.clip(d,-1,1)**2)+.0120*d; hp=lambda d:EZ-.0170+.0370*(1-np.abs(np.clip(d,-1.1,1.1))**2.1)+.0060*d
for s in (1,-1):
    N='L' if s>0 else 'R'; nu,nv=19,17; U,W=np.meshgrid(np.linspace(-1,1,nu),np.linspace(1,-1,nv)); dx=(U*np.sqrt(1-W*W/2)).ravel(); dz=(W*np.sqrt(1-U*U/2)).ravel(); r2=dx*dx+dz*dz; dome=.0022+.0085*np.sqrt(np.maximum(0,1-r2))
    X,Z=almond(dx,dz); v,_=surf(s*X,Z,dome); q=grid(nu,nv); q=q if s<0 else q[:,::-1]; b,_=surf(s*X,bl(dx)+dz*.002,-.0015); h,_=surf(s*X,hp(dx)+dz*.002,-.0015); X2,Z2=almond(dx,dz,1.10); w,_=surf(s*X2,Z2,dome)
    put(f'eye{N}',v,q,np.stack([.5+.5*dx*s,.5+.5*dz],1),**{'Blink'+N:b,'Happy':h,'Wide':w}); m=np.array([s,1])
    # upper liner: nose corner -> over the lid -> outer corner -> winged tip
    n=21; t=np.linspace(0,1,n); an=np.radians(np.interp(t,[0,.82],[186,2])); wing=np.clip((t-.82)/.18,0,1)
    def upper(k=1.0): d,e=np.cos(an),np.sin(an); x,z=almond(d,e,k); return np.stack([x+.0300*wing,z+.0015+.0125*wing**1.3+.0015],1)
    dl=np.interp(t,[0,.82,1],[-1.03,1.02,1.40]); lr=np.interp(t,[0,.10,.40,.70,.84,.93,1],[.0030,.0052,.0072,.0084,.0086,.0054,.0012]); k=dict(flat=.42)
    put(f'lash{N}',tube(upper()*m,lr,**k),tubeq(n) if s<0 else tubeq(n)[:,::-1],np.zeros((n*8,2)),**{'Blink'+N:tube(np.stack([EX+EW*dl,bl(dl)+.013*wing**1.2-.004*wing],1)*m,lr*.85,**k),'Happy':tube(np.stack([EX+EW*dl,hp(dl)+.012*wing-.002],1)*m,lr*.95,**k),'Wide':tube(upper(1.10)*m,lr,**k)})
    # small second lash above the wing
    n2=6; t=np.linspace(0,1,n2); r=np.interp(t,[0,.4,1],[.0042,.0036,.0008])
    def flick(x0,z0): return np.stack([x0+.0215*t,z0+.0165*t**1.15],1)
    x0,z0=almond(np.cos(np.radians(33)),np.sin(np.radians(33))); put(f'flick{N}',tube(flick(x0,z0)*m,r,**k),tubeq(n2) if s<0 else tubeq(n2)[:,::-1],np.zeros((n2*8,2)),**{'Blink'+N:tube(flick(EX+EW*.80,bl(.80))*m,r,**k),'Happy':tube(flick(EX+EW*.80,hp(.80)+.003)*m,r,**k),'Wide':tube(flick(x0+.005,z0+.004)*m,r,**k)})
    # thin lower line
    n3=15; an3=np.radians(np.linspace(186,362,n3)); lo=lambda k=1.0:np.stack(almond(np.cos(an3),-np.abs(np.sin(an3)),k),1); r=np.interp(np.linspace(0,1,n3),[0,.5,1],[.0034,.0026,.0040]); dd=np.cos(an3)
    put(f'low{N}',tube(lo()*m,r,**k),tubeq(n3) if s>0 else tubeq(n3)[:,::-1],np.zeros((n3*8,2)),**{'Blink'+N:tube(np.stack([EX+EW*dd,bl(dd)],1)*m,r,**k),'Happy':tube(np.stack([EX+EW*dd,hp(dd)],1)*m,r,**k),'Wide':tube(lo(1.10)*m,r,**k)})
# ---- mouth: the cat "w" with an opening underneath
WC=S.spline([(0,1.2130,0),(.010,1.2055,0),(.030,1.2010,0),(.050,1.2055,0),(.0610,1.2140,0)],10)[:,:2]
def wz(x,cor=0,drop=0): a=np.abs(x); return np.interp(a,WC[:,0],WC[:,1])+cor*np.clip(a/.061,0,1.2)**2+drop
nu,nv=25,9; U,W=np.meshgrid(np.linspace(-1,1,nu),np.linspace(0,1,nv)); u,w=U.ravel(),W.ravel()
def mouth(hw,deep,cor,p,off): x=hw*u; top=wz(x,cor); e=np.maximum(0,1-np.abs(u)**p)**.62; return surf(x,top-deep*e*w,off+.0010*np.sin(np.pi*w))[0]
put('mouth',mouth(.040,.0012,0,2.2,-.0008),grid(nu,nv),np.stack([.5+.5*u,1-w],1),Smile=mouth(.043,.0012,.006,2.2,-.0008),Open=mouth(.0400,.0520,.003,2.4,.0032))
n=27; t=np.linspace(-1,1,n); r=.0030*(1-.65*np.abs(t)**6); lip=lambda hw,cor:tube(np.stack([hw*t,wz(hw*t,cor)],1),r,.5,off=.0012); put('lip',lip(.060,0),tubeq(n),np.zeros((n*8,2)),Smile=lip(.0650,.0085),Open=lip(.060,.004))
n=4; put('phil',tube(np.stack([np.zeros(n),np.linspace(1.2330,1.2125,n)],1),np.full(n,.0026),.5,off=.0012),tubeq(n),np.zeros((n*8,2)))
# whisker roots, cheek and nose anchors for the build script
for s,N in ((1,'L'),(-1,'R')):
    R=[(.066,1.2300),(.074,1.2190),(.072,1.2075),(.062,1.1985)]; p,nn=surf([s*a for a,_ in R],[b for _,b in R],-.002); out['wh'+N],out['whn'+N]=p,nn
p,nn=surf([0],[1.2480],.004); out['nose'],out['nosen']=p,nn
p,_=surf([.182,.193,.200],[1.452,1.414,1.380],[.008,.005,.001]); out['temple']=p
np.savez(os.path.join(H,'build','face.npz'),**out); print('face',len(out))

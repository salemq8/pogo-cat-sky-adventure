"""Salem, step 3: eyes, lashes, brows, mouth and watch as clean patches lying on the head surface, with their expression targets.
Writes build/face.npz: for every patch vertices, quads, uv and the same vertices for each expression."""
import numpy as np, os
import salem_shape as S
CH=S.CH; H=os.path.dirname(os.path.abspath(__file__)); out={}
def surf(x,h,off=0):
    """Point on the face at (x, height above chin), moved out along the surface normal."""
    x=np.asarray(x,np.float32).ravel(); h=np.asarray(h,np.float32).ravel(); y=np.full(x.shape,-.40,np.float32); f=lambda yy,dx=0,dh=0:S.head(np.stack([x+dx,yy,h+dh+CH],-1))
    for _ in range(60): y+=np.clip(f(y),-.02,.02)*.8
    e=.004; n=np.stack([f(y,e)-f(y,-e),f(y+e)-f(y-e),f(y,0,e)-f(y,0,-e)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); p=np.stack([x,y,h+CH],-1); return p+n*np.asarray(off).reshape(-1,1),n
def grid(n,m): return np.array([[j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i] for j in range(m-1) for i in range(n-1)])
SHAPES=('Blink','Happy','Smile','Open','BrowUp')
def put(name,v,q,uv,part,**t):
    out[name+'_v']=v; out[name+'_q']=q; out[name+'_uv']=uv; out[name+'_part']=np.array(part)
    for k,x in t.items(): out[f'{name}_{k}']=x
def tube(path,rad,flat,seg=8,off=.002):
    """Flattened ribbon-tube on the face. path: (n,2) of x,h. rad: half thickness across. Returns vertices."""
    p,n=surf(path[:,0],path[:,1],off); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); b=np.cross(n,t); b/=np.linalg.norm(b,axis=1,keepdims=True); a=np.arange(seg)*2*np.pi/seg
    return (p[:,None]+b[:,None]*(np.cos(a)[None,:,None]*rad[:,None,None])+n[:,None]*(np.sin(a)[None,:,None]*(rad*flat+.0012)[:,None,None])).reshape(-1,3)
def tubeq(n,seg=8):
    q=[[i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j] for i in range(n-1) for j in range(seg)]; return np.array(q)
EX,EH,EW,EHH=.1015,.237,.0575,.069                                                # eye centre, half size
for s in (1,-1):
    N='L' if s>0 else 'R'; nu,nv=17,15; U,W=np.meshgrid(np.linspace(-1,1,nu),np.linspace(1,-1,nv)); dx=(U*np.sqrt(1-W*W/2)).ravel(); dz=(W*np.sqrt(1-U*U/2)).ravel(); r2=dx*dx+dz*dz
    X=EX+EW*dx; Z=EH+EHH*dz; v,_=surf(s*X,Z,.0030+.0080*np.sqrt(np.maximum(0,1-r2)))
    blinkh=lambda x:EH-.030-.012*(1-np.clip((x-EX)/EW,-1,1)**2); happyh=lambda x:EH-.022+.040*(1-np.abs(np.clip((x-EX)/EW,-1.1,1.1))**2.1)
    b,_=surf(s*X,blinkh(X)+dz*.002,-.001); hp,_=surf(s*X,happyh(X)+dz*.002,-.001); q=grid(nu,nv); q=q if s<0 else q[:,::-1]
    put(f'eye{N}',v,q,np.stack([.5+.5*dx*s,.5+.5*dz],1),'eye',Blink=b,Happy=hp)
    n=17; t=np.linspace(0,1,n); an=np.radians(152+(-8-152)*t); lash=np.stack([EX+(EW+.002)*np.cos(an),EH+(EHH+.002)*np.sin(an)],1); lr=np.interp(t,[0,.12,.45,.75,.93,1],[.0025,.0060,.0092,.0098,.0060,.0018])
    xx=EX+EW*np.linspace(-1.02,1.06,n); ln=np.interp(t,[0,.15,.5,.85,1],[.0022,.0052,.0062,.0056,.0022]); hr=np.interp(t,[0,.12,.5,.88,1],[.0030,.0078,.0100,.0078,.0030]); m=np.array([s,1])
    k=dict(flat=.45); a=tube(lash*m,lr,**k); put(f'lash{N}',a,tubeq(n) if s<0 else tubeq(n)[:,::-1],np.zeros((n*8,2)),'lash',Blink=tube(np.stack([xx,blinkh(xx)],1)*m,ln,**k),Happy=tube(np.stack([xx,happyh(xx)],1)*m,hr,**k))
    bw=S.spline([(.042,.340,0),(.080,.362,0),(.125,.357,0),(.163,.317,0)],6)[:,:2]; n=len(bw); t=np.linspace(0,1,n); br=np.interp(t,[0,.1,.35,.7,.92,1],[.0060,.0135,.0175,.0160,.0100,.0030]); k=dict(flat=.42,off=.001)
    put(f'brow{N}',tube(bw*m,br,**k),tubeq(n) if s<0 else tubeq(n)[:,::-1],np.zeros((n*8,2)),'brow',BrowUp=tube((bw+[0,.020])*m,br,**k),Happy=tube((bw+[0,.010])*m,br,**k))
nu,nv=23,9; U,W=np.meshgrid(np.linspace(-1,1,nu),np.linspace(0,1,nv)); u,w=U.ravel(),W.ravel(); q=grid(nu,nv)
def mouth(hw,top,cor,deep,p,off):
    th=top+cor*np.abs(u)**2; e=np.maximum(0,1-np.abs(u)**p)**(1/1.7); bot=th-deep*e; return surf(hw*u,th+(bot-th)*w,off)[0]
put('mouth',mouth(.064,.1200,.0085,.0070,3.0,.0022),q,np.stack([.5+.5*u,1-w],1),'mouth',Smile=mouth(.078,.1195,.0230,.0080,3.0,.0024),Open=mouth(.072,.1240,.0150,.0760,2.3,.0050),Happy=mouth(.064,.1200,.0085,.0070,3.0,.0022))
# watch band on his left wrist, in arm space, radius taken from the forearm itself
ns=28; a=np.arange(ns)*2*np.pi/ns; cx=S.WR-.036; prof=[(-.024,-.004),(-.024,.0075),(-.019,.0105),(.019,.0105),(.024,.0075),(.024,-.004)]; vs=[]
def wrist_r(x):
    r=np.full(ns,.13,np.float32)
    for _ in range(60): r-=np.clip(S.hand(np.stack([np.full(ns,x),r*np.cos(a),r*np.sin(a)],-1).astype(np.float32)),-.02,.02)*.8
    return r
for px,ph in prof: r=wrist_r(cx+px)+ph; vs.append(np.stack([np.full(ns,cx+px),r*np.cos(a),r*np.sin(a)],1))
m=len(prof); q=np.array([[i*ns+j,i*ns+(j+1)%ns,(i+1)*ns+(j+1)%ns,(i+1)*ns+j] for i in range(m-1) for j in range(ns)]); v=np.concatenate(vs); put('band',v,q,np.zeros((len(v),2)),'band')
top=wrist_r(cx)[ns//4]; pr=[(.034,-.004),(.0365,.008),(.0365,.0165),(.0335,.0205),(.0290,.0212),(.0285,.0195),(.014,.0205),(.0005,.0208)]; nd=24; b=np.arange(nd)*2*np.pi/nd
v=np.concatenate([np.stack([cx+r*np.cos(b),r*np.sin(b),np.full(nd,top+h)],1) for r,h in pr]); q=np.array([[i*nd+j,i*nd+(j+1)%nd,(i+1)*nd+(j+1)%nd,(i+1)*nd+j] for i in range(len(pr)-1) for j in range(nd)]); put('dial',v,q,np.zeros((len(v),2)),'dial')
np.savez(os.path.join(H,'build','face.npz'),**out); print({k:v.shape for k,v in out.items() if k.endswith('_v')})

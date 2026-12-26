"""rideview.py "drive:0 drive:0:1 cheer:1.5" "front q left right qb back race" out.png [k=v ...]: Dahoom at the wheel as the game poses him (dah_ride.py), painted, without Blender or Unity.
A pose is clip:phase[:steer]; views: front q q2 left right qb qb2 back top race menu lap or eYAW_PITCH. h=440 height of a cell, cols=, car=dhari|omar (his car round him, cut=1.0 leaves out everything above that height), size=1.5 metres in the picture,
at=x,y,z centre, wheel=0 hides the steering wheel, ik=0 as in the clip, accel=, face=Smile:.45, flower=0|1, skip=part,part, std=1 the numbers of the other three"""
import numpy as np, numba as nb, math, os, sys, json
from PIL import Image, ImageDraw
import dah_pose as DP, dah_ride as DR, dah_tiles as TL
from dah_lib import normals, H, B
SC=os.environ.get('RIDE','E:/PogoCat/Tests/dahoom/w141/driver/'); lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
@nb.njit(cache=True,nogil=True)
def _ras(S,Nn,Uv,Cc,Tt,t0,t1,t2,L,F,W,Hh,two):
    """S: (triangles,3,4) screen x, y, nearness (larger = nearer), 1/w. Nearest surface wins; shading like the toon shader of the game, light from the camera's upper left"""
    zb=np.full((Hh,W),-1e9); im=np.zeros((Hh,W,3)); pid=np.full((Hh,W),-1)
    for k in range(len(S)):
        ax,ay,bx,by,cx,cy=S[k,0,0],S[k,0,1],S[k,1,0],S[k,1,1],S[k,2,0],S[k,2,1]; e=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
        if S[k,0,3]<=0 or S[k,1,3]<=0 or S[k,2,3]<=0 or (e>=-1e-12 and not (two[k] and e>1e-12)): continue
        x0=max(int(math.ceil(min(ax,bx,cx)-.5)),0); x1=min(int(math.floor(max(ax,bx,cx)-.5)),W-1); y0=max(int(math.ceil(min(ay,by,cy)-.5)),0); y1=min(int(math.floor(max(ay,by,cy)-.5)),Hh-1); t=Tt[k]
        for yy in range(y0,y1+1):
            for xx in range(x0,x1+1):
                X=xx+.5; Y=yy+.5; w1=((X-ax)*(cy-ay)-(Y-ay)*(cx-ax))/e; w2=((bx-ax)*(Y-ay)-(by-ay)*(X-ax))/e; w0=1-w1-w2
                if w0<0 or w1<0 or w2<0: continue
                z=w0*S[k,0,2]+w1*S[k,1,2]+w2*S[k,2,2]
                if z<=zb[yy,xx]: continue
                zb[yy,xx]=z; pid[yy,xx]=k; q0=w0*S[k,0,3]; q1=w1*S[k,1,3]; q2=w2*S[k,2,3]; q=q0+q1+q2; w0=q0/q; w1=q1/q; w2=q2/q
                nx=w0*Nn[k,0,0]+w1*Nn[k,1,0]+w2*Nn[k,2,0]; ny=w0*Nn[k,0,1]+w1*Nn[k,1,1]+w2*Nn[k,2,1]; nz=w0*Nn[k,0,2]+w1*Nn[k,1,2]+w2*Nn[k,2,2]; l=1/max(math.sqrt(nx*nx+ny*ny+nz*nz),1e-9)*(1 if e<0 else -1); nx*=l; ny*=l; nz*=l
                nl=nx*L[0]+ny*L[1]+nz*L[2]; s=min(max((nl+.55)/1.165,0.),1.); lit=s*s*(3-2*s); up=nz*.5+.5; nv=abs(nx*F[0]+ny*F[1]+nz*F[2]); fr=(1-min(nv,1.))**3.2*.55*(.35+.65*up)*(.4+.6*lit)
                if t<3:
                    tx=t0 if t==0 else t1 if t==1 else t2; th,tw=tx.shape[:2]; u=w0*Uv[k,0,0]+w1*Uv[k,1,0]+w2*Uv[k,2,0]; v=w0*Uv[k,0,1]+w1*Uv[k,1,1]+w2*Uv[k,2,1]; fx=u*tw-.5; fy=v*th-.5; ix=int(math.floor(fx)); iy=int(math.floor(fy)); fx-=ix; fy-=iy; ia=min(max(ix,0),tw-1); ib=min(max(ix+1,0),tw-1); ja=min(max(iy,0),th-1); jb=min(max(iy+1,0),th-1)
                for d in range(3):
                    a=w0*Cc[k,0,d]+w1*Cc[k,1,d]+w2*Cc[k,2,d]
                    if t<3: a*=(tx[ja,ia,d]*(1-fx)+tx[ja,ib,d]*fx)*(1-fy)+(tx[jb,ia,d]*(1-fx)+tx[jb,ib,d]*fx)*fy
                    amb=(.36,.37,.40)[d]*(1-up)+(.50,.53,.58)[d]*up; im[yy,xx,d]=a*(amb+(.60,.57,.50)[d]*lit+(.10,.08,.12)[d]*(1-lit))+fr*(.5,.48,.45)[d]*(a+(1-a)*.18)
    return zb,im,pid
def tex(n): return lin(np.asarray(Image.open(os.path.join(H,'textures',n)).convert('RGB'))[::-1]/255.).astype(np.float32)
_T=None; _U={}
def textures():
    global _T
    if _T is None: _T=[tex('Dahoom_Body.png'),tex('Dahoom_Head.png'),tex('Dahoom_Eyes.png')]
    return _T
def tris(v,q,uv=None,luv=None,col=None,t=3,two=False):
    """faces -> (corner places, normals, uv, colours, texture, both sides)"""
    nr=normals(v,q); c4=q[:,3]>=0; L=np.concatenate([[0],np.cumsum(np.where(c4,4,3))])[:-1]; out=[]; col=np.ones((len(v),3)) if col is None else col
    for a,b,c,m in ((0,1,2,np.ones(len(q),bool)),(0,2,3,c4)):
        ix=q[m][:,[a,b,c]]; n=len(ix); uu=np.stack([luv[L[m]+a],luv[L[m]+b],luv[L[m]+c]],1) if luv is not None else uv[ix] if uv is not None else np.zeros((n,3,2)); out.append((v[ix],nr[ix],uu,col[ix],np.full(n,t),np.full(n,two)))
    return [np.concatenate([o[k] for o in out]) for k in range(6)]
def figure(r,flower=False,face='Smile:.45',skip=()):
    """his meshes in the kart, ready to draw"""
    D=np.load(B('model.npz')) if 'D' not in _U else _U['D']; UV=np.load(B('uv.npz')) if 'UV' not in _U else _U['UV']; _U.update(D=D,UV=UV); fi=_U.setdefault('fi',np.load(B('face.npz'))['mouth_in']); out=[]; F=[x.split(':') for x in face.split(',') if x]
    for g,n,i,v,q,w in DR.model():
        if not DR.shown(g,n,flower) or n in skip: continue
        v0=v
        for f,k in F:
            if f'{i}_s_{f}' in _U.setdefault('files',set(D.files)): v=v+(_U.setdefault((i,f),D[f'{i}_s_{f}'].astype(float))-v0)*float(k)
        x=r.skin(v,w); f_=_U['files']; uf=_U.setdefault('uf',set(UV.files))
        if f'{i}_luv' in uf: out.append(tris(x,q,luv=_U.setdefault((i,'l'),UV[f'{i}_luv']),t=0 if g=='Body' else 1))
        elif f'{i}_uv' in f_:
            u=D[f'{i}_uv'].copy(); u=u*[.5,1]+[0 if n[-1]=='L' else .5,0] if n[:3]=='eye' else TL.atlas_uv(n,u,fi if n=='mouth' else None); out.append(tris(x,q,uv=u,t=2 if n[:3]=='eye' else 1))
        else: out.append(tris(x,q,col=lin(D[f'{i}_c']) if f'{i}_c' in f_ else None))
    return out
def steer(r,c):
    """Kart_Steer where the game has it"""
    d=np.load(SC+'steer.npz'); v=((d['v']@DR.M.T)@r.W.T+r.hub)@DR.M; t=np.concatenate([d['t'],np.full((len(d['t']),1),-1)],1); return [tris(v,t,col=lin(d['c']),two=True)]
def car(n,cut=99.):
    d=np.load(SC+f'car_{n}.npz'); v=d['v']; t=d['t']; t=t[v[t][:,:,2].max(1)<cut]; q=np.concatenate([t,np.full((len(t),1),-1)],1); return [tris(v,q,col=lin(np.clip(d['c']*np.array([.95,.5,.75]) if n=='dhari' else d['c']*.5+.05,0,1)),two=True)]
VIEW=dict(front=(0,8),q=(35,12),q2=(-35,12),left=(-90,4),right=(90,4),qb=(145,14),qb2=(-145,14),back=(180,8),top=(180,80),up=(180,40),lap=(20,50))        # yaw (0 = in front of him, 90 = from his right), height
def camera(v,at,size,w,h):
    """-> function giving screen places, view direction (towards the camera), up"""
    if v in('race','menu','close'):
        a={'race':((0,4.75,2.05),(0,-3.4,.75),62),'menu':((-.55,-3.3,1.45),(0,0,.80),26),'close':((-1.0,-2.6,1.3),(0,.05,.86),26)}[v]; e,t=(np.array(x,float) for x in a[:2]); f=t-e; f/=np.linalg.norm(f); fov=a[2]; k=h/2/math.tan(math.radians(fov)/2)
        if v=='race': k*=3.4                                                     # the middle of the screen, enlarged
        r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); o=np.array([0,0]) if v!='race' else np.array([0,((np.array([0,.1,.80])-e)@u)/((np.array([0,.1,.80])-e)@f)*k])
        def P(p): q=p-e; z=q@f; return np.stack([w/2+k*(q@r)/z,h/2-k*(q@u)/z+o[1],1/z,1/z],-1)
        return P,-f,u,r
    y,p=VIEW[v] if v in VIEW else (float(x) for x in v[1:].split('_')); y,p=math.radians(y),math.radians(p); d=np.array([-math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p)]); u=np.array([0,0,1.])-d*d[2]; u/=np.linalg.norm(u); r=np.cross(u,d); k=h/size; c=np.array(at,float)
    def P(q): q=q-c; return np.stack([w/2+k*(q@r),h/2-k*(q@u),q@d,np.ones(q.shape[:-1])],-1)
    return P,d,u,r
def shot(T,v,w,h,at=(0,.05,.80),size=1.25,ss=2,bg=(1,.98,.955),ao=True):
    V,Nn,Uv,Cc,Tt,Tw=(np.concatenate([t[k] for t in T]) for k in range(6)); P,d,u,r=camera(v,at,size,w*ss,h*ss); L=d*.62-r*.42+u*.66; L/=np.linalg.norm(L); zb,im,pid=_ras(P(V),Nn,Uv.astype(np.float64),Cc.astype(np.float64),Tt.astype(np.int64),*textures(),L,d,w*ss,h*ss,Tw); im=srgb(np.clip(im,0,1)); hole=pid<0
    if ao and v not in('race','menu','close'):                                     # a little shade where something stands close in front: shows what touches and what gapes
        from scipy.ndimage import gaussian_filter
        z=np.where(hole,-.5,zb); k=h*ss/size; g=gaussian_filter(np.maximum(z,-.5),k*.014); im*=(1-np.clip((g-z-.004)/.05,0,1)*.45*(~hole))[...,None]
    im[hole]=bg; return Image.fromarray((np.clip(im,0,1)*255+.5).astype(np.uint8)).resize((w,h),Image.BOX)
def sheet(rows,out,h,labels=None):
    """rows of pictures -> one file"""
    W,Hh=rows[0][0].size; o=Image.new('RGB',(W*max(len(r) for r in rows),Hh*len(rows)),'white'); d=ImageDraw.Draw(o)
    for j,r in enumerate(rows):
        for i,m in enumerate(r): o.paste(m,(i*W,j*Hh)); d.text((i*W+5,j*Hh+4),labels[j][i] if labels else '',fill=(200,0,0))
    o.save(out); print(out,o.size)
if __name__=='__main__':
    A=[a for a in sys.argv[1:] if '=' not in a]; K=dict(a.split('=',1) for a in sys.argv[1:] if '=' in a); poses,views,out=A[0].split(),A[1].split(),A[2]; h=int(K.get('h',440)); c=DR.STD if K.get('std')=='1' else DR.CAR; size=float(K.get('size',1.25)); at=tuple(float(x) for x in K['at'].split(',')) if 'at' in K else (0,.05,.80); w=int(h*float(K.get('wide',1.0))); rows=[]; lab=[]; extra=car(K['car'],float(K.get('cut',99))) if 'car' in K else []
    for p in poses:
        n,t,s=(p.split(':')+['0','0'])[:3]; ch=n=='cheer'; r=DR.seated(n,float(t),c,steer=float(s),ik=float(K.get('ik',0 if ch else 1)),accel=float(K.get('accel',0)),wob=float(K.get('wob',0))) if K.get('clip')!='1' else DR.Rig(DR.clip(n,float(t))).sit(c,arms=False); T=figure(r,K.get('flower','1' if ch else '0')=='1',K.get('face','Laugh:1' if ch else 'Smile:.45'),K.get('skip','').split(','))+(steer(r,c) if K.get('wheel','1')=='1' else [])+extra
        rows.append([shot(T,v,w,h,at,size,int(K.get('ss',2)),ao=K.get('ao','1')=='1') for v in views]); lab.append([p+' '+v for v in views]); print(p,'grip error %.1f mm'%(r.err*1000),{k:{a:(round(float(b),2) if not isinstance(b,tuple) else tuple(round(float(x),1) for x in b)) for a,b in i.items()} for k,i in r.info.items()})
    sheet(rows,out if ':' in out else SC+out,h,lab)

"""Quick look without Blender: view.py "000 045 ..." out.png [head|body|all] [expression] [columns] [ref=0]   the painted model in the frame of the drawings, lit like the game.
Rows: drawing | model | model with the ink of the drawing. ARM=80 lowers the arms to the neutral pose."""
import sys, os, json, math, numpy as np, numba as nb
from PIL import Image
from dah_lib import normals, H, B
import dah_shape as S, dah_tiles as TL
A=sys.argv[1:]; opt=dict(a.split('=') for a in A if '=' in a); A=[a for a in A if '=' not in a]; views,out=A[0].split(),A[1]; mode=A[2] if len(A)>2 else 'head'; ex=A[3] if len(A)>3 else ''; COLS=int(A[4]) if len(A)>4 else 1; REF=opt.get('ref','1')=='1'; INK=opt.get('ink','0')=='1'; WD=int(opt.get('w','1500')); D=np.load(B('model.npz')); UV=np.load(B('uv.npz')); names=json.loads(str(D['names'])); bones=json.loads(str(D['bones'])); SS=int(opt.get('ss','2'))
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def tex(n):
    p=os.path.join(H,'textures',n); return lin(np.asarray(Image.open(p).convert('RGB'))[::-1]/255.).astype(np.float32) if os.path.exists(p) else np.full((4,4,3),.35,np.float32)
TX=[tex('Dahoom_Body.png'),tex('Dahoom_Head.png'),tex('Dahoom_Eyes.png'),np.ones((4,4,3),np.float32)]
NB=[b[0] for b in bones] if isinstance(bones,list) else list(bones)
T=[]; fi=np.load(B('face.npz'))['mouth_in']
ARM=float(os.environ.get('ARM','40')); da=math.radians(ARM-40)
import dah_pose as DP; DP.setup(bones); PO=None
if 'pose' in opt:
    from importlib import import_module
    nm,_,tm=opt['pose'].partition(':'); fn=getattr(DP,nm) if hasattr(DP,nm) else getattr(import_module('dah_clips'),nm); PO=DP.Pose(); fn(PO,float(tm or 0))
for i,(g,n,sh) in enumerate(names):
    if g=='Flower' and opt.get('flower','0')=='0' or n in opt.get('skip','').split(',') or (n in dict(L=('handL','openR'),R=('handR','openL')).get(opt.get('open'),('handL','handR') if opt.get('open')=='1' else ('openL','openR'))): continue
    v=D[f'{i}_s_{ex}'] if ex and f'{i}_s_{ex}' in D.files else D[f'{i}_v']; v=v.astype(float).copy(); q=D[f'{i}_q']; w=D[f'{i}_w']
    if PO is not None: v=PO.skin(v,w)
    if g=='Body' and da:
        for s,e in ((1,'.L'),(-1,'.R')):
            k=sum(w[:,j] for j,b in enumerate(NB) if b.endswith(e) and not b.startswith(('hip','upperleg','knee','lowerleg','foot','shoulder'))); c=np.array([s*S.SH[0],S.SH[1],S.SH[2]]); p=v-c; co,sn=math.cos(da*s),math.sin(da*s); r=np.stack([p[:,0]*co+p[:,2]*sn,p[:,1],-p[:,0]*sn+p[:,2]*co],1)+c; v=v*(1-k[:,None])+r*k[:,None]
    nr=normals(v,q); c4=q[:,3]>=0; tri=[]; li=0; L=np.concatenate([[0],np.cumsum(np.where(c4,4,3))])[:-1]
    if f'{i}_luv' in UV.files: lu=UV[f'{i}_luv']; t=0 if g=='Body' else 1
    elif f'{i}_uv' in D.files:
        u=D[f'{i}_uv'].copy()
        if n[:3]=='eye': u=u*[.5,1]+[0 if n[-1]=='L' else .5,0]; t=2
        else: u=TL.atlas_uv(n,u,fi if n=='mouth' else None); t=1
        lu=None
    else: lu=None; u=np.zeros((len(v),2)); t=3
    col=lin(D[f'{i}_c']) if f'{i}_c' in D.files else np.ones((len(v),3))
    for a,b,c,m in ((0,1,2,np.ones(len(q),bool)),(0,2,3,c4)):
        f=q[m]; ix=f[:,[a,b,c]]; uu=(np.stack([lu[L[m]+a],lu[L[m]+b],lu[L[m]+c]],1) if lu is not None else u[ix]); T.append((v[ix],nr[ix],uu,col[ix],np.full(len(ix),t),np.full(len(ix),i)))
V,Nn,Uv,Cc,Tt,Pt=(np.concatenate([t[k] for t in T]) for k in range(6)); V=V.astype(np.float64)
@nb.njit(cache=True,parallel=False)
def render(XY,Zz,Nn,Uv,Cc,Tt,Pt,W,Hh,t0,t1,t2,t3,Ld,Vd):
    zb=np.full((Hh,W),1e9); im=np.zeros((Hh,W,3)); pid=np.full((Hh,W),-1)
    for k in range(len(XY)):
        ax,ay=XY[k,0]; bx,by=XY[k,1]; cx,cy=XY[k,2]; e=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
        if e>=-1e-12: continue
        x0=max(int(math.ceil(min(ax,bx,cx)-.5)),0); x1=min(int(math.floor(max(ax,bx,cx)-.5)),W-1); y0=max(int(math.ceil(min(ay,by,cy)-.5)),0); y1=min(int(math.floor(max(ay,by,cy)-.5)),Hh-1); t=Tt[k]; tx=t0 if t==0 else t1 if t==1 else t2 if t==2 else t3; th,tw=tx.shape[:2]
        for yy in range(y0,y1+1):
            for xx in range(x0,x1+1):
                X=xx+.5; Y=yy+.5; w1=((X-ax)*(cy-ay)-(Y-ay)*(cx-ax))/e; w2=((bx-ax)*(Y-ay)-(by-ay)*(X-ax))/e; w0=1-w1-w2
                if w0<0 or w1<0 or w2<0: continue
                z=w0*Zz[k,0]+w1*Zz[k,1]+w2*Zz[k,2]
                if z>=zb[yy,xx]: continue
                zb[yy,xx]=z; pid[yy,xx]=Pt[k]; u=w0*Uv[k,0,0]+w1*Uv[k,1,0]+w2*Uv[k,2,0]; v=w0*Uv[k,0,1]+w1*Uv[k,1,1]+w2*Uv[k,2,1]; fx=u*tw-.5; fy=v*th-.5; ix=int(math.floor(fx)); iy=int(math.floor(fy)); fx-=ix; fy-=iy; ia=min(max(ix,0),tw-1); ib=min(max(ix+1,0),tw-1); ja=min(max(iy,0),th-1); jb=min(max(iy+1,0),th-1)
                nx=w0*Nn[k,0,0]+w1*Nn[k,1,0]+w2*Nn[k,2,0]; ny=w0*Nn[k,0,1]+w1*Nn[k,1,1]+w2*Nn[k,2,1]; nz=w0*Nn[k,0,2]+w1*Nn[k,1,2]+w2*Nn[k,2,2]; l=1/max(math.sqrt(nx*nx+ny*ny+nz*nz),1e-9); nx*=l; ny*=l; nz*=l; nl=nx*Ld[0]+ny*Ld[1]+nz*Ld[2]; s=min(max((nl+.55)/(.55*1.9+.12),0.),1.); lit=s*s*(3-2*s); up=nz*.5+.5; nv=abs(nx*Vd[0]+ny*Vd[1]+nz*Vd[2]); fr=(1-min(nv,1.))**3.2*.55*(.35+.65*up)*(.4+.6*lit)
                for d in range(3):
                    a=((tx[ja,ia,d]*(1-fx)+tx[ja,ib,d]*fx)*(1-fy)+(tx[jb,ia,d]*(1-fx)+tx[jb,ib,d]*fx)*fy)*(w0*Cc[k,0,d]+w1*Cc[k,1,d]+w2*Cc[k,2,d]); amb=(.36,.37,.40)[d]*(1-up)+(.50,.53,.58)[d]*up; im[yy,xx,d]=a*(amb+(.60,.57,.50)[d]*lit+(.10,.08,.12)[d]*(1-lit))+fr*(.5,.48,.45)[d]*(a+(1-a)*.18)
    return zb,im,pid
CX={'000':174.3,'045':164.5,'090':166,'135':170,'180':174,'225':168,'270':163.5,'315':171}; NN={'000':'000_Front','045':'045_Front_Right','090':'090_Right','135':'135_Back_Right','180':'180_Back','225':'225_Back_Left','270':'270_Left','315':'315_Front_Left'}
w,h,zo,cy=dict(head=(210,215,6,107.5),body=(230,315,4,352.5),all=(260,510,3,255),wide=(380,510,3,255),hand=(150,60,12,265),lowback=(120,90,9,300),face=(130,120,10,138),low=(230,190,5,410),tors=(230,170,5,270))[mode]; s_=S.S; rows=[]
if mode in('body','low','tors'): CX['270']=160
AT=np.array([float(x) for x in opt['at'].split(',')]) if 'at' in opt else None                      # at=x,y,z,size: look at a place in space (size in metres)
if AT is not None: w=h=max(8,int(AT[3]/s_)); zo=int(opt.get('zo',max(1,round(720/w))))
def shot(v,w,h,zo,cy):
    if v=='top': d=np.array([0,0,1.]); up=np.array([0,1.,0])
    elif v=='below': d=np.array([0,-.55,-.835]); up=np.array([0,-.835,.55])
    elif v[:1]=='e': an,el=(math.radians(float(x)) for x in v[1:].split('_')); d=np.array([-math.sin(an)*math.cos(el),-math.cos(an)*math.cos(el),math.sin(el)]); up=np.array([0,0,1.])-d*d[2]; up/=np.linalg.norm(up)
    else: an=math.radians(float(v)); d=np.array([-math.sin(an),-math.cos(an),0]); up=np.array([0,0,1.])
    r=np.cross(up,d); z=zo*SS; W,Hh=w*z,h*z; c=np.array([0,0,(497.5-cy)*s_]) if v not in('top','below') else np.array([0,-.02,1.25]); c=AT[:3] if AT is not None else c; p=V-c; XY=np.stack([p@r/s_*z+W/2,Hh/2-p@up/s_*z],-1); Zz=-(p@d); l=d*.62-r*.42+np.array([0,0,1.])*.66; l/=np.linalg.norm(l); zb,im,pid=render(XY,Zz,Nn,Uv.astype(np.float64),Cc.astype(np.float64),Tt,Pt,W,Hh,*TX,l,d); im=srgb(np.clip(im,0,1)); bg=pid<0; im[bg]=(1,.98,.955)
    if INK:
        from scipy.ndimage import minimum_filter, maximum_filter, gaussian_filter
        zf=np.where(bg,.9,zb); k=int(1.7*z)|1; edge=(zf-minimum_filter(zf,size=k))>.03; im[edge]=im[edge]*0+.03
    return Image.fromarray((np.clip(im,0,1)*255+.5).astype(np.uint8)).resize((w*zo,h*zo),Image.BOX)
if opt.get('raw'):
    for v in views: shot(v,w,h,zo,cy).save(f'{out}_{v}.png')
    sys.exit()
for v in views:
    m=shot(v,w,h,zo,cy)
    if not REF or v not in NN: rows.append(m); continue
    r=Image.open(f'{H}/ref/Dahoom/Turnaround/{NN[v]}.png').convert('RGB'); cx=CX[v] if mode!='face' or v=='000' else CX[v]; r=r.transform((w*zo,h*zo),Image.EXTENT,(cx-w/2,cy-h/2,cx+w/2,cy+h/2),Image.BICUBIC,fillcolor=(254,249,245)); a=np.asarray(r).astype(float); b=np.asarray(m).astype(float); ink=np.clip((70-a.max(-1))/50,0,1)[...,None]
    o=Image.new('RGB',(w*zo*(3 if opt.get('ov','1')=='1' else 2),h*zo)); o.paste(r,(0,0)); o.paste(m,(w*zo,0)); (o.paste(Image.fromarray((b*(1-ink)+np.array([20,60,255.])*ink).astype(np.uint8)),(2*w*zo,0)) if opt.get('ov','1')=='1' else 0); rows.append(o)
W,Hh=max(r.size[0] for r in rows),max(r.size[1] for r in rows); n=(len(rows)+COLS-1)//COLS; s=Image.new('RGB',(W*COLS,Hh*n),'white'); [s.paste(o,((i%COLS)*W,(i//COLS)*Hh)) for i,o in enumerate(rows)]; s=s.resize((WD,round(WD*s.height/s.width)),Image.LANCZOS); s.save(out); print(out,s.size)

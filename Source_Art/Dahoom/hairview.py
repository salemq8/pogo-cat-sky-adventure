"""hairview.py "views" out.png [cols] [w=..] [win=x0,y0,x1,y1]: the locks on the head sculpt right after dah_hair.py (no uv, no textures needed).
Each view: drawing | locks, both with the dark tones opened up. Locks are shaded from valley to crest."""
import sys, os, json, math, numpy as np, numba as nb
from PIL import Image
from dah_lib import normals, H, B, hx, st, mix
import dah_shape as S
A=sys.argv[1:]; opt=dict(a.split('=') for a in A if '=' in a); A=[a for a in A if '=' not in a]; views,out=A[0].split(),A[1]; COLS=int(A[2]) if len(A)>2 else 1; WD=int(opt.get('w','1800')); SS=2; lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
T=[]
def put(v,q,c):
    n=normals(v,q); c4=q[:,3]>=0
    for a,b,d,m in ((0,1,2,np.ones(len(q),bool)),(0,2,3,c4)): f=q[m][:,[a,b,d]]; T.append((v[f],n[f],lin(c)[f]))
d=np.load(B('quad_head.npz')); v=d['v'].astype(float); q=d['q']; a=np.cross(v[q[:,1]]-v[q[:,0]],v[q[:,2]]-v[q[:,0]]); q=q if (a*(v[q[:,0]]-v.mean(0))).sum()>0 else np.where(q[:,3:]>=0,q[:,::-1],q[:,[2,1,0,3]]); m=st(-.003,.003,S.hairat(v.astype(np.float32))); put(v,q,mix(np.broadcast_to(hx('CB7B47'),v.shape),hx('1E1614'),m))
ve,qe,_=S.earmesh()
for s in (1,-1): put(ve*[s,1,1],qe if s>0 else qe[:,::-1],np.broadcast_to(hx('CB7B47'),ve.shape))
h=np.load(B('hair.npz')); meta=h['locks_meta']; off=np.concatenate([[0],np.cumsum(meta[:,0]*meta[:,1])]); V=h['locks_v'].astype(float); C=np.zeros(V.shape,np.float32)
for k,(n,sg) in enumerate(meta):
    R=V[off[k]:off[k+1]].reshape(n,sg,3); c_=h[f'c{k}']; b=np.cross(c_[:,3:6],np.gradient(c_[:,:3],axis=0)); b/=np.linalg.norm(b,axis=1,keepdims=True)+1e-9; u=np.abs(np.einsum('ijk,ik->ij',R-c_[:,None,:3],b))/np.maximum(c_[:,6:7],1e-5); up=np.einsum('ijk,ik->ij',R-c_[:,None,:3],c_[:,3:6])
    c=mix(np.broadcast_to(hx('4A3C37'),(n,sg,3)),hx('0A0605'),st(.45,1.0,u)); C[off[k]:off[k+1]]=c.reshape(-1,3)
put(V,h['locks_q'],C)
w=np.load(B('wreath.npz')); put(w['wreath_v'].astype(float),w['wreath_q'],w['wreath_c'].astype(np.float32)) if opt.get('wreath','1')=='1' else 0
if os.path.exists(B('face.npz')):
    z=np.load(B('face.npz')); [put(z[n+'_v'].astype(float),z[n+'_q'],np.broadcast_to(hx('20150F' if n[:3]!='eye' else 'F0E6DA'),z[n+'_v'].shape)) for n in ('browL','browR','lashL','lashR','must','eyeL','eyeR')]
V3,N3,C3=(np.concatenate([t[k] for t in T]).astype(np.float64) for k in range(3))
@nb.njit(cache=True)
def render(XY,Zz,Nn,Cc,W,Hh,Ld,Vd):
    zb=np.full((Hh,W),1e9); im=np.zeros((Hh,W,3)); hit=np.zeros((Hh,W),np.bool_)
    for k in range(len(XY)):
        ax,ay=XY[k,0]; bx,by=XY[k,1]; cx,cy=XY[k,2]; e=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
        if e>=-1e-12: continue
        x0=max(int(math.ceil(min(ax,bx,cx)-.5)),0); x1=min(int(math.floor(max(ax,bx,cx)-.5)),W-1); y0=max(int(math.ceil(min(ay,by,cy)-.5)),0); y1=min(int(math.floor(max(ay,by,cy)-.5)),Hh-1)
        for yy in range(y0,y1+1):
            for xx in range(x0,x1+1):
                X=xx+.5; Y=yy+.5; w1=((X-ax)*(cy-ay)-(Y-ay)*(cx-ax))/e; w2=((bx-ax)*(Y-ay)-(by-ay)*(X-ax))/e; w0=1-w1-w2
                if w0<0 or w1<0 or w2<0: continue
                z=w0*Zz[k,0]+w1*Zz[k,1]+w2*Zz[k,2]
                if z>=zb[yy,xx]: continue
                zb[yy,xx]=z; hit[yy,xx]=True; nx=w0*Nn[k,0,0]+w1*Nn[k,1,0]+w2*Nn[k,2,0]; ny=w0*Nn[k,0,1]+w1*Nn[k,1,1]+w2*Nn[k,2,1]; nz=w0*Nn[k,0,2]+w1*Nn[k,1,2]+w2*Nn[k,2,2]; l=1/max(math.sqrt(nx*nx+ny*ny+nz*nz),1e-9); nx*=l; ny*=l; nz*=l; nl=nx*Ld[0]+ny*Ld[1]+nz*Ld[2]; s=min(max((nl+.55)/1.165,0.),1.); lit=s*s*(3-2*s); up=nz*.5+.5
                for d in range(3): im[yy,xx,d]=(w0*Cc[k,0,d]+w1*Cc[k,1,d]+w2*Cc[k,2,d])*(.36*(1-up)+.52*up+.57*lit+.09*(1-lit))
    return zb,im,hit
CX={'000':174.3,'045':164.5,'090':166,'135':170,'180':174,'225':168,'270':163.5,'315':171}; DY={'000':0,'045':0,'090':0,'135':2,'180':-3.5,'225':-3,'270':-4.5,'315':-4.5}; NN={'000':'000_Front','045':'045_Front_Right','090':'090_Right','135':'135_Back_Right','180':'180_Back','225':'225_Back_Left','270':'270_Left','315':'315_Front_Left'}
def openup(a): l=a.max(-1,keepdims=True); k=np.clip(l/.34,0,1)**.62; return np.where(l<.34,a/np.maximum(l,1e-3)*k*.92,.86+.14*a)
x0,y0,x1,y1=map(float,opt.get('win','60,5,270,205').split(',')); rows=[]
for v in views:
    zo=8 if len(views)<=2 else 5
    if v in ('top','topf'): d=np.array([0,0,1.]) if v=='top' else np.array([0,-.55,.835]); up=np.array([0,1.,0]) if v=='top' else np.array([0,.835,.55]); cx,dy=165,0; c0=np.array([0,0,1.6])
    else: an=math.radians(float(v)); d=np.array([-math.sin(an),-math.cos(an),0]); up=np.array([0,0,1.]); cx,dy=CX[v],DY[v]; c0=np.zeros(3)
    r=np.cross(up,d); z=zo*SS; W,Hh=int((x1-x0)*z),int((y1-y0)*z); P=V3-c0
    if v in ('top','topf'): X=(P@r/S.S+cx-x0)*z; Y=(105-P@up/S.S-y0)*z
    else: X=(P@r/S.S+cx-x0)*z; Y=(497.5+dy-P@up/S.S-y0)*z
    l=d*.62-r*.42+np.array([0,0,1.])*.66; l/=np.linalg.norm(l); zb,im,hit=render(np.stack([X,Y],-1),-(P@d),N3,C3,W,Hh,l,d); im=srgb(np.clip(im,0,1)); im[~hit]=(1,.98,.955); zf=np.where(hit,zb,.9)
    from scipy.ndimage import minimum_filter
    im[(zf-minimum_filter(zf,size=int(1.6*z)|1))>.034]=.02
    m=Image.fromarray((openup(np.clip(im,0,1))*255).astype(np.uint8)).resize((W//SS,Hh//SS),Image.BOX)
    if v in NN: ref=np.asarray(Image.open(f'{H}/ref/Dahoom/Turnaround/{NN[v]}.png').convert('RGB').transform((W//SS,Hh//SS),Image.EXTENT,(x0,y0,x1,y1),Image.BICUBIC,fillcolor=(254,249,245)),float)/255; o=Image.new('RGB',(m.width*2+6,m.height),'white'); o.paste(Image.fromarray((openup(ref)*255).astype(np.uint8)),(0,0)); o.paste(m,(m.width+6,0)); rows.append(o)
    else: rows.append(m)
W,Hh=max(r.size[0] for r in rows)+6,max(r.size[1] for r in rows)+6; n=(len(rows)+COLS-1)//COLS; s=Image.new('RGB',(W*COLS,Hh*n),'white'); [s.paste(o,((i%COLS)*W,(i//COLS)*Hh)) for i,o in enumerate(rows)]; s=s.resize((WD,round(WD*s.height/s.width)),Image.LANCZOS); s.save(out); print(out,s.size)

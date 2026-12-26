"""view.py: quick pictures of the race car with its driver, as the game sees them (perspective, sun, soft shade), without Blender or Unity.
Space: metres of the race cars, x = the car's left, y = to the back, z up, origin on the ground in the middle between the axles.
parts: list of dicts name, v, t, n, and either uv (0..1, with tex) or c (0..1 colours); optional glow. shot(parts,cam,size) -> PIL image; CAMS holds the views used most."""
import numpy as np, numba as nb, math
from PIL import Image, ImageDraw

@nb.njit(cache=True)
def _ras(P,T,N,C,G,UV,tex,has,w,h,L,E,W,im,zb,idb,pid,cull):
    H,WW=tex.shape[0],tex.shape[1]
    for k in range(len(T)):
        a,b,c=T[k]; x0,y0,q0=P[a]; x1,y1,q1=P[b]; x2,y2,q2=P[c]
        if q0<=0 or q1<=0 or q2<=0: continue
        ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if ar==0: continue
        if cull and ar>0: continue
        for yy in range(max(int(min(y0,y1,y2)),0),min(int(max(y0,y1,y2))+2,h)):
            for xx in range(max(int(min(x0,x1,x2)),0),min(int(max(x0,x1,x2))+2,w)):
                px,py=xx+.5,yy+.5; w0=((x1-px)*(y2-py)-(x2-px)*(y1-py))/ar; w1=((x2-px)*(y0-py)-(x0-px)*(y2-py))/ar; w2=1-w0-w1
                if w0<0 or w1<0 or w2<0: continue
                q=w0*q0+w1*q1+w2*q2
                if q<=zb[yy,xx]: continue
                w0*=q0/q; w1*=q1/q; w2*=q2/q
                nx,ny,nz=w0*N[a,0]+w1*N[b,0]+w2*N[c,0],w0*N[a,1]+w1*N[b,1]+w2*N[c,1],w0*N[a,2]+w1*N[b,2]+w2*N[c,2]; l=math.sqrt(nx*nx+ny*ny+nz*nz)+1e-9; nx/=l; ny/=l; nz/=l
                d=nx*L[0]+ny*L[1]+nz*L[2]; s=min(max((d+.25)/.75,0.),1.); s=s*s*(3-2*s); sky=.5+.5*nz; lum=.50+.13*sky+.47*s
                g=w0*G[a]+w1*G[b]+w2*G[c]
                if g>0: lum=lum*(1-g)+1.05*g
                if has:
                    u,v=(w0*UV[a,0]+w1*UV[b,0]+w2*UV[c,0])*WW-.5,(1-(w0*UV[a,1]+w1*UV[b,1]+w2*UV[c,1]))*H-.5; i,j=int(math.floor(v)),int(math.floor(u)); fv,fu=v-i,u-j; i=min(max(i,0),H-2); j=min(max(j,0),WW-2)
                    for e in range(3): im[yy,xx,e]=min(((tex[i,j,e]*(1-fu)+tex[i,j+1,e]*fu)*(1-fv)+(tex[i+1,j,e]*(1-fu)+tex[i+1,j+1,e]*fu)*fv)*lum,1.)
                else:
                    for e in range(3): im[yy,xx,e]=min((w0*C[a,e]+w1*C[b,e]+w2*C[c,e])*lum,1.)
                zb[yy,xx]=q; idb[yy,xx]=pid

def camera(eye,target,fov,w,h,up=(0,0,1)):
    """fov: vertical, degrees, as in Unity"""
    e=np.array(eye,float); f=np.array(target,float)-e; f/=np.linalg.norm(f); r=np.cross(f,np.array(up,float)); r/=np.linalg.norm(r); u=np.cross(r,f); k=h/2/math.tan(math.radians(fov)/2)
    def P(v):
        q=np.asarray(v,float)-e; z=q@f; z=np.where(np.abs(z)<1e-6,1e-6,z); return np.stack([w/2+k*(q@r)/z,h/2-k*(q@u)/z,np.where(z>.05,1/z,0.)],1)
    return P
def orbit(yaw,pitch,dist,target,fov):
    """yaw as the reference sheets are numbered: 0 front, 90 nose to the right of the picture, 180 rear, 270 nose to the left; pitch = degrees down"""
    a,b=math.radians(yaw),math.radians(pitch); d=np.array([math.sin(a)*math.cos(b)*-1.,-math.cos(a)*math.cos(b),math.sin(b)]); return tuple(np.array(target,float)+d*dist),tuple(target),fov
# race camera (KartRace.cs) and driver menu: filled in from the game's numbers
CAMS={'front':orbit(0,6,6,(0,0,.62),24),'45':orbit(45,6,6,(0,0,.60),25),'90':orbit(90,4,6,(0,0,.62),24),'135':orbit(135,6,6,(0,0,.60),25),'180':orbit(180,6,6,(0,0,.62),24),'225':orbit(225,6,6,(0,0,.60),25),'270':orbit(270,4,6,(0,0,.62),24),'315':orbit(315,6,6,(0,0,.60),25),
 'chase':((0,4.6,2.05),(0,-3.4,.75),63),'chasez':((0,4.6,2.05),(0,0,.62),22),'end':((-2.45,-2.75,1.55),(0,0,.80),34),'back_high':orbit(180,30,5.5,(0,0,.6),27),'front_high':orbit(0,30,5.5,(0,0,.6),27),'top':((0,.001,6.5),(0,0,.4),24),'menu':orbit(20,13,6,(0,0,.60),25),'in_rear':orbit(200,34,2.6,(0,.15,.68),30),'in_front':orbit(20,38,2.6,(0,0,.68),30),'in_left':orbit(268,22,2.6,(0,.05,.70),30),'in_right':orbit(92,22,2.6,(0,.05,.70),30),'rail':orbit(235,30,2.2,(0,.3,.80),30),'pillar':orbit(40,22,2.2,(0,-.1,.75),30)}
def shot(parts,cam,size=(800,450),tex=None,ss=2,sun=(.45,.55,.80),bg=((205,226,240),(150,196,120)),ids=False,cull=True):
    w,h=size[0]*ss,size[1]*ss; eye,tg,fov=CAMS[cam] if isinstance(cam,str) else cam; P=camera(eye,tg,fov,w,h); yy=np.linspace(0,1,h)[:,None,None]; im=(np.array(bg[0])*(1-yy)+np.array(bg[1])*yy)/255*np.ones((h,w,1)); im=im.copy(); zb=np.zeros((h,w)); idb=np.full((h,w),-1,np.int64); L=np.array(sun,float); L/=np.linalg.norm(L); one=np.zeros((2,2,3)); tx=tex if tex is not None else one
    for k,p in enumerate(parts):
        v=np.asarray(p['v'],float); n=len(v); has=p.get('uv') is not None; _ras(P(v),np.ascontiguousarray(p['t'],dtype=np.int64),np.ascontiguousarray(p['n'],dtype=float),np.ascontiguousarray(p['c'],dtype=float) if not has else np.ones((1,3)),np.ascontiguousarray(p.get('g',np.zeros(n)),dtype=float),np.ascontiguousarray(p['uv'],dtype=float) if has else np.zeros((1,2)),tx if p.get('tex') is None else p['tex'],has,w,h,L,np.array(eye,float),0.,im,zb,idb,k,cull and not p.get('two',False))
    pic=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).resize(size,Image.BOX); return (pic,idb) if ids else pic
def normals(v,t):
    n=np.zeros((len(v),3)); f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    for k in range(3): np.add.at(n,t[:,k],f)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def sheet(parts,cams,out,size=(800,450),cols=2,tex=None,ss=2,label=True,**kw):
    cells=[]
    for c in cams:
        m=shot(parts,c,size,tex,ss,**kw)
        if label: ImageDraw.Draw(m).text((6,4),c if isinstance(c,str) else 'cam',fill=(200,30,30))
        cells.append(m)
    rows=[cells[i:i+cols] for i in range(0,len(cells),cols)]; s=Image.new('RGB',(size[0]*cols,size[1]*len(rows)),'white')
    for j,r in enumerate(rows):
        for i,c in enumerate(r): s.paste(c,(i*size[0],j*size[1]))
    s.save(out); print(out,s.size)

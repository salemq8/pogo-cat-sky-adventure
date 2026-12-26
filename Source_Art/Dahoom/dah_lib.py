"""Painting tools shared by dah_paint.py: texel raster, noise, strokes that follow a direction field, traced shapes."""
import numpy as np, os, json, math
import numba as nb
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates, distance_transform_edt, gaussian_filter
F=np.float32; H=os.path.dirname(os.path.abspath(__file__)); B=lambda n:os.path.join(H,'build',n); N=2048
def hx(h): return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)],F)
def st(a,b,x): t=np.clip((np.asarray(x,F)-a)/(b-a),0,1); return (t*t*(3-2*t)).astype(F)
def mix(a,b,t): t=np.asarray(t,F)[...,None]; return a+(b-a)*t
@nb.njit(cache=True,parallel=True,fastmath=True)
def hash3(q,s):
    n=len(q); o=np.empty(n,np.float32)
    for i in nb.prange(n):
        h=(np.uint32(q[i,0]&0xffffffff)*np.uint32(73856093))^(np.uint32(q[i,1]&0xffffffff)*np.uint32(19349663))^(np.uint32(q[i,2]&0xffffffff)*np.uint32(83492791))^np.uint32(s*2654435761&0xffffffff); h^=h>>np.uint32(13); h=np.uint32(h*np.uint32(1274126177)); h^=h>>np.uint32(16); o[i]=(h&np.uint32(0xffffff))/16777215.
    return o
@nb.njit(cache=True,inline='always')
def _h(a,b,c,s):
    h=(np.uint32(a&0xffffffff)*np.uint32(73856093))^(np.uint32(b&0xffffffff)*np.uint32(19349663))^(np.uint32(c&0xffffffff)*np.uint32(83492791))^np.uint32(s*2654435761&0xffffffff); h^=h>>np.uint32(13); h=np.uint32(h*np.uint32(1274126177)); h^=h>>np.uint32(16); return (h&np.uint32(0xffffff))/16777215.
@nb.njit(cache=True,parallel=True,fastmath=True)
def _smear(P,D,f,step,cnt,s):
    """value noise at P*f, averaged over cnt places along D"""
    n=len(P); o=np.empty(n,np.float32)
    for i in nb.prange(n):
        t=0.
        for k in range(cnt):
            e=(k-cnt/2)*step if cnt>1 else 0.; x=(P[i,0]+D[i,0]*e)*f; y=(P[i,1]+D[i,1]*e)*f; z=(P[i,2]+D[i,2]*e)*f; a=int(math.floor(x)); b=int(math.floor(y)); c=int(math.floor(z)); x-=a; y-=b; z-=c; x=x*x*(3-2*x); y=y*y*(3-2*y); z=z*z*(3-2*z)
            for d in range(8): u=d&1; v=(d>>1)&1; w=(d>>2)&1; t+=(x if u else 1-x)*(y if v else 1-y)*(z if w else 1-z)*_h(a+u,b+v,c+w,s)
        o[i]=t/cnt
    return o
def noise(p,f,s=1): p=np.ascontiguousarray(p,np.float64); return _smear(p,p,float(f),0.,1,int(s))
def strokes(P,fl,f,step,cnt,s=1):
    """noise smeared along the direction field fl: hair strands, about -1..1"""
    return (_smear(np.ascontiguousarray(P,np.float64),np.ascontiguousarray(fl,np.float64),float(f),float(step),int(cnt),int(s))-.5)*F(math.sqrt(cnt)*2.2)
@nb.njit(cache=True)
def _raster(v,n,q,uv,pos,nor,pid,k,N):
    L=0
    for a in range(len(q)):
        c=4 if q[a,3]>=0 else 3
        for t in range(c-2):
            i0,i1,i2=0,t+1,t+2; ax,ay=uv[L+i0]; bx,by=uv[L+i1]; dx,dy=uv[L+i2]; e=(bx-ax)*(dy-ay)-(by-ay)*(dx-ax)
            if abs(e)<1e-9: continue
            x0=max(int(math.floor(min(ax,bx,dx)-1.1)),0); x1=min(int(math.ceil(max(ax,bx,dx)+1.1)),N); y0=max(int(math.floor(min(ay,by,dy)-1.1)),0); y1=min(int(math.ceil(max(ay,by,dy)+1.1)),N); ae=abs(e); h0=1.05*math.hypot(bx-dx,by-dy)/ae; h1=1.05*math.hypot(ax-dx,ay-dy)/ae; h2=1.05*math.hypot(ax-bx,ay-by)/ae
            for yy in range(y0,y1):
                for xx in range(x0,x1):
                    X=xx+.5; Y=yy+.5; w1=((X-ax)*(dy-ay)-(Y-ay)*(dx-ax))/e; w2=((bx-ax)*(Y-ay)-(by-ay)*(X-ax))/e; w0=1-w1-w2; inside=w0>=0 and w1>=0 and w2>=0
                    if not inside and (pid[yy,xx]>=0 or w0<-h0 or w1<-h1 or w2<-h2): continue
                    j0,j1,j2=q[a,i0],q[a,i1],q[a,i2]
                    for d in range(3): pos[yy,xx,d]=w0*v[j0,d]+w1*v[j1,d]+w2*v[j2,d]; nor[yy,xx,d]=w0*n[j0,d]+w1*n[j1,d]+w2*n[j2,d]
                    pid[yy,xx]=k
        L+=c
def normals(v,q):
    fn=np.cross(v[q[:,1]]-v[q[:,0]],v[q[:,2]]-v[q[:,0]]); n=np.zeros_like(v)
    for k in range(4): m=q[:,k]>=0; np.add.at(n,q[m,k],fn[m])
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
class Atlas:
    """position, normal and part of every texel"""
    def __init__(s,D,UV,ids):
        s.pos=np.zeros((N,N,3),np.float64); s.nor=np.zeros((N,N,3),np.float64); s.pid=np.full((N,N),-1,np.int64)
        for i in ids: v=D[f'{i}_v'].astype(float); q=D[f'{i}_q'].astype(np.int64); _raster(v,normals(v,q),q,(UV[f'{i}_luv']*N).astype(np.float64),s.pos,s.nor,s.pid,i,N)
        s.cov=s.pid>=0; s.P=s.pos[s.cov].astype(F); n=s.nor[s.cov]; s.N=(n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6)).astype(F); s.I=s.pid[s.cov]
class Sheet:
    """traced shapes in a picture window (x0,y0)-(x1,y1) with k samples per pixel; sample them at any (px,py)"""
    def __init__(s,x0,y0,x1,y1,k=2.): s.o=(x0,y0); s.k=k; s.w=int((x1-x0)*k); s.h=int((y1-y0)*k)
    def blank(s): return Image.new('L',(s.w*2,s.h*2))
    def pt(s,p): return [((a-s.o[0])*s.k*2,(b-s.o[1])*s.k*2) for a,b in p]
    def done(s,im,soft): a=np.asarray(im.resize((s.w,s.h),Image.BOX),F)/255; return gaussian_filter(a,soft*s.k) if soft else a
    def poly(s,pts,soft=.6,smooth=True): im=s.blank(); c=curve(pts,10,True) if smooth else pts; ImageDraw.Draw(im).polygon(s.pt(c),fill=255); return s.done(im,soft)
    def stroke(s,pts,w,soft=.6,n=40):
        """w: widths along the stroke"""
        c=curve(pts,max(2,n//max(len(pts)-1,1))); d=np.gradient(c,axis=0); m=np.stack([-d[:,1],d[:,0]],1); m/=np.linalg.norm(m,axis=1,keepdims=True)+1e-9; t=np.linspace(0,1,len(c)); r=np.interp(t,np.linspace(0,1,len(w)),w)[:,None]/2; im=s.blank(); g=ImageDraw.Draw(im); g.polygon(s.pt(np.concatenate([c+m*r,(c-m*r)[::-1]])),fill=255); return s.done(im,soft)
    def at(s,a,px,py): return map_coordinates(a,[(np.asarray(py)-s.o[1])*s.k-.5,(np.asarray(px)-s.o[0])*s.k-.5],order=1,mode='constant',cval=0).astype(F)
def curve(pts,n=10,closed=False):
    P=np.array(pts,float); P=np.vstack([P[-1],P,P[0],P[1]]) if closed else np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]
        for t in np.arange(n)/n: out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not closed: out.append(P[-2])
    return np.array(out)
def spread(img,cov): i=distance_transform_edt(~cov,return_distances=False,return_indices=True); return img[i[0],i[1]]
def save(img,name): os.makedirs(os.path.join(H,'textures'),exist_ok=True); Image.fromarray((np.clip(img[::-1],0,1)*255+.5).astype(np.uint8)).save(os.path.join(H,'textures',name)); print('saved',name)

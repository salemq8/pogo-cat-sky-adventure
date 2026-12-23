"""Omar (NPC_OMAR), step 1: sculpts every body part as a distance field and writes the raw surfaces to build/parts.npz.
Units are metres, he looks along -Y, +X is his left. Measurements come from reference/omar_reference.png (1.80 m tall)."""
import numpy as np, os, sys, time
from scipy.interpolate import PchipInterpolator as Pchip
from skimage.measure import marching_cubes
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); CH=1.206                    # chin height
F=np.float32
def V(*a): return np.array(a,F)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(P,c,r,R=None):
    q=P-V(*c)
    if R is not None: q=q@np.asarray(R,F)
    r=V(*r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
def cone(P,a,b,r1,r2):
    a=V(*a); b=V(*b); d=b-a; t=np.clip((P-a)@d/(d@d),0,1); return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(r1+(r2-r1)*t)
def sup(P,c,r,p):
    q=np.abs(P-V(*c)); r=V(*r); f=((q/r)**p).sum(-1)**(1/p); l=np.linalg.norm(q,axis=-1); return l*(1-1/np.maximum(f,1e-4))
def rot(ax,deg):
    a=np.radians(deg); c,s=np.cos(a),np.sin(a); return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax],F)
class Loft:
    """Stack of super-ellipses: rows of (z, half width, front y, back y[, centre x])."""
    def __init__(s,rows,n=2.35,z0=0):
        a=np.array(rows,float); s.z=a[:,0]+z0; s.f=[Pchip(s.z,a[:,i]) for i in range(1,a.shape[1])]; s.n=n
    def __call__(s,P,side=1):
        z=np.clip(P[...,2],s.z[0],s.z[-1]); a,yf,yb=(f(z).astype(F) for f in s.f[:3]); cx=s.f[3](z).astype(F)*side if len(s.f)>3 else 0
        x=np.abs(P[...,0]-cx); y=np.abs(P[...,1]-(yf+yb)/2); b=(yb-yf)/2; f=((x/a)**s.n+(y/b)**s.n)**(1/s.n); l=np.hypot(x,y)
        d=l-l/np.maximum(f,1e-4); d=np.where(l<1e-4,-np.minimum(a,b),d); return np.maximum(d*.85,np.abs(P[...,2]-z)+np.where(P[...,2]==z,-1,0))

# ---------------------------------------------------------------- head
HEAD=Loft([(0,.058,-.212,-.05),(.012,.103,-.246,.0),(.035,.141,-.268,.05),(.07,.168,-.278,.10),(.11,.181,-.276,.15),(.16,.189,-.262,.195),(.22,.191,-.250,.222),(.30,.190,-.246,.238),(.38,.183,-.234,.235),(.44,.168,-.200,.215),(.49,.125,-.145,.16),(.53,.05,-.06,.07)],2.5,CH)
EAR=(.212,.036,.172)
def head(P):
    d=HEAD(P); Q=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1)
    d=smin(d,ell(Q,(.095,-.188,CH+.142),(.064,.062,.054)),.06)                                                   # cheeks
    d=smin(d,ell(P,(0,-.262,CH+.190),(.034,.047,.027)),.032)                                                      # button nose
    d=smin(d,ell(P,(0,-.262,CH+.128),(.052,.026,.022)),.03)                                                      # lips
    ex,ey,eh=EAR; e=ell(Q,(ex+.004,ey,CH+eh),(.046,.057,.071),rot('z',18)); e=smax(e,-ell(Q,(ex+.046,ey-.026,CH+eh+.008),(.024,.034,.044),rot('z',18)),.018); d=smin(d,e,.012)
    return smin(d,cone(P,(0,.0,CH-.10),(0,.015,CH+.06),.104,.102),.02)
# hair: a soft cap full of snail curls, with loose hooks on the outline. Below ZMIN the sides are faded short (painted).
HC=(0,-.012,.374); HR=(.256,.258,.218)
ZMIN=Pchip([-.40,-.22,-.12,-.03,.04,.10,.16,.22,.40],[.428,.420,.405,.372,.345,.305,.262,.232,.225])
def spline(pts,n):
    P=np.array(pts,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]
        for t in np.arange(n)/n: out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(P[-2]); return np.array(out)
def _curls():
    """-> list of (points, radii) in head space (height above the chin)"""
    r=np.random.default_rng(11); out=[]; N=112; g=np.pi*(3-5**.5); C=np.array(HC); R=np.array(HR)
    for i in range(N):
        z=1-2*(i+.5)/N; a=i*g; d=np.array([np.cos(a)*np.sqrt(1-z*z),np.sin(a)*np.sqrt(1-z*z),z]); p=C+d*R*(1+.035*r.uniform(-1,1)); b=float(ZMIN(np.clip(p[1],-.4,.4)))
        if p[2]<b+.012: continue
        n=d/R; n/=np.linalg.norm(n); u=np.cross(n,[0,0,1.]) if abs(n[2])<.95 else np.array([1.,0,0]); u/=np.linalg.norm(u); w=np.cross(n,u); s=1 if r.random()<.5 else -1; k=r.uniform(1.0,1.34); t=np.linspace(0,1,17); th=r.uniform(0,2*np.pi)+s*2*np.pi*1.08*t; rho=.0350*k*(1-.70*t)
        c=p+np.outer(rho*np.cos(th),u)+np.outer(rho*np.sin(th),w)+np.outer(-.016+.034*k*t**.8+.010*r.uniform(-1,1),n); out.append((c,.0285*k*(1-.40*t)*np.minimum(1,.62+2.2*t)))
        if r.random()<.34 and n[2]>-.35:                                             # a loose hook that leaves the outline
            f=np.cross(n,u*np.cos(q:=r.uniform(0,6.28))+w*np.sin(q)); t=np.linspace(0,1,15); th=-.5*np.pi+s*np.radians(265)*t; rh=.0225*(1-.30*t); m=p+n*.034*k+u*.03*r.uniform(-1,1)
            out.append((m+np.outer(rh*np.cos(th),f)+np.outer(rh*np.sin(th),n),.0170*(1-t**1.8)**.7+.0062))
    return out
CURLS=_curls()
def curl(P,c,R):
    c=c+[0,0,CH]; d=np.full(P.shape[:-1],9,F); lo,hi=c.min(0)-.05,c.max(0)+.05; m=np.all((P>lo)&(P<hi),-1); Q=P[m]; e=np.full(len(Q),9,F)
    if not len(Q): return d
    for i in range(len(c)-1): e=np.minimum(e,cone(Q,c[i],c[i+1],R[i],R[i+1]))
    d[m]=e; return d
def hair(P):
    y=P[...,1]; cut=(ZMIN(np.clip(y,-.4,.4)).astype(F)+CH+.026-P[...,2])*.7
    d=smax(ell(P,(HC[0],HC[1],HC[2]+CH),(HR[0]-.004,HR[1]-.004,HR[2]-.004)),cut,.03)
    for c,r in CURLS: d=smin(d,curl(P,c,r),.0045)
    return d

# ---------------------------------------------------------------- hoodie
ARM=32.0; SH=(.248,.005,1.112); L1,L2=.215,.235                             # rest pose: arms 32 deg below horizontal
def armspace(P,side):
    """World -> arm frame of the +X arm (x along the arm, y = world y, z = back of the hand)."""
    Q=np.stack([P[...,0]*side,P[...,1],P[...,2]],-1)-V(*SH); a=np.radians(ARM); c,s=np.cos(a),np.sin(a)
    return np.stack([Q[...,0]*c-Q[...,2]*s,Q[...,1],Q[...,0]*s+Q[...,2]*c],-1).astype(F)
TORSO=Loft([(.618,.258,-.232,.198),(.630,.283,-.256,.216),(.668,.288,-.264,.221),(.694,.281,-.256,.215),(.706,.280,-.257,.215),(.728,.301,-.288,.241),(.772,.310,-.306,.254),(.83,.305,-.304,.250),(.90,.286,-.283,.233),(.98,.264,-.250,.213),(1.05,.247,-.215,.197),(1.12,.228,-.182,.180),(1.18,.197,-.153,.16),(1.22,.155,-.13,.145),(1.25,.10,-.09,.12)],2.3)
SLV=Pchip([-.12,-.05,.04,.12,.18,.25,.315,.352,.376,.388,.400,.428,.440],[.110,.122,.125,.123,.122,.127,.130,.123,.103,.090,.093,.092,.084])
def chevron(q):
    """signed distance along the sleeve to the black chevron (arm space): the point looks at the shoulder on the outside of the arm"""
    a=np.abs(q[...,1]); c=.140+1.02*a; under=np.clip(-q[...,2]/.12,0,1); return np.abs(q[...,0]-(c-.055*under*under))-.043
COLLAR=[(0,-.192,1.124),(.075,-.192,1.172),(.155,-.134,1.222),(.202,-.02,1.254),(.178,.085,1.276),(.098,.150,1.286),(0,.170,1.288)]
def hoodie(P):
    d=TORSO(P); Q=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1); d=smin(d,cone(Q,(.06,.01,1.15),(.21,.01,1.112),.11,.112),.06)
    q=armspace(np.stack([Q[...,0],P[...,1],P[...,2]],-1),1); x=q[...,0]; rr=np.hypot(q[...,1],q[...,2]*1.02)
    s=np.maximum((rr-SLV(np.clip(x,-.12,.44)).astype(F))*.92,np.maximum(-.10-x,x-.438)); s=smax(s,-np.maximum(rr-.076,.412-x),.006); k=.070*np.clip(1-(x-.02)/.16,.10,1)+.004
    d=smin(d,s,k)
    for a,b,r in (((.205,-.205,1.045),(.150,-.258,.945),.011),((.214,-.185,1.00),(.214,-.232,.90),.010),((.215,.17,1.03),(.170,.215,.93),.012),((.05,-.315,.795),(.17,-.292,.752),.008),((-.16,-.285,.80),(-.05,-.315,.755),.008)): d=smax(d,-cone(Q if a[0]>=.2 else P,a,b,r,.002),.030)   # folds
    C=spline(COLLAR,6); r=np.interp(np.linspace(0,1,len(C)),[0,.2,.5,.8,1],[.036,.043,.052,.055,.057]); e=np.full(d.shape,9,F)
    for i in range(len(C)-1): e=np.minimum(e,cone(Q,C[i],C[i+1],r[i],r[i+1]))
    # second, lower fold of the hood that runs over the shoulders
    D=spline([(.080,-.140,1.10),(.140,-.170,1.135),(.205,-.115,1.170),(.246,.0,1.185),(.225,.12,1.175),(.13,.21,1.13),(0,.245,1.095)],6); g=np.interp(np.linspace(0,1,len(D)),[0,.25,.6,1],[.014,.032,.044,.055]); f=np.full(d.shape,9,F)
    for i in range(len(D)-1): f=np.minimum(f,cone(Q,D[i],D[i+1],g[i],g[i+1]))
    bag=ell(P,(0,.186,1.172),(.262,.116,.126),rot('x',8)); bag=smin(bag,ell(P,(0,.226,1.080),(.172,.094,.108)),.05); bag=smax(bag,-ell(P,(0,.214,1.312),(.165,.040,.055)),.03)
    e=smin(e,smin(bag,f,.030),.009); d=smin(d,e,.007)
    neck=ell(P,(0,-.005,1.30),(.146,.135,.17)); front=np.maximum(np.abs(P[...,0])*.95+(1.150-P[...,2])*.9,P[...,1]+.02)*.7
    return smax(smax(d,-neck,.015),-np.maximum(front,neck-.045),.012)

# ---------------------------------------------------------------- joggers
LEG=Loft([(.166,.084,-.070,.106,.170),(.178,.100,-.088,.122,.170),(.206,.106,-.098,.130,.170),(.221,.099,-.094,.122,.170),(.242,.126,-.140,.152,.173),(.268,.132,-.156,.162,.174),(.292,.121,-.148,.152,.172),(.318,.134,-.170,.168,.171),(.37,.149,-.194,.184,.169),(.43,.154,-.206,.192,.167),(.50,.150,-.208,.194,.162),(.56,.139,-.204,.180,.152),(.60,.122,-.194,.165,.146),(.66,.112,-.18,.150,.140)],2.25)
HIP=Loft([(.462,.18,-.17,.15),(.495,.268,-.218,.192),(.54,.284,-.224,.194),(.59,.268,-.214,.180),(.66,.250,-.20,.165)],2.4)
def trousers(P):
    d=smin(LEG(P,1),LEG(P,-1),.010); d=smin(d,HIP(P),.035); Q=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1)
    for a,b,r in (((.04,-.245,.475),(.14,-.250,.420),.014),((.045,-.228,.385),(.13,-.232,.350),.012),((.30,-.12,.345),(.20,-.205,.322),.013),((.34,.0,.42),(.28,-.15,.39),.013),((.08,.225,.47),(.20,.222,.43),.014),((.09,.205,.36),(.20,.195,.34),.012)): d=smax(d,-cone(Q,a,b,r,.004),.050)
    return d

# ---------------------------------------------------------------- hands (arm frame, wrist at x=L1+L2)
WR=L1+L2
FING={'index':((.112,-.069,.004),-9,.100,.0258),'middle':((.124,-.024,.007),-2,.110,.0265),'ring':((.120,.022,.006),5,.101,.0255),'pinky':((.104,.064,.002),14,.083,.0230)}
THUMB=[(.030,-.052,-.006),(.078,-.112,-.010),(.128,-.138,-.008)]
def fj(n):
    b,a,l,r=FING[n]; a=np.radians(a); d=np.array([np.cos(a),np.sin(a),0]); b=np.array(b); return [b,b+d*l*.48+[0,0,.003],b+d*(l-r)+[0,0,-.006]],r
def hand(q):
    h=q-V(WR,0,0); d=sup(h,(.060,0,0),(.080,.088,.041),2.7)
    d=smin(d,cone(h,(-.09,0,0),(-.01,0,0),.070,.071),.03)
    for n in FING: (a,b,c),r=fj(n); f=smin(cone(h,a,b,r*1.04,r),cone(h,b,c,r,r*.93),.006); d=smin(d,f,.010)
    t=smin(cone(h,THUMB[0],THUMB[1],.036,.029),cone(h,THUMB[1],THUMB[2],.029,.0265),.01); d=smin(d,t,.020)
    d=smin(d,ell(h,(.045,-.040,-.022),(.045,.036,.026)),.02); d=smax(d,-ell(h,(.075,.012,-.052),(.045,.040,.017)),.02)   # palm pad and hollow
    return np.maximum(d,-.082-h[...,0])

# ---------------------------------------------------------------- sneakers (his left foot)
FX=.180
def footspace(P):
    a=np.radians(9); q=P-V(FX,0,0); c,s=np.cos(a),np.sin(a); return np.stack([q[...,0]*c+q[...,1]*s,-q[...,0]*s+q[...,1]*c,q[...,2]],-1)
def sole2(q,o=0):
    y=q[...,1]; w=np.interp(y,[-.24,-.17,-.09,.0,.09,.17],[.112,.128,.127,.114,.110,.104]); yc=np.clip(y,-.238+.11,.178-.10); return np.hypot(q[...,0]/w*.112,(y-yc)*np.where(y<yc,1.02,1.12))-.112-o
def sneaker(P):
    q=footspace(P); z=q[...,2]; A=np.stack([np.abs(q[...,0]),q[...,1],z],-1)
    so=smax(sole2(q),np.maximum(z-.060,-z),.016); so=smax(so,-(np.hypot(sole2(q),z-.060)-.004)*1.0,.004)
    u=ell(q,(0,-.120,.070),(.112,.112,.072)); u=smin(u,ell(q,(0,.060,.095),(.100,.106,.105)),.05); u=smin(u,cone(q,(0,-.090,.088),(0,.045,.150),.074,.084),.045)   # toe box, heel, instep
    u=smax(u,sole2(q,-.008),.012); u=smax(u,z-.205-.18*np.maximum(0,q[...,1]-.02),.016); u=smax(u,-ell(q,(0,.052,.215),(.070,.078,.050)),.012)                       # collar with opening
    to=sup(np.einsum('...i,ij->...j',q-V(0,-.068,.176),rot('x',-40)),(0,0,0),(.052,.062,.018),3.2); u=smin(u,to,.010)                                              # tongue
    for y0,z0,w,r in ((-.138,.136,.070,.0115),(-.103,.160,.074,.0115)):                                                                                       # lace bars
        u=smin(u,np.minimum(cone(A,(0,y0,z0),(w*.62,y0+.004,z0-.012),r,r),cone(A,(w*.62,y0+.004,z0-.012),(w,y0+.016,z0-.040),r,r*.8)),.004)
    return smin(so,u,.005)

PARTS={ # name: (function, low corner, high corner, voxel)
 'head':(head,(-.30,-.35,CH-.10),(.30,.30,CH+.56),.0052),'hair':(hair,(-.36,-.38,CH+.16),(.36,.36,CH+.70),.0040),
 'hoodie':(hoodie,(-.69,-.38,.59),(.69,.37,1.38),.0060),'trousers':(trousers,(-.37,-.26,.13),(.37,.25,.68),.0060),
 'hand':(hand,(WR-.10,-.20,-.13),(WR+.27,.13,.13),.0036),'sneaker':(sneaker,(.02,-.29,-.02),(.35,.24,.25),.0042)}
def sculpt(n):
    f,lo,hi,h=PARTS[n]; t=time.time(); ax=[np.arange(l,u+h,h,dtype=F) for l,u in zip(lo,hi)]; G=np.empty([len(a) for a in ax],F)
    X,Y=np.meshgrid(ax[0],ax[1],indexing='ij')
    for k in range(0,len(ax[2]),24):
        z=ax[2][k:k+24]; P=np.stack([np.repeat(X[...,None],len(z),2),np.repeat(Y[...,None],len(z),2),np.broadcast_to(z,X.shape+(len(z),))],-1).astype(F); G[:,:,k:k+24]=f(P)
    np.savez(os.path.join(HERE,'build',f'sdf_{n}.npz'),G=G,lo=np.array(lo,F),h=F(h))
    v,t3,_,_=marching_cubes(G,0,spacing=(h,)*3); v+=np.array(lo); print(f'{n:9s} grid {G.shape} -> {len(t3)} tris {time.time()-t:.1f}s',flush=True); return n,v.astype(F),t3[:,::-1].astype(np.int32)
if __name__=='__main__':
    which=sys.argv[1:] or list(PARTS); out={}; path=os.path.join(HERE,'build','parts.npz')
    if sys.argv[1:] and os.path.exists(path): out=dict(np.load(path))
    with ThreadPoolExecutor(5) as ex:
        for n,v,t in ex.map(sculpt,which): out[n+'_v'],out[n+'_t']=v,t
    np.savez(path,**out)

"""Salem, step 1: sculpts every body part as a distance field and writes the raw surfaces to build/parts.npz.
Units are metres, he looks along -Y, +X is his left. Measurements come from reference/salem_reference.webp (1.80 m tall)."""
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
HEAD=Loft([(0,.050,-.215,-.05),(.012,.105,-.250,.0),(.035,.152,-.273,.05),(.07,.186,-.284,.10),(.11,.200,-.281,.15),(.16,.206,-.264,.195),(.22,.207,-.251,.225),(.30,.205,-.248,.243),(.38,.196,-.238,.240),(.44,.175,-.205,.22),(.49,.13,-.15,.165),(.53,.05,-.06,.07)],2.45,CH)
def head(P):
    d=HEAD(P); Q=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1)
    d=smin(d,ell(Q,(.105,-.182,CH+.135),(.070,.070,.06)),.06)                                                    # cheeks
    d=smin(d,ell(P,(0,-.262,CH+.186),(.044,.046,.040)),.040)                                                     # nose
    e=ell(Q,(.226,.036,CH+.182),(.046,.058,.075),rot('z',18)); e=smax(e,-ell(Q,(.268,.010,CH+.190),(.024,.034,.046),rot('z',18)),.018); d=smin(d,e,.012)
    return smin(d,cone(P,(0,.0,CH-.10),(0,.015,CH+.06),.108,.105),.02)
HAIRB=Loft([(.040,.125,.05,.185),(.10,.178,-.12,.216),(.18,.224,-.2,.236),(.26,.244,-.255,.255),(.34,.256,-.268,.270),(.42,.254,-.280,.268),(.48,.228,-.262,.242),(.53,.170,-.21,.19),(.565,.08,-.11,.09)],2.3,CH)
ZMIN=Pchip([-.40,-.20,-.125,-.09,-.07,-.045,.0,.05,.088,.16,.40],[.418,.420,.405,.365,.27,.205,.175,.125,.075,.058,.050])
LOCKS=[ # points (x, y, height above chin), radius
 ([(.16,-.17,.46),(.08,-.235,.545),(-.03,-.255,.575),(-.125,-.255,.602)],.054),([(.06,-.245,.46),(-.04,-.275,.50),(-.13,-.272,.515),(-.205,-.255,.558)],.047),
 ([(-.05,-.262,.428),(-.14,-.262,.45),(-.215,-.232,.455),(-.268,-.212,.488)],.041),([(-.15,-.20,.42),(-.225,-.165,.425),(-.268,-.13,.395),(-.272,-.135,.330)],.039),
 ([(.15,-.225,.455),(.07,-.272,.437),(-.01,-.290,.417),(-.070,-.296,.432)],.036),([(.20,-.05,.51),(.13,-.10,.585),(.06,-.13,.605),(-.010,-.15,.632)],.046),
 ([(.08,-.12,.565),(.16,-.13,.56),(.215,-.12,.52),(.224,-.13,.462)],.047),([(.16,-.17,.47),(.225,-.12,.465),(.268,-.08,.44),(.280,-.07,.390)],.042),
 ([(.19,-.11,.41),(.25,-.06,.40),(.282,-.02,.37),(.268,.0,.310)],.039),([(.08,-.25,.45),(.14,-.238,.44),(.19,-.200,.41),(.206,-.170,.355)],.032),
 ([(-.05,.02,.545),(-.02,-.06,.585),(-.06,-.13,.595),(-.105,-.17,.618)],.046),([(-.11,-.0,.52),(-.165,-.07,.535),(-.205,-.13,.520),(-.246,-.165,.518)],.043),
 ([(-.20,.05,.44),(-.25,-.02,.45),(-.275,-.07,.435),(-.287,-.09,.392)],.041),([(.02,.10,.53),(.06,.03,.585),(.05,-.04,.605),(.015,-.08,.626)],.047),
 ([(.12,.07,.53),(.17,.02,.55),(.205,-.03,.53),(.235,-.06,.485)],.043),([(.17,.13,.46),(.23,.07,.465),(.265,.03,.44),(.284,.01,.388)],.041),
 ([(-.06,.08,.55),(-.07,.15,.53),(-.09,.215,.48),(-.10,.268,.412)],.050),([(.06,.10,.545),(.07,.17,.52),(.075,.23,.465),(.085,.274,.392)],.050),
 ([(.0,.17,.51),(.0,.225,.465),(-.01,.268,.41),(-.02,.294,.335)],.047),([(-.15,.10,.49),(-.185,.155,.46),(-.205,.195,.41),(-.215,.222,.340)],.044),
 ([(.16,.13,.48),(.19,.175,.45),(.205,.20,.40),(.212,.225,.332)],.044),([(-.21,.06,.41),(-.25,.09,.39),(-.262,.11,.35),(-.255,.135,.285)],.037),([(.21,.08,.41),(.25,.10,.39),(.262,.115,.35),(.255,.135,.285)],.037)]
def spline(pts,n):
    P=np.array(pts,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]
        for t in np.arange(n)/n: out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(P[-2]); return np.array(out)
def lock(P,pts,r):
    c=spline(pts,9); c[:,2]+=CH; n=len(c); t=np.linspace(0,1,n); R=r*np.minimum(1,.6+1.3*t)*np.maximum(0,1-t**2.4)**.75+.0035; d=np.full(P.shape[:-1],9,F)
    lo,hi=c.min(0)-r-.05,c.max(0)+r+.05; m=np.all((P>lo)&(P<hi),-1); Q=P[m]; e=np.full(len(Q),9,F)
    for i in range(n-1): e=np.minimum(e,cone(Q,c[i],c[i+1],R[i],R[i+1]))
    d[m]=e; return d
def hair(P):
    y=P[...,1]; cut=(ZMIN(np.clip(y,-.4,.4)).astype(F)+CH-P[...,2])*.55
    d=smax(HAIRB(P),cut,.035)
    for p,r in LOCKS: d=smin(d,lock(P,p,r),.013)
    return d

# ---------------------------------------------------------------- hoodie
ARM=32.0; SH=(.248,.005,1.112); L1,L2=.215,.235                             # rest pose: arms 32 deg below horizontal
def armspace(P,side):
    """World -> arm frame of the +X arm (x along the arm, y = world y, z = back of the hand)."""
    Q=np.stack([P[...,0]*side,P[...,1],P[...,2]],-1)-V(*SH); a=np.radians(ARM); c,s=np.cos(a),np.sin(a)
    return np.stack([Q[...,0]*c-Q[...,2]*s,Q[...,1],Q[...,0]*s+Q[...,2]*c],-1).astype(F)
TORSO=Loft([(.560,.312,-.280,.230),(.572,.336,-.302,.248),(.615,.342,-.308,.252),(.648,.337,-.302,.249),(.660,.336,-.306,.250),(.684,.354,-.337,.280),(.725,.360,-.356,.293),(.785,.354,-.357,.289),(.86,.328,-.326,.262),(.95,.298,-.274,.226),(1.04,.274,-.228,.20),(1.12,.244,-.188,.18),(1.18,.200,-.155,.16),(1.22,.155,-.13,.145),(1.25,.10,-.09,.12)],2.3)
SLV=Pchip([-.12,-.05,.04,.10,.132,.160,.188,.203,.219,.247,.268,.280],[.115,.128,.128,.124,.122,.134,.132,.121,.136,.141,.134,.118])
def poly2(x,z,pts):
    p=np.array(pts,float); d=np.full(x.shape,1e9); s=np.ones(x.shape)
    for i in range(len(p)):
        a,b=p[i],p[i-1]; e=b-a; wx,wz=x-a[0],z-a[1]; t=np.clip((wx*e[0]+wz*e[1])/(e@e),0,1); d=np.minimum(d,(wx-e[0]*t)**2+(wz-e[1]*t)**2)
        c=np.stack([z>=a[1],z<b[1],e[0]*wz>e[1]*wx]); s=np.where(c.all(0)|(~c).all(0),-s,s)
    return (s*np.sqrt(d)).astype(F)
POCKET=[(-.172,.812),(.172,.812),(.236,.722),(.246,.664),(-.246,.664),(-.236,.722)]
COLLAR=[(0,-.180,1.158),(.075,-.176,1.196),(.150,-.120,1.232),(.190,-.02,1.258),(.172,.085,1.276),(.095,.150,1.286),(0,.170,1.288)]
def hoodie(P):
    d=TORSO(P); Q=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1); d=smin(d,cone(Q,(.06,.01,1.15),(.21,.01,1.115),.11,.115),.06)
    pp=poly2(P[...,0],P[...,2],POCKET); d=np.where(P[...,1]<-.05,d+.0045*np.exp(-(pp/.007)**2),d); pk=smax(d-.019,pp*.85,.016); pk=np.maximum(pk,P[...,1]+.05); d=smin(d,pk,.004)
    q=armspace(np.stack([Q[...,0],P[...,1],P[...,2]],-1),1); x=q[...,0]; rr=np.hypot(q[...,1],q[...,2]*1.02)
    s=np.maximum((rr-SLV(np.clip(x,-.12,.28)).astype(F))*.95,np.maximum(-.10-x,x-.277)); s=smax(s,-np.maximum(rr-.113,.258-x),.008); k=.075*np.clip(1-(x-.02)/.16,.12,1)+.004
    d=smin(d,s,k)
    for a,b,r in (((.205,-.215,1.045),(.165,-.262,.955),.012),((.222,-.19,1.00),(.222,-.235,.90),.011),((.215,.19,1.03),(.175,.225,.93),.012),((.10,-.33,.655),(.20,-.30,.668),.007)): d=smax(d,-cone(Q,a,b,r,.002),.030)   # folds
    # collar and hood
    C=spline(COLLAR,6); C=np.vstack([C*[-1,1,1],C[::-1]]) if False else C; r=np.interp(np.linspace(0,1,len(C)),[0,.2,.5,.8,1],[.024,.034,.047,.052,.054]); e=np.full(d.shape,9,F)
    for i in range(len(C)-1): e=np.minimum(e,cone(Q,C[i],C[i+1],r[i],r[i+1]))
    bag=ell(P,(0,.180,1.165),(.262,.092,.135),rot('x',8)); bag=smin(bag,ell(P,(0,.205,1.070),(.165,.080,.118)),.05); bag=smax(bag,-ell(P,(0,.214,1.312),(.165,.040,.055)),.03)
    e=smin(e,bag,.022); d=smin(d,e,.014)
    neck=ell(P,(0,-.005,1.30),(.146,.135,.17)); front=np.maximum(np.abs(P[...,0])*.95+(1.166-P[...,2])*.9,P[...,1]+.02)*.7
    return smax(smax(d,-neck,.015),-np.maximum(front,neck-.045),.012)

# ---------------------------------------------------------------- trousers
LEG=Loft([(.112,.100,-.105,.122,.157),(.128,.120,-.134,.148,.157),(.168,.125,-.146,.156,.157),(.196,.113,-.136,.146,.158),(.225,.136,-.174,.172,.161),(.30,.152,-.208,.192,.164),(.40,.162,-.238,.208,.169),(.50,.160,-.250,.212,.166),(.555,.150,-.240,.196,.156),(.62,.140,-.230,.186,.150)],2.25)
HIP=Loft([(.455,.20,-.20,.17),(.49,.296,-.246,.208),(.54,.310,-.252,.206),(.565,.300,-.244,.196),(.62,.285,-.235,.186)],2.4)
def trousers(P):
    d=np.minimum(LEG(P,1),LEG(P,-1)); d=smin(LEG(P,1),LEG(P,-1),.010); d=smin(d,HIP(P),.035); Q=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1)
    for a,b,r in (((.03,-.262,.47),(.10,-.268,.43),.007),((.04,-.25,.40),(.11,-.245,.365),.006),((.26,-.13,.245),(.18,-.20,.232),.008)): d=smax(d,-cone(Q,a,b,r,.002),.028)
    return d

# ---------------------------------------------------------------- hands (arm frame, wrist at x=L1+L2)
WR=L1+L2
FING={'index':((.112,-.069,.004),-9,.100,.0258),'middle':((.124,-.024,.007),-2,.110,.0265),'ring':((.120,.022,.006),5,.101,.0255),'pinky':((.104,.064,.002),14,.083,.0230)}
THUMB=[(.030,-.052,-.006),(.078,-.112,-.010),(.128,-.138,-.008)]
def fj(n):
    b,a,l,r=FING[n]; a=np.radians(a); d=np.array([np.cos(a),np.sin(a),0]); b=np.array(b); return [b,b+d*l*.48+[0,0,.003],b+d*(l-r)+[0,0,-.006]],r
def hand(q):
    h=q-V(WR,0,0); d=sup(h,(.062,0,0),(.082,.090,.040),2.7)
    d=smin(d,cone(h,(-.26,0,0),(-.01,0,0),.100,.079),.035)
    for n in FING: (a,b,c),r=fj(n); f=smin(cone(h,a,b,r*1.04,r),cone(h,b,c,r,r*.93),.006); d=smin(d,f,.012)
    t=smin(cone(h,THUMB[0],THUMB[1],.036,.030),cone(h,THUMB[1],THUMB[2],.030,.026),.01); d=smin(d,t,.022)
    d=smin(d,ell(h,(.045,-.040,-.022),(.045,.036,.026)),.02); d=smax(d,-ell(h,(.075,.012,-.052),(.045,.040,.017)),.02)   # palm pad and hollow
    return np.maximum(d,-.222-h[...,0])

# ---------------------------------------------------------------- feet and sandals (his left foot)
FX=.166
def footspace(P):
    a=np.radians(7); q=P-V(FX,0,0); c,s=np.cos(a),np.sin(a); return np.stack([q[...,0]*c+q[...,1]*s,-q[...,0]*s+q[...,1]*c,q[...,2]],-1)
def sole2(q,o=0):
    y=q[...,1]; w=np.interp(y,[-.27,-.20,-.12,-.02,.08,.17],[.112,.126,.126,.110,.108,.100]); yc=np.clip(y,-.268+.10,.165-.095); return np.hypot(q[...,0]/w*.112,(y-yc)*np.where(y<yc,1.12,1.18))-.112-o
def foot(P):
    q=footspace(P); d=ell(q,(0,.055,.105),(.092,.105,.075)); d=smin(d,cone(q,(0,.05,.10),(0,-.12,.082),.088,.062),.04); d=smin(d,cone(q,(-.045,-.10,.085),(.045,-.10,.080),.046,.040),.03); d=smin(d,cone(P,(.157,.005,.10),(.157,.01,.24),.088,.092),.03)
    for x,y,r in ((-.072,-.196,.0385),(-.018,-.206,.0310),(.029,-.196,.0290),(.068,-.178,.0270),(.100,-.152,.0245)): d=smin(d,cone(q,(x*.86,y+.075,.076),(x,y,.058+r*.62),r*.95,r),.008)
    return smax(d,.050-q[...,2],.006)
def sandal(P):
    q=footspace(P); s2=sole2(q); z=q[...,2]; so=smax(s2,np.maximum(z-.062,.0-z),.016); so=smax(so,-np.maximum(np.maximum(sole2(q,-.016),.053-z),-1),.008)
    f=foot(P); y=q[...,1]; st=smax(f-.019,np.maximum(y+.012+(z-.10)*.25,-.158-y-(z-.10)*.55),.014); st=smax(st,.03-z,.01); st=np.maximum(st,-(f-.002)); return smin(so,st,.006)

PARTS={ # name: (function, low corner, high corner, voxel)
 'head':(head,(-.30,-.35,CH-.10),(.30,.30,CH+.56),.0052),'hair':(hair,(-.34,-.36,CH+.02),(.34,.34,CH+.67),.0044),
 'hoodie':(hoodie,(-.62,-.40,.53),(.62,.36,1.38),.0060),'trousers':(trousers,(-.38,-.31,.09),(.38,.27,.64),.0060),
 'hand':(hand,(L1-.03,-.20,-.13),(WR+.27,.13,.13),.0036),'foot':(foot,(.02,-.27,.03),(.31,.20,.25),.0044),'sandal':(sandal,(.01,-.30,-.02),(.32,.21,.20),.0042)}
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

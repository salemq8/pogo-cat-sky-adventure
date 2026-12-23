"""Dhari (NPC_DHARI), step 1: sculpts every body part as a distance field and writes the raw surfaces to build/parts.npz.
Units are metres, he looks along -Y, +X is his left. Measurements come from reference/dhari_reference.png (1.80 m tall)."""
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
    d=smin(d,ell(P,(0,-.262,CH+.186),(.040,.046,.028)),.034)                                                      # broad button nose
    d=smin(d,ell(P,(0,-.262,CH+.128),(.052,.026,.022)),.03)                                                      # lips
    ex,ey,eh=EAR; e=ell(Q,(ex+.004,ey,CH+eh),(.046,.057,.071),rot('z',18)); e=smax(e,-ell(Q,(ex+.046,ey-.026,CH+eh+.008),(.024,.034,.044),rot('z',18)),.018); d=smin(d,e,.012)
    return smin(d,cone(P,(0,.0,CH-.10),(0,.015,CH+.06),.104,.102),.02)
# hair: a cap covered with thick wavy locks that run away from the crown and end in a loose hook. Below ZMIN the sides are faded short (painted).
HC=(0,-.008,.385); HR=(.250,.256,.206)
ZMIN=Pchip([-.40,-.22,-.12,-.03,.04,.10,.16,.22,.40],[.428,.420,.405,.372,.345,.305,.262,.232,.225])
def spline(pts,n):
    P=np.array(pts,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]
        for t in np.arange(n)/n: out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(P[-2]); return np.array(out)
def _curls():
    """-> list of (points, radii) in head space (height above the chin)"""
    r=np.random.default_rng(4); out=[]; N=165; g=np.pi*(3-5**.5); C=np.array(HC); R=np.array(HR); crown=np.array([.10,.32,1.]); crown/=np.linalg.norm(crown); front=np.array([0,-1,.0])
    for i in range(N):
        z=1-2*(i+.5)/N; a=i*g; d=np.array([np.cos(a)*np.sqrt(1-z*z),np.sin(a)*np.sqrt(1-z*z),z]); p=C+d*R; b=float(ZMIN(np.clip(p[1],-.4,.4)))
        if p[2]<b+.030: continue
        u=d-crown; u+=.55*front*max(0,z)+.35*np.array([np.sign(d[0]+.02),0,0])*max(0,-d[1]); u-=d*(u@d); u/=np.linalg.norm(u)+1e-9; s=1 if r.random()<.5 else -1; big=r.uniform(.85,1.20); n=20; L=.215*big; ds=L/n/.25; q=d.copy(); h=u*np.cos(o:=r.uniform(-.55,.55))+np.cross(d,u)*np.sin(o); pts=[]; ph=r.uniform(0,6.28); hook=r.random()<.55 and z>-.2; tip=(.070 if hook else .022)*r.uniform(.8,1.2)
        for k in range(n+1):
            t=k/n; lift=-.012+.030*np.sin(np.pi*min(1,t*1.15))**.8*big+tip*max(0,(t-.55)/.45)**1.6; w=C+q*R; nn=q/R; nn/=np.linalg.norm(nn); lo=float(ZMIN(np.clip(w[1],-.4,.4)))+.004; w=w+nn*lift; w[2]=max(w[2],lo+.012*np.sin(k)); pts.append(w)
            bend=s*(5.5*np.cos(2*np.pi*t*.85+ph*.25)+(26*max(0,(t-.62)/.38)))*L/n; ax=np.cross(q,h); h2=h*np.cos(bend)+ax*np.sin(bend); q=q+h2*ds; q/=np.linalg.norm(q); h=h2-q*(h2@q); h/=np.linalg.norm(h)
        t=np.linspace(0,1,n+1); out.append((np.array(pts),0.0300*big*np.minimum(1,.55+1.9*t)*np.maximum(0,1-t**1.9)**.85+.0040))
    # loose hooks that leave the outline, like the drawing
    M=46; k=0
    for i in range(M):
        z=1-1.45*(i+.5)/M; a=i*g+.6; d=np.array([np.cos(a)*np.sqrt(1-z*z),np.sin(a)*np.sqrt(1-z*z),z]); p=C+d*(R+.016); b=float(ZMIN(np.clip(p[1],-.4,.4)))
        if p[2]<b+.045 or (p[1]<-.12 and p[2]<.50 and abs(p[0])<.13): continue
        n=d/R; n/=np.linalg.norm(n); up=np.array([0,0,1.]); f=np.cross(n,up) if abs(n[2])<.9 else np.array([1.,0,0]); f/=np.linalg.norm(f); w=np.cross(f,n); q=r.uniform(-.9,.9); f=f*np.cos(q)+w*np.sin(q); f*=1 if r.random()<.5 else -1
        t=np.linspace(0,1,16); th=np.radians(-95+(250*t)); rh=.033*r.uniform(.85,1.35)*(1-.42*t); m=p+n*.026; out.append((m+np.outer(rh*np.cos(th),f)+np.outer(rh*np.sin(th)+.012*t,n),.0200*r.uniform(.85,1.1)*(1-t**1.5)**.85+.0032))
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
    for c,r in CURLS: d=smin(d,curl(P,c,r),.0040)
    return d
# beard: a thick soft shell around the jaw, woolly below, with a jagged upper edge that climbs to the sideburns
BEARD=Loft([(-.106,.040,-.190,-.060),(-.097,.096,-.240,-.032),(-.078,.140,-.274,-.012),(-.046,.176,-.299,.004),(-.004,.201,-.310,.013),(.040,.212,-.312,.020),(.080,.213,-.308,.022),(.115,.2095,-.301,.022),(.155,.2035,-.295,.018),(.200,.1975,-.289,.014),(.27,.1940,-.28,.012),(.33,.1925,-.27,.010)],2.4,CH)
HUP=([0,8,15,22,29,37,48,58,66,72,78,86],[.046,.048,.056,.070,.084,.095,.113,.137,.168,.206,.250,.275])                   # height of the upper edge by angle from the front
def _h(i,s=0): x=np.sin(np.asarray(i,np.float64)*12.9898+s*78.233)*43758.5453; return (x-np.floor(x)).astype(F)
def tufts(a,w,s): i=np.floor(a/w); f=a/w-i; return (.30+.70*_h(i,s))*(1-np.abs(2*f-1))
def edge(P):
    """height of the beard's upper edge at this angle, with hair tips"""
    a=np.arctan2(np.abs(P[...,0]),-(P[...,1]+.02)); th=np.degrees(a); arc=a*.26+np.where(P[...,0]<0,7.,0); return np.interp(th,*HUP).astype(F)+tufts(arc,.0135,1)*.010-.012
def shell(P,o=0):
    """the beard grows out of the skin: paper thin at the upper edge, full thickness five centimetres below"""
    e=np.clip(edge(P)-(P[...,2]-CH),0,1); return smax(BEARD(P),head(P)-(.0035+.50*e+12*e*e),.012)+o
def _tufts():
    """hundreds of little woolly locks: (points, radii) in head space"""
    r=np.random.default_rng(9); out=[]; hs=np.linspace(-.13,.36,400); 
    def on(a,h,o):                                                                    # point on the shell at an angle, pushed out by o
        h=np.clip(h,-.103,.32); d=np.array([np.sin(a),-np.cos(a)]); lo,hi=.02,.40
        for _ in range(18):
            m=(lo+hi)/2; q=np.array([[d[0]*m,-.05+d[1]*m,h+CH]],F); lo,hi=(m,hi) if shell(q)[0]<0 else (lo,m)
        return np.array([d[0]*(lo+o),-.05+d[1]*(lo+o),h])
    N=430; g=.6180339887
    for i in range(N):
        a=((i*g)%1-.5)*2*1.75; h=-.094+.274*((i+.5)/N)**1.05+r.uniform(-.006,.006); top=float(np.interp(np.degrees(np.arctan2(abs(np.sin(a))*.26,np.cos(a)*.26+.03)),*HUP))
        if h>top-.012: continue
        L=r.uniform(.030,.046); sw=r.uniform(-.09,.09); t=np.linspace(0,1,6); low=np.clip((.09-h)/.16,0,1); w=.0095+.0060*low
        out.append((np.array([on(a+sw*x*x,h+.012-L*x,-.003+(.006+.012*low)*x**1.2) for x in t]),w*np.minimum(1,.7+1.2*t)*(1-t**1.8)**.7+.0022))
    for i in range(120):                                                              # hair tips along the upper edge
        a=(i+.5+r.uniform(-.3,.3))/120*2-1; a*=1.62; top=float(np.interp(np.degrees(np.arctan2(abs(np.sin(a))*.26,np.cos(a)*.26+.03)),*HUP)); L=r.uniform(.022,.044); sw=r.uniform(-.10,.10); t=np.linspace(0,1,5)
        out.append((np.array([on(a+sw*x,top-.020+L*x,.001-.004*x) for x in t]),.0074*(1-t**1.6)**.8+.0012))
    # curly fringe under the chin
    for i in range(34):
        a=(i+.5)/34*2-1; a*=1.35; q=on(a,-.095,-.012); k=r.uniform(.8,1.2); t=np.linspace(0,1,7); s_=1 if i%2 else -1; out.append((np.array([q+[s_*.010*np.sin(3*x)*k,0,-.022*x*k] for x in t]),.0125*(1-t**2)**.7+.002))
    return out
TUFTS=_tufts()
def beard(P):
    h=P[...,2]-CH; d=smax(shell(P,.003),(h-edge(P)+.002)*.62,.008)
    for c,r in TUFTS: d=smin(d,curl(P,c,r),.0030)
    back=(P[...,1]-np.interp(h,[-.09,.0,.06,.12,.17,.30],[.02,.022,.016,.004,-.004,-.012]).astype(F))*.9; return smax(d,back,.012)

# ---------------------------------------------------------------- T-shirt
ARM=32.0; SH=(.260,.005,1.106); L1,L2=.215,.235                             # rest pose: arms 32 deg below horizontal
def armspace(P,side):
    """World -> arm frame of the +X arm (x along the arm, y = world y, z = back of the hand)."""
    Q=np.stack([P[...,0]*side,P[...,1],P[...,2]],-1)-V(*SH); a=np.radians(ARM); c,s=np.cos(a),np.sin(a)
    return np.stack([Q[...,0]*c-Q[...,2]*s,Q[...,1],Q[...,0]*s+Q[...,2]*c],-1).astype(F)
TORSO=Loft([(.594,.284,-.262,.222),(.600,.302,-.280,.236),(.612,.309,-.287,.242),(.638,.309,-.288,.242),(.648,.306,-.286,.240),(.660,.314,-.298,.248),(.71,.323,-.312,.256),(.78,.321,-.314,.256),(.86,.308,-.300,.244),(.94,.293,-.274,.228),(1.02,.280,-.243,.212),(1.09,.262,-.208,.195),(1.14,.226,-.172,.178),(1.185,.172,-.140,.153),(1.215,.115,-.105,.130)],2.35)
SLV=Pchip([-.12,-.05,.04,.10,.16,.200,.212,.226,.240,.250],[.112,.126,.134,.137,.141,.144,.1415,.146,.144,.134]); SEND=.246
def collar(P):
    """distance to the ring of the crew neck: lower at the front, higher at the nape"""
    a=np.arctan2(P[...,0],-(P[...,1]+.002)); c=np.cos(a); z=1.180-.028*c; r=np.hypot(P[...,0]/.156,(P[...,1]+.002)/.140); return np.hypot((r-1)*.152,(P[...,2]-z)*.80)
def tee(P):
    d=TORSO(P); Q=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1); d=smin(d,cone(Q,(.06,.01,1.120),(.222,.008,1.090),.103,.114),.06)
    q=armspace(np.stack([Q[...,0],P[...,1],P[...,2]],-1),1); x=q[...,0]; rr=np.hypot(q[...,1],q[...,2]*1.02)
    s=np.maximum((rr-SLV(np.clip(x,-.12,.25)).astype(F))*.95,np.maximum(-.10-x,x-SEND)); s=smax(s,-np.maximum(rr-.122,.170-x),.007); k=.075*np.clip(1-(x-.02)/.16,.12,1)+.004
    d=smin(d,s,k)
    for a,b,r in (((.215,-.215,1.04),(.160,-.270,.930),.012),((.232,-.19,1.00),(.236,-.236,.88),.011),((.222,.19,1.03),(.175,.228,.92),.012),((.05,-.322,.735),(.20,-.300,.700),.009),((.24,-.235,.80),(.10,-.312,.745),.008)): d=smax(d,-cone(Q,a,b,r,.002),.032)   # folds
    d=smin(d,collar(P)-.0215,.010); neck=np.maximum(ell(P,(0,.0,1.30),(.137,.121,.19)),1.12-P[...,2]); return smax(d,-neck,.010)

# ---------------------------------------------------------------- joggers
LEG=Loft([(.166,.084,-.070,.106,.170),(.178,.100,-.088,.122,.170),(.206,.106,-.098,.130,.170),(.221,.099,-.094,.122,.170),(.242,.126,-.140,.152,.173),(.268,.132,-.156,.162,.174),(.292,.128,-.156,.160,.172),(.318,.142,-.178,.176,.172),(.37,.156,-.202,.192,.170),(.43,.160,-.214,.200,.168),(.50,.155,-.214,.200,.163),(.56,.142,-.206,.184,.152),(.60,.122,-.194,.165,.146),(.66,.112,-.18,.150,.140)],2.25)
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
    d=smin(d,smin(cone(h,(-.36,0,0),(-.235,0,.0),.102,.098),smin(cone(h,(-.235,0,0),(-.14,0,0),.098,.097),cone(h,(-.14,0,0),(-.01,0,0),.097,.074),.02),.02),.03)
    for n in FING: (a,b,c),r=fj(n); f=smin(cone(h,a,b,r*1.04,r),cone(h,b,c,r,r*.93),.006); d=smin(d,f,.010)
    t=smin(cone(h,THUMB[0],THUMB[1],.036,.029),cone(h,THUMB[1],THUMB[2],.029,.0265),.01); d=smin(d,t,.020)
    d=smin(d,ell(h,(.045,-.040,-.022),(.045,.036,.026)),.02); d=smax(d,-ell(h,(.075,.012,-.052),(.045,.040,.017)),.02)   # palm pad and hollow
    return np.maximum(d,-.372-h[...,0])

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
 'head':(head,(-.30,-.35,CH-.10),(.30,.30,CH+.56),.0052),'hair':(hair,(-.38,-.40,CH+.16),(.38,.38,CH+.72),.0040),'beard':(beard,(-.26,-.36,CH-.13),(.26,.07,CH+.33),.0036),
 'tee':(tee,(-.54,-.36,.57),(.54,.30,1.30),.0060),'trousers':(trousers,(-.38,-.27,.13),(.38,.26,.68),.0060),
 'hand':(hand,(WR-.38,-.20,-.13),(WR+.27,.13,.13),.0038),'sneaker':(sneaker,(.02,-.29,-.02),(.35,.24,.25),.0042)}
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

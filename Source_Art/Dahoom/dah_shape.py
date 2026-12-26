"""Dahoom (NPC_DAHOOM), step 1: sculpts head, sweater, joggers, hand and shoe as distance fields -> build/parts.npz.
Metres, he looks along -Y, +X is his LEFT, soles at z=0. Everything is measured in pixels of ref/Dahoom/Turnaround (1 px = 3.8 mm):
z = (497.5-v)*S; front view x = (u-174.3)*S; right side view (090) y = (166-u)*S. Smile.png is finer: 1 px = 2.0267 mm.
ARMDEG in the environment turns the resting arms (only to compare the clay with the drawings: 80 = neutral pose, 0 = T-pose)."""
import numpy as np, os, sys, time, math
from scipy.interpolate import PchipInterpolator as Pchip
from skimage.measure import marching_cubes
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','Human')); import hand as HA; import dah_hand as DH; import dah_crown as CR
F=np.float32; S=.0038; V0=497.5; CH=1.102                                      # chin height
zv=lambda v:(V0-np.asarray(v,float))*S; hv=lambda v:zv(v)-CH; xf=lambda u:(np.asarray(u,float)-174.3)*S; ys=lambda u:(166-np.asarray(u,float))*S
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
def spline(pts,n):
    P=np.array(pts,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]
        for t in np.arange(n)/n: out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(P[-2]); return np.array(out)
class Loft:
    """Stack of super-ellipses: rows of (z, half width, front y, back y[, centre x])."""
    def __init__(s,rows,n=2.35,z0=0):
        a=np.array(rows,float); s.z=a[:,0]+z0; s.f=[Pchip(s.z,a[:,i]) for i in range(1,a.shape[1])]; s.n=n
    def __call__(s,P,side=1):
        z=np.clip(P[...,2],s.z[0],s.z[-1]); a,yf,yb=(f(z).astype(F) for f in s.f[:3]); cx=s.f[3](z).astype(F)*side if len(s.f)>3 else 0
        x=np.abs(P[...,0]-cx); y=np.abs(P[...,1]-(yf+yb)/2); b=(yb-yf)/2; f=((x/a)**s.n+(y/b)**s.n)**(1/s.n); l=np.hypot(x,y)
        d=l-l/np.maximum(f,1e-4); d=np.where(l<1e-4,-np.minimum(a,b),d); return np.maximum(d*.85,np.abs(P[...,2]-z)+np.where(P[...,2]==z,-1,0))
ab=lambda P:np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1)

# ---------------------------------------------------------------- head: face block in front, skull with short hair behind
FACE=Loft([(0,.030,-.238,-.130),(.0095,.050,-.262,-.100),(.020,.079,-.280,-.060),(.030,.100,-.2885,-.020),(.0475,.1315,-.2975,.030),(.0635,.1560,-.3010,.060),(.080,.1738,-.3020,.080),(.0975,.1890,-.3025,.095),(.114,.1980,-.3025,.110),(.131,.2045,-.3020,.120),(.16,.2090,-.2995,.130),(.19,.2108,-.2950,.140),(.22,.2118,-.2880,.145),(.255,.2124,-.2790,.150),(.30,.2128,-.2745,.150),(.34,.2128,-.2755,.150),(.38,.2110,-.2770,.150),(.41,.2075,-.2745,.145),(.45,.1990,-.2600,.135),(.49,.1840,-.2320,.12),(.53,.1580,-.1880,.10),(.57,.1130,-.1200,.06),(.595,.0600,-.0500,.02)],2.6,CH)
SKULL=Loft([(.050,.116,-.10,.096),(.0665,.121,-.11,.116),(.085,.133,-.12,.140),(.1045,.148,-.13,.170),(.1235,.164,-.13,.197),(.1425,.179,-.13,.222),(.1620,.191,-.13,.245),(.1805,.200,-.13,.265),(.2000,.2085,-.13,.282),(.2185,.2155,-.13,.294),(.2565,.2235,-.13,.302),(.2945,.2285,-.13,.303),(.34,.2300,-.13,.300),(.40,.2270,-.13,.290),(.45,.2170,-.12,.272),(.50,.1960,-.10,.240),(.55,.1550,-.08,.190),(.59,.0980,-.05,.120),(.61,.0400,-.02,.06)],2.25,CH)
EAR=(.2325,-.0125,.2030); ER=rot('z',-23)@rot('y',9)          # flared 23 degrees to the front, the lobe tucked in towards the jaw (000, 180)
EGA,EGB,EGX,EGT,EGK,EGY=.0832,.0646,.0310,math.radians(26),.10,.935         # the drawn outline in 090 (earfit.py): an egg, long, short, half thickness, leaning back 26 degrees, wider on top; EGY: what the flare takes off its width
def egg(q): y,z=q[...,1]*EGY,q[...,2]; c,s=math.cos(EGT),math.sin(EGT); return np.stack([q[...,0],y*c-z*s,y*s+z*c],-1)                # x outwards, short axis, long axis
def earspace(Q): return (Q-V(EAR[0],EAR[1],CH+EAR[2]))@ER                         # x outwards through the ear, y to the back, z up
def skin(P):
    """head without ears, nose and hair"""
    return smin(FACE(P),SKULL(P),.030)
def earf(q):
    e=egg(q); w=1+EGK*np.clip(e[...,2]/EGA,-1.2,1.2); g=np.stack([e[...,0],e[...,1]/w,e[...,2]],-1); return smax(ell(g,(0,0,0),(EGX,EGB,EGA)),-ell(e,(.037,.002,.004),(.0235,.0440,.0600)),.022)       # soft bowl; the fold inside is painted like the drawing
def ear(P): return earf(earspace(ab(P)))
def earmesh(n=11):
    """the ear is a mesh of its own: a rounded cube blown up onto the form -> vertices (his left ear), quads, 0 outer side / 1 back"""
    g=np.linspace(-1,1,n+1); V={}; Q=[]; vs=[]
    def vid(p):
        k=tuple(np.round(p,6)); 
        if k not in V: V[k]=len(vs); vs.append(p)
        return V[k]
    for ax in range(3):
        for s in (1,-1):
            for i in range(n):
                for j in range(n):
                    c=[]
                    for a,b in ((g[i],g[j]),(g[i+1],g[j]),(g[i+1],g[j+1]),(g[i],g[j+1])): p=np.zeros(3); p[ax]=s; p[(ax+1)%3]=a; p[(ax+2)%3]=b; c.append(vid(p))
                    Q.append(c if s>0 else c[::-1])
    v=np.array(vs); x,y,z=v.T; v=np.stack([x*np.sqrt(1-y*y/2-z*z/2+y*y*z*z/3),y*np.sqrt(1-z*z/2-x*x/2+z*z*x*x/3),z*np.sqrt(1-x*x/2-y*y/2+x*x*y*y/3)],1); e0,e1,e2=v[:,0]*EGX,v[:,1]*EGB*(1+EGK*v[:,2]),v[:,2]*EGA; c_,s_=math.cos(EGT),math.sin(EGT); d=np.stack([e0,(e1*c_+e2*s_)/EGY,e2*c_-e1*s_],1); lo=np.zeros(len(d)); hi=np.full(len(d),1.35)
    for _ in range(40): m=(lo+hi)/2; f=earf((d*m[:,None]).astype(F)); lo=np.where(f<0,m,lo); hi=np.where(f<0,hi,m)
    q=d*lo[:,None]; Q=np.array(Q); return q@ER.T+[EAR[0],EAR[1],CH+EAR[2]],Q,q
def head(P):
    Q=ab(P); d0=skin(P)
    d=smin(d0,ell(Q,(.106,-.180,CH+.166),(.076,.080,.062)),.050)                                                 # full cheeks beside the smile
    d=smin(d,ell(P,(0,-.262,CH+.138),(.112,.050,.052)),.030)                                                     # the muzzle under the moustache
    d=smin(d,ell(P,(0,-.280,CH+.038),(.060,.030,.034)),.030)                                                     # chin
    d=smax(d,-ell(P,(0,-.330,CH+.087),(.070,.022,.011)),.020)                                                    # dip between lip and chin
    d=smin(d,ell(P,(0,-.2905,CH+.2235),(.0365,.0385,.0270)),.022)                                                # nose: ball, bridge and wings
    d=smin(d,cone(P,(0,-.262,CH+.300),(0,-.286,CH+.236),.012,.022),.030); d=smin(d,ell(Q,(.0320,-.2765,CH+.2130),(.0195,.0240,.0170)),.012)
    d=smin(d,smin(hairmass(P,d0)-crown(P)*CR.lobes(P),SKULL(P),.060),.010); d=smin(d,frontmass(P),.006)
    return smin(d,cone(P,(0,-.019,CH-.13),(0,-.012,CH+.06),.1205,.1170),.020)
# ---- hair: the body the locks lie on (dah_hair.py). Centre and radii measured in the front and side views
WTOP=Pchip([-.30,-.23,-.19,-.12,-.03,.08,.12,.16,.20,.30],[1.440,1.500,1.552,1.580,1.594,1.598,1.600,1.600,1.600,1.600])                 # upper edge of the face under the fringe
# hairline of both temples (side views) and of the nape
LINE_R=Pchip(zv([152,149,142,132,122,112,104,97,90,80]),ys([188,190.5,192.5,191,190.5,192,196,198,204,214])); LINE_L=Pchip(zv([151,145.5,134.5,121.5,109.5,99.5,88.5,80,74]),(np.array([149,143.5,146,147,145,141,139,134,124])-163.5)*S)
NAPE=Pchip([.000,.030,.061,.095,.150,.300],[1.262,1.237,1.1875,1.1685,1.159,1.157])
def hairy(P):
    """metres from the hairline, >0 where hair grows"""
    x,y,z=(P[...,i].astype(float) for i in range(3)); lo,hi=zv(152),zv(74); zz=np.clip(z,lo,hi); side=y-np.where(x<0,LINE_R(np.clip(zz,zv(152),zv(80))),LINE_L(np.clip(zz,zv(151),zv(74)))); top=z-WTOP(np.clip(x,-.3,.3)); front=np.maximum(side,np.where(y<-.05,top,-9)); nape=np.minimum(z-NAPE(np.clip(y,0,.3)),(y-.028)*.8); up=np.minimum(front,(z-zv(151))*1.0); return np.maximum(up,nape).astype(F)
def crown(P):
    """1 inside the wreath"""
    y,z=P[...,1]-.070,P[...,2]-1.622; r=np.hypot(P[...,0],y*.8746-z*.4848); t=np.clip((.296-r)/.045,0,1); return (t*t*(3-2*t)*(y*.4848+z*.8746>0)).astype(F)
def hairmass(P,d0,o=-.012):
    """grows out of the skin at the hairline and swells to the full form behind it"""
    k=np.maximum(0,hairy(P)); k=k*k/(k+.009); return smax(mass(P,o),d0-k*1.15-o-.012,.014)
HC=np.array([0,.0120,1.5300]); HR=np.array([.2850,.3250,.2850]); HN=2.15
def puff(P):
    """fuller at the sides below the wreath, more on his right (front view, 045, 180)"""
    return (np.where(P[...,0]<0,.026,.009)*np.exp(-((P[...,2]-1.487)/.050)**2-((P[...,1]-.050)/.135)**2)*np.clip(np.abs(P[...,0])/.20,0,1)).astype(F)
def mass(P,o=0): return sup(P,HC,HR+o,HN)-puff(P)

def ball(P): return smin(sup(P,HC,HR,HN)-puff(P),SKULL(P)-.008,.050)                      # the hair form without a face: for locks that hang over the forehead
def push(P):
    """the middle of the quiff stands further out and a little higher than the head form (270, 225, 135) -> forward, up"""
    x,y,z=P[...,0],P[...,1],P[...,2]; s=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); w=s(-.250,-.150,x)*(1-s(.040,.150,x)); return (.014*w*np.exp(-((z-1.66)/.070)**2)*np.clip(-y/.14-.4,0,1)).astype(F),(.018*w*np.clip(-y/.10-1.2,0,1)).astype(F)
def stack(P):
    """the corner over his right temple is two thick curls one above the other (135, 315)"""
    x,y,z=P[...,0],P[...,1],P[...,2]; s=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); return (.0095*np.cos(2*np.pi*(z-1.576)/.090)*s(-.105,-.195,x)*s(.02,-.10,y)).astype(F)
def roll(P):
    """the overhang above the forehead: fullest at z 1.66, below that it curls back to the skin (side views)"""
    d=np.maximum(0,1.650-P[...,2]); Q=P.copy(); fw,up=push(P); Q[...,1]=P[...,1]-np.clip(10.5*d*d,0,.075)*np.clip(-P[...,1]/.10,0,1)+fw; Q[...,2]-=up; return smin(smin(ball(Q),ell(P,(-.190,-.195,1.612),(.063,.067,.064)),.045)-stack(P),skin(P)-.002,.014)       # with the full corner over his right temple (315, 270)
ZB=Pchip([-.26,-.19,-.12,-.06,.0,.03,.12],[1.535,1.556,1.572,1.588,1.606,1.607,1.600])                 # its lower edge in the front view
def frontmass(P):
    """the solid body under the fringe locks"""
    x,y,z=P[...,0],P[...,1],P[...,2]; return smax(smax(roll(P)+.0125+np.maximum(0,x-.01)*.50,ZB(np.clip(x,-.26,.12)).astype(F)-z,.012),y-.02,.03)
def hairat(P):
    """>0 on every part of the head mesh that is hair, the overhang included"""
    x,y,z=P[...,0],P[...,1],P[...,2]; return np.maximum(hairy(P),np.where((y<.0)&(z>ZB(np.clip(x,-.26,.12))-.012),(skin(P)-.0045)*1.5,-1)).astype(F)

st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
SHAPES=('BlinkL','BlinkR','WinkL','Laugh','Smile','Calm','Open','BrowUp')
def expr(v):
    """how the skin of the head moves with each expression -> displaced vertices"""
    x,y,z=v.T; h=z-CH; ax=np.abs(x); sg=np.sign(x); front=st(.02,-.08,y); ch=np.exp(-(((ax-.138)/.052)**2+((h-.212)/.046)**2))*front; d=lambda k,s=1:np.stack([sg*ch*.0035*k*s,-ch*.0060*k*s,ch*.0130*k*s],1)
    jaw=(1-st(.055,.165,h))*(1-st(-.16,.02,y))*st(-.055,-.015,h); jw=np.stack([0*jaw,.004*jaw,-.0205*jaw],1); br=np.exp(-((h-.375)/.060)**2)*st(.215,.17,ax)*front; bu=np.stack([0*br,-.0006*br,.0115*br],1)
    return {'WinkL':v+d(1.0,(x>0))+d(.35,(x<=0)),'Laugh':v+d(1.0)+bu*.55,'Smile':v+d(.60),'Calm':v+d(-.35),'Open':v+jw,'BrowUp':v+bu}

# ---------------------------------------------------------------- sweater
ARM=float(os.environ.get('ARMDEG','40')); SH=(.2030,-.0020,.9900); L1,L2=.235,.205                              # rest pose: arms 40 deg below horizontal
def armspace(P,side):
    """World -> arm frame of the +X arm (x along the arm, y = world y, z = back of the hand)."""
    Q=np.stack([P[...,0]*side,P[...,1],P[...,2]],-1)-V(*SH); a=np.radians(ARM); c,s=np.cos(a),np.sin(a)
    return np.stack([Q[...,0]*c-Q[...,2]*s,Q[...,1],Q[...,0]*s+Q[...,2]*c],-1).astype(F)
TORSO=Loft([(.6080,.2200,-.2380,.1880),(.6115,.2275,-.2480,.1975),(.6180,.2320,-.2570,.2030),(.6300,.2385,-.2680,.2110),(.6480,.2430,-.2765,.2200),(.6700,.2440,-.2810,.2280),(.6970,.2405,-.2800,.2300),(.7315,.2345,-.2700,.2235),(.7885,.2270,-.2545,.2080),(.8265,.2245,-.2420,.2010),(.8645,.2225,-.2280,.1970),(.9330,.2130,-.2010,.1920),(.9785,.2010,-.1765,.1830),(1.0115,.1860,-.1605,.1720),(1.0300,.1740,-.1520,.1630),(1.0600,.1500,-.1360,.1470),(1.0900,.1200,-.1180,.1280),(1.1050,.1000,-.1000,.1000)],2.35)            # it blouses over the ribbed hem
SLV=Pchip([-.12,-.10,-.07,-.03,.0,.03,.08,.13,.17,.21,.26,.31,.350,.375,.392,.400,.404],[.008,.020,.046,.0700,.0825,.0885,.0930,.0960,.0985,.1020,.1065,.1110,.1115,.1040,.0880,.0760,.0660]); SEND=.4030
def oval(q): x=np.clip(q[...,0],0,.45); return np.interp(x,[0,.05,.10,.16,.25,.345,.392,.42],[1.26,1.38,1.46,1.44,1.33,1.21,1.24,1.27]).astype(F)      # the sleeve is deeper than it is wide
def sleeve(q):
    x=q[...,0]; o=oval(q); rr=np.hypot(q[...,1]/o,q[...,2]); s=np.maximum((rr-SLV(np.clip(x,-.12,.404)).astype(F))*.90,np.maximum(-.10-x,x-SEND)); return s
FOLDS=[((.196,-.190,.930),(.160,-.258,.830),.010),((.205,-.170,.900),(.215,-.225,.790),.010),((.200,.165,.930),(.170,.210,.830),.011),((.215,.140,.880),(.215,.205,.780),.010)]
def sweater(P,arms=True):
    d=TORSO(P); Q=ab(P); d=smin(d,cone(Q,(.060,-.004,1.000),(.178,-.002,.972),.100,.096),.060) if arms else d
    q=armspace(Q,1); x=q[...,0]; s=sleeve(q); k=.060*np.clip(1-(x-.02)/.15,.10,1)+.004
    d=smin(d,s,k) if arms else d
    for a,b,r in FOLDS: d=smax(d,-cone(Q,a,b,r,.002),.030)
    neck=np.maximum(np.hypot(P[...,0]/.1420,(P[...,1]+.012)/.1290)-1,-9)*.130; return smax(d,-np.maximum(neck,.985-P[...,2]),.006)

# ---- ribbed bands: rings of n x m vertices, row by row from the hidden upper edge over the outside to the hidden inner edge
def loop(P,n): return np.concatenate([np.stack([np.arange(n)+k*n,(np.arange(n)+1)%n+k*n,(np.arange(n)+1)%n+(k+1)*n,np.arange(n)+(k+1)*n],1) for k in range(len(P)//n-1)])
HEMR=[(.6340,.2170,-.2330,.1850),(.6180,.2250,-.2420,.1935),(.6060,.2275,-.2455,.1955),(.5900,.2285,-.2470,.1965),(.5740,.2275,-.2460,.1955),(.5640,.2235,-.2415,.1915),(.5580,.2160,-.2335,.1840),(.5585,.2070,-.2240,.1750),(.5760,.2030,-.2190,.1700)]
def hemring(n=72):
    t=np.linspace(0,2*np.pi,n,endpoint=False); e=2/2.35; pw=lambda c:np.sign(c)*np.abs(c)**e; g=np.linspace(0,2*np.pi,2881); xs,ys_=pw(np.sin(g))*.2285,-pw(np.cos(g))*.2215; L=np.concatenate([[0],np.cumsum(np.hypot(np.diff(xs),np.diff(ys_)))]); t=np.interp(t/(2*np.pi)*L[-1],L,g)                     # evenly spaced round the hem
    v=np.concatenate([np.stack([a*pw(np.sin(t)),(yf+yb)/2-(yb-yf)/2*pw(np.cos(t)),z+(.0045*np.sin(2*t+.6)+.0025*np.sin(3*t))*(z>.60)],1) for z,a,yf,yb in HEMR]); return v,loop(v,n),n
CUFR=[(.3780,.0700),(.3940,.0735),(.4060,.0752),(.4200,.0758),(.4320,.0750),(.4400,.0722),(.4440,.0675),(.4430,.0625),(.4300,.0600)]
def cuffring(n=32):
    """in the arm frame"""
    t=np.linspace(0,2*np.pi,n,endpoint=False); v=np.concatenate([np.stack([np.full(n,x),r*1.27*np.sin(t),r*np.cos(t)],1) for x,r in CUFR]); return v,loop(v,n),n
CB=lambda a:np.stack([.1670*np.sin(a),-.0165-.1435*np.cos(a),np.interp(np.degrees(np.arccos(np.clip(np.cos(a),-1,1))),[0,15,30,45,60,75,90,105,135,165,180],[1.0126,1.0182,1.0305,1.0440,1.0612,1.0785,1.0872,1.0880,1.0872,1.0900,1.0906])],1)       # outer lower and inner upper edge of the crew neck, measured in 000, 090 and 180
CT=lambda a:np.stack([.1310*np.sin(a),-.0018-.1200*np.cos(a),np.interp(np.cos(a),[-1,-.5,0,.5,.8,1],[1.1250,1.1260,1.1210,1.1020,1.0850,1.0740])],1)
def collarring(n=64):
    a=np.linspace(0,2*np.pi,n,endpoint=False); b,t=CB(a),CT(a); r=np.stack([np.sin(a),-np.cos(a),0*a],1); d=t-b; o=np.cross(np.gradient(np.concatenate([b[-2:],b,b[:2]]),axis=0)[2:-2],d); o/=np.linalg.norm(o,axis=1,keepdims=True); o*=np.sign((o*(r+[0,0,.6])).sum(1,keepdims=True)); rows=[b-d*.22-o*.016]
    rows+=[b+d*s+o*h for s,h in ((-.02,-.001),(.10,.0070),(.32,.0105),(.60,.0105),(.86,.0080),(1.02,.0020))]; rows+=[t-r*.0090-[0,0,.0010],t-r*.0130-[0,0,.012],t-r*.0140-[0,0,.040]]; v=np.concatenate(rows); return v,loop(v,n),n
# ---------------------------------------------------------------- joggers
LEG=Loft([(.1240,.052,-.020,.085,.1450),(.1500,.066,-.046,.106,.1450),(.1660,.078,-.070,.120,.1455),(.1760,.094,-.094,.134,.1465),(.1840,.1015,-.113,.146,.1505),(.1970,.1060,-.127,.158,.1500),(.2150,.1090,-.1290,.1605,.1475),(.2320,.1060,-.1240,.1500,.1430),(.2400,.1170,-.1310,.1510,.1425),(.2480,.1245,-.1400,.1530,.1430),(.2600,.1295,-.1490,.1570,.1440),(.2720,.1315,-.1560,.1610,.1455),(.2950,.1335,-.1620,.1690,.1465),(.3200,.1325,-.1640,.1780,.1450),(.3500,.1290,-.1680,.1850,.1400),(.3800,.1240,-.1770,.1800,.1320),(.4200,.1200,-.1900,.1680,.1240),(.4600,.1160,-.2010,.1620,.1150),(.5000,.1130,-.2070,.1640,.1060),(.5400,.1080,-.2050,.1630,.1030),(.5700,.1040,-.2020,.1610,.1000),(.6200,.100,-.196,.158,.100)],2.35)
HIP=Loft([(.372,.16,-.12,.12),(.400,.205,-.170,.145),(.440,.2230,-.195,.156),(.500,.2240,-.2070,.164),(.540,.2150,-.2060,.164),(.570,.2070,-.2030,.162),(.620,.2000,-.1980,.160)],2.4)
def trousers(P):
    d=smin(LEG(P,1),LEG(P,-1),.008); d=smin(d,HIP(P),.030); Q=ab(P)
    for a,b,r in (((.035,-.205,.350),(.110,-.215,.300),.011),((.050,.200,.385),(.150,.195,.340),.012)): d=smax(d,-cone(Q,a,b,r,.003),.045)
    return d

# ---------------------------------------------------------------- hands (arm frame, wrist at x=L1+L2)
WR=L1+L2; HS_=1.0                                                              # his own hands: dah_hand.py (the closed one of the turnaround, the open one of the rig sheet)
def hand(q): return DH.fist((q-V(WR,0,0))/HS_)*HS_
def openhand(q): return DH.open_((q-V(WR,0,0))/HS_)*HS_

# ---------------------------------------------------------------- shoes (his left foot)
FX=.1615; TOE=11; UPY=[-.060,-.034,-.005,.022,.060,.100,.130]; UPZ=[.176,.1550,.1370,.1300,.1350,.1470,.1530]          # UP: the upper edge round the ankle
def footspace(P):
    a=np.radians(TOE); q=P-V(FX,0,0); c,s=np.cos(a),np.sin(a); return np.stack([q[...,0]*c+q[...,1]*s,-q[...,0]*s+q[...,1]*c,q[...,2]],-1)
def sole2(q,o=0):
    y=q[...,1]; w=np.interp(y,[-.26,-.20,-.12,-.02,.06,.14],[.112,.1160,.1155,.1085,.1015,.0960]); yc=np.clip(y,-.2590+.112,.1400-.098); return np.hypot(q[...,0]/w*.112,(y-yc)*np.where(y<yc,1.0,1.13))-.112-o
def ridge(q): return cone(q,(0,-.127,.0675),(0,-.052,.1230),.0700,.0720)          # instep under the straps
def strap(q):
    """the flap with its bars: front edge a bow, side edges run back and up -> >0 outside"""
    ax=np.abs(q[...,0]); y=q[...,1]; return np.maximum(-.1670+.0530*(ax/.060)**2-y,(.1045+.67*(y+.114)-q[...,2])*.83)
def shoe(P):
    q=footspace(P); z=q[...,2]; y=q[...,1]; A=ab(q)
    so=smax(smax(sole2(q),-z,.036),z-.0530,.004); so=smax(so,-(np.hypot(sole2(q),z-.0530)-.0026),.003)
    sd=sole2(q,-.0012); t=np.clip(-sd/.100,0,1); hh=np.interp(y,[-.26,-.20,-.167,-.125,-.100,-.060,-.030,.0,.06,.15],[.118,.1220,.1205,.1130,.1160,.1500,.1800,.2000,.2020,.2020]).astype(F); pw=np.interp(y,[-.20,-.06,.05],[2.55,2.3,2.1]).astype(F); zt=.045+(hh-.045)*(1-(1-t)**pw)**(1/pw)
    m_=np.clip(1-(1-t)**pw,1e-4,1); g=(hh-.045)*m_**(1/pw-1)*(1-t)**(pw-1)/.100; u=np.where(sd<0,(z-zt)/np.sqrt(1+g*g),np.hypot(np.maximum(sd,0),np.maximum(z-.045,0))); u=smax(u,sd,.010); u=np.maximum(u,.030-z)
    u=smax(u,(z-np.interp(y,UPY,UPZ).astype(F))*.95,.008); r=ridge(q); u=smin(u,r,.012)
    u=smax(u,-ell(q,(0,.034,.190),(.0600,.0700,.0720)),.010);                                                        # opening for the ankle
    return smin(so,u,.004)

# the flap with its three padded bars: a plate of its own round the instep (cone of the ridge), side edges at +-FT degrees (measured in 000 and 090)
FA=np.array([0,-.127,.0675]); FE=np.array([0,.8040,.5950]); FN=np.array([0,-.5950,.8040]); FT=77.; BAR=.0297; FLEN=.0960; sfront=lambda th:.0050+.0217*(th/FT)**2
def flapspace(q): r=q-FA; s=r@FE; th=np.degrees(np.arctan2(r[...,0],r@FN)); return th,s-sfront(np.clip(th,-FT,FT)),np.hypot(r[...,0],r@FN)              # angle, distance behind the front edge, radius
def flapmesh(nc=19):
    """his left foot, world -> vertices row by row (front to back), quads"""
    off=[-.0010,.0008,.0045,.0120,.0200,.0265,.0297,.0330,.0395,.0470,.0550,.0594,.0640,.0720,.0800,.0880,.0960]; th=np.concatenate([[-FT-2.5],np.linspace(-FT,FT,nc-2),[FT+2.5]]); rows=[]
    for i,o in enumerate(off):
        k=np.abs(np.sin(np.pi*o/BAR))**.45 if o>0 else 0; rad=np.full(nc,.0700+.002*o/.0933+.0056+.0038*k); rad[[0,-1]]=.0690; rad[[1,-2]]-=.0016
        if i==0: rad[:]=.0685
        s=o+sfront(np.clip(th,-FT,FT)); t=np.radians(th); rows.append(FA+s[:,None]*FE+rad[:,None]*(np.sin(t)[:,None]*np.array([1.,0,0])+np.cos(t)[:,None]*FN))
    v=np.concatenate(rows); a=np.radians(TOE); c,s=np.cos(a),np.sin(a); w=np.stack([v[:,0]*c-v[:,1]*s+FX,v[:,0]*s+v[:,1]*c,v[:,2]],1); m=len(off); i,j=np.meshgrid(np.arange(m-1),np.arange(nc-1),indexing='ij'); k=(i*nc+j).ravel(); return w,np.stack([k,k+1,k+nc+1,k+nc],1),(m,nc)

PARTS={ # name: (function, low corner, high corner, voxel)
 'head':(head,(-.31,-.36,CH-.125),(.31,.37,CH+.735),.0050),
 'sweater':(sweater,(-.62,-.32,.535),(.62,.27,1.16),.0055),'trousers':(trousers,(-.30,-.25,.100),(.30,.23,.635),.0055),
 'hand':(hand,(WR-.075,-.12,-.10),(WR+.17,.11,.09),.0026),'open':(openhand,(WR-.075,-.15,-.09),(WR+.27,.11,.07),.0028),'shoe':(shoe,(.02,-.30,-.02),(.34,.19,.24),.0030)}
if ARM<30: PARTS['sweater']=(sweater,(-.68,-.32,.535),(.68,.27,1.16),.0055)
def field(n,pts,chunk=400000):
    f=PARTS[n][0]; return np.concatenate([f(pts[i:i+chunk].astype(F)) for i in range(0,len(pts),chunk)])
def sculpt(n):
    f,lo,hi,h=PARTS[n]; t=time.time(); ax=[np.arange(l,u+h,h,dtype=F) for l,u in zip(lo,hi)]; G=np.empty([len(a) for a in ax],F); X,Y=np.meshgrid(ax[0],ax[1],indexing='ij')
    for k in range(0,len(ax[2]),24):
        z=ax[2][k:k+24]; P=np.stack([np.repeat(X[...,None],len(z),2),np.repeat(Y[...,None],len(z),2),np.broadcast_to(z,X.shape+(len(z),))],-1).astype(F); G[:,:,k:k+24]=f(P)
    np.savez(os.path.join(HERE,'build',f'sdf_{n}{TAG}.npz'),G=G,lo=np.array(lo,F),h=F(h))
    v,t3,_,_=marching_cubes(G,0,spacing=(h,)*3); v+=np.array(lo); print(f'{n:9s} grid {G.shape} -> {len(t3)} tris {time.time()-t:.1f}s',flush=True); return n,v.astype(F),t3[:,::-1].astype(np.int32)
TAG=os.environ.get('TAG','')
if __name__=='__main__':
    which=sys.argv[1:] or list(PARTS); out={}; path=os.path.join(HERE,'build',f'parts{TAG}.npz')
    if sys.argv[1:] and os.path.exists(path): out=dict(np.load(path))
    with ThreadPoolExecutor(3) as ex:
        for n,v,t in ex.map(sculpt,which): out[n+'_v'],out[n+'_t']=v,t; out.update(head_m=hairat(v)) if n=='head' else None
    np.savez(path,**out)

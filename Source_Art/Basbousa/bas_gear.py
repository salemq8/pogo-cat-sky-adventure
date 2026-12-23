"""Basbousa, step 3: accessories and her pogo stick as vertex-coloured meshes (Blender). Imported by bas_build.py."""
import math, os, sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from pogo_mesh import *
import pogo_mesh as K
PINKC,PINKD=hexc('E8436F'),hexc('B92C56'); GOLD,GOLDL,GOLDD=hexc('F3B63A'),hexc('FFDF86'),hexc('C98A1E'); BLACK,BLACKL=hexc('211C22'),hexc('463E49'); LENS,LENSH=hexc('2B2029'),hexc('B77BA6'); SILVER,SILVD=hexc('D3D3DC'),hexc('8E8C99'); RUBBER,RUBL=hexc('2E2930'),hexc('4B4550')
FUR,FURD,FURL=hexc('8B7466'),hexc('54413A'),hexc('B09A8B')
def heartpts(n=48):
    P=[]
    for i in range(n):
        t=2*math.pi*i/n; P.append((16*math.sin(t)**3/17,(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)+2.4)/17))
    return P
def heart(c,size,thick,R=None,rings=7,back=True):
    """Puffed heart. Local axes: x right, z up, faces -y."""
    R=R or Matrix.Identity(3); c=Vector(c); H=heartpts(); n=len(H); vs=[];fs=[]; L=[]
    ks=[math.pi/2*i/rings for i in range(rings)]; prof=[(math.cos(a)**.55 if False else 1-.93*(1-math.cos(a)),-math.sin(a)) for a in ks]; prof=[(k,y) for k,y in prof][::-1]+([(k,-y) for k,y in prof][1:] if back else [])
    for k,y in prof:
        for x,z in H: vs.append(c+R@Vector((x*k*size,y*thick,z*k*size)))
    m=len(prof)
    for i in range(m-1):
        for j in range(n): fs.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    a=len(vs); vs.append(c+R@Vector((0,-thick*1.02,.02*size))); fs+=[(a,(j+1)%n,j) for j in range(n)]
    if back: b=len(vs); vs.append(c+R@Vector((0,thick*1.02,.02*size))); o=(m-1)*n; fs+=[(b,o+j,o+(j+1)%n) for j in range(n)]
    return vs,fs
def ribbon(path,w,t,up,seg=10):
    """Flat band with rounded edges along a closed path."""
    n=len(path); vs=[];fs=[]
    for i in range(n):
        a=path[i]; T=(path[(i+1)%n]-path[i-1]).normalized(); U=Vector(up); U=(U-T*U.dot(T)).normalized(); O=T.cross(U)
        for j in range(seg): b=2*math.pi*j/seg; c,s=math.cos(b),math.sin(b); e=.42; vs.append(a+O*(t*abs(c)**e*(1 if c>0 else -1))+U*(w*abs(s)**e*(1 if s>0 else -1)))
    for i in range(n):
        for j in range(seg): fs.append((i*seg+j,((i+1)%n)*seg+j,((i+1)%n)*seg+(j+1)%seg,i*seg+(j+1)%seg))
    return vs,fs
def rimtube(path,r1,r2,nrm,seg=10):
    """Closed tube: r1 across the frame, r2 through it."""
    n=len(path); vs=[];fs=[]; N=Vector(nrm).normalized()
    for i in range(n):
        T=(path[(i+1)%n]-path[i-1]).normalized(); O=T.cross(N).normalized(); w=r1[i] if isinstance(r1,list) else r1
        for j in range(seg): b=2*math.pi*j/seg; vs.append(path[i]+O*(w*math.cos(b))+N*(r2*math.sin(b)))
    for i in range(n):
        for j in range(seg): fs.append((i*seg+j,((i+1)%n)*seg+j,((i+1)%n)*seg+(j+1)%seg,i*seg+(j+1)%seg))
    return vs,fs
# ------------------------------------------------------------------ sunglasses on top of the head
GC=Vector((0,-.060,1.510)); GR=Matrix.Rotation(math.radians(-27),3,'X'); GK=1.05                       # frame centre; tipped back a little
def glasses(m,temple):
    g=lambda x,y,z:GC+GR@Vector((x*GK,y,z*GK)); N=GR@Vector((0,-1,0)); n=44
    for s in (1,-1):
        P=[];O=[];W=[]
        for i in range(n):
            a=2*math.pi*i/n; c,z=math.cos(a),math.sin(a); k=max(0,c*.72+z*.70); wing=k**9                 # cat-eye corner, up and out
            x=.0805+.0655*abs(c)**.98*(1 if c>0 else -1)+.016*wing; h=.0400*abs(z)**.9*(1 if z>0 else -1)+.0135*wing+.010*(x-.08)/.06; bow=.066*(x/.15)**2
            P.append(g(s*x,bow,h)); W.append(.0096+.0050*wing+.0015*max(0,z))
        if s<0: P=P[::-1]; W=W[::-1]
        m.add(*rimtube(P,W,.0088,N),lambda p:mix(BLACK,BLACKL,sst(.2,.9,(p-GC).dot(GR@Vector((0,-.4,1)))/.05)*.55),'glasses')
        # lens: domed fan
        cc=sum(P,Vector())/n; vs=[];fs=[]; rg=7
        for r in range(rg):
            k=1-r/rg
            for p in P: vs.append(cc+(p-cc)*k*.985+N*(.0105*math.sqrt(max(0,1-k*k))+.0005))
        vs.append(cc+N*.0115)
        for r in range(rg-1):
            for j in range(n): fs.append((r*n+j,r*n+(j+1)%n,(r+1)*n+(j+1)%n,(r+1)*n+j))
        fs+=[(len(vs)-1,(rg-1)*n+j,(rg-1)*n+(j+1)%n) for j in range(n)]
        X=GR@Vector((1,0,0)); Z=GR@Vector((0,0,1))
        def lc(p,cc=cc):
            u,v=(p-cc).dot(X)/.066,(p-cc).dot(Z)/.040; c=mix(LENS,hexc('49354A'),sst(.5,-1,v)); q=((u+.18+v*.55)/.52)**2+((v-.46)/.24)**2; return mix(c,LENSH,sst(1.12,.80,q)*.85)
        m.add(vs,fs,lc,'glasses')
        back=[(v+(-N)*.004) for v in P]; bf=[tuple(range(n))[::-1]]; m.add(back,bf,BLACK,'glasses')
        m.add(*ellipsoid(g(s*.149,.064,.033)+N*.0095,(.0072,.0056,.0072),rot=GR,seg=14,rings=9),lambda p:GOLD,'glasses')
        # temple: from the outer corner down into the fur beside the ear
        a=g(s*.153,.070,.022); m.add(*tube([a]+[Vector((s*float(q[0]),float(q[1]),float(q[2]))) for q in temple],[.0110,.0106,.0096,.0066],seg=12,sub=5,flat=.62,caps=3),BLACK,'glasses')
    m.add(*tube([g(-.020,.002,.012),g(0,-.003,.017),g(.020,.002,.012)],[.0088,.0072,.0088],seg=12,sub=5,caps=2),BLACK,'glasses')
# ------------------------------------------------------------------ collar and heart
def neckring(k=1.0,n=56): return [Vector((k*.099*math.cos(a),.112+k*.092*math.sin(a),1.099+.012*math.sin(a))) for a in (2*math.pi*i/n for i in range(n))]
def collar(m):
    m.add(*ribbon(neckring(),.0235,.0070,(0,0,1),14),lambda p:mix(PINKC,PINKD,sst(1.092,1.074,p.z)*.75+sst(1.112,1.126,p.z)*.12),'collar')
HP=Vector((0,.0125,1.083))                                                                    # hinge of the pendant
def pendant(m):
    m.add(*torus(HP+Vector((0,-.0065,-.004)),.0100,.0034,rot=Matrix.Rotation(math.pi/2,3,'Y'),scale=(1.35,1,1),seg=20,sec=8),GOLD,'heart')
    R=Matrix.Rotation(math.radians(-7),3,'X'); c=HP+Vector((0,-.015,-.050)); m.add(*heart(c,.0375,.0155,R),lambda p,c=c:mix(mix(GOLD,GOLDD,sst(.004,-.030,p.z-c.z)),GOLDL,sst(1.2,.5,((p.x-c.x+.011)/.010)**2+((p.z-c.z-.010)/.008)**2)*(1 if p.y<c.y-.004 else 0)),'heart')
# ------------------------------------------------------------------ pogo stick: same measurements as the original one
def pogo():
    T=Mesh(); T.add(*lathe([(.028,.535),(.050,.535),(.056,.542),(.056,.592),(.050,.600),(.036,.604),(.036,.905),(.046,.908),(.0475,.915),(.0475,.950),(.044,.957),(.034,.962),(.034,.99),(.02,.995)],seg=32),lambda p:mix(GOLD,GOLDL,sst(.3,.9,-p.x/.05-p.y/.09)*.6) if p.z<.602 or .906<p.z<.959 else mix(PINKC,hexc('FF86A6'),sst(.45,.95,-p.x/.036*.8-p.y/.036*.6)*.7),'x')
    for s in (1,-1):                                                                          # golden foot plates with rubber underneath
        def pl(v): v=v.copy(); v.z=max(-.62,min(.62,v.z))/.62; return v
        T.add(*ellipsoid((s*.118,-.002,.5665),(.080,.046,.0095),seg=36,rings=14,shape=pl),lambda p:mix(GOLDD,GOLD,sst(.558,.566,p.z)),'x'); T.add(*ellipsoid((s*.118,-.002,.5535),(.073,.040,.0085),seg=32,rings=10,shape=pl),RUBBER,'x')
    T.add(*tube([(-.262,0,1.0),(-.13,0,1.0),(0,0,1.0),(.13,0,1.0),(.262,0,1.0)],[.0195,.0205,.0215,.0205,.0195],seg=22,sub=4,caps=3),lambda p:mix(PINKC,hexc('FF86A6'),sst(1.008,1.018,p.z)*.6),'x')
    for s in (1,-1): T.add(*lathe([(.0,-.018),(.019,-.018),(.0265,-.014),(.0285,-.006),(.0285,.006),(.0265,.014),(.019,.018),(.0,.018)],seg=26,c=(s*.268,0,1.0),rot=Matrix.Rotation(math.pi/2,3,'Y')),lambda p:mix(GOLD,GOLDL,sst(1.0,1.03,p.z)*.7),'x')
    def blk(v): v=v.copy(); l=max(abs(v.x)**5+abs(v.y)**5+abs(v.z)**5,1e-9)**.2; return v/l
    T.add(*ellipsoid((0,0,1.0),(.0455,.0315,.0365),seg=40,rings=26,shape=blk),lambda p:mix(PINKC,hexc('FF86A6'),sst(1.02,1.036,p.z)*.55),'x')
    for f in (1,-1): T.add(*heart((0,-f*.0305,1.0),.0235,.0085,Matrix.Rotation(0 if f>0 else math.pi,3,'Z'),5,False),lambda p:mix(GOLD,GOLDL,sst(1.0,1.018,p.z)*.6),'x')
    L=Mesh(); L.add(*lathe([(.0215,.085),(.0215,.555),(.012,.56)],seg=22),lambda p:mix(SILVD,SILVER,sst(-.02,.02,-p.x)),'x')
    L.add(*lathe([(.030,.0),(.050,.003),(.057,.012),(.054,.060),(.053,.086),(.047,.094),(.030,.097),(.018,.098)],seg=30),lambda p:mix(RUBBER,RUBL,sst(.070,.092,p.z)*.8),'x')
    C=Mesh(); N=6.0; pts=[(.0425*math.cos(2*math.pi*N*t),.0425*math.sin(2*math.pi*N*t),.106+(.530-.106)*t) for t in [i/170 for i in range(171)]]
    C.add(*tube(pts,[.0118,.0118],seg=11,sub=1,caps=3),lambda p:mix(hexc('A9A8B4'),hexc('F2F2F7'),sst(-.03,.045,-p.x-p.y*.5)),'x'); return T,L,C

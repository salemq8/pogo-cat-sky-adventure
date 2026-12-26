"""Basbousa (rework), step 3: accessories and her pogo stick as vertex-coloured meshes (Blender). Imported by bas_build.py."""
import math, os, sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from pogo_mesh import *
import pogo_mesh as K
PINKC,PINKD=hexc('EA4A6E'),hexc('C63B5D'); GOLD,GOLDL,GOLDD=hexc('FFC644'),hexc('FFEBA6'),hexc('D9942B'); BLACK,BLACKL=hexc('1E1A1B'),hexc('4A4243'); LENS,LENSH=hexc('2C2024'),hexc('CF9CB2'); SILVER,SILVD=hexc('D3D3DC'),hexc('8E8C99'); RUBBER,RUBL=hexc('2E2930'),hexc('4B4550')
FUR,FURD,FURL=hexc('86695C'),hexc('4B3931'),hexc('AD9080')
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
# ------------------------------------------------------------------ sunglasses on top of the head, traced from the front view (pixels of the reference), her RIGHT lens
OUT=[(104.2,57.2),(105.3,54.4),(108.6,52.5),(114.2,51.2),(121.7,50.2),(130,49.7),(137.5,50.5),(143.3,52.5),(148.0,55.2),(151.3,58.4),(152.6,62.5),(152.0,67.0),(149.4,71.7),(145,75),(138.3,77.3),(131.7,78),(125,77.1),(118.3,74.9),(112.5,70.8),(107.9,65.8),(105,61.2)]
INN=[(113.6,57.8),(116.2,55.2),(120.0,53.7),(126,52.7),(133.3,52.4),(140,53.6),(145.3,56.7),(148.7,61.5),(147.7,67.3),(142,72.2),(133.3,74.2),(125,72.8),(118.4,68.6),(114.8,63.2)]
TILT,ZB,YB=.36,1.4880,-.0145
def place(px,py,o=0):
    """point of the picture -> on the curved front of the glasses, o = towards the viewer"""
    X=(158.5-px)*.0035; z=1.761-.0035*py; return Vector((X,YB+(z-ZB)*TILT+.0640*(abs(X)/.165)**2-o,z+o*TILT*.6))
def resample(P,n,c):
    """closed traced curve -> n points at even angles round c"""
    pts=catmull([Vector((a,b,0)) for a,b in P]+[Vector((*P[0],0))],10); A=[((math.atan2(p.y-c[1],(p.x-c[0])*.62))%(2*math.pi),p) for p in pts[:-1]]; A.sort(key=lambda q:q[0]); A=[(A[-1][0]-2*math.pi,A[-1][1])]+A+[(A[0][0]+2*math.pi,A[0][1])]; o=[]
    for i in range(n):
        a=2*math.pi*i/n; k=next(j for j in range(1,len(A)) if A[j][0]>=a); u=(a-A[k-1][0])/max(1e-9,A[k][0]-A[k-1][0]); o.append(A[k-1][1].lerp(A[k][1],u))
    return o
def glasses(m,temple):
    n=64; c=(131.5,63.3); Po,Pi=resample(OUT,n,c),resample(INN,n,c); mir=lambda v,s:Vector((v.x*s,v.y,v.z))
    prof=[(0,-.0085),(0,.0010),(.10,.0052),(.32,.0082),(.58,.0084),(.84,.0062),(1.0,.0018),(1.0,-.0085)]                 # rounded frame: (0 = outer edge .. 1 = lens, height)
    for s in (-1,1):                                                                              # the traced one lies on her right, -X
        vs=[];fs=[]; k=len(prof)
        for a,b in zip(Po,Pi):
            for t,h in prof: q=a.lerp(b,t); vs.append(mir(place(q.x,q.y,h),s))
        for i in range(n):
            for j in range(k): fs.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k))
        if s>0: fs=[f[::-1] for f in fs]
        N=(vs[fs[2][1]]-vs[fs[2][0]]).cross(vs[fs[2][2]]-vs[fs[2][0]]); fs=fs if N.y<0 else [f[::-1] for f in fs]; zc=1.761-.0035*63.3
        def fc(p,s=s): u=158.5-abs(p.x)/.0035; w=(1.761-p.z)/.0035; return mix(BLACK,BLACKL,sst(64,51,w)*.55+sst(74,77,w)*.12)
        m.add(vs,fs,fc,'glasses')
        vs=[];fs=[]; rg=8                                                                         # lens: a shallow dome
        for r in range(rg):
            k=1-r/rg
            for p in Pi: q=Vector((*c,0)).lerp(p,k*1.01); vs.append(mir(place(q.x,q.y,.0010+.0072*math.sqrt(max(0,1-k*k))),s))
        vs.append(mir(place(*c,.0082),s))
        for r in range(rg-1):
            for j in range(n): fs.append((r*n+j,r*n+(j+1)%n,(r+1)*n+(j+1)%n,(r+1)*n+j))
        fs+=[((rg-1)*n+j,(rg-1)*n+(j+1)%n,len(vs)-1) for j in range(n)]
        N=(vs[fs[0][1]]-vs[fs[0][0]]).cross(vs[fs[0][2]]-vs[fs[0][0]]); fs=fs if N.y<0 else [f[::-1] for f in fs]
        def lc(p,s=s):
            return mix(LENS,hexc('4A3640'),sst(54,76,(1.761-p.z)/.0035)*.8)
        m.add(vs,fs,lc,'glasses')
        def onlens(x,y,o):
            a=(math.atan2(y-c[1],(x-c[0])*.62)%(2*math.pi))/(2*math.pi)*n; i=int(a)%n; e=Pi[i].lerp(Pi[(i+1)%n],a-int(a)); k=min(1,math.hypot(x-c[0],y-c[1])/max(1e-6,math.hypot(e.x-c[0],e.y-c[1]))); return mir(place(x,y,.0010+.0072*math.sqrt(max(0,1-k*k))+o),s)
        cu,cv,a=(123.6,57.7,math.radians(-15)) if s<0 else (132.0,57.0,math.radians(11)); vs=[];fs=[]; nh=28; rh=5; sg=1 if s<0 else -1            # reflection of the sky: a leaf, flatter below, rising to the right in both lenses
        for r in range(rh+1):
            for i in range(nh):
                t=2*math.pi*i/nh; k=max(r/rh,.002); w=9.9*k*math.cos(t); h=k*math.sin(t)*(3.5 if math.sin(t)<0 else 2.7)*(1+.030*w*sg); vs.append(onlens(cu+w*math.cos(a)-h*math.sin(a),cv+w*math.sin(a)+h*math.cos(a),.0007 if r<rh else -.0002))
        for r in range(rh):
            for i in range(nh): fs.append((r*nh+i,r*nh+(i+1)%nh,(r+1)*nh+(i+1)%nh,(r+1)*nh+i))
        N=(vs[fs[-1][1]]-vs[fs[-1][0]]).cross(vs[fs[-1][2]]-vs[fs[-1][0]]); fs=fs if N.y<0 else [f[::-1] for f in fs]; m.add(vs,fs,lambda p:mix(hexc('B07E98'),hexc('DDB0C3'),sst(60.5,55,(1.761-p.z)/.0035)),'glasses')
        b=[mir(place(p.x,p.y,-.0075),s) for p in Po]; f=[tuple(range(n))]; N=(b[1]-b[0]).cross(b[n//3]-b[0]); m.add(b,f if N.y>0 else [f[0][::-1]],BLACK,'glasses')
        m.add(*ellipsoid(mir(place(108.9,57.6,.0085),s),(.0062,.0040,.0062),seg=16,rings=10),lambda p:mix(GOLD,GOLDL,.35),'glasses')
        T=[mir(Vector([float(x) for x in q]),s) for q in temple]; m.add(*tube([mir(place(106.5,60.5,-.004),s)]+T,[.0118,.0122,.0112,.0094,.0066,.0030],seg=14,sub=5,flat=.82,caps=3),lambda p:mix(BLACK,BLACKL,sst(1.45,1.56,p.z)*.35),'glasses')
    br=[place(149.5,59.8,.0015),place(153.8,60.6,.0035),place(158.5,60.9,.0040),place(163.2,60.6,.0035),place(167.5,59.8,.0015)]; m.add(*tube(br,[.0120,.0104,.0098,.0104,.0120],seg=14,sub=5,flat=.90,caps=2),lambda p:mix(BLACK,BLACKL,sst(1.545,1.560,p.z)*.6),'glasses')
# ------------------------------------------------------------------ collar and heart
CZ=1.1090
def neckring(k=1.0,n=64): return [Vector((k*.1130*math.cos(a),.1080+k*.0950*math.sin(a),CZ+.0070*math.sin(a))) for a in (2*math.pi*i/n for i in range(n))]
def collar(m):
    col=lambda p:mix(mix(PINKC,hexc('F0607F'),sst(CZ-.004,CZ+.010,p.z)*sst(.05,-.02,p.y)*.55),PINKD,min(1,sst(CZ-.010,CZ-.024,p.z)*.8+sst(CZ+.012,CZ+.026,p.z)*.55+sst(.055,.115,abs(p.x))*.35)); m.add(*ribbon(neckring(),.0205,.0068,(0,0,1),16),col,'collar')
HP=Vector((0,.0060,1.1030))                                                                   # hinge of the pendant (bone "heart")
def heart2(c,size,R):
    """heart pendant as in the picture: a rounded rim and a raised smaller heart inside; faces -y"""
    H=heartpts(72); n=len(H); vs=[];fs=[]
    prof=[(.0,.0100),(.55,.0098),(.86,.0070),(.985,.0025),(1.0,-.0010),(.975,-.0052),(.92,-.0082),(.86,-.0090),(.805,-.0082),(.765,-.0078),(.725,-.0100),(.64,-.0128),(.50,-.0148),(.30,-.0160),(.0,-.0164)]
    for k,y in prof:
        k=max(k,.004)
        for x,z in H: vs.append(c+R@Vector((x*k*size,y,(z*k+.03*(1-k))*size)))
    for i in range(len(prof)-1):
        for j in range(n): fs.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    N=(vs[fs[-n*4][1]]-vs[fs[-n*4][0]]).cross(vs[fs[-n*4][2]]-vs[fs[-n*4][0]]); fs=fs if N.y<0 else [f[::-1] for f in fs]; Ri=R.transposed()
    def col(p):
        q=Ri@(p-c); u,w=q.x/size,q.z/size; e=min((math.hypot(u-x,w-z) for x,z in H)); g=mix(GOLD,GOLDD,sst(.10,-.95,w)*.55); g=mix(g,GOLDD,sst(.23,.17,e)*sst(.05,.12,e)*.75); g=mix(g,GOLDL,sst(1.15,.35,((u+.42)/.26)**2+((w-.42)/.20)**2)*sst(.2,.3,e)+sst(1.15,.35,((u-.40)/.20)**2+((w-.42)/.16)**2)*.7*sst(.2,.3,e)); return g if q.y<.004 else GOLDD
    return vs,fs,col
def pendant(m,chest):
    cy=lambda z:min((abs(float(q)-z),float(y)) for y,q in chest)[1]; zc=1.0630; ya,yb=cy(zc+.03),cy(zc-.03); t=math.atan2(ya-yb,.06)*.92; yc=min(cy(zc+q*math.cos(t))-q*math.sin(t) for q in (-.034,-.017,0,.017,.030))-.0125
    m.add(*torus(HP+Vector((0,-.0040,-.0060)),.0110,.0042,rot=Matrix.Rotation(math.pi/2,3,'Y'),scale=(1.25,1,1),seg=22,sec=9),lambda p:mix(GOLD,GOLDL,sst(1.09,1.105,p.z)*.5),'heart'); vs,fs,col=heart2(Vector((0,yc,zc)),.0420,Matrix.Rotation(-t,3,'X')); m.add(vs,fs,col,'heart'); print('HEART',round(yc,4),round(math.degrees(t),1))
# ------------------------------------------------------------------ pogo stick: same measurements as the original one
def pogo():
    T=Mesh(); T.add(*lathe([(.028,.535),(.050,.535),(.056,.542),(.056,.592),(.050,.600),(.036,.604),(.036,.905),(.046,.908),(.0475,.915),(.0475,.950),(.044,.957),(.034,.962),(.034,.99),(.02,.995)],seg=32),lambda p:mix(GOLD,GOLDL,sst(.3,.9,-p.x/.05-p.y/.09)*.6) if p.z<.602 or .906<p.z<.959 else mix(PINKC,hexc('F3768F'),sst(.45,.95,-p.x/.036*.8-p.y/.036*.6)*.7),'x')
    for s in (1,-1):                                                                          # golden foot plates with rubber underneath
        def pl(v): v=v.copy(); v.z=max(-.62,min(.62,v.z))/.62; return v
        T.add(*ellipsoid((s*.118,-.002,.5665),(.080,.046,.0095),seg=36,rings=14,shape=pl),lambda p:mix(GOLDD,GOLD,sst(.558,.566,p.z)),'x'); T.add(*ellipsoid((s*.118,-.002,.5535),(.073,.040,.0085),seg=32,rings=10,shape=pl),RUBBER,'x')
    T.add(*tube([(-.262,0,1.0),(-.13,0,1.0),(0,0,1.0),(.13,0,1.0),(.262,0,1.0)],[.0195,.0205,.0215,.0205,.0195],seg=22,sub=4,caps=3),lambda p:mix(PINKC,hexc('F3768F'),sst(1.008,1.018,p.z)*.6),'x')
    for s in (1,-1): T.add(*lathe([(.0,-.018),(.019,-.018),(.0265,-.014),(.0285,-.006),(.0285,.006),(.0265,.014),(.019,.018),(.0,.018)],seg=26,c=(s*.268,0,1.0),rot=Matrix.Rotation(math.pi/2,3,'Y')),lambda p:mix(GOLD,GOLDL,sst(1.0,1.03,p.z)*.7),'x')
    def blk(v): v=v.copy(); l=max(abs(v.x)**5+abs(v.y)**5+abs(v.z)**5,1e-9)**.2; return v/l
    T.add(*ellipsoid((0,0,1.0),(.0455,.0315,.0365),seg=40,rings=26,shape=blk),lambda p:mix(PINKC,hexc('F3768F'),sst(1.02,1.036,p.z)*.55),'x')
    for f in (1,-1): T.add(*heart((0,-f*.0305,1.0),.0235,.0085,Matrix.Rotation(0 if f>0 else math.pi,3,'Z'),5,False),lambda p:mix(GOLD,GOLDL,sst(1.0,1.018,p.z)*.6),'x')
    L=Mesh(); L.add(*lathe([(.0215,.085),(.0215,.555),(.012,.56)],seg=22),lambda p:mix(SILVD,SILVER,sst(-.02,.02,-p.x)),'x')
    L.add(*lathe([(.030,.0),(.050,.003),(.057,.012),(.054,.060),(.053,.086),(.047,.094),(.030,.097),(.018,.098)],seg=30),lambda p:mix(RUBBER,RUBL,sst(.070,.092,p.z)*.8),'x')
    C=Mesh(); N=6.0; pts=[(.0425*math.cos(2*math.pi*N*t),.0425*math.sin(2*math.pi*N*t),.106+(.530-.106)*t) for t in [i/170 for i in range(171)]]
    C.add(*tube(pts,[.0118,.0118],seg=11,sub=1,caps=3),lambda p:mix(hexc('A9A8B4'),hexc('F2F2F7'),sst(-.03,.045,-p.x-p.y*.5)),'x'); return T,L,C

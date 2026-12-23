"""Karts, items and track-side props (Blender 5.1).  blender -b -P kart_model.py -- <out_dir> <fbx_dir> [preview]
Forward is -Y, +X is the driver's left, metres. Paint and accent parts are white: the game tints them per driver."""
import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from pogo_mesh import *
argv=sys.argv[sys.argv.index('--')+1:]; OUT,FBX=os.path.abspath(argv[0]),os.path.abspath(argv[1])
reset()
def loft(sec,seg=28,sub=4,axis='y'):
    """Rounded body through sections (pos, cx, cz, half width, half height, squareness)."""
    S=[Vector(s[:3]) for s in sec]; T=[Vector(s[3:6]) for s in sec]; A=catmull(S,sub); B=catmull(T,sub); vs=[];fs=[]
    for a,b in zip(A,B):
        for j in range(seg):
            t=2*math.pi*j/seg; c,s=math.cos(t),math.sin(t); e=2/max(1.6,b.z); x=math.copysign(abs(c)**e,c)*max(.002,b.x); z=math.copysign(abs(s)**e,s)*max(.002,b.y); vs.append((a.y+x,a.x,a.z+z) if axis=='y' else (a.x,a.y+x,a.z+z))
    n=len(A)
    for i in range(n-1):
        for j in range(seg): a=i*seg+j; b=i*seg+(j+1)%seg; fs.append((a,b,b+seg,a+seg))
    fs.append(tuple(range(seg))); fs.append(tuple(range((n-1)*seg,n*seg))[::-1]); return vs,fs
def outward(g):
    """Closed shapes must face outwards: the game does not draw the inside."""
    vs,fs=g; c=sum((Vector(v) for v in vs),Vector())/len(vs); vol=0
    for q in fs:
        a=Vector(vs[q[0]])-c
        for i in range(1,len(q)-1): vol+=a.dot((Vector(vs[q[i]])-c).cross(Vector(vs[q[i+1]])-c))
    return (vs,fs) if vol>0 else (vs,[q[::-1] for q in fs])
_add=Mesh.add
def _solid(s,vs,fs,col,w):
    if len(fs)>30: vs,fs=outward((vs,fs))
    _add(s,vs,fs,col,w)
Mesh.add=_solid
def mir(g): vs,fs=g; return [(-Vector(v).x,Vector(v).y,Vector(v).z) for v in vs],[f[::-1] for f in fs]
def both(m,g,col): m.add(*g,col,'x'); m.add(*mir(g),col,'x')
def flatpoly(pts,y,d,col,m,bev=.012):
    """Pillowy badge in the XZ plane at depth y, facing +Y."""
    n=len(pts); cx=sum(p[0] for p in pts)/n; cz=sum(p[1] for p in pts)/n; vs=[];fs=[]
    for k,(q,dy) in enumerate(((1,0),(1,d*.6),(.90,d*.95),(.55,d),(.02,d))):
        for p in pts: vs.append((cx+(p[0]-cx)*q,y+dy,cz+(p[1]-cz)*q))
    for i in range(4):
        for j in range(n): a=i*n+j; b=i*n+(j+1)%n; fs.append((a,b,b+n,a+n))
    fs.append(tuple(range(n))[::-1]); m.add(vs,fs,col,'x')
DARKT=hexc('2E2838'); GREY=hexc('565064'); METAL=hexc('C9CEDC'); CREAMK=hexc('FFF3DC')

def kart(paint=(1,1,1),acc=(1,1,1)):
    sh=lambda c,lo,hi:(lambda p:mix(tuple(v*.80 for v in c),c,sst(lo,hi,p.z)))
    P=Mesh(); A=Mesh(); T=Mesh(); pc=sh(paint,.14,.46); ac=sh(acc,.14,.5)
    # nose: a fat friendly snout
    P.add(*loft([(-1.06,0,.27,.002,.002,2.2),(-1.03,0,.28,.20,.09,2.4),(-.92,0,.30,.31,.145,2.6),(-.70,0,.335,.36,.18,2.8),(-.46,0,.375,.37,.215,2.8),(-.30,0,.395,.35,.215,2.8),(-.22,0,.395,.29,.17,2.6),(-.205,0,.395,.02,.02,2.4)]),pc,'x')
    # side pods and tail
    both(P,loft([(-.36,.40,.30,.02,.02,2.2),(-.34,.41,.30,.09,.09,2.4),(-.22,.45,.31,.135,.14,2.8),(.06,.46,.32,.145,.155,2.8),(.26,.44,.32,.125,.14,2.6),(.34,.42,.32,.02,.02,2.2)]),pc)
    P.add(*loft([(.40,0,.42,.02,.02,2.4),(.41,0,.43,.33,.20,2.8),(.50,0,.45,.38,.235,3),(.70,0,.43,.37,.215,3),(.84,0,.39,.32,.16,2.8),(.885,0,.38,.24,.10,2.6),(.89,0,.38,.02,.02,2.4)]),pc,'x')
    # fenders over the rear wheels, small ones in front
    def fender(x,y,z,R,w,a0,a1): return tube([(x,y+R*math.cos(math.radians(a)),z+R*math.sin(math.radians(a))) for a in (a0,(2*a0+a1)/3,(a0+2*a1)/3,a1)],[w*.8,w,w,w*.8],seg=18,sub=6,flat=.36)
    both(P,fender(.55,.56,.27,.345,.16,28,152),pc); both(P,fender(.52,-.60,.24,.290,.115,30,150),pc)
    # floor pan, column
    T.add(*loft([(-.80,0,.17,.02,.02,3),(-.78,0,.17,.33,.045,3.4),(.0,0,.165,.44,.05,3.6),(.72,0,.17,.36,.05,3.4),(.75,0,.17,.02,.02,3)],sub=4),DARKT,'x')
    T.add(*tube([(0,-.36,.50),(0,-.20,.60)],[.030,.026],seg=12,sub=2),GREY,'x')
    # seat
    T.add(*loft([(-.02,0,.29,.02,.02,2.4),(0,0,.29,.19,.055,2.8),(.16,0,.285,.215,.06,3),(.30,0,.29,.21,.06,2.8),(.33,0,.29,.02,.02,2.4)],sub=4),hexc('4A3B4E'),'x')
    bk=[]
    for z,w,d,y in ((.27,.04,.02,.32),(.29,.20,.055,.32),(.42,.225,.075,.335),(.58,.215,.075,.36),(.70,.17,.06,.385),(.745,.09,.035,.395),(.75,.02,.01,.395)): bk.append((z,0,y,w,d,2.6))
    vs,fs=loft(bk,sub=5); T.add([(v[0],v[2],v[1]) for v in vs],[f[::-1] for f in fs],hexc('5B4960'),'x')
    # bumpers, stripe, side steps
    A.add(*tube([(.43,-.74,.20),(.36,-1.00,.205),(0,-1.115,.21),(-.36,-1.00,.205),(-.43,-.74,.20)],[.050,.062,.066,.062,.050],seg=16,sub=8),ac,'x')
    A.add(*tube([(.40,.80,.22),(.33,.93,.225),(0,.965,.23),(-.33,.93,.225),(-.40,.80,.22)],[.046,.056,.058,.056,.046],seg=16,sub=8),ac,'x')
    A.add(*loft([(-.985,0,.392,.02,.012,3),(-.93,0,.425,.085,.030,3),(-.70,0,.502,.105,.030,3),(-.46,0,.572,.110,.030,3),(-.31,0,.592,.095,.028,3),(-.27,0,.585,.02,.012,3)],sub=5),ac,'x')
    # engine: twin pipes and a little block
    both(T,tube([(.15,.72,.50),(.17,.90,.55),(.18,1.02,.66)],[.050,.055,.066],seg=16,sub=6,caps=2),lambda p:mix(METAL,hexc('8B90A6'),sst(.60,.70,p.z)))
    both(T,ellipsoid((.18,1.035,.675),(.046,.030,.040),seg=14,rings=8),DARKT)
    # lights
    both(T,ellipsoid((.215,-.93,.385),(.072,.050,.066),seg=20,rings=12),lambda p:mix(hexc('FFE9A8'),(1,1,1),sst(.33,.42,p.z))); both(T,ellipsoid((.25,.875,.42),(.060,.026,.040),seg=16,rings=10),hexc('FF5A5F'))
    return P,A,T
def wheel(r,w,hub=hexc('FFF3DC')):
    m=Mesh(); prof=[(r*.52,-w*.50),(r*.80,-w*.52),(r*.95,-w*.42),(r,-w*.26),(r,w*.26),(r*.95,w*.42),(r*.80,w*.52),(r*.52,w*.50)]; M=Matrix.Rotation(math.pi/2,3,'Y')
    f=[]; 
    for i in range(len(prof)-1):
        for t in range(2): f.append((prof[i][0]+(prof[i+1][0]-prof[i][0])*t/2,prof[i][1]+(prof[i+1][1]-prof[i][1])*t/2))
    f.append(prof[-1]); vs,fs=lathe(f,seg=32,rot=M)
    def tread(p):
        a=math.atan2(p.y,p.z); q=math.hypot(p.y,p.z); return mix(DARKT,hexc('4A4358'),.9 if q>r*.97 and math.sin(a*20)>.2 else 0)
    m.add(vs,fs,tread,'x')
    for s in (1,-1):
        m.add(*ellipsoid((s*w*.44,0,0),(w*.14,r*.56,r*.56),seg=32,rings=12),hub,'x'); m.add(*ellipsoid((s*w*.55,0,0),(w*.08,r*.17,r*.17),seg=16,rings=8),hexc('FFC63D'),'x')
        for k in range(5): a=2*math.pi*k/5; m.add(*ellipsoid((s*w*.545,r*.36*math.sin(a),r*.36*math.cos(a)),(w*.05,r*.10,r*.10),seg=12,rings=7),hexc('6A6178'),'x')
    return m
def steering():
    m=Mesh(); R=Matrix.Rotation(math.pi/2,3,'X'); m.add(*torus((0,0,0),.135,.021,rot=R,seg=40,sec=12),DARKT,'x'); m.add(*ellipsoid((0,0,0),(.045,.024,.045),seg=20,rings=10),hexc('FFC63D'),'x')
    for a in (90,210,330): t=math.radians(a); m.add(*tube([(0,0,0),(.125*math.cos(t),0,.125*math.sin(t))],[.014,.013],seg=10,sub=1,caps=2),GREY,'x')
    return m
# ---- one decoration per driver, on the tail where the chase camera sees it, plus something on the nose
def ear(m,x,out,inn,tuft=None):
    def sh(v): v=v.copy(); k=1-.80*max(0,v.z); v.x*=k; v.y*=k; return v
    s=1 if x>0 else -1; R=Matrix.Rotation(math.radians(16*s),3,'Y'); m.add(*ellipsoid((x,.56,.70),(.105,.060,.155),rot=R,seg=24,rings=16,shape=sh),out,'x'); m.add(*ellipsoid((x,.598,.695),(.062,.030,.105),rot=R,seg=20,rings=12,shape=sh),inn,'x')
    if tuft: m.add(*tube([R@Vector((0,0,.13))+Vector((x,.56,.70)),R@Vector((0,0,.23))+Vector((x+.02*s,.57,.70))],[.022,.004],seg=8,sub=3,caps=1),tuft,'x')
def pawbadge(m,y,z,s,c):
    m.add(*ellipsoid((0,y,z-.035*s),(.075*s,.026,.060*s),seg=20,rings=10),c,'x')
    for x,dz in ((-.092,.030),(-.036,.078),(.036,.078),(.092,.030)): m.add(*ellipsoid((x*s,y,z+dz*s),(.030*s,.022,.040*s),seg=14,rings=8),c,'x')
def wing(m,z,c,c2):
    for x in (.24,-.24): m.add(*tube([(x,.66,.58),(x,.74,z-.02)],[.022,.020],seg=10,sub=2),GREY,'x')
    m.add(*loft([(-.55,.76,z,.02,.012,2.6),(-.53,.76,z,.10,.026,2.8),(0,.755,z+.012,.115,.028,3),(.53,.76,z,.10,.026,2.8),(.55,.76,z,.02,.012,2.6)],axis='x',sub=8),c,'x')
    for x in (.54,-.54): m.add(*ellipsoid((x,.765,z+.005),(.028,.13,.075),seg=18,rings=10),c2,'x')
D={}
d=Mesh(); ear(d,.23,hexc('F6A04D'),hexc('F7A3A8')); ear(d,-.23,hexc('F6A04D'),hexc('F7A3A8')); pawbadge(d,.900,.43,.95,hexc('FFF3E0'))
for s in (1,-1):
    for k in range(3): d.add(*tube([(s*.20,-.985+.03*k,.27+.035*(k-1)),(s*.42,-1.03+.05*k,.29+.055*(k-1))],[.008,.004],seg=6,sub=1,caps=1),hexc('FFF3E0'),'x')
D['cat']=d
d=Mesh(); ear(d,.23,hexc('8A6F62'),hexc('F2B7B2'),hexc('3A2C2C')); ear(d,-.23,hexc('8A6F62'),hexc('F2B7B2'),hexc('3A2C2C'))
h=[(.115*(16*math.sin(t)**3)/16,.105*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/16) for t in [2*math.pi*i/48 for i in range(48)]]
flatpoly([(x,z+.445) for x,z in h],.872,.055,hexc('FFD35C'),d)
for s in (1,-1): d.add(*ellipsoid((s*.085,-.80,.535),(.085,.045,.055),rot=Matrix.Rotation(math.radians(-22*s),3,'Y'),seg=20,rings=12),hexc('FFF3E0'),'x')
d.add(*ellipsoid((0,-.81,.535),(.034,.040,.034),seg=14,rings=9),hexc('FFD35C'),'x'); D['basbousa']=d
def star(cx,cz,R,r=.5): return [(cx+(R if i%2==0 else R*r)*math.sin(math.pi*i/5),cz+(R if i%2==0 else R*r)*math.cos(math.pi*i/5)) for i in range(10)]
d=Mesh(); wing(d,.90,hexc('2F6FB5'),hexc('FFF3DC')); flatpoly(star(0,.43,.125),.872,.05,hexc('FFD35C'),d); D['salem']=d
d=Mesh(); wing(d,.90,hexc('322724'),hexc('E8A766'))
for k,z in enumerate((.375,.475)): 
    for s in (1,-1): d.add(*tube([(0,.895,z+.045),(s*.115,.885,z-.045)],[.026,.026],seg=12,sub=1,flat=.7,caps=3),hexc('322724'),'x')
for k,y in enumerate((-.86,-.74)):
    for s in (1,-1): d.add(*tube([(0,y-.05,.475+.035*k),(s*.13,y+.05,.462+.035*k)],[.024,.024],seg=12,sub=1,flat=.7,caps=3),hexc('322724'),'x')
D['omar']=d
# ---- items
I={}
c=Mesh(); prof=[(.27,-.17),(.29,-.175),(.30,-.16),(.29,-.145),(.285,-.13),(.285,.13),(.29,.145),(.30,.16),(.29,.175),(.27,.17),(.25,.155),(.003,.155)]
c.add(*lathe(prof,seg=40),lambda p:METAL if abs(p.z)>.132 or math.hypot(p.x,p.y)<.27 else mix(hexc('2FA7B5'),hexc('FFF3DC'),1 if abs(p.z)<.035 else 0),'x'); f=.62
c.add(*ellipsoid((.02,-.288,0),(.105,.014,.062),seg=20,rings=10),hexc('FF8A3D'),'x'); c.add(*ellipsoid((-.105,-.283,0),(.040,.014,.058),seg=14,rings=8),hexc('FF8A3D'),'x'); c.add(*torus((.0,.06,.175),.045,.013,seg=20,sec=8),hexc('E8B64C'),'x'); I['Item_Tuna']=c
b=Mesh()
def cubeside(v):
    v=v.copy(); k=max(abs(v.x),abs(v.y),abs(v.z)); q=Vector((v.x/k,v.y/k,v.z/k)); c=Vector([max(-.74,min(.74,x)) for x in q]); return c+(q-c).normalized()*.26 if (q-c).length>1e-6 else q
def boxc(p):
    q=sorted((abs(p.x),abs(p.y),abs(p.z)))[1]; return mix(hexc('FF8A3D'),hexc('FFE08A'),sst(.255,.262,q))
b.add(*ellipsoid((0,0,0),(.36,.36,.36),seg=56,rings=40,shape=cubeside),boxc,'x')
for k in range(4):
    R=Matrix.Rotation(k*math.pi/2,3,'Z')
    for (x,z,r1,r2) in ((0,-.05,.095,.075),(-.115,.045,.038,.050),(-.045,.105,.038,.050),(.045,.105,.038,.050),(.115,.045,.038,.050)): b.add(*ellipsoid(R@Vector((x,-.352,z)),(r1,.028,r2),rot=R,seg=16,rings=9),hexc('FFFFFF'),'x')
I['Item_Box']=b
# ---- track side
g=Mesh(); W=6.9
def striped(p): return mix(hexc('FF6B6B'),hexc('FFF6E8'),sst(-.12,.12,math.sin(p.z*5)))
for s in (1,-1): g.add(*tube([(s*W,0,-.1),(s*W,0,2.6),(s*W,0,5.6)],[.20,.17,.17],seg=20,sub=14),striped,'x'); g.add(*ellipsoid((s*W,0,.10),(.46,.46,.26),seg=24,rings=12),hexc('E8B64C'),'x'); g.add(*ellipsoid((s*W,0,5.75),(.27,.27,.27),seg=20,rings=12),hexc('FFC63D'),'x')
nx,nz,x0,z0,cw=32,4,-6.7,4.10,13.4/32
for i in range(nx):
    for j in range(nz):
        def bow(x): return .55*(1-(x/6.7)**2)
        xa,xb=x0+i*cw,x0+(i+1)*cw; ca=hexc('FFF6E8') if (i+j)%2 else hexc('3A2C40'); ch=.34
        for y,o in ((-.09,1),(.09,-1)):
            q=[(xa,y,z0+j*ch+bow(xa)),(xb,y,z0+j*ch+bow(xb)),(xb,y,z0+(j+1)*ch+bow(xb)),(xa,y,z0+(j+1)*ch+bow(xa))]; g.add(q,[(0,1,2,3)] if o>0 else [(3,2,1,0)],ca,'x')
for zz in (0,nz*.34): g.add(*tube([(x0+k*1.34,0,z0+zz+.55*(1-((x0+k*1.34)/6.7)**2)) for k in range(11)],[.115,.115],seg=14,sub=4),hexc('FF8A3D'),'x')
for s in (1,-1): g.add(*ellipsoid((s*4.4,0,z0+nz*.34+.62),(.0001,.0001,.0001),seg=6,rings=4),(1,1,1),'x')
def earbig(s):
    def sh(v): v=v.copy(); k=1-.80*max(0,v.z); v.x*=k; v.y*=k; return v
    R=Matrix.Rotation(math.radians(14*s),3,'Y'); g.add(*ellipsoid((s*3.6,0,z0+nz*.34+.70),(.78,.22,.95),rot=R,seg=28,rings=18,shape=sh),hexc('F6A04D'),'x')
    for y in (-.13,.13): g.add(*ellipsoid((s*3.6,y,z0+nz*.34+.62),(.46,.13,.66),rot=R,seg=24,rings=14,shape=sh),hexc('F7A3A8'),'x')
earbig(1); earbig(-1); I['Kart_Gantry']=g
s=Mesh()
for x in (.95,-.95): s.add(*tube([(x,0,-.1),(x,0,1.25)],[.055,.05],seg=10,sub=2),hexc('8A5A3C'),'x')
def sign(p):
    a=(p.x*1.0+abs(p.z-1.05)*.95)/.62; return mix(hexc('FF6B6B'),hexc('FFF6E8'),1 if (a%1)<.5 else 0)
vs=[];fs=[]; N,Mz=80,16
for sd,y in ((0,-.055),(1,.055)):
    o=len(vs)
    for i in range(N+1):
        for j in range(Mz+1): vs.append((-1.25+2.5*i/N,y,.68+.74*j/Mz))
    for i in range(N):
        for j in range(Mz): a=o+i*(Mz+1)+j; q=(a,a+Mz+1,a+Mz+2,a+1); fs.append(q if sd==0 else q[::-1])
_add(s,vs,fs,sign,'x'); s.add(*tube([(-1.25,0,.66),(1.25,0,.66)],[.075,.075],seg=12,sub=4),hexc('3A2C40'),'x'); s.add(*tube([(-1.25,0,1.44),(1.25,0,1.44)],[.075,.075],seg=12,sub=4),hexc('3A2C40'),'x'); I['Kart_Sign']=s
t=Mesh()
for k,c in enumerate((hexc('FFF3DC'),hexc('FF6B6B'),hexc('FFF3DC'))): t.add(*torus((0,0,.13+k*.25),.27,.135,seg=30,sec=12),lambda p,c=c:c,'x')
I['Kart_Tyres']=t

SPEC={'cat':('FF8A3D','2FB5AC'),'basbousa':('FF6F91','FFD35C'),'salem':('3E8FE0','FFC63D'),'omar':('E0A05C','3A2C2A')}
if 'preview' not in argv:
    P,A,T=kart(); M={'Kart_Paint':P,'Kart_Accent':A,'Kart_Trim':T,'Kart_WheelF':wheel(.235,.21),'Kart_WheelR':wheel(.275,.27),'Kart_Steer':steering(),**{'Kart_Deco_'+k:v for k,v in D.items()},**I}
    obs={n:m.build(n,None,.6) for n,m in M.items()}; print('TRIS',{n:sum(len(p.vertices)-2 for p in o.data.polygons) for n,o in obs.items()})
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'Karts.blend')); os.makedirs(FBX,exist_ok=True); export(os.path.join(FBX,'Karts.fbx'),list(obs.values()))
else:
    for i,(n,(a,b)) in enumerate(SPEC.items()):
        for r,(yaw,oy) in enumerate(((35,0),(215,0))):
            M=[*kart(hexc(a),hexc(b)),D[n]]; e=bpy.data.objects.new('e',None); bpy.context.scene.collection.objects.link(e); L=[m.build('k',None,.35) for m in M]
            for s in (1,-1):
                w=wheel(.235,.21).build('w'); w.location=(s*.52,-.60,.235); L.append(w); w=wheel(.275,.27).build('w'); w.location=(s*.55,.56,.275); L.append(w)
            w=steering().build('s'); w.location=(0,-.17,.62); w.rotation_euler=(math.radians(-28),0,0); L.append(w)
            for o in L: o.parent=e
            e.rotation_euler=(0,0,math.radians(-yaw)); e.location=(i*2.5,0,-r*2.1)
    for i,n in enumerate(I):
        o=I[n].build(n); sc={'Kart_Gantry':.13,'Kart_Sign':.7}.get(n,1.6); o.scale=(sc,)*3; o.location=(i*2.0-.4,0,-4.2); o.rotation_euler=(0,0,math.radians(-25))
    area((-4,-12,10),2600,5,(1,.95,.86),(3.7,0,-1)); area((16,-8,3),900,5,(.75,.87,1),(3.7,0,-1)); co=setup_preview((1700,1130),32,50); co.data.type='ORTHO'; co.data.ortho_scale=10.2; shoot(co,(3.7,-20,6),(3.7,0,-1.55),os.path.join(OUT,'renders','karts.png'))

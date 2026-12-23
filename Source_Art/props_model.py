"""World props for Pogo Cat (Blender 5.1).  blender -b -P props_model.py -- <out_dir> <fbx_dir> [preview]"""
import sys, os, random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pogo_mesh import *
argv=sys.argv[sys.argv.index('--')+1:]; OUT,FBX=argv[0],argv[1]
reset(); scene=bpy.context.scene
def noise(p,s=0): return (math.sin(p.x*5.1+s)+math.sin(p.y*4.7+s*1.7)+math.sin(p.z*5.6+s*2.3)+math.sin((p.x+p.y+p.z)*3.3+s*.7))/4
def blob(c,r,cols,seed=0,bump=.10,seg=22,rings=14,flat=0):
    vs,fs=ellipsoid((0,0,0),(1,1,1),seg=seg,rings=rings); C=Vector(c); out=[]
    for v in vs:
        k=1+bump*noise(v*1.3,seed); q=Vector((v.x*r[0]*k,v.y*r[1]*k,v.z*r[2]*k))
        if flat and q.z<0: q.z*=flat
        out.append(C+q)
    lo,hi=C.z-r[2],C.z+r[2]
    return out,fs,(lambda p:mix(cols[0],cols[1],sst(lo,hi,p.z+.12*r[2]*noise(p*2,seed))))
P={}
def add(m,g): m.add(g[0],g[1],g[2],'x')
BARK=(hexc('8A5A3C'),hexc('A9744E'))
def trunk(m,h,r,lean=(0,0),col=BARK): m.add(*tube([(0,0,-.05),(lean[0]*.4,lean[1]*.4,h*.5),(lean[0],lean[1],h)],[r*1.5,r,r*.8],seg=12,sub=5,caps=2),lambda p:mix(col[0],col[1],sst(0,h,p.z)),'x')
# round tree / blossom tree / autumn tree share geometry, differ in colour
for name,c in (('Tree',('3E9E5B','A5DC6A')),('Blossom',('E9739A','FFD0DD')),('Maple',('E0643A','FFC766')),('NightTree',('2F6E8E','6FD6C4'))):
    m=Mesh(); col=(hexc(c[0]),hexc(c[1])); trunk(m,.95,.085,(.05,.02))
    add(m,blob((.05,.02,1.38),(.56,.54,.50),col,1)); add(m,blob((-.36,.10,1.12),(.33,.32,.29),col,2)); add(m,blob((.40,-.12,1.10),(.31,.30,.27),col,3)); P[name]=m
def pine(cols,snow):
    m=Mesh(); trunk(m,.5,.08)
    for i,(z,r,h) in enumerate(((.34,.56,.62),(.74,.45,.56),(1.10,.33,.52))):
        prof=[(r*.55,z+.03),(r*.97,z-.02),(r,z+.03),(r*.62,z+h*.42),(r*.26,z+h*.80),(.03,z+h)]
        m.add(*lathe(prof,seg=18),lambda p,z=z,h=h,r=r:mix(mix(cols[0],cols[1],sst(z,z+h,p.z)),(1,1,1) if snow else cols[1],sst(z+h*.30,z+h*.42,p.z+.03*math.sin(9*math.atan2(p.y,p.x)))),'x')
    return m
P['Pine']=pine((hexc('2E7D6B'),hexc('6CC29A')),False); P['SnowPine']=pine((hexc('3A8096'),hexc('6FBBC4')),True)
for k in range(4):
    random.seed(k+3); m=Mesh(); n=(6,5,7,4)[k]
    for i in range(n):
        t=(i/(n-1)-.5)*2; r=(.95-.42*abs(t))*random.uniform(.82,1.12)
        add(m,blob((t*1.75,random.uniform(-.35,.35),random.uniform(-.05,.18)+(1-abs(t))*.25),(r,r*.86,r*.78),(hexc('BFD3F2'),hexc('FFFFFF')),i+k*7,.07,seg=24,rings=16,flat=.45))
    P[f'Cloud{k+1}']=m
m=Mesh()
for i in range(9):
    a=i*2.4; r=.05+.045*(i%3); x,y=r*math.cos(a),r*math.sin(a); h=.16+.05*(i%4)
    m.add(*tube([(x,y,-.02),(x*1.25,y*1.25,h*.6),(x*1.9,y*1.9,h)],[.016,.012,.003],seg=6,sub=3,caps=1),lambda p,h=h:mix(hexc('4FA653'),hexc('B9E87A'),sst(0,h,p.z)),'x')
P['Grass']=m
for name,c in (('FlowerA','FFFFFF'),('FlowerB','FF9DB8'),('FlowerC','FFD35C')):
    m=Mesh(); cc=hexc(c)
    m.add(*tube([(0,0,-.02),(.01,0,.10),(0,.0,.19)],[.009,.008,.008],seg=6,sub=3,caps=1),hexc('5DB35A'),'x')
    for i in range(5): a=2*math.pi*i/5; m.add(*ellipsoid((.043*math.cos(a),.043*math.sin(a),.20),(.034,.034,.013),seg=12,rings=7),cc,'x')
    m.add(*ellipsoid((0,0,.207),(.025,.025,.016),seg=12,rings=7),hexc('F7B733') if c!='FFD35C' else hexc('E07A3A'),'x'); P[name]=m
for k in range(2):
    m=Mesh(); add(m,blob((0,0,.12),(.30,.25,.24),(hexc('8D93A8'),hexc('CDD3E0')),k*3+1,.22,seg=12,rings=8)); add(m,blob((.26,.10,.06),(.16,.14,.13),(hexc('868CA2'),hexc('BFC6D6')),k*5+2,.22,seg=10,rings=7)); P[f'Rock{k+1}']=m
# spring mushroom (radius 1, top at z=0): trampoline pad
m=Mesh(); prof=[(.0,-.0),(.45,-.01),(.80,-.06),(.97,-.17),(1.0,-.27),(.95,-.35),(.70,-.36),(.30,-.34)][::-1]
def capc(p):
    a=math.atan2(p.y,p.x); r=math.hypot(p.x,p.y); c=mix(hexc('E33D5B'),hexc('FF6F7F'),sst(-.3,0,p.z))
    if p.z<-.345: return hexc('FFE9D2')
    for i in range(6):
        aa=i*math.pi/3+.3; d=math.hypot(p.x-.66*math.cos(aa),p.y-.66*math.sin(aa)); c=mix(c,(1,1,1),sst(.17,.145,d))
    return mix(c,(1,1,1),sst(.25,.225,r))
rings=[]; N=40
fine=[]
for i in range(len(prof)-1):
    for t in range(8): fine.append((prof[i][0]+(prof[i+1][0]-prof[i][0])*t/8,prof[i][1]+(prof[i+1][1]-prof[i][1])*t/8))
fine.append((.004,0)); m.add(*lathe(fine,seg=72),capc,'x')
m.add(*tube([(0,0,-.30),(0,0,-.8),(.03,0,-1.35)],[.34,.27,.42],seg=20,sub=5),lambda p:mix(hexc('E9CDB0'),hexc('FFF4E4'),sst(-1.4,-.4,p.z)),'x'); P['Mushroom']=m
# finish: striped arch with golden bell
arch=Mesh(); R=1.35
ap=[(-R,0,-.05),(-R,0,.7),(-R,0,1.5)]+[(-R*math.cos(math.pi*k/10),0,1.75+R*.80*math.sin(math.pi*k/10)) for k in range(11)]+[(R,0,1.5),(R,0,.7),(R,0,-.05)]
def archc(p):
    a=math.atan2(p.z-1.75,p.x) if p.z>1.75 else 0; s=(p.z if p.z<=1.75 else 1.75+a*1.2 if p.x>0 else 1.75+(math.pi-a)*1.2); return mix(hexc('FF6B6B'),hexc('FFF6E8'),sst(-.12,.12,math.sin(s*7.0)))
arch.add(*tube(ap,[.105,.105],seg=18,sub=12),archc,'x')
for s in (1,-1): arch.add(*ellipsoid((s*R,0,.03),(.23,.23,.13),seg=22,rings=12),hexc('E8B64C'),'x')
arch.add(*tube([(0,0,2.80),(0,0,2.55)],[.022,.022],seg=8,sub=2),hexc('B98A3C'),'x')
for i in range(5):
    a=math.radians(90+(i-2)*36); arch.add(*ellipsoid((.0+.10*math.cos(a)*1.5,-.13,2.86+.10*math.sin(a)*1.5),(.05,.03,.05),seg=12,rings=8),hexc('FFD35C'),'x')
arch.add(*ellipsoid((0,-.13,2.84),(.105,.045,.09),seg=20,rings=12),hexc('FFD35C'),'x'); P['GoalArch']=arch
bell=Mesh(); bell.add(*lathe([(.30,-.52),(.335,-.55),(.34,-.52),(.27,-.42),(.225,-.28),(.20,-.15),(.13,-.05),(.05,-.01),(.005,0)],seg=40),lambda p:mix(hexc('E09A2B'),hexc('FFE07A'),sst(-.55,-.02,p.z)),'x')
bell.add(*ellipsoid((0,0,-.57),(.075,.075,.075),seg=18,rings=12),hexc('C9772B'),'x'); bell.add(*torus((0,0,.03),.05,.016,rot=Matrix.Rotation(math.pi/2,3,'X'),seg=20,sec=8),hexc('E8B64C'),'x'); P['GoalBell']=bell
cu=Mesh()
def cush(v):
    v=v.copy(); a=math.atan2(v.y,v.x); v.x*=1+.03*math.cos(8*a); v.y*=1+.03*math.cos(8*a); return v
cu.add(*ellipsoid((0,0,.0),(1,1,.13),seg=64,rings=20,shape=cush),lambda p:mix(hexc('C94F7C'),hexc('FF8FB0'),sst(-.1,.12,p.z)),'x'); cu.add(*torus((0,0,.0),.99,.035,seg=64,sec=10),hexc('FFD35C'),'x'); P['GoalCushion']=cu
# checkpoint
pole=Mesh(); pole.add(*tube([(0,0,-.05),(0,0,1),(0,0,1.95)],[.035,.032,.028],seg=12,sub=3),lambda p:mix(hexc('FFF6E8'),hexc('8A5A3C'),sst(.0,-.0001,math.sin(p.z*0)-.5)),'x')
pole.add(*ellipsoid((0,0,1.99),(.06,.06,.06),seg=16,rings=10),hexc('FFD35C'),'x'); pole.add(*lathe([(.17,-.04),(.17,.03),(.13,.07),(.05,.08)],seg=20),hexc('B98A63'),'x'); P['FlagPole']=pole
fl=Mesh(); vs=[];fs=[]; nx,nz=30,20
def paw(x,z):
    d=min(math.hypot((x-.36)/1.15,(z+.33))-.085,*[math.hypot(x-px,z-pz)-.040 for px,pz in ((.235,-.245),(.31,-.185),(.41,-.185),(.485,-.245))]); return d
for side in (1,-1):
    o=len(vs)
    for i in range(nx+1):
        for k in range(nz+1):
            w=k/nz*2-1; x=.03+(.74-.13*(1-abs(w)))*i/nx; vs.append((x,side*.004,-.28+w*.27))
    for i in range(nx):
        for k in range(nz):
            a=o+i*(nz+1)+k; q=(a,a+nz+1,a+nz+2,a+1); fs.append(q if side<0 else q[::-1])
fl.add(vs,fs,lambda p:mix((1,1,1),hexc('B8C0D8'),sst(-.004,.010,paw(p.x,p.z))),'x'); P['Flag']=fl
# golden fish
f=Mesh()
def fishs(v): v=v.copy(); v.z*=1-.25*max(0,-v.x); return v
gold=lambda p:mix(hexc('F39A2B'),hexc('FFE27A'),sst(-.16,.15,p.z))
f.add(*ellipsoid((.03,0,0),(.25,.095,.16),seg=36,rings=24,shape=fishs),gold,'x')
for s in (1,-1):
    f.add(*tube([(-.18,0,0),(-.29,0,s*.08),(-.35,0,s*.16)],[.035,.060,.022],seg=14,sub=5,flat=.35),gold,'x'); f.add(*ellipsoid((.155,s*.076,.035),(.026,.016,.030),seg=16,rings=10),hexc('2B2140'),'x'); f.add(*ellipsoid((.163,s*.091,.046),(.009,.006,.010),seg=10,rings=6),(1,1,1),'x')
f.add(*tube([(-.06,0,.13),(.02,0,.20),(.10,0,.15)],[.012,.040,.012],seg=12,sub=5,flat=.4),gold,'x'); P['Fish']=f
# yarn ball (radius 1)
y=Mesh(); y.add(*ellipsoid((0,0,0),(.965,.965,.965),seg=40,rings=26),hexc('6C4FB8'),'x'); random.seed(4)
for k in range(13):
    R3=Quaternion((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized().to_matrix(); off=random.uniform(-.35,.35)
    for j in (-1,0,1): o=off+j*.115; y.add(*torus(R3@Vector((0,0,o)),math.sqrt(max(.1,.965-o*o)),.055,rot=R3,seg=44,sec=8),mix(hexc('8E6BE0'),hexc('C3A6FF'),random.random()),'x')
P['Yarn']=y
cr=Mesh()
for i,(x,yy,h,r,l) in enumerate(((0,0,.75,.15,0),(.18,.05,.48,.10,.22),(-.17,-.04,.40,.09,-.25),(.03,-.17,.30,.08,.1))):
    cr.add(*lathe([(r*.75,-.06),(r,h*.45),(r*.92,h*.72),(.004,h)],seg=6,c=(x,yy,0),rot=Matrix.Rotation(l,3,'Y')),lambda p,h=h:mix(hexc('5FA8E8'),hexc('E3F7FF'),sst(0,h,p.z)),'x')
P['Crystal']=cr
ba=Mesh()
def bal(v): v=v.copy(); k=1-.42*sst(-.1,-1,v.z); v.x*=k; v.y*=k; return v
ba.add(*ellipsoid((0,0,0),(1,1,1.15),seg=60,rings=32,shape=bal),lambda p:(lambda k:hexc(('FF7A6B','FFF3DC','4FC1C9','FFF3DC')[k%4]))(int((math.atan2(p.y,p.x)+math.pi)/(2*math.pi)*12-1e-6)),'x')
ba.add(*lathe([(.17,-1.92),(.22,-1.62),(.235,-1.60),(.235,-1.57),(.20,-1.57)],seg=14),hexc('A9744E'),'x')
for i in range(4): a=math.pi/4+i*math.pi/2; ba.add(*tube([(.2*math.cos(a),.2*math.sin(a),-1.6),(.50*math.cos(a),.50*math.sin(a),-.98)],[.012,.012],seg=6,sub=2,caps=1),hexc('6B4632'),'x')
P['Balloon']=ba
la=Mesh(); trunk(la,1.25,.035,(0,0),(hexc('4B4470'),hexc('6C659A'))); la.add(*ellipsoid((0,0,1.42),(.17,.17,.19),seg=22,rings=14),lambda p:mix(hexc('FFB84D'),hexc('FFF2B8'),sst(1.25,1.6,p.z)),'x'); la.add(*lathe([(.12,1.58),(.13,1.61),(.03,1.70)],seg=16),hexc('4B4470'),'x'); P['Lantern']=la
fan=Mesh()
for i in range(4):
    R=Matrix.Rotation(i*math.pi/2,3,'Y')@Matrix.Rotation(math.radians(24),3,'Z')
    fan.add(*ellipsoid(Matrix.Rotation(i*math.pi/2,3,'Y')@Vector((.10,0,.50)),(.17,.025,.44),rot=R,seg=24,rings=16),lambda p:mix(hexc('FF8A5C'),hexc('FFF3DC'),sst(.74,.79,p.length)),'x')
fan.add(*ellipsoid((0,-.03,0),(.13,.10,.13),seg=20,rings=12),hexc('FFD35C'),'x'); P['Fan']=fan

obs={n:m.build(n,None,.6) for n,m in P.items()}
print('TRIS',{n:sum(len(p.vertices)-2 for p in o.data.polygons) for n,o in obs.items()})
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'PogoCat_Props.blend'))
os.makedirs(FBX,exist_ok=True); export(os.path.join(FBX,'Props.fbx'),list(obs.values()))
if 'preview' in argv:
    names=list(obs); cols=9
    for i,n in enumerate(names):
        o=obs[n]; bb=[Vector(c) for c in o.bound_box]; lo=Vector([min(c[k] for c in bb) for k in range(3)]); hi=Vector([max(c[k] for c in bb) for k in range(3)]); s=1.5/max(hi-lo); mid=(lo+hi)/2
        o.scale=(s,)*3; o.location=Vector(((i%cols)*1.9,0,-(i//cols)*1.9))-mid*s
        if n=='Mushroom' or n=='GoalCushion': o.rotation_euler=(math.radians(35),0,0); o.location=Vector(((i%cols)*1.9,0,-(i//cols)*1.9))-Matrix.Rotation(math.radians(35),3,'X')@(mid*s)
    rows=(len(names)-1)//cols+1; c=((cols-1)*.95,0,-(rows-1)*.95)
    area((-4,-12,10),2600,5,(1,.95,.86),c); area((20,-8,2),900,5,(.75,.87,1),c)
    co=setup_preview((1500,int(1500*rows/cols)+30),32,50); co.data.type='ORTHO'; co.data.ortho_scale=cols*1.95
    shoot(co,(c[0],-20,c[2]),c,os.path.join(OUT,'renders','props.png'))

"""Pogo Cat hero character: mesh, vertex colours, rig, animation clips and the pogo stick, built from scratch (Blender 5.1).
   blender -b -P cat_model.py -- <out_dir> <fbx_dir> [preview]"""
import bpy, math, mathutils, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pogo_mesh import *
argv = sys.argv[sys.argv.index('--')+1:]
OUT, FBX = argv[0], argv[1]; PREVIEW = 'preview' in argv
reset(); scene = bpy.context.scene

# ------------------------------------------------------------------ layout (metres, cat looks towards -Y)
HC=Vector((0,.045,1.335)); HR=Vector((.285,.245,.235))
SH=(.125,.095,1.035); HOLD=[(.090,-.040,-.110),(-.010,-.067,.075)]                          # shoulder, and where both halves of the arm point when the paws hold the bar
_l=[math.sqrt(sum(c*c for c in d)) for d in HOLD]
def _go(p,d,l): k=l/math.sqrt(sum(c*c for c in d)); return tuple(a+b*k for a,b in zip(p,d))
EL=_go(SH,(.74,-.20,-.64),_l[0]); HA=_go(EL,(.66,-.38,-.65),_l[1])                                # modelled with a relaxed, nearly straight arm: a sharp elbow in the rest pose is what used to tear
HI=(.085,.125,.80); KN=(.145,.015,.715); FO=(.125,.0,.60)
TAIL=[(0,.235,.80),(0,.34,.79),(0,.43,.85),(0,.475,.95),(0,.465,1.06),(0,.49,1.16),(0,.55,1.23)]
SCA=[(.05,.17,1.13),(.09,.29,1.13),(.11,.41,1.09),(.12,.53,1.07)]
SCB=[(-.02,.18,1.12),(-.05,.28,1.08),(-.08,.37,1.01),(-.09,.45,.96)]
def mx(p): return (-p[0],p[1],p[2])

def head_shape(v):
    v=v.copy(); low=sst(.25,-.75,v.z)
    v.x*=1+.10*low*(1-abs(v.z)); v.y*=1-.05*low
    if v.z>0: v.z*=.96
    return v
def face(x,z,out=0.0):
    X=x/HR.x; Z=(z-HC.z)/HR.z; y=HC.y-HR.y*math.sqrt(max(.02,1-X*X-Z*Z)); n=Vector((X/HR.x,(y-HC.y)/HR.y**2,Z/HR.z)).normalized()
    return Vector((x,y,z))+n*out,n
def orient(n,roll=0):
    q=Vector((0,-1,0)).rotation_difference(n); return (q.to_matrix() @ Matrix.Rotation(roll,3,'Y'))

def head_col(p):
    d=p-HC; x,z=abs(d.x),d.z; front=sst(.02,-.08,d.y)
    c=ORANGE
    m=math.sqrt((x/.165)**2+((z+.115)/.115)**2); c=mix(c,CREAM,sst(1.06,.94,m)*front)
    b=math.sqrt(d.x**2/.00115+(z-.03)**2/.012); c=mix(c,CREAM,sst(1.1,.9,b)*front)
    top=sst(.115,.135,z)
    for cx,wd in ((0,.019),(.066,.016),(.125,.013)):
        c=mix(c,DEEP,top*sst(wd+.007,wd,abs(x-cx-.03*(d.y+.1)))*sst(.24,.12,d.y))
    for cz,wd in ((-.015,.014),(-.07,.013)):
        c=mix(c,DEEP,sst(.205,.222,x)*sst(wd+.007,wd,abs(z-cz-(x-.2)*.35)))
    bl=math.sqrt(((x-.178)/.048)**2+((z+.072)/.034)**2); c=mix(c,PINK,.62*sst(1.15,.35,bl)*front)
    return c
def body_col(p):
    c=ORANGE; f=sst(-.02,-.07,p.y-.13)*sst(.125,.105,abs(p.x)); c=mix(c,CREAM,f)
    if p.y>.10:
        for z0 in (.83,.92,1.01): c=mix(c,DEEP,sst(.021,.014,abs(p.z-z0-abs(p.x)*.35))*sst(.10,.14,p.y))
    return c
def limb_col(end,r=.075,stripes=()):
    end=Vector(end)
    def f(p):
        c=ORANGE
        for s in stripes: c=mix(c,DEEP,sst(.021,.014,abs((p-Vector(s)).length)-0.0)*.0)
        return mix(c,CREAM,sst(r+.012,r-.004,(p-end).length))
    return f

def body_w(p):
    t=sst(.80,.98,p.z); return {'pelvis':1-t,'chest':t}

def limb(pts,radii,names,seg=24,sub=10,blend=.062):
    """Arm or leg: every ring of the tube gets one weight, and a half-way bone (names[1]) carries the ring in the bend, so it stays round"""
    vs,fs=tube(pts,radii,seg=seg,sub=sub); path=catmull(pts,sub); cum=[0]
    for a,b in zip(path,path[1:]): cum.append(cum[-1]+(b-a).length)
    J=cum[sub]; n=len(path); W={}
    for i,p in enumerate(vs):
        k=min(n-1,max(0,i//seg-5)); u=(cum[k]-J)/blend; h=1-sst(0,1,abs(u)); W[tuple(round(c,6) for c in p)]={names[1]:h,(names[0] if u<0 else names[2]):1-h} if h<.9999 else {names[1]:1.0}
    return (vs,fs),(lambda p:W[tuple(round(c,6) for c in p)])
body=Mesh()
def bshape(v):
    v=v.copy(); k=1+.16*sst(.3,-.6,v.z)-.10*sst(.2,1,v.z); v.x*=k; v.y*=k; return v
body.add(*ellipsoid((0,.13,.935),(.158,.142,.222),seg=56,rings=40,shape=bshape),body_col,body_w)
body.add(*ellipsoid(HC,HR,seg=128,rings=84,shape=head_shape),head_col,'head')
for s,S in ((1,'L'),(-1,'R')):
    m=(lambda p:p) if s>0 else mx
    sh,el,ha=m(SH),m(EL),m(HA)
    g,w=limb([sh,el,ha],[.054,.0485,.046],[f'upperarm.{S}',f'elbow.{S}',f'lowerarm.{S}'],blend=.056); body.add(*g,limb_col(ha,.082),w)
    # paw: soft mitten with four toes, pink pads on the side that faces forward when the arm is up and holds the bar when it is bent
    d=(Vector(ha)-Vector(el)).normalized(); nz=Vector((0,-1,0)); nz=(nz-d*nz.dot(d)).normalized(); lat=nz.cross(d).normalized(); Q=Matrix((lat,nz,d)).transposed(); c0=Vector(ha)+d*.006
    body.add(*ellipsoid(c0,(.056,.048,.054),rot=Q,seg=32,rings=20),CREAM,f'hand.{S}')
    for t,o in ((-.036,.030),(-.0125,.042),(.0125,.042),(.036,.030)): body.add(*ellipsoid(c0+lat*t+d*o+nz*.006,(.0175,.024,.0225),rot=Q,seg=18,rings=12),CREAM,f'hand.{S}'); body.add(*ellipsoid(c0+lat*t+d*(o+.004)+nz*.0265,(.0085,.0050,.0100),rot=Q,seg=14,rings=8),PINK,f'hand.{S}')
    body.add(*ellipsoid(c0+nz*.0415-d*.010,(.0235,.0085,.0175),rot=Q,seg=20,rings=10),PINK,f'hand.{S}')
    hi,kn,fo=m(HI),m(KN),m(FO)
    g,w=limb([hi,kn,fo],[.074,.060,.046],[f'upperleg.{S}',f'knee.{S}',f'lowerleg.{S}'],blend=.066); body.add(*g,limb_col(fo,.075),w)
    fc=Vector(fo)+Vector((0,-.022,-.002))
    body.add(*ellipsoid(fc,(.058,.085,.043),seg=32,rings=18),lambda p:CREAM,f'foot.{S}')
    for t in (-.024,0,.024): body.add(*ellipsoid(fc+Vector((t,-.066,.002)),(.0185,.026,.026),seg=16,rings=10),CREAM,f'foot.{S}')
    # ears
    eb=Vector((s*.158,.06,1.475)); tip=Vector((s*.236,.055,1.665)); ax=(tip-eb); q=Vector((0,0,1)).rotation_difference(ax).to_matrix()
    def ear(v,k=1.0):
        v=v.copy(); t=(v.z+1)/2; w=max(0,1-t**2.0)**.62*min(1,t*8+.05); h=math.hypot(v.x,v.y)
        if h>1e-5: v.x*=w/h; v.y*=w/h
        return v
    def earcol(p):
        t=(p-eb).dot(ax)/ax.length_squared; return mix(ORANGE,DEEP,sst(.72,.86,t))
    body.add(*ellipsoid(eb+ax*.42,(.098,.050,.150),rot=q,seg=36,rings=36,shape=ear),earcol,f'ear.{S}')
    body.add(*ellipsoid(eb+ax*.40+Vector((0,-.021,0)),(.066,.036,.115),rot=q,seg=28,rings=30,shape=ear),PINK,f'ear.{S}')
    # muzzle + whiskers
    c,_=face(s*.040,1.243,-.006); body.add(*ellipsoid(c,(.056,.040,.043),seg=32,rings=20),CREAM,'head')
    for k,(dz,up) in enumerate(((.012,.03),(-.006,-.002),(-.022,-.035))):
        a,_=face(s*.098,1.245+dz,.004); body.add(*tube([a,a+Vector((s*.09,-.018,up*.6)),a+Vector((s*.185,.012,up*1.3-.01))],[.0034,.0028,.0009],seg=8,sub=5,caps=2),WHITE,'head')
c,_=face(0,1.222,-.004); body.add(*ellipsoid(c,(.046,.034,.030)),CREAM,'head')
def nose(v):
    v=v.copy(); v.x*=1.0+.42*v.z; return v
c,_=face(0,1.281,.026); body.add(*ellipsoid(c,(.0215,.0135,.0145),seg=24,rings=16,shape=nose),hexc('EE7E8C'),'head')
tw=chain([f'tail{i}' for i in range(1,7)],TAIL,.05)
def tail_col(p):
    c=ORANGE; ds=[((p-Vector(a)).length,i) for i,a in enumerate(catmull(TAIL,10))]; d,i=min(ds); t=i/60
    for k in (.22,.38,.54,.70): c=mix(c,DEEP,sst(.045,.033,abs(t-k)))
    return mix(c,CREAM,sst(.83,.87,t))
body.add(*tube(TAIL,[.034,.042,.044,.046,.050,.054,.040],seg=22,sub=10),tail_col,tw)

# goggles + scarf
gear=Mesh(); tilt=Matrix.Rotation(math.radians(-24),3,'X')
gear.add(*torus(HC+Vector((0,.012,.100)),.243,.0105,rot=tilt,scale=(1.05,.90,2.0),seg=72,sec=12),LEATHER,'head')
for s in (1,-1):
    g,n=face(s*.076,1.470,.037); q=orient(n).to_4x4().to_3x3(); lay=q@Matrix.Rotation(math.pi/2,3,'X')
    gear.add(*torus(g,.055,.0145,rot=lay,seg=36,sec=14),BRASS,'head')
    gear.add(*ellipsoid(g-n*.004,(.053,.015,.053),rot=q,seg=28,rings=16),lambda p,g=g:mix(hexc('6FE0DA'),hexc('1C8F96'),sst(.04,-.04,p.z-g.z+(p.x-g.x)*.4)),'head')
    gear.add(*ellipsoid(g+n*.0135+q@Vector((-.018,0,.020)),(.0125,.004,.0095),rot=q,seg=14,rings=10),WHITE,'head')
g,n=face(0,1.470,.040); gear.add(*tube([g+Vector((-.026,0,0)),g+Vector((.026,0,0))],[.010,.010],seg=12,sub=2),BRASS,'head')
def sc(p): return mix(RED,CREAM,sst(.010,.006,abs(((p.x*.6+p.z*1.2)*14)%1-.5)*.07)*0) if True else RED
gear.add(*torus((0,.10,1.108),.128,.040,rot=Matrix.Rotation(math.radians(8),3,'X'),scale=(1,.95,1.0),seg=56,sec=18),lambda p:mix(REDD,RED,sst(1.075,1.125,p.z)),'chest')
gear.add(*ellipsoid((.03,.225,1.115),(.040,.032,.036)),RED,'chest')
for nm,P in (('scarfA',SCA),('scarfB',SCB)):
    e=Vector(P[-1])
    gear.add(*tube(P,[.026,.042,.050,.052],seg=20,sub=8,flat=.26,caps=3),lambda p,e=e:mix(RED,CREAM,sst(.012,.008,abs((p-e).length-.055))),chain([f'{nm}{i}' for i in (1,2,3)],P,.05))

eyes=Mesh(); happy=Mesh(); dizzy=Mesh(); smile=Mesh(); mopen=Mesh()
for s,S in ((1,'L'),(-1,'R')):
    e,n=face(s*.112,1.330,-.002); q=orient(n)
    eyes.add(*ellipsoid(e,(.050,.017,.066),rot=q,seg=40,rings=28),lambda p,e=e:mix(hexc('231A38'),hexc('3E7F86'),sst(-.012,-.062,p.z-e.z)*.9),f'eye.{S}')
    eyes.add(*ellipsoid(e+n*.0135+q@Vector((-.013,0,.026)),(.0175,.006,.0205),rot=q,seg=20,rings=14),WHITE,f'eye.{S}')
    eyes.add(*ellipsoid(e+n*.0135+q@Vector((.017,0,-.027)),(.0085,.005,.0095),rot=q,seg=16,rings=10),WHITE,f'eye.{S}')
    arc=[face(s*.112+.048*math.cos(a),1.318+.046*math.sin(a),.003)[0] for a in [math.pi*k/8 for k in range(9)]]
    happy.add(*tube(arc,[.0095,.0125,.0095],seg=12,sub=3,caps=3),DARK,f'eye.{S}')
    for d in (1,-1):
        a,_=face(s*.112-.036,1.33-.036*d,.004); b,_=face(s*.112+.036,1.33+.036*d,.004); m0,_=face(s*.112,1.33,.006)
        dizzy.add(*tube([a,m0,b],[.0095,.0105,.0095],seg=12,sub=5,caps=3),DARK,f'eye.{S}')
    pts=[face(s*(.002+.036*t),1.246-.020*math.sin(math.pi*t*.92),.0375-.006*t)[0] for t in (0,.25,.5,.75,1)]
    smile.add(*tube(pts,[.0046,.0052,.0040],seg=10,sub=4,caps=3),DARK,'head')
mo,n=face(0,1.222,.022)
mopen.add(*ellipsoid(mo,(.031,.018,.030),rot=orient(n),seg=28,rings=18),hexc('7A2436'),'head')
mopen.add(*ellipsoid(mo+Vector((0,-.010,-.012)),(.020,.012,.013),seg=20,rings=12),hexc('F58C97'),'head')

# ------------------------------------------------------------------ rig
ad=bpy.data.armatures.new('CatRig'); arm=bpy.data.objects.new('CatRig',ad); scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
def bone(n,h,t,p=None):
    b=ad.edit_bones.new(n); b.head=h; b.tail=t; b.use_connect=False
    if p: b.parent=ad.edit_bones[p]
bone('root',(0,.12,.62),(0,.12,.72)); bone('pelvis',(0,.13,.80),(0,.13,.92),'root'); bone('chest',(0,.13,.93),(0,.11,1.08),'pelvis'); bone('head',(0,.09,1.12),(0,.06,1.40),'chest')
for s,S in ((1,'L'),(-1,'R')):
    m=(lambda p:p) if s>0 else mx
    bone(f'ear.{S}',(s*.158,.06,1.475),(s*.236,.055,1.665),'head'); e,n=face(s*.112,1.33); bone(f'eye.{S}',e,e+Vector((0,0,.05)),'head')
    bone(f'upperarm.{S}',m(SH),m(EL),'chest'); bone(f'lowerarm.{S}',m(EL),m(HA),f'upperarm.{S}'); bone(f'elbow.{S}',m(EL),m(HA),f'upperarm.{S}'); h=Vector(m(HA)); bone(f'hand.{S}',h,h+Vector((0,-.05,0)),f'lowerarm.{S}')
    bone(f'upperleg.{S}',m(HI),m(KN),'pelvis'); bone(f'lowerleg.{S}',m(KN),m(FO),f'upperleg.{S}'); bone(f'knee.{S}',m(KN),m(FO),f'upperleg.{S}'); f=Vector(m(FO)); bone(f'foot.{S}',f,f+Vector((0,-.06,0)),f'lowerleg.{S}')
for i in range(6): bone(f'tail{i+1}',TAIL[i],TAIL[i+1],f'tail{i}' if i else 'pelvis')
for nm,P in (('scarfA',SCA),('scarfB',SCB)):
    for i in range(3): bone(f'{nm}{i+1}',P[i],P[i+1],f'{nm}{i}' if i else 'chest')
bpy.ops.object.mode_set(mode='OBJECT')
objs={'Cat_Body':body.build('Cat_Body',arm,.75),'Cat_Gear':gear.build('Cat_Gear',arm,.5),'Cat_EyesOpen':eyes.build('Cat_EyesOpen',arm,.12),
 'Cat_EyesHappy':happy.build('Cat_EyesHappy',arm,.4),'Cat_EyesDizzy':dizzy.build('Cat_EyesDizzy',arm,.4),'Cat_MouthSmile':smile.build('Cat_MouthSmile',arm,.5),'Cat_MouthOpen':mopen.build('Cat_MouthOpen',arm,.4)}

# ------------------------------------------------------------------ pogo stick
STEEL=hexc('C9D4E3'); 
tubeM=Mesh()
tubeM.add(*lathe([(.028,.535),(.046,.535),(.050,.545),(.050,.585),(.044,.595),(.034,.60),(.034,.965),(.030,.98),(.012,.985)]),lambda p:BRASS if p.z<.597 else (CREAM if .74<p.z<.80 else TEAL),'x')
tubeM.add(*tube([(-.185,0,.558),(.185,0,.558)],[.019,.019],seg=16,sub=2),lambda p:LEATHER if abs(p.x)>.065 else BRASS,'x')
tubeM.add(*tube([(-.27,.012,1.005),(-.20,-.012,1.0),(-.09,-.004,.965),(0,0,.955),(.09,-.004,.965),(.20,-.012,1.0),(.27,.012,1.005)],[.0175]*7,seg=16,sub=8),lambda p:LEATHER if abs(p.x)>.135 else BRASS,'x')
for s in(1,-1): tubeM.add(*ellipsoid((s*.274,.012,1.005),(.012,.023,.023),seg=18,rings=12),RED,'x')
legM=Mesh()
legM.add(*lathe([(.020,.085),(.020,.555),(.012,.56)],seg=20),STEEL,'x')
legM.add(*lathe([(.030,.0),(.052,.004),(.060,.016),(.058,.040),(.044,.062),(.046,.070),(.056,.074),(.056,.092),(.046,.098),(.020,.099)]),lambda p:hexc('3A2D4F') if p.z<.066 else BRASS,'x')
coilM=Mesh(); N=7.5; pts=[(.041*math.cos(2*math.pi*N*t),.041*math.sin(2*math.pi*N*t),.106+(.530-.106)*t) for t in [i/170 for i in range(171)]]
coilM.add(*tube(pts,[.0088,.0088],seg=10,sub=1,caps=3),lambda p:hexc('F4F7FC'),'x')
pogo=[tubeM.build('Pogo_Tube',None,.35),legM.build('Pogo_Leg',None,.35),coilM.build('Pogo_Spring',None,.3)]
print('TRIS',{o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in list(objs.values())+pogo})


# ------------------------------------------------------------------ animation clips (30 fps, all loop)
scene.render.fps=30
pb=arm.pose.bones
for b in pb: b.rotation_mode='QUATERNION'
def rot(name,x=0,y=0,z=0):
    """Pose a bone by rotating it about world axes (degrees): x = nod, y = roll sideways, z = turn."""
    b=pb[name]; m=b.bone.matrix_local.to_3x3()
    r=(Matrix.Rotation(math.radians(z),3,'Z')@Matrix.Rotation(math.radians(y),3,'Y')@Matrix.Rotation(math.radians(x),3,'X'))
    b.rotation_quaternion=(m.inverted()@r@m).to_quaternion()
def loc(name,v):
    b=pb[name]; b.location=b.bone.matrix_local.to_3x3().inverted()@Vector(v)
def aim_arm(n,up,low,chest=(0,0,0)):
    """Point upper and lower arm along world directions, whatever the rest pose is."""
    def q3(e): return (Matrix.Rotation(math.radians(e[2]),3,'Z')@Matrix.Rotation(math.radians(e[1]),3,'Y')@Matrix.Rotation(math.radians(e[0]),3,'X')).to_quaternion()
    par=q3(chest)
    for bn,d in ((f'upperarm.{n}',up),(f'lowerarm.{n}',low)):
        b=pb[bn]; m=b.bone.matrix_local.to_3x3(); rest=(b.bone.tail_local-b.bone.head_local).normalized()
        D=rest.rotation_difference(Vector(d).normalized()); own=(par.inverted()@D).to_matrix(); b.rotation_quaternion=(m.inverted()@own@m).to_quaternion(); par=D
def clip(name,frames,fn,step=2):
    act=bpy.data.actions.new(name); act.use_fake_user=True
    if arm.animation_data is None: arm.animation_data_create()
    arm.animation_data.action=act
    for f in range(0,frames+1,step):
        for b in pb: b.rotation_quaternion=(1,0,0,0); b.location=(0,0,0); b.scale=(1,1,1)
        for s_,n in ((1,'L'),(-1,'R')): aim_arm(n,*[(s_*d[0],d[1],d[2]) for d in HOLD])
        fn(2*math.pi*f/frames)
        for n in 'LR':
            for h,l in (('elbow.','lowerarm.'),('knee.','lowerleg.')): pb[h+n].rotation_quaternion=mathutils.Quaternion((1,0,0,0)).slerp(pb[l+n].rotation_quaternion,.5)
        for b in pb:
            b.keyframe_insert('rotation_quaternion',frame=f); b.keyframe_insert('location',frame=f); b.keyframe_insert('scale',frame=f)
    act.use_frame_range=True; act.frame_start=0; act.frame_end=frames
S,C=math.sin,math.cos
def tail(a,k,ph,lift=0):
    for i in range(1,7): rot(f'tail{i}',x=lift,z=a*S(k*ph-.55*i),y=a*.4*S(k*ph-.55*i))
def ride(t):
    pb['chest'].scale=(1+.012*S(t),)*3; rot('head',x=1.5*S(t),y=1.5*S(t+1)); tail(7,1,t)
    tw=max(0,S(3*t))**8*(1 if t>4 else 0); rot('ear.L',y=10*tw); rot('ear.R',y=-3*max(0,S(t))**6)
def victory(t):
    loc('pelvis',(0,0,.035*abs(S(2*t)))); rot('chest',y=7*S(t),x=-6); rot('head',y=-13*S(t),x=-9)
    for s,n in ((1,'L'),(-1,'R')):
        k=S(2*t+(0 if s>0 else math.pi)); aim_arm(n,(s*(.95-.15*k),-.25,.55+.25*k),(s*(.35-.25*k),-.30,.95),(-6,7*S(t),0)); rot(f'ear.{n}',y=s*(4+6*S(2*t)))
        rot(f'upperleg.{n}',x=10*k)
    tail(24,2,t,-4)
def fall(t):
    rot('chest',x=-12+5*S(2*t)); rot('head',x=-16+6*S(2*t),y=6*S(t))
    for s,n in ((1,'L'),(-1,'R')):
        ph=2*t+(0 if s>0 else 2.2); aim_arm(n,(s*.9,-.35*C(ph),.15+.55*S(ph)),(s*.75,-.45*C(ph+.7),.35+.75*S(ph+.7)),(-12+5*S(2*t),0,0))
        rot(f'upperleg.{n}',x=34*S(ph),y=-s*14); rot(f'lowerleg.{n}',x=-24-20*S(ph+.8)); rot(f'ear.{n}',x=-10,y=s*14)
    tail(26,2,t,8)
def sad(t):
    rot('chest',x=9+1.5*S(t)); rot('head',x=22+2*S(t),y=3*S(t)); 
    for s,n in ((1,'L'),(-1,'R')): rot(f'ear.{n}',y=s*(46+3*S(t)),x=10)
    for i in range(1,7): rot(f'tail{i}',x=-13 if i<5 else 4,z=2*S(t-i*.5))
def wave(t):
    rot('chest',y=-3+2*S(t)); rot('head',y=9+3*S(t),x=-4); aim_arm('L',(.95,-.30,.35),(.30+.45*S(3*t),-.25,.95),(0,-3+2*S(t),0)); tail(13,1,t); rot('ear.R',y=-5*S(2*t))
clip('Ride',60,ride); clip('Victory',40,victory); clip('Fall',24,fall); clip('Sad',60,sad); clip('Wave',60,wave)
arm.animation_data.action=bpy.data.actions['Ride']
os.makedirs(FBX,exist_ok=True)
export(os.path.join(FBX,'Cat.fbx'),[arm]+list(objs.values()),anim=True)
export(os.path.join(FBX,'Pogo.fbx'),pogo)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'PogoCat_Character.blend'))


if PREVIEW:
    for n in ('Cat_EyesHappy','Cat_EyesDizzy','Cat_MouthOpen'): objs[n].hide_render=True
    area((-2.2,-2.6,3.2),190,1.6,(1,.93,.82)); area((2.6,-1.2,1.6),45,2,(.7,.85,1)); area((.8,2.6,2.6),150,1.2,(1,.8,.7))
    co=setup_preview((520,680),32)
    def show(open_,happy_): 
        objs['Cat_EyesOpen'].hide_render=happy_; objs['Cat_EyesHappy'].hide_render=not happy_; objs['Cat_MouthSmile'].hide_render=open_; objs['Cat_MouthOpen'].hide_render=not open_
    for nm,f,o,h in (('Ride',10,False,False),('Victory',6,True,True),('Fall',4,True,False),('Sad',0,False,False),('Wave',12,True,True)):
        arm.animation_data.action=bpy.data.actions[nm]; scene.frame_set(f); show(o,h)
        shoot(co,(-1.3,-3.3,1.45),(0,.05,.92),os.path.join(OUT,'renders',f'pose_{nm}.png'))

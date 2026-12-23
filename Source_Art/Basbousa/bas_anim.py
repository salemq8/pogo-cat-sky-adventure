"""Basbousa, step 9: animation clips at 30 fps. Run by bas_build.py. Angles: x = nod, y = lean to her left, z = turn to her left."""
SH_=type("J",(),dict(np.load(B("joints.npz"))))
S,C=math.sin,math.cos; RM={n:Matrix(arm.data.bones[n].matrix_local.to_3x3()) for n in BL}; HD={n:Vector(BN[n][0]) for n in BL}; PA={n:BN[n][2] for n in BL}; pb=arm.pose.bones
for b in pb: b.rotation_mode='QUATERNION'
def E(x=0,y=0,z=0): return Matrix.Rotation(math.radians(z),3,'Z')@Matrix.Rotation(math.radians(y),3,'Y')@Matrix.Rotation(math.radians(x),3,'X')
def frame(d,back): X=Vector(d).normalized(); Z=Vector(back); Z=(Z-X*Z.dot(X)).normalized(); return Matrix((X,Z.cross(X),Z)).transposed()
def mv(v,s): return Vector((v[0]*s,v[1],v[2]))
U1={k:mv(SH_.U1,s) for s,k in ((1,'.L'),(-1,'.R'))}; U2={k:mv(SH_.U2,s) for s,k in ((1,'.L'),(-1,'.R'))}; HBK={k:mv(SH_.HB,s) for s,k in ((1,'.L'),(-1,'.R'))}; REST={k:frame(U2[k],HBK[k]) for k in U2}
def ss(a,b,x): x=max(0,min(1,(x-a)/(b-a))); return x*x*(3-2*x)
def env(u,a,b,c,d): return ss(a,b,u)*(1-ss(c,d,u))
def lerp(a,b,t): return Vector(a).lerp(Vector(b),t)
class Pose:
    def __init__(s): s.D={}; s.off={}; s.scale={}
    def d(s,n): return s.D[n] if n in s.D else (s.d(PA[n]) if PA[n] else Matrix.Identity(3))
    def pos(s,n):
        p=PA[n]; o=s.off.get(n,Vector()); return HD[n]+o if p is None else s.pos(p)+s.d(p)@(HD[n]-HD[p]+o)
    def turn(s,n,x=0,y=0,z=0): s.D[n]=(s.d(PA[n]) if PA[n] else Matrix.Identity(3))@E(x,y,z)
    def limb(s,a,b,c,target,pole):
        A=s.pos(a); l1=(HD[b]-HD[a]+s.off.get(b,Vector())).length; l2=(HD[c]-HD[b]+s.off.get(c,Vector())).length; v=Vector(target)-A; d=max(abs(l1-l2)+.002,min(v.length,l1+l2-.002)); v.normalize(); n=Vector(pole); n=(n-v*n.dot(v)).normalized(); k=(l1*l1+d*d-l2*l2)/(2*l1*d); e=v*(k*l1)+n*(math.sqrt(max(0,1-k*k))*l1); return e.normalized(),(v*d-e).normalized()
    def arm(s,K_,up=None,low=None,finger=None,back=None,wrist=None,pole=None,curl=10,twist=.6,stretch=0):
        if stretch: s.off['upperarm'+K_]=Vector((0,-.1,1)).normalized()*stretch*.25; s.off['lowerarm'+K_]=U1[K_]*stretch*.38; s.off['hand'+K_]=U2[K_]*stretch*.37
        if wrist is not None: up,low=s.limb('upperarm'+K_,'lowerarm'+K_,'hand'+K_,wrist,pole)
        up,low=Vector(up).normalized(),Vector(low).normalized(); Q=s.d('chest'); U=(Q@U1[K_]).rotation_difference(up).to_matrix()@Q; s.D['upperarm'+K_]=U; N=(U@U2[K_]).rotation_difference(low).to_matrix()@U; bk=Vector(back).normalized() if back is not None else N@HBK[K_]
        s.D['lowerarm'+K_]=frame(low,(N@HBK[K_])*(1-twist)+bk*twist)@REST[K_].transposed(); Hn=frame(finger if finger is not None else low,bk)@REST[K_].transposed(); s.D['hand'+K_]=Hn; s.D['toes'+K_]=Hn@Matrix.Rotation(math.radians(curl),3,REST[K_].col[1])
    def leg(s,K_,foot,toe=0,pole=None,roll=0):
        sg=1 if K_=='.L' else -1; u,l=s.limb('upperleg'+K_,'lowerleg'+K_,'foot'+K_,foot,pole or (sg*.45,-1,0)); P=s.d('pelvis'); r1=(HD['lowerleg'+K_]-HD['upperleg'+K_]).normalized(); A=(P@r1).rotation_difference(u).to_matrix()@P; s.D['upperleg'+K_]=A; r2=(HD['foot'+K_]-HD['lowerleg'+K_]).normalized(); s.D['lowerleg'+K_]=(A@r2).rotation_difference(l).to_matrix()@A; s.D['foot'+K_]=E(toe,roll*sg,0)
    def tail(s,a,ph,k=1,lift=0,side=0,curl=0):
        for i in range(1,8): w=.35+.65*(i/7); s.turn(f'tail{i}',x=lift*(1.4 if i<3 else .6)+curl*(i>4),z=side+a*w*S(k*ph-.62*i),y=a*.45*w*S(k*ph-.62*i))
    def ears(s,l=(0,0),r=None,z=0):
        r=r or l
        for sg,K_,(o,x) in ((1,'.L',l),(-1,'.R',r)): s.turn('ear'+K_,x=x,y=sg*o,z=sg*z); s.turn('eartip'+K_,x=x*.6,y=sg*o*.55)
    def apply(s,f):
        for n in BL:
            b=pb[n]; par=s.d(PA[n]) if PA[n] else Matrix.Identity(3); q=(RM[n].inverted()@par.inverted()@s.d(n)@RM[n]).to_quaternion(); o=LASTQ.get(n)
            if o is not None and o.dot(q)<0: q.negate()
            LASTQ[n]=q; b.rotation_quaternion=q; b.location=RM[n].inverted()@s.off.get(n,Vector()); k=s.scale.get(n,(1,1,1)); b.scale=k if isinstance(k,tuple) else (k,)*3
            b.keyframe_insert('rotation_quaternion',frame=f); b.keyframe_insert('location',frame=f); b.keyframe_insert('scale',frame=f)
LASTQ={}
def clip(name,frames,fn,step=2):
    act=bpy.data.actions.new(name); act.use_fake_user=True; LASTQ.clear()
    if arm.animation_data is None: arm.animation_data_create()
    arm.animation_data.action=act
    for f in range(0,frames+1,step): p=Pose(); fn(p,f/frames); p.apply(f)
    act.use_frame_range=True; act.frame_start=0; act.frame_end=frames
PI2=2*math.pi
def breathe(p,t,a=1): k=1+.016*a*S(t); p.scale['chest']=k; p.scale['head']=1/k
FOOT={'.L':Vector((.120,.032,.622)),'.R':Vector((-.120,.032,.622))}; STAND={'.L':HD['foot.L'].copy(),'.R':HD['foot.R'].copy()}; SG={'.L':1,'.R':-1}
def grip(p,K_,curl=44,dz=0): s=SG[K_]; p.arm(K_,wrist=(s*.198,.020,1.078+dz),pole=(s*.95,.30,-.55),finger=(0,-.94,-.34),back=(0,-.34,.94),curl=curl)
def pegs(p,toe=0):
    for K_ in SG: p.leg(K_,FOOT[K_],toe)
def rest_arm(p,K_,t=0,fwd=0,out=0): s=SG[K_]; p.arm(K_,up=(s*(.52+out+.02*S(t)),-.10-fwd,-.84),low=(s*(.30+.02*S(t)),-.52-fwd,-.80),finger=(s*.22,-.62-fwd,-.75),back=(s*.72,-.42,.55),curl=14)
def ride(p,u):                                                                                # on the stick, calm: breathing, tail swish, one ear flick
    t=PI2*u; tw=max(0,S(3*t))**8*(1 if t>4 else 0); p.off['pelvis']=Vector((0,0,.010+.003*S(t))); p.turn('pelvis',y=1.2*S(t)); p.turn('spine',x=1.5); p.turn('chest',x=1.5+1.0*S(t),y=-.8*S(t)); breathe(p,2*t); p.turn('head',x=-2+1.3*S(t),y=2.2*S(t+1),z=1.5*S(t)); p.tail(8,t,1); p.ears((11*tw,-3*tw),(0,0)); grip(p,'.L'); grip(p,'.R'); pegs(p)
def idle(p,u):                                                                                # standing on her own feet, hip out, a little sassy
    t=PI2*u; tw=max(0,S(4*t+.5))**10*(1 if u<.4 else 0); tw2=max(0,S(4*t+2.2))**10*(1 if u>.6 else 0); sw=S(t)
    p.off['pelvis']=Vector((.016*sw,0,-.006+.003*S(2*t))); p.turn('pelvis',y=3.5*sw); p.turn('spine',y=-4.5*sw,x=1*S(2*t)); p.turn('chest',x=-3-1.4*S(2*t),y=-2.0*sw,z=2*sw); breathe(p,2*t); p.turn('head',x=2.0+1.2*S(2*t+.6),y=5*S(t+.5),z=4*S(t-.4)); p.tail(13,t,1,side=0); p.ears((13*tw,-4*tw),(13*tw2,-4*tw2))
    rest_arm(p,'.L',2*t); rest_arm(p,'.R',2*t+.5)
    for K_ in SG: p.leg(K_,STAND[K_])
def shades(p,u):                                                                              # straightens her sunglasses with one paw, then looks pleased
    t=PI2*u; a=env(u,.06,.26,.66,.86); n=env(u,.26,.34,.56,.66)*S(PI2*4*(u-.26)); pl=env(u,.70,.82,.90,1.0); p.off['pelvis']=Vector((-.018*a,0,-.006)); p.turn('pelvis',y=-2*a); p.turn('spine',y=-5*a); p.turn('chest',x=-3+2*a,y=-7*a,z=-3*a); breathe(p,2*t); p.turn('head',x=2+9*a-6*pl,y=31*a+2.0*n-5*pl,z=-7*a); p.tail(11,t,2); p.ears((4+8*a+4*n,0),(5*pl,0))
    p.off['glasses']=Vector((.0035*n,-.004*a-.003*abs(n),.004*a*abs(n)))
    p.turn('glasses',y=3.0*n,x=1.5*n)
    base=('U',(.52,-.10,-.84),(.30,-.52,-.80),(.22,-.62,-.75),(.72,-.42,.55)); K_='.L'; st_=.150*a
    if a>.001:
        T=p.pos('head')+p.d('head')@(Vector((.196,-.022,1.470))-HD['head']); fg=lerp((.30,-.45,.55),(-.30,.22,.93),ss(.3,1,a)); fg.normalize(); w0=Vector((.255,.02,.90)); w1=T-fg*.088; mid=Vector((.40,-.12,1.12)); k=a; w=(w0*(1-k)+mid*k)*(1-k)+(mid*(1-k)+w1*k)*k
        p.arm(K_,wrist=w,pole=(.9,.10,-.55),finger=lerp((.22,-.62,-.75),fg,k),back=lerp((.72,-.42,.55),(.86,.45,.25),k),curl=14+22*env(u,.24,.32,.62,.70),stretch=st_)
    else: rest_arm(p,K_)
    rest_arm(p,'.R',2*t,out=.10*a)
    for K_ in SG: p.leg(K_,STAND[K_])
def wavefn(p,u):
    t=PI2*u; k=S(3*t); hop=abs(S(1.5*t)); p.off['pelvis']=Vector((-.014,0,-.008+.010*hop)); p.turn('pelvis',y=-3); p.turn('spine',y=-3-1.5*k); p.turn('chest',x=-4,y=-3-2*k,z=-3); breathe(p,2*t); p.turn('head',x=-1,y=9+3*S(3*t+.6),z=3); p.tail(17,t,2); p.ears((6+3*k,0),(3,0))
    p.arm('.L',up=(.90,-.34,.18+.05*k),low=(.42+.42*k,-.36,.88),finger=(.36+.62*S(3*t-.5),-.20,.92),back=(.10,1,.12),curl=-6,twist=.85); rest_arm(p,'.R',2*t,out=.14)
    for K_ in SG: p.leg(K_,STAND[K_])
def winkfn(p,u):                                                                              # head tilt, hip pop and a paw at the cheek
    t=PI2*u; a=env(u,.05,.28,.70,.95); b=env(u,.20,.34,.55,.75); p.off['pelvis']=Vector((.026*a,0,-.010*a-.004+.008*b)); p.turn('pelvis',y=7*a); p.turn('spine',y=-6*a); p.turn('chest',x=-3-2*b,y=-7*a,z=6*a); breathe(p,2*t); p.turn('head',x=2-4*b,y=-15*a,z=-5*a); p.tail(12+8*a,t,2); p.ears((3+5*b,0),(9*b,0)); rest_arm(p,'.L',t,out=.16*a)
    w=lerp((-.255,.02,.90),(-.232,-.130,1.050),a); p.arm('.R',wrist=w,pole=(-.95,.25,-.55),finger=lerp((-.22,-.62,-.75),(.30,-.10,.94),a),back=lerp((-.72,-.42,.55),(-.72,-.66,.15),a),curl=14+16*a)
    for K_ in SG: p.leg(K_,STAND[K_])
MT=Vector((.52,.10,-.557))                                                                   # standing on the ground beside the stick -> seat
def mount(p,u):
    a=ss(.24,.62,u); cr=env(u,.02,.17,.22,.30); q=max(0,min(1,(u-.24)/.38)); air=4*q*(1-q); ld=env(u,.60,.68,.72,.90); o=MT*(1-a)+Vector((0,0,.30*air-.060*cr-.055*ld+.010*a)); p.off['pelvis']=o; p.turn('pelvis',x=10*cr+6*ld,z=-10*env(u,.0,.2,.3,.6)); p.turn('spine',x=6*cr-6*air+4*ld); p.turn('chest',x=6*cr-8*air+3*ld); p.turn('head',x=-14*cr+4*air-9*ld,z=-8*(1-a)*ss(0,.1,u)); p.tail(8+16*air,PI2*u,2,lift=-7*air); p.ears((4+16*air,10*air))
    for K_ in SG:
        s=SG[K_]; h=ss(.38,.60,u); p.arm(K_,wrist=lerp(HD['pelvis']+o+Vector((s*(.27+.05*air),-.06,.10+.20*air)),(s*.198,.020,1.078),h),pole=(s*.95,.3,-.55),finger=lerp((s*.3,-.7,-.5),(0,-.94,-.34),h),back=lerp((s*.6,-.4,.6),(0,-.34,.94),h),curl=10+34*h)
        g=ss(.24,.30,u); k=ss(.30,.62,u); f=STAND[K_]+MT*(1-ss(.24,.62,u))+Vector((0,-.04*air,.30*air+.06*air)); f=lerp(f,FOOT[K_],k) if u>.24 else STAND[K_]+MT; p.leg(K_,f,toe=26*air)
def airfn(p,u):                                                                               # floating: long body, tail as a balancing pole, one paw free when she shows off
    t=PI2*u; p.off['pelvis']=Vector((0,-.004,.034+.004*S(t))); p.turn('pelvis',x=-3,y=3*S(t)); p.turn('spine',x=-5,y=-2*S(t)); p.turn('chest',x=-6,y=-3*S(t)); p.turn('head',x=4,y=5*S(t+.4)); p.tail(20,t,1,lift=-7); p.ears((9+3*S(2*t),7)); k=S(2*t)
    p.arm('.L',up=(.93,-.22,.22+.12*k),low=(.80,-.30,.52+.22*k),finger=(.78,-.32,.55+.3*S(2*t-.5)),back=(-.30,.55,.78),curl=-8,twist=.7); grip(p,'.R'); pegs(p,-6)
def compress(p,u):                                                                            # deep in the spring: gathered up like a cat about to pounce
    t=PI2*u; p.off['pelvis']=Vector((0,.012,-.030)); p.turn('pelvis',x=9); p.turn('spine',x=8); p.turn('chest',x=8); p.scale['chest']=(1.03,1.0,1.03); p.turn('head',x=-15); p.tail(5,t,1,lift=7,curl=-9); p.ears((16,16)); grip(p,'.L'); grip(p,'.R'); pegs(p)
def land(p,u):                                                                                # the bounce running through her after touching down
    k=math.exp(-4*u)*S(PI2*1.6*u); p.off['pelvis']=Vector((0,0,.010-.030*k)); p.turn('pelvis',x=6*k); p.turn('spine',x=5*k); p.turn('chest',x=6*k); p.turn('head',x=-2-9*k); p.tail(6,PI2*u,1,lift=16*k); p.ears((14*k,12*k)); grip(p,'.L'); grip(p,'.R'); pegs(p)
def victory(p,u):                                                                             # dances on the pegs: hips, both paws up in turn, twirling tail
    t=PI2*u; b=abs(S(2*t)); p.off['pelvis']=Vector((.022*S(t),0,.012+.032*b)); p.turn('pelvis',y=9*S(t)); p.turn('spine',y=-6*S(t),x=-3); p.turn('chest',x=-6,y=-6*S(t),z=7*S(t)); p.turn('head',x=-5,y=11*S(t+.3),z=5*S(t)); p.tail(25,t,2,lift=-4); p.ears((7+6*S(2*t),0),(7-6*S(2*t),0))
    for K_ in SG: s=SG[K_]; k=S(2*t+(0 if s>0 else math.pi)); p.arm(K_,up=(s*(.94-.06*k),-.26,.26+.20*k),low=(s*(.42-.22*k),-.34,.86+.1*k),finger=(s*(.30-.38*k),-.24,.92),back=(s*.1,1,.1),curl=4,twist=.8); p.leg(K_,FOOT[K_]+Vector((0,0,.030*max(0,k))),toe=18*max(0,k))
def fall(p,u):
    t=PI2*u; p.off['pelvis']=Vector((0,0,.02)); p.turn('spine',x=-6+3*S(2*t)); p.turn('chest',x=-7+4*S(2*t),z=6*S(t)); p.turn('head',x=-11+5*S(2*t),y=8*S(t)); p.tail(28,t,2,lift=9); p.ears((18,14))
    for K_ in SG:
        s=SG[K_]; h=2*t+(0 if s>0 else 2.2); p.arm(K_,up=(s*.90,-.34*C(h),.12+.50*S(h)),low=(s*.72,-.42*C(h+.7),.30+.70*S(h+.7)),curl=-10); f=STAND[K_]+Vector((s*.045,-.075*S(h)-.03,.055+.045*C(h))); p.leg(K_,f,toe=-18-16*S(h+.8))
def sad(p,u):                                                                                 # hanging head, ears flat, one paw wiping
    t=PI2*u; p.off['pelvis']=Vector((0,.010,-.006)); p.turn('pelvis',x=2); p.turn('spine',x=3); p.turn('chest',x=2+1.5*S(t)); p.turn('head',x=9+2*S(t),y=5*S(t)); p.tail(4,t,1,lift=9,curl=-7); p.ears((25+2*S(t),4),(27+2*S(t+1),4)); grip(p,'.L',dz=0); grip(p,'.R'); pegs(p)
CLIPS=(('Ride',60,ride),('Idle',120,idle),('Glasses',84,shades),('Wave',60,wavefn),('Wink',54,winkfn),('Mount',40,mount),('Air',40,airfn),('Compress',30,compress),('Land',24,land),('Victory',48,victory),('Fall',24,fall),('Sad',60,sad))
for c in CLIPS: clip(*c)
print('CLIPS',len(CLIPS))

"""Basbousa (rework), step 9: animation clips at 30 fps. Run by bas_build.py. Angles: x = nod, y = lean to her left, z = turn to her left."""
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
    def __init__(s): s.D={}; s.off={}; s.scale={}; s.stick=False
    def d(s,n): return s.D[n] if n in s.D else (s.d(PA[n]) if PA[n] else Matrix.Identity(3))
    def pos(s,n):
        p=PA[n]; o=s.off.get(n,Vector()); return HD[n]+o if p is None else s.pos(p)+s.d(p)@(HD[n]-HD[p]+o)
    def turn(s,n,x=0,y=0,z=0): s.D[n]=(s.d(PA[n]) if PA[n] else Matrix.Identity(3))@E(x,y,z)
    def limb(s,a,b,c,target,pole):
        A=s.pos(a); l1=(HD[b]-HD[a]+s.off.get(b,Vector())).length; l2=(HD[c]-HD[b]+s.off.get(c,Vector())).length; v=Vector(target)-A; SHORT[c]=max(SHORT.get(c,0),v.length-(l1+l2-.002)); d=max(abs(l1-l2)+.002,min(v.length,l1+l2-.002)); v.normalize(); n=Vector(pole); n=(n-v*n.dot(v)).normalized(); k=(l1*l1+d*d-l2*l2)/(2*l1*d); e=v*(k*l1)+n*(math.sqrt(max(0,1-k*k))*l1); return e.normalized(),(v*d-e).normalized()
    def arm(s,K_,up=None,low=None,finger=None,back=None,wrist=None,pole=None,curl=10,twist=.6,stretch=0):
        if stretch: s.off['upperarm'+K_]=Vector((0,-.1,1)).normalized()*stretch*.25; s.off['lowerarm'+K_]=U1[K_]*stretch*.38; s.off['hand'+K_]=U2[K_]*stretch*.37
        if wrist is not None: up,low=s.limb('upperarm'+K_,'lowerarm'+K_,'hand'+K_,wrist,pole)
        up,low=Vector(up).normalized(),Vector(low).normalized(); Q=s.d('chest'); U=(Q@U1[K_]).rotation_difference(up).to_matrix()@Q; s.D['upperarm'+K_]=U; N=(U@U2[K_]).rotation_difference(low).to_matrix()@U; bk=Vector(back).normalized() if back is not None else N@HBK[K_]
        s.D['lowerarm'+K_]=frame(low,(N@HBK[K_])*(1-twist)+bk*twist)@REST[K_].transposed(); Hn=frame(finger if finger is not None else low,bk)@REST[K_].transposed(); s.D['hand'+K_]=Hn; s.D['toes'+K_]=Hn@Matrix.Rotation(math.radians(curl),3,REST[K_].col[1])
    def leg(s,K_,foot,toe=0,pole=None,roll=0):
        sg=1 if K_=='.L' else -1; u,l=s.limb('upperleg'+K_,'lowerleg'+K_,'foot'+K_,foot,pole or (sg*.45,-1,0)); P=s.d('pelvis'); r1=(HD['lowerleg'+K_]-HD['upperleg'+K_]).normalized(); A=(P@r1).rotation_difference(u).to_matrix()@P; s.D['upperleg'+K_]=A; r2=(HD['foot'+K_]-HD['lowerleg'+K_]).normalized(); s.D['lowerleg'+K_]=(A@r2).rotation_difference(l).to_matrix()@A; s.D['foot'+K_]=E(toe,roll*sg,0)
    def tail(s,a,ph,k=1,lift=0,side=0,curl=0):
        for i in range(1,8): w=.30+.70*(i/7); s.turn(f'tail{i}',x=lift*(1.4 if i<3 else .6)+curl*(i>4),z=(side if i<4 else 0)+a*.85*w*S(k*ph-.60*i),y=a*.45*w*S(k*ph-.60*i))
    def ears(s,l=(0,0),r=None,z=0):
        r=r or l
        for sg,K_,(o,x) in ((1,'.L',l),(-1,'.R',r)): s.turn('ear'+K_,x=x,y=sg*o,z=sg*z); s.turn('eartip'+K_,x=x*.6,y=sg*o*.55)
    def fit(s):
        """half-way elbows and knees"""
        for K_ in ('.L','.R'):
            for h,u,l in (('elbow','upperarm','lowerarm'),('knee','upperleg','lowerleg')): s.D[h+K_]=s.d(u+K_).to_quaternion().slerp(s.d(l+K_).to_quaternion(),.5).to_matrix(); s.off[h+K_]=s.off.get(l+K_,Vector())
    def apply(s,f):
        s.fit()
        for n in BL:
            b=pb[n]; par=s.d(PA[n]) if PA[n] else Matrix.Identity(3); q=(RM[n].inverted()@par.inverted()@s.d(n)@RM[n]).to_quaternion(); o=LASTQ.get(n)
            if o is not None and o.dot(q)<0: q.negate()
            LASTQ[n]=q; b.rotation_quaternion=q; b.location=RM[n].inverted()@s.off.get(n,Vector()); k=s.scale.get(n,(1,1,1)); b.scale=k if isinstance(k,tuple) else (k,)*3
            b.keyframe_insert('rotation_quaternion',frame=f); b.keyframe_insert('location',frame=f); b.keyframe_insert('scale',frame=f)
LASTQ={}; SHORT={}
def clip(name,frames,fn,step=2):
    act=bpy.data.actions.new(name); act.use_fake_user=True; LASTQ.clear()
    if arm.animation_data is None: arm.animation_data_create()
    arm.animation_data.action=act
    for f in range(0,frames+1,step): p=Pose(); fn(p,f/frames); p.apply(f)
    print('REACH',name,' '.join(f'{k} {v*1000:.0f}mm' for k,v in SHORT.items() if v>.0005)); SHORT.clear(); act.use_frame_range=True; act.frame_start=0; act.frame_end=frames
PI2=2*math.pi
def breathe(p,t,a=1): k=1+.016*a*S(t); p.scale['chest']=k; p.scale['head']=1/k
FOOT={'.L':Vector((.119,.060,.6235)),'.R':Vector((-.119,.060,.6235))}; STAND={k:HD['foot'+k]+Vector((-s*.029,0,0)) for k,s in (('.L',1),('.R',-1))}; SG={'.L':1,'.R':-1}
SEAT=Vector((0,.080,-.064))                                                                   # hips on the stick: she crouches a little, her round belly just behind the tube
def grip(p,K_,curl=46,dz=0): s=SG[K_]; p.arm(K_,wrist=(s*.192,.034,1.0630+dz),pole=(s*.98,.15,-.50),finger=(0,-.92,-.39),back=(0,-.39,.92),curl=curl)
def pegs(p,toe=0):
    p.stick=True
    for K_ in SG: p.leg(K_,FOOT[K_],toe,pole=(SG[K_]*.90,-1,.10))
def rest_arm(p,K_,t=0,fwd=0,out=0):                                                           # as in the picture: elbows back, paws hanging in front of the thighs
    s=SG[K_]; sh=p.pos('upperarm'+K_); p.arm(K_,wrist=sh+Vector((s*(.076+out*.5+.003*S(t)),-.052-fwd*.3+.002*S(t+1),-.176+out*.10)),pole=(s*(.58+out),.85,-.10),finger=(s*(.06+out),-.46-fwd,-.88),back=(s*.80,-.52,.20),curl=14)
def stand(p,dx=0):
    for K_ in SG: p.leg(K_,STAND[K_],pole=(SG[K_]*.22,-1,0))
def ride(p,u):                                                                                # on the stick, calm: breathing, tail swish, one ear flick
    t=PI2*u; tw=max(0,S(3*t))**8*(1 if t>4 else 0); p.off['pelvis']=SEAT+Vector((0,0,.003*S(t))); p.turn('pelvis',x=-4,y=1.2*S(t)); p.turn('spine',x=1.0); p.turn('chest',x=2+1.0*S(t),y=-.8*S(t)); breathe(p,2*t); p.turn('head',x=-1+1.2*S(t),y=2.2*S(t+1),z=1.5*S(t)); p.tail(8,t,1); p.ears((11*tw,-3*tw),(0,0)); grip(p,'.L'); grip(p,'.R'); pegs(p)
def idle(p,u):                                                                                # on her own feet, hip out, a little sassy
    t=PI2*u; tw=max(0,S(4*t+.5))**10*(1 if u<.4 else 0); tw2=max(0,S(4*t+2.2))**10*(1 if u>.6 else 0); sw=S(t)
    p.off['pelvis']=Vector((.013*sw,0,-.006+.002*S(2*t))); p.turn('pelvis',y=3.0*sw); p.turn('spine',y=-4.0*sw,x=1*S(2*t)); p.turn('chest',x=-1.0-1.2*S(2*t),y=-1.8*sw,z=2*sw); breathe(p,2*t); p.turn('head',x=1.0+1.1*S(2*t+.6),y=4.5*S(t+.5),z=4*S(t-.4)); p.tail(11,t,1); p.ears((13*tw,-4*tw),(13*tw2,-4*tw2))
    rest_arm(p,'.L',2*t); rest_arm(p,'.R',2*t+.5); stand(p)
def shades(p,u):                                                                              # straightens her sunglasses with her right paw, as in the picture, then looks pleased
    t=PI2*u; a=env(u,.06,.26,.66,.86); n=env(u,.26,.34,.56,.66)*S(PI2*4*(u-.26)); pl=env(u,.70,.82,.90,1.0); p.off['pelvis']=Vector((.016*a,0,-.006)); p.turn('pelvis',y=2*a); p.turn('spine',y=6*a); p.turn('chest',x=-3+2*a,y=8*a,z=3*a); breathe(p,2*t); p.turn('head',x=2+7*a-6*pl,y=-20*a+2.0*n+5*pl,z=6*a); p.tail(10,t,2); p.ears((5*pl,0),(4+6*a+4*n,0))
    p.off['glasses']=Vector((.0030*n,-.003*a-.002*abs(n),.004*a*abs(n))); p.turn('glasses',y=2.6*n,x=1.2*n); K_='.R'
    if a>.001:
        T=p.pos('head')+p.d('head')@(Vector((-.206,.004,1.500))-HD['head']); fg=lerp((-.30,-.45,.55),(.30,.10,.95),ss(.3,1,a)); fg.normalize(); q=p.pos('upperarm'+K_); w0=q+Vector((-.076,-.052,-.176)); w1=T-fg*.086; mid=Vector((-.45,-.16,1.12)); k=a; w=(w0*(1-k)+mid*k)*(1-k)+(mid*(1-k)+w1*k)*k
        p.arm(K_,wrist=w,pole=(-.9,.10,-.55),finger=lerp((-.06,-.46,-.88),fg,k),back=lerp((-.80,-.52,.20),(-.86,-.35,.30),k),curl=14+22*env(u,.24,.32,.62,.70),stretch=.165*a)
    else: rest_arm(p,K_,2*t)
    rest_arm(p,'.L',2*t,out=.10*a); stand(p)
def wavefn(p,u):                                                                              # right paw up with its pink pads, head tilted the other way
    t=PI2*u; k=S(3*t); hop=abs(S(1.5*t)); p.off['pelvis']=Vector((.012,0,-.008+.009*hop)); p.turn('pelvis',y=3); p.turn('spine',y=3+1.4*k); p.turn('chest',x=-3,y=3+2*k,z=3); breathe(p,2*t); p.turn('head',x=-1,y=8+3*S(3*t+.6),z=-3); p.tail(15,t,2); p.ears((3,0),(6+3*k,0))
    p.arm('.R',up=(-.93,-.36,.02+.05*k),low=(-.62-.34*k,-.46,.80),finger=(-.42-.50*S(3*t-.5),-.24,.90),back=(-.10,1,.12),curl=-6,twist=.85); rest_arm(p,'.L',2*t,out=.12); stand(p)
def winkfn(p,u):                                                                              # head tilt, hip pop and a paw at the cheek
    t=PI2*u; a=env(u,.05,.28,.70,.95); b=env(u,.20,.34,.55,.75); p.off['pelvis']=Vector((.024*a,0,-.010*a-.004+.008*b)); p.turn('pelvis',y=7*a); p.turn('spine',y=-6*a); p.turn('chest',x=-3-2*b,y=-6*a,z=6*a); breathe(p,2*t); p.turn('head',x=2-4*b,y=-13*a,z=-5*a); p.tail(11+7*a,t,2); p.ears((3+5*b,0),(9*b,0)); rest_arm(p,'.L',t,out=.14*a)
    q=p.pos('upperarm.R'); w=lerp(q+Vector((-.076,-.052,-.176)),q+Vector((-.125,-.165,.010)),a); p.arm('.R',wrist=w,pole=(-.95,.25,-.55),finger=lerp((-.06,-.46,-.88),(.05,-.18,.98),a),back=lerp((-.80,-.52,.20),(-.80,-.58,-.05),a),curl=14+20*a); stand(p)
MT=Vector((.52,.10,-.557))                                                                   # standing on the ground beside the stick -> seat
def mount(p,u):
    a=ss(.24,.62,u); cr=env(u,.02,.17,.22,.30); q=max(0,min(1,(u-.24)/.38)); air=4*q*(1-q); ld=env(u,.60,.68,.72,.90); o=MT*(1-a)+SEAT*a+Vector((0,0,.30*air-.060*cr-.035*ld)); p.off['pelvis']=o; p.turn('pelvis',x=10*cr+4*ld-4*a,z=-10*env(u,.0,.2,.3,.6)); p.turn('spine',x=6*cr-6*air+3*ld+1*a); p.turn('chest',x=6*cr-8*air+2*ld+2*a); p.turn('head',x=-14*cr+4*air-8*ld-1*a,z=-8*(1-a)*ss(0,.1,u)); p.tail(8+13*air,PI2*u,2,lift=-6*air); p.ears((4+16*air,10*air))
    for K_ in SG:
        s=SG[K_]; h=ss(.38,.60,u); p.arm(K_,wrist=lerp(HD['pelvis']+o+Vector((s*(.215+.05*air),-.075,.085+.19*air)),(s*.192,.034,1.0630),h),pole=(s*.98,.15,-.50),finger=lerp((s*.2,-.65,-.6),(0,-.92,-.39),h),back=lerp((s*.65,-.5,.5),(0,-.39,.92),h),curl=10+36*h)
        k=ss(.30,.62,u); f=STAND[K_]+MT*(1-ss(.24,.62,u))+Vector((0,-.04*air,.33*air)); f=lerp(f,FOOT[K_],k) if u>.24 else STAND[K_]+MT; p.leg(K_,f,toe=26*air,pole=(s*(.30+.6*a),-1,.1))
def airfn(p,u):                                                                               # floating: long body, tail as a balancing pole, right paw free when she shows off
    t=PI2*u; p.off['pelvis']=SEAT+Vector((0,-.010,.016+.004*S(t))); p.turn('pelvis',x=-4,y=2.5*S(t)); p.turn('spine',x=-3,y=-2*S(t)); p.turn('chest',x=-3,y=-2.5*S(t)); p.turn('head',x=3,y=4.5*S(t+.4)); p.tail(17,t,1,lift=-6); p.ears((9+3*S(2*t),7)); k=S(2*t)
    p.arm('.R',up=(-.93,-.24,.18+.12*k),low=(-.82,-.32,.46+.22*k),finger=(-.78,-.32,.55+.3*S(2*t-.5)),back=(.30,.55,.78),curl=-8,twist=.7); grip(p,'.L'); pegs(p,-6)
def compress(p,u):                                                                            # deep in the spring: gathered up like a cat about to pounce
    t=PI2*u; p.off['pelvis']=SEAT+Vector((0,.018,-.018)); p.turn('pelvis',x=-1); p.turn('spine',x=1); p.turn('chest',x=3); p.scale['chest']=(1.03,1.0,1.03); p.turn('head',x=-6); p.tail(5,t,1,lift=5,curl=-6); p.ears((16,16)); grip(p,'.L'); grip(p,'.R'); pegs(p)
def land(p,u):                                                                                # the bounce running through her after touching down
    k=math.exp(-4*u)*S(PI2*1.6*u); p.off['pelvis']=SEAT+Vector((0,.006*k,-.026*k)); p.turn('pelvis',x=-4+4*k); p.turn('spine',x=1+3*k); p.turn('chest',x=2+3*k); p.turn('head',x=-1-8*k); p.tail(6,PI2*u,1,lift=11*k); p.ears((14*k,12*k)); grip(p,'.L'); grip(p,'.R'); pegs(p)
def victory(p,u):                                                                             # dances on the pegs: hips, both paws up in turn, twirling tail
    t=PI2*u; b=abs(S(2*t)); p.off['pelvis']=SEAT+Vector((.018*S(t),0,-.004+.016*b)); p.turn('pelvis',x=-3,y=8*S(t)); p.turn('spine',y=-5*S(t),x=-2); p.turn('chest',x=-3,y=-6*S(t),z=7*S(t)); p.turn('head',x=-3,y=10*S(t+.3),z=5*S(t)); p.tail(20,t,2,lift=-4); p.ears((7+6*S(2*t),0),(7-6*S(2*t),0))
    for K_ in SG: s=SG[K_]; k=S(2*t+(0 if s>0 else math.pi)); p.arm(K_,up=(s*(.96-.04*k),-.30,.10+.18*k),low=(s*(.62-.18*k),-.40,.72+.12*k),finger=(s*(.40-.34*k),-.26,.90),back=(s*.1,1,.1),curl=4,twist=.8); p.leg(K_,FOOT[K_]+Vector((0,0,.028*max(0,k))),toe=16*max(0,k),pole=(s*.90,-1,.10))
def fall(p,u):
    t=PI2*u; p.off['pelvis']=SEAT+Vector((0,.010,.080)); p.turn('spine',x=-6+3*S(2*t)); p.turn('chest',x=-6+4*S(2*t),z=6*S(t)); p.turn('head',x=-10+5*S(2*t),y=8*S(t)); p.tail(23,t,2,lift=7); p.ears((18,14))
    for K_ in SG:
        s=SG[K_]; h=2*t+(0 if s>0 else 2.2); p.arm(K_,up=(s*.92,-.34*C(h)-.08,.06+.44*S(h)),low=(s*.76,-.42*C(h+.7),.24+.62*S(h+.7)),curl=-10); f=STAND[K_]+Vector((s*.050,.02-.080*S(h)-.02,.050+.045*C(h))); p.leg(K_,f,toe=-18-16*S(h+.8),pole=(s*.5,-1,0))
def sad(p,u):                                                                                 # hanging head, ears flat
    t=PI2*u; p.off['pelvis']=SEAT+Vector((0,.006,-.004)); p.turn('pelvis',x=-3); p.turn('spine',x=1); p.turn('chest',x=2+1.5*S(t)); p.turn('head',x=5+2*S(t),y=4.5*S(t)); p.tail(3.5,t,1,lift=6,curl=-5); p.ears((25+2*S(t),4),(27+2*S(t+1),4)); grip(p,'.L'); grip(p,'.R'); pegs(p)
# ---- in her car (seat, wheel and pedals are held by the game; hips stay at the origin of the seat)
CARS=Vector((0,-.050,-.300))                                                                  # hips of the model -> seat of the kart, so the clip can be checked together with the car
TAILC=[(-.055,.022,-.012),(-.140,.018,-.006),(-.212,-.006,.030),(-.232,-.014,.110),(-.236,-.018,.195),(-.260,-.022,.275),(-.314,-.028,.340)]      # beside the seat, up over the side
def cartail(p,a,ph):
    b=p.pos('tail1'); q=b
    for i,t in enumerate(TAILC,1):
        k=max(0,i-3)/4; g=b+Vector(t)+Vector((-.030*a*k*(1+S(ph-.5*i)),.045*a*k*S(ph-.7*i),0)); o=(HD.get(f'tail{i+1}') or Vector(BN['tail7'][1]))-HD[f'tail{i}']; d=(g-q).normalized(); p.D[f'tail{i}']=o.rotation_difference(d).to_matrix(); q=q+d*o.length
def sit(p,t,lean=0):
    p.off['pelvis']=CARS; p.turn('pelvis',x=-7,y=1.0*S(t)); p.turn('spine',x=4+lean); p.turn('chest',x=5+1.0*S(2*t)+lean,y=-1.0*S(t)); breathe(p,2*t); p.turn('head',x=-4+1.0*S(2*t),y=1.5*S(t+1))
    for K_ in SG: s=SG[K_]; p.leg(K_,Vector((s*.114,-.125,.405)),toe=-24,pole=(s*.45,-.35,1))
def drive(p,u):
    t=PI2*u; sit(p,t); cartail(p,.5,t); p.ears((3*S(t),2))
    for K_ in SG: s=SG[K_]; p.arm(K_,wrist=(s*.124,-.150,.688),pole=(s*.8,.15,-.9),finger=(-s*.12,-.80,.58),back=(s*.25,.52,.82),curl=44)
def drivewin(p,u):                                                                            # both paws up over the windscreen, one after the other
    t=PI2*u; sit(p,t,-3); p.turn('chest',x=-6,y=-6*S(t),z=6*S(t)); p.turn('head',x=-4,y=9*S(t+.3),z=4*S(t)); cartail(p,1.0,2*t); p.ears((7+6*S(2*t),0),(7-6*S(2*t),0))
    for K_ in SG: s=SG[K_]; k=S(2*t+(0 if s>0 else math.pi)); p.arm(K_,up=(s*(.94-.04*k),-.38,.14+.16*k),low=(s*(.56-.18*k),-.42,.74+.1*k),finger=(s*(.36-.32*k),-.28,.92),back=(s*.1,1,.1),curl=4,twist=.8)
def model(p,u):                                                                               # the calm standing pose of the turnaround
    for K_ in SG: rest_arm(p,K_)
    stand(p)
CLIPS=(('Ride',60,ride),('Idle',120,idle),('Glasses',84,shades),('Wave',60,wavefn),('Wink',60,winkfn),('Mount',40,mount),('Air',40,airfn),('Compress',30,compress),('Land',24,land),('Victory',48,victory),('Fall',24,fall),('Sad',60,sad),('Drive',60,drive),('DriveWin',48,drivewin),('Model',4,model))
POSES=()
for c in CLIPS: clip(*c)
print('CLIPS',len(CLIPS))

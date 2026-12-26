"""Noni, step 9: animation clips at 30 fps. Run by noni_build.py. Angles: x = nod, y = lean to her left, z = turn to her left."""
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
        A=s.pos(a); l1=(HD[b]-HD[a]+s.off.get(b,Vector())).length; l2=(HD[c]-HD[b]+s.off.get(c,Vector())).length; v=Vector(target)-A; d=max(abs(l1-l2)+.002,min(v.length,l1+l2-.002)); v.normalize(); n=Vector(pole); n=(n-v*n.dot(v)).normalized(); k=(l1*l1+d*d-l2*l2)/(2*l1*d); e=v*(k*l1)+n*(math.sqrt(max(0,1-k*k))*l1); return e.normalized(),(v*d-e).normalized()
    def arm(s,K_,up=None,low=None,finger=None,back=None,wrist=None,pole=None,curl=10,twist=.6,stretch=0):
        if stretch: s.off['upperarm'+K_]=Vector((0,-.1,1)).normalized()*stretch*.25; s.off['lowerarm'+K_]=U1[K_]*stretch*.38; s.off['hand'+K_]=U2[K_]*stretch*.37
        if wrist is not None: up,low=s.limb('upperarm'+K_,'lowerarm'+K_,'hand'+K_,wrist,pole)
        up,low=Vector(up).normalized(),Vector(low).normalized(); Q=s.d('chest'); U=(Q@U1[K_]).rotation_difference(up).to_matrix()@Q; s.D['upperarm'+K_]=U; N=(U@U2[K_]).rotation_difference(low).to_matrix()@U; bk=Vector(back).normalized() if back is not None else N@HBK[K_]
        s.D['lowerarm'+K_]=frame(low,(N@HBK[K_])*(1-twist)+bk*twist)@REST[K_].transposed(); Hn=frame(finger if finger is not None else low,bk)@REST[K_].transposed(); s.D['hand'+K_]=Hn; s.D['toes'+K_]=Hn@Matrix.Rotation(math.radians(curl),3,REST[K_].col[1])
    def leg(s,K_,foot,toe=0,pole=None,roll=0):
        sg=1 if K_=='.L' else -1; u,l=s.limb('upperleg'+K_,'lowerleg'+K_,'foot'+K_,foot,pole or (sg*.45,-1,0)); P=s.d('pelvis'); r1=(HD['lowerleg'+K_]-HD['upperleg'+K_]).normalized(); A=(P@r1).rotation_difference(u).to_matrix()@P; s.D['upperleg'+K_]=A; r2=(HD['foot'+K_]-HD['lowerleg'+K_]).normalized(); s.D['lowerleg'+K_]=(A@r2).rotation_difference(l).to_matrix()@A; s.D['foot'+K_]=E(toe,roll*sg,0)
    def tail(s,a,ph,k=1,lift=0,side=0,curl=0):
        for i in range(1,10): w=.30+.70*(i/9); s.turn(f'tail{i}',x=lift*(1.4 if i<3 else .6)+curl*(i>4),z=(side if i<5 else 0)+a*.80*w*S(k*ph-.52*i),y=a*.45*w*S(k*ph-.52*i))
    def cloth(s,a,ph,k=1,lift=0):                                                             # the two ends of the scarf
        for c,o,g in (('A',0,1),('B',1.1,.8)):
            for i in range(1,4): s.turn(f'scarf{c}{i}',x=a*.5*g*S(k*ph-.8*i-o),y=-lift*g+a*g*S(k*ph-.7*i-o),z=a*.35*g*S(k*ph-.6*i-o))
    def ears(s,l=(0,0),r=None,z=0):
        r=r or l
        for sg,K_,(o,x) in ((1,'.L',l),(-1,'.R',r)): s.turn('ear'+K_,x=x,y=sg*o,z=sg*z); s.turn('eartip'+K_,x=x*.6,y=sg*o*.55)
    def fit(s):
        """half-way elbows and knees, and the case: its upper end belongs to the chest, its lower end to the hips; it never bends"""
        for K_ in ('.L','.R'):
            for h,u,l in (('elbow','upperarm','lowerarm'),('knee','upperleg','lowerleg')): s.D[h+K_]=s.d(u+K_).to_quaternion().slerp(s.d(l+K_).to_quaternion(),.5).to_matrix(); s.off[h+K_]=s.off.get(l+K_,Vector())
        A,B_=s.pos('caseA'),s.pos('caseB'); r0=(HD['caseA']-HD['caseB']).normalized(); D0=s.d('chest'); R=(D0@r0).rotation_difference((A-B_).normalized()).to_matrix()@D0; s.D['case']=R; s.off['case']=D0.inverted()@((A+B_)/2-s.pos('chest'))-(HD['case']-HD['chest'])
    def push(s,names,caps,m0,m1,it=14,first=1,face=None):
        """keeps a chain of joints (scarf end, tail) out of the capsules (a,b,radius) lying near it; face = direction of the cloth's width in rest: it then lies flat on what carries it"""
        P=[s.pos(n) for n in names]; e=BN[names[-1]]; P.append(P[-1]+s.d(names[-1])@(Vector(e[1])-Vector(e[0]))); L=[(P[i+1]-P[i]).length for i in range(len(names))]; Q=[p.copy() for p in P]; hit=[None]*len(names)
        for _ in range(it):
            for i in range(first,len(Q)):
                for h in (.5,1):                                                              # middle and end of the piece
                    c=Q[i-1].lerp(Q[i],h); mg=m0+(m1-m0)*(i-1+h)/len(names)
                    for a,b,r in caps:
                        ab=b-a; t=max(0,min(1,(c-a).dot(ab)/ab.length_squared)); o=c-(a+ab*t); d=o.length; w=r+mg
                        if d<w+.018 and d>1e-6: hit[i-1]=(o/d,1-max(0,(d-w)/.018)) if hit[i-1] is None or 1-max(0,(d-w)/.018)>=hit[i-1][1] else hit[i-1]
                        if d<w: Q[i]+=o.normalized()*(w-d)*(1 if h==1 else 1.2)
            for i in range(1,len(Q)): v=Q[i]-Q[i-1]; Q[i]=Q[i-1]+v.normalized()*L[i-1]
        moved=0
        for i,n in enumerate(names):
            old=(P[i+1]-P[i]).normalized(); new=(Q[i+1]-Q[i]).normalized(); R=old.rotation_difference(new).to_matrix()@s.d(n); moved=max(moved,(Q[i+1]-P[i+1]).length)
            if face is not None and hit[i] is not None:
                N,k=hit[i]; X=R@Vector(face); X=(X-new*X.dot(new)).normalized(); want=N.cross(new)
                if want.length>.2:
                    want.normalize(); want=want if want.dot(X)>0 else -want; g=math.atan2(X.cross(want).dot(new),X.dot(want)); R=Matrix.Rotation(g*min(1,k)*.9,3,new)@R
            s.D[n]=R
        return moved
    def soft(s,stick):
        U=[(s.pos('upperarm.L'),s.pos('lowerarm.L'),.049),(s.pos('lowerarm.L'),s.pos('hand.L'),.046),(s.pos('hand.L'),s.pos('toes.L')+s.d('hand.L')@U2['.L']*.02,.047),(s.pos('spine'),s.pos('chest')+s.d('chest')@Vector((0,.004,.050)),.082)]
        if stick: U.append((Vector((-.2,0,1)),Vector((.2,0,1)),.018))
        s.push(['scarfB1','scarfB2','scarfB3'],U,.007,.014,it=30,face=(1,.25,.25)); s.push(['scarfA1','scarfA2','scarfA3'],U,.007,.016,it=30,face=(.35,.2,1))
        s.push([f'tail{i}' for i in range(1,10)],[(s.pos('caseA'),s.pos('caseB'),.042)],.056,.044,it=30,first=3)
    def apply(s,f):
        s.fit(); s.soft(s.stick)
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
FOOT={'.L':Vector((.114,.046,.641)),'.R':Vector((-.114,.046,.641))}; STAND={k:HD['foot'+k]+Vector((-s*.010,0,0)) for k,s in (('.L',1),('.R',-1))}; SG={'.L':1,'.R':-1}
SEAT=Vector((0,.050,-.030))                                                                   # hips on the stick: she stands with bent knees, just behind the tube
def grip(p,K_,curl=46,dz=0): s=SG[K_]; p.arm(K_,wrist=(s*.198,.022,1.0665+dz),pole=(s*.98,.25,-.40),finger=(0,-.93,-.37),back=(0,-.37,.93),curl=curl)
def pegs(p,toe=0):
    p.stick=True
    for K_ in SG: p.leg(K_,FOOT[K_],toe,pole=(SG[K_]*.80,-1,.10))
def rest_arm(p,K_,t=0,fwd=0,out=0): s=SG[K_]; p.arm(K_,up=(s*(.50+out+.015*S(t)),-.20-fwd,-.84),low=(s*(.22+out*.5+.015*S(t)),-.34-fwd,-.90),finger=(s*.08,-.26-fwd,-.96),back=(s*.72,-.66,.12),curl=12)
def hip_arm(p,K_,a=1,t=0):                                                                    # paw on the hip, elbow out
    s=SG[K_]; w=lerp((s*.158,.030,.925),(s*.163,.050,.950),a)+p.off.get('pelvis',Vector()); p.arm(K_,wrist=w,pole=(s*1.0,.62*a+.1,-.10-.5*(1-a)),finger=lerp((s*.08,-.26,-.96),(-s*.55,-.55,-.62),a),back=lerp((s*.72,-.66,.12),(s*.62,-.70,.20),a),curl=12+14*a)
def stand(p,dx=0):
    for K_ in SG: p.leg(K_,STAND[K_],pole=(SG[K_]*.22,-1,0))
def ride(p,u):                                                                                # on the stick, calm: breathing, tail swish, one ear flick
    t=PI2*u; tw=max(0,S(3*t))**8*(1 if t>4 else 0); p.off['pelvis']=SEAT+Vector((0,0,.003*S(t))); p.turn('pelvis',x=7,y=1.2*S(t)); p.turn('spine',x=1.0); p.turn('chest',x=-1.0+1.0*S(t),y=-.8*S(t)); breathe(p,2*t); p.turn('head',x=-7+1.2*S(t),y=2.0*S(t+1),z=1.5*S(t)); p.tail(7,t,1); p.cloth(7,t,2); p.ears((10*tw,-3*tw),(0,0)); grip(p,'.L'); grip(p,'.R'); pegs(p)
def idle(p,u):                                                                                # standing tall, weight on one hip, slow proud tail
    t=PI2*u; tw=max(0,S(4*t+.5))**10*(1 if u<.4 else 0); tw2=max(0,S(4*t+2.2))**10*(1 if u>.6 else 0); sw=S(t)
    p.off['pelvis']=Vector((.012*sw,0,-.005+.002*S(2*t))); p.turn('pelvis',y=2.6*sw); p.turn('spine',y=-3.4*sw,x=1*S(2*t)); p.turn('chest',x=-1.5-1.2*S(2*t),y=-1.6*sw,z=2*sw); breathe(p,2*t); p.turn('head',x=1.0+1.0*S(2*t+.6),y=4*S(t+.5),z=4*S(t-.4)); p.tail(9,t,1); p.cloth(4,t,2); p.ears((12*tw,-4*tw),(12*tw2,-4*tw2))
    rest_arm(p,'.L',2*t); rest_arm(p,'.R',2*t+.5); stand(p)
def strapfn(p,u):                                                                             # hitches the drawing case up by its strap, then a pleased little nod
    t=PI2*u; a=env(u,.06,.26,.68,.88); k=env(u,.30,.38,.44,.54); pl=env(u,.70,.80,.88,1.0); p.off['pelvis']=Vector((.010*a,0,-.006-.006*k)); p.turn('pelvis',y=2.5*a); p.turn('spine',y=-4*a,x=2*k); p.turn('chest',x=-2-4*k,y=-3*a+3*k,z=5*a); breathe(p,2*t); p.turn('head',x=2+9*a*(1-pl)-5*pl,y=-9*a+5*pl,z=-9*a); p.tail(9,t,2); p.cloth(4+6*k,t,3); p.ears((4+6*k,0),(4+6*k,0))
    p.off['caseA']=Vector((0,0,.010*k)); p.off['caseB']=Vector((0,.003*k,.012*k)); rest_arm(p,'.L',2*t,out=.06*a); K_='.R'
    if a>.001:
        T=p.pos('chest')+p.d('chest')@(Vector((-.034,-.052,1.058+.016*k))-HD['chest']); w0=Vector((-.158,.030,.925)); mid=Vector((-.185,-.060,.985)); w=(w0*(1-a)+mid*a)*(1-a)+(mid*(1-a)+T*a)*a; p.arm(K_,wrist=w,pole=(-1,.10,-.50),finger=lerp((-.08,-.26,-.96),(.80,-.10,.52),a),back=lerp((-.72,-.66,.12),(-.28,-.94,.10),a),curl=12+34*a)
    else: rest_arm(p,K_,2*t+.5)
    stand(p)
def wavefn(p,u):                                                                              # her right paw: the scarf is tied on the other side
    t=PI2*u; k=S(3*t); hop=abs(S(1.5*t)); p.off['pelvis']=Vector((.012,0,-.007+.008*hop)); p.turn('pelvis',y=2.5); p.turn('spine',y=3+1.2*k); p.turn('chest',x=-3,y=2.5+2*k,z=3); breathe(p,2*t); p.turn('head',x=-1,y=-8-3*S(3*t+.6),z=-3); p.tail(13,t,2); p.cloth(8,t,3); p.ears((3,0),(6+3*k,0))
    p.arm('.R',up=(-.88,-.42,.14+.05*k),low=(-.48-.40*k,-.42,.84),finger=(-.40-.60*S(3*t-.5),-.24,.90),back=(-.10,1,.12),curl=-6,twist=.85); hip_arm(p,'.L',1,t); stand(p)
def winkfn(p,u):                                                                              # the confident one: hip out, paw on it, chin down, one eye closed
    t=PI2*u; a=env(u,.05,.26,.72,.95); b=env(u,.20,.34,.58,.76); p.off['pelvis']=Vector((.030*a,0,-.010*a-.004+.006*b)); p.turn('pelvis',y=7*a); p.turn('spine',y=-6*a); p.turn('chest',x=-3-3*b,y=-6*a,z=-8*a); breathe(p,2*t); p.turn('head',x=3+3*b,y=-13*a,z=7*a); p.tail(9+7*a,t,2); p.cloth(5+5*b,t,2); p.ears((3+5*b,0),(8*b,0)); hip_arm(p,'.L',a,t)
    rest_arm(p,'.R',t,out=.10*a); stand(p)
MT=Vector((.52,.10,-.557))                                                                   # standing on the ground beside the stick -> seat
def mount(p,u):
    a=ss(.24,.62,u); cr=env(u,.02,.17,.22,.30); q=max(0,min(1,(u-.24)/.38)); air=4*q*(1-q); ld=env(u,.60,.68,.72,.90); o=MT*(1-a)+SEAT*a+Vector((0,0,.30*air-.075*cr-.045*ld)); p.off['pelvis']=o; p.turn('pelvis',x=12*cr+6*ld+7*a,z=-10*env(u,.0,.2,.3,.6)); p.turn('spine',x=6*cr-6*air+3*ld+a); p.turn('chest',x=5*cr-7*air+2*ld-a); p.turn('head',x=-13*cr+4*air-7*ld-7*a,z=-8*(1-a)*ss(0,.1,u)); p.tail(7+13*air,PI2*u,2,lift=-5*air); p.cloth(6+16*air,PI2*u,3,lift=12*air); p.ears((4+14*air,10*air))
    for K_ in SG:
        s=SG[K_]; h=ss(.38,.60,u); p.arm(K_,wrist=lerp(HD['pelvis']+o+Vector((s*(.185+.05*air),-.085,.085+.18*air)),(s*.198,.022,1.0665),h),pole=(s*.98,.25,-.40),finger=lerp((s*.15,-.6,-.7),(0,-.93,-.37),h),back=lerp((s*.6,-.6,.4),(0,-.37,.93),h),curl=10+36*h)
        k=ss(.30,.62,u); f=STAND[K_]+MT*(1-ss(.24,.62,u))+Vector((0,-.04*air,.36*air)); f=lerp(f,FOOT[K_],k) if u>.24 else STAND[K_]+MT; p.leg(K_,f,toe=24*air,pole=(s*(.30+.5*a),-1,.1))
def airfn(p,u):                                                                               # floating: long body, tail as a balancing pole, right paw free when she shows off
    t=PI2*u; p.off['pelvis']=SEAT+Vector((0,-.008,.052+.004*S(t))); p.turn('pelvis',x=2,y=2.5*S(t)); p.turn('spine',x=-4,y=-2*S(t)); p.turn('chest',x=-5,y=-2.5*S(t)); p.turn('head',x=2,y=4*S(t+.4)); p.tail(15,t,1,lift=-5); p.cloth(12,t,2,lift=16); p.ears((9+3*S(2*t),6)); k=S(2*t)
    p.arm('.R',up=(-.92,-.26,.22+.12*k),low=(-.80,-.34,.50+.22*k),finger=(-.78,-.34,.53+.3*S(2*t-.5)),back=(.30,.55,.78),curl=-8,twist=.7); grip(p,'.L'); pegs(p,-6)
def compress(p,u):                                                                            # deep in the spring: gathered up like a panther about to pounce
    t=PI2*u; p.off['pelvis']=SEAT+Vector((0,.014,-.026)); p.turn('pelvis',x=15); p.turn('spine',x=6); p.turn('chest',x=5); p.scale['chest']=(1.03,1.0,1.03); p.turn('head',x=-20); p.tail(4,t,1,lift=3,curl=-5); p.cloth(3,t,1,lift=-6); p.ears((15,15)); grip(p,'.L'); grip(p,'.R'); pegs(p)
def land(p,u):                                                                                # the bounce running through her after touching down
    k=math.exp(-4*u)*S(PI2*1.6*u); p.off['pelvis']=SEAT+Vector((0,0,-.026*k)); p.turn('pelvis',x=7+5*k); p.turn('spine',x=1+4*k); p.turn('chest',x=-1+5*k); p.turn('head',x=-7-8*k); p.tail(5,PI2*u,1,lift=8*k); p.cloth(4,PI2*u,1,lift=20*k); p.ears((14*k,12*k)); grip(p,'.L'); grip(p,'.R'); pegs(p)
def victory(p,u):                                                                             # dances on the pegs: hips, both paws up in turn, twirling tail
    t=PI2*u; b=abs(S(2*t)); p.off['pelvis']=SEAT+Vector((.020*S(t),0,.018+.034*b)); p.turn('pelvis',x=4,y=8*S(t)); p.turn('spine',y=-5*S(t),x=-3); p.turn('chest',x=-6,y=-5*S(t),z=6*S(t)); p.turn('head',x=-5,y=10*S(t+.3),z=5*S(t)); p.tail(18,t,2,lift=-3); p.cloth(16,t,2,lift=10); p.ears((7+6*S(2*t),0),(7-6*S(2*t),0))
    for K_ in SG: s=SG[K_]; k=S(2*t+(0 if s>0 else math.pi)); p.arm(K_,up=(s*(.92-.06*k),-.36,.26+.18*k),low=(s*(.50-.20*k),-.42,.80+.1*k),finger=(s*(.34-.34*k),-.28,.90),back=(s*.1,1,.1),curl=4,twist=.8); p.leg(K_,FOOT[K_]+Vector((0,0,.028*max(0,k))),toe=16*max(0,k),pole=(s*.80,-1,.10))
def fall(p,u):
    t=PI2*u; p.off['pelvis']=SEAT+Vector((0,0,.090)); p.turn('spine',x=-5+3*S(2*t)); p.turn('chest',x=-6+4*S(2*t),z=6*S(t)); p.turn('head',x=-10+5*S(2*t),y=8*S(t)); p.tail(20,t,2,lift=5); p.cloth(18,t,3,lift=26); p.ears((18,14))
    for K_ in SG:
        s=SG[K_]; h=2*t+(0 if s>0 else 2.2); p.arm(K_,up=(s*.90,-.34*C(h)-.10,.12+.46*S(h)),low=(s*.72,-.42*C(h+.7),.30+.66*S(h+.7)),curl=-10); f=STAND[K_]+Vector((s*.050,.02-.085*S(h)-.03,.060+.050*C(h))); p.leg(K_,f,toe=-18-16*S(h+.8),pole=(s*.5,-1,0))
def sad(p,u):                                                                                 # hanging head, ears flat
    t=PI2*u; p.off['pelvis']=SEAT+Vector((0,.006,-.012)); p.turn('pelvis',x=8); p.turn('spine',x=3); p.turn('chest',x=3+1.5*S(t)); p.turn('head',x=6+2*S(t),y=4*S(t)); p.tail(3,t,1,lift=4,curl=-4); p.cloth(3,t,1); p.ears((25+2*S(t),4),(27+2*S(t+1),4)); grip(p,'.L',dz=0); grip(p,'.R'); pegs(p)
# ---- in her car (seat, wheel and pedals are held by the game; hips stay at the origin of the seat)
CARS=Vector((0,-.018,-.352))                                                                  # hips of the model -> seat of the kart, so the clip can be checked together with the car
TAILC=[(-.050,.036,-.012),(-.110,.075,-.010),(-.180,.088,.004),(-.232,.080,.050),(-.250,.072,.126),(-.246,.066,.204),(-.250,.056,.280),(-.276,.046,.350),(-.318,.040,.402)]   # beside the seat, up over the side
def cartail(p,a,ph):
    b=p.pos('tail1'); q=b
    for i,t in enumerate(TAILC,1):
        k=max(0,i-4)/5; g=b+Vector(t)+Vector((-.030*a*k*(1+S(ph-.5*i)),.045*a*k*S(ph-.7*i),0)); o=(HD.get(f'tail{i+1}') or Vector(BN['tail9'][1]))-HD[f'tail{i}']; d=(g-q).normalized(); p.D[f'tail{i}']=o.rotation_difference(d).to_matrix(); q=q+d*o.length
def sit(p,t,lean=0):
    p.off['pelvis']=CARS; p.turn('pelvis',x=-9,y=1.0*S(t)); p.turn('spine',x=2+lean); p.turn('chest',x=3+1.0*S(2*t)+lean,y=-1.0*S(t)); breathe(p,2*t); p.turn('head',x=-2+1.0*S(2*t),y=1.5*S(t+1))
    for K_ in SG: s=SG[K_]; p.leg(K_,Vector((s*.112,-.130,.362)),toe=-28,pole=(s*.45,-.35,1))
def drive(p,u):
    t=PI2*u; sit(p,t); cartail(p,.5,t); p.cloth(6,t,2); p.ears((3*S(t),2))
    for K_ in SG: s=SG[K_]; p.arm(K_,wrist=(s*.122,-.150,.682),pole=(s*.8,.15,-.9),finger=(-s*.12,-.80,.58),back=(s*.25,.52,.82),curl=44)
def drivewin(p,u):                                                                            # both paws up over the windscreen, one after the other
    t=PI2*u; sit(p,t,-3); p.turn('chest',x=-6,y=-6*S(t),z=6*S(t)); p.turn('head',x=-6,y=9*S(t+.3),z=4*S(t)); cartail(p,1.0,2*t); p.cloth(14,t,2,lift=8); p.ears((7+6*S(2*t),0),(7-6*S(2*t),0))
    for K_ in SG: s=SG[K_]; k=S(2*t+(0 if s>0 else math.pi)); p.arm(K_,up=(s*(.86-.06*k),-.42,.30+.18*k),low=(s*(.40-.20*k),-.42,.84+.1*k),finger=(s*(.30-.34*k),-.28,.92),back=(s*.1,1,.1),curl=4,twist=.8)
def tpose(p,u):                                                                               # Rig/T_Front.png
    for K_ in SG: s=SG[K_]; p.arm(K_,up=(s,0,0),low=(s,0,0),finger=(s,0,0),back=(0,.12,1),curl=0)
def model(p,u):                                                                               # the calm standing pose of the turnaround
    for K_ in SG: rest_arm(p,K_)
    stand(p)
CLIPS=(('Ride',60,ride),('Idle',120,idle),('Strap',84,strapfn),('Wave',60,wavefn),('Wink',60,winkfn),('Mount',40,mount),('Air',40,airfn),('Compress',30,compress),('Land',24,land),('Victory',48,victory),('Fall',24,fall),('Sad',60,sad),('Drive',60,drive),('DriveWin',48,drivewin),('Model',4,model))
POSES=(('TPose',4,tpose),)
for c in CLIPS: clip(*c)
print('CLIPS',len(CLIPS))

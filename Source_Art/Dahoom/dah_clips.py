"""Dahoom's movements, 30 frames a second. Each function poses the figure for a phase t (0..2 pi over the clip); dah_build.py turns them into clips, view.py shows single moments.
The hands rest behind his back; the right one hides the flower."""
import math, numpy as np, dah_pose as DP, dah_ride as DR
S,C,PI=math.sin,math.cos,math.pi
ease=lambda x:(lambda c:c*c*(3-2*c))(max(0.,min(1.,x))); mix=lambda a,b,k:tuple(x+(y-x)*k for x,y in zip(a,b))
def bump(u,a,b): return S(PI*max(0.,min(1.,(u-a)/(b-a))))
def keys(u,*k):
    """value at u through (time, value) pairs, eased"""
    for (a,x),(b,y) in zip(k,k[1:]):
        if u<=b: return x+(y-x)*ease((u-a)/(b-a)) if u>=a else x
    return k[-1][1]
CUP=dict(curl=[[26,34,24],[30,36,26],[32,36,26]],spread=2.,thumb=[(.80,-.52,-.30),(.88,-.36,-.30),(.93,-.20,-.30)]); LOOSE=dict(curl=[[14,20,14],[18,22,14],[20,24,16]],spread=3.,thumb=[(.78,-.58,-.22),(.90,-.38,-.20),(.96,-.20,-.18)]); FLAT=dict(curl=[[2,4,2],[3,4,2],[4,5,3]],spread=2.,thumb=[(.76,-.64,-.06),(.92,-.38,-.05),(.97,-.22,0)])
# arms behind the back, measured on the upright figure and carried by the spine: wrist, where the elbow points, fingers, back of the hand
BACK={'.R':dict(wrist=(-.104,.288,.704),pole=(-1,.34,-.16),finger=(.90,.16,-.40),back=(.10,-1,-.08)),'.L':dict(wrist=(.108,.312,.664),pole=(1,.34,-.16),finger=(-.92,.08,-.32),back=(-.06,-1,.0))}
def behind(p,S_,dz=0.,k=.55):
    """k: how much the hands stay with the hips (1) or move with the leaning back (0)"""
    b=BACK[S_]; w=np.array(b['wrist'])+[0,0,dz]; q=p.at('spine',w)*(1-k)+p.at('pelvis',w)*k; R=p.d('pelvis'); return dict(wrist=tuple(q),pole=tuple(R@np.array(b['pole'],float)),finger=tuple(R@np.array(b['finger'],float)),back=tuple(R@np.array(b['back'],float)),shrug=2,fwd=-6)
def put(p,S_,a,hand): p.arm(S_,hand=hand,**a)
def blend(a,b,k): return {n:(mix(a[n],b[n],k) if isinstance(a[n],tuple) else a[n]+(b[n]-a[n])*k) for n in a}
def body(p,lean=0.,side=0.,twist=0.,b=0.,sink=0.,head=(0,0,0),shift=(0,0)):
    """lean forward and to his right (degrees), breath b (-1..1); the head stays up and looks ahead"""
    p.loc=np.array([shift[0]-.0012*side,shift[1]+.0021*lean,-sink-.0006*lean+.0025*b]); p.turn('pelvis',x=.30*lean,y=-.30*side,z=.25*twist); p.turn('spine',x=.36*lean+.4*b,y=-.36*side,z=.35*twist); p.turn('chest',x=.34*lean-1.0*b,y=-.34*side,z=.40*twist)
    p.turn('neck',x=-.30*lean+.5*b+.4*head[0],y=.20*side+.35*head[1],z=-.35*twist+.35*head[2]); p.turn('head',x=-.52*lean+.3*b+.6*head[0],y=.30*side+.65*head[1],z=-.65*twist+.65*head[2]); k=1+.010*b; p.scale['chest']=k; p.scale['neck']=1/k
def hidden(p): p.scale['flower']=.001; p.turn('flower')
def idle(p,t):
    """hands behind the back, a small friendly lean, breathing"""
    b=S(2*t); body(p,7,1.2*S(t),0,b,.004,(0,2.2*S(t+.5),1.5*S(t)),(.006*S(t),0)); z=.003*b; put(p,'.R',behind(p,'.R',z),'fist'); put(p,'.L',behind(p,'.L',z),'fist'); p.legs(); hidden(p)
def foot(g):
    """turns the foot by g degrees on the ball (heel up) or on the heel (toes up) -> how the ankle moves"""
    a=math.radians(g); y,z=(.203,.140) if g>0 else (-.072,.140); return y*S(a)+z*C(a)-z,g,y-(y*C(a)-z*S(a))
def rock(p,t):
    """happy waiting: rocks from the heels to the toes and back"""
    r=S(t); up=max(0,r); dn=max(0,-r); body(p,5+6*r,0,0,.3*S(2*t),-.016*up+.004+.010*bump(t/(2*PI),.42,.60),(-1.5*r,2.5*S(t+.8),0),(0,-.020*r)); z=.004*r
    put(p,'.R',behind(p,'.R',z),'fist'); put(p,'.L',behind(p,'.L',z),'fist'); l,g,f=foot(17*up-10*dn); p.legs((l,l),0,(g,g),(f,f)); hidden(p)
def lean(p,t):
    """Details/Idle.png: bends towards the cat, hands still behind the back"""
    b=S(t); body(p,37+.8*b,1.0*S(t+1),0,b,.014,(-2,3+1.5*S(t),0),(0,-.012)); put(p,'.R',behind(p,'.R'),'fist'); put(p,'.L',behind(p,'.L'),'fist'); p.legs(); hidden(p)
AZ=math.radians(40); OUT=(-C(AZ),-S(AZ),.0)                                      # the arm with the flower goes out to his right and forward, as in Details/Offer.png
def give(p,dz=0.,roll=0.,far=0.):
    q=p.at('chest',(-.462-.020*far,-.262-.018*far,1.112+dz)); return dict(wrist=tuple(q),pole=(-.42,.55,-.90),finger=(OUT[0],OUT[1],.10),back=(OUT[1],-OUT[0],.06+roll),shrug=5,fwd=8)
def side(p):
    """on the way: the hand swings round the hip"""
    q=p.at('spine',(-.420,.035,.775)); return dict(wrist=tuple(q),pole=(-1.,.75,.10),finger=(-.52,-.30,-.80),back=(-.70,.66,.25),shrug=4,fwd=0)
def flower(p,k,turn=52.,tip=0.): p.scale['flower']=max(.001,k); p.turn('flower',y=turn,x=tip)
def hold(p,t):
    """Details/Offer.png: arm out with the flower, the other hand stays behind the back"""
    b=S(t); body(p,9+.6*b,7+.8*S(t),-6,b,.008,(1,5+1.5*S(t),-20)); put(p,'.R',give(p,.006*S(t+.6),.03*S(t)),'fist'); put(p,'.L',behind(p,'.L'),'fist'); p.legs(); flower(p,1,52+4*S(t),2.5*S(2*t))
def offer(p,t):
    """one shot, 1.6 s: leans to the cat, the hand comes round from behind his back, offers the flower with a small nod"""
    u=t/(2*PI); l=keys(u,(0,7),(.30,22),(.42,21),(.72,7),(1,9)); s=keys(u,(0,0),(.34,2),(.74,9),(1,7)); tw=keys(u,(0,0),(.36,5),(.74,-9),(1,-6)); hz=keys(u,(0,0),(.25,-10),(.70,-24),(1,-20)); nod=5*bump(u,.70,.94); body(p,l,s,tw,0,keys(u,(0,.004),(.32,.022),(.60,.004),(1,.008)),(1+nod,keys(u,(0,0),(.3,3),(1,5)),hz))
    k1=ease((u-.30)/.24); k2=ease((u-.48)/.28); a=behind(p,'.R',.0); m=side(p); g=give(p,.030*bump(u,.62,.90),0,bump(u,.66,.96)); put(p,'.R',blend(blend(a,m,k1),g,k2),'fist'); put(p,'.L',behind(p,'.L'),'fist'); p.legs(); flower(p,ease((u-.10)/.14),keys(u,(0,0),(.45,0),(.80,60),(1,52)),keys(u,(0,0),(.40,0),(.60,-16),(.80,9),(1,0)))
def back(p,t):
    """one shot, 1.1 s: the arm goes back behind him"""
    u=t/(2*PI); body(p,keys(u,(0,9),(.45,12),(1,7)),keys(u,(0,7),(.5,2),(1,0)),keys(u,(0,-6),(.45,4),(1,0)),0,keys(u,(0,.008),(.5,.014),(1,.004)),(1,keys(u,(0,5),(1,0)),keys(u,(0,-20),(.8,0)))); k1=ease(u/.44); k2=ease((u-.32)/.44); put(p,'.R',blend(blend(give(p),side(p),k1),behind(p,'.R'),k2),'fist'); put(p,'.L',behind(p,'.L'),'fist'); p.legs(); flower(p,1-ease((u-.78)/.16),keys(u,(0,52),(.5,0)),keys(u,(0,0),(.25,12),(.6,0)))
def laugh(p,t):
    """one shot, 1.6 s: throws the head back and laughs, the shoulders shake"""
    u=t/(2*PI); k=keys(u,(0,0),(.20,1),(.72,1),(1,0)); sh=k*S(2*PI*6*u); body(p,7-13*k+1.4*sh,0,0,.8*sh,.004+.006*k+.006*sh*k,(-15*k+2.0*sh,3*k*S(2*PI*2*u),0)); put(p,'.R',behind(p,'.R',.004*sh),'fist'); put(p,'.L',behind(p,'.L',.004*sh),'fist'); p.legs(); hidden(p)
def neutral(p,t):
    """the pose of the turnaround: arms hanging, small loose fists"""
    b=S(t); p.loc=np.array([0,0,.0015*b]); p.turn('chest',x=-.5*b); p.turn('neck',x=.3*b); p.turn('head',x=.2*b); DP.drawn(p,t); p.legs(); hidden(p)
# ---------------------------------------------------------------- in his race car: the numbers of the seat, the wheel and the grip are in dah_ride.py, the twin of KartDriverRig
def atwheel(p,c,wt=0.):
    """both fists round the rim, as the game puts them -> arguments for p.arm(). fwd: where the shoulder rule of the game comes to rest, so that nothing moves when the game takes the hands over; the breath makes the chest one percent larger, the hands must not swim with it"""
    o=np.array(c['seat'])/c['size']-DR.M@p.pos('pelvis'); m=p.pos('chest'); k=p.scale.get('chest',1); out={}
    for S_,sd in (('.L',-1),('.R',1)): w,f,b=DR.hold(c,sd,wt); q=c['pole']; w=(w/c['size']-o)@DR.M; out[S_]=dict(wrist=tuple(m+(w-m)/k),pole=tuple(np.array([sd*q[0],q[1],q[2]])@DR.M),finger=tuple(f@DR.M),back=tuple(b@DR.M),shrug=0,fwd=14.4,auto=0)
    return out
def pedals(p,c):
    o=np.array(c['seat'])/c['size']-DR.M@p.pos('pelvis')
    for S_,sd in (('.L',-1),('.R',1)): a,q,g=c['ankle'],c['kneepole'],c['foot']; p.leg(S_,(np.array([sd*a[0],a[1],a[2]])/c['size']-o)@DR.M,np.array([sd*q[0],q[1],q[2]])@DR.M,DR.M.T@(DR.AA(sd*g[0],DR.ID[1])@DR.AA(g[1],DR.ID[0]))@DR.M)
def sitting(p,c,b=0.,pel=-10.,sp=3.,ch=3.,nk=-1.,hd=(-1.,0,0),side=0.,tw=0.):
    """hips tipped back into the seat, the back straight above them; the four degrees the game adds to the spine are already in here, so that the arms are right in the car, and taken out again at the end (release)"""
    p.turn('pelvis',x=pel); p.turn('spine',x=sp+c['lean']+.35*b,y=-.5*side,z=.5*tw); p.turn('chest',x=ch-.8*b,y=-.5*side,z=.5*tw); p.turn('neck',x=nk+.45*b+.4*hd[0],y=.4*side+.35*hd[1],z=.35*hd[2]); p.turn('head',x=.6*hd[0],y=.6*side+.65*hd[1],z=.65*hd[2]); k=1+.010*b; p.scale['chest']=k; p.scale['neck']=1/k
def release(p,c):
    X=DP.E(x=-c['lean'])
    for n in DP.BL:
        m=n
        while m and m!='spine': m=DP.PA[m]
        if m: p.D[n]=X@p.d(n)
def drive(p,t):
    """at the wheel: upright and relaxed, both fists round the rim, small breaths, the head looks ahead"""
    c=DR.CAR; b=S(2*t); sitting(p,c,b,hd=(-1.5-.9*b,1.1*S(t),3.2*S(t+.5))); a=atwheel(p,c); put(p,'.R',a['.R'],'fist'); put(p,'.L',a['.L'],'fist'); pedals(p,c); hidden(p); release(p,c)
def bloom(p,up,face):
    """the flower in the closed right hand: stem and blossom point where they are told to (space of the model); the stem may lean up to 54 degrees in the fist before its end shows"""
    A=lambda u,f:(lambda u,f:np.stack([u,f,np.cross(u,f)],1))(DP.unit(np.array(u,float)),DP.unit(DP.A_(f)-DP.unit(np.array(u,float))*(DP.unit(np.array(u,float))@DP.A_(f)))); p.scale['flower']=1; p.D['flower']=A(up,face)@A((0,-1,0),-DP.REST['.R'][:,2]).T
def cheer(p,t):
    """still in the seat: the right arm is up beside the crown and waves the flower, the left fist pumps twice (quick up, slower down), the body bounces and sways with it. He leans to his left, so that the raised arm goes over the roof rail of his car and not through it"""
    c=DR.CAR; k=lambda x:S(x+.4*S(x)); b=k(2*t); u=.5+.5*b; sw=S(t+.4); w=S(2*t+1.0); sitting(p,c,.8*b,sp=2.5-2.2*b,ch=-.5-2.6*b,nk=1,hd=(-6-2.5*b,16+3.5*S(t+.9),3+4*sw),side=-12+3*sw,tw=-5+3*b)
    e=p.at('chest',(-.415-.026*w,-.210-.010*w,1.320-.012*w+.013*b)); d=(-.35-.10*w,-.80,.28-.14*w); put(p,'.R',dict(wrist=tuple(e),pole=(-.95,-.90,.36),finger=d,back=(d[1],-d[0],.10),shrug=12+4*u,fwd=6),'fist')
    q=p.at('chest',(.342-.030*u,-.268-.026*u,.890+.096*u)); put(p,'.L',dict(wrist=tuple(q),pole=(.62,.50,-.85),finger=(-.10,-.74+.22*u,.62+.22*u),back=(.86,-.46,-.08),shrug=2+9*u,fwd=8),'fist'); pedals(p,c); bloom(p,(-.22-.22*S(2*t+.4),-.12,1),(-.18,-1,.16)); release(p,c)
CLIPS=(('Neutral',90,neutral,3),('Idle',120,idle,3),('Rock',84,rock,2),('Lean',90,lean,3),('Offer',48,offer,1),('Hold',90,hold,3),('Back',34,back,1),('Laugh',48,laugh,1),('Drive',90,drive,3),('Cheer',42,cheer,1))

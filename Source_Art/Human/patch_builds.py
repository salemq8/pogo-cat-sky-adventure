"""One-off: puts the shared posing code and the reworked clips into the three build scripts."""
H='E:/PogoCat/Source_Art/'
HEAD="""# ---------------------------------------------------------------- posing: shared by all three (../Human/pose.py)
sys.path.insert(0,os.path.join(H,'..','Human')); exec(compile(open(os.path.join(H,'..','Human','pose.py'),encoding='utf8').read(),'pose.py','exec'))
"""
CL={}
CL['Salem']='''def hang(p,S_,t=0,fwd=0,out=0):
    s=1 if S_=='.L' else -1; p.arm(S_,up=(s*(.50+out+.012*S(t)),.03-fwd,-.87),low=(s*(.25+.02*S(t)),-.26-fwd*1.6,-.94),finger=(s*.10,-.30-fwd,-.95),back=(s*.95,-.28,.10),hand='relax')
def idle(p,t):
    p.loc=Vector((.010*S(t),0,-.004+.003*S(2*t))); p.turn('pelvis',y=.9*S(t)); p.turn('spine',y=-1.2*S(t),x=.6*S(2*t)); p.turn('chest',x=-1.6*S(2*t),y=-.6*S(t)); p.turn('neck',x=1.0*S(2*t)); p.turn('head',y=1.2*S(t),z=1.5*S(t)); breathe(p,2*t); hang(p,'.L',2*t); hang(p,'.R',2*t+.4); p.legs()
def wave(p,t):
    k=S(3*t); p.loc=Vector((.022,0,-.006+.004*S(3*t))); p.turn('pelvis',y=1.5); p.turn('spine',y=3+.8*S(t)); p.turn('chest',y=3,x=-1.5,z=4+1.5*k); p.turn('neck',y=2); p.turn('head',y=4+1.5*S(3*t+.6),x=-1); breathe(p,2*t)
    p.arm('.R',up=(-.88,-.20,.26+.03*k),low=(-.36+.30*k,-.24,.90),finger=(-.36+.52*S(3*t-.55),-.18,.92),back=(.05,1,.12),hand='open',shrug=8); hang(p,'.L',2*t,out=.10); p.legs()
def wavebig(p,t):
    k=S(3*t); b=abs(S(1.5*t)); p.loc=Vector((.02,0,-.030+.050*b)); p.turn('pelvis',y=2.5); p.turn('spine',y=4+2*k); p.turn('chest',y=4+2*k,x=-4,z=5*k); p.turn('head',y=5+3*S(3*t+.6),x=-4)
    p.arm('.R',up=(-.80+.05*k,-.18,.50),low=(-.24+.52*k,-.20,.90),finger=(-.24+.80*S(3*t-.5),-.16,.90),back=(.05,1,.12),hand='open',shrug=12); p.arm('.L',up=(.80,-.10,-.55+.12*b),low=(.66,-.62,-.05+.22*b),finger=(.62,-.66,.10+.2*b),back=(.30,.25,.90),hand='open',hand2='relax',mix=.4); h=max(0,b-.72)*.10; p.legs((h,h),0,(16*max(0,b-.6),16*max(0,b-.6)))
def clap(p,t):
    o=.5+.5*C(2*t); o=o**1.3; b=1-o; p.loc=Vector((0,0,-.022+.022*o)); p.turn('spine',x=1.5*b,y=2*S(t)); p.turn('chest',x=-3+3*b,y=1.5*S(t)); p.turn('head',x=-3+4*b,y=4*S(t))
    for s,S_ in ((1,'.L'),(-1,'.R')): p.arm(S_,wrist=(s*(.050+.150*o),-.395+.02*o,.930+(.010 if s>0 else -.010)+.020*o),pole=(s*.80,.10,-.85),finger=(-s*(.10-.18*o),-.70,.70),back=(s*1,-.10*o,-.02),hand='flat',shrug=3)
    p.legs()
def thumbs(p,t):
    k=S(2*t); j=S(4*t)*max(0,C(t))**2; p.loc=Vector((.030,0,-.006+.005*S(2*t))); p.turn('pelvis',y=2.5); p.turn('spine',y=4+.8*S(t)); p.turn('chest',y=5,x=-2,z=2+1.5*k); p.turn('neck',y=2); p.turn('head',y=6+2*S(2*t+.6),x=-3); breathe(p,2*t)
    p.arm('.R',up=(-.84,-.18,.38),low=(-.36+.24*k,-.22,.90),finger=(-.36+.42*S(2*t-.5),-.18,.92),back=(.05,1,.12),hand='open',shrug=10)
    p.arm('.L',wrist=(.405,-.345-.012*j,1.000+.016*j),pole=(.9,.30,-.75),finger=(-.62,-.76,.16),back=(.76,-.64,.02),hand='thumb',shrug=4); p.legs()
def celebrate(p,t):
    u=t/(2*math.pi); 
    if u<.22: q=S(math.pi*u/.22); z=-.085*q; air=0
    elif u<.72: q=(u-.22)/.50; air=4*q*(1-q); z=.20*air
    else: q=(u-.72)/.28; z=-.075*S(math.pi*q); air=0
    up=max(0,min(1,(u-.10)/.18)) if u<.6 else max(0,1-(u-.68)/.30) if u>.68 else 1; up=up*up*(3-2*up); p.loc=Vector((0,0,z)); cr=max(0,-z)*140; p.turn('pelvis',x=cr*.5); p.turn('spine',x=cr*.5-3*air); p.turn('chest',x=cr*.4-7*air-2); p.turn('head',x=-cr*.8-5*air,y=3*S(t))
    for s,S_ in ((1,'.L'),(-1,'.R')): p.arm(S_,up=(s*(.80-.10*up),-.20,-.42+1.02*up),low=(s*(.46-.22*up),-.42+.20*up,.55+.42*up),finger=(s*(.40-.14*up),-.32+.14*up,.80),back=(s*.10,1,.15),hand='relax',hand2='open',mix=up,shrug=4+12*up)
    l=max(0,z); k=.06*air; p.legs((l+k,l+k*.6),.0,(22*air,16*air))
clip('Idle',120,idle,3); clip('Wave',60,wave); clip('WaveBig',40,wavebig); clip('Clap',24,clap,1); clip('ThumbsUp',60,thumbs); clip('Celebrate',30,celebrate,1)
'''
CL['Omar']='''def hang(p,S_,t=0,fwd=0,out=0):
    s=1 if S_=='.L' else -1; p.arm(S_,up=(s*(.52+out+.012*S(t)),.03-fwd,-.85),low=(s*(.24+.02*S(t)),-.24-fwd*1.6,-.95),finger=(s*.08,-.28-fwd,-.96),back=(s*.95,-.28,.06),hand='relax',hand2='fist',mix=.30)
def idle(p,t):
    p.loc=Vector((.010*S(t),0,-.004+.003*S(2*t))); p.turn('pelvis',y=.9*S(t)); p.turn('spine',y=-1.2*S(t),x=.6*S(2*t)); p.turn('chest',x=-1.6*S(2*t),y=-.6*S(t)); p.turn('neck',x=1.0*S(2*t)); p.turn('head',y=1.2*S(t),z=1.5*S(t)); breathe(p,2*t); hang(p,'.L',2*t); hang(p,'.R',2*t+.4); p.legs()
def pocket(p,S_,t=0):
    """hand tucked into the pocket under the hem, elbow out: his way of standing"""
    s=1 if S_=='.L' else -1; p.arm(S_,wrist=(s*(.338+.003*S(t)),-.055,.742+.003*S(t)),pole=(s*1,.35,-.10),finger=(-s*.42,-.12,-.90),back=(s*.88,-.22,-.40),hand='flat',hand2='relax',mix=.5,shrug=3)
def thumb(p,S_,x=.262,y=-.350,z=1.030,push=0,tilt=0):
    """the signature: a round fist in front of the shoulder, folded fingers to the viewer, thumb straight up"""
    s=1 if S_=='.L' else -1; p.arm(S_,wrist=(s*x,y-.030*push,z+.018*push),pole=(s*.95,.25,-.85),finger=(-s*(.46+.08*tilt),-.87,.14+.05*push),back=(s*.87,-.48,.03+.08*tilt),hand='thumb',shrug=4+3*push)
def idlepocket(p,t):
    idle(p,t); p.loc=Vector((-.022+.006*S(t),0,-.007+.003*S(2*t))); p.turn('pelvis',y=-3.0+.6*S(t)); p.turn('spine',y=2.2-.8*S(t),x=.6*S(2*t),z=-2); p.turn('chest',x=-1.6*S(2*t),y=2.4,z=-3); p.turn('neck',x=1.0*S(2*t)); p.turn('head',y=-2.5+1.0*S(t),z=1.5*S(t)); breathe(p,2*t); hang(p,'.R',2*t+.4); pocket(p,'.L',2*t); p.legs()
def thumbs(p,t):
    k=max(0,S(2*t))**2; p.loc=Vector((-.024,-.004,-.008+.006*k)); p.turn('pelvis',y=-3.0); p.turn('spine',y=2.5+.6*S(t),z=4); p.turn('chest',y=3.0,x=-2+1.5*k,z=6); p.turn('neck',y=3); p.turn('head',y=8+1.5*S(t),x=1+3*k,z=-3); breathe(p,2*t); thumb(p,'.R',push=k,tilt=.4*S(t)); pocket(p,'.L',2*t); p.legs()
def nod(p,t):
    """encouragement after a fall: leans in, thumb up, two friendly nods"""
    k=max(0,S(2*t))**1.5; p.loc=Vector((-.016,-.020,-.012)); p.turn('pelvis',y=-2,x=2); p.turn('spine',y=2,x=4,z=3); p.turn('chest',y=2,x=3+1.5*k,z=5); p.turn('neck',x=2+3*k,y=2); p.turn('head',y=5,x=-4+11*k,z=-2); breathe(p,2*t); thumb(p,'.R',y=-.365,z=1.020,push=.5+.5*S(2*t-.7)); pocket(p,'.L',2*t); p.legs()
def double(p,t):
    k=max(0,S(2*t))**1.5; b=abs(S(t)); p.loc=Vector((.010*S(t),0,-.016+.016*k)); p.turn('pelvis',y=1.5*S(t)); p.turn('spine',y=2*S(t),x=-1); p.turn('chest',x=-4+3*k,y=1.5*S(t)); p.turn('neck',y=2+1.5*S(t),x=1.5*k); p.turn('head',y=6+3*S(t),x=-3+8*k)
    thumb(p,'.R',x=.240,y=-.352,z=1.015,push=k); thumb(p,'.L',x=.240,y=-.352,z=1.015,push=k); p.legs()
def cheer(p,t):
    """one-shot: dips, springs up with both thumbs, lands in the first frame of Double"""
    u=t/(2*math.pi); dip=S(math.pi*min(1,u/.30)) if u<.30 else 0; q=(u-.30)/.36; air=4*q*(1-q) if 0<q<1 else 0; land=S(math.pi*min(1,(u-.66)/.24)) if u>.66 else 0; up=ease((u-.16)/.26); st_=ease((u-.62)/.30)
    p.loc=Vector((0,0,-.075*dip+.150*air-.050*land-.016*st_)); cr=70*(dip*.075+land*.050); p.turn('pelvis',x=cr*.9); p.turn('spine',x=cr*.9-3*air); p.turn('chest',x=cr*.7-6*air-4*st_); p.turn('neck',y=2*st_); p.turn('head',x=-cr*1.3-5*air-3*st_,y=6*st_)
    rise=up*(1-st_)
    for S_ in ('.R','.L'): thumb(p,S_,x=.262-.022*st_+.030*rise,y=-.290-.062*ease((u-.10)/.3),z=.900+.115*up+.170*rise,push=0,tilt=.6*rise)
    l=max(0,.150*air); p.legs((l*.95,l*.75),0,(24*air,18*air))
clip('Idle',120,idle,3); clip('IdlePocket',120,idlepocket,3); clip('ThumbsUp',60,thumbs); clip('Encourage',60,nod); clip('Double',48,double); clip('Cheer',30,cheer,1)
'''
CL['Dhari']='''# ---- targets of one arm: wrist, elbow pole, finger direction, back of the hand, hand shape, shrug, shoulder forward
FOLD={'.R':dict(wrist=(-.050,-.352,.905),pole=(-.95,.05,-.40),finger=(.95,-.06,.16),back=(-.04,-.98,.10),hand=('flat','cup',.35),shrug=2,fwd=20,size=1.10),      # lies underneath, fingers under the other arm
      '.L':dict(wrist=(.075,-.420,.985),pole=(.95,.05,-.40),finger=(-.93,.18,-.30),back=(-.10,-.95,.24),hand=('cup','grip',.45),shrug=4,fwd=26,size=1.10)}            # lies on top, his hand holds the other arm
def fists(S_,out=0,up=0): s=1 if S_=='.L' else -1; return dict(wrist=(s*(.500+out),-.110,1.470+up),pole=(s*1,-.10,-.75),finger=(s*.03,-.14,1),back=(s*.35,.93,.10),hand=('fist','fist',0),shrug=14,fwd=4,size=1.06)
def claps(S_,o): s=1 if S_=='.L' else -1; return dict(wrist=(s*(.046+.115*o),-.415,1.000-.012*o),pole=(s*.85,.10,-.90),finger=(-s*(.06-.12*o),-.58,.81),back=(s*1,-.10*o,.02),hand=('flat','flat',0),shrug=4,fwd=20,size=1.06)
def spring(S_): s=1 if S_=='.L' else -1; return dict(wrist=(s*.445,-.290,1.135),pole=(s*.7,.35,-.85),finger=(s*.22,-.42,.88),back=(-s*.12,.90,.40),hand=('open','open',0),shrug=10,fwd=8,size=1.04)
def palm(x=0,z=0): return dict(wrist=(-.190+x,-.390,1.375+z),pole=(-.90,-.10,-.70),finger=(.74,-.16,.62),back=(-.24,-.93,.10),hand=('flat','cup',.45),shrug=14,fwd=24,size=1.12)
def put(p,S_,a,b=None,k=0):
    """arm pose a, or a blend towards pose b"""
    h=HS.shape(*a['hand'])
    if b is not None:
        h=HS.shape(h,HS.shape(*b['hand']),k); a={n:(mixv(a[n],b[n],k) if isinstance(a[n],tuple) else a[n]+(b[n]-a[n])*k) for n in a if n!='hand'}
    a={n:v for n,v in a.items() if n!='hand'}; p.arm(S_,hand=h,**a)
def lift(a,z=0,y=0): a=dict(a); w=a['wrist']; a['wrist']=(w[0],w[1]+y,w[2]+z); return a
'''
for n in CL:
    p=f'{H}{n}/{n.lower()}_build.py'; s=open(p,encoding='utf8').read()
    if 'pose.py' in s: continue
    a=s.index('# ---------------------------------------------------------------- posing')
    if n=='Dhari':
        b=s.index('def proud(p,t'); s=s[:a]+HEAD+CL[n]+s[b:]
    else:
        m='arm.animation_data.action=bpy.data.actions[\'Idle\']; sc.frame_set(0)'; b=s.index('# ---------------------------------------------------------------- light version') if n=='Omar' else s.index(m); s=s[:a]+HEAD+CL[n]+s[b:]
    open(p,'w',encoding='utf8').write(s); print(n,'ok')

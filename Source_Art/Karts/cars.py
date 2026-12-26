"""The four cars of Streamer Party, one design per driver (Blender 5.1).
blender -b --python cars.py -- [preview] [cat salem ...]     preview = pictures only, otherwise Cars.blend + Cars.fbx for Unity"""
import sys, os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from car_kit import *
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
FBX=os.path.join(HERE,'..','..','StreamerParty_Unity','Assets','PogoCat','Models')
WHITE_=(1,1,1); CREAMY=hexc('FFF6E8'); GOLD=hexc('FFC63D')
UP=(0,0,1); DOWN=(0,0,-1)

def row(y,zc,zf,w,zs,zb,xf=.72,tuck=.95): return (y,[(0,zc),(.42*w,zc-.004),(xf*w,zf),(.955*w,zs+.035),(w,zs-.055),(tuck*w,zb+.04),(tuck*w*.86,zb),(0,zb)])
def wells(front,rear,xi=.33):
    """Four wheel arch cutters, (y,z,r) front and rear."""
    out=[]
    for y,z,r in (front,rear):
        out+=[(arch(xi,1.2,(y,z),r),1),(arch(-1.2,-xi,(y,z),r),1)]
    return out
def tub(y0,y1,w,z0,z1=1.4,r=.07,cz=None): return box((0,(y0+y1)/2,(z0+z1)/2),(w,(y1-y0)/2,(z1-z0)/2),r,seg=3)
def rimline(skin,w,y0,y1,rad,z=1.2,r=.018,lift=.004):
    """Rounded trim round the cockpit opening, following the bodywork."""
    pts=[]; 
    for x,y in rrect(w+r*.8,(y1-y0)/2+r*.8,rad,8,0,(y0+y1)/2):
        h,_=skin.top(x*1.02,(y-(y0+y1)/2)*1.02+(y0+y1)/2,z)
        if h is None: h=pts[-1] if pts else V((x,y,.5))
        pts.append(V((x,y,h.z+lift)))
    n=len(pts); zs=[sum(pts[(i+k)%n].z for k in range(-3,4))/7 for i in range(n)]; pts=[V((p.x,p.y,z)) for p,z in zip(pts,zs)]; pts.append(pts[0]); pts.append(pts[1]); return tube(pts,[r,r],seg=10,sub=1,caps=1)
def seat(t,c1,c2,z=.375,back=.86,w=.205,tilt=-10,y=.315,quilt=True,ridge=None):
    """Bucket seat: cushion, back with side bolsters, stitched channels."""
    t.put(box((0,.12,z-.035),(w,.20,.045),.040,rx(4),3),c1); R=rx(tilt); h=(back-z)/2
    t.put(box((0,y+.03,z+h),(w*1.02,.040,h),.036,R,3),c1)
    for s in (1,-1): t.put(box((s*w*.98,y-.005,z+h*.86),(.034,.062,h*.80),.030,R,3),c2); t.put(box((s*w*.98,.14,z+.005),(.032,.18,.045),.028,None,3),c2)
    if quilt:
        for k in range(4): t.put(box((0,y-.018+(k-1.5)*.0-(.176*(z+h*(.45+.36*k)-z-h)),z+h*(.45+.36*k)),(w*.80,.014,h*.135),.012,R,3),mix(c1,WHITE_,.18))
    if ridge: t.put(box((0,y+.03-.176*h,back-.01),(w*.7,.046,.03),.028,R,3),ridge)
def bucket(t,c1,c2,ridge,back=.76,y=.372,w=.232):
    """Seat of Salem and Omar, shaped after their backs: thin shell right behind the hoodie, low wings beside it, nothing that reaches into the body."""
    t.put(box((0,.11,.232),(w,.22,.036),.030,rx(3),3),c1); z=.25; h=(back-z)/2; R=rx(-3)
    t.put(box((0,y,z+h),(w,.026,h),.024,R,3),c1); t.put(box((0,y+.026,z+h*1.02),(w*.72,.012,h*.80),.011,R,3),c2)
    for s in (1,-1): t.put(box((s*(w+.004),y-.034,z+h*.62),(.018,.052,h*.56),.016,R@rz(9*s),3),c2)
    t.put(box((0,y+.002+h*.045,back-.006),(w*.74,.031,.024),.022,R,3),ridge)
    for s in (1,-1): t.put(box((s*.080,y+.036+h*.03,back-.085),(.026,.008,.030),.007,R,3),ridge)
def dash(t,c,y=-.31,z=.565,w=.27,dial=WHITE_):
    t.put(box((0,y,z),(w,.055,.045),.036,rx(-18),4),c)
    for x,r in ((-.075,.036),(.075,.036),(0,.024)): 
        q=rx(62); t.put(lathe([(r,0),(r,.012),(r*.8,.016),(r*.8,.010),(.001,.010)],seg=20,c=(x,y+.050,z+.012),rot=q),lambda p,x=x:DARKT if abs(p.x-x)>r*.86 else dial)
    t.put(tube([(0,y+.02,z+.01),(0,-.165,.660)],[.020,.018],seg=12,sub=1,caps=1),DARKT)
def lamp(t,skin,x,z,r,y=-2,ring=CHROME,glass=LAMP,deep=.05,both=True):
    """Round headlamp standing on the nose."""
    h,_=skin.hit((x,y,z),(0,1,0)); 
    if h is None: return
    p=(x,h.y+.02,z); q=Matrix.Rotation(math.pi/2,3,'X'); f=t.both if both else t.put
    f(lathe([(r*.80,-.05),(r*1.04,-.02),(r*1.10,deep-.012),(r*1.06,deep),(r*.94,deep+.002),(r*.92,deep-.010)],seg=28,c=p,rot=q),ring); f(ellipsoid((x,p[1]-deep+.012,z),(r*.94,r*.34,r*.94),seg=24,rings=14),glass if glass is LAMP else (lambda v:mix(glass,WHITE_,sst(z-r*.2,z+r*.6,v.z))))
def ears(m,x,y,z,s,out,inn,lean=14,tuft=None):
    def sh(v): v=v.copy(); k=1-.80*max(0,v.z); v.x*=k; v.y*=k; return v
    for q in (1,-1):
        R=ry(lean*q); m.put(ellipsoid((q*x,y,z),(.098*s,.050*s,.150*s),rot=R,seg=24,rings=16,shape=sh),out); 
        for d in (1,-1): m.put(ellipsoid((q*x,y+d*.030*s,z-.006*s),(.060*s,.028*s,.102*s),rot=R,seg=20,rings=12,shape=sh),inn)
        if tuft: m.put(tube([R@V((0,0,.12*s))+V((q*x,y,z)),R@V((0,0,.21*s))+V((q*x,y,z))],[.018*s,.004],seg=8,sub=3,caps=1),tuft)
def paw(m,skin,frame,s,col,cx=0,cy=0,rise=.006):
    m.raw(drape(skin,frame,circ(.078*s,24,cx,cy-.036*s,.062*s),.004,rise),col)
    for a,b,w,h in ((-.094,.026,.030,.040),(-.036,.078,.031,.043),(.036,.078,.031,.043),(.094,.026,.030,.040)): m.raw(drape(skin,frame,circ(w*s,16,cx+a*s,cy+b*s,h*s),.004,rise),col)

# ================================================================== CAT - dune buggy: high, open, knobbly, springs you can see
def cat():
    P,A,T=Part(),Part(),Part(); hw=.36
    def r(y,zt,w,zb,cr=.05): return (y,[(0,zt),(w*.55,zt-.006),(w*.90,zt-cr),(w,zt-cr-.07),(w*.96,(zt+zb)/2-.02),(w*.82,zb+.02),(w*.55,zb),(0,zb)])
    b=cage([r(-1.00,.415,.17,.315,.03),r(-.96,.455,.235,.29),r(-.80,.520,.285,.25),r(-.58,.585,.320,.215),r(-.40,.640,.365,.20),r(-.20,.640,.405,.19),r(.10,.600,.415,.19),r(.36,.610,.405,.19),r(.52,.600,.36,.20),r(.64,.550,.30,.23),r(.68,.520,.24,.26)],sub=2); full=Skin(b)
    cut(b,[(tub(-.40,.44,.275,.245),1),(box((.62,.03,.60),(.30,.16,.105),.09,seg=3),2),(box((-.62,.03,.60),(.30,.16,.105),.09,seg=3),2)]); sk=Skin(b)
    P.raw(take(b,0),WHITE_); T.raw(take(b,1),hexc('4A3B4E')); P.raw(take(b,2),WHITE_)
    # bonnet: teal racing stripe, scoop, seams, straps
    A.raw(ribbon(full,[(0,-.985,1),(0,-.80,1),(0,-.60,1),(0,-.43,1)],DOWN,lambda k:.115+.05*k,.005),WHITE_)
    for s in (1,-1): A.raw(ribbon(full,[(s*.150,-.93,1),(s*.165,-.70,1),(s*.185,-.45,1)],DOWN,.022,.005),WHITE_); T.raw(ribbon(full,[(s*.205,-.88,1),(s*.235,-.66,1),(s*.262,-.45,1)],DOWN,.009,.0025,edge=.004),DARKT)
    P.put(loft([(-.72,0,.565,.03,.012,3),(-.69,0,.590,.075,.028,3),(-.58,0,.620,.082,.032,3),(-.47,0,.640,.060,.016,3),(-.43,0,.640,.02,.01,3)],24,4),WHITE_); T.put(box((0,-.715,.592),(.060,.012,.020),.010,None,3),BLACK)
    for s in (1,-1): T.put(box((s*.225,-.60,.590),(.030,.030,.010),.008,rx(-14)),METAL)
    # paw badge on the doors
    for s in (1,-1): A.raw(drape(sk,((s*1,-.045,.395),(0,s*-1.0,0),(0,0,1)),circ(.088),.004,.004),WHITE_); paw(T,sk,((s*1,-.045,.395),(0,s*-1.0,0),(0,0,1)),.62,CREAMY,rise=.012)
    # fenders on stays, thick and rounded
    def fender(y,z,R,a0,a1,x0,x1,th=.022):
        n=22; vs=[];fs=[]; prof=[(x0,-.020),(x0+.012,.004),((x0+x1)/2,.022),(x1-.030,.012),(x1-.004,-.012),(x1+.004,-.055),(x1-.012,-.055),(x1-.022,-.018),((x0+x1)/2,-.004),(x0+.014,-.022)]; k=len(prof)
        for i in range(n+1):
            t=i/n; a=math.radians(a0+(a1-a0)*t); e=min(1,min(t,1-t)*9); e=.55+.45*math.sin(e*math.pi/2)
            for x,d in prof: rr=R+d*(1 if d>-.05 else e); xm=(x0+x1)/2; vs.append((xm+(x-xm)*(.80+.20*e),y+rr*math.cos(a),z+rr*math.sin(a)))
        for i in range(n):
            for j in range(k): fs.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
        fs+= [tuple(range(k))[::-1],tuple(range(n*k,(n+1)*k))]; return vs,fs
    P.both(fender(-.60,.27,.330,28,168,.395,.665),WHITE_); P.both(fender(.56,.315,.385,18,158,.395,.715),WHITE_)
    for y,z,R,a in ((-.60,.27,.330,60),(-.60,.27,.330,125),(.56,.315,.385,55),(.56,.315,.385,118)):
        t=math.radians(a); T.both(tube([(.30,y+.6*R*math.cos(t),z+.62*R*math.sin(t)),(.46,y+R*.99*math.cos(t),z+R*.99*math.sin(t))],[.013,.013],seg=8,sub=1,caps=1),DARKT)
    # wishbones and coil springs
    for y,z in ((-.60,.27),(.56,.315)):
        for dy in (-.10,.10): T.both(tube([(.24,y+dy,.275),(.46,y+dy*.25,z-.03)],[.017,.015],seg=10,sub=1,caps=2),GREY)
        T.both(tube([(.255,y,.505),(.435,y,z+.01)],[.014,.014],seg=10,sub=1,caps=2),METAL); T.both(spring((.27,y,.485),(.42,y,z+.035),.036,.0095,5),GOLD); T.both(disc((.265,y,.495),(.18,0,-.19),.042,.018,18),DARKT)
    # roll hoop with ears, braces, lamps
    c=hexc('2FB5AC'); 
    hoop=[(.375,.41,.40),(.375,.415,.72),(.345,.42,.98),(.24,.425,1.085),(0,.425,1.105),(-.24,.425,1.085),(-.345,.42,.98),(-.375,.415,.72),(-.375,.41,.40)]; A.put(tube(hoop,[.030,.030],seg=16,sub=6,caps=3),WHITE_)
    A.both(tube([(.335,.44,.96),(.30,.66,.74),(.255,.80,.47)],[.024,.024],seg=14,sub=6,caps=3),WHITE_); A.put(tube([(.35,.425,.80),(0,.43,.80),(-.35,.425,.80)],[.020,.020],seg=12,sub=4,caps=2),WHITE_)
    ears(T,.225,.425,1.135,.86,hexc('F6A04D'),hexc('F7A3A8'),12)
    for x in (.085,-.085): T.put(disc((x,.405,1.155),(0,-1,0),.056,.060,24,.35),DARKT); T.put(ellipsoid((x,.374,1.155),(.048,.018,.048),seg=20,rings=10),LAMP)
    # nose: bull bar, two big lamps, tow hook
    for z,w in ((.285,.27),(.43,.25)): T.put(tube([(w+.035,-.90,z),(w,-1.02,z),(0,-1.07,z),(-w,-1.02,z),(-w-.035,-.90,z)],[.022,.022],seg=12,sub=6,caps=2),DARKT)
    for x in (.13,-.13): T.put(tube([(x,-1.050,.23),(x*1.02,-1.058,.36),(x*1.05,-1.02,.50)],[.019,.019],seg=12,sub=4,caps=3),DARKT)
    T.put(box((0,-1.04,.268),(.17,.018,.050),.016,rx(12)),METAL)
    for s in (1,-1): T.put(disc((s*.262,-.905,.515),(0,-1,.05),.082,.075,28,.3),DARKT); T.put(ellipsoid((s*.262,-.946,.518),(.070,.026,.070),seg=26,rings=12),LAMP); T.put(torus((s*.262,-.942,.518),.072,.009,rot=rx(90),seg=28,sec=8),METAL)
    # engine out in the open, stacked pipes, spare wheel with a paw
    T.put(box((0,.70,.42),(.165,.115,.105),.03),hexc('6B677A')); 
    for k in range(4): T.put(box((0,.70,.345+k*.045),(.185,.130,.009),.006),hexc('A6A9B8'))
    T.put(disc((0,.70,.555),(0,0,1),.085,.055,24,.3),METAL); T.put(disc((0,.70,.588),(0,0,1),.070,.016,24,.3),hexc('FF8A3D'))
    T.both(tube([(.17,.68,.44),(.26,.74,.43),(.285,.90,.50),(.285,.985,.64)],[.030,.032,.034,.040],seg=16,sub=6,caps=2),lambda p:mix(METAL,hexc('8B90A6'),sst(.52,.62,p.z))); T.both(disc((.285,.992,.655),(0,.35,1),.032,.012,16),BLACK)
    R0=Part(); R0.solid=True; tyre(R0,.200,.13,.115,groove=0,knob=0,seg=36); q=Matrix.Rotation(math.radians(90),3,'Z')@Matrix.Rotation(0,3,'X')
    vs=[q@V(v)+V((0,.900,.475)) for v in R0.v]; T.raw((vs,R0.f),RUBBER); A.put(disc((0,.945,.475),(0,1,0),.128,.045,32,.5),WHITE_)
    T.put(ellipsoid((0,.968,.448),(.048,.014,.038),seg=18,rings=8),CREAMY)
    for a,bz in ((-.058,.018),(-.022,.050),(.022,.050),(.058,.018)): T.put(ellipsoid((a,.968,.475+bz),(.019,.012,.026),seg=12,rings=8),CREAMY)
    T.put(tube([(.20,.80,.30),(.21,.99,.30),(0,1.02,.30),(-.21,.99,.30),(-.20,.80,.30)],[.020,.020],seg=12,sub=5,caps=2),DARKT)
    for s in (1,-1): T.put(disc((s*.225,1.005,.335),(0,1,0),.036,.030,20,.35),DARKT); T.put(ellipsoid((s*.225,1.020,.335),(.029,.012,.029),seg=16,rings=8),REDL)
    seat(T,hexc('2FB5AC'),hexc('238F88'),ridge=CREAMY); dash(T,hexc('5A4A5E'),y=-.335,z=.60); T.raw(rimline(sk,.275,-.40,.44,.07),DARKT)
    # side steps
    A.both(tube([(.40,-.27,.225),(.475,-.17,.205),(.49,.06,.205),(.46,.19,.215)],[.022,.024,.024,.022],seg=12,sub=5,caps=3),WHITE_)
    def w(r_,wd,front):
        m=Part(); m.solid=True; rim=r_*.56; tyre(m,r_,wd,rim,groove=0,knob=.030); rimbase(m,rim,wd,CREAMY,hexc('4B4458'),.34); brake(m,rim,wd,None)
        for k in range(6): spoke(m,2*math.pi*k/6,rim*.20,rim*.97,rim*.17,rim*.13,wd*.30,wd*.43,.022,CREAMY)
        hub(m,wd*.33,rim*.34,GOLD,6,hexc('8A5A2A'),hexc('FF8A3D')); 
        for k in range(12): a=2*math.pi*k/12; m.put(disc((wd*.475,rim*.99*math.sin(a),rim*.99*math.cos(a)),(1,0,0),.008,.010,8),METAL)
        return m
    return dict(paint=P,accent=A,trim=T,wf=w(.27,.20,1),wr=w(.315,.27,0),F=(.53,.27,-.60),R=(.555,.315,.56))

# ================================================================== BASBOUSA - round little cabrio, chrome, whitewalls, bow and hearts
def basbousa():
    P,A,T=Part(),Part(),Part(); fr,rr=(-.60,.235,.292),(.56,.255,.310)
    b=cage([row(-1.035,.335,.335,.30,.31,.235),row(-1.00,.415,.40,.44,.345,.19),row(-.90,.500,.490,.575,.395,.155),row(-.75,.555,.585,.655,.455,.14),row(-.58,.585,.622,.685,.480,.14),row(-.42,.610,.590,.665,.470,.14),row(-.22,.620,.560,.635,.455,.14),row(.05,.590,.550,.625,.450,.14),row(.30,.600,.575,.645,.460,.14),row(.52,.610,.632,.690,.490,.14),row(.70,.590,.605,.670,.480,.15),row(.86,.530,.510,.580,.420,.17),row(.97,.430,.415,.440,.355,.21),row(1.01,.345,.345,.30,.32,.25)],sub=2); full=Skin(b)
    # the bonnet stands between the wings: a soft groove each side
    cut(b,[(tub(-.40,.42,.285,.245),2)]+wells(fr,rr)); sk=Skin(b); P.raw(take(b,0),WHITE_); T.raw(take(b,1),DARKT); T.raw(take(b,2),hexc('7A4A5C'))
    for y,z,r in (fr,rr): P.rawboth(lip(full,.95,(y,z),r-.012,.030,2,178),WHITE_)
    # cream lower flanks with a chrome line
    for s in (1,-1):
        d=(-s,0,0); T.raw(ribbon(sk,[(s*1,-.300,.345),(s*1,-.10,.330),(s*1,.10,.330),(s*1,.245,.345)],d,.018,.010,across=4),CHROME); A.raw(ribbon(sk,[(s*1,-.300,.262),(s*1,-.10,.250),(s*1,.10,.250),(s*1,.245,.262)],d,.135,.006,across=6),mix(WHITE_,WHITE_,1))
        T.raw(ribbon(sk,[(s*1,-.235,.520),(s*1,-.245,.40),(s*1,-.215,.225)],d,.008,.0025,edge=.004),hexc('B0405E')); T.raw(ribbon(sk,[(s*1,.215,.520),(s*1,.225,.40),(s*1,.190,.225)],d,.008,.0025,edge=.004),hexc('B0405E'))
        h,_=sk.hit((s*1,.135,.455),d); T.put(tube([(h.x-s*.006,.095,.455),(h.x+s*.020,.115,.457),(h.x+s*.020,.165,.457),(h.x-s*.006,.185,.455)],[.010,.010],seg=10,sub=4,caps=2),CHROME)
        T.put(box((s*.640,-.02,.150),(.045,.30,.022),.020),hexc('5A3A48')); T.put(tube([(s*.688,-.30,.152),(s*.692,0,.150),(s*.688,.26,.152)],[.010,.010],seg=8,sub=3,caps=2),CHROME)
    # nose: heart grille, big round eyes, chrome bumper
    fz=((0,-2,.405),(-1,0,0),(0,0,1)); T.raw(drape(full,fz,heartpts(.120,0,.004),.004,.0),CHROME); T.raw(drape(full,fz,heartpts(.098,0,.004),.009,.0),hexc('5A2F42'))
    for k in range(-2,3): T.raw(ribbon(full,[(k*.033,-2,.345+abs(k)*.022),(k*.033,-2,.445-(.0 if k else .022))],(0,1,0),.009,.014,sub=6,across=3),CHROME)
    lamp(T,full,.365,.430,.098,deep=.060); 
    for s in (1,-1): T.put(tube([(s*.365,-1.045,.535),(s*.365,-.985,.548),(s*.365,-.90,.553)],[.010,.014,.008],seg=10,sub=4,caps=2),CHROME)
    T.put(tube([(.565,-.86,.205),(.50,-1.005,.205),(.26,-1.085,.205),(0,-1.100,.205),(-.26,-1.085,.205),(-.50,-1.005,.205),(-.565,-.86,.205)],[.032,.036,.036,.032],seg=16,sub=8,caps=4,flat=.8),CHROME)
    for s in (1,-1): T.put(ellipsoid((s*.20,-1.098,.225),(.028,.030,.056),seg=16,rings=10),CHROME); T.put(ellipsoid((s*.50,-.990,.300),(.034,.022,.030),seg=16,rings=10),hexc('FFB347'))
    # bonnet: chrome spine, seams, gold heart
    T.raw(ribbon(full,[(0,-.985,1),(0,-.75,1),(0,-.46,1)],DOWN,lambda k:.016+.010*k,.009,across=3),CHROME)
    for s in (1,-1): T.raw(ribbon(full,[(s*.205,-.950,1),(s*.262,-.80,1),(s*.285,-.60,1),(s*.262,-.43,1)],DOWN,.009,.0025,edge=.004),hexc('B0405E'))
    A.raw(ribbon(full,[(.115,-.965,1),(.135,-.75,1),(.150,-.44,1)],DOWN,.030,.005),WHITE_); A.raw(ribbon(full,[(-.115,-.965,1),(-.135,-.75,1),(-.150,-.44,1)],DOWN,.030,.005),WHITE_)
    # little windscreen: chrome frame with a pale pane
    fp=[(.315,-.375,.585),(.300,-.340,.730),(.235,-.322,.790),(0,-.318,.800),(-.235,-.322,.790),(-.300,-.340,.730),(-.315,-.375,.585)]; T.put(tube(fp,[.014,.014],seg=12,sub=6,caps=2),CHROME)
    for s in (1,-1): T.put(tube([(s*.325,-.33,.605),(s*.405,-.335,.650)],[.008,.008],seg=8,sub=1,caps=1),CHROME); T.put(ellipsoid((s*.425,-.330,.668),(.046,.024,.034),seg=18,rings=10),lambda p:hexc('BFE6F5') if p.y>-.322 else CHROME)
    # tail: ears, bow, heart lights, bumper, twin pipes, number plate
    ears(T,.225,.545,.700,.92,hexc('8A6F62'),hexc('F2B7B2'),16,None); bow=hexc('FFF3E0')
    for s in (1,-1): T.put(ellipsoid((s*.105,.700,.660),(.105,.055,.062),rot=ry(-20*s),seg=24,rings=14),bow); T.put(ellipsoid((s*.105,.745,.660),(.060,.020,.030),rot=ry(-20*s),seg=18,rings=10),hexc('FFC9D4')); T.put(tube([(s*.02,.715,.640),(s*.075,.80,.590),(s*.120,.88,.545)],[.030,.036,.024],seg=12,sub=5,caps=3,flat=.5),bow)
    T.put(ellipsoid((0,.712,.660),(.040,.046,.042),seg=18,rings=12),hexc('FFD35C'))
    for s in (1,-1): T.raw(drape(full,((s*.345,2,.425),(1,0,0),(0,0,1)),heartpts(.075),.004,.0),CHROME); T.raw(drape(full,((s*.345,2,.425),(1,0,0),(0,0,1)),heartpts(.058),.008,.018),REDL)
    T.put(tube([(.545,.86,.225),(.48,.985,.225),(.25,1.060,.225),(0,1.072,.225),(-.25,1.060,.225),(-.48,.985,.225),(-.545,.86,.225)],[.030,.034,.034,.030],seg=16,sub=8,caps=4,flat=.8),CHROME); T.put(box((0,1.030,.330),(.095,.014,.042),.012,rx(-14)),CREAMY); T.put(ellipsoid((0,1.050,.331),(.022,.006,.020),seg=14,rings=8),hexc('FF6F91'))
    for x in (.115,-.115): T.put(tube([(x,.80,.150),(x,1.045,.148)],[.030,.034],seg=16,sub=1,caps=1),CHROME); T.put(disc((x,1.076,.148),(0,1,0),.026,.008,16),BLACK)
    T.raw(ribbon(full,[(.24,.470,1),(.25,.66,1),(.21,.885,1),(0,.925,1),(-.21,.885,1),(-.25,.66,1),(-.24,.470,1)],DOWN,.009,.0025,edge=.004),hexc('B0405E'))
    seat(T,CREAMY,hexc('FFB9C8'),ridge=hexc('FF6F91')); dash(T,CREAMY,y=-.335,z=.585); T.raw(rimline(sk,.285,-.40,.42,.07,r=.016),hexc('FFB9C8'))
    def w(r_,wd):
        m=Part(); m.solid=True; rim=r_*.60; tyre(m,r_,wd,rim,groove=2,wall=CREAMY); rimbase(m,rim,wd,CHROME,hexc('FF9DB3'),.22)
        m.put(lathe([(rim*.80,0),(rim*.78,.018),(rim*.62,.030),(rim*.40,.036),(rim*.38,.052),(rim*.26,.066),(.001,.070)],seg=36,c=(wd*.30,0,0),rot=Matrix.Rotation(math.pi/2,3,'Y')),lambda p:CHROME if math.hypot(p.y,p.z)>rim*.70 or math.hypot(p.y,p.z)<rim*.39 else hexc('FF8FA9'))
        vs,fs=[],[]; hp=heartpts(rim*.22); m.put(([(wd*.30+.066,y,z) for y,z in hp]+[(wd*.30+.080,y*.8,z*.8) for y,z in hp],[(i,(i+1)%40,40+(i+1)%40,40+i) for i in range(40)]+[tuple(range(40))[::-1],tuple(range(40,80))]),GOLD)
        for k in range(8): a=2*math.pi*k/8; m.put(ellipsoid((wd*.30+.018,rim*.70*math.sin(a),rim*.70*math.cos(a)),(.010,.014,.014),seg=10,rings=6),CREAMY)
        return m
    return dict(paint=P,accent=A,trim=T,wf=w(.235,.20),wr=w(.255,.23),F=(.545,.235,-.60),R=(.545,.255,.56))

# ================================================================== SALEM - single seater: needle nose, wings, side pods, slicks
def salem():
    P,A,T=Part(),Part(),Part(); GR=hexc('3A3F52')
    def r(y,zt,w,zb,cr=.03,tk=.8): return (y,[(0,zt),(w*.60,zt-.004),(w*.94,zt-cr),(w,(zt+zb)/2+.02),(w*.97,(zt+zb)/2-.04),(w*tk,zb+.01),(w*tk*.7,zb),(0,zb)])
    b=cage([r(-1.12,.255,.045,.195,.02),r(-1.09,.285,.078,.185),r(-.95,.335,.110,.185),r(-.75,.405,.150,.185),r(-.55,.480,.205,.18),r(-.40,.555,.285,.165,.05),r(-.20,.610,.335,.15,.06),r(.10,.600,.345,.15,.06),r(.34,.630,.330,.15,.08),r(.46,.660,.285,.16,.10),r(.62,.585,.215,.18,.09),r(.80,.480,.150,.20,.06),r(.95,.400,.095,.23,.04),r(1.00,.360,.060,.26,.02)],sub=2); full=Skin(b)
    cut(b,[(tub(-.39,.43,.270,.200),1)]); sk=Skin(b); P.raw(take(b,0),WHITE_); T.raw(take(b,1),hexc('30364A'))
    # air box behind the head
    P.put(loft([(.385,0,.70,.105,.085,2.6),(.42,0,.80,.110,.105,2.4),(.50,0,.80,.100,.110,2.2),(.64,0,.70,.070,.105,2.1),(.82,0,.56,.040,.085,2),(.97,0,.45,.016,.050,2)],24,5),WHITE_); T.put(loft([(.375,0,.845,.052,.040,2.4),(.392,0,.845,.062,.048,2.4),(.42,0,.845,.055,.042,2.4)],20,3),BLACK); A.put(torus((0,.382,.845),.055,.010,rot=rx(90),scale=(1.1,.86,1),seg=28,sec=8),WHITE_)
    P.put(tube([(0,.56,.80),(0,.78,.70),(0,.985,.60)],[.010,.012,.010],seg=12,sub=5,caps=2),WHITE_); vs=[(x,y,z) for x in (-.006,.006) for y,z in ((.52,.84),(.74,.76),(.98,.66),(.98,.44),(.74,.50),(.52,.62))]; P.put((vs,[(0,1,2,3,4,5),(11,10,9,8,7,6)]+[(i,i+6,(i+1)%6+6,(i+1)%6) for i in range(6)]),WHITE_)
    # side pods with intakes, gold flash
    for s in (1,-1):
        g=loft([(-.215,s*.430,.340,.085,.105,4),(-.19,s*.440,.340,.120,.130,4),(-.05,s*.450,.340,.135,.138,4),(.18,s*.445,.325,.130,.125,3.6),(.38,s*.400,.290,.110,.095,3.2),(.55,s*.310,.250,.080,.060,3),(.66,s*.235,.235,.040,.035,3)],28,5); P.put(g,WHITE_)
        me=bpy.data.meshes.new('p'); go=outward(g); me.from_pydata([tuple(v) for v in go[0]],[],go[1]); ob=bpy.data.objects.new('p',me); ps=Skin(ob)
        T.put(box((s*.445,-.212,.345),(.088,.018,.088),.028,None,4),BLACK)
        for k in range(4): T.put(box((s*.445,-.228,.285+k*.040),(.080,.008,.006),.004),hexc('59617A'))
        A.raw(ribbon(ps,[(s*1.2,-.165,.400),(s*1.2,.02,.385),(s*1.2,.22,.350),(s*1.2,.40,.300)],(-s,0,0),lambda k:.060*(1-.75*k),.005),WHITE_); T.raw(ribbon(ps,[(s*1.2,-.150,.315),(s*1.2,.04,.300),(s*1.2,.26,.270)],(-s,0,0),lambda k:.016,.005),CREAMY)
        for k in range(4): T.raw(ribbon(ps,[(s*.375,.10+k*.055,1.2),(s*.470,.13+k*.055,1.2)],DOWN,.018,.003,sub=6),hexc('1E2536'))
        # mirrors
        T.put(tube([(s*.300,-.255,.600),(s*.405,-.265,.655)],[.009,.009],seg=8,sub=1,caps=1),GR); P.put(ellipsoid((s*.430,-.260,.672),(.052,.028,.030),seg=18,rings=10),WHITE_); T.put(ellipsoid((s*.430,-.240,.672),(.042,.012,.022),seg=16,rings=8),hexc('BFE6F5'))
        # bargeboard and floor
        T.put(box((s*.42,.13,.165),(.17,.36,.012),.010),GR); T.put(box((s*.372,-.30,.260),(.008,.075,.075),.007,rz(-8*s)),GR)
    # nose decoration: gold tip, white line, star
    A.raw(ribbon(full,[(0,-1.108,1),(0,-1.02,1),(0,-.90,1)],DOWN,lambda k:.10+.10*k,.004,across=8),WHITE_); T.raw(ribbon(full,[(.052,-.88,1),(.080,-.70,1),(.150,-.45,1)],DOWN,.014,.004),CREAMY); T.raw(ribbon(full,[(-.052,-.88,1),(-.080,-.70,1),(-.150,-.45,1)],DOWN,.014,.004),CREAMY); T.raw(drape(full,((0,-.555,2),(1,0,0),(0,-1,0)),starpts(.085),.004,.004),hexc('FFD35C'))
    # front wing: two elements, end plates
    def plane(y,z,w,ch,th,rake,col,m,seg=9,sweep=.05,dz=0):
        pts=[]
        for i in range(seg):
            t=-1+2*i/(seg-1); pts.append((t*w,y+sweep*t*t,z+dz*t*t))
        vs=[];fs=[]; ring=[(-.5,0),(-.46,.42),(-.2,.9),(.1,.8),(.5,.12),(.5,-.06),(.1,-.15),(-.3,-.25)]; k=len(ring); Q=math.radians(rake)
        for x,yy,zz in pts:
            for a,bb in ring: yy2=a*ch; zz2=bb*th; vs.append((x,yy+yy2*math.cos(Q)-zz2*math.sin(Q),zz+yy2*math.sin(Q)+zz2*math.cos(Q)))
        for i in range(seg-1):
            for j in range(k): fs.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
        fs+= [tuple(range(k)),tuple(range((seg-1)*k,seg*k))[::-1]]; m.put((vs,fs),col)
    plane(-1.060,.130,.620,.190,.022,4,WHITE_,A); plane(-.955,.172,.615,.120,.018,16,WHITE_,P)
    for s in (1,-1): P.put(box((s*.625,-1.01,.180),(.013,.150,.072),.012),WHITE_); T.put(box((s*.640,-1.01,.180),(.006,.075,.026),.005),hexc('FFD35C')); T.put(tube([(s*.055,-1.06,.230),(s*.075,-1.055,.150)],[.014,.016],seg=10,sub=1,caps=1),GR)
    # rear wing: high plane, flap, lower beam, end plates with stripes
    plane(.945,.845,.505,.220,.030,9,WHITE_,P,sweep=0); plane(1.060,.905,.505,.110,.018,26,WHITE_,A,sweep=0); plane(1.00,.420,.440,.120,.018,10,GR,T,sweep=0)
    for s in (1,-1):
        P.put(box((s*.512,1.000,.665),(.013,.165,.270),.016),WHITE_); 
        for k in range(3): T.put(box((s*.526,1.000,.520+k*.050),(.004,.110-.02*k,.010),.004),CREAMY)
        T.put(tube([(s*.075,.90,.42),(s*.085,.935,.640),(s*.090,.945,.835)],[.016,.014,.014],seg=10,sub=4,caps=1),GR)
    T.raw(drape(Skin(_tmp(P)),((0,1.0,2),(1,0,0),(0,-1,0)),starpts(.080,cy=.055),.003,.003),hexc('FFD35C'))
    # gearbox, exhaust, diffuser, rain light
    T.put(box((0,.955,.290),(.085,.080,.055),.030),GR); T.put(tube([(0,.90,.480),(0,1.045,.505)],[.042,.046],seg=20,sub=1,caps=1),METAL); T.put(disc((0,1.092,.512),(0,1,.15),.038,.008,18),BLACK); T.put(box((0,1.045,.300),(.030,.012,.048),.010),REDL)
    for k in range(-3,4): T.put(box((k*.085,.985,.170),(.006,.095,.045),.005,rx(14)),GR)
    T.put(box((0,.955,.205),(.29,.10,.010),.008,rx(14)),GR)
    # wishbones
    for (x,y,z,ix) in ((.44,-.60,.235,.13),(.42,.56,.28,.17)):
        for zz,iz in ((z+.075,z+.085+(.06 if y<0 else .05)),(z-.075,z-.055)):
            for dy in (-.13,.12): T.both(tube([(x,y,zz),(ix,y+dy,iz)],[.011,.013],seg=8,sub=1,caps=1,flat=.6),GR)
        T.both(tube([(x,y+.02,z-.06),(ix,y+.02,z+.16)],[.009,.009],seg=8,sub=1,caps=1),METAL)
    # low deflector and headrest
    T.put(tube([(.270,-.345,.600),(.200,-.405,.640),(0,-.425,.655),(-.200,-.405,.640),(-.270,-.345,.600)],[.010,.012,.010],seg=10,sub=6,caps=2),hexc('9FD4F0'))
    bucket(T,hexc('30364A'),hexc('46506E'),GOLD,back=.745,y=.374); dash(T,GR,y=-.325,z=.575); T.raw(rimline(sk,.270,-.39,.43,.07,r=.015),GR)
    def w(r_,wd):
        m=Part(); m.solid=True; rim=r_*.62; tyre(m,r_,wd,rim,groove=0,stripe=hexc('FFC63D')); rimbase(m,rim,wd,hexc('3E8FE0'),hexc('20263A'),.26); brake(m,rim,wd,None)
        for k in range(7): spoke(m,2*math.pi*k/7,rim*.16,rim*.98,rim*.10,rim*.09,wd*.32,wd*.44,.020,hexc('D9E2F2'),skew=rim*.12)
        hub(m,wd*.34,rim*.24,hexc('20263A'),0); m.put(disc((wd*.34+.026,0,0),(1,0,0),rim*.13,.030,6,.2),hexc('FFC63D')); return m
    return dict(paint=P,accent=A,trim=T,wf=w(.235,.235),wr=w(.280,.315),F=(.54,.235,-.60),R=(.55,.280,.56))
def _tmp(m): me=bpy.data.meshes.new('t'); me.from_pydata([tuple(v) for v in m.v],[],m.f); return bpy.data.objects.new('t',me)

# ================================================================== OMAR - wide black muscle car: scoop, light bar, diffuser, four pipes
def omar():
    P,A,T=Part(),Part(),Part(); fr,rr=(-.60,.245,.300),(.56,.275,.330); CARB=hexc('1C1D24'); GUN=hexc('6C727C')
    def r(y,zc,zf,w,zs,zb,xf=.74,tk=.93): return (y,[(0,zc),(.40*w,zc),(xf*w,zf),(.945*w,zs+.045),(w,zs),(tk*w,zb+.05),(tk*w*.90,zb),(0,zb)])
    b=cage([r(-1.045,.365,.360,.500,.300,.200),r(-1.03,.415,.415,.545,.330,.165),r(-.97,.450,.460,.600,.370,.140),r(-.80,.485,.525,.670,.425,.130),r(-.60,.515,.575,.705,.465,.130),r(-.42,.550,.565,.690,.460,.130),r(-.22,.575,.545,.650,.445,.125),r(.05,.550,.545,.645,.445,.125),r(.28,.560,.580,.680,.470,.125),r(.48,.575,.628,.730,.505,.130),r(.66,.575,.630,.735,.510,.140),r(.84,.560,.595,.700,.480,.170),r(.97,.545,.560,.655,.450,.215),r(1.00,.500,.505,.630,.425,.245)],sub=2,crease={2:.35,3:.45,4:.55,('row',1):.5,('row',-2):.75}); full=Skin(b)
    vent=[(box((s*.665,.235,.390),(.060,.075,.055),.022,rz(14*s),3),1) for s in (1,-1)]
    cut(b,[(tub(-.40,.44,.285,.200),2),(box((0,-1.03,.262),(.400,.080,.052),.030,None,3),1),(box((0,1.02,.300),(.400,.060,.075),.03,None,3),1)]+vent+wells(fr,rr,.31)); sk=Skin(b); P.raw(take(b,0),WHITE_); T.raw(take(b,1),BLACK); T.raw(take(b,2),hexc('2A2B33'))
    for y,z,q in (fr,rr): P.rawboth(lip(full,.95,(y,z),q-.012,.036,4,176),WHITE_)
    # face: one slim light bar, angry corners, mesh, splitter
    fz=(0,1,0); T.raw(ribbon(full,[(-.32,-2,.380),(-.16,-2,.384),(0,-2,.386),(.16,-2,.384),(.32,-2,.380)],fz,.012,.006,across=3),LED)
    for s in (1,-1):
        T.raw(drape(full,((s*.405,-2,.368),(-1,0,0),(0,0,1)),dense([(.100*s,.012),(-.075*s,.036),(-.095*s,.014),(-.060*s,-.026),(.085*s,-.014)][::-s],.02),.005,.0),BLACK); T.raw(ribbon(full,[(s*.325,-2,.380),(s*.40,-2,.388),(s*.465,-2,.400)],fz,.016,.010,across=3),LED)
        for k in range(3): h,_=full.hit((s*(.350+.046*k),-2,.358+.005*k),fz); T.put(ellipsoid((s*(.350+.046*k),h.y-.004,.358+.005*k),(.016,.010,.012),seg=14,rings=8),LAMP)
    for k in range(5): T.put(box((0,-1.000,.225+k*.018),(.375,.010,.0035),.003),GUN)
    for k in range(-7,8): T.put(box((k*.050,-1.002,.262),(.0035,.008,.045),.003),GUN)
    A.put(box((0,-1.045,.160),(.520,.075,.012),.010),WHITE_); A.both(box((.545,-.985,.175),(.012,.095,.030),.010,rz(-24)),WHITE_)
    # bonnet: scoop, two matt stripes, seams, vents
    P.put(loft([(-.80,0,.500,.10,.010,4),(-.775,0,.525,.135,.030,4),(-.68,0,.545,.145,.036,4),(-.52,0,.560,.130,.026,4),(-.44,0,.562,.105,.010,4)],28,4),WHITE_); T.put(box((0,-.800,.528),(.110,.016,.020),.010,None,3),BLACK)
    for s in (1,-1):
        A.raw(ribbon(full,[(s*.215,-1.015,1),(s*.225,-.80,1),(s*.235,-.43,1)],DOWN,.075,.004,across=5),WHITE_); T.raw(ribbon(full,[(s*.330,-1.005,1),(s*.375,-.85,1),(s*.395,-.65,1),(s*.375,-.43,1)],DOWN,.008,.002,edge=.004),BLACK)
        for k in range(3): T.raw(ribbon(full,[(s*.305,-.72+k*.050,1.2),(s*.365,-.70+k*.050,1.2)],DOWN,.020,.003,sub=6),BLACK)
        A.raw(ribbon(full,[(s*.215,.470,1),(s*.220,.70,1),(s*.220,.955,1)],DOWN,.075,.004,across=5),WHITE_)
        d=(-s,0,0); T.raw(ribbon(sk,[(s*1,-.255,.505),(s*1,-.265,.36),(s*1,-.245,.205)],d,.007,.002,edge=.004),BLACK); T.raw(ribbon(sk,[(s*1,.140,.515),(s*1,.150,.36),(s*1,.110,.205)],d,.007,.002,edge=.004),BLACK); A.raw(ribbon(sk,[(s*1,-.275,.475),(s*1,-.05,.462),(s*1,.180,.480)],d,.012,.004,across=3),WHITE_)
        A.put(box((s*.655,-.02,.135),(.030,.275,.030),.022,rx(-1)),WHITE_); T.put(box((s*.690,-.02,.128),(.010,.25,.012),.008),hexc('E53B3F'))
        T.put(tube([(s*.330,-.315,.590),(s*.430,-.325,.625)],[.012,.012],seg=8,sub=1,caps=1),BLACK); P.put(box((s*.470,-.320,.645),(.056,.030,.028),.022,rz(-10*s)),WHITE_); T.put(box((s*.468,-.291,.645),(.044,.006,.020),.005,rz(-10*s)),hexc('BFE6F5'))
    # low screen and twin hoops
    T.put(tube([(.330,-.335,.565),(.285,-.385,.660),(.180,-.415,.690),(0,-.425,.698),(-.180,-.415,.690),(-.285,-.385,.660),(-.330,-.335,.565)],[.013,.013],seg=10,sub=6,caps=2),BLACK)
    T.put(tube([(.215,.455,.56),(.215,.450,.80),(.165,.450,.885),(0,.450,.905),(-.165,.450,.885),(-.215,.450,.80),(-.215,.455,.56)],[.026,.026],seg=14,sub=6,caps=2),METAL)
    for s in (1,-1): P.put(loft([(.44,s*.165,.585,.050,.030,2.4),(.50,s*.165,.610,.072,.050,2.4),(.68,s*.160,.592,.055,.034,2.2),(.84,s*.150,.565,.030,.010,2)],20,4),WHITE_)
    # tail: full light bar, chevrons, wing, diffuser, four pipes
    bz=(0,-1,0); T.raw(ribbon(full,[(-.470,2,.462),(-.25,2,.470),(0,2,.472),(.25,2,.470),(.470,2,.462)],bz,.056,.004,across=5),BLACK); T.raw(ribbon(full,[(-.300,2,.468),(-.15,2,.471),(0,2,.472),(.15,2,.471),(.300,2,.468)],bz,.018,.010,across=3),REDL)
    for s in (1,-1):
        for k in range(3): T.raw(ribbon(full,[(s*(.325+k*.045),2,.448),(s*(.352+k*.045),2,.467),(s*(.325+k*.045),2,.486)],bz,.015,.010,sub=5,across=3),REDL)
        T.put(tube([(s*.340,.790,.560),(s*.350,.845,.700),(s*.355,.900,.800)],[.020,.018,.018],seg=10,sub=4,caps=1,flat=.5),BLACK); P.put(box((s*.665,.925,.835),(.013,.130,.075),.013,rx(-6)),WHITE_); T.put(box((s*.680,.925,.850),(.004,.085,.010),.004,rx(-6)),hexc('E53B3F'))
        for x in (.255,.350): T.put(tube([(s*x,.90,.285),(s*x,1.045,.285)],[.038,.043],seg=20,sub=1,caps=1),CHROME); T.put(disc((s*x,1.088,.285),(0,1,0),.036,.008,18),BLACK)
    n=9; ring=[(-.5,0),(-.44,.5),(-.15,.95),(.15,.80),(.5,.25),(.5,-.05),(.1,-.12),(-.3,-.25)]; vs=[];fs=[]; k=8
    for i in range(n):
        t=-1+2*i/(n-1); q=math.radians(8)
        for a,c in ring: yy=a*.215; zz=c*.036; vs.append((t*.660,.925+yy*math.cos(q)-zz*math.sin(q),.812+yy*math.sin(q)+zz*math.cos(q)))
    for i in range(n-1):
        for j in range(k): fs.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    fs+=[tuple(range(k)),tuple(range((n-1)*k,n*k))[::-1]]; P.put((vs,fs),WHITE_); A.put(box((0,1.040,.838),(.640,.012,.010),.008),WHITE_)
    for x in (-.21,-.125,-.042,.042,.125,.21): A.put(box((x,1.005,.185),(.007,.090,.055),.006,rx(12)),WHITE_)
    T.put(box((0,1.010,.330),(.105,.012,.040),.010),hexc('E9ECF3')); T.put(box((0,1.024,.330),(.070,.004,.014),.003),hexc('33363E'))
    bucket(T,hexc('2A2B33'),hexc('4A4D58'),hexc('E53B3F'),back=.77,y=.378); dash(T,CARB,y=-.335,z=.560); T.raw(rimline(sk,.285,-.40,.44,.07,r=.014),BLACK)
    def w(r_,wd):
        m=Part(); m.solid=True; rim=r_*.70; tyre(m,r_,wd,rim,groove=3); rimbase(m,rim,wd,hexc('B9BEC9'),hexc('16171C'),.30); brake(m,rim,wd,None); m.put(box((wd*.12,-rim*.52,0),(.026,rim*.13,rim*.30),.018),hexc('E53B3F'))
        for k in range(5):
            for o in (-.17,.17): spoke(m,2*math.pi*k/5+o,rim*.18,rim*.99,rim*.075,rim*.055,wd*.28,wd*.45,.024,hexc('8D939F') if o<0 else hexc('9CA2AE'),skew=-o*rim*.35)
        hub(m,wd*.33,rim*.26,hexc('2B2D34'),5,METAL,hexc('6C727C')); return m
    return dict(paint=P,accent=A,trim=T,wf=w(.245,.215),wr=w(.275,.270),F=(.575,.245,-.60),R=(.590,.275,.56))

CARS={'cat':cat,'basbousa':basbousa,'salem':salem,'omar':omar}; COL={'cat':('FF8A3D','2FB5AC'),'basbousa':('FF6F91','FFF0DC'),'salem':('3E8FE0','FFC63D'),'omar':('0E0F12','6C727C')}
def finish(m,name,ang=42):
    """To a Blender object: triangulated, hard edges only where the shape really turns."""
    ob=m.build(name,None,.5); me=ob.data; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.dissolve_degenerate(bm,dist=1e-5,edges=bm.edges[:]); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4],ngon_method='BEAUTY'); bm.to_mesh(me); bm.free(); me.set_sharp_from_angle(angle=math.radians(ang)); return ob
def preview_mat(name,col,rough,coat=0,metal=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; c=[((x+.055)/1.055)**2.4 if x>.04 else x/12.92 for x in hexc(col)]; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Metallic'].default_value=metal; return m
Part.solid=False; reset(); who=[a for a in argv if a in CARS] or list(CARS); objs=[]
import time
for n in who:
    t=time.time(); c=CARS[n](); made={k:finish(c[k],{'paint':'Kart_Paint_','accent':'Kart_Accent_','trim':'Kart_Trim_','wf':'Kart_WheelF_','wr':'Kart_WheelR_'}[k]+n) for k in ('paint','accent','trim','wf','wr')}
    for k,v in c['trim'].kin.items(): made[k]=finish(v,{'chrome':'Kart_Chrome_','glow':'Kart_Glow_','brake':'Kart_Brake_'}[k]+n)
    tris={k:sum(len(p.vertices)-2 for p in o.data.polygons) for k,o in made.items()}; print('CAR',n,tris,'total',sum(tris.values())+tris['wf']+tris['wr'],f'{time.time()-t:.1f}s'); objs+=list(made.values()); c['made']=made; CARS[n]=c
for o in [o for o in bpy.context.scene.collection.objects if o not in objs]: bpy.data.objects.remove(o)
if 'preview' in argv:
    from mathutils import Euler
    views=[(38,.0,'front'),(218,0,'back'),(90,0,'side')]; root=[]
    for i,n in enumerate(who):
        c=CARS[n]; pm=preview_mat('p'+n,COL[n][0],.25,1); am=preview_mat('a'+n,COL[n][1],.35,.5); cm=preview_mat('c'+n,'C3CAD9',.12,0,1)
        for j,(yaw,_,_) in enumerate(views):
            e=bpy.data.objects.new('e',None); bpy.context.scene.collection.objects.link(e)
            def inst(o,loc=(0,0,0),flip=False,mt=None):
                q=bpy.data.objects.new('i',o.data.copy() if mt else o.data); bpy.context.scene.collection.objects.link(q); q.parent=e; q.location=loc; q.rotation_euler=(0,0,math.pi if flip else 0)
                if mt: q.data.materials.clear(); q.data.materials.append(mt)
            m=c['made']; inst(m['paint'],mt=pm); inst(m['accent'],mt=am); [inst(m[k],mt=(cm if k=='chrome' else None)) for k in ('trim','chrome','glow','brake') if k in m]
            for s in (1,-1): inst(m['wf'],(s*c['F'][0],c['F'][2],c['F'][1]),s<0); inst(m['wr'],(s*c['R'][0],c['R'][2],c['R'][1]),s<0)
            e.rotation_euler=(0,0,math.radians(-yaw)); e.location=(j*2.35,0,-i*1.62)
    for o in objs: o.hide_render=True
    N=len(who); area((-4,-12,10),2600,5,(1,.95,.86),(2.3,0,-1)); area((14,-8,3),1100,5,(.75,.87,1),(2.3,0,-1)); area((2,10,8),900,6,(1,1,1),(2.3,0,-1)); co=setup_preview((1500,int(1500*(1.62*N+.2)/7.2)),24,50); co.data.type='ORTHO'; co.data.ortho_scale=max(7.2,1.62*N+.2) if N>4 else 7.2; cz=-(N-1)*.81+.45; os.makedirs(os.path.join(HERE,'renders'),exist_ok=True); shoot(co,(2.35,-20,cz+7.3),(2.35,0,cz),os.path.join(HERE,'renders','cars_'+('all' if N>1 else who[0])+'.png'))
else:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'Cars.blend')); export(os.path.join(FBX,'Cars.fbx'),objs); print('EXPORTED')

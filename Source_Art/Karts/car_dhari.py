"""Dhari's car: a big pink off-roader in the style of the classic square G shape - upright grille between round lamps, turn signals standing on the wings, flat bonnet,
nearly vertical windscreen, square arches, protection strip, side pipes and the spare wheel on the tail. Open roof, so the driver is seen. Own design: no maker's name or star.
blender -b --python car_dhari.py -- preview out.png [front|all] | -- export folder"""
import sys, os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); ARG=sys.argv[sys.argv.index('--')+1:]
_src=open(os.path.join(HERE,'cars.py'),encoding='utf8').read(); sys.argv=sys.argv[:1]; exec(_src[:_src.index('# ================================================================== CAT')]); exec(_src[_src.index('def finish(m,name'):_src.index('Part.solid=False; reset()')]); exec(_src[_src.index('def _tmp(m)'):_src.index('# ================================================================== OMAR')])
Part.solid=False; reset()
LIFT=.06                                                    # he sits higher than the others: same number in KartVisual.cs
INK=hexc('17151C'); DK=hexc('24222B'); SEAM=hexc('8E1F5C'); GLASS=hexc('26303F'); GLASSL=hexc('6F8DAA'); HIDE=hexc('FFF1EC'); PINKL=hexc('FF6DB4'); INNER=hexc('3A3540'); AMBER=hexc('FF9A2E'); SILVER=hexc('AEB4C2')
FW,RW=(-.66,.285),(.62,.285); RA=.337                       # wheel centres (y,z), radius of the arches

def prism(poly,ax,a,b,r=.02,seg=2,f=None):
    """Outline poly carried along an axis from a to b, every edge rounded by r. ax 'x': poly is (y,z), 'y': (x,z), 'z': (x,y). f moves the corners before rounding."""
    P={'x':lambda t,u,v:(t,u,v),'y':lambda t,u,v:(u,t,v),'z':lambda t,u,v:(u,v,t)}[ax]; bm=bmesh.new(); f=f or (lambda p:p); A=[bm.verts.new(f(V(P(a,*q)))) for q in poly]; B=[bm.verts.new(f(V(P(b,*q)))) for q in poly]; n=len(poly)
    bm.faces.new(A); bm.faces.new(B[::-1]); [bm.faces.new((A[i],B[i],B[(i+1)%n],A[(i+1)%n])) for i in range(n)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if r: bmesh.ops.bevel(bm,geom=list(bm.edges),offset=r,segments=seg,profile=.5,affect='EDGES',clamp_overlap=True)
    bm.verts.index_update(); vs=[v.co.copy() for v in bm.verts]; fs=[tuple(v.index for v in q.verts) for q in bm.faces]; bm.free(); return vs,fs
def body(g): return solid(g)
def sq(c,R,n=2.7,a0=0,a1=360,k=40):
    """Square-shouldered arch line."""
    out=[]
    for i in range(k+1): a=math.radians(a0+(a1-a0)*i/k); out.append((c[0]+R*se(math.cos(a),2/n),c[1]+R*se(math.sin(a),2/n)))
    return out
def arches(xi):
    out=[]
    for c in (FW,RW):
        p=sq(c,RA)[:-1]; out+=[(prism(p,'x',xi,1.3,0),1),(prism(p,'x',-1.3,-xi,0),1)]
    return out
def flare(c,a0,a1):
    path=sq(c,RA-.006,2.7,a0,a1,44); prof=[(.000,.575),(.000,.692),(.007,.702),(.030,.702),(.052,.690),(.074,.612),(.074,.575)]; vs=[];fs=[]; n=len(path); k=len(prof)
    for i,(y,z) in enumerate(path):
        y0,z0=path[max(i-1,0)]; y1,z1=path[min(i+1,n-1)]; t=V((0,y1-y0,z1-z0)).normalized(); o=V((0,t.z,-t.y)); o=o if o.dot(V((0,y-c[0],z-c[1])))>0 else -o
        for d,x in prof: vs.append(V((x,y,z))+o*d)
    for i in range(n-1):
        for j in range(k): fs.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    return vs,fs+[tuple(range(k)),tuple(range((n-1)*k,n*k))[::-1]]
def bumper(y0,y1,yc,z0,z1,w=.665,wc=.545,r=.022): s=1 if y1>y0 else -1; return prism([(-w,y0),(-w,yc),(-wc,y1),(wc,y1),(w,yc),(w,y0)][::s],'z',z0,z1,r,2)
def finish2(m,name,ang=40):
    """finish() plus normals that keep the big flat panels flat."""
    ob=finish(m,name,ang); q=ob.modifiers.new('n','WEIGHTED_NORMAL'); q.mode='FACE_AREA'; q.weight=60; q.keep_sharp=True; old=ob.data; bake(ob); bpy.data.meshes.remove(old); ob.data.name=name; return ob
def merge(dst,src,dz):
    for a,b in [(dst,src)]+[(dst.kin.setdefault(k,Mesh()),q) for k,q in src.kin.items()]: o=len(a.v); a.v+=[v+V((0,0,dz)) for v in b.v]; a.c+=b.c; a.w+=b.w; a.f+=[tuple(i+o for i in f) for f in b.f]

def dhari():
    P,A,T,C=Part(),Part(),Part(),Part()
    # ---- lower body: one long box, arches and cabin cut out of it
    hull=body(prism([(-1.015,.35),(-.955,.262),(.93,.262),(.985,.35),(.985,.745),(-1.015,.735)],'x',-.605,.605,.028,3)); full=Skin(hull)
    cut(hull,[(box((0,.055,.62),(.325,.385,.300),.05,None,3),2),(box((0,.300,.86),(.505,.635,.205),.03,None,2),2),(prism([(-.275,.462),(.275,.462),(.292,.480),(.292,.688),(.275,.704),(-.275,.704),(-.292,.688),(-.292,.480)],'y',-1.2,-.985,0),1)]+arches(.355)); sk=Skin(hull)
    P.raw(take(hull,0),WHITE_); T.raw(take(hull,1),INK); T.raw(take(hull,2),INNER)
    for c in (FW,RW): P.rawboth(outward(flare(c,-1,181)),WHITE_)
    # ---- cabin: a glasshouse with a straight back, walls hollowed out, windows and roof open
    W=lambda z:(.592-(z-.72)*.085)/.592; tp=lambda k:(lambda p:V((p.x*W(p.z)*k,p.y,p.z))); ZR=1.392
    cab=body(prism([(-.392,.72),(-.305,ZR),(.935,ZR),(.972,.72)],'x',-.592,.592,.034,3,tp(1)))
    inner=prism([(-.345,.60),(-.262,ZR-.045),(.892,ZR-.040),(.928,.60)],'x',-.548,.548,0,1,tp(1))
    side=lambda s,p,r=.03:prism(p,'x',s*.44,s*.75,r,3) if s>0 else prism(p,'x',s*.75,s*.44,r,3)
    fwin=[(-.318,.782),(-.250,1.318),(.372,1.318),(.372,.782)]; qwin=[(.470,.800),(.470,1.312),(.876,1.312),(.900,.800)]
    ws=prism([(-.520,.790),(-.478,1.322),(.478,1.322),(.520,.790)],'y',-.60,-.20,.030,3); rw=prism([(-.470,.800),(-.438,1.330),(.438,1.330),(.470,.800)],'y',.80,1.20,.040,3)
    cut(cab,[(inner,2),(ws,3),(rw,3),(box((0,.312,1.42),(.455,.556,.12),.045,None,3),3)]+[(side(s,fwin),3) for s in (1,-1)]+[(side(s,qwin),3) for s in (1,-1)])
    cs=Skin(cab); P.raw(take(cab,0),WHITE_); T.raw(take(cab,2),INNER); T.raw(take(cab,3),INK)
    for s in (1,-1):
        # smoked quarter windows, set back a little
        q=[(s*(.592*W(z)-.009),y,z) for y,z in qwin]; g=[(x-s*.010,y,z) for x,y,z in q]; T.put((q+g,[(0,1,2,3),(7,6,5,4)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]),lambda p:mix(GLASS,GLASSL,.10+.75*sst(.92,1.28,p.z)))
        # rain gutter, black window seal, roof rail
        P.put(prism([(-.300,1.334),(-.300,1.348),(.925,1.348),(.925,1.334)],'x',s*.535,s*.556,.005,1) if s>0 else prism([(-.300,1.334),(-.300,1.348),(.925,1.348),(.925,1.334)],'x',-.556,-.535,.005,1),WHITE_)
        T.put(box((s*.602,-.0,.754),(.010,.345,.010),.006),INK); T.put(box((s*.597,.688,.760),(.010,.215,.012),.006),INK)
    # ---- bonnet: flat slab between the wings with a raised middle, seams, vents, hinges, washers
    P.put(prism([(-1.000,.70),(-1.000,.792),(-.388,.806),(-.388,.70)],'x',-.418,.418,.022,3,lambda p:V((p.x*(1 if p.y>-.7 else .965),p.y,p.z))),WHITE_)
    P.put(prism([(-.955,.79),(-.955,.803),(-.400,.822),(-.400,.79)],'x',-.255,.255,.010,2,lambda p:V((p.x*(1 if p.y>-.7 else .86),p.y,p.z))),WHITE_)
    for s in (1,-1):
        for k in range(4): T.put(box((s*.330,-.545+k*.034,.8035+k*.0006),(.050,.0085,.004),.003,rz(0)),INK)
        T.put(box((s*.418,-.70,.744),(.006,.300,.010),.004),INK)                                      # gap between bonnet and wing
        T.put(box((s*.300,-.402,.815),(.030,.020,.010),.007),INK)
        T.put(box((s*.505,-.870,.748),(.054,.092,.012),.010,None,2),INK); T.put(prism([(-.955,.748),(-.930,.790),(-.800,.786),(-.782,.748)],'x',s*.505-.043,s*.505+.043,.014,3),AMBER)   # signals on the wings
        T.put(box((s*.505,-.948,.763),(.030,.010,.010),.006),hexc('FFE7C4'))
    # ---- face: black grille with three bright bars, round lamps with a ring of light, badge
    T.put(prism([(-.300,.470),(-.300,.695),(-.280,.712),(.280,.712),(.300,.695),(.300,.470),(.280,.452),(-.280,.452)],'y',-1.034,-1.000,.007,1),CHROME); T.put(prism([(-.282,.476),(-.282,.688),(-.270,.698),(.270,.698),(.282,.688),(.282,.476),(.270,.466),(-.270,.466)],'y',-1.0385,-1.005,.004,1),INK)
    for z in (.518,.582,.646): T.put(box((0,-1.043,z),(.268,.013,.0145),.009,None,2),CHROME)
    for k in range(-6,7): T.put(box((k*.040,-1.0385,.582),(.0022,.006,.104),.002),hexc('4A4754'))
    fy=Matrix.Rotation(math.pi/2,3,'X'); T.put(lathe([(.060,-.01),(.060,.012),(.055,.018),(.049,.018),(.047,.010)],seg=36,c=(0,-1.046,.582),rot=fy),CHROME); A.put(lathe([(.050,-.01),(.050,.010),(.030,.0155),(.001,.017)],seg=36,c=(0,-1.046,.582),rot=fy),WHITE_)
    for s in (1,-1):
        c=(s*.445,-1.010,.590); P.put(prism(sq((c[0],c[2]),.140,3.4)[:-1],'y',-1.026,-.99,.010,2),WHITE_)
        T.put(lathe([(.122,-.01),(.122,.020),(.116,.028),(.105,.026),(.100,.010)],seg=44,c=c,rot=fy),INK); T.put(lathe([(.103,.004),(.103,.026),(.097,.031),(.091,.026),(.088,.008)],seg=44,c=c,rot=fy),CHROME)
        T.put(lathe([(.092,-.006),(.092,.010),(.001,.014)],seg=36,c=c,rot=fy),hexc('3A3D4A')); T.put(torus((c[0],c[1]-.020,c[2]),.079,.0085,rot=fy,seg=44,sec=10),LED); T.put(ellipsoid((c[0],c[1]-.010,c[2]),(.056,.026,.056),seg=26,rings=12),LAMP); T.put(ellipsoid((c[0]-.016,c[1]-.034,c[2]+.018),(.013,.005,.013),seg=14,rings=8),hexc('FFFFFF'))
    # ---- bumpers: big front one with intakes and a skid plate, light strips; smaller one at the back
    fb=body(bumper(-.975,-1.118,-1.052,.262,.446)); cut(fb,[(box((0,-1.118,.352),(.292,.034,.054),.020,None,2),1)]+[(box((s*.452,-1.118,.352),(.090,.034,.054),.018,None,2),1) for s in (1,-1)]+arches(.40)); P.raw(take(fb,0),WHITE_); T.raw(take(fb,1),INK)
    for k in range(3): T.put(box((0,-1.100,.322+k*.030),(.285,.008,.0055),.004),hexc('4A4754')); [T.put(box((s*.452,-1.100,.322+k*.030),(.084,.008,.0045),.003),hexc('4A4754')) for s in (1,-1)]
    for s in (1,-1): T.put(box((s*.452,-1.116,.402),(.082,.010,.0065),.005),LED); T.put(torus((s*.215,-1.128,.292),.022,.0065,rot=rx(90),scale=(1,1,1),seg=20,sec=8),PINKL)
    T.put(prism([(-1.108,.268),(-1.128,.290),(-1.128,.272),(-1.060,.222),(-.90,.222),(-.90,.262)],'x',-.330,.330,.006,1),SILVER)
    for k in range(-2,3): T.put(box((k*.110,-1.092,.2475),(.018,.030,.004),.003,rx(36)),INK)
    rb=body(bumper(.960,1.052,1.000,.262,.400)); cut(rb,arches(.40)); P.raw(take(rb,0),WHITE_); T.raw(take(rb,1),INK); T.put(box((0,1.052,.300),(.500,.010,.022),.008),INK); T.put(box((0,1.035,.402),(.520,.022,.006),.005),INK)
    # ---- sides: door, hinges, handle, strip, step, twin pipes, mirrors
    for s in (1,-1):
        d=(-s,0,0); X=s*1.0; line=lambda p,w=.0075:T.raw(ribbon(sk,[(X,y,z) for y,z in p],d,w,.0022,edge=.004,sub=4),SEAM)
        line([(-.318,.706),(-.312,.700),(-.290,.690),(-.262,.640),(-.246,.560),(-.240,.44),(-.240,.285)]); line([(.362,.706),(.356,.700),(.330,.690),(.262,.655),(.226,.600),(.206,.52),(.200,.44),(.200,.285)]); line([(-.240,.285),(-.02,.285),(.200,.285)])
        for y,z in ((-.330,.722),(-.250,.375)): T.put(disc((s*.612,y,z),(0,0,1),.0125,.046,14,.3),INK)
        T.put(box((s*.610,.262,.694),(.010,.058,.016),.008),INK); T.put(box((s*.624,.252,.694),(.007,.044,.009),.006),CHROME); T.put(disc((s*.622,.306,.694),(1,0,0),.013,.016,16,.3),CHROME)
        T.put(box((s*.612,-.020,.520),(.013,.215,.026),.009,None,2),INK); T.put(box((s*.625,-.020,.520),(.005,.205,.0095),.004),CHROME)
        T.put(box((s*.612,.982,.560),(.013,.012,.026),.008),INK)
        T.put(box((s*.648,-.020,.238),(.052,.248,.016),.012,None,2),INK); T.put(box((s*.692,-.020,.243),(.010,.248,.014),.007),SILVER)
        for k in range(6): T.put(box((s*.640,-.190+k*.068,.2555),(.034,.010,.003),.0025),hexc('5A5668'))
        for k,y in enumerate((.120,.205)): T.put(tube([(s*.44,y-.10,.176),(s*.58,y-.055,.176),(s*.688,y+.012,.180)],[.026,.028,.034],seg=20,sub=4,caps=1),CHROME); T.put(disc((s*.714,y+.029,.181),(.84*s,.54,0),.028,.010,18),BLACK)
        T.put(tube([(s*.565,-.350,.790),(s*.640,-.348,.812)],[.016,.014],seg=10,sub=1,caps=1),INK); P.put(prism([(-.392,.782),(-.398,.892),(-.330,.900),(-.322,.782)],'x',s*.690-.054,s*.690+.054,.020,3),WHITE_); T.put(box((s*.690,-.3185,.841),(.043,.005,.044),.004,rx(3)),hexc('BFE6F5')); T.put(box((s*.690,-.394,.812),(.046,.006,.006),.004),AMBER)
    # ---- windscreen: black seal, wipers, slim lamp bar on the roof
    fr=[(-.520,.790),(-.478,1.322),(.478,1.322),(.520,.790)]; yz=lambda z:-.392+(z-.72)*(.087/(ZR-.72))
    T.put(tube([(x,yz(z)-.002,z) for x,z in [(-.512,.800),(-.474,1.300),(-.455,1.316),(.455,1.316),(.474,1.300),(.512,.800),(.495,.785),(-.495,.785),(-.512,.800)]],[.010,.010],seg=8,sub=1,caps=1),INK)
    for x in (-.10,.30): T.put(tube([(x,-.400,.800),(x-.10,yz(.86)-.014,.86),(x-.235,yz(.935)-.012,.935)],[.007,.005],seg=8,sub=4,caps=1),INK); T.put(disc((x,-.400,.800),(0,-.3,1),.015,.020,12),INK)
    T.put(box((0,-.318,1.418),(.330,.030,.020),.010,None,2),INK); T.put(box((0,-.346,1.418),(.315,.006,.0125),.005),LED)
    for x in (-.27,.27): T.put(box((x,-.300,1.396),(.018,.022,.012),.006),INK)
    # ---- tail: door, spare wheel with his mark, upright lamps, plate, handle
    back=lambda p,w=.0075:T.raw(ribbon(full,[(x,2,z) for x,z in p],(0,-1,0),w,.0022,edge=.004,sub=4),SEAM); back([(-.470,.706),(-.470,.58),(-.470,.415)]); back([(.470,.706),(.470,.58),(.470,.415)])
    for z in (.700,.470): T.put(disc((.482,.992,z),(0,0,1),.0125,.052,14,.3),INK)
    T.put(box((-.400,.992,.660),(.034,.010,.014),.007),INK); T.put(box((-.400,1.004,.660),(.028,.007,.008),.005),CHROME)
    for s in (1,-1):
        T.put(box((s*.540,.990,.492),(.046,.014,.086),.012,None,2),INK); T.put(box((s*.540,1.003,.524),(.036,.006,.044),.005),REDL); T.put(box((s*.540,1.003,.459),(.036,.006,.016),.005),AMBER); T.put(box((s*.540,1.003,.428),(.036,.006,.012),.004),hexc('FFF3E0'))
    T.put(box((0,.944,1.362),(.150,.012,.011),.006),REDL)
    T.put(box((.360,1.056,.352),(.088,.008,.032),.006),hexc('F3EFE6')); T.put(box((.360,1.063,.352),(.060,.004,.010),.003),hexc('33363E')); T.put(box((0,.998,.575),(.085,.020,.085),.012),INK)
    R0=Part(); R0.solid=True; tyre(R0,.232,.135,.165,groove=2,seg=44); q=Matrix.Rotation(math.radians(90),3,'Z'); T.raw(([q@V(v)+V((0,1.062,.575)) for v in R0.v],R0.f),RUBBER)
    by=Matrix.Rotation(-math.pi/2,3,'X'); c=(0,1.062,.575); T.put(lathe([(.196,.040),(.196,.066),(.188,.076),(.176,.076),(.172,.066)],seg=52,c=c,rot=by),CHROME); P.put(lathe([(.180,.030),(.180,.068),(.168,.078),(.120,.084),(.001,.087)],seg=52,c=c,rot=by),WHITE_)
    cov=bpy.data.objects.new('cov',bpy.data.meshes.new('cov')); g=lathe([(.180,.030),(.180,.068),(.168,.078),(.120,.084),(.001,.087)],seg=52,c=c,rot=by); cov.data.from_pydata([tuple(v) for v in g[0]],[],g[1]); cv=Skin(cov); k=.00098
    for pts in ([(187,946),(250,943),(330,938),(400,930),(455,918)],[(226,948),(206,978),(184,1010),(200,1013),(245,979),(300,985),(380,983),(430,968),(462,942)]): T.raw(ribbon(cv,[(-(a-326)*k,2,.575-(b-965)*k) for a,b in pts],(0,-1,0),lambda t:.0150*(.62+.38*math.sin(math.pi*min(1,.15+.75*t))),.0035,across=3,edge=.006),WHITE_)
    # ---- inside: pale leather bucket with pink piping, dash with a grab bar, shelf behind the seat
    bucket(C,HIDE,hexc('F2D6DA'),PINKL,back=.76,y=.378); dash(C,hexc('2A2731'),y=-.335,z=.565,dial=hexc('FFF1D0')); merge(T,C,LIFT)
    T.put(box((0,-.318,.700),(.500,.030,.040),.020,None,2),hexc('2A2731')); T.put(tube([(.200,-.280,.705),(.215,-.255,.712),(.385,-.255,.712),(.400,-.280,.705)],[.011,.011],seg=10,sub=4,caps=2),CHROME)
    for s in (1,-1): T.put(box((s*.418,.050,.668),(.080,.300,.014),.012,None,2),HIDE); T.put(box((s*.418,.050,.6835),(.060,.270,.003),.002),PINKL)
    T.put(box((0,.690,.672),(.490,.235,.014),.012),hexc('2B2833')); T.put(box((0,.900,.735),(.470,.014,.055),.010),hexc('2B2833'))
    for s in (1,-1): T.put(disc((s*.300,.690,.690),(0,0,1),.115,.016,30,.4),HIDE); T.put(disc((s*.300,.690,.700),(0,0,1),.092,.010,28,.4),INK); T.put(ellipsoid((s*.300,.690,.704),(.040,.040,.018),seg=20,rings=10),PINKL)
    def w(r_,wd):
        m=Part(); m.solid=True; rim=r_*.66; tyre(m,r_,wd,rim,groove=3,knob=0); rimbase(m,rim,wd,hexc('E4E7EF'),hexc('121116'),.24); brake(m,rim,wd,None); m.put(box((wd*.12,-rim*.52,0),(.026,rim*.13,rim*.30),.018),PINKL)
        n=16                                                                                            # shoulder blocks: it may leave the road
        for i in range(n):
            a=2*math.pi*i/n; Q=Matrix.Rotation(-a,3,'X')
            for x in (-wd*.455,wd*.455): m.put(box(Q@V((x,0,r_*.952)),(wd*.050,.028,r_*.040),.006,Q,1),tuple(v*1.12 for v in RUBBER))
        for k in range(5):                                                                              # five double spokes, polished front, black sides
            for o in (-.155,.155): spoke(m,2*math.pi*k/5+o,rim*.18,rim*.985,rim*.088,rim*.062,wd*.30,wd*.445,.024,hexc('F0F2F7') if o<0 else hexc('DDE1EA'),skew=-o*rim*.40)
        hub(m,wd*.34,rim*.25,hexc('1B1920'),5,hexc('C9CED9'),PINKL)
        for k in range(20): a=2*math.pi*k/20; m.put(disc((wd*.472,rim*.985*math.sin(a),rim*.985*math.cos(a)),(1,0,0),.0055,.008,8),hexc('8D93A2'))
        return m
    return dict(paint=P,accent=A,trim=T,wf=w(.285,.225),wr=w(.285,.235),F=(.570,.285,-.66),R=(.570,.285,.62))
c=dhari(); PRE={'paint':'Kart_Paint_','accent':'Kart_Accent_','trim':'Kart_Trim_','wf':'Kart_WheelF_','wr':'Kart_WheelR_'}; made={k:finish2(c[k],PRE[k]+'dhari') for k in PRE}
for k,v in c['trim'].kin.items(): made[k]=finish2(v,{'chrome':'Kart_Chrome_','glow':'Kart_Glow_','brake':'Kart_Brake_'}[k]+'dhari')
tris={k:sum(len(p.vertices)-2 for p in o.data.polygons) for k,o in made.items()}; print('CAR dhari',tris,'total',sum(tris.values())+tris['wf']+tris['wr']); objs=list(made.values())
for o in [o for o in bpy.context.scene.collection.objects if o not in objs]: bpy.data.objects.remove(o)
if ARG[0]=='preview':
    # the driver, frozen in his driving pose
    drv=[]
    if os.path.exists('E:/PogoCat/Tests/dcar/driver.blend'):
        with bpy.data.libraries.load('E:/PogoCat/Tests/dcar/driver.blend') as (s,d): d.objects=list(s.objects)
        drv=[o for o in d.objects if o]
    pm=preview_mat('p','FF4FA6',.22,1); am=preview_mat('a','FF8CC6',.35,.5); cm=preview_mat('c','C3CAD9',.12,0,1); em=preview_mat('g','FFFFFF',.4); V_=[(38,16),(218,20),(90,4),(0,10),(180,14),(-35,48)]
    if len(ARG)>2: V_=[V_[int(i)] for i in ARG[2].split(',')]
    cols=min(3,len(V_)); rows=(len(V_)+2)//3
    for j,(yaw,_) in enumerate(V_):
        e=bpy.data.objects.new('e',None); bpy.context.scene.collection.objects.link(e)
        def inst(o,loc=(0,0,0),flip=False,mt=None):
            q=bpy.data.objects.new('i',o.data.copy() if mt else o.data); bpy.context.scene.collection.objects.link(q); q.parent=e; q.location=loc; q.rotation_euler=(0,0,math.pi if flip else 0)
            if mt: q.data.materials.clear(); q.data.materials.append(mt)
        m=made; inst(m['paint'],mt=pm); inst(m['accent'],mt=am); [inst(m[k],mt=(cm if k=='chrome' else None)) for k in ('trim','chrome','glow','brake') if k in m]; [inst(o,(0,0,LIFT)) for o in drv]
        for s in (1,-1): inst(m['wf'],(s*c['F'][0],c['F'][2],c['F'][1]),s<0); inst(m['wr'],(s*c['R'][0],c['R'][2],c['R'][1]),s<0)
        el=math.radians(V_[j][1]-20); e.rotation_euler=(Matrix.Rotation(el,3,'X')@Matrix.Rotation(math.radians(-yaw),3,'Z')).to_euler(); e.location=(j%3*2.55,0,-(j//3)*2.15)
    for o in objs: o.hide_render=True
    cx=(cols-1)*1.275; cz=-(rows-1)*1.075+.66; area((-4,-12,10),2600,5,(1,.95,.86),(2.3,0,-1)); area((14,-8,3),1100,5,(.75,.87,1),(2.3,0,-1)); area((2,10,8),900,6,(1,1,1),(2.3,0,-1)); Wd=7.75*cols/3; Hd=2.15*rows+.1; X=640*cols; co=setup_preview((X,int(X*Hd/Wd)),16,50); bpy.context.scene.cycles.device='CPU'; bpy.context.scene.render.threads_mode='FIXED'; bpy.context.scene.render.threads=6; co.data.type='ORTHO'; co.data.ortho_scale=max(Wd,Hd); shoot(co,(cx,-20,cz+7.3),(cx,0,cz),ARG[1])
else:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'CarDhari.blend')); export(os.path.join(ARG[1],'CarDhari.fbx'),objs); print('EXPORTED')

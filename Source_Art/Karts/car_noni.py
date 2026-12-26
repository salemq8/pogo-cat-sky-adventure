"""Noni's car: a small red rear-engined sports car - round lamps on proud front wings, low bonnet between them, wide hips, roof line that runs down to the tail,
silver hoop behind the seat, engine slats, ducktail, light bar across the back. Own design in the style of the classic shape: no maker's name, crest or script.
blender -b --python car_noni.py -- preview out.png | -- export folder"""
import sys, os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); ARG=sys.argv[sys.argv.index('--')+1:]
_src=open(os.path.join(HERE,'cars.py'),encoding='utf8').read(); sys.argv=sys.argv[:1]; exec(_src[:_src.index('# ================================================================== CAT')]); exec(_src[_src.index('def finish(m,name'):_src.index('Part.solid=False; reset()')]); exec(_src[_src.index('def _tmp(m)'):_src.index('# ================================================================== OMAR')])
Part.solid=False; reset()
GOLDN=hexc('F6B71C'); INK=hexc('17151C'); DK=hexc('24222B'); SEAM=hexc('5A0E16'); GLASS=hexc('26303F'); GLASSL=hexc('6F8DAA'); TAN=hexc('2B2833')
def skin_of(ob): return Skin(ob)
def flat(vs,fs): return vs,fs
def extr(ring,xs,f):
    """profile ring [(y,z)] carried along x; f(x)->(dy,dz,scale)"""
    vs=[];fs=[];k=len(ring); c=(sum(p[0] for p in ring)/k,sum(p[1] for p in ring)/k)
    for x in xs: dy,dz,s=f(x); vs+=[(x,c[0]+(y-c[0])*s+dy,c[1]+(z-c[1])*s+dz) for y,z in ring]
    for i in range(len(xs)-1):
        for j in range(k): fs.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    return vs,fs+[tuple(range(k)),tuple(range((len(xs)-1)*k,len(xs)*k))[::-1]]
def protractor(m,skin,frame,s,col,ink):
    """her sign: a small half circle with ticks, flat edge down"""
    out=dense([(s*math.cos(a),s*math.sin(a)) for a in [math.pi*i/20 for i in range(21)]]+[(-s,-.12*s),(s,-.12*s)],.02); m.raw(drape(skin,frame,out,.004,.003),col)
    inn=dense([(.60*s*math.cos(a),.16*s+.60*s*math.sin(a)) for a in [math.pi*i/14 for i in range(15)]],.012); m.raw(drape(skin,frame,inn,.0085,.0),ink)
def noni():
    P,A,T=Part(),Part(),Part(); fr,rr=(-.60,.245,.288),(.56,.275,.318)
    def r(y,zc,zf,w,zs,zb,xf=.735,tk=.93): return (y,[(0,zc),(.42*w,zc+.42*(zf-zc)),(xf*w,zf),(.935*w,zs+.050),(w,zs-.010),(tk*w,zb+.05),(tk*w*.88,zb),(0,zb)])
    b=cage([r(-1.050,.285,.285,.40,.255,.195),r(-1.030,.340,.350,.505,.300,.155),r(-.965,.385,.455,.590,.355,.130),r(-.850,.420,.535,.645,.415,.122),r(-.680,.458,.588,.678,.455,.122),r(-.500,.500,.592,.672,.465,.122),r(-.360,.545,.572,.652,.455,.120),r(-.18,.560,.556,.636,.445,.118),r(.06,.560,.556,.632,.445,.118),r(.24,.572,.588,.668,.468,.120),r(.40,.590,.632,.722,.505,.124),r(.56,.590,.655,.748,.522,.130),r(.72,.580,.640,.742,.515,.140),r(.87,.555,.585,.708,.480,.165),r(.97,.520,.525,.650,.430,.205),r(1.005,.455,.455,.590,.370,.245)],sub=2,crease={('row',1):.25,('row',-2):.45}); full=Skin(b)
    cut(b,[(tub(-.40,.44,.285,.215),2),(box((0,-1.045,.232),(.235,.070,.030),.026,None,3),1),(box((.395,-.985,.232),(.105,.085,.040),.028,rz(20),3),1),(box((-.395,-.985,.232),(.105,.085,.040),.028,rz(-20),3),1)]+wells(fr,rr,.375)); sk=Skin(b)
    P.raw(take(b,0),WHITE_); T.raw(take(b,1),INK); T.raw(take(b,2),hexc('35313C'))
    for y,z,q in (fr,rr): P.rawboth(lip(full,.95,(y,z),q-.012,.026,4,176),WHITE_)
    # ---- roof line: from the hoop behind the seat down to the engine lid, smoked glass let into it
    def c(y,zt,w,zb,sh=.62): h=zt-zb; return (y,[(0,zt),(.50*w,zt-.05*h),(.84*w,zt-.24*h),(.965*w,zt-sh*h),(w,zb),(w*.9,zb-.03),(.5*w,zb-.03),(0,zb-.03)])
    g=cage([c(.452,.872,.345,.545),c(.475,.874,.352,.545),c(.56,.850,.362,.545),c(.67,.796,.366,.545),c(.78,.724,.360,.535),c(.88,.650,.342,.520),c(.96,.585,.305,.500),c(.99,.550,.275,.485)],sub=2,crease={('row',0):1,('row',1):.5}); gs=Skin(g); me=g.data; P.raw(([v.co.copy() for v in me.vertices],[tuple(p.vertices) for p in me.polygons]),lambda p:WHITE_ if p.y>.462 else (.24,.10,.12))
    nz_=(Vector((0,-.56,-.83))).normalized(); vax=Vector((0,-.83,.56)).normalized(); o=Vector((0,.65,.80))-nz_*.4
    win=dense([(.262,-.150),(.240,.105),(.195,.138),(0,.148),(-.195,.138),(-.240,.105),(-.262,-.150),(-.220,-.180),(0,-.190),(.220,-.180)],.022)
    T.raw(drape(gs,(o,(1,0,0),vax),win,.0035,.0),INK); W2=[(x*.91,(y-.01)*.90+.010) for x,y in win]; T.raw(drape(gs,(o,(1,0,0),vax),W2,.0062,.0),lambda p:mix(GLASS,GLASSL,.15+.75*sst(.62,.86,p.z)))
    # small side windows of the roof
    for s in (1,-1):
        T.raw(drape(gs,((s*1,.56,.715),(0,s*-1.,0),(0,0,1)),dense([(-.075*s,-.060),(.085*s,-.060),(.070*s,.052),(-.010*s,.058),(-.060*s,.005)][::s],.02),.004,.0),INK); T.raw(drape(gs,((s*1,.56,.715),(0,s*-1.,0),(0,0,1)),dense([(-.060*s,-.050),(.074*s,-.050),(.060*s,.042),(-.006*s,.047),(-.048*s,.005)][::s],.02),.0065,.0),lambda p:mix(GLASS,GLASSL,sst(.66,.78,p.z)*.6))
    # hoop: broad brushed band
    hoop=[(.374,.415,.550),(.368,.432,.690),(.330,.444,.812),(.232,.450,.876),(0,.452,.897),(-.232,.450,.876),(-.330,.444,.812),(-.368,.432,.690),(-.374,.415,.550)]; hp=catmull([V(q) for q in hoop],7); vs=[];fs=[]
    for i,p in enumerate(hp):
        t=(hp[min(i+1,len(hp)-1)]-hp[max(i-1,0)]).normalized(); n=Vector((t.z,0,-t.x)).normalized(); n=n if n.dot(p-V((0,.44,.60)))>0 else -n
        for a,h in ((-.036,-.006),(-.034,.006),(-.026,.011),(.026,.011),(.034,.006),(.036,-.006)): vs.append(p+V((0,a,0))+n*h)
    for i in range(len(hp)-1):
        for j in range(6): fs.append((i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j))
    T.put((vs,fs+[tuple(range(6)),tuple(range((len(hp)-1)*6,len(hp)*6))[::-1]]),METAL)
    for s in (1,-1):
        for k in range(3): T.put(box((s*.3765,.428+k*.0,.655+k*.018),(.006,.020,.0035),.002,rz(0)),INK)
    # ---- face: round lamps that stand up on the wings, slim lights, dark mouth with bars
    for s in (1,-1):
        q=Vector((s*.10,-1,.52)).normalized(); R=q.to_track_quat('Z','Y').to_matrix(); h,_=full.hit(V((s*.440,-.945,.470))+q*.6,-q); h=h if h is not None else V((s*.44,-.94,.47)); cc=h-q*.016
        P.put(lathe([(.088,-.075),(.112,-.020),(.1165,.018),(.113,.034),(.104,.040),(.098,.032)],seg=36,c=cc,rot=R),WHITE_); T.put(lathe([(.090,.018),(.1005,.028),(.1010,.036),(.0955,.041),(.0900,.036),(.0880,.026)],seg=36,c=cc,rot=R),CHROME)
        T.put(ellipsoid(cc+q*.024,(.0915,.0915,.030),rot=R,seg=32,rings=14),LAMP); T.put(ellipsoid(cc+q*.046+R@V((0,.004,0)),(.036,.036,.012),rot=R,seg=22,rings=8),hexc('FFFFFF')); T.put(torus(cc+q*.046,.0500,.0030,rot=R,seg=30,sec=6),hexc('D9CFA8'))
        fz=(0,1,0); T.raw(ribbon(full,[(s*.270,-2,.318),(s*.37,-2,.322),(s*.470,-2,.330)],fz,.022,.004,across=3),INK); T.raw(ribbon(full,[(s*.285,-2,.319),(s*.37,-2,.322),(s*.455,-2,.329)],fz,.011,.009,across=3),LED); T.raw(ribbon(full,[(s*.485,-2,.333),(s*.510,-2,.337),(s*.530,-2,.341)],fz,.020,.007,across=3),hexc('FF9A2E'))
        for k in range(3): T.put(box((s*.395,-.965,.212+k*.020),(.098,.010,.0032),.003,rz(20*s)),STEEL_)
    for k in range(3): T.put(box((0,-1.012,.218+k*.014),(.225,.010,.0030),.0025),STEEL_)
    T.put(tube([(.600,-.80,.140),(.560,-.93,.132),(.40,-1.030,.130),(0,-1.075,.130),(-.40,-1.030,.130),(-.560,-.93,.132),(-.600,-.80,.140)],[.016,.022,.022,.016],seg=12,sub=8,caps=3,flat=.7),INK)
    # ---- bonnet: seams, raised middle, badge, washers; low black wiper panel
    for s in (1,-1):
        T.raw(ribbon(full,[(0,-1.005,1),(s*.12,-.998,1),(s*.215,-.955,1),(s*.262,-.80,1),(s*.285,-.62,1),(s*.300,-.452,1)],DOWN,.008,.0022,edge=.004),SEAM); T.put(ellipsoid((s*.10,-.505,(full.top(s*.10,-.505)[0] or V((0,0,.51))).z),(.012,.016,.007),seg=12,rings=8),INK)
    T.raw(ribbon(full,[(-.300,-.452,1),(-.15,-.462,1),(0,-.465,1),(.15,-.462,1),(.300,-.452,1)],DOWN,.030,.003,across=3),INK)
    protractor(T,full,((0,-.955,2),(-1,0,0),(0,1,0)),.036,GOLDN,hexc('B3101C'))
    # low raked screen
    fp=[(.342,-.455,.565),(.330,-.415,.650),(.292,-.365,.748),(.215,-.342,.790),(0,-.335,.802),(-.215,-.342,.790),(-.292,-.365,.748),(-.330,-.415,.650),(-.342,-.455,.565)]; T.put(tube(fp,[.0145,.0145],seg=12,sub=6,caps=2),INK); T.put(tube([(p[0]*1.012,p[1]-.010,p[2]+.006) for p in fp],[.0065,.0065],seg=8,sub=6,caps=1),CHROME)
    for s in (1,-1):
        d=(-s,0,0)
        # doors, handles, mirrors, sill, gold line, intake in the hips
        T.raw(ribbon(sk,[(s*1,-.315,.545),(s*1,-.330,.42),(s*1,-.310,.200)],d,.0075,.0022,edge=.004),SEAM); T.raw(ribbon(sk,[(s*1,.205,.560),(s*1,.215,.43),(s*1,.150,.200)],d,.0075,.0022,edge=.004),SEAM); T.raw(ribbon(sk,[(s*1,-.310,.200),(s*1,-.08,.196),(s*1,.150,.200)],d,.0065,.0022,edge=.004),SEAM)
        h,_=sk.hit((s*1,.115,.478),d); T.put(tube([(h.x-s*.006,.065,.478),(h.x+s*.017,.080,.480),(h.x+s*.017,.150,.480),(h.x-s*.006,.165,.478)],[.0085,.0085],seg=10,sub=4,caps=2),CHROME)
        T.raw(ribbon(sk,[(s*1,-.285,.262),(s*1,-.05,.258),(s*1,.190,.262)],d,.040,.004,across=4),INK); A.raw(ribbon(sk,[(s*1,-.285,.294),(s*1,-.05,.290),(s*1,.190,.294)],d,.010,.005,across=3),WHITE_)
        T.put(box((s*.625,-.02,.128),(.034,.285,.026),.022,rx(-1)),INK)
        for k in range(4): T.raw(ribbon(sk,[(s*1,.262+k*.017,.505),(s*1,.268+k*.017,.462),(s*1,.264+k*.017,.420)],d,.0085,.0030,sub=5,across=3,edge=.004),INK)
        T.put(tube([(s*.348,-.360,.590),(s*.430,-.352,.622)],[.012,.010],seg=10,sub=1,caps=1),INK); P.put(ellipsoid((s*.470,-.346,.640),(.058,.034,.036),seg=24,rings=14),WHITE_); T.put(ellipsoid((s*.470,-.322,.640),(.046,.016,.027),seg=20,rings=10),hexc('BFE6F5'))
        T.raw(drape(full,((s*.560,-.640,2),(1,0,0),(0,-1,0)),circ(.020,18),.003,.002),SEAM) if s<0 else None
    # ---- engine lid: slats, ducktail, light bar, bumper, pipes
    lid=Skin(_tmp(P)); nl=Vector((0,-.52,-.85)).normalized()
    for k in range(5): y=.822+k*.030; T.raw(ribbon(gs,[(-.200+k*.006,y,1.2),(0,y+.004,1.2),(.200-k*.006,y,1.2)],DOWN,.0165,.0045,across=3,edge=.006),INK)
    ring=[(.905,.545),(.940,.578),(.985,.612),(1.030,.633),(1.046,.630),(1.040,.612),(1.010,.575),(.985,.530),(.960,.500),(.915,.510)]; xs=[-.560+1.120*i/20 for i in range(21)]
    P.put(extr(ring,xs,lambda x:(-.055*(abs(x)/.56)**2.2,-.050*(abs(x)/.56)**2.6,1-.30*(abs(x)/.56)**5)),WHITE_); T.raw(ribbon(Skin(_tmp(P)),[(-.36,3,.608),(-.18,3,.618),(0,3,.620),(.18,3,.618),(.36,3,.608)],(0,-1,0),.010,.004,across=3),INK)
    bz=(0,-1,0); T.raw(ribbon(full,[(-.565,2,.428),(-.30,2,.438),(0,2,.440),(.30,2,.438),(.565,2,.428)],bz,.074,.004,across=6),INK); T.raw(ribbon(full,[(-.545,2,.430),(-.30,2,.439),(0,2,.441),(.30,2,.439),(.545,2,.430)],bz,lambda k:.020+.030*abs(2*k-1)**5,.010,across=5),REDL)
    for s in (1,-1): T.raw(ribbon(full,[(s*.415,2,.418),(s*.455,2,.417),(s*.500,2,.415)],bz,.014,.0125,sub=4,across=3),hexc('FFF3E0')); T.raw(ribbon(full,[(s*.20,2,.330),(s*.36,2,.326),(s*.50,2,.322)],bz,.012,.004,across=3),SEAM)
    T.put(box((0,.985,.232),(.430,.055,.046),.036,rx(6),3),INK); T.put(box((0,1.022,.338),(.100,.012,.040),.010,rx(-8)),hexc('F3EFE6')); T.put(box((0,1.0285,.338),(.092,.008,.033),.006,rx(-8)),hexc('FBF8F0'))
    T.put(ellipsoid((0,1.036,.332),(.020,.005,.016),seg=16,rings=8),hexc('C4121F'))
    for a,bz_ in ((-.026,.013),(-.010,.027),(.010,.027),(.026,.013)): T.put(ellipsoid((a,1.036,.335+bz_),(.0085,.004,.0110),seg=12,rings=6),hexc('C4121F'))
    for s in (1,-1):
        for x in (.285,.370): T.put(tube([(s*x,.90,.222),(s*x,1.052,.222)],[.034,.038],seg=22,sub=1,caps=1),CHROME); T.put(disc((s*x,1.092,.222),(0,1,0),.031,.008,18),BLACK)
    # ---- inside: slim seat (the case and the tail need room), red stitching, dash, trim round the opening
    t=T; t.put(box((0,.10,.330),(.200,.205,.046),.040,rx(4),3),TAN); R=rx(-6); z,back=.345,.800; h=(back-z)/2; y=.352
    t.put(box((0,y,z+h),(.176,.026,h),.024,R,3),TAN); t.put(box((0,y-.022,z+h),(.100,.012,h*.86),.010,R,3),hexc('C4121F'))
    for k in range(4): t.put(box((0,y-.034+(k-1.5)*.012,z+h*(.40+.38*k)),(.094,.004,.0045),.003,R),hexc('7E0B14'))
    for s in (1,-1): t.put(box((s*.176,.10,.375),(.028,.180,.030),.026,None,3),hexc('3A3642'))
    t.put(box((0,y+.030,back+.040),(.082,.026,.044),.024,R,3),TAN); t.put(box((0,y+.006,back+.040),(.056,.008,.026),.007,R),GOLDN)
    dash(T,hexc('2A2731'),y=-.335,z=.566,dial=hexc('FFF1D0')); T.raw(rimline(sk,.285,-.40,.44,.07,r=.014),INK)
    def w(r_,wd):
        m=Part(); m.solid=True; rim=r_*.70; tyre(m,r_,wd,rim,groove=3); rimbase(m,rim,wd,hexc('DADDE6'),hexc('121116'),.26); brake(m,rim,wd,None); m.put(box((wd*.12,-rim*.52,0),(.026,rim*.13,rim*.30),.018),GOLDN)
        for k in range(5):                                                                     # five broad petals, polished, on black
            a=2*math.pi*k/5; Q=Matrix.Rotation(-a,3,'X'); prof=[(.20,.105),(.34,.150),(.55,.185),(.76,.215),(.92,.205),(.99,.150)]; vs=[]; n=len(prof)
            for x in (0,1):
                for u_,hw in prof: xx=wd*(.30+.16*u_)+(.0 if x else -.030); vs+=[Q@V((xx-(.010 if x else 0),-hw*rim*(1 if x else .9),u_*rim)),Q@V((xx,0,u_*rim)),Q@V((xx-(.010 if x else 0),hw*rim*(1 if x else .9),u_*rim))]
            fs=[]
            for i in range(n-1):
                for j in range(2): e=n*3; fs+=[(e+i*3+j,e+i*3+j+1,e+(i+1)*3+j+1,e+(i+1)*3+j),(i*3+j,(i+1)*3+j,(i+1)*3+j+1,i*3+j+1)]
                for j in (0,2): e=n*3; fs.append((i*3+j,(i+1)*3+j,e+(i+1)*3+j,e+i*3+j) if j==0 else (i*3+j,e+i*3+j,e+(i+1)*3+j,(i+1)*3+j))
            e=n*3; fs+=[(0,e,e+1,1),(1,e+1,e+2,2)]; q=(n-1)*3; fs+=[(q,q+1,e+q+1,e+q),(q+1,q+2,e+q+2,e+q+1)]; m.put((vs,fs),lambda p:mix(hexc('A9AFBC'),hexc('ECEEF4'),sst(.25,.85,math.hypot(p.y,p.z)/rim)))
        hub(m,wd*.35,rim*.21,hexc('1B1920'),5,hexc('C9CED9'),GOLDN); return m
    return dict(paint=P,accent=A,trim=T,wf=w(.245,.215),wr=w(.275,.275),F=(.570,.245,-.60),R=(.600,.275,.56))
STEEL_=hexc('4A4754')
c=noni(); PRE={'paint':'Kart_Paint_','accent':'Kart_Accent_','trim':'Kart_Trim_','wf':'Kart_WheelF_','wr':'Kart_WheelR_'}; made={k:finish(c[k],PRE[k]+'noni') for k in PRE}
for k,v in c['trim'].kin.items(): made[k]=finish(v,{'chrome':'Kart_Chrome_','glow':'Kart_Glow_','brake':'Kart_Brake_'}[k]+'noni')
tris={k:sum(len(p.vertices)-2 for p in o.data.polygons) for k,o in made.items()}; print('CAR noni',tris,'total',sum(tris.values())+tris['wf']+tris['wr']); objs=list(made.values())
for o in [o for o in bpy.context.scene.collection.objects if o not in objs]: bpy.data.objects.remove(o)
if ARG[0]=='preview':
    pm=preview_mat('p','D4141F',.22,1); am=preview_mat('a','F6B71C',.35,.5); cm=preview_mat('c','C3CAD9',.12,0,1); V_=[(38,16),(218,20),(90,4),(0,10),(180,14),(-35,48)]
    for j,(yaw,_) in enumerate(V_):
        e=bpy.data.objects.new('e',None); bpy.context.scene.collection.objects.link(e)
        def inst(o,loc=(0,0,0),flip=False,mt=None):
            q=bpy.data.objects.new('i',o.data.copy() if mt else o.data); bpy.context.scene.collection.objects.link(q); q.parent=e; q.location=loc; q.rotation_euler=(0,0,math.pi if flip else 0)
            if mt: q.data.materials.clear(); q.data.materials.append(mt)
        m=made; inst(m['paint'],mt=pm); inst(m['accent'],mt=am); [inst(m[k],mt=(cm if k=='chrome' else None)) for k in ('trim','chrome','glow','brake') if k in m]
        for s in (1,-1): inst(m['wf'],(s*c['F'][0],c['F'][2],c['F'][1]),s<0); inst(m['wr'],(s*c['R'][0],c['R'][2],c['R'][1]),s<0)
        el=math.radians(V_[j][1]-20); e.rotation_euler=(Matrix.Rotation(el,3,'X')@Matrix.Rotation(math.radians(-yaw),3,'Z')).to_euler(); e.location=(j%3*2.35,0,-(j//3)*1.75)
    for o in objs: o.hide_render=True
    area((-4,-12,10),2600,5,(1,.95,.86),(2.3,0,-1)); area((14,-8,3),1100,5,(.75,.87,1),(2.3,0,-1)); area((2,10,8),900,6,(1,1,1),(2.3,0,-1)); co=setup_preview((1800,900),20,50); bpy.context.scene.cycles.device='CPU'; bpy.context.scene.render.threads_mode='FIXED'; bpy.context.scene.render.threads=8; co.data.type='ORTHO'; co.data.ortho_scale=7.1; shoot(co,(2.35,-20,-.45+7.3),(2.35,0,-.45),ARG[1])
else:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'CarNoni.blend')); export(os.path.join(ARG[1],'CarNoni.fbx'),objs); print('EXPORTED')

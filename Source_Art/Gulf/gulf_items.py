"""Items, things to knock over, cup and shield of the Gulf update.  blender -b --python gulf_items.py -- export <Models> | icons <dir> | preview <png>"""
import sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gkit import *
ARG=sys.argv[sys.argv.index('--')+1:]; reset(); I={}
def m(n): I[n]=G(); return I[n]
# ---- date: one glossy fruit, three of them circle the car
a=m('Item_Date'); 
def dshape(v): v=v.copy(); k=1+.045*math.sin(math.atan2(v.y,v.x)*7+v.z*5)*(1-abs(v.z)); v.x*=k; v.y*=k; v.z*=1-.08*v.x*v.x; return v
a.solid(ellipsoid((0,0,0),(.125,.125,.215),seg=30,rings=22,shape=dshape),lambda p:mix(hexc('6B2F12'),hexc('B5642A'),sst(-.22,.16,p.z+.4*p.x)))
a.solid(lathe([(.001,.232),(.045,.226),(.066,.204),(.050,.190),(.001,.186)],seg=16),hexc('EFC77C')); a.solid(cyl((0,0,.215),(.012,0,.262),.014,.010,8),hexc('C79243'))
# ---- karak: waisted tea glass on a saucer
a=m('Item_Karak')
a.solid(lathe([(.001,-.235),(.14,-.235),(.225,-.215),(.262,-.180),(.250,-.172),(.215,-.196),(.13,-.212),(.001,-.212)],seg=40),lambda p:GOLD if math.hypot(p.x,p.y)>.236 else IVORY)
a.solid(lathe([(.001,-.205),(.092,-.205),(.108,-.190),(.112,-.13),(.092,-.05),(.088,.0),(.110,.10),(.142,.185),(.150,.212),(.141,.214),(.128,.180)],seg=40),lambda p:hexc('F6E3C2') if p.z>.176 else (hexc('FFF1D8') if p.z<-.175 else mix(hexc('A9561F'),hexc('D98A45'),sst(-.17,.17,p.z))))
a.solid(lathe([(.001,.176),(.128,.176),(.132,.170),(.001,.160)],seg=36),hexc('E3A468')); a.solid(torus((0,0,.212),.146,.010,seg=40,sec=8),GOLD)
for t in range(12): b=2*math.pi*t/12; a.solid(ellipsoid((.106*math.cos(b),.106*math.sin(b),.075),(.011,.011,.030),seg=8,rings=6),hexc('FFE9B8'))
for x,y,s in ((.03,.02,.020),(-.05,-.03,.015),(.0,-.06,.012)): a.solid(ellipsoid((x,y,.180),(s,s,.008),seg=10,rings=6),hexc('F6D3A2'))
# ---- the puddle it leaves
a=m('Item_Spill'); n=48; prof=[(1,0),(.97,.022),(.90,.036),(.6,.036),(.25,.034),(.02,.034)]
def rim(t): return 1.32*(1+.10*math.sin(3*t+.5)+.07*math.sin(5*t+2)+.035*math.sin(9*t))
vs=[(rim(2*math.pi*j/n)*q*math.cos(2*math.pi*j/n),rim(2*math.pi*j/n)*q*math.sin(2*math.pi*j/n),z) for q,z in prof for j in range(n)]; fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]
a.raw((vs,fs),lambda p:mix(hexc('D08A48'),hexc('8E4A1C'),sst(.75,1.25,math.hypot(p.x,p.y)))); rn=random.Random(5)
for k in range(9): t=rn.random()*6.28; r=rn.random()*1.0; s=.04+.06*rn.random(); a.solid(ellipsoid((r*math.cos(t),r*math.sin(t),.036),(s,s,.012),seg=12,rings=6),hexc('EFC08A'))
for t in (.4,1.7,2.9,4.1,5.4): r=rim(t)*1.13+.05; s=.10+.05*math.sin(t*7); a.solid(ellipsoid((r*math.cos(t),r*math.sin(t),.012),(s,s,.026),seg=14,rings=6),hexc('A55F2A'))
# ---- falcon: body, and wings that turn at the shoulder
a=m('Item_Falcon'); BR=hexc('7A5236'); BRD=hexc('4B3022'); CR=hexc('FBEBD0')
def fcol(p):
    c=mix(CR,BR,sst(-.02,.07,p.z+.10*p.y)); 
    if c[0]>.7 and math.sin(p.y*46)*math.sin(p.x*52+p.z*30)>.55: c=BR
    return c
a.solid(loft([(-.34,0,.055,.02,.02,2),(-.30,0,.06,.085,.085,2),(-.12,0,.02,.150,.145,2.1),(.08,0,-.005,.150,.135,2.1),(.26,0,-.01,.095,.080,2),(.36,0,-.01,.05,.035,2),(.38,0,-.01,.01,.01,2)],seg=30,sub=6),fcol)
a.solid(ellipsoid((0,-.36,.115),(.112,.120,.108),seg=28,rings=20),lambda p:mix(CR,BRD,sst(.09,.15,p.z+.25*(p.y+.36))))
a.solid(tube([(0,-.455,.112),(0,-.515,.100),(0,-.530,.060)],[.040,.026,.006],seg=12,sub=4,caps=3),lambda p:mix(hexc('FFC63D'),hexc('3A2C2C'),sst(-.49,-.525,p.y)))
for s in (1,-1): a.solid(ellipsoid((s*.082,-.432,.132),(.030,.026,.038),seg=16,rings=12),hexc('201A22')); a.solid(ellipsoid((s*.094,-.452,.147),(.010,.008,.012),seg=8,rings=6),W); a.solid(tube([(s*.030,-.475,.168),(s*.110,-.425,.180)],[.013,.010],seg=8,sub=1,caps=2),BRD); a.solid(tube([(s*.085,-.445,.095),(s*.082,-.425,.045)],[.014,.007],seg=8,sub=1,caps=2),BRD)
for k in range(5): t=math.radians((k-2)*11); a.solid(box((math.sin(t)*.22,.33+math.cos(t)*.17,-.006),(.040,.19,.009),.008,rz(-math.degrees(t)),2),lambda p:BRD if math.sin(p.y*34)>.35 or p.y>.66 else BR)
for s in (1,-1):
    a.solid(tube([(s*.06,.04,-.12),(s*.065,.02,-.19)],[.030,.018],seg=10,sub=2),CR)
    for k in (-1,0,1): a.solid(tube([(s*.065,.02,-.19),(s*.065+k*.026,-.045,-.215),(s*.065+k*.030,-.070,-.245)],[.013,.011,.003],seg=8,sub=3),hexc('FFC63D'))
def wing(s):
    w=G(); N,M=16,6
    def P(i,j,top):
        u=i/N; v=j/M; lead=-.13+.10*u*u-.06*math.sin(u*3.1); ch=.24*(1-.55*u**2.4); y=lead+ch*v; z=.05*math.sin(u*math.pi*.9)+(.026*(1-u*.6)*math.sin(math.pi*min(1,v*.9+.08)) if top else -.012*(1-u)); return (s*(.0+u*.74),y,z)
    for top in (1,0):
        vs=[P(i,j,top) for i in range(N+1) for j in range(M+1)]; fs=[(i*(M+1)+j,(i+1)*(M+1)+j,(i+1)*(M+1)+j+1,i*(M+1)+j+1) for i in range(N) for j in range(M)]
        w.two((vs,fs),(lambda p:mix(hexc('8E6242'),BR,sst(-.05,.10,p.y))) if top else (lambda p:mix(CR,hexc('D9B98C'),sst(-.05,.10,p.y))))
    # long rounded feathers, fanned from the wrist
    for k in range(11):
        u=.06+.90*k/10; x=u*.74; lead=-.13+.10*u*u-.06*math.sin(u*3.1); y=lead+.24*(1-.55*u**2.4)-.03; z=.05*math.sin(u*math.pi*.9); L=(.10+.05*u if k<6 else .15+.035*(k-5)); t=math.radians(0 if k<5 else (k-4)*11); d=V((s*math.sin(t),math.cos(t),-.02)); q=V((s*x,y,z)); w.solid(tube([q,q+d*L*.6,q+d*L],[.036,.040,.020],seg=10,sub=2,caps=3,flat=.22),(lambda p,a=q,l=L:mix(BR,BRD,sst(.35,.8,(p-a).length/l))))
    return w
I['Item_WingL']=wing(1); I['Item_WingR']=wing(-1)
# ---- magnet
a=m('Item_Magnet'); arc=[(.19*math.cos(t),0,.03+.19*math.sin(t)) for t in [math.pi*k/12 for k in range(13)]]; path=[(.19,0,-.22)]+arc+[(-.19,0,-.22)]
a.solid(tube(path,[.085,.085],seg=20,sub=3,caps=1,flat=.9),lambda p:hexc('F4F6FB') if p.z<-.115 else (hexc('C9CEDC') if p.z<-.10 else mix(hexc('C42B3A'),hexc('FF5563'),sst(-.1,.28,p.z))))
for s in (1,-1): a.solid(tube([(s*.10,0,-.33),(s*.13,0,-.38),(s*.09,0,-.42),(s*.12,0,-.47)],[.016,.012],seg=8,sub=1,caps=2),hexc('FFD84A')); a.solid(tube([(s*.26,0,-.33),(s*.29,0,-.38),(s*.25,0,-.42),(s*.28,0,-.47)],[.016,.012],seg=8,sub=1,caps=2),hexc('FFD84A'))
# ---- horn: a stadium air horn
a=m('Item_Horn'); Q=rx(90)
a.solid(lathe([(.035,-.06),(.045,.02),(.062,.12),(.105,.22),(.190,.30),(.215,.315),(.222,.335),(.205,.340),(.150,.29),(.06,.14),(.001,.10)],seg=40,c=(0,-.02,.13),rot=Q),lambda p:GOLD if p.y<-.325 else mix(hexc('FF5A4F'),hexc('FF8A5C'),sst(.0,.35,p.z)))
a.solid(ellipsoid((0,.06,.13),(.075,.090,.075),seg=20,rings=14),hexc('3A3344')); a.solid(cyl((0,.06,.08),(0,.06,-.02),.045,.045,16),hexc('3A3344'))
a.solid(lathe([(.001,-.36),(.090,-.36),(.112,-.345),(.114,-.06),(.095,-.02),(.05,.0),(.001,.0)],seg=32,c=(0,.06,0)),lambda p:hexc('FFF3DC') if -.25<p.z<-.13 else hexc('2FA7B5')); a.solid(box((0,.06,.215),(.030,.055,.018),.014),hexc('FFC63D'))
# ---- dust: a little whirlwind
a=m('Item_Dust'); 
for k in range(7): u=k/6; r=.055+.20*u**1.15; a.solid(torus((.035*math.sin(k*1.7),.035*math.cos(k*1.7),-.27+u*.50),r,.040+.022*u,rot=rx(9*math.sin(k*2))@ry(9*math.cos(k*1.3)),seg=30,sec=10),mix(hexc('B9803F'),hexc('F7DCA2'),(u+.25*(k%2))/1.25))
for k in range(6): t=k*1.05; r=.30+.05*(k%2); a.solid(ellipsoid((r*math.cos(t),r*math.sin(t),-.12+.08*k),(.030,.030,.030),seg=10,rings=8),hexc('E8C07A'))
# ---- pogo spring
a=m('Item_Pogo'); a.solid(lathe([(.001,-.33),(.11,-.33),(.145,-.315),(.145,-.275),(.10,-.255),(.001,-.255)],seg=28),hexc('E5484D')); a.solid(spring((0,0,-.27),(0,0,.14),.088,.024,5,10),hexc('D5DAE6')); a.solid(lathe([(.001,.12),(.12,.12),(.135,.135),(.135,.175),(.10,.20),(.045,.215),(.045,.30),(.001,.30)],seg=28),hexc('2FB5AC')); a.solid(tube([(-.18,0,.30),(.18,0,.30)],[.034,.034],seg=14,sub=1,caps=3),lambda p:hexc('FFC63D') if abs(p.x)>.075 else hexc('3A3344'))
# ---- shield emblem
def outline(w,h,n=40):
    out=[]
    for i in range(n):
        t=2*math.pi*i/n; x=math.sin(t); z=math.cos(t); 
        if z>0: X=w*math.copysign(abs(x)**.45,x); Z=h*(.62+.10*(1-abs(x))*z+.06*z)
        else: X=w*math.copysign(abs(x)**(.80),x)*(1-.12*z*z); Z=h*(-1*abs(z)**1.15+.55*(1-abs(z)))
        out.append((X,Z))
    return out
a=m('Item_Shield'); a.solid(badge(outline(.30,.36),0,.045),lambda p:mix(GOLDD,hexc('FFD860'),sst(-.3,.25,p.z))); a.solid(badge(outline(.235,.285),0,.066),lambda p:mix(hexc('1C6FB8'),hexc('45C6E8'),sst(-.28,.2,p.z)))
for y in (-.066,.066):
    a.solid(ellipsoid((0,y,-.045),(.075,.022,.062),seg=20,rings=10),IVORY)
    for x,dz in ((-.092,.030),(-.036,.082),(.036,.082),(.092,.030)): a.solid(ellipsoid((x,y,-.01+dz),(.029,.020,.040),seg=14,rings=8),IVORY)
# ---- chip that flies when a box or the shield breaks
a=m('Item_Shard'); a.flat(([(0,.0,.14),(.13,.0,-.08),(-.12,.0,-.09),(0,.035,-.01),(0,-.035,-.01)],[(0,1,3),(1,2,3),(2,0,3),(1,0,4),(2,1,4),(0,2,4)]),W)
# ---- things beside the road
a=m('Loose_Cone'); a.flat(box((0,0,.025),(.21,.21,.025),.02),hexc('2E2838')); a.solid(lathe([(.17,.045)]+[(.155-(z-.08)*.2115,z) for z in (.08,.14,.195,.205,.26,.305,.315,.36,.415,.425,.46,.495,.505,.56,.60)]+[(.035,.625),(.001,.63)],seg=26),lambda p:W if .20<p.z<.31 or .42<p.z<.50 else mix(hexc('F2571F'),hexc('FF8A3D'),sst(.05,.6,p.z)))
a=m('Loose_Barrel'); a.solid(lathe([(.001,0),(.21,0),(.235,.02),(.24,.10),(.225,.115),(.24,.128),(.243,.135),(.246,.24),(.243,.335),(.24,.345),(.23,.355),(.245,.37),(.246,.48),(.24,.595),(.238,.605),(.225,.65),(.17,.665),(.001,.665)],seg=32),lambda p:hexc('FFF6E8') if .13<p.z<.34 else (hexc('E5484D') if p.z<.60 else hexc('B93440')))
a=m('Loose_Tyre'); [a.solid(torus((0,0,.10+k*.19),.20,.10,seg=28,sec=12),[DARKT,hexc('FFF3DC')][k%2]) for k in range(3)]
# ---- the cup
a=m('Cup_Trophy'); gold=lambda p:mix(GOLDD,hexc('FFE07A'),sst(-.4,.5,p.z*.8+p.x*.5)); a.flat(box((0,0,.07),(.24,.24,.07),.03),hexc('4A2F2A')); a.flat(box((0,-.245,.07),(.13,.008,.035),.006),GOLD)
a.solid(lathe([(.001,.14),(.17,.14),(.175,.165),(.09,.20),(.045,.26),(.042,.36),(.075,.40),(.17,.46),(.255,.58),(.285,.76),(.300,.90),(.315,.93),(.300,.945),(.275,.92),(.255,.76),(.15,.52),(.001,.47)],seg=48),gold); a.solid(ellipsoid((0,0,.31),(.070,.070,.045),seg=20,rings=12),gold)
for s in (1,-1): a.solid(tube([(s*.27,0,.84),(s*.42,0,.86),(s*.44,0,.68),(s*.33,0,.55),(s*.20,0,.51)],[.030,.034,.034,.030,.024],seg=14,sub=6,caps=3),gold)
star=[((.105 if i%2==0 else .048)*math.sin(math.pi*i/5),.72+(.105 if i%2==0 else .048)*math.cos(math.pi*i/5)) for i in range(10)]; 
for s in (-1,1): a.solid(badge([(x,z) for x,z in star],s*.262,.03),hexc('FFF6D8'))
# ---- a knot of yarn that ties a car up for a moment
a=m('Item_Wrap'); rn=random.Random(2)
for k in range(9): a.solid(torus((0,0,.45+.06*math.sin(k*2.1)),1.0,.040,rot=rx(rn.uniform(-26,26))@ry(rn.uniform(-26,26)),scale=(.86,1.30,1),seg=56,sec=8),[hexc('FF6F91'),hexc('FF9DB4')][k%2])
print('TRIS',{n:sum(len(f)-2 for f in g.f) for n,g in I.items()})
if ARG[0]=='export':
    obs=finish(I); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'GulfItems.blend')); export(os.path.join(ARG[1],'GulfItems.fbx'),obs); print('EXPORTED',len(obs))
else:
    sys.path.insert(0,os.path.join(HERE,'..','Karts')); import importlib
    def put(names,loc,sc,rot=(0,0,-28)):
        e=bpy.data.objects.new('e',None); bpy.context.scene.collection.objects.link(e); e.location=loc; e.scale=(sc,)*3; e.rotation_euler=[math.radians(r) for r in rot]
        for n,off in names: o=I[n].build(n,None,.35); o.parent=e; o.location=off
        return e
    SETS={'dates':([('Item_Date',(-.17,0,-.10)),('Item_Date',(.17,.02,-.08)),('Item_Date',(0,-.10,.14))],1.75,(12,14,0)),'karak':([('Item_Karak',(0,0,0))],1.75,(18,0,-20)),'falcon':([('Item_Falcon',(0,0,0)),('Item_WingL',(.11,-.05,.07)),('Item_WingR',(-.11,-.05,.07))],.80,(44,0,-32)),'magnet':([('Item_Magnet',(0,0,.11))],1.30,(0,24,-18)),'horn':([('Item_Horn',(0,.05,.03))],1.42,(4,0,-52)),'dust':([('Item_Dust',(0,0,0))],1.55,(8,0,0)),'pogo':([('Item_Pogo',(0,0,0))],1.42,(8,16,-20)),'bubble':([('Item_Shield',(0,0,.05))],1.55,(0,0,-22))}
    # the three old items are made by kart_model.py and props_model.py; take them from their blend files
    def old(f,n,loc,sc,rot):
        with bpy.data.libraries.load(f) as (s,d): d.objects=[x for x in s.objects if x==n]
        for o in d.objects: bpy.context.scene.collection.objects.link(o); o.parent=None; o.location=loc; o.scale=(sc,)*3; o.rotation_euler=[math.radians(r) for r in rot]; return o
    if ARG[0]=='icons':
        area((-3,-6,5),420,3,(1,.96,.9),(0,0,0)); area((4,-4,1),130,3,(.8,.9,1),(0,0,0)); area((0,5,4),260,3,(1,1,1),(0,0,0)); co=setup_preview((256,256),24,50); bpy.context.scene.render.film_transparent=True; co.data.type='ORTHO'; co.data.ortho_scale=1.32; bpy.context.scene.render.image_settings.color_mode='RGBA'; only=ARG[2].split(',') if len(ARG)>2 else None
        for k,(names,sc,rot) in SETS.items():
            if only and k not in only: continue
            e=put(names,(0,0,0),sc,rot); shoot(co,(0,-8,1.6),(0,0,0),os.path.join(ARG[1],'ItemIcon_'+k+'.png'))
            for c in list(e.children): bpy.data.objects.remove(c)
            bpy.data.objects.remove(e)
        for k,f,n,sc,rot in (('tuna',os.path.join(HERE,'..','Karts','Karts.blend'),'Item_Tuna',1.62,(14,0,-24)),('yarn',os.path.join(HERE,'..','PogoCat_Props.blend'),'Yarn',None,(10,0,-20)),('box',os.path.join(HERE,'..','Karts','Karts.blend'),'Item_Box',1.0,(22,0,-32)),('fish',os.path.join(HERE,'..','PogoCat_Props.blend'),'Fish',None,(0,0,-14))):
            if only and k not in only: continue
            o=old(f,n,(0,0,0),1,rot)
            if o is None: print('MISSING',n); continue
            r=max(v.co.length for v in o.data.vertices); s=sc or .56/r; o.scale=(s,)*3; print(n,'r',round(r,2)); shoot(co,(0,-8,1.6),(0,0,0),os.path.join(ARG[1],'ItemIcon_'+k+'.png')); bpy.data.objects.remove(o)
    else:
        x=0
        for i,(k,(names,sc,rot)) in enumerate(SETS.items()): put(names,(i%4*1.5,0,-(i//4)*1.6),sc,rot)
        for i,(n,sc) in enumerate((('Loose_Cone',1.4),('Loose_Barrel',1.4),('Loose_Tyre',1.3),('Cup_Trophy',1.1))): put([(n,(0,0,-.45))],(i*1.5,0,-3.3),sc)
        put([('Item_Spill',(0,0,0))],(6.4,0,-.4),.6,(35,0,0)); put([('Item_Wrap',(0,0,0))],(6.4,0,-2.2),.55,(15,0,-30)); put([('Item_Shard',(0,0,0))],(6.4,0,-3.3),1.5)
        area((-4,-12,10),2300,5,(1,.95,.86),(3,0,-1)); area((12,-8,3),800,5,(.75,.87,1),(3,0,-1)); co=setup_preview((1500,1010),20,50); co.data.type='ORTHO'; co.data.ortho_scale=8.6; shoot(co,(3.0,-20,4.4),(3.0,0,-1.6),ARG[1])

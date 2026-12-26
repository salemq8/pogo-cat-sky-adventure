"""Kuwait, after photographs: Kuwait Towers, water towers, Liberation Tower, Al Hamra, NBK, Al Tijaria, National Assembly, Seif Palace."""
from fkit import *
CREAM=C_('F5F0E6'); CREAMD=C_('DDD3C2'); STONE=C_('EADBC0'); DGL=C_('2E5E78'); BLUEG=C_('6FA9C8'); NIGHTG=C_('1E3E58')
SEQ=[C_(x) for x in ('1B74AC','2B9CC4','55C3D2','0F5890','2B8EA2','86CFDB','3E9C92','A9BBC8')]
conc=lambda p:mix(CREAM,CREAMD,sst(4,-1,p.z)*.5)
# ---------------------------------------------------------------- the three towers (187, 147 and 113 m)
def foot(a,r):
    turned(a,[(r+1.3,0),(r+1.3,.22),(r+.7,.22),(r+.7,.44),(r,.44)],C_('E9DFCB'),44); turned(a,[(r,.44),(r,1.35),(r+.35,1.35),(r+.35,1.6),(.6,1.75)],[DGL,C_('F7F2E8'),C_('F7F2E8'),C_('EDE4D4')],44)
    for k in range(16): t=2*math.pi*k/16; bar(a,(r*1.01*math.cos(t),r*1.01*math.sin(t),.44),(r*1.01*math.cos(t),r*1.01*math.sin(t),1.4),.12,C_('F7F2E8'))
a=new('KW_TowerA'); foot(a,3.3)
a.solid(lathe([(2.25,.4),(2.05,1.6),(1.90,4),(1.70,9),(1.50,16.6)],seg=32),conc); a.solid(lathe([(1.22,22),(1.0,26),(.90,29.2)],seg=28),CREAM); a.solid(lathe([(.74,31.8),(.52,36.5),(.28,41.5),(.05,46.5)],seg=20),CREAM)
Z,R=19.6,4.05; a.solid(ellipsoid((0,0,Z),(R*.98,)*3,seg=48,rings=32),lambda p:C_('7FA6B8') if p.z<Z else C_('B4C6CE')); sequins(a,(0,0,Z),R,-.90,.02,.40,SEQ)
turned(a,[(R*.985,Z+.18),(R+.46,Z+.30),(R+.50,Z+.62),(R+.34,Z+.66),(R*.96,Z+.72)],[C_('5D5047'),C_('4A4039'),C_('8C7B69'),C_('B8A58C')],56)
geoball(a,(0,0,Z+.05),R*.985,4,lambda m:mix(C_('173A56'),C_('3F86A8'),.25+.35*math.sin(m.x*5+m.z*9)*math.cos(m.y*7)+.3*max(0,m.z)),C_('C9D6DB'),.80,.010,.06)
turned(a,[(.55,Z+R-.05),(1.30,Z+R-.28)][::-1],CREAM,30)
Z2,R2=30.5,2.02; geoball(a,(0,0,Z2),R2,3,lambda m:mix(C_('1C6FA6'),C_('58B9D8'),.5+.45*math.sin(m.x*6+m.z*7)*math.cos(m.y*8)),C_('D9E6EA'),.84,.012); turned(a,[(R2*.99,Z2-.05),(R2+.16,Z2),(R2+.16,Z2+.16),(R2*.99,Z2+.2)],C_('EFE9DC'),40)
a=new('KW_TowerB'); foot(a,2.9); a.solid(lathe([(2.0,.4),(1.82,1.6),(1.68,4),(1.50,8.5),(1.34,14.4)],seg=30),conc); a.solid(lathe([(1.02,20.4),(.74,25),(.40,31),(.05,36.6)],seg=20),CREAM); Z,R=17.4,3.85; a.solid(ellipsoid((0,0,Z),(R,R,R),seg=44,rings=30),C_('7FA6B8')); sequins(a,(0,0,Z),R,-.92,.94,.43,SEQ,5,3,.10)
for k in range(4):
    for q in range(3): t=math.pi/2*k+.3; z=5+q*2.2; r=1.74-(z-4)*.038; face(a,[V((r*math.cos(t+s),r*math.sin(t+s),z+h)) for s,h in ((-.09,-.3),(.09,-.3),(.09,.3),(-.09,.3))],(math.cos(t),math.sin(t),0),NIGHTG)
a=new('KW_TowerC'); turned(a,[(2.2,0),(2.2,.25),(1.5,.25),(1.5,.5),(1.2,.6)],C_('E9DFCB'),30); a.solid(lathe([(1.22,.3),(1.08,3),(.92,9),(.70,16),(.40,23),(.05,28.1)],seg=24),conc)
for z in (12.5,15.5,18.5):
    r=1.0-(z*.021); turned(a,[(r,z),(r+.35,z+.05),(r+.35,z+.16),(r,z+.2)],C_('D8CDBB'),24)
    for k in range(8): t=2*math.pi*k/8; bar(a,((r+.3)*math.cos(t),(r+.3)*math.sin(t),z+.3),((r+.62)*math.cos(t),(r+.62)*math.sin(t),z+.42),.26,C_('3A4654'))
# ---------------------------------------------------------------- mushroom water tower: stripes run up the stem and out over the funnel
a=new('KW_Mushroom'); pr=[(.98,0),(.92,.5),(.86,2),(.84,5),(.88,6.8),(1.06,8.0),(1.50,9.2),(2.25,10.3),(3.2,11.2),(4.2,11.95),(4.95,12.4)]; striped(a,pr,28,lambda k:C_('1878B4') if k%2 else C_('F7F9FB'),2); turned(a,[(4.95,12.4),(5.02,12.42),(5.02,12.72),(4.8,12.86),(.3,13.25)],[C_('FFFFFF'),C_('FFFFFF'),C_('F1F4F6'),C_('E4EAEE')],56); turned(a,[(1.5,0),(1.5,.18),(.9,.3)],C_('DCD2C0'),28); turned(a,[(.32,13.2),(.32,13.7),(.05,13.85)],C_('F7F9FB'),12)
# ---------------------------------------------------------------- Liberation Tower (372 m)
a,f=new('KW_Liberation','f'); sh=lambda z:1.95-.62*min(1,z/29)**.75 if z>0 else 1.95; zs=[0,2,4,8,13,18,24,29]
a.solid(lathe([(sh(z),z) for z in zs]+[(1.3,33.5)],seg=36),lambda p:mix(C_('F1ECE2'),C_('D8D0C2'),sst(6,0,p.z)*.5))
for k in range(4):
    t=math.pi/2*k+math.pi/4; rows=[[V((sh(z)+.03)*0+0 for _ in range(3)) if False else V(((sh(z)+.03)*math.cos(t+s*.40),(sh(z)+.03)*math.sin(t+s*.40),z)) for s in (-1,-.33,.33,1)] for z in zs[1:]]; f.grid(rows,[0,1,2,3],[z/.75 for z in zs[1:]],C_('2F6B66'),'glass',V((0,0,15)))
for k in range(26):       # podium of tall fins
    t=2*math.pi*k/26; c,s=math.cos(t),math.sin(t); a.flat(cube((4.6*c,4.6*s,1.7),(.75,.15,1.7),rz(math.degrees(t))),C_('E3D3B6'))
f.loft([circ(40,4.2,0),circ(40,4.2,3.0)],.6,.75,C_('35586A'),'glass'); turned(a,[(5.3,3.2),(5.3,3.6),(1.6,3.8)],[C_('E9DCC4'),C_('D9CBB0')],40)
def ribs(r0,z0,r1,z1,n,w,col):
    for k in range(n): t=2*math.pi*k/n; c,s=math.cos(t),math.sin(t); rail(a,[(r0*c,r0*s,z0),(r1*c,r1*s,z1)],V((c,s,-1.2)).normalized(),w,.20,col,False)
turned(a,[(1.32,28.4),(2.1,29.2),(3.3,30.6),(4.15,31.5)],C_('8A6A4C'),48); ribs(1.35,28.4,4.15,31.5,20,.16,C_('F6F2EA')); f.loft([circ(48,4.15,31.5),circ(48,4.32,32.5)],.55,1.0,C_('4FA79A'),'glass',31.5); turned(a,[(4.32,32.5),(4.45,32.5),(4.45,32.72),(2.0,33.3),(1.55,33.6)],[C_('F6F2EA'),C_('F6F2EA'),C_('C9BEA9'),C_('E9E2D4')],48)
turned(a,[(1.5,33.6),(2.2,34.6),(3.35,36.1)],C_('4A5C66'),48); ribs(1.5,33.6,3.35,36.1,20,.15,C_('F6F2EA')); f.loft([circ(44,3.35,36.1),circ(44,3.42,37.0)],.5,.9,C_('2C4C5E'),'glass',36.1); turned(a,[(3.42,37.0),(3.6,37.0),(3.6,37.2),(3.0,37.25)],C_('F6F2EA'),44)
f.loft([circ(40,3.0,37.25),circ(40,3.0,38.1)],.5,.85,C_('2C4C5E'),'glass',37.25); turned(a,[(3.0,38.1),(3.2,38.1),(3.2,38.3),(2.55,38.35)],C_('F6F2EA'),44); f.loft([circ(36,2.55,38.35),circ(36,2.5,39.5)],.6,1.15,C_('F4EFE4'),'punch',38.35)
a.solid(lathe([(2.62,39.45),(2.62,39.7),(2.3,40.4),(1.6,41.0),(.9,41.3)],seg=36),C_('F1ECE2')); 
for i,z in enumerate((41.5,42.2,42.9)): turned(a,[(.6,z-.25),(1.35-.22*i,z),(1.35-.22*i,z+.16),(.6,z+.2)],C_('DDE3E8'),28)
turned(a,[(.62,41),(.60,45.2),(.44,45.2),(.42,49.4),(.27,49.4),(.24,53.4),(.10,53.4),(.05,57.4)],C_('F4F2EE'),16); [turned(a,[(.3,z),(r,z+.03),(r,z+.15),(.3,z+.18)],C_('C9D3DC'),18) for z,r in ((45.2,.78),(47.2,.60),(49.4,.58),(51.4,.42),(53.4,.38))]
# ---------------------------------------------------------------- Al Hamra (412 m): a quarter is carved away on the south, turning as it rises
a,f=new('KW_Hamra','f'); A,H,RR,B0,B1,YB=3.55,46.0,.75,-.46,.50,-.10; N=36; TOP=lambda x,y:.885+.035*(x/A+1)/2+.08*sst(.50,.72,x/A)*sst(.1,-.5,y/A)
def P(x,y,t): k=1-.05*t; return V((x*A*k,y*A*k,t*H*TOP(x*A,y*A)))
n0=lambda t:-.74+.70*sst(0,1,t)**1.05; n1=lambda t:.04+.72*sst(0,1,t)**.95; rk=RR/A; fix=[(-1+rk,-1)]+[(-1+rk+rk*math.cos(math.radians(270-90*i/5)),-1+rk+rk*math.sin(math.radians(270-90*i/5))) for i in range(1,6)]+[(-1,0)]+[(-1+rk+rk*math.cos(math.radians(180-90*i/5)),1-rk+rk*math.sin(math.radians(180-90*i/5))) for i in range(6)]+[(0,1)]+[(1-rk+rk*math.cos(math.radians(90-90*i/5)),1-rk+rk*math.sin(math.radians(90-90*i/5))) for i in range(6)]+[(1,0)]+[(1-rk+rk*math.cos(math.radians(-90*i/5)),-1+rk+rk*math.sin(math.radians(-90*i/5))) for i in range(6)]
s=[0]; 
for p,q in zip(fix,fix[1:]): s.append(s[-1]+math.hypot(p[0]-q[0],p[1]-q[1])*A)
CU,CV=.46,.62; rows=[];U=[];Vv=[]
for i in range(N+1):
    t=i/N; pts=[(n0(t),-1)]+fix+[(n1(t),-1)]; r=[P(x,y,t) for x,y in pts]; rows.append(r); U.append([(s[0]-(n0(t)-fix[0][0])*A)/CU]+[q/CU for q in s]+[(s[-1]+(fix[-1][0]-n1(t))*A)/CU]); Vv.append([p.z/CV for p in r])
f.grid(rows,U,Vv,lambda p:mix(C_('8FBAD0'),C_('A9CBDC'),p.z/H),'mirror',lambda i:V((0,0,0)))
f.grid([[P(B0+(B1-B0)*j/3,YB,i/12) for j in range(4)] for i in range(13)],[12*j/3 for j in range(4)],[[P(B0+(B1-B0)*j/3,YB,i/12).z/.72 for j in range(4)] for i in range(13)],C_('EFE0C4'),'punch',V((0,9,20)))
for e0,b in ((n0,B0),(n1,B1)):
    g=[[P(b,YB,i/N).lerp(P(e0(i/N),-1,i/N),j/6) for j in range(7)] for i in range(N+1)]; vs=[p for r in g for p in r]; fs=[(i*7+j,i*7+j+1,(i+1)*7+j+1,(i+1)*7+j) for i in range(N) for j in range(6)]; mid=g[N//2][3]; q=(g[N//2][4]-mid).cross(g[N//2+1][3]-mid); want=V((1 if e0 is n0 else -1,-.6,0)); fs=fs if q.dot(want)>0 else [x[::-1] for x in fs]; a.raw((vs,fs),lambda p:mix(C_('E3D2B2'),C_('F3E7CF'),p.z/H))
cap(a,rows[-1]+[P(B1,YB,1),P(B0,YB,1)],C_('8C97A2')); a.flat(cube((0,-.2,.35),(5.2,5.0,.35)),C_('E2D4BA')); f.box((0,1.2,1.4),(4.4,3.6,.75),.5,1.4,C_('7FA6BC'),'shop'); a.flat(cube((0,1.2,2.25),(4.6,3.8,.12)),C_('EFE5D2'))
# ---------------------------------------------------------------- NBK headquarters (300 m): a ribbed shell coming to a point
a,f=new('KW_NBK','f'); prof=catmull([V((r,z,0)) for r,z in ((.86,0),(.95,.18),(1.0,.36),(.97,.56),(.84,.74),(.62,.88),(.34,.965),(.02,1.0))],5); H=36.0; W0,D0=4.0,3.0
def Q(t,k,o=0): r,z=prof[k].x,prof[k].y; return V((math.cos(t)*(W0*r+o),(math.sin(t)*(D0*r+o) if math.sin(t)<0 else math.sin(t)*(D0*.72*r+o)),z*H+max(0,-math.cos(t))*0))
K=len(prof); f.loft([[Q(2*math.pi*j/40,k) for j in range(40)] for k in range(K)],.62,.62,C_('4C86AE'),'glass',ref=8)
for j in range(19): t=math.pi+math.pi*j/18; rail(a,[Q(t,k,.0) for k in range(K)],[V((math.cos(t),math.sin(t)*1.3,.12)).normalized() for k in range(K)],lambda q:.30*(1-.75*q),lambda q:.42*(1-.7*q),C_('EFE3CC'),False)
for j in (0,18): t=math.pi+math.pi*j/18; rail(a,[Q(t,k,.0) for k in range(K)],V((math.cos(t),.2,.1)).normalized(),lambda q:.62*(1-.8*q),.55,C_('F5ECDA'),False)
f.box((0,.6,1.0),(5.6,4.4,1.0),.6,1.0,C_('E7D8BC'),'arch'); a.flat(cube((0,.6,2.1),(5.8,4.6,.12)),C_('F2E8D4'))
# ---------------------------------------------------------------- Al Tijaria (218 m): the leaf that winds upwards
a,f=new('KW_Tijaria','f'); H=31.0; n=36; R=[]; Zt=lambda j:.80+.20*(.5+.5*math.cos(2*math.pi*j/n-.5))**1.6
for i in range(33):
    t=i/32; w=1.0-.10*t-.0*t; ang=math.radians(-20+95*t); r=[]
    for j in range(n):
        q=2*math.pi*j/n; x=3.35*math.cos(q)*(1 if math.cos(q)>0 else .82); y=2.25*math.sin(q)*(1-.25*math.cos(q)); z=t*H*Zt(j); k=w*(1-.55*sst(.86,1,t)*sst(.88,1.0,Zt(j))); m=rz(math.degrees(ang)*(z/H))@V((x*k,y*k,0)); r.append(V((m.x,m.y,z)))
    R.append(r)
f.loft(R,.55,.62,lambda p:mix(C_('2F6FA6'),C_('5AA3CC'),.5+.5*math.sin(math.atan2(p.y,p.x)-p.z*.05)),'glass',ref=3); cap(a,R[-1],C_('3A4C5E')); 
for j in (0,n//2): rail(a,[r[j] for r in R],[V((r[j].x,r[j].y,.1)).normalized() for r in R],.34,.12,C_('E4EDF3'),True)
turned(a,[(4.6,0),(4.6,.35),(3.9,.35),(3.9,1.4),(4.1,1.4),(4.1,1.65),(2,1.8)],[C_('DDD2BE'),C_('DDD2BE'),C_('4B7892'),C_('F2ECE0'),C_('F2ECE0'),C_('E3DACA')],40)
# ---------------------------------------------------------------- National Assembly: concrete draped like tent cloth
a,f=new('KW_Assembly','f'); WH=C_('F7F3EA'); WS=C_('D9D2C6'); bays=9; bw=16.2/bays
zr=lambda y:4.35+3.15*(max(0,-y)/6.6)**2.0+.10*max(0,y); sag=lambda y:1.05+.35*max(0,-y)/6.6
def cloth(y0,y1,zoff,m=12,bn=bays,bb=bw,x0=-8.1,ym=0):
    for b in range(bn):
        for th,sg in ((0,1),(-.20,-1)):
            g=[[V((x0+bb*(b+j/8),ym+y0+(y1-y0)*i/m,zoff+zr(y0+(y1-y0)*i/m)-sag(y0+(y1-y0)*i/m)*math.sin(math.pi*j/8)**.72+th)) for j in range(9)] for i in range(m+1)]; vs=[p for r in g for p in r]; fs=[(i*9+j,i*9+j+1,(i+1)*9+j+1,(i+1)*9+j) for i in range(m) for j in range(8)]; a.raw((vs,fs if sg>0 else [q[::-1] for q in fs]),WH if sg>0 else WS)
            if th==0: e0,en=g[0],g[-1]
        for e,ny in ((e0,-1),(en,1)):
            for p,q in zip(e,e[1:]): face(a,[p,q,q+V((0,0,-.2)),p+V((0,0,-.2))],(0,ny,0),WH)
cloth(-6.6,2.4,0)
for b in range(bays+1):
    x=-8.1+b*bw
    for y,top in ((-6.0,zr(-6.0)-.15),(-.6,zr(-.6)-.15)): 
        for (w0,d0,z0),(w1,d1,z1) in (((.17,.42,.2),(.13,.30,top*.55)),((.13,.30,top*.55),(.16,.75,top))): a.flat(prism4(w0,d0,w1,d1,x,y,z0,z1) if False else ([(x+sx*w,y+sy*d,z) for w,d,z in ((w0,d0,z0),(w1,d1,z1)) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),WH)
a.flat(cube((0,1.6,.12),(9.4,9.0,.12)),C_('E6DCC6')); arches(f,(-8.6,2.6,.24),(1,0,0),(0,-1,0),17.2,3.6,16,.36,1.9,.35,C_('F3EBDB'),C_('3A5F78'),k=6,style='stone',cu=.9,cv=.45,back=f)
f.box((0,6.4,2.05),(8.6,3.8,1.8),.62,1.8,C_('F3EBDB'),'arch',sides=(1,2,3)); a.flat(cube((0,6.4,3.95),(8.8,4.0,.14)),WH); face(a,[(-8.6,2.6,3.84),(8.6,2.6,3.84),(8.6,10.2,3.84),(-8.6,10.2,3.84)],(0,0,1),C_('DDD3C0'))
for k in range(8): a.flat(cube((-7.7+k*2.2,6.4,4.25),(.85,3.2,.18)),C_('E9E1D2'))
f.box((-3.6,7.2,4.75),(3.2,2.3,.9),.62,.9,C_('F3EBDB'),'punch',top=WS); cloth(-2.9,2.6,2.35,8,4,1.75,-7.1,7.2)
for g in (a,f): g.v=[p+V((0,-1.6,0)) for p in g.v]
# ---------------------------------------------------------------- Seif Palace with its clock tower
a,f=new('KW_Seif','f'); BR=C_('E2C393'); BRD=C_('C9A26C'); TILE=C_('2C78B0'); GD=C_('E9B23C')
f.box((1.6,0,2.4),(8.2,3.4,2.4),1.15,2.4,BR,'arch'); face(a,[(-6.6,-3.4,4.8),(9.8,-3.4,4.8),(9.8,3.4,4.8),(-6.6,3.4,4.8)],(0,0,1),C_('D9BE94'))
for z in (2.38,4.72): a.flat(cube((1.6,0,z),(8.32,3.52,.09)),C_('F6E7C9'))
for s0,s1,n in (((-6.6,-3.42,4.8),(9.8,-3.42,4.8),(0,-1,0)),((-6.6,3.42,4.8),(9.8,3.42,4.8),(0,1,0)),((-6.62,-3.4,4.8),(-6.62,3.4,4.8),(-1,0,0)),((9.82,-3.4,4.8),(9.82,3.4,4.8),(1,0,0))): merlons(a,s0,s1,.42,.55,.16,.22,C_('F0DCB4'),'step',n)
# tall portal
f.box((3.6,-3.2,3.1),(1.9,.9,3.1),.8,.4,BR,'brick',sides=(1,2,3),top=C_('D9BE94')); arches(f,(1.7,-4.1,0),(1,0,0),(0,-1,0),3.8,6.2,1,1.15,3.3,.7,BR,C_('24506E'),k=12,style='brick',cu=.5,cv=.2,point=.25,back=f,lip=(.28,a,TILE)); merlons(a,(1.7,-4.12,6.2),(5.5,-4.12,6.2),.40,.6,.18,.2,C_('F0DCB4'),'step'); a.flat(cube((3.6,-4.14,5.75),(1.9,.05,.18)),TILE); a.flat(cube((3.6,-3.5,1.2),(.95,.08,1.2)),C_('6B4427'))
# clock tower
tx=-8.0; 
for hw,z0,z1 in ((2.05,0,9.2),(1.72,9.2,12.6)): f.box((tx,0,(z0+z1)/2),(hw,hw,(z1-z0)/2),.55,.22,BR,'brick',top=C_('D9BE94')); a.flat(cube((tx,0,z1),(hw+.16,hw+.16,.13)),C_('F6E7C9')); a.flat(cube((tx,0,z1-.45),(hw+.05,hw+.05,.10)),TILE)
for k in range(4):
    q=Matrix.Rotation(k*math.pi/2,3,'Z'); o=V((tx,0,0)); L=lambda x,y,z:o+q@V((x,y,z)); n=q@V((0,-1,0))
    for zz in (2.6,5.6): pts=[(-.42,0),(.42,0),(.42,1.0)]+[(.42*math.cos(t),1.0+.5*math.sin(t)) for t in [math.pi*i/8 for i in range(1,8)]]+[(-.42,1.0)]; face(a,[L(x*1.25,-2.07,zz-.12+z*1.12) for x,z in pts],n,C_('F6E7C9')); face(a,[L(x,-2.09,zz+z) for x,z in pts],n,C_('24506E'))
    face(a,[L(x,-1.74,z) for x,z in ((-1.25,9.65),(1.25,9.65),(1.25,12.1),(-1.25,12.1))],n,TILE); face(a,[L(1.02*math.cos(t),-1.77,10.88+1.02*math.sin(t)) for t in [2*math.pi*i/24 for i in range(24)]],n,GD); face(a,[L(.90*math.cos(t),-1.79,10.88+.90*math.sin(t)) for t in [2*math.pi*i/24 for i in range(24)]],n,W)
    for i in range(12): t=2*math.pi*i/12; c,s=math.cos(t),math.sin(t); face(a,[L(x,-1.81,10.88+z) for x,z in ((.68*c-.04*s,.68*s+.04*c),(.82*c-.04*s,.82*s+.04*c),(.82*c+.04*s,.82*s-.04*c),(.68*c+.04*s,.68*s-.04*c))],n,NIGHTG)
    for t,l,w in ((math.radians(62),.66,.05),(math.radians(158),.46,.07)): c,s=math.cos(t),math.sin(t); face(a,[L(x,-1.82,10.88+z) for x,z in ((-w*s,w*c),(l*c-w*s*.4,l*s+w*c*.4),(l*c+w*s*.4,l*s-w*c*.4),(w*s,-w*c))],n,NIGHTG)
    arches(f,L(-1.42,-1.42,12.73),q@V((1,0,0)),n,2.84,2.5,2,.48,1.2,.3,BR,C_('24506E'),k=8,style='brick',cu=.5,cv=.2,point=.2,back=f)
a.flat(cube((tx,0,15.3),(1.62,1.62,.12)),C_('F6E7C9')); merlons_=[merlons(a,V((tx,0,15.4))+Matrix.Rotation(k*math.pi/2,3,'Z')@V((-1.5,-1.5,0)),V((tx,0,15.4))+Matrix.Rotation(k*math.pi/2,3,'Z')@V((1.5,-1.5,0)),.32,.4,.12,.18,C_('F0DCB4'),'step',Matrix.Rotation(k*math.pi/2,3,'Z')@V((0,-1,0))) for k in range(4)]
turned(a,[(1.12,15.4),(1.12,16.1)],TILE,24,(tx,0)); dome(a,(tx,0,16.1),1.18,GD,1.25,24,.18,9,GD)

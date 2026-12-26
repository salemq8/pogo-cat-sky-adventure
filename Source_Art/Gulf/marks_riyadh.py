"""Riyadh, after photographs: Kingdom Centre, Al Faisaliah, Masmak, Diriyah houses, the PIF tower and its neighbours, TV tower, water tower."""
from fkit import *
WHT=C_('EEF3F7'); STN=C_('E6DFD2'); MUD=C_('D9A66C'); MUDD=C_('B98046'); MUDL=C_('EBC48F'); WDD=C_('4B2E1C'); WDN=C_('7A4E2E')
# ---------------------------------------------------------------- Kingdom Centre (302 m): mirror glass, sharp sides, the inverted arch
a,f=new('RY_Kingdom','f'); H=45.0; ZA=30.2; ax=lambda z:6.05-.018*z; by=lambda z:2.75-.018*z; yl=lambda x,z:by(z)*(1-(abs(x)/ax(z))**2.0)
xi=lambda z:min(.88*ax(z),.88*ax(H)*((z-ZA)/(H-1.2-ZA))**.46) if z>ZA else 0
zs=[ZA*i/22 for i in range(23)]+[ZA+(H-ZA)*(i/26)**1.5 for i in range(1,27)]; CU,CV=.55,.86; mir=lambda p:mix(C_('7FB0CC'),C_('A8D0E4'),p.z/H)
for s in (1,-1):
    for y in (-1,1):
        rows=[];U=[]
        for z in zs: x0,x1=xi(z),ax(z); r=[V((s*(x0+(x1-x0)*j/10),0,z)) for j in range(11)]; r=[V((p.x,y*yl(p.x,z),z)) for p in r]; rows.append(r); U.append([p.x/CU for p in r])
        f.grid(rows,U,[z/CV for z in zs],mir,'mirror',V((0,-y*40,20)))
    up_=[z for z in zs if z>=ZA]                                                         # lining of the opening
    L=[[V((s*xi(z),yl(xi(z),z)*k,z)) for k in (-1,-.33,.33,1)] for z in up_]; vs=[p for r in L for p in r]; fs=[(i*4+j,i*4+j+1,i*4+j+5,i*4+j+4) for i in range(len(L)-1) for j in range(3)]; m=len(L)//2; q=(L[m][2]-L[m][1]).cross(L[m+1][1]-L[m][1]); fs=fs if q.x*s<0 else [x[::-1] for x in fs]; a.raw((vs,fs),C_('E4EEF4'))
    for y in (-1,1): rail(a,[V((s*(xi(z)+.04),y*yl(xi(z),z),z)) for z in up_],V((0,y,0)),.42,.10,WHT)
    rail(a,[V((s*(ax(z)-.05),0,z)) for z in zs[::3]+[H]],V((s,0,0)),.26,.12,WHT)
    cap(a,[V((s*x,y*yl(x,H),H)) for x,y in [(xi(H)+(ax(H)-xi(H))*j/6,-1) for j in range(7)]+[(ax(H)-(ax(H)-xi(H))*j/6,1) for j in range(1,7)]],C_('C9D8E2'))
n=20; XE=xi(H)*1.03; X=[-XE+2*XE*i/n for i in range(n+1)]; low=lambda x:H-.62-.95*(abs(x)/XE)**2.4; sw=lambda x:yl(x,H)*.96                # sky bridge, its sides follow the curve of the tower
for i in range(n):
    x0,x1=X[i],X[i+1]; w0,w1=sw(x0),sw(x1)
    for y in (-1,1): f.face([(x0,y*w0,low(x0)),(x1,y*w1,low(x1)),(x1,y*w1,H),(x0,y*w0,H)],(0,y,0),C_('7FB0CC'),'glass',.42,.38,(0,0,H))
    face(a,[(x0,-w0,low(x0)),(x1,-w1,low(x1)),(x1,w1,low(x1)),(x0,w0,low(x0))],(0,0,-1),C_('DCE7EE')); face(a,[(x0,-w0,H),(x1,-w1,H),(x1,w1,H),(x0,w0,H)],(0,0,1),C_('C9D8E2'))
for y in (-1,1): rail(a,[V((x,y*sw(x),low(x))) for x in X],V((0,y,0)),.20,.07,WHT); rail(a,[V((x,y*sw(x),H-.08)) for x in X],V((0,y,0)),.20,.07,WHT)
f.box((0,0,1.5),(9.4,5.4,1.5),1.25,3.0,STN,'arch'); a.flat(cube((0,0,3.1),(9.6,5.6,.14)),C_('F5EAD4')); a.flat(cube((0,-5.6,1.7),(2.2,.7,1.7)),C_('F0E3CA')); f.face([(-1.7,-6.33,.1),(1.7,-6.33,.1),(1.7,-6.33,3.0),(-1.7,-6.33,3.0)],(0,-1,0),C_('F0EADF'),'shop',1.133,2.9,(0,-6.33,.1))
# ---------------------------------------------------------------- Al Faisaliah (267 m)
a,f=new('RY_Faisaliah','f'); H=43.2; hw=lambda z:.06+4.75*max(0,1-(z/H)**1.80); ST_=C_('D9DEE2'); CR=lambda sx,sy,z,k=1.0:V((sx*hw(z)*k,sy*hw(z)*k,z)); zz=[H*i/22 for i in range(23)]
for sx,sy in ((1,1),(1,-1),(-1,1),(-1,-1)): pts=[CR(sx,sy,z) for z in zz]; rail(a,pts,V((sx,sy,0)).normalized(),lambda q:.62*(1-.72*q),lambda q:.34*(1-.6*q),ST_,False); rail(a,pts,V((-sx,-sy,0)).normalized(),lambda q:.62*(1-.72*q),lambda q:.34*(1-.6*q),ST_,False)
secs=[(0,8.6),(10.4,18.2),(20.0,26.2)]; TB=28.6
for z0,z1 in secs+[(8.6,10.4),(18.2,20.0),(26.2,27.2)]:
    brace=(z0,z1) not in secs; k=.90 if brace else .985; f.loft([[CR(*q,z0+(z1-z0)*i/4,k) for q in ((-1,-1),(1,-1),(1,1),(-1,1))] for i in range(5)],.8,.52,C_('27384A') if brace else C_('4C6A80'),'glass' if brace else 'louvre')
    if brace or True:
        for zc in (z0,z1): p=[CR(*q,zc,1.0) for q in ((-1,-1),(1,-1),(1,1),(-1,1))]; [bar(a,p[i],p[(i+1)%4],.24,ST_,.30) for i in range(4)]
    if brace and z1<27:
        for i,(q0,q1) in enumerate((((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1)))): A,B=CR(*q0,z0),CR(*q1,z0); C,D=CR(*q0,z1),CR(*q1,z1); m=(C+D)/2; [bar(a,p,q,.26,ST_) for p,q in ((A,m),(B,m))]
f.loft([[CR(*q,z,.97) for q in ((-1,-1),(1,-1),(1,1),(-1,1))] for z in (27.2,TB)],1.0,.7,C_('CDBFA6'),'stone'); face(a,[CR(*q,TB,.97) for q in ((-1,-1),(1,-1),(1,1),(-1,1))],(0,0,1),C_('BCAF98'))
for i in range(4): q=Matrix.Rotation(i*math.pi/2,3,'Z'); p0,p1=q@V((-hw(TB),-hw(TB),TB+.55)),q@V((hw(TB),-hw(TB),TB+.55)); bar(a,p0,p1,.08,ST_)
ZB=31.6; RB_=2.28; geoball(a,(0,0,ZB),RB_,3,lambda m:mix(C_('E9A92C'),C_('FFD873'),.5+.5*math.sin(m.x*9+m.y*7)*math.cos(m.z*8)) if m.z<.18 else mix(C_('27405A'),C_('5E86A0'),.5+.5*math.sin(m.x*7)*math.cos(m.y*8)),C_('8A6A2C'),.88,.012); turned(a,[(1.5,TB),(1.7,TB+.9)],C_('4A5A68'),24)
for i,z in enumerate((34.3,35.5,36.7,37.9,39.0)):
    h=hw(z); a.flat(cube((0,0,z),(h*.99,h*.16+.05,.07)),ST_); a.flat(cube((0,0,z),(h*.16+.05,h*.99,.07)),ST_); a.flat(cube((0,0,z+.10),(h*.62,h*.62,.05)),C_('8D9AA6')); p=[CR(*q,z) for q in ((-1,-1),(1,-1),(1,1),(-1,1))]; [bar(a,p[j],p[(j+1)%4],.10,ST_) for j in range(4)]
a.solid(cyl((0,0,33.6),(0,0,41),.30,.10,10),C_('8D9AA6')); f.loft([[CR(*q,z,.95) for q in ((-1,-1),(1,-1),(1,1),(-1,1))] for z in (39.6,40.8,42.0,H-.1)],.5,.4,C_('8FA9B8'),'glass'); a.solid(cyl((0,0,H-.3),(0,0,48.4),.13,.02,8),C_('B9C4CE'))
f.box((0,1.2,1.2),(8.6,6.4,1.2),1.3,2.4,STN,'arch'); a.flat(cube((0,1.2,2.48),(8.8,6.6,.12)),C_('F5EAD4'))
# ---------------------------------------------------------------- Masmak: thick mud walls, four round towers
def mudbox(f,c,h,taper=.05,top=True,rot=0):
    c=V(c); R=rz(rot); q=lambda k,z:[c+R@V((x*(h[0]+k),y*(h[1]+k),z)) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]; t=h[2]*2*taper; f.loft([q(t,-h[2]),q(t*.45,-h[2]*.1),q(0,h[2])],1,1,MUD,'mud')
    if top: f.face(q(0,h[2]),(0,0,1),mix(MUD,MUDL,.4),'mud')
def tri(a,c,u,n,s): c,u,n=V(c),V(u).normalized(),V(n); Z=V((0,0,1)); face(a,[c-u*s*.55,c+u*s*.55,c+Z*s],n,WDD)
a,f=new('RY_Fort','f')
for c,h in (((0,-6,2.6),(7,.65,2.6)),((0,6,2.6),(7,.65,2.6)),((-7,0,2.6),(.65,6,2.6)),((7,0,2.6),(.65,6,2.6))): mudbox(f,c,h,.045)
for y,ny in ((-6.65,-1),(-5.35,1),(6.65,1),(5.35,-1)): merlons(a,(-5.4,y-.14*ny,5.2),(5.4,y-.14*ny,5.2),.62,.74,.30,.30,MUDL,'round',(0,ny,0)) if abs(y)>6 else None
for x,nx in ((-7.65,-1),(7.65,1)): merlons(a,(x-.14*nx,-4.4,5.2),(x-.14*nx,4.4,5.2),.62,.74,.30,.30,MUDL,'round',(nx,0,0))
for x in (-7,7):
    for y in (-6,6):
        pr=[(2.55,0),(2.36,1.5),(2.14,3.6),(1.92,5.8),(1.74,7.9)]; f.loft([circ(30,r,z,0,(x,y)) for r,z in pr],1,1,MUD,'mud'); turned(a,[(1.74,7.9),(1.40,7.9),(1.36,7.5),(.05,7.5)],[MUDL,MUDD,MUDD],30,(x,y))
        for k in range(11): t=2*math.pi*k/11; c,s=math.cos(t),math.sin(t); merlons(a,V((x+1.60*c,y+1.60*s,7.9))-V((-s,c,0))*.29,V((x+1.60*c,y+1.60*s,7.9))+V((-s,c,0))*.29,.54,.74,.28,.3,MUDL,'round',(c,s,0))
        for z,r,m in ((3.1,2.215,12),(5.0,2.02,12),(6.7,1.86,12)):
            for k in range(m): t=2*math.pi*(k+.5*(z>4 and z<6))/m; c,s=math.cos(t),math.sin(t); tri(a,(x+r*c,y+r*s,z),(-s,c,0),(c,s,0),.42)
for z in (2.7,4.15):
    for k in range(12):
        x=-4.95+k*.9; 
        if abs(x)<1.7 and z<4: continue
        tri(a,(x,-6.98+z*.052,z),(1,0,0),(0,-1,0),.40); tri(a,(x,6.98-z*.052,z),(1,0,0),(0,1,0),.40)
    for k in range(9): y=-3.6+k*.9; tri(a,(7.98-z*.052,y,z),(0,1,0),(1,0,0),.40); tri(a,(-7.98+z*.052,y,z),(0,1,0),(-1,0,0),.40)
mudbox(f,(0,-6.4,2.9),(1.95,.75,2.9),.035); merlons(a,(-1.9,-7.05,5.8),(1.9,-7.05,5.8),.60,.72,.28,.24,MUDL,'round'); a.flat(cube((0,-7.32,1.55),(1.12,.10,1.55)),WDN); [a.flat(cube((x,-7.44,1.55),(.055,.05,1.5)),WDD) for x in (-1.0,-.5,0,.5,1.0)]; [a.flat(cube((0,-7.45,z),(1.08,.05,.07)),WDD) for z in (.5,1.3,2.1,2.9)]; a.flat(cube((.34,-7.48,.85),(.30,.05,.55)),C_('5C3820')); a.flat(cube((0,-7.32,3.25),(1.45,.14,.14)),WDD)
[a.solid(ellipsoid((x,-7.50,z),(.05,.04,.05),seg=6,rings=4),C_('C9A24A')) for x in (-.75,-.25,.75) for z in (.9,1.7,2.5)]
mudbox(f,(1.8,1.6,3.5),(3.6,3.0,3.5),.03); mudbox(f,(-3.0,2.2,2.9),(2.2,2.6,2.9),.03); mudbox(f,(3.4,2.4,5.0),(1.5,1.5,5.0),.03)
merlons(a,(-1.7,-1.35,7),(5.3,-1.35,7),.55,.62,.26,.28,MUDL,'round'); merlons(a,(1.95,.95,10),(4.85,.95,10),.48,.6,.24,.22,MUDL,'round'); merlons(a,(1.95,3.85,10),(4.85,3.85,10),.48,.6,.24,.22,MUDL,'round',(0,1,0)); merlons(a,(1.92,1.0,10),(1.92,3.8,10),.48,.6,.24,.22,MUDL,'round',(-1,0,0)); merlons(a,(4.88,1.0,10),(4.88,3.8,10),.48,.6,.24,.22,MUDL,'round',(1,0,0)); [tri(a,(2.5+k*.6,.86,8.6),(1,0,0),(0,-1,0),.36) for k in range(4)]; [tri(a,(-.9+k*.75,-1.47,5.8),(1,0,0),(0,-1,0),.38) for k in range(8)]
# ---------------------------------------------------------------- mud houses of Diriyah and the old town
def najd(name,parts,door,seed):
    a,f=new(name,'f'); rn=random.Random(seed)
    for (x,y,hx,hy,h) in parts:
        mudbox(f,(x,y,h/2),(hx,hy,h/2),.03)
        for s0,s1,n in (((x-hx,y-hy,h),(x+hx,y-hy,h),(0,-1,0)),((x-hx,y+hy,h),(x+hx,y+hy,h),(0,1,0)),((x-hx,y-hy,h),(x-hx,y+hy,h),(-1,0,0)),((x+hx,y-hy,h),(x+hx,y+hy,h),(1,0,0))): nn=V(n); merlons(a,V(s0)-nn*.10,V(s1)-nn*.10,.46,.52,.18,.40,C_('F6E3C2'),'step',n)
        fl=max(1,int(h/2.6))
        for q in range(4):
            u=(1,0,0) if q%2==0 else (0,1,0); n=[(0,-1,0),(1,0,0),(0,1,0),(-1,0,0)][q]; w=hx if q%2==0 else hy; d=hy if q%2==0 else hx; c=V((x,y,0))
            for i in range(fl):
                z0=(i+.62)*h/fl; m=int(2*w/.62)
                for k in range(m): xx=-w+(k+.5)*2*w/m; e=.06*h*(1-z0/h)*.5+.03; [tri(a,c+V(u)*xx+V(n)*(d+e)+V((0,0,z0+dz)),u,n,.26) for dz in ((0,.42) if k%3 else (0,))]
                if i>0 or fl==1:
                    for k in range(max(1,int(w/1.1))): xx=-w+(k+.5)*2*w/max(1,int(w/1.1)); p=c+V(u)*xx+V(n)*(d+.06*h*.4+.04)+V((0,0,i*h/fl+.35 if i else .5)); face(a,[p-V(u)*.26,p+V(u)*.26,p+V(u)*.26+V((0,0,.8)),p-V(u)*.26+V((0,0,.8))],n,WDN); face(a,[p+V(n)*.02-V(u)*.03,p+V(n)*.02+V(u)*.03,p+V(n)*.02+V(u)*.03+V((0,0,.8)),p+V(n)*.02-V(u)*.03+V((0,0,.8))],n,WDD)
    x,y=door; a.flat(cube((x,y-.16,.95),(.62,.10,.95)),WDN); cols=[C_('C2453A'),C_('E0A53A'),C_('3E7F6E')]; [a.flat(cube((x+dx,y-.28,z),(.16,.03,.16),ry(45)),cols[(i+j)%3]) for i,z in enumerate((.45,.95,1.45)) for j,dx in enumerate((-.32,0,.32))]; a.flat(cube((x,y-.20,1.98),(.78,.14,.08)),WDD); [a.solid(cyl((x_,y_+.1,z_),(x_,y_-.55,z_),.07,.07,6),WDN) for x_,y_,z_ in [(px-phx+.5+k*.9,py-phy,ph-.45) for px,py,phx,phy,ph in parts[:1] for k in range(int((2*phx-.6)/.9))]]
najd('RY_MudA',[(0,0,3.6,2.8,5.2),(1.4,.6,1.6,1.7,8.0)],(-1.6,-2.95),1); najd('RY_MudB',[(-1.0,0,2.6,2.6,4.2),(2.4,.3,1.7,2.2,6.4)],(-1.0,-2.72),2)
# ---------------------------------------------------------------- KAFD
def crystal(a,f,rings,col,cu=.55,cv=.62,edge=.10,ec=WHT,style='mirror',capc=C_('5E7284')):
    """Facets between outlines that are turned half a side against each other."""
    for i,(r0,r1) in enumerate(zip(rings,rings[1:])):
        n=len(r0)
        for j in range(n):
            A,B,C,D=r0[j],r0[(j+1)%n],r1[j],r1[(j+1)%n]
            for k,t in enumerate(((A,B,C),(B,D,C)) if i%2==0 else ((A,B,D),(A,D,C))): m=(t[0]+t[1]+t[2])/3; q=(t[1]-t[0]).cross(t[2]-t[0]).normalized(); q=q if q.dot(V((m.x,m.y,0)))>0 else -q; f.face(t,q,mix(col,W if (i+j+k)%3==0 else (0,0,0),[.10,.06,.16][(i*2+j+k)%3]),style,cu,cv)
            if edge: (bar(a,B,C,edge,ec) if i%2==0 else bar(a,A,D,edge,ec)); bar(a,A,C,edge,ec); 
        if edge: [bar(a,r1[j],r1[(j+1)%n],edge,ec) for j in range(n)]
    cap(a,rings[-1],capc)
hexa=lambda rx_,ry_,z,rot=0,dx=0,dy=0:[V((dx+rx_*math.cos(math.radians(60*k+rot)),dy+ry_*math.sin(math.radians(60*k+rot)),z)) for k in range(6)]
a,f=new('RY_PIF','f'); BL=C_('4A6C86')
crystal(a,f,[hexa(4.3,3.9,4.5,0),hexa(4.55,4.15,17,8),hexa(4.35,3.95,30,0),hexa(3.95,3.6,42,8),hexa(3.0,2.7,52,0)],BL,.5,.62,.13); 
for s,dz in ((1,5.4),(-1,2.4)):                                                            # two leaves of the crown
    b=[V((s*x,y,52)) for x,y in ((.10,-2.34),(1.5,-2.34),(3.0,0),(1.5,2.34),(.10,2.34))]; t=[V((s*x,y,52+dz-e)) for x,y,e in ((.18,-1.75,0),(1.1,-1.65,.7),(2.0,0,1.6),(1.1,1.65,.7),(.18,1.75,0))]
    for j in range(5): q=[b[j],b[(j+1)%5],t[(j+1)%5],t[j]]; m=sum(q,V())/4; n=(q[1]-q[0]).cross(q[2]-q[0]); n=n if n.dot(m-V((s*1.3,0,m.z)))>0 else -n; f.face(q,n,mix(BL,W,.07*j),'mirror',.5,.62); bar(a,b[j],t[j],.12,WHT); bar(a,t[j],t[(j+1)%5],.12,WHT)
    cap(a,t,C_('5E7284'))
rn=random.Random(4)                                                                          # folded podium, big white triangles
P0=[V((x,y,0)) for x,y in ((-7,-6),(0,-6.6),(7,-6),(7.6,0),(7,6),(0,6.6),(-7,6),(-7.6,0))]; P1=[V((p.x*.90+rn.uniform(-.2,.2),p.y*.90,5.2+rn.uniform(-.7,.9))) for p in P0]
for j in range(8):
    A,B,C,D=P0[j],P0[(j+1)%8],P1[j],P1[(j+1)%8]; m=(A+B+C+D)/4*1.07; m.z=2.7
    for t,c in (((A,B,m),C_('9FB4C2')),((B,D,m),C_('F1F5F8')),((D,C,m),C_('7F97A8')),((C,A,m),C_('DDE6EC'))): q=(t[1]-t[0]).cross(t[2]-t[0]); mm=(t[0]+t[1]+t[2])/3; f.face(t,q if q.dot(V((mm.x,mm.y,.1)))>0 else -q,c,'mirror' if c!=C_('F1F5F8') else 'stone',.8,.8)
cap(a,P1,C_('B9C6CF'))
a,f=new('RY_KafdA','f'); f.box((0,0,13),(2.6,2.2,13),1.1,1.1,C_('F2F5F6'),'perf',top=C_('9AA8B2')); f.box((0,0,27),(2.6,2.2,1.0),.6,1.0,C_('4C7C9C'),'glass',top=C_('9AA8B2')); a.flat(cube((0,0,28.1),(2.7,2.3,.10)),WHT); f.face([(-2.62,-2.24,8),(2.62,-2.24,14),(2.62,-2.24,26),(-2.62,-2.24,26)],(0,-1,0),C_('4C7C9C'),'mirror',.55,.62); f.box((0,0,.9),(4,3.4,.9),1.1,1.8,C_('C9D3DA'),'shop',top=C_('B5C1C9'))
a,f=new('RY_KafdB','f'); sq=lambda w,d,z,sl=0,dx=0:[V((dx+x*w,y*d,z+(sl*x))) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]; f.loft([sq(3.1,2.4,0),sq(2.8,2.6,12,0,.2),sq(2.5,2.2,24,2.4,.5)],.55,.62,C_('5B93B2'),'mirror'); cap(a,sq(2.5,2.2,24,2.4,.5),C_('6A7C8A')); r=[sq(3.1,2.4,0),sq(2.8,2.6,12,0,.2),sq(2.5,2.2,24,2.4,.5)]
[bar(a,r[i][j],r[i+1][j],.14,WHT) for i in range(2) for j in range(4)]; [bar(a,r[2][j],r[2][(j+1)%4],.14,WHT) for j in range(4)]; f.box((0,0,.8),(4.2,3.4,.8),1.1,1.6,C_('C9D3DA'),'shop',top=C_('B5C1C9'))
a,f=new('RY_KafdC','f'); crystal(a,f,[hexa(3.0,2.6,0,30),hexa(3.4,2.9,9,60),hexa(3.0,2.6,18,30),hexa(1.9,1.7,25,60)],C_('6FAAC4'),.55,.62,.12)
# ---------------------------------------------------------------- Riyadh TV tower (176 m)
a,f=new('RY_TV','f'); BG=C_('DCCBAE'); BGD=C_('A98E6A'); f.loft([circ(8,2.05,0,math.pi/8),circ(8,1.62,5,math.pi/8),circ(8,1.45,19.4,math.pi/8)],.42,.42,BG,'stone')
for k in range(8): t=math.pi/8+k*math.pi/4; c,s=math.cos(t),math.sin(t); rail(a,[(r*c,r*s,z) for r,z in ((2.05,0),(1.62,5),(1.45,19.4))],V((c,s,0)),.34,.18,C_('EFE2C9'),False)
def octo(p,cols): turned_=[turned(a,[p[i],p[i+1]],cols[i],8) for i in range(len(p)-1)]
octo([(1.5,18.6),(2.75,19.4),(2.75,20.0),(1.4,20.05)],[BGD,C_('EFE2C9'),C_('EFE2C9'),BG]); octo([(1.30,20),(1.30,23.0)],[BG]); [bar(a,(1.42*math.cos(math.pi/4*k),1.42*math.sin(math.pi/4*k),20),(1.55*math.cos(math.pi/4*k),1.55*math.sin(math.pi/4*k),23.2),.42,BGD) for k in range(8)]
def gem(rs,cols,cu=1):
    R=[circ(12,r,z,(i%2)*math.pi/12) for i,(r,z) in enumerate(rs)]
    for i,(p,q) in enumerate(zip(R,R[1:])):
        for j in range(12):
            t2=((p[j],p[(j+1)%12],q[j]),(p[(j+1)%12],q[(j+1)%12],q[j])) if i%2==0 else ((p[j],p[(j+1)%12],q[(j+1)%12]),(p[j],q[(j+1)%12],q[j]))
            for k,t in enumerate(t2): m=(t[0]+t[1]+t[2])/3; n=(t[1]-t[0]).cross(t[2]-t[0]); n=n if n.dot(m-V((0,0,24.8)))>0 else -n; face(a,t,n,mix(cols[i][k],W,.10*((i+j)%3)))
        [bar(a,p[j],q[j],.07,C_('C9B791')) for j in range(12)]; [bar(a,q[j],q[(j+1)%12],.07,C_('C9B791')) for j in range(12)]
gem([(1.5,22.6),(2.7,23.8),(3.75,25.1),(3.55,26.0),(2.5,27.2)],[(C_('8E7B60'),C_('5B5648')),(C_('6E6654'),C_('2B3A48')),(C_('22303E'),C_('38526A')),(C_('2C4258'),C_('4B6F8C'))]); turned(a,[(2.5,27.2),(1.9,27.3),(1.7,27.9),(.4,28.0)],[BG,BGD,BG],12); [bar(a,(1.8*math.cos(math.pi/4*k),1.8*math.sin(math.pi/4*k),27.2),(1.45*math.cos(math.pi/4*k),1.45*math.sin(math.pi/4*k),28.6),.38,C_('EFE2C9')) for k in range(8)]
RD=C_('B4232E'); turned(a,[(.55,28),(.52,29.4),(.44,29.4),(.42,31.6),(.40,34.0),(.36,34.0),(.32,36.4),(.28,38.8),(.05,38.9)],[C_('EFE2C9'),W,W,RD,W,W,RD,RD],14); f.box((0,0,1.1),(5.6,4.6,1.1),1.0,2.2,STN,'arch',top=C_('D9C9AB')); a.flat(cube((0,0,2.3),(5.8,4.8,.12)),C_('F5EAD4'))
# ---------------------------------------------------------------- Riyadh water tower
a=new('RY_Water'); pr=[(1.55,0),(1.35,.6),(1.22,3),(1.20,7),(1.30,9.4),(1.75,11.2),(2.7,12.8),(3.9,14.0),(4.9,14.8)]; striped(a,pr,28,lambda k:C_('2F8F98') if k%2 else C_('F1E4C8'),2); turned(a,[(4.9,14.8),(5.05,14.85),(5.05,15.35),(4.8,15.4),(.6,16.7),(.6,17.3),(.05,17.8)],[C_('F7EFDD'),C_('F7EFDD'),C_('D9C8A6'),C_('E6D8BB'),C_('F7EFDD'),C_('2F8F98')],56); turned(a,[(2.6,0),(2.6,.25),(1.5,.35)],C_('DCCBAE'),28)

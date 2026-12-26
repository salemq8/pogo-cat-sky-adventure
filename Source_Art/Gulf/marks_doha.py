"""Doha, after photographs: Burj Doha, Tornado, Katara Towers, Museum of Islamic Art, National Museum, Pearl monument, Fanar, Aspire, West Bay towers."""
from fkit import *
LIME=C_('F1E3C8'); LIMED=C_('D9C6A3'); IV=C_('F4EBDA'); STL=C_('D5DEE6')
# ---------------------------------------------------------------- Burj Doha (238 m): a cylinder in a metal veil
a,f=new('DO_Burj','f'); prof=[(3.42,0),(3.46,4),(3.46,9),(3.42,14),(3.34,19),(3.20,23),(2.96,26),(2.58,28.6),(2.08,30.7),(1.50,32.3),(.92,33.4),(.42,34.1)]; pr=catmull([V((r,z,0)) for r,z in prof],3); f.loft([circ(52,p.x,p.y) for p in pr],.60,.60,lambda p:mix(C_('B9C2CC'),C_('DCE3E9'),p.z/34),'mash',ref=6); a.solid(lathe([(.62,33.7),(.46,34.4),(.22,35.4),(.12,37.5),(.03,41.5)],seg=14),STL); a.solid(ellipsoid((0,0,35.6),(.30,.30,.24),seg=12,rings=8),STL)
turned(a,[(6.2,0),(6.2,.3),(5.2,.3),(5.2,.55),(3.4,.6)],[C_('D8CBB4'),C_('D8CBB4'),C_('E6DAC4'),C_('E6DAC4'),C_('E6DAC4')],44); f.loft([circ(40,4.3,.5),circ(40,3.5,2.4)],.6,.7,C_('5C8AA6'),'glass')
for k in range(20): t=2*math.pi*k/20; bar(a,(4.36*math.cos(t),4.36*math.sin(t),.5),(3.54*math.cos(t),3.54*math.sin(t),2.5),.10,STL)
# ---------------------------------------------------------------- Tornado Tower (195 m)
a,f=new('DO_Tornado','f'); H=32.0; tr=lambda z:2.72+1.72*((z-24.3)/24.3)**2 if z<24.3 else 2.72+.52*((z-24.3)/7.7)**1.6; f.loft([circ(48,tr(H*i/26),H*i/26) for i in range(27)],.56,.62,lambda p:mix(C_('3F7FB4'),C_('6FB2D6'),p.z/H),'glass',ref=0)
for s in (1,-1):
    for k in range(14):
        pts=[]; ups=[]
        for i in range(29): z=H*i/28; t=2*math.pi*k/14+s*z*.052; pts.append((tr(z)*math.cos(t),tr(z)*math.sin(t),z)); ups.append(V((math.cos(t),math.sin(t),0)))
        rail(a,pts,ups,.17,.11,C_('F2F6F9'),False)
turned(a,[(3.24,31.8),(3.42,31.8),(3.42,32.5),(3.0,32.5),(3.0,31.6),(.1,31.7)],[STL,C_('F2F6F9'),C_('F2F6F9'),STL,C_('7C8C9A')],48); turned(a,[(5.6,0),(5.6,.3),(4.4,.35)],C_('DCD1BE'),44); f.loft([circ(40,5.0,.3),circ(40,4.8,1.5)],.6,1.2,C_('4C7C9C'),'shop'); turned(a,[(4.8,1.5),(5.2,1.5),(5.2,1.75),(4.1,1.85)],C_('F2F6F9'),44)
# ---------------------------------------------------------------- Katara Towers, Lusail: their own file
import marks_katara
# ---------------------------------------------------------------- Museum of Islamic Art: blocks turning on each other
a,f=new('DO_Museum','f'); cr=lambda p:mix(C_('E9D8BA'),C_('F5E9D2'),sst(0,13,p.z)); WD=C_('2D3A48')
def blk(c,h,rot=0,top=C_('E6D5B6')): f.box(c,h,.8,.42,cr,'stone',rot); cap(a,[V((c[0],c[1],c[2]+h[2]))+rz(rot)@V((x*h[0],y*h[1],0)) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))],top)
a.flat(cube((0,-.4,.15),(13.6,7.8,.15)),C_('C9B691')); a.flat(cube((0,-.4,.02),(13.9,8.1,.10)),C_('3E3A3A'))
for c,h,r in (((0,.3,2.5),(5.7,5.1,2.5),0),((0,.3,3.2),(4.85,4.85,3.2),45),((0,.3,4.1),(4.45,4.1,4.1),0),((0,.3,4.75),(3.75,3.75,4.75),45),((0,.3,5.35),(3.15,3.05,5.35),0)): blk(c,h,r)
# front block with the great arch
arches(f,(-2.35,-7.3,.3),(1,0,0),(0,-1,0),4.7,6.7,1,1.18,2.4,.55,cr,C_('24384A'),k=14,style='stone',cu=.8,cv=.42,back=f,lip=(.17,a,C_('8E8270'))); f.box((0,-4.7,3.65),(2.35,2.6,3.35),.8,.42,cr,'stone',sides=(1,2,3)); face(a,[(-2.35,-7.3,7),(2.35,-7.3,7),(2.35,-2.1,7),(-2.35,-2.1,7)],(0,0,1),C_('E6D5B6'))
for x in (-.55,.55): pts=[(x-.34,5.0),(x+.34,5.0),(x+.34,5.75),(x,6.15),(x-.34,5.75)]; face(a,[(p,-7.33,z) for p,z in pts],(0,-1,0),WD); a.flat(cube((x,-7.34,4.94),(.44,.06,.06)),C_('CDB994'))
a.flat(cube((0,-8.1,2.55),(2.0,.9,.07)),C_('5D6670')); [a.flat(cube((x,-8.8,1.4),(.09,.09,1.15)),C_('5D6670')) for x in (-1.75,1.75)]
# top cube and its eyes
tz=10.7; f.box((0,.3,tz+2.0),(2.15,2.15,2.0),.8,.42,cr,'stone'); cap(a,[(-2.15,-1.85,tz+4),(2.15,-1.85,tz+4),(2.15,2.45,tz+4),(-2.15,2.45,tz+4)],C_('F2E6CE'))
for k in range(4):
    q=Matrix.Rotation(k*math.pi/2,3,'Z'); L=lambda x,y,z:V((0,.3,0))+q@V((x,y,z)); n=q@V((0,-1,0)); base=tz+.55; arc=[(1.35*math.cos(t),.78*math.sin(t)) for t in [math.pi*i/14 for i in range(15)]]; face(a,[L(x,-2.17,base+z) for x,z in arc],n,WD); r=.72; sh=[(r*math.cos(t),.60*math.sin(t)) for t in [math.pi*i/10 for i in range(11)]]; face(a,[L(x,-2.19,base+z) for x,z in sh],n,C_('8D7F68')); a.flat(cube(L(0,-2.2,base-.06),(1.45,.07,.06),rz(90*k)),C_('CDB994'))
# wings: three arches on the left, a long row on the right
for x0,x1,n,y in ((-12.6,-5.4,3,-4.6),(5.4,13.0,6,-4.6)):
    arches(f,(x0,y,.3),(1,0,0),(0,-1,0),x1-x0,2.9,n,.42 if n==6 else .62,1.35,.4,cr,C_('2F4E66'),k=8,style='stone',cu=.8,cv=.42,back=f); f.box(((x0+x1)/2,0,1.75),((x1-x0)/2,4.6,1.45),.8,.42,cr,'stone',sides=(1,2,3)); cap(a,[(x0,-4.6,3.2),(x1,-4.6,3.2),(x1,4.6,3.2),(x0,4.6,3.2)],C_('DCCBAA')); f.box(((x0+x1)/2+(.6 if n==6 else 0),1.6,3.8),((x1-x0)/2*.62,2.0,.6),.8,.42,cr,'stone',top=C_('E6D5B6'))
for x in (-11.2,-9.9): a.solid(cyl((x,-6.4,.2),(x,-6.4,5.4),.22,.20,14),C_('F2E6CE')); turned(a,[(.2,5.35),(.5,5.4),(.5,5.6),(.05,5.62)],C_('CDB994'),18,(x,-6.4))
a.flat(cube((0,-11.0,.32),(1.9,3.7,.12)),C_('DCCDB0')); [a.flat(cube((s*1.95,-11.0,.62),(.13,3.7,.30)),C_('EFE2C9')) for s in (1,-1)]; [a.flat(cube((0,-14.0+k*.9,.455),(1.2,.24,.02)),C_('8E8270')) for k in range(8)]
# ---------------------------------------------------------------- National Museum: the desert rose
a=new('DO_National'); rn=random.Random(12); SD=[C_('E8D5B3'),C_('E3CEA9'),C_('EBDABB'),C_('E0C9A2')]
def disc3(c,r,n,th=.34,seg=36,spin=0,bulge=.14):
    """Thin lens tiled with sand coloured panels."""
    q=V(n).normalized().to_track_quat('Z','Y').to_matrix()@rz(spin); c=V(c); rad=[1,.985,.80,.58,.34,.02]; zf=lambda k,s:s*(th*.5*(.75 if k==0 else 1) if k<2 else th*.5+bulge*r*(1-rad[k]**2)*.55)
    for s in (1,-1):
        for k in range(5):
            m=seg if k<3 else seg//2
            for j in range(m):
                A,B=2*math.pi*(j+.5*(k%2))/m,2*math.pi*(j+1+.5*(k%2))/m; p=[c+q@V((rad[i]*r*math.cos(t),rad[i]*r*math.sin(t),zf(i,s))) for i,t in ((k,A),(k,B),(k+1,B),(k+1,A))]; col=mix(SD[rn.randrange(4)],C_('CBB08A'),.35 if s<0 else 0) if k else C_('F6EBD6'); face(a,p,q@V((0,0,s)),col)
    vs=[c+q@V((r*math.cos(2*math.pi*j/seg),r*math.sin(2*math.pi*j/seg),z)) for z in (zf(0,-1),zf(0,1)) for j in range(seg)]; a.flat((vs,[(j,(j+1)%seg,seg+(j+1)%seg,seg+j) for j in range(seg)]),C_('F6EBD6'))
for c,r,n,s in (((-2.5,.2,7.4),6.3,(-.16,-.10,1),0),((4.2,-.8,5.6),6.4,(.20,-.05,1),10),((-8.0,.6,4.6),4.9,(-.30,-.06,1),25),((9.9,.2,3.9),5.0,(.30,-.06,1),5),((-1.2,-2.8,3.7),4.6,(-.10,.10,1),40),((14.0,1.2,2.0),3.6,(.30,-.10,1),12),((-12.4,1.0,2.1),3.5,(-.30,-.16,1),12),
                ((1.0,-4.2,2.8),4.0,(.45,-1,.22),0),((-5.2,-2.9,2.1),3.2,(-.50,-1,.25),20),((6.0,-3.8,2.0),3.2,(.30,-1,.42),30),((-3.6,-2.2,3.9),4.0,(1,-.45,.18),0),((4.6,-2.0,3.0),3.4,(-1,-.6,.25),0),((10.2,-3.0,1.4),2.6,(-.3,-1,.5),10),((-9.8,-2.6,1.5),2.5,(.3,-1,.4),10),((0,3.4,3.0),4.2,(.1,1,.3),0),((-7,3.6,2.2),3.3,(-.2,1,.35),0),((7.4,3.8,2.2),3.4,(.25,1,.3),0),((12.2,2.6,1.4),2.4,(.9,.6,.3),0),((-12.2,-1.4,1.1),2.0,(-.7,-1,.5),0),((8.0,-.6,2.4),2.8,(1,-.4,.2),0),((-7.6,-.8,2.6),2.9,(-1,-.5,.2),0)): disc3(c,r,n,.30 if r>4 else .24,36 if r>4 else 28,s)
a.v=[V((p.x,p.y,max(p.z,.02))) for p in a.v]
a.flat(cube((0,.2,1.7),(9.5,2.6,1.9)),C_('4A4038')); a.flat(cube((0,0,.06),(17,7.6,.06)),C_('E8D9BC'))
# ---------------------------------------------------------------- Pearl monument on the corniche
a=new('DO_Pearl'); out=catmull([V((x,z,0)) for x,z in ((2.55,.0),(2.45,.7),(2.55,1.5),(3.0,2.5),(3.55,3.5),(3.85,4.4),(3.75,5.3),(3.15,6.15),(2.1,6.8),(.95,7.05),(0,7.1))],4); O_=[(p.x,p.y) for p in out]+[(-p.x,p.y) for p in out[::-1][1:]]+[(x,0) for x in (-1.7,-.8,0,.8,1.7,2.55)]; n=len(O_); cz=3.6
def up(q,i,o=0): x,z=O_[i]; x*=q; z=max(cz+(z-cz)*q,0); d=1.75*(1-q*q)*sst(-.2,2.6,z); y=1.0+d-.95*max(0,(z-3.2)/3.9)**1.6*1.0; return V((x,y+o,z))
Q_=[0,.3,.55,.76,.86]; CRM=C_('F0E2C6'); BLK=C_('1F2126')
for q0,q1 in zip(Q_,Q_[1:]):
    vs=[up(q0,i) for i in range(n)]+[up(q1,i) for i in range(n)]; fs=[(i,i+1,n+i+1,n+i) for i in range(n-1)]; t=(V(vs[fs[n//4][1]])-V(vs[fs[n//4][0]])).cross(V(vs[fs[n//4][2]])-V(vs[fs[n//4][0]])); fs=fs if t.y<0 else [f_[::-1] for f_ in fs]; a.raw((vs,fs),lambda p:mix(CRM,C_('CDB68E'),sst(1.0,3.2,p.y)))
for i in range(n-1):                                                                    # dark frilled rim with cream patches and thorns
    col=BLK if O_[i][1]+O_[i+1][1]>0 else CRM; p=[up(.86,i),up(.86,i+1),up(1.0,i+1),up(1.0,i)]; face(a,p,(0,-1,.1),col); face(a,[q+V((0,.16,0)) for q in p],(0,1,0),BLK); face(a,[p[3],p[2],p[2]+V((0,.16,0)),p[3]+V((0,.16,0))],V(p[2])-V((0,0,cz)),BLK)
    if i%2==0 and O_[i][1]>.8: m=(V(p[2])+V(p[3]))/2; d=V((m.x,0,m.z-cz)).normalized(); e=(V(p[2])-V(p[3])).normalized(); L=.20+.14*((i*7)%5)/4; pt=[m-e*.13,m+e*.13,m+d*L+e*.05]; face(a,pt,(0,-1,0),BLK); face(a,[q+V((0,.16,0)) for q in pt],(0,1,0),BLK); face(a,[pt[0],pt[2],pt[2]+V((0,.16,0)),pt[0]+V((0,.16,0))],-e,BLK); face(a,[pt[1],pt[2],pt[2]+V((0,.16,0)),pt[1]+V((0,.16,0))],e,BLK)
for i,sz in ((4,.30),(9,.34),(14,.40),(18,.36),(23,.52),(27,.40),(33,.55),(38,.36),(44,.50),(48,.42),(53,.36),(57,.40),(62,.34),(67,.30),(71,.34),(75,.28)):
    if i>=n-1: continue
    m_=(up(.86,i)+up(1.0,i))/2; e=(up(.93,min(i+1,n-1))-up(.93,max(i-1,0))).normalized(); v_=(up(1.0,i)-up(.86,i)).normalized(); face(a,[m_+V((0,-.025,0))+e*sz*1.25*math.cos(t)*(1+.12*math.sin(3*t))+v_*sz*.62*math.sin(t) for t in [2*math.pi*k/14 for k in range(14)]],(0,-1,.1),CRM)
for j in range(n-1):                                                                    # ribbed back
    vs=[up(q,j+k,.17) for q in (.02,.4,.75,1.0) for k in (0,1)]; fs=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(3)]; t=(vs[3]-vs[2]).cross(vs[5]-vs[2]); fs=fs if t.y>0 else [f_[::-1] for f_ in fs]; a.raw((vs,fs),BLK if j%4 else CRM)
# lower shell, water, pearl
lo=lambda q,t:V((3.0*q*math.sin(t),-1.0-2.35*q*math.cos(t) if abs(t)<=math.pi/2 else 1.2,.0)); m=36; top=[]
for j in range(m):
    t0,t1=[-1.75+3.5*(j+k)/m for k in (0,1)]; P=lambda q,t,z:V((3.35*q*math.sin(t),.55-3.1*q*max(-.18,math.cos(t)),z)); wv=lambda t:.13*math.cos(t*14); pr_=[(1.0,0),(.93,-.42),(.72,-.95),(.42,-1.35),(.05,-1.5)]; vs=[P(q*(1+.02*math.cos(t*14)),t,z+(wv(t) if i==0 else 0)) for i,(q,z) in enumerate(pr_) for t in (t0,t1)]; fs=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(4)]; e=(vs[1]-vs[0]).cross(vs[3]-vs[0]); fs=fs if e.dot(V(((vs[0].x),(vs[0].y-.5),-.6)))>0 else [q[::-1] for q in fs]; a.raw((vs,fs),CRM if j%3==1 else C_('1E2B46')); top.append(P(1.0,t0,wv(t0)-.0))
top.append(P(1.0,1.75,wv(1.75))); face(a,[p*1 if False else V((p.x*.99,p.y*.99,-.08)) for p in top],(0,0,1),C_('BFE3DE')); g0=[p for p in top]
for j in range(m): face(a,[V((g0[j].x*.99,g0[j].y*.99,-.08)),V((g0[j+1].x*.99,g0[j+1].y*.99,-.08)),g0[j+1],g0[j]],-V((g0[j].x,g0[j].y-.4,0)),CRM)
a.solid(ellipsoid((0,-.75,.82),(1.02,1.02,1.02),seg=40,rings=28),lambda p:mix(C_('FFFFFF'),C_('E6E0E6'),sst(1.0,-.1,p.z)))
for j in range(34):
    t=-.95+1.9*(j+.35*((j*7)%3))/34; x,y=3.38*math.sin(t),.55-3.14*math.cos(t); w=.030+.030*((j*5)%4); dr=.16+.12*((j*3)%4); L=-1.9 if j%5 else -1.2; e=V((math.cos(t),math.sin(t),0)); o_=V((math.sin(t),-math.cos(t),0)); q=[V((x,y,.05)),V((x,y,.02))+o_*dr*.55,V((x,y,-.55))+o_*dr*.9,V((x,y,L))+o_*dr*1.2]
    for i,(p0,p1) in enumerate(zip(q,q[1:])): k0,k1=1-.18*i,1-.18*(i+1); face(a,[p0-e*w*k0,p0+e*w*k0,p1+e*w*k1,p1-e*w*k1],o_+V((0,0,.2)),C_('F2FAFD') if j%3 else C_('CDEBF4'))
for g in (a,): g.v=[p+V((0,0,2.35)) for p in g.v]
rn=random.Random(5)
for k in range(46):
    t=2*math.pi*k/46+rn.random()*.1; r=3.6+rn.random()*1.7; s=.28+rn.random()*.34; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); R=rz(rn.random()*360)@rx(rn.random()*50); c=V((r*math.cos(t),r*math.sin(t)-.2,.42)); vs=[c+R@V((v.co.x*s*1.3,v.co.y*s,v.co.z*s*.75)) for v in bm.verts]; a.flat((vs,[tuple(v.index for v in q.verts) for q in bm.faces]),C_(['8D8A86','A39D94','77757A'][k%3])); bm.free()
turned(a,[(6.3,0),(6.3,.72),(6.05,.80),(5.75,.72),(5.7,.36),(.05,.34)],[C_('E3CDA6'),C_('F3E4C8'),C_('F3E4C8'),C_('D6BE95'),C_('57B7CB')],52)
for k in range(64):
    for z in (.16,.42): t=2*math.pi*(k+.5*(z>.3))/64; a.solid(ellipsoid((6.3*math.cos(t),6.3*math.sin(t),z),(.24,.24,.13),seg=6,rings=4),C_(['EAD6B2','D9C197','F2E2C4'][(k*3+int(z*10))%3]))
turned(a,[(1.5,.3),(1.1,1.3),(.9,1.9)],C_('3A4254'),20)
# ---------------------------------------------------------------- Fanar, the spiral
a,f=new('DO_Fanar','f'); BE=C_('EFDDBB'); RB=C_('B5663C'); BLU=C_('2C8CB4'); BLD=C_('1D5F84')
f.box((0,0,1.7),(7.0,6.0,1.7),1.0,.42,BE,'stone',top=C_('D9C6A0')); merlons(a,(-7,-6.02,3.4),(7,-6.02,3.4),.9,.42,.14,.35,C_('F6E8CC'),'step'); [merlons(a,(s*7.02,-6,3.4),(s*7.02,6,3.4),.9,.42,.14,.35,C_('F6E8CC'),'step',(s,0,0)) for s in (1,-1)]
def star(c,u,n,r):
    c,u,n=V(c),V(u),V(n); z=V((0,0,1)); face(a,[c+(u*x+z*y)*r*1.12 for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))],n,W); face(a,[c+n*.02+(u*x+z*y)*r for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))],n,BLD); pts=[(math.cos(math.pi*k/8)*(.92 if k%2==0 else .62),math.sin(math.pi*k/8)*(.92 if k%2==0 else .62)) for k in range(16)]; face(a,[c+n*.04+(u*x+z*y)*r for x,y in pts],n,BLU); face(a,[c+n*.06+(u*math.cos(t)+z*math.sin(t))*r*.34 for t in [math.pi*k/4 for k in range(8)]],n,W)
for x in (-5.8,-4.2,-2.6,2.6,4.2,5.8): star((x,-6.03,2.45),(1,0,0),(0,-1,0),.42); star((x,-6.03,1.0),(1,0,0),(0,-1,0),.50)
for s in (1,-1): [star((s*7.03,y,2.0),(0,s,0),(s,0,0),.55) for y in (-4,-2,0,2,4)]
a.flat(cube((0,-6.1,1.35),(1.5,.18,1.35)),C_('E2CB9E')); a.flat(cube((0,-6.28,1.1),(1.0,.05,1.1)),C_('7A4526')); [a.flat(cube((x,-6.33,1.1),(.04,.03,1.05)),C_('4E2A17')) for x in (-.5,0,.5)]
f.loft([circ(56,5.3,3.4),circ(56,5.15,9.4)],.9,.42,BE,'stone',3.4); turned(a,[(5.15,9.4),(5.3,9.4),(5.3,9.65),(3.0,9.72)],C_('F6E8CC'),56)
for k in range(16):
    t=2*math.pi*k/16; c,s=math.cos(t),math.sin(t); u=V((-s,c,0)); nn=V((c,s,0))
    for z in (4.9,6.7,8.3):
        for d in (-.36,.36): p=nn*(5.32-(z-3.4)*.025)+V((0,0,z))+u*d; face(a,[p+u*x+V((0,0,y)) for x,y in ((-.25,-.40),(.25,-.40),(.25,.40),(-.25,.40))],nn,BLD if (k+int(z))%3 else BLU)
def helix(r0,r1,z0,z1,cur,n=54):
    """One storey of the snail: a wall whose top climbs once round."""
    top=lambda i:z0+(z1-z0)*(.70+.30*i/n); R=lambda i:r0+(r1-r0)*i/n; ph=1.25+cur; P=lambda i,z,o=0:V(((R(i)+o)*math.cos(ph+2*math.pi*i/n),(R(i)+o)*math.sin(ph+2*math.pi*i/n),z)); rows=[[P(i,z0+(top(i)-z0)*q) for i in range(n+1)] for q in (0,1)]; f.grid(rows,[i/n*round(2*math.pi*r0/.9) for i in range(n+1)],[[p.z/.42 for p in r] for r in rows],BE,'stone',V((0,0,z0)))
    f.face([P(0,top(0)),P(n,top(0)),P(n,top(n)),P(0,top(n))],V((math.sin(ph),-math.cos(ph),0)),BE,'stone',.9,.42); vs=[P(i,top(i)) for i in range(n+1)]+[V((P(i,0).x*.35,P(i,0).y*.35,top(i)+.02)) for i in range(n+1)]; fs=[(i,i+1,n+2+i,n+1+i) for i in range(n)]; a.raw((vs,fs),C_('E3CFA8'))
    for q,w in ((1,.20),(.62,.15),(.28,.15)): rail(a,[P(i,z0+(top(i)-z0)*q-(.10 if q==1 else 0)) for i in range(n+1)],[P(i,0).normalized() for i in range(n+1)],w,.07 if q<1 else .12,RB)
helix(3.85,3.55,9.6,12.9,0); helix(2.60,2.40,11.6,17.2,.35); helix(1.62,1.50,15.4,22.2,.7)
for r,z0,z1 in ((2.58,13.2,15.4),(1.60,17.6,20.4)):
    t=-1.75; nn=V((math.cos(t),math.sin(t),0)); u=V((-nn.y,nn.x,0)); [face(a,[nn*(r+.05)+V((0,0,z))+u*x+V((0,0,y)) for x,y in ((-.24,-.2),(.24,-.2),(.24,.2),(-.24,.2))],nn,BLD if i%2 else BLU) for i,z in enumerate([z0+k*.46 for k in range(int((z1-z0)/.46))])]
turned(a,[(1.30,21.6),(1.5,22.4),(1.5,22.8),(1.05,22.85)],[RB,C_('F6E8CC'),C_('F6E8CC')],28)
for k in range(8): t=2*math.pi*k/8; a.solid(cyl((.95*math.cos(t),.95*math.sin(t),22.8),(.95*math.cos(t),.95*math.sin(t),24.3),.12,.12,8),C_('F6E8CC'))
turned(a,[(.62,22.8),(.62,24.4)],BLD,16); turned(a,[(1.15,24.3),(1.25,24.45),(1.25,24.75),(1.02,24.8)],C_('F6E8CC'),28); dome(a,(0,0,24.8),1.05,C_('6FA58E'),1.15,24,.10,8,C_('E2B13C')); a.solid(torus((0,0,26.95),.17,.045,rot=rx(90),seg=16,sec=6),C_('E2B13C'))
# ---------------------------------------------------------------- Aspire Tower, the Torch (300 m)
a,f=new('DO_Aspire','f'); pr=catmull([V((r,z,0)) for r,z in ((4.7,0),(3.95,3.5),(3.15,9),(2.55,15),(2.22,21),(2.12,27),(2.28,33),(2.62,38),(2.95,43))],6)
def ar(z):
    for p,q in zip(pr,pr[1:]):
        if p.y<=z<=q.y: return p.x+(q.x-p.x)*(z-p.y)/(q.y-p.y)
    return pr[-1].x
MS=C_('AEB9C2'); CORE=C_('E3D3B4'); f.loft([circ(40,ar(z)*.96,z) for z in (0,2,4,7,10,13,15.5)],.55,.62,C_('8296A2'),'louvre'); f.loft([circ(30,1.35,15),circ(30,1.35,38)],.8,.62,CORE,'stone')
for z0,z1 in ((16.5,18.2),(20.4,23.2),(26.4,29.2),(32.4,33.9),(35.2,37.2)): f.loft([circ(40,ar(z0+(z1-z0)*k/3)*.95,z0+(z1-z0)*k/3) for k in range(4)],.5,.62,C_('3E6E92'),'glass'); turned(a,[(1.3,z0-.05),(ar(z0)*.95,z0)],C_('8FA0AC'),36); turned(a,[(ar(z1)*.95,z1),(1.3,z1+.05)],C_('8FA0AC'),36)
cut=lambda t:40.3+2.6*math.cos(t-2.4)                                                 # the open crown is cut at a slant
for i in range(70):
    z=1+i*.62; 
    if z<37.4: a.solid(torus((0,0,z),ar(z),.045 if z>15 else .035,seg=30,sec=3),MS)
for k in range(24):
    t=2*math.pi*k/24; zs=[15+(cut(t)-15)*i/14 for i in range(15)]; rail(a,[(ar(z)*math.cos(t),ar(z)*math.sin(t),z) for z in zs],V((math.cos(t),math.sin(t),0)),.07,.06,MS,False)
for s in (1,-1):
    for k in range(18):
        pts=[]
        for i in range(9):
            z=34+i*1.15; t=2*math.pi*k/18+s*(z-34)*.095
            if z>cut(t): break
            pts.append((ar(z)*math.cos(t),ar(z)*math.sin(t),z))
        if len(pts)>2: rail(a,pts,V((pts[1][0],pts[1][1],0)).normalized(),.08,.07,C_('D9E1E7'),False)
crn=[(ar(cut(t))*math.cos(t),ar(cut(t))*math.sin(t),cut(t)) for t in [2*math.pi*i/40 for i in range(41)]]; a.solid(tube(crn,[.13,.13],seg=6,sub=1,caps=1),C_('E6ECF0'))
turned(a,[(.9,37.6),(1.3,38.2),(1.0,38.3),(1.25,39.0),(.9,39.1),(1.1,39.8),(.05,40.4)],C_('F4F6F8'),24); a.solid(ellipsoid((2.35,-1.6,17.6),(1.05,1.05,.78),seg=26,rings=18),lambda p:C_('EEF3F6') if p.z<17.7 else C_('5C93B4')); turned(a,[(5.9,0),(5.9,.3),(4.6,.4)],C_('DCD1BE'),40)
# ---------------------------------------------------------------- West Bay neighbours
a,f=new('DO_Bidda','f'); H=33.0; f.loft([[rz(62*i/30)@p for p in sup(36,3.0*(1-.10*i/30),2.6*(1-.10*i/30),3.0,H*i/30)] for i in range(31)],.55,.62,lambda p:mix(C_('4F8FB4'),C_('86BFD6'),p.z/33),'glass'); cap(a,[rz(62)@p for p in sup(36,2.7,2.34,3.0,H)],C_('6E7E8C'))
for k in range(4): t=math.pi/4+k*math.pi/2; rail(a,[rz(62*i/30)@V((3.62*(1-.10*i/30)*math.cos(t),3.2*(1-.10*i/30)*math.sin(t),H*i/30)) for i in range(31)],[rz(62*i/30)@V((math.cos(t),math.sin(t),0)) for i in range(31)],.42,.14,C_('F0F4F7'))
a.flat(cube((0,0,.6),(4.4,4.0,.6)),C_('DCD1BE')); a.solid(cyl((0,0,H),(0,0,H+4),.12,.03,8),STL)
a,f=new('DO_Palm','f')
for s in (1,-1):
    H=29.0; R=[]
    for i in range(25): z=H*i/24; k=1-.17*math.sin(math.pi*min(1,z/H*1.0)); R.append([V((p.x+s*3.7,p.y,p.z)) for p in sup(32,2.45*k,2.1*k,3.6,z)])
    f.loft(R,.55,.62,C_('3E78A8') if s>0 else C_('4988B6'),'bands' if s<0 else 'glass'); cap(a,R[-1],C_('6E7E8C')); turned(a,[(1.3,29),(1.3,30.2),(.2,30.3)],C_('E9EEF2'),20,(s*3.7,0)); a.solid(cyl((s*3.7,0,30),(s*3.7,0,33.5),.09,.03,8),STL)
f.box((0,0,1.1),(7.4,3.6,1.1),.7,1.1,C_('7C99AA'),'shop'); a.flat(cube((0,0,2.3),(7.6,3.8,.12)),C_('EDF1F4'))

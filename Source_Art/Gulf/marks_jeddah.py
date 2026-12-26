"""Jeddah, after photographs: Al-Balad houses with rawashin, Nasseef House, King Fahd's Fountain, the floating mosque, the bicycle, Jeddah Tower, the corniche towers."""
from fkit import *
CORAL=C_('F6EEDD'); STR=C_('FFFAEE'); WB=C_('7A4B2C'); WR=C_('97502F'); WG=C_('4F8E78'); WT=C_('2F93A6'); WD_=C_('553420'); GLN=C_('24384A'); WHT=C_('FAFBFC'); STL=C_('CBD6E0')
dk=lambda c,k: mix(c,(0,0,0),k); lt=lambda c,k: mix(c,W,k)
# ---------------------------------------------------------------- houses of Al-Balad
class House:
    """Walls in F, woodwork in both. Work on one side at a time: L(x along the wall, out, z)."""
    def __init__(s,name,wood,wall=CORAL): s.a,s.f=new(name,'f'); s.wood=wood; s.wall=wall
    def side(s,q,hd,c=(0,0)): s.R=Matrix.Rotation(q*math.pi/2,3,'Z'); s.hd=hd; s.c=V((c[0],c[1],0)); s.n=s.R@V((0,-1,0)); s.u=s.R@V((1,0,0)); return s
    def L(s,x,o,z): return s.c+s.R@V((x,-s.hd-o,z))
    def bx(s,x,o,z,h,col): s.a.flat(cube(s.L(x,o,z),h,s.R),col)
    def panel(s,x0,x1,o,z0,z1,nu,nv,col=None,style='wood'): p=[s.L(x0,o,z0),s.L(x1,o,z0),s.L(x1,o,z1),s.L(x0,o,z1)]; s.f.add(p,[(0,1,2,3)],[(0,0),(nu,0),(nu,nv),(0,nv)],col or s.wood,style)
    def roshan(s,x,z0,z1,w,floors,d=.72,crown=True,wood=None):
        """The big wooden bay: lattice panels on every floor, sills, brackets below, a carved crown."""
        wd=wood or s.wood; H=(z1-z0)/floors
        for f in range(floors):
            a,b=z0+f*H,z0+(f+1)*H; m=a+H*.40; s.panel(x-w,x+w,d,a+.10,m-.05,max(2,round(2*w/.42)),1,dk(wd,.10)); s.panel(x-w,x+w,d*.93,m+.05,b-.10,max(2,round(2*w/.42)),2,wd)
            for sx in (-1,1):                                                              # cheeks
                p=[s.L(x+sx*w,0,a),s.L(x+sx*w,d*.96,a),s.L(x+sx*w,d*.96,b),s.L(x+sx*w,0,b)]; n=s.u*sx; q=(p[1]-p[0]).cross(p[2]-p[0]); uv=[(0,0),(1,0),(1,3),(0,3)]; s.f.add(p if q.dot(n)>0 else p[::-1],[(0,1,2,3)],uv if q.dot(n)>0 else uv[::-1],dk(wd,.14),'wood')
            s.bx(x,d*.5,a+.02,(w+.10,d*.5+.09,.075),lt(wd,.14)); s.bx(x,d*.5,m,(w+.05,d*.5+.05,.05),lt(wd,.10))
            for sx in (-1,1): s.bx(x+sx*(w-.03),d*.98,(a+b)/2,(.055,.05,H/2),dk(wd,.22))
            if w>1.0: s.bx(x,d*.97,(a+b)/2,(.045,.04,H/2),dk(wd,.22))
        s.bx(x,d*.5,z1+.03,(w+.12,d*.5+.12,.08),lt(wd,.14))
        if crown:
            s.bx(x,d*.5,z1+.20,(w+.20,d*.5+.20,.09),wd); s.bx(x,d*.5,z1+.34,(w+.28,d*.5+.28,.05),lt(wd,.18)); k=max(3,int(2*w/.34))
            for i in range(k): c=x-w+(i+.5)*2*w/k; face(s.a,[s.L(c-.13,d+.24,z1+.29),s.L(c+.13,d+.24,z1+.29),s.L(c,d+.24,z1+.06)],s.n,dk(wd,.18))
        for sx in ((-1,1) if w<1.1 else (-1,0,1)):                                          # brackets
            X=x+sx*(w-.12); p=[s.L(X,0,z0-.75),s.L(X,.10,z0-.75),s.L(X,.34,z0-.38),s.L(X,d,z0-.05),s.L(X,0,z0-.05)]
            for e in (-1,1): face(s.a,[v+s.u*.05*e for v in p],s.u*e,dk(wd,.16))
            for v0,v1 in zip(p[:3],p[1:4]): face(s.a,[v0-s.u*.05,v0+s.u*.05,v1+s.u*.05,v1-s.u*.05],s.n+V((0,0,-1)),dk(wd,.30))
    def window(s,x,z,w=.42,h=1.35,shut=True):
        """Tall arched opening with shutters and a stone hood."""
        a=s.a; top=[(x+w*math.cos(t),z+h+w*.75*math.sin(t)) for t in [math.pi*i/8 for i in range(9)]]; e=.11; fr=[(x+(w+e)*math.cos(t),z+h+(w*.75+e)*math.sin(t)) for t in [math.pi*i/8 for i in range(9)]]
        face(a,[s.L(x-w-e,.03,z-e),s.L(x+w+e,.03,z-e)]+[s.L(p,.03,q) for p,q in fr],s.n,STR); face(a,[s.L(x-w,.05,z),s.L(x+w,.05,z)]+[s.L(p,.05,q) for p,q in top],s.n,GLN); s.panel(x-w,x+w,.075,z,z+h*.98,2,3,s.wood); face(a,[s.L(p,.07,q) for p,q in top],s.n,dk(s.wood,.15)); s.bx(x,.10,z-.08,(w+.16,.12,.05),STR)
    def door(s,x,w=.85,h=2.1):
        a=s.a; P=lambda W_,H_,r,o:[s.L(x-W_,o,0),s.L(x+W_,o,0)]+[s.L(x+W_*math.cos(t),o,H_+r*math.sin(t)) for t in [math.pi*i/10 for i in range(11)]]; face(a,P(w+.34,h,w+.30,.06),s.n,STR); face(a,P(w+.14,h,w+.12,.09),s.n,C_('E2D3B6')); face(a,P(w,h,w,.11),s.n,dk(s.wood,.25)); 
        for sx in (-1,1):
            for z in (.35,1.0,1.62): s.bx(x+sx*w*.48,.14,z+.12,(w*.33,.03,.24),lt(s.wood,.12))
        s.bx(x,.14,h/2,(.04,.04,h/2),lt(s.wood,.2)); s.bx(x,.13,h+.02,(w,.05,.06),lt(s.wood,.2)); s.bx(x,.25,.07,(w+.5,.35,.07),C_('E2D3B6'))
        for i in range(7): t=math.pi*(i+.5)/7; bar(a,s.L(x,.13,h+.08),s.L(x+w*.9*math.cos(t),.13,h+.08+w*.82*math.sin(t)),.05,lt(s.wood,.25))
    def cornice(s,hw,z): s.bx(0,.05,z,(hw+.10,.10,.07),STR)
    def parapet(s,hw,z,h=.75):
        s.f.add([s.L(-hw,.0,z),s.L(hw,.0,z),s.L(hw,.0,z+h),s.L(-hw,.0,z+h)],[(0,1,2,3)],[(0,0),(2*hw/.7,0),(2*hw/.7,h/.4),(0,h/.4)],s.wall,'brick'); face(s.a,[s.L(-hw,-.22,z),s.L(hw,-.22,z),s.L(hw,-.22,z+h),s.L(-hw,-.22,z+h)],-s.n,dk(s.wall,.08)); s.bx(0,-.11,z+h,(hw+.04,.15,.05),STR); n=max(1,int(hw/1.5))
        for i in range(n): c=-hw+(i+.5)*2*hw/n; [face(s.a,[s.L(c+dx-.10,.02,z+.2+dz),s.L(c+dx+.10,.02,z+.2+dz),s.L(c+dx+.10,.02,z+.36+dz),s.L(c+dx-.10,.02,z+.36+dz)],s.n,dk(s.wall,.45)) for dx in (-.30,0,.30) for dz in (0,.22)]
def balad(name,w,d,H,floors,wood,seed,wall=CORAL,front=None,cabin=None,extra=None):
    h=House(name,wood,wall); rn=random.Random(seed); fh=H/floors; h.f.box((0,0,H/2),(w,d,H/2),.9,.45,wall,'stone')
    for q in range(4):
        hw,hd=(w,d) if q%2==0 else (d,w); h.side(q,hd)
        for i in range(1,floors+1): h.cornice(hw,i*fh)
        h.parapet(hw,H); bays=max(2,int(hw/1.15)); xs=[-hw+(i+.5)*2*hw/bays for i in range(bays)]
        if q==0 and front: front(h,hw,fh); continue
        big=rn.randrange(bays) if bays>2 else rn.randrange(2)
        for i,x in enumerate(xs):
            if i==big and q!=2: h.roshan(x,fh*1.12,H-.55,min(.95,hw/bays*.80),floors-1); h.window(x,.75,.42,.95) if q else None
            else:
                for k in range(0 if q else 1,floors): (h.roshan(x,k*fh+.55,k*fh+fh*.88,.62,1,.50) if rn.random()<.34 and k else h.window(x,k*fh+.55,.40,fh*.42))
    face(h.a,[(-w,-d,H+.02),(w,-d,H+.02),(w,d,H+.02),(-w,d,H+.02)],(0,0,1),dk(wall,.12))
    if cabin:
        x,y,cw,cd,ch=cabin; h.f.box((x,y,H+ch/2),(cw,cd,ch/2),.42,ch/3,wood,'wood'); h.a.flat(cube((x,y,H+ch+.06),(cw+.16,cd+.16,.07)),lt(wood,.15)); h.a.flat(cube((x,y,H+.08),(cw+.08,cd+.08,.08)),lt(wood,.12)); 
        for s0,s1,n in (((x-cw,y-cd,0),(x+cw,y-cd,0),(0,-1,0)),((x-cw,y+cd,0),(x+cw,y+cd,0),(0,1,0)),((x-cw,y-cd,0),(x-cw,y+cd,0),(-1,0,0)),((x+cw,y-cd,0),(x+cw,y+cd,0),(1,0,0))): a_,b_=V(s0)+V((0,0,H+ch+.45)),V(s1)+V((0,0,H+ch+.45)); bar(h.a,a_,b_,.06,wood); m=max(2,int((b_-a_).length/.45)); [bar(h.a,a_.lerp(b_,i/m)-V((0,0,.38)),a_.lerp(b_,i/m),.045,wood) for i in range(m+1)]
    if extra: extra(h)
    return h
def fr1(h,hw,fh): h.door(0,.80,1.75); h.roshan(0,fh*1.15,fh*4-.5,1.05,3,.82); [h.window(s*(hw-.62),fh*k+.55,.38,1.15) for s in (-1,1) for k in range(4)]
def fr2(h,hw,fh): h.door(-hw*.45,.78,1.7); h.window(hw*.45,.7,.46,1.0); h.roshan(-hw*.50,fh*1.15,fh*3-.5,.98,2,.78); h.roshan(hw*.48,fh*1.15,fh*2-.45,1.05,1,.70); h.roshan(hw*.48,fh*2.15,fh*3-.5,1.05,1,.62)
def fr3(h,hw,fh): h.door(0,.74,1.7); [h.roshan(s*hw*.50,fh*1.15,fh*5-.5,.80,4,.70) for s in (-1,1)]; [h.window(s*(hw-.60),.7,.36,1.0) for s in (-1,1)]
def fr4(h,hw,fh): h.door(hw*.5,.74,1.7); h.roshan(-hw*.35,fh*1.15,fh*3-.5,1.35,2,.85); [h.window(hw*.55,fh*k+.55,.42,1.2) for k in (1,2)]; h.window(-hw*.5,.7,.44,1.0)
balad('JD_HouseA',2.9,2.7,11.2,4,WB,1,front=fr1,cabin=(-.9,.5,1.6,1.5,1.9)); balad('JD_HouseB',3.5,2.7,8.8,3,WG,2,wall=C_('F3EEE4'),front=fr2,cabin=(1.2,.4,1.7,1.6,1.7)); balad('JD_HouseC',2.7,2.5,13.6,5,WR,3,wall=C_('F8EAD2'),front=fr3); balad('JD_HouseD',3.2,2.6,8.7,3,WT,4,wall=C_('FBF7F0'),front=fr4)
# ---------------------------------------------------------------- Nasseef House
def frN(h,hw,fh):
    h.door(0,1.15,2.3); h.roshan(0,fh*1.12,fh*4-.5,1.55,3,1.0); [h.window(s*x,fh*k+.6,.46,1.35) for s in (-1,1) for x in (2.75,4.0) for k in range(4)]; [h.a.flat(cube((0,-h.hd-.6-i*.45,.45-i*.14),(2.3,.24,.45-i*.14)),C_('E8DCC4')) for i in range(3)]
def exN(h):
    w=h.wood; h.f.box((3.0,1.2,12.4+1.5),(2.0,2.4,1.5),.42,1.0,w,'wood'); h.a.flat(cube((3.0,1.2,15.45),(2.2,2.6,.09)),lt(w,.15)); h.a.flat(cube((3.0,1.2,12.5),(2.12,2.52,.10)),lt(w,.12)); [bar(h.a,(3.0+sx*2.1,1.2+sy*2.5,15.5),(3.0+sx*2.1,1.2+sy*2.5,16.2),.07,w) for sx in (-1,1) for sy in (-1,1)]
    for y in (-1.3,3.7): bar(h.a,(.9,y,16.1),(5.1,y,16.1),.07,w); [bar(h.a,(.9+i*.42,y,15.5),(.9+i*.42,y,16.1),.045,w) for i in range(11)]
    for x in (.9,5.1): bar(h.a,(x,-1.3,16.1),(x,3.7,16.1),.07,w); [bar(h.a,(x,-1.3+i*.45,15.5),(x,-1.3+i*.45,16.1),.045,w) for i in range(12)]
balad('JD_Nasseef',5.0,4.2,12.4,4,C_('5E3A26'),7,front=frN,extra=exN)
# ---------------------------------------------------------------- King Fahd's Fountain: a golden incense burner on its island
a,f=new('JD_Fountain','f'); GD=C_('E8B02E'); GDL=C_('FFD66B'); GDD=C_('A9701C'); RDB=C_('9A3B22')
f.loft([rrz for rrz in ([V((x,y,z)) for x,y in ((-4.6,-3.4),(4.6,-3.4),(4.6,3.4),(-4.6,3.4))] for z in (.35,1.25))],.8,.45,C_('F0E1C3'),'stone'); face(a,[(-4.6,-3.4,1.25),(4.6,-3.4,1.25),(4.6,3.4,1.25),(-4.6,3.4,1.25)],(0,0,1),C_('F7ECD6')); a.flat(cube((0,0,1.27),(4.75,3.55,.07)),C_('FFF8E8')); rn=random.Random(8)
for k in range(54):
    t=2*math.pi*k/54; x,y=6.0*math.cos(t),4.7*math.sin(t); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); R=rz(rn.random()*360); s_=.42+rn.random()*.34; a.flat(([V((x+rn.uniform(-.3,.3),y+rn.uniform(-.3,.3),.18))+R@V((v.co.x*s_*1.3,v.co.y*s_,v.co.z*s_*.8)) for v in bm.verts],[tuple(v.index for v in q.verts) for q in bm.faces]),C_(['8E8478','A79C8C','756D66'][k%3])); bm.free()
a.flat(([V((x*(6.0 if z<.2 else 5.3),y*(4.7 if z<.2 else 4.1),z)) for z in (0,.42) for x,y in [(math.cos(2*math.pi*i/28),math.sin(2*math.pi*i/28)) for i in range(28)]],[(i,(i+1)%28,28+(i+1)%28,28+i) for i in range(28)]+[tuple(range(28,56))]),C_('B5A78F'))
sq=lambda h,z:[V((x*h,y*h,z)) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
def pyr(z0,h0,z1,h1,c): p,q=sq(h0,z0),sq(h1,z1); [face(a,[p[i],p[(i+1)%4],q[(i+1)%4],q[i]],(p[i]+p[(i+1)%4])*(1)+V((0,0,(h0-h1)*2)),c if i%2==0 else mix(c,(0,0,0),.10)) for i in range(4)]
pyr(1.3,1.75,1.75,1.75,GDD); pyr(1.75,1.62,2.55,.98,GD); pyr(2.55,1.08,2.75,1.08,GDL); face(a,sq(1.08,2.75),(0,0,1),GDL); face(a,sq(1.75,1.75),(0,0,1),GDL)
pyr(2.75,.42,4.1,.42,RDB); [bar(a,(x*.62,y*.62,2.75),(x*.72,y*.72,4.1),.34,GD) for x in (-1,1) for y in (-1,1)]; pyr(4.1,.95,4.35,1.02,GDL); face(a,sq(.95,4.1),(0,0,-1),GDD)
for i in range(4):                                                                       # four flaring slabs that end in two horns each, a V between them
    q=Matrix.Rotation(i*math.pi/2,3,'Z'); T=lambda x,o,z:q@V((x,-o,z)); n=q@V((0,-1,.0)); ou=lambda z:1.02+.62*((z-4.35)/3.4)**1.25
    out_=[(-1.02,4.35),(1.02,4.35),(1.64,7.75),(1.12,7.35),(.55,6.55),(0,6.05),(-.55,6.55),(-1.12,7.35),(-1.64,7.75)]
    P=[T(x,ou(z),z) for x,z in out_]; I=[T(x*.86,ou(z)-.26,z) for x,z in out_]; tr=((0,1,5),(1,2,3),(1,3,4),(1,4,5),(0,5,6),(0,6,7),(0,7,8))
    for t in tr: face(a,[P[k] for k in t],n+V((0,0,-.3)),GD if i%2==0 else mix(GD,GDD,.25)); face(a,[I[k] for k in t],-n,RDB)
    for k in range(2,8): face(a,[P[k],P[k+1],I[k+1],I[k]],V((0,0,1)),GDL)
    d=[T(x*.42,ou(z)+.03,z) for x,z in ((-1.1,4.8),(1.1,4.8),(0,5.9))]; face(a,d,n,RDB); d=[T(x,ou(z)+.03,z) for x,z in ((.95,5.0),(1.08,5.5),(1.28,6.9),(.62,6.0))]; face(a,d,n,RDB); face(a,[T(x,ou(z)+.03,z) for x,z in ((-.95,5.0),(-1.08,5.5),(-1.28,6.9),(-.62,6.0))],n,RDB)
face(a,sq(.98,4.7),(0,0,1),C_('C9EAF4')); a.solid(cyl((0,0,4.3),(0,0,5.6),.22,.14,12),STL)
# ---------------------------------------------------------------- the floating mosque
a,f=new('JD_Rahma','f'); MW=C_('F6F5F1'); MS_=C_('E3E1DB'); TQ=C_('7DB4B2'); TQD=C_('2F7F8C'); N=8; R1=5.6; oc=lambda r,z,k=0:[V((r*math.cos(math.pi/8+math.pi/4*i),r*math.sin(math.pi/8+math.pi/4*i),z)) for i in range(8)]
for r,z in ((5.2,0),(2.6,0)):
    for i in range(16 if r>4 else 6): t=2*math.pi*i/(16 if r>4 else 6); a.solid(cyl((r*math.cos(t),r*math.sin(t),-1.4),(r*math.cos(t),r*math.sin(t),1.0),.26,.26,8),C_('8F9BA3'))
a.flat((oc(6.2,.95)+oc(6.2,1.25),[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)]+[tuple(range(8,16)),tuple(range(7,-1,-1))]),MW)
for i in range(8):
    A,B=oc(R1,1.25)[i],oc(R1,1.25)[(i+1)%8]; u=(B-A).normalized(); n=V((A.x+B.x,A.y+B.y,0)).normalized(); w=(B-A).length; H=3.5; o=V((A.x,A.y,1.25)); P=lambda x,z,d=0:o+u*x+V((0,0,z))+n*d
    arches(f,o,u,n,w,H,1,.62,1.75,.3,MW,C_('2C5A70'),k=10,style='stone',cu=9,cv=9,point=.12,back=f,lip=(.16,a,MS_))
    for s0,s1 in ((.25,w/2-.95),(w/2+.95,w-.25)):
        for k in range(5): x=s0+(k+.5)*(s1-s0)/5; bar(a,P(x,.35,.02),P(x,3.0,.02),.10,MS_,.06,n)
        for z in (.3,3.05): bar(a,P(s0,z,.03),P(s1,z,.03),.08,MS_)
    bar(a,A+V((0,0,0)),A+V((0,0,H)),.34,MW); a.flat(cube((A+B)/2+V((0,0,H+.12)),(w/2+.16,.22,.12),rz(math.degrees(math.atan2(u.y,u.x)))),MS_); merlons(a,A+V((0,0,H+.24))+n*.10,B+V((0,0,H+.24))+n*.10,.26,.36,.10,.10,MW,'tri',n)
face(a,oc(R1,4.74),(0,0,1),MS_); turned(a,[(4.0,4.7),(4.0,5.0),(3.62,5.0)],MW,40); f.loft([circ(40,3.6,5.0),circ(40,3.55,5.5)],.56,.5,C_('EFEDE7'),'arch',5.0); turned(a,[(3.55,5.5),(3.85,5.55),(3.85,5.72),(3.5,5.74)],MW,40); dome(a,(0,0,5.72),3.55,lambda p:mix(TQ,C_('A5CFCA'),sst(5.7,8.0,p.z)),2.15,40,.05,10,C_('E2B13C'))
for i in range(8):
    if i in (1,2): continue
    t=math.pi/4*i; dome(a,(4.55*math.cos(t),4.55*math.sin(t),4.95),.52,TQ,.55,16,.10,6,None); turned(a,[(.55,4.7),(.55,4.96)],MW,16,(4.55*math.cos(t),4.55*math.sin(t)))
mx,my=3.6,3.9; k0=len(a.v)                                                               # minaret, tall and slim

a.flat(cube((mx,my,4.0),(.85,.85,3.0)),MW); a.flat(cube((mx,my,7.05),(1.0,1.0,.12)),MS_); turned(a,[(.66,7.1),(.60,11.4)],MW,8,(mx,my)); turned(a,[(.60,11.3),(.98,12.0),(1.05,12.0),(1.05,12.5),(.5,12.5)],[MS_,MW,MW,MS_],20,(mx,my)); [a.solid(cyl((mx+.46*math.cos(t),my+.46*math.sin(t),12.5),(mx+.46*math.cos(t),my+.46*math.sin(t),13.7),.075,.075,7),MW) for t in [2*math.pi*i/8 for i in range(8)]]; turned(a,[(.24,12.5),(.24,13.7)],MS_,10,(mx,my)); turned(a,[(.55,13.7),(.72,13.95),(.72,14.2),(.44,14.2),(.42,15.0)],[MS_,MW,MS_,MW],18,(mx,my)); dome(a,(mx,my,15.0),.44,MW,.62,16,.15,7,C_('E2B13C'))
for i in range(4): t=math.pi/2*i; [face(a,[V((mx+.665*math.cos(t)-math.sin(t)*x,my+.665*math.sin(t)+math.cos(t)*x,z+y)) for x,y in ((-.12,-.3),(.12,-.3),(.12,.3),(-.12,.3))],(math.cos(t),math.sin(t),0),TQD) for z in (8.3,10.2)]
for q in range(k0,len(a.v)):
    if a.v[q].z>7.05: a.v[q]=V((a.v[q].x,a.v[q].y,7.05+(a.v[q].z-7.05)*1.5))
# arcade on stilts towards the shore
f.box((0,9.6,1.1),(1.25,4.2,.18),9,9,MW,'stone',sides=(1,3)); face(a,[(-1.25,5.4,1.28),(1.25,5.4,1.28),(1.25,13.8,1.28),(-1.25,13.8,1.28)],(0,0,1),C_('E9E4DA'))
for s in (1,-1): arches(f,(s*1.25,5.4 if s>0 else 13.8,1.28),(0,s,0),(s,0,0),8.4,2.3,6,.50,1.15,.22,MW,MW,k=8,style='stone',cu=9,cv=9,back=False); arches(f,(s*1.03,13.8 if s>0 else 5.4,1.28),(0,-s,0),(-s,0,0),8.4,2.3,6,.50,1.15,.02,MW,MW,k=8,style='stone',cu=9,cv=9,back=False)
a.flat(cube((0,9.6,3.66),(1.42,4.3,.10)),MS_); [dome(a,(0,6.1+k*1.4,3.74),.58,W,.42,14,0,5,None) for k in range(6)]; [a.solid(cyl((s*1.0,6.1+k*1.4,-1.4),(s*1.0,6.1+k*1.4,1.0),.20,.20,7),C_('8F9BA3')) for s in (1,-1) for k in range(6)]
for g in (a,f): g.v=[p+V((0,-2.6,0)) for p in g.v]
# ---------------------------------------------------------------- the glass sail on the shore beside it
a,f=new('JD_Sail','f'); H=17.0; sl=lambda t:(4.2*(1-t)**1.25+.05); PT=lambda x,y,z:V((x,y,z)); TL=C_('4C9AA0')
for s in (-1,1):
    L=[[PT(s*.10,-3.2*(1-t)**1.1-.05,t*H),PT(s*sl(t)*.55,-1.2*(1-t),t*H),PT(s*sl(t),1.2*(1-t)+.05,t*H)] for t in [i/14 for i in range(15)]]
    for i in range(14):
        for j in range(2): f.face([L[i][j],L[i][j+1],L[i+1][j+1],L[i+1][j]],(s*.8,-1,.2),mix(TL,W,.05*((i+j)%3)),'glass',.7,.8)
    f.face([PT(0,1.25,0),PT(s*4.2,1.25,0)]+[PT(s*sl(t),1.2*(1-t)+.05,t*H) for t in [i/14 for i in range(1,15)]]+[PT(0,.05,H)],(0,1,0),TL,'glass',.7,.8)
    rail(a,[r[2] for r in L],V((s,0,0)),.16,.12,WHT,False); [bar(a,L[i][0],L[i][2],.08,WHT) for i in range(0,14,2)]
rail(a,[PT(0,-3.2*(1-t)**1.1-.1,t*H) for t in [i/14 for i in range(15)]],V((0,-1,0)),.18,.14,WHT,False); a.solid(cyl((0,0,H-.4),(0,0,H+2.4),.09,.03,8),WHT); turned(a,[(4.9,0),(4.9,.35),(4.3,.4)],C_('E6DFD2'),36)
# ---------------------------------------------------------------- the great bicycle: rust brown, thin spokes, wire saddle
a=new('JD_Bicycle'); MR=C_('6E3A33'); MRD=C_('45231F'); MRL=C_('8E5148'); FX,BX,WZ,WR_=-4.5,3.9,3.55,2.75; FZ=4.1; FR=3.05
def tb(p,q,r,c=MR,seg=12): a.solid(cyl(p,q,r,r,seg),c)
for x,z,r,nn in ((FX,FZ,FR,10),(BX,WZ,WR_,10)):
    a.solid(torus((x,0,z),r,.115,rot=rx(90),seg=56,sec=8),MRD); tb((x,-.42,z),(x,.42,z),.26,MRL); 
    for k in range(nn): t=2*math.pi*k/nn+.12; tb((x,(.12 if k%2 else -.12),z),(x+r*math.cos(t),0,z+r*math.sin(t)),.042,MRD,6)
HT=(-1.70,0,8.25); HB=(-2.05,0,7.35); CR_=(-.05,0,3.25); ST=(2.35,0,7.35)
for y in (-.34,.34): tb((FX,y,FZ),(-2.10,y,7.45),.15); tb((BX,y,WZ),(CR_[0],y*.6,CR_[2]),.11); tb((BX,y,WZ),(ST[0],y*.6,ST[2]-.5),.11)
tb((-2.15,-.42,7.45),(-2.15,.42,7.45),.17); tb(HB,HT,.20,MRL); tb((-1.80,0,8.0),ST,.17); tb((-2.0,0,7.45),CR_,.18); tb(CR_,(2.62,0,8.05),.17)
a.solid(torus((CR_[0],-.42,CR_[2]),.62,.075,rot=rx(90),seg=26,sec=6),MRD); [tb((CR_[0],-.42,CR_[2]),(CR_[0]+.6*math.cos(t),-.42,CR_[2]+.6*math.sin(t)),.05,MRD,6) for t in [2*math.pi*k/5 for k in range(5)]]; tb((CR_[0],-.5,CR_[2]),(CR_[0],.5,CR_[2]),.16)
for s,sg in ((-1,1),(1,-1)): e=(CR_[0]-.15*sg,s*.55,CR_[2]+1.65*sg); tb((CR_[0],s*.5,CR_[2]),e,.08); a.flat(cube((e[0],s*.92,e[2]),(.42,.34,.09)),MRD)
for z in (.60,-.60): tb((CR_[0],-.42,CR_[2]+z),(BX,-.42,WZ+z*.42),.025,C_('2A2A30'),5)
a.solid(torus((BX,-.42,WZ),.27,.06,rot=rx(90),seg=18,sec=6),MRD)
a.solid(tube([(HT[0],0,8.2),(HT[0]+.12,0,8.75),(HT[0]-.25,0,9.05)],[.10,.10],seg=8,sub=4),MRD)
for s in (-1,1): a.solid(tube([(HT[0]-.25,0,9.05),(HT[0]-.42,s*.55,9.15),(HT[0]-.05,s*1.05,9.10),(HT[0]+.75,s*1.15,8.80)],[.10,.09],seg=8,sub=5),MRD); a.solid(cyl((HT[0]+.35,s*1.12,8.97),(HT[0]+.95,s*1.16,8.72),.14,.14,8),C_('26262C')); tb((HT[0]-.1,s*.9,9.02),(HT[0]+.45,s*.78,8.72),.035,MRD,5)
a.solid(lathe([(.10,-.30),(.34,-.12),(.42,.22),(.36,.26),(.01,.27)],seg=16,c=(-2.62,0,8.28),rot=ry(-90)),MRL); a.solid(ellipsoid((-2.90,0,8.28),(.06,.33,.33),seg=14,rings=8),C_('F1E7C8'))
sd=[(2.0,0,.30),(2.4,0,.34),(3.0,0,.62),(3.45,0,.72)]                                   # saddle: a wire basket
for s in (-1,1): a.solid(tube([(1.75,0,8.42),(2.35,s*.24,8.40),(3.0,s*.56,8.52),(3.5,s*.66,8.62)],[.05,.05],seg=6,sub=5),MRD); a.solid(tube([(1.85,0,8.20),(2.4,s*.18,8.05),(3.0,s*.36,8.02),(3.4,s*.46,8.10)],[.035,.035],seg=5,sub=4),MRD)
a.solid(tube([(3.5,-.66,8.62),(3.62,0,8.66),(3.5,.66,8.62)],[.05,.05],seg=6,sub=5),MRD); [tb((x,-w,z),(x,w,z),.03,MRD,5) for x,w,z in ((2.1,.14,8.41),(2.45,.28,8.42),(2.8,.45,8.48),(3.15,.60,8.55))]; [tb((x,s*w,z),(x,s*w*.6,8.05),.03,MRD,5) for s in (-1,1) for x,w,z in ((2.45,.28,8.42),(3.0,.56,8.52),(3.4,.65,8.6))]
for sx in (-1.55,.75):                                                                   # stands under the front wheel, struts behind
    for y in (-.95,.95): a.flat(([V((FX+sx+dx*k,y+dy*k,z)) for z,k in ((.12,.34),(1.95,.27)) for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),C_('7C5443')); tb((FX+sx,y,1.9),(FX,y*.35,FZ),.09)
for sx in (-1.25,1.45):
    for y in (-.9,.9): a.flat(cube((BX+sx,y,.32),(.34,.34,.20)),C_('7C5443')); tb((BX+sx,y,.45),(BX,y*.35,WZ),.09)
tb((FX-1.55,-.95,1.7),(FX+.75,-.95,1.7),.05); striped(a,[(8.2,0),(7.7,.16),(5.0,.20),(.05,.22)],28,lambda k:C_('F2EFE8') if k%2 else C_('3A3A42'),2)
# ---------------------------------------------------------------- Jeddah Tower: three wings of glass
a,f=new('JD_Tower','f'); H=62.0; tops=(1.0,.90,.80); R=[]; U=[]; n=60
def wing(t,an):
    r=0
    for k in range(3):
        c=math.radians(-90+120*k); d=(an-c+math.pi)%(2*math.pi)-math.pi; L=(6.1*(1-(min(1,t/tops[k]))**1.18*.90)+.10) if t<tops[k] else .72*(1-t)+.10; w_=1.22*(1-t*.62); co=math.cos(d)
        if co>0: x=w_/max(1e-4,abs(math.sin(d))); r=max(r,min(L/max(co,.55) if co>.55 else x,x))
    return max(r,1.02*(1-t*.80))
for i in range(49):
    t=i/48; ring=[]
    for j in range(n): an=2*math.pi*j/n-math.pi/2; r=wing(t,an); ring.append(V((r*math.cos(an),r*math.sin(an),t*H)))
    R.append(ring)
f.loft(R,.62,.70,lambda p:mix(C_('7FB2D2'),C_('B9DCEC'),p.z/H),'mirror',ref=0); cap(a,R[-1],STL)
for k in range(3):
    c=math.radians(-90+120*k); m=int(48*tops[k]); pts=[V((wing(i/48,c)*math.cos(c),wing(i/48,c)*math.sin(c),H*i/48)) for i in range(0,m,2)]; rail(a,pts,V((math.cos(c),math.sin(c),0)),lambda q:.55*(1-.6*q),.10,WHT)
a.solid(cyl((0,0,H-1),(0,0,H+13),.20,.03,10),STL); an=math.radians(30); b=V((1.9*math.cos(an),1.9*math.sin(an),41.5)); turned(a,[(.4,41.0),(1.7,41.4),(1.75,41.75),(.2,41.8)],WHT,28,(b.x,b.y)); turned(a,[(8.2,0),(8.2,.35),(6.4,.4)],C_('D9D2C4'),44); f.loft([circ(44,6.7,.35),circ(44,6.4,1.7)],.7,1.35,C_('5C88A4'),'shop'); turned(a,[(6.4,1.7),(6.9,1.7),(6.9,1.95),(3,2.1)],WHT,44)
# ---------------------------------------------------------------- the blue sail tower on the corniche
a,f=new('JD_Headquarters','f'); H=36.0; R=[]; lf=lambda t:-3.3+1.5*math.sin(math.pi*.5*t)**1.4+.0*t; rg=lambda t:3.1-.55*t+1.7*sst(.80,1.0,t)**1.6
for i in range(31): t=i/30; R.append([V((x,y,t*H*(1.0+.0*x))) for x,y in ((lf(t),-1.7+.3*t),(lf(t)+.9,-2.3+.3*t),(rg(t)-.9,-2.3+.3*t),(rg(t),-1.7+.3*t),(rg(t),1.7-.3*t),(rg(t)-.9,2.3-.3*t),(lf(t)+.9,2.3-.3*t),(lf(t),1.7-.3*t))])
f.loft(R,.55,.64,lambda p:mix(C_('1F6FA0'),C_('4FA9CC'),p.z/H),'glass'); cap(a,R[-1],C_('5A6E80')); a.flat(cube((.6,0,H+.9),(3.4,2.3,.14)),WHT); [bar(a,(x,y,H),(x*1.15,y,H+.85),.14,WHT) for x in (-1.6,.4,2.4) for y in (-1.5,1.5)]
for j in (0,3,4,7): rail(a,[r[j] for r in R],V((R[0][j].x,R[0][j].y,0)).normalized(),.20,.10,WHT,False)
f.box((.3,0,1.2),(5.2,3.8,1.2),.8,1.2,C_('E6DCCB'),'shop',top=C_('D5CCBC'))
# ---------------------------------------------------------------- the triangular bank tower with its open squares
a,f=new('JD_Bank','f'); H=27.0; T=[V((4.6*math.cos(math.radians(a_)),4.6*math.sin(math.radians(a_)),0)) for a_ in (-90,30,150)]; TR=C_('EDE3D0')
for i in range(3):
    A,B=T[i],T[(i+1)%3]; u=(B-A).normalized(); n=V((A.x+B.x,A.y+B.y,0)).normalized(); L=(B-A).length; hole=(17.2,23.4) if i==0 else (5.2,11.4) if i==1 else None; x0,x1=L*.26,L*.74; P=lambda x,z,d=0:A+u*x+V((0,0,z))-n*d; fc=lambda p,nn=n,c=TR,st='stone':f.face(p,nn,c,st,1.3,.9)
    if hole:
        z0,z1=hole; fc([P(0,0),P(L,0),P(L,z0),P(0,z0)]); fc([P(0,z1),P(L,z1),P(L,H),P(0,H)]); fc([P(0,z0),P(x0,z0),P(x0,z1),P(0,z1)]); fc([P(x1,z0),P(L,z0),P(L,z1),P(x1,z1)]); D=2.0
        fc([P(x0,z0),P(x1,z0),P(x1,z0,D),P(x0,z0,D)],(0,0,1)); fc([P(x0,z1),P(x1,z1),P(x1,z1,D),P(x0,z1,D)],(0,0,-1)); fc([P(x0,z0),P(x0,z1),P(x0,z1,D),P(x0,z0,D)],u); fc([P(x1,z0),P(x1,z1),P(x1,z1,D),P(x1,z0,D)],-u); f.face([P(x0,z0,D),P(x1,z0,D),P(x1,z1,D),P(x0,z1,D)],n,C_('35586E'),'glass',.5,.62); [face(a,[P(x,z0+.02,.3+.4*k),P(x+.5,z0+.02,.3+.4*k),P(x+.5,z0+.02,.6+.4*k),P(x,z0+.02,.6+.4*k)],(0,0,1),C_('5E9A55')) for k in range(3) for x in (x0+.4,x1-1.0)]
    else: fc([P(0,0),P(L,0),P(L,H),P(0,H)])
cap(a,[p+V((0,0,H)) for p in T],C_('CFC4AE')); f.box((3.2,4.4,14.2),(1.3,1.3,14.2),1.3,.9,TR,'stone',20,top=C_('CFC4AE')); f.loft([circ(32,3.4,0,0,(-5.6,3.6)),circ(32,3.4,3.2,0,(-5.6,3.6))],1,1.0,TR,'bands'); turned(a,[(3.4,3.2),(2.2,3.2),(2.2,2.9),(.05,2.9)],[C_('CFC4AE'),C_('CFC4AE'),C_('A9A08E')],32,(-5.6,3.6))
# ---------------------------------------------------------------- the globe roundabout
a=new('JD_Globe'); GZ=5.6; GR=3.1; land=lambda d:math.sin(d.x*3.1+1.2)*math.cos(d.y*2.7+.5)+math.sin(d.z*4+d.x*2)*.55+.35*math.sin(d.y*7)>.32
bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=36,v_segments=18,radius=1); 
for q in bm.faces: m=sum((V(v.co) for v in q.verts),V())/len(q.verts); face(a,[V((0,0,GZ))+V(v.co)*GR*(1.03 if land(m.normalized()) else 1) for v in q.verts],m,mix(C_('4E9A54'),C_('86BF5E'),.5+.5*math.sin(m.x*9)) if land(m.normalized()) else mix(C_('2C8FB0'),C_('49B3C6'),.5+.5*math.sin(m.z*7)))
bm.free(); 
for k in range(12): t=math.pi*k/12; a.solid(torus((0,0,GZ),GR*1.045,.035,rot=rz(math.degrees(t))@rx(90),seg=48,sec=4),W)
for z in (-.75,-.5,-.25,0,.25,.5,.75): a.solid(torus((0,0,GZ+GR*1.045*z),GR*1.045*math.sqrt(1-z*z),.035,seg=48,sec=4),W)
turned(a,[(1.7,.7),(1.1,1.6),(1.0,2.4),(1.5,2.9)],C_('2E6FA8'),28); striped(a,[(5.6,0),(5.0,.45),(2.6,.70),(.1,.75)],26,lambda k:C_('F6F3EC') if k%2 else C_('2F3038'),2)

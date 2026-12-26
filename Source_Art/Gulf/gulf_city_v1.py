"""Landmarks and houses for the four Gulf tracks.  blender -b --python gulf_city.py -- export <Models> | preview <png> [names]"""
import sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gkit import *
ARG=sys.argv[sys.argv.index('--')+1:]; reset(); O={}
def new(n,win=False):
    O[n]=G()
    if win: O[n+'_Win']=G(); return O[n],O[n+'_Win']
    return O[n]
C_=hexc
CONC=C_('F3EBDD'); CONCD=C_('CFC3B0'); GLASS=C_('4F93B8'); GLASSL=C_('9FD3E6'); SAND=C_('DDB07A'); SANDD=C_('B37F4C'); SANDL=C_('F0CF9C'); STEEL=C_('C9D3DE'); STEELD=C_('8593A6')
def ngon(n,r,a0=0,sx=1,sy=1): return [(math.cos(a0+2*math.pi*i/n)*r*sx,math.sin(a0+2*math.pi*i/n)*r*sy) for i in range(n)]
def prism(rings):
    """rings: list of (polygon, z), all with the same number of points; closed at both ends."""
    n=len(rings[0][0]); vs=[(x,y,z) for poly,z in rings for x,y in poly]; fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rings)-1) for j in range(n)]; fs+=[tuple(range(n))[::-1],tuple(range(len(vs)-n,len(vs)))]; return vs,fs
def dots(g,c,r,n,size,pal,zmin=-.92,zmax=.95):
    c=V(c)
    for i in range(n):
        z=zmin+(zmax-zmin)*(i+.5)/n; a=i*2.399963; q=math.sqrt(1-z*z); d=V((q*math.cos(a),q*math.sin(a),z)); u=d.cross(V((0,0,1))).normalized(); v=d.cross(u); s=size*(.55+.45*q); col=pal[(i*7)%len(pal)]; ps=[c+d*(r+.05)]+[c+(d*(r+.03)+(u*math.cos(2*math.pi*k/7)+v*math.sin(2*math.pi*k/7))*s).normalized()*(r+.035) for k in range(7)]
        g.raw((ps,[(0,1+k,1+(k+1)%7) if ((ps[1]-ps[0]).cross(ps[2]-ps[0])).dot(d)>0 else (0,1+(k+1)%7,1+k) for k in range(7)]),col)
def roundwin(gl,c,rad,z0,z1,fl,cols,fw=.6,fh=.6,rnd=None,lit=.55):
    rnd=rnd or random.Random(4); H=(z1-z0)/fl
    for f in range(fl):
        z=z0+(f+.5)*H
        for k in range(cols):
            a=2*math.pi*k/cols; r=(rad(z) if callable(rad) else rad)+.04; w=math.pi*r/cols*fw; d=V((math.cos(a),math.sin(a),0)); u=V((-math.sin(a),math.cos(a),0)); gl.quad(V((c[0],c[1],z))+d*r,u*w,(0,0,H*.5*fh),mix(C_('FFE2A0'),W,rnd.random()*.25) if rnd.random()<lit else mix(C_('4E7C9E'),C_('6FA5C4'),rnd.random()))

# ================= Kuwait =================
BLUES=[C_(x) for x in ('1E6FA8','2FA3C7','55C4D6','0F4C81','7FD4DE','2B8F9C','A5E3E6')]
def tower(name,prof,balls,tip):
    a=new(name); a.solid(lathe(prof,seg=22),lambda p:mix(CONC,CONCD,sst(2,-1,p.z)*.6+.25*(math.sin(math.atan2(p.y,p.x)*3)>.6)))
    for z,r,n in balls:
        a.solid(ellipsoid((0,0,z),(r,r,r),seg=40,rings=26),lambda p,z=z,r=r:mix(C_('DDF1F4'),C_('A9D5E0'),sst(z+r*.4,z-r,p.z))); dots(a,(0,0,z),r,n,r*.115,BLUES); a.solid(torus((0,0,z),r*1.004,r*.030,seg=44,sec=8),C_('F7E7C0'))
    a.solid(ellipsoid((0,0,tip),(.22,.22,.22),seg=10,rings=8),C_('FF6B5A'))
tower('KW_TowerA',[(3.2,0),(2.6,.6),(2.0,3),(1.65,8),(1.35,15),(1.0,25),(.62,34),(.22,42),(.06,46.5)],[(14.5,5.0,210),(25.2,2.7,120)],46.6)
tower('KW_TowerB',[(2.7,0),(2.2,.6),(1.65,3),(1.35,8),(1.1,13),(.72,22),(.34,30),(.06,36)],[(12.6,4.3,180)],36.1)
tower('KW_TowerC',[(1.9,0),(1.5,.6),(1.05,3),(.85,9),(.60,17),(.30,24),(.05,28.5)],[],28.6)
a=new('KW_Mushroom'); pr=[(1.5,0),(1.05,.5),(.80,2),(.74,5),(.80,7.2),(1.2,8.6),(2.3,9.9)]+[(2.3+2.5*math.sin(math.pi*.5*t),9.9+2.2*t) for t in (.17,.34,.5,.67,.84,1)]+[(4.86,12.5),(4.6,12.9),(3.2,13.15),(.01,13.3)]
rs=[]; 
for (r0,z0),(r1,z1) in zip(pr,pr[1:]):
    k=max(1,int(abs(z1-z0)/.35)); rs+=[(r0+(r1-r0)*t/k,z0+(z1-z0)*t/k) for t in range(k)]
rs.append(pr[-1]); a.solid(lathe(rs,seg=36),lambda p:C_('2E86C9') if (p.z<12.6 and int(p.z/.72)%2==0) else C_('FAFBFD'))
a,w=new('KW_Liberation',True); a.solid(lathe([(4.4,0),(3.4,1.2),(2.2,3.4),(1.55,7),(1.25,14),(1.1,28),(1.1,31)],seg=26),lambda p:mix(CONC,CONCD,.4*(math.sin(math.atan2(p.y,p.x)*5)>.5))); a.solid(lathe([(1.1,30),(2.2,31),(3.6,32.4),(3.9,33.2),(3.9,34.6),(3.4,35.4),(3.0,36.8),(2.0,38),(1.0,38.8)],seg=34),lambda p:GLASS if 33.1<p.z<34.7 or 35.5<p.z<36.7 else C_('EDE3D2')); a.solid(lathe([(.9,38.6),(.62,42),(.5,45),(.32,50),(.05,56)],seg=12),lambda p:C_('E5484D') if int(p.z/1.9)%2==0 else W); roundwin(w,(0,0),3.92,33.2,34.6,1,26,.75,.7)
a,w=new('KW_Hamra',True); rr=[]
for k in range(33):
    z=42*k/32; t=k/32; s=4.4-.5*t; cut=(-.2+1.35*t)*math.pi*.5+math.pi; pts=[]
    for i in range(28):
        an=2*math.pi*i/28+.112; r=s/max(abs(math.cos(an)),abs(math.sin(an))); r=min(r,s*1.28); d=abs((an-cut+math.pi)%(2*math.pi)-math.pi); r*=1-.52*sst(.95,.15,d)*(1-.15*t); pts.append((r*math.cos(an),r*math.sin(an)))
    rr.append((pts,z))
a.flat(prism(rr),lambda c:(mix(C_('E9D9BE'),C_('CDB48E'),sst(3.2,1.5,math.hypot(c.x,c.y))) if int(c.z/1.31)%2 else (C_('6FA9C6') if math.hypot(c.x,c.y)>3 else C_('D9C5A2')))); a.flat(cube((0,0,42.4),(2.2,2.2,.5)),CONCD)
# ================= houses for everywhere =================
def roof(a,x,y,z,h=.45): a.flat(cube((0,0,z+h*.5),(x*.99,y*.99,h*.5)),CONCD); a.flat(cube((x*.35,-y*.2,z+h+.5),(x*.22,y*.28,.5)),STEELD); a.solid(cyl((-x*.45,y*.3,z+h),(-x*.45,y*.3,z+h+1.4),.5,.5,12),C_('E8EDF3'))
a,w=new('City_A',True); a.flat(cube((0,0,9),(3.5,3.5,9)),lambda c:mix(C_('F2E6D3'),C_('DCC8AA'),sst(18,0,c.z))); windows(w,(0,0),3.5,3.5,1.6,17.6,10,6,.66,.62,random.Random(1)); roof(a,3.5,3.5,18)
for s in (-1,1): a.flat(cube((s*3.55,0,9),(.18,.7,9.3)),C_('C9A97E')); a.flat(cube((0,s*3.55,9),(.7,.18,9.3)),C_('C9A97E'))
a,w=new('City_B',True)
for x,y,z0,z1 in ((4,3.2,0,12),(3.3,2.7,12,21),(2.4,2.1,21,27)): a.flat(cube((0,0,(z0+z1)/2),(x,y,(z1-z0)/2)),lambda c:mix(C_('B9D8E8'),C_('86AEC8'),sst(27,0,c.z))); a.flat(cube((0,0,z1-.1),(x+.12,y+.12,.16)),W); windows(w,(0,0),x,y,z0+.5,z1-.5,int((z1-z0)/1.5),7 if x>3 else 5,.78,.70,random.Random(int(z0)+2))
a.solid(cyl((0,0,27),(0,0,33),.16,.04,8),STEEL); roof(a,2.4,2.1,27)
a,w=new('City_C',True); a.solid(lathe([(3.7,0),(3.7,.8),(3.3,.9),(3.3,22),(3.6,22.1),(3.6,22.9),(2.4,23),(2.4,24.4),(.01,24.8)],seg=30),lambda p:C_('F7F1E6') if p.z<1 or p.z>21.9 else C_('E3D5C0')); [a.solid(torus((0,0,1.6+k*1.72),3.36,.12,seg=30,sec=6),W) for k in range(12)]; roundwin(w,(0,0),3.3,1.6,22.2,12,20,.72,.62,random.Random(6))
a,w=new('City_D',True); a.flat(cube((0,0,3.6),(5.2,3.6,3.6)),lambda c:mix(C_('EFD9B4'),C_('D3AE7E'),sst(7,0,c.z))); a.flat(cube((-2,0,8.4),(2.6,2.9,1.3)),C_('E8CDA2')); windows(w,(0,0),5.2,3.6,2.9,7.0,2,6,.42,.60,random.Random(7)); windows(w,(-2,0),2.6,2.9,7.3,9.5,1,3,.42,.6,random.Random(8))
for k in range(5):
    x=-4.1+k*2.05; a.flat(cube((x,-3.62,.95),(.62,.05,.95)),C_('7A5236')); pts=[(x+.62*math.cos(t),1.9+.62*math.sin(t)) for t in [math.pi*q/8 for q in range(9)]]; a.flat(([(p[0],-3.68,p[1]) for p in pts]+[(p[0],-3.5,p[1]) for p in pts],[tuple(range(9)),tuple(range(17,8,-1))]+[(i,i+9,i+10,i+1) for i in range(8)]),C_('7A5236'))
for k in range(14): a.flat(cube((-5.0+k*.77,-3.55,7.42),(.24,.14,.24)),C_('F3E2C2')); a.flat(cube((-5.0+k*.77,3.55,7.42),(.24,.14,.24)),C_('F3E2C2'))
a,w=new('City_E',True); rr=[]
for k in range(25): z=34*k/24; t=k/24; b=4.6*math.sqrt(max(.02,1-t**1.7)); rr.append(([(-2.4,-1.5),(-2.4,1.5),(-2.4+b*.55,2.3*(1-.25*t)),(-2.4+b,1.1),(-2.4+b,-1.1),(-2.4+b*.55,-2.3*(1-.25*t))],z))
a.flat(prism(rr),lambda c:C_('EAF6FA') if int(c.z/1.417)%2==0 else mix(C_('5FB4D0'),C_('2F7FA8'),sst(34,0,c.z))); a.flat(cube((-2.6,0,18),(.35,.6,18.2)),W); a.solid(cyl((-2.6,0,36),(-2.6,0,40),.14,.04,8),STEEL)
for k in range(1,18):
    z=k*1.889; b=4.6*math.sqrt(max(.02,1-(z/34)**1.7)); w.quad((-2.4+b+.05,0,z),(0,.9,0),(0,0,.42),C_('FFE2A0') if k%3 else C_('6FA5C4'))
# ================= Doha =================
def lattice(a,rad,z0,z1,n,turn,r,col,seg=22):
    for s in (1,-1):
        for k in range(n):
            a.solid(tube([(rad(z0+(z1-z0)*t/seg)*math.cos(2*math.pi*k/n+s*turn*t/seg),rad(z0+(z1-z0)*t/seg)*math.sin(2*math.pi*k/n+s*turn*t/seg),z0+(z1-z0)*t/seg) for t in range(seg+1)],[r,r],seg=5,sub=1,caps=1),col)
a,w=new('DO_Tornado',True); tr=lambda z:2.75+1.75*((z-16)/16)**2*(1 if z<16 else .75); a.solid(lathe([(tr(z),z) for z in [i*31/20 for i in range(21)]]+[(3.0,31.2),(.01,31.4)],seg=32),lambda p:mix(C_('6FB7D8'),C_('3E6FA8'),sst(30,2,p.z))); lattice(a,lambda z:tr(z)+.05,0,31,12,1.5,.11,W); a.solid(torus((0,0,31),tr(31)+.02,.22,seg=32,sec=8),W); roundwin(w,(0,0),lambda z:tr(z),1,30,16,22,.62,.5,random.Random(3),.6)
a,w=new('DO_Burj',True); br=lambda z:3.3; a.solid(lathe([(3.9,0),(3.3,.6),(3.25,30)]+[(3.25*math.cos(t),30+3.4*math.sin(t)) for t in (.3,.6,.9,1.2,1.45)]+[(.01,33.6)],seg=32),lambda p:mix(C_('D9B77E'),C_('8C6F9E'),sst(33,0,p.z))); lattice(a,lambda z:3.33,.5,30,14,2.2,.10,C_('F6DFA8')); a.solid(cyl((0,0,33),(0,0,40),.22,.03,10),GOLD); roundwin(w,(0,0),3.29,1.5,29,15,18,.5,.5,random.Random(5),.7); a.solid(torus((0,0,30),3.3,.18,seg=32,sec=8),GOLD)
a=new('DO_Katara'); 
for s in (1,-1):
    P=[]; 
    for k in range(25): t=k/24; an=math.radians(-90+t*128); P.append((s*(1.5+13*math.cos(an)*1.0),14.6+14*math.sin(an),(1-t)))
    vs=[]; n=8
    for k,(x,z,q) in enumerate(P):
        x2,z2,_=P[min(k+1,24)]; x1,z1,_=P[max(k-1,0)]; d=V((x2-x1,0,z2-z1)).normalized(); nn=V((d.z,0,-d.x))*s; h=2.6*q**.55+.12; y=2.0*q**.5+.15
        for an in range(n): f=2*math.pi*an/n+.39; vs.append(V((x,0,z))+nn*(h*math.cos(f))+V((0,y*math.sin(f),0)))
    fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(24) for j in range(n)]+[tuple(range(n))[::-1],tuple(range(24*n,25*n))]
    a.flat((vs,fs),lambda c:C_('F8EEDC') if int((math.degrees(math.atan2(c.z-14.6,abs(c.x)))+95)/5.33)%2==0 else mix(C_('E2B873'),C_('B77FA8'),sst(28,0,c.z)))
a.flat(cube((0,0,.6),(9,4,.6)),CONCD); a.flat(cube((0,0,1.6),(6,3,.5)),CONC)
a,w=new('DO_Museum',True); mc=lambda c:mix(C_('F7EBD6'),C_('D9C2A0'),sst(12,0,c.z)); 
for (x,y,z),h,rot in (((0,0,1.5),(9,6,1.5),0),((0,0,4.6),(6,4.8,1.7),0),((-1.2,0,7.6),(3.9,3.6,1.4),45),((-1.2,0,10.2),(2.9,2.9,1.3),0),((-1.2,0,12.4),(1.9,1.9,1.0),45),((5.6,0,4.2),(2.2,2.8,1.3),45)): a.flat(cube((x,y,z),h,rz(rot)),mc)
for x in (-1.9,-.5): w.quad((x,-2.95,10.4),(.5,0,0),(0,0,.42),C_('FFE2A0'))
windows(w,(0,0),6,4.8,3.4,6.0,1,8,.3,.75,random.Random(2),.8); [a.flat(cube((0,-6.6-k*.8,1.0-k*.25),(4,.8,.25+.0*k)),C_('E9D7B8')) for k in range(4)]
a=new('DO_Pearl')
def shell(s):
    vs=[];fs=[]; N,M=54,8
    for i in range(M+1):
        q=i/M
        for j in range(N+1): an=math.pi*(-.12+1.24*j/N); r=3.4*q*(1+.05*abs(math.cos(j*math.pi/6))); x=r*math.cos(an); y=r*math.sin(an)*.92; z=.75*q*q*1.5+.16*abs(math.cos(j*math.pi/6))*q*q; vs.append(V((x,y-.4,z)))
    R=rx(-6) if s<0 else rx(62); vs=[R@v+V((0,.9 if s>0 else 0,.75)) for v in vs]; fs=[(i*(N+1)+j,i*(N+1)+j+1,(i+1)*(N+1)+j+1,(i+1)*(N+1)+j) for i in range(M) for j in range(N)]; return vs,fs
R2=rz(180); 
for s in (-1,1): vs,fs=shell(s); a.two(([R2@v for v in vs],fs),lambda p:mix(C_('FFE9DC'),C_('E88FA6'),sst(1.5,3.6,math.hypot(p.x,p.y))))
a.solid(ellipsoid((0,-.6,1.9),(1.15,1.15,1.15),seg=36,rings=26),lambda p:mix(C_('FFFFFF'),C_('F3D9EA'),sst(2.6,.9,p.z))); a.solid(lathe([(4.6,0),(4.6,.5),(4.2,.7),(3.9,.55),(.01,.5)],seg=40),lambda p:C_('EADCC4') if math.hypot(p.x,p.y)>3.95 else C_('48B9CE'))
# ================= Riyadh =================
a,w=new('RY_Kingdom',True); lens=lambda ax,by,n=20:[(ax*math.copysign(abs(math.cos(t))**.75,math.cos(t)),by*math.copysign(abs(math.sin(t))**1.15,math.sin(t))) for t in [2*math.pi*(i+.5)/n for i in range(n)]]
kc=lambda c:C_('DCEAF2') if abs(c.x)>5.0 else (C_('8FB9D3') if int(c.z/1.2)%2 else C_('6A9CBD')); a.flat(prism([(lens(6.0-.02*z,2.7),z) for z in [i*1.2 for i in range(25)]]),kc)
for s in (1,-1):
    rr=[]
    for k in range(17):
        t=k/16; z=28.8+14.4*t; o=6.0-.02*z; inn=min(4.85,5.0*t**.42); hw=(o-inn)/2; mid=(o+inn)/2; rr.append(([(s*mid+x,y) for x,y in lens(hw,2.7*(1-.35*t))][::(1 if s>0 else 1)],z))
    a.flat(prism(rr),kc)
a.flat(cube((0,0,42.6),(5.0,1.3,.55)),C_('E7F1F6')); a.flat(cube((0,0,1.2),(9,4.6,1.2)),C_('E9DCC4')); windows(w,(0,0),8.4,4.62,.5,2.2,1,12,.6,.6,random.Random(3))
a,w=new('RY_Faisaliah',True); fr=lambda z:4.6*(1-(z/40)**1.55)+.12
for q in range(4): R=rz(45+90*q); a.solid(tube([R@V((fr(z)*1.36,0,z)) for z in [i*2.5 for i in range(17)]],[.42,.34,.16],seg=8,sub=1,caps=2),C_('EDE6DA'))
a.flat(prism([(ngon(4,fr(z)*1.18,math.pi/4),z) for z in [i*1.25 for i in range(19)]]),lambda c:C_('A9CFE0') if int(c.z/1.25)%2 else C_('5C93B5')); a.solid(ellipsoid((0,0,26.4),(2.05,2.05,2.05),seg=14,rings=10),lambda p:mix(C_('F7C64A'),C_('C98A1E'),sst(28,25,p.z))); dots(a,(0,0,26.4),2.02,60,.2,[C_('FFE9A0'),C_('F2B632')])
for z in (23.0,29.4,32,34.5): h=fr(z)*.98; a.flat(cube((0,0,z),(h,h,.14)),C_('EDE6DA'))
a.solid(cyl((0,0,38),(0,0,45),.20,.03,8),STEEL)
a=new('RY_Fort'); mud=lambda c:mix(C_('E3B981'),C_('B98350'),sst(6,0,c.z)+.15*math.sin(c.x*1.7+c.y)); 
for (x,y,hx,hy) in ((0,-6,7,.7),(0,6,7,.7),(-7,0,.7,6),(7,0,.7,6)): a.flat(cube((x,y,2.4),(hx,hy,2.4)),mud); L=hx if hx>1 else hy; [a.flat(prism([(ngon(4,.42,math.pi/4),4.8),(ngon(4,.06,math.pi/4),5.5)]) if False else ([ (x+(k if hx>1 else 0)+dx,y+(0 if hx>1 else k)+dy,z) for dx,dy,z in ((-.34,-.34,4.8),(.34,-.34,4.8),(.34,.34,4.8),(-.34,.34,4.8),(0,0,5.6))],[(3,2,1,0),(0,1,4),(1,2,4),(2,3,4),(3,0,4)]),C_('F0D2A0')) for k in [(-L+.6)+i*1.0 for i in range(int(2*L-.6))]]
for x in (-7,7):
    for y in (-6,6):
        a.solid(lathe([(1.95,0),(1.8,2.5),(1.55,6.2),(1.68,6.4),(1.68,6.9),(1.4,6.95),(1.35,6.5),(.01,6.5)],seg=20,c=(x,y,0)),lambda p:mix(C_('E8C28C'),C_('BE8A56'),sst(6,0,p.z)))
        for k in range(8): t=2*math.pi*k/8; cx,cy=x+1.52*math.cos(t),y+1.52*math.sin(t); a.flat(([(cx+dx,cy+dy,z) for dx,dy,z in ((-.26,-.26,6.9),(.26,-.26,6.9),(.26,.26,6.9),(-.26,.26,6.9),(0,0,7.55))],[(3,2,1,0),(0,1,4),(1,2,4),(2,3,4),(3,0,4)]),C_('F0D2A0'))
a.flat(cube((0,0,2.6),(3.4,2.8,2.6)),mud); a.flat(cube((0,-6.75,1.35),(1.15,.12,1.35)),WOOD); [a.flat(cube((x,-6.9,1.35),(.06,.05,1.3)),WOODD) for x in (-.7,0,.7)]; a.flat(cube((0,-6.8,2.85),(1.4,.14,.16)),WOODD)
for x in (-5,-3.6,-2.2,2.2,3.6,5): a.flat(([(x-.26,-6.74,3.2),(x+.26,-6.74,3.2),(x,-6.74,3.75),(x-.26,-6.6,3.2),(x+.26,-6.6,3.2),(x,-6.6,3.75)],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)]),WOODD)
a,w=new('RY_Crystal',True); rn=random.Random(9); a.flat(prism([(ngon(7,3.9,0),0),(ngon(7,4.4,.35),8),(ngon(7,3.7,.75),18),(ngon(7,4.0,1.1),27),(ngon(7,2.2,1.5),36)]),lambda c:[C_('7FC3DE'),C_('4F8FB8'),C_('A9DCEA'),C_('6AA9CB')][int(abs(c.x*3+c.y*5+c.z))%4]); lattice(a,lambda z:4.1-.0*z,0,1,1,0,.01,W,1)
a=new('Camel'); CM=C_('D9A566'); CMD=C_('A97440'); cc=lambda p:mix(CM,CMD,sst(1.2,.5,p.z)*.6)
a.solid(ellipsoid((0,.15,1.45),(.42,.85,.42),seg=24,rings=16),cc); a.solid(ellipsoid((0,.15,1.90),(.26,.36,.34),seg=20,rings=14),cc); a.solid(tube([(0,-.55,1.45),(0,-1.05,1.30),(0,-1.30,1.75),(0,-1.36,2.25)],[.26,.18,.13],seg=14,sub=6,caps=3),cc); a.solid(ellipsoid((0,-1.55,2.33),(.15,.30,.15),seg=18,rings=12),cc); a.solid(ellipsoid((0,-1.80,2.27),(.12,.12,.11),seg=14,rings=10),C_('EBC48C'))
for s in (1,-1):
    a.solid(ellipsoid((s*.13,-1.36,2.48),(.05,.05,.10),seg=8,rings=6),CMD); a.solid(ellipsoid((s*.12,-1.62,2.41),(.035,.03,.045),seg=8,rings=6),C_('201A22'))
    for y in (-.42,.72): a.solid(tube([(s*.22,y,1.3),(s*.23,y+.04,.75),(s*.23,y,.08)],[.15,.085,.075],seg=10,sub=3,caps=2),cc); a.solid(ellipsoid((s*.23,y-.04,.07),(.11,.13,.07),seg=10,rings=6),CMD)
a.solid(tube([(0,.95,1.55),(0,1.1,1.2),(0,1.08,.95)],[.05,.03,.07],seg=8,sub=3),CMD); SD=[C_('C2303A'),C_('FBF1DE'),C_('2A2430'),C_('E0912F')]; a.solid(ellipsoid((0,.15,1.62),(.455,.50,.40),seg=28,rings=20,shape=lambda v:V((v.x,v.y,max(v.z,-.35)))),lambda p:SD[int((p.y+3)/.115)%4])
a=new('Tent'); 
for i in range(18):
    y=-3+i*6/17.; h=2.5-.22*math.sin(math.pi*((i%6)/5.0 if i%6 else 0)); 
rowz=[]; N=24; pro=[(-3.3,.0),(-3.0,1.25),(-1.5,1.95),(0,2.6),(1.5,1.95),(3.0,1.25),(3.3,.0)]
vs=[(x,-3.6+7.2*i/N,z-(.16*math.sin(math.pi*((i%8)/8))**2 if 1.0<z else 0)) for i in range(N+1) for x,z in pro]; fs=[(i*7+j,i*7+j+1,(i+1)*7+j+1,(i+1)*7+j) for i in range(N) for j in range(6)]
for f in fs:
    c=sum((V(vs[i]) for i in f),V())/4; k=int((c.y+3.6)/.3)%8; col=C_('2E2530') if k in (0,1,2,5,6) else (C_('C2303A') if k==3 else (C_('FBF1DE') if k==4 else C_('8E2430'))); a.two(([vs[i] for i in f],[(0,1,2,3)]),col)
for y in (-3.5,0,3.5): a.solid(cyl((0,y,0),(0,y,2.75),.07,.07,8),WOOD)
a.two(([(-3.2,3.58,0),(3.2,3.58,0),(3.0,3.58,1.2),(0,3.58,2.5),(-3.0,3.58,1.2)],[(0,1,2,3,4)]),C_('3A2E3C')); a.flat(cube((0,0,.06),(2.7,3.2,.06)),lambda c:C_('B52B36')); [a.solid(ellipsoid((s*2.3,y,.32),(.35,.7,.28),seg=14,rings=10),C_('E0912F') if k%2 else C_('C2303A')) for s in (1,-1) for k,y in enumerate((-1.9,0,1.9))]
# ================= Jeddah =================
def house(n,w_,d,h,wall,wood,seed,floors):
    a,w=new(n,True); rn=random.Random(seed); a.flat(cube((0,0,h/2),(w_,d,h/2)),lambda c:mix(wall,mix(wall,C_('C9A982'),.45),sst(h,0,c.z))); H=h/floors
    for f in range(floors): a.flat(cube((0,0,f*H+.06),(w_+.05,d+.05,.07)),C_('FFF8EA'))
    def bal(x,y,z,bw,bh,q):
        R=rz(q); o=lambda px,py,pz:R@V((px,py,pz))
        a.flat(cube(o(x,-y-.38,z),(bw,.40,bh),R),wood); a.flat(cube(o(x,-y-.40,z+bh+.12),(bw+.14,.52,.10),R),mix(wood,W,.25)); a.flat(cube(o(x,-y-.36,z-bh-.10),(bw+.08,.46,.10),R),mix(wood,(0,0,0),.25)); a.flat(([o(x-bw*.7,-y-.05,z-bh-.7),o(x+bw*.7,-y-.05,z-bh-.7),o(x+bw,-y-.72,z-bh-.18),o(x-bw,-y-.72,z-bh-.18),o(x-bw,-y-.02,z-bh-.18),o(x+bw,-y-.02,z-bh-.18)],[(0,1,2,3),(3,2,5,4),(0,3,4),(1,5,2),(0,4,5,1)]),mix(wood,(0,0,0),.15))
        nx=max(2,int(bw/.26)); 
        for i in range(nx):
            for j in range(3): cx=x-bw+(i+.5)*2*bw/nx; cz=z-bh+(j+.5)*2*bh/3; w.quad(o(cx,-y-.80,cz),R@V((bw/nx*.62,0,0)),(0,0,bh/3*.68),C_('FFD98A') if rn.random()<.7 else mix(wood,(0,0,0),.4))
    for q,hw,hd in ((0,w_,d),(90,d,w_),(180,w_,d),(270,d,w_)):
        for f in range(1,floors):
            for x in ((-hw*.5,hw*.5) if hw>2 else (0,)):
                if rn.random()<.80: bal(x,hd,(f+.5)*H,hw*.34,H*.30,q)
        a.flat(cube(rz(q)@V((0,-hd-.03,1.0)),(.55,.06,1.0),rz(q)),wood)
    for i in range(int(w_*4)): x=-w_+.25+i*.5; [a.flat(cube((x,s*d*.97,h+.18),(.14,.12,.18)),C_('FFF8EA')) for s in (1,-1)]
    a.flat(cube((w_*.3,d*.2,h+.8),(w_*.35,d*.35,.8)),mix(wall,C_('E8D5B5'),.4))
house('JD_HouseA',2.9,2.6,10.5,C_('FDF3E1'),C_('2F8F83'),1,4); house('JD_HouseB',3.4,2.5,8.2,C_('F9E3C8'),C_('8A5230'),2,3); house('JD_HouseC',2.4,2.4,12.6,C_('F3EDE4'),C_('3C7FB5'),3,5)
a=new('JD_Bicycle'); RD=C_('F2F5FA'); 
for x in (-4.4,4.4):
    a.solid(torus((x,0,3.4),3.2,.22,rot=rx(90),seg=52,sec=10),C_('2C2A38')); a.solid(torus((x,0,3.4),2.92,.10,rot=rx(90),seg=48,sec=8),C_('D3DAE6')); a.solid(cyl((x,-.35,3.4),(x,.35,3.4),.32,.32,14),GOLD)
    for k in range(14): t=2*math.pi*k/14; a.solid(cyl((x,0,3.4),(x+2.95*math.cos(t),0,3.4+2.95*math.sin(t)),.035,.035,5),C_('DDE4EE'))
for p,q in (((-4.4,3.4),(-1.0,3.3)),((-4.4,3.4),(-1.9,7.3)),((-1.0,3.3),(-2.1,8.2)),((-1.0,3.3),(3.2,7.2)),((-1.9,7.1),(3.0,7.7)),((4.4,3.4),(2.9,8.9))): a.solid(cyl((p[0],0,p[1]),(q[0],0,q[1]),.20,.20,12),C_('FF6F5A'))
a.solid(ellipsoid((-2.2,0,8.4),(1.0,.42,.26),seg=20,rings=12),C_('4A2F2A')); a.solid(tube([(2.9,0,8.8),(2.7,0,9.5),(3.6,-.9,9.6),(3.2,-1.5,9.2)],[.13,.13],seg=10,sub=5),STEEL); a.solid(tube([(2.9,0,8.8),(2.7,0,9.5),(3.6,.9,9.6),(3.2,1.5,9.2)],[.13,.13],seg=10,sub=5),STEEL); a.solid(torus((-1.0,0,3.3),.75,.12,rot=rx(90),seg=24,sec=8),GOLD); a.solid(cyl((-1.0,-.3,3.3),(-.3,-.3,2.2),.10,.10,8),STEEL); a.flat(cube((-.2,-.5,2.15),(.4,.28,.08)),C_('2C2A38')); a.flat(cube((0,0,.12),(8.4,1.8,.14)),C_('EDE3D0'))
a,w=new('JD_Tower',True); rr=[]
for k in range(41):
    z=62*k/40; t=k/40; pts=[]
    for i in range(18): an=2*math.pi*i/18; q=.5+.5*math.cos(3*an); r=(1.1+4.6*q**1.5)*(1-t**1.15*.93); pts.append((r*math.cos(an),r*math.sin(an)))
    rr.append((pts,z))
a.flat(prism(rr),lambda c:C_('DCEBF5') if int(c.z/1.55)%2 else mix(C_('8DB6D6'),C_('4C6FA3'),sst(60,0,c.z))); a.solid(cyl((0,0,61),(0,0,70),.14,.02,8),STEEL)
for k in range(2,36):
    z=k*1.55+.8; t=z/62; r=5.7*(1-t**1.15*.93)+.05
    for q in range(3): an=2*math.pi*q/3; w.quad((r*math.cos(an),r*math.sin(an),z),V((-math.sin(an),math.cos(an),0))*(.45*(1-t)+.1),(0,0,.35),C_('FFE9B8'))
a=new('JD_Fountain'); a.solid(lathe([(5.2,0),(5.2,.7),(4.8,.95),(4.5,.7),(2.0,.62),(1.5,.9),(1.0,1.6),(.75,2.2),(1.25,2.9),(1.6,3.5),(1.35,3.55),(.8,3.1),(.01,3.05)],seg=40),lambda p:C_('FFF3DC') if math.hypot(p.x,p.y)>4.45 else (C_('49C3E0') if p.z<.75 else mix(C_('F2C14E'),C_('FFF0C8'),sst(1,3.5,p.z))))
# ================= for all =================
def frond(a,yaw,up,L,col0,col1,droop):
    R=rz(yaw); N=9; ps=[]
    for i in range(N+1): t=i/N; ps.append(V((0,L*(t-.12*t*t),up*t-droop*t*t*L)))
    for s in (1,-1):
        vs=[];fs=[]
        for i in range(N+1): t=i/N; w_=.36*L*.42*math.sin(math.pi*min(1,.12+t*.90))**.8; vs+=[ps[i],ps[i]+V((s*w_,.18*L*.3,-w_*.42)),ps[min(i+1,N)]*.6+ps[i]*.4]
        for i in range(N): fs.append((i*3,i*3+1,(i+1)*3)); fs.append((i*3+2,i*3+1,(i+1)*3+1))if False else fs.append((i*3+1,(i+1)*3+1,(i+1)*3)) if i%2 else None
        fs=[f for f in fs if f]; a.two(([R@v for v in vs],fs),lambda p:mix(col0,col1,sst(.3,L,math.hypot(p.x,p.y))))
a=new('Palm'); trunk=[(0,0,-.2),(.10,.04,1.6),(.05,.10,3.4),(-.08,.05,5.0)]; path=catmull(trunk,7); 
for i in range(len(path)-1): r=.24-.085*i/len(path); a.solid(cyl(path[i],path[i]+(path[i+1]-path[i])*1.12,r*.88,r*1.16,9),mix(C_('A87B4C'),C_('8A5E38'),i%2))
O['PalmTop']=G(); a=O['PalmTop']
for k in range(11): frond(a,k*360/11+7*(k%2),1.25 if k%2 else .55,2.5 if k%2 else 2.7,C_('4E9A45'),C_('8CCB57'),.36 if k%2 else .40)
O['PalmTop'].v=[p+V((-.08,.05,5.0)) for p in O['PalmTop'].v]
for k in range(5): t=k*1.257+.4; c=V((-.08+.34*math.cos(t),.05+.34*math.sin(t),4.72)); [O['Palm'].solid(ellipsoid(c+V((.10*math.sin(q*2.1),.10*math.cos(q*2.1),-.09*q)),(.075,.075,.095),seg=8,rings=6),C_('B5642A') if q%2 else C_('8A4316')) for q in range(4)]
a=new('Dhow'); 
def hull(y,z): return 0
rr=[]; 
for i in range(15): t=i/14; y=-4.4+8.8*t; bw=1.35*math.sin(math.pi*min(1,.10+t*.86))**.55; sheer=1.15+1.25*(1-t)**3+1.0*t**4; rr.append([V((s*bw*q,y-(.9*(1-t)**2 if q>.9 else 0),z)) for s,q,z in ((-1,1,sheer),(-1,.92,.55),(-1,.5,-.25),(1,.05,-.6),(1,.5,-.25),(1,.92,.55),(1,1,sheer))])
vs=[p for r in rr for p in r]; fs=[(i*7+j,i*7+j+1,(i+1)*7+j+1,(i+1)*7+j) for i in range(14) for j in range(6)]; a.two((vs,fs),lambda p:C_('F6E3BF') if p.z>1.02 and p.z<1.25 else mix(C_('8A5230'),C_('5A3420'),sst(1,-.4,p.z))); a.two(([rr[i][0]*.94+V((0,0,-.35)) for i in range(15)]+[rr[i][6]*.94+V((0,0,-.35)) for i in range(15)],[(i,i+1,i+16,i+15) for i in range(14)]),C_('C99A62')); a.solid(cyl((0,-.4,.4),(0,-.2,8.0),.13,.08,10),WOOD); a.solid(cyl((0,-3.6,3.6),(0,3.6,9.2),.09,.06,8),WOODD); a.flat(cube((0,3.0,1.6),(.85,.9,.55)),C_('A86A3C')); a.flat(cube((0,3.0,2.22),(1.0,1.05,.08)),C_('F6E3BF'))
vs=[];fs=[]; 
for i in range(11):
    t=i/10; top=V((0,-3.6+7.2*t,3.6+5.6*t)); bot=V((0,-3.0+6.0*t+.2,2.0-.2*t)); 
    for j in range(6): q=j/5; p=top.lerp(bot,q); vs.append(p+V((1.25*math.sin(math.pi*q)*math.sin(math.pi*min(1,t*.9+.05)),0,0)))
for i in range(10):
    for j in range(5): fs.append((i*6+j,i*6+j+1,(i+1)*6+j+1,(i+1)*6+j))
a.two((vs,fs),lambda p:mix(C_('FFF8E8'),C_('F0D9B0'),sst(8,2,p.z)))
a,w=new('Lamp',True); a.solid(lathe([(.20,0),(.17,.35),(.075,.5),(.06,3.6)],seg=12),C_('4A4660')); a.solid(tube([(0,0,3.5),(0,-.25,4.05),(0,-.95,4.10)],[.06,.045],seg=8,sub=5),C_('4A4660')); a.solid(lathe([(.02,.20),(.26,.0),(.28,-.05),(.02,-.05)],seg=16,c=(0,-1.0,4.08)),C_('4A4660')); w.solid(ellipsoid((0,-1.0,4.00),(.19,.19,.12),seg=14,rings=8),C_('FFF0B8'))
a=new('Umbrella'); a.solid(cyl((0,0,0),(0,0,2.5),.045,.045,8),W); n=12; vs=[(0,0,2.75)]+[(1.45*math.cos(2*math.pi*i/n),1.45*math.sin(2*math.pi*i/n),2.2) for i in range(n)]
for i in range(n): a.two(([vs[0],vs[1+i],vs[1+(i+1)%n]],[(0,1,2)]),C_('FF6F5A') if i%2 else W)
a=new('Bench'); a.flat(cube((0,0,.42),(.9,.24,.05)),WOOD); a.flat(cube((0,.24,.75),(.9,.04,.22)),WOOD); [a.flat(cube((s*.7,0,.2),(.05,.22,.2)),C_('4A4660')) for s in (1,-1)]
print('TRIS',{n:sum(len(f)-2 for f in g.f) for n,g in O.items()})
if ARG[0]=='export': obs=finish(O); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'GulfCity.blend')); export(os.path.join(ARG[1],'GulfCity.fbx'),obs); print('EXPORTED',len(obs))
else:
    rows=[['KW_TowerA','KW_TowerB','KW_TowerC','KW_Mushroom','KW_Liberation','KW_Hamra','City_A','City_B','City_C','City_D','City_E'],['DO_Tornado','DO_Burj','DO_Katara','DO_Museum','DO_Pearl','RY_Kingdom','RY_Faisaliah','RY_Fort','RY_Crystal','JD_Tower'],['JD_HouseA','JD_HouseB','JD_HouseC','JD_Bicycle','JD_Fountain','Dhow','Palm','Tent','Camel','Lamp','Umbrella']]
    only=int(ARG[2]) if len(ARG)>2 else None; rows=rows if only is None else [rows[only]]; big=only==2
    bpy.context.scene.render.threads_mode='FIXED'; bpy.context.scene.render.threads=6
    for r,row in enumerate(rows):
        x=0
        for n in row:
            g=O[n]; hw=max(abs(p.x) for p in g.v); k=1 if not big else (2.2 if n in('Palm','Tent','Camel','Lamp','Umbrella') else 1); hw*=k; x+=hw
            for m in (n,n+'_Win',n+'Top'):
                if m in O and O[m].v: o=O[m].build(m,None,.5); o.location=(x,0,0); o.rotation_euler=(0,0,math.radians(-20)); o.scale=(k,)*3
            x+=hw+1.6
    area((-20,-60,70),60000,30,(1,.95,.86),(x/2,0,10)); area((x+30,-40,20),20000,25,(.75,.87,1),(x/2,0,10)); H=20 if big else 64; w_=x+4; co=setup_preview((1800,int(1800*H/w_)),16,50); co.data.type='ORTHO'; co.data.ortho_scale=w_; co.data.clip_end=1000; shoot(co,(x/2-1,-150,H*.46+22),(x/2-1,0,H*.46-1),ARG[1])

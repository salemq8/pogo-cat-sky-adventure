"""Katara Towers, Lusail (211 m), built after photographs from the front, the sides, the air and the street.
Two towers bend like crossed swords.  A silver blade runs along the inner edge of each front, crosses the other one at the bottom and becomes the leg of the entrance arch on the far side.
Between the front and the back blade: balconies on both narrow sides, a lounge near the top (round towards the middle, a cut box towards the outside, as built), two horns with a plain dark plate between them, cut out like a U.  X along the crescent, front = -Y."""
from fkit import *
ST.update(metal=14,suite=15)
a,f,w=new('DO_Katara','f','w')
FL=.62; SIL=C_('DDE6EE'); SILD=C_('A9B7C4'); SLAB=C_('F7F2EA'); GL0=C_('3C6B80'); GL1=C_('79B0C2'); RAILG=C_('B4CBD6'); RAILD=C_('86A6B6'); TEAK=C_('C2926A'); LED=C_('FF6E9C'); LEDW=C_('FFD9A0'); GRN=C_('5FA24C'); GRND=C_('3F7F3C'); POOL=C_('38C6D6'); PAVE=C_('DCCBB0'); YY=V((0,1,0))
def fz(C):
    """x as a function of z on a curve that only goes one way."""
    C=sorted(((p.y,p.x) for p in C));
    def g(z):
        if z<=C[0][0]: return C[0][1]
        for (z0,x0),(z1,x1) in zip(C,C[1:]):
            if z<=z1: return x0+(x1-x0)*(z-z0)/max(1e-6,z1-z0)
        return C[-1][1]
    return g
# the blade of the right tower: its edge towards the open middle, from the tip down, over the middle, to the foot on the LEFT; third number = width
IE=catmull([V(p) for p in ((11.30,32.6,.05),(12.05,31.4,.55),(12.85,29.4,1.0),(13.50,27.0,1.28),(13.92,24.0,1.34),(14.02,21.0,1.34),(13.70,18.0,1.40),(12.90,15.0,1.50),(11.50,12.0,1.64),(9.50,9.4,1.80),(6.90,7.45,1.92),(3.90,6.15,1.98),(.90,5.40,2.0),(-2.0,4.62,2.02),(-4.2,3.30,2.08),(-5.7,1.65,2.14),(-6.5,0,2.2))],6)
xo=fz(catmull([V((x,z,0)) for x,z in ((17.9,0),(17.5,2.4),(16.6,4.8),(15.85,8),(15.75,11),(16.25,14),(16.95,17),(17.35,20),(17.25,23),(16.75,25.6),(16.2,27))],6)); xh=fz(catmull([V((x,z,0)) for x,z in ((16.45,26.4),(16.2,27.2),(15.65,28.6),(14.6,30.2),(13.2,31.6),(11.32,32.62))],6))
NI=[]; LEN=[0]
for i,p in enumerate(IE): d=(IE[min(i+1,len(IE)-1)]-IE[max(i-1,0)]); d.z=0; d.normalize(); NI.append(V((-d.y,d.x,0)))
for p,q in zip(IE,IE[1:]): LEN.append(LEN[-1]+math.hypot(q.x-p.x,q.y-p.y))
xi=fz([p for p in IE if p.x>=0]); MID=[p+n*p.z*.5 for p,n in zip(IE,NI)]; ic=min(range(len(MID)),key=lambda i:abs(MID[i].x)); ZX=MID[ic].y; own=fz([V((max(0,p.x),p.y,0)) for p in MID[:ic+1]]); leg=fz([V((max(0,-p.x),p.y,0)) for p in MID[ic:]]); xl=lambda z: own(z) if z>=ZX else leg(z)
D=lambda z: 2.72+.95*(1-sm(0,17,z))                                                  # half the depth of a tower
def lift(p): return 1.55*sm(6.5,-3.5,p.x)*sm(12,6,p.y)                              # towards the feet the blades come forward like a shell
def blade(s,y,over):
    rows=[]; edge0=[]; edge1=[]
    for p,n in zip(IE,NI):
        z=p.y; ww=p.z; t=sm(32.6,28.5,z); yf=D(z)+.10+.16*t+lift(p)+(.34*math.exp(-(p.x/3.4)**2) if over and z<9 else 0); yb=D(z)-.10-.30*t-.95*sm(1.5,-2.5,p.x)*(1 if z<8 else 0); b=min(.34,ww*.32); c=lambda d,q:V((s*(p.x+n.x*d),y*q,z+n.y*d)); rows.append([c(0,yb),c(0,yf-b),c(ww*.10,yf-b*.42),c(ww*.28,yf-b*.08),c(ww*.5,yf),c(ww*.72,yf-b*.08),c(ww*.90,yf-b*.42),c(ww,yf-b),c(ww,yb)]); edge0.append(c(-.03,yf-b*.9)); edge1.append(c(ww+.03,yf-b*.9))
    f.grid(rows,[-.60,-.02,.10,.28,.5,.72,.90,1.02,1.60],[l/1.9 for l in LEN],lambda p:mix(SIL,W,sm(10,2,p.z)*.5),('metal',lambda p:8+7*sm(9,1.5,p.z)),lambda i:sum(rows[i],V())/9)
    up=[V((0,y,0))]*len(IE); rail(w,edge0[3:],up[3:],.13,.12,LED,False); rail(w,edge1[8:],up[8:],.10,.10,LED,False)
def two(s,x): return s*x
for s in (1,-1):
    X=lambda x,y,z: V((s*x,y,z))
    for y in (-1,1):
        blade(s,y,(s*y)<0)
        # glass front, narrow at the top, spreading to the ground
        zs=sorted(set([round(26.6*i/43,3) for i in range(44)]+[ZX-.02,ZX+.02,ZX+.25,ZX+.6,ZX-.3])); rows=[[X(xl(z)+(xo(z)-xl(z))*j/9,y*(D(z)-.02),z) for j in range(10)] for z in zs]; f.grid(rows,[[abs(p.x)/.60 for p in r] for r in rows],[z/FL for z in zs],lambda p:mix(GL0,GL1,sm(2,24,p.z)),('glass',4),V((0,-y*40,14)))
        for k in range(1,14):                                                       # a light line of metal every third floor
            z=k*FL*3
            if z<26: q=[X(xl(z)+.5+(xo(z)-xl(z)-.5)*j/6,y*(D(z)-.05),z) for j in range(7)]; rail(a,q,V((0,y,0)),.10,.15,SILD,False)
        # the outer edge of the front: a white frame round the balconies, with a line of light
        E=[X(xo(z)-.05,y*(D(z)-.12),z) for z in zs if z>2.2]; rail(a,E,V((s*.35,y,0)).normalized(),.40,.30,SLAB,False); rail(w,[p+V((s*.20,y*.16,0)) for p in E],V((s*.35,y,0)).normalized(),.07,.05,LED,False)
        # horn: a thin blade that closes the front above the lounge
        hz=[26.2+(32.58-26.2)*(1-(1-i/20)**1.25) for i in range(21)]; R_=[]
        for z in hz: x0=max(0,xi(z))+.12; x1=max(x0+.02,xh(z)); th=.46*sm(32.8,28,z)+.05; R_.append([X(x0,y*(D(z)+.04),z),X((x0+x1)/2,y*(D(z)+.10),z),X(x1,y*(D(z)+.04),z),X(x1,y*(D(z)-th),z),X(x0,y*(D(z)-th),z),X(x0,y*(D(z)+.04),z)])
        f.grid(R_,[.1,.5,.9,1.1,1.9,2.1],[z/1.25 for z in hz],lambda p:mix(C_('7F8E9E'),SIL,sm(27,32,p.z)),('metal',9),lambda i:sum(R_[i][:5],V())/5); rail(w,[r[2]+V((s*.03,0,0)) for r in R_],V((0,y,0)),.08,.06,LED,False); w.solid(ellipsoid(X(11.33,y*(D(32)-.02),32.74),(.13,.13,.13),seg=10,rings=6),C_('FF3B30'))
    # ---- balconies: outer side and inner side.  Every floor is one long deck; its edge runs in a soft wave that moves on from floor to floor.  The shade below the slabs is painted in.
    NB,M=5,12
    for o,k0,k1,edge in ((1,5,39,xo),(-1,10,39,xi)):
        wall=lambda k:(min if o>0 else max)(edge(k*FL),edge((k+1)*FL))-o*.66
        for k in range(k0,k1):
            z=k*FL; Y=D(z)-.26; e0=edge(z); xw=wall(k); xp=wall(k-1) if k>k0 else xw; bw=2*Y/NB; T=.07; deep=abs(e0-xw); ys=[-Y+2*Y*j/M for j in range(M+1)]; xe=[e0+o*(.10+.075*math.sin(2*math.pi*j/M+k*.42)+.05*math.sin(math.pi*j/M)) for j in range(M+1)]
            dk=lambda x,q0:q0+(1-q0)*sm(.0,1.0,abs(x-xw)/max(.3,deep)); wl=lambda p,zz=z:mix((0,0,0),TEAK if k%2 else mix(TEAK,SLAB,.16),.95-.42*sm(.15,1.0,(p.z-zz)/FL)); f.face([X(xw,-Y,z),X(xw,Y,z),X(xw,Y,z+FL),X(xw,-Y,z+FL)],(s*o,0,0),wl,'suite',bw,FL,(0,-Y,z))
            def strip(A,B,n_,col):
                vs=[p for q in zip(A,B) for p in q]; fs=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(A)-1)]; q=(vs[1]-vs[0]).cross(vs[3]-vs[0]); a.raw((vs,fs if q.dot(V(n_))>0 else [t[::-1] for t in fs]),col)
            floor=mix(SLAB,C_('CDB89A'),.45); strip([X(x,yy,z+T) for x,yy in zip(xe,ys)],[X(xw,yy,z+T) for yy in ys],(0,0,1),lambda p:mix((0,0,0),floor,dk(abs(p.x),.55)))
            strip([X(x,yy,z-T) for x,yy in zip(xe,ys)],[X(xp,yy,z-T) for yy in ys],(0,0,-1),lambda p:mix((0,0,0),SLAB,.30+.36*sm(.0,1.0,abs(abs(p.x)-xp)/.8))); strip([X(x,yy,z-T) for x,yy in zip(xe,ys)],[X(x,yy,z+T) for x,yy in zip(xe,ys)],(s*o,0,0),SLAB)
            strip([X(x-o*.035,yy,z+T) for x,yy in zip(xe,ys)],[X(x-o*.035,yy,z+T+.215) for x,yy in zip(xe,ys)],(s*o,0,0),lambda p,zz=z:mix(RAILD,RAILG,sm(0,1,(p.z-zz-T)/.215)))
            for b in range(1,NB): yy=-Y+b*bw; [face(a,[X(xw,yy+q*.03,z+T),X(e0-o*min(.10,deep*.2),yy+q*.03,z+T),X(e0-o*min(.10,deep*.2),yy+q*.03,z+FL-T),X(xw,yy+q*.03,z+FL-T)],(0,q,0),lambda p,zz=z:mix((0,0,0),SLAB,(.94-.32*sm(.1,1,(p.z-zz)/FL))*dk(abs(p.x),.66))) for q in (1,-1)]
            if deep>1.0:                                                            # the low floors are terraces: hedges and a little pool
                for q in (-1,1): a.flat(cube(X(e0-o*.30,q*Y*.52,z+T+.13),(.16,Y*.40,.15)),GRN if q>0 else GRND); a.solid(ellipsoid(X(e0-o*min(.9,deep*.6),q*Y*.80,z+T+.26),(.26,.26,.30),seg=10,rings=7),GRND)
                if k in (10,11): a.flat(cube(X(e0-o*(deep*.55),0,z+T+.02),(deep*.22,Y*.30,.03)),SLAB); a.flat(cube(X(e0-o*(deep*.55),0,z+T+.05),(deep*.19,Y*.27,.02)),POOL)
    # ---- a band of dark glass, two floors high, under the lounge
    for o,edge in ((1,xo),(-1,xi)):
        zs=[24.18,24.78,25.40]; Yb=D(25)-.24; f.grid([[X(edge(z)+o*.10,-Yb+2*Yb*j/8,z) for j in range(9)] for z in zs],[j*.9 for j in range(9)],[0,1,2],C_('2F5468'),('glass',4),V((s*15.4,0,24.8)))
        for z,h in ((24.10,.14),(25.36,.10)): rail(a,[X(edge(z)+o*.04,-Yb,z),X(edge(z)+o*.04,Yb,z)],V((0,0,1)),.30,h,SLAB,False)
    # ---- lounge: two floors that look out of both narrow sides.  Half round towards the middle, a box with cut corners towards the outside
    cx=(xi(26)+xo(26))/2-.10; A_,B_=2.95,2.62; P_=[V((-math.sin(math.pi*i/40),math.cos(math.pi*i/40),0)) for i in range(41)]+[V(q) for q in ((.80,-1,0),(1,-.74,0),(1,.74,0),(.80,1,0))]; U_=[]; seg_=[((q.x-p.x)*A_)**2+((q.y-p.y)*B_)**2 for p,q in zip(P_,P_[1:]+P_[:1])]; tot_=sum(math.sqrt(x) for x in seg_); N_=48
    for i in range(N_):
        d=tot_*(i+.5)/N_; j=0
        while d>math.sqrt(seg_[j]): d-=math.sqrt(seg_[j]); j+=1
        U_.append(P_[j].lerp(P_[(j+1)%len(P_)],d/math.sqrt(seg_[j])))
    L=lambda ax,ay,z:[V((s*(cx+ax*u.x),ay*u.y,z)) for u in U_]
    for (r0,z0),(r1,z1),c in (((.52,25.25),(.92,25.80),SILD),((.92,25.80),(1.0,25.86),SLAB),((1.0,25.86),(1.0,26.10),SLAB),((1.0,26.92),(1.05,26.98),SLAB),((1.05,26.98),(1.05,27.20),SLAB)):
        p,q=L(A_*r0,B_*(.6+.4*r0),z0),L(A_*r1,B_*(.6+.4*r1),z1); m=len(p); fs=[(j,(j+1)%m,m+(j+1)%m,m+j) for j in range(m)]; vs=p+q; t=(vs[1]-vs[0]).cross(vs[m+1]-vs[0]); mid=(vs[0]+vs[m+1])/2-V((s*cx,0,0)); mid.z=0; fs=fs if t.dot(mid)>0 or abs(t.dot(mid))<1e-9 and t.z>0 else [q_[::-1] for q_ in fs]; a.raw((vs,fs),c)
    cap(a,L(A_*1.0,B_,26.10),mix(SLAB,C_('CDB89A'),.5)); cap(a,L(A_*1.05,B_*1.02,27.20),C_('C9D2DA')); cap(a,L(A_*1.05,B_*1.02,26.98),SLAB,-1); f.loft([L(A_*.80,B_*.92,26.05),L(A_*.90,B_*.96,27.0)],.42,.95,C_('46626F'),'shop',z0=26.05)
    for p,q in zip(L(A_*.97,B_*.985,26.08)[::2],L(A_*1.0,B_*1.0,27.0)[::2]): bar(a,p,q,.075,SLAB)
    r=L(A_*.985,B_*.99,26.36); [bar(a,p,q,.05,RAILG,.05) for p,q in zip(r,r[1:]+r[:1])]; r=L(A_*1.06,B_*1.03,27.09); [bar(w,p,q,.07,LEDW,.09) for p,q in zip(r,r[1:]+r[:1])]; r=L(A_*.95,B_*.97,25.80); [bar(w,p,q,.06,LED,.06) for p,q in zip(r,r[1:]+r[:1])]
    # ---- the plate between the two horns: plain dark metal with a deep round cut, nothing on it (as built)
    Dh=2.60; ZB,HB=28.72,2.55; M=30; ya=[Dh*math.sin(-math.pi/2+math.pi*j/M) for j in range(M+1)]; za=[ZB+HB*(1-math.cos(-math.pi/2+math.pi*j/M)) for j in range(M+1)]; BR=C_('86705F'); BRD=C_('51474C'); K=10
    for side,off in ((1,.02),(-1,-.26)):
        rows=[[X(xh(27.1+(za[j]-27.1)*i/K)+off-.10,ya[j],27.1+(za[j]-27.1)*i/K) for j in range(M+1)] for i in range(K+1)]
        f.grid(rows,[[p.y/.86 for p in q] for q in rows],[[(p.z-27.1)/.95 for p in q] for q in rows],lambda p:mix(BRD,BR,sm(27,31.2,p.z)),('metal',8),V((s*(15-side*60),0,29)))
    rim=[X(xh(za[j])-.22,ya[j],za[j]) for j in range(M+1)]; up=[V((0,-math.sin(-math.pi/2+math.pi*j/M),math.cos(-math.pi/2+math.pi*j/M))) for j in range(M+1)]; rail(a,rim,up,.34,.07,mix(SILD,BR,.45),False)
# ---- the garden on the bridge between the towers
gd=[(x,y) for x,y in rrect(4.55,3.35,.5,3)]; cap(a,[V((x,y,5.16)) for x,y in gd],mix(SLAB,C_('CDB89A'),.45))
for s in (1,-1):
    f.face([(s*4.45,-3.3,5.16),(s*4.45,3.3,5.16),(s*4.45,3.3,6.14),(s*4.45,-3.3,6.14)],(-s,0,0),TEAK,'suite',1.3,1.0,(0,-3.3,5.16))
    for q in (-1,1): a.flat(cube((s*3.0,q*2.1,5.30),(1.0,.55,.14)),GRN if q>0 else GRND); [a.solid(ellipsoid((s*x,q*2.1,5.52),(.30,.30,.30),seg=10,rings=7),mix(GRN,GRND,x%1)) for x in (2.3,3.0,3.7)]
el=[(2.0*math.cos(2*math.pi*i/28),1.05*math.sin(2*math.pi*i/28)) for i in range(28)]; cap(a,[V((x*1.14,y*1.2,5.19)) for x,y in el],SLAB); cap(a,[V((x,y,5.22)) for x,y in el],POOL)
# ---------------------------------------------------------------- ground floor: the hall under the arch
def prism(g,poly,z0,z1,side,topc=None,botc=None):
    """Straight walls on any outline (x,y), lid and floor if wanted."""
    ar=sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(poly,poly[1:]+poly[:1])); poly=poly if ar>0 else poly[::-1]
    for p,q in zip(poly,poly[1:]+poly[:1]): g.raw(([V((*p[:2],z0)),V((*q[:2],z0)),V((*q[:2],z1)),V((*p[:2],z1))],[(0,1,2,3)]),side)
    if topc is not None: cap(g,[V((*p[:2],z1)) for p in poly],topc)
    if botc is not None: cap(g,[V((*p[:2],z0)) for p in poly],botc,-1)
def inset(poly,d):
    """Outline moved inwards by d (keeps the number of corners)."""
    ar=sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(poly,poly[1:]+poly[:1])); n=len(poly); o=[]
    for i in range(n):
        p,q,r=V((*poly[i-1][:2],0)),V((*poly[i][:2],0)),V((*poly[(i+1)%n][:2],0)); u,v=(q-p).normalized(),(r-q).normalized(); k=V((-u.y-v.y,u.x+v.x,0)); k=k/max(.35,k.length)*(1 if ar>0 else -1); c=max(.5,math.sqrt(max(0,(1+u.dot(v))/2))); e=q+k.normalized()*d/c; o.append((e.x,e.y))
    return o
hall=[(x,max(.1,(ZX-.15 if abs(x)<.05 else [z for z in [ZX*(1-i/60) for i in range(61)] if leg(z)>=abs(x)][0]))) for x in [-5.3+10.6*i/22 for i in range(23)]]
for y in (-1,1):
    yh=y*2.25; f.face([(x,yh,z) for x,z in hall]+[(5.3,yh,0),(-5.3,yh,0)],(0,y,0),C_('6E5A48'),'shop',.62,.95)
    for k in range(-4,5): t=math.radians(90-k*17); L_=6; e=V((0,yh+y*.10,-.6)); d=V((math.cos(t),0,math.sin(t))); bar(a,e+d*.9,e+d*(4.6-.35*abs(k)*.4),.10,C_('E8C98E'),.16,YY)
    for r in (2.2,3.4): q=[(-r*math.cos(math.pi*i/18),yh+y*.10,-.5+r*math.sin(math.pi*i/18)) for i in range(19)]; rail(w,[V(p) for p in q if p[2]>.25],V((0,y,0)),.07,.06,LEDW,False)
    [a.flat(cube((x,yh+y*.05,.62),(.40,.06,.62)),C_('5A4636')) for x in (-.45,.45)]; [bar(a,(x,yh+y*.14,.35),(x,yh+y*.14,.95),.05,C_('E8C98E')) for x in (-.10,.10)]
# ---- podium: two wings of terraces with waving white edges
def wing(s,x0,x1,b,amp,n=26):
    fr=[(x0+(x1-2.6-x0)*i/n,-(b+amp*math.sin(i/n*math.pi*2.6+.4))) for i in range(n+1)]; en=[(x1-2.6+2.6*math.sin(math.pi*i/14),-(b+amp*math.sin(math.pi*2.6+.4))*math.cos(math.pi*i/14)) for i in range(1,14)]; P=fr+en+[(x,-y) for x,y in fr[::-1]]; return [(s*x,y) for x,y in P]
def ringat(poly,z): return [V((*p,z)) for p in (poly if sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(poly,poly[1:]+poly[:1]))>0 else poly[::-1])]
for s in (1,-1):
    P1=wing(s,7.0,25.4,5.35,.42); P2=wing(s,10.6,24.0,4.30,.30)
    I1=inset(P1,.62); f.loft([ringat(I1,.25),ringat(I1,1.30)],.72,1.05,C_('7A6A5C'),'shop',z0=.25); prism(a,P1,1.28,1.56,SLAB,mix(PAVE,W,.25),SLAB); r=ringat(inset(P1,.10),1.70); [bar(a,p,q,.035,RAILG,.26) for p,q in zip(r,r[1:]+r[:1])]; r=ringat(inset(P1,-.02),1.30); [bar(w,p,q,.06,LEDW,.07) for p,q in zip(r,r[1:]+r[:1])]
    I2=inset(P2,.45); f.loft([ringat(I2,1.56),ringat(I2,2.66)],.60,1.10,C_('4E7F90'),('glass',4),z0=1.56); prism(a,P2,2.64,2.90,SLAB,mix(PAVE,W,.35),SLAB); r=ringat(inset(P2,.10),3.03); [bar(a,p,q,.035,RAILG,.24) for p,q in zip(r,r[1:]+r[:1])]; r=ringat(inset(P2,-.02),2.66); [bar(w,p,q,.06,LEDW,.06) for p,q in zip(r,r[1:]+r[:1])]
    # roof garden: pool, hedges, sunshades
    pl=[(s*(20.9+1.9*math.cos(t)*(1+.12*math.sin(3*t))),1.7*math.sin(t)) for t in [2*math.pi*i/28 for i in range(28)]]; prism(a,[(s*20.9+(x-s*20.9)*1.16,y*1.16) for x,y in pl],2.90,2.98,SLAB,SLAB); prism(a,pl,2.95,3.0,POOL,POOL)
    for yy in (-1,1):
        prism(a,[(s*x,yy*y) for x,y in ((18.3,2.9),(22.4,2.9),(22.9,3.4),(18.3,3.75))],2.90,3.16,GRND,GRN)
        for x in (18.9,20.3,21.7): a.solid(ellipsoid((s*x,yy*3.32,3.38),(.34,.30,.34),seg=10,rings=7),mix(GRN,GRND,(x*3)%1))
        for x in (9.0,11.0,13.0,15.2,17.4): shade=V((s*x,yy*5.05 if x>9 else yy*4.5,1.56)); a.solid(cyl(shade,shade+V((0,0,.86)),.03,.03,6),SLAB); q=[shade+V((dx*.62,dy*.42,1.02)) for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))]; c=shade+V((0,0,.84)); [a.two(([q[i],q[(i+1)%4],c],[(0,1,2)]),W) for i in range(4)]
        for x in (8.6,12.4,16.2,20.4,23.0): a.solid(ellipsoid((s*x,yy*(4.62 if x>9 else 4.2),1.74),(.42,.22,.22),seg=10,rings=7),GRN if x%2>1 else C_('E46A8E'))
# the plate everything stands on, steps to the arch, a red carpet of lights
prism(a,[(x,y) for x,y in rrect(25.9,6.9,3.2,6)],0,.25,C_('CDBB9F'),PAVE)
for y in (-1,1):
    for i in range(2): a.flat(cube((0,y*(7.05+.28*i),.19-.05*i),(4.6+.4*i,.30,.05)),C_('EFE4D0'))
    [w.flat(cube((q*4.2,y*(3.2+1.0*i),.29),(.07,.28,.03)),LEDW) for q in (-1,1) for i in range(5)]
# ================================================================ the island round the towers (same scale as the towers)
a,f,w=new('DO_KataraIsle','f','w')
OUT=[(x,y-2.8) for x,y in rrect(30.5,13.2,7.5,9)]; ring=[V((*p,0)) for p in OUT]
f.loft([[V((x*1.012,(y+2.8)*1.025-2.8,-2.6)) for x,y in OUT],[V((*p,-.12)) for p in OUT]],1.4,.55,C_('C7B498'),'stone',z0=-2.6); prism(a,[(x,y) for x,y in inset(OUT,-.16)],-.14,.10,C_('F1E7D5'),None,C_('CDBB9F')); cap(a,[V((*p,.10)) for p in inset(OUT,-.16)],C_('F1E7D5')); f.face([V((*p,.12)) for p in inset(OUT,.55)],(0,0,1),C_('D8C4A6'),'stone',1.3,.65)
Q=inset(OUT,2.7); R2=inset(OUT,3.15); n=len(Q); a.raw(([V((*p,.135)) for p in Q]+[V((*p,.135)) for p in R2],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]),C_('B7657A'))           # a line in the red of the country along the promenade
rn=random.Random(8); L_=[0];
for p,q in zip(OUT,OUT[1:]+OUT[:1]): L_.append(L_[-1]+math.dist(p,q))
def along(poly,d):
    P=poly+poly[:1]; S=0
    for p,q in zip(P,P[1:]):
        l=math.dist(p,q)
        if S+l>=d and l>1e-6: t=(d-S)/l; return V((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,0)),V((q[0]-p[0],q[1]-p[1],0)).normalized()
        S+=l
    return V((*P[0],0)),V((1,0,0))
tot=L_[-1]; k=int(tot/.62)
for i in range(k):                                                                   # rocks at the foot of the wall
    p,t=along(OUT,tot*i/k); o=V((t.y,-t.x,0)); q=p+o*(.35+rn.random()*1.1); r=.34+.34*rn.random(); a.solid(ellipsoid((q.x,q.y,-.80+.22*rn.random()),(r*1.2,r,r*.8),seg=6,rings=4),mix(C_('A8957E'),C_('7C6E66'),rn.random()))
E=inset(OUT,.30); k=int(tot/1.55); jet=[(14.0,2.2),(24.0,2.0)]                          # railing with lights; open where the piers start
for i in range(k):
    p,t=along(E,tot*.985*i/k); q,_=along(E,tot*.985*(i+1)/k); gate=any(abs((p.x+q.x)/2-x)<1.0 for x,_ in jet) and p.y<-10
    a.flat(cube((p.x,p.y,.30),(.04,.04,.20)),C_('F5EEE2'))
    if not gate: bar(a,p+V((0,0,.50)),q+V((0,0,.50)),.05,C_('F5EEE2')); bar(a,p+V((0,0,.31)),q+V((0,0,.31)),.03,RAILG,.20)
    if i%2==0: w.flat(cube((p.x,p.y,.56),(.07,.07,.05)),LEDW)
# drive in front of the arch with a round fountain
def oval(cx,cy,ax,ay,m=48): return [(cx+ax*math.cos(2*math.pi*i/m),cy+ay*math.sin(2*math.pi*i/m)) for i in range(m)]
ASP=C_('6A6478'); prism(a,oval(0,-10.4,8.8,3.15),.10,.16,C_('F1E7D5'),C_('F1E7D5')); prism(a,oval(0,-10.4,8.5,2.9),.14,.175,ASP,ASP); prism(a,oval(0,-10.4,5.4,1.45),.17,.30,C_('F1E7D5'),GRN); prism(a,oval(0,-10.4,2.3,1.12),.30,.46,SLAB,SLAB); prism(a,oval(0,-10.4,2.05,.92),.44,.48,POOL,POOL)
for i in range(16): t=2*math.pi*i/16; b=V((1.75*math.cos(t),-10.4+.74*math.sin(t),.46)); c=V((.55*math.cos(t),-10.4+.22*math.sin(t),.46)); m=(b+c)/2+V((0,0,1.05)); a.solid(tube([b,m,c],[.045,.035,.05],seg=5,sub=4,caps=1),C_('EAFBFF'))
a.solid(tube([(0,-10.4,.4),(0,-10.4,2.3)],[.10,.03],seg=7,sub=2,caps=1),C_('F4FEFF')); [w.solid(ellipsoid((3.6*math.cos(t),-10.4+1.25*math.sin(t),.36),(.09,.09,.07),seg=8,rings=5),LEDW) for t in [2*math.pi*i/14 for i in range(14)]]
for i in range(20): t=2*math.pi*(i+.5)/20; c=V((4.6*math.cos(t),-10.4+1.2*math.sin(t),.40)); a.solid(ellipsoid(c,(.36,.20,.17),seg=9,rings=6),C_('E46A8E') if i%2 else C_('F3B64A'))
[a.flat(cube((6.95*math.cos(t),-10.4+2.2*math.sin(t),.18),(.22,.05,.005),rz(math.degrees(math.atan2(2.2*math.cos(t),-6.95*math.sin(t))))),W) for t in [2*math.pi*i/26 for i in range(26)]]
# gardens: lawns with a hedge round them, paths between, sunshades like the white sails on the terrace
def bed(poly,flower):
    prism(a,poly,.10,.24,C_('F1E7D5'),C_('F1E7D5')); q=inset(poly,.16); prism(a,q,.20,.30,GRND,GRN); per=sum(math.dist(p,r) for p,r in zip(q,q[1:]+q[:1])); m=int(per/.75)
    for i in range(m): p,t=along(inset(poly,.42),per*.96*i/m); a.solid(ellipsoid((p.x,p.y,.40),(.34,.26,.20),seg=8,rings=5),flower if i%5==2 else GRND if i%2 else mix(GRN,GRND,.5))
for s in (1,-1):
    for x0,x1,y0,y1 in ((10.4,16.4,-12.3,-9.0),(17.8,24.6,-12.3,-9.0)): cx,cy,hx,hy=(x0+x1)/2,(y0+y1)/2,(x1-x0)/2,(y1-y0)/2; bed([(s*cx+x,cy+y) for x,y in rrect(hx,hy,1.1,4)],C_('E46A8E') if x0<12 else C_('F3B64A'))
    bed([(s*28.0+x,-2.8+y) for x,y in rrect(1.15,6.0,1.0,4)],C_('E46A8E'))
    for x in (9.6,11.2,12.8,14.4,16.0,19.0,20.6,22.2,23.8):
        c=V((s*x,-13.55,.12)); a.solid(cyl(c,c+V((0,0,.86)),.035,.03,6),SLAB); q=[c+V((dx*.68,dy*.55,1.04)) for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))]; m=c+V((0,0,.80)); [a.two(([q[i],q[(i+1)%4],m],[(0,1,2)]),mix(W,C_('F1E3D0'),.4*(i%2))) for i in range(4)]; w.solid(ellipsoid(m+V((0,0,.02)),(.07,.07,.05),seg=6,rings=4),LEDW)
        for dx in (-.34,.34): a.flat(cube(c+V((dx,0,.12)),(.15,.20,.07)),C_('B98A5E')); a.flat(cube(c+V((dx*1.4,0,.24)),(.035,.20,.11)),C_('B98A5E'))
# piers for the boats
for x,wd in jet:
    y0,y1=-15.6,-25.2; a.flat(cube((x,(y0+y1)/2,-.02),(wd*.5,(y0-y1)/2,.09)),lambda c:C_('B58A62')); a.flat(cube((x,y1+.7,-.015),(wd*1.7,.75,.09)),C_('B58A62'))
    for i in range(24): a.flat(cube((x,y0+(y1-y0)*(i+.5)/24,.075),(wd*.5,.03,.006)),C_('8A6242'))
    for i in range(6): yy=y0+(y1-y0)*(i+.35)/6; [a.solid(cyl((x+q*wd*.52,yy,-2.4),(x+q*wd*.52,yy,.42),.13,.12,8),C_('EDE3D2')) for q in (-1,1)]; [w.flat(cube((x+q*wd*.52,yy,.47),(.10,.10,.05)),LEDW) for q in (-1,1)]
# ================================================================ motor yacht for the piers
a=new('Yacht'); H_=[]; WH=C_('FBFAF6'); NV=C_('2C3A5E'); GLD=C_('2B3C4E')
for i in range(17): t=i/16; y=-4.6+9.2*t; b=1.12*min(1,(t*2.6+.02))**.62*(1-.10*sm(.6,1,t)); sh=1.02+.62*(1-t)**2.2; H_.append([V((q*b*k,y-(1.0*(1-t)**3 if k>.95 else 0),z)) for q,k,z in ((-1,1,sh),(-1,.97,.55),(-1,.74,.05),(-1,.35,-.35),(1,0,-.45),(1,.35,-.35),(1,.74,.05),(1,.97,.55),(1,1,sh))])
m=9; vs=[p for r in H_ for p in r]; fs=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(16) for j in range(m-1)]; a.two((vs,fs),lambda p:NV if p.z<.12 else C_('C9A45A') if p.z<.18 else WH); a.two(([r[0]*.99+V((0,0,-.03)) for r in H_]+[r[8]*.99+V((0,0,-.03)) for r in H_],[(i,i+1,18+i,17+i) for i in range(16)]),C_('C79C68')); a.two((H_[-1],[tuple(range(m))]),WH)
def cabin(y0,y1,z0,z1,b0,b1,sl,col,glass=None):
    P=[[V((q*b0,y0,z0)),V((q*b0,y1,z0)),V((q*b1,y1-.12,z1)),V((q*b1,y0+sl,z1))] for q in (-1,1)]; [face(a,p,(q,0,.2),col) for p,q in zip(P,(-1,1))]; face(a,[P[0][0],P[1][0],P[1][3],P[0][3]],(0,-1,.4),glass or col); face(a,[P[0][1],P[1][1],P[1][2],P[0][2]],(0,1,.1),glass or col); face(a,[P[0][2],P[1][2],P[1][3],P[0][3]],(0,0,1),WH)
    if glass: [face(a,[P[i][0].lerp(P[i][3],.30)+V((q*.02,.25,0)),P[i][1].lerp(P[i][2],.30)+V((q*.02,-.25,0)),P[i][1].lerp(P[i][2],.82)+V((q*.02,-.30,0)),P[i][0].lerp(P[i][3],.82)+V((q*.02,.12,0))],(q,0,.2),glass) for i,q in enumerate((-1,1))]
cabin(-2.0,2.9,1.02,1.86,.88,.74,1.1,WH,GLD); a.flat(cube((0,.75,1.90),(.86,2.45,.045)),WH); cabin(-.5,2.0,1.94,2.50,.60,.50,.6,WH,GLD); a.flat(cube((0,.9,2.53),(.62,1.35,.04)),WH); [bar(a,(q*.45,1.7,2.5),(q*.25,1.9,3.15),.06,WH) for q in (-1,1)]; a.flat(cube((0,1.9,3.17),(.42,.12,.04)),WH); a.solid(ellipsoid((0,1.9,3.32),(.16,.16,.15),seg=10,rings=7),WH)
for q in (-1,1): P=[V((q*(abs(H_[i][8].x)-.06),H_[i][8].y+(.15 if i else .3),H_[i][8].z+.34)) for i in range(0,9)]; [bar(a,p,r,.03,C_('D5DEE6')) for p,r in zip(P,P[1:])]; [bar(a,p-V((0,0,.34)),p,.03,C_('D5DEE6')) for p in P]
a.flat(cube((0,4.75,.42),(.85,.30,.05)),C_('C79C68'))

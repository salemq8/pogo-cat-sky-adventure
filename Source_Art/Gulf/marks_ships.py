"""Wooden ships of the Gulf, built after photographs of Kuwaiti and Qatari booms: pointed at both ends, a long raking stem with a painted head, the rudder hung outside.
SH_Boom    under full sail, two masts
SH_Rest    at anchor: yards lowered along the deck with the sails rolled up, awning, strings of lamps, a rowing boat alongside
SH_Fisher  small fishing boat: wheelhouse, traps, nets, buoys, a red-brown sail
Parts: '' painted wood, _Fine ropes, spindles and other thin things that go away far off, _Fac planks (facade shader, style wood, knob 1), _Win lamps, _Cloth sails and pennants (UV x = how far it waves in metres, y = phase), _Foam the ring in the water.
Forward is -Y, the water stands at z = 0.  Plain sterns on purpose: no carving, no eye."""
from fkit import *
ST.update(metal=14,suite=15)
WHT=C_('F6F0E4'); TURQ=C_('2FA9AC'); BLUE=C_('2F6FB8'); RED=C_('C6402F'); BLK=C_('2B2530'); ROPE=C_('DCC79E'); ROPED=C_('A98F66'); IRON=C_('4B4650'); BRASS=C_('E0A93C'); LAMP=C_('FFB964'); CREAM=C_('F5E9CD'); CREAMD=C_('E8D6AE'); SEAM=C_('C9B184')
PL=('wood',1); DK=('wood',2)
lerp=lambda a,b,t:a+(b-a)*t
class Hull:
    """Strakes run from the stem to the stern post. t = 0 bow .. 1 stern, v = 0 keel .. 1 rail."""
    def __init__(s,foot,bow,heel,stern,keel,fore,amid,aft,beam,tm=.53):
        s.foot,s.bow,s.heel,s.stern,s.keel,s.fore,s.amid,s.aft,s.beam,s.tm=foot,bow,heel,stern,keel,fore,amid,aft,beam,tm
        c=catmull([V((w*beam,keel+(amid-keel)*h,0)) for w,h in ((.05,0),(.36,.045),(.68,.17),(.88,.38),(.97,.64),(1,1))],8); L=[0]
        for a,b in zip(c,c[1:]): L.append(L[-1]+(b-a).length)
        s.c=c; s.L=[x/L[-1] for x in L]
    def mid(s,v):
        v=max(0,min(1,v))
        for i in range(len(s.c)-1):
            if v<=s.L[i+1]: k=(v-s.L[i])/max(1e-9,s.L[i+1]-s.L[i]); q=s.c[i].lerp(s.c[i+1],k); return q.x,q.y
        return s.c[-1].x,s.c[-1].y
    def p(s,t,v,side=1,out=0):
        w,z=s.mid(v); zs,ze=lerp(s.keel,s.fore,v),lerp(s.keel,s.aft,v); y=lerp(lerp(s.foot,s.bow,v),lerp(s.heel,s.stern,v),t)
        if t<s.tm: a=1-t/s.tm; z+=(zs-z)*a**2.3; w*=max(0,math.sin(math.pi/2*(1-a)))**lerp(1.35,.74,v)
        else: a=(t-s.tm)/(1-s.tm); z+=(ze-z)*a**2.1; w*=max(0,math.sin(math.pi/2*(1-a)))**lerp(1.55,.62,v)
        q=V((side*w,y,z))
        if out: q+=s.nrm(t,v,side)*out
        return q
    def nrm(s,t,v,side=1):
        t=max(.02,min(.98,t)); v=max(.04,min(.97,v)); n=(s.p(t+.01,v,side)-s.p(t-.01,v,side)).cross(s.p(t,v+.02,side)-s.p(t,v-.02,side)).normalized(); return n if n.x*side>0 else -n
    def at(s,t,z):
        """v where the skin passes the height z."""
        a,b=0,1
        for _ in range(26):
            m=(a+b)/2
            if s.p(t,m).z<z: a=m
            else: b=m
        return a
def slab(g,poly,hx,col,x=0,rim=None):
    """Board cut out of the YZ plane, hx = half its thickness."""
    from mathutils.geometry import tessellate_polygon
    P=[V((0,y,z)) for y,z in poly]; n=len(P); area=sum(P[i].y*P[(i+1)%n].z-P[(i+1)%n].y*P[i].z for i in range(n)); P=P if area>0 else P[::-1]; T=tessellate_polygon([P]); X=V((1,0,0))
    for s in (1,-1): [face(g,[P[i]+X*(x+s*hx) for i in t],(s,0,0),col) for t in T]
    for i in range(n): a,b=P[i],P[(i+1)%n]; face(g,[a+X*(x-hx),b+X*(x-hx),b+X*(x+hx),a+X*(x+hx)],(b-a).cross(X)*-1 if ((b-a).cross(X)*-1).dot((a+b)/2-sum(P,V())/n)>0 else (b-a).cross(X),rim or col)
def rope(g,a,b,r=.015,sag=0,n=1,col=ROPE):
    """Three sided line, hanging through by sag."""
    a,b=V(a),V(b); P=[a.lerp(b,i/n)-V((0,0,sag*4*(i/n)*(1-i/n))) for i in range(n+1)]; d=(b-a).normalized(); u=d.cross(V((0,0,1))); u=(u if u.length>.05 else V((1,0,0))).normalized(); w=u.cross(d); vs=[p+(u*math.cos(k*2.0944+.5)+w*math.sin(k*2.0944+.5))*r for p in P for k in range(3)]; fs=[(3*i+k,3*i+(k+1)%3,3*i+3+(k+1)%3,3*i+3+k) for i in range(n) for k in range(3)]; q=(vs[1]-vs[0]).cross(vs[4]-vs[0]); m=(vs[0]+vs[4])/2-(P[0]+P[1])/2; g.raw((vs,fs if q.dot(m)>0 else [f[::-1] for f in fs]),col); return P
def spar(g,pts,rs,col,seg=9,sub=5,caps=1): g.solid(tube([V(p) for p in pts],rs,seg=seg,sub=sub,caps=caps),col)
def ringon(g,a,d,r,h,col,seg=9): d=V(d).normalized(); a=V(a); g.solid(cyl(a-d*h/2,a+d*h/2,r,r,seg),col)
def block(g,c,k=1): g.solid(ellipsoid(V(c),(.045*k,.07*k,.10*k),seg=8,rings=6),C_('7A4A2B')); g.flat(cube(V(c),(.052*k,.022*k,.022*k)),IRON)
def barrel(g,c,r,h,col,rot=None):
    c=V(c); R=rot or Matrix.Identity(3); pr=[(r*.80,0),(r*.95,h*.22),(r,h*.5),(r*.95,h*.78),(r*.80,h),(r*.68,h),(r*.66,h*.94),(.005,h*.94)]
    for i,((r0,z0),(r1,z1)) in enumerate(zip(pr,pr[1:])): n=12; vs=[c+R@V((q*math.cos(2*math.pi*j/n),q*math.sin(2*math.pi*j/n),z)) for q,z in ((r0,z0),(r1,z1)) for j in range(n)]; fs=[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]; g.raw((vs,fs),col if i not in (1,2) else mix(col,W,.08))
    for z in (.20,.80): q=r*(.955); n=12; vs=[c+R@V((q*1.03*math.cos(2*math.pi*j/n),q*1.03*math.sin(2*math.pi*j/n),h*z+e)) for e in (-.025,.025) for j in range(n)]; g.raw((vs,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]),IRON)
def sack(g,c,k,col,a=0): g.solid(ellipsoid(V(c)+V((0,0,.15*k)),(.27*k,.19*k,.16*k),rz(a),seg=10,rings=7),col); g.solid(ellipsoid(V(c)+rz(a)@V((.27*k,0,.17*k)),(.06*k,.05*k,.05*k),seg=6,rings=4),mix(col,(0,0,0),.25))
def coil(g,c,r,h=3,col=ROPE):
    for k in range(h): c2=V(c)+V((0,0,.03+.055*k)); q=r*(1-.10*k); n=12; g.solid(torus(c2,q,.034,n,5),mix(col,ROPED,.35*(k%2)))
def torus(c,r,w,n=14,m=6,ax=None):
    c=V(c); R=ax or Matrix.Identity(3); vs=[c+R@V(((r+w*math.cos(b))*math.cos(a),(r+w*math.cos(b))*math.sin(a),w*math.sin(b))) for a in [2*math.pi*i/n for i in range(n)] for b in [2*math.pi*j/m for j in range(m)]]; return vs,[(i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m) for i in range(n) for j in range(m)]
def fender(g,h,t,z,side,r=.21):
    """A ring of rope that hangs outside against the quay."""
    v=h.at(t,z); c=h.p(t,v,side,.075); n=h.nrm(t,v,side); q=V((0,0,1)).cross(n).normalized(); u=n.cross(q); R=Matrix((q,u,n)).transposed(); vs,fs=torus(c,r,.07,16,6,R); m=6
    for i in range(16): g.solid(([vs[k] for k in list(range(i*m,i*m+m))+[((i+1)%16)*m+j for j in range(m)]],[(j,m+j,m+(j+1)%m,(j+1)%m) for j in range(m)]),ROPE if i%4 else C_('8E6F48'))
    rope(g,c+u*r,h.p(t,1,side,.03),.014)
def gull(g,c,a=0,k=1):
    c=V(c); R=rz(a); P=lambda x,y,z:c+R@V((x*k,y*k,z*k)); E=lambda x,y,z,s,col,rot=None: g.solid(ellipsoid(P(x,y,z),tuple(q*k for q in s),R@(rot or Matrix.Identity(3)),seg=9,rings=6),col)
    E(0,0,.17,(.075,.15,.075),W,rx(-12)); E(0,-.13,.28,(.050,.055,.050),W); [E(s*.062,.04,.18,(.022,.16,.055),C_('A9B2C0'),rx(-10)) for s in (1,-1)]; E(0,.19,.165,(.035,.07,.014),C_('4B4650')); g.solid(cyl(P(0,-.17,.275),P(0,-.245,.262),.015*k,.004*k,5),C_('F0A030')); [g.flat(cube(P(s*.03,.0,.05),(.006*k,.006*k,.05*k)),C_('F0A030')) for s in (1,-1)]; [g.flat(cube(P(s*.043,-.155,.295),(.006*k,.008*k,.008*k)),BLK) for s in (1,-1)]
def lantern(g,w,c,k=1): c=V(c); g.solid(cyl(c+V((0,0,.10*k)),c+V((0,0,.17*k)),.075*k,.02*k,6),BRASS); g.solid(cyl(c-V((0,0,.12*k)),c-V((0,0,.09*k)),.06*k,.07*k,6),BRASS); w.solid(ellipsoid(c,(.055*k,.055*k,.10*k),seg=8,rings=6),LAMP)
def bulb(w,c,col,r=.05): w.solid(ellipsoid(V(c),(r,r,r*1.3),seg=7,rings=5),col)
def lamps(g,w,a,b,sag,step,pal,k0=0,r=.05):
    n=max(3,int((V(b)-V(a)).length/step)); P=rope(g,a,b,.010,sag,n,C_('5A4A4A')); [bulb(w,p-V((0,0,.06)),pal[(i+k0)%len(pal)],r) for i,p in enumerate(P[1:-1])]
# ------------------------------------------------------------------------------------------------ the hull with everything that belongs to it
def body(h,a,f,wood,dark,band,line,N=13,head=None,zw=.10,drop=.52,poop=.66,tone=1,ts=None,trim=C_('D9A566')):
    """Skin, posts, rudder, rails, decks. Returns the heights of the decks."""
    ts=ts or [.0,.012,.03,.055,.09,.13,.18,.235,.295,.355,.415,.475,.535,.595,.655,.71,.765,.815,.86,.90,.935,.965,.985,1.0]; VB=.885
    for s in (1,-1):
        vp=[h.at(t,zw) for t in ts]; C0=V((0,-.3,.4)); wc=lambda p:mix(dark,wood,sm(zw-.1,h.amid*.95,p.z))
        lo=[[h.p(t,lerp(.30*vp[j],vp[j],i/4),s) for j,t in enumerate(ts)] for i in range(5)]; f.grid(lo,[[p.y for p in r] for r in lo],[[lerp(.30*vp[j],vp[j],i/4)*N for j in range(len(ts))] for i in range(5)],lambda p:mix(C_('C9C3BB'),WHT,sm(-.25,.02,p.z)),PL,C0)
        up=[[h.p(t,lerp(vp[j],VB,i/8),s) for j,t in enumerate(ts)] for i in range(9)]; f.grid(up,[[p.y for p in r] for r in up],[[lerp(vp[j],VB,i/8)*N for j in range(len(ts))] for i in range(9)],wc,PL,C0)
        bd=[[h.p(t,v,s,.012) for t in ts] for v in (VB,1.0)]; f.grid(bd,[[p.y for p in r] for r in bd],[N*VB,N*VB+1],band,PL,C0)
        # thin painted line on the water, rubbing strakes, cap rail
        wl=[h.p(t,vp[j],s,.006) for j,t in enumerate(ts)]; a.raw(ribb(wl,[h.p(t,min(1,h.at(t,zw+.06)),s,.006) for t in ts],s),line)
        rail(a,[h.p(t,VB,s,.02) for t in ts[1:-1]],[h.nrm(t,VB,s) for t in ts[1:-1]],.085,.055,mix(dark,(0,0,0),.25),False); rail(a,[h.p(t,.70,s,.0) for t in ts[1:-1]],[h.nrm(t,.70,s) for t in ts[1:-1]],.05,.04,mix(dark,(0,0,0),.12),False)
        rail(a,[h.p(t,1,s) for t in ts],V((0,0,1)),.15,.065,trim,False)
        # inside of the bulwark with the heads of the ribs
        zd=[h.p(t,1).z-drop for t in ts]; ins=[[h.p(t,lerp(h.at(t,zd[j]),1,i/2),s,-.07) for j,t in enumerate(ts[2:-1],2)] for i in range(3)]; f.grid(ins,[[p.y for p in r] for r in ins],[[lerp(h.at(t,zd[j]),1,i/2)*N for j,t in enumerate(ts[2:-1],2)] for i in range(3)],mix(wood,C_('E2B27C'),.35),DK,V((s*40,0,.6)))
        for k in range(13): t=.15+.50*k/12; v0=h.at(t,h.p(t,1).z-drop); bar(a,h.p(t,v0,s,-.125),h.p(t,.99,s,-.115),.055,mix(dark,wood,.4),.06,h.nrm(t,.95,s))
    # main deck and quarter deck: boards run lengthwise
    def deck(t0,t1,dz,m,col):
        T=[lerp(t0,t1,i/m) for i in range(m+1)]; R=[]
        for t in T: z=h.p(t,1).z+dz; w=max(.03,h.p(t,min(1,h.at(t,z))).x-.05); y=h.p(t,1).y; R.append([V((w*q,y,z)) for q in (-1,-.5,0,.5,1)])
        f.grid(R,[[p.y for p in r] for r in R],[[p.x/.17+20 for p in r] for r in R],col,DK,V((0,0,-30))); return R
    deck(.05,poop+.01,-drop,14,C_('D2A56F')); Q=deck(poop,.985,.02,10,C_('DDB27C'))
    # step up to the quarter deck: a wall with a door and two windows
    y=Q[0][0].y; w=Q[0][-1].x; z1=Q[0][0].z; z0=z1-drop-.02; f.face([(-w,y,z0),(w,y,z0),(w,y,z1),(-w,y,z1)],(0,-1,0),mix(wood,C_('E2B27C'),.2),DK,1,.17,(0,y,z0)); face(a,[(-.22,y-.012,z0),(.22,y-.012,z0),(.22,y-.012,z1-.10),(-.22,y-.012,z1-.10)],(0,-1,0),C_('3A2418')); bar(a,(-w,y-.02,z1-.02),(w,y-.02,z1-.02),.07,trim,.09)
    # stem: a long straight timber with a painted head
    d=V((0,h.bow-h.foot,h.fore-h.keel)).normalized(); e=V((0,-d.z,d.y)); S0=V((0,h.foot,h.keel)); LS=(V((0,h.bow,h.fore))-S0).length; HD=1.22
    def stem(l0,l1,w0,w1,col,th=.085): P=[S0+d*l0+e*.0-e*w0*.35,S0+d*l0+e*w0*.65,S0+d*l1+e*w1*.65,S0+d*l1-e*w1*.35]; slab(a,[(p.y,p.z) for p in P],th,col)
    lw=(zw-h.keel)/d.z; stem(-.12,lw,.30,.30,WHT); stem(lw,LS,.30,.32,mix(wood,dark,.45)); stem(LS,LS+HD*.62,.32,.40,mix(wood,dark,.35)); stem(LS+HD*.62,LS+HD*.70,.41,.42,WHT,.092); head=head or band; stem(LS+HD*.70,LS+HD*.80,.42,.43,head,.092); stem(LS+HD*.80,LS+HD*.86,.43,.43,WHT,.092)
    c=S0+d*(LS+HD*.86); w_=.43; hp=[c-e*w_*.35]+[c+e*(w_*.15+w_*.5*math.cos(t))+d*(w_*.62*math.sin(t)) for t in [math.pi*i/8 for i in range(9)]][::-1]; slab(a,[(p.y,p.z) for p in hp],.085,head); tip=c+d*w_*.6
    # stern post and rudder with its irons
    d2=V((0,h.stern-h.heel,h.aft-h.keel)).normalized(); e2=V((0,d2.z,-d2.y)); H0=V((0,h.heel,h.keel)); L2=(V((0,h.stern,h.aft))-H0).length; lw2=(zw-h.keel)/d2.z
    def post(l0,l1,b0,b1,col,th=.075): P=[H0+d2*l0+e2*b0,H0+d2*l0+e2*b1,H0+d2*l1+e2*b1,H0+d2*l1+e2*b0]; slab(a,[(p.y,p.z) for p in P],th,col)
    post(-.1,lw2,-.10,.13,WHT); post(lw2,L2+.42,-.10,.13,mix(wood,dark,.45)); post(L2+.42,L2+.50,-.11,.14,WHT,.082); post(L2+.50,L2+.62,-.11,.14,head,.082)
    def rud(l,b): p=H0+d2*l+e2*b; return (p.y,p.z)
    slab(a,[rud(-.06,.16),rud(-.06,.82),rud(lw2*.6,.86),rud(lw2,.80),rud(lw2,.16)],.05,WHT); slab(a,[rud(lw2,.16),rud(lw2,.80),rud(lw+.35 if lw+.35<L2 else L2*.6,.58),rud(L2*.92,.44),rud(L2+.34,.40),rud(L2+.34,.16)],.05,mix(wood,trim,.25))
    for l in (lw2+.14,L2*.72,L2+.12): p=H0+d2*l; bar(a,p-e2*.12,p+e2*.42,.18,IRON,.05,d2)
    # keel
    slab(a,[(h.foot-.02,h.keel),(h.heel+.02,h.keel),(h.heel+.02,h.keel-.10),(h.foot+.06,h.keel-.10)],.07,WHT)
    return dict(tip=tip,d=d,e=e,post=H0+d2*(L2+.62),Q=Q,qz=z1,dz=lambda t:h.p(t,1).z-drop,qy=y)
def ribb(A,B,side):
    vs=[p for q in zip(A,B) for p in q]; fs=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(A)-1)]; m=len(A)//2*2; q=(vs[m+1]-vs[m]).cross(vs[m+3]-vs[m]); return vs,(fs if q.x*side>0 else [t[::-1] for t in fs])
def fence(h,a,fi,t0,t1,hi,col,post,every=.17,both=(1,-1),mid=None):
    """Railing above the gunwale: turned posts, a hand rail, bigger posts now and then."""
    for s in both:
        T=[lerp(t0,t1,i/18) for i in range(19)]; P=[h.p(t,1,s,-.01)+V((0,0,.065)) for t in T]; rail(a,[p+V((0,0,hi)) for p in P],V((0,0,1)),.10,.055,col,True); L=[0]
        for p,q in zip(P,P[1:]): L.append(L[-1]+(q-p).length)
        n=max(2,int(L[-1]/every))
        for i in range(n+1):
            x=L[-1]*i/n; j=0
            while j<len(L)-2 and x>L[j+1]: j+=1
            p=P[j].lerp(P[j+1],(x-L[j])/max(1e-6,L[j+1]-L[j])); big=i%6==0; r=.036 if big else .020
            if big: a.flat(cube(p+V((0,0,hi/2+.03)),(r,r,hi/2+.05)),post)
            else: fi.solid(tube([p,p+V((0,0,hi*.35)),p+V((0,0,hi*.7)),p+V((0,0,hi))],[r*.8,r*1.35,r*.8,r*.9],seg=5,sub=1,caps=0),mid or WHT)
def mast(a,foot,top,r0,r1,band,truck=True):
    foot,top=V(foot),V(top); d=(top-foot).normalized(); spar(a,[foot,foot.lerp(top,.5),top],[r0,(r0+r1)*.55,r1],C_('B98350'),10,4); L=(top-foot).length
    for k,c in ((.05,IRON),(.60,WHT),(.625,band),(.65,WHT),(.93,IRON),(.965,WHT)): ringon(a,foot.lerp(top,k),d,lerp(r0,r1,k)*1.13,.10 if k<.9 else .07,c,10)
    [a.flat(cube(top-d*.34+V((q*r1*1.05,0,0)),(r1*.28,r1*1.55,.15)),C_('8A5430')) for q in (1,-1)]; a.solid(cyl(top-d*.34+V((-r1*1.45,0,.05)),top-d*.34+V((r1*1.45,0,.05)),r1*.42,r1*.42,8),IRON)
    if truck: a.solid(ellipsoid(top+d*.06,(r1*1.15,r1*1.15,r1*.8),seg=10,rings=6),band); a.solid(cyl(top+d*.08,top+d*.42,.022,.012,5),BRASS)
    return d
def shrouds(h,a,head,ts,both=(1,-1),r=.016,low=.30):
    """Stays from the head of the mast to the rail, the lower part doubled round a block."""
    for s in both:
        for i,t in enumerate(ts): foot=h.p(t,1,s,.02)+V((0,0,.05)); m=foot.lerp(V(head),low); rope(a,V(head)-V((0,0,.10*i)),m,r); block(a,m); [rope(a,m-V((0,0,.05)),foot+V((0,q*.07,0)),r*.8) for q in (1,-1)]; a.solid(ellipsoid(foot+V((0,0,.10)),(.05,.06,.07),seg=7,rings=5),C_('7A4A2B'))
def yard(a,F_,P_,r,col=C_('A8713F'),lash=9):
    F_,P_=V(F_),V(P_); m=F_.lerp(P_,.46)+V((0,0,-.06)); spar(a,[F_,F_.lerp(P_,.22),m,F_.lerp(P_,.74),P_],[r*.45,r*.85,r,r*.72,r*.32],col,8,3); d=(P_-F_).normalized()
    for i in range(lash): k=.05+.90*i/(lash-1); ringon(a,F_.lerp(P_,k)+V((0,0,-.06*math.sin(math.pi*k))),d,r*(1.22-.62*abs(k-.45)),.12 if i%2 else .07,ROPE if i%2 else ROPED,8)
def sail(c,A,B,C,D,depth,n,m,pal,seam,wave=.03,patch=()):
    """A throat and D peak on the yard, B tack, C clew. n cloths side by side with a seam between them; it bellies towards +x."""
    A,B,C,D=V(A),V(B),V(C),V(D)
    def P(u,w):
        q=A.lerp(D,u).lerp(B.lerp(C,u)-V((0,0,.16*math.sin(math.pi*u))),w); q.y+=.22*u**4*math.sin(math.pi*w)*(D-C).length/6; q.x+=depth*(math.sin(math.pi*.80*w)**.9*math.sin(math.pi*u)**.75+.34*u**3*math.sin(math.pi*w)+.14*(1-u)**3*math.sin(math.pi*w)); return q
    def strip(u0,u1,col,lift=0): R=[[P(u0,j/m),P(u1,j/m)] for j in range(m+1)]; c.grid(R,[[wave*(j/m)**1.5*(.35+.65*math.sin(math.pi*x)) for x in (u0,u1)] for j in range(m+1)],[[x*2.2+j/m*.8 for x in (u0,u1)] for j in range(m+1)],col,'glass',V((-60,(A.y+C.y)/2,(A.z+C.z)/2)))
    sw=.055/n*1.0
    for i in range(n):
        u0,u1=i/n,(i+1)/n; k=pal[i%len(pal)]; strip(u0+sw,(u0+u1)/2,k); strip((u0+u1)/2,u1-sw,mix(k,W,.05));
        if i: strip(u0-sw,u0+sw,seam)
    strip(0,sw,seam); strip(1-sw,1,seam)
    for e in (.012,-.012):
        R=[[P(i/16,w_)+V((e,0,0)) for i in range(17)] for w_ in (.972,1)]; c.grid(R,[[(1 if e>0 else -1)*wave*w_**1.5*(.35+.65*math.sin(math.pi*i/16)) for i in range(17)] for w_ in (.972,1)],[[i/16*2.2+w_*.8 for i in range(17)] for w_ in (.972,1)],seam,'glass',V((-60*(1 if e>0 else -1),0,5)))
        for u0,u1,w0,w1,k in patch:
            for g,q,kk in ((0,1,mix(seam,(0,0,0),.12)),(.12,1.4,k)): U=[lerp(u0+(u1-u0)*g*.6,u1-(u1-u0)*g*.6,i/3) for i in range(4)]; X=[lerp(w0+(w1-w0)*g,w1-(w1-w0)*g,i/3) for i in range(4)]; c.grid([[P(x,y_)+V((e*q,0,0)) for x in U] for y_ in X],[[(1 if e>0 else -1)*wave*y_**1.5*(.35+.65*math.sin(math.pi*x)) for x in U] for y_ in X],[[x*2.2+y_*.8 for x in U] for y_ in X],kk,'glass',V((-60*(1 if e>0 else -1),0,5)))
    return P
def pennant(c,at,to,L,w0,w1,col,col2,wave=.14,n=9):
    """Long narrow flag that flies towards 'to'."""
    at,to=V(at),V(to).normalized(); up=V((0,0,1)); P=lambda x,q:at+to*(L*x)-up*(.22*L*x**1.6)+up*(q*lerp(w0,w1,x)); nn=to.cross(up)
    for q0,q1,k in ((-.5,-.17,col),(-.17,.17,col2),(.17,.5,col)): R=[[P(i/n,q) for i in range(n+1)] for q in (q0,q1)]; c.grid(R,[wave*(i/n) for i in range(n+1)],[[-1.5*i/n for i in range(n+1)]]*2,k,'glass',at-nn*50)
def foam(h,fo,zw=.0,n=26,out=.55):
    ts=[i/n for i in range(n+1)]
    for s in (1,-1): I=[h.p(t,h.at(t,zw),s) for t in ts]; O_=[p+V((h.nrm(t,.5,s).x,h.nrm(t,.5,s).y,0)).normalized()*out*(.55+.45*math.sin(math.pi*t))*(1+.28*math.sin(t*31+s)+.16*math.sin(t*67))+V((0,(-.25 if t<.04 else .45 if t>.96 else 0),0)) for p,t in zip(I,ts)]; I=[V((p.x*.80,p.y,0)) for p in I]; O_=[V((p.x,p.y,0)) for p in O_]; fo.grid([I,O_],[[.5]*(n+1)]*2,[[.55]*(n+1),[1.0]*(n+1)],W,('suite',15),V((0,0,-50)))
def gems(h,a,T,n,col,v0=.905,v1=.985):
    """A row of small painted diamonds on the band under the rail."""
    for s in (1,-1):
        for k in range(n):
            t=lerp(T[0],T[1],k/(n-1)); vm=(v0+v1)/2; d=.0085; face(a,[h.p(t-d,vm,s,.028),h.p(t,v0,s,.028),h.p(t+d,vm,s,.028),h.p(t,v1,s,.028)],h.nrm(t,vm,s),col)
def wheel(a,c,r=.27):
    c=V(c); R=rx(80); a.solid(torus(c,r,.022,18,5,R),C_('8A5430')); a.solid(torus(c,r*.62,.014,14,4,R),C_('8A5430')); [bar(a,c,c+R@V((math.cos(q)*r*1.28,math.sin(q)*r*1.28,0)),.026,C_('B9824C')) for q in [math.pi/4*k for k in range(8)]]; a.solid(ellipsoid(c,(.05,.05,.05),seg=8,rings=6),BRASS); a.flat(cube(c+V((0,.14,-r*.95)),(.06,.07,r*1.05)),C_('6E4327'))
def grapnel(a,c,L=.62,rot=None):
    c=V(c); R=rot or Matrix.Identity(3); a.solid(cyl(c,c+R@V((0,0,L)),.030,.024,6),IRON); a.solid(torus(c+R@V((0,0,L+.05)),.055,.016,10,5,R@rx(90)),IRON); [a.solid(tube([c,c+R@V((math.cos(q)*.16,math.sin(q)*.16,.02)),c+R@V((math.cos(q)*.27,math.sin(q)*.27,.16))],[.028,.026,.010],seg=6,sub=2),IRON) for q in [math.pi/2*k+.4 for k in range(4)]]
def hatch(a,f,c,hx,hy,col): c=V(c); a.flat(cube(c+V((0,0,.08)),(hx,hy,.08)),mix(col,(0,0,0),.25)); f.face([c+V((x*(hx-.06),y*(hy-.06),.166)) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))],(0,0,1),C_('B98350'),('wood',8),.26,.26)
def windlass(a,c,w): c=V(c); a.solid(cyl(c+V((-w,0,.26)),c+V((w,0,.26)),.075,.075,8),C_('A06A3C')); [a.flat(cube(c+V((s*w,0,.18)),(.05,.10,.18)),C_('7A4A2B')) for s in (1,-1)]; [ringon(a,c+V((x,0,.26)),(1,0,0),.092,.16,ROPE,8) for x in (-w*.45,w*.45)]; [bar(a,c+V((x,0,.26)),c+V((x,.16,.52)),.03,C_('B98350')) for x in (-w*.8,w*.8)]
def bitts(h,a,ts,hgt=.42,col=C_('8A5430')):
    for t in ts:
        for s in (1,-1): p=h.p(t,1,s,-.06); a.flat(cube(p+V((0,0,hgt*.5)),(.05,.06,hgt*.5+.01)),col); a.flat(cube(p+V((0,0,hgt+.01)),(.06,.07,.025)),WHT); ringon(a,p+V((0,0,hgt*.45)),(0,0,1),.082,.09,ROPE,8)
def dinghy(a,f,c,k,yaw,wood,band,roll=0,inside=True,flip=False):
    """The ship's rowing boat."""
    h=Hull(-.95,-1.42,1.05,1.30,-.16,.44,.26,.36,.42); R=rz(yaw)@ry(roll)@(rx(180) if flip else Matrix.Identity(3)); M=lambda p:V(c)+R@(p*k); ts=[0,.03,.08,.16,.28,.40,.52,.64,.76,.87,.95,1]
    for s in (1,-1):
        rows=[[M(h.p(t,v,s)) for t in ts] for v in (.05,.35,.62,.82)]; f.grid(rows,[[t*2.6 for t in ts]]*4,[0,2,4,5],wood,PL,M(V((0,0,.12)))); rows=[[M(h.p(t,v,s,.006)) for t in ts] for v in (.82,1)]; f.grid(rows,[[t*2.6 for t in ts]]*2,[5,6],band,PL,M(V((0,0,.12)))); rail(a,[M(h.p(t,1,s)) for t in ts],R@V((0,0,1)),.05*k,.03*k,C_('E2B27C'),False)
        if inside: rows=[[M(h.p(t,v,s,-.02)) for t in ts[1:-1]] for v in (.25,.62,1)]; f.grid(rows,[[t*2.6 for t in ts[1:-1]]]*3,[0,2,4],C_('C99A62'),DK,M(V((s*20,0,.2))))
    if inside: cap(a,[M(V((h.p(t,.42,s).x-.02 if s>0 else h.p(t,.42,s).x+.02,h.p(t,.42,s).y,.02))) for s,T in ((1,ts[1:-1]),(-1,ts[1:-1][::-1])) for t in T],C_('B98350')); [bar(a,M(V((-.36,y,.17))),M(V((.36,y,.17))),.13*k,C_('E2B27C'),.03*k) for y in (-.35,.25,.75)]
def trap(a,f,c,r,rot=None,col=C_('B9B3AA')):
    """Fish trap: a dome of woven wire with a round mouth."""
    c=V(c); R=rot or Matrix.Identity(3); n=12; pr=[(r*math.cos(q),r*1.02*math.sin(q)) for q in [math.pi/2*i/5 for i in range(6)]]; rows=[[c+R@V((max(.01,x)*math.cos(2*math.pi*j/n),max(.01,x)*math.sin(2*math.pi*j/n),z)) for j in range(n+1)] for x,z in pr]; f.grid(rows,[j*.75 for j in range(n+1)],[i*.9 for i in range(6)],col,('wood',8),c+R@V((0,0,.05))); a.solid(torus(c+R@V((0,0,.02)),r,.024,14,5,R),mix(col,(0,0,0),.35)); m=c+R@V((0,-r*.86,r*.40)); a.solid(torus(m,r*.30,.022,10,5,R@rx(68)),mix(col,W,.3)); q=R@V((0,-math.sin(math.radians(68)),math.cos(math.radians(68)))); face(a,[m+(R@rx(68))@V((r*.29*math.cos(2*math.pi*k/10),r*.29*math.sin(2*math.pi*k/10),.01)) for k in range(10)],q,C_('2E2A30'))
def buoy(a,c,r,col): a.solid(ellipsoid(V(c),(r,r,r*1.12),seg=10,rings=7),lambda p,z=V(c).z:WHT if abs(p.z-z)<r*.28 else col); a.solid(cyl(V(c)+V((0,0,r)),V(c)+V((0,0,r*1.45)),r*.22,r*.18,6),BLK)
def crate(a,c,h,col,fill=None,rot=0):
    c=V(c); R=rz(rot); x,y,z=h
    for s in (1,-1): a.flat(cube(c+R@V((s*x,0,z)),(.022,y,z),R),col); a.flat(cube(c+R@V((0,s*y,z)),(x,.022,z),R),col)
    face(a,[c+R@V((i*x,j*y,z*1.35)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],(0,0,1),mix(col,(0,0,0),.4))
    if fill: rn=random.Random(int(c.y*97)); [a.solid(ellipsoid(c+R@V(((rn.random()-.5)*x*1.5,(rn.random()-.5)*y*1.5,z*1.45)),(.055,.15,.035),R@rz(rn.random()*60-30),seg=8,rings=5),mix(fill,W,rn.random()*.5)) for _ in range(9)]
def awning(h,a,f,w,t0,t1,hi,pal,posts=4):
    """Striped cloth on a wooden frame, with a row of points along the edge."""
    T=[lerp(t0,t1,i/(posts-1)) for i in range(posts)]; zt=max(h.p(t,1).z for t in T)+hi; top={}
    for s in (1,-1):
        for t in T: p=h.p(t,1,s,-.05); q=V((p.x*.96,p.y,zt)); bar(a,p,q,.065,C_('8A5430')); top[s,t]=q
        rail(a,[top[s,t]+V((s*.03,0,0)) for t in T],V((0,0,1)),.075,.075,C_('A8713F'))
    Wd=max(top[1,t].x for t in T)+.16; y0,y1=top[1,T[0]].y-.22,top[1,T[-1]].y+.20; n=14; Z=lambda x:zt+.09+.17*(1-(x/Wd)**2)
    wd=lambda y:min(Wd,lerp(top[1,T[0]].x,Wd,1)*(1 if y<top[1,T[1]].y else lerp(1,(top[1,T[-1]].x+.16)/Wd,sm(top[1,T[1]].y,y1,y))))
    for i in range(n):
        q0,q1=-1+2*i/n,-1+2*(i+1)/n; k=pal[i%len(pal)]; Y=[lerp(y0,y1,j/6) for j in range(7)]
        for up in (1,-1): R=[[V((q*wd(y),y,Z(q*wd(y))+(.015 if up>0 else -.01))) for q in (q0,q1)] for y in Y]; vs=[p for r in R for p in r]; fs=[(2*j,2*j+1,2*j+3,2*j+2) for j in range(6)]; c_=(vs[1]-vs[0]).cross(vs[3]-vs[0]); a.raw((vs,fs if c_.z*up>0 else [t[::-1] for t in fs]),k if up>0 else mix(k,(0,0,0),.28))
    m=18
    for s in (1,-1):
        for j in range(m): ya,yb=lerp(y0,y1,j/m),lerp(y0,y1,(j+1)/m); P=[V((s*(wd(y)+.005),y,z)) for y,z in ((ya,Z(wd(ya))+.01),(yb,Z(wd(yb))+.01),(yb,Z(wd(yb))-.10),((ya+yb)/2,Z(wd(ya))-.22),(ya,Z(wd(ya))-.10))]; [face(a,P,(e,0,0),pal[j%len(pal)]) for e in (1,-1)]
    for y,e in ((y0,-1),(y1,1)):
        for i in range(n): q0,q1=(-1+2*i/n)*wd(y),(-1+2*(i+1)/n)*wd(y); P=[V((x,y,z)) for x,z in ((q0,Z(q0)+.01),(q1,Z(q1)+.01),(q1,Z(q1)-.10),((q0+q1)/2,Z((q0+q1)/2)-.22),(q0,Z(q0)-.10))]; [face(a,P,(0,o,0),pal[i%len(pal)]) for o in (1,-1)]
    return top,T,zt
def ship(n): O[n]=G(); O[n+'_Fine']=G(); O[n+'_Fac']=F(); O[n+'_Win']=G(); O[n+'_Cloth']=F(); O[n+'_Foam']=F(); return O[n],O[n+'_Fac'],O[n+'_Win'],O[n+'_Cloth'],O[n+'_Foam'],O[n+'_Fine']
ANCH={}                                                                              # where the game hangs the flag of the city: foot of the staff
# ================================================================================================ the boom under sail
a,f,w,c,fo,fi=ship('SH_Boom'); h=Hull(-1.70,-4.45,3.25,3.95,-.74,2.12,1.10,1.78,1.36); D_=body(h,a,f,C_('C27C42'),C_('8C4F2C'),TURQ,TURQ)
fence(h,a,fi,.665,.985,.42,C_('D9A566'),C_('8A5430')); fence(h,a,fi,.02,.13,.20,C_('D9A566'),C_('8A5430'),.22)
q=D_['Q'][0]; y,z=D_['qy'],D_['qz']; X=q[-1].x-.02
for s in (1,-1): rail(a,[(s*.34,y+.04,z+.485),(s*X,y+.04,z+.485)],V((0,0,1)),.09,.05,C_('D9A566')); [a.solid(cyl((s*x,y+.04,z),(s*x,y+.04,z+.48),.022,.022,5),WHT) for x in [lerp(.34,X,k/5) for k in range(6)]]; w.quad((s*.62,y-.02,z-.28),(.13,0,0),(0,0,.09),LAMP); bar(a,(s*.62-.16,y-.03,z-.28),(s*.62+.16,y-.03,z-.28),.03,C_('6E4327')); bar(a,(s*.62,y-.03,z-.38),(s*.62,y-.03,z-.18),.03,C_('6E4327'))
for k in range(3): a.flat(cube((0,y-.10-.13*k,z-.10-.15*k),(.24,.075,.022)),C_('D9A566'))
# masts, yards, sails
dk=D_['dz']; mt=(0,-1.62,8.15); mast(a,(0,-.55,dk(.44)-.05),mt,.155,.085,TURQ); mz=(0,1.42,5.75); mast(a,(0,1.86,z-.05),mz,.105,.06,TURQ)
FY,PY=V((.14,-4.30,2.55)),V((.10,.62,11.55)); yard(a,FY,PY,.115); FZ,PZ=V((.10,-.25,2.75)),V((.08,2.95,7.75)); yard(a,FZ,PZ,.075,lash=7)
P1=sail(c,FY.lerp(PY,.035),(.16,-4.12,1.98),(.42,1.62,2.05),FY.lerp(PY,.97),1.55,13,12,[CREAM,CREAMD],SEAM,patch=((.31,.45,.62,.73,C_('EBD9B4')),(.62,.72,.34,.42,C_('FBF4E2')))); P2=sail(c,FZ.lerp(PZ,.04),(.12,-.10,2.42),(.35,3.70,2.75),FZ.lerp(PZ,.96),.92,8,8,[CREAMD,CREAM],SEAM,patch=((.40,.56,.55,.68,C_('F8EED6')),))
for A_,B_,m in ((FY,PY,15),(FZ,PZ,10)): [ringon(a,A_.lerp(B_,.05+.90*k/m),B_-A_,.10-.05*abs(k/m-.45),.025,C_('8E7450'),7) for k in range(m+1)]
shrouds(h,fi,V(mt)-V((0,0,.55)),(.50,.56,.62)); shrouds(h,fi,V(mz)-V((0,0,.40)),(.84,.89)); rope(fi,V(mt)-V((0,0,.45)),D_['tip'],.018,.10,4); rope(fi,V(mt)-V((0,0,.35)),V(mz)-V((0,0,.2)),.014,.12,4)
for s in (1,-1): rope(fi,PY,h.p(.93,1,s),.013,.35,6); rope(fi,FY,h.p(.10,1,s),.014)
rope(fi,(.42,1.62,2.05),h.p(.70,1,1)+V((0,0,.1)),.018); rope(fi,(.35,3.70,2.75),D_['post'],.015); rope(fi,(.16,-4.12,1.98),D_['tip']-D_['d']*.6,.018)
for k in (-.05,.05): rope(fi,V(mt)-V((k,0,.4)),(k*2,.62,dk(.60)+.55),.015)
block(fi,(0,.60,dk(.60)+.62),1.5); a.flat(cube((0,.62,dk(.60)+.2),(.07,.07,.28)),C_('7A4A2B'))
# on deck
hatch(a,f,(0,.10,dk(.52)),.42,.42,C_('9A6236')); windlass(a,(0,-2.70,dk(.22)),.40); bitts(h,a,(.17,.40)); coil(fi,(.50,-1.95,dk(.33)),.16); coil(fi,(-.55,-2.05,dk(.31)),.14,2); grapnel(fi,(.30,-3.32,dk(.14)+.04),.55,ry(74)@rz(0)); barrel(a,(-.78,.45,dk(.57)),.17,.42,C_('9C6438')); barrel(a,(-.80,.02,dk(.52)),.17,.42,C_('8C5730'))
for p,k,g_,r in (((.86,.42,0),1,C_('E2CFA6'),80),((.84,.0,0),.95,C_('D4BD90'),95),((.88,.22,.24),.9,C_('EADBB8'),86)): sack(a,(p[0],p[1],dk(.54)+p[2]),k,g_,r)
dinghy(a,f,(-.42,-1.05,dk(.42)+.43),.62,4,C_('B87642'),WHT,0,False,True)
wheel(fi,(0,3.02,z+.62)); a.flat(cube((0,2.35,z+.13),(.34,.22,.13)),C_('8A5430')); a.flat(cube((0,2.35,z+.27),(.36,.24,.02)),BRASS); lantern(a,w,(0,3.62,z+1.16),1.15); a.solid(tube([(0,3.80,z+.35),(0,3.80,z+1.35),(0,3.62,z+1.36)],[.022,.020,.016],seg=6,sub=3),IRON); coil(fi,(-.55,2.5,z),.14)
for s in (1,-1): x=h.p(.945,1,s); a.flat(cube((x.x+s*.16,x.y,x.z+.20),(.17,.24,.22)),WHT); a.flat(cube((x.x+s*.16,x.y,x.z+.22),(.176,.246,.07)),TURQ); a.flat(cube((x.x+s*.16,x.y,x.z+.44),(.20,.27,.02)),C_('8A5430')); [fender(a,h,t,.62,s) for t in (.36,.60)]
gull(fi,FY.lerp(PY,.985)+V((0,0,.02)),150,1.25); gull(fi,D_['tip']+V((0,.06,.02)),200,1.2)
pennant(c,V(mt)+V((0,0,.55)),(.80,-.55,0),1.75,.30,.07,RED,WHT); pennant(c,V(mz)+V((0,0,.42)),(.80,-.55,0),1.15,.22,.05,TURQ,WHT); foam(h,fo); P=D_['post']; a.solid(tube([P-V((0,.05,.35)),P+V((0,.02,1.75))],[.034,.020],seg=7,sub=1),WHT); a.solid(ellipsoid(P+V((0,.02,1.78)),(.045,.045,.045),seg=8,rings=6),BRASS); ANCH['SH_Boom']=P+V((0,.02,1.20)); gems(h,a,(.70,.97),9,WHT); gems(h,a,(.10,.20),4,WHT)
# ================================================================================================ the boom at rest
a,f,w,c,fo,fi=ship('SH_Rest'); h=Hull(-1.55,-4.25,3.10,3.75,-.70,2.20,1.08,1.86,1.44); D_=body(h,a,f,C_('A9582F'),C_('713822'),C_('F3E7CF'),RED,trim=C_('CF9658'),head=BLUE); z=D_['qz']; y=D_['qy']; dk=D_['dz']
fence(h,a,fi,.665,.985,.40,C_('CF9658'),C_('6E3A22'),.16,mid=BLUE); fence(h,a,fi,.02,.15,.20,C_('CF9658'),C_('6E3A22'),.22,mid=BLUE)
top,T,zt=awning(h,a,f,w,.685,.955,1.30,[RED,CREAM]); mt=(0,-1.15,7.35); mast(a,(0,-.35,dk(.46)-.05),mt,.15,.08,BLUE)
# lowered yards with the sails rolled round them, resting on crutches
def furled(P0,P1,r,seed):
    P0,P1=V(P0),V(P1); rn=random.Random(seed); n=16; m=n*4; d=(P1-P0).normalized(); e1=V((1,0,0)); e2=e1.cross(d); e2=e2 if e2.z>0 else -e2; S=12; vs=[]; cs=[]; ph=[rn.random()*6 for _ in range(n+1)]; amp=[.75+.5*rn.random() for _ in range(n+1)]
    for i in range(m+1):
        k=i/m; q=(i%4)/4; b=i//4; R0=r*(.22+1.0*math.sin(math.pi*(k*.92+.04))**.6)*(1 if i%4 else .74)*(1+(.13*amp[b] if i%4==2 else .05 if i%4 else 0)); c0=P0.lerp(P1,.06+.88*k)+V((0,0,-.05-.09*math.sin(math.pi*k)-(.035*amp[b] if i%4 else 0)))
        for j in range(S): t=2*math.pi*j/S; f1=1+(.12*math.sin(3*t+ph[b])+.07*math.sin(5*t+ph[b]*2))*(1 if i%4 else .2); vs.append(c0+(e1*math.cos(t)+e2*math.sin(t)*1.08)*R0*f1); cs.append(mix(mix(CREAMD,(0,0,0),.16),W,max(0,min(1,.35+.45*math.sin(t)+1.8*(f1-1)))*.62))
    fs=[(i*S+j,i*S+(j+1)%S,(i+1)*S+(j+1)%S,(i+1)*S+j) for i in range(m) for j in range(S)]; q=(vs[1]-vs[0]).cross(vs[S+1]-vs[0]); fs=fs if q.dot(vs[0]-P0.lerp(P1,.06))>0 else [t[::-1] for t in fs]; o=len(a.v); a.raw((vs,fs),CREAM)
    for i,k in enumerate(cs): a.c[o+i]=k
    for i in range(1,n): k=i/n; c0=P0.lerp(P1,.06+.88*k)+V((0,0,-.05-.09*math.sin(math.pi*k))); ringon(a,c0,d,r*(.22+1.0*math.sin(math.pi*(k*.92+.04))**.6)*.90,.055,ROPED,9); rope(fi,c0-V((0,0,r*.8)),c0-V((.03,0,r*.8+.16+.05*(i%3))),.012,0,1,ROPED)
Y0,Y1=V((-.34,-4.55,3.20)),V((-.44,4.45,zt+1.02)); yard(a,Y0,Y1,.105); furled(Y0,Y1,.20,4); mm=Y0.lerp(Y1,.40)
for yy,zz in ((-3.05,dk(.17)),(.98,dk(.60))): q=Y0.lerp(Y1,(yy-Y0.y)/(Y1.y-Y0.y)); [bar(a,(q.x+s*.36,yy+s*.03,zz),(q.x-s*.15,yy+s*.03,q.z+.10),.075,C_('7A4A2B')) for s in (1,-1)]; ringon(a,(q.x,yy,q.z-.22),(0,1,0),.085,.20,ROPE,8)
shrouds(h,fi,V(mt)-V((0,0,.45)),(.46,.53,.60)); rope(fi,V(mt)-V((0,0,.4)),D_['tip'],.018,.08,4); rope(fi,V(mt)-V((0,0,.5)),mm,.02); block(fi,mm+V((0,0,.5)),1.4)
for k in (-.06,.06): rope(fi,V(mt)-V((k,0,.45)),(k*2,1.05,dk(.62)+.5),.015)
# strings of lamps from stem to stern
PAL=[LAMP,C_('FFCF8A'),LAMP,C_('FF8A3E'),LAMP,C_('5CCFB4')]; sp=V((.34,D_['post'].y-.42,z+3.35)); lamps(fi,w,D_['tip']+V((0,0,.05)),V(mt)-V((0,0,.15)),.55,.36,PAL); lamps(fi,w,V(mt)-V((0,0,.15)),sp,.80,.36,PAL,2); a.solid(tube([V((sp.x,sp.y,z)),sp],[.040,.024],seg=7,sub=1),WHT); [ringon(a,(sp.x,sp.y,z+.55+.40*k),(0,0,1),.047-.003*k,.16,BLUE,7) for k in range(6)]
for s in (1,-1):
    P=[top[s,t]+V((s*.10,0,-.02)) for t in T]; [lamps(fi,w,p,q,.06,.24,[LAMP],0,.040) for p,q in zip(P,P[1:])]; [fender(a,h,t,.60,s) for t in (.30,.48,.66)]; x=h.p(.945,1,s); a.flat(cube((x.x+s*.16,x.y,x.z+.20),(.17,.24,.22)),WHT); a.flat(cube((x.x+s*.16,x.y,x.z+.22),(.176,.246,.07)),BLUE); a.flat(cube((x.x+s*.16,x.y,x.z+.44),(.20,.27,.02)),C_('6E3A22'))
# a sitting place under the awning: benches with woven cushions, a tray with the coffee pot
SD=[RED,BLK,C_('F1E2C4'),RED,C_('D98A2B')]
for s in (1,-1):
    for k in range(7): t=.70+.034*k; p=h.p(t,1,s,-.32); a.flat(cube((p.x,p.y,z+.12),(.17,.145,.12)),SD[k%5]); a.flat(cube((p.x+s*.17,p.y,z+.32),(.05,.135,.13)),SD[(k+2)%5])
a.solid(cyl((0,2.55,z+.02),(0,2.55,z+.26),.05,.05,8),C_('6E3A22')); turned(a,[(.005,z+.25),(.25,z+.26),(.27,z+.285),(.005,z+.285)],BRASS,18,(0,2.55)); a.solid(torus((0,2.55,z+.29),.27,.016,18,5),BRASS); a.solid(lathe([(.005,.0),(.055,.0),(.070,.05),(.038,.11),(.030,.15),(.045,.175),(.005,.24)],seg=10,c=(0,2.55,z+.29)),BRASS); a.solid(tube([(0,2.49,z+.38),(0,2.40,z+.43),(0,2.38,z+.47)],[.016,.012,.006],seg=6,sub=2),BRASS); [a.solid(cyl((.13*math.cos(q),2.55+.13*math.sin(q),z+.29),(.13*math.cos(q),2.55+.13*math.sin(q),z+.33),.018,.024,6),W) for q in (0,1.3,2.7,4.4)]
for t in T[1:-1]: lantern(a,w,(0,top[1,t].y,zt-.05),1.3)
wheel(fi,(0,3.02,z+.60),.24)
for s in (1,-1): w.quad((s*.66,y-.02,z-.28),(.14,0,0),(0,0,.09),LAMP); bar(a,(s*.66,y-.03,z-.38),(s*.66,y-.03,z-.18),.03,C_('4E2A1A')); rail(a,[(s*.34,y+.04,z+.46),(s*(D_['Q'][0][-1].x-.02),y+.04,z+.46)],V((0,0,1)),.09,.05,C_('CF9658')); [a.solid(cyl((s*x,y+.04,z),(s*x,y+.04,z+.46),.022,.022,5),BLUE) for x in [lerp(.34,D_['Q'][0][-1].x-.02,k/5) for k in range(6)]]
for k in range(3): a.flat(cube((0,y-.10-.13*k,z-.10-.15*k),(.24,.075,.022)),C_('CF9658'))
hatch(a,f,(0,.45,dk(.56)),.40,.36,C_('8A4A2A')); windlass(a,(0,-2.55,dk(.21)),.40); bitts(h,a,(.16,.38)); coil(fi,(.55,-1.9,dk(.32)),.16); coil(fi,(-.50,-1.7,dk(.34)),.18,4); barrel(a,(.86,.30,dk(.55)),.17,.42,C_('8C5730')); barrel(a,(.90,-.15,dk(.50)),.16,.40,C_('9C6438')); crate(a,(-.82,-.10,dk(.50)),(.24,.20,.13),C_('B98350')); crate(a,(-.80,-.10,dk(.50)+.27),(.22,.18,.12),C_('CF9658'),None,8); sack(a,(-.86,.42,dk(.55)),1,C_('E2CFA6'),90)
# anchor rope and the rowing boat alongside
P=D_['tip']-D_['d']*1.5; rope(fi,P+V((.10,0,0)),(.35,-6.1,-.25),.020,.10,3); grapnel(fi,(-.16,-4.02,1.62),.52,rx(-8)); dinghy(a,f,(2.32,1.55,.02),1.02,6,C_('C98A4A'),BLUE); rope(fi,(2.25,.15,.46),h.p(.42,1,1),.015,.10,4); [bar(a,(2.18+.22*s,.9,.36),(2.30+.12*s,2.75,.42),.035,C_('E2B27C')) for s in (1,-1)]
gull(fi,Y0.lerp(Y1,.10)+V((0,0,.10)),30,1.2); gull(fi,V((.30,D_['qy']+.55,zt+.24)),110,1.2); gull(fi,h.p(.24,1,1)+V((0,0,.07)),60,1.2)
pennant(c,V(mt)+V((0,0,.55)),(.80,-.55,0),1.55,.28,.07,BLUE,WHT); foam(h,fo); gems(h,a,(.08,.96),23,RED); ANCH['SH_Rest']=sp-V((0,0,.52))
# ================================================================================================ the small fishing boat
a,f,w,c,fo,fi=ship('SH_Fisher'); h=Hull(-1.35,-3.20,2.60,3.05,-.56,1.74,.92,1.32,1.18); D_=body(h,a,f,C_('D39650'),C_('A5682F'),C_('E8EEF0'),C_('2F6FB8'),N=11,head=C_('F2B53A'),drop=.44,poop=.60,trim=C_('E6BC7E')); z=D_['qz']; y=D_['qy']; dk=D_['dz']
fence(h,a,fi,.02,.14,.16,C_('E6BC7E'),C_('2F6FB8'),.22,mid=C_('2F6FB8')); fence(h,a,fi,.93,.985,.30,C_('E6BC7E'),C_('2F6FB8'),.16,mid=WHT)
# wheelhouse
cy=1.55; hx,hy,hz=.66,.62,.56; f.box((0,cy,z+hz),(hx,hy,hz),9,.16,WHT,DK);
for k in range(4):
    q=Matrix.Rotation(k*math.pi/2,3,'Z'); wd_,dp=(hx,hy) if k%2==0 else (hy,hx)
    for x in (-.5,.5) if k!=2 else (-.62,): Cn=V((0,cy,0))+q@V((x*wd_*.92,-dp-.012,z+.74)); u=q@V((wd_*.34,0,0)); (w if k in (0,1) else a).quad(Cn,u,(0,0,.17),LAMP if k in (0,1) else C_('3E6E86')); [bar(a,Cn-u*1.12+V((0,0,e*.19)),Cn+u*1.12+V((0,0,e*.19)),.045,C_('2F6FB8')) for e in (1,-1)]; [bar(a,Cn+u*e*1.08-V((0,0,.19)),Cn+u*e*1.08+V((0,0,.19)),.045,C_('2F6FB8')) for e in (1,-1,0)]
face(a,[(.06,cy+hy+.012,z),(.48,cy+hy+.012,z),(.48,cy+hy+.012,z+.92),(.06,cy+hy+.012,z+.92)],(0,1,0),C_('2F6FB8')); a.flat(cube((0,cy,z+.12),(hx+.012,hy+.012,.05)),C_('2F6FB8')); a.flat(cube((0,cy+.02,z+2*hz+.03),(hx+.16,hy+.20,.035)),C_('2F6FB8')); a.flat(cube((0,cy+.02,z+2*hz+.075),(hx+.12,hy+.16,.02)),WHT); zr=z+2*hz+.095
for s in (1,-1): rail(a,[(s*(hx+.08),cy-hy-.08,zr+.20),(s*(hx+.08),cy+hy+.14,zr+.20)],V((0,0,1)),.04,.03,C_('E6BC7E')); [bar(a,(s*(hx+.08),yy,zr),(s*(hx+.08),yy,zr+.2),.03,C_('E6BC7E')) for yy in (cy-hy-.06,cy,cy+hy+.12)]
rn=random.Random(5)
for x,yy,zz,r,tilt in ((-.34,cy-.36,zr,.33,None),(.34,cy-.34,zr,.33,None),(-.33,cy+.36,zr,.33,None),(.33,cy+.36,zr,.33,None),(0,cy,zr+.27,.33,None),(.42,.30,dk(.50),.37,None),(.36,-.42,dk(.42),.37,None),(.40,-.05,dk(.46)+.36,.36,None),(-.62,-.85,dk(.36)+.02,.36,ry(-28))): trap(a,f,(x,yy,zz),r,(tilt or Matrix.Identity(3))@rz(rn.random()*360))
crate(a,(-.62,.40,dk(.52)),(.26,.19,.11),C_('2F8FC8'),C_('A9C4D2')); crate(a,(-.60,-.05,dk(.47)),(.26,.19,.11),C_('F08A2E'),C_('C7D3DA'),6); crate(a,(-.62,.40,dk(.52)+.23),(.25,.18,.10),C_('F08A2E'),C_('A9C4D2'),4)
# a heap of net with floats
for k in range(7): q=k*.9; a.solid(ellipsoid((.10+.26*math.cos(q),-1.50+.30*math.sin(q),dk(.27)+.10+.05*(k%3)),(.24,.20,.13),rz(k*40),seg=10,rings=6),mix(C_('3F8C84'),C_('2C6A6E'),(k%3)/2))
for k in range(9): q=k*.7+.3; a.solid(ellipsoid((.10+.44*math.cos(q),-1.50+.44*math.sin(q),dk(.27)+.16+.05*(k%2)),(.05,.05,.06),seg=8,rings=5),C_('FF8A3C') if k%3 else WHT)
mt=(0,-1.02,4.75); mast(a,(0,-.72,dk(.38)-.05),mt,.10,.055,BLUE); FY,PY=V((.10,-2.75,2.15)),V((.08,.72,6.35)); yard(a,FY,PY,.070,lash=7); TC=C_('C76A3E'); sail(c,FY.lerp(PY,.04),(.12,-2.62,1.72),(.34,1.02,2.62),FY.lerp(PY,.96),.80,8,8,[TC,mix(TC,C_('E09358'),.35)],C_('8E4526'),patch=((.36,.52,.55,.70,C_('E0A070')),(.66,.78,.30,.41,C_('A9522E')))); [ringon(a,FY.lerp(PY,.05+.90*k/9),PY-FY,.07-.03*abs(k/9-.45),.022,ROPE,7) for k in range(10)]
shrouds(h,fi,V(mt)-V((0,0,.35)),(.44,.50),r=.013); rope(fi,V(mt)-V((0,0,.25)),D_['tip'],.015,.06,4); rope(fi,(.34,1.02,2.62),(hx,cy+hy,zr+.2),.013); rope(fi,PY,h.p(.95,1,-1),.011,.25,5)
windlass(a,(0,-2.05,dk(.17)),.28); bitts(h,a,(.15,.40),.32,C_('A5682F')); coil(fi,(-.36,-1.55,dk(.25)),.14)
for s in (1,-1):
    [buoy(a,h.p(t,.93,s,.15)+V((0,0,-.02)),.125,c_) for t,c_ in ((.24,C_('FF7A35')),(.30,C_('F2C230')),(.36,C_('FF7A35')))]; [fender(a,h,t,.48,s,.18) for t in (.46,.68)]; [rope(fi,h.p(t,.93,s,.15)+V((0,0,.12)),h.p(t,1,s),.012) for t in (.24,.30,.36)]
a.solid(cyl((-.42,cy+.72,z),(-.42,cy+.72,zr+.55),.045,.045,8),IRON); a.solid(cyl((-.42,cy+.72,zr+.55),(-.42,cy+.80,zr+.66),.055,.055,8),BLK); a.solid(cyl((.50,cy+.60,zr),(.50,cy+.60,zr+1.05),.022,.016,6),WHT); lantern(a,w,(.50,cy+.60,zr+1.12),1.1); lantern(a,w,(0,cy-hy-.22,z+1.02),1.1); lantern(a,w,(0,-1.02,4.05),1.2)
gull(fi,(-.30,cy-.75,zr+.02),20,1.15); gull(fi,(.0,cy,zr+.62),160,1.15); gull(fi,h.p(.70,1,-1)+V((0,0,.07)),250,1.15); gull(fi,D_['tip']+V((0,.05,.02)),190,1.1)
pennant(c,V(mt)+V((0,0,.48)),(.80,-.55,0),1.05,.22,.05,C_('F2C230'),RED); foam(h,fo,out=.48); P=D_['post']; a.solid(tube([P-V((0,.05,.30)),P+V((0,.02,1.45))],[.030,.018],seg=7,sub=1),WHT); ANCH['SH_Fisher']=P+V((0,.02,1.02)); gems(h,a,(.14,.92),17,C_('2F6FB8'))
# ================================================================================================ flags, one metre long, hoist at x = 0
def flagcloth(n,cells,nx=9):
    c=O[n]=F()
    for (x0,x1,y0,y1,col) in cells:                                                  # y0,y1: functions of x (0..1 of the height), bottom and top
        X_=[x0]+[k/nx for k in range(1,nx) if x0<k/nx<x1]+[x1]; R=[[V((x*1.5,0,q(x)-.5)) for x in X_] for q in (y0,y1)]; c.grid(R,[.15*x for x in X_],[[-1.3*x for x in X_]]*2,col,'glass',V((0,50,0)))
K=lambda v:(lambda x:v); G_,W_,R_=C_('0A7A3C'),W,C_('CE1126'); d0=lambda x:min(1/3,x/.25/3); d1=lambda x:1-d0(x)
flagcloth('Flag_KW',[(0,.25,lambda x:x/.25/3,lambda x:1-x/.25/3,C_('14121A')),(0,.25,lambda x:1-x/.25/3,K(1),G_),(0,.25,K(0),lambda x:x/.25/3,R_),(.25,1,K(2/3),K(1),G_),(.25,1,K(1/3),K(2/3),W_),(.25,1,K(0),K(1/3),R_)])
MR=C_('8A1538'); q_=[]
for i in range(9): z0,z1=i/9,(i+1)/9; zc=(z0+z1)/2; q_+=[(0,.28,K(z0),K(z1),W_),(.28,.38,lambda x,a_=z0,b_=zc:lerp(a_,b_,(x-.28)/.10),lambda x,a_=z1,b_=zc:lerp(a_,b_,(x-.28)/.10),W_),(.28,.38,K(z0),lambda x,a_=z0,b_=zc:lerp(a_,b_,(x-.28)/.10),MR),(.28,.38,lambda x,a_=z1,b_=zc:lerp(a_,b_,(x-.28)/.10),K(z1),MR),(.38,1,K(z0),K(z1),MR)]
flagcloth('Flag_QA',q_,7); flagcloth('Flag_Sea',[(0,1,K(0),K(.32),C_('1E8E8A')),(0,1,K(.32),K(.68),WHT),(0,1,K(.68),K(1),C_('1E8E8A'))])
print('FLAGSTAFF',{k:tuple(round(x,2) for x in v) for k,v in ANCH.items()})

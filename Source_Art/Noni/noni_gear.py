"""Noni, step 3: lace scarf, drawing case with strap, and her red and gold pogo stick as vertex-coloured meshes (Blender). Imported by noni_build.py."""
import math, os, sys, re
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from pogo_mesh import *
import pogo_mesh as K
HERE=os.path.dirname(os.path.abspath(__file__))
REDC,REDL,REDK=hexc('E32F38'),hexc('F6555A'),hexc('A3141F'); BLK,BLKL,BLKR=hexc('1D1C22'),hexc('3A3943'),hexc('121116'); GOLD,GOLDL,GOLDD=hexc('F6B71C'),hexc('FFE070'),hexc('C07F08'); PRED,PREDL,PREDD=hexc('C4121F'),hexc('EC3A44'),hexc('8E0A16'); SILVER,SILVD=hexc('D6D6DE'),hexc('84838E'); RUBBER,RUBL=hexc('242227'),hexc('454249'); STEEL,STEELL=hexc('4A4A54'),hexc('9A9AA6')
FUR,FURD=hexc('352C3D'),hexc('17121A')
V=lambda a:Vector([float(x) for x in a])
# ------------------------------------------------------------------ flat shapes with holes -> triangles
def cdt(loops,holes,inner,eps=1e-7):
    """loops/holes: closed lists of (x,y); inner: loose points. Triangles inside the outline and outside every hole."""
    pts=[];ed=[]
    for L in loops+holes: o=len(pts); pts+=[Vector(p) for p in L]; ed+=[(o+i,o+(i+1)%len(L)) for i in range(len(L))]
    pts+=[Vector(p) for p in inner]; v,_,f,*_=delaunay_2d_cdt(pts,ed,[],1,eps)
    def inside(p,L):
        c=False; n=len(L)
        for i in range(n):
            a,b=L[i],L[i-1]
            if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]: c=not c
        return c
    out=[]
    for t in f:
        c=sum((v[i] for i in t),Vector((0,0)))/len(t)
        if any(inside(c,L) for L in loops) and not any(inside(c,h) for h in holes): out.append(tuple(t) if (v[t[1]]-v[t[0]]).cross(v[t[2]]-v[t[0]])>0 else tuple(t)[::-1])
    return [(p.x,p.y) for p in v],out
def ell2(cx,cy,ru,rv,ang,n,drop=0): c,s=math.cos(ang),math.sin(ang); return [(cx+ru*(1-drop*(1-math.cos(a))*.5)*math.cos(a)*c-rv*math.sin(a)*(1+drop*math.cos(a))*s,cy+ru*(1-drop*(1-math.cos(a))*.5)*math.cos(a)*s+rv*math.sin(a)*(1+drop*math.cos(a))*c) for a in (2*math.pi*i/n for i in range(n))]
# ------------------------------------------------------------------ scarf
CELLS=12
def scarf(m,W,NB):
    """Red floral lace with real holes: one scallop is drawn flat, repeated 12 times and bent onto the draped table."""
    pos,nor,sw,LEN=W['pos'],W['nor'],W['sw'],float(W['length']); NS,NT=pos.shape[:2]; cw=.0540; hc=cw/2
    edge=lambda x:.0755+.0140*math.sqrt(max(0,1-abs((x-hc)/hc)**2.3))
    bot=[(cw*i/12,edge(cw*i/12)) for i in range(13)]; ys=[0,.007,.014,.022,.032,.043,.054,.065]; left=[(0,y) for y in ys]; right=[(cw,y) for y in ys]; loop=left+bot+right[::-1]+[(cw*i/6,0) for i in range(5,0,-1)]
    fx,fy=hc,.0525; holes=[]
    for i in range(6): a=math.pi/2+i*math.pi/3; holes.append(ell2(fx+.0112*math.cos(a),fy+.0112*math.sin(a),.0068,.0037,a,9,.30))
    for a in (24,50,76,104,130,156): a=math.radians(a); holes.append(ell2(fx+.0268*math.cos(a)*.86,fy+.0268*math.sin(a),.0018,.0018,0,6))
    for x,y,r in ((.0048,.0400,.0025),(cw-.0048,.0400,.0025),(.0052,.0560,.0017),(cw-.0052,.0560,.0017),(.0135,.0285,.0016),(cw-.0135,.0285,.0016),(hc,.0275,.0018)): holes.append(ell2(x,y,r,r,0,6))
    near=lambda p:min(min(math.hypot(p[0]-q[0],p[1]-q[1]) for q in h) for h in holes); inner=[(cw*i/9,y) for i in range(1,9) for y in (.007,.014,.0215,.031,.040,.049,.058,.067,.076) if y<edge(cw*i/9)-.004]; inner=[p for p in inner if near(p)>.0026 and not any(math.hypot(p[0]-sum(q[0] for q in h)/len(h),p[1]-sum(q[1] for q in h)/len(h))<.0035 for h in holes)]
    v2,f2=cdt([loop],holes,inner); hd=[near(p) for p in v2]
    def place(c,p,off):
        t=((c+p[0]/cw)/CELLS)%1*NT; s=min(p[1]/LEN,1)*(NS-1); i=int(t)%NT; j=min(int(s),NS-2); a,b=t-int(t),s-j; w=((1-a)*(1-b),a*(1-b),(1-a)*b,a*b); ix=((j,i),(j,(i+1)%NT),(j+1,i),(j+1,(i+1)%NT)); P=sum(pos[q]*k for q,k in zip(ix,w)); N=sum(nor[q]*k for q,k in zip(ix,w)); N/=np.linalg.norm(N); G=sum(sw[q]*k for q,k in zip(ix,w)); return P+N*off,G
    cnt={}
    for f in f2:
        for i in range(3): a,b=f[i],f[(i+1)%3]; cnt[(a,b)]=cnt.get((a,b),0)+1
    rim=[(a,b) for (a,b) in cnt if (b,a) not in cnt and not (v2[a][0]<1e-6 and v2[b][0]<1e-6) and not (v2[a][0]>cw-1e-6 and v2[b][0]>cw-1e-6)]
    def wg(G): o=np.argsort(-G)[:4]; return {NB[k]:float(G[k]/G[o].sum()) for k in o if G[k]>.004}
    key={}; vs=[];cs=[];ws=[];fs=[]
    def vert(c,i,side):
        p=v2[i]; q=(round(((c+p[0]/cw)%CELLS)*1000)%(CELLS*1000),round(p[1]*1e6),side)
        if q in key: return key[q]
        x,G=place(c,p,.0013*side); key[q]=len(vs); vs.append(V(x)); ws.append(wg(G)); fold=.5+.5*math.sin(2*math.pi*(c+p[0]/cw)*1.0+1.2); b=mix(REDC,REDL,.25*fold+.25*sst(.02,.0,p[1])); b=mix(b,REDK,.55*sst(.0022,.0002,hd[i])+.30*sst(.0065,.0045,abs(p[1]-.0135)*3)); cs.append(b if side>0 else mix(REDK,b,.15)); return key[q]
    for c in range(CELLS):
        for a,b,d in f2: fs.append((vert(c,a,1),vert(c,b,1),vert(c,d,1))); fs.append((vert(c,d,-1),vert(c,b,-1),vert(c,a,-1)))
        for a,b in rim: fs.append((vert(c,b,1),vert(c,a,1),vert(c,a,-1),vert(c,b,-1)))
    # outside must be outside: compare one front face with the table normal
    f=fs[0]; N=(vs[f[1]]-vs[f[0]]).cross(vs[f[2]]-vs[f[0]]); _,_=0,0; _P=vs[f[0]]-Vector((0,.1045,vs[f[0]].z)); fs=fs if N.dot(_P)>0 else [x[::-1] for x in fs]
    o=len(m.v); m.v+=vs; m.c+=cs; m.w+=ws; m.f+=[tuple(i+o for i in x) for x in fs]
    # rolled hem round the top
    n=60; path=[V(place(CELLS*i/n,(0,.0030),.0010)[0]) for i in range(n)]; hv=[];hf=[]; sec=9
    for i in range(n):
        T=(path[(i+1)%n]-path[i-1]).normalized(); U=(Vector((0,0,1))-T*T.z).normalized(); O=T.cross(U)
        for j in range(sec): a=2*math.pi*j/sec; hv.append(path[i]+O*(.0040*math.cos(a))+U*(.0060*math.sin(a)))
    for i in range(n):
        for j in range(sec): hf.append((i*sec+j,((i+1)%n)*sec+j,((i+1)%n)*sec+(j+1)%sec,i*sec+(j+1)%sec))
    m.add(hv,hf,lambda p:mix(REDC,REDL,sst(1.197,1.206,p.z)*.7),'scarf')
def leaf(m,joints,names,width,wid,bend,phase):
    """Cloth end with a point: centre line through the joints, wid = direction of its width"""
    c=K.catmull(joints,9); n=len(c); seg=9; L=[0]
    for a,b in zip(c,c[1:]): L.append(L[-1]+(b-a).length)
    vs=[];fs=[];cs=[]; w=K.chain(names,joints,.030); Wd=Vector(wid)
    for side in (1,-1):
        for i in range(n):
            t=L[i]/L[-1]; T=(c[min(i+1,n-1)]-c[max(i-1,0)]).normalized(); X=(Wd-T*T.dot(Wd)).normalized(); N=X.cross(T); h=width*(.30+.70*math.sin(math.pi*min(1,t/.62)/2)**1.3)*(1-max(0,(t-.62)/.38)**1.6)+.0006
            for j in range(seg):
                u=-1+2*j/(seg-1); cup=-bend*(1-u*u)*math.sin(math.pi*min(1,t*1.1))+.0035*math.sin(u*4.2+phase+t*3)*(1-t)*min(1,t*4); vs.append(c[i]+X*(u*h)+N*(cup+side*.0013*(1-.75*abs(u)))); cs.append(mix(mix(REDC,REDL,.45+.45*math.sin(u*3.4+phase)),REDK,.50*sst(.80,1.0,abs(u))*.6+.55*(1-sst(.0,.22,t))) if side>0 else mix(REDK,REDC,.35))
    for s in range(2):
        o=s*n*seg
        for i in range(n-1):
            for j in range(seg-1): q=(o+i*seg+j,o+i*seg+j+1,o+(i+1)*seg+j+1,o+(i+1)*seg+j); fs.append(q if s==0 else q[::-1])
    b=n*seg
    for i in range(n-1): fs.append((i*seg,(i+1)*seg,b+(i+1)*seg,b+i*seg)); fs.append((i*seg+seg-1,b+i*seg+seg-1,b+(i+1)*seg+seg-1,(i+1)*seg+seg-1))
    for j in range(seg-1): e=(n-1)*seg; fs.append((e+j,e+j+1,b+e+j+1,b+e+j)); fs.append((j+1,j,b+j,b+j+1))
    a,b_,d=(vs[k] for k in fs[(n//2)*(seg-1)][:3]); N=(b_-a).cross(d-a)                             # the outside has to look away from the other layer
    if N.dot(vs[(n//2)*seg]-vs[(n//2)*seg+n*seg])<0: fs=[f[::-1] for f in fs]
    o=len(m.v); m.v+=vs; m.c+=cs; m.w+=[w(p) for p in vs]; m.f+=[tuple(i+o for i in f) for f in fs]
def knot(m,BN):
    J=lambda k:[V(BN[f'scarf{k}{i}'][0]) for i in (1,2,3)]+[V(BN[f'scarf{k}3'][1])]
    leaf(m,J('B'),['scarfB1','scarfB2','scarfB3'],.0265,(1,.25,.25),.006,.4); leaf(m,J('A'),['scarfA1','scarfA2','scarfA3'],.0255,(.35,.2,1),.007,2.0)
    c=J('A')[0]-Vector((.004,0,-.001)); R=Matrix.Rotation(math.radians(-38),3,'Z')
    def pleat(v): v=v.copy(); r=1+.085*math.sin(math.atan2(v.y,v.x)*7+v.z*2.6)*(1-abs(v.z)**3); v.x*=r; v.y*=r; return v
    m.add(*ellipsoid(c,(.0185,.0175,.0235),R,34,20,pleat),lambda p:mix(mix(REDC,REDL,.5+.5*math.sin(math.atan2(p.y-c.y,p.x-c.x)*7)),REDK,sst(.012,.024,abs(p.z-c.z))*.55),'scarf')
    m.add(*tube([c+R@Vector((-.004,-.0130,.0190)),c+R@Vector((.010,-.0170,.004)),c+R@Vector((.006,-.0140,-.0170))],[.0062,.0088,.0060],seg=10,sub=6,flat=.7,caps=3),lambda p:mix(REDC,REDL,sst(c.z-.01,c.z+.018,p.z)*.8),'scarf')
# ------------------------------------------------------------------ drawing case and strap
def case(m,W,BN):
    A,B_=V(BN['caseA'][0]),V(BN['caseB'][0]); ax=(A-B_).normalized(); c=(A+B_)/2; h=(A-B_).length/2+.012; rot=Vector((0,0,1)).rotation_difference(ax).to_matrix(); r,rc,rr=.0335,.0405,.0378
    def add(pr,col,seg=40,ribs=0):
        v,f=K.lathe(pr,seg=seg)
        if ribs:
            for i,p in enumerate(v):
                q=(p.x**2+p.y**2)**.5
                if q>rc-.0035: k=.0014*(1 if math.cos(ribs*math.atan2(p.y,p.x))>0 else -1); p.x*=(q+k)/q; p.y*=(q+k)/q
        cc=[col(p) for p in v]; o=len(m.v); m.v+=[c+rot@p for p in v]; m.c+=cc; m.w+=[{'case':1.0}]*len(v); m.f+=[tuple(i+o for i in x) for x in f]
    shine=lambda p:sst(.55,.98,(-(p.x*.2)+p.y*.98)/max(.001,math.hypot(p.x,p.y)))
    add([(r,z*h/8*.80) for z in range(-8,9)],lambda p:mix(BLK,BLKL,shine(p)*.9))
    for s in (1,-1):
        P=[(r-.002,.688),(rr,.690),(rr+.0014,.700),(rr+.0014,.768),(rr,.776),(r-.002,.778)]; add([(q,s*z*h) for q,z in (P if s>0 else P[::-1])] if s>0 else [(q,-z*h) for q,z in P[::-1]],lambda p:mix(REDC,REDL,shine(p)))
        L=h*(1-.780); P=[(r-.002,h*.780),(rc-.0025,h*.780),(rc,h*.790)]+[(rc,h*.790+L*.72*i/6) for i in range(1,7)]+[(rc-.0020,h-L*.13),(rc-.0070,h-L*.04),(rc-.0140,h),(.0010,h+.0008)]; add([(q,s*z) for q,z in (P if s>0 else P[::-1])],lambda p:mix(mix(BLKL,BLK,.35),BLKR,.65 if math.cos(20*math.atan2(p.y,p.x))<=0 and math.hypot(p.x,p.y)>rc-.004 else 0),seg=80,ribs=20)
    for q,s in ((V(W['RA']),1),(V(W['RB']),-1)):
        o=(q-c); o=(o-ax*o.dot(ax)).normalized(); t=ax.cross(o); R=Matrix((t,o,ax)).transposed(); m.add(*torus(q+o*.0015,.0125,.0026,rot=R@Matrix.Rotation(math.pi/2,3,'Y')@Matrix.Rotation(0,3,'X'),scale=(.8,1.25,1),seg=26,sec=8),lambda p:STEEL,'case'); m.add(*ellipsoid(q-o*.0050,(.0130,.0050,.0075),R,16,8),BLK,'case')
def strap(m,W,NB):
    lay,ln,lw=W['lay'],W['ln'],W['lw']; n,Kn=lay.shape[:2]; th=.0034; vs=[];ws=[];cs=[];fs=[]
    def wg(G): o=np.argsort(-G)[:4]; return {NB[k]:float(G[k]/G[o].sum()) for k in o if G[k]>.004}
    for side in (0,1):
        for i in range(n):
            for j in range(Kn): u=abs(2*j/(Kn-1)-1); vs.append(V(lay[i,j]+ln[i,j]*(th*side*(1-.45*u**6)))); ws.append(wg(lw[i,j])); q=.5+.5*((i+j)%2); cs.append(mix(BLK,BLKL,(.10+.30*q)*(1 if side else .3)*(1-.5*(u>.95))))
    for s in range(2):
        o=s*n*Kn
        for i in range(n-1):
            for j in range(Kn-1): q=(o+i*Kn+j,o+i*Kn+j+1,o+(i+1)*Kn+j+1,o+(i+1)*Kn+j); fs.append(q if s==0 else q[::-1])
    b=n*Kn
    for i in range(n-1): fs.append((i*Kn,(i+1)*Kn,b+(i+1)*Kn,b+i*Kn)); fs.append((i*Kn+Kn-1,b+i*Kn+Kn-1,b+(i+1)*Kn+Kn-1,(i+1)*Kn+Kn-1))
    k=b+(n//2)*Kn+Kn//2; f=(b+(n//2)*Kn,b+(n//2)*Kn+1,b+(n//2+1)*Kn+1); f=next(x for x in fs if set(f)<=set(x)); N=(vs[f[1]]-vs[f[0]]).cross(vs[f[2]]-vs[f[0]])
    if N.dot(V(ln[n//2,Kn//2]))<0: fs=[x[::-1] for x in fs]
    o=len(m.v); m.v+=vs; m.c+=cs; m.w+=ws; m.f+=[tuple(i+o for i in x) for x in fs]
    # buckle: rounded square ring with a bar, sits on the strap in the middle of the chest
    i=int(W['buckle']); c=V(W['lc'][i]); T=V(W['lt'][i]); N=V(ln[i,Kn//2]).normalized(); T=(T-N*T.dot(N)).normalized(); X=N.cross(T); w=wg(lw[i,Kn//2]); c=c+N*(th+.0016); sq=[]
    for q in range(40): a=2*math.pi*q/40; k=max(abs(math.cos(a))**5+abs(math.sin(a))**5,1e-9)**-.2; sq.append(c+X*(.0225*math.cos(a)*k)+T*(.0205*math.sin(a)*k)-N*(.0035*(math.cos(a)*k)**2))
    hv=[];hf=[]; sec=8
    for q in range(40):
        t=(sq[(q+1)%40]-sq[q-1]).normalized(); O=t.cross(N).normalized()
        for j in range(sec): a=2*math.pi*j/sec; hv.append(sq[q]+O*(.0036*math.cos(a))+N*(.0028*math.sin(a)))
    for q in range(40):
        for j in range(sec): hf.append((q*sec+j,((q+1)%40)*sec+j,((q+1)%40)*sec+(j+1)%sec,q*sec+(j+1)%sec))
    col=lambda p:mix(STEEL,STEELL,sst(.0,.0026,(p-c).dot(N)+.0035*((p-c).dot(X)/.0225)**2)*.75); m.add(hv,hf,col,lambda p:dict(w)); m.add(*tube([c-X*.0215-N*.0015,c+N*.0008,c+X*.0215-N*.0015],[.0026,.0026,.0026],seg=8,sub=3,caps=2),col,lambda p:dict(w))
# ------------------------------------------------------------------ pogo stick: same measurements as the original one, so the shared physics, grips and spring travel fit
def shield(T):
    """Front plate with the gold protractor from ref/Noni/Equipment/Protractor.svg, upright, flat edge down"""
    HW,ZT,ZB,YF=.0790,1.0440,.8900,-.0480
    def outline(k=1.0,n=17):
        """half outline from the middle of the top to the point"""
        P=[(0,ZT)]+[(HW*x,z) for x,z in ((.45,ZT+.0012),(.80,ZT+.0016),(.94,ZT+.0012),(.995,ZT-.004),(1.0,ZT-.015),(1.0,.995),(.975,.970),(.90,.945),(.76,.924),(.55,.907),(.28,.8955))]+[(0,ZB)]
        c=[Vector((x,z)) for x,z in P]; cz=.978; return [Vector((p.x*k,cz+(p.y-cz)*k)) for p in c]
    def full(k): h=outline(k); return h+[Vector((-p.x,p.y)) for p in h[-2:0:-1]]
    dome=lambda x,z:YF-.0085*max(0,1-(x/HW)**2*.75-((z-.978)/.088)**2*.55)
    def ringed(ks,ys,col):
        L=[full(k) for k in ks]; n=len(L[0]); vs=[];fs=[]
        for P,(mode,y) in zip(L,ys): vs+=[Vector((p.x,(dome(p.x,p.y) if mode else YF)+y,p.y)) for p in P]
        for i in range(len(L)-1):
            for j in range(n): fs.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
        c=Vector((0,0,.978)); a=len(vs); vs.append(Vector((0,dome(0,.978)+ys[-1][1],.978))); fs+=[((len(L)-1)*n+j,a,(len(L)-1)*n+(j+1)%n) for j in range(n)]
        N=(vs[fs[-1][1]]-vs[fs[-1][0]]).cross(vs[fs[-1][2]]-vs[fs[-1][0]]); fs=fs if N.y<0 else [f[::-1] for f in fs]; T.add(vs,fs,col,'x')
    ringed([1.0,1.0,.985,.945,.925],[(0,.020),(0,.002),(1,-.0045),(1,-.0045),(1,.002)],lambda p:mix(GOLD,GOLDL,sst(.98,1.045,p.z)*.7) if p.y<.5 else GOLDD)
    ringed([.930,.80,.60,.40,.20],[(1,.0008)]*5,lambda p:mix(mix(PRED,PREDL,sst(1.00,1.05,p.z)*.35),PREDD,sst(.955,.895,p.z)*.6))
    b=[Vector((p.x,.020+YF,p.y)) for p in full(1.0)]; T.add(b,[tuple(range(len(b)))],PREDD,'x'); T.add(b,[tuple(range(len(b)))[::-1]],PREDD,'x')
    svg=open(os.path.join(HERE,'ref','Noni','Equipment','Protractor.svg'),encoding='utf8').read(); u=.1160/390; at=lambda x,y,o:Vector(((x-200)*u,dome((x-200)*u,.9440+(210-y)*u)+o,.9440+(210-y)*u))
    out=[(10,210),(10,200)]+[(200-190*math.cos(math.pi*i/44),200-190*math.sin(math.pi*i/44)) for i in range(1,44)]+[(390,200),(390,210)]+[(390-380*i/12,210) for i in range(1,12)]
    a0=math.asin(15/135); hole=[(200-135*math.cos(a0+(math.pi-2*a0)*i/34),200-135*math.sin(a0+(math.pi-2*a0)*i/34)) for i in range(35)]+[(334.163-268.326*i/9,185) for i in range(1,9)]
    inner=[(200-162*math.cos(math.pi*i/40),200-162*math.sin(math.pi*i/40)) for i in range(1,40)]; v2,f2=cdt([out],[hole],inner); n=len(v2); vs=[at(x,y,-.0032) for x,y in v2]+[at(x,y,.0004) for x,y in v2]; fs=[]; cnt=set()
    for f in f2: fs.append(f); cnt|={(f[i],f[(i+1)%3]) for i in range(3)}
    N=(vs[f2[0][1]]-vs[f2[0][0]]).cross(vs[f2[0][2]]-vs[f2[0][0]]); up=N.y<0; fs=fs if up else [f[::-1] for f in fs]; fs+=[((b,a,a+n,b+n) if up else (a,b,b+n,a+n)) for a,b in cnt if (b,a) not in cnt]
    T.add(vs,fs,lambda p:mix(hexc('FFCF45'),hexc('FFEC99'),sst(.97,1.005,p.z)*.55),'x')
    for x0,y0,x1,y1 in re.findall(r'M\s*([\d.]+)\s+([\d.]+)\s+L\s*([\d.]+)\s+([\d.]+)',svg)+[('200','185','200','205')]:
        x0,y0,x1,y1=map(float,(x0,y0,x1,y1)); d=Vector((x1-x0,y1-y0)); d.normalize(); k=Vector((-d.y,d.x))*2.0; q=[at(x0+k.x,y0+k.y,-.0038),at(x1+k.x,y1+k.y,-.0038),at(x1-k.x,y1-k.y,-.0038),at(x0-k.x,y0-k.y,-.0038)]; T.add(q,[(0,1,2,3)] if (q[1]-q[0]).cross(q[2]-q[0]).y<0 else [(3,2,1,0)],hexc('874308'),'x')
def pogo():
    T=Mesh(); shine=lambda p,r:sst(.45,.95,-p.x/r*.8-p.y/r*.6)
    T.add(*lathe([(.026,.531),(.046,.531),(.0505,.536),(.0505,.545),(.046,.550),(.0390,.551),(.0385,.557),(.0450,.558),(.0480,.562),(.0480,.578),(.0450,.583),(.0375,.585),(.0360,.590),(.0360,.985),(.030,.992),(.004,.993)],seg=36),lambda p:mix(GOLD,GOLDL,shine(p,.05)*.8) if p.z<.5505 or .5575<p.z<.584 else mix(PRED,PREDL,shine(p,.036)*.85),'x')
    for s in (1,-1):                                                                          # golden foot plates: flat on top, thick rounded edge
        def pl(v):
            v=v.copy(); l=max(abs(v.x)**4+abs(v.y)**4,1e-9)**.25; h=math.hypot(v.x,v.y); q=h/l if h>1e-6 else 1; v.x*=min(q,1.5) if h>1e-6 else 1; v.y*=min(q,1.5) if h>1e-6 else 1; v.z=max(-.80,min(.80,v.z))/.80; return v
        T.add(*ellipsoid((s*.1230,.002,.5600),(.0770,.0430,.0160),seg=44,rings=20,shape=pl),lambda p:mix(mix(GOLDD,GOLD,sst(.545,.560,p.z)),GOLDL,sst(.566,.5755,p.z)*sst(.030,.0,abs(p.y))*.55),'x')
    T.add(*tube([(-.262,0,1.0),(-.13,0,1.0),(0,0,1.0),(.13,0,1.0),(.262,0,1.0)],[.0205,.0208,.0212,.0208,.0205],seg=22,sub=4,caps=3),lambda p:mix(PRED,PREDL,sst(1.006,1.018,p.z)*.8),'x')
    for s in (1,-1): T.add(*ellipsoid((s*.2860,0,1.0),(.0345,.0345,.0345),seg=30,rings=20),lambda p,s=s:mix(mix(GOLDD,GOLD,sst(.968,.995,p.z)),GOLDL,sst(1.1,.45,((p.x-s*.286+.010)/.016)**2+((p.z-1.016)/.013)**2+max(0,p.y+.004)*60)*.95),'x')
    shield(T); L=Mesh(); L.add(*lathe([(.0215,.085),(.0215,.555),(.012,.56)],seg=22),lambda p:mix(hexc('6E6D78'),SILVD,sst(-.02,.02,-p.x)),'x')
    L.add(*lathe([(.006,.0),(.026,.0015),(.0420,.009),(.0500,.022),(.0530,.040),(.0535,.085),(.0500,.0935),(.030,.097),(.018,.098)],seg=32),lambda p:mix(RUBBER,RUBL,sst(.072,.094,p.z)*.7+shine(p,.053)*.35),'x')
    C=Mesh(); N=6.0; pts=[(.0425*math.cos(2*math.pi*N*t),.0425*math.sin(2*math.pi*N*t),.106+(.530-.106)*t) for t in [i/170 for i in range(171)]]
    C.add(*tube(pts,[.0150,.0150],seg=11,sub=1,caps=3),lambda p:mix(hexc('9C9BA8'),hexc('F4F4F9'),sst(-.03,.045,-p.x-p.y*.5)),'x'); return T,L,C

"""Basbousa (rework), step 7: paints textures/Basbousa_Color.png and Basbousa_Eyes.png. Every texel knows its 3D position, so there are no seams.
Markings are placed in the same projections as the reference: face from the front figure, stripes from the back and side figures; colours are sampled from the picture."""
import numpy as np, os, json
from PIL import Image
from scipy.ndimage import map_coordinates, distance_transform_edt, gaussian_filter
from concurrent.futures import ThreadPoolExecutor
import bas_shape as S
H=os.path.dirname(os.path.abspath(__file__)); B=lambda n:os.path.join(H,'build',n); F=np.float32; N=2048
D=np.load(B('model.npz')); UV=np.load(B('uv.npz')); names=json.loads(str(D['names'])); hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in (0,2,4)],F)
def st(a,b,x): t=np.clip((x-a)/(b-a),0,1); return (t*t*(3-2*t)).astype(F)
def mix(a,b,t): t=np.asarray(t,F)[...,None]; return a+(b-a)*t
_r=np.random.default_rng(11).random(1<<20).astype(F)
def h3(q): q=q.astype(np.int64); return _r[(q[:,0]*73856093^q[:,1]*19349663^q[:,2]*83492791)&((1<<20)-1)]
def noise(p,f):
    q=p*f; i=np.floor(q); t=q-i; t=t*t*(3-2*t); o=np.zeros(len(p),F)
    for c in range(8): d=np.array([c&1,c>>1&1,c>>2&1]); w=np.prod(np.where(d,t,1-t),1); o+=w*h3(i+d)
    return o
pos=np.zeros((N,N,3),F); nor=np.zeros((N,N,3),F); pid=np.full((N,N),-1,np.int16)
def raster(i):
    v=D[f'{i}_v']; q=D[f'{i}_q']; uv=UV[f'{i}_luv']*N; fn=np.cross(v[q[:,1]]-v[q[:,0]],v[q[:,2]]-v[q[:,0]]); n=np.zeros_like(v)
    for k in range(4): m=q[:,k]>=0; np.add.at(n,q[m,k],fn[m])
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); L=0
    for f in q:
        c=4 if f[3]>=0 else 3; u=uv[L:L+c]; L+=c
        for t in ((0,1,2),(0,2,3))[:c-2]:
            a,b,d=u[list(t)]; x0,y0=np.floor(np.minimum(np.minimum(a,b),d)-.6).astype(int); x1,y1=np.ceil(np.maximum(np.maximum(a,b),d)+.6).astype(int); X,Y=np.meshgrid(np.arange(max(x0,0),min(x1,N))+.5,np.arange(max(y0,0),min(y1,N))+.5); e=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])
            if abs(e)<1e-9: continue
            w1=((X-a[0])*(d[1]-a[1])-(Y-a[1])*(d[0]-a[0]))/e; w2=((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/e; m=(w1>-.04)&(w2>-.04)&(w1+w2<1.04)
            if not m.any(): continue
            w=np.stack([1-w1-w2,w1,w2],-1)[m]; yy=Y[m].astype(int); xx=X[m].astype(int); j=f[list(t)]; pos[yy,xx]=w@v[j]; nor[yy,xx]=w@n[j]; pid[yy,xx]=i
for i in (0,1): raster(i)
nor/=np.maximum(np.linalg.norm(nor,axis=-1,keepdims=True),1e-6); cov=pid>=0; P=pos[cov]; NR=nor[cov]; HD=pid[cov]==1; print('atlas',round(cov.mean()*100),'%')
G={n:(lambda z:(z['G'],z['lo'],float(z['h'])))(np.load(B(f'sdf_{n}.npz'))) for n in S.PARTS}
def world(p):
    d=np.full(len(p),.12,F)
    for g,lo,h in G.values():
        c=(p-lo)/h; ok=np.all((c>=0)&(c<=np.array(g.shape)-1),-1); d[ok]=np.minimum(d[ok],map_coordinates(g,c[ok].T,order=1))
    return d
def par(f,n=len(P)):
    with ThreadPoolExecutor(8) as ex: return np.concatenate(list(ex.map(f,np.array_split(np.arange(n),48))))
def ao(k):
    a=np.ones(len(k),F)
    for h,w in ((.008,.30),(.020,.34),(.050,.34)): a*=1-w*np.clip((h-world(P[k]+NR[k]*h))/h,0,1)
    return a
AO=par(ao)
# ---- which way the fur lies
ax=np.abs(P[:,0]); s1=np.where(P[:,0]<0,-1,1).astype(F)[:,None]*np.array([1,0,0],F)+np.array([0,1,1],F); Q=P*s1; hs=S.handspace(Q); es=S.earspace(Q); x,y,z=P.T
px=(158.5-ax/.0035).astype(F); py=((1.761-z)/.0035).astype(F)                                                                     # where the point is in the front view, mirrored to her right side
arm=(np.minimum(S.cone(Q,S.SH+S.U1*.05,S.EL,.054,.050),S.cone(Q,S.EL,S.WR+S.U2*.06,.050,.056))<.012)&~HD
tail=np.zeros(len(P),F); td=np.full(len(P),9.,F); tg=np.zeros_like(P); m=np.flatnonzero((y>.24)&(z<1.10)&~HD); n=len(S.TC)
for i in range(n-1):
    a,b=S.TC[i],S.TC[i+1]; e=b-a; t=np.clip((P[m]-a)@e/(e@e),0,1); q=np.linalg.norm(P[m]-a-t[:,None]*e,axis=1)-S.TRR[i]; k=q<td[m]; j=m[k]; td[j]=q[k]; tail[j]=((i+t)/(n-1))[k]; tg[j]=e/np.linalg.norm(e)
ist=(td<.012)&(y>.262); wt_=st(.262,.285,y)*ist; ear=HD&(S.EAR(es)<.012)&(es[:,2]>-.075); ew=ear*st(-.075,-.015,es[:,2]+.012*(par(lambda k:noise(P[k],60))-.5))
face_c=np.array([0,-.150,1.275],F); fl=np.where(HD[:,None],P-face_c,np.array([0,.10,-1],F)+np.stack([x*2.2,y*0,z*0],1)); fl=np.where((HD&(y>.16))[:,None],np.stack([x*2.6,.25+0*y,-1.1+(z-1.45)*2.2*(z>1.45)],1),fl)
chestfl=(~HD)&(y<.06)&(z>.80); fl=np.where(chestfl[:,None],np.stack([x*1.6,0*y-.05,0*z-1],1),fl); fl=np.where(arm[:,None],S.U2.astype(F)*s1,fl); fl=np.where(ist[:,None],tg,fl)
fl=np.where(ear[:,None],S.EA.astype(F)*s1*.55+(np.sign(es[:,:1])*.9)*S.EX.astype(F)*s1,fl)                                          # in the ears the fluff grows from both rims to the middle
fl=fl-NR*(fl*NR).sum(1,keepdims=True); fl/=np.maximum(np.linalg.norm(fl,axis=1,keepdims=True),1e-6)
wob=np.stack([par(lambda k:noise(P[k]+i*3.7,30))-.5 for i in range(3)],1); fl=fl+wob*.55; fl=fl-NR*(fl*NR).sum(1,keepdims=True); fl/=np.maximum(np.linalg.norm(fl,axis=1,keepdims=True),1e-6)       # hairs never lie quite parallel
def strokes(f,step,cnt):
    def g(k):
        o=np.zeros(len(k),F)
        for t in range(cnt): o+=h3(np.floor((P[k]+fl[k]*(t-cnt/2)*step)*f)+int(f))
        return (o/cnt-.5)*np.sqrt(cnt)*1.9
    return par(g)
S1=strokes(560,.0018,12); S2=strokes(300,.0032,13); S3=strokes(130,.0060,12); big=par(lambda k:noise(P[k],24))-.5; mid=par(lambda k:noise(P[k],80))-.5
jag=(S2*.0050+S1*.0030+S3*.0026).astype(F); J=jag/.0035                                                                              # hairy edges for every marking, in metres and in pixels
BASE,LITE,DARK,DARK2,CREAM,TAN,WARM=hx('7D6458'),hx('A08677'),hx('4B3A32'),hx('33261F'),hx('E6CBBE'),hx('BB9D8E'),hx('A37C6A')
C=np.broadcast_to(BASE,P.shape).copy(); C=mix(C,hx('775C50'),st(-.05,.35,big)*.5); bd=~HD; hd=HD&~ear
def band(v,period,phase,lo=.42,hi=.70): return st(lo,hi,.5+.5*np.cos(2*np.pi*(v/period+phase)))
# ---- body: soft wide stripes, higher in the middle of the back
torso=bd&~arm; notail=1-wt_; away=np.clip(st(.050,.100,ax-.012*np.sin(z*60))+st(.060,.12,y),0,1); slope=np.interp(y,[-.02,.10,.20,.32],[-.10,.15,.34,.34]).astype(F)
v=z+slope*ax+.018*big+jag*1.7; sb=band(v,.0770,(-(1.761-.0035*239)/.0770)); C=mix(C,DARK,torso*notail*away*sb*(.62+.26*st(.05,.20,y))*st(.640,.685,z)); C=mix(C,LITE,torso*notail*(1-sb)*st(.2,1.0,S2*.6+S3*.6)*.30)
C=mix(C,DARK,torso*notail*st(.20,.27,y)*st(.055,.006,ax+jag*2)*.42*st(.80,.90,z))                                                    # darker along the spine
u1=(Q-S.SH.astype(F))@S.U1.astype(F); u2=(Q-S.EL.astype(F))@S.U2.astype(F)+S.L1; u=np.where(u1<S.L1,u1,u2); outer=st(-.75,.05,(NR*(S.HB.astype(F)*s1)).sum(1)); ab_=band(u+jag*1.6+.014*big,.0590,.02,.45,.72); C=mix(C,DARK,arm*ab_*.74*st(.215,.185,u)*(.30+.70*outer)); C=mix(C,LITE,arm*(1-ab_)*st(.2,1.0,S2*.6+S3*.6)*.30)
# ---- tail: five dark rings and a long dark tip
tt=tail+jag*1.6; rg=band(tt,.205,-.72/.205,.40,.66); rg=np.where(tail>.80,0,rg); rg=np.maximum(rg,st(.835,.865,tt)); C=mix(C,mix(BASE,LITE,.12),wt_*.8); C=mix(C,DARK,wt_*rg*.94); C=mix(C,DARK2,wt_*st(.86,.93,tt)*.45)
# ---- white chest that runs out into a soft lighter belly, white socks and gloves
front=st(.085,.030,y)*bd*(~arm|(ax<.075)); wch=np.interp(py,[186,192,200,208,216,226,236,248,258,268,277,285],[15,18.5,21.5,21,18.5,15.5,15.5,17.5,15.5,10.5,5,0]).astype(F)*.0035
che=st(.0085,-.0085,ax-wch+jag*2.2+.012*mid)*front*(wch>.001); C=mix(C,mix(hx('C3A597'),CREAM,st(247,205,py+J*2.4)),che*.97); C=mix(C,hx('FBEBE1'),che*st(.45,1.1,S2*.6+S3*.6)*st(240,205,py)*.55); C=mix(C,hx('B08F80'),che*st(.45,1.1,-S2*.6-S3*.6)*.42)
fq=Q-S.FC.astype(F); sock=torso*(z<.70)*st(.670,.626,z+jag*2.6+.012*mid+np.maximum(y-.12,0)*.10); C=mix(C,hx('DDC1B2'),sock*(1-.55*st(.13,.20,y))); gl=st(-.026,.034,hs[:,0]+jag*2.6+.012*mid)*(arm|(np.linalg.norm(hs-[.04,0,0],axis=1)<.09))*bd; C=mix(C,hx('DBBEAF'),gl)
near=bd&(np.linalg.norm(hs-[.045,0,0],axis=1)<.085); pal=near&(hs[:,2]<.0); PADC,PADL=hx('EE8A83'),hx('F9AFA7'); pd=np.sqrt(((hs[:,0]-.034)/.0230)**2+((hs[:,1])/(.0270-.006*np.clip((hs[:,0]-.034)/.02,-1,1)))**2); pm=pal*st(1.05,.95,pd)*st(-.022,-.030,hs[:,2])
for a,b in S.TOES: pm=np.maximum(pm,pal*st(1.08,.94,np.sqrt(((hs[:,0]-a-.001)/.0122)**2+((hs[:,1]-b)/.0100)**2))*st(-.010,-.015,hs[:,2]))
sole=bd&(z<.566)&(NR[:,2]<-.35); pm=np.maximum(pm,sole*st(1.06,.94,np.sqrt((fq[:,0]/(.0360-.007*np.clip(-fq[:,1]/.04+.4,-1,1)))**2+((fq[:,1]-.010)/.0350)**2)))
for a,b in S.FT: pm=np.maximum(pm,sole*st(1.08,.92,np.hypot((fq[:,0]-a*.95)/.0140,(fq[:,1]-b-.012)/.0160)))
cr=np.zeros(len(P),F)
for a,b in zip(S.TOES,S.TOES[1:]): cr=np.maximum(cr,near*st(.0028,.0008,np.abs(hs[:,1]-(a[1]+b[1])/2))*st(.045,.060,hs[:,0])*(hs[:,2]>-.010))
for a,b in zip(S.FT,S.FT[1:]): cr=np.maximum(cr,bd*st(.0030,.0010,np.abs(fq[:,0]-(a[0]+b[0])/2))*st(-.044,-.062,fq[:,1])*(z<.640)*(z>.560))
C=mix(C,hx('6A4A3E'),cr*.85)
# ---- head: base tone, darker at the back with streaks that run down from the crown
fr=st(.07,-.01,y); bk=st(.10,.22,y); C=mix(C,hx('5E483E'),hd*bk*.80); C=mix(C,DARK2,hd*bk*st(.10,.85,S3*.75+S2*.35+.35*np.cos(ax*62))*.62); C=mix(C,LITE,hd*bk*st(.20,1.00,S3*.45+S2*.65+S1*.25)*st(1.12,1.20,z+.02*big)*.66); C=mix(C,DARK2,hd*st(.02,.14,y)*st(1.495,1.545,z)*.55)
def el(u0,v0,ru,rv,ang=0):
    c,s=np.cos(np.radians(ang)),np.sin(np.radians(ang)); du,dv=px-u0,py-v0; return np.hypot((du*c+dv*s)/ru,(-du*s+dv*c)/rv)
hf=hd*fr
C=mix(C,hx('5A453B'),hd*st(110,86,py)*(1-bk)*.72)                                                                                     # darker forehead and crown
C=mix(C,mix(TAN,hx('C4A596'),st(110,103,py)),hf*st(1.28,.62,el(127.5,121,29,19)+J*.055)*.90)                                                    # light spectacles
C=mix(C,WARM,hf*st(9.5,4.0,158.5-px+J*.7)*st(119,128,py)*st(147,141,py)*.90); C=mix(C,hx('6C5146'),hf*st(8.5,3.0,158.5-px+J*.8)*st(131,121,py)*st(108,114,py)*.60)                # warm bridge of the nose, darker between the eyes
edge=np.interp(px,[88,96,104,112,120,128,136,142,147,150.5,158.5],[176,172,167.5,162,155.5,149.5,145.4,143.4,142.4,143.5,141.5]).astype(F)       # upper edge of the white muzzle
mz=st(-4.2,3.4,py-edge+J*1.5+3*mid); mz=mz*st(100,121,px+J*1.6); C=mix(C,mix(hx('D8BDB0'),CREAM,st(118,142,px)),hd*st(.10,.03,y)*mz*.97); C=mix(C,hx('B99A8C'),hd*st(172,181,py)*mz*.75)
def line(pts,w,al=.92,sl=.35,dark=None):
    """painted dark marking on both sides: (px, py) in the front view, w = half width in pixels in the middle; pointed ends"""
    global C
    c=S.spline([(a,b,0) for a,b in pts],8)[:,:2]; best=np.full(len(P),99.,F); T=np.zeros(len(P),F); k=np.flatnonzero(hd&(y<.20)); X,Y=px[k],py[k]; bb=np.full(len(k),99.,F); tt=np.zeros(len(k),F)
    for i in range(len(c)-1):
        e=c[i+1]-c[i]; t=np.clip(((X-c[i,0])*e[0]+(Y-c[i,1])*e[1])/(e@e),0,1); d=np.hypot(X-c[i,0]-t*e[0],Y-c[i,1]-t*e[1]); q=d<bb; bb[q]=d[q]; tt[q]=((i+t)/(len(c)-1))[q]
    r=1.15*w*np.sin(np.pi*np.clip(tt,.03,.97))**.60; o=np.zeros(len(P),F); o[k]=st(1.75,.40,(bb+J[k]*sl)/np.maximum(r,.05))*al; return o
A=np.zeros(len(P),F); fm=hf
for pts,w in (([(158.5,64),(158.5,78),(158.5,92),(158.5,107)],2.7),([(153.6,64),(153.2,78),(154.2,92),(156.4,109)],1.5),([(147.5,66),(147.3,80),(149.3,94),(153.0,111)],2.5),([(140.5,72),(141.0,82),(143.6,92),(146.6,101)],1.5),([(135.2,78),(135.9,88),(138.1,98),(140.6,109)],2.5),([(128.5,79),(130.3,86),(133.2,93),(135.6,99)],1.3),([(152.0,103),(154.6,108),(156.5,114),(157.6,121)],1.3),([(158.5,104),(158.5,111),(158.5,118),(158.5,124)],1.5)): A=np.maximum(A,line(pts,w))
B_=np.zeros(len(P),F)
for pts,w in (([(128,83),(119,86.5),(111,92),(104,100)],3.0),([(124,91),(115,94),(107,99.5),(100,107)],2.6),([(119,100),(111,103),(104,108),(98,113)],1.8),([(133,77),(124,77),(115,80),(107,86)],2.2)): B_=np.maximum(B_,line(pts,w,.80,.8))
C=mix(C,mix(DARK,DARK2,.65),np.maximum(fm*A,hd*st(.14,.06,y)*B_))
# side of the head: streaks that sweep back from the outer corner of the eye (third figure); w runs along the cheek
sp=(583-(y-.108)/.0035).astype(F); sy=py-8*st(110,150,py)                                                                          # pixel in the side view
def side(pts,w,al=.8):
    c=S.spline([(a,b,0) for a,b in pts],8)[:,:2]; k=np.flatnonzero(hd&(ax>.085)); X,Y=sp[k],sy[k]; bb=np.full(len(k),99.,F); tt=np.zeros(len(k),F)
    for i in range(len(c)-1):
        e=c[i+1]-c[i]; t=np.clip(((X-c[i,0])*e[0]+(Y-c[i,1])*e[1])/(e@e),0,1); d=np.hypot(X-c[i,0]-t*e[0],Y-c[i,1]-t*e[1]); q=d<bb; bb[q]=d[q]; tt[q]=((i+t)/(len(c)-1))[q]
    r=w*np.sin(np.pi*np.clip(tt,.04,.96))**.55; o=np.zeros(len(P),F); o[k]=st(1.6,.45,(bb+J[k]*.75)/np.maximum(r,.05))*al; return o
A=np.zeros(len(P),F)
for pts,w,al in (([(605,117),(590,121),(572,128),(552,134),(533,136)],3.4,.88),([(597,130),(580,135),(562,142),(543,147)],2.9,.78),([(610,139),(596,142),(580,148),(566,155),(554,160)],2.2,.62),([(604,105),(588,108),(572,114),(558,119)],2.3,.60),([(618,97),(604,96),(590,99),(577,104)],2.1,.55),([(616,88),(604,86),(592,88),(580,94)],2.3,.60)): A=np.maximum(A,side(pts,w,al))
C=mix(C,DARK,hd*st(.088,.125,ax)*A*(1-mz*.8))
C=mix(C,hx('8A6354'),hf*st(1.15,.80,el(158.5,146,11.5,7.5))*(1-st(1.0,.6,el(158.5,146,9,5.5)))*.35)
# ---- ears: brown outside, pink inside with pale fluff that grows in from the rims
inn=ear*st(.0050,.0005,S.EAI(es))*(es[:,1]<.030); er=np.hypot(es[:,0]/.080,(es[:,2]-.05)/.17); C=mix(C,hx('765B4D'),ew*.90); C=mix(C,DARK,ear*(1-inn)*st(.180,.245,es[:,2])*.55); C=mix(C,LITE,ear*(1-inn)*st(.4,1.2,S2*.7+S1*.4)*.30)
pk=mix(hx('B98B7E'),hx('D9AC9E'),st(-.03,.09,es[:,2])); pk=mix(pk,hx('C08C7F'),st(.62,.98,er)*.6); C=mix(C,pk,inn); fluff=inn*st(.10,.95,S2*.60+S3*.35+S1*.25)*np.clip(st(.016,.062,np.abs(es[:,0])*(1+.0*es[:,2]))*st(.15,.05,es[:,2])+st(.03,-.03,es[:,2]),0,1); C=mix(C,hx('F1D7CB'),fluff*.72); C=mix(C,hx('9C6E62'),inn*st(-.02,-.050,es[:,2])*.45)
# ---- single hairs, soft shading in the corners
q=S1*.62+S2*.50+S3*.30; k=np.where(inn>.5,.45,1); C=mix(C,C*np.array([.62,.60,.60],F),st(.25,1.35,-q)*.62*k); C=mix(C,np.minimum(C*1.34+.035,1),st(.25,1.35,q)*.55*k)
C=mix(C,PADC,pm); C=mix(C,PADL,pm*st(-.6,-1.0,(NR*(S.HB.astype(F)*s1)).sum(1))*.55); C=C*(.60+.40*st(.30,.95,AO))[:,None]*np.array([1,.985,.975],F)**((1-AO)[:,None]*2)
img=np.zeros((N,N,3),F); img[cov]=np.clip(C,0,1); idx=distance_transform_edt(~cov,return_distances=False,return_indices=True); img=img[idx[0],idx[1]]
# ---- mouth corner and flat swatches (same layout as Noni)
MU=(.004,.924,.300,.996); a0,b0,a1,b1=[int(t*N) for t in MU]; X,Y=np.meshgrid(np.linspace(-1,1,a1-a0),np.linspace(0,1,b1-b0)); m=np.broadcast_to(hx('9C4644'),X.shape+(3,)).copy(); m=mix(m,hx('6E2A2E'),st(.50,1.0,Y)); tg_=np.hypot(X/.70,(Y-.16)/.50); m=mix(m,hx('E77F79'),st(1.03,.95,tg_)); m=mix(m,hx('F6A29B'),.6*st(.9,.25,np.hypot(X/.62,(Y-.36)/.26))); m=mix(m,hx('3E2220'),np.maximum(st(.955,.985,np.abs(X)),st(.05,.015,Y))*.9); img[b0:b1,a0:a1]=m
def sw(x0,x1,c): img[int(.924*N):int(.996*N),int(x0*N):int(x1*N)]=c
sw(.31,.36,hx('15100E')); sw(.365,.41,hx('54362D')); r_=lambda x0,x1:np.meshgrid(np.linspace(0,1,int(x1*N)-int(x0*N)),np.linspace(0,1,int(.996*N)-int(.924*N)))
a_,b_=r_(.42,.52); FZ=np.load(os.path.join(H,'build','face.npz')); Lp=FZ['lidR_BlinkR'].reshape(7,-1,3); nr_,nt_=Lp.shape[:2]; h,w=a_.shape      # eyelid: the very fur it closes over, taken from the painted head; darker towards the lash line
pos=np.stack([map_coordinates(Lp[...,k],[(1-b_).ravel()*(nr_-1),a_.ravel()*(nt_-1)],order=1) for k in range(3)],1); from scipy.spatial import cKDTree
k=np.flatnonzero(HD&(P[:,1]<.06)&(P[:,0]<-.03)&(P[:,0]>-.21)&(P[:,2]>1.25)&(P[:,2]<1.42)); d,i=cKDTree(P[k]).query(pos,k=4); wq=1/np.maximum(d,1e-5); L_=((C[k][i]*wq[...,None]).sum(1)/wq.sum(1,keepdims=True)).reshape(h,w,3); L_=mix(L_,L_*np.array([.80,.76,.74],F),st(.22,.0,b_)*.8); L_=mix(L_,L_*.88,st(.86,1.0,b_)*.6); sw(.42,.52,L_)
a_,b_=r_(.53,.58); L_=mix(hx('6C3831'),hx('86493F'),st(.10,.75,b_)); L_=mix(L_,hx('A96C5F'),st(.62,.88,b_)*st(1.0,.92,b_)*.85); sw(.53,.58,L_)                                                       # nose, bottom to top
sw(.59,.63,hx('2A1612'))                                                                                                           # nostrils
Image.fromarray((np.clip(img[::-1],0,1)*255+.5).astype(np.uint8)).save(os.path.join(H,'textures','Basbousa_Color.png'))
# ---- eyes, traced from the front view in its pixels. Left half = her left eye (mirrored), right half = her right eye; 37.5 reference pixels fill .45 of the width
W2,H2=2048,1024; X,Y=np.meshgrid((np.arange(W2)+.5)/W2,(np.arange(H2)+.5)/H2); lf=X<.5; px=np.where(lf,128-(X-.25)/.45*37.5,128+(X-.75)/.45*37.5).astype(F); py=(127.3-(Y-.5)/.90*37.5).astype(F)
sm=lambda q,w=.035:st(1+w,1-w,q); lidy=np.interp(px,[113.8,115.2,117.4,120.4,123.8,127.4,131,134.3,137.1,139.3,140.9,142.3],[124,120.5,118.4,116.8,115.8,115.7,116.7,118.7,121.4,124.4,127.4,133.4]).astype(F)                     # lower edge of the upper liner
e=mix(np.broadcast_to(hx('EFDCD0'),X.shape+(3,)),hx('FCF1E6'),st(127,138,py)); e=mix(e,hx('D9C0B4'),st(118.5,114.5,px)*.75); e=mix(e,hx('A78C81'),st(5.2,1.4,py-lidy)*.85)
ir=el(131.9,126.4,10.5,12.4,-4); rr=np.clip(ir,0,1); an=np.arctan2(py-126.4,px-131.9); fib=.5+.5*np.sin(an*41+2.6*np.sin(an*9)); IC=mix(hx('524D2D'),hx('77723F'),st(117,128,py)); IC=mix(IC,hx('A09B60'),st(127,137.5,py)*.92); IC=mix(IC,hx('C2BD84'),fib*st(.60,.72,rr)*st(.95,.82,rr)*st(122,134,py)*.45); IC=mix(IC,hx('4A4626'),st(6.5,1.5,py-lidy)*.75); IC=mix(IC,hx('2E2716'),st(.885,.975,rr)*.90)
e=mix(e,hx('8D7568'),st(1.12,1.0,ir)*.35); e=mix(e,IC,sm(ir,.022)); pu=el(132.4,125.8,6.7,9.7,-3); e=mix(e,hx('413C20'),st(1.22,1.0,pu)*sm(ir,.022)*.65); e=mix(e,mix(hx('0F0C0B'),hx('241E1A'),st(120,134,py)),sm(pu,.03))
hl=el(np.where(lf,133.6,129.3),120.9,2.45,2.35); e=mix(e,hx('15100E'),st(1.30,1.05,hl)*.6*sm(ir,.03)); e=mix(e,hx('FFFFFF'),sm(hl,.06)); e=mix(e,hx('DDE0C0'),st(1.1,.7,el(np.where(lf,131.0,134.6),131.6,1.5,1.1))*.32)
Image.fromarray((np.clip(e[::-1],0,1)*255+.5).astype(np.uint8)).save(os.path.join(H,'textures','Basbousa_Eyes.png')); print('painted')

"""Basbousa, step 7: paints textures/Basbousa_Color.png and Basbousa_Eyes.png. Every texel knows its 3D position, so there are no seams."""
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
arm=(np.minimum(S.cone(Q,S.SH+S.U1*.05,S.EL,.055,.050),S.cone(Q,S.EL,S.WR+S.U2*.06,.052,.056))<.012)&~HD
tail=np.zeros(len(P),F); td=np.full(len(P),9.,F); tg=np.zeros_like(P); m=np.flatnonzero((y>.235)&(z<1.12)&~HD); n=len(S.TC)
for i in range(n-1):
    a,b=S.TC[i],S.TC[i+1]; e=b-a; t=np.clip((P[m]-a)@e/(e@e),0,1); q=np.linalg.norm(P[m]-a-t[:,None]*e,axis=1)-S.TRR[i]; k=q<td[m]; j=m[k]; td[j]=q[k]; tail[j]=((i+t)/(n-1))[k]; tg[j]=e/np.linalg.norm(e)
ist=td<.012; ear=HD&(S.EAR(es)<.012)&(es[:,2]>-.055)
fl=np.where(HD[:,None],P-np.array([0,-.20,1.255],F),np.array([0,.15,-1],F)+np.stack([x*1.2,y*0,z*0],1)); fl=np.where(arm[:,None],S.U2.astype(F)*s1+[0,0,0],fl); fl=np.where(ist[:,None],tg,fl); fl=np.where(ear[:,None],S.EA.astype(F)*s1+NR*0+ (es[:,:1]*4)*S.EX.astype(F)*s1,fl)
fl=fl-NR*(fl*NR).sum(1,keepdims=True); fl/=np.maximum(np.linalg.norm(fl,axis=1,keepdims=True),1e-6)
def strokes(f,step,cnt):
    def g(k):
        o=np.zeros(len(k),F)
        for t in range(cnt): o+=h3(np.floor((P[k]+fl[k]*(t-cnt/2)*step)*f)+int(f))
        return (o/cnt-.5)*np.sqrt(cnt)*1.9
    return par(g)
S1=strokes(620,.0016,12); S2=strokes(260,.0034,12); big=par(lambda k:noise(P[k],26))-.5; mid=par(lambda k:noise(P[k],85))-.5; jag=S2*.0045+S1*.002          # jag: hairy edges for every marking
BASE,DARK,DARK2,LIGHT,WARM,TAN=hx('88736A'),hx('4E3C34'),hx('3C2E2A'),hx('E4CFC3'),hx('A38473'),hx('B49C8C')
C=np.broadcast_to(BASE,P.shape).copy(); C=mix(C,WARM,st(-.1,.35,big)*.35)
# ---- body stripes
bd=~HD; side=st(.030,.085,ax)*1+st(.10,.16,y); side=np.clip(side,0,1); ph=(z+.30*np.minimum(ax,.16)-.10*(y-.15)+.012*big*2+jag)/.0560; band=.5+.5*np.cos(2*np.pi*ph); torso=bd&~arm&~ist
leg=torso&(z<.80)&(ax>.045); C=mix(C,DARK,torso*side*st(.40,.66,band)*.86*st(.60,.655,z)); back=torso&(y>.20); C=mix(C,DARK,back*st(.028,.006,ax+jag*1.4)*.45*st(.75,.85,z))
u=(Q-S.SH.astype(F))@S.U1.astype(F)*(1-st(.10,.14,(Q-S.SH.astype(F))@S.U1.astype(F)))+((Q-S.EL.astype(F))@S.U2.astype(F)+S.L1)*st(.10,.14,(Q-S.SH.astype(F))@S.U1.astype(F)); aband=.5+.5*np.cos(2*np.pi*(u+jag+.008*big)/.0500+.6); outer=st(-.6,.1,(NR*(S.HB.astype(F)*s1)).sum(1)); C=mix(C,DARK,arm*st(.42,.68,aband)*.84*st(.215,.17,u)*(.35+.65*outer))
tb=.5+.5*np.cos(2*np.pi*(tail*6.4+jag*5+.12)); C=mix(C,TAN*.98,ist*.25); C=mix(C,DARK,ist*st(.36,.60,tb)*.92); C=mix(C,DARK2,ist*st(.845,.875,tail+jag*3))
# ---- white chest, soft belly, socks
front=st(.10,.045,y)*bd*~arm; wch=np.interp(z,[.72,.80,.88,.94,1.0,1.05,1.09],[.045,.052,.046,.044,.056,.066,.060]).astype(F); che=st(.010,-.012,ax-wch+jag*2.6+.012*mid)*front; C=mix(C,mix(hx('BFA698'),LIGHT,st(.86,.97,z+jag*2)),che*.96)
sock=bd&(z<.70); C=mix(C,LIGHT*.985,sock*st(.655,.625,z+jag*1.8+.010*mid)*st(.20,.13,y)); gl=st(-.012,.014,hs[:,0]+jag*1.8+.010*mid)*(arm|(np.linalg.norm(hs-[.04,0,0],axis=1)<.09))*bd; C=mix(C,LIGHT*.985,gl)
near=bd&(np.linalg.norm(hs-[.045,0,0],axis=1)<.085); pal=near&(hs[:,2]<.0)
PADC,PADL=hx('EE8F88'),hx('F8AFA6'); pd=np.sqrt(((hs[:,0]-.034)/.0225)**2+((hs[:,1])/(.0265-.006*np.clip((hs[:,0]-.034)/.02,-1,1)))**2); pm=pal*st(1.06,.96,pd)*st(-.022,-.030,hs[:,2])
for a,b in S.TOES: pm=np.maximum(pm,pal*st(1.10,.95,np.sqrt(((hs[:,0]-a-.001)/.0118)**2+((hs[:,1]-b)/.0098)**2))*st(-.010,-.015,hs[:,2]))
# toe creases on paws and feet
for q0 in (0,):
    cr=np.zeros(len(P),F)
    for a,b in zip(S.TOES,S.TOES[1:]): cr=np.maximum(cr,near*st(.0026,.0008,np.abs(hs[:,1]-(a[1]+b[1])/2))*st(.045,.060,hs[:,0])*(hs[:,2]>-.010))
    fq=Q-S.FC.astype(F)
    for a,b in zip(S.FT,S.FT[1:]): cr=np.maximum(cr,bd*st(.0028,.0009,np.abs(fq[:,0]-(a[0]+b[0])/2*1.0))*st(-.052,-.068,fq[:,1])*(z<.645)*(z>.56))
    C=mix(C,hx('8A6A5E'),cr*.75)
# ---- head
hd=HD&~ear; fr=st(.06,-.02,y); C=mix(C,DARK,hd*st(.05,.42,S2*.40+S1*.1+big*.55+.10*np.cos(ax*88))*st(.10,.22,y)*.72)                                             # darker brushed strands at the back
low=1.2500-.62*np.maximum(ax-.045,0)**1.0-.0*ax; mz=st(.014,-.014,z-np.interp(ax,[0,.03,.06,.10,.14,.18,.22],[1.246,1.250,1.262,1.250,1.222,1.185,1.150])+jag*2.6+.010*mid)*fr*hd; C=mix(C,mix(hx('CDB4A6'),LIGHT,st(.16,.08,ax)),mz*st(.215,.155,ax+jag*2))
eyer=np.sqrt(((ax-.0905)/.092)**2+((z-1.327)/.068)**2); C=mix(C,TAN*1.06,hd*fr*st(1.02,.72,eyer+jag*5)*.85); C=mix(C,hx('9A7D6C'),hd*fr*st(.030,.010,ax+jag)*st(1.245,1.262,z)*st(1.42,1.36,z)*.75)          # light spectacles, warm nose bridge
def line(pts,w0,al=1.0,w=None):
    """painted dark marking on both sides: pts (|x| or y, z) in the front view"""
    global C
    c=S.spline([(a,b,0) for a,b in pts],8)[:,:2]; best=np.full(len(P),9.,F); T=np.zeros(len(P),F)
    for i in range(len(c)-1):
        e=c[i+1]-c[i]; X=ax if w is None else w; t=np.clip(((X-c[i,0])*e[0]+(z-c[i,1])*e[1])/(e@e),0,1); d=np.hypot(X-c[i,0]-t*e[0],z-c[i,1]-t*e[1]); k=d<best; best[k]=d[k]; T[k]=((i+t)/(len(c)-1))[k]
    r=w0*np.minimum(1,.35+2.2*T)*np.maximum(0,1-T**5); return st(1.35,.60,(best+jag*1.05)/np.maximum(r,1e-4))*al
fm=hd*st(.16,.05,y); A=np.zeros(len(P),F)
for pts,w in (([(.0,1.375),(.002,1.42),(.004,1.47),(.006,1.555)],.0058),([(.014,1.365),(.017,1.41),(.022,1.46),(.030,1.555)],.0072),([(.034,1.378),(.042,1.415),(.047,1.455),(.056,1.53)],.0070),([(.060,1.392),(.072,1.420),(.083,1.450),(.095,1.495)],.0068),([(.092,1.396),(.110,1.415),(.128,1.435),(.146,1.462)],.0062),([(.026,1.350),(.029,1.368),(.036,1.386),(.045,1.402)],.0040)): A=np.maximum(A,line(pts,w))
C=mix(C,DARK,fm*A*.92); A=np.zeros(len(P),F); w=np.hypot(np.maximum(ax-.10,0),np.maximum(y+.09,0))*1.0+.10                                        # cheek lines wrap round the side of the head
for pts,r in (([(.158,1.314),(.21,1.300),(.27,1.268),(.34,1.225),(.42,1.175)],.0085),([(.150,1.262),(.19,1.252),(.25,1.222),(.31,1.180),(.36,1.145)],.0080),([(.23,1.345),(.29,1.325),(.36,1.285),(.44,1.225)],.0085)): A=np.maximum(A,line(pts,r,1,w))
C=mix(C,DARK,hd*st(.095,.125,ax)*A*.80); C=mix(C,DARK,hd*st(.19,.24,y)*st(.36,.62,.5+.5*np.cos(2*np.pi*(z+.22*ax+jag*1.6+.02*big)/.075))*.16*st(1.10,1.16,z)*st(1.50,1.42,z))
C=mix(C,hx('6B4A40'),hd*fr*st(1.1,.75,np.sqrt((ax/.0315)**2+((z-1.247)/.0205)**2))*.55)
# ---- ears: brown outside, pink inside with pale fluff
ins=ear&((S.EAI(es)<.0045)); inn=ear*st(-.0010,-.0055,S.EAR(es))*st(-.050,-.012,es[:,2]+jag*3); C=mix(C,hx('8C7365')*1.0,ear*.85); C=mix(C,DARK,ear*(1-inn)*st(.155,.215,es[:,2])*.7); pk=mix(hx('D69B8E'),hx('EBB9AC'),st(-.02,.12,es[:,2])); C=mix(C,pk,inn)
fluff=inn*st(.20,.95,S2*.55+S1*.25+.55)*np.clip(st(.030,.085,np.abs(es[:,0]))+st(.06,-.03,es[:,2]),0,1); C=mix(C,hx('F3DCD0'),fluff*.62)
# ---- hair strokes, soft shading
C=C*(1+.085*S1+.075*S2+.05*mid)[:,None]*np.where(inn[:,None]>.5,1,1); C=mix(C,PADC,pm); C=mix(C,PADL,pm*st(-.6,-1.0,(NR*(S.HB.astype(F)*s1)).sum(1))*.55); C=C*(.60+.40*st(.30,.95,AO))[:,None]*np.array([1,.985,.975],F)**((1-AO)[:,None]*2)
img=np.zeros((N,N,3),F); img[cov]=np.clip(C,0,1); idx=distance_transform_edt(~cov,return_distances=False,return_indices=True); img=img[idx[0],idx[1]]
# ---- mouth corner and flat swatches (same layout as Salem)
MU=(.004,.924,.300,.996); a0,b0,a1,b1=[int(t*N) for t in MU]; X,Y=np.meshgrid(np.linspace(-1,1,a1-a0),np.linspace(0,1,b1-b0)); m=np.broadcast_to(hx('7E2C30'),X.shape+(3,)).copy(); m=mix(m,hx('5C1F27'),st(.55,.95,Y)); tg=np.hypot(X/.60,(Y-.12)/.52); m=mix(m,hx('EC7F78'),st(1.03,.95,tg)); m=mix(m,hx('F6A39A'),.6*st(.8,.25,np.hypot(X/.6,(Y-.30)/.28))); m=mix(m,hx('5A352E'),np.maximum(st(.955,.985,np.abs(X)),st(.05,.015,Y))*.8); img[b0:b1,a0:a1]=m
img[int(.924*N):int(.996*N),int(.32*N):int(.36*N)]=hx('1A1314'); img[int(.924*N):int(.996*N),int(.37*N):int(.41*N)]=hx('4B312B')
Image.fromarray((np.clip(img[::-1],0,1)*255+.5).astype(np.uint8)).save(os.path.join(H,'textures','Basbousa_Color.png'))
# ---- eyes: left half = her left eye, right half = her right eye
W2,H2=2048,1024; X,Y=np.meshgrid((np.arange(W2)+.5)/W2,(np.arange(H2)+.5)/H2); e=np.broadcast_to(hx('FBF3EC'),X.shape+(3,)).copy()
for cx,sd in ((.25,1),(.75,-1)):
    hm=(X<.5) if cx<.5 else (X>=.5); u=(X-cx)/.17+sd*.17; v=(Y-.5)/.35; iu,iv=u/.70,(v-.00)/.905; r=np.hypot(iu,iv); an=np.arctan2(iv,iu); fib=.5+.5*np.sin(an*46+3*np.sin(an*7)); e=mix(e,hx('D9C8BF'),hm*.60*st(.35,1.05,v)); ir=mix(hx('6E6B35'),hx('B4B068'),st(.35,-.85,iv)*st(.25,.75,r)); ir=mix(ir,hx('C9C67E'),.35*fib*st(.45,.62,r)*st(.92,.75,r)*st(.5,-.4,iv)); ir=mix(ir,hx('3F3C20'),st(.80,.96,r)); ir=mix(ir,hx('5A5729'),st(.1,.9,iv)*.55)
    ir=mix(ir,hx('120E0F'),st(1.03,.95,np.hypot(iu/.575,iv/.70))); e=mix(e,ir,hm*st(1.012,.985,r)); e=mix(e,hx('FFFFFF'),hm*st(1.05,.95,np.hypot((u+.20)/.150,(v-.40)/.165))); e=mix(e,hx('FFFFFF'),hm*.75*st(1.1,.9,np.hypot((u-.235)/.065,(v+.40)/.075)))
Image.fromarray((np.clip(e[::-1],0,1)*255+.5).astype(np.uint8)).resize((1024,512),Image.LANCZOS).save(os.path.join(H,'textures','Basbousa_Eyes.png')); print('painted')

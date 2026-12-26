"""Noni, step 1: sculpts head (with ears) and body (arms, legs, tail) as distance fields -> build/parts.npz.
Metres, she looks along -Y, +X is her LEFT, soles at z=.557 (top of the pogo pegs). Measured from ref/Noni/Outfit/Front.png: 1 px = 1.209 mm;
depths from Turnaround/090_Right.png. The legs and torso are shorter than on the board (Zm): the head stays where it is and the ground comes up to G0;
noni_build.py moves everything down by DZ, so that the soles end at z=.557 again. Rest pose: arms down at 45 degrees, legs slightly apart (Rig/T_Front.png)."""
import numpy as np, os, sys, time
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','Salem'))
from salem_shape import V,smin,smax,ell,cone,sup,rot,Loft,spline,F
from skimage.measure import marching_cubes
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); nz=lambda v:np.asarray(v,float)/np.linalg.norm(v)
G0,DZ=.657,.100
def Zm(z): return np.interp(z,[0,.557,.660,.920,1.300,9],[.100,.657,.760,.947,1.300,9])                  # height on the board -> height of the shorter Noni
def M_(p): p=np.array(p,float); p[...,2]=Zm(p[...,2]); return p
def ab(P): return np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1)
# ---------------------------------------------------------------- head
HEAD=Loft([(1.2985,.050,.034,.160),(1.3075,.088,-.006,.196),(1.3184,.116,-.031,.224),(1.3293,.137,-.046,.244),(1.344,.158,-.055,.263),(1.362,.1735,-.0605,.279),(1.380,.1850,-.0640,.290),(1.398,.1900,-.0658,.296),(1.420,.1925,-.0670,.300),(1.444,.1900,-.0672,.301),(1.466,.1825,-.0668,.300),(1.483,.1745,-.0652,.2975),(1.500,.1660,-.0630,.294),(1.5175,.1545,-.0590,.288),(1.5336,.1430,-.0515,.280),(1.5517,.1295,-.0404,.269),(1.566,.1175,-.0280,.257),(1.580,.1035,-.0135,.243),(1.5916,.0890,.0035,.229),(1.602,.0725,.0250,.210),(1.610,.0510,.0500,.180),(1.6165,.0200,.0850,.140)],2.10)      # front: Outfit/Front.png, depth: Turnaround/090_Right.png, both measured in pixels
EA=nz([.33,.06,.94]); EC=np.array([.1425,.140,1.5640]); EN=nz(np.array([.72,-1,.08])-EA*(np.array([.72,-1,.08])@EA)); EX=-np.cross(EA,EN)      # ear axis (to the tip), centre, opening direction, width (outwards)
def earspace(Q): d=Q-EC.astype(F); return np.stack([d@EX.astype(F),-(d@EN.astype(F)),d@EA.astype(F)],-1)          # x outwards, y backwards, z to the tip
def EAR(q): return ell(q,(0,.006,0),(.0745,.0480,.0915))
def EAI(q): return ell(q,(.003,-.045,-.002),(.0565,.0570,.0720))
def ear(Q): q=earspace(Q); return smax(EAR(q),-EAI(q),.008)
def head(P):
    Q=ab(P); d=HEAD(P)
    m=smin(ell(Q,(.0290,-.0560,1.3865),(.0440,.0420,.0310)),ell(P,(0,-.0520,1.4170),(.0430,.0500,.0350)),.012)     # muzzle pads (their lower edge is the smile), dome of the nose
    d=smin(d,ell(P,(0,-.0340,1.3440),(.046,.0370,.0260)),.022); d=smin(d,m,.016)                                 # small chin, muzzle with a clear step under the forehead
    e=ear(Q); d=smin(d,np.maximum(e,-(P[...,2]-1.455)),.012)
    neck=smax(cone(P,(0,.106,1.20),(0,.108,1.33),.0665,.070),1.246-P[...,2],.006); return smin(d,neck,.018)
def expr(v):
    """expressions that move the head itself: vertices -> {name: moved vertices}"""
    st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1)); x,y,z=v.T; X=np.abs(x)
    jaw=st(1.366,1.332,z)*st(.05,-.03,y)*st(.125,.045,X); g=np.exp(-(((X-.086)/.032)**2+((z-1.402)/.024)**2))*(y<.03); ch=np.stack([np.sign(x)*g*.003,-g*.005,g*.007],1)
    return {'Open':v+np.stack([0*jaw,.003*jaw,-.015*jaw],1)+ch*.5,'Smile':v+ch*.7,'Happy':v+ch}
# ---------------------------------------------------------------- body
TORSO=Loft([(float(Zm(r[0])),*r[1:]) for r in [(.835,.050,.070,.170),(.855,.090,.045,.196),(.885,.116,.026,.213),(.925,.127,.012,.218),(.965,.121,.004,.212),(1.01,.106,.001,.194),(1.06,.091,.003,.176),(1.11,.081,.007,.167),(1.16,.079,.014,.166),(1.205,.076,.026,.166),(1.24,.066,.040,.164),(1.275,.060,.047,.163),(1.31,.058,.050,.162)]],2.1)
SH=np.array([.0800,.098,1.190]); U1=nz([.73,-.03,-.68]); U2=nz([.70,-.12,-.70]); L1,L2=.104,.092; EL=SH+U1*L1; WR=EL+U2*L2
HB=nz(np.array([.70,.05,.71])-U2*(np.array([.70,.05,.71])@U2)); HY=np.cross(HB,U2); HK=.90                       # back of the paw, sideways across the toes, size of the paw
def handspace(Q): d=(Q-WR.astype(F))/HK; return np.stack([d@U2.astype(F),d@HY.astype(F),d@HB.astype(F)],-1)
TOES=[(.074,-.0365),(.086,-.0130),(.086,.0130),(.074,.0365)]
HI=M_([.072,.118,.920]); KN=M_([.081,.106,.758]); FO=M_([.080,.132,.622]); FC=M_([.090,.084,.603])
FT=[(-.0470,-.050),(-.0165,-.064),(.0165,-.064),(.0470,-.050)]; FR=.0365
TAIL=np.array([(0,.180,.955),(-.008,.246,.912),(-.040,.306,.862),(-.100,.354,.838),(-.163,.376,.866),(-.200,.378,.936),(-.202,.371,1.012),(-.214,.366,1.080),(-.258,.366,1.106),(-.294,.368,1.070)])+[0,0,.022]; TR=[.046,.041,.038,.0365,.0360,.0360,.0365,.0370,.0365,.0325]
TC=spline(TAIL,6); TRR=np.interp(np.linspace(0,1,len(TC)),np.linspace(0,1,len(TR)),TR)
def hand(Q):
    h=handspace(Q); d=ell(h,(.034,0,0),(.056,.0520,.0425)); d=smin(d,cone(h,(-.03,0,0),(.02,0,0),.0445,.0450),.03)
    for x,y in TOES: d=smin(d,cone(h,(x-.030,y*.93,.004),(x,y,.0),.0235,.0225),.006)
    d=smin(d,ell(h,(.034,0,-.035),(.024,.029,.015)),.008)
    for x,y in TOES: d=smin(d,ell(h,(x-.001,y*1.0,-.0165),(.0125,.0105,.0095)),.004)
    return d*HK
def foot(Q):
    d=ell(Q,tuple(FC+[0,.022,-.002]),(.070,.088,.060))
    for x,y in FT: d=smin(d,cone(Q,tuple(FC+[x*.92,y+.050,.004]),tuple(FC+[x,y,-.008]),FR+.001,FR),.006)
    return smax(d,G0-Q[...,2],.008)
def body(P):
    Q=ab(P); d=TORSO(P)
    leg=smin(cone(Q,HI,KN,.079,.0555),cone(Q,KN,FO+[0,0,.012],.0555,.0480),.03); d=smin(d,leg,.036)
    f=smin(foot(Q),cone(Q,KN,FO+[0,0,.012],.050,.0470),.018); d=smin(d,f,.010)
    arm=smin(cone(Q,SH,EL,.0450,.0415),cone(Q,EL,WR,.0415,.0395),.02); arm=smin(arm,hand(Q),.012); d=smin(d,smin(arm,ell(Q,tuple(SH+[-.018,0,-.004]),(.048,.052,.047)),.03),.022)
    t=np.full(P.shape[:-1],9,F); m=P[...,1]>.10; q=P[m]; e=np.full(len(q),9,F)
    for i in range(len(TC)-1): e=np.minimum(e,cone(q,TC[i],TC[i+1],TRR[i],TRR[i+1]))
    t[m]=e; return smin(d,t,.024)
PARTS={'head':(head,(-.26,-.14,1.22),(.26,.34,1.68),.0037),'body':(body,(-.36,-.04,.640),(.30,.44,1.33),.0042)}
def sculpt(n):
    f,lo,hi,h=PARTS[n]; t=time.time(); ax=[np.arange(l,u+h,h,dtype=F) for l,u in zip(lo,hi)]; G=np.empty([len(a) for a in ax],F); X,Y=np.meshgrid(ax[0],ax[1],indexing='ij')
    def slab(k):
        z=ax[2][k:k+12]; P=np.stack([np.repeat(X[...,None],len(z),2),np.repeat(Y[...,None],len(z),2),np.broadcast_to(z,X.shape+(len(z),))],-1).astype(F); G[:,:,k:k+12]=f(P)
    with ThreadPoolExecutor(5) as ex: list(ex.map(slab,range(0,len(ax[2]),12)))
    if n=='head':                                                                             # iron the crown
        from scipy.ndimage import gaussian_filter
        w=(np.clip((ax[2]-1.560)/.030,0,1)[None,:]*np.clip((.100-np.abs(ax[0]))/.030,0,1)[:,None])[:,None,:]; G=(G*(1-w)+gaussian_filter(G,(4.5,4.5,4.5))*w).astype(F)
    np.savez(os.path.join(HERE,'build',f'sdf_{n}.npz'),G=G,lo=np.array(lo,F),h=F(h)); v,t3,_,_=marching_cubes(G,0,spacing=(h,)*3); v+=np.array(lo); print(f'{n:9s} grid {G.shape} -> {len(t3)} tris {time.time()-t:.1f}s',v.min(0).round(3),v.max(0).round(3),flush=True); return v.astype(F),t3[:,::-1].astype(np.int32)
if __name__=='__main__':
    which=sys.argv[1:] or list(PARTS); out={}; path=os.path.join(HERE,'build','parts.npz')
    if sys.argv[1:] and os.path.exists(path): out=dict(np.load(path))
    for n in which: out[n+'_v'],out[n+'_t']=sculpt(n)
    np.savez(path,**out)

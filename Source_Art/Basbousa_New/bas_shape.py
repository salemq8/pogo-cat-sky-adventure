"""Basbousa (rework), step 1: sculpts head (with ears) and body (arms, legs, tail) as distance fields -> build/parts.npz.
Metres, she looks along -Y, +X is her LEFT, soles at z=.557 (top of the pogo pegs). Measured in pixels of reference/basbousa_reference.png:
1 px = 3.5 mm, front view: x = (px-158.5)*.0035, z = 1.761-.0035*py; depth from the third figure (side view): y = .108+(583-px)*.0035.
Rest pose: arms down at 45 degrees, legs slightly apart."""
import numpy as np, os, sys, time
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','Salem'))
from salem_shape import V,smin,smax,ell,cone,sup,rot,Loft,spline,F
from skimage.measure import marching_cubes
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); nz=lambda v:np.asarray(v,float)/np.linalg.norm(v); G0=.557
def ab(P): return np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1)
# ---------------------------------------------------------------- head
HEAD=Loft([(1.1240,.040,.055,.160),(1.1310,.078,.020,.190),(1.145,.112,-.010,.222),(1.162,.146,-.038,.246),(1.180,.173,-.062,.268),(1.200,.197,-.080,.290),(1.236,.2225,-.094,.318),(1.271,.2330,-.0970,.336),(1.306,.2350,-.0950,.3425),(1.341,.2330,-.0870,.341),(1.376,.2265,-.0745,.331),(1.411,.2135,-.0560,.313),(1.446,.1925,-.0310,.289),(1.480,.1680,.0000,.258),(1.508,.1410,.0290,.231),(1.530,.1090,.0580,.203),(1.546,.0680,.0880,.172),(1.5545,.0280,.1160,.146)],2.08)
ET=np.array([.2150,.152,1.683]); EB=np.array([.1690,.194,1.436]); EA=nz(ET-EB); EN=nz(np.array([.64,-.77,.04])-EA*(np.array([.64,-.77,.04])@EA)); EX=-np.cross(EA,EN)       # ear axis (to the tip), opening direction, width (outwards)
def earspace(Q): d=Q-EB.astype(F); return np.stack([d@EX.astype(F),-(d@EN.astype(F)),d@EA.astype(F)],-1)          # x outwards, y backwards, z to the tip
EAR=Loft([(-.13,.028,-.012,.026),(-.085,.060,-.027,.044),(-.03,.0940,-.038,.056),(.035,.1040,-.035,.052),(.09,.0985,-.030,.045),(.14,.0800,-.023,.034),(.188,.0540,-.015,.023),(.222,.0300,-.009,.014),(.246,.0110,-.004,.007)],2.0)
EAI=Loft([(-.095,.016,-.09,-.018),(-.052,.056,-.09,.004),(0,.0800,-.09,.022),(.045,.0865,-.09,.022),(.09,.0800,-.08,.016),(.14,.0615,-.07,.007),(.180,.0390,-.05,-.001),(.210,.0140,-.04,-.007)],2.0)
def ear(Q): q=earspace(Q); return smax(EAR(q),-EAI(q),.013)
def head(P):
    Q=ab(P); d=HEAD(P)
    m=smin(ell(Q,(.0270,-.0800,1.2290),(.0480,.0400,.0340)),ell(P,(0,-.0800,1.2600),(.0330,.0470,.0330)),.030)     # muzzle pads, dome that carries the nose
    d=smin(d,ell(P,(0,-.0560,1.1850),(.0700,.0420,.0360)),.050); d=smin(d,m,.034)                                 # small chin
    e=ear(Q); d=smin(d,np.maximum(e,-(P[...,2]-1.335)),.018)
    neck=smax(cone(P*np.array([.88,1,1],F),(0,.107,1.04),(0,.108,1.16),.088,.092),1.066-P[...,2],.006); return smin(d,neck,.018)
def expr(v):
    """expressions that move the head itself: vertices -> {name: moved vertices}"""
    st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1)); x,y,z=v.T; X=np.abs(x)
    jaw=st(1.208,1.166,z)*st(.03,-.06,y)*st(.155,.055,X); g=np.exp(-(((X-.105)/.039)**2+((z-1.250)/.029)**2))*(y<.03); ch=np.stack([np.sign(x)*g*.0036,-g*.006,g*.0085],1)
    return {'Open':v+np.stack([0*jaw,.004*jaw,-.019*jaw],1)+ch*.5,'Smile':v+ch*.7,'Happy':v+ch}
# ---------------------------------------------------------------- body: pear shaped, legs like short columns
TORSO=Loft([(.690,.050,.110,.215),(.711,.105,.065,.248),(.746,.146,.030,.276),(.781,.163,.012,.292),(.816,.168,.000,.300),(.851,.167,-.008,.304),(.886,.161,-.014,.301),(.921,.151,-.019,.291),(.956,.138,-.023,.275),(.991,.124,-.026,.254),(1.026,.116,-.022,.233),(1.061,.110,-.006,.217),(1.096,.104,.014,.206),(1.130,.100,.020,.197),(1.170,.096,.024,.190)],2.1)
SH=np.array([.0960,.120,1.030]); U1=nz([.72,-.22,-.66]); U2=nz([.66,-.36,-.66]); L1,L2=.121,.108; EL=SH+U1*L1; WR=EL+U2*L2
HB=nz(np.array([.62,.05,.70])-U2*(np.array([.62,.05,.70])@U2)); HY=np.cross(HB,U2)                                # back of the paw, sideways across the toes
def handspace(Q): d=Q-WR.astype(F); return np.stack([d@U2.astype(F),d@HY.astype(F),d@HB.astype(F)],-1)
TOES=[(.074,-.0365),(.086,-.0130),(.086,.0130),(.074,.0365)]
HI=np.array([.080,.150,.815]); KN=np.array([.100,.112,.703]); FO=np.array([.106,.134,.606]); FC=np.array([.106,.104,.603])
FT=[(-.0430,-.066),(0,-.077),(.0430,-.066)]; FR=.0325
TAIL=np.array([(0,.232,.742),(-.008,.302,.712),(-.040,.368,.696),(-.094,.422,.704),(-.143,.456,.744),(-.172,.470,.806),(-.174,.464,.872),(-.152,.446,.928)]); TR=[.044,.049,.052,.055,.057,.058,.056,.049]
TC=spline(TAIL,7); TRR=np.interp(np.linspace(0,1,len(TC)),np.linspace(0,1,len(TR)),TR)
def hand(Q):
    h=handspace(Q); d=ell(h,(.036,0,0),(.058,.0535,.044)); d=smin(d,cone(h,(-.03,0,0),(.02,0,0),.0465,.0470),.03)
    for x,y in TOES: d=smin(d,cone(h,(x-.030,y*.93,.004),(x,y,.0),.0235,.0228),.006)
    d=smin(d,ell(h,(.034,0,-.036),(.024,.029,.015)),.008)
    for x,y in TOES: d=smin(d,ell(h,(x-.001,y*1.0,-.0165),(.0125,.0105,.0095)),.004)
    return d
def foot(Q):
    d=ell(Q,tuple(FC+[0,.014,.0]),(.0730,.0930,.0560))
    for x,y in FT: d=smin(d,cone(Q,tuple(FC+[x*.92,y+.050,.002]),tuple(FC+[x,y,-.010]),FR,FR-.0015),.006)
    return smax(d,G0-Q[...,2],.008)
def body(P):
    Q=ab(P); d=TORSO(P)
    leg=smin(cone(Q,HI,KN,.086,.0720),cone(Q,KN,FO+[0,0,.012],.0720,.0630),.03); d=smin(d,leg,.030)
    f=smin(foot(Q),cone(Q,KN,FO+[0,0,.012],.066,.0620),.014); d=smin(d,f,.010)
    arm=smin(cone(Q,SH,EL,.0560,.0510),cone(Q,EL,WR,.0510,.0465),.02); arm=smin(arm,hand(Q),.012); d=smin(d,smin(arm,ell(Q,tuple(SH+[-.022,0,-.006]),(.056,.060,.058)),.03),.026)
    d=smin(d,ell(P,(0,.012,1.012),(.062,.036,.062)),.050)                                                        # fluffy chest under the pendant
    t=np.full(P.shape[:-1],9,F); m=P[...,1]>.14; q=P[m]; e=np.full(len(q),9,F)
    for i in range(len(TC)-1): e=np.minimum(e,cone(q,TC[i],TC[i+1],TRR[i],TRR[i+1]))
    t[m]=e; return smin(d,t,.022)
PARTS={'head':(head,(-.33,-.19,1.03),(.33,.37,1.71),.0042),'body':(body,(-.38,-.12,.540),(.38,.55,1.18),.0044)}
def sculpt(n):
    f,lo,hi,h=PARTS[n]; t=time.time(); ax=[np.arange(l,u+h,h,dtype=F) for l,u in zip(lo,hi)]; G=np.empty([len(a) for a in ax],F); X,Y=np.meshgrid(ax[0],ax[1],indexing='ij')
    def slab(k):
        z=ax[2][k:k+12]; P=np.stack([np.repeat(X[...,None],len(z),2),np.repeat(Y[...,None],len(z),2),np.broadcast_to(z,X.shape+(len(z),))],-1).astype(F); G[:,:,k:k+12]=f(P)
    with ThreadPoolExecutor(5) as ex: list(ex.map(slab,range(0,len(ax[2]),12)))
    if n=='head':                                                                             # iron the crown
        from scipy.ndimage import gaussian_filter
        w=(np.clip((ax[2]-1.470)/.040,0,1)[None,:]*np.clip((.105-np.abs(ax[0]))/.030,0,1)[:,None])[:,None,:]; G=(G*(1-w)+gaussian_filter(G,(5.0,5.0,5.0))*w).astype(F)
    np.savez(os.path.join(HERE,'build',f'sdf_{n}.npz'),G=G,lo=np.array(lo,F),h=F(h)); v,t3,_,_=marching_cubes(G,0,spacing=(h,)*3); v+=np.array(lo); print(f'{n:9s} grid {G.shape} -> {len(t3)} tris {time.time()-t:.1f}s',v.min(0).round(3),v.max(0).round(3),flush=True); return v.astype(F),t3[:,::-1].astype(np.int32)
if __name__=='__main__':
    which=sys.argv[1:] or list(PARTS); out={}; path=os.path.join(HERE,'build','parts.npz')
    if sys.argv[1:] and os.path.exists(path): out=dict(np.load(path))
    for n in which: out[n+'_v'],out[n+'_t']=sculpt(n)
    np.savez(path,**out)

"""Basbousa, step 1: sculpts head (with ears) and body (arms, legs, tail) as distance fields -> build/parts.npz.
Metres, she looks along -Y, +X is her left, soles at z=.557 (top of the pogo pegs). Measured from reference/basbousa_reference.png: 1 px = 3.5 mm."""
import numpy as np, os, sys, time
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','Salem'))
from salem_shape import V,smin,smax,ell,cone,sup,rot,Loft,spline,F
from skimage.measure import marching_cubes
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); nz=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def ab(P): return np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1)
# ---------------------------------------------------------------- head
HEAD=Loft([(1.112,.050,.025,.125),(1.128,.112,-.030,.170),(1.155,.160,-.074,.218),(1.195,.200,-.104,.256),(1.24,.224,-.116,.281),(1.29,.234,-.118,.295),(1.34,.231,-.114,.300),(1.39,.219,-.102,.294),(1.44,.197,-.081,.275),(1.49,.162,-.048,.240),(1.53,.108,.0,.188),(1.548,.058,.045,.142),(1.555,.018,.080,.108)],2.12)
ET=np.array([.207,.086,1.672]); EB=np.array([.168,.100,1.448]); EA=nz(ET-EB); EN=nz(np.array([.74,-1,.10])-EA*(np.array([.74,-1,.10])@EA)); EX=np.cross(EA,EN)*-1    # ear axis, opening direction, width (outwards)
def earspace(Q): d=Q-EB.astype(F); return np.stack([d@EX.astype(F),-(d@EN.astype(F)),d@EA.astype(F)],-1)          # x outwards, y backwards, z to the tip
EAR=Loft([(-.13,.072,-.030,.052),(-.08,.098,-.036,.058),(-.02,.111,-.037,.057),(.03,.110,-.034,.051),(.08,.098,-.029,.043),(.125,.077,-.022,.032),(.168,.050,-.014,.021),(.200,.026,-.008,.012),(.223,.010,-.004,.006)],2.0)
EAI=Loft([(-.10,.042,-.09,-.012),(-.055,.075,-.09,.008),(0,.090,-.09,.024),(.04,.088,-.09,.024),(.08,.076,-.08,.018),(.125,.057,-.07,.010),(.163,.034,-.05,.002),(.192,.011,-.04,-.004)],2.0)
def ear(Q):
    q=earspace(Q); return smax(EAR(q),-EAI(q),.010)
def head(P):
    Q=ab(P); d=HEAD(P); d=smin(d,ell(Q,(.128,-.040,1.218),(.080,.070,.060)),.07)                                 # cheeks
    d=smin(d,ell(Q,(.030,-.104,1.216),(.056,.044,.040)),.045); d=smin(d,ell(P,(0,-.092,1.180),(.050,.040,.028)),.040)   # muzzle, chin
    d=smin(d,ell(P,(0,-.100,1.262),(.034,.040,.056)),.055)                                                       # bridge of the nose
    e=ear(Q); d=smin(d,np.maximum(e,-(P[...,2]-1.33)),.022)
    neck=smax(cone(P,(0,.108,1.05),(0,.105,1.16),.084,.092),1.080-P[...,2],.006); return smin(d,neck,.022)
# ---------------------------------------------------------------- body
TORSO=Loft([(.715,.070,.095,.225),(.735,.112,.055,.255),(.775,.140,.034,.282),(.84,.149,.022,.288),(.90,.144,.022,.278),(.96,.131,.030,.260),(1.02,.115,.041,.236),(1.07,.098,.050,.210),(1.11,.086,.055,.190),(1.15,.080,.055,.185)],2.1)
SH=np.array([.108,.135,1.034]); U1=nz([.74,-.28,-.61]); U2=nz([.66,-.42,-.62]); L1,L2=.125,.112; EL=SH+U1*L1; WR=EL+U2*L2
HB=nz(np.array([.62,.05,.70])-U2*(np.array([.62,.05,.70])@U2)); HY=np.cross(HB,U2)                                # back of the paw, sideways across the toes
def handspace(Q): d=Q-WR.astype(F); return np.stack([d@U2.astype(F),d@HY.astype(F),d@HB.astype(F)],-1)
TOES=[(.074,-.0365),(.086,-.0130),(.086,.0130),(.074,.0365)]
HI=np.array([.080,.140,.790]); KN=np.array([.126,.058,.700]); FO=np.array([.120,.050,.603]); FC=np.array([.120,.018,.602])
FT=[(-.046,-.070),(-.0155,-.084),(.0155,-.084),(.046,-.070)]
TAIL=np.array([(0,.235,.775),(0,.305,.735),(0,.385,.722),(0,.455,.752),(0,.497,.815),(0,.503,.890),(0,.480,.960),(0,.462,1.020)]); TR=[.050,.050,.050,.052,.055,.058,.058,.050]
TC=spline(TAIL,7); TRR=np.interp(np.linspace(0,1,len(TC)),np.linspace(0,1,len(TR)),TR)
def hand(Q):
    h=handspace(Q); d=ell(h,(.036,0,0),(.058,.0535,.044)); d=smin(d,cone(h,(-.03,0,0),(.02,0,0),.045,.046),.03)
    for x,y in TOES: d=smin(d,cone(h,(x-.030,y*.93,.004),(x,y,.0),.0235,.0225),.006)
    d=smin(d,ell(h,(.034,0,-.036),(.024,.029,.015)),.008)
    for x,y in TOES: d=smin(d,ell(h,(x-.001,y*1.0,-.0165),(.0125,.0105,.0095)),.004)
    return d
def foot(Q):
    d=ell(Q,tuple(FC+[0,.010,.004]),(.074,.092,.054))
    for x,y in FT: d=smin(d,cone(Q,tuple(FC+[x*.92,y+.045,.0]),tuple(FC+[x,y,-.010]),.0290,.0270),.007)
    return smax(d,.557-Q[...,2],.008)
def body(P):
    Q=ab(P); d=TORSO(P)
    leg=smin(cone(Q,HI,KN,.092,.076),cone(Q,KN,FO+[0,0,.012],.076,.056),.03); d=smin(d,leg,.034)
    f=smin(foot(Q),cone(Q,KN,FO+[0,0,.012],.060,.054),.016); d=smin(d,f,.010)
    arm=smin(cone(Q,SH,EL,.058,.052),cone(Q,EL,WR,.052,.045),.02); arm=smin(arm,hand(Q),.012); d=smin(d,smin(arm,ell(Q,tuple(SH+[-.02,0,-.01]),(.060,.062,.060)),.03),.026)
    t=np.full(P.shape[:-1],9,F); m=P[...,1]>.14; q=P[m]; e=np.full(len(q),9,F)
    for i in range(len(TC)-1): e=np.minimum(e,cone(q,TC[i],TC[i+1],TRR[i],TRR[i+1]))
    t[m]=e; return smin(d,t,.022)
PARTS={'head':(head,(-.33,-.18,1.03),(.33,.34,1.71),.0046),'body':(body,(-.40,-.11,.545),(.40,.58,1.17),.0046)}
def sculpt(n):
    f,lo,hi,h=PARTS[n]; t=time.time(); ax=[np.arange(l,u+h,h,dtype=F) for l,u in zip(lo,hi)]; G=np.empty([len(a) for a in ax],F); X,Y=np.meshgrid(ax[0],ax[1],indexing='ij')
    def slab(k):
        z=ax[2][k:k+12]; P=np.stack([np.repeat(X[...,None],len(z),2),np.repeat(Y[...,None],len(z),2),np.broadcast_to(z,X.shape+(len(z),))],-1).astype(F); G[:,:,k:k+12]=f(P)
    with ThreadPoolExecutor(5) as ex: list(ex.map(slab,range(0,len(ax[2]),12)))
    np.savez(os.path.join(HERE,'build',f'sdf_{n}.npz'),G=G,lo=np.array(lo,F),h=F(h)); v,t3,_,_=marching_cubes(G,0,spacing=(h,)*3); v+=np.array(lo); print(f'{n:9s} grid {G.shape} -> {len(t3)} tris {time.time()-t:.1f}s',flush=True); return v.astype(F),t3[:,::-1].astype(np.int32)
if __name__=='__main__':
    which=sys.argv[1:] or list(PARTS); out={}; path=os.path.join(HERE,'build','parts.npz')
    if sys.argv[1:] and os.path.exists(path): out=dict(np.load(path))
    for n in which: out[n+'_v'],out[n+'_t']=sculpt(n)
    np.savez(path,**out)

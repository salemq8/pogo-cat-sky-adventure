"""Dahoom's car, step 1: the bodywork as height fields measured in the eight drawings (outline.py, carfit.py).
Units: one pixel of the side drawing (1 = 6.2 mm in the game). x to his left, y to the back, z up, ground at 0. Only the left half is built, the right half is its mirror image.
  side(y,z) half width   deck(x,y) hood, cowl, boot   nose(x,z) / tail(x,z) front and rear face   roof(x,y), house(y,z) the glass house"""
import numpy as np, sys, os, time
from scipy.interpolate import PchipInterpolator as Pch
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
F=np.float32; HERE=os.path.dirname(os.path.abspath(__file__)); B=lambda n:os.path.join(HERE,'build',n)
WF,WR,WZ,TR,ARCH=-221.,221.,67.0,67.0,72.0                                     # wheel centres (y), height, tyre radius, wheel arch radius
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def pc(p): a=np.array(sorted(p),float); f=Pch(a[:,0],a[:,1]); lo,hi=a[0,0],a[-1,0]; return lambda t:f(np.clip(t,lo,hi))
def smax(a,b,k): return np.maximum(a,b)+np.maximum(k-np.abs(a-b),0)**2/(4*k)
def smin(a,b,k): return -smax(-a,-b,k)
GRID=dict(side=((-352,352,17),(20,195,12)),deck=((0,184,9),(-352,352,21)),nose=((0,184,11),(20,188,10)),tail=((0,184,11),(20,205,11)),roof=((0,120,7),(-150,330,17)),house=((-150,330,17),(180,264,7)))
def FIX(name,A,B_):
    p=B('fix.npz')
    if not os.path.exists(p) or os.environ.get('NOFIX'): return 0
    (a0,a1,na),(b0,b1,nb)=GRID[name]; g=np.load(p)[name]; return map_coordinates(g,[(np.clip(A,a0,a1)-a0)/(a1-a0)*(na-1),(np.clip(B_,b0,b1)-b0)/(b1-b0)*(nb-1)],order=3,mode='nearest')
STEP=1.0                                                                       # of the tables
class Table:
    """a height field on a regular grid with its slope factor; read with linear interpolation"""
    def __init__(s,a0,a1,b0,b1,fn,blur=0,name=None):
        s.a=np.arange(a0,a1+STEP,STEP); s.b=np.arange(b0,b1+STEP,STEP); A,B_=np.meshgrid(s.a,s.b,indexing='ij'); s.v=fn(A,B_); s.v=gaussian_filter(s.v,blur) if blur else s.v; s.v=s.v+(FIX(name,A,B_) if name and FIX else 0); g=np.gradient(s.v,STEP); s.c=1/np.sqrt(1+np.minimum(g[0]**2+g[1]**2,9))
    def __call__(s,a,b,what='v'): return map_coordinates(getattr(s,what),[(np.asarray(a,float)-s.a[0])/STEP,(np.asarray(b,float)-s.b[0])/STEP],order=1,mode='nearest')

T={}
# ------------------------------------------------------------------ side: half width at (y, z)
PLAN=pc([(-352,150),(-330,160),(-300,166.5),(-260,169.5),(-200,170),(-140,169.5),(0,170.5),(140,171),(200,170.5),(260,169.5),(300,166),(330,160),(356,150)])
SHO=pc([(-300,-19),(-278,-17.5),(-200,-10.5),(-118,-5),(0,0),(100,3),(200,5.5),(282,6.5),(330,5)])                          # how much the shoulder line climbs to the back
INSET=pc([(20,3.5),(46,2.6),(60,1.4),(82,.5),(100,0),(118,.3),(132,1.3),(145,2.9),(155,4.8),(162,7.0),(167,9.6),(171,12.6),(178,18.6),(187,26.0),(200,36.5),(215,49)])
SU=pc([(-141,56.5),(-108,66.5),(-73,74),(-18,76.8),(62,79.8),(100,79.3),(124,74.5),(133,70)]); SL=pc([(-141,56.5),(-98,57.6),(-18,62),(52,65.4),(100,68),(133,70)])           # upper and lower edge of the bright facet low on the doors
def side_(y,z):
    k=st(112,166,z); zs=z-SHO(y)*k; x=PLAN(y)-INSET(zs)
    for c,a,w in ((WF,18.5,38.),(WR,17.0,41.)):
        r=np.hypot(y-c,np.maximum(z-WZ,(z-WZ)*.55)); f=np.exp(-(np.maximum(r-ARCH+2,0)/w)**2); x=x+a*f*st(188,150,zs)*(.55+.45*st(20,62,z))
    u,l=SU(y),SL(y); th=u-l; am=5.4*np.clip(th/11,0,1)*((y>-141)&(y<133)); t=np.clip((u-z)/np.maximum(th,.6),0,1); x=x+am*np.where(z>l,t,np.clip(1-(l-z)/19,0,1))
    return x
# ------------------------------------------------------------------ deck: height of hood, cowl and boot at (x, y)
H0=pc([(-354,110),(-351,124),(-349,132),(-347,138),(-343,143.6),(-335.6,150),(-327.6,156),(-318.6,162),(-307,168),(-290,173.6),(-270,176.6),(-255,178.8),(-240,180.8),(-210,183.8),(-180,186.2),(-150,188),(-128,189.6),(-60,191),(60,193),(180,199),(270,205.5),(288,205),(298,202.6),(312,200.2),(330,200),(341,197),(352,191)])
DN=pc([(0,0),(50,3),(84,9),(112,16),(128,20.5),(142,27),(150,31),(157,35.5),(163,42),(169,48),(176,52.5),(184,57),(188,61),(194,92)])           # how far the nose wraps back towards the corner
XD=pc([(-331,40),(-260,49),(-190,58),(-128,65)]); XR=pc([(-340,101),(-325,105),(-260,119),(-200,128),(-128,136)])                                             # the two creases of the hood
DOME=pc([(-335,0),(-300,1.6),(-240,3.6),(-180,5.0),(-128,6.4)]); BAND=pc([(-340,6.5),(-300,8),(-200,9),(-128,9)])
def deck_(x,y):
    fr=st(-60,-150,y); ys=y-DN(x)*st(-170,-300,y); h=H0(np.clip(ys,-354,352)); xd,xr=XD(y),XR(y)
    c=1.2*(np.minimum(x,xd)/65)**2+DOME(y)*st(xd-1.5,xd+12,x)*fr+1.8*np.clip((x-xd-12)/50,0,1)**2*st(-330,-200,y); c=c+BAND(y)*st(xr,xr+13,x)*fr+np.maximum(x-xr-11,0)*.16*fr       # dome, flat, edge, fender
    rear=st(150,230,y); c=c*(1-rear)+rear*(6.5*(x/125)**2.4+np.maximum(x-125,0)*.30)
    return h-c
# ------------------------------------------------------------------ nose and tail: y of the front and the rear face at (x, z)
N0=pc([(10,-345),(24,-349),(34,-353),(48,-354.6),(66,-355.2),(80,-356.4),(90,-353.8),(98,-351.8),(114,-351.4),(126,-350),(133,-348.8),(138,-347),(150,-341),(165,-330),(200,-310)])
DL=pc([(0,0),(65,3),(87,6),(114,10.5),(138,17),(150,26),(160,37),(168,48),(176,58.5),(181,62.5),(185,73),(192,112)])
def nose_(x,z): k=st(48,112,z); return N0(z)+DL(x)*(1-k)+DN(x)*k
T0=pc([(10,312),(24,328),(30,336),(36,343),(44,351),(50,355.5),(60,359.6),(70,361.4),(78,357.5),(84,354.5),(90,354.8),(99,355.4),(106,355),(112,352.5),(118,349.6),(126,347.6),(138,346.2),(150,344.6),(165,342.2),(180,340.2),(200,337)])
RU=pc([(0,0),(86,2),(116,5.5),(138,11.5),(150,18),(157,25),(163,33),(169,40),(176,46),(184,52),(190,60),(196,100)]); RL=pc([(0,0),(100,2),(130,5),(148,10.5),(160,19),(168,40),(172,60),(178,82),(184,100),(192,125)])
def pdist(P,a,b):
    """signed distance (a, b arrays) to the closed polygon P, negative inside"""
    a,b=np.broadcast_arrays(np.asarray(a,float),np.asarray(b,float)); d=np.full(a.shape,1e18); c=np.zeros(a.shape,bool); n=len(P)
    for i in range(n):
        (x0,y0),(x1,y1)=P[i],P[(i+1)%n]; ex,ey=x1-x0,y1-y0; wx,wy=a-x0,b-y0; t=np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey+1e-12),0,1); d=np.minimum(d,(wx-ex*t)**2+(wy-ey*t)**2); q=((y0<=b)&(b<y1))|((y1<=b)&(b<y0)); xi=x0+(b-y0)*ex/np.where(ey==0,1e-9,ey); c^=q&(a<xi)
    return np.sqrt(d)*np.where(c,-1,1)
FV=lambda *p:np.array([((u-385.5)/1.521,(447-v)/1.521) for u,v in p]); RV=lambda *p:np.array([((u-374)/1.521,(447.5-v)/1.521) for u,v in p]); SV=lambda *p:np.array([(382.2-u,376.5-v) for u,v in p])
sym=lambda P:np.concatenate([P,(P*[-1,1])[::-1]])
PLATE_REC=sym(RV((374,199.3),(440,199),(506,198.5),(498,216),(482,243),(470,256),(455,263),(430,265.8),(374,266.8)))
FRAME=np.concatenate([sym(RV((374,341),(451,342),(458,337),(469,331),(570,331),(577,333),(585,338),(594,353),(602.5,367.5),(612,375),(621,381),(632,392)))[:12],np.array([(190.,36),(190,0),(-190,0),(-190,36)]),(RV((374,341),(451,342),(458,337),(469,331),(570,331),(577,333),(585,338),(594,353),(602.5,367.5),(612,375),(621,381),(632,392))*[-1,1])[::-1]])
EXR=RV((480,356.5),(570,356.5),(582.5,365),(590,387.5),(588,401.5),(480,401.5),(472,390),(470,370),(474,360))
def EXT(x,z):
    if 'ext' not in T: T['ext']=Table(0,200,8,215,lambda a,b:pdist(EXR,a,b))
    return T['ext'](x,z)
def tail_(x,z):
    k=st(46,132,z); f=T0(z)-RL(x)*(1-k)-RU(x)*k
    side=PLATE_REC.copy(); up=side[:,1]>160; side[up,1]+=60; side[up,0]*=1.28; d=np.minimum(np.maximum(-pdist(side,x,z),0)*.62,1.2+7.6*np.clip((z-121)/42,0,1)); f=f-d*st(163.6,162.2,z)
    q=np.maximum(-pdist(FRAME,x,z),0); return f-5.2*np.clip(q/4.6,0,1)**1.2-2.5*np.clip((q-4.6)/30,0,1)
# ------------------------------------------------------------------ glass house
R0=pc([(-230,90),(-160,164),(-134,187),(-128,191.4),(-120,197),(-105,208),(-90,218),(-75,227.6),(-60,235.8),(-45,243),(-30,248.8),(-15,253),(0,256),(15,258),(30,259.5),(45,260.4),(60,260.8),(75,260.8),(90,260.4),(105,259.4),(120,258.1),(135,256.3),(150,254.1),(165,251.5),(180,248.6),(195,245),(210,240.4),(225,234.8),(240,228.6),(255,221.8),(270,214.8),(285,207.6),(300,200),(315,191.5),(345,170),(400,90)])
BOW=pc([(-140,-10),(-110,-9),(-60,-6),(-30,-3),(30,0),(120,0),(180,4),(235,-4),(268,-10),(300,-12)])                                      # windscreen and rear window are bent: their edges lie further back / forward
CROWN=pc([(0,0),(40,.9),(60,2.0),(80,4.2),(90,6.4),(105,11.5),(130,24)])
def roof_(x,y): return R0(y+BOW(y)*(x/115)**2*1.0)-CROWN(x)
HOUSE=pc([(170,158),(180,150),(187,144),(195,138),(202,133.2),(209,128.8),(216,124.2),(224,118.8),(232,113.2),(240,107),(248,100),(256,91.5),(264,80),(280,50)])
TAPER=pc([(-170,26),(-128,16.5),(-107,12.5),(-60,5.5),(-10,1.5),(40,0),(150,0),(210,1.2),(240,3.4),(268,8.5),(290,15),(310,22)])
def house_(y,z): return HOUSE(z)-TAPER(y)
def tables():
    if 'house' in T: return T
    T['side']=Table(-372,372,8,215,side_,1.1,name='side'); T['deck']=Table(0,200,-372,372,deck_,1.2,name='deck'); T['nose']=Table(0,200,8,215,nose_,1.0,name='nose'); T['tail']=Table(0,200,8,215,tail_,.7,name='tail'); T['roof']=Table(0,170,-190,340,roof_,1.2,name='roof'); T['house']=Table(-190,340,165,285,house_,1.2,name='house'); under_lip(T['tail'],T['deck']); return T
BOT=pc([(-352,22),(-290,20.5),(-150,23),(150,23),(250,24),(262,25),(280,31.9),(300,33.9),(320,37.9),(340,43.2),(352,50)])
def shell(x,y,z):
    """painted bodywork without openings, any broadcastable x>=0, y, z"""
    x=behind_wheel(x,y,z); t=tables(); g=lambda n,a,b:(t[n](a,b),t[n](a,b,'c')); s,sc=g('side',y,z); d,dc=g('deck',x,y); n,nc=g('nose',x,z); r,rc=g('tail',x,z)
    f=smax((x-s)*sc,(z-d)*dc,9.); f=smax(f,(n-y)*nc,5.); f=smax(f,(y-r)*rc,5.); lo=BOT(y); lo=lo+(np.minimum(lo,24.+st(338,352,y)*8)-lo)*st(134,112,x); return smax(f,lo-z,4.)
def cabin(x,y,z): t=tables(); f=smax((x-t['house'](y,z))*t['house'](y,z,'c'),(z-t['roof'](x,y))*t['roof'](x,y,'c'),7.); return smax(smax(f,160.-z,2.),y-326.,3.)
# ------------------------------------------------------------------ parts that stand out of the bodywork
def box(d,h,k): q=np.stack(np.broadcast_arrays(*d),0)-np.array(h).reshape((-1,)+(1,)*np.ndim(d[0])); m=smax(smax(q[0],q[1],k),q[2],k) if len(h)>2 else smax(q[0],q[1],k); return m
def tyres(x,y,z,r=TR): return smax(np.minimum(np.hypot(y-WF,z-WZ),np.hypot(y-WR,z-WZ))-r,np.abs(x-151.)-37.5,10.)
MZ=lambda z:208.2-(212.5-z)*.93
MF=np.array([(136.1,MZ(199.5)),(136.8,MZ(206.1)),(138.4,MZ(210.5)),(142.3,MZ(212.3)),(150,MZ(212.5)),(160,MZ(211.8)),(168.0,MZ(211)),(173.2,MZ(209.4)),(176.9,MZ(206.1)),(178.4,MZ(201.1)),(177.9,MZ(195.1)),(175.2,MZ(189.5)),(170.8,MZ(185.1)),(162.4,MZ(182.3)),(151.1,MZ(180.1)),(141,MZ(180.1)),(134,MZ(187))])   # outline seen from the front (x,z)
MS=np.array([(-87.9,184.5),(-87.4,193.6),(-83.4,202.6),(-75.6,207.2),(-62,208.2),(-48.4,207.8),(-42.0,203.8),(-39.8,195.0),(-40.9,185.6),(-46.2,179.6),(-66.9,178.0),(-84,178.6)])                                                                    # outline seen from the side (y,z)
def mirror(x,y,z):
    t=np.clip((x-137)/42,0,1); r=8.; w=st(-52,-80,y); a=pdist(MF,x,z)+r; b=pdist(MS,y-9.*t**2*w,z)+r; f=np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r; f=smax(f,y+41.6+.10*(z-196),2.5)                                 # housing with a flat back
    q=np.clip((x-146)/30,0,1); lo=177.4+8.6*q**1.6; hi=185.2+3.*q; e=smax(smax(np.maximum(lo-z,z-hi),smax(-93.6+13*np.clip((x-148)/28,0,1)-y,y+46.,7.),4.),smax(x-174.,118.-x,6.),5.); return smin(f,e,4.5)
def fin(x,y,z):
    t=np.clip((y-138.)/(181.-138.),0,1); h=253.+15.8*np.sin(np.pi/2*np.clip(t*1.18,0,1))**.9; w=11.5*np.sqrt(np.clip(1-((y-163)/26.)**2,0,1))+.1; u=np.clip((z-250)/18,0,1); return np.maximum(np.maximum(137.-y,238.-z),smax(smax(z-h,y-(186-.55*(z-250)),5.),(np.abs(x)-w*(1-u**1.3)-1.6)*.8,2.5))
# boot lip: its trailing edge runs from the middle of the boot round the corner down to the tail lamp; the end is boxy and stands out behind the pillar (315/045 drawings), below the edge the bodywork steps back (270/090, 180)
YE=pc([(0,341),(48.7,340.3),(81.5,338.4),(101.3,335.6),(107.8,334.2),(114.4,331.8),(121,329),(127.5,323.6),(133.5,317.4),(138.5,311.5),(144,303)])       # the edge from above
ZE=pc([(0,199),(48.7,198.6),(81.5,196.8),(101.3,194.8),(107.8,193.1),(114.4,190.7),(121,188.2),(127.5,186),(133.5,182.9),(138.5,179.8),(144,176)])        # the edge from behind
ZT=pc([(0,202.7),(48.7,202.3),(81.5,200.8),(101.3,198.9),(107.8,197.9),(114.4,196.6),(121,195)])                                                          # top of the lip
ZB=pc([(0,188.),(60,187.6),(100,185.9),(114,184.4),(122,183.4),(130,181.5),(138,178.),(144,174)]); EX=pc([(88,226),(97,206),(104,200.6),(111,198.),(118,196.),(121.8,194.3),(124.8,191.),(127.5,187.2),(133.5,183.7),(138.5,180.5),(144,177)])
def spoiler(x,y,z):
    x,y,z=np.broadcast_arrays(x,y,z); ye,ze=YE(x),ZE(x); d=np.maximum(ye-y,0); top=smax(z-(ZT(x)-.070*d),(z-EX(x)+.09*(y-332.))/np.sqrt(1+np.minimum((EX(x+.5)-EX(x-.5))**2,1.5)),1.6); q=np.sqrt(1+np.minimum((YE(x+.5)-YE(x-.5))**2,1.2))
    f=smax(top,smax((y-ye+.48*(ze-z))/(q*1.1),(y-ye+.95*(z-ze))/(q*1.38),1.),1.); return smax(smax(smax(f,ZB(x)-z,2.),np.where(x>106,292.,306.)-y,1.5),x-139.,2.)
ZL_=pc([(0,171),(100,172.),(115,174.2),(121,175.6),(128,177.6),(134,179.4),(140,180.2),(150,181)]); ZH_=pc([(0,184.5),(100,184),(115,183),(121,182.6),(128,182.2),(134,181.8),(140,181.6),(150,182)])
ARCHW=pc([(28,0),(33,1.2),(36,2.3),(42,3.5),(48,4.2),(54,4.7),(60,5.),(66,5.2),(72,5.6),(78,6.3),(84,6.8),(90,5.2),(96,2.5),(102,.4),(105,0)])
def behind_wheel(x,y,z):
    """behind the rear wheel the bodywork keeps its width further down, so that the edge of the wheel arch runs down in one line (225 and 135 drawings): the corner is pulled outwards"""
    return x-ARCHW(z)*st(334,294,y)*st(250,270,y)*st(138,165,x)
def under_lip(t,d):
    """the bodywork steps back under the lip and drops a little in front of its ends (changes the finished tables)"""
    A,B_=np.meshgrid(t.a,t.b,indexing='ij'); zl,zh=ZL_(A),ZH_(A); w=np.clip((B_-zl)/(zh-zl),0,1); new=YE(A)-.48*np.maximum(ZE(A)-np.maximum(B_,zh),0)-1.; t.v=gaussian_filter(t.v-w*np.maximum(t.v-new,0)*st(150,144,A),.8)
    A,B_=np.meshgrid(d.a,d.b,indexing='ij'); d.v=d.v-3.6*st(104,122,A)*st(292,318,B_)
    for q in (t,d): g=np.gradient(q.v,STEP); q.c=1/np.sqrt(1+np.minimum(g[0]**2+g[1]**2,9))
def splitter(x,y,z):
    p=-361.6+DL(x)*.98; w=st(139,146,x); e=np.clip((x-165.)/9.6,0,1.3); u=np.clip((x-151.)/20.,0,1.2); return smax(smax(smax(z-(33.2+3.2*w-6.2*e-.35*np.maximum(p+13-y,0)),19.6+4.6*u+4.*np.clip((x-169.)/6.,0,1.2)-z,2.2),smax((p-y)*.93,y+288.,3.),2.4),x-177.5,3.)
def skirt(x,y,z): e=171.3+1.4*st(-150,-90,y)*st(150,60,y); top=34.6+(e-x)*.95; return smax(smax(smax((z-top)*.72,23.2-z,2.),136.-x,2.),smax(x-e+.55*np.maximum(33.5-z,0),np.abs(y)-151.5,4.),2.)
def floor(x,y,z): return smax(smax(np.abs(x)-109.,np.abs(z-26.)-7.5,3.),np.abs(y+222.)-62.,3.)                  # dark underbody between the front wheels
def arches(x,y,z,r=71.5): u=np.maximum(z-WZ,0); return np.minimum(np.hypot(y-WF,u)-r,np.hypot(y-WR,u)-r)
def skin(x,y,z): return smin(shell(x,y,z),cabin(x,y,z),5.)
def solid(x,y,z):
    """everything that is painted in one piece: bodywork, spoiler, splitter, skirts; wheel arches cut out"""
    return smax(solid0(x,y,z),-np.maximum(arches(x,y,z),112.-x),1.6)
def solid0(x,y,z):
    """the same without the wheel arches and the exhaust recess: these are cut like the other openings"""
    f=smin(skin(x,y,z),spoiler(x,y,z),1.5); return smin(smin(f,splitter(x,y,z),1.5),skirt(x,y,z),1.2)
def bare(x,y,z):
    """solid0 without the boot lip: that is the mesh of the bodywork, the lip is a strip of its own (lip.py) whose rows run exactly along its edges"""
    return smin(smin(skin(x,y,z),splitter(x,y,z),1.5),skirt(x,y,z),1.2)
def body(x,y,z):
    f=skin(x,y,z); w=np.maximum(arches(x,y,z),112.-x); return smax(f,-w,1.6)
def whole(x,y,z):
    f=body(x,y,z)
    for g in (tyres,mirror,fin,spoiler,splitter,skirt,floor): f=np.minimum(f,g(x,y,z))
    return f
def volume(fn,lo,hi,h):
    ax=[np.arange(a,b+h*.5,h) for a,b in zip(lo,hi)]; G=np.empty([len(a) for a in ax],F); Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij')
    for i,x in enumerate(ax[0]): G[i]=fn(np.full(Y.shape,x),Y,Z)
    return ax,G
def mesh(fn,lo,hi,h):
    from skimage.measure import marching_cubes
    ax,G=volume(fn,lo,hi,h); v,t,_,_=marching_cubes(G,0,spacing=(h,)*3); return v+np.array(lo),t
if __name__=='__main__':
    h=float(sys.argv[1]) if len(sys.argv)>1 else 2.4; t0=time.time(); v,t=mesh(whole,(-3.6,-372,-2.4),(200,372,276),h); np.savez(B('rough.npz'),v=v.astype(F),t=t.astype(np.int32)); print('rough body',len(v),'v',len(t),'t %.1f s'%(time.time()-t0))

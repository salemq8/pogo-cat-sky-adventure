"""Dahoom, step 6b: paints textures/Dahoom_Head.png. Every texel knows its place on the head; the markings are traced from Details/Smile.png (pixels of build/z_face.png) and the side view."""
from dah_lib import *
import dah_shape as S, dah_tiles as TL, dah_drawn as DR, dah_hair as HA, dah_crown as CW
from scipy.spatial import cKDTree
from scipy.ndimage import binary_erosion
ndi_erode=lambda m:binary_erosion(m,iterations=2)
D=np.load(B('model.npz')); UV=np.load(B('uv.npz')); names=json.loads(str(D['names'])); HR=np.load(B('hair.npz')); ID={n:i for i,(g,n,_) in enumerate(names)}
A=Atlas(D,UV,[ID['head'],ID['earL'],ID['earR']]); aoc=A.cov.copy(); rect=UV['rect']; [aoc.__setitem__((slice(Y,Y+h_),slice(X,X+w_)),True) for X,Y,w_,h_ in rect]; AOI=gaussian_filter(spread(np.load(B('ao_Head.npy')).astype(F)/255,ndi_erode(aoc)),.8); AOS=gaussian_filter(AOI,2.2); P,NR,cov=A.P,A.N,A.cov; AO=AOS[cov]; x,y,z=P.T; h=z-S.CH; ax=np.abs(x); sg=np.where(x<0,-1,1).astype(F)
K=.00033778; MID=701.5; px=MID-ax/K; pxr=MID+x/K; py=(1.57078-z)/K; img=np.zeros((N,N,3),F); T_=lambda c:hx(c)*np.array([.955,.985,1.0],F)          # colours read off Smile.png, brought to the deeper skin of the front view
es=S.earspace(np.stack([ax,y,z],-1).astype(F)); ear=A.I!=ID['head']; eark=ear.astype(F); _g=S.egg(es); _r=np.hypot(_g[:,1]/S.EGB,_g[:,2]/S.EGA); AO=AO+(1-AO)*.62*(1-eark)*st(1.75,1.30,_r)          # the gap behind the ear is drawn as a line, not as a black crescent
hm=np.where(ear,-1,S.hairat(P.astype(F))).astype(F)
# ---------------------------------------------------------------- which way the hair lies on the short sides
b=st(.02,.22,y); lo=st(1.42,1.33,z)*st(-.02,-.06,y); fl=np.stack([-sg*.30*b,.95*(1-lo)*(1-b)+.05*b,-(.38+.75*lo+.75*b)],1); fl-=NR*(fl*NR).sum(1,keepdims=True); fl/=np.maximum(np.linalg.norm(fl,axis=1,keepdims=True),1e-6)
S1=strokes(P,fl,420,.0030,18); S2=strokes(P,fl,170,.0062,18,2); big=noise(P,22,3)-.5; mid=noise(P,70,4)-.5
SKIN,LITE,SHD,DEEP=hx('CB7B47'),hx('D6864F'),hx('B96A38'),hx('9C5127'); front=st(.02,-.06,y)
C=np.broadcast_to(SKIN,P.shape).copy()
C=mix(C,LITE,front*st(.95,.2,np.hypot((px-701)/330,(py-40)/170))*.30); C=mix(C,LITE,front*st(1,.2,np.hypot((px-300)/150,(py-770)/110))*.25); C=mix(C,SHD,st(.150,.205,ax)*st(.05,-.06,y)*st(1.32,1.36,z)*.22)
under=st(.10,-.75,NR[:,2]); C=mix(C,SHD,under*.55); neck=st(S.CH+.012,S.CH-.012,z)*st(-.215,-.185,y); nb_=st(S.CH+.075,S.CH+.030,z)*st(-.10,-.05,y); nk=np.maximum(neck,nb_)*(1-eark)
al=np.degrees(np.arctan2(ax,-(y+.016))); zl=np.interp(al,[0,30,38,50,62,90,118,135,180],[1.015,1.030,1.060,1.098,1.118,1.160,1.170,1.178,1.186])        # the jaw and the hair cast a shade on the neck
C=mix(C,hx('BD6F3C'),nk*.9); C=mix(C,DEEP,nk*st(zl-.007,zl+.007,z+mid*.006)*.84)
# ---------------------------------------------------------------- shade under the locks, on the forehead
Vk=HR['locks_v'][np.load(B('locks_map.npz'))['vert']]; m=np.flatnonzero((z>1.40)&(y<-.02)&(hm<.02)); d=cKDTree(Vk).query(P[m]+np.array([0,-.004,.0135],F),workers=6)[0]; C[m]=mix(C[m],T_('B4683A'),st(.0165,.0095,d)*.80)
# ---------------------------------------------------------------- traced shapes of the face
G=Sheet(60,100,701.5+641.5,1420,2); fr=front*(1-eark)
def lay(a,c,k=1.,sym=True,g=None): 
    global C; C=mix(C,T_(c),(np.maximum(G.at(a,px,py),0) if sym else G.at(a,pxr,py))*k*(fr if g is None else g))
lay(G.stroke([(370,322),(430,320),(480,338),(522,372),(548,408),(563,445)],[2,24,30,26,20,3],4),'A2562A',.78)                                       # lid shade beside the nose
lay(G.stroke([(238,612),(300,640),(350,648),(430,655),(500,640),(548,592)],[2,9,9,7,5,2],2.5),'B25E2C',.55); lay(G.stroke([(196,470),(230,412),(290,366),(372,342),(460,352)],[4,14,16,14,4],3),'E08A52',.40)
nose=G.poly([(548,712),(575,660),(610,610),(660,560),(701.5,550),(701.5,790),(600,790),(560,762)],16); lay(nose,'D07642',.35); lay(G.stroke([(596,575),(604,625),(588,664),(572,690)],[2,26,26,6],12),'C06A38',.35)
lay(G.stroke([(588,655),(569,682),(555,704),(550,722),(554,742),(565,757),(580,766)],[1,9,12,14,15,16,10],2.0),'702E12',.85)
lay(G.poly([(566,748),(580,734),(605,729),(635,733),(655,744),(672,756),(690,770),(690,796),(560,796)],5),'A65A2C',.60); lay(G.poly([(630,742),(660,744),(701.5,738),(720,738),(720,800),(660,800),(645,768)],6),'8C421D',.80)
lay(G.poly([(568,744),(580,731),(600,725),(622,727),(642,737),(658,751),(668,762),(652,757),(630,748),(604,746),(584,747)],2.0),'4E1B0A',.92)
lay(G.poly([(655,667),(668,656),(685,650),(701.5,648),(720,650),(720,684),(701.5,684),(680,681),(664,675)],3.5),'E69A68',.80)
lay(G.poly([(560,800),(720,790),(720,882),(560,892)],4),'9C4E1E',.85); lay(G.stroke([(560,884),(620,876),(660,872),(725,870)],[4,12,14,14],2),'55200D',.9)                       # between the halves of the moustache
lay(G.poly([(292,925),(304,914),(330,908),(350,920),(352,938),(330,942),(308,948)],4),'A2552B',.70); lay(G.stroke([(338,925),(372,972),(442,1032),(540,1082),(640,1108),(730,1112)],[2,8,10,12,14,14],4),'C06A38',.55)       # corner and rim of the lower lip
lay(G.stroke([(560,1128),(630,1138),(701.5,1141),(730,1141)],[4,16,18,18],6),'E09058',.45)
# hairs between the brows, as drawn
for pts,w,c,k in (([(567,196),(586,209),(603,228),(616,252),(624,282),(627,315),(628,354)],[2,15,21,20,15,13,3],'170B08',.96),([(820,190),(800,203),(783,224),(771,250),(765,282),(766,315),(777,347)],[2,15,20,20,18,16,8],'170B08',.96),
    ([(624,228),(638,258),(650,290),(655,318),(650,352)],[1,8,10,10,2],'3A2018',.9),([(647,213),(661,243),(671,283),(681,322),(688,354)],[1,9,12,12,3],'2E1A14',.92),([(694,226),(696,268),(699,310),(702,362)],[1,9,10,10,4],'3E221A',.88),([(724,234),(718,266),(716,298),(720,330),(723,364)],[1,9,9,9,4],'3E221A',.88),
    ([(763,220),(749,248),(738,284),(729,320),(723,364)],[2,12,14,12,3],'1C100C',.94),([(744,284),(746,308),(750,345)],[1,9,2],'2A1510',.85)): lay(G.stroke(pts,w,1.2),c,k,False)
# ---------------------------------------------------------------- beard: strokes that run down the jaw, dense at its edge (Smile.png in front, 090 at the side, Below.png underneath)
g=np.load(B('sdf_head.npz')); SG,Slo,Sh=g['G'],g['lo'],float(g['h']); sdf=lambda p:map_coordinates(SG,((p-Slo)/Sh).T,order=1,mode='nearest')
def grad(p): e=.004; n=np.stack([sdf(p+np.eye(3)[i]*e)-sdf(p-np.eye(3)[i]*e) for i in range(3)],-1); return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6)
def onto(p,it=12):
    for _ in range(it): p=p-grad(p)*np.clip(sdf(p),-.02,.02)[:,None]*.9
    return p
EF=np.array([(701.5,1272),(680,1274),(650,1277),(610,1273),(569,1268),(540,1266),(512,1255),(465,1232),(438,1214),(409,1192),(375,1163),(343,1130),(312,1100),(290,1074),(262,1056)],float); ex=(MID-EF[:,0])*K; eh=1.57078-EF[:,1]*K
E1=np.stack([ex,np.interp(ex,[0,.09,.15],[-.31,-.295,-.255]),eh],1); E2=np.array([(.158,-.240,S.CH+.117),(.170,-.228,S.CH+.127),(.181,-.215,S.CH+.136),(.190,-.200,S.CH+.145),(.198,-.180,S.CH+.153),(.203,-.158,S.CH+.160),(.207,-.138,S.CH+.170),(.209,-.124,S.CH+.186),(.210,-.115,S.CH+.203),(.210,-.108,S.CH+.219),(.210,-.100,S.CH+.236),(.209,-.090,S.CH+.250),(.208,-.078,S.CH+.262)])
EDG=onto(np.concatenate([E1,E2])); phi=lambda p:np.degrees(np.arctan2(np.abs(p[:,0]),-(p[:,1]+.05))); pe=np.maximum.accumulate(phi(EDG)+np.arange(len(EDG))*1e-3); he=EDG[:,2]; re=np.hypot(EDG[:,0],EDG[:,1]+.016)
ph=phi(P); r=np.hypot(x,y+.016); top=np.interp(ph,pe,he); rj=np.interp(ph,pe,re); dp=(top-z)+.75*np.maximum(0,rj-.016-r)*(z<S.CH+.05)                                         # how far below the upper edge
YB=np.interp(h,[-.02,.012,.0195,.026,.043,.075,.110],[-.205,-.180,-.157,-.135,-.1120,-.0880,-.0770]); inb=st(.004,-.010,y-YB+S1*.0012)*st(.142,.156,r+S1*.0012)*(1-eark)*st(.246,.222,h+S2*.004)*st(S.CH-.030,S.CH-.012,z)
psi=lambda a:np.radians(np.interp(a,[0,4,10,16,27,34,41,50,60,75,85],[0,12,22,26,24,8,-8,-14,-22,-30,-32]))
def down(p,n,s,a): 
    rad=np.stack([-p[:,0],-(p[:,1]+.016),0*p[:,0]],1); rad/=np.linalg.norm(rad,axis=1,keepdims=True); t=np.array([0,0,-1.])+rad*.45*np.clip(-n[:,2:],0,1)*1.4; t=t-n*(t*n).sum(1,keepdims=True); t/=np.linalg.norm(t,axis=1,keepdims=True); c=np.cross(t,n)*s[:,None]*1.; return t*np.cos(a)[:,None]+c*np.sin(a)[:,None]
seg=np.linalg.norm(np.diff(EDG,axis=0),axis=1); L=np.concatenate([[0],np.cumsum(seg)]); rng=np.random.default_rng(5); PT=[]; AT=[]
for sd in (1,-1):
    s=np.arange(.0035 if sd>0 else -.0035,L[-1]-.002,.0066); s=np.clip(s+rng.uniform(-.0012,.0012,len(s)),0,L[-1]); q=np.stack([np.interp(s,L,EDG[:,i]) for i in range(3)],1); q[:,0]*=sd; a=phi(q); fz=np.interp(a,[0,30,60],[.7,1,1.3]); q[:,2]+=rng.uniform(-.0062,.0050,len(s))*fz; q=onto(q); ln=np.interp(a,[0,20,40,60,80],[.030,.036,.046,.056,.050])*rng.uniform(.85,1.15,len(s)); M=26; sn=np.full(len(s),sd,float); jit=rng.uniform(-.10,.10,len(s)); wd=np.interp(a,[0,40,70],[.0024,.0022,.0019])*rng.uniform(.8,1.2,len(s))
    for t in range(M+1): PT.append(q.copy()); AT.append(np.stack([np.full(len(s),t/M),wd,ln],1)); n=grad(q); q=q+down(q,n,sn,psi(phi(q))*(1-.35*t/M)+jit)*(ln/M)[:,None]; q=q-grad(q)*sdf(q)[:,None]
for sd in (1,-1):                                                              # and inside the band, denser towards the ear
    k=[(a,b) for a in np.arange(.004,L[-1],.0072) for b in np.arange(.012,.12,.013)]; k=np.array(k)+rng.uniform(-.003,.003,(len(k),2)); q=np.stack([np.interp(np.clip(k[:,0],0,L[-1]),L,EDG[:,i]) for i in range(3)],1); q[:,0]*=sd; q=onto(q)
    for _ in range(14): n=grad(q); q=q+down(q,n,np.full(len(q),sd,float),psi(phi(q)))*(k[:,1]/14)[:,None]; q=q-grad(q)*sdf(q)[:,None]
    a=phi(q); m=(a>38)|(k[:,1]<.03); q=q[m]; a=a[m]; ln=np.interp(a,[0,20,40,60,80],[.020,.024,.034,.042,.042])*rng.uniform(.8,1.2,len(q)); M=26; sn=np.full(len(q),sd,float); jit=rng.uniform(-.12,.12,len(q)); wd=np.interp(a,[0,40,70],[.0019,.0019,.0018])*rng.uniform(.75,1.15,len(q))
    for t in range(M+1): PT.append(q.copy()); AT.append(np.stack([np.full(len(q),t/M),wd,ln],1)); n=grad(q); q=q+down(q,n,sn,psi(phi(q))*(1-.35*t/M)+jit)*(ln/M)[:,None]; q=q-grad(q)*sdf(q)[:,None]
PT=np.concatenate(PT); AT=np.concatenate(AT); bz=np.flatnonzero((inb>.01)&(dp>-.02)); 
def beard():
    """nearest stroke of every texel: its tapered cover"""
    d,j=cKDTree(PT).query(P[bz],k=10,workers=6); t=AT[j,0]; w=AT[j,1]*np.minimum(1,t/.45)**.8*np.where(t>.8,np.maximum(0,1-(t-.8)/.2*.6),1); return st(.0009,-.0007,d-w).max(1)
bs=np.zeros(len(P),F); bs[bz]=beard(); PJ=[0,14,24,34,45,56,66,74,82,90]; HJ=np.interp(ph,PJ,[.004,.006,.012,.020,.026,.036,.048,.062,.075,.080]); band=np.maximum(top-S.CH-HJ,.02); t=(dp+S1*.0016+S2*.0020)/band          # 0 upper edge .. 1 jaw line
tone=mix(mix(hx('A56A42'),hx('7C4F34'),st(.05,.45,t)),mix(hx('523829'),hx('35241C'),st(.62,1.05,t)),st(.40,.76,t)); den=st(-.02,.34,t)*(.55+.42*st(.28,.68,t))*inb; C=mix(C,tone,den)
C=mix(C,mix(hx('55331F'),hx('2A1B15'),st(.10,.72,t)),bs*inb*st(-.009,.000,dp)*(.86-.42*st(.62,1.0,t))); C=mix(C,hx('6E4A35'),st(.7,1.7,S2)*st(.30,.6,t)*st(1.15,.85,t)*inb*.34); C=mix(C,hx('231610'),st(.7,1.7,-S1)*st(.45,.8,t)*inb*.42)
# the patch under the lip
pa=G.poly([(609,1149),(625,1154),(660,1158),(705,1159),(755,1157),(790,1152),(808,1148),(803,1166),(791,1184),(772,1202),(748,1217),(726,1229),(715,1228),(707,1240),(698,1228),(676,1220),(650,1206),(630,1188),(616,1167)],1.0); lay(pa,'3C281F',.97,False)
for pts,w,c,k in (([(612,1152),(630,1184),(655,1207),(688,1224)],[3,9,9,2],'170C09',.9),([(804,1152),(792,1180),(762,1207),(728,1226)],[3,9,9,2],'170C09',.9),([(628,1158),(645,1180),(668,1206)],[6,9,2],'65432F',.8),([(662,1160),(676,1190),(690,1218)],[6,8,2],'5C3B2B',.75),([(784,1156),(764,1180),(736,1210)],[6,9,2],'65432F',.8),([(752,1160),(736,1190),(722,1216)],[5,7,2],'543628',.7),([(705,1162),(706,1200),(706,1236)],[14,16,6],'2A1A14',.8)): lay(G.stroke(pts,w,1.0)*pa,c,k,False)
# ---------------------------------------------------------------- ear, traced from 090_Right.png in its pixels
E=Sheet(140,125,195,185,14); eg=S.egg(es); rr=np.hypot(eg[:,1]/(S.EGB*(1+S.EGK*np.clip(eg[:,2]/S.EGA,-1,1))),eg[:,2]/S.EGA); eu=168.0-es[:,1]*S.EGY/.0038; ev=154.6-es[:,2]/.0038; out=st(-.15,.25,NR[:,0]*sg)*eark
C=mix(C,hx('D48650'),eark*st(.62,.98,rr)*.45); C=mix(C,hx('C47441'),out*st(.75,.25,rr)*.45)
co=E.poly([(158.3,152.6),(159.4,148.6),(161.6,145.4),(164.8,143.5),(168.2,143.3),(171.6,145.0),(174.4,148.3),(176.4,151.8),(175.4,153.8),(174.2,156.4),(174.8,159.2),(176.8,161.4),(179.4,163.4),(178.4,165.3),(174.6,165.7),(170.8,164.6),(168.0,162.1),(166.5,158.4),(167.0,154.8),(168.9,151.6),(170.4,149.6),(166.6,149.7),(162.6,149.6),(160.2,150.9)],.35)
ln=np.maximum(E.stroke([(158.6,152.0),(159.9,148.0),(162.2,145.2),(165.2,143.9),(168.4,143.8),(171.6,145.6),(174.2,148.8),(175.9,151.9)],[.3,1.4,2.2,2.5,2.6,2.5,2.2,1.4],.30),E.stroke([(175.9,151.6),(174.2,154.6),(173.6,157.2),(174.6,160.0),(176.8,162.2),(179.0,163.7)],[1.6,2.0,2.2,1.9,1.6,.4],.30))
C=mix(C,mix(hx('A6572C'),hx('8C4420'),st(150,165,ev)),E.at(co,eu,ev)*out*.95); C=mix(C,hx('642709'),E.at(ln,eu,ev)*out*.92); C=mix(C,SHD,eark*st(.2,-.5,NR[:,0]*sg)*.7)
# ---------------------------------------------------------------- short hair of the sides and the nape on the scalp
jag=.0008+.0034*st(.02,.12,y)+.0085*st(1.350,1.322,z)*st(-.03,-.06,y); ha=st(-.0016,.0020,hm+S2*jag+S1*jag*.5); HB,HD,HL=hx('2A201D'),hx('140D0B'),hx('4A3A34'); hc=mix(HB,hx('352926'),st(-.25,.55,NR[:,2])*.8); hc=mix(hc,HD,np.clip(st(.2,1.6,-S2)*.34+st(.4,1.8,-S1)*.16,0,1)); hc=mix(hc,HL,np.clip(st(.5,1.8,S2)*.30+st(.6,1.8,S1)*.14,0,1)*st(-.5,.6,NR[:,2]+.4))
hc=mix(hc,hx('5A4032'),st(.024,.0,hm+S2*.004)*st(.10,.0,y)*.55); hc=mix(hc,hx('4C3528'),st(.045,.0,hm+S2*.010)*st(.05,.16,y)*.60); VR=Sheet(60,80,200,205,8); VL=Sheet(120,75,262,200,8); rx,ry=166-y/.0038,497.5-z/.0038; lx,ly=163.5+y/.0038,493-z/.0038; wr=st(.25,.60,-NR[:,0])*(1-eark); wl=st(.25,.60,NR[:,0])*(1-eark); vis=st(.35,.60,AO)
def side(V,u,v,wt,pts,w,c,k):
    global hc; hc=mix(hc,hx(c),V.at(V.stroke(pts,w,.35),u,v)*wt*vis*k)
for pts in ([(195,99),(180,105),(165,109),(148,113)],[(194,102.5),(178,110),(162,116),(149,121)],[(193,106),(179,114),(165,121),(155,127)],[(191.5,110),(181,117),(170,125)],[(190.5,114.5),(182,121),(174,128)],[(190,120),(185,126),(179,133)],[(190,127),(186.5,134),(183,140)],[(146,121),(141,130),(133,138),(122,144)],[(124,147),(128,155),(134,161)],[(137,140),(138,149),(143,158)],[(112,150),(119,160),(128,169)],[(120,167),(130,177),(139,186)],[(133,166),(141,175),(148,181)]): side(VR,rx,ry,wr,pts,[.2,1.5,1.3,.2],'0F0908',.75); side(VR,rx,ry,wr,[(a+1.2,b+1.7) for a,b in pts],[.2,1.5,1.2,.2],'5A4841',.42)
for pts in ([(147,93),(158,103),(171,110),(186,118)],[(146,98),(156,109),(168,117),(181,125)],[(146.5,104),(155,114),(165,122)],[(147.5,110),(153,119),(161,127)],[(148,118),(151.5,126),(156,132)],[(191,128),(195,139),(202,148)],[(200,140),(209,149),(221,155)],[(186,150),(190,160),(191,171)],[(197,155),(202,165),(204,174)],[(212,160),(209,169),(203,177)]): side(VL,lx,ly,wl,pts,[.2,1.5,1.3,.2],'0F0908',.75); side(VL,lx,ly,wl,[(a-1.2,b+1.7) for a,b in pts],[.2,1.5,1.2,.2],'5A4841',.42)
# the drawn hair of the four main views, each where the head faces it; painted strokes only where nothing is drawn
m=np.flatnonzero(ha>0); dc=np.zeros((len(m),3)); dw=np.zeros(len(m))
for v_ in 'FRBL':
    a_=np.radians(DR.VIEWS[v_][0]); w_=np.clip(NR[m]@np.array([-np.sin(a_),-np.cos(a_),0]),0,1)**5; q_,f_=DR.at(v_,P[m]); w_=w_*(st(7,1.5,f_)+.02)+1e-6; dc+=q_*w_[:,None]; dw+=w_
dc/=dw[:,None]; tr=st(.004,.05,dw); up_=(P[m]-CW.RC)@CW.RN>0; cc_,cr_=CW.colour(P[m]); ck=st(.92*92,.92*78,cr_)*up_; dc=dc*(1-ck[:,None])+cc_*ck[:,None]; tr=np.maximum(tr,ck); dc*=(1+(.10*np.clip(S2[m],-1.5,1.5)+.06*np.clip(S1[m],-1.5,1.5))*(1-ck))[:,None]; hc=hc.copy(); hc[m]=mix(hc[m],dc.astype(F),tr*.92)
fd=st(.030,-.002,hm+S2*.007+S1*.003)*np.maximum(st(-.02,.10,y),.35*st(1.36,1.30,z))*(1-eark); hc=mix(hc,hx('6B4630'),fd*.62)       # thins out towards the skin
C=mix(C,hx('8E5631'),st(-.014,.002,hm+S1*.004)*(1-eark)*.60); C=mix(C,hc,ha)
C=C*(1+(.012*S1*(.3+ha)+.012*mid*(1-ha)))[:,None]; low=.50*(1-ha)+.42*ha; C=C*(low+(1-low)*st(.12,.88,AO))[:,None]; img[cov]=C
# ---------------------------------------------------------------- locks: painted along and across each strip
def bil(R,a,b_): i=np.clip(np.floor(a).astype(int),0,len(R)-2); f=(a-i)[...,None]; j=np.floor(b_).astype(int); g=(b_-j)[...,None]; n=R.shape[1]; at=lambda i,j:R[i,j%n]; return (at(i,j)*(1-g)+at(i,j+1)*g)*(1-f)+(at(i+1,j)*(1-g)+at(i+1,j+1)*g)*f
meta=HR['locks_meta']; off=np.concatenate([[0],np.cumsum(meta[:,0]*meta[:,1])]); rect=UV['rect']; GV=UV['gv']; cl=cov.copy(); rng=np.random.default_rng(3)
CROWN=[i for i,k in enumerate(HA.LOCKS) if k.get('fit')]
def along(k,U,cc,wide):
    """pixels of the drawing a lock was traced from: along its line and across it"""
    c=HA.spline([(*q,0) for q in k['pts']],14)[:,:2]; s_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]); s_/=s_[-1]; t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); m=len(k['pts']); w=np.interp(U,s_[np.minimum(np.arange(m)*14,len(s_)-1)],k['w'])
    f=lambda a:np.interp(U,s_,a); return f(c[:,0])-f(t[:,1])*cc*w*wide,f(c[:,1])+f(t[:,0])*cc*w*wide
def drawn(i,p,U,cc):
    k=HA.LOCKS[i]; v=k['view']
    if k.get('like'): return DR.look(k['like'][0],*along(dict(pts=k['like'][1],w=k['like'][2]),.03+.94*U,cc,.92))[0]*k.get('dim',1.)                 # painted like the curl of the drawing it stands for
    if v=='T': d=HA.LOCKS[CROWN[i%len(CROWN)]]; x_,y_=along(d,.08+.84*U,cc,1.1); return DR.look('B',x_,np.interp(y_,[24,51,91],[31,62,95]))[0]                       # hidden from every drawing: shaded like a lock of the crown
    if v=='B' and k.get('fit'): x_,y_=DR.pixel('B',p); return DR.look('B',x_,np.interp(y_,[4,24,51,91,111],[11,31,62,95,115]))[0]
    if v=='M':
        vs_=[k.get('tone','Z') if q[0]=='P' else q[0] for q in k['pts']]; m=len(vs_); c3=HR[f'c{i}'][:,:3]; o=np.zeros(p.shape); wt=np.zeros(U.shape)
        for a in sorted(set(vs_)):
            j=[x for x in range(m) if vs_[x]==a]; w=np.interp(U*(m-1),np.arange(m),[1. if x in j else 0. for x in range(m)])+1e-6; o+=DR.at(a,p)[0]*w[...,None]; wt+=w
        return o/wt[...,None]
    return DR.at(v,p)[0]
for k,(n,sgm) in enumerate(meta):
    X,Y,w,hh=rect[k]; R=HR['locks_v'][off[k]:off[k+1]].reshape(n,sgm,3); u=np.clip((np.arange(-1,w+1))/(w-1),0,1); v=np.clip((np.arange(-1,hh+1))/(hh-1),0,1); U,V=np.meshgrid(u,v); ri=U*(n-1); rg=np.interp(V,GV[k],np.arange(sgm+1)); p=bil(R,ri,rg)
    du=np.gradient(p,axis=1); dv=np.gradient(p,axis=0); nn=np.cross(du,dv); nn/=np.maximum(np.linalg.norm(nn,axis=-1,keepdims=True),1e-9); cen=bil(np.repeat(R.mean(1,keepdims=True),sgm,1),ri,rg*0); nn*=np.where(((p-cen)*nn).sum(-1).mean()>0,1,-1); c_=HR[f'c{k}']; width=2*np.median(c_[:,6]); Ln=np.linalg.norm(np.diff(c_[:,:3],axis=0),axis=1).sum()
    rib=np.abs(np.einsum('ij,ij->i',R[:,4]-c_[:,:3],c_[:,3:6])).mean()<.25*c_[:,7].mean(); 
    if rib: cc=rg/8*2-1; under=rg>8.02; cc=np.clip(cc,-1,1)
    else: an=rg*2*np.pi/sgm; cc=np.cos(an); under=np.sin(an)<-.35
    edge=st(.74,1.0,np.abs(cc)) if rib else st(.86,1.05,np.abs(cc))*.5; c=drawn(k,p,U,cc)
    m=cc.size; q=np.stack([cc.ravel()*width/.0052*.5,(U*Ln/.060).ravel(),np.full(m,k*7.31)],1); n1=noise(q,1,k).reshape(cc.shape)-.5; c=c*(1+.22*n1)[...,None]; c=mix(c,hx('0B0706'),edge*.80); c=mix(c,hx('0E0908'),under*.9)
    c=mix(c,hx('120B0A'),st(.90,1.0,U)*.35); a=AOI[np.clip(np.arange(Y-1,Y+hh+1),0,N-1)[:,None],np.clip(np.arange(X-1,X+w+1),0,N-1)[None]]; c=c*(.55+.45*st(.08,.70,a))[...,None]; ys=slice(max(Y-1,0),Y+hh+1); xs=slice(max(X-1,0),X+w+1); img[ys,xs]=c; cl[ys,xs]=True
# ---------------------------------------------------------------- tiles of the face patches (1 texel = 1 traced pixel)
def tile(name,x0,y1,f): a,b0,c0,d=TL.TILES[name]; X,Y=np.meshgrid(np.arange(a-3,c0+3)+.5-a+x0,y1-(np.arange(b0-3,d+3)+.5-b0)); img[b0-3:d+3,a-3:c0+3]=np.clip(f(X,Y),0,1); cl[b0-3:d+3,a-3:c0+3]=True
def brow(X,Y):
    s=Sheet(80,120,650,380,2); a=lambda i:s.at(i,X,Y); body=s.poly([(116,368),(118,330),(125,290),(140,255),(165,222),(195,195),(230,172),(270,158),(310,150),(345,149),(390,153),(440,162),(490,177),(530,193),(560,212),(585,240),(600,270),(607,302),(607,322),(600,337),(585,340),(560,331),(520,320),(470,308),(420,297),(370,287),(320,281),(280,281),(240,287),(205,300),(175,318),(145,342)],0)
    ins=gaussian_filter(body,2*7); c=np.broadcast_to(hx('2B201D'),X.shape+(3,)).copy(); c=mix(c,hx('352825'),a(s.stroke([(170,270),(260,205),(380,195),(480,225),(560,280)],[20,60,60,60,20],14))*.8)
    for p,w,k in (([(318,196),(385,214),(450,246),(505,284),(548,326)],7,.75),([(292,222),(350,243),(410,266),(455,290),(486,312)],7,.7),([(462,186),(508,222),(542,266),(565,314)],7,.7),([(385,176),(450,202),(510,246),(556,304)],6,.6),([(230,205),(290,212),(350,228)],5,.45),([(520,200),(556,240),(578,290)],6,.6),([(400,250),(440,272),(480,300)],5,.5)): c=mix(c,hx('140C0A'),a(s.stroke(p,[1,w,w,1],1.6))*k)
    for p,w,k in (([(300,176),(380,184),(450,208),(520,256)],6,.5),([(340,214),(410,238),(470,276)],6,.45),([(200,226),(250,196),(310,186)],7,.45),([(490,206),(535,254),(560,306)],5,.5)): c=mix(c,hx('48372F'),a(s.stroke(p,[1,w,w,1],1.8))*k)
    c=mix(c,hx('080404'),st(.86,.52,a(ins))*.95)
    for p in ([(554,300),(566,318),(580,338)],[(576,292),(584,314),(596,336)],[(592,290),(597,312),(600,330)]): c=mix(c,hx('A06A45'),a(s.stroke(p,[1,5,4],1.2))*.75)
    return c
tile('brow',105,355,brow)
def must(X,Y):
    s=Sheet(235,740,720,980,2); a=lambda i:s.at(i,X,Y); body=s.poly([(295,959),(269,939),(257,918),(252,895),(255,872),(265,850),(280,832),(300,818),(325,808),(368,808),(420,797),(480,776),(560,764),(630,762),(655,768),(680,778),(702,785),(760,800),(760,820),(701.5,812),(690,840),(670,855),(640,868),(600,880),(560,888),(470,899),(385,907),(328,911),(312,918),(300,930),(297,945)],0); ins=gaussian_filter(body,2*7)
    c=np.broadcast_to(hx('261C19'),X.shape+(3,)).copy(); c=mix(c,hx('372A26'),a(s.stroke([(275,900),(300,845),(380,832),(480,805),(580,785),(660,795)],[14,40,40,46,44,14],12))*.85); c=mix(c,hx('0F0908'),a(s.stroke([(300,925),(325,885),(400,870),(500,872),(600,862)],[10,30,34,28,16],10))*.8)
    for p,w,k in (([(540,786),(500,814),(462,842),(424,872),(396,898)],7,.8),([(608,782),(566,812),(526,846),(488,882)],8,.85),([(676,790),(636,820),(596,850),(560,878)],7,.8),([(470,788),(428,808),(384,828),(344,852),(316,880)],7,.7),([(390,816),(346,836),(312,866),(296,904)],7,.7),([(646,776),(610,800),(575,830)],5,.5),([(320,820),(290,848),(276,890),(284,930)],6,.5)): c=mix(c,hx('0E0807'),a(s.stroke(p,[1,w,w,1],1.6))*k)
    for p,w,k in (([(560,776),(515,806),(470,836)],7,.55),([(640,790),(600,820),(560,850)],7,.5),([(480,792),(440,806),(400,824)],7,.5),([(350,822),(310,846),(290,880)],7,.5),([(690,800),(660,826),(630,848)],6,.45)): c=mix(c,hx('4E3D37'),a(s.stroke(p,[1,w,w,1],2.0))*k)
    c=mix(c,hx('070404'),st(.84,.50,a(ins))*.95); return mix(c,hx('9A6644'),a(s.stroke([(282,934),(290,946),(296,957)],[1,4,3],1.2))*.7)
tile('must',MID-460,970,must)
def mouth(X,Y):
    s=Sheet(320,850,1084,1115,2); Xm=np.minimum(X,2*MID-X); a=lambda i:s.at(i,Xm,Y); c=np.broadcast_to(hx('1C0B06'),X.shape+(3,)).copy(); c=mix(c,hx('090302'),a(s.stroke([(405,905),(420,960),(460,1010)],[30,34,20],8))*.8)
    c=mix(c,hx('5C2511'),a(s.stroke([(330,915),(395,995),(470,1048),(560,1083),(650,1099),(735,1103)],[4,12,20,26,28,28],2.5))*.95); t=s.poly([(421,905),(450,901),(480,898),(520,895),(560,893),(630,889),(701.5,888),(773,889),(773,1077.5),(701.5,1078.5),(660,1077),(610,1070),(560,1058),(520,1040),(490,1020),(470,1000),(456,980),(445,962),(433,942),(425,920)],.8); tc=mix(hx('FDF1E3'),hx('FFF8EE'),st(960,1040,Y))
    tc=mix(tc,hx('E6B492'),a(s.poly([(418,900),(800,880),(800,898),(702,903),(690,898),(640,900),(570,905),(552,912),(546,922),(538,911),(512,910),(486,916),(478,934),(474,960),(462,972),(446,960),(430,930)],3))*.95); tc=mix(tc,hx('FBEBDC'),a(s.poly([(452,922),(462,918),(470,926),(472,944),(468,962),(458,950)],3))*.95); tc=mix(tc,hx('D8A17E'),a(s.stroke([(422,908),(432,940),(452,975),(480,1010)],[8,12,10,3],4))*.8)
    tc=mix(tc,hx('C98E6B'),a(s.stroke([(456,972),(485,982),(520,989),(556,991)],[5,5,4,4],1.4))*.8); tc=mix(tc,hx('9C5B3C'),a(s.stroke([(548,989),(556,990),(564,989)],[4,6,4],1.2))*.7); tc=mix(tc,hx('F3DFCB'),a(s.stroke([(500,1015),(560,1048),(640,1066),(730,1070)],[6,14,14,14],6))*.7); return mix(c,tc,a(t))
tile('mouth',330,1105,mouth)
def gap(X,Y): v=1-(Y/240); u=(X-64)/64; c=mix(hx('4A1610'),hx('150504'),st(.35,1.,v)); tg=np.hypot(u/.72,(v-.02)/.55); c=mix(c,hx('C4615A'),st(1.05,.85,tg)); return mix(c,hx('DB8078'),st(.8,.2,np.hypot(u/.6,(v-.16)/.28))*.6)
tile('gap',0,240,gap); tile('lash',0,96,lambda X,Y:np.broadcast_to(hx('0B0504'),X.shape+(3,)).copy())
save(spread(img,cl),'Dahoom_Head.png')

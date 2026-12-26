"""Noni, step 7: paints textures/Noni_Color.png and Noni_Eyes.png. Every texel knows its 3D position, so there are no seams.
Markings are placed in the same projections as the reference: forehead from Outfit/Front.png, back of the head and spine from Outfit/Back.png, sides blended in between."""
import numpy as np, os, json
from PIL import Image
from scipy.ndimage import map_coordinates, distance_transform_edt, gaussian_filter
from concurrent.futures import ThreadPoolExecutor
import noni_shape as S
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
arm=(np.minimum(S.cone(Q,S.SH+S.U1*.03,S.EL,.046,.042),S.cone(Q,S.EL,S.WR+S.U2*.06,.042,.052))<.012)&~HD
tail=np.zeros(len(P),F); td=np.full(len(P),9.,F); tg=np.zeros_like(P); tc=np.zeros_like(P); m=np.flatnonzero((y>.19)&(z<1.18)&~HD); n=len(S.TC)
for i in range(n-1):
    a,b=S.TC[i],S.TC[i+1]; e=b-a; t=np.clip((P[m]-a)@e/(e@e),0,1); q=np.linalg.norm(P[m]-a-t[:,None]*e,axis=1)-S.TRR[i]; k=q<td[m]; j=m[k]; td[j]=q[k]; tail[j]=((i+t)/(n-1))[k]; tg[j]=e/np.linalg.norm(e); tc[j]=(a+t[:,None]*e)[k]
ist=(td<.010)&(y>.205); ear=HD&(S.EAR(es)<.010)&(es[:,2]>-.060)
fl=np.where(HD[:,None],P-np.array([0,-.12,1.40],F),np.array([0,.15,-1],F)+np.stack([x*1.2,y*0,z*0],1)); fl=np.where(arm[:,None],S.U2.astype(F)*s1+[0,0,0],fl); fl=np.where(ist[:,None],tg,fl); fl=np.where(ear[:,None],S.EA.astype(F)*s1+(es[:,:1]*4)*S.EX.astype(F)*s1,fl)
fl=fl-NR*(fl*NR).sum(1,keepdims=True); fl/=np.maximum(np.linalg.norm(fl,axis=1,keepdims=True),1e-6)
def strokes(f,step,cnt):
    def g(k):
        o=np.zeros(len(k),F)
        for t in range(cnt): o+=h3(np.floor((P[k]+fl[k]*(t-cnt/2)*step)*f)+int(f))
        return (o/cnt-.5)*np.sqrt(cnt)*1.9
    return par(g)
S1=strokes(620,.0016,12); S2=strokes(260,.0034,12); big=par(lambda k:noise(P[k],26))-.5; mid=par(lambda k:noise(P[k],85))-.5; jag=S2*.0007+S1*.0004          # jag: every marking gets a slightly furry edge
BASE,DEEP,VIO,VIOL,SPOT=hx('352C3B'),hx('231B28'),hx('453854'),hx('604A78'),hx('0F0A12')
up=NR[:,2]; C=np.broadcast_to(BASE,P.shape).copy()
C=mix(C,DEEP,np.clip(st(.15,-.85,up)*.85,0,1)); C=mix(C,VIO,st(.10,.95,up)*.75); C=mix(C,VIO,HD*st(1.44,1.60,z)*.45); C=mix(C,DEEP,HD*st(1.40,1.31,z)*.45)
C=mix(C,hx('3D3345'),(~HD)*st(.09,.02,y)*st(1.25,1.12,z)*st(.86,.95,z)*~arm*.45)                                                         # soft lighter belly
C=mix(C,DEEP,(~HD)*(~ist)*st(.030,.004,ax)*st(.955,.92,z)*st(.835,.885,z)*.55)
MARK=np.zeros(len(P),F); HOLE=np.zeros(len(P),F)                                                                            # dark markings / lighter centres
def put(m): 
    global MARK; MARK=np.maximum(MARK,m)
# ---- body spots: anchor on the surface, ellipse in the tangent plane (radius across, radius along the fur)
def world_body(p): g,lo,h=G['body']; c=(p-lo)/h; return map_coordinates(g,c.T,order=1,mode='nearest')
def cast(o,d):
    o=np.array(o,F); d=np.array(d,F)/np.linalg.norm(d)
    for _ in range(80): o=o+d*np.clip(world_body(o[None])[0],-.02,.02)*.9
    e=.004; n=np.array([world_body((o+np.eye(3,dtype=F)[i]*e)[None])[0]-world_body((o-np.eye(3,dtype=F)[i]*e)[None])[0] for i in range(3)]); return o,n/np.linalg.norm(n)
def spot(o,n,ra,rl,ang=0,along=(0,0,1),part=None,ring=0):
    al=np.array(along,F); al=al-n*(al@n); al/=np.linalg.norm(al); ac=np.cross(n,al); a=np.radians(ang); u=al*np.cos(a)+ac*np.sin(a); w=-al*np.sin(a)+ac*np.cos(a); d=P-o; k=np.flatnonzero((np.abs(d).max(1)<rl*1.7)&(~HD)&(NR@n>.15)&(part if part is not None else True)); q=np.hypot((d[k]@w)/ra,(d[k]@u)/rl)+jag[k]/ra*1.2; m=st(1.10,.90,q); MARK[k]=np.maximum(MARK[k],m)
    if ring: HOLE[k]=np.maximum(HOLE[k],st(ring+.12,ring-.12,q))
notail=(~ist)&(~arm)
for sg in (1,-1):
    for zz,xx,ra,rl,an in ((.945,.066,.0125,.0190,8),(.897,.082,.0105,.0160,5),(.850,.084,.0085,.0135,0)): o,n=cast((sg*xx,-.20,float(S.Zm(zz))),(0,1,0)); spot(o,n,ra,rl,an*sg,part=notail)     # front of the thighs
    for th,zz,ra,rl in ((66,.918,.0095,.0175),(92,.985,.0105,.0170),(118,.952,.0135,.0185),(88,.930,.0125,.0185),(145,.980,.0115,.0160),(104,.893,.0125,.0185),(136,.900,.0125,.0175),(80,.868,.0095,.0150),(118,.845,.0105,.0155),(150,.862,.0100,.0140),(97,.822,.0085,.0125)):
        a=np.radians(th); d=np.array([sg*np.sin(a),-np.cos(a),0]); o,n=cast(np.array([sg*.045,.125,float(S.Zm(zz))])+d*.25,-d); spot(o,n,ra,rl,0,part=notail)
    for zz,xx,ra,rl in ((1.196,.027,.0070,.0120),(1.120,.028,.0078,.0130),(1.050,.031,.0085,.0130),(1.004,.046,.0090,.0130),(1.215,.056,.0065,.0110),(1.160,.054,.0068,.0115),(1.085,.053,.0070,.0115)): o,n=cast((sg*xx,.45,float(S.Zm(zz))),(0,-1,0)); spot(o,n,ra,rl,part=notail)
    for t_,sd,ra,rl in ((.015,-.55,.0070,.0110),(.045,-.80,.0065,.0100),(.030,-.05,.0060,.0095)): o,n=cast(((S.SH+S.U1*t_)*[sg,1,1]+np.array([0,.25,.10+sd*.05])),(0,-1,-.4)); spot(o,n,ra,rl,20*sg)          # back of the shoulders
for zz,rl in ((1.238,.0130),(1.158,.0140),(1.086,.0140),(1.022,.0130)): o,n=cast((0,.45,float(S.Zm(zz))),(0,-1,0)); spot(o,n,.0078,rl,part=notail)
# ---- tail: rosettes in two staggered rows, a few of them open
T=np.linspace(0,1,len(S.TC)); k=0
for t_ in np.arange(.13,.985,.066):
    i=min(int(t_*(len(S.TC)-1)),len(S.TC)-2); c0=S.TC[i]; dd=S.TC[i+1]-S.TC[i]; dd/=np.linalg.norm(dd); rr=S.TRR[i]; ref=np.cross(dd,[0,1,0]); ref/=np.linalg.norm(ref); bi=np.cross(dd,ref)
    for f in ((20,140,262) if k%2==0 else (80,200,322)): a=np.radians(f+13*np.sin(k*2.1)); n=ref*np.cos(a)+bi*np.sin(a); spot((c0+n*rr).astype(F),n.astype(F),.0092+.0014*np.sin(k*1.7+f),.0150+.002*np.cos(k*2.3+f),6*np.sin(k+f),dd,ist,ring=.42 if (k*3+f)%5==0 else 0)
    k+=1
# ---- head markings in the projections of the reference (metres)
fr=st(.075,.045,y); bk=st(.150,.185,y); hd=HD&~ear; xx=x+jag*.8; zz=z+jag*.8
def el(a,b,u0,v0,ru,rv,ang=0): c,s=np.cos(np.radians(ang)),np.sin(np.radians(ang)); du,dv=a-u0,b-v0; return np.hypot((du*c+dv*s)/ru,(-du*s+dv*c)/rv)
def disc(q,w=.09): return st(1+w,1-w,q)
top=hd&(y<.115)
put(top*fr*disc(el(xx,zz,0,1.5925,.0165,.0150))); HOLE=np.maximum(HOLE,top*fr*disc(el(xx,zz,0,1.5965,.0042,.0070),.25)*.55)
for sg in (1,-1):
    put(top*fr*disc(el(xx,zz,sg*.0510,1.5790,.0205,.0135,-24*sg))); HOLE=np.maximum(HOLE,top*fr*disc(el(xx,zz,sg*.0510,1.5785,.0092,.0042,-24*sg),.25)*.75)
    put(top*fr*disc(el(xx,zz,sg*.0257,1.5535,.0112,.0150,10*sg)))
put(top*fr*disc(el(xx,zz,0,1.5385,.0070,.0145)))
def arc(a,b,u0,v0,ru,rv,wd,mid,half):
    """open rosette: ring with a gap; mid/half = direction and half width of the drawn part in degrees (0 = right, 90 = up)"""
    q=el(a,b,u0,v0,ru,rv); an=np.degrees(np.arctan2((b-v0)/rv,(a-u0)/ru)); da=np.abs((an-mid+180)%360-180); return st(1.10,.94,q)*st(1-wd-.12,1-wd+.06,q)*st(half+9,half-5,da)
bh=hd*bk
put(bh*disc(el(xx,zz,0,1.5940,.0110,.0140))); put(bh*arc(xx,zz,0,1.5230,.0255,.0290,.50,0,200))
for sg in (1,-1):
    sx=xx*sg; put(bh*arc(sx,zz,.0490,1.5620,.0205,.0200,.50,60,125)); put(bh*arc(sx,zz,.0640,1.4940,.0235,.0260,.46,70,120)); put(bh*disc(el(sx,zz,.0765,1.4500,.0088,.0125,12))); put(bh*disc(el(sx,zz,.0440,1.4235,.0105,.0140,-14))); put(bh*disc(el(sx,zz,.1080,1.5200,.0085,.0150,-24))); put(bh*disc(el(sx,zz,.1130,1.4700,.0080,.0140,-14)))
put(bh*arc(xx,zz,0,1.4530,.0235,.0230,.50,-90,115))
tp=hd*st(.055,.085,y)*st(.185,.150,y); yy=y+jag*.8                                                                              # crown, seen from above (Rig/Above.png)
put(tp*arc(xx,yy,0,.1230,.0215,.0260,.50,0,200))
for sg in (1,-1): put(tp*disc(el(xx*sg,yy,.0500,.1000,.0125,.0175,-20))); put(tp*disc(el(xx*sg,yy,.0480,.1500,.0110,.0160,18)))
def line(pts,w0,al=1.0,w=None,p=5):
    """painted dark marking on both sides: pts (|x| or y, z) in the front view"""
    c=S.spline([(a,b,0) for a,b in pts],8)[:,:2]; best=np.full(len(P),9.,F); T=np.zeros(len(P),F)
    for i in range(len(c)-1):
        e=c[i+1]-c[i]; X=ax if w is None else w; t=np.clip(((X-c[i,0])*e[0]+(z-c[i,1])*e[1])/(e@e),0,1); d=np.hypot(X-c[i,0]-t*e[0],z-c[i,1]-t*e[1]); k=d<best; best[k]=d[k]; T[k]=((i+t)/(len(c)-1))[k]
    r=w0*np.sin(np.pi*np.clip(T,.02,.98))**.62; return st(1.25,.75,(best+jag*.6)/np.maximum(r,1e-4))*al
face=hd*st(.09,.03,y)
def traced(pts,soft=.35,k=8):
    """dark shape traced in pixels of Outfit/Front.png, mirrored to the other side"""
    from PIL import ImageDraw
    c=np.concatenate([S.spline([(*q,0) for q in e],12)[:,:2] for e in pts]); x0,y0=c.min(0)-6; w,h=(np.ptp(c,0)+12)*k; im=Image.new('L',(int(w),int(h))); ImageDraw.Draw(im).polygon([((a-x0)*k,(b-y0)*k) for a,b in c],fill=255); g=gaussian_filter(np.asarray(im,F)/255,soft*k); return map_coordinates(g,[((1.7113-z-jag*.25)/.001209-y0)*k,(317.3-(ax+jag*.25)/.001209-x0)*k],order=1)
put(face*traced([[(211,156),(216,149.5),(224,141.5),(235,135.2),(247,133),(258,135),(267,141),(273.5,150),(278.5,164)],[(278.5,164),(273,157.5),(266,151),(256,145.2),(244,142.2),(231,143.8),(220,149.2),(211,156)]]))                              # brows
C=mix(C,SPOT,MARK*.96); C=mix(C,hx('4B3D58'),HOLE*.9)
# ---- eyelids, bridge of the nose, muzzle
crz=face*st(.0100,.0,np.abs(el(ax,z,.0860,1.4560,.0530,.0580)-1)*.055)*st(1.440,1.470,z); C=mix(C,hx('1D151F'),crz*.55*(1-MARK))                      # shadow in the crease above the lid
C=mix(C,DEEP,face*st(1.3,.6,el(ax,z,.0270,1.4560,.0170,.0330))*.45); C=mix(C,hx('6A5480'),face*st(1.25,.10,el(ax,z,0,1.4195,.0360,.0125))*.62)                      # dark corner beside the nose, light on the dome of the nose
C=mix(C,hx('4A3C55'),face*st(1.25,.35,el(ax,z,.0330,1.3900,.0380,.0230))*.62); C=mix(C,hx('19111B'),face*st(.0060,.0,np.abs(z-np.interp(ax,[0,.0077,.0173,.0294,.0427,.0536,.062,.067],[1.3660,1.3614,1.3578,1.3568,1.3592,1.3648,1.3733,1.3825])))*(ax<.069)*.50)
C=mix(C,hx('43364E'),face*st(1.2,.2,el(ax,z,0,1.3360,.0420,.0150))*.45)
# ---- ears: dark outside with a violet rim, mauve brown inside with three soft tufts
inn=ear*st(.0035,-.0010,S.EAI(es))*(es[:,1]<.012); C=mix(C,VIO,ear*(1-inn)*st(.03,.08,es[:,2])*.6); C=mix(C,mix(mix(hx('2A1F27'),hx('5A4850'),st(.072,.020,np.hypot(es[:,0]-.006,es[:,2]+.010))),hx('33272F'),st(.020,.062,es[:,2])*.8),inn)
for u0,v0,r0,a0 in () and ((-.002,.004,.034,235),(.004,-.018,.034,240),(-.012,.022,.026,230)): C=mix(C,hx('2A1E26'),inn*arc(es[:,0],es[:,2],u0,v0,r0,r0,.16,a0+15,38)*.40)
fluff=inn*st(.45,1.1,S2*.55+S1*.25+.5)*st(.0,-.050,es[:,2]+es[:,0]*.4); C=mix(C,hx('66545E'),fluff*.25)
# ---- paws: creases between the toes, pink pads
near=(~HD)&(np.linalg.norm(hs-[.045,0,0],axis=1)<.085); pal=near&(hs[:,2]<.0); cr=np.zeros(len(P),F)
for a,b in zip(S.TOES,S.TOES[1:]): cr=np.maximum(cr,near*st(.0030,.0009,np.abs(hs[:,1]-(a[1]+b[1])/2))*st(.040,.056,hs[:,0])*(hs[:,2]>-.010))
fq=Q-S.FC.astype(F)
for a,b in zip(S.FT,S.FT[1:]): cr=np.maximum(cr,(~HD)*st(.0032,.0010,np.abs(fq[:,0]-(a[0]+b[0])/2))*st(-.036,-.056,fq[:,1])*(z<.755)*(z>.660))
C=mix(C,hx('100B13'),cr*.85); PADC,PADL=hx('EE9BA9'),hx('F9BDC4')
pd=np.sqrt(((hs[:,0]-.030)/.0245)**2+((hs[:,1])/(.0285-.006*np.clip((hs[:,0]-.030)/.02,-1,1)))**2); pm=pal*st(1.06,.94,pd)*st(-.022,-.030,hs[:,2])
for a,b in S.TOES: pm=np.maximum(pm,pal*st(1.10,.92,np.sqrt(((hs[:,0]-a-.001)/.0125)**2+((hs[:,1]-b)/.0100)**2))*st(-.010,-.015,hs[:,2]))
sole=(~HD)&(z<.6665)&(up<-.35); pm=np.maximum(pm,sole*st(1.06,.94,np.sqrt((fq[:,0]/(.0345-.007*np.clip(-fq[:,1]/.04+.6,-1,1)))**2+((fq[:,1]-.022)/.0370)**2)))
for a,b in S.FT: pm=np.maximum(pm,sole*st(1.08,.92,np.hypot((fq[:,0]-a*.93)/.0118,(fq[:,1]-b-.018)/.0150)))
# ---- hair strokes, soft shading
C=C*(1+(.045*S1+.055*S2+.05*mid)*(1-.5*MARK))[:,None]; C=mix(C,PADC,pm); C=mix(C,PADL,pm*st(-.6,-1.0,(NR*(S.HB.astype(F)*s1)).sum(1))*.45); C=C*(.62+.38*st(.30,.95,AO))[:,None]
img=np.zeros((N,N,3),F); img[cov]=np.clip(C,0,1); idx=distance_transform_edt(~cov,return_distances=False,return_indices=True); img=img[idx[0],idx[1]]
# ---- mouth corner and flat swatches (same layout as Basbousa)
MU=(.004,.924,.300,.996); a0,b0,a1,b1=[int(t*N) for t in MU]; X,Y=np.meshgrid(np.linspace(-1,1,a1-a0),np.linspace(0,1,b1-b0)); m=np.broadcast_to(hx('6A2230'),X.shape+(3,)).copy(); m=mix(m,hx('45141F'),st(.55,.95,Y)); tg_=np.hypot(X/.62,(Y-.10)/.55); m=mix(m,hx('EE7F88'),st(1.03,.95,tg_)); m=mix(m,hx('F9A9AC'),.6*st(.8,.25,np.hypot(X/.6,(Y-.30)/.28))); m=mix(m,hx('150D12'),np.maximum(st(.955,.985,np.abs(X)),st(.05,.015,Y))*.9); img[b0:b1,a0:a1]=m
def sw(x0,x1,c): img[int(.924*N):int(.996*N),int(x0*N):int(x1*N)]=c
sw(.31,.36,hx('0A070C')); sw(.365,.41,hx('0C080E')); r_=lambda x0,x1:np.meshgrid(np.linspace(0,1,int(x1*N)-int(x0*N)),np.linspace(0,1,int(.996*N)-int(.924*N)))
a_,b_=r_(.42,.52); L_=mix(hx('392E43'),hx('584468'),st(.25,.95,b_)); L_=mix(L_,hx('382D40'),st(.35,.0,a_)*.75); sw(.42,.52,L_)                                                # eyelid: along the lid, from the liner to the crease
a_,b_=r_(.53,.58); L_=mix(hx('0F090F'),hx('1F161F'),st(.10,.75,b_)); L_=mix(L_,hx('4E3E5E'),st(.80,1.0,b_)*.75); sw(.53,.58,L_)                                                       # nose, bottom to top
Image.fromarray((np.clip(img[::-1],0,1)*255+.5).astype(np.uint8)).save(os.path.join(H,'textures','Noni_Color.png'))
# ---- eyes, traced from Outfit/Front.png in its pixels. Left half = her left eye (mirrored), right half = her right eye; 90 reference pixels fill .45 of the width
W2,H2=2048,1024; X,Y=np.meshgrid((np.arange(W2)+.5)/W2,(np.arange(H2)+.5)/H2); lf=X<.5; px=np.where(lf,245-(X-.25)/.45*90,245+(X-.75)/.45*90).astype(F); py=(215-(Y-.5)/.90*90).astype(F)
E2=lambda cx,cy,rx,ry,ang=0:el(px,-py,cx,-cy,rx,ry,ang); sm=lambda q,w=.035:st(1+w,1-w,q)
e=mix(np.broadcast_to(hx('FFE04E'),X.shape+(3,)),hx('FFF58C'),st(1.15,.1,E2(236,229,26,17))); e=mix(e,hx('F9BC1E'),st(219,210.5,px)*.65); e=mix(e,hx('F6A814'),st(270.5,275.5,px)*.8)
edge=np.interp(px,[203,212,216,221,227,233,240,252],[214,205.5,200.5,197.6,195.6,194.4,193.8,193]); e=mix(e,mix(hx('D06C06'),hx('EC9A22'),st(184,197,py)),st(edge+.5,edge-.5,py))                    # shadow of the lid
ir=E2(253.0,211.0,20.6,26.0,4); IC=mix(hx('4A1C02'),hx('7A3A04'),st(196,216,py)); cutl=np.interp(px,[232,241,275],[219,215.2,214]); IC=mix(IC,mix(hx('EE8E02'),hx('FFC608'),st(217,235,py)),st(cutl-.7,cutl+.7,py)); IC=mix(IC,hx('B45A04'),st(262,272,px)*.75*st(214,232,py)); IC=mix(IC,hx('4B1D02'),st(.93,.985,ir)*.55); e=mix(e,hx('FFF7A0'),st(1.10,1.02,ir)*.45); e=mix(e,IC,sm(ir,.022))
pu=E2(256.0,213.0,14.0,17.2,4); e=mix(e,mix(hx('1E0B01'),hx('562503'),st(215,231,py)),sm(pu,.03)); hc=np.where(lf,251.2,249.8); hl=E2(hc,198.6,8.5,7.8); e=mix(e,hx('2A0F02'),st(1.20,1.05,hl)*.7); e=mix(e,hx('FFFFFF'),sm(hl,.05))
Image.fromarray((np.clip(e[::-1],0,1)*255+.5).astype(np.uint8)).save(os.path.join(H,'textures','Noni_Eyes.png')); print('painted')

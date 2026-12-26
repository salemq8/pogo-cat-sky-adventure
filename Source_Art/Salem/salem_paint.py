"""Salem, step 6: paints textures/Salem_Color.png and textures/Salem_Eyes.png. Every texel knows its 3D position, so there are no seams."""
import numpy as np, os, json
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates, distance_transform_edt
from concurrent.futures import ThreadPoolExecutor
import salem_shape as S
H=os.path.dirname(os.path.abspath(__file__)); B=lambda n:os.path.join(H,'build',n); CH=S.CH; F=np.float32; N=2048
D=np.load(B('model.npz')); UV=np.load(B('uv.npz')); names=json.loads(str(D['names'])); hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in (0,2,4)],F)
def st(a,b,x): t=np.clip((x-a)/(b-a),0,1); return (t*t*(3-2*t)).astype(F)
def mix(a,b,t): t=np.asarray(t,F)[...,None]; return a+(b-a)*t
_r=np.random.default_rng(7).random(65536).astype(F)
def rnd(i,s=0): return _r[(np.asarray(i,np.int64)*7919+s*104729)&65535]
def n1(x,s=0): i=np.floor(x); f=x-i; f=f*f*(3-2*f); return rnd(i,s)*(1-f)+rnd(i+1,s)*f
def n2(x,y,s=0): j=np.floor(y); g=y-j; g=g*g*(3-2*g); return n1(x+j*37.7,s)*(1-g)+n1(x+(j+1)*37.7,s)*g
def spikes(s,w,amp,seed): i=np.floor(s/w); f=s/w-i; return amp*(.25+.75*rnd(i,seed))*(1-np.abs(2*f-1))**.8
# ---- raster: position, normal and part for every texel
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
for i,(g,n,_) in enumerate(names):
    if f'{i}_luv' in UV: raster(i)
nor/=np.maximum(np.linalg.norm(nor,axis=-1,keepdims=True),1e-6); cov=pid>=0; print('atlas filled',round(cov.mean()*100),'%')
# ---- ambient occlusion from the sculpted distance fields
G={n:np.load(B(f'sdf_{n}.npz')) for n in S.PARTS}; G={n:(z['G'],z['lo'],float(z['h'])) for n,z in G.items()}
def field(n,p):
    g,lo,h=G[n]; c=(p-lo)/h; ok=np.all((c>=0)&(c<=np.array(g.shape)-1),-1); d=np.full(len(p),.12,F)
    if ok.any(): d[ok]=map_coordinates(g,c[ok].T,order=1)
    return d
def world(p):
    d=np.minimum.reduce([field(n,p) for n in ('head','hair','hoodie','trousers')])
    for s in (1,-1):
        m=p*np.array([s,1,1],F); near=m[:,0]>-.02
        if near.any():
            q=m[near]; e=np.minimum.reduce([field('foot',q),field('sandal',q),field('hand',S.armspace(q,1))]); d[near]=np.minimum(d[near],e)
    return d
P=pos[cov]; NR=nor[cov]; ID=pid[cov]
def ao(k):
    p,n=P[k],NR[k]; a=np.ones(len(p),F)
    for h,w in ((.010,.30),(.026,.38),(.065,.42)): a*=1-w*np.clip((h-world(p+n*h))/h,0,1)
    return a
ch=np.array_split(np.arange(len(P)),64)
with ThreadPoolExecutor(8) as ex: AO=np.concatenate(list(ex.map(ao,ch)))
C=np.zeros((len(P),3),F); part=np.array([n for _,n,_ in names]); PN=part[ID]
SKIN,SKD,SKR=hx('FBAE76'),hx('CF7A4C'),hx('F78E63')
def shade(base,dark,k,a=.42,b=.95): return mix(dark,base,st(a,b,AO[k]))
# ---- head: skin, beard, moustache
k=np.flatnonzero(PN=='head'); p=P[k]; x,y,h=p[:,0],p[:,1],p[:,2]-CH; ax=np.abs(x); th=np.degrees(np.arctan2(ax,-y)); c=shade(SKIN,SKD,k,.35,.9); front=y<-.03
c=mix(c,SKR,.42*np.exp(-(((ax-.142)/.040)**2+((h-.165)/.034)**2))*front); c=mix(c,SKR,.30*np.exp(-((ax/.034)**2+((h-.182)/.030)**2))*(y<-.25)); ear=(ax>.212)&(y>-.05); c=mix(c,hx('E88F5F'),.75*ear*np.exp(-(((y-.004)/.030)**2+((h-.188)/.042)**2))*(ax>.236)); neck=(h<.03)&(y>-.16); c=mix(c,SKD,.55*neck)
hup=np.interp(th,[0,8,17,24,32,43,56,65,70,73,75.5],[.041,.043,.060,.068,.069,.079,.105,.135,.165,.24,.50]).astype(F); arc=np.radians(th)*.24+np.where(x<0,5.,0); edge=spikes(arc+.002*n1(h*160,5),.0088,.0125,1)*st(80,60,th)+spikes(arc+.004,.0051,.0085,2)*st(82,64,th); back=np.interp(h,[0,.02,.056,.1,.17,.45],[-.118,-.085,-.045,-.034,-.026,-.026]); dv=hup+edge*1.05-.004-h
bm=st(-.0012,.0016,dv)*st(.004,-.004,y-back)*(~ear); stub=st(-.018,.0,dv)*st(.004,-.004,y-back)*(~ear); streak=n2(arc*520,h*34,3)*.6+n2(arc*1100,h*60,4)*.4; c=mix(c,hx('A8683F'),stub*.30*(1-bm)); bc=mix(hx('5B4032'),hx('3A2822'),st(.0,.055,dv)); bc=bc*(.92+.16*streak)[:,None]*(.80+.2*AO[k])[:,None]; c=mix(c,bc,bm)
def curve(pts,rad,al):
    """soft hair-drawn line on both sides of the face"""
    Q=S.spline([(a,b,0) for a,b in pts],8)[:,:2]; T=np.linspace(0,1,len(Q)); r=np.interp(T,np.linspace(0,1,len(rad)),rad); a=np.interp(T,np.linspace(0,1,len(al)),al); best=np.full(len(x),9.,F); A=np.zeros(len(x),F); s=np.zeros(len(x),F)
    for i in range(len(Q)-1):
        e=Q[i+1]-Q[i]; t=np.clip(((ax-Q[i,0])*e[0]+(h-Q[i,1])*e[1])/(e@e),0,1); d=np.hypot(ax-Q[i,0]-t*e[0],h-Q[i,1]-t*e[1])/(r[i]+(r[i+1]-r[i])*t); m=d<best; best[m]=d[m]; A[m]=(a[i]+(a[i+1]-a[i])*t)[m]; s[m]=(i+t)[m]
    j=n2(s*9+np.where(x<0,90,0),best*2.2,6); return st(1.18,.62,best+(j-.5)*.75)*A*front*(y<-.15),j
m,j=curve([(.0045,.1395),(.028,.1440),(.054,.1425),(.074,.1340),(.0850,.1180),(.0880,.0950),(.0880,.0680)],[.0048,.0076,.0074,.0062,.0042,.0036,.0036],[.85,.92,.90,.80,.50,.42,.50]); c=mix(c,hx('5E4030')*(.82+.36*j)[:,None],m)
soul=st(1.1,.7,np.abs(ax/np.maximum(.0085*(1-np.clip((.0905-h)/.021,0,1)*.8),1e-3)))*st(.0925,.0885,h)*st(.0665,.0715,h)*front; c=mix(c,hx('6B4936'),soul*.85); C[k]=c
# ---- hair: flat painted strands that follow each lock
k=np.flatnonzero(PN=='hair'); p=P[k]; n=NR[k]; best=np.full(len(k),9.,F); T=np.zeros(len(k),F); A=np.zeros(len(k),F); LI=np.full(len(k),99)
for li,(pts,r) in enumerate(S.LOCKS):
    c=S.spline(pts,9); c[:,2]+=CH; t=np.linspace(0,1,len(c)); R=r*np.minimum(1,.6+1.3*t)*np.maximum(0,1-t**2.4)**.75+.0035; bb=np.flatnonzero(np.all((p>c.min(0)-r-.02)&(p<c.max(0)+r+.02),1)); q=p[bb]; out=c.mean(0)-[0,0,CH+.22]; out/=np.linalg.norm(out)
    for i in range(len(c)-1):
        e=c[i+1]-c[i]; u=np.clip((q-c[i])@e/(e@e),0,1); w=q-c[i]-u[:,None]*e; d=np.linalg.norm(w,axis=1)-(R[i]+(R[i+1]-R[i])*u); m=d<best[bb]; b=bb[m]; best[b]=d[m]; T[b]=((i+u)/(len(c)-1))[m]; ed=e/np.linalg.norm(e); side=np.cross(ed,out); side/=np.linalg.norm(side); up=np.cross(side,ed); A[b]=np.arctan2(w[m]@side,w[m]@up); LI[b]=li
on=best<.012; s1=np.where(on,n2(A*3.2+LI*11.3,T*1.6+LI,11),n2(np.arctan2(p[:,0],p[:,1])*16,p[:,2]*7,12)); s2=np.where(on,n2(A*8+LI*5,T*2.4,13),n2(np.arctan2(p[:,0],p[:,1])*42,p[:,2]*9,14)); lit=n[:,2]*.42+.46+(s1-.5)*.55+(s2-.5)*.22+np.where(on,.10,-.22)+.06*np.sin(T*3.1)*on
c=mix(hx('33262A'),hx('46343A')*0+hx('463437'),st(.40,.47,lit)); c=mix(c,hx('63494A'),st(.74,.82,lit)*.95); C[k]=c*(.62+.38*st(.35,.92,AO[k]))[:,None]
# ---- hoodie
FE=[(635,425),(645,443),(652,468),(658,495),(660,520),(651,526),(659,534),(657,556),(650,577),(640,592),(630,600),(629,619),(623,622),(617,618),(616,601),(604,590),(596,576),(592,568),(604,571),(593,556),(587,540),(585,522),(590,516),(601,523),(590,505),(593,482),(600,460),(612,440),(624,428)]
sc=16; im=Image.new('L',(100*sc,220*sc)); ImageDraw.Draw(im).polygon([((a-572)*sc,(b-412)*sc) for a,b in FE],fill=255); fm=np.asarray(im.resize((800,1760),Image.LANCZOS),F)/255
k=np.flatnonzero(PN=='hoodie'); p=P[k]; x,y,z=p.T; n=NR[k]; base,dk=hx('83B8C5'),hx('4F8795'); pit=st(.09,.15,np.abs(x))*st(.44,.38,np.abs(x))*st(.68,.76,z)*st(1.20,1.13,z); AO[k]=np.maximum(AO[k],.92*pit)   # sleeves lift when he waves: no baked shadow under the arms
c=shade(base,dk,k,.30,.92); c=mix(c,hx('9CCBD6'),.35*st(.35,.95,n[:,2])*st(.75,1,AO[k])); c=mix(c,hx('6FA6B5'),.40*st(-.05,-.75,n[:,2])); fr=y<-.05
c*=(1+.030*(n2(x*90,z*60,21)-.5)+.02*(n2(x*700,z*700,22)-.5))[:,None]; hem=np.abs(z-.6595)<.0035; tor=np.abs(x)<.40; c=mix(c,dk,.75*hem*tor); rib=(z<.656)&tor; c=mix(c,hx('6FA5B3'),.35*rib*st(.35,.75,.5+.5*np.sin(np.arctan2(x,-y)*150)))
q=S.armspace(np.stack([np.abs(x),y,z],1).astype(F),1); rr=np.hypot(q[:,1],q[:,2]); slv=(rr<.155)&(q[:,0]>.08); 
for e in (.203,.134): c=mix(c,dk,.55*slv*np.exp(-((q[:,0]-e)/.0045)**2))
c=mix(c,hx('3F7482'),.75*slv*(q[:,0]>.255)*(rr<.118)); d=S.poly2(x,z,S.POCKET); c=mix(c,dk,.80*fr*np.exp(-(d/.0032)**2)); c=mix(c,dk,.40*fr*np.exp(-((d+.017)/.0016)**2)*(np.sin((x*.8+z)*620)>-.35)); hoodin=st(.12,.20,y)*st(1.17,1.21,z)*st(1.30,1.25,z)*st(.185,.10,np.abs(x)); c=mix(c,dk,.45*hoodin)
for a,b,w in (((.205,1.05),(.150,.935),.010),((.226,1.00),(.200,.90),.008)):   # soft painted folds by the armpits
    a,b=np.array(a),np.array(b); e=b-a; t=np.clip(((np.abs(x)-a[0])*e[0]+(z-a[1])*e[1])/(e@e),0,1); d=np.hypot(np.abs(x)-a[0]-t*e[0],z-a[1]-t*e[1]); c=mix(c,dk,.16*(1-t)*st(w,w*.2,d)*(y<-.08))
u=((620+x/1.619e-3)-572)*8; vv=((1130-z/1.619e-3)-412)*8; ok=(u>1)&(u<798)&(vv>1)&(vv<1758)&fr; a=np.zeros(len(k),F); a[ok]=map_coordinates(fm,[vv[ok],u[ok]],order=1); px,py=620+x/1.619e-3,1130-z/1.619e-3; ra=623.5+(py-425)*-.012+7*np.clip((470-py)/45,0,1); barb=.5+.5*np.sin((py+np.abs(px-ra)*1.15)*.95); fc=mix(hx('FFF6EC'),hx('F0DFD3'),.40*st(.72,1,barb)+.70*st(1.3,.4,np.abs(px-ra))); C[k]=mix(c,fc*(.8+.2*AO[k])[:,None],a)
# ---- trousers
k=np.flatnonzero(PN=='trousers'); x,y,z=P[k].T; base,dk=hx('7A6A67'),hx('4C3F40'); c=shade(base,dk,k,.35,.95); c=mix(c,hx('8B7B77'),.30*np.exp(-(((np.abs(x)-.17)/.09)**2+((z-.41)/.09)**2))*(y<0)); fly=(y<-.1)*(np.abs(x+.0)<.0022)*(z>.47); c=mix(c,dk,.6*fly); fly2=(y<-.1)*np.exp(-((np.hypot(x-.012,(z-.50)*1.0)-.030)/.0022)**2)*(z<.53)*(x>-.005)*(z<.50); c=mix(c,dk,.5*fly2); c=mix(c,dk,.55*np.exp(-((z-.196)/.0045)**2)); c=mix(c,dk,.22*(z<.19)*st(.3,.8,.5+.5*np.sin(np.arctan2(np.abs(x)-.157,-y)*46))); C[k]=c*(1+.05*(n2(x*120,z*120,31)-.5))[:,None]
# ---- hands, feet
for s,L in ((1,'L'),(-1,'R')):
    k=np.flatnonzero(PN=='hand'+L); q=S.armspace(P[k],s); hh=q-np.array([S.WR,0,0],F); nz=NR[k][:,0]*s*np.sin(np.radians(S.ARM))+NR[k][:,2]*np.cos(np.radians(S.ARM)); c=shade(SKIN,SKD,k,.30,.90); palm=st(-.15,-.6,nz)*st(-.01,.03,hh[:,0]); c=mix(c,hx('F59E6C'),.50*palm); c=mix(c,SKD*.62,.62*S.HA.between(hh.astype(float),NR[k][:,1]))
    l=np.hypot(hh[:,0]-.020,hh[:,1]+.066)-.048; c=mix(c,SKD,.50*palm*np.exp(-(l/.0020)**2)*(hh[:,1]>-.050)*(hh[:,0]<.066)); l2=hh[:,0]-.074-.012*np.sin(hh[:,1]*24+.4); c=mix(c,SKD,.35*palm*np.exp(-(l2/.0019)**2)*(np.abs(hh[:,1]-.008)<.044))
    for f in S.FING:                                                        # creases inside the finger joints, warmer tips
        jt=S.HA.joints(f); rr=S.HA.radii(f)
        for a,b,e,r in ((jt[0],jt[1],jt[2],rr[1]),(jt[1],jt[2],jt[3],rr[2])): u=(e-a)/np.linalg.norm(e-a); t=(hh-b)@u; lat=np.linalg.norm(hh-b-t[:,None]*u,axis=1); c=mix(c,SKD,.30*(lat<r*1.25)*np.exp(-(t/.0018)**2)*st(-.2,-.6,nz))
        u=(jt[3]-jt[2])/np.linalg.norm(jt[3]-jt[2]); lat=(hh-jt[3])-((hh-jt[3])@u)[:,None]*u; c=mix(c,SKR,.26*(np.linalg.norm(lat,axis=1)<rr[3]*1.35)*st(-.018,.016,(hh-jt[3])@u))
    C[k]=c
    k=np.flatnonzero(PN=='foot'+L); q=S.footspace(P[k]*np.array([s,1,1],F)); c=shade(SKIN,SKD,k,.30,.90); C[k]=mix(c,SKR,.30*st(-.17,-.22,q[:,1]))
    k=np.flatnonzero(PN=='sandal'+L); q=S.footspace(P[k]*np.array([s,1,1],F)); z=q[:,2]; c=mix(hx('2B2224'),hx('453A3C'),st(.35,.9,AO[k])); c=mix(c,hx('564A4B'),.55*st(.5,.95,NR[k][:,2])*(z>.075)); c=mix(c,hx('2A2123'),.7*np.exp(-((z-.034)/.0022)**2)*(np.abs(NR[k][:,2])<.5)); C[k]=c
k=np.flatnonzero(PN=='band'); q=S.armspace(P[k],1); a=np.arctan2(q[:,1],-q[:,2]); c=mix(hx('8E2329'),hx('C4383D'),st(.35,.85,AO[k])); e=np.abs(q[:,0]-(S.WR-.036)); c=mix(c,hx('9A272C'),.8*np.exp(-((e-.018)/.0014)**2)); C[k]=mix(c,hx('5E161B'),.9*(np.hypot(e,(np.mod(a*.085+.0065,.013)-.0065))<.0028)*(np.abs(a)<.75))
k=np.flatnonzero(PN=='dial'); q=S.armspace(P[k],1); dx,dy=q[:,0]-(S.WR-.036),q[:,1]; r=np.hypot(dx,dy); a=np.arctan2(dy,dx); top=(NR[k]@np.array([np.sin(np.radians(S.ARM)),0,np.cos(np.radians(S.ARM))]))>.5; c=mix(hx('3B363F'),hx('57525E'),st(-.2,.8,NR[k][:,2])); c=np.where((top&(r<.0288))[:,None],mix(hx('1D1A24'),hx('33303F'),st(-.02,.03,dy-dx)),c); tick=top&(r>.0225)&(r<.0265)&(np.abs(np.mod(a+np.pi/12,np.pi/6)-np.pi/12)*r<.0009); hnd=top&(((np.abs(dy)<.0012)&(dx>-.002)&(dx<.018))|((np.abs(dx*.5+dy*.866)<.0015)&(dx*.866-dy*.5>-.012)&(dx*.866-dy*.5<.002))); C[k]=np.where((tick|hnd)[:,None],hx('F4EFE6'),c)
img=np.zeros((N,N,3),F); img[cov]=np.clip(C,0,1); idx=distance_transform_edt(~cov,return_distances=False,return_indices=True); img=img[idx[0],idx[1]]
# ---- mouth corner and flat swatches (image rows run upwards, like UV)
MU=(.004,.924,.300,.996); a0,b0,a1,b1=[int(t*N) for t in MU]; X,Y=np.meshgrid(np.linspace(-1,1,a1-a0),np.linspace(0,1,b1-b0)); m=np.broadcast_to(hx('8A2D34'),X.shape+(3,)).copy(); m=mix(m,hx('6A1F29'),st(.55,.95,Y)); tg=np.hypot(X/.66,(Y-.05)/.50); m=mix(m,hx('E5675F'),st(1.03,.96,tg)); m=mix(m,hx('F08A7C'),.6*st(.75,.25,np.hypot(X/.66,(Y-.20)/.30))); m=mix(m,hx('4A1C1E'),np.maximum(st(.86,.92,Y),st(.955,.985,np.abs(X)))); m=mix(m,hx('A9483C'),st(.055,.02,Y)); img[b0:b1,a0:a1]=m
img[int(.924*N):int(.996*N),int(.32*N):int(.36*N)]=hx('1B0F0E'); img[int(.924*N):int(.996*N),int(.37*N):int(.41*N)]=hx('3A2A29')
Image.fromarray((np.clip(img[::-1],0,1)*255+.5).astype(np.uint8)).save(os.path.join(H,'textures','Salem_Color.png'))
# ---- eyes: left half = his left eye, right half = his right eye
W2,H2=2048,1024; X,Y=np.meshgrid((np.arange(W2)+.5)/W2,(np.arange(H2)+.5)/H2); e=np.broadcast_to(hx('FFFDFB'),X.shape+(3,)).copy()
for cx,sd in ((.25,1),(.75,-1)):
    hm=(X<.5) if cx<.5 else (X>=.5); u=(X-cx)/.17; v=(Y-.5)/.35; u=u+sd*.27; iu,iv=u/.70,(v+.10)/.86; r=np.hypot(iu,iv); e=mix(e,hx('E9DCD8'),hm*.55*st(.35,1.1,v)); ir=mix(hx('2A130D'),hx('6E3219'),st(.15,-.85,iv)*st(.2,.8,r)); ir=mix(ir,hx('150907'),st(1.0,.9,np.hypot(iu/.62,(iv-.08)/.62))); ir=mix(ir,hx('150907'),st(.88,.97,r)); e=mix(e,ir,hm*st(1.012,.985,r)); e=mix(e,hx('FFFFFF'),hm*st(1.04,.96,np.hypot((u-sd*0-.10*-1+(-.10)+.05)/.27,(v-.42)/.225))); e=mix(e,hx('A0572F'),hm*.35*st(1.05,.55,np.hypot((u-.12)/.30,(v+.58)/.17)))
Image.fromarray((np.clip(e[::-1],0,1)*255+.5).astype(np.uint8)).resize((1024,512),Image.LANCZOS).save(os.path.join(H,'textures','Salem_Eyes.png')); print('painted')

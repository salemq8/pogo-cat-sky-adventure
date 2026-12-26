"""Omar, step 6: paints textures/Omar_Color.png and textures/Omar_Eyes.png. Every texel knows its 3D position, so there are no seams."""
import numpy as np, os, json
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates, distance_transform_edt
from concurrent.futures import ThreadPoolExecutor
import omar_shape as S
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
            q=m[near]; e=np.minimum(field('sneaker',q),field('hand',S.armspace(q,1))); d[near]=np.minimum(d[near],e)
    return d
P=pos[cov]; NR=nor[cov]; ID=pid[cov]
def ao(k):
    p,n=P[k],NR[k]; a=np.ones(len(p),F)
    for h,w in ((.010,.30),(.026,.38),(.065,.42)): a*=1-w*np.clip((h-world(p+n*h))/h,0,1)
    return a
ch=np.array_split(np.arange(len(P)),64)
with ThreadPoolExecutor(8) as ex: AO=np.concatenate(list(ex.map(ao,ch)))
C=np.zeros((len(P),3),F); part=np.array([n for _,n,_ in names]); PN=part[ID]
SKIN,SKD,SKR=hx('F5AA6D'),hx('C57A44'),hx('F0915C')
def shade(base,dark,k,a=.42,b=.95): return mix(dark,base,st(a,b,AO[k]))
# ---- head: skin, faded sides, beard, moustache
k=np.flatnonzero(PN=='head'); p=P[k]; x,y,h=p[:,0],p[:,1],p[:,2]-CH; ax=np.abs(x); th=np.degrees(np.arctan2(ax,-y)); c=shade(SKIN,SKD,k,.35,.9); front=y<-.03; sx=np.where(x<0,5.,0)
c=mix(c,SKR,.22*np.exp(-(((ax-.135)/.038)**2+((h-.165)/.030)**2))*front); c=mix(c,SKR,.34*np.exp(-((ax/.030)**2+((h-.190)/.024)**2))*(y<-.25)); ear=(ax>.200)&(np.hypot((y-.036)/.066,(h-.172)/.080)<1); er=np.hypot((y-.004)/.030,(h-.180)/.044); c=mix(c,hx('B0663A'),ear*(ax>.214)*(.80*np.exp(-((er-.78)/.26)**2)*st(-.045,.0,(h-.180)+(y-.004)*.8)+.45*np.exp(-(er/.55)**2))); neck=(h<.03)&(y>-.16); c=mix(c,hx('B4683C'),.60*neck)
for a in (.020,): e=np.hypot((ax-.105)/(.062),(h-.236)/(.053+a)); c=mix(c,hx('C47B47'),.55*front*np.exp(-((e-1)*.070/.0034)**2)*st(.262,.285,h)*st(.165,.13,ax)*st(.052,.075,ax))   # eyelid crease
strokes=lambda a,b,s:n2(a*430,b*40,s)*.55+n2(a*900,b*85,s+1)*.45
# fade: from skin at the ears to dark under the curls
zt=S.ZMIN(np.clip(y,-.4,.4)).astype(F); yf=np.interp(h,[.09,.16,.216,.291,.330,.356,.50],[-.052,-.050,-.054,-.060,-.090,-.112,-.112]).astype(F); lo=np.interp(y,[-.12,.0,.050,.075,.11,.20],[.135,.150,.150,.070,.040,.030]).astype(F)
sl=h+.55*np.clip(y+.05,-.1,.3); g=strokes(y*.75-h*.65,y*.65+h*.75,41); side=st(.0,.012,y-yf+.004*(g-.5)*2)*(~ear)*((ax>.05)|(y>.05))*(y>-.125); up=np.clip((h-lo)/(zt-.012-lo),0,1); al=side*np.where(y<.0,np.maximum(.55,up*1.25),st(-.05,.30,up)*(.45+.65*up)); al=np.clip(al,0,1)
fc=mix(hx('B07C58'),hx('7E5844'),st(.12,.62,up)); fc=mix(fc,hx('3A2723'),st(.60,.99,up)); fc=fc*(.80+.42*g)[:,None]; c=mix(c,fc,np.clip(al*(1.05+.5*(g-.5)),0,1))
c=mix(c,hx('2A1B19'),np.where(y<-.112,st(.416,.436,h),st(-.016,.012,h-zt))*(~ear))
# beard: short hairs growing out of a soft shadow
hup=np.interp(th,[0,10,16,27,37,50,60,66,71,75,79],[.050,.050,.052,.060,.067,.078,.091,.106,.135,.19,.50]).astype(F); arc=np.radians(th)*.24+sx; edge=spikes(arc+.0022*n1(h*150,5),.0086,.0170,1)*st(82,62,th)+spikes(arc+.004,.0049,.0110,2)*st(84,66,th); back=np.interp(h,[0,.02,.056,.1,.17,.45],[-.118,-.085,-.045,-.030,-.018,-.018]); dv=hup+edge-.006-h
in_=st(.004,-.004,y-back)*(~ear)*st(.215,.130,h); bm=st(-.0012,.0020,dv)*in_; stub=st(-.026,.002,dv)*in_; streak=n2(arc*520,h*34,3)*.6+n2(arc*1100,h*60,4)*.4; c=mix(c,hx('A9683E'),stub*.42*(1-bm)); bc=mix(hx('77503C'),hx('35241F'),st(.0,.046,dv)); bc=mix(bc,hx('8A5F47'),.45*st(.10,.16,h)); bc=bc*(.86+.28*streak)[:,None]*(.80+.2*AO[k])[:,None]; c=mix(c,bc,bm*(1-.30*st(.10,.19,h)))
def curve(pts,rad,al,ks=9):
    """soft hair-drawn line on both sides of the face"""
    Q=S.spline([(a,b,0) for a,b in pts],8)[:,:2]; T=np.linspace(0,1,len(Q)); r=np.interp(T,np.linspace(0,1,len(rad)),rad); a=np.interp(T,np.linspace(0,1,len(al)),al); best=np.full(len(x),9.,F); A=np.zeros(len(x),F); s=np.zeros(len(x),F)
    for i in range(len(Q)-1):
        e=Q[i+1]-Q[i]; t=np.clip(((ax-Q[i,0])*e[0]+(h-Q[i,1])*e[1])/(e@e),0,1); d=np.hypot(ax-Q[i,0]-t*e[0],h-Q[i,1]-t*e[1])/(r[i]+(r[i+1]-r[i])*t); m=d<best; best[m]=d[m]; A[m]=(a[i]+(a[i+1]-a[i])*t)[m]; s[m]=(i+t)[m]
    j=n2(s*ks+np.where(x<0,90,0),best*2.2,6); return st(1.15,.70,best+(j-.5)*.55)*A*front*(y<-.15),j
m,j=curve([(.0040,.1500),(.022,.1555),(.045,.1520),(.068,.1405)],[.0052,.0088,.0082,.0022],[.80,.92,.90,.70]); c=mix(c,hx('5E3F31')*(.84+.32*j)[:,None],m)
c=mix(c,hx('A4633A'),.60*np.exp(-((ax/.021)**2+((h-.0935)/.0052)**2)**1.5)*front); C[k]=c
# ---- hair: every curl gets a dark root, a warm body and a lighter crescent on top
k=np.flatnonzero(PN=='hair'); p=P[k]; n=NR[k]; best=np.full(len(k),9.,F); T=np.zeros(len(k),F); A=np.zeros(len(k),F); LI=np.full(len(k),99); HC=np.array(S.HC)+[0,0,CH]
for li,(pc,R) in enumerate(S.CURLS):
    c=pc+[0,0,CH]; bb=np.flatnonzero(np.all((p>c.min(0)-.05)&(p<c.max(0)+.05),1)); q=p[bb]; ctr=c.mean(0); out=ctr-HC; out/=np.linalg.norm(out)
    if not len(bb): continue
    for i in range(len(c)-1):
        e=c[i+1]-c[i]; u=np.clip((q-c[i])@e/(e@e),0,1); w=q-c[i]-u[:,None]*e; d=np.linalg.norm(w,axis=1)-(R[i]+(R[i+1]-R[i])*u); m=d<best[bb]; b=bb[m]; best[b]=d[m]; T[b]=((i+u)/(len(c)-1))[m]; ed_=e/np.linalg.norm(e); sd=np.cross(ed_,out); sd/=np.linalg.norm(sd)+1e-9; A[b]=np.arctan2(w[m]@sd,w[m]@np.cross(sd,ed_)); LI[b]=li
on=best<.012; rv=np.linalg.norm((p-HC)/np.array(S.HR),axis=1); s2=np.where(on,n2(A*5+LI*5,T*2.6,13),n2(np.arctan2(p[:,0],p[:,1])*42,p[:,2]*9,14)); on_=on.astype(F)
lit=n[:,2]*.40+.42+(rnd(LI,5)-.5)*.16+(s2-.5)*.11+np.where(on,.06,-.25)+.55*np.clip(rv-1.02,-.12,.16); c=mix(hx('2A1A18'),hx('432B26'),st(.34,.44,lit)); c=mix(c,hx('5C3C33'),st(.58,.66,lit)); c=mix(c,hx('83584A'),st(.80,.88,lit)*.90); c=mix(c,hx('24201F')*0+hx('231614'),.65*st(.98,.90,rv)); C[k]=c*(.55+.45*st(.30,.92,AO[k]))[:,None]
# ---- hoodie
k=np.flatnonzero(PN=='hoodie'); p=P[k]; x,y,z=p.T; n=NR[k]; ax=np.abs(x); base,dk=hx('E49D5E'),hx('B5703A'); pit=st(.09,.15,ax)*st(.44,.38,ax)*st(.72,.80,z)*st(1.20,1.13,z); AO[k]=np.maximum(AO[k],.92*pit)   # sleeves lift: no baked shadow under the arms
c=shade(base,dk,k,.30,.92); c=mix(c,hx('EFAE72'),.40*st(.35,.95,n[:,2])*st(.75,1,AO[k])); c=mix(c,hx('CB8347'),.42*st(-.05,-.75,n[:,2])); c*=(1+.030*(n2(x*90,z*60,21)-.5)+.02*(n2(x*700,z*700,22)-.5))[:,None]
tor=ax<.40; c=mix(c,hx('9A5C2E'),.70*tor*np.exp(-((z-.700)/.0028)**2)); rib=(z<.697)&tor; c=mix(c,hx('C67F45'),.38*rib*st(.35,.75,.5+.5*np.sin(np.arctan2(x,-y)*140)))
q=S.armspace(np.stack([ax,y,z],1).astype(F),1); rr=np.hypot(q[:,1],q[:,2]); slv=(rr<.150)&(q[:,0]>.06); c=mix(c,hx('9A5C2E'),.65*slv*np.exp(-((q[:,0]-.387)/.0032)**2)); c=mix(c,hx('C67F45'),.38*slv*(q[:,0]>.390)*st(.35,.75,.5+.5*np.sin(np.arctan2(q[:,1],q[:,2])*52))); c=mix(c,hx('7A4522'),.8*slv*(q[:,0]>.415)*(rr<.080))
onarm=S.sleeve(q)<S.TORSO(np.stack([ax,y,z],1).astype(F))-.002; ch=np.where(slv&onarm,S.chevron(q),1.); cc=mix(hx('2A2120'),hx('3D3230'),st(-.2,.8,n[:,2])*.7+.3*st(.4,.95,AO[k])); c=mix(c,cc,st(.0016,-.0016,ch)); hoodin=st(.12,.20,y)*st(1.17,1.21,z)*st(1.30,1.25,z)*st(.185,.10,ax); c=mix(c,dk,.45*hoodin)
for a,b,w in (((.205,1.05),(.140,.925),.010),((.216,1.00),(.190,.90),.008)):   # soft painted folds by the armpits
    a,b=np.array(a),np.array(b); e=b-a; t=np.clip(((ax-a[0])*e[0]+(z-a[1])*e[1])/(e@e),0,1); d=np.hypot(ax-a[0]-t*e[0],z-a[1]-t*e[1]); c=mix(c,dk,.22*(1-t)*st(w,w*.2,d))

# rolled hood: a shadow right under the rim and under the lower fold, a lighter top edge on both rolls
def roll(pts,rad):
    Q=S.spline(pts,6); r=np.interp(np.linspace(0,1,len(Q)),np.linspace(0,1,len(rad)) if len(rad)!=5 else [0,.2,.5,.8,1],rad); a=np.stack([ax,y,z],1); d=np.full(len(k),9.,F)
    for i in range(len(Q)-1): e=Q[i+1]-Q[i]; t=np.clip((a-Q[i])@e/(e@e),0,1); d=np.minimum(d,np.linalg.norm(a-Q[i]-t[:,None]*e,axis=1)-(r[i]+(r[i+1]-r[i])*t))
    return d
rim=roll(S.COLLAR,[.036,.043,.052,.055,.057]); dn=st(1.30,1.23,z)*(~slv); c=mix(c,hx('8F542A'),.85*np.exp(-((rim-.0085)/.0055)**2)*dn); c=mix(c,dk,.55*st(.050,.010,rim)*(rim>.0085)*dn); c=mix(c,hx('F2B57C'),.35*st(.004,-.002,rim)*st(.0,.7,n[:,2])); C[k]=c
# ---- joggers
k=np.flatnonzero(PN=='trousers'); x,y,z=P[k].T; ax=np.abs(x); base,dk=hx('43353A')*0+hx('423434'),hx('241B1C'); c=shade(base,dk,k,.35,.95); c=mix(c,hx('57474A'),.45*np.exp(-(((ax-.18)/.085)**2+((z-.43)/.075)**2))*(y<0)); fly=(y<-.1)*(ax<.0020)*(z>.49); c=mix(c,dk,.8*fly); c=mix(c,dk,.8*(y<-.1)*np.exp(-((np.hypot(x-.030,(z-.56))-.030)/.0022)**2)*(z<.56)*(x>.0)); c=mix(c,dk,.75*np.exp(-((z-.222)/.0040)**2)); c=mix(c,dk,.45*(z<.217)*st(.3,.8,.5+.5*np.sin(np.arctan2(ax-.170,-y)*46)))
pk=np.abs((ax-.245)+(z-.60)*.35)*(1.); c=mix(c,dk,.7*(z<.62)*(z>.505)*np.exp(-(pk/.0024)**2)*(y<-.02)); C[k]=c*(1+.05*(n2(x*120,z*120,31)-.5))[:,None]
# ---- hands, feet
for s,L in ((1,'L'),(-1,'R')):
    k=np.flatnonzero(PN=='hand'+L); q=S.armspace(P[k],s); hh=q-np.array([S.WR,0,0],F); nz=NR[k][:,0]*s*np.sin(np.radians(S.ARM))+NR[k][:,2]*np.cos(np.radians(S.ARM)); c=shade(SKIN,SKD,k,.30,.90); palm=st(-.15,-.6,nz)*st(-.01,.03,hh[:,0]); c=mix(c,hx('F59E6C'),.50*palm); c=mix(c,SKD*.62,.62*S.HA.between(hh.astype(float),NR[k][:,1]))
    l=np.hypot(hh[:,0]-.020,hh[:,1]+.066)-.048; c=mix(c,SKD,.50*palm*np.exp(-(l/.0020)**2)*(hh[:,1]>-.050)*(hh[:,0]<.066)); l2=hh[:,0]-.074-.012*np.sin(hh[:,1]*24+.4); c=mix(c,SKD,.35*palm*np.exp(-(l2/.0019)**2)*(np.abs(hh[:,1]-.008)<.044))
    for f in S.FING:                                                        # creases inside the finger joints, warmer tips
        jt=S.HA.joints(f); rr=S.HA.radii(f)
        for a,b,e,r in ((jt[0],jt[1],jt[2],rr[1]),(jt[1],jt[2],jt[3],rr[2])): u=(e-a)/np.linalg.norm(e-a); t=(hh-b)@u; lat=np.linalg.norm(hh-b-t[:,None]*u,axis=1); c=mix(c,SKD,.30*(lat<r*1.25)*np.exp(-(t/.0018)**2)*st(-.2,-.6,nz))
        u=(jt[3]-jt[2])/np.linalg.norm(jt[3]-jt[2]); lat=(hh-jt[3])-((hh-jt[3])@u)[:,None]*u; c=mix(c,SKR,.26*(np.linalg.norm(lat,axis=1)<rr[3]*1.35)*st(-.018,.016,(hh-jt[3])@u))
    C[k]=c
    k=np.flatnonzero(PN=='sneaker'+L); q=S.footspace(P[k]*np.array([s,1,1],F)); u,v,z=q.T; au=np.abs(u); nn=NR[k]; c=shade(hx('FFF3E0'),hx('D3B08E'),k,.25,.90); ln=lambda d,w=.0019:np.exp(-(d/w)**2); LN=hx('B08863'); up=z>.066; c=mix(c,hx('EBD5BB'),.55*st(.1,-.7,nn[:,2])*up)
    c=mix(c,LN,.95*ln(z-.0615,.0030)*(nn[:,2]<.75)); c=mix(c,hx('F3E2CB'),.8*(z<.058)); c=mix(c,LN,.55*ln(z-.034,.0014)*(z<.058)*(np.abs(nn[:,2])<.6)); c=mix(c,hx('8A6A50'),.85*st(-.5,-.8,nn[:,2])*(z<.02))
    c=mix(c,LN,.80*up*ln(v+.128-.9*np.maximum(0,au-.045)-.1*au)*(z<.150)); side=au>.050; c=mix(c,LN,.75*up*side*ln((z-.108)-.42*(v+.02)-.8*np.maximum(0,v-.05)**1.0*0)*(v>-.075)*(v<.115)); c=mix(c,LN,.75*up*side*ln(v-.112-.12*(z-.1))*(z>.066)*(z<.19)); c=mix(c,LN,.75*up*ln((v+.072)-(au-.055)*1.1,.0018)*(au>.045)*(z>.095)*(z<.165)); bars=np.maximum.reduce([ln(np.abs(v-y0-.10*au)-.0115,.0017)*(au<.064)+ln(au-.064,.0017)*(np.abs(v-y0-.0064)<.0115) for y0 in (-.142,-.106)]); c=mix(c,LN,.85*np.clip(bars,0,1)*(z>.10)*(nn[:,2]>.1)); hole=np.minimum.reduce([np.hypot(au-.046,v-y0) for y0 in (-.132,-.097)]); c=mix(c,hx('9C7350'),.9*st(.0062,.0046,hole)*(z>.9)); c=mix(c,hx('6B5040'),.8*(np.hypot(u/.075,(v-.052)/.082)<1)*(z>.12)*st(.45,.85,nn[:,2])*(z<.19)); C[k]=c
img=np.zeros((N,N,3),F); img[cov]=np.clip(C,0,1); idx=distance_transform_edt(~cov,return_distances=False,return_indices=True); img=img[idx[0],idx[1]]
# ---- mouth corner and flat swatches (image rows run upwards, like UV)
MU=(.004,.924,.300,.996); a0,b0,a1,b1=[int(t*N) for t in MU]; X,Y=np.meshgrid(np.linspace(-1,1,a1-a0),np.linspace(0,1,b1-b0)); m=np.broadcast_to(hx('8A2D34'),X.shape+(3,)).copy(); m=mix(m,hx('6A1F29'),st(.55,.95,Y)); tg=np.hypot(X/.66,(Y-.05)/.50); m=mix(m,hx('E5675F'),st(1.03,.96,tg)); m=mix(m,hx('F08A7C'),.6*st(.75,.25,np.hypot(X/.66,(Y-.20)/.30))); m=mix(m,hx('FFF8EE'),st(.655,.675,Y-.05*X*X)*st(.84,.90,np.abs(X)*-1+1.78)); m=mix(m,hx('4B2417'),np.maximum(st(.875,.905,Y),st(.955,.985,np.abs(X)))); m=mix(m,hx('8E4A2C'),st(.055,.02,Y)); img[b0:b1,a0:a1]=m
img[int(.924*N):int(.996*N),int(.32*N):int(.36*N)]=hx('1E1210'); img[int(.924*N):int(.996*N),int(.37*N):int(.41*N)]=hx('35231E')
Image.fromarray((np.clip(img[::-1],0,1)*255+.5).astype(np.uint8)).save(os.path.join(H,'textures','Omar_Color.png'))
# ---- eyes: left half = his left eye, right half = his right eye
W2,H2=2048,1024; X,Y=np.meshgrid((np.arange(W2)+.5)/W2,(np.arange(H2)+.5)/H2); e=np.broadcast_to(hx('FFFDFB'),X.shape+(3,)).copy()
for cx,sd in ((.25,1),(.75,-1)):
    hm=(X<.5) if cx<.5 else (X>=.5); u=(X-cx)/.17; v=(Y-.5)/.35; u=u+sd*.20; iu,iv=u/.66,(v-.03)/.90; r=np.hypot(iu,iv); e=mix(e,hx('E9DCD8'),hm*.55*st(.35,1.1,v)); ir=mix(hx('2B1711'),hx('86492B'),st(.05,-.75,iv)*st(.15,.7,r)); ir=mix(ir,hx('150907'),st(1.0,.9,np.hypot(iu/.62,(iv-.08)/.62))); ir=mix(ir,hx('150907'),st(.88,.97,r)); e=mix(e,ir,hm*st(1.012,.985,r)); e=mix(e,hx('FFFFFF'),hm*st(1.04,.96,np.hypot((u-sd*0-.10*-1+(-.10)+.05)/.27,(v-.42)/.225))); e=mix(e,hx('A0572F'),hm*.35*st(1.05,.55,np.hypot((u-.12)/.30,(v+.58)/.17)))
Image.fromarray((np.clip(e[::-1],0,1)*255+.5).astype(np.uint8)).resize((1024,512),Image.LANCZOS).save(os.path.join(H,'textures','Omar_Eyes.png')); print('painted')

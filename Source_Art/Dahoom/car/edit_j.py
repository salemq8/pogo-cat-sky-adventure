def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
# ------------------------------------------------------------------ the running light: a solid bar, as wide as in the front drawing and as deep as in the side drawing
m=open('car_more.py',encoding='utf8').read()
m=r(m,"def lamps(h=1.4):\n","""def blade(part,h=1.1):
    \"\"\"the white running light stands on the corner as a bar with a front and a side face: outline of the front drawing in x,z and of the side drawing in y,z\"\"\"
    f=lambda x,y,z:S.smax(pdist(DRLF,np.ravel(x),np.ravel(z)),pdist(DRLS,np.ravel(y),np.ravel(z)),2.4).reshape(np.shape(x)); g=lambda q:f(q[:,0],q[:,1],q[:,2])
    v,t=S.mesh(lambda x,y,z:f(*np.broadcast_arrays(x,y,z)),(150,-327,49),(170,-264,157),h); keep=S.solid0(*v.T)>-4.6; t=t[keep[t].any(1)]; u=np.unique(t); k=np.full(len(v),-1); k[u]=np.arange(len(u)); v,t=v[u],k[t]; n=np.stack([g(v+e)-g(v-e) for e in np.eye(3)*.7],1); n=unit(n)
    a=pline2(np.array([(155,51.),(153.4,55),(154.1,65),(155,82),(156,100),(156.8,118),(157.5,136.5),(159.5,143),(163.4,150.5),(164.5,152.5)]),v[:,0],v[:,2]); b=pline2(np.array([(-316.8,51.),(-316.8,54.2),(-315.2,75),(-313,90),(-311,100),(-309.3,111),(-305.2,124.5),(-302,131.5),(-297.8,136),(-290.8,141),(-280.8,146.2),(-268,153.5)]),v[:,1],v[:,2]); e=st(.5,1.35,np.minimum(a,b))[:,None]
    part.add(v,t,np.array(C(150,152,166))*(1-e)+np.array(C(255,255,255))*e,n=n,g=np.full(len(v),1.))
def pline2(P,a,b):
    d=np.full(a.shape,1e9)
    for (x0,y0),(x1,y1) in zip(P[:-1],P[1:]): ex,ey=x1-x0,y1-y0; t=np.clip(((a-x0)*ex+(b-y0)*ey)/(ex*ex+ey*ey+1e-12),0,1); d=np.minimum(d,np.hypot(a-x0-ex*t,b-y0-ey*t))
    return d
def lamps(h=1.4):
""")
m=r(m,"PL1=FV((582.5,241),(626,223.7),(621,255.5),(573,264.5))","PL1=FV((583.5,222),(630,202),(621,255.5),(573,264.5))")
m=r(m,"    for q in (PL1,PL2): raised(D,v,t,n,inside(f(q)),-1.9,-3.4,C(55,58,68),C(28,29,35))","    for q,k in ((PL1,2.3),(PL2,.8)): raised(D,v,t,n,inside(f(q),k),-1.9,-3.4,C(55,58,68),C(28,29,35))")
m=r(m,"raised(D,v,t,n,np.maximum(d-1.75,L+.3),-1.2,-3.4,C(128,128,138),C(52,51,56)); raised(A,v,t,n,d,-.1,-1.3,C(255,255,255),C(214,218,228),g=1.,bevel=.6)","blade(A)")
# cuts on the tyre: black, so that they only show in the views that see the tread
m=r(m,"((22.4,R+.10),(28.4,66.92),(31.8,65.75),(33.9,63.5))","((22.4,R+.10),(28.4,66.92),(31.2,65.95),(32.6,64.75))")
m=r(m,"W.add(V,T if fn@f>0 else T[:,::-1],C(14,12,11),n=np.tile(f,(8,1)))","W.add(V,T if fn@f>0 else T[:,::-1],C(11,9,8),n=np.tile(f,(8,1)))")
open('car_more.py','w',encoding='utf8',newline='').write(m)
# ------------------------------------------------------------------ mirror: the foot grows out of the housing, its lower edge rises to the outer end like in the front drawing
s=open('car_shape.py',encoding='utf8').read()
s=r(s,"    e=smax(smax(np.abs(z-(181.2+.02*(x-150)))-3.9,smax(-93.6+12*np.clip((x-150)/28,0,1)-y,y+46.,7.),4.),smax(x-172.,118.-x,6.),5.); return smin(f,e,2.)","    q=np.clip((x-146)/30,0,1); lo=177.4+8.6*q**1.6; hi=185.2+3.*q; e=smax(smax(np.maximum(lo-z,z-hi),smax(-93.6+13*np.clip((x-148)/28,0,1)-y,y+46.,7.),4.),smax(x-174.,118.-x,6.),5.); return smin(f,e,4.5)")
open('car_shape.py','w',encoding='utf8',newline='').write(s)
# ------------------------------------------------------------------ walls of the openings close on the centre line
p=open('car_parts.py',encoding='utf8').read()
p=r(p,"g=g-(g*nn).sum(1,keepdims=True)*nn; g=unit(g); q=p-g*lat*0;","mid=np.abs(p[:,0])<.02; nn=nn.copy(); nn[mid,0]=0; nn=unit(nn); g[mid,0]=0; g=g-(g*nn).sum(1,keepdims=True)*nn; g=unit(g); q=p-g*lat*0;")
p=r(p,"def nrm(v): n=unit(grad(S.solid0,v)); n[np.abs(v[:,0])<1e-3,0]=0; return unit(n)","def nrm(v): n=unit(grad(S.solid0,v)); n[np.abs(v[:,0])<.02,0]=0; return unit(n)")
open('car_parts.py','w',encoding='utf8',newline='').write(p)
c=open('car_build.py',encoding='utf8').read()
c=r(c,"""bd=np.zeros(len(v),bool); bd[u[c==1].ravel()]=True; bd&=v[:,0]>.05
""","""bd=np.zeros(len(v),bool); bd[u[c==1].ravel()]=True; mid=np.abs(v[:,0])<.02; q=u[c==1]; end=np.zeros(len(v),bool); end[q[mid[q[:,0]]&~mid[q[:,1]]][:,0]]=True; end[q[mid[q[:,1]]&~mid[q[:,0]]][:,1]]=True; bd&=~mid|end          # an opening that crosses the middle also counts its two points there
""")
c=r(c,"parts=[]; v,t=D['body_v'].astype(float),D['body_t'];","parts=[]; D={k:D[k].copy() for k in D.files}; [D[k].__setitem__((np.abs(D[k][:,0])<.02,0),0) for k in D if k[-2:]=='_v' and k[:4]!='lamp' and k[:3]!='fin']; v,t=D['body_v'].astype(float),D['body_t'];")
# the drawn centre line of the nose would become a double line
c=r(c,"rear=pick('rear',374+1.521*x,447.5-1.521*z); xf=x-st(150,177,x)*5*st(50,42,z);","rear=pick('rear',374+1.521*np.maximum(x,2.8),447.5-1.521*z); xf=np.maximum(x,2.8)-st(150,177,x)*5*st(50,42,z);")
c=r(c,"    out=corner_front(p,n,corner_rear(p,n,out)); a=np.zeros(len(p));","    out=wing_top(p,n,corner_front(p,n,corner_rear(p,n,out))); a=np.zeros(len(p));")
c=r(c,"('back',2.2),('side',1.9))","('back',2.2),('side',3.4))")
c=r(c,"def corner_front(p,n,out):\n","""# bonnet edge and wing: facets and lines read in the 315 drawing as 3D points (cast in pts.py), drawn once
BON=np.array([(60,-330),(156.5,-284),(153.8,-272),(152,-261),(149.4,-245.5),(148.1,-234),(147.1,-220.6),(146.4,-200),(146.1,-180),(145.4,-166.8),(144,-154.3),(142.2,-143.5),(139.9,-136),(136.6,-130),(131.4,-122.6),(125.2,-115),(118,-104),(60,-100)],float)
RU=pc([(-292,114.7),(-253,114.5),(-215,113.6),(-172,112.6),(-138,116),(-117,126.1)]); RL=pc([(-292,117.6),(-265,122.8),(-235,126.5),(-204,130.4),(-172,134.2),(-134,138.3),(-110,140)]); WE=pc([(-262,152.6),(-244.4,155.9),(-223.5,158.4),(-204.8,160.1),(-178.7,161.8),(-157.4,163.2),(-128,164.4),(-98.8,165.8)]); WT=pc([(-175,170.2),(-159,171.),(-127.5,172.5),(-111,173.7),(-96,174.6)])
SLV=np.array([(127.,-113.6),(140.4,-131.),(142.,-116),(140.6,-103),(130.6,-97)],float)
def wing_top(p,n,out):
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; q=(y>-292)&(y<-94)&(x>98)&(z>147)
    if not q.any(): return out
    X,Y,Z=x[q],y[q],z[q]; o=out[q]; g=lambda *k:np.array(k,float); mix=lambda c,d,w:c*(1-w[:,None])+d*w[:,None]; aa=lambda s:np.clip(.5-s/1.1,0,1); b=pdist(BON,X,Y); inn=aa(b)
    # on the bonnet: light ridge with a sharp outer edge, then the dark band as far as the shut line
    k=st(-232,-196,Y); ridge=aa(RU(Y)-X)*st(RU(Y)-1.,RU(Y)+3.5,X); lo=aa(X-RL(Y)); c=mix(o,g(66.,62.,59.),ridge); c=mix(np.tile(g(48.,44.5,43.),(len(X),1)),c,lo); onb=mix(o,c,k*st(RU(Y)-2,RU(Y)+2,X))
    # on the wing: light facet above WE, plain below
    e,f=WE(Y),st(-256,-206,Y); light=g(58.,54.,51.)+(g(79.,74.,71.)-g(58.,54.,51.))*f[:,None]; w=aa((e-Z)/1.2); low=mix(np.tile(g(57.5,53.5,51.),(len(X),1)),o,st(e-5,e-11,Z)); off=mix(low,light,w)
    cow=aa(WT(Y)-Z)*st(-160,-152,Y); off=mix(off,g(47.,44.,42.),cow); off=mix(off,g(78.,73.,70.),aa(pdist(SLV,X,Y))*(Z>174)); W=st(-272,-256,Y)*st(148.5,152.,Z)*st(142.,146.,X+(Y>-150)*40)*st(-95.5,-98.5,Y+0*Z); off=mix(o,off,W)
    r=mix(off,onb,inn); ln=np.clip((.95-np.abs(b))/.55+.5,0,1)*(Z>150)*st(-286,-281,Y)*(X>120); r=mix(r,INK,ln); d=pline(np.array([(-98.5,163.5),(-99.6,169.5),(-104.5,172.),(-111.1,173.7)]),Y,Z); r=mix(r,INK,np.clip((1.-d)/.55+.5,0,1)*(X>143)*(Z>164)); out=out.copy(); out[q]=r; return out
def corner_front(p,n,out):
""")
open('car_build.py','w',encoding='utf8',newline='').write(c); print('ok')

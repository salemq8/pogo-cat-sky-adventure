"""Dahoom's own hands, three fingers and a thumb as in the drawings.
fist(h): the small closed hand of the turnaround and of Details/Offer.png; open_(h): the flat hand of Rig/T_Front.png.
Hand frame (metres, his left hand): wrist at the origin, x along the forearm to the fingers, y to the last finger (thumb at -y), z out of the back of the hand."""
import numpy as np
F=np.float32
V=lambda *a:np.array(a,F); st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(P,c,r): q=P-V(*c); r=V(*r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
def cone(P,a,b,r1,r2): a=V(*a); b=V(*b); d=b-a; t=np.clip((P-a)@d/(d@d),0,1); return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(r1+(r2-r1)*t)
def sup(P,c,r,p): q=np.abs(P-V(*c)); r=V(*r); f=((q/r)**p).sum(-1)**(1/p); l=np.linalg.norm(q,axis=-1); return l*(1-1/np.maximum(f,1e-4))
FY=(-.0555,.0000,.0530); FR=(.0295,.0292,.0268); FXO=(.000,.0040,-.0085)                        # index, middle, last finger: place across the hand, thickness, how far they reach
PATH=[(.050,.0325),(.0850,.0300),(.1115,.0090),(.1165,-.0165),(.1055,-.0345),(.0960,-.0370)]        # one curled finger seen from the thumb side: knuckle ... tip (x,z)
TH=[(.002,-.028,-.024),(.050,-.0530,-.0355),(.0935,-.0625,-.0400)]; TR=(.0350,.0285,.0245)
def digits(h):
    out=[]
    for y,r,o in zip(FY,FR,FXO):
        p=[(x+o*st(.03,.10,x),y*(1-.10*st(.06,.13,x)),z) for x,z in PATH]; d=cone(h,p[0],p[1],r,r)
        for a,b in zip(p[1:],p[2:]): d=smin(d,cone(h,a,b,r,r),.004)
        out.append(d)
    return out
def thumb(h): return smin(cone(h,TH[0],TH[1],TR[0],TR[1]),cone(h,TH[1],TH[2],TR[1],TR[2]),.006)
def palm(h):
    d=sup(h,(.034,.002,.002),(.064,.0790,.0575),2.5); w=h*V(1,.80,1); d=smin(d,cone(w,(-.10,0,0),(.0,0,0),.0560,.0565),.020); return smin(d,ell(h,(.060,.050,-.030),(.040,.030,.028)),.020)
def fist(h,parts=False):
    h=np.asarray(h,F); f=digits(h); t=thumb(h); p=palm(h); z,x,y=h[...,2],h[...,0],h[...,1]
    k=.0050+.0175*st(-.018,.026,z)*(1-.5*st(.085,.115,x))+.010*st(.030,.075,y); d=f[0]; kf=.0050+.0110*st(.000,.050,z)*(1-st(.070,.112,x)); d=smin(smin(f[0],f[1],kf),f[2],kf); d=smin(d,p,k); kt=.0035+.0245*(1-st(.024,.070,x)); d=smin(d,t,kt)
    d=np.maximum(d,-.070-x); return (d,f,t,p) if parts else d
STEM=np.array([.0885,-.0600,-.0165])                                            # where the stem of the flower leaves the fist (it runs along -y)
# ---------------------------------------------------------------- the open hand
OF=(('index',(.0900,-.0480,.000),(.2130,-.0590,-.004),.0245,.0205),('middle',(.0960,-.0010,.002),(.2300,.0000,-.004),.0250,.0210),('ring',(.0880,.0455,.000),(.2040,.0560,-.004),.0238,.0200)); OT=[(.016,-.034,-.012),(.062,-.082,-.020),(.112,-.104,-.022)]; OTR=(.0340,.0265,.0225); NAMES=('index','middle','ring')
def joints(n):
    if n=='thumb': a,b,c=(np.array(p,float) for p in OT); return [a,b,(b+c)/2,c]
    for m,a,b,_,_ in OF:
        if m==n: a,b=np.array(a,float),np.array(b,float); return [a,a+(b-a)*.42,a+(b-a)*.74,b]
def open_(h):
    h=np.asarray(h,F); d=sup(h,(.046,-.002,.000),(.066,.0700,.0310),2.5); w=h*V(1,.80,1); d=smin(d,cone(w,(-.10,0,0),(.0,0,0),.0560,.0520),.034); d=smin(d,ell(h,(.044,-.036,-.014),(.046,.034,.026)),.016)
    for _,a,b,r1,r2 in OF: d=smin(d,cone(h,a,b,r1,r2),.0065)
    d=smin(d,smin(cone(h,OT[0],OT[1],OTR[0],OTR[1]),cone(h,OT[1],OT[2],OTR[1],OTR[2]),.010),.016); return np.maximum(d,-.070-h[...,0])
def owner(h):
    D=[]
    for n in NAMES+('thumb',): p=joints(n); D.append(np.min([np.linalg.norm(h-a-np.clip((h-a)@(b-a)/((b-a)@(b-a)),0,1)[:,None]*(b-a),axis=1) for a,b in zip(p,p[1:])],0))
    D=np.array(D); return D.argmin(0),D.min(0)
def weights(h):
    """open hand: (n,13) palm, then three links for index, middle, ring, thumb"""
    h=np.asarray(h,float); own,_=owner(h); out=np.zeros((len(h),13)); out[:,0]=1
    for i,n in enumerate(NAMES+('thumb',)):
        p=joints(n); u=(p[3]-p[0])/np.linalg.norm(p[3]-p[0]); on=(own==i)*1.0; s=[(h-p[k])@u for k in range(3)]; k0=st(-.016,.018,s[0]) if n!='thumb' else st(.0,.040,s[0]); k1=st(-.015,.015,s[1]); k2=st(-.012,.012,s[2]); a,b,c=on*k0*(1-k1),on*k0*k1*(1-k2),on*k0*k1*k2; out[:,1+3*i]=a; out[:,2+3*i]=b; out[:,3+3*i]=c; out[:,0]-=a+b+c
    return out
# ---------------------------------------------------------------- paint: read off the drawn fists
def hx(s): return np.array([int(s[i:i+2],16)/255 for i in (0,2,4)])
mix=lambda a,b,t:a+(b-a)*np.clip(t,0,1)[...,None]
SKIN,LITE,SHADE,DEEP,LINE='CB7A46','D4844E','AE5D2D','96491F','571F0A'
def _line(px,py,pts,w,soft=.0009):
    """tapered stroke: pts (x,y), w half widths (metres)"""
    pts=np.array(pts,float); c=[]; n=len(pts)
    q=np.concatenate([2*pts[:1]-pts[1:2],pts,2*pts[-1:]-pts[-2:-1]]); u=[]
    for i in range(n-1):
        for t in np.linspace(0,1,9)[:-1 if i<n-2 else None]: a,b,cc,d=q[i],q[i+1],q[i+2],q[i+3]; c.append(.5*((2*b)+(cc-a)*t+(2*a-5*b+4*cc-d)*t*t+(3*b-a-3*cc+d)*t**3)); u.append(i+t)
    c=np.array(c); w=np.interp(u,np.arange(n),w); d=np.full(np.shape(px),9.)
    for a,b,ra,rb in zip(c,c[1:],w,w[1:]): e=b-a; t=np.clip(((px-a[0])*e[0]+(py-a[1])*e[1])/max(e@e,1e-12),0,1); d=np.minimum(d,np.hypot(px-a[0]-t*e[0],py-a[1]-t*e[1])-(ra+(rb-ra)*t))
    return st(soft,-soft,d)
def _edges(h,n):
    """distance along the skin (metres) to the seams: index/middle, middle/last, fingers/palm, thumb/rest"""
    def g(q): _,f,t,p=fist(q,True); m=np.minimum(np.minimum(f[0],f[1]),f[2]); return np.stack([f[0]-f[1],f[1]-f[2],m-p,np.minimum(m,p)-t],-1).astype(float)
    e=.0012; G=np.stack([(g(h+np.eye(3)[i]*e)-g(h-np.eye(3)[i]*e))/(2*e) for i in range(3)],-1); G-=(G*n[:,None]).sum(-1,keepdims=True)*n[:,None]; v=g(h); return np.abs(v)/np.maximum(np.linalg.norm(G,axis=-1),.35),v
def paint(h,n,closed=True):
    """colour of the hand at rest points h with normals n (hand frame)"""
    h=np.asarray(h,float); n=np.asarray(n,float); x,y,z=h.T; nx,ny,nz=n.T; C=np.broadcast_to(hx(SKIN),h.shape).copy(); C=mix(C,hx(LITE),st(.15,.95,nz)*.40)
    if not closed:
        C=mix(C,hx(SHADE),st(-.1,-.85,nz)*.50); own,d=owner(h); side=np.abs(ny)*(own<3)*st(.085,.115,x); C=mix(C,hx(DEEP),st(.55,.95,side)*.75); C=mix(C,hx(SHADE),st(.012,-.004,x)*.8); return np.clip(C,0,1)
    D,v=_edges(h,n); _,f,t,p=fist(h,True); f=np.array(f); on=lambda a,b:(np.maximum(a,b)<.010); so=.0010
    C=mix(C,hx(SHADE),st(.098,.140,x)*st(-.15,.70,nx)*st(-.030,.000,z)*.62)                          # underside of the knuckles
    C=mix(C,hx(SHADE),st(.35,.95,-nz)*st(-.02,-.05,z)*st(.090,.060,x)*.45); C=mix(C,hx(SHADE),st(.022,.004,x)*.80)     # palm; shade of the cuff
    L=np.full(len(h),9.); out=z>-.012
    w=np.where(out,.0030*st(.092,.128,x),.0024); L=np.minimum(L,np.where((f[0]<.010)&(f[1]<.010)&(v[:,3]<0)&(x>.070)&(w>1e-5),D[:,0]-w,9))
    w=np.where(out,.0028*st(.108,.136,x),.0024); L=np.minimum(L,np.where((f[1]<.010)&(f[2]<.010)&(v[:,3]<0)&(x>.070)&(w>1e-5),D[:,1]-w,9))
    w=.0024*st(-.022,-.034,z)*st(.064,.072,x)*st(.060,.045,y); L=np.minimum(L,np.where((np.abs(v[:,2])<.010)&(v[:,3]<0)&(w>1e-5),D[:,2]-w,9))
    w=.0034*st(.040,.078,x); L=np.minimum(L,np.where(w>1e-5,D[:,3]-w,9))
    C=mix(C,hx(SHADE),st(.014,.002,D[:,3])*st(.050,.080,x)*(v[:,3]<0)*.70)                       # the thumb throws a little shade
    s_=np.where((ny>.12)&(y>.040),1.,0.); hook=_line(x,z,[(.034,-.036),(.057,-.0385),(.079,-.034),(.091,-.0205),(.100,-.005)],[.0004,.0034,.0036,.0022,.0004],so)*s_; tail=_line(x,z,[(.071,-.037),(.083,-.049),(.096,-.066)],[.0026,.0016,.0012],so)*s_        # the last finger seen from behind
    C=mix(C,hx(SHADE),s_*st(-.030,-.042,z)*st(.086,.070,x)*.75); C=mix(C,hx(SHADE),s_*st(-.046,-.058,z)*st(.090,.100,x)*.6)
    ln=np.maximum(np.maximum(hook,tail),st(so,-so,L)); C=mix(C,hx(DEEP),np.maximum(st(.0042,-.001,L)*.55,ln*.8)); C=mix(C,hx(LINE),st(.25,.95,ln)*.92); return np.clip(C,0,1)

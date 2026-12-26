"""The hand shared by Salem, Omar and Dhari: shape (distance field), joints and skin weights.
Hand frame: wrist at the origin, x along the forearm towards the fingers, y to the little finger (thumb at -y), z out of the back of the hand."""
import numpy as np
F=np.float32
def V(*a): return np.array(a,F)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(P,c,r):
    q=P-V(*c); r=V(*r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
def cone(P,a,b,r1,r2,flat=1.0):
    a=V(*a); b=V(*b); d=b-a; t=np.clip((P-a)@d/(d@d),0,1); q=P-a-t[...,None]*d
    if flat!=1: q=q*V(1,1,1/flat)
    return (np.linalg.norm(q,axis=-1)-(r1+(r2-r1)*t))*(min(1,flat))
def sup(P,c,r,p):
    q=np.abs(P-V(*c)); r=V(*r); f=((q/r)**p).sum(-1)**(1/p); l=np.linalg.norm(q,axis=-1); return l*(1-1/np.maximum(f,1e-4))
NAMES=('index','middle','ring','pinky')
# knuckle (centre of the joint), heading in the palm plane (deg), lengths of the three links, radius at the knuckle and at the tip
FING={'index':((.092,-.0525,.004),-7.0,(.047,.035,.025),.0222,.0195),'middle':((.099,-.0170,.007),-1.5,(.052,.039,.026),.0228,.0200),'ring':((.095,.0195,.006),5.0,(.048,.035,.025),.0220,.0192),'pinky':((.083,.0535,.002),12.5,(.038,.027,.022),.0200,.0175)}
REST=(9.0,13.0,10.0)                                                        # a relaxed hand: every joint is already a little bent
THUMB=[(.018,-.034,-.010),(.055,-.077,-.016),(.091,-.099,-.018),(.119,-.108,-.018)]; TR=(.0345,.0300,.0272,.0250)
def joints(n):
    """knuckle, middle joint, last joint, centre of the tip"""
    if n=='thumb': return [np.array(p,float) for p in THUMB]
    b,a,l,_,_=FING[n]; a=np.radians(a); p=np.array(b,float); out=[p]; k=0
    for L,r in zip(l,REST): k+=np.radians(r); p=p+L*np.array([np.cos(k)*np.cos(a),np.cos(k)*np.sin(a),-np.sin(k)]); out.append(p)
    return out
def radii(n): return TR if n=='thumb' else tuple(np.linspace(FING[n][3],FING[n][4],4))
def finger(h,n):
    p=joints(n); r=radii(n); d=cone(h,p[0],p[1],r[0],r[1]); 
    for i in (1,2): d=smin(d,cone(h,p[i],p[i+1],r[i],r[i+1]),.004)
    if n!='thumb':                                                          # a soft pad under every link, a hint of a joint on top
        for i,k in ((0,.0035),(1,.0030),(2,.0030)): m=(p[i]+p[i+1])/2; d=smin(d,ell(h,m-[0,0,r[i]*.30],(np.linalg.norm(p[i+1]-p[i])*.50,r[i]*.95,r[i]*.86)),.008)
    return d
def shape(h,fore,wrist=.0560):
    """fore(h) = the forearm, already in this frame."""
    d=sup(h,(.047,.0005,-.001),(.058,.0690,.0350),2.6)
    d=smin(d,ell(h,(.076,.000,.006),(.036,.064,.0305)),.018)                  # knuckle row, slightly domed
    d=smin(d,ell(h,(.040,.040,-.012),(.046,.030,.029)),.018)                 # heel under the little finger
    d=smin(d,ell(h,(.040,-.040,-.014),(.046,.034,.031)),.018)                # ball of the thumb
    d=smin(d,fore(h),.034)
    f=[finger(h,n) for n in NAMES]
    for x in f: d=smin(d,x,.0060)
    t=finger(h,'thumb'); d=smin(d,t,.018)
    web=cone(h,(.050,-.045,-.004),(.066,-.070,-.010),.020,.013); d=smin(d,web,.016)      # skin between thumb and index
    return smax(d,-ell(h,(.062,.004,-.049),(.042,.038,.0145)),.030)          # hollow of the palm
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def weights(h):
    """(n,16): hand, then index1..3, middle1..3, ring1..3, pinky1..3, thumb1..3. Sums to one."""
    out=np.zeros((len(h),16)); NM=NAMES+('thumb',); best=np.full(len(h),9.); pick=np.full(len(h),-1)
    for i,n in enumerate(NM):
        p=joints(n); r=radii(n); d=np.full(len(h),9.)
        for a,b,ra in zip(p,p[1:],r): t=np.clip((h-a)@(b-a)/((b-a)@(b-a)),0,1); d=np.minimum(d,np.linalg.norm(h-a-t[:,None]*(b-a),axis=1)-ra)
        m=d<best; best[m]=d[m]; pick[m]=i
    out[:,0]=1
    for i,n in enumerate(NM):
        p=joints(n); r=radii(n); m=pick==i; u=[(b-a)/np.linalg.norm(b-a) for a,b in zip(p,p[1:])]; s=[(h-p[0])@u[0],(h-p[1])@((u[0]+u[1])/np.linalg.norm(u[0]+u[1])),(h-p[2])@((u[1]+u[2])/np.linalg.norm(u[1]+u[2]))]
        k0=st(-.018,.020,s[0]) if n!='thumb' else st(-.004,.040,s[0]); k1=st(-r[1]*.62,r[1]*.62,s[1]); k2=st(-r[2]*.58,r[2]*.58,s[2]); on=m*1.0
        a=on*k0*(1-k1); b=on*k0*k1*(1-k2); c=on*k0*k1*k2; out[:,1+3*i]=a; out[:,2+3*i]=b; out[:,3+3*i]=c; out[:,0]-=a+b+c
    return out
def bones(): return [n+str(k) for n in NAMES+('thumb',) for k in (1,2,3)]
def between(h,ny):
    """0..1 on the sides of the fingers that face another finger: painted darker, so a closed hand still shows four fingers"""
    names=[n for n in FING if n!='thumb']; D=[]
    for n in names:
        p=joints(n); b=np.full(len(h),9.)
        for i in range(3):
            a,e=p[i],p[i+1]; t=np.clip(((h-a)@(e-a))/((e-a)@(e-a)),0,1); b=np.minimum(b,np.linalg.norm(h-a-t[:,None]*(e-a),axis=1))
        D.append(b)
    D=np.array(D); i=D.argmin(0); kx=np.array([joints(n)[0][0] for n in names]); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    has=np.where(ny>0,i<len(names)-1,i>0); return has*ss(.30,.88,np.abs(ny))*ss(.004,.026,h[:,0]-kx[i])*(D.min(0)<.03)

"""Dahoom, step 1b: the hair. Every lock is traced from one of the drawings (pixels of that picture) and laid on the head -> build/hair.npz
Views: F front (000), R his right side (090), L his left side (270), B back (180), T from above (Rig/Above.png).
A lock = (view, centre line in pixels, half widths in pixels along it, height of the crest above the head in metres, flatness[, options])."""
import numpy as np, os, sys
import dah_shape as D
from dah_shape import F, S, CH, sup, smin, smax, spline
HERE=os.path.dirname(os.path.abspath(__file__))
def form(P):
    """the finished hair form: grows from the hairline, full size behind it"""
    d0=D.skin(P); return smin(D.hairmass(P,d0,0.),D.SKULL(P)-.008,.050)
ball,roll=D.ball,D.roll
def fringe(P):
    """tight to the head at the parting on his left, a full overhang from the middle to his right"""
    g=np.clip((.145-P[...,0])/.175,0,1); g=g*g*(3-2*g); return form(P)*(1-g)+roll(P)*g
VIEWS=dict(F=(0,174.3,0),Q=(45,164.5,0),R=(90,166,0),U=(135,170,2),B=(180,174,-3.5),W=(225,168,-3),L=(270,163.5,-4.5),Z=(315,171,-4.5))                # angle, middle, how much lower the head is drawn
RA=np.radians(29); RC=np.array([0,.070,1.625]); RN=np.array([0,np.sin(RA),np.cos(RA)]); RU=np.array([0,np.cos(RA),-np.sin(RA)])                # the wreath: middle, axis, direction to the back; the picture from above looks along the axis
def ray(view,px,py):
    """-> origin and direction of the line of sight through a pixel"""
    px,py=np.asarray(px,float),np.asarray(py,float)
    if view=='T': return RC+np.outer((px-312.5)*.003015,[1,0,0])-np.outer((py-242)*.00310,RU)+RN*.60,-RN
    a,cx,dy=VIEWS[view]; a=np.radians(a); cam=np.array([-np.sin(a),-np.cos(a),0]); right=np.array([np.cos(a),-np.sin(a),0]); o=np.outer((px-cx)*S,right)+cam*.62; o[:,2]=(497.5+dy-py)*S; return o,-cam
def lay(view,px,py,lift,f0):
    """first point on the line of sight that is `lift` above the head, or the one that comes nearest"""
    o,d=ray(view,px,py); t=np.linspace(.0,.75,376); P=(o[:,None]+d*t[None,:,None]).astype(F); f=f0(P)-np.asarray(lift,float)[:,None]; hit=f<=0; i=np.where(hit.any(1),hit.argmax(1),f.argmin(1)); k=np.arange(len(o)); tt=t[i].copy(); j=np.maximum(i-1,0); a,b=f[k,j],f[k,i]; m=hit.any(1)&(i>0); tt[m]=(t[j]+(t[i]-t[j])*np.clip(a/np.maximum(a-b,1e-6),0,1))[m]; return o+d*tt[:,None]
def normal(P,f0):
    e=.014; g=np.stack([f0((P+np.eye(3)[i]*e).astype(F))-f0((P-np.eye(3)[i]*e).astype(F)) for i in range(3)],-1); return g/np.linalg.norm(g,axis=-1,keepdims=True)
LOCKS=[]
def L(view,pts,w,lift=.0,flat=.55,n=18,**k): LOCKS.append(dict(view=view,pts=pts,w=w,lift=lift,flat=flat,n=n,**k))
def M(pts,w,lift,flat=.55,n=18,**k):
    """a lock traced over several views: 'F205,75 R190,60 ...'; P x,y,z = a point in space"""
    LOCKS.append(dict(view='M',pts=[(p[0],*map(float,p[1:].split(','))) for p in pts.split()],w=w,lift=lift,flat=flat,n=n,**k))
BAND1=('F',[(197,66),(195,54),(183,47),(168,46),(154,48.5),(141,55),(128,62.5),(116,66.5),(106,68)],[4,5.4,5.8,5.8,6,6.4,6.4,6,3]); BAND2=('F',[(149,68),(141,73),(131,76),(120,75.5),(110,71)],[4,4.6,4.8,4.8,4])
def TRESS(pts,w,lift,flat,**k):
    """a loose curl of two strands side by side, the second one shorter; painted with the drawn strands of the fringe"""
    for side,slim,end,like in ((-.40,.68,1.,BAND1),(.46,.60,.86,BAND2)): M(pts,w,lift,flat,loose=1,seg=12,side=side,slim=slim,end=end,like=like,dim=.80,sink=(.0,0),**k)
# ---------------------------------------------------------------- crown: broad ribs that sweep out of the whorl on his right (drawn from behind in 180, 135, 225; spread over the chart T)
def C(pts,w,lift,**k): L('T',pts,w,lift*.80+.001,n=k.pop('n',24),deep=-.0165,sink=k.pop('sink',(.10,.16)),**k)
def K(pts,w,lift,**k): L('B',[(x,float(np.interp(y,[31,62,95],[24,51,91]))) for x,y in pts],w,lift*.85,n=k.pop('n',26),deep=-.0165,sink=k.pop('sink',(.08,.22)),fit=1,**k)
# (nothing here any more: the crown is one relief with the drawn bands, dah_crown.py)
# ---------------------------------------------------------------- fringe: rises at the parting over his left eye, rolls over to his right; ends in curls (front view, then 090)
M('F206,75 F215,65 F214,53 F204,44 F188,38 F170,36 F152,38 F136,45',[2,5,6,6,6,6,6,4],-.002,n=28,free='f',sink=(.10,.12))
M('F201,75 F207,65 F206,54 F197,46 F181,41 F163,40.5 F147,45 F133,53 F121,59 R200,49 R186,54 R172,60',[2,4.5,5.5,5.5,5.5,5.5,5.5,5.5,5.5,5.5,5.5,3],[-.004,.001,.004,.005,.006,.006,.006,.006,.006,.005,.003,.000],n=38,free='f',sink=(.08,.10))
M('F195,75 F199,64 F195,53.5 F183,47 F168,46 F154,48.5 F141,55 F128,62.5 F116,66.5 R192,61 R178,64 R164,69',[2,5,6,6.3,6.3,6.6,7,7,6.5,7,6,3],[-.002,.006,.011,.013,.014,.015,.016,.016,.016,.015,.011,.004],n=42,free='f',sink=(.07,.10))
M('F189,76.5 F190,66 F182,58 F169,56.5 F157,60.5 F149.5,69.5 F148.5,79 F152,88.5',[2.5,6,7,7,7,7,6,1.6],[.000,.012,.021,.025,.027,.027,.025,.021],.62,n=34,free='f',sink=(.10,0),hang=.70)                      # the big C in front
M('F181,76.5 F178,69.5 F170,66.5 F162,69.5 F157,76',[1.5,3.5,4.4,4,1.6],[-.002,.006,.010,.012,.010],n=18,free='f',sink=(.12,.10))                                                    # dark hollow under it
M('F149,68 F141,73 F131,76 F120,75.5 F111,71 R192,72 R178,73 R165,77',[2,4.5,5,5,5,5,4.6,2],[.010,.018,.020,.020,.018,.016,.012,.006],n=30,free='f',sink=(.10,.10))
M('F149,76 F139,82.5 F128,86 F117,85.5 F109,81.5 R196,83.5 R181,84.5 R166,83.5 R153,88',[2.5,6,7.4,7.4,7.4,8.6,8.6,7.6,2],[.012,.020,.024,.024,.023,.022,.020,.017,.012],n=38,free='f',sink=(.08,.06))   # the lowest roll, round end behind the temple
L('F',[(152,81),(146,88),(138,93),(130,94.5),(123,92)],[2,3.0,2.8,2.0,.4],[.006,.014,.016,.017,.022],.75,n=16,loose=.35,free='f',sink=(.12,0))                                            # thin strand
L('F',[(183,70),(176,75),(172,83),(167,90),(159,94),(152,91),(150,87)],[2,3.2,3.2,3.0,2.6,1.5,.4],[-.004,.010,.014,.016,.017,.019,.024],.80,n=24,loose=1,free='f',sink=(.16,0))          # loop curl on the forehead
TRESS('P-.118,-.292,1.600 P-.172,-.292,1.592 P-.226,-.274,1.589 P-.262,-.245,1.596 P-.281,-.214,1.612 P-.289,-.199,1.633 P-.286,-.194,1.654',[5,9,10.5,9.4,6.8,3.6,.35],.0,.85,n=36,air=1,free='f')          # the lowest roll runs round the corner of the quiff and its end curls up (315, 135)
TRESS('P-.200,-.262,1.566 P-.242,-.245,1.561 P-.271,-.214,1.553 P-.281,-.181,1.543 P-.275,-.155,1.533 P-.258,-.142,1.527',[5,8.2,8.6,7.2,4.4,.4],.0,.85,n=28,air=1,free='f')          # the curl below it, its end turns down (315, 135)
M('F203,74 F210,67.5 F219,65.5 F228,68 F236,74.5 F242,82.5 F246,92',[2.4,6,7.4,7.6,7.4,6.6,3],[.000,.016,.027,.031,.028,.020,.006],n=34,free='f',sink=(.10,.14))          # the roll from the parting to his left temple: full from behind (225) and in profile (270)
# ---------------------------------------------------------------- tips on the crown and below the wreath, seen on the outlines of 090, 135, 225 and 270: they lie on the hair, only the end lifts off
# ---------------------------------------------------------------- his right side (090)
L('R',[(193,97),(180,98),(165,98.5),(150,101),(139,106),(131,116)],[1.5,4,6,7.6,7.6,2.4],[.002,.008,.012,.016,.019,.014],n=24,sink=(.08,.07))
L('R',[(151,79),(145,87),(138,95),(131,103),(128,111)],[3,5,5,4.5,2],[.004,.007,.009,.010,.008],n=18,sink=(.10,.12))
L('R',[(139,92),(127,95),(115,99.5),(109,106),(109,113),(113,120)],[2.5,4.5,5,5,4.5,1.5],[.004,.009,.013,.016,.016,.012],n=22,sink=(.10,.08))
L('R',[(135,97),(125,101),(118,107),(117,114),(121,120)],[2,4.5,5,4.5,1.5],[.006,.012,.017,.018,.012],n=20,sink=(.10,.08))
L('R',[(128,107),(125,117),(120,125.5),(111,132),(100,134),(92,129.5),(90,121.5)],[2,4.5,6.5,7.2,7,5,1.6],[.004,.011,.016,.018,.018,.016,.012],n=26,sink=(.07,.07))                     # the big hook
L('R',[(122,120),(111,122),(101,123.5),(92,127.5)],[2,3.6,3.6,1.5],.021,n=16,sink=(.12,.12))
L('R',[(147,115),(142,124),(134,131.5),(124,137.5),(112,141)],[2,5.5,7,6,2],[.002,.008,.011,.011,.007],n=22,sink=(.10,.10))
L('R',[(144,129),(137,138.5),(127,144),(115,147)],[2,4.5,4.5,2],.003,sink=(.14,.14))
# ---------------------------------------------------------------- back, under the wreath (180)
L('B',[(178,127),(189,132),(201,131),(212,124),(219,113)],[2,4.6,5.4,5,3],[.002,.007,.008,.007,.003],n=20,sink=(.10,.25))
L('B',[(159,126),(148,131),(136,128.5),(126,120),(120,110)],[2,4.4,5.2,5,3],[.002,.007,.008,.007,.003],n=20,sink=(.10,.25))
L('B',[(173,138),(183,147),(195,151),(208,149),(220,141),(228,130)],[1.4,4.8,5.8,5.6,4.4,2],[.000,.007,.010,.009,.006,.001],n=24,sink=(.10,.30))
L('B',[(158,146),(147,149.5),(135,147.5),(124,139),(116,127)],[1.4,5,5.8,5.4,2.4],[.000,.008,.010,.008,.002],n=22,sink=(.10,.30))
L('B',[(172.5,131),(181,140),(193,143),(205,140),(215,132),(223,120),(227,108)],[2.4,6.4,7.6,7.4,6.6,5.4,3],[.005,.014,.018,.018,.015,.010,.003],n=26,sink=(.07,.22))
L('B',[(164,131),(155,139),(144,141.5),(133,138),(124,129),(117,117),(114,106)],[2.4,6.4,7.8,7.6,6.8,5.4,3],[.005,.014,.018,.018,.015,.010,.003],n=26,sink=(.07,.22))
L('B',[(167.5,125),(166.5,138),(168,151),(170,163)],[3.4,7,9.2,1.6],[.010,.021,.025,.012],n=20,sink=(.10,.08))
# ---------------------------------------------------------------- left corner at the back (225)
L('W',[(124,97),(138,101),(151,108),(160,119),(170,129),(184,133.5),(198,131),(208,123)],[2.4,5.4,7.8,8.8,8.4,7,5.6,2.6],[.006,.013,.018,.020,.020,.019,.016,.010],n=30,sink=(.06,.08))
L('W',[(148,97),(162,102),(172,112),(184,119.5),(197,120),(208,114)],[3,5.4,6.4,5.6,5,2.6],[.003,.007,.009,.010,.009,.005],n=24,sink=(.08,.10))
L('W',[(130,106),(142,113),(149.5,122),(154,133),(158,145)],[2,4.6,5.2,4.6,1.8],[.002,.006,.007,.006,.002],n=20,sink=(.10,.12))
# ---------------------------------------------------------------- his left side (270): everything fans out from the parting
L('L',[(120,65),(118,53),(113,44),(104,38)],[2,4.4,5,3.0],[.002,.006,.004,-.006],free='f',sink=(.14,.30))
L('L',[(121,64),(125,53),(134,46.5),(147,46),(160,51)],[2,3.6,4.2,4.2,2.6],[.002,.006,.007,.005,-.006],n=20,free='f',sink=(.12,.30))
L('L',[(121,67),(127,57.5),(137,53),(149,54),(161,59.5),(174,67),(187,75),(200,82)],[2,6,8.6,9.2,8.8,7.8,6.4,3.4],[.004,.018,.028,.028,.023,.016,.011,.005],n=28,free=(.02,.42),sink=(.20,.10))
L('L',[(124,72),(133,75),(145,78.5),(159,82),(175,87),(193,94)],[2,6,8,8,6.6,3],[.006,.019,.026,.024,.017,.007],n=26,free=(.02,.42),sink=(.20,.12))
L('L',[(134,81),(143,88.5),(156,94),(171,96.5),(186,99),(203,104)],[1.6,4,5.4,5.8,5.4,3],[.003,.009,.013,.014,.012,.006],n=24,free=(.02,.42),sink=(.20,.12))
L('L',[(141,91),(153,99),(168,103),(183,109),(196,119),(207,131)],[1.4,3.6,5.2,5.6,5,1.8],[.000,.005,.009,.010,.008,.002],n=22,free=(.02,.42),sink=(.20,.12))
L('L',[(200,125),(212,133),(224,135),(236,130),(243,121)],[2,4.5,5.5,5,2.5],.008,n=20,sink=(.10,.10))
# tips that stand off over the ears
L('Q',[(98,90),(84,94),(74,101),(70,111),(74,118.5)],[5,6.5,6,4,.5],[.000,.006,.011,.014,.016],.55,loose=1,sink=(.25,0))
L('Q',[(100,108),(88,112),(81,121),(81,130),(85,136)],[4,5.6,5,3.6,.5],[.000,.006,.009,.012,.013],.55,loose=1,sink=(.25,0))
L('Z',[(236,92),(245,99),(250,109),(250,119),(246,127)],[4,5.6,5,3.4,.5],[.000,.006,.009,.012,.014],.55,loose=1,sink=(.25,0))
ramp=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
WIDE=dict(T=1.25,F=1.25,Q=1.35,R=1.40,U=1.35,B=1.35,W=1.35,L=1.40,Z=1.35); SINK=-.017
def ring_(k,P,w,h,f0,seg):
    N=normal(P,f0); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; N=N-T*(N*T).sum(1,keepdims=True); N/=np.linalg.norm(N,axis=1,keepdims=True); b=np.cross(N,T)
    if k.get('fit'): d=ray(k['view'],[0.],[0.])[1]; c=np.sqrt(np.maximum(0,1-(b@d)**2)); c=np.maximum(c,.42); w=w/c
    if k.get('air'):                                                         # free in space: the frame is carried along the curl
        N=N.copy()
        for i in range(1,len(P)): N[i]=N[i-1]-T[i]*(N[i-1]@T[i]); N[i]/=np.linalg.norm(N[i])+1e-9
        b=np.cross(N,T)
    if k.get('side'): P=P+b*(k['side']*w)[:,None]; w=w*k['slim']; h=h*(.35+.65*k['slim'])
    if k.get('loose'):
        a=np.arange(seg)*2*np.pi/seg; ca,sa=np.cos(a),np.sin(a); C=P-N*h[:,None]; R=C[:,None]+b[:,None]*(ca[None,:,None]*w[:,None,None])+N[:,None]*(sa[None,:,None]*h[:,None,None])
    else:                                                                    # a broad rib: arched on top, its edges sink into the mass below
        t=seg-3; U=np.concatenate([np.cos(np.linspace(0,np.pi,t)),[-.6,0,.6]]); top=np.arange(seg)<t; H=np.where(top,-np.abs(U)**2.1,-1.0)[None,:]*h[:,None]-np.where(top,0,.006)[None,:]; R=P[:,None]+b[:,None]*(U[None,:,None]*w[:,None,None])+N[:,None]*H[...,None]
    return R,P,N,w,h
def snap(P,lf,f0,it=5):
    """moves points along the gradient until they are `lf` above the form"""
    for _ in range(it): d=f0(P.astype(F))-lf; P=P-normal(P,f0)*np.clip(d,-.03,.03)[:,None]
    return P
def both(g):
    """field between the tight form (hairline) and the free one (overhang), g per sample along the lock"""
    return lambda P:form(P)*(1-g)+ball(P)*g
def tube3(k,seg):
    from scipy.interpolate import PchipInterpolator as Pc
    fr=k.get('free'); f0=fringe if fr=='f' else ball if fr else form; m=len(k['pts']); lf=k['lift']; lf=np.full(m,lf,float) if np.isscalar(lf) else np.array(lf,float); C=np.concatenate([np.array([q[1:]]) if q[0]=='P' else lay(q[0],[q[1]],[q[2]],lf[i:i+1],f0) for i,q in enumerate(k['pts'])]); air=np.array([float(q[0]=='P') for q in k['pts']]); c=spline(C,14)
    s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]); n=k['n']; u=np.linspace(0,1,n); P=np.stack([np.interp(u*s[-1],s,c[:,i]) for i in range(3)],1); sk=np.maximum.accumulate(s[np.minimum(np.arange(m)*14,len(s)-1)]/s[-1]+np.arange(m)*1e-5); u=u*k.get('end',1.); P=np.stack([np.interp(u*s[-1],s,c[:,i]) for i in range(3)],1); U=np.clip(u,sk[0],sk[-1]); w=Pc(sk,k['w'])(np.clip(u/k.get('end',1.),sk[0],sk[-1]))*S*(1 if k.get('loose') else WIDE['F']); lf=Pc(sk,lf)(U)
    e0,e1=k.get('sink',(.12,.15)); dp=k.get('deep',SINK); rp=(ramp(u/e0) if e0 else 1)*(ramp((1-u)/e1) if e1 else 1); lf=lf*rp+dp*(1-rp); h=np.maximum(lf-dp,.004) if not k.get('loose') else np.maximum(w*k['flat'],.0010)
    if k.get('hang'): g=ramp((u-k['hang'])/(.98-k['hang'])); h=h*(1-g)+np.minimum(h,np.maximum(w*.9,.0015))*g                    # the free tip is round, not a deep blade
    if isinstance(fr,tuple): f0=both(ramp((u-fr[0])/(fr[1]-fr[0])))
    ab=np.interp(U,sk,air)[:,None]
    for _ in range(3):
        P=snap(P,lf,f0)*(1-ab)+P*ab
        for _ in range(2): Q=P.copy(); Q[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4; P=Q
    return ring_(k,P,w,h,f0,seg)
def tube(k,seg=12):
    """-> ring points, crest line, normals"""
    from scipy.interpolate import PchipInterpolator as Pc
    if k['view']=='M': return tube3(k,seg)
    c=spline([(*p,0) for p in k['pts']],14)[:,:2]; s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]); n=k['n']; u=np.linspace(0,1,n); x=np.interp(u*s[-1],s,c[:,0]); y=np.interp(u*s[-1],s,c[:,1]); sk=np.array([s[min(range(len(c)),key=lambda i:np.hypot(*(c[i]-np.array(p))))] for p in k['pts']])/s[-1]
    sk=np.maximum.accumulate(sk+np.arange(len(sk))*1e-5); U=np.clip(u,sk[0],sk[-1]); w=Pc(sk,k['w'])(U)*(.0030 if k['view']=='T' else S)*(1 if k.get('loose') else WIDE[k['view']]); lf=k['lift']; lf=np.full(n,lf,float) if np.isscalar(lf) else Pc(sk,lf)(U)
    e0,e1=k.get('sink',(.12,.15)); dp=k.get('deep',SINK); rp=(ramp(u/e0) if e0 else 1)*(ramp((1-u)/e1) if e1 else 1); lf=lf*rp+dp*(1-rp)
    if k['view'] in 'LRZQ' and not k.get('loose') and not k.get('free'): H=D.hairy(lay(k['view'],x,y,lf,form)); lf=np.minimum(lf,-.034+2.2*np.maximum(H,0))
    h=np.maximum(lf-dp,.004) if not k.get('loose') else np.maximum(w*k['flat'],.0010)
    fr=k.get('free'); f0=fringe if fr=='f' else ball if fr else form; P=lay(k['view'],x,y,lf,f0)
    if isinstance(fr,tuple): g=ramp((u-fr[0])/(fr[1]-fr[0]))[:,None]; P=lay(k['view'],x,y,lf,form)*(1-g)+P*g                 # grows out of the hairline, then hangs free
    for _ in range(3): Q=P.copy(); Q[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4; P=Q
    return ring_(k,P,w,h,f0,seg)
def tubeq(n,seg=12):
    q=[[i*seg+j,(i+1)*seg+j,(i+1)*seg+(j+1)%seg,i*seg+(j+1)%seg] for i in range(n-1) for j in range(seg)]; q+=[[0,j+1,j,-1] for j in range(1,seg-1)]; e=(n-1)*seg; q+=[[e,e+j,e+j+1,-1] for j in range(1,seg-1)]; return np.array(q)
if __name__=='__main__':
    out={}; allv=[]; allq=[]; ids=[]; n0=0; meta=[]
    for i,k in enumerate(LOCKS):
        R,P,N,w,h=tube(k,k.get('seg',12)); q=tubeq(len(R),R.shape[1]); v=R.reshape(-1,3); c=v.reshape(R.shape).mean(1).repeat(R.shape[1],0); a=v[q[:,1]]-v[q[:,0]]; b=v[q[:,2]]-v[q[:,0]]; m=(np.cross(a,b)*(v[q[:,0]]-c[q[:,0]]))[:(len(R)-1)*R.shape[1]].sum(); q=q if m>0 else np.where(q[:,3:]>=0,q[:,::-1],q[:,[0,2,1,3]])
        allv.append(v); allq.append(np.where(q>=0,q+n0,-1)); ids.append(np.full(len(q),i)); n0+=len(v); meta.append((len(R),R.shape[1])); out[f'c{i}']=np.concatenate([P,N,w[:,None],h[:,None]],1)
    out['locks_v']=np.concatenate(allv); out['locks_q']=np.concatenate(allq); out['locks_id']=np.concatenate(ids); out['locks_meta']=np.array(meta)
    np.savez(os.path.join(HERE,'build','hair.npz'),**out); print('locks',len(LOCKS),'verts',len(out['locks_v']),'faces',len(out['locks_q']))

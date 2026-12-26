"""lamptrace.py : the outlines of the tail lamp. Its corner and side arm are traced in the 225 drawing, the arm towards the plate in the 180 drawing (x,z); both are laid on the bodywork
and joined in the corner chart, i.e. seen at 45 degrees, where the whole lamp is nearly flat: s=(x-y)/root 2 to the front, z up. Run -> build/lamp.npz: depth of the bodywork and the distances on a grid.
lamptrace.py show out.png zoom : the joined outlines on the drawings"""
import numpy as np, car_shape as S
from car_shape import st, pdist, smin
LENS=np.array([(406.6,183.2),(409,182.8),(414,183.),(420,183.4),(430,184.2),(440,185.4),(447,186.7),(452,188.4),(456,190.8),(459.5,194.1),(462,197.4),(463.7,200.8),(464.4,204.5),(464.4,209),(465,215),(466.3,222),(468.1,230.5),(470,240),(471.8,250),(473.4,260),(474.5,267.5),(474.9,272.2),(474.2,273.7),(470.5,274.),(466,273.3),(461,271.5),(457,268.6),(454,264.8),(451.4,259.8),(449,254),(446.5,247),(444,240),(441,231),(438,222),(435,213.6),(432.6,208.8),(429,204.6),(424.4,201.8),(419,199.6),(414.6,197.2),(411.5,194.4),(409.4,191),(407.8,187.2),(406.4,184.4)],float)
BAR=np.array([(414.,186.9),(416,187.),(420,187.9),(430,189.2),(440,190.8),(446,192.4),(450.5,195.2),(453.6,198.9),(455.6,203.4),(457.1,210),(459,220),(461,230),(463,240),(465.2,250),(467.2,260),(468.5,266.6),(468.6,268.8),(467.4,269.4),(465.6,268.8),(463,267.3),(461.,265.2),(460.1,262),(458.4,252),(456,240),(453.8,229),(451.5,218),(449.4,209),(447.4,203),(445,199.2),(441.5,196.4),(436,194.4),(428,192.9),(420,191.6),(416.6,190.8),(415.2,189.2)],float)
DARK=np.array([(421.,201.4),(425.5,200.4),(429.5,200.5),(433.,201.2),(437,203.4),(440.4,208),(443,216),(445.6,226),(448.5,238),(451.2,249),(454,259),(457.2,266.6),(461.5,272),(466,277)],float)           # border of the dark tone, an open line
ARM=np.array([(-156.2,164.1),(-155.8,166.),(-154.5,167.9),(-152.6,169.9),(-150.6,171.3),(-147.9,172.6),(-141.8,174.2),(-135.5,175.15),(-129.,175.95),(-122.7,176.6),(-118.,176.4),(-121.,170.),(-129.,164.),(-137.1,161.7),(-140.1,162.5),(-142.6,163.4),(-145.8,163.6),(-151.4,163.5),(-155.5,163.6)],float)     # the arm towards the plate, traced in the 180 drawing, as chart places (s,z); its upper edge runs into the one of the corner in one line
ARMB=np.array([(-152.8,165.7),(-152.,167.2),(-150.8,168.4),(-149.1,169.3),(-145.,170.2),(-139.5,171.05),(-134.,171.65),(-129.,172.2),(-125.,172.3),(-122.,171.6),(-126.,168.5),(-132.,167.2),(-139.8,167.3),(-146.2,166.5),(-151.4,165.6)],float)                                                  # its bright bar
def smooth(P,k=6,close=True):
    """Catmull-Rom curve through the points"""
    a,b,c,d=(np.roll(P,1,0),P,np.roll(P,-1,0),np.roll(P,-2,0)) if close else (np.concatenate([2*P[:1]-P[1:2],P[:-2]]),P[:-1],P[1:],np.concatenate([P[2:],2*P[-1:]-P[-2:-1]])); o=[]
    for t in np.arange(k)/k: o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.stack(o,1).reshape(-1,2)
UP,FR,SI=1.,1.5,2.1
def move(q):
    """drawing place -> place used on the model: the arm a little higher (270), the upright part a little further round the corner (180, 270)"""
    q=np.asarray(q,float); u,v=q[:,0],q[:,1]; w=st(214,196,v); e=np.interp(v,[204,215,230,250,274],[464.4,465,468,471.8,475]); return np.stack([u-FR*st(424,408,u)*w-(SI+.01*(e-u))*(1-w),v-UP*w],1)
def dip(p):
    """the upper corner between the two arms lies lower in the 180 drawing than in the 225 drawing: half way"""
    s=(p[:,0]-p[:,1])*R2; return np.stack([s,p[:,2]-.9*np.exp(-((s+134.)/17.)**2)*st(158,170,p[:,2])],1)
S0,Z0,DS,NS,NZ=-175.,98.,.5,201,201                                                # the grid of the chart: s -175..-75, z 98..198
R2=np.sqrt(.5); chart=lambda p:np.stack([(p[:,0]-p[:,1])*R2,p[:,2]],1); point=lambda s,z,r:np.stack([(r+s)*R2,(r-s)*R2,z],-1)
def depth():
    """distance of the bodywork (without the lip) along the 45 degree view for every place of the grid"""
    s,z=[a.ravel() for a in np.meshgrid(S0+DS*np.arange(NS),Z0+DS*np.arange(NZ),indexing='ij')]; f=lambda r,k=slice(None):S.bare(*[np.abs(q) if i==0 else q for i,q in enumerate(point(s[k],z[k],r).T)]); r=np.arange(375.,264.,-3.); hi=np.full(len(s),r[0]); lo=np.full(len(s),np.nan)
    for b in r[1:]:
        k=np.flatnonzero(np.isnan(lo))
        if not len(k): break
        i=f(np.full(len(k),b),k)<0; lo[k[i]]=b; hi[k[~i]]=b
    ok=~np.isnan(lo); lo=np.where(ok,lo,264.)
    for _ in range(16): m=(lo+hi)/2; i=f(m)<0; lo=np.where(i,m,lo); hi=np.where(i,hi,m)
    return ((lo+hi)/2).reshape(NS,NZ),ok.reshape(NS,NZ)
def look(G,q):
    from scipy.ndimage import map_coordinates
    return map_coordinates(G,[(q[:,0]-S0)/DS,(q[:,1]-Z0)/DS],order=1,mode='nearest')
def to3(q,R): return point(q[:,0],q[:,1],look(R,q))
def away(X,L,q=None,Lq=None,close=True):
    """distance in space from the points X to the line L; with the chart places q, Lq: negative inside the closed line"""
    from scipy.spatial import cKDTree
    n=len(L); E=(np.roll(L,-1,0)-L) if close else np.concatenate([L[1:]-L[:-1],np.zeros((1,3))]); s=np.linspace(0,1,9)[:-1]; t=cKDTree((L[:,None]+E[:,None]*s[None,:,None]).reshape(-1,3)); k=t.query(X)[1]//8; d=np.full(len(X),1e9)
    for o in (-1,0,1): j=(k+o)%n if close else np.clip(k+o,0,n-1); a,e=L[j],E[j]; w=np.clip(((X-a)*e).sum(1)/np.maximum((e*e).sum(1),1e-9),0,1); d=np.minimum(d,np.linalg.norm(X-a-e*w[:,None],axis=1))
    return d if q is None else np.where(pdist(Lq,q[:,0],q[:,1])<0,-d,d)
def level(G,v=0.,step=.5,sm=1.):
    """the longest line on which the grid G has the value v, evenly divided, a little smoothed (chart places)"""
    from skimage.measure import find_contours; from scipy.ndimage import gaussian_filter1d
    c=max(find_contours(G,v),key=len); q=c*DS+[S0,Z0]; q=q[:-1] if np.allclose(q[0],q[-1]) else q; L=np.concatenate([q,q[:1]]); l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]); n=max(int(l[-1]/step),8); t=np.arange(n)*l[-1]/n; q=np.stack([np.interp(t,l,L[:,i]) for i in (0,1)],1); return gaussian_filter1d(q,sm,axis=0,mode='wrap') if sm else q
def outlines():
    from pts import cast
    R,ok=depth(); g=np.stack([a.ravel() for a in np.meshgrid(S0+DS*np.arange(NS),Z0+DS*np.arange(NZ),indexing='ij')],1); X=to3(g,R); o=dict(R=R,ok=ok)
    for k,A,B_,f in (('lens',LENS,ARM,2.4),('bar',BAR,ARMB,1.2)):
        a=cast('225',move(smooth(A,8)),fn=S.bare); assert np.isfinite(a).all(); a=to3(dip(a),R); b=to3(smooth(B_,6),R); G=smin(away(X,a,g,chart(a)),away(X,b,g,chart(b)),.05+f*st(170.5,167.,g[:,1])).reshape(NS,NZ); q=level(G); L=to3(q,R); o[k]=away(X,L,g,q).reshape(NS,NZ); o[k+'_q']=q
    o['dark_q']=dip(cast('225',move(smooth(DARK,6,False)),fn=S.bare)); np.savez(S.B('lamp.npz'),**o); return o
_c={}
def lamp():
    if not _c: q=np.load(S.B('lamp.npz')); _c.update({k:q[k] for k in q.files})
    return _c
def sdf(x,key='lens'):
    """distance on the bodywork to the edge of the lens (or its bright bar), negative inside"""
    return look(lamp()[key],chart(np.asarray(x,float)))
if __name__=='__main__':
    import sys, time; t0=time.time(); o=outlines(); print('lamp outline %.1f s'%(time.time()-t0),len(o['lens_q']),len(o['bar_q']))
    if sys.argv[1:2]==['show']:
        from PIL import Image, ImageDraw
        from carfit_cams import D, NN, project
        z=float(sys.argv[3]); cells=[]
        for v,(x0,y0,x1,y1) in (('225',(398,174,482,284)),('270',(656,182,742,264)),('180',(128,168,204,286))):
            i=Image.open(D+NN[v]+'.png').convert('RGB').crop((x0,y0,x1,y1)).resize((int((x1-x0)*z),int((y1-y0)*z)),Image.LANCZOS).point(lambda x:int((x/255)**.8*255)); d=ImageDraw.Draw(i)
            for k,c in (('lens_q',(0,255,255)),('bar_q',(255,255,0)),('dark_q',(0,255,0))): u,w=project(v,to3(o[k],o['R']))[:2]; L=[((a-x0)*z,(b-y0)*z) for a,b in zip(u,w)]; d.line(L+(L[:1] if k!='dark_q' else []),fill=c,width=1)
            cells.append(i)
        s=Image.new('RGB',(sum(c.width+4 for c in cells),max(c.height for c in cells)),'white'); x=0
        for c in cells: s.paste(c,(x,0)); x+=c.width+4
        s.save(sys.argv[2]); print(s.size)

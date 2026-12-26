"""car_build.py : puts the car together: reduced bodywork (dec.npz) + walls of the openings + panes + small parts (more.npz) + wheels; lays out the paint map and paints it from the drawings (art.npz)
-> build/model.npz (parts with material names, metres are applied in Blender) and build/paint.png"""
import numpy as np, numba as nb, time, json, sys, car_shape as S, car_parts as P
from car_shape import pdist, st, sym, pc
from car_parts import unit, grad, loops, wall, nrm, OPEN, onto
from scipy.ndimage import distance_transform_edt, map_coordinates
from PIL import Image
N=2048; F=np.float32; INK=np.array([13.,11.,10.])
# ------------------------------------------------------------ paint map: chart -> pixel
SC=2.7; SG=2.2; R2=np.sqrt(.5)
CH=dict(corner=lambda p:(1625+((p[:,0]-p[:,1])*R2+173.2)*4,1400+(206-p[:,2])*4),side=lambda p:(10+(p[:,1]+372)*SC,8+(268-p[:,2])*SC),top=lambda p:(10+(p[:,1]+372)*SC,706+p[:,0]*SC),front=lambda p:(12+p[:,0]*SC,1234+(215-p[:,2])*SC),rear=lambda p:(542+p[:,0]*SC,1234+(215-p[:,2])*SC),
 wind=lambda p:(1080+(p[:,0]+120)*SG,1234+(p[:,1]+130)*SG),back=lambda p:(1080+(p[:,0]+120)*SG,1494+(p[:,1]-160)*SG),pane=lambda p:(12+(p[:,1]+92)*SC,1786+(250-p[:,2])*SC),fuel=lambda p:(1650+(p[:,1]-212)*SC,1234+(192-p[:,2])*SC),dark=lambda p:(np.full(len(p),2030.),np.full(len(p),2030.)),
 m_side=lambda p:(1090+(p[:,1]+98)*3.4,1800+(210-p[:,2])*3.4),m_front=lambda p:(1320+(p[:,0]-114)*3.4,1800+(210-p[:,2])*3.4),m_rear=lambda p:(1560+(p[:,0]-114)*3.4,1800+(210-p[:,2])*3.4))
OUTER=dict(corner=lambda p:p[:,0]+p[:,1],side=lambda p:p[:,0],top=lambda p:p[:,2],front=lambda p:-p[:,1],rear=lambda p:p[:,1],wind=lambda p:p[:,2],back=lambda p:p[:,2],pane=lambda p:p[:,0],fuel=lambda p:p[:,0],m_side=lambda p:p[:,0]+p[:,2]*.2,m_front=lambda p:-p[:,1],m_rear=lambda p:p[:,1])
FUEL=np.array([(211,140),(281,140),(281,190),(211,190)],float)                 # piece of the right side with the fuel door (which lies at y 224..267, z 153..179)
def charts(v,t):
    """one projection per triangle, small patches joined to their surroundings: 0 side, 1 top, 2 front, 3 rear, 4 dark, 5 the corner of the tail lamp (seen at 45 degrees, finer)"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); a=np.linalg.norm(fn,axis=1); fn/=a[:,None]+1e-12; c=v[t].mean(1); x,y,z=c.T; d=P.taillamp(c,fn); reg=(x>100)&(y>262)&(z<206)&((z>140)|((z>102.5)&(d<9.))); lamp=d<7.
    sc=np.stack([np.abs(fn[:,0])*1.08,fn[:,2]*np.where(z>236,1.15,.96),np.where(y<0,-fn[:,1],-1),np.where(y>0,fn[:,1],-1),np.full(len(t),-9.),np.where(reg,(fn[:,0]+fn[:,1])*R2*1.2+lamp*1.,-1.)],1)
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); f=np.tile(np.arange(len(t)),3); k=np.sort(e,1); o=np.lexsort((k[:,1],k[:,0])); k,f=k[o],f[o]; s=(k[1:]==k[:-1]).all(1); A,B=f[:-1][s],f[1:][s]
    for _ in range(14): m=np.zeros_like(sc); w=np.zeros(len(t)); np.add.at(m,A,sc[B]*a[B][:,None]); np.add.at(m,B,sc[A]*a[A][:,None]); np.add.at(w,A,a[B]); np.add.at(w,B,a[A]); sc=.6*sc+.4*m/np.maximum(w,1e-9)[:,None]
    sc[~reg,5]=-1; l=sc.argmax(1); down=(fn[:,2]<-.55)&(z<60)&~((y>285)&(z>32.5))
    for _ in range(3):                                                         # islands smaller than 40 triangles go to the neighbour
        q=l[A]==l[B]; n,lab=connected_components(coo_matrix((np.ones(q.sum()),(A[q],B[q])),(len(t),len(t))),False); size=np.bincount(lab); small=size[lab]<40; vote=np.zeros((len(t),6)); np.add.at(vote,(A[~small[B]],l[B[~small[B]]]),1); np.add.at(vote,(B[~small[A]],l[A[~small[A]]]),1); vote[~reg,5]=0; g=small&(vote.sum(1)>0); l[g]=vote[g].argmax(1)
        if not g.any(): break
    l[down]=4; return l
@nb.njit(cache=True)
def _share(t,cn,ptr,adj,cosa):
    out=np.zeros((len(t),3,3)); one=np.ones(len(ptr)-1,nb.boolean)
    for f in range(len(t)):
        for k in range(3):
            v=t[f,k]; s=np.zeros(3)
            for j in range(ptr[v],ptr[v+1]):
                n=cn[adj[j]//3,adj[j]%3]
                if cn[f,k,0]*n[0]+cn[f,k,1]*n[1]+cn[f,k,2]*n[2]>=cosa: s+=n
                else: one[v]=False
            out[f,k]=s/np.sqrt((s*s).sum()+1e-20)
    return out,one
def creased(v,t,ang=26.):
    """normals that keep the two sides of a crease apart: every corner of a triangle takes the direction of the surface just inside that triangle, corners of one point that agree within ang degrees share theirs.
    -> old number of each new point, triangles, normals"""
    c=v[t].mean(1); d=c[:,None]-v[t]; w=np.minimum(.6,1.2/(np.linalg.norm(d,axis=2)+1e-9)); q=onto(S.bare,(v[t]+d*w[...,None]).reshape(-1,3),2); cn=unit(grad(S.bare,q,.25)).reshape(-1,3,3); o=np.argsort(t.ravel(),kind='stable'); ptr=np.concatenate([[0],np.cumsum(np.bincount(t.ravel(),minlength=len(v)))]); n,one=_share(t.astype(np.int64),cn,ptr,o,np.cos(np.radians(ang)))
    n=np.where(one[t][...,None],nrm(v)[t],n).reshape(-1,3); n[np.abs(v[t.ravel(),0])<.02,0]=0; n=unit(n); k=np.concatenate([t.ravel()[:,None],np.round(n*150)],1).astype(np.int64); _,i,r=np.unique(k,axis=0,return_index=True,return_inverse=True); print('points on creases %d of %d'%((~one).sum(),len(v))); return t.ravel()[i],r.reshape(-1,3),n[i]
@nb.njit(cache=True)
def raster(U,V,O,T,Pp,Nn,pos,nor,dep,cov,cid,code):
    H,W=dep.shape
    for k in range(len(T)):
        a,b,c=T[k]; x0,y0,x1,y1,x2,y2=U[a],V[a],U[b],V[b],U[c],V[c]; ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(ar)<1e-9: continue
        for yy in range(max(int(min(y0,y1,y2)-1),0),min(int(max(y0,y1,y2))+2,H)):
            for xx in range(max(int(min(x0,x1,x2)-1),0),min(int(max(x0,x1,x2))+2,W)):
                px,py=xx+.5,yy+.5; w0=((x1-px)*(y2-py)-(x2-px)*(y1-py))/ar; w1=((x2-px)*(y0-py)-(x0-px)*(y2-py))/ar; w2=1-w0-w1
                if w0<-.02 or w1<-.02 or w2<-.02: continue
                o=w0*O[a]+w1*O[b]+w2*O[c]
                if o<=dep[yy,xx]: continue
                dep[yy,xx]=o; cov[yy,xx]=True; cid[yy,xx]=code
                for d in range(3): pos[yy,xx,d]=w0*Pp[a,d]+w1*Pp[b,d]+w2*Pp[c,d]; nor[yy,xx,d]=w0*Nn[a,d]+w1*Nn[b,d]+w2*Nn[c,d]
_A=np.load(S.B('art.npz')); ART={k:_A[k].astype(F) for k in _A.files}
def pick(m,u,v,k=4):
    a=ART[m]; u=(u+.5)*k-.5; v=(v+.5)*k-.5
    return np.stack([map_coordinates(a[...,c],[v,u],order=1,mode='nearest') for c in range(3)],-1)
GT=pc([(-34,222.2),(-9,234.6),(6,239.2),(20.6,242.2),(35,243.6),(73,243.6),(92,244),(110,242.2),(142,237.5),(155,233.4),(168,228.6)]); GB=pc([(-84,182.2),(-40,183.2),(33,184.2),(66,186.8),(152,189.8),(192,191.6),(204,192)])   # upper and lower edge of the side glass
def roofpaint(x,y,z):
    """the roof in two flat tones, as in the 000, 180 and 225 drawings: darker where it slopes down to the panes, light on top, with a seam along each side"""
    w=np.clip((z-256.+4.8*(x/76.)**2)/.7+.5,0,1)[:,None]; c=np.array([65.5,61.,58.5])*(1-w)+np.array([85.,80.,77.])*w; xs=84.+8.*np.clip((y-78.)/101.,-1.1,1.1)**2; o=np.clip((x-xs)/.6+.5,0,1)[:,None]; c=c*(1-o)+np.array([72.,67.,64.])*o
    l=(np.clip((.95-np.abs(x-xs))/.6+.5,0,1)*(z>240)*(y>-30)*(y<186))[:,None]; return c*(1-l)+np.array([16.,14.,12.])*l
T4=np.array([(199.6,215.2),(204,213.6),(212.5,210),(213.6,208.6),(212.6,206.6),(200,195.6),(198.2,195.),(197.9,196.4)])                                                    # the small pane behind the rear door
PB=pc([(60,255),(95,253),(112.8,251.6),(122.8,250.4),(132.8,248.9),(147.8,246.5),(162.8,243.7),(172.8,241.4),(182.8,238.),(192.8,235.),(202.8,231.5),(212.8,227.9),(222.8,223.7),(232.8,219.5),(242.8,215.),(252.8,210.7),(262.8,205.7),(272.8,201.),(281.5,197.2),(288,195.9)])   # lower edge of the light band on the rail and the rear pillar
F1U=pc([(276,111.2),(281,111),(289.4,110.4),(297.,109.7),(303,109.9),(308,112.),(313.8,115.6),(318,118.6),(321.3,120.4),(323.3,120.6),(324.9,119.8),(327,118.2)])                                           # facets of the haunch, seen from above (y->x), so that boot and lip share them: edge between boot top and light facet,
F1L=pc([(272,125.),(280,125.2),(289,126.),(300,124.6),(308,124.6),(317,125.2),(320.7,125.2),(323,124.2),(325.4,122.4)]); BUP=pc([(272,140.6),(289,140.1),(294,138.9),(300,137.),(306,135.6),(311,134.6),(315.8,132.9),(317.6,131.4),(319.2,129.9),(320.6,128.3),(322.3,126.5),(323.7,124.7),(325.4,122.4)])     # between light and dark facet, and between dark facet and the band over the lamp; they meet where the dark line of the lip begins
SHL=pc([(0,179.8),(80,179.6),(114,179.4),(126,179.4),(133,179.8),(140,180.4)])       # lower edge of the shadow under the boot lip
SEAMB=np.array([(108.,280.2,204.2),(112,281,202.),(116.5,282.4,200.5),(121.5,283.4,198.6),(125,284.6,196.6),(130,287.4,193.),(133.,289.6,190.4),(135.5,292.,187.6)])                 # shut line of the boot on the haunch
def line3(L,p):
    d=np.full(len(p),1e9); s=np.zeros(len(p)); acc=0.
    for a,b in zip(L[:-1],L[1:]): e=b-a; l=np.linalg.norm(e); t=np.clip(((p-a)@e)/(l*l),0,1); q=np.linalg.norm(p-a-e*t[:,None],axis=1); m=q<d; d=np.where(m,q,d); s=np.where(m,acc+t*l,s); acc+=l
    return d,s/acc
_g=lambda *k:np.array(k,float)
_mix=lambda c,d,w:c*(1-w[:,None])+d*w[:,None]
_aa=lambda s,w=.75:np.clip(.5-s/w,0,1)                                              # 1 inside an edge, 0 outside, soft over the width w
def _along(t,Q): return np.stack([np.interp(t,[a[0] for a in Q],[a[1][i] for a in Q]) for i in range(3)],1)
def facets(p,o):
    """rail, rear pillar, boot top and haunch in flat tones, read in the 225, 270 and 180 drawings and drawn once; o: colour of the places where none of them lies"""
    X,Y,Z=np.abs(p[:,0]),p[:,1],p[:,2]; n=len(X); f_=lambda *c:np.tile(_g(*c),(n,1))
    band=_along(Y,[(100,(86,80,77)),(180,(83,77,73.5)),(240,(79,73.5,70.5)),(288,(76.5,71,68))]); quart=_along(Y,[(110,(63,59,56)),(170,(60,56.5,54)),(210,(56,52,49.5)),(245,(52,48.5,46.5)),(285,(49.5,46,44))])
    dS,sS=line3(SEAMB,p); yS=np.interp(-Z,-SEAMB[:,2],SEAMB[:,1]); xs=84.+8.*np.clip((Y-78.)/101.,-1.1,1.1)**2; pil=np.where(Y<186,X>xs,X>84)&(Y<np.where(Z>204.2,280.2,yS)); c=_mix(quart,band,_aa((PB(Y)-Z)*.92)); o=_mix(o,c,pil*st(84,112,Y)*np.clip((Z-186.6)/.7+.5,0,1))              # everything outside the roof seam and in front of the boot seam
    beh=(Y>np.where(Z>204.2,274.,yS))&(Y>262)&(Z>np.where(X>124,175.,181.5)); deck=f_(73,68,65)+st(118,60,X)[:,None]*_g(4,3.4,3.); hau=f_(82,76,73); low=f_(48,44.5,42.); f=_aa((F1U(Y)-X)*.8,1.1); c=_mix(deck,hau,f); c=_mix(c,low,_aa((F1L(Y)-X)*.8,1.1)*(X>108))                                         # behind it: boot top, light haunch, its dark lower facet
    over=_along(X,[(118,(79,73,69.5)),(126,(74,68,65)),(131,(68,62.5,60)),(137,(63,58,55.5)),(146,(60,55,52.5))]); c=_mix(c,over,_aa((BUP(Y)-X)*.72,1.)*(X>112)); o=_mix(o,c,beh*1.)                                                                               # and the light band over the lamp that runs into the lip
    return _mix(o,f_(24,21,19),np.clip((.62-dS)/.5+.5,0,1)*np.interp(sS,[0,.05,.62,1.],[1,.95,.75,.10]))
def rear_quarter(p,n,out):
    """facets of the rear quarter and the shadow under the boot lip"""
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; q=(y>84)&(z>158)
    if not q.any(): return out
    P3=np.stack([x[q],y[q],z[q]],1); X,Y,Z=P3.T; o=facets(P3,out[q]); under=_aa(Z-S.ZE(X)+.3)*(Y>S.YE(X)-12)*(X<140.5)*(n[q][:,1]>-.2); c=_mix(out[q],np.tile(_g(30,27,25),(len(X),1)),_aa(SHL(X)-Z,1.3)); o=_mix(o,c,under)
    r=(X<122)&(X>80)&(Y>300)&(n[q][:,1]>.3); o=_mix(o,np.tile(_g(44,40.5,38.),(len(X),1)),r*_aa(pdist(WEDGE,X,Z),1.)*st(88,100,X)); o=_mix(o,np.tile(_g(15,13,11),(len(X),1)),r*np.clip((.95-pline(SEAM_,X,Z))/.6+.5,0,1))                                         # shadow from the arm of the lamp towards the plate, beginning of the boot seam at the arm
    out=out.copy(); out[q]=o; return out
# the boot lip (lip.py) has a chart of its own: along the lip 4 pixels per unit, across it the rows 0 front, 1 crease, 1.5 to 2.5 dark line, 3 edge, 4 foot, 5 inside
LIPU,LIPV,LIPR=1086.,1919.,np.array([0,42.,58.,80.,112.,120.])
lip_uv=lambda W:np.stack([LIPU+W[:,0]*4,LIPV+np.interp(W[:,1],np.arange(6),LIPR)],1)
def lip_paint(img,cov):
    """light band, dark line, black underside that tapers to a point at both ends; everything in front of the line is the paint of the boot"""
    import lip; U,V_=np.meshgrid(np.arange(int(LIPU)-4,int(LIPU+lip.XS[-1]*4)+6),np.arange(int(LIPV)-4,int(LIPV+LIPR[-1])+6)); xs=lip.XS; X=np.clip((U.ravel()+.5-LIPU)/4,0,xs[-1]); w=np.clip(np.interp(V_.ravel()+.5-LIPV,LIPR,np.arange(6)),0,5); R=np.stack([lip.rows(a) for a in xs]); wr=R[0,:,2]; L=np.concatenate([np.zeros((len(R),1)),np.cumsum(np.hypot(np.diff(R[...,0],axis=1),np.diff(R[...,1],axis=1)),1)],1)      # the same stations as the mesh: what is painted lies exactly on it
    I=lambda M:np.stack([np.interp(X,xs,M[:,j]) for j in range(M.shape[1])]); ry,rz,rl=I(R[...,0]),I(R[...,1]),I(L); j=np.clip(np.searchsorted(wr,w,side='right')-1,0,len(wr)-2); t=(w-wr[j])/(wr[j+1]-wr[j]); i=np.arange(len(X)); at=lambda M:M[j,i]*(1-t)+M[j+1,i]*t; Y,Z,l=at(ry),at(rz),at(rl)
    n=len(X); f_=lambda *c:np.tile(_g(*c),(n,1)); r=list(wr); lE,lD=rl[r.index(3.)],rl[r.index(4.)]; lA=(rl[r.index(1.5)]+rl[r.index(2.5)])/2; c=facets(np.stack([X,Y,Z],1),f_(73,68,65))
    band=_along(X,[(0,(83,77,74)),(100,(84,78,74.5)),(113,(82,76,73)),(118,(74,68,65)),(122,(68,62.5,60)),(127,(70,65,62)),(134,(68,63,60)),(140,(63,58,55.5))]); c=_mix(c,band,_aa(lA-l)*(X<140)*st(130,122,X)*np.maximum(st(122.6,121.6,X),_aa((BUP(Y)-X)*.72,1.))); c=_mix(c,_mix(c,f_(80,75,72),_aa(lE-l-1.5,1.4)),st(121,125,X)*st(140,136,X)*_aa((BUP(Y)-X)*.72,1.))         # light band behind the line; further out only a light edge
    c=_mix(c,f_(27,24,21),np.clip((.92-np.abs(l-lA))/.6+.5,0,1)*st(125,121.5,X)*np.where(X>124.5,0.,1.))
    v=np.clip((l-lE)/(lD-lE),0,1); g=np.interp(X,[106,112,116,119.5,122.5,124.6,126],[-.3,.08,.26,.48,.74,1.02,1.3]); d=_mix(_mix(f_(36,33,30),f_(31,28,26),v),f_(14.5,12.5,11),np.clip((v-g)/.10+.5,0,1)); c=_mix(c,d,_aa(lE-l,.5)); k=(V_.ravel(),U.ravel()); img[k]=c; cov[k]=True
def reflect(p,n,out):
    """plain paint round the reflector over the exhausts (its drawn copy goes)"""
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; q=(y>320)&(z>60)&(z<72)&(x>62)&(x<136)&(n[:,1]>.2)
    if not q.any(): return out
    w=_aa(pdist(P.REFL(0.),x[q],z[q])-3.4,1.6)*_aa(z[q]-71.,.8); o=out[q]; out=out.copy(); out[q]=_mix(o,np.tile(_g(31,27.5,24.5),(len(o),1)),w); return out
def paint(p,n,right=False):
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; ax,f,r,u=np.abs(n[:,0]),np.maximum(-n[:,1],0),np.maximum(n[:,1],0),np.maximum(n[:,2],0); hood=st(-110,-127,y); boot=st(281,291,y); k=6
    sh=1-st(116,128,x)*st(200,192,z); ws=ax**k+(1-sh)*(z>150)*u**k*1.1; wf=f**k+hood*u**k*1.1; wr=r**k+boot*sh*u**k*1.1; wt=(u**k)*(1-hood)*(1-boot)*sh+1e-6;      # the shoulder under the windows belongs to the side drawing alone
    W=ws+wf+wr+wt; zf=np.where((u>.75)&(hood>0),np.minimum(z,187.),z); out=np.zeros((len(p),3)); 
    side=pick('side',387.2+y,376.5-z); front=pick('front',385.5+1.521*x,447-1.521*zf); rear=pick('rear',374+1.521*np.maximum(x,2.8),447.5-1.521*z); xf=np.maximum(x,2.8)-st(150,177,x)*5*st(50,42,z); front=pick('front',385.5+1.521*xf,447-1.521*zf); roof=roofpaint(x,y,z)
    if right: d=np.hypot(np.maximum(np.abs(y-245.5)-21.5,0),np.maximum(np.abs(z-166.)-13.,0)); w=st(7.5,3.5,d)[:,None]; side=side*(1-w)+pick('sideR',382.2-y,376.5-z)*w                      # the other drawing only round the fuel door, so that the piece has no visible edge
    out=(side*ws[:,None]+front*wf[:,None]+rear*wr[:,None]+roof*wt[:,None])/W[:,None]
    out=reflect(p,n,rear_quarter(p,n,wing_top(p,n,corner_front(p,n,corner_rear(p,n,out))))); a=np.zeros(len(p)); near=lambda s,w,aa=.55:np.clip((w-s)/aa+.5,0,1)
    dl=pdist(P.DLO,y,z); gl=np.min([pdist(q,y,z) for q in (P.W1,P.W2,P.W3)],0); sd=((ax>.3)|((y<-60)&(x>104)&(ax>.08)))&(z>170)&(y>-125)&(y<240); mz=sd&(y>-114.5)&((y<-34)|(z>GT(y)-.8)&(y<168)|(z<GB(y)+.6)|(y>150)); fk=st(158,176,y)[:,None]; out=np.where((mz&(dl<0)&(gl>0))[:,None],np.array([27.,25.,24.])*(1-fk)+np.array([42.,39.,37.])*fk,out); a=np.maximum(a,np.where(mz,near(np.abs(dl+.6),1.5),0))
    t4=near(pdist(T4,y,z),0.,1.1)*(sd&(y>190)); out=out*(1-t4)[:,None]+(np.array([18.5,20.5,23.5])+np.array([7.,8.5,10.])*st(192,214,z)[:,None])*t4[:,None]
    a=np.maximum(a,near(np.maximum(pdist(P.W2,y,z),pdist(P.W3,y,z)),4.2)*sd)
    for nm,w in (('grille',1.5),('intake',1.4),('exh',1.3),('lamp',1.7),('tail',3.2),('wind',2.2),('back',2.2),('side',3.4)): a=np.maximum(a,near(OPEN[nm]['s'](np.stack([x,y,z],1),n),w))
    a=np.maximum(a,np.where(x>108,near(S.arches(x,y,z),3.0),0)); out=out*(1-a)[:,None]+INK*a[:,None]; d=st(-.30,-.62,n[:,2])*st(70,50,z)*(1-(y>288)*(z>33)); out=out*(1-d)[:,None]+np.array([15.,13.,12.])*d[:,None]; return out
LEAF=np.array([(56,86.),(44,93),(32,95.6),(20,96.9),(8,97),(2.2,96.3),(4.2,92.8),(11,89.4),(24,87.4),(40,86.4)])                      # light facet on the rear corner; both in corner coordinates (a,z), read in the rear, side and 225 drawings
WTOP=pc([(-60,76.2),(-23,76.8),(-12.5,76.3),(-8,73.6),(1,62),(8.7,56.2),(25,52.6),(41.4,49),(48.5,45.4),(55.4,41.),(62,37.),(70,34)]); WLOW=pc([(-60,71.2),(-23,71.9),(-14,71.4),(-9.6,68.2),(-.5,55.5),(8,46.2),(12.6,43.8),(25,41.4),(38,40.),(48,39.8),(55.4,40.4),(62,37.),(70,34)])
SEAM_=np.array([(119.6,163.6),(117.15,158.),(115.3,154.)]); WEDGE=np.array([(122,167.),(122,164.3),(87,164.2),(87,164.6),(108,166.2)],float); CREASE=np.array([(281,117.6),(286,118.4),(294,120.1),(302,121.8),(310,124.),(316,126.),(321,128.1),(327,130.6),(333,133.4)],float); BANDL=pc([(-27,100.8),(-12.7,101.4),(-6,102.6),(-2.7,104.4),(1.,106.4),(3.5,108.7),(7.2,113.4),(10.,118.5),(12.6,126.),(14.,131.)])
def pline(P,a,b):
    d=np.full(a.shape,1e9)
    for (x0,y0),(x1,y1) in zip(P[:-1],P[1:]): ex,ey=x1-x0,y1-y0; t=np.clip(((a-x0)*ex+(b-y0)*ey)/(ex*ex+ey*ey+1e-12),0,1); d=np.minimum(d,np.hypot(a-x0-ex*t,b-y0-ey*t))
    return d
def corner_rear(p,n,out):
    """the rear corner: the two drawings show the same facet and the same lip at slightly different places, so here they are drawn once"""
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; near=lambda s,w,aa=.55:np.clip((w-s)/aa+.5,0,1)[:,None]; q=(y>280)&(x>100)&(z<200)
    if not q.any(): return out
    o=out[q]; X,Y,Z=x[q],y[q],z[q]; a=P.flatten('r',np.stack([X,Y,Z],1))[:,0]; zt=101.+3.5*st(4,14,a); W=st(-9,-3,a)*st(284,291,Y)*st(zt,zt-3,Z); base=np.array([33.,30.,28.])+(np.array([41.,37.,35.])-[33.,30.,28.])*st(52,104,Z)[:,None]; t,l=WTOP(a),WLOW(a); sl=np.sqrt(1+np.minimum(((WTOP(a+.5)-WTOP(a-.5)))**2,4)); c=base
    lf=near(pdist(LEAF,a,Z),0.); c=c*(1-lf)+np.array([55.,51.,48.])*lf
    f=near((np.maximum(Z-t,l-Z))/sl,0.); lt=np.array([59.,54.,51.])+np.array([25.,24.,22.])*(st(l+3.6,l+1.,Z)*st(-5,5,a)*st(58,42,a))[:,None]; low=st(l+.4,l-.4,Z)[:,None]; c=c*(1-low)+(np.array([33.,30.,27.5])+np.array([-20.,-19.,-18.])*st(l-3.,l-4.2,Z)[:,None])*low; c=c*(1-f)+lt*f;               # light facet with a bright lower edge, pointed at the wheel; under it the narrow lip, then black
    ln=near(np.abs(Z-t-1.5)/sl,1.5); c=c*(1-ln)+INK*ln
    o=o*(1-W[:,None])+c*W[:,None]
    pn=np.stack([X,Y,Z],1); d=np.maximum(P.taillamp(pn,n[q]),0); ax=np.abs(n[q][:,0])**6

    zz=[99.5,103.6,110,113]; band=np.stack([np.interp(Z,zz,q_) for q_ in ((69,72,61,58),(64,66,55,53),(61,64,53,50))],1); s1=st(-14,-6,a)[:,None]; band=band*(1-s1)+np.array([64.,58.,56.])*s1; s1=st(4,13,a)[:,None]; band=band*(1-s1)+np.array([50.,46.,43.])*s1          # light band that runs on under the lamp and round its lower corner
    lo=BANDL(a); sl=np.sqrt(1+np.clip((BANDL(a+.5)-BANDL(a-.5)),0,3)**2); b=(st(-27,-20,a)*st(14.,12.4,a)*np.clip((Z-lo)/sl/.7+.5,0,1)*np.where(a<-5,st(114.5,112.5,Z),1)*(Z<131)*(d<14)*(d>.5))[:,None]; o=o*(1-b)+band*b
    b=((a>-14)*(a<16)*np.clip((lo-Z)/sl/.7+.5,0,1)*st(9.,6.,(lo-Z)/sl)*st(-14,-7,a))[:,None]; o=o*(1-b)+np.array([40.,37.,35.])*b
    s_=(X-Y)*R2; b=(np.clip((5.1-d)/1.2+.5,0,1)*(d>2.)*st(-131,-127,s_)*st(170,163,Z)*st(112,118,Z))[:,None]; o=o*(1-b)+np.array([53.,48.5,46.])*b                                     # light edge outside the ring
    cr=pline(CREASE,Y,Z); b=(near(cr,3.2,1.4)[:,0]*(ax>.02)*(d>.5)*st(284,290,Y)*st(.6,1.2,cr))[:,None]; o=o*(1-b)+(np.array([47.,43.5,41.])+np.array([-7.,-7.,-7.])*st(.5,-.5,Z-np.interp(Y,CREASE[:,0],CREASE[:,1]))[:,None])*b; b=(near(cr,.8)[:,0]*(ax>.02)*(d>.5)*st(281,287,Y))[:,None]; o=o*(1-b)+np.array([25.,22.,20.])*b                      # shut line between wing and bumper, one even line up to the lamp
    out=out.copy(); out[q]=o; return out
# bonnet edge and wing: facets and lines read in the 315 drawing as 3D points (cast in pts.py), drawn once
BON=np.array([(60,-330),(156.5,-284),(153.8,-272),(152,-261),(149.4,-245.5),(148.1,-234),(147.1,-220.6),(146.4,-200),(146.1,-180),(145.4,-166.8),(144,-154.3),(142.2,-143.5),(139.9,-136),(136.6,-130),(131.4,-122.6),(125.2,-115),(118,-104),(60,-100)],float)
RU=pc([(-292,114.7),(-253,114.5),(-215,113.6),(-172,112.6),(-138,116),(-117,126.1)]); RL=pc([(-292,117.6),(-265,122.8),(-235,126.5),(-204,130.4),(-172,134.2),(-134,138.3),(-110,140)]); WE=pc([(-262,152.6),(-244.4,155.9),(-223.5,158.4),(-204.8,160.1),(-178.7,161.8),(-157.4,163.2),(-128,164.4),(-98.8,165.8)]); WT=pc([(-175,170.2),(-159,171.),(-127.5,172.5),(-111,173.7),(-96,174.6)])
SLV=np.array([(127.5,-119.5),(126.2,-110.2),(127.4,-104.5),(134.,-107.2),(142.6,-102.),(141.4,-112),(140.3,-121),(139.6,-134.5)],float)
def wing_top(p,n,out):
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; q=(y>-292)&(y<-94)&(x>98)&(z>134)
    if not q.any(): return out
    X,Y,Z=x[q],y[q],z[q]; o=out[q]; g=lambda *k:np.array(k,float); mix=lambda c,d,w:c*(1-w[:,None])+d*w[:,None]; aa=lambda s:np.clip(.5-s/1.1,0,1); b=pdist(BON,X,Y); inn=aa(b)
    # on the bonnet: light ridge with a sharp outer edge, then the dark band as far as the shut line
    k=st(-232,-196,Y); ridge=aa(RU(Y)-X)*st(RU(Y)-1.,RU(Y)+3.5,X); lo=aa(X-RL(Y)); c=mix(o,g(66.,62.,59.),ridge); c=mix(np.tile(g(48.,44.5,43.),(len(X),1)),c,lo); onb=mix(o,c,k*st(RU(Y)-2,RU(Y)+2,X))
    # on the wing: light facet above WE, plain below
    e,f=WE(Y),st(-256,-206,Y); light=g(58.,54.,51.)+(g(79.,74.,71.)-g(58.,54.,51.))*f[:,None]; w=aa((e-Z)/1.2); low=mix(np.tile(g(57.5,53.5,51.),(len(X),1)),pick('side',387.2+Y,376.5-Z),st(e-5,e-8,Z)); off=mix(low,light,w)
    cow=aa(WT(Y)-Z)*st(-160,-152,Y); off=mix(off,g(47.,44.,42.),cow); off=mix(off,g(78.,73.,70.),aa(pdist(SLV,X,Y))*(Z>174)); W=st(-272,-256,Y)*st(136,141.,Z)*st(-.2,.25,n[q][:,0]*np.sign(p[q][:,0])+.0)*st(142.,146.,X+(Y>-150)*40)*np.where(Z>176,st(-95.5,-98.5,Y),st(-114.5,-116.5,Y)); off=mix(o,off,W)
    r=mix(off,onb,inn); ln=np.clip((.95-np.abs(b))/.55+.5,0,1)*(Z>150)*st(-286,-281,Y)*(X>120); r=mix(r,INK,ln); d=pline(np.array([(-121.3,145),(-120.8,150),(-120.1,155),(-119.1,160),(-118.3,165),(-117.6,168),(-115.9,171),(-113.1,174),(-110.6,177.3),(-98,185.4)]),Y,Z); r=mix(r,INK,np.clip((1.-d)/.55+.5,0,1)*(X>138)*st(148,151,Z)); out=out.copy(); out[q]=r; return out
SPF=np.array([(165.6,30.4),(161.4,34.7),(154.8,35.6),(137.9,34.7),(129.5,31.7),(134.2,27.0),(150.1,28.6)])                                          # light facet on the end of the splitter
def corner_front(p,n,out):
    """the ends of the front splitter: top face, bright edge line, dark lower half, as in the front and side drawings"""
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; q=(z<52)&(y<-278)&(x>122)
    if not q.any(): return out
    X,Y,Z,nz=x[q],y[q],z[q],n[q][:,2]; d=S.splitter(X,Y,Z); w=st(1.5,.6,d)*st(133,145,X)
    v=st(.8,1.6,d)*st(124,130,X)*(Z<51.5)*st(51.5,49,Z); o=out[q]; o=o*(1-v[:,None])+np.array([36.,33.,30.5])*v[:,None]; v=np.clip((3.1-d)/1.1+.5,0,1)*(d>.6)*st(122,128,X); o=o*(1-v[:,None])+INK*v[:,None]; out=out.copy(); out[q]=o; g=lambda *k:np.array(k,float); near=lambda s,v,aa=.55:np.clip((v-s)/aa+.5,0,1)[:,None]
    X=X+.8*np.clip((X-150)/20,0,1); up=st(.45,.75,nz)[:,None]; c=np.tile(g(50.,46.5,43.5),(len(X),1)); f=near(pdist(SPF,X,Z),0.)*(1-up); c=c*(1-f)+(g(58.,53.,50.)+(g(74.,69.,66.)-g(58.,53.,50.))*st(154,163,X)[:,None])*f; c=c+(g(59.,55.,52.)-c)*up
    e=np.interp(X,[126.7,134.2,150.1,165.6,172.,176.],[28.8,27.,28.5,30.1,30.4,30.8]); b=st(.35,-.35,Z-e)[:,None]*(1-up); c=c*(1-b)+g(33.,30.,28.)*b; b=near(np.abs(Z-e-.5),.75)*(1-up)*st(173,168,X)[:,None]; c=c*(1-b)+g(85.,78.,75.)*b
    l=np.interp(X,[134.,147.3,163.3,171.7,175.],[23.4,24.1,24.8,27.3,29.5]); b=st(.4,-.4,Z-l)[:,None]; c=c*(1-b)+g(10.,8.,7.)*b; e=near(-287.-Y,2.); c=c*(1-e)+INK*e
    out=out.copy(); out[q]=out[q]*(1-w[:,None])+c*w[:,None]; return out
_LF=np.array([3.975619920814072e-06,0.0016257664833081006,-0.3261992991043957,163.5388980238032]); _LR=np.array([5.1283542123952716e-06,0.0026432097091161942,-0.17706511347300471,152.5605514678611])
def _fitglass():
    """the drawn side windows as clean tones: over and under the reflection line, for each pane (line measured in the 270 drawing, .06 pixels accurate)"""
    from tone import load; a=load('270').astype(float); H,W=a.shape[:2]; vv,uu=np.mgrid[:H,:W]; vv,uu=vv+.5,uu+.5; blue=a[...,2]-a[...,0]; y,z=uu-387.7,377.-vv; o=[]
    for q,k in ((P.W1,(_LF,388.)),(P.W2,(_LR,500.)),(P.W3,None)):
        m=(pdist(q,y.ravel(),z.ravel()).reshape(H,W)<-2.2)&(blue>4); l=np.polyval(k[0],uu-k[1]) if k else np.full((H,W),0.); d=vv-l; L=[]
        for g in ((m&(d<-1.6),-1),(m&(d>1.6),1)) if k else ((m,1),):
            c=a[g[0]]; X=_gf(uu[g[0]],vv[g[0]]); w=np.ones(len(c))
            for _ in range(6): b=np.linalg.lstsq(X*w[:,None],c*w[:,None],rcond=None)[0] if len(c)>30 else np.zeros((6,3)); e=np.abs(X@b-c).max(1); w=1/(1+(e/2.)**2)
            L.append((b,np.percentile(c,2,0),np.percentile(c,98,0)))
        o.append((k,L))
    return o
def _gf(u,v): u,v=(u-450)/60.,(v-160)/20.; return np.stack([np.ones(len(u)),u,v,u*u,u*v,v*v],1)
def panes(y,z):
    if not hasattr(panes,'m'): panes.m=_fitglass()
    u,v=387.7+y,377.-z; who=np.argmin([pdist(q,y,z) for q in (P.W1,P.W2,P.W3)],0); out=np.zeros((len(y),3)); X=_gf(u,v)
    for i,(k,L) in enumerate(panes.m):
        g=who==i; c=[np.clip(X[g]@b,lo-2,hi+2) for b,lo,hi in L]
        if k is None: out[g]=c[0]; continue
        sl=np.polyval(np.polyder(k[0]),u[g]-k[1]); w=np.clip((v[g]-np.polyval(k[0],u[g]-k[1]))/np.sqrt(1+sl*sl)/.45+.5,0,1)[:,None]; out[g]=c[0]*(1-w)+c[1]*w
    return out
def glass(p,kind):
    x,y,z=p.T
    if kind=='wind': return pick('g_front',385.5+1.521*x,447-1.521*z)
    if kind=='back': return pick('g_rear',374-1.521*x,447.5-1.521*z)
    return panes(y,z)
def pane_uv(v,t,back):
    """place on the pane for the moving light band: x 0..1 across, from the side that is on the left when looking straight at it; y 1 + way down (windscreen), 3 + way down (rear window)"""
    zt,zb=(246.9,208.1) if back else (247.2,193.9); b=(zt-v[:,2])/(zt-zb); e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); u,c=np.unique(e,axis=0,return_counts=True); k=np.unique(u[c==1]); q=v[k]; bq=b[k]; m=(bq>.12)&(bq<.85)&(np.abs(q[:,0])>70); pf=np.polyfit(bq[m],np.abs(q[m,0]),2); xe=np.polyval(pf,np.clip(b,0,1)); print('pane','rear' if back else 'front','half width',np.polyval(pf,[0,.5,1]).round(1)); f=(xe-v[:,0])/(2*xe) if back else (xe+v[:,0])/(2*xe); return np.stack([f,np.clip(b,-.2,1.2)+(3 if back else 1)],1)
def mirror_paint(p,n,kind):
    """the mirror drawn once round its housing: s runs from the inner front edge to the rear outer edge, h from the foot to the top (both read in the 000, 270 and 315 drawings)"""
    x,y,z=p.T; h=(z-177.6)/30.6; s=.5*np.clip((x-137)/41,0,1)+.5*np.clip((y+81)/38,0,1)*st(160,174,x); g=lambda *k:np.array(k,float); mix=lambda c,d,w:c*(1-w[:,None])+d*w[:,None]; aa=lambda d:np.clip(d/.013+.5,0,1)
    hb=.415+.285*s**1.15; hl=.335+.105*s**1.3; w=.036*(1-.45*s)*st(1.02,.9,s)
    c=g(37.,34.,32.)+(g(46.,43.,41.)-g(37.,34.,32.))*s[:,None]; k=st(hb,hb+.42,h); lt=g(62.,57.5,55.)+(g(74.,68.,66.)-g(62.,57.5,55.))*np.clip(.55*s+.45*k,0,1)[:,None]; rim=np.maximum(aa(h-.835-.03*s),aa(.045-s)*aa(h-hb-.02)*.75); lt=mix(lt,g(88.,82.,79.),rim*.9); c=mix(c,lt,aa(h-hb))
    lo=g(31.,28.5,27.)+(g(24.,21.5,20.)-g(31.,28.5,27.))*st(hl,hl-.2,h)[:,None]; c=mix(c,lo,aa(hl-h)); c=mix(c,g(11.,9.,8.),aa(w*.5-np.abs(h-hl)+.0)); c=mix(c,g(11.,9.,8.),st(.10,.0,h))
    k=st(.12,.48,n[:,1])[:,None]; c=c*(1-k)+np.array([33.,30.,28.])*k; k=st(-.25,-.6,n[:,0])[:,None]*(1-k); c=c*(1-k)+np.array([27.,24.5,23.])*k
    if kind==8: d=pdist(P.MGL,x,z); c=np.where(((d>0)|(n[:,1]<.75))[:,None],c,pick('m_rear',374+1.521*(133+(x-134)*(169.8-133)/(178.4-134)),447.5-1.521*(211.4-(208.2-z)*(211.4-182.3)/(208.2-178.3)))); e=np.clip(1-np.abs(d-1.6)/2.2,0,1); e=np.clip(e*2.2,0,1)*(n[:,1]>.3); c=c*(1-e)[:,None]+INK*e[:,None]
    low=st(-.35,-.75,n[:,2]); return c*(1-low)[:,None]+np.array([15.,13.,12.])*low[:,None]
def relook(name,v,t,ang,M):
    """normals and colours for a thinned part: colours from the nearest place of the dense part that faces the same way"""
    from car_more import autonorm; from scipy.spatial import cKDTree
    o=np.concatenate([M[name+'_v'],M[name+'_n']*1.4],1); tr=cKDTree(o); a,b,n,_=autonorm(v.astype(float),t,ang); d,i=tr.query(np.concatenate([a,n*1.4],1),k=3); w=1/(d+.05); w/=w.sum(1,keepdims=True); return a,b,n,(M[name+'_c'][i]*w[...,None]).sum(1),(M[name+'_g'][i]*w).sum(1)
def openings(v,t):
    """walls of all openings and of the wheel arches from the border lines of the reduced bodywork"""
    n=nrm(v); out={}; e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); u,c=np.unique(e,axis=0,return_counts=True); bd=np.zeros(len(v),bool); bd[u[c==1].ravel()]=True; mid=np.abs(v[:,0])<.02; q=u[c==1]; end=np.zeros(len(v),bool); end[q[mid[q[:,0]]&~mid[q[:,1]]][:,0]]=True; end[q[mid[q[:,1]]&~mid[q[:,0]]][:,1]]=True; bd&=~mid|end          # an opening that crosses the middle also counts its two points there
    for k,o in OPEN.items():
        s=np.abs(o['s'](v,n)); L=[]
        for l in loops(t,bd&(s<1.6)):
            if len(l)>4: L.append(wall(v,n,l,o['s'],S.bare,o['depth'],o['lat']))
        if L: off=np.cumsum([0]+[len(q[0]) for q in L]); out[k]=(np.concatenate([q[0] for q in L]),np.concatenate([q[1]+w for q,w in zip(L,off)]),np.concatenate([q[2] for q in L]))
    out['arch']=P.arch_parts(v,t,n,1.2); return out
def main():
    t0=time.time(); D=np.load(S.B('dec.npz')); M=np.load(S.B('more.npz')); parts=[]; D={k:D[k].copy() for k in D.files}; [D[k].__setitem__((np.abs(D[k][:,0])<.02,0),0) for k in D if k[-2:]=='_v' and k[:4]!='lamp' and k[:3]!='fin']; v,t=D['body_v'].astype(float),D['body_t']; e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); u,c=np.unique(e,axis=0,return_counts=True); bd=np.zeros(len(v),bool); bd[u[c==1].ravel()]=True
    q=onto(S.bare,v,2,np.abs(v[:,0])<1e-3); v=np.where(bd[:,None],v,q); walls=openings(v,t); lab=charts(v,t); names=['side','top','front','rear','dark','corner']; i_,t,n=creased(v,t); v=v[i_]
    pos=np.zeros((N,N,3)); nor=np.zeros((N,N,3)); dep=np.full((N,N),-1e9); cov=np.zeros((N,N),bool); cid=np.zeros((N,N),np.int32)
    V,T,Nn,UV=[],[],[],[]; o=0
    for i,nm in enumerate(names):
        f=t[lab==i]; k,g=np.unique(f,return_inverse=True); g=g.reshape(-1,3); p=v[k]; uu,vv=CH[nm](p); V.append(p); T.append(g+o); Nn.append(n[k]); UV.append(np.stack([uu,vv],1)); o+=len(k)
        if nm!='dark': raster(uu,vv,OUTER[nm](p),g,p,n[k],pos,nor,dep,cov,cid,1)
    import lip; a,b,c_,w=lip.mesh(); V.append(a); T.append(b+o); Nn.append(c_); UV.append(lip_uv(w)); BV,BT,BN,BU=np.concatenate(V),np.concatenate(T),np.concatenate(Nn),np.concatenate(UV)                    # the boot lip belongs to the bodywork
    # right side: the same map, only the piece with the fuel door has its own
    c=BV[BT].mean(1); ins=(pdist(FUEL,c[:,1],c[:,2])<0)&(c[:,0]>140); lb=np.concatenate([np.full((lab==i).sum(),i) for i in range(6)]+[np.full(len(b),9)]); ins&=lb<=1; f=BT[ins]; k,g=np.unique(f,return_inverse=True); g=g.reshape(-1,3); fu,fv=CH['fuel'](BV[k]); raster(fu,fv,BV[k][:,0],g,BV[k],BN[k],pos,nor,dep,cov,cid,2)
    RV_=np.concatenate([BV,BV[k]]); RN=np.concatenate([BN,BN[k]]); RU_=np.concatenate([BU,np.stack([fu,fv],1)]); RT=np.concatenate([BT[~ins],g+len(BV)]); used=np.unique(RT); r=np.full(len(RV_),-1); r[used]=np.arange(len(used)); RV_,RN,RU_,RT=RV_[used],RN[used],RU_[used],r[RT]
    m=np.array([-1.,1,1]); parts.append(('Body','Paint',np.concatenate([BV,RV_*m]),np.concatenate([BT,RT[:,::-1]+len(BV)]),np.concatenate([BN,RN*m]),np.concatenate([BU,RU_]),None,None))
    # panes
    for nm,ch in (('wind','wind'),('back','back'),('side','pane')):
        a,b=D[nm+'_v'].astype(float),D[nm+'_t']; gn=nrm(a); a=a-gn*OPEN[nm]['depth']
        if nm=='side': uu,vv=CH[ch](a); raster(uu,vv,a[:,0],b,a,gn,pos,nor,dep,cov,cid,3); parts.append(('Glass_Side','Glass',np.concatenate([a,a*m]),np.concatenate([b,b[:,::-1]+len(a)]),np.concatenate([gn,gn*m]),np.concatenate([np.stack([uu,vv],1)]*2),None,None))
        else:
            z=np.abs(a[:,0])<2e-2; w=a.copy(); w[z,0]=0; j=np.arange(len(a)); q=np.where(z,j,j+len(a)); A2=np.concatenate([w,w*m]); T2=np.concatenate([b,q[b][:,::-1]]); N2=np.concatenate([gn,gn*m]); us=np.unique(T2); r=np.full(len(A2),-1); r[us]=np.arange(len(us)); A2,N2,T2=A2[us],N2[us],r[T2]; uu,vv=CH[ch](A2); raster(uu,vv,A2[:,2],T2,A2,N2,pos,nor,dep,cov,cid,4 if nm=='wind' else 5); parts.append(('Glass_'+('Front' if nm=='wind' else 'Rear'),'Glass',A2,T2,N2,np.stack([uu,vv],1),None,None,pane_uv(A2,T2,nm=='back')))
    # mirrors: housing seen from the side, the front and the back, glass
    a,b=D['mirror_v'].astype(float),D['mirror_t']; g=grad(S.mirror,a); f=S.mirror(*a.T); a2=onto(S.mirror,a,3); e=np.sort(np.concatenate([b[:,[0,1]],b[:,[1,2]],b[:,[2,0]]]),1); uq,cc=np.unique(e,axis=0,return_counts=True); mb=np.zeros(len(a),bool); mb[uq[cc==1].ravel()]=True; a=np.where(mb[:,None],a,a2); gn=unit(grad(S.mirror,a)); fn=np.cross(a[b[:,1]]-a[b[:,0]],a[b[:,2]]-a[b[:,0]]); fn=unit(fn); ch=np.stack([fn[:,0]*1.0+np.maximum(fn[:,2],0)*.2,-fn[:,1]*1.15,fn[:,1]*1.3],1).argmax(1); X=[]; o=0
    for i,nm in enumerate(('m_side','m_front','m_rear')):
        k,g=np.unique(b[ch==i],return_inverse=True); g=g.reshape(-1,3); uu,vv=CH[nm](a[k]); raster(uu,vv,OUTER[nm](a[k]),g,a[k],gn[k],pos,nor,dep,cov,cid,6+i); X.append((a[k],g+o,gn[k],np.stack([uu,vv],1))); o+=len(k)
    A2,T2,N2,U2=[np.concatenate(q) for q in zip(*X)]; parts.append(('Mirrors','Paint',np.concatenate([A2,A2*m]),np.concatenate([T2,T2[:,::-1]+len(A2)]),np.concatenate([N2,N2*m]),np.concatenate([U2,U2]),None,None))
    a,b=D['mglass_v'].astype(float),D['mglass_t']; gn=np.tile([0.,1.,-.05],(len(a),1)); uu,vv=CH['m_rear'](a); raster(uu,vv,a[:,1],b,a,gn,pos,nor,dep,cov,cid,8); U2=np.stack([uu,vv],1); parts.append(('Mirror_Glass','Glass',np.concatenate([a,a*m]),np.concatenate([b,b[:,::-1]+len(a)]),np.concatenate([gn,gn*m]),np.concatenate([U2,U2]),None,None))
    img=np.zeros((N,N,3))
    for code,fn in ((1,lambda p,n:paint(p,n)),(2,lambda p,n:paint(p,n,True)),(3,lambda p,n:glass(p,'pane')),(4,lambda p,n:glass(p,'wind')),(5,lambda p,n:glass(p,'back')),(6,lambda p,n:mirror_paint(p,n,6)),(7,lambda p,n:mirror_paint(p,n,7)),(8,lambda p,n:mirror_paint(p,n,8))):
        k=cid==code
        if k.any(): nn=nor[k]; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; img[k]=fn(pos[k],nn)
    lip_paint(img,cov); d,i=distance_transform_edt(~cov,return_indices=True); img=img[i[0],i[1]]; img[d>14]=(20,18,17); img[1990:,1990:]=(15,13,12); Image.fromarray(np.clip(img+.5,0,255).astype(np.uint8)).save(S.B('paint.png')); np.savez_compressed(S.B('texels.npz'),pos=pos.astype(np.float16),cov=cov,cid=cid.astype(np.uint8))
    # dark insides: walls, wheel arches, floors behind the grilles
    dk=lambda *q:np.array(q)/255.; VV,TT,NN,CC=[],[],[],[]; o=0
    for k,(a,b,c_) in walls.items(): VV.append(a); TT.append(b+o); NN.append(c_); CC.append(np.tile(dk(12,10,9) if k!='arch' else dk(10,8,8),(len(a),1))); o+=len(a)
    for k in ('grille','intake','exh'): a,b=D[k+'_v'].astype(float),D[k+'_t']; gn=nrm(a); VV.append(a-gn*(4.6 if k=='grille' else OPEN[k]['depth'])); TT.append(b+o); NN.append(gn); CC.append(np.tile(dk(9,7,6),(len(a),1))); o+=len(a)
    a,b=D['mglass_v'].astype(float),D['mglass_t']; ce=(a.min(0)+a.max(0))/2; a=ce+(a-ce)*[1.07,1.,1.07]-[0.,1.3,0.]; VV.append(a); TT.append(b+o); NN.append(np.tile([0.,1.,0.],(len(a),1))); CC.append(np.tile(dk(12,10,9),(len(a),1))); o+=len(a)          # dark plate behind the mirror glass
    half=lambda nm,mat,a,b,n_,c,g:parts.append((nm,mat,np.concatenate([a,a*m]),np.concatenate([b,b[:,::-1]+len(a)]),np.concatenate([n_,n_*m]),None,np.concatenate([c,c]),np.concatenate([g,g]) if g is not None else None))
    half('Inside','Dark',np.concatenate(VV),np.concatenate(TT),np.concatenate(NN),np.concatenate(CC),None)
    G=lambda k:tuple(M[k+'_'+q] for q in 'vtncg')
    def GG(k): L=[G(q) for q in k.split('+')]; off=np.cumsum([0]+[len(q[0]) for q in L]); return tuple(np.concatenate([q[i]+(o if i==1 else 0) for q,o in zip(L,off)]) for i in range(5))
    M={k:M[k] for k in M.files}; M.update({'bed_'+q:x for q,x in zip('vtncg',relook('lamp_dark',D['lamp_dark_v'],D['lamp_dark_t'],34.,M))})                      # the bed of the head lamps is thinned, their lights and frames stay as they are
    for nm,mat,k in (('Lamp_Housing','Trim','bed+frame'),('Head_Lights','Light','light'),('Tail_Lamp','Light','tbase'),('Tail_Light','Light','tbar'),('Grille','Trim','grille'),('Details','Trim','detail'),('Reflectors','Light','reflect')): a,b,n_,c,g=GG(k); half(nm,mat,a,b,n_,c,g)
    a,b,n_,c,g=G('centre'); parts.append(('Centre_Details','Trim',a,b,n_,None,c,g))
    a,b=D['fin_v'].astype(float),D['fin_t']; n_=unit(grad(S.fin,a)); k=st(250,268,a[:,2]); fr=np.maximum(-n_[:,1],0)*.35+np.maximum(n_[:,2],0)*.3; parts.append(('Roof_Fin','Trim',a,b,n_,None,np.array([24,21,20])/255.*(1-k)[:,None]+np.array([54,50,48])/255.*(k*(1+fr))[:,None],np.zeros(len(a))))
    for y,cn,q in ((S.WF,'cal_f','F'),(S.WR,'cal_r','R')):
        for sd in (1,-1):
            for k,nm in (('wheel','Wheel_'),(cn,'Caliper_')): a,b,n_,c,g=G(k); w=np.array([sd,1.,1.]); parts.append((nm+q+('L' if sd>0 else 'R'),'Trim',a*w+[sd*151.,y,S.WZ],b if sd>0 else b[:,::-1],n_*w,None,c,g))
    np.savez(S.B('model.npz'),meta=json.dumps([(p[0],p[1]) for p in parts]),**{f'{i}_{k}':x.astype(np.int32 if k=='t' else F) for i,p in enumerate(parts) for k,x in zip(('v','t','n','uv','c','g','u2'),p[2:]) if x is not None})
    print('%.1f s'%(time.time()-t0),{p[0]:(len(p[2]),len(p[3])) for p in parts},'texels %.0f%%'%(cov.mean()*100))
if __name__=='__main__': main()

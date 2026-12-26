"""Dahoom's car, step 2: cuts the openings of the drawings (glass, lamps, grilles, exhausts) out of the bodywork and builds what sits in them.
Every opening is a polygon read in a straight drawing; the cut follows the curved body exactly."""
import numpy as np, car_shape as S, os, time
from car_shape import FV,RV,SV,pdist,sym,smin,st,pc
from scipy.interpolate import PchipInterpolator as Pch
from scipy.spatial import cKDTree
B=S.B; F=np.float32
# ---------------------------------------------------------------- openings (front / rear drawing: x, z; side drawing: y, z)
GRU=sym(FV((385.5,247.5),(470,246.8),(540,245.3),(555,246),(549,258),(540,273),(529,291),(520,304),(511,312),(495,316),(470,318.5),(430,321.5),(385.5,324)))
GRL=sym(FV((385.5,343.5),(440,342),(499,340),(495,352),(489.5,371),(484.5,390),(440,392),(385.5,394)))
INT=FV((530.5,343),(545,338.5),(560,336.7),(566,341),(578,358),(590,377),(600,392),(560,392.8),(528,392),(517.5,386),(522.5,362.5),(521,357.5))
LMF=FV((637.5,209.5),(631,215),(625,223.7),(605,232.5),(581,240),(569.5,267),(583,267),(580,320),(596,345),(611,368),(616.5,374),(631,374),(635.5,367),(643.7,232),(643.7,217))
LMS=np.array([(-253.8,159.5),(-272.8,157.5),(-297.8,147.5),(-317.8,140.5),(-330,137),(-333,49),(-315.5,49),(-311.8,60.5),(-301.8,114.5),(-293.8,129.5),(-279.8,141.5),(-262.8,150.5)],float)
def bend(p,r,k=4):
    """the closed line p with round corners (cut back by r at the most)"""
    a,c=np.roll(p,1,0)-p,np.roll(p,-1,0)-p; la,lc=np.linalg.norm(a,axis=1),np.linalg.norm(c,axis=1); d=np.minimum(r,np.minimum(la,lc)*.48)[:,None]; A,C_=p+a/la[:,None]*d,p+c/lc[:,None]*d; t=np.linspace(0,1,k+1)[None,:,None]; return ((1-t)**2*A[:,None]+2*t*(1-t)*p[:,None]+t*t*C_[:,None]).reshape(-1,2)
EXR=bend(RV((469.,355.6),(577.5,355.6),(596.,392.),(597.5,402.5),(478.5,402.5)),6.)                             # black field round the exhausts; its outer side runs parallel to the bumper wing
WF_=np.array([(0,247.6),(34,246.9),(62,245.4),(90,243.4),(96.2,235.8),(108,216.6),(117,199.5),(118,192.6),(75,193.2),(69,196.6),(0,197.4)]); WF_=np.concatenate([WF_,(WF_*[-1,1])[::-1]])
WR_=np.array([(0,246.8),(33,246.5),(74.5,244.7),(92.6,242.6),(97.6,233),(105.4,212),(103,207.6),(76,208.2),(0,209.4)]); WR_=np.concatenate([WR_,(WR_*[-1,1])[::-1]])
W1=np.array([(48.8,243.6),(33.2,184.2),(-40,183.2),(-84,182.2),(-86,185),(-72,196),(-56.8,206.8),(-34,222.2),(-9,234.6),(6,239.2),(20.6,242.2),(35,243.6)])
W2=np.array([(72.8,243.2),(76.5,244.6),(92,244),(110,242.2),(142,237.5),(155,233.4),(156.5,230),(152.2,189.8),(66,186.8)])
W3=np.array([(163.8,230.7),(180.5,224.7),(196.2,215.7),(197.5,211),(192.2,191.6),(160,190.8)])
DLO=np.array([(-113,176.5),(-93.5,191.5),(-78,205),(-58.5,217),(-37.8,229),(-12.8,241),(10,247),(40,250.5),(75,251.7),(110,249.5),(140,244.5),(157,240.5),(180,234),(199,226.8),(216,218.5),(235,207.2),(202.2,186.2),(150,184.3),(66,181.7),(33,179.6),(-40,178.5)])
def rnd(P,r,x,z): return pdist(P,x,z)                                             # kept for later rounding
def turn(front,n): k=(-n[:,1] if front else n[:,1])-np.maximum(n[:,0],0); return st(-.30,.30,k)                  # 1 = the surface faces front / rear, 0 = it faces sideways
def corner(PF,PS,front):
    def f(v,n): ok=(v[:,1]<-200) if front else (v[:,1]>200); w=turn(front,n)*(1-st(.55,.8,n[:,2])); a=pdist(PF,v[:,0],v[:,2]); b=pdist(PS,v[:,1],v[:,2]); return np.where(ok&(v[:,0]>90),a*w+b*(1-w),99.)
    return f
def flat(P,ok,ax=(0,2)): return lambda v,n:np.where(ok(v),pdist(P,v[:,ax[0]],v[:,ax[1]]),99.)
def both(*f): return lambda v,n:np.min([g(v,n) for g in f],0)
FRONT=lambda v:v[:,1]<-200
# ---------------------------------------------------------------- light bar and tail lamp: they run round the corners of the car, where one straight drawing is not enough.
# Their outlines are read in both straight drawings and laid out flat: a = way along the body from a middle line on the corner (- towards the middle of the car, + along its side), z = height
_CV={}
def ray(kind,q):
    """first point of the bodywork seen from the front ('f'), the rear ('r') or the side ('s') at the drawing coordinates q"""
    q=np.atleast_2d(np.asarray(q,float)); a,b=q.T; k=len(q); o=np.stack({'f':[a,np.full(k,-460.),b],'r':[a,np.full(k,460.),b],'s':[np.full(k,300.),a,b]}[kind],1); d=np.array({'f':[0,1.,0],'r':[0,-1.,0],'s':[-1.,0,0]}[kind]); t=np.linspace(0,700,701); A=o[:,None]+d*t[None,:,None]; f=S.skin(np.abs(A[...,0]),A[...,1],A[...,2]); i=np.argmax(f<0,1); a,b=t[np.maximum(i-1,0)],t[i]
    for _ in range(12): m=(a+b)/2; p=o+d*m[:,None]; g=S.skin(np.abs(p[:,0]),p[:,1],p[:,2]); a=np.where(g<0,a,m); b=np.where(g<0,m,b)
    return o+d*((a+b)/2)[:,None]
def middle(key):
    if key not in _CV:
        if key=='f': z=np.array([50,57,66,82,100,118,136,143,150,156.]); x=np.array([156.2,156.6,157.4,158.7,160.,160.9,161.7,163.,164.,164.6]); p=ray('f',np.stack([x,z],1))
        else: v=np.array([285,275,262,240,225,210,197,190,183,176.]); x=np.array([589.0,589.8,590.6,592.2,593.4,594.8,596.,596.4,596.8,597.2]); p=ray('r',np.stack([(x-374)/1.521,(447.5-v)/1.521],1)); p=p[np.argsort(p[:,2])]
        _CV[key]=(Pch(p[:,2],p[:,0]),Pch(p[:,2],p[:,1]),p[0,2],p[-1,2])
    return _CV[key]
def flatten(key,p):
    fx,fy,lo,hi=middle(key); z=np.clip(p[:,2],lo,hi); dx,dy=p[:,0]-fx(z),p[:,1]-fy(z); return np.stack([(dx+(dy if key=='f' else -dy))*.7071,p[:,2]],1)
def sm3(a,b,k): return -(np.maximum(-a,-b)+np.maximum(k-np.abs(a-b),0)**2/(4*k))
def strip(key,v,rows,lo,hi):
    """the part on the corner itself: between two edges a(z), from height lo to hi. rows: z, inner edge, outer edge"""
    r=np.array(rows,float); q=flatten(key,v); z=np.clip(q[:,1],r[0,0],r[-1,0]); a,b=Pch(r[:,0],r[:,1])(z),Pch(r[:,0],r[:,2])(z); d=np.abs(q[:,0]-(a+b)/2)-(b-a)/2; e=np.maximum(lo-q[:,1],q[:,1]-hi); k=2.2; return np.maximum(d,e)+np.maximum(k-np.abs(d-e),0)**2/(4*k)*(np.minimum(d,e)>-k)
Q=lambda *p:np.array(p,float)
def where_(ok,d): return np.where(ok,d,99.)
FTOP=lambda v:v[:,2]-(220.3+.1275*v[:,0]+.3108*v[:,1]-2.6*st(-316,-292,v[:,1]))                        # upper edge of the head lamp: one straight cut through the wing
BAR=[(53,-3.6,3.9),(57,-3.8,4.4),(66,-4.0,4.9),(82,-4.4,5.2),(91,-4.7,5.1),(100,-5.3,4.7),(113,-6.0,4.4),(125,-6.6,4.2),(131,-6.8,4.1),(137,-6.9,3.9),(143,-6.0,3.4),(147,-5.,2.4)]
BARS=Q((-304.4,133),(-300.4,138.),(-293.4,142.7),(-285.4,146.3),(-275.6,150.1),(-267,153.2),(-265.6,152.8),(-278.8,146.4),(-289.4,141.2),(-297,136.2),(-301.4,131.6))
LAMPS=Q((-259.5,156.),(-262,164),(-279,160),(-300,153),(-316,142),(-312,131),(-302.6,130.4),(-297.,135.2),(-289.2,139.9),(-278.2,145.1),(-264.8,152.2))
LAMPF=Q((157,156),(144.5,150),(131.6,142),(128.4,136),(120.8,118.3),(129.8,118.3),(127.9,83.5),(138.4,67.1),(148.3,51.9),(152.6,48.8),(158,48.8),(161,120))
def lightbar(v,n):
    f=v[:,1]<-235; return where_(f,sm3(strip('f',v,BAR,52.6,140.),where_((n[:,0]>.2),pdist(BARS,v[:,1],v[:,2])),1.6))
def headlamp(v,n):
    f=(v[:,1]<-235)&(v[:,0]>95); a=strip('f',v,[(53.0, -9.0, 9.4), (57.0, -9.0, 9.42), (66.0, -9.0, 9.31), (82.0, -9.0, 10.59), (91.0, -9.0, 8.36), (100.0, -9.0, 6.52), (113.0, -9.0, 6.13), (125.0, -9.0, 5.78), (131.0, -9.0, 4.75), (137.0, -9.0, 4.69), (143.0, -9.0, -0.58), (147.0, -9.0, -9.46)],49.6,138.); b=where_(n[:,0]>.15,pdist(LAMPS,v[:,1],v[:,2])); c=where_(n[:,1]<-.2,pdist(LAMPF,v[:,0],v[:,2])); return where_(f,np.maximum(sm3(sm3(a,b,2.),c,1.),FTOP(v)*.93))
def REFL(d=0.):
    """outline of the red reflector over the exhausts (x,z), as in the 180 drawing: pointed at its outer end; d: wider by d all round"""
    p=np.array([(128.4,65.9),(124.2,68.75),(119.5,69.2),(72.5,69.5),(70.2,68.6),(72.5,66.4),(74.8,65.95)]); t=np.roll(p,-1,0)-p; n=np.stack([t[:,1],-t[:,0]],1)/np.linalg.norm(t,axis=1,keepdims=True); m=n+np.roll(n,1,0); return p+m/np.maximum((m*n).sum(1),.8)[:,None]*d
def taillamp(v,n):
    """distance to the edge of the red lens, arm towards the plate included (lamptrace.py)"""
    import lamptrace as LT
    x,y,z=v[:,0],v[:,1],v[:,2]; f=(y>262)&(x>95)&(z>104)&(z<192); d=np.full(len(v),99.); d[f]=LT.sdf(v[f]) if f.any() else 0; return d
OPEN=dict(
 grille=dict(s=both(flat(GRU,FRONT),flat(GRL,FRONT)),depth=9.,lat=.6),
 intake=dict(s=flat(INT,FRONT),depth=9.,lat=.6),
 exh=dict(s=flat(EXR,lambda v:v[:,1]>250),depth=24.,lat=.8),
 lamp=dict(s=headlamp,depth=3.2,lat=.5),
 tail=dict(s=taillamp,depth=3.,lat=-.2),
 wind=dict(s=flat(WF_,lambda v:(v[:,1]<60)&(v[:,2]>185)),depth=1.5,lat=.5),
 back=dict(s=flat(WR_,lambda v:(v[:,1]>150)&(v[:,2]>200)),depth=1.5,lat=.5),
 side=dict(s=both(*[flat(P,lambda v:v[:,0]>60,(1,2)) for P in (W1,W2,W3)]),depth=1.5,lat=.5))
# ---------------------------------------------------------------- mesh tools
_mg=np.array([(143.2,204.3),(147.5,205.2),(158,204.6),(166.5,202.6),(171.2,198.9),(172.4,194.3),(171.0,189.6),(166.8,185.9),(160.5,184.2),(154.2,184.4),(147.6,189.4),(143.6,196.4)])                       # glass of the mirror on its back (x,z)
MGL=np.concatenate([[(1-s)**2*(a+b)/2+2*s*(1-s)*b+s*s*(b+c)/2 for s in (0,.34,.67)] for a,b,c in zip(np.roll(_mg,1,0),_mg,np.roll(_mg,-1,0))])
def grad(fn,p,h=.7):
    g=np.zeros_like(p)
    for i in range(3): e=np.zeros(3); e[i]=h; a,b=p+e,p-e; g[:,i]=fn(np.abs(a[:,0]),a[:,1],a[:,2])-fn(np.abs(b[:,0]),b[:,1],b[:,2])
    return g/(2*h)
def unit(a): return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
def onto(fn,p,it=3,keepx=None):
    for _ in range(it): g=grad(fn,p); f=fn(np.abs(p[:,0]),p[:,1],p[:,2]); d=g*(f/np.maximum((g*g).sum(1),.15))[:,None]; d=np.clip(d,-2,2); p=p-d; p[:,0]=np.where(keepx,0,p[:,0]) if keepx is not None else p[:,0]
    return p
def clip(v,t,s):
    """keeps the part of the mesh where s<0; cuts the triangles on s=0. returns v, t, index pairs and weights so other data can follow"""
    s=np.where(np.abs(s)<1e-4,1e-4*np.where(s<0,-1,1),s); neg=s<0; cnt=neg[t].sum(1); full=t[cnt==3]; E={}; ia,ib,w=[],[],[]; n=len(v)
    def cut(a,b):
        k=(a,b) if a<b else (b,a)
        if k not in E: E[k]=n+len(ia); q=s[k[0]]/(s[k[0]]-s[k[1]]); ia.append(k[0]); ib.append(k[1]); w.append(q)
        return E[k]
    out=[]
    for tr in t[(cnt>0)&(cnt<3)]:
        a,b,c=tr; m=neg[tr]
        if m.sum()==1:
            while not neg[a]: a,b,c=b,c,a
            out.append((a,cut(a,b),cut(a,c)))
        else:
            while neg[a]: a,b,c=b,c,a
            p,q=cut(a,b),cut(a,c); out+= [(p,b,c),(p,c,q)]
    ia,ib,w=np.array(ia,int),np.array(ib,int),np.array(w); V=np.concatenate([v,v[ia]*(1-w)[:,None]+v[ib]*w[:,None]]) if len(ia) else v; T=np.concatenate([full,np.array(out,int).reshape(-1,3)]); u=np.unique(T); r=np.full(len(V),-1); r[u]=np.arange(len(u)); return V[u],r[T],u>=n
def loops(t,ok=None):
    """boundary lines (ordered lists of vertices, mesh on the left); ok = vertices that count"""
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); k={(a,b) for a,b in e.tolist()}; nx={}
    for a,b in e.tolist():
        if (b,a) not in k and (ok is None or (ok[a] and ok[b])): nx.setdefault(a,[]).append(b)
    out=[]
    while nx:
        a=next((i for i in nx if not any(i in q for q in nx.values())),next(iter(nx))); l=[a]
        while a in nx:
            b=nx[a].pop(); 
            if not nx[a]: del nx[a]
            if b==l[0]: l.append(b); break
            l.append(b); a=b
        out.append(l)
    return out
def weld(v,t,tol=1e-3):
    k=np.round(v/tol).astype(np.int64); _,i,r=np.unique(k,axis=0,return_index=True,return_inverse=True); t=r.reshape(-1)[t]; ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); return v[i],t[ok]
def wall(v,n,l,s,fn,depth,lat,bevel=.8):
    """side walls of an opening: from the border l of the bodywork inwards"""
    c=l[0]==l[-1]; i=np.array(l[:-1] if c else l); p=v[i]; nn=n[i]; g=grad2(lambda q:s(q,nn),p); mid=np.abs(p[:,0])<.02; nn=nn.copy(); nn[mid,0]=0; nn=unit(nn); g[mid,0]=0; g=g-(g*nn).sum(1,keepdims=True)*nn; g=unit(g); q=p-g*lat*0; r1=p-nn*bevel-g*lat; r2=p-nn*depth-g*(lat+.35); m=len(i); V=np.concatenate([p,r1,r2]); a=np.arange(m if c else m-1); b=(a+1)%m; T=[]
    for k in (0,1): T.append(np.stack([a+k*m,a+(k+1)*m,b+k*m],1)); T.append(np.stack([b+k*m,a+(k+1)*m,b+(k+1)*m],1))
    N=np.concatenate([unit(nn-g*.55),unit(nn*.35-g),-g]); return V,np.concatenate(T),N
def grad2(s,p,h=.6):
    o=np.zeros_like(p)
    for i in range(3): e=np.zeros(3); e[i]=h; o[:,i]=s(p+e)-s(p-e)
    return o/(2*h)
def dual(fn,lo,hi,h,lam=.04,gh=.22):
    """surface net with one point per cell, placed where the tangent planes of the cell meet: creases stay sharp and straight, plain marching cubes chop them into steps"""
    _,G=S.volume(fn,lo,hi,h); neg=G<0; sh=np.array(G.shape); lo=np.array(lo,float); nc=sh-1; key=lambda c:(c[:,0]*nc[1]+c[:,1])*nc[2]+c[:,2]; at=lambda p:fn(np.abs(p[:,0]),p[:,1],p[:,2]); PT,CE,QU=[],[],[]
    for d in range(3):
        E=np.eye(3,dtype=int); e=E[d]; u,w=[(1,2),(2,0),(0,1)][d]; I=np.argwhere(neg[tuple(slice(0,n-k) for n,k in zip(sh,e))]!=neg[tuple(slice(k,None) for k in e)]); I=I[(I[:,u]>0)&(I[:,w]>0)&(I[:,u]<sh[u]-1)&(I[:,w]<sh[w]-1)]; f0,f1=G[tuple(I.T)].astype(float),G[tuple((I+e).T)].astype(float); a,b=lo+I*h,lo+(I+e)*h; fa,fb=f0,f1
        for k in range(5): m=a+(b-a)*(np.clip(fa/(fa-fb),.02,.98) if k%2==0 else np.full(len(fa),.5))[:,None]; g=at(m); s=((g<0)==(fa<0)); a=np.where(s[:,None],m,a); fa=np.where(s,g,fa); b=np.where(s[:,None],b,m); fb=np.where(s,fb,g)
        PT.append(a+(b-a)*np.clip(fa/(fa-fb+1e-30),0,1)[:,None]); q=np.stack([key(I-E[u]-E[w]),key(I-E[w]),key(I),key(I-E[u])],1); CE.append(q); QU.append(np.where((f0<0)[:,None],q,q[:,::-1]))
    p,c,q=np.concatenate(PT),np.concatenate(CE),np.concatenate(QU); n=unit(grad(fn,p,gh)); cell,i=np.unique(c,return_inverse=True); i=i.reshape(-1,4); m=len(cell); N=np.zeros(m); M=np.zeros((m,3)); A=np.zeros((m,3,3)); r=np.zeros((m,3))
    for k in range(4): np.add.at(N,i[:,k],1); np.add.at(M,i[:,k],p)
    M/=N[:,None]
    for k in range(4): j=i[:,k]; np.add.at(A,j,n[:,:,None]*n[:,None,:]); np.add.at(r,j,n*((p-M[j])*n).sum(1)[:,None])
    v=M+np.linalg.solve(A+lam*np.eye(3)*np.sqrt(N)[:,None,None],r[...,None])[...,0]; c0=lo+h*np.stack([cell//(nc[1]*nc[2]),cell//nc[2]%nc[1],cell%nc[2]],1); v=np.clip(v,c0-.1*h,c0+1.1*h); q=np.searchsorted(cell,q)
    f=lambda a,b:np.abs(at((v[a]+v[b])/2)); s=f(q[:,0],q[:,2])<=f(q[:,1],q[:,3]); return v,np.concatenate([q[s][:,[0,1,2]],q[s][:,[0,2,3]],q[~s][:,[0,1,3]],q[~s][:,[1,2,3]]])            # each quad is split along the diagonal that lies on the surface
def bodywork(h=2.0):
    """fine half shell (x>=0) lying exactly on the shape, without the boot lip (lip.py)"""
    v,t=dual(S.bare,(-2*h,-372,12),(200,372,276),h); v,t,_=clip(v,t,-v[:,0]); 
    c=np.abs(v[:,0])<1e-3; f=np.abs(S.bare(np.abs(v[:,0]),v[:,1],v[:,2]))>.012; v[f]=onto(S.bare,v[f],2,c[f]); v[c,0]=0; return v,t
def nrm(v): n=unit(grad(S.bare,v)); n[np.abs(v[:,0])<.02,0]=0; return unit(n)
def arch_parts(bv,bt,nb,tol=.05):
    """lips and black lining of the wheel arches"""
    q=S.arches(*bv.T); ok=(np.abs(q)<tol)&(bv[:,0]>110); P=[]
    for l in loops(bt,ok):
        l=np.array(l)
        if len(l)<9: continue
        p=bv[l]; nn=nb[l]; c=np.where(p[:,1]<0,S.WF,S.WR); rad=unit(np.stack([np.zeros(len(p)),p[:,1]-c,np.maximum(p[:,2]-S.WZ,0)],1)); a=np.arange(len(l)-1); m=len(l); tx=np.array([1.,0,0])
        rows=[(p,unit(nn-rad*.3)),(p-nn*.55-rad*.45,unit(nn*.6-rad)),(p-tx*1.7-rad*.6,-rad),(np.maximum(p-tx*17.,[108,-999,-999]),-rad)]; T_=[]
        for k in range(3): T_+= [np.stack([a+k*m,a+(k+1)*m,a+1+k*m],1),np.stack([a+1+k*m,a+(k+1)*m,a+1+(k+1)*m],1)]
        V_=np.concatenate([x for x,_ in rows]); N_=np.concatenate([x for _,x in rows]); T_=np.concatenate(T_); f=np.cross(V_[T_[:,1]]-V_[T_[:,0]],V_[T_[:,2]]-V_[T_[:,0]]); T_=T_ if (f*N_[T_[:,0]]).sum()>0 else T_[:,::-1]; P.append((V_,T_,N_))
    for c in (S.WF,S.WR):                                                                                             # black lining of the wheel arch
        th=np.linspace(0,np.pi,25); zb=lambda q:float(S.BOT(q))+3.; yz=np.concatenate([[(c+72.,zb(c+74))],np.stack([c+72.*np.cos(th),S.WZ+72.*np.sin(th)],1),[(c-72.,zb(c-74))]]); m=len(yz); xo=ray('s',np.stack([c+(yz[:,0]-c)*1.02,np.maximum(yz[:,1],36)+1.],1))[:,0]-13; V_=np.concatenate([np.stack([xo,yz[:,0],yz[:,1]],1),np.stack([np.full(m,107.),yz[:,0],yz[:,1]],1),np.stack([np.full(m,107.),yz[:,0],yz[:,1]],1)]); a=np.arange(m-1); T_=np.concatenate([np.stack([a,a+1,a+m],1),np.stack([a+1,a+1+m,a+m],1),np.stack([np.full(m-2,2*m),2*m+1+a[:-1],2*m+2+a[:-1]],1)]); ce=np.array([107.,c,S.WZ]); N_=np.concatenate([unit((ce-V_[:2*m])*[0,1,1]),np.tile([1.,0,0],(m,1))]); f=np.cross(V_[T_[:,1]]-V_[T_[:,0]],V_[T_[:,2]]-V_[T_[:,0]]); b=(f*N_[T_[:,0]]).sum(1)<0; T_[b]=T_[b][:,::-1]; P.append((V_,T_,N_))
    off=np.cumsum([0]+[len(p[0]) for p in P]); return np.concatenate([p[0] for p in P]),np.concatenate([p[1]+q for p,q in zip(P,off)]),np.concatenate([p[2] for p in P])
def split(v,t):
    """bodywork with openings, the cut-out pieces and the walls"""
    cut={}; W={}; s=np.where(v[:,0]>107,S.arches(*v.T),99.); bv,bt,_=clip(v,t,-s); nb=nrm(bv); body=(bv,bt)
    W['arch']=arch_parts(bv,bt,nb)
    for k,o in OPEN.items():
        nb0=nrm(body[0]); s=o['s'](body[0],nb0); pv,pt,pn=clip(*body,s-.0); cut[k]=(pv,pt); bv,bt,new=clip(*body,-s); nb=nrm(bv); parts=[]; sb=np.abs(o['s'](bv,nb))
        for l in loops(bt,(sb<.7)&(new|(sb<.05))):
            if len(l)>5: parts.append(wall(bv,nb,l,o['s'],S.bare,o['depth'],o['lat']))
        if parts: off=np.cumsum([0]+[len(p[0]) for p in parts]); W[k]=(np.concatenate([p[0] for p in parts]),np.concatenate([p[1]+q for p,q in zip(parts,off)]),np.concatenate([p[2] for p in parts]))
        body=(bv,bt)
    return body,cut,W
def push(v,d):
    """moves a cut-out piece inwards (d>0) or outwards along the body"""
    n=unit(grad(S.bare,v)); n[np.abs(v[:,0])<1e-3,0]=0; n=unit(n); return v-n*d,n
if __name__=='__main__':
    import sys; h=float(sys.argv[1]) if len(sys.argv)>1 else 2.0; t0=time.time(); v,t=bodywork(h); body,cut,W=split(v,t); n=nrm(body[0])
    COL=dict(body=(.235,.215,.20),glass=(.17,.21,.26),lamp=(.28,.29,.34),tail=(.70,.13,.10),dark=(.09,.08,.075)); P=[(body[0],body[1],n,COL['body'],0)]
    for k in W: P.append((*W[k],COL['dark'],0))
    for k,c in cut.items():
        if k in('lamp','tail'): continue
        q,nn=push(c[0],OPEN[k]['depth']); P.append((q,c[1],nn,COL['glass'] if k in('wind','back','side') else COL.get(k,COL['dark']),1 if k=='tail' else 0))
    off=np.cumsum([0]+[len(p[0]) for p in P]); np.savez(B('parts_rough.npz'),v=np.concatenate([p[0] for p in P]).astype(F),t=np.concatenate([p[1]+o for p,o in zip(P,off)]).astype(np.int32),n=np.concatenate([p[2] for p in P]).astype(F),c=np.concatenate([np.tile(p[3],(len(p[0]),1)) for p in P]).astype(F),g=np.concatenate([np.full(len(p[0]),p[4]) for p in P]).astype(F))
    print('%.1f s'%(time.time()-t0),'body',len(body[0]),{k:(len(c[0]),len(W.get(k,([],))[0])) for k,c in cut.items()})

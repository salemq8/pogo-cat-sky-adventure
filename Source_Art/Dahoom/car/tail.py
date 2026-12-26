"""tail.py : the tail lamp, laid into its opening along the lines of lamptrace.py: a red lens with a rounded rim whose tones meet in clean edges like in the drawings,
and the bright bar standing on it. The arm towards the plate is a solid part of both (180 drawing). Everything is triangulated in the corner chart, where the lamp lies nearly flat."""
import numpy as np, car_shape as S, car_parts as P, lamptrace as LT
from car_shape import st,pdist
from car_parts import unit,grad
C=lambda *q:np.array(q)/255.
STR=np.array([1.3,1.])                                                                                  # the chart shortens the way round the corner
def conform(p,E,it=9):
    """Delaunay triangles that keep every edge of E: an edge that is missing is halved"""
    from scipy.spatial import Delaunay
    p=np.asarray(p,float); E=np.asarray(E,int)
    for _ in range(it):
        t=Delaunay(p*STR).simplices; n=len(p); k=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); k=np.unique(k[:,0]*n+k[:,1]); s=np.sort(E,1); bad=~np.isin(s[:,0]*n+s[:,1],k)
        if not bad.any(): break
        m=E[bad]; j=n+np.arange(len(m)); p=np.concatenate([p,(p[m[:,0]]+p[m[:,1]])/2]); E=np.concatenate([E[~bad],np.stack([m[:,0],j],1),np.stack([j,m[:,1]],1)])
    a=p[t[:,1]]-p[t[:,0]]; b=p[t[:,2]]-p[t[:,0]]; w=a[:,0]*b[:,1]-a[:,1]*b[:,0]; t=t[np.abs(w)>1e-6]; w=w[np.abs(w)>1e-6]; t[w<0]=t[w<0][:,::-1]; return p,t
def join(L,tol=.28):
    """points and edges of several lines, (chart places, closed); places closer than tol become one"""
    from scipy.spatial import cKDTree
    p=np.concatenate([q for q,_ in L]); o=0; E=[]
    for q,c in L: i=np.arange(len(q))+o; E.append(np.stack([i,np.roll(i,-1)],1)[:len(q) if c else -1]); o+=len(q)
    r=np.arange(len(p))
    for a,b in sorted(cKDTree(p*STR).query_pairs(tol)): r[b]=min(r[b],r[a])
    r=r[r]; E=r[np.concatenate(E)]; E=E[E[:,0]!=E[:,1]]; u,k=np.unique(r,return_inverse=True); j=np.zeros(len(p),int); j[r]=k; return p[u],np.unique(np.sort(np.searchsorted(u,E),1),axis=0)
def even(q,R,step,close=True):
    """the line divided evenly in space, closer together where it bends"""
    q=np.concatenate([q,q[:1]]) if close else q; x=LT.to3(q,R); d=np.diff(x,axis=0); w=np.linalg.norm(d,axis=1)
    if close: u=d/(w[:,None]+1e-9); b=np.arccos(np.clip((u*np.roll(u,-1,0)).sum(1),-1,1)); b=np.convolve(np.concatenate([b[-6:],b,b[:6]]),np.ones(7)/7,'same')[6:-6]; w=w*(1+np.minimum(b/.05,1.6))/1.35
    s=np.concatenate([[0],np.cumsum(w)]); n=max(int(round(s[-1]/step)),6 if close else 1); t=np.linspace(0,s[-1],n+1)[:-1 if close else None]; return np.stack([np.interp(t,s,q[:,i]) for i in (0,1)],1)
def seat(q,R):
    p=LT.to3(q,R); n=unit(grad(S.bare,p,1.2)); return p,n
# tones read in the drawings: (view,u,v,colour); between them they run softly. top: above the bar, right: beside the plate, under: below and in front of the bar, dark: the dark tone along the lower edge, arm: above the bar of the arm
TONE=dict(top=[('225',409,185,(156,44,43)),('225',430,186,(156,44,42)),('225',442,187.6,(150,41,39)),('225',450,189.5,(158,42,38)),('180',146,181,(164,48,46)),('225',456,193,(156,32,29))],
 arm=[('180',152,181.5,(126,39,34)),('180',157,183,(122,34,30)),('180',165,184.6,(124,29,26)),('180',175,186.6,(123,24,24)),('180',183,189,(130,22,23)),('180',188,192,(152,21,25)),('180',191.5,196,(140,16,20)),('180',186,197.4,(122,15,18))],
 right=[('180',175,197,(106,17,19)),('180',166,196.5,(120,20,18)),('180',160,197,(135,21,19)),('225',461,215,(141,21,19)),('225',464,225,(130,25,20)),('225',466,235,(123,24,20)),('225',469,250,(116,17,17)),('225',471,260,(116,16,16)),('225',472,270,(98,14,14)),('225',466,272,(98,14,13))],
 under=[('225',409,190,(84,19,20)),('225',416,194,(92,23,21)),('225',424,196.5,(104,22,21)),('225',432,197.6,(117,23,22)),('225',440,199.6,(129,24,22)),('225',445,205,(129,23,20)),('225',448,218,(122,22,20)),('225',451,232,(116,22,19)),('225',455,252,(110,21,20)),('225',457,262,(108,17,16)),('225',461,269,(108,13,13))],
 dark=[('225',434,204,(65,17,15)),('225',440,220,(60,17,15)),('225',446,240,(60,15,13)),('225',454,264,(59,13,13))])
def tones(q,R):
    """colour of a place for each region"""
    from pts import cast; from car_parts import ray
    o={}
    for k,L in TONE.items():
        a=np.array([l[1:3] for l in L],float); v=np.array([l[0] for l in L]); c=np.array([l[3] for l in L],float)/255.; w=np.zeros((len(L),2)); m=v=='225'; w[m]=LT.chart(cast('225',a[m],fn=S.bare)); 
        if (~m).any(): w[~m]=LT.chart(ray('r',np.stack([(374-a[~m,0])/1.521,(447.5-a[~m,1])/1.521],1)))
        d=(((q[:,None]-w[None])*STR)**2).sum(-1); d=np.exp(-(d-d.min(1,keepdims=True))/(2*5.5**2)); o[k]=(d[...,None]*c[None]).sum(1)/d.sum(1)[:,None]
    return o
def cuts(o):
    """border lines of the tones: the dark tone; the corner against the arm (180); joint of the bar of the arm; middle line of the bar (not a border) from tip to tip"""
    from car_parts import ray
    r=lambda *p:LT.chart(ray('r',np.array([((374-u)/1.521,(447.5-v)/1.521) for u,v in p]))); G=o['bar']<0; s=LT.S0+LT.DS*np.arange(LT.NS); z=LT.Z0+LT.DS*np.arange(LT.NZ)
    arm=[(s[i],z[G[i]].mean()) for i in range(LT.NS-1,-1,-3) if G[i].any() and s[i]>-112.]; up=[(s[G[:,j]].mean(),z[j]) for j in range(LT.NZ-1,-1,-4) if G[:,j].any() and z[j]<158.]; mid=np.array([(arm[0][0]+9.,arm[0][1]+3.2)]+arm[1:]+[(-120.5,171.),(-126.5,166.)]+up[:-1]+[(up[-1][0]-2.2,up[-1][1]-8.)])
    return dict(dark=o['dark_q'][::3],top=np.array([(-123.5,186.),(-126.4,178.),(-128.2,173.5),(-130.,169.)]),joint=r((150.6,176.),(151.6,182.),(153.2,187.),(155.2,191.),(158.4,197.)),mid=mid,axis=r((150.,186.),(158,189.2),(170,191.3),(180,193.),(188,195.7),(196,198.6)))
def side(L,q):
    """signed distance to an open line in the chart, positive on its left"""
    d=np.full(len(q),1e9); o=np.zeros(len(q))
    for a,b in zip(L[:-1],L[1:]): e=b-a; w=q-a; t=np.clip((w@e)/(e@e),0,1); r=np.linalg.norm(w-e*t[:,None],axis=1); m=r<d-1e-9; d=np.where(m,r,d); o=np.where(m,np.sign(e[0]*w[:,1]-e[1]*w[:,0]),o)
    return d*o
def inside(L,pts): return pdist(L,pts[:,0],pts[:,1])<0
def outward(V,t,n):
    """every triangle turned so that its front looks away from the car like its normals: the game does not draw backs"""
    t=np.array(t); s=(np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]])*n[t].mean(1)).sum(1)<0; t[s]=t[s][:,::-1]; return t
def build(Part):
    o=LT.lamp(); R,D,B=o['R'],o['lens'],o['bar']; L,A=Part(),Part(); cu=cuts(o); lv=lambda G,v,s:even(LT.level(G,v,.4,1.),R,s); seg=lambda q,G,v:q[LT.look(G,q)<v]
    # ---------------- the lens
    rim=[(-.30,-1.15,1.8),(-1.05,-.10,1.8),(-1.9,.16,2.6)]; rows=[lv(D,d,s) for d,_,s in rim]; b0,b1=lv(B,0.,1.7),lv(B,.62,2.1); dk=even(seg(even(cu['dark'],R,.5,False),D,-.32),R,1.7,False); tp=even(seg(even(cu['top'],R,.5,False),D,-.32),R,1.5,False); tp=tp[LT.look(B,tp)>-.1]
    g=np.stack(np.meshgrid(np.arange(-172,-85,2.6),np.arange(100,196,3.4),indexing='ij'),-1).reshape(-1,2); g=g[(LT.look(D,g)<-3.)&(LT.look(B,g)>1.7)]; k=np.array([np.min(np.linalg.norm((dk-a)*STR,axis=1))>1.3 for a in g]) if len(g) else np.zeros(0,bool); p,E=join([(q,True) for q in rows]+[(b0,True),(b1,True),(dk,False),(tp,False)]); p=np.concatenate([p,g[k]]); p,t=conform(p,E); c=p[t].mean(1); t=t[inside(rows[0],c)&~inside(b0,c)]; c=p[t].mean(1)
    dp=np.concatenate([o['dark_q'],[(-112,90),(-60,90),(-60,o['dark_q'][0,1])]]); ln=cu['top']; back=c[:,0]<np.interp(c[:,1],ln[::-1,1],ln[::-1,0]); reg=np.where(inside(dp,c),2,np.where(back,1,0))
    T=tones(p,R); dl,db=LT.look(D,p),LT.look(B,p); q,n=seat(p,R); h=np.interp(-dl,[.30,1.05,1.9,2.6],[-1.15,-.10,.16,.24]); V=q+n*h[:,None]; upr=st(2.2,-2.2,side(cu['mid'],p))[:,None]; upp=st(1.6,-1.6,side(cu['axis'],p))[:,None]
    for k in range(3):
        f=t[reg==k]
        if not len(f): continue
        i,j=np.unique(f,return_inverse=True); j=j.reshape(-1,3); w=T['dark'][i] if k==2 else T['under'][i]*(1-upr[i])+(T['arm' if k else 'top'][i]*upp[i]+T['right'][i]*(1-upp[i]))*upr[i]; e=np.clip(1-db[i]/.62,0,1)[:,None]; w=w*(1-e)+C(118,13,11)*e if k<2 else w; w=w*np.interp(-dl[i],[.3,1.05],[.80,1.])[:,None]; L.add(V[i],outward(V[i],j,n[i]),w,n=n[i],g=.55)
    # sides of the lens down into its bed
    q0=rows[0]; x,nn=seat(q0,R); m=len(q0); i=np.arange(m); j=(i+1)%m; e=.3; dg=unit(np.stack([LT.look(D,q0+[e,0])-LT.look(D,q0-[e,0]),LT.look(D,q0+[0,e])-LT.look(D,q0-[0,e])],1))/STR; y1,n1=seat(q0+dg*2.6,R); W=np.concatenate([x-nn*1.15,y1-n1*.2])         # the foot lies close under the bodywork all round, so that no flat look from behind gets through, not even at the pointed ends
    F=np.concatenate([np.stack([i,j,i+m],1),np.stack([j,j+m,i+m],1)]); No=np.tile(unit(nn+(y1-x)*.1),(2,1)); L.add(W,outward(W,F,No),np.repeat([C(24,10,9),C(13,11,10)],m,0),n=No,g=.3)
    # ---------------- the bar: upright sides, a small bevel, a flat top
    b2=lv(B,-.55,2.1); jt=even(seg(even(cu['joint'],R,.5,False),B,-.0),R,1.4,False); p,E=join([(b0,True),(b2,True),(jt,False)]); p,t=conform(p,E); c=p[t].mean(1); k=inside(b0,c); t,c=t[k],c[k]; q,n=seat(p,R); db=LT.look(B,p); h=np.interp(-db,[0,.55],[.52,.80]); V=q+n*h[:,None]; ln=cu['joint']; arm=(c[:,0]<np.interp(c[:,1],ln[::-1,1],ln[::-1,0]))&(c[:,1]>ln[-1,1]); up,ar=C(251,89,61),C(250,72,50)
    for f,co in ((t[~arm],up),(t[arm],ar)):
        i,j=np.unique(f,return_inverse=True); w=np.tile(co,(len(i),1)); s=np.clip(1+db[i]/.55,0,1)[:,None]; A.add(V[i],outward(V[i],j.reshape(-1,3),n[i]),w*(1-.14*s),n=n[i],g=1.)
    x,nn=seat(b0,R); m=len(b0); i=np.arange(m); j=(i+1)%m; tg=unit(np.roll(x,-1,0)-np.roll(x,1,0)); out=np.cross(tg,nn); ce=inside(b0,b0+LT.chart(out)*.2); out[ce]*=-1; W=np.concatenate([x+nn*.52,x+nn*.10]); F=np.concatenate([np.stack([i,j,i+m],1),np.stack([j,j+m,i+m],1)]); e=np.cross(W[F[:,1]]-W[F[:,0]],W[F[:,2]]-W[F[:,0]]); No=np.concatenate([out,out]); s=(e*No[F].mean(1)).sum(1)<0; F[s]=F[s][:,::-1]; A.add(W,F,np.concatenate([np.tile(C(214,56,38),(m,1)),np.tile(C(150,26,20),(m,1))]),n=No,g=1.)
    return L,A
if __name__=='__main__':
    import time; from car_more import Part; t0=time.time(); L,A=build(Part); print('%.1f s'%(time.time()-t0),[len(k.mesh()[1]) for k in (L,A)]); d={}
    for k,p in (('l',L),('b',A)):
        for a,b in zip('vtncg',p.mesh()): d[k+'_'+a]=b
    np.savez(S.B('tail_try.npz'),**d)

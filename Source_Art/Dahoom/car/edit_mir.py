"""one-off (do not run again): clean reflections in the side windows, the mirror drawn once over all its sides, new door handles"""
def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:100]); return s.replace(a,b)
s=open('car_build.py',encoding='utf8').read()
s=r(s,"def glass(p,kind):\n    x,y,z=p.T\n",'''_LF=np.array([3.975619920814072e-06,0.0016257664833081006,-0.3261992991043957,163.5388980238032]); _LR=np.array([5.1283542123952716e-06,0.0026432097091161942,-0.17706511347300471,152.5605514678611])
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
''')
s=r(s,"    return pick('g_side',387.2+y,376.5-z)\n","    return panes(y,z)\n")
i=s.index("def mirror_paint(p,n,kind):"); j=s.index("def relook(")
s=s[:i]+'''def mirror_paint(p,n,kind):
    """the mirror drawn once round its housing: s runs from the inner front edge to the rear outer edge, h from the foot to the top (both read in the 000, 270 and 315 drawings)"""
    x,y,z=p.T; h=(z-177.6)/30.6; s=.5*np.clip((x-137)/41,0,1)+.5*np.clip((y+81)/38,0,1)*st(160,174,x); g=lambda *k:np.array(k,float); mix=lambda c,d,w:c*(1-w[:,None])+d*w[:,None]; aa=lambda d:np.clip(d/.013+.5,0,1)
    hb=.415+.285*s**1.15; hl=.335+.105*s**1.3; w=.036*(1-.45*s)*st(1.02,.9,s)
    c=g(37.,34.,32.)+(g(46.,43.,41.)-g(37.,34.,32.))*s[:,None]; k=st(hb,hb+.42,h); lt=g(62.,57.5,55.)+(g(74.,68.,66.)-g(62.,57.5,55.))*np.clip(.55*s+.45*k,0,1)[:,None]; lt=mix(lt,g(88.,82.,79.),st(.80,.915,h-.03*s)*.95); c=mix(c,lt,aa(h-hb))
    lo=g(31.,28.5,27.)+(g(24.,21.5,20.)-g(31.,28.5,27.))*st(hl,hl-.2,h)[:,None]; c=mix(c,lo,aa(hl-h)); c=mix(c,g(11.,9.,8.),aa(w*.5-np.abs(h-hl)+.0)); c=mix(c,g(11.,9.,8.),st(.10,.0,h))
    if kind==8: d=pdist(P.MGL,x,z); c=np.where((d>0)[:,None],np.array([33.,30.,28.]),pick('m_rear',374+1.521*(133+(x-134)*(169.8-133)/(178.4-134)),447.5-1.521*(211.4-(208.2-z)*(211.4-182.3)/(208.2-178.3)))); e=np.clip(1-np.abs(d-1.6)/2.2,0,1); e=np.clip(e*2.2,0,1); c=c*(1-e)[:,None]+INK*e[:,None]
    low=st(-.35,-.75,n[:,2]); return c*(1-low)[:,None]+np.array([15.,13.,12.])*low[:,None]
'''+s[j:]
open('car_build.py','w',encoding='utf8',newline='').write(s)
m=open('car_more.py',encoding='utf8').read()
i=m.index("    # handles\n"); j=m.index("def blobs():")
m=m[:i]+'''    # handles
    for yc,zc in ((16.6,159.9),(160.9,162.6)): grip(D,yc,zc)
    return D,L,Z
def grip(part,yc,zc,hl=16.4,hh=3.2):
    """door handle as drawn: a flat bar, light above and dark below, standing in front of a black surround with a deep shadow under it"""
    R=lambda a,b,c,d,r:ccw(dense(rounded(np.array([(yc+a,zc+b),(yc+c,zc+b),(yc+c,zc+d),(yc+a,zc+d)],float),r,5),7.)); K=C(14,12,11)
    slab(part,R(-hl-2.6,-hh-3.7,hl+2.6,hh+2.3,5.6),'side',1.9,-1.4,K,K,bevel=.7,step=40.)
    o=R(-hl,-hh,hl,hh,2.7); zb=zc-.25; cut=lambda f:ccw(np.array([q for q in _clipz(o,zb,f)]))
    slab(part,cut(1),'side',4.3,1.4,C(68,63,60),C(52,48,45),bevel=.85,step=40.); slab(part,cut(-1),'side',4.1,1.4,C(36,33,31),C(18,16,15),bevel=.5,step=40.)
def _clipz(o,zb,f):
    r=[]
    for a,b in zip(o,np.roll(o,-1,0)):
        A,B=(a[1]-zb)*f,(b[1]-zb)*f
        if A>=0: r.append(a)
        if A*B<0: r.append(a+(b-a)*A/(A-B))
    return r
'''+m[j:]
open('car_more.py','w',encoding='utf8',newline='').write(m)

def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:80]); return s.replace(a,b)
m=open('car_more.py',encoding='utf8').read()
i=m.index("    side=[(29.8,50.4,TI)"); j=m.index("; W2=[(a,r) for a,r,_ in side]")
m=m[:i]+"    side=[(29.8,50.2,TI),(31.4,51.0,TI),(33.4,51.9,C(30,27,25)),(35.6,53.2,TL),(37.3,55.6,TH),(37.4,57.6,TH),(36.8,59.0,TL),(36.2,59.9,C(26,23,22)),(34.6,62.6,C(20,17,16)),(31.8,65.6,C(22,19,18)),(28.4,66.8,TR_)]"+m[j:]
i=m.index("    lathe(W,[(28.5,50.6),(30.4,50.0)"); j=m.index("ang=45.);",i)
m=m[:i]+"    lathe(W,[(28.4,50.6),(30.0,50.1),(30.9,48.9),(30.4,47.4),(28.8,46.4),(25.4,45.4),(21.6,44.8),(20.2,44.6),(6.0,44.2),(-6.,44.)],seg,[TI,C(16,14,13),C(27,24,23),C(46,43,41),C(41,38,36),C(37,34,32),C(28,25,24),C(8,6,6),C(8,6,6),C(7,5,5)],"+m[j:]
open('car_more.py','w',encoding='utf8',newline='').write(m)
c=open('car_build.py',encoding='utf8').read()
c=r(c,"def glass(p,kind):",'''LEAF=np.array([(56,86.),(44,93),(32,95.6),(20,96.9),(8,97),(2.2,96.3),(4.2,92.8),(11,89.4),(24,87.4),(40,86.4)])                      # light facet on the rear corner; both in corner coordinates (a,z), read in the rear, side and 225 drawings
WTOP=pc([(-60,76.2),(-23,76.8),(-12.5,76.3),(-8,73.6),(1,62),(8.7,56.2),(25,52.6),(41.4,49),(50,44.6),(57.6,40),(70,34)]); WLOW=pc([(-60,71.2),(-23,71.9),(-14,71.4),(-9.6,68.2),(-.5,55.5),(8,46.2),(12.6,43.8),(25,41.4),(38,39.4),(50,38),(57.6,37.4),(70,34)])
SEAM_=np.array([(118.6,161.),(120.6,163.2),(124.6,164.0),(128.,164.2)])
def pline(P,a,b):
    d=np.full(a.shape,1e9)
    for (x0,y0),(x1,y1) in zip(P[:-1],P[1:]): ex,ey=x1-x0,y1-y0; t=np.clip(((a-x0)*ex+(b-y0)*ey)/(ex*ex+ey*ey+1e-12),0,1); d=np.minimum(d,np.hypot(a-x0-ex*t,b-y0-ey*t))
    return d
def corner_rear(p,n,out):
    """the rear corner: the two drawings show the same facet and the same lip at slightly different places, so here they are drawn once"""
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; near=lambda s,w,aa=.55:np.clip((w-s)/aa+.5,0,1)[:,None]; q=(y>280)&(x>100)&(z<200)
    if not q.any(): return out
    o=out[q]; X,Y,Z=x[q],y[q],z[q]; a=P.flatten('r',np.stack([X,Y,Z],1))[:,0]; W=st(-9,-3,a)*st(284,291,Y)*st(112,105,Z); base=np.array([33.,30.,28.])+(np.array([41.,37.,35.])-[33.,30.,28.])*st(52,104,Z)[:,None]; t,l=WTOP(a),WLOW(a); sl=np.sqrt(1+np.minimum(((WTOP(a+.5)-WTOP(a-.5)))**2,4)); c=base
    lf=near(pdist(LEAF,a,Z),0.); c=c*(1-lf)+np.array([55.,51.,48.])*lf
    f=near((np.maximum(Z-t,l-Z))/sl,0.); lt=np.array([50.,46.,44.])+np.array([14.,13.,12.])*st(.45,1.,(Z-l)/np.maximum(t-l,1))[:,None]; low=st(l-.5,l-4.5,Z)[:,None]; c=c*(1-low)+np.array([14.,12.,11.])*low; c=c*(1-f)+lt*f; ln=near(np.abs(Z-t-1.5)/sl,1.5); c=c*(1-ln)+INK*ln
    o=o*(1-W[:,None])+c*W[:,None]
    g=(pdist(P.TLR_,X,Z)<5.5)&(X<142)&(Z<174)&(Y>300); d=np.maximum(P.taillamp(np.stack([X,Y,Z],1),n[q]),0); k=np.where(g&(d>1.4),st(6.,4.,pdist(P.TLR_,X,Z)),0)[:,None]; o=o*(1-k)+np.array([46.,42.,40.])*k; s=near(pline(SEAM_,X,Z),1.1)*g[:,None]; o=o*(1-s)+INK*s
    out=out.copy(); out[q]=o; return out
def glass(p,kind):''')
c=r(c,"rear=pick('rear',374+1.521*x,447.5-1.521*z); roof=","rear=pick('rear',374+1.521*x,447.5-1.521*z); xf=x-st(150,177,x)*5*st(50,42,z); front=pick('front',385.5+1.521*xf,447-1.521*zf); roof=")
c=r(c,"    a=np.zeros(len(p)); near=lambda s,w,aa=.55:np.clip((w-s)/aa+.5,0,1)\n","    out=corner_rear(p,n,out); a=np.zeros(len(p)); near=lambda s,w,aa=.55:np.clip((w-s)/aa+.5,0,1)\n")
c=r(c,"from car_shape import pdist, st, sym","from car_shape import pdist, st, sym, pc")
open('car_build.py','w',encoding='utf8',newline='').write(c)

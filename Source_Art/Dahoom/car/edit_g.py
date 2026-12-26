def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:80]); return s.replace(a,b)
p=open('car_parts.py',encoding='utf8').read()
p=r(p,"b=where_((n[:,0]>.12)&(v[:,1]<335),","b=where_((n[:,0]>.12)&(v[:,1]<335)&(v[:,0]>136),")
p=r(p,"b=where_((n[:,0]>.12)&(v[:,1]<342),","b=where_((n[:,0]>.12)&(v[:,1]<342)&(v[:,0]>136),")
open('car_parts.py','w',encoding='utf8',newline='').write(p)
m=open('car_more.py',encoding='utf8').read()
m=r(m,"pr=np.array([(Y(57.)-3,57.6),(Y(55.)+.6,57.),(357.6,52.),(356.6,45.),(354.6,38.),(351.,33.2),(346.,32.6),(Y(36.)-9,32.8)])","pr=np.array([(Y(57.)-3,57.6),(Y(56.)+.9,57.),(Y(52.)+2.,52.),(Y(45.)+2.8,45.),(Y(39.)+3.2,38.6),(Y(36.)+2.4,34.),(Y(36.)-2.5,32.6),(Y(36.)-9,32.8)])")
open('car_more.py','w',encoding='utf8',newline='').write(m)
c=open('car_build.py',encoding='utf8').read()
i=c.index("    g=(pdist(P.TLR0,X,Z)<5.5)"); j=c.index("    w=2.2+7.6*st(126,107,Z);")
c=c[:i]+"""    pn=np.stack([X,Y,Z],1); d=np.maximum(P.taillamp(pn,n[q]),0); ax,ay=np.abs(n[q][:,0])**6,np.maximum(n[q][:,1],0)**6; T=(pick('side_t',387.2+Y,376.5-Z,1)*ax[:,None]+pick('rear_t',374+1.521*X,447.5-1.521*Z,1)*ay[:,None])/(ax+ay+1e-9)[:,None]
    e=np.minimum(np.where(ay>ax,pdist(P.TLR0,X,Z),99.),np.where(ax>=ay,pdist(P.TLS_,Y,Z),99.)); e=np.minimum(e,d); k=(st(6.6,4.6,e)*(d>.6))[:,None]; o=o*(1-k)+T*k; s=near(pline(SEAM_,X,Z),1.1)*((ay>ax)&(X<130))[:,None]; o=o*(1-s)+INK*s
"""+c[j:]
c=r(c,"*st(-20,-12,a)*st(24,15,a)*(Z<126)*(Z>98))[:,None]; o=o*(1-b)+np.array([54.,50.,47.])*b","*st(-20,-12,a)*st(17,4,a)*(Z<126)*(Z>98))[:,None]; o=o*(1-b)+np.array([50.,46.,43.])*b")
open('car_build.py','w',encoding='utf8',newline='').write(c)

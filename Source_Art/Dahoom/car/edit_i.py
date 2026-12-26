def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:80]); return s.replace(a,b)
c=open('car_build.py',encoding='utf8').read()
c=r(c,"ins&=lb==0;","ins&=lb<=1;")
c=r(c,"    for nm,w in (('grille',1.5),","    a=np.maximum(a,near(np.maximum(pdist(P.W2,y,z),pdist(P.W3,y,z)),4.2)*sd)\n    for nm,w in (('grille',1.5),")
open('car_build.py','w',encoding='utf8',newline='').write(c)

import re
def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
m=open('car_more.py',encoding='utf8').read()
m=r(m,"(163.4,150.5)])\nDRLS","(164.2,154.6)])\nDRLS"); m=r(m,"DRLF=np.array([(164.5,151.5),(166.3,143)","DRLF=np.array([(165.6,154.6),(166.3,143)")
i=m.index("    a=pline2(np.array([(155,51.)"); j=m.index("def pline2(P,a,b):"); m=m[:i]+"    part.add(v,t,C(255,255,255),n=n,g=np.full(len(v),1.)); return f\n"+m[j:]
m=r(m,"pdist(DRLS,np.ravel(y),np.ravel(z)),2.4)","pdist(DRLS,np.ravel(y),np.ravel(z)),1.8)")
m=r(m,"def blade(part,h=1.1):","def blade(part,rim,h=1.1):")
m=r(m,"    part.add(v,t,C(255,255,255),n=n,g=np.full(len(v),1.)); return f\n","""    part.add(v,t,C(255,255,255),n=n,g=np.full(len(v),1.))
    w=v+n*.55+np.array([-.95,.95,0]); ok=S.solid0(*w.T)>-4.; q=t[ok[t].all(1)]; rim.add(w,q,C(132,134,146),n=n)                              # thin grey frame behind it
""")
m=r(m,"blade(A)","blade(A,D)")
m=r(m,"    for q,k in ((PL1,2.3),(PL2,.8)): raised(D,v,t,n,inside(f(q),k),-1.9,-3.4,C(55,58,68),C(28,29,35))","    for q,k in ((PL1,1.),(PL2,.8)): raised(D,v,t,n,np.maximum(inside(f(q),k),v[:,1]+291.),-1.35,-3.4,C(55,58,68),C(28,29,35))")
m=r(m,"raised(D,v,t,n,inside(f(q)-.45),-1.2,-2.,C(118,121,132),C(50,52,60)); raised(A,v,t,n,inside(f(q)+.25),-.7,-1.4,","raised(D,v,t,n,inside(f(q)-.45),-.95,-2.,C(118,121,132),C(50,52,60)); raised(A,v,t,n,inside(f(q)+.25),-.5,-1.4,")
open('car_more.py','w',encoding='utf8',newline='').write(m)
# opening of the lamp: its outer edge follows the light bar of the side drawing, 2.3 units behind it
p=open('car_parts.py',encoding='utf8').read()
import numpy as np, car_parts as P
DS=np.array([(53.4,-316.8),(54.2,-316.8),(75,-315.2),(90,-313),(100,-311),(111,-309.3),(124.5,-305.2),(131.5,-302),(136,-297.8),(141,-290.8)]); rows=[]
for z,_,o in P.BAR: q=P.ray('s',[(np.interp(z,DS[:,0],DS[:,1])+2.3,z)]); rows.append((float(z),-9.,round(float(P.flatten('f',q)[0,0]),2),o+3.3))
print([(a,b,c) for a,b,c,_ in rows],'old',[round(d,1) for *_,d in rows])
p=r(p,"a=strip('f',v,[(z,-9.,o+3.3) for z,_,o in BAR],48.8,138.)","a=strip('f',v,%r,49.6,138.)"%[(a,b,c) for a,b,c,_ in rows])
p=r(p,"(-300.4,128.4),(-295.2,133.8),(-287.4,138.4),(-276.4,143.6),(-263,150.8))","(-302.6,130.4),(-297.,135.2),(-289.2,139.9),(-278.2,145.1),(-264.8,152.2))")
open('car_parts.py','w',encoding='utf8',newline='').write(p)
c=open('car_build.py',encoding='utf8').read()
c=r(c,"*st(-95.5,-98.5,Y+0*Z); off=mix(o,off,W)","*np.where(Z>176,st(-95.5,-98.5,Y),st(-119.4,-121,Y)); off=mix(o,off,W)")
c=r(c,"d=pline(np.array([(-98.5,163.5),(-99.6,169.5),(-104.5,172.),(-111.1,173.7)]),Y,Z); r=mix(r,INK,np.clip((1.-d)/.55+.5,0,1)*(X>143)*(Z>164))","d=pline(np.array([(-121,147),(-121,157),(-120.6,164),(-119.4,169.4),(-116.4,173.4),(-111.4,177.),(-98,185.)]),Y,Z); r=mix(r,INK,np.clip((1.-d)/.55+.5,0,1)*(X>138)*st(148,151,Z))")
open('car_build.py','w',encoding='utf8',newline='').write(c); print('ok')

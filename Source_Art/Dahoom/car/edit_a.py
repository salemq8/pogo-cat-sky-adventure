import re
# ------------------------------------------------ mirror shape from its front and side outlines
s=open('car_shape.py',encoding='utf8').read(); a=s.index("def mirror(x,y,z):"); b=s.index("def fin(x,y,z):")
new='''MZ=lambda z:208.2-(212.5-z)*.93
MF=np.array([(136.1,MZ(199.5)),(136.8,MZ(206.1)),(138.4,MZ(210.5)),(142.3,MZ(212.3)),(150,MZ(212.5)),(160,MZ(211.8)),(168.0,MZ(211)),(173.2,MZ(209.4)),(176.9,MZ(206.1)),(178.4,MZ(201.1)),(177.9,MZ(195.1)),(175.2,MZ(189.5)),(170.8,MZ(185.1)),(162.4,MZ(182.3)),(151.1,MZ(180.1)),(141,MZ(180.1)),(134,MZ(187))])   # outline seen from the front (x,z)
MS=np.array([(-87.9,184.5),(-87.4,193.6),(-83.4,202.6),(-75.6,207.2),(-62,208.2),(-48.4,207.8),(-42.0,203.8),(-39.8,195.0),(-40.9,185.6),(-46.2,179.6),(-66.9,178.0),(-84,178.6)])                                                                    # outline seen from the side (y,z)
def mirror(x,y,z):
    t=np.clip((x-137)/42,0,1); r=8.; w=st(-52,-80,y); a=pdist(MF,x,z)+r; b=pdist(MS,y-9.*t**2*w,z)+r; f=np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r; f=smax(f,y+41.6+.10*(z-196),2.5)                                 # housing with a flat back
    e=smax(smax(np.abs(z-(181.2+.02*(x-150)))-3.9,smax(-93.6+12*np.clip((x-150)/28,0,1)-y,y+46.,7.),4.),smax(x-172.,118.-x,6.),5.); return smin(f,e,2.)
'''
s=s[:a]+new+s[b:]; open('car_shape.py','w',encoding='utf8',newline='').write(s)
# ------------------------------------------------ wheels: darker inside, even spokes, slim calipers
m=open('car_more.py',encoding='utf8').read()
def r(a,b,n=1):
    global m; assert m.count(a)==n,(m.count(a),a[:60]); m=m.replace(a,b)
r("RM,RL=C(47,43,41),C(64,59,56)","RM,RL=C(36,33,31),C(50,46,44)")
r("[TI,C(40,37,35),RL,RM,C(36,33,31),C(27,24,23),C(20,18,17),C(12,10,9)],ang=45.)","[TI,C(30,27,25),RL,RM,C(25,22,21),C(17,15,14),C(13,11,10),C(9,7,6)],ang=45.)")
r("lathe(W,[(3.0,36.),(6.4,36.),(6.4,16.),(3.,15.)],44,[C(30,27,26),C(52,48,46),C(46,43,41),C(18,16,15)],ang=30.)","lathe(W,[(3.0,33.4),(6.2,33.4),(6.4,32.6),(6.4,17.),(3.,15.)],44,[C(16,14,13),C(26,24,23),C(47,45,43),C(43,41,39),C(14,12,11)],ang=30.)")
r("wd=pc([(9,6.6),(14,5.6),(24,5.4),(36,6.6),(44,8.4),(47.4,9.8)])","wd=pc([(9,7.0),(14,6.5),(24,6.4),(36,6.9),(44,7.6),(47.4,8.6)])")
r("(-w-.5,-d,C(16,14,13)),(-w,-b,C(40,37,35)),(-w+b,0,C(66,61,58)),(w-b,0,C(48,45,42)),(w,-b,C(34,31,29)),(w+.5,-d,C(14,12,11))","(-w-.5,-d,C(11,9,8)),(-w,-b,C(33,30,28)),(-w+b,0,C(64,60,57)),(w-b,0,C(47,43,41)),(w,-b,C(30,27,25)),(w+.5,-d,C(10,8,7))")
r("[C(14,12,11),C(34,31,29),C(46,42,40),C(40,37,35),C(14,12,11),C(16,14,13),C(58,54,51),C(72,67,64),C(66,62,59),C(24,21,20),C(140,135,130),C(166,161,155),C(158,153,147)]","[C(10,8,8),C(24,21,20),C(34,31,29),C(28,25,24),C(11,9,9),C(13,11,10),C(50,46,44),C(66,62,59),C(60,56,53),C(20,18,17),C(112,107,101),C(126,120,114),C(118,112,106)]")
r("W.add(V,T,C(84,80,76),ang=30.)","W.add(V,T,C(58,54,51),ang=30.)")
i=m.index("def caliper(sign):"); j=m.index("if __name__=='__main__':")
m=m[:i]+'''def caliper(sign):
    """red brake caliper, a slim crescent: sign +1 behind the hub (front wheels), -1 in front of it (rear wheels)"""
    K=Part(); u=np.linspace(-1,1,17); RD,RL,RS=C(186,32,23),C(216,48,35),C(104,13,11); prof=[(6.6,1.,RS),(11.6,1.,RD),(13.2,.90,RL),(13.9,.50,RL),(13.2,.12,RD),(11.6,0.,RD),(6.6,0.,RS)]; V=[]; c=[]                       # x, position between the inner (0) and outer (1) edge
    for q in u:
        a0,a1=np.radians(42.)*q,np.radians(52.)*q; I=np.array([np.cos(a0),np.sin(a0)])*21.0; O=np.array([np.cos(a1),np.sin(a1)])*33.8
        for x,k,col in prof: p=I+(O-I)*k; V.append((x,sign*p[0],p[1])); c.append(col)
    V=np.array(V); m=len(prof); T=[]
    for i in range(len(u)-1):
        for j in range(m-1): A=i*m+j; T+= [(A,A+1,A+m),(A+1,A+m+1,A+m)]
    n=len(V); T+= [(0,j+1,j) for j in range(1,m-1)]+[(n-m,n-m+j,n-m+j+1) for j in range(1,m-1)]; T=np.array(T); k0=V.mean(0)*[1,.86,1]; f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); ce=V[T].mean(1); ax=np.stack([np.full(len(T),9.),sign*27.5*np.cos(np.arctan2(ce[:,2],sign*ce[:,1])),27.5*np.sin(np.arctan2(ce[:,2],sign*ce[:,1]))],1); s=((ce-ax)*f).sum(1)<0; T[s]=T[s][:,::-1]
    for e,o in ((n and slice(-2*(m-2),-(m-2)),-1.),(slice(-(m-2),None),1.)): q=T[e]; fz=np.cross(V[q[:,1]]-V[q[:,0]],V[q[:,2]]-V[q[:,0]])[:,2]; w=fz*o<0; q[w]=q[w][:,::-1]; T[e]=q
    K.add(V,T,np.array(c),ang=35.); return K
'''+m[j:]
# mirrors and fin come from cut_all.py / car_build.py now
open('car_more.py','w',encoding='utf8',newline='').write(m)
# ------------------------------------------------ cutting: mirror with its glass
c=open('cut_all.py',encoding='utf8').read()
old=c[c.index("for k,fn,lo,hi,hh in"):c.index("np.savez(")]
c=c.replace(old,'''a,b=S.mesh(S.mirror,(112,-100,170),(186,-34,214),1.4); a=P.onto(S.mirror,a,3); g=np.where(a[:,1]>-52,P.pdist(P.MGL,a[:,0],a[:,2]),9.); o['mirror']=clip(a,b,-g)[:2]; o['mglass']=clip(a,b,g)[:2]
a,b=S.mesh(S.fin,(-15,130,244),(15,192,274),1.3); o['fin']=(P.onto(S.fin,a,3),b)
'''); open('cut_all.py','w',encoding='utf8',newline='').write(c)
p=open('car_parts.py',encoding='utf8').read()
if 'MGL=' not in p:
    i=p.index("def grad(fn,p,h=.7):"); p=p[:i]+'''_mg=np.array([(143.2,204.3),(147.5,205.2),(158,204.6),(166.5,202.6),(171.2,198.9),(172.4,194.3),(171.0,189.6),(166.8,185.9),(160.5,184.2),(154.2,184.4),(147.6,189.4),(143.6,196.4)])                       # glass of the mirror on its back (x,z)
MGL=np.concatenate([[(1-s)**2*(a+b)/2+2*s*(1-s)*b+s*s*(b+c)/2 for s in (0,.34,.67)] for a,b,c in zip(np.roll(_mg,1,0),_mg,np.roll(_mg,-1,0))])
'''+p[i:]
open('car_parts.py','w',encoding='utf8',newline='').write(p)
d=open('dec_blender.py',encoding='utf8').read()
d=d.replace("m.vertex_group='keep'; m.vertex_group_factor=1.0",""); open('dec_blender.py','w',encoding='utf8',newline='').write(d)

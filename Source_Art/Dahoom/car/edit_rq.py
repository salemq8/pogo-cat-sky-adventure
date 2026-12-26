"""one-off (do not run again): the rear quarter drawn once with clean edges: rail and pillar in two tones, window frame all the way round, boot seam, haunch facets, boot lip, ring round the tail lamp"""
s=open('car_build.py',encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
# 1. the seam beside the lamp gets a proper piece of the map
r("+.45*((c[:,1]>318)&(c[:,2]>183)&(fn[:,1]>.3))],1)","+.45*((c[:,1]>318)&(c[:,2]>181)&(fn[:,1]>.3))+.42*((c[:,1]>322)&(c[:,2]>148)&(c[:,2]<=181)&(c[:,0]>100)&(c[:,0]<136.5)&(fn[:,1]>.25))],1)")
# 2. the drawn outline of the lamp is no longer pasted, it is drawn as a ring
r("k=(st(6.6,4.6,e)*(d>.6))[:,None]; o=o*(1-k)+T*k; s=near(pline(SEAM_,X,Z),1.1)*((ay>ax)&(X<132)&(Z>155.6))[:,None]; o=o*(1-s)+INK*s","")
r("pn=np.stack([X,Y,Z],1); d=np.maximum(P.taillamp(pn,n[q]),0); ax,ay=np.abs(n[q][:,0])**6,np.maximum(n[q][:,1],0)**6; T=(pick('side_t',387.2+Y,376.5-Z,1)*ax[:,None]+pick('rear_t',374+1.521*X,447.5-1.521*Z,1)*ay[:,None])/(ax+ay+1e-9)[:,None]\n    e=np.minimum(np.where(ay>ax,np.minimum(pdist(P.TLR0,X,Z),pdist(P.TLR,X,Z)),99.),np.where(ax>=ay,pdist(P.TLS,Y,Z),99.)); e=np.minimum(e,d); ","pn=np.stack([X,Y,Z],1); d=np.maximum(P.taillamp(pn,n[q]),0); ax=np.abs(n[q][:,0])**6\n")
# 3. window frame
r("(z>GT(y)-.8)&(y<168)|(z<GB(y)+.6)); out=np.where((mz&(dl<0)&(gl>0))[:,None],np.array([27.,25.,24.]),out); a=np.maximum(a,np.where(mz,near(np.abs(dl+.6),1.5),0))","(z>GT(y)-.8)&(y<168)|(z<GB(y)+.6)|(y>150)); fk=st(158,176,y)[:,None]; out=np.where((mz&(dl<0)&(gl>0))[:,None],np.array([27.,25.,24.])*(1-fk)+np.array([42.,39.,37.])*fk,out); a=np.maximum(a,np.where(mz,near(np.abs(dl+.6),1.5),0))\n    t4=near(pdist(T4,y,z),0.,1.1)*(sd&(y>190)); out=out*(1-t4)[:,None]+(np.array([18.5,20.5,23.5])+np.array([7.,8.5,10.])*st(192,214,z)[:,None])*t4[:,None]")
r("&(z>170)&(y>-125)&(y<240); mz=sd&(y>-114.5)&(y<200)&","&(z>170)&(y>-125)&(y<240); mz=sd&(y>-114.5)&")
r("def paint(p,n,right=False):\n","""T4=np.array([(199.6,215.2),(204,213.6),(212.5,210),(213.6,208.6),(212.6,206.6),(200,195.6),(198.2,195.),(197.9,196.4)])                                                    # the small pane behind the rear door
PB=pc([(60,255),(95,253),(112.8,251.6),(122.8,250.4),(132.8,248.9),(147.8,246.5),(162.8,243.7),(172.8,241.4),(182.8,238.),(192.8,235.),(202.8,231.5),(212.8,227.9),(222.8,223.7),(232.8,219.5),(242.8,215.),(252.8,210.7),(262.8,205.7),(272.8,201.),(281.5,197.2),(288,195.9)])   # lower edge of the light band on the rail and the rear pillar
F1L=pc([(280,197.3),(284,196.5),(289,195.3),(294,194.6),(303,193.4),(310,192.5),(316,191.9),(325,190.4),(332,189)]); F1U=pc([(276,111.2),(281,111),(289.4,110.4),(297.7,109.4),(306,110.6),(316,114.),(326,119.)])     # haunch facet: lower edge (y->z) and upper edge towards the boot (y->x)
BUP=pc([(262,186.4),(276,186.),(284,185.2),(291,184.8),(300,185.),(308.5,185.4),(313,186.),(316.5,186.9),(320,188.6),(324,190.6)])                                              # upper edge of the band over the lamp (y->z)
AL=pc([(0,201.9),(48.7,201.4),(74.4,200.1),(81.5,199.5),(99.9,198.1),(107.3,197.1),(111,196.),(114.4,194.7),(118.4,192.4),(122,189.9),(124,188.)]); DLW=pc([(0,188.2),(48.7,187.7),(69,186.9),(81.5,186.5),(99,185.4),(114,184.2),(123.5,183.6),(128,183.6)]); SHL=pc([(0,179.8),(80,179.6),(114,179.4),(126,179.4),(133,179.8),(140,180.4)])       # line on the lip, lower edge of its dark underside, lower edge of the shadow
SEAMB=np.array([(108.,280.2,204.2),(112,281,202.),(116.5,282.4,200.5),(121.5,283.4,198.6),(125,284.6,196.6),(130,287.4,193.),(133.,289.6,190.4),(135.5,292.,187.6)])                 # shut line of the boot on the haunch
def line3(L,p):
    d=np.full(len(p),1e9); s=np.zeros(len(p)); acc=0.
    for a,b in zip(L[:-1],L[1:]): e=b-a; l=np.linalg.norm(e); t=np.clip(((p-a)@e)/(l*l),0,1); q=np.linalg.norm(p-a-e*t[:,None],axis=1); m=q<d; d=np.where(m,q,d); s=np.where(m,acc+t*l,s); acc+=l
    return d,s/acc
def rear_quarter(p,n,out):
    \"\"\"rail, rear pillar, haunch and boot lip in flat tones, read in the 225, 270 and 180 drawings and drawn once\"\"\"
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; q=(y>84)&(z>158)
    if not q.any(): return out
    X,Y,Z=x[q],y[q],z[q]; N_=n[q]; nx,ny,nz=np.abs(N_[:,0]),N_[:,1],N_[:,2]; o=out[q]; g=lambda *k:np.array(k,float); mix=lambda c,d,w:c*(1-w[:,None])+d*w[:,None]; aa=lambda s,w=.75:np.clip(.5-s/w,0,1); at=lambda t,Q:np.stack([np.interp(t,[a[0] for a in Q],[a[1][i] for a in Q]) for i in range(3)],1); P3=np.stack([X,Y,Z],1)
    band=at(Y,[(100,(86,80,77)),(180,(83,77,73.5)),(240,(79,73.5,70.5)),(288,(76.5,71,68))]); quart=at(Y,[(110,(63,59,56)),(170,(60,56.5,54)),(210,(56,52,49.5)),(245,(52,48.5,46.5)),(285,(49.5,46,44))])
    # rail and pillar: everything outside the roof seam and in front of the boot seam
    dS,sS=line3(SEAMB,P3); yS=np.interp(-Z,-SEAMB[:,2],SEAMB[:,1]); xs=84.+8.*np.clip((Y-78.)/101.,-1.1,1.1)**2; pil=np.where(Y<186,X>xs,X>84)&(Y<np.where(Z>204.2,280.2,yS)); c=mix(quart,band,aa((PB(Y)-Z)*.92)); w=pil*st(84,112,Y)*np.clip((Z-186.6)/.7+.5,0,1); o=mix(o,c,w)
    # boot top and haunch behind the seam
    beh=(Y>np.where(Z>204.2,274.,yS))&(Y>262)&(Z>181.5); deck=np.tile(g(73,68,65),(len(X),1)); hau=np.tile(g(82,76,73),(len(X),1)); low=np.tile(g(49,45.5,43.),(len(X),1)); f=aa((F1U(Y)-X)*.8,1.1); c=mix(deck,hau,f); c=mix(c,low,aa((Z-F1L(Y))*.95)*(X>108))
    over=at(X,[(118,(80,74,70.5)),(126,(74,68,65)),(131,(66,60.5,58)),(137,(60,55,52.5)),(146,(56,51,48.5))]); c=mix(c,over,aa((Z-BUP(Y))*.9)*(X>112)*(Y>262)); o=mix(o,c,beh*1.)
    # the lip: light band, line, dark underside, shadow on the tail
    E=S.YE(X); ze=S.ZE(X); lip=(Y>E-13)&(Y>296)&(X<139); al=AL(X); lt=at(X,[(0,(83,76.5,73)),(70,(85,79,75.5)),(104,(82,76,72.5)),(116,(78,72,69)),(124,(74,68,65.5)),(134,(64,58.5,56))]); top=lip&(Z>ze-.4)&(Z<al); o=mix(o,lt,top*1.)
    ln=np.clip((.95-np.abs(Z-al)*np.where(X>104,.72,.9))/.6+.5,0,1)*lip*(X<124.6)*(ny>.12)*np.where(X>112,Y>E-9.5,True); o=mix(o,np.tile(g(26,22,20),(len(X),1)),ln)
    und=(Y>296)&(X<140)&(Z>158); dk=np.tile(g(13.5,11.5,10),(len(X),1)); gr=st(98,114,X)*np.clip(1-(ze-Z)/np.interp(X,[98,112,122,130],[1.,4.2,3.4,2.]),0,1); dk=mix(dk,np.tile(g(58,53,50),(len(X),1)),gr); D_=DLW(X); sh=np.tile(g(30,27,25),(len(X),1)); tail_=o
    c=mix(tail_,sh,aa(SHL(X)-Z,1.3)); c=mix(c,dk,aa(D_-Z,1.)*(X<126.5)); u=und&(Z<ze+.1)&(ny>-.2)&(Y>np.interp(X,[0,110,124,134,140],[322,318,312,308,306])); o=mix(o,c,u*1.)
    # seam of the boot
    sm=np.clip((.62-dS)/.5+.5,0,1)*np.interp(sS,[0,.05,.62,1.],[1,.95,.75,.10]); o=mix(o,np.tile(g(24,21,19),(len(X),1)),sm)
    # tail lamp: ring, shut line beside it, lower edge of the arm with a little red light on the paint
    d=P.taillamp(P3,N_); red=(X>117)&(X<134.5)&(ny>.3)&(Z>162)&(Z<174); xl=np.interp(Z,SEAM_[:,1],SEAM_[:,0]); o=mix(o,np.tile(g(74,46,41),(len(X),1)),red*aa(xl-X)*st(172.5,163.5,Z)*.75)
    e=(ny>.25)&(X<136); s_=np.clip((1.05-pline(SEAM_,X,Z))/.6+.5,0,1)*e*np.interp(Z,[152,155,170,176],[1,1,.9,.0]); o=mix(o,np.tile(INK,(len(X),1)),s_); b=np.clip((1.1-np.abs(Z-161.4))/.6+.5,0,1)*e*aa(np.interp(161.4,SEAM_[:,1],SEAM_[:,0])-X); o=mix(o,np.tile(g(20,16,14),(len(X),1)),b)
    ring=np.clip((2.9-d)/.7+.5,0,1)*(Y>262); o=mix(o,np.tile(INK,(len(X),1)),ring); out=out.copy(); out[q]=o; return out
def paint(p,n,right=False):
""")
r("out=wing_top(p,n,corner_front(p,n,corner_rear(p,n,out)));","out=rear_quarter(p,n,wing_top(p,n,corner_front(p,n,corner_rear(p,n,out))));")
r("*np.maximum(st(70,50,z)*(1-(y>288)*(z>33)),(z>180)*(y>300))","*st(70,50,z)*(1-(y>288)*(z>33))")
open('car_build.py','w',encoding='utf8',newline='').write(s)

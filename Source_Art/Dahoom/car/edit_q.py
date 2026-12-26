def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
p=open('car_parts.py',encoding='utf8').read()
i=p.index('TLN=[(112.'); j=p.index('RT0=pc(',i)
p=p[:i]+'''TLN=[(112.,-9.4,-3.2),(115,-9.8,-.2),(118,-10.1,2.2),(124,-10.4,4.8),(130,-10.4,6.6),(137,-10.2,7.9),(144,-10.2,9.1),(151,-10.2,10.1),(158,-10.3,11.4),(163,-10.4,13.),(170,-10.3,15.),(182,-10.,15.)]
TLU=pc([(278,180.5),(284,180.2),(290,180.),(296,179.8),(302,179.5),(308,179.),(314,178.5),(320,177.8),(326,176.7),(332,175.),(340,173.6)]); TLO=pc([(278,180.),(281.6,178.6),(284,176.6),(288,174.2),(292,172.6),(296,171.4),(300,170.3),(304,169.3),(308,168.2),(312,167.2),(316,166.),(318.5,164.6),(321,162.4),(324.4,158.),(328.2,150),(332,140)])
TLX=pc([(140,133.2),(150,134.2),(163,135.4),(172,135.6),(180,136.)])                                      # inner edge towards the plate
def taillamp(v,n):
    x,y,z=v[:,0],v[:,1],v[:,2]; f=(y>235)&(x>95); a=strip('r',v,TLN,114.2,184.); hi=z>158; a=np.where(hi,np.maximum((TLX(z)-x)*.95,(TLO(y)-z)*.8),a); b=where_((n[:,0]>.12)&(y<330)&(x>130)&(z>150),np.maximum((TLO(y)-z)*.86,281.8-y)); a=np.where(hi,np.maximum(a,(300.-y)*.9),a); w=st(322,334,y); top=TLU(y)*(1-w)+RT0(x)*w; return where_(f,S.smax(np.minimum(a,b),(z-top)*.96,2.4))
'''+p[j:]
open('car_parts.py','w',encoding='utf8',newline='').write(p)
t=open('tail.py',encoding='utf8').read()
t=r(t,'''    U=lambda y:P.TLU(y)
''','''    U=lambda y:P.TLU(y); X=lambda q:lay('rear',np.asarray(q,float),S.solid0); from car_more import lay; top=lambda x:(x,float(P.RT0(x))+.6)
''')
i=t.index("    e0=[at_a("); j=t.index("    out=[]\n",i)
t=t[:i]+'''    e0=[X([(134.6,162.),(134.7,166.),(134.8,170.),(134.9,float(P.RT0(134.9))+.6),top(138.),top(140.6)]),at_y([(y,U(y)+.6) for y in (324.,318.,311.,303.,295.,288.,283.,279.9)])]
    cc=[at_a([(b[-1],162.),(-.1,165.),(1.2,167.6)]),at_y([(326.6,169.9),(323.6,171.2),(320.,172.3),(315.,173.3),(309.,174.2),(302.,175.),(295.,175.9),(288.,177.1),(280.4,178.9)])]
    e1=[at_y([(y,P.TLO(y)-1.) for y in (321.2,318.8,316.,311.,306.,301.,296.,291.5,287.5,284.,281.6)]),at_y([(279.9,178.2)])]
'''+t[j:]
t=r(t,"z=np.array([113.2,115,117.5,120.5,124,129,135,142,149,156,162.])","z=np.array([112.8,115,117.5,120.5,124,129,135,142,149,156,162.])")
# no dark rim: the red runs up to the ink line
t=r(t,"cols=[np.tile(rim,(m,1)),hi*.92,hi,hi,mid,dark,dark*.9,np.tile(rim*.8,(m,1))]","cols=[hi*.9,hi*.96,hi,hi,mid,dark,dark,dark*.92]")
# ribs: up to the edge of the lens with an ink border, then on the lens itself as far as the bar
i=t.index('def ribs('); j=t.index('def body(z)',i)
t=t[:i]+'''def ribs(TL,TD,pitch=1.4,k=1.75,ink=2.0):
    """the arm towards the plate, see above. TL: lit faces, TD: ink border and the backs of the ribs in the colour of the bodywork"""
    from car_more import lay
    zz=np.arange(159.,179.5,.7); x0=RED_ARM[:,0].min()-ink-.4; end=lambda z:P.TLX(z)+.35; n=int(np.ceil((143.4-x0)/pitch)); RED,INK_,BRI=C(150,29,25),C(20,16,14),C(255,96,62)
    for j in range(n):
        a,b=x0+j*pitch,min(x0+(j+1)*pitch,143.4); m=len(zz); q=np.concatenate([np.stack([np.full(m,a),zz],1),np.stack([np.full(m,b),zz],1)]); i=np.arange(m-1); t=np.concatenate([np.stack([i,i+m,i+1],1),np.stack([i+m,i+m+1,i+1],1)]); over=(a+b)/2>P.TLX(167.)
        sr,sb=pdist(RED_ARM,*q.T),pdist(BRI_ARM,*q.T); s=sb if over else sr-ink; W=np.concatenate([q,sr[:,None],sb[:,None]],1)
        if not (s<0).any(): continue
        w,tt,_=clip(W,t,s)
        if not len(tt): continue
        def lift(x,z): p,nn=lay('rear',np.stack([x,z],1),S.solid0); u=np.clip((x-a)/pitch,0,1); up=.45 if over else .10; return p+np.array([0,1.,0])*(up+u*pitch*k)[:,None],nn,p
        for lo,(sg,cc,part,g) in enumerate(((None,INK_,TD,0.),(1,BRI,TL,1.),(-1,RED,TL,.55))):          # ink, bright, red
            if lo==0:
                if over: continue
                v2,t2,_=clip(w,tt,-w[:,2])
            else:
                v1,t1,_=clip(w,tt,w[:,2]) if not over else (w,tt,0)
                if not len(t1): continue
                v2,t2,_=clip(v1,t1,v1[:,3]*sg)
            if len(t2): p,nn,_b=lift(v2[:,0],v2[:,1]); part.add(p,face_back(p,t2),cc,n=nn,g=g)
        # backs and ends
        e=np.concatenate([tt[:,[0,1]],tt[:,[1,2]],tt[:,[2,0]]]); u,c_=np.unique(np.sort(e,1),axis=0,return_counts=True); bd=set(map(tuple,u[c_==1])); p,nn,base=lift(w[:,0],w[:,1]); mid=(p[tt].mean((0,1)))
        for i0,i1 in e:
            if (min(i0,i1),max(i0,i1)) not in bd or max(w[i0,0],w[i1,0])<a+.02: continue
            back=min(w[i0,0],w[i1,0])>b-.02; last=back and not over and w[i0,0]>end(w[i0,1])-2.3; col=RED if over else INK_ if (not back or last) else MARK; q=np.array([p[i0],p[i1],base[i1]-[0,.4,0],base[i0]-[0,.4,0]]); f=np.array([[0,1,2],[0,2,3]]); o=q.mean(0)-mid; o[1]=0; e_=np.cross(q[1]-q[0],q[2]-q[0]); o=np.array([1.,0,0]) if back else o; f=f if e_@o>0 else f[:,::-1]; (TL if over else TD).add(q,f,np.array(col),n=np.tile(unit((nn[i0]+nn[i1])[None])[0],(4,1)),g=.55 if over else 0.)
MARK=(1.,0.,1.)                                                                                           # car_build.py puts the painted colour of the bodywork there
'''+t[t.index('def face_back(p,t)'):]
open('tail.py','w',encoding='utf8',newline='').write(t)
b=open('car_build.py',encoding='utf8').read()
b=r(b,"e=np.minimum(np.where(ay>ax,pdist(P.TLR0,X,Z),99.),np.where(ax>=ay,pdist(P.TLS_,Y,Z),99.));","e=np.minimum(np.where(ay>ax,np.minimum(pdist(P.TLR0,X,Z),pdist(P.TLR,X,Z)),99.),np.where(ax>=ay,pdist(P.TLS,Y,Z),99.));")
i=b.index("    for nm,mat,k in (('Lamp_Housing'"); b=b[:i]+"    M={k:M[k] for k in M.files}; c=M['tback_c']; k=(c[:,0]>.9)&(c[:,1]<.1)&(c[:,2]>.9); q=M['tback_v'][k].astype(float); q=onto(S.solid0,q,4); c=c.copy(); c[k]=paint(q,unit(grad(S.solid0,q)))/255.; M['tback_c']=c          # backs of the ribs: colour of the bodywork under them\n"+b[i:]
open('car_build.py','w',encoding='utf8',newline='').write(b); print('ok')

def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
s=open('car_shape.py',encoding='utf8').read()
s=r(s,"p=-361.6+DL(x)*.98; w=st(139,146,x); return smax(smax(smax(z-(33.2+3.2*w-.35*np.maximum(p+13-y,0)),19.6-z,2.2)","p=-361.6+DL(x)*.98; w=st(139,146,x); e=np.clip((x-165.)/9.6,0,1.3); u=np.clip((x-151.)/20.,0,1.2); return smax(smax(smax(z-(33.2+3.2*w-6.2*e-.35*np.maximum(p+13-y,0)),19.6+4.6*u+4.*np.clip((x-169.)/6.,0,1.2)-z,2.2)")
open('car_shape.py','w',encoding='utf8',newline='').write(s)
c=open('car_build.py',encoding='utf8').read()
# splitter ends: the facets of the front drawing, seen straight from the front; from above the plain top face
i=c.index("    c=np.tile(g(41.,37.,35.),(len(X),1)); up=st(.45,.75,nz)[:,None];"); j=c.index("    out=out.copy(); out[q]=out[q]*(1-w[:,None])+c*w[:,None]; return out",i)
c=c[:i]+"""    X=X+.8*np.clip((X-150)/20,0,1); up=st(.45,.75,nz)[:,None]; c=np.tile(g(50.,46.5,43.5),(len(X),1)); f=near(pdist(SPF,X,Z),0.)*(1-up); c=c*(1-f)+(g(58.,53.,50.)+(g(74.,69.,66.)-g(58.,53.,50.))*st(154,163,X)[:,None])*f; c=c+(g(59.,55.,52.)-c)*up
    e=np.interp(X,[126.7,134.2,150.1,165.6,172.,176.],[28.8,27.,28.5,30.1,30.4,30.8]); b=st(.35,-.35,Z-e)[:,None]*(1-up); c=c*(1-b)+g(33.,30.,28.)*b; b=near(np.abs(Z-e-.5),.75)*(1-up)*st(173,168,X)[:,None]; c=c*(1-b)+g(85.,78.,75.)*b
    l=np.interp(X,[134.,147.3,163.3,171.7,175.],[23.4,24.1,24.8,27.3,29.5]); b=st(.4,-.4,Z-l)[:,None]; c=c*(1-b)+g(10.,8.,7.)*b; k=near(S.skin(X,Y,Z),2.0)*up; c=c*(1-k)+INK*k; e=near(-287.-Y,2.); c=c*(1-e)+INK*e
"""+c[j:]
c=r(c,"def corner_front(p,n,out):\n","SPF=np.array([(165.6,30.4),(161.4,34.7),(154.8,35.6),(137.9,34.7),(129.5,31.7),(134.2,27.0),(150.1,28.6)])                                          # light facet on the end of the splitter\ndef corner_front(p,n,out):\n")
c=r(c,"    X,Y,Z,nz=x[q],y[q],z[q],n[q][:,2]; w=st(1.5,.6,S.splitter(X,Y,Z))*st(142,156,X);","""    X,Y,Z,nz=x[q],y[q],z[q],n[q][:,2]; d=S.splitter(X,Y,Z); w=st(1.5,.6,d)*st(136,142,X)
    v=st(.8,1.6,d)*st(124,130,X)*(Z<51.5)*st(51.5,49,Z); o=out[q]; o=o*(1-v[:,None])+np.array([36.,33.,30.5])*v[:,None]; v=np.clip((3.1-d)/1.1+.5,0,1)*(d>.6)*st(122,128,X); o=o*(1-v[:,None])+INK*v[:,None]; out=out.copy(); out[q]=o          # foot of the bumper above it, dark line where the two meet""")
# dark frame round the windows also over the front and rear door
c=r(c,"mz=sd&(y<-34)&(y>-102);","mz=sd&(y>-102)&((y<-34)|(z>196)&(y<158));")
# seam between wing and door exactly on the drawn one
c=r(c,"[(-121,147),(-121,157),(-120.6,164),(-119.4,169.4),(-116.4,173.4),(-111.4,177.),(-98,185.)]","[(-121.3,145),(-120.8,150),(-120.1,155),(-119.1,160),(-118.3,165),(-117.6,168),(-115.9,171),(-113.1,174),(-110.6,177.3),(-98,185.4)]")
c=r(c,"np.where(Z>176,st(-95.5,-98.5,Y),st(-119.4,-121,Y))","np.where(Z>176,st(-95.5,-98.5,Y),st(-114.5,-116.5,Y))")
c=r(c,"low=mix(np.tile(g(57.5,53.5,51.),(len(X),1)),o,st(e-5,e-11,Z))","low=mix(np.tile(g(57.5,53.5,51.),(len(X),1)),pick('side',387.2+Y,376.5-Z),st(e-5,e-8,Z))")
c=r(c,"q=(y>-292)&(y<-94)&(x>98)&(z>147)","q=(y>-292)&(y<-94)&(x>98)&(z>134)"); c=r(c,"W=st(-272,-256,Y)*st(148.5,152.,Z)*","W=st(-272,-256,Y)*st(136,141.,Z)*st(-.2,.25,n[q][:,0]*np.sign(p[q][:,0])+.0)*")
c=r(c,"SLV=np.array([(127.,-113.6),(140.4,-131.),(142.,-116),(140.6,-103),(130.6,-97)],float)","SLV=np.array([(127.,-113.6),(140.4,-131.),(141.6,-116),(139.4,-107),(131.6,-104)],float)")
# mirrors: every face is painted from all three drawings, weighted by where it looks, so the pieces meet without a line
i=c.index("    if kind==6: c=pick('m_side'"); j=c.index("    if kind==8: d=pdist(P.MGL,x,z)"); c=c[:i]+"""    a,b,d=np.maximum(n[:,0],0)**3+.02,np.maximum(-n[:,1],0)**3*1.4,np.maximum(n[:,1],0)**3*1.6; s=a+b+d
    c=(pick('m_side',387.2+(y+63.8)*1.0-63.8,376.5-(205.4-(208.2-z)*(205.4-175.2)/(208.2-177.6)))*a[:,None]+pick('m_front',385.5+1.521*(136.1+(x-136.1)*(179.8-136.1)/(178.4-136.1)),447-1.521*zf)*b[:,None]+pick('m_rear',374+1.521*(133+(x-134)*(169.8-133)/(178.4-134)),447.5-1.521*(211.4-(208.2-z)*(211.4-182.3)/(208.2-178.3)))*d[:,None])/s[:,None]
"""+c[j:]
open('car_build.py','w',encoding='utf8',newline='').write(c); print('ok')

"""one-off (do not run again): the new boot lip of lipnew.py goes into car_shape.py for good"""
s=open('car_shape.py',encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
i=s.index('SPT=pc('); j=s.index('def splitter(')
new='''# boot lip: its trailing edge runs from the middle of the boot round the corner down to the tail lamp; the end is boxy and stands out behind the pillar (315/045 drawings), below the edge the bodywork steps back (270/090, 180)
YE=pc([(0,341),(48.7,340.3),(81.5,338.4),(101.3,335.6),(107.8,334.2),(114.4,331.8),(121,329),(127.5,323.6),(133.5,317.4),(138.5,311.5),(144,303)])       # the edge from above
ZE=pc([(0,199),(48.7,198.6),(81.5,196.8),(101.3,194.8),(107.8,193.1),(114.4,190.7),(121,188.2),(127.5,186),(133.5,182.9),(138.5,179.8),(144,176)])        # the edge from behind
ZT=pc([(0,202.7),(48.7,202.3),(81.5,200.8),(101.3,198.9),(107.8,197.9),(114.4,196.6),(121,195)])                                                          # top of the lip
ZB=pc([(0,188.),(60,187.6),(100,185.9),(114,184.4),(122,183.4),(130,181.5),(138,178.),(144,174)]); EX=pc([(88,226),(97,206),(104,200.6),(111,198.),(118,196.),(121.8,194.3),(124.8,191.),(127.5,187.2),(133.5,183.7),(138.5,180.5),(144,177)])
def spoiler(x,y,z):
    x,y,z=np.broadcast_arrays(x,y,z); ye,ze=YE(x),ZE(x); d=np.maximum(ye-y,0); top=smax(z-(ZT(x)-.070*d),(z-EX(x)+.09*(y-332.))/np.sqrt(1+np.minimum((EX(x+.5)-EX(x-.5))**2,1.5)),1.6); q=np.sqrt(1+np.minimum((YE(x+.5)-YE(x-.5))**2,1.2))
    f=smax(top,smax((y-ye+.48*(ze-z))/(q*1.1),(y-ye+.95*(z-ze))/(q*1.38),1.),1.); return smax(smax(smax(f,ZB(x)-z,2.),np.where(x>106,292.,306.)-y,1.5),x-139.,2.)
ZL_=pc([(0,171),(100,172.),(115,174.2),(121,175.6),(128,177.6),(134,179.4),(140,180.2),(150,181)]); ZH_=pc([(0,184.5),(100,184),(115,183),(121,182.6),(128,182.2),(134,181.8),(140,181.6),(150,182)])
def under_lip(t,d):
    """the bodywork steps back under the lip and drops a little in front of its ends (changes the finished tables)"""
    A,B_=np.meshgrid(t.a,t.b,indexing='ij'); zl,zh=ZL_(A),ZH_(A); w=np.clip((B_-zl)/(zh-zl),0,1); new=YE(A)-.48*np.maximum(ZE(A)-np.maximum(B_,zh),0)-1.; t.v=gaussian_filter(t.v-w*np.maximum(t.v-new,0)*st(150,144,A),.8)
    A,B_=np.meshgrid(d.a,d.b,indexing='ij'); d.v=d.v-3.6*st(104,122,A)*st(292,318,B_)
    for q in (t,d): g=np.gradient(q.v,STEP); q.c=1/np.sqrt(1+np.minimum(g[0]**2+g[1]**2,9))
'''
s=s[:i]+new+s[j:]
r("T['house']=Table(-190,340,165,285,house_,1.2,name='house'); return T","T['house']=Table(-190,340,165,285,house_,1.2,name='house'); under_lip(T['tail'],T['deck']); return T")
open('car_shape.py','w',encoding='utf8',newline='').write(s)
t=open('liptest.py',encoding='utf8').read(); t=t.replace("try: import lipnew; lipnew.patch(S)\nexcept ImportError: print('old shape')\n",""); open('liptest.py','w',encoding='utf8',newline='').write(t)
c=open('lipcurves.py',encoding='utf8').read(); open('lipcurves.py','w',encoding='utf8',newline='').write(c)

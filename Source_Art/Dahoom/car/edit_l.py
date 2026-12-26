def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
m=open('car_more.py',encoding='utf8').read()
m=r(m,"w=v+n*.55+np.array([-.95,.95,0])","w=v+n*.5+np.array([-1.0,1.0,-.55])")
open('car_more.py','w',encoding='utf8',newline='').write(m)
p=open('car_parts.py',encoding='utf8').read()
p=r(p,"FTOP=lambda v:v[:,2]-(220.3+.1275*v[:,0]+.3108*v[:,1])","FTOP=lambda v:v[:,2]-(220.3+.1275*v[:,0]+.3108*v[:,1]-2.6*st(-316,-292,v[:,1]))")
if 'import' in p and ' st' not in p.split('def ')[0]: print('check import of st')
open('car_parts.py','w',encoding='utf8',newline='').write(p); print('ok')

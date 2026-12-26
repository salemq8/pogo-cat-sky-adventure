"""compare.py : the car beside Omar's and Dhari's in the same pictures (their cars as grabbed by the driver step, without wheels)"""
import numpy as np, sys, os, view as V, open_roof as O, look_open as L
from PIL import Image
def other(n):
    d=np.load(f'E:/PogoCat/Tests/dahoom/w141/driver/car_{n}.npz'); return dict(name=n,v=d['v'],t=d['t'].astype(np.int64),n=V.normals(d['v'],d['t']),uv=None,c=d['c'],two=True)
B=os.path.join(O.H,'build0'); tex=np.minimum(np.asarray(Image.open(B+'/paint.png').convert('RGB')).astype(float)/255*1.35,1); P=O.open_car(O.load(B+'/model.npz')); P.pop('Roof_Fin',None)
cams=['chasez','menu','90']; rows=[]
for parts in (L.carparts(P)+L.cabin()+[L.driver()],[other('omar'),L.driver(back=0.)],[other('dhari'),L.driver(back=0.,up=.06)]): rows.append([V.shot(parts,c,(620,430),tex) for c in cams])
s=Image.new('RGB',(620*3,430*3)); [s.paste(m,(620*i,430*j)) for j,r in enumerate(rows) for i,m in enumerate(r)]; s.save('E:/PogoCat/Tests/dahoom/race/compare%s.png'%os.environ.get('S','')); print(s.size)

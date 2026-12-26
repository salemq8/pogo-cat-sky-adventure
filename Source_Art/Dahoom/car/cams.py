"""cams.py : the cameras of the eight drawings in Unity coordinates (metres, nose +Z) -> build/cams.txt : view ortho px py pz fx fy fz ux uy uz size|fov aspect"""
import numpy as np, os
from carfit_cams import _C, axes
K=.0062; U=lambda p:np.array([-p[0],p[2],-p[1]]); out=[]
for v,c,r,f,s in (('000',(-1.5/1.521,-600,(447-256)/1.521),(1,0,0),(0,1,0),256/1.521),('180',((374-384)/1.521,600,(447.5-256)/1.521),(-1,0,0),(0,-1,0),256/1.521),('090',(600,-1.8,120.5),(0,-1,0),(-1,0,0),256),('270',(-600,-3.2,120.5),(0,1,0),(1,0,0),256)):
    # 090 shows his left?  the nose points to screen right, so the eye is on the car's right side (x<0) for 090 and on its left (x>0) for 270
    c=np.array(c,float); c[0]=(-600 if v=='090' else 600) if v in('090','270') else c[0]; f=np.array([1.,0,0]) if v=='090' else np.array([-1.,0,0]) if v=='270' else np.array(f,float); out.append((v,1,*(U(c)*K),*U(f),*U((0,0,1)),s*K,1.5))
for v in ('045','135','225','315'):
    c=_C[v]; r,up,fw=axes(c); f,d,tx,ty,as_=c[3:]; o=tx*r+ty*up-d*fw+np.array([0,0,130.]); out.append((v,0,*(U(o)*K),*U(fw),*U(up),np.degrees(2*np.arctan(256/(f*as_))),1.5*as_))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'build/cams.txt'),'w').write('\n'.join(' '.join([o[0]]+['%.6f'%x for x in o[1:]]) for o in sorted(out))+'\n'); print(open('E:/PogoCat/Source_Art/Dahoom/car/build/cams.txt').read())

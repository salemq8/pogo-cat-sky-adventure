"""look_race.py out.png [cams…] : the finished race car (race.npz) with wheels in place, steering wheel and driver. DRV=file of the driver (default the stand-in), ALONE=1 without him"""
import numpy as np, sys, os, view as V, look_open as L
from size import S,K,BACK,UP,WHEEL,TILT
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); WX,WY,WZ=151*K,221*K,67*K
def car(path='race.npz'):
    D=np.load(os.path.join(H,path)); o=[]; keys=sorted({k[:-2] for k in D.files if k.endswith('_v')})
    for k in keys:
        if k=='Steer': continue
        v,t,n,c,uv=D[k+'_v'],D[k+'_t'],D[k+'_n'],D[k+'_c'].astype(float),D[k+'_uv'].astype(float); g=np.full(len(v),{'Glow':1.,'Brake':.35}.get(k,0.))
        if k[:5]=='Wheel' or k[:7]=='Caliper':
            y=-WY if k[-1]=='F' else WY
            for s in (1,-1): m=np.array([s,s if k[:5]=='Wheel' else 1.,1.]); q=t if m.prod()>0 else t[:,::-1]; o.append(dict(name=k,v=v*m+[s*WX,y,WZ],t=q,n=n*m,uv=None,c=c,g=g))
        else: o.append(dict(name=k,v=v,t=t,n=n,uv=uv if k=='Paint' else None,c=c,g=g,two=k=='Dark'))
    return o
def steer(path='race.npz'):
    D=np.load(os.path.join(H,path)); th=np.radians(TILT); a,b=np.cos(th),np.sin(th); R=np.array([[1,0,0],[0,a,-b],[0,b,a]]); return dict(name='steer',v=D['Steer_v'].astype(float)@R.T+[0,WHEEL[1]+BACK,WHEEL[2]+UP],t=D['Steer_t'],n=D['Steer_n'].astype(float)@R.T,uv=None,c=D['Steer_c'].astype(float))
def tex(): return np.minimum(np.asarray(Image.open(os.path.join(H,'DahoomCar_Paint.png')).convert('RGB')).astype(float)/255*1.35,1)
def driver():
    f=os.environ.get('DRV')
    if not f: return L.driver()
    d=np.load(os.path.join(H,f)); v=d['v']+np.array([0,BACK,UP]); n=d['n'] if 'n' in d.files else V.normals(v,d['t'].astype(np.int64)); return dict(name='driver',v=v,t=d['t'].astype(np.int64),n=n,uv=None,c=d['c'].astype(float))
if __name__=='__main__':
    P=car()+[steer()]+([] if os.environ.get('ALONE') else [driver()]); V.sheet(P,sys.argv[2:] or ['chasez','menu','225','end','back_high','front_high'],sys.argv[1],(900,520),2,tex())

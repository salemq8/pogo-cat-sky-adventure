"""look_open.py [out] [cams…] : pictures of the opened car (open_roof.py) with the stand-in driver"""
import numpy as np, sys, os, view as V, open_roof as O
from PIL import Image
from size import S,BACK,UP,WHEEL,TILT
K=.0062
def carparts(P,tex=True):
    o=[]
    for n,(m,v,t,nn,uv,c,g) in P.items():
        u=None if uv is None else np.stack([uv[:,0]/2048,1-uv[:,1]/2048],1); o.append(dict(name=n,v=v*K*S,t=t,n=nn,uv=u,c=c if c is not None else np.ones((len(v),3))*.1,g=g if g is not None else np.zeros(len(v)),two=n in('Inside',)))
    return o
def driver(path='build0/driver_mock.npz',back=BACK,up=UP):
    d=np.load(os.path.join(O.H,path)); v=d['v']+np.array([0,back,up]); return dict(name='driver',v=v,t=d['t'].astype(np.int64),n=V.normals(v,d['t']),uv=None,c=d['c'])
def cabin():
    d=np.load(os.path.join(O.H,os.environ.get('CAB','cabin.npz'))); a=dict(name='cabin',v=d['v'],t=d['t'],n=d['n'],uv=None,c=d['c'])
    s=np.load('E:/PogoCat/Tests/dahoom/w141/driver/steer.npz'); th=np.radians(TILT); c_,s_=np.cos(th),np.sin(th); v=s['v'].astype(float); R=np.array([[1,0,0],[0,c_,-s_],[0,s_,c_]]); v=v@R.T+[0,WHEEL[1]+BACK,WHEEL[2]+UP]; return [a,dict(name='steer',v=v,t=s['t'].astype(np.int64),n=V.normals(v,s['t']),uv=None,c=s['c'])]
if __name__=='__main__':
    B=os.path.join(O.H,'build0'); tex=np.minimum(np.asarray(Image.open(B+'/paint.png').convert('RGB')).astype(float)/255*1.35,1); P=O.open_car(O.load(B+'/model.npz')); out=sys.argv[1] if len(sys.argv)>1 else 'E:/PogoCat/Tests/dahoom/race/open1.png'; cams=sys.argv[2:] or ['chasez','menu','225','end','back_high','front_high']
    V.sheet(carparts(P)+cabin()+([] if os.environ.get('ALONE') else [driver()]),cams,out,(900,520),2,tex)

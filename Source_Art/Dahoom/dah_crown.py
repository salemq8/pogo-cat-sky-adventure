"""Dahoom, step 0b: the hair inside the wreath. Rig/Above.png shows it whole, only turned half a round against the back view (180): turned so that its whorl
falls on the whorl of 180 it gives both the relief and the colours of the crown -> build/crown.npz (chart T of dah_hair.py: x to his left, y to the front)."""
import numpy as np, os, sys
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter, distance_transform_edt, binary_dilation, zoom
H=os.path.dirname(os.path.abspath(__file__)); F=np.float32
DEG=float(os.environ.get('CROWN','152')); SC=.93; CEN=(315.,245.); OFF=(312.5,242.); MX,MY=.003015,.00310; A=np.radians(29); RC=np.array([0,.070,1.625]); RU=np.array([0,np.cos(A),-np.sin(A)]); RN=np.array([0,np.sin(A),np.cos(A)])
Z=4; LO=-100; N=200*Z                                                              # chart -100..100 px, Z samples per pixel
def pillow(r):
    """rounded locks between the drawn dark lines: 0 on the line, 1 on the crest of a lock; the lines are thinned to their middle, short bits left out"""
    from scipy.ndimage import label; from skimage.morphology import skeletonize
    q=gaussian_filter(r,1.4*Z); dark=q<-.38
    for v,least in ((True,60),(False,40)): l,n=label(dark==v); k=np.bincount(l.ravel())<least*Z*Z; k[0]=False; dark=np.where(k[l],not v,dark)
    g=(np.arange(N)+.5)/Z+LO; far=np.hypot(*np.meshgrid(g,g)); sk=skeletonize(dark&(far<93)); l,n=label(sk,np.ones((3,3))); k=np.bincount(l.ravel())<11*Z; k[0]=True; sk=~k[l]
    d=distance_transform_edt(~sk)/Z; return gaussian_filter(1-(1-np.clip(d/12.5,0,1))**2,.9*Z)
def make():
    a=np.asarray(Image.open(os.path.join(H,'ref','Dahoom','Rig','Above.png')).convert('RGB'),float)/255; yy,xx=np.mgrid[:a.shape[0],:a.shape[1]]; mx,mn=a.max(-1),a.min(-1); sat=(mx-mn)/np.maximum(mx,.03)
    hair=(mx<.42)&((sat<.62)|(mx<.13))&(a[...,1]-a[...,2]<.075)&(np.hypot(xx-CEN[0],yy-CEN[1])<98); hair&=~binary_dilation((sat>.64)&(mx>.27),iterations=1); c=a**2.2; w=hair.astype(float); base=np.where(hair[...,None],c,0); acc=np.zeros_like(c); wa=np.zeros(w.shape)
    for s in (0,1.2,2.4,5,10,22): k=(1. if s==0 else 10.**(-s*.9)); acc+=k*(base if s==0 else np.stack([gaussian_filter(base[...,i],s) for i in range(3)],-1)); wa+=k*(w if s==0 else gaussian_filter(w,s))
    c=np.nan_to_num(acc/np.maximum(wa,1e-30)[...,None],nan=.012)**(1/2.2); far=distance_transform_edt(~hair)
    g=(np.arange(N)+.5)/Z+LO; X,Y=np.meshgrid(g,g); t=np.radians(DEG); sx=CEN[0]+(X*np.cos(t)-Y*np.sin(t))*SC; sy=CEN[1]+(X*np.sin(t)+Y*np.cos(t))*SC; big=np.stack([map_coordinates(c[...,i],[sy,sx],order=3,mode='nearest') for i in range(3)],-1); f=map_coordinates(far,[sy,sx],order=1,mode='nearest')
    big=np.clip(big+(big-np.stack([gaussian_filter(big[...,i],Z*.9) for i in range(3)],-1))*.6,0,1); L=map_coordinates(c.mean(-1),[sy,sx],order=1,mode='nearest'); ok=(f<1.5).astype(float); m=lambda z,s:gaussian_filter(z*ok,s*Z)/np.maximum(gaussian_filter(ok,s*Z),1e-3)
    r=m(L,1.5)-m(L,9.); r/=np.std(r[np.hypot(X,Y)<75]); r=np.clip(r,-1.9,1.35); r=gaussian_filter(r,.9*Z)*np.clip((96-np.hypot(X,Y))/14,0,1); import dah_drawn as DR
    np.savez(os.path.join(H,'build','crown.npz'),c=DR.tone(big.astype(F),f),h=r.astype(F),p=pillow(r).astype(F)); print('crown relief',r.min().round(2),r.max().round(2),'whorl at chart',[(np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]])@np.array([359.4-CEN[0],252.3-CEN[1]])/SC).round(1)]); return big,r
_D={}
def _grid(P): x=P[...,0]/MX; y=-((P[...,1]-RC[1])*RU[1]+(P[...,2]-RC[2])*RU[2])/MY; return [(y-LO)*Z-.5,(x-LO)*Z-.5],np.hypot(x,y)
def load():
    if not _D: d=np.load(os.path.join(H,'build','crown.npz')); _D.update(c=d['c'],h=d['h'],p=d['p'])
    return _D
def relief(P): g,_=_grid(P); return map_coordinates(load()['h'],g,order=1,mode='constant',cval=0).astype(F)
def lobes(P):
    """height of the locks of the crown in metres: round like curls, deep between them (outline of 090, 135, 225, 270)"""
    g,_=_grid(P); f=lambda k,c:map_coordinates(load()[k],g,order=1,mode='constant',cval=c); return (-.0030+.0290*f('p',.6)+.0020*np.clip(f('h',0.),-1,1)).astype(F)
def colour(P): g,r=_grid(P); c=load()['c']; return np.stack([map_coordinates(c[...,i],g,order=1,mode='nearest') for i in range(3)],-1),r
if __name__=='__main__':
    b,r=make(); o=np.concatenate([np.clip(b/.5,0,1)**.7,np.repeat((np.clip(r/3.3+.55,0,1))[...,None],3,2),np.repeat(np.clip(pillow(r),0,1)[...,None],3,2)],1); Image.fromarray((o*255).astype(np.uint8)).save('E:/PogoCat/Tests/dahoom/crown_map.png')

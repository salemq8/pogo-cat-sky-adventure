"""3D points and corner coordinates of places read in the 225 drawing (zoom 3.2, origin 360,170) and the 180 drawing (origin 85,160)"""
import numpy as np, car_shape as S
from carfit_cams import _C, axes, project
from car_parts import ray, flatten
def cast(view,uv,fn=S.solid0,far=(1200,2800)):
    c=_C[view]; r,up,fw=axes(c); f,d,tx,ty,as_=c[3:]; uv=np.atleast_2d(np.asarray(uv,float)); A=(uv[:,0]-384)/f; B=-(uv[:,1]-256)/(f*as_); o=tx*r+ty*up-d*fw+np.array([0,0,130.]); D=A[:,None]*r+B[:,None]*up+fw; t=np.linspace(d-420,d+420,1400); P=o+D[:,None]*t[None,:,None]; g=fn(np.abs(P[...,0]),P[...,1],P[...,2]); k=np.argmax(g<0,1); ok=(g<0).any(1); a,b=t[np.maximum(k-1,0)],t[k]
    for _ in range(14): m=(a+b)/2; q=o+D*m[:,None]; h=fn(np.abs(q[:,0]),q[:,1],q[:,2]); a=np.where(h<0,a,m); b=np.where(h<0,m,b)
    p=o+D*((a+b)/2)[:,None]; p[~ok]=np.nan; return p
if __name__=='__main__':
    np.set_printoptions(precision=1,suppress=True); z=lambda L,o:np.array(L,float)/3.2+o
    F=dict(wing_top=[(105,690),(165,650),(300,620),(335,590),(375,530),(400,510),(448,508)],wing_low=[(105,690),(180,688),(290,665),(310,655),(345,610),(385,550),(410,530),(448,528)],leaf=[(95,478),(150,445),(200,432),(250,428),(300,426),(330,427),(320,445),(290,463),(200,473)])
    for k,L in F.items(): p=cast('225',z(L,(360,170))); print(k,'225\n',np.concatenate([p,flatten('r',p)],1))
    G=dict(wing_top=[(545,550),(290,552),(262,565),(205,665),(160,690),(115,735)],wing_low=[(545,575),(290,590),(215,735),(195,752),(125,752)],leaf=[(88,520),(120,482),(215,472),(190,502),(140,515)])
    for k,L in G.items():
        uv=z(L,(85,160)); q=np.stack([(374-uv[:,0])/1.521,(447.5-uv[:,1])/1.521],1); p=ray('r',q); print(k,'180\n',np.concatenate([p,flatten('r',p)],1))
    H=dict(wing=[(31,296),(42.5,316),(74,322.5),(86,331.7),(45,326),(29,304)],leaf=[(30,275.3),(50,275.3),(71.7,279),(81.7,288),(28,281)])
    for k,L in H.items(): L=np.array(L); q=np.stack([382.2-L[:,0],376.5-L[:,1]],1); p=ray('s',q); print(k,'090\n',np.concatenate([p,flatten('r',p)],1))

"""the cameras of the eight drawings: project(view, points) -> u, v (pixels of the drawing), depth, viewing direction"""
import numpy as np, os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../ref2_zip/Dahoom/Vehicle/Views/'); K=1.521; CEN=(384.,256.)
NN={'000':'000_Front','045':'045_Front_Right','090':'090_Right','135':'135_Rear_Right','180':'180_Rear','225':'225_Rear_Left','270':'270_Left','315':'315_Front_Left'}
_C=dict(zip(('315','045','225','135'),np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'build/fit.npz'))['C']))
def axes(c):
    yaw,pit,rol=c[:3]; a,b=np.radians(yaw),np.radians(pit); fw=np.array([np.sin(a)*np.cos(b),np.cos(a)*np.cos(b),-np.sin(b)]); r=np.array([np.cos(a),-np.sin(a),0.]); up=np.cross(r,fw); q=np.radians(rol); return r*np.cos(q)+up*np.sin(q),up*np.cos(q)-r*np.sin(q),fw
def project(v,P):
    x,y,z=np.asarray(P,float).T
    if v=='090': return 382.2-y,376.5-z,x,np.array([1.,0,0])
    if v=='270': return 387.2+y,376.5-z,-x,np.array([-1.,0,0])
    if v=='000': return 385.5+x*K,447-z*K,y,np.array([0,1.,0])
    if v=='180': return 374-x*K,447.5-z*K,-y,np.array([0,-1.,0])
    c=_C[v]; r,up,fw=axes(c); f,d,tx,ty,as_=c[3:]; q=np.stack([x,y,z-130.],-1); a,b,w=q@r-tx,q@up-ty,q@fw+d; return CEN[0]+f*a/w,CEN[1]-f*as_*b/w,w,fw

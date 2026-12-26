"""seat_export.py: the seated figure for whoever builds the cockpit -> race/driver_seated.npz, driver_left.npz, driver_right.npz (full lock) and driver_cheer.npz: v (n,3) metres in the kart (x = the car's left, y = to the back, z up, origin on the ground in the middle), t (m,3), c (n,3) rough colours 0..1, plus the numbers they were made with (json in 'info')"""
import numpy as np, os, sys, json
from PIL import Image
import dah_ride as DR, dah_tiles as TL
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(H,'race'); D=np.load(DR.B('model.npz')); UV=np.load(DR.B('uv.npz')); FI=np.load(DR.B('face.npz'))['mouth_in']; IM={}
def pix(n,u):
    if n not in IM: IM[n]=np.asarray(Image.open(os.path.join(H,'textures',n)).convert('RGB').resize((512,512),Image.BOX))[::-1]/255.
    a=IM[n]; j=np.clip((u*512).astype(int),0,511); return a[j[:,1],j[:,0]]
def colour(g,n,i,v,q):
    if f'{i}_c' in D.files: return D[f'{i}_c']
    if f'{i}_luv' in UV.files:
        l=UV[f'{i}_luv']; k=q[q>=0]; u=np.zeros((len(v),2)); u[k[::-1]]=l[::-1]; return pix('Dahoom_Body.png' if g=='Body' else 'Dahoom_Head.png',u)       # any one corner of every vertex
    u=D[f'{i}_uv'].copy()
    if n[:3]=='eye': return pix('Dahoom_Eyes.png',u*[.5,1]+[0 if n[-1]=='L' else .5,0])
    return pix('Dahoom_Head.png',TL.atlas_uv(n,u,FI if n=='mouth' else None))
def whole(r,flower=False):
    V,T,C,o=[],[],[],0
    for g,n,i,v,q in DR.mesh(r,flower): f=q[q[:,3]>=0]; V.append(v); C.append(colour(g,n,i,v,q)); T.append(np.concatenate([q[:,:3],f[:,[0,2,3]]])+o); o+=len(v)
    return np.concatenate(V).astype(np.float32),np.concatenate(T).astype(np.int32),np.concatenate(C).astype(np.float32)
def save(name,r,flower=False):
    v,t,c=whole(r,flower); f=os.path.join(OUT,name); np.savez(f+'.tmp.npz',v=v,t=t,c=c,info=json.dumps({k:x for k,x in DR.CAR.items()})); os.replace(f+'.tmp.npz',f+'.npz'); print(name,len(v),len(t),v.min(0).round(3),v.max(0).round(3))
if __name__=='__main__':
    import dah_clips as DC
    save('driver_seated',DR.seated('drive',0)); save('driver_left',DR.seated('drive',0,steer=-1)); save('driver_right',DR.seated('drive',0,steer=1))
    if hasattr(DC,'cheer'): save('driver_cheer',DR.seated('cheer',float(sys.argv[1]) if len(sys.argv)>1 else .6,ik=0),True)

"""tone.py : reads the painted tones of the bodywork out of the straight drawings (without ink lines, glass, lamps, wheels) -> build/tone.npz
side[y,z] from 270 (left side, no fuel door), front[x,z] from 000, rear[x,z] from 180; 2 samples per unit"""
import numpy as np, cv2, car_shape as S
from cgrid import D, NN
from PIL import Image
from scipy.ndimage import median_filter, gaussian_filter, binary_dilation, binary_erosion, map_coordinates
def load(v): return np.asarray(Image.open(D+NN[v]+'.png').convert('RGB')).astype(np.float32)
def clean(a,extra=None,hard=18,rel=.62,grow=1,line=6.5):
    """tones of the paint only; everything else is filled from the surroundings"""
    m=a.max(-1); sat=m-a.min(-1); blue=a[...,2]-a[...,0]; ok=(m>hard)&(m<104)&(sat<17)&(blue<1.5)
    if extra is not None: ok&=~extra
    lum=a.mean(-1); k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(8,8)); ok&=(cv2.morphologyEx(lum,cv2.MORPH_CLOSE,k)-lum)<line; g=lum.copy(); w=gaussian_filter(ok.astype(np.float32),7); g=gaussian_filter(np.where(ok,lum,0),7)/np.maximum(w,1e-4)
    for _ in range(2): ok&=lum>rel*g; w=gaussian_filter(ok.astype(np.float32),7); g=gaussian_filter(np.where(ok,lum,0),7)/np.maximum(w,1e-4)
    ok=binary_erosion(ok,iterations=grow); ok=ok&(gaussian_filter(ok.astype(np.float32),1.5)>.35); out=np.where(ok[...,None],a,0); w=ok.astype(np.float32); acc=out.copy(); W=w.copy()
    for s in (1.2,2.5,5,10,20,40):                                                                # fill from near to far
        ws=gaussian_filter(w,s); q=np.stack([gaussian_filter(out[...,k],s) for k in range(3)],-1)/np.maximum(ws,1e-5)[...,None]; t=np.clip((ws-.02)/.10,0,1)*(1-np.clip(W,0,1)); acc+=q*t[...,None]; W+=t
    acc/=np.maximum(W,1e-3)[...,None]; b=cv2.bilateralFilter(acc.astype(np.float32),7,9,2.2); return cv2.bilateralFilter(b,7,7,2.0),ok
def sample(img,u,v): return np.stack([map_coordinates(img[...,k],[v,u],order=1,mode='nearest') for k in range(3)],-1)
def main():
    out={}; R=2
    y,z=np.meshgrid(np.arange(-372,372,1/R),np.arange(10,276,1/R),indexing='ij'); a=load('270'); H,Wd=a.shape[:2]; vv,uu=np.mgrid[:H,:Wd]; wheel=np.zeros((H,Wd),bool); Y,Z=uu-387.2,376.5-vv
    for c in (S.WF,S.WR): wheel|=np.hypot(Y-c,np.maximum(Z-S.WZ,0))<73.5
    glass=(S.pdist(np.array([(-113,176.5),(-93.5,191.5),(-78,205),(-58.5,217),(-37.8,229),(-12.8,241),(10,247),(40,250.5),(75,251.7),(110,249.5),(140,244.5),(157,240.5),(180,234),(199,226.8),(216,218.5),(235,207.2),(202.2,186.2),(150,184.3),(66,181.7),(33,179.6),(-40,178.5)]),Y,Z)<2); bg=a.min(-1)>120; bad=np.zeros((H,Wd),bool); bad|=(np.abs(Y+144.5)<17)&(np.abs(Z-134.8)<8)
    for yc in (19,161.2): bad|=(np.abs(Y-yc)<21)&(np.abs(Z-161)<12)
    bad|=(Y>-90)&(Y<-36)&(Z>174)&(Z<212); t,ok=clean(a,wheel|glass|bad|binary_dilation(bg,iterations=3)); out['side']=sample(t,387.2+y,376.5-z)
    x,z2=np.meshgrid(np.arange(0,200,1/R),np.arange(10,276,1/R),indexing='ij')
    for nm,vw,u0,v0 in (('front','000',385.5,447.),('rear','180',374.,447.5)):
        a=load(vw); bg=a.min(-1)>120; t,ok=clean(a,binary_dilation(bg,iterations=3)); out[nm]=sample(t,u0+1.521*x,v0-1.521*z2)
    np.savez_compressed(S.B('tone.npz'),**{k:v.astype(np.float32) for k,v in out.items()}); L=lambda q:np.clip((np.rot90(q)/255)**.72*255,0,255).astype(np.uint8); s=L(out['side']); f=L(out['front']); r=L(out['rear']); pic=np.full((s.shape[0]+max(f.shape[0],r.shape[0])+8,s.shape[1],3),255,np.uint8); pic[:s.shape[0]]=s; pic[s.shape[0]+8:s.shape[0]+8+f.shape[0],:f.shape[1]]=f; pic[s.shape[0]+8:s.shape[0]+8+r.shape[0],f.shape[1]+20:f.shape[1]+20+r.shape[1]]=r; Image.fromarray(pic).save('E:/PogoCat/Tests/dahoom/car/tone.png'); print(pic.shape)
if __name__=='__main__': main()

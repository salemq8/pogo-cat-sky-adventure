"""The hair of the drawings as a colour field: flowers, skin, background and the ink round the silhouette are taken out and closed from the neighbouring hair.
at(view, P) looks up the colour a point of the model has in one of the drawings, trust(view, P) how close real drawn hair is."""
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt, label, binary_dilation, zoom
import dah_shape as D
H=os.path.dirname(os.path.abspath(__file__)); F=np.float32; Z=4
VIEWS=dict(F=(0,174.3,0),Q=(45,164.5,0),R=(90,166,0),U=(135,170,2),B=(180,174,-3.5),W=(225,168,-3),L=(270,163.5,-4.5),Z=(315,171,-4.5))
NAME=dict(F='000_Front',Q='045_Front_Right',R='090_Right',U='135_Back_Right',B='180_Back',W='225_Back_Left',L='270_Left',Z='315_Front_Left')
CACHE={}
PAL=np.array([[0,0,0],[.047,.034,.030],[.135,.101,.091],[.262,.207,.186],[.375,.303,.272],[.62,.52,.47]]); PL=PAL.mean(1)
def tone(c,far):
    """only hair colours: brightness from the drawing, hue from the palette of its hair (all of it where a flower was closed)"""
    l=c.mean(-1); p=np.stack([np.interp(l,PL,PAL[:,i]) for i in range(3)],-1); k=(.55+.45*np.clip(far/1.5,0,1))[...,None]; return (c*(1-k)+p*k).astype(F)
def field(v):
    if v in CACHE: return CACHE[v]
    if v=='F': CACHE[v]=large(); return CACHE[v]
    a=np.asarray(Image.open(os.path.join(H,'ref','Dahoom','Turnaround',NAME[v]+'.png')).convert('RGB').crop((0,0,338,215)),float)/255; mx,mn=a.max(-1),a.min(-1); sat=(mx-mn)/np.maximum(mx,.03)
    lab,_=label(mn>.80); bg=lab==lab[2,2]; bg|=lab==lab[2,-6]; ink=distance_transform_edt(~bg)<4.4; hue=a[...,1]-a[...,2]                                       # background and its outline
    hair=(mx<.46)&((sat<.46)|(mx<.10))&(hue<.075)&~ink; bad=(sat>.55)&(mx>.20); hair&=~binary_dilation(bad,iterations=1); lab,n=label(hair); sz=np.bincount(lab.ravel()); hair&=sz[lab]>25
    c=a**2.2; w=hair.astype(float); acc=np.zeros_like(c); wa=np.zeros(w.shape); base=np.where(hair[...,None],c,0)
    for s in (0,1.2,2.4,5,10,22): k=(1.0 if s==0 else 10.**(-s*.9)); acc+=k*(base if s==0 else np.stack([gaussian_filter(base[...,i],s) for i in range(3)],-1)); wa+=k*(w if s==0 else gaussian_filter(w,s))
    c=acc/np.maximum(wa,1e-30)[...,None]; c=np.where(np.isfinite(c),c,.012); far=distance_transform_edt(~hair)
    big=np.stack([zoom(c[...,i]**(1/2.2),Z,order=3,grid_mode=True,mode='nearest') for i in range(3)],-1); soft=np.stack([gaussian_filter(big[...,i],Z*.9) for i in range(3)],-1); big=np.clip(big+(big-soft)*.65,0,1)
    far=zoom(far,Z,order=1,grid_mode=True,mode='nearest').astype(F); CACHE[v]=(tone(big,far),far,hair); return CACHE[v]
def large():
    """front: from the large smile study (dah_smile.py), already 4 x the pixels of 000"""
    a=np.asarray(Image.open(os.path.join(H,'build','smile_in_000.png')).convert('RGB'),float)/255; mx,mn=a.max(-1),a.min(-1); sat=(mx-mn)/np.maximum(mx,.03); hue=a[...,1]-a[...,2]
    lab,_=label(mn>.80); bg=lab==lab[8,8]; bg|=lab==lab[8,-24]; ink=distance_transform_edt(~bg)<9.5; bad=(sat>.58)&(mx>.24); hair=(mx<.46)&((sat<.50)|(mx<.10))&(hue<.075)&~ink&~binary_dilation(bad,iterations=3); lab,n=label(hair); sz=np.bincount(lab.ravel()); hair&=sz[lab]>400
    c=a**2.2; w=hair.astype(float); acc=np.zeros_like(c); wa=np.zeros(w.shape); base=np.where(hair[...,None],c,0)
    for s in (0,2.5,6,14,34,80): k=(1.0 if s==0 else 10.**(-s*.28)); acc+=k*(base if s==0 else np.stack([gaussian_filter(base[...,i],s) for i in range(3)],-1)); wa+=k*(w if s==0 else gaussian_filter(w,s))
    c=(acc/np.maximum(wa,1e-30)[...,None]); far=(distance_transform_edt(~hair)/Z).astype(F); return tone(np.clip(np.where(np.isfinite(c),c,.012)**(1/2.2),0,1),far),far,hair
def pixel(v,P):
    a,cx,dy=VIEWS[v]; a=np.radians(a); x=P[...,0]*np.cos(a)-P[...,1]*np.sin(a); return cx+x/D.S,497.5+dy-P[...,2]/D.S
def look(v,px,py):
    big,far,_=field(v); co=[np.asarray(py)*Z-.5+.0,np.asarray(px)*Z-.5]; return np.stack([map_coordinates(big[...,i],co,order=1,mode='nearest') for i in range(3)],-1),map_coordinates(far,co,order=1,mode='nearest')
def at(v,P): return look(v,*pixel(v,P))
if __name__=='__main__':
    rows=[]
    for v in 'FRBLQUWZ':
        b,f,h=field(v); o=(np.clip(b/.34,0,1)**.62*255).astype(np.uint8); h=h[::4,::4] if v=='F' else h; m=np.repeat((h*255).astype(np.uint8)[...,None],3,2); rows.append(np.concatenate([o[::2,::2][:430],np.repeat(np.repeat(m,2,0),2,1)[:430]],1)[:, :1352])
    k=min(r.shape[1] for r in rows); A=np.concatenate([np.concatenate([r[:,:k] for r in rows[i:i+2]],1) for i in range(0,8,2)],0); im=Image.fromarray(A); im.resize((1800,round(1800*im.height/im.width))).save('E:/PogoCat/Tests/dahoom/drawn.png'); print(im.size)

"""outline.py: outer contour of the four straight drawings in car units (x his left, y back, z up), measured in the middle of the ink -> build/outline.npz"""
import numpy as np
from PIL import Image
from scipy.ndimage import label
D='../ref2_zip/Dahoom/Vehicle/Views/'; K=1.521; INK=2.4
def mask(f):
    a=np.asarray(Image.open(D+f+'.png').convert('RGB')).astype(float); m=a.max(-1)<112; l,n=label(m); s=np.bincount(l.ravel()); s[0]=0; m=l==s.argmax(); return m
def cols(m,top=True):
    u=np.arange(m.shape[1]); ok=m.any(0); f=np.argmax(m,0) if top else m.shape[0]-1-np.argmax(m[::-1],0); return u[ok]+.5,(f[ok]+INK if top else f[ok]+1-INK)
def rows(m,left=True):
    v=np.arange(m.shape[0]); ok=m.any(1); f=np.argmax(m,1) if left else m.shape[1]-1-np.argmax(m[:,::-1],1); return v[ok]+.5,(f[ok]+INK if left else f[ok]+1-INK)
if __name__=='__main__':
    O={}; r=mask('090_Right'); u,v=cols(r); O['top_y'],O['top_z']=382.2-u,376.5-v; u,v=cols(r,False); O['bot_y'],O['bot_z']=382.2-u,376.5-v; v,u=rows(r,False); O['nose_z'],O['nose_y']=376.5-v,382.2-u; v,u=rows(r); O['tail_z'],O['tail_y']=376.5-v,382.2-u
    l=mask('270_Left'); u,v=cols(l); O['top2_y'],O['top2_z']=u-387.2,376.5-v; v,u=rows(l); O['nose2_z'],O['nose2_y']=376.5-v,u-387.2; v,u=rows(l,False); O['tail2_z'],O['tail2_y']=376.5-v,u-387.2
    f=mask('000_Front'); v,a=rows(f); _,b=rows(f,False); O['front_z'],O['front_x'],O['front_xr']=(447-v)/K,(b-385.5)/K,(385.5-a)/K
    k=mask('180_Rear'); v,a=rows(k); _,b=rows(k,False); O['rear_z'],O['rear_x'],O['rear_xr']=(447.5-v)/K,(b-374)/K,(374-a)/K
    np.savez('build/outline.npz',**O); g=lambda a,b,t:np.interp(t,*zip(*sorted(zip(a,b))))
    print('top  y: z(090) z(270)'); print(' '.join(f'{y}:{g(O["top_y"],O["top_z"],y):.1f}/{g(O["top2_y"],O["top2_z"],y):.1f}' for y in range(-360,361,15)))
    print('nose z: y(090) y(270)'); print(' '.join(f'{z}:{g(O["nose_z"],O["nose_y"],z):.1f}/{g(O["nose2_z"],O["nose2_y"],z):.1f}' for z in range(18,190,6)))
    print('tail z: y(090) y(270)'); print(' '.join(f'{z}:{g(O["tail_z"],O["tail_y"],z):.1f}/{g(O["tail2_z"],O["tail2_y"],z):.1f}' for z in range(24,206,6)))
    print('front z: x left/right'); print(' '.join(f'{z}:{g(O["front_z"],O["front_x"],z):.1f}/{g(O["front_z"],O["front_xr"],z):.1f}' for z in range(0,264,8)))
    print('rear z: x right/left'); print(' '.join(f'{z}:{g(O["rear_z"],O["rear_x"],z):.1f}/{g(O["rear_z"],O["rear_xr"],z):.1f}' for z in range(0,276,8)))
    print('bottom y: z'); print(' '.join(f'{y}:{g(O["bot_y"],O["bot_z"],y):.1f}' for y in range(-360,361,20)))

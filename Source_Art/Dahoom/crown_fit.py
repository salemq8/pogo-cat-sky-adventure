"""the crown drawn from above (Rig/Above.png) against the crown drawn from behind (180), both in the chart T"""
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
import dah_hair as HA, dah_drawn as DR, dah_shape as D
a=np.asarray(Image.open('ref/Dahoom/Rig/Above.png').convert('RGB'),float)/255; mx,mn=a.max(-1),a.min(-1); hair=(mx<.30)&((mx-mn)<.10); yy,xx=np.mgrid[:a.shape[0],:a.shape[1]]; m=hair&(np.hypot(xx-315,yy-245)<95); print('hair circle x',xx[m].min(),xx[m].max(),'y',yy[m].min(),yy[m].max(),'mean',xx[m].mean().round(1),yy[m].mean().round(1))
G=np.arange(-95,96,.5); X,Y=np.meshgrid(G,G); px,py=312.5+X,242+Y                       # chart
P=HA.lay('T',px.ravel(),py.ravel(),np.full(px.size,.006),HA.form); N=HA.normal(P,HA.form); u,v=DR.pixel('B',P); c,far=DR.look('B',u,v); vis=(N@np.array([0,1.,0])>.12)&(far<1.0); b=c.reshape(X.shape+(3,)); vis=vis.reshape(X.shape); L=b.mean(-1); np.savez('build/crown_b.npz',L=L,vis=vis,b=b)
def rot(deg,s,cx=315.,cy=245.,dx=0,dy=0):
    t=np.radians(deg); x=(X-dx)*s; y=(Y-dy)*s; return cx+x*np.cos(t)-y*np.sin(t),cy+x*np.sin(t)+y*np.cos(t)
def get(im,q): return np.stack([map_coordinates(im[...,i],[q[1],q[0]],order=1,mode='nearest') for i in range(3)],-1)
def hp(z,m): w=gaussian_filter(m.astype(float),14)+1e-6; return z-gaussian_filter(z*m,14)/w
R=np.hypot(X,Y)<78; mm=vis&R; Lb=gaussian_filter(hp(L,mm),2); best=[]
for deg in range(0,360,6):
    for s in (.88,.96,1.04):
        z=gaussian_filter(get(a,rot(deg,s)).mean(-1),2.); z=hp(z,mm); c_=np.corrcoef(z[mm],Lb[mm])[0,1]; best.append((c_,deg,s))
best.sort(reverse=True); print(best[:8])
rows=[np.where(vis[...,None],b,.5*b+.4),get(a,rot(180,.96)),get(a,rot(best[0][1],best[0][2])),get(a,rot(0,.96))]; o=np.concatenate(rows,1); o=np.clip(o/.5,0,1)**.7; Image.fromarray((o*255).astype(np.uint8)).resize((1640,410)).save('E:/PogoCat/Tests/dahoom/crown_fit.png')

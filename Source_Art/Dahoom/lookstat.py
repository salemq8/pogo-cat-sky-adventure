"""lookstat.py folder "L1_sun ..." [n0 n]: median colours of skin, hair, sweater, joggers, shoes, yellow and red blossoms, leaves, teeth: the drawing against every setting"""
import sys, colorsys, numpy as np
from PIL import Image
D,names=sys.argv[1:3]; n0=int(sys.argv[3]) if len(sys.argv)>3 else 3; n=int(sys.argv[4]) if len(sys.argv)>4 else 7
def med(a,m): return '%02X%02X%02X'%tuple(int(round(v)) for v in np.median(a[m],0)) if m.sum()>25 else '------'
def stat(im,z):
    """im: picture, z: height in metres of every row"""
    a=np.asarray(im.convert('RGB')).astype(float); mx,mn=a.max(-1),a.min(-1); d=np.maximum(mx-mn,1e-3); r,g,b=a[...,0],a[...,1],a[...,2]; h=np.where(mx==r,(g-b)/d%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60; s=d/np.maximum(mx,1); Z=np.repeat(np.asarray(z)[:,None],a.shape[1],1); X=np.repeat(((np.arange(a.shape[1])+.5)/a.shape[1])[None],a.shape[0],0)
    o={}; c=np.abs(X-.5)<.30
    o['skin']=med(a,(Z>1.16)&(Z<1.50)&c&(h>10)&(h<34)&(s>.45)&(mx>95)); o['hair']=med(a,(Z>1.56)&(Z<1.66)&c&(mx<95)); hm=(Z>1.50)&(Z<1.70)&c&(mx<120)&((h<60)|(h>330)|(s<.35)); L=a.mean(-1)
    if hm.sum()>50: t=np.percentile(L[hm],88); o['hairlight']=med(a,hm&(L>=t))
    o['sweater']=med(a,(Z>.72)&(Z<.95)&(np.abs(X-.5)<.16)&(mx>60)); o['jogger']=med(a,(Z>.25)&(Z<.50)&(np.abs(X-.5)<.24)&(mx<130)); o['shoe']=med(a,(Z>.02)&(Z<.10)&c&(mx>130)&(s<.40)&((h<60))); o['yellow']=med(a,(Z>1.60)&(h>32)&(h<58)&(s>.45)&(mx>140)); o['orange']=med(a,(Z>1.60)&(h>13)&(h<27)&(s>.6)&(mx>140)); o['red']=med(a,(Z>1.60)&((h<11)|(h>352))&(s>.6)&(mx>90)); o['leaf']=med(a,(Z>1.45)&(h>58)&(h<110)&(s>.25)&(mx<170)&(mx>40)); o['teeth']=med(a,(Z>1.20)&(Z<1.30)&(np.abs(X-.5)<.2)&(s<.25)&(mx>120))
    return o
R=Image.open('ref/Dahoom/Turnaround/000_Front.png').convert('RGB'); S=.0038; r=R.crop((60,0,290,505)); ks=['skin','hair','hairlight','sweater','jogger','shoe','yellow','orange','red','leaf','teeth']; q=stat(r,[(497.5-v)*S for v in range(505)]); print(f"{'drawing':14s}",*[f'{k} {q.get(k,"------")}' for k in ks])
for nm in names.split():
    a=Image.open(f'E:/PogoCat/Tests/dahoom/{D}/look_{nm}.png'); W,H=a.size; k=max(1,n*1.15/4.1)*1.12*2/H
    for i in range(n0,n):
        cx=W/2-((n-1)*.5-i)*1.15/k; y0=int(H/2-(1.92-1.05)/k); y1=int(H/2+1.05/k); c=a.crop((int(cx-.45/k),y0,int(cx+.45/k),y1)); q=stat(c,[1.05-(y+.5-H/2)*k for y in range(y0,y1)]); print(f'{nm+" "+str(i-n0+1):14s}',*[f'{x} {q.get(x,"------")}' for x in ks])

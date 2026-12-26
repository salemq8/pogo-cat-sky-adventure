"""regions.py: borders of the coloured areas (lamps, glass, red bars) read from the straight drawings, in car units, left and right averaged -> printed polygons"""
import numpy as np, cv2
from PIL import Image
from scipy.ndimage import label
from carfit_cams import D, NN, K
def im(v): return np.asarray(Image.open(D+NN[v]+'.png').convert('RGB')).astype(float)
def conv(v,u,w): return ((u-385.5)/K,(447-w)/K) if v=='000' else ((u-374)/K,(447.5-w)/K) if v=='180' else (382.2-u,376.5-w) if v=='090' else (u-387.2,376.5-w)
def polys(v,m,amin=30,eps=.7,grow=0):
    m=np.kron(m.astype(np.uint8),np.ones((4,4),np.uint8)); m=(cv2.GaussianBlur(m*255,(0,0),2.2)>127).astype(np.uint8); cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); o=[]
    for c in cs:
        a=cv2.contourArea(c)/16
        if a<amin: continue
        p=cv2.approxPolyDP(c,eps*4,True)[:,0]/4.+.125; x,z=conv(v,p[:,0],p[:,1]); o.append((a,np.stack([x,z],1)))
    return sorted(o,key=lambda t:-t[0])
def show(title,v,m,**k):
    print('##',title,v)
    for a,p in polys(v,m,**k): print(f'  area {a:.0f}:',' '.join(f'({x:.1f},{z:.1f})' for x,z in p))
A={v:im(v) for v in ('000','180','090','270')}
sat=lambda a:a.max(-1)-a.min(-1)
def win(m,u0,v0,u1,v1): w=np.zeros_like(m); w[v0:v1,u0:u1]=m[v0:v1,u0:u1]; return w
f=A['000']; white=f.min(-1)>150; show('white in the lamps (left side)','000',win(white,560,200,650,380)); show('white in the lamps (right side)','000',win(white,120,200,212,380))
for v in ('090','270'): a=A[v]; show('white in the lamps',v,win(a.min(-1)>150,*((630,210,725,330) if v=='090' else (45,210,140,330)))); r=(a[...,0]>120)&(a[...,1]<110)&(a[...,2]<100); show('tail lamp red',v,win(r,*((30,185,110,265) if v=='090' else (655,185,740,265)))); r2=(a[...,0]>225)&(a[...,1]>85)&(a[...,1]<150); show('tail lamp bright',v,win(r2,*((30,185,110,265) if v=='090' else (655,185,740,265))),amin=15)
r=A['180']; red=(r[...,0]>120)&(r[...,1]<110)&(r[...,2]<100); show('red rear',"180",win(red,130,170,615,352)); br=(r[...,0]>225)&(r[...,1]>85)&(r[...,1]<150); show('bright rear','180',win(br,130,170,615,352),amin=15)
for v,b in (('000',(195,60,580,160)),('180',(195,60,550,140)),('090',(160,120,510,200)),('270',(260,120,610,200))): a=A[v]; g=(a[...,2]-a[...,0]>6)&(a.max(-1)>30)&(a.max(-1)<170); show('glass',v,win(g,*b),amin=60,eps=1.1)
for v,b in (('000',(345,250,426,295)),('180',(335,165,412,200))): a=A[v]; g=(a.max(-1)>120); show('emblem',v,win(g,*b),amin=200)
for v,b in (('090',(505,230,550,250)),('270',(220,230,265,250))): a=A[v]; g=(a.max(-1)>120); show('badge',v,win(g,*b),amin=40)

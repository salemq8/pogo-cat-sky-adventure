"""Track layout workbench: same closed Catmull-Rom as the game (KartTrack.cs). Prints length, tightest corners and clearances, draws a map."""
import numpy as np, sys
from PIL import Image, ImageDraw
# x, z, y, half width, grass
T={1:[(0,0,0,5,2.6),(0,40,0,5,2.6),(4,78,1.5,5,2.6),(26,104,3,5,2.4),(60,108,4,5,2.4),(86,90,4,5,2.4),(92,58,3,5,2.4),(74,34,2,5,2.4),(66,8,1,5,2.4),(84,-18,0,5,2.4),(82,-52,-1,5,2.4),(54,-72,-1.5,5,2.4),(24,-66,-1,5,2.4),(4,-40,0,5,2.6)],
2:[(0,0,0,4.8,2.4),(0,40,0,4.8,2.4),(-6,74,2,4.8,2.0),(-34,94,5,4.6,0),(-66,84,8,4.6,0),(-78,54,9,4.8,2.0),(-64,28,9,4.8,2.0),(-30,20,9.5,4.6,0),(6,18,10,4.6,0),(40,22,9,4.6,0),(66,38,6.5,4.8,2.0),(92,28,4,4.8,2.0),(98,-4,2,4.8,2.0),(78,-28,1,4.8,2.0),(46,-30,.5,4.6,0),(26,-48,0,4.6,2.0),(6,-44,0,4.8,2.4)],
3:[(0,0,0,4.8,0),(0,44,0,4.8,0),(2,84,3,4.6,0),(26,108,6,4.6,0),(54,96,8,4.6,0),(58,66,8,4.6,0),(82,48,7,4.6,0),(112,58,6,4.6,0),(138,40,5,4.6,0),(136,8,4,4.6,0),(108,-6,4,4.6,0),(80,4,5,4.6,0),(52,-8,6,4.6,0),(48,-42,5,4.6,0),(74,-64,3,4.6,0),(64,-94,1,4.6,0),(30,-98,0,4.6,0),(6,-76,0,4.6,0),(0,-40,0,4.8,0)]}
def sample(P):
    P=np.array(P,float); n=len(P); out=[]
    for i in range(n):
        a,b,c,d=P[(i-1)%n],P[i],P[(i+1)%n],P[(i+2)%n]
        t=np.arange(0,1,.01)[:,None]; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    q=np.concatenate(out); q=np.vstack([q,q[:1]]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:3],axis=0),axis=1))]; m=int(round(L[-1])); s=np.arange(m)*L[-1]/m
    return np.stack([np.interp(s,L,q[:,k]) for k in range(5)],1),L[-1]
im=Image.new('RGB',(1500,620),'white'); dr=ImageDraw.Draw(im)
for id,P in T.items():
    q,L=sample(P); p=q[:,:2]; n=len(p); d=np.roll(p,-3,0)-np.roll(p,3,0); h=np.arctan2(d[:,0],d[:,1]); k=np.angle(np.exp(1j*(np.roll(h,-3)-np.roll(h,3))))/6; R=1/np.maximum(np.abs(k),1e-6)
    ds=np.linalg.norm(p[:,None]-p[None],axis=2); idx=np.abs(np.arange(n)[:,None]-np.arange(n)[None]); idx=np.minimum(idx,n-idx); dy=np.abs(q[:,2][:,None]-q[:,2][None]); w=(q[:,3]+q[:,4]); gap=ds-w[:,None]-w[None]; gap[(idx<40)|(dy>5.0)]=99; slope=np.abs(np.roll(q[:,2],-3)-np.roll(q[:,2],3))/6
    c=[int(i) for i in np.where((R<np.roll(R,1))&(R<np.roll(R,-1))&(R<24))[0]]; node=[int(np.argmin(np.linalg.norm(p-np.array(a[:2]),axis=1)+0)) for a in P]
    print(id,'length',round(L),'min R',round(R.min(),1),'corners',[(i,round(R[i],1)) for i in c],'min gap',round(gap.min(),1),'at',np.unravel_index(gap.argmin(),gap.shape),'max slope',round(slope.max(),2),'turn total',round(np.degrees(k.sum()))); print('  node s',node)
    s=2.2; ox=(id-1)*490+ (60 if id==1 else 190 if id==2 else 30); X=lambda v:(ox+(v[0]+(20 if id==1 else 0))*s,310-v[1]*s)
    for i in range(n): r=w[i]*s; x,y=X(p[i]); c2=(90,200,90) if q[i,4]>.3 else (230,180,120); dr.ellipse((x-r,y-r,x+r,y+r),fill=c2)
    for i in range(n): r=q[i,3]*s; x,y=X(p[i]); dr.ellipse((x-r,y-r,x+r,y+r),fill=(70+int(q[i,2]*12),60,90))
    for i,a in enumerate(P): dr.text(X(a),str(i),fill='yellow')
im.save(sys.argv[1])

"""Layout workbench for the four Gulf tracks (same curve as KartTrack.cs): length, tightest corners, clearances, map."""
import numpy as np, sys
from PIL import Image, ImageDraw
T={4:[(0,0,0,5.2,1.6),(0,42,0,5.2,1.6),(-14,76,.4,5,1.6),(-12,114,1,5,1.6),(20,134,1.6,5,1.6),(52,116,2.4,5,1.6),(58,80,3.2,5,1),(86,56,4.6,4.8,0),(128,54,5.8,4.8,0),(170,56,5.8,4.8,0),(204,38,4.6,4.8,0),(208,0,3,5,1.4),(178,-22,2,5,1.6),(140,-14,1.4,5,1.6),(108,-38,1,5,1.6),(70,-34,.5,5,1.6),(42,-62,.2,5,1.6),(8,-68,0,5,1.6),(-2,-36,0,5.2,1.6)],
5:[(0,0,0,5.2,1.6),(0,46,0,5.2,1.6),(-10,90,1,5,1.6),(-42,116,2,5,1.6),(-84,110,3,5,1.6),(-108,78,3,5,1.6),(-94,42,2.6,5,1.4),(-58,30,2.6,4.8,1.2),(-44,-2,3.6,4.8,0),(-70,-28,5.2,4.8,0),(-106,-34,6.6,4.8,0),(-122,-68,6,4.8,1.2),(-94,-98,4,5,1.6),(-54,-96,2.4,5,1.6),(-22,-80,1,5,1.6),(-2,-46,0,5.2,1.6)],
6:[(0,0,0,5.2,2.4),(0,46,0,5.2,2.4),(16,84,1.2,5,2.2),(54,98,3.4,5,2.0),(90,80,6.2,5,2.0),(92,42,8.4,5,1.6),(62,10,9.4,5,0),(26,-16,9.6,4.8,0),(-14,-38,9.2,4.8,0),(-50,-34,8,5,1.6),(-80,-56,5.8,5,2.0),(-74,-94,3.4,5,2.0),(-36,-108,1.2,5,2.2),(-4,-86,0,5,2.4),(0,-44,0,5.2,2.4)],
7:[(0,0,0,5.4,1.4),(0,50,0,5.4,1.4),(4,98,0,5.4,1.4),(-12,140,1,5.2,1.4),(-50,150,2,5.2,1.4),(-80,124,3.2,5,1.2),(-74,86,4.6,5,0),(-46,62,5.6,5,0),(-50,28,6,5,0),(-82,8,5,5,0),(-118,0,4,5,1.2),(-134,-36,2.6,5.2,1.4),(-108,-68,1.2,5.2,1.4),(-68,-62,.6,5.2,1.4),(-42,-88,0,5.2,1.4),(-10,-80,0,5.2,1.4),(0,-44,0,5.4,1.4)]}
def sample(P):
    P=np.array(P,float); n=len(P); out=[]
    for i in range(n):
        a,b,c,d=P[(i-1)%n],P[i],P[(i+1)%n],P[(i+2)%n]; t=np.arange(0,1,.01)[:,None]; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    q=np.concatenate(out); q=np.vstack([q,q[:1]]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:3],axis=0),axis=1))]; m=int(round(L[-1])); s=np.arange(m)*L[-1]/m
    return np.stack([np.interp(s,L,q[:,k]) for k in range(5)],1),L[-1]
im=Image.new('RGB',(1700,860),'white'); dr=ImageDraw.Draw(im)
for id,P in T.items():
    q,L=sample(P); p=q[:,:2]; n=len(p); d=np.roll(p,-3,0)-np.roll(p,3,0); h=np.arctan2(d[:,0],d[:,1]); k=np.angle(np.exp(1j*(np.roll(h,-3)-np.roll(h,3))))/6; R=1/np.maximum(np.abs(k),1e-6)
    ds=np.linalg.norm(p[:,None]-p[None],axis=2); idx=np.abs(np.arange(n)[:,None]-np.arange(n)[None]); idx=np.minimum(idx,n-idx); w=(q[:,3]+q[:,4]); gap=ds-w[:,None]-w[None]; gap[(idx<40)|(np.abs(q[:,2][:,None]-q[:,2][None])>5)]=99; slope=np.abs(np.roll(q[:,2],-3)-np.roll(q[:,2],3))/6
    c=[int(i) for i in np.where((R<np.roll(R,1))&(R<np.roll(R,-1))&(R<30))[0]]; node=[int(np.argmin(np.linalg.norm(p-np.array(a[:2]),axis=1))) for a in P]
    straight=[]; i=0
    while i<n:
        if R[i]>55:
            j=i
            while j<n and R[j]>55: j+=1
            if j-i>14: straight.append((i,j))
            i=j
        else: i+=1
    print(id,'length',round(L),'min R',round(R.min(),1),'corners',[(i,round(R[i])) for i in c],'min gap',round(gap.min(),1),'max slope',round(slope.max(),2)); print('  node s',node); print('  straights',straight)
    s=1.75; cx,cz=(p.min(0)+p.max(0))/2; ox=425*((id-4))+212; X=lambda v:(ox+(v[0]-cx)*s,430-(v[1]-cz)*s)
    for i in range(n): r=w[i]*s; x,y=X(p[i]); dr.ellipse((x-r,y-r,x+r,y+r),fill=(90,200,90) if q[i,4]>.3 else (230,180,120))
    for i in range(n): r=q[i,3]*s; x,y=X(p[i]); dr.ellipse((x-r,y-r,x+r,y+r),fill=(70+int(q[i,2]*12),60,90))
    for i in range(0,n,25): dr.text(X(p[i]),str(i),fill='white')
    dr.text((ox-30,30),str(id),fill='black')
im.save('renders/tracks.png')

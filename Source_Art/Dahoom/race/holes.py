"""holes.py : looks at the car from all around without hiding back faces and reports every place where the inside of a surface would be seen (in the game: a hole). Writes a picture with those places in magenta"""
import numpy as np, numba as nb, sys, math, look_race as R, view as V
from PIL import Image
@nb.njit(cache=True)
def ras(P,T,pid,zb,idb,fac,w,h):
    for k in range(len(T)):
        a,b,c=T[k]; x0,y0,q0=P[a]; x1,y1,q1=P[b]; x2,y2,q2=P[c]
        if q0<=0 or q1<=0 or q2<=0: continue
        ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if ar==0: continue
        for yy in range(max(int(min(y0,y1,y2)),0),min(int(max(y0,y1,y2))+2,h)):
            for xx in range(max(int(min(x0,x1,x2)),0),min(int(max(x0,x1,x2))+2,w)):
                px,py=xx+.5,yy+.5; w0=((x1-px)*(y2-py)-(x2-px)*(y1-py))/ar; w1=((x2-px)*(y0-py)-(x0-px)*(y2-py))/ar; w2=1-w0-w1
                if w0<0 or w1<0 or w2<0: continue
                q=w0*q0+w1*q1+w2*q2
                if q<=zb[yy,xx]+1e-5: continue
                zb[yy,xx]=q; idb[yy,xx]=pid*1000000+k; fac[yy,xx]=1 if ar>0 else -1
P=R.car(); W=700; H=480; tot={}; pics=[]; views=[(y,p) for y in range(0,360,30) for p in (4,24,48)]+[(0,85),(180,85)]
for yaw,pit in views:
    e,t,f=V.orbit(yaw,pit,4.2,(0,0,.52),40); cam=V.camera(e,t,f,W,H); zb=np.zeros((H,W)); idb=np.full((H,W),-1,np.int64); fac=np.zeros((H,W),np.int8)
    for i,p in enumerate(P): ras(cam(np.asarray(p['v'],float)),np.ascontiguousarray(p['t'],dtype=np.int64),i,zb,idb,fac,W,H)
    bad=(fac==1)
    for i,p in enumerate(P):
        if p.get('two'): bad&=~(idb//1000000==i)
    n=int(bad.sum())
    if n:
        w=idb[bad]; 
        for i in np.unique(w//1000000): q=w[w//1000000==i]%1000000; c=P[i]['v'][P[i]['t'][q]].mean(1); tot.setdefault(P[i]['name'],[]).append(c)
    pics.append((n,yaw,pit,bad,(e,t,f)))
for k,c in tot.items():
    c=np.concatenate(c); l=np.round(c/.12).astype(int); u,i,n=np.unique(l,axis=0,return_inverse=True,return_counts=True); print(k,len(c),'pixels')
    for j in np.argsort(-n)[:9]:
        if n[j]>12: w=c[i.reshape(-1)==j]; print('    %5d  x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%(n[j],w[:,0].min(),w[:,0].max(),w[:,1].min(),w[:,1].max(),w[:,2].min(),w[:,2].max()))
pics.sort(key=lambda q:-q[0]); print('worst views',[(q[0],q[1],q[2]) for q in pics[:8]]); s=Image.new('RGB',(W*3,H*2))
for j,(n,y,p,bad,cam) in enumerate(pics[:6]):
    m=np.asarray(V.shot(P,cam,(W,H),R.tex(),1)).copy(); m[bad]=(255,0,255); s.paste(Image.fromarray(m),(W*(j%3),H*(j//3)))
s.save(sys.argv[1] if len(sys.argv)>1 else 'E:/PogoCat/Tests/dahoom/race/holes.png')

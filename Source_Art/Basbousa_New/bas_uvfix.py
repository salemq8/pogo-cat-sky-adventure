"""Step 6b: single faces that the unwrap laid on top of another part get their own free spot in the atlas (they showed as dark dots)."""
import numpy as np, os
H=os.path.dirname(os.path.abspath(__file__)); D=np.load(os.path.join(H,'build','model.npz')); U=dict(np.load(os.path.join(H,'build','uv.npz'))); N=2048; own=np.full((N,N),-1,int); faces=[]
def fill(u,val,grow=0):
    n=0
    for t in ((0,1,2),(0,2,3))[:len(u)-2]:
        a,b,d=u[list(t)]; e=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])
        if abs(e)<1e-9: continue
        x0,y0=np.maximum(np.floor(np.minimum(np.minimum(a,b),d)).astype(int),0); x1,y1=np.minimum(np.ceil(np.maximum(np.maximum(a,b),d)).astype(int)+1,N); X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); w1=((X-a[0])*(d[1]-a[1])-(Y-a[1])*(d[0]-a[0]))/e; w2=((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/e; m=(w1>-.02)&(w2>-.02)&(w1+w2<1.02); own[Y[m].astype(int),X[m].astype(int)]=val
for i in (0,1):
    q=D[f'{i}_q']; uv=U[f'{i}_luv']*N; L=0
    for f in q: c=4 if f[3]>=0 else 3; faces.append((i,L,c,D[f'{i}_v'][f[:c]].mean(0))); fill(uv[L:L+c],len(faces)-1); L+=c
bad=[]
for k,(i,L,c,p) in enumerate(faces):
    m=(U[f'{i}_luv'][L:L+c].mean(0)*N).astype(int); o=own[m[1],m[0]]
    if o>=0 and np.linalg.norm(faces[o][3]-p)>.03: bad.append(k)
used=own>=0; I=np.pad(used.cumsum(0).cumsum(1),((1,0),(1,0))); taken=[]
for k in bad:
    i,L,c,p=faces[k]; u=U[f'{i}_luv'][L:L+c]*N; u=u-u.min(0); s=int(np.ceil(u.max()))+10
    y,x=np.mgrid[0:int(.92*N)-s:4,0:N-s:4]; free=(I[y+s,x+s]-I[y,x+s]-I[y+s,x]+I[y,x])==0
    for a,b,e in taken: free&=(x+s<a)|(x>a+e)|(y+s<b)|(y>b+e)
    j=np.flatnonzero(free.ravel())[0]; x0,y0=int(x.ravel()[j]),int(y.ravel()[j]); taken.append((x0,y0,s)); U[f'{i}_luv'][L:L+c]=((u+np.array([x0,y0])+5)/N).astype(np.float32)
np.savez(os.path.join(H,'build','uv.npz'),**U); print('moved',len(bad),'faces to free spots')

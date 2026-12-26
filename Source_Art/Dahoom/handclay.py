"""handclay.py out.png [open]: the hand alone, painted, from the sides of the drawings"""
import sys, math, numpy as np, dah_hand as DH
from skimage.measure import marching_cubes
from PIL import Image, ImageDraw
import numba as nb
op='open' in sys.argv; f=DH.open_ if op else DH.fist; lo,hi,h=(-.03,-.14,-.10),(.26 if op else .175,.11,.10),.0022; ax=[np.arange(a,b,h) for a,b in zip(lo,hi)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); D=np.concatenate([f(g.reshape(-1,3)) for g in np.array_split(G,12,0)]).reshape(G.shape[:3]); v,t,_,_=marching_cubes(D,0,spacing=(h,)*3); v+=np.array(lo); t=t[:,::-1]
fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); 
if (fn*(v[t].mean(1)-v.mean(0))).sum()<0: t=t[:,::-1]; fn=-fn
n=np.zeros_like(v); [np.add.at(n,t[:,k],fn) for k in range(3)]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; col=DH.paint(v,n,not op)**2.2
@nb.njit(cache=True)
def ras(X,Z,N,C,W,H,L,Vd):
    zb=np.full((H,W),1e9); im=np.ones((H,W,3))
    for k in range(len(X)):
        ax,ay=X[k,0]; bx,by=X[k,1]; cx,cy=X[k,2]; e=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
        if e>=-1e-12: continue
        for yy in range(max(int(min(ay,by,cy)),0),min(int(max(ay,by,cy))+1,H-1)+1):
            for xx in range(max(int(min(ax,bx,cx)),0),min(int(max(ax,bx,cx))+1,W-1)+1):
                p,q=xx+.5,yy+.5; w1=((p-ax)*(cy-ay)-(q-ay)*(cx-ax))/e; w2=((bx-ax)*(q-ay)-(by-ay)*(p-ax))/e; w0=1-w1-w2
                if w0<0 or w1<0 or w2<0: continue
                z=w0*Z[k,0]+w1*Z[k,1]+w2*Z[k,2]
                if z>=zb[yy,xx]: continue
                zb[yy,xx]=z; nn=w0*N[k,0]+w1*N[k,1]+w2*N[k,2]; nn=nn/math.sqrt((nn*nn).sum()); s=min(max(((nn*L).sum()+.55)/1.165,0.),1.); lit=s*s*(3-2*s); im[yy,xx]=(w0*C[k,0]+w1*C[k,1]+w2*C[k,2])*(.45+.57*lit+.09*(1-lit))
    return im
S=1900; W,H=int(.24*S),int((.30 if op else .20)*S); out=[]
def shot(d,up,name):
    d=np.array(d,float); d/=np.linalg.norm(d); up=np.array(up,float); up-=d*(up@d); up/=np.linalg.norm(up); r=np.cross(up,d); c=np.array([.10 if op else .070,0,0]); X=np.stack([(v-c)@r*S+W/2,H/2-(v-c)@up*S],-1); L=d*.62-r*.42+up*.66; L/=np.linalg.norm(L); im=ras(X[t],-(v@d)[t],n[t],col[t],W,H,L,d); i=Image.fromarray((np.clip(im,0,1)**(1/2.2)*255).astype(np.uint8)).resize((W//2*2//2*1,H//2*2//2*1),Image.BOX); ImageDraw.Draw(i).text((4,3),name,fill=(200,0,0)); out.append(i)
dn=(-1,0,0)
for d,name in (((0,-1,0),'front (000 left hand)'),((0,0,1),'outside (270)'),((0,1,0),'back (180 left hand)'),((0,0,-1),'inside'),((0,-1,1),'315'),((0,1,1),'225'),((0,-1,-1),'045 left')): shot(d,dn,name)
shot((0,-.25,-1),(0,-1,0),'offer: palm side, thumb up')
w,hh=out[0].size; o=Image.new('RGB',(w*4,hh*2),'white'); [o.paste(i,((k%4)*w,(k//4)*hh)) for k,i in enumerate(out)]; o=o.resize((o.width*2,o.height*2),Image.BICUBIC) if o.width<1000 else o; o.save(sys.argv[1]); print(o.size)

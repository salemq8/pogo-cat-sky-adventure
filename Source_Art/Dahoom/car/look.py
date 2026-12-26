"""look.py out.png zoom "view[:x0,y0,x1,y1]" ... [cols=2] [lit=0.35] [lift=1] [ref=1]: painted model (build/model.npz + paint.png) beside the drawings, seen from their cameras"""
import sys, json, numpy as np, numba as nb, car_shape as S
from PIL import Image, ImageDraw
from carfit_cams import project, NN, D
A=[a for a in sys.argv[1:] if '=' not in a]; O=dict(a.split('=',1) for a in sys.argv[1:] if '=' in a); LIT=float(O.get('lit','.3'))
@nb.njit(cache=True)
def ras(U,V,Z,T,N,C,G,UV,tex,has,w,h,L,Dv,lit,im,zb,cull):
    H=tex.shape[0]
    for k in range(len(T)):
        a,b,c=T[k]; x0,y0,x1,y1,x2,y2=U[a],V[a],U[b],V[b],U[c],V[c]; ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if ar==0 or (cull and ar>0): continue
        for yy in range(max(int(min(y0,y1,y2)),0),min(int(max(y0,y1,y2))+2,h)):
            for xx in range(max(int(min(x0,x1,x2)),0),min(int(max(x0,x1,x2))+2,w)):
                px,py=xx+.5,yy+.5; w0=((x1-px)*(y2-py)-(x2-px)*(y1-py))/ar; w1=((x2-px)*(y0-py)-(x0-px)*(y2-py))/ar; w2=1-w0-w1
                if w0<0 or w1<0 or w2<0: continue
                z=w0*Z[a]+w1*Z[b]+w2*Z[c]
                if z>=zb[yy,xx]: continue
                nx,ny,nz=w0*N[a,0]+w1*N[b,0]+w2*N[c,0],w0*N[a,1]+w1*N[b,1]+w2*N[c,1],w0*N[a,2]+w1*N[b,2]+w2*N[c,2]; l=np.sqrt(nx*nx+ny*ny+nz*nz)+1e-9; d=(nx*L[0]+ny*L[1]+nz*L[2])/l; s=min(max((d+.3)/.9,0.),1.); s=s*s*(3-2*s); g=w0*G[a]+w1*G[b]+w2*G[c]; q=1-lit*(1-s)*1.15+lit*.35*s
                if g>.5: q=1.
                if has:
                    u,v=w0*UV[a,0]+w1*UV[b,0]+w2*UV[c,0]-.5,w0*UV[a,1]+w1*UV[b,1]+w2*UV[c,1]-.5; i,j=int(v),int(u); fv,fu=v-i,u-j; i=min(max(i,0),H-2); j=min(max(j,0),H-2)
                    for e in range(3): im[yy,xx,e]=min(((tex[i,j,e]*(1-fu)+tex[i,j+1,e]*fu)*(1-fv)+(tex[i+1,j,e]*(1-fu)+tex[i+1,j+1,e]*fu)*fv)*q,1.)
                else:
                    for e in range(3): im[yy,xx,e]=min((w0*C[a,e]+w1*C[b,e]+w2*C[c,e])*q,1.)
                zb[yy,xx]=z
def parts():
    M=np.load(S.B('model.npz')); R=np.load(S.B('more.npz')); P=[]
    for i,(n,m) in enumerate(json.loads(str(M['meta']))): v=M[f'{i}_v'].astype(float); k=len(v); P.append((n,m,v,M[f'{i}_t'].astype(np.int64),M[f'{i}_n'].astype(float),M[f'{i}_uv'].astype(float) if f'{i}_uv' in M.files else None,M[f'{i}_c'].astype(float) if f'{i}_c' in M.files else np.ones((k,3)),M[f'{i}_g'].astype(float) if f'{i}_g' in M.files else np.zeros(k)))
    return P
def render(P,tex,view,box,z,ss=2):
    x0,y0,x1,y1=box; w,h=int((x1-x0)*z),int((y1-y0)*z); s=z*ss; im=np.ones((h*ss,w*ss,3))*np.array([.992,.965,.94]); zb=np.full((h*ss,w*ss),1e9)
    for n,m,v,t,nn,uv,c,g in P:
        u,q,zz,dr=project(view,v); k=((u[t]>x0-3)&(u[t]<x1+3)&(q[t]>y0-3)&(q[t]<y1+3)).any(1); right=np.cross(dr,[0,0,1.]); L=-dr*.62-right*.42+np.array([0,0,1.])*.66; L/=np.linalg.norm(L); ras((u-x0)*s,(q-y0)*s,zz,t[k].astype(np.int64),nn,c,g,uv if uv is not None else np.zeros((1,2)),tex,uv is not None,w*ss,h*ss,L,dr,LIT,im,zb,False)
    return Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).resize((w,h),Image.BOX)
def main():
    z=float(A[1]); tex=np.asarray(Image.open(S.B(O.get('tex','paint.png'))).convert('RGB')).astype(float)/255; P=parts(); cells=[]; lift=float(O.get('lift','1'))
    for a in A[2:]:
        vw,_,b=a.partition(':'); box=[float(k) for k in b.split(',')] if b else (0,0,768,480); m=render(P,tex,vw,box,z); r=Image.open(D+NN[vw]+'.png').convert('RGB').crop(tuple(int(k) for k in box)).resize(m.size,Image.LANCZOS); c=[r,m] if O.get('ref','1')=='1' else [m]
        if lift: c=[x.point(lambda p:min(255,int((p/255)**(1-.28*lift)*255))) for x in c]
        o=Image.new('RGB',(sum(x.width+4 for x in c),m.height+4),'white'); x=0
        for q in c: o.paste(q,(x,0)); x+=q.width+4
        ImageDraw.Draw(o).text((5,4),vw,fill=(255,60,60)); cells.append(o)
    n=int(O.get('cols','2')); rows=[cells[i:i+n] for i in range(0,len(cells),n)]; s=Image.new('RGB',(max(sum(c.width for c in r) for r in rows),sum(max(c.height for c in r) for r in rows)),'white'); y=0
    for r in rows:
        x=0
        for c in r: s.paste(c,(x,y)); x+=c.width
        y+=max(c.height for c in r)
    s.save('E:/PogoCat/Tests/dahoom/car/'+A[0]); print(A[0],s.size)
if __name__=='__main__': main()

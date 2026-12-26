"""carview.py out.png "000 090 315 ..." [cols] [w=700] [parts=rough] [ink=1]: the model from the eight cameras of the drawings (drawing | model | model with the ink of the drawing)"""
import sys, os, numpy as np, numba as nb
from PIL import Image, ImageDraw
from carfit_cams import project, NN, D
HERE=os.path.dirname(os.path.abspath(__file__)); B=lambda n:os.path.join(HERE,'build',n)
A=[a for a in sys.argv[1:] if '=' not in a]; O=dict(a.split('=',1) for a in sys.argv[1:] if '=' in a); out,views=(A+['x.png'])[0],(A[1] if len(A)>1 else '000').split(); COLS=int(A[2]) if len(A)>2 and __name__=='__main__' else 2; W=int(O.get('w','700')); SS=2
@nb.njit(cache=True)
def raster(U,V,Z,T,Nn,C,G,w,h,L,D_,im,zb):
    for k in range(len(T)):
        a,b,c=T[k]; x0,y0,x1,y1,x2,y2=U[a],V[a],U[b],V[b],U[c],V[c]; ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if ar==0: continue
        for yy in range(max(int(min(y0,y1,y2)),0),min(int(max(y0,y1,y2))+2,h)):
            for xx in range(max(int(min(x0,x1,x2)),0),min(int(max(x0,x1,x2))+2,w)):
                px,py=xx+.5,yy+.5; w0=((x1-px)*(y2-py)-(x2-px)*(y1-py))/ar; w1=((x2-px)*(y0-py)-(x0-px)*(y2-py))/ar; w2=1-w0-w1
                if w0<0 or w1<0 or w2<0: continue
                z=w0*Z[a]+w1*Z[b]+w2*Z[c]
                if z>=zb[yy,xx]: continue
                n=w0*Nn[k,0]+w1*Nn[k,1]+w2*Nn[k,2]; l=np.sqrt((n*n).sum())+1e-9; n=n/l; e=w0*G[a]+w1*G[b]+w2*G[c]
                if (n*D_).sum()>0.02 and e<2: n=n*1.0; im[yy,xx,0]=.75; im[yy,xx,1]=.1; im[yy,xx,2]=.7; zb[yy,xx]=z; continue      # back side: shows up in pink
                up=n[2]*.5+.5; s=min(max(((n*L).sum()+.45)/.98,0.),1.); lit=s*s*(3-2*s); fr=(1-min(abs((n*D_).sum()),1.))**3*.05*(.3+.7*up)
                for d in range(3): cc=w0*C[a,d]+w1*C[b,d]+w2*C[c,d]; im[yy,xx,d]=min(cc*(1 if e>.5 else .40+.35*up+.42*lit)+(fr if e<=.5 else 0),1.)
                zb[yy,xx]=z
def load(n):
    d=np.load(B(n+'.npz')); v,t=d['v'].astype(float),d['t'].astype(np.int64); c=d['c'].astype(float) if 'c' in d.files else np.tile([.235,.215,.20],(len(v),1)); g=d['g'].astype(float) if 'g' in d.files else np.zeros(len(v))
    if 'n' in d.files: nn=d['n'].astype(float); nn=nn[t] if nn.shape[0]==len(v) and nn.ndim==2 else nn
    else:
        fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); vn=np.zeros_like(v); [np.add.at(vn,t[:,k],fn) for k in range(3)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12; nn=vn[t]
    if 'whole' not in d.files: m=np.array([-1.,1,1]); k=len(v); v=np.concatenate([v,v*m]); t=np.concatenate([t,t[:,::-1]+k]); nn=np.concatenate([nn,nn[:,::-1]*m]); c=np.concatenate([c,c]); g=np.concatenate([g,g])
    return v,t,nn,c,g
def main():
    P=[load(n) for n in O.get('parts','rough').split(',')]; rows=[]
    for vw in views:
        d=Image.open(D+NN[vw]+'.png').convert('RGB'); s=W*SS/768; h=int(480*s); im=np.ones((h,W*SS,3))*np.array([.992,.965,.94]); zb=np.full((h,W*SS),1e9)
        for v,t,nn,c,g in P:
            u,q,z,dr=project(vw,v); right=np.cross(dr,[0,0,1.]); L=-dr*.62-right*.42+np.array([0,0,1.])*.66; L/=np.linalg.norm(L); raster(u*s,q*s,z,t,nn,c,g,W*SS,h,L,dr,im,zb)
        m=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).resize((W,h//SS),Image.BOX); r=d.crop((0,0,768,480)).resize(m.size,Image.LANCZOS); cells=[r,m]
        if O.get('lift','1')=='1': cells=[x.point(lambda p:min(255,int((p/255)**.72*255))) for x in cells]
        if O.get('ink','1')=='1': a=np.asarray(r).astype(float); b=np.asarray(cells[1]).astype(float); ink=np.clip((44-a.max(-1))/22,0,1)[...,None]; cells.append(Image.fromarray((b*(1-ink)+np.array([20,90,255.])*ink).astype(np.uint8)))
        if O.get('ref','1')=='0': cells=cells[1:]
        o=Image.new('RGB',(sum(x.width for x in cells),cells[0].height)); x=0
        for q in cells: o.paste(q,(x,0)); x+=q.width
        ImageDraw.Draw(o).text((5,4),vw,fill=(220,0,0)); rows.append(o)
    n=(len(rows)+COLS-1)//COLS; w,h=rows[0].size; s=Image.new('RGB',(w*min(COLS,len(rows)),h*n),'white'); [s.paste(o,((i%COLS)*w,(i//COLS)*h)) for i,o in enumerate(rows)]; s.save('E:/PogoCat/Tests/dahoom/car/'+out); print(out,s.size)
if __name__=='__main__': main()

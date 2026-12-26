"""carzoom.py out.png zoom "view:x0,y0,x1,y1" ... [parts=all] [lift=1] [ink=1]: enlarged windows, drawing left, model right (model rasterised at 2x of the zoom)"""
import sys, numpy as np
from PIL import Image, ImageDraw
import carview as V
from carview import raster, load, project, D, NN, O
A=[a for a in sys.argv[1:] if '=' not in a]
def main():
    z=float(A[1]); P=[load(n) for n in O.get('parts','all').split(',')]; rows=[]; lift=O.get('lift','1')=='1'
    for a in A[2:]:
        vw,b=a.split(':'); x0,y0,x1,y1=[float(k) for k in b.split(',')]; w,h=int((x1-x0)*z),int((y1-y0)*z); s=2*z; im=np.ones((h*2,w*2,3))*np.array([.992,.965,.94]); zb=np.full((h*2,w*2),1e9)
        for v,t,nn,c,g in P:
            u,q,zz,dr=project(vw,v); m=((u[t]>x0-3)&(u[t]<x1+3)&(q[t]>y0-3)&(q[t]<y1+3)).any(1); right=np.cross(dr,[0,0,1.]); L=-dr*.62-right*.42+np.array([0,0,1.])*.66; L/=np.linalg.norm(L); raster((u-x0)*s,(q-y0)*s,zz,t[m],nn[m],c,g,w*2,h*2,L,dr,im,zb)
        m=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).resize((w,h),Image.BOX); r=Image.open(D+NN[vw]+'.png').convert('RGB').crop((int(x0),int(y0),int(x1),int(y1))).resize((w,h),Image.LANCZOS); cells=[r,m]
        if lift: cells=[x.point(lambda p:min(255,int((p/255)**.72*255))) for x in cells]
        if O.get('ink')=='1': q_=np.asarray(r).astype(float); e=np.asarray(cells[1]).astype(float); k=np.clip((44-q_.max(-1))/22,0,1)[...,None]*.6; cells.append(Image.fromarray((e*(1-k)+np.array([20,90,255.])*k).astype(np.uint8)))
        o=Image.new('RGB',(sum(x.width+4 for x in cells),h),'white'); x=0
        for q in cells: o.paste(q,(x,0)); x+=q.width+4
        ImageDraw.Draw(o).text((5,4),vw,fill=(255,60,60)); rows.append(o)
    W=int(O.get('w','1800')); R=[[]]; x=0
    for r in rows:
        if x+r.width>W and R[-1]: R.append([]); x=0
        R[-1].append(r); x+=r.width
    s=Image.new('RGB',(max(sum(r.width for r in q) for q in R),sum(max(r.height for r in q)+4 for q in R)),'white'); y=0
    for q in R:
        x=0
        for r in q: s.paste(r,(x,y)); x+=r.width
        y+=max(r.height for r in q)+4
    s.save('E:/PogoCat/Tests/dahoom/car/'+A[0]); print(A[0],s.size)
main()

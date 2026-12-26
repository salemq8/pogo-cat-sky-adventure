"""liptest.py [out.png] : quick clay view of the rear corner (marching cubes on a small box) beside the drawings, to shape the boot lip"""
import sys, numpy as np, car_shape as S, time
from PIL import Image, ImageDraw
from carfit_cams import project, D, NN
from look import ras
from car_parts import nrm
t0=time.time(); lo,hi=(40,236,120),(176,346,216); v,t=S.mesh(S.solid0,lo,hi,1.0); n=nrm(v,S.solid0) if False else None
e=1.0; g=lambda d:(S.solid0(*(v+d).T)-S.solid0(*(v-d).T)); n=np.stack([g(np.array(d)*e) for d in ((1,0,0),(0,1,0),(0,0,1))],1); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
Z=6; J=[('225',(395,125,545,215)),('180',(165,125,315,215)),('270',(640,155,745,230)),('315',(680,140,750,205))]
cells=[]
for vw,(x0,y0,x1,y1) in J:
    w,h=int((x1-x0)*Z),int((y1-y0)*Z); im=np.ones((h,w,3))*np.array([.99,.97,.94]); zb=np.full((h,w),1e9); u,q,zz,dr=project(vw,v); right=np.cross(dr,[0,0,1.]); L=-dr*.25-right*.75+np.array([0,0,1.])*.6; L/=np.linalg.norm(L); C=np.clip(.5+.5*(n@L)[:,None],0,1)*np.array([.62,.60,.58])
    ras((u-x0)*Z,(q-y0)*Z,zz,t.astype(np.int64),n,C,np.ones(len(v)),np.zeros((1,2)),np.zeros((4,4,3)),False,w,h,L,dr,.85,im,zb,False)
    m=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)); r=Image.open(D+NN[vw]+'.png').convert('RGB').crop((x0,y0,x1,y1)).resize((w,h),Image.LANCZOS).point(lambda x:int((x/255)**.7*255)); d=ImageDraw.Draw(m)
    try:
        from lipcurves import CURVES
        for c,col in CURVES: a,b,_,_=project(vw,np.asarray(c,float)); d.line([((x-x0)*Z,(y-y0)*Z) for x,y in zip(a,b)],fill=col,width=2)
    except ImportError: pass
    o=Image.new('RGB',(2*w+6,h+4),'white'); o.paste(r,(0,0)); o.paste(m,(w+4,0)); ImageDraw.Draw(o).text((4,4),vw,fill=(255,60,60)); cells.append(o)
W=max(c.width for c in cells); s=Image.new('RGB',(W,sum(c.height for c in cells)),'white'); y=0
for c in cells: s.paste(c,(0,y)); y+=c.height
s.save('E:/PogoCat/Tests/dahoom/car/'+(sys.argv[1] if len(sys.argv)>1 else 'lt0.png')); print(s.size,'%.1f s'%(time.time()-t0))

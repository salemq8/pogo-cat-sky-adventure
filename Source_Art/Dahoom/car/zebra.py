"""zebra.py out.png [voxel]: the bodywork alone with reflected stripes, to see dents and waves"""
import sys, numpy as np, car_shape as S
from carfit_cams import axes
import carview as V
from PIL import Image
h=float(sys.argv[2]) if len(sys.argv)>2 else 2.0; v,t=S.mesh(S.shape if hasattr(S,'shape') else S.whole,(0,-372,14),(200,372,276),h); k=len(v); v=np.concatenate([v,v*[-1,1,1]]); t=np.concatenate([t,t[:,::-1]+k])
e=.8; g=np.stack([S.whole(np.abs(v[:,0]+a),v[:,1]+b,v[:,2]+c)-S.whole(np.abs(v[:,0]-a),v[:,1]-b,v[:,2]-c) for a,b,c in ((e,0,0),(0,e,0),(0,0,e))],1); n=g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-9)
cs=[]
for yaw,pit in ((-35,14),(35,14),(-145,14),(-90,6),(0,10),(180,10),(-60,40),(-120,40)):
    r,up,fw=axes((yaw,pit,0)); W,H=900,520; s=1.18*2; q=v-[0,0,120]; U=(q@r)*s+W; Q=H-(q@up)*s; Z=q@fw; ref=fw[None]-2*(n@fw)[:,None]*n; ph=ref[:,2]*7+ref[:,0]*0; zeb=(.5+.5*np.tanh(6*np.sin(ph*np.pi)))*.75+.12; c=np.repeat(zeb[:,None],3,1); im=np.ones((H*2,W*2,3)); zb=np.full((H*2,W*2),1e9); V.raster(U,Q,Z,t.astype(np.int64),n[t],c,np.ones(len(v)),W*2,H*2,-fw,fw,im,zb); cs.append(Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).resize((W,H),Image.BOX))
o=Image.new('RGB',(1800,2080)); [o.paste(c,((i%2)*900,(i//2)*520)) for i,c in enumerate(cs)]; o.save('E:/PogoCat/Tests/dahoom/car/'+sys.argv[1]); print(sys.argv[1],len(v))

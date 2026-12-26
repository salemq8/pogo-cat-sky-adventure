"""tonecheck.py : colours of the engine pictures against the drawings (same places), and small see-through holes in the silhouette"""
import numpy as np, sys
from PIL import Image
from scipy.ndimage import label, binary_erosion, find_objects
from carfit_cams import D, NN
E='E:/PogoCat/Tests/dahoom/engine/'
R={'315':dict(hood=(150,195,250,215),wing=(420,235,470,262),door=(505,255,560,330),bumper=(120,335,250,345)),'270':dict(door=(300,255,390,330),rdoor=(420,250,510,320),wing=(200,215,300,232),roof=(300,150,400,158)),'000':dict(hood=(300,180,460,210),wing=(118,215,130,300)),'180':dict(trunk=(300,250,340,262),bump=(200,345,560,365)),'225':dict(door=(130,250,200,320),bump=(440,330,560,345)),'090':dict(door=(300,255,390,330))}
for v,q in R.items():
    a=np.asarray(Image.open(D+NN[v]+'.png').convert('RGB').resize((768,512),Image.BOX),float); b=np.asarray(Image.open(E+'car_'+v+'.png').convert('RGB').resize((768,512),Image.BOX),float); o=[]
    for n,(x0,y0,x1,y1) in q.items(): A=np.median(a[y0:y1,x0:x1].reshape(-1,3),0); B=np.median(b[y0:y1,x0:x1].reshape(-1,3),0); o.append('%s %s->%s x%.2f'%(n,A.astype(int),B.astype(int),B.mean()/A.mean()))
    print(v,' | '.join(o))
import glob,os
for f in sorted(glob.glob(E+'car_*.png')):
    n=os.path.basename(f)
    if 'scene' in n or 'top' in n: continue
    im=np.asarray(Image.open(f).convert('RGB')).astype(int); bg=np.abs(im-im[2,2]).max(-1)<26; l,k=label(bg); s=np.bincount(l.ravel()); s[0]=0; big=s.argmax(); ob=find_objects(l); h=sorted([(int(s[i]),(ob[i-1][1].start//2,ob[i-1][0].start//2)) for i in range(1,k+1) if i!=big and s[i]<400],reverse=True); print(n,'holes',len(h),h[:14])

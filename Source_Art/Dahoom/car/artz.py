"""artz.py out.png w "key:x0,y0,x1,y1" ... : parts of the cleaned drawings, before (build/art_v1.npz) and now"""
import numpy as np, sys
from PIL import Image
w=int(sys.argv[2]); B=[np.load('build/art_v1.npz'),np.load('build/art.npz')]; rows=[]
for a in sys.argv[3:]:
    k,b=a.split(':'); x0,y0,x1,y1=map(float,b.split(',')); h=int(w*(y1-y0)/(x1-x0)); r=Image.new('RGB',(2*w+4,h+4),'white')
    for j,A in enumerate(B): c=A[k][int(y0*4):int(y1*4),int(x0*4):int(x1*4)]; r.paste(Image.fromarray(np.clip((c/255.)**.72*255,0,255).astype(np.uint8)).resize((w,h),0),(j*(w+4),0))
    rows.append(r)
s=Image.new('RGB',(2*w+4,sum(r.height for r in rows)),'white'); y=0
for r in rows: s.paste(r,(0,y)); y+=r.height
s.save('E:/PogoCat/Tests/dahoom/car/'+sys.argv[1]); print(s.size)

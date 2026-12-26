"""overlay.py prefix mode "views" out.png [width] -> reference | mine | mine with the ink of the reference on top, same scale, one row per view"""
import sys, os
import numpy as np
from PIL import Image, ImageChops
H=os.path.dirname(os.path.abspath(__file__)); P,mode,views,out=sys.argv[1:5]; WD=int(sys.argv[5]) if len(sys.argv)>5 else 1500; COLS=int(sys.argv[6]) if len(sys.argv)>6 else 1
CX={'000':174.3,'045':164.5,'090':166,'135':170,'180':174,'225':168,'270':163.5,'315':171}; N={'000':'000_Front','045':'045_Front_Right','090':'090_Right','135':'135_Back_Right','180':'180_Back','225':'225_Back_Left','270':'270_Left','315':'315_Front_Left'}
w,h,z,cy=dict(head=(210,215,6,107.5),body=(230,315,4,352.5),all=(260,510,3,255))[mode]; rows=[]
for v in views.split():
    r=Image.open(f'{H}/ref/Dahoom/Turnaround/{N[v]}.png').convert('RGB'); r=r.transform((w*z,h*z),Image.EXTENT,(CX[v]-w/2,cy-h/2,CX[v]+w/2,cy+h/2),Image.BICUBIC,fillcolor=(254,249,245)); m=Image.open(f'{P}_{v}.png').convert('RGB').resize((w*z,h*z)); a=np.asarray(r).astype(float); b=np.asarray(m).astype(float)
    ink=np.clip((70-a.max(-1))/50,0,1)[...,None]; mix=b*(1-ink)+np.array([20,60,255.])*ink; o=Image.new('RGB',(w*z*3,h*z)); o.paste(r,(0,0)); o.paste(m,(w*z,0)); o.paste(Image.fromarray(mix.astype(np.uint8)),(2*w*z,0)); rows.append(o)
W,Hh=rows[0].size; n=(len(rows)+COLS-1)//COLS; s=Image.new('RGB',(W*COLS,Hh*n),'white')
for i,o in enumerate(rows): s.paste(o,((i%COLS)*W,(i//COLS)*Hh))
s=s.resize((WD,round(WD*s.height/s.width)),Image.LANCZOS); s.save(out); print(out,s.size)

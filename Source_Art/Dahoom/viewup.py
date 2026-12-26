"""viewup.py views out.png [w=..] [win=x0,y0,x1,y1]: painted model next to the drawing, both with the dark tones opened up (hair)"""
import sys, subprocess, numpy as np, os
from PIL import Image
import dah_shape as S
A=sys.argv[1:]; opt=dict(a.split('=') for a in A if '=' in a); A=[a for a in A if '=' not in a]; views,out=A[0].split(),A[1]; x0,y0,x1,y1=map(float,opt.get('win','60,0,275,205').split(',')); W=int(opt.get('w','1800')); Z=6
CX={'000':174.3,'045':164.5,'090':166,'135':170,'180':174,'225':168,'270':163.5,'315':171}; DY={'000':0,'045':0,'090':0,'135':2,'180':-3.5,'225':-3,'270':-4.5,'315':-4.5}; NN={'000':'000_Front','045':'045_Front_Right','090':'090_Right','135':'135_Back_Right','180':'180_Back','225':'225_Back_Left','270':'270_Left','315':'315_Front_Left'}
up=opt.get('up','1')=='1'
def openup(a):
    if not up: return a
    l=a.max(-1,keepdims=True); k=np.clip(l/.34,0,1)**.62; return np.where(l<.34,a/np.maximum(l,1e-3)*k*.92,.86+.14*a)
base=out[:-4]+'_raw'; subprocess.run([sys.executable,'view.py',' '.join(views),base,'head','','1','raw=1','pose=drawn'],check=True,stdout=subprocess.DEVNULL); rows=[]
for v in views:
    m=Image.open(f'{base}_{v}.png').convert('RGB'); s=(int((x1-x0)*Z),int((y1-y0)*Z)); r=Image.open(f'ref/Dahoom/Turnaround/{NN[v]}.png').convert('RGB').transform(s,Image.EXTENT,(x0,y0,x1,y1),Image.BICUBIC,fillcolor=(254,249,245))
    # head mode: 210x215 px of the drawing, 6 px each, middle (CX, 107.5)
    ox=CX[v]-105; oy=0+DY[v]*-1; m=m.transform(s,Image.EXTENT,((x0-ox)*6,(y0+oy)*6,(x1-ox)*6,(y1+oy)*6),Image.BICUBIC,fillcolor=(255,250,244)); o=Image.new('RGB',(s[0]*2+6,s[1]),'white'); f=lambda i:Image.fromarray((np.clip(openup(np.asarray(i).astype(float)/255),0,1)*255).astype(np.uint8)); o.paste(f(r),(0,0)); o.paste(f(m),(s[0]+6,0)); rows.append(o)
H=sum(r.height+6 for r in rows); s=Image.new('RGB',(rows[0].width,H),'white'); y=0
for r in rows: s.paste(r,(0,y)); y+=r.height+6
s=s.resize((W,round(W*s.height/s.width)),Image.LANCZOS); s.save(out); print(out,s.size)

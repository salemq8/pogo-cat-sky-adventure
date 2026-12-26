"""clipview.py "idle:0 offer:3" "000 090" out.png [mode] [height px] [k=v ...]: moments of the clips from several sides"""
import sys, subprocess, os
from PIL import Image, ImageDraw
A=[a for a in sys.argv[1:] if '=' not in a]; K=[a for a in sys.argv[1:] if '=' in a]; T='E:/PogoCat/Tests/dahoom/'; H=os.path.dirname(os.path.abspath(__file__)); poses,views,out=A[0].split(),A[1].split(),A[2]; mode=A[3] if len(A)>3 else 'wide'; hh=int(A[4]) if len(A)>4 else 420; ps=[]; tag=os.path.basename(out)[:-4]
for i in range(0,len(poses),3):
    for q in [subprocess.Popen([sys.executable,'view.py',A[1],T+f'cv_{tag}_{j}',mode,'','1','raw=1','flower=1','ss=1','pose='+poses[j],*K],cwd=H,stdout=subprocess.DEVNULL) for j in range(i,min(i+3,len(poses)))]: q.wait()
R=[[Image.open(T+f'cv_{tag}_{j}_{v}.png') for v in views] for j in range(len(poses))]; w=int(R[0][0].width*hh/R[0][0].height); o=Image.new('RGB',(w*len(poses),hh*len(views)),'white'); d=ImageDraw.Draw(o)
for j,r in enumerate(R):
    for i,m in enumerate(r): o.paste(m.resize((w,hh),Image.LANCZOS),(j*w,i*hh)); d.text((j*w+5,i*hh+4),poses[j]+' '+views[i],fill=(200,0,0))
o.save(T+out if ':' not in out else out); print(o.size)

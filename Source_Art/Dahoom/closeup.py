"""closeup.py pose "x,y,z,size" "000 045 e30_20 ..." out.png [k=v]: one place of a pose from several sides (e30_20 = angle 30, 20 degrees from above)"""
import sys, subprocess
from PIL import Image, ImageDraw
A=[a for a in sys.argv[1:] if '=' not in a]; K=[a for a in sys.argv[1:] if '=' in a]; T='E:/PogoCat/Tests/dahoom/'; vs=A[2].split(); subprocess.run([sys.executable,'view.py',A[2],T+'cu_'+A[3][:-4],'head','','1','raw=1','flower=1','ss=2','pose='+A[0],'at='+A[1],*K],stdout=subprocess.DEVNULL,check=True)
R=[Image.open(T+f'cu_{A[3][:-4]}_{v}.png') for v in vs]; s=440; n=min(4,len(R)); o=Image.new('RGB',(s*n,s*((len(R)+n-1)//n)),'white')
for i,(r,v) in enumerate(zip(R,vs)): o.paste(r.resize((s,s),Image.LANCZOS),((i%n)*s,(i//n)*s)); ImageDraw.Draw(o).text(((i%n)*s+5,(i//n)*s+4),v,fill=(200,0,0))
o.save(T+A[3]); print(o.size)

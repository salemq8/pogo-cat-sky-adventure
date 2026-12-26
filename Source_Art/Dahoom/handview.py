"""handview.py: the hands in the drawn pose beside the drawings, large"""
import subprocess, sys
from PIL import Image
R='ref/Dahoom/Turnaround/'; T='E:/PogoCat/Tests/dahoom/'; Z=9; o=Image.new('RGB',(1640,1000),'white'); subprocess.run([sys.executable,'view.py','000 090 180 270',T+'hw','body','','1','raw=1','pose=drawn','ss=3'],check=True,stdout=subprocess.DEVNULL)
CX={'000':174.3,'090':166,'180':174,'270':160}; N={'000':'000_Front','090':'090_Right','180':'180_Back','270':'270_Left'}
for i,(v,b) in enumerate((('000',(66,325,118,390)),('090',(140,325,205,390)),('180',(64,325,120,390)),('270',(125,325,190,390)))):
    r=Image.open(R+N[v]+'.png').convert('RGB'); w,h=b[2]-b[0],b[3]-b[1]; z=min(405/w,480/h); s=(int(w*z),int(h*z)); m=Image.open(f'{T}hw_{v}.png'); ox=CX[v]-115; oy=352.5-157.5; o.paste(r.transform(s,Image.EXTENT,b,Image.BICUBIC),(i*410,0)); o.paste(m.transform(s,Image.EXTENT,((b[0]-ox)*4,(b[1]-oy)*4,(b[2]-ox)*4,(b[3]-oy)*4),Image.BICUBIC),(i*410,500))
o.save(T+'hands.png')

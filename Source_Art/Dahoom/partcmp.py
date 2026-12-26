"""partcmp.py out.png width "view:x0,y0,x1,y1 ..." [cols]: a window of the drawing (pixels) and the same window of the engine picture (Tests/dahoom/engine/turn_*)"""
import sys
from PIL import Image, ImageDraw
NN={'000':'000_Front','045':'045_Front_Right','090':'090_Right','135':'135_Back_Right','180':'180_Back','225':'225_Back_Left','270':'270_Left','315':'315_Front_Left'}; out,w,items=sys.argv[1],int(sys.argv[2]),sys.argv[3].split(); cols=int(sys.argv[4]) if len(sys.argv)>4 else 2; C=[]
for it in items:
    v,b=it.split(':'); b=[int(x) for x in b.split(',')]; a=Image.open(f'ref/Dahoom/Turnaround/{NN[v]}.png').convert('RGB').crop(b); e=Image.open(f'E:/PogoCat/Tests/dahoom/engine/turn_{v}.png').convert('RGB'); k=e.width/338; e=e.crop([int(x*k) for x in b]); h=int((b[3]-b[1])*w/(b[2]-b[0])); o=Image.new('RGB',(2*w+8,h+8),'white'); o.paste(a.resize((w,h),Image.LANCZOS),(0,0)); o.paste(e.resize((w,h),Image.LANCZOS),(w,0)); ImageDraw.Draw(o).text((4,4),v,fill=(255,0,0)); C.append(o)
rows=[C[i:i+cols] for i in range(0,len(C),cols)]; o=Image.new('RGB',(max(sum(c.width for c in r) for r in rows),sum(max(c.height for c in r) for r in rows)),'white'); y=0
for r in rows:
    x=0
    for c in r: o.paste(c,(x,y)); x+=c.width
    y+=max(c.height for c in r)
o.save('E:/PogoCat/Tests/dahoom/'+out); print(o.size)

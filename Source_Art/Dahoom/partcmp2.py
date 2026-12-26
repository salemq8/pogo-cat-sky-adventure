"""partcmp2.py out.png width "view:x0,y0,x1,y1 ..." cols: a window of the drawing (pixels) beside the same window of the quick picture Tests/dahoom/vr_<view>.png (260x510 drawing px, zoom 3 or 5)"""
import sys
from PIL import Image, ImageDraw
CX={'000':174.3,'045':164.5,'090':166,'135':170,'180':174,'225':168,'270':163.5,'315':171}; NN={'000':'000_Front','045':'045_Front_Right','090':'090_Right','135':'135_Back_Right','180':'180_Back','225':'225_Back_Left','270':'270_Left','315':'315_Front_Left'}
out,w,items,cols=sys.argv[1],int(sys.argv[2]),sys.argv[3].split(),int(sys.argv[4]); C=[]
for it in items:
    v,b=it.split(':'); x0,y0,x1,y1=[float(x) for x in b.split(',')]; a=Image.open(f'ref/Dahoom/Turnaround/{NN[v]}.png').convert('RGB').crop([int(x0),int(y0),int(x1),int(y1)]); e=Image.open(f'E:/PogoCat/Tests/dahoom/vr_{v}.png').convert('RGB'); k=e.width/260; ox=CX[v]-130; e=e.crop([int((x0-ox)*k),int(y0*k),int((x1-ox)*k),int(y1*k)]); h=int((y1-y0)*w/(x1-x0)); o=Image.new('RGB',(2*w+8,h+8),'white'); o.paste(a.resize((w,h),Image.LANCZOS),(0,0)); o.paste(e.resize((w,h),Image.LANCZOS),(w,0)); ImageDraw.Draw(o).text((4,4),v,fill=(255,0,0)); C.append(o)
rows=[C[i:i+cols] for i in range(0,len(C),cols)]; o=Image.new('RGB',(max(sum(c.width for c in r) for r in rows),sum(max(c.height for c in r) for r in rows)),'white'); y=0
for r in rows:
    x=0
    for c in r: o.paste(c,(x,y)); x+=c.width
    y+=max(c.height for c in r)
o.save('E:/PogoCat/Tests/dahoom/'+out); print(o.size)

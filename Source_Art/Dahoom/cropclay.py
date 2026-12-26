"""cropclay.py out.png "view:x0,y0,x1,y1 ..." cols width : drawing | clay, the same piece of the 210 x 215 head frame"""
import sys, os
from PIL import Image, ImageDraw
H=os.path.dirname(os.path.abspath(__file__)); T='E:/PogoCat/Tests/dahoom/'
CX={'000':174.3,'045':164.5,'090':166,'135':170,'180':174,'225':168,'270':163.5,'315':171}; N={'000':'000_Front','045':'045_Front_Right','090':'090_Right','135':'135_Back_Right','180':'180_Back','225':'225_Back_Left','270':'270_Left','315':'315_Front_Left'}
out,items,cols,W=sys.argv[1],sys.argv[2].split(),int(sys.argv[3]),int(sys.argv[4]); rows=[]; cw=W//(cols*2)
for it in items:
    v,b=it.split(':'); b=[float(x) for x in b.split(',')]; r=Image.open(f'{H}/ref/Dahoom/Turnaround/{N[v]}.png').convert('RGB'); m=Image.open(f"{T}{os.environ.get('PRE','h')}_{v}.png").convert('RGB'); k=m.width/210; ox=CX[v]-105; ch=round(cw*(b[3]-b[1])/(b[2]-b[0]))
    a=r.transform((cw,ch),Image.EXTENT,(b[0],b[1],b[2],b[3]),Image.BICUBIC,fillcolor=(254,249,245)); c=m.transform((cw,ch),Image.EXTENT,((b[0]-ox)*k,b[1]*k,(b[2]-ox)*k,b[3]*k),Image.BICUBIC,fillcolor=(62,62,62)); o=Image.new('RGB',(cw*2,ch)); o.paste(a,(0,0)); o.paste(c,(cw,0)); ImageDraw.Draw(o).text((4,4),v,fill=(255,0,0)); rows.append(o)
hs=[max(r.height for r in rows[i:i+cols]) for i in range(0,len(rows),cols)]; o=Image.new('RGB',(cw*2*cols,sum(hs)),'white'); y=0
for i,h in enumerate(hs):
    for j,r in enumerate(rows[i*cols:i*cols+cols]): o.paste(r,(j*cw*2,y))
    y+=h
o.save(out); print(out,o.size)

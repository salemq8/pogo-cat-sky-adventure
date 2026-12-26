"""lookcmp.py folder out.png "L1_sun L1_shade ..." [first] : the drawing, then the Dahooms of the look test (one per setting), cut out large"""
import sys
from PIL import Image, ImageDraw
D,out,names=sys.argv[1:4]; n0=int(sys.argv[4]) if len(sys.argv)>4 else 3; R=Image.open('ref/Dahoom/Turnaround/000_Front.png').convert('RGB'); H=620; rows=[]
for nm in names.split():
    a=Image.open(f'E:/PogoCat/Tests/dahoom/{D}/look_{nm}.png').convert('RGB'); W,Hh=a.size; n=int(sys.argv[5]) if len(sys.argv)>5 else 7; import math
    k=max(1,n*1.15/4.1)*1.12*2/Hh                                            # metres per pixel at the figures
    cell=[]; r=R.crop((60,0,290,505)); cell.append(r.resize((int(r.width*H/r.height),H),Image.LANCZOS))
    for i in range(n0,n): cx=W/2-((n-1)*.5-i)*1.15/k; cy=Hh/2; cell.append(a.crop((int(cx-.53/k),int(cy-(1.92-1.05)/k),int(cx+.47/k),int(cy+1.05/k))).resize((int(H*1.0/1.92),H),Image.LANCZOS))
    o=Image.new('RGB',(sum(c.width for c in cell),H)); x=0
    for c in cell: o.paste(c,(x,0)); x+=c.width
    ImageDraw.Draw(o).text((6,6),nm,fill=(200,0,0)); rows.append(o)
o=Image.new('RGB',(max(r.width for r in rows)*2,H*((len(rows)+1)//2)),'white')
for i,r in enumerate(rows): o.paste(r,((i%2)*r.width,(i//2)*H))
o.save('E:/PogoCat/Tests/dahoom/'+out); print(o.size)

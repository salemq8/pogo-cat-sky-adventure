"""gridcrop.py out.png zoom "view:x0,y0,x1,y1" ... : pieces of the drawings, enlarged, with a ruler in drawing pixels (to read places)"""
import sys
from PIL import Image, ImageDraw
from carfit_cams import D, NN
z=float(sys.argv[2]); cells=[]
for a in sys.argv[3:]:
    v,b=a.split(':'); x0,y0,x1,y1=[int(k) for k in b.split(',')]; i=Image.open(D+NN[v]+'.png').convert('RGB').crop((x0,y0,x1,y1)).resize((int((x1-x0)*z),int((y1-y0)*z)),Image.LANCZOS).point(lambda x:int((x/255)**.7*255)); d=ImageDraw.Draw(i)
    for x in range((x0+9)//10*10,x1,10): X=(x-x0)*z; d.line([(X,0),(X,i.height)],fill=(255,210,0) if x%50==0 else (90,150,170),width=1); d.text((X+2,1),str(x),fill=(255,60,60))
    for y in range((y0+9)//10*10,y1,10): Y=(y-y0)*z; d.line([(0,Y),(i.width,Y)],fill=(255,210,0) if y%50==0 else (90,150,170),width=1); d.text((2,Y+1),str(y),fill=(255,60,60))
    ImageDraw.Draw(i).text((30,14),v,fill=(0,255,0)); cells.append(i)
s=Image.new('RGB',(max(c.width for c in cells),sum(c.height+4 for c in cells)),'white'); y=0
for c in cells: s.paste(c,(0,y)); y+=c.height+4
s.save('E:/PogoCat/Tests/dahoom/car/'+sys.argv[1]); print(s.size)

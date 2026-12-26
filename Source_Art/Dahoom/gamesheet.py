"""gamesheet.py out.png cols width file...: pictures (paths below Tests/dahoom) in one sheet"""
import sys, os
from PIL import Image, ImageDraw
T='E:/PogoCat/Tests/dahoom/'; out,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); n=[x for x in sys.argv[4:] if os.path.exists(T+x)]; miss=[x for x in sys.argv[4:] if x not in n]; I=[Image.open(T+x).convert('RGB') for x in n]; h=max(int(i.height*w/i.width) for i in I)
o=Image.new('RGB',(c*w,h*((len(I)+c-1)//c)),'white'); d=ImageDraw.Draw(o)
for k,(i,m) in enumerate(zip(I,n)): o.paste(i.resize((w,int(i.height*w/i.width)),Image.LANCZOS),((k%c)*w,(k//c)*h)); d.text(((k%c)*w+5,(k//c)*h+4),m.split('/')[-1],fill=(255,0,0))
o.save(T+out); print(o.size,'missing',miss)

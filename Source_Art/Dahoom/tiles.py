"""tiles.py out.png columns width name...: engine pictures (Tests/dahoom/engine/<name>.png) in one sheet"""
import sys
from PIL import Image, ImageDraw
E='E:/PogoCat/Tests/dahoom/engine/'; out,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); n=sys.argv[4:]; I=[Image.open((E if ':' not in x else '')+x+'.png').convert('RGB') for x in n]; h=max(int(i.height*w/i.width) for i in I); o=Image.new('RGB',(c*w,h*((len(I)+c-1)//c)),'white'); d=ImageDraw.Draw(o)
for k,(i,m) in enumerate(zip(I,n)): o.paste(i.resize((w,int(i.height*w/i.width)),Image.LANCZOS),((k%c)*w,(k//c)*h)); d.text(((k%c)*w+5,(k//c)*h+4),m.split('/')[-1],fill=(220,0,0))
o.save('E:/PogoCat/Tests/dahoom/'+out); print(o.size)

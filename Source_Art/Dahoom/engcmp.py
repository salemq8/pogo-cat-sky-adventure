"""engcmp.py turn|head out.png "000 045 ...": drawing and engine picture side by side (Tests/dahoom/engine)"""
import sys
from PIL import Image, ImageDraw
D='E:/PogoCat/Source_Art/Dahoom/ref/Dahoom/Turnaround/'; E='E:/PogoCat/Tests/dahoom/engine/'; NN={'000':'000_Front','045':'045_Front_Right','090':'090_Right','135':'135_Back_Right','180':'180_Back','225':'225_Back_Left','270':'270_Left','315':'315_Front_Left'}
kind,out,vs=sys.argv[1],sys.argv[2],sys.argv[3].split(); box=(0,0,338,510) if kind=='turn' else (60,0,280,215); z=1.75 if kind=='turn' else 2.6; w,h=int((box[2]-box[0])*z),int((box[3]-box[1])*z); cols=int(sys.argv[4]) if len(sys.argv)>4 else 2; rows=(len(vs)+cols-1)//cols; o=Image.new('RGB',(cols*2*w,rows*h),'white'); dr=ImageDraw.Draw(o)
for i,v in enumerate(vs):
    r=Image.open(D+NN[v]+'.png').convert('RGB'); c=Image.new('RGB',(338,514),(255,250,243)); c.paste(r,(0,0)); a=c.crop(box).resize((w,h),Image.LANCZOS); b=Image.open(E+f'{kind}_{v}.png').resize((w,h),Image.LANCZOS); x,y=(i%cols)*2*w,(i//cols)*h; o.paste(a,(x,y)); o.paste(b,(x+w,y)); dr.text((x+6,y+4),v,fill=(200,0,0))
o.save('E:/PogoCat/Tests/dahoom/'+out); print(o.size)

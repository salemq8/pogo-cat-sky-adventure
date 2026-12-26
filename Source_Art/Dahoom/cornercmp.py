"""cornercmp.py out.png [folder]: the corner of the quiff, drawing and engine pictures enlarged"""
import sys
from PIL import Image, ImageDraw
E=f'E:/PogoCat/Tests/dahoom/{sys.argv[2] if len(sys.argv)>2 else "engine"}/'; R='E:/PogoCat/Source_Art/Dahoom/ref/Dahoom/Turnaround/'; o=Image.new('RGB',(1800,1240),'white'); d=ImageDraw.Draw(o)
def put(im,box,x,y,w): c=im.crop(box); o.paste(c.resize((w,int(c.height*w/c.width)),Image.LANCZOS),(x,y))
def eng(v,b,x,y,w): im=Image.open(E+f'head_{v}.png').convert('RGB'); k=im.width/220; put(im,tuple(int(q) for q in ((b[0]-60)*k,b[1]*k,(b[2]-60)*k,b[3]*k)),x,y,w); d.text((x+5,y+5),v,fill=(255,0,0))
def drw(n,b,x,y,w): put(Image.open(R+n+'.png').convert('RGB'),b,x,y,w)
drw('315_Front_Left',(60,20,150,115),0,0,560); eng('315',(60,20,150,115),600,0,560); drw('135_Back_Right',(190,20,280,115),0,620,560); eng('135',(190,20,280,115),600,620,560); eng('045',(150,20,240,115),1200,0,560); eng('000',(70,20,160,115),1200,620,560); o.save('E:/PogoCat/Tests/dahoom/'+sys.argv[1])

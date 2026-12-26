"""engcar.py out.png "views" [cols] [prefix] [w] : drawings (left) and engine pictures of the car (right), same cameras"""
import sys
from PIL import Image, ImageDraw
from carfit_cams import D, NN
E='E:/PogoCat/Tests/dahoom/engine/'; views=sys.argv[2].split(); n=int(sys.argv[3]) if len(sys.argv)>3 else 2; pre=sys.argv[4] if len(sys.argv)>4 else 'car_'; w=int(sys.argv[5]) if len(sys.argv)>5 else 440; h=w*2//3; cut=int(h*.06); H_=h-2*cut
cells=[]
for v in views:
    a=Image.open(D+NN[v]+'.png').convert('RGB').resize((w,h),Image.LANCZOS).crop((0,cut,w,h-cut)); b=Image.open(E+pre+v+'.png').convert('RGB').resize((w,h),Image.LANCZOS).crop((0,cut,w,h-cut)); c=Image.new('RGB',(2*w+4,H_+4),'white'); c.paste(a,(0,0)); c.paste(b,(w+2,0)); ImageDraw.Draw(c).text((5,4),v,fill=(230,60,60)); cells.append(c)
r=(len(cells)+n-1)//n; s=Image.new('RGB',(n*(2*w+8),r*(H_+4)),'white')
for i,c in enumerate(cells): s.paste(c,((i%n)*(2*w+8),(i//n)*(H_+4)))
s.save('E:/PogoCat/Tests/dahoom/car/'+sys.argv[1]); print(s.size)

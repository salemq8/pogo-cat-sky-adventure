"""zoomcmp.py out.png zoom "view:x0,y0,x1,y1" ... : drawing beside the engine picture, crop in drawing pixels (768x512), one row per crop. scene:... = scene picture (1536x1024, engine only when ref missing)"""
import sys
from PIL import Image, ImageDraw
from carfit_cams import D, NN
E='E:/PogoCat/Tests/dahoom/engine/'; z=float(sys.argv[2]); rows=[]
for a in sys.argv[3:]:
    v,b=a.split(':'); x0,y0,x1,y1=[float(q) for q in b.split(',')]; w,h=int((x1-x0)*z),int((y1-y0)*z)
    A=Image.open(D+NN[v]+'.png').convert('RGB'); k=A.width/768; A=A.crop((int(x0*k),int(y0*k),int(x1*k),int(y1*k))).resize((w,h),Image.LANCZOS)
    B=Image.open(E+'car_'+v+'.png').convert('RGB'); k=B.width/768; B=B.crop((int(x0*k),int(y0*k),int(x1*k),int(y1*k))).resize((w,h),Image.LANCZOS)
    c=Image.new('RGB',(2*w+4,h+4),'white'); c.paste(A,(0,0)); c.paste(B,(w+4,0)); ImageDraw.Draw(c).text((4,4),v,fill=(230,60,60)); rows.append(c)
s=Image.new('RGB',(max(c.width for c in rows),sum(c.height for c in rows)),'white'); y=0
for c in rows: s.paste(c,(0,y)); y+=c.height
s.save('E:/PogoCat/Tests/dahoom/car/'+sys.argv[1]); print(sys.argv[1],s.size)

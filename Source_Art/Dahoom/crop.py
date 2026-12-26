"""crop.py x0 y0 x1 y1 zoom out [step]: part of build/z_face.png (Smile.png x6 from (170,150)) with a grid in its own pixels"""
import sys
from PIL import Image, ImageDraw, ImageFont
x0,y0,x1,y1=map(int,sys.argv[1:5]); z=float(sys.argv[5]); out=sys.argv[6]; st=int(sys.argv[7]) if len(sys.argv)>7 else 20
im=Image.open('build/z_face.png').convert('RGB').crop((x0,y0,x1,y1)); im=im.resize((round(im.width*z),round(im.height*z)),Image.LANCZOS); d=ImageDraw.Draw(im,'RGBA'); f=ImageFont.truetype('arial.ttf',13)
for x in range((x0+st-1)//st*st,x1,st): X=(x-x0)*z; b=x%(5*st)==0; d.line((X,0,X,im.height),fill=(0,90,255,170 if b else 75)); d.text((X+1,1),str(x),fill=(0,0,220,255) if x0>-1 else 0,font=f)
for y in range((y0+st-1)//st*st,y1,st): Y=(y-y0)*z; b=y%(5*st)==0; d.line((0,Y,im.width,Y),fill=(255,0,60,170 if b else 75)); d.text((1,Y+1),str(y),fill=(220,0,0,255),font=f)
im.save(out); print(im.size)

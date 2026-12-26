import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
# legs.py picture x0 y0 x1 y1 zoom out: like hairgrid, tuned for the charcoal joggers
p,x0,y0,x1,y1,z,out=sys.argv[1:8]; x0,y0,x1,y1=map(int,(x0,y0,x1,y1)); z=float(z); st=10
im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1)); im=im.resize((round(im.width*z),round(im.height*z)),Image.LANCZOS); a=np.asarray(im).astype(float)/255; l=a.max(-1,keepdims=True); k=np.clip(l/.36,0,1)**.75*.95; b=np.where(l<.36,a/np.maximum(l,1e-3)*k,.80+.20*a); im=Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im,'RGBA'); f=ImageFont.truetype('arial.ttf',13)
for x in range((x0+st-1)//st*st,x1,st): X=(x-x0)*z; b=x%50==0; d.line((X,0,X,im.height),fill=(0,90,255,140 if b else 60)); d.text((X+1,1),str(x),fill=(0,0,200,255),font=f)
for y in range((y0+st-1)//st*st,y1,st): Y=(y-y0)*z; b=y%50==0; d.line((0,Y,im.width,Y),fill=(255,0,60,140 if b else 60)); d.text((1,Y+1),str(y),fill=(200,0,0,255),font=f)
im.save(out); print(im.size)

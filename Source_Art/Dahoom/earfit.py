"""earfit.py: the drawn ear outline in 090 and 270 with an egg laid over it (centre, long, short, tilt, taper)"""
import sys, numpy as np
from PIL import Image, ImageDraw
P=dict(a=21.9,b=17.0,t=26.,k=.10,cx=168.0,cy=154.6); P.update({x.split('=')[0]:float(x.split('=')[1]) for x in sys.argv[1:]})
def egg(p,n=160):
    s=np.linspace(0,2*np.pi,n); z=p['a']*np.cos(s); y=p['b']*np.sin(s)*(1+p['k']*np.cos(s)); t=np.radians(p['t']); return y*np.cos(t)+z*np.sin(t),z*np.cos(t)-y*np.sin(t)                     # back, up
o=Image.new('RGB',(1700,860),'white')
for i,(f,sx,cx,box) in enumerate((('090_Right',-1,P['cx'],(140,125,200,185)),('270_Left',1,P['cx']-19.2+0,(120,125,180,185)))):
    im=Image.open(f'ref/Dahoom/Turnaround/{f}.png').convert('RGB').crop(box).resize((840,840),Image.LANCZOS); d=ImageDraw.Draw(im); b,u=egg(P); k=14; pts=[((cx+sx*bb-box[0])*k,(P['cy']-uu-box[1])*k) for bb,uu in zip(b,u)]; d.line(pts+pts[:1],fill=(0,80,255),width=3); o.paste(im,(i*850,0))
o.save('E:/PogoCat/Tests/dahoom/earfit.png')

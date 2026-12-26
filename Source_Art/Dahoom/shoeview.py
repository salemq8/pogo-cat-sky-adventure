"""shoeview.py out.png [zoom]: both shoes, straight from the distance field, next to the drawing (its dark outline laid over in blue): 000 045 090 135 180 270 315 and from above"""
import sys, numpy as np, importlib
from PIL import Image, ImageDraw
import dah_shape as S
F=np.float32; Kp=.0038; out=sys.argv[1]; zoom=int(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2].isdigit() else 4
VW=dict(F=('000_Front',0,174.3,0,(60,440,290,500)),Q=('045_Front_Right',45,164.5,0,(55,440,265,500)),R=('090_Right',90,166,0,(90,440,245,500)),U=('135_Back_Right',135,170,2,(65,440,260,500)),B=('180_Back',180,174,-3.5,(65,440,285,500)),L=('270_Left',270,163.5,-4.5,(70,440,240,500)),Z=('315_Front_Left',315,171,-4.5,(60,440,280,500)))
def flap(q):
    th,o,r=S.flapspace(q); k=np.abs(np.sin(np.pi*np.clip(o,0,S.FLEN)/S.BAR))**.45; return np.maximum(np.maximum(r-(.0756+.0038*k),.060-r),np.maximum(np.maximum(-o,o-S.FLEN),(np.abs(th)-S.FT)*.00126))
if '--ear' in sys.argv: VW=dict(F=('000_Front',0,174.3,0,(50,105,130,190)),Q=('045_Front_Right',45,164.5,0,(80,105,160,190)),R=('090_Right',90,166,0,(130,105,210,190)),L=('270_Left',270,163.5,-4.5,(115,105,195,190)),B=('180_Back',180,174,-3.5,(50,110,130,195)),Z=('315_Front_Left',315,171,-4.5,(195,105,275,190)),U=('135_Back_Right',135,170,2,(185,110,265,195)))
def one(P): return np.minimum(S.shoe(P),flap(S.footspace(P))*.8)
def scene(P):
    if '--ear' in sys.argv: a=S.head(P); b=S.ear(P); return np.minimum(a,b),np.where(a<b,1,0)
    a=one(P); b=one(P*np.array([-1,1,1],F)); t=S.trousers(P); return np.minimum(np.minimum(a,b),t),np.where(t<np.minimum(a,b),1,0)
def render(az,cu,dy,box):
    x0,y0,x1,y1=box; W,Hh=(x1-x0)*zoom,(y1-y0)*zoom; u=(np.arange(W)+.5)/zoom+x0; v=(np.arange(Hh)+.5)/zoom+y0; U,VV=np.meshgrid(u,v); a=np.radians(az); r=np.array([np.cos(a),-np.sin(a),0]); d=np.array([np.sin(a),np.cos(a),0]) # camera looks along d (000: +y)
    o=(U-cu)[...,None]*Kp*r+((497.5+dy-VV)*Kp)[...,None]*np.array([0,0,1.])-d*.75; P=o.reshape(-1,3).astype(F); t=np.zeros(len(P),F); live=np.ones(len(P),bool); d=d.astype(F)
    for _ in range(70):
        i=np.flatnonzero(live); 
        if not len(i): break
        s,_m=scene(P[i]+t[i,None]*d); t[i]+=np.maximum(s,.0004)*.9; live[i]=(s>.0008)&(t[i]<1.6)
    hit=t<1.55; p=P+t[:,None]*d; img=np.ones((len(P),3),F)*np.array([1,.98,.95],F); q=p[hit]; e=.0012; n=np.stack([scene(q+np.eye(3,dtype=F)[k]*e)[0]-scene(q-np.eye(3,dtype=F)[k]*e)[0] for k in range(3)],1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6); m=scene(q)[1]
    l=np.array([-.35*np.cos(a)-.45*np.sin(a),0,.8]); l=-d*.55+r*-.35+np.array([0,0,.75]); l/=np.linalg.norm(l); sh=.45+.55*np.clip(n@l,0,1); c=np.where(m[:,None]>0,np.array([.27,.21,.19]) if '--ear' not in sys.argv else np.array([.62,.36,.2]),np.array([.98,.86,.72])); c=c*sh[:,None]; ln=('--ear' not in sys.argv)&(m==0)&(np.abs(q[:,2]-.0532)<.0012); c[ln]*=.6; img[hit]=c; return (np.clip(img,0,1)*255).astype(np.uint8).reshape(Hh,W,3)
def cell(k):
    n,az,cu,dy,b=VW[k]; g=render(az,cu,dy,b); D=Image.open(f'ref/Dahoom/Turnaround/{n}.png').convert('RGB').crop(b); D=D.resize((g.shape[1],g.shape[0]),Image.BICUBIC); a=np.asarray(D).astype(float); ink=np.clip((95-a.max(-1))/60,0,1)[...,None]*.75; o=g*(1-ink)+np.array([20,60,255])*ink; return k,np.concatenate([np.asarray(D),o.astype(np.uint8)],0)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: R=dict(ex.map(cell,list(VW)))
    rows=[[R[k] for k in 'FQ'],[R[k] for k in 'RL'],[R[k] for k in 'BZ'],[R['U']]]; W=max(sum(c.shape[1]+8 for c in r) for r in rows); H=sum(max(c.shape[0] for c in r)+8 for r in rows); o=Image.new('RGB',(W,H),'white'); y=0
    for r in rows:
        x=0
        for c in r: o.paste(Image.fromarray(c),(x,y)); x+=c.shape[1]+8
        y+=max(c.shape[0] for c in r)+8
    o.save('E:/PogoCat/Tests/dahoom/'+out); print(o.size)

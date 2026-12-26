"""overlay.py out.png -> clay front and side next to and on top of the reference (same scale)"""
import sys
from PIL import Image
T='E:/PogoCat/Tests/noni/'; R='E:/PogoCat/Source_Art/Noni/ref/Noni/'; W=[]
def fit(ref,scale,cx,y0,clay,ccx=512,cy0=None):
    # reference pixel (cx,y0) is world x=0, z=.557; the clay picture is 1024 px at 1.209 mm around z=1.105
    im=Image.open(R+ref).convert('RGB'); im=im.resize((round(im.width*scale),round(im.height*scale)),Image.LANCZOS); bg=Image.new('RGB',(1024,1024),(254,249,241)); gy=512+(1.105-.557)/.001209; bg.paste(im,(round(512+0-cx*scale),round(gy-y0*scale))); c=Image.open(T+clay).convert('RGB'); return [bg,Image.blend(bg,c,.5),c]
A=fit('Outfit/Front.png',1,316,955,'clay_f.png')
s=.00193/.001209                                       # the turnaround is drawn stubbier: compare the head only, chin to chin
def head(ref,cx,chin,clay):
    im=Image.open(R+ref).convert('RGB'); im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS); bg=Image.new('RGB',(1024,1024),(254,249,241)); gy=512+(1.105-1.298)/.001209; bg.paste(im,(round(512-cx*s),round(gy-chin*s))); c=Image.open(T+clay).convert('RGB'); return [bg,Image.blend(bg,c,.5),c]
B=head('Turnaround/090_Right.png',188-(.015-.12+.11)/.00193,213,'clay_s.png')
S=Image.new('RGB',(3072,1500))
for i,m in enumerate(A): S.paste(m,(i*1024,0))
for i,m in enumerate(B): S.paste(m.crop((0,0,1024,470)),(i*1024,1030))
S.resize((1536,750),Image.LANCZOS).save(sys.argv[1])

"""overlay.py out.png -> clay front / side / back next to and on top of the reference (same scale)"""
import sys
from PIL import Image
T='E:/PogoCat/Tests/bas2/'; im=Image.open('E:/PogoCat/Source_Art/Basbousa_New/reference/basbousa_reference.png').convert('RGB'); P=sys.argv[2] if len(sys.argv)>2 else 'clay'
def fit(cx,clay,flip=False):
    # reference pixel (cx,344) is z=.557; the clay picture is 768 px at 1.75 mm round z=1.12
    a=im.crop((int(cx-125),0,int(cx+125),362)); r=Image.new('RGB',(768,768),(254,249,241)); a=a.resize((a.width*2,a.height*2),Image.LANCZOS); gy=384+(1.12-.557)/.00175; r.paste(a,(384-250,round(gy-344*2)))
    c=Image.open(T+clay).convert('RGB'); c=c.transpose(Image.FLIP_LEFT_RIGHT) if flip else c; return [r,Image.blend(r,c,.5),c]
W=[fit(158.5,P+'_f.png'),fit(583-(.12-.108)/.0035,P+'_l.png',True),fit(1000,P+'_b.png')]
S=Image.new('RGB',(2304,768*3))
for j,row in enumerate(W):
    for i,m in enumerate(row): S.paste(m,(i*768,j*768))
S.resize((1536,1536),Image.LANCZOS).save(sys.argv[1])

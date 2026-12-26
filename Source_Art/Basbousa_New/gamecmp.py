"""reference | game | blend for the turntable pictures: gamecmp.py folder out.png"""
import sys
from PIL import Image
R=Image.open('E:/PogoCat/Source_Art/Basbousa_New/reference/basbousa_reference.png').convert('RGB'); D,out=sys.argv[1:3]; S=560; rows=[]
for f,cx,sc,cz in (('face_calm',158.5,.70,1.385),('face_side',583+(.108-.08)/.0035,.70,1.385),('turn_000',158.5,1.26,1.12),('turn_090',583+(.108-.10)/.0035,1.26,1.12),('face_back',1001,.70,1.385),('turn_180',1001,1.26,1.12)):
    g=Image.open(f'{D}/{f}.png').convert('RGB'); w,h=g.size; g=g.crop(((w-h)//2,0,(w+h)//2,h)).resize((S,S),Image.LANCZOS); q=sc/2/.0035; cy=(1.761-cz)/.0035; r=R.transform((S,S),Image.EXTENT,(cx-q,cy-q,cx+q,cy+q),Image.BICUBIC); rows.append((r,g))
o=Image.new('RGB',(S*4+18,S*3+12),'white')
for i,(r,g) in enumerate(rows): o.paste(r,((i%2)*(2*S+12),(i//2)*(S+6))); o.paste(g,((i%2)*(2*S+12)+S,(i//2)*(S+6)))
o.save(out)

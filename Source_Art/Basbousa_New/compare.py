"""reference | render | blend, same scale. py compare.py out.png name:sheetindex:view ...  view = hf hr f r b (pictures p_<name>_<k>_<nn>.png are found by order)"""
import sys,glob
from PIL import Image
R=Image.open('reference/basbousa_reference.png').convert('RGB'); T='E:/PogoCat/Tests/bas2/'; rows=[]
for a in sys.argv[2:]:
    f,v=a.split(':'); im=Image.open(T+f).convert('RGB'); n=im.size[0]; sc=.70 if v[0]=='h' else 1.26; cz=1.385 if v[0]=='h' else 1.12; cx={'f':158.5,'r':583-(.10-.108)/.0035*-1,'b':1001}[v[-1]]
    if v[-1]=='r': cx=583+(.108-(.08 if v[0]=='h' else .10))/.0035
    h=sc/2/.0035; cy=(1.761-cz)/.0035; r=R.crop([int(round((cx-h)*4))/4,0,1,1]) if 0 else R.transform((n,n),Image.EXTENT,(cx-h,cy-h,cx+h,cy+h),Image.BICUBIC); w=Image.new('RGB',(n*3,n)); w.paste(r,(0,0)); w.paste(im,(n,0)); w.paste(Image.blend(r,im,.5),(2*n,0)); rows.append(w.resize((1860,620)))
o=Image.new('RGB',(1860,620*len(rows)))
for i,w in enumerate(rows): o.paste(w,(0,620*i))
o.save(sys.argv[1])

import sys
from PIL import Image
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=sys.argv[4:]; ims=[Image.open(f).convert('RGB') for f in fs]; h=int(w*ims[0].height/ims[0].width); rows=(len(ims)+cols-1)//cols; s=Image.new('RGB',(cols*w+(cols-1)*6,rows*h+(rows-1)*6),'white')
for i,m in enumerate(ims): s.paste(m.resize((w,h),Image.LANCZOS),((i%cols)*(w+6),(i//cols)*(h+6)))
s.save(out,quality=90)

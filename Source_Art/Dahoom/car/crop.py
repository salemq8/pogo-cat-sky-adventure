"""crop.py out.png zoom "view:x0,y0,x1,y1" ... : enlarged windows of the drawings side by side (true colours)"""
import sys, glob
from PIL import Image
from cgrid import D, NN
o=[]; z=float(sys.argv[2])
for a in sys.argv[3:]:
    v,b=a.split(':'); x0,y0,x1,y1=[int(k) for k in b.split(',')]; im=(Image.open(glob.glob('E:/PogoCat/Source_Art/Dahoom/ref2_zip/Dahoom/Vehicle/*.png')[0]) if v=='scene' else Image.open(D+NN[v]+'.png')).convert('RGB').crop((x0,y0,x1,y1)); o.append(im.resize((int(im.width*z),int(im.height*z)),Image.LANCZOS))
w=max(sum(i.width+6 for i in o),1); s=Image.new('RGB',(w,max(i.height for i in o)),'white'); x=0
for i in o: s.paste(i,(x,0)); x+=i.width+6
s.save('E:/PogoCat/Tests/dahoom/car/'+sys.argv[1]); print(s.size)

"""zoom.py out.png "ex,ey,ez,tx,ty,tz,fov" … : close pictures of race.npz (ALONE=1 without driver, DRV= his file)"""
import sys, os, look_race as R, view as V
from PIL import Image
P=R.car()+[R.steer()]+([] if os.environ.get('ALONE') else [R.driver()]); m=[]
for a in sys.argv[2:]: q=[float(x) for x in a.split(',')]; m.append(V.shot(P,(q[:3],q[3:6],q[6]),(900,600),R.tex()))
c=2 if len(m)>1 else 1; s=Image.new('RGB',(900*c,600*((len(m)+c-1)//c))); [s.paste(x,(900*(i%c),600*(i//c))) for i,x in enumerate(m)]; s.save(sys.argv[1]); print(s.size)

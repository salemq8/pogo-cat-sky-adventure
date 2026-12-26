"""posecmp.py out.png: Details/Idle.png next to lean, Details/Offer.png next to hold, plus the back; quick loop for the pose numbers in dah_clips.py"""
import sys, subprocess
from PIL import Image
T='E:/PogoCat/Tests/dahoom/'; R='ref/Dahoom/Details/'; out=sys.argv[1]; L=sys.argv[2] if len(sys.argv)>2 else '36'; J=[('lean:0','e%s_0'%L,'pc0'),('hold:0','e4_0','pc1'),('idle:0','180','pc2'),('hold:0','180','pc3'),('lean:0','270','pc4')]
P=[subprocess.Popen([sys.executable,'view.py',v,T+n,'head','','1','raw=1','flower=1','ss=2','pose='+p,'at=0,0,.94,2.0'],stdout=subprocess.DEVNULL) for p,v,n in J[:3]]; [p.wait() for p in P]; P=[subprocess.Popen([sys.executable,'view.py',v,T+n,'head','','1','raw=1','flower=1','ss=2','pose='+p,'at=0,0,.94,2.0'],stdout=subprocess.DEVNULL) for p,v,n in J[3:]]; [p.wait() for p in P]
S=700; k=S/2.0*.00365; a=[]                                                    # 0.00365 m per drawn pixel
for f,x0 in (('Idle',255),('Offer',745-512)): r=Image.open(R+f+'.png').convert('RGB'); m=r.resize((int(r.width*k),int(r.height*k)),Image.LANCZOS); c=Image.new('RGB',(S,S),(255,250,243)); c.paste(m,(int(S/2-x0*k),int(S*.5+(.94+.03)*S/2-535*k))); a.append(c)
I=[Image.open(T+n+'_'+v+'.png').resize((S,S),Image.LANCZOS) for p,v,n in J]; o=Image.new('RGB',(S*7,S)); [o.paste(i,(j*S,0)) for j,i in enumerate([a[0],I[0],a[1],I[1],I[2],I[3],I[4]])]; o.save(T+out); print(o.size)

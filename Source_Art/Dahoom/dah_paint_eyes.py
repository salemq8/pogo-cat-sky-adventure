"""Dahoom, step 6c: textures/Dahoom_Eyes.png. Left half = his left eye, right half = his right eye; 480 traced pixels fill one half (see dah_face.py)."""
from dah_lib import *
W2,H2=2048,1024; X,Y=np.meshgrid((np.arange(W2)+.5)/W2,(np.arange(H2)+.5)/H2); lf=X<.5; u=np.where(lf,X*2,(X-.5)*2); sd=np.where(lf,1,-1); px=(384-sd*(u-.5)*480).astype(F); py=(518-(Y-.5)*480).astype(F)     # px: traced pixels, the outer corner is on the left
el=lambda cx,cy,rx,ry:np.hypot((px-cx)/rx,(py-cy)/ry); cx=np.where(lf,427,419); hc=np.where(lf,475,380); pc=np.where(lf,430,424)
e=np.broadcast_to(hx('FBEFE3'),X.shape+(3,)).copy(); e=mix(e,hx('FFFAF2'),st(1.0,.2,el(300,540,60,90))*.6); e=mix(e,hx('F1DDCB'),st(596,640,py)*.5)
line=np.interp(px,[205,222,240,268,300,330,560],[545,522,497,476,463,455,455]); e=mix(e,hx('DDAF90'),st(line+4,line-4,py)); e=mix(e,hx('C08C6C'),st(line-28,line-75,py)*.45)
ir=el(cx,522,124,126); IC=mix(hx('2A1811'),hx('38200F'),st(470,540,py)); IC=mix(IC,mix(hx('5A2E1C'),hx('78401F'),st(570,640,py)),st(1.02,.98,el(cx-10,650,150,110))*st(1.02,.98,el(cx+60,690,190,160))*.95); IC=mix(IC,hx('4A271B'),st(1.05,.95,el(cx+84,560,46,56))*.55); IC=mix(IC,hx('4A271B'),st(1.05,.95,el(cx-78,560,46,40))*.45)
IC=mix(IC,hx('1A0E0A'),st(470,400,py)*.75); IC=mix(IC,hx('130A07'),st(1.04,.97,el(pc,531,55,56))); IC=mix(IC,hx('0B0503'),st(.835,.905,ir)); e=mix(e,hx('FFFFFF'),st(1.10,1.02,ir)*st(400,520,py)*.8); e=mix(e,IC,st(1.012,.988,ir))
hl=el(hc,466,27,26); e=mix(e,hx('0B0503'),st(1.36,1.10,hl)*st(1.02,.98,ir)*.85); e=mix(e,hx('FFFFFF'),st(1.05,.95,hl)); e=mix(e,hx('F1EFEC'),st(.75,.35,hl)*.8)
save(e,'Dahoom_Eyes.png')

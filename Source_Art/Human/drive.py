"""Clip 'Drive' for Salem, Omar and Dhari: sitting in the kart, back relaxed, both hands closed round the wheel (runs right after pose.py).
The numbers are the ones of KartDriverRig in KartVisual.cs; the game fine-tunes arms and legs while the wheel turns."""
SIZE=.68; SEAT=(0,.445,-.145); WHEEL=(0,.665,.195); TILT=28; RIM,GRIPIN,GRIPDOWN,ROLL=.135,.072,.064,34
def KP(x,y,z): return Vector((-x/SIZE,-(z-SEAT[2])/SIZE,(y-SEAT[1])/SIZE+HD['pelvis'].z))       # a point of the kart (x right, y up, z ahead) seen by the character
def KD(x,y,z): return Vector((-x,-z,y))
def wheelpoint(x,y,z): t=math.radians(TILT); return (WHEEL[0]+x,WHEEL[1]+y*math.cos(t)-z*math.sin(t),WHEEL[2]+y*math.sin(t)+z*math.cos(t))
def drive(p,t):
    b=S(2*t); p.turn('pelvis',x=-5); p.turn('spine',x=7+.4*b); p.turn('chest',x=9+.7*b); p.turn('neck',x=-5); p.turn('head',x=-5-.6*b,y=.8*S(t),z=1.2*S(t+.5)); breathe(p,2*t,.8)
    t0=math.radians(TILT); ahead=KD(0,-math.sin(t0),math.cos(t0)); r=math.radians(ROLL)
    for i,S_ in enumerate(('.L','.R')):
        sd=-1 if i==0 else 1; out=KD(sd,0,0); f=ahead*math.cos(r)-out*math.sin(r); bk=out*math.cos(r)+ahead*math.sin(r); w=KP(*wheelpoint(sd*RIM,0,0))+bk*GRIPDOWN-f*GRIPIN
        p.arm(S_,wrist=w,pole=KD(sd*.55,-1,-.25),finger=f,back=bk,hand='grip'); p.leg(S_,KP(sd*.118,.300,.095),KD(sd*.45,1,.35),E(x=-24,z=-sd*10))
clip('Drive',90,drive,3)

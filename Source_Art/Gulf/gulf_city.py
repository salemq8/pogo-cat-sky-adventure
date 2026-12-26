"""Everything that stands round the four Gulf tracks.  blender -b --python gulf_city.py -- export <Models>
The landmarks are in marks_kuwait, marks_doha, marks_riyadh, marks_jeddah, the other houses in marks_city, the kit in fkit; prev.py makes pictures."""
import sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fkit import *
ARG=sys.argv[sys.argv.index('--')+1:]; reset()
import marks_kuwait, marks_doha, marks_riyadh, marks_jeddah, marks_city
import fkit
def new(n,win=False):
    r=fkit.new(n,*(['w'] if win else [])); return r
# ================= camels, tents, palms, boats =================
a=new('Camel'); CM=C_('D9A566'); CMD=C_('A97440'); cc=lambda p:mix(CM,CMD,sst(1.2,.5,p.z)*.6)
a.solid(ellipsoid((0,.15,1.45),(.42,.85,.42),seg=24,rings=16),cc); a.solid(ellipsoid((0,.15,1.90),(.26,.36,.34),seg=20,rings=14),cc); a.solid(tube([(0,-.55,1.45),(0,-1.05,1.30),(0,-1.30,1.75),(0,-1.36,2.25)],[.26,.18,.13],seg=14,sub=6,caps=3),cc); a.solid(ellipsoid((0,-1.55,2.33),(.15,.30,.15),seg=18,rings=12),cc); a.solid(ellipsoid((0,-1.80,2.27),(.12,.12,.11),seg=14,rings=10),C_('EBC48C'))
for s in (1,-1):
    a.solid(ellipsoid((s*.13,-1.36,2.48),(.05,.05,.10),seg=8,rings=6),CMD); a.solid(ellipsoid((s*.12,-1.62,2.41),(.035,.03,.045),seg=8,rings=6),C_('201A22'))
    for y in (-.42,.72): a.solid(tube([(s*.22,y,1.3),(s*.23,y+.04,.75),(s*.23,y,.08)],[.15,.085,.075],seg=10,sub=3,caps=2),cc); a.solid(ellipsoid((s*.23,y-.04,.07),(.11,.13,.07),seg=10,rings=6),CMD)
a.solid(tube([(0,.95,1.55),(0,1.1,1.2),(0,1.08,.95)],[.05,.03,.07],seg=8,sub=3),CMD); SD=[C_('C2303A'),C_('FBF1DE'),C_('2A2430'),C_('E0912F')]; a.solid(ellipsoid((0,.15,1.62),(.455,.50,.40),seg=28,rings=20,shape=lambda v:V((v.x,v.y,max(v.z,-.35)))),lambda p:SD[int((p.y+3)/.115)%4])
a=new('Tent'); 
for i in range(18):
    y=-3+i*6/17.; h=2.5-.22*math.sin(math.pi*((i%6)/5.0 if i%6 else 0)); 
rowz=[]; N=24; pro=[(-3.3,.0),(-3.0,1.25),(-1.5,1.95),(0,2.6),(1.5,1.95),(3.0,1.25),(3.3,.0)]
vs=[(x,-3.6+7.2*i/N,z-(.16*math.sin(math.pi*((i%8)/8))**2 if 1.0<z else 0)) for i in range(N+1) for x,z in pro]; fs=[(i*7+j,i*7+j+1,(i+1)*7+j+1,(i+1)*7+j) for i in range(N) for j in range(6)]
for f in fs:
    c=sum((V(vs[i]) for i in f),V())/4; k=int((c.y+3.6)/.3)%8; col=C_('2E2530') if k in (0,1,2,5,6) else (C_('C2303A') if k==3 else (C_('FBF1DE') if k==4 else C_('8E2430'))); a.two(([vs[i] for i in f],[(0,1,2,3)]),col)
for y in (-3.5,0,3.5): a.solid(cyl((0,y,0),(0,y,2.75),.07,.07,8),WOOD)
a.two(([(-3.2,3.58,0),(3.2,3.58,0),(3.0,3.58,1.2),(0,3.58,2.5),(-3.0,3.58,1.2)],[(0,1,2,3,4)]),C_('3A2E3C')); a.flat(cube((0,0,.06),(2.7,3.2,.06)),lambda c:C_('B52B36')); [a.solid(ellipsoid((s*2.3,y,.32),(.35,.7,.28),seg=14,rings=10),C_('E0912F') if k%2 else C_('C2303A')) for s in (1,-1) for k,y in enumerate((-1.9,0,1.9))]
# ================= for all =================
def frond(a,yaw,up,L,col0,col1,droop):
    R=rz(yaw); N=9; ps=[]
    for i in range(N+1): t=i/N; ps.append(V((0,L*(t-.12*t*t),up*t-droop*t*t*L)))
    for s in (1,-1):
        vs=[];fs=[]
        for i in range(N+1): t=i/N; w_=.36*L*.42*math.sin(math.pi*min(1,.12+t*.90))**.8; vs+=[ps[i],ps[i]+V((s*w_,.18*L*.3,-w_*.42)),ps[min(i+1,N)]*.6+ps[i]*.4]
        for i in range(N): fs.append((i*3,i*3+1,(i+1)*3)); fs.append((i*3+2,i*3+1,(i+1)*3+1))if False else fs.append((i*3+1,(i+1)*3+1,(i+1)*3)) if i%2 else None
        fs=[f for f in fs if f]; a.two(([R@v for v in vs],fs),lambda p:mix(col0,col1,sst(.3,L,math.hypot(p.x,p.y))))
a=new('Palm'); trunk=[(0,0,-.2),(.10,.04,1.6),(.05,.10,3.4),(-.08,.05,5.0)]; path=catmull(trunk,7); 
for i in range(len(path)-1): r=.24-.085*i/len(path); a.solid(cyl(path[i],path[i]+(path[i+1]-path[i])*1.12,r*.88,r*1.16,9),mix(C_('A87B4C'),C_('8A5E38'),i%2))
O['PalmTop']=G(); a=O['PalmTop']
for k in range(11): frond(a,k*360/11+7*(k%2),1.25 if k%2 else .55,2.5 if k%2 else 2.7,C_('4E9A45'),C_('8CCB57'),.36 if k%2 else .40)
O['PalmTop'].v=[p+V((-.08,.05,5.0)) for p in O['PalmTop'].v]
for k in range(5): t=k*1.257+.4; c=V((-.08+.34*math.cos(t),.05+.34*math.sin(t),4.72)); [O['Palm'].solid(ellipsoid(c+V((.10*math.sin(q*2.1),.10*math.cos(q*2.1),-.09*q)),(.075,.075,.095),seg=8,rings=6),C_('B5642A') if q%2 else C_('8A4316')) for q in range(4)]
import marks_ships                                                                    # the old wooden ships: three kinds, flags
a,w=new('Lamp',True); a.solid(lathe([(.20,0),(.17,.35),(.075,.5),(.06,3.6)],seg=12),C_('4A4660')); a.solid(tube([(0,0,3.5),(0,-.25,4.05),(0,-.95,4.10)],[.06,.045],seg=8,sub=5),C_('4A4660')); a.solid(lathe([(.02,.20),(.26,.0),(.28,-.05),(.02,-.05)],seg=16,c=(0,-1.0,4.08)),C_('4A4660')); w.solid(ellipsoid((0,-1.0,4.00),(.19,.19,.12),seg=14,rings=8),C_('FFF0B8'))
a=new('Umbrella'); a.solid(cyl((0,0,0),(0,0,2.5),.045,.045,8),W); n=12; vs=[(0,0,2.75)]+[(1.45*math.cos(2*math.pi*i/n),1.45*math.sin(2*math.pi*i/n),2.2) for i in range(n)]
for i in range(n): a.two(([vs[0],vs[1+i],vs[1+(i+1)%n]],[(0,1,2)]),C_('FF6F5A') if i%2 else W)
a=new('Bench'); a.flat(cube((0,0,.42),(.9,.24,.05)),WOOD); a.flat(cube((0,.24,.75),(.9,.04,.22)),WOOD); [a.flat(cube((s*.7,0,.2),(.05,.22,.2)),C_('4A4660')) for s in (1,-1)]
t=tris(); print('TRIS',sum(t.values()),{n:k for n,k in t.items() if k>9000})
if ARG[0]=='export': obs=finish_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'GulfCity.blend')); export(os.path.join(ARG[1],'GulfCity.fbx'),obs); print('EXPORTED',len(obs))

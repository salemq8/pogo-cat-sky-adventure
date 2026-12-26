"""Helpers for the Gulf props: flat shaded boxes, windows, badges.  Forward is -Y, metres, Z up."""
import sys, os, random
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..')); sys.path.insert(0,os.path.join(HERE,'..','Karts'))
from car_kit import *
W=(1,1,1); GOLD=hexc('F2B632'); GOLDD=hexc('B97A1C'); WOOD=hexc('8A5A34'); WOODD=hexc('5B3822'); IVORY=hexc('FBF3E2'); SEA=hexc('2AA6B8')
class G(Mesh):
    """solid = closed shape turned outwards, smooth. flat = every face with its own corners, so edges stay crisp. two = seen from both sides."""
    def solid(s,g,col): Mesh.add(s,*outward(g),col,'x'); return s
    def raw(s,g,col): Mesh.add(s,*g,col,'x'); return s
    def flat(s,g,col):
        vs,fs=outward(g); 
        for f in fs:
            c=sum((V(vs[i]) for i in f),V())/len(f); k=col(c) if callable(col) else col; Mesh.add(s,[vs[i] for i in f],[tuple(range(len(f)))],k,'x')
        return s
    def two(s,g,col): vs,fs=g; Mesh.add(s,vs,fs,col,'x'); Mesh.add(s,vs,[f[::-1] for f in fs],col,'x'); return s
    def quad(s,c,u,v,col): c,u,v=V(c),V(u),V(v); Mesh.add(s,[c-u-v,c+u-v,c+u+v,c-u+v],[(0,1,2,3)],col,'x'); return s
def cube(c,h,rot=None):
    c=V(c); R=rot or Matrix.Identity(3); vs=[c+R@V((x*h[0],y*h[1],z*h[2])) for x,y,z in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]; return vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def cyl(a,b,r0,r1=None,seg=12): return tube([a,b],[r0,r0 if r1 is None else r1],seg=seg,sub=1,caps=1)
def badge(pts,y,d,back=True):
    """Pillow with an outline in the XZ plane, bulging to -Y (and +Y)."""
    n=len(pts); cx=sum(p[0] for p in pts)/n; cz=sum(p[1] for p in pts)/n; vs=[];fs=[]; ring=[(1,0),(.97,d*.55),(.88,d*.85),(.5,d),(.02,d)]; full=[(q,-k) for q,k in ring[::-1]]+([(q,k) for q,k in ring[1:]] if back else [(.02,0)])
    for q,o in full:
        for p in pts: vs.append((cx+(p[0]-cx)*q,y+o,cz+(p[1]-cz)*q))
    for i in range(len(full)-1):
        for j in range(n): a=i*n+j; b=i*n+(j+1)%n; fs.append((a,b,b+n,a+n))
    fs.append(tuple(range(n))[::-1]); fs.append(tuple(range(len(vs)-n,len(vs)))); return vs,fs
def windows(gl,c,w,d,z0,z1,fl,cols,fw=.62,fh=.60,rnd=None,lit=.55,on=hexc('FFE2A0'),off=hexc('4E7C9E'),off2=hexc('6FA5C4'),rot=0,skip=()):
    """Window quads on the four sides of a box centred at c (x,y), half sizes w,d."""
    R=rz(rot); rnd=rnd or random.Random(3); H=(z1-z0)/fl; base=V((c[0],c[1],0))
    for f in range(fl):
        z=z0+(f+.5)*H
        for side in range(4):
            if side in skip: continue
            hw=w if side%2==0 else d; hd=d if side%2==0 else w; nc=cols if side%2==0 else max(1,round(cols*d/w)); q=Matrix.Rotation(side*math.pi/2,3,'Z')
            for k in range(nc):
                x=(k+.5)/nc*2*hw-hw; u=hw/nc*fw; col=mix(on,W,rnd.random()*.25) if rnd.random()<lit else mix(off,off2,rnd.random()); gl.quad(base+R@(q@V((x,-hd-.03,z))),R@(q@V((u,0,0))),(0,0,H*.5*fh),col)
def finish(d):
    obs=[]
    for n,m in d.items():
        if len(m.v)==0: continue
        obs.append(m.build(n,None,.6))
    return obs

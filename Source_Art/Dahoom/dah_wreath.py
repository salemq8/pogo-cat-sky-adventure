"""Dahoom, step 1c: the flower wreath and the single flower for the hand, as vertex-coloured meshes -> build/wreath.npz
Flowers after ref/Dahoom/Details/Wreath.png (six broad petals with a crease, round beaded middle, small olive leaves); order and places after the front view."""
import numpy as np, os
HERE=os.path.dirname(os.path.abspath(__file__))
hx=lambda s:np.array([int(s[i:i+2],16)/255 for i in (0,2,4)])
mix=lambda a,b,t:a+(b-a)*np.clip(t,0,1)[...,None] if np.ndim(t) else a+(b-a)*np.clip(t,0,1)
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
#            petal, towards the middle, light tip, crease, rim, beads, line round the beads
KIND={'yellow':('FCC14A','F3A02C','FFDC7C','DE8A1E','A8551A','FFD45E','C9771C'),'orange':('EC6B35','CF4A1E','F98A50','A93A18','7C2A12','FF9A3C','A8431A'),'red':('CB3322','A41F16','DE4A34','82170F','5E100B','FF8A34','7E1A10'),'amber':('F79C34','E2741E','FFB855','B9561A','8A3E12','FFC24A','A8521A')}
LEAF,LEAFL,LEAFD,TWIG=hx('736C2C'),hx('978F44'),hx('403B19'),hx('1E1A0F')
class Mesh:
    def __init__(s): s.v=[];s.q=[];s.c=[];s.n=0
    def add(s,v,q,c): v=np.asarray(v,float); q=np.asarray(q); s.v.append(v); s.c.append(np.broadcast_to(c,(len(v),3))); s.q.append(np.where(q>=0,q+s.n,-1)); s.n+=len(v)
    def get(s): return np.concatenate(s.v),np.concatenate(s.q),np.concatenate(s.c)
def rings(n,m,cap=True,base=0):
    """quads between m rings of n points; the first point is the middle when cap"""
    o=base+(1 if cap else 0); q=[[base,o+j,o+(j+1)%n,-1] for j in range(n)] if cap else []; return q+[[o+i*n+j,o+(i+1)*n+j,o+(i+1)*n+(j+1)%n,o+i*n+(j+1)%n] for i in range(m-1) for j in range(n)]
def frame(nrm,up):
    n=np.asarray(nrm,float); n/=np.linalg.norm(n); u=np.asarray(up,float); u=u-n*(u@n); u/=np.linalg.norm(u); return np.stack([np.cross(u,n),u,n],1)            # columns: right, up, out
def flower(m,c,R,size,kind,rng,petals=6,turn=0,dome=.34,back=True):
    """c middle, R frame (columns), size = radius"""
    P,I,L,C,E,B,G=[hx(x) for x in KIND[kind]]; seg=18
    for k in range(petals):
        a=turn+2*np.pi*k/petals+rng.uniform(-.05,.05); ln=.425*rng.uniform(.96,1.04); wd=.405*rng.uniform(.97,1.03); r0=.575; dent=.05*(rng.random()<.45); lift=.060*(k%2)+rng.uniform(-.012,.012); th=np.arange(seg)*2*np.pi/seg
        qs=[0,.42,.74,.93,1.0]; V=[];K=[]
        def pt(q,t):
            sn,cs=np.sin(t),np.cos(t); u=q*np.sign(sn)*np.abs(sn)**.86; w=q*np.sign(cs)*np.abs(cs)**.86; wid=wd*(1+.40*w-.06*w*w); x=r0+ln*w-dent*q*np.exp(-(((t+np.pi)%(2*np.pi)-np.pi)/.34)**2); y=wid*u; return x,y
        def height(x,y,q): r=np.hypot(x,y); return dome*(1-(r/1.02)**2.2)+lift*st(.25,.6,r)+.085*(1-q**2.4)*st(.10,.45,r)
        def colour(x,y,q):
            r=np.hypot(x,y); s=np.abs(y)/(wd+1e-6); col=mix(np.tile(P,(np.size(x),1)),I,st(.62,.24,r)*.85); col=mix(col,L,st(.60,.98,r)*st(.95,.55,q)*.75); col=mix(col,C,st(.105,.0,np.abs(y))*st(.74,.30,r)*.85); return mix(col,E,st(.90,1.0,q))
        x,y=pt(0,np.zeros(1)); V.append(np.stack([x,y,height(x,y,0)],1)); K.append(colour(x,y,0.0))
        for q in qs[1:]: x,y=pt(q,th); z=height(x,y,q)-(.030 if q==1.0 else 0); V.append(np.stack([x,y,z],1)); K.append(colour(x,y,q))
        n=len(np.concatenate(V)); q4=rings(seg,4)
        if back:                                                             # closed underneath, so that a petal seen from behind is not missing
            x,y=pt(0,np.zeros(1)); V.append(np.stack([x,y,height(x,y,1.0)-.10],1)); K.append(mix(P,I,.45)[None]*.94); o=1+3*seg; q4=q4+[[n,o+(j+1)%seg,o+j,-1] for j in range(seg)]
        v=np.concatenate(V); ca,sa=np.cos(a),np.sin(a); v=np.stack([v[:,0]*ca-v[:,1]*sa,v[:,0]*sa+v[:,1]*ca,v[:,2]],1); m.add(c+(v*size)@R.T,q4,np.concatenate(K))
    # beaded middle: a low button with one bead in the centre and six round it
    seg=18; V=[[0,0,dome+.135]]; K=[B]
    for r,h in ((.075,.150),(.125,.128),(.190,.140),(.235,.110),(.262,.020)):
        for j in range(seg):
            t=2*np.pi*j/seg; b=.5+.5*np.cos(6*t); hh=h+(.022*b if r in (.190,.235) else 0); V.append([r*np.cos(t),r*np.sin(t),dome+hh]); K.append(mix(B,G,.80 if r==.125 else (1-b)*.75 if r in (.190,.235) else .95 if r==.262 else 0.))
    m.add(c+(np.array(V)*size)@R.T,rings(seg,5),np.array(K))
def leaf(m,c,R,ln,wd=.46,curl=.18,tone=0.):
    """R: columns right, up = along the leaf, out"""
    nu,nv=7,5; V=[];K=[]
    for i in range(nu):
        t=i/(nu-1); w=wd*np.sin(np.pi*min(1,(.04+.96*t)**.80))**.85 if 0<i<nu-1 else .02
        for j in range(nv): s=j/(nv-1)*2-1; V.append([s*w*.5,t,curl*np.sin(np.pi*t*.9)*.6+.10*abs(s)*w*2-.05*t-.03*(abs(s)>.9)]); K.append(mix(mix(mix(LEAF,LEAFL,st(.9,.2,abs(s))*st(0,.35,abs(s))*.75),LEAFD,(.75 if j==2 else 0)*(1-t*.5)),LEAFD,.85 if j in(0,nv-1) or i==nu-1 else tone))
    q=[[i*nv+j,i*nv+j+1,(i+1)*nv+j+1,(i+1)*nv+j] for i in range(nu-1) for j in range(nv-1)]; v=np.array(V); b=v-[0,0,.05]; n=len(v); m.add(c+(np.concatenate([v,b])*ln)@R.T,q+[[n+x for x in f[::-1]] for f in q],np.concatenate([np.array(K),np.array(K)*.62]))
# ---------------------------------------------------------------- the ring: middle, tilt and radius measured in the views (see dah_hair.py)
A=np.radians(29); RC=np.array([0,.070,1.622]); RU=np.array([0,np.cos(A),-np.sin(A)]); RN=np.array([0,np.sin(A),np.cos(A)]); X=np.array([1.,0,0]); RAD=.302
from scipy.interpolate import PchipInterpolator
#             how much higher than the front view alone says, from all eight drawings (ringfit.py): his right side and both rear quarters
DZ=PchipInterpolator([-180,-160,-140,-125,-110,-90,-75,-60,-45,-20,0,20,45,60,75,90,105,120,135,150,180],[0,.008,.030,.044,.044,.032,.020,.014,.012,.006,.006,.008,.008,.002,.000,.006,.026,.036,.026,.006,0])
def ring(phi,r=RAD,h=0):
    """phi: 0 = front, + towards his left"""
    p=RC+r*(np.sin(phi)*X-np.cos(phi)*RU)+h*RN; g=DZ((np.degrees(phi)+180)%360-180); p[2]+=g-.026*np.sin(phi)**2; p[:2]=RC[:2]+(p[:2]-RC[:2])*(1-.20*g); return p
ORDER=['yellow','orange','yellow','red','amber','yellow','orange','orange','yellow','red','orange','yellow','orange','red','yellow','red','red']; SIZE=[.0710,.0670,.0690,.0650,.0630,.0680,.0650,.0655,.0700,.0670,.0650,.0680,.0650,.0650,.0665,.0690,.0650]
def wreath():
    rng=np.random.default_rng(5); m=Mesh(); N=len(ORDER)
    n=68; seg=7; V=[]; K=[]                                                  # twig that carries everything
    for i in range(n):
        f=2*np.pi*i/n; c=ring(f,RAD-.010,-.002); rad=np.sin(f)*X-np.cos(f)*RU
        for j in range(seg): t=2*np.pi*j/seg; V.append(c+.0165*(np.cos(t)*rad+np.sin(t)*RN)); K.append(mix(TWIG,LEAFD,.10+.20*np.cos(t)))
    m.add(V,[[i*seg+j,((i+1)%n)*seg+j,((i+1)%n)*seg+(j+1)%seg,i*seg+(j+1)%seg] for i in range(n) for j in range(seg)],np.array(K))
    for i,(k,s) in enumerate(zip(ORDER,SIZE)):
        f=2*np.pi*i/N; rad=np.sin(f)*X-np.cos(f)*RU; nr=rad+RN*.32+rng.uniform(-.06,.06,3)-np.array([0,.42,0])*st(.25,.90,abs(np.sin(f)))*st(-.75,-.05,np.cos(f)); flower(m,ring(f,RAD+.003+.006*(i%2),.004),frame(nr,RN),s,k,rng,turn=rng.uniform(0,1.05))
    # leaves: (place on the ring in steps, sideways of the ring: + up / - down, length)
    for a,side,ln in ((-.46,1,.060),(-.55,-1,.056),(.52,1,.044),(1.5,-1,.046),(2.45,1,.054),(2.60,-1,.050),(3.45,1,.052),(3.55,-1,.050),(4.55,1,.056),(4.62,-1,.060),(5.42,-1,.058),(5.60,1,.052),(6.5,1,.048),(7.5,-1,.050),(8.45,1,.056),(8.52,-1,.054),(9.5,-1,.048),(10.45,1,.052),(10.50,-1,.058),(11.42,-1,.060),(11.50,1,.056),(12.5,-1,.062),(13.45,1,.056),(13.50,-1,.056),(14.5,1,.050),(15.5,-1,.046)):
        f=2*np.pi*a/N; rad=np.sin(f)*X-np.cos(f)*RU; tan=np.cos(f)*X+np.sin(f)*RU; u=RN*side*.95+tan*rng.uniform(-.40,.40)+rad*.13; nr=rad*.9+RN*.25*side; leaf(m,ring(f,RAD-.015,.024*side),frame(nr,u),ln*1.16,wd=.62)
    for a,up,ln,sd in ((-95,-1.05,.066,.35),(-96,.95,.052,-.20),(95,.95,.056,-.25),(96,-1.05,.064,.30)):          # pairs that point outwards at both ends and at the back, as in the views
        f=np.radians(a); rad=np.sin(f)*X-np.cos(f)*RU; tan=np.cos(f)*X+np.sin(f)*RU; u=rad+RN*up+tan*sd; nr=-np.array([0,1.,0])*(1 if abs(a)<120 else 0)+RN*.8+rad*.2; leaf(m,ring(f,RAD-.014,.040*np.sign(up)),frame(nr,u),ln*1.12,wd=.78)
    return m.get()
def prop():
    """flower for the hand: the stem runs along +z through the origin (= middle of the fist), the blossom looks to -y"""
    rng=np.random.default_rng(2); m=Mesh(); seg=8; zs=np.linspace(-.085,.150,12); V=[];K=[]; bend=lambda z:np.array([.006*np.sin(z*9),-.010*np.clip((z-.02)/.13,0,1)**2,z])
    for z in zs:
        for j in range(seg): t=2*np.pi*j/seg; V.append(bend(z)+.0075*np.array([np.cos(t),np.sin(t),0])); K.append(mix(hx('8A7A2E'),hx('55501C'),.5+.5*np.sin(t)))
    n=len(V); V+= [bend(zs[0]),bend(zs[-1])]; K+=[LEAFD,LEAFD]; q=[[i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j] for i in range(len(zs)-1) for j in range(seg)]+[[n,(j+1)%seg,j,-1] for j in range(seg)]+[[n+1,(len(zs)-1)*seg+j,(len(zs)-1)*seg+(j+1)%seg,-1] for j in range(seg)]; m.add(V,q,np.array(K))
    for s in (1,-1): leaf(m,bend(.062)+[s*.004,0,0],frame([-.10*s,-1,.25],[s*.93,-.05,.42]),.098,wd=.50,curl=.10)
    fr=frame([0,-1,.22],[0,0,1]); fc=bend(.150)+[0,-.004,.030]; V=[];K=[]                       # green cup behind the blossom
    for r,h,k in ((.0085,-.034,.3),(.020,-.022,.6),(.036,-.008,.8),(.044,.004,.45),(.030,.010,.2)):
        for j in range(12): t=2*np.pi*j/12; rr=r*(1+(.16*np.cos(5*t) if r>.03 else 0)); V.append(fc+fr@np.array([rr*np.cos(t),rr*np.sin(t),h])); K.append(mix(LEAFD,LEAFL,k))
    n=len(V); V.append(fc+fr@np.array([0,0,-.036])); K.append(LEAFD); V.append(fc+fr@np.array([0,0,.012])); K.append(LEAFD); q=[[i*12+j,i*12+(j+1)%12,(i+1)*12+(j+1)%12,(i+1)*12+j] for i in range(4) for j in range(12)]+[[n,(j+1)%12,j,-1] for j in range(12)]+[[n+1,48+j,48+(j+1)%12,-1] for j in range(12)]; m.add(V,q,np.array(K))
    flower(m,fc,fr,.088,'yellow',rng,turn=np.pi/6,dome=.24); return m.get()
if __name__=='__main__':
    o={}
    for n,f in (('wreath',wreath),('flower',prop)): v,q,c=f(); o[n+'_v'],o[n+'_q'],o[n+'_c']=v,q,c; print(n,len(v),'verts',int((q[:,3]>=0).sum()+len(q)),'tris')
    np.savez(os.path.join(HERE,'build','wreath.npz'),**o)

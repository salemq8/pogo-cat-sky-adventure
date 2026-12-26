"""numpy twin of ../Human/pose.py: the same rules for arms, legs, fingers and helper bones, so every pose and clip can be looked at without Blender (view.py pose=...)."""
import numpy as np, math, os, sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','Human')); import hand as HA, hands as HS, dah_hand as DH
A_=lambda *v:np.array(v[0] if len(v)==1 else v,float); unit=lambda v:v/max(np.linalg.norm(v),1e-12); ID=np.eye(3)
def aa(v,r): v=unit(A_(v)); c,s=math.cos(r),math.sin(r); K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return ID*c+K*s+np.outer(v,v)*(1-c)
def E(x=0,y=0,z=0): return aa((0,0,1),math.radians(z))@aa((0,1,0),math.radians(y))@aa((1,0,0),math.radians(x))
def ax(v,g): return aa(v,math.radians(g))
def rv(m):
    """axis * angle of a rotation"""
    c=max(-1,min(1,(np.trace(m)-1)/2)); a=math.acos(c); v=A_(m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1])
    if a<1e-7: return np.zeros(3)
    if math.pi-a<1e-4: w,V=np.linalg.eigh(m); return V[:,2]*a
    return unit(v)*a
def half(m,k=.5): r=rv(m); a=np.linalg.norm(r); return aa(r,a*k) if a>1e-9 else ID
def diff(a,b):
    a,b=unit(A_(a)),unit(A_(b)); c=np.cross(a,b); s=np.linalg.norm(c); return aa(c,math.atan2(s,a@b)) if s>1e-9 else ID
def frame(d,back): X=unit(A_(d)); Z=A_(back); Z=unit(Z-X*(Z@X)); return np.stack([X,np.cross(Z,X),Z],1)
def ss(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def turnof(m,a): r=rv(m); g=np.linalg.norm(r); q=math.cos(g/2); p=(r/g@a*math.sin(g/2)) if g>1e-9 else 0; t=2*math.atan2(p,q); t=(t+math.pi)%(2*math.pi)-math.pi; return math.degrees(t)
TW=dict(uptwist=.16,elbow=.30,lowerarm=.42,lowtwist=.72,wrist=1.0); WMAX=46; HD={}; PA={}; REST={}; BL=[]
def setup(bones):
    BL[:]=list(bones); HD.update({n:A_(b[0]) for n,b in bones.items()}); PA.update({n:b[2] for n,b in bones.items()})
    for S_ in ('.L','.R'): REST[S_]=frame(HD['lowerarm'+S_]-HD['upperarm'+S_],(0,0,1))
class Pose:
    def __init__(s): s.D={}; s.loc=np.zeros(3); s.scale={}; s.k={}; s.info={}
    def d(s,n): return s.D[n] if n in s.D else (s.d(PA[n]) if PA[n] else ID)
    def pos(s,n):
        p=PA[n]; q=HD[n].copy() if p is None else s.pos(p)+s.d(p)@(HD[n]-HD[p]); return q+(A_(s.loc) if n=='pelvis' else 0)
    def at(s,n,q):
        """where a point of the rest pose is when bone n carries it"""
        return s.pos(n)+s.d(n)@(A_(q)-HD[n])
    def turn(s,n,x=0,y=0,z=0): s.D[n]=(s.d(PA[n]) if PA[n] else ID)@E(x,y,z)
    def limb(s,a,b,c,target,pole):
        A=s.pos(a); kk=s.k.get(a,1); l1=np.linalg.norm(HD[b]-HD[a])*kk; l2=np.linalg.norm(HD[c]-HD[b])*kk; v=A_(target)-A; d=max(abs(l1-l2)+.002,min(np.linalg.norm(v),l1+l2-.002)); v=unit(v); n=A_(pole); n=unit(n-v*(n@v)); k=(l1*l1+d*d-l2*l2)/(2*l1*d); e=v*(k*l1)+n*(math.sqrt(max(0,1-k*k))*l1); return unit(e),unit(v*d-e)
    def arm(s,S_,up=None,low=None,finger=None,back=None,wrist=None,pole=None,shrug=0,fwd=0,size=1,hand='relax',hand2=None,mix=0,bend=WMAX,auto=1):
        sg=1 if S_=='.L' else -1; s.k['upperarm'+S_]=size; C0=s.d('chest'); s.D.pop('shoulder'+S_,None)
        for it in range(2):
            if it==0: s.turn('shoulder'+S_,y=-sg*shrug,z=-sg*fwd)
            if wrist is not None: u,l=s.limb('upperarm'+S_,'lowerarm'+S_,'hand'+S_,wrist,pole)
            else: u,l=unit(A_(up)),unit(A_(low))
            if it==0 and auto: h=C0.T@u; s.turn('shoulder'+S_,y=-sg*max(shrug,26*ss(-.15,.95,h[2])),z=-sg*max(fwd,24*ss(.25,1,-h[1]))+sg*10*ss(.25,1,h[1]))
        up,low=u,l; C=s.d('shoulder'+S_); X0,Y0,Z0=REST[S_].T; U=diff(C@X0,up)@C; L=diff(up,low)@U
        f=unit(A_(finger if finger is not None else low)); g=math.acos(max(-1,min(1,low@f))); lim=math.radians(bend)
        if g>lim: f=half(diff(low,f),lim/g)@low
        bk=unit(A_(back) if back is not None else L@Z0); H=frame(f,bk)@REST[S_].T; s.D['hand'+S_]=H; sw=diff(low,f); t=turnof(L.T@sw.T@H,X0)
        s.D['deltoid'+S_]=half(U@C.T)@C; s.D['upperarm'+S_]=U; T=lambda k:aa(X0,math.radians(t*TW[k])); s.D['uptwist'+S_]=U@T('uptwist'); s.D['elbow'+S_]=half(L@U.T)@U@T('elbow'); s.D['lowerarm'+S_]=L@T('lowerarm'); s.D['lowtwist'+S_]=L@T('lowtwist'); s.D['wrist'+S_]=half(sw)@L@T('wrist')
        s.info[S_]=(t,math.degrees(min(g,lim)),math.degrees(g)); s.fingers(S_,HS.shape(hand,hand2,mix))
    def fingers(s,S_,sh):
        sg=1 if S_=='.L' else -1; H=s.D['hand'+S_]; R=REST[S_]; Y,Z=R[:,1],R[:,2]
        for i,n in enumerate(DH.NAMES):                                          # only the open hand has fingers that bend
            M=H@ax(Z,sg*sh['spread']*(i-1)); lat=Y
            for k in range(3): M=M@ax(lat,sh['curl'][i][k]); s.D[f'{n}{k+1}{S_}']=M
        M=H; p=DH.joints('thumb'); loc=lambda v:R@A_(v[0],v[1]*sg,v[2])
        for k in range(3): r=loc(p[k+1]-p[k]); d=H@loc(sh['thumb'][k]); M=diff(M@r,d)@M; s.D[f'thumb{k+1}{S_}']=M
    def legs(s,lift=(0,0),out=0,toe=(0,0),fwd=(0,0)):
        for i,S_ in enumerate(('.L','.R')): sg=1-2*i; s.leg(S_,HD['foot'+S_]+A_(sg*out,-fwd[i],lift[i]),(sg*.25,-1,0),E(x=toe[i]))
    def leg(s,S_,ankle,pole,foot):
        u,l=s.limb('upperleg'+S_,'lowerleg'+S_,'foot'+S_,ankle,pole); P=s.d('pelvis'); U=diff(P@(HD['lowerleg'+S_]-HD['upperleg'+S_]),u)@P; L=diff(U@(HD['foot'+S_]-HD['lowerleg'+S_]),l)@U
        s.D['upperleg'+S_]=U; s.D['lowerleg'+S_]=L; s.D['hip'+S_]=half(U@P.T)@P; s.D['knee'+S_]=half(L@U.T)@U; s.D['foot'+S_]=foot
    def skin(s,v,w):
        """linear blend skinning; w: one column per bone in the order of setup()"""
        o=np.zeros_like(v,dtype=float)
        for j,n in enumerate(BL):
            k=w[:,j]
            if k.max()<=0: continue
            m=k>0; o[m]+=((v[m]-HD[n])@(s.d(n).T)*s.scale.get(n,1)+s.pos(n))*k[m,None]
        return o
S,C=math.sin,math.cos; ease=lambda x:(lambda c:c*c*(3-2*c))(max(0,min(1,x))); mixv=lambda a,b,k:tuple(x+(y-x)*k for x,y in zip(a,b))
def breathe(p,t,a=1): pass
def drawn(p,t=0):
    """the neutral pose of the drawings: arms hanging, small loose fists, the back of the hand outwards"""
    for S_,s in (('.L',1),('.R',-1)): p.arm(S_,up=(s*C(math.radians(DR[0])),DR[4],-S(math.radians(DR[0]))),low=(s*C(math.radians(DR[1])),DR[2],-S(math.radians(DR[1]))),finger=(s*.06,-.10,-1),back=(s*1,-.04,0),hand='fist',auto=0)
DR=[63,91,-.06,0,0]

def tpose(p,t=0):
    """Rig/T_Front.png: arms straight out, open hands with the palms down"""
    for S_,s in (('.L',1),('.R',-1)): p.arm(S_,up=(s,.0,-.02),low=(s,.0,-.02),finger=(s,0,-.04),back=(0,0,1),hand='flat',auto=0)

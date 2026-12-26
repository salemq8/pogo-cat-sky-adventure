"""Posing and clips shared by Salem, Omar and Dhari (runs inside Blender; the build script fills in arm, BN and BL and then executes this file).
Every bone gets a rotation measured in world axes from the rest pose. The helper bones are worked out in finish(); KartDriverRig.cs uses the same rules at the wheel."""
import math, sys, os
from mathutils import Vector, Matrix, Quaternion
import hand as HA, hands as HS
RM={n:Matrix(arm.data.bones[n].matrix_local.to_3x3()) for n in BL}; HD={n:Vector(BN[n][0]) for n in BL}; PA={n:BN[n][2] for n in BL}; pb=arm.pose.bones
for b in pb: b.rotation_mode='QUATERNION'
ID=Matrix.Identity(3)
def E(x=0,y=0,z=0): return Matrix.Rotation(math.radians(z),3,'Z')@Matrix.Rotation(math.radians(y),3,'Y')@Matrix.Rotation(math.radians(x),3,'X')
def frame(d,back): X=Vector(d).normalized(); Z=Vector(back); Z=(Z-X*Z.dot(X)).normalized(); return Matrix((X,Z.cross(X),Z)).transposed()
def ax(v,g): return Matrix.Rotation(math.radians(g),3,Vector(v))
def half(m,k=.5): return Quaternion((1,0,0,0)).slerp(m.to_quaternion(),k).to_matrix()
def ss(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
REST={}
for S_ in ('.L','.R'): d=(HD['lowerarm'+S_]-HD['upperarm'+S_]).normalized(); REST[S_]=frame(d,Vector((0,0,1)))
TW=dict(uptwist=.16,elbow=.30,lowerarm=.42,lowtwist=.72,wrist=1.0)           # share of the forearm's turn that has happened by this bone
WMAX=46                                                                      # a wrist bends this far (degrees), the forearm does the rest
def turnof(m,a):
    """angle (deg) of rotation m about axis a, and what is left"""
    q=m.to_quaternion(); p=Vector((q.x,q.y,q.z)).dot(a); g=2*math.atan2(p,q.w); g=(g+math.pi)%(2*math.pi)-math.pi; return math.degrees(g)
class Pose:
    def __init__(s): s.D={}; s.loc=Vector((0,0,0)); s.scale={}; s.k={}; s.info={}
    def d(s,n): return s.D[n] if n in s.D else (s.d(PA[n]) if PA[n] else ID)
    def pos(s,n):
        p=PA[n]; q=HD[n].copy() if p is None else s.pos(p)+s.d(p)@(HD[n]-HD[p])*1; return q+(s.loc if n=='pelvis' else Vector())
    def turn(s,n,x=0,y=0,z=0): s.D[n]=(s.d(PA[n]) if PA[n] else ID)@E(x,y,z)
    def limb(s,a,b,c,target,pole):
        """two-bone reach: returns directions of both bones"""
        A=s.pos(a); kk=s.k.get(a,1); l1=(HD[b]-HD[a]).length*kk; l2=(HD[c]-HD[b]).length*kk; v=Vector(target)-A; d=max(abs(l1-l2)+.002,min(v.length,l1+l2-.002)); v.normalize(); n=Vector(pole); n=(n-v*n.dot(v)).normalized(); k=(l1*l1+d*d-l2*l2)/(2*l1*d); e=v*(k*l1)+n*(math.sqrt(max(0,1-k*k))*l1); return e.normalized(),(v*d-e).normalized()
    def arm(s,S_,up=None,low=None,finger=None,back=None,wrist=None,pole=None,shrug=0,fwd=0,size=1,hand='relax',hand2=None,mix=0,bend=WMAX,auto=1):
        """up/low = directions of the two arm bones, or wrist + pole. finger/back = where the fingers point and where the back of the hand looks."""
        sg=1 if S_=='.L' else -1; s.k['upperarm'+S_]=size; C0=s.d('chest'); s.D.pop('shoulder'+S_,None)
        for it in range(2):                                                  # the collarbone follows the arm: up when it is raised, forward when it reaches
            if it==0: s.turn('shoulder'+S_,y=-sg*shrug,z=-sg*fwd)
            if wrist is not None: u,l=s.limb('upperarm'+S_,'lowerarm'+S_,'hand'+S_,wrist,pole)
            else: u,l=Vector(up).normalized(),Vector(low).normalized()
            if it==0 and auto: h=C0.inverted()@u; s.turn('shoulder'+S_,y=-sg*max(shrug,26*ss(-.15,.95,h.z)),z=-sg*max(fwd,24*ss(.25,1,-h.y))+sg*10*ss(.25,1,h.y))
        up,low=u,l; C=s.d('shoulder'+S_); X0,Y0,Z0=REST[S_].col[0],REST[S_].col[1],REST[S_].col[2]
        U=(C@X0).rotation_difference(up).to_matrix()@C; L=up.rotation_difference(low).to_matrix()@U
        f=Vector(finger if finger is not None else low).normalized(); g=low.angle(f); lim=math.radians(bend)
        if g>lim: q=low.rotation_difference(f); f=Quaternion((1,0,0,0)).slerp(q,lim/g)@low
        bk=Vector(back if back is not None else L@Z0).normalized(); H=frame(f,bk)@REST[S_].transposed(); s.D['hand'+S_]=H
        sw=low.rotation_difference(f).to_matrix(); t=turnof(L.inverted()@sw.inverted()@H,X0)      # turn left after taking the bend away
        s.D['deltoid'+S_]=half(U@C.inverted())@C; s.D['upperarm'+S_]=U; T=lambda k:Matrix.Rotation(math.radians(t*TW[k]),3,X0); s.D['uptwist'+S_]=U@T('uptwist'); s.D['elbow'+S_]=half(L@U.inverted())@U@T('elbow'); s.D['lowerarm'+S_]=L@T('lowerarm'); s.D['lowtwist'+S_]=L@T('lowtwist'); s.D['wrist'+S_]=half(sw)@L@T('wrist')
        s.info[S_]=(t,math.degrees(min(g,lim)),math.degrees(g)); s.fingers(S_,HS.shape(hand,hand2,mix))
        if size!=1: s.scale['upperarm'+S_]=s.scale['deltoid'+S_]=size
    def fingers(s,S_,sh):
        sg=1 if S_=='.L' else -1; H=s.D['hand'+S_]; R=REST[S_]; Y,Z=R.col[1],R.col[2]
        # the right hand is a mirror image: turns about y stay, turns about x and z change sign
        for i,n in enumerate(HA.NAMES):
            M=H@ax(Z,sg*sh['spread']*(i-1.5)); lat=ax(Z,sg*HA.FING[n][1]*.55)@Y
            for k in range(3): M=M@ax(lat,sh['curl'][i][k]-HA.REST[k]); s.D[f'{n}{k+1}{S_}']=M
        M=H; p=HA.joints('thumb'); loc=lambda v:R@Vector((v[0],v[1]*sg,v[2]))
        for k in range(3): r=loc(p[k+1]-p[k]); d=H@loc(sh['thumb'][k]); M=(M@r).rotation_difference(d).to_matrix()@M; s.D[f'thumb{k+1}{S_}']=M
    def legs(s,lift=(0,0),out=0,toe=(0,0),fwd=(0,0)):
        for i,S_ in enumerate(('.L','.R')):
            sg=1-2*i; an=HD['foot'+S_]+Vector((sg*out,-fwd[i],lift[i])); s.leg(S_,an,(sg*.25,-1,0),E(x=toe[i]))
    def leg(s,S_,ankle,pole,foot):
        u,l=s.limb('upperleg'+S_,'lowerleg'+S_,'foot'+S_,ankle,pole); P=s.d('pelvis'); r=(HD['lowerleg'+S_]-HD['upperleg'+S_]).normalized(); U=(P@r).rotation_difference(u).to_matrix()@P; r=(HD['foot'+S_]-HD['lowerleg'+S_]).normalized(); L=(U@r).rotation_difference(l).to_matrix()@U
        s.D['upperleg'+S_]=U; s.D['lowerleg'+S_]=L; s.D['hip'+S_]=half(U@P.inverted())@P; s.D['knee'+S_]=half(L@U.inverted())@U; s.D['foot'+S_]=foot
    def apply(s,f):
        for n in BL:
            b=pb[n]; par=s.d(PA[n]) if PA[n] else ID; own=s.d(n); b.rotation_quaternion=(RM[n].inverted()@par.inverted()@own@RM[n]).to_quaternion(); b.location=RM[n].inverted()@s.loc if n=='pelvis' else (0,0,0); k=s.scale.get(n,1); b.scale=(k,k,k); q=b.rotation_quaternion
            if n in LAST and LAST[n].dot(q)<0: b.rotation_quaternion=q=-q
            LAST[n]=q.copy(); b.keyframe_insert('rotation_quaternion',frame=f)
            if n=='pelvis': b.keyframe_insert('location',frame=f)
            if n in SCALED or n[:8]=='upperarm' or n[:7]=='deltoid': b.keyframe_insert('scale',frame=f)
LAST={}; SCALED=('chest','neck'); LOG=[]
def clip(name,frames,fn,step=2):
    act=bpy.data.actions.new(name); act.use_fake_user=True; LAST.clear(); worst={}
    if arm.animation_data is None: arm.animation_data_create()
    arm.animation_data.action=act
    for f in range(0,frames+1,step):
        p=Pose(); fn(p,2*math.pi*f/frames); p.apply(f)
        for S_,(t,b,w) in p.info.items(): o=worst.setdefault(S_,[0,0]); o[0]=max(o[0],abs(t)); o[1]=max(o[1],w)
    act.use_frame_range=True; act.frame_start=0; act.frame_end=frames; print('CLIP',name,' '.join(f'{k} twist {v[0]:.0f} bend {v[1]:.0f}' for k,v in worst.items()))
S,C=math.sin,math.cos
ease=lambda x:(lambda c:c*c*(3-2*c))(max(0,min(1,x)))
mixv=lambda a,b,k:tuple(x+(y-x)*k for x,y in zip(a,b))
def breathe(p,t,a=1): k=1+.014*a*S(t); p.scale['chest']=k; p.scale['neck']=1/k

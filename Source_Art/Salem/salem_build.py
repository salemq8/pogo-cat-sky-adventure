"""Salem, step 7: final meshes, skeleton, expressions and animation clips -> Salem.blend + Salem.fbx"""
import bpy, numpy as np, os, json, math, sys
from mathutils import Vector, Matrix, Quaternion
H=os.path.dirname(os.path.abspath(__file__)); B=lambda n:os.path.join(H,'build',n); FBX=sys.argv[sys.argv.index('--')+1]
D=np.load(B('model.npz')); UV=np.load(B('uv.npz')); names=json.loads(str(D['names'])); BN=json.loads(str(D['bones'])); BL=list(BN); SHAPES=('Blink','Happy','Smile','Open','BrowUp')
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=30
# ---------------------------------------------------------------- skeleton
ad=bpy.data.armatures.new('SalemRig'); arm=bpy.data.objects.new('SalemRig',ad); sc.collection.objects.link(arm); bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
for n,(a,b,p) in BN.items():
    e=ad.edit_bones.new(n); e.head=a; e.tail=b; e.use_connect=False
    if p: e.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
# ---------------------------------------------------------------- meshes
def mat(n,img,rough):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(H,'textures',img)); b=nt.nodes['Principled BSDF']; nt.links.new(t.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; return m
MB,ME=mat('Salem_Skin_Cloth','Salem_Color.png',.72),mat('Salem_Eyes','Salem_Eyes.png',.18); MU=(.004,.924,.300,.996); objs={}
for grp in ('Body','Head','Eyes'):
    V=[];Q=[];L=[];Wt=[];S={k:[] for k in SHAPES}; o=0
    for i,(g,n,sh) in enumerate(names):
        if g!=grp: continue
        v=D[f'{i}_v']; q=D[f'{i}_q']; fs=[[x for x in f if x>=0] for f in q.tolist()]
        if f'{i}_luv' in UV: L.append(UV[f'{i}_luv'])
        else:
            u=D[f'{i}_uv'].copy()
            if n=='mouth': u=u*[MU[2]-MU[0],MU[3]-MU[1]]+[MU[0],MU[1]]
            elif n[:4]=='lash': u=u*0+[.34,.96]
            elif n[:4]=='brow': u=u*0+[.39,.96]
            else: u=(u-.5)*[.34,.70]+[.25 if n=='eyeL' else .75,.5]
            L.append(np.array([u[x] for f in fs for x in f]))
        V.append(v); Wt.append(D[f'{i}_w']); Q+=[[x+o for x in f] for f in fs]
        for k in SHAPES: S[k].append(D[f'{i}_s_{k}'] if f'{i}_s_{k}' in D else v)
        o+=len(v)
    V=np.concatenate(V); Wt=np.concatenate(Wt); L=np.concatenate(L); me=bpy.data.meshes.new('Salem_'+grp); me.from_pydata(V.tolist(),[],Q); me.polygons.foreach_set('use_smooth',[True]*len(Q)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',L.astype(np.float32).ravel()); ob=bpy.data.objects.new('Salem_'+grp,me); sc.collection.objects.link(ob); me.materials.append(ME if grp=='Eyes' else MB); objs[grp]=ob
    for j in np.flatnonzero(Wt.max(0)>.002):
        vg=ob.vertex_groups.new(name=BL[j]); w=Wt[:,j]
        for x in np.flatnonzero(w>.002): vg.add([int(x)],float(w[x]),'REPLACE')
    ob.parent=arm; md=ob.modifiers.new('Armature','ARMATURE'); md.object=arm
    if grp!='Body':
        ob.shape_key_add(name='Basis')
        for k in SHAPES:
            t=np.concatenate(S[k])
            if np.abs(t-V).max()>1e-5: kb=ob.shape_key_add(name=k); kb.data.foreach_set('co',t.astype(np.float32).ravel()); kb.value=0
print('TRIS',{k:sum(len(p.vertices)-2 for p in o.data.polygons) for k,o in objs.items()})
# ---------------------------------------------------------------- posing: every bone gets a rotation measured in world axes
RM={n:Matrix(arm.data.bones[n].matrix_local.to_3x3()) for n in BL}; HD={n:Vector(BN[n][0]) for n in BL}; PA={n:BN[n][2] for n in BL}; pb=arm.pose.bones
for b in pb: b.rotation_mode='QUATERNION'
def E(x=0,y=0,z=0): return Matrix.Rotation(math.radians(z),3,'Z')@Matrix.Rotation(math.radians(y),3,'Y')@Matrix.Rotation(math.radians(x),3,'X')
def frame(d,back): X=Vector(d).normalized(); Z=Vector(back); Z=(Z-X*Z.dot(X)).normalized(); return Matrix((X,Z.cross(X),Z)).transposed()
REST={}
for s,S_ in ((1,'.L'),(-1,'.R')): a=math.radians(32); REST[S_]=frame((s*math.cos(a),0,-math.sin(a)),(s*math.sin(a),0,math.cos(a)))
class Pose:
    def __init__(s): s.D={}; s.loc=Vector((0,0,0)); s.scale={}
    def d(s,n): return s.D[n] if n in s.D else (s.d(PA[n]) if PA[n] else Matrix.Identity(3))
    def pos(s,n):
        p=PA[n]; q=HD[n].copy() if p is None else s.pos(p)+s.d(p)@(HD[n]-HD[p]); return q+(s.loc if n=='pelvis' else Vector())
    def turn(s,n,x=0,y=0,z=0): s.D[n]=(s.d(PA[n]) if PA[n] else Matrix.Identity(3))@E(x,y,z)
    def limb(s,a,b,c,target,pole):
        """two-bone reach: returns directions of both bones"""
        A=s.pos(a); l1=(HD[b]-HD[a]).length; l2=(HD[c]-HD[b]).length; v=Vector(target)-A; d=max(abs(l1-l2)+.002,min(v.length,l1+l2-.002)); v.normalize(); n=Vector(pole); n=(n-v*n.dot(v)).normalized(); k=(l1*l1+d*d-l2*l2)/(2*l1*d); e=v*(k*l1)+n*(math.sqrt(max(0,1-k*k))*l1); return e.normalized(),(v*d-e).normalized()
    def arm(s,S_,up=None,low=None,finger=None,back=None,wrist=None,pole=None,shrug=0,curl=(16,20),thumb=(0,0),twist=.65,spread=0):
        sg=1 if S_=='.L' else -1; s.turn('shoulder'+S_,y=-sg*shrug)
        if wrist is not None: up,low=s.limb('upperarm'+S_,'lowerarm'+S_,'hand'+S_,wrist,pole)
        up,low=Vector(up).normalized(),Vector(low).normalized(); C=s.d('shoulder'+S_); r=C@(REST[S_].col[0]); s.D['upperarm'+S_]=r.rotation_difference(up).to_matrix()@C; U=s.D['upperarm'+S_]; bk=Vector(back).normalized()
        nat=(up.rotation_difference(low).to_matrix()@U)@REST[S_].col[2]; m=nat*(1-twist)+bk*twist; s.D['lowerarm'+S_]=frame(low,m)@REST[S_].transposed(); s.D['hand'+S_]=frame(finger if finger is not None else low,bk)@REST[S_].transposed(); Hn=s.D['hand'+S_]; Y,Z=REST[S_].col[1],REST[S_].col[2]; ax=lambda v,g:Matrix.Rotation(math.radians(g),3,Vector(v))
        for i,f in enumerate(('index','middle','ring','pinky')):
            c0=curl[0]*(1+.08*i) if curl[0]<60 else curl[0]; s.D[f+'1'+S_]=Hn@ax(Z,sg*spread*(i-1.5))@ax(Y,c0); s.D[f+'2'+S_]=s.D[f+'1'+S_]@ax(Y,curl[1])
        s.D['thumb1'+S_]=Hn@ax(Z,-sg*thumb[0]); s.D['thumb2'+S_]=s.D['thumb1'+S_]@ax(Z,-sg*thumb[1])
    def legs(s,lift=(0,0),out=0,toe=(0,0)):
        for i,S_ in enumerate(('.L','.R')):
            sg=1-2*i; an=HD['foot'+S_]+Vector((sg*out,0,lift[i])); u,l=s.limb('upperleg'+S_,'lowerleg'+S_,'foot'+S_,an,(sg*.25,-1,0))
            for n,v,c in (('upperleg',u,'lowerleg'),('lowerleg',l,'foot')): r=(HD[c+S_]-HD[n+S_]).normalized(); P=s.d(PA[n+S_]) if n=='upperleg' else Matrix.Identity(3); s.D[n+S_]=(P@r).rotation_difference(v).to_matrix()@P if n=='upperleg' else r.rotation_difference(v).to_matrix()
            s.D['foot'+S_]=E(x=toe[i])
    def apply(s,f):
        for n in BL:
            b=pb[n]; par=s.d(PA[n]) if PA[n] else Matrix.Identity(3); own=s.d(n); b.rotation_quaternion=(RM[n].inverted()@par.inverted()@own@RM[n]).to_quaternion(); b.location=RM[n].inverted()@s.loc if n=='pelvis' else (0,0,0); k=s.scale.get(n,1); b.scale=(k,k,k)
            b.keyframe_insert('rotation_quaternion',frame=f)
            if n=='pelvis': b.keyframe_insert('location',frame=f)
            if n in('chest','neck'): b.keyframe_insert('scale',frame=f)
def clip(name,frames,fn,step=2):
    act=bpy.data.actions.new(name); act.use_fake_user=True
    if arm.animation_data is None: arm.animation_data_create()
    arm.animation_data.action=act; prev={}
    for f in range(0,frames+1,step):
        p=Pose(); fn(p,2*math.pi*f/frames); p.apply(f)
    act.use_frame_range=True; act.frame_start=0; act.frame_end=frames
S,C=math.sin,math.cos
def breathe(p,t,a=1): k=1+.014*a*S(t); p.scale['chest']=k; p.scale['neck']=1/k
def hang(p,S_,t=0,fwd=0,out=0):
    s=1 if S_=='.L' else -1; p.arm(S_,up=(s*(.50+out+.012*S(t)),.03-fwd,-.87),low=(s*(.22+.02*S(t)),-.24-fwd*1.6,-.94),finger=(s*.10,-.22-fwd,-.96),back=(s*.93,-.36,.05),curl=(20,26),thumb=(-6,-8))
def idle(p,t):
    p.loc=Vector((.010*S(t),0,-.004+.003*S(2*t))); p.turn('pelvis',y=.9*S(t)); p.turn('spine',y=-1.2*S(t),x=.6*S(2*t)); p.turn('chest',x=-1.6*S(2*t),y=-.6*S(t)); p.turn('neck',x=1.0*S(2*t)); p.turn('head',y=1.2*S(t),z=1.5*S(t)); breathe(p,2*t); hang(p,'.L',2*t); hang(p,'.R',2*t+.4); p.legs()
def wave(p,t):
    k=S(3*t); p.loc=Vector((.022,0,-.006+.004*S(3*t))); p.turn('pelvis',y=1.5); p.turn('spine',y=3+.8*S(t)); p.turn('chest',y=3,x=-1.5,z=4+1.5*k); p.turn('neck',y=2); p.turn('head',y=4+1.5*S(3*t+.6),x=-1); breathe(p,2*t)
    p.arm('.R',up=(-.86,-.16,.40+.03*k),low=(-.34+.36*k,-.20,.92),finger=(-.34+.60*S(3*t-.55),-.16,.92),back=(.05,1,.12),shrug=13,curl=(3,5),thumb=(8,8),twist=.8,spread=7); hang(p,'.L',2*t,out=.10); p.legs()
def wavebig(p,t):
    k=S(3*t); b=abs(S(1.5*t)); p.loc=Vector((.030*S(1.5*t+.3)*0+.02,0,-.030+.050*b)); p.turn('pelvis',y=2.5); p.turn('spine',y=4+2*k); p.turn('chest',y=4+2*k,x=-4,z=5*k); p.turn('head',y=5+3*S(3*t+.6),x=-4)
    p.arm('.R',up=(-.74+.05*k,-.16,.62),low=(-.22+.60*k,-.18,.90),finger=(-.22+.92*S(3*t-.5),-.14,.90),back=(.05,1,.12),shrug=20,curl=(0,2),thumb=(10,10),twist=.8,spread=8); p.arm('.L',up=(.80,-.10,-.55+.12*b),low=(.72,-.50,.10+.25*b),finger=(.70,-.45,.35),back=(.25,.40,.9),curl=(8,10),spread=4); h=max(0,b-.72)*.10; p.legs((h,h),0,(18*b*0+16*max(0,b-.6),16*max(0,b-.6)))
def clap(p,t):
    o=.5+.5*C(2*t); o=o**1.3; b=1-o; p.loc=Vector((0,0,-.022+.022*o)); p.turn('spine',x=1.5*b,y=2*S(t)); p.turn('chest',x=-3+3*b,y=1.5*S(t)); p.turn('head',x=-3+4*b,y=4*S(t))
    for s,S_ in ((1,'.L'),(-1,'.R')): p.arm(S_,wrist=(s*(.060+.185*o),-.385+.03*o,.915+(.012 if s>0 else -.012)+.035*o),pole=(s*.95,.15,-.45),finger=(-s*(.10-.30*o),-.80,.58),back=(s*1,-.18*o,-.05),shrug=4,curl=(2,4),thumb=(-4,-6),twist=.75)
    p.legs()
def thumbs(p,t):
    k=S(2*t); j=S(4*t)*max(0,C(t))**2; p.loc=Vector((.030,0,-.006+.005*S(2*t))); p.turn('pelvis',y=2.5); p.turn('spine',y=4+.8*S(t)); p.turn('chest',y=5,x=-2,z=2+1.5*k); p.turn('neck',y=2); p.turn('head',y=6+2*S(2*t+.6),x=-3); breathe(p,2*t)
    p.arm('.R',up=(-.80,-.14,.52),low=(-.36+.26*k,-.18,.92),finger=(-.36+.46*S(2*t-.5),-.14,.92),back=(.05,1,.12),shrug=16,curl=(2,4),thumb=(8,8),twist=.8,spread=8)
    p.arm('.L',wrist=(.425,-.330-.012*j,.985+.016*j),pole=(.9,.35,-.6),finger=(-.72,-.64,.20),back=(.64,-.72,.05),shrug=5,curl=(82,104),thumb=(38,34),twist=.6); p.legs()
def celebrate(p,t):
    u=t/(2*math.pi); 
    if u<.22: q=S(math.pi*u/.22); z=-.085*q; air=0
    elif u<.72: q=(u-.22)/.50; air=4*q*(1-q); z=.20*air
    else: q=(u-.72)/.28; z=-.075*S(math.pi*q); air=0
    up=max(0,min(1,(u-.10)/.18)) if u<.6 else max(0,1-(u-.68)/.30) if u>.68 else 1; up=up*up*(3-2*up); p.loc=Vector((0,0,z)); cr=max(0,-z)*140; p.turn('pelvis',x=cr*.5); p.turn('spine',x=cr*.5-3*air); p.turn('chest',x=cr*.4-7*air-2); p.turn('head',x=-cr*.8-5*air,y=3*S(t))
    for s,S_ in ((1,'.L'),(-1,'.R')): p.arm(S_,up=(s*(.80-.18*up),-.20,-.42+1.22*up),low=(s*(.46-.24*up),-.42+.22*up,.55+.42*up),finger=(s*(.40-.18*up),-.30+.14*up,.80),back=(s*.10,1,.15),shrug=4+20*up,curl=(4,6),thumb=(8,8),twist=.8,spread=7)
    l=max(0,z)-.015*0; k=.06*air; p.legs((l+k,l+k*.6),.0,(22*air,16*air))
clip('Idle',120,idle,3); clip('Wave',60,wave); clip('WaveBig',40,wavebig); clip('Clap',24,clap,1); clip('ThumbsUp',60,thumbs); clip('Celebrate',30,celebrate,1)
arm.animation_data.action=bpy.data.actions['Idle']; sc.frame_set(0)
bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); [o.select_set(True) for o in objs.values()]; bpy.context.view_layer.objects.active=arm; os.makedirs(os.path.dirname(FBX),exist_ok=True)
bpy.ops.export_scene.fbx(filepath=FBX,use_selection=True,object_types={'ARMATURE','MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',bake_space_transform=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=0.0,armature_nodetype='NULL')
bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H,'Salem.blend')); print('SAVED',os.path.getsize(FBX)//1024,'KB fbx')

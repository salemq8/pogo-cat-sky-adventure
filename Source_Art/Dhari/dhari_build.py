"""Dhari, step 7: final meshes, skeleton, expressions and animation clips -> Dhari.blend + Dhari.fbx"""
import bpy, numpy as np, os, json, math, sys
from mathutils import Vector, Matrix, Quaternion
H=os.path.dirname(os.path.abspath(__file__)); B=lambda n:os.path.join(H,'build',n); FBX=sys.argv[sys.argv.index('--')+1]
D=np.load(B('model.npz')); UV=np.load(B('uv.npz')); names=json.loads(str(D['names'])); BN=json.loads(str(D['bones'])); BL=list(BN); SHAPES=('Blink','Happy','Smile','Open','BrowUp','Wide')
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=30
# ---------------------------------------------------------------- skeleton
ad=bpy.data.armatures.new('DhariRig'); arm=bpy.data.objects.new('DhariRig',ad); sc.collection.objects.link(arm); bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
for n,(a,b,p) in BN.items():
    e=ad.edit_bones.new(n); e.head=a; e.tail=b; e.use_connect=False
    if p: e.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
# ---------------------------------------------------------------- meshes
def mat(n,img,rough):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(H,'textures',img)); b=nt.nodes['Principled BSDF']; nt.links.new(t.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; return m
MB,ME=mat('Dhari_Skin_Cloth','Dhari_Color.png',.72),mat('Dhari_Eyes','Dhari_Eyes.png',.18); MU=(.004,.924,.300,.996); objs={}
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
            elif n[:4] in('brow','must'): u=u*0+[.39,.96]
            else: u=(u-.5)*[.34,.70]+[.25 if n=='eyeL' else .75,.5]
            L.append(np.array([u[x] for f in fs for x in f]))
        V.append(v); Wt.append(D[f'{i}_w']); Q+=[[x+o for x in f] for f in fs]
        for k in SHAPES: S[k].append(D[f'{i}_s_{k}'] if f'{i}_s_{k}' in D else v)
        o+=len(v)
    V=np.concatenate(V); Wt=np.concatenate(Wt); L=np.concatenate(L); me=bpy.data.meshes.new('Dhari_'+grp); me.from_pydata(V.tolist(),[],Q); me.polygons.foreach_set('use_smooth',[True]*len(Q)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',L.astype(np.float32).ravel()); ob=bpy.data.objects.new('Dhari_'+grp,me); sc.collection.objects.link(ob); me.materials.append(ME if grp=='Eyes' else MB); objs[grp]=ob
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
    def __init__(s): s.D={}; s.loc=Vector((0,0,0)); s.scale={}; s.k={}
    def d(s,n): return s.D[n] if n in s.D else (s.d(PA[n]) if PA[n] else Matrix.Identity(3))
    def pos(s,n):
        p=PA[n]; q=HD[n].copy() if p is None else s.pos(p)+s.d(p)@(HD[n]-HD[p]); return q+(s.loc if n=='pelvis' else Vector())
    def turn(s,n,x=0,y=0,z=0): s.D[n]=(s.d(PA[n]) if PA[n] else Matrix.Identity(3))@E(x,y,z)
    def limb(s,a,b,c,target,pole):
        """two-bone reach: returns directions of both bones"""
        A=s.pos(a); l1=(HD[b]-HD[a]).length; l2=(HD[c]-HD[b]).length; kk=s.k.get(a,1); l1*=kk; l2*=kk; v=Vector(target)-A; d=max(abs(l1-l2)+.002,min(v.length,l1+l2-.002)); v.normalize(); n=Vector(pole); n=(n-v*n.dot(v)).normalized(); k=(l1*l1+d*d-l2*l2)/(2*l1*d); e=v*(k*l1)+n*(math.sqrt(max(0,1-k*k))*l1); return e.normalized(),(v*d-e).normalized()
    def arm(s,S_,up=None,low=None,finger=None,back=None,wrist=None,pole=None,shrug=0,fwd=0,tuck=0,size=1,curl=(16,20),thumb=(0,0),twist=.65,spread=0):
        sg=1 if S_=='.L' else -1; s.k['upperarm'+S_]=s.scale['upperarm'+S_]=size; s.turn('shoulder'+S_,y=-sg*shrug,z=-sg*fwd)
        if wrist is not None: up,low=s.limb('upperarm'+S_,'lowerarm'+S_,'hand'+S_,wrist,pole)
        up,low=Vector(up).normalized(),Vector(low).normalized(); C=s.d('shoulder'+S_); r=C@(REST[S_].col[0]); s.D['upperarm'+S_]=r.rotation_difference(up).to_matrix()@C; U=s.D['upperarm'+S_]; bk=Vector(back).normalized()
        nat=(up.rotation_difference(low).to_matrix()@U)@REST[S_].col[2]; m=nat*(1-twist)+bk*twist; s.D['lowerarm'+S_]=frame(low,m)@REST[S_].transposed(); s.D['hand'+S_]=frame(finger if finger is not None else low,bk)@REST[S_].transposed(); Hn=s.D['hand'+S_]; Y,Z=REST[S_].col[1],REST[S_].col[2]; ax=lambda v,g:Matrix.Rotation(math.radians(g),3,Vector(v))
        for i,f in enumerate(('index','middle','ring','pinky')):
            c0=curl[0]*(1+.08*i) if curl[0]<60 else curl[0]; s.D[f+'1'+S_]=Hn@ax(Z,sg*spread*(i-1.5))@ax(Y,c0); s.D[f+'2'+S_]=s.D[f+'1'+S_]@ax(Y,curl[1])
        s.D['thumb1'+S_]=Hn@ax(REST[S_].col[0],-sg*tuck)@ax(Z,-sg*thumb[0]); s.D['thumb2'+S_]=s.D['thumb1'+S_]@ax(Z,-sg*thumb[1])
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
            if n in('chest','neck') or n[:8]=='upperarm': b.keyframe_insert('scale',frame=f)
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
    s=1 if S_=='.L' else -1; p.arm(S_,up=(s*(.52+out+.012*S(t)),.03-fwd,-.85),low=(s*(.20+.02*S(t)),-.22-fwd*1.6,-.95),finger=(s*.02,-.20-fwd,-.97),back=(s*.93,-.36,.0),curl=(40,50),thumb=(4,10))
def idle(p,t):
    p.loc=Vector((.010*S(t),0,-.004+.003*S(2*t))); p.turn('pelvis',y=.9*S(t)); p.turn('spine',y=-1.2*S(t),x=.6*S(2*t)); p.turn('chest',x=-1.6*S(2*t),y=-.6*S(t)); p.turn('neck',x=1.0*S(2*t)); p.turn('head',y=1.2*S(t),z=1.5*S(t)); breathe(p,2*t); hang(p,'.L',2*t); hang(p,'.R',2*t+.4); p.legs()
ease=lambda x:(lambda c:c*c*(3-2*c))(max(0,min(1,x)))
mixv=lambda a,b,k:tuple(x+(y-x)*k for x,y in zip(a,b))
# ---- targets of one arm: wrist, elbow pole, finger direction, back of the hand, finger curl, thumb, shrug, shoulder forward
FOLD={'.R':dict(wrist=(-.095,-.338,.915),pole=(-.95,.05,-.40),finger=(.97,-.04,.05),back=(-.06,-.97,.14),curl=(16,22),thumb=(-26,-22),shrug=2,fwd=22,tuck=0,size=1.16),      # lies underneath
      '.L':dict(wrist=(.098,-.398,.985),pole=(.95,.05,-.40),finger=(-.94,.22,-.20),back=(-.10,-.95,.24),curl=(30,44),thumb=(-30,-26),shrug=4,fwd=28,tuck=0,size=1.16)}            # lies on top, his hand wraps the other arm
def fists(S_,out=0,up=0): s=1 if S_=='.L' else -1; return dict(wrist=(s*(.515+out),-.070,1.500+up),pole=(s*1,-.10,-.75),finger=(s*.05,-.12,1),back=(s*.20,.97,.10),curl=(86,106),thumb=(38,46),shrug=16,fwd=4,tuck=58,size=1.08)
def claps(S_,o): s=1 if S_=='.L' else -1; return dict(wrist=(s*(.058+.105*o),-.400,1.020-.012*o),pole=(s*.95,.15,-.75),finger=(-s*(.04-.10*o),-.52,.86),back=(s*1,-.10*o,.02),curl=(8,10),thumb=(12,6),shrug=4,fwd=26,tuck=0,size=1.08)
def spring(S_): s=1 if S_=='.L' else -1; return dict(wrist=(s*.455,-.265,1.140),pole=(s*.7,.4,-.8),finger=(s*.25,-.45,.86),back=(-s*.15,.88,.42),curl=(6,8),thumb=(-14,-6),shrug=12,fwd=8,tuck=0,size=1.05)
def palm(x=0,z=0): return dict(wrist=(-.168+x,-.402,1.405+z),pole=(-.85,-.10,-.75),finger=(.90,-.06,.40),back=(-.10,-.95,.28),curl=(10,14),thumb=(10,0),shrug=16,fwd=26,tuck=0,size=1.16)
def put(p,S_,a,b=None,k=0):
    """arm pose a, or a blend towards pose b"""
    if b is not None:
        a={n:(mixv(a[n],b[n],k) if isinstance(a[n],tuple) else a[n]+(b[n]-a[n])*k) for n in a}
    p.arm(S_,twist=.62,**a)
def lift(a,z=0,y=0): a=dict(a); w=a['wrist']; a['wrist']=(w[0],w[1]+y,w[2]+z); return a
def proud(p,t,lean=1,nod=0):
    """his signature: arms crossed, chest out, head a little tilted"""
    b=S(2*t); p.loc=Vector((-.014*lean+.005*S(t),.004,-.005+.003*b)); p.turn('pelvis',y=-2.2*lean+.5*S(t),x=-1); p.turn('spine',y=1.6*lean-.6*S(t),x=-2+.5*b); p.turn('chest',x=-3.0-1.3*b,y=1.2*lean); p.turn('neck',x=1.0*b+2+.35*nod,y=2*lean); p.turn('head',y=5.0*lean+.8*S(t),x=-2+nod,z=1.2*S(t)); breathe(p,2*t,.8)
    z=.0035*b; put(p,'.R',lift(FOLD['.R'],z,-.002*b)); put(p,'.L',lift(FOLD['.L'],z*1.15,-.002*b))
def idle(p,t): proud(p,t); p.legs()
def tap(p,t):
    """impatient but friendly: the toes of one foot beat time"""
    k=max(0,S(4*t))**.7; proud(p,t,-1,1.5*k); p.legs(toe=(0,-17*k))
def nod(p,t):
    """small encouraging nod, arms stay crossed (one shot)"""
    u=t/(2*math.pi); n=13*S(math.pi*min(1,u/.42))**2+8*S(math.pi*max(0,min(1,(u-.46)/.40)))**2; proud(p,t*0,1,n-2.5*S(math.pi*u)); p.turn('chest',x=-3.0+.10*n,y=1.2); put(p,'.R',FOLD['.R']); put(p,'.L',FOLD['.L']); p.legs()
def cheer(p,t):
    """one shot: ducks, throws both fists up with a hop, pumps them once more"""
    u=t/(2*math.pi); dip=S(math.pi*min(1,u/.24)) if u<.24 else 0; q=(u-.20)/.30; air=4*q*(1-q) if 0<q<1 else 0; land=S(math.pi*(u-.50)/.18) if .50<u<.68 else 0; pump=S(math.pi*(u-.64)/.30) if .64<u<.94 else 0; up=ease((u-.07)/.20)
    p.loc=Vector((0,-.004,-.070*dip+.165*air-.055*land+.022*pump)); cr=70*(dip*.070+land*.055); p.turn('pelvis',x=cr*.9); p.turn('spine',x=cr*.8-4*up*(1-dip)); p.turn('chest',x=cr*.6-6*up-2*pump); p.turn('neck',x=-2*up); p.turn('head',x=-cr*1.2-7*up-3*pump,y=4*S(2*t)*up)
    for S_ in ('.R','.L'):
        g=fists(S_,-.02*land,.045*(air+pump)-.055*land); m=claps(S_,.9); m['wrist']=(m['wrist'][0]*2.1,-.36,1.10); k=up; put(p,S_,FOLD[S_],m,ease(k*2)) if k<.5 else put(p,S_,m,g,ease(k*2-1))
    l=max(0,.165*air); p.legs((l*.95,l*.70),0,(26*air,20*air))
def clap(p,t):
    o=(1+C(t))/2; p.loc=Vector((0,0,-.010+.006*o)); p.turn('pelvis',x=1); p.turn('spine',x=1.5); p.turn('chest',x=-2+1.5*o); p.turn('neck',x=1); p.turn('head',x=-3+2.5*o,y=3); put(p,'.R',claps('.R',o)); put(p,'.L',claps('.L',o)); p.legs()
def palmed(p,t,k=1,sh=1):
    """hand on the forehead, the other arm stays folded under it"""
    w=S(t)*sh; p.loc=Vector((-.006,-.004,-.016)); p.turn('pelvis',x=1); p.turn('spine',x=4,y=-1.5); p.turn('chest',x=5,y=-2,z=2); p.turn('neck',x=5,z=2*w,y=-2); p.turn('head',x=9,z=5*w,y=-5); put(p,'.R',palm(.010*w,0)); put(p,'.L',lift(FOLD['.L'],-.030,.020)); p.legs()
def oops(p,t):
    """one shot: jumps back with open hands, then the hand lands on the forehead"""
    u=t/(2*math.pi); a=ease(u/.16); b=ease((u-.44)/.34); j=S(math.pi*min(1,u/.26)) if u<.26 else 0; f=a*(1-b); sl=1+.10*S(math.pi*max(0,min(1,(u-.74)/.26)))
    p.loc=Vector((-.006*b,.020*f-.004*b,.030*j-.016*b*sl)); p.turn('pelvis',x=-2*f+1*b); p.turn('spine',x=-5*f+4*b,y=-1.5*b); p.turn('chest',x=-6*f+5*b*sl,y=-2*b,z=2*b); p.turn('neck',x=-3*f+5*b,y=-2*b); p.turn('head',x=-5*f+9*b*sl,y=-5*b)
    if b<=0: put(p,'.R',FOLD['.R'],spring('.R'),a); put(p,'.L',FOLD['.L'],spring('.L'),a)
    else: put(p,'.R',spring('.R'),palm(),b); put(p,'.L',spring('.L'),lift(FOLD['.L'],-.030,.020),b)
    l=max(0,.030*j); p.legs((l,l),0,(8*j,8*j))
clip('Idle',120,idle,3); clip('Tap',60,tap); clip('Nod',34,nod,1); clip('Cheer',42,cheer,1); clip('Clap',12,clap,1); clip('Oops',34,oops,1); clip('Palm',48,palmed)
# ---------------------------------------------------------------- light version for the distance
src=[objs['Body'],objs['Head']]; cp=[]
for o in src:
    c=o.copy(); c.data=o.data.copy(); sc.collection.objects.link(c); c.modifiers.clear()
    if c.data.shape_keys: c.shape_key_clear()
    cp.append(c)
bpy.ops.object.select_all(action='DESELECT'); [c.select_set(True) for c in cp]; bpy.context.view_layer.objects.active=cp[0]; bpy.ops.object.join(); far=cp[0]; far.name='Dhari_Far'; far.data.name='Dhari_Far'; m=far.modifiers.new('d','DECIMATE'); m.ratio=.20; m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='d'); far.parent=arm; md=far.modifiers.new('Armature','ARMATURE'); md.object=arm; objs['Far']=far; print('TRIS far',len(far.data.polygons))
arm.animation_data.action=bpy.data.actions['Idle']; sc.frame_set(0)
bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); [o.select_set(True) for o in objs.values()]; bpy.context.view_layer.objects.active=arm; os.makedirs(os.path.dirname(FBX),exist_ok=True)
bpy.ops.export_scene.fbx(filepath=FBX,use_selection=True,object_types={'ARMATURE','MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',bake_space_transform=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=0.0,armature_nodetype='NULL')
far.hide_set(True); far.hide_render=True; bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H,'Dhari.blend')); print('SAVED',os.path.getsize(FBX)//1024,'KB fbx')

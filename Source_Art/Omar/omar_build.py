"""Omar, step 7: final meshes, skeleton, expressions and animation clips -> Omar.blend + Omar.fbx"""
import bpy, numpy as np, os, json, math, sys
from mathutils import Vector, Matrix, Quaternion
H=os.path.dirname(os.path.abspath(__file__)); B=lambda n:os.path.join(H,'build',n); FBX=sys.argv[sys.argv.index('--')+1]
D=np.load(B('model.npz')); UV=np.load(B('uv.npz')); names=json.loads(str(D['names'])); BN=json.loads(str(D['bones'])); BL=list(BN); SHAPES=('Blink','Happy','Smile','Open','BrowUp')
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=30
# ---------------------------------------------------------------- skeleton
ad=bpy.data.armatures.new('OmarRig'); arm=bpy.data.objects.new('OmarRig',ad); sc.collection.objects.link(arm); bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
for n,(a,b,p) in BN.items():
    e=ad.edit_bones.new(n); e.head=a; e.tail=b; e.use_connect=False
    if p: e.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
# ---------------------------------------------------------------- meshes
def mat(n,img,rough):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(H,'textures',img)); b=nt.nodes['Principled BSDF']; nt.links.new(t.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; return m
MB,ME=mat('Omar_Skin_Cloth','Omar_Color.png',.72),mat('Omar_Eyes','Omar_Eyes.png',.18); MU=(.004,.924,.300,.996); objs={}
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
    V=np.concatenate(V); Wt=np.concatenate(Wt); L=np.concatenate(L); me=bpy.data.meshes.new('Omar_'+grp); me.from_pydata(V.tolist(),[],Q); me.polygons.foreach_set('use_smooth',[True]*len(Q)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',L.astype(np.float32).ravel()); ob=bpy.data.objects.new('Omar_'+grp,me); sc.collection.objects.link(ob); me.materials.append(ME if grp=='Eyes' else MB); objs[grp]=ob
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
# ---------------------------------------------------------------- posing: shared by all three (../Human/pose.py)
sys.path.insert(0,os.path.join(H,'..','Human')); exec(compile(open(os.path.join(H,'..','Human','pose.py'),encoding='utf8').read(),'pose.py','exec'))
def hang(p,S_,t=0,fwd=0,out=0):
    s=1 if S_=='.L' else -1; p.arm(S_,up=(s*(.52+out+.012*S(t)),.03-fwd,-.85),low=(s*(.24+.02*S(t)),-.24-fwd*1.6,-.95),finger=(s*.08,-.28-fwd,-.96),back=(s*.95,-.28,.06),hand='relax',hand2='fist',mix=.30)
def idle(p,t):
    p.loc=Vector((.010*S(t),0,-.004+.003*S(2*t))); p.turn('pelvis',y=.9*S(t)); p.turn('spine',y=-1.2*S(t),x=.6*S(2*t)); p.turn('chest',x=-1.6*S(2*t),y=-.6*S(t)); p.turn('neck',x=1.0*S(2*t)); p.turn('head',y=1.2*S(t),z=1.5*S(t)); breathe(p,2*t); hang(p,'.L',2*t); hang(p,'.R',2*t+.4); p.legs()
def pocket(p,S_,t=0):
    """hand tucked into the pocket under the hem, elbow out: his way of standing"""
    s=1 if S_=='.L' else -1; p.arm(S_,wrist=(s*(.338+.003*S(t)),-.055,.742+.003*S(t)),pole=(s*1,.35,-.10),finger=(-s*.42,-.12,-.90),back=(s*.88,-.22,-.40),hand='flat',hand2='relax',mix=.5,shrug=3)
def thumb(p,S_,x=.262,y=-.350,z=1.030,push=0,tilt=0):
    """the signature: a round fist in front of the shoulder, folded fingers to the viewer, thumb straight up"""
    s=1 if S_=='.L' else -1; p.arm(S_,wrist=(s*x,y-.030*push,z+.018*push),pole=(s*.95,.25,-.85),finger=(-s*(.46+.08*tilt),-.87,.14+.05*push),back=(s*.87,-.48,.03+.08*tilt),hand='thumb',shrug=4+3*push)
def idlepocket(p,t):
    idle(p,t); p.loc=Vector((-.022+.006*S(t),0,-.007+.003*S(2*t))); p.turn('pelvis',y=-3.0+.6*S(t)); p.turn('spine',y=2.2-.8*S(t),x=.6*S(2*t),z=-2); p.turn('chest',x=-1.6*S(2*t),y=2.4,z=-3); p.turn('neck',x=1.0*S(2*t)); p.turn('head',y=-2.5+1.0*S(t),z=1.5*S(t)); breathe(p,2*t); hang(p,'.R',2*t+.4); pocket(p,'.L',2*t); p.legs()
def thumbs(p,t):
    k=max(0,S(2*t))**2; p.loc=Vector((-.024,-.004,-.008+.006*k)); p.turn('pelvis',y=-3.0); p.turn('spine',y=2.5+.6*S(t),z=4); p.turn('chest',y=3.0,x=-2+1.5*k,z=6); p.turn('neck',y=3); p.turn('head',y=8+1.5*S(t),x=1+3*k,z=-3); breathe(p,2*t); thumb(p,'.R',push=k,tilt=.4*S(t)); pocket(p,'.L',2*t); p.legs()
def nod(p,t):
    """encouragement after a fall: leans in, thumb up, two friendly nods"""
    k=max(0,S(2*t))**1.5; p.loc=Vector((-.016,-.020,-.012)); p.turn('pelvis',y=-2,x=2); p.turn('spine',y=2,x=4,z=3); p.turn('chest',y=2,x=3+1.5*k,z=5); p.turn('neck',x=2+3*k,y=2); p.turn('head',y=5,x=-4+11*k,z=-2); breathe(p,2*t); thumb(p,'.R',y=-.365,z=1.020,push=.5+.5*S(2*t-.7)); pocket(p,'.L',2*t); p.legs()
def double(p,t):
    k=max(0,S(2*t))**1.5; b=abs(S(t)); p.loc=Vector((.010*S(t),0,-.016+.016*k)); p.turn('pelvis',y=1.5*S(t)); p.turn('spine',y=2*S(t),x=-1); p.turn('chest',x=-4+3*k,y=1.5*S(t)); p.turn('neck',y=2+1.5*S(t),x=1.5*k); p.turn('head',y=6+3*S(t),x=-3+8*k)
    thumb(p,'.R',x=.240,y=-.352,z=1.015,push=k); thumb(p,'.L',x=.240,y=-.352,z=1.015,push=k); p.legs()
def cheer(p,t):
    """one-shot: dips, springs up with both thumbs, lands in the first frame of Double"""
    u=t/(2*math.pi); dip=S(math.pi*min(1,u/.30)) if u<.30 else 0; q=(u-.30)/.36; air=4*q*(1-q) if 0<q<1 else 0; land=S(math.pi*min(1,(u-.66)/.24)) if u>.66 else 0; up=ease((u-.16)/.26); st_=ease((u-.62)/.30)
    p.loc=Vector((0,0,-.075*dip+.150*air-.050*land-.016*st_)); cr=70*(dip*.075+land*.050); p.turn('pelvis',x=cr*.9); p.turn('spine',x=cr*.9-3*air); p.turn('chest',x=cr*.7-6*air-4*st_); p.turn('neck',y=2*st_); p.turn('head',x=-cr*1.3-5*air-3*st_,y=6*st_)
    rise=up*(1-st_)
    for S_ in ('.R','.L'): thumb(p,S_,x=.262-.022*st_+.030*rise,y=-.290-.062*ease((u-.10)/.3),z=.900+.115*up+.170*rise,push=0,tilt=.6*rise)
    l=max(0,.150*air); p.legs((l*.95,l*.75),0,(24*air,18*air))
clip('Idle',120,idle,3); clip('IdlePocket',120,idlepocket,3); clip('ThumbsUp',60,thumbs); clip('Encourage',60,nod); clip('Double',48,double); clip('Cheer',30,cheer,1)
exec(compile(open(os.path.join(H,'..','Human','drive.py'),encoding='utf8').read(),'drive.py','exec'))
# ---------------------------------------------------------------- light version for Omars far away
src=[objs['Body'],objs['Head']]; cp=[]
for o in src:
    c=o.copy(); c.data=o.data.copy(); sc.collection.objects.link(c); c.modifiers.clear()
    if c.data.shape_keys: c.shape_key_clear()
    cp.append(c)
bpy.ops.object.select_all(action='DESELECT'); [c.select_set(True) for c in cp]; bpy.context.view_layer.objects.active=cp[0]; bpy.ops.object.join(); far=cp[0]; far.name='Omar_Far'; far.data.name='Omar_Far'; keep=far.vertex_groups.new(name='keep'); gi={g.index for g in far.vertex_groups if g.name.startswith(('hand','index','middle','ring','pinky','thumb','wrist','elbow','lowerarm'))}
for v in far.data.vertices: keep.add([v.index],1-min(1,sum(g.weight for g in v.groups if g.group in gi)),'REPLACE')   # hands and forearms keep their shape
m=far.modifiers.new('d','DECIMATE'); m.ratio=.45; m.vertex_group='keep'; m.vertex_group_factor=1; m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='d'); far.vertex_groups.remove(far.vertex_groups['keep']); far.parent=arm; md=far.modifiers.new('Armature','ARMATURE'); md.object=arm; objs['Far']=far; print('TRIS far',len(far.data.polygons))
arm.animation_data.action=bpy.data.actions['Idle']; sc.frame_set(0)
bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); [o.select_set(True) for o in objs.values()]; bpy.context.view_layer.objects.active=arm; os.makedirs(os.path.dirname(FBX),exist_ok=True)
bpy.ops.export_scene.fbx(filepath=FBX,use_selection=True,object_types={'ARMATURE','MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',bake_space_transform=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=0.0,armature_nodetype='NULL')
far.hide_set(True); far.hide_render=True; bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H,'Omar.blend')); print('SAVED',os.path.getsize(FBX)//1024,'KB fbx')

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
# ---------------------------------------------------------------- posing: shared by all three (../Human/pose.py)
sys.path.insert(0,os.path.join(H,'..','Human')); exec(compile(open(os.path.join(H,'..','Human','pose.py'),encoding='utf8').read(),'pose.py','exec'))
def hang(p,S_,t=0,fwd=0,out=0):
    s=1 if S_=='.L' else -1; p.arm(S_,up=(s*(.50+out+.012*S(t)),.03-fwd,-.87),low=(s*(.25+.02*S(t)),-.26-fwd*1.6,-.94),finger=(s*.10,-.30-fwd,-.95),back=(s*.95,-.28,.10),hand='relax')
def idle(p,t):
    p.loc=Vector((.010*S(t),0,-.004+.003*S(2*t))); p.turn('pelvis',y=.9*S(t)); p.turn('spine',y=-1.2*S(t),x=.6*S(2*t)); p.turn('chest',x=-1.6*S(2*t),y=-.6*S(t)); p.turn('neck',x=1.0*S(2*t)); p.turn('head',y=1.2*S(t),z=1.5*S(t)); breathe(p,2*t); hang(p,'.L',2*t); hang(p,'.R',2*t+.4); p.legs()
def wave(p,t):
    k=S(3*t); p.loc=Vector((.022,0,-.006+.004*S(3*t))); p.turn('pelvis',y=1.5); p.turn('spine',y=3+.8*S(t)); p.turn('chest',y=3,x=-1.5,z=4+1.5*k); p.turn('neck',y=2); p.turn('head',y=4+1.5*S(3*t+.6),x=-1); breathe(p,2*t)
    p.arm('.R',up=(-.88,-.20,.26+.03*k),low=(-.36+.30*k,-.24,.90),finger=(-.36+.52*S(3*t-.55),-.18,.92),back=(.05,1,.12),hand='open',shrug=8); hang(p,'.L',2*t,out=.10); p.legs()
def wavebig(p,t):
    k=S(3*t); b=abs(S(1.5*t)); p.loc=Vector((.02,0,-.030+.050*b)); p.turn('pelvis',y=2.5); p.turn('spine',y=4+2*k); p.turn('chest',y=4+2*k,x=-4,z=5*k); p.turn('head',y=5+3*S(3*t+.6),x=-4)
    p.arm('.R',up=(-.80+.05*k,-.18,.50),low=(-.24+.52*k,-.20,.90),finger=(-.24+.80*S(3*t-.5),-.16,.90),back=(.05,1,.12),hand='open',shrug=12); p.arm('.L',up=(.80,-.10,-.55+.12*b),low=(.66,-.62,-.05+.22*b),finger=(.62,-.66,.10+.2*b),back=(.30,.25,.90),hand='open',hand2='relax',mix=.4); h=max(0,b-.72)*.10; p.legs((h,h),0,(16*max(0,b-.6),16*max(0,b-.6)))
def clap(p,t):
    o=.5+.5*C(2*t); o=o**1.3; b=1-o; p.loc=Vector((0,0,-.022+.022*o)); p.turn('spine',x=1.5*b,y=2*S(t)); p.turn('chest',x=-3+3*b,y=1.5*S(t)); p.turn('head',x=-3+4*b,y=4*S(t))
    for s,S_ in ((1,'.L'),(-1,'.R')): p.arm(S_,wrist=(s*(.050+.150*o),-.395+.02*o,.930+(.010 if s>0 else -.010)+.020*o),pole=(s*.80,.10,-.85),finger=(-s*(.10-.18*o),-.70,.70),back=(s*1,-.10*o,-.02),hand='flat',shrug=3)
    p.legs()
def thumbs(p,t):
    k=S(2*t); j=S(4*t)*max(0,C(t))**2; p.loc=Vector((.030,0,-.006+.005*S(2*t))); p.turn('pelvis',y=2.5); p.turn('spine',y=4+.8*S(t)); p.turn('chest',y=5,x=-2,z=2+1.5*k); p.turn('neck',y=2); p.turn('head',y=6+2*S(2*t+.6),x=-3); breathe(p,2*t)
    p.arm('.R',up=(-.84,-.18,.38),low=(-.36+.24*k,-.22,.90),finger=(-.36+.42*S(2*t-.5),-.18,.92),back=(.05,1,.12),hand='open',shrug=10)
    p.arm('.L',wrist=(.405,-.345-.012*j,1.000+.016*j),pole=(.9,.30,-.75),finger=(-.62,-.76,.16),back=(.76,-.64,.02),hand='thumb',shrug=4); p.legs()
def celebrate(p,t):
    u=t/(2*math.pi); 
    if u<.22: q=S(math.pi*u/.22); z=-.085*q; air=0
    elif u<.72: q=(u-.22)/.50; air=4*q*(1-q); z=.20*air
    else: q=(u-.72)/.28; z=-.075*S(math.pi*q); air=0
    up=max(0,min(1,(u-.10)/.18)) if u<.6 else max(0,1-(u-.68)/.30) if u>.68 else 1; up=up*up*(3-2*up); p.loc=Vector((0,0,z)); cr=max(0,-z)*140; p.turn('pelvis',x=cr*.5); p.turn('spine',x=cr*.5-3*air); p.turn('chest',x=cr*.4-7*air-2); p.turn('head',x=-cr*.8-5*air,y=3*S(t))
    for s,S_ in ((1,'.L'),(-1,'.R')): p.arm(S_,up=(s*(.80-.10*up),-.20,-.42+1.02*up),low=(s*(.46-.22*up),-.42+.20*up,.55+.42*up),finger=(s*(.40-.14*up),-.32+.14*up,.80),back=(s*.10,1,.15),hand='relax',hand2='open',mix=up,shrug=4+12*up)
    l=max(0,z); k=.06*air; p.legs((l+k,l+k*.6),.0,(22*air,16*air))
clip('Idle',120,idle,3); clip('Wave',60,wave); clip('WaveBig',40,wavebig); clip('Clap',24,clap,1); clip('ThumbsUp',60,thumbs); clip('Celebrate',30,celebrate,1)
exec(compile(open(os.path.join(H,'..','Human','drive.py'),encoding='utf8').read(),'drive.py','exec'))
arm.animation_data.action=bpy.data.actions['Idle']; sc.frame_set(0)
bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); [o.select_set(True) for o in objs.values()]; bpy.context.view_layer.objects.active=arm; os.makedirs(os.path.dirname(FBX),exist_ok=True)
bpy.ops.export_scene.fbx(filepath=FBX,use_selection=True,object_types={'ARMATURE','MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',bake_space_transform=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=0.0,armature_nodetype='NULL')
bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H,'Salem.blend')); print('SAVED',os.path.getsize(FBX)//1024,'KB fbx')

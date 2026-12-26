"""Dahoom, step 8: final meshes, skeleton, expressions and animation clips -> Dahoom.blend + Dahoom.fbx (path after --)
The poses are worked out by dah_pose.py / dah_clips.py, the same code view.py uses, so the clips are exactly what was compared with the drawings."""
import bpy, numpy as np, os, json, math, sys
from mathutils import Vector, Matrix, Quaternion
H=os.path.dirname(os.path.abspath(__file__)); B=lambda n:os.path.join(H,'build',n); FBX=sys.argv[sys.argv.index('--')+1]; sys.path.insert(0,H); sys.dont_write_bytecode=True
import dah_pose as DP, dah_clips as DC, dah_tiles as TL
D=np.load(B('model.npz')); UV=np.load(B('uv.npz')); names=json.loads(str(D['names'])); BN=json.loads(str(D['bones'])); BL=list(BN); SHAPES=('BlinkL','BlinkR','WinkL','Laugh','Smile','Calm','Open','BrowUp'); MIN=np.load(B('face.npz'))['mouth_in']; DP.setup(BN)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=30
# ---------------------------------------------------------------- skeleton
ad=bpy.data.armatures.new('DahoomRig'); arm=bpy.data.objects.new('DahoomRig',ad); sc.collection.objects.link(arm); bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
for n,(a,b,p) in BN.items():
    e=ad.edit_bones.new(n); e.head=a; e.tail=b; e.use_connect=False
    if p: e.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT'); ad.display_type='STICK'; arm.show_in_front=True
# ---------------------------------------------------------------- meshes
def mat(n,img,rough):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    if img: t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(H,'textures',img))
    else: t=nt.nodes.new('ShaderNodeVertexColor'); t.layer_name='Col'
    nt.links.new(t.outputs['Color'],b.inputs['Base Color']); return m
MB,MH,ME,MC=mat('Dahoom_Body','Dahoom_Body.png',.75),mat('Dahoom_Head','Dahoom_Head.png',.72),mat('Dahoom_Eyes','Dahoom_Eyes.png',.18),mat('Dahoom_Colors',None,.7); objs={}
for grp,ma in (('Body',MB),('Head',MH),('Eyes',ME),('Wreath',MC),('Flower',MC),('Open',MC)):
    V=[];Q=[];L=[];Wt=[];K=[];S={k:[] for k in SHAPES}; o=0
    for i,(g,n,sh) in enumerate(names):
        if g!=grp: continue
        v=D[f'{i}_v']; q=D[f'{i}_q']; fs=[[x for x in f if x>=0] for f in q.tolist()]
        if f'{i}_luv' in UV: L.append(UV[f'{i}_luv'])
        elif f'{i}_uv' in D: u=D[f'{i}_uv'].copy(); u=u*[.5,1]+[0 if n[-1]=='L' else .5,0] if n[:3]=='eye' else TL.atlas_uv(n,u,MIN if n=='mouth' else None); L.append(np.array([u[x] for f in fs for x in f]))
        if f'{i}_c' in D: K.append(np.array([D[f'{i}_c'][x] for f in fs for x in f]))
        if n=='mouth': MO=(o,len(v),q,D[f'{i}_s_Open'])
        V.append(v); Wt.append(D[f'{i}_w']); Q+=[[x+o for x in f] for f in fs]
        for k in SHAPES: S[k].append(D[f'{i}_s_{k}'] if f'{i}_s_{k}' in D else v)
        o+=len(v)
    V=np.concatenate(V); Wt=np.concatenate(Wt); me=bpy.data.meshes.new('Dahoom_'+grp); me.from_pydata(V.tolist(),[],Q); me.polygons.foreach_set('use_smooth',[True]*len(Q)); ob=bpy.data.objects.new('Dahoom_'+grp,me); sc.collection.objects.link(ob); me.materials.append(ma); objs[grp]=ob; assert len(me.polygons)==len(Q),grp
    if L: L=np.concatenate(L); assert len(L)==len(me.loops),(grp,len(L),len(me.loops)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',L.astype(np.float32).ravel())
    if K: K=np.concatenate(K); ca=me.color_attributes.new('Col','BYTE_COLOR','CORNER'); ca.data.foreach_set('color_srgb',np.concatenate([K,np.ones((len(K),1))],1).astype(np.float32).ravel()); me.color_attributes.active_color=ca
    if grp=='Head':                                                         # the dark strip between the teeth is folded to nothing while they are closed, so its direction is taken from the open mouth (otherwise it shines grey)
        nv=np.zeros(len(V)*3,np.float32); me.vertex_normals.foreach_get('vector',nv); nv=nv.reshape(-1,3); o0,m,mq,mv=MO; fn=np.cross(mv[mq[:,2]]-mv[mq[:,0]],mv[mq[:,3]]-mv[mq[:,1]]); on=np.zeros((m,3))
        for c_ in range(4): np.add.at(on,mq[:,c_],fn)
        on/=np.maximum(np.linalg.norm(on,axis=1,keepdims=True),1e-12); print('mouth: strip normals',int(MIN.sum()),'mean',on[MIN].mean(0).round(2),'teeth',nv[o0:o0+m][~MIN].mean(0).round(2)); assert on[MIN][:,1].mean()<-.5; d_=np.stack([2.2*V[o0:o0+m][MIN][:,0],np.full(int(MIN.sum()),-1.),np.full(int(MIN.sum()),.05)],1); nv[o0:o0+m][MIN]=d_/np.linalg.norm(d_,axis=1,keepdims=True); me.normals_split_custom_set_from_vertices(nv.tolist())
    for j in np.flatnonzero(Wt.max(0)>.002):
        vg=ob.vertex_groups.new(name=BL[j]); w=Wt[:,j]
        for x in np.flatnonzero(w>.002): vg.add([int(x)],float(w[x]),'REPLACE')
    ob.parent=arm; md=ob.modifiers.new('Armature','ARMATURE'); md.object=arm
    if grp in('Head','Eyes'):
        ob.shape_key_add(name='Basis')
        for k in SHAPES:
            t=np.concatenate(S[k])
            if np.abs(t-V).max()>1e-5: kb=ob.shape_key_add(name=k); kb.data.foreach_set('co',t.astype(np.float32).ravel()); kb.value=0
print('TRIS',{k:sum(len(p.vertices)-2 for p in o.data.polygons) for k,o in objs.items()})
# ---------------------------------------------------------------- clips
RM={n:np.array(ad.bones[n].matrix_local.to_3x3()) for n in BL}; PA={n:BN[n][2] for n in BL}; pb=arm.pose.bones; ID=np.eye(3); SCALED=('chest','neck','flower')
for b in pb: b.rotation_mode='QUATERNION'
def clip(name,frames,fn,step=2):
    act=bpy.data.actions.new(name); act.use_fake_user=True; last={}; worst={}
    if arm.animation_data is None: arm.animation_data_create()
    arm.animation_data.action=act
    for f in sorted(set(range(0,frames+1,step))|{frames}):
        p=DP.Pose(); fn(p,2*math.pi*f/max(frames,1))
        for S_,(t,b,w) in p.info.items(): o=worst.setdefault(S_,[0,0]); o[0]=max(o[0],abs(t)); o[1]=max(o[1],w)
        for n in BL:
            b=pb[n]; R=RM[n]; par=p.d(PA[n]) if PA[n] else ID; q=Matrix((R.T@par.T@p.d(n)@R).tolist()).to_quaternion()
            if n in last and last[n].dot(q)<0: q=-q
            last[n]=q.copy(); b.rotation_quaternion=q; b.keyframe_insert('rotation_quaternion',frame=f)
            if n=='pelvis': b.location=Vector((R.T@np.asarray(p.loc,float)).tolist()); b.keyframe_insert('location',frame=f)
            if n in SCALED: k=p.scale.get(n,1); b.scale=(k,k,k); b.keyframe_insert('scale',frame=f)
    act.use_frame_range=True; act.frame_start=0; act.frame_end=frames; print('CLIP',name,' '.join(f'{k} twist {v[0]:.0f} bend {v[1]:.0f}' for k,v in worst.items()))
for c in DC.CLIPS: clip(*c)
# ---------------------------------------------------------------- light version for the distance: body, head and wreath in one mesh with three materials
cp=[]
for k,r in (('Body',.40),('Head',.34),('Wreath',.22)):
    o=objs[k]; c=o.copy(); c.data=o.data.copy(); sc.collection.objects.link(c); c.modifiers.clear()
    if c.data.shape_keys: c.shape_key_clear()
    bpy.ops.object.select_all(action='DESELECT'); c.select_set(True); bpy.context.view_layer.objects.active=c; m=c.modifiers.new('d','DECIMATE'); m.ratio=r; m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='d')
    if not c.data.uv_layers: c.data.uv_layers.new(name='UVMap')
    if not c.data.color_attributes: ca=c.data.color_attributes.new('Col','BYTE_COLOR','CORNER'); ca.data.foreach_set('color_srgb',np.ones(len(ca.data)*4,np.float32))
    cp.append(c)
bpy.ops.object.select_all(action='DESELECT'); [c.select_set(True) for c in cp]; bpy.context.view_layer.objects.active=cp[0]; bpy.ops.object.join(); far=cp[0]; far.name='Dahoom_Far'; far.data.name='Dahoom_Far'; far.parent=arm; md=far.modifiers.new('Armature','ARMATURE'); md.object=arm; objs['Far']=far; print('TRIS far',len(far.data.polygons),[m.name for m in far.data.materials])
arm.animation_data.action=bpy.data.actions['Idle']; sc.frame_set(0)
bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); [o.select_set(True) for o in objs.values()]; bpy.context.view_layer.objects.active=arm; os.makedirs(os.path.dirname(FBX),exist_ok=True)
bpy.ops.export_scene.fbx(filepath=FBX,use_selection=True,object_types={'ARMATURE','MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',bake_space_transform=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',colors_type='SRGB',add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=0.0,armature_nodetype='NULL')
# ---------------------------------------------------------------- the editable file: also the T-pose of the rig sheet
clip('TPose',1,lambda p,t:(DP.tpose(p,0),DC.hidden(p)),1); arm.animation_data.action=bpy.data.actions['Idle']; sc.frame_set(0)
for k in ('Far','Open'): objs[k].hide_set(True); objs[k].hide_render=True
bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H,'Dahoom.blend')); print('SAVED',os.path.getsize(FBX)//1024,'KB fbx')

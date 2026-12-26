"""car_blend.py (blender -b -P car_blend.py) : the finished car as separate, editable objects -> Dahoom_Car.blend, and for the game Models/DahoomCar.fbx + Textures/DahoomCar_Paint.png
Metres (1 unit of the drawings = 6.2 mm), nose towards -Y, his left +X, ground at z=0; wheels and calipers have their pivots in the hub."""
import bpy, numpy as np, json, os, shutil, sys
H=os.path.dirname(os.path.abspath(__file__)); K=.0062; U='E:/PogoCat/StreamerParty_Unity_Dahoom/Assets/PogoCat/'; D=np.load(os.path.join(H,'build','model.npz')); meta=json.loads(str(D['meta'])); N=2048
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; tex=os.path.join(H,'DahoomCar_Paint.png'); shutil.copy(os.path.join(H,'build','paint.png'),tex); img=bpy.data.images.load(tex)
def mat(name,rough,image=False,glow=0.,two=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=0; b.inputs['Coat Weight'].default_value=0; b.inputs['Specular IOR Level'].default_value=.3; t=n.new('ShaderNodeTexImage' if image else 'ShaderNodeVertexColor')
    if image: t.image=img
    else: t.layer_name='Col'
    m.node_tree.links.new(t.outputs['Color'],b.inputs['Base Color'])
    if glow: m.node_tree.links.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=glow
    m.use_backface_culling=not two; return m
MT=dict(Paint=mat('Car_Paint',.75,True),Glass=mat('Car_Glass',.12,True),Trim=mat('Car_Trim',.7),Light=mat('Car_Light',.35,glow=1.),Dark=mat('Car_Dark',.95,two=True)); root=bpy.data.objects.new('Dahoom_Car',None); sc.collection.objects.link(root); obs=[]
for i,(name,m) in enumerate(meta):
    v,t,n=D[f'{i}_v'].astype(float),D[f'{i}_t'],D[f'{i}_n'].astype(float); o=np.zeros(3)
    if name[:6]=='Wheel_' or name[:8]=='Caliper_': o=np.array([151. if name[-1]=='L' else -151.,-221. if name[-2]=='F' else 221.,67.])
    a=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1); t=t[a>1e-7]; us=np.unique(t); r=np.full(len(v),-1); r[us]=np.arange(len(us)); v,n,t=(v[us]-o)*K,n[us],r[t]; me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],t.tolist()); L=t.ravel()
    if f'{i}_uv' in D.files: uv=D[f'{i}_uv'][us]/N; uv=np.stack([uv[:,0],1-uv[:,1]],1); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',uv[L].astype(np.float32).ravel()); c=np.ones((len(us),3))
    else: u=me.uv_layers.new(name='UVMap'); c=D[f'{i}_c'][us].astype(float)
    if f'{i}_u2' in D.files: u2=me.uv_layers.new(name='Pane'); u2.data.foreach_set('uv',D[f'{i}_u2'][us][L].astype(np.float32).ravel()); me.uv_layers.active_index=0
    ca=me.color_attributes.new('Col','BYTE_COLOR','CORNER'); ca.data.foreach_set('color_srgb',np.concatenate([np.clip(c[L],0,1),np.ones((len(L),1))],1).astype(np.float32).ravel()); me.color_attributes.active_color=ca; me.materials.append(MT[m]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); n=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
    assert len(me.polygons)==len(t),name; me.normals_split_custom_set(n[L].tolist()); me.update(); ob=bpy.data.objects.new(name,me); ob.location=(o*K).tolist(); ob.parent=root; sc.collection.objects.link(ob); obs.append(ob)
# light version for the distance: everything in one piece, a fifth of the triangles. Shared corners are welded first (no cracks), border lines stay, normals come from the full model
import bmesh; from mathutils import kdtree; keep={'Body':.24,'Mirrors':.34,'Glass_Front':1,'Glass_Rear':1,'Glass_Side':1,'Mirror_Glass':1,'Inside':.3,'Lamp_Housing':.24,'Head_Lights':.75,'Tail_Lamp':.35,'Tail_Light':.4,'Grille':1,'Details':.5,'Reflectors':1,'Centre_Details':.9,'Roof_Fin':.2}; lo=[]; W=np.load(os.path.join(H,'build','more.npz'))
def piece(name,v,t,n,uv,c,m,u2=None):
    me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],t.tolist()); L=t.ravel(); u=me.uv_layers.new(name='UVMap'); 
    if uv is not None: u.data.foreach_set('uv',uv[L].astype(np.float32).ravel())
    p2=me.uv_layers.new(name='Pane'); p2.data.foreach_set('uv',(u2[L] if u2 is not None else np.zeros((len(L),2))).astype(np.float32).ravel()); me.uv_layers.active_index=0
    ca=me.color_attributes.new('Col','BYTE_COLOR','CORNER'); ca.data.foreach_set('color_srgb',np.concatenate([np.clip(c[L],0,1),np.ones((len(L),1))],1).astype(np.float32).ravel()); me.color_attributes.active_color=ca; me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); q=bpy.data.objects.new(name,me); sc.collection.objects.link(q); return q
for i,(name,m) in enumerate(meta):
    if name[:6]=='Wheel_': sd=1. if name[-1]=='L' else -1.; w=np.array([sd,1.,1.]); v=W['wheel_far_v']*w+np.array([sd*151.,-221. if name[-2]=='F' else 221.,67.]); t=W['wheel_far_t'][:,::int(sd)]; q=piece('far_'+name,v*K,t,None,None,W['wheel_far_c'],MT['Trim']); q.data.normals_split_custom_set((W['wheel_far_n']*w)[t.ravel()].tolist()); lo.append(q); continue
    k=keep.get(name,.5); v,t,n=D[f'{i}_v'].astype(float)*K,D[f'{i}_t'],D[f'{i}_n'].astype(float); a=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1); t=t[a>1e-12]; uv=None
    if f'{i}_uv' in D.files: uv=D[f'{i}_uv']/N; uv=np.stack([uv[:,0],1-uv[:,1]],1); c=np.ones((len(v),3))
    else: c=D[f'{i}_c'].astype(float)
    q=piece('far_'+name,v,t,n,uv,c,MT[m],D[f'{i}_u2'] if f'{i}_u2' in D.files else None); bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=2e-5); edge=[x.index for x in bm.verts if any(len(e.link_faces)!=2 for e in x.link_edges)]; bm.to_mesh(q.data); bm.free()
    if k<1:
        g=q.vertex_groups.new(name='in'); g.add(range(len(q.data.vertices)),1.,'REPLACE'); g.add(edge,.12,'REPLACE'); d=q.modifiers.new('d','DECIMATE'); d.ratio=k; d.use_collapse_triangulate=True; d.vertex_group='in'; d.vertex_group_factor=1.
        bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get()); old=q.data; q.modifiers.clear(); q.data=me; bpy.data.meshes.remove(old); q.vertex_groups.clear()
    # normals of the full model at the same place, facing the same way
    kd=kdtree.KDTree(len(v)); [kd.insert(p,j) for j,p in enumerate(v.tolist())]; kd.balance(); me=q.data; out=[]; un=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
    for p in me.polygons:
        f=np.array(p.normal)
        for l in p.loop_indices:
            best=None
            for _,j,ds in kd.find_n(me.vertices[me.loops[l].vertex_index].co,6):
                s=float(un[j]@f)-ds*40
                if best is None or s>best[0]: best=(s,j)
            out.append(un[best[1]].tolist() if best[0]>.35 else f.tolist())
    me.normals_split_custom_set(out); print('  far',name,len(t),'->',len(me.polygons)); lo.append(q)
bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in lo]; bpy.context.view_layer.objects.active=lo[0]; bpy.ops.object.join(); far=bpy.context.view_layer.objects.active; far.name='Car_Far'; far.data.name='Car_Far'; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); far.parent=root; order=[m.name for m in far.data.materials]
print('FAR',len(far.data.vertices),len(far.data.polygons),order)
far.hide_render=True; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H,'Dahoom_Car.blend'),compress=True)
if '--noexport' not in sys.argv:
    bpy.ops.object.select_all(action='DESELECT'); root.select_set(True); [o.select_set(True) for o in obs]; far.select_set(True)
    bpy.ops.export_scene.fbx(filepath=U+'Models/DahoomCar.fbx',use_selection=True,object_types={'EMPTY','MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',bake_space_transform=True,use_mesh_modifiers=False,mesh_smooth_type='FACE',colors_type='SRGB',bake_anim=False); shutil.copy(tex,U+'Textures/DahoomCar_Paint.png')
me=sum(len(o.data.vertices) for o in obs); print('CAR objects',len(obs),'vertices',me,'triangles',sum(len(o.data.polygons) for o in obs)); lo_,hi=np.full(3,9.),np.full(3,-9.)
for o in obs: b=np.array([o.matrix_world@__import__('mathutils').Vector(c) for c in o.bound_box]); lo_=np.minimum(lo_,b.min(0)); hi=np.maximum(hi,b.max(0))
print('SIZE',lo_.round(3),hi.round(3))

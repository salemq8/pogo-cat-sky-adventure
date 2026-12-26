"""Dahoom, step 6a: bakes ambient occlusion into both atlases (blender -b --python dah_ao.py -- Body|Head). Wreath, brows and moustache are left out: they are separate and move."""
import bpy, numpy as np, os, sys, json
H=os.path.dirname(os.path.abspath(__file__)); G=sys.argv[sys.argv.index('--')+1]; D=np.load(os.path.join(H,'build','model.npz')); U=np.load(os.path.join(H,'build','uv.npz')); names=json.loads(str(D['names'])); N=2048
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; im=bpy.data.images.new('ao',N,N,float_buffer=False); m=bpy.data.materials.new('m'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; m.node_tree.nodes.active=t; sel=[]
for i,(g,n,_) in enumerate(names):
    if g not in('Body','Head') or n[:4] in('lash','brow') or n in('must','mouth'): continue
    q=D[f'{i}_q']; me=bpy.data.meshes.new(n); me.from_pydata(D[f'{i}_v'].tolist(),[],[[x for x in f if x>=0] for f in q.tolist()]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o)
    if g==G: me.uv_layers.new(name='UVMap'); me.uv_layers[0].data.foreach_set('uv',U[f'{i}_luv'].astype(np.float32).ravel()); me.materials.append(m); sel.append(o)
w=bpy.data.worlds.new('w'); sc.world=w; w.light_settings.distance=.16; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.device='CPU'; sc.render.threads_mode='FIXED'; sc.render.threads=8; sc.render.bake.margin=0; sc.render.bake.use_clear=True
for o in sel: o.select_set(True)
bpy.context.view_layer.objects.active=sel[0]; bpy.ops.object.bake(type='AO'); a=np.empty(N*N*4,np.float32); im.pixels.foreach_get(a); np.save(os.path.join(H,'build',f'ao_{G}.npy'),(a.reshape(N,N,4)[...,0]*255+.5).astype(np.uint8)); print('AO',G,'mean',a.reshape(-1,4)[:,0].mean())

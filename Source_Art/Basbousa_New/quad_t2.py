"""Basbousa (rework), step 2: clean quad topology for each sculpted part (QuadriFlow), one part per process."""
import bpy, numpy as np, os, sys, time
H=os.path.dirname(os.path.abspath(__file__)); n,faces,seed=(sys.argv[sys.argv.index('--')+1:]+['1'])[:3]; D=np.load(os.path.join(H,'build','parts.npz')); t0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new(n); me.from_pydata(D[n+'_v'].tolist(),[],D[n+'_t'].tolist()); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
import bmesh
b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=1e-5)
# keep only the largest closed shell
seen=set(); best=[]
for v in b.verts:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); isl=[v]
    while st:
        for e in st.pop().link_edges:
            for w in e.verts:
                if w.index not in seen: seen.add(w.index); st.append(w); isl.append(w)
    if len(isl)>len(best): best=isl
keep=set(best); bmesh.ops.delete(b,geom=[v for v in b.verts if v not in keep],context='VERTS'); b.to_mesh(me); b.free()
sm=o.modifiers.new('s','SMOOTH'); sm.factor=.5; sm.iterations=1; bpy.ops.object.modifier_apply(modifier='s'); ref=o.copy(); ref.data=o.data.copy(); bpy.context.scene.collection.objects.link(ref)
r=bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=int(faces),use_mesh_symmetry=False,use_preserve_sharp=False,smooth_normals=False,seed=int(seed)); 
if len(o.data.polygons)>int(faces)*3: 
    print('QUADRIFLOW FAILED, decimating',r); m=o.modifiers.new('d','DECIMATE'); m.ratio=int(faces)*2/len(o.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
if n=='head':                                                                                # perfectly mirrored face
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.symmetrize(b,input=b.verts[:]+b.edges[:]+b.faces[:],direction='X',dist=1e-4); b.to_mesh(o.data); b.free()
np.savez(os.path.join(H,'build','t','pre.npz'),v=np.array([x.co for x in o.data.vertices]));m=o.modifiers.new('w','SHRINKWRAP'); m.target=ref; m.wrap_method='NEAREST_SURFACEPOINT'; bpy.ops.object.modifier_apply(modifier='w')
b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.holes_fill(b,edges=[e for e in b.edges if e.is_boundary],sides=12); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4]); b.to_mesh(o.data); b.free()
me=o.data; f=[tuple(p.vertices) for p in me.polygons]; q=np.array([x if len(x)==4 else (*x,-1) for x in f],np.int32); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); np.savez(os.path.join(H,'build','t',f'quad_{n}_s{seed}.npz'),v=v.reshape(-1,3),q=q)
from mathutils.bvhtree import BVHTree
T=BVHTree.FromPolygons([x.co for x in me.vertices],f); e=np.array([T.find_nearest(x.co)[3] for x in list(ref.data.vertices)[::3]]); err=float(np.percentile(e,99.9)*1000); open(os.path.join(H,'build','t',f'quad_{n}_s{seed}.txt'),'w').write(f'{err+e.max()*300:.4f}'); print('QUAD',n,'seed',seed,'off by',round(err,2),'mm, worst',round(float(e.max()*1000),2),len(f),'faces',round(time.time()-t0,1),'s')

"""Dahoom, step 2: clean quad topology for each sculpted part (QuadriFlow), one part per process: -- part faces"""
import bpy, bmesh, numpy as np, os, sys, time
H=os.path.dirname(os.path.abspath(__file__)); n,faces=sys.argv[sys.argv.index('--')+1:][:2]; D=np.load(os.path.join(H,'build','parts.npz')); t0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new(n); me.from_pydata(D[n+'_v'].tolist(),[],D[n+'_t'].tolist()); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=1e-5)
seen=set(); best=[]                                                          # keep only the largest closed shell
for v in b.verts:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); isl=[v]
    while st:
        for e in st.pop().link_edges:
            for w in e.verts:
                if w.index not in seen: seen.add(w.index); st.append(w); isl.append(w)
    if len(isl)>len(best): best=isl
keep=set(best); bmesh.ops.delete(b,geom=[v for v in b.verts if v not in keep],context='VERTS'); b.to_mesh(me); b.free()
sm=o.modifiers.new('s','SMOOTH'); sm.factor=.5; sm.iterations={'shoe':3,'hand':3}.get(n,4); bpy.ops.object.modifier_apply(modifier='s'); ref=o.copy(); ref.data=o.data.copy(); bpy.context.scene.collection.objects.link(ref)
for k in range(6):
    r=bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=int(int(faces)*(1+.06*k)),use_mesh_symmetry=False,use_preserve_sharp=False,smooth_normals=False,seed=1+k)
    if 'FINISHED' in r and len(o.data.polygons)<int(faces)*3: break
    m=o.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=1; bpy.ops.object.modifier_apply(modifier='s')
if len(o.data.polygons)>int(faces)*3: print('QUADRIFLOW FAILED, decimating',r); m=o.modifiers.new('d','DECIMATE'); m.ratio=int(faces)*2/len(o.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
m=o.modifiers.new('w','SHRINKWRAP'); m.target=ref; m.wrap_method='NEAREST_SURFACEPOINT'; bpy.ops.object.modifier_apply(modifier='w')
if n=='head':                                                                # the crown gets four times the faces, so that the locks stay apart
    b=bmesh.new(); b.from_mesh(o.data); inside=lambda c:(c.x**2+((c.y-.070)*.8746-(c.z-1.622)*.4848)**2)**.5<.272 and (c.y-.070)*.4848+(c.z-1.622)*.8746>0
    fs=[f for f in b.faces if inside(f.calc_center_median())]; es=list({e for f in fs for e in f.edges}); k0=len(b.faces); bmesh.ops.subdivide_edges(b,edges=es,cuts=1,use_grid_fill=True); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4]); b.to_mesh(o.data); print('CROWN faces',k0,'->',len(b.faces)); b.free(); bpy.context.view_layer.objects.active=o; m=o.modifiers.new('w','SHRINKWRAP'); m.target=ref; m.wrap_method='NEAREST_SURFACEPOINT'; bpy.ops.object.modifier_apply(modifier='w')
if n in('sweater','trousers'): b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.symmetrize(b,input=b.verts[:]+b.edges[:]+b.faces[:],direction='-X',dist=.0015); b.to_mesh(o.data); b.free()      # both halves alike
b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.holes_fill(b,edges=[e for e in b.edges if e.is_boundary],sides=12); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4]); b.to_mesh(o.data); b.free()
b=bmesh.new(); b.from_mesh(o.data); vol=b.calc_volume(signed=True)          # every part must wind the same way round (outwards), or the game shows it inside out
if vol<0: bmesh.ops.reverse_faces(b,faces=b.faces[:]); b.to_mesh(o.data)
print('VOLUME',n,round(vol,5),'-> turned' if vol<0 else 'ok','open edges',sum(e.is_boundary for e in b.edges)); b.free()
me=o.data; f=[tuple(p.vertices) for p in me.polygons]; q=np.array([x if len(x)==4 else (*x,-1) for x in f],np.int32); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); np.savez(os.path.join(H,'build',f'quad_{n}.npz'),v=v.reshape(-1,3),q=q); print('QUAD',n,len(f),'faces',round(time.time()-t0,1),'s')

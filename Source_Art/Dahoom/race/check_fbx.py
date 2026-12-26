"""reads the exported file again and compares it with race.npz"""
import bpy, sys, os, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); f=sys.argv[sys.argv.index('--')+1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); D=np.load(os.path.join(H,'race.npz'))
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type!='MESH': print(o.name,o.type); continue
    me=o.data; M=np.array(o.matrix_world); v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; n=np.empty(len(me.loops)*3); me.corner_normals.foreach_get('vector',n); n=n.reshape(-1,3)@M[:3,:3].T; k=o.name.replace('Kart_','').replace('_dahoom',''); w=D[k+'_v']; print('%-22s tris %6d (%6d) box %s %s  same box %s  colours %s uv %s mat %s'%(o.name,len(me.polygons),len(D[k+'_t']),v.min(0).round(3),v.max(0).round(3),np.allclose(np.r_[v.min(0),v.max(0)],np.r_[w.min(0),w.max(0)],atol=2e-3),[a.name for a in me.color_attributes],[a.name for a in me.uv_layers],[m.name for m in me.materials]))

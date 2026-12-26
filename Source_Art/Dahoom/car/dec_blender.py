"""blender -b -P dec_blender.py -- in.npz out.npz "name=vertices ..." : fewer triangles, borders kept"""
import bpy, sys, numpy as np
a=sys.argv[sys.argv.index('--')+1:]; d=np.load(a[0]); out={}
for q in a[2].split():
    n,k=q.split('='); v,t=d[n+'_v'],d[n+'_t']; me=bpy.data.meshes.new(n); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(len(t)*3); me.loops.foreach_set('vertex_index',t.ravel()); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,len(t)*3,3)); me.polygons.foreach_set('loop_total',np.full(len(t),3)); me.update(); me.validate(); ob=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(ob)
    e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); u,c=np.unique(e,axis=0,return_counts=True); b=np.unique(u[c==1]); g=ob.vertex_groups.new(name='keep'); g.add([int(i) for i in np.arange(len(v))],1.0,'REPLACE'); g.add([int(i) for i in b],.55,'REPLACE'); m=ob.modifiers.new('d','DECIMATE'); m.ratio=min(1,float(k)/len(v)); 
    dg=bpy.context.evaluated_depsgraph_get(); r=ob.evaluated_get(dg).to_mesh(); r.calc_loop_triangles(); V=np.empty(len(r.vertices)*3,np.float32); r.vertices.foreach_get('co',V); T=np.empty(len(r.loop_triangles)*3,np.int32); r.loop_triangles.foreach_get('vertices',T); out[n+'_v']=V.reshape(-1,3); out[n+'_t']=T.reshape(-1,3); print('DEC',n,len(v),'->',len(r.vertices),'border',len(b))
np.savez(a[1],**out)

"""blender -b -P grab_driver.py : a seated human driver (Dhari at the wheel) as triangles, stand-in until Dahoom has his own pose -> build0/driver_mock.npz (kart space, metres, forward -y)"""
import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load('E:/PogoCat/Tests/dcar/driver.blend') as (s,d): d.objects=list(s.objects)
V=[];T=[];C=[];o=0
for ob in d.objects:
    if ob is None or ob.type!='MESH': continue
    bpy.context.scene.collection.objects.link(ob); me=ob.data; me.calc_loop_triangles(); M=np.array(ob.matrix_world); v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; t=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',t)
    print(ob.name,len(v),len(t)//3,v.min(0).round(3),v.max(0).round(3)); V.append(v); T.append(t.reshape(-1,3)+o); o+=len(v); C.append(np.tile([[.62,.50,.42]],(len(v),1)))
np.savez('E:/PogoCat/Source_Art/Dahoom/race/build0/driver_mock.npz',v=np.concatenate(V),t=np.concatenate(T),c=np.concatenate(C))

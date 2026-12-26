# blender -b Dahoom.blend -P car/him.py : every vertex of Dahoom in every clip (his own coordinates), for the gap to the parked car
import bpy, numpy as np
sc=bpy.context.scene; arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; me=[o for o in bpy.data.objects if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers)]
print('HIM',[o.name for o in me],[a.name+':%d'%a.frame_range[1] for a in bpy.data.actions]); out={}
for a in bpy.data.actions:
    if a.name=='TPose': continue
    arm.animation_data.action=a
    if hasattr(arm.animation_data,'action_slot') and a.slots: arm.animation_data.action_slot=a.slots[0]
    P=[]
    for f in range(0,int(a.frame_range[1])+1,6):
        sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
        for o in me:
            if o.name.endswith('Far'): continue
            e=o.evaluated_get(dg); m=e.to_mesh(); v=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',v); v=v.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3]; P.append(v[::3]); e.to_mesh_clear()
    P=np.concatenate(P); P=P[P[:,2]>.02]; k=np.unique(np.round(P/.012).astype(int),axis=0)*.012; out[a.name]=k; print('CLIP',a.name,len(k),k.min(0).round(2),k.max(0).round(2))
np.savez_compressed('E:/PogoCat/Source_Art/Dahoom/car/build/him.npz',**out)

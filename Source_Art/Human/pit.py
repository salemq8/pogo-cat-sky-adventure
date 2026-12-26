"""Close-up of an armpit: blender -b Omar/Omar.blend --python Human/pit.py -- out.png "Drive:0,Double:12" [clay]"""
import bpy, sys, numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; jobs=[j.split(':') for j in a[1].split(',')]; N=420; sc=bpy.context.scene; arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
sc.render.engine='BLENDER_WORKBENCH'; h=sc.display.shading; h.light='STUDIO'; h.color_type='SINGLE' if 'clay' in a else 'TEXTURE'; h.single_color=(.8,.55,.4); h.show_cavity='clay' in a; sc.render.resolution_x=sc.render.resolution_y=N; sc.render.resolution_percentage=100
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.type='ORTHO'; c.ortho_scale=.42; rows=[]; tmp=out[:-4]+'_c.png'
for clip,f in jobs:
    arm.data.pose_position='POSE'; arm.animation_data.action=bpy.data.actions[clip]; sc.frame_set(int(f)); p=arm.matrix_world@(arm.pose.bones['upperarm.L'].head)+Vector((-.01,0,-.10)); cells=[]
    for d in ((.9,-1,.0),(1,0,0),(.9,1,0),(.5,1,-.1),(.9,-.8,-.9)):
        d=Vector(d).normalized(); co.location=p+d*5; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=tmp; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(tmp,check_existing=False); q=np.empty(N*N*4,np.float32); im.pixels.foreach_get(q); cells.append(q.reshape(N,N,4)[::-1,:,:3]); bpy.data.images.remove(im)
    rows.append(np.concatenate(cells,1))
im=np.concatenate(rows,0); H,W=im.shape[:2]; o=bpy.data.images.new('o',W,H); o.pixels.foreach_set(np.concatenate([im[::-1],np.ones((H,W,1),np.float32)],2).astype(np.float32).ravel()); o.filepath_raw=out; o.file_format='PNG'; o.save(); print('SHEET',out)

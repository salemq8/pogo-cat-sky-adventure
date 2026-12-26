"""Fast pictures of a finished character: blender -b Salem/Salem.blend --python Human/look.py -- out.png "Idle:0,Wave:15" [views] [size] [mode]
views: f q s bq b bq2 q2 (body) | hl hr (hand close-ups, three sides each) | up (upper body from behind)"""
import bpy, sys, math, numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; jobs=[j.split(':') for j in a[1].split(',')]; views=(a[2] if len(a)>2 else 'f,q,s,bq,b,bq2').split(','); N=int(a[3]) if len(a)>3 else 330; sc=bpy.context.scene
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE'); sc.render.engine='BLENDER_WORKBENCH'; h=sc.display.shading; h.light='STUDIO'; h.color_type='TEXTURE' if 'clay' not in a else 'SINGLE'; h.single_color=(.8,.55,.4); h.show_cavity=True; h.cavity_type='BOTH'; h.show_shadows=True; h.shadow_intensity=.35; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=sc.render.resolution_y=N; sc.render.film_transparent=False; sc.world=sc.world or bpy.data.worlds.new('w'); h.background_type='VIEWPORT'; h.background_color=(.35,.45,.56)
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.type='ORTHO'; V={'f':(0,-1,.1),'q':(.8,-1,.12),'s':(1,0,.12),'bq':(.8,1,.15),'b':(0,1,.15),'bq2':(-.8,1,.15),'q2':(-.8,-1,.12),'s2':(-1,0,.12),'t':(0,-.35,1),'bt':(0,1,.75)}
rows=[]; tmp=out[:-4]+'_cell.png'
def shot(t,d,s):
    d=Vector(d).normalized(); co.location=t+d*5; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); c.ortho_scale=s; sc.render.filepath=tmp; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(tmp,check_existing=False); p=np.empty(N*N*4,np.float32); im.pixels.foreach_get(p); bpy.data.images.remove(im); return p.reshape(N,N,4)[::-1,:,:3]
for clip,fr in jobs:
    if clip=='Rest': arm.data.pose_position='REST'
    else: arm.data.pose_position='POSE'; arm.animation_data.action=bpy.data.actions[clip]
    sc.frame_set(int(fr)); cells=[]
    for v in views:
        if v in ('hl','hr'):
            S='.L' if v=='hl' else '.R'; sg=1 if v=='hl' else -1; p=arm.matrix_world@((arm.pose.bones['hand'+S].head+arm.pose.bones['middle1'+S].head*2)/3)
            for d in ((0,-1,.15),(sg*1,-.1,.2),(-sg*.4,1,.3)): cells.append(shot(p,d,.52))
        elif v[:2]=='up': cells.append(shot(Vector((0,0,.98)),V[v[2:]],1.05))
        else: cells.append(shot(Vector((0,0,.93)),V[v],2.05))
    rows.append(np.concatenate(cells,1))
im=np.concatenate(rows,0); hh,ww=im.shape[:2]; o=bpy.data.images.new('o',ww,hh); o.pixels.foreach_set(np.concatenate([im[::-1],np.ones((hh,ww,1),np.float32)],2).astype(np.float32).ravel()); o.filepath_raw=out; o.file_format='PNG'; o.save(); print('SHEET',out,ww,hh)

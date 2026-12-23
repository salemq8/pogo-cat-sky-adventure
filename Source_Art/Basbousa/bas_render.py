"""Preview pictures: blender -b Basbousa.blend --python bas_render.py -- out.png clip frame view [Shape=1,Shape=.5]"""
import bpy, sys, math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out,clip,fr,view=a[:4]; sc=bpy.context.scene; arm=bpy.data.objects['BasbousaRig']; arm.animation_data.action=bpy.data.actions.get(clip)
if clip=='Rest': arm.data.pose_position='REST'
sc.frame_set(int(fr))
for kv in (a[4].split(',') if len(a)>4 else []):
    k,v=kv.split('=')
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.shape_keys and k in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks[k].value=float(v)
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; n=w.node_tree.nodes['Background']; n.inputs[0].default_value=(1,.95,.88,1); n.inputs[1].default_value=.85
l=bpy.data.lights.new('s','SUN'); l.energy=2.0; l.angle=.25; o=bpy.data.objects.new('s',l); o.rotation_euler=(math.radians(48),math.radians(-16),math.radians(-25)); sc.collection.objects.link(o)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.render.threads_mode='FIXED'; sc.render.threads=3; sc.view_settings.view_transform='Standard'
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.type='ORTHO'; V={'f':(0,-1,0),'q':(.75,-1,.05),'q2':(-.75,-1,.05),'s':(1,0,0),'b':(0,1,0),'bq':(-.7,1,.1)}
z=view[0]=='h'; w_=view[0]=='w'; view=view[1:] if z or w_ else view; V['bq']=(-.8,1,.25); V['r']=(-1,0,0); d=Vector(V[view]).normalized(); t=Vector((0,.05,1.40)) if z else Vector((0,.12,.86 if w_ else 1.13)); c.ortho_scale=.80 if z else 2.0 if w_ else 1.30
sc.render.resolution_x=sc.render.resolution_y=560; pogo=w_ or clip in('Ride','Air','Compress','Land','Victory','Mount','Sad') and not z
for n in('Pogo_Tube','Pogo_Leg','Pogo_Spring'): bpy.data.objects[n].hide_render=not pogo
co.location=t+d*6; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=out; bpy.ops.render.render(write_still=True)

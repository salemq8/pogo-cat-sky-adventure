"""Preview pictures: blender -b Dhari.blend --python dhari_render.py -- out.png clip frame view [Shape=1,Shape=.5]"""
import bpy, sys, math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out,clip,fr,view=a[:4]; sc=bpy.context.scene; arm=bpy.data.objects['DhariRig']; arm.animation_data.action=bpy.data.actions.get(clip)
if clip=='Rest': arm.data.pose_position='REST'
sc.frame_set(int(fr))
for kv in (a[4].split(',') if len(a)>4 else []):
    k,v=kv.split('=')
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.shape_keys and k in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks[k].value=float(v)
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; n=w.node_tree.nodes['Background']; n.inputs[0].default_value=(1,.95,.88,1); n.inputs[1].default_value=.80
l=bpy.data.lights.new('s','SUN'); l.energy=2.0; l.angle=.25; o=bpy.data.objects.new('s',l); o.rotation_euler=(math.radians(48),math.radians(-16),math.radians(-25)); sc.collection.objects.link(o)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.render.threads_mode='FIXED'; sc.render.threads=3; sc.view_settings.view_transform='Standard'
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.type='ORTHO'; V={'f':(0,-1,0),'q':(.75,-1,.05),'q2':(-.75,-1,.05),'s':(1,0,0),'b':(0,1,0),'bq':(-.7,1,.1)}
H=view[0]=='w'; view=view[1:] if H else view; z=view[0]=='h'; d=Vector(V[view[1:] if z or view[0] in 'rckpx' else view]).normalized(); t=Vector((0,0,1.47 if z else .95)); c.ortho_scale=.80 if z else 2.15; sc.render.resolution_x=sc.render.resolution_y=640; 
if H: t=Vector((-.42,-.2,1.45)) if 'R' in out else Vector((.30,-.35,1.02)); c.ortho_scale=.62

if a[3][0]=='r': t=Vector((-.30,-.35,1.02)); c.ortho_scale=.62
if a[3][0]=='x': t=Vector((.40,-.1,1.52)); c.ortho_scale=.60
if a[3][0]=='c': t=Vector((0,0,1.02)); c.ortho_scale=.95
if a[3][0]=='k': t=Vector((.05,0,.22)); c.ortho_scale=.75
if a[3][0]=='p': t=Vector((.28,0,.72)); c.ortho_scale=.6
co.location=t+d*6; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=out; bpy.ops.render.render(write_still=True)

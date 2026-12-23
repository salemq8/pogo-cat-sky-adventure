"""Quick clay check: blender -b --python look_raw.py -- view out.png"""
import bpy, numpy as np, os, sys, math
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__)); D=np.load(os.path.join(H,'build','parts.npz')); view,out=sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(c):
    m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.7; return m
for n,c in (('head',(.30,.24,.21)),('body',(.24,.19,.165))):
    me=bpy.data.meshes.new(n); me.from_pydata(D[n+'_v'].tolist(),[],D[n+'_t'].tolist()); me.polygons.foreach_set('use_smooth',[True]*len(D[n+'_t'])); me.materials.append(mat(c)); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o)
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.96,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
l=bpy.data.lights.new('s','SUN'); l.energy=2.6; l.angle=.3; o=bpy.data.objects.new('s',l); o.rotation_euler=(math.radians(50),math.radians(-20),math.radians(-25)); sc.collection.objects.link(o)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=10; sc.cycles.use_denoising=True; sc.render.threads_mode='FIXED'; sc.render.threads=2; sc.view_settings.view_transform='Standard'
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.type='ORTHO'; V={'f':(0,-1,0),'q':(-.75,-1,.05),'s':(1,0,0),'b':(0,1,0),'q2':(.8,-1,.1)}
z=view[0]=='h'; d=Vector(V[view[1:] if z else view]).normalized(); tgt=Vector((0,.12,1.38 if z else 1.12)); cam.ortho_scale=.74 if z else 1.25; sc.render.resolution_x=sc.render.resolution_y=560
co.location=tgt+d*6; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=out; bpy.ops.render.render(write_still=True)

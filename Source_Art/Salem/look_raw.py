"""Quick clay check of the sculpted parts from four sides."""
import bpy, numpy as np, os, sys, math
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__)); D=np.load(os.path.join(H,'build','parts.npz')); view=sys.argv[sys.argv.index('--')+1]; out=sys.argv[sys.argv.index('--')+2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(h):
    m=bpy.data.materials.new(h); m.use_nodes=True; c=[((int(h[i:i+2],16)/255)+.055)/1.055 for i in (0,2,4)]; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*[x**2.4 for x in c],1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.7; return m
def add(n,col,fn=None,flip=False):
    v=D[n+'_v'].copy(); t=D[n+'_t']
    if fn: v=fn(v)
    if flip: v=v*[-1,1,1]; t=t[:,::-1]
    me=bpy.data.meshes.new(n); me.from_pydata(v.tolist(),[],t.tolist()); me.polygons.foreach_set('use_smooth',[True]*len(t)); me.materials.append(mat(col)); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o)
a=math.radians(20); c,s=math.cos(a),math.sin(a)
def arm(v): return np.stack([.248+v[:,0]*c+v[:,2]*s,.005+v[:,1],1.112-v[:,0]*s+v[:,2]*c],1)
add('head','F8A56C'); add('hair','3E2E30'); add('hoodie','83B7C4'); add('trousers','776866')
for f in (0,1): add('hand','F8A56C',arm,f); add('foot','F8A56C',None,f); add('sandal','3F3536',None,f)
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.96,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.75
l=bpy.data.lights.new('s','SUN'); l.energy=2.2; l.angle=.3; o=bpy.data.objects.new('s',l); o.rotation_euler=(math.radians(50),math.radians(-20),math.radians(-25)); sc.collection.objects.link(o)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.render.threads_mode='FIXED'; sc.render.threads=4; sc.view_settings.view_transform='Standard'
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.type='ORTHO'
V={'front':(0,-1,0),'q':(-.75,-1,0),'side':(-1,0,0),'back':(0,1,0),'hf':(0,-1,0),'hq':(-.7,-1,.1),'hs':(-1,0,0),'hb':(.5,1,.3)}
d=Vector(V[view]).normalized(); tgt=Vector((0,0,.9)); cam.ortho_scale=2.0; sc.render.resolution_x,sc.render.resolution_y=600,600
if view[0]=='h': tgt=Vector((0,0,1.47)); cam.ortho_scale=.86
co.location=tgt+d*6; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=out; bpy.ops.render.render(write_still=True)

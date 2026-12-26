"""Preview pictures: blender -b Noni.blend --python noni_render.py -- out_prefix "clip:frame:view[:Shape=1,Shape=.5][:pogo]" ...   (several pictures per Blender)"""
import bpy, sys, math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out,jobs=a[0],a[1:]; sc=bpy.context.scene; arm=bpy.data.objects['NoniRig']
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; n=w.node_tree.nodes['Background']; n.inputs[0].default_value=(1,.95,.90,1); n.inputs[1].default_value=.80
def sun(e,rot,col=(1,1,1),ang=.25): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=ang; l.color=col; o=bpy.data.objects.new('s',l); o.rotation_euler=[math.radians(r) for r in rot]; sc.collection.objects.link(o)
sun(2.3,(48,-16,-25)); sun(.9,(-60,0,20),(.72,.55,1.0)); sun(.9,(70,0,150),(.72,.55,1.0))
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=20; sc.cycles.use_denoising=True; sc.render.threads_mode='FIXED'; sc.render.threads=4; sc.view_settings.view_transform='Standard'
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.type='ORTHO'
V={'f':(0,-1,0),'q':(.75,-1,.05),'q2':(-.75,-1,.05),'s':(1,0,0),'r':(-1,0,0),'b':(0,1,0),'bq':(-.75,1,.1),'bl':(.75,1,.1),'u':(0,-.35,-1),'t':(0,-.05,1),'d':(-.5,-1,.7)}
for i in range(8): g=math.radians(i*45); V[f'{i*45:03d}']=(-math.sin(g),-math.cos(g),0)            # 000 = facing us, 090 = nose to screen right, right side towards us
CAR=[]
def car():
    """her car round her: clips Drive and DriveWin sit in kart space"""
    import os
    with bpy.data.libraries.load('E:/PogoCat/Source_Art/Karts/CarNoni.blend') as (f,t): t.objects=list(f.objects); t.meshes=[]
    def mat(n,c,r,m=0): q=bpy.data.materials.new(n); q.use_nodes=True; b=q.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; return q
    P=mat('cp',(.62,.012,.018),.25); A=mat('ca',(.92,.47,.02),.35); C=mat('cc',(.55,.6,.7),.15,1)
    for o in t.objects:
        if o is None or o.type!='MESH': continue
        inst=[((0,0,0),0)] if 'Wheel' not in o.name else [((s*.570,-.60,.245) if 'WheelF' in o.name else (s*.600,.56,.275),math.pi if s<0 else 0) for s in (1,-1)]
        for l,z in inst:
            q=bpy.data.objects.new('car',o.data.copy()); sc.collection.objects.link(q); q.location=l; q.rotation_euler=(0,0,z); CAR.append(q)
            m=P if 'Paint' in o.name else A if 'Accent' in o.name else C if 'Chrome' in o.name else None
            if m: q.data.materials.clear(); q.data.materials.append(m)
for i,j in enumerate(jobs,1):
    p=j.split(':'); clip,fr,view=p[:3]; ex=p[3:]; arm.data.pose_position='REST' if clip=='Rest' else 'POSE'
    if clip!='Rest': arm.animation_data.action=bpy.data.actions[clip]
    sc.frame_set(int(fr)); shapes=dict(kv.split('=') for e in ex if '=' in e for kv in e.split(','))
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.shape_keys:
            for k in o.data.shape_keys.key_blocks: k.value=float(shapes.get(k.name,0))
    z=view[0]=='h'; w_=view[0]=='w'; c_=view[0]=='c'; view=view[1:] if z or w_ or c_ else view; d=Vector(V[view]).normalized(); off=(arm.pose.bones['head'].head-arm.data.bones['head'].head_local) if z and clip!='Rest' else Vector()
    t=Vector((0,.08,1.35))+off if z else Vector((0,.10,1.04)) if c_ else Vector((0,.10,.78 if w_ else 1.055)); c.ortho_scale=.56 if z else .62 if c_ else 1.70 if w_ else 1.14; sc.render.resolution_x=sc.render.resolution_y=720 if z or c_ else 640
    drv=clip[:5]=='Drive'
    if drv and not CAR: car()
    for q in CAR: q.hide_render=not drv
    if drv: t=Vector((0,.05,.62)) if not z else Vector((0,.10,.96)); c.ortho_scale=1.5 if not z else .60
    pogo=w_ or 'pogo' in ex or clip in('Ride','Air','Compress','Land','Victory','Mount','Sad')
    for n in('Pogo_Tube','Pogo_Leg','Pogo_Spring'): bpy.data.objects[n].hide_render=not pogo
    co.location=t+d*6; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{out}_{i:02d}.png'; bpy.ops.render.render(write_still=True)

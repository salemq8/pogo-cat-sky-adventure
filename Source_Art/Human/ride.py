"""Driver in the car, without Unity: blender -b Salem/Salem.blend --python Human/ride.py -- salem out.png [frame]
Prints how far back (y) and how wide (x) the body is at each height of the kart, then draws driver + car from behind, side and above."""
import bpy, sys, math, numpy as np
from mathutils import Vector, Matrix
a=sys.argv[sys.argv.index('--')+1:]; who,out=a[0],a[1]; N=430; sc=bpy.context.scene; SIZE=.68; SEAT=(0,.145,.445)
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE'); arm.data.pose_position='POSE'; arm.animation_data.action=bpy.data.actions['Drive']; sc.frame_set(int(a[2]) if len(a)>2 else 0); pz=arm.data.bones['pelvis'].head_local.z; py=arm.data.bones['pelvis'].head_local.y
p0=arm.pose.bones['pelvis'].head; M=Matrix.Translation(Vector(SEAT))@Matrix.Scale(SIZE,4)@Matrix.Translation(-p0); print('pelvis',tuple(round(x,3) for x in p0))
dg=bpy.context.evaluated_depsgraph_get(); obs=[]; tors=[]
LIMB=('arm','hand','finger','thumb','index','middle','ring','pinky','wrist','twist','elbow','deltoid','shoulder','leg','foot','toe','knee','head','hair')
for o in [o for o in sc.objects if o.type=='MESH' and not o.hide_render and '_far' not in o.name.lower() and 'lod' not in o.name.lower()]:
    e=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e); me.transform(M@o.matrix_world); q=bpy.data.objects.new('R_'+o.name,me); 
    g=[x.name for x in o.vertex_groups]; v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); lab=[(g[max(x.groups,key=lambda k:k.weight).group] if x.groups else '') for x in o.data.vertices]
    if len(lab)==len(v): tors.append((v,np.array([not any(l in s.lower() for l in LIMB) for s in lab]),np.array([('leg' in s or 'hip' in s or 'knee' in s) for s in lab])))
    obs.append(q)
v=np.concatenate([t[0] for t in tors]); m=np.concatenate([t[1] for t in tors]); lg=np.concatenate([t[2] for t in tors])
print('z     torso back y / half width    legs widest / lowest')
for z in np.arange(.26,1.0,.05):
    s=(abs(v[:,2]-z)<.026); t=v[s&m]; l=v[s&lg]; al=v[s]; print(f'{z:.2f}  back {t[:,1].max() if len(t) else 0:.3f}  half {abs(t[:,0]).max() if len(t) else 0:.3f}  all half {abs(al[:,0]).max() if len(al) else 0:.3f} all back {al[:,1].max() if len(al) else 0:.3f}  legs half {abs(l[:,0]).max() if len(l) else 0:.3f}  torso front {t[:,1].min() if len(t) else 0:.3f}')
for o in list(sc.objects): o.hide_render=True
for q in obs: sc.collection.objects.link(q)
with bpy.data.libraries.load('E:/PogoCat/Source_Art/Karts/Cars.blend') as (s,d): d.objects=[n for n in s.objects if n.endswith('_'+who) and 'Wheel' not in n]
for o in d.objects: sc.collection.objects.link(o); o.hide_render=False
import os
sys.path.insert(0,'E:/PogoCat/Source_Art/Karts'); W=bpy.data.meshes.new('wheel'); vs=[];fs=[]
for i in range(40):
    for j in range(12): A=2*math.pi*i/40;B=2*math.pi*j/12; r=.135+.021*math.cos(B); vs.append((r*math.cos(A),.021*math.sin(B),r*math.sin(A))); fs.append((i*12+j,i*12+(j+1)%12,((i+1)%40)*12+(j+1)%12,((i+1)%40)*12+j))
W.from_pydata(vs,[],fs); wo=bpy.data.objects.new('wheel',W); sc.collection.objects.link(wo); wo.location=(0,-.195,.665); wo.rotation_euler=(math.radians(-28),0,0)
sc.render.engine='BLENDER_WORKBENCH'; h=sc.display.shading; h.light='STUDIO'; h.color_type='OBJECT'; h.show_cavity=True; h.cavity_type='BOTH'
for q in obs: q.color=(.85,.55,.38,1)
for o in d.objects: o.color=(.25,.45,.8,1) if 'Paint' in o.name else (.35,.36,.42,1)
wo.color=(.95,.8,.1,1)
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.type='ORTHO'; sc.render.resolution_x=sc.render.resolution_y=N; sc.render.resolution_percentage=100
rows=[]
for hide in (False,True):
    cells=[]
    for dd,s in (((0,1,.35),1.35),((.8,1,.4),1.35),((1,0,.15),1.35),((-.8,-1,.35),1.35),((0,-1,.3),1.0),((.02,.1,1),1.2)):
        for o in d.objects: o.hide_render=hide and 'Paint' in o.name
        dd=Vector(dd).normalized(); t=Vector((0,.05,.72)); co.location=t+dd*6; co.rotation_euler=(-dd).to_track_quat('-Z','Y').to_euler(); c.ortho_scale=s; f=out[:-4]+'_c.png'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(f,check_existing=False); p=np.empty(N*N*4,np.float32); im.pixels.foreach_get(p); cells.append(p.reshape(N,N,4)[::-1,:,:3]); bpy.data.images.remove(im)
    rows.append(np.concatenate(cells,1))
im=np.concatenate(rows,0); hh,ww=im.shape[:2]; o=bpy.data.images.new('o',ww,hh); o.pixels.foreach_set(np.concatenate([im[::-1],np.ones((hh,ww,1),np.float32)],2).astype(np.float32).ravel()); o.filepath_raw=out; o.file_format='PNG'; o.save(); print('SHEET',out)

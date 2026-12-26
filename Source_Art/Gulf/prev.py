"""blender -b --python prev.py -- <module> <png> <name> [name...] [az=-25] [el=8] [res=520x820]   one picture per model, side by side"""
import sys, os, importlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fkit import *
ARG=sys.argv[sys.argv.index('--')+1:]; reset(); opt=dict(x.split('=') for x in ARG if '=' in x); ARG=[x for x in ARG if '=' not in x]
for m in ARG[0].split(','): importlib.import_module(m)
print('TRIS',tris()); names=ARG[2:] or [n for n in O if not n.endswith(('_Fac','_Win','Top','_Cloth','_Foam','_Fine'))]; w,h=(int(x) for x in opt.get('res','520x820').split('x'))
if ARG[1]!='-':
    co=setup_preview((w*len(names),h),int(opt.get('s','24')),50); bpy.context.scene.render.threads_mode='FIXED'; bpy.context.scene.render.threads=6; az,el=math.radians(float(opt.get('az','-25'))),math.radians(float(opt.get('el','8'))); x=0; big=float(opt.get('zoom','1')); cz=float(opt.get('cz','.5'))
    for n in names:                      # every model scaled to the same picture
        v=ext((n,n+'_Fac',n+'_Win',n+'Top',n+'_Cloth',n+'_Fine')); R=Matrix.Rotation(-az,3,'Z'); q=[R@p for p in v]; x0,x1=min(p.x for p in q),max(p.x for p in q); z0,z1=min(p.z for p in q),max(p.z for p in q); k=min(.94*w/h/(x1-x0),.94/(z1-z0)*math.cos(el)**.5*.97)*big
        for m in (n,n+'_Fac',n+'_Win',n+'Top',n+'_Cloth',n+'_Fine'):
            if m in O and O[m].v: o=O[m].build(m) if isinstance(O[m],F) else O[m].build(m,None,.6); o.scale=(k,)*3; o.rotation_euler=(0,0,-az); o.location=(x+w/h/2-k*(x0+x1)/2,0,-k*(z0+(z1-z0)*cz))
        x+=w/h
    bpy.ops.mesh.primitive_plane_add(size=1); bpy.data.objects.remove(bpy.context.object)
    s=bpy.data.lights.new('s','SUN'); s.energy=3.2; s.angle=.03; s.color=(1,.95,.86); so=bpy.data.objects.new('s',s); so.rotation_euler=(math.radians(52),0,math.radians(-38)); bpy.context.scene.collection.objects.link(so)
    co.data.type='ORTHO'; co.data.ortho_scale=max(x,1) if w*len(names)>h else 1; co.data.clip_end=100; d=20; shoot(co,(x/2,-d*math.cos(el),d*math.sin(el)),(x/2,0,0),ARG[1])

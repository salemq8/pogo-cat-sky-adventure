"""How deep does a hand sit in the head?  blender -b Dhari/Dhari.blend --python Human/touch.py -- Palm 0,12,24 .R"""
import bpy,sys,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:]
if a[0]=='ALL':                                                              # every clip, both hands, worst frame of each
    src=open(__file__,encoding='utf8').read(); import io,contextlib
    for n in sorted({x.name.split('|')[-1] for x in bpy.data.actions}):
        for S_ in ('.R','.L'):
            sys.argv=['x','--',n,'all',S_]; b=io.StringIO()
            with contextlib.redirect_stdout(b): exec(compile(src,'touch','exec'),{'__name__':'t','__file__':__file__})
            L=[l for l in b.getvalue().splitlines() if 'deepest' in l]; w=max(L,key=lambda l:float(l.split('deepest ')[1].split()[0])); print('WORST',S_,w.split(' box')[0])
    sys.exit()
sc=bpy.context.scene; arm=next(o for o in bpy.data.objects if o.type=='ARMATURE'); S=a[2]
act=next(x for x in bpy.data.actions if x.name.split('|')[-1]==a[0]); arm.animation_data_create(); arm.animation_data.action=act
if hasattr(arm.animation_data,'action_slot') and act.slots: arm.animation_data.action_slot=act.slots[0]
body=next(o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')); head=next(o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Head'))
H=('hand','index','middle','ring','pinky','thumb','wrist')
gi={g.index for g in body.vertex_groups if g.name.startswith(H) and g.name.endswith(S)}
vs=[v.index for v in body.data.vertices if sum(g.weight for g in v.groups if g.group in gi)>.6]
frames=list(map(int,a[1].split(','))) if a[1]!='all' else list(range(int(act.frame_range[0]),int(act.frame_range[1])+1,3))
for f in frames:
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); hb=head.evaluated_get(dg); me=hb.to_mesh(); M=hb.matrix_world; tree=BVHTree.FromPolygons([M@v.co for v in me.vertices],[p.vertices[:] for p in me.polygons]); bb=body.evaluated_get(dg); mb=bb.to_mesh(); P=[bb.matrix_world@mb.vertices[i].co for i in vs]
    def inside(p):
        c=0; o=p.copy(); d=Vector((.013,-1,.021)).normalized()
        while True:
            h=tree.ray_cast(o,d)
            if h[0] is None: return c%2==1
            c+=1; o=h[0]+d*1e-5
    ins=[(tree.find_nearest(p)[3],p) for p in P if inside(p)]; near=min(tree.find_nearest(p)[3] for p in P); lo=[min(p[k] for p in P) for k in range(3)]; hi=[max(p[k] for p in P) for k in range(3)]
    print(f'TOUCH {a[0]} {f}: hand verts {len(P)} inside {len(ins)} deepest {max([d for d,_ in ins],default=0)*1000:.0f} mm nearest {near*1000:.0f} mm box',[round(x,3) for x in lo],[round(x,3) for x in hi])
    if 'front' in a and f==frames[0]:
        for z in (1.25,1.30,1.35,1.40,1.45,1.50): print('front y at z',z,[(x,round(h[0].y,3)) if (h:=tree.ray_cast(Vector((x,-2,z)),Vector((0,1,0))))[0] else None for x in (-.25,-.20,-.15,-.10,-.05,0)])

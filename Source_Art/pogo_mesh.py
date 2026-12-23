"""Shared procedural mesh toolkit for all Pogo Cat models."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _m.clear()
def hexc(h): return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
ORANGE=hexc('F6A04D'); DEEP=hexc('D8722E'); CREAM=hexc('FFF3E0'); PINK=hexc('F7A3A8'); DARK=hexc('2B2140')
RED=hexc('E5484D'); REDD=hexc('B93440'); TEAL=hexc('2FB5AC'); BRASS=hexc('E8B64C'); LEATHER=hexc('7A4B34'); WHITE=(1,1,1)
def mix(a,b,t): t=max(0,min(1,t)); return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def sst(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)

class Mesh:
    def __init__(s): s.v=[]; s.f=[]; s.c=[]; s.w=[]
    def add(s,verts,faces,col,wgt):
        o=len(s.v)
        for p in verts:
            p=Vector(p); s.v.append(p); s.c.append(col(p) if callable(col) else col); s.w.append(wgt(p) if callable(wgt) else {wgt:1.0})
        s.f += [tuple(i+o for i in f) for f in faces]
    def build(s,name,arm=None,rough=.6):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); me.validate(); me.update()
        ca=me.color_attributes.new('Col','BYTE_COLOR','CORNER')
        for l in me.loops:
            c=s.c[l.vertex_index]; ca.data[l.index].color_srgb=(*c,1)
        for p in me.polygons: p.use_smooth=True
        ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob)
        me.materials.append(mat(rough))
        if arm:
            names={n for w in s.w for n in w}
            for n in names: ob.vertex_groups.new(name=n)
            for i,w in enumerate(s.w):
                for n,x in w.items():
                    if x>0.001: ob.vertex_groups[n].add([i],x,'REPLACE')
            ob.parent=arm; m=ob.modifiers.new('Armature','ARMATURE'); m.object=arm
        return ob
_m={}
def mat(r):
    if r in _m: return _m[r]
    m=bpy.data.materials.new(f'Cat_{int(r*100)}'); m.use_nodes=True; nt=m.node_tree
    b=nt.nodes['Principled BSDF']; a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'
    nt.links.new(a.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=r
    if r>.5: b.inputs['Subsurface Weight'].default_value=.08; b.inputs['Subsurface Radius'].default_value=(.05,.02,.01)
    _m[r]=m; return m

def ellipsoid(c,r,rot=None,seg=32,rings=20,shape=None):
    vs=[];fs=[]; c=Vector(c); R=rot or Matrix.Identity(3)
    vs.append((0,0,1))
    for i in range(1,rings):
        th=math.pi*i/rings
        for j in range(seg):
            ph=2*math.pi*j/seg; vs.append((math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th)))
    vs.append((0,0,-1)); n=len(vs)-1
    for j in range(seg): fs.append((0,1+j,1+(j+1)%seg)); fs.append((n,n-seg+(j+1)%seg,n-seg+j))
    for i in range(rings-2):
        for j in range(seg):
            a=1+i*seg+j; b=1+i*seg+(j+1)%seg; fs.append((a,a+seg,b+seg,b))
    out=[]
    for v in vs:
        v=Vector(v)
        if shape: v=shape(v)
        out.append(c+R@Vector((v.x*r[0],v.y*r[1],v.z*r[2])))
    return out,fs

def catmull(pts,n):
    P=[Vector(p) for p in pts]; P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; out=[]
    for i in range(1,len(P)-2):
        for k in range(n):
            t=k/n; a,b,c,d=P[i-1:i+3]
            out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(P[-2]); return out

def tube(pts,radii,seg=20,sub=6,flat=1.0,caps=5,closed=False):
    """Round tube through pts, radius interpolated, rounded ends. flat squashes the section."""
    path=catmull(pts,sub) if sub>1 else [Vector(p) for p in pts]
    n=len(path); m=len(radii)-1
    def rad(i):
        x=i/(n-1)*m; k=min(int(x),m-1); t=x-k; t=t*t*(3-2*t); return radii[k]+(radii[k+1]-radii[k])*t
    rings=[]
    tan=[(path[min(i+1,n-1)]-path[max(i-1,0)]).normalized() for i in range(n)]
    ref=Vector((0,0,1)) if abs(tan[0].z)<.9 else Vector((0,1,0))
    nrm=(ref-tan[0]*ref.dot(tan[0])).normalized()
    frames=[]
    for i in range(n):
        nrm=(nrm-tan[i]*nrm.dot(tan[i])).normalized(); frames.append((nrm.copy(),tan[i].cross(nrm)))
    def ring(c,fr,r): return [c+(fr[0]*math.cos(2*math.pi*j/seg)*flat+fr[1]*math.sin(2*math.pi*j/seg))*r for j in range(seg)]
    for k in range(caps):
        a=math.pi/2*k/caps; r=rad(0); rings.append(ring(path[0]-tan[0]*r*math.cos(a)*min(1,flat+.2),frames[0],r*max(.03,math.sin(a))))
    for i in range(n): rings.append(ring(path[i],frames[i],rad(i)))
    for k in range(caps-1,-1,-1):
        a=math.pi/2*k/caps; r=rad(n-1); rings.append(ring(path[-1]+tan[-1]*r*math.cos(a)*min(1,flat+.2),frames[-1],r*max(.03,math.sin(a))))
    vs=[p for r in rings for p in r]; fs=[]
    for i in range(len(rings)-1):
        for j in range(seg):
            a=i*seg+j; b=i*seg+(j+1)%seg; fs.append((a,b,b+seg,a+seg))
    fs.append(tuple(range(seg))[::-1]); fs.append(tuple(range(len(vs)-seg,len(vs))))
    return vs,fs

def torus(c,R,r,rot=None,scale=(1,1,1),seg=48,sec=14):
    M=rot or Matrix.Identity(3); c=Vector(c); vs=[];fs=[]
    for i in range(seg):
        a=2*math.pi*i/seg
        for j in range(sec):
            b=2*math.pi*j/sec; p=Vector(((R+r*math.cos(b))*math.cos(a)*scale[0],(R+r*math.cos(b))*math.sin(a)*scale[1],r*math.sin(b)*scale[2])); vs.append(c+M@p)
    for i in range(seg):
        for j in range(sec):
            fs.append((i*sec+j,((i+1)%seg)*sec+j,((i+1)%seg)*sec+(j+1)%sec,i*sec+(j+1)%sec))
    return vs,fs

def lathe(profile,seg=28,c=(0,0,0),rot=None):
    M=rot or Matrix.Identity(3); c=Vector(c); vs=[];fs=[]
    for r,z in profile:
        for j in range(seg): a=2*math.pi*j/seg; vs.append(c+M@Vector((r*math.cos(a),r*math.sin(a),z)))
    for i in range(len(profile)-1):
        for j in range(seg): a=i*seg+j; b=i*seg+(j+1)%seg; fs.append((a,b,b+seg,a+seg))
    fs.append(tuple(range(seg))[::-1]); fs.append(tuple(range(len(vs)-seg,len(vs)))); return vs,fs

def chain(names,joints,blend=.035):
    """Smooth weights along a bone chain: joints has len(names)+1 points."""
    J=[Vector(j) for j in joints]
    def w(p):
        best=None
        L=0; cum=[0]
        for a,b in zip(J,J[1:]): L+=(b-a).length; cum.append(L)
        for i,(a,b) in enumerate(zip(J,J[1:])):
            ab=b-a; t=max(0,min(1,(p-a).dot(ab)/ab.length_squared)); d=(a+ab*t-p).length
            if best is None or d<best[0]: best=(d,cum[i]+t*ab.length,i)
        s,i=best[1],best[2]; out={names[i]:1.0}
        if i+1<len(names) and cum[i+1]-s<blend: x=.5*(1-(cum[i+1]-s)/blend); out={names[i]:1-x,names[i+1]:x}
        elif i>0 and s-cum[i]<blend: x=.5*(1-(s-cum[i])/blend); out={names[i]:1-x,names[i-1]:x}
        return out
    return w


def setup_preview(res=(760,1000),samples=48,lens=62,sky=(.42,.68,.95,1)):
    sc=bpy.context.scene
    w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=sky; w.node_tree.nodes['Background'].inputs[1].default_value=.75
    sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=True
    try:
        pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices()
        for d in pr.devices: d.use=True
        sc.cycles.device='GPU'
    except Exception as ex: print('gpu',ex)
    sc.view_settings.view_transform='Standard'
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.lens=lens
    sc.render.resolution_x,sc.render.resolution_y=res
    return co
def area(loc,e,size,col,target=(0,0,.95)):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.color=col; l.size=size
    o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o)
def shoot(co,loc,tgt,path):
    co.location=loc; co.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
def export(path,objs,anim=False):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    bpy.ops.export_scene.fbx(filepath=path,use_selection=True,object_types={'ARMATURE','MESH','EMPTY'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',
        axis_forward='-Z',axis_up='Y',bake_space_transform=not anim,use_mesh_modifiers=False,mesh_smooth_type='FACE',colors_type='SRGB',add_leaf_bones=False,
        bake_anim=anim,bake_anim_use_all_actions=anim,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=0.0,armature_nodetype='NULL')

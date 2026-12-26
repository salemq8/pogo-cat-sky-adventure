"""Car body toolkit: subdivided cages, wheel arches cut with booleans, parts draped over the bodywork (Blender 5.1).
Forward is -Y, metres. A car is a dict of Mesh objects (paint, accent, trim, tail) plus bodies that come out of the boolean step."""
import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from pogo_mesh import *
import bmesh
from mathutils.bvhtree import BVHTree
DARKT=hexc('26222E'); RUBBER=hexc('2B2832'); GREY=hexc('5A5668'); METAL=hexc('A9AFC0'); CHROME=hexc('C3CAD9'); LEATHER2=hexc('4A3B4E'); BLACK=hexc('17151C'); LAMP=hexc('FFF4CF'); REDL=hexc('FF4048'); LED=(1,1,1)
V=Vector
def se(c,e): return math.copysign(abs(c)**e,c)
def outward(g):
    vs,fs=g; c=sum((V(v) for v in vs),V())/len(vs); vol=0
    for q in fs:
        a=V(vs[q[0]])-c
        for i in range(1,len(q)-1): vol+=a.dot((V(vs[q[i]])-c).cross(V(vs[q[i+1]])-c))
    return (vs,fs) if vol>0 else (vs,[q[::-1] for q in fs])
def mir(g): vs,fs=g; return [(-V(v).x,V(v).y,V(v).z) for v in vs],[f[::-1] for f in fs]
class Part(Mesh):
    """Mesh that always gets closed shapes facing outwards; both() adds the mirrored copy too."""
    def __init__(s): super().__init__(); s.kin={}
    def to(s,col):
        """Bare metal, lamps and brake lights go to meshes of their own: they get another material in the game."""
        k='chrome' if col is CHROME or col is METAL else 'glow' if col is LAMP or col is LED else 'brake' if col is REDL else None
        if k is None or s.solid: return s
        if k not in s.kin: s.kin[k]=Mesh()
        return s.kin[k]
    solid=False
    def put(s,g,col): g=outward(g); Mesh.add(s.to(col),*g,col,'x'); return s
    def raw(s,g,col): Mesh.add(s.to(col),*g,col,'x'); return s
    def both(s,g,col): g=outward(g); s.raw(g,col); s.raw(mir(g),col); return s
    def rawboth(s,g,col): s.raw(g,col); s.raw(mir(g),col); return s

def loft(sec,seg=24,sub=4):
    """(y, cx, cz, half width, half height, squareness) along Y."""
    A=catmull([V(q[:3]) for q in sec],sub); B=catmull([V(q[3:6]) for q in sec],sub); vs=[];fs=[]
    for a,b in zip(A,B):
        e=2/max(1.6,b.z)
        for j in range(seg): t=2*math.pi*j/seg; vs.append((a.y+se(math.cos(t),e)*max(.001,b.x),a.x,a.z+se(math.sin(t),e)*max(.001,b.y)))
    n=len(A)
    for i in range(n-1):
        for j in range(seg): a=i*seg+j; b=i*seg+(j+1)%seg; fs.append((a,b,b+seg,a+seg))
    fs.append(tuple(range(seg))); fs.append(tuple(range((n-1)*seg,n*seg))[::-1]); return vs,fs
def box(c,h,r=.02,rot=None,seg=2):
    """Rounded box, half sizes h."""
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2)
    for v in bm.verts: v.co=V((v.co.x*h[0],v.co.y*h[1],v.co.z*h[2]))
    bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(r,min(h)*.95),segments=seg,profile=.5,affect='EDGES',clamp_overlap=True)
    R=rot or Matrix.Identity(3); vs=[V(c)+R@v.co for v in bm.verts]; bm.verts.index_update(); fs=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return vs,fs
def rx(d): return Matrix.Rotation(math.radians(d),3,'X')
def ry(d): return Matrix.Rotation(math.radians(d),3,'Y')
def rz(d): return Matrix.Rotation(math.radians(d),3,'Z')
def disc(c,axis,r,d,seg=28,round_=.3):
    """Short cylinder with a soft edge along an axis."""
    k=d*round_; prof=[(r-k,-d/2),(r-k*.3,-d/2+k*.3),(r,-d/2+k),(r,d/2-k),(r-k*.3,d/2-k*.3),(r-k,d/2)]; q=V(axis).normalized().to_track_quat('Z','Y').to_matrix(); return lathe(prof,seg=seg,c=c,rot=q)
def spring(a,b,r,wire,turns=5,seg=6):
    a,b=V(a),V(b); d=(b-a); L=d.length; q=d.normalized().to_track_quat('Z','Y').to_matrix(); return tube([a+q@V((r*math.cos(t),r*math.sin(t),L*t/(turns*2*math.pi))) for t in [i*2*math.pi/10 for i in range(0,turns*10+1)]],[wire,wire],seg=seg,sub=1,caps=1)

# ------------------------------------------------------------------ bodies
def cage(rows,side=7,sub=2,crease=None):
    """rows: (y, [(x,z)...]) half profiles from the top centre to the bottom centre. Mirrored, capped, subdivided. crease {profile index: 0..1}."""
    n=len(rows[0][1]); ring=2*(n-1); vs=[];fs=[]
    for y,p in rows:
        full=[(x,z) for x,z in p]+[(-x,z) for x,z in p[-2:0:-1]]
        for x,z in full: vs.append((x,y,z))
    for i in range(len(rows)-1):
        for j in range(ring): a=i*ring+j; b=i*ring+(j+1)%ring; fs.append((a,b,b+ring,a+ring))
    for i,flip in ((0,True),(len(rows)-1,False)):           # caps: quads across the mirror line
        o=i*ring
        for j in range(n-1):
            q=(o+j,o+j+1,o+(ring-j-1)%ring,o+(ring-j)%ring); q=tuple(dict.fromkeys(q)); fs.append(q if flip else q[::-1])
    me=bpy.data.meshes.new('cage'); me.from_pydata(vs,[],fs); me.validate(); me.update(); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    if crease:
        at=me.attributes.new('crease_edge','FLOAT','EDGE'); 
        for e in me.edges:
            a,b=e.vertices; ja,jb=a%ring,b%ring; ia,ib=a//ring,b//ring
            if ja==jb and ia!=ib:
                k=min(ja,ring-ja); at.data[e.index].value=crease.get(k,0)
            elif ia==ib: at.data[e.index].value=crease.get(('row',ia if ia<len(rows)/2 else ia-len(rows)),0)
    ob=bpy.data.objects.new('cage',me); bpy.context.scene.collection.objects.link(ob); m=ob.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=sub; m.boundary_smooth='PRESERVE_CORNERS'; return bake(ob)
def bake(ob):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear(); ob.data=me; return ob
def solid(g,mat=0):
    g=outward(g); me=bpy.data.meshes.new('cut'); me.from_pydata([tuple(v) for v in g[0]],[],g[1]); me.validate(); ob=bpy.data.objects.new('cut',me); bpy.context.scene.collection.objects.link(ob); return ob
def tagmat(ob,i):
    while len(ob.data.materials)<4: ob.data.materials.append(bpy.data.materials.get(f'tag{len(ob.data.materials)}') or bpy.data.materials.new(f'tag{len(ob.data.materials)}'))
    ob.data.polygons.foreach_set('material_index',[i]*len(ob.data.polygons))
def cut(body,cutters):
    """cutters: list of (geometry, tag). The new faces carry the tag, so linings end up in another colour."""
    if body.data.materials.__len__()==0: tagmat(body,0)
    for g,t in cutters:
        c=solid(g); tagmat(c,t); m=body.modifiers.new('b','BOOLEAN'); m.operation='DIFFERENCE'; m.solver='EXACT'; m.object=c; m.material_mode='INDEX'; bake(body); bpy.data.objects.remove(c)
    return body
def take(body,tag):
    """Faces with one tag as plain geometry."""
    me=body.data; keep={}; vs=[];fs=[]
    for p in me.polygons:
        if p.material_index!=tag: continue
        f=[]
        for i in p.vertices:
            if i not in keep: keep[i]=len(vs); vs.append(me.vertices[i].co.copy())
            f.append(keep[i])
        fs.append(tuple(f))
    return vs,fs
class Skin:
    """Ray casts against the bodywork, to lay stripes, seams, lamps and badges exactly on it."""
    def __init__(s,ob): me=ob.data; s.t=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
    def hit(s,o,d):
        h=s.t.ray_cast(V(o),V(d).normalized()); return (h[0],h[1]) if h[0] is not None else (None,None)
    def top(s,x,y,z=2): return s.hit((x,y,z),(0,0,-1))
    def along(s,o,d,p): return s.hit(V(o)+V(p),d)
def drape(skin,frame,pts,off=.004,rise=.0,rings=(1,.985,.93,.75,.5,.25,.02)):
    """Star-shaped outline pts (u,v) in a frame (origin, u axis, v axis) thrown onto the skin against the frame normal. Raised by off, plus a pillow of height rise."""
    o,u,v=(V(a) for a in frame); d=u.cross(v).normalized(); cx=sum(p[0] for p in pts)/len(pts); cy=sum(p[1] for p in pts)/len(pts); n=len(pts); vs=[];fs=[]
    for k,q in enumerate(rings):
        lift=off*min(1,k*1.0)-(.012 if k==0 else 0)+rise*(1-q*q)
        for a,b in pts:
            p=o+u*(cx+(a-cx)*q)+v*(cy+(b-cy)*q); h,nn=skin.hit(p,d)
            if h is None: h=p+d*o_depth(skin,o,d); nn=-d
            vs.append(h+(nn if nn.dot(d)<0 else -nn)*lift)
    for k in range(len(rings)-1):
        for j in range(n): a=k*n+j; b=k*n+(j+1)%n; fs.append((a,b,b+n,a+n))
    fs.append(tuple(range((len(rings)-1)*n,len(rings)*n))); vs2=vs
    # face the viewer
    c=sum(((V(vs2[2*n+(j+1)%n])-V(vs2[2*n+j])).cross(V(vs2[3*n+j])-V(vs2[2*n+j])) for j in range(n)),V())
    if c.dot(-d)<0: fs=[f[::-1] for f in fs]
    return vs2,fs
def o_depth(skin,o,d): h,_=skin.hit(o,d); return (h-o).length if h is not None else 0
def ribbon(skin,path,d,w,off=.004,sub=8,across=4,edge=.010):
    """Band along path (points above the skin), thrown along d."""
    d=V(d).normalized(); P=catmull(path,sub); vs=[];fs=[]; n=across+3; W=w if callable(w) else (lambda t:w)
    for i,p in enumerate(P):
        t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]); t=(t-d*t.dot(d)).normalized(); s=t.cross(d); k=i/(len(P)-1); ww=W(k)
        for j in range(n):
            if j==0: x,l=-1,-edge
            elif j==n-1: x,l=1,-edge
            else: x,l=-1+2*(j-1)/(n-3),off
            q=p+s*x*ww*.5; h,nn=skin.hit(q,d)
            if h is None: h=q+d*o_depth(skin,p,d); nn=-d
            vs.append(h+(nn if nn.dot(d)<0 else -nn)*l)
    for i in range(len(P)-1):
        for j in range(n-1): a=i*n+j; fs.append((a,a+1,a+n+1,a+n))
    c=(V(vs[2])-V(vs[1])).cross(V(vs[n+1])-V(vs[1]))
    if c.dot(-d)<0: fs=[f[::-1] for f in fs]
    return vs,fs
def rrect(w,h,r,n=6,cx=0,cy=0,skew=0):
    out=[]
    for sx,sy,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for k in range(n+1): a=math.radians(a0+90*k/n); y=sy*(h-r)+r*math.sin(a); out.append((cx+sx*(w-r)+r*math.cos(a)+skew*y,cy+y))
    return dense(out)
def dense(p,m=.03):
    out=[]
    for a,b in zip(p,p[1:]+p[:1]):
        L=math.hypot(b[0]-a[0],b[1]-a[1]); k=max(1,int(L/m)); out+=[(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k) for i in range(k)]
    return out
def circ(r,n=28,cx=0,cy=0,ry_=None): return [(cx+r*math.cos(2*math.pi*i/n),cy+(ry_ or r)*math.sin(2*math.pi*i/n)) for i in range(n)]
def starpts(R,r=.48,n=5,cx=0,cy=0): return dense([(cx+(R if i%2==0 else R*r)*math.sin(math.pi*i/n),cy+(R if i%2==0 else R*r)*math.cos(math.pi*i/n)) for i in range(2*n)],.012)
def heartpts(s,cx=0,cy=0): return [(cx+s*(16*math.sin(t)**3)/16,cy+s*.92*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/16) for t in [2*math.pi*i/40 for i in range(40)]]
def arch(x0,x1,c,r,seg=36):
    """Wheel well cutter: cylinder along X with a flat inner end."""
    y,z=c; q=Matrix.Rotation(math.pi/2,3,'Y'); return lathe([(r,0),(r,x1-x0)],seg=seg,c=(x0,y,z),rot=q)
def lip(skin,x_out,c,r,w=.026,a0=-8,a1=188,flare=.02,sub=3):
    """Raised edge round a wheel arch that follows the side of the body."""
    y,z=c; pts=[]
    for k in range(25):
        a=math.radians(a0+(a1-a0)*k/24); p=V((x_out,y+(r+w*.45)*math.cos(a),z+(r+w*.45)*math.sin(a))); h,_=skin.hit(p,(-1,0,0)); pts.append(V(((h.x if h is not None and h.x>x_out*.45 else (pts[-1].x if pts else x_out*.85)),p.y,p.z)))
    xs=[p.x for p in pts]; xs=[sum(xs[max(0,i-1):i+2])/len(xs[max(0,i-1):i+2]) for i in range(len(xs))]
    return tube([V((x+flare*.2,p.y,p.z)) for x,p in zip(xs,pts)],[w*.75]+[w]*3+[w*.75],seg=12,sub=sub,caps=3)

# ------------------------------------------------------------------ wheels (outer side is +X)
def tyre(m,r,w,rim,col=RUBBER,knob=0,groove=3,wall=None,stripe=None,seg=48):
    prof=[(rim*.97,-w*.40),(rim*1.03,-w*.47),(r*.88,-w*.50),(r*.955,-w*.46)]; lo,hi=-w*.42,w*.42
    if groove:
        g=.013; top=[]; k=2*groove+1
        for i in range(groove+1):
            a=lo+(hi-lo)*i/(groove+1); b=lo+(hi-lo)*(i+1)/(groove+1); q=.10*(b-a); top+=[(r*(.99 if i==0 else 1),a+q),(r*(.99 if i==groove else 1),b-q)]
            if i<groove: top+=[(r-g,b-q*.4),(r-g,b+q*.4)]
        prof+=top
    else: prof+=[(r*.99,lo),(r,lo*.6),(r,0),(r,hi*.6),(r*.99,hi)]
    prof+=[(r*.955,w*.46),(r*.88,w*.50),(rim*1.03,w*.47),(rim*.97,w*.40)]; R=Matrix.Rotation(math.pi/2,3,'Y'); vs,fs=lathe(prof,seg=seg,rot=R); fs=fs[:-2]
    c0=sum((V(v) for v in vs),V())/len(vs)
    def shade(p):
        q=math.hypot(p.y,p.z)/r
        if wall and p.x>w*.44 and .70<q<.90: return wall
        if stripe and p.x>w*.44 and .82<q<.90: return stripe
        return mix(tuple(v*1.35 for v in col),col,sst(.93,.99,q)) if q<.99 else col
    g=outward((vs,fs)); m.raw(g,shade)
    if knob:
        n=16
        for i in range(n):
            a=2*math.pi*i/n
            for x,da,hx,hy in ((-w*.36,0,w*.13,.034),(w*.36,0,w*.13,.034),(-w*.11,.5,w*.115,.030),(w*.11,.5,w*.115,.030)):
                t=a+da*2*math.pi/n; Q=Matrix.Rotation(-t,3,'X'); c=Q@V((x,0,r+knob*.32)); m.put(box(c,(hx,hy,knob*.68),.009,Q,1),tuple(v*1.12 for v in col))
def rimbase(m,r,w,c1,c2,dish=.30):
    """Barrel with an outer lip and a dark inside."""
    R=Matrix.Rotation(math.pi/2,3,'Y'); x=w*.47; g=lathe([(r*1.03,x-.018),(r*1.045,x),(r*1.00,x+.008),(r*.94,x),(r*.90,x-w*dish*.5),(r*.88,x-w*dish),(r*.30,x-w*dish-.006),(.001,x-w*dish-.006)],seg=44,rot=R); vs,fs=g; fs=fs[:-2]
    nn=(V(vs[fs[0][1]])-V(vs[fs[0][0]])).cross(V(vs[fs[0][2]])-V(vs[fs[0][1]]))
    # visible side is +X and outwards
    ok=0
    for f in fs[-60:]:
        a,b,c=(V(vs[f[i]]) for i in range(3)); ok+=(b-a).cross(c-b).x
    if ok<0: fs=[f[::-1] for f in fs]
    m.raw((vs,fs),lambda p:c1 if p.x>x-.02 else c2)
    vs,fs=lathe([(r*.99,-w*.42),(r*.95,-w*.30),(.001,-w*.28)],seg=28,rot=R); fs=fs[:-2]; ok=0
    for f in fs[-28:]: a,b,c=(V(vs[f[i]]) for i in range(3)); ok+=(b-a).cross(c-b).x
    if ok>0: fs=[f[::-1] for f in fs]
    m.raw((vs,fs),DARKT)
def spoke(m,a,r0,r1,w0,w1,x0,x1,th,col,skew=0):
    """One flat spoke from the hub to the rim."""
    Q=Matrix.Rotation(-a,3,'X'); vs=[];n=5
    for i in range(n):
        t=i/(n-1); r=r0+(r1-r0)*t; w=w0+(w1-w0)*t; x=x0+(x1-x0)*t+.010*math.sin(t*math.pi)
        for dx,dy in ((-th,-w),(-th*.1,-w),(0,-w*.62),(0,w*.62),(-th*.1,w),(-th,w)): vs.append(Q@V((x+dx,dy+skew*t,r)))
    k=6; fs=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]+[tuple(range(k))[::-1],tuple(range((n-1)*k,n*k))]; m.put((vs,fs),col)
def brake(m,r,w,cal):
    m.put(disc((w*.10,0,0),(1,0,0),r*.72,.014,36),hexc('8E93A4')); 
    for i in range(10): a=2*math.pi*i/10; m.put(disc((w*.10+.007,r*.60*math.sin(a),r*.60*math.cos(a)),(1,0,0),.006,.004,8),hexc('4B4F5E'))
def hub(m,x,r,col,nuts=5,nut=METAL,cap=None):
    m.put(disc((x,0,0),(1,0,0),r,.035,28,.35),col)
    for i in range(nuts): a=2*math.pi*(i+.5)/nuts; m.put(disc((x+.018,r*.66*math.sin(a),r*.66*math.cos(a)),(1,0,0),r*.13,.014,10,.3),nut)
    if cap: m.put(ellipsoid((x+.014,0,0),(.016,r*.40,r*.40),seg=20,rings=10),cap)

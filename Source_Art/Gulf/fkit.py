"""Facades and building pieces for the landmarks.  F = surfaces drawn by the game's facade shader: the UV counts windows and floors, the alpha says which pattern."""
from gkit import *
C_=hexc
ST=dict(glass=0,bands=1,punch=2,mirror=3,mash=4,ribs=5,louvre=6,stone=7,mud=8,arch=9,wood=10,perf=11,brick=12,shop=13)
O={}
def sm(a,b,x): return sst(a,b,x)
class F:
    def __init__(s): s.v=[]; s.f=[]; s.uv=[]; s.c=[]
    def add(s,vs,fs,uv,col,style):
        o=len(s.v); st,kn=style if isinstance(style,tuple) else (style,8)
        for p,t in zip(vs,uv): p=V(p); k=col(p) if callable(col) else col; s.v.append(p); s.uv.append(t); s.c.append((*k,(ST[st]*16+max(0,min(15,round(kn(p) if callable(kn) else kn))))/255))
        s.f+=[tuple(i+o for i in f) for f in fs]
    def grid(s,rows,u,v,col,style,out=None,flip=False):
        """rows of points. u per column (or per row and column), v per row (or per row and column). out: a point or function(row) the surface faces away from."""
        m,n=len(rows),len(rows[0]); vs=[p for r in rows for p in r]; uv=[((u[i][j] if isinstance(u[0],(list,tuple)) else u[j]),(v[i][j] if isinstance(v[0],(list,tuple)) else v[i])) for i in range(m) for j in range(n)]; fs=[]
        for i in range(m-1):
            for j in range(n-1): a=i*n+j; fs.append((a,a+1,a+n+1,a+n))
        if out is not False:
            t=0
            for i in range(m-1):
                c=out(i) if callable(out) else out if out is not None else sum((V(p) for p in rows[i]),V())/n
                for j in range(n-1): a,b,d=V(rows[i][j]),V(rows[i][j+1]),V(rows[i+1][j+1]); q=(b-a).cross(d-a); t+=q.dot((a+d)/2-V(c))
            if t<0: flip=not flip
        if flip: fs=[f[::-1] for f in fs]
        s.add(vs,fs,uv,col,style); return s
    def loft(s,rings,cu,cv,col,style,z0=0,ref=None,fit=True,close=True,turn=0):
        """Closed rings bottom to top. The number of windows is counted on the widest ring, so they get narrower with the tower."""
        rg=[[V(p) for p in r]+([V(r[0])] if close else []) for r in rings]; L=[sum((b-a).length for a,b in zip(r,r[1:])) for r in rg]; k=L.index(max(L)) if ref is None else ref; us=[0]
        for a,b in zip(rg[k],rg[k][1:]): us.append(us[-1]+(b-a).length)
        n=max(1,round(us[-1]/cu)) if fit else us[-1]/cu; us=[x/us[-1]*n for x in us]; return s.grid(rg,[[x+turn*i for x in us] for i in range(len(rg))],[[(p.z-z0)/cv for p in r] for r in rg],col,style)
    def face(s,pts,n,col,style,cu=1,cv=1,o=None):
        """One flat polygon looking along n; the pattern runs level along it."""
        pts=[V(p) for p in pts]; n=V(n).normalized(); q=sum(((pts[i]-pts[0]).cross(pts[i+1]-pts[0]) for i in range(1,len(pts)-1)),V())
        if q.dot(n)<0: pts=pts[::-1]
        t=V((0,0,1)).cross(n); t=t.normalized() if t.length>.05 else V((1,0,0)); b=n.cross(t); o=V(o) if o is not None else V(); s.add(pts,[tuple(range(len(pts)))],[((p-o).dot(t)/cu,((p-o).dot(b) if abs(n.z)>.9 else (p.z-o.z))/cv) for p in pts],col,style); return s
    def box(s,c,h,cu,cv,col,style,rot=0,sides=(0,1,2,3),top=None,z0=None):
        """Four walls with whole numbers of windows. c centre, h half sizes, rot degrees."""
        R=rz(rot); c=V(c)
        for k in sides:
            q=Matrix.Rotation(k*math.pi/2,3,'Z'); w,d=(h[0],h[1]) if k%2==0 else (h[1],h[0]); P=[c+R@(q@V((x,-d,z))) for x,z in ((-w,-h[2]),(w,-h[2]),(w,h[2]),(-w,h[2]))]; n=max(1,round(2*w/cu)); f=max(1,round(2*h[2]/cv)) if z0 is None else 2*h[2]/cv; b=0 if z0 is None else (c.z-h[2]-z0)/cv; s.add(P,[(0,1,2,3)],[(0,b),(n,b),(n,b+f),(0,b+f)],col,style)
        if top is not None: s.face([c+R@V((x,y,h[2])) for x,y in ((-h[0],-h[1]),(h[0],-h[1]),(h[0],h[1]),(-h[0],h[1]))],(0,0,1),top,'stone',99,99)
        return s
    def build(s,name,smooth=38):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); ca=me.color_attributes.new('Col','BYTE_COLOR','CORNER'); uv=me.uv_layers.new(name='UV'); fn=[]; at={}
        for i,f in enumerate(s.f):
            p=[s.v[k] for k in f]; q=sum(((p[j]-p[0]).cross(p[j+1]-p[0]) for j in range(1,len(p)-1)),V()); fn.append(q); 
            for k in f: at.setdefault((round(s.v[k].x,3),round(s.v[k].y,3),round(s.v[k].z,3)),[]).append(i)
        un=[q.normalized() for q in fn]; lim=math.cos(math.radians(smooth)); nr=[]; l=0
        for i,f in enumerate(s.f):
            for k in f:
                ca.data[l].color_srgb=s.c[k]; uv.data[l].uv=s.uv[k]; l+=1; n=V()
                for j in at[(round(s.v[k].x,3),round(s.v[k].y,3),round(s.v[k].z,3))]:
                    if un[j].dot(un[i])>lim: n+=fn[j]
                nr.append(n.normalized() if n.length>1e-9 else V((0,0,1)))
        for p in me.polygons: p.use_smooth=True
        me.normals_split_custom_set(nr); ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); me.materials.append(facade_mat()); return ob
def facade_mat():
    m=bpy.data.materials.get('Facade')
    if m: return m
    m=bpy.data.materials.new('Facade'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; a=t.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; u=t.nodes.new('ShaderNodeUVMap'); u.uv_map='UV'; sp=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(u.outputs[0],sp.inputs[0]); out=[]
    for i,w in ((0,.10),(1,.16)):
        p=t.nodes.new('ShaderNodeMath'); p.operation='FRACT'; t.links.new(sp.outputs[i],p.inputs[0]); q=t.nodes.new('ShaderNodeMath'); q.operation='LESS_THAN'; q.inputs[1].default_value=w; t.links.new(p.outputs[0],q.inputs[0]); out.append(q)
    mx=t.nodes.new('ShaderNodeMath'); mx.operation='MAXIMUM'; t.links.new(out[0].outputs[0],mx.inputs[0]); t.links.new(out[1].outputs[0],mx.inputs[1]); c=t.nodes.new('ShaderNodeMix'); c.data_type='RGBA'; c.inputs[7].default_value=(.75,.78,.80,1); s=t.nodes.new('ShaderNodeMath'); s.operation='MULTIPLY'; s.inputs[1].default_value=.55; t.links.new(mx.outputs[0],s.inputs[0]); t.links.new(s.outputs[0],c.inputs[0]); t.links.new(a.outputs['Color'],c.inputs[6]); t.links.new(c.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.35; return m
def new(n,*more):
    """new(name) -> toon part; more: 'f' facade part, 'w' glowing windows."""
    O[n]=G(); r=[O[n]]
    if 'f' in more: O[n+'_Fac']=F(); r.append(O[n+'_Fac'])
    if 'w' in more: O[n+'_Win']=G(); r.append(O[n+'_Win'])
    return r[0] if len(r)==1 else r
# ---------------------------------------------------------------- shapes
def circ(n,r,z,a0=0,c=(0,0),sx=1,sy=1): return [V((c[0]+r*sx*math.cos(a0+2*math.pi*i/n),c[1]+r*sy*math.sin(a0+2*math.pi*i/n),z)) for i in range(n)]
def sup(n,a,b,e,z,rot=0,c=(0,0)):
    R=rz(rot); return [V((c[0],c[1],z))+R@V((a*se(math.cos(t),2/e),b*se(math.sin(t),2/e),0)) for t in [2*math.pi*(i+.5)/n for i in range(n)]]
def rrect(a,b,r,k=4):
    o=[]
    for cx,cy,s in ((a-r,-b+r,-90),(a-r,b-r,0),(-a+r,b-r,90),(-a+r,-b+r,180)): o+=[(cx+r*math.cos(math.radians(s+90*i/k)),cy+r*math.sin(math.radians(s+90*i/k))) for i in range(k+1)]
    return o
def lens(a,b,n=12): return [(-a+2*a*i/n,-b*(1-(2*i/n-1)**2)) for i in range(n)]+[(a-2*a*i/n,b*(1-(2*i/n-1)**2)) for i in range(n)]
def at(poly,z,k=1,rot=0,c=(0,0)): R=rz(rot); return [V((c[0],c[1],z))+R@V((x*k,y*k,0)) for x,y in poly]
def face(g,pts,n,col):
    pts=[V(p) for p in pts]; q=sum(((pts[i]-pts[0]).cross(pts[i+1]-pts[0]) for i in range(1,len(pts)-1)),V()); g.raw((pts if q.dot(V(n))>=0 else pts[::-1],[tuple(range(len(pts)))]),col)
def cap(g,ring,col,up=1):
    """Flat lid on any outline, also a hollow one."""
    from mathutils.geometry import tessellate_polygon
    ring=[V(p) for p in ring]; 
    for t in tessellate_polygon([ring]): face(g,[ring[i] for i in t],(0,0,up),col)
def bar(g,a,b,w,col,h=None,up=(0,0,1)):
    """Square bar from a to b."""
    a,b=V(a),V(b); d=(b-a).normalized(); s=d.cross(V(up)); s=(s if s.length>.05 else d.cross(V((1,0,0)))).normalized(); t=s.cross(d); w*=.5; h=(h or w*2)*.5; P=[p+s*x*w+t*y*h for p in (a,b) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]; g.flat((P,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]),col)
def rail(g,pts,ups,w,h,col,caps=True):
    """Ribbon with a square section along pts; it stands h high along ups. Crisp edges, no lids needed at the ends of long ones."""
    n=len(pts); pts=[V(p) for p in pts]; S=[]
    for i in range(n): d=(pts[min(i+1,n-1)]-pts[max(i-1,0)]).normalized(); u=V(ups[i] if isinstance(ups,list) else ups); s=d.cross(u).normalized(); ww=w(i/(n-1)) if callable(w) else w; hh=h(i/(n-1)) if callable(h) else h; S.append([pts[i]-s*ww*.5,pts[i]+s*ww*.5,pts[i]+s*ww*.5+u*hh,pts[i]-s*ww*.5+u*hh])
    for e in range(4):
        vs=[S[i][k] for i in range(n) for k in (e,(e+1)%4)]; fs=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)]; c=V(); a,b,d=vs[0],vs[1],vs[3]; m=sum(S[0],V())/4; q=(b-a).cross(d-a); fs=fs if q.dot((a+b)/2-m)>0 else [f[::-1] for f in fs]; g.raw((vs,fs),col)
    if caps: face(g,S[0],pts[0]-pts[1],col); face(g,S[-1],pts[-1]-pts[-2],col)
def ringband(g,r0,z0,r1,z1,col,seg=40,c=(0,0)):
    """Crisp band of a turned shape."""
    a,b=circ(seg,r0,z0,0,c),circ(seg,r1,z1,0,c); out=(V((abs(z1-z0) if r1>=0 else 1,0,r0-r1 if z1>=z0 else r1-r0)))
    vs=a+b; fs=[(j,(j+1)%seg,seg+(j+1)%seg,seg+j) for j in range(seg)]; p=[vs[i] for i in fs[0]]; q=(p[1]-p[0]).cross(p[2]-p[0]); m=(p[0]+p[2])/2; d=V((m.x-c[0],m.y-c[1],0)).normalized(); want=d*(z1-z0)+V((0,0,r0-r1)); g.raw((vs,fs if q.dot(want)>=0 else [f[::-1] for f in fs]),col)
def turned(g,prof,cols,seg=40,c=(0,0)):
    """Lathe with crisp edges: every step of the profile has its own colour."""
    for i,((r0,z0),(r1,z1)) in enumerate(zip(prof,prof[1:])): ringband(g,r0,z0,r1,z1,cols[i] if isinstance(cols,(list,tuple)) and isinstance(cols[0],(list,tuple)) else cols,seg,c)
def striped(g,prof,n,colf,seg=1,c=(0,0),smooth=True):
    """Turned shape with stripes running up it: n stripes, seg faces each."""
    m=len(prof)
    for k in range(n):
        vs=[V((c[0]+r*math.cos(2*math.pi*(k+j/seg)/n),c[1]+r*math.sin(2*math.pi*(k+j/seg)/n),z)) for r,z in prof for j in range(seg+1)]; w=seg+1; g.raw((vs,[(i*w+j,i*w+j+1,(i+1)*w+j+1,(i+1)*w+j) for i in range(m-1) for j in range(seg)]),colf(k) if not callable(colf(k)) else colf(k))
def geoball(g,c,r,sub,colf,frame,inset=.86,lift=.015,zmin=-9,frot=None):
    """Triangles of glass in a frame."""
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1); c=V(c); R=frot or Matrix.Identity(3)
    for f in bm.faces:
        p=[R@v.co for v in f.verts]; m=(p[0]+p[1]+p[2])/3
        if m.z<zmin: continue
        face(g,[c+q*r for q in p],m,frame); face(g,[c+(m+(q-m)*inset).normalized()*r*(1+lift) for q in p],m,colf(m) if callable(colf) else colf)
    bm.free()
def sequins(g,c,r,z0,z1,step,pal,seed=1,waves=2,twist=.13):
    """Rows of little round discs on a ball, coloured in spirals like the mosaic of the Kuwait Towers."""
    c=V(c); rn=random.Random(seed); l0,l1=math.asin(z0),math.asin(z1); rows=max(1,round((l1-l0)*r/step)); N=len(pal)
    for i in range(rows):
        la=l0+(i+.5)*(l1-l0)/rows; n=max(3,int(2*math.pi*r*math.cos(la)/step))
        for k in range(n):
            a=2*math.pi*(k+.5*(i%2))/n+i*.05; d=V((math.cos(la)*math.cos(a),math.cos(la)*math.sin(a),math.sin(la))); e=V((-math.sin(a),math.cos(a),0)); f=d.cross(e); t=(a/(2*math.pi)*waves+i*twist)%1; q=int(t*N+rn.random()*1.6)%N; col=mix(pal[q],W if rn.random()<.5 else (0,0,0),rn.random()*.14); s=step*.485; ps=[d*(r+.085)]+[(d*(r+.04)+(e*math.cos(math.pi*j/3)+f*math.sin(math.pi*j/3))*s) for j in range(6)]; g.raw(([c+p for p in ps],[(0,1+j,1+(j+1)%6) for j in range(6)]),col)
def arches(g,o,u,n,Wd,H,bays,r,spring,d,col,dark,k=8,style=None,cu=.6,cv=.3,point=0,back=True,lip=None):
    """Wall with a row of arches. o lower left corner, u along, n out. r half width of an opening, spring where the bow starts, d how deep. g may be an F (then style says the stone)."""
    o,u,n=V(o),V(u).normalized(),V(n).normalized(); Z=V((0,0,1)); bw=Wd/bays; P=lambda x,z,q=0:o+u*x+Z*z-n*q
    def put(p,nn,cl): g.face(p,nn,cl,style,cu,cv) if isinstance(g,F) else face(g,p,nn,cl)
    for b in range(bays):
        x0=b*bw; cx=x0+bw/2; A=[(cx-r*math.cos(math.pi*i/k),spring+r*math.sin(math.pi*i/k)*(1+point*math.sin(math.pi*i/k)**3)) for i in range(k+1)]
        if bw/2-r>.004: put([P(x0,0),P(cx-r,0),P(cx-r,H),P(x0,H)],n,col); put([P(cx+r,0),P(x0+bw,0),P(x0+bw,H),P(cx+r,H)],n,col)
        for (xa,za),(xb,zb) in zip(A,A[1:]): put([P(xa,za),P(xb,zb),P(xb,H),P(xa,H)],n,col); put([P(xa,za),P(xb,zb),P(xb,zb,d),P(xa,za,d)],P(cx,spring*.98)-P((xa+xb)/2,(za+zb)/2),mix(col,(0,0,0),.12) if not callable(col) else col)
        put([P(cx-r,0),P(cx-r,spring),P(cx-r,spring,d),P(cx-r,0,d)],u,col); put([P(cx+r,0),P(cx+r,spring),P(cx+r,spring,d),P(cx+r,0,d)],-u,col)
        if back: (g if isinstance(back,bool) else back); t=g if back is True else back; pts=[P(cx-r,0,d)]+[P(x,z,d) for x,z in A]+[P(cx+r,0,d)]; (t.face(pts,n,dark,'glass',.35,.5) if isinstance(t,F) else face(t,pts,n,dark))
        if lip:
            for (xa,za),(xb,zb) in zip(A,A[1:]): e=1+lip[0]/r; q=lambda x,z:(cx+(x-cx)*e,spring+(z-spring)*e); (x2,z2),(x3,z3)=q(xb,zb),q(xa,za); (face(lip[1],[P(xa,za,-.05),P(xb,zb,-.05),P(x2,z2,-.05),P(x3,z3,-.05)],n,lip[2]))
def merlons(g,a,b,w,h,d,gap,col,kind='step',n=(0,-1,0)):
    """Row of battlements from a to b."""
    a,b,n=V(a),V(b),V(n); L=(b-a).length; k=max(1,int((L+gap)/(w+gap))); u=(b-a).normalized(); s=(L-k*w-(k-1)*gap)/2
    for i in range(k):
        c=a+u*(s+w/2+i*(w+gap)); prof={'step':[(-.5,0),(.5,0),(.5,.4),(.28,.4),(.28,.72),(.09,.72),(.09,1),(-.09,1),(-.09,.72),(-.28,.72),(-.28,.4),(-.5,.4)],'round':[(-.5,0),(.5,0),(.5,.55),(.36,.86),(0,1),(-.36,.86),(-.5,.55)],'tri':[(-.5,0),(.5,0),(0,1)],'box':[(-.5,0),(.5,0),(.5,1),(-.5,1)]}[kind]
        P=[[c+u*x*w+V((0,0,z*h))+n*d*q for x,z in prof] for q in (.5,-.5)]; m=len(prof)
        if kind=='step':
            for q,nn in ((0,n),(1,-n)):
                for x,z0,z1 in ((.5,0,.4),(.28,.4,.72),(.09,.72,1)): e=n*d*(.5-q); face(g,[c+u*-x*w+V((0,0,z0*h))+e,c+u*x*w+V((0,0,z0*h))+e,c+u*x*w+V((0,0,z1*h))+e,c+u*-x*w+V((0,0,z1*h))+e],nn,col)
        else: face(g,P[0],n,col); face(g,P[1],-n,col)
        for j in range(1,m): f=[P[0][j],P[0][(j+1)%m],P[1][(j+1)%m],P[1][j]]; mid=sum(f,V())/4; x=(prof[j][0]+prof[(j+1)%m][0])/2; e=(V(f[1])-V(f[0])); nn=e.cross(n); nn=nn if nn.dot(u*x+V((0,0,.01)))>=0 or abs(x)<1e-6 and nn.z>0 else -nn; nn=V((0,0,1)) if abs(e.z)<1e-6 else nn; face(g,f,nn,mix(col,(0,0,0),.06))
def dome(g,c,r,col,h=None,seg=28,point=0,rings=9,finial=None):
    h=h or r; pr=[(r*math.cos(t)*(1+.05*math.sin(2*t)),h*math.sin(t)*(1+point*math.sin(t)**6)) for t in [math.pi/2*i/rings for i in range(rings)]]+[(.01,h*(1+point))]; g.solid(lathe(pr,seg=seg,c=c),col)
    if finial: z=c[2]+h*(1+point); s=r*.12; g.solid(ellipsoid((c[0],c[1],z+s),(s,s,s),seg=10,rings=7),finial); g.solid(cyl((c[0],c[1],z),(c[0],c[1],z+s*5.5),s*.28,s*.08,6),finial); g.solid(ellipsoid((c[0],c[1],z+s*3),(s*.6,s*.6,s*.6),seg=8,rings=6),finial)
def ext(names):
    v=[p for n in names if n in O for p in O[n].v]; return v
def finish_all():
    obs=[]
    for n,m in O.items():
        if len(m.v)==0: continue
        obs.append(m.build(n) if isinstance(m,F) else m.build(n,None,.6))
    return obs
def tris(): return {n:sum(len(f)-2 for f in g.f) for n,g in O.items()}

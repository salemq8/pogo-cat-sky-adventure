"""How deep parts sit in each other in every clip. blender -b Basbousa.blend --python bas_check.py -- clip[,clip..]"""
import bpy,sys,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
CL=sys.argv[sys.argv.index('--')+1].split(',')
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE' and 'pogo' not in o.name.lower())
OB={n:bpy.data.objects[n] for n in ('Bas_Body','Bas_Head','Bas_Gear','Bas_Fur')}; P=[bpy.data.objects[n] for n in ('Pogo_Tube','Pogo_Leg') if n in bpy.data.objects]
def dom(o):
    g={i:v.name for i,v in enumerate(o.vertex_groups)}; r=[]
    for v in o.data.vertices: r.append(g[max(v.groups,key=lambda x:x.weight).group] if v.groups else '')
    return r
D={n:dom(o) for n,o in OB.items()}
def ev(o,dg):
    e=o.evaluated_get(dg); m=e.to_mesh(); M=o.matrix_world; vs=[M@v.co for v in m.vertices]; fs=[tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return vs,fs
def tree(vs,fs,keep=None): fs=[f for f in fs if keep is None or all(keep[i] for i in f)]; return BVHTree.FromPolygons(vs,fs) if fs else None
DIRS=[Vector(v).normalized() for v in ((.31,.52,.79),(-.67,.21,.41),(.12,-.83,-.33))]
def inside(p,t):
    n=0
    for d in DIRS:
        o=p; k=0
        while k<40:
            h=t.ray_cast(o,d)
            if h[0] is None: break
            k+=1; o=h[0]+d*1e-5
        n+=k%2
    return n>=2
def depth(pts,t,lim=.08):
    """deepest point of pts inside t (metres), and where"""
    w=(0,None); n=0
    for p in pts:
        q,nn,_,d=t.find_nearest(p,lim)
        if q is None or d<=max(.0005,w[0]) and n>400: continue
        if d>.0005 and (p-q).dot(nn)<0 and inside(p,t):
            n+=1
            if d>w[0]: w=(d,p)
    return w[0]*1000,n,w[1]
tail=lambda n:n.startswith('tail')
ARM=lambda n:n[:5] in ('upper','lower','elbow','hand.','toes.') and 'leg' not in n; LEG=lambda n:n[:5] in('lower','knee.','foot.','upper') and ('leg' in n or 'knee' in n or 'foot' in n); BD=D['Bas_Body']
KB=[not tail(n) and not ARM(n) and not LEG(n) for n in BD]; KA=[ARM(n) for n in BD]; KT=[tail(n) and n not in ('tail1','tail2') for n in BD]; KL=[LEG(n) for n in BD]
GRP=lambda n,s:[i for i,x in enumerate(D[n]) if s(x)]
GL=GRP('Bas_Gear',lambda x:x=='glasses'); HT=GRP('Bas_Gear',lambda x:x=='heart'); CO=GRP('Bas_Gear',lambda x:x=='collar')
sc=bpy.context.scene; CARS_=None
def car():
    vs=[];fs=[]
    with bpy.data.libraries.load('E:/PogoCat/Source_Art/Karts/Cars.blend') as (f,t): t.objects=[n for n in f.objects if n.endswith('_basbousa') and 'Wheel' not in n]
    for o in t.objects:
        k=len(vs); vs+=[v.co.copy() for v in o.data.vertices]; fs+=[tuple(i+k for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(vs,fs)
for c in CL:
    a=bpy.data.actions[c]; arm.animation_data.action=a
    if hasattr(arm.animation_data,'action_slot') and a.slots: arm.animation_data.action_slot=a.slots[0]
    f0,f1=a.frame_range; N=7; res={}; st=c in('Ride','Air','Compress','Land','Victory','Sad','Mount')
    if c[:5]=='Drive' and CARS_ is None: CARS_=car()
    for k in range(N):
        f=f0+(f1-f0)*k/N; sc.frame_set(int(round(f))); dg=bpy.context.evaluated_depsgraph_get()
        B,bf=ev(OB['Bas_Body'],dg); H,hf=ev(OB['Bas_Head'],dg); G,gf=ev(OB['Bas_Gear'],dg)
        tb=tree(B,bf,KB); ta=tree(B,bf,KA); tl=tree(B,bf,KL); th=tree(H,hf); pick=lambda K:[B[i] for i in range(len(B)) if K[i]]; g=lambda I:[G[i] for i in I]
        T={'glasses in head':(g(GL),th),'glasses in arm':(g(GL),ta),'heart in body':(g(HT),tb),'heart in head':(g(HT),th),'heart in arm':(g(HT),ta),'arm in head':(pick(KA),th),'arm in body':(pick(KA),tb),'arm in leg':(pick(KA),tl),'tail in body':(pick(KT),tb),'tail in leg':(pick(KT),tl),'head in body':(H,tb)}
        if st:
            Pv,Pf=ev(P[0],dg); tp=tree(Pv,Pf); T.update({'body in pogo':(pick(KB),tp),'leg in pogo':(pick(KL),tp),'arm in pogo':(pick(KA),tp),'head in pogo':(H,tp),'heart in pogo':(g(HT),tp),'pogo in body':(Pv,tb),'pogo in head':(Pv,th),'pogo in heart':(Pv,None)})
        if c[:5]=='Drive': T.update({'body in car':(pick(KB),CARS_),'tail in car':(pick(KT),CARS_),'arm in car':(pick(KA),CARS_),'leg in car':(pick(KL),CARS_)})
        for n,(p,t) in T.items():
            if t is None: continue
            d,q,w=depth(p,t)
            if d>res.get(n,(0,))[0]: res[n]=(d,q,int(round(f)),[round(x,3) for x in w])
    print('CLIP',c,'; '.join(f'{n} {v[0]:.1f}mm x{v[1]} f{v[2]} {v[3]}' for n,v in sorted(res.items(),key=lambda x:-x[1][0]) if v[0]>1.5))

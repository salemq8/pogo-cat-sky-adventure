"""How deep parts sit in each other in every clip. blender -b Noni.blend --python noni_check.py -- clip[,clip..]"""
import bpy,sys,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
CL=sys.argv[sys.argv.index('--')+1].split(',')
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE' and 'pogo' not in o.name.lower())
OB={n:bpy.data.objects[n] for n in ('Noni_Body','Noni_Head','Noni_Gear','Noni_Scarf')}; P=[bpy.data.objects[n] for n in ('Pogo_Tube','Pogo_Leg') if n in bpy.data.objects]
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
ARM=lambda n:n[:5] in ('upper','lower','elbow','hand.','toes.') and 'leg' not in n; KB=[not tail(n) and not ARM(n) for n in D['Noni_Body']]; KA=[ARM(n) for n in D['Noni_Body']]; KT=[tail(n) and n not in ('tail1','tail2') for n in D['Noni_Body']]
GRP=lambda n,s:[i for i,x in enumerate(D[n]) if s(x)]
CASE=GRP('Noni_Gear',lambda x:x in ('case',)); STR=GRP('Noni_Gear',lambda x:x not in ('case',)); ENDS=GRP('Noni_Scarf',lambda x:x.startswith('scarfA') or x.startswith('scarfB')); COL=GRP('Noni_Scarf',lambda x:not(x.startswith('scarfA') or x.startswith('scarfB'))); print('parts',len(CASE),len(STR),len(ENDS),len(COL),set(D['Noni_Gear']))
sc=bpy.context.scene
for c in CL:
    a=bpy.data.actions[c]; arm.animation_data.action=a
    if hasattr(arm.animation_data,'action_slot') and a.slots: arm.animation_data.action_slot=a.slots[0]
    f0,f1=a.frame_range; N=7; res={}
    for k in range(N):
        f=f0+(f1-f0)*k/N; sc.frame_set(int(round(f))); dg=bpy.context.evaluated_depsgraph_get()
        B,bf=ev(OB['Noni_Body'],dg); H,hf=ev(OB['Noni_Head'],dg); G,gf=ev(OB['Noni_Gear'],dg); S,sf=ev(OB['Noni_Scarf'],dg)
        tb=tree(B,bf,KB); tt=tree(B,bf,KT); ta=tree(B,bf,KA); th=tree(H,hf); cs=set(CASE); tc=tree(G,[x for x in gf if all(i in cs for i in x)])
        T={'case in body':(([G[i] for i in CASE]),tb),'strap in body':([G[i] for i in STR],tb),'strap in arm':([G[i] for i in STR],ta),'case in arm':([G[i] for i in CASE],ta),'ends in arm':([S[i] for i in ENDS],ta),'case in tail':([G[i] for i in CASE],tt),'tail in case':([B[i] for i in range(len(B)) if KT[i]],tc),'case in head':([G[i] for i in CASE],th),'head in case':(H,tc),'ends in body':([S[i] for i in ENDS],tb),'ends in case':([S[i] for i in ENDS],tc),'collar in body':([S[i] for i in COL],tb),'collar in head':([S[i] for i in COL],th),'collar in case':([S[i] for i in COL],tc),'tail in body':([B[i] for i in range(len(B)) if KT[i]],tb)}
        for n,(p,t) in T.items():
            if t is None: continue
            d,q,w=depth(p,t)
            if d>res.get(n,(0,))[0]: res[n]=(d,q,int(round(f)),[round(x,3) for x in w])
    print('CLIP',c,'; '.join(f'{n} {v[0]:.1f}mm x{v[1]} f{v[2]} {v[3]}' for n,v in sorted(res.items(),key=lambda x:-x[1][0]) if v[0]>1))

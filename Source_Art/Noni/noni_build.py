"""Noni, step 8: final meshes, skeleton, expressions, accessories, animation clips and pogo stick -> Noni.blend, Noni.fbx, NoniPogo.fbx"""
import bpy, numpy as np, os, json, math, sys
from mathutils import Vector, Matrix, Quaternion
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); B=lambda n:os.path.join(H,'build',n); OUT=sys.argv[sys.argv.index('--')+1]
import noni_gear as K
D=np.load(B('model.npz')); UV=np.load(B('uv.npz')); FC=np.load(B('face.npz')); WE=dict(np.load(B('wear.npz'))); names=json.loads(str(D['names'])); BN=json.loads(str(D['bones'])); BL=list(BN); DZ=.100; dn=np.array([0,0,DZ])                                           # the sculpt stands DZ too high (see noni_shape.py)
BN={k:((np.array(a)-dn).tolist(),(np.array(b)-dn).tolist(),p) for k,(a,b,p) in BN.items()}
for k in ('pos','lay','lc','RA','RB'): WE[k]=WE[k]-dn
SHAPES=('BlinkL','BlinkR','Happy','Wide','Smile','Open')
K.reset(); sc=bpy.context.scene; sc.render.fps=30
ad=bpy.data.armatures.new('NoniRig'); arm=bpy.data.objects.new('NoniRig',ad); sc.collection.objects.link(arm); bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
for n,(a,b,p) in BN.items():
    e=ad.edit_bones.new(n); e.head=a; e.tail=b; e.use_connect=False
    if p: e.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
IM={}
def mat(n,img,rough):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); IM[img]=IM.get(img) or bpy.data.images.load(os.path.join(H,'textures',img)); t.image=IM[img]; b=nt.nodes['Principled BSDF']; nt.links.new(t.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.12; return m,t
MB,_=mat('Noni_Fur','Noni_Color.png',.62); ME={}
for S_ in 'LR':                                                                               # eye.L / eye.R bones slide the iris: sideways = turn, up/down = nod
    m,t=mat('Noni_Eye'+S_,'Noni_Eyes.png',.15); nt=m.node_tree; mp=nt.nodes.new('ShaderNodeMapping'); tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['UV'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],t.inputs['Vector']); ME[S_]=m
    for ch,typ,k in ((0,'ROT_Z',-.10),(1,'ROT_X',.10)):
        d=mp.inputs['Location'].driver_add('default_value',ch).driver; v=d.variables.new(); v.name='r'; v.type='TRANSFORMS'; v.targets[0].id=arm; v.targets[0].bone_target='eye.'+S_; v.targets[0].transform_type=typ; v.targets[0].transform_space='LOCAL_SPACE'; d.expression=f'r*{k}'
MU=(.004,.924,.300,.996); objs={}
for grp in ('Body','Head','EyeL','EyeR'):
    V=[];Q=[];L=[];Wt=[];S={k:[] for k in SHAPES}; o=0
    for i,(g,n,sh) in enumerate(names):
        if g!=grp: continue
        v=D[f'{i}_v']; q=D[f'{i}_q']; fs=[[x for x in f if x>=0] for f in q.tolist()]
        if n=='mouth': fs=[f[::-1] for f in fs]; MO=(len(Q),len(Q)+len(fs))                       # the inside of the mouth looks out of it
        if f'{i}_luv' in UV: L.append(UV[f'{i}_luv'])
        else:
            u=D[f'{i}_uv'].copy(); u=u*[MU[2]-MU[0],MU[3]-MU[1]]+[MU[0],MU[1]] if n=='mouth' else u*[.10-.012,.060]+[.426,.930] if n[:3]=='lid' else u*[0,.060]+[.555,.930] if n=='nose' else u*0+[.39,.96] if n in('lip','lowlip','phil','dimL','dimR') else (u-.5)*[.45,.90]+[.25 if n=='eyeL' else .75,.5] if n[:3]=='eye' else u*0+[.335,.96]
            L.append(np.array([u[x] for f in fs for x in f]))
        V.append(v); Wt.append(D[f'{i}_w']); Q+=[[x+o for x in f] for f in fs]
        for k in SHAPES: S[k].append(D[f'{i}_s_{k}'] if f'{i}_s_{k}' in D else v)
        o+=len(v)
    V=np.concatenate(V); Wt=np.concatenate(Wt); L=np.concatenate(L); me=bpy.data.meshes.new('Noni_'+grp); V=V-dn; S={k:[t-dn for t in v] for k,v in S.items()}; me.from_pydata(V.tolist(),[],Q); me.polygons.foreach_set('use_smooth',[True]*len(Q)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',L.astype(np.float32).ravel()); ob=bpy.data.objects.new('Noni_'+grp,me); sc.collection.objects.link(ob); me.materials.append(ME[grp[-1]] if grp[:3]=='Eye' else MB); objs[grp]=ob
    if grp=='Head':                                                                          # closed in rest, so its light comes from set normals
        nn=[Vector(c.vector) for c in me.corner_normals]
        for p in range(*MO):
            for l in me.polygons[p].loop_indices: nn[l]=Vector((0,-.98,.2))
        me.normals_split_custom_set(nn)
    for j in np.flatnonzero(Wt.max(0)>.002):
        vg=ob.vertex_groups.new(name=BL[j]); w=Wt[:,j]
        for x in np.flatnonzero(w>.002): vg.add([int(x)],float(w[x]),'REPLACE')
    ob.parent=arm; md=ob.modifiers.new('Armature','ARMATURE'); md.object=arm
    if grp!='Body':
        ob.shape_key_add(name='Basis')
        for k in SHAPES:
            t=np.concatenate(S[k])
            if np.abs(t-V).max()>1e-5: kb=ob.shape_key_add(name=k); kb.data.foreach_set('co',t.astype(np.float32).ravel()); kb.value=0
gear=K.Mesh(); K.case(gear,WE,BN); K.strap(gear,WE,BL); objs['Gear']=gear.build('Noni_Gear',arm,.32)
def follow(ob,body,keep):
    """strap: every point takes the weights of the skin right under it, so it can never sink into a bending belly; keep = bone of the hard part (share stays)"""
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import barycentric_transform
    me=body.data; vs=[v.co.copy() for v in me.vertices]; me.calc_loop_triangles(); T=[tuple(t.vertices) for t in me.loop_triangles]; t=BVHTree.FromPolygons(vs,T); nm=[g.name for g in body.vertex_groups]; Wb=[{nm[g.group]:g.weight for g in v.groups} for v in me.vertices]; on=[g.name for g in ob.vertex_groups]; k_=0
    for v in ob.data.vertices:
        W={on[g.group]:g.weight for g in v.groups}; c=W.get(keep,0)
        if c>.985 or all(x in (keep,) for x in W): continue
        q,_,f,_=t.find_nearest(v.co); A=[vs[i] for i in T[f]]; b=barycentric_transform(q,*A,Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))); N={}
        for i,x in zip(T[f],b):
            for n,w in Wb[i].items(): N[n]=N.get(n,0)+max(0,x)*w
        N=dict(sorted(N.items(),key=lambda x:-x[1])[:4]); s_=sum(N.values()); N={n:w/s_*(1-c) for n,w in N.items()}; N[keep]=N.get(keep,0)+c; k_+=1
        for g in list(v.groups): ob.vertex_groups[g.group].remove([v.index])
        for n,w in N.items():
            if w>.003: (ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)).add([v.index],w,'REPLACE')
    print('STRAP follows',k_)
follow(objs['Gear'],objs['Body'],'case')
cloth=K.Mesh(); K.scarf(cloth,WE,BL); K.knot(cloth,BN); objs['Scarf']=cloth.build('Noni_Scarf',arm,.70)
# whiskers and nose
fur=K.Mesh()
for N in 'LR':
    for W_ in FC['wh'+N]: n_=len(W_); fur.add(*K.tube([Vector([float(x) for x in p-dn]) for p in W_],[.0006+.0010*math.sin(math.pi*min(1,.12+.88*i/(n_-1)))**.7 for i in range(n_)],seg=6,sub=2,caps=2),K.hexc('F6F2F8'),'head')
objs['Fur']=fur.build('Noni_Fur',arm,.35)
PG=[m.build(n,None,.28) for m,n in zip(K.pogo(),('Pogo_Tube','Pogo_Leg','Pogo_Spring'))]
print('TRIS',{k:sum(len(p.vertices)-2 for p in o.data.polygons) for k,o in objs.items()},'pogo',sum(len(p.vertices)-2 for o in PG for p in o.data.polygons))
exec(open(os.path.join(H,'noni_anim.py'),encoding='utf8').read())
os.makedirs(OUT,exist_ok=True); arm.animation_data.action=bpy.data.actions['Ride']; sc.frame_set(0); K.export(os.path.join(OUT,'Noni.fbx'),[arm]+list(objs.values()),anim=True); K.export(os.path.join(OUT,'NoniPogo.fbx'),PG)
for c in POSES: clip(*c)                                                                      # reference poses live in the .blend only
arm.animation_data.action=bpy.data.actions['Ride']; sc.frame_set(0)
bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H,'Noni.blend')); print('SAVED',os.path.getsize(os.path.join(OUT,'Noni.fbx'))//1024,'KB')

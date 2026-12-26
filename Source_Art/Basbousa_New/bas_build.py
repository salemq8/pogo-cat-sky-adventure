"""Basbousa (rework), step 8: final meshes, skeleton, expressions, accessories, animation clips and pogo stick -> Basbousa.blend, Basbousa.fbx, BasbousaPogo.fbx"""
import bpy, numpy as np, os, json, math, sys
from mathutils import Vector, Matrix, Quaternion
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); B=lambda n:os.path.join(H,'build',n); OUT=sys.argv[sys.argv.index('--')+1]
import bas_gear as K
D=np.load(B('model.npz')); UV=np.load(B('uv.npz')); FC=np.load(B('face.npz')); names=json.loads(str(D['names'])); BN=json.loads(str(D['bones'])); BL=list(BN); dn=np.zeros(3)
SHAPES=('BlinkL','BlinkR','Happy','Wide','Smile','Open')
K.reset(); sc=bpy.context.scene; sc.render.fps=30
ad=bpy.data.armatures.new('BasbousaRig'); arm=bpy.data.objects.new('BasbousaRig',ad); sc.collection.objects.link(arm); bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
for n,(a,b,p) in BN.items():
    e=ad.edit_bones.new(n); e.head=a; e.tail=b; e.use_connect=False
    if p: e.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
IM={}
def mat(n,img,rough):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); IM[img]=IM.get(img) or bpy.data.images.load(os.path.join(H,'textures',img)); t.image=IM[img]; b=nt.nodes['Principled BSDF']; nt.links.new(t.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.12; return m,t
MB,_=mat('Basbousa_Fur','Basbousa_Color.png',.75); ME={}
for S_ in 'LR':                                                                               # eye.L / eye.R bones slide the iris: sideways = turn, up/down = nod
    m,t=mat('Basbousa_Eye'+S_,'Basbousa_Eyes.png',.15); nt=m.node_tree; mp=nt.nodes.new('ShaderNodeMapping'); tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['UV'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],t.inputs['Vector']); ME[S_]=m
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
            u=D[f'{i}_uv'].copy(); u=u*[MU[2]-MU[0],MU[3]-MU[1]]+[MU[0],MU[1]] if n=='mouth' else u*[.10-.012,.060]+[.426,.930] if n[:3]=='lid' else u*[0,.060]+[.555,.930] if n=='nose' else u*0+[.39,.96] if n in('lip','lowlip','phil') else u*0+[.61,.96] if n in('nosL','nosR') else (u-.5)*[.45,.90]+[.25 if n=='eyeL' else .75,.5] if n[:3]=='eye' else u*0+[.335,.96]
            L.append(np.array([u[x] for f in fs for x in f]))
        V.append(v); Wt.append(D[f'{i}_w']); Q+=[[x+o for x in f] for f in fs]
        for k in SHAPES: S[k].append(D[f'{i}_s_{k}'] if f'{i}_s_{k}' in D else v)
        o+=len(v)
    V=np.concatenate(V); Wt=np.concatenate(Wt); L=np.concatenate(L); me=bpy.data.meshes.new('Bas_'+grp); V=V-dn; S={k:[t-dn for t in v] for k,v in S.items()}; me.from_pydata(V.tolist(),[],Q); me.polygons.foreach_set('use_smooth',[True]*len(Q)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',L.astype(np.float32).ravel()); ob=bpy.data.objects.new('Bas_'+grp,me); sc.collection.objects.link(ob); me.materials.append(ME[grp[-1]] if grp[:3]=='Eye' else MB); objs[grp]=ob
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
gear=K.Mesh(); K.glasses(gear,FC['temple']); K.collar(gear); K.pendant(gear,FC['chest']); objs['Gear']=gear.build('Bas_Gear',arm,.3)
# whiskers, tufts on the ear tips and cheeks
fur=K.Mesh(); V_=lambda a:Vector([float(x) for x in a]); leaf=lambda p,d,l,r,c,bone,bend=(0,0,0),flat=.55:fur.add(*K.tube([V_(p),V_(p)+V_(d)*l*.5+V_(bend)*l*.12,V_(p)+V_(d)*l+V_(bend)*l*.45],[r*.70,r,r*.80,r*.16],seg=9,sub=4,flat=flat,caps=2),c,bone)
for s,N in ((1,'L'),(-1,'R')):
    for W_ in FC['wh'+N]: n_=len(W_); fur.add(*K.tube([V_(p) for p in W_],[.0007+.0012*math.sin(math.pi*min(1,.14+.86*i/(n_-1)))**.7 for i in range(n_)],seg=6,sub=2,caps=2),K.hexc('F3E0D5'),'head')
    tip=V_(BN['eartip.'+N][1]); ax=(tip-V_(BN['ear.'+N][0])).normalized(); wd=Vector((s*.78,.60,0)); wd=(wd-ax*wd.dot(ax)).normalized()
    for o,l,r_,sp in ((-.0070,.027,.0088,-.40),(.0005,.036,.0094,-.02),(.0075,.030,.0086,.36)): p=tip-ax*(.016+abs(o)*.9)+wd*o; leaf(p,(ax+wd*sp).normalized(),l,r_,lambda q,t=tip,a=ax:K.mix(K.hexc('7E6152'),K.hexc('5A453B'),K.sst(-.01,.016,(q-t).dot(a))),'eartip.'+N,wd*sp*.8)
tf=K.Mesh(); hv=objs['Head'].data; HUV=np.empty(len(hv.loops)*2); hv.uv_layers[0].data.foreach_get('uv',HUV); HUV=HUV.reshape(-1,2); LV=np.empty(len(hv.loops),int); hv.loops.foreach_get('vertex_index',LV); HP=np.array([v.co for v in hv.vertices]); hn=[i for i,(g,n,_) in enumerate(names) if n=='head'][0]; nhv=len(D[f'{hn}_v']); tuv=[]
for s,N in ((1,'L'),(-1,'R')):
    tv=FC['tuft'+N]; tf.add([V_(p) for p in tv],[tuple(int(x) for x in q) for q in FC['tuftq'+N]],K.hexc('FFFFFF'),'head')
    for p in tv: j=int(np.argmin(((HP[:nhv]-p)**2).sum(1))); tuv.append(HUV[int(np.flatnonzero(LV==j)[0])])
to=tf.build('Bas_Tufts',arm,.6); objs['Tufts']=to; to.data.materials.clear(); to.data.materials.append(MB); assert len(to.data.vertices)==len(tuv)
for u_ in list(to.data.uv_layers): to.data.uv_layers.remove(u_)
to.data.uv_layers.new(name='UVMap'); lv=[l.vertex_index for l in to.data.loops]; to.data.uv_layers[0].data.foreach_set('uv',np.array([tuv[q] for q in lv],np.float32).ravel())
objs['Fur']=fur.build('Bas_Fur',arm,.6)
PG=[m.build(n,None,.28) for m,n in zip(K.pogo(),('Pogo_Tube','Pogo_Leg','Pogo_Spring'))]
print('TRIS',{k:sum(len(p.vertices)-2 for p in o.data.polygons) for k,o in objs.items()},'pogo',sum(len(p.vertices)-2 for o in PG for p in o.data.polygons))
exec(open(os.path.join(H,'bas_anim.py'),encoding='utf8').read())
os.makedirs(OUT,exist_ok=True); arm.animation_data.action=bpy.data.actions['Ride']; sc.frame_set(0); K.export(os.path.join(OUT,'Basbousa.fbx'),[arm]+list(objs.values()),anim=True); K.export(os.path.join(OUT,'BasbousaPogo.fbx'),PG)
for c in POSES: clip(*c)                                                                      # reference poses live in the .blend only
arm.animation_data.action=bpy.data.actions['Ride']; sc.frame_set(0)
bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H,'Basbousa.blend')); print('SAVED',os.path.getsize(os.path.join(OUT,'Basbousa.fbx'))//1024,'KB')

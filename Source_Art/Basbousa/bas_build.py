"""Basbousa, step 8: final meshes, skeleton, expressions, animation clips and pogo stick -> Basbousa.blend, Basbousa.fbx, BasbousaPogo.fbx"""
import bpy, numpy as np, os, json, math, sys
from mathutils import Vector, Matrix, Quaternion
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); B=lambda n:os.path.join(H,'build',n); OUT=sys.argv[sys.argv.index('--')+1]
import bas_gear as K
D=np.load(B('model.npz')); UV=np.load(B('uv.npz')); FC=np.load(B('face.npz')); names=json.loads(str(D['names'])); BN=json.loads(str(D['bones'])); BL=list(BN); SHAPES=('BlinkL','BlinkR','Happy','Wide','Smile','Open')
K.reset(); sc=bpy.context.scene; sc.render.fps=30
ad=bpy.data.armatures.new('BasbousaRig'); arm=bpy.data.objects.new('BasbousaRig',ad); sc.collection.objects.link(arm); bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
for n,(a,b,p) in BN.items():
    e=ad.edit_bones.new(n); e.head=a; e.tail=b; e.use_connect=False
    if p: e.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
IM={}
def mat(n,img,rough):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); IM[img]=IM.get(img) or bpy.data.images.load(os.path.join(H,'textures',img)); t.image=IM[img]; b=nt.nodes['Principled BSDF']; nt.links.new(t.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; return m,t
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
        if f'{i}_luv' in UV: L.append(UV[f'{i}_luv'])
        else:
            u=D[f'{i}_uv'].copy(); u=u*[MU[2]-MU[0],MU[3]-MU[1]]+[MU[0],MU[1]] if n=='mouth' else u*0+[.39,.96] if n in('lip','phil') else (u-.5)*[.34,.70]+[.25 if n=='eyeL' else .75,.5] if n[:3]=='eye' else u*0+[.34,.96]
            L.append(np.array([u[x] for f in fs for x in f]))
        V.append(v); Wt.append(D[f'{i}_w']); Q+=[[x+o for x in f] for f in fs]
        for k in SHAPES: S[k].append(D[f'{i}_s_{k}'] if f'{i}_s_{k}' in D else v)
        o+=len(v)
    V=np.concatenate(V); Wt=np.concatenate(Wt); L=np.concatenate(L); me=bpy.data.meshes.new('Bas_'+grp); me.from_pydata(V.tolist(),[],Q); me.polygons.foreach_set('use_smooth',[True]*len(Q)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',L.astype(np.float32).ravel()); ob=bpy.data.objects.new('Bas_'+grp,me); sc.collection.objects.link(ob); me.materials.append(ME[grp[-1]] if grp[:3]=='Eye' else MB); objs[grp]=ob
    for j in np.flatnonzero(Wt.max(0)>.002):
        vg=ob.vertex_groups.new(name=BL[j]); w=Wt[:,j]
        for x in np.flatnonzero(w>.002): vg.add([int(x)],float(w[x]),'REPLACE')
    ob.parent=arm; md=ob.modifiers.new('Armature','ARMATURE'); md.object=arm
    if grp!='Body':
        ob.shape_key_add(name='Basis')
        for k in SHAPES:
            t=np.concatenate(S[k])
            if np.abs(t-V).max()>1e-5: kb=ob.shape_key_add(name=k); kb.data.foreach_set('co',t.astype(np.float32).ravel()); kb.value=0
gear=K.Mesh(); K.glasses(gear,FC['temple']); K.collar(gear); K.pendant(gear); objs['Gear']=gear.build('Bas_Gear',arm,.3)
# whiskers, nose and the little fur tufts on cheeks and ear tips
fur=K.Mesh(); Vc=lambda a:Vector([float(x) for x in a])
for s,N in ((1,'L'),(-1,'R')):
    for i,(dx,dz,bend) in enumerate(((.200,.030,.020),(.215,-.004,.012),(.195,-.042,.0),(.150,-.075,-.012))):
        a=Vc(FC['wh'+N][i]); fur.add(*K.tube([a,a+Vector((s*dx*.33,-.026,dz*.45+bend)),a+Vector((s*dx*.70,-.014,dz*.85+bend*.6)),a+Vector((s*dx,.022,dz*1.25-.012))],[.0024,.0021,.0016,.0006],seg=7,sub=5,caps=2),K.hexc('F6E9DF'),'head')
    base,tip,ax=Vc(BN['ear.'+N][0]),Vc(BN['eartip.'+N][1]),(Vc(BN['eartip.'+N][1])-Vc(BN['ear.'+N][0])).normalized()
    for dx,l,r in ((-.011,.036,.0070),(0,.047,.0080),(.011,.038,.0070)): p=tip-ax*.018+Vector((s*dx*.6,0,0)); fur.add(*K.tube([p,p+ax*l*.55+Vector((s*dx*.6,0,0)),p+ax*l+Vector((s*dx*1.7,.002,0))],[r,r*.75,.0008],seg=8,sub=4,flat=.6,caps=2),K.mix(K.FURD,K.FUR,.25),f'eartip.{N}')
    for z,l,up in ((1.322,.017,-.004),(1.288,.021,-.012),(1.254,.022,-.018),(1.222,.019,-.020)):
        r0=.226 if z>1.26 else .218; p=Vector((s*(r0-.014),.045,z)); fur.add(*K.tube([p,p+Vector((s*l*.62,.010,up*.4)),p+Vector((s*(l+.004),.026,up))],[.0175,.0120,.0010],seg=9,sub=4,flat=.55,caps=2),K.mix(K.FUR,K.FURL,.25),'head')
def nose(v): v=v.copy(); v.x*=1+.55*v.z; v.z*=.92; return v
p=Vc(FC['nose'][0]); fur.add(*K.ellipsoid(p,(.0265,.0130,.0170),seg=26,rings=18,shape=nose),lambda q:K.mix(K.hexc('A5594F'),K.hexc('D08B7F'),K.sst(.004,.013,q.z-p.z)*.75),'head'); objs['Fur']=fur.build('Bas_Fur',arm,.6)
PG=[m.build(n,None,.3) for m,n in zip(K.pogo(),('Pogo_Tube','Pogo_Leg','Pogo_Spring'))]
print('TRIS',{k:sum(len(p.vertices)-2 for p in o.data.polygons) for k,o in objs.items()},'pogo',sum(len(p.vertices)-2 for o in PG for p in o.data.polygons))
exec(open(os.path.join(H,'bas_anim.py'),encoding='utf8').read())
os.makedirs(OUT,exist_ok=True); arm.animation_data.action=bpy.data.actions['Ride']; sc.frame_set(0); K.export(os.path.join(OUT,'Basbousa.fbx'),[arm]+list(objs.values()),anim=True); K.export(os.path.join(OUT,'BasbousaPogo.fbx'),PG)
bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H,'Basbousa.blend')); print('SAVED',os.path.getsize(os.path.join(OUT,'Basbousa.fbx'))//1024,'KB')

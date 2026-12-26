"""Dhari, step 7: final meshes, skeleton, expressions and animation clips -> Dhari.blend + Dhari.fbx"""
import bpy, numpy as np, os, json, math, sys
from mathutils import Vector, Matrix, Quaternion
H=os.path.dirname(os.path.abspath(__file__)); B=lambda n:os.path.join(H,'build',n); FBX=sys.argv[sys.argv.index('--')+1]
D=np.load(B('model.npz')); UV=np.load(B('uv.npz')); names=json.loads(str(D['names'])); BN=json.loads(str(D['bones'])); BL=list(BN); SHAPES=('Blink','Happy','Smile','Open','BrowUp','Wide')
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=30
# ---------------------------------------------------------------- skeleton
ad=bpy.data.armatures.new('DhariRig'); arm=bpy.data.objects.new('DhariRig',ad); sc.collection.objects.link(arm); bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
for n,(a,b,p) in BN.items():
    e=ad.edit_bones.new(n); e.head=a; e.tail=b; e.use_connect=False
    if p: e.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
# ---------------------------------------------------------------- meshes
def mat(n,img,rough):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(H,'textures',img)); b=nt.nodes['Principled BSDF']; nt.links.new(t.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; return m
MB,ME=mat('Dhari_Skin_Cloth','Dhari_Color.png',.72),mat('Dhari_Eyes','Dhari_Eyes.png',.18); MU=(.004,.924,.300,.996); objs={}
for grp in ('Body','Head','Eyes'):
    V=[];Q=[];L=[];Wt=[];S={k:[] for k in SHAPES}; o=0
    for i,(g,n,sh) in enumerate(names):
        if g!=grp: continue
        v=D[f'{i}_v']; q=D[f'{i}_q']; fs=[[x for x in f if x>=0] for f in q.tolist()]
        if f'{i}_luv' in UV: L.append(UV[f'{i}_luv'])
        else:
            u=D[f'{i}_uv'].copy()
            if n=='mouth': u=u*[MU[2]-MU[0],MU[3]-MU[1]]+[MU[0],MU[1]]
            elif n[:4]=='lash': u=u*0+[.34,.96]
            elif n[:4] in('brow','must'): u=u*0+[.39,.96]
            else: u=(u-.5)*[.34,.70]+[.25 if n=='eyeL' else .75,.5]
            L.append(np.array([u[x] for f in fs for x in f]))
        V.append(v); Wt.append(D[f'{i}_w']); Q+=[[x+o for x in f] for f in fs]
        for k in SHAPES: S[k].append(D[f'{i}_s_{k}'] if f'{i}_s_{k}' in D else v)
        o+=len(v)
    V=np.concatenate(V); Wt=np.concatenate(Wt); L=np.concatenate(L); me=bpy.data.meshes.new('Dhari_'+grp); me.from_pydata(V.tolist(),[],Q); me.polygons.foreach_set('use_smooth',[True]*len(Q)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',L.astype(np.float32).ravel()); ob=bpy.data.objects.new('Dhari_'+grp,me); sc.collection.objects.link(ob); me.materials.append(ME if grp=='Eyes' else MB); objs[grp]=ob
    for j in np.flatnonzero(Wt.max(0)>.002):
        vg=ob.vertex_groups.new(name=BL[j]); w=Wt[:,j]
        for x in np.flatnonzero(w>.002): vg.add([int(x)],float(w[x]),'REPLACE')
    ob.parent=arm; md=ob.modifiers.new('Armature','ARMATURE'); md.object=arm
    if grp!='Body':
        ob.shape_key_add(name='Basis')
        for k in SHAPES:
            t=np.concatenate(S[k])
            if np.abs(t-V).max()>1e-5: kb=ob.shape_key_add(name=k); kb.data.foreach_set('co',t.astype(np.float32).ravel()); kb.value=0
print('TRIS',{k:sum(len(p.vertices)-2 for p in o.data.polygons) for k,o in objs.items()})
# ---------------------------------------------------------------- posing: shared by all three (../Human/pose.py)
sys.path.insert(0,os.path.join(H,'..','Human')); exec(compile(open(os.path.join(H,'..','Human','pose.py'),encoding='utf8').read(),'pose.py','exec'))
# ---- targets of one arm: wrist, elbow pole, finger direction, back of the hand, hand shape, shrug, shoulder forward
FOLD={'.R':dict(wrist=(-.050,-.352,.880),pole=(-.85,.05,-.70),finger=(.95,-.06,.16),back=(-.04,-.98,.10),hand=('flat','cup',.35),shrug=2,fwd=20,size=1.10),      # lies underneath, fingers under the other arm
      '.L':dict(wrist=(.075,-.420,.960),pole=(.85,.05,-.70),finger=(-.93,.18,-.30),back=(-.10,-.95,.24),hand=('cup','hold',.45),shrug=4,fwd=26,size=1.10)}            # lies on top, his hand holds the other arm
def fists(S_,out=0,up=0): s=1 if S_=='.L' else -1; return dict(wrist=(s*(.500+out),-.110,1.470+up),pole=(s*1,-.10,-.75),finger=(s*.03,-.14,1),back=(s*.35,.93,.10),hand=('fist','fist',0),shrug=14,fwd=4,size=1.06)
def claps(S_,o): s=1 if S_=='.L' else -1; return dict(wrist=(s*(.046+.115*o),-.415,1.000-.012*o),pole=(s*.85,.10,-.90),finger=(-s*(.06-.12*o),-.58,.81),back=(s*1,-.10*o,.02),hand=('flat','flat',0),shrug=4,fwd=20,size=1.06)
def spring(S_): s=1 if S_=='.L' else -1; return dict(wrist=(s*.445,-.290,1.135),pole=(s*.7,.35,-.85),finger=(s*.22,-.42,.88),back=(-s*.12,.90,.40),hand=('open','open',0),shrug=10,fwd=8,size=1.04)
def palm(x=0,z=0): return dict(wrist=(-.225+x,-.512,1.290+z),pole=(-.95,.05,-.60),finger=(.80,-.10,.59),back=(-.16,-.98,-.04),hand=('flat','cup',.60),shrug=16,fwd=32,size=1.12)      # rests on the forehead, never in it (Human/touch.py)
def put(p,S_,a,b=None,k=0):
    """arm pose a, or a blend towards pose b"""
    h=HS.shape(*a['hand'])
    if b is not None:
        h=HS.shape(h,HS.shape(*b['hand']),k); a={n:(mixv(a[n],b[n],k) if isinstance(a[n],tuple) else a[n]+(b[n]-a[n])*k) for n in a if n!='hand'}
    a={n:v for n,v in a.items() if n!='hand'}; p.arm(S_,hand=h,**a)
def lift(a,z=0,y=0): a=dict(a); w=a['wrist']; a['wrist']=(w[0],w[1]+y,w[2]+z); return a
def proud(p,t,lean=1,nod=0):
    """his signature: arms crossed, chest out, head a little tilted"""
    b=S(2*t); p.loc=Vector((-.014*lean+.005*S(t),.004,-.005+.003*b)); p.turn('pelvis',y=-2.2*lean+.5*S(t),x=-1); p.turn('spine',y=1.6*lean-.6*S(t),x=-2+.5*b); p.turn('chest',x=-3.0-1.3*b,y=1.2*lean); p.turn('neck',x=1.0*b+2+.35*nod,y=2*lean); p.turn('head',y=5.0*lean+.8*S(t),x=-2+nod,z=1.2*S(t)); breathe(p,2*t,.8)
    z=.0035*b; put(p,'.R',lift(FOLD['.R'],z,-.002*b)); put(p,'.L',lift(FOLD['.L'],z*1.15,-.002*b))
def idle(p,t): proud(p,t); p.legs()
def tap(p,t):
    """impatient but friendly: the toes of one foot beat time"""
    k=max(0,S(4*t))**.7; proud(p,t,-1,1.5*k); p.legs(toe=(0,-17*k))
def nod(p,t):
    """small encouraging nod, arms stay crossed (one shot)"""
    u=t/(2*math.pi); n=13*S(math.pi*min(1,u/.42))**2+8*S(math.pi*max(0,min(1,(u-.46)/.40)))**2; proud(p,t*0,1,n-2.5*S(math.pi*u)); p.turn('chest',x=-3.0+.10*n,y=1.2); put(p,'.R',FOLD['.R']); put(p,'.L',FOLD['.L']); p.legs()
def cheer(p,t):
    """one shot: ducks, throws both fists up with a hop, pumps them once more"""
    u=t/(2*math.pi); dip=S(math.pi*min(1,u/.24)) if u<.24 else 0; q=(u-.20)/.30; air=4*q*(1-q) if 0<q<1 else 0; land=S(math.pi*(u-.50)/.18) if .50<u<.68 else 0; pump=S(math.pi*(u-.64)/.30) if .64<u<.94 else 0; up=ease((u-.07)/.20)
    p.loc=Vector((0,-.004,-.070*dip+.165*air-.055*land+.022*pump)); cr=70*(dip*.070+land*.055); p.turn('pelvis',x=cr*.9); p.turn('spine',x=cr*.8-4*up*(1-dip)); p.turn('chest',x=cr*.6-6*up-2*pump); p.turn('neck',x=-2*up); p.turn('head',x=-cr*1.2-7*up-3*pump,y=4*S(2*t)*up)
    for S_ in ('.R','.L'):
        g=fists(S_,-.02*land,.045*(air+pump)-.055*land); m=claps(S_,.9); m['wrist']=(m['wrist'][0]*2.1,-.455,1.075); k=up; put(p,S_,FOLD[S_],m,ease(k*2)) if k<.5 else put(p,S_,m,g,ease(k*2-1))
    l=max(0,.165*air); p.legs((l*.95,l*.70),0,(26*air,20*air))
def clap(p,t):
    o=(1+C(t))/2; p.loc=Vector((0,0,-.010+.006*o)); p.turn('pelvis',x=1); p.turn('spine',x=1.5); p.turn('chest',x=-2+1.5*o); p.turn('neck',x=1); p.turn('head',x=-3+2.5*o,y=3); put(p,'.R',claps('.R',o)); put(p,'.L',claps('.L',o)); p.legs()
def palmed(p,t,k=1,sh=1):
    """hand on the forehead, the other arm stays folded under it"""
    w=S(t)*sh; p.loc=Vector((-.006,-.004,-.016)); p.turn('pelvis',x=1); p.turn('spine',x=4,y=-1.5); p.turn('chest',x=5,y=-2,z=2); p.turn('neck',x=5,z=2*w,y=-2); p.turn('head',x=9,z=5*w,y=-5); put(p,'.R',palm(.010*w,0)); put(p,'.L',lift(FOLD['.L'],-.046,.012)); p.legs()
def oops(p,t):
    """one shot: jumps back with open hands, then the hand lands on the forehead"""
    u=t/(2*math.pi); a=ease(u/.16); b=ease((u-.44)/.34); j=S(math.pi*min(1,u/.26)) if u<.26 else 0; f=a*(1-b); sl=1+.10*S(math.pi*max(0,min(1,(u-.74)/.26)))
    p.loc=Vector((-.006*b,.020*f-.004*b,.030*j-.016*b*sl)); p.turn('pelvis',x=-2*f+1*b); p.turn('spine',x=-5*f+4*b,y=-1.5*b); p.turn('chest',x=-6*f+5*b*sl,y=-2*b,z=2*b); p.turn('neck',x=-3*f+5*b,y=-2*b); p.turn('head',x=-5*f+9*b*sl,y=-5*b)
    if b<=0: put(p,'.R',FOLD['.R'],spring('.R'),a); put(p,'.L',FOLD['.L'],spring('.L'),a)
    else: put(p,'.R',spring('.R'),palm(),b); put(p,'.L',spring('.L'),lift(FOLD['.L'],-.046,.012),b)
    l=max(0,.030*j); p.legs((l,l),0,(8*j,8*j))
clip('Idle',120,idle,3); clip('Tap',60,tap); clip('Nod',34,nod,1); clip('Cheer',42,cheer,1); clip('Clap',12,clap,1); clip('Oops',34,oops,1); clip('Palm',48,palmed)
exec(compile(open(os.path.join(H,'..','Human','drive.py'),encoding='utf8').read(),'drive.py','exec'))
# ---------------------------------------------------------------- light version for the distance
src=[objs['Body'],objs['Head']]; cp=[]
for o in src:
    c=o.copy(); c.data=o.data.copy(); sc.collection.objects.link(c); c.modifiers.clear()
    if c.data.shape_keys: c.shape_key_clear()
    cp.append(c)
bpy.ops.object.select_all(action='DESELECT'); [c.select_set(True) for c in cp]; bpy.context.view_layer.objects.active=cp[0]; bpy.ops.object.join(); far=cp[0]; far.name='Dhari_Far'; far.data.name='Dhari_Far'; keep=far.vertex_groups.new(name='keep'); gi={g.index for g in far.vertex_groups if g.name.startswith(('hand','index','middle','ring','pinky','thumb','wrist','elbow','lowerarm'))}
for v in far.data.vertices: keep.add([v.index],1-min(1,sum(g.weight for g in v.groups if g.group in gi)),'REPLACE')   # hands and forearms keep their shape
m=far.modifiers.new('d','DECIMATE'); m.ratio=.45; m.vertex_group='keep'; m.vertex_group_factor=1; m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='d'); far.vertex_groups.remove(far.vertex_groups['keep']); far.parent=arm; md=far.modifiers.new('Armature','ARMATURE'); md.object=arm; objs['Far']=far; print('TRIS far',len(far.data.polygons))
arm.animation_data.action=bpy.data.actions['Idle']; sc.frame_set(0)
bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); [o.select_set(True) for o in objs.values()]; bpy.context.view_layer.objects.active=arm; os.makedirs(os.path.dirname(FBX),exist_ok=True)
bpy.ops.export_scene.fbx(filepath=FBX,use_selection=True,object_types={'ARMATURE','MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',bake_space_transform=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=0.0,armature_nodetype='NULL')
far.hide_set(True); far.hide_render=True; bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H,'Dhari.blend')); print('SAVED',os.path.getsize(FBX)//1024,'KB fbx')

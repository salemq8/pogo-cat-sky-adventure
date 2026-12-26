"""Fast clay check in one Blender: blender -b --python clay.py -- TAG "view view ..." out_prefix [head|body|all] [parts to leave out]
Every view has the frame of the reference turnaround (S = 3.8 mm per pixel), so the pictures can be laid over the drawings.  Views: 000 045 090 ... 315, T (front, T-pose scale), top"""
import bpy, numpy as np, os, sys, math
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__)); a=sys.argv[sys.argv.index('--')+1:]; tag,views,out=a[:3]; mode=a[3] if len(a)>3 else 'all'; skip=a[4].split(',') if len(a)>4 else []; D=np.load(os.path.join(H,'build',f'parts{tag if tag!="-" else ""}.npz')); S=.0038
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; COL=dict(head=(.80,.49,.29),sweater=(.63,.52,.44),trousers=(.30,.25,.23),hand=(.80,.49,.29),shoe=(.90,.77,.63),base=(.10,.08,.07),locks=(.20,.16,.15),wreath=(.95,.60,.20))
sys.path.insert(0,H); os.environ.setdefault('ARMDEG','40')
def paint(o,c):
    a=o.data.color_attributes.new('c','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.asarray(c,np.float32).ravel())
def add(n,v,t,c):
    me=bpy.data.meshes.new(n); me.from_pydata(v.tolist(),[],t.tolist()); me.polygons.foreach_set('use_smooth',[True]*len(t)); o=bpy.data.objects.new(n,me); o.color=(*c,1); sc.collection.objects.link(o); return o
def arm2w(q,s):
    an=math.radians(float(os.environ['ARMDEG'])); c,sn=math.cos(an),math.sin(an); v=np.stack([q[:,0]*c+q[:,2]*sn,q[:,1],-q[:,0]*sn+q[:,2]*c],1)+np.array([.2030,-.0020,.9900]); return v*[s,1,1]
for k in D.files:
    if not k.endswith('_v') or k[:-2] in skip: continue
    n=k[:-2]; v,t=D[k],D[n+'_t']
    if n in ('hand','shoe'):
        for s in (1,-1): add(n+str(s),arm2w(v,s) if n=='hand' else v*[s,1,1],t if s>0 else t[:,::-1],COL[n])
    else:
        o=add(n,v,t,COL.get(n,(.7,.7,.7)))
        if n=='head' and 'head_m' in D.files: k=np.clip(D['head_m']/.006+.5,0,1)[:,None]; paint(o,np.concatenate([np.array(COL['head'])*(1-k)+np.array([.075,.058,.052])*k,np.ones((len(v),1))],1))
for f in ('hair','wreath'):
    p=os.path.join(H,'build',f+'.npz')
    if os.path.exists(p) and f not in skip:
        z=np.load(p)
        for k in z.files:
            if not k.endswith('_v') or k[:-2] in skip or (k=='flower_v' and mode!='prop'): continue
            me=bpy.data.meshes.new(k); me.from_pydata(z[k].tolist(),[],[[x for x in f_ if x>=0] for f_ in z[k[:-2]+'_q'].tolist()]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new(k[:-2],me); o.color=(*COL.get(k[:-2],(.2,.16,.15)),1); sc.collection.objects.link(o)
            if k[:-2]+'_c' in z.files: c=z[k[:-2]+'_c']; paint(o,np.concatenate([np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4),np.ones((len(c),1))],1))
p=os.path.join(H,'build','face.npz'); EX=os.environ.get('FACE','')
if os.path.exists(p) and 'face' not in skip:
    z=np.load(p)
    for n in [k[:-2] for k in z.files if k.endswith('_v')]:
        v=z[f'{n}_{EX}'] if f'{n}_{EX}' in z.files else z[n+'_v']; me=bpy.data.meshes.new(n); me.from_pydata(v.tolist(),[],[[x for x in f_ if x>=0] for f_ in z[n+'_q'].tolist()]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); uv=z[n+'_uv']; c=np.tile([.02,.013,.011,1.],(len(v),1))
        if n[:3]=='eye':
            s_=1 if n[-1]=='L' else -1; X=384-s_*(uv[:,0]-.5)*480; Y=518-(uv[:,1]-.5)*480; r=np.hypot(X-419,Y-521); c[:,:3]=np.where((r<56)[:,None],[.01,.007,.006],np.where((r<112)[:,None],[.10,.045,.022],np.where((r<127)[:,None],[.01,.007,.006],[.95,.86,.75])))
        if n=='mouth': i=z['mouth_in']; X=330+uv[:,0]*743; Y=1105-uv[:,1]*240; t=(np.abs(X-701.5)<282-np.maximum(0,Y-905)*.05)&(((X-701.5)/300)**2+((Y-900)/182)**2<1)&(Y>886); c[:,:3]=np.where((t&~i)[:,None],[.98,.88,.78],[.05,.013,.007])
        paint(o,c)
sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='VERTEX'; sh.show_cavity=os.environ.get('CAV','1')=='1'; sh.cavity_type='BOTH'; sh.cavity_ridge_factor=.6; sh.cavity_valley_factor=1.2; sh.show_shadows=False; sc.view_settings.view_transform='Standard'; w=bpy.data.worlds.new('w'); sc.world=w; sh.background_type='VIEWPORT'; sh.background_color=(1,.98,.95); sc.display.render_aa='8'
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); [paint(o,np.tile(list(o.color),(len(o.data.vertices),1))) for o in bpy.data.objects if o.type=='MESH' and not o.data.color_attributes]; sc.collection.objects.link(co); sc.camera=co; cam.type='ORTHO'; W=dict(head=(210,215,6),body=(230,315,4),all=(260,510,3),prop=(90,90,9))[mode]; cy=dict(head=107.5,body=352.5,all=255,prop=497.5-.05/.0038)[mode]
for v in views.split():
    if v=='top': d=Vector((0,0,1)); up=Vector((0,1,0)); w_,h_,z_,s_,c_=250,350,4,.003082,Vector((0,-.02,1.4)); cx=0
    elif v=='bottom': d=Vector((0,0,-1)); up=Vector((0,1,0)); w_,h_,z_,s_,c_=250,350,4,.003082,Vector((0,-.02,1.4))
    else:
        an=math.radians(float(v)); d=Vector((-math.sin(an),-math.cos(an),0)); up=Vector((0,0,1)); w_,h_,z_=W; s_=S; c_=Vector((0,0,(497.5-cy)*S))
    sc.render.resolution_x,sc.render.resolution_y=w_*z_,h_*z_; cam.ortho_scale=max(w_,h_)*s_; co.location=c_+d*6; z=d; x=up.cross(z).normalized(); y=z.cross(x)
    from mathutils import Matrix
    co.matrix_world=Matrix.Translation(co.location)@Matrix((x,y,z)).transposed().to_4x4(); sc.render.filepath=f'{out}_{v}.png'; bpy.ops.render.render(write_still=True)
print('CLAY done',views)

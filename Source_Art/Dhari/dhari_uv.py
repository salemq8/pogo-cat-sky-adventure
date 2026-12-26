"""Dhari, step 5: one texture atlas for everything except the eyes. The mouth keeps its own corner."""
import bpy, numpy as np, os, json, math
H=os.path.dirname(os.path.abspath(__file__)); D=np.load(os.path.join(H,'build','model.npz')); names=json.loads(str(D['names'])); out={}
bpy.ops.wm.read_factory_settings(use_empty=True); obs=[]
for i,(g,n,_) in enumerate(names):
    if g=='Eyes' or n=='mouth' or n[:4] in('lash','brow','must'): continue
    q=D[f'{i}_q']; me=bpy.data.meshes.new(n); me.from_pydata(D[f'{i}_v'].tolist(),[],[[x for x in f if x>=0] for f in q.tolist()]); o=bpy.data.objects.new(f'{i:02d}',me); bpy.context.scene.collection.objects.link(o); me.uv_layers.new(name='UVMap'); obs.append((i,n,o))
def active(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
for i,n,o in obs:
    active(o); me=o.data; reg=np.zeros(len(me.polygons),int)
    if n=='tee':                                                                  # sleeves apart from the body, so no island folds over itself
        c=np.array([p.center for p in me.polygons]); a=math.radians(20)
        for r,sd in ((1,1),(2,-1)): x=c[:,0]*sd-.260; z=c[:,2]-1.106; ax=x*math.cos(a)-z*math.sin(a); rr=np.hypot(c[:,1]-.005,x*math.sin(a)+z*math.cos(a)); reg[(ax>.075)&(rr<.155)]=r
    for r in range(reg.max()+1):
        me.polygons.foreach_set('select',(reg==r).tolist()); me.update(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.uv.smart_project(angle_limit=math.radians(62 if n not in ('head','beard') else 75),island_margin=0,area_weight=.6,correct_aspect=True,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    # same texel density everywhere, the face gets 1.9x
    me=o.data; uv=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); A=a=0
    for p in me.polygons: l=list(p.loop_indices); x=uv[l]; a+=.5*abs(np.dot(x[:,0],np.roll(x[:,1],1))-np.dot(x[:,1],np.roll(x[:,0],1))); A+=p.area
    uv*=math.sqrt(A/a)*{'head':2.0,'hair':.66,'beard':.95,'tee':.95,'handL':.9,'handR':.9,'trousers':.8,'sneakerL':1.15,'sneakerR':1.15}.get(n,1.0); me.uv_layers[0].data.foreach_set('uv',uv.ravel())
for i,n,o in obs: o['id']=i; a=o.data.attributes.new('pid','INT','FACE'); a.data.foreach_set('value',[i]*len(o.data.polygons)); 
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for _,_,o in obs]; bpy.context.view_layer.objects.active=obs[0][2]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.0022,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
for i,n,o in obs:
    me=o.data; uv=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); uv=uv*[1,.92]; out[f'{i}_luv']=uv.astype(np.float32); print(n,uv.min(0),uv.max(0))
np.savez(os.path.join(H,'build','uv.npz'),**out)

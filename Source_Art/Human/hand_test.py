"""py -3.12 hand_test.py sculpt          -> build/hand_raw.npz
blender -b --python hand_test.py -- out.png   -> remesh, weights and the named shapes from five sides"""
import sys, os, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import hand as HA, hands as HS
F=np.float32
if 'sculpt' in sys.argv:
    from skimage.measure import marching_cubes
    lo,hi,h=(-.12,-.17,-.11),(.27,.12,.10),.0028; ax=[np.arange(a,b+h,h,dtype=F) for a,b in zip(lo,hi)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1); fore=lambda q:HA.cone(q,(-.30,0,0),(-.02,0,0),.088,.060); d=np.maximum(HA.shape(P,fore),-.11-P[...,0]); v,t,_,_=marching_cubes(d,0,spacing=(h,)*3); v+=np.array(lo); np.savez(os.path.join(H,'build','parts.npz'),hand_v=v.astype(F),hand_t=t[:,::-1].astype(np.int32)); print('raw',len(t)); sys.exit()
import bpy, math
from mathutils import Vector, Matrix
out=sys.argv[sys.argv.index('--')+1]; D=np.load(os.path.join(H,'build','quad_hand.npz')); v=D['v'].astype(float); q=D['q']
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; W=HA.weights(v)
e=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,3]],q[:,[3,0]]]); e=e[(e>=0).all(1)]; e=np.concatenate([e,e[:,::-1]]); n=np.bincount(e[:,0],minlength=len(v))[:,None]
for _ in range(2): a=np.zeros_like(W); np.add.at(a,e[:,0],W[e[:,1]]); W=.5*W+.5*a/n
o_=np.argsort(-W,1)[:,4:]; np.put_along_axis(W,o_,0,1); W/=W.sum(1,keepdims=True)
def rot(ax,g): return np.array(Matrix.Rotation(math.radians(g),3,Vector(ax)))
def swing(a,b): return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())
def skin(sh):
    S=HS.shape(sh); T=[(np.eye(3),np.zeros(3))]
    for i,nm in enumerate(HA.NAMES):
        p=HA.joints(nm); M=np.eye(3); c=np.zeros(3); a=HA.FING[nm][1]; M=rot((0,0,1),S['spread']*(i-1.5)); pos=p[0]
        for k in range(3):
            lat=rot((0,0,1),a*.55)@np.array([0,1,0]); M=M@rot(lat,S['curl'][i][k]-HA.REST[k]); T.append((M,pos-M@p[k])); pos=M@(p[k+1]-p[k])+pos if k<2 else pos
    p=HA.joints('thumb'); pos=p[0]; M=np.eye(3)
    for k in range(3):
        d=np.array(S['thumb'][k],float); d/=np.linalg.norm(d); r=(p[k+1]-p[k]); M=swing(M@r,d)@M; T.append((M,pos-M@p[k])); pos=pos+M@r
    r=np.zeros_like(v)
    for j,(M,t) in enumerate(T): r+=W[:,j:j+1]*(v@M.T+t)
    return r
m=bpy.data.materials.new('m'); m.diffuse_color=(.94,.52,.24,1); fs=[[x for x in f if x>=0] for f in q.tolist()]; names=['rest','relax','open','flat','fist','thumb','grip']; VW=[(0,0,1),(0,0,-1),(0,-1,.15),(1,-.6,.3),(.5,1,.4)]
for i,nm in enumerate(names):
    p=skin(nm)
    for j,d in enumerate(VW):
        d=Vector(d).normalized(); up=Vector((1,0,0)) if abs(d.x)<.6 else Vector((0,0,1)); z=d; x=up.cross(z).normalized(); y=z.cross(x); R=np.array([x,y,z]); me=bpy.data.meshes.new('h'); pp=(p-[.07,-.01,0])@R.T+[j*.33,-i*.36,0]; me.from_pydata(pp.tolist(),[],fs); me.polygons.foreach_set('use_smooth',[True]*len(fs)); me.materials.append(m); o=bpy.data.objects.new('h',me); sc.collection.objects.link(o)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.type='ORTHO'; w,h=len(VW)*.33,len(names)*.36; cam.ortho_scale=max(w,h); co.location=(w/2-.165,-h/2+.165,3); sc.render.resolution_x,sc.render.resolution_y=int(w/max(w,h)*1900),int(h/max(w,h)*1900)
sc.render.engine='BLENDER_WORKBENCH'; s=sc.display.shading; s.light='STUDIO'; s.color_type='MATERIAL'; s.show_cavity=True; s.cavity_type='BOTH'; s.show_shadows=False; sc.view_settings.view_transform='Standard'; sc.render.filepath=out; bpy.ops.render.render(write_still=True); print('faces',len(fs),'max infl',(W>0).sum(1).max())

"""Dahoom, step 5: two texture atlases (blender -b --python dah_uv.py). Body: sweater, joggers, hands, shoes. Head: skin and scalp as islands, every lock of hair as a straight strip, the face patches in a row on top."""
import bpy, numpy as np, os, json, math
H=os.path.dirname(os.path.abspath(__file__)); D=np.load(os.path.join(H,'build','model.npz')); names=json.loads(str(D['names'])); out={}; HR=np.load(os.path.join(H,'build','hair.npz')); LM=np.load(os.path.join(H,'build','locks_map.npz')); PT=np.load(os.path.join(H,'build','parts.npz')); N=2048; HY,LY=.660,.872
bpy.ops.wm.read_factory_settings(use_empty=True)
def active(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def getuv(me): uv=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uv); return uv.reshape(-1,2)
def area(me,uv,sel):
    A=a=0
    for p in me.polygons:
        if sel[p.index]: x=uv[list(p.loop_indices)]; a+=.5*abs(np.dot(x[:,0],np.roll(x[:,1],1))-np.dot(x[:,1],np.roll(x[:,0],1))); A+=p.area
    return A,a
DENS={'sweater':1.0,'handL':1.05,'handR':1.05,'trousers':.80,'shoeL':1.12,'shoeR':1.12}
def island(group,sy,margin):
    obs=[]
    for i,(g,n,_) in enumerate(names):
        if g!=group or n[:4] in('lash','brow','cuff','flap') or n in('must','mouth','locks','hem','collar'): continue
        q=D[f'{i}_q']; me=bpy.data.meshes.new(n); me.from_pydata(D[f'{i}_v'].tolist(),[],[[x for x in f if x>=0] for f in q.tolist()]); o=bpy.data.objects.new(f'{i:02d}',me); bpy.context.scene.collection.objects.link(o); me.uv_layers.new(name='UVMap'); obs.append((i,n,o))
    for i,n,o in obs:
        active(o); me=o.data; c=np.array([p.center for p in me.polygons]); reg=np.zeros(len(c),int); dens=[DENS.get(n,1)]
        if n=='sweater':                                                                # sleeves apart from the body, so no island folds over itself
            a=math.radians(40)
            for r,sd in ((1,1),(2,-1)): x=c[:,0]*sd-.203; z=c[:,2]-.990; ax=x*math.cos(a)-z*math.sin(a); rr=np.hypot(c[:,1]/1.40,x*math.sin(a)+z*math.cos(a)); reg[(ax>.045)&(rr<.125)&(c[:,0]*sd>.14)]=r
            dens*=3
        nz=np.array([p.normal[:] for p in me.polygons])
        if n=='head':                                                             # scalp under the locks | the face as one piece, unrolled round the head | neck and underside of the jaw
            hm=PT['head_m']; hv=PT['head_v']; from mathutils.kdtree import KDTree
            kd=KDTree(len(hv)); [kd.insert(p,j) for j,p in enumerate(hv.tolist())]; kd.balance(); m=np.array([hm[kd.find(p)[1]] for p in c.tolist()]); ph=np.arctan2(c[:,0],-(c[:,1]+.02)); rr=np.hypot(c[:,0],c[:,1]+.016); face=(m<=.014)&(nz[:,2]>-.62)&(np.abs(ph)<1.95)&(c[:,2]>1.084)&((rr>.150)|(c[:,2]>1.20)); rel=c-np.array([0,.070,1.625]); hn=rel@np.array([0,math.sin(math.radians(29)),math.cos(math.radians(29))]); rt=np.hypot(rel[:,0],rel@np.array([0,math.cos(math.radians(29)),-math.sin(math.radians(29))])); cr=(hn>0)&(rt<.262); reg=np.where(cr,3,np.where(face,1,np.where(m>.012,0,2))); dens=[.62,1.60,.95,1.25]                  # and the crown inside the wreath, laid flat
        if n[:3]=='ear': cx=c.mean(0); ex=np.array([np.sign(cx[0])*math.cos(math.radians(18)),-math.sin(math.radians(18)),0]); reg=np.where(nz@ex>-.12,0,1); dens=[1.35,.85]
        for r in range(reg.max()+1):
            me.polygons.foreach_set('select',(reg==r).tolist()); me.update(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.uv.smart_project(angle_limit=math.radians(75 if n=='head' else 62),island_margin=0,area_weight=.6,correct_aspect=True,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
        me=o.data; uv=getuv(me); V3=np.array([me.vertices[l.vertex_index].co[:] for l in me.loops]) if n=='head' or n[:3]=='ear' else None
        if n=='head':
            pr=PT['head_v']; pr=pr[(np.abs(pr[:,2]-1.36)<.02)&(np.hypot(pr[:,0],pr[:,1])>.1)]; a_=np.arctan2(pr[:,0],-(pr[:,1]+.02)); g=np.linspace(-2.1,2.1,140); rg=np.array([np.median(np.hypot(pr[:,0],pr[:,1]+.02)[np.abs(a_-t)<.05]) for t in g]); xs,ys=rg*np.sin(g),-rg*np.cos(g); L_=np.concatenate([[0],np.cumsum(np.hypot(np.diff(xs),np.diff(ys)))]); lo=np.concatenate([list(p.loop_indices) for p in me.polygons if reg[p.index]==1]).astype(int); uv[lo,0]=np.interp(np.arctan2(V3[lo,0],-(V3[lo,1]+.02)),g,L_); uv[lo,1]=V3[lo,2]
        if n=='head': rl=V3-np.array([0,.070,1.625]); l3=np.concatenate([list(p.loop_indices) for p in me.polygons if reg[p.index]==3]).astype(int); uv[l3]=np.stack([rl[l3,0],-(rl[l3]@np.array([0,math.cos(math.radians(29)),-math.sin(math.radians(29))]))],1)
        if n[:3]=='ear':
            t=np.array([-ex[1],ex[0],0]); d_=V3-V3.mean(0); lo=np.concatenate([list(p.loop_indices) for p in me.polygons if reg[p.index]==0]).astype(int); l1=np.concatenate([list(p.loop_indices) for p in me.polygons if reg[p.index]==1]).astype(int); uv[lo]=np.stack([d_[lo]@t,d_[lo,2]],1); uv[l1]=np.stack([-(d_[l1]@t)+.4,d_[l1,2]],1)
        for r in range(reg.max()+1):
            sel=reg==r; A,a=area(me,uv,sel); lo=np.concatenate([list(p.loop_indices) for p in me.polygons if sel[p.index]]).astype(int); uv[lo]=uv[lo]*math.sqrt(A/a)*dens[r]+[r*3,0]                              # same texel density everywhere, apart from dens
        uv[:,0]*=sy; me.uv_layers[0].data.foreach_set('uv',uv.ravel())
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for _,_,o in obs]; bpy.context.view_layer.objects.active=obs[0][2]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=sy==1,scale=True,margin_method='FRACTION',margin=margin,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    for i,n,o in obs:
        uv=getuv(o.data)*[1,sy]; out[f'{i}_luv']=uv.astype(np.float32); A,a=area(o.data,uv,np.ones(len(o.data.polygons),bool)); print(n,uv.min(0).round(3),uv.max(0).round(3),'fills',round(a,3),'px/m',round(math.sqrt(a/A)*N)); o.hide_set(True)
BY=.930; island('Body',BY,.0025); island('Head',HY,.0025)
# the ribbed bands: every ring is one straight strip above the other islands of the body
for n,m_,(x0,y0,x1,y1) in (('hem',72,(5,1914,1199,1976)),('collar',64,(1209,1914,2043,1976)),('cuffL',32,(5,1984,505,2043)),('cuffR',32,(515,1984,1015,2043))):
    i=[k for k,(g,p,_) in enumerate(names) if p==n][0]; q=D[f'{i}_q']; v=D[f'{i}_v'].reshape(-1,m_,3); h_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=2).mean(1))]); h_/=h_[-1]; L=[]
    for f in q.tolist():
        f=np.array([k for k in f if k>=0]); j=f%m_; j=np.where((j==0)&(j.max()>m_//2),m_,j); L+=np.stack([(x0+(x1-x0)*j/m_)/N,(y0+(y1-y0)*h_[f//m_])/N],1).tolist()
    out[f'{i}_luv']=np.array(L,np.float32)
# ---------------------------------------------------------------- strips of the locks: u along the lock, v once round it, the hidden underside squeezed
meta=HR['locks_meta']; V=HR['locks_v']; off=np.concatenate([[0],np.cumsum(meta[:,0]*meta[:,1])]); L=[]; GV=[]; G=[]
for k,(n,sg) in enumerate(meta):
    R=V[off[k]:off[k+1]].reshape(n,sg,3); d=np.linalg.norm(np.roll(R,-1,1)-R,axis=2); loose=np.linalg.norm(R[n//2,sg//4]-R[n//2,3*sg//4])>.6*np.linalg.norm(R[n//2,0]-R[n//2,sg//2])*.35 and 0
    m=np.percentile(d,75,axis=0)
    if meta[k,1]==12 and k not in ():                                         # ribs: nine points on top, three below
        P=HR[f'c{k}']; w,h=P[:,6],P[:,7]; rib=np.abs(np.einsum('ij,ij->i',R[:,4]-P[:,:3],P[:,3:6])).mean()<.25*h.mean()
        if rib: m[8:]*=.22
    else: rib=False
    g=np.concatenate([[0],np.cumsum(m)]); GV.append(g/g[-1]); G.append(g[-1]); c=HR[f'c{k}'][:,:3]; L.append(np.linalg.norm(np.diff(c,axis=0),axis=1).sum())
L,G=np.array(L),np.array(G); order=np.argsort(-G); X0,Y0,X1,Y1=0,int(HY*N)+4,N,int(LY*N)
def pack(s):
    x,y,row=X0+2,Y0,0; r=np.zeros((len(L),4),int)
    for k in order:
        w,h=max(8,int(L[k]*s)),max(8,int(G[k]*s))
        if x+w+3>X1: x=X0+2; y+=row+3; row=0
        r[k]=(x,y,w,h); x+=w+3; row=max(row,h)
    return r,y+row<=Y1
s=1600
while not pack(s)[1]: s*=.985
rect,_=pack(s); print('locks: px/m',round(s),'rows end',(rect[:,1]+rect[:,3]).max(),'of',Y1)
i=[k for k,(g,n,_) in enumerate(names) if n=='locks'][0]; q=D[f'{i}_q']; vm=LM['vert']; luv=[]
for f in q.tolist():
    f=[vm[x] for x in f if x>=0]; k=int(np.searchsorted(off,f[0],side='right'))-1; n,sg=meta[k]; a=np.array(f)-off[k]; ri,sj=a//sg,a%sg
    if ri.min()!=ri.max() and sj.max()-sj.min()>sg//2: sj=np.where(sj==0,sg,sj)
    x,y,w,h=rect[k]; luv+=[[(x+.5+(w-1)*r_/(n-1))/N,(y+.5+(h-1)*GV[k][s_])/N] for r_,s_ in zip(ri,sj)]
out[f'{i}_luv']=np.array(luv,np.float32); out['rect']=rect; out['gv']=np.array(GV)
for n,(x0,y0,x1,y1) in (('flapL',(1027,1984,1257,2043)),('flapR',(1267,1984,1497,2043))):
    i=[k for k,(g,p,_) in enumerate(names) if p==n][0]; q=D[f'{i}_q']; v=D[f'{i}_v'].reshape(-1,19,3); a_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=2).mean(1))]); b_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(v,axis=1),axis=2).mean(0))]); f=q.ravel(); out[f'{i}_luv']=np.stack([(x0+(x1-x0)*a_[f//19]/a_[-1])/N,(y0+(y1-y0)*b_[f%19]/b_[-1])/N],1).astype(np.float32)
np.savez(os.path.join(H,'build','uv.npz'),**out); print('UV saved')

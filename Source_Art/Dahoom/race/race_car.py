"""race_car.py : Dahoom's car for the race. The finished bodywork of the sedan (opened by open_roof.py -> open.npz) at the size of the other race cars, with a cabin built like theirs
(seat, dash, doors, rear shelf), split into the meshes the game looks for (Kart_*_dahoom).
blender -b --factory-startup -P race_car.py -- dump | save        dump: race.npz for view.py; save: also CarDahoom.blend and out/CarDahoom.fbx
Space: metres of the race cars, x his left, y to the back, z up, origin on the ground in the middle between the axles."""
import bpy, sys, os, json, math, numpy as np
sys.dont_write_bytecode=True; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,'E:/PogoCat/Source_Art/Karts']; ARG=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['dump']
from car_kit import *
import size; from size import S,K,Q,BACK,UP,WHEEL                                         # size of the car and place of the driver, shared with the pictures
LEA=hexc('2B2829'); LEA2=hexc('3A3637'); CARPET=hexc('1A1819'); PLAS=hexc('242122'); PLASL=hexc('332F30'); ACC=hexc('B3201F'); ACCL=hexc('D8322B'); SILV=hexc('8C8887'); BLK=hexc('0F0D0E'); DIAL=hexc('F4ECE0')
xb=lambda y:float(np.interp(y,[-.42,-.335,-.268,-.20,0,.2,.4,.536,.60,.67,.80,.94],[.400,.430,.462,.474,.477,.470,.462,.452,.447,.438,.420,.400]))   # inner half width at the belt line, measured on the opened shell
zb=lambda y:float(np.interp(y,[-.42,-.2,.2,.4,.6,.8,.94],[.602,.600,.606,.612,.622,.640,.655]))
def grid(rows,see,closed=False):
    """surface through rows of points, turned towards the point see"""
    n=len(rows[0]); vs=[V(p) for r in rows for p in r]; fs=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n-1)]; s=0; see=V(see)
    for a,b,c,d in fs: N_=(vs[c]-vs[a]).cross(vs[d]-vs[b]); s+=N_.dot(see-(vs[a]+vs[b]+vs[c]+vs[d])/4)
    return (vs,fs) if s>0 else (vs,[f[::-1] for f in fs])
def lin(a,b,n): return [a+(b-a)*i/(n-1) for i in range(n)]
def cabin():
    """numbers for a car of .54; the whole cabin is brought to size at the end, only seat and steering column follow the driver"""
    C=Part(); C.solid=True
    # doors: leather top, coloured line, arm rest, pocket, carpet; one strip on each side, carpet across the floor
    def prof(y):
        x,z=xb(y),zb(y); k=sst(-.36,-.20,y)*(1-sst(.36,.46,y)); a=.044*k
        return [(x+.006,z-.012),(x+.002,z+.003),(x-.010,z+.0065),(x-.024,z+.002),(x-.031,z-.012),(x-.034,z-.046),(x-.035,z-.050),(x-.035,z-.0565),(x-.036,z-.060),(x-.040,z-.100),(x-.044-a*.7,z-.110),(x-.050-a,z-.118),(x-.052-a,z-.136),(x-.046-a*.6,z-.150),(x-.048,z-.162),(x-.052,z-.300),(x-.060,.150),(x-.090,.122),(x*.5,.118),(0,.118)]
    TONE=[LEA2,LEA2,LEA2,LEA2,LEA2,LEA2,ACC,ACC,LEA,LEA,LEA2,LEA2,LEA2,PLAS,PLAS,PLAS,CARPET,CARPET,CARPET,CARPET]; ys=lin(-.36,.56,24); R=[[V((x,y,z)) for x,z in prof(y)] for y in ys]
    for lo,hi in ((0,6),(5,8),(7,13),(12,16),(15,20)):
        q=[r[lo:hi] if hi<20 else r[lo:] for r in R]; g=grid(q,(0,.1,.55 if lo else 1.6)); n=len(q[0]); col=TONE[lo+1]; C.raw(g,col); C.raw(mir(g),col)
    for y,see,col in ((-.36,(0,.2,.3),PLAS),(.56,(0,-.2,.3),LEA)):                                    # closed in front of the feet and behind the seat
        q=[(x,z) for x,z in prof(y)[4:]]; g=grid([[V((x*f,y,z)) for f in (1,.5,0)] for x,z in q],see); C.raw(g,col); C.raw(mir(g),col)
    # rear wall of the cabin: two pads like the back rests of the rear seats, head rests, shelf under the rear window with loudspeakers
    C.put(box((0,.560,.375),(.345,.020,.250),.018,rx(-7),2),LEA)
    for s in (1,-1):
        C.put(box((s*.262,.538,.395),(.084,.022,.190),.020,rx(-7),3),LEA2); [C.put(box((s*.262+d,.5155,.400),(.0030,.0022,.160),.002,rx(-7),1),ACC) for d in (-.050,.050)]
    y0,y1=.560,.945; sh=lambda t:(y0+(y1-y0)*t,.618+.056*t**1.15); ROW=[]
    for i in range(8):
        y,z=sh(i/7); x=xb(y)+.004; ROW.append([V((x*q,y,z+(.004 if abs(q)==1 else 0))) for q in (-1,-.96,-.5,0,.5,.96,1)])
    C.raw(grid(ROW,(0,.7,2)),PLASL); C.put(box((0,.562,.6145),(xb(.56)-.006,.016,.012),.011,None,3),LEA2)
    for s in (1,-1):
        y,z=sh(.52); q=rx(8); C.put(disc((s*.255,y,z+.006),q@V((0,0,1)),.066,.012,28,.4),PLAS); C.put(torus((s*.255,y,z+.012),.058,.0042,rot=q,seg=28,sec=8),ACC); C.put(disc((s*.255,y,z+.0125),q@V((0,0,1)),.050,.006,24,.4),BLK)
    # dash: follows the lower edge of the windscreen, with a hood over the dials
    yf=lambda x:-.400+.30*x*x; hood=lambda x:.026*(1-sst(.105,.165,abs(x))); rows=[]
    for x in lin(-.445,.445,37):
        b=hood(x); y=yf(x); e=.012*sst(.36,.445,abs(x)); rows.append([V(p) for p in ((x,y-.01,.625),(x,y+.012,.640),(x,y+.055,.646+b*.55),(x,-.262,.651+b),(x,-.228-.004*(b>.01),.650+b),(x,-.214,.641+b*.95),(x,-.212,.632+b*.8),(x,-.236+e,.622+b*.2),(x,-.244+e,.600),(x,-.232+e,.578),(x,-.222+e,.566),(x,-.226+e,.548),(x,-.262,.500),(x,-.330,.440),(x,-.39,.36))])
    dc=lambda lo,hi,c:C.raw(grid([r[lo:hi] for r in rows],(0,.4,.95)),c)
    dc(0,5,PLAS); dc(4,7,LEA2); dc(6,10,BLK); dc(9,13,LEA); dc(12,15,PLAS); C.put(box((0,-.2195,.5665),(.425,.0035,.0028),.002,None,1),ACC)
    for x,r in ((-.052,.034),(.052,.034)):
        q=rx(68); C.put(lathe([(r,0),(r,.010),(r*.90,.013),(r*.86,.008),(.001,.008)],seg=26,c=(x,-.2335,.6335),rot=q),lambda p,x=x,r=r:SILV if math.hypot(p.x-x,(p.z-.634)*1.07)>r*.87 else BLK)
        for k in range(9): a=math.radians(-215+k*31); C.put(box((x+r*.68*math.cos(a),-.2235-.002*math.sin(a),.6335-r*.66*math.sin(a)),(.0016,.0016,.0036),.001,ry(math.degrees(a)+90)@rx(-20),1),DIAL)
        C.put(box((x+r*.22,-.2225,.6335+r*.20),(.0016,.0016,.0135),.001,ry(48),1),ACCL)
    C.put(box((0,-.2215,.626),(.010,.002,.012),.003,None,1),hexc('6FA7C8'))
    for s in (1,-1):
        for k in range(3): C.put(box((s*.305,-.2375,.594+k*.0115),(.060,.004,.0026),.002,rx(16),1),PLASL)
        C.put(box((s*.305,-.2405,.6055),(.069,.005,.0225),.006,rx(6),2),BLK); C.put(torus((s*.305,-.2375,.6055),.020,.002,rot=rx(90),scale=(3.4,1,1),seg=4,sec=6) if False else box((s*.305,-.2350,.5800),(.069,.0025,.0022),.0015,None,1),SILV)
    # consoles beside the seat
    for s in (1,-1): C.put(box((s*.322,.115,.255),(.060,.300,.135),.026,None,3),PLAS); C.put(box((s*.322,.115,.392),(.052,.285,.010),.009,None,2),LEA2); [C.put(box((s*.322+d,.115,.4015),(.0018,.270,.0016),.001,None,1),ACC) for d in (-.040,.040)]; C.put(box((s*(xb(-.12)-.0365),-.150,.555),(.0045,.048,.0075),.004,None,2),SILV)
    for v in C.v: v*=Q
    hub=V((0,WHEEL[1]+BACK,WHEEL[2]+UP)); C.put(tube([(0,-.250*Q,.575*Q),(0,(hub.y-.030-.236*Q)/2,(hub.z-.016+.590*Q)/2),(0,hub.y-.021,hub.z-.012)],[.026,.022,.017],seg=14,sub=2,caps=2),PLAS)                                       # steering column
    seat(C); return C
def seat(C,top=.672):
    """low sports seat: his back stays free above the belt line; short cushion, his shoes stand on a foot rest in front of it"""
    y=.358+BACK; z=.250+UP; h=(top-z)/2; R=rx(-3); w=.212
    C.put(box((0,.215+BACK,.246+UP),(w,.128,.030),.028,rx(4),3),LEA2); C.put(box((0,.215+BACK,.205+UP),(w-.012,.120,.040),.016,None,2),PLAS); C.put(box((0,.0885+BACK,.262+UP),(w*.84,.0035,.0035),.003,None,1),ACC)
    C.put(box((0,y,z+h),(w,.026,h),.024,R,3),LEA2); C.put(box((0,y+.026,z+h*1.02),(w*.74,.012,h*.82),.011,R,3),LEA)
    for s in (1,-1):
        C.put(box((s*(w+.004),y-.034,z+h*.62),(.018,.052,h*.56),.016,R@rz(9*s),3),LEA); C.put(tube([(s*.142,y+.036,z+.03),(s*.142,y+.039-h*.02,z+h),(s*.142,y+.040-h*.06,top-.03)],[.0032,.0032],seg=6,sub=2,caps=1),ACC)
    C.put(box((0,y+.002+h*.045,top-.006),(w*.78,.031,.024),.022,R,3),LEA2); C.put(box((0,y+.036,top-.030),(w*.70,.0035,.0035),.003,R,1),ACC)
    C.put(box((0,-.03+BACK,.155+UP*.5),(.235,.115,.0285+UP*.5),.016,None,2),PLAS); [C.put(box((s*.118,-.03+BACK,.1845+UP),(.070,.098,.0030),.0025,None,1),LEA) for s in (1,-1)]
def tidy(m,name,ang=38):
    """to a Blender object: triangles, hard edges only where the shape really turns (as finish() in cars.py)"""
    ob=m.build(name,None,.5); me=ob.data; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.dissolve_degenerate(bm,dist=1e-5,edges=bm.edges[:]); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces],ngon_method='BEAUTY'); bm.to_mesh(me); bm.free(); me.set_sharp_from_angle(angle=math.radians(ang)); return ob
def dump(ob):
    """one vertex per corner, for view.py"""
    me=ob.data; n=len(me.loops); vi=np.empty(n,int); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); nn=np.empty(n*3); me.corner_normals.foreach_get('vector',nn); c=np.empty(n*4,np.float32); me.color_attributes[0].data.foreach_get('color_srgb',c)
    M=np.array(ob.matrix_world); return dict(v=co[vi]@M[:3,:3].T+M[:3,3],t=np.arange(n).reshape(-1,3),n=nn.reshape(-1,3),c=c.reshape(-1,4)[:,:3],uv=(lambda u:(me.uv_layers[0].data.foreach_get('uv',u),u.reshape(-1,2))[1])(np.empty(n*2,np.float32)) if me.uv_layers else np.zeros((0,2)))
def steering():
    """the steering wheel all of them have (same size, so his hands fit), in black leather with a red mark on top"""
    d=np.load(os.path.join(H,'steer_shared.npz')); v,t,c=d['v'].astype(float),d['t'],np.round(d['c']*255); r=np.hypot(v[:,0],v[:,2]); rim,hub=c[:,0]==46,c[:,0]==255; o=np.tile([[.52,.505,.50]],(len(v),1)); o[rim]=hexc('1D1A1B'); o[hub]=hexc('2C292A')
    L=t.ravel(); T=v[L].reshape(-1,3,3); col=o[L]; m=T.mean(1); a=np.degrees(np.arctan2(m[:,0],m[:,2])); w=np.repeat(rim[t].all(1)&(np.abs(a)<11.3),3); col[w]=ACC; f=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n=np.zeros_like(v); [np.add.at(n,t[:,i],f) for i in range(3)]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; return v[L],n[L],np.zeros((len(L),2)),col
# ------------------------------------------------------------------ the bodywork: fewer triangles, normals of the fine model, one mesh per material
KEEP={'Body':.58,'Mirrors':.6,'Mirror_Glass':1,'Inside':.62,'Lamp_Housing':.5,'Head_Lights':1,'Tail_Lamp':1,'Tail_Light':1,'Grille':1,'Details':1,'Reflectors':1,'Centre_Details':1,'Frame':.8,'Quarter':1,'Quarter_In':1}
GOES={'Body':'Paint','Mirrors':'Paint','Mirror_Glass':'Paint','Inside':'Dark','Lamp_Housing':'Trim','Head_Lights':'Glow','Tail_Lamp':'Brake','Tail_Light':'Brake','Reflectors':'Brake','Grille':'Trim','Details':'Trim','Centre_Details':'Trim','Frame':'Trim','Quarter':'Paint','Quarter_In':'Trim'}
HOLD={'Body':.02,'Frame':.05}                                                    # how easily borders and seams may be thinned
def near(v,q,k):
    """the k nearest of v for every q: distances and numbers"""
    from mathutils import kdtree
    kd=kdtree.KDTree(len(v)); [kd.insert(p,i) for i,p in enumerate(v.tolist())]; kd.balance(); u,r=np.unique(np.round(q*1e6).astype(np.int64),axis=0,return_inverse=True); r=r.reshape(-1); f=[kd.find_n((a/1e6).tolist(),k) for a in u]; return np.array([[h[2] for h in w] for w in f])[r],np.array([[h[1] for h in w] for w in f])[r]
def piece(name,v,t,n,uv,c,keep):
    """a part of the car as corners: positions, normals, uv, colours, after thinning"""
    a=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1); t=t[a>1e-10]; n=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
    if keep>=1: L=t.ravel(); return v[L],n[L],(uv[L] if uv is not None else np.zeros((len(L),2))),(c[L] if c is not None else np.ones((len(L),3)))
    me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],t.tolist()); L=t.ravel(); u=me.uv_layers.new(name='UVMap')
    if uv is not None: u.data.foreach_set('uv',uv[L].astype(np.float32).ravel())
    ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',np.concatenate([(c[L] if c is not None else np.ones((len(L),3))),np.ones((len(L),1))],1).astype(np.float32).ravel()); q=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(q)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=2e-5); lay=bm.loops.layers.uv.active; hold=set()
    for e in bm.edges:
        if len(e.link_faces)!=2: hold.update(x.index for x in e.verts); continue
        if uv is not None:                                                    # seams of the paint map stay where they are
            f,g=e.link_faces
            for w in e.verts:
                a_=[l[lay].uv for l in w.link_loops if l.face is f][0]; b_=[l[lay].uv for l in w.link_loops if l.face is g][0]
                if (a_-b_).length>2e-3: hold.add(w.index)
    bm.verts.index_update(); bm.to_mesh(me); bm.free(); g=q.vertex_groups.new(name='in'); g.add(range(len(me.vertices)),1.,'REPLACE'); g.add(list(hold),HOLD.get(name,.10),'REPLACE'); d=q.modifiers.new('d','DECIMATE'); d.ratio=keep; d.use_collapse_triangulate=True; d.vertex_group='in'; d.vertex_group_factor=1.
    dg=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(q.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); k=len(m2.loops); vi=np.empty(k,int); m2.loops.foreach_get('vertex_index',vi); co=np.empty(len(m2.vertices)*3); m2.vertices.foreach_get('co',co); co=co.reshape(-1,3)[vi]
    u=np.empty(k*2,np.float32); m2.uv_layers[0].data.foreach_get('uv',u); cc=np.empty(k*4,np.float32); m2.color_attributes['Col'].data.foreach_get('color',cc); T=co.reshape(-1,3,3); fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12; fn=np.repeat(fn,3,0); ds,ix=near(v,co,8); sc=(n[ix]*fn[:,None]).sum(2)-ds*40; b=sc.argmax(1); nn=np.where((sc.max(1)>.35)[:,None],n[ix[np.arange(k),b]],fn); bpy.data.objects.remove(q)
    return co,nn,u.reshape(-1,2).astype(float),cc.reshape(-1,4)[:,:3].astype(float)
def join(name,L,mt):
    """corners -> one object with its own normals; corners that agree in everything share a vertex"""
    v,n,uv,c=[np.concatenate([q[i] for q in L]) for i in range(4)]; key=np.concatenate([np.round(v*2e5),np.round(n*200),np.round(uv*8192),np.round(c*255)],1).astype(np.int64); _,i,r=np.unique(key,axis=0,return_index=True,return_inverse=True); r=r.reshape(-1,3); ok=(r[:,0]!=r[:,1])&(r[:,1]!=r[:,2])&(r[:,0]!=r[:,2]); r=r[ok]; me=bpy.data.meshes.new(name); me.from_pydata(v[i].tolist(),[],r.tolist()); assert len(me.polygons)==len(r); l=r.ravel(); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',uv[i][l].astype(np.float32).ravel())
    ca=me.color_attributes.new('Col','BYTE_COLOR','CORNER'); ca.data.foreach_set('color_srgb',np.concatenate([np.clip(c[i][l],0,1),np.ones((len(l),1))],1).astype(np.float32).ravel()); me.color_attributes.active_color=ca; me.materials.append(mt); me.polygons.foreach_set('use_smooth',[True]*len(r)); me.normals_split_custom_set(n[i][l].tolist()); me.update(); ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); return ob
def car():
    D=np.load(os.path.join(H,'open.npz')); meta=json.loads(str(D['meta'])); L={}; cnt={}
    for i,(name,m) in enumerate(meta):
        g=lambda k:D[f'{i}_{k}'].astype(np.int64 if k=='t' else float) if f'{i}_{k}' in D.files else None; v,t,n,uv,c=[g(k) for k in ('v','t','n','uv','c')]
        if uv is not None: uv=np.stack([uv[:,0]/2048,1-uv[:,1]/2048],1)
        if name[:6]=='Wheel_' or name[:8]=='Caliper_':
            if name[-1]!='L': continue
            v=v-np.array([151.,-221. if name[-2]=='F' else 221.,67.]); to=name[:-3]+name[-2]; L[to]=[piece(name,v*K,t,n,uv,c,.62 if name[:6]=='Wheel_' else 1)]; cnt[name]=len(L[to][0][0])//3; continue
        q=piece(name,v*K,t,n,uv,c,KEEP[name]); L.setdefault(GOES[name],[]).append(q); cnt[name]=len(q[0])//3
    ob=tidy(cabin(),'cabin'); d=dump(ob); bpy.data.objects.remove(ob); L['Trim'].append((d['v'],d['n'],np.zeros((len(d['v']),2)),d['c'].astype(float))); cnt['Cabin']=len(d['t']); L['Steer']=[steering()]; print('PARTS',cnt); return L
NAME=dict(Steer='Kart_Steer_dahoom',Paint='Kart_Paint_dahoom',Trim='Kart_Trim_dahoom',Glow='Kart_Glow_dahoom',Brake='Kart_Brake_dahoom',Dark='Kart_Dark_dahoom',WheelF='Kart_WheelF_dahoom',WheelR='Kart_WheelR_dahoom',CaliperF='Kart_CaliperF_dahoom',CaliperR='Kart_CaliperR_dahoom')
def material(name,rough,image=None,glow=0.,two=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=0; b.inputs['Specular IOR Level'].default_value=.3; t=n.new('ShaderNodeTexImage' if image else 'ShaderNodeVertexColor')
    if image: t.image=image
    else: t.layer_name='Col'
    m.node_tree.links.new(t.outputs['Color'],b.inputs['Base Color'])
    if glow: m.node_tree.links.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=glow
    m.use_backface_culling=not two; return m
if __name__=='__main__':
    reset()
    if ARG[0]=='cabin': ob=tidy(cabin(),'cabin'); d=dump(ob); np.savez(os.path.join(H,os.environ.get('CAB','cabin.npz')),**d); print('CABIN',len(d['t']))
    else:
        import shutil
        L=car(); tex=os.path.join(H,'DahoomCar_Paint.png'); shutil.copy(os.path.join(H,ARG[1] if len(ARG)>1 else 'build0','paint.png'),tex); img=bpy.data.images.load(tex); MT=dict(Paint=material('DahoomCar_Paint',.75,img),Trim=material('DahoomCar_Trim',.7),Glow=material('DahoomCar_Glow',.35,None,1.),Brake=material('DahoomCar_Brake',.35,None,.4),Dark=material('DahoomCar_Dark',.95,None,0,True))
        obs={k:join(NAME[k.replace('_','')],q,MT.get(k,MT['Trim'])) for k,q in L.items()}; tr={k:len(o.data.polygons) for k,o in obs.items()}; tot=sum(tr.values())+sum(tr[k] for k in tr if k[:5]=='Wheel' or k[:7]=='Caliper'); print('CAR dahoom',tr,'total',tot)
        out={}
        for k,o in obs.items():
            for a,b in dump(o).items(): out[k+'_'+a]=b
        np.savez(os.path.join(H,'race.npz'),**out); A=np.concatenate([out[k+'_v'] for k in obs if k[:5]!='Wheel' and k[:7]!='Caliper' and k!='Steer']); print('SIZE',A.min(0).round(3),A.max(0).round(3))
        if ARG[0]=='save':
            for k,o in obs.items():
                if k[:5]=='Wheel' or k[:7]=='Caliper': continue
            bpy.context.scene.render.engine='BLENDER_EEVEE'; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H,'CarDahoom.blend'),compress=True); os.makedirs(os.path.join(H,'out'),exist_ok=True); export(os.path.join(H,'out','CarDahoom.fbx'),list(obs.values())); print('EXPORTED')

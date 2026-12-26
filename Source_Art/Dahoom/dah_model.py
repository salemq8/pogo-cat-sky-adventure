"""Dahoom, step 4: joins the parts, removes faces nobody can see, computes skin weights and expression offsets -> build/model.npz"""
import numpy as np, os, json, math
from dah_lib import normals
import dah_shape as S, dah_rig as RG
H=os.path.dirname(os.path.abspath(__file__)); B=lambda n:os.path.join(H,'build',n); CH=S.CH; F=np.float32; st=RG.st
R=RG.Rig(S); BONES,NB,I,Z,arm2w,smooth,one,mirrorw=R.BONES,R.NB,R.I,R.Z,R.arm2w,R.smooth,R.one,R.mirror
def w_foot(v): w=Z(v); k=st(.115,.190,v[:,2])*.45*st(-.12,-.02,v[:,1]); w[:,I['foot.L']]=1-k; w[:,I['lowerleg.L']]=k; return w
def w_head(v):
    w=Z(v); k=st(CH-.070,CH+.004,v[:,2]); k=np.where(np.hypot(v[:,0],v[:,1]+.016)<.128,k,1); w[:,I['head']]=k; w[:,I['neck']]=1-k; return w
P=[]                                                                               # (group, part, v, q, uv or None, weights, shapes)
def quad(n): d=np.load(B(f'quad_{n}.npz')); return d['v'].astype(float),d['q']
def cull(v,q,hide):
    k=~np.where(q>=0,hide[q],True).all(1); q=q[k]; u=np.unique(q[q>=0]); m=np.full(len(v)+1,-1); m[u]=np.arange(len(u)); return u,np.where(q>=0,m[q],-1),k
def add(group,part,v,q,w,uv=None,sh=None): P.append((group,part,v,q,uv,w,sh or {}))
def flip(q): r=q[:,::-1].copy(); t=q[:,3]<0; r[t]=np.concatenate([q[t][:,[2,1,0]],q[t][:,3:]],1); return r
v,q=quad('sweater'); w=smooth(R.top(v,lambda P:S.sweater(P,False),S.sleeve,S.TORSO),q,7); vs,ws=v,w; ins=(np.hypot(v[:,0]/.1670,(v[:,1]+.0165)/.1435)<.955)&(v[:,2]>.96); lowr=(v[:,2]<.6095)&(np.hypot(v[:,0]/.2200,(v[:,1]+.025)/.2130)<.93); aq=S.armspace(np.stack([np.abs(v[:,0]),v[:,1],v[:,2]],1).astype(F),1); tip=(aq[:,0]>.4000)&(np.hypot(aq[:,1]/1.25,aq[:,2])<.062); u,q,_=cull(v,q,ins|lowr|tip); add('Body','sweater',v[u],q,w[u])
from scipy.spatial import cKDTree
def near(v,k=4): d,j=cKDTree(vs).query(v,k=k); m=1/np.maximum(d,1e-4); m/=m.sum(1,keepdims=True); return (ws[j]*m[...,None]).sum(1)              # the bands move with the cloth they are sewn to
v,q,n=S.hemring(); add('Body','hem',v,q,smooth(near(np.maximum(v,[-9,-9,.618])),q,3)); v,q,n=S.collarring(); add('Body','collar',v,q,smooth(near(v),q,3))
cv,cq,n=S.cuffring(); cw=Z(cv); R.along(cw,cv[:,0],'.L',np.ones(len(cv)))
for s_ in (1,-1): add('Body','cuff'+'LR'[s_<0],arm2w(cv,s_),cq if s_>0 else cq[:,::-1].copy(),cw if s_>0 else mirrorw(cw))
v,q=quad('trousers'); w=smooth(R.trousers(v),q,4); u,q,_=cull(v,q,v[:,2]>.600); add('Body','trousers',v[u],q,w[u])
v0,q0=quad('hand'); w0=smooth(R.skin_arm(v0),q0,2); s0,sq=quad('shoe'); vo,qo=quad('open'); wo=smooth(R.skin_arm(vo,True),qo,2); a_=math.radians(S.ARM)
fn_=normals(vo,qo); fn_=fn_*np.sign((fn_*(vo-vo.mean(0))).sum()); oc=(S.DH.paint((vo-[S.WR,0,0])/S.HS_,fn_,False)*255+.5).astype(np.uint8)/255.                     # the open hand carries its colours in the vertices
fv,fq_,_=S.flapmesh()
for s in (1,-1):
    add('Body','flap'+'LR'[s<0],fv*[s,1,1],fq_ if s>0 else flip(fq_),w_foot(fv) if s>0 else mirrorw(w_foot(fv)))
    m=np.array([s,1,1]); fl=(lambda q:q) if s>0 else flip; mw=(lambda w:w) if s>0 else mirrorw
    add('Body','hand'+'LR'[s<0],arm2w(v0,s),fl(q0),mw(w0)); add('Body','shoe'+'LR'[s<0],s0*m,fl(sq),mw(w_foot(s0))); add('Open','open'+'LR'[s<0],arm2w(vo,s),fl(qo),mw(wo))
v,q=quad('head'); w=smooth(w_head(v),q,2); u,q,_=cull(v,q,v[:,2]<CH-.088); v,w=v[u],w[u]; add('Head','head',v,q,w,None,S.expr(v))
ve,qe,_=S.earmesh(); hide=S.head(ve.astype(F))<-.007; u,qe,_=cull(ve,qe,hide); ve=ve[u]
for s in (1,-1): x=ve*[s,1,1]; add('Head','ear'+'LR'[s<0],x,qe if s>0 else flip(qe),one('head')(x))
hr=np.load(B('hair.npz')); v,q=hr['locks_v'].astype(float),hr['locks_q']; dp=np.concatenate([S.head(v[i:i+20000].astype(F)) for i in range(0,len(v),20000)]); u,q2,k=cull(v,q,dp<-.0045); add('Head','locks',v[u],q2,one('head')(v[u])); np.savez(B('locks_map.npz'),vert=u,face=np.flatnonzero(k)); print('locks: faces',len(q),'->',len(q2))
face=dict(np.load(B('face.npz'))); KEYS=S.SHAPES
for n in ('lashL','lashR','browL','browR','must','mouth'): x=face[n+'_v'].astype(float); add('Head',n,x,face[n+'_q'],one('head')(x),face[n+'_uv'],{k:face[f'{n}_{k}'] for k in KEYS if f'{n}_{k}' in face})
for n in ('eyeL','eyeR'): x=face[n+'_v'].astype(float); add('Eyes',n,x,face[n+'_q'],one('head')(x),face[n+'_uv'],{k:face[f'{n}_{k}'] for k in KEYS if f'{n}_{k}' in face})
wr=np.load(B('wreath.npz')); x=wr['wreath_v']; add('Wreath','wreath',x,wr['wreath_q'],one('head')(x))
# the flower stands upright in the fist: built round the origin, placed in the hand frame of the rest pose
g,fu,ff=R.flower; ff=ff/np.linalg.norm(ff); fx=np.cross(-ff,fu); x=wr['flower_v']@np.stack([fx,-ff,fu]); add('Flower','flower',x+g,wr['flower_q'],one('flower')(x))
out={}; names=[]
for i,(g,n,v,q,uv,w,sh) in enumerate(P):
    a=v[q[:,1]]-v[q[:,0]]; b=v[q[:,2]]-v[q[:,0]]; nr=np.cross(a,b)                          # consistent outward winding
    if g in('Body','Open') or n[:3] in('hea','ear'): c=v[q[:,:3]].mean(1)-(v.mean(0) if n[:4]!='flap' else np.array([.155*np.sign(v[0,0]),-.06,.09])); q=q if np.einsum('ij,ij->i',c,nr).sum()>0 else flip(q)
    elif n[:4] in('lash','brow') or n=='must': h=len(q)//2-60; q=q if nr[:h,1].sum()<0 else flip(q)
    elif n in('mouth','eyeL','eyeR'): q=q if nr[:,1].sum()<0 else flip(q)
    w=R.top4(w); out.update({f'{i}_v':v,f'{i}_q':q,f'{i}_w':w.astype(F)}); names.append([g,n,sorted(sh)])
    if uv is not None: out[f'{i}_uv']=uv
    if g in('Wreath','Flower'): out[f'{i}_c']=wr[n+'_c']
    if g=='Open': out[f'{i}_c']=oc
    for k,x in sh.items(): out[f'{i}_s_{k}']=x
out['names']=json.dumps(names); out['bones']=json.dumps(R.table()); np.savez(B('model.npz'),**out)
t=lambda q:int((q[:,3]>=0).sum()+len(q)); print('triangles',{n:t(out[f'{i}_q']) for i,(g,n,_) in enumerate(names)},'total',sum(t(out[f'{i}_q']) for i in range(len(names))))

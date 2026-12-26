"""Dhari, step 4: joins the parts, removes faces nobody can see, computes skin weights and expression offsets -> build/model.npz"""
import numpy as np, os, json
import dhari_shape as S
H=os.path.dirname(os.path.abspath(__file__)); B=lambda n:os.path.join(H,'build',n); CH=S.CH; F=np.float32
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
import sys; sys.path.insert(0,os.path.join(H,'..','Human')); import rig as RG
R=RG.Rig(S,hip=(.160,-.01,.55),knee=(.168,-.022,.335),ankle=(.172,.025,.145),toe=(.196,-.13,.05)); BONES,NB,I,Z,W,arm2w,smooth,one,mirrorw=R.BONES,R.NB,R.I,R.Z,RG.W,R.arm2w,R.smooth,R.one,R.mirror
def w_foot(v): w=Z(v); k=st(.13,.215,v[:,2])*.55; w[:,I['foot.L']]=1-k; w[:,I['lowerleg.L']]=k; return w
def w_head(v):
    w=Z(v); k=st(CH-.075,CH+.005,v[:,2]); k=np.where(np.hypot(v[:,0],v[:,1]-.01)<.118,k,1); w[:,I['head']]=k; w[:,I['neck']]=(1-k); return w
# ---- assembly
P=[]                                                                               # (group, part, v, q, uv or None, weights, shapes)
def quad(n): d=np.load(B(f'quad_{n}.npz')); return d['v'].astype(float),d['q']
def cull(v,q,hide):
    k=~np.where(q>=0,hide[q],True).all(1); q=q[k]; u=np.unique(q[q>=0]); m=np.full(len(v)+1,-1); m[u]=np.arange(len(u)); return u,np.where(q>=0,m[q],-1)
def add(group,part,v,q,w,uv=None,sh=None): P.append((group,part,v,q,uv,w,sh or {}))
def flip(q): r=q[:,::-1].copy(); t=q[:,3]<0; r[t]=np.concatenate([q[t][:,[2,1,0]],q[t][:,3:]],1); return r
v,q=quad('tee'); w=smooth(R.top(v,lambda P:S.tee(P,False),S.sleeve,S.TORSO),q,7); add('Body','tee',v,q,w)
v,q=quad('trousers'); w=smooth(R.trousers(v),q,4); u,q=cull(v,q,v[:,2]>.640); add('Body','trousers',v[u],q,w[u])
v,q=quad('hair'); u,q=cull(v,q,S.head(v.astype(F))<-.014); add('Body','hair',v[u],q,one('head')(v[u]))
v0,q0=quad('hand'); w0=smooth(R.skin_arm(v0),q0,2)
s0,sq=quad('sneaker'); face=dict(np.load(B('face.npz')))
for s in (1,-1):
    m=np.array([s,1,1]); fl=(lambda q:q) if s>0 else flip; mw=(lambda w:w) if s>0 else mirrorw
    add('Body','hand'+'LR'[s<0],arm2w(v0,s),fl(q0),mw(w0)); add('Body','sneaker'+'LR'[s<0],s0*m,fl(sq),mw(w_foot(s0)))
v,q=quad('head'); w=smooth(w_head(v),q,2); hid=(S.hair(v.astype(F))<-.018)|(S.beard(v.astype(F))<-.016)|(v[:,2]<CH-.082); u,q=cull(v,q,hid); v,w=v[u],w[u]; h=v[:,2]-CH; jaw=(1-st(.02,.135,h))*(1-st(-.13,.03,v[:,1]))*(h>-.03)
g=np.exp(-(((np.abs(v[:,0])-.118)/.045)**2+((h-.150)/.045)**2))*(v[:,1]<-.05); ch=np.stack([np.sign(v[:,0])*g*.003,-g*.005,g*.010],1)
add('Head','head',v,q,w,None,{'Open':v+np.stack([0*jaw,.006*jaw,-.022*jaw],1),'Smile':v+ch*.7,'Happy':v+ch})
v,q=quad('beard'); h=v[:,2]-CH; u,q=cull(v,q,S.head(v.astype(F))<-.012); v=v[u]; h=v[:,2]-CH; jaw=(1-st(.03,.145,h))*(1-st(-.15,.02,v[:,1])); dn=np.stack([0*jaw,.004*jaw,-.030*jaw],1); up=np.stack([np.sign(v[:,0])*st(.05,.17,np.abs(v[:,0]))*.004*st(-.02,.09,h)*(v[:,1]<-.1),0*jaw,st(.05,.17,np.abs(v[:,0]))*.007*st(-.02,.09,h)*(v[:,1]<-.1)],1)
add('Head','beard',v,q,one('head')(v),None,{'Open':v+dn,'Wide':v+dn*.95,'Smile':v+up,'Happy':v+up})
for n in ('lashL','lashR','browL','browR','mustL','mustR','mouth'):
    v=face[n+'_v'].astype(float); add('Head',n,v,face[n+'_q'],one('head')(v),face[n+'_uv'],{k:face[f'{n}_{k}'] for k in ('Blink','Happy','Smile','Open','BrowUp','Wide') if f'{n}_{k}' in face})
for n in ('eyeL','eyeR'): v=face[n+'_v'].astype(float); add('Eyes',n,v,face[n+'_q'],one('head')(v),face[n+'_uv'],{k:face[f'{n}_{k}'] for k in ('Blink','Happy','Wide')})
out={}; names=[]
for i,(g,n,v,q,uv,w,sh) in enumerate(P):
    # consistent outward winding
    a=v[q[:,1]]-v[q[:,0]]; b=v[q[:,2]]-v[q[:,0]]; nr=np.cross(a,b)
    if g=='Body' or n in ('head','beard'):
        c=v[q[:,:3]].mean(1)-v.mean(0); vol=(np.einsum('ij,ij->i',c,nr)).sum(); q=q if vol>0 else flip(q)
    elif n.startswith(('lash','brow','must')): 
        k=q[0]; c=v.reshape(-1,8,3).mean(1).repeat(8,0); q=q if np.einsum('ij,ij->i',v[q[:,0]]-c[q[:,0]],nr).sum()>0 else flip(q)
    else: q=q if nr[:,1].sum()<0 else flip(q)
    w=R.top4(w)
    out.update({f'{i}_v':v,f'{i}_q':q,f'{i}_w':w.astype(F)}); names.append([g,n,sorted(sh)])
    if uv is not None: out[f'{i}_uv']=uv
    for k,x in sh.items(): out[f'{i}_s_{k}']=x
out['names']=json.dumps(names); out['bones']=json.dumps({k:[a.tolist(),b.tolist(),p] for k,(a,b,p) in BONES.items()}); np.savez(B('model.npz'),**out)
t=lambda q:int((q[:,3]>=0).sum()+len(q)); print('triangles',{n:t(out[f'{i}_q']) for i,(g,n,_) in enumerate(names)},'total',sum(t(out[f'{i}_q']) for i in range(len(names))))

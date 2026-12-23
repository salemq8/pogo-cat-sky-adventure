"""Salem, step 4: joins the parts, removes faces nobody can see, computes skin weights and expression offsets -> build/model.npz"""
import numpy as np, os, json
import salem_shape as S
H=os.path.dirname(os.path.abspath(__file__)); B=lambda n:os.path.join(H,'build',n); CH=S.CH; F=np.float32
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
an=np.radians(S.ARM); ca,sa=np.cos(an),np.sin(an); SHv=np.array(S.SH)
def arm2w(q,side): v=np.stack([q[...,0]*ca+q[...,2]*sa,q[...,1],-q[...,0]*sa+q[...,2]*ca],-1)+SHv; return v*[side,1,1]
# ---- skeleton: name -> (head, tail, parent)
W=lambda *a:np.array(a,float); BONES={'root':(W(0,0,0),W(0,0,.2),None),'pelvis':(W(0,0,.56),W(0,0,.72),'root'),'spine':(W(0,0,.72),W(0,0,.93),'pelvis'),'chest':(W(0,0,.93),W(0,0,1.14),'spine'),'neck':(W(0,.01,1.14),W(0,0,1.22),'chest'),'head':(W(0,0,1.22),W(0,0,1.60),'neck')}
for s,n in ((1,'.L'),(-1,'.R')):
    a=lambda x,y=0,z=0:arm2w(W(x,y,z),s); m=lambda v:v*[s,1,1]
    BONES['shoulder'+n]=(m(W(.10,.005,1.14)),a(0),'chest'); BONES['upperarm'+n]=(a(0),a(S.L1),'shoulder'+n); BONES['lowerarm'+n]=(a(S.L1),a(S.WR),'upperarm'+n); BONES['hand'+n]=(a(S.WR),a(S.WR+.11),'lowerarm'+n)
    for f in S.FING:
        p,_=S.fj(f); p=[a(*(np.array(q)+[S.WR,0,0])) for q in p]; BONES[f+'1'+n]=(p[0],p[1],'hand'+n); BONES[f+'2'+n]=(p[1],p[2],f+'1'+n)
    p=[a(*(np.array(q)+[S.WR,0,0])) for q in S.THUMB]; BONES['thumb1'+n]=(p[0],p[1],'hand'+n); BONES['thumb2'+n]=(p[1],p[2],'thumb1'+n)
    BONES['upperleg'+n]=(m(W(.166,-.02,.53)),m(W(.163,-.022,.30)),'pelvis'); BONES['lowerleg'+n]=(m(W(.163,-.022,.30)),m(W(.160,.02,.12)),'upperleg'+n); BONES['foot'+n]=(m(W(.160,.02,.12)),m(W(.18,-.14,.05)),'lowerleg'+n)
NB=list(BONES); I={n:i for i,n in enumerate(NB)}
def smooth(w,q,it):
    e=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,3]],q[:,[3,0]]]); e=e[(e>=0).all(1)]; e=np.concatenate([e,e[:,::-1]]); n=np.bincount(e[:,0],minlength=len(w))[:,None]
    for _ in range(it):
        a=np.zeros_like(w); np.add.at(a,e[:,0],w[e[:,1]]); w=.4*w+.6*a/np.maximum(n,1)
    return w
Z=lambda v:np.zeros((len(v),len(NB)))
def spinechain(w,z,k):
    a=st(.64,.80,z); b=st(.86,1.02,z); w[:,I['pelvis']]+=k*(1-a); w[:,I['spine']]+=k*a*(1-b); w[:,I['chest']]+=k*a*b
def w_hoodie(v):
    w=Z(v); rest=np.ones(len(v))
    for s,n in ((1,'.L'),(-1,'.R')):
        q=S.armspace(v.astype(F),s); x,rr=q[:,0],np.hypot(q[:,1],q[:,2]); arm=st(-.035,.105,x)*(1-st(.135,.225,rr))*(v[:,0]*s>0); lo=st(S.L1-.055,S.L1+.045,x); sh=(1-arm)*st(-.17,-.03,x)*(1-st(.13,.24,rr))*.65*(v[:,0]*s>0)
        w[:,I['upperarm'+n]]+=arm*(1-lo); w[:,I['lowerarm'+n]]+=arm*lo; w[:,I['shoulder'+n]]+=sh; rest-=arm+sh
    spinechain(w,v[:,2],rest); return w
def w_trousers(v):
    w=Z(v); up=st(.40,.56,v[:,2]); kn=st(.375,.245,v[:,2]) if False else 1-st(.245,.365,v[:,2]); side=st(-.03,.03,v[:,0]); w[:,I['pelvis']]=up
    for n,k in (('.L',side),('.R',1-side)): w[:,I['upperleg'+n]]=(1-up)*k*(1-kn); w[:,I['lowerleg'+n]]=(1-up)*k*kn
    return w
def w_hand(q):
    w=Z(q); h=q-[S.WR,0,0]; hw=st(-.045,.030,h[:,0]); el=st(-.26,-.20,h[:,0]); w[:,I['lowerarm.L']]=(1-hw)*el; w[:,I['upperarm.L']]=(1-hw)*(1-el); best=np.full(len(q),9.); pick=np.full(len(q),-1); ax=[]
    D=[(f,*S.fj(f)) for f in S.FING]+[('thumb',[np.array(p) for p in S.THUMB],.030)]
    for i,(f,p,r) in enumerate(D):
        d=np.full(len(q),9.)
        for a,b in zip(p,p[1:]): t=np.clip((h-a)@(b-a)/((b-a)@(b-a)),0,1); d=np.minimum(d,np.linalg.norm(h-a-t[:,None]*(b-a),axis=1)-r)
        m=d<best; best[m]=d[m]; pick[m]=i
    fw=np.zeros(len(q))
    for i,(f,p,r) in enumerate(D):
        m=(pick==i)&(h[:,0]>.0); u=(p[1]-p[0])/np.linalg.norm(p[1]-p[0]); s0=(h-p[0])@u; L=np.linalg.norm(p[1]-p[0]); k=st(-.004,.026,s0) if f!='thumb' else st(.012,.050,s0); u2=(p[2]-p[1])/np.linalg.norm(p[2]-p[1]); j=st(-.014,.014,(h-p[1])@(u+u2)/np.linalg.norm(u+u2)); k=k*m; w[:,I[f+'1.L']]+=hw*k*(1-j); w[:,I[f+'2.L']]+=hw*k*j; fw+=k
    w[:,I['hand.L']]=hw*(1-fw); return w
def one(b): return lambda v:(lambda w:(w.__setitem__((slice(None),I[b]),1.0),w)[1])(Z(v))
def w_foot(v): w=Z(v); k=st(.115,.175,v[:,2]); w[:,I['foot.L']]=1-k; w[:,I['lowerleg.L']]=k; return w
def w_head(v):
    w=Z(v); k=st(CH-.075,CH+.005,v[:,2]); k=np.where(np.hypot(v[:,0],v[:,1]-.01)<.118,k,1); w[:,I['head']]=k; w[:,I['neck']]=(1-k); return w
def mirrorw(w):
    o=w.copy()
    for n in NB:
        if n.endswith('.L'): r=n[:-1]+'R'; o[:,I[n]],o[:,I[r]]=w[:,I[r]],w[:,I[n]]
    return o
# ---- assembly
P=[]                                                                               # (group, part, v, q, uv or None, weights, shapes)
def quad(n): d=np.load(B(f'quad_{n}.npz')); return d['v'].astype(float),d['q']
def cull(v,q,hide):
    k=~np.where(q>=0,hide[q],True).all(1); q=q[k]; u=np.unique(q[q>=0]); m=np.full(len(v)+1,-1); m[u]=np.arange(len(u)); return u,np.where(q>=0,m[q],-1)
def add(group,part,v,q,w,uv=None,sh=None): P.append((group,part,v,q,uv,w,sh or {}))
def flip(q): r=q[:,::-1].copy(); t=q[:,3]<0; r[t]=np.concatenate([q[t][:,[2,1,0]],q[t][:,3:]],1); return r
v,q=quad('hoodie'); w=smooth(w_hoodie(v),q,5); add('Body','hoodie',v,q,w)
v,q=quad('trousers'); w=smooth(w_trousers(v),q,3); u,q=cull(v,q,v[:,2]>.598); add('Body','trousers',v[u],q,w[u])
v,q=quad('hair'); u,q=cull(v,q,S.head(v.astype(F))<-.014); add('Body','hair',v[u],q,one('head')(v[u]))
v0,q0=quad('hand'); w0=smooth(w_hand(v0),q0,2)
f0,fq=quad('foot'); hid=(S.trousers(f0.astype(F))<-.030)|(S.sandal(f0.astype(F))<-.010); fw=w_foot(f0); u,fq=cull(f0,fq,hid); f0,fw=f0[u],fw[u]; s0,sq=quad('sandal'); face=dict(np.load(B('face.npz')))
for s in (1,-1):
    m=np.array([s,1,1]); fl=(lambda q:q) if s>0 else flip; mw=(lambda w:w) if s>0 else mirrorw
    add('Body','hand'+'LR'[s<0],arm2w(v0,s),fl(q0),mw(w0)); add('Body','foot'+'LR'[s<0],f0*m,fl(fq),mw(fw)); add('Body','sandal'+'LR'[s<0],s0*m,fl(sq),mw(one('foot.L')(s0)))
for n in ('band','dial'): add('Body',n,arm2w(face[n+'_v'],1),face[n+'_q'],one('lowerarm.L')(face[n+'_v']))
v,q=quad('head'); w=smooth(w_head(v),q,2); hid=(S.hair(v.astype(F))<-.018)|(v[:,2]<CH-.082); u,q=cull(v,q,hid); v,w=v[u],w[u]; h=v[:,2]-CH; jaw=(1-st(.02,.135,h))*(1-st(-.13,.03,v[:,1]))*(h>-.03)
g=np.exp(-(((np.abs(v[:,0])-.128)/.045)**2+((h-.150)/.045)**2))*(v[:,1]<-.05); ch=np.stack([np.sign(v[:,0])*g*.003,-g*.005,g*.010],1)
add('Head','head',v,q,w,None,{'Open':v+np.stack([0*jaw,.006*jaw,-.022*jaw],1),'Smile':v+ch*.7,'Happy':v+ch})
for n in ('lashL','lashR','browL','browR','mouth'):
    v=face[n+'_v'].astype(float); add('Head',n,v,face[n+'_q'],one('head')(v),face[n+'_uv'],{k:face[f'{n}_{k}'] for k in ('Blink','Happy','Smile','Open','BrowUp') if f'{n}_{k}' in face})
for n in ('eyeL','eyeR'): v=face[n+'_v'].astype(float); add('Eyes',n,v,face[n+'_q'],one('head')(v),face[n+'_uv'],{k:face[f'{n}_{k}'] for k in ('Blink','Happy')})
out={}; names=[]
for i,(g,n,v,q,uv,w,sh) in enumerate(P):
    # consistent outward winding
    a=v[q[:,1]]-v[q[:,0]]; b=v[q[:,2]]-v[q[:,0]]; nr=np.cross(a,b)
    if g=='Body' and n not in('band','dial') or n=='head':
        c=v[q[:,:3]].mean(1); vol=(np.einsum('ij,ij->i',c,nr)).sum(); q=q if vol>0 else flip(q)
    elif n in('band','dial'): c=v[q[:,:3]].mean(1)-arm2w(W(S.WR-.036,0,0) if n=='band' else W(S.WR-.036,0,.07),1); q=q if np.einsum('ij,ij->i',c,nr).sum()>0 else flip(q)
    elif n.startswith(('lash','brow')): 
        k=q[0]; c=v.reshape(-1,8,3).mean(1).repeat(8,0); q=q if np.einsum('ij,ij->i',v[q[:,0]]-c[q[:,0]],nr).sum()>0 else flip(q)
    else: q=q if nr[:,1].sum()<0 else flip(q)
    w=np.maximum(w,0); o=np.argsort(-w,1)[:,4:]; np.put_along_axis(w,o,0,1); w/=w.sum(1,keepdims=True)
    out.update({f'{i}_v':v,f'{i}_q':q,f'{i}_w':w.astype(F)}); names.append([g,n,sorted(sh)])
    if uv is not None: out[f'{i}_uv']=uv
    for k,x in sh.items(): out[f'{i}_s_{k}']=x
out['names']=json.dumps(names); out['bones']=json.dumps({k:[a.tolist(),b.tolist(),p] for k,(a,b,p) in BONES.items()}); np.savez(B('model.npz'),**out)
t=lambda q:int((q[:,3]>=0).sum()+len(q)); print('triangles',{n:t(out[f'{i}_q']) for i,(g,n,_) in enumerate(names)},'total',sum(t(out[f'{i}_q']) for i in range(len(names))))

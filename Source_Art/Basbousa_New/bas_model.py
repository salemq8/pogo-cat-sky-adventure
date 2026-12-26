"""Basbousa (rework), step 5: joins the parts, skin weights (max 4 bones) and expression targets -> build/model.npz. Bone names are the ones the game knows, plus half-way bones in elbows and knees."""
import numpy as np, os, json
import bas_shape as S
H=os.path.dirname(os.path.abspath(__file__)); B=lambda n:os.path.join(H,'build',n); F=np.float32; W=lambda *a:np.array(a,float); NT=7
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
BONES={'root':(W(0,.13,.60),W(0,.13,.70),None),'pelvis':(W(0,.150,.800),W(0,.148,.890),'root'),'spine':(W(0,.148,.890),W(0,.140,.975),'pelvis'),'chest':(W(0,.140,.975),W(0,.112,1.085),'spine'),'head':(W(0,.108,1.115),W(0,.100,1.40),'chest'),
 'glasses':(W(0,.040,1.500),W(0,-.020,1.540),'head'),'heart':(W(0,.0060,1.1030),W(0,.0,1.060),'chest'),'collar':(W(0,.108,1.108),W(0,.108,1.14),'chest')}
for s,n in ((1,'.L'),(-1,'.R')):
    m=lambda v:np.asarray(v)*[s,1,1]; BONES['ear'+n]=(m(S.EB-S.EA*.02),m(S.EB+S.EA*.12),'head'); BONES['eartip'+n]=(m(S.EB+S.EA*.12),m(S.ET),'ear'+n); BONES['eye'+n]=(m(W(.108,-.01,1.316)),m(W(.108,-.09,1.316)),'head')
    BONES['upperarm'+n]=(m(S.SH),m(S.EL),'chest'); BONES['elbow'+n]=(m(S.EL),m(S.EL+S.U2*.03),'upperarm'+n); BONES['lowerarm'+n]=(m(S.EL),m(S.WR),'upperarm'+n); BONES['hand'+n]=(m(S.WR),m(S.WR+S.U2*.05),'lowerarm'+n); BONES['toes'+n]=(m(S.WR+S.U2*.050),m(S.WR+S.U2*.098),'hand'+n)
    d=S.nz(S.FO-S.KN); BONES['upperleg'+n]=(m(S.HI),m(S.KN),'pelvis'); BONES['knee'+n]=(m(S.KN),m(S.KN+d*.03),'upperleg'+n); BONES['lowerleg'+n]=(m(S.KN),m(S.FO),'upperleg'+n); BONES['foot'+n]=(m(S.FO),m(S.FO+[0,-.10,-.02]),'lowerleg'+n)
for i in range(NT): BONES[f'tail{i+1}']=(S.TAIL[i],S.TAIL[i+1],f'tail{i}' if i else 'pelvis')
NB=list(BONES); I={n:i for i,n in enumerate(NB)}; Z=lambda v:np.zeros((len(v),len(NB)))
def smooth(w,q,it):
    e=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,3]],q[:,[3,0]]]); e=e[(e>=0).all(1)]; e=np.concatenate([e,e[:,::-1]]); n=np.bincount(e[:,0],minlength=len(w))[:,None]
    for _ in range(it): a=np.zeros_like(w); np.add.at(a,e[:,0],w[e[:,1]]); w=.4*w+.6*a/np.maximum(n,1)
    return w
def cap(v,a,b,r): d=b-a; t=np.clip((v-a)@d/(d@d),0,1); return np.linalg.norm(v-a-t[:,None]*d,axis=1)-r
def w_body(v):
    d=Z(v)+9; z=v[:,2]; tor=np.minimum(cap(v,W(0,.150,.830),W(0,.140,.960),.140),cap(v,W(0,.140,.960),W(0,.108,1.14),.094)); T=Z(v)
    for n,s in (('.L',1),('.R',-1)):
        m=np.array([s,1,1]); d[:,I['upperarm'+n]]=cap(v,(S.SH+S.U1*.022)*m,S.EL*m,.053); d[:,I['lowerarm'+n]]=cap(v,S.EL*m,S.WR*m,.049); d[:,I['hand'+n]]=cap(v,(S.WR+S.U2*.012)*m,(S.WR+S.U2*.040)*m,.050); d[:,I['toes'+n]]=cap(v,(S.WR+S.U2*.074)*m,(S.WR+S.U2*.09)*m,.036)
        d[:,I['upperleg'+n]]=cap(v,(S.HI+[.010,-.020,-.034])*m,S.KN*m,.076); d[:,I['lowerleg'+n]]=cap(v,S.KN*m,(S.FO+[0,0,.03])*m,.066); d[:,I['foot'+n]]=cap(v,(S.FC+[0,.03,-.012])*m,(S.FC+[0,-.05,-.012])*m,.058)
    td=np.full(len(v),9.); tt=np.zeros(len(v)); n=len(S.TC)
    for i in range(n-1):
        a,b=S.TC[i],S.TC[i+1]; e=b-a; t=np.clip((v-a)@e/(e@e),0,1); q=np.linalg.norm(v-a-t[:,None]*e,axis=1)-S.TRR[i]; k=q<td; td[k]=q[k]; tt[k]=((i+t)/(n-1)*NT)[k]
    td=np.where(v[:,1]<.255,9,td); s=.013; wt=np.exp(-np.clip(d,-.1,1)/s); wT=np.exp(-np.clip(tor,-.1,1)/s); wa=np.exp(-np.clip(td,-.1,1)/s)
    a=st(.835,.940,z); b=st(.925,1.025,z); wt[:,I['pelvis']]=wT*(1-a); wt[:,I['spine']]=wT*a*(1-b); wt[:,I['chest']]=wT*a*b
    for i in range(NT): wt[:,I[f'tail{i+1}']]=wa*(np.where((tt<.5) if i==0 else (tt>NT-.5),1,np.clip(1-np.abs(tt-(i+.5)),0,1)) if i in(0,NT-1) else np.clip(1-np.abs(tt-(i+.5)),0,1))
    for n in NB:
        if n[:4] in('root','head','glas','hear','coll','eart','ear.','eye.','elbo','knee'): wt[:,I[n]]=0
    return wt/wt.sum(1,keepdims=True)
def halves(w):
    """hands the middle of every elbow and knee to the half-way bone, which keeps the joint round"""
    for s in ('.L','.R'):
        for h,u,l in (('elbow','upperarm','lowerarm'),('knee','upperleg','lowerleg')): a,b=w[:,I[u+s]].copy(),w[:,I[l+s]].copy(); S_=a+b; f=b/np.maximum(S_,1e-9); w[:,I[u+s]]=S_*np.maximum(0,1-2*f); w[:,I[h+s]]=S_*(1-np.abs(2*f-1)); w[:,I[l+s]]=S_*np.maximum(0,2*f-1)
    return w
def w_head(v):
    w=Z(v); w[:,I['head']]=1; r=np.hypot(v[:,0],v[:,1]-.107); c=st(1.118,1.078,v[:,2])*st(.135,.105,r); w*=1-c[:,None]; w[:,I['chest']]+=c
    for s,n in ((1,'.L'),(-1,'.R')):
        q=S.earspace((v*[s,1,1]).astype(F)); e=st(-.050,.030,q[:,2])*st(.032,.005,S.EAR(q))*(v[:,0]*s>.03); t=st(.075,.165,q[:,2])*e; w*=1-e[:,None]; w[:,I['ear'+n]]+=e-t; w[:,I['eartip'+n]]+=t
    return w
if __name__=='__main__':
    P=[]; quad=lambda n:(lambda d:(d['v'].astype(float),d['q']))(np.load(B(f'quad_{n}.npz'))); face=dict(np.load(B('face.npz'))); one=lambda b,v:(lambda w:(w.__setitem__((slice(None),I[b]),1.0),w)[1])(Z(v)); flip=lambda q:(lambda r,t:(r.__setitem__(t,np.concatenate([q[t][:,[2,1,0]],q[t][:,3:]],1)),r)[1])(q[:,::-1].copy(),q[:,3]<0)
    v,q=quad('body'); P.append(('Body','body',v,q,None,halves(smooth(w_body(v),q,5)),{}))
    v,q=quad('head'); P.append(('Head','head',v,q,None,smooth(w_head(v),q,2),S.expr(v)))
    KEYS=('BlinkL','BlinkR','Happy','Wide','Smile','Open'); sh_=lambda n:{k:face[f'{n}_{k}'] for k in KEYS if f'{n}_{k}' in face}
    for n in ('lashL','lashR','flickL','flickR','lidL','lidR','mouth','lip','lowlip','phil','nose','nosL','nosR'): x=face[n+'_v'].astype(float); P.append(('Head',n,x,face[n+'_q'],face[n+'_uv'],one('head',x),sh_(n)))
    for n in ('eyeL','eyeR'): x=face[n+'_v'].astype(float); P.append(('Eye'+n[-1],n,x,face[n+'_q'],face[n+'_uv'],one('head',x),sh_(n)))
    out={}; names=[]
    for i,(g,n,v,q,uv,w,sh) in enumerate(P):
        a=v[q[:,1]]-v[q[:,0]]; b=v[q[:,2]]-v[q[:,0]]; nr=np.cross(a,b); c=v[q[:,:3]].mean(1)
        if n in('body','head'): ok=np.einsum('ij,ij->i',c-v.mean(0),nr).sum()>0
        elif n[:3] in('low','lip','phi','fli') or n in('nosL','nosR'): cc=v.reshape(-1,8,3).mean(1).repeat(8,0); ok=np.einsum('ij,ij->i',v[q[:,0]]-cc[q[:,0]],nr).sum()>0
        elif n[:3]=='las': ok=nr[:len(q)*6//13,1].sum()<0
        else: ok=nr[:,1].sum()<0
        q=q if ok else flip(q); w=np.maximum(w,0); o=np.argsort(-w,1)[:,4:]; np.put_along_axis(w,o,0,1); w/=w.sum(1,keepdims=True); out.update({f'{i}_v':v,f'{i}_q':q,f'{i}_w':w.astype(F)}); names.append([g,n,sorted(sh)])
        if uv is not None: out[f'{i}_uv']=uv
        for k,x in sh.items(): out[f'{i}_s_{k}']=x
    out['names']=json.dumps(names); out['bones']=json.dumps({k:[np.asarray(a).tolist(),np.asarray(b).tolist(),p] for k,(a,b,p) in BONES.items()}); np.savez(B('model.npz'),**out); t=lambda q:int((q[:,3]>=0).sum()+len(q)); print('triangles',sum(t(out[f'{i}_q']) for i in range(len(names))),'bones',len(BONES))
    np.savez(B('joints.npz'),U1=S.U1,U2=S.U2,HB=S.HB)                                          # for bas_anim.py (Blender's Python has no scipy)

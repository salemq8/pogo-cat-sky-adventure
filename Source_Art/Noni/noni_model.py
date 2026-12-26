"""Noni, step 5: joins the parts, skin weights (max 4 bones) and expression targets -> build/model.npz"""
import numpy as np, os, json
import noni_shape as S
H=os.path.dirname(os.path.abspath(__file__)); B=lambda n:os.path.join(H,'build',n); F=np.float32; W=lambda *a:np.array(a,float); NT=9
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
KNOT=W(.0985,.0520,1.2690)                                                                    # knot of the scarf, on her LEFT
SA=[KNOT+W(*a) for a in ((.006,.002,-.002),(.044,-.002,-.010),(.082,-.002,-.034),(.112,.006,-.076))]; SB=[KNOT+W(*a) for a in ((.004,-.006,-.012),(.020,-.026,-.052),(.038,-.034,-.098),(.050,-.030,-.148))]
CA,CB=W(-.1330,.2230,1.2430),W(.1330,.2450,.9680)                                             # ends of the drawing case: RIGHT shoulder -> LEFT hip
BONES={'root':(W(0,.115,.70),W(0,.115,.80),None),'pelvis':(S.M_([0,.118,.925]),S.M_([0,.112,1.005]),'root'),'spine':(S.M_([0,.108,1.005]),S.M_([0,.092,1.095]),'pelvis'),'chest':(S.M_([0,.092,1.095]),S.M_([0,.100,1.225]),'spine'),'head':(W(0,.106,1.280),W(0,.110,1.50),'chest'),
 'scarf':(W(0,.104,1.265),W(0,.104,1.300),'chest'),'case':((CA+CB)/2,CA,'chest'),'caseA':(CA,CA+W(0,0,.02),'chest'),'caseB':(CB,CB+W(0,0,.02),'pelvis')}
for k,P_ in (('A',SA),('B',SB)):
    for i in range(3): BONES[f'scarf{k}{i+1}']=(P_[i],P_[i+1],f'scarf{k}{i}' if i else 'scarf')
for s,n in ((1,'.L'),(-1,'.R')):
    m=lambda v:np.asarray(v)*[s,1,1]; E0=S.EC-S.EA*.070; BONES['ear'+n]=(m(E0),m(S.EC),'head'); BONES['eartip'+n]=(m(S.EC),m(S.EC+S.EA*.075),'ear'+n); BONES['eye'+n]=(m(W(.084,.0,1.452)),m(W(.084,-.08,1.452)),'head')
    BONES['upperarm'+n]=(m(S.SH),m(S.EL),'chest'); BONES['elbow'+n]=(m(S.EL),m(S.EL+S.U2*.03),'upperarm'+n); BONES['lowerarm'+n]=(m(S.EL),m(S.WR),'upperarm'+n); BONES['hand'+n]=(m(S.WR),m(S.WR+S.U2*.045),'lowerarm'+n); BONES['toes'+n]=(m(S.WR+S.U2*.045),m(S.WR+S.U2*.090),'hand'+n)
    d=S.nz(S.FO-S.KN); BONES['upperleg'+n]=(m(S.HI),m(S.KN),'pelvis'); BONES['knee'+n]=(m(S.KN),m(S.KN+d*.03),'upperleg'+n); BONES['lowerleg'+n]=(m(S.KN),m(S.FO),'upperleg'+n); BONES['foot'+n]=(m(S.FO),m(S.FO+[0,-.10,-.02]),'lowerleg'+n)
for i in range(NT): BONES[f'tail{i+1}']=(S.TAIL[i],S.TAIL[i+1],f'tail{i}' if i else 'pelvis')
NB=list(BONES); I={n:i for i,n in enumerate(NB)}; Z=lambda v:np.zeros((len(v),len(NB)))
def smooth(w,q,it):
    e=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,3]],q[:,[3,0]]]); e=e[(e>=0).all(1)]; e=np.concatenate([e,e[:,::-1]]); n=np.bincount(e[:,0],minlength=len(w))[:,None]
    for _ in range(it): a=np.zeros_like(w); np.add.at(a,e[:,0],w[e[:,1]]); w=.4*w+.6*a/np.maximum(n,1)
    return w
def cap(v,a,b,r): d=b-a; t=np.clip((v-a)@d/(d@d),0,1); return np.linalg.norm(v-a-t[:,None]*d,axis=1)-r
def w_body(v):
    d=Z(v)+9; z=v[:,2]; tor=np.minimum(cap(v,S.M_([0,.115,.955]),S.M_([0,.095,1.10]),.100),cap(v,S.M_([0,.095,1.10]),W(0,.106,1.30),.066)); T=Z(v)
    for n,s in (('.L',1),('.R',-1)):
        m=np.array([s,1,1]); d[:,I['upperarm'+n]]=cap(v,(S.SH+S.U1*.012)*m,S.EL*m,.042); d[:,I['lowerarm'+n]]=cap(v,S.EL*m,S.WR*m,.040); d[:,I['hand'+n]]=cap(v,(S.WR+S.U2*.012)*m,(S.WR+S.U2*.036)*m,.044); d[:,I['toes'+n]]=cap(v,(S.WR+S.U2*.066)*m,(S.WR+S.U2*.080)*m,.032)
        d[:,I['upperleg'+n]]=cap(v,(S.HI+[.006,-.004,-.028])*m,S.KN*m,.066); d[:,I['lowerleg'+n]]=cap(v,S.KN*m,(S.FO+[0,0,.03])*m,.050); d[:,I['foot'+n]]=cap(v,(S.FC+[0,.03,-.010])*m,(S.FC+[0,-.05,-.010])*m,.052)
    td=np.full(len(v),9.); tt=np.zeros(len(v)); n=len(S.TC)
    for i in range(n-1):
        a,b=S.TC[i],S.TC[i+1]; e=b-a; t=np.clip((v-a)@e/(e@e),0,1); q=np.linalg.norm(v-a-t[:,None]*e,axis=1)-S.TRR[i]; k=q<td; td[k]=q[k]; tt[k]=((i+t)/(n-1)*NT)[k]
    td=np.where(v[:,1]<.195,9,td); s=.012; wt=np.exp(-np.clip(d,-.1,1)/s); wT=np.exp(-np.clip(tor,-.1,1)/s); wa=np.exp(-np.clip(td,-.1,1)/s)
    a=st(S.Zm(.950),S.Zm(1.050),z); b=st(S.Zm(1.045),S.Zm(1.140),z); wt[:,I['pelvis']]=wT*(1-a); wt[:,I['spine']]=wT*a*(1-b); wt[:,I['chest']]=wT*a*b
    for i in range(NT): wt[:,I[f'tail{i+1}']]=wa*(np.where((tt<.5) if i==0 else (tt>NT-.5),1,np.clip(1-np.abs(tt-(i+.5)),0,1)) if i in(0,NT-1) else np.clip(1-np.abs(tt-(i+.5)),0,1))
    for n in NB:
        if n[:4] in('root','head','scar','case','eart','ear.','eye.','elbo','knee'): wt[:,I[n]]=0
    return wt/wt.sum(1,keepdims=True)
def halves(w):
    """hands the middle of every elbow and knee to the half-way bone, which keeps the joint round"""
    for s in ('.L','.R'):
        for h,u,l in (('elbow','upperarm','lowerarm'),('knee','upperleg','lowerleg')): a,b=w[:,I[u+s]].copy(),w[:,I[l+s]].copy(); S_=a+b; f=b/np.maximum(S_,1e-9); w[:,I[u+s]]=S_*np.maximum(0,1-2*f); w[:,I[h+s]]=S_*(1-np.abs(2*f-1)); w[:,I[l+s]]=S_*np.maximum(0,2*f-1)
    return w
def w_head(v):
    w=Z(v); w[:,I['head']]=1; r=np.hypot(v[:,0],v[:,1]-.107); c=st(1.292,1.250,v[:,2])*st(.100,.076,r); w*=1-c[:,None]; w[:,I['chest']]+=c
    for s,n in ((1,'.L'),(-1,'.R')):
        q=S.earspace((v*[s,1,1]).astype(F)); e=st(-.050,.005,q[:,2])*st(.030,.004,S.EAR(q))*(v[:,0]*s>.03); t=st(-.005,.055,q[:,2])*e; w*=1-e[:,None]; w[:,I['ear'+n]]+=e-t; w[:,I['eartip'+n]]+=t
    return w
if __name__=='__main__':
    P=[]; quad=lambda n:(lambda d:(d['v'].astype(float),d['q']))(np.load(B(f'quad_{n}.npz'))); face=dict(np.load(B('face.npz'))); one=lambda b,v:(lambda w:(w.__setitem__((slice(None),I[b]),1.0),w)[1])(Z(v)); flip=lambda q:(lambda r,t:(r.__setitem__(t,np.concatenate([q[t][:,[2,1,0]],q[t][:,3:]],1)),r)[1])(q[:,::-1].copy(),q[:,3]<0)
    v,q=quad('body'); P.append(('Body','body',v,q,None,halves(smooth(w_body(v),q,5)),{}))
    v,q=quad('head'); 
    P.append(('Head','head',v,q,None,smooth(w_head(v),q,2),S.expr(v)))
    KEYS=('BlinkL','BlinkR','Happy','Wide','Smile','Open')
    for n in ('lashL','lashR','lidL','lidR','mouth','lip','lowlip','phil','dimL','dimR','nose','nosL','nosR'): x=face[n+'_v'].astype(float); P.append(('Head',n,x,face[n+'_q'],face[n+'_uv'],one('head',x),{k:face[f'{n}_{k}'] for k in KEYS if f'{n}_{k}' in face}))
    for n in ('eyeL','eyeR'): x=face[n+'_v'].astype(float); P.append(('Eye'+n[-1],n,x,face[n+'_q'],face[n+'_uv'],one('head',x),{k:face[f'{n}_{k}'] for k in KEYS if f'{n}_{k}' in face}))
    out={}; names=[]
    for i,(g,n,v,q,uv,w,sh) in enumerate(P):
        a=v[q[:,1]]-v[q[:,0]]; b=v[q[:,2]]-v[q[:,0]]; nr=np.cross(a,b); c=v[q[:,:3]].mean(1)
        if n in('body','head'): ok=np.einsum('ij,ij->i',c,nr).sum()>0
        elif n[:3] in('low','lip','phi','dim','nos') and n!='nose': cc=v.reshape(-1,8,3).mean(1).repeat(8,0); ok=np.einsum('ij,ij->i',v[q[:,0]]-cc[q[:,0]],nr).sum()>0
        elif n[:3]=='las': ok=nr[:len(q)*6//13,1].sum()<0
        else: ok=nr[:,1].sum()<0
        q=q if ok else flip(q); w=np.maximum(w,0); o=np.argsort(-w,1)[:,4:]; np.put_along_axis(w,o,0,1); w/=w.sum(1,keepdims=True); out.update({f'{i}_v':v,f'{i}_q':q,f'{i}_w':w.astype(F)}); names.append([g,n,sorted(sh)])
        if uv is not None: out[f'{i}_uv']=uv
        for k,x in sh.items(): out[f'{i}_s_{k}']=x
    out['names']=json.dumps(names); out['bones']=json.dumps({k:[np.asarray(a).tolist(),np.asarray(b).tolist(),p] for k,(a,b,p) in BONES.items()}); np.savez(B('model.npz'),**out); t=lambda q:int((q[:,3]>=0).sum()+len(q)); print('triangles',sum(t(out[f'{i}_q']) for i in range(len(names))),'bones',len(BONES))
    np.savez(B('joints.npz'),U1=S.U1,U2=S.U2,HB=S.HB)                                          # for noni_anim.py (Blender's Python has no scipy)

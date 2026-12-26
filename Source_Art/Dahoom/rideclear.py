"""rideclear.py [clip] [steps]: how far hands, forearms and flower stay away from head, hair, crown, body and steering wheel over a whole clip in the car, also while the game turns his head and tips his chest (metres of the character; negative = inside)"""
import sys, numpy as np, dah_ride as DR, dah_pose as DP
from scipy.spatial import cKDTree
from dah_lib import normals
HEAD=('head','earL','earR','locks','must','browL','browR','wreath'); LOW=('lowerarm','lowtwist','wrist','hand')
def groups(r,flower=True):
    """moving parts and what they must not touch: name -> (points, normals or None)"""
    A={}; B={}
    for g,n,i,v,q,w in DR.model():
        if not DR.shown(g,n,flower): continue
        x=(r.skin(v,w)-0)/r.size
        if n in('handL','cuffL','handR','cuffR'): A.setdefault(n[-1]+' hand',[]).append(x)
        elif g=='Flower': A['flower']=[x]
        elif n in HEAD: B.setdefault('crown' if n=='wreath' else 'head',[]).append((x,normals(x,q)))
        elif n in('sweater','hem','collar','trousers'):
            nr=normals(x,q)
            for S_ in ('.L','.R'):
                k=sum(w[:,DP.BL.index(b+S_)] for b in LOW); a=sum(w[:,DP.BL.index(b+S_)] for b in LOW+('elbow','uptwist','upperarm','deltoid'))
                if n=='sweater': A.setdefault(S_[1]+' forearm',[]).append(x[k>.6]); B.setdefault(S_[1]+' arm',[]).append((x[a>.5],nr[a>.5]))
            t=sum(w[:,DP.BL.index(b)] for b in ('pelvis','spine','chest','neck','head'))>.5 if n=='sweater' else np.ones(len(x),bool); B.setdefault('body',[]).append((x[t],nr[t]))
    return {k:np.concatenate(v) for k,v in A.items()},{k:tuple(np.concatenate([o[j] for o in v]) for j in (0,1)) for k,v in B.items()}
def gap(p,q,n):
    d,i=cKDTree(q).query(p); s=((p-q[i])*n[i]).sum(1); d=np.where((s<0)&(d<.09),-np.minimum(d,-s+0),d); j=d.argmin(); return d[j],p[j]
def pairs(): return (('R hand','head'),('R hand','crown'),('R forearm','head'),('R forearm','crown'),('flower','head'),('flower','crown'),('flower','R arm'),('flower','body'),('L hand','head'),('L hand','body'),('L forearm','head'),('L hand','R arm'),('R hand','L arm'),('R hand','body'))
def check(name,steps,cases,c=None,verbose=True,**k):
    c=c or DR.CAR; worst={}
    for j in range(steps):
        t=2*np.pi*j/steps
        for st in cases:
            r=DR.seated(name,t,c,steer=st,**k); A,B=groups(r)
            for a,b in pairs():
                g,p=gap(A[a],*B[b])
                if (a,b) not in worst or g<worst[a,b][0]: worst[a,b]=(g,round(t,2),st,p.round(3))
            W=DR.wheelmesh(c,-st*c['turn'])[0]/r.size
            for a in ('L hand','R hand','flower'): g=cKDTree(W).query(A[a])[0].min(); worst[a,'wheel']=min(worst.get((a,'wheel'),(9,)),(g,round(t,2),st,0),key=lambda x:x[0])
    if verbose:
        for q,w in worst.items(): print('%-20s %+.3f  at phase %s steer %s %s'%(' - '.join(q),*w))
    return worst
if __name__=='__main__': n=sys.argv[1] if len(sys.argv)>1 else 'cheer'; check(n,int(sys.argv[2]) if len(sys.argv)>2 else 14,(-1,0,1),ik=0 if n=='cheer' else 1)

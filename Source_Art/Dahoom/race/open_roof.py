"""open_roof.py : the sedan opened for the race, step 1. From the finished car (../car/build/model.npz) the glass goes out, the roof panel between its two drawn seams is taken out,
and every pillar and rail gets thickness and an inner side, so that one looks right through the car and sees the driver from the front, the sides and behind.
Units as in ../car: 1 = 6.2 mm, x = his left, y = back, z up. open_car(D) -> dict of parts name: (material, v, t, n, uv, c, g)"""
import sys, os, json, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','car'))
from car_shape import pdist, st
from car_parts import W1, W2, W3, WF_, WR_, unit, loops
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
THICK=7.                                             # of the pillars; the bar over the windscreen is thinner, his hands pass under it
thick_=lambda p:THICK-2.7*(1-st(-22.,2.,p[:,1]))*(1-st(78.,100.,np.abs(p[:,0])))*st(226.,240.,p[:,2])
Y0,Y1,RC=-16.5,215.,15.                                             # the opening runs from the header into the rear window, corner radius
SEAM=lambda y:84.+8.*np.clip((y-78.)/101.,-1.1,1.1)**2                            # the drawn seam of the roof panel (roofpaint in car_build.py): the opening ends there
def s_roof(v):
    """signed distance in the plane to the edge of the roof opening, negative inside"""
    x,y=np.abs(v[:,0]),v[:,1]; front=Y0+1.6*(x/84.)**2; q=np.stack([x-(SEAM(y)-1.2),np.maximum(front-y,y-Y1)],1)+RC; d=np.hypot(np.maximum(q[:,0],0),np.maximum(q[:,1],0))+np.minimum(q.max(1),0)-RC; return np.where(v[:,2]>236.,d,99.)
def clip(v,t,s,*more):
    """keeps the part of the mesh where s<0, cuts triangles on the line; more = arrays that follow the vertices"""
    s=np.where(np.abs(s)<1e-3,1e-3*np.where(s<0,-1,1),s); neg=s<0; k=neg[t].sum(1); E={}; A,B,W=[],[],[]; n=len(v)
    def cut(a,b):
        q=(a,b) if a<b else (b,a)
        if q not in E: E[q]=n+len(A); A.append(q[0]); B.append(q[1]); W.append(s[q[0]]/(s[q[0]]-s[q[1]]))
        return E[q]
    out=[]
    for a,b,c in t[(k>0)&(k<3)].tolist():
        if int(neg[a])+int(neg[b])+int(neg[c])==1:
            while not neg[a]: a,b,c=b,c,a
            out.append((a,cut(a,b),cut(a,c)))
        else:
            while neg[a]: a,b,c=b,c,a
            p,q=cut(a,b),cut(a,c); out+=[(p,b,c),(p,c,q)]
    A,B,W=np.array(A,int),np.array(B,int),np.array(W)[:,None]; mix=lambda m:np.concatenate([m,m[A]*(1-W)+m[B]*W]) if len(A) else m; T=np.concatenate([t[k==3],np.array(out,int).reshape(-1,3)]); u=np.unique(T); r=np.full(n+len(A),-1); r[u]=np.arange(len(u)); return (r[T],mix(v)[u],*[mix(m)[u] for m in more])
def weld(v,t,*more,tol=.02):
    """joins the vertices that the charts of the paint map keep apart"""
    p=cKDTree(v).query_pairs(tol,output_type='ndarray'); l=connected_components(coo_matrix((np.ones(len(p)),(p[:,0],p[:,1])),(len(v),)*2),False)[1]; _,i=np.unique(l,return_index=True); t=l[t]; ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); return (v[i],t[ok],*[m[i] for m in more])
def s_glass(v):
    """distance to the edge of the nearest window opening (any of the eight), 99 elsewhere"""
    x,y,z=np.abs(v[:,0]),v[:,1],v[:,2]; o=np.full(len(v),99.); q=(y<60)&(z>185); o[q]=np.abs(pdist(WF_,x[q],z[q])); q=(y>150)&(z>200); o[q]=np.minimum(o[q],np.abs(pdist(WR_,x[q],z[q]))); q=x>60
    for W in (W1,W2,W3): o[q]=np.minimum(o[q],np.abs(pdist(W,y[q],z[q])))
    return o
def frame(bv,bt,bn):
    """walls round the windows and the roof opening and the inner side of pillars, rails and header"""
    v,t,n=weld(bv,bt,bn); n=unit(n); e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); u,c=np.unique(e,axis=0,return_counts=True); bd=np.zeros(len(v),bool); bd[u[c==1].ravel()]=True; near=np.minimum(s_glass(v),np.abs(s_roof(v)))<1.8; ok=bd&near&(v[:,2]>176); inner=v-n*thick_(v)[:,None]; V,T,N,K=[],[],[],[]; o=0; moved=np.zeros(len(v),bool)
    L=loops(t,ok); print('openings',[len(l) for l in L])
    for l in L:
        c=l[0]==l[-1]; i=np.array(l[:-1] if c else l); m=len(i)
        if m<8: continue
        p=v[i]; nn=n[i]; thick=thick_(p)[:,None]; d=np.roll(p,-1,0)-np.roll(p,1,0); g=unit(np.cross(d,nn))                     # g: along the surface, away from the opening or into it
        ctr=p.mean(0); s=np.sign(((p-ctr)*g).sum()); g=g*s                                             # g points away from the opening now
        for _ in range(2): g=unit(g+.5*(np.roll(g,1,0)+np.roll(g,-1,0)))
        r1=p-nn*.9+g*.0-g*0; r2=p-nn*(thick-.9); r3=p-nn*thick+g*.8; inner[i]=r3; moved[i]=True; a=np.arange(m); b=(a+1)%m; rows=[p,p-nn*.45-g*.5,p-nn*(thick-.45)-g*.5,r3]; nr=[unit(nn-g*.8),unit(nn*.15-g),unit(-nn*.15-g),unit(-nn-g*.6)]
        X=np.concatenate(rows); NX=np.concatenate(nr); Q=[]
        for k in range(3): Q+=[np.stack([a+k*m,a+(k+1)*m,b+k*m],1),np.stack([b+k*m,a+(k+1)*m,b+(k+1)*m],1)]
        Q=np.concatenate(Q); f=np.cross(X[Q[:,1]]-X[Q[:,0]],X[Q[:,2]]-X[Q[:,0]]); Q=Q if (f*NX[Q[:,0]]).sum()>0 else Q[:,::-1]; V.append(X); T.append(Q+o); N.append(NX); K.append(np.concatenate([np.full(m,j) for j in range(4)])); o+=len(X)
    # inner side: the skin of the glass house pushed in, seen from inside; it ends in a clean line just below the door tops and the rear shelf
    low=lambda y:np.interp(y,[-130,-90,150,200,290],[178,178,181,184,196]); c=v[t].mean(1); up=(c[:,2]>low(c[:,1])-14)&(c[:,1]>-134)&(c[:,1]<306)&(np.abs(c[:,0])<150); q=t[up][:,::-1]; k,g=np.unique(q,return_inverse=True); g=g.reshape(-1,3); X,NX=inner[k],-n[k]
    for f in (lambda p:low(p[:,1])-p[:,2],lambda p:-p[:,1]-128.,lambda p:p[:,1]-302.): g,X,NX=clip(X,g,f(X),NX)
    V.append(X); T.append(g+o); N.append(NX); K.append(np.full(len(X),9)); return np.concatenate(V),np.concatenate(T),np.concatenate(N),np.concatenate(K)
def load(path):
    D=np.load(path); P={}
    for i,(n,m) in enumerate(json.loads(str(D['meta']))): g=lambda k:D[f'{i}_{k}'].astype(np.int64 if k=='t' else float) if f'{i}_{k}' in D.files else None; P[n]=(m,g('v'),g('t'),g('n'),g('uv'),g('c'),g('g'))
    return P
def open_car(P):
    out={}
    for n,(m,v,t,nn,uv,c,g) in P.items():
        if n=='Glass_Side': q=v[t].mean(1)[:,1]>158; t=t[q]; k,j=np.unique(t,return_inverse=True); j=j.reshape(-1,3); out['Quarter']=('Paint',v[k],j,nn[k],uv[k],None,None); out['Quarter_In']=('Trim',v[k]-nn[k]*1.2,j[:,::-1],-nn[k],None,np.tile([[.075,.085,.10]],(len(k),1)),None)
        if n in ('Glass_Front','Glass_Rear','Glass_Side','Roof_Fin'): continue
        if n=='Body': t,v,nn,uv=clip(v,t,-s_roof(v),nn,uv); nn=unit(nn)
        if n=='Inside': q=v[t].mean(1); x=np.abs(q[:,0]); t=t[~((q[:,2]>177)&(q[:,1]>-126)&(q[:,1]<300)&((x<141.5)|((x<150)&((q[:,1]<-50)|(q[:,1]>-41)))))]
        out[n]=(m,v,t,nn,uv,c,g)
    v,t,n,k=frame(out['Body'][1],out['Body'][2],out['Body'][3]); col=np.array([[15,13,12],[17,15,14],[22,20,19],[30,27,26]]+[[0,0,0]]*5+[[34,31,30]])/255.; out['Frame']=('Trim',v,t,n,None,col[k],np.zeros(len(v))); return out
def save(P,path): np.savez_compressed(path,meta=json.dumps([(n,q[0]) for n,q in P.items()]),**{f'{i}_{k}':x for i,q in enumerate(P.values()) for k,x in zip(('v','t','n','uv','c','g'),q[1:]) if x is not None})
if __name__=='__main__':
    src=sys.argv[1] if len(sys.argv)>1 else os.path.join(H,'build0','model.npz'); P=open_car(load(src)); save(P,os.path.join(H,'open.npz')); print({n:(len(q[1]),len(q[2])) for n,q in P.items()})

"""Skeleton and skin weights shared by Salem, Omar and Dhari.
Helper bones keep the volume: every big joint has a half-way bone (deltoid, elbow, wrist, hip, knee) and the turn of the forearm is spread over the whole arm (uptwist, lowerarm, lowtwist)."""
import numpy as np, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import hand as HA
F=np.float32; W=lambda *a:np.array(a,float)
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
class Rig:
    def __init__(s,S,hip=(.166,-.02,.53),knee=(.163,-.022,.30),ankle=(.160,.02,.12),toe=(.18,-.14,.05)):
        s.S=S; a=np.radians(S.ARM); s.ca,s.sa=np.cos(a),np.sin(a); s.SH=np.array(S.SH); s.hip,s.knee=np.array(hip),np.array(knee); L1,WR=S.L1,S.L1+S.L2; B=s.BONES={}
        B['root']=(W(0,0,0),W(0,0,.2),None); B['pelvis']=(W(0,0,.56),W(0,0,.72),'root'); B['spine']=(W(0,0,.72),W(0,0,.93),'pelvis'); B['chest']=(W(0,0,.93),W(0,0,1.14),'spine'); B['neck']=(W(0,.01,1.14),W(0,0,1.22),'chest'); B['head']=(W(0,0,1.22),W(0,0,1.60),'neck')
        for sd,n in ((1,'.L'),(-1,'.R')):
            q=lambda x,y=0,z=0:s.arm2w(W(x,y,z),sd); m=lambda v:np.array(v,float)*[sd,1,1]
            B['shoulder'+n]=(m((.085,.012,1.125)),q(0),'chest'); B['deltoid'+n]=(q(0),q(.06),'shoulder'+n); B['upperarm'+n]=(q(0),q(L1),'shoulder'+n); B['uptwist'+n]=(q(L1*.55),q(L1*.9),'upperarm'+n)
            B['elbow'+n]=(q(L1),q(L1+.06),'upperarm'+n); B['lowerarm'+n]=(q(L1),q(WR),'upperarm'+n); B['lowtwist'+n]=(q(L1+S.L2*.55),q(L1+S.L2*.85),'lowerarm'+n); B['wrist'+n]=(q(WR),q(WR+.05),'lowerarm'+n); B['hand'+n]=(q(WR),q(WR+.10),'lowerarm'+n)
            for f in HA.NAMES+('thumb',):
                p=[q(*(j+[WR,0,0])) for j in HA.joints(f)]
                for k in range(3): B[f'{f}{k+1}{n}']=(p[k],p[k+1],f'{f}{k}{n}' if k else 'hand'+n)
            B['hip'+n]=(m(hip),m(np.array(hip)-[0,0,.07]),'pelvis'); B['upperleg'+n]=(m(hip),m(knee),'pelvis'); B['knee'+n]=(m(knee),m(np.array(knee)-[0,0,.06]),'upperleg'+n); B['lowerleg'+n]=(m(knee),m(ankle),'upperleg'+n); B['foot'+n]=(m(ankle),m(toe),'lowerleg'+n)
        s.NB=list(B); s.I={n:i for i,n in enumerate(s.NB)}
    def arm2w(s,q,side): v=np.stack([q[...,0]*s.ca+q[...,2]*s.sa,q[...,1],-q[...,0]*s.sa+q[...,2]*s.ca],-1)+s.SH; return v*[side,1,1]
    def Z(s,v): return np.zeros((len(v),len(s.NB)))
    def one(s,b):
        def f(v): w=s.Z(v); w[:,s.I[b]]=1; return w
        return f
    def smooth(s,w,q,it,keep=None):
        e=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,3]],q[:,[3,0]]]); e=e[(e>=0).all(1)]; e=np.concatenate([e,e[:,::-1]]); n=np.bincount(e[:,0],minlength=len(w))[:,None]; w0=w
        for _ in range(it):
            a=np.zeros_like(w); np.add.at(a,e[:,0],w[e[:,1]]); w=.4*w+.6*a/np.maximum(n,1)
            if keep is not None: w=w*(1-keep[:,None])+w0*keep[:,None]
        return w
    # ---- arm: nodes along the arm, every point lies between two of them
    def along(s,w,x,n,k):
        L1,L2=s.S.L1,s.S.L2; WR=L1+L2
        nodes=[('deltoid',.010),('upperarm',.075),('uptwist',L1*.66),('elbow',L1),('lowerarm',L1+L2*.26),('lowtwist',L1+L2*.62),('wrist',WR-.004),('hand',WR+.040)]; c=np.array([a for _,a in nodes])
        for i,(b,a) in enumerate(nodes):
            up=st(c[i-1],a,x) if i else np.ones(len(x)); dn=1-st(a,c[i+1],x) if i+1<len(nodes) else np.ones(len(x)); w[:,s.I[b+n]]+=k*np.where(x<a,up,dn) if i else k*dn
    def spine(s,w,v,k,hem=0):
        z=v[:,2]; a=st(.64,.80,z); b=st(.86,1.02,z); p=k*(1-a)
        if hem:                                                             # the hem in front rides up a little with the thighs
            h=hem*(1-st(.60,.74,z))*(1-st(-.16,.02,v[:,1])); l=st(-.10,.10,v[:,0]); w[:,s.I['hip.L']]+=p*h*l; w[:,s.I['hip.R']]+=p*h*(1-l); p=p*(1-h)
        w[:,s.I['pelvis']]+=p; w[:,s.I['spine']]+=k*a*(1-b); w[:,s.I['chest']]+=k*a*b
    def top(s,v,torso,sleeve,plain,hem=.35):
        """hoodie or shirt: torso(P) = everything but the sleeves, sleeve(arm frame), plain(P) = without hood and collar: the distance fields they were made from"""
        w=s.Z(v); rest=np.ones(len(v)); dt=torso(v.astype(F)).astype(float); hood=st(.010,.045,plain(v.astype(F)).astype(float)-dt)
        for sd,n in ((1,'.L'),(-1,'.R')):
            q=s.S.armspace(v.astype(F),sd).astype(float); x,y,z=q[:,0],q[:,1],q[:,2]; ds=sleeve(q.astype(F)).astype(float); on=(v[:,0]*sd>.02)
            far=st(-.030,.045,dt-ds)*on                                     # 1 on the sleeve, 0 on the body
            u=x+.42*z+.004; inn=st(-.075,.075,u)                            # the armhole is slanted: on top it starts at the neck, below it is the armpit
            arm=far*inn; sh=(1-arm)*np.exp(-np.maximum(0,-u-.01)/.055)*st(-.10,.02,z)*on*st(.03,.12,v[:,0]*sd)*np.exp(-np.maximum(0,dt-.03)/.05)*(.85-.50*hood)
            s.along(w,np.maximum(x,0),n,arm); w[:,s.I['shoulder'+n]]+=sh; rest-=arm+sh
        s.spine(w,v,np.maximum(rest,0),hem); return s.norm(w)
    def norm(s,w): w=np.maximum(w,0); return w/w.sum(1,keepdims=True)
    def skin_arm(s,q):
        """bare forearm and hand of the left arm, in the arm frame"""
        w=s.Z(q); WR=s.S.L1+s.S.L2; h=q-[WR,0,0]; s.along(w,q[:,0],'.L',np.ones(len(q))); hw=HA.weights(h); k=w[:,s.I['hand.L']].copy(); w[:,s.I['hand.L']]=k*hw[:,0]
        for i,b in enumerate(HA.bones()): w[:,s.I[b+'.L']]+=k*hw[:,1+i]
        return w
    def trousers(s,v):
        w=s.Z(v); hz,kz=s.hip[2],s.knee[2]; zz=v[:,2]+.42*v[:,1]; side=st(-.035,.035,v[:,0]); c=[hz+.045,hz-.045,hz-.115]; kn=v[:,2]-.10*(v[:,1]+.02)
        a=st(c[1],c[0],zz); b=st(c[2],c[1],zz); k1=1-st(kz+.004,kz+.065,kn); k2=1-st(kz-.060,kz-.002,kn); w[:,s.I['pelvis']]=a
        for n,k in (('.L',side),('.R',1-side)): leg=(1-a)*k; w[:,s.I['hip'+n]]+=leg*b; r=leg*(1-b); w[:,s.I['upperleg'+n]]+=r*(1-k1); w[:,s.I['knee'+n]]+=r*k1*(1-k2); w[:,s.I['lowerleg'+n]]+=r*k1*k2
        return w
    def mirror(s,w):
        o=w.copy()
        for n in s.NB:
            if n.endswith('.L'): r=n[:-1]+'R'; o[:,s.I[n]],o[:,s.I[r]]=w[:,s.I[r]],w[:,s.I[n]]
        return o
    def top4(s,w): w=np.maximum(w,0).copy(); o=np.argsort(-w,1)[:,4:]; np.put_along_axis(w,o,0,1); return w/w.sum(1,keepdims=True)
    def table(s): return {k:[a.tolist(),b.tolist(),p] for k,(a,b,p) in s.BONES.items()}

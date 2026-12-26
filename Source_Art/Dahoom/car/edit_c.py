s=open('car_build.py',encoding='utf8').read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:70]); s=s.replace(a,b)
r("dark=lambda p:(np.full(len(p),2030.),np.full(len(p),2030.)))\nOUTER","dark=lambda p:(np.full(len(p),2030.),np.full(len(p),2030.)),\n m_side=lambda p:(1090+(p[:,1]+98)*3.4,1800+(210-p[:,2])*3.4),m_front=lambda p:(1320+(p[:,0]-114)*3.4,1800+(210-p[:,2])*3.4),m_rear=lambda p:(1560+(p[:,0]-114)*3.4,1800+(210-p[:,2])*3.4))\nOUTER")
r("fuel=lambda p:p[:,0])","fuel=lambda p:p[:,0],m_side=lambda p:p[:,0]+p[:,2]*.2,m_front=lambda p:-p[:,1],m_rear=lambda p:p[:,1])")
r("def openings(v,t):",'''def mirror_paint(p,n,kind):
    """the drawn mirror: its outline in the drawing and that of the model are not quite the same height, so z is stretched to fit"""
    x,y,z=p.T; zf=212.5-(208.2-z)/.93
    if kind==6: c=pick('m_side',387.2+(y+63.8)*1.0-63.8,376.5-(205.4-(208.2-z)*(205.4-175.2)/(208.2-177.6)))
    elif kind==7: c=pick('m_front',385.5+1.521*(136.1+(x-136.1)*(179.8-136.1)/(178.4-136.1)),447-1.521*zf)
    else: c=pick('m_rear',374+1.521*(133+(x-134)*(169.8-133)/(178.4-134)),447.5-1.521*(211.4-(208.2-z)*(211.4-182.3)/(208.2-178.3)))
    if kind==8: d=pdist(P.MGL,x,z); e=np.clip((4.6-d)/1.2+.5,0,1)*(d>0); c=np.where((d>0)[:,None],np.array([33.,30.,28.]),c); e=np.clip(1-np.abs(d-1.6)/2.2,0,1); e=np.clip(e*2.2,0,1); c=c*(1-e)[:,None]+INK*e[:,None]
    low=st(-.35,-.75,n[:,2]); return c*(1-low)[:,None]+np.array([15.,13.,12.])*low[:,None]
def relook(name,v,t,ang,M):
    """normals and colours for a thinned part: colours from the nearest place of the dense part that faces the same way"""
    from car_more import autonorm; from scipy.spatial import cKDTree
    o=np.concatenate([M[name+'_v'],M[name+'_n']*1.4],1); tr=cKDTree(o); a,b,n,_=autonorm(v.astype(float),t,ang); d,i=tr.query(np.concatenate([a,n*1.4],1),k=3); w=1/(d+.05); w/=w.sum(1,keepdims=True); return a,b,n,(M[name+'_c'][i]*w[...,None]).sum(1),(M[name+'_g'][i]*w).sum(1)
def openings(v,t):''')
r("    img=np.zeros((N,N,3))\n",'''    # mirrors: housing seen from the side, the front and the back, glass
    a,b=D['mirror_v'].astype(float),D['mirror_t']; g=grad(S.mirror,a); f=S.mirror(*a.T); a2=onto(S.mirror,a,3); e=np.sort(np.concatenate([b[:,[0,1]],b[:,[1,2]],b[:,[2,0]]]),1); uq,cc=np.unique(e,axis=0,return_counts=True); mb=np.zeros(len(a),bool); mb[uq[cc==1].ravel()]=True; a=np.where(mb[:,None],a,a2); gn=unit(grad(S.mirror,a)); fn=np.cross(a[b[:,1]]-a[b[:,0]],a[b[:,2]]-a[b[:,0]]); fn=unit(fn); ch=np.stack([fn[:,0]*1.0+np.maximum(fn[:,2],0)*.2,-fn[:,1]*1.15,fn[:,1]*1.3],1).argmax(1); X=[]; o=0
    for i,nm in enumerate(('m_side','m_front','m_rear')):
        k,g=np.unique(b[ch==i],return_inverse=True); g=g.reshape(-1,3); uu,vv=CH[nm](a[k]); raster(uu,vv,OUTER[nm](a[k]),g,a[k],gn[k],pos,nor,dep,cov,cid,6+i); X.append((a[k],g+o,gn[k],np.stack([uu,vv],1))); o+=len(k)
    A2,T2,N2,U2=[np.concatenate(q) for q in zip(*X)]; parts.append(('Mirrors','Paint',np.concatenate([A2,A2*m]),np.concatenate([T2,T2[:,::-1]+len(A2)]),np.concatenate([N2,N2*m]),np.concatenate([U2,U2]),None,None))
    a,b=D['mglass_v'].astype(float),D['mglass_t']; gn=np.tile([0.,1.,-.05],(len(a),1)); uu,vv=CH['m_rear'](a); raster(uu,vv,a[:,1],b,a,gn,pos,nor,dep,cov,cid,8); U2=np.stack([uu,vv],1); parts.append(('Mirror_Glass','Glass',np.concatenate([a,a*m]),np.concatenate([b,b[:,::-1]+len(a)]),np.concatenate([gn,gn*m]),np.concatenate([U2,U2]),None,None))
    img=np.zeros((N,N,3))
''')
r("(5,lambda p,n:glass(p,'back'))):","(5,lambda p,n:glass(p,'back')),(6,lambda p,n:mirror_paint(p,n,6)),(7,lambda p,n:mirror_paint(p,n,7)),(8,lambda p,n:mirror_paint(p,n,8))):")
r("(('Lamp_Housing','Trim','lamp_dark'),('Lamp_Lights','Light','lamp_light'),('Grille','Trim','grille'),('Details','Trim','detail'),('Reflectors','Light','reflect')): a,b,n_,c,g=G(k); half(nm,mat,a,b,n_,c,g)","(('Lamp_Housing','Trim','lamp_dark'),('Lamp_Lights','Light','lamp_light'),('Grille','Trim','grille'),('Details','Trim','detail'),('Reflectors','Light','reflect')): a,b,n_,c,g=G(k) if k[:4]!='lamp' else relook(k,D[k+'_v'],D[k+'_t'],34. if k=='lamp_dark' else 40.,M); half(nm,mat,a,b,n_,c,g)")
r("    np.savez(S.B('model.npz')",'''    a,b=D['fin_v'].astype(float),D['fin_t']; n_=unit(grad(S.fin,a)); k=st(250,268,a[:,2]); fr=np.maximum(-n_[:,1],0)*.35+np.maximum(n_[:,2],0)*.3; parts.append(('Roof_Fin','Trim',a,b,n_,None,np.array([24,21,20])/255.*(1-k)[:,None]+np.array([54,50,48])/255.*(k*(1+fr))[:,None],np.zeros(len(a))))
    for y,cn,q in ((S.WF,'cal_f','F'),(S.WR,'cal_r','R')):
        for sd in (1,-1):
            for k,nm in (('wheel','Wheel_'),(cn,'Caliper_')): a,b,n_,c,g=G(k); w=np.array([sd,1.,1.]); parts.append((nm+q+('L' if sd>0 else 'R'),'Trim',a*w+[sd*151.,y,S.WZ],b if sd>0 else b[:,::-1],n_*w,None,c,g))
    np.savez(S.B('model.npz')''')
open('car_build.py','w',encoding='utf8',newline='').write(s)
l=open('look.py',encoding='utf8').read(); i=l.index("    mi=np.array([-1.,1,1])\n"); j=l.index("    return P\ndef render"); l=l[:i]+l[j:]; open('look.py','w',encoding='utf8',newline='').write(l)

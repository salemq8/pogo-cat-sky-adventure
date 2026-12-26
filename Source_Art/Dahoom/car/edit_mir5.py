"""one-off (do not run again): back of the mirror without a jagged border, no gaps round its glass, clean edge of the boot lip"""
def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:100]); return s.replace(a,b)
s=open('car_build.py',encoding='utf8').read()
s=r(s,"np.where(c[:,1]>0,fn[:,1],-1)],1)\n","np.where(c[:,1]>0,fn[:,1],-1)+.45*((c[:,1]>318)&(c[:,2]>183)&(fn[:,1]>.3))],1)\n")
s=r(s,"    if kind==8: d=pdist(P.MGL,x,z); c=np.where((d>0)[:,None],np.array([33.,30.,28.]),pick('m_rear',","    k=st(.12,.48,n[:,1])[:,None]; c=c*(1-k)+np.array([33.,30.,28.])*k; k=st(-.25,-.6,n[:,0])[:,None]*(1-k); c=c*(1-k)+np.array([27.,24.5,23.])*k\n    if kind==8: d=pdist(P.MGL,x,z); c=np.where(((d>0)|(n[:,1]<.75))[:,None],c,pick('m_rear',")
s=r(s,"e=np.clip(e*2.2,0,1); c=c*(1-e)[:,None]+INK*e[:,None]\n    low=st(","e=np.clip(e*2.2,0,1)*(n[:,1]>.3); c=c*(1-e)[:,None]+INK*e[:,None]\n    low=st(")
s=r(s,"    half=lambda nm,mat,a,b,n_,c,g:parts.append(","    a,b=D['mglass_v'].astype(float),D['mglass_t']; ce=(a.min(0)+a.max(0))/2; a=ce+(a-ce)*[1.07,1.,1.07]-[0.,1.3,0.]; VV.append(a); TT.append(b+o); NN.append(np.tile([0.,1.,0.],(len(a),1))); CC.append(np.tile(dk(12,10,9),(len(a),1))); o+=len(a)          # dark plate behind the mirror glass\n    half=lambda nm,mat,a,b,n_,c,g:parts.append(")
open('car_build.py','w',encoding='utf8',newline='').write(s)

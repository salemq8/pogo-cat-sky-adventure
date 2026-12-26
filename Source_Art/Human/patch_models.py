"""One-off: weights, rig, paint and build of the three characters use the shared files."""
import re
H='E:/PogoCat/Source_Art/'
for n in ('Salem','Omar','Dhari'):
    l=n.lower(); top='tee' if n=='Dhari' else 'hoodie'
    # shape: the body without the sleeves, for the weights
    p=f'{H}{n}/{l}_shape.py'; s=open(p,encoding='utf8').read()
    if 'arms=True' not in s:
        s=s.replace(f'def {top}(P):',f'def {top}(P,arms=True):',1); a=s.index(f'def {top}(P,arms'); t=s[a:]; m=re.search(r"d=smin\(d,cone\(Q,.*?\),\.06\)\n",t); t=t.replace(m.group(0),m.group(0)[:-1]+' if arms else d\n',1); t=t.replace('d=smin(d,s,k)\n','d=smin(d,s,k) if arms else d\n',1); s=s[:a]+t; open(p,'w',encoding='utf8').write(s)
    # model
    p=f'{H}{n}/{l}_model.py'; s=open(p,encoding='utf8').read()
    if 'import rig' not in s:
        a=s.index("an=np.radians(S.ARM)"); b=s.index('def one(b)'); c=s.index('def w_foot'); hip={'Salem':'','Omar':',hip=(.160,-.01,.55),knee=(.168,-.022,.335),ankle=(.172,.025,.145),toe=(.196,-.13,.05)'}.get(n,',hip=(.160,-.01,.55),knee=(.168,-.022,.335),ankle=(.172,.025,.145),toe=(.196,-.13,.05)')
        s=s[:a]+f"import sys; sys.path.insert(0,os.path.join(H,'..','Human')); import rig as RG\nR=RG.Rig(S{hip}); BONES,NB,I,Z,W,arm2w,smooth,one,mirrorw=R.BONES,R.NB,R.I,R.Z,RG.W,R.arm2w,R.smooth,R.one,R.mirror\n"+s[c:]
        a=s.index('def mirrorw(w):'); b=s.index('# ---- assembly'); s=s[:a]+s[b:]
        s=re.sub(r"v,q=quad\('(hoodie|tee)'\); w=smooth\(w_\w+\(v\),q,5\);",f"v,q=quad('{top}'); w=smooth(R.top(v,lambda P:S.{top}(P,False),S.sleeve,S.TORSO),q,7);",s)
        s=s.replace("w=smooth(w_trousers(v),q,3)","w=smooth(R.trousers(v),q,4)").replace("w0=smooth(w_hand(v0),q0,2)","w0=smooth(R.skin_arm(v0),q0,2)").replace("one('lowerarm.L')(face[n+'_v'])","R.skin_arm(np.repeat([[S.WR-.036,0,0.]],len(face[n+'_v']),0))")
        s=s.replace("w=np.maximum(w,0); o=np.argsort(-w,1)[:,4:]; np.put_along_axis(w,o,0,1); w/=w.sum(1,keepdims=True)","w=R.top4(w)")
        open(p,'w',encoding='utf8').write(s)
    # paint
    p=f'{H}{n}/{l}_paint.py'; s=open(p,encoding='utf8').read()
    if 'S.fj' in s:
        a=s.index("    k=np.flatnonzero(PN=='hand'+L)"); b=s.index("    C[k]=c\n",a)
        s=s[:a]+'''    k=np.flatnonzero(PN=='hand'+L); q=S.armspace(P[k],s); hh=q-np.array([S.WR,0,0],F); nz=NR[k][:,0]*s*np.sin(np.radians(S.ARM))+NR[k][:,2]*np.cos(np.radians(S.ARM)); c=shade(SKIN,SKD,k,.30,.90); palm=st(-.15,-.6,nz)*st(-.01,.03,hh[:,0]); c=mix(c,hx('F59E6C'),.50*palm)
    l=np.hypot(hh[:,0]-.020,hh[:,1]+.066)-.048; c=mix(c,SKD,.50*palm*np.exp(-(l/.0020)**2)*(hh[:,1]>-.050)*(hh[:,0]<.066)); l2=hh[:,0]-.074-.012*np.sin(hh[:,1]*24+.4); c=mix(c,SKD,.35*palm*np.exp(-(l2/.0019)**2)*(np.abs(hh[:,1]-.008)<.044))
    for f in S.FING:                                                        # creases inside the finger joints, warmer tips
        jt=S.HA.joints(f); rr=S.HA.radii(f)
        for a,b,e,r in ((jt[0],jt[1],jt[2],rr[1]),(jt[1],jt[2],jt[3],rr[2])): u=(e-a)/np.linalg.norm(e-a); t=(hh-b)@u; lat=np.linalg.norm(hh-b-t[:,None]*u,axis=1); c=mix(c,SKD,.30*(lat<r*1.25)*np.exp(-(t/.0018)**2)*st(-.2,-.6,nz))
        u=(jt[3]-jt[2])/np.linalg.norm(jt[3]-jt[2]); lat=(hh-jt[3])-((hh-jt[3])@u)[:,None]*u; c=mix(c,SKR,.26*(np.linalg.norm(lat,axis=1)<rr[3]*1.35)*st(-.018,.016,(hh-jt[3])@u))
'''+s[b:]; open(p,'w',encoding='utf8').write(s)
    print(n,'ok',[x for x in ('S.fj','S.THUMB') if x in s])

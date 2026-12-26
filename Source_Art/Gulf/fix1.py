s=open('gulf_items.py',encoding='utf8').read()
i=s.index("def wing(s):"); j=s.index("I['Item_WingL']=wing(1)")
s=s[:i]+'''def wing(s):
    w=G(); N,M=16,6
    def P(i,j,top):
        u=i/N; v=j/M; lead=-.13+.10*u*u-.06*math.sin(u*3.1); ch=.24*(1-.55*u**2.4); y=lead+ch*v; z=.05*math.sin(u*math.pi*.9)+(.026*(1-u*.6)*math.sin(math.pi*min(1,v*.9+.08)) if top else -.012*(1-u)); return (s*(.0+u*.74),y,z)
    for top in (1,0):
        vs=[P(i,j,top) for i in range(N+1) for j in range(M+1)]; fs=[(i*(M+1)+j,(i+1)*(M+1)+j,(i+1)*(M+1)+j+1,i*(M+1)+j+1) for i in range(N) for j in range(M)]
        w.two((vs,fs),(lambda p:mix(hexc('8E6242'),BR,sst(-.05,.10,p.y))) if top else (lambda p:mix(CR,hexc('D9B98C'),sst(-.05,.10,p.y))))
    # long rounded feathers, fanned from the wrist
    for k in range(11):
        u=.06+.90*k/10; x=u*.74; lead=-.13+.10*u*u-.06*math.sin(u*3.1); y=lead+.24*(1-.55*u**2.4)-.03; z=.05*math.sin(u*math.pi*.9); L=(.10+.05*u if k<6 else .15+.035*(k-5)); t=math.radians(0 if k<5 else (k-4)*11); d=V((s*math.sin(t),math.cos(t),-.02)); q=V((s*x,y,z)); w.solid(tube([q,q+d*L*.6,q+d*L],[.036,.040,.020],seg=10,sub=2,caps=3,flat=.22),(lambda p,a=q,l=L:mix(BR,BRD,sst(.35,.8,(p-a).length/l))))
    return w
'''+s[j:]
s=s.replace("lathe([(.17,.045),(.155,.08),(.045,.60),(.035,.625),(.001,.63)],seg=26)","lathe([(.17,.045)]+[(.155-(z-.08)*.2115,z) for z in (.08,.14,.195,.205,.26,.305,.315,.36,.415,.425,.46,.495,.505,.56,.60)]+[(.035,.625),(.001,.63)],seg=26)")
s=s.replace("(.24,.13),(.245,.34),(.23,.355),(.245,.37),(.24,.60)","(.24,.128),(.243,.135),(.246,.24),(.243,.335),(.24,.345),(.23,.355),(.245,.37),(.246,.48),(.24,.595),(.238,.605)")
open('gulf_items.py','w',encoding='utf8').write(s)

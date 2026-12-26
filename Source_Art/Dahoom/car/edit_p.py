def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
p=open('car_parts.py',encoding='utf8').read()
i=p.index('def taillamp(v,n):'); j=p.index('OPEN=dict(',i)
p=p[:i]+'''# measured edges of the red lens (tail_fit.py, tail_fit2.py): inner and outer edge on the corner, upper and lower edge of the arm along the side
TLN=[(112.,-9.4,-3.2),(115,-9.8,-.2),(118,-10.1,2.2),(124,-10.4,4.8),(130,-10.4,6.6),(137,-10.2,7.9),(144,-10.2,9.1),(151,-10.2,10.1),(158,-10.3,11.4),(163,-10.4,13.),(170,-10.3,15.),(182,-10.,15.)]
TLU=pc([(278,181.6),(284,181.2),(290,181.),(296,180.7),(302,180.2),(308,179.6),(314,178.9),(320,178.1),(326,176.9),(332,175.),(340,173.6)]); TLO=pc([(278,180.8),(282.4,178.6),(284,176.9),(288,174.8),(292,173.),(296,171.7),(300,170.5),(304,169.4),(308,168.2),(312,166.9),(316,165.),(319,161.),(322,155.),(326,148)])
def taillamp(v,n):
    f=(v[:,1]>235)&(v[:,0]>95); a=strip('r',v,TLN,114.2,184.); b=where_((n[:,0]>.12)&(v[:,1]<334)&(v[:,0]>130)&(v[:,2]>146),np.maximum((TLO(v[:,1])-v[:,2])*.86,281.6-v[:,1])); w=st(322,334,v[:,1]); top=TLU(v[:,1])*(1-w)+RT0(v[:,0])*w; return where_(f,S.smax(sm3(a,b,2.5),(v[:,2]-top)*.96,3.))
RT0=pc([(126,172.4),(131,173.6),(137,174.9),(143,176.3),(149,177.3),(153,177.6),(158,178.)])
'''+p[j:]
open('car_parts.py','w',encoding='utf8',newline='').write(p)
m=open('car_more.py',encoding='utf8').read()
i=m.index("    v,t=local((96,266,104),(168,352,190),h); n=nrm(v); L=taillamp(v,n)"); j=m.index("return A,D,TBs,TBr",i); m=m[:i]+"    "+m[j:]
m=r(m,"return A,D,TBs,TBr","return A,D"); m=r(m,"LA,LD,TA,TB_=lamps(); G=grilles()","LA,LD=lamps(); import tail; TA,TB_,TC,TD=tail.build(Part); G=grilles()"); m=r(m,"lamp_tbase=TA,lamp_tbar=TB_,","tbase=TA,tbar=TB_,tarm=TC,tback=TD,")
open('car_more.py','w',encoding='utf8',newline='').write(m)
t=open('thin.py',encoding='utf8').read(); t=r(t,"('lamp_light','lamp_dark','lamp_tbase','lamp_tbar')","('lamp_light','lamp_dark')"); open('thin.py','w',encoding='utf8',newline='').write(t)
b=open('car_build.py',encoding='utf8').read()
b=r(b,"('Tail_Lamp','Light','lamp_tbase'),('Tail_Light','Light','lamp_tbar'),('Grille','Trim','grille'),('Details','Trim','detail'),('Reflectors','Light','reflect')): a,b,n_,c,g=G(k) if k[:4]!='lamp' else relook(","('Tail_Lamp','Light','tbase+tarm'),('Tail_Light','Light','tbar'),('Grille','Trim','grille'),('Details','Trim','detail+tback'),('Reflectors','Light','reflect')): a,b,n_,c,g=GG(k) if k[:4]!='lamp' else relook(")
b=r(b,"    G=lambda k:tuple(M[k+'_'+q] for q in 'vtncg')\n","    G=lambda k:tuple(M[k+'_'+q] for q in 'vtncg')\n    def GG(k): L=[G(q) for q in k.split('+')]; off=np.cumsum([0]+[len(q[0]) for q in L]); return tuple(np.concatenate([q[i]+(o if i==1 else 0) for q,o in zip(L,off)]) for i in range(5))\n")
open('car_build.py','w',encoding='utf8',newline='').write(b)
s=open('mesh.sh',encoding='utf8').read(); s=r(s," lamp_tbase=420 lamp_tbar=520",""); open('mesh.sh','w',encoding='utf8',newline='').write(s); print('ok')

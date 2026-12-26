p=open('car_parts.py',encoding='utf8').read()
def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:80]); return s.replace(a,b)
p=r(p,"def tailbar(v,n):","ARM=lambda x:np.where(x<142,142-(142-x)*1.42,x)                                  # the arm towards the plate is a little shorter than in the rear drawing: the two rear corner views show almost none\ndef tailbar(v,n):")
p=r(p,"pdist(TBR_,v[:,0],v[:,2])); return where_(f,np.maximum(sm3(sm3(a,b,2.),c,1.5),(v[:,2]-RT2(v[:,0]))*.95))","pdist(TBR_,ARM(v[:,0]),v[:,2])); return where_(f,np.maximum(sm3(sm3(a,b,2.),c,1.5),(v[:,2]-RT2(ARM(v[:,0])))*.95))")
p=r(p,"pdist(TLR_,v[:,0],v[:,2])); return where_(f,np.maximum(sm3(sm3(a,b,3.),c,3.),(v[:,2]-RT1(v[:,0]))*.95))","pdist(TLR_,ARM(v[:,0]),v[:,2])); return where_(f,np.maximum(sm3(sm3(a,b,3.),c,3.),(v[:,2]-RT1(ARM(v[:,0])))*.95))")
open('car_parts.py','w',encoding='utf8',newline='').write(p)
m=open('car_more.py',encoding='utf8').read()
m=r(m,"    A,D=Part(),Part(); v,t=local((95,-352,38)","    A,D,TBs,TBr=Part(),Part(),Part(),Part(); v,t=local((95,-352,38)")
m=r(m,"A.add(p,tt,c,n=vn(p,tt),g=.55)","TBs.add(p,tt,c,n=vn(p,tt),g=.55)")
m=r(m,"raised(A,v,t,n,np.maximum(b,L+1.6),1.0,-.2,C(255,96,62),C(196,40,30),g=1.); return A,D","raised(TBr,v,t,n,np.maximum(b,L+1.6),1.0,-.2,C(255,96,62),C(196,40,30),g=1.); return A,D,TBs,TBr")
m=r(m,"LA,LD=lamps()","LA,LD,TA,TB_=lamps()"); m=r(m,"out.update(lamp_light=LA,lamp_dark=LD,","out.update(lamp_light=LA,lamp_dark=LD,lamp_tbase=TA,lamp_tbar=TB_,")
open('car_more.py','w',encoding='utf8',newline='').write(m)
t=open('thin.py',encoding='utf8').read(); t=r(t,"for k in ('lamp_light','lamp_dark'):","for k in ('lamp_light','lamp_dark','lamp_tbase','lamp_tbar'):"); open('thin.py','w',encoding='utf8',newline='').write(t)
c=open('car_build.py',encoding='utf8').read()
c=r(c,"('Lamp_Lights','Light','lamp_light'),","('Head_Lights','Light','lamp_light'),('Tail_Lamp','Light','lamp_tbase'),('Tail_Light','Light','lamp_tbar'),")
open('car_build.py','w',encoding='utf8',newline='').write(c)
open('mesh.sh','w',newline='\n').write('''#!/bin/bash
# rebuilds the shape: cutting, small parts, thinning in Blender (~20 s), then the paint and the model (~20 s)
cd /e/PogoCat/Source_Art/Dahoom/car
py -3.12 cut_all.py ${1:-2.0} & py -3.12 car_more.py & wait
py -3.12 thin.py && "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup -P dec_blender.py -- build/fine_all.npz build/dec.npz "body=9000 wind=300 back=300 side=420 grille=160 intake=60 exh=60 mirror=620 mglass=60 fin=420 lamp_light=1300 lamp_dark=3600 lamp_tbase=420 lamp_tbar=520" 2>&1 | grep -E "Error|error|Trace"
py -3.12 car_build.py
''')

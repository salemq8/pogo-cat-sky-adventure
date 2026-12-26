"""panefit.py : the measured bands (bands.py) as curves c0+c1*b+c2*b^2 for the shader; b: way down the pane, value: fraction across, from the side that is on the left when looking straight at it"""
import numpy as np
from bands import rows,BOX
want={'000':[('L',.167),('R',.48),('L2',.84),('R2',.94)],'180':[('L',.20),('R',.56),('L2',.92),('R2',.98)],'315':[('L',.107),('R',.52)],'135':[('L',.24),('R',.66)],'045':[('L',.44),('R',.83)],'225':[('L',.32),('R',.81)]}
F={}
for v,W in want.items():
    _,O=rows(v,25)
    for nm,s in W:
        P=[]; last=s; sg='up' if nm[0]=='L' else 'down'
        for b,E,_,_ in O:
            if b<.1 or b>.92: continue
            c=[f for f,k in E if k==sg and abs(f-last)<.045]
            if c: f=min(c,key=lambda q:abs(q-last)); P.append((b,f)); last=f
        P=np.array(P); k=np.polyfit(P[:,0],P[:,1],2); r=P[:,1]-np.polyval(k,P[:,0]); ok=np.abs(r)<max(2.5*r.std(),.004); k=np.polyfit(P[ok,0],P[ok,1],2); F[v,nm]=k[::-1]; print(v,nm,len(P),'%.4f, %.4f, %.4f'%tuple(k[::-1]),'rms %.4f'%(P[ok,1]-np.polyval(k,P[ok,0])).std(),' top %.3f bottom %.3f'%(np.polyval(k,0),np.polyval(k,1)))

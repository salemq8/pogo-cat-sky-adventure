# the arm of the lamp along the side: at every y the heights of the red area and of the bright bar, every drawing asked separately
import numpy as np
from tail_fit import col,project,S,P,M
for y in range(280,334,4):
    z=np.arange(150,186,.3); p,n=M.lay('side',np.stack([np.full(len(z),float(y)),z],1),S.solid0); o=[]
    for v in ('225','135','270','090'):
        m=np.array([-1.,1,1]) if v in('135','090') else 1; r=project(v,p*m); c=col(v,r[0],r[1]); face=((n*m)@r[3])<-.05; R,G,B=c.T; red=(R>70)&(R>1.75*G)&face; br=(R>215)&(G>55)&(G<150)&face
        e=lambda q:(lambda i:'-' if len(i)<2 else '%.1f..%.1f'%(z[i[0]],z[i[-1]]))(np.flatnonzero(q)); o.append(f'{v}: red {e(red)} bar {e(br)}')
    print('y',y,'x=%.1f'%p[len(z)//2+25,0],' | '.join(o))

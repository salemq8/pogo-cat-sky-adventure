import numpy as np, car_shape as S, pts
from carfit_cams import project
np.set_printoptions(precision=1,suppress=True,linewidth=200)
F={'E edge':[(450,181),(453,179.5),(460,176),(470,171.5),(480,167.5),(490,163.5),(510,161),(530,160.3)],'A line':[(468.5,168),(470,166),(475,163),(480,160),(490,157),(500,156),(530,154.5)],'F1 upper':[(444,150),(452,153),(460,156.5),(473,161.5)],'F1 lower':[(432,158),(440,159.7),(458,163),(468,165)],'B upper':[(468,165.5),(460,169.5),(450,173.5),(440,175),(420,176.5),(400,177.5)],'seam':[(443,150),(436,152.5),(432,156.5),(430,162),(428,169)],'lamp top':[(405,180),(420,180),(440,181),(450,182.5),(460,188),(466,195)],'pillar band':[(404,130),(418,143),(431,157.5)]}
for k,L in F.items():
    p=pts.cast('225',np.array(L,float)); a=np.stack(project('180',p)[:2],1); b=np.stack(project('270',p)[:2],1); c=np.stack(project('315',p)[:2],1); print(k); print(np.concatenate([np.array(L),p,a,b,c],1))

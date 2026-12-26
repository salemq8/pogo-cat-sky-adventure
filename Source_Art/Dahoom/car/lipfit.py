"""lipfit.py : where the edges of the boot lip run in 3D. x,z are read in the 180 drawing; y follows from the 225 (and mirrored 135) drawing"""
import numpy as np, car_shape as S
from carfit_cams import project
from scipy.optimize import brentq
np.set_printoptions(precision=1,suppress=True,linewidth=200)
xz=lambda L:np.array([((374-u)/1.521,(447.5-v)/1.521) for u,v in L])
A180=xz([(300,139.5),(250,142),(220,145),(210,146.5),(205,148),(200,150),(195,153),(190,156.5),(186,161)]); E180=xz([(300,145.5),(250,148.5),(220,151.5),(210,154),(200,157.5),(190,162.5),(186,165)]); D180=xz([(300,160.5),(250,161.5),(220,163.5),(200,165.5),(187,166)])
A225=np.array([(468.5,168),(470,166),(475,163),(480,160),(485,158.5),(490,157),(500,156),(530,154.5)]); E225=np.array([(450,181),(453,179.5),(460,176),(470,171.5),(480,167.5),(490,163.5),(500,161.5),(510,161),(530,160.3)]); D225=np.array([(467,177),(480,176.5),(500,175),(530,173.5)])
def solve(P,C,lo=280,hi=365):
    o=[]
    for x,z in P:
        f=lambda y:(lambda u,v:v-np.interp(u,C[:,0],C[:,1],left=np.nan,right=np.nan))(*[float(q[0]) for q in project('225',[[x,y,z]])[:2]]); ys=np.arange(lo,hi,1.); g=np.array([f(y) for y in ys]); k=np.where(np.isfinite(g[:-1])&np.isfinite(g[1:])&(g[:-1]*g[1:]<=0))[0]; o.append([x,z]+[brentq(f,ys[i],ys[i+1]) for i in k[:2]])
    return o
for n,P,C in (('line A',A180,A225),('edge E',E180,E225),('dark D',D180,D225)):
    print(n); [print('  ',np.array(r)) for r in solve(P,C)]
print('model edge SPY/SPT/SPB'); [print('  ',np.array([x,S.SPY(x),S.SPT(x),S.SPB(x)])) for x in (0,48.7,81.5,101.3,107.8,114.4,121,123.6)]
for x,y,z in ((0,341,202),(48,340,201.5),(100,335,198),(112,331,193),(120,324,188),(124,318,184)): print((x,y,z),[tuple(np.round([float(q[0]) for q in project(v,[[x,y,z]])[:2]],1)) for v in ('225','180','270','315')])

"""Silhouettes of the reference views: bounding boxes, widths by height. py -I measure.py"""
import numpy as np, glob, os, sys
from PIL import Image
from scipy.ndimage import label, binary_fill_holes
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'ref','Dahoom')
def mask(p,t=26):
    a=np.asarray(Image.open(p).convert('RGB')).astype(int); bg=np.median(np.concatenate([a[:6].reshape(-1,3),a[:,:4].reshape(-1,3)]),0); d=np.abs(a-bg).sum(-1)>t*3; l,n=label(d); s=np.bincount(l.ravel()); s[0]=0; m=l==s.argmax(); return binary_fill_holes(m),a
if __name__=='__main__':
    for f in sorted(glob.glob(R+'/Turnaround/*.png'))+sorted(glob.glob(R+'/Rig/*.png'))+sorted(glob.glob(R+'/Details/*.png')):
        m,a=mask(f); ys=np.flatnonzero(m.any(1)); xs=np.flatnonzero(m.any(0)); print(os.path.basename(f),a.shape[1],a.shape[0],'x',xs[0],xs[-1],'y',ys[0],ys[-1],'h',ys[-1]-ys[0]+1)

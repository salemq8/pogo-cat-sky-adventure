"""ringfit.py: middle line of the drawn wreath in every view against the ring of the model (pixels; + = the drawn one is higher)"""
import numpy as np, os
from PIL import Image
from scipy.ndimage import label, binary_opening, binary_closing, median_filter
import dah_wreath as W, dah_drawn as DR
H=os.path.dirname(os.path.abspath(__file__)); S=.0038
def mask(v):
    a=np.asarray(Image.open(os.path.join(H,'ref','Dahoom','Turnaround',DR.NAME[v]+'.png')).convert('RGB'),float)[:135]/255; mx,mn=a.max(-1),a.min(-1); sat=(mx-mn)/np.maximum(mx,.03); r,g,b=a[...,0],a[...,1],a[...,2]
    hue=(g-b)/np.maximum(r-b,.02)                                             # 0 red .. 1 yellow
    m=(mx>.55)&(sat>.60)&((hue>.62)|(hue<.36)|(sat>.80)|((mx>.90)&(sat>.55))); return binary_opening(binary_closing(m,iterations=2),iterations=2)
if __name__=='__main__':
    ph=np.radians(np.arange(-180,180,5)); P=np.stack([W.ring(f) for f in ph])
    for v in 'FQRUBWLZ':
        m=mask(v); a,cx,dy=DR.VIEWS[v]; a=np.radians(a); u=cx+(P[:,0]*np.cos(a)-P[:,1]*np.sin(a))/S; w=497.5+dy-P[:,2]/S; rad=np.stack([np.sin(ph),-np.cos(ph)],1); vis=rad@np.array([-np.sin(a),-np.cos(a)])
        out=[]
        for f,x,y,o in zip(np.degrees(ph),u,w,vis):
            if o<-.05 or not 3<x<334: continue
            c=np.flatnonzero(m[:,int(x)-2:int(x)+3].mean(1)>.4)
            if not len(c): out.append(f'{f:.0f}:--'); continue
            g=np.split(c,np.flatnonzero(np.diff(c)>3)+1); g=[(q[0]+q[-1])/2 for q in g if len(q)>9]
            if not g: out.append(f'{f:.0f}:--'); continue
            k=min(g,key=lambda q:abs(q-y)); out.append(f'{f:.0f}:{y-k:+.0f}')
        print(v,' '.join(out))
    Image.fromarray(np.concatenate([np.concatenate([(mask(v)[:,:330]*255).astype(np.uint8) for v in r],1) for r in ('FQRU','BWLZ')],0)).save('E:/PogoCat/Tests/dahoom/ringmask.png')

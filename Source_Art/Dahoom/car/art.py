"""art.py : the straight drawings as paint for the bodywork, 4 samples per drawing pixel -> build/art.npz
paint of the body with its thin dark lines; everything that is a separate part (wheels, lamps, glass, mirrors, exhausts), the drawn badges (the car carries none) and the outer ink line are replaced by the clean tones of tone.py. Second map: glass."""
import numpy as np, cv2, car_shape as S, tone
from tone import load, clean
from scipy.ndimage import binary_dilation, binary_erosion, distance_transform_edt, gaussian_filter
from PIL import Image
K=4
def up(a): return np.clip(cv2.resize(a.astype(np.float32),None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC),0,255)
def crisp(a,am=1.1,s=2.6):
    b=cv2.GaussianBlur(a,(0,0),s); k=np.ones((9,9),np.uint8); return np.clip(np.clip(a+am*(a-b),cv2.erode(a,k),cv2.dilate(a,k)),4,255)     # never lighter or darker than the surroundings: no halo along the lines
def flow(a,s=3.2,L=9,it=2):
    """smooths along the lines, not across them: takes the pixel steps out of enlarged edges and leaves them sharp"""
    a=a.astype(np.float32); H,W=a.shape[:2]; vv,uu=np.mgrid[:H,:W].astype(np.float32)
    for _ in range(it):
        g=cv2.GaussianBlur(a.mean(-1),(0,0),1.6); gx,gy=cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1); A,B,C=[cv2.GaussianBlur(q,(0,0),s) for q in (gx*gx,gx*gy,gy*gy)]; D=np.sqrt((A-C)**2+4*B*B); co=np.clip(D/(A+C+4.),0,1)**2; th=.5*np.arctan2(2*B,A-C)+np.float32(np.pi/2); dx,dy=(np.cos(th)*co).astype(np.float32),(np.sin(th)*co).astype(np.float32); o=a.copy(); w=1.
        for k in range(1,L+1):
            q=float(np.exp(-.5*(k/(L*.5))**2)); 
            for sg in (-1,1): o+=q*cv2.remap(a,uu+dx*k*sg,vv+dy*k*sg,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); w+=q
        a=o/w
    return a
# drawn things that must leave no trace in the paint (pixels): red lens of the tail lamp in 180 (left one) and 270, its ink ring is 6 and 5 wide; crest on the boot (180) and in the grille (000), badge on the wing (270, 090)
L180=np.array([(139.4,190),(141.2,184),(146,178.7),(150,178.8),(160,180.8),(170,182.8),(180,185),(186,187.5),(190,191),(193.8,196.8),(193.2,198.6),(185,199),(175,199.2),(169.5,199.7),(166.3,201.2),(165.2,205),(165.5,215),(166,230),(166.8,245),(167.7,260),(168.8,270),(168.6,275),(163,275.9),(157,274.7),(152.5,271.8),(149,267),(146.5,260),(144.5,250),(142.5,235),(141,220),(139.8,205),(139.1,195)],float)
L270=np.array([(667,193.6),(675,193.8),(690,194.4),(700,195),(712,196),(724,199),(732,214),(736,235),(736,256),(726,257.4),(722,256.4),(718.5,253),(714.5,245),(710,235),(705.5,225),(702,217.5),(698,212.5),(692,209.5),(684,206.8),(676,204),(671.5,201),(668.5,197.5)],float)
B000=np.array([(343,253),(428,253),(420,286),(386,295),(352,286)],float); B270=np.array([(225.5,233.),(262.5,231.8),(259.5,244.5),(254.5,250.5),(229,251)],float)
def drawn(v,uu,vv):
    """what is a part of its own or gone: left out and filled up from the surroundings"""
    p=lambda P,g,u=uu:S.pdist(P,u+.5,vv+.5)<g
    return p(L180,7.6)|p(L180,7.6,748.-uu) if v=='180' else p(B000,1.) if v=='000' else p(L270,6.4,uu if v=='270' else 769.4-uu)
def wipe(v,a):
    """the drawing without its badges: on the boot every row runs on from the left to the right of the crest (all tones there lie level), on the wing the paint closes over the badge like a skin"""
    a=a.copy()
    if v=='180': t=((np.arange(342,408)-341.5)/66.)[None,:,None]; a[160:204,342:408]=a[160:204,336:342].mean(1,keepdims=True)*(1-t)+a[160:204,408:414].mean(1,keepdims=True)*t
    if v in('270','090'):
        vv,uu=np.mgrid[:a.shape[0],:a.shape[1]]; U=(uu if v=='270' else 769.6-uu)+.5; m=S.pdist(B270,U,vv+.5)<.6; d=vv+.5-246.7-(259.-U)*.15; j,i=np.nonzero(m); w=slice(j.min()-2,j.max()+3),slice(i.min()-2,i.max()+3); q,k,d=a[w].copy(),m[w],d[w]; o=[]       # the edge of the lower facet runs on under the badge
        for e in (d<1.6,d>-1.6):                                                                                                       # paint above and below that edge, each closed from its own side
            p=q.copy(); p[k]=q[~k&e&(np.abs(d)<9)].mean(0); c=k[1:-1,1:-1]; N=[(slice(None,-2),slice(1,-1)),(slice(2,None),slice(1,-1)),(slice(1,-1),slice(None,-2)),(slice(1,-1),slice(2,None))]; W=[(e[n]&(k[n]|(np.abs(d[n])>1.6)))[...,None].astype(np.float32) for n in N]; Z=sum(W)
            for _ in range(1500): r=sum(p[n]*g for n,g in zip(N,W))/np.maximum(Z,1); u=c&(Z[...,0]>0); p[1:-1,1:-1][u]=r[u]
            o.append(p)
        g=np.clip(d/1.1+.5,0,1)[...,None]; q[k]=(o[0]*(1-g)+o[1]*g)[k]; a[w]=q
    return a
def mir(Y,Z): return S.pdist(np.array([(-93,196),(-90,206),(-80,210),(-58,211),(-41,208),(-37,198),(-38,184),(-46,176),(-70,173),(-92,174),(-99,180)]),Y,Z)
def body(v,wheel=None,extra=None):
    a=wipe(v,load(v)); m=a.max(-1); sat=m-a.min(-1); blue=a[...,2]-a[...,0]; bg=a.min(-1)>125; bg=binary_dilation(binary_erosion(bg,iterations=2),iterations=3); H,W=m.shape; vv,uu=np.mgrid[:H,:W]; ex=drawn(v,uu,vv) if extra is None else extra(uu,vv)|drawn(v,uu,vv); wh=np.zeros((H,W),bool) if wheel is None else wheel(uu,vv)
    T,_=clean(a,ex|wh|binary_dilation(bg,iterations=2)); T=np.stack([cv2.medianBlur(np.clip(T[...,k]*2,0,255).astype(np.uint8),5).astype(np.float32)/2 for k in range(3)],-1); T=cv2.GaussianBlur(T,(0,0),.8)
    dist=distance_transform_edt(~bg); sil=(dist<9)&(m<34); sil=binary_dilation(sil,iterations=1)&(dist<10); bad=(m>104)|(sat>=18)|(blue>=2.5); bad=binary_dilation(bad,iterations=1); use=~(bg|sil|bad|ex|wh); w=cv2.GaussianBlur(use.astype(np.float32),(0,0),.8)*use
    b=cv2.bilateralFilter(a,5,7,1.6); c=b*w[...,None]+T*(1-w[...,None]); hi=crisp(flow(up(c))); return np.clip(hi,6,110).astype(np.uint8),T.astype(np.float32)
def glass(v,ok):
    """panes: colour with the light bands, ink filled up from inside"""
    a=load(v); m=a.max(-1); blue=a[...,2]-a[...,0]; H,W=m.shape; vv,uu=np.mgrid[:H,:W]; g=(blue>4)&ok(uu,vv); g=binary_erosion(g,iterations=2); i=distance_transform_edt(~g,return_distances=False,return_indices=True); b=cv2.bilateralFilter(a,7,9,2.5); f=b[i[0],i[1]]; f=np.where(g[...,None],b,cv2.GaussianBlur(f,(0,0),2.)); return np.clip(crisp(flow(up(f)),.9,3.),6,150).astype(np.uint8)
def mirror_art(v,px,o,mir=False):
    """the painted face of a mirror inside its ink line, continued outwards. px: corners in the enlarged picture (5.95 per pixel, origin o)"""
    a=load(v); H,W=a.shape[:2]; vv,uu=np.mgrid[:H,:W]; P=np.array([(o[0]+x/5.95,o[1]+y/5.95) for x,y in px]); g=S.pdist(P,uu+.5,vv+.5)<-.9; i=distance_transform_edt(~g,return_distances=False,return_indices=True); b=cv2.bilateralFilter(a,5,8,1.6); f=np.where(g[...,None],b,cv2.GaussianBlur(b[i[0],i[1]],(0,0),1.2)); return np.clip(crisp(flow(up(f)),.9,2.6),6,150).astype(np.uint8)
def main():
    whl=lambda u0,sg:(lambda uu,vv:(lambda Y,Z:np.minimum(np.hypot(Y-S.WF,np.maximum(Z-S.WZ,0)),np.hypot(Y-S.WR,np.maximum(Z-S.WZ,0)))<69.5)((uu-u0)*sg,376.5-vv)); o={}
    o['side'],o['side_t']=body('270',whl(387.2,1),lambda uu,vv:(mir(uu-387.2,376.5-vv)<1.5)); o['sideR'],_=body('090',whl(382.2,-1),lambda uu,vv:(mir(382.2-uu,376.5-vv)<1.5))
    o['front'],o['front_t']=body('000',None,lambda uu,vv:(np.abs(uu-385.5)>203)&(vv>120)&(vv<178)); o['rear'],o['rear_t']=body('180',None,lambda uu,vv:(np.abs(uu-374)>202)&(vv>122)&(vv<172))
    o['g_front']=glass('000',lambda u,v:(v>66)&(v<156)&(np.abs(u-385.5)<200)); o['g_rear']=glass('180',lambda u,v:(v>66)&(v<138)&(np.abs(u-374)<185)); o['g_side']=glass('270',lambda u,v:(v>126)&(v<200)&(u>290)&(u<590)&(mir(u-387.2,376.5-v)>3))
    o['m_front']=mirror_art('000',[(152,137),(166,129),(250,130),(400,140),(443,157),(458,181),(453,214),(428,258),(390,293),(290,316),(187,339),(137,289),(147,270),(141,230)],(575,110)); o['m_side']=mirror_art('270',[(100,215),(111,177),(136,157),(180,149),(300,149),(329,162),(339,186),(337,234),(319,263),(240,276),(62,278),(58,260),(100,250)],(285,150)); o['m_rear']=mirror_art('180',[(132,147),(146,129),(250,132),(338,152),(372,177),(382,202),(377,234),(347,272),(298,295),(256,297),(182,239)],(560,112))
    np.savez(S.B('art.npz'),**o); L=lambda q:Image.fromarray(np.clip((q/255.)**.72*255,0,255).astype(np.uint8)); s=Image.new('RGB',(1540,1360),'white')
    for i,(k,b) in enumerate((('side',(15,95,768,375)),('front',(380,40,700,430)),('rear',(370,30,690,430)),('g_front',(200,60,580,160)),('g_rear',(200,60,560,145)),('g_side',(290,120,600,200)))): q=L(o[k]).crop(tuple(int(x*K) for x in b)); q=q.resize((q.width//2,q.height//2),Image.LANCZOS) if i else q.resize((q.width//2,q.height//2),Image.LANCZOS); s.paste(q,[(0,0),(0,570),(430,570),(870,570),(870,790),(870,990)][i])
    s.save('E:/PogoCat/Tests/dahoom/car/art.png'); print(o['side'].shape)
if __name__=='__main__': main()

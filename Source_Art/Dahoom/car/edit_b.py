a=open('art.py',encoding='utf8').read()
if 'def mirror_art' not in a:
    a=a.replace("def main():\n",'''def mirror_art(v,px,o,mir=False):
    """the painted face of a mirror inside its ink line, continued outwards. px: corners in the enlarged picture (5.95 per pixel, origin o)"""
    a=load(v); H,W=a.shape[:2]; vv,uu=np.mgrid[:H,:W]; P=np.array([(o[0]+x/5.95,o[1]+y/5.95) for x,y in px]); g=S.pdist(P,uu+.5,vv+.5)<-.9; i=distance_transform_edt(~g,return_distances=False,return_indices=True); b=cv2.bilateralFilter(a,5,8,1.6); f=np.where(g[...,None],b,cv2.GaussianBlur(b[i[0],i[1]],(0,0),1.2)); return np.clip(crisp(up(f),.9,2.6),6,150).astype(np.uint8)
def main():
''',1)
    a=a.replace("    np.savez(S.B('art.npz'),**o);",'''    o['m_front']=mirror_art('000',[(152,137),(166,129),(250,130),(400,140),(443,157),(458,181),(453,214),(428,258),(390,293),(290,316),(187,339),(137,289),(147,270),(141,230)],(575,110)); o['m_side']=mirror_art('270',[(100,215),(111,177),(136,157),(180,149),(300,149),(329,162),(339,186),(337,234),(319,263),(240,276),(62,278),(58,260),(100,250)],(285,150)); o['m_rear']=mirror_art('180',[(132,147),(146,129),(250,132),(338,152),(372,177),(382,202),(377,234),(347,272),(298,295),(256,297),(182,239)],(560,112))
    np.savez(S.B('art.npz'),**o);''',1)
    open('art.py','w',encoding='utf8',newline='').write(a)

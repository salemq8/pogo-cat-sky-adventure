"""one-off (do not run again): roof in two tones with its seams, dark underside of the boot lip"""
def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:100]); return s.replace(a,b)
s=open('car_build.py',encoding='utf8').read()
s=r(s,"roof=np.array([63.,59.,56.])*(1-.10*np.clip((x-20)/80,0,1))[:,None]","roof=roofpaint(x,y,z)")
s=r(s,"d=st(-.30,-.62,n[:,2])*st(70,50,z)*(1-(y>288)*(z>33));","d=st(-.30,-.62,n[:,2])*np.maximum(st(70,50,z)*(1-(y>288)*(z>33)),(z>180)*(y>300));")
s=r(s,"def paint(p,n,right=False):",'''def roofpaint(x,y,z):
    """the roof in two flat tones, as in the 000, 180 and 225 drawings: darker where it slopes down to the panes, light on top, with a seam along each side"""
    w=np.clip((z-256.+4.8*(x/76.)**2)/.7+.5,0,1)[:,None]; c=np.array([65.5,61.,58.5])*(1-w)+np.array([85.,80.,77.])*w; xs=84.+8.*np.clip((y-78.)/101.,-1.1,1.1)**2; o=np.clip((x-xs)/.6+.5,0,1)[:,None]; c=c*(1-o)+np.array([72.,67.,64.])*o
    l=(np.clip((.95-np.abs(x-xs))/.6+.5,0,1)*(z>240)*(y>-30)*(y<186))[:,None]; return c*(1-l)+np.array([16.,14.,12.])*l
def paint(p,n,right=False):''')
open('car_build.py','w',encoding='utf8',newline='').write(s)

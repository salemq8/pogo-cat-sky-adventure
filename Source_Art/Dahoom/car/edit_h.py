def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:80]); return s.replace(a,b)
p=open('car_parts.py',encoding='utf8').read()
p=r(p,"return where_(f,np.maximum(sm3(sm3(a,b,2.),c,1.5),(v[:,2]-RT2(ARM(v[:,0])))*.95))","return where_(f,S.smax(sm3(sm3(a,b,2.),c,1.5),(v[:,2]-RT2(ARM(v[:,0])))*.95,2.6))")
p=r(p,"return where_(f,np.maximum(sm3(sm3(a,b,3.),c,3.),(v[:,2]-RT1(ARM(v[:,0])))*.95))","return where_(f,S.smax(sm3(sm3(a,b,3.),c,3.),(v[:,2]-RT1(ARM(v[:,0])))*.95,5.))")
open('car_parts.py','w',encoding='utf8',newline='').write(p)
c=open('car_build.py',encoding='utf8').read()
c=r(c,"SEAM_=np.array([(118.6,161.),(120.6,163.2),(124.6,164.0),(128.,164.2)])","SEAM_=np.array([(114.6,154.4),(117.2,160.),(120.4,163.6),(124.4,165.6),(128.6,166.4)])")
c=r(c,"def glass(p,kind):",'''def corner_front(p,n,out):
    """the ends of the front splitter: top face, bright edge line, dark lower half, as in the front and side drawings"""
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; q=(z<52)&(y<-278)&(x>138)
    if not q.any(): return out
    X,Y,Z,nz=x[q],y[q],z[q],n[q][:,2]; w=st(1.5,.6,S.splitter(X,Y,Z))*st(142,156,X); g=lambda *k:np.array(k,float); near=lambda s,v,aa=.55:np.clip((v-s)/aa+.5,0,1)[:,None]
    c=np.tile(g(41.,37.,35.),(len(X),1)); up=st(.45,.75,nz)[:,None]; c=c+(g(50.,46.,43.)-c)*st(29.6,31.5,Z)[:,None]; c=c+(g(58.,54.,51.)-c)*up; c=c+(g(13.,11.,10.)-c)*st(26.4,24.4,Z)[:,None]; l=near(np.abs(Z-29.2),1.0); c=c*(1-l)+g(74.,69.,65.)*l; k=near(S.skin(X,Y,Z),2.4)*up; c=c*(1-k)+INK*k; e=near(-287.-Y,2.); c=c*(1-e)+INK*e
    out=out.copy(); out[q]=out[q]*(1-w[:,None])+c*w[:,None]; return out
def glass(p,kind):''')
c=r(c,"    out=corner_rear(p,n,out); a=np.zeros(len(p));","    out=corner_front(p,n,corner_rear(p,n,out)); a=np.zeros(len(p));")
open('car_build.py','w',encoding='utf8',newline='').write(c)

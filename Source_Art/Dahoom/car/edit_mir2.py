"""one-off (do not run again): rounder and flatter surround of the handles, clearer rim on the mirror"""
def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:100]); return s.replace(a,b)
m=open('car_more.py',encoding='utf8').read()
m=r(m,"R=lambda a,b,c,d,r:ccw(dense(rounded(np.array([(yc+a,zc+b),(yc+c,zc+b),(yc+c,zc+d),(yc+a,zc+d)],float),r,5),7.))",'''R=lambda a,b,c,d,r:ccw(dense(np.concatenate([np.stack([yc+X+r*np.cos(t),zc+Z+r*np.sin(t)],1) for X,Z,t in ((c-r,b+r,_Q-np.pi/2),(c-r,d-r,_Q),(a+r,d-r,_Q+np.pi/2),(a+r,b+r,_Q+np.pi))]),7.))''')
m=r(m,"'side',1.9,-1.4,K,K,bevel=.7,step=40.)","'side',.95,-1.4,K,K,bevel=.5,step=40.)"); m=r(m,"5.6),'side'","6.0),'side'"); m=r(m,"'side',4.3,1.4,","'side',3.5,.6,"); m=r(m,"'side',4.1,1.4,","'side',3.3,.6,"); m=r(m,"o=R(-hl,-hh,hl,hh,2.7)","o=R(-hl,-hh,hl,hh,2.9)"); m=r(m,"def _clipz(","_Q=np.linspace(0,np.pi/2,6)\ndef _clipz(")
open('car_more.py','w',encoding='utf8',newline='').write(m)
s=open('car_build.py',encoding='utf8').read()
s=r(s,"lt=mix(lt,g(88.,82.,79.),st(.80,.915,h-.03*s)*.95)","rim=np.maximum(aa(h-.835-.03*s),aa(.045-s)*aa(h-hb-.02)*.75); lt=mix(lt,g(88.,82.,79.),rim*.9)")
open('car_build.py','w',encoding='utf8',newline='').write(s)

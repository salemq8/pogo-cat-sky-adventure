def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
t=open('tail.py',encoding='utf8').read()
i=t.index("col=RED if over else INK_ if (not back or last or np.abs("); j=t.index(" else MARK",i); t=t[:i]+"col=RED if over else INK_ if not back"+t[j:]
open('tail.py','w',encoding='utf8',newline='').write(t)
b=open('car_build.py',encoding='utf8').read()
# backs of the ribs show what the corner view would see behind them
i=b.index("q=M['tback_v'][k].astype(float); q=onto(S.solid0,q,4);"); j=b.index("M['tback_c']=c",i)
b=b[:i]+"q=M['tback_v'][k].astype(float); from car_more import lay; p0,_=lay('rear',q[:,[0,2]],S.solid0); u=np.maximum(q[:,1]-p0[:,1],0); p0,n0=lay('rear',np.stack([q[:,0]-.754*u,q[:,2]],1),S.solid0); c=c.copy(); c[k]=paint(p0,n0)/255.; "+b[j:]
b=r(b,"SEAM_=np.array([(112.6,150.),(115.4,154.7),(119.3,160.6),(131.4,174.6)])","SEAM_=np.array([(111.4,149.6),(114.2,154.7),(118.4,160.6),(131.2,174.8)]); CREASE=np.array([(314,122.9),(321.6,125.4),(327.3,128.2),(331.5,130.4)],float); BANDL=pc([(-27,100.8),(-12.7,101.4),(-6,102.6),(-2.7,104.4),(1.,106.4),(3.5,108.7),(7.2,113.4),(10.,118.5),(12.6,126.),(14.,131.)])")
i=b.index("    zz=[99.5,103.6,110,113]; band="); j=b.index("    out=out.copy(); out[q]=o; return out",i)
b=b[:i]+"""    zz=[99.5,103.6,110,113]; band=np.stack([np.interp(Z,zz,q_) for q_ in ((69,72,61,58),(64,66,55,53),(61,64,53,50))],1); s1=st(-14,-6,a)[:,None]; band=band*(1-s1)+np.array([64.,58.,56.])*s1; s1=st(4,13,a)[:,None]; band=band*(1-s1)+np.array([50.,46.,43.])*s1          # light band that runs on under the lamp and round its lower corner
    lo=BANDL(a); sl=np.sqrt(1+np.clip((BANDL(a+.5)-BANDL(a-.5)),0,3)**2); b=(st(-27,-20,a)*st(14.,12.4,a)*np.clip((Z-lo)/sl/.7+.5,0,1)*np.where(a<-5,st(114.5,112.5,Z),1)*(Z<131)*(d<14)*(d>.5))[:,None]; o=o*(1-b)+band*b
    b=((a>-14)*(a<16)*np.clip((lo-Z)/sl/.7+.5,0,1)*st(9.,6.,(lo-Z)/sl)*st(-14,-7,a))[:,None]; o=o*(1-b)+np.array([40.,37.,35.])*b
    b=(near(pline(CREASE,Y,Z),.85)[:,0]*(ax>.02)*(Y>316)*(d>.5)*st(316,319,Y))[:,None]; o=o*(1-b)+np.array([24.,20.,18.])*b
"""+b[j:]
open('car_build.py','w',encoding='utf8',newline='').write(b); print('ok')

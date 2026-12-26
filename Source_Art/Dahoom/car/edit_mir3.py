"""one-off (do not run again): base of the windscreen pillar: the dark triangle in front of the mirror reaches the door line, the light facet runs to a point"""
def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:100]); return s.replace(a,b)
s=open('car_build.py',encoding='utf8').read()
s=r(s,"sd=(ax>.3)&(z>170)&(y>-125)&(y<240); mz=sd&(y>-102)&(y<200)","sd=((ax>.3)|((y<-60)&(x>104)&(ax>.08)))&(z>170)&(y>-125)&(y<240); mz=sd&(y>-114.5)&(y<200)")
s=r(s,"SLV=np.array([(127.,-113.6),(140.4,-131.),(141.6,-116),(139.4,-107),(131.6,-104)],float)","SLV=np.array([(127.5,-119.5),(126.2,-110.2),(127.4,-104.5),(134.,-107.2),(142.6,-102.),(141.4,-112),(140.3,-121),(139.6,-134.5)],float)")
open('car_build.py','w',encoding='utf8',newline='').write(s)

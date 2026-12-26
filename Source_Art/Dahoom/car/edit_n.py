def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
c=open('car_build.py',encoding='utf8').read()
c=r(c,"mz=sd&(y>-102)&((y<-34)|(z>196)&(y<158));","mz=sd&(y>-102)&(y<200)&((y<-34)|(z>GT(y)-.8)&(y<168)|(z<GB(y)+.6));")
c=r(c,"def paint(p,n,right=False):\n","GT=pc([(-34,222.2),(-9,234.6),(6,239.2),(20.6,242.2),(35,243.6),(73,243.6),(92,244),(110,242.2),(142,237.5),(155,233.4),(168,228.6)]); GB=pc([(-84,182.2),(-40,183.2),(33,184.2),(66,186.8),(152,189.8),(192,191.6),(204,192)])   # upper and lower edge of the side glass\ndef paint(p,n,right=False):\n")
open('car_build.py','w',encoding='utf8',newline='').write(c)

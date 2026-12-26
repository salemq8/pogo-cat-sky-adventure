"""bands.py : reads the light bands on the windscreen and rear window in the drawings: for rows from top to bottom, where the bands begin and end as a fraction of the pane's width, counted from the left of the picture"""
import numpy as np, cv2
from tone import load
BOX={'000':(200,570,62,160),'315':(255,535,100,190),'045':(300,560,100,190),'180':(210,560,62,142),'225':(385,645,98,152),'135':(145,400,98,156)}
def rows(v,n=9):
    a=load(v).astype(np.float32); x0,x1,y0,y1=BOX[v]; m=cv2.GaussianBlur(a.mean(-1),(0,0),.9); blue=cv2.GaussianBlur(a[...,2]-a[...,0],(0,0),.8); O=[]
    G=(blue>4.5)&(m>20); G[:, :x0]=False; G[:,x1:]=False; k=np.zeros_like(G,np.uint8); k[y0:y1]=G[y0:y1]; num,lab,st,_=cv2.connectedComponentsWithStats(k,connectivity=4); big=1+st[1:,4].argmax(); g=lab==big; ys=np.where(g.any(1))[0]; t,b=ys[0],ys[-1]
    for i in range(n):
        q=(i+.5)/n; y=int(round(t+q*(b-t))); xs=np.where(g[y])[0]; l,r=xs[0]-1.3,xs[-1]+2.3; d=np.gradient(m[y]); E=[]
        for x in range(int(l)+5,int(r)-4):
            if abs(d[x])>1.5 and abs(d[x])>=abs(d[x-3:x+4]).max(): 
                c=(d[x-1]*(x-1)+d[x]*x+d[x+1]*(x+1))/(d[x-1]+d[x]+d[x+1]); E.append((round((c+.5-l)/(r-l),3),'up' if d[x]>0 else 'down'))
        O.append((round((y-t)/(b-t),2),E,int(m[y,int(l)+6:int(r)-6].max()),int(m[y,int(l)+6:int(r)-6].min())))
    return (t,b),O
if __name__=='__main__':
    for v in BOX:
        (t,b),O=rows(v); print(v,'rows',t,b)
        for o in O: print('   b=%.2f'%o[0],' '.join('%s%.3f'%('+' if s=='up' else '-',f) for f,s in o[1]),'  light',o[2],'dark',o[3])

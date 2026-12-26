"""mock.py: first look at two ways to open the car: A = everything above the belt line gone except the windscreen frame, B = roof frame and pillars stay, glass and roof panel gone"""
import numpy as np, json, sys, view as V
from PIL import Image
B='E:/PogoCat/Source_Art/Dahoom/race/build0/'; K=.0062; S=float(sys.argv[1]) if len(sys.argv)>1 else .54; BACK=float(sys.argv[2]) if len(sys.argv)>2 else .10; UP=float(sys.argv[3]) if len(sys.argv)>3 else 0.
D=np.load(B+'model.npz'); M=json.loads(str(D['meta'])); tex=np.asarray(Image.open(B+'paint.png').convert('RGB')).astype(float)/255; tex=np.minimum(tex*1.35,1)
def parts(mode):
    out=[]
    for i,(n,m) in enumerate(M):
        v=D[f'{i}_v'].astype(float); t=D[f'{i}_t'].astype(np.int64); nn=D[f'{i}_n'].astype(float); uv=D[f'{i}_uv'].astype(float)/2048 if f'{i}_uv' in D.files else None
        if uv is not None: uv=np.stack([uv[:,0],1-uv[:,1]],1)
        c=D[f'{i}_c'].astype(float) if f'{i}_c' in D.files else None
        if n in ('Glass_Front','Glass_Rear','Glass_Side','Inside','Roof_Fin'): continue
        if n=='Body':
            q=v[t].mean(1); x,y,z=np.abs(q[:,0]),q[:,1],q[:,2]
            belt=np.interp(y,[-150,-118,-90,-20,60,150,200,290],[186,186,180,180,181,184,182,181])
            above=z>belt
            if mode=='A':
                frame=(y<-20)&(y>-125)&(z<250)
                keep=~above|((y<-15)&(y>-122)&(x>60)&(z>180)&(np.abs(y+118-(z-186)*1.55)<16))
            else: keep=~(above&(z>240)&(x<92)&(y>-22)&(y<128))
            t=t[keep]
        out.append(dict(name=n,v=v*K*S,t=t,n=nn,uv=uv,c=c,g=D[f'{i}_g'].astype(float) if f'{i}_g' in D.files else np.zeros(len(v)),two=n=='Body'))
    d=np.load(B+'driver_mock.npz'); v=d['v']+np.array([0,BACK,UP]); out.append(dict(name='driver',v=v,t=d['t'].astype(np.int64),n=V.normals(v,d['t']),uv=None,c=d['c']))
    a=np.linspace(0,2*np.pi,40,endpoint=False); b=np.linspace(0,2*np.pi,10,endpoint=False); A,Bb=np.meshgrid(a,b,indexing='ij'); R,r=.135,.016; p=np.stack([(R+r*np.cos(Bb))*np.cos(A),r*np.sin(Bb),(R+r*np.cos(Bb))*np.sin(A)],-1).reshape(-1,3); th=np.radians(28); rot=np.array([[1,0,0],[0,np.cos(th),-np.sin(th)],[0,np.sin(th),np.cos(th)]]); p=p@np.array([[1,0,0],[0,np.cos(th),np.sin(th)*-1*-1],[0,-np.sin(th),np.cos(th)]]); p+=np.array([0,-.195+BACK,.665+UP])
    T=[]; 
    for i in range(40):
        for j in range(10): a0,b0,c0,d0=i*10+j,i*10+(j+1)%10,((i+1)%40)*10+(j+1)%10,((i+1)%40)*10+j; T+=[(a0,b0,c0),(a0,c0,d0)]
    T=np.array(T); out.append(dict(name='wheel',v=p,t=T,n=V.normals(p,T),uv=None,c=np.tile([[.2,.18,.22]],(len(p),1)),two=True)); return out
for m in 'AB': V.sheet(parts(m),['chase','chasez','menu','90','225','end'],f'E:/PogoCat/Tests/dahoom/race/mock_{m}.png',(760,430),2,tex)

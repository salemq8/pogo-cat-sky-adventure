"""Details/Smile.png is the front view drawn almost twice as large: laid over Turnaround/000_Front.png (affine + soft flow) -> build/smile_in_000.png, 4 x the pixels of 000"""
import numpy as np, cv2, os
H=os.path.dirname(os.path.abspath(__file__))+'/'; R=H+'ref/Dahoom/'; s=cv2.imread(R+'Details/Smile.png'); f=cv2.imread(R+'Turnaround/000_Front.png'); sc,p=.534,(73,11)
g=lambda x:cv2.GaussianBlur(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(0,0),1.0).astype(np.float32)/255
M=np.array([[1/sc,0,95-p[0]/sc],[0,1/sc,10-p[1]/sc]],np.float32); S=g(cv2.GaussianBlur(s,(0,0),.9)); T=g(f[:215]); mk=np.zeros(S.shape,np.uint8); mk[45:290,110:430]=255
cc,M=cv2.findTransformECC(np.minimum(T,.35),np.minimum(S,.35),M,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,300,1e-7),mk,5); print('ecc',round(cc,3),M.round(3).tolist())
big=4; h,w=215*big,338*big; X,Y=np.meshgrid((np.arange(w)+.5)/big-.5,(np.arange(h)+.5)/big-.5); mx=(M[0,0]*X+M[0,1]*Y+M[0,2]).astype(np.float32); my=(M[1,0]*X+M[1,1]*Y+M[1,2]).astype(np.float32); W=cv2.remap(s,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); Fb=cv2.resize(f[:215],(w,h),interpolation=cv2.INTER_CUBIC)
ga=cv2.cvtColor(Fb,cv2.COLOR_BGR2GRAY); gb=cv2.GaussianBlur(cv2.cvtColor(W,cv2.COLOR_BGR2GRAY),(0,0),2); lift=lambda x:(255*np.clip(x/90.,0,1)**.6).astype(np.uint8); fl=cv2.calcOpticalFlowFarneback(lift(ga),lift(gb),None,.5,4,41,5,7,1.5,0); fl=cv2.GaussianBlur(fl,(0,0),8); print('flow up to',round(float(np.abs(fl[140:600,320:1040]).max()/big),1),'px of 000')
xx,yy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); W2=cv2.remap(W,xx+fl[...,0],yy+fl[...,1],cv2.INTER_CUBIC); cv2.imwrite(H+'build/smile_in_000.png',W2)
o=np.concatenate([Fb[100:640,300:1080],W2[100:640,300:1080]],1).astype(float); m=o.max(-1,keepdims=True); o=np.where(m<87,o/np.maximum(m,1)*(np.maximum(m,1)/87.)**.62*.92*255,.86*255+.14*o).clip(0,255).astype(np.uint8); cv2.imwrite('E:/PogoCat/Tests/dahoom/reg.png',o)

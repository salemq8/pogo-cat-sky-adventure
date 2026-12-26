"""one-off (do not run again): sharpening without light halos, handles closer to the door"""
def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:100]); return s.replace(a,b)
s=open('art.py',encoding='utf8').read()
s=r(s,"    b=cv2.GaussianBlur(a,(0,0),s); return np.clip(a+am*(a-b),4,255)","    b=cv2.GaussianBlur(a,(0,0),s); k=np.ones((9,9),np.uint8); return np.clip(np.clip(a+am*(a-b),cv2.erode(a,k),cv2.dilate(a,k)),4,255)     # never lighter or darker than the surroundings: no halo along the lines")
open('art.py','w',encoding='utf8',newline='').write(s)
m=open('car_more.py',encoding='utf8').read()
m=r(m,"'side',.95,-1.4,K,K,bevel=.5,step=40.)","'side',.8,-1.4,K,K,bevel=.4,step=40.)"); m=r(m,"'side',3.5,.6,","'side',2.7,.4,"); m=r(m,"'side',3.3,.6,","'side',2.5,.4,")
open('car_more.py','w',encoding='utf8',newline='').write(m)

# where the edges of the red lamp and of its bright bar lie on the bodywork: every drawing asked separately (offset a along the horizontal section, 0 = corner)
import numpy as np
from PIL import Image
from carfit_cams import D,NN,project
import car_shape as S, car_parts as P, car_more as M
ims={v:np.asarray(Image.open(D+NN[v]+'.png').convert('RGB')).astype(float) for v in ('180','225','135','270','090')}
def col(v,u,w):
    im=ims[v]; k=im.shape[1]/768; x,y=u*k,w*k; x0,y0=np.floor(x).astype(int),np.floor(y).astype(int); fx,fy=(x-x0)[:,None],(y-y0)[:,None]; g=lambda i,j:im[np.clip(j,0,im.shape[0]-1),np.clip(i,0,im.shape[1]-1)]; return (g(x0,y0)*(1-fx)+g(x0+1,y0)*fx)*(1-fy)+(g(x0,y0+1)*(1-fx)+g(x0+1,y0+1)*fx)*fy
if __name__=="__main__":
  for z in (118,124,130,137,144,151,158,163,167,171,174,177):
      # the section: from behind for x<149, from the side for the rest
      x=np.arange(112,149,.4); p1,n1=M.lay('rear',np.stack([x,np.full(len(x),float(z))],1),S.solid0); y=np.arange(p1[-1,1]-.3,276,-.4); p2,n2=M.lay('side',np.stack([y,np.full(len(y),float(z))],1),S.solid0); p=np.concatenate([p1,p2]); n=np.concatenate([n1,n2]); a=P.flatten('r',p)[:,0]; o=[]
      for v in ('180','225','135','270','090'):
          m=np.array([-1.,1,1]) if v in('135','090') else 1; r=project(v,p*m); u,w,fw=r[0],r[1],r[3]; c=col(v,u,w); face=((n*m)@fw)<-.05; R,G,B=c.T; red=(R>70)&(R>1.75*G)&face; br=(R>215)&(G>55)&(G<150)&face
          def e(q):
              i=np.flatnonzero(q); return '-' if len(i)<2 else '%.1f..%.1f'%(a[i[0]],a[i[-1]])
          o.append(f'{v}: red {e(red)} bar {e(br)}')
      print('z',z,' | '.join(o))

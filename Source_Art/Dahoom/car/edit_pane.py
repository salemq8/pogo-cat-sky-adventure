"""one-off (do not run again): second coordinate set for the windscreen and the rear window, so that the game can move the light band with the view"""
import numpy as np
def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:100]); return s.replace(a,b)
s=open('car_build.py',encoding='utf8').read()
s=r(s,"parts.append(('Glass_'+('Front' if nm=='wind' else 'Rear'),'Glass',A2,T2,N2,np.stack([uu,vv],1),None,None))","parts.append(('Glass_'+('Front' if nm=='wind' else 'Rear'),'Glass',A2,T2,N2,np.stack([uu,vv],1),None,None,pane_uv(A2,T2,nm=='back')))")
s=r(s,"zip(('v','t','n','uv','c','g'),p[2:])","zip(('v','t','n','uv','c','g','u2'),p[2:])")
s=r(s,"def mirror_paint(p,n,kind):",'''def pane_uv(v,t,back):
    """place on the pane for the moving light band: x 0..1 across, from the side that is on the left when looking straight at it; y 1 + way down (windscreen), 3 + way down (rear window)"""
    zt,zb=(246.9,208.1) if back else (247.2,193.9); b=(zt-v[:,2])/(zt-zb); e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); u,c=np.unique(e,axis=0,return_counts=True); k=np.unique(u[c==1]); q=v[k]; bq=b[k]; m=(bq>.12)&(bq<.85)&(np.abs(q[:,0])>70); pf=np.polyfit(bq[m],np.abs(q[m,0]),2); xe=np.polyval(pf,np.clip(b,0,1)); print('pane','rear' if back else 'front','half width',np.polyval(pf,[0,.5,1]).round(1)); f=(xe-v[:,0])/(2*xe) if back else (xe+v[:,0])/(2*xe); return np.stack([f,np.clip(b,-.2,1.2)+(3 if back else 1)],1)
def mirror_paint(p,n,kind):''')
open('car_build.py','w',encoding='utf8',newline='').write(s)
b=open('car_blend.py',encoding='utf8').read()
b=r(b,"    ca=me.color_attributes.new('Col','BYTE_COLOR','CORNER'); ca.data.foreach_set('color_srgb',np.concatenate([np.clip(c[L],0,1),np.ones((len(L),1))],1).astype(np.float32).ravel()); me.color_attributes.active_color=ca; me.materials.append(MT[m]); me.polygons","    if f'{i}_u2' in D.files: u2=me.uv_layers.new(name='Pane'); u2.data.foreach_set('uv',D[f'{i}_u2'][us][L].astype(np.float32).ravel()); me.uv_layers.active_index=0\n    ca=me.color_attributes.new('Col','BYTE_COLOR','CORNER'); ca.data.foreach_set('color_srgb',np.concatenate([np.clip(c[L],0,1),np.ones((len(L),1))],1).astype(np.float32).ravel()); me.color_attributes.active_color=ca; me.materials.append(MT[m]); me.polygons")
b=r(b,"def piece(name,v,t,n,uv,c,m):","def piece(name,v,t,n,uv,c,m,u2=None):")
b=r(b,"    if uv is not None: u.data.foreach_set('uv',uv[L].astype(np.float32).ravel())\n","    if uv is not None: u.data.foreach_set('uv',uv[L].astype(np.float32).ravel())\n    p2=me.uv_layers.new(name='Pane'); p2.data.foreach_set('uv',(u2[L] if u2 is not None else np.zeros((len(L),2))).astype(np.float32).ravel()); me.uv_layers.active_index=0\n")
b=r(b,"q=piece('far_'+name,v,t,n,uv,c,MT[m]);","q=piece('far_'+name,v,t,n,uv,c,MT[m],D[f'{i}_u2'] if f'{i}_u2' in D.files else None);")
open('car_blend.py','w',encoding='utf8',newline='').write(b)

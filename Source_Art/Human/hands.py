"""Named hand shapes. Curl of the three joints of every finger in degrees (measured from the straight finger), spread between fingers, and where the three thumb links point (hand frame, right-handed for the left hand)."""
import numpy as np
R=(9,13,10)
def _f(a,b,c,step=(0,0,0)): return [[a+step[0]*i,b+step[1]*i,c+step[2]*i] for i in range(4)]
SHAPES={
 'rest':   dict(curl=_f(*R),spread=0,thumb=[(.655,-.753,-.098),(.875,-.484,-.046),(.960,-.279,0)]),
 'relax':  dict(curl=_f(20,30,20,(3,3,2)),spread=-.6,thumb=[(.780,-.520,-.340),(.900,-.240,-.360),(.930,-.060,-.360)]),
 'open':   dict(curl=_f(-2,3,2),spread=6.5,thumb=[(.640,-.750,-.160),(.800,-.590,-.090),(.880,-.470,-.02)]),
 'flat':   dict(curl=_f(3,5,3),spread=.4,thumb=[(.760,-.640,-.060),(.930,-.360,-.04),(.985,-.170,0)]),
 'fist':   dict(curl=[[74,96,62],[78,98,62],[80,98,62],[80,96,60]],spread=-1.2,thumb=[(.740,-.420,-.500),(.560,.560,-.600),(.200,.970,.060)]),
 'thumb':  dict(curl=[[74,96,62],[78,98,62],[80,98,62],[80,96,60]],spread=-1.2,thumb=[(.580,-.800,-.130),(.330,-.943,-.02),(.060,-.985,.160)]),
 'grip':   dict(curl=[[48,52,40],[52,52,40],[54,52,40],[54,52,40]],spread=-.6,thumb=[(.020,-.750,-.660),(.150,-.560,-.815),(.550,-.350,-.758)]),        # round a steering wheel
 'hold':   dict(curl=[[52,66,48],[56,68,48],[58,68,48],[58,66,46]],spread=-.6,thumb=[(.760,-.440,-.480),(.600,.200,-.770),(.300,.700,-.640)]),
 'cup':    dict(curl=_f(24,26,18,(2,2,1)),spread=.6,thumb=[(.780,-.520,-.340),(.920,-.300,-.260),(.960,-.160,-.220)]),
}
def shape(a,b=None,k=0):
    A=SHAPES[a] if isinstance(a,str) else a
    if b is None or k<=0: return A
    B=SHAPES[b] if isinstance(b,str) else b; m=lambda x,y:np.asarray(x,float)*(1-k)+np.asarray(y,float)*k; return dict(curl=m(A['curl'],B['curl']),spread=float(m(A['spread'],B['spread'])),thumb=m(A['thumb'],B['thumb']))

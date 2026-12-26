"""gripshow.py out.png ["k=v;..."] [h] [views]: both hands on the rim close up, wheel straight and turned all the way to both sides"""
import sys, numpy as np, dah_ride as DR, rideview as RV
if __name__=='__main__':
    out=sys.argv[1]; [DR.CAR.__setitem__(k.strip(),eval(v)) for k,_,v in (x.partition('=') for x in (sys.argv[2] if len(sys.argv)>2 else '').split(';') if x.strip())]; h=int(sys.argv[3]) if len(sys.argv)>3 else 420; views=(sys.argv[4] if len(sys.argv)>4 else 'e0_10 e-60_15 e60_15 e180_55 e180_85').split(); rows=[]; lab=[]
    for st in (-1,0,1):
        r=DR.seated('drive',0,steer=st,wheel=-st*DR.CAR['turn']); T=RV.figure(r,skip=[n for g,n,*_ in DR.model() if n in('sweater','hem','collar') or g in('Head','Eyes','Wreath')])+RV.steer(r,DR.CAR)
        for S_ in ('.L','.R'):
            w=(r.world('hand'+S_)@DR.M); f=(r.D['hand'+S_]@DR.unit(r.at['lowerarm'+S_]-r.at['upperarm'+S_]))@DR.M; c=w+f*.05; rows.append([RV.shot(T,v,h,h,tuple(c),.27,3) for v in views]); lab.append([f'steer {st} hand {S_[1]} {v}' for v in views])
    RV.sheet(rows,out if ':' in out else RV.SC+out,h,lab)

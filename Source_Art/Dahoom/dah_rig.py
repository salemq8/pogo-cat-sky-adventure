"""Skeleton and skin weights of Dahoom: the shared rig (../Human/rig.py) with the heights of his shorter body, plus a bone that carries the flower."""
import numpy as np, os, sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','Human')); import rig as RG, hand as HA, dah_hand as DH
F=np.float32; W=RG.W; st=RG.st
class Rig(RG.Rig):
    def __init__(s,S):
        super().__init__(S,hip=(.120,-.015,.470),knee=(.146,-.015,.300),ankle=(.147,.028,.140),toe=(.171,-.130,.050)); B=s.BONES
        B['pelvis']=(W(0,0,.500),W(0,0,.640),'root'); B['spine']=(W(0,0,.640),W(0,0,.820),'pelvis'); B['chest']=(W(0,0,.820),W(0,0,1.010),'spine'); B['neck']=(W(0,-.006,1.010),W(0,-.012,1.110),'chest'); B['head']=(W(0,-.012,1.110),W(0,-.012,1.550),'neck')
        for sd,n in ((1,'.L'),(-1,'.R')): B['shoulder'+n]=(np.array([sd*.080,.010,1.000]),B['shoulder'+n][1],'chest')
        for sd,n in ((1,'.L'),(-1,'.R')):                                      # the hand is a little larger than the shared one
            for k in (1,2,3): del B[f'pinky{k}{n}']                              # three fingers and a thumb, as drawn
            for f in DH.NAMES+('thumb',):
                p=[s.arm2w(j*S.HS_+[S.L1+S.L2,0,0],sd) for j in DH.joints(f)]
                for k in range(3): B[f'{f}{k+1}{n}']=(p[k],p[k+1],f'{f}{k}{n}' if k else 'hand'+n)
        q=lambda x,y,z:s.arm2w(W(S.L1+S.L2+x,y,z),-1); g=q(*DH.STEM); B['flower']=(g,q(*(DH.STEM+W(0,-.10,0))),'hand.R'); s.flower=(g,np.array([0,-1.,0]),(q(DH.STEM[0],DH.STEM[1],DH.STEM[2]-1)-g)); s.NB=list(B); s.I={n:i for i,n in enumerate(s.NB)}       # the stem leaves the closed right hand between thumb and first finger; (place, up, the way the blossom looks)
    def skin_arm(s,q,fingers=False):
        w=s.Z(q); s.along(w,q[:,0],'.L',np.ones(len(q)))
        if fingers:
            h=(q-[s.S.L1+s.S.L2,0,0])/s.S.HS_; hw=DH.weights(h); k=w[:,s.I['hand.L']].copy(); w[:,s.I['hand.L']]=k*hw[:,0]
            for i,b in enumerate([n+str(j) for n in DH.NAMES+('thumb',) for j in (1,2,3)]): w[:,s.I[b+'.L']]+=k*hw[:,1+i]
        return w
    def spine(s,w,v,k,hem=0):
        z=v[:,2]; a=st(.580,.730,z); b=st(.780,.930,z); p=k*(1-a)
        if hem:
            h=hem*(1-st(.550,.670,z))*(1-st(-.16,.02,v[:,1])); l=st(-.10,.10,v[:,0]); w[:,s.I['hip.L']]+=p*h*l; w[:,s.I['hip.R']]+=p*h*(1-l); p=p*(1-h)
        w[:,s.I['pelvis']]+=p; w[:,s.I['spine']]+=k*a*(1-b); w[:,s.I['chest']]+=k*a*b

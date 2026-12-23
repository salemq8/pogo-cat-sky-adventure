"""Dhari's two reactions: a proud brass-like double hit for a landed jump and a soft falling 'womp' for a miss.  py -3.12 dhari_audio.py <out_dir>"""
import numpy as np, sys, os, wave
SR=44100; N=lambda m:440*2**((m-69)/12); r=np.random.default_rng(11)
def save(n,y,g=.55): y=np.tanh(y); y[-2500:]*=np.linspace(1,0,2500); y=y/np.abs(y).max()*g; w=wave.open(os.path.join(sys.argv[1],n),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype('<i2').tobytes()); w.close()
def put(y,at,x,g): i=int(at*SR); x=x[:len(y)-i]; y[i:i+len(x)]+=g*x
def horn(f,d,k=3.2): t=np.arange(int(SR*d))/SR; ph=2*np.pi*np.cumsum(f*(1+.004*np.sin(2*np.pi*5.5*t)*np.minimum(1,t*4)))/SR; e=np.minimum(1,t/.018)*np.exp(-t*k); return e*sum(np.sin(ph*m)*np.exp(-(m-1)*(.55+t*1.5)) for m in range(1,7))
y=np.zeros(int(SR*1.15))
for at,ms,d in ((0,(60,64,67),.16),(.15,(65,69,72),.95)):
    for m in ms: put(y,at,horn(N(m),d,3.0),.20)
t=np.arange(int(SR*.16))/SR
for at in (0,.15): put(y,at,np.sin(2*np.pi*(70*t+60*np.exp(-t*30)/30))*np.exp(-t*22),.5)                                            # thump under each hit
for i,m in enumerate((84,89,93)): put(y,.22+.06*i,np.sin(2*np.pi*N(m)*np.arange(int(SR*.5))/SR)*np.exp(-np.arange(int(SR*.5))/SR*9),.10)
save('dhari_cheer.wav',y)
y=np.zeros(int(SR*1.05))
for at,a,b,d,g in ((0,67,66,.20,.30),(.24,64,62.6,.22,.30),(.50,60,55,.50,.36)):
    t=np.arange(int(SR*d))/SR; m=a+(b-a)*(t/d)**1.4+.35*np.sin(2*np.pi*6.5*t)*(at>.4); ph=2*np.pi*np.cumsum(N(m))/SR; e=np.minimum(1,t/.02)*np.minimum(1,(d-t)/.05); wah=.35+.65*np.sin(np.pi*np.minimum(1,t/d))
    put(y,at,e*sum(np.sin(ph*k)*np.exp(-(k-1)*(1.15-.55*wah)) for k in range(1,6)),g)
save('dhari_oops.wav',y,.45)

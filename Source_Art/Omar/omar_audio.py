"""Omar's checkpoint confirmation: warm two-step chord with a thumb pop and a golden sparkle, tuned to the checkpoint chime (C major).  py -3.12 omar_audio.py <out_dir>"""
import numpy as np, sys, os, wave
SR=44100; N=lambda m:440*2**((m-69)/12); y=np.zeros(int(SR*1.25)); r=np.random.default_rng(5)
def put(at,x,g): i=int(at*SR); y[i:i+len(x)]+=g*x[:len(y)-i]
def bell(f,d,k): t=np.arange(int(SR*d))/SR; return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k*q) for m,a,q in ((1,1,1),(2,.45,1.5),(3.01,.22,2.2),(4.2,.10,3)))*np.minimum(1,t/.003)
t=np.arange(int(SR*.11))/SR; put(0,np.sin(2*np.pi*(260*t+520*t*t*2.2))*np.exp(-t*34)*np.minimum(1,t/.002),.55)                      # thumb pop
for at,ms,g in ((.02,(67,72,76),.20),(.17,(72,76,79),.24)):
    for m in ms: put(at,bell(N(m),.95,5.0),g)
for i,m in enumerate((88,91,96,100)): put(.24+.055*i,bell(N(m),.6,8),.10-.012*i)
y[-3000:]*=np.linspace(1,0,3000); y=np.tanh(y*1.1); y=y/np.abs(y).max()*.55
w=wave.open(os.path.join(sys.argv[1],'omar_cheer.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype('<i2').tobytes()); w.close()

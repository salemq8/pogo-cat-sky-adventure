"""Salem's hand clap: two cupped palms, synthesised (original, no samples).  py -3.12 salem_audio.py <out_dir>"""
import numpy as np, sys, os, wave
from scipy.signal import butter, sosfilt
SR=44100; r=np.random.default_rng(3); n=int(SR*.19); t=np.arange(n)/SR; bp=lambda x,a,b:sosfilt(butter(2,[a/(SR/2),b/(SR/2)],'band',output='sos'),x); y=np.zeros(n)
for at,g in ((0,1),(.0045,.7),(.0105,.5)): i=int(at*SR); k=np.exp(-t[:n-i]*95); y[i:]+=g*(bp(r.normal(size=n-i),750,2300)*k+.45*bp(r.normal(size=n-i),2300,6500)*np.exp(-t[:n-i]*170))
y+=.25*np.sin(2*np.pi*310*t)*np.exp(-t*70)+.10*bp(r.normal(size=n),500,2500)*np.exp(-t*22); y[-600:]*=np.linspace(1,0,600); y=y/np.abs(y).max()*.6
w=wave.open(os.path.join(sys.argv[1],'clap.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype('<i2').tobytes()); w.close()

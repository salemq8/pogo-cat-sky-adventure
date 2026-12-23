"""Synthesises every sound effect and music loop of Pogo Cat (original, no samples)."""
import numpy as np, sys, os, subprocess, wave
from scipy.signal import butter, sosfilt, fftconvolve
SR=44100; OUT=sys.argv[1]; rng=np.random.default_rng(7)
def t(d): return np.arange(int(SR*d))/SR
def env(n,a,d,p=2.0):
    x=np.arange(n)/SR; return np.minimum(1,x/max(a,1e-4))*np.exp(-np.maximum(0,x-a)/d*1.0)**1
def filt(x,f,kind='low',o=2): return sosfilt(butter(o,np.array(f)/(SR/2),kind,output='sos'),x,axis=0)
def fade(x,a=.003,b=.02):
    n=len(x); i=int(a*SR); j=int(b*SR); x=x.copy(); x[:i]*=np.linspace(0,1,i); x[-j:]*=np.linspace(1,0,j); return x
def norm(x,p=.85): return x/(np.abs(x).max()+1e-9)*p
def save(n,x,ogg=False):
    x=np.clip(x,-1,1); st=x.ndim==2; fn=os.path.join(OUT,n+'.wav'); w=wave.open(fn,'wb'); w.setnchannels(2 if st else 1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
    if ogg: subprocess.run(['ffmpeg','-y','-loglevel','error','-i',fn,'-c:a','libvorbis','-q:a','6',os.path.join(OUT,n+'.ogg')],check=True); os.remove(fn)
def sweep(f0,f1,d,k=1.0): x=t(d); f=f0+(f1-f0)*(x/d)**k; return np.sin(2*np.pi*np.cumsum(f)/SR)
# --- springy boing: chirped, wobbling metal spring
def boing(f,d,wob=26,depth=.22):
    x=t(d); fr=f*(1+.55*np.exp(-x*16))*(1+depth*np.exp(-x*7)*np.sin(2*np.pi*wob*x)); ph=2*np.pi*np.cumsum(fr)/SR
    y=np.sin(ph)+.42*np.sin(2.01*ph)*np.exp(-x*10)+.2*np.sin(3.9*ph)*np.exp(-x*18); return fade(y*np.exp(-x*7.5)*np.minimum(1,x/.004))
for i,f in enumerate((205,222,190)): save(f'boing{i+1}',norm(boing(f,.42),.7))
save('boing_big',norm(boing(168,.6,21,.3)+.35*np.pad(boing(336,.5,21,.2),(0,int(.1*SR)))[:int(.6*SR)],.8))
save('boing_mushroom',norm(boing(128,.8,15,.42)+.3*sweep(200,900,.8,.5)*np.exp(-t(.8)*6),.85))
def land(f,noise,nf,d=.18): x=t(d); return fade(sweep(f*1.8,f,d,.4)*np.exp(-x*32)+noise*filt(rng.normal(size=len(x)),nf,'band')*np.exp(-x*60))
save('land_grass',norm(land(95,.8,[300,1800]),.6)); save('land_wood',norm(land(170,.7,[500,2600])+.5*np.sin(2*np.pi*410*t(.18))*np.exp(-t(.18)*45),.6)); save('land_stone',norm(land(130,1.0,[900,4200])+.35*np.sin(2*np.pi*860*t(.18))*np.exp(-t(.18)*60),.55))
save('land_ice',norm(land(210,.4,[2500,8000])+.5*np.sin(2*np.pi*2350*t(.18))*np.exp(-t(.18)*38)+.3*np.sin(2*np.pi*3710*t(.18))*np.exp(-t(.18)*50),.5)); save('land_cookie',norm(land(120,1.2,[1200,6000],.2),.6))
def bell(f,d,parts=((1,1,1),(2.0,.55,1.4),(3.01,.35,2),(4.2,.2,3),(5.4,.12,4)),dec=3.2): x=t(d); return sum(a*np.sin(2*np.pi*f*r*x)*np.exp(-x*dec*k) for r,a,k in parts)*np.minimum(1,x/.002)
def put(buf,x,at,g=1.0):
    i=int(at*SR); e=min(len(buf),i+len(x)); buf[i:e]+=x[:e-i]*g
N=lambda m:440*2**((m-69)/12)
b=np.zeros(int(SR*.9)); [put(b,bell(N(m),.6,dec=7),k*.055,.6) for k,m in enumerate((84,88,91,96))]; save('perfect',norm(fade(b),.6))
b=np.zeros(int(SR*.7)); [put(b,bell(N(m),.5,dec=8),k*.07) for k,m in enumerate((88,95))]; save('fish',norm(fade(b),.6))
b=np.zeros(int(SR*1.5)); [put(b,bell(N(m),1.0,dec=4),k*.10) for k,m in enumerate((72,76,79,84))]; save('checkpoint',norm(fade(b),.65))
b=np.zeros(int(SR*3.2)); put(b,bell(N(76),3.2,((.5,.6,.6),(1,1,1),(1.19,.4,1.2),(1.5,.35,1.5),(2,.5,1.6),(2.74,.3,2.2),(3.76,.2,3)),1.3),0); put(b,bell(N(76),2.6,((.5,.6,.6),(1,1,1),(1.19,.4,1.2),(2,.5,1.6),(2.74,.3,2.2)),1.5),.55,.6); save('goal_bell',norm(fade(b,.002,.3),.75))
# --- cat voice: formant-filtered glottal pulse
def meow(f0,f1,f2,d,vow=((500,900),(850,1500),(420,850)),breath=.05):
    x=t(d); u=x/d; f=np.interp(u,[0,.3,1],[f0,f1,f2])*(1+.012*np.sin(2*np.pi*6*x)); ph=np.cumsum(f)/SR; src=sum(np.sin(2*np.pi*k*ph)/k**1.1 for k in range(1,18))+breath*rng.normal(size=len(x)); out=np.zeros_like(x); blk=512
    # time-varying formants by cross-fading three static filterings
    segs=[sum(filt(src,[a*.80,a*1.22],'band')*g for a,g in ((v[0],1),(v[1],.8),(2900,.32))) for v in vow]; w=[np.clip(1-u*2.4,0,1),np.clip(1-abs(u-.42)*2.4,0,1),np.clip(u*2.4-1.4,0,1)]; out=sum(s*k for s,k in zip(segs,w))
    return fade(out*np.minimum(1,x/.05)*np.minimum(1,(d-x)/.14),.01,.05)
save('meow_happy',norm(meow(620,860,700,.42),.7)); save('meow_jump',norm(meow(700,980,900,.24),.55)); save('meow_fall',norm(meow(820,900,380,1.05,((700,1300),(900,1600),(450,800))),.7)); save('meow_hello',norm(meow(520,760,560,.6),.7)); save('meow_ouch',norm(meow(900,1000,650,.2),.6))
x=t(1.0); save('fall',norm(fade(sweep(1300,240,1.0,.8)*np.exp(-x*1.2)*.6,.02,.2),.4))
x=t(.35); save('poof',norm(fade(filt(rng.normal(size=len(x)),[250,2200],'band')*np.exp(-x*13)),.5))
x=t(.7); c=filt(rng.normal(size=len(x)),[500,5200],'band')*np.exp(-x*7)*(rng.random(len(x))>.0); g=np.interp(x,np.linspace(0,.7,40),rng.random(40)**2); save('crumble',norm(fade(c*g),.6))
x=t(.09); save('ui_move',norm(fade(np.sin(2*np.pi*720*x)*np.exp(-x*60)),.3)); b=np.zeros(int(SR*.22)); put(b,np.sin(2*np.pi*660*t(.1))*np.exp(-t(.1)*40),0); put(b,np.sin(2*np.pi*990*t(.15))*np.exp(-t(.15)*32),.05); save('ui_click',norm(fade(b),.4)); b=np.zeros(int(SR*.22)); put(b,np.sin(2*np.pi*700*t(.1))*np.exp(-t(.1)*40),0); put(b,np.sin(2*np.pi*460*t(.15))*np.exp(-t(.15)*32),.05); save('ui_back',norm(fade(b),.4))
x=t(.16); save('bump',norm(land(150,.6,[250,1400],.16),.55))
def loopn(d,f,kind,o=2):
    n=int(SR*d); s=rng.normal(size=n*2); y=filt(s,f,kind,o); k=n//4; z=y[n//2:n//2+n+k].copy(); r=np.linspace(0,1,k); z[:k]=z[:k]*np.sqrt(r)+z[n:n+k]*np.sqrt(1-r); return z[:n]
w=np.stack([loopn(6,[180,900],'band')*(1+.3*np.sin(2*np.pi*np.arange(6*SR)/SR/3+p)) for p in (0,1.3)],1); save('wind_loop',norm(w,.6),True); save('skid_loop',norm(loopn(2,[1800,6500],'band'),.35),True)
# ------------------------------------------------------------------ music
def pluck(f,d,bright=.5,dec=.9965):
    n=int(SR/f); m=int(SR*d); buf=filt(np.concatenate([rng.uniform(-1,1,n)]),min(.98*SR/2,1200+6500*bright)); out=np.empty(m); b=buf.copy(); i=0
    while i<m: e=min(n,m-i); out[i:i+e]=b[:e]; b=dec*(.5*b+.5*np.roll(b,1)); i+=n
    return out*np.minimum(1,(d-t(d)[:m])/.03)
def marimba(f,d=.7): x=t(d); return (np.sin(2*np.pi*f*x)*np.exp(-x*6)+.35*np.sin(2*np.pi*f*3.93*x)*np.exp(-x*22)+.1*np.sin(2*np.pi*f*9.2*x)*np.exp(-x*50))*np.minimum(1,x/.002)
def pad(f,d): x=t(d); y=sum(np.sin(2*np.pi*f*(1+det)*x+p)+.4*np.sin(4*np.pi*f*(1+det)*x+p)+.15*np.sin(6*np.pi*f*(1+det)*x) for det,p in ((-.003,0),(.0025,1),(0,2))); return y*np.minimum(1,x/.5)*np.minimum(1,(d-x)/.6)/3
def bass(f,d): x=t(d); return (np.sin(2*np.pi*f*x)+.3*np.sin(4*np.pi*f*x)*np.exp(-x*6))*np.exp(-x*2.2)*np.minimum(1,x/.006)*np.minimum(1,(d-x)/.03)
def whistle(f,d): x=t(d); v=1+.006*np.sin(2*np.pi*5.4*x)*np.minimum(1,x/.2); return (np.sin(2*np.pi*np.cumsum(f*v)/SR)+.12*np.sin(4*np.pi*np.cumsum(f*v)/SR)+.02*rng.normal(size=len(x)))*np.minimum(1,x/.04)*np.minimum(1,(d-x)/.08)
def kick(): x=t(.25); return np.sin(2*np.pi*np.cumsum(48+90*np.exp(-x*38))/SR)*np.exp(-x*16)
def shaker(): x=t(.07); return filt(rng.normal(size=len(x)),6500,'high')*np.exp(-x*55)
def snap(): x=t(.14); return filt(rng.normal(size=len(x)),[1300,4200],'band')*np.exp(-x*42)
def reverb(x,d=1.6,mix=.22):
    ir=rng.normal(size=(int(SR*d),2))*np.exp(-np.arange(int(SR*d))/SR*4.2)[:,None]; ir=filt(ir,5200); ir/=np.sqrt((ir**2).sum(0)); w=np.stack([fftconvolve(x[:,c],ir[:,c])for c in(0,1)],1); return w*mix
def song(name,bpm,chords,mel,swing=.0,lead='whistle',strum=True,drums=1,key=0,padg=.05,arp='marimba'):
    beat=60/bpm; bars=len(chords); L=int(SR*beat*4*bars); buf=np.zeros((L+SR*4,2))
    def add(x,at,g,pan=0): i=int(at*SR); a=np.cos((pan+1)*np.pi/4)*1.3; c=np.sin((pan+1)*np.pi/4)*1.3; buf[i:i+len(x),0]+=x*g*a; buf[i:i+len(x),1]+=x*g*c
    leadf={'whistle':whistle,'marimba':lambda f,d:marimba(f,max(d,.5)),'bell':lambda f,d:bell(f,1.3,dec=3.2)*.7}[lead]
    for b,ch in enumerate(chords):
        T=b*4*beat; root=ch[0]+key; notes=[n+key for n in ch]
        add(bass(N(root-24 if root>=60 else root-12),beat*1.8),T,.30); add(bass(N((root-24 if root>=60 else root-12)+7),beat*.9),T+beat*2.5,.20); add(bass(N(root-24 if root>=60 else root-12),beat*.9),T+beat*3,.2)
        for n in notes: add(pad(N(n),beat*4.2),T,padg,(n%5-2)*.2)
        if strum:
            for k,(p,g) in enumerate(((0,1),(1,.55),(1.5,.7),(2,.9),(2.5,.5),(3,.65),(3.5,.75))):
                sw=swing*beat if p%1 else 0
                for j,n in enumerate(notes if k%2==0 else notes[::-1]): add(pluck(N(n+12),.9,.45,.994),T+p*beat+sw+j*.012,.075*g,-.35)
        seq=[0,1,2,3,2,1,2,1] if len(notes)>3 else [0,1,2,1,0,2,1,2]
        for k in range(8):
            if arp: add((marimba if arp=='marimba' else lambda f:bell(f,.9,dec=5)*.6)(N(notes[seq[k]%len(notes)]+24)),T+k*beat/2+(swing*beat if k%2 else 0),.055 if k%2 else .075,.4)
        if drums:
            for p in (0,2) if drums<2 else (0,1.5,2): add(kick(),T+p*beat,.34)
            for p in (1,3): add(snap(),T+p*beat,.13,.1)
            for k in range(8): add(shaker(),T+k*beat/2+(swing*beat if k%2 else 0),.05 if k%2 else .085,.5)
    at=0
    for n,d in mel:
        if n: add(leadf(N(n+key),min(d*beat*.95,4)),at*beat,.105 if lead=='whistle' else .15,.05)
        at+=d
    assert abs(at-bars*4)<1e-6,(name,at,bars*4)
    buf=buf+reverb(buf)[:len(buf)]; out=buf[:L].copy(); tail=buf[L:]; out[:len(tail)]+=tail[:L]; out=np.tanh(filt(out,35,'high')*1.25); save(name,norm(out,.8),True); print(name,round(L/SR,1),'s rms',round(float(np.sqrt((out**2).mean())),3))
C=[60,64,67,72];Am=[57,60,64,69];F=[53,57,60,65];G=[55,59,62,67];Dm=[62,65,69,74];Em=[52,55,59,64];Bb=[58,62,65,70];E7=[52,56,59,62];Fm=[53,56,60,65];Ab=[56,60,63,68];Eb=[51,55,58,63];Cm=[60,63,67,72];Gm=[55,58,62,67]
song('music_day',116,[C,G,Am,F,C,G,F,G]*2,
 [(79,1),(76,.5),(79,.5),(84,1),(79,1),(83,1),(79,.5),(74,.5),(79,2),(81,1),(76,.5),(81,.5),(84,1),(81,1),(77,.5),(79,.5),(81,1),(79,2),(76,1),(79,.5),(84,.5),(88,1),(84,1),(86,1),(83,.5),(79,.5),(83,2),(81,.5),(84,.5),(81,1),(77,1),(81,1),(79,3),(0,1),
  (84,.5),(83,.5),(84,1),(79,2),(83,.5),(81,.5),(83,1),(79,2),(81,.5),(79,.5),(81,1),(76,2),(77,1),(76,1),(77,1),(79,1),(84,1),(88,1),(86,.5),(84,.5),(83,1),(79,1),(83,1),(86,2),(84,1),(81,1),(77,1),(81,1),(79,2),(83,1),(0,1)],swing=.06)
song('music_dusk',98,[Am,F,C,G,Am,F,Dm,E7]*2,
 [(76,1.5),(74,.5),(72,1),(69,1),(72,1.5),(74,.5),(77,2),(76,1),(79,1),(76,1),(72,1),(74,3),(0,1),(76,1.5),(74,.5),(72,1),(76,1),(81,2),(77,1),(76,1),(74,1),(77,1),(81,1),(77,1),(76,3),(0,1),
  (81,1),(84,1),(83,1),(81,1),(77,2),(81,2),(79,1),(76,1),(79,1),(84,1),(83,3),(0,1),(81,1),(84,1),(88,1),(84,1),(81,2),(77,2),(74,1),(77,1),(76,1),(74,1),(76,3),(0,1)],swing=.10,lead='marimba',drums=1)
song('music_night',88,[Cm,Ab,Eb,Bb,Cm,Ab,Fm,Gm]*2,
 [(75,2),(79,1),(82,1),(80,3),(0,1),(79,2),(75,1),(79,1),(77,3),(0,1),(75,2),(79,1),(84,1),(87,2),(84,2),(80,1.5),(79,.5),(77,2),(74,3),(0,1),(84,2),(82,1),(79,1),(80,2),(84,2),(82,1),(79,1),(75,2),(77,3),(0,1),(79,1),(82,1),(84,1),(87,1),(84,2),(80,2),(77,1),(80,1),(84,1),(80,1),(79,3),(0,1)],lead='bell',strum=False,drums=1,padg=.085,arp='bell')
song('music_menu',104,[F,C,Dm,Bb,F,C,Bb,C],
 [(77,1),(81,1),(84,1.5),(81,.5),(79,2),(76,1),(79,1),(77,1),(81,1),(86,1),(84,1),(82,3),(0,1),(81,1),(84,1),(89,1.5),(86,.5),(84,2),(79,2),(82,1),(81,1),(79,1),(77,1),(79,3),(0,1)],swing=.08,drums=1)

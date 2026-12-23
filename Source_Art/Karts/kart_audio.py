"""Race sounds and the race song; uses the same instruments as ../make_audio.py.  py -3.12 kart_audio.py <out_dir> <scratch_dir>"""
import sys, os
OUTDIR,TMP=sys.argv[1],sys.argv[2]; here=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(here,'..','make_audio.py'),encoding='utf8').read(); sys.argv=['make_audio.py',TMP]
exec(src[:src.index("song('music_day'")])
OUT=OUTDIR   # from here on the shared save() writes into the game
rng=np.random.default_rng(12)
# engine: two seconds, whole number of cycles, so it loops without a click; the game changes the pitch
d=2.0; n=int(SR*d); x=np.arange(n)/SR; f=62.0; y=np.zeros(n)
for k,a in ((1,.9),(2,1),(3,.55),(4,.5),(5,.22),(6,.26),(8,.12),(10,.07)): y+=a*np.sin(2*np.pi*f*k*x+k*k*.7)
y*=1+.28*np.sin(2*np.pi*f/2*x)+.10*np.sin(2*np.pi*3*x); nz=loopn(d,[300,1500],'band'); save('kart_engine',norm(np.tanh(y*.5)+.10*nz/np.abs(nz).max(),.5),True)
x=t(1.1); save('kart_boost',norm(fade(filt(rng.normal(size=len(x)),[350,3800],'band')*np.exp(-x*3.4)*np.minimum(1,x/.03)*.7+sweep(220,880,1.1,.5)*np.exp(-x*4)*.5,.004,.1),.6))
x=t(.5); save('kart_throw',norm(fade(filt(rng.normal(size=len(x)),[500,4200],'band')*np.sin(np.pi*np.minimum(1,x/.4))**2+.5*sweep(420,900,.5,.7)*np.exp(-x*7),.01,.05),.5))
b=np.zeros(int(SR*1.0)); put(b,boing(330,.5),0,.6); x=t(.9); put(b,sweep(900,260,.9,1)*np.sin(2*np.pi*(7*x+9*x*x))**2*np.exp(-x*2.4),.03,.7); save('kart_hit',norm(fade(b),.6))
def seqn(notes,step,dec=5,g=.5,d=.8):
    b=np.zeros(int(SR*(step*len(notes)+d)))
    for i,m in enumerate(notes): 
        for q in (m if isinstance(m,tuple) else (m,)): put(b,bell(N(q),d,dec=dec),i*step,g)
    return fade(b,.002,.05)
save('kart_item',norm(seqn([79,84,88,91],.055),.5)); save('kart_roll',norm(seqn([84],.05,20,.5,.16),.28)); save('kart_shield',norm(seqn([(72,79),(76,83),(79,86)],.09,3.2),.5))
x=t(.45); save('kart_beep',norm(fade((np.sin(2*np.pi*523.25*x)+.4*np.sin(2*np.pi*1046.5*x))*np.exp(-x*7)),.55)); x=t(.9); save('kart_go',norm(fade(sum(np.sin(2*np.pi*N(m)*x)+.35*np.sin(4*np.pi*N(m)*x) for m in (72,76,79,84))*np.exp(-x*3.6)),.6))
save('kart_lap',norm(seqn([(76,79),(79,84),(84,88)],.10,4),.5)); save('kart_final',norm(seqn([(79,84),(79,84),(83,86),(84,88),(88,91)],.115,4),.6)); x=t(.35); save('kart_spark',norm(fade(sweep(900,1900,.35,.6)*np.exp(-x*9)*.6+filt(rng.normal(size=len(x)),[4000,9000],'band')*np.exp(-x*16)*.5),.4))
b=np.zeros(int(SR*3.4)); 
for i,(ns,at) in enumerate((((60,64,67,72),0),((60,64,67,72),.18),((60,64,67,72),.36),((65,69,72,77),.54),((67,71,74,79),.90),((72,76,79,84,88),1.26))):
    for m in ns: put(b,marimba(N(m+12),.8),at,.18); put(b,bell(N(m),1.6 if i==5 else .5,dec=2.4),at,.21)
put(b,kick(),0,.5); put(b,kick(),.54,.5); put(b,kick(),1.26,.8); save('kart_finish',norm(fade(b),.7))
song('music_race',152,[C,G,Am,F,C,G,F,G,Am,F,C,G,Am,F,Dm,G]*1,
 [(84,.5),(84,.5),(88,1),(84,.5),(79,.5),(76,1),(83,.5),(83,.5),(86,1),(83,.5),(79,.5),(74,1),(81,.5),(84,.5),(88,1),(91,1),(88,1),(89,.5),(88,.5),(86,.5),(84,.5),(81,2),
  (84,.5),(84,.5),(88,1),(91,.5),(88,.5),(84,1),(86,.5),(88,.5),(86,.5),(83,.5),(79,2),(81,.5),(84,.5),(89,1),(88,.5),(86,.5),(84,1),(83,.5),(84,.5),(86,1),(79,2),
  (88,1),(84,.5),(88,.5),(93,1),(91,1),(89,1),(84,.5),(89,.5),(93,2),(91,1),(88,.5),(91,.5),(96,1),(91,1),(86,.5),(88,.5),(86,.5),(83,.5),(79,2),
  (88,1),(84,.5),(88,.5),(93,1),(91,1),(89,.5),(88,.5),(86,.5),(84,.5),(89,2),(86,.5),(89,.5),(93,1),(89,1),(86,1),(88,.5),(86,.5),(83,1),(86,2)],lead='marimba',swing=.0,drums=2,padg=.04)

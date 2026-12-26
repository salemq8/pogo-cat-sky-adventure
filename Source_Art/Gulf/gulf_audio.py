"""Sounds of the new items and crashes, and the race song of the Gulf cities (D Hijaz, oud, ney, darbuka, claps); same instruments as ../make_audio.py.
py -3.12 gulf_audio.py <out_dir> <scratch_dir>"""
import sys, os
OUTDIR,TMP=sys.argv[1],sys.argv[2]; here=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(here,'..','make_audio.py'),encoding='utf8').read(); sys.argv=['make_audio.py',TMP]
exec(src[:src.index("song('music_day'")])
OUT=OUTDIR; rng=np.random.default_rng(31)
nz=lambda x,f,k='band':filt(rng.normal(size=len(x)),f,k)
def metal(fs,d,dec): x=t(d); return sum(np.sin(2*np.pi*f*x+i)*np.exp(-x*dec*(1+.25*i))/(1+.4*i) for i,f in enumerate(fs))
# shield: panels click into place one after the other, then ring; breaking is glass
b=np.zeros(int(SR*1.1))
for i in range(9): put(b,bell(N(76+[0,2,4,7,9,12,14,16,19][i]),.35,dec=11)*.6+np.pad(nz(t(.03),[2500,9000])*np.exp(-t(.03)*150),(0,int(.35*SR)-int(SR*.03))),i*.045,.5)
put(b,bell(N(88),.7,dec=4)+bell(N(95),.7,dec=5)*.6,.42,.6); save('shield_on',norm(fade(b),.5))
b=np.zeros(int(SR*1.2)); put(b,nz(t(.3),[1800,11000])*np.exp(-t(.3)*18),0,.8)
for i in range(16): put(b,metal([rng.uniform(2200,5200)*k for k in (1,1.58,2.3)],.3,20),rng.uniform(0,.45)**1.3,.32*(1-i/22))
save('shield_break',norm(fade(b),.6))
# air horn of a truck
x=t(1.05); f=1-.10*np.exp(-x*30)+.004*np.sin(2*np.pi*6*x); y=np.zeros(len(x))
for q,g in ((233.1,1),(293.7,.9),(349.2,.8),(466.2,.35)):
    ph=np.cumsum(q*f)/SR; y+=g*sum(np.sin(2*np.pi*k*ph)/k**.85 for k in range(1,14))
y=np.tanh(filt(y,[180,4200],'band')*.55); save('horn',norm(fade(y*np.minimum(1,x/.018)*np.minimum(1,(1.05-x)/.16)+.05*nz(x,[800,5000])*np.exp(-x*8),.004,.05),.75))
# falcon: two hoarse cries
b=np.zeros(int(SR*1.0))
for at,d,g in ((0,.42,1),(.46,.34,.7)):
    x=t(d); u=x/d; fr=np.interp(u,[0,.12,.7,1],[2300,3150,2700,1900])*(1+.018*np.sin(2*np.pi*31*x)); ph=np.cumsum(fr)/SR; y=(np.sin(2*np.pi*ph)+.45*np.sin(4*np.pi*ph)+.2*np.sin(6*np.pi*ph))*(.72+.28*np.sign(np.sin(2*np.pi*62*x)))+.16*nz(x,[2200,7000]); put(b,fade(y*np.minimum(1,x/.02)*np.minimum(1,(d-x)/.12)),at,g)
save('falcon',norm(fade(filt(b,900,'high')),.5))
x=t(1.0); ph=np.cumsum(110+150*x)/SR; y=(np.sin(2*np.pi*ph)+.5*np.sin(4*np.pi*ph)+.3*np.sin(6*np.pi*ph))*(.6+.4*np.sin(2*np.pi*(9+8*x)*x))*np.exp(-x*1.6)+.25*np.sin(2*np.pi*np.cumsum(900+700*np.sin(2*np.pi*11*x))/SR)*np.exp(-x*3); save('magnet',norm(fade(y,.02,.12),.5))
x=t(1.6); y=nz(x,[260,2600])*(np.sin(np.pi*np.minimum(1,x/1.6))**1.4)*(.75+.25*np.sin(2*np.pi*2.3*x))+.35*nz(x,[3000,9000])*np.sin(np.pi*x/1.6)**3; save('sandstorm',norm(fade(y,.02,.2),.55))
x=t(.42); save('splat',norm(fade(nz(x,[300,2400])*np.exp(-x*16)+.7*sweep(520,120,.42,.5)*np.exp(-x*14)+.4*nz(x,[2500,7000])*np.exp(-((x-.09)/.035)**2)),.55))
x=t(1.3); y=nz(x,[350,6500])*np.exp(-x*4.6)*np.minimum(1,x/.01)+.9*sweep(170,60,1.3,.5)*np.exp(-x*9); b=np.zeros(int(SR*1.4)); put(b,y,0)
for i in range(12): put(b,sweep(rng.uniform(500,900),rng.uniform(1100,1900),.07,1)*np.exp(-t(.07)*40),.25+rng.uniform(0,.8),.10)
save('splash',norm(fade(b,.002,.2),.7))
b=np.zeros(int(SR*.75))
for at,g,p in ((0,1,1),(.17,.45,1.16),(.30,.24,1.3),(.40,.12,1.42)): put(b,(metal([310*p,540*p,880*p],.2,30)+.5*nz(t(.2),[700,3200])*np.exp(-t(.2)*60)),at,g)
save('cone',norm(fade(b),.55))
x=t(.6); y=nz(x,[200,3800])*np.exp(-x*20)+.55*metal([188,317,502,771,1190,1730],.6,13)+.8*sweep(150,55,.6,.5)*np.exp(-x*17); b=np.zeros(int(SR*.7)); put(b,np.tanh(y*1.3),0)
for i in range(6): put(b,metal([rng.uniform(1500,4200)],.09,45),.05+rng.uniform(0,.3),.12)
save('kart_crash',norm(fade(b),.7))
x=t(.75); save('kart_slip',norm(fade((np.sin(2*np.pi*np.cumsum(np.interp(x,[0,.12,.75],[900,1500,420])*(1+.02*np.sin(2*np.pi*9*x)))/SR))*np.minimum(1,x/.03)*np.exp(-x*1.6)+.25*nz(x,[1500,6000])*np.exp(-x*5),.005,.12),.5))

# ------------------------------------------------------------------ the song
def dum(): x=t(.34); return np.sin(2*np.pi*np.cumsum(74+60*np.exp(-x*45))/SR)*np.exp(-x*11)+.25*nz(x,[200,900])*np.exp(-x*70)
def tak(): x=t(.13); return .8*np.sin(2*np.pi*880*x)*np.exp(-x*60)+nz(x,[1700,6500])*np.exp(-x*48)
def ka(): x=t(.08); return nz(x,[2600,8000])*np.exp(-x*75)
def clap():
    b=np.zeros(int(SR*.16))
    for a in (0,.009,.019): put(b,nz(t(.12),[900,4200])*np.exp(-t(.12)*50),a,.6)
    return b
def oud(f,d): y=pluck(f,d,.62,.9958)[:int(SR*d)]; z=pluck(f*1.0035,d,.40,.9962)[:len(y)]; n=min(len(y),len(z)); return y[:n]+.7*z[:n]
def ney(f,d): x=t(d); v=1+.010*np.sin(2*np.pi*5.2*x)*np.clip((x-.12)/.25,0,1)-.03*np.exp(-x*28); p=np.cumsum(f*v)/SR; return (np.sin(2*np.pi*p)+.28*np.sin(4*np.pi*p)+.10*np.sin(6*np.pi*p)+.10*nz(x,[f*1.5,min(f*6,9000)]))*np.minimum(1,x/.05)*np.minimum(1,(d-x)/.07)
D=[62,66,69,74]; Eb=[63,67,70,75]; Gm=[62,67,70,74]; Cm=[60,63,67,72]
A=[(74,.5),(75,.5),(78,.5),(79,.5),(81,1),(78,1), (79,.5),(78,.5),(75,.5),(78,.5),(74,2), (74,.5),(75,.5),(78,.5),(79,.5),(81,.5),(82,.5),(81,1), (79,.5),(81,.5),(79,.5),(78,.5),(75,2),
   (82,1),(81,.5),(79,.5),(81,1),(78,1), (79,.5),(78,.5),(75,.5),(78,.5),(79,2), (78,.5),(75,.5),(74,.5),(72,.5),(75,1),(78,1), (75,.5),(74,.5),(72,.5),(75,.5),(74,2)]
B=[(86,1.5),(84,.5),(82,1),(81,1), (82,.5),(81,.5),(79,.5),(81,.5),(82,2), (84,1.5),(82,.5),(81,1),(79,1), (81,.5),(79,.5),(78,.5),(79,.5),(81,2),
   (86,.5),(86,.5),(87,1),(86,.5),(84,.5),(82,1), (84,.5),(82,.5),(81,.5),(82,.5),(79,2), (81,.5),(82,.5),(81,.5),(79,.5),(78,.5),(79,.5),(78,.5),(75,.5), (78,1),(75,1),(74,2)]
CA=[D,D,D,Eb,Gm,Gm,Cm,D]; CB=[Gm,Gm,Cm,D,Eb,Gm,D,D]; bpm=146; beat=60/bpm; parts=[('A',A,CA),('A2',A,CA),('B',B,CB),('A3',A,CA)]; bars=32; L=int(SR*beat*4*bars); buf=np.zeros((L+SR*4,2)); dry=np.zeros_like(buf)
def add(x,at,g,pan=0,to=None):
    to=buf if to is None else to; i=int(at*SR); a=np.cos((pan+1)*np.pi/4)*1.3; c=np.sin((pan+1)*np.pi/4)*1.3; to[i:i+len(x),0]+=x*g*a; to[i:i+len(x),1]+=x*g*c
DUM,TAK,KA,CL,SH=dum(),tak(),ka(),clap(),shaker(); bar=0
for name,mel,ch in parts:
    T0=bar*4*beat
    for b,c in enumerate(ch):
        T=T0+b*4*beat; r=c[0]-24
        for p,q,g in ((0,0,.34),(1.5,0,.26),(3,7,.24),(3.5,0,.2)): add(bass(N(r+q),beat*(1.4 if p<3 else .5)),T+p*beat,g)
        for n in c[:3]: add(pad(N(n),beat*4.2),T,.030 if name!='B' else .05,(n%5-2)*.2)
        # khaliji beat: dum . . dum . . tak .   with small strokes between
        for p,s,g,pan in ((0,DUM,.50,0),(1.5,DUM,.40,0),(3,TAK,.22,.25),(1,KA,.10,.3),(2,TAK,.12,.25),(2.5,KA,.10,.3),(3.5,KA,.12,.3),(.5,KA,.07,.3)): add(s,T+p*beat,g,pan,dry)
        if b%4==3:
            for k in range(4): add(TAK if k%2==0 else KA,T+(3+k*.25)*beat,.12+.02*k,.25,dry)
        for k in range(8): add(SH,T+k*beat/2,.035 if k%2 else .06,.55,dry)
        if name in('A2','A3'):
            for p in (.5,1,2,2.5,3,3.75): add(CL,T+p*beat,.11,-.45,dry)
            for k in range(8): add(oud(N(c[[0,2,1,2,0,2,1,2][k]%3]),beat*.45),T+k*beat/2,.055,-.4)
    at=0
    for n,d in mel:
        tt=T0+at*beat
        if name!='B':
            add(oud(N(n-12),min(d*beat*1.2,1.4)),tt,.21,-.08); add(oud(N(n),min(d*beat,1.2)),tt+.004,.12,.12)
            if d>=1:                                   # rolled strokes on long notes
                for k in range(1,int(d*4)): add(oud(N(n-12 if k%2 else n),beat*.25),tt+k*beat*.25,.075*(1-.06*k),.1)
            if name=='A3': add(ney(N(n),d*beat*.96),tt,.055,.2)
        else: add(ney(N(n),d*beat*.98),tt,.115,.05); add(oud(N(n-24),min(d*beat,1)),tt,.09,-.3)
        at+=d
    assert abs(at-32)<1e-6,(name,at); bar+=8
buf=buf+reverb(buf,1.4,.20)[:len(buf)]+dry+reverb(dry,.7,.08)[:len(dry)]; out=buf[:L].copy(); tail=buf[L:]; out[:len(tail)]+=tail; out=np.tanh(filt(out,38,'high')*1.2); save('music_gulf',norm(out,.8),True); print('music_gulf',round(L/SR,1),'s rms',round(float(np.sqrt((out**2).mean())),3))

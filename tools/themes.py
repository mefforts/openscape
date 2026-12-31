"""Music for the country, a tune for each way of building and one for a town square, and what the animals say. All synthesised, like everything in audio.py."""
from audio import *
from audio import save,band,T,lfo
BAR=4.;N_=12 # a loop is twelve bars of four seconds
hz=lambda m:440*2**((m-69)/12)
def mix(b,x,at,g=1.,echo=()):
    for d,k in((0,1.),*echo): i=(int((at+d)*SR)+np.arange(len(x)))%len(b);b[i]+=x*g*k
def pluck(f,s=2.6,bright=.5,r=None): # a string, let go
    q=T(s);return sum(np.sin(2*np.pi*f*h*(1+.0004*h*h)*q)*np.exp(-q*(1.3+h*(1.7-bright)))/h**(1.5-bright*.6) for h in range(1,11))*np.minimum(q*500,1)
def flute(f,s,r,breath=.05,vib=.006): q=T(s);e=np.minimum(q/.12,1)*np.minimum((s-q)/.25,1);ph=2*np.pi*np.cumsum(f*(1+vib*np.sin(2*np.pi*5*q)*np.clip(q-.3,0,1)))/SR;return (np.sin(ph)+.22*np.sin(2*ph)+.08*np.sin(3*ph)+band(len(q),max(f*.8,300),f*3+500,r)*breath)*e
def fiddle(f,s,r): q=T(s);e=np.minimum(q/.05,1)*np.minimum((s-q)/.08,1);ph=2*np.pi*np.cumsum(f*(1+.005*np.sin(2*np.pi*5.6*q)*np.clip(q*3-.4,0,1)))/SR;return sum(np.sin(h*ph)/h**1.15*(1.5 if h in(3,4,5) else 1.) for h in range(1,12))*e*.5
def pad(f,s,r,bright=1.9,n=6): q=T(s);e=np.minimum(q/(s*.3),1)*np.minimum((s-q)/(s*.3),1);return sum(sum(np.sin(2*np.pi*f*(1+d)*h*q+r.random()*6)/h**bright for h in range(1,n)) for d in(-.004,0,.0045))*e*.33
def bell(f,s=4.,k=2.76): q=T(s);return (np.sin(2*np.pi*f*q)+.45*np.sin(2*np.pi*f*k*q)*np.exp(-q*2.5)+.2*np.sin(2*np.pi*f*5.4*q)*np.exp(-q*5))*np.exp(-q*1.1)*np.minimum(q*250,1)
def drum(f=70,s=.9,snap=.12,r=None): q=T(s);return np.sin(2*np.pi*(f*q+f*.22*(1-np.exp(-q*28))))*np.exp(-q*6)+band(len(q),300,2600,r)*np.exp(-q*42)*snap
def tune(r,scale,bars,density,lo,hi,rhythm): # a phrase, answered, with one change the third time: AABA over the bars
    def phrase(home):
        out=[];p=home
        for at in rhythm:
            if r.random()<density: p=int(np.clip(p+r.choice([-2,-1,-1,0,1,1,2,3]),lo,hi));out.append([at,p])
        if out: out[-1][1]=home
        return out
    A,B_=phrase(0),phrase(2);S=lambda d:scale[d%len(scale)]+12*(d//len(scale));res=[]
    for i,ph in zip(range(0,bars,2),[A,A,B_,A,B_,A]): res+=[(i*BAR+a,S(p)) for a,p in ph]
    return res
E8=((.375,.35),(.75,.18),(1.125,.09))
def theme(n):
    r=np.random.default_rng({'music_north':5,'music_sand':12,'music_lamp':21,'music_glow':33,'music_steppe':44,'music_town':58,'music_else':71}[n]);b=np.zeros(int(SR*BAR*N_))
    if n=='music_north': # low strings, a horn a long way off, one great drum
        for i,c in enumerate(((38,45,50,53,57),(34,46,50,53,58),(36,43,52,55,60),(38,45,50,53,57),(31,43,50,55,58),(33,45,49,52,57))):
            for m in c: mix(b,pad(hz(m),11,r,1.6,7),i*8,.10)
            for a,g in((0,.5),(6,.28),(7,.18)): mix(b,drum(46,1.8,.05,r),i*8+a,g)
        for a,m in tune(r,[62,64,65,67,69,70,72],12,.7,-2,5,(0,1.5,2,3,4.5,6)): mix(b,flute(hz(m-12),1.9,r,.03,.003)*1.,a,.13,((.6,.4),(1.2,.25),(1.9,.12)))
    if n=='music_sand': # a plucked string in the old scale with the wide step in it, a hand drum, a drone
        for i in range(6):
            for m,g in((38,.14),(45,.10),(50,.05)): mix(b,pad(hz(m),10,r,1.4,8),i*8,g)
            for a,f,g in((0,74,.34),(1,150,.12),(1.5,74,.2),(2.5,74,.24),(3,150,.14),(3.5,150,.09)): [mix(b,drum(f,.5,.3,r),i*8+a+k,g) for k in(0,4)]
        for a,m in tune(r,[62,63,66,67,69,70,73],12,.86,-3,8,(0,.5,.75,1,2,2.5,3,3.5,4,4.5,5,5.25,5.5,6)): mix(b,pluck(hz(m),1.6,.8),a,.17,E8);r.random()<.25 and mix(b,pluck(hz(m+1),.5,.8),a-.09,.08)
    if n=='music_lamp': # five notes, silk strings, water bells
        for i,c in enumerate(((50,57,64,69),(47,54,62,66),(43,55,62,69),(45,57,64,66),(47,59,62,69),(45,52,59,64))):
            for m in c: mix(b,pad(hz(m),11,r,2.3,5),i*8,.075)
            for k in range(3): mix(b,bell(hz(r.choice([81,83,86,88,90]))),i*8+r.integers(0,16)*.5,.035,E8)
        for a,m in tune(r,[62,64,66,69,71],12,.72,-2,8,(0,1,1.5,3,4,4.5,5,6.5)): mix(b,pluck(hz(m),3.2,.35),a,.21,((.5,.3),(1.,.14)));r.random()<.2 and mix(b,pluck(hz(m+12),2.2,.3),a+.12,.08)
    if n=='music_glow': # slow lights under the leaves
        for i,c in enumerate(((49,56,61,64,71),(45,57,61,64,68),(42,54,61,66,69),(44,56,59,63,68),(45,52,61,64,71),(47,54,59,63,66))):
            for m in c: mix(b,pad(hz(m),12,r,2.0,6),i*8,.085)
        for k in range(46): m=r.choice([73,76,78,80,83,85,88]);mix(b,bell(hz(m),3.,1.5),r.integers(0,96)*.5,.03+.03*r.random(),((.55,.5),(1.1,.3),(1.65,.18),(2.2,.1)))
        for a,m in tune(r,[61,63,64,68,71],12,.5,-1,6,(0,2,3,5,6)): mix(b,flute(hz(m),2.4,r,.10,.004),a,.06,((.7,.45),(1.4,.25)))
    if n=='music_steppe': # a drone with a whistle in it, a flute, hoofbeats
        q=T(BAR*N_);
        for f,a in((73.42,.20),(110.13,.10)): f=round(f*48)/48;b+=sum(np.sin(2*np.pi*f*h*q)/h**.95*(1+.5*np.sin(2*np.pi*q*(h%5+1)/48+h)) for h in range(1,14))*a*.5
        for i in range(48): m=[74,76,78,81,78,76][(i//2)%6];mix(b,flute(hz(m+12),1.05,r,.0,.0),i,.012)
        for i in range(12):
            for a,g in((0,.26),(.5,.10),(.75,.13),(1,.20),(1.5,.10),(1.75,.12),(2,.26),(2.5,.10),(2.75,.13),(3,.20),(3.5,.14)): i>1 and mix(b,drum(92 if a%1 else 66,.4,.22,r),i*4+a,g)
        for a,m in tune(r,[62,64,67,69,71],12,.78,-1,7,(0,.75,1,2,3,4,4.75,5,6)): mix(b,flute(hz(m),1.3,r,.16,.012),a,.12,((.5,.3),(1.,.15)))
    if n=='music_else': # a music box winding down somewhere, and somebody humming under it
        S=[0,2,4,7,9]
        for k in range(N_):
            root=[196.,174.6,220.,164.8,196.,146.8,174.6,196.][k%8]
            mix(b,pad(root/2,BAR*1.5,r,2.3),k*BAR,.10);mix(b,pad(root*.75,BAR*1.5,r,2.6),k*BAR,.05)
            for i in range(6):
                if r.random()<.62: mix(b,bell(root*4*2**(S[r.integers(5)]/12),3.2,3.01),(k+i/6)*BAR+r.normal()*.012,.050*(1.25 if i==0 else .8),((.42,.38),(.87,.20)))
            if k%4==2: mix(b,flute(root*2*2**(S[r.integers(3)]/12),BAR*.9,r,.10),(k+.1)*BAR,.045,((.5,.3),))
    if n=='music_town': # a fiddle and a lute, for a square with people in it
        for i,c in enumerate(((50,57,62,66),(50,57,62,66),(43,55,59,62),(45,57,61,64),(47,54,59,62),(43,55,59,62),(45,52,57,61),(50,57,62,66),(43,50,59,62),(50,57,62,66),(45,57,61,64),(50,57,62,66))):
            for k in range(8): mix(b,pluck(hz(c[[0,2,3,2,1,3,2,3][k]]),1.4,.45),i*4+k*.5,.13 if k%4 else .19)
            for a,f,g in((0,80,.22),(1,170,.07),(2,80,.18),(3,170,.09),(3.5,170,.05)): mix(b,drum(f,.4,.35,r),i*4+a,g)
        for a,m in tune(r,[62,64,66,67,69,71,73],12,.92,0,9,(0,.5,1,1.25,1.5,2,2.5,3,4,4.5,5,5.25,5.5,6,6.5)): mix(b,fiddle(hz(m+12),.42,r),a,.052,((.25,.2),(.5,.1)))
    k=np.hanning(7);k/=k.sum();save(n,np.tanh(np.convolve(np.r_[b[-3:],b,b[:3]],k,'valid')*1.2),.55)
def voice(n):
    r=np.random.default_rng(sum(map(ord,n)))
    def throat(s,f,F,rough=0.,e=None,brk=0.): # a buzz shaped by a mouth. f and F may move
        q=T(s);f=np.broadcast_to(f(q) if callable(f) else f,q.shape)*(1+brk*np.sign(np.sin(2*np.pi*19*q))*.5);ph=2*np.pi*np.cumsum(f)/SR;x=sum(np.sin(h*ph)*(sum(a*np.exp(-((h*f-c*(1 if not callable(F) else F(q)))/w)**2) for c,w,a in FM)+.02) for h in range(1,26));x=x*(1+rough*np.sin(2*np.pi*31*q));return x*(np.sin(np.pi*np.clip(q/s,0,1))**.5 if e is None else e(q))
    if n=='bleat': FM=((750,220,1.),(1500,300,.6),(2600,400,.25));x=throat(.75,lambda q:330-60*q+26*np.sin(2*np.pi*11*q),1.,.45)
    if n=='low': FM=((320,130,1.),(700,200,.5),(1500,400,.12));x=throat(1.9,lambda q:88+26*np.sin(np.pi*np.clip(q/1.5,0,1))-10*q,1.,.22);x+=band(len(x),100,900,r,.5)*.10*np.abs(x)
    if n=='bark': FM=((900,260,1.),(1900,400,.5));x=np.concatenate([throat(.12,lambda q:420-900*q,1.,.2),np.zeros(int(.10*SR)),throat(.10,lambda q:460-900*q,1.,.2)])
    if n=='bugle': FM=((900,400,1.),(2100,500,.4));x=throat(2.8,lambda q:260+520*np.clip(q/.7,0,1)**1.4-380*np.clip((q-2.1)/.6,0,1)+9*np.sin(2*np.pi*6*q),1.,.06)
    if n=='groan': FM=((420,160,1.),(900,240,.5));x=throat(1.7,lambda q:128+22*np.sin(2*np.pi*1.3*q)-20*q,1.,.6)
    if n=='grunt': FM=((420,200,1.),(1000,300,.4));x=np.concatenate([throat(.16,lambda q:98-120*q,1.,.9)*g for g in(1.,.8)]+[throat(.30,lambda q:84-60*q,1.,.9)])
    if n=='chime': q=T(3.4);x=sum(np.sin(2*np.pi*f*q+3*np.sin(2*np.pi*.7*q))*np.exp(-((q-c)/.5)**2)*a for f,c,a in((277,.7,1.),(415,1.2,.8),(554,1.7,.6),(831,2.1,.3)))
    if n=='giant': FM=((95,40,1.),(210,70,.7),(430,120,.25));x=throat(5.5,lambda q:38+13*np.sin(np.pi*np.clip(q/4.5,0,1))-3*q/5,1.,.12);x+=np.roll(x,int(.7*SR))*.35+np.roll(x,int(1.5*SR))*.2
    if n=='page': # paper changing hands
        q=T(.55);x=band(len(q),1400,8000,r)*(np.exp(-((q-.10)/.045)**2)*.8+np.exp(-((q-.27)/.07)**2)*(.6+.4*np.sin(2*np.pi*38*q))+np.exp(-((q-.43)/.02)**2)*.5)
    if n=='discover': # you have come across something
        x=np.zeros(int(5.5*SR))
        for i,(m,g) in enumerate(((50,.5),(62,.4),(69,.35),(74,.35),(78,.32),(81,.30),(86,.22))): v=bell(hz(m),4.5,2.0+.76*(i%2))*g;a=int(i*.11*SR);x[a:a+len(v)]+=v[:len(x)-a]
        x+=np.roll(x,int(.31*SR))*.3+np.roll(x,int(.67*SR))*.18
    if n=='whale_bell': q=T(5.);x=bell(110,5.,2.4)+bell(165,5.,2.7)*.4
    save(n,x*np.minimum((len(x)-np.arange(len(x)))/(SR*.05),1),.7)
def go(n): return theme(n) if n.startswith('music') else voice(n)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: list(ex.map(go,sys.argv[1:] or 'music_north music_sand music_lamp music_glow music_steppe music_town bleat low bark bugle groan grunt chime giant discover page'.split()))

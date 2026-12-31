"""Every sound is synthesised here; no samples."""
from common import *
import wave,sys
from concurrent.futures import ProcessPoolExecutor
SR=32000
def save(n,x,g=.8):
    x=np.asarray(x);x=x/(np.abs(x).max()+1e-9)*g;w=wave.open(f'{GAME}/audio/{n}.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
def band(n,lo,hi,r,p=0.):
    f=np.fft.rfftfreq(n,1/SR);s=(r.normal(size=f.size)+1j*r.normal(size=f.size))*np.exp(-((np.maximum(lo-f,0)/lo*2.2)**2))*np.exp(-((np.maximum(f-hi,0)/hi*1.6)**2))/np.maximum(f,20)**p;x=np.fft.irfft(s,n);return x/np.abs(x).max()
def T(s): return np.arange(int(s*SR))/SR
def lfo(n,k,r): # periodic, so loops are seamless
    t=np.arange(n)/n;return sum(np.sin(2*np.pi*(j*t+r.random()))/j for j in range(1,k+1))/2
def job(n):
    r=np.random.default_rng(sum(map(ord,n)));L=SR*12;t=T(12)
    def put(b,x,at):
        i=(int(at*SR)+np.arange(len(x)))%len(b);b[i]+=x
    if n=='growl': # the hound: a slack throat, pulses that wander in pitch, breath over the top
        q=T(1.6);e=np.clip(q/.18,0,1)*np.clip((1.6-q)/.5,0,1);f=np.cumsum(38+14*np.sin(q*5.1)+6*r.normal(size=len(q)).cumsum()/np.sqrt(len(q)))/SR;x=np.maximum(np.sin(2*np.pi*f),0)**6;m=len(q);x=np.convolve(x*(.6+.4*band(m,60,900,r)),np.sin(2*np.pi*210*T(.02))*np.exp(-T(.02)*160),'same');x/=np.abs(x).max();save(n,(x*.8+band(m,500,2600,r,.3)*.22*(1+x))*e,.7)
    if n=='song': # the sky-whales: long slides on a breathing throat, an answer a fifth up, and three valleys of echo
        q=T(13.);m=len(q);x=np.zeros(m)
        for at,d,f0,f1,f2,g in((.2,3.4,74,118,88,1.),(3.3,2.6,88,66,59,.8),(5.6,3.2,176,131,248,.5),(5.9,3.0,118,88,82,.7)):
            z=T(d);u=z/d;fq=np.interp(u,[0,.35,.7,1],[f0,f1,(f1+f2)/2,f2])*(1+.012*np.sin(2*np.pi*(4.2+u)*z)*u);ph=2*np.pi*np.cumsum(fq)/SR;v=sum(np.sin(k*ph+.6*np.sin(ph*.5))*w for k,w in((1,1.),(2,.46),(3,.22),(4,.10),(6,.05)))*np.sin(np.pi*u)**.8*(1+.16*np.sin(2*np.pi*21*z)*np.clip(1-u*2,0,1));i=int(at*SR);x[i:i+len(v)]+=v[:m-i]*g
        x+=band(m,50,300,r,.5)*.10*np.convolve(np.abs(x),np.ones(4000)/4000,'same');y=x.copy()
        for d,g in((.31,.42),(.73,.36),(1.21,.30),(1.97,.24),(2.9,.17)): i=int(d*SR);z=np.convolve(x,np.ones(14)/14,'same');y[i:]+=z[:-i]*g
        save(n,y*np.clip((13-q)/2.5,0,1),.8)
    if n=='fork': # one struck prong: nearly a pure tone, slow to die, with the blow itself on the front
        q=T(8.);x=sum(np.sin(2*np.pi*f*q+p)*a*np.exp(-q*k) for f,p,a,k in((220,0,1.,.42),(220.7,1,.6,.42),(440.5,2,.22,.7),(1378,0,.30,1.9),(3861,0,.10,5.)))*np.minimum(q*400,1)+band(len(q),900,5000,r)*np.exp(-q*60)*.5;y=x.copy()
        for d,g in((.29,.30),(.61,.22),(1.13,.15)): i=int(d*SR);y[i:]+=x[:-i]*g
        save(n,y*np.clip((8-q)/2,0,1),.7)
    if n=='mend': # the five of them, one after another, and then the ring itself: the note it stopped on, coming up again
        q=T(24.);m=len(q);x=np.zeros(m)
        for k,(f,at) in enumerate(((220,0.),(247.5,.9),(275,1.8),(330,2.7),(366.7,3.6))): z=T(11.);i=int(at*SR);v=(np.sin(2*np.pi*f*z)+.6*np.sin(2*np.pi*f*1.003*z)+.25*np.sin(2*np.pi*f*6.26*z)*np.exp(-z*2))*np.exp(-z*.33)*np.minimum(z*300,1)*.30;x[i:i+len(v)]+=v[:m-i]
        up=np.clip((q-3)/9,0,1)**1.6*np.clip((24-q)/7,0,1)
        for f,a in((55,.9),(82.5,.5),(110,.55),(165,.36),(220,.40),(275,.24),(330,.24),(440,.16),(550,.10),(660,.08)):
            for d in(-.0025,0,.0028): x+=np.sin(2*np.pi*f*(1+d)*q+r.random()*6+.4*np.sin(2*np.pi*.21*q+f))*a*.30*up
        for at,g in((5.,.8),(7.,.9),(12.,1.)): z=T(5.);i=int(at*SR);x[i:i+len(z)]+=(np.sin(2*np.pi*(34*z+16*(1-np.exp(-z*9))))*np.exp(-z*1.1)*1.5+band(len(z),40,500,r,.4)*np.exp(-z*1.8)*.6)[:m-i]*g
        y=x.copy()
        for d,g in((.37,.28),(.83,.22),(1.49,.16)): i=int(d*SR);y[i:]+=x[:-i]*g
        save(n,np.tanh(y*.8),.85)
    if n=='crowd': # a street full of voices, none of them saying anything
        b=np.zeros(L)
        for _ in range(34):
            f0=r.choice([96,112,128,176,205,228])*(.92+.16*r.random());g=.25+.75*r.random()**2;at=r.random()*12;stop=at+2.5+5*r.random()
            while at<stop:
                d=.11+.13*r.random();z=T(d);F1,F2=[(700,1150),(300,2100),(450,900),(520,1750),(320,800)][r.integers(5)];ph=2*np.pi*np.cumsum(f0*(1+.10*np.sin(at*2.1)+.05*r.normal())*(1-.15*z/d))/SR;v=sum(np.sin(k*ph)*(np.exp(-((k*f0-F1)/130)**2)+.45*np.exp(-((k*f0-F2)/190)**2)+.03)/k**.3 for k in range(1,16));put(b,v*np.sin(np.pi*z/d)**.7*g,at)
                if r.random()<.35: e=T(.05);put(b,band(e.size,2200,6000,r)*np.sin(np.pi*e/.05)*g*.35,at-.04)
                at+=d*(1.05+.5*r.random())+(.35 if r.random()<.12 else 0)
        k=np.hanning(23);k/=k.sum();b=np.convolve(np.r_[b[-11:],b,b[:11]],k,'valid')*.8+b*.2;e=b.copy()
        for d,g in((.043,.35),(.097,.25),(.17,.18)): e+=np.roll(b,int(d*SR))*g
        save(n,e+band(L,120,700,r,.4)*.12*np.abs(e).max(),.7)
    if n in('mumbleA','mumbleB','mumbleC'): # one person, near by, saying a few warm words that are not words
        b=np.zeros(int(1.5*SR));at=.03
        for w in range([5,6,4][ord(n[-1])-65]):
            d=.12+.11*r.random();z=T(d);F1,F2=[(700,1150),(300,2100),(450,900),(520,1750),(320,800)][r.integers(5)];f0=150*(1.1-.05*w+.10*r.random());ph=2*np.pi*np.cumsum(f0*(1-.12*z/d+.03*np.sin(2*np.pi*5*z)))/SR
            v=sum(np.sin(k*ph)*(np.exp(-((k*f0-F1)/140)**2)+.5*np.exp(-((k*f0-F2)/210)**2)+.05)/k**.35 for k in range(1,18))*np.sin(np.pi*z/d)**.6;i=int(at*SR);b[i:i+len(v)]+=v[:len(b)-i]
            if r.random()<.5: e=T(.04);i=max(i-900,0);b[i:i+e.size]+=band(e.size,2200,6000,r)*np.sin(np.pi*e/.04)*.16
            at+=d*.95+(.09 if r.random()<.25 else .015)
        k=np.hanning(13);k/=k.sum();save(n,np.convolve(b,k,'same')*np.clip((1.5-T(1.5))/.1,0,1),.6)
    if n=='snort': # the warden: one heavy breath through a wide nose, a bass note under it
        q=T(1.3);m=len(q);e=np.clip(q/.07,0,1)*np.exp(-q*3.4);save(n,band(m,120,1500,r,.5)*e+np.sin(2*np.pi*np.cumsum(74-22*q)/SR)*np.exp(-q*2.6)*np.clip(q/.05,0,1)*.7*(1+.5*np.sin(2*np.pi*27*q)),.75)
    if n=='flare': # the slag: a furnace door opening
        q=T(1.8);m=len(q);e=np.clip(q/.35,0,1)**2*np.exp(-np.maximum(q-.35,0)*2.6);x=band(m,45,900,r,.7)*e
        for k in range(40): i=int((.1+1.5*r.random())*SR);z=T(.02);x[i:i+len(z)]+=(r.normal(size=len(z))*np.exp(-z*420)*.5*r.random())[:len(x)-i]
        save(n,x,.75)
    if n=='stomp': q=T(.5);save(n,np.sin(2*np.pi*np.cumsum(62*np.exp(-q*9)+26)/SR)*np.exp(-q*11)+band(len(q),200,2400,r,.4)*np.exp(-q*30)*.35,.8)
    if n=='wind': save(n,band(L,90,700,r,.6)*(.55+.4*lfo(L,5,r))+.25*band(L,700,1500,r)*np.clip(lfo(L,4,r),0,1)**2)
    if n=='rain': save(n,band(L,900,9000,r,.3)*.5+band(L,250,900,r)*.25)
    if n=='water': save(n,band(L,200,1600,r,.5)*(.7+.25*lfo(L,9,r)))
    if n=='falls': save(n,band(L,70,3800,r,.55))
    if n=='forest':
        b=band(L,300,1400,r,.6)*.12
        for k in range(26):
            f0=2200+2600*r.random();at=r.random()*12
            for j in range(r.integers(2,6)): q=T(.05+.07*r.random());e=np.sin(np.pi*q/q[-1])**2;put(b,np.sin(2*np.pi*(f0*q+r.normal()*5000*q*q))*e*(.1+.25*r.random()),at+j*.13)
        save(n,b,.6)
    if n=='jungle':
        b=band(L,3600,5200,r)*.10*(1+.8*np.sin(2*np.pi*28*t))+band(L,200,900,r)*.08
        for k in range(18):
            f0=600+1900*r.random();q=T(.3+.3*r.random());e=np.sin(np.pi*q/q[-1]);put(b,np.sin(2*np.pi*f0*q+3*np.sin(2*np.pi*(6+9*r.random())*q))*e*.22,r.random()*12)
        save(n,b,.6)
    if n=='night':
        b=np.zeros(L)
        for f0,rt in((4200,2.),(4650,2.5),(3900,3.)): b+=np.sin(2*np.pi*f0*t)*np.clip(np.sin(2*np.pi*rt*t),0,1)**2*(.6+.4*np.sin(2*np.pi*32*t))*.2
        save(n,b,.4)
    if n=='city':
        b=band(L,50,300,r,.7)*.8+sum(np.sin(2*np.pi*f*t)*a for f,a in((60,.2),(120,.12),(180,.07),(240,.05)))*(1+.2*lfo(L,3,r))
        for k in range(5): q=T(2.4);e=np.sin(np.pi*q/2.4)**2;put(b,np.sin(2*np.pi*(170*q-14*q*q))*e*.2+r.normal(size=q.size)*e*.03,r.random()*12)
        save(n,b,.7)
    hz=lambda f: round(f*12)/12 # a whole number of turns in twelve seconds, so the loop closes
    if n=='fel': # something large breathing under the ground, and things that talk about you
        b=sum(np.sin(2*np.pi*hz(f)*t+2*np.sin(2*np.pi*t*k/12))*a for f,a,k in((41,.5,1),(43.6,.4,2),(61.5,.22,3),(87,.12,1)))*(.6+.3*lfo(L,3,r))+band(L,40,210,r,.4)*.5*(.5+.5*lfo(L,4,r))+band(L,1700,3900,r)*.10*np.clip(lfo(L,9,r),0,1)**2
        for k in range(4):
            q=T(1.6+1.2*r.random());e=np.sin(np.pi*q/q[-1])**2;f=58-14*q+3*np.sin(2*np.pi*17*q);ph=2*np.pi*np.cumsum(f)/SR;put(b,np.tanh(sum(np.sin(h*ph)/h**.8 for h in range(1,9)))*e*(.6+.4*np.sin(2*np.pi*23*q))*.22,k*3+r.random()*1.5)
        save(n,b,.6)
    if n=='fire': # a furnace a mile across
        b=band(L,45,420,r,.5)*(.7+.3*lfo(L,6,r))+band(L,500,2600,r)*.10*(.6+.4*lfo(L,8,r))
        for k in range(150): q=T(.008+.03*r.random());put(b,r.normal(size=q.size)*np.exp(-q*(120+300*r.random()))*(.05+.32*r.random()**3),r.random()*12)
        for k in range(16): q=T(.18+.2*r.random());f0=70+70*r.random();put(b,np.sin(2*np.pi*(f0*q+190*q*q))*np.abs(np.sin(np.pi*q/q[-1]))**1.5*.26,r.random()*12)
        save(n,b,.6)
    if n=='holy': # a held chord with nobody singing it
        b=band(L,2500,7000,r)*.03*(.6+.4*lfo(L,5,r))
        for m,a in((57,.30),(64,.26),(69,.22),(73,.13),(76,.12),(81,.05)):
            f=440*2**((m-69)/12)
            for d in(-.0035,.0,.003): b+=sum(np.sin(2*np.pi*hz(f*(1+d)*h)*t+r.random()*6+.9*np.sin(2*np.pi*(4+h%2)*t/12*5))/h**2.3 for h in range(1,5))*a*.33*(.75+.25*np.sin(2*np.pi*t*r.integers(1,4)/12+r.random()*6))
        for k in range(7): q=T(4.);f=440*2**((r.choice([81,85,88,93])-69)/12);put(b,(np.sin(2*np.pi*f*q)+.5*np.sin(2*np.pi*f*2.76*q)*np.exp(-q*3))*np.exp(-q*1.4)*np.minimum(q*60,1)*.09,r.random()*12)
        save(n,b,.5)
    if n=='music_deep': # under the ground: a very low organ breathing, water falling a long way off, and now and then three notes nobody plays
        hz_=lambda m:440*2**((m-69)/12);LL=SR*32;b=np.zeros(LL)
        for k,c in enumerate(((26,38,45,53),(26,38,46,53),(24,36,43,52),(26,38,45,50))):
            for m in c: q=T(10.5);e=np.minimum(q/3.2,1)*np.minimum((10.5-q)/3.2,1);put(b,sum(np.sin(2*np.pi*hz_(m)*(1+d)*h*q+r.random()*6)/h**1.9 for h in range(1,7) for d in(-.003,.003))*e*(.055 if m<40 else .030)*(1+.25*np.sin(2*np.pi*.23*q+m)),k*8)
        for i in range(26): # drops, and their echoes under the vault
            t0=r.random()*32;f=r.uniform(700,1900);q=T(.5);x=np.sin(2*np.pi*(f*q+f*.10*(1-np.exp(-q*30))))*np.exp(-q*16)*np.minimum(q*500,1)*r.uniform(.02,.06)
            for j in range(5): put(b,x*.52**j,t0+j*.31)
        for t0,ms in((5,(74,77,81)),(17.5,(76,72,69)),(27,(74,69,62))):
            for i,m in enumerate(ms):
                f=hz_(m);q=T(3.4);x=(np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*f*2.76*q)*np.exp(-q*6))*np.exp(-q*1.7)*np.minimum(q*60,1)*.045
                for j in range(4): put(b,x*.45**j,t0+i*.9+j*.42)
        save(n,np.tanh(b*1.2),.55);return
    if n in('music_fight','music_keeper'): # struck strings and drums; and a waltz for somebody who has been on his feet too long
        hz_=lambda m:440*2**((m-69)/12);LL=SR*32;b=np.zeros(LL)
        def low(q,f): return (np.sin(2*np.pi*f*q)+.6*np.sin(4*np.pi*f*q+.3)+.45*np.sin(6*np.pi*f*q)+.25*np.sin(8*np.pi*f*q+1)+.14*np.sin(10*np.pi*f*q))
        def drum(f,d,a,g=0.): q=T(1.2);return (np.sin(2*np.pi*(f*q+f*.32*(1-np.exp(-q*26))))*np.exp(-q*d)+g*r.normal(size=len(q))*np.exp(-q*48))*np.minimum(q*400,1)*a
        def horn(m,l,a): q=T(l);f=hz_(m);v=1+.004*np.sin(2*np.pi*5.2*q)*np.minimum(q/.6,1);return sum(np.sin(2*np.pi*f*h*np.cumsum(v)/SR)/h**1.35*np.minimum(q/(.05+.03*h),1) for h in range(1,8))*np.minimum((l-q)/.25,1)*a
        if n=='music_fight':
            C=[(38,50,53,57),(34,46,50,53),(36,48,52,55),(33,45,49,52),(38,50,53,57),(41,48,53,57),(34,46,50,58),(33,45,52,61)]
            for k,c in enumerate(C): # four seconds each, eight beats
                for s in range(16):
                    m=c[(0,0,1,0,2,0,1,3,0,0,1,0,3,2,1,0)[s]]+(12 if s in(4,7,12) else 0);q=T(.34);put(b,low(q,hz_(m))*np.exp(-q*9)*np.minimum(q*220,1)*(.17 if s%4==0 else .11),k*4+s*.25)
                for bt,f,a in((0,46,.55),(.75,58,.25),(1.5,46,.38),(2,46,.5),(2.75,58,.25),(3.25,52,.3),(3.5,52,.36)): put(b,drum(f,5.5,a,.10),k*4+bt)
                for s in range(8): put(b,r.normal(size=int(SR*.05))*np.exp(-T(.05)*90)*(.05 if s%2 else .025),k*4+s*.5+.25)
            for t0,m,l in((8,69,1.4),(9.5,70,.45),(10,69,.95),(11,65,.95),(12,67,1.9),(14,64,1.8),(16,69,1.4),(17.5,72,.45),(18,74,1.9),(20,72,.95),(21,69,.95),(22,65,1.9),(24,70,1.4),(25.5,69,.45),(26,67,.95),(27,65,.95),(28,64,2.4),(30.5,61,1.4)): put(b,horn(m-12,l,.085),t0);put(b,horn(m,l,.035),t0)
            for k in(3,7): put(b,sum(np.roll(drum(60+4*j,7,.12+.03*j,.1),0) for j in range(1)),k*4+3.0)
        else:
            C=[(38,53,57,62),(38,53,58,62),(36,52,55,60),(33,52,57,61),(38,53,57,62),(34,53,58,65),(31,50,55,58),(33,49,52,57)]
            for k,c in enumerate(C): # two bars of three to a chord, two thirds of a second to a beat
                for bar in range(2):
                    t0=k*4+bar*2
                    q=T(1.9);put(b,low(q,hz_(c[0]))*np.exp(-q*1.5)*np.minimum(q*60,1)*.15,t0);put(b,drum(38,3.2,.62,.06),t0)
                    for j in(1,2):
                        put(b,drum(74,9,.13,.05),t0+j*2/3)
                        for m in c[1:]: q=T(.6);put(b,low(q,hz_(m))*np.exp(-q*7)*np.minimum(q*120,1)*.035,t0+j*2/3)
                for m in c[1:]: q=T(4.6);e=np.minimum(q/1.4,1)*np.minimum((4.6-q)/1.2,1);put(b,sum(np.sin(2*np.pi*hz_(m)*(1+d)*h*q+r.random()*6)/h**1.7 for h in range(1,7) for d in(-.004,.004))*e*.028,k*4)
            mel=((0,74,2),(2,77,1),(3,76,2),(5,74,1),(6,72,2),(8,76,1),(9,73,3),(12,74,2),(14,77,1),(15,82,2),(17,81,1),(18,79,2),(20,77,1),(21,76,2),(23,73,1),(24,74,2),(26,69,1),(27,70,2),(29,74,1),(30,72,2),(32,67,1),(33,69,3),(36,62,2),(38,65,1),(39,70,2),(41,69,1),(42,67,2),(44,64,1),(45,69,3))
            for bt,m,l in mel: # a music box that has lost some of its teeth
                f=hz_(m+12);q=T(2.8);x=(np.sin(2*np.pi*f*q)+.4*np.sin(2*np.pi*f*2.76*q)*np.exp(-q*7)+.2*np.sin(2*np.pi*f*5.4*q)*np.exp(-q*14))*np.exp(-q*2.2)*np.minimum(q*200,1)*.10
                put(b,x,bt*2/3);put(b,x*.35,bt*2/3+.44);put(b,x*.14,bt*2/3+.88)
                if bt>=12: put(b,horn(m-12,l*2/3,.055),bt*2/3)
        save(n,np.tanh(b*1.1),.62);return
    if n.startswith('music'):
        LL=SR*32;b=np.zeros(LL);ch=dict(music_wild=[(50,57,62,66,69),(47,54,62,66,71),(43,55,62,67,69),(45,57,61,64,71)],music_city=[(41,53,60,63,67),(44,56,60,63,68),(39,51,58,65,67),(46,53,61,65,68)],music_fel=[(33,45,48,52,53),(32,44,47,51,56),(29,41,44,48,54),(31,43,46,50,51)],music_fire=[(38,50,53,57,60),(34,46,50,53,58),(36,48,51,55,62),(33,45,49,52,58)],music_castle=[(45,52,57,60,64),(41,53,57,60,67),(38,50,57,62,65),(40,52,56,59,64)])[n]
        for k,c in enumerate(ch):
            for m in c:
                q=T(11);e=np.minimum(q/3.5,1)*np.minimum((11-q)/3.5,1);f=440*2**((m-69)/12)
                for d in(-.004,0,.005): put(b,sum(np.sin(2*np.pi*f*(1+d)*h*q+r.random()*6)/h**1.9 for h in range(1,6 if n in('music_wild','music_castle') else 9))*e*.10,k*8)
            if n in('music_fel','music_fire'): # drums a long way down, and iron answering them
                for bt,a in(((0,.34),(1.5,.2),(4,.3),(5.5,.18),(6,.14)) if n=='music_fel' else ((0,.32),(2,.22),(3,.14),(4,.3),(6,.24),(7,.12),(7.5,.12))): q=T(1.4);put(b,np.sin(2*np.pi*(38*q+9*(1-np.exp(-q*22))))*np.exp(-q*4.2)*np.minimum(q*300,1)*a,k*8+bt)
                for bt in((3.,) if n=='music_fel' else (1.,5.)): q=T(2.6);put(b,sum(np.sin(2*np.pi*f*q)*np.exp(-q*d)*a for f,d,a in((311,2.4,.05),(743,3.4,.035),(1190,5.,.025),(1987,8.,.02))),k*8+bt)
            for j in range(4 if n=='music_fel' else 9):
                m=c[r.integers(1,len(c))]+12*r.integers(1,3);q=T(3.5);f=440*2**((m-69)/12);x=(np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*f*2.01*q)*np.exp(-q*4))*np.exp(-q*1.7)*np.minimum(q*80,1)*.11;a=k*8+r.integers(0,16)*.5
                for ec in range(4): put(b,x*.5**ec,a+ec*.375)
        save(n,b,.55)
    one=dict(chop=lambda q:np.sin(2*np.pi*(190*q-300*q*q))*np.exp(-q*28)+r.normal(size=q.size)*np.exp(-q*60)*.6,
     mine=lambda q:sum(np.sin(2*np.pi*f*q)*np.exp(-q*d)*a for f,d,a in((1870,16,.5),(2950,22,.4),(4420,30,.3),(640,30,.5)))+r.normal(size=q.size)*np.exp(-q*70)*.6,
     step=lambda q:r.normal(size=q.size).cumsum()*np.exp(-q*38)*.02+np.sin(2*np.pi*80*q)*np.exp(-q*40),
     splash=lambda q:band(q.size,500,5000,r)*np.exp(-q*6)*np.minimum(q*60,1),
     whoosh=lambda q:band(q.size,300,1800,r)*np.sin(np.pi*q/q[-1])**2,
     blink=lambda q:np.sin(2*np.pi*(300*q+1500*q*q))*np.sin(np.pi*q/q[-1])**2+.4*band(q.size,2000,8000,r)*np.exp(-q*8),
     thunder=lambda q:band(q.size,28,260,r,.5)*np.exp(-q*.9)*(1+.6*np.sin(q*9))+band(q.size,300,3000,r)*np.exp(-q*7)*.5,
     fall=lambda q:band(q.size,60,900,r,.4)*np.exp(-np.abs(q-1.1)*4)+(r.random(q.size)>.9985)*np.exp(-q)*2,
     pick=lambda q:sum(np.sin(2*np.pi*f*q)*np.exp(-q*7)*(q>d)*.3 for f,d in((880,0),(1108,.07),(1318,.14))),
     flap=lambda q:band(q.size,70,500,r,.3)*np.sin(np.pi*q/q[-1])**3,
     hoof=lambda q:np.sin(2*np.pi*(240*q-500*q*q))*np.exp(-q*55)+r.normal(size=q.size)*np.exp(-q*110)*.4,
     cast=lambda q:band(q.size,900,4000,r)*np.exp(-((q-.12)/.07)**2))
    one.update(swing=lambda q:band(q.size,500,3800,r)*np.exp(-((q-.15)/.07)**2)+band(q.size,140,600,r)*np.exp(-((q-.17)/.09)**2)*.6,
     draw=lambda q:band(q.size,3000,11000,r)*np.exp(-((q-.16)/.11)**2)*.6+sum(np.sin(2*np.pi*f*q)*np.exp(-q*d)*(q>.2)*a for f,d,a in((2310,5,.22),(3490,7,.16),(5230,9,.09))),
     clang=lambda q:sum(np.sin(2*np.pi*f*q+3*np.exp(-q*30))*np.exp(-q*d)*a for f,d,a in((412,9,.5),(1033,8,.42),(1690,11,.34),(2744,15,.22),(4110,22,.14)))+r.normal(size=q.size)*np.exp(-q*85)*.9+np.sin(2*np.pi*(95*q-60*q*q))*np.exp(-q*20),
     crumble=lambda q:sum(np.roll(r.normal(size=q.size)*np.exp(-q*(38+30*k%50))*(.9-.06*k),int(SR*.085*k*(1+.4*r.random())))*(q>.08*k) for k in range(11))*.5+band(q.size,60,420,r)*np.exp(-q*4)*.8,
     wake=lambda q:sum(np.sin(2*np.pi*np.cumsum(f*(1-.18*np.exp(-q*3)))/SR+1.6*np.sin(2*np.pi*f*.503*q))*a for f,a in((55,.5),(82.6,.35),(116.5,.3),(165,.14)))*np.minimum(q/.5,1)*np.exp(-np.maximum(q-.7,0)*2.)+band(q.size,900,4000,r)*np.exp(-((q-.6)/.25)**2)*.12,
     relit=lambda q:sum((q>k*.13)*np.sin(2*np.pi*440*2**((m-69)/12)*q)*np.exp(-np.maximum(q-k*.13,0)*1.25)*np.minimum(np.maximum(q-k*.13,0)*50,1)*.2 for k,m in enumerate((50,57,62,66,69,74,78)))+band(q.size,60,500,r)*np.exp(-((q-.15)/.16)**2)*.8+band(q.size,2500,9000,r)*np.minimum(q,1)*np.exp(-q*1.6)*.12)
    one['door']=lambda q:r.normal(size=q.size)*(np.exp(-q*160)+.8*np.exp(-np.maximum(q-.07,0)*190)*(q>.07))*.7+np.sin(2*np.pi*np.cumsum(150+60*np.sin(q*9)+30*np.sin(q*31))/SR*1.)**9*np.exp(-((q-.36)/.15)**2)*.22+(q>.66)*(np.sin(2*np.pi*(92*(q-.66)-50*(q-.66)**2))*np.exp(-np.maximum(q-.66,0)*24)+r.normal(size=q.size)*np.exp(-np.maximum(q-.66,0)*70)*.4)
    dur=dict(door=.95,swing=.4,draw=.8,clang=.7,crumble=1.5,wake=2.4,relit=4.,thunder=5,fall=2.4,splash=.8,whoosh=.5,blink=.45,pick=.8,flap=.5)
    if n in one: save(n,one[n](T(dur.get(n,.35))))
if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex: list(ex.map(job,sys.argv[1:] or 'wind rain water falls forest jungle night city fel fire holy music_wild music_city music_castle music_fel music_fire fork mend chop mine step splash whoosh blink thunder fall pick flap hoof cast growl swing draw clang crumble wake relit music_fight music_keeper music_deep snort flare stomp song crowd mumbleA mumbleB mumbleC'.split()))

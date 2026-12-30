"""Every sound is synthesised here; no samples."""
from common import *
import wave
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
    if n.startswith('music'):
        LL=SR*32;b=np.zeros(LL);ch=dict(music_wild=[(50,57,62,66,69),(47,54,62,66,71),(43,55,62,67,69),(45,57,61,64,71)],music_city=[(41,53,60,63,67),(44,56,60,63,68),(39,51,58,65,67),(46,53,61,65,68)],music_castle=[(45,52,57,60,64),(41,53,57,60,67),(38,50,57,62,65),(40,52,56,59,64)])[n]
        for k,c in enumerate(ch):
            for m in c:
                q=T(11);e=np.minimum(q/3.5,1)*np.minimum((11-q)/3.5,1);f=440*2**((m-69)/12)
                for d in(-.004,0,.005): put(b,sum(np.sin(2*np.pi*f*(1+d)*h*q+r.random()*6)/h**1.9 for h in range(1,6 if 'city' not in n else 9))*e*.10,k*8)
            for j in range(9):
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
    dur=dict(thunder=5,fall=2.4,splash=.8,whoosh=.5,blink=.45,pick=.8,flap=.5)
    if n in one: save(n,one[n](T(dur.get(n,.35))))
if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex: list(ex.map(job,'wind rain water falls forest jungle night city music_wild music_city music_castle chop mine step splash whoosh blink thunder fall pick flap hoof cast'.split()))

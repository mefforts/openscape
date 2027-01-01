"""Royal effigy, local +Z out of the wall, Y from the tip of the beard."""
from kit import np, hexc, norm
from numpy import sin,cos,pi
ST='castle'

def fade(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)

def bell(x,w):
    return np.exp(-(x/w)**2)

def union(a,b,r):
    return np.maximum(a,b)+np.maximum(r-abs(a-b),0)**2/(4*r)

def skin(b,P,layer,color,stain=None,wrap=False,flat=False):
    """Rectangular chart, columns crossed into rows give the outward normal."""
    i=np.arange(P.shape[0]*P.shape[1]).reshape(P.shape[:2])
    if wrap:i=np.c_[i,i[:,0]]
    a,d=i[:-1,:-1],i[1:,1:]
    F=np.stack((a,i[:-1,1:],d,a,d,i[1:,:-1]),-1).reshape(-1,3)
    V=P.reshape(-1,3)
    T=V[F]
    N=None
    if not flat:
        dx=np.roll(P,-1,1)-np.roll(P,1,1) if wrap else np.gradient(P,axis=1)
        N=norm(np.cross(dx,np.gradient(P,axis=0))).reshape(-1,3)[F]
    C=np.broadcast_to(hexc(color),P.shape).reshape(-1,3)[F]
    if stain is not None:
        avg=C.mean(1)
        C=C*(stain(T,avg.copy())/(avg+.000001))[:,None]
    b.tri(T,N,None,layer,C)

def visage(b,k=1.,seed=0,layer=ST,tint='c4ccac',res=1,wear=0.,stain=None,deep=1.15):
    rng=np.random.default_rng(seed)
    age,length,bridge,chip,cusp=rng.uniform(-1,1,5)
    hi=res>=2
    nx,ny=(90,94) if hi else (40,38)
    f=fade
    g=bell
    # More latitude samples at the lip parting, nostrils, lids and glabella.
    rows=np.interp(np.linspace(0,1,ny+1),[0,.16,.27,.34,.48,.57,.73,.84,1],
                   [0,.76,.98,1.14,1.44,1.72,2.04,2.29,3.02])
    u,y=np.meshgrid(np.linspace(-1,1,nx+1),rows)
    a=abs(u)
    x=u*(.86+.16*f(.06,.74,y)+.07*f(1.3,2,y)+.10*a**4)
    X=abs(x)
    y=y+( .09+.06*length)*a**2*f(2.65,1,y)+.04*(1+sin(x*23+seed))*f(.38,0,y)
    # Frontal and temporal planes, turn of the jaw.
    z=.93+.025*g(y-1.13,.34)-.036*g(y-1.87,.4)-.093*g(y,.25)
    z-=.28*X**2+.23*X**6+.16*X**2*f(1.58,.8,y)
    def spot(cx,cy,rx,ry):
        return g(X-cx,rx)*g(y-cy,ry)
    z+=.085*spot(.69,1.68,.26,.21)-.091*spot(.72,1.23,.19,.28)
    z+=.08*spot(.78,.75,.18,.24)
    # Orbital rim, palpebral fold, lower lid and tear trough.
    t=(X-.435)/.266
    lid=y-(1.878+.046*t*t-.014*t)
    eye=f(1.14,.65,abs(t))
    z-=.155*spot(.449,1.947,.334,.177)
    z+=eye*(.10*g(lid-.053,.086)-.049*g(lid,.018)+.036*g(lid+.06,.042)-.033*g(lid-.145+.035*t*t,.025))
    z-=(.035+.009*age)*eye*g(lid+.108,.023)
    brow=y-2.121-.058*g(X-.48,.29)+.12*f(.63,.98,X)
    z+=.115*g(brow,.135)*f(.98,.55,X)*f(.01,.20,X)+.071*spot(.0,2.13,.16,.21)
    z-=.032*g(X-.072-.16*(y-2.11),.028)*g(y-2.22,.14)
    for level in (2.365,2.466,2.58):
        z-=(.011+.004*age)*g(y-level+.044*X+.009*sin(11*x),.018)*g(X,.64)
    z-=.022*g(y-1.91+.21*(X-.7),.015)*g(X-.74,.104)
    # Bridge cut with two sloping planes, a narrow keystone and turned-under tip.
    h=f(2.16,1.38,y)
    w=.070+.034*h+.006*g(y-1.395,.059)
    nose=.975+(.205+.012*bridge)*np.clip((2.135-y)/.75,0,1)+.030*g(y-1.86,.13)-.118*(np.sqrt(1+(X/w)**2)-1)*2.2
    nose-=.023*g(y-1.99,.098)+.27*f(1.47,1.285,y)**1.5-.028*g(y-1.437,.063)+.42*f(2.09,2.28,y)
    z=union(z,nose,.056)
    z+=.209*spot(.173,1.406,.069,.084)-.11*spot(.135,1.341,.051,.023)
    z-=.035*g(X-.246-.54*(1.36-y),.035)*g(y-1.17,.235)
    # Mouth framed by the swept moustache.
    lip=y-.98+.052*(X/.39)**2+.009*g(X,.06)
    M=f(.409,.24,X)
    z+=.091*spot(0,1.11,.38,.25)+M*(.061*g(lip-.045,.044)+.075*g(lip+.064,.052)-(.052+.043*wear)*g(lip,.016+.012*wear))
    z-=.046*spot(0,.841,.254,.043)
    z+=.116*spot(.0,.636,.36,.179)
    fall=y-1.26+.72*X**1.35
    moust=f(.63,.35,X)*g(fall,.108)*f(0,.07,X)
    z+=.108*moust*(1+.20*cos(42*fall))
    beard=f(1.01+.62*X,.75+.71*X,y)*f(.33,.51,X)+f(.824,.665,y)*f(.5,.32,X)
    wave=(x*(1.0+.13*y)+.029*sin(10*y+5*x)+.043*sin(3*y+3*x))*30
    locks=.5+.5*cos(wave)
    z+=beard*(.097+.112*X-.086*locks**1.6+.014*sin(wave*2+.3)+.04*sin(14*x-y*4))
    # Hair flowing behind the ears
    hair=f(.857+.085*g(y-1.63,.57),1.027,a)
    z+=.042*beard*sin(27*x+1.9*y+cos(y*6+x*3))*f(.44,.75,X)
    z=union(z,hair*(.38+.16*f(1.4,2.7,y)+.059*sin(52*u+2*sin(6*y+2*x)))-.03,.05)
    z-=.11*f(.98,1,a)+.146*f(.20,.0,y)
    # Bedding joints and a split running into the right cheek.
    fault=x-(.65+.065*chip+.09*sin(y*5)+.024*sin(y*21)+.012*sin(y*51))
    wound=f(-.04,.024,fault)*f(1.07,1.35,y)*f(1.89,1.79,y)
    seam=g(sin((y+.008*sin(5*x+y))*pi/.49+.82),.131)
    z-=.012*seam+wear*(.072*g(fault,.022)*f(.8,1.2,y)+wound*(.185+.045*sin(24*y))+.056*spot(.06,1.40,.074,.04))
    z+=rng.normal(size=z.shape)*(.002+.003*wear)
    C=hexc(tint)*(1-.043*(.5+.5*sin(34*x+sin(y*3)))*g(y-1.64,.8)-.32*beard-.38*moust-.28*hair-.14*seam-.43*eye*g(lid,.026)-.66*M*g(lip,.024)-wear*(.43*g(fault,.031)+.29*wound))[...,None]
    P=k*np.stack((x,y,z*deep),-1)
    if hasattr(stain,'fit_surface'):
        stain.fit_surface(P)
    skin(b,P,layer,C,stain)
    # Return the carving to its bed. One continuous bevel around the perimeter.
    border=np.concatenate((P[0,:-1],P[:-1,-1],P[-1,:0:-1],P[:0:-1,0]))
    back=border.copy()
    back[:,2]=-.239*k
    skin(b,np.stack((back,border)),layer,hexc(tint)*.65,wrap=True,flat=True)
    center=np.array([0,1.55,-.239])*k
    b.tri([[center,v,u] for u,v in zip(back,np.roll(back,-1,0))],None,None,layer,tint)
    for s in (-1,1):
        stations=[(.12,1.03,.20,.17,.28),(.6,1.17,.19,.24,.37),(1.24,1.18,.16,.29,.37),(2.26,1.16,.18,.205,.38),(2.85,1.19,.18,.14,.3)]
        if hi:
            A,Y=np.meshgrid(np.arange(20)*pi/10,np.linspace(.126,2.74,22))
            R=1+.136*sin(6*A+2*Y+sin(6*Y))+.069*cos(11*A+Y*4)
            V=np.stack((s*(1.10+.05*sin(3.1*Y+.6)+.03*f(1.2,.5,Y)+.25*R*sin(A*s)),Y+.12*cos(A*3)*f(.43,.13,Y),.30+(.40+.05*f(2.2,1.2,Y))*R*cos(A)+.05*sin(3.7*Y+1.)),-1)
            V[0,:,0]=s*1.05+(V[0,:,0]-s*1.10)*.55
            V[0,:,2]=.15+(V[0,:,2]-.2)*.65
            skin(b,k*V,layer,hexc(tint)*(.57*R**1.7)[...,None],wrap=True)
            for row in (V[0,::-1],V[-1]):
                b.tri(k*np.array([[row.mean(0),u,v] for u,v in zip(row,np.roll(row,-1,0))]),None,None,layer,hexc(tint)*.55)
        else:
            b.loft([(k*np.array([s*xx,yy,zz]),k*r,k*d) for yy,xx,zz,r,d in stations],layer,hexc(tint)*.67,6,sq=.85)
    # Chased diadem with integral raised palmettes and broken tips.
    n=120 if hi else 42
    A=np.linspace(-pi/2,pi/2,n+1)
    count=8 if cusp<0 else 10
    lobes=A*count/pi
    nearest=lobes.round()
    q=abs(lobes-nearest)*2
    lost=(nearest==(2 if chip>0 else -2))|(nearest==-3)
    height=(.446+.122*cos(nearest*pi)+.023*cos(nearest*2))*(1-q**1.42)**2+.018*(1-q)
    height=np.where(lost,np.minimum(height,.09+.04*sin(A*52)),height)
    band=[]
    for yy,r in [(2.665,1),(2.69,1.08),(2.755,1.085),(2.78,1.04),(2.842+.046*sin(34*A),1.07),(2.91,1.04),(2.93,1.08),(2.979,1.075),(2.99+height,1.076+.114*(1-q)**4),(2.99+height,.90),(2.88,.87),(2.665,.87),(2.665,1)]:
        band.append(np.stack((1.275*r*sin(A),yy+A*0,-.059+deep*r*cos(A)),-1))
    band=np.array(band)*k
    metal=hexc('927957')
    skin(b,band[:8],'brushed',metal,flat=True)
    skin(b,band[7:],'brushed',metal*.84,flat=True)
    for j in [0,-1]:
        edge=band[:,j] if j==0 else band[::-1,j]
        center=edge.mean(0)
        b.tri([[center,v,u] for u,v in zip(edge,edge[1:])],None,None,'brushed',metal*.68)



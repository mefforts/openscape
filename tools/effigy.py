"""The stone kings, carved whole: a gown with folds in it, a cloak, a mantle and chain, hands on a sword, and the royal face of visage.py, or a hood, or a helm.
effigy(b, head, seed, res): 30 high, feet at 0, looking along +z. Used by tombkit.py and outworks.py."""
from visage import *
TAU=2*pi
def ridge(x,p=.62): return abs(sin(x))**p # round on top, sharp in the valleys, as cloth falls
def smooth(y,K): # a soft line through [y, value] pairs
    K=np.array(K,float);t=np.interp(y,K[:,0],K[:,1]);h=.5;return (t+np.interp(y-h,K[:,0],K[:,1])+np.interp(y+h,K[:,0],K[:,1]))/3
def lame(a,rx,rz,e): # a rounded box of a circle
    s,c=sin(a),cos(a);r=(abs(s)**e+abs(c)**e)**(-1/e);return rx*r*s,rz*r*c
def tube(b,pts,rad,layer,col,n=14,fold=0.,k=6,sag=0.,cap=True,seed=0.,flat=1.): # along a line: pts [m,3], rad [m]
    P=np.array(pts,float);m=len(P);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;up=np.array([0,0,1.]) if abs(T[:,2]).max()<.9 else np.array([0,1.,0])
    U=np.cross(up,T);U/=np.linalg.norm(U,axis=1)[:,None]+1e-9;V=np.cross(T,U);a=np.arange(n)*TAU/n;R=np.array(rad,float)[:,None]*(1+fold*(ridge(a*k/2+seed+np.linspace(0,1.4,m)[:,None])-.6))
    Q=P[:,None]+R[...,None]*(cos(a)[None,:,None]*U[:,None]+flat*sin(a)[None,:,None]*V[:,None]);Q[...,1]-=sag*np.linspace(0,1,m)[:,None]**2*np.maximum(-(Q[...,1]-P[:,None,1]),0)
    C=hexc(col)*(.74+.34*np.clip((R/np.array(rad)[:,None]-1+fold*.6)/(fold+1e-6),0,1))[...,None] if fold else col
    skin(b,Q,layer,C,wrap=True)
    if cap:
        for row in(Q[0][::-1],Q[-1]): c=row.mean(0);b.tri(np.array([[c,u,v] for u,v in zip(row,np.roll(row,-1,0))]),None,None,layer,hexc(col)*.8)
def block(b,c,r,layer,col,n=10,m=7,e=3.,turn=0.): # a pebble with shoulders to it
    v=np.linspace(-pi/2,pi/2,m)[:,None];a=np.arange(n)*TAU/n;p=2/e;S=lambda x:np.sign(x)*abs(x)**p;P=np.stack(np.broadcast_arrays(r[0]*S(cos(v))*S(sin(a)),r[1]*S(sin(v)),r[2]*S(cos(v))*S(cos(a))),-1)
    ct,st=cos(turn),sin(turn);P=np.stack((P[...,0]*ct+P[...,2]*st,P[...,1],-P[...,0]*st+P[...,2]*ct),-1);skin(b,P+np.array(c),layer,col,wrap=True)
def effigy(b,head='crown',seed=0,res=1,layer='lightrock',tint='b4aa98',metal='8f7a55',steel='6e747c',giant=False):
    rng=np.random.default_rng(seed*7+3);ph=rng.uniform(0,6,8);hi=res>=2;lo=res<1;na,ny=(128,50) if hi else (26,9) if lo else (54,18);T=hexc(tint);f=fade
    # the gown
    y=np.linspace(0,1,ny+1)[:,None]**1.0*23.6;a=np.arange(na)*TAU/na;rx=smooth(y,[[0,5.0],[1.2,4.7],[8,3.75],[14,3.3],[18,3.9],[21,4.5],[22.6,3.7],[23.6,1.6]]);rz=smooth(y,[[0,4.3],[1.2,4.0],[8,3.0],[14,2.5],[18,2.9],[21,2.8],[22.6,2.3],[23.6,1.4]])
    x,z=lame(a,rx,rz,2.5);deep=f(20,1.5,y)*.20+.012;w=8*a+ph[0]+.55*sin(y*.21+2*a)+.2*sin(3*a+ph[1]);r=ridge(w)+.35*ridge(2*w+y*.12,.8)*f(12,3,y);q=1+deep*(r-.72);front=abs((a+pi)%TAU-pi)
    panel=f(.335,.30,front)*f(13.8,13.2,y);q=q*(1-panel)+panel*(1.075+.012*ridge(y*1.1+1.1,.4)*f(.20,.17,front)+.022*f(.255,.275,front));belt=bell(y-14.1,.55);q+=belt*.06
    C=T*(.40+.62*np.clip(r/1.1,0,1)**.8*(1-panel)+.58*panel+.0*y)[...,None]*(1-.10*belt)[...,None];P=np.stack(np.broadcast_arrays(x*q,y+.12*sin(w)*f(1.5,0,y),z*q),-1);skin(b,P,layer,C,wrap=True)
    # the cloak, thrown back from the shoulders: outside, and round its edge, and inside
    m=na//2+6;yc=np.linspace(0,1,ny+1)[:,None]*22.4+.05;s=np.linspace(0,1,m);open_=smooth(yc,[[0,.86],[10,.80],[17,.96],[22.4,1.12]]);A=open_+(TAU-2*open_)*s
    rx=smooth(yc,[[0,6.9],[1,6.5],[9,5.3],[16,5.1],[20,5.35],[22.4,3.9]]);rz=smooth(yc,[[0,6.1],[1,5.7],[9,4.1],[16,3.4],[20,3.3],[22.4,2.5]]);w=7*A+ph[2]+.7*sin(yc*.17+1.5*A+ph[3]);r=ridge(w,.55);hem=f(.055,.0,s)+f(.945,1,s);d=.22*f(21.5,2,yc)+.012
    q=1+d*(r-.7)*(1-.6*hem)+.05*hem;x,z=lame(A,rx,rz,2.35);O=np.stack(np.broadcast_arrays(x*q,yc+.35*cos(A*2)*f(3,0,yc),z*q),-1);I=np.stack(np.broadcast_arrays(x*(q*.93-.02),yc,z*(q*.93-.02)),-1);C=np.broadcast_to(T*.93,O.shape)*(.34+.66*r+.2*hem)[...,None]
    skin(b,np.concatenate((O,I[:,::-1]),1),layer,np.concatenate((C,np.broadcast_to(T*.42,I.shape)),1),wrap=True)
    # the mantle on his shoulders, in three rows that lie over each other, and the collar
    for k,(y0,y1,g0,g1) in enumerate(((18.9,21.6,1.,.93),(20.3,22.7,.97,.80),(21.6,23.9,.86,.42))):
        h=np.linspace(0,1,5 if not lo else 3)[:,None];v=13;sc=ridge(a*v/2+k*pi/2,.5);yy=y0+(y1-y0)*h-.55*sc*(1-h)**2;g=g0+(g1-g0)*h**1.6;x,z=lame(a,6.15*g,4.05*g,2.3);q=1+.03*sc*(1-h)
        skin(b,np.stack(np.broadcast_arrays(x*q,yy+.0*x,z*q+.1),-1),layer,(T*(1.02-.06*k))*(.58+.42*sc*(1-.35*h)+.16*h)[...,None],wrap=True)
    if not lo:
        t=np.linspace(-1,1,19 if hi else 13);cx=3.6*t;cz=3.15+1.05*(1-t*t);cy=22.1-3.1*(1-t*t)-.0*t
        for i in range(len(t)): block(b,(cx[i],cy[i],cz[i]+.15),(.34,.34,.24),'brushed',hexc(metal)*(1.05 if i%2 else .8),6,4,2.6)
        block(b,(0,18.35,4.35),(.95,1.05,.3),'brushed',metal,10,5,2.4);block(b,(0,18.35,4.62),(.5,.58,.22),'brushed',hexc(metal)*.6,8,4,2.)
    # plates over the shoulders
    for u in(-1,1):
        for k in range(1 if lo else 3):
            n=10 if not hi else 16;v=np.linspace(.0,pi/2,4 if lo else 6)[:,None];aa=np.arange(n)*TAU/n;R=2.15-.13*k;P=np.stack(np.broadcast_arrays(u*(5.0+.55*k)+R*cos(v)*sin(aa)*.92,21.0-.98*k+1.55*sin(v)+.28*cos(aa*2)*cos(v),.25+R*1.06*cos(v)*cos(aa)),-1);skin(b,P,layer,T*(.98-.07*k)*(.72+.3*sin(v)**.5)[...,None],wrap=True)
            if not lo:tube(b,np.stack((u*(5.0+.55*k)+R*.94*sin(np.r_[aa,0]),21.0-.98*k+.28*cos(np.r_[aa,0]*2),.25+R*1.09*cos(np.r_[aa,0])),-1),[.13]*(n+1),'brushed',metal,5,cap=False)
        # the arm: a wide sleeve, and a mailed wrist coming out of it
        t=np.linspace(0,1,7 if lo else 15);A0,B0,E0,D0=[np.array(v,float) for v in((u*5.5,20.9,.4),(u*7.2,14.4,-.2),(u*6.3,14.0,3.6),(u*2.1,15.2,5.15))];L=(1-t)[:,None]**3*A0+3*((1-t)**2*t)[:,None]*B0+3*((1-t)*t**2)[:,None]*E0+(t**3)[:,None]*D0
        tube(b,L,1.45+.25*sin(t*pi)+.75*t**3,layer,T*.97 if False else tint,10 if lo else 18 if not hi else 28,.20,7,1.0,True,ph[4]+u)
        if lo: block(b,(u*.75,15.5,5.6),(.95,.8,1.),layer,T,6,4);continue
        tube(b,[D0*(1-e)+np.array((u*.95,15.45,5.65))*e for e in(-.3,.3,.8,1.)],[.78,.74,.70,.8],'brushed',hexc(steel)*1.1 if False else steel,10)
        yh=15.55+(.0 if u>0 else .55);block(b,(u*.62,yh+.28,5.72),(.98,.46,.92),layer,T*1.02,12,7,2.8,u*.25)
        for j in range(4): # fingers over the pommel
            fx=u*(.98-.46*j);tube(b,[(fx,yh+.45,6.25),(fx-u*.03,yh+.40,6.78),(fx-u*.08,yh-.12,7.0),(fx-u*.1,yh-.68,6.78)],[.25,.26,.24,.19],layer,T*(.96+.03*(j%2)) if False else tint,7)
        tube(b,[(u*1.15,yh+.35,5.2),(u*.45,yh+.62,5.0),(u*-.2,yh+.52,5.25)],[.27,.27,.2],layer,tint,7)
    # the sword, point down between his feet
    Z=6.05;h=np.array([.1,1.6,3.,9.,13.]);wd=np.array([.06,.62,.74,.84,.90])
    V=np.stack([np.stack((s*wd,h,np.full(5,Z)+t*np.array([.04,.13,.16,.18,.19])),-1) for s,t in((-1,0),(-.34,1),(-.14,.55),(.14,.55),(.34,1),(1,0),(.34,-1),(-.34,-1))],1);skin(b,V,'brushed',steel,wrap=True,flat=True)
    tube(b,[(-2.7,12.75,Z),(-2.3,13.0,Z),(-.8,13.05,Z),(0,13.1,Z),(.8,13.05,Z),(2.3,13.0,Z),(2.7,12.75,Z)],[.42,.30,.34,.5,.34,.30,.42],'brushed',metal,8);tube(b,[(0,13,Z),(0,15.3,Z)],[.34,.30],layer,'5a4a3c',8,cap=False);block(b,(0,15.35,Z),(.62,.6,.6),'brushed',metal,10,6,2.4)
    for u in(-1,1): block(b,(u*1.95,.42,4.55),(.95,.62,1.7),layer,T*.9,10,6,2.6,u*.22)
    headpiece(b,head,seed,res,layer,tint,metal,steel,ph)
def headpiece(b,head,seed=0,res=1,layer='lightrock',tint='b4aa98',metal='8f7a55',steel='6e747c',ph=(0,)*8):
    T=hexc(tint);f=fade;hi=res>=2;lo=res<1
    if head=='none': b.tri(np.array([[[0,24.3,.3],[1.5*sin(u),23.9+.3*sin(5*u),.3+1.4*cos(u)],[1.5*sin(u+.786),23.9+.3*sin(5*u+3.93),.3+1.4*cos(u+.786)]] for u in np.arange(8)*.7854]),None,None,layer,T*.8)
    elif head=='crown' and lo:
        block(b,(0,26.5,.55),(1.75,2.6,1.7),layer,T*.9,8,6,2.4);block(b,(0,24.4,1.75),(1.1,1.9,.7),layer,T*.62,6,4,2.);block(b,(0,26.6,2.25),(.28,.8,.35),layer,T,4,3,2.)
        for u in(-1,1): block(b,(u*.75,27.,2.05),(.42,.2,.2),layer,T*.3,4,3,2.)
        aa=np.arange(10)*TAU/10;P=np.stack([np.stack((2.05*e*sin(aa),27.9+yy*np.ones(10)+(.5*cos(aa*5)+.5)*(1. if yy>1 else 0),.55+2.05*e*cos(aa)),-1) for yy,e in((0,1.),(1.2,1.1),(1.1,.9),(.3,.85))]);skin(b,P,'brushed',metal,wrap=True,flat=True)
    elif head=='crown':
        with b.at((0,23.15,.55),(7,0,0)):
            visage(b,1.72,seed,layer,tint,2 if hi else 1,0.,None,1.15)
            v=np.linspace(0,1,10 if not lo else 5)[:,None];aa=np.linspace(pi/2,3*pi/2,(40 if hi else 20) if not lo else 9);g=smooth(v*5.3,[[0,1.15],[1.5,1.25],[3.8,1.2],[4.9,1.12],[5.3,1.05]]);lk=ridge(aa*9+2*v,.7)
            skin(b,np.stack(np.broadcast_arrays(1.72*1.22*g*sin(aa)*(1+.05*lk),v*5.2,1.72*(.05+1.12*g*cos(aa)*(1+.05*lk))),-1),layer,T*(.5+.3*lk)[...,None])
            hh=.35+.55*ridge(aa*5,2.);P=np.stack([np.stack((1.72*1.34*e*sin(aa),yy+np.zeros(len(aa)),1.72*(-.03+1.2*e*cos(aa))),-1) for yy,e in((4.55,1.),(5.15,1.03),(5.2+hh*1.3,1.08),(5.2+hh*1.3,.98),(5.0,.95))]);skin(b,P,'brushed',hexc(metal)*.9,flat=True)
            block(b,(0,4.9,-.1),(1.95,.7,1.95),layer,T*.55,16,6,2.)
    elif head=='hood': # no face, only the dark and a beard
        n=40 if hi else 24 if not lo else 12;v=np.linspace(0,1,14 if not lo else 6)[:,None];aa=np.linspace(.62,TAU-.62,n);e=f(.45,1,v);op=.62-.34*e;aa=op+(TAU-2*op)*np.linspace(0,1,n);g=smooth(v*10,[[0,1.35],[2,1.05],[6,1.0],[8.6,.78],[10,.12]]);yy=22.9+6.9*v;lk=ridge(aa*4+v*1.6+ph[5],.6);lean=.55+1.5*v**2
        O=np.stack(np.broadcast_arrays(2.65*g*sin(aa)*(1+.05*lk),yy,lean+2.75*g*cos(aa)*(1+.05*lk)),-1);I=np.stack(np.broadcast_arrays(2.3*g*sin(aa),yy-.1,lean-.15+2.35*g*cos(aa)),-1);skin(b,np.concatenate((O,I[:,::-1]),1),layer,np.concatenate((np.broadcast_to(T,O.shape)*(.6+.4*lk)[...,None],np.broadcast_to(T*.16,I.shape)),1),wrap=True)
        block(b,(0,26.3,.9),(1.75,2.3,1.5),'glassdark','0c0d10',12,7,2.2)
        h=np.linspace(0,1,12)[:,None];c=np.linspace(-1,1,26 if hi else 15);P=np.stack(np.broadcast_arrays(c*(1.45-1.1*h**1.5),25.4-5.2*h+.3*c*c,2.45+.95*(1-c*c)*(1-.45*h)+.25*sin(h*3)+.16*ridge(c*7+h*2.5)),-1)[::-1];skin(b,P,layer,(T*(.66+.36*ridge(c*7+h*2.5)))[::-1] if False else tint)
    else: # a great helm with a crown on it
        n=32 if hi else 20 if not lo else 10;aa=np.arange(n)*TAU/n;H=np.array([[22.9,1.95],[23.4,1.9],[25.2,1.98],[26.7,2.05],[28.,1.8],[28.9,1.1],[29.3,.1]]);beak=1+.17*bell((aa+pi)%TAU-pi,.28);P=np.stack([np.stack((r*.98*sin(aa),np.full(n,yy),.6+r*1.12*cos(aa)*beak),-1) for yy,r in H]);skin(b,P,'brushed',steel,wrap=True,flat=True)
        for u in(-1,1): tube(b,[(u*.25,26.2,3.18),(u*.95,26.35,2.85),(u*1.65,26.3,2.2)],[.16,.2,.12],'glassdark','08090b',5)
        tube(b,[(0,23.1,3.05),(0,25.,3.2),(0,27.2,3.2),(0,28.9,1.9),(0,29.5,.6),(0,28.8,-1.2)],[.16,.2,.2,.24,.3,.2],'brushed',metal,6)
        hh=.3+1.35*ridge(aa*4,2.2);P=np.stack([np.stack((2.14*e*sin(aa),np.full(n,1.)*yy,.6+2.4*e*cos(aa)),-1) for yy,e in((27.,.98),(27.5,1.03),(27.55+hh,1.12),(27.55+hh,1.0),(27.2,.93))]);skin(b,P,'brushed',metal,wrap=True,flat=True)

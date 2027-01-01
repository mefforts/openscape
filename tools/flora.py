"""Regional flora. Blender -b --factory-startup --python-exit-code 1 --python flora.py
Optional arguments after -- are country names, 'review' or 'plates'.
"""
import os, sys, math, random
from math import cos, sin, pi, tau
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from kit import B, crude, hexc, norm, np

def v(x=0,y=0,z=0):
    return np.array((x,y,z),float)

Y=v(0,1)
X=v(1)
def rad(a,r=1,y=0):
    return v(cos(a)*r,y,sin(a)*r)

def mix(a,b,t):
    return hexc(a)*(1-t)+hexc(b)*t

def ramp(p,t):
    if isinstance(p,(str,np.ndarray)): return hexc(p)
    x=np.clip(t,0,1)*(len(p)-1)
    j=min(int(x),len(p)-2)
    return mix(p[j],p[j+1],x-j)

# what the painted colour is divided by, so that a textured layer still comes out in that colour
MEAN={'forest':(0.068,0.045,0.023),'junglebark':(.152,.132,.089),'bark':(.095,.073,.05),'palebark':(.60,.60,.60),'cliff':(.188,.175,.156),'mossrock':(.147,.145,.107)}
def surfaces(b,V,F,C,e=0,mat='paint',soft=0):
    if mat=='wood': # trunks, boughs and roots: rough bark when dark, pale fibre when light
        C=np.array(C);mat='palebark' if np.median(C.mean(1))>.13 else 'junglebark'
        if not b.lod: soft=max(soft,.85)
    if mat in MEAN: C=np.clip(np.array(C)/np.array(MEAN[mat])*(1. if mat=='palebark' else .92),0,1)
    f=np.array(F)
    V=np.array(V)
    P=V[f]
    N=None
    if soft:
        fn=norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))
        nn=np.zeros_like(V)
        for j in range(3): np.add.at(nn,f[:,j],fn)
        N=norm(soft*norm(nn)[f]+(1-soft)*fn[:,None,:])
    b.tri(P,N,None,mat,np.array(C)[f],emit=e)

def sweep(b,P,R,c,n=6,e=0,mat='paint',soft=.18,phase=0,axis=None,
          bands=None,ribs=0,jitter=0,cap=False,twist=0,plane=False):
    """Transport elliptical sections along a limb. Zero radius denotes a single apex."""
    P=np.asarray(P,float)
    if mat=='wood' and not plane and len(P)>2 and not b.lod: # no elbow is a corner: a smooth line through the stations, and ridges in the bark of whatever is thick
        m=len(P);k=2 if m>7 else 3;T=np.linspace(0,m-1,(m-1)*k+1);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);i=np.minimum(T.astype(int),m-2);t=(T-i)[:,None];a_,b_,c_,d_=Q[i],Q[i+1],Q[i+2],Q[i+3]
        P=.5*(2*b_+(c_-a_)*t+(2*a_-5*b_+4*c_-d_)*t*t+(3*b_-a_-3*c_+d_)*t**3)
        E=np.array([(r,r) if np.isscalar(r) else r for r in R],float);R=[tuple(E[j]*(1-s)+E[min(j+1,m-1)]*s) for j,s in zip(i,T-i)];R=[0 if max(r)<1e-6 else r for r in R];twist/=k;jitter*=.7
        if bands is not None: bands=[bands[int(round(q))] for q in T]
        if n>=6: n+=2
    V=[]; C=[]; F=[]; rings=[]
    x=axis
    for i,(p,r) in enumerate(zip(P,R)):
        t=i/(len(P)-1)
        col=hexc(bands[i]) if bands is not None else ramp(c,t)
        rx,rz=(r,r) if np.isscalar(r) else r
        if rx==0:
            rings.append([len(V)]*n)
            V.append(p); C.append(col)
            continue
        d=Y if plane else norm(P[min(i+1,len(P)-1)]-P[max(0,i-1)])
        if x is None or abs(x@d)>.97:
            x=X if abs(d[0])<.9 else v(0,0,1)
        x=norm(x-d*(x@d)); z=np.cross(x,d)
        rings.append(list(range(len(V),len(V)+n)))
        for j in range(n):
            a=tau*j/n+phase+twist*i
            k=(1-ribs*(j%2))*(1+jitter*sin(j*47.3+i*5.9))
            V.append(p+k*(rx*cos(a)*x+rz*sin(a)*z))
            C.append(col*(1-ribs*1.45*(j%2))*(.95+.05*cos(j*27)))
    sub=1
    if mat=='wood' and not b.lod and n>=6: # looked at from arm's length: between the ridges as they stand, a curve instead of a flat
        big=max(r if np.isscalar(r) else max(r) for r in R);sub=2 if big>.34 else 1
    if sub>1:
        V=np.array(V);C=np.array(C);W=[];D=[];new=[];B_=np.arange(n)
        for l in rings:
            if l[0]==l[1]: new.append([len(W)]*(n*sub));W.append(V[l[0]]);D.append(C[l[0]]);continue
            q=V[l];k=C[l];new.append(list(range(len(W),len(W)+n*sub)))
            for j in range(n):
                a0,a1,a2,a3=q[j-1],q[j],q[(j+1)%n],q[(j+2)%n]
                for h in range(sub): t=h/sub;W.append(.5*(2*a1+(a2-a0)*t+(2*a0-5*a1+4*a2-a3)*t*t+(3*a1-a0-3*a2+a3)*t**3));D.append(k[j]*(1-t)+k[(j+1)%n]*t)
        V,C,rings=W,D,new;n*=sub
    for l,h in zip(rings,rings[1:]):
        for j in range(n):
            a,d=l[j-1],l[j]; q,w=h[j-1],h[j]
            if a!=d: F.append((a,q,d))
            if q!=w: F.append((d,q,w))
    if cap:
        for l in [rings[0],rings[-1][::-1]]:
            if l[0]!=l[1]: F.extend((l[0],l[j],l[j+1]) for j in range(1,n-1))
    surfaces(b,V,F,C,e,mat,soft)

def limb(b,P,R,c,n=6,**kw):
    kw['mat']='wood' if kw.get('mat','wood') in('wood','marble') and not kw.get('e') else kw['mat']
    if not b.lod: n+=2
    if b.lod:
        n=3
        R=[r*1.14 for r in R]
    sweep(b,P,R,c,n,**kw)

def pod(b,p,r,c,n=6,e=0,mat='paint',roundness=0,soft=.24,phase=0,lean=0):
    x,y,z=r
    def pt(t): return p+v(t*lean,t*y)
    if roundness:
        k=roundness
        sweep(b,[pt(-1),pt(-.43),pt(.4),pt(1)],[0,(x*k,z*k),(x*k,z*k),0],c,n,e,mat,soft,phase,twist=.31,plane=True)
    else:
        sweep(b,[pt(-1),p,pt(1)],[0,(x,z),0],c,n,e,mat,soft,phase,plane=True)

def blade(b,p,q,w,c,bow=.1,a=None,e=0,thick=.32,t=.55,n=4,mat='paint'):
    d=q-p
    if a is None: a=np.arctan2(d[2],d[0])
    sweep(b,[p,p+d*t+Y*bow,q],[0,(w,w*thick),0],c,n,e,mat,axis=rad(a+pi/2))

def bole(b,P,R,c,indices=None,n=10,**kw):
    if b.lod:
        ii=indices or range(len(P))
        limb(b,[P[i] for i in ii],[R[i] for i in ii],c,**kw)
    else: kw['mat']='wood';sweep(b,P,R,c,n+4,jitter=.09,**kw)

def flare(b,r,h,c,n=5,offset=0):
    # One low skirt preserves the width and lightness of the spreading roots.
    sweep(b,[v(0,-.15),v(offset,h)],[r,0],c,n,phase=.29,soft=.4,plane=True)

def roots(b,r,h,c,num=7,reach=2.3,shift=0):
    if b.lod: return
    for j in range(num):
        a=j*tau/num+.18+h*1.7
        k=r*(1+.28*cos(j*9+h))
        p=rad(a,r*.21,h*(.76+.21*sin(j*16)))+X*shift
        end=rad(a+.14,k*reach,-.61)
        if not b.lod:
            sweep(b,[p,rad(a-.12,r*.92,h*.19)+X*shift*.4,rad(a+.08,k*reach*.74,-.035),end],
                  [r*.27,(.5*r,.39*r),(.28*r,.42*r),.13*r],c,8,axis=rad(a+pi/2),mat='wood')

# country -> (which leaf, how large, how many to the square metre)
LEAF={'violet':('broad',2.1,1.5),'dusk':('broad',1.9,2.1),'titan':('broad',2.5,1.9),'ember':('broad',1.8,1.8),'fen':('broad',1.9,2.2),'hollow':('broad',1.9,1.7),'mother':('broad',2.,1.5),'halcyon':('broad',1.9,1.7),'ochre':('broad',1.7,1.8)}
def moss_(b,p,a,l,c,w=.9):
    """a curtain of it, hanging"""
    b.card(p,v(0,-1),rad(a),w,l,'vine',np.clip(hexc(c)/.36,0,1),rad(a+pi/2,1,.7),.85,.35)
def calm(c): # leaves are never as loud as paint
    c=np.array(hexc(c) if isinstance(c,str) else c,float);g=c.mean();return (g+(c-g)*.78)*.86
def heart(b,p,x,y,z,seed,C,cell,two,n=9):
    """the shade inside a crown: dark sprays crossing each other, so that wherever the coat is thin one sees more leaves, not a lump"""
    q=np.random.default_rng(int(seed*53)+11)
    for j in range(n):
        d=norm(q.normal(size=3)*v(1,.7,1));o=p+d*v(x,y,z)*.26+v(0,y*.08);nn=norm(d+q.normal(size=3)*.5);sd=norm(np.cross(nn,Y)+q.normal(size=3)*.2);up=norm(np.cross(sd,nn));w=min(x,z)*(.95+.35*q.random())
        b.card(o-up*w*.5,up,sd,w,min(w,y*1.5+.3*w),cell,np.clip(ramp(C,.15+.3*q.random())*(.34+.16*q.random())/two,0,1),norm(d+Y*.5),.42,-.35)
def cloud(b,p,r,c,seed,n=10,frill=5,shear=0,far=5,full=False):
    """Scalloped sun decks with satellite clumps sharing the crown's colour ramp."""
    x,y,z=r
    g=random.Random(seed)
    if LEAF.get(b.land): c=[calm(q) for q in c]
    if b.lod and LEAF.get(b.land):
        cell,size,dens=LEAF[b.land];q=np.random.default_rng(int(seed*31)+5);dk=ramp(c,.4)*.55
        if not b.imp_: sweep(b,[p+v(t*shear,t*y) for t in (-.5,.2,.75)],[0,(x*.68,z*.68),0],dk,4,phase=seed,plane=True,soft=.6,mat='forest')
        a=seed*2.4
        if b.imp_:
            w=2.5*(x*z)**.5;b.card(p+v(shear*.4,y*.45)-rad(a)*w*.5,rad(a),rad(a+pi/2),w,w,cell,np.clip(ramp(c,.62)/.42,0,1),Y,1.,.1);b.card(p-Y*y*1.15,Y,rad(a+.8),w*1.05,y*2.6,cell,np.clip(ramp(c,.35)/.44,0,1),norm(rad(a-.77)*.5+Y),.75,.1);return
        num=int(np.clip(dens*.17*(x*z+1.6*y*(x+z)),5,12))
        for j in range(num):
            t=1-1.8*(j+.5)/num;aa=j*2.39996+seed;h=(1-t*t)**.5;d=v(h*cos(aa),t,h*sin(aa));o=p+v(d[0]*x*.92+d[1]*shear,d[1]*y*.92,d[2]*z*.92);nn=norm(d*v(.8,1.,.8)+Y*.6);sd=norm(np.cross(nn+q.normal(size=3)*.45,Y)+q.normal(size=3)*.25);up=norm(np.cross(sd,nn))
            w=max(size*2.,x*.75)*(.8+.4*q.random());b.card(o-up*w*.5,up,sd,w,w,cell,np.clip(ramp(c,.5+.5*t)*(.8+.4*q.random())/.40,0,1),nn,float(np.clip(.55+.45*d[1],.4,1)),-.35)
        return
    if b.lod:
        pod(b,p,(x*1.22,y*1.22,z*1.22),c,far,roundness=.92 if full else 0,lean=shear,phase=seed,soft=.52)
        return
    if LEAF.get(b.land): # a dark heart, and a coat of real leaves over it, lighter towards the sun
        dk=[ramp(c,u)*.24 for u in(0,.35,.7)]
        sweep(b,[p+v(t*shear,t*y) for t in (-.4,-.1,.25,.45,.6)],[0,(x*.20,z*.20),(x*.27,z*.27),(x*.16,z*.16),0],dk,7,phase=seed,twist=.12,jitter=.13,plane=True,soft=1.,mat='forest')
        cell,size,dens=LEAF[b.land];q=np.random.default_rng(int(seed*31)+5);num=int(np.clip(dens*(x*z+1.6*y*(x+z)),14,130));low=max(5,num//7);heart(b,p+v(0,y*.1),x,y,z,seed,c,cell,.40) # the last few hang close under the heart, where one looks up into it
        for j in range(num+low):
            t=1-2*(j+.5)/num if j<num else -.35-.5*(j-num)/low;a=j*2.39996+seed;h=(1-t*t)**.5;d=v(h*cos(a),t,h*sin(a));k=.62 if j%3==1 else 1.;
            if j>=num: k=.55
            o=p+v(d[0]*x*.90*k+d[1]*shear,d[1]*y*.95*k,d[2]*z*.90*k)
            nn=norm(d*v(.8,1.,.8)+Y*.45);sd=norm(np.cross(nn+q.normal(size=3)*.45,Y)+q.normal(size=3)*.25);up=norm(np.cross(sd,nn)+q.normal(size=3)*.45)
            if up[1]>.2 and d[1]<.3: up=-up
            w=size*(.75+.6*q.random())*min(1.25,.55+.22*x);tint=np.clip(ramp(c,.5+.5*t+q.normal()*.13)*(.8+.45*q.random())/.40,0,1)
            b.card(o-up*w*.5,up,sd,w,w,cell,tint,nn,float(np.clip(.55+.45*d[1]+.25*h,.35,1)),-.35)
        return
    for j in range(frill):
        a=j*tau/frill+seed
        s=g.uniform(.24,.44)
        t=g.uniform(-.38,.44)
        h=g.uniform(.45,.68)
        q=p+v(.81*x*cos(a)+t*shear,t*y,.81*z*sin(a))
        cc=[ramp(c,u)*g.uniform(.87,1.12) for u in (.08,.52+t*.42,.91+t*.25)]
        pod(b,q,(x*s,y*h,z*s),cc,5,phase=a,roundness=.95,lean=shear*.45)

def sprig(b,p,a,size,c,num=3):
    for j in range(num):
        t=a+(j-(num-1)/2)*.52
        blade(b,p,p+rad(t,size*(.72+.25*sin(32*j)),size*(.36+.25*cos(j*8))),
              size*.19,c,size*.16)

def trunkbox(b,w,h,x=0,z=0,depth=None):
    if b.lod: return
    b.colbox((x,(h-.6)/2,z),(w,h+.6,depth or w))

silver=['655165','b3a2ad','ffedd7']
def violet(b):
    trunkbox(b,.94,2.65,-.24)
    P=[v(0,-.65),v(),v(-.55,2.2),v(-.3,3.25),v(1.74,5.1),v(2.23,6.55),v(3.2,7.9)]
    bole(b,P,[1,.91,.55,.56,.4,.26,.13],silver,[0,2,4,6],mat='marble')
    if b.lod: flare(b,2.18,.88,'d3bfbd',7,-.16)
    roots(b,.83,2.1,silver[::-1],reach=2.98,num=5,shift=-.42)
    for i,(x,y,z,w,h,d,idx) in enumerate([
        (3.75,8.16,0,3.5,.87,2.5,5),(.65,7.3,-.58,2.23,.67,1.85,3),
        (5.6,6.67,-1.42,2.67,.65,1.65,4),(2.83,6.53,1.85,2.26,.56,1.31,4),
        (6.93,7.52,.55,1.96,.48,1.4,5),(4.27,5.31,-.22,1.9,.47,1.28,3)]):
        p=v(x,y,z); base=P[idx]
        elbow=p-v(w*.58,h*1.26,z*.15) if i!=1 else v(-.79,5.18,-.45)
        limb(b,[base,elbow,p],[.3,.16,0],silver,6)
        if not b.lod:
            for s in [-1,1]:
                end=p+v(.35*w,0,d*.64*s)
                limb(b,[elbow,elbow+v(w*.5,.14,d*.54*s),end],[.13,.075,0],silver,4)
        c=['481e51','923c89' if i else 'af50ae','f9b1fb' if i<2 else 'db82e9']
        cloud(b,p,(w,h,d),c,i+8,frill=6,shear=.65,far=4 if i else 5,full=i==0)
        if not b.lod:
            for j in range(6):
                t=j*2.4
                o=p+v(w*.86*cos(t),h*.19,d*.8*sin(t))
                blade(b,o,o+v(1.1+.52*cos(j),.28+.22*sin(t),.25*sin(t)),.28,c,.15)

def ochre(b): # a bottle tree: fat with last year's rain, scarred, leaning out of the wind
    trunkbox(b,1.96,4.4);g=np.random.default_rng(17)
    c=['3a2c22','6a5440','8c7454']
    roots(b,1.2,1.7,c[::-1],reach=1.9,num=9)
    P=[v(0,-.64),v(0,.3),v(.06,1.3),v(.05,2.4),v(-.08,3.5),v(-.02,4.6),v(.22,5.6),v(.5,6.6)];R=[1.5,1.58,1.66,1.58,1.34,.98,.62,.40]
    if b.lod: sweep(b,[P[0],P[3],P[5],P[7]],[1.9,1.75,.95,.3],c,5,soft=.6);flare(b,2.1,.7,'4a3a2c',6)
    else:
        bole(b,P,R,c,n=15,twist=.05,ribs=.07)
        for k in range(11): # folds where the bark has had to stretch
            y=.7+k*.36;q=ramp3(P,y);r=float(np.interp(y,[p[1] for p in P],R));a=k*2.4;arc=[q+rad(a+u*(1.1+.5*sin(k)),r*1.0,.10*sin(u*5+k)) for u in np.linspace(0,1,7)]
            sweep(b,arc,[0,.05,.075,.085,.07,.05,0],c,5,mat='wood')
    green=['3a3a20','6a6838','9c9058']
    for i in range(7):
        a=i*2.39996+.3;d=2.2+1.1*g.random() if i else .5;y=6.2+1.5*g.random()+(.9 if not i else 0);p=rad(a,d,y)+v(.35);q=ramp3(P,4.6+.28*i)
        limb(b,[q,q*.55+p*.45-Y*.35,p-Y*.2],[.36,.21,.05] if not b.lod else [.4,.2,0],c,7)
        if not b.lod:
            for s_ in(-1,1): limb(b,[q*.55+p*.45-Y*.35,p+rad(a+s_*1.1,.9,-.35),p+rad(a+s_*.9,1.6,.1)],[.14,.08,.02],c,5)
        w=1.35+.6*g.random();cloud(b,p,(w*1.25,w*.34,w*1.1),green,i*1.9+2,n=9,far=4)

def salt(b):
    trunkbox(b,.95,3.3)
    c=['544051','988396','f8d6c4']
    P=[v(0,-.64),v(),v(.32,1.65),v(-.26,3.47),v(.4,4.2),v(.5,5.8)]
    bole(b,P,[.95,.77,.6,.48,.25,0],['ab90a2','b9a0af','f8d6c4'] if b.lod else c,[0,3,5])
    if b.lod: flare(b,1.46,.87,'c5a399')
    roots(b,.7,1.7,c[::-1],reach=2.1,shift=.16,num=6)
    for i in range(7):
        a=2.4*i+.06
        q=P[3 if i%2==0 else 2]
        p=rad(a,[2.05,1.9,1.45,2.13,2.28,1.6,0][i],[4.1,3.22,4.09,2.58,3.72,2.4,4.25][i])
        if b.lod and i in (1,3): limb(b,[q,p],[.32,0],c)
        elif i<6:
            limb(b,[q,p-Y*.82-rad(a,.34),p+Y*.33],[.34,.18,0],c)
        saltcluster(b,p,a,2.99 if i==6 else 1.65+.51*cos(i*8),i)

def saltcluster(b,p,a,h,i):
    for j in range(2 if b.lod else 6):
        t=a+j*2.4
        l=h*[1,.75,.72,.63,.49,.38][j]
        r=l*(.19 if j==0 else .16)
        q=p+rad(t,j*.038*h,-.12*h)
        d=norm(rad(t,[.28,.91,1.2,.72,1.6,.48][j],1))*l
        col=['aa7290','fcafbc','fff6ef'] if (j+i)%3==1 else ['c186a8','fbe0e2','fffef9']
        if b.lod:
            sweep(b,[q-.18*d,q+.61*d,q+d],[0,r*1.76,0],col,3,soft=.57)
        else:
            sweep(b,[q,q+.21*d,q+.79*d,q+d],[r*.62,r,r*.93,0],col,6,
                  mat='marble',soft=0,phase=t,cap=True)

def frost(b): # an old larch the wind has been leaning on, and the ice has never left
    trunkbox(b,1.08,3.6)
    c=['1c1a20','3a3536','5c5450'];g=np.random.default_rng(73);wind=v(1.,0,.28)
    P=[v(0,-.62),v(),v(.34,1.5),v(.22,3.),v(.72,4.6),v(.98,6.1),v(1.62,7.6),v(2.5,8.9)]
    bole(b,P,[1.1,.86,.62,.54,.44,.34,.21,.07],c,[0,2,4,7],twist=.09)
    if b.lod: flare(b,1.7,1.,'2c2829',6,.1)
    roots(b,.9,1.9,c[::-1],reach=2.3,num=8,shift=.1)
    def rime(p,l,r,k): # one icicle, never two alike
        ice=[['c4d8e0','7fa6b8','dcecf0'],['aac6d2','6a94aa','cfe4ea'],['d8e6ea','9cbccb','f0f8fa']][k%3]
        if b.lod: sweep(b,[p,p-Y*l],[r*2.4,0],ice[:2],3,soft=.4);return
        sweep(b,[p+Y*r,p-Y*l*.28+v(.02,0,.01),p-Y*l],[r,r*.72,0],ice,5,soft=.7,mat='marble',phase=k)
    N=11
    for i in range(N):
        a=i*2.39996+.5;y=3.3+5.1*i/N;t=np.clip((y-3.)/5.9,0,1);q=ramp3(P,y);L=(3.9-2.3*t)*(.8+.4*g.random());d=norm(rad(a)+wind*.55)
        B=[q,q+d*L*.34+Y*(.45+.2*g.random()),q+d*L*.70+Y*.28,q+d*L-Y*(.35+.7*g.random())]
        if b.lod:
            if i%2==0 or i>7: limb(b,[B[0],B[2],B[3]],[.24*(1.2-t),.16,0],c)
        else: limb(b,B,[.25*(1.25-t),.17*(1.25-t),.10*(1.25-t),.025],c,6)
        w=np.cross(d,Y)
        for s_ in(1,) if b.lod else(0,1,2): # what snow the wind left lying along the top of it
            k=[.40,.68,.90][s_]
            pod(b,q+d*L*k+Y*(.47-.88*max(k-.6,0)),(L*(.36 if b.lod else .19),.13,L*.15),['94a9b8','dfe8ec','f4f8fa'],4 if b.lod else 8,mat='paint' if b.lod else 'snow',roundness=.86,soft=.85,phase=a+s_)
        m=2 if b.lod else 6
        for j in range(m): # twigs, and the ice that hangs from them
            k=.28+.72*(j+.5)/m;o=q+d*L*k+Y*(.36-.95*max(k-.55,0));s_=(-1)**j;e=o+w*s_*(.5+.75*g.random())*(1.15-k*.5)+d*.3-Y*(.12+.25*g.random())
            if not b.lod: limb(b,[o,(o+e)/2+Y*.08,e],[.05,.035,.012],c,4)
            for h in range(1 if b.lod else 5):
                u=(h+.6*g.random())/4.6;z=o*(1-u)+e*u;long=(.35+1.9*g.random()**2.2)*(1.25-.6*t);rime(z-Y*.02,long*(1.5 if b.lod else 1),.035+.035*long*(.7+.5*g.random()),i+j+h)
        for h in range(0 if b.lod else 7):
            k=.25+.75*h/7;z=q+d*L*k+Y*(.36-.95*max(k-.55,0));long=.5+2.2*g.random()**2;rime(z-Y*.06,long,.05+.035*long,h+i)

def ramp3(P,y):
    for a,b_ in zip(P,P[1:]):
        if a[1]<=y<=b_[1]: return a+(b_-a)*(y-a[1])/(b_[1]-a[1])
    return P[-1]

def lantern(b,p,l,s):
    q=p-Y*l
    if b.lod:
        sweep(b,[q-Y*s*1.45,q,p+Y*.36],[0,s*1.29,0],['ff6c18','ffb428','62213a'],3,.8)
        return
    sweep(b,[p,q+Y*s],[.061,.048],'7d4643',4)
    sweep(b,[q+t*Y*s for t in [-1.59,-.7,.4,1.12,1.44]],
          [0,s*.68,s,s*.74,0],['f35416','ff9123','ffde58','ff8e27','cf401c'],7,.8)
    for j in range(4):
        a=j*pi/2
        blade(b,q+Y*s*1.65,q+rad(a,s*1.08,-s*.31),s*.33,['483042','c85929'],.06,a)
    pod(b,q-Y*s*1.49,(.087,.145,.087),'ed6418',4,.8)

def dusk(b):
    trunkbox(b,1.15,4.91)
    c=['2a2229','4e3f46','84685e']
    P=[v(0,-.63),v(0,2.51),v(-.33,4.2),v(.38,6.25),v(0,8.93)]
    bole(b,P,[.27,.7,.85,.62,.32],c,[0,2,4])
    for j in range(8):
        a=j*2.4
        base=rad(a,.15,4.87+.74*cos(j*7))
        q=rad(a-.15,2.32+.42*sin(j*4),2.38+.58*cos(j*3))
        foot=rad(a+.16,3.27+.35*cos(j),-.64)
        if b.lod:
            if j<4: limb(b,[base,q,foot],[0,.49,.24],c)
            elif j==6: limb(b,[base,foot],[.36,0],c)
        else:
            sweep(b,[base,rad(a-.25,1.15,3.69),q,foot+Y*.77,foot],
                  [.4,.44,.26,.21,.31],c,6,mat='wood')
            limb(b,[q,foot-rad(a+.8,1.33,-1.1),foot-rad(a+.8,1.62)],[.15,.11,.19],c,4)
    for i in range(6):
        a=i*2.4+.14
        q=rad(a,3.08,7.82+.69*cos(i*3)) if i else v(0,9)
        if i:
            if b.lod: limb(b,[P[2],q],[.48,0],c)
            else: limb(b,[P[2],rad(a-.23,1.93,6.14),q],[.43,.32,.12],c)
        cloud(b,q,(2.51,1.02,2.41),['241c36','4e3056','985674'],i+2,frill=3,far=3 if i in (1,4) else 4)
        if i:
            for j in range(2 if not b.lod else 1):
                p=q+rad(a+[0,-1.68,1.87][j],1.53,-.34)
                lantern(b,p,1.98+.64*sin(12*i+21*j)+.23*j,.435-.057*j)


def wraith(b):
    trunkbox(b,1.06,4.8)
    c=['4a4038','857a68','b3a68c']
    P=[v(0,-.67),v(),v(-.44,3.68),v(.5,6.3),v(.32,9),v(-.49,10.7),v(-.29,11.39)]
    bole(b,P,[1.4,.97,.61,.6,.38,.21,0],c,[0,2,3,5,6],mat='marble')
    if b.lod: flare(b,1.85,1.26,'e9d6c4')
    roots(b,.94,2.03,c[::-1],reach=1.94,shift=-.18)
    for i in range(6):
        a=i*2.4+.09
        d=4.4+.73*sin(i*4)
        h=8.68+1.05*cos(i*4)
        p=P[3]*.84+P[2]*.16 if i%2 else P[2]*.91+P[1]*.09
        q=rad(a-.13,d*.51,h)
        m=rad(a,d,h-1.68)
        f=rad(a+.16,d+.98,-.65)
        if b.lod:
            limb(b,[p,q,m,f],[.42,.37,.3,0],c)
            if i<5: limb(b,[q*.43+m*.57,q*.43+m*.57-Y*2.55],[.59,0],'655f6c')
            if i in (0,1,3): limb(b,[q,q+rad(a+.4,.82,1.85)],[.24,0],c)
            continue
        arc=[p,rad(a-.2,d*.3,h-1.22),q,rad(a-.06,d*.79,h-.29),m,
             rad(a+.18,d*1.14,h*.45),f+Y*.93,f]
        sweep(b,arc,[.41,.42,.34,.28,.24,.205,.17,.32],c,9,mat='wood')
        for j in range(3):
            base=arc[1+j]
            t=a+(-1 if j%2 else 1)*.93
            elbow=base+rad(t,.9,1.3-j*.23)
            limb(b,[base,elbow,elbow+rad(t+.49,.41,.86)],[.18,.106,0],c,5)
            limb(b,[elbow,elbow+rad(t-1.4,.82,.49)],[.09,0],c,4)
        for j in range(12):
            k=j//4+2
            top=arc[k]+(arc[k+1]-arc[k])*(j%4)*.25
            l=1.36+.82*sin(i*8+j*21)+.88*(j%4==2)
            sweep(b,[top,top+rad(a,.05,-.39),top+rad(a,.13,-l)],
                  [.13,.21,0],['3c3a3c','4c4a4c','8a867c'],4)
    if not b.lod:
        for j in range(6):
            a=j*2.4
            limb(b,[P[4],P[4]+rad(a,.81,.9),P[4]+rad(a+.45,1.39,2.07)],[.19,.11,0],c,5)

coal=['241c2c','432637','281c2b']
heat=['c42719','ff6314','ffdc47']
def ember(b): # it has been on fire for as long as anyone remembers, slowly, from the inside
    trunkbox(b,1.22,4.1);g=np.random.default_rng(23)
    c=['16110f','2a221f','3e332d']
    roots(b,1,2.2,c[::-1],reach=2.7,num=9)
    P=[v(0,-.62),v(),v(.28,1.7),v(-.14,3.3),v(.42,4.9),v(.10,6.4),v(.6,7.9),v(.9,8.9)];R=[1.12,1.04,.80,.68,.52,.38,.22,.07]
    if b.lod: limb(b,P[::2]+[P[-1]],[1.2,.9,.6,.28,0],c);flare(b,2.3,.88,'1c1512',6)
    else:
        sweep(b,P,[r*.84 for r in R],['8c2408','d8500c','6a1a08'],10,.55,jitter=.03)
        for j in range(9): # plates of charcoal with the fire showing between them, where the wind keeps it alight
            a=j*tau/9;s_=.42+.10*sin(j*5.);path=[p+rad(a+.20*sin(k*1.9+j*.6),r*.86) for k,(p,r) in enumerate(zip(P,R))]
            sweep(b,path,[(r*(s_+.055*sin(j*7+k*2.3)),.34*r) for k,r in enumerate(R)],c,7,axis=rad(a+pi/2),jitter=.16,cap=True,mat='wood')
    red=['2a0c0a','7a2414','c8602c']
    for i in range(10):
        a=i*2.39996+.2;t=i/9;d=(3.5-1.9*t)*(.8+.4*g.random());q=ramp3(P,3.5+4.6*t);p=q+rad(a,d,.7+1.1*g.random());m=(q+p)/2+rad(a+.9,.35,-.25)
        if b.lod:
            if i%2==0: limb(b,[q,p],[.34,0],c)
        else:
            limb(b,[q,m,p],[.30*(1.2-t*.6),.17,.05],c,7)
            for s_ in(-1,1): e=m+rad(a+s_*1.,1.5+.5*g.random(),.55+.4*g.random());limb(b,[m,(m+e)/2+Y*.12,e],[.12,.07,.015],c,5)
            for k in range(5): u=.45+.12*k;o=m*(1-u)+p*u;blade(b,o,o+rad(a+k*2.4,.25,.55+.4*g.random()),.05,['b8300c','ff7a1c','ffc060'],.02,a+k,.55)
        w=1.15+.65*g.random()
        if i%4!=3: cloud(b,p+Y*.15,(w*1.2,w*.52,w*1.05),red,i*1.7+1,n=9,far=4)

def flower(b,p,r,col,axis=0,k=6):
    for j in range(k):
        a=j*tau/k+axis
        blade(b,p,p+rad(a,r,.6*r),.41*r,col,-.068*r,a,t=.7)
    pod(b,p+Y*.39*r,(r*.33,r*.47,r*.33),['ee651a','ffda31','fff4ab'],5,.18)

def cinder(b):
    trunkbox(b,1.38,4.8)
    c=['1c181a','40342f','6c5444']
    for i in range(7):
        a=i*2.4
        h=[5.62,3.76,4.61,2.91,2.21,3.68,1.43][i]
        r=[.92,.64,.61,.57,.51,.54,.43][i]
        p=rad(a,1.51 if i else 0)
        q=p+Y*h+rad(a,.12*i)
        if b.lod:
            sweep(b,[p-Y*.62,q-Y*.17,q+Y*.07],[r*1.26,r*1.34,0],c,4 if i else 5,soft=.47)
            pod(b,q,(r*1.21,.6,r*1.21),'ff7914',3)
            continue
        sweep(b,[p-Y*.65,p,p+Y*h*.36,q-Y*.54,q-Y*.21,q,q+Y*.02],
              [r*1.24,r*1.3,r,r*.92,r*1.13,r,0],c,20,ribs=.19,
              bands=[c[0],c[0],c[1],c[1],c[2],c[1],coal[0]])
        flower(b,q-Y*.086,r*1.06,['ac2a1e','ff6011','ffba28'],i,8)
        for j in range(3):
            t=a+j*1.67
            p1=q+rad(t,.52*r)
            blade(b,p1,p1+rad(t,.35*r,.58*r),.24*r,heat,.02)

teal=['17375d','128f98','70f5e3']
def glimmer(b): # stone that learned to branch. What light there is sits deep and comes out at the points
    trunkbox(b,1.01,4.39);g=np.random.default_rng(41)
    c=['10181e','22343c','3c5a60']
    if b.lod: flare(b,2.0,1.1,'1a2a32',7,.2)
    P=[v(0,-.67),v(),v(.42,1.7),v(-.10,3.2),v(.34,4.7),v(.05,6.1),v(.35,7.4)]
    bole(b,P,[1.10,.92,.66,.58,.46,.32,.12],c,[0,2,4,6],n=9,twist=.10)
    roots(b,.95,2.0,c[::-1],reach=2.2,num=8,shift=.1)
    def spike(p,d,l,r,k): # a six sided crystal with a chisel end, a little of it milk
        d=norm(d);col=['0e2630','256a76','b4dcd6'] if k%4 else ['142a3a','4a7c94','d8e6e8'];a=k*1.7;side=norm(np.cross(d,rad(a)))
        if b.lod: sweep(b,[p,p+d*l*.72,p+d*l],[r*.8,r*1.15,0],col,3,.10);return
        sweep(b,[p-d*.12,p+d*l*.30,p+d*l*.80,p+d*l+side*r*.35],[r*.70,(r,r*.80),(r*.94,r*.74),0],col,6,mat='marble',soft=0,phase=a)
        for q_ in(b.cur['s'][-1],): q_['u2']=q_['u2'].copy();h=((q_['p']-p)@d)/l;q_['u2'][...,1]=np.clip((h-.35)*.75,0,.42)
    n=8
    for i in range(n):
        a=i*2.39996+.25;t=i/(n-1);q=ramp3(P,3.0+4.0*t);d=(2.7-1.5*t)*(.75+.5*g.random());p=q+rad(a,d,1.2+1.0*g.random());m=(q+p)/2+rad(a+1.,.3,-.28)
        if b.lod: limb(b,[q,p],[.34,.08],c,6)
        else:
            limb(b,[q,m,p],[.32*(1.2-.5*t),.21,.10],c,7)
            for s_ in(-1,1): e=m+rad(a+s_*1.1,.9,.5);limb(b,[m,e],[.12,.05],c,5);[spike(e,rad(a+s_*1.1+u*1.6,.7,.9+.4*g.random()),.35+.5*g.random(),.06+.03*g.random(),i+u) for u in(-1,0,1)]
        up=norm(rad(a,.45,1.))
        spike(p-up*.2,up,1.9+.9*g.random(),.24+.06*g.random(),i)
        for j in range(1 if b.lod else 8):
            u=a+j*2.4;dd=norm(up+rad(u,.55+.55*g.random(),-.15*g.random()));spike(p+rad(u,.12),dd,(.45+1.25*g.random()**1.6)*(1.7 if b.lod else 1),.07+.09*g.random(),i*3+j)
        if not b.lod:
            for j in range(5): o=q*(1-(.25+.15*j))+p*(.25+.15*j);spike(o,rad(a+j*2.4,.7,1.),.2+.4*g.random(),.04+.03*g.random(),j)

def halcyon(b):
    if b.lod: flare(b,1.82,1.11,'5c4a3a',5,.21)
    trunkbox(b,.87,2.05,.26)
    c=['332a22','6e5a46','a48c6c']
    P=[v(0,-.64),v(),v(.74,2.21),v(2.25,4.68),v(2.69,6.67),v(2.4,8.07),v(2.67,9.2)]
    bole(b,P,[1.08,.88,.57,.49,.43,.35,.16],['5c4a3a','6e5a46','7c6852'] if b.lod else c,[0,2,3,6],mat='wood')
    roots(b,.86,1.74,c[::-1],shift=.38,reach=2.26,num=5)
    for tier,(p,w,h) in enumerate([(v(4.27,7.22,.29),3.76,.89),(v(1.8,9.04,-.44),4.46,1.13)]):
        green=['12453d','4c7434' if not tier else '64863a','b4b458']
        for j in range(7):
            a=j*tau/7+tier*.42
            q=p+rad(a,w*.78,-.17+.14*cos(j*16))
            elbow=q-rad(a,.87,.76)
            if b.lod:
                if j%2==0 and (tier or j!=4): limb(b,[P[3+tier],q],[.3,0],c)
                if j in (0,2,4,6): pod(b,q,(w*.58,h*1.13,w*.57),green,3)
            else:
                limb(b,[P[3+tier],elbow,q],[.25,.145,0],c,5)
                limb(b,[elbow,q+rad(a+1.3,1.24)],[.119,0],c,4)
                cloud(b,q,(w*.42,h*.76,w*.41),green,j+4,n=8,frill=2)
                sprig(b,q+rad(a,.27*w,.02),a,.86,green,2)
        cloud(b,p,(w*.86,h,w*.87),green,tier,n=12,frill=2,full=True,far=6)

def titan(b):
    # A continuous arch, rolled lip and inner wall. Leave the +Z entrance walkable.
    trunkbox(b,3.65,6.5,0,-1.35,1.44)
    c=['462e30','845035','b5834c']
    if b.lod:
        sweep(b,[v(0,-.66),v(0,2.2),v(0,6),v(0,10.85)],[5.4,3.31,2.73,5.13],['42252b','633a29','55312a'],5,soft=.58)
        blade(b,v(0,-1.45,6.22),v(0,4.76,3.06),1.89,'120b10',0,pi/2,t=.33)
    else:
        V=[]; C=[]; F=[]
        for y,r,opening in [(-.68,3.32,.54),(.24,3.16,.53),(2.36,2.72,.52),
                            (3.51,2.53,.36),(4.32,2.49,.015),(6.19,2.55,0),(9.48,2.91,0)]:
            ring=[]
            for i in range(17):
                a=opening+(tau-opening*2)*i/16
                ring.append((rad(pi/2+a,r*(1+.058*cos(7*a+y*.56)),y),ramp(c,.21+y*.055+.19*cos(i*13))))
            for k in range(11):
                a=opening+(tau-2*opening)*(1-k/10)
                ring.append((rad(pi/2+a,r*.62,y),'311e23' if k not in (0,10) else '9c633b'))
            for p,col in ring: V.append(p); C.append(hexc(col))
        for i in range(6):
            for j in range(28):
                s=i*28+j; t=i*28+(j+1)%28
                F.extend([(s,s+28,t),(t,s+28,t+28)])
        surfaces(b,V,F,C,soft=.38,mat='wood')
        sweep(b,[v(0,4.15),v(0,5),v(0,11.12)],[1.96,2.32,2.42],c,10,cap=True,mat='wood')
        for sign in [-1,1]:
            sweep(b,[v(sign*x,y,z) for x,y,z in [(2.28,-.62,3.59),(2,.68,2.65),(1.61,2.41,2.32),
                  (1.14,3.81,2.22),(0,4.69,2.28),(-.68,5.5,2.23)]],
                  [.83,.72,.49,.41,.31,.12],['67392a','bd844d','765035'],7,mat='wood')
        for j in range(10):
            a=2.41+j*.515
            p=rad(a,2.06,6.33+1.25*sin(j))
            q=rad(a+.12,5.72+.86*cos(j*7),-.64)
            limb(b,[p,rad(a-.05,2.92,2.41),q*.82+Y*1.05,q],[.86,.96,.53,.29],c,6)
            pod(b,q*(.54+.09*sin(j*7))+Y*(2.07+.59*sin(j*7)),(1.42,.76,1.36),['38442b','708431','c0ba42'],6,roundness=.93)
    for i in range(8):
        a=i*2.4
        p=rad(a,5.39,11.46+1.28*sin(i*4)) if i else v(0,13.47)
        q=rad(a-.15,4.32,p[1]-2)
        if i:
            if not b.lod: limb(b,[v(0,5.51),q,p],[1.37,.92,.56],c,7)
        r=(4.44 if b.lod else 4.27) if i else 6
        green=['345128','58812f' if i else '76a13d','b6cc43' if i else 'e2df5c']
        cloud(b,p,(r,r*.45,r*.93),green,8+i,n=9,frill=3,far=5,full=not i)
        if b.lod and i in (1,2,3,6):
            limb(b,[p+rad(a,2.91),p+rad(a,3.22,-3.6)],[.72,0],'3c5927')
        if i and not b.lod:
            for j in range(2):
                t=a+.73*j
                o=p+rad(t,3.08,-.46)
                moss_(b,o+Y*.59,t+pi/2,3.4+1.6*cos(i*j),'58812f',2.2)

def hollow(b): # three old stems that grew round one another, and what people have hung on them since
    if b.lod: flare(b,1.9,.97,'4a3d30')
    trunkbox(b,1.15,5.6)
    c=['2a221c','54463a','7c6c58'];g=np.random.default_rng(31)
    roots(b,.86,1.9,c[::-1],reach=2.7,num=9)
    for i in range(3):
        path=[rad(i*tau/3+j*.52+.13*sin(j*2.1+i),(.60-.022*j)*(1+.16*sin(j*1.7+i*2)),j*.61-.64) for j in range(13)]
        if b.lod: limb(b,path[::4],[.78,.51,.52,0],c);continue
        r=[.70,.64,.55,.45,.37,.40,.33,.35,.31,.36,.33,.24,.10]
        sweep(b,path,r,c,11,twist=.12,jitter=.10,mat='wood')
        for k in range(3): # ropes of younger wood over the old
            a0=i*tau/3+k*2.1;Q=[p+rad(a0+j*.44,r[j]*.96) for j,p in enumerate(path[:11])];sweep(b,Q,[.17,.16,.13,.12,.11,.10,.09,.09,.07,.06,.0],c,5,mat='wood',jitter=.12)
        a=i*tau/3+.4
        for k,(j,s_) in enumerate(((6,1.),(8,1.25),(10,.9))): e=a+k*1.9;limb(b,[path[j],path[j]+rad(e,.8*s_,.25),path[j]+rad(e+.25,1.7*s_,.95),path[j]+rad(e+.1,2.5*s_,1.25)],[.24,.18,.11,.02],c,7)
    green=['2a331c','56662c','9a9444']
    for j,(o,s) in enumerate([(v(.2,7.1,.1),(2.5,1.6,2.4)),(v(-2.1,5.9,1.1),(1.7,1.0,1.5)),(v(1.9,5.7,-1.4),(1.75,1.0,1.6)),(v(.8,5.5,2.2),(1.45,.85,1.35)),(v(-1.0,6.2,-1.9),(1.3,.8,1.3))][:4 if b.lod else 5]): cloud(b,o,s,green,j*1.7+3,n=9,far=4)
    if b.lod:
        if not b.imp_:
            for i in range(4): sweep(b,[rad(i*2.4,2.0,h) for h in (3.7,4.0,4.8)],[0,.24,0],'5e5434',3)
        return
    for j in range(8): moss_(b,rad(j*2.4+.3,1.5+.7*g.random(),5.1+.7*g.random()),j*1.3,1.1+1.4*g.random(),'6c7440',.8)
    for j in range(9): # bells: bronze gone green, no two hung at one height
        a=j*2.39996+.7;s_=.62+.55*g.random();q=rad(a,1.45+1.1*g.random(),3.3+1.35*g.random());top=5.35+.4*g.random();green_=['3c4a3e','6a5a36','4c5c4c'] if j%3 else ['5a4326','8a6c3c','6c5430']
        sweep(b,[v(q[0],top,q[2]),q],[.018,.022],'4a3e30',4)
        sweep(b,[q+Y*t*s_ for t in [-.36,-.30,-.18,.08,.22,.29,.31]],[.33*s_,.31*s_,.235*s_,.185*s_,.15*s_,.07*s_,0],green_,12,mat='gold',soft=.8)
        sweep(b,[q+Y*t*s_ for t in [-.355,-.30,.1]],[.315*s_,.28*s_,0],'14110d',12,mat='brushed')
        pod(b,q-Y*.36*s_,(.055*s_,.10*s_,.055*s_),'2c241c',6,mat='brushed');blade(b,q-Y*.44*s_,q-Y*(.95+.4*g.random())*s_,.05,['8c7c5c','5c4c38'],0,a)

def fen(b):
    trunkbox(b,1.39,6.1)
    c=['26201c','54443a','86705a']
    P=[v(0,-.65),v(),v(.2,2.22),v(0,4.5),v(-.24,7.8),v(.51,10.1),v(0,12.65)]
    bole(b,P,[4.13 if b.lod else 2.13,2.22,1.35 if b.lod else 1.06,.78,.53,.34,0],c,[0,2,4,6])
    green=['16261c','36502c','75803c']
    for i in range(10):
        a=2.4*i
        d=2.6+.64*cos(i*43)
        h=3.81+1.33*sin(i*28)
        p=rad(a,d,-.65)
        q=rad(a+.21,d+1.52+.53*sin(i*5))
        k=1.29+.63*sin(i*17)
        if b.lod:
            if i<4: limb(b,[q-Y*.64,q+Y*k*1.38],[.91,0],c)
        else:
            W=[p,p+Y*.76,rad(a+.06,d*.54,1.84),rad(a-.08,.55,h)];Wr=np.array([(.5,.86),(.38,.87),(.27,.63),(.14,.14)]);u_=np.linspace(0,3,11);W=np.array([[np.interp(t,range(4),[w[m] for w in W]) for m in range(3)] for t in u_]);W[1:-1]=(W[:-2]+2*W[1:-1]+W[2:])/4
            sweep(b,list(W),[tuple(np.interp(t,range(4),Wr[:,m])*(1+.07*sin(t*5+i)) for m in(0,1)) for t in u_],c,12,axis=rad(a+pi/2),mat='wood',jitter=.07) # fins of root, rounded over
            sweep(b,[q-Y*.65,q,q+rad(a,.12,k*.4),q+rad(a,.2,k*.77),q+Y*k*.94,q+Y*k],[.53,.39,.32,.23,.12,0],c,10,mat='wood',jitter=.10)
    for i in range(7):
        a=i*2.4+.42
        q=rad(a,3.32-.22*i,7.37+i*.7) if i<6 else v(0,11.86)
        if i<6:
            base=P[3+i//3]
            if b.lod: limb(b,[base,q],[.4,0],c)
            else: limb(b,[base,q-rad(a,.64,.74),q],[.36,.24,.08],c,6)
        cloud(b,q,(2.39,1.46 if i==6 else 1.09,2),green,7+i,n=9,frill=2 if i else 1,full=i==6,far=4)
        for j in range(1 if b.lod else 6):
            t=a+j*.84
            p=q+rad(t,1.74,-.19)
            moss=['2c3a28','4c5c38','6c7448']
            if b.lod:
                if i<5:
                    for delta in (-.57,.74):
                        limb(b,[p+rad(t+pi/2,delta,.34),p+rad(t+pi/2,delta,-3.79+.83*delta)],
                             [.69,0],['263f36','729459'])
            else:
                d=rad(t+.25,.16,-3.12-1.75*cos(i+j*16))
                moss_(b,p,t+pi/2,-d[1],moss[1 if j%2 else 2],1.25)

def kite(b,p,a,s,j):
    # A folded, two-colour seed case with a long ribbon growing from its keel.
    c=['34505e','6c8c90','cfc4a4'] if j%3 else ['8a4a32','bc8658','dccba8']
    d=v(.66,-1,.14*sin(a))*s
    w=rad(a,.56*s)
    q=p+d*.45
    end=p+d*1.63
    if b.lod:
        blade(b,p,end+d*.62,.95*s,c,0,a-pi/2,t=.32,thick=.43,n=3)
        return
    n=norm(np.cross(d,w))*.165*s
    V=[p,q+w,end,q-w,q+n,q-n]
    for side in [1,-1]:
        tip=4 if side==1 else 5
        for k in range(4):
            l=(k+1)%4
            F=[(k,l,tip) if side<0 else (l,k,tip)]
            C=[c[2],c[1],c[0],c[2],c[1],c[0]]
            if k in (2,3): C[tip]='d8c8a0'
            surfaces(b,V,F,[hexc(x) for x in C],mat='fabric')
    sweep(b,[end,end+v(.31,-.51,.17)*s,end+v(.88,-.82,-.19)*s],
          [.085*s,.072*s,0],['a4502c','c8b48c'],3)

def mother(b):
    if b.lod: flare(b,1.87,1.31,'5a4c40',5,-.42)
    trunkbox(b,.97,2.54,-.27)
    c=['342c28','685848','a08c6c']
    P=[v(0,-.66),v(),v(-.61,2.3),v(.28,4.13),v(-.41,6.03),v(.43,7.76),v(2.03,9.64)]
    bole(b,P,[.97,.87,.57,.56,.44,.29,0],c,[0,2,3,4,6])
    roots(b,.84,2.23,c[::-1],shift=-.39,reach=2.25,num=6)
    for i in range(8):
        a=i*2.4+.2
        p=P[2+i//2]
        q=rad(a,3.53-.15*i,5.18+i*.63)+X*(.22*i-.56)
        m=q-v(1.2,.68,.61*sin(a))
        if b.lod:
            limb(b,[p,q],[.41,0],c)
        else:
            limb(b,[p,m-rad(a,.57,1.1),m,q,q+v(.84,.27,0)],[.34,.26,.18,.11,0],c,6)
            sprig(b,q,0,.97,['9c7659','e0af76','fff4ce'])
        for j in range(2 if b.lod else 5):
            s=1.28-.13*j+.24*sin(9*i+3*j)
            o=q if not j else m+v(.45*j-.75,-.16*j,(-1)**j*(.69+.16*j))
            if j and not b.lod: limb(b,[m,o,o+v(.34,.32,0)],[.12,.072,0],c,4)
            if b.lod and j: o=.67*q+.33*p
            if not b.lod or i<7 or j==0: kite(b,o,a+1.8*j,s,j+i)

# Ground flora
def skirt(b,r,c,h=.16):
    sweep(b,[v(0,-.61),v(0,.018),v(0,h)],[r*.57,r,0],c,3 if b.lod else 7)

def tuft(b,r,h,c,n,w,bend=0):
    for j in range(n):
        a=j*2.4
        s=.65+.32*sin(j*4)
        p=rad(a,.12*r,-.06)
        q=rad(a,r*s,h*(1.22-s*.75+.23*cos(j*9)))+X*bend
        blade(b,p,q,w*(.84+.15*sin(j*42)),c,h*.21,a)

def violet_b(b):
    c=['41245a','9650a2','efa6f8']
    skirt(b,.32,c)
    if not b.lod: tuft(b,.92,1.12,c,32,.104,.34)
    for i in range(3):
        p=rad(i*2.4,.18)
        q=p+v(.25,1.12-.225*i,.25*i)
        d=v(.76-.075*i,.34,.1*i)
        if b.lod:
            sweep(b,[p-Y*.09,q,q+d],[.19,.11,0],c+['ffdfec'],3,
                  bands=[c[0],c[2],'ffeddc'])
            continue
        sweep(b,[p-Y*.08,p+Y*.44,q],[.033,.026,.024],'b277b9',4)
        for j in range(6):
            t=j*2.4
            o=q+d*.1*j
            blade(b,o,o+d*.5+rad(t,.11,.065*cos(j)),.084,['c16abc','ffaed7','ffe6c7'],.035,t,thick=.85)

def ochre_b(b):
    c=['16394c','238d92','96e6cb']
    skirt(b,.27,c)
    if b.lod:
        for j in range(3): blade(b,v(),rad(j*2.09,1.03,.61),.48,c,.14,n=3)
        sweep(b,[v(),Y*1.16,Y*1.63],[.05,.186,0],['277e78','f44542','ffb15f'],3)
        return
    for j in range(18):
        a=j*2.4
        d=1.01-j*.032
        q=rad(a,d,.29+.035*j+.12*cos(j))
        sweep(b,[v(0,-.096),q*.42+Y*.05,q*.8,q],[.053,(.21,.09),(.13,.08),0],c,4,axis=rad(a+pi/2))
    limb(b,[v(),Y*1.18],[.052,.041],c)
    for j in range(15):
        a=j*2.4
        p=v(0,1.01+j*.032)
        blade(b,p,p+rad(a,.19-.008*j,.16),.09,['c42438','ff5946','ffbd78'],0,a,thick=.8)

def salt_b(b):
    c=['b27791','f6b0c0','fff7ea']
    skirt(b,.67,c,.23)
    for i in range(3 if b.lod else 13):
        a=i*2.4
        p=rad(a,.47 if i else 0,.02)
        h=.89 if not i else .46+.24*sin(7*i)
        q=p+rad(a,.15,h)
        r=.151 if i else .215
        sweep(b,[p-Y*.12,q-Y*r*.96,q],[r*1.41 if b.lod else r,r*(1.46 if b.lod else .96),0],
              c if i%3==1 else ['9e859f','fbe1ed','fffcf6'],3 if b.lod else 6,mat='marble')
        if not b.lod:
            pod(b,p*1.32,(.32,.19,.28),c,5,phase=a)

def frost_b(b):
    c=['15273a','22615b','70a979']
    ice=['587dad','c0e0ff','fffffa']
    skirt(b,.62,c,.39)
    p=Y*.29
    if b.lod:
        pod(b,p,(.92,.4,.85),c,4)
        pod(b,Y*.57,(.81,.24,.78),ice,5)
        for a in [1,3]: pod(b,rad(a,.66,.39),(.16,.16,.16),'ef2538',3)
        return
    cloud(b,p,(.76,.36,.72),c,2,n=9,frill=5)
    cloud(b,Y*.54,(.68,.24,.65),ice,4,n=9,frill=5)
    for i in range(9):
        a=i*2.4
        pod(b,rad(a,.75,.44+.07*sin(i*7)),(.111,.12,.111),['a01438','f92734','ff8c65'],5,roundness=.97)

def dusk_b(b):
    c=['262044','702655','df5377']
    skirt(b,.37,c)
    if not b.lod: tuft(b,.89,.54,['172340','37467b','9ca3bb'],11,.182)
    for i in range(1 if b.lod else 3):
        a=2.4*i
        p=rad(a,.4,.98-.18*i)
        r=.29-.038*i
        q=p+Y*.24-rad(a,.21)
        if b.lod:
            sweep(b,[v(),p-Y*.56,p],[.13,.4,.34],c,4)
            pod(b,p,(.35,.164,.35),'ff9826',4,.8)
            blade(b,p,q,.36,c,.15,n=3)
            continue
        sweep(b,[v(),p*.43,p-Y*.32,p-Y*.12,p],[.09,r*1.12,r*.94,r*.69,r],c,8)
        # Luminous throat inside a rolled lip.
        sweep(b,[p-Y*.23,p-Y*.04,p+Y*.027,p+Y*.032],
              [0,r*.74,r*.85,r],['f54417','ffba25','fff785','ff762c'],8,.8,plane=True)
        sweep(b,[p-rad(a,r*.8),q,q+rad(a,.33,-.016)],[.052,(.26,.075),0],
              ['962453','eb5068','ffc064'],5,axis=rad(a+pi/2))

def wraith_b(b):
    for i in range(4 if b.lod else 15):
        a=i*(pi/2 if b.lod else 2.4)
        p=rad(a,.44,-.61)
        q=rad(a+.11,.59,.99+.32*sin(i*7))
        if b.lod:
            sweep(b,[p,q,q+Y*.25],[.052,.069,0],'ffffff',3,bands=['121421','292133','ffffff'])
        else:
            sweep(b,[p,p+Y*1.12,q],[.037,.029,.019],['100f1c','261c36'],4)
            sweep(b,[q,q+Y*.13,q+rad(a,.051,.31)],[.026,.069,0],['9694aa','fffbee','ffffff'],4)
            if i%2: blade(b,p+Y*.87,q+rad(a+.54,.24,-.13),.045,'171326',.12,a)

def ember_b(b):
    c=['20142b','392032','140e1a']
    skirt(b,.21,c)
    if b.lod:
        for i in range(4): blade(b,v(),rad(i*1.57,.68,.57),.3,c,-.15,n=3)
        pod(b,Y*.41,(.28,.52,.28),heat,3,.9)
        return
    for j in range(14):
        a=j*2.4
        d=.74-j*.023
        sweep(b,[v(),rad(a,d*.65,.17),rad(a,d*.88,.52+.14*sin(j)),rad(a,d*1.18,.49+.18*cos(j*6))],
              [0,(.16,.056),(.19,.068),0],c+['c52b27'],5,axis=rad(a+pi/2))
    for i in range(9):
        a=2.4*i
        blade(b,v(),rad(a,.25,.66+.14*sin(i)),.121,heat,.15,a,.9,.74)
        pod(b,rad(a,.25,.67+.14*sin(i)),(.054,.082,.054),'ffd543',5,.9)
    pod(b,Y*.48,(.17,.49,.17),heat,7,.9,roundness=.96)

def cinder_b(b):
    skirt(b,.47,coal)
    for i in range(3):
        a=i*2.4
        r=[.44,.31,.26][i]
        p=rad(a,.4,r*.66)
        if b.lod:
            pod(b,p,(r*1.3,r*1.19,r*1.3),'815344',5)
            continue
        # Make narrow meridians in the shell itself, so light never z-fights the crust.
        V=[]; C=[]; shell=[]; fissures=[]
        for k in range(8):
            t=pi*(k/7-.5)
            for j in range(12):
                a=(j//4)*tau/3+[0,.16,.74,1.48][j%4]+i
                a+=.167*sin(15*k+8*(j//4))+.029*sin(5*j+11*k)
                V.append(p+rad(a,cos(t)*r,r*sin(t)))
                C.append(ramp(['322638','563f45','ab8267'],k/7))
        for k in range(7):
            for j in range(12):
                a=k*12+j; d=k*12+(j+1)%12
                faces=fissures if (j%4==0 and (i+j+k)%6) or (j==3 and k==4) else shell
                if k: faces.append((a,a+12,d))
                if k<6: faces.append((d,a+12,d+12))
        surfaces(b,V,shell,C,soft=.33)
        surfaces(b,V,fissures,[ramp(heat,(k//12)/7) for k in range(len(V))],.41)

def glimmer_b(b):
    skirt(b,.31,teal)
    for i in range(3 if b.lod else 6):
        a=i*2.4
        h=.73+.32*cos(3*i)
        q=rad(a,.61,h)
        if b.lod:
            sweep(b,[v(),q*.82,q],[.054,(.56,.12),0],teal,3,.52,axis=rad(a+pi/2))
            continue
        sweep(b,[v(),q*.43,q*.81,q],[.074,(.192,.08),(.45,.084),0],
              ['15254e','12628a','159baf','80e6d1'],7,.16,axis=rad(a+pi/2))
        for j in range(5):
            w=(j-2)*.172
            normal=norm(rad(a,-h,.61))
            tip=q*.83+rad(a+pi/2,w)
            sweep(b,[q*.31,q*.57+rad(a+pi/2,w*.6)+normal*.082,tip],
                  [0,(.036,.044),0],['215586','3cfff5','bcfbe4'],4,.72,axis=rad(a+pi/2))

def halcyon_b(b):
    c=['143e31','409641','92d844']
    skirt(b,.57,c,.73)
    if b.lod:
        pod(b,Y*.61,(1.52,.81,1.44),c,3,roundness=.99)
        for j in range(3): pod(b,rad(j*2.4,.84,1),(.35,.31,.35),'ff4b47',3)
        return
    cloud(b,Y*.58,(1.21,.66,1.08),c,6,frill=7)
    for j in range(5):
        a=j*2.4
        p=rad(a,.92,.98+.13*sin(j*5))
        with b.at(p,(0,90-math.degrees(a),0)):
            with b.at(r=(52,0,0)):
                flower(b,v(),.39,['a31434','ff4743','ff9466'],j,5)
                limb(b,[v(),v(.065,.37)],[.036,.02],'ffe764',4)

def titan_b(b):
    c=['0e4c42','43ac47','bced4f']
    skirt(b,.21,c)
    for i in range(1 if b.lod else 3):
        a=i*2.4
        s=1-.21*i
        p=rad(a,.27+.34*i,1.27*s)
        if b.lod: limb(b,[v(),p],[.092,.047],c)
        else: limb(b,[v(),p*.49-rad(a,.135),p],[.063,.052,.041],c,5)
        for j in range(3):
            t=a+j*tau/3
            if b.lod: blade(b,p,p+rad(t,1.07,.34),.5,c,.14,t)
            else:
                for k in [-1,1]:
                    q=p+rad(t+k*.245,s*.94,s*(.22+.12*sin(i+j*4)))
                    sweep(b,[p,(q+p)*.5+Y*.15*s,q,q+rad(t,.08*s,-.09*s)],
                          [0,(.27*s,.069*s),(.251*s,.088*s),0],c,6,axis=rad(t+pi/2))

def hollow_b(b):
    c=['234a36','559535','bfcb41']
    skirt(b,.26,c)
    if not b.lod: tuft(b,.84,.68,c,10,.13)
    for i in range(2):
        p=rad(i*2.74,.38,2.16-i*.63)
        if b.lod:
            sweep(b,[v(),p*.69,p],[.054,.215,0],['378240','d7458a','ffafd4'],4)
            continue
        limb(b,[v(),p*.43,p],[.041,.038,.019],c,4)
        for j in range(8):
            t=j*2.4
            q=p*(.5+j*.064)
            d=rad(t,.27-.013*j,-.175)
            sweep(b,[q,q+d*.47,q+d,q+d*1.07],[.04,.093,.117,0],
                  ['7d215d','e24787','ff9db0','fff1ac'],4,cap=True)

def fen_b(b):
    c=['183d37','5e973c','d7c643']
    skirt(b,.24,c)
    p=v(-.16,1.52,.11)
    if b.lod:
        sweep(b,[v(),p],[.046,.026],c,3)
        pod(b,p,(.28,.34,.28),'ffffff',4)
        for j in range(2): blade(b,v(),rad(j*3.14,.76,1.03),.31,c,.25,n=4)
        return
    tuft(b,.83,1.51,c,35,.059)
    limb(b,[v(),Y*.92,p],[.028,.027,.022],c,4)
    for j in range(7):
        a=j*2.4
        q=p+rad(a,.31-.024*j,.06+.47*(j/7)**2)
        sweep(b,[p,p*.4+q*.6+Y*.079,q],[0,(.103,.034),0],['b0d5c6','fffff2','ffffff'],5,axis=rad(a+pi/2))
    pod(b,p+Y*.086,(.077,.13,.071),'ffb125',6)

def mother_b(b):
    c=['305440','7ea54b','cfd773']
    down=['d7ab74','fff1c9','ffffff']
    skirt(b,.25,c)
    if not b.lod: tuft(b,.66,.48,c,10,.084)
    for i in range(2 if b.lod else 3):
        p=rad(i*2.4,.31,.89-i*.129)
        if b.lod:
            limb(b,[v(),p],[.036,.018],c)
            pod(b,p,(.246,.246,.246),down,4)
            continue
        limb(b,[v(),p*.56-X*.082,p],[.023,.017,.014],c,4)
        pod(b,p,(.18,.181,.18),down,8,roundness=.99)
        for j in range(11):
            a=j*2.4
            y=j/5-1
            d=rad(a,math.sqrt(1-y*y),y)
            sweep(b,[p+d*.1,p+d*.221,p+d*.242],[0,.092,0],down,3)

def plates(selected):
    """Photograph the actual GLBs. All camera distances measured on the ground."""
    import bpy, mathutils, runpy
    from PIL import Image
    sys.argv=['preview.py','--']
    cfg=runpy.run_path(str(H/'preview.py'))
    S=cfg['S']
    S.render.threads_mode='AUTO'
    S.cycles.samples=4
    S.cycles.max_bounces=0
    S.cycles.use_denoising=True
    S.render.image_settings.file_format='PNG'
    S.render.image_settings.color_mode='RGB'
    S.view_settings.look='AgX - Medium High Contrast'
    S.view_settings.exposure=.26
    for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
    def add(data):
        o=bpy.data.objects.new('stage',data)
        S.collection.objects.link(o)
        return o
    cam=add(bpy.data.cameras.new('portrait'))
    S.camera=cam
    cam.data.sensor_fit='HORIZONTAL'
    sun=add(bpy.data.lights.new('key','SUN'))
    sun.data.energy=4.6
    sun.data.angle=.085
    sun.data.color=(1,.843,.668)
    sun.rotation_euler=(.91,0,-.87)
    bpy.ops.mesh.primitive_plane_add(size=1000)
    ground=bpy.context.object
    m=bpy.data.materials.new('soil')
    m.use_nodes=True
    ground.data.materials.append(m)
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=(.134,.16,.145,1)
    bs.inputs['Roughness'].default_value=.95
    S.world.use_nodes=True
    nt=S.world.node_tree
    bg=nt.nodes['Background']
    bg.inputs[1].default_value=.73
    sky=nt.nodes.new('ShaderNodeTexCoord')
    xyz=nt.nodes.new('ShaderNodeSeparateXYZ')
    rampnode=nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(sky.outputs['Generated'],xyz.inputs[0])
    nt.links.new(xyz.outputs['Z'],rampnode.inputs[0])
    nt.links.new(rampnode.outputs[0],bg.inputs[0])
    r=rampnode.color_ramp
    r.elements[0].color=(.78,.91,1,1)
    r.elements[1].position=.74
    r.elements[1].color=(.084,.22,.54,1)
    r.elements.new(.23).color=(.32,.56,.86,1)
    def surface(mat):
        # Use the kit's baked shade as soft indirect illumination under the crowns.
        n=mat.node_tree
        b=n.nodes['Principled BSDF']
        col=b.inputs['Base Color'].links[0].from_socket
        glow=b.inputs['Emission Strength'].links[0].from_socket
        ambient=n.nodes.new('ShaderNodeMath')
        ambient.operation='ADD'
        n.links.new(glow,ambient.inputs[0])
        ambient.inputs[1].default_value=.21
        n.links.new(ambient.outputs[0],b.inputs['Emission Strength'])
        n.links.new(col,b.inputs['Emission Color'])
        return mat
    for country in selected:
        stem='fl_'+country
        folder=H.parent/'pictures'
        allobjs=[]
        def load(suffix):
            bpy.ops.import_scene.gltf(filepath=str(H.parent/'game'/'models'/(stem+suffix+'.glb')))
            obs={o.name.split('.')[0]:o for o in bpy.context.selected_objects}
            for key,o in obs.items():
                allobjs.append(o)
                o.hide_render=True
                if key not in ('mesh','far'): continue
                cfg['opt'].update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
                o.material_slots[0].material=surface(cfg['material']('s'))
            return obs
        large=load('_a')
        small=load('_b')
        A=large['mesh']; F=large['far']; B0=small['mesh']
        def points(o):
            return np.array([tuple(o.matrix_world@p.co) for p in o.data.vertices])
        def shot(objs,suffix,dist,W,Ht,angle,eye,lens=None,factor=.9):
            path=folder/(stem+'_'+suffix+'.png')
            if 'refresh' in args and suffix not in ('seven','80m_far') and not (suffix=='plant' and country in ('wraith','cinder','glimmer','mother')) and path.exists():
                return Image.open(path).convert('RGB')
            for o in allobjs: o.hide_render=o not in objs
            S.render.resolution_x=W; S.render.resolution_y=Ht
            S.render.resolution_percentage=100
            bpy.context.view_layer.update()
            ex=np.array([cos(angle),sin(angle),0])
            ez=np.array([sin(angle),-cos(angle),0])
            P=np.concatenate([points(o if o!=F else A) for o in objs])
            C=np.array([0.,0.,eye])+ez*dist
            P=P[P[:,2]>(-.62 if country=='wraith' and suffix=='plant' else -.39)]
            Q=P-C
            right=Q@ex
            depth=-Q@ez
            slope=np.arctan2(Q[:,2],depth)
            target=(slope.min()+slope.max())*.5
            cam.location=tuple(C)
            cam.rotation_euler=(pi/2+target,0,angle)
            dep=depth*cos(target)+Q[:,2]*sin(target)
            xx=right/dep
            yy=(Q[:,2]*cos(target)-depth*sin(target))/dep
            cam.data.lens=lens or factor*36/max(np.ptp(xx),np.ptp(yy)*W/Ht)
            cam.data.shift_x=(xx.min()+xx.max())*.5*cam.data.lens/36
            S.render.filepath=str(path)
            bpy.ops.render.render(write_still=True)
            print('Shot',path,flush=True)
            return Image.open(path).convert('RGB')
        a=.28 if country!='violet' else -.21
        h=points(A)[:,2].max()
        main=shot([A],'12m',12,660,650,a,2.62 if h>14 else 1.75,factor=.84)
        smallshot=shot([B0],'plant',2.76,660,540,.46,1.49 if country!='titan' else 3.44,factor=.74 if country=='wraith' else .9)
        sixty=shot([A],'60m',60,660,420,a,1.68,52 if h<15 else 41)
        near=shot([A],'80m_near',80,330,310,a,1.68,68)
        far=shot([F],'80m_far',80,330,310,a,1.68,68)
        grove=[A]
        w=max(np.ptp(points(A)[:,0]),np.ptp(points(A)[:,1]),h*.73)
        # Space grove members by projected crown centre and rotate in world space.
        center=(points(A)[:,0].min()+points(A)[:,0].max())/2
        for x,y,turn,size in [(-3,.56,.72,.87),(-2,-.27,1.53,1.02),(-1,.92,3.35,.93),
                              (1,1.04,-.61,1.12),(2,-.34,-1.28,.83),(3,.36,2.69,.97)]:
            o=A.copy()
            S.collection.objects.link(o)
            allobjs.append(o)
            o.matrix_world=mathutils.Matrix.Rotation(turn,4,'Z')@A.matrix_world
            o.scale=(size,)*3
            bpy.context.view_layer.update()
            side=points(o)[:,0]
            o.location=((x*w*.96+center)*(1+y/6)-(side.min()+side.max())/2,y*w,0)
            grove.append(o)
        group=shot(grove,'seven',w*6,1324,330,0,h*.4,factor=.95)
        board=Image.new('RGB',(1324,1298),(25,35,43))
        for im,xy in [(main,(0,0)),(smallshot,(664,0)),(sixty,(664,544)),
                      (near,(0,654)),(far,(330,654)),(group,(0,968))]:
            board.paste(im,xy)
        board.save(folder/(stem+'_plate.png'))
        for o in allobjs: bpy.data.objects.remove(o,do_unlink=True)

def study(b,name,lo,hi,angle):
    # Quick four-way silhouette sheet for sculpting. Depth sorted flat facets.
    from PIL import Image, ImageDraw
    W=380
    sheet=Image.new('RGB',(4*W,W),(149,174,185))
    for k,(a,tilt) in enumerate([(angle,.14),(angle+1.57,.26),(angle+3,.54),(angle,.14)]):
        part=b.farv if k==3 else b.k
        p,n,c,u=[np.concatenate([d[x] for d in part['s']]) for x in ['p','n','c','u2']]
        cam=rad(pi/2-a,cos(tilt),sin(tilt))
        right=rad(-a)
        pt=(p-(lo+hi)/2)@np.stack([right,np.cross(right,cam),cam]).T
        if k in (0,3):
            if k==0: scale=W*.47/np.abs(pt[:,:,:2]).max()
            s=scale
        else: s=W*.47/np.abs(pt[:,:,:2]).max()
        xy=(pt[:,:,:2]*s+W*.5)*2
        light=np.clip(n@norm(v(.53,.77,.34)),0,1)
        tint=c[:,:,:3]*(.38+light[:,:,None]*.91+u[:,:,1:]*1.47)
        colors=(np.clip(tint.mean(1),0,1)**.455*255).astype('uint8').tolist()
        im=Image.new('RGB',(W*2,W*2),(156,175,186))
        d=ImageDraw.Draw(im)
        for i in pt[:,:,2].mean(1).argsort():
            if n[i].mean(0)@cam>0 and p[i,:,1].max()>0:
                d.polygon(xy[i].reshape(-1).tolist(),tuple(colors[i]))
        sheet.paste(im.resize((W,W),Image.Resampling.LANCZOS),(k*W,0))
    sheet.save(H.parent/'pictures'/(name+'_study.png'))

countries="violet ochre salt frost dusk wraith ember cinder glimmer halcyon titan hollow fen mother".split()

def build(country,small):
    f=globals().get(country+('_b' if small else ''))
    assert f is not None
    name='fl_'+country+('_b' if small else '_a')
    b=B(157)
    b.lod=b.imp_=False;b.land=country if not small else ''
    f(b)
    b.lod=True
    with b.far(): f(b)
    def data(d):
        P=np.concatenate([t['p'] for t in d['s']])
        return len(P),P.min((0,1)),P.max((0,1))
    near,lo,hi=data(b.k)
    far,lf,hf=data(b.farv)
    print(name, 'near',near,'far',far,'W H D',np.round([hi[0]-lo[0],hi[1],hi[2]-lo[2]],2),flush=True)
    assert max(lo[1],lf[1])<=-.6 and len(b.col)==(0 if small else 1),name
    assert all(np.isfinite(t['p']).all() for d in (b.k,b.farv) for t in d['s'])
    if 'study' in args:
        study(b,name,lo,hi,float(args[-1]))
    else:
        assert near<=(2600 if small else 32000) and far<=(80 if small else 460),name
        if not small and country not in LEAF:
            b.impv=crude(b,6 if country=='salt' else 4)
            if country=='wraith':
                for d in b.impv['s']: d['c'][...,:3]*=.42
        elif not small:
            b.imp_=True
            with b.imp(): f(b)
            H_=max(np.ptp(d['p'][:,:,1]) for d in b.impv['s']);b.impv['s']=[d for d in b.impv['s'] if np.linalg.norm(np.ptp(d['p'].reshape(-1,3),axis=0))>H_*.55][:6]
        b.save(name,hi[1]*.14,18)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    selected=[x for x in countries if x in args] or countries
    if 'plates' in args:
        plates(selected)
        selected=[]
    for country in selected:
        for small in (False,): build(country,small)


"""Second regional flora set. Run in background Blender. See NOTES.md."""
# Optional arguments after -- include country names, trees or small, or one of
# study ANGLE (radians), plates, index, audit and notes.
import sys, random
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
MEAN={'forest':(0.068,0.045,0.023),'junglebark':(.152,.132,.089),'bark':(.095,.073,.05),'palebark':(.60,.60,.60)}
def surfaces(b,V,F,C,e=0,mat='paint',soft=0):
    if mat=='wood': # trunks, boughs and roots: rough bark when dark, pale fibre when light
        C=np.array(C);mat='palebark' if np.median(C.mean(1))>.13 else 'junglebark'
        if not far: soft=max(soft,.8)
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
    if mat=='wood' and not plane and len(P)>2 and not far: # no elbow is a corner: a smooth line through the stations, and ridges in the bark of whatever is thick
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
    if mat=='wood' and stage=='near' and n>=6: # looked at from arm's length: between the ridges as they stand, a curve instead of a flat
        big=max(r if np.isscalar(r) else max(r) for r in R);sub=3 if big>.55 else 2 if big>.16 else 1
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
    return np.array(V)[np.array(rings)[:,::sub]]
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


Z=v(0,0,1)
countries='golden thorn bell high storm fjord silver copper bone lion amber blossom crown iron jade grey fold last'.split()
heights=[15,26,11,6,19,23,17,8,9,17,20,9,21,7,27,14,11,18]

def pal(s):
    return [hexc(i) for i in s.split()]
def box(w,h,x=0,z=0,d=None):
    if not far: b.colbox((x,h*.5-.3,z),(w,h+.6,d or w))
def point(p):
    return np.array(p,float)
def shoot(P,R,c=None,n=5,keep='',split=0,twist=.16,cap=False,flat=False):
    """A branch with selected stations surviving at distance. Split ridges have deep shadow valleys."""
    P=np.array(P,float)
    stuff='wood' if c is None or c is wood else 'paint'
    if c is None: c=wood
    if far:
        if not keep:return
        k=list(map(int,keep))
        P=P[k]
        R=[R[j]*(1.04 if flat else 1.31) for j in k]
        R[-1]=0
        n=3
        split=0
    return sweep(b,P,R,c,n,ribs=split,jitter=.09 if not far else 0,twist=twist if not far else .07,
          soft=.46 if split else .27,cap=cap,plane=flat,mat=stuff)
def trunk(P,R,keep,n=16,tw=.26):
    rings=shoot(P,R,wood,n,keep,.23,tw,True,True)
    if far:return
    # Splintered lips along the crests of the flutes
    for i in range(n//2):
        a=tau*2*i/n
        j=i%(len(P)-2)
        k=min(j+3,len(P)-1)
        path=[point(P[t])+rad(a+tw*t,R[t]*.91) for t in range(j,k+1)]
        shoot(path,[R[t]*([.08,.18,.13,.03][t-j]) for t in range(j,k+1)],
              [wood[0],wood[1]*1.22,wood[-1]],4,cap=True)
    return rings
def roots(r,h,count=7,reach=3,offset=0):
    if far:
        sweep(b,[v(0,-.055),v(0,h*.48)],[r*min(reach*.86,3.14),0],wood,5,plane=True,mat='wood')
        return
    for j in range(count):
        a=offset+j*tau/count+.18*sin(11*j)
        d=r*reach*(1+.23*cos(j*31.86))
        shoot([rad(a,r*.35,h*(.87+.26*cos(13*j))),rad(a-.14,.91*r,h*.26),
               rad(a+.22,d*.65,.04*r*(1+4*sin(j*9))),rad(a+.28,d,-.28),rad(a+.48,d*1.08,-.68)],
              [r*.22,r*.48,r*.31,r*.16,0],wood,5,split=.14)
def spur(p,d,w,c=None,keep='',sign=1):
    """Dry fractured bough ending in two or three claw tips."""
    p=point(p);d=point(d)
    side=norm(np.cross(d,Y)+Z*.08)*np.linalg.norm(d)*sign
    u=p+d*.39+side*.09-Y*w*.6
    t=p+d*.79+Y*w*.48
    shoot([p,u,t,p+d],[w,w*.69,w*.34,0],c,5,keep)
    if not far:
        shoot([u,u+d*.21+side*.19+Y*w*1.5,u+d*.31+side*.34+Y*w*1.4],[w*.52,w*.28,0],c,4)
        shoot([t,t+d*.11-side*.12+Y*w*1.7],[w*.32,0],c,4)

# country -> (which leaf, how large, how many to the square metre)
LEAF={'golden':('broad',1.9,1.15),'bell':('broad',1.35,2.1),'high':('broad',.95,3.4),'copper':('broad',1.05,3.),'silver':('broad',1.5,2.3),'lion':('broad',1.5,2.),'amber':('broad',2.4,.72),
      'blossom':('bloom',1.75,2.2),'crown':('broad',2.7,.68),'jade':('broad',3.2,.48),'grey':('broad',1.3,2.2),'fold':('broad',2.1,.9),'last':('broad',1.8,1.35)}
TWO=dict(broad=.40,bigleaf=.40,bloom=.42,pine=.40) # how bright each leaf picture is by itself
def heart(b,p,x,y,z,seed,C,cell,two,n=9):
    """the shade inside a crown: dark sprays crossing each other, so that wherever the coat is thin one sees more leaves, not a lump"""
    q=np.random.default_rng(int(seed*53)+11)
    for j in range(n):
        d=norm(q.normal(size=3)*v(1,.7,1));o=p+d*v(x,y,z)*.26+v(0,y*.08);nn=norm(d+q.normal(size=3)*.5);sd=norm(np.cross(nn,Y)+q.normal(size=3)*.2);up=norm(np.cross(sd,nn));w=min(x,z)*(.95+.35*q.random())
        b.card(o-up*w*.5,up,sd,w,min(w,y*1.5+.3*w),cell,np.clip(ramp(C,.15+.3*q.random())*(.34+.16*q.random())/two,0,1),norm(d+Y*.5),.42,-.35)
def coat(p,x,h,z,seed,C,cell,size,dens,lo,hi,tilt=0,drift=0,face=.45):
    """a coat of real leaves over a dark heart, lighter towards the sun, ragged at the hem"""
    q=np.random.default_rng(int(seed*31)+5);num=int(np.clip(dens*(x*z+1.6*h*(x+z)),lo,hi))
    low=max(4,num//6) if stage=='near' else 0 # the last few hang close under the heart, where one looks up into it
    for j in range(num+low):
        t=1-1.86*(j+.5)/num if j<num else -.30-.5*(j-num)/low;a=j*2.39996+seed;r=(1-min(1,t*t))**.5
        d=v(r*cos(a),t,r*sin(a));k=(1+.16*q.normal())*(.60 if j%3==1 else 1.)
        if j>=num: k=.5
        o=p+v(d[0]*x*.96*k+drift*t,h*(d[1]*.92 if t>0 else d[1]*.72)+tilt*d[0],d[2]*z*.96*k)
        nn=norm(d*v(.8,1.,.8)+Y*face);sd=norm(np.cross(nn+q.normal(size=3)*.45,Y)+q.normal(size=3)*.25);up=norm(np.cross(sd,nn)+q.normal(size=3)*.45)
        if up[1]>.2 and d[1]<.3: up=-up
        w=size*(.75+.6*q.random())*min(1.2,.6+.16*x);tint=np.clip(ramp(C,.48+.5*t+q.normal()*.14)*(.78+.46*q.random())/TWO[cell],0,1)
        b.card(o-up*w*.5,up,sd,w,w,cell,tint,nn,float(np.clip(.52+.42*d[1]+.28*r,.33,1))*(.6 if j%3==1 else 1.),-.35)
def plate(p,x,h,z,seed,n=6,fill=7,tilt=0,drift=0,gain=1):
    """a pad of the crown: the heart is solid, so that no sky shows through, and all that is seen of it is leaf"""
    p=point(p);C=[np.array(t)*gain for t in leaf];C=[(t.mean()+(t-t.mean())*.86)*.92 for t in C]
    cell,size,dens=LEAF[land]
    if stage=='imp': # two leaves for a whole pad: one lying, one standing
        a=seed*2.4;u=rad(a);t=ramp(C,.62)*.95/TWO[cell];s=ramp(C,.35)*.9/TWO[cell];w=2.5*(x*z)**.5
        b.card(p+v(drift*.4,h*.45)-u*w*.5,u,rad(a+pi/2),w,w,cell,np.clip(t,0,1),v(.1*cos(a),1,.1*sin(a)),1.,.1);b.card(p-Y*h*1.15,Y,rad(a+.8),w*1.05,h*2.6,cell,np.clip(s,0,1),norm(rad(a-.77)*.5+Y),.75,.1);return
    dk=[ramp(C,u)*(.17 if not far else .5) for u in (0,.35,.7)]
    sweep(b,[p+v(t*drift,t*h) for t in ((-.30,-.1,.24,.42,.56) if not far else (-.4,.2,.74))],[0,(x*.18,z*.18),(x*.24,z*.24),(x*.14,z*.14),0] if not far else [0,(x*.5,z*.5),0],dk,7 if not far else 4,phase=seed,twist=.12,jitter=.13 if not far else .2,plane=True,soft=1. if not far else .6,mat='forest')
    if stage in('near','mid'): heart(b,p+v(0,h*.12),x,h,z,seed,C,cell,TWO[cell],9 if stage=='near' else 6)
    if stage=='near': coat(p,x,h,z,seed,C,cell,size,dens,12,96,tilt,drift)
    elif stage=='mid': coat(p,x,h,z,seed,C,cell,size*1.5,dens*.42,8,42,tilt,drift)
    else: coat(p,x,h,z,seed,C,cell,max(size*2.1,x*.72),dens*.16,5,12,tilt,drift,.6)
def plate_(p,x,h,z,seed,n=6,fill=7,tilt=0,drift=0,gain=1):
    """Layer a broken-edged skirt of leaf fans around an opaque heart."""
    p=point(p)
    rng=random.Random(751*seed+87)
    U=rng.uniform
    C=[t*gain for t in leaf]
    ph=U(0,tau)
    def vec(a,r,t):
        return v(x*r*cos(a)+drift*t,h*t+tilt*r*cos(a),z*r*sin(a))
    if far:
        if n:
            # Flanks biased toward the outside of the canopy for a close match from below.
            V=[p+vec(0,0,-.94),p+vec(0,0,1.11)]
            K=[C[0],C[-1]]
            F=[]
            for j in range(n):
                a=ph+j*tau/n
                V.append(p+vec(a,(1.32 if n<=4 else 1.18)+.11*cos(11*a),.015+.33*sin(7*a)))
                K.append(mix(C[1],'d8912e',.1) if land=='last' else ramp(C,.51)*.97)
                k=2+(j+1)%n
                F.extend([(0,j+2,k),(1,k,j+2)])
            surfaces(b,V,F,K,soft=.39)
        return
    def slab(o,sz,dy,rise,phase,m,tint,main):
        A=[o+vec(0,0,-dy*.67),o+vec(phase+.6,sz*.18,dy*.86)]
        D=[tint[0],tint[-1]]
        F=[]
        for j in range(m):
            a=phase+j*tau/m
            s=sz*U(.79,1.12)
            t=rise*cos(a-phase)+dy*U(-.19,.1)
            A.append(o+vec(a,s,t))
            D.append(tint[1]*U(.68,1.02))
            k=2+(j+1)%m
            if main:
                F.extend([(0,j+2,k),(1,m+k,m+j+2),(j+2,m+j+2,k),(k,m+j+2,m+k)])
            else:F.extend([(0,j+2,k),(1,k,j+2)])
        if main:
            for j in range(m):
                a=phase+(j+.31)*tau/m
                A.append(o+vec(a,sz*U(.62,.95),dy*U(.33,.65)))
                D.append(ramp(tint,.79)*U(.71,1.17))
        surfaces(b,A,F,D,soft=.14)
    slab(p,.87,1.03,.05,ph,10,C,True)
    for j in range(fill):
        a=ph+j*2.39996
        t=U(-.32,.41)
        r=U(.53,.78)
        o=p+vec(a,r,t)
        sub=[ramp(C,u)*U(.87,1.13) for u in (.04,.52+t*.34,.9+t*.24)]
        slab(o,U(.35,.55),U(.43,.85),U(-.26,.11),a,6,sub,False)
        # Slightly parted, folded tips interrupt the outer edge.
        for l in range(2):
            q=o+vec(a+.43*l,U(.47,.69),U(-.49,.05))
            blade(b,o-Y*h*.06,q,min(x,z)*U(.09,.18),sub,.14*h,n=3,thick=.49)
def forest(w,c):
    global wood,leaf
    wood,leaf=pal(w),pal(c)

def golden():
    forest('302126 63402e 976447','60421e b38734 eaca6a')
    box(1.96,5)
    trunk([(0,-.65,0),(0,.5,0),(.34,2,-.05),(.1,3.5,.1),(-.66,5,-.2),(-1.4,7.4,-.4),(-1,9.6,-.7)],[1.78,1.44,1.19,1.29,.92,.7,.39],'036')
    roots(1.24,3.3,8)
    shoot([(.3,2,0),(1.14,4,.25),(1.75,5.3,.38),(1.9,7.9,.1),(3,10,0)],[.7,.84,.77,.58,.36],wood,10,'024',.15)
    for i in range(5):
        a=i*.63
        shoot([(.2,3.45,1.1-i*.23),(-.17,4.65,1.05-i*.21),(.19*cos(i*4),5.56+1.34*sin(a),.93-i*.17)],[.39,.24,0],pal('241924 412121 e8b269'),5)
    for i,(x,y,z,w,h) in enumerate([(-5.8,8,1,3.1,2),(-4.2,10.5,-2,4,2.6),(-1.6,12.8,-.8,4.2,2.6),
        (-2.3,10.3,3.3,3.3,2.1),(2.4,11.9,1,3.7,2.5),(5.8,9.65,.5,3.4,2.63),(4.2,8.5,-3.4,3.3,2.2),(.6,9,-4,3.8,2.4),(2.7,8,3.5,3.3,2.1)]):
        s=1 if x>0 else -1
        p=v(s*1.42+.24,6.6 if y>10 else 5.2,.12*s)
        q=v(x,y,z); u=p+(q-p)*.54+v(.63*s,-.63,.46*cos(i))
        shoot([p,u,q-Y*.56,q+Y*.6],[.55,.39,.22,0],wood,6,'02' if i in (0,5,7,8) else '',.09)
        if i%2: spur(u,(s*1.5,2,-.9),.23)
        plate(q,w,h,w*.81,i,5,4,gain=.82+.055*(y-8))
    spur((-.6,6,-.31) if far else (-1.3,6,.1),(-4.2,-.82,1.6),.4,keep='03')

def bell():
    forest('584944 b4a794 f5e4bf','243735 567053 a1ae69')
    box(1.44,3,.19)
    P=[(0,-.65,0),(0,.36,0),(-.44,1.6,.1),(.45,3.5,-.3),(1.93,4.6,-.5),(2.56,6.82,0),(4.6,8.8,-.1),(6,10,-1)]
    trunk(P,[1.32,1,.96,.84,.74,.61,.42,.15],'02467')
    roots(.92,2.6,7,3.6)
    for i,(x,y,z,w,h) in enumerate([(4.5,9.6,-.4,3.6,1.55),(7.9,8.4,-1.7,3.8,1.68),(6.6,7.1,2,3.7,1.24),(9,5.4,1.2,3.2,1.05),(4.2,6,-2.86,2.98,1.5),(1.7,8.6,1.48,2.7,1.4)]):
        p=point(P[[5,5,4,3,3,4][i]])
        q=v(x,y,z)
        u=p+(q-p)*.44+v(-.4,1.03,.37)
        shoot([p,u,q-X*1.24,q],[.44,.33,.18,0],wood,7,'013' if i in (3,4,5) else '03',.12)
        spur(u,(2.76,.9,-.78),.22)
        plate(q,w,h,2.14,i,5,6,-.51,.63)
    for i in range(6):
        p=point(P[3+i%3])
        spur(p,(-1.92-.48*i,2.17+.26*i,2.1*sin(i*4)),.27,keep='03' if i<3 else '')


def thorn(): conifer(0)
def fjord(): conifer(1)
def storm(): conifer(2)
def conifer(k):
    w,c,Ht,lean,r,base,layers=[ # wood, needles, height, lean, girth, first bough, whorls
      ('19161d 44312a 705240','101d25 263d32 687042',26,.85,.86,8.8,9),
      ('29232a 5c4231 867259','172729 2d5042 809452',23,-5.7,1.07,6.7,7),
      ('100f19 221e29 423443','11141f 293340 566066',19,1.98,.98,13.84,4)][k]
    forest(w,c)
    def center(y):
        t=max(y,0)/Ht
        return v(t*lean+.28*sin(t*9),y,.31*sin(t*7))
    P=[center(y) for y in [-.66,.52,2.5,5.2,7.6,10,12.75,15,Ht-.4]]
    R=[r*g for g in (1.69,1.28,1,.93,.83,.74,.63,.48,.09)]
    box(1.52*r,5,.1*lean)
    roots(r,3.8,7,3.81)
    trunk(P,R,'0468',14,.21)
    if k==2:
        silver=pal('635d60 eae9dc acc0d0')
        # Exposed cambium winds round the charred stem.
        C=[];D=[]
        for i in range(37):
            t=i/36*7.75
            j=int(t);f=t-j
            o=P[j]*(1-f)+P[j+1]*f
            a=1.1+i*.37+.16*sin(i*19)
            C.append(o+rad(a,1.045*(R[j]*(1-f)+R[j+1]*f)))
            D.append(.13+.09*sin(i*2.5))
        if far:
            for i in range(2,32,3):shoot([C[i],C[i+3]],[.17,0],silver,3,'01')
        else:
            shoot(C,D,silver,5)
            for j in range(4,34,5):
                spur(C[j],C[j+2]-C[j]+Y*.79,.09,silver)
    for i in range([10,7,13][k]):
        y=2.76+i*(base-1.7)/[10,7,13][k]
        a=i*2.38
        l=(2.3+1.13*sin(i*4.4)+i*.11)
        spur(center(y),rad(a,l,(-1.2 if k<2 else 1.45)+sin(7*i)),.19+.085*cos(i*2),
              keep='03' if i%3==0 or k==2 else '')
    for i in range(layers):
        t=i/(layers-1)
        y=base+(Ht-base-1.14)*t
        w=([4.68,5.46,4.1][k]*(1-t*.76))*(1+.13*cos(14*i))
        m=([7,7,6][k]-int(t*2))
        o=center(y)
        drop=min(2.18,w*[.56,.45,.29][k])
        if stage=='imp': continue
        if stage!='gem':
            nb={'near':3.1,'mid':1.5,'far':.75}[stage];q=np.random.default_rng(i*7+k);T=[min(1,.62+t*.38)*g*.72 for g in leaf]
            sweep(b,[o-Y*(.5+drop*.4),o+Y*min(1.9,w*.8)],[w*.42,0],[leaf[0]*.45,leaf[1]*.45],5 if not far else 3,plane=True,soft=.6)
            for j in range(max(3,int(m*nb))):
                a=j*2.39996+2.31*i;d=rad(a);ln=w*(.78+.42*q.random())*({'near':1.,'mid':1.12,'far':1.3}[stage]);y=q.random()
                dr=-(drop/max(w,.1))*(.75+.5*q.random())-.05;roll=q.normal()*.38;sd=norm(rad(a+pi/2)*cos(roll)+Y*sin(roll))
                c=np.clip(ramp(T,.25+.55*y+.2*q.normal())*(.8+.4*q.random())/TWO['pine'],0,1)
                b.card(o+Y*(1.5*y*min(1.,w*.35)-.35)-d*.1,norm(d+Y*dr*.55),sd,max(ln*{'near':.78,'mid':1.05,'far':1.5}[stage],.6),max(ln,.7),'pine',c,norm(d*.85+Y*.75),float(np.clip(.42+.38*y+.2*t,.3,1)),.3,.5,2 if stage=='near' else 1)
            if k==1 and i<5 and stage=='near': # beards of moss
                for j in range(5): a=j*1.3+i;b.card(o+rad(a,w*.7)-Y*drop*.5,v(0,-1),rad(a+1),1.1,2.6+q.random()*1.6,'vine',np.clip(hexc('5c6248')/.36,0,1),rad(a,1,.7),.8,.4,seg=2)
            continue
        if far:
            n=6 if k==2 else 5
            if k==0 and i<7:n=6
            V=[o-Y*(.64+drop*.57),o+Y*min(2.14,w)]
            D=[leaf[0],leaf[2]*.75]
            F=[]
            for j in range(n):
                a=j*tau/n+i*2.31
                V.append(o+rad(a,w*(.99+.18*cos(9.37*a)),-drop+.37*min(drop,2)*cos(a*8.6)))
                D.append(leaf[1]*(.93+.38*sin(a*4.29)))
                F.extend([(0,2+j,2+(j+1)%n),(1,2+(j+1)%n,2+j)])
            surfaces(b,V,F,D,soft=.23)
            if k==1 and i<4:
                for pt in V[2:5]:
                    shoot([pt*.88+o*.12,pt-Y*(2.95-i*.34)],[.23,0],'898f72',3,'01')
            continue
        for j in range(m):
            a=tau*j/m+2.31*i
            d=rad(a);u=rad(a+pi/2)
            size=w*(.93+.22*sin(a*4.28+i*5.3))*(.42 if (i*5+j)%8==3 else 1)
            e=o+d*size-Y*drop*(1+.29*sin(a*14))
            C=[g*(.81+.22*sin(a*7)+t*.19) for g in leaf]
            # Shoulder, leading ridge and a broken fan of needles
            h=min(1.39,w*.62)
            s=size*.395
            V=[o+Y*h*.72,o-Y*.63,h*Y*.49+o+d*size*.43,e,
               o+d*size*.47+u*s-Y*.27,o+d*size*.56-u*s-Y*.47,o+d*size*.68-Y*(drop*.66+.31)]
            F=[(0,4,2),(2,4,3),(0,2,5),(2,3,5),(0,1,4),(0,5,1),(4,1,6),(6,1,5),(3,4,6),(5,3,6)]
            surfaces(b,V,F,[C[1],C[0],C[2],C[1],C[1],C[1]*.72,C[0]])
            for sign in (-1,1):
                blade(b,o+d*.15,e-d*size*.09+u*sign*s*.83-Y*(.26+.27*sin(8*a)),s*.54,C,h*.22,a,n=3,thick=.58)
            if (j+3*i)%3==1:
                blade(b,o+d*size*.44,e+u*s*.39-Y*.49,s*.32,[C[0],C[1]*1.5,C[2]],.27,a,n=3)
            if k==1 and i<5 and (j+i)%3!=1:
                for l in range(2):
                    p=o+(e-o)*(.66+l*.21)
                    q=p-Y*(3.37+.93*cos(13*a+l*8)-.22*i)+X*.12
                    shoot([p,(p+q)*.5-X*.19,q],[.23,.16,0],pal('333a28 5c6248 7c7e62'),3)
    if stage=='imp':
        for a in (0,1.05,2.1): b.card(v(lean*.6,base-3.2),norm(v(lean*.35,Ht)),rad(a),[9.6,11.2,8.6][k],Ht-base+4.,'pine',np.clip(leaf[1]*.9/TWO['pine'],0,1),norm(rad(a)*.5+Y),.8,.1)
    if stage in('near','mid'):
        for q_ in (X,v(0,0,1)): b.card(center(Ht-2.6),Y,q_,1.3,2.9,'pine',np.clip(leaf[1]/.4,0,1),v(.2,1,.2),1.,.3)
    if stage=='gem_':
        for j in range(6):
            blade(b,center(Ht-1.66),center(Ht)+rad(j, .52,.5*cos(j*3)),.46,leaf,.24,j,n=4,thick=.68)


def high(): wrung(True)
def copper(): wrung(False)
def wrung(dead):
    if dead: forest('524948 b0a496 ece1c5','162325 375145 818251')
    else: forest('30241e 6e4630 a0714c','16282a 34524a 7c8c68')
    P=[(0,-.69,0),(0,.25,0),(.49,1.33,.26),(-.16,2.45,.38),(-1.03,3.13,-.1),(-1.24,4.18,-.51),(-.69,5,-.34),(-.94,5.92,-.39)]
    R=[1.36,1.08,.76,.84,.7,.48,.33,.09]
    box(1.51,2.72,.12)
    roots(.99,2.42,7,3.6)
    trunk(P,R,'02457',14,.4)
    if not far:
        for j in range(5):
            C=[point(p)+rad(tau*j/5+i*.64,r*.81) for i,(p,r) in enumerate(zip(P,R))]
            shoot(C,[r*(.29+.09*sin(i*7)) for i,r in enumerate(R)],wood if dead or j<2 else pal('372023 612e1f 9e4d24'),6,split=.12,cap=True)
    branches=[(3,(2.1,3.28,.3),(2.73,4.68,.24)),(4,(-3,3.4,.03),(-3.8,4.8,1.1)),(2,(1.12,2.5,-1.6),(2.85,3.6,-2.23)),
            (3,(-.47,3.35,1.91),(.6,4.7,2.2)),(5,(-1.84,5.1,-1.34),(-1.53,5.94,-2))]
    for j,(i,m,q) in enumerate(branches):
        p=point(P[i]);u=point(m);e=point(q)
        t=(p+u)*.5+v(.29,-.44,.18)
        shoot([p,t,u,(u+e)*.5-X*.36,e],[.42,.34,.29,.15,0],wood,7,'024' if dead or j<4 else '',.14)
        spur(u,((-.95 if j%2 else 1.2),.67+.24*j,-.56),.21,keep='03' if dead else '')
        spur(t,(.22,1.18,.53),.18)
    if dead:
        for i in range(7):
            a=i*2.4
            spur(point(P[5+i%2]),rad(a,1+i*.19,1.08+.54*sin(i*3)),.19,keep='03')
        crowns=[(2.68,4.39,.3,1.4,.95),(3.95,3.79,-.18,1.44,.68),(1.88,4.84,.3,1.21,.83)]
    else:
        crowns=[(-3.9,4.8,1.16,2,1.4),(3.18,4.64,.26,1.79,1.35),(2.39,3.95,-2.15,1.99,1.49),
                (.35,4.95,2.37,1.62,1.49),(-.93,6.7,-.78,1.94,1.73),(-2.36,5.55,-2.11,1.61,1.45)]
    for i,(x,y,z,r,h) in enumerate(crowns):
        plate((x,y,z),r,h,r*.83,i,5,4 if not dead else 5,.21*cos(i))

def bone(): dry(False)
def iron(): dry(True)
def dry(black):
    if black:forest('191622 32242b 635051','322631 5f4340 c69956')
    else:forest('817061 dcc6a0 fff2cf','342324 86613c d7a05a')
    P=[(0,-.69,0),(0,.35,0),(.36,1.48,-.14),(.26,2.2,.13),(-.57,3.18,0),(-.86,4.87,-.23),(-.26,6.39,0)]
    box(1.17,3.3)
    trunk(P,[1.12,.83,.78,.64,.62,.48,.22],'03456',14)
    roots(.78,2,6)
    for i,(x,y,z) in enumerate([(-5.7,5.83,.83),(5.5,5.14,-.13),(-4.4,7.69,-2.74),(3.71,7.89,2.25),(.15,8.31,-.15),(-2.6,6.21,3.55),(1.6,6,-4.1)]):
        if black:
            x,y,z=[(-6.6,3.24,.41),(3.9,4.12,.36),(-4.9,5.44,-1.59),(1.8,5.95,1.6),(-2.44,7,-.08),(-3.8,3.11,2.61),(1.27,3.7,-3.1)][i]
        p=point(P[[4,3,5,4,5,4,3][i]])
        q=v(x,y,z);d=norm(v(x,0,z));u=np.cross(d,Y)
        t=p+(q-p)*.37+Y*.82
        m=p+(q-p)*.72+u*.38
        end=q+d*1.03+Y*(.41 if not black else -1.23)
        shoot([p,t,m,q,end],[.46,.38,.24,.13,0],wood,7,'0124' if i<2 else '024',.17)
        for j,a in enumerate([t,m,q]):
            e=d*(1.36-j*.15)+u*(-1)**j*(2-j*.19)+Y*(1.71-.5*j)
            if black:e[1]+=1.31*sin(i*4+j)-.73
            spur(a,e,.21-j*.044,keep='03' if j==1 or (i<2 and j==0 and not black) else '')
            for k in range(3):
                o=a+([m,q,end][j]-a)*(.08+k*.24)
                shoot([o,o+u*(-1)**k*.24+d*(.2*sin(k*5+i))+Y*(.4+.13*k)],[.086,0],'211c24' if not black else '221b23',4)
        if black and i in (0,1,3,5,6):
            cloth=pal(['471923 a73227 e57845','222237 556477 acaba3','5c402a c29355 f5ca89'][i%3])
            anchor=m if i!=3 else q
            L=2.05+.51*cos(i*10.2)
            if far:
                shoot([anchor,anchor+v(.61,-L,.23)],[.48,0],cloth,3,'01')
            else:
                pod(b,anchor,(.34,.34,.29),cloth,6,roundness=1)
                for j in (-1,1):
                    f=anchor+d*.11*j
                    sweep(b,[f,f+v(.19,-.46,.16),f+v(.38,-L*.69,.33),f+v(.73,-L+.39*j,.15)],
                          [(.19,.08),(.24,.05),(.19,.04),0],cloth,4,axis=X,mat='fabric',twist=.37)
        if not black and i==1:
            o=m-Y*.89
            if not far:
                shoot([m,o],[.17,.14],leaf,6)
                pod(b,o,(.59,.82,.62),leaf,9,roundness=.93)
                pod(b,o+Z*.51-Y*.17,(.29,.29,.18),'251822',7)
                for j in range(11):
                    a=j*2.4
                    blade(b,o+rad(a,.55,.18),o+rad(a,.4,-.91),.097,leaf,.05,a)
            else: pod(b,m-Y*.65,(.78,1,.69),leaf,4)


def silver():
    forest('655348 e0dbca fff6da','645129 af8935 e2cb73')
    roots(.98,1.95)
    box(1.46,3.2)
    for i,(x,y,z) in enumerate([(-4,13,1.37),(.37,15.6,-2),(3.45,11.5,.94)]):
        q=v(x,y,z)
        P=[v(0,-.68),q*.12+v(.16,-.96,.23),q*.43+v(.11,.23,-.31),q*.71+v(-.23,-.64,.24),q]
        R=[.73,.61,.4,.3,.13]
        rings=shoot(P,R,wood,9,'024',.07)
        if not far:
            for j in range(24):
                u=1.04+((j*.479+i*.274)%2.64)
                k=int(u);t=u-k
                p=P[k]*(1-t)+P[k+1]*t
                r=R[k]*(1-t)+R[k+1]*t
                l=(4*j+2*i)%9
                a=tau*l/9+.16*u
                strip=rings[k]*(1-t)+rings[k+1]*t
                m=strip[l]+rad(a,.019)
                left=strip[l]*.55+strip[l-1]*.45+rad(a-.3,.03)
                right=strip[l]*.55+strip[(l+1)%9]*.45+rad(a+.3,.03)
                w=r*(.13+.07*sin(j*4.36))
                surfaces(b,[left,m+Y*w,m-Y*w*.46,right],[(0,1,2),(2,1,3)],pal('69534b 221b21 31252a 604f4a'))
                if j%4==0:
                    blade(b,m-rad(a,.052),m+rad(a-.57,r*.56,-.28),r*.49,
                          pal('554236 b3a184 fff3dc'),.18,a,n=3)
        for j in range(3):
            a=j*2.37+i*1.32
            p=P[3-j//2]
            o=q+rad(a,1.86 if j else .41,-j*2.22)
            m=p*.38+o*.62-Y*.89
            shoot([p,m,o],[.22,.14,0],wood,5,'02' if j else '')
            spur(m,rad(a+1,1.46,1.77),.105)
            plate(o,2.16-j*.16,2.44-j*.44,1.83,i*4+j,5,4,-.34,.4*cos(a),1.07-j*.15)

def lion():
    forest('3a2c22 765c44 ac8e6a','373423 697234 b2aa51')
    box(4.57,10)
    P=[(0,-.65,0),(0,.19,0),(-.09,2.41,-.27),(.2,5.12,-.3),(.48,8,.13),(.32,10.1,0),(.42,11.62,0),(.69,13,0)]
    R=[3.81,3.45,2.98,2.97,2.57,2.33,1.97,.86]
    roots(2.53,3.1,8,2.27)
    if far:
        sweep(b,[P[j] for j in (0,3,5,7)],[3.42,2.86,2.08,0],wood,6,plane=True)
    else:
        bark=trunk(P,R,'',18,.095)
        # Lay ragged gouges directly on the swept triangles. The inner seam is dark,
        # with exposed pale fibres catching the light on one side.
        def on_bark(level,j,s):
            i=int(level)
            t=level-i
            a,d=bark[i,j],bark[i,j+1]
            q,w=bark[i+1,j],bark[i+1,j+1]
            if s+t<1:return a*(1-s-t)+q*t+d*s
            return q*(1-s)+w*(t+s-1)+d*(1-t)
        for j in range(18):
            if j in (7,14):continue
            a=j*tau/18
            bottom=1.38+.49*(1+sin(a*11))
            length=.68+.39*(1+sin(j*4.7))
            V=[];F=[];D=[]
            for i in range(5):
                t=i*.25
                mid=.49+.25*cos(j*3.1+t*3.3)
                gap=.009+.135*sin(t*pi)*(.8+.26*cos(i*j))
                for k in range(3):
                    V.append(on_bark(bottom+t*length,j-1,mid+gap*(k-1))+rad(a+.11,.049 if k==1 else .021))
                D+=pal('682918 361c1e f3ae66')
                if i:
                    h=(i-1)*3
                    F.extend([(h,h+3,h+1),(h+1,h+3,h+4),(h+1,h+4,h+2),(h+2,h+4,h+5)])
            surfaces(b,V,F,D)
    for j in range(8):
        a=j*2.4
        p=point(P[5+j%2])
        q=p+rad(a,4.36+1.02*sin(17*j),4.65+.7*cos(j*9)-j%2)
        m=q-rad(a,1.12,2.42)
        shoot([p,p+rad(a,2,1.2),m,q],[1.15,.77,.54,.14],wood,6,'03',.13)
        spur(m,rad(a+.92,1.93,2.28),.32)
        if j!=6:plate(q,2.68,1.02,2.25,j,5,3,.1)
    plate((0,16.3,0),3.82,1.05,3.52,11,4,4)

def amber():
    forest('2a2220 54443a 8a7258','4c141a a03018 e08a2c')
    roots(1.69,3.74,8,2.76)
    box(2.81,5.6)
    for j in range(4):
        a=j*1.57+.53
        h=[14,11.4,16.55,13][j]
        P=[v(0,-.67),rad(a,.73,1.3),rad(a-.23,1.27,4.46),rad(a+.12,2.48,7.46),
            rad(a-.22,3.69,h*.78),rad(a,3.45,h)]
        shoot(P,[1.58,1.04,.94,.69,.53,.21],wood,9,'035',.19,.24)
        for k in range(3):
            q=[P[-1],rad(a+.36,6.61,h-3.16),rad(a-.56,6.22,h-2.11)][k]
            p=P[3] if h>12 else P[2]
            t=(p+q)*.5+rad(a,.68,-.31)
            if k:shoot([p,t,q],[.59,.42,0],wood,5,'02' if j==1 else '')
            if k==1:spur(t,rad(a-.2,2.6,1.4),.29)
            plate(q,3.94,3.41,3.64,3*j+k,4 if k!=2 else 3,3,.54*sin(a),-.6,.66+.16*j+.17*cos(k*4))
    if far:
        pass
    else:
        g=np.random.default_rng(5) # what has come down this year, lying as it fell
        for j in range(150):
            a=j*2.39996;r=1.7+5.6*(j/150)**.6+.5*g.random();p=rad(a,r,.05+.10*g.random()*(1-r/8));n_=norm(Y+g.normal(size=3)*.35);s_=norm(np.cross(n_,rad(g.random()*6.3)));w=.75+.65*g.random()
            b.card(p,norm(np.cross(s_,n_)),s_,w,w,'broad',np.clip(ramp(leaf,.15+.75*g.random())/.42,0,1),n_,.8,.05)

def blossom():
    forest('180f1c 31202a 67504a','9b5161 ed9aa8 ffe5da')
    box(1.68,2.61,-.35)
    P=[(0,-.64,0),(0,.39,0),(-.48,1.35,-.18),(-1.48,2.24,-.11),(-1.68,3.84,0),(-.72,5.19,.31),(-1.17,6.93,.1)]
    trunk(P,[1.43,1.27,1.06,.93,.87,.63,.29],'0246')
    roots(1.21,2.48,7,2.87)
    for j,(x,y,z,w) in enumerate([(-6.52,4.21,.4,3.31),(-4.8,6.1,-1.4,3.57),(-1.12,7.93,.2,3.88),
                    (3.66,6.12,-1.47,3.41),(6.1,4.51,.43,3.05),(2.93,4,2.96,2.79),
                    (-2.07,5.54,3.33,3.2),(-.4,5,-3.29,3.08)]):
        q=v(x,y,z)
        p=point(P[[3,4,5,5,2,2,4,4][j]])
        m=(p+q)*.5+v(.26,-.87,.13)
        t=q-Y*1.21
        shoot([p,m,t,q],[.53,.38,.27,.1],wood,7,'023' if j in (0,4) else '03' if j in (1,3,5) else '',.15)
        if j%2:spur(m,(1.45,1.33,1.36),.23)
        plate(q,w,1.25,w*.71,j,5,4,.14*sin(5*j))
        if j in (0,4,5):
            u=m if j==5 else t
            a=u*v(1,0,1)+X*.57-Y*.63
            shoot([a,u,u+Y*.52-X*.28],[.16,.118,.079],pal('443027 99613a cca36b'),6,'01',cap=True)
            shoot([u-Y*.61,u+v(.26,.44,.21)],[.117,.06],wood,5,cap=True)
            if not far:pod(b,u,(.27,.22,.29),'b57a42',6,roundness=.98)

def crown():
    forest('291f22 51382b 8e7052','1c3021 505f26 98a543')
    box(2.94,7.85)
    trunk([(0,-.65,0),(0,.48,0),(.31,2.66,.19),(.04,5,.14),(-.49,7.54,-.26),
           (-.84,9.9,.42),(.42,13.84,0),(.06,17.37,.25)],[3.21,2.68,1.93,1.75,1.98,1.37,.89,.45],'036',16)
    roots(1.89,6.66,9,3.48)
    for j in range(9):
        a=j*2.4+.15
        q=rad(a,8.37 if j<6 else 4.4,(10.73 if j<6 else 15.55)+1.53*cos(j*9))
        p=v(-.21,6.86+1.46*sin(j*5.1) if j<6 else 10.4)
        m=p+(q-p)*.46+rad(a+.86,1.31,.2)
        t=q-rad(a,.96,2.73)
        shoot([p,m,t,q],[1.03,.73,.56,.21],wood,6,'023' if j in (1,3,5) else '03' if j<6 else '',.16)
        if j<5:spur(m,rad(a+1.28,3,2.91),.39)
        plate(q,4.96,3.45,4.58,j,4,3,.51*cos(j),-.46)
    for j in range(4):
        p=v(.12,15.3+.38*j,.26)
        spur(p,rad(j*2.31,4.65,5.43-.45*j),.58,keep='03')


def jade():
    forest('26241f 685439 ab8d54','0c2422 17503b 61a048')
    box(3.59,11.47)
    stone=pal('373638 716953 b2a27a')
    if not far:
        # Moulded square column with inset lozenges between bands
        for y,r,h in [(0,1.66,1.3),(1.25,1.56,.38),(5.5,1.32,8.33),(9.69,1.6,.41),(10.36,1.8,.91)]:
            b.box((0,y,0),(r*2,h,r*2),'paint',stone[1])
        for j in range(4):
            with b.at(r=(0,j*90,0)):
                for i in range(3):
                    pod(b,v(0,2.82+2.11*i,1.42),(.84,1.04,.39),stone,4)
                for s in (-1,1):b.box((s*1.06,5.45,1.33),(.23,8.1,.29),'paint','998b65')
        for i in range(3):
            pod(b,v(0,2.82+2.11*i,1.73),(.36,.63,.25),'d9b16c',4)
    else:
        sweep(b,[v(0,-.68),v(0,11),v(0,19)],[2.66,1.92,0],wood,5,plane=True)
    for j in range(9):
        a=tau*j/9
        s=-.49 if j==2 else .4 if j==3 else 0
        P=[rad(a-.63+s,4.87,-.66),rad(a-.47+s,2.65,1.54),rad(a-.25+s,1.88,4.67),
           rad(a+.38+1.66*s,1.84,8.85),rad(a+.62,1.59,11.23),rad(a+1,.83,14.7),v(.6,19)]
        shoot(P,[.52,.76,.49,.54,.95,.78,.43],wood,6,'025' if j%3==0 else '',.16)
    for j in range(8):
        a=j*2.4
        p=v(0,13.62 if j<5 else 15.88)
        q=rad(a,7.19 if j<5 else 3.41,18.84+1.63*sin(14*j) if j<5 else 23.2+cos(26*j))
        m=q*.71+p*.29-Y*1.49
        shoot([p,m,q],[1.08,.83,.34],wood,6,'02' if j<5 else '',.19)
        plate(q,5.62,4.21,5.17,j,4,3,1.02*sin(j),.64)
        if j<5:
            for k in range(5):
                o=m+rad(a+1.57,(k-2)*.62,.67)
                e=o-Y*(o[1]+.65 if k==2 else 6.92+4.48*sin(j+k*7))
                shoot([m,o,(o+e)*.5+rad(a+.8,.38),e],[.27,.24,.16,.14 if k==2 else 0],wood,4,'03' if k==2 else '')

def grey():
    forest('3b373c 989491 d6d5c6','283838 576d61 93a48a')
    box(1.36,6.7,.21)
    P=[(.11,2.31,0),(0,3.68,0),(.52,6.26,-.26),(.14,8.2,0),(-.93,10.2,-.44),(-.67,12.58,-.3)]
    trunk(P,[.71,1.12,.77,.68,.49,.22],'025',14)
    for j in range(8):
        a=j*2.4
        u=rad(a-.12,1.59,2.8+.53*sin(j*7))
        e=rad(a,2.87+.58*cos(j*7),-.73)
        shoot([P[1],u,e*.65+u*.35+rad(a+.9,.53),e],[.48,.41,.27,.19],wood,7,'013' if j<5 else '',.12)
        shoot([u,u*.69+e*.31+rad(a+1.6,.57),e+rad(a+1.58,1.31)],[.27,.21,.09],wood,5)
    for j in range(7):
        a=j*2.4
        p=point(P[2+j%3])
        q=rad(a,4.12+.77*cos(j*11) if j<6 else 1.17,9.7+2.14*sin(j*14) if j<6 else 12.74)
        m=p+(q-p)*.6-Y*.68
        shoot([p,m,q],[.32,.22,.1],wood,6,'02')
        spur(m+Y*.68 if far else m,rad(a+1.23,1.63,2.39),.17,keep='03' if j<2 else '')
        plate(q,2.14,1.32,1.83,j,4,4,.21*cos(j))
        spur(p,rad(a-.68,3.87,1+.62*sin(j)),.2)

def fold():
    forest('21161a 492420 83412c','091517 12281e 38542c')
    box(2.16,4,0,-.86,1.02)
    if far:sweep(b,[v(0,-.66,-.84),v(0,2.16,-.91),v(0,6)],[2.01,1.21,0],'241518',4,plane=True)
    for j in range(11):
        a=tau*j/13+2.56
        P=[rad(a-.21,2.59,-.65),rad(a-.24,1.82,.68),rad(a,1.36,2.27),
           rad(a+.6,1.62,3.99),rad(a+.92,.74,5.2),rad(a+1.27,1.56,7.16)]
        shoot(P,[.69,.56,.51,.61,.59,.19],wood,7,'025' if j%5==0 else '',.19,.35)
    for j in range(10):
        a=j*2.4
        p=rad(a,1.15,4.14)
        q=rad(a,5.53 if j<7 else 2.86,(5.72+1.12*sin(j*8)) if j<7 else 8.63+.43*cos(12*j))
        m=(p+q)*.5-Y*.83
        shoot([p,m,q],[.56,.43,.16],wood,5,'02' if j<7 else '')
        plate(q,3.97,2.61,3.72,j,4,3,.38*sin(j))
        if j<7 and not far:
            o=q-rad(a,.84,1.68)
            shoot([q,o-Y*.32],[.13,0],wood,4)
            for i in range(7):
                berry=o+rad(i*2.4,.42,.35*sin(i*8))
                shoot([q*.47+o*.53,berry],[.068,0],wood,3)
                pod(b,berry,(.165,.176,.16),pal('650e15 e7381e ff7751'),3)

def last():
    forest('2c2420 604c3e 987e60','0e2331 1b4850 357b72')
    box(1.8,6.91)
    trunk([(0,-.67,0),(0,.57,0),(.35,3.13,.12),(-.57,6.22,.2),(-.34,9.51,.1),
        (.67,11.49,-.27),(1.01,15.35,-.3),(1.74,17.93,0)],[1.62,1.28,1.08,.92,.83,.63,.45,.12],'0357',16)
    roots(1.25,3.78)
    for j,(x,y,z,r) in enumerate([(-5.13,6.53,.21,4.12),(4.84,7.26,2,4.53),(1.21,8.34,-4.19,4.69),
                (-1.9,10.25,3.36,4.75),(4.16,11.24,-.44,4.54),(-3.45,12.98,-1.93,4.22),(2.34,14.48,1.3,4.41),(1.6,17,.1,3.82)]):
        q=v(x,y,z)
        p=v(1.01 if y>16 else .67 if y>13 else -.31,y-2.81)
        m=p*.28+q*.72-Y*1.43
        shoot([p,m,q],[.51,.32,.13],wood,6,'012' if j<2 else '02',.13)
        if j<5:spur(m,(-1.74,.96,1.58),.22)
        plate(q,r,1.19,r*.83,j,5,4,.11)
        if stage=='near':
            for l in range(8):
                a=tau*l/8;w=1.5
                b.card(q+rad(a,r*.80,.1)*v(1,1,.83),norm(rad(a)+Y*.1),rad(a+pi/2),w,w,'broad',np.clip(hexc('d08a30')/.4,0,1),norm(rad(a)+Y),1.,-.35)
        if stage=='gem_':
            for l in range(8):
                a=tau*l/8
                o=q+rad(a,r*.54,.19)*v(1,1,.83)
                blade(b,o,o+rad(a+.28,r*.66,-.29),.41,pal('826628 db9d31 ffe29b'),.27,a,n=3)


rocks='golden bell high storm fjord blossom jade last'.split()
def skirt(r=.54,c='47372c'):
    sweep(b,[v(0,-.66),v(),v(.08,.115)],[r*.62,r,0],c,3 if far else 7,jitter=.13,plane=True)
def crag(r,h,z,c,lichen=None,off=0):
    if not far:box(r*1.52,h*.83,off,0,z*1.53)
    P=[v(off,-.68),v(off,h*.37),v(off+.09,h*.83),v(off+.14,h)]
    R=[(r*.81,z*.77),(r,z),(.81*r,.72*z),0]
    sweep(b,P,R,c,4 if far else 10,jitter=.13,twist=.16,plane=True)
    if lichen and not far:
        for j in range(9):
            a=j*2.4
            p=rad(a,.53+.21*sin(j*14),h*(.84+.08*sin(j*7)))*v(r,1,z)+X*(off+.1)
            pod(b,p,(r*.35,h*.24,z*.32),lichen,6,phase=a,roundness=.82)
def tuft(p,r,h,c,N,w,lean=0):
    for j in range(N):
        a=j*2.4
        s=.56+.4*sin(j*11.52)
        q=p+rad(a,r*s,0)
        e=q+rad(a+.26,r*(.58+s),h*(1.16-.62*s))+X*lean
        blade(b,q-Y*.08,e,w*(1.1-.34*s),c,h*.2,a,n=3,t=.44)
def fern(p,a,r,h,c,m):
    d=rad(a)
    mid=p+d*r*.51+Y*h*.75
    q=p+d*r+Y*h*.95
    shoot([p,mid,q],[.031,.021,0],c,3)
    for i in range(m):
        t=(i+.58)/m
        u=p*(1-2*t)+mid*2*t if t<.5 else mid*(2-2*t)+q*(2*t-1)
        for side in (-1,1):
            e=u+rad(a+side*1.15,r*(.51-.26*t),h*(.25-.16*t))
            blade(b,u,e,r*(.133-.051*t),c,.042,a+side,n=3)
def flower(p,size,c,m=5,axis=0):
    for j in range(m):
        a=j*tau/m
        blade(b,p,p+rad(a,size,size*(.41+.12*cos(a*4)))+Z*axis,size*.41,c,size*.19,a,n=3)
    pod(b,p+Y*size*.34,(size*.39,size*.32,size*.37),'ffc450',4)
def spike(p,q,w,c,n=4):
    sweep(b,[p,q],[w,0],c,n)
def golden_b():
    gold=pal('6c471c c28b32 f8d575')
    crag(.83,.59,.39,pal('48382e 847661 bfa780'))
    if far:
        for j in range(5):
            p=rad(j*2.4,.65)
            spike(p,p+v(.34,1.22),.29,gold)
        return
    with b.at((.04,.44,.05),(-4,0,-10)):
        b.box((0,0,0),(1.49,.34,.64),'paint','8e8069',.09)
        b.box((.51,0,0),(.17,.41,.71),'paint','c6ac75')
    for j in range(18):
        p=rad(j*2.4,.76)*v(1.23,1,.73)
        q=p+v(.21,.92+.35*cos(j*9),.06)
        shoot([p-Y*.08,q],[.034,.014],gold,3)
        blade(b,q-Y*.21,q+v(.22,.34),.083,gold,.04,1.4,thick=.9)
        blade(b,p,p+rad(j*2.4,.36,.69),.061,gold,.17,n=3)
        spike(q,q+v(.29,.57),.037,gold,3)

def thorn_b():
    skirt(.59)
    c=pal('140f1e 2b1b25 623c32')
    for j in range(5):
        a=j*2.4
        p=rad(a,.31)
        t=p+rad(a+.71,.48,.52+.27*cos(j*6.93))
        q=p+rad(a,1,.44+.29*sin(j*7))
        if far:
            spike(p,t+Y*.26,.26,c,3)
            spike(q-Y*.4,t,.15,c,3)
            continue
        shoot([p-Y*.19,p+rad(a+1,.36,.47),t,q,q-Y*.4],[.14,.099,.083,.067,0],c,5)
        for k in range(8):
            u=t+(q-t)*k/8
            spike(u,u+rad(a+(-1)**k,.16,.23),.073,'221721')
        blade(b,t,t+rad(a+1,.48,.22),.16,pal('311325 8e2129 ba3430'),.11)
        blade(b,q,q+rad(a-1,.37,-.16),.11,'781e25',.08)

def bell_b():
    sea=pal('213f48 387076 95afa4')
    crag(.81,.52,.61,pal('252936 53535a 88827a'))
    if far:
        for i in range(5):
            spike(rad(i*2.4,.48),rad(i*2.4,.81,.97),.29,sea)
        return
    for i in range(3):
        p=rad(i*2.4,.49,.35)
        tuft(p,.23,.55,sea,9,.145)
        for j in range(2):
            q=p+rad(j*3,.16,.58+.29*cos(i+j*4))
            shoot([p,q],[.026,.02],sea,3)
            if i==0:
                pod(b,q,(.112,.18,.11),pal('313861 7385ad aac4e2'),6,roundness=1)
                for k in range(7):blade(b,q-Y*.12,q+rad(k*.9,.24,.049),.066,sea,.02,n=3)
            else:flower(q,.17,pal('993353 db7388 ffe0c9'))

def high_b():
    crag(1,.84,.78,pal('223149 425776 718991'),pal('29535f 4994ac 86c6bd'))
    c=pal('49799c 94cde0 ebfcff')
    for i in range(6 if far else 23):
        a=i*2.4
        p=rad(a,.67+.19*cos(7*i),.42)*v(1,1,.79)
        q=p+rad(a,.24,.59+.46*cos(16*i))
        if far:spike(p,q,.19,c,3)
        else:shoot([p,p+(q-p)*.33,q],[.064,.097,0],c,4)

def storm_b():
    c=pal('092e30 1c7963 71ba88')
    stone=pal('191a27 363240 574e55')
    crag(1.11,.46,.72,stone)
    if far:
        for i in range(5):spike(v(0,.28),rad(i*2.4,.96,1.01),.23,c)
        return
    for j in (-1,1):
        with b.at((.55*j,.36,0),(6*j,13,-j*7)):
            b.box((0,0,0),(1.03,.27,1.23),'paint','494353',.09)
    for i in range(5):
        fern(v(0,.34,i*.21-.44),i*2.4,.81,.74+.36*sin(i*7),c,5)

def fjord_b():
    c=pal('203329 416433 8bad4a')
    crag(.78,.86,.67,pal('262431 484541 79775d'),c)
    if far:
        for i in range(5):spike(v(0,.65),rad(i*2.4,.82,1.43),.27,c)
        return
    for i in range(3):
        p=rad(i*2.4,.29,.69)
        fern(p,i*2.4,.78,.62+.27*sin(14*i),pal('102d29 346746 66964b'),4)
        q=p+rad(i*2.4+1.4,.27,.37)
        shoot([p,q],[.028,.024],c,3)
        for j in range(4):pod(b,q+rad(j*1.57,.077,.03*cos(j*2)),(.105,.106,.109),pal('a73915 f88917 ffcb65'),3)

def silver_b():
    skirt(.51)
    for j in range(7):
        a=j*2.4
        c=pal(['4a2422 9d4727 e59041','512722 803522 bf7034'][j%2])
        p=rad(a,.23)
        h=.83+.46*sin(19*j)
        if far:spike(p,rad(a,1.08,h),.31,c)
        else:fern(p,a,.79+.17*cos(j*9),h,c,5)

def copper_b():
    skirt(.49)
    c=pal('193e3c 387872 a6b55c')
    s=pal('513121 9a572d cd9446')
    for i in range(8 if far else 44):
        t=(i*1.414)%1
        a=i*2.4
        p=rad(a,.32*t)
        q=p+rad(a,.34+t*.79,1.34-t*1.13)
        if far:spike(p,q,.25,c,3)
        else:blade(b,p,q,.19-t*.052,c,.21,a,n=4,t=.39)
    P=[v(0,.23),v(-.08,1.5),v(.09,2.54),v(.05,3.06)]
    shoot(P,[.091,.067,.049,.02],s,5,'03',cap=True)
    if not far:
        for i in range(9):
            p=P[2]+(P[1]-P[2])*(6-i)*.118/1.04 if i<6 else P[2]+(P[3]-P[2])*(i-6)*.118/.52
            m=p+rad(i*2.4,.48-.033*i,.14)
            shoot([p,m,m+Y*.26],[.045,.07,0],s,4)

def bone_b():
    skirt(.51,'ac8155')
    c=pal('91694a e6cc97 fff0c9')
    grass=pal('6f4c27 b68a38 eac968')
    if far:
        pod(b,v(0,.21),(.91,.42,.42),c,5)
        for j in range(5):spike(rad(j*2.4,.61),rad(j*2.4,1.18,.8),.26,grass)
        return
    shoot([(-.95,.1,0),(-.61,.49,0),(.51,.61,0),(1,.25,.02)],[.094,.13,.112,.083],c,6,cap=True)
    for i in range(6):
        x=-.68+i*.24
        p=v(x,.5+x*.093)
        for s in (-1,1):
            shoot([p,p+v(.05,.02,s*.34),p+v(.12,-.24,s*.49),p+v(.27,-.61,s*.31)],[.078,.069,.055,0],c,4)
    for j in range(4):tuft(rad(j*1.57,.71),.22,.67 if j==1 else .87,grass,9,.047,.18)

def lion_b():
    skirt(.86,'803e27')
    clay=pal('552724 a34a29 e38b41')
    for j in range(5):
        a=j*2.4
        p=rad(a,.43)
        h=[.86,1.54,2.19,1.23,.78][j]
        q=p+rad(a+.42,.18,h)
        if far:spike(p,q,.51,clay,4)
        else:
            shoot([p-Y*.33,p+Y*h*.4,q-Y*.22,q],[.52,.32,.21,.105],clay,8,split=.25,cap=True)
            pod(b,p+rad(a,.31,.34),(.116,.19,.15),'361e21',5)
    c=pal('69201f ba3920 ff7824')
    if far:
        for j in range(3):spike(rad(j*2.4,.74),rad(j*2.4,1.11,.73),.29,c,3)
    else:
        for j in range(4):tuft(rad(j*1.57,.86),.22,.74,c,7,.064)


def pot(p,profile,c,n=9):
    sweep(b,[p+Y*y for r,y in profile],[r for r,y in profile],c,n,plane=True)
def amber_b():
    c=pal('2e1b20 613523 98633b 312023 160e16')
    pot(v(),[(.68,-.68),(.69,.12),(.51,.83),(.49,1.21),(.34,1.17),(.23,.88),(0,.81)] if not far else
        [(.67,-.68),(.64,.41),(.42,1.25),(0,1.13)],c,10 if not far else 4)
    for j in range(3 if far else 11):
        a=j*2.4
        p=rad(a,.52,.26+.067*j)
        if far:
            pod(b,p,(.42,.11,.39),'db8036',3)
            continue
        with b.at(p,(0,-a*180/pi,7),(.69+.32*sin(19*j),1,.87)):
            pot(v(),[(0,-.11),(.32,-.061),(.38,.01),(.27,.073),(0,.17)],
                pal('c89154 fbd68c faa346 c04819 6b2516'),6)
    if not far:
        for j in range(9):
            p=rad(j*2.4,.42,1)
            spike(p,p+rad(j*2.4,.08,.46+.26*sin(j*7)),.105,'75432d')

def blossom_b():
    c=pal('393234 796f61 b0a99a 6d6663 2c3239')
    moss=pal('2b381f 5b7028 97a439')
    box(1.14,.72)
    if far:
        pot(v(),[(.42,-.68),(.58,.19),(.74,.74),(0,.77)],c,5)
        for i in range(2):pod(b,rad(2*i,.49,.2),(.61,.37,.38),moss,3)
        return
    pot(v(),[(.49,-.66),(.54,.16),(.45,.39),(.71,.6),(.75,.78),(.69,.84),(.54,.84),(.51,.62),(0,.58)],c,12)
    pot(v(),[(0,.76),(.56,.76),(0,.761)],'427070',10)
    for j in range(10):
        a=j*2.4
        p=rad(a,.64+.18*cos(j*8),.09)
        pod(b,p,(.4,.24+.12*sin(7*j),.33),moss,6,roundness=.91,phase=a)
        if j<5:tuft(p,.16,.45,moss,3,.068)

def crown_b():
    skirt(.61)
    c=pal('192532 403638 935033')
    green=pal('1a2621 3a512b 7e873e')
    if far:
        for j in range(3):spike(v(j*.61-.61),v(j*.61-.51,1.82),.14,c)
        for j in range(4):spike(rad(j*1.56,.52),rad(j*1.56,.78,1.35),.41,green)
        return
    with b.at((0,0,-.09),(0,-9,-8)):
        for j in range(3):
            p=v(j*.61-.61,-.29)
            q=p+Y*(1.93-.26*j)
            shoot([p,q],[.076,.059],c,5,cap=True)
            if j<2:pod(b,q+Y*.13,(.148,.32,.094),c,5)
        for y in (.34,1.09):b.box((0,y,0),(1.72,.115,.115),'paint','5e3b30')
    for j in range(5):
        a=j*2.4
        p=rad(a,.41)
        q=p+rad(a,.49,1.12+.51*sin(j*13.6))
        m=(p+q)*.5+rad(a+1.4,.33)
        shoot([p,m,q],[.061,.044,.019],green,4)
        for k in range(5):
            u=m+(q-m)*k/5
            blade(b,u,u+rad(a+k*2.4,.36,.18),.138,green,.088,n=3)
        flower(q,.217,pal('b23949 f18991 ffd6b6'),axis=.063)

def iron_b():
    skirt(.65)
    rust=pal('2c2129 85412d a76842')
    pink=pal('53213b 9e446b cc7593')
    if far:
        pod(b,v(0,.19),(.64,.55,.51),rust,5)
        for j in range(5):spike(rad(j*2.4,.66),rad(j*2.4,.89,1.04),.26,pink)
        return
    with b.at((0,.234,.21),(8,41,14)):
        pot(v(),[(.54,-.19),(.59,.08),(.5,.13),(.42,.42),(.23,.57),(0,.6)],rust,10)
        b.box((0,.061,.525),(.143,.54,.11),'paint','b17246')
        for s in (-1,1):
            b.box((s*.25,.126,.458),(.32,.108,.084),'paint','281c22')
            pod(b,v(s*.37,.22,.36),(.069,.063,.069),'d29c62',5)
    with b.at((.37,.109,.79),(0,-12,-81)):
        shoot([v(0,-.7),v(0,.44)],[.059,.066],rust,6)
        pod(b,v(0,.63),(.158,.42,.078),pal('331d20 8f5746 d09b73'),5)
    for j in range(8):
        a=j*2.4+2.84
        p=rad(a,.83)
        q=p+rad(a,.21,.77+.33*sin(j*7))
        shoot([p,q],[.05,.02],pal('322327 68622d'),3)
        for s in [-1,1]:blade(b,p,p+rad(a+1.1*s,.19,.39),.074,'4c4a27',.04,n=3)
        for i in range(4):
            pod(b,q+norm(p-q)*.094*i+rad(i*2.4,.039),(.094,.131,.087),pink,3,phase=i*1.61)

def jade_b():
    c=pal('172b29 3c5646 738257')
    box(.94,.42)
    if far:
        pot(v(),[(.69,-.67),(.72,.39),(0,.46)],c,4)
        for i in range(7):spike(v(0,.29),rad(i*2.4,1.18,1.35+.54*sin(i*7)),.49,c)
        return
    pot(v(),[(.64,-.67),(.64,.12),(0,.21)],c,8)
    P=[rad(i*.49-3.23,.63-.005*i,.135+.024*i) for i in range(23)]
    shoot(P,[.21-.005*i for i in range(23)],pal('373a34 6d755b b9ab76'),5,cap=True)
    pod(b,P[-1],(.24,.145,.19),'879074',6,roundness=1)
    for i in range(11):
        a=i*2.4
        p=rad(a,.17,.24)
        q=p+rad(a,.36,1.09+.55*sin(i*7))
        e=q+rad(a,.89,-.37)
        shoot([p,q],[.047,.034],c,3)
        sweep(b,[q-rad(a,.21,.08),q+rad(a,.21,.16),q+rad(a,.66,-.04),e],[0,(.53,.097),(.31,.073),0],
              pal('1d3024 4c8036 246543 103a2d'),5,axis=rad(a+pi/2),twist=.14)

def grey_b():
    c=pal('252027 584538 998368')
    reeds=pal('433923 898039 d7a354')
    if far:
        pot(v(),[(.28,-.68),(.29,1.37),(0,1.51)],c,4)
        for j in range(7):spike(rad(j*2.4,.53),rad(j*2.4,.89,2.27),.17,reeds)
        return
    shoot([v(0,-.66),v(),v(.05,.96),v(.09,1.44)],[.41,.34,.29,.25],c,10,split=.19,cap=True)
    for j in range(6):
        a=j*2.4
        p=rad(a,.19,1.13)+X*.08
        spike(p,p+rad(a,.083,.55+.23*sin(j*7)),.091,c)
    pot(X*.05,[(.28,.89),(.317,.92),(.31,1.06),(.27,1.09)],pal('372528 894933 482725'),9)
    for j in range(15):
        a=j*2.4
        p=rad(a,.48+.21*sin(j*9))
        q=p+rad(a,.34,1.86+.6*sin(j*14))
        shoot([p-Y*.11,q],[.028,.016],reeds,3)
        blade(b,p,q+rad(a,.25,-.51),.076,reeds,.19,a,n=3)
        blade(b,p,q+rad(a+.91,.48,-.89),.082,reeds,.35,a,n=3)
        if j%3:blade(b,q-Y*.26,q+Y*.22,.075,pal('45201d 864022 be8643'),0,a,n=3,thick=.93)

def fold_b():
    c=pal('10241b 234421 5c7632')
    urn=pal('6a402f b06b41 f3c886 5f3a32')
    if far:
        b.box((0,.41,-.24),(2.46,2.14,1.01),'paint','284326')
        pod(b,v(.49,.24,.68),(.54,.48,.61),urn,5)
        for j in range(4):spike(v(.54*j-.82,1),v(.56*j-.91,1.91),.31,c)
        return
    b.box((0,.36,-.25),(2.43,2.06,1),'paint','203923',.105)
    for j in range(14):
        p=v(j%5*.5-.98,1.23 if j<5 else .43+.54*(j%2),-.23 if j<5 else .18)
        pod(b,p,(.49,.46,.38),c,5,roundness=.94,phase=j)
    for j in range(5):tuft(v(.49*j-.92,1.27,-.21),.12,.51,c,3,.087)
    with b.at((.49,.37,.93),(79,85,0)):
        pot(v(),[(0,-.56),(.27,-.52),(.22,-.34),(.42,-.12),(.43,.21),(.24,.39),(.32,.53),(.19,.55),(.15,.3),(0,.26)],urn,7)

def last_b():
    c=pal('373032 75635a b8a889')
    box(.93,.92)
    if far:
        pot(v(),[(.69,-.69),(.66,.42),(.31,.93),(0,1.13)],c,4)
        for j in range(5):spike(rad(j*2.4,.72),rad(j*2.4,.9,.48),.19,'b45891')
        return
    pot(v(),[(.64,-.67),(.74,.13),(0,.33)],c,8)
    for j in range(4):
        r=.65-.1*j
        pod(b,v(.07*sin(j*8),.312+.205*j,.04*cos(j*8)),(r,.205,r*.86),c,7,roundness=.89,phase=j*.6)
    for j in range(9):
        a=j*2.4
        p=rad(a,.71)
        q=p+rad(a,.15,.36+.087*sin(j*4))
        shoot([p,q],[.033,.021],pal('273121 708536'),3)
        blade(b,p,p+rad(a+.72,.24,.51),.086,'71823b',.14,a,n=3)
        for i in range(4):
            blade(b,q-Y*.09,q+rad(i*1.57,.143,.19),.094,pal('662153 b44b99 e79cca'),.028,i*1.57,n=3)
        spike(q,q+Y*.25,.061,'ff8b13')

def plates(selected,chart=False):
    """Photograph the actual GLBs. All camera distances measured on the ground."""
    import bpy, mathutils, runpy
    from PIL import Image
    sys.argv=['preview.py','--']
    cfg=runpy.run_path(str(H/'preview.py'))
    S=cfg['S']
    S.render.threads_mode='AUTO'
    S.cycles.samples=5
    S.render.use_persistent_data=True
    S.cycles.max_bounces=0
    S.cycles.use_denoising=True
    S.render.image_settings.file_format='PNG'
    S.render.image_settings.color_mode='RGB'
    S.view_settings.look='AgX - Medium High Contrast'
    S.view_settings.exposure=.13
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
    sun.rotation_euler=(.96,0,-.82)
    bpy.ops.mesh.primitive_plane_add(size=1000)
    ground=bpy.context.object
    m=bpy.data.materials.new('soil')
    m.use_nodes=True
    ground.data.materials.append(m)
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=(.103,.124,.098,1)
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
    r.elements[0].color=(.86,.88,.8,1)
    r.elements[1].position=.74
    r.elements[1].color=(.113,.217,.34,1)
    r.elements.new(.23).color=(.323,.49,.61,1)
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
            source=suffix if chart else stem+suffix
            bpy.ops.import_scene.gltf(filepath=str(H.parent/'game'/'models'/(source+'.glb')))
            obs={o.name.split('.')[0]:o for o in bpy.context.selected_objects}
            for key,o in obs.items():
                allobjs.append(o)
                o.hide_render=True
                if key not in ('mesh','far'): continue
                cfg['opt'].update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
                o.material_slots[0].material=surface(cfg['material']('s'))
            return obs
        if chart:
            return chart_render(S,cam,sun,ground,selected,load)
        large=load('_a')
        small=load('_b')
        A=large['mesh']; F=large['far']; B0=small['mesh']
        def points(o):
            return np.array([tuple(o.matrix_world@p.co) for p in o.data.vertices])
        def shot(objs,suffix,dist,W,Ht,angle,eye,lens=None,factor=.9):
            path=folder/(stem+'_'+suffix+'.png')
            if 'plantonly' in args and suffix!='plant' and path.exists():
                return Image.open(path).convert('RGB')
            for o in allobjs: o.hide_render=o not in objs
            S.render.resolution_x=W; S.render.resolution_y=Ht
            S.render.resolution_percentage=100
            bpy.context.view_layer.update()
            ex=np.array([cos(angle),sin(angle),0])
            ez=np.array([sin(angle),-cos(angle),0])
            P=np.concatenate([points(o if o!=F else A) for o in objs])
            C=np.array([0.,0.,eye])+ez*dist
            if suffix=='12m' or (suffix=='plant' and country in rocks):
                P[:,2]=np.maximum(P[:,2],0)
            else:P=P[P[:,2]>-.02]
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
            cam.data.lens=min(lens or 1000,factor*36/max(np.ptp(xx),np.ptp(yy)*W/Ht))
            cam.data.shift_x=(xx.min()+xx.max())*.5*cam.data.lens/36
            S.render.filepath=str(path)
            bpy.ops.render.render(write_still=True)
            print('Shot',path,flush=True)
            return Image.open(path).convert('RGB')
        a={'bell':-.22,'iron':-.31,'bone':.04,'fjord':-.18,'fold':.05,'blossom':-.29,'golden':.06}.get(country,.32)
        h=points(A)[:,2].max()
        main=shot([A],'12m',12,660,650,{'crown':-.29,'jade':-.07}.get(country,a),2.62 if h>14 else 1.75,factor=.84)
        smallshot=shot([B0],'plant',3.15,660,540,.34,1.64,factor=.86)
        sixty=shot([A],'60m',60,660,420,a,1.68,min(63,1140/h))
        near=shot([A],'80m_near',80,330,310,a,1.68,min(89,2140/h))
        far=shot([F],'80m_far',80,330,310,a,1.68,min(89,2140/h))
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
            o.location=((x*w*.94+center)*(1+y/6)-(side.min()+side.max())/2,y*w,0)
            grove.append(o)
        group=shot(grove,'seven',w*6,1324,330,0,h*.4,factor=.95)
        board=Image.new('RGB',(1324,1298),(25,35,43))
        for im,xy in [(main,(0,0)),(smallshot,(664,0)),(sixty,(664,544)),
                      (near,(0,654)),(far,(330,654)),(group,(0,968))]:
            board.paste(im,xy)
        board.save(folder/(stem+'_plate.png'))
        for o in allobjs: bpy.data.objects.remove(o,do_unlink=True)


species=['Split elm','Fir','Salt ash','Bristlecone','Lightning-pine','Spruce','Birch trio','Juniper','Acacia',
         'Baobab','Sugar maple','Cherry','Oak','Hanging-thorn','Strangler fig','Alder','Yew','Cedar']
groundcover=['Barley and marker','Bramble','Sea-holly and thrift','Lichen and ice','Copper ferns','Cloudberry',
             'Bracken','Agave','Dune ribs','Termite towers','Shelf fungus','Stone basin','Dog-rose','Heather',
             'Elephant ears','Reeds','Hedge and urn','Crocus']
locations=['Tawny downs','Black pinewood','Cold coast','Snow roof','Storm crags','Wet fjords','Paper woods',
           'Red canyons','White dunes','Savannah','October woods','Vale terraces','Royal forest','Rain moors',
           'Jungle cliff','Lake margins','Old hedges','Sunrise country']

def index(selected):
    """Orthographic elevation. The three ranks use one camera and a single physical scale."""
    from PIL import Image,ImageDraw,ImageFont
    def typeface(sz,bold=False):
        try:return ImageFont.truetype('segoeuib.ttf' if bold else 'segoeui.ttf',sz)
        except OSError:return ImageFont.load_default(size=sz)
    folder=H.parent/'pictures'
    order=sorted(range(18),key=lambda i:heights[i])
    scale=16
    W=128*scale
    rows=[13,20,29]
    path=folder/'elevation.png'
    if 'layout' not in args:
        plates([countries[i] for i in order],chart=True)
    film=Image.open(path).convert('RGBA')
    hh=[r*scale for r in rows]
    art=Image.new('RGB',(W,106+sum(hh)+3*84),'#18272c')
    draw=ImageDraw.Draw(art)
    draw.text((42,50),'FLORA   /   II',font=typeface(37,True),anchor='lm',fill='#f5ebd2')
    draw.text((W-43,52),'TREE HEIGHTS     /     18 REGIONS                              GRID EVERY 5 m',font=typeface(23,True),anchor='rm',fill='#d2b980')
    start=106
    import json
    xpos=json.loads((folder/'elevation.json').read_text())
    for k,h in enumerate(hh):
        for y in range(h):
            t=y/h
            draw.line((0,start+y,W,start+y),fill=tuple(int(i+(j-i)*t) for i,j in zip((145,171,182),(231,226,204))))
        for m in range(5,rows[k],5):
            y=start+h-scale*m
            draw.line((70,y,W-32,y),fill=(155,167,163))
            draw.text((62,y),str(m)+' m',anchor='rm',font=typeface(16,True),fill='#435d64')
        strip=film.crop((W*k,29*scale-h,W*(k+1),29*scale))
        art.paste(strip,(0,start),strip)
        for j,i in enumerate(order[k*6:k*6+6]):
            x=xpos[k*6+j]
            draw.text((x,start+h+23),species[i],font=typeface(23,True),fill='#f6ecda',anchor='mm')
            draw.text((x,start+h+53),countries[i].upper()+'   /   '+str(heights[i])+' m',font=typeface(17),fill='#e2c58c',anchor='mm')
        start+=h+84
    art.save(folder/'Heights.png')
    art.resize((1280,round(1280*art.height/W)),Image.Resampling.LANCZOS).save(folder/'Heights.jpg',quality=94)
    pair=Image.new('RGB',(3*664,6*350),'#18272c')
    labels=ImageDraw.Draw(pair)
    for i,c in enumerate(countries):
        x,y=(i%3)*664,(i//3)*350
        for k,part in enumerate(['near','far']):
            sample=Image.open(folder/f'fl_{c}_80m_{part}.png')
            pair.paste(sample,(x+k*330,y))
        labels.text((x+15,y+328),species[i],font=typeface(19,True),fill='#f4e4c4',anchor='lm')
        labels.text((x+642,y+328),'NEAR    /    FAR         80 m',font=typeface(16),fill='#e5bd80',anchor='rm')
    pair.save(folder/'Distance.jpg',quality=95)
    for typ,grid,count in [('plant','Undergrowth',3),('seven','Groves',2)]:
        w,h=(460,376) if typ=='plant' else (782,195)
        output=Image.new('RGB',(count*w,(18//count)*(h+42)),'#18272c')
        d=ImageDraw.Draw(output)
        for i,c in enumerate(countries):
            x,y=(i%count)*w,(i//count)*(h+42)
            src=Image.open(folder/f'fl_{c}_{typ}.png')
            output.paste(src.resize((w-3,h),Image.Resampling.LANCZOS),(x,y))
            d.text((x+18,y+h+19),c.upper()+'    /    '+(groundcover if typ=='plant' else species)[i],font=typeface(18,True),fill='#f4e4c4',anchor='lm')
        output.save(folder/(grid+'.jpg'),quality=95)

def chart_render(S,cam,sun,ground,selected,load):
    import bpy,mathutils,json
    folder=H.parent/'pictures'
    ground.hide_render=True
    positions=[]
    for i,country in enumerate(selected):
        obj=load('fl_'+country+'_a')['mesh']
        obj.hide_render=False
        a={'golden':0,'bell':-.12,'iron':-.18,'bone':.06,'fjord':-.18,'fold':.06}.get(country,.24)
        obj.matrix_world=mathutils.Matrix.Rotation(a,4,'Z')@obj.matrix_world
        bpy.context.view_layer.update()
        x=[(obj.matrix_world@vtx.co).x for vtx in obj.data.vertices]
        if i%6==0:rank=[]
        rank.append((obj,(min(x)+max(x))*.5,max(max(x)-min(x),12.1)))
        if i%6==5:
            gap=(121-sum(o[2] for o in rank))/6
            left=4.8
            for o,center,width in rank:
                x=left+.5*(width+gap)
                positions.append(round(x*16))
                o.location.x=128*(i//6)+x-center
                left+=width+gap
    (folder/'elevation.json').write_text(json.dumps(positions))
    cam.data.type='ORTHO'
    cam.data.ortho_scale=384
    cam.location=(192,-70,14.5)
    cam.rotation_euler=(pi/2,0,0)
    cam.data.clip_end=250
    S.render.resolution_x=6144
    S.render.resolution_y=464
    S.render.resolution_percentage=100
    S.render.film_transparent=True
    S.render.image_settings.color_mode='RGBA'
    S.cycles.samples=4
    S.render.filepath=str(folder/'elevation.png')
    bpy.ops.render.render(write_still=True)


def audit():
    """Read the exported buffers so the measured sizes include every transformed vertex."""
    import struct,json
    root=H.parent
    def inspect(c,suffix):
        name=f'fl_{c}_{suffix}'
        data=(root/'game'/'models'/(name+'.glb')).read_bytes()
        magic,version,size,jlen=struct.unpack_from('<4sIII',data)
        assert magic==b'glTF' and version==2 and size==len(data)
        doc=json.loads(data[20:20+jlen])
        def vec(i):
            a=doc['accessors'][i]
            bv=doc['bufferViews'][a['bufferView']]
            w={'VEC3':3,'VEC2':2,'SCALAR':1,'VEC4':4}[a['type']]
            dtype={5126:'<f4',5125:'<u4',5121:'u1'}[a['componentType']]
            return np.frombuffer(data,dtype,offset=28+jlen+bv.get('byteOffset',0)+a.get('byteOffset',0),
                                 count=a['count']*w).reshape(-1,w)
        detail={}
        small=suffix=='b'
        for node in doc['nodes']:
            key=node['name']
            mesh=doc['meshes'][node['mesh']]
            assert len(mesh['primitives'])==1
            prim=mesh['primitives'][0]
            att=prim['attributes']
            coords=vec(att['POSITION'])
            indices=vec(prim['indices']).reshape(-1,3)
            assert np.isfinite(coords).all() and indices.max()<len(coords)
            if key=='col':
                assert len(indices)==12 and len(coords)==8
                assert all(len(np.unique(coords[:,i]))==2 for i in range(3))
                detail[key]=len(indices)
                continue
            normals=vec(att['NORMAL'])
            assert np.isfinite(normals).all()
            assert (np.linalg.norm(normals,axis=1)>.98).all()
            assert vec(att['COLOR_0']).shape==(len(coords),4)
            assert all(np.isfinite(vec(att[k])).all() for k in ('TEXCOORD_0','TEXCOORD_1'))
            points=coords[indices]
            x,y,z=points.transpose(1,0,2)
            areas=np.linalg.norm(np.cross(y-x,z-x),axis=1)
            assert (areas>1e-9).all(),(name,key,'zero area',sum(areas<=1e-9))
            upper,lower=coords.max(0),coords.min(0)
            assert lower[1]<=-.5999 and upper[1]>.05
            if not small:assert abs(upper[1]-heights[countries.index(c)])<.005
            if key=='mesh':dim='×'.join(f'{d:.2f}' for d in [upper[0]-lower[0],upper[1],upper[2]-lower[2]])
            detail[key]=len(indices)
        assert ('col' in detail)==(not small or c in rocks)
        assert detail['mesh']<=(560 if small else 2600) and detail['far']<=(40 if small else 140)
        print('verified',name,dim,detail,flush=True)
        return f"[`{name}`](game/models/{name}.glb) | {dim} | {detail['mesh']}/{detail['far']}"
    lines=[]
    for i,c in enumerate(countries):
        page='pictures/fl_'+c+'_plate.png'
        assert (root/page).exists()
        lines.append(f"| [{locations[i]}]({page}) | {inspect(c,'a')} | {inspect(c,'b')} |")
    return '\n'.join(lines)


def notes():
    table=audit()
    intro="""# Flora II  ·  Eighteen regions

[Height line-up](pictures/Heights.png)  ·  [80 m comparisons](pictures/Distance.jpg)  ·  [Seven-tree groups](pictures/Groves.jpg)  ·  [Undergrowth](pictures/Undergrowth.jpg)

Each region opens a Blender plate. The top shows the tree at 12 m and a close view of its companion. Below are the near and far meshes at 80 m, left to right, and a 60 m view. The bottom row shows seven rotations and scales. Camera distances are horizontal. The line-up uses one orthographic scale.

Dimensions are width × height above ground × depth in metres. Counts are near/far triangles, excluding collision.

| Place | Tree | m | Tris | Undergrowth | m | Tris |
|---|---|---:|---:|---|---:|---:|
"""
    outro="""

**Placement.** Set origins at Y = 0. Both meshes extend at least 0.6 m below grade. The ash leans along +X, away from the water. Leave room for the crown. The yew opens towards +Z. Plant the alder in shallows to show its stilts.

**Collision and motion.** Each tree has one trunk box. The yew box sits behind the hollow. Only stone in the golden, bell, high, storm, fjord, blossom, jade and last companions has a box. Everything is static, including moss and rags. No motion axes, speeds or lights.

**Distance limits.** Fine twig tips, tears, moss and berries simplify or disappear. The change in the outline is clearest in the conifer tiers and the bare trees. These are Cycles stills with vertex colour and baked shade. Painted game textures, Godot lighting and transitions in motion remain untested.

**Rebuild.** Run [tools/flora2.py](tools/flora2.py) in background Blender as in GUIDE.md. Run again with `-- plates`, then `-- index` for the overview images. Use `-- audit` to verify the GLBs.
"""
    (H.parent/'NOTES.md').write_text(intro+table+outro,encoding='utf8')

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
        p[:,:,1]=np.maximum(0,p[:,:,1])
        lo[1]=0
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
    folder=H.parent/'pictures'/'Studies'
    folder.mkdir(exist_ok=True)
    sheet.save(folder/(name+'_study.png'))

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
selected=[x for x in countries if x in args] or countries
def build(country,small):
    global b,far,land,stage
    b=B(19);b.r=np.random.default_rng(19)
    land=country
    key=country+('_b' if small else '')
    name='fl_'+country+('_b' if small else '_a')
    make=globals()[key]
    def pos(part,kinds='sl'):return np.concatenate([t['p'] for q in kinds for t in part.get(q,[])])
    def fit(part): # every one to its height, whatever the leaves add
        k=heights[countries.index(country)]/pos(part,'s')[:,:,1].max()
        for q in part:
            for t in part[q]:
                t['p'][:,:,1]*=np.where(t['p'][:,:,1]>0,k,1);t['n']=norm(t['n']/v(1,k,1))
    far=False;stage='near'
    make()
    far=True;stage='gem'
    with b.far(): make()
    if not small:
        fit(b.farv);ex=country in('bone','iron')
        if ex: b.impv=crude(b,5)
        b.farv.clear()
        if not ex:
            stage='imp'
            with b.imp(): make()
            for d in b.impv.get('s',[])[:]: # only the stem of it
                if len(b.impv['s'])>1 and np.linalg.norm(np.ptp(d['p'].reshape(-1,3),axis=0))<heights[countries.index(country)]*.42: b.impv['s']=[e for e in b.impv['s'] if e is not d]
            fit(b.impv)
        stage='far'
        with b.far(): make()
        far=False;stage='mid';so=list(b.solids);co=list(b.col)
        with b.mid(): make()
        b.col[:]=co
        for part in (b.k,b.midv,b.farv): fit(part)
    b.solids.clear()
    P=pos(b.k);Q=pos(b.farv)
    lo=P.min((0,1));hi=P.max((0,1))
    print(name,len(P),len(pos(b.midv)) if b.midv else 0,len(Q),sum(len(t['p']) for d in b.impv.values() for t in d),np.round([hi[0]-lo[0],hi[1],hi[2]-lo[2]],2),flush=True)
    assert len(P)<=(560 if small else 24000) and len(Q)<=(40 if small else 560),name
    assert max(lo[1],Q[:,:,1].min())<=-.55 and len(b.col)==(0 if small and country not in rocks else 1),(name,lo[1],len(b.col))
    b.save(name,hi[1]*.14,16)

if __name__=='__main__':
    if 'plates' in args: plates(selected)
    elif 'index' in args: index(selected)
    elif 'audit' in args:print(audit())
    elif 'notes' in args:notes()
    else:
        for country in selected:
            for small in ([True] if 'small' in args else [False] if 'trees' in args else [False]):
                build(country,small)

        if 'study' in args:
            from PIL import Image
            folder=H.parent/'pictures'/'Studies'
            for j in range(0,len(selected),6):
                for suffix in (['b'] if 'small' in args else ['a'] if 'trees' in args else ['a','b']):
                    out=Image.new('RGB',(1200,300*len(selected[j:j+6])))
                    for i,country in enumerate(selected[j:j+6]):
                        im=Image.open(folder/f'fl_{country}_{suffix}_study.png')
                        out.paste(im.resize((1200,300)),(0,300*i))
                    out.save(folder/f'{suffix}{j}.jpg',quality=93)


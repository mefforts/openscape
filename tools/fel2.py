"""The Kilns of the Hollow King. Y up. All lengths in metres."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from math import sin, cos, pi, radians
from kit import B, hexc, norm, GAME
import legion as source

# Preserve the placement contract at source precision (including the ramp triangles,
# deterministic fracture hulls, UV-wound portal surface and inscription layout).
class Reference(B):
    def save(self, name, ao=3., rays=20, split=0, **kw):
        self.spec = name, ao, rays, split
        Reference.last = self

def start(fn, *args):
    old = source.B
    try:
        source.B = Reference
        fn(*args)
        ref = Reference.last
    finally:
        source.B = old
    b = B(791 + sum(map(ord, ref.spec[0])))
    b.col, b.anchor, b.spec = ref.col, ref.anchor, ref.spec
    if fn is source.portals:
        b.k['e'] = ref.k['e']
    return b, ref

def out(b, name):
    key, ao, rays, split = b.spec
    assert key == name
    b.even();b.save(name, ao, rays, split=split)
    def count(g):
        return sum(len(d['p']) for ds in g.values() for d in ds)
    p = np.concatenate([d['p'] for g in (b.k,b.detv) for ds in g.values() for d in ds]).reshape(-1,3)
    print('CHECK',name,count(b.k)+count(b.detv),count(b.farv),p.min(0).round(2),p.max(0).round(2),len(b.anchor),flush=True)

I='hellsteel'
S='basalt'
O='obsidian'
F='felrock'
P='paint'
BONE='lightrock'
iron='465364'
steel='697584'
edge='99a0a5'
black='222332'
pit='100f18'
rust='824537'
wine='512729'
copper='b4754b'
brass='d39259'
ivory='e4d1a4'
khaki='ad8c6b'
rock='47414a'
grey='645a59'
coal='332e38'
lime='a4fc46'
ember='ff973e'
both=(-1,1)
Y=np.array([0.,1,0])
Z=np.array([0.,0,1])
X=np.array([1.,0,0])

def far(b):
    return b.cur is b.farv

def shade(c,f):
    return hexc(c)*f

def blocks(b,p,size,c=iron,l=I,v=.11,t=1):
    b.box(p,size,l,c,0 if far(b) else v,taper=t)

def skin(b,V,c,l=I,emit=0,smooth=0,cap=True,colors=None,closed=False):
    """Section sweep. Section order X toward Z for a path ascending Y."""
    V=np.array(V,float)
    a=np.roll(V,-1,1)
    strips=np.stack([V[:-1],V[1:],a[1:],a[:-1]],2)
    ix=[0,1,2,0,2,3]
    T=strips[:,:,ix].reshape(-1,3,3)
    fn=norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))
    centers=V.mean(1)
    if not closed and np.sum(fn.reshape(len(V)-1,len(V[0]),2,3)*(V[:-1]-centers[:-1,None])[:,:,None])<0:
        return skin(b,V[:,::-1],c,l,emit,smooth,cap,colors,True if not cap else False)
    N=None
    if smooth:
        n=norm(np.cross(np.gradient(V,axis=0),a-np.roll(V,1,1)))
        ns=np.roll(n,-1,1)
        N=np.stack([n[:-1],n[1:],ns[1:],ns[:-1]],2)[:,:,ix].reshape(-1,3,3)
        N=norm(N*smooth+fn[:,None]*(1-smooth))
    tint=c
    if colors is not None:
        cs=np.asarray([hexc(x) for x in colors])
        tint=np.broadcast_to(cs[np.arange(len(cs)-1)[:,None]+np.array([0,1,1,0,1,0])][:,None],(len(V)-1,len(V[0]),6,3)).reshape(-1,3,3)
    b.tri(T,N,None,l,tint,emit=emit)
    if cap:
        for j in (0,-1):
            q=V[j] if j==0 else V[j,::-1]
            b.tri([[q[0],q[u],q[u+1]] for u in range(1,len(q)-1)],None,None,l,c if colors is None else colors[j],emit=emit)

def drum(b,profile,c=iron,l=I,n=24,emit=0,phase=0,colors=None,cap=True,smooth=0):
    a=np.arange(n)*2*pi/n+phase
    skin(b,[np.stack([r*np.cos(a),0*a+y,r*np.sin(a)],1) for y,r in profile],c,l,emit,smooth,cap,colors,True)

def blade(b,path,c=iron,l=I,k=2,tip=False,facet=.35):
    """Ridged, flattened rib. Each station gives centre, half-width, half-depth."""
    p=np.array(path,float)
    if far(b):
        p=p[::2] if len(p)%2 and 4<len(p)<9 else p
        k=1
    if k>1: p=np.array(source.catm(p,k))
    t=norm(np.gradient(p[:,:3],axis=0))
    u=X if abs(t[0,0])<.88 else Z
    rings=[]; colors=[]
    cross=[(1,0),(0,1),(-1,0),(0,-1)] if far(b) else [(1,-.35),(1,.24),(.64,.67),(0,1),(-.64,.67),(-1,.24),(-1,-.35),(-.55,-.79),(0,-.91),(.55,-.79)]
    if getattr(b,"lean",False) and not far(b):cross=[(1,-.35),(.86,.46),(0,1),(-.86,.46),(-1,-.35),(0,-.88)]
    for i,(pt,d) in enumerate(zip(p,t)):
        u=norm(u-d*(u@d)); v=np.cross(u,d)
        rings.append([pt[:3]+u*x*max(.009,pt[3])+v*z*max(.009,pt[4]) for x,z in cross])
        f=i/(len(p)-1)
        colors.append(shade(c,.58+.6*f) if not tip or f<.56 else hexc(c)*(1-min(1,(f-.56)*2.5))+hexc(ivory)*min(1,(f-.56)*2.5))
    skin(b,rings,c,l,smooth=facet,colors=colors)

def stud(b,x,y,z,r=.16,c=brass):
    if far(b): return
    a=np.arange(6)*pi/3
    V=[np.stack([x+np.cos(a)*w*r,y+np.sin(a)*w*r,0*a+z+d*r],1) for w,d in [(1,-.48),(1,.18),(.68,.64)]]
    skin(b,V,c,I,cap=False)
    b.tri([[V[-1][0],V[-1][j],V[-1][j+1]] for j in range(1,5)],None,None,I,c)

def plate(b,xy,z,depth,c=iron,l=I,bev=.1,emit=0):
    """Convex forged panel with a sloped lip and lighter hammered edge."""
    a=np.array(xy,float)
    if np.cross(np.r_[a[1]-a[0],0],np.r_[a[2]-a[1],0])[2]>0: a=a[::-1]
    mid=a.mean(0)
    w=min(.32,bev/max(.01,np.min(np.linalg.norm(a-mid,axis=1))))
    layers=[(0,z-depth),(0,z)] if far(b) or emit else [(0,z-depth),(0,z-min(bev,depth*.46)),(w,z)]
    skin(b,[np.column_stack((a+(mid-a)*f,[h]*len(a))) for f,h in layers],c,l,emit,colors=[c]*2 if len(layers)==2 else [shade(c,.55),shade(c,1.45),c])

def rod(b,a,d,w,c=iron,n=8,l=I,e=0):
    b.cyl(a,d,w,w,l,c,n,smooth=False,emit=e)

def chain(b,a,d,sag,w,count,c=iron):
    a,d=np.array(a,float),np.array(d,float)
    f=lambda u:a+(d-a)*u-Y*(4*sag*u*(1-u))
    if far(b):
        for j in range(3): rod(b,f(j/3),f((j+1)/3),w*1.55,c,4)
        return
    q=np.array([f(u) for u in np.linspace(0,1,80)])
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    step=dist[-1]/count
    for j,u in enumerate(np.interp((np.arange(count)+.5)*step,dist,np.linspace(0,1,80))):
        t=norm(f(u+.01)-f(u-.01))
        v=norm(np.cross(t,Z if abs(t[2])<.94 else X))
        v=v*cos(.32+pi/2*j)+np.cross(t,v)*sin(.32+pi/2*j)
        n=np.cross(t,v)
        rings=[]
        for h in np.linspace(0,2*pi,13):
            perp=t*cos(h)+v*sin(h)
            center=f(u)+t*(step*.5+w)*cos(h)+v*(w*2.05)*sin(h)
            rings.append([center+w*(perp*cos(k)+n*sin(k)) for k in np.arange(5)*2*pi/5])
        skin(b,rings,shade(c,1 if j%2 else 1.25),smooth=.84,cap=False)

def mirror(b,q):
    return b.at(k=(q,1,1))

def bowl(b,p,s=1,rich=False):
    with b.at(p,k=s):
        if far(b):
            drum(b,[(-.55,.76),(.87,.49),(1.58,1.05)],iron,n=6)
            drum(b,[(1.5,.8),(1.69,.69)],lime,P,6,1.2)
            if rich:
                for j in range(3):
                    with b.at(r=(0,90+120*j,0)):
                        blade(b,[(0,-.3,.55,.31,.26),(0,.5,1,.23,.2),(0,1.34,1.1,.15,.13),(0,2.03,1.31,.014,.01)],iron,I,1,True)
                drum(b,[(1.44,.93),(1.51,1.06),(1.64,1.07),(1.68,.79)],copper,n=10,cap=False)
            return
        drum(b,[(-.78,.83),(.16,.88),(.32,.7),(.82,.43),(1,.5),(1.4,1),(1.61,1.04),(1.67,.84),(1.38,.68)],iron,n=24,colors=[coal,rock,steel,wine,black,iron,copper,khaki,black])
        drum(b,[(1.45,.74),(1.54,.8),(1.6,.57)],lime,P,16,1.3)
        for i in range(3):
            with b.at(r=(0,90+120*i,0)):
                blade(b,[(0,-.3,.52,.26,.22),(0,.35,1.02,.22,.19),(0,1.29,1.11,.15,.13),(0,2.03,1.31,.014,.01)],rust,k=2 if rich else 1,tip=True)
                stud(b,0,.52,1.21,.12)
        if rich:
            for y,r in ((.22,.9),(.79,.52),(1.34,1),(1.6,1.09)):
                drum(b,[(y-.07,r-.22),(y-.04,r),(y+.04,r),(y+.07,r-.22)],copper if y>.9 else steel,n=32,cap=False)
            for i in range(26):
                a=i*2.4;r=.69*(i/26)**.5
                b.rock((r*cos(a),1.63+.12*(1-r),r*sin(a)),(.19,.14,.18),O,coal if i%4 else lime,1,emit=0 if i%4 else 1.05)

def mask(b):
    # Two faces share the same cranium. Eye sockets and mouth sit well behind the lips.
    low=far(b)
    plate(b,[(-5.2,31),(-3.1,34),(3.1,34),(5.2,31),(4.3,25),(2,22),(-2,22),(-4.3,25)],3.45,3.47,pit,O,.55)
    plate(b,[(-3,24),(3,24),(2.4,19.6),(0,18.3),(-2.4,19.6)],3,3.1,pit,O)
    plate(b,[(-1.25,32),(0,36.9),(1.25,32),(.55,27),(0,25.8),(-.55,27)],5.32,2,steel,I,.31)
    for s in both:
        with mirror(b,s):
            blade(b,[(3,30,1.7,1.9,1.7),(5.9,33,2.4,1.72,1.52),(7.5,36,3,1.2,1.09),(7.4,39.4,3.8,.69,.63),(5.8,43.2,4.8,.03,.02)],rust,O,4,True)
            plate(b,[(.22,30),(1.15,34.8),(4.6,34),(5.58,32.4),(4.72,30.6),(1,28.6)],4.45,2.9,iron,I,.38)
            plate(b,[(.55,29.3),(4.06,30.55),(5.95,32.1),(4.6,29.7),(1.13,27.36)],5.31,2,edge,I,.27)
            plate(b,[(1,27.16),(4.05,29),(3.3,27.43),(1.72,26.62)],3.57,.31,lime,P,emit=1.55)
            plate(b,[(1.2,25.95),(3.42,27.1),(5.56,29.52),(4.7,25),(3.1,22.76),(2.71,25.18)],4.77,2.8,steel,I,.26)
            plate(b,[(.22,24.6),(.91,26.9),(2.53,25.42),(2.91,23.7),(.19,23.35)],5.14,2,grey,I,.21)
            plate(b,[(.01,20.2),(2.42,20.68),(3.58,23.2),(2.72,19.23),(.01,17.31)],4.4,2.34,iron,I,.24)
            if not low:
                plate(b,[(2.5,21.4),(4.38,25.4),(4.65,23.6),(2.6,19.66)],3.73,2.5,rust,I)
                plate(b,[(.13,31.65),(.18,35.5),(1.9,37.7),(1.16,32.66)],4.86,1.87,copper)
                plate(b,[(.72,30.1),(3.74,31.31),(5.68,33.42),(4.7,31.13),(.87,29.45)],4.97,.87,rust)
                for x,y,z in [(1.37,30.9,4.5),(2.6,31.4,4.51),(3.8,32.35,4.52),(1.25,28.26,5.32),(2.81,29.12,5.32),(4.24,29.9,5.32),(3.85,25.81,4.8),(4.36,26.9,4.81),(1.34,24.36,5.19),(2.28,24.56,5.18),(1.2,19.63,4.46),(2.1,20.02,4.46)]:
                    stud(b,x,y,z,.16)
                for j in range(4):
                    with b.at((5.42+.52*j,32.52+.79*j,2.24+.18*j),(10,0,-37)):
                        drum(b,[(-.19,1.92-.14*j),(.05,2.04-.14*j),(.25,1.9-.14*j)],iron if j%2 else copper,n=16,cap=False)
            for j in range(1 if low else 4):
                x=(2.36,.35,1.06,1.73)[j]
                y=23.62+.14*x
                h=(3.07,1.28,1.51,1.73)[j]
                blade(b,[(x,y+.45,4.4,.5,.56),(x,y-.47,4.58,.42,.42),(x-.12,y-h*.69,4.67,.25,.25),(x-.29,y-h,4.92,.03,.03)],khaki,BONE,1,True)
                if j:
                    blade(b,[(x,19.46,4,.42,.46),(x,20.36,4.19,.33,.29),(x+.11,21.18+j*.08,4.53,.03,.04)],khaki,BONE,1,True)
            chain(b,(4.32,30.26,2.35),(13.35,40.1,1.53),1.24,.38,8,steel)
            if not low:
                chain(b,(3.62,23.73,1.86),(11.32,27.82,3.17),2,.24,9,rust)
                for x,y,z in [(4.51,30.72,3.86),(3.74,23.9,3.84)]:
                    rod(b,(x,y,1.18),(x,y,z),.64,rust,12)
                    stud(b,x,y,z,.56,steel)
    if not low:
        for j in range(3):
            blade(b,[(-2.56+j*.46,20-j*.68,3,.4,.49),(0,18.32-j*.61,4,.58,.53),(2.56-j*.46,20-j*.68,3,.4,.49)],rust if j==0 else steel)
        plate(b,[(-.68,20.46),(.68,20.46),(.54,18.54),(0,16.77),(-.54,18.54)],4.8,1,steel)
        for y in (28.55,30.1,31.67,33.24): stud(b,0,y,5.3,.18)

def gate():
    b,_=start(source.gate)
    for low in (False,True):
        b.cur=b.farv if low else b.k
        with b.at(r=(0,90,0)):
            for s in both:
                with mirror(b,s):
                    blocks(b,(13,2,0),(9,8,12),coal,S,.4)
                    blade(b,[(13,4,0,4.8,5.68),(12.56,15,0,3.86,4.83),(11.28,29,0,3.34,3.68),(12.9,35,0,3.6,3.04),(14.2,41,0,2.19,2.3),(13.45,45,0,1.4,1.2)],coal,S,2)
                    blade(b,[(15.7,1,0,2.18,3.78),(15,14,0,1.95,3.8),(13.9,26,0,1.99,3.23),(16.05,36,0,2.44,2.66),(16,43,0,1.94,2.25),(13.81,48.4,0,1.22,1.34),(8.31,53,0,.03,.03)],steel,I,4,True)
                    for y,x,h in [(4,16,16),(18,14.6,18)]:
                        blade(b,[(x-1,y,0,1.6,2.86),(x+1,y+6,0,2.09,2.48),(20.2,y+10,0,1.3,1.76),(22,y+h,0,.035,.03)],iron,I,3,True)
                    if not low:
                        for j,(y,r) in enumerate([(5.75,6.37),(12.1,5.52),(21.5,4.74),(28.8,4.21),(33.7,4.18),(38.2,3.79)]):
                            with b.at((13-.055*y+max(y-29,0)*.31,y,0),k=(.91,1,1)):
                                drum(b,[(-.87,r-.44),(-.61,r),(.34,r+.08),(.58,r-.27)],iron,n=16)
                                drum(b,[(-.63,r+.04),(-.46,r+.12),(-.33,r+.08)],copper,n=16,cap=False)
                                for k in range(16):
                                    with b.at(r=(0,22.5*k,0)): stud(b,0,-.03,r+.05,.21)
                        for j in range(4):
                            blocks(b,(8.5,1.11+j*1.35,0),(.58,1.3,11.8),grey if j%2 else rock,S,.13)
                        with b.at((8,0,0),(0,-90,0)):
                            for i in range(6):
                                y=6.7+i*3.62
                                plate(b,[(-3.6,y+3),(0,y+1.18),(3.6,y+3),(0,y+4)],.21,.99,iron)
                                stud(b,0,y+2.26,.23,.31)
                            chain(b,(-3.4,18,.1),(3.4,18,.1),5,.22,14)
                        for z in (-4,0,4):
                            blade(b,[(8.22,0,z,.56,.66),(8.09,3,z,.43,.58),(9,6,z,.32,.54)],iron)
            for side in (0,180):
                with b.at(r=(0,side,0)):
                    mask(b)
                    for s in both:
                        with mirror(b,s):
                            blade(b,[(10.16,3,5,1.39,1.1),(9.62,16,3.7,.99,1.3),(9.1,27,3.05,.89,1.25),(10.33,34,3.26,1.12,1.31),(12.58,41,2.87,.77,.87),(11.35,48,2,.03,.03)],iron,I,3,True)
                            if low:
                                bowl(b,(8.2,1,6.8),1.5)
                                for y in (8,16,24,32): blocks(b,(12.5,y,4.9-y*.06),(6,1.1,1.4),rust if y==16 else steel)
                                continue
                            for j in range(4):
                                a=8.48
                                for length in ([3.3,3.68,2.54] if j%2 else [1.54,3.16,3.08,1.74]):
                                    blocks(b,(a+length/2-.28,j*1.52+.48,5.91),(length-.04,1.55,1.17+b.r.random()*.34),shade(grey,b.r.uniform(.6,1.15)),S,.19)
                                    a+=length
                            for x in (9.5,16.4):
                                plate(b,[(x-.9,.2),(x+.95,.25),(x+.62,6.48),(x-.53,7.4)],6.88,1.42,iron,I,.19)
                                for y in (1,2.2,5.81): stud(b,x,y,6.89,.22)
                            chain(b,(9.64,5.87,6.75),(16.4,5.81,6.75),1.83,.17,11)
                            blocks(b,(8.2,.09,6.8),(3.26,1.95,3.25),rock,S,.34,.87)
                            bowl(b,(8.2,1,6.8),1.5)
                            blade(b,[(16,1,5.18,1.11,1.43),(15.62,10,4.82,1,1.42),(14.99,17,3.85,.97,1.14),(14.14,24,3.21,.97,1.1),(15.36,31,3.24,1.27,1.16),(17.31,38.5,2.56,.87,.91),(16.87,45,2.65,.03,.03)],steel,I,3,True)
                            for i in range(8):
                                y=6.9+i*2.77; x=12.86-y*.055; z=6.04-y*.092
                                with b.at((x,y,z),(-5,0,0)):
                                    plate(b,[(-2.62,3.36),(2.65,3.47),(2.16,.97),(.23,-.51),(-2.38,.51)],.38,1.78,iron if i%3 else rust,I,.24)
                                    plate(b,[(-2.45,1.2),(0,.25),(2.3,1.62)],.51,.61,steel)
                                    if i%3==1:
                                        plate(b,[(-.35,2.63),(-.06,1.73),(.47,1.01),(.06,2.28)],.44,.23,pit,O,.02)
                                    for dx in (-1.77,1.68): stud(b,dx,1.72,.42,.18)
                            for i in range(5):
                                x=11.9+i*.53; y=28+i*2.74; z=3.91-.2*i
                                blade(b,[(x+4,y+3,.4,1,1),(x+3.4,y+1,2.68,.95,.94),(x+.6,y,z,.85,.81),(x-2.82,y+.41,z-.33,.27,.44)],grey if i%2 else steel,I,3)
                                blade(b,[(x-2,y+1,z-.98,.26,.25),(x,y+.85,z-.55,.22,.18),(x+2.6,y+1.4,z-.95,.1,.09)],wine,I,1)
    out(b,'vl_gate')

def watch(b,h,r,kind=0):
    """Sentries range from the outlying teeth of the keep to the cage tower."""
    low=far(b)
    tiny=kind<0
    with b.at(k=(r,h/58,r)):
        if low and tiny:
            drum(b,[(-1,1.11),(33,.65),(47,.92),(52,.38)],iron,S,5)
            for a in (0,180):
                with b.at(r=(0,a,0)):
                    blade(b,[(0,39,.5,.4,.43),(0,56,1.09,.35,.28),(.2,67,.12,.02,.02)],steel,I,1,True)
            return
        drum(b,[(-.25,1.14),(6,1.06),(19,.83),(31,.69),(38,.62),(46,.79),(51,.61),(53,.42)],coal,S,8 if low or tiny else 14,colors=[rock,grey,rock,coal,wine,black,iron,black])
        drum(b,[(49,.31),(52,.32),(54.7,.29),(56,.12)],lime,P,6 if low else 12,1.23)
        if tiny and not low:
            for j in range(5):
                with b.at(r=(0,j*72,0)):
                    blade(b,[(0,49,.63,.14,.16),(.14,53,.46,.099,.117),(.18,56.8,.16,.05,.07)],iron,I,1)
        if not tiny:
            drum(b,[(50,.61),(51.6,.56),(52.2,.43)],rust,n=8 if low else 24)
            for j in range(6):
                with b.at(r=(0,60*j,0)):
                    blade(b,[(0,50,.54,.12,.1),(.14,54,.37,.084,.07),(.19,56+j%2*1.9,.09,.014,.01)],steel,I,1)
            if low:
                for y,z in [(3,1.31),(30,.94),(45,1.09)]:
                    drum(b,[(y-1.3,z-.33),(y-.99,z),(y+.77,z),(y+1.24,z-.34)],rust,n=10,cap=False)
        cnt=4 if tiny else [5,6,5][kind]
        for j in range(cnt):
            with b.at(r=(0,j*360/cnt+12,0)):
                t=67.7-(j%3)*(3 if tiny else 4.6)
                blade(b,[(-.22,-.3,1.11,.37,.33),(-.04,11,1.02,.24,.28),(.29,26,.68,.17,.23),(.31,36,.56,.15,.22),(.12,44,.87,.23,.27),(-.18,51,1.04,.19,.23),(-.32,58,.91,.13,.16),(.11,t,.19,.004,.004)],steel if j%2 else iron,I,1 if tiny else 3,True)
                if not tiny:
                    blade(b,[(-.22,0,1.21,.32,.28),(-.01,8,1.12,.29,.26),(.04,14,1.45,.17,.17),(.19,21-j%2*4,1.54,.014,.01)],iron,I,2,True)
                    if not low:
                        blade(b,[(0,34,.64,.19,.17),(-.24,41,.98,.26,.21),(-.46,47,1.27,.2,.18),(-.52,54+j%2*5,1.43,.01,.009)],rust,I,2,True)
                if not low and not tiny:
                    with b.at(r=(0,180/cnt,0)):
                        for y,z in ((5,1.01),(12,.89),(19,.8),(26,.7),(33,.62),(40,.71)):
                            with b.at((0,y,z)):
                                plate(b,[(-.43,5),(-.29,.64),(.03,-1.74),(.4,.89),(.45,5.2)],.092,.28,rust if y==33 else iron,I,.083)
                                for x in (-.22,.22):
                                    with b.at((x,1.27,.1),k=(1,6,1)):stud(b,0,0,0,.047)
                        with b.at((0,43,.75)):
                            plate(b,[(-.27,0),(.24,-1.4),(.23,6),(-.24,7)],.08,.19,pit,O)
                            plate(b,[(-.19,.6),(.04,.18),(.18,4.2),(-.14,5.2)],.11,.13,lime,P,emit=1.12)
                            for x in (-.15,0,.15):rod(b,(x,0,.06),(x+.08,6,.12),.044,steel,5)
        if low: return
        for y,z in [(3,1.25),(16,1.06),(30,.89),(38,.85),(45,1.01),(50,.96)]:
            if tiny:
                if y in (3,30,45):continue
                drum(b,[(y-1,z-.05),(y,z+.02),(y+.9,z-.05)],rust if y==30 else iron,n=9)
            else:
                drum(b,[(y-1.7,z-.18),(y-1.15,z+.03),(y+.49,z+.05),(y+1,z-.12)],iron,n=18,colors=[black,steel,iron,rust])
                drum(b,[(y-.86,z-.025),(y-.59,z+.078),(y-.23,z-.023)],copper,n=18,cap=False)
                for j in range(9):
                    with b.at((0,y,0),(0,j*40,0),(1,6,1)): stud(b,0,.04,z+.04,.048,edge)

def sector(b,y,h,r,R,half,c,l=S):
    # One course of the annulus, with the radial joints left open to the eye.
    a=half
    p=np.array([[r*sin(-a),r*cos(a)],[R*sin(-a),R*cos(a)],[R*sin(a),R*cos(a)],[r*sin(a),r*cos(a)]])
    skin(b,[[(x,yy,z) for x,z in p] for yy in (y,y+h)],c,l)

def seat(b):
    for y,r in ((14,8.4),(14.8,6.2)):
        drum(b,[(y,r),(y+.65,r),(y+.8,r-.14)],rock if y==14 else iron,S,8)
    with b.at((0,15.6,0)):
        blocks(b,(0,1.25,-.19),(5.65,2.62,4.92),coal,S,.42,.84)
        for x in range(-2,3):
            plate(b,[(x-.46,2.56),(x+.46,2.56),(x+.31,1.32),(x,.31),(x-.36,1.18)],2.42,.83,iron if x%2 else rust)
            stud(b,x,1.99,2.44,.15)
        blocks(b,(0,2.88,0),(6.26,1,5.15),steel,I,.25)
        blocks(b,(0,3.45,.28),(4.9,.58,4.21),wine,'leather',.18)
        plate(b,[(-2.3,2.7),(-2.75,8.22),(0,13.53),(2.75,8.22),(2.3,2.7)],-1.4,1.44,iron,I,.44)
        plate(b,[(-1.82,3.61),(-1.76,7.62),(0,10.51),(1.76,7.62),(1.82,3.61)],-1.08,.55,wine,'leather',.29)
        for s in both:
            with mirror(b,s):
                for j in range(3):
                    x=1.3+j*1.13
                    blade(b,[(1+j*.62,1,-1.88,.79,.94),(x,6.56,-2.33,.74,.78),(x+.7,9.35-j*.4,-2.58,.63,.67),(x+.24,14-j*1.61,-3,.02,.03)],steel if j!=1 else rust,I,3,True)
                blade(b,[(2.87,0,2.1,.61,.68),(2.58,3.68,1.74,.62,.69),(2.84,5.1,1.82,.83,1),(3.48,7.1,2.6,.03,.04)],iron,I,3,True)
                blocks(b,(2.67,4.67,.16),(1.32,.87,4.68),rust,I,.2)
                for y in (.56,1.51,2.52,3.38,4.31): stud(b,2.66,y,2.38,.21)
                chain(b,(2.71,4.65,2.07),(3.54,.05,-1.1),.64,.123,8)
                for j in range(4):
                    blade(b,[(.02,4.1+j*1.18,-1.06,.12,.12),(1.62,4.83+j*1.18,-1,.19,.22),(2.84,6.5+j*1.18,-1.87,.1,.11)],copper,I)
        for j in range(7):stud(b,j*.8-2.4,2.94,2.59,.146)
        for j in range(3):
            plate(b,[(-.2,8.66+j),(.21,8.66+j),(0,9.28+j)],-.92,.6,lime,P,emit=1.18)

def throne():
    b,ref=start(source.throne)
    b.lean=True
    for low in (False,True):
        b.cur=b.farv if low else b.k
        for k,(a,h,r) in enumerate(zip([.55,1.,2.15,2.6,3.7,4.15],[52,38,64,44,56,40],[5.4,4.6,6,4.8,5.6,4.6])):
            R=58+k%2*6
            with b.at((cos(a)*R,0,sin(a)*R),(0,90-np.degrees(a),0)):
                watch(b,h,r,-1)
        for r,y,top in [(41,-4,10),(36,10,14)]:
            drum(b,[(y,r),(top,r)],rock if y<0 else grey,S,16,phase=pi/16,cap=low)
            if not low:
                for j in range(16):
                    with b.at(r=(0,22.5*j,0)):
                        u=r*sin(pi/16);v=r*cos(pi/16)
                        b.tri([[(-u,top,v),(u,top,v),(0,top,0)]],None,None,S,rock if y<0 else grey)
        if low:
            drum(b,[(32,27),(72,24),(74,19),(32,21)],coal,S,16,cap=False)
            for j in range(16):
                with b.at(r=(0,j*22.5,0)):
                    if j not in (0,8): sector(b,14,18,22,29,pi/16,rock)
                    if not j%2:
                        blade(b,[(0,54,24,4,3),(0,76,28,3,4),(0,97,29,.04,.04)],iron,I,1,True)
                        plate(b,[(-1.64,55),(-.33,44),(1.48,56)],27,.8,lime,P,emit=1.2)
            for y,r in [(32,30),(58,27),(73,26)]:
                drum(b,[(y-2,r),(y,r)],rust,n=16,cap=False)
        else:
            for i in range(16):
                with b.at(r=(0,i*22.5,0)):
                    door=i in (0,8)
                    for y,h,r,R in [(14,18,22,29),(32,26,21,26.5),(58,16,20,24)]:
                        if door and y==14:continue
                        sector(b,y,h,r,R,pi/16,coal if y!=32 else black)
                        for j in range(2):
                            yy=y+h*j/2
                            sector(b,yy+.12,h/2-.23,R-.84,R+.52+.51*b.r.random(),.193,shade(rock,b.r.uniform(.76,1.3)))
                            sector(b,yy+.13,h/2-.26,r-.45,r+.72,.192,shade(grey,b.r.uniform(.57,.96)))
                        sector(b,y+h-1.93,1.82,r-.74,R+1.38,.196,iron,I)
                    if not door:
                        sector(b,-2,11,40,41.63,.194,grey)
                        sector(b,8,2,39.7,42.1,.195,iron,I)
                    with b.at((0,0,20.1),(0,180,0)):
                        if not door:
                            blade(b,[(0,14,-2,1.96,1.42),(0,25,-1,1.28,1.26),(0,42,0,.94,1.09),(0,61,1,1.9,1.64),(0,72,3,.32,.31)],iron,I,1)
                        if i%2:
                            for j in range(3):
                                blade(b,[(-4,34+7*j,-.4,.45,.61),(-1,31+7*j,.81,.58,.73),(2,33+7*j,.52,.42,.53),(4,36+7*j,-1,.19,.24)],rust,I,1)
                    if i%2==0:
                        plate(b,[(-4,70),(-3.2,38),(0,31),(3.2,38),(4,70)],27,4,iron,I,.54)
                        plate(b,[(-2.4,63),(-2,48),(0,42),(2,48),(2.4,63)],27.48,2,pit,O,.31)
                        plate(b,[(-1.75,58),(-.7,47),(.42,46),(1.27,57)],27.6,.8,lime,P,emit=1.22)
                        for j in range(4):
                            blade(b,[(-3.3,52+j*3,26.7,.55,.56),(0,48+j*3,28.2,.47,.61),(3.3,52+j*3,26.7,.52,.62)],steel,I,1)
                        blade(b,[(0,59,24,3.77,2.8),(0,74,26,3.1,2.95),(1,86,30,2.08,2),(1.5,96,29,.04,.03)],iron,I,2,True)
        for a in (0,180):
            with b.at(r=(0,a,0)):
                if low:
                    with b.at((0,6.1,53.5),(22,0,0)):blocks(b,(0,0,0),(20,1.8,40),grey,S)
                    continue
                # Same 34 rises, 37 m run and 20 m clear stair as the original.
                for i in range(34):
                    h=(i+1)*15/34
                    with b.at((0,h,72-(i+.5)*37/34),(0,90,0)):
                        skin(b,[[(x,y,z) for x,y in [(-.55,-.6),(-.55,-.09),(-.45,0),(.55,0),(.55,-.6)]] for z in (-10,-3.33,3.33,10)],shade(grey,b.r.uniform(.7,1.18)),S)
                for s in both:
                    with mirror(b,s):
                        with b.at((10.58,6.45,53.5),(22.08,0,0)):
                            blocks(b,(0,0,0),(1.56,1.86,40),iron,I,.22)
                            for j in range(8):blocks(b,(0,.88,j*5-17.5),(1.64,.42,4.92),rock,S,.16)
                        for j in range(5):
                            with b.at((10.82,j*3,70-j*7.74)):
                                blade(b,[(0,-1.6,0,1.13,1.53),(.17,1.3,0,1.13,1.38),(.48,2.35,0,.82,.91),(1,4.76,-1,.01,.01)],iron,I,1,True)
                                stud(b,.18,1.24,1.43,.28)
                        blocks(b,(6.35,23,26.36),(2.62,18,6.45),iron,I,.35,.72)
                        for j in range(5):
                            plate(b,[(5.32,15+j*3.5),(8.56,14+j*3.5),(7.86,18+j*3.5),(5.23,19+j*3.5)],30.36,2,steel if j%2 else rust)
                            stud(b,6.58,16.51+j*3.5,30.4,.27)
                        blade(b,[(5.61,30,28,1.33,2),(7,33,29,1.17,1.36),(9.51,35,30,.98,1),(11.1,43.1,30,.06,.05)],steel,I,3,True)
                        bowl(b,(9.6,14,34.6),2)
                plate(b,[(-6.7,32),(0,30),(6.7,32),(0,42)],30.4,5.3,steel,I,.62)
                plate(b,[(-3.8,33),(0,29),(3.8,33),(0,43)],31.26,2.4,rust,I,.39)
                plate(b,[(-3,33.2),(0,29.31),(3,33.2),(0,41.14)],31.58,1.14,black,I,.32)
                for s in both:
                    with mirror(b,s):
                        blade(b,[(.06,29.56,31.6,.14,.24),(1.77,33.14,31.62,.39,.41),(.74,34.89,31.63,.34,.36),(1.07,36.27,31.56,.29,.31),(2.92,38.24,30.61,.04,.06)],steel,I,2)
                        blade(b,[(.19,32,31.59,.09,.14),(.72,33.4,31.7,.15,.23),(.25,34.48,31.72,.16,.21),(.19,38.89,31.57,.07,.07)],copper,I,1)
                        for j in range(3):stud(b,2.78-.41*j,33.66+1.24*j,31.26,.171)
                blade(b,[(0,29.31,30.92,.33,.47),(0,30.17,31.53,.32,.36),(0,31.74,31.74,.02,.04)],steel,I,2,True)
        for k in range(8):
            with b.at(r=(0,22.5+k*45,0)):
                h=126+k%2*14
                blade(b,[(0,-.95,43,3.62,7),(0,14,35,3.08,7.83),(0,34,30,2.53,5.46),(0,56,26.42,2.19,4.13),(0,71,24.73,2.47,3.5),(2,85,32,3.83,5.05),(4,104,33,3.12,3.96),(4,117,27,1.86,2.75),(0,h,16,.06,.03)],steel,I,3,True)
                if low: continue
                for j,(y,r) in enumerate([(0,46),(20,37),(42,30),(64,26)]):
                    blade(b,[(0,y,r-2,3.26,3.13),(0,y+8,r+2,2.97,3.45),(0,y+14,r+7,2.13,2.7),(0,y+25+j,r+9,.06,.06)],iron,I,2,True)
                    with b.at((0,y+5,r+.83),k=(1,1,1.27)):
                        drum(b,[(-1.63,3.1),(-1.21,3.74),(.95,3.72),(1.41,3.2)],rust,n=12)
                        for x in (-1.3,0,1.3):stud(b,x,0,3.5,.34)
                for j in range(4):
                    y=68+j*6
                    blade(b,[(-9,y+4,24+j,1.09,1.32),(-4,y,29+j*2,1.88,1.64),(3,y+1,31+j*1.89,1.62,1.76),(8,y+6,26+j,1.11,1.07)],rust if j==0 else iron,I,2)
        if not low:
            seat(b)
            for a in np.arange(4)*pi/2+pi/4:bowl(b,(cos(a)*16.5,14,sin(a)*16.5),1.4)
    for g in (b.k,b.farv):
        for d in g['s']:d['p'][...,1]=np.maximum(-4,d['p'][...,1])
    out(b,'vl_throne')

def tower(i):
    b,ref=start(source.towers_,i)
    h,r=[(58,6.2),(44,7.4),(74,7)][i]
    for low in (False,True):
        b.cur=b.farv if low else b.k
        blocks(b,(0,-2,0),(r*2.7,4.6,r*2.7),rock,S,.3)
        watch(b,h,r,i)
        if not low:
            n=[5,6,5][i]
            for j in range(n):
                with b.at(r=(0,j*360/n+12,0)):
                    for t in range(3):
                        with b.at((0,1.3+t*1.84,1.43*r-t*.11)):
                            plate(b,[(-1.77,1.12),(1.61,1.07),(1.44,-.65),(.21,-1.39),(-1.56,-.65)],.18,2,iron if t%2 else grey,I,.23)
                            for x in (-1.02,1.02):stud(b,x,.24,.22,.21,copper)
                if i!=1:
                    with b.at(r=(0,j*360/n+48,0)):
                        chain(b,(-.71*r,4.73,1.14*r),(.71*r,4.73,1.14*r),1.82,.17,9,steel)
        if i==1:
            for a in (.6,2.7,4.8):
                with b.at((cos(a)*r*1.5,0,sin(a)*r*1.5),(0,-np.degrees(a),0),(1.06,1,1)):
                    watch(b,h*.5,r*.42,-1)
                    blade(b,[(0,10,0,1.9,1.9),(-2,14,0,1.3,1.72),(-7,16,0,.82,1.43)],iron,I,1)
        if i==2:
            for j in range(5):
                with b.at(r=(0,90-72*j,0)):
                    y=38.5-4*(j%2)
                    blade(b,[(0,38,4,1.16,1.52),(0,45,9,.94,1.16),(.2,48,14,.71,.84),(0,46,16,.25,.28)],rust,I,2,True)
                    rod(b,(0,y+3,16),(0,46.3,16),.15,iron,5)
                    with b.at((0,y,16)):
                        if low:
                            drum(b,[(0,1.55),(3.4,.97)],iron,n=5)
                            continue
                        drum(b,[(-.24,1.35),(-.11,1.78),(.24,1.72)],rust,n=12)
                        drum(b,[(2.74,1.26),(2.82,1.52),(3,1.17)],copper,n=12,cap=False)
                        for k in range(8):
                            with b.at(r=(0,45*k,0)):
                                b.loft([((0,h,z),.102,.102) for h,z in [(0,1.49),(1.22,1.71),(2.86,1.36),(3.67,.07)]],I,steel,5,False)
                        b.rock((0,.51,0),(.82,.69,.61),BONE,khaki,1)
    out(b,'vl_tower_'+str(i))

def wall(i):
    b,ref=start(source.wall_,i)
    for low in (False,True):
        b.cur=b.farv if low else b.k
        # Original flush end sections (the adjoining seam is at +/-12).
        skin(b,[[(x,y,z) for y,z in [(-3,-2.6),(-3,2.6),(9.5,1.6),(9.5,-1.6)]] for x in range(-12,13,4)],coal,S)
        for side in (0,180):
            with b.at(r=(0,side,0)):
                if not low:
                    for j in range(6):
                        y=.49+1.6*j
                        with b.at((0,y,2.29-.08*y),(-4.58,0,0)):
                            x=-11.9
                            while x<11.4:
                                d=b.r.uniform(2.3,4.48)
                                if x+d>10.45:d=11.9-x
                                plate(b,[(x,-.65),(x+d-.17,-.79),(x+d-.05,.49),(x+d-.4,.79),(x+.22,.74)],b.r.uniform(.16,.39),.68,shade(grey,b.r.uniform(.52,1)),S,.15)
                                if j in (1,4) and x < -6:
                                    plate(b,[(x+.3,.62),(x+.57,.3),(x+.61,-.54),(x+.8,.28)],.39,.4,coal,O,.04)
                                x+=d
                for j in range(5):
                    with b.at((-9.55+4.78*j,0,0)):
                        h=12.54+j%2*2.1
                        blade(b,[(0,-2,2.65,1.17,.67),(0,4,2.39,.84,.63),(.19,7.8,1.93,.72,.66),(0,10.68,2.41,.62,.52),(-.37,h,1.69,.02,.01)],iron,I,3,True)
                        if not low:
                            for k in range(3):
                                with b.at((0,1+k*3,3.08-k*.19)):
                                    plate(b,[(-.95,1.88),(.92,1.92),(.79,.25),(0,-1.06),(-.84,.02)],.15,1.32,rust if k==1 else iron)
                                    for x in (-.45,.45):stud(b,x,.94,.16,.16)
                        if j==4:continue
                        blocks(b,(2.39,8.73,1.96),(4.66,.67,.56),steel,I,.08)
                        if low and (i+j)%2:
                            with b.at((2.39,3.2,2.48)):
                                plate(b,[(-.63,-.7),(.71,-.5),(.63,.91),(-.5,.71)],.1,.33,ember,P,emit=1.02)
                                rod(b,(0,-.76,.23),(0,1,.21),.17,iron,4)
                        if not low and (i+j)%2:
                            with b.at((2.39,3.24,2.46)):
                                plate(b,[(-1.29,-.88),(1.24,-.87),(1,1.78),(-1.11,1.95)],.14,.43,pit,O)
                                plate(b,[(-.62,-.6),(.82,-.42),(.63,.99),(-.51,.55)],.16,.17,ember,P,emit=1.04)
                                for x in (-.72,-.27,.18,.63):
                                    rod(b,(x,-1,.29),(x-.17,1.81,.23),.138,steel,6)
                                for y in (-.89,1.55):blocks(b,(0,y,.24),(2.51,.35,.54),rust,I,.08)
        if i:
            for j in range(6):
                with b.at((-4.3+j*1.64,0,0)):
                    blade(b,[(0,6,1.84,.77,.5),(.12,10,2,.63,.57),(-.5*sin(j),13,2.46,.48,.42),(1,15+j%2*2,.61,.03,.03)],rust,BONE,2,True)
            if not low:
                chain(b,(-4.48,11.66,2.71),(4.21,10.86,2.72),2.5,.153,14)
    out(b,'vl_wall_'+str(i))

def portal(i):
    b,ref=start(source.portals,i)
    R=[7.5,13][i];y=R+1.6
    # The luminous skin and its animated UVs stay exactly as authored.
    b.farv['e']=[d.copy() for d in ref.k['e']]
    for low in (False,True):
        b.cur=b.farv if low else b.k
        for h,t,rx,rz,n,step in [(-3,.9,1.35,.72,10,.62832),(.8,1.7,1.05,.5,8,.7854)]:
            b.prism([(cos(j*step)*R*rx,sin(j*step)*R*rz) for j in range(n)],h,t,S,rock if h<0 else grey)
        with b.at((0,y,0),k=R):
            with b.at(r=(90,0,0)):
                drum(b,[(-.148,.94),(-.149,1.13),(.148,1.13),(.148,.94),(-.148,.94)],black,O,24 if low else 48,cap=False)
            for j in range(24):
                with b.at(r=(0,0,15*j)):
                    if j in (11,12,13):continue
                    w=.139;H=1.19+.09*(j%3==0)
                    plate(b,[(-.124,.927),(.121,.928),(w,H-.045),(.04,H),(-w,H-.064)],.183,.364,iron if j%3 else rust,I,.033)
                    if low:continue
                    for side in (0,180):
                        with b.at(r=(0,side,0)):
                            plate(b,[(-.115,1.02),(.106,1.036),(.143,H-.024),(.02,H+.07),(-.142,H-.05)],.226,.128,steel if j%3 else iron,I,.024)
                            for x in (-.066,.066):stud(b,x,1.105,.228,.024)
                            if j%3==0:
                                blade(b,[(0,.94,.09,.038,.05),(0,1.1,.22,.061,.053),(.09,1.26,.19,.062,.05),(.33,1.39,.14,.006,.003)],copper,I,2,True)
            for s in both:
                with mirror(b,s):
                    if low:
                        blade(b,[(.06,1,0,.14,.13),(.21,1.42,0,.096,.09),(.12,1.65,0,.004,.004)],steel,I,1,True)
                    else:
                        for j in range(4):
                            with b.at(r=(0,0,18*j+107)):
                                blade(b,[(0,.95,.13,.052,.061),(.067,1.1,.23,.08,.08),(.32,1.34,.25,.048,.063),(.49,1.38,.22,.003,.006)],iron,I,3,True)
                    blade(b,[(1.08,-1.17,0,.31,.37),(1.39,-.69,0,.26,.36),(1.53,-.23,0,.17,.28),(1.47,.33,0,.14,.19),(1.14,.89,0,.089,.13),(.54,1.47,.05,.004,.004)],iron,I,4,True)
                    if not low:
                        blade(b,[(1,-.99,0,.23,.37),(1.28,-.61,.2,.19,.19),(1.39,-.4,.26,.105,.13),(1.58,.38,.3,.003,.003)],rust,I,3,True)
                        for j in range(4):
                            with b.at((1.33+.068*j,-.69+.151*j,0),(0,0,-19)):
                                drum(b,[(-.053,.327-.022*j),(.016,.356-.022*j),(.06,.301-.022*j)],steel if j%2 else rust,n=12)
                        chain(b,(.39,1.18,.21),(1.44,.46,.09),.29,.029,10)
                        blade(b,[(.05,1.06,.14,.12,.1),(.18,1.26,.15,.119,.104),(.22,1.47,.09,.084,.082),(.12,1.65,.01,.003,.003)],steel,I,3,True)
        for s in both:
            if not low:
                with mirror(b,s):
                    for j in range(4):
                        with b.at(((.3+j*.134)*R,.9,(.48-j*.04)*R),(0,19+j*4,0)):
                            blocks(b,(0,0,0),(.128*R,1.57,.14*R),iron if j%2 else grey,S,.16)
                            stud(b,0,.36,.071*R,.018*R)
            blocks(b,(s*R*.95,-.2,R*.62),(R*.36,2.4,R*.32),rock,S,.22,.88)
            bowl(b,(s*R*.95,1,R*.62),R/8)
    out(b,'vl_portal_'+str(i))

def forge():
    b,ref=start(source.forge)
    for low in (False,True):
        b.cur=b.farv if low else b.k
        blocks(b,(0,-1,0),(44,3,34),rock,S,.3)
        blocks(b,(0,8,-10),(34,15,12),coal,S,.5,.92)
        with b.at((0,0,6)):
            drum(b,[(.4,6.4),(3.9,5.4),(4.64,5.7),(4.76,4.92),(4.1,4.71)],iron,n=8 if low else 24,colors=[coal,iron,rust,copper,black])
            drum(b,[(4.23,4.89),(4.42,4.86)],lime,P,8 if low else 24,1.26)
            if not low:
                for j in range(12):
                    with b.at(r=(0,30*j,0)):
                        blade(b,[(0,.44,6.16,.82,.57),(0,2,6.1,.62,.55),(0,4.5,5.37,.5,.45)],rust,I,1)
                        stud(b,0,2,6.58,.24)
                        b.rock((4*cos(j*2.4),4.4,4*sin(j*2.4)),(.59,.31,.84),O,black,1)
        for k,(x,h) in enumerate([(-12,30),(-4,38),(5,33),(13,26)]):
            with b.at((x,0,-11)):
                drum(b,[(14,3.44),(h-4,1.82),(h-1,2.68),(h+.52,2.76),(h+.63,1.83),(h-.61,1.79)],iron,n=7 if low else 14,colors=[coal,rock,iron,rust,steel,pit])
                if low:
                    for j in (-1,1):
                        blade(b,[(j*1.91,h-3,0,.65,.72),(j*2.42,h,0,.63,.61),(j*3.11,h+3.61,0,.02,.03)],iron,I,1,True)
                if not low:
                    for j in range(4):
                        with b.at(r=(0,90*j+25,0)):
                            blade(b,[(0,15,2.72,.71,.92),(0,h-6,1.93,.45,.54),(0,h-1,2.51,.63,.57),(0,h+3.61,3.13,.04,.03)],iron,I,1,True)
                    for y,r in [(16.4,3.61),(h-4.1,2.43),(h-.81,2.95)]:
                        drum(b,[(y-.54,r-.71),(y-.32,r+.13),(y+.24,r+.12),(y+.52,r-.76)],rust,n=12,cap=False)
            with b.at((x,0,-4)):
                plate(b,[(-3,1),(3,1),(2.8,9),(0,13),(-2.89,9)],.58,1.83,pit,O,.3)
                plate(b,[(-2,1),(2,1),(1.83,6),(.31,8),(-1.71,6)],.72,.45,ember,P,emit=1.32)
                if not low:
                    for j in range(-2,3):
                        blade(b,[(j*.91,.36,1,.24,.24),(j*.87,7,1.1,.23,.28),(j*.43,10,.42,.16,.18)],iron,I,1)
                    for s in both:
                        with mirror(b,s):
                            blade(b,[(3.23,.5,0,.96,1.26),(3.32,8,0,.86,1.18),(2,11,.5,.87,.82),(0,13,0,.51,.69)],steel,I,1)
                    blocks(b,(0,4,1.36),(5.64,.62,.66),rust,I,.11)
        for s in both:
            with mirror(b,s):
                blocks(b,(17,5,2),(5,10,12),iron,I,.4)
                bowl(b,(19,.5,14),1.6)
                blade(b,[(17,8,2,2.14,2.3),(19.4,16,3,1.97,1.8),(17,21,4,1.66,1.68),(12,24,5,1.41,1.27),(5,25,6,.67,.71)],iron,I,3)
                rod(b,(17,14,3),(7,24,5.5),.49,rust,6)
                rod(b,(5,25,6),(5,10.87,6),.17,steel,5)
                with b.at((5,8.6+(2 if s<0 else 0),6)):
                    drum(b,[(0,1.26),(.29,1.53),(2.86,2.02),(3,1.64),(2.37,1.57)],rust,n=6 if low else 24,colors=[black,iron,rust,copper,black])
                    if not low:
                        drum(b,[(2.63,1.64),(2.75,1.64)],ember,P,16,1.22)
                        for q in both:
                            blade(b,[(0,1.56,q*1.66,.23,.22),(0,3.18,q*2.16,.16,.15),(0,5.42,0,.18,.19)],steel,I,1)
                if low:continue
                for x,y,z in [(18.9,18,3.61),(5.64,24.96,6)]:
                    with b.at((x,y,z),(90,0,0)):
                        drum(b,[(-1.7,1.15),(1.61,1.15),(1.68,1.42),(1.95,1.43),(2.12,.86)],rust,n=16)
                        with b.at((0,2.03,0),(-90,0,0)):stud(b,0,0,0,.71)
                for j in range(2):
                    blade(b,[(4.1+j*.71,3.9,8,.28,.31),(5.7+j*.81,3,10,.26,.36),(6.7+j*.76,.79,14,.32,.34),(7+j*.85,.63,16.4,.29,.31)],steel,I,1)
                b.loft([((x,y,z),.26,.23) for x,y,z in [(4.45,4.21,8),(6.13,3.06,10),(7.13,.76,14),(7.42,.62,16.21)]],P,ember,5,False,emit=1.04)
                for z in (-2,2,6):
                    blocks(b,(17,8,z),(5.57,5.17,1.04),rust,I,.18,.92)
                for j in range(3):
                    blocks(b,(17,2+j*3.02,8),(5.16,2.84,.64),rock,S,.12)
                    for x in (15.23,18.78):stud(b,x,2+j*3.02,8.41,.29)
                # Open dies for the long-beaked infantry helmets.
                for z in (1,6,12):
                    with b.at((11,.5,z),(0,8*z,0)):
                        blocks(b,(0,.83,0),(4,1.66,3.46),rock,S,.18,.87)
                        blocks(b,(0,1.82,0),(4.26,.54,3.57),rust,I,.13)
                        drum(b,[(2.08,1.27),(2.87,1.18),(3.44,.82),(3.66,.34)],steel,n=12)
                        for q in both:
                            with mirror(b,q):
                                plate(b,[(.12,2.77),(1.04,3.1),(.84,2.55),(.21,2.42)],1.19,.91,pit)
                                blade(b,[(.81,2.46,0,.31,.39),(1.27,3.12,.14,.27,.21),(1.31,4.12,-.13,.01,.01)],iron,I,1)
                        blade(b,[(0,3.29,.63,.32,.4),(0,2.87,1.34,.27,.36),(0,2.06,1.63,.05,.06)],copper,I,1)
    out(b,'vl_forge')

def engine():
    b,ref=start(source.engine)
    b.lean=True
    for low in (False,True):
        b.cur=b.farv if low else b.k
        plate(b,[(-9,2.2),(8,2.2),(10,4.6),(7,7),(-7,6.4),(-10,4.4)],3.4,6.8,black,O,.43)
        # Overlapping elytra run across the axles.
        for j in range(5):
            x=-8+j*3.53
            height=[7.2,8.58,9.1,8.52,7.48][j]
            blade(b,[(x-1,4,-3.44,1.94,.55),(x,6,-3.41,2.08,.88),(x+.44,height,0,2.4,1),(x,6,3.41,2.08,.88),(x-1,4,3.44,1.94,.55)],iron if j%2==0 else rust,I,2)
        for s in both:
            with b.at(k=(1,1,s)):
                for x in (-5,5):
                    with b.at((x,2.6,4.4),(90,0,0)):
                        drum(b,[(-.84,2.5),(-.64,2.74),(.59,2.74),(.83,2.47),(.83,1.15),(1.21,.91)],black,n=8 if low else 24,colors=[iron,black,iron,steel,coal,copper])
                        if not low:
                            with b.at((0,1.21,0),(-90,0,0)):
                                stud(b,0,0,0,.49,iron)
                                for a in np.arange(6)*pi/3:
                                    stud(b,.72*cos(a),.72*sin(a),0,.106,khaki)
                            for k in range(8):
                                with b.at(r=(0,45*k,0)):
                                    blade(b,[(0,.87,.59,.34,.19),(0,.86,2.14,.4,.23),(0,.58,2.64,.49,.25)],rust,I,1)
                                    blade(b,[(0,-.66,2.61,.49,.23),(0,0,3.13,.39,.29),(0,.68,2.63,.47,.21)],steel,I,1)
                blade(b,[(7.6,3.78,1.88,.89,.84),(10,3.2,3.13,.91,.74),(12.61,4.4,3.42,.59,.61),(14,7.31,2.71,.03,.03)],iron,I,3,True)
                if not low:
                    blade(b,[(-6.6,5.72,2.85,.86,.82),(-8.2,7.2,3.51,.61,.54),(-9.23,10.44,3.24,.03,.02)],rust,I,2,True)
                    plate(b,[(-2.66,3),(2.43,3.4),(2,5.24),(-2.38,5.86)],3.96,1.33,pit,I,.22)
                    plate(b,[(-2.1,3.56),(1.36,3.64),(1.01,4.35),(-1.62,4.92)],4.01,.31,ember,P,emit=1.04)
                    plate(b,[(-2.56,5.88),(1.99,5.53),(2.26,4.79),(-2.55,5.03)],4.46,.88,iron,I,.16)
                    plate(b,[(-2.56,3.06),(2.22,3.21),(2.1,3.68),(-2.7,3.5)],4.42,.85,rust,I,.09)
                    for x in (-1.7,-.83,.04,.91,1.78):
                        blade(b,[(x-.25,3.24,4.29,.15,.17),(x,4.26,4.38,.18,.19),(x+.38,5.42,4.2,.22,.24)],steel,I,1)
                        stud(b,x,5.24,4.51,.16)
        # Stepped, bored mortar tube with a heat shield at the breech.
        with b.at((3,10.65,0),(0,0,-71)):
            drum(b,[(-6,2.28),(-3,2.14),(-2.6,2.35),(2,1.68),(6.5,1.52),(7.3,2.24),(9,2.24),(9.42,1.89),(9.42,1.35),(6.62,1.27)],iron,n=10 if low else 24,colors=[black,iron,steel,iron,black,rust,iron,steel,coal,pit])
            drum(b,[(7.63,1.31),(7.84,1.32)],lime,P,10,1.36)
            if not low:
                for y,r in [(-3,2.44),(-.5,2.2),(3,1.91),(7.8,2.36)]:
                    drum(b,[(y-.43,r-.37),(y-.24,r),(y+.21,r),(y+.33,r-.38)],rust,n=16,cap=False)
                for a in range(0,360,60):
                    with b.at(r=(0,a,0)):
                        blade(b,[(0,6,1.43,.46,.41),(0,8,2.11,.31,.43),(0,10.21,1.57,.04,.05)],steel,I,1,True)
    out(b,'vl_engine')

def pylon():
    b,_=start(source.pylon)
    for low in (False,True):
        b.cur=b.farv if low else b.k
        drum(b,[(-2,4.2),(.78,3.69),(.9,3.6)],rock,S,8,phase=pi/8)
        drum(b,[(.8,3),(1.6,2.7),(1.8,2.6)],iron,n=6,phase=pi/6)
        drum(b,[(1.7,1.96),(2.41,1.33),(2.73,.81),(4.77,.45),(5.12,1.43),(6,1.68)],rust,n=8 if low else 24,colors=[coal,iron,copper,black,iron,steel])
        drum(b,[(5.8,1.32),(6.74,1.17),(7.53,1.13),(8.36,.64)],lime,P,8 if low else 24,1.22)
        for j in range(3):
            with b.at(r=(0,90+j*120,0)):
                if low:
                    with b.at((.15,3.46,3.94)):
                        drum(b,[(-.92,1.18),(.72,1.12)],rust,n=7)
                    rod(b,(.15,3.98,3.8),(.27,6.01,1.34),.14,steel,4)
                blade(b,[(-.34,-.72,2.91,1.11,1),(.16,3.5,4,.88,.87),(.77,7.55,3.85,.69,.72),(.54,10.43,3.28,.58,.48),(-.69,13.46,1.04,.02,.02)],iron,I,4,True)
                blade(b,[(0,1.51,1.04,.71,.59),(-.27,3.75,1,.48,.46),(.1,5.8,1.62,.53,.49),(.72,8.23,1.12,.51,.42),(.34,10.31,.54,.02,.02)],steel,I,2,True)
                if not low:
                    with b.at((.15,3.46,3.94),(4,0,-7)):
                        drum(b,[(-1.08,1.06),(-.85,1.29),(.53,1.22),(.93,.91)],rust,n=16)
                        for a in range(0,360,45):
                            with b.at(r=(0,a,0)):stud(b,0,-.18,1.24,.19)
                    chain(b,(.22,4.27,3.87),(.45,6.16,1.42),.87,.104,8)
                    for s in both:
                        with mirror(b,s):
                            blade(b,[(.17,5.54,1.51,.24,.23),(.63,6.77,1.34,.19,.2),(.7,7.66,1.11,.15,.13),(.41,8.38,.47,.07,.09)],rust,I,2)
        if not low:
            for y,r in [(.71,3.79),(1.51,2.81),(5.55,1.66)]:
                drum(b,[(y-.21,r-.46),(y-.16,r+.07),(y,r+.13),(y+.09,r-.53)],copper,n=12,cap=False)
            for j in range(3):
                with b.at(r=(0,j*120,0)):
                    blade(b,[(0,4.69,1.1,.23,.22),(.14,6.13,1.69,.16,.21),(.59,7.74,1.1,.12,.13),(.43,8.84,.54,.03,.03)],iron,I,2)
    out(b,'vl_pylon')

def brazier():
    b,_=start(source.brazier_)
    for low in (False,True):
        b.cur=b.farv if low else b.k
        drum(b,[(-1,1.51),(.12,1.31),(.35,1.2)],rock,S,6,phase=pi/6)
        bowl(b,(0,.2,0),1.35,True)
        if not low:
            for j in range(3):
                with b.at(r=(0,90+j*120,0)):
                    blade(b,[(0,-.23,.86,.41,.34),(0,.41,1.27,.33,.34),(0,1.14,1.47,.29,.22),(0,2.16,1.58,.16,.18)],iron,I,3)
                    stud(b,0,.56,1.61,.16)
                    for s in both:
                        with mirror(b,s):
                            blade(b,[(0,1.41,1.52,.18,.13),(.46,1.71,1.44,.12,.12),(.81,2.18,1.11,.07,.1)],rust,I,2)
            for j in range(18):
                with b.at(r=(0,20*j,0)):
                    stud(b,0,2.16,1.39,.079,copper)
    out(b,'vl_brazier')

def face(b,q,c,l=I,e=0):
    b.tri([[q[0],q[i],q[i+1]] for i in range(1,len(q)-1)],None,None,l,c,emit=e)

def banner():
    b,ref=start(source.banner)
    def z(x,y):return .269+.052*sin(5*x-.89*y)+.027*cos(2*y+x)+.014*cos(x*9+y)
    def hide(x,y):return np.array([x,y,z(x,y)])
    for low in (False,True):
        b.cur=b.farv if low else b.k
        drum(b,[(-1,.217),(8.87,.134),(9.61,.18),(11.4,.012)],iron,n=7 if low else 24,colors=[coal,iron,rust,ivory])
        blade(b,[(-2.24,9.49,0,.02,.02),(-1.54,8.93,0,.13,.14),(0,8.71,0,.21,.19),(1.54,8.93,0,.13,.14),(2.24,9.49,0,.02,.02)],iron,I,3,True)
        for x in (-1.44,-.77,0,.77,1.44):
            blade(b,[(x,8.17,.22,.086,.07),(x,8.6,.31,.087,.065),(x,8.84+.09*x*x,0,.081,.07)],rust,'leather',1)
            stud(b,x,8.32,z(x,8.32)+.046,.078)
        if not low:
            for y in (.23,1.42,1.61,8.72,9,9.38,9.52,9.78):
                drum(b,[(y-.092,.17),(y-.05,.216),(y+.056,.214),(y+.097,.166)],copper if y<9.1 else steel,n=16)
            for s in both:
                with mirror(b,s):
                    plate(b,[(-.05,9.1),(.43,9.33),(.16,10.23),(-.08,10.61)],.17,.28,steel,I,.06)
        n,m=(10,7) if low else (20,19)
        cloth=[]
        for i in range(m+1):
            t=i/m
            row=[]
            for j in range(n+1):
                u=2*j/n-1
                x=(1.64-.27*t+.12*sin(t*11))*u+.09*sin(8*t)
                if j in (0,n) and i%4==1:x*=.88
                y=8.45+.1*u*u-5.31*t+t**8*(.86*abs(u)-1.82+.71*sin(j*2.4)+.64*(j%3==0))
                row.append(hide(x,y))
            cloth.append(row)
        cloth=np.array(cloth)
        off=Z*.056
        for i in range(m):
            for j in range(n):
                p,q=cloth[i,j:j+2];v,u=cloth[i+1,j:j+2]
                c=shade('8e3026',(.74+.29*cos(6*i/m))*(.72 if j in (0,n-1) else 1))
                face(b,[p,v,u,q],c,'leather')
                face(b,[q-off,u-off,v-off,p-off],wine,'leather')
                for ok,a,h in [(i==0,p,q),(i==m-1,u,v),(j==0,v,p),(j==n-1,q,u)]:
                    if ok:face(b,[a,h,h-off,a-off],khaki,'leather')
        # The brand is a split hook drawn into the folds with two hot irons.
        for s in both:
            paths=[[(s*1.02,7.52),(s*.48,7.24),(s*.32,6.47),(s*.86,5.86),(s*.24,4.6),(0,3.52)],[(s*.13,7.95),(s*.11,6.01),(s*.45,5.57),(s*.12,5.01)]]
            for path in paths:
                for k,(p,q) in enumerate(zip(path,path[1:])):
                    C=np.linspace(p,q,3 if low else 6)
                    for j in ([0] if low else [0,1]):
                        w=.103 if not j else .053
                        stations=[]
                        for x,y in C:
                            width=w*(.28+.72*min(1,(y-3.5)*1.53))
                            stations.append((x,y,z(x,y)+.009+j*.024,width,.047 if not j else .039))
                        blade(b,stations,pit if not j else 'd48c55','leather',1)
        if not low:
            for i in range(1,m-3):
                for j in (0,n):
                    p=cloth[i,j]*.93+cloth[i,n//2]*.07
                    rod(b,p-Z*.07,p+X*.03+Y*.108+Z*.014,.021,khaki,5,'leather')
    out(b,'vl_banner')

def stele():
    b,ref=start(source.vl_stele)
    rect=[]
    for d in ref.k['s']:
        if d['u2'][0,0,1]:
            p=d['p'].reshape(-1,3)
            x,y,z=p.min(0);u,v,w=p.max(0)
            rect.append((x,y,u,v))
    for low in (False,True):
        b.cur=b.farv if low else b.k
        plate(b,[(-.59,-.47),(.58,-.45),(.51,1.8),(.34,2.46),(.21,2.73),(-.27,2.36),(-.52,1.96)],.239,.408,rock,S,.065)
        for j in range(5):
            p=ref.k['s'][1+j]['p'].reshape(-1,3)
            if low:
                b.rock((p.min(0)+p.max(0))/2,np.ptp(p,axis=0)/2,O,grey if j%2 else coal,1)
            else:
                b.tri(p.reshape(-1,3,3),None,None,O,grey if j%2 else coal)
        if low:
            for x,y,u,v in rect:blocks(b,((x+u)/2,(y+v)/2,.251),(u-x,v-y,.026),khaki,BONE)
            continue
        # A scanline union leaves the uncut material between letters intact.
        # Each cut has four returns and a mineral-filled bed at z=.240.
        x0=-.465;x1=max(.47,max(r[2] for r in rect)+.005)
        ys=sorted({.59,2.16}|{round(float(y),7) for r in rect for y in (r[1],r[3])})
        prev=[]
        for y,v in zip(ys,ys[1:]):
            spans=sorted((x,u) for x,a,u,h in rect if a<(y+v)*.5<h)
            holes=[]
            for x,u in spans:
                if holes and x<=holes[-1][1]:holes[-1]=(holes[-1][0],max(u,holes[-1][1]))
                else:holes.append((x,u))
            cuts=sorted({x0,x1}|{x for h in holes+prev for x in h})
            for x,u in zip(cuts,cuts[1:]):
                if u-x<1e-8:continue
                current=any(l<=(u+x)/2<=r for l,r in holes)
                before=any(l<=(u+x)/2<=r for l,r in prev)
                z=.240 if current else .279
                face(b,[(x,y,z),(u,y,z),(u,v,z),(x,v,z)],'b5e378' if current else '514c52',P if current else S,1.04 if current else 0)
                if before!=current:
                    q=[(x,y,.279),(u,y,.279),(u,y,.24),(x,y,.24)]
                    face(b,q if current else q[::-1],coal,S)
            for l,r in holes:
                for x in (l,r):
                    q=[(x,y,.24),(x,v,.24),(x,v,.279),(x,y,.279)]
                    face(b,q if x==l else q[::-1],coal,S)
            prev=holes
        for s in both:
            with mirror(b,s):
                blade(b,[(.53,.05,.13,.11,.181),(.508,.73,.154,.049,.154),(.499,1.88,.187,.049,.12),(.425,2.23,.18,.056,.113),(.23*s,2.7,.16,.014,.03)],grey,S,2)
                for j in range(4):
                    blade(b,[(.31,.41,.25,.051,.046),(.53,.49+j*.018,.16,.038,.031),(.69,.92-j*.14,.05,.006,.008)],iron,I,1)
        for y in (.55,2.195):blocks(b,(0,y,.236),(.95,.086,.12),grey,S,.018)
        blade(b,[(-.4,2.19,.195,.065,.081),(-.03,2.42,.218,.047,.061),(.21,2.73,.15,.009,.01)],grey,S,2)
        for y in (.58,2.19):
            for x in (-.422,-.32,.32,.422):stud(b,x,y,.29,.027,copper)
        for j in range(37):
            a=j*2.4
            b.rock((cos(a)*.65,.022,sin(a)*.45),(.08,.068,.079),S,grey if j%2 else coal,1)
    out(b,'vl_stele')

def spikes(i):
    b,ref=start(source.spikes,i)
    scale=[1.,1.6,2.6,.7][i]
    for low in (False,True):
        b.cur=b.farv if low else b.k
        for j,hull in enumerate(b.col):
            # The indexed pentagons on the collision blade fix both the rake and the point.
            rings=np.array([hull[1:10:2,2],hull[0:10:2,0],hull[10:20:2,0],hull[20:30:2,0]])
            if low:
                skin(b,rings,coal,O,colors=[coal,black,iron,'8797a1'])
                continue
            c=rings.mean(1)
            for k in range(5):
                for m in range(3):
                    p,q=rings[m,k],rings[m,(k+1)%5]
                    a,d=rings[m+1,k],rings[m+1,(k+1)%5]
                    V=[p,a,d,q]
                    color=shade(['272631','272e3d','3e414f','384655','1d2331'][(j+k)%5],.83+.28*m)
                    if m==2 or (k+m+j)%3==0:
                        face(b,V,color,O)
                        continue
                    # Shell fractures: a steep striking lip and a series of ripples
                    # descending to an eccentric pit in the plane of the flake.
                    normal=norm(np.cross(a-p,q-p))
                    w=np.linalg.norm(q-p)
                    v0=.13+.71*b.r.random()
                    def pos(u,v):
                        return (1-u)*((1-v)*p+v*a)+u*((1-v)*q+v*d)
                    last=np.array([p,(p+a)/2,a,(a+d)/2,d,(d+q)/2,q,(q+p)/2])
                    for radius,depth,tint in [(.94,-.025,1.75),(.72,.052,1.31),(.51,.096,.59),(.26,.144,1.32)]:
                        theta=np.arange(8)*pi/4+pi*.75
                        pts=np.array([pos(.51+radius*.48*cos(t),v0*(1-radius)+radius*(.5-.49*sin(t))) for t in theta])-normal*w*depth
                        for u in range(8):
                            v=(u+1)%8
                            face(b,[last[u],last[v],pts[v],pts[u]],color*tint,O)
                        last=pts
                    face(b,last,color*.64,O)
            face(b,rings[0],coal,O)
            face(b,rings[-1,::-1],edge,O)
        with b.at(k=scale):
            rng=np.random.default_rng(601+i)
            for j in range(3):
                a=j*2.1+1
                b.rock((cos(a)*2,0,sin(a)*2),(.9,.5,.8),F,rock,1 if low else 2,.3,.5)
            for j in range(8 if low else 27):
                a=2.4*j;r=rng.uniform(.57,2.18)
                x,z=cos(a)*r,sin(a)*r
                if i==2:x=min(1.43,x)
                w=rng.uniform(.09,.29);h=rng.uniform(.23,1.49)
                b.loft([((x,-.21,z),w,w*.72),((x*1.09,h*.42,z*1.09),w*.69,w*.4),((x*1.22,h,z*1.22),.009,.008)],O,iron,4,False,tints=[coal,black,steel])
            if not low:
                for j in range(54):
                    a=2.4*j;r=rng.uniform(.58,2.33);w=rng.uniform(.041,.27)
                    b.rock((min(1.61 if i==2 else 3,cos(a)*r),.015,sin(a)*r),(w*1.34,w*.58,w),F,shade(grey,.4+rng.random()*.69),1)
    out(b,'vl_spikes_'+str(i))

# Keep the original callable names available to the job launcher as well.
towers_, wall_, portals, brazier_, vl_stele = tower, wall, portal, brazier, stele

def build():
    gate()
    throne()
    for i in range(3):tower(i)
    for i in range(2):wall(i)
    for i in range(2):portal(i)
    forge()
    engine()
    pylon()
    brazier()
    banner()
    stele()
    for i in range(4):spikes(i)

if __name__=='__main__':
    build()

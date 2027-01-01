"""Lamplight reliquaries. Build with Blender -b -P gifts.py.
Optional -- sheet front high back night far for the inspection boards.
Design units are centimetres until packing. Positive Z faces the viewer.
"""
import os, sys, math
from math import sin,cos,pi,tau,radians,sqrt
import numpy as np
here=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,here)
from kit import B,norm,rot
from common import GAME

gold='ffc35b'
pale='ffed9b'
bronze='b95e30'
rust='783629'
copper='fa8749'
ink='191831'
slate='343756'
teal='078286'
aqua='47f5dd'
mint='b4ffef'
blue='1951a2'
azure='4ecfff'
ivory='fff0c7'
ruby='de304b'
leaf='64ce69'
pink='ff7194'
purple='793dcc'
ice='deffff'
steel='abc3d9'
lemon='ffda55'
P='paint'
M='brushed'
G='gold'
L='leather'
A=np.asarray
O=(0,0,0)
sides=(-1,1)

def xy(r,a):
    return (r*cos(a),r*sin(a))

def tri(b,t,c,l=P,e=0):
    b.tri(t,None,None,l,c,emit=e)

def ball(b,p,r,c,n=9,m=5,l=P,e=0,s=False):
    # Latitude bands meeting at single poles
    with b.at(p,k=r):
        a=np.arange(n)*tau/n
        rows=[np.stack((np.cos(a)*cos(f),np.full(n,sin(f)),np.sin(a)*cos(f)),1)
              for f in np.linspace(-pi/2,pi/2,m+1)]
        T=[]
        for j,(v,w) in enumerate(zip(rows,rows[1:])):
            for i in range(n):
                if j:T.append([v[i-1],w[i],v[i]])
                if j<m-1:T.append([v[i-1],w[i-1],w[i]])
        b.tri(T,T if s else None,None,l,c,emit=e)

def rod(b,p,q,r,c,l=M,n=8,r2=None,e=0):
    b.cyl(p,q,r,r2,l,c,n,emit=e)

def tube(b,path,r,c,l=M,n=6,e=0,loop=False,smooth=True):
    v=A(path,float)
    t=norm(np.roll(v,-1,0)-np.roll(v,1,0)) if loop else norm(np.gradient(v,axis=0))
    u=np.cross(t[0],np.eye(3)[np.argmin(abs(t[0]))])
    a=np.arange(n)*tau/n
    rows=[]
    for d in t:
        u=norm(u-d*np.dot(u,d))
        rows.append(np.outer(np.cos(a),u)+np.outer(np.sin(a),np.cross(d,u)))
    N=A(rows)
    V=v[:,None,:]+N*np.broadcast_to(r,(len(v),))[:,None,None]
    T=[];NN=[]
    for j in range(0 if loop else 1,len(v)):
        for i in range(n):
            for g in [[(j-1,i-1),(j-1,i),(j,i)],[(j-1,i-1),(j,i),(j,i-1)]]:
                T.append([V[k] for k in g]);NN.append([N[k] for k in g])
    b.tri(T,NN if smooth else None,None,l,c,emit=e)
    if not loop:
        for j,h in [(0,-1),(-1,1)]:
            tri(b,[[V[j,0],V[j,i],V[j,i+h]] for i in (range(n-1,1,-1) if h<0 else range(1,n-1))],c,l,e)

def hoop(b,p,R,r,c,l=M,n=20,k=5,e=0,angle=(0,0,0),stretch=1):
    with b.at(p,angle):
        tube(b,[(R*cos(a),R*stretch*sin(a),0) for a in np.arange(n)*tau/n],r,c,l,k,e,True)

def disc(b,x,y,z,r,h,c,l=M,n=16,e=0):
    rod(b,(x,y,z-h/2),(x,y,z+h/2),r,c,l,n,e=e)

def lat(b,profile,c,l=M,n=16,s=True,e=0):
    b.lathe(profile,l,c,n,smooth=s,emit=e)

def det(u,v):
    return u[0]*v[1]-u[1]*v[0]

def ears(v):
    ix=list(range(len(v)))
    while len(ix)>3:
        for i,j in enumerate(ix):
            a,h=ix[i-1],ix[(i+1)%len(ix)]
            x,y,z=v[[a,j,h]]
            if det(y-x,z-x)<1e-6:continue
            if any(min(det(y-x,v[k]-x),det(z-y,v[k]-y),det(x-z,v[k]-z))>=-1e-7
                   for k in ix if k not in (a,j,h)):continue
            yield a,j,h
            ix.pop(i)
            break
        else: raise ValueError(v)
    yield tuple(ix)

def relief(b,pts,z,h,c,l=P,be=0,edge=None,e=0):
    # Concave silhouette with a mitred chamfer
    v=A(pts,float)
    if sum(det(x,y) for x,y in zip(v,np.roll(v,-1,0)))<0:v=v[::-1]
    d=norm(np.roll(v,-1,0)-v)
    u=np.stack((-d[:,1],d[:,0]),1);w=np.roll(u,1,0)
    vv=v+(u+w)*be/np.maximum(.3,1+(w*u).sum(1))[:,None]
    m=len(v)
    ring=lambda p,k:np.column_stack((p,np.full(m,z+k)))
    rows=[ring(v,-h/2+be),ring(v,h/2-be)]
    if be:rows=[ring(vv,-h/2)]+rows+[ring(vv,h/2)]
    f=list(ears(vv))
    tri(b,[rows[-1][list(i)] for i in f]+[rows[0][list(i[::-1])] for i in f],c,l,e)
    T=[]
    for a,r in zip(rows,rows[1:]):
        for j in range(m):T.extend([[a[j-1],a[j],r[j]],[a[j-1],r[j],r[j-1]]])
    tri(b,T,edge or c,l,e)

def star(b,p,r,c=gold,n=4,ratio=.34,h=1,l=G,e=0):
    with b.at(p):
        v=[(*xy(r*(ratio if i%2 else 1),pi*i/n),0) for i in range(2*n)]
        tri(b,[[v[j-1],v[j],(0,0,h)] for j in range(len(v))]+
              [[v[j],v[j-1],(0,0,-h)] for j in range(len(v))],c,l,e)

def petal(b,path,ww,c,bright=None,l=P,e=0,axis=(0,0,1)):
    # Curved blade, with a high spine and a shallow keel
    a=A(path,float); t=norm(np.gradient(a,axis=0))
    u=norm(np.cross(axis,t));v=np.cross(t,u);w=A(ww)[:,None]
    strips=[a+u*w,a-v*w*.24,a-u*w,a+v*w*.45]
    for i in [0,-1]:
        if ww[i]:
            p,q,r,s=[v[i] for v in strips]
            tri(b,[[p,q,r],[p,r,s]] if i==0 else [[p,r,q],[p,s,r]],c,l,e)
    for j in range(4):
        r,s=strips[j-1],strips[j]
        T=[]
        for i in range(1,len(a)):
            if ww[i-1]:T.append([r[i-1],s[i-1],r[i]])
            if ww[i]:T.append([r[i],s[i-1],s[i]])
        tri(b,A(T)[:,::-1],bright if bright and j in (0,2) else c,l,e)

def foot(b,accent):
    lat(b,[(22,0),(24.9,1.5),(24.9,3.4),(22.5,5),(22.5,8.5),(21,10),(18,11)],ink,M,20,False)
    b.lathe([(25,2.2),(25,3.2)],G,gold,20,cap=False)
    b.lathe([(22.65,5),(22.65,8.1)],M,accent,20,cap=False)
    b.lathe([(22.9,8),(22.9,8.9),(21.5,9.5)],G,gold,20,cap=False)
    with b.detail():
        for i in range(8):
            with b.at(r=(0,45*i,0)):
                star(b,(0,6.55,22.9),2.5,pale,4,.45,.95)
    with b.far():
        lat(b,[(25,0),(23,10)],slate,M,6)

def rock(b,p,r,c,l='marble',rough=.28):
    b.rock(p,r,l,c,rough=rough,flat=.76,cuts=3)

def gem(b,p,r,c,e=.24):
    ball(b,p,r,c,6,3,P,e)

def simple(b,p,r,c,n=5,m=3,e=0):
    ball(b,p,r,c,n,m,P,e)

def envelope(b,p,angle,k=1):
    with b.at(p,(0,0,angle),k):
        b.box(O,(26,17,1.9),P,ivory,.42)
        relief(b,[(-12.7,8.3),(12.7,8.3),(0,-2)],1.3,.52,'edbf89')
        relief(b,[(-12,8.4),(12,8.4),(0,-.8)],1.63,.24,'fffadd')
        disc(b,0,.1,2.1,2.18,1,ruby,P,9)
        star(b,(0,.1,2.75),1.34,pale)


def kp_library(b):
    # Ragged deckle edge against a gilt margin. The ends roll in opposite directions.
    rows=[(-27,8),(-30,12),(-34,11),(-35,6),(-33,2),(-29,0),(-22,-1),(-14,-1),
          (-7,-.6),(-2,0),(5,.4),(12,.3),(20,0),(26,-1),(31,-4),(33,-8),(32,-12),(29,-14),(27,-12)]
    grid=[]
    for j,(y,z) in enumerate(rows):
        x=-22-b.r.uniform(0,5)
        grid.append([[a,y+.07*a,z+.04*a] for a in (x,-20,-19.3,19.3,20,23)])
    v=A(grid)
    for j in range(1,len(v)):
        for i,c in enumerate(['e4ad70',bronze,ivory,bronze,'f1cd87']):
            p,q,r,s=v[j-1,i],v[j-1,i+1],v[j,i+1],v[j,i]
            tri(b,[[p,q,r],[p,r,s]],c)
            tri(b,[[p,r,q],[p,s,r]],'deb579' if i!=2 else 'f4d299')
    # Broken ink washes follow the bend in the paper
    for j in [6,7,8,10,11,12,13]:
        for side in sides:
            with b.detail():
                for a,x,w in [(.15,-16,b.r.uniform(9,23)),(.58,-11,b.r.uniform(10,26))]:
                    if j in (10,11,12) and side==1:w=5
                    if side>0 and j==7:continue
                    y,z=A(rows[j])*(1-a)+A(rows[j+1])*a
                    def on(t,h):
                        return (t,y+.07*t+h,z+.04*t+side*.34)
                    p,q,r,s=on(x,0),on(x+w,.15),on(x+w-1,.65),on(x+1,.95)
                    tri(b,[[p,q,r],[p,r,s]] if side==1 else [[p,r,q],[p,s,r]],'654345')
    tube(b,[(-19,-22,-1),(-9,-13,0),(5,-6,2),(10,1,3),(4,4,3),(0,1,3)], [.2,1.1,2.1,1.5,.8,.2],ink,P)
    for x,y,r in [(6,-5,3),(12,-2,1.2),(10,-10,.8),(-8,-14,2),(-14,-19,1.3)]:
        z=.1+x*.04
        ball(b,(x,y,z),(r,r*1.3,1.5),ink,8,4,s=True)
        gem(b,(x-r*.26,y+.6,z+1.35),(.47,.65,.22),azure)
    for x,y,z in [(-14,17,.02),(14,-17,.03)]:
        for k in sides:
            star(b,(x,y,z+.53*k),3,bronze,4,.31,.46)
    with b.at((4,6,4),(7,-9,-19),1.08):
        for k in sides:
            with b.at(r=(0,-33 if k>0 else 47,0),k=(k,1,1)):
                for wing,cols in [([(1,3),(10,12),(24,18),(22,8),(18,3),(10,0),(1,-2)],
                                    [gold,'fffad4','ffdf91',ivory,'d28b4c']),
                                   ([(1,1),(14,-1),(15,-8),(10,-15),(8,-10),(1,-5)],
                                    ['e9ad55',ivory,'fad391','ce793c'])]:
                    root=(1,-2,0)
                    for j,c in enumerate(cols):
                        p=(*wing[j],j%2*2);q=(*wing[j+1],(1-j%2)*2)
                        tri(b,[[root,q,p],[root,p,q]],c)
                tube(b,[(1,3,0),(10,12,2),(24,18,0)],.48,ink,n=4)
                for x,y,r in [(15,9,3.1),(10,-6,2.1)]:
                    disc(b,x,y,1.6,r,1.4,ink,P,8)
                    star(b,(x,y,2.4),r*.78,aqua,e=.4,l=P)
                tube(b,[(0,6,0),(2,10,1),(5,12,2)],[.48,.3,.15],ink,n=4)
        ball(b,O,(2.4,8.2,2.6),ink,8,5)
        gem(b,(0,6,0),2.7,teal)
        star(b,(0,2,2.8),2.4,pale)
    with b.far():
        relief(b,[(-25,-34),(23,-31),(23,33),(-25,30)],0,4,ivory)
        for k in sides:
            with b.at((4,7,4),(0,-k*35,-19),k=(k,1,1)):
                relief(b,[(0,3),(24,17),(20,5),(12,0),(15,-8),(9,-15),(0,-4)],1,3,gold)
        simple(b,(4,9,8),(4,12,4),ink,4,2)

def breaker(b):
    # A curling breaker with a hollow throat, nested colour bands and flying foam
    path=[(-15,0,0),(-17,9,0),(-17,20,0),(-13,30,0),(-5,37,0),(5,39,0),(14,35,0),(18,28,0),(16,23,0)]
    widths=[14,13,11,9,7,5,4,3,0]
    petal(b,path,widths,blue,'147ead')
    for k in sides:
        with b.at(k=(1,1,k)):
            petal(b,[(x+1,y,1+w*.42) for (x,y,z),w in zip(path,widths)],
                  [0,7,7,6,4,3,2,1,0],teal,'2ce2d0')
            tube(b,[(-23,3,3),(-24,19,3),(-19,30,3),(-9,39,3),(0,42,3)],
                 [1,1.1,1.4,.8,.18],azure,P,5,.22)
    for x,y,r in [(-5,42,2.8),(1,43,3),(7,42,4),(13,39,3.9),(17,35,4.3),(19,30,3.6),(20,24,2),(23,19,1.4),(24,36,1.7)]:
        ball(b,(x,y,0),r,ice,6,3,e=.18)
    for i in range(3):
        with b.at((0,0,3*i-3)):
            petal(b,[(-28+i*3,7,0),(-13,7,4),(1,4,5),(17,6+i*1.6,4),(28-i,13+i,1)],[0,7,5,4,0],
                  [blue,teal,azure][i],[teal,azure,mint][i])

def kp_tide(b):
    lat(b,[(15,-32),(19,-30),(23,-25),(27,-17),(27.4,-13)],blue,P,20)
    lat(b,[(16,-33),(19,-32),(19,-29)],gold,G)
    lat(b,[(27.6,-15),(27.9,-12.7)],aqua,P,20,e=.25)
    with b.at((-6,-16,0),k=.72):breaker(b)
    with b.at((12,-14,5)):
        rock(b,(0,1,0),(8,4.8,6),slate)
        rod(b,(0,3,0),(0,20,0),4.3,ivory,P,9,2.6)
        rod(b,(0,9,0),(0,13,0),3.9,ruby,P,9,3.42)
        rod(b,(0,19,0),(0,21,0),4,ink,M,9)
        rod(b,(0,21,0),(0,26,0),2.6,lemon,P,8,e=1)
        rod(b,(0,26,0),(0,30,0),4.4,ruby,M,9,.45)
        gem(b,(0,30,0),1.05,gold)
        for s in sides:b.box((0,6,3.9*s),(1.6,3,.6),P,ink)
    for angle in [0,36,144]:
        for k in sides:
            with b.at(r=(0,angle,0),k=(k,1,1)):
                tube(b,[(18,-30,0),(25,-22,0),(29,-12,0),(29,0,0),(26,10,0),(20,17,0),(9,23,0),(9,27,0)],
                     1.45 if not angle else .78,azure if not angle else teal,P,5,.22)
                if not angle:
                    tube(b,[(27,2,1),(24,10,1),(19,15,1)],[.5,1.2,.28],ice,P,5,.5)
    lat(b,[(10,22),(10,27),(13,28),(13,32),(11,33)],teal,P,16)
    lat(b,[(11,23),(11,26)],gold,G)
    lat(b,[(9,32),(10,40),(9,41)],'bf7544',L,12,False)
    star(b,(0,24,11.4),4,gold)
    for k in sides:
        with b.at(k=(1,1,k)):
            for x,y,r in [(-4,-22,2),(-10,-18,1.15),(6,-25,1),(13,-19,2.6)]:
                z=sqrt((27+(y+17)*.44)**2-x*x)
                gem(b,(x,y,z),r,aqua,.38)
            star(b,(12,-6,0),1.8,pale,l=P,e=.7)
    with b.far():
        simple(b,(0,-4,0),(32,30,32),teal,8,4)
        rod(b,(0,18,0),(0,39,0),11,gold,n=6)
        simple(b,(10,10,24),4,lemon,4,2,1)

def kp_orchard(b):
    b.loft([((0,y,0),r,r*.86) for y,r in [(-17,2),(-11,10),(0,16),(10,14),(16,9),(20,3)]],
           L,rust,14,tints=[bronze,copper,'b64224',rust,'552237',bronze])
    for i in range(7):
        with b.at(r=(0,i*360/7,0)):
            petal(b,[(0,-11,8),(-3,-2,14.1),(-2,5,13.8),(0,12,11)],[0,3.55,2.5,0],'df5f23',bronze,L)
            h=[37,31,40,34,37,32,34][i]
            tube(b,[(0,10,9),(1,17,9),(5,22,12),(7,h-8,18),(4,h,20)],
                 [4,3.4,2.7,1.9,.16],bronze,L,7)
            tube(b,[(5,22,12),(1,25,18),(-3,26,22),(-6,31,24)],[2.1,1.5,.95,.13],copper,L,5)
            tube(b,[(0,-14,6),(-3,-6,12),(-2,1,14),(1,9,13),(2,16,10),(4,21,14)],
                 [.2,.9,1.35,1.1,.9,.16],gold,G,5)
            gem(b,(5,h-1,20),1.55,lemon,.6)
            petal(b,[(1,12,9),(-5,16,12),(-10,21,15),(-12,26,17)],[0,4.6,3,0],teal,leaf)
    tube(b,[(0,-12,0),(0,-19,0),(4,-23,0),(4,-27,0)],[3.6,2.4,1.9,2.5],teal)
    with b.at((4,-26,0),(-27,0,0)):
        for i in range(8):
            with b.at(r=(0,i*45,0)):
                petal(b,[(0,1,0),(0,-2,6),(0,-7,11),(0,-6,16)],[0,3.7,4.8,0],ruby,pink,e=.42,axis=(0,1,1))
                petal(b,[(0,1,1),(0,-2,4),(0,-8,6),(0,-12,6)],[0,2.6,2.5,0],pink,ivory,e=.6,axis=(0,1,1))
        ball(b,(0,-8,0),(5,7,5),lemon,8,4,e=.95)
    with b.far():
        simple(b,O,(17,20,15),bronze,6,3)
        for x in [-1,0,1]:
            rod(b,(x*6,12,0),(x*19,38,x*8),5,copper,n=3,r2=.6)
        simple(b,(3,-28,0),(15,14,15),pink,5,3,.45)

def kp_clockwork(b):
    # Hinged lid with a matching engraved sun inside and out
    with b.at((0,-7,0)):
        disc(b,0,0,0,27,9,bronze,n=32)
        for k in sides:
            hoop(b,(0,0,k*4),25.1,2.4,gold,G,32,6)
        disc(b,0,0,4.6,23.6,1.6,'132745',P,32)
        hoop(b,(0,0,5.5),15.9,.38,bronze,G,24,4)
        for i in range(12):
            with b.at(r=(0,0,30*i)):
                star(b,(0,19.8,5.65),3 if i%3==0 else 1.7,pale,4,.36,.82)
        for a,h,c,z in [(0,17,ivory,6.3),(-120,13.8,gold,7.7)]:
            with b.at(r=(0,0,a)):
                relief(b,[(-1,-4),(1,-4),(1,h-5),(2,h-4),(0,h),(-2,h-4),(-1,h-5)],z,1,c,M)
        gem(b,(0,0,8),2.7,ruby)
        star(b,(0,0,-5),19,gold,8,.38,2.4)
        rod(b,(-27,-7,1),(-27,7,1),2.6,gold,G,8)
        with b.at((-27,0,2),(0,119,0)):
            disc(b,24,0,0,24.8,3.6,gold,n=24)
            for k in sides:
                disc(b,24,0,1.95*k,21,.6,teal,P,20)
                star(b,(24,0,2.6*k),17,pale,8,.41,1.4)
                gem(b,(24,0,3.6*k),4.3,azure)
        lat(b,[(4,26),(5,30)],bronze,G,10)
        lat(b,[(7,29),(13.5,31),(14,32)],gold,G)
        lat(b,[(5,32),(8,34),(10,39),(10.4,44)],ivory,'marble')
        lat(b,[(10.6,42),(10.6,44.2)],gold,G)
        lat(b,[(9.4,44.22),(9.4,44.48)],'803219',P,12)
        hoop(b,(11,39,0),4,1.25,gold,G,12,5)
        tube(b,[(-2,44.5,0),(-4,47,0),(-3,50,0),(0,53,0),(0,56,0)],[.35,.8,1,.6,.1],ivory,P,5,.25)
    with b.far():
        disc(b,0,-7,0,27,10,gold,n=10)
        face=b.farv['s'][-1]
        face['c'][face['n'][:,:,2]>.99,:3]=[.019,.055,.12]
        with b.at((-27,-7,2),(0,119,0)):disc(b,24,0,0,24,4,teal,n=8)
        rod(b,(0,20,0),(0,37,0),6,ivory,n=4,r2=11)


def kp_snow(b):
    with b.at(r=(0,0,-14)):
        # Ticket with semicircular notches at the stub and a punched row
        for k in sides:
            with b.at(k=(k,1,1)):
                relief(b,[(0,-31),(16,-31),(19,-28),(19,13),(16,14),(0,14)],0,3.6,'f5ac4d',M)
                relief(b,[(0,18.8),(16,18.8),(19,20),(19,29),(16,32),(0,32)],0,3.6,'f5ac4d',M)
                for i in range(3):
                    x=2.6667+5.3333*i
                    hole=[(x+1.56*cos(a),16.4+1.56*sin(a)) for a in np.arange(8)*pi/4]
                    for j,(u,v) in enumerate([(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]):
                        if j%2:continue
                        a=x+2.6667*u;z=16.4+2.4*v
                        relief(b,[(a+2.6667*v,z-2.4*u),(a-2.6667*v,z+2.4*u),hole[(j+1)%8],hole[j],hole[j-1]],0,3.6,'f5ac4d',M,edge=rust)
                for f in sides:
                    with b.at(k=(1,1,f)):
                        tube(b,[(15,13,2),(15,-24,2),(12,-27,2),(0,-27,2)],.61,rust,n=4)
                        tube(b,[(0,28,2),(13,28,2),(15,26,2),(15,21,2)],.58,rust,n=4)
                        star(b,(7,-16,2.15),5.8,ice,6,.34,1,P,.24)
                        star(b,(9,23,2.2),3.2,pale)
                tube(b,[(1,-32,1),(16,-32,1),(20,-28,0),(20,-12,0),(19,0,0),(20,11,0)],
                     [1,2,2.35,1.5,2.5,.3],azure,P,5)
                tube(b,[(20,21,0),(19,30,0),(15,33,0),(0,33,1)],[.8,2.6,2,2.3],mint,P,5)
                for x,y,h in [(1,33,3),(6,33,6),(14,32,4),(19,30,9),(19,-12,7),(20,-22,6),(14,-31,9),(7,-32,5)]:
                    rod(b,(x,y,2),(x+1,y-h,3),1.95,ice,P,4,.12,.16)
        for k in sides:
            with b.at(k=(k,1,k)):
                relief(b,[(-12,0),(-12,10),(-3,10),(-3,6),(6,6),(6,10),(10,10),(9,6),(11,5),(11,0)],2.25,.76,ink)
                b.box((-8,7,2.75),(5,3.5,.55),P,pale)
                b.box((-7.5,10.8,2.4),(11,1.5,.86),P,rust)
                b.box((0,-6,2.17),(26,1,.62),P,rust)
                for x,r in [(-8,3.7),(.3,2.8),(7.8,2.8)]:
                    disc(b,x,-1.5,2.8,r,1.1,ink,n=9)
                    disc(b,x,-1.5,3.5,r*.51,.5,pale,n=8)
                star(b,(0,23,2.4),5,ice,6,.35,1,P,.22)
        ball(b,(13,-30,7),(7.6,3.5,8.4),ice,8,4,'snow')
        with b.at((13,-32,12),(0,0,12),.89):
            rod(b,O,(0,17,0),2,rust)
            for y,r in [(4,11),(11,8.4),(17,6.5)]:
                with b.at((0,y,0)):
                    lat(b,[(r,0),(r*.91,2),(.3,14)],'086359',P,8,False)
                    lat(b,[(r*.85,3),(r*.87,4),(.24,15)],ice,'snow',8,False)
    with b.far():
        with b.at(r=(0,0,-14)):
            b.box(O,(38,64,5),M,gold)
            for k in sides:b.box((19*k,0,0),(3,62,5),P,ice)
            rod(b,(12,-29,7),(12,-2,7),11,mint,n=6,r2=.3)

def kp_forge(b):
    # Sections cut across the crescent. Deep blue fracture faces and luminous welds
    rows=[(17,-34,20),(1,-32,14),(-14,-25,1),(-23,-15,-8),(-27,-3,-11),
          (-26,9,-7),(-18,21,1),(-6,30,10),(14,36,17)]
    # Broaden the belly
    rows=[(a-5*sin(j*pi/8),y,r+5*sin(j*pi/8)) for j,(a,y,r) in enumerate(rows)]
    for j in range(1,len(rows)):
        a,y,r=rows[j-1];d,h,t=rows[j]
        relief(b,[(a,y),(r,y),(t,h),(d,h)],0,14,['91a4cf','b6c6e5','e3edff','bac8e6'][j%4],'marble',0)
    for k in sides:
        with b.at(k=(1,1,k)):
            for i in [0,2]:
                path=[(q[i],q[1],6.98) for q in rows]
                tube(b,path,[.25,1.2,1.6,1.9,2,2.3,1.8,1,.25],steel if i==0 else gold,M,5,smooth=False)
            for j in (2,4,6):
                x,y,z=rows[j]
                path=[(x,y,0),(x,y,7),(x+3,y-.4,7.1),((x+z)*.5,y+2,7.1),(z-4,y-1,7.1),(z,y,7),(z,y,0)]
                tube(b,path,1.42,bronze,G,5)
                tube(b,[(u,h,w+1.12) for u,h,w in path[1:-1]],.68,lemon,P,5,1.7)
                u=(x+z)*.5
                if j==6:continue
                tube(b,[(u,y+2,7.6),(u-1,y+4,7.6),(u+1,y+6,7.4),(u,y+9,7.1)],[.84,.6,.5,.1],gold,G,4,1.2)
            for x,y,r in [(-22,8,7.2),(-10,13,3.4),(-15,-14,5.6),(-5,-20,2.1),(-25,-8,2.1),(-4,28,3.3),(4,-29,1.6)]:
                with b.at((x,y,6.8),(90,0,0),r):
                    # Terraced, sunken centre
                    n=10
                    v=[[(u*cos(a),h,u*sin(a)) for a in np.arange(n)*tau/n] for u,h in [(1,0),(.84,.32),(.63,.38),(.46,.14)]]
                    for i,c in enumerate([steel,ice,'5d6d96']):
                        q,w=v[i:i+2]
                        tri(b,[[q[j],q[j-1],w[j-1]] for j in range(n)]+[[q[j],w[j-1],w[j]] for j in range(n)],c,'marble')
                    tri(b,[[v[-1][j],v[-1][j-1],(0,.12,0)] for j in range(n)],slate)
    for p,r in [((13,7,0),7),((23,-4,0),3),((8,-9,0),2.8)]:
        star(b,p,r,pale,4,.32,r*.45,G,.64)
    with b.far():
        relief(b,[(x,y) for x,y,r in rows]+[(r,y) for x,y,r in rows[::-1]],0,14,steel)
        star(b,(13,7,0),7,lemon,e=.7)

def clip(poly,d,p):
    result=[]
    for a,z in zip(poly,poly[1:]+poly[:1]):
        i,j=(a-p)@d,(z-p)@d
        if i<=0:result.append(a)
        if (i>0)!=(j>0): result.append(a+(z-a)*i/(i-j))
    return result

def kp_garden(b):
    with b.at(r=(0,0,-26)):
        outline=[(-2,-36),(-9,-16),(-14,8),(-14,23),(-10,33),(-5,37),(2,38),(9,34),(14,24),(15,13),(12,0),(6,-21),(2,-36)]
        h=lambda x,y:.014*x*x-.002*y*y
        centers=[(-1,-30),(-3,-20),(3,-17),(-6,-10),(0,-7),(7,-8),(-10,0),(4,2),(10,5),(-4,3),
                 (-10,10),(-3,13),(4,10),(11,14),(-10,20),(-3,23),(5,19),(11,24),(-8,30),(0,33),(6,29)]
        palette=[teal,'12bcaf','2bdebd','27cbee','2587ca','494cad','9c48cd','ff6973']
        for i,p in enumerate(centers):
            v=list(A(outline,float))
            for q in centers:
                if p!=q:v=clip(v,A(q)-p,(A(p)+q)/2)
            a=np.mean(v,0)
            v=A(v)*.921+.079*a
            c=palette[min(7,max(0,int((a[1]+27)/10.3+a[0]*.117+b.r.uniform(-1,1))))]
            for k in sides:
                mid=(*a,h(*a)+1.18*k)
                for j in range(len(v)):
                    x,y=v[j-1],v[j];u,w=(*x,h(*x)+.52*k),(*y,h(*y)+.52*k)
                    tri(b,[[u,w,mid][::k]],c if j%3 else (np.minimum(1,np.array([int(c[m:m+2],16)/255 for m in [0,2,4]])**2.2*1.6)),P,.21)
                    r,t=(*x,h(*x)),(*y,h(*y))
                    tri(b,[[r,t,w][::k],[r,w,u][::k]],ink,M)
            for j,x in enumerate(v):
                y=v[j-1]
                # Lead came under each pair of bevels
                t,u=(x-a)*1.11+a,(y-a)*1.11+a
                q,r,s,w=[(*pt,h(*pt)) for pt in (x,y,u,t)]
                tri(b,[[q,r,s],[s,w,q],[s,r,q],[q,w,s]],slate,M)
        tube(b,[(*p,h(*p)) for p in outline],1.14,copper,M,7,loop=True)
        for k in sides:
            tube(b,[(0,-36,-2+k),(-3,-19,h(-3,-19)+k),(-5,-4,h(-5,-4)+k),
                    (-6,11,h(-6,11)+k),(-6,24,h(-6,24)+k),(-5,37,h(-5,37)+k)],
                 [1.6,1,.76,.54,.4,.25],gold,G,5)
        for k in sides:
            for x,y,r in [(5,18,2.8),(-9,3,1.8),(2,-14,1.3)]:
                star(b,(x,y,h(x,y)+k*1.36),r,ice,h=.57,l=P,e=.52)
        for i in (0,3,6,8,11):
            p=outline[i]
            gem(b,(*p,h(*p)),1.9,pale)
        lat(b,[(2,-42),(3.2,-41),(3.2,-34),(2,-32)],bronze,G,9)
        gem(b,(0,-39,-2.4),3.3,teal)
        with b.far():
            relief(b,outline,0,3,teal)
            for x,y in [(1,19),(-2,-9)]:simple(b,(x,y,1),(10,16,2),azure,4,3)

def kp_choir(b):
    fork=[(-4,-35),(-4,-16),(-14,-12),(-21,-4),(-23,4),(-23,33),(-19,37),(-14,34),
          (-14,4),(-11,-2),(-5,-6),(5,-6),(11,-2),(14,4),(14,34),(19,37),(23,33),(23,4),
          (21,-4),(14,-12),(4,-16),(4,-35)]
    relief(b,fork,0,10,'793dc2','marble',1.55,'b07df2')
    for k in sides:
        with b.at(k=(k,1,1)):
            b.box((18.5,28,0),(10,3,11),G,gold,.55)
            b.box((18.5,24.8,0),(9.5,1,10.5),G,pale,.2)
            for f in sides:
                with b.at(k=(1,1,f)):
                    tube(b,[(18.5,29,5.1),(18.5,5,5.1),(16,-2,5.1),(11,-7,5.1),(0,-12,5.1)],[.3,.86,.78,.65,.21],pink,P,5,.44)
                    star(b,(18.5,13,5.6),3.7,pale)
    lat(b,[(5,-38),(7,-35),(6,-32),(5.5,-31)],gold,G,10,False)
    lat(b,[(5.5,-23),(5.5,-20)],gold,G,12)
    for k in sides:
        gem(b,(0,-11,k*5),3.85,'ffa736')
        star(b,(0,-11,k*8.5),2.28,ivory,l=P,e=.5)
    lat(b,[(1,3),(5,4),(7,8),(7.3,12),(5.8,16),(2.7,21),(.18,28)],gold,G,12,False,.56)
    star(b,(-2,12,7.4),3,ivory,l=P,e=.9)
    for i,(r,a,h) in enumerate([(12,20,14),(27,-12,9),(32,12,10)]):
        with b.at((0,h,0),(0,0,a)):
            hoop(b,O,r,.66 if i else .48,pale if i==0 else gold,G,32,5,.38,(80,0,0),.74)
    with b.far():
        for k in sides:b.box((18*k,15,0),(10,42,10),P,purple)
        b.box((0,-7,0),(38,10,10),P,purple)
        b.box((0,-23,0),(9,29,10),P,purple)
        simple(b,(0,13,0),(8,14,8),gold,6,4,.6)


def sk_wood(b):
    foot(b,'60bb63')
    lat(b,[(19,10),(16,16),(15,28),(14,31)],rust,L,12,False)
    for i in range(12):
        with b.at(r=(0,i*30,0)):
            petal(b,[(0,10,21),(0,13,18),(0,20,15),(1,27,14),(1,31,13)],
                  [0,4.7,4.1,3.8,0],['9d4223','833621',rust][i%3],bronze,L)
    lat(b,[(14.6,30),(14.6,31.5),(13,32)],'ffd28a',L,12)
    for r in (5,10):hoop(b,(0,32,0),r,.41,bronze,L,12,4,angle=(90,0,0))
    with b.at((-10,47,1),(0,0,39)):
        tube(b,[(-3,-4,0),(3,-1,0),(17,0,0),(31,-1,0),(39,1,0),(41,2,0)],
             [3.8,3.5,3.3,3.2,4.1,4],bronze,L,8)
        relief(b,[(-6,7),(6,7),(6,-2),(10,-12),(11,-18),(-10,-18),(-6,-9)],0,10,slate,M,1.15)
        relief(b,[(-10,-12),(10,-12),(13,-21),(5,-24),(-4,-24),(-13,-21)],0,10.4,ice,M,1.26,steel)
        for k in sides:
            relief(b,[(-8,-10),(9,-10),(10,-13),(-9,-13)],5.12*k,.84,teal,M)
        for k in sides:
            star(b,(0,-5,5.3*k),4.9,gold)
            disc(b,0,2,5*k,1.35,1.4,gold,G,8)
        for i in range(5):
            rod(b,(18+i*4,-.5,0),(21+i*4,-.5,0),3.9 if i!=4 else 4.3,teal if i in (1,2,3) else gold,n=8)
    for k in sides:
        with b.at((15*k,11,7),k=(k,1,1)):
            petal(b,[O,(5,3,1),(9,9,0)],[0,3.2,0],leaf,teal)
            petal(b,[O,(0,4,1),(-2,8,1)],[0,2.3,0],leaf,'cbff71')
    with b.far():
        rod(b,(0,10,0),(0,32,0),18,bronze,n=5,r2=14)
        with b.at((-10,47,1),(0,0,39)):
            b.box((0,-6,0),(16,26,10),M,steel)
            b.box((20,0,0),(43,7,7),L,bronze)

def sk_ore(b):
    foot(b,'389ddb')
    rock(b,(1,18,0),(22,15,20),slate)
    for x,y,z,h,a in [(-9,12,10,22,28),(0,11,14,16,3),(10,12,9,25,-23),(-12,14,-6,18,19),(7,14,-10,19,-12)]:
        with b.at((x,y,z),(8,0,a)):
            b.loft([((0,t,0),r,r) for t,r in [(0,6),(.72*h,5.6),(.8*h,5.1),(h,.25)]],
                   P,aqua,6,False,tints=[blue,'2593eb',aqua,ice],emit=.18)
            star(b,(1,h*.65,5.9),2.6,ice,l=P,e=.5)
    for i,(x,y,z) in enumerate([(-2,27,10),(6,19,14),(-14,24,-8),(13,26,-6)]):
        gem(b,(x,y,z),(3,4,3),gold,.13)
    with b.at((-7,23,0),(0,0,-18)):
        lat(b,[(3,1),(3.7,16),(3.4,42),(4,47)],'a54d2a',L,9)
        for i in range(4):
            lat(b,[(4,i*3+8),(4,10.5+i*3)],gold if i in (0,3) else rust,L,9)
        for k in sides:
            with b.at((0,39,0),k=(k,1,1)):
                relief(b,[(0,4),(9,4),(19,1),(27,-6),(30,-11),(17,-5),(9,-4),(0,-4)],0,8,steel,M,.94,ice)
                for f in sides:
                    relief(b,[(5,1.8),(11,1.8),(19,-1),(25,-6),(16,-2),(5,-1.6)],4.15*f,.43,blue,M)
                b.box((6,0,0),(2.6,10,10),G,gold,.58)
        b.box((0,39,0),(10,12,12),M,slate,1)
        for k in sides:gem(b,(0,39,k*6),3.7,aqua)
    with b.far():
        simple(b,(0,20,0),(24,17,22),blue,5,3)
        with b.at((-7,23,0),(0,0,-18)):
            b.box((0,22,0),(7,45,7),L,bronze)
            relief(b,[(-30,29),(-17,40),(0,44),(17,40),(30,29),(0,36)],0,8,steel)

def sk_fish(b):
    foot(b,'10bfac')
    lat(b,[(13,10),(17,13),(14,16),(6,20)],blue,P,12)
    with b.at((-14,21,0),(0,0,-24)):
        b.loft([((0,y,0),x,z) for y,x,z in [(1,3,2),(10,6,4),(21,12,7),(31,14,9),(40,11,8),(47,5,5),(48,2,3)]],
               P,teal,12,tints=[blue,teal,azure,teal,'0da899',aqua,ivory])
        petal(b,[(4,5,0),(8,19,0),(12,31,0),(9,39,0),(3,47,0)],[0,3,4,3,0],ivory,pale)
        for k in sides:
            with b.at(k=(k,1,1)):
                relief(b,[(0,7),(8,1),(17,-7),(7,-8),(0,-4)],0,4,copper,P,.7,ruby)
        relief(b,[(-8,14),(-18,15),(-17,28),(-13,35),(-8,29)],0,3.8,ruby,P,.65,copper)
        for k in sides:
            with b.at(k=(1,1,k)):
                disc(b,4,40,7.6,3.75,2,pale,G,10)
                disc(b,4,40,8.8,2.6,1.2,ink,P,10)
                gem(b,(5,41,9.6),.81,ice)
                tube(b,[(-8,35,6),(-2,33,9),(5,34,8.7),(10,36,6)],.68,gold,G,5)
                petal(b,[(-2,32,9),(-7,28,11),(-15,24,12)],[0,4,0],copper,ruby)
                for i in range(3):
                    tube(b,[(-7,21+i*4,5.8),(-3,19+i*4,8),(1,21+i*4,8.3)],.52,aqua,P,4)
    tube(b,[(29,68,0),(28,50,1),(27,43,1),(24,39,1),(18,38,1),(14,42,1),(15,50,1)],
         [1.24,1.28,1.45,1.75,1.75,1.45,.32],gold,G,7)
    hoop(b,(29,71,0),2.75,1.1,gold,G,10)
    relief(b,[(13,44),(15,51),(19,45)],1,2,gold,G)
    for k in sides:
        tube(b,[(-13,17,4*k),(-15,25,8*k),(-12,30,8*k),(-12,34,6*k)],[4,3,1.4,.2],azure,P,6)
    for i in range(6):
        with b.at(r=(0,60*i,0)):
            petal(b,[(0,10,1),(0,16,12),(0,23+i%2*5,19)],[0,6,0],blue,azure,axis=(0,0,1))
            gem(b,(0,25+i%2*5,19),1.56,mint)
    with b.far():
        with b.at((-14,21,0),(0,0,-24)):
            simple(b,(0,26,0),(14,25,10),teal,6,3)
            relief(b,[(-16,-8),(0,10),(16,-8)],0,5,ruby)
        relief(b,[(30,71),(29,40),(20,36),(12,48),(21,41),(26,44),(27,71)],0,3,gold)

def sk_ride(b):
    foot(b,ruby)
    # The split cantle rises above the blanket. Leather skirts hang over the stand.
    lat(b,[(10,11),(7,14),(4,15),(4,39),(8,41)],bronze,L,10)
    lat(b,[(5,19),(5,22)],gold,G,10)
    for k in sides:
        rod(b,(0,22,0),(k*16,40,0),1.72,bronze,L,7)
    b.box((0,41,0),(39,6,14),L,rust,1.4)
    for k in sides:
        with b.at(k=(1,1,k)):
            tube(b,[(-22,33,11.45),(-15,25,11.45),(13,25,11.45),(21,33,11.45)],.78,gold,G,5)
            tube(b,[(-15,47,14),(-11,46,15),(-4,46,15),(3,45,15)],.7,pale,L,5)
            disc(b,8,45,15,2.7,2.2,gold,G,10)
    for k in sides:
        with b.at(k=(1,1,k)):
            relief(b,[(-20,46),(-22,32),(-15,23),(14,23),(23,33),(20,47)],9,4,'176471','fabric',.92,aqua)
            relief(b,[(-20,47),(-19,39),(-13,32),(-5,33),(2,39),(5,28),(14,28),(21,37),(17,50)],12,5,'ae4927',L,1.1,copper)
            tube(b,[(8,47,12),(9,35,16),(7,26,18),(6,22,18)],1.65,rust,L,6)
            tube(b,[(6,23,18),(1,19,18),(0,13,18),(12,13,18),(11,19,18)],1.08,gold,G,6,loop=True)
            star(b,(-10,41,15),5,gold)
    with b.at((0,49,0),(0,0,-90)):
        b.loft([((0,x,0),r,w) for x,r,w in [(-23,4,13),(-19,7,15),(-14,6,14),(-6,4,12),(5,4,10),(13,7,11),(18,6,10),(21,2,6)]],
               L,'71302a',10,sq=.8)
    tube(b,[(-17,48,0),(-20,55,0),(-23,62,0)],[7,7,3.5],'8d3628',L,9)
    rod(b,(-23,61,-12),(-23,61,12),3,copper,L,9)
    lathe_pommel=[(7,0),(4,6),(3,10),(6,12),(6,14),(4,15)]
    with b.at((15,52,0),(0,0,-14)):lat(b,lathe_pommel,gold,G,10)
    with b.far():
        rod(b,(0,11,0),(0,43,0),6,bronze,n=4)
        relief(b,[(-24,60),(-20,29),(18,29),(20,54),(0,47)],0,23,rust)
        b.box((16,58,0),(8,15,9),G,gold)

def compass(b,p,r):
    with b.at(p,k=r):
        disc(b,0,0,0,1,.27,gold,G,20)
        disc(b,0,0,.16,.88,.12,'173049',P,20)
        star(b,(0,0,.24),.81,pale,8,.38,.14)
        for k in sides:
            with b.at(r=(0,0,180 if k<0 else 0)):
                relief(b,[(-.16,0),(0,.94),(.16,0)],.39,.09,ruby if k>0 else ice)
        gem(b,(0,0,.48),.14,gold)

def sk_wander(b):
    foot(b,'c34529')
    sole=[(-22,12),(-21,20),(-4,18),(7,18),(26,15),(24,11),(6,10),(0,13),(-4,13),(-5,10),(-21,10)]
    relief(b,sole,0,22,ink,L,1.3,bronze)
    relief(b,[(-21,15),(-20,36),(-23,57),(-20,62),(4,61),(6,53),(1,34),(10,28),(21,26),(26,21),(26,16),(10,14),(-6,17)],0,23,'9c462c',L,3.5,copper)
    b.box((-9,56,0),(32,11,27),L,rust,2.2)
    b.box((-9,61,0),(33,5,28),M,gold,1.15)
    b.box((-9,63.5,0),(26,1,21),P,ink,.2)
    for k in sides:
        with b.at(k=(1,1,k)):
            relief(b,[(-20,16),(-20,34),(-13,31),(-6,21),(-6,16)],11.45,2,rust,L,.42)
            tube(b,[(-20,37,11),(-8,33,12),(2,34,11)],2.5,teal,L)
            b.box((-7,33,13),(7,6,2),G,gold,.48)
            for j in range(3):
                rod(b,(-2+j*4,25-j*2,11.5),(3+j*4,31-j*2,9),.92,pale,L,6)
                disc(b,-2+j*4,25-j*2,11.45,1.47,1,gold,G,8)
    for k in sides:
        tube(b,[(-22,55,12*k),(-17,48,12*k),(-9,45,12*k),(0,45,11*k)],.83,gold,G,5)
        star(b,(-13,40,11.65*k),3.2,gold)
    with b.at((9,50,13),(0,9,-17)):compass(b,O,14)
    with b.far():
        relief(b,[(-23,10),(-22,63),(5,63),(3,32),(25,24),(25,11)],0,24,bronze,L)
        disc(b,9,50,13,14,5,gold,n=7)

def sk_post(b):
    foot(b,'d43741')
    tube(b,[(-23,34,0),(-29,45,-3),(-28,56,-6),(-18,65,-8),(2,69,-8),(19,64,-5),(28,53,0),(24,35,3)],2.4,rust,L,7)
    b.box((0,26,0),(48,32,21),L,'8e3924',3)
    b.box((0,39,0),(49,9,22),L,bronze,1.7)
    b.box((0,43.3,0),(42,2,17),P,ink,.4)
    envelope(b,(-10,51,-4),22,1.05)
    envelope(b,(11,51,0),-19)
    envelope(b,(-2,47,5),6,1.19)
    relief(b,[(-23,43),(-22,33),(-18,29),(0,23),(18,29),(22,33),(23,43)],12.1,4.8,'cf6234',L,1,gold)
    for k in sides:
        b.box((16*k,26,11),(5,29,2.8),L,rust,.62)
        b.box((16*k,27,13),(6.8,6,2),G,gold,.45)
        disc(b,k*16,19,12.8,1.36,1,pale,G,8)
        with b.at((k*23,39,0),(0,k*90,0)):disc(b,0,0,1,4,2,gold,n=8)
    disc(b,0,27,15,6,2.3,teal,n=12)
    star(b,(0,27,16.3),5,pale)
    for k in sides:
        b.box((15*k,26,-10.5),(4,29,2.8),L,rust,.56)
        b.box((15*k,34,-12),(6.8,6,2),G,gold,.52)
    b.box((0,23,-11),(22,15,5),L,bronze,1.1)
    relief(b,[(-11,31),(11,31),(11,27),(0,23),(-11,27)],-14,2.5,'df7135',L,.56)
    disc(b,0,25,-15,1.6,1.5,pale,n=8)
    with b.far():
        b.box((0,26,0),(49,32,22),L,bronze)
        for k in sides:
            with b.at((10*k,51,0),(0,0,-k*20)):b.box(O,(27,19,7),P,ivory)
        b.box((0,64,-5),(32,5,6),L,rust)

def sk_climb(b):
    foot(b,'f3862b')
    for x,z,h,r in [(7,-3,59,20),(-10,-3,36,14)]:
        with b.at((x,10,z)):
            b.loft([((0,y,0),w,w*.8) for y,w in [(0,r),(.44*h,.69*r),(.63*h,.4*r),(h,.32)]],
                   'marble',slate,7,False,tints=[ink,'566386','9cabcc',ice])
            for j in range(7):
                a=tau*j/7;f=tau*(j+1)/7
                y=h*(.52+.04*(j%3))
                p=(cos(a)*r*.45,.62*h,sin(a)*r*.36)
                q=(cos(f)*r*.45,.62*h,sin(f)*r*.36)
                s=(cos((a+f)*.5)*r*.55,y,sin((a+f)*.5)*r*.44)
                tri(b,[[p,(0,h+1,0),q],[p,q,s]],ice if j%2 else 'bbddff','snow')
    with b.at((-5,28,13),(0,-6,-22)):
        for i in range(3):
            hoop(b,(0,0,i*3.6),14.5-i,2.25,['ca6027','ffad46','ffc96a'][i],L,19,6,stretch=1.15)
        for a in np.arange(16)*pi/8:
            with b.at((12.5*cos(a),14.375*sin(a),7.2),(0,0,math.degrees(a)+16)):
                tube(b,[(-2,0,.7),(-1,0,2.15),(1,0,2.15),(2,0,.7)],.42,bronze,L,4)
        for x in (-3,0,3):
            b.box((x,15,3.7),(2.71,8.2,13.8),L,teal,.65)
        tube(b,[(0,15,8),(4,8,9),(5,-4,8),(10,-12,7),(18,-15,4)],[2.2]*5,copper,L,7)
        rod(b,(15,-14,5),(19,-15,4),2.5,gold,G,6)
    with b.far():
        rod(b,(3,10,0),(6,70,0),24,steel,n=6,r2=.45)
        hoop(b,(-6,28,19),14,5,gold,L,6,3)

def sk_sky(b):
    foot(b,'74bfff')
    for x,y,z,r in [(-12,18,-3,11),(2,20,-2,14),(16,18,-1,9),(10,16,8,10),(-5,17,11,9),(-17,16,6,6)]:
        ball(b,(x,y,z),(r,r*.87,r),ice if x<0 else 'b8eaff',9,5,s=True)
    for i in range(2):
        with b.at((i*15-6,17,20-i*3),k=.8):
            tube(b,[(6,-1,0),(5,4,0),(1,6,0),(-4,4,0),(-5,0,0),(-3,-3,0),(1,-3,0),(2,0,0),(0,1,0)],[.4,.7,1,1.1,1.1,1,1,.7,.4],azure,P,5)
    with b.at((-11,18,4),(0,0,-19)):
        tube(b,[(0,0,0),(0,12,0),(2,25,0),(5,38,0),(6,49,0),(3,63,0)],[1.2,1.6,1.5,1.2,.86,.13],gold,G,7)
        for k in sides:
            with b.at(k=(k,1,1)):
                for j,(u,h,w) in enumerate([(10,9,7),(14,10,10),(19,12,13),(24,13,14),(29,14,14),(34,13,13),(39,13,11),(44,12,8),(49,11,5)]):
                    x=np.interp(u,[10,12,25,38,49],[0,0,2,5,6])*k
                    y=x+.9*k
                    path=[(x,u,0),(y+w*.37,u+4,-.7),(y+w*.76,u+h*.59,-1.8),(y+w,u+h,-3.2)]
                    petal(b,path,[0,3.65,2.9,0],[teal,'14428a','227ecc',blue,teal,'32b9d3',gold,bronze,gold][j],
                          [azure,teal,aqua,azure,azure,mint,pale,gold,ivory][j],'feather')
        petal(b,[(5,43,0),(6,52,0),(5,59,0),(3,63,0)],[0,5,3,0],gold,pale)
        star(b,(3,27,1.8),4,pale)
    with b.far():
        simple(b,(0,18,0),(25,14,20),ice,6,3)
        with b.at((-11,18,4),(0,0,-19)):
            relief(b,[(0,0),(-11,27),(-7,44),(3,63),(16,45),(17,25)],0,5,azure)

def sk_mend(b):
    foot(b,purple)
    with b.at((0,38,0),(0,0,-23)):
        for k in sides:
            with b.at(k=(1,k,1)):
                a=np.linspace(.11,pi-.11,22)
                tube(b,[(*xy(24,t),0) for t in a],6.2,'6633ac' if k==1 else '0ba9a1','marble',8,smooth=False)
                for f in sides:
                    tube(b,[(*xy(24,t),5.95*f) for t in a],.71,'dda3ff' if k==1 else mint,P,4,.25)
                for i in (0,1):
                    x=(1 if i else -1)*23.8
                    rod(b,(x,0,0),(x,4,0),6.95,gold,G,10,7.25,.37)
                    rod(b,(x,5.3,0),(x*.976,6.65,0),6.7,pale,G,10)
        for k in sides:
            for f in sides:
                star(b,(24*k,0,7*f),5,pale,4,.5,1.4,G,.5)
                with b.at(k=(k,k,f)):
                    tube(b,[(22,2,6.6),(26,7,6.2),(21,9,6.2),(21,14,5.8)],[1.6,1.13,.86,.24],gold,G,5,.26)
    with b.far():
        hoop(b,(0,38,0),24,6.4,purple,P,10,3)
        band=b.farv['s'][-1]
        band['c'][band['p'][:,:,1]<38,:3]=[.04,.48,.42]

def sk_friend(b):
    foot(b,ruby)
    with b.at((0,10,6)):
        lat(b,[(9,0),(7,3),(5,9)],rust,L,10)
    with b.at((0,41,0),(-18,0,-18)):
        # Broad leather band edged in piping
        for r in (17,22):
            t=np.arange(24)*pi/12
            v=A([(r*cos(a),r*sin(a),-6) for a in t])
            w=v+[0,0,12]
            T=[]
            for j in range(24):T.extend([[v[j-1],v[j],w[j]],[w[j],w[j-1],v[j-1]]])
            tri(b,A(T)[:,::1 if r==22 else -1],ruby,L)
        for k in sides:
            hoop(b,(0,0,k*5.85),19.5,2.8,ruby,L,20,5)
            hoop(b,(0,0,k*7.95),19.5,.87,gold,G,20,4)
        for i in range(12):
            with b.at(r=(0,0,30*i)):
                gem(b,(0,19.5,8.6),1.7,pale)
        b.box((0,19.6,8),(13,8,4),G,gold,1)
        b.box((0,19.6,10),(8,4,2),L,rust,.36)
    tube(b,[(5,60,-4),(5,58,7),(5,54,13),(4,50,16),(3,49,12)],[2,2,1.4,1.35,1.1],gold,G,6)
    with b.at((6,31,13),(10,0,9)):
        hoop(b,(0,19,0),4,1.3,gold,G,12,5)
        lat(b,[(14,-6),(14,-4),(11,0),(9,10),(6,14),(2,15)],gold,G,12)
        lat(b,[(14.3,-6.5),(14.3,-4)],bronze,G,16)
        ball(b,(0,-8,0),4,ink,8,4)
        star(b,(0,5,10),4,pale)
    with b.at((-13,18,14),(-14,0,20)):
        disc(b,0,0,0,12,5,copper,L,16)
        gem(b,(0,-3,2.4),(5.4,4.3,1.4),rust,0)
        for x,y in [(-7,1),(-2.7,5.5),(2.7,5.5),(7,1)]:gem(b,(x,y,2.55),(2.05,2.7,.83),rust,0)
    with b.far():
        hoop(b,(0,36,0),21,6,ruby,L,8,3)
        rod(b,(4,24,10),(4,46,10),14,gold,n=4,r2=4)

def sk_find(b):
    foot(b,'2766a7')
    lat(b,[(12,10),(11,13),(6,14),(4,19)],bronze,G,10)
    with b.at((0,32,0),(0,0,15)):
        pts=[xy(26 if i%2==0 else 13,pi*i/5+pi/2) for i in range(10)]
        relief(b,pts,0,12,'ffaa36',M,1.9,pale)
        for k in sides:
            disc(b,0,0,6*k,9,2.3,ink,n=10)
            star(b,(0,0,7.6*k),7,ice,4,.32,1.4,P,.38)
    with b.at((-3,46,2),(0,-28,-57)):
        lat(b,[(5,-28),(6,-26),(6,-14),(8,-13),(8,0),(10,1),(10,16),(13,17),(13,30)],'154464',M,14)
        for i,r in [(-29,7),(-17,7),(-14,9),(-2,9),(0,11),(14,11),(17,14),(28,14)]:
            lat(b,[(r,i),(r,i+2.5)],gold if i!=-17 else copper,G,14)
        lat(b,[(11.6,30.5),(11,31.4)],ink,P,16)
        lat(b,[(5.6,-29.7),(5.6,-29)],ink,P,12)
        lat(b,[(3.3,-30),(3.3,-29.5)],teal,P,12)
        ball(b,(0,31.4,0),(9.8,2.8,9.8),azure,12,5,e=.24,s=True)
        with b.at((0,34,0),(-90,0,0)):star(b,(3,2,0),4,ice,l=P,e=.8)
    with b.far():
        with b.at((0,32,0),(0,0,15)):
            star(b,O,26,gold,5,.55,9)
        rod(b,(-23,32,0),(21,62,9),6,teal,n=7,r2=14)

def arch(r,y):
    return [(-r,0),(r,0)]+[(r*cos(a),y+r*sin(a)) for a in np.linspace(0,pi,11)]

def sk_dream(b):
    foot(b,'6750ba')
    with b.at((0,11,-5)):
        relief(b,arch(24,33),0,11,slate,'marble',1.44,'8082b4')
        relief(b,arch(18.6,33),5.5,2.9,'ffd267',P,e=.88)
        relief(b,arch(18,33),-5.8,1.6,ink)
        star(b,(0,27,-7),14,pale,8,.39,2)
        tube(b,[(*p,6.4) for p in arch(20,33)],1.28,gold,G,6)
        for y in [6,29]:
            rod(b,(-18,y-3,8),(-18,y+3,8),2.1,gold,G,8)
        with b.at((-18,0,8),(0,-49,0)):
            v=[(x+17.7,y) for x,y in arch(17.7,32.8)]
            relief(b,v,0,4.6,'265379',L,.9,teal)
            for x in range(5,34,6):
                b.box((x,16,2.46),(.69,32,.47),P,ink)
            for y in (6,29):
                b.box((16,y,3.1),(32,3,1.7),M,ink,.37)
                for x in (3,24,30):disc(b,x,y,4.1,.84,.81,gold,n=6)
            disc(b,17.7,39,2.7,6.9,1.5,gold,G,12)
            disc(b,17.7,39,3.65,5.7,2,'36185c',P,12)
            star(b,(17.7,39,4.8),4.7,ice,l=P,e=.65)
            gem(b,(29,18,4.3),2.5,gold)
        for k in sides:
            for y in (3,31):
                b.box((21*k,y,0),(8,4,13),M,'a47acd',.8)
        for k in sides:
            for y in [10,18,26]:
                b.box((22.2*k,y,0),(4.5,7.7,11.4),M,'6861a9',.67)
            for a in [21,43,65]:
                with b.at((0,33,0),(0,0,k*a)):
                    b.box((0,22,0),(7.7,4.8,12),M,'7a75aa',.68)
        star(b,(0,54,5.8),5.7,pale)
        for p in [(14,31,10),(17,18,14),(9,8,17)]:star(b,p,2.8,ivory,l=P,e=.6)
    with b.far():
        relief(b,arch(23,44)[2:]+[(-23,11),(23,11)],0,11,slate)
        b.box((8,31,6),(17,39,3),P,gold,emit=.8)

def sk_swim(b):
    foot(b,'06b9c4')
    with b.at((0,14,-1),k=1.18):breaker(b)
    lat(b,[(16,10),(20,12),(18,17),(14,19)],blue,P,14)
    for k in sides:
        with b.at(k=(1,1,k)):
            petal(b,[(-25,20,6),(-13,17,13),(3,17,15),(16,21,11),(26,28,5)],[0,3,4,3,0],azure,mint)
            for x,y,r in [(-17,29,2),(-12,34,1),(-19,39,1.4),(19,34,1.7)]:
                gem(b,(x,y,8),r,ice)
    with b.at((5,35,5)):
        ball(b,O,10.9,'ffe3ed',14,8,e=.26,s=True)
        star(b,(-4,5,9.1),3.5,ice,l=P,e=.75)
        gem(b,(1,6,9.1),1.34,ice,.5)
    with b.far():
        relief(b,[(-23,10),(-32,31),(-18,59),(6,67),(24,51),(-6,47),(-9,26),(23,18)],0,16,teal)
        simple(b,(6,34,7),12,ivory,5,3,.25)

def audit(name):
    import struct, json
    with open(os.path.join(GAME,'models',name+'.glb'),'rb') as f:
        data=f.read()
    tag,ver,size,head=struct.unpack_from('<4sIII',data)
    assert (tag,ver,size)==(b'glTF',2,len(data))
    js=json.loads(data[20:20+head])
    def access(i,n,dtype='<f4'):
        acc=js['accessors'][i]
        start=28+head+js['bufferViews'][acc['bufferView']]['byteOffset']
        return np.frombuffer(data,dtype,count=acc['count']*n,offset=start).reshape(-1,n)
    counts={'near':0,'far':0}
    points=[];bad=0;flips=0
    for node in js['nodes']:
        assert node['name'] in ('mesh','far','det')
        lod='far' if node['name']=='far' else 'near'
        for prim in js['meshes'][node['mesh']]['primitives']:
            att=prim['attributes']
            pos=access(att['POSITION'],3)
            if lod=='near':points.extend(pos)
            N=access(att['NORMAL'],3)
            assert np.isfinite(pos).all() and np.isfinite(N).all()
            uv=access(att['TEXCOORD_1'],2)
            assert uv[:,1].max()<=2.4 and 'COLOR_0' in att
            ii=access(prim['indices'],1,'<u4').reshape(-1,3)
            counts[lod]+=len(ii)
            v=pos[ii]
            d=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
            bad+=int(np.sum(np.linalg.norm(d,axis=1)<1e-10))
            flips+=int(np.sum((d*N[ii].mean(1)).sum(1)<-1e-8))
    lo=np.min(points,0);hi=np.max(points,0)
    assert abs(hi[1]+lo[1])<1e-5 and .6<=hi[1]-lo[1]<=.8
    assert 900<=counts['near']<=5600 and 0<counts['far']<200
    print('CHECK',name,*(round(float(c)*100,1) for c in hi-lo),*counts.values(),'degenerate',bad,'reversed',flips)

def board(names,views,size):
    import bpy,mathutils
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S=bpy.context.scene
    S.render.engine='CYCLES'
    S.cycles.samples=4 if size<300 else 7 if size<380 else 11
    S.cycles.use_denoising=True
    S.cycles.max_bounces=3
    S.cycles.sample_clamp_indirect=3.0
    S.render.threads_mode='FIXED';S.render.threads=12
    S.view_settings.view_transform='AgX'
    S.view_settings.look='AgX - Medium High Contrast'
    def obj(data):
        ob=bpy.data.objects.new(data.name,data)
        S.collection.objects.link(ob)
        return ob
    sky=bpy.data.worlds.new('Indigo')
    sky.use_nodes=True;S.world=sky
    w=sky.node_tree;bg=w.nodes['Background']
    mix=w.nodes.new('ShaderNodeMixRGB')
    mix.inputs[2].default_value=(.021,.029,.061,1)
    w.links.new(w.nodes.new('ShaderNodeLightPath').outputs[0],mix.inputs[0])
    w.links.new(mix.outputs[0],bg.inputs[0])
    suns=[]
    for a,c,r in [((51,0,-36),(1,.769,.52),4.8),((125,0,145),(.54,.76,1),4.1),((32,0,61),(.56,.68,1),1.9)]:
        L=bpy.data.lights.new('Lamp','SUN');L.color=c;L.angle=.29
        ob=obj(L);ob.rotation_euler=np.radians(a)
        suns.append((L,r))
    cam=bpy.data.cameras.new('Catalog')
    co=obj(cam);S.camera=co
    cam.type='ORTHO';co.location=(0,-10,0);co.rotation_euler=(pi/2,0,0)
    cols=4 if len(names)<=8 else 7
    rows=math.ceil(len(names)/cols)
    cam.ortho_scale=cols
    S.render.resolution_x=cols*size;S.render.resolution_y=rows*size
    geo=[]
    for i,name in enumerate(names):
        bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models',name+'.glb'))
        x=i%cols-(cols-1)/2
        if i//cols==rows-1 and len(names)%cols:x+=(cols-len(names)%cols)/2
        for ob in list(bpy.context.selected_objects):
            if ob.type!='MESH':continue
            geo.append((ob,ob.matrix_world.copy(),ob.name.split('.')[0],(x,0,(rows-1)/2-i//cols)))
            m=bpy.data.materials.new('Enamel')
            m.use_nodes=True
            n=m.node_tree;new=n.nodes.new;link=n.links.new
            col=new('ShaderNodeVertexColor');col.layer_name=ob.data.color_attributes[0].name
            uv=new('ShaderNodeUVMap');uv.uv_map=ob.data.uv_layers[1].name
            sep=new('ShaderNodeSeparateXYZ');link(uv.outputs[0],sep.inputs[0])
            a=new('ShaderNodeMixRGB');a.blend_type='MULTIPLY';a.inputs[0].default_value=.75
            link(col.outputs[0],a.inputs[1]);link(col.outputs[1],a.inputs[2])
            p=n.nodes['Principled BSDF']
            link(a.outputs[0],p.inputs['Base Color'])
            link(col.outputs[0],p.inputs['Emission Color'])
            t=new('ShaderNodeMath');t.operation='MULTIPLY_ADD'
            t.inputs[1].default_value=-2.2;t.inputs[2].default_value=2.2
            link(sep.outputs[1],t.inputs[0]);link(t.outputs[0],p.inputs['Emission Strength'])
            metal=new('ShaderNodeMath');metal.operation='COMPARE'
            link(sep.outputs[0],metal.inputs[0]);metal.inputs[1].default_value=24
            metal.inputs[2].default_value=.01
            strength=new('ShaderNodeMath');strength.operation='MULTIPLY'
            strength.inputs[1].default_value=.53
            link(metal.outputs[0],strength.inputs[0])
            link(strength.outputs[0],p.inputs['Metallic'])
            p.inputs['Roughness'].default_value=.36
            for slot in ob.material_slots:slot.material=m
    for v in views:
        night=v=='night'
        mix.inputs[1].default_value=(.024,.04,.09,1) if night else (.29,.36,.56,1)
        for L,r in suns:L.energy=r*(.112 if night else 1)
        ax,az={'high':(30,-18),'back':(16,154),'side':(7,-75),'front':(0,0),'far':(9,0),'night':(8,-12),'collection':(10,-12)}[v]
        for ob,m,part,p in geo:
            ob.hide_render=(part=='far')!=(v=='far')
            ob.matrix_world=mathutils.Matrix.Translation(p)@mathutils.Matrix.Rotation(radians(ax),4,'X')@mathutils.Matrix.Rotation(radians(az),4,'Z')@m
        S.render.filepath=os.path.join(here,'..','pictures',v+'.png')
        bpy.ops.render.render(write_still=True)

def build(fn):
    b=B(37)
    fn(b)
    name=fn.__name__
    def chunks(*src):
        return [d for k in src for ds in k.values() for d in ds]
    near=chunks(b.k,b.detv)
    far=chunks(b.farv)
    pts=np.concatenate([d['p'] for d in near]).reshape(-1,3)
    lo=pts.min(0);hi=pts.max(0)
    origin=(hi+lo)*.5
    if name.startswith('sk'):origin[[0,2]]=0
    scale=min(.01,.785/(hi[1]-lo[1])) if name.startswith('kp') else .01
    for d in near+far:
        d['p']=(d['p']-origin)*scale
        d['uv']=d['uv']*scale
    print('COUNT',name,sum(len(d['p']) for d in near),sum(len(d['p']) for d in far),np.round((hi-lo)*scale*100,1))
    b.save(name,.086,16,ground=False)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    jobs=[fn for name,fn in globals().copy().items() if name.startswith(('kp_','sk_'))]
    if 'audit' in args:
        for fn in jobs:audit(fn.__name__)
    elif 'sheet' in args:
        board([fn.__name__ for fn in jobs],args[1:-1],int(args[-1]))
    else:
        for fn in jobs:
            if not args or fn.__name__ in args:build(fn)

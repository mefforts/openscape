"""Three districts. From tools run Blender -b --factory-startup --python-exit-code 1
--python quarters1.py [-- white water fair --shots=all --draft --verify].
Without options builds the full set and tests the saved collision meshes.
"""
import os,sys,random,runpy,struct,json
from math import *
H=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,H)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='--draft' in args
if draft:os.environ['BLUNT']='1'
import bpy, mathutils
from mathutils.bvhtree import BVHTree
from kit import B,np,GAME,hexc
from PIL import Image
out=os.path.join(H,'..','pictures')
V=np.array
pm=(-1,1)
P='paint';W='planks';M='brushed';G='gold';S='flagstone';F='fabric';C='castle';A='plaster';PALE='holystone'
chalk='fff6e2';cream='ffe0ac';oak='bb8151';walnut='774534';dark='20202a';iron='383544';ash='9d9283';gold='e4a852';brass='b57639';steel='81929c';red='ac3023';rust='9d4429';ember='ff6234';lit='ffbb58';teal='19928b';blue='194ba9';clay='d45732';leaf='507839'
def at(*a,**k):return b.at(*a,**k)
def yaw(a,x=0,y=0,z=0):return at((x,y,z),(0,a,0))
def mark(n,*p):b.mark(n,p)
def col(x,y,z,w,h,d):b.colbox((x,y,z),(w,h,d))
def shade(c,a=.81,v=1.09):return hexc(c)*rng.uniform(a,v)
def pt(a,r,y=0):return (r*sin(radians(a)),y,r*cos(radians(a)))
# f = repeat in distance mesh, c = plain collision, b = crisp edges.
cube=V([[(x,y,z) for x in (-.5,.5) for y in (-.5,.5) for z in (-.5,.5)][i] for f in [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)] for i in (f[0],f[1],f[2],f[0],f[2],f[3])]).reshape(-1,3,3)
def box(x,y,z,w,h,d,c=oak,m=W,k='',e=0,t=1):
    p=(x,y,z);s=(w,h,d)
    if 'b' in k or t!=1:b.box(p,s,m,c,emit=e,taper=t)
    else:b.tri(cube*s+p,None,None,m,c,emit=e)
    if 'c' in k:col(*p,*s)
    if 'f' in k:
        with b.far():b.box(p,s,m,c,emit=e,taper=t)
def span(a,q,w,d,c=oak,m=W,k='',e=0):
    v=V(q)-a
    with at((V(a)+q)/2,(-degrees(atan2(v[1],hypot(v[0],v[2]))),degrees(atan2(v[0],v[2])),0)):
        box(0,0,0,w,d,np.linalg.norm(v),c,m,k,e)
def rod(a,q,r,c=iron,m=M,t=None,n=7,k='',e=0):
    b.cyl(a,q,r,t,m,c,n,False,emit=e)
    if 'f' in k:
        with b.far():b.cyl(a,q,r,t,m,c,min(7,n),False,emit=e)
def post(x,y,z,h,r,c=iron,m=M,t=None,n=8,k='',e=0):rod((x,y,z),(x,y+h,z),r,c,m,t,n,k,e)
def spin(x,y,z,pr,c=iron,m=M,n=12,k='',e=0):
    b.lathe(pr,m,c,n,(x,y,z),False,emit=e)
    if 'f' in k:
        with b.far():b.lathe(pr,m,c,7,(x,y,z),False,emit=e)
def cut(p,xy,d,c,m=M,k='',e=0):
    with at(p):
        b.extr(xy,d,m,c,emit=e)
        if 'f' in k:
            with b.far():b.extr(xy,d,m,c,emit=e)
def arc(x,y,z,r,w,d,c,m=M,start=0,end=360,n=20,e=0,k=''):
    # continuous squared band, XY
    R=[]
    for a in np.linspace(radians(start),radians(end),n+1):
        R.append([(x+(r+s*w/2)*cos(a),y+(r+s*w/2)*sin(a),z+t*d/2) for s,t in [(1,1),(-1,1),(-1,-1),(1,-1)]])
    T=[]
    for p,q in zip(R,R[1:]):
        for j in range(4):T.extend([[p[j-1],q[j-1],q[j]],[p[j-1],q[j],p[j]]])
    if end-start<359:
        for a in (R[0][::-1],R[-1]):T.extend([[a[0],a[1],a[2]],[a[0],a[2],a[3]]])
    b.tri(T,None,None,m,c,emit=e)
    if 'f' in k:
        with b.far():b.tri(T,None,None,m,c,emit=e)
def rim(x,y,z,r,w,h,c,m=M,n=20,k=''):
    with at((x,y,z),(90,0,0)):arc(0,0,0,r,w,h,c,m,n=n,k=k)
def wire(points,r=.04,c=dark,m=M,e=0):
    for p,q in zip(points,points[1:]):rod(p,q,r,c,m,n=5,e=e)
def cable(a,q,sag,r=.045,c=dark,n=9):
    wire([V(a)+(V(q)-a)*u-[0,sag*4*u*(1-u),0] for u in np.linspace(0,1,n+1)],r,c)
def floor(x0,x1,z0,z1,y0,y,c=ash,m=S,edge=None):
    x=(x0+x1)/2;z=(z0+z1)/2;w=x1-x0;d=z1-z0
    box(x,(y+y0)/2,z,w,y-y0,d,c,m,'fcb')
    if edge:box(x,y-.18,z,w+.18,.32,d+.18,edge,S,'b')
def stair(p,a,w,h,L,c=chalk,m=S,ramp=False,rails=True):
    with yaw(a,*p):
        n=ceil(h/.26)
        if not ramp:
            for i in range(n):
                H=h*(i+1)/n
                box(0,H/2-.04,-L*(i+.5)/n,w,H+.08,L/n+.018,shade(c,.88,1.05),m,'b')
                if i%4==0:
                    with b.detail():box(rng.uniform(-w*.32,w*.32),H-.05,-L*i/n+.017,.54,.064,.03,shade(c,.51,.78),m)
        with at((0,h/2,-L/2),(degrees(atan2(h,L)),0,0)):
            l=hypot(L,h)
            col(0,-.18,0,w,.36,l+.04)
            if ramp:box(0,-.16,0,w,.32,l+.02,c,m,'fb')
            else:
                with b.far():b.box((0,-.23,0),(w,.46,l),m,c)
            if rails:
                for s in pm:box(s*w/2,.12,0,.31,.58,l+.17,c,m,'cb')
        if rails:
            for s in pm:
                for u in (0,1):box(s*w/2,h*u+.21,-L*u,.49,.8,.5,c,m,'cb')
def rail(x,y,z,w,a=0,c=oak,m=W):
    with yaw(a,x,y,z):
        col(0,.58,0,w,1.16,.22)
        box(0,1.13,0,w+.16,.16,.21,c,m,'b')
        box(0,.43,0,w,.11,.11,c,m)
        for u in np.linspace(-w/2,w/2,ceil(w/2.4)+1):
            box(u,.56,0,.16,1.2,.16,c,m)
            box(u,1.22,0,.21,.09,.21,brass,M)
def ladder(x,y,z,h,a=0):
    with yaw(a,x,y,z),at((0,0,0),(-12,0,0)):
        for s in pm:box(.43*s,h/2,0,.11,h,.13,oak,W,'b')
        for t in np.arange(.22,h,.36):box(0,t,0,.91,.096,.1,oak,W)
def lamp(x,y,z,hot=False,k=1):
    with at((x,y,z),k=k):
        spin(0,0,0,[(.26,-.45),(.31,-.33),(.29,.28),(.36,.31),(.1,.59)],iron,M,6)
        post(0,-.29,0,.54,.319,lit,P,.31,6,e=.95)
        for i in range(4):
            with yaw(i*90):box(0,0,.31,.06,.65,.05,brass,M)
    if hot:mark('warm',x,y-.53*k,z)
def seat(x,y,z,a=0,c=oak):
    with yaw(a,x,y,z):
        box(0,.49,0,2.4,.18,.64,c,W,'b')
        for s in pm:box(s*.93,.21,0,.21,.46,.5,iron,M)
        col(0,.28,0,2.4,.56,.6)
        mark('sit',0,0,.81)
def drink(x,y,z):
    with b.detail():
        spin(x,y,z,[(.11,0),(.145,.23),(.13,.26)],cream,'tile',7)
        post(x,y+.26,z,.007,.11,walnut,P,n=7)
        arc(x+.13,y+.15,z,.07,.034,.04,gold,n=6)
def table(x,y,z,w=2,d=1.1,c=oak):
    box(x,y+.94,z,w,.14,d,c,W,'b')
    col(x,y+.5,z,w,1,d)
    for s in pm:
        box(x+s*(w/2-.21),y+.45,z,.16,.9,d-.22,walnut,W)
    drink(x+.32,y+1.01,z+.15)
    with b.detail():
        for j in range(3):
            with yaw(16*j,x-.49+j*.06,y+1.016+j*.01,z):box(0,0,0,.43,.01,.59,chalk,F)
def counter(x,y,z):
    box(x,y+.53,z,5,1.06,1,walnut,W,'c')
    for h in (.14,.92):box(x,y+h,z,5.1,.13,1.1,brass,M)
    box(x,y+1.09,z,5.4,.14,1.32,oak,W,'b')
    for i in range(-2,3):box(x+i,y+.52,z+.51,.88,.54,.06,oak,W)
    mark('trade',x,y,z-1.4)
    drink(x+1.5,y+1.16,z)
def barrel(x,y,z,c=oak,m=W):
    spin(x,y,z,[(.42,0),(.49,.42),(.49,.78),(.42,1.2)],c,m,10)
    for h,r in [(.1,.451),(.84,.5),(1.11,.45)]:post(x,y+h,z,.065,r,iron,M,n=10)
def crate(x,y,z):
    box(x,y+.55,z,1.12,1.1,1.1,oak,W,'bc')
    for s in pm:
        box(x+.47*s,y+.55,z,.12,1.18,1.17,walnut,W)
        span((x-.46,y+.13,z+s*.58),(x+.46,y+.97,z+s*.58),.092,.125,cream,W)
def sign(x,y,z,w,h,c=walnut):
    box(x,y,z,w,h,.13,c,W,'b')
    for i in range(3):
        with yaw(0,x+(i-1)*w*.27,y,z+.08):
            s=min(w*.11,h*.33)
            wire([(u*s,v*s,0) for u,v in [[(-.7,0),(0,1),(.7,.28),(-.23,-1)],[(0,-1),(0,1),(-.8,.06),(.84,-.27)],[(.9,.8),(-.33,.23),(.4,-.25),(-.54,-1)]][i]],.044,cream,P)
def place(n,x,y,z):
    mark(n,x,y,z)
    parts.append(('qa_'+site+'_'+n,b.anchor[n]))
def stands(*groups):
    for x,y,z,count in groups:
        for u,v in [(0,0),(1.38,.49),(.62,-1.42),(-1.4,-.24)][:count]:mark('stand',x+u,y,z+v)
def shot(n,p,t,l=20):cams[n]=(p,t,l)
def vine(x,y,z,L,flower=False):
    for j in range(ceil(L*(2 if flower else 1.54))):
        u=x+j*(.52 if flower else .64)
        h=rng.uniform(.6,2.9)
        for i in range(ceil(h*2)):
            a=V([u+rng.uniform(-.25,.25),y-i*.47,z+rng.uniform(.06,.31)])
            b.rock(a,(.68,.61,.49),P,shade(rng.choice(['375939','74953d','537831'])),1)
            if flower and rng.random()<.77:
                b.rock(a+[.05,.09,.29],(.49,.39,.36),P,shade(rng.choice(['d60956','ff447d','ba0a55'])),1)
def entrance(x,z,h,w,c,m):
    with yaw(0,x,0,z):
        for s in pm:
            box(s*w/2,h/2,0,.84,h,1,c,m,'fcb')
            box(s*w/2,.7,0,1.34,1.41,1.52,ash,S,'b')
            box(s*w/2,h-1.4,0,1.27,.37,1.45,gold,M,'b')
            lamp(s*(w/2-.8),h-1.6,.43)
        box(0,h-.39,0,w+2,.8,1.3,c,m,'fcb')
        sign(0,h-.38,.75,3,.95)
        mark('entry',0,0,12)


def room(w,d,h,c,m,door=3.6,roof=True):
    for s in pm:
        box(s*(w+door)/4,h/2,0,(w-door)/2,h,.5,c,m,'fcb')
        box(s*(w/2-.25),h/2,-d/2,.5,h,d,c,m,'fcb')
    box(0,(h+3.6)/2,0,door,h-3.6,.5,c,m,'fcb')
    box(0,h/2,-d+.2,w,h,.49,c,m,'fcb')
    if roof:box(0,h,-d/2,w+.5,.4,d+.85,c,m,'fcb')
    box(0,.04,.18,door,.08,1,ash,S,'b')
def window(x,y,z,w=1.4,h=2,c=blue):
    box(x,y,z,w+.26,h+.28,.22,c,P)
    box(x,y,z+.123,w,h,.07,dark,P)
    box(x,y,z+.162,w-.17,h-.17,.04,rng.choice([lit,cream,'78a4af']),P,e=(rng.choice([.16,.63]),.80)[1]) # .80 is a window to shaders/surface.gdshader
    for Wd,Ht in [(.095,h),(w,.1)]:box(x,y,z+.21,Wd,Ht,.09,c,P)
    box(x,y-h/2-.13,z+.11,w+.56,.19,.62,cream,S,'b')
def dome(x,y,z,r,c):
    post(x,y-.29,z,.48,r*1.06,chalk,A,n=20)
    post(x,y+.11,z,.21,r*1.03,gold,'tile',n=20)
    b.lathe([(r*cos(a),r*sin(a)*.89+.28) for a in np.linspace(0,pi/2,10)],'tile',c,22,(x,y,z),True)
    with b.far():b.lathe([(r,0),(r*.78,r*.59),(.09,r*.93)],P,c,8,(x,y,z))
    spin(x,y+r*.89+.23,z,[(.29,0),(.2,.3),(.33,.48),(.16,.73),(.04,1.29)],gold,G,8)
def jar(x,y,z,c=clay):
    spin(x,y,z,[(.24,0),(.44,.46),(.43,.69),(.19,.86),(.24,1)],c,'tile',9)
    post(x,y+.98,z,.024,.17,dark,P)
    post(x,y+.54,z,.06,.446,cream,'tile',n=9)
def home(x,y,z,w,d,h,a=0,cap=None,inside=False,flowers=False):
    with yaw(a,x,y,z):
        c=rng.choice(['f6f4ec','fdfdfb','f4efe2','f0ead8'])
        if inside:room(w,d,h,c,P)
        else:
            box(0,h/2,-d/2,w,h,d,c,P,'fcb') # whitewash: the plaster of the atlas is much too sandy for it
            box(0,1.48,0,2.12,3,.18,blue,P,'b')
            for s in pm:
                for j in range(2):box(.49*s,.87+1.26*j,.112,.86,1.07,.1,'163876',P)
                for t in (.53,2.45):box(.71*s,t,.19,.52,.093,.09,iron,M)
            post(0,1.22,.18,.32,.09,gold,G)
        box(0,h,-d/2,w+.53,.39,d+.58,chalk,A,'b')
        box(0,h-.31,-d/2,w+.17,.2,d+.19,'68b5cf','tile')
        box(0,3.34 if not inside else 3.79,.21,3 if not inside else 4.4,.29,.96,blue,P,'b')
        for s in pm:
            box(s*w*.39,.29,.04,w*.22,.58,.2,'d8b897',S)
            box(s*(w/2-.19),h+.38,-d/2,.39,.55,d,chalk,A)
            if w>7.6:
                for j in range(1+(h>7)):
                    X=s*w*.334;Y=2.12+j*3.53
                    window(X,Y,0,1.18,1.88)
                    for u in pm:
                        box(X+u*1.04,Y,.21,.59,2.08,.12,blue,P)
                        with b.detail():
                            for v in range(7):box(X+u*1.04,Y-.8+v*.26,.29,.54,.068,.061,'467ad1',P)
            with yaw(s*90,s*w*.5,0,-d*.5):
                for u in (-.24,.24):window(u*d,h-2.22,0,1.26,1.71,blue)
        if h>7:
            window(0,5.65,0,1.61,2)
            box(0,4.39,.54,4,.35,1.54,cream,S,'b')
            rail(0,4.53,1.18,4,0,blue,P)
        if cap:dome(0,h+.13,-d/2,min(w,d)*.47,cap)
        else:
            box(0,h+.43,-.12,w,.56,.34,c,A)
            box(w*.25,h+.85,-d*.68,1.18,2,1.27,c,A)
            post(w*.25,h+1.77,-d*.68,.46,.61,clay,'tile')
        if flowers:vine(-w*.49,h+.22,.29,w*.44,True)
        lamp(1.58 if not inside else 2.29,3.05,.42)
        if inside:
            box(0,.014,-d/2,w-1,.03,d-.6,'d9b387','tile')
            counter(0,0,-d+3.1)
            box(0,2.45,-d+.48,w-1.2,3.82,.19,blue if y==6 else walnut,P)
            box(0,.044,-3.6,4,.028,3.4,blue if y==6 else red,F)
            for s in pm:
                box(s*1.74,.064,-3.6,.15,.025,3.3,cream,F)
                with yaw(90*s,-s*(w/2-.47),0,-d/2):window(0,2.6,0,2.3,2,walnut)
            if y==12:
                barrel(3.76,0,-5);crate(4,0,-7)
                for i in range(4):
                    spin(i-.9,1.16,-d+3.1,[(.32,0),(.38,.18),(.22,.28)],cream,'tile',9)
            for y1 in (1.28,2.55,3.82):
                box(0,y1,-d+.79,w-1,.15,.74,oak)
                for u in range(6):
                    if y==6:jar(-3.5+u*1.37,y1+.07,-d+.78,rng.choice((cream,clay,teal)))
                    else:
                        for j in range(3):box(-3.5+u*1.37,y1+.18+j*.23,-d+.78,1.16,.22,.71,rng.choice([blue,cream,clay,teal]),F,'b')
            table(-w*.32,0,-2)
            seat(w*.31,0,-2,180)
            for v in (-2,-5,-7):box(0,h-.29,v,w-.55,.38,.24,oak)
            post(0,3.27,-4,h-3.38,.047,iron)
            lamp(0,3.31,-4,True)
def clothline(p,q):
    cable(p,q,.85)
    for i in range(7):
        u=.13+i*.12;X,Y,Z=V(p)+(V(q)-p)*u-[0,.85*4*u*(1-u),0]
        with yaw(degrees(atan2(p[2]-q[2],q[0]-p[0])),X,Y,Z):
            h=rng.uniform(1,2.1);c=rng.choice([chalk,teal,'ec9555',chalk])
            with at(r=(11,0,0)):
                box(0,-h/2,0,.86,h,.044,c,F)
                box(0,.015,0,.92,.18,.094,c,F)
                box(0,-h+.15,.03,.85,.09,.03,blue,F)
def dig():
    with yaw(-19,19,0,40):
        box(0,.032,0,17,.062,11,'bf956a','sand')
        for s in pm:
            for t in pm:box(8*s,4.44,t*5,.23,9.2,.25,oak,W,'cb')
            span((8*s,8,-5),(8*s,9,0),.24,.28,oak)
            span((8*s,8,5),(8*s,9,0),.24,.28,oak)
            for i in range(9):
                x=(i-4)*1.96
                span((x,8.99,0),(x,8,5.89*s),1.98,.14,cream if i%3 else clay,F,'')
                box(x,7.69,5.86*s,1.96,.62,.12,cream if i%3 else clay,F)
            with b.far():span((0,8.99,0),(0,8,5.89*s),17.6,.2,cream,F)
        # The walking foot. Horizontal sections, shortened outer toes, gilt sandal harness.
        bronze='467969'
        b.loft([((0,y,z),w,d) for y,z,w,d in [(-.6,0,2.7,4.6),(.63,0,2.85,4.54),(1.32,-.26,2.81,4.27),(2.32,-1,2.25,3),(3.6,-2,1.84,1.87),(6.66,-2.36,2,1.86)]],M,bronze,16,True,sq=.75)
        col(0,1.24,0,5.34,2.55,8.6);col(0,4,-2.2,3.8,5,3.7)
        for i in range(5):
            x=-2.26+i*1.13;z=4.02-i*.23
            with at((x,.64,z),k=(.69-i*.05,.71-i*.052,1.41-i*.134)):
                b.lathe([(.65,-1),(.99,-.35),(1,.21),(.84,.77),(.5,1)],M,shade(bronze),12)
                box(0,.87,.39,1.11,.24,.86,'749784',M,'b')
        for y in (4.46,5.59,6.38):post(0,y,-2.23,.27,2.096,brass,M,n=16)
        for i in range(12):
            with yaw(i*30,0,5.13,-2.18),at((0,0,1.95),(0,0,45)):box(0,0,0,.61,.61,.19,gold,M)
        for s in pm:
            for i in range(9):b.rock((s*(3+rng.random()),.11,-4+i*.9),(1.62,rng.uniform(.67,1.8),1.23),'dirt',shade('c28b58'),2)
        ladder(4.9,0,5,5)
        crate(-6,.06,2);crate(-6,.06,3.25);jar(-6,1.16,2)
        table(6,0,-1)
        sign(-5.9,1.42,5.5,2.1,1.1);box(-5.9,.74,5.38,.14,1.48,.17)
        mark('read',-5.9,0,6.6)
        lamp(3.7,3.1,2.3,True)
        rod((3.7,3.54,2.3),(3.7,8.6,2.3),.037)
def theater():
    with yaw(-90,-34,0,41):
        post(0,0,0,.12,4,cream,S,n=22)
        for j in range(9):
            r=5+j*1.16;h=.28*(j+1)
            for a in range(-70,71,14):
                with yaw(a):
                    box(0,h/2+.0004*abs(a),r,2*(r+.6)*tan(radians(7)),h,1.2,shade('edd1aa'),S,'cb')
        for u in (-2,2):seat(u,.12,.15,180)
        for a in range(-72,73,24):
            with yaw(a):
                post(0,0,15.7,3.39,.47,cream,S,n=9);post(0,3.22,15.7,.44,.63,chalk,S)
def mill():
    with yaw(0,17,18,-13):
        post(0,0,0,16,5.36,chalk,A,4,22,'f')
        col(0,8,0,8.33,16,8.33)
        for h in (1,9.4,15.65):post(0,h,0,.34,5.54-h*.08,blue,'tile',n=22)
        spin(0,16,0,[(4.68,0),(4.58,.63),(1,5.1),(.17,5.88)],clay,'rooftile',20,'f')
        for a in range(0,360,45):
            with yaw(a):window(0,7,4.74,1,2,blue)
        rod((0,13,3.4),(0,13,6),.63,walnut,W)
        place('sails',0,13,6)
def sails():
    rod((0,0,-.56),(0,0,.84),.86,brass,M,.59,14,'f')
    for j in range(8):
        with at(r=(0,0,j*45+12)):
            box(0,5.42,0,.21,11,.29,walnut,W,'fb')
            cut((0,0,.05),[(0,2),(2.89,10.61),(.06,10.82)],.085,chalk,F,'f')
            span((0,2,.12),(2.89,10.62,.12),.11,.13,oak)
            for h in (9.56,10.21):box(1.29,h,.11,2.61,.19,.06,blue,F)
            wire([(0,10.78,0),(2.89,10.61,0),(7.66,7.66,0)],.032)
def summit():
    with yaw(0,-11,30,-27):
        for a in range(0,360,15):
            def qp(t,r):return pt(t,r,.012)
            def edge(t):return qp(t,3.61/max(abs(sin(radians(t))),abs(cos(radians(t)))))
            A0,B0,C0,D0=qp(a,3.18),edge(a),edge(a+15),qp(a+15,3.18)
            b.tri([[A0,B0,C0],[C0,D0,A0]],None,None,S,cream)
            with yaw(a):
                box(0,-5.51,3.4,1.04,11.12,.69,'75645b',C)
                box(0,.38+.001*(a%30),3.4,1.02,.81,.71,cream,S,'cb')
                box(0,.79+.001*(a%30),3.4,1.08,.18,.9,chalk,S,'b')
                if a%45==0:box(0,.46,3.82,.43,.41,.12,blue,'tile')
        post(0,-10.98,0,.16,4,'1bb2c5',P,n=18,e=.53)
        for y in (-2,-5,-8):rim(0,y,0,3.06,.18,.23,brass,M)
        mark('act',0,0,4.87)
        for a in range(30,331,30):
            with yaw(a):
                spin(0,0,9,[(1.28,0),(1.22,.43),(.94,.81),(.81,1.39),(.65,9.4),(.91,9.89),(1.24,10.21)],chalk,'marble',12)
                col(0,5,9,1.74,10,1.74)
                with b.far():post(0,0,9,10,.96,chalk,A,n=6)
                for h,r,c in [(.91,1.1,blue),(1.29,.94,gold),(9.3,.83,gold),(9.68,.96,blue)]:post(0,h,9,.2,r,c,M,n=12)
                box(0,10.35,9,2.39,.52,2.3,cream,S,'b')
                if a<330:
                    with yaw(15):
                        box(0,11.25,8.69,4.94,1.57,1.84,chalk,A,'fb')
                        box(0,11.3,8.7,4.98,.64,2.08,blue,'tile')
                        box(0,12.23,8.69,5.37,.41,2.43,cream,S,'b')
                if a%90==0:lamp(0,3.6,8.14, a==180)
        for s in pm:
            post(s*4.5,12,7.8,4,.079,gold,M)
            cut((s*4.5,0,7.8),[(0,16),(3.3,15.27),(2,14.3),(0,14)],.11,clay,F)
            box(s*4.5,7,8.68,1.31,5.68,.13,blue,F)
            box(s*4.5,4.58,8.76,1.32,.32,.06,gold,F)
        # Massive winding sheave above the opening
        for s in pm:
            box(s*4.32,3.31,0,.46,6.6,.51,walnut,W,'cb')
            span((s*4.32,4,0),(s*2,6.42,0),.25,.3,brass,M)
        box(0,6.51,0,9.85,.46,.56,oak,W,'b')
        arc(0,6.34,.44,1.42,.28,.34,brass,M)
        for j in range(6):
            with at((0,6.34,.44),(0,0,j*30)):box(0,0,0,.12,2.93,.16,brass,M)
        rod((1.43,6.5,.44),(1.43,-7,.44),.069,oak,W)
        post(1.43,-7.56,.44,.65,.4,brass,M,.47)


def white():
    floor(-50,48,-47,51,-30,0,'dac198','pavers')
    entrance(-14,48,6.6,7,chalk,A)
    floor(-36,-17,32,33.5,0,6,'ddbea2',PALE,chalk)
    floor(-36,36,-39,32,0,6,'ddbea2',PALE,chalk)
    floor(-30,6,-37,20,6,12,'f4ddbc',A,chalk)
    floor(-30,6,20,22.41,11.46,12,cream,S)
    rail(-12.35,12,22.29,35,0,blue,P)
    for x in range(-29,6,3):
        span((x,10.35,19.87),(x,11.54,21.97),.22,.26,walnut)
    floor(6,31,-37,30,6,12,'e2c7ae',PALE,chalk)
    floor(-27,27,-36,8,12,18,'e7d2b6',PALE,chalk)
    for x0,x1,z0,z1,y0,y in [(-26,-6,-37,8,18,24),(-6,4,-37,-5,18,24),(-25,4,-39,-16,24,30)]:
        for l,r,t,u in [(x0,min(x1,-14.5),z0,z1),(max(-7.5,x0),x1,z0,z1),(-14.5,-7.5,z0,-30.5),(-14.5,-7.5,-23.5,z1)] if x0<-14 else [(x0,x1,z0,z1)]:
            floor(l,r,t,u,y0,y,'f9ecd7',A)
    # Five turns and the cart incline
    stair((-14,0,44),0,5,6,12)
    stair((-8,6,25),-90,4.6,6,14)
    stair((12,12,20),0,4.6,6,12)
    stair((6,18,2),90,4.5,6,12)
    stair((-11,24,-4),0,4.2,6,12)
    stair((-32.9,6,17),0,3.8,6,15,ramp=True)
    floor(-36,-30,-19,2,6,12,cream,PALE,chalk)
    home(-25,6,30,11,9,5.65,cap=clay,inside=True,flowers=True)
    home(-8,12,19,12,10,6.27,cap=blue,inside=True,flowers=True)
    home(-20,12,19,10,9,8,cap=None)
    # The west stair returns behind the dyers' row.
    rail(-29.9,12,11,17,90,blue,P)
    home(2,12,19,7,9,8.4,flowers=True)
    home(24,12,28,11,10,7.8,cap=clay,flowers=True)
    home(22,12,16,12,7,5.5)
    home(-5,0,42,10.1,9,9.1,cap=blue,flowers=True)
    home(-24,0,41,10,7.33,5.6,cap=None,flowers=True)
    home(5,0,40,8,7,5,cap=clay)
    home(-19,24,6,9,9,5.33,cap=clay,flowers=True)
    home(-20,24,-5,10,9,8.3,cap=blue)
    home(-1,24,-6,8,8,6.3,flowers=True)
    home(20,18,6,10,9,5,cap=blue,flowers=True)
    home(11,18,-23,12,11,8.1,cap=clay)
    for x,y,z,a in [(32,0,-10,90),(31,0,3,90),(31,0,16,90)]:
        home(x+12,y,z,11,8,7,a,blue if z==3 else None)
    # Talus, broken vertical flutes and cypress against the white
    for x,z,r,h in [(-40,-22,9,22),(-32,-32,11,30),(-21,-39,10,32),(-4,-41,9,29),(8,-38,9,20),(25,-33,12,18),(34,-24,8,14),(-41,-8,5,9),(-39,26,3,7),(32,28,5,11)]:
        for j in range(5):
            X=x+rng.uniform(-r*.55,r*.55);Z=z+rng.uniform(-r*.55,r*.55)
            R=r*rng.uniform(.37,.75);Y=h*rng.uniform(.63,1.09)
            c=shade('b1937d')
            b.loft([((X,-1,Z),R*1.27,R),((X-1,Y*.76,Z),R,R*.88),((X-1,Y,Z),R*.59,R*.6)],'cliff',c,7,False,sq=.69)
            col(X,Y/2,Z,R*1.55,Y,R*1.46)
            if j<3:
                with b.far():post(X,0,Z,Y,R*1.28,c,'cliff',R*.63,5)
    for j in range(14):
        z=20-j*4;X=29+sin(j*.9)*1.3
        h=12+4*sin(j*1.5)
        b.loft([((X,0,z),6,5),((X-1,h*.79,z),4.1,3.4),((X-2,h,z),2.3,2.7)],'cliff',shade('c79976'),8,False,sq=.62)
        col(X,h/2,z,7,h,5)
        with b.far():post(X,0,z,h,5,ash,'cliff',3,5)
    for u in (-28,-21,-14,-7,0):
        with yaw(-90,-26,18,u):
            box(0,2.44,0,4,4.9,.58,ash,S,'b')
    for x,y,z,h in [(-18,0,44,8),(-35,6,28,11),(-25,12,9,10),(7,12,11,7),(-24,24,4,8),(9,18,-6,10),(29,12,16,9),(-32,12,-4,9),(6,18,-14,9)]:
        post(x,y,z,h,.21,walnut,'bark');col(x,y+2,z,.52,4,.52)
        spin(x,y+1,z,[(.65,0),(1.34,h*.26),(.85,.81*h),(.06,h)],'235443',P,8,'f')
    clothline((-19.6,11.6,30),(-6,13,20))
    clothline((4,19.5,19),(18.9,18,24))
    clothline((-15.3,31.7,5),(-4,31.7,2))
    for x,y,z,w in [(-3,6,31.8,16),(19,12,29.8,24),(-25,6,33.29,16),(20,18,7.8,12),(-19,24,7.8,13),(-15,30,-38.7,19)]:rail(x,y,z,w,0,blue,P)
    for x,y,z in [(-18,6,32.8),(-18,12,19.78),(18,12,29),(5,18,7.1),(-7,24,7),(-19,30,-17)]:
        jar(x,y,z);post(x,y+1,z,1.44,.061,iron);lamp(x,y+2.61,z)
    for X,Y,Z,N in [(-16,6,20,8),(-6,6,20,10),(6,6,30,12),(-7,18,8,10),(15,12,8,8)]:
        for i in range(N):
            u=X+.48+i
            box(u,Y+.33,Z+.04,.97,.64,.19,shade('c5a486'),S)
            if i%4==0:box(u+.44,Y+.87,Z+.03,.92,.4,.16,cream,S)
        box(X+N/2,Y+5.36,Z+.16,N,.24,.35,blue,'tile')
    # A mason has left a shutter and a bucket on the west landing
    ladder(-18,6,23,5.23);jar(-17,6,23)
    for u in (-26,-20,-14,-8,-2,4,10,16,22,28):
        with yaw(0,u,0,46):
            for j in range(4):
                x=rng.uniform(-2,2)
                if -17<x+u<-11:continue
                b.rock((x,-.012,rng.uniform(-1,1)),(.31,.24,.26),S,shade(ash),1)
    # Downpipes with copper knees, and washed mortar repairs under the eaves
    for x,y,z,h in [(-30.32,6,30,5.62),(-2.35,12,19,6.27),(18.77,12,28,7.8),(-9.6,0,42,9.1),(-1,0,42,9.1),(-20,0,41,5.6),(15.23,18,6,5),(-14.79,24,6,5.33)]:
        wire([(x,y+h,z+.19),(x,y+.71,z+.19),(x,y+.25,z+.46),(x,y+.25,z+.74)],.109,'438688',M)
        for i in range(3):post(x,y+1.34+i*(h-1.8)/3,z+.19,.093,.148,brass,M)
    for x,y,z in [(-17,6,20.23),(3,6,20.2),(12,6,30.21),(-16,18,8.11)]:
        wire([(x,y+5.36,z),(x,y+2.38,z),(x+.34,y+2.14,z),(x+.34,y+.24,z)],.13,'4c817d',M)
        for i in range(2):post(x,y+3+i*1.52,z,.14,.18,brass,M)
    dig();theater();mill();summit()
    table(-22,30,-29);jar(-22,30,-31);mark('secret',-22,30,-30)
    mark('view',-11,24,-3)
    stands((-10,6,30,2),(14,12,25,3),(-3,18,6,2),(-13,30,-20,3))
    walk.extend([(-14,0,60),(-14,0,44),(-14,6,32),(-14,6,25),(-8,6,25),(6,12,25),(12,12,25),(12,12,20),(12,18,8),(12,18,2),(6,18,2),(-6,24,2),(-11,24,2),(-11,24,-4),(-11,30,-16),(-11,30,-22.53)])
    shot('entry',(-14,1.73,50),(-13,13,19))
    shot('view',(-11,25.7,-3),(-11,36,-22),16)
    shot('dig',(5,2,50),(19,3,40),23)
    shot('lane',(11,13.8,24),(1,18,14))
    shot('mill',(7,19.65,5),(16,26,-11))
    shot('top',(-11,25.7,5),(-11,35,-20))
    shot('well',(-11,31.7,-22.7),(-11,28,-27),16)
    shot('shaft',(-11,31.75,-23.94),(-11,20,-27),15)
    shot('room1',(-25,7.72,30.6),(-25,7.7,24),15)
    shot('room2',(-8,13.7,18.6),(-7,13.5,12),16)


def audit():
    with open(os.path.join(GAME,'models',name+'.glb'),'rb') as f:data=f.read()
    n=struct.unpack_from('<I',data,12)[0];g=json.loads(data[20:20+n])
    def arr(i,ty):
        d=g['bufferViews'][g['accessors'][i]['bufferView']]
        return np.frombuffer(data,ty,d['byteLength']//4,28+n+d['byteOffset'])
    for node in g['nodes']:
        if node['name']=='col':
            pr=g['meshes'][node['mesh']]['primitives'][0]
            pos=arr(pr['attributes']['POSITION'],'<f4').reshape(-1,3)
            faces=arr(pr['indices'],'<u4').reshape(-1,3)
    # Host ground continues to radius 80
    j=len(pos);pos=pos.tolist()+[[-80,0,-80],[-80,0,80],[80,0,80],[80,0,-80]]
    tree=BVHTree.FromPolygons(pos,faces.tolist()+[[j,j+1,j+2,j+3]])
    bad=[];steps=[];hits=0;prev=None
    def test(p,key):
        nonlocal hits
        x,y,z=p
        hit=tree.ray_cast((x,y+.36,z),(0,-1,0),.64)[0]
        if hit is None:bad.append(('floor',key,p));return y
        for h in (.47,1.18,1.78):
            for dx,dz in [(1,0),(-1,0),(0,1),(0,-1)]:
                hits+=1
                if tree.ray_cast((x,hit.y+h,z),(dx,0,dz),.32)[0] is not None:bad.append(('body',key,p,h))
        if tree.ray_cast((x,hit.y+.05,z),(0,1,0),1.84)[0] is not None:bad.append(('ceiling',key,p))
        return hit.y
    # Check the side lanes separately so a clipped rail is caught too.
    sidebad=[]
    routes={
        'white':[[(-14,6,30.9),(-25,6,30.9),(-25,6,26)],
                 [(7,12,21.25),(-8,12,21.25),(-8,12,15)],
                 [(-32.9,6,30),(-32.9,6,17),(-32.9,12,2),(-32.9,12,0),(-28.57,12,0),(-28.57,12,18)]],
        'water':[[(-2,2.4,4),(11,2.4,4),(11,2.4,-8),(11,6,-17),(12,6,-20),(12,6,-27)],
                 [(-19,0,17),(-19,0,15),(-19,2.4,8),(-19,2.4,5)]],
        'fair':[[(-26,0,5),(-26,0,3),(-26,3,-5),(-26,3,-18)],
                [(26,0,18),(26,0,19.5),(26,7,35.5),(26,7,37),(43.36,7,37),(43.36,7,6),(43.36,3,-5)],
                [(-2.65,3,-21),(-2.65,3,-22.63),(-2.65,8.27,-34.63),(-2.65,8.27,-36.5)]]}
    for i,path in enumerate([walk]+routes[site]):
        n=0
        for a,q in zip(path,path[1:]):
            x,y,z=V(q)-a
            offset=V([z,0,-x])/hypot(z,x)
            for p in np.linspace(a,q,ceil(hypot(x,z)/.5)+1):
                for u in ([-.89,.89] if i==0 else [0]):
                    test(p+offset*u,'side'+str(i));n+=1
        print('CLEARANCE',site,i,n,'probes',len(bad),'faults',bad[:2],flush=True)
        sidebad.extend(bad);bad=[]
    for a,q in zip(walk,walk[1:]):
        for p in np.linspace(a,q,ceil(np.linalg.norm(V(a)-q)/.5)+1):
            y=test(p,'route')
            if prev!=None:steps.append(abs(y-prev))
            prev=y
    from collections import Counter
    marks=Counter(o['name'][3:].split('#')[0] for o in g['nodes'] if o['name'].startswith('at_'))
    print('ANCHORS',name,dict(marks))
    assert all(marks[k]==v for k,v in dict(entry=1,view=1,trade=2,act=1,stand=10,sit=4,read=1,secret=1).items()) and marks['warm']<=8
    for node in g['nodes']:
        key=node['name'][3:].split('#')[0]
        if key in 'entry view stand sit trade secret act read'.split():
            p=node['translation'];test(p,key)
            if tree.ray_cast((p[0],75,p[2]),(0,-1,0),75-p[1]-.1)[0] and key in ['stand','secret','view']:
                print('check cover',key,p)
    print('WALK',name,len(steps)+1,'floor samples <=0.5m, max delta',round(max(steps),4),hits,'body rays, faults',len(bad),bad[:3],bad[-3:],flush=True)
    if not draft:assert not bad and not sidebad and max(steps)<=.35
def render():
    old=sys.argv;sys.argv=['preview.py','--'];m=runpy.run_path(os.path.join(H,'preview.py'));sys.argv=old
    scene=bpy.context.scene;scene.cycles.samples=2 if draft else 3;scene.cycles.max_bounces=2
    scene.render.threads_mode='AUTO';scene.view_settings.look='AgX - Medium High Contrast'
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    def v(p):return mathutils.Vector((p[0],-p[2],p[1]))
    objs=[];lights=[]
    for nm,p in [(name,(0,0,0))]+parts:
        if nm.endswith('_paper'):p=(9,6.2,-17.7)
        before=set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models',nm+'.glb'))
        for o in set(bpy.data.objects)-before:
            if o.name.startswith('at_warm'):lights.append(o.location.copy()+v(p))
            if o.type!='MESH':continue
            o.location+=v(p)
            part=o.name.split('.')[0]
            if part=='col':o.hide_render=True;continue
            m['opt'].update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
            for slot in o.material_slots:slot.material=m['material']('surface')
            objs.append((o,part,nm))
    for l in lights:
        lamp=bpy.data.lights.new('brazier','POINT');lamp.energy=540;lamp.color=(1,.44,.16);lamp.shadow_soft_size=.54
        o=bpy.data.objects.new('warm',lamp);scene.collection.objects.link(o);o.location=l
    bpy.ops.mesh.primitive_plane_add(size=25000,location=(0,0,-.014))
    mat=bpy.data.materials.new('earth');mat.use_nodes=True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*hexc(dict(white='a9947c',water='b36744',fair='7d804b')[site]),1)
    bpy.context.object.data.materials.append(mat)
    world=bpy.data.worlds.new('sky');scene.world=world;world.use_nodes=True
    sun=bpy.data.lights.new('sun','SUN');sun.angle=.036
    ob=bpy.data.objects.new('sun',sun);scene.collection.objects.link(ob);ob.rotation_euler=(radians(53),0,radians(-40))
    cam=bpy.data.cameras.new('camera');cam.clip_start=.056;cam.clip_end=17000
    co=bpy.data.objects.new('camera',cam);scene.collection.objects.link(co);scene.camera=co
    cams.update(hero=((74,66,133),(0,14,0),35),back=((-101,72,-118),(0,13,0),36),side=((154,47,14),(0,14,0),34),
        front=((0,25,154),(0,16,0),38),far=((1090,2,4880),(0,18,0),1220),range=((84,23,288),(0,17,0),75))
    shots=next((x.split('=')[1].split(',') for x in args if x.startswith('--shots=')),[])
    if shots==['all']:shots=list(cams)+[s+'-night' for s in cams]
    files=[]
    for s in shots:
        a=s.split('-')[0];night=s.endswith('-night');far=a=='far'
        if a not in cams:continue
        for o,part,nm in objs:
            alt=a=='release'
            o.hide_render=far!=(part=='far') or (nm.endswith(('_open','_paper')) and not alt) or (alt and nm.endswith('_net'))
        world.node_tree.nodes['Background'].inputs[0].default_value=(.024,.043,.104,1) if night else (.32,.53,.91,1)
        sun.energy=.48 if night else 4.4;sun.color=(.49,.65,1) if night else (1,.854,.67)
        size=(480 if draft else (1000 if a=='hero' else 576))
        p,t,cam.lens=cams[a]
        co.location=v(p);co.rotation_euler=(v(t)-v(p)).to_track_quat('-Z','Y').to_euler()
        scene.render.resolution_x=size;scene.render.resolution_y=int(size*.625)
        file=os.path.join(out,name+'_'+s+'.png');scene.render.filepath=file
        bpy.ops.render.render(write_still=True);files.append(file)
    sheet=Image.new('RGB',(1200,250*ceil(len(files)/3)))
    for i,f in enumerate(files):sheet.paste(Image.open(f).resize((400,250)),(i%3*400,i//3*250))
    sheet.save(os.path.join(out,name+'_sheet.png'))
def count(k):return sum(len(d['p']) for ds in k.values() for d in ds)
def verify_glb(model):
    """Read back every primitive, including detail, collision and attachments."""
    with open(os.path.join(GAME,'models',model+'.glb'),'rb') as f:raw=f.read()
    magic,version,size,n=struct.unpack_from('<4sIII',raw)
    assert magic==b'glTF' and version==2 and size==len(raw)
    g=json.loads(raw[20:20+n])
    def stream(key):
        acc=g['accessors'][key];view=g['bufferViews'][acc['bufferView']]
        a=np.frombuffer(raw,{5126:'<f4',5125:'<u4',5121:'u1'}[acc['componentType']],
            count=acc['count']*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[acc['type']],offset=n+28+view['byteOffset'])
        assert np.isfinite(a).all()
        return a.reshape(acc['count'],-1)
    totals={}
    for obj in g['nodes']:
        part=obj['name']
        if part.startswith('at_'):
            assert np.allclose(b.anchor[part[3:]],obj['translation'])
            continue
        totals[part]=0
        for pr in g['meshes'][obj['mesh']]['primitives']:
            attrs={k:stream(i) for k,i in pr['attributes'].items()}
            p=attrs['POSITION'];ix=stream(pr['indices']).ravel()
            assert ix.max()<len(p) and not len(ix)%3
            totals[part]+=len(ix)//3
            if part=='col':
                assert len(ix)%36==0
                for boxpts in p[ix].reshape(-1,36,3):
                    assert len(np.unique(boxpts,axis=0))==8
            else:
                for key in ('COLOR_0','NORMAL','TEXCOORD_0','TEXCOORD_1'):assert len(attrs[key])==len(p)
    near=totals['mesh']+totals.get('det',0)
    assert near<=110000 and totals.get('far',0)<=5000
    if model.endswith('_paper'):assert near==200
    else:assert totals.get('far',0)>0
    print('VERIFIED',model,totals,flush=True)
def save(n):
    if '--verify' in args:
        verify_glb(n)
        return
    b.crisp()
    p=np.concatenate([d['p'] for d in b.k['s']]).reshape(-1,3)
    print('ASSET',n,count(b.k),count(b.detv),count(b.farv),len(b.col),'aabb',p.min(0).round(2),p.max(0).round(2),flush=True)
    if '--check' in args:return
    if not draft:
        # Sun bleaching, local accumulation of dirt below eaves, and oxide.
        from kit import L
        for d in b.k['s']:
            if d['u2'][0,0,1]>0:continue
            x,y,z=d['p'].transpose(2,0,1)
            t=.5+.23*np.sin(.45*x+.72*z)+.23*np.cos(.62*y-.3*x+.21*z)
            a=np.clip(1-y*.08,0,1)*.23
            d['c'][...,:3]*=(.85+.23*t-a)[...,None]
            if int(d['u2'][0,0,0])==L[M]:
                d['c'][...,:3]*=1+np.clip(.73-t,0,.68)[...,None]*V([.33,-.2,-.41])
    if not draft:assert count(b.k)+count(b.detv)<=110000 and count(b.farv)<=5000
    b.save(n,0 if draft else (7 if n==name else 1.4),12)
def build():
    global site,b,rng,cams,walk,name,parts
    for site in ['white','water','fair']:
        if site not in globals() or any(not x.startswith('--') for x in args) and site not in args:continue
        name='qa_'+site;parts=[];cams={};walk=[];b=B(31);rng=random.Random(312)
        globals()[site]()
        # Deep footing below outlying buttresses and talus. Exposed grade belongs to the terrain.
        x,z0,z1=dict(white=(53,-52,57),water=(62,-55,51),fair=(52.2,-50,49.2))[site]
        box(0,-15.06,(z0+z1)/2,2*x,29.88,z1-z0,ash,'cliff','cf')
        save(name)
        if '--check' not in args:audit()
        for nm,p in parts:
            b=B(14);globals()[nm[3+len(site)+1:] if not nm.endswith('_vane') else site+'_vane']()
            save(nm)
        if any(x.startswith('--shots=') for x in args):render()




coal='22212a';gun='43414a';sand='d99862'
def wheel(x,y,z,r):
    rod((x,y,z-.23),(x,y,z+.16),r,coal,M,n=20)
    arc(x,y,z+.19,r*.91,r*.15,.24,steel,n=20)
    arc(x,y,z+.24,r*.76,r*.09,.12,rust,n=20)
    for a in range(0,180,30):
        with at((x,y,z+.23),(0,0,a)):box(0,0,0,.11,r*1.52,.14,gun,M)
    rod((x,y,z+.12),(x,y,z+.46),.29,brass,M,n=9)
def engine():
    # Running board tilted off the break. Local +x points out along the boiler.
    with at((-4,39,-16),(0,0,-68)):
        box(10,1.76,0,20.6,1.24,5,coal,M,'fb')
        box(10,2.57,0,21.52,.47,6.3,rust,M,'fb')
        rod((4,5,0),(20,5,0),2.56,coal,M,2.41,24,'f')
        box(3.1,5.06,0,6,5.22,5.8,gun,M,'fb')
        box(3,8,0,7,.62,6.57,coal,M,'fb')
        box(3,8.4,0,5.79,.37,4.3,rust,M)
        for s in pm:
            with yaw(90*s,3,0,0):
                for j in range(3):window((j-1)*1.68,5.85,3,1.25,1.94,coal)
            for j in range(2):window(1.6+2.57*j,5.94,2.93*s,2.11,2.25,coal)
        for x in (6.3,8,10.2,12.4,14.6,16.8,19.76):
            r=2.75-x*.013
            rod((x,5,0),(x+.22,5,0),r,brass if x in (6.3,16.8,19.76) else gun,M,n=22)
        for i in range(2):
            spin(9+3.85*i,7,0,[(1.28,0),(1.1,.65),(1.09,1.71),(.86,2),(.41,2.17)],gun,M,14,'f')
            post(9+3.85*i,8.53,0,.19,1.13,brass,M,n=14)
        spin(17.6,6,0,[(1,0),(.83,2.8),(1.82,4.44),(1.83,4.84),(1.19,5.35)],coal,M,14,'f')
        rim(17.6,10.71,0,1.79,.19,.29,brass,M,14)
        post(17.6,11.35,0,.025,1.01,dark,P,n=14)
        for s in pm:
            with yaw(90-s*90):
                with b.far():
                    for x in (2,6,10,14,17):
                        b.cyl((x*s,1.12,2.38),(x*s,1.12,3.13),1.71,None,M,coal,6,False)
                for i,x in enumerate((2,5.4,9,13,17)):
                    wheel(x*s,1.18,2.64,1.52 if i<2 else 1.89)
                for h in (3.3,5.3):
                    wire([(5*s,h,2.68),(14*s,h,2.68),(16*s,h+.61,2.68),(19*s,h+.61,2.68)],.12,brass)
                span((2*s,.56,3.17),(17*s,.56,3.17),.21,.34,steel,M,'b')
                span((9*s,.56,3.34),(18.6*s,2.32,3.34),.23,.35,rust,M,'b')
                for x in (2,5.4,9,13,17):rod((s*x,.56,3.15),(s*x,.56,3.52),.21,brass,M)
                with b.detail():
                    for x in np.arange(0,20,.53):box(x*s,2.56,3.17,.127,.13,.06,gold,M)
        with yaw(90,20,5,0):
            for i in range(3):rod((0,0,i*.27),(0,0,.29+i*.27),2.48-i*.39,[gun,brass,coal][i],M,n=24)
            for i in range(14):
                with at(r=(0,0,i*360/14)):box(0,1.98,.54,.13,.19,.15,steel,M)
            rod((0,0,.68),(0,0,1),.79,gold,M,n=14)
            rod((0,0,.98),(0,0,1.08),.63,lit,P,n=14,e=1)
            for i in range(-5,6):
                span((i*.56,-2.3,0),(i*.39,-4.62,3-abs(i)*.33),.23,.26,rust,M)
            for s in pm:span((s*2,-4.63,1.3),(0,-4.63,3.13),.28,.26,gun,M)
    for s in pm:
        for j in range(6):
            with yaw(56*(j%2),-9+j*1.2,43.7-j*.71,-16+s*1.99):
                arc(0,0,0,.87,.29,.29,brass if j%2 else steel,n=12)
        span((-9,43.7,-16+s*2),(-2.5,39,-16+s*2),.4,.44,iron,M,'f')
        cable((-10,40,-16+3*s),(1,36,-16+2.4*s),4.7,.14,coal)
def trestle():
    with yaw(0,0,0,-16):
        for x0,x1 in [(-56,-9),(20,56)]:
            x=(x0+x1)/2;d=x1-x0
            box(x,42,0,d,1.34,7,gun,M,'fb')
            for j in np.arange(x0+.55,x1,1.3):box(j,42.86,0,.62,.48,8.2,oak,W)
            for s in pm:
                z=3.6*s
                for h in (37,41.45,42.36):box(x,h,z,d+.4,.58,.65,rust,M,'f')
                box(x,43.31,s*2.3,d,.58,.39,steel,M,'f')
                for i in range(7):
                    u=x0+i*d/7
                    box(u,39.1,z,.41,4.6,.51,gun,M)
                    span((u,37,z),(u+d/14,41.5,z),.39,.39,rust,M,'f')
                    span((u+d/14,41.5,z),(u+d/7,37,z),.39,.39,rust,M)
                rail(x,42.73,z,d,0,iron,M)
                a=x1 if x1<0 else x0
                for j in range(4):
                    span((a,41-j*1.25,z),(a-copysign(rng.uniform(1,4),a),40-j*1.5-rng.random()*2,z),.38,.42,rust,M)
        for x in (-48,-16,28,51):
            for s in pm:
                for t in pm:
                    X=x+s*5.6;Z=t*6
                    box(X,3.3,Z,3,6.6,3,'815347','concrete','fcb',t=.77)
                    span((X,5.6,Z),(x+s*2.75,42,t*3.45),1.13,1.07,gun,M,'fc')
                    span((X+.48*s,5.6,Z+.4*t),(x+s*2.75+.48*s,42,t*3.45+.4*t),.21,1.36,rust,M)
                    for j in range(4):
                        u,v=5+j*7.9,12.9+j*7.9
                        a=5.6-.079*(u-5);r=a-.62;d=6-.07*(u-5)
                        span((x+s*a,u,t*d),(x-s*r,v,t*(d-.55)),.39,.44,rust,M,'f' if t==1 else '')
                        span((x+s*a,u,t*d),(x+s*r,v,-t*(d-.55)),.38,.43,gun,M)
                        box(x+s*a,u,t*d,1.51,1.01,1.5,rust,M)
                for j in range(5):
                    y=5+7.9*j;a=5.6-j*.62;d=6-j*.55
                    box(x,y,s*d,a*2,.58,.72,gun,M,'f')
                    box(x+s*a,y,0,.72,.58,d*2,gun,M)
            for s in pm:
                span((x+s*3,28,0),(x+s*8,37,0),.79,.86,rust,M,'f')
        cable((-15,43,3),(22,41,3),12,.12,iron,19)
        cable((21,43,-3),(12,22,-2),5,.11)
    engine()
def rooster(c,k=''):
    # hammered plate tail, fanned into three long split sickles
    cut((0,0,0),[(-2,.86),(-1.2,-.49),(.33,-.88),(1.63,.11),(1.81,1.39),(.6,2),(-.49,1.2)],.36,c,M,k)
    for i in range(3):
        with at((-1.15,.59,.03-i*.08),(0,0,i*22-14),1-.14*i):
            cut((0,0,0),[(.4,-.46),(-2,1.03),(-3.8,.74),(-2.83,1.5),(-1.37,1.93),(-.2,1.33)],.25,[c,rust,brass][i],M,k)
            cut((0,0,0),[(-3.73,.74),(-2.84,1.37),(-4.22,-.8)],.23,c,M,k)
    cut((0,0,0),[(.63,.9),(.69,2.68),(1.47,3.25),(2.2,2.93),(1.98,1.91),(1.55,.04)],.39,cream,M,k)
    cut((0,0,0),[(2,2.94),(3.31,2.37),(1.95,2.31)],.3,gold,M,k)
    for i in range(3):
        cut((.69+i*.51,2.88,0),[(-.37,1.29-i*.19),(.51,.36),(.48,-.21),(-.1,-.18)],.31,red,M,k)
    rod((1.74,2.69,-.23),(1.74,2.69,.23),.16,coal,M)
    for s in pm:
        cut((0,0,.21*s),[(-1.69,.97),(.29,1.2),(.91,.74),(.09,-.14)],.12,teal,M)
        span((s*.55,-.3,0),(s*.85,-1.49,0),.19,.18,brass,M)
    box(0,-1.48,0,10,.21,.25,c,M,k)
    cut((0,-1.48,0),[(4,-.68),(6,0),(4,.68)],.25,gold,M,k)
def water_vane():
    with at((0,2.26,0),(0,0,-9),1.46):rooster('cf7b43','f')
    post(0,0,0,1,.22,iron)
def tower():
    with yaw(0,33,0,18):
        for a in range(0,360,90):
            with yaw(a):
                span((-5,0,5),(-3.66,19,3.66),.64,.68,walnut,W,'fc')
                box(-5,.71,5,1.43,1.42,1.43,ash,'concrete','cb')
                for j in range(3):
                    r=5-j*.43;h=1+j*6
                    box(0,h,r,2*r,.41,.34,oak,W)
                    for s in pm:span((r*s,h,r),((.43-r)*s,h+6,r-.43),.26,.28,rust,M,'f')
                col(0,9,4.5,9,18,.36)
                rail(0,18.3,6.33,12.6,0,iron,M)
        box(0,18,0,13,.6,13,oak,W,'f')
        post(0,18,0,9.36,5.68,teal,'corrugated',n=26,k='f')
        for h in (18.7,20,25,26.6,27.4):post(0,h,0,.29,5.86,rust,M,n=26)
        for i in range(24):
            with yaw(15*i):box(0,22.8,5.66,.096,8.61,.11,'336165',M)
        spin(0,27.3,0,[(6.48,0),(6.41,.54),(.51,3.49),(.38,4.92)],rust,'corrugated',24,'f')
        place('vane',0,32,0)
        wire([(5,20,0),(6.4,20,0),(7,19,0),(7,7,0),(7,6,1),(7,6,4)],.49,gun)
        for j in range(6):post(7,8+j*1.84,0,.29,.66,rust,M)
        ladder(-3,0,10.53,19)
def neon(x,y,z,k=1,c=ember):
    with at((x,y,z),k=k):
        box(0,0,0,6.6,2.42,.37,coal,M,'b')
        for s in pm:box(0,s*1.15,.22,6.33,.09,.06,cream,P,e=.62)
        for i,pts in enumerate([[(-.63,.03),(-.06,.86),(.6,0),(.13,-.72),(-.26,-.32),(.6,0)],[(-.71,.55),(-.2,.19),(.04,.26),(.22,.77),(.5,.23),(-.32,-.77)],[(.53,.64),(-.32,.83),(-.68,.18),(.49,-.16),(.11,-.74),(-.6,-.48)],[(-.53,.74),(.52,.42),(-.35,-.57),(.38,-.31)]]):
            alt=int(k*100)%4
            if alt==0:alt=int(round(y*10))%4
            wire([(u+((i+alt)%4)*1.48-2.2,v*(-1 if alt==2 else 1),.29) for u,v in pts],.069,c,P,2.27)
def jukebox():
    box(0,.83,0,1.86,1.66,.83,brass,M,'cb')
    rod((0,1.61,-.43),(0,1.61,.43),.92,brass,M,n=24)
    for r,c,e in [(.84,lit,1.46),(.67,teal,.74),(.5,gold,0)]:
        arc(0,1.61,.44,r,.095,.12,c,M,0,180,14,e)
        for s in pm:box(s*r,.99,.44,.1,1.29,.12,c,P,e=e)
    rod((0,1.59,.44),(0,1.59,.53),.43,coal,M,n=18)
    rod((0,1.59,.53),(0,1.59,.6),.14,ember,P,e=1)
    for i in range(7):
        with b.detail():box(.11*(i-3),.68,.456,.053,.59,.041,coal,M)
        box(.113*(i-3),1.1,.5,.084,.16,.15,cream,P)
    mark('act',0,0,1.66)
def fan():
    post(0,-.4,0,.63,.38,brass,M,n=12,k='f')
    for i in range(5):
        with yaw(i*72),at(r=(8,0,0)):
            box(1.21,0,0,2.23,.091,.55,teal,M,'fb')
            box(2,0,0,.16,.12,.57,cream,M)
def diner():
    with yaw(0,-19,2.4,-1):
        room(27,9,5.35,teal,'corrugated',4)
        for side in pm:
            for i in range(4):
                x=side*(3.86+i*2.62)
                for z,a in [(.24,0),(-.26,180),(-8.53,0)]:
                    with yaw(a,x,0,z):window(0,2.38,0,2.15,1.96,gun)
                for h in (.32,1.13,3.7,4.86):box(x,h,.35,2.66,.16,.19,cream,M)
            box(7.73*side,.73,.38,11.55,.28,.18,red,M)
            for j in (4.5,8.9):wheel(side*j,-.11,.46,1.03)
            for j in range(3):box(side*(6.48+j*2.63),5.95,-4.38,1.8,1.3,2.54,gun,M,'b')
        for s in pm:
            span((0,5.87,-4.51),(0,5.4,-4.51+5.28*s),28,.39,cream,'corrugated','f')
            for x in (-3,3):box(x,6.32,0,.21,2.22,.21,rust,M)
        neon(0,7.39,0,1.51)
        box(0,.024,-4.5,25.96,.049,8.2,'cb906e','tile')
        for x in (-10,-5,8.8):
            table(x,0,-2.57,1.36,2.76,cream)
            for s in pm:
                box(x+s*1.45,.36,-2.57,.74,.72,2.84,red,'leather','cb')
                box(x+s*1.82,.94,-2.57,.32,1.26,2.84,red,'leather','cb')
                box(x+s*1.82,1.53,-2.57,.34,.13,2.86,cream,M)
            mark('sit',x,0,-4.44)
            lamp(x,4.44,-2.6,x==-5)
            post(x,4.8,-2.6,.73,.06)
        counter(7,0,-6.42)
        for i in range(12):
            for j in range(4):
                box(i*2.1-11.54,.056,-j*2-.97,2.06,.018,1.95,'be6045' if (i+j)%2 else 'ffe1b5','tile')
        for x in range(-12,13,3):
            box(x,5.04,-4,.18,.28,8.87,steel,M)
            if abs(x)>1:box(x,1.88,-8.42,.17,4,.18,brass,M)
        for y in (.47,1.18,3.57,4.56):
            box(0,y,-8.54,25.9,.11,.22,cream,M)
        for x in (-10,-5,8.8):
            for i in range(2):
                spin(x,1.02,-3.4+i*.29,[(.1,0),(.11,.31),(.046,.38),(.034,.51)],red if i else gold,P,8)
        with yaw(0,0,0,-7.83):jukebox()
        lamp(0,3.94,-6.6,True);post(0,4.44,-6.6,.9,.04)
        place('fan',0,4.92,-3.12)
        post(0,4.94,-3.12,.49,.104)
        for s in pm:box(s*2.41,1.99,0,.27,4,.81,ember,P,e=.95)


def vault():
    with yaw(0,12,6,-23):
        room(16,11,7,'826559','concrete',5)
        arc(0,2.64,.38,3,.53,.67,steel,M,-27,207,22,k='f')
        for s in pm:
            box(s*2.84,1.47,.19,.69,3,1.1,gun,M,'b')
            for h in (.78,2.25):box(s*2.83,h,.75,.59,.42,.17,brass,M)
        with yaw(54,-4.71,2.79,2.8):
            rod((0,0,-.48),(0,0,.48),2.82,gun,M,n=26,k='f')
            col(0,0,0,5.56,5.6,1)
            for r,c in [(2.51,steel),(2.13,brass),(1.27,rust),(.82,steel)]:arc(0,0,.49,r,.21,.29,c)
            for i in range(12):
                with at((0,0,.6),(0,0,i*30)):
                    box(0,2.3,0,.26,.87,.38,steel,M)
                    box(0,.62,.24,.17,1.29,.16,brass,M)
            rod((0,0,.61),(0,0,1.12),.47,gold,M)
        neon(0,6.53,.45,1.05)
        counter(0,0,-7)
        for i in range(6):
            post((i-2.5)*.96,0,-5.8,.71,.11,steel)
            post((i-2.5)*.96,.67,-5.8,.14,.34,red,'leather')
        for j in range(3):
            h=1.31+j*1.11
            box(0,h,-9.85,8,.16,1,oak)
            for i in range(14):
                if rng.random()<.21:continue
                spin(i*.52-3.46,h+.08,-9.75,[(.134,0),(.15,.42),(.064,.57),(.061,.78)],rng.choice([teal,brass,red]),M,6)
        neon(0,5.14,-10,1,lit)
        for s in pm:
            for j in range(5):
                for i in range(4):
                    box(7.38*s,.67+i*.97,-2-j*1.77,.53,.92,1.69,gun,M)
                    box(7.09*s,.69+i*.97,-2-j*1.77,.09,.19,.45,brass,M)
            lamp(3*s,4.35,-5,True)
            post(s*3,4.77,-5,2.26,.045)
        table(5,0,-3);seat(-5,0,-4.4)
        crate(-6,0,-8);mark('secret',-5,0,-9)
def fuel():
    with yaw(0,6.9,0,23):
        for x in (-11,0,11):
            box(x,4.16,-4,1,8.32,1,teal,M,'fcb')
            box(x,1.34,-4,1.43,2.68,1.44,rust,M,'b')
            span((x,5,-4),(x,8.36,5.3),.58,.62,teal,M,'f')
            for s in pm:
                u=x+s*(4.52 if x==-11 and s==1 else 2.55)
                box(u,1.44,0,1.25,2.88,1.21,teal,M,'cb')
                box(u,.29,0,1.49,.58,1.5,rust,M,'b')
                box(u,2.31,.59,1.11,.78,.16,cream,P,'b')
                box(u,2.37,.69,.83,.38,.08,coal,P)
                box(u,2.43,.74,.49,.05,.04,lit,P,e=.95)
                rod((u,3.26,-.14),(u,3.26,.14),.46,cream,M,n=12)
                wire([(u+.61,2.7,0),(u+.96,2.33,0),(u+1.12,.55,0),(u+.91,.31,.23),(u+.69,.54,.43),(u+.51,1.89,.53)],.074)
        with at((0,8.52,0),(-5,0,0)):
            box(0,0,0,35,1.21,14,teal,'corrugated','fb')
            for s in pm:box(0,s*.42,0,35.49,.21,14.47,cream,M,'b')
            box(0,0,7.06,35,.16,.13,ember,P,e=1.51)
            for x in range(-15,16,5):box(x,-.71,0,.36,.16,8,cream,P,e=.9)
        neon(8,10.19,6.9,1.51)
        for x in (-9,11):lamp(x,5,-3.17,x==11)
    with yaw(0,-14,0,24):
        box(0,7,0,.88,14,.88,rust,M,'fcb')
        arc(0,13,0,3.12,.67,.58,teal,n=22,k='f')
        arc(0,13,.34,2.96,.16,.13,lit,n=22,e=2.1)
        neon(0,12.91,.51,1.23)
        for i in range(3):
            with at((0,5.3+i*1.81,.73)):
                for s in pm:span((-1,s*.88,0),(1,0,0),.18,.21,ember,P,e=1.94)
        sign(0,1.79,.56,2.91,1.5)
        mark('read',0,0,2)
def water():
    floor(-53,54,-46,50,-30,0,sand,'sand')
    floor(-42,43,-40,8,0,2.4,'b87a52','gravel','c79164')
    floor(3,40,-39,-17,2.4,6,'a04c31','redrock',sand)
    entrance(-14,46,6.1,9,rust,M)
    stair((-2,0,14),0,6,2.4,6,ash,'concrete')
    stair((-19,0,15),0,4,2.4,7,oak,W,True)
    stair((11,2.4,-8),0,5,3.6,9,oak,W)
    stair((34,2.4,-5),0,4,3.6,12,rust,M,True)
    for x,w in [(-32,19),(-10,10),(10,16),(32,18)]:rail(x,2.4,8,w,0,rust,M)
    for x,w in [(5,4),(22,15)]:rail(x,6,-17,w,0,rust,M)
    with yaw(0,0,0,-5):trestle()
    tower();diner();vault();fuel()
    # Braced tracks, telegraph wires and a wind-torn warning line
    for x in (-39,-30,-21,-12,23,32,41,50):
        box(x,45.1,-24.45,.2,5,.28,rust,M)
        box(x,47,-24.45,.24,.21,3.1,oak,W)
        for j in (-1,1):
            post(x,47,-24.45+j,.33,.17,teal,M)
            if x not in (-12,50):cable((x,47.27,-24.45+j),(x+9,47.27,-24.45+j),.8)
    for x in (3.73,20.75):
        for j in range(3):barrel(x+j*1.1,6,-25,rust,M)
    # Oil shed, roller shutter and repair bay
    with yaw(0,-35,0,22):
        box(0,4,0,17,8,19,'b64c2a','corrugated','fcb')
        box(0,8,0,18.4,.63,21.2,teal,M,'fb')
        for x in (-4,4):
            box(x,3,9.54,7,6,.31,gun,M,'b')
            for j in range(10):box(x,.31+j*.58,9.79,6.72,.54,.31,shade(steel),M)
            box(x,6.61,9.77,6,1,.4,teal,M)
            for i in range(4):box(x-2.31+i*1.56,6.6,10,1.44,.74,.13,lit,P,e=.63)
        neon(0,8.91,10,1.54)
        for y in (1,5):
            for j in range(4):
                with yaw(90,8.49,y,-7+j*4):window(0,.39,0,3,1.33,teal)
        for j in range(4):barrel(j*1.05,0,11.1,rust,M)
        for j in range(3):
            with at((j*1.57,.49,12.81+rng.random()),(0,rng.randrange(120),85)):barrel(0,0,0,teal,M)
        ladder(-7.3,0,12.1,9)
        crate(-4,0,11);crate(-5,0,11)
    for x,z,h,r in [(-48,-16,30,8),(-42,-36,37,11),(-32,-39,24,8),(-19,-42,17,9),(1,-40,11,9),(40,-37,27,9),(48,-23,35,8),(51,-5,22,8),(49,11,11,6),(-48,6,18,7),(-49,31,12,6)]:
        mesa(x,z,h,r)
    for x,z in [(-5,42),(-25,43),(18,35),(43,23),(-23,18),(42,1)]:
        post(x,0,z,3.01,.31,'476744',P,.24)
        for s in pm:
            y=rng.uniform(1.24,1.83)
            wire([(x,y,z),(x+.59*s,y+.12,z),(x+.79*s,y+.46,z),(x+.79*s,y+1.1,z)],.21,'54704c',P)
        for i in range(9):b.rock((x+rng.uniform(-1.6,1.6),.08,z+rng.uniform(-1,1)),(.42,.37,.31),'redrock',shade(rust),1)
    # pitched road repairs, sand drifts and discarded feed
    box(-6,.019,25,38,.038,9,'806559','asphalt')
    for j in range(8):
        box(-23+j*4,.051,25,1.54,.02,.16,cream,P)
    for x,z in [(-23,13),(-31,38),(19,33),(27,28),(21,12),(-41,34),(26,7)]:
        for j in range(8):
            b.rock((x+rng.uniform(-3,3),-.08,z+rng.uniform(-2,2)),(rng.uniform(.22,.96),rng.uniform(.3,.8),.52),'redrock',shade('cc7745'),1)
        for j in range(17):
            with b.detail():
                u=x+rng.uniform(-3,3);v=z+rng.uniform(-2,2)
                span((u,0,v),(u+.21,.59,v+.08),.042,.09,'bd8036',F)
    for x,z in [(17,30),(15.7,30),(-8,17)]:
        crate(x,0,z);barrel(x+1,0,z-1.42,teal,M)
    for x in (-6.65,.42,4.35,9.45,15.35,20.45):
        box(x,.08,23,2.09,.16,2.6,ash,'concrete')
    box(-14,.026,39,13,.052,21,'725d56','asphalt')
    for j in range(4):box(-14,.061,32+j*5,.24,.016,2.69,cream,P)
    for x in (-23,20):
        for z in (41,17,-3):
            post(x,0,z,10,.19,walnut,W);box(x,9.44,z,3.3,.23,.24)
            for s in pm:
                post(x+s,9.5,z,.39,.14,teal,M)
                if z!=41:cable((x+s,9.86,z),(x+s,9.86,17 if z<0 else 41),2)
    mark('view',-2,2.4,7)
    stands((-19,0,32,2),(-7,2.4,5,3),(15,6,-20,2),(12,0,18,3))
    walk.extend([(-14,0,58),(-14,0,32),(-2,0,32),(-2,0,14),(-2,2.4,8),(-2,2.4,4),(-19,2.4,4),(-19,2.4,-7.17)])
    shot('entry',(-14,1.7,47),(-9,12,18),17)
    shot('view',(-2,4.1,7),(1,29,-21),15)
    shot('deck',(-14,4.12,6),(4,20,-21),16)
    shot('vault',(12,7.7,-18),(11,9,-24),16)
    shot('booths',(-17,4.1,-7),(-26,4.4,-4),17)
    shot('room1',(-19,4.1,-1.55),(-21,4.13,-8),14)
    shot('room2',(12,7.69,-24),(11,8,-29),15)
    shot('engine',(19,23,16),(1,31,-21),31)
    shot('tower',(3,2,42),(30,17,18),17)
def mesa(x,z,h,r):
    for j in range(4):
        X=x+rng.uniform(-r*.68,r*.68);Z=z+rng.uniform(-r*.6,r*.6)
        H=h*rng.uniform(.68,1.04);R=r*rng.uniform(.55,.85)
        K=rng.uniform(.55,.83)
        b.loft([((X,u*H,Z),R*f,R*K*f) for u,f in [(-.03,1.37),(.27,1.13),(.65,.93),(.69,1.07),(.79,1),(.8,.86),(.93,.83),(.96,.94),(1,.88)]],'redrock',rust,8,False,sq=.6,tints=[shade(c) for c in ['ac633d','a44528','95391c','cf6237','bf552f','924026','97391d','db683a','e18b52']])
        col(X,H/2,Z,R*1.63,H,R*K*1.69)
        if j<3:
            with b.far():post(X,0,Z,H,R*1.32,rust,'redrock',R*.84,6)




slate='345064';wine='912240';honey='d88d36';lime='f2e2bf';pine='295352';stone='c9bca6'
def pennant(x,y,z,w,h,c=wine):
    box(x,y-h*.38,z,w,h*.76,.12,c,F)
    cut((x,y-h*.76,z),[(-w/2,0),(0,-h*.24),(w/2,0)],.12,c,F)
    for s in pm:
        box(x+s*w*.43,y-h*.37,z+.07,w*.043,h*.73,.027,gold,F)
        span((x,y-h*.19,z+.09),(x+s*w*.28,y-h*.42,z+.09),.053,w*.086,gold,F)
        span((x,y-h*.59,z+.09),(x+s*w*.28,y-h*.42,z+.09),.053,w*.086,gold,F)
    box(x,y,z,w+.63,.12,.17,brass,M)
def spire(x,y,z,r,h,c=slate):
    post(x,y,z,.63,r*1.13,walnut,W,n=12)
    spin(x,y+.43,z,[(r*1.23,0),(r*1.12,h*.14),(.47*r,h*.53),(.09,h)],c,'slate',12,'f')
    for i in range(8):
        with yaw(i*45,x,y,z):
            span((0,.55,1.23*r),(0,h*.53+.42,.48*r),.14,.14,brass,M)
    post(x,y+h,z,1.69,.11,brass,M);post(x,y+h+.71,z,.45,.38,gold,G)
def gable(x,y,z,w,d,h,c=slate,k='f'):
    with yaw(0,x,y,z):
        for s in pm:
            span((0,h,0),(s*w/2,0,0),d,.61,c,'slate',k+'b')
            for v in pm:
                span((0,h,v*d/2),(s*w/2,0,v*d/2),.55,.82,walnut,W,'b')
                span((0,h+.17,v*(d/2+.29)),(s*w/2,.17,v*(d/2+.29)),.124,.19,honey,M)
            box(s*w/2,0,0,.52,.56,d+.52,walnut,W,'b')
        box(0,h+.22,0,.47,.57,d+.75,brass,M,'b')
def timber(x,y,z,w,h,d,a=0,c=lime,roof=slate):
    with yaw(a,x,y,z):
        box(0,h/2,-d/2,w,h,d,c,A,'fcb')
        cut((0,h,-d/2),[(-w/2,0),(w/2,0),(0,w*.46)],d,c,A,'f')
        gable(0,h,-d/2,w+1.72,d+2,w*.52,roof)
        for s in pm:
            box(s*w*.46,h/2,0,.39,h,.4,walnut,W,'b')
            span((s*w*.44,h,.21),(0,h+w*.4,.21),.34,.37,walnut)
            for i in range(2):
                span((s*w*.46,h-.21-i*h*.49,.21),(s*w*.25,h*.62-i*h*.49,.21),.22,.27,walnut)
            window(s*w*.23,h*.74,.25,1.48,2.39,walnut)
            with yaw(90*s,s*w/2,0,-d/2):
                for u in (-1,0,1):
                    box(u*d*.4,h/2,0,.39,h,.36,walnut)
                    window(u*d*.35,h*.72,.28,1.48,2.39,walnut)
        for v in (.18,h*.48,h):box(0,v,-d/2,w+.56,.41,d+.42,walnut,W,'b')
        box(0,h+.42,0,.43,w*.76,.54,walnut,W)
        box(0,1.67,.23,2.66,3.34,.2,oak,W,'b')
        for v in (.65,2.76):box(0,v,.36,2.8,.15,.08,iron,M)
        lamp(-1.88,2.83,.43)
def tower_fair(x,z,h,r,roof=True):
    with yaw(0,x,0,z):
        spin(0,0,0,[(r+.89,-.13),(r+.69,2.4),(r,3.4),(r,h-2),(r+.77,h-.95),(r+.78,h)],lime,PALE,24)
        with b.far():post(0,0,0,h,r+.26,lime,PALE,n=10)
        for y in (2.1,h-2.21,h-.46):post(0,y,0,.45,r+(.89 if y!=h-2.21 else .23),stone,S,n=24)
        for i in range(12):
            with yaw(i*30):
                col(0,h/2,r-.42,r*.58,h,1.19)
                box(0,h+.87,r+.13,1.73,1.74,1.23,lime,PALE,'fb')
                box(0,h+1.73,r+.13,1.88,.25,1.32,stone,S)
                box(0,h-1.54,r+.24,.75,1.92,.74,stone,S,'b')
                if i%2==0:
                    box(0,h-5,r,.42,2.53,.16,walnut,W)
                    box(0,h-4.73,r+.01,1.05,.34,.2,dark,M)
        if roof:
            post(0,h,0,3.88,r*.77,walnut,W,n=12,k='f')
            for i in range(8):
                with yaw(i*45):window(0,h+2.52,r*.75,1.29,1.87,walnut)
            spire(0,h+3.55,0,r*.84,r*1.76)
        else:
            post(0,h,0,7,.14,oak,W,k='f')
            cut((0,h+6,0),[(0,.68),(6,.13),(4,-.91),(0,-1.27)],.11,wine,F,'f')
        pennant(0,h-3,r+.36,2.23,7.83)
        for a in (-63,49):
            with yaw(a):vine(-1.51,h+1,r+.37,2.72)
def wallwalk(x,z,L,h=7,a=0):
    with yaw(a,x,0,z):
        box(0,h/2,0,L,h,5,lime,PALE,'fcb')
        for s in pm:
            box(0,h-.39,2.44*s,L,.69,.64,stone,S,'b')
            box(0,h*.36,2.5*s,L,.33,.43,stone,S)
        box(0,h+.51,2.12,L,1.02,.78,lime,PALE,'cb')
        for i,u in enumerate(np.arange(-L/2+.9,L/2,3.1)):
            box(u,h+1.53,2.16,1.58,1.29,.93,lime,PALE)
            box(u,h+2.17,2.16,1.78,.21,1.11,stone,S)
            if i%2==0:
                box(u,h*.47,2.76,1.22,h*.94,1.21,stone,PALE,'b')
                box(u,1.08,2.87,1.67,2.16,1.44,ash,S,'b')
            if i%4==1:vine(u-1,h+1.63,2.76,2.79)
def gatefair():
    wallwalk(-36,38,26)
    wallwalk(23,38,54)
    wallwalk(-47,-3,77,7,-90)
    wallwalk(48,-4,79,7,90)
    wallwalk(0,-46,99,7,180)
    for x in (-23,-4):tower_fair(x,38,15 if x==-4 else 17,6,x==-23)
    with yaw(0,-13.5,0,38):
        box(0,10.52,0,15,4.96,5.61,lime,PALE,'fcb')
        for s in pm:
            for t in pm:
                box(4.81*s,4.09,t*2.72,1.41,8.18,1.16,stone,S,'b')
            box(0,12.91,s*2.77,14,.78,.89,stone,S,'b')
            arc(0,5.14,2.78*s,4.26,.96,1.11,stone,S,0,180,14)
            for i in range(9):
                with at((0,5.11,s*2.78),(0,0,i*20-80)):
                    box(0,4.31,0,.21,1.13,1.32,cream,S)
            lamp(3.76*s,4.73,3.38)
        for x in range(-4,5):box(x,8.22,0,.23,2,.32,iron,M)
        pennant(0,12.83,3.51,2.83,4)

        with yaw(90):gable(0,13,0,7,15,3.64)
        mark('entry',0,0,15)
    stair((26,0,19.5),180,4,7,16,stone)
    rail(11.4,7,35.68,23)
    rail(35.55,7,35.68,12.1)
    stair((43.36,3,-5),180,3.64,4,11,stone,S,True)
    floor(41.5,45.44,6,35.5,0,7,lime,PALE)
    rail(41.7,7,20.68,28.48,90)


def fair_vane():
    with at((0,1.72,0),k=.84):rooster(gold,'f')
    post(0,0,0,.77,.16,brass,M)
    for s in pm:
        cut((s*3.62,.47,0),[(-.29,0),(0,.84),(.29,0),(0,-.81)],.14,wine,F)
def paper():
    # 200 triangles, including folded ends
    spin(0,0,0,[(.054,-.2),(.12,-.154),(.172,-.052),(.157,.039),(.177,.086),(.114,.164),(.047,.2)],cream,F,10,e=.9)
    post(0,-.195,0,.025,.087,red,F,n=5)
    post(0,.16,0,.028,.11,brass,F,n=5)
    post(0,-.021,0,.023,.173,red,F,n=5)
def sack(opened=False):
    def cord(line,r,c,m):
        for a,q in zip(line,line[1:]):
            b.cyl(a,q,r,None,m,c,4,False,cap=False)
    # Cord grid with both outer edges fixed to the high trusses
    def Q(i,j):
        u=i/7;v=j/6
        if opened:return (copysign(6+abs(u)*2.41,i),-8+abs(u)*8+.41*v*v,j*1.19)
        return (u*8.4,3.69*(u*u-1)+.83*v*v,j*1.19)
    for i in range(-7,8):
        if opened and i==0:continue
        cord([Q(i,j) for j in range(-6,7)],.044,oak,W)
    for j in range(-6,7):
        for s in pm:cord([Q(s*i,j) for i in range(1 if opened else 0,8)],.052,oak,W)
    for s in pm:
        span(Q(s*7,-6),Q(s*7,6),.21,.21,oak,W,'f')
        for j in (-6,-2,2,6):
            span(Q(s*7,j),(s*8.4,4,j*1.19),.1,.1,walnut,W)
    if opened:return
    for i in range(-7,7):
        for j in range(-6,6):
            x,y,z=Q(i+.5,j+.5)
            c=rng.choice([lit,cream,cream,'ff6635','ffbf6c','f94723'])
            with at((x,y+.62,z),(rng.randrange(-21,22),0,rng.randrange(-23,24))):
                spin(0,0,0,[(.19,-.59),(.53,-.28),(.56,.25),(.27,.54)],c,F,6,e=.9)
                post(0,-.63,0,.13,.217,red,F,n=4)
    with b.far():b.box((0,-1,0),(15,2.39,13),F,lit,emit=.5)
def net():sack()
def net_open():sack(True)
def rose(x,y,z,r):
    with yaw(0,x,y,z):
        rod((0,0,-.21),(0,0,.16),r,lit,P,n=32,e=.86)
        arc(0,0,.27,r,.39,.64,walnut,n=28)
        arc(0,0,.62,r*.91,.18,.1,gold,n=28)
        for j in range(10):
            with at((0,0,.32),(0,0,36*j)):
                arc(0,r*.61,0,r*.265,.15,.18,walnut,n=9)
                box(0,r*.48,.1,.096,r*.84,.11,walnut)
        rod((0,0,.33),(0,0,.64),r*.32,wine,F,n=10)
        with at((0,0,.68),(0,0,45)):box(0,0,0,r*.32,r*.32,.13,gold,M)
def hall():
    with yaw(0,10,3,-13):
        room(31,30,15,lime,A,6,False)
        for z in (0,-29.72):
            cut((0,15,z),[(-15.5,0),(15.5,0),(0,15.64)],.63,lime,A,'f')
            for s in pm:
                with yaw(90-s*90,0,0,z):
                    for x in (-12,-8,-4,0,4,8,12):
                        h=15.42-abs(x)
                        box(x,15+h/2,.41,.43,h,.51,walnut,W,'b')
                    for v in (15,19.5,24.1):box(0,v,.4,(30-v)*2+.34,.51,.67,walnut,W,'b')
        gable(0,14.34,-15,34,33,17.13)
        for s in pm:
            # Timber planes, buttresses, light under the verge
            with yaw(90*s,15.44*s,0,-15):
                for x in (-12,-6,0,6,12):
                    for a,v in [(0,0),(180,-.52)]:
                        with yaw(a,x,0,v):
                            window(0,8.86,.12,2.72,7,walnut)
                            box(0,8.98,.47,.12,6.91,.17,brass,M)
                    box(x+2.88,7.5,.12,.59,15,1.38,walnut,W,'b')
                    span((x+2.88,0,2.31),(x+2.88,8,.48),.79,.74,stone,S,'c')
                for h in (1,4.68,13.56):box(0,h,.14,31,.49,1.36,walnut,W)
            for x in (3.46,7.82,12.26,15.22):box(x*s,7.49,.49,.59,15.13,.72,walnut,W,'b')
            for h in (1,5,13.86):box(s*9.34,h,.51,12.58,.52,.82,walnut,W,'b')
            for x in (5.71,10):
                window(s*x,9.32,.46,2.57,5.64,walnut)
                span((s*(x-1.79),.33,.55),(s*(x+1.89),4.93,.55),.51,.46,walnut)
            pennant(s*13.71,14.1,1,2.37,9)
            box(3.31*s,3.02,1.71,.63,6.17,3.21,walnut,W,'cb')
            box(3.31*s,.73,2.91,1.22,1.46,1.46,stone,PALE,'b')
            lamp(3.33*s,3.88,3.71,False,1.31)
            pennant(s*5.42,13.89,1.19,2.62,7.93,pine)
            for v in (-5,-15,-25):
                with yaw(90*s,12*s,0,v):
                    box(0,17,-2,4.01,5,5.01,walnut,W,'f')
                    cut((0,19.5,-2),[(-2,0),(2,0),(0,2.55)],5,lime,A)
                    gable(0,19.38,-2,4.8,6.8,3)
                    window(0,17.74,.6,2.49,2.9,walnut)
        rose(0,19.61,.91,4.48)
        rose(0,10.54,-29.11,3.39)
        with yaw(180,0,0,-.34):
            rose(0,12.11,.24,3.13)
            for s in pm:
                pennant(6.51*s,14,.42,2.56,8.53)
                box(s*3.3,3.17,.22,.43,6.34,.39,walnut,W)
                box(s*10,7,.22,.46,14,.46,walnut,W)
            box(0,6.62,.27,29,.52,.53,walnut,W)
        for s in pm:
            pennant(s*8.17,13,-29,2.36,6.1)
            for x in (4,9,13):
                box(x*s,1.51,-29.1,3.47,3.02,.28,walnut,W)
                window(x*s,1.89,-28.91,2.21,1.72,oak)
        for x in (-12,-6,6,12):box(x,3.44,.38,.35,6.83,.37,walnut,W)
        gable(0,5.11,1.85,10.33,4.49,3.71)
        cut((0,5.11,4.01),[(-5,0),(5,0),(0,3.54)],.26,walnut,W)
        rose(0,6.34,4.22,1.08)
        # open roof trusses
        for z in (-2,-8,-15,-22,-28):
            box(0,17.61,z,28,.63,.79,walnut,W,'b')
            box(0,24,z,.57,13,.63,walnut,W)
            for s in pm:
                box(14.64*s,7.5,z,.7,15,.86,walnut,W,'cb')
                span((14.63*s,12,z),(7*s,17.51,z),.48,.52,walnut,W)
                span((14.7*s,15,z),(0,30,z),.69,.78,walnut,W)
                span((8*s,17.72,z),(0,24,z),.47,.47,oak,W)
        box(0,.018,-15,30,.036,29,lime,'marble')
        for i in range(14):
            for j in range(14):
                if (i+j)%2:box(i*2-13,.045,-2-j*2,1.98,.03,1.98,slate,'marble')
        # Raised musicians' gallery with its own stair
        box(0,5,-25.63,30,.54,8,oak,W,'fcb')
        rail(1.81,5.27,-21.76,25.86)
        stair((-12.65,0,-9.63),0,3.7,5.27,12,oak,W)
        for x in (-9,0,9):
            box(x,2.42,-22,.57,4.85,.56,walnut,W,'cb')
            for s in pm:span((x,3,-22),(x+s*2.17,4.87,-22),.33,.38,walnut,W)
        for x in (-9,-4,6,11):
            table(x,5.27,-26);lamp(x,8.1,-26)
            post(x,8.48,-26,9.26,.045)
        for s in pm:
            for j in range(3):
                z=-5-j*5.66
                table(s*7,0,z,1.84,4.61)
                for t in pm:
                    box(s*7+t*1.51,.51,z,.54,.2,4.06,oak,W,'cb')
                    for u in pm:box(s*7+t*1.51,.26,z+u*1.63,.34,.52,.32,walnut,W)
                for u in pm:
                    spin(s*7,1.02,z+u*1.54,[(.34,0),(.43,.13),(.41,.16)],cream,'tile',7)
                    drink(s*7+.32,1.02,z+u*1.16)
                lamp(s*7,4.91,z,j==1,1.38)
                post(s*7,5.43,z,5.14,.046)
        place('net',0,13.61,-15)
        place('net_open',0,13.61,-15)
        parts.append(('qa_fair_paper',(0,0,0)))
        with yaw(0,2,0,-14):
            box(0,.54,0,1.11,1.08,1,walnut,W,'cb')
            for h in (.11,.93):box(0,h,0,1.14,.19,1.09,gold,M)
            rod((0,1,0),(-.68,1.89,0),.116,iron,M)
            rod((-.68,1.89,-.33),(-.68,1.89,.33),.168,red,M)
            mark('act',0,0,1.5)
            lamp(0,3,0,True)
            wire([(.44,.53,0),(.7,.09,0),(10,.09,0),(10,13,0),(6.4,13.7,0)],.062,brass)
            post(0,3.4,0,6.51,.04)
        with yaw(0,0,0,-8):
            post(0,31,0,6.25,1.94,walnut,W,n=10,k='f')
            spire(0,36.3,0,2.52,6.11,pine)
            place('vane',0,43.98,0)


def fountain():
    with yaw(18,-11,0,9):
        post(0,0,0,.31,7.1,stone,S,n=24,k='f')
        post(0,.3,0,.23,6.66,ash,S,n=24)
        for a in range(0,360,15):
            with yaw(a):
                box(0,.72,6.38,1.74,.93,.67,lime,S,'cb')
                box(0,1.19,6.38,1.77,.24,.88,stone,S,'b')
                if a%90==0:
                    box(0,1.23,6.42,1.39,.83,1.26,lime,S,'b')
                    rod((0,1.31,7),(0,1.31,7.33),.29,brass,M)
        spin(0,.49,0,[(3.2,0),(3.2,.46),(2.52,.73),(2.42,1.45),(2.87,1.67),(2.88,1.98)],stone,PALE,12,'f')
        col(0,2,0,5.1,4,5.1)
        # The keeper at rest, visor tipped towards his two hands on the pommel
        with at((0,2.42,0),k=1.23):
            granite='b5aea1';hi='e2d7bf'
            def limb(p,q,r,t,c=granite):
                rod(p,q,r,c,S,t,10,'f')
                rod(V(p)*.26+V(q)*.74,V(p)*.17+V(q)*.83,.26*r+.74*t+.079,hi,S,n=10)
            limb((-.6,.6,-1.79),(-.72,.54,.96),.38,.54)
            limb((-.72,.56,.95),(-.61,2.29,-.26),.64,.68)
            limb((.69,2.17,-.45),(.86,2.08,1.61),.63,.58)
            limb((.86,2.08,1.61),(.92,.4,1.52),.56,.38)
            box(.93,.31,1.84,.94,.58,1.45,granite,S,'b',t=.81)
            for x,y in ((-.71,.71),(.86,2.06)):
                with at((x,y,1.3 if x<0 else 1.86),(0,0,45)):
                    box(0,0,0,.91,.91,.41,hi,S,'b')
            b.loft([((0,y,z),w,d) for y,z,w,d in [(1.8,-.27,1.36,.97),(2.56,-.32,.93,.73),(3.19,-.21,.9,.74),(4.21,0,1.47,1.01),(4.68,.22,1.34,.84),(5,.34,.57,.64)]],S,granite,12,False)
            with b.far():post(0,1.91,0,3,1.28,stone,S,n=8)
            for j in range(3):rim(0,2.33+j*.26,-.3,1.15-.063*j,.14,.16,ash,S,10)
            for s in pm:
                limb((1.34*s,4.5,.22),(1.54*s,3.27,1.11),.53,.39)
                limb((1.54*s,3.27,1.11),(.17*s,3.59+s*.17,2.06),.44,.29)
                spin(1.37*s,4.12,.23,[(.85,0),(.9,.22),(.71,.74),(.32,1.02)],hi,S,10,'f')
                box(s*.24,3.53+s*.21,2.08,.74,.52,.69,granite,S,'b')
                for j in range(4):box(s*(.11+.12*j),3.54+s*.21,2.42,.096,.32,.17,hi,S)
                span((s*1.31,4.42,-.51),(s*1.74,.19,-2),.93,.61,ash,S,'f')
            with at((0,5.56,.53),(23,0,0)):
                spin(0,0,0,[(.7,-.81),(.84,-.19),(.83,.42),(.61,.8),(.16,.99)],granite,S,12,'f')
                box(0,.04,.793,1.36,.25,.16,dark,S)
                box(0,.32,.81,1.58,.26,.31,hi,S,'b')
                box(0,-.24,.91,.22,1.12,.22,hi,S,'b')
                for i in range(-3,4):box(i*.16,-.39,.79,.064,.34,.11,ash,S)
                with yaw(90):cut((0,0,0),[(-.73,.47),(-.24,1.4),(.86,1.66),(1.8,.79),(.2,.64)],.29,ash,S,'f')
            cut((0,0,2.17),[(0,0),(-.28,1.67),(-.28,2.9),(.28,2.9),(.28,1.67)],.18,hi,S)
            box(0,2.87,2.17,2.18,.23,.39,brass,M,'b')
            post(0,2.93,2.17,1.31,.14,ash,S)
            spin(0,4.04,2.17,[(.11,0),(.29,.24),(.08,.56)],brass,M,8)
        for j in range(27):
            a=rng.randrange(360);b.rock(pt(a,rng.uniform(3.2,5.61),.54),(.27,.19,.22),S,shade(ash),1)
def money():
    with yaw(0,-26,3,-13):
        room(21,16,8,stone,PALE,4)
        gable(0,8,-8,23,18,6,pine)
        cut((0,8,-8),[(-10.5,0),(10.5,0),(0,5.59)],16,lime,PALE,'f')
        rose(0,10.33,.24,1.78)
        for s in pm:
            for u in (2.5,6.4,10):
                box(s*u,4.11,.53,.74,8.22,1.32,lime,S,'cb')
                for h in (.66,7.32):box(s*u,h,.51,1.22,1.28,1.62,stone,S,'b')
            for x in (4.48,8.27):
                window(x*s,4.52,.28,2.56,4.51,walnut)
                for j in range(-3,4):box(s*x+j*.31,4.49,.64,.087,4.69,.11,brass,M)
                for j in range(4):box(s*x,2.74+j*1.12,.67,2.51,.094,.11,gold,M)
            pennant(s*6.4,7.72,1.29,1.39,4.88,pine)
        box(0,7.92,.21,21.91,.68,2.69,lime,S,'b')
        sign(0,4.84,.55,4.11,1.56)
        mark('read',0,0,2.74)
        counter(0,0,-10.3)
        for x in (-6,0,6):
            for j in range(10):
                u=x+(j-4.5)*.57
                box(u,4.24,-10.41,.117,4.37,.11,brass,M)
            for h in (2.05,4.78,6.41):box(x,h,-10.41,5.91,.16,.16,gold,M)
            if x:box(x,1,-10.4,5.9,2,1,oak,W,'cb')
        for x in (-3,3):
            rail(x,0,-5.41,6.43,90,brass,M)
            lamp(x,3.84,-6,True)
            post(x,4.3,-6,3.7,.056)
        for i in range(4):
            for j in range(10):
                box(j*1.67-7.5,1+i*1.28,-15,1.58,1.21,.83,walnut,W)
                box(j*1.67-7.5,1+i*1.28,-14.54,.37,.21,.14,gold,M)
        for s in pm:
            table(s*6.4,0,-5)
            seat(s*6.4,0,-6.31,180)
        box(0,.027,-5,5.4,.046,9.7,pine,F)
        for x in (-2.32,2.32):box(x,.057,-5,.13,.027,9.54,gold,F)
        for x in (-6,6):
            pennant(x,7.26,-9.88,1.52,3.44)
            with yaw(-90 if x>0 else 90,x*1.67,0,-7):
                for j in (-3.4,2.4):window(j,4.4,.11,3.22,4.16,walnut)
        for x in (-3,3):
            box(x,3.72,-10,.4,7.51,.41,walnut,W)
            for v in range(5):
                post(x,1.12,-2.46-v*1.47,.29,.14,gold,G)
        for i in range(9):post(rng.uniform(-1.5,.81),1.16,-10.1,rng.uniform(.04,.24),.08,gold,G,n=7)
def stalls():
    for x,z,a,c in [(-33,13,90,pine),(28,5,-90,wine)]:
        with yaw(a,x,0,z):
            for i in range(7):
                span((i*1.38-4.15,5,-1),(i*1.38-4.15,3.73,4.5),1.39,.17,c if i%2 else cream,F)
                box(i*1.38-4.15,3.53,4.49,1.39,.54,.14,c if i%2 else cream,F)
            for s in pm:
                for v in (-.74,4.21):box(s*4.3,2.32,v,.19,4.62,.19,oak,W,'c')
            if c==pine:
                counter(0,0,2.31)
                for j in range(5):
                    with yaw(0,j-2,1.62,2.29):
                        box(0,0,0,.84,.89,.27,ash,S,'b')
                        wire([(-.3,.11,.18),(0,.34,.18),(.21,.04,.18),(-.2,-.11,.18),(.04,-.29,.18)],.041,'42ddcd',P,1)
                crate(-3,0,0);crate(-3,1.1,0)
            else:
                table(0,0,2,4,1.21)
                for j in range(5):
                    with at((j*.64-1.33,1,2),(0,0,-10)):
                        cut((0,0,0),[(-.116,.41),(.116,.41),(.116,1.7),(0,2.07),(-.116,1.7)],.09,steel,M)
                        box(0,.47,0,.61,.1,.18,brass,M)
                        post(0,0,0,.45,.071,walnut,W)
                for j in range(3):
                    rod((j*2-2,1,-.3),(j*2-2,1,.19),.86,red,M,n=14)
                    arc(j*2-2,1,.21,.76,.14,.14,steel,M,n=14)
            lamp(3.61,2.78,4.3,True)
def yard():
    with yaw(0,32,0,15):
        box(0,.025,0,15,.058,7.61,'c99d61','dirt')
        for x in (-5,0,5):
            post(x,0,0,2.65,.15,walnut,W);col(x,1.22,0,.87,2.54,.87)
            box(x,1.76,0,2.6,.24,.23,oak,W)
            spin(x,.88,0,[(.31,0),(.54,.28),(.61,.95),(.29,1.29)],'dea552','thatch',10)
            spin(x,2.06,0,[(.31,0),(.42,.28),(.38,.61),(.19,.77)],cream,'thatch',8)
            for y in (1.3,1.86,2.29):post(x,y,0,.094,.59 if y<2 else .45,walnut,W)
            for j in range(8):
                with b.detail():
                    u=x+rng.uniform(-.37,.37)
                    span((u,2.64,0),(u+rng.uniform(-.21,.21),rng.uniform(2.8,3.13),0),.055,.044,cream,F)
            for j in range(3):
                v=rng.uniform(1.3,1.87)
                rod((x,v,.37),(x+.41,v+.39,1.13),.03,oak,W,n=5)
                box(x+.41,v+.39,1.12,.12,.12,.17,red,F)
        rail(0,0,-3,15)
    # stocks
    with yaw(22,15,0,21):
        for s in pm:
            box(1.78*s,1.12,0,.3,2.24,.36,walnut,W,'cb')
            box(1.78*s,.11,0,.61,.22,1.61,walnut,W)
        for h in (.91,1.59):box(0,h,0,3.54,.41,.27,oak,W,'b')
        for x in (-1.34,-.54,.54,1.34):box(x,1.26,0,.48,.36,.29,oak,W)
        col(0,.97,0,3.64,1.94,.35)
        for j in range(6):arc(1.89,1.61-j*.19,.19,.14,.048,.053,iron,n=6)


def fair():
    floor(-51,52,-49,49,-30,0,'b09b7f','cobble')
    floor(-43,45.5,-43.5,-5,0,3,'c5ad92',PALE,stone)
    gatefair()
    stair((10,0,2.5),0,8,3,7.5,stone)
    stair((-26,0,3),0,5,3,8,stone)
    stair((-2,0,5),0,4,3,10,stone,S,True)
    for x,w in [(-36,12),(-13.5,17),(3,4),(28,25)]:rail(x,3,-5.19,w,0,walnut,W)
    for x,z,w,d,h,c in [(-42,14,14,9,10,wine),(-43,27,10,11,6,slate)]:
        timber(x+d,0,z,w,h,d,90,lime,c)
    timber(30,0,4,13,7.86,10,-90,lime,wine)
    timber(29,0,28,9,9,12,-90,lime,slate)
    timber(34,3,-15,13,11,12,0,cream,wine)
    timber(35,3,-31,12,8,11,0,lime,pine)
    tower_fair(-10,-34,26,5.79)
    hall();money();fountain();stalls();yard()
    for x,y,z in [(-10,0,31),(-18,0,31),(3,0,33),(-29,0,9),(28,0,12),(-15,3,-8),(26,3,-9)]:
        box(x,y+2.47,z,.24,5,.23,walnut,W,'cb')
        box(x,y+4.7,z,1.79,.18,.17,oak)
        lamp(x+.71,y+4,z)
    for x,z in [(1,14),(3,9)]:
        seat(x,0,z,90)
    for x,z in [(-29,25),(18,32),(-37,4),(22,8),(-39,-9)]:
        y=3 if z<0 else 0
        post(x,y,z,8,.73,walnut,'bark',.41,n=8,k='f')
        col(x,y+3,z,1.23,6,1.17)
        for a in range(0,360,60):
            with yaw(a,x,y,z):
                h=rng.uniform(6.5,10.2)
                rod((0,3,0),(0,h,2.32),.31,walnut,'bark',.17)
                b.rock((0,h,2.29),(3.4,3.24,3.17),P,shade(rng.choice([leaf,'829546','53753f'])),2)
        with b.far():post(x,y+5,z,6,5,leaf,P,2,7)
    for x,z,l in [(-30,19,7),(9,36,5),(34,35,6)]:
        for j in range(l):
            box(x+j,.27,z,.96,.52,.91,shade(stone),PALE)
            for i in range(3):
                b.rock((x+j+rng.uniform(-.33,.33),.64,z+rng.uniform(-.31,.31)),(.44,.57,.36),P,shade(leaf),1)
    with yaw(-90,41.46,0,15):
        for i in (-1,0,1):
            box(i*3.1,3.51,0,.28,6.96,.35,walnut,W)
            pennant(i*3.1,6.62,.33,2.06,4.1,wine if i else pine)
            box(i*3.1,.58,.27,1.12,1.16,.82,stone,S)
        box(0,6.87,0,10,.41,.46,walnut,W)
    for x in (5.5,14.5):
        for i in range(4):box(x,.025,5+2.92*i,.54,.052,2.84,stone,S)
    for j in range(13):
        for s in pm:
            a=s*j*13.8
            with yaw(a,-11,0,9):
                box(0,.024,7.7,1.74,.052,.81,shade(cream),S)
    for i in range(53):
        x=rng.uniform(-22,24);z=rng.uniform(3,33)
        with yaw(rng.randrange(11),x,0,z):
            box(0,.021,0,1.34,.049,.77,shade('c6b195'),S)
    table(-28,0,21);crate(-26,0,21)
    mark('secret',-37,3,-32)
    crate(-37,3,-34);crate(-38.21,3,-34);lamp(-37,4.68,-34)
    mark('view',1,0,22)
    stands((-18,0,20,3),(7,0,9,3),(-27,3,-9,2),(18,3,-9,2))
    walk.extend([(-13.5,0,53),(-13.5,0,23),(1,0,22),(10,0,16),(10,0,2.5),(10,3,-5),(10,3,-13),(10,3,-23),(12,3,-25.5)])
    shot('entry',(-13.5,1.73,42),(-12,5,8),19)
    shot('view',(1,1.76,22),(8,14,-14),16)
    shot('hall',(10,4.72,2),(10,14,-16),16)
    shot('knight',(-2,2.22,20),(-11,5.16,9),23)
    shot('release',(10,4.71,-14.6),(10,9.42,-29),16)
    shot('room1',(10,4.71,-14.6),(10,9.42,-29),16)
    shot('room2',(-26,4.7,-14),(-26,5.35,-22),14)
    shot('gallery',(9,9.98,-35.2),(11,9,-20),17)
    shot('wall',(9,8.7,36),(-4,7,5),17)
    shot('yard',(22,2.4,22),(31,1.7,14),19)
    shot('gate',(-13.51,1.72,61),(-13,10,38),17)
build()







"""Three places. Blender -b --factory-startup --python-exit-code 1 -P quarters3.py
Optional after -- : exchange forge house --draft --render --allviews --onlypics --report
Use --onlypics --report after a full render to regenerate the inspection report without rebuilding.
Shared kit helpers and GLB checks carried forward from QUARTERS2.
"""
import sys,os,math,random,runpy,json,struct
from math import sin,cos,pi,tau,atan2,degrees as deg,radians as rad,hypot,ceil
H=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,H)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='--draft' in args
if draft:os.environ['BLUNT']='1'
else:os.environ.pop('BLUNT',None)
import bpy,mathutils
from kit import B,GAME,np,hexc
from PIL import Image
A=np.array
out=os.path.join(H,'..','pictures')
S='ashlar';L='flags';R='crag';P='plaster';W='boards';M='brushed';G='gold';F='fabric';N='snow';T='slates';V='marble'
iv='ebe1c6';cl='bfb69e';dk='45455c';cu='4fa79a';jade='34958e';vio='504778';lit='ffbf69';ice='96ebff'
br='d2954d';au='f5c578';fe='393640';wood='995638';red='872d26';ox='551f23';och='ea963d';sn='e6f5ff'
sil='eff1fb';bl='384482';sky='9eb3d5';sea='17747c';wine='923959';purple='c28aff';rock='68758c'
pm=(-1,1)
def at(*a,**kw):return b.at(*a,**kw)
def yaw(d,p=(0,0,0)):return at(p,(0,d,0))
def pt(d,r,y=0):return (r*sin(rad(d)),y,r*cos(rad(d)))
def vary(c,a=.81,h=1.06):return hexc(c)*rng.uniform(a,h)
def mark(k,p):
    if not far:b.mark(k,p)
def col(p,s):
    if not far:b.colbox(p,s)
def box(p,s,c=cl,l=S,C=False,t=1,e=0,glass=False):
    if isinstance(c,str) and c==hot:e*=.45 # the bloom does the rest
    b.box(p,s,l,c,taper=t,emit=e,kind='g' if glass else 's')
    if C:col(p,s)
def slab(x,y,z,w,h,d,*a,**k):box((x,y+h/2,z),(w,h,d),*a,**k)
def beam(a,q,w,d,c=cl,l=S,C=False,e=0):
    a=A(a);q=A(q);v=q-a
    with at((a+q)/2,(-deg(atan2(v[1],hypot(v[0],v[2]))),deg(atan2(v[0],v[2])),0)):
        box((0,0,0),(w,d,np.linalg.norm(v)),c,l,C,e=e)
def rod(a,q,r,c=br,l=M,t=None,n=6,e=0):
    b.cyl(a,q,r,t,l,c,n,False,emit=e)
def face(points,c,l='paint',e=0,kind='s'):
    b.tri([[points[0],points[i],points[i+1]] for i in range(1,len(points)-1)],None,None,l,c,kind,e)
def form(rows,c,l=S,n=12,phase=0,e=0,flute=0,kind='s',jag=0):
    # Horizontal sections, optional off-axis translation and star fluting
    V=[];T0=[]
    for y,w,*s in rows:
        z=s[0] if s else w;x,d=s[1:3] if len(s)>1 else (0,0)
        V.append([(x+w*cos(a)*(1-flute*(i%2)),y+jag*sin(3*a+y),d+z*sin(a)*(1-flute*(i%2))) for i in range(n) for a in [tau*i/n+phase]])
    for v,q in zip(V,V[1:]):
        for i in range(n):T0.extend([[v[i-1],q[i-1],q[i]],[v[i-1],q[i],v[i]]])
    for v in (V[0],V[-1][::-1]):
        T0.extend([[v[0],v[i],v[i+1]] for i in range(1,n-1)])
    b.tri(T0,None,None,l,c,kind,e)
def turn(p,rows,c,l=M,n=12,**k):
    with at(p):form(rows,c,l,n,**k)
def loop(p,r,w,d,c=br,l=M,n=32,e=0,ry=None):
    vs=[];tri=[]
    for i in range(n):
        a=tau*i/n
        vs.append([(p[0]+(r+s*w/2)*cos(a),p[1]+((ry or r)+s*w/2)*sin(a),p[2]+t*d/2) for s,t in [(1,1),(-1,1),(-1,-1),(1,-1)]])
    for i,v in enumerate(vs):
        u=vs[i-1]
        for j in range(4):tri.extend([[u[j-1],v[j-1],v[j]],[u[j-1],v[j],u[j]]])
    b.tri(tri,None,None,l,c,emit=e)
def rim(p,*args,**kw):
    with at(p,(90,0,0)):loop((0,0,0),*args,**kw)
def roundcol(x,y,z,r,h,n=4):
    for i in range(n):
        a=pi*i/(2*n);u,v=r*cos(a),r*cos(pi/2-a-pi/(2*n))
        col((x,y+h/2,z),(2*u,h,2*v))
def arch(x,y,z,r,h,w,d,c,l=S,m=10,fill=0):
    # Quarried voussoirs
    for i in range(m):
        def p(j,t):return (x-(r+t)*cos(pi*j/m),y+(h+t)*sin(pi*j/m))
        a,q=p(i,0),p(i+1,0)
        with at((0,0,z)):
            b.extr([a,q,*([(q[0],fill),(a[0],fill)] if fill else [p(i+1,w),p(i,w)])],d,l,vary(c,.88,1))
def window(x,y,z,w,h,c=lit,edge=br):
    # Tall leaded lights with a pointed crown
    with at((x,y,z)):
        def pane(r,H,d,t,e):
            face([(-r,0,d),(r,0,d),(r,H-r,d),(r*.67,H-r*.48,d),(0,H,d),(-r*.67,H-r*.48,d),(-r,H-r,d)],t,'paint',e)
        pane(w*.65,h+.35,.025,dk,0)
        pane(w*.51,h+.15,.052,c,.80)
        if far:return
        slab(0,0,0,w*1.55,.18,.54,edge,M)
        slab(0,0,.08,.095,h,.1,dk,M)
        for f in (.29,.72):box((0,h*f,.09),(w,.09,.1),dk,M)
def lamp(x,y,z,s=1,warm=False):
    with at((x,y,z),k=s):
        form([(-.62,.18),(-.45,.37),(.4,.32),(.58,.18)],lit,'paint',8,e=1.15)
        for j in pm:
            turn((0,.47*j,0),[(-.11,.44),(.12,.31)],fe,M,8)
            slab(j*.33,-.46,0,.06,.92,.07,br,M)
        if warm:mark('warm',(0,0,0))
def sag(p,q,d,r=.05,c=wood,l=W,n=6):
    v=A(p)
    for i in range(1,n+1):
        a=i/n;u=A(p)*(1-a)+A(q)*a-[0,4*a*(1-a)*d,0]
        rod(v,u,r,c,l,n=5);v=u
def gate(x,y,z,a,r,h,c):
    with yaw(a,(x,y,z)):
        for s in pm:
            slab(s*(r+.86),0,0,1.72,h,2,c,S,True)
            if not far:
                for j in (0,h*.66,h-.35):slab(s*(r+.86),j,0,2.1,.48,2.33,br,M)
                lamp(s*(r+.86),3.5,1.42)
        slab(0,h-.2,0,2*r+4,.91,2.55,c,L,True)
        if far:return
        arch(0,h-2.7,0,r,2.6,.61,1.9,c)
        arch(0,h-2.7,1,r,2.6,.19,.18,br,M)
        slab(0,h-.7,1.22,.82,1.74,.62,br,M,t=.53)
def bench(x,y,z,a,c=wood,seats=True):
    with yaw(a,(x,y,z)):
        slab(0,.39,0,3.6,.14,.64,c,W,True)
        for s in pm:
            slab(1.39*s,0,0,.22,.43,.6,dk,M)
            if seats:mark('sit',(.9*s,0,.72))
        slab(0,.55,-.29,3.5,.5,.12,c,W,True)
def books(x,y,z,n=7):
    with b.detail():
        for i in range(n):
            h=rng.uniform(.35,.6)
            slab(x+.155*i,y,z,.144,h,.42,rng.choice([red,cu,vio,wood,dk,och]),'leather')
            slab(x+.155*i,y+.13,z+.21,.13,.043,.014,au,G)
def cup(x,y,z):
    with b.detail():
        turn((x,y,z),[(0,.09),(.24,.136)],iv,V,8)
        rod((x,y+.24,z),(x,y+.246,z),.11,ox,W,n=8)
        loop((x+.13,y+.14,z),.072,.025,.042,au,G,8)
def desk(x,y,z,a,trade=True):
    with yaw(a,(x,y,z)):
        slab(0,0,0,4.31,.91,1.06,wood,W,True)
        slab(0,.91,0,4.58,.14,1.26,pearl if site=='house' else br,V,True)
        for i in range(3):
            slab((i-1)*1.39,.15,.54,1.23,.56,.036,vi if site=='house' else jade,W)
            with at(((i-1)*1.39,.43,.57),(0,0,45)):box((0,0,0),(.24,.24,.03),au,M)
        if trade:mark('trade',(0,0,-1.42))
        with b.detail():
            for j in range(3):
                with yaw(j*12,(-.8,1.06+j*.054,0)):
                    slab(0,0,0,.75,.05,.81,iv,'paint')
                    for i in range(5):slab(0,.052,-.24+i*.083,.52,.004,.02,wood,'paint')
            cup(.41,1.06,.15);cup(1.03,1.06,-.1)
            rod((-.4,1.08,.4),(-.04,1.96,.48),.023,dk,W)
            if site=='exchange':books(1.22,1.06,-.12,5)
            else:turn((1.73,1.06,0),[(0,.21),(.31,.22),(.44,.084),(.69,.09)],jade,M)
def stacks(x,y,z,a,w=3,h=4):
    with yaw(a,(x,y,z)):
        slab(0,0,-.32,w,h,.16,wood,W)
        col((0,h/2,0),(w,h,.93))
        for s in pm:slab(s*w/2,0,0,.16,h,.84,wood,W)
        for i in range(6):
            slab(0,i*.72,0,w,.094,.81,wood,W)
            if i<5:books(-w*.45,.095+i*.72,.01,rng.randint(7,15))
def ladder(x,y,z,a):
    with yaw(a,(x,y,z)):
        for s in pm:beam((s*.54,0,1.24),(s*.54,5.55,0),.14,.135,wood,W)
        for j in range(14):slab(0,.37*j,1.24-.37*j*.223,1.14,.092,.124,cl,W)
        col((0,2.18,.67),(1.19,4.36,1.4))
def groups(*sets):
    for x,y,z,n in sets:
        for i in range(n):
            a=tau*i/n;mark('stand',(x+1.39*sin(a),y,z+1.39*cos(a)))
def count(k):return sum(len(d['p']) for q in k.values() for d in q)

stone='dfb374';sand='f6daa3';pat='317366';bronze='ac6234';char='282735';nut='683732'
ash='535262';iron='33303a';rust='a33a27';coal='484455';hot='ff4a12';brick='a25540'
ink='232038';slate='343352';pearl='e4dacf';lilac='8b7ca0';vi='64395f';steel='a6a3ae';fog='b7c9ff'
def panel(x,y,z,w,h,c,l=M,e=0):
    u=w/2;face([(x-u,y,z),(x+u,y,z),(x+u,y+h,z),(x-u,y+h,z)],c,l,e)
def trim(x,y,z,w,h,c=br,l=M):
    panel(x,y,z,w,h,c,l)
def ball(p,r,c=au,l=M):
    turn(p,[(-r,.25*r),(-.57*r,.82*r),(0,r),(.58*r,.82*r),(r,.25*r)],c,l,8)
def floor(x,y,z,w,d,c=cl,base=None,l=L):
    slab(x,y-.45,z,w,.45,d,c,l,True)
    if base is not None:slab(x,base,z,w,y-base-.45,d,rock if site=='house' else ash,'cliff' if site=='house' else S,True)
def steps(x,y,z,a,w,h,d,c=cl,edge=br,ramp=False,rail=True):
    with yaw(a,(x,y,z)):
        length=hypot(h,d)
        with at((0,h/2,-d/2),(deg(atan2(h,d)),0,0)):
            col((0,-.24,0),(w,.48,length+.03))
            box((0,-.24,0),(w,.48,length),c,L)
            for s in pm:
                box((s*w/2,-.16,0),(.28,.66,length+.04),edge,M)
                if rail and not far:
                    box((s*w/2,.98,0),(.18,.18,length+.17),edge,M)
                    col((s*w/2,.48,0),(.23,1.13,length))
        if far:return
        if not ramp:
            n=ceil(h/.28)
            for i in range(n):
                yy=h*(i+1)/n;zz=-d*(i+.5)/n
                slab(0,yy-.34,zz,w,.34,d/n+.008,vary(c,.75,1.05),L)
                with b.detail():slab(0,yy-.064,zz+d/n*.45,w-.19,.063,.09,sand if site=='exchange' else steel,M)
        if rail:
            for s in pm:
                for i in range(ceil(d/3)+1):
                    f=i/ceil(d/3)
                    slab(s*w/2,h*f-.21,-d*f,.21,1.54,.21,edge,M)
def fence(x,y,z,w,a=0,c=br):
    if far:return
    with yaw(a,(x,y,z)):
        col((0,.58,0),(w,1.16,.21))
        for k in (.24,1.06):slab(0,k,0,w,.12,.16,c,M)
        n=ceil(w/3)
        for i in range(n+1):slab(w*(i/n-.5),0,0,.19,1.31,.19,c,M)
def wedge(a,r,R,y,h,c,l=S,N=8,solid=True):
    # closed sectors, collision in thin overlapping rectangular strips
    with yaw(a):
        t=math.tan(pi/N)
        b.prism([(-r*t,r),(r*t,r),(R*t,R),(-R*t,R)],y-h,y,l,c)
        if solid:
            n=max(1,ceil((R-r)*t/.52))
            for j in range(n):
                z=r+(R-r)*(j+.5)/n
                col((0,y-h/2,z),(2*z*t+.05,h,(R-r)/n+.02))
def sides(x,y,z,w,h,d,door,c,l=S):
    for s in pm:slab(x+s*(door+w)/4,y,z,(w-door)/2,h,d,c,l,True)
def room(x,y,z,a,w,d,h,c,frame,door=4,l=P,back=0):
    with yaw(a,(x,y,z)):
        for s in pm:
            slab(s*w/2,0,0,.52,h,d,c,l,True)
            if not far:
                for i in (-.47,0,.47):slab(s*(w/2-.29),0,i*d,.36,h,.48,frame,W)
        if back:sides(0,0,-d/2,w,h,.56,back,c,l)
        else:slab(0,0,-d/2,w,h,.56,c,l,True)
        sides(0,0,d/2,w,h,.6,door,c,l)
        slab(0,4.3,d/2,door,h-4.3,.6,c,l,True)
        slab(0,h,0,w+.85,.43,d+.9,frame,W,True)
        if far:return
        for s in pm:
            slab(s*(door/2+.17),0,d/2,.46,4.33,.94,frame,M)
            window(s*(door+w)/4,1,d/2+.31,1.23,3,lit,frame)
            slab(0,.1,s*(d/2-.23),w,.46,.31,frame,W) if s==-1 and not back else None
            slab(s*(w/2-.22),0,0,.34,.63,d,frame,W)
        slab(0,4.25,d/2,door+1.6,.41,1,frame,M)
        slab(0,.01,d/2,door,.07,1,frame,M)
        for dz in (-.29,0,.29):slab(0,h-.34,d*dz,w,.35,.31,frame,W)
def crate(x,y,z,w=1):
    with at((x,y,z),k=w):
        slab(0,0,0,1,1,1,vary(wood),W,True)
        for s in pm:slab(s*.37,0,0,.111,1.02,1.06,fe,M)
        beam((-.4,.1,.51),(.4,.9,.51),.083,.11,br,W)
def wire(p,q,r=.09,c=fe):
    rod(p,q,r,c,M,n=5)
def hanging(x,y,z,h,s=1):
    wire((x,y,z),(x,y-h,z),.06)
    lamp(x,y-h,z,s,True)
def medallion(x,y,z,r,c=br):
    rod((x,y,z-.14),(x,y,z+.14),r,c,M,n=16)
    loop((x,y,z+.17),.82*r,.12*r,.12,au,G,16)
    with at((x,y,z+.2),(0,0,45)):box((0,0,0),(.87*r,.87*r,.16),pat,M)
def cartouche(x,y,z,w,h,c,edge):
    panel(x,y,z,w,h,c,F)
    face([(x-w/2,y,z),(x,y-w*.56,z),(x+w/2,y,z)],c,F)
    for s in pm:panel(x+s*.4*w,y,z+.012,.04*w,h,edge)
    medallion(x,y+h*.62,z,.29*w,edge)
def markers(entry,view,act,read,secret):
    for k,p in zip(('entry','view','act','read','secret'),(entry,view,act,read,secret)):mark(k,p)
routes={};views={};parts={}

jobs={}


# The Long Counter.  The oak truss is a knife-edge balance.
def weigh():
    for s in pm:
        mark('hook',(19*s,-.3,0))
        with at(k=(s,1,1)):
            beam((0,0,0),(19,-.3,0),1.22,1.28,nut,W)
            beam((1,3.6,0),(19,-.3,0),.87,.81,bronze,M)
            if far:continue
            for j in range(5):
                x=2+3.33*j;h=3.74-x*.208
                beam((x,0,0),(x+1.69,h,0),.49,.52,pat,M)
                beam((x+1.69,h,0),(x+3.33,0,0),.49,.52,pat,M)
                slab(x,-1,0,.52,1.89,1.49,br,M)
                for t in pm:rod((x,-.12,0),(x,-.12,t*.85),.19,au,G)
            beam((0,-.6,.61),(19,-.9,.61),.17,.16,br,M)
            medallion(19,-.3,0,1.24)
            loop((19,-.3,0),1.4,.25,1.63,bronze,M)
            beam((18,0,0),(21.7,2.45,0),.53,.64,br,M)
            ball((21.64,2.38,0),.55,pat)
    form([(-2,.61),(0,1.83),(4,1.26),(11,.035)],br,M,8)
    if not far:
        loop((0,4,0),1.85,.36,.58,pat)
        rod((0,0,-3),(0,0,3),1,bronze,M,None,n=16)
        medallion(0,0,3,1.61)
def pan():
    form([(-11.7,.54),(-11,2.25),(-9.6,5.3),(-9.3,5.34),(-9.25,4.87),(-10.61,2.17)],bronze,M,12 if far else 36)
    for i in range(4):
        with yaw(i*90+45):
            wire((0,0,0),(0,-9.47,5.1),.17,br)
            if far:continue
            for j in range(7):
                with at((0,-1.36*j,5.1/7*j),(-28,90*(j%2),0)):
                    loop((0,0,0),.28,.124,.16,au,M,8,ry=.53)
            loop((0,-9.32,5),.55,.21,.35,br,M,10)
    if far:return
    for y,r,c in [(-9.42,5.38,au),(-10,4.54,pat),(-11,2.46,br)]:rim((0,y,0),r,.31,.26,c,M,36)
    for i in range(24):
        with yaw(i*15):beam((0,-11,2.45),(0,-9.6,5.32),.15,.16,br,M)
    form([(-13,.1),(-12,.77),(-11.26,.86)],pat,M,12)
def car():
    slab(0,-2,0,2,1.18,1.44,nut,W)
    wire((0,-1,0),(0,.05,0),.12)
    if far:return
    for s in pm:
        rod((s*.49,0,-.18),(s*.49,0,.18),.32,br,M,n=10)
        slab(s*.76,-2,0,.13,1.32,1.56,br,M)
        beam((s*.82,-1,0),(0,0,0),.12,.13,fe,M)
    for i in range(3):slab(i*.55-.55,-.83,0,.49,.26+.19*i,1,vary(stone),F)
def column():
    form([(.16,4.18),(1.6,4.03),(3,2.65),(7,2.3),(25,1.65),(28,2.9),(30,2.87)],stone,S,12)
    for s in pm:slab(0,29,2*s,3.4,6,1,pat,M,t=.72)
    if far:return
    roundcol(0,.16,0,4.01,2.1)
    for y,r,h,c in [(0.2,4.3,.52,bronze),(1.4,4.2,.34,br),(2.5,3.22,.49,pat),(5,2.78,.82,br),(6.3,2.62,.29,bronze),(24,2.11,.41,br),(27,2.8,1,bronze),(29.4,3.31,.68,au)]:
        form([(y,r),(y+h,r)],c,M,16)
    for i in range(12):
        with yaw(i*30):
            rod((0,4,2.31),(0,25,1.65),.33,sand,S,.21)
            slab(0,2,2.99,.93,2.57,.5,pat,M,t=.46)
            beam((0,23,1.7),(0,29,3.4),.34,.52,br,M)
    loop((0,33.7,2.06),4.65,.36,.61,bronze,M,36)
    for j in range(-7,8):
        with at((0,33.7,2.06),(0,0,10*j)):slab(0,4.37,0,.15,.92 if j%3==0 else .56,.72,au,M)
    with at((0,.16,4.46)):
        form([(0,.55),(.17,.61),(.31,.21),(.91,.17),(.95,.28),(1.22,.72),(1.3,.74)],br,M,16)
        rim((0,1.31,0),.69,.12,.08,au,G)
        col((0,.57,0),(1,1.16,1))
        for j in range(5):turn((.11*j-.26,1.22,0),[(0,.13),(.07*j+.11,.13)],au,G)
    for r in (5.6,6.1,12.8,13.25,19.7):rim((0,.17,0),r,.2,.038,bronze if r!=12.8 else jade,M,48)
    for i in range(32):
        with yaw(i*11.25):slab(0,.17,9.37,.14 if i%4 else .46,.017,6.55,pat,V)
def clerkstall(x,y,i):
    with yaw(180,(x,y,34)):
        # recessed deal window and shelf of swatches
        slab(0,0,-2.75,3.43,4.84,.36,nut,W,True)
        slab(0,0,0,3.24,.99,.72,wood,W,True)
        slab(0,.99,0,3.51,.15,.96,br,M)
        slab(-1.56,1.1,0,.22,3.16,.33,bronze,M)
        slab(0,3.93,0,3.59,.46,.79,[jade,nut,pat][i%3],W)
        for j in range(-5,6):
            y0=2.28 if abs(j)<3 else 1.1
            panel(j*.255,y0,.04,.078,3.96-y0,au,M)
            with yaw(180):panel(j*.255,y0,.01,.078,3.96-y0,br,M)
        slab(0,2.24,0,2.88,.12,.16,br,M)
        panel(0,1.9,-2.556,2.37,1.84,lit if i%4 else och,'paint',.68)
        panel(0,.12,.372,2.87,.71,jade if i%2 else pat,W)
        for k in range(6):
            panel(-1.24+.24*k,1.13,-.21,.2,rng.uniform(.34,.76),rng.choice([red,br,cl,jade]),'leather')
        if i%9==0:
            books(.61,1.14,.11,5)
            with b.detail():cup(-.45,1.14,.27)
def cupola(a,r,w,h):
    with yaw(a):
        with at((0,0,r)):
            form([(0,w),(h,w*.93)],stone,S,10)
            form([(h-.1,w*1.13),(h+1,w*1.05),(h+w*.81,w*.77),(h+w*1.28,w*.18),(h+2*w,.1)],jade,'rooftile',10)
            if far:return
            roundcol(0,0,0,w,h)
            for j in range(10):
                with yaw(j*36+18):
                    slab(0,0,w*.89,.72,h+1,.94,bronze,S)
                    for k in (4,h-7):window(1.16,k,w*.904,1.18,5,lit,br)
                    beam((0,h,w*1.17),(0,h+w*1.31,w*.18),.22,.29,br,M)
            for k in (1,10,h-8,h-.51,h+1):form([(k,w*1.06),(k+.45,w*1.07)],br if k>5 else pat,M,10)
            ball((0,h+w*1.53,0),.7,au)
def exchange():
    # Single flagstone bowl, two trading rings above a smuggler's gallery
    form([(-30,45.51),(.16,45.51)],'d6b28b',L,8,pi/8)
    col((0,-14.92,0),(84,30.16,34.79));col((0,-14.92,0),(34.79,30.16,84))
    with yaw(45):
        col((0,-14.92,0),(84,30.16,34.79));col((0,-14.92,0),(34.79,30.16,84))
    column()
    for i in range(8):
        a=45*i
        for y in (5.16,12.16,19.16):wedge(a,25,42,y,.68,stone)
        wedge(a,24.3,43,19.6,.48,jade,'rooftile',solid=False) if i!=6 else None
        with yaw(a):
            slab(0,5.16,41,34,14,1.8,stone,S,True)
            if i:slab(0,.16,41,34,5,1.9,bronze,S,True)
            for j in (-1,1):slab(j*10.36,.16,25.65,1.29,19,1.49,stone,S,True)
            if i!=6:
                slab(0,19.59,35,31,4.44,13,pat,'rooftile',t=.51)
            if far:
                for x in (-12,-7,-2,2,7,12):
                    for y in (6,13):panel(x,y,41.94,1.7,4.11,lit,'paint',.77)
                continue
            for j in range(-3,4):
                with at((4.74*j,0,42)):
                    slab(0,4.67 if i==0 and j in (-2,-1) else .13,0,1.31,14.79 if i==0 and j in (-2,-1) else 19.33,1.45,stone,S,t=.63)
                    for y in (5.16,12.16):
                        window(2.13,y+.58,.02,1.48,4.71,lit if (i+j)%3 else och,br)
                        slab(0,y,0,1.45,.78,1.66,bronze,S)
                    slab(0,18.63,0,1.7,1.27,2,pat,M)
            for y in (5.16,12.16,19.16):
                slab(0,y-.47,24.89,20.64,.32,.4,bronze,M)
                slab(0,y-.7,42.06,34.9,.68,.76,br,M)
            for x in (-3.46,3.46):
                slab(x,5.16,25.47,1,14,1,stone,S,True)
            for y in (5.16,12.16):
                for j in (-1,0,1):
                    x=6.9*j
                    arch(x,y+3.53,25.42,2.96,2.71,.54,1.04,sand,S,8)
                    slab(x,y+5.64,25,.85,.72,1.32,br,M,t=1.35)
                    for k in pm:
                        slab(x+k*3.45,y,25.46,1.23,.72,1.38,bronze,S)
                        slab(x+k*3.45,y+3.25,25.46,1.22,.39,1.36,br,M)
                    if y>8 and i not in (4,6):fence(x,y,25.32,5.95,0,bronze)
                n=8 if i==0 else 7 if i<7 else 0
                # 8 + 6*7 chartered windows on each floor
                for j in range(n):clerkstall((j-(n-1)/2)*3.57,y,i*9+j)
                if n:
                    slab(0,y+4.42,34,3.57*n,.31,6.4,jade,W)
                    for x in (-9,0,9):lamp(x,y+3.58,33,.76)
            if i not in (0,6):
                for s in pm:slab(6.12*s,.16,25.63,7.52,4.32,1.13,bronze,S,True)
            elif i:slab(0,.16,25.63,20,4.32,1.13,bronze,S,True)
    for a,r,w,h in [(49,43,6.7,27),(131,43,5,20),(-62,43,4,22),(-143,43,4.7,19)]:cupola(a,r,w,h)
    for s in pm:
        steps(16*s,.16,0,-90*s,5,5,9,sand,bronze,s<0)
    for a,y in [(180,5.16),(270,12.16)]:
        with yaw(a):
            steps(-6,y,22,-90,3.67,7,12,stone,pat)
            for s in pm:
                floor(s*8,y+3.5+3.5*s,23.42,4,6.76,stone)
                fence(s*8,y+3.5+3.5*s,20,4)
    floor(-6,.16,47,13,10,stone,-30)
    gate(-6,.16,42,0,3.41,10,stone)
    # copper hip and clerestory over the counting office
    for x,y,z,w,d,h in [(-33,25.78,0,17,22,6.6),(-6,10.1,44,13,6,4)]:
        slab(x,y,z,w,h,d,jade,'rooftile',t=.42)
        slab(x,y+h,z,w*.44,.45,d*.44,br,M)
        for s in pm:slab(x+s*w*.21,y+h,z,.6,2.67,.6,br,M,t=.24)
    for s in pm:
        slab(-6+s*5,.16,44,2.2,10.8,4.3,stone,S,True)
        if not far:
            cartouche(-6+s*5,4.52,46.17,1.73,6,nut,au)
            for y in (.16,3.21,9.84):slab(-6+s*5,y,44,2.61,.46,4.71,bronze,M)
    if far:return
    arch(-6,5,45,3.88,4.68,.66,2.1,sand,S,12)
    medallion(-6,10.02,46.25,1.24)
    for j in range(8):
        with yaw(45*j):
            if j!=6:
                slab(0,23.91,35,16.64,.21,6.78,pat,M)
                slab(0,24.28,35,16.47,.43,1.29,bronze,M)
                for x in (-7,0,7):
                    slab(x,23.98,35,.8,1.65,1.45,pat,M,t=.66)
                    slab(x,25.51,35,.46,.65,.62,br,M,t=.26)
                    beam((x,24,38.31),(x*1.89,19.6,41.52),.18,.31,br,M)
            if j not in (2,6):
                for s in pm:
                    with yaw(180,(7*s,.16,24.84)):
                        slab(0,0,0,.79,4.45,.68,stone,S)
                        lamp(0,2.99,.54,.71)
    for x,w in [(-13,8),(7,19.6)]:slab(x,.16,41,w,4.32,2,bronze,S,True)
    slab(-5,.16,34,14,4.36,1,pat,W,True)
    slab(8,.16,34,4,4.36,1,pat,W,True)
    hanging(-5,4.44,36,1.33);hanging(4,4.44,29,1.25)
    for x in (-11,9):
        for j in range(3):crate(x,.16,36+1.36*j,1.3)
    # The illicit ring and mint
    with yaw(90):
        room(0,.16,33.5,180,16,12,4.31,nut,br,5,S)
        for x in pm:
            desk(x*4,.16,31.7,180)
            for j in range(4):crate(x*(4+j*.97),.16,37,.9)
        hanging(0,4.45,34,1.41)
        for j in range(4):turn((-6,.16,33+j*.92),[(0,.38),(.7,.5),(1.21,.37)],bronze,M,8)
    room(0,.16,-33.7,0,17,12,4.31,pat,bronze,6,S)
    with yaw(-63,(-3,.16,-27.36)):
        rod((2.58,2.17,-.44),(2.58,2.17,.44),2.14,bronze,M,n=24)
        loop((2.58,2.17,.46),1.89,.29,.34,br,M)
        medallion(2.58,2.17,.5,.71)
        for j in range(12):
            with at((2.58,2.17,.71),(0,0,30*j)):slab(0,.59,0,.24,1.41,.32,pat,M)
        col((2.42,2,0),(4.71,4,.95))
    for j in range(3):slab(-3,.16+j*1.53,-27.24,.86,1.06,.86,br,M)
    hanging(1,4.4,-33,1.43)
    for j in range(6):
        for i in range(3):
            slab(-5+j*2,1+i*1.13,-39,1.91,1.07,.74,bronze,M,True)
            medallion(-5+j*2,1.49+i*1.13,-38.55,.18)
    for j in range(6):crate(-6,.16,-31-j*1.22)
    # clerks' attic, beyond second stair
    room(-33,19.16,0,90,19,14,6.4,wood,nut)
    with yaw(90,(-33,19.16,0)):
        for j in range(-2,3):
            for s in pm:beam((j*4,3.85,6.87*s),(j*4,6.5,1*s),.31,.32,nut,W)
        desk(0,0,0,0,False);stacks(-5,0,-6,0);hanging(0,6,0,3)
        ladder(7,0,-6,0)

    # auction rostrum
    floor(9,2.16,9,5,5,pat,.16)
    steps(9,.16,15.5,0,3,2,4,stone)
    desk(9,2.16,7.6,180,False)
    for s in pm:bench(s*9,.16,-10,0)
    for i in range(3):
        z=-14+9*i
        wire((-25,16.7,z),(25,16.7,z),.089)
        if i==1:
            mark('cable_a',(-25,16.7,z));mark('cable_b',(25,16.7,z))
        for t in pm:
            beam((t*25,17,z),(t*25,13,z),.49,.49,pat,M)
    for s in pm:
        p=(s*18,14,18);q=(s*18,6,-18)
        beam(p,q,1,.26,bronze,M)
        for t in pm:beam(A(p)+[.5*t,.27,0],A(q)+[.5*t,.27,0],.14,.61,pat,M)
    # Tray lights on the fulcrum and two inward facing bookboards
    for s in pm:
        lamp(s*3.28,3.99,1.33,.84,True)
        with yaw(180,(s*5.46,.16,33.48)):
            for j in range(4):
                panel(0,1+j*.48,.05,2.61,.41,wood if j%2 else bronze,W)
                for i in range(6):panel(-1.1+.43*i,1.12+j*.48,.07,.34,.076,au)
    for i in range(6):
        with yaw(-90,(36,.16,i*1.24-3.1)):
            slab(0,0,0,1.19,2.57,1,nut,W,True)
            for j in range(3):
                slab(0,.72*j+.32,.41,1.13,.14,.43,br,M)
                for k in range(4):slab(k*.22-.36,.73*j+.47,.42,.185,.37+.03*k,.34,[cu,red,wood,och][k],W)
    markers((-6,0,64),(4,.16,20),(0,.16,5.65),(-31.47,19.16,0),(-6,.16,-37.8))
    groups((-10,.16,6,4),(6,.16,-7,3),(3,5.16,30,3))
parts['exchange']=[('beam',(0,34,0),0),('pan',(-19,33.7,0),0),('pan',(19,33.7,0),0),('car',(11,16.7,-5),0)]
routes['exchange']=[(0,[(-6,64),(-6,36),(4,36),(4,16),(0,5.65)]),(.16,[(5,0),(29,0),(32,0)]),(.16,[(14,5),(22.7,5),(22.7,0),(34.7,0)]),(.16,[(1,-6),(1,-34)]),(.16,[(-6,0),(-29,0)]),(5.16,[(8,-28),(8,-22),(-8,-22),(-8,-30)]),(12.16,[(-29,-8),(-22,-8),(-22,8),(-25.4,8),(-25.4,0),(-31,0)])]
views['exchange']=dict(hero=((116,131,244),(0,14,0),84),far5000=((1800,900,4577),(0,19,0),1460),entry=((-6,1.8,64),(-5,8,42),20),view=((4,1.9,20),(0,16,0),13),court=((-12,13.8,24),(1,15,0),16),loft=((27,13.84,6),(34,13.8,0),18),arcade=((27,7,-6),(34,7,2),19),door=((3,1.8,-21),(-1,2,-27),24),vault=((1,1.8,-29),(0,2,-39),17),market=((28,1.8,0),(36,1.4,1),16),attic=((-27,21,1),(-34,21,0),16))
jobs.update(exchange_beam=weigh,exchange_pan=pan,exchange_car=car,exchange=exchange)


# Hammerhalt. Scalloped bell matrix and ash town
def ram():
    slab(0,0,0,4.67,3.69,4.1,iron,M)
    rod((0,2,0),(0,11,0),1.03,steel,M,n=12)
    if far:return
    for y,c in [(0,steel),(.51,rust),(2.87,rust),(3.44,br)]:slab(0,y,0,4.91,.25,4.43,c,M)
    medallion(0,1.77,2.09,1.16,bronze)
    for s in pm:
        for j in range(3):rod((1.8*s,.89+.8*j,2),(s*1.8,.89+.8*j,2.29),.21,br,M)
def wheel():
    loop((0,0,0),3.36,.63,1.01,rust,M,12 if far else 32)
    for i in range(8 if not far else 4):
        with at(r=(0,0,i*45)):
            slab(0,0,0,.52,3.39,.59,iron,M)
            if not far:rod((0,2.93,-.6),(0,2.93,.62),.24,br,M)
    rod((0,0,-1.31),(0,0,.81),.88,bronze,M,n=12)
    if not far:
        for i in range(32):
            with at(r=(0,0,i*11.25)):slab(0,3.55,0,.41,.43,.89,iron,M)
        loop((0,0,.54),3.35,.16,.12,br)
        medallion(0,0,.91,.67)
def crucible():
    wire((0,0,0),(0,-42,0),.41,iron)
    form([(-54,2.14),(-53,3.14),(-46.5,4.51),(-46,4.33)],rust,M,12)
    for s in pm:
        beam((0,-41,0),(s*4.81,-44,0),.58,.58,iron,M)
        slab(s*4.61,-50,0,.66,6.55,.73,iron,M)
    if far:return
    for i in range(25):
        with yaw(90*(i%2),(0,-1.67*i,0)):loop((0,0,0),.67,.39,.41,bronze if i%5==0 else iron,M,8,ry=1.23)
    for i in range(12):
        with yaw(i*30):
            beam((0,-53.01,3.18),(0,-46.2,4.59),.5,.27,iron,M)
            rod((0,-48,4.16),(0,-48,4.6),.18,br,M)
    for r,y in [(3.19,-52.81),(4.1,-48.9),(4.53,-46.42)]:rim((0,y,0),r,.51,.65,iron,M,16)
    form([(-46.2,4.14),(-45.95,4.26)],hot,'paint',16,e=2)
    loop((0,-41,0),1.52,.53,.62,br)
def stack(x,y,z,r,h):
    with at((x,y,z)):
        form([(0,r*1.3),(h*.27,r),(h,r*.68)],brick,'bricks',8)
        if far:return
        for f in (.26,.66,.91,.97):form([(f*h,r*(1.26-.41*f)),(f*h+.47,r*(1.26-.41*f))],iron,M,8)
        form([(h,r*.7),(h+.13,r*.54)],char,M,8)
        rim((0,h+.06,0),r*.69,.16,.25,hot,'paint',8,.87)
def crane():
    with yaw(49,(-24,0,-27)):
        form([(-30,8),(6,8),(10,6),(19,5),(23,4.5)],coal,'basalt',10)
        roundcol(0,0,0,7.7,19)
        for s in pm:
            for t in pm:
                beam((6*s,8,6*t),(2.52*s,56,2.5*t),2,2,rust,M)
                if not far:
                    for j in range(6):
                        x=6-.58*j;y=8+8*j
                        beam((s*x,y,t*x),(s*(x-.58),y+8,-t*(x-.58)),.61,.68,iron,M)
                        slab(s*x,y,t*x,2.33,1.22,2.33,bronze,M)
            beam((s*2.7,52,-18),(s*2.7,70,48),1.39,1.55,rust,M)
            beam((s*2.7,56,-18),(s*2.7,74,48),.88,.88,iron,M)
            beam((s*2.4,55,0),(s*1.24,81,-6),1.24,1.6,rust,M)
            beam((s*3.31,26,0),(s*2.69,64,27),1.49,1.7,iron,M)
            for z in (-18,23,48):
                wire((s*1.13,80,-6),(s*2.67,56+(z+18)*18/66,z),.28,bronze)
            if far:continue
            for j in range(18):
                y=52+j;z=-18+3.6667*j
                beam((s*2.71,y+j%2*4,z),(s*2.71,y+1+(1-j%2)*4,z+3.6667),.51,.62,br,M)
                if s==1:beam((-3,y,z),(3,y,z),.51,.61,iron,M)
                rod((s*2.51,y,z),(s*3.54,y,z),.4,iron,M)
            for z in (16,-17):
                p=A([s*2.4,80,-6]);q=A([s*2.71,55+(z+18)*18/66,z]);wire(p,q,.23)
                for j in range(16):
                    with at(p+(q-p)*(j/16),(deg(atan2(p[2]-q[2],p[1]-q[1])),90*(j%2),0)):
                        loop((0,0,0),.54,.26,.31,iron,M,8,ry=1.13)
        for y,r in ((20,6),(37,5),(53,4.9)):
            slab(0,y,0,2*r,2,2*r,iron,M)
            if not far:
                for j in range(4):
                    with yaw(j*90):fence(0,y+2,r,2*r,0,rust)
        slab(0,46,-16,9,7,8,iron,M)
        rod((-4,71,48),(4,71,48),2.69,bronze,M,n=10)
        rod((-2.6,80,-6),(2.6,80,-6),2.28,iron,M,n=10)
        if far:return
        for j in range(4):slab(0,46+j*1.69,-16,9.4,.42,8.4,br,M)
        for s in pm:
            with yaw(90*s,(s*4,71,48)):medallion(0,0,0,1.56,rust)
        slab(0,35,0,8.71,7.3,9.44,brick,'corrugated')
        for i in range(4):
            with yaw(i*90):
                slab(0,39,4.78,8,.97,.14,lit,'paint',e=.87)
                for x in (-3,-1,1,3):slab(x,38,4.9,.19,3,.21,iron,M)
def hammer():
    with at((1,-15.74,0)):
        for s in pm:
            x=3.98*s
            slab(x,0,0,2.56,3.16,6.68,coal,'basalt',True)
            slab(x,3,0,2.02,13.5,4.11,rust,M,True)
            if not far:
                for y in (1.22,3,12.35,14.33):slab(x,y,0,2.71,.46,5.22,iron,M)
                for i in range(9):
                    rod((x,4+i,2),(x,4+i,2.31),.19,br,M)
                for t in pm:
                    wire((x+t*.7,2.7,2.1),(x+t*.7,15,2.1),.24,bronze)
                beam((x,3,-3),(x,8,-1.57),1.4,1.4,iron,M)
        slab(0,0,0,5,1.78,3.84,iron,M,True)
        slab(0,1.78,0,4,.39,3.39,'ff842b','paint',True,e=1.68)
        slab(0,13,0,11,3.1,5.58,iron,M)
        form([(15,3.41),(17,3.45),(19,2.6),(24,2.59),(26,1.16)],rust,M,12)
        if far:return
        for y,r in [(16,3.6),(17,3.61),(20,2.83),(23,2.81)]:
            rim((0,y,0),r,.45,.51,iron,M,16)
        for t in pm:
            u=t*5 if t==1 else -3.27
            rod((t*2,20,0),(u,20,0),.46,bronze,M)
            rod((u,12,0),(u,20.4,0),.49,bronze,M)
        slab(3.94,0,3.75,1.22,.93,1.11,rust,M,True)
        rod((3.94,.72,3.61),(3.94,1.58,4.19),.1,au,G)
        ball((3.94,1.58,4.19),.22,au,G)
        mark('warm',(0,3.07,2.41))
def bridge(x,y,z,a,d,w):
    with yaw(a,(x,y,z)):
        floor(0,0,0,w,d,iron,None,M)
        for s in pm:
            beam((s*w/2,-.49,-d/2),(s*w/2,-.49,d/2),.65,.91,rust,M)
            if far:continue
            fence(s*w/2,0,0,d,90,iron)
            n=ceil(d/2.5)
            for i in range(n):
                t=-d/2+i*d/n
                beam((s*w/2,-.41,t),(s*w/2,-2.67,t+d/n/2),.23,.25,iron,M)
                beam((s*w/2,-2.67,t+d/n/2),(s*w/2,-.41,t+d/n),.23,.25,iron,M)
                slab(0,-.006,t,w,.022,.1,bronze,M)
            slab(s*w/2,-2.85,0,.39,.33,d,iron,M)
def smelter(x,y,z,w=3):
    slab(x,y,z,w,4,2.51,brick,'bricks',True)
    slab(x,y+4,z,w,2.55,2.54,iron,M,t=.35)
    if far:return
    for j in (.23,1,3.8):slab(x,y+j,z,w+.27,.27,2.78,iron,M)
    slab(x,y+1.23,z+1.29,w*.69,1.53,.093,hot,'paint',e=1.78)
    arch(x,y+2,z+1.36,w*.33,.76,.29,.44,coal,S,6)
    for i in range(-2,3):slab(x+i*w*.12,y+1.19,z+1.44,.097,1.56,.18,iron,M)
def works(a,k):
    with yaw(a,(0,0,0)):
        with yaw(180,(0,.16,42)):
            room(0,0,0,0,17,14,7.1,brick,iron,5,'bricks')
            slab(0,7.32,0,19,3,16,rust,'corrugated',t=.56)
            stack(5,0,-5,1.22,16)
            if far:return
            hanging(0,7,0,3.61)
            desk(-4,0,1,0)
            if k:
                smelter(0,0,-5)
                ladder(-6,0,-6,0)
                for i in range(5):
                    slab(-6.34,0,-i*.63-2,.44,1.72+i*.23,.45,bronze,M)
                mark('read',(-4,0,2.45))
            else:
                for i in range(3):
                    slab(5,0,-4+i*3,4,.6,1.81,nut,W,True)
                    slab(5,.6,-4+i*3,4,.28,1.88,rust,F)
                    slab(6.4,.88,-4+i*3,1,.22,1.72,cl,F)
                mark('secret',(5,0,-5.66))
            bench(-5,0,4.6,180)
            for i in range(3):crate(6-i*1.13,0,5.23)

def forge():
    crane();hammer()
    if not far:rim((0,.12,0),39.95,1.3,.22,bronze,M,48)
    for j in range(12):
        with yaw(j*30):
            # bracket the silhouettes with twin exhaust flues
            if j in (1,4,5,8,10):
                stack(-6,.16,46,1.64,18+j)
                stack(-9,.16,45,1.1,14+j)
            if j not in (0,3,9,7):
                slab(-7,5.41,27.7,5.1,4.12,5.6,brick,'bricks',True)
                slab(-7,9.42,27.7,6,1.73,6.81,rust,'corrugated',t=.64)
            if far:continue
            if j not in (0,3,9,7):
                with yaw(180,(-7,5.46,24.89)):
                    window(0,.48,.06,2.73,2.63,lit,iron)
                    for x in (-2,2):slab(x,0,0,.48,4.26,.51,iron,M)
                    slab(0,3.28,0,5.13,.18,1.13,bronze,M)
                for k in range(3):crate(-4,5.46,27+k*1.16,1.12)
            if j not in (0,3,9):
                for s in pm:
                    rod((s*6,0,49),(s*6,7,49),.44,bronze,M)
                    rod((s*6,7,49),(s*6,7,46),.44,bronze,M)
                    for y in (1,5,6.8):rod((s*6,y,49),(s*6,y+.35,49),.59,iron,M)
                slab(0,.16,49,9,1.36,2.14,rust,M,True)
                for x in (-3,0,3):slab(x,1.53,49,2,.046,1.56,hot,'paint',e=.87)
            # high steam feed and link braces
            for y in (-7.8,3.91):
                wire((-5.97,y,22.16),(5.97,y,22.16),.27,bronze)
                for x in (-5,0,5):rod((x-.19,y,22.16),(x+.19,y,22.16),.41,iron,M)
            if j%3==1:
                for k in range(4):crate(4,-10.44,24+k*1.23,1.2)
                ladder(-4,-10.44,22,0)
    if not far:
        for s in pm:
            for z in (-9,9):
                with yaw(90*s,(24*s,.16,z)):
                    sag((-6,4.33,0),(6,4.33,0),.77,.053)
                    for x in pm:slab(6*x,0,0,.23,4.62,.23,iron,M,True)
                    for i in range(6):slab(i*1.51-4,2.37,0,1.19,1.29+.07*abs(i-3),.078,vary(rust if i%2 else ash),F)
        for i in range(5):
            with yaw(i*30+30):
                smelter(0,-15.74,26,5)
        for j in range(12):
            with yaw(j*30):
                for y in (-13.6,-12.9):
                    wire((-7.87,y,29.38),(7.87,y,29.38),.31,bronze)
                for x in (-7,7):slab(x,-15.74,29.29,.91,5.22,.87,rust,M)
        for i in range(7):
            with yaw(30*i+45):
                for j in range(4):
                    x=42+i%3;z=(j-2)*1.85
                    if i not in (3,4):b.rock((x,.2,z),(2.5,1.59,1.49),'basalt',ash,sub=1)

    y0=-15.74
    form([(-46,33.72),(y0,33.72)],coal,'basalt',12,pi/12)
    for i in range(6):
        with yaw(i*30):col((0,y0-15,0),(65,30,65*math.tan(pi/12)))
    for i in range(12):
        a=i*30
        # the sunk lip and the four casting walks
        wedge(a,31.12,33,.16,15.91,coal,'basalt',12)
        wedge(a,32.5,51,.16,30.16,ash,'cinders',12)
        for j in range(1,5):
            y=round(y0+j*5.3,2)
            wedge(a,21,32.5,y,.48,ash,'cinders',12)
        with yaw(a):
            for s in pm:
                slab(s*5.47,y0,21.49,.74,21.55,.91,iron,M,True)
            if i not in (0,3,9,7,8):
                h=(9,11,14,12,8,17,13,9,15,16,11,9)[i]
                slab(0,.16,40,17,h,15,brick,'bricks',True)
                slab(0,h,40,19,3.6,17,iron,'corrugated',t=.51)
                stack(4,.16,43,1.76,h+8+i%5*2.73)
                if far:
                    for x in (-5,0,5):panel(x,2,47.59,2.21,5.11,hot,'paint',.8)
                if not far:
                    for j in range(-2,3):
                        beam((j*3.88,h,48.45),(j*2.03,h+3.64,44.34),.28,.26,bronze,M)
                    slab(0,h+3.57,40,9.81,.37,8.89,rust,M)
                    slab(-3,h+3.61,40,2.4,1.82,3.27,coal,'corrugated')
                    slab(-3,h+5.37,40,2.77,.31,3.64,iron,M)
                    for t in (1,-1):
                        with yaw(90-90*t,(0,0,40+7.5*t)):
                            for m in range(2):
                                for x in (-6,-3,0,3,6):
                                    window(x,1+m*h*.47,.07,1.56,h*.32,hot if (m+i)%2 else lit,iron)
                                slab(0,h*(m*.5+.46),0,17.67,.39,.85,rust,M)
                            for x in (-8,8):slab(x,0,0,1.14,h,1.44,coal,S)
                    for x in (-7.27,6.9):
                        wire((x,.1,48),(x,h+1,48),.41,bronze)
                        for y in (1,6,h-1):rod((x,y,48),(x,y+.43,48),.59,iron,M)
            if far:continue
            for j in range(1,5):
                y=round(y0+5.3*j,2)
                slab(0,y-.6,21,11.32,.52,.58,rust,M)
                for s in pm:
                    slab(s*5.47,y-.73,21.52,1.07,.91,1.24,bronze,M)
                    beam((s*5.42,y-3.8,21.51),(s*2,y-.72,21.51),.5,.52,iron,M)
                if i not in (0,6,9,3,8,10,4):fence(0,y,21,10.6,0,iron)
                if j<3:
                    with yaw(180,(0,y,30.42)):
                        slab(0,0,0,15.97,5,.86,brick,'bricks',True)
                        for x in (-5,5):
                            window(x,.95,.49,2.67,2.6,hot if (i+j)%2 else lit,iron)
                        slab(0,0,.45,3.17,3.78,.4,nut,W)
                        for x in (-1.67,1.67):slab(x,0,.69,.29,4.01,.46,iron,M)
                        slab(0,3.88,.78,4.66,.35,1.68,iron,M)
                        for x in (-7.23,7.23):
                            wire((x,0,.87),(x,5,.87),.25,bronze)
                if j==4:
                    slab(0,3.96,28,14.84,.4,1.53,iron,M)
                    for s in pm:slab(s*6.67,.16,28,.54,5.28,.61,rust,M,True)
                if j in (1,3):lamp(4.75,y+2.61,21.51,.77)
    # Iron crossings and returns
    bridge(-5,.16,0,0,43,3.78)
    bridge(0,-5.14,-12,90,39,3.61)
    for j in range(4):
        y=round(y0+j*5.3,2);s=1-2*(j%2)
        steps(-15 if j%2==0 else -18.75,y,5*s,0 if s==1 else 180,3.45,5.3,10,ash,rust,j==1)
        floor(-18.7,y+5.3,-7.71*s,11,5.42,iron,None,M)
        fence(-13.16,y+5.3,-7.71*s,5.39,90,rust)
    # slag canals flanked by masonry and crossed by cooled plates
    for x in (-9,12):
        slab(x,y0,0,4,.045,44,hot,'paint',e=2.17)
        if far:continue
        for s in pm:
            for j in range(15):
                z=j*3-21
                if z in (6,9,-6):continue
                slab(x+s*2.28,y0,z,.62,.55,2.96,vary(ash),S,True)
            for z in (7.5,-6):slab(x,y0,z,5.6,.18,4 if z<0 else 5.83,iron,M,True)
        for j in range(75):
            slab(x+rng.uniform(-1.88,1.88),y0+.046,rng.uniform(-21,21),rng.uniform(.1,.39),.017,rng.uniform(.47,1.94),'ffad30' if j%3 else 'ad160c','paint',e=1.9)
        for z in (-21,21):
            with yaw(180 if z>0 else 0,(x,y0,z)):
                slab(0,0,0,6,4.51,3,coal,'basalt',True)
                slab(0,0,1.51,3.46,2.27,.13,hot,'paint',e=1.8)
                arch(0,1.3,1.59,1.73,1.16,.48,.51,rust,M,7)
        mark('warm',(x,-13,1))
    works(90,True);works(270,False)
    if not far:
        # guide shoes along the drop and brass collars on the steam drum
        for y in (2.02,4.32,6.41):
            rim((1,y,0),2.72,.16,.28,br,M,20)
        for j in range(12):
            with yaw(j*30,(1,0,0)):
                slab(0,2.02,2.59,.31,4.28,.18,bronze,M)
                slab(0,4.88,2.71,.17,.94,.14,hot,'paint',e=1.3)
    if not far:
        # bowed skids, bell lip, opal coals and lifting jaws
        for j in range(12):
            with yaw(30*j):
                for r,y in [(31.11,-10.65),(31.14,-11.47),(30.38,-15.28)]:
                    slab(0,y,r,r*.539,.38,.82,bronze,M)
                for x in (-2,2):
                    slab(x,4.11,21.55,1.3,.31,.71,hot,'paint',e=1.3)
                if j%3:
                    beam((0,-15.32,30.2),(0,-11.5,31.1),1.21,.83,iron,M)
                if j not in (0,3,9,7,8):
                    for x in (-6,6):
                        for z in (34,46):slab(x,.16,z,1,8,1,coal,S)
                    for s in pm:
                        for k in (0,1):
                            z=37+6*k
                            with yaw(s*90,(s*8.52,0,z)):
                                window(0,1.93,0,2.64,4.6,och,iron)
                                slab(-2.72,0,0,.49,7.92,.83,iron,M)
        for s in pm:
            lamp(4+s*4,6,48,1.06,True)
            for j in range(3):
                with yaw(-90*s,(42*s,.16,0)):
                    window(-3+j*3,2.84,-6.67,1.32,2.56,och,iron)
                    slab(-3+j*3,0,-6.56,1.12,1.81,.33,bronze,M)
        for j in range(2):
            z=-12+24*j
            wire((-24,6,z),(-24,39,-27),.18,iron)
    gate(4,.16,50,0,3.78,9,coal)
    if far:return
    slab(0,.16,37,6,5.3,1,iron,M,True)
    for s in pm:
        slab(4+s*6.23,0,46,3.26,11,7,rust,'corrugated',True)
        stack(4+s*6.23,10,46,1.08,5+3*s)
    for i in range(5):
        crate(-10+i%2*1.61,.16+1.46*(i//2),44,1.46)
    for t in pm:
        for z in (-15,15):
            with yaw(45*t,(t*17,-15.74,z)):
                for j in range(5):crate(j%2*1.43,(j//2)*1.39,0,1.39)
    for k,p in [('entry',(4,0,62)),('view',(-5,.16,17)),('act',(4.94,y0,5.22))]:mark(k,p)
    groups((4,.16,43,3),(25,.16,1,3),(0,y0,11,4))
parts['forge']=[('hammer',(1,-10.9,0),0),('wheel',(4.91,-5.82,3.38),0),('crucible',(-24+48*sin(rad(49)),70,-27+48*cos(rad(49))),0)]
routes['forge']=[(0,[(4,62),(4,41),(-5,41),(-5,16)]),(.16,[(-5,16),(-5,-24),(-10,-24),(-22,-12),(-23,-7),(-15,-7),(-15,7),(-18.75,7),(-18.75,-7),(-15,-7),(-15,7),(4.94,7),(4.94,5.22)]),(.16,[(-23,-7),(-18.75,-7),(-18.75,7),(-23,7)]),(.16,[(24,0),(43,0)]),(.16,[(-24,0),(-43,0)])]
views['forge']=dict(hero=((-144,121,233),(0,32,0),63),far5000=((1800,900,4577),(0,37,0),1060),entry=((4,1.8,62),(4,6,48),17),view=((-5,1.88,17),(3,10,0),12),court=((11,-13.92,15),(1,-7,0),18),lip=((17,7,15),(-6,0,-8),15),bridge=((12,-3.4,-12),(-8,-6,-8),16),low=((-21,-8.7,8),(1,-9,0),17),smith=((36,2,0),(46,2,-1),16),bunks=((-36,2,0),(-45,2,1),17),crane=((13,7,18),(-12,44,-6),16),bell=((20,39,25),(0,-9,0),19))
jobs.update(forge_hammer=ram,forge_wheel=wheel,forge_crucible=crucible,forge=forge)


# Seven Winters. All the silverwork repeats the split lozenge of the proscenium.
def lancet(x,y,z,w,h,on=False):
    with at((x,y,z)):
        def pane(a,H,d,c,e):
            face([(-a,0,d),(a,0,d),(a,H-w*.83,d),(.62*a,H-w*.36,d),(0,H,d),(-.62*a,H-w*.36,d),(-a,H-w*.83,d)],c,'glassdark' if not e else 'paint',e)
        pane(.68*w,h+.47,.023,lilac,0)
        pane(.59*w,h+.29,.04,ink,0)
        pane(.46*w,h,.056,lit if on else '4e5370',.79 if on else 0)
        if far:return
        slab(0,-.18,0,w*1.71,.24,.52,steel,L)
        panel(0,0,.084,.11,h,ink)
        for j in (.31,.69):panel(0,j*h,.081,w,.12,ink)
def spire(x,y,z,r,h):
    with at((x,y,z)):
        form([(0,r*1.14),(.06*h,r*1.08),(.25*h,r*.68),(.69*h,r*.24),(h,.019)],slate,T,8)
        if far:return
        for k,v in ((0,1.12),(.25,.68),(.69,.25)):
            form([(h*k,r*v+.11),(h*k+.21,r*v+.12)],steel,M,8)
        for i in range(8):
            with yaw(i*45):beam((0,0,r*1.12),(0,h*.25,r*.69),.12,.14,ink,M)
        ball((0,h-.53,0),.28,steel)
def turret(x,y,z,r,h,hat):
    with at((x,y,z)):
        form([(0,r*.71),(h*.27,r*.85),(h*.29,r),(h*.89,r),(h*.92,r*1.04),(h,r*1.04)],ink,S,8,pi/8)
        spire(0,h,0,r,hat)
        if far:return
        for i in range(8):
            with yaw(i*45):
                lancet(0,h*.56,.925*r,r*.42,h*.27,i%3==1)
                slab(r*.36,h*.31,.91*r,.21,h*.68,.26,lilac,M)
        for k in (.3,.52,.91,.97):form([(h*k,r*1.1),(h*k+.33,r*1.11)],lilac,M,8)
def upper(i):
    w=[20,18,15][i]
    slab(0,0,0,w,7.43,w,ink,S)
    for y in (-.37,6.94):slab(0,y,0,w+1.41,.63,w+1.41,slate,T)
    if i==2:
        spire(0,7.47,0,10.12,21)
        for x in pm:turret(6*x,1,6*x,2.44,9,9)
    if far:
        for s in range(4):
            with yaw(90*s):panel(-2,1.4,w/2+.04,1.5,4.31,lit,'paint',.72)
        return
    for s in range(4):
        with yaw(s*90,(0,0,0)):
            for j in range(-2,3):
                lancet(j*w*.188,1.22,w/2,1.33,4.42,(j+s+2*i)%6==0)
                slab((j-.5)*.19*w,0,w/2,.48,7.12,.82,slate,S)
            slab(0,.31,w/2,w+1,.19,.85,steel,M)
            slab(0,6.68,w/2,w+1,.17,.95,lilac,M)
            for j in range(-3,4):
                x=j*w*.133;h=rng.uniform(.51,1.91)
                slab(x,-.34-h,w/2,.71,h,.82,slate,S,t=1.39)
                with at((x,h*.25+7.57,w/2),(j*6,0,j*10)):
                    box((0,0,0),(.33,h*.64,.51),steel,M)
            if i==1:
                floor(0,.32,w*.5+1.29,w,2.56,slate)
                fence(0,.32,w*.5+2.47,w,0,steel)
def silk():
    for i in range(4 if far else 17):
        w=5.57/(4 if far else 17);x=(i+.5)*w;h=6.87-.49*(x/5.57)**2
        rod((x,-h,0),(x,0,0),.75*w,vi if i%2 else '873b60',F,w*.76,5)
        if not far:rod((x,-h+.11,0),(x,-h+.29,0),.81*w,br,M,n=6)
    slab(2.78,-.36,0,5.63,.41,.69,nut,W)
def chandelier():
    wire((0,0,0),(0,-4,0),.09,steel)
    for r,y in [(2.46,-4),(1.46,-5.21)]:
        rim((0,y,0),r,.18,.26,steel,M,10 if far else 24)
        for i in range(4 if far else 12):
            with yaw(360*i/(4 if far else 12)):
                if i%3==0 or far:wire((0,-2,0),(0,y,r),.07,br)
                if far:continue
                rod((0,y,r),(0,y+.64,r),.098,iv,V)
                rod((0,y+.61,r),(0,y+.91,r),.11,lit,'paint',.012,n=5,e=1.21)
                turn((0,y-.67,r),[(0,.04),(.43,.19),(.63,.06)],fog,'paint',5,e=.42)
    form([(-6.72,.023),(-5.13,.65),(-3,.29)],steel,M,8)
def tree(x,y,z,h,white=False):
    c=pearl if white else '423745'
    with at((x,y,z),k=h/10):
        form([(-.61,1.08),(.76,.76),(3.6,.45,.44,.38,0),(6,.29,.25,-.21,.29),(9,.06,.07,.84,0)],c,'bark',6)
        if far:return
        for j in range(7 if white else 6):
            with yaw(137*j):
                a=2.41+j*.59;t=rng.uniform(1.41,3.62);p=(.3,a+.76,t);q=(-.64,a+2,t+.54)
                b.cyl((0,a,0),p,.33,.21,'bark',c,4,False,cap=False)
                b.cyl(p,q,.24,.15,'bark',c,4,False,cap=False)
                if far:continue
                for s in pm:
                    e=(s*1.22,a+3+rng.random()*1.72,t+1.22*s)
                    b.cyl(q,e,.17,.013,'bark',c,3,False,cap=False)
                    if j%2:b.cyl(q,(s*.98,a+2.24,t+1.3),.11,.021,'bark',c,3,False,cap=False)
                    if white:
                        for k in range(3):
                            b.rock((e[0]+.58*k,e[1]-.26*k,e[2]),(.91,.57,.81),'snow',vary(iv),sub=1,emit=.35)
                if j%2==0:b.cyl((0,1,0),(0,0,2.32),.47,.15,'bark',c,4,False,cap=False)
def hound(x,z,s):
    with yaw(s*-21,(x,0,z)):
        slab(0,-30,0,3.1,32.1,4.61,slate,S,True)
        slab(0,1.86,0,3.47,.42,4.96,lilac,V)
        form([(2.16,.91,1.36),(3,.91,1.26),(4.26,.65,.81,0,.48),(5.41,.43,.48,0,.84)],ash,S,8)
        if far:return
        for t in pm:
            for j in (0,1):
                rod((.51*t,2.35,1.17-j*2),(.6*t,3.82-.36*j,.71-j*1.54),.23,ash,S,.38)
                slab(.5*t,2.22,1.34-2.2*j,.52,.32,.91,lilac,S)
            rod((.36*t,5.57,.61),(.6*t,6.59,.3),.24,ash,S,.028)
        rod((0,5.38,.42),(0,5.91,1.33),.69,ash,S,.51)
        rod((0,5.69,1.23),(0,6.24,2.27),.46,ash,S,.28)
        rod((0,6.18,2.17),(0,6.29,2.38),.29,ink,S)
        rod((0,4.51,.53),(0,4.84,.63),.69,steel,M)
        medallion(0,4.42,1.26,.28,steel)
def roof(x,y,z,w,d,h):
    slab(x,y,z,w+2,h,d+2,slate,T,t=.56)
    slab(x,y+h,z,w*.59,.56,d*.63,ink,M)
    if not far:
        for s in pm:
            for t in pm:beam((x+s*(w/2+1),y,z+t*(d/2+1)),(x+s*w*.29,y+h,z+t*d*.3),.27,.29,steel,M)
            slab(x,y,z+s*(d/2+.94),w+2,.31,.44,steel,M)
def stairhall():
    # six increasingly displaced courses, two opposed returns and two false arrivals
    for i in range(6):
        y=25+7.5*i;x=-6-i*.84
        with at((x,y,-10)):
            if far:
                slab(0,0,0,22.6,7.5,22.6,ink,S)
                for j in range(4):
                    with yaw(90*j):panel(3*(i%3-1),1.4,11.31,1.8,4.2,lit,'paint',.6)
                continue
            for s in pm:
                slab(s*11,0,0,.74,7.52,22.7,ink,S,True)
                if i:slab(0,0,s*11,22,7.52,.84,ink,S,True)
                else:
                    sides(0,0,s*11,22,7.51,.84,5.2,ink)
                    slab(0,4.58,s*11,5.22,3,.84,ink,S,True)
                floor(0,0,8.75*s,22.63,4.5,pearl,None,V) if i else None
            if i:
                floor((-12.7+x-11)/2-x,0,0,-12.7-x+11,13,pearl,None,V)
                if i>1:floor((-6.35+x+11)/2-x,0,0,x+17.35,13,pearl,None,V)
                else:floor(10,0,0,2,13.04,pearl,None,V)
            slab(0,6.97,0,23.44,.51,23.44,slate,T) if far or i==5 else None
            if far:continue
            for j in range(4):
                with yaw(90*j):
                    for k in range(-2,3):
                        if not i and not j%2 and k==0:continue
                        lancet(4*k,.91,11.45,1.68,4.88,(i*3+j*4+k)%7==0)
                    slab(0,6.95,11.46,23.52,.43,1.04,slate,T)
                    slab(0,6.73,11.51,23.67,.18,1.13,lilac,M)
                    for k in pm:
                        slab(k*9.94,0,11.36,1.06,7.52,1.12,slate,S)
                        slab(k*9.94,0,11.41,1.22,.78,1.26,lilac,M)
                        slab(k*9.94,0,10.6,.73,7.52,.71,vi,W)
                if j%2:
                    with yaw(j*90+180):
                        for k in range(-1,2):lancet(5*k,1.1,-10.54,1.57,4.56,k==0 and i%2)
    if far:return
    for i in (1,3,5):
        x=-6-i*.84;y=25+7.5*i
        slab(x,y,2,15,.54,2.43,slate,T)
        fence(x,y+.54,3.19,15,0,steel)
        for s in pm:
            beam((x+6*s,y-3,1.09),(x+6*s,y,3),.41,.41,lilac,V)
            slab(x+9.94*s,y+2,1.99,.83,4.44,.45,steel,M,t=.51)
    for j in range(5):
        s=1-2*(j%2)
        steps(-11 if s==1 else -8,25+j*7.5,-10+6.5*s,0 if s==1 else 180,2.94,7.5,13,pearl,steel)
    for s in pm:
        x=-1.75+s*1.79
        steps(x,25,-5.51 if s<0 else -14.49,0 if s<0 else 180,3.04,5,9,pearl,steel)
        with yaw(0 if s<0 else 180,(x,30,-14.5 if s<0 else -5.5)):
            slab(0,0,0,2.84,4,.31,vi,W,True)
            for m in pm:slab(m*1.44,0,0,.27,4.51,.46,steel,M)
            slab(0,3.98,0,3.41,.44,.52,ink,W)
            medallion(0,2.71,.21,.64,steel);ball((1,1.36,.23),.14,au)
    hanging(-5,39,-9,8)
    hanging(-4,61,-9,3.8)
    with at((-4,55,-10)):
        slab(.22,.02,0,5.88,.043,9.1,vi,F)
        desk(1,0,-2,0,False)
        for s in pm:
            bench(1,0,3.87*s,90+90*s,vi,False)
        stacks(1,0,5.92,180)
        ladder(2,0,6.21,180)
        mark('secret',(1,0,4.97))
    for y in (32.5,40,47.5,55,62.5):
        for s in pm:
            with yaw(90-90*s,(-10,y,-10-10.46*s)):
                for j in (-1,1):lancet(3.1*j,1,0,1.53,4.81,j*s==1)
                slab(0,.13,0,11.41,.54,.44,vi,W)
        if y>34:fence(-6.24,y,-10,12.96,90,lilac)
        for s in pm:
            fence(-15,y,-10+6.46*s,3.1,0,steel)
def library():
    room(-29,25,-9,0,17,22,14,slate,vi)
    roof(-29,39.36,-9,17,22,6)
    if far:return
    with at((-29,25,-9)):
        for s in pm:
            for j in range(4):lancet(5.44*s,1+3*j,11.31,1.73,2.51,j==1)
        for j in range(2):
            stacks(-7.56,0,5.51-3.65*j,90)
        for j in range(5):
            for k in range(3):
                z=6-3.53*j;y=4.3+3.07*k
                slab(-7.61,y,z,.66,3,3.39,nut,W)
                with yaw(90,(-7.24,y,z)):
                    for m in range(4):
                        panel(0,m*.72,.01,3.37,.13,br,W)
                        for t in range(8):panel(-1.47+t*.41,.15+m*.72,.02,.38,rng.uniform(.34,.56),rng.choice((vi,red,jade,wood,ink)),W)
        for j in range(5):
            x=j*2.44-5
            lancet(x,5.4,-10.65,1.59,6.83,j%2)
            slab(x,0,-10.61,1.84,3.72,.42,nut,W)
        slab(-7.62,0,-5,1,4.28,9,wood,W,True)
        for i in range(6):slab(-7,0,-9+i*1.42,.33,4.24,.34,bronze,M)
        steps(5.69,0,7,0,3.42,7.42,13,pearl,steel)
        floor(4.24,7.42,-8.35,6.81,4.7)
        steps(2.87,7.42,-6,180,3.07,7.41,13,pearl,steel)
        desk(-2,0,-4,0,False)
        hanging(-2,14,-4,10.56)
        mark('read',(-2,0,-2.45))

def supper():
    room(21,25,-3,0,25,24,13,slate,ink,5,S,5)
    roof(21,38.39,-3,25,24,7)
    if far:return
    mark('warm',(21,31,-3))
    with at((21,25,-3)):
        for s in pm:
            for k in range(-2,3):
                with yaw(-90*s,(12.16*s,0,k*4.54)):
                    lancet(0,1.3,0,2.49,9.44,k%2==0)
                    slab(2.1,0,0,.46,12.9,.66,lilac,V)
                    slab(2.1,1,.41,.89,9,.41,vi,F)
            x=s*6
            slab(x,.86,0,2.68,.17,16.4,nut,W,True)
            slab(x,1.03,0,2.77,.046,16.55,pearl,F)
            slab(x,1.09,0,.81,.027,16.49,vi,F)
            for j in range(7):
                z=j*2.23-6.69
                if j%2==0:
                    slab(x,0,z,.91,.89,.81,nut,W)
                    turn((x,1.09,z),[(0,.33),(.21,.1),(.76,.07),(.87,.16)],br,M,6)
                    rod((x,1.96,z),(x,2.46,z),.087,iv,P)
                    rod((x,2.46,z),(x,2.72,z),.09,lit,'paint',.001,n=5,e=1.18)
                for t in pm:
                    u=x+t*2.13
                    with yaw(-90*t,(u,0,z)):
                        slab(0,.4,0,.94,.17,.96,vi,F,True)
                        slab(0,0,-.41,.87,1.33,.17,nut,W)
                        for a in pm:slab(a*.35,0,.36,.14,.47,.13,nut,W)
                        turn((0,1.08,1.25),[(0,.26),(.065,.37)],steel,M,8)
                        with b.detail():
                            turn((.42,1.08,1.64),[(0,.11),(.14,.03),(.36,.14)],br,M,6)
                            slab(-.48,1.08,1.18,.058,.05,.61,steel,M)
            lancet(s*4.68,1,12.35,2.26,9.71,s>0)
            lancet(s*10.63,1,12.35,2.26,9.71,False)
            cartouche(s*7.52,5.53,12.49,2.63,5.26,vi,steel)
        slab(0,.01,0,4.3,.047,23.38,vi,F)
        for s in pm:slab(s*2,.057,0,.11,.012,23.38,steel,M)
def theatre():
    room(21,25,-26,0,25,22,12,ink,vi,5,S)
    roof(21,37.4,-26,25,22,8.71)
    if far:return
    with at((21,25,-26)):
        floor(0,1.2,-6.5,24.4,8.21,wood,0,W)
        steps(0,0,.03,0,4.28,1.2,2.43,pearl,steel)
        slab(0,8.63,-4,23.9,2.41,.74,vi,F)
        for j in range(7):
            x=j*3.17-9.5
            slab(x,7.92,-4,2.97,1.33,.65,vi,F,t=1.12)
            medallion(x,8.6,-3.63,.49,steel)
            slab(x,1.2,-10.17,3.14,8.22,.21,'414779',P)
            with at((x,1.2,-9.99)):
                face([(-1.55,0,0),(1.55,0,0),(-.84,3+j%3,0)],lilac,P)
                face([(-1.55,0,.03),(1.55,0,.03),(.96,2+j%3,.03)],ink,P)
        rod((0,7,-10),(0,7,-9.9),1.51,fog,'paint',n=20,e=.8)
        for s in pm:
            for j in range(3):
                bench(s*6,0,3+j*2.37,180,vi,j==1)
            slab(2*s,1.21,-6,3,.044,3.11,ink,M)
            slab(2*s,1.26,-6,2.8,.03,2.94,nut,W)
            for t in pm:slab(2*s+t,1.29,-7.42,.38,.06,.4,steel,M)
            hanging(6*s,12,1,7)
            desk(9*s,0,7,180)
        turn((2.68,1.2,-3.12),[(0,.49),(.23,.32),(.93,.21),(1,.47),(1.18,.14)],steel,M)
        turn((2.68,2.38,-3.12),[(0,.48),(.17,.37),(.54,.21),(.64,.056)],au,G)
        mark('act',(1.61,1.2,-3.16))
def wintergarden():
    with at((-6,25,-31)):
        for s in pm:
            slab(s*11,0,0,.33,10,15,'76839b','glassdark',True,e=.16)
            beam((11*s,10,0),(0,15,0),15,.28,'8792aa','glassdark',e=.19)
            if not far:
                for j in range(-3,4):
                    z=j*2.43
                    slab(11*s,0,z,.49,10,.32,ink,M)
                    beam((11*s,10,z),(0,15,z),.38,.44,ink,M)
            sides(0,0,s*7.5,22,9.93,.26,5,slate,M) if far else None
        if far:return
        for s in pm:
            for j in range(-5,6):
                x=2.1*j
                if s==1 and abs(j)<2:continue
                slab(x,0,s*7.5,.17,15-abs(x)*.45,.23,ink,M)
                slab(x,0,s*7.5,2.09,1.43,.45,slate,V,True)
                slab(x,1.61,s*7.5,1.94,8.32,.085,'71809a','glassdark')
            slab(0,10,s*7.5,22,.36,.52,steel,M)
        tree(0,0,-1,10.21,True)
        rim((0,.16,-1),3,.38,.31,steel,M)
        mark('warm',(0,6,2))
        for s in pm:bench(7*s,0,0,-90*s,vi,False)
def house():
    floor(0,25,-10.5,80,59,steel,-30,V)
    floor(-16,8,36,11,10,slate,-30)
    floor(9,17,36,12,10,slate,-30)
    steps(-16,0,55,0,6,8,14,ash,steel)
    steps(-10.5,8,36,-90,5,9,13.5,ash,steel)
    steps(9,17,31,0,6,8,12,ash,steel)
    steps(32,0,58,0,3.67,25,39,ash,steel,True)
    for x,z,s in [(-21,54,-1),(-11,54,1)]:hound(x,z,s)
    for i in range(0 if far else 24):
        a=15*i
        with yaw(a):
            r=51+3*sin(i*8)
            if i not in (0,1,2,3,21,22,23):tree(0,0,r,8+6*(1+sin(4*i)))
    for x,z,h in [(-31,31,21),(-5,44,14),(2,39,9),(23,32,22),(42,33,15),(-44,39,17)]:
        tree(x,0,z,h)
    # broken buttresses under the two landings and the long service incline
    for x,y,z,w in [(-16,8,36,6),(9,17,36,6),(32,13,38,2),(32,20.9,26,2),(32,5.4,50,2)]:
        for j in range(1 if far else 5):
            a=j*72
            with yaw(a,(x,0,z)):
                r=w*.77
                turn((0,0,w*.68),[(-30,r*1.62),(y*.67,r*1.2),(y-(2.12 if x!=32 else 1.27),r*.65)],vary('645969'),R,6)
        if x!=32:
            slab(x,y-.64,z,2*w+.5,.43,10.06,ink,S)
            slab(x,y-.22,z,2*w,.21,10.03,lilac,V)
    if not far:
        for x,z,h in [(-16,48,3.75),(-4,36,12.11),(9,25,20.54)]:
            slab(x,-30,z,4,28.59+h,4,ash,S,True)
            slab(x,h-1.99,z,4.83,.61,4.83,lilac,V)
        for x in (-37,26):
            for j in range(2):tree(x+j*3,25,14,7+2*j)
        for x in (-6,-29,21):
            with at((x,25,1.7 if x==-6 else 2.7 if x==-29 else 9.8)):
                for s in pm:
                    slab(s*3,0,0,.65,5.57,1.5,lilac,V)
                    slab(s*3,0,0,.97,1.15,1.81,slate,S)
                    spire(s*3,5,0,.62,3)
                    lamp(s*3,3,.92,.58)
                arch(0,3.77,0,2.59,2.43,.49,1.33,steel,M,8)
                medallion(0,6.17,.71,.67,steel)
    # uneven basalt fingers up the scarp
    for a,r,t,m in [(0,19,0,18),(90,40,10,14),(180,40,0,18),(270,40,-10,14)]:
        with yaw(a):
            for i in range(m):
                x=t+4.32*(i-m/2+.5)
                if far:
                    if i%2:turn((x,0,r),[(-1,5.41),(21.54+sin(i),4.78)],ash,R,5)
                    continue
                if a==0 and (abs(x-9)<5.6 or abs(x-32)<4.5):continue
                h=22.4+2*sin(7*i+.1*a)
                for j in range(2):
                    w=3.8-j*.77;y=h-j*(5+sin(i))
                    turn((x,0,r+j*2.21),[(-30,w*1.43,w*1.66),(y*.64,w,w*1.36,-.81,.81),(y,w*.87,w,-.71,.11)],vary('585468'),R,6,jag=.41)
    stairhall();library();supper();theatre();wintergarden()
    for x,y,z,w,h,k in [(-16,25,1,3,24,13),(5,25,-19,3,33,16),(33,25,8,3.61,17,14),(33,25,-35,4.3,25,13),(-37,25,-18,2.81,21,13)]:
        turret(x,y,z,w,h,k)
    # stable at grade, one empty stall still lit
    room(-33,.16,37,0,17,11,5.21,ash,ink,6,S)
    floor(-33,.16,37,18,12,ash,-30)
    roof(-33,5.69,37,17,11,4)
    if far:return
    for i in range(4):
        slab(-39+i*4,.16,35,.21,2,5,nut,W,True)
        crate(-38+4*i,.16,32.66,1.16)
    hanging(-33,5.22,39,2.11)
    for x in (-37,-33,-29):lancet(x,1,31.82,1.29,3.02,x==-33)
    for s in pm:
        with yaw(63*s,(-16+s*4.7,0,54)):
            for i in range(7):
                h=4.18-.37*i+.46*sin(i)
                rod((-s*i*.57,0,0),(-s*i*.57,h,0),.09,ink,M)
                rod((-s*i*.57,h,0),(-s*i*.57,h+.51,0),.21,steel,M,.02)
            slab(-s*1.71,.71,0,3.83,.23,.21,ink,M,True)
    for x,z,y in [(-16,36,8),(9,36,17)]:
        for s in pm:
            slab(x+s*4.74,y,z+4.31,.81,2.55,.81,ink,S,True)
            lamp(x+s*4.74,y+2.87,z+4.31,.71)
            slab(x+s*4.74,y+.44,z+4.31,1,.31,1,steel,M)
    for x in (-37,-26,-15,-4,20,26,37):
        slab(x,25,18,1.19,1.97,1.19,ink,S,True)
        lamp(x,27.3,18,.74)
    for s in pm:slab(39*s,25,-10,.84,1.1,57,slate,S,True)
    fence(-14,25,18,44,0,ink)
    for k,p in [('entry',(-16,0,67)),('view',(9,17,37))]:mark(k,p)
    groups((-16,8,36,3),(19,25,14,3),(-23,25,9,4))
parts['house']=[('top_a',(-11,76,-10),11),('top_b',(-13,90,-10),-13),('top_c',(-15,104,-10),15),('light',(21,38,-3),0),('curtain',(12,33.84,-30),0),('curtain',(30,33.84,-30),180)]
routes['house']=[(0,[(-16,67),(-16,36),(9,36),(9,14),(21,14),(21,-29.16),(22.61,-29.16)]),(25,[(0,12),(-29,12),(-29,-11.45),(-31,-11.45)]),(25,[(-6,12),(-6,-27)]),(0,[(32,60),(32,14),(21,14)]),(25,[(-6,6),(-6,-1.5),(-11,-1.5),(-11,-18),(-8,-18),(-8,-2),(-11,-2),(-11,-18),(-8,-18),(-8,-2),(-5.64,-2),(-5.64,-9),(-4,-9)])]
views['house']=dict(hero=((120,109,252),(0,59,0),46),far5000=((1800,900,4577),(0,64,0),832),entry=((-16,1.8,67),(-16,21,23),17),view=((9,18.8,37),(-7,48,-4),13),court=((13,26.8,17),(-8,53,-9),13),landing=((-16,9.8,37),(9,21,30),18),supper=((21,26.8,7),(21,29,-6),15),stage=((21,26.8,-17),(21,29,-31),18),library=((-29,26.8,0),(-29,30,-8),15),hall=((-6,26.8,.4),(-6,31,-11),15),drawing=((-5,56.8,-4),(-3,56,-12),18),glass=((-6,26.8,-24),(-6,30,-32),15),stable=((-33,1.8,42),(-33,2,34),16),return1=((-10,34,-19),(-8,36,-6),15),return2=((-8,42,-2),(-9,45,-13),15),return3=((-9,49,-18),(-9,52,-7),16),attic=((-9,64,-18),(-9,64,-6),15),crown=((-40,98,41),(-11,103,-10),22))
jobs.update(house_top_a=lambda:upper(0),house_top_b=lambda:upper(1),house_top_c=lambda:upper(2),house_light=chandelier,house_curtain=silk,house=house)

route_names={
 'exchange':['Gate to pan','East public stair','Side of stair to cellar market','Round vault','West ramp','North return','Clerks’ attic'],
 'forge':['Gate to crossing','Crossing to hammer lever','Top casting walk','Smithy','Bunks'],
 'house':['Hounds to prompter','Library','Hall to glasshouse','Service incline','Drawing room']}
walk=[];metrics={}
def audit():
    global marks
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector as v
    with open(os.path.join(GAME,'models','qc_'+site+'.glb'),'rb') as f:raw=f.read()
    length=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+length])
    def data(i,typ):
        a=g['accessors'][i];q=g['bufferViews'][a['bufferView']]
        return np.frombuffer(raw,dtype=typ,offset=28+length+q['byteOffset'],count=q['byteLength']//4)
    counts={};marks={};verts=[]
    for node in g['nodes']:
        part=node['name']
        if part.startswith('at_'):
            marks[part[3:]]=node['translation'];continue
        counts[part]=0
        for prim in g['meshes'][node['mesh']]['primitives']:
            ix=data(prim['indices'],'<u4').reshape(-1,3);V=data(prim['attributes']['POSITION'],'<f4').reshape(-1,3)
            assert np.isfinite(V).all() and ix.max()<len(V)
            counts[part]+=len(ix)
            if part=='col':
                assert len(ix)%12==0
                colv=V.tolist();faces=ix.tolist()
            elif part!='far':verts.extend(V)
    print('GLB',site,counts,len(raw),'limits',np.round(np.min(verts,0),2),np.round(np.max(verts,0),2),flush=True)
    metrics[site]=(counts['mesh']+counts.get('det',0),counts['far'],len(raw))
    if site not in routes:
        if site=='exchange_beam':
            assert [p for k,p in marks.items() if k.split('#')[0]=='hook']==[[-19,-.3,0],[19,-.3,0]]
        return
    copies=[site]+[site+'_'+name for name,_,_ in parts[site]]
    close=sum(metrics[c][0] for c in copies)
    distance=sum(metrics[c][1] for c in copies)
    size=sum(metrics[c][2] for c in set(copies))
    print('ASSEMBLY',site,close,distance,size,flush=True)
    assert close<=110000 and distance<=5000 and size<=9000000
    walk.append(f'\nqc_{site}   {close:,} near   {distance:,} far   {size:,} bytes')
    from collections import Counter
    total=Counter(k.split('#')[0] for k in marks)
    assert all(total[k]==n for k,n in dict(entry=1,view=1,act=1,read=1,secret=1,sit=4,stand=10,trade=2).items()) and total['warm']<=8
    for i in range(12):
        t=math.tan(pi/12);r=32.5 if site=='forge' else .001
        k=len(colv)
        for Z,X in ((r,-r*t),(r,r*t),(90,90*t),(90,-90*t)):
            a=i*pi/6;colv.append((X*cos(a)+Z*sin(a),0,Z*cos(a)-X*sin(a)))
        faces.append([k,k+1,k+2,k+3])
    tree=BVHTree.FromPolygons(colv,faces)
    def hit(p,d,t):return tree.ray_cast(v(p),v(d),t)[0]
    def foot(x,y,z):
        q=hit((x,y+.356,z),(0,-1,0),.72)
        return q.y if q is not None else None
    for j,(y,path) in enumerate(routes[site]):
        count=0;mx=0;issues=[];pos=path[0]
        for (a,c),(u,w) in zip(path,path[1:]):
            n=ceil(hypot(u-a,w-c)/.5)
            for i in range(0 if not count else 1,n+1):
                x=a+(u-a)*i/n;z=c+(w-c)*i/n
                f=foot(x,y,z)
                if f is None:issues.append(('floor',x,y,z));break
                mx=max(mx,abs(f-y));count+=1
                if abs(f-y)>.35:issues.append(('step',x,f,z))
                dx=x-pos[0];dz=z-pos[1];dist=hypot(dx,dz)
                if dist:
                    for h in (.47,1.19,1.78):
                        if hit((pos[0],y+h,pos[1]),(dx,f-y,dz),hypot(dist,f-y)+.02) is not None:issues.append(('obstacle',x,f+h,z))
                y=f;pos=x,z
            if issues:break
        print('RAY',site,j,count,'max rise/drop',round(mx,4),'end y',round(y,3),issues[:3] or 'PASS',flush=True)
        walk.append(f'  {route_names[site][j]:<32} {count:>4} samples   max {mx:6.4f} m   end Y {y:6.2f}   '+(str(issues[:3]) if issues else 'PASS'))
        assert not issues,(site,j,issues[:3])
    for key,(x,y,z) in marks.items():
        if key.split('#')[0] not in ('stand','entry','act','trade','secret','sit','read','view'):continue
        f=foot(x,y,z)
        if f is None or abs(y-f)>.1 or hit((x,y+.1,z),(0,1,0),1.78) is not None:raise ValueError(('BAD MARK',key,(x,y,z),f))
    walk.append('  Clear floor and headroom at all gameplay marks. '+str(total['warm'])+' warm marks.')
    print('MARKS',site,marks,flush=True)

def vec(p):return mathutils.Vector((p[0],-p[2],p[1]))
def render():
    old=sys.argv;sys.argv=['preview.py','--']
    m=runpy.run_path(os.path.join(H,'preview.py'));sys.argv=old
    sc=bpy.context.scene;sc.cycles.samples=2 if draft else 3;sc.cycles.max_bounces=2
    sc.render.use_persistent_data=True;sc.render.threads_mode='FIXED';sc.render.threads=8;sc.view_settings.look='AgX - Medium High Contrast'
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    objs=[];lights=[]
    for k,pos in marks.items():
        if not k.startswith('warm'):continue
        bulb=bpy.data.lights.new(k,'POINT');bulb.energy=1350;bulb.color=(1,.56,.25);bulb.shadow_soft_size=.8
        light=bpy.data.objects.new(k,bulb);sc.collection.objects.link(light);light.location=vec(pos)+(mathutils.Vector((0,0,-.91)) if k in ('warm','warm#1') else mathutils.Vector((0,0,-.72)))
        lights.append(light)
    for nm,p,a in [(site,(0,0,0),0)]+[(site+'_'+key,p,a) for key,p,a in parts[site]]:
        bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models','qc_'+nm+'.glb'))
        for o in bpy.context.selected_objects:
            if o.type!='MESH':continue
            part=o.name.split('.')[0]
            if part=='col':o.hide_render=True;continue
            o.rotation_euler.z+=rad(a)
            o.location+=vec(p)
            m['opt'].update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
            for slot in o.material_slots:slot.material=m['material']('surface')
            objs.append((o,part))
    vs=[];fs=[]
    for i in range(12):
        t=math.tan(pi/12);r=32.5 if site=='forge' else .001
        for Z,X in ((r,-r*t),(r,r*t),(9000,9000*t),(9000,-9000*t)):
            a=i*pi/6;vs.append((X*cos(a)+Z*sin(a),-Z*cos(a)+X*sin(a),-.026))
        fs.append(tuple(range(4*i+3,4*i-1,-1)))
    me=bpy.data.meshes.new('ground');me.from_pydata(vs,[],fs)
    g=bpy.data.objects.new('ground',me);sc.collection.objects.link(g)
    mat=bpy.data.materials.new('ground');mat.use_nodes=True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.14,.15,.16,1);g.data.materials.append(mat)
    sc.world=bpy.data.worlds.new('sky');sc.world.use_nodes=True
    sun=bpy.data.lights.new('sun','SUN');sun.angle=.048
    ob=bpy.data.objects.new('sun',sun);sc.collection.objects.link(ob);ob.rotation_euler=(rad(49),0,rad(-39))
    cam=bpy.data.cameras.new('camera');cam.clip_start=.06;cam.clip_end=20000

    shots=views[site].copy()
    if '--allviews' in args:shots.update({k+'_night':v for k,v in shots.items()})
    else:shots={k:v for k,v in shots.items() if k in ('hero','view','court')}
    co=bpy.data.objects.new('camera',cam);sc.collection.objects.link(co);sc.camera=co
    for v,(p,t,lens) in shots.items():
        if '--distant' in args and not v.startswith('far'):continue
        night='night' in v
        for o,part in objs:o.hide_render=('far' in v)!=(part=='far')
        size=(540 if draft else 850) if v.removesuffix('_night') in ('hero','view','court') else 470
        sun.energy=.36 if night else 4;sun.color=(.5,.68,1) if night else (1,.87,.71)
        sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.032,.048,.108,1) if night else (.42,.55,.78,1)
        co.location=vec(p);co.rotation_euler=(vec(t)-vec(p)).to_track_quat('-Z','Y').to_euler();cam.lens=lens
        sc.render.resolution_x=size;sc.render.resolution_y=int(size*.78)
        sc.render.filepath=os.path.join(out,'qc_'+site+'_'+v+'.png')
        bpy.ops.render.render(write_still=True)

def sheet():
    from PIL import ImageDraw,ImageFont
    keys=list(views[site]);cols=3;w=380;h=315
    for suff in ('','_night'):
        im=Image.new('RGB',(w*cols,ceil(len(keys)/cols)*h),'#161927')
        draw=ImageDraw.Draw(im)
        for i,k in enumerate(keys):
            x=i%cols*w;y=i//cols*h
            tile=Image.open(os.path.join(out,'qc_'+site+'_'+k+suff+'.png')).resize((w-6,h-24))
            im.paste(tile,(x+3,y+2));draw.text((x+7,y+h-19),k,fill='#f6dbac')
        im.save(os.path.join(out,site+suff+'.jpg'),quality=94)
def build():
    global b,site,far,rng
    for site,fn in jobs.items():
        if any(not a.startswith('--') for a in args) and site.split('_')[0] not in args:continue
        if '--onlypics' not in args:
            b=B(74)
            far=True;rng=random.Random(63)
            with b.far():fn()
            far=False;rng=random.Random(63);fn()
            # Restrict the expensive edge pass to the larger stock.
            b.solids=[s for s in b.solids if np.min(np.ptp(s[2],axis=0))>.36]
            b.solids.sort(key=lambda s:np.min(np.ptp(s[2],axis=0)),reverse=True)
            b.solids=b.solids[:max(0,min(280 if site=='exchange' else 110 if site=='house' else 460,(94000-count(b.k)-count(b.detv))//36))]
            if site not in routes:b.solids=b.solids[:19]
            b.crisp()
            for mesh in (b.k,b.farv):
                for d in mesh.get('s',[]):
                    if d['u2'][0,0,1]>0:continue
                    x,y,z=d['p'].transpose(2,0,1)
                    stain=.94+.09*np.sin(.17*x+.54*z+.26*y)+.06*np.cos(.84*x-.26*y+.62*z)-.26*np.clip((3-y)/15,0,1)
                    d['c'][...,:3]*=stain[...,None]
            print('STATS',site,count(b.k),count(b.detv),count(b.farv),len(b.col),flush=True)
            b.save('qc_'+site,0 if draft else (10 if site in routes else 3),12,ground=site in routes)
        audit()
        if site in routes and '--render' in args:
            render()
            if '--allviews' in args:sheet()
def report():
    # A single plate, with the complete day and night contact sheets beside it.
    from PIL import ImageDraw,ImageFont
    with open(os.path.join(out,'walk.txt'),'w',encoding='utf-8') as fp:
        fp.write('EXPORTED COLLISION   /   Floor every 0.5 m or less, maximum change 0.35 m\n')
        fp.write('Sweeps above the sampled floor at 0.47 m, 1.19 m and 1.78 m. Flat terrain, dodecagonal pit cut.\n')
        fp.write('\n'.join(walk)+'\n')
    w=532;h=415;pad=12
    im=Image.new('RGB',(3*w+4*pad,2*h+81),'#101722')
    draw=ImageDraw.Draw(im)
    try:font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',23)
    except OSError:font=ImageFont.load_default()
    for j,(name,title,shot) in enumerate([('exchange','The Long Counter','view'),('forge','Hammerhalt','court_night'),('house','The House of Seven Winters','supper')]):
        x=pad+(w+pad)*j
        draw.text((x+6,14),title,font=font,fill='#f0d3a5')
        for i,v in enumerate(('hero',shot)):
            tile=Image.open(os.path.join(out,'qc_'+name+'_'+v+'.png')).resize((w,h),Image.Resampling.LANCZOS)
            im.paste(tile,(x,54+(h+pad)*i))
    im.save(os.path.join(out,'Quarters3.jpg'),quality=96,subsampling=0)
build()
if '--report' in args and all(k in metrics for k in routes):report()


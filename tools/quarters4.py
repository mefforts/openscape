"""Keel / the Drowned Sun / Old Forty. Blender background.
Optional after -- : wrecks temple walker --draft --render --allviews --onlypics
Incremental after a full build: --part=temple_door --shots=door,hero --render --allviews
The helper vocabulary and GLB review harness build on QUARTERS2.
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
S='castle';L='flagstone';R='cliff';P='plaster';W='planks';M='brushed';G='gold';F='fabric';N='snow';T='slate';V='marble'
iv='ebe1c6';cl='bfb69e';dk='353445';cu='46968a';jade='256161';vio='504778';lit='ffbf69';ice='96ebff'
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
def bench(x,y,z,a,c=wood,seats=True):
    with yaw(a,(x,y,z)):
        slab(0,.39,0,3.6,.14,.64,c,W,True)
        for s in pm:
            slab(1.39*s,0,0,.22,.43,.6,dk,M)
            if seats:mark('sit',(.9*s,0,.72))
rust='a45333';iron='34343b';tar='292633';teal='277b79';oak='b68051';salt='d9bd88'
moss='627449';lime='95a48a';deep='325054';clay='b54c33';turq='4cbbb0'
steel='667381';ash='a79d87';orange='dc6329';coal='25212a';rope='b39265'
def paint(p,s,c,l='paint',e=0):box(p,s,c,l,e=e)
def solid(p,s,c,l):box(p,s,c,l,True)
def base(x,z,w,d,h=0,c=rock,l=R):
    slab(x,-30,z,w,h+30,d,c,l,True)
def board(x,y,z,w,d,c=oak,l=W,h=.48):
    slab(x,y-h,z,w,h,d,c,l,True)
    if far:return
    for i in pm:
        box((x,y-h*.7,z+i*(d/2-.07)),(w+.12,h*.58,.21),iron if l!=L else deep,M if l!=L else S)
    if l!=L:
        with b.detail():
            for j in range(int(d/.62)):
                paint((x,y+.009,z-d/2+.32+j*.62),(w-.08,.018,.027),tar)
        for i in pm:
            for j in pm:
                u=x+i*(w/2-.45);v=z+j*(d/2-.45)
                slab(u,-30,v,.68,y+30-h,.68,wood if l==W else steel,l,True)
                beam((u,y-3,v),(u-i*min(w*.45,3),y-.44,v),.42,.43,iron,l)
def rise(x,y,z,w,h,d,a=0,ramp=False):
    with yaw(a,(x,y,z)):
        slope=deg(atan2(h,d));length=hypot(h,d)
        st=site=='temple';c,l=(lime,L) if st else (oak,W) if site=='wrecks' else (ash,'corrugated')
        with at((0,h*.5,-d*.5),(slope,0,0)):
            col((0,-.21,0),(w,.42,length+.075))
            box((0,-.23,0),(w,.46,length),c,l)
            if far:return
            for i in pm:
                box((i*(w/2-.19),.18,0),(.44,.63,length+.1),deep if st else iron,l,True)
                box((i*(w/2-.19),.50,0),(.23,.055,length),turq if st else br,M)
        n=ceil(h/.245)
        for j in range(n):
            if not ramp:
                slab(0,h*(j+1)/n-.38,-d*(j+.5)/n,w-.4,.38,d/n+.01,vary(c),l)
            if not ramp or j%2==0:
                box((0,h*(j+1)/n-.025,-d*j/n if not ramp else -d*(j+1)/n),(w-.55,.055,.075),vary(salt),L if st else M)
        if not st:
            for i in pm:
                u=i*(w/2-.17)
                for f in np.linspace(0,1,ceil(d/3.3)+1):
                    slab(u,h*f,-d*f,.22,1.2,.22,iron,M)
                beam((u,1.14,0),(u,h+1.14,-d),.16,.17,br,M,True)
def rail(x,y,z,length,a=0):
    if far:return
    with yaw(a,(x,y,z)):
        col((0,.57,0),(length,1.14,.27))
        n=ceil(length/3.7)
        for j in range(n+1):
            u=length*(j/n-.5)
            slab(u,0,0,.24,1.24,.24,wood if site=='wrecks' else deep,W if site=='wrecks' else M)
            slab(u,1.13,0,.32,.15,.32,br,M)
            if j and site=='wrecks':sag((u-length/n,1.08,0),(u,1.08,0),.19,.067,rope,W,4)
        if site!='wrecks':
            for h in (.4,1.08):box((0,h,0),(length,.12,.15),ash,M)
def cable(p,q,d=1,r=.065,c=tar):sag(p,q,d,r,c,'leather',6)
def pennant(p,w,h,c):
    x,y,z=p
    for i in range(6):
        u=i/6;v=u+1/6
        def f(t,k):return x+w*t,y-.23*sin(t*5)-h*k*(1-t**3),z+.44*sin(t*8)
        pts=[f(u,0),f(u,1),f(v,1),f(v,0)]
        for a in (pts,pts[::-1]):face(a,vary(c),F)
def mem(k,*ps):
    for p in ps:mark(k,p)
def barrel(x,y,z,r=.52,c=oak):
    with at((x,y,z),k=r):
        form([(0,.85),(.5,.97),(1.36,1),(2.26,.85)],c,W if site!='walker' else M,9)
        for h in (.38,1.78):form([(h,1),(h+.18,1.01)],iron,M,9)
        col((0,1.12,0),(1.8,2.24,1.8))
def crate(x,y,z,s=1):
    with at((x,y,z),k=s):
        solid((0,.5,0),(1,1,1),vary(oak),W)
        for i in pm:box((.38*i,.5,0),(.09,1.045,1.045),iron,M)
        beam((-.37,.12,.519),(.37,.88,.519),.1,.07,salt,W)
def ladder(x,y,z,h,a=0):
    with yaw(a,(x,y,z)):
        for i in pm:beam((.53*i,0,.79),(.53*i,h,0),.11,.14,oak,W)
        for f in np.arange(.24,h,.38):box((0,f,.79*(1-f/h)),(1.13,.08,.11),salt,W)
        col((0,h*.5,.43),(1.2,h,.98))
def jar(x,y,z,c=teal,r=.14):
    turn((x,y,z),[(0,r*.75),(r*1.7,r),(r*2.1,r*.48),(r*3,r*.45),(r*3.2,r*.6)],c,'tile',7)
def awning(x,y,z,w,d,c,a=0):
    with yaw(a,(x,y,z)):
        for i in pm:
            slab(i*(w/2-.12),0,d-.1,.16,3.45,.16,wood,W,True)
        beam((-w/2,3.26,d),(w/2,3.26,d),.14,.16,oak,W)
        for j in range(8):
            u=w*(j/8-.5)
            co=vary(salt if j in (1,6) else c)
            def point(t,k):return u+w*k/8,4.23-.92*t-.38*sin(pi*t)-.2*sin((j+k)*pi/8),d*t
            for t in (0,.5):
                v=[point(t,0),point(t,1),point(t+.5,1),point(t+.5,0)]
                for q in (v,v[::-1]):face(q,co,F)
            slab(u+w/16,point(1,0)[1]-.35,d,w/8,.4,.08,co,F)
def trade(x,y,z,c,a=0):
    with yaw(a,(x,y,z)):
        awning(0,0,-2.5,5.2,3.6,c)
        slab(0,0,0,4.1,.94,.87,wood,W,True)
        slab(0,.9,0,4.4,.15,1.06,oak,W)
        for i in pm:box((1.74*i,.51,.46),(.17,.9,.09),br,M)
        if site!='walker' or x in (-7,5):mark('trade',(0,0,-1.08))
        for j in range(4):jar(-1.6+j*.38,1.05,0,[teal,clay,salt,teal][j],.105+.026*j)
        crate(1.18,1.05,0,.63);crate(1.5,0,-1.56,.76)
        lamp(1.8,2.56,.8,.64)
def room(x,y,z,kind,a=0):
    # rear wall at -5. Entrance to the south, with 3.6 m clear between jambs.
    with yaw(a,(x,y,z)):
        w=site=='wrecks';t=site=='temple'
        main,layer=(wood,W) if w else (lime,S) if t else (steel,'corrugated')
        edge=deep if t else tar
        solid((0,2.6,-5),(12,5.2,.46),main,layer)
        slab(0,5.2,0,12.3,.64,10.7,edge,layer,True)
        slab(0,3.7,5,12,1.5,.5,main,layer,True)
        for s in pm:
            slab(5.8*s,0,0,.48,5.2,10,main,layer,True)
            slab(4*s,0,5,4,3.7,.48,main,layer,True)
            for d in (-1,1):
                slab(4*s,1.48,5+d*.25,2.35,1.22,.07,lit,'paint',e=.69)
                for j in (-1.25,-.4,.4,1.25):slab(4*s+j,1.41,5+d*.32,.12,1.45,.16,edge,M)
                for h in (1.36,2.72):slab(4*s,h,5+d*.32,2.99,.16,.22,edge,M)
            for v in (-4.6,-2,1.3,4.6):
                slab(5.4*s,0,v,.39,5.2,.38,edge,layer)
                beam((5.32*s,3.3,v),(3.57*s,5.16,v),.25,.29,br,M)
                if s>0:box((0,4.94,v),(10.9,.39,.4),edge,layer)
            slab(1.99*s,0,5,.36,3.7,.82,edge,layer,True)
            for h in (.3,2.79,3.42):slab(1.99*s,h,5,.45,.18,.9,br,M)
        box((0,3.75,5),(5.4,.52,1),edge,layer)
        box((0,.034,5.09),(3.8,.067,.9),br,M)
        box((0,.014,-.36),(4.2,.027,7.8),clay if kind in ('court','dig') else teal,F)
        for s in pm:
            box((s*1.9,.033,-.36),(.1,.018,7.65),salt,F)
        rod((0,5.2,0),(0,3.65,0),.075,iron)
        lamp(0,3.58,0,1.04,True)
        # side tables and used crockery
        for s in pm:
            u=3.79*s
            slab(u,.84,.7,1.62,.14,3.55,oak,W)
            col((u,.48,.7),(1.6,.96,3.5))
            for j in pm:slab(u,0,.7+1.36*j,1.3,.84,.2,wood,W)
            for j in range(3):
                jar(u-.29*s,.98,-.5+j*.36,[clay,teal,salt][j],.11)
            box((u,1,1.37),(.83,.04,.58),salt,P)
            lamp(u,1.31,1.96,.5)
            for j in range(3):
                box((s*3.88,1+j*.8,-4.32),(3.29,.12,.79),oak,W)
                for i in range(5):jar(s*3.88-1.12+i*.49,1.06+j*.8,-4.3,rng.choice([rust,teal,salt,br]),rng.uniform(.09,.21))
            if kind=='court':
                slab(.79*s,0,-3.62,.19,2.6,.23,br,M)
                box((.79*s,1.24,-3.28),(.21,.21,.94),oak,W)
            elif kind in ('forge','lathe'):
                loop((s*3.8,3.64,-4.39),.89,.22,.28,br if s>0 else ash,M,14)
                for j in range(6):
                    with at((s*3.8,3.64,-4.39),(0,0,60*j)):box((0,.5,0),(.11,.93,.19),iron,M)
            else:barrel(s*4.68,0,3.63)
        if kind=='lathe':
            slab(0,0,-2.96,4,.99,1.2,iron,M,True)
            rod((-1.69,1.44,-2.96),(1.76,1.44,-2.96),.22,ash,M,n=10)
            for i in pm:
                slab(1.51*i,.94,-2.96,.59,1.11,1.16,orange,M)
                gear((1.51*i,1.51,-2.33),.39,.36,ash,6)
        if kind=='mayor':
            box((0,2.67,-4.47),(3.83,3.25,.24),teal,M)
            for j in range(7):
                box(((j-3)*.47,2.69,-4.29),(.32,2.48-abs(j-3)*.65,.22),och,M)
            slab(0,0,-2.56,3.67,1.09,.99,rust,M,True)
            slab(0,1.07,-2.56,3.88,.19,1.24,oak,W)
            for j in range(4):box((j*.26-.39,1.29,-2.6),(.46,.048,.76),salt,P)
        if kind=='court':
            slab(0,0,-3.7,1.62,.66,1.5,wood,W,True)
            slab(0,.65,-4.23,1.49,2.52,.32,red,F)
            loop((0,3,-4),.84,.14,.16,au,G,16)
        elif kind=='forge':
            slab(0,0,-3.99,3,1.25,1.5,iron,M,True)
            slab(0,1.24,-3.85,2.5,.19,1.18,och,'paint',e=1)
            turn((0,0,-4),[(2.1,1.69),(3.15,.73),(5.25,.62)],rust,M,8)
        else:
            barrel(-.82,0,-3.87,.63);crate(.83,0,-3.82,1.2);crate(.7,1.2,-3.93,.75)

# Keel. Sections run from transom to cutwater. The top wale follows the sheer.
def hull(length,width,H,c,style=0,collision=True):
    stations=[(-.5,.74,.27),(-.35,.97,.08),(-.11,1,0),(.18,.96,.025),(.36,.7,.11),(.46,.32,.25),(.53,.025,.53)]
    if style==2:stations=[(-.51,.19,.56),(-.33,.84,.12),(0,1,0),(.31,.83,.1),(.48,.33,.5),(.55,.04,.89)]
    if style==3:stations=[(-.45,.98,.02),(-.15,1,0),(.23,.99,0),(.43,.81,.15),(.5,.42,.38)]
    sec=[(.1,-1),(.69,-.79),(.94,-.5),(1,-.39),(1.01,-.31),(1,-.06),(1.025,0)]
    if far:sec=[(.23,-1),(.99,-.49),(1,0)]
    def p(i,j,s):
        t,w,h=stations[i];u,v=sec[j]
        return s*width*.5*w*u,H*(h+v*(.55+.45*w)),length*(t-max(t,0)*v*(-.19))
    for s in pm:
        for i in range(len(stations)-1):
            for j in range(len(sec)-1):
                q=[p(i,j,s),p(i,j+1,s),p(i+1,j+1,s),p(i+1,j,s)]
                color=([tar,c] if far else [iron,wood,tar,br,c,salt])[j]
                face(q[::s],color if far else vary(color),W if j<3 else M if j==3 else 'paint')
                if not far and j in (2,5):beam(q[0],q[3],.24,.28,tar if j==2 else br,W)
            if not far:
                beam(p(i,1,s),p(i,5,s),.22,.26,wood,W)
                if i<4:
                    for f in (.23,.67):
                        v=A(p(i,4,s))*(1-f)+A(p(i+1,4,s))*f
                        v[1]+=.123*H
                        with yaw(90*s,(v[0]+s*.07,v[1],v[2])):
                            box((0,0,0),(1.16,1.08,.37),tar,W)
                            box((0,0,.2),(.82,.69,.11),lit if i%2 else iron,'paint',e=.69 if i%2 else 0)
                            box((0,.61,.21),(1.34,.13,.54),oak,W)
            if s==1:
                for j,rev in [(0,-1),(-1,1)]:
                    face([p(i,j,-1),p(i+1,j,-1),p(i+1,j,1),p(i,j,1)][::rev],oak if rev==1 else tar,W)
                if collision:
                    q=p(i,0,s);u=p(i+1,0,s)
                    col((0,(q[1]+p(i,-1,s)[1])*.5,(q[2]+u[2])*.5),(width*.81*stations[i][1],H*(.55+.45*stations[i][1]),abs(q[2]-u[2])))
    for i,s in [(0,-1),(-1,1)]:
        for j in range(len(sec)-1):face([p(i,j,-1),p(i,j,1),p(i,j+1,1),p(i,j+1,-1)][::s],c,W)
    if not far:
        beam(p(-1,0,1),p(-1,-1,1),.4,.62,br,M)
        rod(p(-2,-1,1),(0,H*stations[-1][2]+1,length*.68),.31,oak,W,.13)
def cloth(w,h,c):
    # bellied and torn on its lower edge
    n=6 if far else 15
    def f(i,j):
        u=i/n;t=j/4
        return (u-.5)*w*(1-.21*t),-t*h+(.74*cos(i*2.1)+1.7*(i%6==2))*t**8,2.2*sin(pi*t)*sin(pi*u)+.21*sin(12*u)
    for i in range(n):
        for j in range(4):
            if j==3 and i%9==5:continue
            q=[f(i,j),f(i,j+1),f(i+1,j+1),f(i+1,j)]
            for s in pm:face(q[::s],vary(salt if i in (1,n-2) else c,.81,1.06),F)
        if not far and i%3==1:
            for j in range(4):rod(f(i,j),f(i,j+1),.052,rope,W,n=4)
def mast(h,w,c,has=True):
    rod((0,-2,0),(0,h,0),.56,wood,W,.19,n=5 if far else 9)
    rod((-w*.55,h*.8,0),(w*.55,h*.8,0),.18,oak,W,n=5)
    if has:
        with at((0,.8*h,.03)):cloth(w,h*.46,c)
    if far:return
    turn((0,.84*h,0),[(0,.36),(.6,1.4),(1.25,1.56)],tar,W,10)
    rim((0,.84*h+1.24,0),1.56,.13,.22,br,M,12)
    pennant((0,h,0),5,1.7,c)
    for s in pm:
        cable((0,h,0),(s*.55*w,.8*h,0),.3)
        cable((s*.51*w,h*.8,0),(0,-.32,s*5.1),.85)
        cable((0,.86*h,0),(3.81*s,-.12,0),.4)
        for j in range(5):rod((-.57,1+3*j,0),(-.57,1.2+3*j,0),.12,rope,W,n=4)
def quarters(x,y,z,w,h,d,c):
    slab(x,y,z,w,h,d,c,W,True)
    for v in (0,h):slab(x,y+v,z,w+.67,.32,d+.57,tar,W)
    if far:return
    for s in pm:
        for j in range(int(w/1.4)):
            u=x+1.4*(j-(int(w/1.4)-1)*.5)
            box((u,y+h*.56,z+d*s*.5),(.93,1.43,.14),lit,'paint',e=.79)
            box((u,y+h*.56,z+(d*.5+.09)*s),(.067,1.57,.07),iron,M)
        for j in range(int(d/1.4)):
            box((x+w*.5*s,y+h*.56,z+1.4*(j-(int(d/1.4)-1)*.5)),(.15,1.43,.94),lit,'paint',e=.71)
        for v in (.49,h+.3):box((x,y+v,z+s*(d+.51)*.5),(w+.63,.13,.13),br,M)
def beacon():
    with at((5,17,-25),(0,0,-12)):
        with at((0,0,0),(90,0,0)):
            hull(38,19,12,jade)
        for j in range(3):
            quarters(0,8+j*3,-2,17.6-j*1.48,2.8,10,red if j==1 else jade)
        box((0,17.46,-2),(19,.71,11),br,M)
        for s in pm:
            beam((s*1.9,-15,2),(s*9,8,3),1.1,1.27,tar,W)
            rod((s*8,16,-2),(s*9,23,-2),.27,wood,W,.11)
            if far:continue
            pennant((s*9,23,-2),5,2,red)
            for j in range(6):
                v=3+j*1.16
                box((s*v,-1+3.1*j,3.72),(.27,3,.32),br,M)
            cable((s*9,22,-2),(s*18,-15,7),2,.16,rope)
            cable((s*9,22,-2),(0,25,-2),.8)
        if not far:
            loop((0,1,3),4.65,.55,.69,br,M,24)
            loop((0,1,3.4),3.83,.25,.26,cu,M,24)
            for j in range(12):
                with at((0,1,3),(0,0,j*30)):slab(0,1,0,.28,4.75,.31,oak,W)
            rod((0,1,-.5),(0,1,4),1.5,red,M,.78,n=12)
    with at((9,34,-27)):
        form([(-2,3),(1,4.5),(2,3.4)],tar,M,10)
        form([(2,3.31),(7.3,3.67)],'ffac42','paint',10,e=1)
        form([(7.26,4.48),(7.85,4.61),(9.51,2.36),(10.25,.81),(11.7,.14)],cu,M,10)
        if far:return
        for i in range(10):
            with yaw(i*36):beam((0,1.65,3.4),(0,7.5,3.68),.34,.34,iron,M)
        for h,r in ((1.5,4),(3,3.44),(6.39,3.7),(7.45,4.6),(9.62,2.3)):rim((0,h,0),r,.21,.29,br,M,20)
def capstan():
    form([(0,1.48),(.27,1.45),(.42,.81),(1.35,.64),(1.57,1.04),(1.98,1.08),(2.22,.4)],wood,W,12)
    if far:return
    for i in range(8):
        with yaw(i*45):
            box((0,1.67,1.6),(.19,.19,2.12),br,M)
            rod((0,1.67,2.21),(0,1.67,2.75),.14,tar,W)
    for y in (.24,.63,.83,1,1.54,1.89):rim((0,y,0),1.05 if y>1.5 else .84,.16,.17,rope if .4<y<1.5 else iron,W,16)
def raised():
    with at((0,5.8,0),(0,0,-8)):hull(26,10,5.8,ox,2,False)
    if not far:
        for z in (-7,7):
            rod((0,5,z),(1,9,z),.5,tar,W,.37)
            for s in pm:
                beam((.06*s,.12,z),(s*5,2.06,z),.42,.34,rope,'leather')
                beam((s*5,2.06,z),(s*5,7.45,z),.42,.36,rope,'leather')
                loop((s*5,7.46,z),.51,.14,.34,rust,M,10)
def sail():cloth(18,11,red)
def wrecks():
    base(0,-1,86,75,-.06);base(-14,45,10,16,-.05)
    rise(-14,0,52,6,4,12)
    board(-8,4,33.5,48,13)
    board(8,4,25,16,4)
    board(-23,4,21.5,15,11)
    rise(10,4,23,6,6,12)
    rise(2,4,23,3.8,6,12,ramp=True)
    board(-.5,10,3,45,16)
    board(-15,10,-11,15,12)
    board(5,10,-10,7,10)
    beacon()
    # hull 2, inverted cooper; 3, corsair; 4, stern court
    with at((-23,10,22),(0,-90,180)):hull(31,14,6.1,rust,2,False)
    with at((-15,13,10),(3,90,-12)):
        hull(29,11,8,red)
    with at((-15,9.98,-18),(0,180,0)):hull(32,14,9,sea,3,False)
    with at((-15,15.86,-15),(0,9,0)):mast(18,12,salt)
    with at((-15,12,10)):mast(17.5,18,red,False)
    # sixth through ninth
    for j,(p,r,l,w,h,c,k,m,sc) in enumerate([
        ((31,9,28),(-8,111,8),35,15,10,teal,3,17,och),
        ((-42,10,2),(14,-13,21),42,13,10,ox,2,22,teal),
        ((-27,9,-37),(-11,77,-13),40,11,7,och,1,14,red),
        ((33,10,-31),(14,135,-24),37,16,9,sea,0,21,iv)]):
        with at(p,r):
            hull(l,w,h,c,k)
            with at((0,.1,1),(0,-57 if j in (0,3) else 0,0)):mast(m,15,sc,j!=2)
            quarters(0,1,-.28*l,w*.74,3.1,7,wood)
            if not far:
                if k==0:
                    with yaw(180,(0,0,-.5*l)):
                        box((0,-1.7,.11),(10.6,.69,.51),tar,W)
                        for i in range(-3,4):
                            box((1.31*i,-.44,.12),(1.13,1.33,.28),iron,M)
                            box((1.31*i,-.44,.33),(.78,.93,.15),lit,'paint',e=.69)
                        beam((0,-7,.29),(0,-1.57,.61),.82,1.11,wood,W)
                        for s in pm:
                            beam((s*4.83,-1.48,.38),(.51*s,-5,.38),.33,.36,br,M)
                            beam((s*5.2,1.89,.27),(s*3.44,-4.04,.27),.3,.3,tar,W)
                for s in pm:
                    beam((s*w*.48,.38,-l*.14),(s*w*.46,.47,l*.18),.22,.23,tar,W)
                    for u in range(5):box((s*w*.467,.11,(u-2)*l*.076),(.24,.99,.25),wood,W)
                    for u in range(3):
                        v=(s*(w*.26+u*.44),.41,l*.06*(u+1))
                        box(v,(1.36,1.33,1.87),vary(wood),W)
                        box((v[0],v[1]+.68,v[2]),(.21,.12,1.93),tar,M)
            if j in (1,3):quarters(0,4,-.29*l,w*.61,2.88,6,red)
    # shipyard
    base(34,2,21,34,.09,'63443a','dirt')
    for s in pm:
        base(34+9*s,2,2.4,34,2,iron,R)
        for z in (-5,9):
            slab(34+s*8.2,0,z,.7,18,.7,wood,W,True)
            beam((34+s*10,1,z),(34+s*7.91,14,z),.6,.7,tar,W)
            if s==1:box((34,17,z),(18.5,.87,.85),oak,W)
    if far:
        for x,y,z in [(-23,4,22),(-15,10,-13)]:slab(x,y,z,12,6,10,wood,W)
        return
    room(-23,4,22,'inn');room(-15,10,-12.5,'court')
    with at((-23,4,22)):
        slab(0,0,-2.13,6.8,1.12,.62,red,W,True)
        slab(0,1.08,-2.13,7.18,.16,.91,oak,W)
        for j in range(6):
            x=j-2.5
            jar(x,1.24,-2.14,clay if j%2 else teal)
            if j%2:barrel(x,0,-1,.31)
        for z in (-3,0,3):
            for s in pm:
                beam((s*5.3,2.4,z),(s*2.83,4.77,z),.35,.35,tar,W)
                beam((s*2.92,4.72,z),(0,4.87,z),.34,.31,tar,W)
    with at((-15,10,-12.5)):
        for s in pm:
            slab(s*1.75,1.41,-4.43,.83,3.4,.08,red,F)
            for j in range(3):
                box((1.75*s,1.66+j*.27,-4.37),(.85,.11,.065),br,M)
            beam((0,4.1,-4.2),(s*2.8,4.45,-4.2),.21,.22,br,M)
        box((0,4.19,-4.2),(.18,1.37,.24),br,M)
        for j in range(9):
            with at((0,3,-4.05),(0,0,j*40)):slab(0,.22,0,.11,.6,.15,br,M)
        slab(0,.12,-2.39,3.44,.28,1.14,oak,W)
        slab(0,0,-2.39,3.8,.16,1.5,tar,W,True)
    for x in (-15,5):
        for s in pm:
            u=x+s*5
            beam((x,7,-22),(u+s*4,0,-16),1,1,oak,W,True)
    for z in (-5,9):
        for s in pm:
            x=34+s*5
            loop((x,16,z),.77,.27,.32,br,M,12)
            rod((x,16,z),(x,9.33,z),.12,rope,W)
            beam((34+s*8.2,13,z),(34+s*5,17,z),.47,.49,tar,W)
    for j in range(48):
        x=rng.uniform(27,41);z=rng.uniform(-13,17)
        turn((x,.09,z),[(0,.21),(.089,.19)],rng.choice([br,au,cu]),G,6)
    for x,z in [(-39,30),(-34,15),(-43,-24),(8,-31),(23,-22),(42,-37),(41,35),(20,36),(-5,-26),(-34,-34)]:
        for j in range(7):
            p=(x+rng.uniform(-5,5),.4,z+rng.uniform(-4,4));h=rng.uniform(1.7,7.4)
            b.rock(p,(rng.uniform(2,5),h,3.5),'basalt',vary('515462'),2,rough=.5)
            col((p[0],h*.39,p[2]),(4,h*.87,4))
    # boarding nets, safety lines and the tally
    for x in (-36,21):
        with yaw(26 if x<0 else -18,(x,1,-9)):
            for j in range(10):
                rod((j*.61,0,0),(j*.61,10,-3),.047,rope,W,n=4)
            for j in range(17):
                rod((0,j*.61,-.183*j),(5.5,j*.61,-.183*j),.051,rope,W,n=4)
    for x,y,z,w,a in [(-25,4,39.8,13,0),(2,4,39.8,26,0),(-13,10,10.8,19,0),(17,10,10.8,9,0),(-22.8,10,3,15,90),(21.8,10,3,15,90),(1.72,10,-10,10,90),(8.28,10,-10,10,90)]:
        rail(x,y,z,w,a)
    trade(-8,4,30.4,teal);trade(-2,4,30.4,red)
    for x in (-8,-2):
        box((x,6.38,27.6),(4.65,4.75,.5),wood,W,True)
        box((x,6.4,27.89),(3.82,2.12,.15),tar,W)
        for u in (-1,0,1):box((x+u,6.4,28),(.85,1.46,.13),lit,'paint',e=.61)
    for x in (-20,-8,14):
        for z in (37,):barrel(x,4,z)
    for x in (-19,-10,15):
        for j in range(3):crate(x+j*1.42,10,-3,1.24)
    bench(-27,4,30,90);bench(-14,10,8,180)
    ladder(-29.4,4,27.4,6.9)
    for j in range(3):
        x=-5+j*2
        slab(x,10,-3,1.3,.92,1.3,tar,W,True)
        turn((x,10.9,-3),[(0,.43),(.49,.67),(1.51,.29),(2,.51),(2.6,.12)],(br,cu,rust)[j],M,7)
        with at((x,12.79,-2.73)):
            # three recurved sea-bird prows
            C=(br,cu,rust)[j]
            beam((0,-.23,-.34),(0,.62,.24),.49,.62,C,M)
            beam((0,.63,.25),(0,.42,1.09),.42,.39,au,M)
            beam((0,.41,1.01),(0,.09,.98),.23,.24,tar,W)
            for s in pm:
                rod((s*.2,.64,.28),(s*.37,.64,.28),.13,tar,M,n=7)
                for k in range(3):
                    beam((s*.22,-1.22,-.28),(s*(.8-.13*k),.35+j*.22-k*.23,-.82-.35*k),.23,.39,br if k==0 else C,M)
            if j==1:loop((0,.62,-.41),.71,.14,.21,au,M,16)
    for x,z in [(-24,28),(-11,29),(6,27),(14,9),(-18,-6),(4,-13)]:
        y=4 if z>20 else 10
        slab(x,y,z,.19,3.4,.19,wood,W,True);lamp(x,y+3.57,z,.85,x in (6,14))
    cable((-15,29,10),(8,33,-26),3,.14);cable((8,33,-26),(30,24,-29),3,.11)
    cable((-15,29,10),(-40,26,4),3,.12)
    for j in range(8):
        t=(j+1)/10;box((-15-25*t,28-3*t-12*t*(1-t),10-6*t),(1.41,2,.12),rng.choice([teal,salt,rust]),F)
    # Broken stays, iron repairs and the salvage lamp row
    for x,z in [(-23,27.63),(-15,-6.93)]:
        y=4 if z>0 else 10
        with at((x,y,z)):
            for s in pm:
                for j in range(3):
                    box((s*2.38,1+j,0),(.69,.2,.14),rust,M)
                    with b.detail():
                        for u in pm:rod((s*2.38+.21*u,1+j,.07),(s*2.38+.21*u,1+j,.15),.069,br,M,n=6)
                lamp(s*2.83,3.36,.23,.72)
            for j in range(4):box(((j-1.5)*.67,4.51,0),(.4,.77-.1*j,.25),br,M)
            loop((0,4.55,0),1.26,.19,.34,cu,M,12)
    for s in pm:
        rod((10+3.51*s,9.8,11),(10+3.51*s,14,11),.24,oak,W)
        rod((10+3.51*s,13.65,11),(10+3.51*s,14.32,11),.29,br)
        cable((10+3.51*s,14,11),(10+3.51*s,8,23),1,.09,rope)
        slab(10+3.51*s,4,23,.38,4,.38,wood,W,True)
        lamp(10+3.51*s,8.35,23,.77)
    for x,z in [(-31,34),(15,35),(20,-2),(-20,4)]:
        y=4 if z>10 else 10
        for j in range(3):rim((x,y+.1+.13*j,z),.78,.126,.143,rope,W,12)
        box((x,y+.17,z),(.36,.68,.38),tar,W,True)
    for i in range(4):
        x=-29+i*3.4
        beam((x,3.91,39.64),(x,.2,42.32),.43,.41,wood,W)
    for i in range(5):
        x=25+i*4.3
        lamp(x,15.88,9,.91)
        rod((x,16.12,9),(x,17,9),.061,iron)
    # distillery under the north lip of the dock
    turn((15,0,2),[(0,1),(.76,1.43),(1.78,.93),(2.28,.29),(3.44,.28)],br,M,14)
    col((15,1,2),(2.54,2,2.54))
    rod((15,3.4,2),(17,2,2),.17,cu);barrel(17,0,2,.78)
    for i in range(5):rim((17,1.74+.13*i,2),.45,.1,.11,br,M,10)
    col((18,10.94,4),(2.46,1.88,2.46))
    mem('entry',(-14,0,64));mem('view',(10,10,9));mem('secret',(16,0,4))
    mem('act',(18,10,7));mem('read',(-15,10,-14))
    mem('stand',(-18,4,31),(-16,4,32),(-17,4,33),(3,4,35),(5,4,35),(4,4,37),(-11,10,2),(-9,10,1),(12,10,5),(14,10,4))

# Review the actual exported meshes, including their detail and moving pieces.
def count(k):return sum(len(d['p']) for q in k.values() for d in q)
def vec(p):return mathutils.Vector((p[0],-p[2],p[1]))
def render():
    old=sys.argv;sys.argv=['preview.py','--']
    m=runpy.run_path(os.path.join(H,'preview.py'));sys.argv=old
    sc=bpy.context.scene;sc.cycles.samples=2 if draft else 3;sc.cycles.max_bounces=2
    sc.render.threads_mode='FIXED';sc.render.threads=8;sc.view_settings.look='AgX - Medium High Contrast'
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    objs=[];lights=[]
    for k,pos in marks.items():
        if not k.startswith('warm'):continue
        bulb=bpy.data.lights.new(k,'POINT');bulb.energy=1350;bulb.color=(1,.56,.25);bulb.shadow_soft_size=.8
        light=bpy.data.objects.new(k,bulb);sc.collection.objects.link(light);light.location=vec(pos)+(mathutils.Vector((0,0,-.91)) if k in ('warm','warm#1') else mathutils.Vector((0,0,-.72)))
        lights.append(light)
    if site=='temple':
        beamlight=bpy.data.lights.new('well','SPOT');beamlight.energy=8400;beamlight.spot_size=.43;beamlight.spot_blend=.6;beamlight.color=(1,.82,.47)
        lo=bpy.data.objects.new('well',beamlight);sc.collection.objects.link(lo);lo.location=vec((0,19,-8));lo.rotation_euler=(vec((0,12,-13))-lo.location).to_track_quat('-Z','Y').to_euler()
    for nm,p in [(site,(0,0,0))]+extras.get(site,[]):
        bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models','qd_'+nm+'.glb'))
        for o in bpy.context.selected_objects:
            if o.type!='MESH':continue
            part=o.name.split('.')[0]
            if part=='col':o.hide_render=True;continue
            o.location+=vec(p)
            m['opt'].update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
            for slot in o.material_slots:slot.material=m['material']('surface')
            objs.append((o,part))
    bpy.ops.mesh.primitive_plane_add(size=20000,location=(0,0,-.012))
    g=bpy.context.object;mat=bpy.data.materials.new('ground');mat.use_nodes=True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=dict(wrecks=(.35,.235,.14,1),temple=(.084,.118,.061,1),walker=(.36,.114,.052,1))[site];g.data.materials.append(mat)
    sc.world=bpy.data.worlds.new('sky');sc.world.use_nodes=True
    sun=bpy.data.lights.new('sun','SUN');sun.angle=.048
    ob=bpy.data.objects.new('sun',sun);sc.collection.objects.link(ob);ob.rotation_euler=(rad(49),0,rad(-39))
    cam=bpy.data.cameras.new('camera');cam.clip_start=.06;cam.clip_end=20000
    co=bpy.data.objects.new('camera',cam);sc.collection.objects.link(co);sc.camera=co
    shots=views(site)
    if '--allviews' in args:shots={k+s:v for k,v in shots.items() for s in ('','_night')}
    elif '--review' not in args:shots={k:v for k,v in shots.items() if k in ('hero','view','entry')}
    selected=next((arg[8:].split(',') for arg in args if arg.startswith('--shots=')),None)
    for v,(p,t,lens) in shots.items():
        if selected and v.removesuffix('_night') not in selected:continue
        night='night' in v
        for o,part in objs:o.hide_render=('far' in v)!=(part=='far')
        sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.053,.084,.19,1) if night else (.42,.55,.78,1)
        sun.energy= .65 if night else 4;sun.color=(.5,.68,1) if night else (1,.87,.71)
        size=564 if draft else (1056 if v=='hero' else 480)
        co.location=vec(p);co.rotation_euler=(vec(t)-vec(p)).to_track_quat('-Z','Y').to_euler();cam.lens=lens
        sc.render.resolution_x=size;sc.render.resolution_y=int(size*.78)
        sc.render.filepath=os.path.join(out,'qd_'+site+'_'+v+'.png')
        bpy.ops.render.render(write_still=True)
    contact(shots)
def contact(shots):
    from PIL import ImageDraw
    w,h=(316,246) if len(shots)>10 else (404,315)
    im=Image.new('RGB',(3*(w+4),ceil(len(shots)/3)*(h+21)),'#101520')
    dr=ImageDraw.Draw(im)
    for i,k in enumerate(shots):
        x=i%3*(w+4);y=i//3*(h+21)
        with Image.open(os.path.join(out,'qd_'+site+'_'+k+'.png')) as f:im.paste(f.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y))
        dr.text((x+3,y+h+2),k,fill='#ffdc9f')
    im.save(os.path.join(out,site+'_sheet.png'))

def audit():
    global marks
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector as v
    with open(os.path.join(GAME,'models','qd_'+site+'.glb'),'rb') as f:raw=f.read()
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
    print('GLB',site,counts,'limits',np.round(np.min(verts,0),2),np.round(np.max(verts,0),2),flush=True)
    if site not in routes:return
    from collections import Counter
    total=Counter(k.split('#')[0] for k in marks)
    assert all(total[k]==n for k,n in dict(entry=1,view=1,act=1,read=1,secret=1,sit=4,stand=10,trade=2).items()) and total['warm']<=8
    if site in routes:
        k=len(colv);colv.extend([(-80,0,-80),(-80,0,80),(80,0,80),(80,0,-80)]);faces.append([k,k+1,k+2,k+3])
    # Use the actual moving collision at the arrival stop. The upper walk
    # starts on its own copy of the BVH with the cage at the top.
    def scene(high=False,closed=False):
        verts=colv[:];polys=faces[:]
        for nm,pos in extras[site]:
            shift=A(pos,dtype=float)
            if nm.endswith('_lift') and high:shift[1]+=26
            if nm.endswith('_door') and not closed:shift[1]-=5
            with open(os.path.join(GAME,'models','qd_'+nm+'.glb'),'rb') as stream:buf=stream.read()
            size=struct.unpack_from('<I',buf,12)[0]
            gl=json.loads(buf[20:20+size])
            def values(i,fmt):
                view=gl['bufferViews'][gl['accessors'][i]['bufferView']]
                return np.frombuffer(buf,dtype=fmt,offset=28+size+view['byteOffset'],count=view['byteLength']//4)
            for n in gl['nodes']:
                if n['name']!='col':continue
                for p in gl['meshes'][n['mesh']]['primitives']:
                    polys.extend((values(p['indices'],'<u4').reshape(-1,3)+len(verts)).tolist())
                    verts.extend((values(p['attributes']['POSITION'],'<f4').reshape(-1,3)+shift).tolist())
        return BVHTree.FromPolygons(verts,polys)
    low=scene()
    high=scene(True) if site=='walker' else low
    tree=low
    def hit(p,d,t):return tree.ray_cast(v(p),v(d),t)[0]
    def foot(x,y,z):
        q=hit((x,y+.356,z),(0,-1,0),.72)
        return q.y if q is not None else None
    if site=='temple':
        tree=scene(closed=True)
        assert hit((31,4,35),(0,0,1),3) is not None
        tree=low
        assert hit((31,4,35),(0,0,1),3) is None
        print('DOOR solid closed / clear when lowered PASS')
    if site=='walker':
        for x in (-11,-10,-9):
            for z in (17,18,19):
                assert hit((x,15.1,z),(0,1,0),25.5) is None
        print('LIFT overhead 9 vertical rays PASS')
    failed=[]
    for j,(y,path) in enumerate(routes[site]):
        tree=high if y==36 else low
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
        failed.extend(issues)
    for key,(x,y,z) in marks.items():
        if key.split('#')[0] not in ('stand','entry','act','trade','secret','sit','read','view','lift_low','lift_high'):continue
        tree=high if y==36 else low
        f=foot(x,y,z)
        if f is None or abs(y-f)>.1 or hit((x,y+.1,z),(0,1,0),1.78) is not None:
            print('BAD MARK',key,(x,y,z),f)
            failed.append((key,x,y,z))
    for key,pos in marks.items():print('  at_'+key.ljust(16),*(round(a,3) for a in pos))
    assert not failed,failed[:3]
    print('MARKS',site,dict(total),'PASS',flush=True)
routes={'wrecks':[(0,[(-14,64),(-14,34),(10,34),(10,28),(10,4),(0,4),(-15,4),(-15,-14)]),(4,[(-23,34),(-23,21.85),(-22,21.85),(-22,20.7)]),(4,[(2,34),(2,6),(5,6),(5,-13)]),(10,[(10,7),(18,7)])]}
routes['wrecks'].append((0,[(12,18),(12,4),(16,4)]))
def views(site):
    y=dict(wrecks=16,temple=32,walker=23)[site]
    q=dict(hero=((119,114,251),(0,y,0),70 if site=='temple' else 78),far5000=((1520,51,4763),(0,y,0),1170))
    if site=='wrecks':
        q.update(entry=((-14,1.7,64),(-14,9,25),22),view=((10,11.68,9),(5,23,-22),17),
            yard=((21,13.4,14),(34,8,2),18),court=((-15,11.7,-7.3),(-15,12,-14),16),
            inn=((-23,5.7,26.9),(-23,6,21),16),stalls=((7,5.7,35),(-5,6,30),18),
            high=((-14,11.7,3),(6,23,-19),18),prows=((-2,11.69,2),(-3,12.39,-3),18),
            still=((12,1.69,6),(16,1.72,2),21),capstan=((13,11.69,8),(18,11.64,4),20))
    if site=='temple':
        q.update(entry=((-12,1.68,65),(-12,13,34),18),view=((0,4.68,31),(1,26,-4),13),
           court=((-37,2.23,47),(-37,4,18),18),upper=((-14,10.68,9),(1,14,0),16),
           vault=((0,10.68,-1),(0,14,-13),19),dig=((30,4.68,23),(30,5,18),15),
            pool=((15,4.68,32),(4,4,42),20),door=((31,4.68,30),(31,5.14,37),19),
            summit=((-46,49,24),(0,36,-18),24),arcade=((12,4.68,30),(30,6,27),23))
    if site=='walker':
        q.update(entry=((8,1.68,67),(9,15,28),19),view=((2,11.68,30),(1,21,9),17),
            street=((8,6.68,43),(5,21,12),17),forge=((-28,11.68,19.86),(-28,12,15),16),
            lathe=((34,11.68,-5.08),(34,12,-11),16),market=((-10,11.68,7),(0,13,-4),19),
            pit=((4,39,5),(5,38,-7),17),bridge=((-10,37.68,-19.1),(-10,38,-24),16),
            lift=((-10,11.68,25),(-10,12.48,18),17),crank=((4,11.68,10),(1,11.6,5),21))
    return q

extras={}
def build():
    global site,b,far,rng
    selected=next((arg[7:] for arg in args if arg.startswith('--part=')),None)
    for site,fn,parts in jobs:
        if any(not a.startswith('--') for a in args) and site not in args:continue
        extras[site]=[(site+'_'+n,p) for n,p,_ in parts]
        total=np.zeros(3,int)
        for nm,f in [(site+'_'+n,f) for n,p,f in parts]+[(site,fn)]:
            if '--onlypics' in args or (selected and nm!=selected):continue
            b=B(41)
            far=True;rng=random.Random(64)
            with b.far():f()
            far=False;rng=random.Random(72);f()
            for key,p in extras[site]:
                if nm==site:b.mark(key[len(site)+1:],p)
            b.solids.sort(key=lambda s:np.min(np.ptp(s[2],axis=0)),reverse=True)
            b.solids=b.solids[:min(315,max(0,(78000-count(b.k)-count(b.detv))//34))]
            if not draft:b.crisp()
            if nm=='wrecks_raise':
                bottom=min(d['p'][...,1].min() for d in b.k['s'])
                for m in (b.k,b.farv):
                    for d in m['s']:d['p'][...,1]-=bottom
            for mesh in (b.k,b.detv,b.farv):
                for d in mesh.get('s',[]):
                    if d['u2'][0,0,1]>0:continue
                    x,y,z=d['p'].transpose(2,0,1)
                    patina=.92+.1*np.sin(x*.39+y*.28+z*.24)+.075*np.sin(.82*x-.42*y+.78*z)-.19*np.clip((3-y)/6,0,1)
                    d['c'][...,:3]*=patina[...,None]
            print('STATS',nm,count(b.k),count(b.detv),count(b.farv),len(b.col),flush=True)
            b.save('qd_'+nm,0 if draft else (10 if nm==site else 2),10)
            total+=count(b.k)+count(b.detv),count(b.farv),os.path.getsize(os.path.join(GAME,'models','qd_'+nm+'.glb'))
        if '--onlypics' in args or selected:
            total[:]=0
            for nm in [site]+[key for key,_ in extras[site]]:
                filename=os.path.join(GAME,'models','qd_'+nm+'.glb')
                with open(filename,'rb') as f:
                    head=f.read(20)
                    g=json.loads(f.read(struct.unpack_from('<I',head,12)[0]))
                counts=[0,0,os.stat(filename).st_size]
                for obj in g['nodes']:
                    name=obj['name']
                    if name not in ('mesh','det','far'):continue
                    counts[int(name=='far')]+=sum(g['accessors'][p['indices']]['count']//3 for p in g['meshes'][obj['mesh']]['primitives'])
                total+=counts
                print('FILE',nm,*counts)
        print('TOTAL',site,total,flush=True)
        if not draft:
            assert total[0]<=110000 and total[1]<=5000 and total[2]<=9000000
        audit()
        if '--render' in args:render()

jobs=[('wrecks',wrecks,[('capstan',(18,10,4),capstan),('raise',(34,2,2),raised),('sail',(-15,26,10.1),sail)])]

# The Drowned Sun. Stone rolls, a fluted retaining face and the breach.
def disc(k):
    r=(4.14,2.73,1.04)[k];w=(1.27,1.33,1.66)[k]
    if k==2:rod((0,0,-.26),(0,0,.41),1.94,br,M,n=12 if far else 28)
    else:loop((0,0,0),r,w,.56,deep if k==0 else lime,L,12 if far else 40)
    if far:return
    for t in pm:loop((0,0,.33),r+t*(w/2-.09),.13,.21,br if t>0 else turq,M,36)
    n=(24,15,8)[k]
    for j in range(n):
        with at((0,0,.41),(0,0,j*360/n)):
            if k==2:slab(0,.59,0,.32,.94,.29,turq if j==0 else au,'tile' if j==0 else G,t=.41)
            else:
                slab(0,r-.4,0,.43,.84,.19,turq if j==0 else br,M,t=.71)
                if j%3==0:rod((0,r,.12),(0,r,.25),.14,au,G,n=7)
    if k==2:rod((0,0,0),(0,0,.84),.64,lit,G,.38,n=16,e=.74)
def door():
    with yaw(180):doorface()
def doorface():
    box((0,2.45,0),(4.1,4.88,.71),lime,S,True)
    if far:return
    for i in pm:
        slab(1.66*i,0,.38,.23,4.8,.12,deep,L)
    loop((0,2.45,.43),1.4,.18,.16,turq,M,16)
    script(0,2.45,.46,3)
def script(x,y,z,n):
    for j in range(n):
        with at((x+(j-(n-1)/2)*.68,y,z)):
            box((0,0,.035),(.58,1.09,.085),deep,L)
            h=(j*17+n)%4
            for i in range(h+1):box((-.05,.39-.15*i,.1),(.28,.068,.072),turq,'tile')
            rod((.09,-.28,.11),(.09,-.28,.18),.13,au,G,n=7)
def channels(water):
    for s in pm:
        for v in pm:
            last=None
            for j in range(10):
                x=32.01-2.45*j;z=28.02-j*2.1;h=5.5*(j+1)
                p=(s*x,h+.51,-21+v*z)
                for q in [(s*x,h-5.05,-21+v*z),p]:
                    if last is not None:
                        a=A(last);u=A(q);d=u-a
                        with at((a+u)/2,(-deg(atan2(d[1],hypot(d[0],d[2]))),deg(atan2(-s*2.45,-v*2.1)),0)):
                            r=np.linalg.norm(d)
                            if water:
                                box((0,0,0),(1.22,.14,r+.14),'89ede1','glassdark',glass=True)
                            else:
                                box((0,-.27,0),(1.89,.37,r+.22),deep,L)
                                if not far:
                                    for t in pm:box((t*.83,.04,0),(.37,.44,r+.28),lime,L)
                    last=q
def frond(x,y,z,size=1,n=7):
    for i in range(n):
        with yaw(i*137.5,(x,y,z)):
            h=size*rng.uniform(.6,1.32)
            q=[(0,0,0),(-.17*h,.73*h,.36*h),(0,.84*h,.53*h),(.17*h,.73*h,.36*h),(0,.51*h,h)]
            c=rng.choice(['628443','3b643b','8f9e3b','25573c'])
            for tri in ((0,1,2),(0,2,3),(1,4,2),(2,4,3)):
                for s in pm:face([q[j] for j in tri[::s]],vary(c),'jungle')
def root(points,c='634938',n=8):
    b.loft([(p[:3],p[3],p[3]*.86) for p in points],'junglebark',c,n,False)
def banyan():
    spine=[(14,.4,17,1.5),(11,6,11,3.4),(8,14,6,4.8),(10,26,1,4.3),(5,35,-4,4),(6,45,-9,3.9),(3,55,-15,4.7),(6,64,-18,2.9),(12,70,-21,1.5),(13,74,-22,.32)]
    root(spine,n=10)
    for p,q in [((5,59,-17),(-15,68,-18)),((6,63,-18),(20,68,-6)),((6,62,-18),(23,73,-26)),((4,56,-15),(-5,63,-27)),((7,63,-17),(8,72,-12))]:
        x,y,z=p;u,v,w=q
        root([(*p,2.16),((x+u)/2,y+1,(z+w)/2,1.71),(u,v-1,w,1.25),(u+1,v+1,w,.56)])
        for j in range(3 if far else 9):
            h=rng.uniform(1.6,3.1)
            pos=(u+rng.uniform(-6,6),v+rng.uniform(-.8,2.6),w+rng.uniform(-4,4))
            b.rock(pos,(rng.uniform(5,9),h,rng.uniform(4,7)),'jungle',vary(rng.choice(['497340','304f35','728437'])),1 if far else 2,rough=.57,flat=.24)
            if not far:
                for i in range(2):
                    a=rng.uniform(0,tau)
                    frond(pos[0]+4*cos(a),pos[1]+h*.26,pos[2]+3*sin(a),2.34,4)
                for i in range(2):
                    X,Y,Z=pos;X+=rng.uniform(-3,3);Z+=rng.uniform(-2,2)
                    rod((X,Y,Z),(X+.26,Y-rng.uniform(3,14),Z),.123,moss,'jungle',.04,n=4)
    if far:return
    for i in range(11):
        t=i*.571
        root([(x+r*.86*cos(t+y*.084),y,z+r*.77*sin(t+y*.084),r*rng.uniform(.13,.37)) for x,y,z,r in spine],rng.choice(['574435','795b3c','4b4237','695c3d']),7)
    for x in (-25,25,31,-29):
        q=1 if x>0 else -1
        root([(4,56,-16,2),(x*.4,43,-12,1.81),(x*.5,32,-6,1.42),(x*.81,18,-1,1.32),(x,8,4,1.23),(x+q*5,1,12,.57)])
def sentinel(x,y,z,h):
    with at((x,y,z),k=(1,h/16,1)):
        slab(0,0,0,9.5,14,7,lime,S,True,t=.78)
        slab(0,13,0,10.2,2.06,7.92,deep,L,t=.87)
        slab(0,15,0,8.8,1,6.55,lime,S)
        if far:return
        for a in (0,180):
            with yaw(a):
                slab(0,4.8,3.36,7.11,7.96,1.38,deep,S,t=.93)
                for s in pm:
                    with at((s*1.7,10.8,4.11),(0,0,s*16)):
                        slab(0,0,0,3.95,1.59,1.49,lime,S)
                        slab(0,-.46,0,2.29,.39,.89,turq,'tile',e=.21)
                    slab(s*2.4,5.4,4.11,1.46,4.42,1.33,lime,S,t=1.32)
                    slab(s*1.2,5.94,4.11,.5,2.14,.92,br,M)
                    slab(4.11*s,.11,3.24,1.36,12.77,1.12,lime,S,t=.67)
                slab(0,7.14,4.45,1.33,4.22,1.38,lime,L,t=.67)
                loop((0,12.8,4.5),.91,.24,.41,br,M,12)
                script(0,4.45,4.08,7)
                for i in range(3):slab(0,.95*i,3.62,8.4-i*.41,.84,1.04,lime,S)
        for i in range(6):frond(rng.uniform(-3,3),15.92,rng.uniform(-3,3),1.78)


def pyramid():
    base(0,-21,62,54,9,deep,S)
    base(0,8.5,46,5,9,lime,S)
    for j in range(10):
        y=j*5.5;w=31-2.45*j;d=27-2.1*j;z=-21+d
        # voids are built in, including the light well
        if j<4:
            if j>=1:
                slab(0,y,-21-d/2+3.5,2*w,5.5,d+7,deep,S,True)
                for s in pm:
                    size=w-6.75
                    slab(s*(w+6.75)/2,y,(z-14)/2,size,5.5,z+14,lime,S,True)
                if j<3:
                    if j==2:slab(0,15.7,z-1,13.5,2.15,2,lime,S,True)
        else:
            # continuous slit above the sanctuary and a widening fault to the east
            cut=4.35+sin(j*2)*1.44
            for a,u in ((-w,-1.9),(1.9,cut),(cut+2.32,w)):
                if u>a:slab((a+u)/2,y,-21,u-a,5.5,2*d,vary(lime),S,True)
            if z>-10:
                slab(0,y,-21-(d-11)/2,3.82,5.5,d+11,deep,L,True)
                if z>-6:slab(0,y,(z-6)/2,3.82,5.5,z+6,lime,L,True)
            else:slab(0,y,-21,3.82,5.5,2*d,lime,S,True)
        for s in pm:
            for a in (0,90):
                with yaw(a,(0,0,-21)):
                    D,Wd=(d,w) if not a else (w,d)
                    length=2*Wd
                    if far:
                        if not a and j in (1,2,3) and s==1:continue
                        box((0,y+5,s*D),(length,.89,1.33),deep,L)
                        continue
                    start=-Wd;end=Wd
                    if not a and s>0 and j in (1,2,3):end=-6.73
                    if not a and s>0 and j in (6,7,8):end=-1.9
                    def course(x1,x2):
                        m=ceil((x2-x1)/5.1)
                        for i in range(m):
                            h=(x2-x1)/m;u=x1+(i+.5)*h
                            box((u,y+2.28,s*(D-.08)),(h-.032,4.46,rng.uniform(.37,1.18)),vary(lime,.7,1.08),S,t=.91)
                            if i%2==0:box((u,y+4.43,s*(D+.21)),(h,.48,1.08),vary(moss), 'mossrock')
                        for v,th,c,off in [(4.74,.55,deep,.16),(5.23,.52,lime,.39),(4.79,.16,teal,.91)]:
                            box(((x1+x2)*.5,y+v,s*(D+off)),(x2-x1+.18,th,1.42 if c!=teal else .12),c,L)
                    course(start,end)
                    if end<0:course(-end,Wd)
    if not far:
        for s in pm:
            for z in (-11,-6,-1,4):
                x=s*6.29
                slab(x,9,z,1.12,10.61,1.36,deep,L,True)
                for y in (9,10,17,18.8):slab(x,y,z,1.54,.56,1.62,br if y==17 else lime,L)
            for i in range(4):
                slab(s*(6.18-i*.41),14.6+i*.88,3.5,1.68,1.11,2.8,lime,S,True)
            for z in (-3,1,5,9):slab(s*3,9,z,.19,.037,3.99,turq,'tile')
        for z in (-11,-6,-1,4):box((0,19.6,z),(13.6,1.08,1.53),deep,L,True)
        for z in (-12,1):box((0,20.18,z),(13.5,1.1,4 if z<0 else 13),lime,S,True)
        for s in pm:box((s*4.47,20.18,-8),(5.4,1.1,5),lime,S,True)
        rod((0,14.2,-14),(0,14.2,-13.6),5.14,tar,L,n=36)
        for i in range(28):
            with at((0,14.2,-13.41),(0,0,i*360/28)):
                slab(0,4.95,0,.88,.7,.69,vary(lime),L,t=1.19)
        for x in pm:
            for z in (-10,0):
                turn((x*4.6,9,z),[(0,.72),(1.3,.31),(1.66,.81)],deep,S,9)
                lamp(x*4.6,11.03,z,.93,z==-10)
        turn((0,9,-6.8),[(0,.92),(.3,.81),(1.09,.53),(1.33,.98)],deep,S,10)
        rim((0,10.27,-6.8),.71,.26,.15,au,G,20)
        col((0,9.72,-6.8),(1.6,1.42,1.6))
        rim((0,9.065,-6.8),3.7,.23,.09,br,M,32)
        # luminous dust in the well
        for i in range(50):
            x=rng.uniform(-1.4,1.4);z=rng.uniform(-9.9,-7.5);y=rng.uniform(9.4,21)
            box((x,y,z),(.044,.087,.046),lit,'paint',e=1.31)
        for j in range(1,9):
            # Mortise blocks under the lower lips, spilling creepers and blind ends
            x=31-2.45*j;z=6-2.1*j
            for s in pm:
                for i in range(3):
                    u=s*(x-1.55-i*2.4)
                    if j<4 and abs(u)<7:continue
                    box((u,j*5.5+3.61,z+.64),(.89,1.69,.89),vary(deep),L,t=1.24)
                    box((u,j*5.5+3.64,z+1.1),(.37,1.12,.12),br if i==0 else turq,M)
                for i in range(6):
                    u=s*rng.uniform(.43,.96)*x
                    if j<4 and abs(u)<7:continue
                    h=rng.uniform(.5,4.33)
                    box((u,j*5.5+5.38,z+.72),(rng.uniform(1,2.35),.49,1.53),vary(moss),'mossrock',t=.78)
                    root([(u,j*5.5+5.4,z+.69,.18),(u,j*5.5+4.8,z+1.48,.21),(u+.33,j*5.5+4.8-h,z+1.42,.051)],moss,5)
        for x in (8,12,16):
            root([(7,29,-.22,1.11),(10,20,4.2,1),(x,12,6.42,.71),(x,9.11,8.12,.41)],'796345')
    channels(False)
    banyan()
def temple():
    base(0,26,90,47,-.09,moss,'mossrock')
    pyramid()
    rise(-12,0,53,6,3,8)
    base(-12,39,7.6,12,3,lime,L)
    base(-2,28,42,10,3,lime,L)
    rise(0,3,23,7,6,12)
    rise(-16,3,23,4,6,12,ramp=True)
    base(29,28,20,34,3,lime,L)
    base(19,17,8,12,3,lime,L)
    rise(18,3,23,4,6,12)
    base(-36,27,26,42,.55,clay,'dirt')
    rise(-29, .55,28,5,2.45,6,-90)
    for x,h in [(-21,16),(-3,22)]:
        sentinel(x,3,40,h)
        base(x,40,10,9,3,deep,L)
    box((-12,14.2,40),(10,2.28,4.44),deep,L,True)
    box((-12,15.63,40),(12.5,.85,5.14),lime,L)
    if not far:script(-12,14.12,42.29,11)
    for z in (17,41):
        for x in (-45,-30):
            with at((x,.55,z),(0,0,25 if x< -37 else -25)):
                slab(0,0,0,3.3,7,15.97,deep,S,True)
                slab(0,6.9,0,4,.88,16.28,lime,L)
                if not far:
                    for h in (1.22,5.79):box((0,h,0),(3.44,.22,15.99),br,M)
    # entrance through a cut below the court's east bleachers
    for x in (-45,-30):
        with at((x,6.71,29),(0,90,0)):loop((0,0,0),1.53,.34,.5,br,M,16)
        for z in (24.4,33.6):
            beam((x,6.71,29),(x+(2.3 if x>-40 else -2.3),6.71,z),.37,.41,br,M)
    box((-37.5,.56,29),(10,.036,.25),salt,L)
    for x in (-42,-33):box((x,.56,29),(.12,.04,33),salt,L)
    for x,z,w,d in [(10,40,15,13),(-8,17,11,10),(8.9,17,9,10),(-22,17,3,10)]:
        box((x,.24,z),(w,.44,d),jade,'glassdark')
        box((x,.49,z),(w,.11,d),'55ad9e','glassdark',glass=True)
        if not far:
            for i in range(25):
                u=x+rng.uniform(-w*.4,w*.4);v=z+rng.uniform(-d*.44,d*.44)
                turn((u,.553,v),[(0,.31),(.03,.33)],vary(moss),'jungle',7)
                if i%3==0:frond(u,.55,v,.73,4)
    if far:
        slab(30,3,19,13,7,11,lime,S)
        return
    room(30,3,18,'dig')
    for i in range(3):slab(30,8.76+i*.72,18,13-i*.78,.72,11.8-i*.8,lime,L)
    trade(27,3,28,clay);trade(33,3,28,teal)
    for x in (24,36):
        for z in (25,34,39):
            slab(x,3,z,.26,6,.26,oak,W,True)
            if z>25:cable((x,9,z),(x,9,25),.81,.079,rope)
            crate(x-1,3,z,1.26)
            barrel(x+1,3,z)
    ladder(35,3,23.42,7.6)
    for i in range(3):crate(26,3,36+1.55*i,1.38)
    bench(8,3,31,180);bench(-9,9,10,180)
    for j in range(14):
        x=2.1+j*1.21
        slab(x,0,47.1,1.16,rng.uniform(1,2),1.22,vary(lime),S,True)
        frond(x,1.4,47,1.6)
    for x,z in [(2,36),(18,43),(7,46),(18,35),(2,44)]:
        slab(x,0,z,1.41,4.86,1.41,deep,L,True)
        slab(x,4.66,z,2.31,.57,2.31,lime,L)
        for i in range(3):frond(x,5.12,z,2.2,6)
    for s in pm:
        for z in (-11,-3,5):
            slab(s*5,9,z,1.16,.22,1.16,br,L)
        for j in range(4):
            x=s*(4.3+j*.6)
            slab(x,9,4.6,.49,6+j,.91,deep,L,True)
            slab(x,14.8+j,4.6,.55,.37,1.08,br,M)
    script(0,16.6,1.94,11)
    for j in range(24):
        x=rng.uniform(22,37);z=rng.uniform(12,22)
        frond(x,10.83,z,1.76,5)
    with b.detail():
        for j in range(32):
            box((rng.uniform(-5,5),9.02,rng.uniform(-10,6)),(.12,.046,.23),br,L)
    # sealed ossuary off the causeway
    for s in pm:slab(31+s*2.54,3,40,1.08,5.1,7.4,deep,S,True)
    slab(31,3,43.7,6,5,.46,lime,L,True)
    slab(31,7.91,40,6.5,.82,8,lime,L,True)
    for i in range(5):jar(29.7+i*.64,3,42.77,br,.31)
    slab(31,8.67,40,5.52,.62,6.91,deep,L)
    slab(31,9.28,40,4.64,.42,6.33,lime,S)
    for x in (28.52,33.48):
        for z in (36.19,43.73):
            slab(x,3,z,1,4.72,.73,deep,L,True)
            for y in (3.34,7.48):slab(x,y,z,1.24,.32,1.29,br,M)
            frond(x,8.5,z,1.47)
    for i in range(5):slab(29+i,3.1,44,.32,4.74,.46,deep,L)
    script(31,5.66,44.27,6)
    for x in (29,33):lamp(x,6.28,35.72,.64)
    for i in range(4):frond(30+i,9.65,39,1.29)
    # The broken edge above the well leaves a clear vertical aperture.
    for s in pm:
        for j in range(4):
            x=s*(7.61+j*1.57)
            box((x,16.68,3.02),(1.51,1.36,1.17),vary(deep),L)
            box((x,16.69,3.66),(.33,.95,.14),turq,'tile')
    for i in range(6):
        box((31,4+i*.51,42.97),(2.34,.15,.43),deep,L)
    for x,z in [(-19,26),(-6,25),(5,25),(15,26),(-15,45),(-9,45)]:
        turn((x,3,z),[(0,.7),(.36,.71),(2,.34),(2.3,.69)],deep,L,8)
        lamp(x,5.84,z,.97)
        col((x,4.3,z),(1,2.6,1))
    for i in range(59):
        x=rng.choice([-1,1])*rng.uniform(32,46);z=rng.uniform(-50,6)
        b.rock((x,.22,z),(3,rng.uniform(1,5),3),'mossrock',vary(moss),1)
        frond(x,1,z,rng.uniform(1,4),5)
    for j in range(9):
        for s in pm:
            for i in range(4):
                x=s*rng.uniform(7,29-j*2.45);z=4.86-j*2.1
                frond(x,5.5*j+5.45,z,rng.uniform(.72,2.28),5)
    for a in range(10):
        slab(-13.2+a*.72,9,6.75,.16,.05,2.4,turq,'tile')
    script(-10,11.37,4.6,9)
    for x in (-21,-3):
        for s in pm:
            for j in (0,1,2):
                slab(x+s*4.71,3+4.34*j,40,1,3.89,6.6,vary(deep),S,t=.87)
            for j in range(3):
                box((x+4.96*s,5+1.36*j,40),(.43,.29,6.77),br if j==2 else turq,'tile')
    for x in (-16.93,-7.07):
        for z in (36,43.8):
            frond(x,3,z,2.67)
    for z in (35,40,45):
        for s in pm:
            box((-12+s*3.6,3.16,z-1.26),(.47,.34,4.94),deep,L)
    # The diggers' survey, discarded picks and specimen tray
    with at((30,3,18)):
        box((0,.48,-2.43),(3,.94,1.2),wood,W,True)
        box((0,1,-2.43),(3.2,.14,1.42),oak,W)
        for i in range(5):
            b.rock((i*.54-1.09,1.17,-2.43),(.24,.22,.37),L,vary(lime),1)
        for s in pm:
            beam((2*s,.04,3),(2.62*s,2.3,3.44),.12,.14,oak,W)
            beam((2.17*s,2.37,3.44),(3.07*s,2.16,3.44),.14,.18,steel,M)
    mem('entry',(-12,0,65));mem('view',(0,3,31));mem('act',(0,9,-4.8));mem('read',(-10,9,6));mem('secret',(31,3,41))
    mem('stand',(-16,3,28),(-15,3,30),(-18,3,29),(11,3,27),(13,3,28),(12,3,30),(-11,9,8),(-13,9,7),(29,3,33),(31,3,32))
routes['temple']=[(0,[(-12,65),(-12,30),(0,30),(0,-4.8)]),(3,[(-12,28),(-16,28),(-16,8),(-10,8),(0,8)]),(3,[(5,29),(18,29),(18,8)]),(3,[(18,30),(30,30),(30,17)]),(3,[(-18,28),(-37,28),(-37,12)]),(3,[(31,31),(31,41)])]
jobs.append(('temple',temple,[('disc_'+n,(0,14.2,-12.85),lambda k=i:disc(k)) for i,n in enumerate('abc')]+[('door',(31,3,36.5),door),('falls',(0,0,0),lambda:channels(True))]))


# Old Forty. Faceted armour with seam laps, bosses, and exposed cylinders.
def armour(p,w,h,d,c,l=M,t=.86):
    x,y,z=p
    a=w/2;q=d/2;k=min(w,d)*.18
    pts=[(-a+k,q),(a-k,q),(a,q-k),(a,k-q),(a-k,-q),(k-a,-q),(-a,k-q),(-a,q-k)]
    verts=[(x+u*s,y+v*h/2,z+j*s) for v,s in [(-1,1),(1,t)] for u,j in pts]
    b.poly(verts,[list(range(8)),list(range(8,16))]+[[i,(i+1)%8,(i+1)%8+8,i+8] for i in range(8)],l,c)
def gear(p,r,h,c,n=10):
    x,y,z=p
    rod((x,y,z-h*.5),(x,y,z+h*.5),r,c,M,n=8 if far else 16)
    if far:return
    loop((x,y,z+h*.5),r*.82,r*.19,.26,iron,M,16)
    rod((x,y,z+h*.5),(x,y,z+h*.5+.3),r*.49,ash,M,r*.36,n=10)
    for j in range(n):
        a=tau*j/n
        rod((x+r*.67*sin(a),y+r*.67*cos(a),z+h*.5),(x+r*.67*sin(a),y+r*.67*cos(a),z+h*.5+.13),r*.067,tar,M,n=5)
def stripe(x,y,z,n,s=1):
    for j in range(n):
        with at((x+1.41*s*(j-(n-1)*.5),y,z),(0,0,-26)):
            box((0,0,0),(.65*s,1.6*s,.09),och if j%2 else coal,'paint')
def wheel():
    loop((0,0,0),5.93,.17,.24,iron,M,12 if far else 32)
    gear((0,0,0),1.05,1.3,orange)
    for j in range(12):
        with at((0,0,0),(0,0,30*j)):
            with at((0,0,0),(0,18,0)):
                slab(0,2.16,0,.52,4.35,.19,orange if j%3==0 else salt,'corrugated',t=3.62)
            if not far:slab(0,.5,0,.16,5.8,.18,iron,M)
def eye():
    gear((0,0,0),5.69,4.89,iron)
    rod((0,0,2.36),(0,0,3.32),4.83,orange,M,4.32,n=12 if far else 28)
    rod((0,0,3.31),(0,0,3.99),3.6,ice,'paint',2.4,n=12 if far else 28,e=.92)
    if far:return
    for r,z in ((5.6,1.97),(4,3.41),(2.48,3.89),(1.75,4.04)):loop((0,0,z),r,.22,.34,tar,M,28)
    for j in range(12):
        with at((0,0,2.92),(0,0,j*30)):
            box((0,4.68,0),(.65,.57,.99),ash,M)
            if j%3==0:slab(0,2.4,.88,.21,1.6,.27,tar,M)
def claw():
    with at((0,0,0),(0,-90,0)):
        b.extr([(0,-1.53),(7.96,-2.13),(6.57,-.06),(2.4,1.41),(0,1.55)],3.2,M,steel)
        if not far:
            for s in pm:
                with at((0,0,s*1.63)):
                    b.extr([(0,-1.36),(5.7,-1.69),(5.12,.25),(0,1.42)],.19,M,orange)
                    stripe(2.68,-.33,s*.13,4,.79)
            gear((0,0,0),1.68,3.74,iron)
    col((0,-.39,3.65),(3.19,2.36,7.26))
def lift():
    box((0,-.32,0),(5.8,.64,5.8),steel,'corrugated',True)
    box((0,4.69,0),(5.8,.48,5.8),orange,M,True)
    if not far:lamp(0,4,2.78,.82)
    for s in pm:
        for j in pm:slab(s*2.65,0,2.65*j,.31,4.65,.31,coal,M,True)
        if not far:
            rail(2.68*s,0,0,5.33,90)
            beam((2.66*s,1.1,-2.62),(2.66*s,4.56,2.62),.14,.14,ash,M)
            stripe(0,4.67,s*2.94,9,.36)
def leg(p,q,t,shop=False,street=False):
    # knee actuators
    for i,(a,u) in enumerate([(A(p),A(q)),(A(q),A(t))]):
        v=u-a;L0=np.linalg.norm(v)
        with at((a+u)*.5,(-deg(atan2(v[1],hypot(v[0],v[2]))),deg(atan2(v[0],v[2])),0)):
            Wd=8.1 if i==0 else 9.2
            if not (shop and i==1):
                armour((0,0,0),Wd,6.6,L0,steel if i else iron)
                col((0,0,0),(Wd-.6,5.95,L0))
                armour((0,2.38,0),Wd+.39,2.76,L0*.75,orange if not i else rust)
                if not far:
                    for s in pm:
                        for f in (-.28,0,.28):
                            box((s*Wd*.485,0,L0*f),(.44,5.77,1.02),tar,M)
                            box((s*(Wd*.5+.06),0,L0*f),(.24,4.11,.52),ash,M)
            if shop and i==1:Wd=14.3
            for s in pm:
                rod((s*Wd*.55,-.9,-L0*.5),(s*Wd*.55,-.9,L0*.51),.58,ash,M,n=5 if far else 9)
                if far:continue
                rod((s*Wd*.55,-.9,-L0*.37),(s*Wd*.55,-.9,L0*.07),.84,iron,M,n=10)
                for f in (-.37,.07):rod((s*Wd*.55,-.9,L0*f),(s*Wd*.55,-.9,L0*f+.58),.98,orange,M,n=10)
    x,y,z=q
    with yaw(86 if abs(t[2])>30 else 16,q):
        for s in pm:
            with yaw(90*(1-s)):gear((0,0,2.14),5.23,4.5,orange)
    if shop:
        X,Y,Z=t
        base(X,Z,14,12,9.96,iron,M)
        armour((X,16.95,Z),16,2.67,14,orange)
        if far:slab(X,10,Z,13,6,11,steel,M)
        else:
            room(X,10,Z,'forge' if X<0 else 'lathe')
            for s in pm:
                slab(X+6.64*s,9,Z,1.23,7.05,11.22,rust,M,True)
                gear((X+6.58*s,13.86,Z+5.68),1.26,.71,iron,6)
            stripe(X,16.96,Z+6.64,9)
    else:
        X,Y,Z=t
        armour((X,2.64,Z),14.5,5.96,14.5,iron)
        col((X,2.47,Z),(13.4,5,13.4))
        for s in pm:
            armour((X+s*4,1.73,Z+6),4.8,3.67,8,steel)
            if not far:stripe(X+s*4,1.81,Z+9.86,4,.66)
def tank(x,y,z,h,r,c):
    turn((x,y,z),[(0,r*.74),(.76,r),(h-.81,r),(h,r*.76)],c,'corrugated',8 if far else 14)
    col((x,y+h*.5,z),(r*1.75,h,r*1.75))
    if far:return
    for v in (1.33,h*.61,h-1.35):rim((x,y+v,z),r,.23,.37,iron,M,16)
    rod((x,y+h,z),(x,y+h+.49,z),r*.39,ash,M,n=12)
    rod((x+r,y+.39,z),(x+r,y+h-2,z),.24,br)
    stripe(x,y+h*.4,z+r+.04,4,.78)
def pit():
    with at((4,36,-6)):
        for j in range(16):
            if j in (0,11,12):continue
            with yaw(j*22.5):
                slab(0,0,12,4.98,4.14 if j<9 else 2.26,1.14,vary(steel),M,True)
                if far:continue
                for i in range(3):
                    slab(0,.67*i,8.74+i*1.1,3.61+i*.47,.67,1.3,vary(rust if j%3 else orange),M,True)
                    box((0,.67*i+.67,8.74+i*1.1),(3.67+i*.46,.14,1.38),ash,M)
                box((1.88,1.92,12.51),(.23,4.29,.31),iron,M)
        if not far:
            rim((0,.073,0),6.6,.27,.12,och,'paint',48)
            rim((0,.072,0),2.4,.32,.11,salt,'paint',32)
            box((0,.047,0),(13,.082,.18),salt,'paint')
            for s in pm:box((s*3.8,.045,0),(.27,.084,3.27),orange,'paint')
        with yaw(70,(11,3.24,3)):
            rod((0,0,-1),(0,0,13),3,iron,M,2.2,n=10)
            if not far:
                rod((0,0,12.98),(0,0,13.24),1.82,coal,M,n=12)
                for j in range(7):
                    with yaw(0,(0,0,0)):
                        with at((0,0,12),(0,0,51.43*j)):box((0,2.1,0),(.82,.48,rng.uniform(2.68,5.8)),steel,M)


def walker():
    base(0,-2,95,96,-.08,rust,'redrock');base(11,50,25,14,-.07,rust,'redrock')
    for p,q,t,shop in [
            ((16,25,4),(19,14,21),(17,3,44),False),
            ((-17,26,5),(-28,23,10),(-28,14,15),True),
            ((19,24,-10),(34,26,-14),(34,14,-10),True),
            ((-20,25,-10),(-34,18,-9),(-46,3,-4),False),
            ((-15,24,-26),(-23,19,-37),(-30,3,-46),False),
            ((16,24,-25),(27,14,-32),(36,3,-41),False)]:
        leg(p,q,t,shop)
    # pressure hull
    armour((0,23,-11),38,8,37,coal,t=1.17)
    armour((0,29,-11),49,10.7,43,steel,t=.94)
    armour((0,33.74,-11),47,3.99,43,iron,t=.97)
    col((0,27.5,-11),(42,17,42))
    box((0,35.57,-11),(42,.86,42),ash,'corrugated')
    for s in pm:
        for j in range(5):
            z=-26+j*7.48
            armour((s*23,30,z),4.8,8.5,7.29,vary(orange if j in (1,4) else steel))
            if not far:
                with yaw(s*90,(s*25.25,30,z)):
                    box((0,0,.04),(5,3.76,.15),iron,M)
                    for i in range(6):box((0,i*.58-1.4,.24),(4.37,.22,.37),ash,M)
                    for u in pm:
                        for h in pm:rod((u*2.21,h*3,-.56),(u*2.21,h*3,.28),.22,tar,M,n=6)
        for j in range(2):
            x=s*(10+j*8)
            armour((x,29,9.85),8.6,10,6.66,orange if not j else rust)
            if not far:
                gear((x,29,13),2.68,.85,iron)
                stripe(x,32.62,12.9,5)
    pit()
    # command deck and boiler
    if not far:room(-10,36,-24,'mayor')
    else:slab(-10,36,-24,13,6,10,rust,M)
    armour((-10,43.29,-24),19,3.1,14,orange,t=1.15)
    armour((-10,46.9,-24),21,3.55,16,iron,t=1.13)
    armour((-10,48.9,-24),24,.95,18,ash)
    for j in range(3):
        x=9+j*4.55
        tank(x,36,-25,9,2.33,teal if j==1 else rust)
        rod((x,43,-25),(x,51+j*3,-25),1.54,iron,M,n=8)
        rod((x,49+j*3,-25),(x,52+j*3,-25),1.87,orange,M,n=8)
        if not far:rod((x,51.8+j*3,-25),(x,52.14+j*3,-25),1.31,tar,M,n=10)
    for s in pm:beam((-15+s*2.61,49,-24),(-15,55,-22),.59,.62,iron,M)
    rod((-15,55,-24),(-15,55,-20),.46,rust,M)
    # service hoist
    for s in pm:
        slab(-10+s*3.38,9,18,.67,34,.88,iron,M,True)
        if not far:
            gear((-10+s*3,41.09,18.5),1.32,1.33,rust)
            rod((-10+s*3,12,18.8),(-10+s*3,41,18.8),.12,br)
    box((-10,42.28,18),(9,1.08,1.29),orange,M)
    box((-10,35.61,12.55),(6,.78,5.1),steel,M,True)
    # Street up the trailing front leg
    rise(8,0,55,6.6,5,10)
    board(8,5,43,8,4,rust,M)
    rise(8,5,41,6.6,5,10,ramp=True)
    board(6,10,27.5,13,7,ash,M)
    board(-6,10,14,26,20,ash,M)
    board(15,10,12,16,24,steel,M)
    board(-27,10,16,16,16,steel,M)
    board(0,10,-8,46,24,ash,M)
    board(32,10,-5,18,22,steel,M)
    rise(-17,0,44,4.8,10,20,ramp=True)
    if far:return
    for j in range(9):
        x=-10+(j-4)*1.95
        box((x,46.94,-15.53),(1.63,1.91,.45),lit,'paint',e=.73)
        box((x,47.1,-15.19),(.13,2.48,.22),br,M)
    for s in pm:
        for j in range(6):box((-10+s*11.06,46.97,-24+(j-2.5)*1.86),(.51,1.9,1.48),lit,'paint',e=.69)
        for i in range(7):
            x=s*(2+i*2.68)
            box((x,21.74,7.11),(.72,2.55,1.35),ash,M)
            box((x,21.74,7.84),(.36,1.69,.19),och,'paint',e=.73)
        for x in (-20,20):
            for z in (-24,-9,5):
                rod((x,18,z),(x,34,z),.86,iron,M,n=8)
                gear((x,19,z+1),1.65,1.08,orange,7)
    for i in range(3):
        x=-6+i*3;rod((x,49,-25),(x,60-i*3,-25),.21,tar,M,.13)
        pennant((x,60-i*3,-25),4.63,1.31,orange)
    for x,z in [(-3,26),(-15,26),(18,8),(-19,-13),(-16,-13)]:
        if z>24:z=20
        tank(x,10,z,6.43,2.21,rust)
    for x,z in [(-13,-4),(-7,-4),(-1,-4),(5,-4)]:
        trade(x,10,z,teal if x< -3 else orange)
    # The shutters and a patched canvas back catch the crosswind.
    for j in range(4):
        x=-13+6*j
        box((x,11.93,-6.55),(5.54,3.8,.16),vary(steel),'corrugated',True)
        box((x,14.15,-6.55),(5.85,.31,.54),rust,M)
        for i in pm:
            slab(x+i*2.49,10,-6.41,.2,4.22,.18,iron,M)
            box((x+i*1.11,12.61,-6.41),(1.72,.82,.06),lit,'paint',e=.67)
            box((x+i*1.11,12.6,-6.37),(.11,.97,.06),iron,M)
    for x in (-15.8,-4,8.3):
        slab(x,10,-6.6,.28,8.2,.28,iron,M,True)
        cable((x,18,-6.6),(x+4,22,6),2.31,.11)
        lamp(x,17.81,-6.6)
    for x in (-5,4):
        rod((x,20,2),(x,14,2),.088,tar)
        lamp(x,14,2,1.06,x>0)
    # Patches, gantries and pump shacks round the market
    for x,z in [(-28,15),(34,-10)]:
        with at((x,10,z)):
            for s in pm:
                beam((4.32*s,3.4,6.17),(4.32*s,5.15,5.7),.21,.23,ash,M)
                box((4.32*s,3.6,5.62),(3.25,.16,1.72),rust,'corrugated')
                rod((4.2*s,3.8,5.34),(4.2*s,5.29,5.29),.12,br)
            for i in range(7):
                box(((i-3)*.5,4.61,5.63),(.24,.64,.32),orange if i%2 else ash,M)
    for x,z in [(-18,-14),(13,-14)]:
        slab(x,10,z,7.3,5.46,6.21,steel,'corrugated',True)
        armour((x,15.62,z),8.48,1.31,7.2,rust)
        for i in range(5):
            box((x+(i-2)*1.07,13.52,z+3.11),(.85,1.21,.13),lit,'paint',e=.79)
        awning(x,10,z+3.2,7.1,2.43,teal)
    for x,h in [(-22,13),(23,18)]:
        with at((x,h,2)):
            for s in pm:
                slab(s*1.45,-3,0,.28,11,.28,iron,M)
                beam((s*1.45,-2,0),(-s*1.45,7,0),.18,.16,ash,M)
            box((0,7.83,0),(4.29,.61,.72),rust,M)
    for s in pm:
        for j in range(4):
            u=8+j*3
            with at((s*u,34,12)):
                beam((0,0,0),(0,2,-3),.28,.52,iron,M)
                box((0,.11,.21),(2.74,.36,.19),ash,M)
        for j in range(6):
            x=8+s*3.71
            box((x,1.3+.77*j,53-j*1.54),(.56,.64,1.26),rust,M)
    with b.detail():
        for j in range(5):
            for s in pm:
                for u in range(8):
                    x=s*(6.79+1.61*u);y=25.51+j*1.41
                    rod((x,y,12.9),(x,y,13.21),.097,ash,M,n=5)
    box((8,14.31,43),(8.43,.73,.75),iron,M)
    box((8,13.01,43),(7.2,1.89,.57),rust,M)
    stripe(8,13.02,43.34,6,.98)
    for s in pm:
        # Cockpit ladders, battered fenders and the heavy bridge stays
        beam((-10+s*5.5,36,-21),(-10+s*9,42,-17.5),.58,.72,iron,M)
        for j in range(4):
            box((-10+s*9.53,42.51+j*.44,-21),(.45,.22,6.32),iron,M)
        slab(8+s*3.56,9,43,.56,5.89,.63,iron,M)
        lamp(8+s*3.56,15.1,43)
        beam((8+s*3.56,10.1,43),(8+s*1.44,13.8,43),.26,.29,ash,M)
        box((8+s*3.84,7.57,43),(.37,3.88,.87),rust,M)
        for j in range(3):
            with at((19+s*3.44,10-j*1.78,28+4.6*j),(21,0,0)):
                box((0,0,0),(.31,1.32,4.41),iron,M)
                for i in pm:rod((0,-.57*i,-1.8),(0,-.57*i,1.8),.19,br)
        for z in (-6,3):
            rod((s*13,18,z),(s*13,21,z),.37,iron,M)
        cable((s*13,18,z),(s*4,19,z),1.77,.17,br)
    for j in (1,4,6,9,14):
        with yaw(j*22.5,(4,36,-6)):
            for i in pm:
                slab(i*1.43,2,11.31,.24,3.12,.27,iron,M)
            box((0,4.9,11.27),(3.26,.89,.24),rust,M)
            stripe(0,4.87,11.11,4,.53)
            lamp(0,5.71,11.29,.72)
            lamp(0,5.29,10.93,.62)
    # Pilfered brass behind the breech
    for j in range(3):
        crate(18+j*.77,36,-16.33,.75)
        barrel(19,36,-18-j*1.56,.71,rust)
        gear((16+j,36.54,-21),.51,.44,br,6)
    box((15,37.25,-18),(1,2.49,5),rust,'corrugated',True)
    for j in range(4):
        with yaw(90,(14.46,36.5+j*.52,-18)):
            box((0,0,0),(4,.14,.24),ash,M)
    lamp(17,36.62,-21,.68)
    for x in (-7,5):
        with at((x,10,-4)):
            for j in range(3):gear((1-.52*j,1.37,.24),.26,.16,br,5)
    for z in (-9,3):
        for x in pm:
            for y in (17.37,17.94):rod((x*12,y,z),(x*21,y,z),.25,orange,M)
            rod((x*16,17,z),(x*16,20,z),.38,iron,M)
    for j in range(5):
        box((16.63,3.28,40+j*1.85),(7.71,.47,.9),coal,M)
    # starter
    with at((1,10,5)):
        armour((0,1.15,0),2.93,2.3,1.93,orange)
        col((0,1.23,0),(2.83,2.41,2.39))
        gear((0,1.6,1),.85,.37,iron)
        box((.61,1.6,1.59),(1.41,.23,.24),rust,M)
        rod((1.21,1.6,1.51),(1.21,1.6,2.29),.16,br)
        stripe(0,.47,1.02,4,.42)
    for x in (-17,14):
        bench(x,10,2,180)
        for j in range(4):crate(x+j*1.5,10,-9,1.32)
    for x,y,z,d,a in [(-32,10,23.8,5,0),(-5,10,23.8,8,0),(22.81,10,15,16,90),(20.73,36,-11,40,90),(-20.73,36,-11,40,90),(6,36,9.81,29,0)]:
        rail(x,y,z,d,a)
    for s in pm:
        x=8+s*3.56
        slab(x,5,43,.53,6,.53,iron,M,True)
        lamp(x,11.31,43.56,.65)
        cable((x,11,43),(x+2*s,24,13),2,.12)
    for x,z in [(-34,21),(-23,21),(24,3),(39,-2),(28,-3),(16,18)]:
        barrel(x,10,z,.82,orange);barrel(x+1.54,10,z,.68,steel)
    ladder(-33,10,20.5,6.75)
    ladder(36,10,-4.52,7)
    for z in (18,22):
        cable((-26,22,z),(-6,20,z),3,.11)
        rod((-26,16,z),(-26,22,z),.18,rust,M)
        beam((-26,16,z),(-26,15.45,18),.34,.33,iron,M)
        rod((-6,10,z),(-6,20,z),.16,iron,M)
        beam((-6,19.8,z),(-6.62,20.21,18),.21,.19,ash,M)
    for j in range(8):
        t=(j+1)/11
        box((-26+t*20,21-2*t-12*t*(1-t),18),(2.18,2,.09),rng.choice([orange,salt,teal]),F)
    for x in (-13.38,-6.62):
        beam((x,36,18),(x,36,8.95),.72,.68,rust,M)
        beam((x,31.3,18),(x,36,10.44),.47,.47,iron,M)
        for y in (17,25,37):
            box((x,y,18),(.92,1,1.08),orange,M)
    for i in range(3):
        box((-10,41.41-i*.34,18.18),(3.19,.21,.32),ash,M)
    lamp(-10,39.94,18,.82)
    for s in pm:
        for i in range(4):
            x=19+3.94*s
            z=28.7+3.8*i
            y=14.4-i*1.88
            with at((x,y,z),(24,0,0)):
                box((0,0,0),(1,.53,2.69),rust,M)
                for j in pm:box((0,.28,j*.84),(.93,.14,.27),ash,M)
        for z in (1,-3,-7):
            box((s*20,36.83,z),(1.36,1.66,3.43),steel,'corrugated',True)
            box((s*20,37.71,z),(1.51,.26,3.62),rust,M)
    for x in (-19,-16):
        barrel(x,36,5,.73,teal)
        crate(x,36,3,1.46)
    awning(-17.2,36,-.21,5,3.83,orange)
    for x in (-19.56,-14.83):slab(x,36,-.2,.18,4.29,.2,iron,M,True)
    mark('entry',(8,0,67));mark('view',(2,10,30));mark('act',(1,10,8.2));mark('read',(-10,36,-26));mark('secret',(17,36,-19))
    mark('lift_low',(-10,10,18));mark('lift_high',(-10,36,18))
    mem('stand',(-5,10,1),(-6,10,3),(-4,10,3),(10,10,9),(9,10,11),(12,10,10),(-23,10,22),(-21,10,22.8),(2,36,-4),(4,36,-3))
routes['walker']=[(0,[(8,67),(8,29),(2,29),(2,30),(2,23),(1,8.2)]),(0,[(-17,47),(-17,22),(-28,22),(-28,14)]),(10,[(10,12),(10,1),(34,1),(34,-11)]),(10,[(1,9),(-10,9),(-10,18)]),(36,[(-10,15),(-10,-26)]),(36,[(-10,7),(4,7),(4,-6)]),(36,[(4,-6),(-7,-6),(-9,-6)])]
jobs.append(('walker',walker,[('wheel',(-15,55,-20),wheel),('eye',(2,28,13),eye),('claw',(17,2.18,49),claw),('lift',(-10,10,18),lift)]))

routes['walker'].append((36,[(-10,18),(-10,8)]))
def portfolio():
    from PIL import ImageDraw,ImageFont
    sheet=Image.new('RGB',(1812,1424),'#101520')
    draw=ImageDraw.Draw(sheet)
    try:font=ImageFont.load_default(size=20)
    except TypeError:font=ImageFont.load_default()
    for i,(key,title) in enumerate([('wrecks','KEEL'),('temple','THE DROWNED SUN'),('walker','OLD FORTY')]):
        x=6+602*i
        draw.text((x+4,10),title,fill='#f5cf91',font=font)
        for j,shot in enumerate(('hero','view','hero_night')):
            with Image.open(os.path.join(out,'qd_'+key+'_'+shot+'.png')) as f:
                sheet.paste(f.convert('RGB').resize((596,464),Image.Resampling.LANCZOS),(x,34+j*464))
    sheet.save(os.path.join(out,'Quarters4.png'))

if __name__=='__main__':
    build()
    if '--portfolio' in args:portfolio()
# end section

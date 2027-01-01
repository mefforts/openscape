"""The gate ward. Build in Blender, optionally append -- review for street views."""
import os, sys, types, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE)
from kit import B, L, coarse, hexc, norm, np, GAME
import castle as plan
from math import sin,cos,pi,hypot

W='planks'
S='castle'
M='brushed'
F='fabric'
DARK='362821'
OAK='523a2c'
RUSSET='785039'
CUT='986e48'
IRON='363537'
STEEL='777472'
BRASS='b08a52'
STONE=['82786a','706c64','928575','7d756d','898175']
CAP='a39680'
SOOT='302b2b'
MOSS='565835'
SLATE='414855'
PAIR=(-1,1)
TAU=2*pi
U=np.array
H=[(-88,60,90),(-88,71,90),(-88,82.5,90),(-88,24,90),(-88,-24,90),(-88,-36,90),(-75,91,180),(-63.5,91.5,180),(-52,91,180),(-40,91.5,180),(-69,69,-90),(40,91.5,180),(51.5,91,180),(63,91.5,180),(75,91,180),(88,82,-90),(88,71,-90),(88,-24,-90),(88,-36,-90),(88,-48,-90),(70,73,90)]
STOCK=((-20.6,69.6),(20.8,70.4),(-20.4,84),(20.6,83.6),(-27.5,68),(27.6,80.6))
HEAPS=((-83.6,65.5),(-83.4,77),(-69,85.6),(-58,86.2),(-46,86),(-20,96),(20,96),(46,86.3),(57.5,86),(69,86),(83.4,76.5),(-56,54),(-57,38),(-83,30),(66,66),(82,-30),(-82,-30),(-60,20),(27,70),(-27,79))

def collision(name):
    """Replay only the original collision stream, including its random sequence.
    The legacy solid scopes also include round articles, awnings and yard props.
    Isolate the globals so we never modify castle or write an intermediate model.
    """
    class Proxy(B):
        def save(self,*args,**kw): pass
        def poly(self,*a,**kw):
            if self.solid: super().poly(*a,**kw)
        def card(self,*a,**kw): self.r.random()
    proxy=Proxy()
    layout=[]
    plots=[]
    def record(fn):
        def capture(b,p,yaw,w,d,*args):
            layout.append((w,d))
            return fn(b,p,yaw,w,d,*args)
        return capture
    def placement(p=(0,0,0),r=(0,0,0),k=1.):
        if p[0]>73 and p[1]==.08 and 21<p[2]<55:
            plots.append((p,r))
        return B.at(proxy,p,r,k)
    proxy.at=placement
    def begin(seed):
        proxy.__init__(seed)
        return proxy
    scope=dict(vars(plan),B=begin,coarse=lambda *a:None,wares=lambda *a:None)
    for maker in ('cottage','barnhouse','stonehouse'):
        scope[maker]=record(scope[maker])
    types.FunctionType(getattr(plan,name).__code__,scope)()
    return proxy.col,layout,plots,proxy.anchor

# Explicit chamfers and raked faces. The automatic bevel pass is scaled for
# single props, whereas this model also contains beams over 180 m apart.
class Ward(B):
    def crisp(self): self.solids.clear()
    def count(self):
        return sum(len(x['p']) for k in (self.k,self.detv) for d in k.values() for x in d)

def tone(c,v=1):
    return (hexc(c) if isinstance(c,str) else c)*v

def solid(b,V,faces,l,c,wear=()):
    # Face winding for a convex hull. A quarter-layer marks the exposed arris.
    v=U(V); mid=v.mean(0)
    ix=[]; edge=[]
    for j,f in enumerate(faces):
        for k in range(1,len(f)-1):
            ix.append((f[0],f[k],f[k+1]))
            edge.append(j in wear)
    t=v[ix]
    flip=(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])*(t[:,0]-mid)).sum(1)<0
    t[flip]=t[flip,::-1]
    b.tri(t,None,None,l,c)
    if wear:
        d=(b.detv if b.det else b.k)['s'][-1]
        d['u2']=d['u2'].copy()
        d['u2'][edge,:,0]+=.25

def join(b,A,B_,l,c,caps=3,wear=()):
    n=len(A)
    faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    if caps&1: faces.append(range(n))
    if caps&2: faces.append(range(n,2*n))
    solid(b,[*A,*B_],faces,l,c,wear)

def box(b,p,s,c=OAK,l=W,bev=0):
    # Cut the long grain corners, leaving squared ends for mortises.
    h=U(s)*.5
    k=int(np.argmax(h)); i,j=(k+1)%3,(k+2)%3
    a,d=h[i],h[j]; v=min(bev,a*.49,d*.49)
    q=[(-a,-d),(a,-d),(a,d),(-a,d)] if not v else [
        (-a+v,-d),(a-v,-d),(a,-d+v),(a,d-v),(a-v,d),(-a+v,d),(-a,d-v),(-a,-d+v)]
    A=np.empty((len(q),3)); A[:,[i,j]]=q; A[:,k]=-h[k]; A+=p
    R=A.copy(); R[:,k]+=s[k]
    join(b,A,R,l,c,3,(1,3,5,7) if v else ())

def beam(b,p,q,w,d=None,c=OAK,l=W,bev=0):
    # Cross section normal to axis, with its broad face toward the street.
    p,q=U(p),U(q); v=q-p; a=norm(v)
    side=norm(np.cross(a,[0,0,1] if abs(a[2])<.93 else [0,1,0]))
    m=np.column_stack((side,a,np.cross(side,a)))
    old=b.M.copy()
    b.M[:3,:3]=old[:3,:3]@m
    b.M[:3,3]=old[:3,:3]@((p+q)*.5)+old[:3,3]
    box(b,(0,0,0),(w,np.linalg.norm(v),d or w),c,l,bev)
    b.M=old

def relief(b,x,y,z,w,h,t,c,l=S,ch=.038,chip=False):
    # Bed sunk into the substrate. Mortar shows between the splayed faces.
    a=w/2; d=h/2; e=min(ch,.38*a,.38*d)
    P=[(-a,-d),(a,-d),(a,d),(-a,d)]
    if chip: P=[(-a,-d),(a,-d),(a,d-e*2),(a-2*e,d),(-a,d)]
    A=[(x+i,y+j,z) for i,j in P]
    B_=[(x+i*(1-e/a),y+j*(1-e/d),z+t) for i,j in P]
    join(b,A,B_,l,c,2,range(len(P)))

def course(b,x,y,z,w,h,n,t=.13,l=S,pal=STONE):
    r=b.r
    widths=r.uniform(.67,1.38,n); widths*=w/sum(widths)
    a=x-w/2
    for i,s in enumerate(widths):
        relief(b,a+s/2,y+r.uniform(-.012,.012),z,s-.009,h-.008,t*r.uniform(.68,1.06),pal[int(r.integers(len(pal)))],l,.046,r.random()<.27)
        a+=s

def disc(b,p,q,r,c,l=M,r2=None,cap=True):
    b.cyl(p,q,r,r if r2 is None else r2,l,c,24,cap=cap,us=1)

def grass(b,x,z,y=0,n=7,h=.4):
    r=b.r
    with b.detail():
        T=[]; cols=[]
        for i in range(n):
            a=i*2.4; dx,dz=cos(a),sin(a); g=h*r.uniform(.42,1.16)
            u=U([x+dx*.14*r.random(),y-.03,z+dz*.14*r.random()])
            v=u+[dx*g*.19,g*.68,dz*g*.19]
            s=U([-dz,0,dx])*r.uniform(.016,.044)
            tip=u+[dx*g*.58,g,dz*g*.58]
            tt=[[u-s,u+s,v+s*.64],[u-s,v+s*.64,v-s*.64],[v-s*.64,v+s*.64,tip]]
            T+=tt+[t[::-1] for t in tt]
            c=tone(['9c8a51','7a7842','626639','b19a63'][i%4],r.uniform(.65,1.1))
            cols+= [[c*.24,c*.24,c],[c*.24,c,c],[c,c,c*1.42]]*2
        b.tri(T,None,None,'grass',U(cols))

def foot(b,w,d):
    for yaw in (0,90,180,-90):
        span,dep=(w,d) if yaw%180==0 else (d,w)
        with b.at(r=(0,yaw,0)):
            for x in (-.42,.4):
                u=x*span; z=dep/2+.19
                b.rock((u,.058,z),(.74,.19,.27),'mossrock',MOSS,1,.22,1,1)
                grass(b,u,z+.24,n=6,h=b.r.uniform(.38,.68))

def glass(b,x,y,z,w,h,lit=True):
    v=[(x-w/2,y-h/2,z),(x+w/2,y-h/2,z),(x+w/2,y+h/2,z),(x-w/2,y+h/2,z)]
    b.tri([[v[0],v[1],v[2]],[v[0],v[2],v[3]]],None,None,'paint',
          'ffb455' if lit else '292728',emit=.80 if lit else 0)

def window(b,x,y,z,w=1.,h=1.25,style=0,lit=True,stone=False):
    with b.at((x,y,z)):
        l,c=(S,CAP) if stone else (W,DARK)
        box(b,(0,0,.01),(w+.22,h+.18,.10),'211e1c')
        glass(b,0,0,.066,w,h,lit)
        for s in PAIR:
            box(b,(s*(w/2+.069),0,.13),(.15,h+.08,.32),c,l)
            box(b,(0,s*(h/2+.085),.15),(w+(.52 if s<0 else .39),.18,.5 if s<0 else .37),c,l,.025 if s<0 and style else 0)
        box(b,(0,0,.12),(.082,h,.13),DARK)
        box(b,(0,h*.19,.118),(w,.064,.115),DARK)
        if style:
            with b.detail():
                for s in PAIR:
                    with b.at((s*(w/2+.15),0,.16),(0,-s*(19 if style==1 else 144 if s>0 else 8),0)):
                        a=w*.52
                        shade=['634236','454c40','683e32'][style%3]
                        for i in range(3):
                            relief(b,s*a*(i+.5)/3,0,-.064,a/3-.009,h+.05,.11,tone(shade,1+.11*i),W,.014)
                        for t in PAIR: box(b,(s*a*.5,t*h*.34,.06),(a,.084,.056),IRON,M)
                        beam(b,(s*.055,-h*.29,.056),(s*(a-.065),h*.29,.056),.076,.048,OAK)

def light(b,x,y,z):
    with b.at((x,y,z)):
        box(b,(0,.04,.04),(.15,.57,.13),IRON,M)
        box(b,(0,.34,.21),(.085,.082,.48),IRON,M)
        box(b,(0,.21,.36),(.055,.22,.055),BRASS,M)
        b.box((0,0,.36),(.19,.32,.19),'paint','ffae4a',emit=1.85)
        for s in PAIR:
            box(b,(0,s*.18,.36),(.31,.054,.31),IRON,M,.014)
            for t in PAIR: box(b,(s*.105,0,.36+t*.105),(.028,.35,.028),IRON,M)
        b.box((0,.235,.36),(.32,.14,.32),'brushed',BRASS,taper=.38)

def doorway(b,x,z,i,tall=False,back=False):
    w=1.2 if tall else .95 if back else 1.15
    h=2.4 if tall else 2. if back else 2.2
    with b.at((x,0,z)):
        box(b,(0,h*.5,0),(w+.28,h+.09,.1),'241c19')
        crown=.43 if tall else .32
        spring=h-crown
        def top(u): return spring+crown*math.sqrt(max(0,1-(2*u/w)**2))
        for k in range(7):
            a=w*(k/7-.5); d=a+w/7-.009
            with b.at((0,0,.032)):
                b.extr([(a,0),(d,0),(d,top(d)),(a,top(a))],.10,W,tone(['70402c','504537','56372b'][i%3],b.r.uniform(.74,1.18)))
        for s in PAIR:
            for k in range(4):
                box(b,(s*(w/2+.185),spring*(k+.5)/4,.13),(.36,spring/4-.01,.48),STONE[(k+i+s)%5],S,.044)
        for k in range(9):
            def point(j,r): return ((w*.5+.02+r)*cos(pi*j/9),spring+(crown+.02+r)*sin(pi*j/9))
            e=.46 if k==4 else .34
            with b.at((0,0,.145)):
                b.extr([point(k+.03,0),point(k+.03,e),point(k+.97,e),point(k+.97,0)],.56 if k==4 else .46,S,CAP if k==4 else STONE[k%5])
        for y in (.48,spring-.25):
            box(b,(-.18,y,.11),(.85,.1,.065),IRON,M)
            with b.detail():
                for a in (-.5,-.25,.15): box(b,(a,y,.15),(.041,.041,.029),STEEL,M)
        box(b,(.37,1.12,.109),(.14,.32,.05),IRON,M,.015)
        box(b,(.37,1.12,.164),(.077,.085,.105),BRASS,M,.018)
        if back: return
        for j in range(2):
            box(b,(0,.05+j*.075,.27+j*.48),(1.58+.25*j,.14+j*.075,.56),STONE[(i+j)%5],'flagstone',.055)
        for s in PAIR: box(b,(s*.9,.18,.46),(.23,.42,1.07),STONE[1],S,.048)
        for j in range(4):
            with b.at((b.r.uniform(-.24,.24),0,1.34+j*.53),(0,b.r.uniform(-8,8),0)):
                course(b,0,.02,-.265,1.72,.1,3,.51,'flagstone')

def roof(b,w,d,y,rise,c=SLATE,sag=.32,barn=False,small=False):
    """Spine runs front to back. Curved skirt, two barge boards, overlapping
    individual tiles on all four verges, both eaves and the saddle."""
    a=w/2; e=d/2
    l='rooftile' if c in ('75483b','694138') else 'slate'
    def pt(x,z):
        f=abs(x)/a
        h=(1-f)*(1+(.45 if barn else -.14)*f)
        return U([x,y+rise*h-sag*(1-(z/e)**2)*(1-.67*f),z])
    n=3 if small else 4
    for s in PAIR:
        for j in range(n):
            u,v=e*(2*j/n-1),e*(2*(j+1)/n-1)
            for k in range(3):
                A=U([pt(s*a*t,z) for t,z in ((k/3,u),((k+1)/3,u),((k+1)/3,v),(k/3,v))])
                # Continuous soffit and closed perimeter, stepped courses above.
                shell=[(0,1,2,3)]
                if j==0: shell.append((0,1,5,4))
                if j==n-1: shell.append((2,3,7,6))
                if k==2: shell.append((1,2,6,5))
                solid(b,[*(A-[0,.23,0]),*A],shell,W,DARK)
            rows=4 if small else 9
            for k in range(rows):
                t=k/rows; g=(k+1)/rows
                p=pt(s*a*t,u); q=pt(s*a*t,v)
                r=pt(s*a*g,u); f=pt(s*a*g,v)
                lip=U([0,.06,0])
                V=U([p,q,f+lip,r+lip,f,r])
                # Upward face for the positive slope and outward drip edge.
                T=V[[[0,1,2],[0,2,3],[3,2,4],[3,4,5]]]
                if s<0: T=T[:,::-1]
                b.tri(T[:2],None,None,l,tone(c,1.09+.115*sin(7.5*k+j*.61)))
                b.tri(T[2:],None,None,l,tone(c,.55))
            beam(b,pt(s*a,u)-[0,.16,0],pt(s*a,v)-[0,.16,0],.26,.24,DARK)
        for end in PAIR:
            for k in range(3):
                beam(b,pt(s*a*k/3,end*e)-[0,.12,0],pt(s*a*(k+1)/3,end*e)-[0,.12,0],.33,.24,OAK)
        with b.detail():
            def tile(x0,x1,z0,z1):
                A=U([pt(s*x,z) for x,z in ((x0,z0),(x1,z0),(x1,z1),(x0,z1))])
                A[[1,2],1]+=b.r.uniform(.11,.18)
                A[[0,3],1]+=.06
                join(b,A-[0,.16,0],A,l,tone(c,b.r.uniform(.85,1.54)))
            m=math.ceil(d/.46)
            for j in range(m):
                tile(a-min(.46,a*.29),a+b.r.uniform(.048,.11),-e+d*j/m,-e+d*(j+1)/m-.012)
            m=math.ceil(a/.36)
            for j in range(m-1):
                for t in PAIR: tile(j*a/m,(j+1.18)*a/m,t*(e-.38),t*(e+.08))
    n=math.ceil(d/.72)
    for j in range(n):
        p=pt(0,-e+d*j/n); q=pt(0,-e+d*(j+1)/n+.032)
        beam(b,p,q,.37,.35,tone(c,b.r.uniform(1.14,1.6)),l,.075 if small else 0)

def chimney(b,p,h,i):
    with b.at(p,(0,0,(-1 if i%2 else 1)*(2+i%4))):
        w=.82+.17*(i%3)
        box(b,(0,h*.5,0),(w,h,.82),'73574b','bricks',.06)
        for y,c,s in [(h-1.03,'695952',.09),(h-.36,'51423d',.19),(h-.13,SOOT,.28)]:
            box(b,(0,y,0),(w+s,.17,.82+s),c,S,.036)
        for k in range(6):
            relief(b,(-1)**k*w*.29,h-.57-k*.27,.402,w*.44,.22,.07,STONE[k%3],'brick',.027)
        for k in range(1+i%2):
            x=(k-.5*(i%2))*.43
            box(b,(x,h+.19,0),(.34,.54,.38),'583e34','brick',.03)
            box(b,(x,h+.44,0),(.42,.115,.46),SOOT,S)
            box(b,(x,h+.50,0),(.31,.02,.34),'151416',S)

def base(b,w,d,i,h=2.9,tower=False,barn=False):
    box(b,(0,h*.5,0),(w,h,d),['716961','776d60','776e68'][i%3],'rubble')
    for j in range(4):
        a,t=(w,d) if j%2==0 else (d,w)
        with b.at((0,0,0),(0,j*90,0)):
            with b.detail():
                for k in range(6 if not barn else 2):
                    if j and k in (2,4): continue
                    # Offset the jamb and sill joints from the long runs.
                    edges=[(-a/2+.28,a/2-.28)]
                    if j in (0,2):
                        dx=(-.22 if j==0 else .22)*w if tower else (-1 if i%2 else 1)*w*.24
                        if barn: dx=0
                        r=.33*a if barn else .78
                        if j==0 or not tower: edges=[(edges[0][0],dx-r),(dx+r,edges[0][1])]
                    for u,v in edges:
                        if v-u>.18: course(b,(u+v)/2,(k+.5)*.47,t/2-.018,v-u,.466,max(1,round((v-u)/(1.22+.22*(k%2)))),.105)
            if j%2 and not barn:
                window(b,0,1.58,t/2+.1,.58,.86,0,i%3==0,True)
            if tower:
                for s in PAIR:
                    x=s*(a/2-.57)
                    box(b,(x,1.55,t/2+.22),(.83,3.1,.84),STONE[1],S,.068)
                    box(b,(x,3.18,t/2+.2),(.94,.27,.98),CAP,S,.052)
                    box(b,(x,h*.5+1.57,t/2+.105),(.57,h-3.1,.53),STONE[3],'ashlar',.053)
                if j==0:
                    for s in PAIR:
                        for k in range(8):
                            relief(b,s*(a/2-.57),.22+k*.38,t/2+.615,.798,.37,.071,STONE[(k+s)%5],S,.035,k%3==0)
                        for k in range(3):
                            relief(b,s*(a/2-1.21),3.72+1.27*k,t/2-.01,.68,.29,.067,STONE[(k+s)%5],S,.038,True)
                for y in (3.36,6.04,h-.15): box(b,(0,y,t/2+.09),(a+.35,.21,.38),CAP,S,.04)
                for k in (1,2):
                    for s in (PAIR if (j==0 or (i+j+k)%2) else [0]):
                        window(b,s*a*.213,1.72+k*2.59,t/2,.86 if k==1 else .71,1.51 if k==1 else 1.13,0,(i+k+s+j)%3!=0,True)
            for k in range(6):
                x=a/2-.16
                box(b,(x,.235+k*.475,t/2-.13),(.67 if k%2 else .76,.463,.74 if k%2 else .59),STONE[(k+j)%5],S,.054 if k==0 or (j==0 and k%2) else 0)
    foot(b,w,d)

def dormer(b,x,y,z,a,i):
    with b.at((x,y,z)):
        with b.at((0,0,-.96)):
            b.extr([(-a,0),(a,0),(a,1.31),(0,2.54),(-a,1.31)],2.04,W,OAK)
        window(b,0,.7,.065,.82,.92,0,i%2==0)
        for s in PAIR: beam(b,(0,2.48,.11),(s*a,1.26,.11),.14,.16,CUT)
        with b.at((0,0,-.92)): roof(b,a*2+.43,2.73,1.3,1.44,SLATE,.09,small=True)

def gable(b,w,d,y,rise,c,barn=False,stone=False):
    # Solid loft behind the curved barge boards.
    a=w/2
    with b.at((0,y,0)):
        b.extr([(-a,-.18),(a,-.18),(a,.27),(0,rise-.1),(-a,.27)],d,'ashlar' if stone else W if barn else 'plaster',c)
        for t in (0,180):
            with b.at(r=(0,t,0)):
                z=d/2+.05
                box(b,(0,.12,z),(w+.13,.26,.25),DARK)
                box(b,(0,rise*.56,z),(.23,rise*.81,.23),DARK)
                box(b,(0,rise*.4,z),(.99*a,.19,.23),OAK)
                for s in PAIR:
                    beam(b,(s*a*.78,.16,z),(s*a*.17,rise*.66,z),.17,.2,OAK)
                if barn:
                    box(b,(0,rise*.27,z+.13),(1.56,2.,.19),RUSSET)
                    for s in PAIR: beam(b,(s*.74,.65,z+.24),(-s*.74,2.32,z+.24),.15,.12,DARK)
                else: window(b,0,rise*.237,z+.07,.69,.97,0,t==0,stone)

def woods(b,x,z):
    with b.at((x,0,z)):
        for t in PAIR: box(b,(t*1.18,.59,.65),(.12,1.23,.14),DARK)
        for j in range(4):
            for k in range(7-j):
                x=(k-3+j/2)*.312;y=.155+j*.27
                p=(x,y,b.r.uniform(.86,1.04))
                b.cyl((x,y,.07),p,.158,.153,'bark',OAK,5,smooth=False)
                b.cyl(p,(x,y,p[2]),.129,.135,W,CUT,5,smooth=False,cap=False)
                # visible end grain
                b.tri([[(x,y,p[2]),(x+.153*cos(a),y+.153*sin(a),p[2]),(x+.153*cos(a+TAU/5),y+.153*sin(a+TAU/5),p[2])] for a in np.arange(5)*TAU/5],None,None,W,CUT)

def cottage(b,w,d,i,st):
    dx=(-1 if i%2 else 1)*w*.24
    base(b,w,d,i)
    doorway(b,dx,d/2+.02,i)
    window(b,-dx,1.53,d/2+.128,1.08,1.19,1,True,True)
    if i%2==0: light(b,dx+.95,2.,d/2+.12)
    with b.at(r=(0,180,0)):
        doorway(b,dx,d/2+.03,i,back=True)
        if i%2: woods(b,-dx*.9,d/2)
    clay=['aa9679','9e917c','ac9887','998573'][i%4]
    y=2.9
    for f in range(st):
        jet=.47 if not f else .23
        w+=2*jet; d+=2*jet
        h=2.6
        box(b,(0,y+h/2,0),(w,h,d),clay,'plaster')
        for j in range(4):
            a,t=(w,d) if j%2==0 else (d,w)
            with b.at(r=(0,j*90,0)):
                z=t/2
                box(b,(0,y+.105,z),(a+.32,.31,.32),DARK,W,.046)
                if f==st-1: box(b,(0,y+h-.095,z),(a+.28,.26,.29),OAK,W,.035)
                n=4+(i+j+f)%2
                X=np.linspace(-a/2+.078,a/2-.078,n+1)
                for k,x in enumerate(X):
                    if k<n: box(b,(x,y+h/2,z-.02),(.31 if k==0 else .205,h,.27),OAK,W,.024 if k==0 else 0)
                    if k==n: continue
                    u=(x+X[k+1])/2
                    box(b,(u,y-.135,z-.18),(.26,.29,jet+.63),RUSSET,W,.028 if j==0 and f==0 else 0)
                    if not j and not f:
                        box(b,(u,y-.134,z+jet*.5+.138),(.135,.133,.041),IRON,M)
                        box(b,(u,y-.134,z+jet*.5+.165),(.066,.066,.036),STEEL,M)
                    if not f:
                        beam(b,(u,y-.89,z-jet-.025),(u,y-.19,z+.145),.205,.22,OAK)
                    if k in (0,n-1):
                        s=1 if k==0 else -1
                        beam(b,(u-s*(X[1]-X[0])*.44,y+.22,z+.045),(u+s*(X[1]-X[0])*.43,y+h-.15,z+.045),.18,.18,RUSSET)
                    elif (j==0 and (n==4 or k!=2)) or (j!=0 and k==n//2):
                        window(b,u,y+1.4,z,.89,1.21,1+(f+i+k)%2 if j==0 else 0,(j*2+k+i+f)%4!=1)
                    else:
                        box(b,(u,y+.81,z),((X[1]-X[0]),.16,.21),OAK)
        y+=h
    turn=i in (0,4,7,10,13,16,19)
    a,t=(w,d) if turn else (d,w)
    rise=(d/2+.5)*(1.1+.055*(i%5))
    c=['414855','694138','454851','75483b','4c5054'][i%5]
    with b.at(r=(0,0 if turn else 90,0)):
        gable(b,a,t,y,rise,clay)
        roof(b,a+1,t+.95,y-.22,rise+.34,c,.26+.078*(i%4))
        chimney(b,((-.19 if turn else .19)*a,y+.29*rise,t*(.21 if i%2 else -.26)),rise*.99,i)
        if not turn or i in (4,13,16):
            with b.at(r=(0,-90,0)):
                for x in ([-t*.26,t*.26] if i in (6,11) else [t*(.19 if i%2 else -.2)]):
                    dormer(b,x,y+.75,a*.39,.95+.13*(i%3),i)

def stonehouse(b,w,d,i):
    h=8.4+.8*(i%2);rise=d*.62
    base(b,w,d,i,h,True)
    doorway(b,-w*.22,d/2+.03,i,True)
    light(b,-w*.22+1.1,2.1,d/2+.12)
    window(b,w*.2,1.64,d/2+.116,1.16,1.33,1,True,True)
    with b.at(r=(0,90,0)):
        gable(b,d,w,h,rise,STONE[2],stone=True)
        roof(b,d+.76,w+.33,h-.14,rise+.29,SLATE,.24)
    chimney(b,(-w*.28,h+rise*.44,-.64),rise*.81,i)
    n=4+i%3
    for s in PAIR:
        for k in range(n):
            a=(d+.42)*(1-k/n)
            box(b,(s*w/2,h+rise*(k+.5)/n,0),(.55,rise/n+.04,a),STONE[3],'ashlar')
            box(b,(s*w/2,h+rise*(k+1)/n,0),(.73,.19,a+.17),CAP,S,.044)
    with b.at((w/2+.2,0,-d/2+.5)):
        disc(b,(0,0,0),(0,h+2.,0),1.35,STONE[i%5],'ashlar')
        for y in (.35,3.25,h+1.21,h+1.89):
            disc(b,(0,y-.18,0),(0,y+.14,0),1.41,STONE[2],S,1.54 if y>h else 1.45,False)
        for k in range(5):
            with b.at(r=(0,132-23*k,0)):
                window(b,0,1.72+1.79*k,1.34,.33,.77,0,k%3==1,True)
        tip=h+6.23+.26*(i%4)
        b.lathe([(1.84,h+1.93),(1.86,h+2.15),(1.15,h+3.04),(.16,tip)],'slate',SLATE,24)
        for k in range(3):
            u=.23*k
            disc(b,(0,h+3.04+u*(tip-h-3.04),0),(0,h+3.22+u*(tip-h-3.04),0),1.24-u,'515963','slate',1.08-u,False)
        disc(b,(0,tip-.16,0),(0,tip+.78,0),.185,BRASS,M,.017)

def barnhouse(b,w,d,i):
    base(b,w,d,i,1.2,barn=True)
    box(b,(0,3.1,0),(w,3.8,d),OAK)
    for j in range(4):
        with b.at(r=(0,j*90,0)):
            a,t=(w,d) if j%2==0 else (d,w)
            n=round(a/.39)
            for k in range(n):
                relief(b,a*((k+.5)/n-.5),3.1,t/2-.015,a/n-.014,3.76,.104,tone(RUSSET,b.r.uniform(.66,1.14)),W,.021)
            for x in np.linspace(-a/2,a/2,5):
                box(b,(x,3.03,t/2+.07),(.27,4.12,.3),DARK,W,.032)
            for y in (1.16,3.12,4.92): box(b,(0,y,t/2+.1),(a+.54,.27,.32),DARK,W,.033)
            if j:
                for s in PAIR: beam(b,(s*.12,1.25,t/2+.16),(s*a*.47,3.,t/2+.16),.2,.16,OAK)
    for s in PAIR:
        with b.at((s*w*.17,1.5,d/2+.05)):
            box(b,(0,0,.12),(w*.32,2.9,.31),DARK)
            for k in range(7): relief(b,w*.32*((k+.5)/7-.5),0,.264,w*.32/7-.018,2.86,.1,tone(CUT,b.r.uniform(.63,1)),W)
            for y in (-1.13,1.13): box(b,(0,y,.37),(w*.32,.19,.15),OAK)
            beam(b,(s*w*.14,-1.1,.37),(-s*w*.14,1.1,.37),.2,.13,OAK)
            box(b,(-s*w*.12,.04,.42),(.15,.39,.12),IRON,M)
    window(b,0,4.07,d/2+.2,1.3,1.,1,True)
    rise=d*.72
    with b.at(r=(0,90,0)):
        gable(b,d,w,5,rise,OAK,True)
        roof(b,d+1,w+1,4.91,rise+.22,['694138',SLATE,'514948'][i%3],.37,True)
    box(b,(w/2+.8,5+rise*.75,0),(2.58,.28,.3),OAK,W,.035)
    beam(b,(w/2,5+rise*.44,0),(w/2+1.49,5+rise*.74,0),.18)
    box(b,(w/2+1.9,(5+rise*.75+2.35)/2,0),(.05,5+rise*.75-2.35,.05),CUT,'thatch')
    b.lathe([(.29,0),(.45,.29),(.34,.77),(.054,1.07)],F,'a88a5d',24,(w/2+1.9,1.3,0))
    woods(b,0,-d/2-1.)

def barrel(b,x,z,y=0):
    with b.at((x,y,z)):
        b.lathe([(.322,0),(.405,.45),(.329,.95)],W,'805639',24)
        for h,r in ((.09,.356),(.76,.37)):
            disc(b,(0,h,0),(0,h+.093,0),r,IRON,M,r+.02 if h<.5 else r-.012,False)

def crate(b,p,s=.82):
    with b.at(p,k=s):
        box(b,(0,.5,0),(.95,.98,.95),RUSSET)
        for j in range(4):
            with b.at(r=(0,j*90,0)):
                box(b,(-.435,.5,.478),(.147,1,.106),OAK)
                for y in (.085,.915): box(b,(0,y,.49),(.97,.17,.116),CUT)
                if j%2==0: beam(b,(-.36,.16,.49),(.36,.84,.49),.13,.095,OAK)

def clutter(b,x,z,n,seed):
    r=np.random.default_rng(seed)
    for i in range(n):
        a=r.random()*6.28; q=1.5*r.random()**.5
        u=x+cos(a)*q; v=z+sin(a)*q
        k=r.integers(3)
        if k==0: barrel(b,u,v)
        elif k==1:
            s=.6+.4*r.random()
            with b.at((u,0,v),(0,r.random()*90,0)):
                r.random()
                crate(b,(0,0,0),s)
        else: b.loft([((u,h,v),w,w*.92) for h,w in [(0,.26),(.28,.32),(.56,.18),(.62,.068),(.72,.125)]],F,'a99069',9,sq=.79)

def cart(b,x,z,yaw,i):
    with b.at((x,0,z),(0,yaw,0)):
        box(b,(0,.91,0),(1.54,.17,2.64),OAK,W,.03)
        box(b,(0,.65,0),(2.22,.2,.23),DARK)
        for s in PAIR:
            for k in range(3): box(b,(s*.75,1.08+k*.192,0),(.093,.174,2.62),RUSSET if k!=1 else CUT)
            for t in PAIR: box(b,(s*.79,1.16,t*1.17),(.14,.84,.14),DARK)
            beam(b,(s*.47,.84,-1.28),(s*.54,.74,3.1),.116,.13,RUSSET,W,.022)
            with b.at((s*.97,.625,0),(0,0,90)):
                # Continuous rim, hub, and ten spokes.
                for a in np.arange(24)*TAU/24:
                    def segment(y):
                        return [(r*cos(t),y,r*sin(t)) for r,t in ((.493,a),(.625,a),(.625,a+pi/12),(.493,a+pi/12))]
                    join(b,segment(-.079),segment(.079),W,OAK)
                disc(b,(0,-.065,0),(0,.065,0),.636,IRON,M,cap=False)
                disc(b,(0,-.19,0),(0,.19,0),.138,CUT,W)
                for a in np.arange(5)*pi/5:
                    beam(b,(-cos(a)*.52,0,-sin(a)*.52),(cos(a)*.52,0,sin(a)*.52),.066,.083,RUSSET)
        box(b,(0,.72,0),(1.4,.31,.35),OAK)
        for j in range(3):
            if i%2: disc(b,(-.68,1.36,j*.80-.8),(.68,1.36,j*.8-.8),.37,'ae8d53','thatch')
            else: crate(b,(0,1,j*.77-.77),.74)



def trim(b):
    """Cull surfaces buried inside joinery. Test the centre and three corners
    for an open path out of the joint. Keep glass and terrain unconditionally."""
    from mathutils.bvhtree import BVHTree
    ds=b.k['s']+b.detv.get('s',[])
    p=np.concatenate([x['p'] for x in ds])
    tree=BVHTree.FromPolygons(p.reshape(-1,3).tolist(),np.arange(p.size//3).reshape(-1,3).tolist(),all_triangles=True)
    n=norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
    axis=np.eye(3)[np.argmin(abs(n),axis=1)]
    x=norm(np.cross(n,axis)); z=np.cross(n,x)
    dirs=[n]+[n*.45+.89*(x*cos(i*pi/3)+z*sin(i*pi/3)) for i in range(6)]
    mid=p.mean(1)
    keep=np.concatenate([d['u2'][:,0,1]>0 for d in ds]) | (mid[:,1]<.07)
    keep |= (np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>.62)
    keep |= (np.ptp(p,axis=1).max(1)>3.3)
    cast=tree.ray_cast
    for a in (mid,*(p[:,k]*.956+mid*.044 for k in range(3))):
        o=a+n*.002
        for direction in dirs:
            ix=np.flatnonzero(~keep)
            rays=zip(o[ix].tolist(),direction[ix].tolist())
            keep[ix]=[cast(v,d,1.0)[0] is None for v,d in rays]
    k=0
    for g in (b.k,b.detv):
        if 's' not in g: continue
        for d in g['s']:
            m=len(d['p']); filt=keep[k:k+m]; k+=m
            if not filt.all(): d.update({key:v[filt] for key,v in d.items()})
        g['s']=[d for d in g['s'] if len(d['p'])]
    print('after culling joints',b.count(),flush=True)



def scuff(b,x,z,y,w,d,c,l='dirt'):
    N=10
    P=[(x+w*cos(a)*b.r.uniform(.75,1.13),y,z+d*sin(a)*b.r.uniform(.76,1.15)) for a in np.arange(N)*TAU/N]
    b.tri([[(x,y+.003,z),P[(i+1)%N],P[i]] for i in range(N)],None,None,l,c)

def yard(b):
    box(b,(0,.03,0),(19,.1,15),'80654d','dirt')
    for yaw,L_ in ((90,15),(-90,15),(180,19.2)):
        with b.at(r=(0,yaw,0)):
            z=-9.6 if yaw!=180 else 7.6
            for j,x in enumerate(np.linspace(-L_/2,L_/2,7 if L_==15 else 9)):
                box(b,(x,.62,z),(.22,1.25+.13*sin(x),.22),OAK,W,.032)
                box(b,(x,1.04,z),(.24,.122,.245),IRON,M)
                grass(b,x,z+.16,.08,4)
            for y in (.55,1.):
                for k in range(4):
                    beam(b,((k-2)*L_/4-.06,y,z-.072),((k-1)*L_/4+.06,y+.04*sin(5*k),z-.072),.167,.115,RUSSET)
    for i,x in enumerate((-6,-2,2,6)):
        with b.at((x,0,-4),(0,7-i*5,0)):
            scuff(b,0,.64,.089,1.6,1.28,'583f32')
            box(b,(0,.92,0),(.217,1.85,.22),CUT,W,.034)
            for s in PAIR:
                beam(b,(0,.69,0),(.48*s,.08,.08),.121,.16,OAK)
            if i==2:
                for y in (.44,.91,1.61):
                    box(b,(0,y,0),(.246,.18,.26),DARK,'leather')
                for k in range(9):
                    beam(b,(-.1,.65+k*.112,.11),(.095,.74+k*.106,.11),.025,.016,'c09662')
                continue
            b.lathe([(.175,.81),(.32,1.24),(.355,1.52),(.21,1.69)],'thatch','b09153',24)
            b.loft([((0,y,.025),a,a) for y,a in ((1.63,.093),(1.75,.164),(1.99,.159),(2.1,.067))],F,'87755b',12,sq=.76)
            beam(b,(-.78,1.58,0),(.68,1.36,0),.13,.155,RUSSET,W,.023)
            for y in (1.,1.44,1.7):
                r=.26 if y==1 else .366 if y<1.5 else .14
                disc(b,(0,y,0),(0,y+.067,0),r,DARK,'leather',cap=False)
            for k in range(4):
                with b.at((0,1.32,0),(0,(k-1)*12,0)):
                    beam(b,(-.036,.075,.312),(.024,-.125,.294),.026,.037,SOOT,F)
            beam(b,(-.31,1.57,.19),(.194,1.12,.245),.09,.075,OAK,'leather')
            box(b,(0,1.865,.166),(.22,.052,.054),DARK,'leather')
            for k in range(7):
                v=math.sqrt(.34**2-(k*.094-.282)**2)
                box(b,(-.68+k*.094-.282,1.43,.18),(.089,v*2,.088),OAK if k%2 else RUSSET)
            disc(b,(-.68,1.43,.21),(-.68,1.43,.31),.093,IRON,M,.064)
    for i in range(3):
        with b.at((8.2,1.25,-1+i*3.4),(0,-90,0)):
            for s in PAIR:
                beam(b,(s*.61,-1.21,-.15),(s*.33,.49,-.09),.155,.17,OAK,W,.024)
            box(b,(0,-.53,-.03),(1.41,.21,.21),RUSSET)
            disc(b,(0,0,-.09),(0,0,.2),.75,'ae8c52','thatch')
            disc(b,(0,0,.01),(0,0,.11),.766,OAK,'leather',cap=False)
            for k in range(7):
                x=(k-3)*.113
                h=.86+b.r.uniform(-.15,.2)
                box(b,(x,.12-h*.12,.211),(.114,h,.035),'938068',F)
                with b.at((x,.12-h*.62,.21)): b.extr([(-.057,.03),(.057,.03),(-.027,-.16)],.034,F,'938068')
            for k in range(4):
                x=.205*cos(i+k*2.33); y=.19*sin(i+k*2.33)
                box(b,(x,y,.22),(.051,.073,.035),SOOT)
                beam(b,(x,y,.22),(x+.06,y+.092,.9),.024,.023,CUT)
                beam(b,(x+.044,y+.072,.73),(x+.06,y+.092,.89),.066,.036,'897a60',F)
    with b.at((-8.3,0,3),(0,90,0)):
        for y in (.22,.95):
            box(b,(0,y,0),(3.48,.15,.21),OAK,W,.023)
        for s in PAIR: box(b,(s*1.61,.58,0),(.21,1.16,.5),RUSSET,W,.04)
        for k in range(9):
            x=-1.4+k*.35
            if k%3:
                with b.at((x,0,.14),(0,0,k%5-2)):
                    b.extr([(-.05,1.4),(.05,1.4),(.04,.43),(0,.21),(-.04,.43)],.03,M,'acada7')
                    box(b,(0,1.41,0),(.28,.07,.07),BRASS,M,.015)
                    box(b,(0,1.57,0),(.077,.32,.074),DARK,'leather')
                    box(b,(0,1.75,0),(.094,.081,.094),STEEL,M)
            else:
                box(b,(x,1.21,.16),(.067,2.29,.06),CUT)
                with b.at((x,2.32,.16)): b.extr([(-.095,0),(0,.38),(.095,0)],.045,M,STEEL)
    for k in range(48):
        x,z=b.r.uniform(-8,8),b.r.uniform(-7,7)
        scuff(b,x,z,.084+k*.00007,b.r.uniform(.16,1.14),b.r.uniform(.08,.56),tone('795e48',b.r.uniform(.63,1.22)))

def green(b):
    # A shallow hummock feathered out into the surrounding paving.
    n=47; angles=np.arange(n)*TAU/n
    last=None
    for j in range(6):
        ring=[]
        for a in angles:
            r=(j+1)/6*(1+.08*sin(a*5)+.034*cos(a*13))
            x=9.5*r*cos(a); z=8.2*r*sin(a)
            y=-.036 if j==5 else .116+.06*sin(2*x)*cos(z)+b.r.uniform(-.03,.035)
            ring.append((x,y,z))
            if j in (1,3,4) and abs(x)>.87 and (j>1 or x>0):
                grass(b,x,z,y-.01,5,b.r.uniform(.35,.81))
        for k in range(n):
            f=(k+1)%n
            T=[[last[k],ring[f],ring[k]],[last[k],last[f],ring[f]]] if last else [[(0,.14,0),ring[f],ring[k]]]
            b.tri(T,None,None,'grass',tone('666338',b.r.uniform(.79,1.15)))
        last=ring
    for a in (.6,2.6,4.4):
        with b.at((cos(a)*5.4,.1,sin(a)*4.8),(0,math.degrees(math.atan2(-cos(a),-sin(a))),0)):
            for s in PAIR:
                box(b,(s*.8,.205,0),(.22,.52,.48),STONE[0],S,.04)
                beam(b,(s*.75,.32,-.19),(s*.75,1.06,-.3),.13,.13,DARK)
                box(b,(0,.46,s*.122),(2.07,.105,.23),RUSSET,W,.023)
            box(b,(0,.86,-.24),(2.11,.26,.11),CUT,W,.019)
    for a in np.arange(13)*TAU/13:
        x,z=1.29*cos(a),1.29*sin(a)
        b.rock((x,.145,z),(.286,.137,.216),'mossrock',MOSS,1)
        if abs(x)>.48: grass(b,x*1.13,z*1.18,.12,7,.43)
    for j in range(4):
        n=15 if j<3 else 13
        for k in range(n):
            a=(k+j*.46)*TAU/n
            y=.115+j*.27
            w=1.25 if j<3 else 1.386
            def block(r,h):
                return [(t*cos(u),h,t*sin(u)) for t,u in ((.919,a),(.919,a+.973*TAU/n),(r,a+.973*TAU/n),(r,a))]
            h=y+.263+b.r.random()*.016
            if j<3: join(b,block(w,y),block(w-.031,h),S,STONE[(k+j)%5])
            else:
                join(b,block(w-.049,y),block(w,y+.056),S,STONE[2],1)
                join(b,block(w,y+.056),block(w,h-.058),S,STONE[2],0)
                join(b,block(w,h-.058),block(w-.061,h),S,CAP,2,range(4))
    disc(b,(0,.163,0),(0,.179,0),.946,'202422','glassdark')
    for s in PAIR:
        box(b,(s*1.15,2.18,0),(.264,1.96,.255),OAK,W,.042)
        beam(b,(s*1.15,2.56,0),(s*.54,3.15,0),.143,.151,RUSSET)
        for y in (1.39,2.53): box(b,(s*1.15,y,0),(.29,.14,.29),IRON,M)
        for t in PAIR: beam(b,(s*1.15,3.22,0),(s*1.15,2.95,t*.96),.12,.145,OAK)
    box(b,(0,3.13,0),(3.18,.19,.3),DARK,W,.025)
    disc(b,(-1.33,2.5,0),(1.43,2.5,0),.115,CUT,W)
    box(b,(1.4,2.25,0),(.069,.58,.12),IRON,M)
    box(b,(1.58,2.,0),(.41,.086,.083),RUSSET)
    disc(b,(-.26,2.5,0),(.25,2.5,0),.155,'a28356','thatch')
    box(b,(0,2.07,.127),(.046,.87,.046),CUT,'thatch')
    b.lathe([(.144,0),(.214,.32),(.18,.32),(.132,.054)],W,RUSSET,24,(0,1.3,.127))
    for s in PAIR: beam(b,(0,1.78,.127),(s*.19,1.59,.127),.034,.034,IRON,M)
    with b.at(r=(0,90,0)): roof(b,2.56,3.2,2.78,1.23,SLATE,.095,small=True)

def graves(b,plots):
    box(b,(0,.05,0),(20,.12,34),'605d3d','grass')
    for s in PAIR:
        box(b,(0,.5,s*17.2),(20.6,1.1,.5),STONE[1],'rubble')
        box(b,(0,1.03,s*17.2),(20.6,.17,.63),STONE[0],S)
    box(b,(10.2,.5,0),(.5,1.1,34.8),STONE[1],'rubble')
    assert len(plots)==24
    for i,((u,_,v),rot) in enumerate(plots):
        x,z=u-84,v-38
        k=b.r.integers(4)
        c=tone(STONE[i%5],b.r.uniform(.76,1.14))
        with b.at((x,.08,z),rot):
            with b.at((0,-.065,0),(0,0,7*sin(i*1.4))):
                if k==0:
                    box(b,(0,.7,0),(.23,1.54,.23),c,S,.04)
                    box(b,(0,1.,0),(.83,.22,.226),c,S,.032)
                elif k==3:
                    box(b,(0,.35,0),(1,.73,1),c,S,.065)
                    b.box((0,1.31,0),(.54,1.4,.54),S,c,taper=.53)
                    b.rock((0,2.05,0),(.21,.27,.21),S,c,1)
                else:
                    b.extr([(-.42,0),(.42,0),(.42,.9),(.25,1.11),(0,1.18),(-.27,1.09),(-.42,.89)],.251,S,c)
                    if k==2: box(b,(0,1.05,0),(.95,.17,.34),c,S,.033)
                    relief(b,0,.62,.124,.61,.66,.044,tone(c,.58),S,.09)
                    for s in PAIR: beam(b,(0,.74,.17),(s*.171,.54,.17),.047,.048,c,S)
            box(b,(0,.092,1.13),(.925,.184,1.77),'604f39','dirt',.042)
            grass(b,.41,.44,.11,7,.55)
            grass(b,-.39,1.95,.11,5,.46)

def shrine(b):
    box(b,(0,.65,0),(1.04,1.4,.82),STONE[0],'ashlar',.067)
    for y in (.24,1.34): box(b,(0,y,0),(1.23,.211,.987),CAP,S,.047)
    box(b,(0,2.,-.18),(.94,1.2,.3),DARK)
    for s in PAIR:
        box(b,(s*.468,2.,.231),(.134,1.29,.142),RUSSET,W,.02)
    roof(b,1.54,1.32,2.54,.93,'694138',.08,small=True)
    b.lathe([(.24,0),(.087,.574),(.18,.693),(.068,.82)],'brushed',BRASS,24,(0,1.445,.08))
    for k in range(3):
        x=.311*(k-1); h=.155+.05*sin(5*k)
        box(b,(x,1.44+h/2,.346),(.076,h,.068),'cfb68f','plaster')
        b.rock((x,1.474+h,.346),(.023,.056,.023),'paint','ffac45',1,emit=1.9)
    grass(b,.55,.49,0,7,.49)

def castle_village():
    b=Ward(90)
    b.col,layout,plots,marks=collision('castle_village')
    for i,(x,z,yaw) in enumerate(H):
        w,d=layout[i]
        with b.at((x,0,z),(0,yaw,0)):
            if i in (1,8,12,17,20):
                stonehouse(b,w,d,i)
                b.mark('warm',(-w*.22+1.1,2.1,d/2+.6))
            elif i in (3,14,18): barnhouse(b,w,d,i)
            else:
                cottage(b,w,d,i,1+(i*7%5!=0))
                if i%2==0: b.mark('warm',(w*.24+.95,2.,d/2+.5))
    for i,(x,z) in enumerate(HEAPS): clutter(b,x,z,4+i%3,500+i)
    for args in [(-79,66,12,1),(-34,82,70,2),(58,84,-60,3),(-60,28,0,1),(33,58,100,4)]: cart(b,*args)
    with b.at((-46,0,68)): yard(b)
    with b.at((46,0,68)): green(b)
    with b.at((84,0,38)): graves(b,plots)
    with b.at((-82.97,0,86.15),(0,139,0)): shrine(b)
    with b.at((-83.85,0,63.24),(0,90,0)): woods(b,0,0)
    # Covered drains set into puddles.
    for x,z in [(-82,62),(-81,73),(80,75),(54,85)]:
        scuff(b,x,z,.016,1.21,.65,'454541','glassdark')
        box(b,(x,.028,z),(.77,.04,.53),SOOT,M)
        for j in range(8): box(b,(x-.35+.1*j,.062,z),(.056,.043,.56),STEEL,M)
    # Runoff and damp build up on the sheltered foot courses. Fade by world
    # height, independently of which facade was mirrored or turned.
    for g in (b.k,b.detv):
        for d in g['s']:
            if d['u2'][0,0,0]//1 not in (L[S],L['rubble'],L['ashlar'],L[W]): continue
            x,y,z=d['p'].transpose(2,0,1)
            wet=np.clip(1-y*1.48+.17*np.sin(x*7+z*4),0,1)
            d['c'][...,:3]*=1-wet[...,None]*[.58,.44,.56]
    assert b.anchor==marks
    out(b,'castle_village')

def out(b,name):
    print(name,'before',b.count(),flush=True)
    b.farv=coarse(b,0.8)
    # Keep lit panes above collapsed window reveals at the distance switch.
    for batch in b.farv['s']:
        pane=np.isclose(batch['u2'][:,0,1],.8)
        batch['p'][pane]+=batch['n'][pane]*.19
    if name=='castle_village' or b.count()>89000: trim(b)
    for g in (b.k,b.detv): b.refine(g,5.)
    print('near',b.count(),flush=True)
    if not b.col: b.col=collision(name)[0]
    assert b.count() <= (230000 if name=='castle_village' else 90000)
    b.even();b.save(name,2.5 if name=='castle_village' else 2.,14,split=5.)


def review(name,iteration):
    """A street-level extension to preview.py, using its materials and Cycles."""
    import bpy, runpy
    from mathutils import Vector
    argv=sys.argv; sys.argv=['preview.py','--']
    env=runpy.run_path(os.path.join(HERE,'preview.py')); sys.argv=argv
    scene=env['S']; opt=env['opt']
    scene.cycles.samples=4; scene.cycles.max_bounces=2
    scene.render.threads_mode='AUTO'
    scene.render.resolution_x=760 if iteration>=3 else 640; scene.render.resolution_y=int(scene.render.resolution_x*.65)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models',name+'.glb'))
    meshes=[]; lamps=[]
    for o in list(bpy.data.objects):
        if o.type=='MESH':
            if o.name.split('.')[0] not in ('mesh','det','far'):
                o.hide_render=True; continue
            meshes.append(o)
            opt['_col']=o.data.color_attributes[0].name
            opt['_uv']=o.data.uv_layers[1].name
            for slot in o.material_slots: slot.material=env['material']('s')
        elif o.name.startswith('at_warm'):
            L_=bpy.data.lights.new('lantern','POINT'); L_.color=(1,.43,.11); L_.shadow_soft_size=.23
            light_=bpy.data.objects.new('warm',L_); scene.collection.objects.link(light_)
            light_.location=o.location
            lamps.append(L_)
    bpy.ops.mesh.primitive_plane_add(size=950,location=(0,0,-.006))
    mat=bpy.data.materials.new('earth'); mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.137,.119,.096,1); bpy.context.object.data.materials.append(mat)
    world=bpy.data.worlds.new('air'); scene.world=world;world.use_nodes=True
    sky=world.node_tree.nodes['Background']
    sun=bpy.data.lights.new('sun','SUN'); sun.angle=.087
    light_=bpy.data.objects.new('sun',sun); scene.collection.objects.link(light_)
    camera=bpy.data.cameras.new('camera')
    eye=bpy.data.objects.new('view',camera); scene.collection.objects.link(eye); scene.camera=eye
    village=name.endswith('village')
    views=[
        ('lane',(-78.45,1.64,57.9),(-84.7,3.7,61),16),
        ('distance',(-5,11,45),(-86,5,66),46),
        ('stone',(-78.6,1.63,73),(-85,4.7,70.5),16),
        ('well',(48,1.64,73.7),(46,1.93,68),24),
        ('yard',(-49,1.65,69.7),(-47,1.38,64),24),
        ('graves',(71.5,1.65,34),(80,1.1,37),28),
        ('lofts',(-68,5.3,50),(-86,6.8,64),30),
        ('barn',(-78,1.66,21.3),(-85,3.4,24),19),
    ] if village else [
        ('balance',(10,1.62,64.4),(16.2,1.36,65.6),36),
        ('distance',(-61,8,43),(15,1,76),66),
        ('fish',(10.4,1.67,91.7),(16.2,1.26,90),36),
        ('spice',(-10.6,1.65,64),(-16.2,1.34,65.6),36),
        ('cloth',(-17.8,1.64,64),(-24,1.38,62),36),
        ('butcher',(-18,1.66,84.8),(-24,1.36,86),36),
        ('bread',(18.2,1.68,72),(24,1.34,74),37),
        ('street',(11,1.68,62.2),(18.7,1.49,70),23),
    ]
    def worldp(x,y,z): return Vector((x,-z,y))
    for night in (False,True):
        sky.inputs[0].default_value=(.08,.13,.29,1) if night else (.46,.566,.75,1)
        sky.inputs[1].default_value=.51 if night else .63
        sun.energy=.55 if night else 3.7; sun.color=(.59,.73,1) if night else (1,.855,.69)
        for lamp in lamps: lamp.energy=68 if night else 6
        for k,(tag,p,t,lens) in enumerate(views):
            if iteration==4 and tag not in ('butcher','bread','distance','balance'): continue
            if iteration==2 and tag in ('bread','cloth'): continue
            if night and k>1 and tag not in ('stone','fish'): continue
            for o in meshes: o.hide_render=(o.name.split('.')[0]=='far')!=(tag=='distance')
            light_.rotation_euler=(.95,0,(1.22 if p[0]>t[0] else -1.22))
            eye.location=worldp(*p)
            eye.rotation_euler=(worldp(*t)-eye.location).to_track_quat('-Z','Y').to_euler()
            camera.lens=lens
            scene.render.filepath=os.path.join(env['OUT'],f'{name}_{iteration}_{tag}'+('_night' if night else '')+'.jpg')
            scene.render.image_settings.file_format='JPEG'; scene.render.image_settings.quality=93
            bpy.ops.render.render(write_still=True)



def canvas(b,c,i):
    # Gridded sail with a turned hem. Patches follow the same control points.
    n,m=22,8
    def point(j,k):
        u=j/n;v=min(k/m,1)
        wave=.021*sin(21*u+i)+.012*sin(43*u+i-v)
        fall=(k-m)*(.135+.025*cos(16*u+i)+.009*sin(41*u)) if k>m else 0
        return U([4.24*u-2.12,3.052-.623*v-.155*sin(pi*v)*sin(pi*u)-.067*sin(pi*u)+wave-fall,
                  -1.22+2.62*v+(wave+.012)*(k-m if k>m else 0)])
    def face(j,k): return [point(j,k),point(j,k+1),point(j+1,k+1),point(j+1,k)]
    # Smooth within each fabric panel but retain a hard crease at the turn.
    def normal(j,k,lo,hi):
        v=point(j,min(k+1,hi))-point(j,max(k-1,lo))
        u=point(min(j+1,n),k)-point(max(j-1,0),k)
        return norm(np.cross(v,u))
    for j in range(n):
        for k in range(m+2):
            A=face(j,k)
            B_=[v+[0,-.029,-.029] for v in A]
            top=U(A)[[[0,1,2],[0,2,3]]]
            lo,hi=(0,m) if k<m else (m,m+2)
            normals=U([normal(j+a,k+d,lo,hi) for a,d in ((0,0),(0,1),(1,1),(1,0))])
            b.tri(top,normals[[[0,1,2],[0,2,3]]],None,F,tone(c,.94+.14*(k/m)+.035*sin(j*2.1)))
            b.tri(U(B_)[[[0,2,1],[0,3,2]]],None,None,F,tone(c,.57))
            for a,v in enumerate([j==0,k==m+1,j==n-1,k==0]):
                if v:
                    q=(a+1)%4
                    b.tri([[A[q],A[a],B_[a]],[A[q],B_[a],B_[q]]],None,None,F,tone(c,.71))
    with b.detail():
        for j in range(n): beam(b,point(j,m+2),point(j+1,m+2),.042,.047,tone(c,.57),F)
        for j,k in ((3+i%5,4),(14+i%4,8)):
            patch=tone(['835142','a49473','575343'][i%3],.92)
            for a in range(j,j+3):
                for g in range(k,k+2):
                    A=U(face(a,g))
                    join(b,A-[0,.012,.013],A+[0,.019,.019],F,patch)
            for a in (j,j+3):
                for g in range(k,k+2):
                    p=point(a,g); q=point(a,g+1)
                    for u in (.2,.6):
                        v=p*(1-u)+q*u+[0,.025,.024]
                        beam(b,v-[.042,.014,0],v+[.042,.014,0],.018,.018,'c6ae83',F)

def stallframe(b,c,i):
    for s in PAIR:
        for z,h in ((1.085,2.37),(-1.14,2.96)):
            x=s*1.95
            box(b,(x,h*.5,z),(.201,h+.03,.199),OAK,W,.031)
            box(b,(x,.16,z),(.264,.32,.267),STONE[1],S,.047)
            for y in (.41,h-.21):
                box(b,(x,y,z),(.226,.135,.226),IRON,M,.014)
                box(b,(x,y,z+.119),(.055,.056,.026),BRASS,M)
            beam(b,(x,h-.76,z),(s*1.22,h-.11,z),.129,.14,RUSSET,W,.015)
            beam(b,(x,h-.7,z),(x,h-.17-.18*np.sign(-z),z-.65*np.sign(z)),.141,.135,OAK)
        beam(b,(s*1.95,2.84,-1.23),(s*1.95,2.226,1.26),.15,.16,RUSSET,W,.018)
        for t in PAIR:
            box(b,(s*1.59,.428,t*.393),(.178,.854,.171),OAK,W,.023)
            beam(b,(s*1.59,.21,.41*t),(s*1.05,.8,.41*t),.122,.105,RUSSET)
        box(b,(0,.737,s*.431),(3.56,.191,.155),OAK,W,.021)
        box(b,(s*1.62,.27,0),(.141,.134,1.01),RUSSET)
        box(b,(s*1.83,1.1,-1.12),(.14,2.2,.14),RUSSET)
    for y,z in ((2.16,1.083),(2.806,-1.119),(1.77,-1.05)):
        box(b,(0,y,z),(4.16,.154,.165),DARK,W,.022)
    for j in range(5):
        box(b,(0,.865,(j-2)*.218),(3.7,.11,.212),tone(CUT,b.r.uniform(.79,1.16)),W,.017)
    box(b,(0,.271,0),(3.43,.113,.85),OAK,W,.02)
    for j in range(3):
        box(b,(-1.11+.89*j,.546,.02),(.47,.443,.46),RUSSET)
    # The counter runner turns over the edge, with a curling weighted hem.
    side=(-1)**i
    start=side*(.71+.18*sin(i))
    span=1.18+.41*cos(i*1.74)
    def fold(j,k):
        u=j/16; v=k/3
        x=start+span*(u-.5)
        wave=.039*cos(u*19+v+i)+.021*cos(42*u+i)
        return U([x,.92-v*(.52+.094*sin(i+5*u)+wave),.573+v*(.062+wave)+wave*.38])
    shade=['624139','826946','4f4e3d','534539'][i%4]
    for j in range(16):
        for k in range(3):
            A=U([fold(j,k),fold(j,k+1),fold(j+1,k+1),fold(j+1,k)])
            T=A[[[0,1,2],[0,2,3]]]
            b.tri(T,None,None,F,tone(shade,.9+.1*cos(j)))
            b.tri(T[:,::-1]-[0,0,.026],None,None,F,tone(shade,.68))
        beam(b,fold(j,3),fold(j+1,3),.038,.043,tone(shade,1.3),F)
        if j%2:
            p=fold(j,3)
            beam(b,p,p+[.018,-.075-.026*sin(j),.019],.021,.025,'b99b6e','thatch')
    for j in (0,16):
        for k in range(3): beam(b,fold(j,k),fold(j,k+1),.034,.048,shade,F)
    box(b,(start,.92,.546),(span,.043,.118),shade,F)
    if i!=1:
        crate(b,(-side*1.14,0,.933),.61)
        if i%3==1: crate(b,(-side*1.08,.612,.934),.51)
        if i%3==0: barrel(b,-side*.413,.951)
    for j in (-1,1):
        with b.at((j*1.95,0,1.085)):
            for a in range(3):
                box(b,(0,1.767+a*.05,0),(.224,.047,.223),'88704e','thatch')
            beam(b,(-.108,1.732,.118),(.11,1.891,.118),.039,.032,'ac8d60','thatch')
    for s in PAIR:
        box(b,(s*1.631,.78,.55),(.11,.11,.089),IRON,M,.014)
    canvas(b,c,i)

def basket(b,x,z,r=.31):
    b.lathe([(r*.79,0),(r,.164),(r+.016,.205),(r-.026,.212),(r-.045,.14)],'thatch','997042',24,(x,.92,z))
    disc(b,(x,1.066,z),(x,1.102,z),r+.019,'735533','thatch',cap=False)

def scales(b,x):
    with b.at((x,.92,.15)):
        b.lathe([(.154,0),(.157,.056),(.068,.11),(.046,.16),(.032,.83),(.064,.91),(.012,.975)],M,BRASS,24)
        beam(b,(-.49,.82,0),(.49,.92,0),.038,.045,BRASS,M)
        for s in PAIR:
            x=s*.439; y=.32+s*.047
            for a in (0,2.094,4.189):
                beam(b,(x,y+.54,0),(x+.18*cos(a),y+.061,.18*sin(a)),.013,.014,BRASS,M)
            b.lathe([(.04,0),(.19,.047),(.196,.082),(.174,.082),(.049,.026)],M,'a8804b',24,(x,y,0))
        for j in range(3):
            x=.185+j*.107
            disc(b,(x,.002,.25),(x,.091+j*.029,.25),.047,IRON,M,.036)



def fish(b,x,y,z,hung=False):
    with b.at((x,y,z),(0 if hung else 90,0,0)):
        b.loft([((0,h,0),r,d) for h,r,d in [(-.32,.018,.013),(-.23,.09,.057),(-.085,.111,.065),(.18,.04,.022),(.22,.026,.015),(.33,.115,.011)]],
               'paint','7b878c',12,sq=.84,tints=['a6a49b','909faa','697d86','4e626b','596368','637179'])
        for s in PAIR:
            box(b,(s*.054,-.236,.048),(.022,.028,.019),'201f22',M)
            with b.at((s*.06,-.035,0),(0,0,-s*21)): b.extr([(-.045,-.063),(.045,-.04),(.018,.135)],.028,M,'525d5e')

def loaf(b,x,z,y,c):
    with b.at((x,y+.052,z),(22,b.r.uniform(-9,9),0)):
        b.loft([((0,h,0),r,r*1.81) for h,r in [(0,.112),(.078,.162),(.153,.13),(.20,.061)]],'paint',c,16,sq=.79)
        for j in range(3):
            z=(j-1)*.115
            beam(b,(-.068,.204-.019*(j%2==0),z-.03),(.059,.201-.022*(j%2==0),z+.041),.032,.037,'d3a769','paint')

def pot(b,x,y,z,s,c):
    with b.at((x,y,z),k=s):
        b.lathe([(.13,0),(.225,.145),(.22,.273),(.126,.389),(.105,.453),(.14,.48)],'paint',c,24,cap=False)
        disc(b,(0,.46,0),(0,.51,0),.143,tone(c,1.24),'paint')
        disc(b,(0,.51,0),(0,.515,0),.11,SOOT,'paint')
        for t in PAIR:
            beam(b,(t*.136,.415,0),(t*.254,.36,0),.037,.043,c,'paint')
            beam(b,(t*.254,.36,0),(t*.209,.211,0),.037,.043,c,'paint')

def cut_joint(b,x,y,z,s):
    with b.at((x,y,z),k=s):
        b.loft([((0,h,0),r,r*.79) for h,r in [(0,.117),(.09,.218),(.32,.198),(.48,.104),(.57,.054)]],
               'leather','743830',14,sq=.87,tints=['b57457','884634','733026','9b5e44','b48759'])
        disc(b,(0,.551,0),(0,.686,0),.035,'ddc49c','paint',.053)
        for h,r in ((.17,.221),(.488,.109)):
            disc(b,(0,h,0),(0,h+.024,0),r,'c39a68','thatch',r-.009,False)

def wares(b,k,i):
    # A broad display at counter level and a different silhouette on each rail.
    if k==2:
        cloth=['805342','686d54','9e8868','4c5260','523131','968054']
        for j in range(12):
            x=(j%6-2.5)*.55
            with b.at((x,.92+.135*(j//6),.016)):
                box(b,(0,.065,0),(.521,.13,.86),cloth[(i+j*5+j//6)%6],F,.042)
                box(b,(.125,.067,0),(.04,.14,.872),'ad9068','thatch')
        for j in range(6):
            x=-1.42+j*.56
            disc(b,(x,1.336,-.412),(x,1.336,.411),.149,cloth[(j+i)%6],F)
            disc(b,(x,1.336,.411),(x,1.336,.462),.052,OAK,W)
            box(b,(x,1.664,-1.011),(.546,1.51-.099*(j%3),.073),cloth[(j+1)%6],F,.024)
            box(b,(x,2.4,-1.052),(.137,1.,.04),OAK,W)
    elif k==3:
        for j in range(11):
            pot(b,(j%6-2.5)*.587,.92,.254 if j<6 else -.263,b.r.uniform(.69,1.14),['a1583b','674232','8c745b','724335'][j%4])
        for j in range(3): pot(b,-1.+j*.86,0,.981,1.58+.135*j,['955636','6c4132','886041'][j])
    elif k==4:
        box(b,(0,.959,.018),(3.52,.072,.915),'596063','slate',.028)
        for j in range(10):
            # The eyes and lateral fins face up on the slab.
            with b.at((0,1.067,0),(0,0,180)): fish(b,-1.49+j*.33,0,.031+.057*sin(j))
        for j in range(7):
            x=-1.53+.51*j
            fish(b,x,1.353-.056*cos(j),-.96,True)
            box(b,(x,1.693,-.96),(.028,.238,.028),CUT,'thatch')
    elif k in (1,6):
        if k==6:
            for j in range(6):
                x=-1.45+j*.574
                cut_joint(b,x,1.025,-.984,.97)
                box(b,(x,1.72,-.976),(.02,.21,.025),CUT,'thatch')
                # Cut ends tipped toward the customer. A little rind, fat,
                # dark cured meat and the pale offset bone in cross section.
                with b.at((x,1.12,.249+.084*sin(j)),(-83,7*cos(j*3),0),k=.91+.066*cos(j)):
                    b.loft([((u,h,0),r,.89*r) for u,h,r in [(0,0,.212),(0,.17,.232),(.023,.36,.178),(.055,.53,.062)]],
                           'leather','743928',16,sq=.89)
                    for u,v,h,r,c in [(0,0,-.003,.19,'d79e76'),(.008,.009,-.005,.162,'944235'),(-.044,.047,-.007,.039,'edcca2')]:
                        ring=[(u+r*cos(a),h,v+r*.9*sin(a)) for a in np.arange(24)*TAU/24]
                        b.tri([[(u,h,v),ring[k-1],ring[k]] for k in range(24)],None,None,'paint',c)
                    disc(b,(.055,.523,0),(.06,.67,0),.041,'daba8d','paint',.06)
                box(b,(x,.928,0),(.55,.026,.93),'917156')
        else:
            for j in range(7):
                x=-1.478+j*.487
                loaf(b,x,.232,.92,['b66c33','be8342','99592d'][j%3])
                loaf(b,x,-.277,1.122,['96542e','bd7a39'][j%2])
                box(b,(x,1.021,-.299),(.484,.202,.44),OAK)
            for j in range(5):
                x=-1.28+j*.64
                b.lathe([(.086,0),(.142,.12),(.088,.31),(.041,.371)],F,'a68155',12,(x,1.342,-1.))
                box(b,(x,1.71,-1.),(.029,.167,.032),CUT)
    elif k==5:
        for j in range(6):
            x=-1.46+j*.57
            with b.at((x,.92,0)):
                b.lathe([(.221,0),(.21,.153),(.137,.25),(.033,.29)],M,'5c6061',24)
                box(b,(0,.078,.218),(.039,.18,.045),BRASS,M)
                disc(b,(0,.061,0),(0,.102,0),.227,STEEL,M,cap=False)
        for j in range(4):
            x=-1.34+j*.9
            disc(b,(x,1.75,-1.024),(x,1.75,-.927),.398,IRON,M)
            disc(b,(x,1.75,-.931),(x,1.75,-.895),.359,['594139','4a4236'][j%2],W)
            disc(b,(x,1.75,-.897),(x,1.75,-.762),.131,STEEL,M,.056)
    else:
        if k==8:
            scales(b,.91)
            with b.at((0,0,.03)): light(b,0,1.888,0)
            box(b,(0,2.2,.673),(.092,.104,.921),OAK)
            b.mark('warm',(0,1.9,.3))
            for j in range(5):
                pot(b,-1.5+(j%3)*.512,.92,.23-.48*(j//3),.8,['604235','85533b'][j%2])
        else:
            spice=k==9
            for j in range(5):
                x=-1.41+.707*j
                basket(b,x,.158)
                if spice:
                    b.lathe([(.269,0),(.195,.078),(.037,.218)],'dirt',['98502e','927042','86432d','6e623c','a77c4b'][j],24,(x,1.099,.158))
                else:
                    for u in range(9):
                        a=u*2.4
                        r=.167 if u<5 else .091
                        b.rock((x+r*cos(a),1.114+.111*(u//5),.158+r*sin(a)),(.104,.123,.107),'paint',tone(['884335','99904f','a0693e','7f7638','9e552f'][(i+j)%5],b.r.uniform(.8,1.21)),1,.06,1,1,smooth=True)
            for j in range(7):
                x=-1.51+j*.5
                b.lathe([(.157,0),(.211,.148),(.157,.36),(.061,.45),(.1,.52)],F,'95805d',10,(x,.92,-.346))
                if k==7:
                    for t in range(8):
                        a=.79*t
                        b.card((x,1.38,-.35),(.47*cos(a),1,.48*sin(a)),(sin(a),0,-cos(a)),.29,.51,'fern','737445',(0,1,0))

def castle_market():
    b=Ward(71)
    for i,(x,z,yaw,k,_) in enumerate(plan.MARKET):
        with b.at((x,0,z),(0,yaw,0)):
            stallframe(b,['765044','ab956e','5b6152'][(i+i//4)%3],i)
            wares(b,k,i)
    for i,(x,z) in enumerate(STOCK): clutter(b,x,z,4,40+i)
    for g in (b.k,b.detv):
        for d in g.get('s',[]):
            x,y,z=d['p'].transpose(2,0,1)
            ground=np.clip(1.-y*1.5,0,1)
            d['c'][...,:3]*=1.-ground[...,None]*[.44,.41,.39]
            if int(d['u2'][0,0,0])==L[F]:
                stain=np.clip((.86-y)*1.75,0,1)*(.76+.22*np.cos(z*18))
                d['c'][...,:3]*=1.-stain[...,None]*[.43,.45,.5]
    out(b,'castle_market')

if __name__=='__main__':
    castle_village()
    castle_market()
    if '--' in sys.argv and 'review' in sys.argv[sys.argv.index('--')+1:]:
        review('castle_village',3)
        review('castle_market',3)











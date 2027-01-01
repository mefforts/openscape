"""The ten wayfinders. Run in background Blender. Options after --:
country names to select sites, --check for counts only, --verify to check
original collision and pivots, --quick to omit AO during studies.
--shots=hero,foot,far,night or --round=TAG for all six views and a sheet.
--review renders existing GLBs. --sheets collects the individual PNGs.
"""
import zlib
import os,sys,math,contextlib,runpy
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,mathutils
from kit import B,rot,frame,norm,np,GAME,hexc,SC,CARDS,L
from math import sin,cos,radians as rad,pi,sqrt,atan2,degrees
from PIL import Image
A=np.array
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out=os.path.join(GAME,'..','pictures')
W='planks'; M='brushed'; P='paint'; G='gold'; F='fabric'; S='flagstone'
oak='b5906a'; dark='503934'; ink='222630'; brass='ae8048'; lit='ffac58'; honey='ffdf99'
ironwork='343435'; edge='b8a784'; bronze='65503b'
jobs={}
def site(fn):
    jobs[fn.__name__]=fn
    return fn
@contextlib.contextmanager
def piece(key='',p=(0,0,0)):
    global b
    old=b
    if key not in parts: parts[key]=(B(512+len(parts)),p)
    b=parts[key][0]
    if far:
        with b.far(): yield
    else: yield
    b=old
def at(*a,**kw): return b.at(*a,**kw)
def yaw(d,p=(0,0,0)): return b.at(p,(0,d,0))
def point(d,r,y=0): return (r*sin(rad(d)),y,r*cos(rad(d)))
def box(p,s,c,l=M,v=0,e=0,col=False,t=1):
    b.box(p,s,l,c,0 if far else v,emit=e,taper=t)
    if col and not far: b.colbox(p,s)
def block(p,s):
    if not far:b.colbox(p,s)
def spline(seq,steps=3):
    """Hermite interpolation with short tangents at sharp changes of direction."""
    a=A(seq,float)
    d=np.diff(a,axis=0)
    m=np.gradient(a,axis=0)
    length=np.linalg.norm(d[:,:3],axis=1)
    m[1:-1]*=np.minimum(1,np.minimum(length[:-1],length[1:])/(np.linalg.norm(m[1:-1,:3],axis=1)+1e-6))[:,None]
    t=np.arange(steps)[:,None,None]/steps
    p=a[:-1]+(3-2*t)*t*t*d+t*(1-t)*((1-t)*m[:-1]-t*m[1:])
    return np.vstack((p.transpose(1,0,2).reshape(-1,a.shape[1]),a[-1]))

def sides(n,r):
    if far:return n
    return max(n,40 if r>=10 else 32 if r>=5 else 24 if r>=2 else 12 if r>=1 else 5)

def rod(a,z,r,c,l=M,t=None,n=8,e=0,cap=True):
    t=r if t is None else t
    tube([(*a,r),(*z,t)],c,l,sides(n,max(r,t)),e,cap)

def spin(p,pr,c,l=M,n=16,e=0,cap=True):
    x,y,z=p
    tube([(x,y+h,z,r) for r,h in pr],c,l,sides(n,max(q[0] for q in pr)),e,cap)

def tube(seq,c,l=M,n=10,e=0,cap=True,smooth=True,sq=1,steps=1):
    # Keep a known number of radial samples, even on small castings.
    if steps>1 and not far:seq=spline(seq,steps)
    rings=[(p[:3],p[3],p[-1],None) for p in seq]
    if not far and cap and min(seq[0][3],seq[-1][3])>1.4 and len(seq)==2:
        a,z=A(seq[0],float),A(seq[1],float)
        h=np.linalg.norm(z[:3]-a[:3]);k=min(.12,h*.17,a[3]*.08,z[3]*.08)
        rings=[(a[:3],a[3]-k,a[3]-k,None),((a+(z-a)*k/h)[:3],a[3],a[3],None),
               ((z+(a-z)*k/h)[:3],z[3],z[3],None),(z[:3],z[3]-k,z[3]-k,None)]
    b.loft(rings,l,c,n,True,emit=e,cap=cap,sq=sq,us=max(1,round(np.mean([q[1]+q[2] for q in rings])*pi/SC.get(l,2))))
    data=(b.detv if b.det and not far else b.cur)['s'][-1]
    # kit chooses winding from the end-to-end chord. Check on the actual
    # outward normals instead for loops, tight bends and descending paths.
    p=data['p']
    flip=(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])*data['n'].mean(1)).sum(1)<0
    if flip.any():
        for key,v in data.items():
            v=v.copy(); v[flip]=v[flip,::-1]; data[key]=v

def oval(p,s,c,l=M,n=12,e=0,smooth=True):
    x,y,z=p;w,h,d=s
    m=5 if far or n<10 else 8 if n<20 else 13
    tube([(x,y+h*sin(t),z,w*cos(t),d*cos(t)) for t in np.linspace(-1.568,1.568,m+1)],c,l,n,e,False)

def beam(a,z,w,d,c,l=W,v=0,e=0,col=False):
    a=A(a);z=A(z);u=z-a
    with at((a+z)/2,(-degrees(atan2(u[1],math.hypot(u[0],u[2]))),degrees(atan2(u[0],u[2])),0)):
        box((0,0,0),(w,d,np.linalg.norm(u)),c,l,v,e,col)
def ring(p,r,w,h,c,l=M,n=24,e=0,vertical=False):
    # Continuous turned moulding. The raised arrises use the shader's
    # worn-edge flag. Small hoops have a rectangular section.
    with at(p,(90 if vertical else 0,0,0)):
        if not far and r>4:n=max(n,32 if r<10 else 48)
        k=min(.16,w*.21,h*.22) if min(w,h)>.53 and n>=16 and not far else 0
        x,y=w/2,h/2
        pr=[(x,-y+k),(x,y-k),(x-k,y),(-x+k,y),(-x,y-k),(-x,-y+k),(-x+k,-y),(x-k,-y)] if k else [(x,-y),(x,y),(-x,y),(-x,-y)]
        a=np.arange(n)*2*pi/n;v=np.stack([np.sin(a),a*0,np.cos(a)],1)
        Q=A([v*(r+u)+[0,t,0] for u,t in pr])
        i,j=np.indices((len(pr),n));u=(i+1)%len(pr);f=(j+1)%n
        T=np.stack([Q[i,j],Q[i,f],Q[u,f],Q[i,j],Q[u,f],Q[u,j]],2).reshape(-1,3,3)
        D=np.roll(A(pr),-1,0)-pr
        N=norm(D[:,1,None,None]*v[None]-D[:,0,None,None]*A([0,1,0]))
        N=np.stack([N[i,j],N[i,f],N[i,f],N[i,j],N[i,f],N[i,j]],2).reshape(-1,3,3)
        b.tri(T,N,None,l,c,emit=e)
        if k:
            q=(b.detv if b.det else b.k)['s'][-1]
            q['u2']=q['u2'].copy();q['u2'].reshape(8,-1,2)[1::2,:,0]+=.25
def disc(p,r,d,c,l=M,n=16,e=0):
    x,y,z=p;rod((x,y,z-d/2),(x,y,z+d/2),r,c,l,n=n,e=e)
def gem(p,s,c=lit,e=1,l=P):
    # Inset bosses and ember fragments
    with at(p,(0,0,17)):
        b.poly([(s*.58*cos(t*pi/3),s*.58*sin(t*pi/3),0) for t in range(6)]+[(0,0,-s*.24),(0,0,s*.31)],
               [(i,(i+1)%6,k) for i in range(6) for k in (6,7)],l,c,emit=e)

def sprig(p,size,colors=('536234','798040','475a37'),n=6,cell='fern',down=False):
    for i in range(n):
        t=rg.uniform(0,2*pi);k=size*rg.uniform(.51,1.25)
        b.card(p,(sin(t)*.68,-1 if down else rg.uniform(.28,1.25),cos(t)*.68),
               (cos(t),rg.uniform(-.42,.42),-sin(t)),k*.81,k,cell,rg.choice(colors),
               nrm=(sin(t)*.5,.86,cos(t)*.5),wind=.12,bend=.47)

def drift(p,size=1,layer='mossrock',colors=('625e50','71705a','504e40','817356'),green=True,n=9):
    with at(p,k=size):
        for j in range(n):
            u=rg.uniform(.3,.91) if j else 1.32
            pos=(rg.normal()*.96,-u*.17,rg.normal()*.64)
            b.rock(pos,(1.47*u,u*rg.uniform(.48,1.12),u),layer,rg.choice(colors),1,cuts=4)
            if green and j%3==1:sprig(pos,rg.uniform(.7,1.54))

def joint(p,r=.14,c=edge):
    with b.detail():
        b.poly([(p[0]+r*cos(t*pi/3),p[1]+r*sin(t*pi/3),p[2]) for t in range(6)]+[(p[0],p[1],p[2]+r*.77)],
               [(i,(i+1)%6,6) for i in range(6)],M,c,orient=False)

def courses(p,r,levels,n,colors,layer='ashlar',skip=()):
    with at(p):
        for j,(lo,hi) in enumerate(zip(levels,levels[1:])):
            for i in range(n):
                if i in skip:continue
                with yaw((i+j*.48)*360/n):
                    a=r+rg.uniform(-.12,.19);k=180/n-rg.uniform(.06,.34)
                    b.prism([(sin(rad(d))*u,cos(rad(d))*u) for d,u in [(-k,a-1),(-k,a),(k,a),(k,a-1)]],
                            lo+.025,hi-.019,layer,rg.choice(colors),bev=.075)

def vine(p,h):
    x,y,z=p
    path=[(x+.37*sin(i*1.7),y-i*h/6,z+.22*sin(i*1.2),.16-i*.021) for i in range(7)]
    tube(path,'545334','bark',5,cap=False)
    for i,q in enumerate(path[:-1]):
        sprig(q[:3],rg.uniform(1.2,2.3),n=3,cell='vine',down=True)

def stairs(p,h,length,width,c,l=S,angle=0):
    if far:return
    with yaw(angle,p):
        N=math.ceil(h/.28)
        for i in range(N):
            y=h*(i+1)/N
            with b.detail():
                for a in (-1,1):
                    box((a*width*.407,y-.063,-length*i/N),(width*.18,.105,.079),edge if i%4 else bronze,M)
                    joint((a*width*.43,y-.06,-length*i/N+.04),.04)
            box((0,y/2-.12,-length*(i+.5)/N),(width,y+.24,length/N+.025),hexc(c)*rg.uniform(.81,1.14),l,.073,col=True)
        for a in (-1,1):
            x=a*(width/2+.18)
            beam((x,0,0),(x,h,-length),.38,.48,brass,M,.081,col=True)
def light(p,k=1,c=lit,warm=False):
    if far:return
    with at(p,k=k):
        spin((0,0,0),[(.26,-.54),(.4,-.31),(.39,.28),(.27,.5)],c if warm else 'e6ab69',F,8,.92 if warm else .34)
        for a in (-1,1):
            spin((0,a*.43,0),[(.46,-.09),(.5,.025),(.25,.19)],ironwork,M,8)
        with b.detail():
            for i in range(4):
                with yaw(i*90+45):box((0,0,.387),(.068,.91,.08),bronze)
            ring((0,.65,0),.136,.046,.051,brass,n=8,vertical=True)
        if warm:b.mark('warm',(0,0,0))
def ladder(p,h,w,tilt=0):
    if far:return
    with at(p,(-tilt,0,0)):
        for a in (-1,1):box((a*w/2,h/2,0),(.22,h,.26),oak,W,.04)
        for y in np.arange(.38,h,.49):box((0,y,0),(w+.23,.13,.18),'f3ca82',W)
def wheel(r,d,wood,metal,num=12,paddles=False):
    if far:
        ring((0,0,0),r,1.7,d,wood,W,12,vertical=True)
        for a in range(0,180,45):
            with at(r=(0,0,a)):box((0,0,0),(1.25,2*r,d*.5),metal)
        return
    for a in (-1,1):
        ring((0,0,a*d*.42),r,1.45,.64,wood,W,32,vertical=True)
        ring((0,0,a*(d*.42+.32)),r+.24,.36,.18,metal,n=32,vertical=True)
    disc((0,0,0),r*.23,d+1.1,metal)
    disc((0,0,0),r*.15,d+1.6,wood,W)
    disc((0,0,0),r*.065,d+1.9,brass)
    for i in range(num):
        with at(r=(0,0,360*i/num)):
            box((0,r*.5,0),(.8,r,d*.5),wood,W,.1)
            beam((0,r*.54,0),(r*sin(2*pi/num),r*cos(2*pi/num),0),.42,d*.4,metal,M)
            box((0,r+.42,0),(1.35,1.65,d+1) if not paddles else (2,2.9,d+1.8),wood,W,.09)
            disc((0,r,d*.5+.15),.3,.4,metal,n=8)
            joint((0,r*.68,d*.25),.26)
def cottage(p,w,h,d,c,roof,angle=0):
    with yaw(angle,p):
        box((0,h/2,0),(w,h,d),c,'plaster',.12,col=True)
        b.extr([(-w*.5,h-.1),(w*.5,h-.1),(0,h+w*.43)],d,W,oak)
        for a in (-1,1):
            beam((0,h+w*.45,0),(a*w*.64,h-w*.1,0),d+1.7,.67,roof,'shingle',.09)
            box((a*w*.45,h*.5,d*.5),(.4,h,.4),dark,W)
        box((w*.28,h+w*.39,-d*.22),(1.1,3.6,1.2),'88524a','brick',.09)
        box((w*.28,h+w*.39+1.7,-d*.22),(1.5,.52,1.55),ink)
        for a in (-1,1):
            with yaw(a*90+90):
                for x in (-w*.24,w*.24):
                    box((x,h*.54,d*.5+.06),(w*.25,h*.55,.3),dark,W)
                    for j in (-1,1):box((x+j*w*.053,h*.54,d*.5+.22),(w*.085,h*.43,.16),lit,P if country=='greywater' else F,e=.82 if country=='greywater' else .54 if p[1]<12 else .17)
                if country=='greywater':gem((0,h+w*.14,d*.5+.06),.94,honey,.7)
                else:box((0,h+w*.14,d*.5+.06),(.68,.89,.13),ink,W)

@site
def amberwood():
    bark='664134'
    with piece():
        with at((0,0,-9)):
            tube([(0,-6,0,11),(0,2,0,9),(0,12,0,6.7),(-1,25,-1,6.4),(0,39,-2,7),(1,49,-3,4)],bark,'bark',8 if far else 40,steps=6)
            if not far:
                block((0,13,0),(11.7,38,11.7))
                for i in range(20):
                    a=i*18
                    col=rg.choice(['794c37','533832','89563a','654234'])
                    path=[]
                    for k,(h,r,w) in enumerate([(0,7.76,1.64),(5,7.35,1.38),(12,6.17,1.18),(21,5.91,1.08),(30,6.16,1.2),(39,6.34,1),(47,4,.41)]):
                        q=A(point(a+h*.96+12*sin(h*.21+i*.24),r,h))+[sin(h*.14)*.75,0,-.061*h]
                        path.append((*q,w*rg.uniform(.6,1.19)))
                    tube(path,col,'bark',8,steps=2)
                    if i%3==0:
                        with yaw(a):
                            drift((0,0,8),.84,n=6)
                            sprig((0,.14,8.45),1.94)
                # Cavities with rolled callus lips, amber resin and shelf fungi
                for i,(a,y,r,k) in enumerate([(4,5,8.19,1),(88,9,7.41,.74),(-33,18,6.69,1.14),(166,28,8.61,1.22)]):
                    with yaw(a):
                        with at((0,y,r),(0,0,12-i*9),k=(k,1.68*k,k)):
                            oval((0,0,0),(2.02,2.05,.54),'291f1b','bark',20)
                            ring((0,0,.22),1.98,.7,.77,'865337','bark',24,vertical=True)
                            tube([(-1,-1,.29,.3),(0,-1.47,.54,.23),(.91,-1.36,.47,.1)],'d38735',P,8,.29)
                        for j in range(6):
                            oval((2+.32*sin(j*2),y-2+j*.68,r+.18),(.76+.3*sin(j),.22,.72),'925935' if j%2 else 'ae7950','bark',9)
                for i in range(6):
                    with yaw(112+i*38):
                        tube([(0,8,5,3),(1,3,10,2.3),(3,.6,14,1.6),(3,-6,17,1)],bark,'bark',14,steps=3)
                        block((1,-.6,11),(4,5,8))
                        for j in (-1,1):
                            tube([(j,8,5,1.61),(1+1.34*j,3,10,1.16),(3+1.41*j,.61,14,.6),(4+2.8*j,-.25,17,.19)],'7b5037','bark',8,steps=2)
                            drift((3+1.8*j,0,14),.92,n=4)
                for a in (-1,1):
                    with yaw(a*23):
                        spin((0,0,15),[(1,-6),(1,.47),(.56,.65),(.43,2.5),(.88,2.7)],'7a3941',W,8)
                        block((0,-1.5,15),(1.4,8,1.4))
                        light((0,3.42,15),1.52)
                        drift((a*.44,0,15.39),.61,n=7)
                        for j in range(7):
                            x=a*(1.2+j*.68);z=14+b.r.uniform(-1,1)
                            oval((x,.38,z),(.58,.7,.59),'a85225' if j%2 else '863722',P,7)
                            rod((x,.89,z),(x+.1,1.3,z),.09,'626137')
                            sprig((x,.06,z+.36),1.08,('866128','69402a','874123'),10,'broad')
                            if j%2:drift((x,0,z+.28),.43,n=4)
                # cantilevered stair on a single full turn with a viewing deck
                for i in range(112):
                    with yaw(i*3.25):
                        y=(i+1)*.20
                        box((0,y-.16,11.9),(.83,.32,4.2),oak if i%4 else '8e6848',W,col=True)
                        if i%4==0:
                            box((0,y+.45,13.8),(.21,1.65,.22),dark,W)
                            beam((0,y-2.4,6),(0,y-.3,13.8),.35,.53,oak)
                            beam((0,y+1.2,13.8),point(13,13.8,y+2),.19,.16,brass,M)
                            if i%12==0:light((0,y+1.58,13.8),.61,warm=i in (0,36,72))
                box((5,21.98,12),(8,.84,5),oak,W,.1,col=True)
                for x in (2,8):
                    beam((x*.6,15,4),(x,21.66,14),.63,.76,oak,W,.08)
                    box((x,23,14),(.38,1.8,.4),dark,W)
                    light((x,24.24,14),1.18)
                box((5,23.65,14),(6,.22,.28),brass)
                for j in range(7):
                    with yaw(51*j):
                        oval((0,13+j*3,6.26),(1.91,2.4,1.52),bark,'bark',14)
                        sprig((0,13+j*3,7.41),2.62,('704323','b96326','997137'),10,'broad')
        # antler-like fork and secondary broken boughs
        for a in (-1,1):
            y=62+a*4
            tube([(0,32,-10,6),(8*a,43,-11,5),(19*a,49,-8,4.4),(24*a,y-4,-5,3),(24*a,y+7,-2,2.2),(31*a,y+13,0,1)],bark,'bark',7 if far else 24,steps=4)
            tube([(18*a,48,-8,3.6),(32*a,52,-6,2.7),(41*a,61,-9,1.5),(44*a,71,-12,.42)],bark,'bark',5 if far else 20,steps=4)
            tube([(24*a,y,-4,2.9),(17*a,68,7,2.2),(9*a,71,15,1.7),(0,72,21,1.4)],'724933','bark',5 if far else 20,steps=4)
            if far:
                for x,h,z in [(41,60,-9),(24,y+4,-2)]:
                    b.rock(((x+5)*a,h+4,z+5),(4.3,1.8,4.7),'forest','833e20',1,cuts=0)
                continue
            for x,h,z in [(41,60,-9),(31,y+12,0),(24,y+4,-2),(34,54,-7),(14,69,10)]:
                for j in (-1,1):
                    q=b.r.uniform(3,7)
                    tube([(x*a,h,z,1.1),((x+5*j)*a,h+q*.38,z+4*j,.6),((x+6*j)*a,h+q,z+6*j,.14)],bark,'bark',7)
                    if (x+j)%4:
                        for k in range(7):
                            sprig(((x+6*j)*a+rg.uniform(-1,1),h+q-rg.uniform(0,2),z+6*j),rg.uniform(2.3,4.1),('b34f1a','9d391c','bb7826','984b21'),7,'broad')
                    else:
                        for k in range(4):
                            tube([((x+5*j)*a,h+q*.38,z+4*j,.32),((x+6*j)*a+k*.32,h+q+rg.uniform(-.6,1.2),z+6*j,.048)],oak,'bark',6)
            for j in (0,3):
                x=(31+j*1.58)*a;h=51+j*1.8;z=-6-j*.54
                if j==0:
                    rod((x,h,z),(x,h-7,z),.13,bronze)
                    light((x,h-7,z),1.35)
        rod((0,70,21),(0,74,21),1.8,brass)
    with piece('lantern',(0,72,21)):
        rod((0,0,0),(0,-8,0),.55,ink)
        pr=[(7,-38),(12,-35),(15,-29),(16,-23),(14,-16),(10,-12),(6,-10)]
        if not far:pr=spline(pr,2)
        spin((0,0,0),pr,'db8135',F,10 if far else 48,.55,False)
        spin((0,0,0),[(17,-14),(10,-9),(3,-7),(1,-5)],bronze,M,10 if far else 40)
        spin((0,0,0),[(1,-46),(2,-40),(9,-39),(11,-36)],ironwork,M,8 if far else 32)
        if far:
            for j in range(10):
                with yaw(j*36):tube([(0,y,r,.68) for r,y in pr],ironwork,M,4,cap=False)
        if not far:
            for i in range(24):
                with yaw(i*15):
                    tube([(0,y,r,.37 if i%2 else .63) for r,y in pr],bronze if i%2 else ironwork,M,6)
                    for j in range(3):
                        with at((0,-13.61+j*2,15.48-3.9*j),(-61,0,0)):
                            box((0,0,0),(4.21-j*.93,.61,4.9),rg.choice(['654839','47362c','564038']),M,.14,t=.91)
                    if i%3==0:
                        rod((0,-36,10),(0,-41-i%5,10),.107,bronze)
                        spin((0,-41-i%5,10),[(.52,-2),(.31,-.4),(.41,.2)],'7e3221',F,8)
                        ring((0,-41-i%5,10),.42,.17,.23,brass,n=10)
                    for r,y in ((11,-36),(14.9,-29),(14,-16)):
                        joint((0,y,r+.51),.29)
            for r,y in [(11,-36),(14.9,-29),(14,-16),(3,-7),(6,-39)]:
                ring((0,y,0),r,.92,.86,brass,M)
            for y in (-31,-26,-20):
                r=np.interp(y,[v for u,v in pr],[u for u,v in pr])
                ring((0,y,0),r,.28,.14,bronze,M)
            light((0,-45,0),2,honey,True)
    with piece('leaves',(0,44,21)):
        for i in range(12):
            with yaw(i*30):
                with at((0,2*sin(i*pi/3),21),(10,i*41,27)):
                    if far: gem((0,0,0),2.9,'a9622a',.25)
                    else:
                        for j in range(-2,3):
                            with at(r=(0,0,34*j)):
                                tube([(0,-1.4,0,.32,.11),(0,.4,0,1,.28),(0,3-abs(j)*.85,0,.06,.03)],['a5431d','b36922','b3843b'][i%3],M,6,.26)
                        rod((0,-2,0),(0,2,.3),.1,brass,M)

@site
def blossom():
    red='812e28'; black='3f2925'
    with piece():
        spin((0,0,0),[(16,-6),(16,3),(14,4)],'7a6858',S,8 if far else 40)
        if not far:
            for y in (.35,2.7,3.29):ring((0,y,0),16,.45,.24,red,W,24)
            stairs((0,0,23),4,8,7,'9e856c')
            courses((0,0,0),16.09,[-.4,.61,1.65,2.51,3.17],22,['786656','837260','685b52'],skip=(0,1,20,21))
            for a in (-1,1):
                for j in range(9):
                    with yaw(a*(22+j*17)):drift((0,0,16.36),rg.uniform(.84,1.54),n=6)
                drift((a*5.69,0,19.61),1.18,n=8)
            for j in range(12):
                with yaw(j*30):
                    block((0,-1,11),(8,10,8))
                    if j:
                        box((0,4.65,15),(.44,1.7,.44),red,W,.08)
                        if j in (1,11):light((0,5.72,15),1.12,warm=True)
                        if j<11:beam((0,5,15),point(30,15,5),.3,.27,black)
            block((0,-1,0),(15,10,15))
        for i in range(9):
            h=4+i*8; r=10.8-i*.82
            spin((0,h,0),[(r,0),(r-.26,8.1)],'604336',W,8 if far else 32)
            if far:
                if i in (0,2,5,8):box((0,h+3.7,r),(1.51,2.38,.42),lit,F,e=.69)
                continue
            spin((0,h,0),[(r+2,-.38),(r+2,.29),(r,.45)],red,W,16)
            if not i:ring((0,h+.22,0),r+2,.24,.2,brass,n=16)
            for j in range(16):
                if i and j%4:continue
                with yaw(22.5*j):
                    box((0,h+3.4,r),(.59,7.4,.62),red,W,col=i==0)
                    if i==0: block((0,h+3,r-.85),(4.6,6,1.75))
                    with yaw(11.25):
                        if not i:
                            box((0,h+1.3,r*.98),(r*.39,1.9,.41),black,W)
                            box((0,h+4.6,r*.98),(.12,5,.23),black,W)
                        if i==0:
                            box((0,h+3.86,r+.12),(2,2.69,.3),black,W)
                            if j%5==2:
                                for x in (-.42,.42):
                                    box((x,h+3.81,r+.3),(.63,2.13,.14),lit,F,e=.81)
                        elif (i+j)%5==1:
                            box((0,h+3.92,r+.04),(1.17,2.86,.26),lit,F,e=.61)
                    if not i and j%2==0:beam((0,h+3,r),(0,h+6,r+5),.49,.65,red)
            if i%2==0:ring((0,h+2.3,0),r*.99,.42,.25,red,W,16)
        spin((0,75,0),[(3,0),(1,3),(1.85,4),(1,5),(.14,10)],brass,M,6 if far else 12)
        if not far:
            for x in (-4,4):
                for k in range(4):
                    spin((x,0,20-k*1.5),[(.47,-.38),(.41,.37+k*.82),(.53,.64+k*.82)],black,W,8)
                    ring((x,.57+k*.82,20-k*1.5),.5,.15,.16,bronze,n=10)
                box((x,2,20),(.68,5,.68),red,W,.12,col=True)
                light((x*1.045,5,20),1.28,lit,True)
            box((0,6.4,10.8),(4.3,4.8,.61),red,W,.09,col=True)
            for a in (-1,1):
                box((a,6.3,11.16),(1.8,4,.23),'582440',W,.07)
                disc((a*.37,6.1,11.34),.24,.19,brass)
                for j in range(3):
                    box((a*(.56+j*.42),7.37,11.29),(.32,1.26,.13),lit,F,e=.97)
                box((a*2.2,6.32,11.06),(.32,4.68,.52),brass)
                for j in range(3):
                    box((a*2.58,8.36+j*.28,11.2),(.84+j*.39,.28,.81),red if j%2 else oak,W)
            block((0,8,0),(15,8,15))
            for i in range(1,16,2):
                with yaw(i*22.5):
                    box((0,8.81,11.21),(1.55,.35,1.66),oak,W)
                    box((0,9.12,11.21),(2.69,.32,1.74),red,W)
                    if i%2:
                        beam((0,7.11,11),(0,9.11,13.92),.39,.53,oak,W)
                        for k in range(3):joint((0,7.21+k*.43,11.32),.1)
    for i in range(9):
        y=10+8*i;r=[25,21,22.7,17.9,19.8,15,16.6,11.5,13][i]
        c=['703532','75433e','663534','824944'][i%4]
        name={2:'rose',6:'peach'}.get(i,'')
        with piece(name,(0,y,0) if name else (0,0,0)):
            with at((0,0 if name else y,0)):
                if far:
                    spin((0,0,0),[(r,-.8),(r,0),(r*.21,4.4)],c,'rooftile',14)
                    continue
                # Curved terracotta courses. The eaves curl up over every
                # eighth rafter, with a proper soffit below the drip edge.
                prof=[(.15,4.45),(.32,3.16),(.51,1.86),(.74,.79),(.91,.37),(1,.68),(1,-.13),(.7,.04),(.3,2.52),(.15,3.2)]
                def row(j,k):
                    rr,hh=prof[k]
                    return point(j*360/64,r*rr,hh+rr**3*(.87*cos(j*pi/4)+.094*(j%2)))
                for j in range(64):
                    v=[row(d,k) for d in [j,j+1] for k in range(10)]
                    for k in range(9):
                        col=hexc(c)*rg.uniform(.78,1.12) if k<5 else hexc(black if k!=5 else red)
                        b.poly(v,[(k,k+1,k+11,k+10)],'rooftile' if k<5 else W,col,orient=False)
                    if j%4:continue
                    with yaw(j*360/64):
                        k=cos(j*pi/4)
                        beam((0,2.51,r*.3),(0,-.26+k*.74,r*.993),.28,.42,oak if j%8==0 else dark)
                        tube([(0,h+rr**3*.87*k,rr*r,.19 if j%8 else .33) for rr,h in prof[:6]],black if j%8 else red,'rooftile',5,cap=False)
                        if j%8==0:
                            beam((0,-2,r*.42),(0,.1,r*.8),.52,.53,red)
                            box((0,-1.38,r*.53),(2.3,.61,.72),red,W)
                            joint((0,1.45,r+.14),.32,brass)
                            if i==0 and j%16==0:
                                rod((0,.83,r),(0,-1.43,r),.077,bronze)
                                light((0,-1.97,r),1.15)
                ring((0,4.11,0),r*.225,.44,.42,bronze,n=24)

@site
def ironmoor():
    steel='393a3d';rust='7c4130';blue='36484a'
    with piece():
        for a in (-1,1):
            for j in (-1,1):
                x=a*12;z=j*11;f=z+a*9
                box((x,-1,f),(12,10,16),steel,M,1,col=True,t=.79)
                knee=(x*1.14,17+a*j*3,z+8)
                for p in [(x,3,f),(x,30,z)]:
                    beam(p,knee,6,7,rust,M,.43,col=True)
                if far:
                    for p in (knee,(x,5,f)):
                        with yaw(90,p):disc((0,0,0),4.63,8.45,steel,n=6)
                    continue
                for p in [knee,(x,5,f),(x,29,z)]:
                    with yaw(90,p):
                        disc((0,0,0),4.63,8.45,steel)
                        for s in (-1,1):
                            disc((0,0,s*4.31),3.53,.47,brass)
                            disc((0,0,s*4.66),2.55,.66,rust,n=8)
                            disc((0,0,s*5.02),1.18,.24,steel,M,8)
                            with at(k=(1,1,s)):
                                for k in range(8):
                                    with at(r=(0,0,k*45)):joint((0,2.96,4.57),.21,edge)
                for t in (-1,0,1):
                    box((x+t*3.89,-1.5,f+8),(3.64,9,4.2),rust,M,.41,col=True,t=.7)
                    box((x+t*3.89,1.3,f+9.6),(2.2,.25,1.1),bronze)
                    for y in (.44,2.67):
                        box((x+t*3.89,y,f+10),(2.69,.35,.61),steel,M,.099)
                    drift((x+t*3.89,0,f+10.36),1.09,'clinker',('594d40','524135','615243'),False,5)
                for s in (-1,1):
                    drift((x+s*5.93,0,f),.89,'clinker',('574539','544337','675748'),False,6)
                    box((x,2,f+s*7),(10.59,1.63,.78),steel,M,.21)
                    for k in (-3,0,3):
                        joint((x+k,2,f+s*7+.43),.27)
                rod((x+a*2,7,f-2),(x+a*2,26,z-1),.79,brass)
                rod((x+a*2,7,f-2),(x+a*2,15,(f+z)/2-2),1.24,steel)
        box((0,31,0),(39,8,35),steel,M,.8)
        box((0,51,0),(32,37,28),rust,W,.48,t=.73)
        for i,y in enumerate([35,46,57,69]):
            r=19-i*1.4
            box((0,y,0),(r*2,1.6,r*2-3),steel,M,.23)
            if far:continue
            for j in range(4):
                with yaw(j*90):
                    z=r-(1.5 if j%2==0 else 0)
                    box((0,y+.38,z),(30,.45,.49),brass)
                    for a in (-1,1):
                        beam((a*(r-3),y-1,z-.4),(a*(r-7),y-6,z-3),.94,1,oak)
                        if i<3:
                            beam((a*(r-3),y,z-2),(-a*(r-4),y+11,z-3.6),1.05,1.25,dark)
                    if i<3:
                        for k in range(-2,3):
                            box((k*4.33,y+6,z-2.4),(3.28,4.7,1.7),steel,M,.13)
                            if (k+j+i)%4==0:box((k*4.33,y+6,z-1.49),(1.3,3,.23),lit,F,e=.67)
                            else:
                                box((k*4.33,y+6,z-1.49),(2.31,2.76,.53),bronze,'corrugated')
                    for k in range(-4,5):
                        box((k*3.2,y+1.56,z),(.24,2,.24),rust)
                    box((0,y+2.37,z),(r*2,.2,.25),oak,W)
        for i,(x,y,z,w) in enumerate([(-9,70,6,9),(0,70,8,7),(8,70,4,8),(-6,70,-6,10),(6,70,-6,9),(-14,47,12,7),(14,58,11,8),(-16,36,-8,8),(15,47,-8,7)]):
            if far:
                with at((x,y,z)):
                    b.extr([(-w/2,0),(w/2,0),(w/2,6),(0,10),(-w/2,6)],w,W,oak)
            else:
                cottage((x,y,z),w,5+i%3,w,['997657','b0906c','765243'][i%3],blue if i%2 else '60382b',i*90 if i>4 else 0)
                if i%2==0:ladder((x-w*.47,y-11,z+w*.5+2),12,1.36,9)
        for j in (-1,1):
            x=j*11
            rod((x,68,-10),(x,86+j*2,-10),1.74,steel,M,1.15,6)
            if not far:
                for k in range(4):rod((x,85+j*2-k*3,-10),(x,86+j*2-k*3,-10),1.61,rust)
                ring((x,86+j*2,-10),1.36,.68,.56,ink,n=16)
                rod((x,85.9+j*2,-10),(x,86.11+j*2,-10),1.17,'171519')
                for k in range(4):
                    xx=x-.71*j*k
                    rod((xx,70,-7),(xx,78+j*2-k,-7),.37,bronze,M,n=8)
                for y in (51,):
                    for x in (-12,15):
                        beam((x*.78,y-5,12*j),(x,y+8.3,j*16),.34,.43,oak)
                    for k in range(9):
                        a=-12+3*k;h=y+4+a*a*.018
                        beam((a,h,16*j),(a+3,y+4+(a+3)**2*.018,16*j),.08,.09,ink)
                        with at((a+1.45,h-1,16*j),(j*15,0,a*1.85)):
                            box((0,0,0),(1.95,2+k%3*.38,.11),['774534','734638','593832'][k%3],F)
        if not far:
            for k in range(-3,4):
                box((k*4.6,26.5,0),(1,1,34),rust,M,.1)
                for j in (-1,1):
                    box((k*4.6,26,j*11),(1.2,.5,7),bronze)
                    box((k*4.6,31,j*17.6),(2.4,5,.58),blue,M,.19)
                    disc((k*4.6,31,j*18),.58,.34,brass,n=8)
            # Recovery winch. The block hangs well above the repair lane.
            for a in (-1,1):
                rod((a*1.42,26.5,7),(a*1.42,12,7),.126,bronze)
                box((a*2.15,.021,4),(.28,.11,21),bronze,M)
                box((a*1.38,12.7,7),(.44,3.6,.68),rust,M,.086)
            disc((0,12.2,7),1.71,1.07,steel,n=14)
            ring((0,12.2,7.53),1.17,.31,.26,brass,n=16,vertical=True)
            disc((0,12.2,7.59),.48,.27,lit,P,n=10,e=.6)
            tube([(0,11.11,7,.31),(-.14,10,7,.37),(-.88,9.09,7,.4),(-.19,8.2,7,.38),(.94,8.44,7,.19),(1.14,9.61,7,.04)],'817261',M,7,steps=2)
            # repair station inside the stride
            for a in (-1,1):
                cottage((a*6,-.3,2),5,3.7,5,'aa8660',blue)
                for k in range(4):
                    box((a*6,.12+k*.34,4.56),(5,.28,.33),rg.choice([dark,oak,bronze]),W)
                box((a*4,3.34,5),(.28,.27,2.25),dark,W)
                for k in (-1,1):drift((a*6+k*1.91,0,4.68),.66,n=4)
                light((a*4,2.6,5),.89,lit,True)
                box((a*6,-3,2),(5,6,5),steel,col=True)
                for j in range(2):
                    spin((a*4,-.25,6+j*1.65),[(.78,0),(.9,.83),(.78,1.68)],oak,W,10)
                    for y in (.23,1.23):ring((a*4,y,6+j*1.65),.84,.11,.13,steel,n=10)
            for a in (-1,1):
                with yaw(90*a):
                    for j in range(7):
                        x=(j-3)*4.71
                        box((x,31,19.6),(4.11,6.23,.71),rust,M,.19)
                        for y in (29,33):
                            for s in (-1,1):joint((x+s*1.44,y,19.99),.28)
                        box((x,31,19.97),(1.77,3.52,.29),steel,M,.13)
            disc((0,36,20),2,8,steel)
    with piece('fly',(0,36,22)):
        wheel(12,3.8,steel,brass,16)
    with piece('crane',(-3,78,-2)):
        rod((0,-9,0),(0,12,0),1.34,steel)
        beam((-11,5,0),(37,10,0),2,2.35,rust,M,.24)
        box((-9,3,0),(6,6,6),steel,M,.49)
        if far:
            rod((36,10,0),(36,-15,0),.38,ink,n=4)
            box((36,-21,0),(6,5,5),oak,W)
        if not far:
            for x in [-10,18,37]:
                beam((0,12,0),(x,6+x*.1,0),.32,.36,ink)
            for i in range(11):
                beam((3*i,7+i*.3,0),(3*i+3,9+i*.3,0),.42,.5,brass)
            beam((0,9,0),(36,12.6,0),.62,.65,steel,M)
            rod((36,10,0),(36,-15,0),.18,ink)
            for a in (-1,1):beam((36,-15,0),(36+a*2.5,-19,0),.14,.14,ink)
            box((36,-21,0),(6,5,5),oak,W,.28)
            for a in (-1,1):box((36+a*2,-21,0),(.55,5.3,5.3),steel)
            light((36,13,0),1.59)
            light((36,-24,0),1.64)
            for j in range(6):joint((j*5,6.4+j*.52,1.18),.31)



@site
def mossgrave():
    pine='614639';verd='41665b';mist='80d39d';patina='293e3d'
    def bell(r):
        pr=[(.96,-1.42),(1,-1.29),(.79,-1.06),(.64,-.48),(.61,-.18),(.42,.05),(.22,.13)]
        with at(k=r):
            if far:
                spin((0,0,0),pr[::2],verd,M,9,cap=False)
                return
            # Exterior and return wall. Viewed from below, the sound bow
            # rolls into a black throat around the clapper.
            spin((0,0,0),spline(pr,3),verd,M,32,cap=False)
            spin((0,0,0),[(.86,-1.42),(.77,-1.17),(.54,-.62),(.49,-.3),(.04,-.1)],'2f342e',M,32,cap=False)
            d=b.k['s'][-1]
            for k,v in d.items():d[k]=v[:,::-1]*(-1 if k=='n' else 1)
            for h,r0 in [(-1.4,.939),(-1.23,.95),(-.41,.65),(-.23,.64)]:
                ring((0,h,0),r0,.17 if h==-1.4 else .06,.059,brass,n=24)
            rod((0,.42,0),(0,-1.6,0),.085,ink)
            oval((0,-1.59,0),(.18,.23,.18),brass,n=10)
            ring((0,-1.09,0),.82,.036,.024,mist,P,n=32,e=.32)
            for i in range(12):
                with yaw(30*i):
                    tube([(0,-.39,.63,.028),(0,-.81,.71,.055),(0,-1.17,.876,.013)],bronze,M,6)
                    joint((0,-.82,.766),.035)
    with piece():
        for x in (-14,0,14):
            for z in (-9,9):
                beam((x*1.31,-6.4,z*1.44),(x,21,z),2.55,2.45,pine,W,.17,col=True)
                if not far:
                    drift((x*1.24,0,z*1.33),1.74,n=11)
                    for y in (2,4,16):
                        box((x*(1.24-y*.011),y,z*(1.34-y*.015)),(3.26,.62,3.16),verd,M,.09)
                    if x:beam((0,19,z),(x*1.19,3,z*1.3),1.14,1.12,oak,W,.13,col=True)
        box((0,20,0),(38,3,26),pine,W,.24)
        with at((0,20,0),(0,0,6)):
            for x in (-14,0,14):
                for z in (-9,9):
                    box((x,15,z),(1.7,33,1.75),pine,W,.14)
            for y in (2,16,30):
                box((0,y,0),(34,1.65,23),pine,W,.2)
                if not far:
                    for s in (-1,1):
                        for a in (-1,1):
                            beam((a*14,y-6,s*9),(a*9,y,s*9),1,1,'a77349',W,.12)
                            if y!=2:beam((a*14,y-14,s*9),(a*14,y,0),1,1,oak,W)
                        box((0,y,s*11.6),(35,.41,.55),verd)
            for a in (-1,1):
                beam((0,44,0),(a*21,28,0),28,2.2,patina,'slate',.28)
                beam((0,42,0),(a*19,28,0),25,1.8,pine,W)
                if not far:
                    for j in range(6):
                        beam((a*j*3.57,45-j*2.72,0),(a*(j+1)*3.57,42.3-j*2.72,0),29,.54,[verd,'39574e',patina][j%3],'slate',.12)
                    beam((0,44,14),(a*22,27.4,14),.81,1.6,oak)
            for x,y in [(-7,14),(7,14),(-7,28),(7,28),(0,40)]:
                if (x,y)!=(7,14):
                    with at((x,y,1)):bell(5 if x else 5.75)
                if not far:
                    box((x,y+1,1),(3.5,2,17),pine,W,.2)
                    for z in (-7,7):
                        box((x,y+1,z),(7,1,1),brass,M)
            if not far:
                for y in (2,16,30):
                    for x in (-14,0,14):
                        if x==0:light((x,y+1,11.8),1.42,mist)
                        for j in range(6):
                            z=11.9;xx=x+b.r.uniform(-3.4,3.4);u=b.r.uniform(2,10)-abs(xx-x)
                            tube([(xx,y+.6,z,.44),(xx-.3,y-u*.66,z+.17,.36),(xx+.17,y-u,z,.055)],['576036','394c32','69693d'][j%3],'forest',5)
                for a in (-1,1):
                    for j in range(16):
                        z=b.r.uniform(-13,13);u=b.r.uniform(1.5,12)
                        sprig((a*20,28,z),4,n=7,cell='vine',down=True)
                        tube([(a*20,29,z,.66),(a*20.2,27,z,.52),(a*20,27-u,z,.12)],['515b34','39482e'][j%2],'forest',5)
                oval((0,20,-7),(3,9,2),mist,P,24,.76)
                for j in range(36):
                    x=-16+j*.9;h=30 if j%3 else 16
                    z=-11.6
                    tube([(x,h+.53,z,.69),(x+.21,h-2,z-.58,.41),(x-.48,h-b.r.uniform(3,11),z-.3,.08)],['505b35','3d5039','636939'][j%3],'forest',6)
                for a in (-1,1):
                    beam((a*14,16,-9),(0,30,-9),.83,.91,oak)
                    beam((a*14,2,-9),(0,16,-9),.83,.91,oak)
        if far:
            box((0,2,17),(29,1,7),oak,W)
            beam((6,0,25.5),(6,2.5,20.5),4,.5,oak)
            oval((0,40,-7),(3,9,2),mist,P,6,.71)
        if not far:
            for x in (-14,0,14):
                for a in (-1,1):
                    z=a*9
                    for j in range(6):
                        y=4.11+j*.26
                        box((x*(1.24-y*.011),y,z*(1.34-y*.015)),(3.04,.22,3.11),oak if j%3 else pine,W,.083)
                    for j in range(3):
                        sprig((x*1.21+rg.uniform(-1,1),3.78,z*1.29),3,n=7,cell='vine',down=True)
            with at((0,20,0),(0,0,6)):
                for a in (-1,1):
                    for j in range(13):
                        z=j*2.19-13
                        beam((0,43,z),(a*21,27,z),.49,.53,oak)
                        sprig((a*20,29.91,z),2.82,n=8,cell='broad')
                    for y in (2,16,30):
                        for k in range(11):
                            x=-15+3*k
                            box((x,y,11.68*a),(2.74,1.47,.21),rg.choice([dark,pine,'77553b']),W,.11)
                            if a>0:
                                joint((x,y,11.82),.22,brass)
                                if k%3==1:vine((x,y+.14,11.96),rg.uniform(2.27,6.4))
            disc((-14,28,14),2,11,pine,W)
            box((0,2,17),(29,1,7),oak,W,.09,col=True)
            stairs((6,0,25.5),2.5,5,4,oak,W)
            for j in range(8):
                x=-14+j*4
                for z in (14,20):
                    if z==20 and x==6:continue
                    box((x,-1.14,z),(.72,9.9,.73),pine,W,.07,col=True)
                    if z==20 and x in (-14,-6,2,14):light((x,4.1,z),.87,lit,True)
                    for h in (1.12,3.45):ring((x,h,z),.48,.12,.23,bronze,n=10)
                    if z==20:
                        drift((x-.32,0,z+.21),.86,n=7)
                        sprig((x,.12,z+.41),1.68,n=9,cell='pine')
                    if j<7 and not (z==20 and x==2):
                        beam((x,3.5,z),(x+4,3.5,z),.2,.29,verd)
            for j in range(-3,4):
                box((j*5.5,18.5,0),(.65,1.2,26.6),oak,W,.09)
                for a in (-1,1):
                    h=6+sin(j*13+a)*3
                    rod((j*5.5,18.5,a*12),(j*5.5,18.5-h,a*12),.085,brass)
                    if j%3==0:light((j*5.5,18.5-h,a*12),1.39,mist)
                    else:sprig((j*5.5,18.5-h,a*12),3,n=4,cell='vine',down=True)
            for a in (-1,1):
                x=6+2.23*a
                beam((x,1.2,25.5),(x,3.8,20.5),.21,.22,oak)
                for j in range(3):box((x,.66+j*.63,25.5-j*2.45),(.33,1.55,.33),pine,W)
            ladder((0,2.5,14),19,1.38,6)
            for j in range(34):
                x=-14.03+j*.85
                box((x,2.523,17),(.81,.085,7.14),rg.choice(['907058','ac8b6b','9e7a5d']),W)
                if abs(x-6)>3:
                    sprig((x,2.34,20.47),rg.uniform(.56,1.61),n=3,cell='vine',down=True)
            for a in (-1,1):
                for k in range(3):
                    ring((6+a*2.23,.94+.14*k,25.5),.185,.078,.12,oak,W,n=12)
            # Sounding rack above the landing. The small bells echo the
            # ones over the wheel without entering the ladder's climb.
            box((6,8.4,15.1),(8.6,.51,.54),oak,W,.095)
            for x in (2,10):
                rod((x,8.42,15),(x,18.56,12),.151,bronze)
                for j in range(4):
                    ring((x,8.3+j*.16,15),.41,.16,.13,oak,W,n=10)
            for x,k in [(3.33,.82),(6,1.13),(8.66,.74)]:
                rod((x,8.46,15.1),(x,7.73,15.1),.13,ironwork)
                spin((x,7.83,15.1),[(k,-1.6*k),(.78*k,-1.34*k),(.51*k,-.42*k),(.13,0)],verd,M,24)
                ring((x,7.83-1.56*k,15.1),k,.13,.14,brass,n=24)
                oval((x,7.83-1.69*k,15.1),(.21,.31,.21),brass,n=8)
            for x in (-13,-9,-4,2,11,14):
                sprig((x,.03,21.46),1.94,n=12,cell='pine')
                drift((x,0,21.73),.94,n=6)
            for j in range(60):
                x,z=b.r.uniform(-21,21,2)
                if abs(x)<12:continue
                rod((x,-.4,z),(x+.4,b.r.uniform(1,3),z),.14,'98ad52','grass',.08,5)
    with piece('wheel',(-14,28,17)):
        wheel(12.2,4,'80593f',verd,16,True)
    with piece('bell',tuple(rot(0,0,6)@A((7,14,1))+A((0,20,0)))):
        with at(r=(0,0,6)):bell(5)

@site
def jadewater():
    jade='32675a';moss='667744';t='387575';cream='c7b281';petal='833f33'
    patina='45796a';scute='254b43';lip='182f30'
    with piece():
        for i,(y,r,x,z) in enumerate([(5,27,0,0),(16,22,-3,-3),(27,16,-7,-6),(38,10,-10,-8)]):
            spin((x,0,z),[(r*.93,-6 if not i else y-14),(r,y-.5)],'40524b','mossrock',7 if far else 40)
            rod((x,y-.6,z),(x,y,z),r-.1,t,P,n=7 if far else 40,e=.09)
            if far:continue
            block((x,y-6,z),(1.39*r,12,1.39*r))
            for j in range(16):
                with yaw(j*22.5,(x,0,z)):
                    block((0,y-6,.78*r),(.375*r,12,.382*r))
                    if j%4==1: vine((0,y-.21,r),rg.uniform(3,8))
            ring((x,y-.72,z),r-.2,.86,.73,bronze)
            for j in range(3):
                xx=x+4+(j-1)*1.02
                tube([(xx,y-.12,z+r-1,.42),(xx,y+.02,z+r+.4,.43),(xx,y-2,z+r+1.3,.39),(xx,y-12,z+r+1.9,.5)],'80afa4',P,6,.14,False,steps=2)
        def curve(u):
            d=rad(120+u*360)
            return A([-u*3.2+(27-5.1*u)*sin(d),1+11*u,-u*2.7+(27-5.1*u)*cos(d)])
        m=3.16
        body=[(*curve(u),min(5,1+u*12)) for u in np.linspace(0,m,30 if far else 121)]
        body+=[(-19,43,-12,5),(-17,51,-7,5.7),(-9,57,-4,6),(5,58,-5,6.2),(13,64,-7,6.4),(12,72,-6,6),(5,78,-2,6.7),(1,81,2,7)]
        if far:
            tube(body[:30]+[tuple(q) for q in spline(body[29:],2)[1:]],jade,'marble',6)
        else:
            for x,y,z,r in body[:-1]:
                if y<9:block((x,y,z),(1.43*r,1.48*r,1.43*r))
            spine=np.vstack((spline(body[:121],2)[:-1],spline(body[120:],6)))
            tube(np.vstack((spine[:240:2],spine[240:])),jade,'marble',24)
            # Overlap each scale towards the tail. The keel and two sloping
            # shoulders follow a cylindrical cross section, even at the bends.
            tangent=norm(np.gradient(spine[:,:3],axis=0))
            normal=[]
            for i,(p,f) in enumerate(zip(spine,tangent)):
                v=A([p[0]+i*.042,0,p[2]+i*.0355]) if i<240 else normal[-1]
                normal.append(norm(v-f*(v@f)))
            normal=A(normal);cross=np.cross(tangent,normal)
            for i in range(6,len(spine)-2,2):
                x,y,z,r=spine[i];center=spine[i,:3];f=tangent[i]
                def radial(a):return normal[i]*cos(a)+cross[i]*sin(a)
                for j in range(-1,2) if i<240 else range(-6,6):
                    a=(j+.22*(-1)**(i//2))*.515
                    length=np.linalg.norm(spine[i+2,:3]-center)
                    # one scale: a shallow shield, keeled down the middle, widest at the shoulder and drawn to a blunt point
                    c=rg.choice([jade,'386859','376153']) if j else '447564'
                    R0,C0=(8,7) if i<240 else (6,5);P_=np.zeros((R0+1,C0+2,3))
                    for m_ in range(R0+1):
                        k_=m_/R0;w_=.315*min(1,.55+k_*2.2)*max(0,1-max(0,(k_-.40)/.60)**2.3)**.5;back=.66-1.62*k_
                        for h_ in range(C0+2):
                            q_=max(-1,min(1,(h_-1)/(C0-1)*2-1));rim=h_ in(0,C0+1)
                            lift_=-.34+.66*k_**.8+.30*(1-q_*q_)*min(1,k_*3)*(1-.45*k_)+.10*max(0,1-abs(q_)*4)*min(1,k_*4)
                            P_[m_,h_]=center+f*length*back+radial(a+q_*w_*(1.02 if rim else 1))*(r+(lift_-.42 if rim else lift_))
                    N_=np.cross(np.gradient(P_,axis=0),np.gradient(P_,axis=1));o_=P_-center;N_*=np.sign((N_*o_).sum(-1).mean());N_=N_/np.maximum(np.linalg.norm(N_,axis=-1,keepdims=True),1e-9)
                    a_=np.array([[(m_,h_),(m_+1,h_),(m_+1,h_+1),(m_,h_),(m_+1,h_+1),(m_,h_+1)] for m_ in range(R0) for h_ in range(C0+1)]).reshape(-1,2)
                    T_=P_[a_[:,0],a_[:,1]].reshape(-1,3,3);M_=N_[a_[:,0],a_[:,1]].reshape(-1,3,3);ok=np.linalg.norm(np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0]),axis=1)>1e-6;T_=T_[ok];M_=M_[ok]
                    fl_=(np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0])*M_.sum(1)).sum(1)<0;T_[fl_]=T_[fl_][:,::-1];M_[fl_]=M_[fl_][:,::-1];b.tri(T_,M_,None,'marble',c)
                if i>=240 and i%4==0:
                    v=radial(pi)
                    tube([(*center,1.6),(*(center+v*(r+.6)),1.47),(*(center+v*(r+2)+f),.85),(*(center+v*(r+3)+f*3),.06)],bronze,M,9,steps=2)
                if i%18==0:
                    v=radial(.54)
                    vine(center+v*(r+.21),rg.uniform(2,5))
            for a in (-1,1):
                for j in (1,2):
                    u=1.3*j*a
                    tube([(*(p[:3]+(p[3]-.7)*(v*cos(u)+w*sin(u))),1.31 if j==1 else 1.13)
                          for p,v,w in zip(spine[239:],normal[239:],cross[239:])],patina if j==1 else scute,'marble',10)
            for i in (48,104,172,256,274):
                p=spine[i];f=tangent[i]
                for d,r,c in [(0,.98,bronze),(.54,.32,brass),(-.55,.32,brass)]:
                    tube([(*(p[:3]+f*(d+s*r*.5)),p[3]+.53) for s in (-1,1)],c,M,28,cap=False)
            for i in (14,60,248,276):
                p=spine[i];f=tangent[i]
                with b.detail():
                    tube([(*(p[:3]+(p[3]+.45)*(cos(u)*normal[i]+sin(u)*cross[i])+f*rg.uniform(-.39,.39)),.088) for u in np.linspace(-.91,1.16,15)],'d3aa62',G,5,cap=False)
            courses((0,0,29),8.12,[-1,.85,2.11,3.45,4.17],16,['45534b','5e6956','546859','6c7260'],skip=(0,15))
            for a in (-1,1):
                for j in range(7):
                    drift((a*(5.45+j*.83),0,45-j*1.61),1.05+j*.075,n=6)
            spin((0,0,29),[(8,-6),(8,4.1),(9,4.5),(9,4.88)],'3b554b','marble',32)
            rod((0,4.88,29),(0,5,29),8.75,t,P,n=32,e=.08)
            ring((0,4.91,29),8.85,.49,.21,cream,n=16)
            block((0,-.5,29),(12.5,11,12.5))
            for j in range(12):
                with yaw(j*30,(0,0,29)):
                    block((0,-.5,6.95),(4.43,11,3))
                    if j in (2,3,9,10):
                        for k in range(7):
                            with yaw(k*360/7,(0,5,6.51)):
                                tube([(0,0,0,.45,.23),(0,1,1,.72,.32),(0,2.32,1.51,.05,.06)],petal,M,5,cap=False)
                        light((0,5.95,6.51),1.6,honey)
            stairs((0,0,47.6),5,10,6,'958a72')
            for a in (-1,1):
                for j in range(3):
                    with at((a*4,1.7*j,45.6-3.1*j)):
                        spin((0,0,0),[(.91,-7),(.86,.3),(.48,.57),(.42,1.9),(1,2.19)],jade,'marble',8)
                        light((0,2.92,0),1.4,honey,j==0)
                        ring((0,1.76,0),.53,.32,.21,brass,n=16)
                        spin((0,3.81,0),[(.91,0),(.96,.16),(.54,.39),(.19,.91)],bronze,M)
                        if j==0:sprig((.36*a,.28,.3),1.15)
                        block((0,-2.2,0),(1.27,9,1.27))
            for a in (-1,1):
                for k in range(5):sprig((a*(4.88+k*.74),.46,46-k*1.72),1.68,n=9,cell='fern')
        if far:
            spin((0,0,29),[(8,-3),(9,5)],scute,M,7)
            beam((0,0,47),(0,4,36),6,1.1,bronze)
        with at((1,81,4)):
            tube([(0,0,-8,4,4),(0,1,-2,9.6,6.7),(0,.6,4,9.2,5.6),(0,-.34,9,6,3.1),
                  (0,-.9,14,4.86,2.52),(0,-.61,17,5.31,2.4),(0,-1.12,19,3.72,1.43)],jade,'marble',7 if far else 28,sq=.72,steps=3)
            tube([(0,-3,2,6,3),(0,-5,8,6,2.4),(0,-5.8,15,4.7,1.57),(0,-5.5,18,3.3,1)],'578873','marble',6 if far else 24,steps=3)
            for a in (-1,1):
                tube([(a*6,2,-1,2.7),(a*10,5,-5,2),(a*12,7,-9,1.36),(a*14,12,-12,.14)],bronze,M,5 if far else 16,steps=4)
                tube([(a*4,-1,16,.54),(a*10,-1,19,.46),(a*16,-4,17,.36),(a*18,-10,10,.28),(a*15,-14,6,.11)],brass,M,4 if far else 9,steps=6)
                if far:continue
                tube([(a*11,6,-7,1.52),(a*15,7,-8,1.2),(a*18,10,-9,.08)],brass,M,12,steps=3)
                for j in range(4):
                    tube([(a*6,1-j*1.54,5,2.5),(a*10,1-j*1.8,1,1.96),(a*(14-j),3-j*2,-6,.09)],scute if j%2 else patina,'marble',12,steps=3)
                with yaw(a*43,(a*7.01,1,7.04)):
                    oval((0,0,0),(3.23,1.87,1.48),lip,n=20)
                    with at(r=(0,0,a*18)):
                        oval((0,.12,1.06),(1.93,.66,.69),'efb048',P,16,1.13)
                        oval((0,.1,1.7),(.24,.62,.12),ink)
                    tube([(-a*4,.45,0,1),(-a*1,.84,1.1,1.18),(a*2,2.21,1,1.64),(a*6,3.56,-.7,.17)],patina,'marble',16,steps=4)
                oval((a*2.95,1.11,16.74),(1.21,.41,1.52),lip)
                tube([(a*4.7,-2.11,12,1),(a*4.93,-5.8,13,.61),(a*4.61,-8.31,12.4,.05)],cream,M,12,steps=4)
                tube([(a*6,-3,5,1.35),(a*5,-3.51,12,.57),(a*3,-3,18,.48),(0,-3,18.7,.44)],lip,M,12,steps=3)
                for j in range(3):vine((a*(7+j*.97),-3,3-j),5+j*2)
            spin((0,0,0),[(7,5),(11,6.3),(10,7.2)],bronze,M,7 if far else 32)
            oval((0,13.5,0),(5.72,5.83,5.72),'ffedbd',P,6 if far else 20,.95)
            if not far:
                for i in range(8):
                    with yaw(45*i):spin((0,7,6),[(1,0),(.55,1),(.38,6.5),(1,7.3)],bronze,M,10)
            spin((0,0,0),[(6.88,13),(5,13.39),(4,13.75)],bronze,M,7 if far else 24)
    with piece('lotus',(1,88,4)):
        for i in range(8 if far else 16):
            with yaw(i*(45 if far else 22.5)):
                u=i%2 if not far else 0
                tube([(0,-.7,8,1.5,.56),(0,1.6,11,3.82,1.45),(0,4+u*2,14-u*2,3.19,1.24),(0,4.5+u*5.5,18-u*3,.12,.08)],'9d5940' if u else petal,M,4 if far else 9,steps=2)
                if not far:
                    tube([(0,0,9,.22),(0,1,12,.22),(0,3+u*2,15-u*2,.2),(0,4.5+u*5.5,18-u*3,.07)],brass,M,5,steps=1,cap=False)

def anvil(c,hot):
    box((0,.32,0),(6,.64,4),c,M,.16,t=.85)
    box((0,1.32,0),(3.54,1.65,2.67),c,M,.16,t=.75)
    box((0,2.68,0),(6.75,1.53,3.72),c,M,.19,t=1.13)
    rod((3,2.88,0),(7,3.26,0),.96,c,M,.11,8)
    box((0,3.52,0),(7.6,.33,4.17),hot,P,.09,.96)
@site
def emberfall():
    iron='484143';coal='221f25';red='b8441c';fire='ff932e';copper='804328'
    with piece():
        box((0,-1,0),(52,10,34),iron,'basalt',1.3,col=True,t=.9)
        box((0,10,0),(31,14,22),coal,'basalt',1.2,col=True,t=.77)
        box((0,19,0),(58,10.19,31),iron,'basalt',1.25,col=True,t=1.15)
        tube([(26,19,0,7.5),(34,19,0,6.4),(44,20,0,3.39),(51,22,0,.56)],iron,M,6 if far else 28,steps=4)
        if not far:
            for j in (-1,1):
                for y,z in [(0,15.99),(15,15.79)]:
                    for k in range(6):
                        x=k*9-23
                        x+=b.r.uniform(-1.6,1.6)
                        n_=14 if y else 7;sl=(.49 if y else -.43)/2;h_=(4 if y else 2)*2/n_;w0=b.r.uniform(.16,.30);side=[] # heat showing through a crack: it wanders, forks, and closes to nothing at both ends
                        for u in range(n_):
                            a=(x,y+u*h_,j*(z+u*h_*sl));x+=b.r.normal()*.34;q=(x,y+(u+1)*h_,j*(z+(u+1)*h_*sl));w_=w0*sin(pi*(u+.6)/(n_+.2))**.7
                            beam(a,q,w_+.20,.20,coal,'basalt');beam(A(a)+[0,0,j*.07],A(q)+[0,0,j*.07],w_,.13,fire,P,e=.85)
                            if b.r.random()<.24:side.append((q,b.r.choice([-1,1])))
                        for q,s_ in side:
                            a=q
                            for u in range(3):
                                v_=(a[0]+s_*b.r.uniform(.3,.62),a[1]+b.r.uniform(-.1,.42),a[2]);v_=(v_[0],v_[1],a[2]+j*(v_[1]-a[1])*sl);beam(A(a)+[0,0,j*.05],A(v_)+[0,0,j*.05],.12-.035*u,.1,fire,P,e=.7);a=v_
                for i in range(7):
                    box((i*7.5-22.5,22,j*16.46),(6.6,1.28,.6),coal,M,.19)
                    joint((i*7.5-22.5,22,j*16.92),.36,brass)
                for i in range(9):
                    x=(i-4)*6.1
                    block((x+.5,1,j*18),(1.87,3.7,1.78))
                    rod((x,0,j*18),(x+2,b.r.uniform(1.1,5.4),j*17.5),1.25,coal,'obsidian',.16,6)
                    drift((x,0,j*18),rg.uniform(1.31,2.48),'clinker',('50403b','484043','292625','683525'),False,9)
                    with yaw(90-90*j,(x,0,j*16.12)):
                        for k in range(3):
                            box((0,.4+k*1.3,-k*.23),(rg.uniform(4.9,6.11),1.22,1.47),rg.choice(['4c4241','3b2d2a','5b4740']),'basalt',.16)
                        for k in range(4):
                            q=(rg.normal()*1.39,rg.uniform(.15,.61),rg.uniform(1,4))
                            b.rock(q,(.49,.77,.34),'clinker',red,1,cuts=1,emit=.47)
        if not far:
            for a in (-1,1):
                for j in range(4):
                    with yaw(90*a):
                        x=j*6-9
                        box((x,9,14),(1.54,6,.57),copper,M,.16)
                beam((0,4,11*a),(0,14,9*a),1.2,1.4,fire,P,e=1.2)
                for x in (-9,-6,6,9):
                    beam((x,4,11*a),(x,14,9*a),.49,.72,red,P,e=1)
        # poll and head
        with yaw(0,(0,39,0)):
            with at(r=(0,0,90)):
                if not far:
                    for a in (-1,1):
                        y=32 if a>0 else -31
                        for rad0,c,w in [(12,copper,1.7),(10,red,.52),(6,brass,1.1)]:
                            ring((0,y,0),rad0,w,.72,c,P if c==red else M,12,.42 if c==red else 0)
                        for j in range(12):
                            with yaw(j*30):
                                box((0,y,8),(1.61,1,1.62),coal,M,.16)
                                rod((0,y,8),(0,y+.67*a,8),.47,brass,M,n=8)
                        spin((0,y,0),[(3.74,-1.06),(4.5,.09),(3.83,1.18)],copper,M,8)
                spin((0,0,0),[(15,-31),(16,-29),(16,-21),(12,-18),(12,17),(16,21),(16,30),(14,32)],iron,M,8 if far else 44)
                if not far:
                    for a in (-1,1):
                        for x,r,w,c in [(29,16,1,brass),(26,16,.72,red),(21,16,1.4,copper),(16,12.1,1,fire),(13,12.1,3,coal)]:
                            ring((0,a*x,0),r,.82,w,bronze if c==fire else c,M,12,.34 if c==red else 0)
                        for i in range(24):
                            with yaw(15*i):
                                box((0,a*24.9,15.77),(3.97,7.17,.79),rg.choice([iron,'564b48','544344','3e3634']),M,.17)
                                for k in (22.71,27.64):joint((0,a*k,16.19),.31,brass)
            box((0,0,0),(22,30,30),copper,M,1.64)
            if far:
                for a in (-1,1):disc((0,0,15*a),9,3,coal,n=9)
                disc((0,0,16.6),4,.49,fire,P,n=8,e=.86)
            if not far:
                for a in (-1,1):
                    with yaw(90-90*a,(0,0,15*a)):
                        disc((0,0,.04),10,2,coal,n=8)
                        ring((0,0,1.2),8,.85,.7,brass,n=8,vertical=True)
                        for i in range(12):
                            with at(r=(0,0,30*i)):
                                box((0,6.4,1.48),(.66,2.1,.61),copper,M,.14)
                                joint((0,6.39,1.81),.23)
                        # Split forge mask: three vents behind a blackened grate
                        disc((0,0,1.43),4.68,.89,copper)
                        disc((0,0,1.92),3.77,.37,red,P,e=.91)
                        for j in range(-2,3):
                            box((j*1.42,0,2.26),(.66,8.51-abs(j)*1.44,.75),iron,M,.13)
                        for j in (-1,1):
                            for k in (-1,1):
                                joint((j*8.84,k*12.42,.015),.79,brass)
                                box((j*8.84,k*12.42,.11),(2.69,1.63,.34),bronze,M,.09)
        spin((0,53,0),[(11,0),(10,6),(6,11),(5,45),(7,52),(10,57),(9,64),(1,67)],'803335',W,8 if far else 16)
        if not far:
            for j in (0,1,5,6,10,11,12):
                ring((0,64+j*2.81,0),6.2-j*.082,.61,.84,coal,n=16)
            for j in range(20):
                with yaw(j*18):
                    beam((0,64,6),(0,99,5),1.51,.44,rg.choice(['65382c','713b2a','794232']),W,.089)
            for j in range(8):
                with yaw(j*45):
                    beam((0,60,8),(0,104,5.6),.77,.84,brass,M)
                    box((0,113,9.5),(1.21,5,.62),red,P,e=.66)
            for y,r in [(54,11),(59,10),(63,8),(101,6.4),(105,7.3),(109,10),(117,9)]:
                ring((0,y,0),r,1.43,1.6,copper if y%2 else brass,n=16)
        for i in range(4):
            with yaw(45+i*90):
                box((0,.2,52),(9,13,10),iron,'basalt',.75,col=True,t=.66)
                if far:beam((0,80,5),(0,5,52),1.6,1.75,iron,M)
                else:
                    # alternating planes share the chord between adjoining link centres
                    for j in range(27):
                        with at((0,80-j*2.86,5+j*1.78),(-31.9,j*0,0)):
                            with yaw(j*90):
                                with at(k=(1,1.34,1)):
                                    ring((0,0,0),1.51,.66,.72,copper if j%4==0 else iron,n=20,vertical=True)
                    ring((0,6.6,52),3.34,.76,.86,copper,n=12,vertical=True)
                    for j in (-1,1):
                        light((j*2.39,5.9,54.71),1.49,red)
                        drift((j*3.51,0,55),1.74,'basalt',('53433b','3f3432','473839'),False)
                        box((j*2.39,2.43,55.55),(.74,6,.84),copper,M,.16)
                    for j in range(12):
                        x=b.r.uniform(-5,5);z=57+b.r.uniform(0,3)
                        rod((x,-1,z),(x+.42,b.r.uniform(.52,3),z),.45,coal,'obsidian',.08,5)
                    b.mark('warm',(0,3,57))
    with piece('anvils',(0,63,0)):
        for i in range(7):
            with yaw(i*360/7):
                with at((0,0,36),k=1.49):
                    if far:
                        box((0,2,0),(8,3.2,4),copper,M,e=.23)
                    else:
                        anvil(copper,fire)
                        for j in (-1,1):joint((j*2.51,2.63,1.97),.28)
angles_extra=dict(mossgrave=(66,17,(9,34,-2,16,10)),jadewater=(100,38,(7,55,0,14,32)),emberfall=(120,17,(11,34,0,20,10)))


@site
def cinder():
    steel='413d3d';coal='211e23';flame='e14a19';corona='fda647'
    center=(0,55,0)
    with piece():
        if far:
            oval(center,(22,22,22),'6c3428','clinker',14,.24)
            for j in range(3):
                with at(center,(j*51,31*j,0)):ring((0,0,0),21.6,.71,.5,flame,P,16,.76)
        else:
            import bmesh
            bm=bmesh.new()
            bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)
            oval(center,(20.23,20.23,20.23),flame,P,44,1.16)
            # The dual of a distorted icosphere gives shared, irregular
            # fracture lines. Cast an inclined crust tile over each cell.
            for v in bm.verts:
                v.co=norm(A(v.co)+rg.normal(0,.046,3))
            for v in bm.verts:
                d=A(v.co);u,w,_=frame(d)
                around=[norm(A(f.calc_center_median())) for f in v.link_faces]
                q=A(sorted(around,key=lambda p:atan2(p@w,p@u)))
                n=len(q);r=rg.uniform(20.81,22.26)
                t=norm(d+(q-d)*rg.uniform(.84,.98))
                V=np.vstack((q*19.6,t*(r-.23),norm(d+(t-d)*.93)*r,d[None]*(r+.09)))+center
                c=rg.choice(['572e27','37272a','433136','754132','513029','29212a'])
                for j in range(n):
                    a=(j+1)%n
                    b.poly(V,[(j,a,n+a,n+j)],'clinker','983d20',emit=.19,orient=False)
                    b.poly(V,[(n+j,n+a,2*n+a,2*n+j),(2*n+j,2*n+a,n*3)],'clinker',c,orient=False)
            bm.free()
            for j in range(27):
                q=A(center)+norm(rg.normal(size=3))*rg.uniform(22.42,26.6)
                b.rock(q,(.33,.67,.44),'clinker',corona if j%7==0 else coal,1,cuts=2,emit=.89 if j%7==0 else 0)
        # Throne of iron and an equatorial grate
        for i in range(6):
            with yaw(30+60*i):
                box((0,-1,40),(8,10,12),steel,'basalt',.7,col=True,t=.71)
                beam((0,2,40),(0,24,32),5,6,steel,M,.52,col=True)
                if not far:
                    beam((0,1,43),(0,24,34),1.34,1.28,flame,P,.08,1)
                    for j in range(3):
                        z=39-j*3.1
                        box((0,6+j*8,z),(6.54,1.33,7.75),'894135',M,.21)
                    disc((0,5,43),2.35,1,coal)
                    disc((0,5,43.57),1.72,.44,corona,P,e=.68)
                    for a in (-1,1):
                        if i not in (1,4):beam((a*2.36,3,43),(a*2.36,22,35),.48,.58,bronze,M)
                        for k in range(4):
                            offset=7.6 if i in (1,4) else 4.27
                            drift((a*offset,0,36+k*3),1.3,'basalt',('493e38','3f3938','58514b'),False,4)
                    # The side stair colliders run into two original plinths.
                    # Keep the new grilles off these two faces.
                    if i in (1,4):continue
                    for k in range(8):
                        with at((0,5,43.87),(0,0,45*k)):joint((0,2.01,0),.22)
                    for k in range(5):
                        box((k*.52-1,5,43.91),(.23,3.81,.29),ironwork,M)
        ring((0,23,0),31,5,2.6,coal,n=12 if far else 48)
        for i in range(12):
            with yaw(i*30):
                with at((0,22,35)):
                    with yaw(90):
                        b.extr([(-14,29),(-6,20),(0,0),(5,-3),(1,18)],1.8, M,steel)
                if far:continue
                for a in (-1,1):
                    beam((a*.97,22,35),(a*.97,51,49),.43,.45,'975137',M)
                disc((0,26,37),1.59,.65,'b87847')
                joint((0,26,37.37),.64)
        if not far:
            ring((0,24,0),32,4,.54,flame,P,48,.86)
            for i in range(24):
                with yaw(15*i):
                    beam((0,23,31),(0,15,14),.91,1.13,steel,M)
                    beam((0,15,14),(0,21,4),1.12,1.62,coal,M)
                    joint((0,15,14),.48,bronze)
            ring((0,15,0),14,4,1.03,steel,n=24)
            spin((0,13,0),[(6,-.5),(12,.5),(14,2),(6,6),(3,8)],bronze,M,36)
            ring((0,13.14,0),9,.41,.36,flame,P,40,.75)
            for j in range(12):
                with yaw(30*j):
                    beam((0,13,9),(0,9,6),.68,.71,steel,M)
                    beam((0,9,6),(0,9,2),.62,.64,ironwork,M)
            ring((0,9,0),2.62,.9,1.12,bronze)
            # Crosswalks leading into the furnace
            for j in range(4):
                with yaw(90*j):
                    stairs((0,0,49),4,8,5,steel,M)
                    for a in (-1,1):
                        x=a*3
                        box((x,-.5,48),(1.29,11,1.25),steel,M,.13,col=True)
                        box((x,4.11,48.65),(.42,1.21,.17),flame,P,e=1.1)
                        light((a*3.19,5.48,48),1.26,corona)
                        for h in (1,3.3,4.86):
                            box((a*3.21,h,48),(1.29,.32,1.54),bronze,M,.08)
                            for k in (-1,1):joint((a*3.21+k*.44,h,48.78),.117)
                        drift((a*5.6,0,48),.78,'clinker',('493c32','423936','625044'),False)
                        beam((x,2.,49),(x,5.5,41),.15,.21,brass,M)
                        box((x,2.14,41),( .44,6.81,.46),bronze,M,.09)
                        beam((x,5.4,41),(a*2.35,5.23,40.62),.19,.21,brass,M)
                    box((0,3.5,23),(5,1,36),steel,M,.12,col=True)
                    for x in (-2.35,2.35):
                        box((x,5.23,23),(.18,.21,36),brass,col=True)
                        box((x,4,23),(.16,.07,36),bronze,M)
                        for k in range(9):
                            z=6+k*4.23
                            box((x,4.55,z),(.25,1.59,.28),coal)
                            if k%2==0:
                                box((x,-1,z),(.72,10,.72),steel,col=True)
                                joint((x,5.18,z+.15),.13,bronze)
                    for k in range(20):
                        with b.detail():box((0,4,6+k*1.78),(4.21,.07,1.46),rg.choice(['615954','4e4b49','3d3735']))
                    b.mark('warm',(0,5,39))
            box((0,3.45,0),(11,1.1,11),steel,M,.27,col=True)
            spin((0,4,0),[(2.3,0),(2.3,.5),(1.17,.96),(1.17,2),(2.3,2.32)],'884836',M)
            light((0,7,0),1.82,corona)
            block((0,5,0),(3,2,3))
    for j in range(2):
        with piece(['ecliptic','meridian'][j],center):
            with at(r=(30 if j==0 else 76,23 if j==0 else -25,0)):
                r=[36,42][j]
                ring((0,0,0),r,2.84,3.8,steel,n=16 if far else 64)
                if not far:
                    for a in (-1,1):
                        ring((0,a*1.85,0),r,.56,.46,bronze,M,64)
                        ring((0,a*.94,0),r+1.45,.33,.29,brass,n=64)
                    for i in range(24):
                        with yaw(15*i):
                            box((0,0,r),(1.38,4.78,3.48),'9c5439',M,.18)
                            joint((0,0,r+1.76),.51,edge)
                            if i%6==0:
                                disc((0,0,r+1.89),2.6,.92,brass)
                                disc((0,0,r+2.44),1.94,.34,coal)
                                disc((0,0,r+2.68),.93,.22,corona,P,n=12,e=.86)
@site
def hollow():
    lawn='515e30';sand='967a58';red='783c29';cream='baa77b'
    with piece():
        for i in range(7):
            y=5.8*i;r=32-i*2.49
            z=15-i*1.3
            # Sod roofs, the front cut off on a chord
            profile=[(x*r,u*r) for x,u in [(-.97,.45),(-1,-.08),(-.78,-.63),(-.4,-.91),(0,-1),(.4,-.91),(.78,-.63),(1,-.08),(.97,.45)]]
            profile[0]=(-r*.97,z-3);profile[-1]=(r*.97,z-3)
            b.prism(profile,-6 if not i else y-.14,y+5.5,'grass',['485631','536438','465433'][i%3])
            box((0,y+2.66,z-1.5),(r*1.86,5.5,3.14),sand,'plaster',.18,col=i==0)
            if far:
                for j in (-2,-1,0,1,2):
                    box((j*r*.34,y+2.35,z+.14),(3,4,.52),dark,W)
                    if (i+j)%4==1:box((j*r*.34,y+3,z+.47),(1.33,1.28,.24),lit,P,e=.61)
                box((0,y+5.45,z),(r*2,1.11,3),lawn,'grass')
                continue
            if not i:
                block((0,0,-2),(57,11,32))
                block((0,0,-21),(39,11,15))
            for a in (-1,1):
                box((0,y+2.8+a*2.46,z+.19),(r*1.91,.41,.59),dark,W)
            for j in range(-int((r-2)/6.6),int((r-2)/6.6)+1):
                with at((j*6.6,y,z)):
                    door=i==0 and j==0
                    c=rg.choice([red,'475644','71462f','423735','574430'])
                    if door:block((0,2,.5),(4.6,4,1))
                    w=2.28 if door else rg.uniform(1.18,1.9)
                    h=4.48 if door else rg.uniform(3.1,4.29)
                    lit_room=(j*3+i)%5==1 or door
                    # The old round doors survive here and there between newer bays
                    if door or (i+j*3)%11==0:
                        disc((0,w+.12,.34),w+.27,.84,dark,W,24)
                        disc((0,w+.12,.84),w,.26,c,W,24)
                        ring((0,w+.12,.97),w-.15,.17,.19,bronze,n=22,vertical=True)
                        disc((.62*w,w,.99),.2,.31,brass)
                        for a in (-1,1):
                            box((-.58*w,w+a*.51*w,1.03),(.57*w,.18,.15),ironwork)
                        disc((0,w*1.38,1),.52,.21,lit if lit_room else ink,P,12,.74 if lit_room else 0)
                        if door:
                            ring((0,w*1.38,1.15),.52,.11,.14,brass,n=20,vertical=True)
                            ring((.62*w,w-.26,1.23),.29,.095,.123,brass,n=18,vertical=True)
                            for a in (-1,1):
                                beam((-.35,w*1.38+a*.35,1.14),(.35,w*1.38-a*.35,1.14),.063,.069,dark)
                            with b.detail():
                                for k in range(-4,5):
                                    u=k*.43
                                    box((u,w+.12,.978),(.037,sqrt(w*w-u*u)*1.84,.032),dark,W)
                                    for a in (-1,1):joint((u,w+a*.51*w,1.12),.08)
                    else:
                        box((0,h*.5,.24),(w*2+.57,h+.62,.7),dark,W,.12)
                        box((0,h*.5,.64),(w*2,h,.22),c,W)
                        for a in (-1,1):
                            box((a*w*.86,h*.5,.81),(.21,h,.14),oak,W)
                            box((a*w*.27,h*.7,.78),(w*.45,1.12,.12),lit if lit_room else ink,P,e=.79 if lit_room else 0)
                        box((0,h*.34,.81),(w*1.8,.18,.18),ironwork)
                        joint((w*.57,h*.4,.78),.16)
                    for a in (-1,1):
                        beam((a*2.61,0,.51),(a*2.61+.21,5.53,.33),.44,.52,dark)
                    # the gallery follows a shallow catenary between outer posts
                    sag=.49*(j*6.6/r)**2
                    if i:
                        box((0,.25+sag,1.08),(6.67,.43,2.54),oak,W)
                        beam((-3.25,1.84+sag,2.11),(3.25,1.84+sag+.12*j,2.11),.19,.21,oak)
                        for a in (-1,1):
                            box((a*2.94,1+sag,2.1),(.24,2.01,.26),dark,W)
                            beam((a*2.71,-1.05,.14),(a*2.71,.29,2.1),.32,.36,dark)
                    if (i+j)%4==0:vine((2.86,6.05,1.96),rg.uniform(1.3,4.45))
                    for k in range(5):sprig((rg.uniform(-3,3),6,1.5),rg.uniform(.8,2.41),n=3)
                    if (i+j)%5==2:
                        spin((-2.06,.47,1.59),[(.32,0),(.51,.81),(.54,.99)],red,'brick',10)
                        sprig((-2.06,1.4,1.59),1.39,n=9,cell='broad')
            if not i:
                for a in (-1,1):
                    for k in range(8):
                        x=a*(4.1+3.67*k)
                        if a<0 or k<2:drift((x,0,z+1.63),.74)
                        for h in (.52,1.56,2.86,4.04):
                            box((x,h,z+.19),(rg.uniform(1.09,1.76),1.13,.87),rg.choice(['75705c','655646','71614c']),'ashlar',.14)
            box((0,y+5.8,z-.61),(r*1.98,.79,5.21),lawn,'grass',.24)
            for a in (-1,1):
                for j in range(6):
                    x=a*r*cos(rad(j*18));zz=min(z-2,-r*sin(rad(j*18))+4)
                    b.rock((x*.98,y+2.7,zz),(6.47,4.31,6.55),'grass',['606d3b','4c5735',lawn][(i+j)%3],1,cuts=1)
                    if not i:block((x,1,zz),(6,6,7))
            if not far:
                edge=[(xx*1.05,zz*1.04) for xx,zz in profile]
                b.prism(edge,y+4.62,y+5.8,'grass','626836')
                for j in range(7):
                    x=b.r.uniform(-r*.71,r*.71)
                    oval((x,y+6,z+.79),(1.53,.65,1.22),'6a793d','grass',5)
                    with yaw(j*28-84,(0,y+5.75,0)):
                        sprig((0,0,-r),3.2,n=12,cell='broad')
                        tube([(0,0,-r,.58),(1,-1,-r-1,.51),(3,-3,-r-.51,.31),(2,-6,-r-1,.09)],dark,'bark',6)
        oval((0,40,-4),(19,4.5,14),lawn,'grass',7 if far else 16)
        for a,h in [(-1,57),(1,54),(0,59)]:
            x=a*8
            tube([(0,39,-3,4),(1,48,-4,3),(x,51,-3,2),(x+a,h,-3,1.6)],'493831','brick',6 if far else 24,steps=3)
            spin((x+a,h,-3),[(2.3,-1),(2.31,.19)],ink,'brick',6 if far else 24)
            if not far:
                for j in range(2):
                    tube([(x,51,-3,1.36),(x+a*4+3,53,-6+j*6,.92),(x+a*4+3,56-j,-6+j*6,.91)],'584138','brick',8)
                    ring((x+a*4+3,56-j,-6+j*6),.96,.34,.63,brass,n=8)
        if not far:
            for j in range(8):
                with yaw(rg.uniform(-3,3),(0,.008,16.52+j*1.37)):
                    for a in (-1,1):
                        box((a*1.53,0,0),(rg.uniform(2.6,3.08),.17,1.24),rg.choice(['776958','867862','6c6559']),'flagstone',.12)
            for a in (-1,1):
                for j in range(6):
                    with at((0,2.33,16),(0,0,a*(j+.5)*16)):
                        box((0,2.63,0),(.68,.34,.43),'bc7431',W,.06)
                box((a*2,5.17,16.6),(4.11,.46,2.1),dark,W,.09)
                light((a*3.13,2.68,15.91),1.38,lit,True)
                for j in range(8):
                    with at((a*(4+j*.54),0,18+j)):
                        box((0,.14,0),(.27,2.15,.22),oak,W,.07,col=True)
                        if j<7:beam((0,.65,0),(.54*a,.65,1),.16,.19,oak)
                        sprig((a,0,.5),1.48,n=11)
                        sprig((a,0,.5),1.66,('bc7639','c99753','9e4935'),5,'flower')
                        drift((a*.39,-.12,0),.46,n=4)
            disc((21,9,17),1.41,11,oak,W)
            box((21,.09,22),(18,.23,9),'354d49',P,.08,.06)
            block((21,.05,22),(18,.26,9))
            for x in (12,30):
                for k in range(4):drift((x+(-.8 if x==12 else .8),0,18+2*k),.76,n=4)
            for x in (12,30):box((x,-.33,22),(.66,1.48,10),'896046',W,.16,col=True)
    with piece('mill',(21,9,21)):wheel(8.51,3,'573f31',bronze,12,True)
    with piece('vane',(0,57,-3)):
        rod((0,-1,0),(0,6,0),.36,brass)
        beam((-11,4,0),(12,4,0),.36,.41,brass,M)
        b.extr([(9,2),(13,4),(9,6)],.56, M,brass)
        # Explicit fans on both sides keep the swallowtail notch open.
        tail=[(-10,4),(-12,7),(-4,6),(-4,2),(-12,1)]
        panels=[(s,s+j,s+j+1) for s in (0,5) for j in range(1,4)]
        edges=[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)]
        b.poly([(x,y,z) for z in (-.235,.235) for x,y in tail],panels+edges,M,'395653')
        if not far:
            for i in range(4):joint((-5-1.4*i,4,.25),.26,brass)
            disc((0,4,0),1.1,.84,brass)
            disc((0,4,.45),.61,.16,honey,P,e=1)
angles_extra.update(cinder=(95,12,(5,61,0,17,35)),hollow=(64,17,(4,27,0,4,15)))


@site
def greywater():
    slate='404957';silver='849497';ice='b0bbb6';blue='263644';copper='a97342'
    with piece():
        # Long folded shank and splayed mooring toes
        leg=[(-7,-6,0,4),(-7,3,0,3.1),(-11,22,0,2.23),(-10,25,0,3.37),(-4,46,0,3.24)]
        tube(leg,slate,M,6 if far else 28,steps=4)
        if not far:
            for p,q in zip(leg,leg[1:]):beam(p[:3],q[:3],p[3]*1.61,p[3]*1.61,slate,M,col=True)
            for j in [-1,0,1,3]:
                with yaw(90+j*36,(-7,0,0)):
                    tube([(0,1,0,2),(0,1,9,1.31),(1,.27,17,.88),(1,-6,18,.28)],blue,M,8)
                    block((0,-.68,8),(2.3,4,16))
                    for z in (4,7,10,13):
                        with at((.1+z*.04,.94-z*.023,z),(90,0,0)):
                            ring((0,0,0),2.05-.064*z,.24,.47,bronze,n=16)
                    drift((1,0,16),1.36,colors=('525153','646263','787675'))
            for k in range(25):
                y=3.3+k*1.47
                x=np.interp(y,[3,22,25,46],[-7,-11,-10,-4])
                r=np.interp(y,[3,22,25,46],[3.12,2.27,3.35,3.24])
                with at((x,y,0),(0,0,12 if y<22 else -16)):
                    spin((0,0,0),[(r+.27,-.82),(r+.34,-.71),(r+.04,.78)],rg.choice(['455462','596572',slate,blue]),M,24,cap=False)
                    for j in range(6):
                        with yaw(j*60+k%2*30):joint((0,-.49,r+.3),.156,brass)
            for j in range(9):
                with yaw(j*40,(-7,0,0)):
                    drift((0,0,3.3),1.24)
                    sprig((0,.1,4.54),1.6,('777654','95906a','766947'),8,'pine')
            oval((-10.5,24,0),(3.67,4,3.6),blue)
            for j in (-1,1):disc((-10.5,24,j*3.28),1.86,.55,bronze)
            for y in (3,4.5,6):ring((-7,y,0),3.22,.36,.44,copper,n=12)
            tube([(-2,44,1,2.8),(8,35,1,2.18),(-5,32,2,1.89),(-21,36,3,1.32),(-27,42,4,.54)],slate,M,18,steps=4)
        tube([(-41,49,0,1,2),(-27,51,0,7,9),(-10,51,0,12,14),(4,49,0,13,11),(13,51,0,7,8),(16,54,0,4,4)],silver,M,8 if far else 36,steps=4)
        neck=[(5,50,0,9),(14,55,0,7.1),(16,61,0,6),(13,66,0,5.55),(5,73,0,4.6),(4,80,0,4.49),(9,87,0,4.72),(16,89,0,5.5)]
        tube(neck,ice,M,7 if far else 32,steps=5)
        oval((17,89,0),(10,5.8,5.46),silver,M,6 if far else 28)
        tube([(21,89,0,3.42,3.1),(29,88,0,2.69,2.35),(50,85,0,.17,.16)],copper,M,5 if far else 24)
        tube([(15,92,0,3.62),(5,94,0,1.7),(-11,90,0,.16)],blue,'slate',5 if far else 18,steps=4)
        if not far:
            tube([(25,88,0,2.77),(34,87,0,1.99),(50,85,0,.14)],brass,M,8)
            for a in (-1,1):
                tube([(25,88,a*2.73,.23),(35,86.79,a*1.79,.2),(50,85,a*.14,.09)],ink,n=5)
                tube([(22,91,a*4,1.2),(16,91,a*4.8,1.39),(6,91,a*3,1.16),(-8,85,a*3,.05)],blue,'slate',8)
                for r,z,c,e in [(2,5,blue,0),(1.39,5.31,brass,.77),(.76,5.58,ink,0)]:
                    disc((19,89.5,a*z),r,.55,c,P,e=e)
                gem((19.27,90,a*5.94),.39,ice)
                for j in range(3):
                    tube([(x-1.3*j,y-.54*j,z+a*(r*.966-.31*j*j),.41 if j else .27) for x,y,z,r in neck],silver if j else slate,M,8,steps=4)
                for k,(x,y,z,r) in enumerate(spline(neck,3)[2:-3]):
                    tube([(x-.4,y,a*r*.82,.94),(x-2,y-1,a*r,1.19),(x-4,y-3,a*r*.88,.62),(x-6,y-5,a*r*.73,.06)],silver if k%3 else '687982',M,8)
                # Cupped primaries, raised quill and two peened fasteners
                with at(k=(1,1,a)):
                    for row in range(4):
                        for i in range(13-row):
                            x=-24+i*2.85+row*3.1;y=50+row*3.06+sin(i*.37)
                            z=10.65+row*.97+3*sin(pi*i/(13-row))
                            u=rg.uniform(.92,1.11)*(17-row*3.36)
                            d=(4+i*.69-row*.47)*rg.uniform(.91,1.09)
                            p=[(x+3,y+3,z*.61,1.91,1.1),(x,y,z,2.83,1.47),(x-u*.44,y-d*.57,z+.04,2.22,1.12),
                               (x-u*.84,y-d*.93,z-.9,1.27,.76),(x-u,y-d,z-1.65,.09,.11)]
                            tube(p,[blue,slate,'536779','71818b','849298'][row+(i%4==1)],'slate',9,steps=2)
                            tube([(xx,yy,zz+w-.02,.19-.036*k) for k,(xx,yy,zz,h,w) in enumerate(p)],'909993',M,5,cap=False)
                            for s in (-1,1):joint((x+.61*s,y-.63*s,z+1.36),.22,brass)
                for i in range(5):
                    tube([(-18,52,a*i*2,1.92),(-32,51,a*i*2.53,2.32),(-47+i,43+i,a*i*3,.12)],slate,'slate',7)
        box((-14,61,0),(27,2,20),blue,W,.3)
        if far:
            box((-15,65,0),(17,9,15),oak,W)
            with at((-15,69,0)):b.extr([(-10,0),(0,7),(10,0)],16,'slate',blue)
            for a in (-1,1):
                tube([(-44,44,10*a,1),(-27,50,11*a,5),(-11,53,13*a,7),(7,57,10*a,1)],slate,'slate',7)
            tube([(-2,44,1,2.8),(8,35,1,2.18),(-5,32,2,1.89),(-21,36,3,1.32),(-27,42,4,.54)],slate,M,5)
            box((-6,1,10),(24,1,5),oak,W)
        else:
            cottage((-15,62,0),16,6.5,14,'92795e','374455')
            for a in (-1,1):
                with at((-15,62,0),k=(1,1,a)):
                    for x in range(-8,9,4):
                        box((x,3.2,7.16),(.49,6.6,.72),dark,W,.09)
                        beam((x,-4,5),(x,-.7,10.2),.67,.78,oak)
                    for j in range(6):box((0,.28+j*.27,7.18),(16,.24,.42),oak,W)
                    for s in (-1,1):
                        beam((0,13.9,7.88),(s*10.41,4.81,7.88),.64,.78,dark)
                        for k in range(6):
                            beam((s*k*1.74,14.2-k*1.48,0),(s*(k+1.19)*1.74,12.46-k*1.48,0),16.37,.39,rg.choice([blue,slate,'43505a']),'slate')
                    box((0,-1.76,10),(27,.82,.94),oak,W,.11)
            for a in (-1,1):
                box((-14,63.4,a*9.6),(27,.34,.31),brass)
                for k in range(8):
                    box((-27+k*3.7,62.7,a*9.6),(.33,1.6,.31),dark,W)
                    if k==0:light((-27+k*3.7,64,a*9.6),.86)
                for j in range(6):
                    x=8+j
                    tube([(x,54,a*5,1.08),(x+2,49,a*6,1.81),(x+1,42+abs(j-3),a*5,.14)],silver,M,7)
            rod((-24,61,-5),(-24,81,-5),.29,oak,W)

            with at((-24,0,-5)):b.extr([(0,80),(-10,78),(0,76)],.2,F,'82382b')
            # dock, fenders, capstans & a narrow skiff
            box((-6,1,10),(24,1,5),oak,W,.13,col=True)
            stairs((1,0,16),1.5,3.5,4,oak,W)
            for i in range(7):
                x=-17+i*3.7
                box((x,-1.7,8),(.71,9,.71),dark,W,.11,col=True)
                if i in (0,3,6):light((x,3.17,8),.86,lit,True)
                ring((x,2.32,8),.8,.26,.41,brass,n=10,vertical=True)
            with b.detail():
                for j in range(6):
                    x=-17+j*3.7
                    if j==4:continue
                    tube([(x,2.43,8,.086),(x+1.87,1.83,8.12,.086),(x+3.7,2.43,8,.086)],oak,W,6,cap=False,steps=4)
                for k in range(5):ring((-15,1.61+.111*k,10),.83-.061*k,.14,.125,'927457',W,18)
            for i in range(21):
                box((-17.42+1.14*i,1.51,10),(1.1,.08,5.2),oak if i%2 else '947255',W,.022)
            for a in (-1,1):
                x=1+a*3
                box((x,-.98,12),(.49,9.99,.5),blue,W,.05,col=True)
                beam((x,4,12),(x,4,14),.27,.31,oak)
                light((x,3.44,13.73),1.12)
                for j in range(3):ring((x,1.86+j*.23,12),.42,.17,.15,honey,W,10)
            for i in range(4):
                x=-7-i*1.56
                spin((x,1.52,10),[(.57,0),(.71,.87),(.56,1.56)],oak,W,10)
                for y in (1.73,2.86):ring((x,y,10),.66,.12,.11,blue,n=10)
                block((x,2.2,10),(1.1,1.6,1.1))
            for a in (-1,1):
                for j in range(9):
                    x=-24+3.44*j
                    h=51-np.interp(x,[-27,-10,4,13],[7,12,13,7])
                    tube([(x+4,h+3,a*6,1.07),(x,h+.46,a*4,1.84),(x-6,h-.91,a*2,.14)],'627682',M,9,steps=2)
                drift((1+a*4.6,-.1,14),.88)
                for j in range(4):
                    ring((1+a*3,3.3+j*.155,12),.36,.11,.145,'94795c',W,10)
            with at((-11,0,15)):
                tube([(-6,1,0,.37,.15),(-3,.27,0,.77,1.41),(2,.27,0,.78,1.52),(5,1,0,.38,.14)],'703f30',W,18,steps=3)
                for a in (-1,1):
                    tube([(-6,1,0,.15),(-3,.79,a*1.04,.17),(2,.76,a*1.22,.17),(5,1,0,.12)],oak,W,8,steps=4)
                for i in range(4):box((-3+i*1.65,1.05,0),(.52,.2,2.49),oak,W)
                block((0,.3,0),(9,1.7,2.34))
                beam((-2,.84,-2.36),(1,1.61,2.78),.12,.14,oak)
                beam((1,1.61,2.78),(1.7,1.79,3.96),.57,.14,copper)
    with piece('lamp',(43,86,0)):
        rod((0,0,0),(0,-11,0),.26,brass)
        spin((0,-15,0),[(2,-5),(3.6,-2),(3,3),(1,5)],lit,F,6 if far else 24,.83)
        if not far:
            spin((0,-11,0),[(4,-1),(1,1),(.39,2)],blue,M)
            spin((0,-20,0),[(.27,-3),(2,-.4),(2.61,0)],brass,M)
            for i in range(6):
                with yaw(60*i):tube([(0,-20,2,.19),(0,-17,3.61,.19),(0,-12,3,.19)],blue,n=6)
            b.mark('warm',(0,-15,0))
    with piece('fish',(-24,40,0)):
        rod((0,2,0),(0,-9,0),.22,brass)
        for j in range(5):
            with yaw(j*72):
                h=-14-j*2.4
                beam((0,-8,0),(0,-8,9),.24,.22,brass)
                rod((0,-8,9),(0,h,9),.137,brass,n=5)
                with at((0,h,9)):
                    if far:box((0,0,0),(6,2,1),silver)
                    else:
                        oval((0,0,0),(3.8,1.6,.83),silver,M,10)
                        b.extr([(-5.4,-1.86),(-2.45,0),(-5.4,1.86)],.57,M,slate)
                        for a in (-1,1):
                            gem((2,.23,.78*a),.58,lit,1.1)
                            for k in range(3):joint((-1.75+k*.89,0,.76*a),.23)

def foliage(layers,count,size,colors,cell='broad'):
    # Seed sprays by area rather than vertex density. Reject inward faces
    # and use the clipped volume's normals to light the outer leaf layer.
    ds=[d for d in b.k['s'] if int(d['u2'][0,0,0]) in [L[l] for l in layers]]
    P=np.concatenate([d['p'] for d in ds]);n=np.concatenate([d['n'] for d in ds]).mean(1)
    area=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)
    area[(n[:,1]<-.5)|(P[:,:,1].max(1)<0)]=0
    for j in rg.choice(len(P),count,p=area/area.sum()):
        p=rg.dirichlet([1,1,1])@P[j]
        if p[1]<0 or (abs(p[0])<4.7 and p[1]<3):continue
        k=rg.uniform(.55,1.3)*size
        a=rg.uniform(0,pi)
        b.card(p-n[j]*.13,n[j]*.55+[.5*sin(a*5),.64,.44*cos(a*5)],(cos(a),.26,-sin(a)),k,k,cell,rg.choice(colors),nrm=n[j]+[0,.56,0],wind=.08)

@site
def kingsfold():
    hedge='233d30';lime='4d6536';fern='364f2e';dusk='192f2a';rose='a94b36'
    with piece():
        for s in (-1,1):
            box((s*15,12,0),(20,36,33),hedge,'forest',1.37,col=True)
            if not far:
                for j in range(5):
                    box((s*15,3+j*6,0),(20.7,rg.uniform(3,5.5),34),rg.choice([hedge,fern]),'grass',.8)
                    box((s*(6+j*2.3),16,17.1),(.29,28,.42),ironwork)
                for j in range(5):
                    drift((s*(7+j*2.1),0,17.6),1.21)
        box((0,21,0),(13,18,33),hedge,'forest',1.1,col=True)
        for x,z,r,h in [(-24,15,8,39),(24,15,8,36),(-21,-12,9,48),(21,-12,9,43),(0,-10,11,38)]:
            # Set the back of the passage against the tested end wall.
            if not far:block((x,h*.5-3,z),(r*1.73,h+6,r*1.73))
            if x==0:z=-11.65
            spin((x,0,z),[(r,-6),(r,h-7),(r+1,h-5),(r+1,h)],fern,'forest',6 if far else 16)
            if far:
                for j in range(6):
                    with yaw(j*60,(x,0,z)):box((0,h+1.58,r-.4),(4.4,4.8,4.1),fern,'grass')
                continue
            for y in ((3,h-5,h) if x else (h-5,h)):
                ring((x,y,z),r if y<h-6 else r+.94,.68,.44 if y<h-6 else .52,ironwork if y<h-6 else lime,M if y<h-6 else 'grass',24)
            for j in range(8):
                with yaw(45*j,(x,0,z)):
                    box((0,h+1.57,r-.4),(4.1,rg.uniform(4.2,5.74),3.81),fern,'forest',.62)
                    box((0,(h-5)*.5,r),(.33,h-5,.36),ironwork)
                    if j==1:vine((0,h-.3,r+1.1),rg.uniform(4,12))
                    if j%2==0:
                        y=h-13 if j else 11
                        box((0,y,r),(1.8,4,.86),dusk,W,.12)
                        box((0,y,r+.46),(.57,3.1,.13),lit if not j else ink,P,e=.68 if not j else 0)
                    for y in range(4 if x or j else 9,int(h-6),5):
                        b.rock((rg.uniform(-2,2),y,r-.2),(rg.uniform(1.48,3.4),3.38,rg.uniform(.74,1.46)),'grass',rg.choice([hedge,fern,lime]),1,cuts=0)
                    if x or j:drift((0,0,r),1.62,n=3)
        if not far:
            for a in (-1,1):
                box((a*2.21,4.1,-.89),(4.3,8.01,.76),dark,W,.12)
                for h in (1.91,5.74):
                    box((a*2.21,h,-.47),(4.1,.34,.16),ironwork)
                ring((a*.64,2.43,-.43),.33,.13,.12,brass,n=16,vertical=True)
                box((a*1.1,4.41,-.47),(.37,1.11,.19),lit,F,e=.42)
            for x in range(-16,17,4):
                box((x,31,16),(2.9,3.5,3.12),lime,'grass',.46)
                vine((x,31,17.36),rg.uniform(4,11))
            for a in (-1,1):
                for j in range(112):
                    x=rg.uniform(5.2,14) if j%2 else rg.uniform(.24,14)
                    y=rg.uniform(1,27) if j%2 else rg.uniform(17,29)
                    sprig((a*x,y,17.13),rg.uniform(1.3,2.54),n=4,cell='broad')
                for k in range(7):
                    sprig((a*4.35,.04,18+2*k),1.54,n=9)
                    drift((a*4.25,0,18+2*k),.43,n=3)
            for y in (18,26):
                box((0,y,17.21),(33,.39,.48),ironwork)
                for x in range(-16,17,4):joint((x,y,17.47),.21)
            for a in (-1,1):
                for j in range(6):
                    y=11+2.3*j
                    oval((a*(5.3-j*.79),y-j*1.24,16.8),(1.66,1.85,1.54),lime,'grass',7)
                for z in (-14,-6,2,10,17):
                    box((a*4.81,6,z),(.68,12,.95),dusk,W,.12,col=True)
                    if z in (2,17):light((a*4.16,3.5,z),1.35,lit,True)
                ladder((a*13,0,24.6),34,2,14)
                for k in range(6):
                    z=21+k*2.3;x=a*(5.5+k*.67)
                    oval((x,.74,z),(1.55,1.59,1.67),fern,'forest',8)
                    block((x,.68,z),(2.3,2,2))
                    sprig((x,1.5,z),1.41,(rose,'875039','844636'),8,'flower')
                    sprig((x,.22,z),2.4,n=10,cell='broad')
                    if k%2==0:drift((x+a,0,z),.74,n=5)
            # Giant pair of hedge shears, handles down
            with at((-23,0,30),(-19,0,-8)):
                for a in (-1,1):
                    beam((a*4,1,0),(0,11,0),.87,1.24,'9c5023',W,.13,col=True)
                    with at((a*4,2,0),k=(.75,1.37,1)):
                        ring((0,0,0),1.61,.68,.85,brass,n=12,vertical=True)
                    with at((0,0,a*.48)):
                        b.extr([(-a,10),(a,11),(-a*4,25),(-a*2,13)],.81,M,'838b81')
                disc((0,11,0),1.31,2.3,brass)
                disc((0,11,1.21),.62,.41,ink)
            for z in (-15,-6,2,10,16):
                box((0,11.63,z),(10.5,.87,.93),dark,W,.09)
                for a in (-1,1):
                    beam((a*4.76,7.99,z),(a*2.32,11.62,z),.56,.78,oak,W)
            for a in (-1,1):
                beam((5.39*a,10,18),(0,16.1,18),.52,.55,bronze,M)
                beam((5.39*a,0,18),(5.39*a,10,18),.52,.55,bronze,M)
            for j in range(8):
                with at((0,0,28-j*5),(0,j%2*6-3,0)):
                    box((0,.049,0),(6.62,.18,4.52),rg.choice(['857668','74685b','867968']),S,.06,col=True)
                    with b.detail():
                        for k in (-1,1):
                            box((k*2.89,.14,0),(.065,.013,4.12),bronze)
                            for z in (-1.7,1.7):box((k*2.87,.14,z),(.51,.014,.13),bronze)
                            sprig((k*3.51,.05,1.7),.71,n=6)
            for a in (-1,1):
                for j in range(8):
                    sprig((a*(5.3+j*.47),1.22,20+1.61*j),1.24,n=12,cell='broad')
        else:
            with at((-23,0,30),(-19,0,-8)):
                for a in (-1,1):beam((a*4,1,0),(-a*4,25,0),1.21,1.16,bronze)
            oval((-12,37,11),(7.8,6.8,5.7),fern,'grass',6)
        # Withers, forelock, arched nasal bridge and a split lower jaw
        oval((0,37,5),(20,9,10),fern,'grass',6 if far else 32)
        tube([(7,35,6,7),(12,43,7,6.5),(11,49,9,4.5),(7,51,11,4)],hedge,'forest',6 if far else 24,steps=4)
        tube([(13,51,10,2),(9,52,11,5.2),(5,51,11,4.9),(1,49,12,3),(-4,48,13,2.53),(-6,48,13,2)],lime,'grass',6 if far else 28,steps=3)
        if not far:
            oval((-5.8,48,13),(1.65,1.95,2.59),dusk,'forest',18)
            tube([(-5,46.86,13,1.3),(-1,46,12,1.87),(6,46.9,11,3.33),(9,49,10,2.67)],fern,'forest',20,steps=3)
            for a in (-1,1):
                tube([(18,38,5+a*5,3.43),(9,36,5+a*9,2.82),(-1,36,5+a*9,1.2)],fern,'grass',14,steps=3)
                with at((3.75,51.35,11+a*4.35),(0,0,21)):
                    oval((0,0,0),(1.93,1.1,.81),dusk,'forest',14)
                    oval((0,0,a*.68),(.88,.4,.39),brass,M,12,.26)
                    oval((-.14,0,a*.96),(.32,.34,.16),ink)
                tube([(1,51,12+a*3,1),(4,53,11+a*3.8,1.18),(8,54,11+a*2,.32)],fern,'grass',12,steps=3)
                tube([(10,52,11+a*3,1.4),(15,54,11+a*5,2.2),(18,57,11+a*7,.11)],lime,'grass',14,steps=3)
                tube([(11,52,11+a*3.9,.35),(14,54,11+a*6.54,1),(18,57,11+a*7,.06)],dusk,'grass',10,steps=3)
                oval((-6.65,48.55,13+a*1.8),(.56,.47,.5),ink)
            oval((-12,37,11),(7.8,6.8,5.7),fern,'grass',20)
            tube([(-16,39,5,3),(-22,43,6,2),(-25,47,6,.17)],lime,'grass',12,steps=3)
            foliage(('grass','forest'),3890,2.24,('496331','576838','6c7f3b','345233','667538'))
        for a in (-1,1):
            rack=[(8,53,11+a*2,1.61),(6+a*4,59,11+a*5,1.29),(5+a*10,63,10+a*8,1.08),(5+a*14,70,10+a*10,.16)]
            tube(rack,brass,M,5 if far else 14,steps=5)
            for j in range(3):
                x,y,z,r=spline(rack,4)[3+j*2]
                tube([(x,y,z,.91),(x-a*1.78,y+3,z+a*1.64,.66),(x-a*1.54,y+6.2,z+a*2,.09)],brass,M,4 if far else 10,steps=3)
    with piece('clip',(23,29,24)):
        disc((0,0,-2),3.14,6,dusk,n=6 if far else 16)
        if not far:
            disc((0,0,-5.2),2.72,.82,brass)
            disc((0,0,-5.66),1.88,.43,ink)
            gem((0,0,-6),1.36,lit)
        beam((0,0,0),(10,9,0),1.6,1.76,brass,M,.16)
        beam((10,9,0),(17,-5,0),1.5,1.76,'944728',M,.16)
        if far:
            for a in (-1,1):beam((17,-5,0),(17+a*4,-15,0),1.4,1,'838b81',M)
        if not far:
            for x,y in [(0,0),(10,9),(17,-5)]:
                disc((x,y,0),2.13,2.42,ink)
                disc((x,y,1.38),1.6,.51,brass)
                disc((x,y,1.67),.62,.27,bronze)
                for j in range(12):
                    with at((x,y,0),(0,0,j*30)):box((0,2.16,0),(.66,.79,2.23),brass)
            for a in (-1,1):
                with at((17,-5,a*.29)):b.extr([(-a,0),(a,0),(a*4,-10),(a*.46,-5)],.57,M,'d4e0cd')
angles_extra.update(greywater=(96,16,(5,24,-7,16,6)),kingsfold=(71,8,(3,39,0,12,17)))

# ---- review and export
def count(k):
    return sum(len(d['p']) for ds in k.values() for d in ds)
def study(country,shots):
    # Use the supplied preview shader and Blender glTF importer. Assemble at rest
    # before aiming the camera, and put the preview ground at actual grade.
    argv=sys.argv
    sys.argv=['preview.py','--']
    module=runpy.run_path(os.path.join(os.path.dirname(__file__),'preview.py'))
    sys.argv=argv
    scene=bpy.context.scene
    quick='--quick' in args
    scene.cycles.samples=2 if quick else 3
    scene.cycles.max_bounces=2
    scene.render.threads_mode='AUTO'
    scene.render.image_settings.file_format='PNG'
    scene.view_settings.look='AgX - Medium High Contrast'
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    objects=[]
    for key,(obj,p) in parts.items():
        bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models',filename(key)+'.glb'))
        for o in bpy.context.selected_objects:
            if o.type!='MESH':continue
            base=o.name.split('.')[0]
            if base not in ('mesh','far','det'):
                o.hide_render=True
                continue
            o.location=(p[0],-p[2],p[1])
            module['opt'].update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
            for s in o.material_slots:
                leaf=s.material.name.split('.')[0]=='l'
                s.material=module['material']('surface')
                if leaf:
                    from textures import card
                    atlas=bpy.data.images.get('Sprays')
                    if atlas is None:
                        cache=os.path.join(GAME,'..','.cache','sprays.npy')
                        if not os.path.isfile(cache):np.save(cache,np.hstack([card(k,i+5) for i,k in enumerate(CARDS)]))
                        buf=np.load(cache)
                        atlas=bpy.data.images.new('Sprays',width=buf.shape[1],height=buf.shape[0],alpha=True)
                        atlas.pixels=(buf[::-1]/255.).ravel()
                    nt=s.material.node_tree
                    tex=nt.nodes.new('ShaderNodeTexImage');tex.image=atlas
                    nt.links.new(tex.outputs[1],nt.nodes['Principled BSDF'].inputs['Alpha'])
                    nt.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0
                    nt.links.remove(nt.nodes['Principled BSDF'].inputs['Emission Strength'].links[0])
            objects.append((o,base=='far'))
    bpy.ops.mesh.primitive_plane_add(size=5000)
    g=bpy.context.object;mat=bpy.data.materials.new('Ground');mat.use_nodes=True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.102,.12,.12,1);g.data.materials.append(mat)
    world=bpy.data.worlds.new('Sky');scene.world=world;world.use_nodes=True
    sun=bpy.data.lights.new('light','SUN');sun.angle=.065
    ob=bpy.data.objects.new('light',sun);scene.collection.objects.link(ob);ob.rotation_euler=(rad(44),0,rad(-33))
    cam=bpy.data.cameras.new('Camera');co=bpy.data.objects.new('Camera',cam);scene.collection.objects.link(co);scene.camera=co
    h,ang,foot=angles[country]
    for v in shots:
        night=v.endswith('night')
        v=v.removesuffix('night') or 'hero'
        for o,f in objects:o.hide_render=f!=(v=='far')
        world.node_tree.nodes['Background'].inputs[0].default_value=(.019,.032,.081,1) if night else (.38,.51,.76,1)
        sun.energy=.37 if night else 3.65
        sun.color=(.5,.68,1) if night else (1,.92,.8)
        w=(288 if quick else 480) if v!='far' else (168 if quick else 272)
        scene.view_settings.exposure=1.35 if night else 0.
        scene.render.resolution_x=scene.render.resolution_y=w
        d={'back':ang+158,'side':ang+81,'front':0,'night':ang-28}.get(v,ang)
        radius=600 if v=='far' else 80
        altitude=h*(.65 if v=='back' else .43) if v!='far' else 1.7
        if v=='foot':
            x,z,xx,yy,zz=foot
            co.location=(x,-z,1.7);target=(xx,-zz,yy);cam.lens=19
        else:
            x,y,z=point(d,radius,altitude)
            co.location=(x,-z,y);target=(0,0,h*.49)
            cam.lens=(.88 if country=='greywater' else .78 if v=="side" and country in ("greywater","amberwood","cinder") else 1)*36*radius/(h*(2.4 if v=='far' else dict(ironmoor=1.61,amberwood=1.76,cinder=2.37,hollow=1.79,kingsfold=1.96,jadewater=1.91,emberfall=2.16,mossgrave=1.61).get(country,1.49)))
        if v=='front' and country in ('jadewater','emberfall','cinder'):
            cam.lens*=.76
        if v=='hero' and country in ('emberfall','jadewater','cinder','ironmoor'):
            cam.lens*=.76 if country=='jadewater' else .85
        co.rotation_euler=(mathutils.Vector(target)-co.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=os.path.join(out,filename('')+'_'+v+('night' if night else '')+'.png')
        bpy.ops.render.render(write_still=True)
angles=dict(amberwood=(82,39,(8,14,0,10,-6)),blossom=(85,26,(2,28,0,7,10)),ironmoor=(91,24,(.3,23,0,9,4)))
angles.update(angles_extra)
def filename(key):
    return 'lm_'+country+('_'+key if key else '')
# CRC of each original pivot followed by the ordered collision vertices,
# quantised to micrometres so different libm builds compare consistently.
REFERENCE={
    'amberwood': 3683221295,
    'amberwood_lantern': 2940411985,
    'amberwood_leaves': 144362578,
    'blossom': 1183273316,
    'blossom_peach': 2738795582,
    'blossom_rose': 4177112648,
    'cinder': 1460548702,
    'cinder_ecliptic': 4276760820,
    'cinder_meridian': 4276760820,
    'emberfall': 518280245,
    'emberfall_anvils': 3116048928,
    'greywater': 4058656337,
    'greywater_fish': 4040622732,
    'greywater_lamp': 1018904726,
    'hollow': 437808732,
    'hollow_mill': 2567102824,
    'hollow_vane': 2943267074,
    'ironmoor': 2885694732,
    'ironmoor_crane': 2242630415,
    'ironmoor_fly': 4210401993,
    'jadewater': 1221041565,
    'jadewater_lotus': 150845969,
    'kingsfold': 2520506022,
    'kingsfold_clip': 2795792447,
    'mossgrave': 144761220,
    'mossgrave_bell': 3697844383,
    'mossgrave_wheel': 3238146361,
}
ORDER=('jadewater','greywater','kingsfold','hollow','amberwood','blossom','cinder','emberfall','ironmoor','mossgrave')

def verify(key,q,p):
    positions=np.vstack([np.asarray(p)[None,:]]+[a.reshape(-1,3) for a in q.col])
    assert zlib.crc32(np.rint(positions*1e6).astype('<i4').tobytes())==REFERENCE[filename(key)[3:]],filename(key)

def finish(q,p):
    q.crisp()
    for bucket in (q.k,q.detv,q.farv):
        for d in bucket.get('s',[]):
            h=d['p'][...,1]+p[1]
            stain=np.clip(h/6,0,1)
            bleach=np.clip(h/angles[country][0],0,1)
            value=(.63+.28*stain+.26*bleach)*rg.uniform(.89,1.09)
            d['c'][...,:3]*=np.where(d['u2'][...,1:]>0,1,value[...,None])
            d['c'][...,2]*=.82+.18*stain
    # Small isolated fittings disappear with the detail pass.
    keep=[]
    for d in q.k['s']:
        span=np.ptp(d['p'].reshape(-1,3),axis=0)
        if min(span)<.199 and max(span)<5:q.detv.setdefault('s',[]).append(d)
        else:keep.append(d)
    q.k['s']=keep

def sheet(tag):
    im=Image.new('RGB',(1120,880))
    for i,v in enumerate(('hero','foot','far')):
        for k in range(2):
            w=440 if i<2 else 240
            with Image.open(os.path.join(out,filename('')+'_'+v+('night' if k else '')+'.png')) as src:
                im.paste(src.resize((w,w),Image.Resampling.LANCZOS),(i*440,k*440+(440-w)//2))
    im.save(os.path.join(out,tag+'_'+country+'.jpg'),quality=94)

def overview():
    from PIL import ImageDraw,ImageFont
    for view in ('hero','foot','far','heronight','footnight','farnight'):
        width=256 if 'far' in view else 400
        canvas=Image.new('RGB',(width*5,width*2+72),(19,23,27))
        draw=ImageDraw.Draw(canvas)
        for i,name in enumerate(ORDER):
            x,y=i%5*width,i//5*(width+36)
            with Image.open(os.path.join(out,'lm_'+name+'_'+view+'.png')) as im:
                canvas.paste(im.resize((width,width),Image.Resampling.LANCZOS),(x,y))
            draw.text((x+14,y+width+7),name.capitalize(),fill=(229,221,201),font=ImageFont.load_default(size=18))
        canvas.save(os.path.join(out,'all_'+('night' if view=='heronight' else view)+'.jpg'),quality=96)

if __name__=='__main__':
    shots=next((x.split('=')[1].split(',') for x in args if x.startswith('--shots=')),[])
    tag=next((x.split('=')[1] for x in args if x.startswith('--round=')),None)
    if tag:shots=['hero','foot','far','heronight','footnight','farnight']
    for country in ORDER:
        if '--sheets' in args and '--review' in args and not shots:break
        if any(not x.startswith('--') for x in args) and country not in args:continue
        parts={};b=None;rg=np.random.default_rng(527)
        for far in (False,True):jobs[country]()
        if '--verify' in args:
            assert {filename(k)[3:] for k in parts}=={n for n in REFERENCE if n.split('_')[0]==country}
        bounds=[]
        for key,(q,p) in parts.items():
            finish(q,p)
            if '--verify' in args:
                verify(key,q,p)
            assert count(q.farv)>0
            for mesh in [q.k,q.farv,q.detv]:
                for ds in mesh.values():
                    assert all(np.isfinite(d[k]).all() for d in ds for k in ('p','n','uv','u2','c'))
            pos=np.concatenate([d['p'] for bucket in (q.k,q.detv) for ds in bucket.values() for d in ds]).reshape(-1,3)+p
            bounds.extend([pos.min(0),pos.max(0)])
            print('BOUNDS',filename(key),pos.min(0).round(1),pos.max(0).round(1),count(q.k)+count(q.detv),count(q.farv),flush=True)
        near=sum(count(q.k)+count(q.detv) for q,p in parts.values())
        low=sum(count(q.farv) for q,p in parts.values())
        print('COUNTS',country,near,low,np.ptp(bounds,axis=0).round(1),sum(len(q.col) for q,p in parts.values()),flush=True)
        assert sum(len(q.anchor) for q,p in parts.values())<=4
        if '--quick' not in args:assert near<=145000 and low<=1600
        if '--check' in args:continue
        for key,(q,p) in parts.items():
            if "--review" not in args:q.even();q.save(filename(key),0 if '--quick' in args else (7 if key else 11),16,ground=not key)
        if shots:study(country,shots)
        if tag:sheet(tag)
    if '--sheets' in args:
        overview()


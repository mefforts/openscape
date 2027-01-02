"""Eight monuments. Blender -b --factory-startup --python great3.py
Optional after -- : site names, --study, --shots=hero,near,foot,look,night,far,side,back
--draft skips final surface wear and AO for composition tests only.
--verify tests the saved GLBs against the design. --check reports counts without saving.
"""
import sys,os,math,runpy,random
from math import sin,cos,pi,tau,radians as rad,degrees as deg,sqrt,atan2,ceil
H=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,H)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='--draft' in args
if draft:os.environ['BLUNT']='1'
else:os.environ.pop('BLUNT',None)
import bpy,mathutils
from kit import B,np,rot,hexc,GAME
from PIL import Image,ImageDraw
A=np.array
out=os.path.join(GAME,'..','pictures')
S='ashlar';L='flags';R='lightrock';M='brushed';G='gold';F='fabric';W='planks';K='basalt'
pale='ded0b1';ash='acaa99';stone='b9ad94';dust='978875';slate='64666a';soot='353638'
dark='292931';steel='55555a';iron='423937';rust='89482e';ore='916940';gold='c49757'
bronze='5d5843';green='40605b';patina='658077';bone='efdbaf';red='6e2821';lit='ffc16a'
pm=(-1,1)
def at(*a,**kw):return b.at(*a,**kw)
def yaw(d,p=(0,0,0)):return at(p,(0,d,0))
def pt(d,r,y=0):return (r*sin(rad(d)),y,r*cos(rad(d)))
def col(p,s):
    if not far:b.colbox(p,s)
def box(p,s,c=stone,l=S,C=False,t=1,e=0):
    b.box(p,s,l,c,taper=t,emit=e)
    if C:col(p,s)
def slab(x,y,z,w,h,d,c=stone,l=S,C=False,t=1):
    box((x,y+h/2,z),(w,h,d),c,l,C,t)
def beam(a,q,w,d,c=stone,l=S,C=False,e=0):
    a=A(a);q=A(q);v=q-a
    with at((a+q)/2,(-deg(atan2(v[1],math.hypot(v[0],v[2]))),deg(atan2(v[0],v[2])),0)):
        box((0,0,0),(w,d,np.linalg.norm(v)),c,l,C,e=e)
def rod(a,q,r,c=stone,l=L,t=None,n=7,e=0):
    b.cyl(a,q,r,t,l,c,n,False,emit=e)
def poly(prof,z,d,c=stone,l=L,e=0):
    with at((0,0,z)):b.extr(prof,d,l,c,emit=e)
def vary(c,a=.86,h=1.09):return hexc(c)*rng.uniform(a,h)
def sculpt(rows,c=stone,l=L,n=12,sq=1,flute=0,phase=0,hues=None,rift=0):
    # Horizontal sections. Radius modulation cuts longitudinal arrises.
    T=[];D=[];Q=[];cs=[]
    for j,row in enumerate(rows):
        x,y,z,w,*r=row;d=r[0] if r else w
        V=[]
        for i in range(n):
            a=phase+tau*i/n;f=1-flute*(i%2)
            x0=math.copysign(abs(cos(a))**sq,cos(a));z0=math.copysign(abs(sin(a))**sq,sin(a))
            V.append([x+w*f*x0,y+(rift*sin(13*a+1.4) if j==len(rows)-1 else 0),z+d*f*z0])
        Q.append(V);cs.append(hexc(hues[j] if hues else c))
    for i in range(n):
        k=(i+1)%n
        tint=1 if far else rng.uniform(.81,1.08)
        for j in range(len(rows)-1):
            a,h=Q[j],Q[j+1];u,v=cs[j]*tint,cs[j+1]*tint
            T.extend([[a[i],h[i],h[k]],[a[i],h[k],a[k]]]);D.extend([[u,v,v],[u,v,u]])
        T.extend([[rows[0][:3],Q[0][i],Q[0][k]],[rows[-1][:3],Q[-1][k],Q[-1][i]]])
        D.extend([[cs[0]]*3,[cs[-1]]*3])
    b.tri(T,None,None,l,A(D))
def pipe(rows,c=stone,l=R,n=9,sq=1,hues=None):
    b.loft([(q[:3],q[3],q[-1]) for q in rows],l,c,n,False,sq=sq,tints=hues)
    # Correct the initial tangent test in loft for folded paths.
    d=b.cur['s'][-1];p=d['p'][:2*n];ctr=(b.M@np.r_[.5*(A(rows[0][:3])+rows[1][:3]),1])[:3]
    if ((p.mean(1)-ctr)*d['n'][:2*n,0]).sum()<0:
        m=2*n*(len(rows)-1)
        for k,val in d.items():
            a=val.copy();a[:m]=val[:m,::-1];d[k]=a
        d['n'][:m]*=-1
def loop(x,y,z,rx,ry,w,d,c=iron,l=M,n=16,straight=0,e=0):
    # Continuous polygonal band in XY. straight elongates into a forged link.
    vs=[]
    for i in range(n):
        a=tau*(i+.5)/n
        vs.append([(x+(rx+s*w/2)*cos(a),y+(ry+s*w/2)*sin(a)+math.copysign(straight,sin(a)),z+t*d/2) for s,t in [(1,1),(-1,1),(-1,-1),(1,-1)]])
    T=[]
    for i,v in enumerate(vs):
        u=vs[i-1]
        for j in range(4):T.extend([[u[j-1],v[j-1],v[j]],[u[j-1],v[j],u[j]]])
    b.tri(T,None,None,l,c,emit=e)
def lancet(x,y,z,r,h,w,d,c=stone,l=L,m=5,cut=1):
    for s in pm:
        last=None
        for j in range(m+1):
            f=j/m
            if f>cut:break
            q=(x+s*r*(1-f*f),y+h*(1.38*f-.38*f*f),z)
            if j:beam(last,q,d,w,c,l)
            last=q
def pin(x,y,z,w,h,c=stone,l=L):
    sculpt([(x,y,z,w),(x,y+h,z,.14)],c,l,4 if far else 8,phase=pi/4)
def spire(x,y,z,r,h):
    slab(x,y,z,r*1.6,h*.33,r*1.6,ash,S)
    pin(x,y+h*.32,z,r*1.22,h*.68,green,M)
    if far:return
    # crockets, lucarnes and clustered shafts
    for d in range(0,360,90):
        with yaw(d,(x,y,z)):
            slab(0,0,r*.804,r*.7,h*.27,r*.14,dark,K)
            lancet(0,h*.22,r*.9,r*.37,h*.09,r*.13,r*.2,pale,m=3)
            slab(r*.76,-h*.03,r*.76,r*.38,h*.4,r*.38,pale,L)
            pin(r*.76,h*.36,r*.76,r*.34,h*.21,ash)
            beam((0,h*.32,r*1.14),(0,h*.98,0),r*.09,r*.1,ore,M)
    for f in [.07,.31,.34]:slab(x,y+h*f,z,2*r,h*.017,2*r,pale,L)
    rod((x,y+h*.91,z),(x,y+h,z),.38,gold,G,.08)
def chips(x,z,w,d,m=24,s=2,c=dust,y=0,solid=False):
    for j in range(m):
        a=rng.uniform(-w,w)+x;u=rng.uniform(-d,d)+z;r=rng.uniform(.18,1)**2*s
        with at((a,y,u),(rng.uniform(-30,30),rng.uniform(-90,90),rng.uniform(-35,35))):
            box((0,.16*r,0),(1.5*r,r,1.22*r),vary(c,.53,1.18),R,solid and r>1.1,t=rng.uniform(.54,1))

def gate():
    for s in pm:
        with at((106*s,0,0),k=(s,1,1)):
            slab(0,-32,-9,48,317,31,stone,S,True)
            for j in pm:slab(15*j,-32,11,18,317,19,ash,S,True)
            for i,(x,y,z,w,d) in enumerate([(-21,316,19,11,16),(21,351 if s<0 else 303,18,14,23),(30,243,0,10,22)]):
                slab(x,-32,z,w,y*.89+32,d,dust,S,True)
                pin(x,y*.89,z,w*.74,y*.11,pale)
            slab(0,265,0,61,36,55,stone,S)
            if not far:gatepier(s)
        with yaw(-s*(deg(math.asin(7/82)) if s==1 else 0),(82*s,0,0)):
            with at(k=(-s,1,1)):
                slab(40.98,-26,0,81.96,290,3.6,green,M,True)
                if not far:leaf(s)
    slab(0,264,0,213,29,41,ash,S,True)
    # Pediment snapped apart around the eye
    for s in pm:
        poly([(s*110,292),(s*39,292),(s*34,339)],0,26,stone,S)
        beam((s*114,293,0),(0,365,0),32,9,pale,L)
    loop(0,325,0,34,34,8,21,bronze,M,12 if far else 40)
    pin(0,352,0,11,28,pale)
    if not far:gatework()

def link(p,ang,scale=1,c=iron):
    with at(p,ang,scale):loop(0,0,0,10,10,5,5,c,M,8 if far else 16,7.5)
def oath():
    for s in pm:
        with at((s*127,0,0),k=(-s,1,1)):
            sculpt([(0,-38,0,56,52),(-4,90,-5,41,37),(9,167,0,47,39)],stone,R,7 if far else 32,flute=0 if far else .084)
            with at((9,219 if s<0 else 167,0),(0,0,14 if s<0 else -17)):
                sculpt([(-3,-79,0,46,35),(1,-19,-9,62,43),(0,35,-16,58,34),(0,53,-13,46,28)],stone,R,7 if far else 14,.73)
                for j in range(4):
                    x=-46+j*29;u=[-15,-2,3,0][j];y=[-8,-16,-22,-10][j]
                    q=[(x,16,-23,15),(x,51+u,-9,16),(x+1,56+u,24,16),(x+1,40+u,44,15),(x-2,y+12,46,14),(x-4,y,32,12)]
                    pipe(q[::2]+q[-1:] if far else q,pale,R,5 if far else 12,.64)
                    if not far:finger(x,y,u,j)
                thumb=[(33,-47,8,34),(54,-20,29,30),(51,5,57,22),(28,21,67,18),(4,22,65,14)]
                pipe(thumb,stone,R,6 if far else 14,.75)
                for j in range(-3,4):
                    link((j*30,21,8),(0,0,90) if j%2==0 else (90,0,90),1,bronze)
                for k in pm:
                    for j in range(1,5 if k==-1 else 3):
                        roll=-(14 if s<0 else -17)
                        x0=k*112+(j-1)*30*sin(rad(roll))
                        y0=3-(j-1)*30*cos(rad(roll))
                        if far:
                            if j==1:beam((k*91,19,8),(x0,y0,8),9,10,iron,M)
                            beam((x0-16*sin(rad(roll)),y0+16*cos(rad(roll)),8),(x0+16*sin(rad(roll)),y0-16*cos(rad(roll)),8),9,10,iron,M)
                        else:
                            with at((x0,y0,8),(0,0,roll if j>1 else k*40)):
                                link((0,0,0),(0,90 if j%2==0 else 0,0))
                if not far:grip()
            if not far:wrist(s)
    for j in range(12):
        x,z,a=[(-224,73,21),(-194,94,108),(-161,101,77),(-106,101,19),(-97,129,78),(-60,126,108),(-28,112,95),(8,103,82),(47,109,64),(80,117,93),(112,104,136),(145,90,103)][j]
        if not far:
            with at((x,2 if j%2==0 or j==5 else 6,z),(90 if j%2==0 or j==5 else 44,a,0)):
                link((0,0,0),(0,0,0))
                for u in pm:
                    col((10*u,0,0),(5,19,5))
                    col((0,17*u,0),(12,5,5))
                    for t in pm:
                        with at((u*7,14*t,0),(0,0,-u*t*44)):col((0,0,0),(5,10,5))
    if not far:oathwork()

def belfry(x,y,z,h,w):
    for s in pm:
        for t in pm:slab(x+s*w*.42,y,z+t*w*.42,w*.24,h*.7,w*.24,pale,S)
    slab(x,y-5,z,w*1.29,10,w*1.22,stone,L)
    slab(x,y+h*.65,z,w*1.17,h*.06,w*1.17,ash,L)
    pin(x,y+h*.7,z,w*.76,h*.30,green,M)
    if not far:bellwork(x,y,z,h,w)
def trunk():
    for i in range(13):
        a=58+i*244/12
        h=[155,225,196,244,249,218,258,246,206,224,194,153,172][i]
        with yaw(a):
            sculpt([(0,-38,116,43,70),(-8,87,106,31,45),(6,h*.84,92,28,43),(10,h,92,17,30)],soot,K,6 if far else 20,.77,0 if far else .22,rift=7)
            if not far:bark(h)
            if i%2==0:pipe([(0,91,108,37),(7,12,170,32),(33,-9,239,8)],soot,K,5 if far else 12)
    for j,q in enumerate([
        [(-82,112,0,51),(-142,184,6,49),(-211,211,23,34),(-258,280,21,21)],
        [(-6,170,-94,66),(15,241,-98,49),(-12,300,-105,33)],
        [(78,81,-18,65),(141,137,-17,48),(213,155,7,42),(260,201,25,18)]]):
        pipe(q,soot,K,7 if far else 18,.75)
        a,y,z,w=q[-1];belfry(a,y,z,[63,60,82][j],w*1.36)
        s=1 if j==2 else -1
        x,y,z,w=q[-2]
        pipe([(x,y,z,w*.72),(x+s*57,y+21,z-16,w*.46),(x+s*92,y+68,z-12,6)],dark,K,6 if far else 11)
        if not far:branch(q)
    for s in pm:spire(s*58,110,72,16,108 if s==-1 else 71)
    if not far:cathedral()
    else:
        for s in pm:slab(49*s,-30,67,50,146,39,ash)
        lancet(0,65,71,33,79,18,26,ash,m=3)

def stair():
    # Ten equal bays, the eleventh sheared through the springing.
    for j in range(10):
        x=-340+68*j;y=40*j
        if j:
            if far:slab(x,-32,0,16,y+27,48,stone,S)
            else:viaduct(x,y,j)
        if j>=1:
            with at((x+34,y-52,0)):
                lancet(0,0,0,29,39,11,40,ash,m=3 if far else 8)
        beam((x,y-8,0),(x+68,y+32,0),48,14,dust,S,True)
        for s in pm:
            if far:slab(x+43,y+25,21*s,11,32,11,pale,L)
            else:king(x+43,y+25.3,21*s,s,j)
    if far:slab(279,-30,0,12,385,49,ash);beam((272,339,0),(345,378,0),37,27,dust)
    else:stairwork()

def choir():
    with at((0,-17,0),(-10,0,-13)):
        for s in pm:
            x=s*83
            slab(x,-75,104,41,209,54,stone,S,True)
            if s==-1:spire(x,125,104,24,147)
            else:slab(x,131,104,28,24,36,dust,S)
        slab(0,-80,107,136,142,34,ash,S,True)
        for s in pm:slab(s*54,60,107,22,99,34,stone,S)
        loop(0,107,109,46,46,10,22,pale,L,12 if far else 48)
        for s in pm:beam((s*73,139,108),(0,185,108),35,11,stone,S)
        for i in range(7):
            z=64-i*42
            for s in pm:
                h=113+7*sin(i)
                slab(s*61,-70,z,12,h+70,16,stone,S,True)
                with at((0,h,z),k=(s,1,1)):
                    last=(61,0,0)
                    for j in range(1,5 if far else 9):
                        f=j/(4 if far else 8)
                        if f>[.95,.71,.51,.77,.56,.73,1][i]+.14*s*sin(i+1):break
                        q=(61*(1-f*f),77*(1.48*f-.48*f*f),0)
                        beam(last,q,10,8,pale,L);last=q
                beam((s*62,99,z),(s*112,33,z),12,9,ash,S)
                slab(s*111,-68,z,16,110,18,ash,S,True)
                if not far:rib(s,i,z,h)
        if not far:westwork()
    if not far:choirwork()

def warden():
    if far:
        for s in pm:
            beam((87*s,312,-19),(122*s,37,-67),52,13,red,F)
        slab(163,80,84,16,42,16,dust)
    for s in pm:
        with at((s*52,0,-7 if s<0 else -26),(0,s*15,0)):
            sculpt([(0,-32,0,27,31),(0,34,0,19,23),(0,90,1,28,28),(0,118,6,25,28),(0,185,1,33,37)],steel,M,7 if far else 20,flute=0 if far else .085)
            sculpt([(0,-27,21,33,56),(0,11,21,32,54),(0,31,2,24,28)],iron,M,6 if far else 14,.72)
            if not far:greaves()
    sculpt([(0,155,-13,82,49),(0,210,-7,58,42),(0,269,5,93,55),(0,307,12,88,44),(0,312,15,48,32)],steel,M,9 if far else 26,.8,0 if far else .047)
    with at((0,312,18),(18,0,0)):
        with at(r=(90,0,0)):loop(0,0,9,47,35,6,24,bronze,M,10 if far else 36)
    for s in pm:
        with at(k=(s,1,1)):
            pipe([(89,289,4,31),(121,222,29,26),(67,228,90,24),(17,223,99,23)],steel,M,7 if far else 14)
            sculpt([(102,263,5,47,57),(102,296,6,46,52),(95,320,7,31,40),(87,332,6,11,11)],slate,M,7 if far else 18,.82)
            if not far:pauldron(s)
    with at((-21,0,96),(3,-9,0)):
        for s in pm:
            with at(k=(s,1,1)):
                poly([(0,-28),(66,84),(75,192),(0,222)],0,13,green,M)
                if not far:shield()
        if not far:boss()
    with at((163,43,86),(0,0,-90)):
        if far:sculpt([(0,-55,0,48,55),(0,19,0,46,57),(0,48,0,18,26)],steel,M,8)
        else:helm()
    if not far:wardenwork()

def tether(q,p):
    a=A(q);v=A(p)-a;D=np.linalg.norm(v)
    with at((a+A(p))/2,(deg(atan2(math.hypot(v[0],v[2]),v[1])),deg(atan2(v[0],v[2])),0)):
        if far:slab(0,-D/2,0,8,D,8,iron,M)
        else:
            n=round(D/25)
            for i in range(n):
                with yaw(i*90+27,(0,D*((i+.5)/n-.5),0)):
                    loop(0,0,0,8,8,4.3,4.3,bronze if i%4==0 else iron,M,10, D/n/2-6)
def obelisk():
    with at((-50,6,0),(3,0,-15)):
        sculpt([(0,0,0,.8),(0,63,0,65),(0,335,0,49),(0,408,0,.5)],dark,K,4,phase=pi/4)
        if not far:cuts()
    for i in range(7):
        a=i*360/7+21;h=[142,82,113,68,97,75,115][i];p=pt(a,219,h-9)
        v=rot(3,0,-15)@pt(a,42,[261,142,307,190,274,155,313][i])+[-50,6,0]
        tether(p,v)
        with at(pt(a,219)):
            if far:slab(0,-34,0,47,h+34,49,dust,S)
            else:anchor(i,h)
            if not far:box(v-A(pt(a,219)),(18,18,17),ore,M)
        if not far:crater(i,a)
    if not far:obeliskwork()
def breach():
    for j,x in enumerate([-295,-139,236]):
        h=[141,154,129][j]
        if far:slab(x,-30,0,73,h+30,71,stone,S)
        else:tower(x,h,j)
    for i in range(35):
        x=-340+20*i
        y=[84,84,84,47,56,37,18,-2,-8,-4,13,23,56,73,79,85][i-11] if 11<=i<=26 else 85
        if y>0:
            if far:slab(x,-32,0,20,y+32,32,dust,S)
            else:curtain(x,y,i)
    if not far:siege()

def trail(p):
    walk.append((b.M@np.r_[p,1])[:3])
def route(x,z,N,c=ash,l=L,rail=bronze,bal=7,start=True):
    # Two six-metre flights per storey. Landings are full-width stones.
    with at((x,0,z)):
        for j in range(2*N+1):
            s=1 if j%2==0 else -1
            h=j*6;extra=bal if j==2*N else 0
            slab(0,h-.77,s*(7.8+extra/2),10,.77,4.8+extra,c,l,True)
            if h:
                for u in pm:
                    slab(u*4.82,h-1.4,s*7.8,.68,.68,5.2,rail,M)
                    curb=0 if site=='breach' and u>0 else extra
                    slab(u*4.85,h-.04,s*(7.8+curb/2),.28,.47,4.8+curb,c,l,True)
                if j<2*N and j%3:
                    slab(0,h,s*10,9.8,.43,.38,c,l,True)
                    beam((-4.7,h+1,s*10),(4.7,h+1,s*10),.12,.13,rail,M)
                    for u in (-4.7,0,4.7):slab(u,h,s*10,.17,1.13,.17,rail,M)
            for t in (-1,0,1):trail((t*s*2.3,h,s*7.8))
            if j and j%4==0:
                # Votive niches on the turn.
                for u in pm:
                    slab(u*4.39,h,9.26,.65,1.18,.7,c,L,True,.8)
                    slab(u*4.39,h+1.18,9.26,.78,.15,.8,rail,M)
                    for k in range(2):
                        rod((u*4.39-.16+.15*k,h+1.33,9.26),(u*4.39-.16+.15*k,h+1.5+.07*k,9.26),.061,bone,L,n=5)
            if extra:
                for k in range(int(extra)+4):
                    slab(0,h-.028,5.95+k,9.46,.047,.96,vary(c),l)
                for u in pm:
                    beam((u*4.6,h-7,9),(u*4.6,h-.64,10+bal),.65,.73,rail,M)
                for u in [-4.6,-2.3,2.3,4.6]:
                    slab(u,h,9.9+bal,.64,1.29,.61,pale,L,True,.78)
                    slab(u,h+1.24,9.9+bal,.72,.18,.8,rail,M)
                for u in pm:beam((u*4.65,h+1,9.9+bal),(u*2.3,h+1,9.9+bal),.14,.14,rail,M)
                b.mark('vantage',(3.82,h,7.8+bal));trail((3.82,h,7.8+bal))
            if j==2*N:break
            with yaw(0 if s==1 else 180,(-s*2.3,h,s*5.4)):
                for k in range(24):
                    slab(0,.25*k-.25,-.45*(k+.5),4.37,.5,.45,vary(c),l,True)
                    for u in (-1.54,0,1.54):trail((u,.25*(k+1),-.45*(k+.5)))
                for u in pm:
                    beam((u*2.05,-.37,.11),(u*2.05,5.7,-10.82),.31,.48,rail,M)
                    beam((u*2.05,1,0),(u*2.05,7,-10.8),.1,.12,rail,M,True)
                    for k in (0,6,12,18,24):slab(u*2.05,k*.25,-.45*k,.13,1.1,.13,rail,M)
        for u in pm:
            for v in pm:
                slab(5*u,-27,9.4*v,1.02,N*12+27,1.2,dust,S,True)
                for j in range(N):slab(5*u,11.75+12*j,9.4*v,1.36,.5,1.56,rail,M)
        if start:entrance(N*12,c,rail)
def entrance(h,c,rail):
    b.mark('approach',(0,0,70.2))
    # Threshold motifs repeat the material and outline of the parent ruin.
    if site in ('warden','breach','obelisk'):
        box((0,5,10.52),(10,1.23,2.73),iron if site!='breach' else dust,M if site!='breach' else S)
        for u in range(-4,5):rod((u,5,11.86),(u,5,12.14),.176,ore,M,.13)
        for s in pm:
            beam((s*2.26,4.5,11.5),(s*3.5,3,11.5),.61,.5,rail,M)
            if site=='warden':
                for j in range(4):slab(3.9*s,j,12,.7,.9,.38,steel,M)
            elif site=='obelisk':
                for j in range(6):poly([(s*3.32,.3+.6*j),(s*4.54,.6+.6*j),(s*3.46,.8+.6*j)],11.48,.7,ore,M)
            else:
                for j in range(2):
                    with at((s*4.7,0,11.78+j*1.4),(0,0,-s*(16+j*6))):
                        slab(0,-.5,0,.31,3.3,.3,rust,W)
                        pin(0,2.8,0,.28,.67,iron,M)
    elif site=='oath':
        for s in pm:
            for j in range(6):
                link((s*4.2,1+j*1.35,12),(0,90*(j%2),0),.048)
    elif site=='choir':
        for s in pm:
            for j in range(3):
                rod((s*(3.3+j*.46),0,11.78),(s*(3.3+j*.46),4.1,11.78),.21,pale,L)
                pin(s*(3.3+j*.46),4.1,11.78,.38,1.35+.4*j,ash)
        loop(0,6.16,11.69,.92,.92,.21,.29,bronze,M,14)
    elif site=='trunk':
        for s in pm:
            for j in range(4):
                pipe([(3.69*s,6,11,.55),(s*(3.57+.37*j),3,12,.47),(s*(3.46+.5*j),.23,14,.39),(s*(4+j),-.2,17,.1)],soot,K,6)
    elif site=='gate':
        loop(0,6,11.56,.91,.91,.23,.27,ore,M,14)
        for j in range(9):
            with at((0,6,11.56),(0,0,j*40)):slab(0,.88,0,.15,.61,.25,bronze,M)
    for s in pm:
        slab(s*4,-2,10.4,1.45,6,1.4,c,L,True)
        slab(s*4,3.7,10.4,1.93,.48,1.8,rail,M)
        slab(s*4,0,10.7,1.93,.83,1.4,slate,L,True)
        for j in range(6):
            slab(s*3.06,j*.62,10.87,.37,.595,.52,vary(pale),L)
        slab(s*3.9,-.22,18,1.25,.26,14,dust,L)
        chips(s*5.8,15,2.2,4,19,1.13,c)
    if site not in ("warden","breach","obelisk"):lancet(0,4,10.4,4,4.2,1.1,1.63,c)
    if site not in ("warden","breach","obelisk"):lancet(0,3.7,11,3.13,3.65,.31,.66,rail,M)
    for j in range(7):slab(0,-.22,11.2+j*1.24,6,.24,1.19,vary(c),L)
def shrine(x,z,angle=0,c=pale,y=0,light=False):
    with yaw(angle,(x,y,z)):
        slab(0,-.18,0,3,.41,1.9,slate,L,True)
        slab(0,.2,0,2.6,.62,1.5,c,L,True,.89)
        slab(0,.82,0,2.78,.17,1.67,c,L,True)
        for i in range(6):
            a=rng.uniform(-.88,.88);u=rng.uniform(-.52,.52)
            rod((a,.99,u),(a,1.03,u),.14,ore,M,.18)
            rod((a,1.03,u),(a,rng.uniform(1.1,1.44),u),.086,bone,L)
        rod((0,.98,0),(0,1.33,0),.22,bronze,M,.46,12)
        if light:
            rod((0,1.32,0),(0,1.82,0),.38,lit,'paint',.09,8,1.3)
            b.mark('warm',(0,1.94,0))
        else:
            loop(0,1.65,0,.41,.41,.09,.12,gold,G,12)
            b.mark('secret',(0,.01,1.68))
        chips(0,0,2,1,18,.33)
def graves(x,z,n,a=0):
    with yaw(a,(x,0,z)):
        for j in range(n):
            with at(((j%4)*2.2,0,(j//4)*3.8),(0,rng.uniform(-22,22),rng.uniform(-12,12))):
                h=rng.uniform(.64,1.67)
                slab(0,-.4,0,.86,h+.4,.4,vary(ash),S,True)
                poly([(-.43,h),(.43,h),(.18,h+.24),(-.24,h+.24)],0,.41,pale)
                slab(0,h*.39,.22,.1,h*.5,.13,ore,M)
                slab(0,-.31,1.09,1.26,.4,2.13,dust,R)
def view(x,z,target,foot=None,close=None,look=None):
    ax,ay,az=b.anchor['approach'];vx,vy,vz=b.anchor['vantage']
    cameras.update(near=((x,1.7,z+80),close or (x,52,z)),foot=(foot or (ax-3,1.7,az-51),(x,4.85,z)),look=((vx,vy+1.7,vz),look or target))
def audit():
    from mathutils.bvhtree import BVHTree
    a=A(b.anchor['approach'])
    # Grade in the host game supplies the floor outside each entrance.
    entry=[a+[0,0,-k] for k in range(60)]
    if site=='warden':entry.extend(a+[0,0,-k] for k in range(60,107))
    entry.append(A(b.anchor['secret']))
    for key,P in [('col',b.col),('shell',[q['p'] for q in b.k['s']])]:
        V=np.concatenate(P).reshape(-1,3);tree=BVHTree.FromPolygons(V.tolist(),np.arange(len(V)).reshape(-1,3).tolist(),all_triangles=True)
        errors=[]
        for p in walk:
            floor=tree.ray_cast(p+[0,.095,0],(0,-1,0),.19)
            head=tree.ray_cast(p+[0,.12,0],(0,1,0),1.84)
            if floor[0] is None or head[0] is not None:errors.append((p.round(2).tolist(),'gap' if floor[0] is None else head[2]//12))
        obstacles=[p.tolist() for p in entry if tree.ray_cast(p+[0,.32,0],(0,1,0),1.62)[0] is not None]
        print('ENTRY',key,len(obstacles),obstacles[:1],obstacles[-1:])
        print('WALK',key,len(walk),len(errors),errors[:2],errors[-1:],flush=True)
        if not draft:assert not errors,(site,key,errors[:2])
    assert all(len(q)==12 for q in b.col)

def gatepier(s):
    for x in pm:
        for z in pm:
            for j in range(28):
                if rng.random()<.074:continue
                slab(x*15,j*9.4,21*z-(3 if z<0 else 0),rng.uniform(15,18),9.31,rng.uniform(3,6),vary(stone),S)
            slab(x*21,-26,z*22,6,294,8,pale,L)
            for h in (0,28,128,238,261,292):
                slab(17*x,h,21*z,20,4,11,ash,L)
            for k in (0,1):
                rod((x*(9+5*k),2,z*25),(x*(9+5*k),257,z*25),2.17,ash,L,n=8)
        for j in range(19):
            if j in (3,16,17):continue
            slab(x*28,j*13,0,4,12.87,27,vary(dust),S)
    # Deep front corbels and a smashed drip mould over each pier.
    for h in (265,295):
        slab(0,h,28,62,3,7,pale,L)
    for j in range(-3,4):
        if (j==2 or j==3) and s>0:continue
        x=j*8
        slab(x,269,28,6.8,24,5,dust,L)
        poly([(x-3.4,292),(x+3.4,292),(x+1.6,281),(x,276),(x-1.6,281)],31,3,ash,L)
        rod((x,285,31),(x,285,34),1.8,bronze,M,1,6)
    for u in pm:
        # The sloping foot is plated in broken lifts.
        for j in range(5):
            x=u*(14.8+.15*j)
            if not (u==1 and j==2):
                slab(x,10+j*6,35.5,15-j*.78,5.86,1.9,vary(dust),R)
        for j in range(3):
            x=u*(14+1.42*j)
            beam((x,10+j*8,36.5),(x+u*(3 if j%2==0 else -2),18+j*8,36.5),.82,.63,soot,K)
    slab(0,144 if s<0 else -27,15,14,117 if s<0 else 288,13,slate,S)
    if s>0:
        for j in range(3):
            slab(0,5+j*76,22,6,67,2,soot,K)
            lancet(0,70+j*76,23,4,10,2,4,ash,m=3)
    for x in pm:
        poly([(x*5,0),(x*26,0),(x*22,42),(x*9,57)],29,13,dust,S)
        slab(17*x,-26,28,22,36,20,ash,S,True)
    for j in range(3):
        pin(10*j-13,296,12,5,[23,42,27][j] if s<0 else [16,9,26][j])
def leaf(s):
    for u in pm:
        with at(k=(1,1,u)):
            for j in range(12):
                for k in range(4):
                    slab(10.3+k*20.41,22*j,1.85,20.26,21.81,.61,vary(green,.68,1.23),M)
            for x in [5,73,80]:
                slab(x,0,2.6,2,263,1.27,bronze,M)
            for h in (8,67,78,239,259):
                slab(40,h,2.77,80,3,1.6,bronze,M)
                slab(40,h+2,3.24,80,.47,1.8,ore,M)
            for h in [18,56,94,149,211,247]:
                poly([(0,h-4),(29,h-2),(38,h),(29,h+2),(0,h+4)],3.6,1.8,bronze,M)
                for x in ([4,14,26] if u>0 else [14]):rod((x,h,4),(x,h,5.3),1.13,ore,M,.85,8)
            for j in range(5):
                x=17+j*12;y=13
                with at((x,y,3),(0,0,0),(.89,rng.uniform(.85,1.06),1)):
                    poly([(-6,0),(3,0),(4,26),(0,34),(-3,32)],.54,2,patina,M)
                    poly([(-6,1),(-2,26),(-1,2)],1.6,1.21,bronze,M)
                    poly([(-3,30),(-4,37),(0,42),(4,41),(6,34),(4,30)],.86,3,bronze,M)
                    poly([(0,32),(5,32),(5,39),(1,39)],2.31,.45,dust,M)
                    beam((-1,28,2),(7,22,2),2.3,3.5,ore,M)
                    beam((7,22,2),(11,29,2),2.2,2.4,ore,M)
                    if j<4:slab(9,2,2,.85,45,.86,gold,M)
            # Half of a solar seal, torn down the hinge line.
            for r,w,c in [(52,3,ore),(45,7,bronze),(35,1.2,gold),(22,4,patina)][:4 if u>0 else 2]:
                for i in range(12):
                    a=-pi/2+i*pi/12
                    def q(t):return (81-r*cos(t),160+r*sin(t),4.28)
                    beam(q(a),q(a+pi/12),2,w,c,M)
            for j in range(13):
                with at((81,160,4),(0,0,-84+14*j)):
                    poly([(-54,-2),(-54,2),(-rng.uniform(60,72),0)],0,2,ore,M)
            for j in range(0,13,1 if u==1 else 4):
                for x in [7,76]:
                    rod((x,10+19*j,3),(x,10+19*j,4),1.12,ore,M,.76,6)
    rod((63,101,3),(63,101,11),6,bronze,M,3,12)
    loop(63,90,10,7,11,2.6,3,ore,M,16)
def gatework():
    for s in pm:
        for j in range(-10,11):
            slab(j*10.1,266,s*21,9.92,24,rng.uniform(3,7),vary(stone),S)
        for y in (264,288,293):slab(0,y,s*22,220,2.7,10,pale,L)
    for i in range(12):
        with at((0,325,0),(0,0,30*i)):
            slab(0,10,0,1.1,23,6,ore,M)
    loop(0,325,0,11,11,3,8,ore,M)
    loop(0,325,2,8.6,8.6,.82,1,lit,'paint',24,e=.94)
    route(-106,17.8,11,pale,bal=29)
    for s in pm:
        chips(s*139,32,18,17,48,7,stone,solid=True)
        graves(47*s,32,11,24*s)
    shrine(128,-33,180)
    for s in pm:
        for j in range(5):
            slab(-106+s*4.24,j*.53,29.72,.96,.51,.39,vary(ash),L)
            with at((-106+s*4.24,j*.53+.29,30),(0,0,45)):
                box((0,0,0),(.27,.27,.16),ore,M)
    view(-106,28,(2,157,12),close=(-49,76,0))

def finger(x,y,u,j):
    # weathered nail plates and two transverse creases
    with at((x-2,y+13,59),(-32,0,0)):
        poly([(-8,4),(-7,-4),(-3,-8),(6,-7),(8,4),(6,8),(-6,8)],0,2.8,ash,R)
    for h in (39+u,35+u):
        beam((x-10,h,56),(x+10,h+.75,56),2,1,dust,R)
    pipe([(x,38+u,-20,4),(x,53+u,0,4),(x,54+u,27,2)],ash,R,6)
def grip():
    with at((10,24,79),(0,0,-8)):
        poly([(-8,1),(-6,-8),(5,-9),(10,-6),(10,8),(-4,9)],0,4,pale,R)
    for j in range(5):
        x=-42+21*j
        pipe([(x*.62,-64,-28,6),(x,-12,-48,6),(x,33,-41,7),(x,53,-22,4)],ash,R,8)
    for j in range(62):
        with yaw(rng.uniform(-180,180)):
            y=rng.uniform(-58,17)
            b.rock((0,y,42),(rng.uniform(2,7),rng.uniform(3,10),4),R,vary(stone),sub=1)
def wrist(s):
    col((0,57,0),(70,173,63))
    for i in range(19):
        with yaw(i*360/19):
            y=rng.uniform(108,149)
            pipe([(0,-28,46,11),(-2,33,44,6),(3,76,37,5),(4,y,39,2)],vary(ash),R,7)
            for j in range(4):
                h=rng.uniform(1,62)
                b.rock((0,h,44-h*.115),(rng.uniform(2,8),rng.uniform(1,8),5),R,vary(stone),sub=1)
            if i%3==0:
                pipe([(0,0,49,2),(4,18,48,1.7),(-2,30,44,1.2),(-2,42,42,.18)],slate,K,5)
    for y,r,h,c in [(62,46,3,bronze),(65,48,5,ore),(70,46,19,green),(89,47,5,bronze),(94,49,2,ore)]:
        sculpt([(0,y,-2,r,r-3),(0,y+h,-2,r,r-3)],c,M,24)
    for j in range(20):
        with yaw(j*18):
            with at((0,79,43),(0,0,45)):box((0,0,0),(9,9,4),bronze,M)
            rod((0,79,43),(0,79,49),2.6,gold,M,1.4)
    for j in range(18):
        with yaw(63+j*13):
            h=rng.uniform(11,48)
            with at((0,-29,51),(rng.uniform(-20,20),0,rng.uniform(-16,16))):
                slab(0,0,0,14,h+29,16,vary(dust),R,True,.58)
def oathwork():
    # Wayside chapel inside the sixth overturned oval.
    with yaw(18,(-60,0,126)):
        spire(3,10,-4,2.2,14)
        for s in pm:
            for j in range(4):
                h=11 if j>=2 or s==1 else 4+j*2
                slab(s*4,-3,6-j*4,1.21,h+3,1.51,pale,S,True)
                if h==11:
                    beam((s*4,11,6-j*4),(0,15,6-j*4),.93,.83,dust,S)
            slab(4*s,-3,0,1,5,14,stone,S,True)
            slab(4*s,10,-2,1,1.1,9,stone,S)
            slab(s*2.8,-3,-6,2.6,11,1,dust,S,True)
        loop(0,9,-6,2,2,.74,1,pale,L)
        shrine(0,-4,light=True)
        chips(-3,6,3,3,37,1.75)
    for j in range(12):
        chips(j*35-206+(16 if j==2 else 0),rng.uniform(79,129),11,9,16,2,dust)
    for j in range(14):
        with yaw(j*26,(-127,0,0)):
            if j in [0,1,13]:continue
            chips(0,67,11,12,15,4.4,ash,solid=True)
    route(-127,62,9,ash,L,green)
    for x in pm:
        slab(-127+x*7,-30,54,4,150,9,ash,S,True,.77)
        for y in range(0,110,12):
            beam((-127+7*x,y,55),(-127+7*x,y+6,31),1.7,1.7,bronze,M)
    graves(-102,76,14,18);shrine(128,-64,180)
    view(-127,72,(90,140,57),close=(-126,96,0))

def bark(h):
    col((0,54,106),(48,170,69))
    for j in range(7):
        x=rng.uniform(-32,32);r=rng.uniform(5,13);z=rng.uniform(130,148)
        u=h*rng.uniform(.8,1.17)
        pipe([(x*2,-34,z+26,1.55*r),(x-8,54,z+5,r),(x+6,h*.69,z-13,r*.85),(x+11,u-13,z-27,r*.55),(x+8,u,z-28,.63)],vary(slate,.38,.9),K,8,.7)
    for j in range(3):
        x=rng.uniform(-22,22);r=rng.uniform(8,19)
        pipe([(x,77,139,r),(x-8,22,168,r*.83),(x+14,6,208,r*.7),(x+25,-6,rng.uniform(217,266),3)],vary(soot),K,7)
    for j in range(4):
        a=rng.uniform(-19,19)
        pipe([(a,-26,83,7),(a-9,74,76,7),(a+12,h*.79,71,4)],vary(soot),K,7)
    chips(0,180,30,45,16,9,slate)
def branch(q):
    for j in range(11):
        a=tau*j/11;c=cos(a);s=sin(a)
        rows=[(x+w*c*.91,y+w*s*.76,z+w*s*.85,w*rng.uniform(.13,.32)) for x,y,z,w in q]
        x,y,z,w=rows[-1];rows.append((x+13*c,y+rng.uniform(3,29),z+11*s,1))
        pipe(rows,vary(slate,.33,.71),K,7)
def bellwork(x,y,z,h,w):
    for i in range(4):
        with yaw(i*90,(x,y,z)):
            lancet(0,h*.37,.42*w,.42*w,h*.29,3,6,pale,m=4)
            pin(.42*w,h*.68,.42*w,3.6,h*.24)
            for u in pm:slab(u*w*.34,-7,w*.53,1.52,h*.5+9,1.82,dust,L)
            slab(0,h*.59,.46*w,1.3,h*.08,1.22,iron,M)
            beam((0,-13,w*.23),(0,1,w*.53),2.3,2.3,stone)
def cathedral():
    for s in pm:
        for j in range(6):
            z=65-22*j
            x=s*31
            for u in pm:rod((x+u*3,-30,z),(x+u*3,78,z),3.1,stone,L)
            slab(x,-28,z,9,108,9,dust,S,True)
            slab(x,71,z,13,4,13,pale,L)
            if j<5:
                with yaw(90,(x,53,z-11)):lancet(0,0,0,11,19,3,7,stone,m=3)
        slab(s*60,-30,70,18,147,28,ash,S,True)
        for j in range(16):
            slab(s*61,j*7,84,14,6.83,3,vary(stone),S)
        slab(s*54,-30,87,6,139,9,pale,L,True)
        pin(54*s,109,87,6,31)
        for y in (7,52,97):slab(62*s,y,79,23,3,22,dust,L)
        for j in range(10):
            slab(s*17,-.42,54-7*j,16,.52,2,ash,L,True)
            slab(s*17,.02,54-7*j,15,.87,.62,bronze,W,True)
            for x in pm:slab(s*17+x*7,.03,54-7*j,.81,1.5,.86,ore,W)
    for j in range(4):lancet(0,70,67+j*3,32-j*2,66-j*3,5,4,[ash,slate,pale,dust][j])
    for j in range(1,6):
        if j==3:continue
        lancet(0,75,65-j*22,31,61 if j==5 else 55,4,8,ash,m=5,cut=.6 if j==2 else 1)
    for u in (-19,-11,11,19):
        slab(u,-28,-46,4,135,9,stone,S,True)
        pin(u,107,-46,4,19,pale)
    loop(0,69,-42,12,12,1.49,3,ore,M,24)
    loop(0,69,-41,10,10,.86,1,lit,'paint',32,e=.86)
    slab(0,0,-42,1,61,1.2,bronze,M)
    for j in range(4):
        slab(0,.23*j,-32,18-j*2,.23,9-j,ash,L,True)
    route(-54,105,11,rail=iron,bal=10)
    for j in range(14):
        slab(-54,j*9,91,14,8.84,6,vary(dust),S,True)
    shrine(16,-57,180)
    chips(22,80,13,17,79,4,ash,solid=True)
    graves(28,100,12);graves(-28,89,17,-16)
    view(-54,115,(44,143,80),close=(0,76,60))

def viaduct(x,y,j):
    col((x,y/2-18.5,0),(16,y+27,48))
    rows=[(x,-32,0,8,24)]
    colors=[slate]
    for k in range(int(y//8)):
        h=k*8
        r=8+.18*sin(5*k+j)
        rows.append((x,h,0,r,24))
        colors.append(hexc(stone)*(.85+.16*sin(k*4+j)))
        if k%5==1 and h+4<y-5:
            rows.extend([(x,h+.8,0,9.3,24),(x,h+3,0,9.3,24)])
            colors.extend([ash,dust])
    rows.append((x,y-5,0,8,24));colors.append(ash)
    sculpt(rows,stone,S,4,.056,phase=pi/4,hues=colors)
    for u in pm:
        for v in pm:
            rod((x+8*u,-22,v*11),(x+8*u,y-44 if j>1 else y-16,v*11),2,ash,L,1.45,5)
        if j in (3,6,9):
            with yaw(90*u,(x+8*u,y-62,0)):
                lancet(0,-7,0,10,16,2.3,2.7,dust,m=3)
    for s in pm:
        slab(x,-29,s*23,11,y+17,8,pale,L,True,.66)
        for k in range(int((y-14)/12)):
            slab(x,12*k,s*25,12,11.84,4,vary(dust),S)
        for u in pm:rod((x+u*6,-24,23*s),(x+u*6,y-9,23*s),1.9,ash,L)
        slab(x,y-53,25*s,18,5,7,pale,L)
    for h in [2,y-54,y-47,y-19]:
        slab(x,h,0,21,3.5,54,dust,L)
    for k in range(4):
        xx=x+13+14*k
        slab(xx,y-14,0,4,11+k*8,34,ash,S)
    for u in pm:
        beam((x,y-6,u*23),(x+68,y+34,u*23),4,6,pale,L)
def king(x,y,z,s,j):
    with yaw(180 if s==1 else 0,(x,y,z)):
        slab(0,-6,0,11,10,11,dust,S,True)
        slab(0,3,0,13,1.6,13,pale,L)
        slab(0,4.6,0,10,1.1,10,ore,M)
        h=29.0 if j==9 else rng.uniform(24,30)
        with at((0,5.6,0),k=(1,h/29,1)):
            sculpt([(0,0,0,6,4.3),(0,15,0,4,3),(0,22,0,6,3.55),(0,24,0,4,3),(0,25,0,2,2)],ash,R,8)
            for a in [-2,-1,0,1,2]:
                rod((a*2.4,0,2.8-abs(a)*.4),(a*1.6,21,1.7),1.37,stone,L,.85,5)
            for u in pm:
                pipe([(5*u,21,0,2),(6*u,14,2,1.67),(u,15,4,1.52)],pale,R,6)
            sculpt([(0,22,0,6,4),(0,25,0,6.8,4.5)],dust,L,8)
            sculpt([(0,24,0,2.73),(0,28,0,2.27)],pale,R,7,rift=1.15)
            poly([(-.83,14),(.83,14),(.55,3),(0,1),(-.6,3)],4.8,.92,slate,M)
            slab(0,12,4.8,7,.76,1,ore,M)
            slab(0,13,4.8,.63,6,.66,bronze,M)
def stairwork():
    # Processional steps for giants flank the human treads.
    for j in range(1600):
        x=-340+.425*(j+.5);y=(j+1)*.25
        slab(x,y-1.63,0,.425,1.63,5.6,vary(ash),L,True)
        for s in (-1,0,1):trail((x,y,s*1.53))
    for j in range(100):
        x=-340+6.8*j;y=j*4
        for s in pm:
            slab(x+3.4,y-4,13.35*s,6.8,5.5,21.1,vary(dust),S,True)
            if j%10 not in (5,6,7):
                slab(x+3.4,y,22*s,5.78,rng.uniform(3.8,6),3,stone,L)
            if j%5==0:
                beam((x,y+1,3.13*s),(x+34,y+21,3.13*s),.18,.18,ore,M,True)
                for u in (0,10,20,30):
                    slab(x+.425*u,y-1+u/4,3.13*s,.34,2.2,.34,bronze,M)
    slab(-307,-35,0,64,32,46,dust,S,True)
    slab(-344,-29,0,8,29,12,stone,L,True)
    for j in range(9):
        slab(-344,-.23,7+j*2,7,.25,1.93,vary(ash),L)
    for s in pm:
        slab(-344+s*3.5,-1,6,1.32,3.4,1.24,slate,L,True)
        slab(-344+s*3.5,2.31,6,1.5,.24,1.38,ore,M)
        pin(-344+s*3.5,2.54,6,.72,2.65,pale)
    for j in range(5):
        h=rng.uniform(274,320)
        q=rng.uniform(310,331)
        top=(q+344)*10/17-8
        poly([(268,h),(279,h-11),(q+4,top-13),(q+4,top),(268,349)],(j-2)*9,8.86,vary(stone),R)
        for k in range(3):
            with at((333,378,(j-2)*9+3*k-3),(0,0,16+k*9)):
                slab(0,-rng.uniform(8,14),0,4.4,19,3.7,vary(dust),R)
    slab(344,394,0,8,6,12,ash,L,True)
    for k in range(4):
        for s in [-1]:slab(342+k*1.66,400,s*5,1.48,rng.uniform(.37,1.4),1.51,stone,L,True)
    # Cross the last intact cornice to look back down the procession.
    for j in range(6):
        slab(344,398,9.5+j*7,8,2,7,vary(ash),L,True)
        slab(347.6,400,9.5+j*7,.42,.68,7,dust,L)
        for k in range(7):trail((344,400,6.5+j*7+k))
    for u in pm:beam((344+3*u,398,47),(313,361,19),1.35,2.3,bronze,M)
    b.mark('vantage',(341.1,400,46.75));trail((341.1,400,46.75))
    for j in range(5):
        with at((400+16*j,5+j*6,-15+j*7),(rng.uniform(-20,20),rng.uniform(-25,25),-31)):
            slab(0,-29,0,19,40,48,vary(ash),S,True)
            for s in pm:slab(0,9,21*s,16,4,6,stone,L)
    chips(445,-3,83,67,91,16,ash,solid=True)
    with at((403,7,38),(17,-22,-57)):
        for j in range(5):slab(0,6*j,0,24,5.84,31,vary(ash),S,True)
        slab(0,30,0,29,4,35,stone,L,True)
        for j in range(3):slab(6*j,34,0,5,rng.uniform(4,12),19,vary(dust),R,True)
    b.mark('approach',(-344,0,66))
    shrine(-276,-36,180);shrine(-350,6,light=True)
    graves(-302,39,14,32);chips(-288,35,30,14,32,4,ash)
    view(-344,6,(188,319,19),close=(-222,51,0),foot=(-347,1.7,10))

def rib(s,i,z,h):
    with at((0,0,z),k=(s,1,1)):
        for x,u in [(55,3),(55,-3),(62,8),(62,-8)]:
            rod((x,-42,u),(x,h,u),2.55,pale,L,n=7)
        for y in [22,67,h-5,h]:
            slab(61,y,0,18,3,22,ash,L)
        for k in range(6):
            slab(111,k*8-8,0,17,7.76,19,vary(stone),S)
        pin(111,41,0,9,rng.uniform(12,42),ash)
        beam((66,89,0),(108,25,0),5,4,dust,S)
        if i<6:
            with yaw(90,(61,46,-21)):
                lancet(0,0,0,21,27,5,11,stone,m=4)
                slab(0,29,0,44,5,13,dust,L)
                for j in pm:
                    slab(10*j,30,0,2,21,6,ash,L)
                    lancet(9*j,49,0,9,12,2.8,6,pale,m=3)
                slab(0,59,0,44,2,10,ash,L)
                if i!=3:slab(0,-83,46,46,52,9,dust,S,True)
def westwork():
    # Twelve intersecting cusped petals, completely open to the sky.
    for i in range(12):
        with at((0,107,122),(0,0,i*30)):
            loop(0,25,0,6.46,15.8,1.62,3.72,pale,L,14)
            loop(0,34,0,4.7,4.7,1.34,4,ash,L,10)
            loop(0,19,0,3.72,6.7,1,3.71,ore,M,8)
            with at(r=(0,0,15)):
                slab(0,11,0,1.62,33,4,pale,L)
                loop(0,38,1,3.8,3.8,1.42,4,stone,L,8)
    for r,w,c in [(10,2,ore),(43,2,ash),(51,3,ash),(55,1.6,dust)]:
        loop(0,107,123,r,r,w,5,c,L,44)
    loop(0,107,124,6,6,1.1,2,lit,'paint',24,e=.96)
    for i in range(8):
        with at((0,107,122),(0,0,45*i)):slab(0,0,0,1,10,3,bronze,M)
    for s in pm:
        for k in range(3):
            slab(s*(61+20*k),-42,131,7,178,10,pale,L,True)
            pin(s*(61+20*k),136,131,6,rng.uniform(11,45))
        for y in [27,55,63,114,135]:
            slab(s*83,y,104,48,3,60,pale,L)
        for h in [52,90]:
            for u in pm:
                slab(s*83+u*8,h,132,10,21,2,soot,K)
                lancet(s*83+u*8,h+17,134,6,12,2.4,3,stone,m=3)
        for j in range(6):
            slab(s*50,10*j,125,21,9.72,5,vary(dust),S)
        for j in range(7):
            slab(s*83,-44+25*j,82,43,24.76,14,vary(ash),S)
        with at((s*26,0,129)):
            for i in range(3):
                slab(0,-40,i,32-i*5,64,4,soot,K)
                lancet(0,19,4+i*2,18-i*3,34-i*3,4,5,ash)
                for u in pm:slab(u*(18-i*3),-45,4+i*2,4,65,6,pale,L)
    for j in range(8):
        with at((rng.uniform(67,100),145,rng.uniform(87,117)),(0,0,rng.uniform(-14,14))):
            slab(0,0,0,9,rng.uniform(9,31),11,dust,S)
def choirwork():
    route(-106,155,8,pale,L,green,12)
    for s in pm:
        for j in range(11):
            slab(-106+s*7,-25+11*j,150,3,10.92,21,vary(stone),S,True)
        pin(-106+s*7,96,150,3,13)
        for j in range(3):beam((-106+s*7,31+29*j,147),(-74+s*8,52+29*j,100),5,7,dust,S)
    for j in range(10):
        chips(0,-197+32*j,51,15,22,7,dust,solid=True)
    for i in range(9):
        with at((rng.uniform(-29,33),1,rng.uniform(-162,52)),(rng.uniform(-12,14),rng.uniform(-50,50),rng.uniform(65,95))):
            slab(0,-14,0,8,rng.uniform(21,42),11,stone,L,True)
    chips(45,141,61,27,113,7,ash,solid=True)
    shrine(89,-229,180);graves(-51,158,27,22)
    view(-106,165,(0,94,121),close=(-24,97,105))

def greaves():
    col((0,27,0),(43,111,45));col((0,0,28),(51,48,82))
    for j in range(5):
        sculpt([(0,4+j*3,58-j*10,32,19),(0,14+j*3,59-j*10,30,20),(0,18+j*3,56-j*10,27,16)],vary(steel),M,12,.68)
    for y,r in [(32,23),(81,29),(97,30),(129,30),(155,32)]:
        sculpt([(0,y,0,r,r+1),(0,y+4,0,r+1,r+2)],bronze,M,16)
    for j in range(17):
        with yaw(58+j*15):
            h=rng.uniform(31,92);u=rng.uniform(-27,29)
            pipe([(0,h,24,1),(-6,h*.58,27,4),(u*.68,14,37,6),(u,4,61,4),(u*1.87,-3,85,1)],vary(dust,.38,.72),W,7)
            pipe([(u*.68,14,37,4),(u+15,4,51,2),(u+28,-2,71,.4)],iron,W,6)
    sculpt([(0,83,28,5,8),(0,106,30,28,13),(0,124,27,17,13),(0,141,22,2,5)],slate,M,10,.76)
def pauldron(s):
    for j in range(4):
        r=52-2.4*j;y=247+13*j
        sculpt([(106,y,7,r,r+5),(104,y+2,7,r+.5,r+6),(103,y+17,7,r-3,r+3)],steel,M,18,.8,hues=[rust,bronze,slate])
    for j in range(11):
        with yaw(-75+j*15,(104,0,7)):
            rod((0,252,45),(0,252,59),1.96,ore,M,1.2)
            h=rng.uniform(4,29)
            # Delaminating steel bites back into the overlapping lames.
            r=53+3*cos(rad(-75+j*15))
            pipe([(0,251,47,3,.9),(0,255,r,2.7,2),(1,261+h*.46,r-1.4,1.6,2.2),(1,261+h,r-8,.41,.8)],rust,M,6)
            if j%2==0:
                pipe([(0,291,42,1.5),(0,301,50,1.75),(0,314,43,1.5),(0,327,21,1.2)],bronze,M,6)
    # Articulated vambraces and gauntlets resting on the rim.
    for j in range(4):
        a=A([120,220,36])+A([-14,1,13])*j
        rod(a,a+[-13,1,12],30-j,steel,M,26-j,13)
        rod(a,a+[-3,.25,3],30.3-j,bronze,M,31-j,13)
    sculpt([(34,203,99,15,18),(40,217,101,25,21),(40,238,98,21,20),(38,249,96,11,13)],steel,M,12,.7)
    for j in range(4):
        x=13+j*11
        pipe([(x,232,93,7),(x,234,113,6.4),(x-1,217,122,6),(x-3,202+j*2,119,5),(x-5,195+j*2,111,4)],slate,M,8,.66)
        rod((x,216,122),(x,213,121),6.4,bronze,M,n=9)
    for j in range(5):
        x=66+j*11;h=rng.uniform(4,97)
        pipe([(x,297,-13,12,6),(x+8,189,-56,11,6),(x+22,123,-64,10,5),(x+33,h+27,-82,8,4),(x+19,h,-95,1)],vary(red),F,7,.58)
    pin(115,303,0,9,37 if s<0 else 25,ore,M)
def shield():
    col((30,142,0),(61,119,12))
    beam((0,-14,0),(58,85,0),12,13,green,M,True)
    for u,v in [((0,-17,7),(62,85,7)),((62,85,7),(71,190,7)),((71,190,7),(0,218,7))]:
        beam(u,v,7,7,ore,M)
        a=A(u);q=A(v)
        for j in range(8):
            p=a+(q-a)*(j+.5)/8
            rod(p,p+[0,0,6],1.55,bronze,M,1.16)
    for j in range(8):
        x=5+j*7.36
        slab(x,1.67*x-13,7.1,7.11,219-2.08*x,.95,vary(green,.61,1.15),M)
    for j in range(6):
        h=115+j*10
        poly([(10,h-6),(18,h-7),(54-j*2,h+23),(31,h+7)],9,3,ore if j%3 else gold,M)
    for j in range(23):
        x=rng.uniform(11,55);h=rng.uniform(96,185)
        poly([(x,h),(x+2.1,h),(x-1,h-rng.uniform(9,42))],7.9,.5,vary(rust,.58,1),M)
    for j in range(5):
        h=rng.uniform(57,168)
        beam((8,h,7.83),(42,h+23,7.83),1.26,1.26,soot,K)
def boss():
    poly([(-5,196),(5,196),(4,52),(0,18),(-4,52)],10,5,ore,M)
    loop(0,132,13,22,22,5,5,bronze,M,28)
    rod((0,132,11),(0,132,20),17,iron,M,12,16)
    loop(0,132,20,10,10,1,1,gold,G,24)
    rod((0,132,19),(0,132,35),8,ore,M,.55,8)
def helm():
    # Local +X points down. Split the faceplate either side of the eye slit.
    for s in pm:
        with at(k=(1,s,1)):
            sculpt([(0,7,0,49,57),(0,29,0,45,52),(0,43,0,30,40),(0,52 if s==1 else 46,0,13,21)],steel,M,16,.73)
            for y in [8,12,32]:
                r=50 if y<30 else 42
                sculpt([(0,y,0,r,r+8),(0,y+2,0,r,r+8)],ore if y==8 else iron,M,16,.73)
            col((0,24,-6),(64,30,85))
            col((0,14,42),(79,14,16))
    for i in range(-5,6):
        x=i*6
        slab(x,-42,53-.013*x*x,2.5,28,4,iron,M)
    sculpt([(0,-52,0,54,61),(0,-48,0,54,61),(0,-44,0,49,56)],bronze,M,16,.73)
    box((0,0,-47),(71,19,12),iron,M,True)
    for j in pm:
        rod((j*42,0,-24),(j*53,0,-24),14,bronze,M,12,14)
        rod((j*52,0,-24),(j*55,0,-24),8,ore,M,6,10)
    for s in pm:
        for j in range(15):
            a=pi*(j-7)/22;x=49*sin(a);z=59*cos(a)
            rod((x,s*13,z-2),(x*1.04,s*13,z+2),1.48,ore,M,1,7)
        for i in range(7):
            with at((0,s*19,0),(i*16-48,0,0)):
                poly([(-4,0),(4,0),(2,9),(-3,14)],52,8,bronze,M)
    for j in range(10):
        with at((0,42,0),(j*17+44,0,0)):
            poly([(-3,-5),(4,-5),(1,17),(-2,20)],23,3,iron,M)
def wardenwork():
    for i in range(5):
        y=154+i*12;r=90-i*5
        sculpt([(0,y,-10,r,56-i*2),(0,y+3,-10,r+.4,57-i*2),(0,y+16,-9,r-7,52-i*2)],steel,M,18,.75,hues=[iron,ore,slate])
    for j in range(13):
        with yaw(-66+j*11,(0,0,6)):
            h=rng.uniform(12,49)
            poly([(-5,307),(3,307),(0,307-h)],46,11,rust,M)
    for s in pm:
        for j in range(4):
            beam((0,228+j*13,61),(s*76,269+j*10,41),3,5,bronze,M)
    with at((0,319,20),(18,0,0)):
        for i in range(24):
            with yaw(i*15,(0,0,0)):
                slab(0,-11,36,2,rng.uniform(16,21),3,iron,M)
        rod((0,6,0),(0,7,0),34,'141319',K,n=24)
        with at(r=(90,0,0)):loop(0,0,8,49,37,2.6,4,ore,M,32)
        rod((0,-4,0),(0,2,0),38,dark,K,n=22)
    route(163,87,10,dust,W,iron,24,False)
    with at((163,0,134)):
        entrance(120,dust,bronze)
        for s in pm:
            slab(s*5,0,-13,1,1,27,bronze,M,True)
            slab(s*4,0,8,1.3,9,3,steel,M)
        shrine(-6,14,light=True)
    for i in range(3):
        for s in pm:
            beam((163+s*5,83+i*15,77.6),(163+s*34,62+i*5,80),1.42,1.64,iron,M)
    for s in pm:
        with at((0,0,-9),k=(s,1,1)):
            for j in range(5):
                pipe([(14+j*14,298,-17,3),(18+j*13,276,-29,4),(11+j*11,221,-35,2)],iron,M,6)
            for j in range(9):
                x=10+7*j
                poly([(x,286),(x+6,289),(x+5,294),(x,290)],51-(j/2)**2,4,bronze,M)
            for j in range(12):
                x=19+j*4
                pipe([(x,185,-1,4),(x+3,150,7,3),(x+5,121,19,1)],red,F,6)
    for j in range(6):
        for s in pm:
            with yaw(15*s,(s*52,0,-7 if s<0 else -26)):
                with yaw(87+j*38):
                    beam((0,37,22),(0,77,28),2.8,2.7,bronze,M)
                    rod((0,81,28),(0,81,32),2,ore,M,1)
    graves(127,159,9,10)
    shrine(-62,-91,180)
    chips(-18,109,31,12,88,4,dust,solid=True)
    view(163,144,(4,228,105),close=(103,89,93))

def cuts():
    for i in range(4):
        with yaw(90*i):
            for j in range(9):
                y=63+j*30.22;r=(65-16*j/9)/sqrt(2)
                with at((0,y,r),(-2.38,0,0)):
                    for s in pm:
                        slab((r-8)*s,.21,0,12,29.83,2.29,vary(soot,.47,.9),K)
                        slab((r-15)*s,.34,.71,1,29.83,1.72,bronze,M)
                        for k in range(2):
                            x=(4+10*k)*s
                            if rng.random()<.1:continue
                            with at((x,14,.46),k=(s,1,1)):
                                for m in range(rng.randint(1,3)):
                                    h=6-m*5
                                    poly([(-4,h+2),(4,h),(-4,h-2)],0,1.07,soot,K)
                                    poly([(-3.4,h+1.42),(3.2,h),(-3.4,h-1.42)],.53,.12,'ef8846',M,e=.048)
                                poly([(1,-9),(3,3),(0,3)],.56,.27,'efa166',M,e=.036)
            for j in range(5):
                h=100+j*47;x=rng.uniform(-24,24)
                for k in range(3):
                    xx=x+rng.uniform(-11,11)
                    def point(a,y):return (a,y,(65-(y-63)*16/272)/sqrt(2)+1.24)
                    beam(point(x,h),point(xx,h+12),1.13,1.14,soot,K);h+=12;x=xx
    for y in [62,65,187,329,335]:
        r=65-(y-63)*16/272
        sculpt([(0,y,0,r+2.2),(0,y+2,0,r+2)],iron,M,4,phase=pi/4)
    for i in range(4):
        with yaw(90*i):
            beam((0,62,46),(0,.5,.6),1.53,1.2,bronze,M)
            beam((0,335,34.6),(0,407,.3),1,1,bronze,M)
    for j in range(6):col((0,81+j*44,0),(63,43.99,63))
def anchor(i,h):
    if i:slab(0,-29,0,41,h+15,41,slate,S,True)
    else:
        slab(0,-29,-7,41,h+15,27,slate,S,True)
        for s in pm:slab(14*s,-29,13,15,h+15,14,dust,S,True)
    for j in range(4):
        with yaw(j*90):
            slab(-19,-31,20,9,h+21,11,dust,R,True,.69)
            for k in range(int(h/12)):
                if i==j==0:continue
                if rng.random()<.12:continue
                slab(0,k*11,20,34,10.84,3,vary(ash),S)
            if not (i==j==0):
                slab(0,h*.38,22,8,h*.37,2,soot,K)
                lancet(0,h*.73,23,5,8,2,2,stone,m=3)
            for x in (-16,0,16):
                if i==j==0 and not x:continue
                slab(x,h-21,19,13,rng.uniform(8,26),9,vary(dust),S,True,.82)
    for y in [h-22,h-18]:
        if i:slab(0,y,0,48,2,48,bronze,M)
    slab(0,h-16,-8 if i==0 else 0,38,12,27 if not i else 38,iron,M,True)
    chips(0,-25,30,12,23,5,dust,solid=True)
def crater(i,a):
    for j in range(4):
        with yaw(a+j*360/28):
            r=rng.uniform(118,154);h=rng.uniform(15,42)
            with at((0,0,r),(-32,0,0)):
                slab(0,-32,0,41,h+33,40,vary(soot),K,True,.51)
            for u in range(1):
                with at((rng.uniform(-11,11),0,r-36-u*17),(14,0,0)):
                    slab(0,-27,0,27,29+(2-u)*3,36,vary(slate),R,True)
            chips(0,r+29,14,14,5,9,slate)
def obeliskwork():
    x,_,z=pt(21,219)
    route(x,z+17,12,dust,S,bronze,12)
    for j in pm:
        beam((x+6*j,139,z+18),(x+14*j,112,z+4),2,2,iron,M)
    shrine(x+29,z-12,90)
    graves(x-24,z+39,11,-40)
    view(x,z+27,(-6,239,0),close=(x-13,100,z))

def tower(x,h,j):
    with at((x,0,0)):
        if j!=1:slab(0,-32,0,64,h+18,64,stone,S,True)
        else:
            slab(0,-32,-8,64,h+18,48,stone,S,True)
            for s in pm:slab(s*20,-32,24,24,h+18,16,stone,S,True)
            slab(0,93,19,24,h-106,29,ash,S,True)
        for k in range(4):
            with yaw(90*k):
                slab(-30,-31,30,15,h+27,16,ash,S,True,.85)
                for a in range(12):
                    if j==1 and k==0 and a<9:continue
                    slab(0,a*10,33,51,9.91,4,vary(stone),S)
                for a in range(3):
                    y=31+a*39
                    for u in pm:
                        slab(17*u,y,35,3,14,2,soot,K)
                        slab(17*u,y+10,35,6,1,2.7,soot,K)
                    if j!=1 or k:slab(0,y-4,33,66,2,8,ash,L)
                for u in range(-3,4):
                    slab(u*10,h-24,34,5,13,10,dust,L)
                    if rng.random()>.18:slab(u*10,h-6,35,6,6,8,vary(pale),S)
                slab(0,h-24,32,70,3,9,bronze,M)
        slab(0,h-14,0,76,9,76,ash,S,True)
        for u in pm:
            for v in pm:
                if j==1 or rng.random()>.41:slab(u*33,h-6,v*33,11,12,11,stone,L)
        if j==0:
            pin(0,h-7,0,32,25,green,M)
        if j!=2:
            for u in pm:
                for a in range(4):
                    y=rng.uniform(38,72)
                    poly([(u*22+a*3,y),(u*22+2.94+a*3,y+4),(u*22+2.94+a*3,111),(u*22+a*3,111)],41,1,red,F)
                beam((u*22,111,41),(u*22+12,111,41),2,2,bronze,M)
def curtain(x,y,i):
    if i in [1,2,3,9,10,11,28,29,30]:return
    if i in (0,4,8,12,27,31):
        slab(x+(11 if i in (0,8,27) else -11),-30,0,6,y+30,27,dust,S,True)
    intact=(i<14 or i>=26)
    slab(x,-30,0,20,y+29,29,slate,S,True)
    for j in range(ceil(y/9)):
        h=min(9,y-j*9)
        for s in pm:
            if not intact and rng.random()<.16:continue
            slab(x,j*9,s*15,19.92,h-.1,rng.uniform(2,4),vary(stone),S)
    slab(x,y-3,0,20,3,37,ash,L,True)
    for s in pm:
        if i%2==0:
            slab(x,-30,s*18,9,y+26,11,dust,L,True,.72)
            for f in [.27,.74,.9]:slab(x,y*f,s*19,11,2,9,ash,L)
        if i==13 and s==1:continue
        if intact:slab(x,y,s*17,20,1.3,3.1,dust,L,True)
        for u in [-7,0,7]:
            if rng.random()<(.06 if intact else .33):continue
            slab(x+u,y,s*17,4.14,5,3.2,stone,L)
    if not intact:
        for j in range(5):
            with at((x+j*4-8,y,0),(rng.uniform(-16,16),0,rng.uniform(-24,24))):
                slab(0,-4,0,4.33,rng.uniform(4,15),29,vary(dust),R)
def siege():
    # The near tower opens into a return gallery on its front.
    route(-139,26,7,stone,S,iron,12)
    slab(-107,82,42.1,61,2,7,ash,L,True)
    slab(-81,82,29,9,2,21,ash,L,True)
    for j in range(7):
        x=-131+7.45*j
        beam((x,68,31 if j<4 else 14),(x,83,43),1.85,1.85,dust,S)
        slab(x,84,45,.4,1.17,.4,iron,M)
        if j<6:beam((x,85,45),(x+7.45,85,45),.12,.12,iron,M)
    for u in (-1.51,0,1.51):
        for j in range(57):trail((-137+j,84,42+u))
        for j in range(36):trail((-81+u,84,42-j))
        for j in range(10):trail((-81+j,84,6+u))
    b.anchor['vantage']=[-70.88,84,6];trail((-70.88,84,6))
    for j in range(6):
        z=-11+4.1*j
        with at((-77.3,84,z),(0,j*12,0)):
            slab(0,-.39,0,5.2,.42,2.26,vary(ash),L)
    for s in pm:
        for x in [-337,-255,-215,-178,196,284,323]:
            for j in range(4):
                h=12+j*19
                beam((x,h,s*16),(x+7,h+3,s*16),1.64,1.18,slate,K)
    for j in range(11):
        x=rng.uniform(-72,121);z=rng.uniform(-125,-28)
        with at((x,0,z),(rng.uniform(-24,24),rng.uniform(-64,64),rng.uniform(-27,27))):
            slab(0,-12,0,23,23,21,vary(stone),S,True)
            for s in pm:slab(s*6,11,0,6,6,7,dust,L)
    chips(22,-76,136,65,161,12,stone,solid=True)
    chips(40,7,70,17,69,6,dust,solid=True)
    for j in range(10):
        x=-69+j*24;z=rng.uniform(56,132)
        with yaw(rng.uniform(-39,39),(x,0,z)):
            for s in pm:
                h=rng.uniform(1.4,3.76)
                beam((s*4,-1,-4),(s*4,h,-3.5),.29,.34,dust,W,True)
                beam((s*4,h,-3.5),(s*4,.52,4),.26,.34,dust,W)
                for k in range(3):
                    beam((s*4,-.1,k*3-4),(s*4,.3,k*3-2),1.2,.28,iron,W)
                beam((0,2,0),(s*4,0,1),.24,.32,iron,W)
            for k in range(6):
                if rng.random()<.3:continue
                u=k*1.3-3.4
                beam((u,3,-3.6),(u,.3,rng.uniform(-2,4)),1.27,.13,vary(dust),F)
            chips(0,0,5,4,13,1,dust)
    for x,z,a in [(-76,88,32),(96,62,-24),(153,120,-10)]:
        with yaw(a,(x,0,z)):
            for s in pm:
                with yaw(90,(s*4,0,0)):
                    for u in pm:
                        loop(u*6,2,0,2.56,2.56,.54,1,iron,W,12)
                        for d in range(0,180,45):
                            with at((u*6,2,0),(0,0,d)):slab(0,-2.6,0,.26,5.2,.44,dust,W)
                slab(4*s,2,0,.9,1.03,18,dust,W,True)
                for u in pm:beam((4*s,3,7*u),(3*s,14,0),.88,1,dust,W)
            beam((-5,14,0),(5,14,0),.84,.84,iron,M)
            beam((0,2,-10),(0,19,5),1.6,1.5,dust,W)
            slab(0,14,5,5,5,4,dust,S)
    shrine(-144,-43,180);shrine(-123,52,light=True)
    view(-139,36,(35,37,-53),close=(-100,63,0))

def distant(i):
    # Include the outlying fragments which determine the long-distance contour.
    if i==0:
        for s in pm:
            slab(s*126,-29,21,28,67,22,dust)
            for j in range(4):slab(s*(85+14*j),295,11,7,[26,38,25,16][j],12,stone)
            for j in range(3):slab(s*(92+13*j),0,26,4,276,5,pale)
        loop(0,160,6,50,50,7,5,ore,M,16)
        for j in range(4):
            with at((0,325,0),(0,0,45*j)):box((0,0,0),(2,63,4),bronze,M)
        for y in (66,240,267,290):slab(0,y,5 if y<260 else 21,168 if y<260 else 231,5,8,bronze if y<260 else pale)
    elif i==1:
        for s in pm:
            slab(s*127,64,-2,92,32,87,bronze,M)
            for k in range(5):
                link((s*(20+34*k),4,109),(68,76,0))
        slab(-60,1,125,10,13,13,stone)
    elif i==2:
        for j in range(20):
            with yaw(56+13*j):
                y=146+85*sin(pi*j/19)+24*sin(4*j)
                pin(0,y-39,96,28,75,soot,K)
        slab(-54,0,93,19,135,24,dust)
        for x in pm:slab(x*86,0,74,31,153,55,soot,K)
    elif i==3:
        for j in range(9):
            x=378+j*14
            with at((x,2,0),(8*j,17*j,23*j)):slab(0,-13,0,23,30+j%3*9,34,ash)
        for j in range(1,10):
            for s in pm:slab(-340+68*j,0,23*s,13,40*j-6,10,pale)
    elif i==4:
        slab(-106,-26,150,18,122,22,ash)
        with at((0,-17,0),(-10,0,-13)):
            loop(0,107,121,18,18,4,4,ore,M,12)
            for j in range(6):
                with at((0,107,121),(0,0,30*j)):slab(0,-43,0,3,86,4,ash,L)
            for j in range(7):
                for s in pm:pin(111*s,40,64-j*42,11,28,pale)
            for s in pm:slab(s*61,75,-60,12,8,266,stone)
    elif i==5:
        for s in pm:
            slab(35*s,200,100,42,42,43,steel,M)
            pin(115*s,303,0,10,37,ore,M)
        loop(-21,133,110,23,23,8,15,bronze,M,10)
    elif i==6:
        for j in range(25):
            with yaw(j*14.4):
                slab(0,-26,132,40,45+13*sin(5*j),53,soot,K,t=.7)
        for j in range(7):
            x,h,z=pt(j*360/7+21,219,[142,82,113,68,97,75,115][j])
            for s in pm:slab(x+20*s,0,z-16,12,h+5*s,12,ash)
    else:
        for j,x in enumerate([-295,-139,236]):
            h=[141,154,129][j]
            slab(x,h-18,0,78,12,77,ash)
            for u in range(-3,4):slab(x+10*u,h-7,34,6,9,7,stone)
        pin(-295,132,0,32,27,green,M)
        for j in range(8):
            with at((26+15*j-60,4,-73+22*sin(j)),(0,22*j,j*41)):slab(0,-9,0,27,22,22,stone)
        for j in range(35):
            if 12<j<26:continue
            slab(-340+20*j,82,16,12,7,5,ash)

sites=[gate,oath,trunk,stair,choir,warden,obelisk,breach]
heights=[380,300,360,420,280,340,400,160]
az=[-19,15,-21,-29,43,22,-25,20]
widths=[600,678,800,980,705,640,813,1020]
def count(mesh):return sum(len(q['p']) for v in mesh.values() for q in v)
def silhouette(i,mesh):
    V=np.concatenate([d['p'] for d in mesh['s']])
    for j,ang in enumerate([0,az[i]]):
        pix=4;size=200*pix
        im=Image.new('L',(size,48*pix),255);dr=ImageDraw.Draw(im)
        for f in (V@rot(0,ang,0))[:,:,:2]*[40*pix/heights[i],-40*pix/heights[i]]+[size/2,44*pix]:
            dr.polygon([tuple(p) for p in f],0)
        dr.rectangle([0,44*pix,size,48*pix],255)
        sheet.paste(im.resize((200,48),Image.Resampling.LANCZOS),(j*200,i*48))
def draw(i,shots):
    old=sys.argv;sys.argv=['preview.py','--']
    m=runpy.run_path(os.path.join(H,'preview.py'));sys.argv=old
    scene=bpy.context.scene;scene.cycles.samples=3 if draft else 5;scene.cycles.max_bounces=2
    scene.render.threads_mode='AUTO';scene.view_settings.look='AgX - Medium High Contrast'
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models',name+'.glb'))
    objs=[]
    for o in bpy.data.objects:
        if o.type!='MESH':continue
        part=o.name.split('.')[0]
        if part=='col':o.hide_render=True;continue
        m['opt'].update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
        for slot in o.material_slots:slot.material=m['material']('surface')
        objs.append((o,part))
    bpy.ops.mesh.primitive_plane_add(size=20000,location=(0,0,-.04))
    g=bpy.context.object;mat=bpy.data.materials.new('dust');mat.use_nodes=True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.126,.112,.093,1);g.data.materials.append(mat)
    world=bpy.data.worlds.new('sky');scene.world=world;world.use_nodes=True
    sun=bpy.data.lights.new('sun','SUN');sun.angle=.048
    ob=bpy.data.objects.new('sun',sun);scene.collection.objects.link(ob);ob.rotation_euler=(rad(55),0,rad(-49))
    cam=bpy.data.cameras.new('camera');cam.clip_start=.09;cam.clip_end=20000
    co=bpy.data.objects.new('camera',cam);scene.collection.objects.link(co);scene.camera=co
    def v(p):return mathutils.Vector((p[0],-p[2],p[1]))
    h=heights[i]
    for view in shots:
        night=view=='night';low=view=='far'
        for o,part in objs:o.hide_render=low!=(part=='far')
        world.node_tree.nodes['Background'].inputs[0].default_value=(.032,.048,.096,1) if night else (.42,.55,.72,1)
        sun.energy=.37 if night else 4.3;sun.color=(.5,.68,1) if night else (1,.87,.69)
        size=360 if draft else (880 if view=='hero' else 448)
        ratio=.73 if i not in (3,7) else .62
        a=dict(side=90,front=0,back=154,night=-az[i]).get(view,az[i])
        p=pt(a,700,h*(.74 if view=='back' else .42));t=(0,h*.46,0);w=widths[i]
        cam.lens=36*700/w*(.56 if i==3 and view=='side' else 1)
        if view in ('near','foot','look'):
            p,t=cameras[view];cam.lens={'near':17,'foot':19,'look':19}[view];ratio=.7
        if low:
            size=240;p=pt(a,6000,2);cam.lens=36*6000/(h*6);ratio=.37
        co.location=v(p);co.rotation_euler=(v(t)-v(p)).to_track_quat('-Z','Y').to_euler()
        scene.render.resolution_x=size;scene.render.resolution_y=int(size*ratio)
        file=os.path.join(out,name+'_'+view+'.png');scene.render.filepath=file
        bpy.ops.render.render(write_still=True)
        if low:
            im=Image.open(file).convert('RGB');Image.blend(im,Image.new('RGB',im.size,(178,189,202)),.59).save(file)
def weather(mesh):
    # Baked mineral wash. World-space continuity across adjoining pieces,
    # cool damp at grade, sun-bleached high edges and oxide in metal hollows.
    from kit import L as layers
    for d in mesh['s']:
        if d['u2'][0,0,1]>0:continue
        x,y,z=d['p'].transpose(2,0,1)
        a=np.sin(.105*x+.076*z+.009*y)+np.sin(.21*x-.13*z+.011*y)
        damp=np.clip(1-(y+np.sin(x*.09)*5+np.cos(.25*z)*4)/28,0,1)
        metal=int(d['u2'][0,0,0]) in (layers[M],layers[G])
        f=.83+.095*a+.055*np.cos(y*.21+x*.03)-.27*damp
        d['c'][...,:3]*=f[...,None]
        if metal:
            oxide=np.clip(.47*a+.23*damp-.28,0,.68)
            d['c'][...,:3]*=1+oxide[...,None]*A([.24,-.14,-.3])
        else:
            d['c'][...,:3]*=1+damp[...,None]*A([-.16,.01,.06])
def bleach(mesh): # a few hundred winters: the brown goes out of the stone, its upper faces grow over, and water runs down from the joints
    from kit import L as layers
    for d in mesh['s']:
        m=int(d['u2'][0,0,0]);wood_=m==layers[W];metal=m in(layers[M],layers[G])
        if d['u2'][0,0,1]>0 or m==layers[F]: continue
        x,y,z=d['p'].transpose(2,0,1);c=d['c'][...,:3];n=d['n'][...,1]
        g=c.mean(-1,keepdims=True)
        if metal or wood_ or m==layers[K]: d['c'][...,:3]=(c*.75+g*.25)*(1.35 if not m==layers[K] else 1.2);continue
        c=(c*.55+g*A([.47,.45,.41]))*.98+A([.085,.078,.066]);s=np.clip((n-.45)/.4,0,1)*np.clip(.55+.5*np.sin(x*.31+z*.23)+.4*np.sin(x*.9-z*.71+y*.3),0,1)*np.clip(1.25-y/42,.25,1)*(.35 if m==layers[L] else 1)
        run=np.clip(np.sin(x*1.7+z*1.3)*.5+np.sin(x*.43-z*.57)*.6-.35,0,1)*(1-np.clip(n,0,1))*.34
        c=c*(1-run[...,None])*(1-.72*s[...,None])+A([.115,.150,.045])*s[...,None]*.72;d['c'][...,:3]=c
def exported():
    # Verify directly against the indexed faces after edge wear and quantization.
    import struct,json
    with open(os.path.join(GAME,'models',name+'.glb'),'rb') as f:raw=f.read()
    length=struct.unpack_from('<I',raw,12)[0]
    glb=json.loads(raw[20:20+length])
    def data(i,dtype):
        a=glb['accessors'][i];view=glb['bufferViews'][a['bufferView']]
        return np.frombuffer(raw,dtype=dtype,offset=28+length+view['byteOffset'],count=view['byteLength']//4)
    found={}
    for node in glb['nodes']:
        part=node['name']
        if part.startswith('at_'):
            assert np.allclose(b.anchor[part[3:]],node['translation'])
            continue
        p=glb['meshes'][node['mesh']]['primitives'][0]
        face=data(p['indices'],'<u4').reshape(-1,3)
        V=data(p['attributes']['POSITION'],'<f4').reshape(-1,3)
        assert np.isfinite(V).all()
        found[part]=V[face]
    assert len(found['col'])%12==0 and len(found['far'])<=2500 and len(found['mesh'])<=60000
    b.col=list(found['col'].reshape(-1,12,3,3))
    b.k={'s':[dict(p=found['mesh'])]}
    print('EXPORTED',name,len(found['mesh']),len(found['far']),len(b.col),flush=True)
def build():
    global b,rng,far,site,name,sheet,walk,cameras
    sheet=Image.new('L',(400,384),255)
    shots=next((v.split('=')[1].split(',') for v in args if v.startswith('--shots=')),[])
    for i,fn in enumerate(sites):
        site=fn.__name__;name='gw_'+site
        if any(not x.startswith('--') for x in args) and site not in args:continue
        b=B(489+i);walk=[];cameras={};far=True;rng=random.Random(i+98)
        with b.far():fn();distant(i)
        block='--block' in args
        if block:b.k=b.farv.copy()
        else:
            far=False;rng=random.Random(i+3);fn()
            if '--verify' in args:exported()
            audit()
        silhouette(i,b.farv if block else b.k)
        if '--study' not in args and '--verify' not in args:
            b.crisp()
            if not block:weather(b.k)
            weather(b.farv)
            if not block:bleach(b.k)
            bleach(b.farv)
            V=np.concatenate([d['p'] for d in b.k['s']]).reshape(-1,3)
            print('STATS',site,count(b.k),count(b.farv),len(b.col),'bounds',V.min(0).round(1),V.max(0).round(1),'marks',b.anchor,flush=True)
            if not draft and '--check' not in args:
                assert count(b.k)<=60000 and count(b.farv)<=2500, site
            if '--check' not in args:b.save(name,0 if draft else heights[i]*.103,12)
        if shots:draw(i,shots)
    if not any(not x.startswith('--') for x in args):sheet.save(os.path.join(out,'outline.png'))
build()

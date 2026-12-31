"""The Lectern, Evening Terraces and Quiet Order. Run in Blender background.
Optional after -- : --draft, --render, --onlypics, --allviews, --sheets, site names
--distant rebuilds the far model only, reusing an existing GLB for near data.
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
def shade(p,r,h,c,edge,l='rooftile',n=12):
    with at(p):
        form([(0,r),(.07*h,r*1.045),(.28*h,r*.71),(.58*h,r*.4),(h,.11)],c,l,n)
        if far:return
        for y,w in [(0,r),(.27*h,r*.73),(.84*h,r*.18)]:
            form([(y,w*1.03),(y+.22,w*1.06)],edge,M,n)
        form([(h-1,.36),(h,.44),(h+.48,.22),(h+2,.03)],au,G,8)
def floor(x,y,z,w,d,c=cl,base=-30,l=L):
    slab(x,base,z,w,y-base-.34,d,rock if site=='order' else cl,R if site=='order' else S,True)
    slab(x,y-.34,z,w,.34,d,c,l,True)
    if not far:
        for s in pm:
            slab(x,y-.62,z+s*d/2,w,.3,.45,dk,S)
            slab(x+s*w/2,y-.62,z,.45,.3,d,dk,S)
def slope(x,y,z,w,h,d,a=0,ramp=False):
    snow=site=='order';c=rock if snow else (sil if site=='evening' else iv)
    with yaw(a,(x,y,z)):
        ang=deg(atan2(h,d));ll=hypot(h,d)
        with at((0,h/2,-d/2),(ang,0,0)):
            col((0,-.21,0),(w,.42,ll+.02))
            if far or ramp:box((0,-.21,0),(w,.42,ll),c,L)
            for s in pm:
                box((s*w/2,0,0),(.52,.85,ll+.15),cl if not snow else dk,S,True)
                if not far:box((s*w/2,.45,0),(.58,.13,ll+.06),sn if snow else br,N if snow else M)
        with yaw(-90,(0,0,-d/2)):
            b.extr([(-d/2,-.5),(-d/2,h-.12),(d/2,-.12),(d/2,-.5)],w,S,rock if snow else cl)
        if far:return
        n=ceil(h/.28)
        if not ramp:
            for i in range(n):
                yy=h*(i+1)/n;zz=-d*(i+.5)/n
                slab(0,yy-.5,zz,w,.49,d/n,vary(c),L)
                slab(0,yy-.095,zz+.04,w,.095,d/n+.02,vary(sn if snow else c,.88,1.05),N if snow else L)
        for s in pm:
            for i in range(ceil(d/4)+1):
                f=i/ceil(d/4);xx=s*w/2
                slab(xx,h*f-.27,-d*f,.67,1.43,.67,dk if snow else cl,S,True)
                slab(xx,h*f+1.12,-d*f,.77,.19,.77,sn if snow else br,N if snow else M)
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
def rail(length,c=cl,rope=False,step=3.6):
    if far:return
    n=ceil(length/step)
    col((0,.57,0),(length,1.14,.32))
    for i in range(n+1):
        x=length*(i/n-.5)
        slab(x,0,0,.41,1.32,.41,c,L)
        slab(x,1.26,0,.5,.16,.5,sn if site=='order' else br,N if site=='order' else M)
        if rope and i:sag((x-length/n,1.13,0),(x,1.13,0),.28,.069)
    if rope:return
    for y in (.27,1.04):box((0,y,0),(length,.15,.19),br if c!=red else red,M)
    for i in range(n*3):
        slab(length*((i+.5)/(3*n)-.5),.26,0,.13,.8,.14,c,L)
def fence(x,y,z,d,a=0,c=cl,rope=False):
    with yaw(a,(x,y,z)):rail(d,c,rope)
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
def room(x,y,z,a,w,d,h,c,woodc):
    with yaw(a,(x,y,z)):
        if far:
            slab(0,0,0,w,h,d,c,P);return
        for s in pm:
            slab(s*(w/2-.32),0,0,.64,h,d,c,P,True)
            slab(s*(w/4+1),0,d/2-.32,w/2-2,h,.64,c,P,True)
            slab(s*2.19,0,d/2,.4,4.6,1.14,woodc,W)
            lamp(s*2.8,3,d/2+.51)
            for u in (-1,0,1):
                with yaw(-90*s,(s*(w/2-.66),.92,u*d*.28)):
                    window(0,0,0,1.72,3.77)
                with yaw(90*s,(s*w/2,.99,u*d*.28)):
                    window(0,0,0,2.3,h-1.55)
        slab(0,0,-d/2+.32,w-.2,h,.64,c,P,True)
        slab(0,4.48,d/2-.32,4,h-4.48,.64,c,P,True)
        slab(0,4.31,d/2,5.4,.34,1.28,woodc,W)
        slab(0,0,d/2,4,.074,1.44,br,M)
        for f in (-.36,0,.36):
            slab(0,h-.47,f*d,w+.74,.49,.44,woodc,W)
            if not f:lamp(0,min(4.4,h-1.77),0,1.3,True);rod((0,h,0),(0,min(4.4,h-1.77)+.47,0),.059)
        for s in pm:
            for f in (-1,1):
                slab(s*w/2,0,f*(d/2-.28),.76,h,.8,woodc,W)
        slab(0,.009,0,w*.38,.023,d*.7,vio if site=='college' else wine,F)
        for s in pm:slab(s*w*.175,.032,0,.065,.01,d*.69,au,F)


def dais():
    n=12 if far else 40
    form([(0,4.5),(.3,4.5),(.301,3.88),(.6,3.88)],sil,V,n)
    roundcol(0,0,0,4.48,.3,10);roundcol(0,.3,0,3.86,.3,10)
    mark('entry',(0,.6,0))
    for i in range(3):
        with yaw(i*120):
            beam((0,.46,3.4),(0,6,1.14),.75,.71,iv,V)
            if far:continue
            col((0,1.75,3.12),(.87,2.5,1.03))
            form([(.56,.74,.75,0,3.36),(1.27,.63,.63,0,3.3),(1.49,.54,.54,0,3.25)],vio,M,8)
            beam((0,1.46,3.01),(0,5.8,.68),.27,.23,br,M)
            beam((0,1.46,3.74),(0,6,1.88),.25,.27,vio,M)
            beam((0,1.46,3.86),(0,6,2),.089,.08,purple,'paint',e=1)
            form([(5.37,.47,.47,0,1.28),(6,.62,.5,0,1.1),(6.8,.045,.06,0,.55)],cu,M,6)
            rod((0,5.75,.73),(0,6.18,.37),.18,purple,G,.07,8,1.15)
    if far:return
    for r in (1.1,2.69,3.76):
        rim((0,.602,0),r,.23,.022,vio,M,40)
        rim((0,.618,0),r,.074,.022,'d5abff',M,40,.88)
    with b.detail():
        for i in range(36):
            with yaw(i*10):
                slab(0,.602,2.37,.058,.022,.48 if i%3==0 else .22,sil,M,e=.55)
                if not i%3:rim((0,.617,1.81),.32,.058,.03,purple,M,8,.9)
def pane(x,y,z,w,h,c=lit):
    face([(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y+h,z),(x-w/2,y+h,z)],c,'paint',.80)
def tower(x,y,z,r,h,hat,band=False,main=False):
    with at((x,y,z)):
        n=12 if main else 8
        form([(0,r*1.1),(.14*h,r),(.88*h,.94*r),(h,1.05*r)],iv if not band else 'aa9b98',S,n,pi/n)
        roundcol(0,0,0,r,h)
        shade((0,h,0),r*1.32,hat,vio if not band else jade,cu,T,n)
        if far:
            for i in range(n):
                with yaw(i*360/n):
                    for u in (.17,.52):
                        pane(0,h*u,r*(1.015-u*.06)*cos(pi/n),r*3/n,h*.25,'ff7651' if band else lit)
            return
        for j in (0,.12,.45,.86,.98):
            form([(h*j,r*1.05),(h*j+.51,r*1.12),(h*j+.87,r*1.12)],cu if j>.4 else cl,M if j>.4 else L,n,pi/n)
        for i in range(n):
            with yaw(i*360/n):
                for u,v in ((.15,.26),(.51,.31)):
                    window(0,h*u,r*(.98-u*.06)*cos(pi/n)+.15,r*3/n,h*v,lit if not band else 'ff7651',cu)
                with yaw(180/n):
                    slab(0,0,r*.96,.16*r,h,.19*r,cl,S,t=.65)
                    shade((0,h,r),r*.14,hat*.33,jade,br,T,6)
        if band:
            for j in (.2,.3,.57,.68,.76,.93):
                with at((0,h*j,0),(7*sin(j*30),0,8*cos(j*21))):
                    form([(-.66,r*1.156),(.66,r*1.156)],fe,M,16)
                    for i in range(8):
                        with yaw(i*45):
                            slab(0,-.8,r*1.15,.71,1.6,.36,br,M)
                            for t in pm:rod((0,t*.51,r*1.16),(0,t*.51,r*1.21),.14,fe)
def lectern():
    # Fault plunges west under the archives
    form([(-60,2,3,-9,6),(-37,23,19,-7,5),(-23,43,37,1,1),(-7,59),(-1,58)],'625968',R,18,flute=.105)
    for i in range(32):
        with yaw(i*137.5):
            r=48 if i%2 else 30;h=18+9*cos(i)+(0 if i%2 else 16)
            form([(-h,1,2,0,r-6),(-h*.6,6,8,0,r),(-5,10,11,0,r),(-1.5,7,9,0,r)],['696376','766980','4b4a60','867981','615568'][i%5],R,5 if far else 8,jag=1.15)
    form([(-3,58),(-1.3,59),(0,59)],'c4bbc1',L,48)
    roundcol(0,-3,0,58.7,3,64)
    if not far:
        for i in range(48):
            with yaw((i+.5)*7.5,pt((i+.5)*7.5,57.9)):rail(7.6,iv,i in (2,6,17,35,44),2.6)
    with at((-10,0,47)):dais()
    gate(-10,0,31,0,4,8,iv)
    for x,h in ((-21,16),(2,21)):
        tower(x,0,31,5.6,h,h*.83)
    slab(10,0,31,15,8,4,iv,S,True)
    slab(10,8,31,16,3,6,vio,T,t=.59)
    floor(6,8,-32,46,28,iv,-.2)
    slope(8,0,-4,7,8,14)
    tower(8,8,-33,9.7,47,39,False,True)
    for u,v,h in ((-7,-30,29),(20,-37,24),(17,-25,18),(-1,-40,41)):
        tower(u,8,v,4.4,h,19)
    tower(37,0,-1,8,35,12,True)
    tower(-29,0,-30,6,21,26)
    floor(-32,5,-3,26,33,iv,-.25)
    slope(-10,0,-4,6,5,9,90)
    slope(-29,0,27.5,4,5,14,0,True)
    room(-33,5,-4,90,24,16,9,iv,jade)
    with yaw(90,(-33,14,-4)):
        with at((0,0,0)):
            b.extr([(-13,0),(0,7),(13,0)],17,'glassdark','68b6cb',kind='g' if not far else 's')
        if not far:
            for i in range(-4,5):
                for s in pm:beam((s*13,0,i*2.1),(0,7,i*2.1),.31,.37,cu,M)
            for s in pm:
                for i in range(4):slab(s*13*(1-i/4),i*1.75,0,.23,.23,17.2,br,M)
            slab(0,7,0,.52,.52,18,cu,M)
    room(25,0,22,0,16,13,7,iv,jade)
    slab(25,7,22,18,6,15,vio,T,t=.32)
    for r in (8.4,7.8,5.7,3.8):rim((0,.012,0),r,.24,.051,cu,M,20 if far else 56)
    form([(0,3.4),(.48,3.4),(.86,2.31),(1.6,2.1),(2,1.04)],br,M,16)
    roundcol(0,0,0,3.35,2)
    rod((0,2,0),(0,6.5,0),.41,jade,M,.22)
    turn((0,6.5,0),[(-1,.35),(-.57,.92),(0,1.12),(.57,.92),(1,.35)],ice,G,12,e=.94)
    if not far:college_detail();college_finish()
def roof(x,y,z,w,d,h):
    # Longitudinal ribs bent up to a knife ridge
    with at((x,y,z)):
        rows=[(0,w*.56,d*.56),(.09*h,w*.57,d*.57),(.29*h,w*.41,d*.49),(.63*h,w*.26,d*.41),(h,w*.065,d*.32)]
        b.loft([((0,Y,0),u*1.07,v*1.07) for Y,u,v in rows],T,bl,4,False,sq=.19,phase=pi/4)
        if far:return
        for s in pm:
            for f in (-1,-.5,0,.5,1):
                for (Y,u,v),(Z,i,j) in zip(rows,rows[1:]):
                    beam((s*u,Y,f*v),(s*i,Z,f*j),.19,.2,au if abs(f)==1 else sky,M)
        slab(0,h,0,.44,.41,.75*d,br,M)
        slab(0,-.55,0,w*1.09,.57,d*1.09,dk,M)
def dome(x,y,z,r,h):
    with at((x,y,z)):
        rows=[(0,r),(.18*h,r*1.05),(.5*h,r*.91),(.8*h,r*.59),(h,r*.11)]
        form(rows,bl,T,12 if far else 24)
        if far:return
        for i in range(12):
            with yaw(i*30):
                for (a,u),(v,q) in zip(rows,rows[1:]):beam((0,a,u),(0,v,q),.25,.21,br,M)
        form([(h-.4,r*.21),(h+.29,r*.18),(h+3,.04)],au,M)
def palazzo(x,y,z,a,w,d,h,openroom=False):
    with yaw(a,(x,y,z)):
        if openroom:room(0,0,0,0,w,d,6,sil,dk)
        else:slab(0,0,0,w,6,d,iv,P,True)
        slab(0,6,0,w,h-6,d,sil,P,True)
        roof(0,h,0,w,d,h*.56)
        if far:
            for j in range(4):
                with yaw(j*90):
                    u,v=(w,d) if j%2==0 else (d,w)
                    for i in (-1,0,1):
                        pane(i*u*.3,7,v/2+.11,u*.13,h-7.7)
                        if i:pane(i*u*.3,1,v/2+.11,u*.13,4)
            return
        for k in (0,6,h-.5):slab(0,k,0,w+.72,.48,d+.69,sky,V) if k or not openroom else None
        for j in range(4):
            with yaw(j*90):
                u,v=(w,d) if j%2==0 else (d,w)
                for i in (-1,0,1):
                    window(i*u*.301,7,v/2,u*.128,h-7.7,lit if i or j%2 else purple)
                    if not openroom:window(i*u*.301,.94,v/2,u*.13,4.23)
                for s in pm:slab(s*(u/2-.31),0,v/2,.68,h,.65,sky,V)
def cypress(x,y,z,h):
    with at((x,y,z)):
        form([(1,.71),(.36*h,1.35),(.7*h,.92),(h,.1)],'245151','forest',7)
        if far:return
        form([(0,1),(.25,1.11),(.56,.69),(1.36,1.29),(1.64,1.33)],sil,V,12)
        form([(1.27,1.37),(1.48,1.37)],br,M)
        roundcol(0,0,0,1.17,2)
        for i in range(9):
            with yaw(137*i):
                y0=i*h*.063
                form([(1.6+y0,.45,.46,0,.68),(3+y0,.76,.77,0,.74),(y0+.41*h,.05,.05,0,.81)],vary('35705b'),'forest',6)
def observatory():
    with at((17,12,-37)):
        form([(0,12),(3,11),(19,10.5),(22,12),(28,11)],sil,V,16,pi/16)
        roundcol(0,0,0,11.5,28)
        dome(0,28,0,12.8,17)
        with at((0,37,0),(-18,0,0)):
            loop((0,0,0),16,.85,1.4,br,M,24 if far else 64)
            if not far:
                loop((0,0,0),14.6,.22,.45,au,M,64)
                for i in range(48):
                    with at(r=(0,0,i*7.5)):slab(0,14.56,0,.23,1.53,.49,au,M)
        if far:
            for i in range(16):
                with yaw(i*22.5):
                    pane(0,5,11.12,1.31,10,purple)
                    pane(0,22,11.9,.71,5,purple)
            return
        for i in range(16):
            with yaw(i*22.5):
                slab(0,0,11,1.7,21,1.64,sky,V,t=.68)
                if i:window(0,6,11.85,1.42,10,purple)
                slab(0,22,11,3.61,5.4,.9,purple,'paint',e=.86)
                for s in pm:
                    with yaw(19*s,(1.5*s,22,11.95)):
                        slab(0,0,0,2.37,5.36,.39,bl,M)
        for j in (2,18,21,27):form([(j,12.33),(j+.66,12.37)],br,M,24)
        lock()
def evening():
    for s in pm:slope(s*12,0,55,7,2.24,5)
    with at((0,2,0)):banks()
def banks():
    for j,(z,y) in enumerate(((33.5,.24),(1,6),(-32,12))):
        d=33 if j==0 else 32 if j==1 else 34
        for s in pm:
            floor(s*28,y,z,44,d,sil,-32)
            if j:slope(s*12,y-(6 if j==2 else 5.76),z+d/2+12,6,6 if j==2 else 5.76,12,ramp=s==-1 and j==2)
            for i in pm:cypress(25 if j==2 and s==1 and i==1 else s*19,y,z+i*10,9+3*cos(j+s*i))
        slab(0,-32,z,12,y+30.38,d,dk,S,True)
        slab(0,y-1.62,z,12,.23,d,sea,'glassdark',True,glass=not far)
        if j:slab(0,y-7.45,z+d/2+.14,11.62,6,.3,sea,'glassdark',glass=not far)
        z0=[36,6,-24][j]
        slab(0,y-.35,z0,12,.35,5.6,sil,V,True)
        if not far:
            for i in pm:
                arch(0,y-1.94,z0+i*2.64,6,1.56,.3,.48,sky,V,12,y-.28)
                arch(0,y-1.94,z0+i*2.86,6,1.56,.22,.25,br,M,14)
                fence(0,y,z0+i*2.65,12,0,sky)
            for s in pm:
                for a,q in ((z-d/2,z0-3),(z0+3,z+d/2)):fence(6.2*s,y,(a+q)/2,q-a,90,sky)
    gate(-12,.24,48,0,3.85,8,sil)
    roof(-12,9.1,48,12,4,5)
    palazzo(-34,.24,36,90,18,19,14,True)
    palazzo(34,.24,28,0,19,14,11)
    palazzo(-37,6,1,90,18,15,18)
    palazzo(34,6,-4,0,19,14,14,True)
    palazzo(-38,12,-37,90,16,13,16)
    for x,y,z,r,h in ((-28,6,-9,5,27),(-42,.24,23,5.5,21),(44,6,6,4.6,17),(39,12,-38,6.3,25)):
        turn((x,y,z),[(0,r),(h,r)],sil,V,10)
        roundcol(x,y,z,r,h)
        dome(x,y+h,z,r*1.14,1.58*r)
        if far:
            for i in range(10):
                with yaw(i*36+18,(x,y,z)):pane(0,h*.54,r*.97,1.9,h*.31)
    observatory()
    if not far:evening_detail();night_finish()


def eave(x,y,z,w,d,h):
    # Concave snow planes between rising corner horns
    with at((x,y,z)):
        for s in pm:
            def p(a,v,dy):
                return (w*.5*a*(1-.36*v),h*(v**1.62)+h*.39*abs(a)**4*(1-.49*v)+dy,s*d*.5*(1-v))
            u=4 if far else 10
            for j in range(u):
                a=j*2/u-1;q=(j+1)*2/u-1
                for i in range(2 if far else 4):
                    v=i/(2 if far else 4);t=(i+1)/(2 if far else 4)
                    pts=[p(a,v,0),p(q,v,0),p(q,t,0),p(a,t,0)]
                    face(pts[::s],sn,N)
                    if not far:
                        face([(x1,y1-.41,z1) for x1,y1,z1 in pts][::-s],ox,W)
                        if j==0:beam(p(-1,v,-.19),p(-1,t,-.19),.52,.65,br,M)
                        if j==u-1:beam(p(1,v,-.19),p(1,t,-.19),.52,.65,br,M)
                if not far:
                    beam(p(a,0,-.33),p(q,0,-.33),.51,.74,red,W)
                    beam(p(a,0,-.02),p(q,0,-.02),.56,.15,sn,N)
        slab(0,-1,0,w*.76,1,d*.74,ox,W)
        slab(0,-.1,0,w*.71,h*.61,d*.52,red,W,t=.16)
        if not far:slab(0,h,0,w*.79,.45,.55,au,M)
def templegate(x,y,z,a,k):
    with yaw(a,(x,y,z)):
        for s in pm:
            slab(4.12*s,0,0,1.36,8,1.32,red,W,True)
            if not far:
                for j in (0,1,5.4,6.8):slab(4.12*s,j,0,1.61,.44,1.61,rock if not j else br,M)
                beam((4*s,4,0),(2*s,6.5,0),.6,.52,ox,W)
                lamp(3.65*s,4.13,1.18,1.32)
        slab(0,6.21,0,11,1.22,1.5,red,W,True)
        eave(0,8,0,15,7,3.1)
def gong():
    with at((7,45,-29)):
        for s in pm:
            slab(10*s,0,0,3.6,22,4.5,rock,S,True,t=.68)
            slab(10*s,0,0,4.6,3,5,dk,S,True)
        slab(0,21,0,26,2.41,4.8,rock,S)
        eave(0,24,0,32,8,4)
        with at((0,11,0),(90,0,0)):
            form([(-1,8.4),(-.21,8.6),(.24,8.1),(.61,3.2),(1.5,1.5),(1.76,.7)],'b77a38',M,16 if far else 48)
        col((0,11,0),(16,16,2))
        if far:return
        for r,z,c in [(8.18,.22,jade),(7.41,.37,au),(6.9,.44,ox),(3.4,.68,au),(2.97,.8,jade)]:
            loop((0,11,z),r,.33,.23,c,M,48)
        for s in pm:
            rod((3*s,18,0),(5*s,22,0),.27,ox,W)
            slab(s*10,0,2,1.22,21.8,1.2,red,W)
def bridge(z):
    with at((-40,45,z)):
        if far:slab(0,-1,0,16,.5,3.4,wood,W);return
        for i in range(32):
            x=.5*i-7.75;y=1.4*((x/8)**2-1)
            slab(x,y-.21,0,.49,.21,3.37,vary(wood),W)
            for s in pm:
                if i%4==0:slab(x,y-.21,s*1.54,.17,1.68,.2,red,W)
        for j in range(8):
            def p(i):return (-8+i*2,1.4*((i/4-1)**2-1)-.135,0)
            beam(p(j),p(j+1),3.27,.27,wood,W,True)
        for s in pm:
            for y in (1.2,.54,-.16):sag((-8,y,s*1.54),(8,y,s*1.54),1.4,.106,n=12)
            col((0,.32,s*1.58),(16,2,.17))
def crags(x,y,z,w,d):
    floor(x,y,z,w,d,sn,-30,N)
    for i in range(14):
        a=i*360/14
        with yaw(a,(x+.45*w*sin(rad(a)),0,z+.46*d*cos(rad(a)))):
            u=6+2*sin(i*47);h=y-2.7+2*sin(i*321)
            form([(-30,u*1.6,9),(.2*h,u*1.39,8),(.75*h,u,5,0,1),(h,u*.71,3.7)],['586076','6a7b8b','8593a7','66778f'][i%4],R,5 if far else 8,jag=.33)
            if not far:form([(h-.95,u*.75,3.87),(h+.15,u*.68,3.53)],sn,N,8,jag=.3)
def order():
    crags(6,45,-32,76,44)
    floor(-15,15,25,38,14,sn)
    floor(37.5,30,24.5,13,15,sn)
    floor(17,14.97,25,26,9,rock)
    floor(36,29.96,3.5,9,27,rock)
    slope(-19,0,59,8,15,27)
    slope(4,15,25,7,15,27,-90)
    slope(36,30,17,7,15,27)
    templegate(-19,0,59,0,0)
    templegate(2,15,25,-90,1)
    templegate(36,30,19,0,2)
    slope(-29,15,19.5,4,15,22.5,0,True)
    floor(-28.5,30,-6.5,8,7,sn)
    slope(-24.5,30,-6,4,15,25,-90)
    floor(-12,29.97,-6,25,5,rock)
    floor(4,45,-6,7,8,sn)
    crags(-54,45,-31,12,24)
    bridge(-23);bridge(-39)
    gong()
    room(-15,45,-40,0,23,17,9,och,red)
    for i in range(4):
        w=30-i*4.6;d=24-i*4
        if i:slab(-15,47+8*i,-40,w*.69,8,d*.72,och if i==1 else red,P)
        eave(-15,55+8*i,-40,w,d,5.2)
    turn((-15,84,-40),[(0,1.65),(4,.92),(12,.06)],au,M,8)
    room(31,45,-43,0,19,13,6,och,red)
    eave(31,52,-43,25,18,4)
    if not far:
        order_detail();order_finish()
        for s in pm:
            x=s*4.7-19
            for i in range(5):
                z=55-5*i;y=15*(59-z)/27
                slab(x,y-2,z,.38,6,.39,ox,W)
                pennant(x,y+1,z+.22,1.19,2.8,red if i%2 else och)
            for j in range(4):
                z=55-5*j;y=15*(59-z)/27
                sag((x,y+3.14,z),(x,y+5.92,z-5),.61)
        for x,z,a in [(-19,32,0),(36,-10,0),(31,25,90)]:
            with yaw(a,(x,15 if x<0 else 30 if x==31 else 45,z)):
                for s in pm:
                    slab(4.44*s,0,0,.91,1.72,.91,rock,S,True)
                    lamp(4.44*s,2.26,0)
        for x in (22,26,36,40):
            slab(x,45,-35.91,.71,5.96,.81,ox,W)
        for j in range(12):
            with yaw(30*j,(7,45,-23)):
                slab(0,.006,4.34,.23,.038,1.41,br,M)
        rim((7,45.02,-23),4,.14,.042,ox,L)
        rim((7,45.02,-23),3.75,.08,.042,br,M)
    else:
        order_rocks()
        for j in range(4):
            y=45 if not j else 47+8*j;w=23 if not j else (30-j*4.6)*.69;d=17 if not j else (24-4*j)*.72
            for i in range(4):
                with yaw(i*90,(-15,y,-40)):
                    u,v=(w,d) if i%2==0 else (d,w)
                    for k in range(5):pane(u*(k/5-.4),1,v/2+.12,1.37,4.46)
        for x in (24,28,34,38):pane(x,46,-36.35,1.6,4.1)
        turn((-1,45,-21),[(0,1),(2,2),(4,.42)],lit,'paint',6,e=1)
def count(k):return sum(len(d['p']) for q in k.values() for d in q)
names={'college':lectern,'evening':evening,'order':order,'college_dais':dais}
def vec(p):return mathutils.Vector((p[0],-p[2],p[1]))
def render():
    old=sys.argv;sys.argv=['preview.py','--']
    m=runpy.run_path(os.path.join(H,'preview.py'));sys.argv=old
    sc=bpy.context.scene;sc.cycles.samples=2 if draft else 4;sc.cycles.max_bounces=2
    sc.render.threads_mode='AUTO';sc.view_settings.look='AgX - Medium High Contrast'
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    objs=[];lights=[]
    if site=='order':
        extras[site]=extras[site][:1]+[('order_drum',pos) for k,pos in marks.items() if k.startswith('drum')]
    for k,pos in marks.items():
        if not k.startswith('warm'):continue
        bulb=bpy.data.lights.new(k,'POINT');bulb.energy=1350;bulb.color=(1,.56,.25);bulb.shadow_soft_size=.8
        light=bpy.data.objects.new(k,bulb);sc.collection.objects.link(light);light.location=vec(pos)+(mathutils.Vector((0,0,-.91)) if k in ('warm','warm#1') else mathutils.Vector((0,0,-.72)))
        lights.append(light)
    for nm,p in [(site,(0,0,0))]+extras.get(site,[]):
        bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models','qb_'+nm+'.glb'))
        for o in bpy.context.selected_objects:
            if o.type!='MESH':continue
            part=o.name.split('.')[0]
            if part=='col':o.hide_render=True;continue
            o.location+=vec(p)
            m['opt'].update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
            for slot in o.material_slots:slot.material=m['material']('surface')
            objs.append((o,part))
    bpy.ops.mesh.primitive_plane_add(size=20000,location=(0,0,-140 if site=='college' else -.03))
    g=bpy.context.object;mat=bpy.data.materials.new('ground');mat.use_nodes=True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.14,.15,.16,1);g.data.materials.append(mat)
    sc.world=bpy.data.worlds.new('sky');sc.world.use_nodes=True
    sun=bpy.data.lights.new('sun','SUN');sun.angle=.048
    ob=bpy.data.objects.new('sun',sun);sc.collection.objects.link(ob);ob.rotation_euler=(rad(49),0,rad(-39))
    cam=bpy.data.cameras.new('camera');cam.clip_start=.06;cam.clip_end=20000
    co=bpy.data.objects.new('camera',cam);sc.collection.objects.link(co);sc.camera=co
    height={'college':16,'evening':22,'order':40,'college_dais':3}.get(site,1)
    shots={'hero':((133,121,237),(0,height,0),40 if site=='college' else 57),'plan':((2,175,52),(0,10,0),39)}
    if site=='college':shots['below']=((-72,-92,103),(0,-18,0),33)
    if site=='college_dais':shots={'hero':((8,6,12),(0,3,0),43)}
    if '--allviews' in args:shots=views(site)
    for v,(p,t,lens) in shots.items():
        if '--distant' in args and not v.startswith('far'):continue
        night='night' in v
        for o,part in objs:o.hide_render=('far' in v)!=(part=='far')
        sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.032,.048,.108,1) if night else (.42,.55,.78,1)
        sun.energy=.36 if night else 4;sun.color=(.5,.68,1) if night else (1,.87,.71)
        size=500 if draft else (1000 if v=='hero' else 480)
        co.location=vec(p);co.rotation_euler=(vec(t)-vec(p)).to_track_quat('-Z','Y').to_euler();cam.lens=lens
        sc.render.resolution_x=size;sc.render.resolution_y=int(size*.78)
        sc.render.filepath=os.path.join(out,'qb_'+site+'_'+v+'.png')
        bpy.ops.render.render(write_still=True)
extras={}
def reuse_near():
    """For a distant-only art pass, carry over the exact baked near triangles."""
    with open(os.path.join(GAME,'models','qb_'+site+'.glb'),'rb') as f:raw=f.read()
    size=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+size])
    def values(i,width):
        a=g['accessors'][i];q=g['bufferViews'][a['bufferView']]
        typ={5126:'<f4',5125:'<u4',5121:'u1'}[a['componentType']]
        v=np.frombuffer(raw,dtype=typ,offset=28+size+q['byteOffset'],count=a['count']*width).reshape(-1,width)
        return v.astype(float)/255 if typ=='u1' else v
    for node in g['nodes']:
        part=node['name']
        if part.startswith('at_'):b.anchor[part[3:]]=node['translation'];continue
        if part=='far':continue
        for prim in g['meshes'][node['mesh']]['primitives']:
            ix=values(prim['indices'],1).reshape(-1,3)
            def get(key,n):return values(prim['attributes'][key],n)[ix]
            if part=='col':
                b.col.extend(get('POSITION',3).reshape(-1,12,3,3));continue
            kind=g['materials'][prim['material']]['name']
            d=dict(p=get('POSITION',3),n=get('NORMAL',3),uv=get('TEXCOORD_0',2),u2=get('TEXCOORD_1',2),c=get('COLOR_0',4))
            d['j']=d['w']=np.zeros((*ix.shape,4))
            (b.k if part=='mesh' else b.detv).setdefault(kind,[]).append(d)
def build():
    global site,b,far,rng
    for site,fn in names.items():
        if any(not a.startswith('--') for a in args) and site not in args:continue
        b=B(48)
        if '--onlypics' not in args:
            far=True;rng=random.Random(151)
            with b.far():fn()
            far=False;rng=random.Random(33)
            if '--distant' in args:reuse_near()
            else:fn()
            # Leave thin stock crisp. Save edge rounding for masonry, beams and furniture.
            b.solids=[s for s in b.solids if np.min(np.ptp(s[2],axis=0))>.38]
            limit=5000 if site=='college_dais' else 110000
            # A bevel on a rectangular block can add 32 triangles.
            allowance=max(0,(limit-count(b.k)-count(b.detv)-250)//36)
            b.solids.sort(key=lambda s:np.min(np.ptp(s[2],axis=0)),reverse=True)
            b.solids=b.solids[:allowance]
            b.crisp()
            assert count(b.k)+count(b.detv)<=limit and count(b.farv)<=(200 if site=='college_dais' else 5000)
            if site in extras:
                for mesh in ((b.farv,) if '--distant' in args else (b.k,b.farv)):
                    for d in mesh.get('s',[]):
                        if d['u2'][0,0,1]>0:continue
                        x,y,z=d['p'].transpose(2,0,1)
                        wet=np.clip((2-y)/18,0,1)
                        stain=.92+.082*np.sin(.19*x+.42*z+.12*y)+.055*np.sin(.8*x-.19*y+.81*z)-.18*wet
                        d['c'][...,:3]*=stain[...,None]
            print('STATS',site,count(b.k),count(b.detv),count(b.farv),len(b.col),flush=True)
            if '--check' not in args:
                if '--distant' in args:b.bake_ao(b.farv,8,9,site!='college')
                b.save('qb_'+site,0 if draft or '--distant' in args else 9,12,ground=site!='college')
        if '--check' not in args:audit()
        if '--render' in args and (site in extras or site=='college_dais'):render()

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
        slab(0,.91,0,4.58,.14,1.26,cl if site=='evening' else br,V,True)
        for i in range(3):
            slab((i-1)*1.39,.15,.54,1.23,.56,.036,red if site=='order' else jade,W)
            with at(((i-1)*1.39,.43,.57),(0,0,45)):box((0,0,0),(.24,.24,.03),au,M)
        if trade:mark('trade',(0,0,-1.42))
        with b.detail():
            for j in range(3):
                with yaw(j*12,(-.8,1.06+j*.054,0)):
                    slab(0,0,0,.75,.05,.81,iv,'paint')
                    for i in range(5):slab(0,.052,-.24+i*.083,.52,.004,.02,wood,'paint')
            cup(.41,1.06,.15);cup(1.03,1.06,-.1)
            rod((-.4,1.08,.4),(-.04,1.96,.48),.023,dk,W)
            if site=='college':books(1.22,1.06,-.12,5)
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
def ring(r,c):
    with at(r=(17 if r==5 else -36,0,28 if r==5 else -29)):
        loop((0,0,0),r,.31,.4,c,M,16 if far else 56)
        if far:return
        for s in pm:loop((0,0,.22*s),r,.065,.064,au,G,56)
        for i in range(24):
            with at(r=(0,0,i*15)):
                box((0,r,.24),(.11,.46 if i%3 else .76,.074),ice if i%3 else au,G,e=.74)
                if i%6==0:rod((0,r,-.41),(0,r,.41),.34,br,M,n=10)
def rocks():
    for j in range(4):
        with yaw(j*90+25):
            for i in range(3):
                p=pt(i*6,69+i,-15-j*5-2*sin(i))
                b.rock(p,(3.6,4.8,3.1),R,'635573',sub=1 if far else 2)
                if not far:
                    rim(p,3.24,.29,.46,br,M,12)
                    if i:
                        for k in range(7):
                            with at(pt((i-1+k/7)*6,68+i+k/7,-15-j*5-2*sin(i-1+k/7)-3*sin(pi*k/7)),(90*(k%2),0,0)):
                                loop((0,0,0),1.04,.23,.24,fe,M,10,ry=.56)
def boat():
    for s in pm:
        for i in range(10):
            def p(j,k):
                v=(j-5)/5
                return (s*(1-v**4)*(.71+k*.42),-.32+k*.83+abs(v)**5*(.67+k*.44),v*5)
            face([p(i,0),p(i+1,0),p(i+1,1),p(i,1)][::-s],dk,W)
            if not far:beam(p(i,1),p(i+1,1),.15,.14,br,M)
        beam((0,1,s*4.55),(0,2.39,s*5.48),.24,.31,br,M)
    slab(0,-.04,0,1.6,.21,7,wood,W,True)
    if not far:
        for z in (-2,-.61,1.67):slab(0,.32,z,1.96,.25,.64,wine,F)
        beam((-.7,.62,1.6),(-2.1,-.2,-2.1),.091,.09,wood,W)
        lamp(0,1.61,4.88,.65)
def moon(x,y,z,r,c=au):
    with at((x,y,z),k=r):
        for i in range(12):
            def p(j,s):
                a=(j-6)*pi/10
                return (s*(.94*cos(a)+.29)-.83*cos(a),sin(a))
            with at((0,0,0)):b.extr([p(i,0),p(i+1,0),p(i+1,.55),p(i,.55)],.21,M,c,emit=.24)
def mobile():
    rod((0,-.12,0),(0,0,0),2.46,br,M,n=10) if far else rim((0,0,0),2.4,.14,.19,br,M)
    for i in range(6):
        with yaw(i*60):
            rod((0,1.41,0),(0,0,2.4),.048)
            if not far:
                rod((0,0,2.4),(0,-1-i*.26,2.4),.03)
                moon(0,-1.5-i*.26,2.4,.61)
def drum():
    form([(-.82,.55),(.82,.55)],br,M,8 if far else 20)
    if far:return
    for j in (-.82,-.56,.56,.82):form([(j-.06,.593),(j+.06,.593)],ox,M,16)
    for j in range(8):
        with yaw(j*45):
            loop((0,0,.561),.16,.044,.04,au,G,6,ry=.32)
            slab(0,-.37,.59,.06,.74,.06,ox,M)
def spheres():
    for j in range(9):
        with yaw(40*j,(0,1.37*sin(j*2.1),0)):
            r=.68 if j%3==0 else .39
            turn((0,0,3.6),[(r*sin(i*pi/8),r*max(.024,cos(i*pi/8))) for i in range(-4,5,2 if far else 1)],br,M,6 if far else 16)
            if not far:rim((0,0,3.6),r,.061,.08,lit,G,24,1)
names={'college_ring_a':lambda:ring(5,br),'college_ring_b':lambda:ring(4.13,cu),'college_rocks':rocks,'evening_boat':boat,'evening_mobile':mobile,'order_drum':drum,'order_spheres':spheres,**names}
extras={'college':[('college_ring_a',(0,6.5,0)),('college_ring_b',(0,6.5,0)),('college_rocks',(0,0,0))],
        'evening':[('evening_boat',(0,6.61,-2)),('evening_mobile',(34,14.25,10))],
        'order':[('order_spheres',(-15,48.4,-42))]}

def college_detail():
    for i in range(13):
        with yaw(i*360/13):
            z=52+3*sin(i*8)
            slab(0,-14,z,8,11.5,6,vary(cl),S)
            for s in pm:
                x=s*3
                slab(x,-19+3*s*sin(i),z+.1,1.92,8,5.96,rock,S)
                slab(x,-8,z+3,2.2,5,1,cu,M)
            arch(0,-17,z+1,2.25,2.38,.55,4,cl,L,7)
            if i%2:
                for j in range(3):
                    zz=z-3.2*j;h=19+j*4+i*.64
                    rod((0,-5,zz),(0,-h,zz),1.14,cu if j else jade,M,n=9)
                    for k in (h-1,h-5):
                        rod((0,-k,zz),(0,-k-.45,zz),1.42,br,M,n=9)
                    rod((0,-h,zz),(0,-h-.09,zz),.85,dk,M,n=9)
            sag((0,-14,z),pt(360/13,52,-13),9+i%4,.18,dk,M,9)
            with yaw(9):
                for k in range(3):
                    q=(0,-22-k*8,39-k*9)
                    b.rock(q,(5,9,6),R,vary('796980'),sub=1)
                if i%2==0:
                    beam((0,-17,50),(0,-42,22),1.4,1.2,jade,M)
                    beam((1,-17,50),(1,-42,22),.26,.28,ice,G,e=.9)
    for i in range(12):
        with yaw(i*30):
            slab(0,.006,6.8,.12,.036,3,br,M)
            if i%3:slab(0,.01,4.12,.31,.06,1.86,cu,M)
    mark('warm',(0,4,0))
    for x in (-14.3,-5.7):
        lamp(x,4,29,1.24)
    for x in (-14,-6):
        for z in (20,25,37,41):
            slab(x,0,z,.7,1.42,.7,jade,M,True)
            lamp(x,1.86,z,.81)
    for x in (-13.4,-6.6):slab(x,.006,30,.23,.026,23,cu,V)
    for x in (7,11,15):window(x,1,33,1.83,5.75)
    for x in (-15,-11,-7,-3,1,15,19,23,27):
        arch(x,1,-17.8,1.85,3.65,.27,.52,iv,V,6)
        window(x,.41,-17.97,2.45,3.3,ice)
    for x in (-27,-19.3):fence(x,5,8.52,9,90,iv)
    fence(-19.3,5,-13.25,12,90,iv)
    fence(-6.5,8,-18.35,20,0,iv)
    fence(20,8,-18.35,16,0,iv)
    # The damaged tower is stayed by copper-clad hauling ropes.
    for a in (-47,12,82,143,218):
        with yaw(a,(37,0,-1)):
            sag((0,25,7.5),(0,1.45,17),1.7,.15,fe,M)
            slab(0,0,17,1.67,2,1.67,cl,S,True,t=.69)
            slab(0,1.52,17,1.68,.38,1.68,fe,M)
    for s in pm:
        for x in (-38,-34,-30):stacks(x,5,-4+10.76*s,90+90*s)
        desk(-34,5,-4+s*4.8,90,s==1)
        for x in (-38,-30):
            slab(x,5,-4+s*6,.45,8.95,.45,cu,M)
    ladder(-38,5,5.85,180)
    stacks(20,0,16.92,0);stacks(25,0,16.92,0)
    desk(28,0,20,0)
    ladder(30,0,17.2,0)
    bench(12,0,6,-90);bench(-15,0,4,90)
    mark('view',(-10,0,17));mark('act',(0,0,4.28))
    mark('read',(-31,5,1));mark('secret',(43,0,-11))
    groups((-5,0,12,3),(18,0,11,4),(-22,5,4,3))
def lock():
    slab(0,0,12,7,9,1.18,dk,M,True)
    arch(0,6.4,12.5,3.49,3.13,.72,.7,au,M)
    for s in pm:
        slab(s*3.66,0,12.48,.88,6.85,.98,br,M)
        lamp(s*3.66,4.71,13.12,1.2)
        slab(1.66*s,0,12.58,3.22,6.72,.16,bl,M)

    rod((0,3.16,12.74),(0,3.16,13),.48,purple,G,n=12,e=1.27)
    mark('warm',(0,3,14.3))
def awning(x,y,z,a,c):
    with yaw(a,(x,y,z)):
        for s in pm:
            slab(s*5.31,0,5.22,.21,4.57,.22,br,M,True)
            beam((s*5.31,5.6,0),(s*5.31,4.41,5.25),.19,.18,dk,M)
            lamp(s*5,3.74,5.14)
        for i in range(13):
            u=(i-6)*.84;v=c if i%2==0 else iv
            beam((u,5.7,0),(u,4.52,5.48),.841,.1,v,F)
            slab(u,3.95,5.48,.84,.61,.1,v,F,t=.96)
        for i in (-1,1):
            u=i*3.57
            turn((u,0,3),[(0,.49),(.18,.41),(.33,.1),(.89,.1),(.91,.86),(1,.86)],iv,V)
            col((u,.51,3),(1.5,1,1.5))
            cup(u+.39,1,3);cup(u-.26,1,3.2)
            for s in pm:
                turn((u+.44*s,0,3+1.11*s),[(0,.27),(.48,.39),(.59,.39)],wood,W,8)
                col((u+.44*s,.25,3+1.11*s),(.65,.5,.65))
def screen(x,y,z,a,n):
    with yaw(a,(x,y,z)):
        for i in range(n+1):
            slab(2.25*i,0,0,.16,3,.16,br,M)
            if i==n:continue
            for j in range(2):loop((2.25*i+1.125,.76+j*1.49,0),1.09,.069,.12,au,M,12,ry=.71)
            for s in pm:beam((2.25*i,1.5+s*1.5,0),(2.25*i+2.25,1.5-s*1.5,0),.079,.071,br,M)
        slab(n*1.125,2.95,0,n*2.25,.21,.21,br,M)
        col((n*1.125,1.46,0),(2.25*n,3,.2))
def evening_detail():
    for x,y,z,r,h in ((-28,6,-9,5,27),(-42,.24,23,5.5,21),(44,6,6,4.6,17),(39,12,-38,6.3,25)):
        with at((x,y,z)):
            for j in (1,h*.48,h-1):form([(j,r+.39),(j+.59,r+.41)],sky,V,10)
            for i in range(10):
                with yaw(i*36+18):
                    for j in (.1,.57):window(0,h*j,r*.955,2,h*.29)
                    slab(1.4,0,r*.94,.28,h,.37,sky,V)
    for y,z in [(.24,36),(6,6),(12,-24)]:
        for s in pm:
            for j in pm:
                slab(s*6.73,y,z+j*3,.66,2.41,.66,sky,V)
                lamp(s*6.73,y+2.82,z+j*3,.9)
    # Wine arcade and readers' cafe
    for x,y,z,a in ((-24.5,.24,36,90),(34,.24,35,0),(-29.5,6,1,90)):
        awning(x,y,z,a,wine if a else bl)
        with yaw(a,(x,y,z)):screen(-6.75,7,.35,0,6)
    for x,y,z,a in ((-36,.24,36,90),(34,6,-6,0)):
        with yaw(a,(x,y,z)):
            desk(0,0,0,0)
            for s in pm:
                bench(5*s,0,1,-90*s,wine,s==1)
                if s<0:stacks(-5.6,0,-4.9,0)
                for i in range(4):
                    turn((4.6+s*.65,0,-4+i*.81),[(0,.37),(.53,.49),(1,.34)],wood,W,8)
            screen(-2.25,.41,-4.8,0,2)
    for i in range(4):
        x=-15-i*4.39
        for z in (-44,-37,-30):
            slab(x,12,z,.23,3.26,.23,wood,W,True)
            if z==-30:continue
            sag((x,15,z),(x,15,z+7),.23,.064)
            for j in range(13):
                q=z+.53*j;h=14.5+rng.uniform(-.28,.26)
                b.rock((x,h,q),(.78,.58,.68),'forest',vary('578455'),sub=1)
                b.card((x,h-.7,q),(0,1,0),(0,0,1),1.51,1.21,'vine','aacc73')
                if j%2:rod((x+.36,h-.4,q),(x+.36,h-.94,q),.244,'572f63','paint',.072)
    # Duelling ring and the seconds' screens
    for r,c in [(7.32,bl),(6.81,br),(1,wine)]:rim((-36,12.02,-22.7),r,.16,.047,c,V,40)
    screen(-45,12,-18,90,4)
    screen(-46,6,13,0,10)
    screen(23,12,-17,0,10)
    screen(24,.24,48,0,10)
    for x in (-39,-26):cypress(x,6,11,12)
    slab(0,-32,50.25,12,32.2,.57,sil,V,True)
    mark('entry',(-12,-2,60));mark('act',(17,12,-22.7));mark('secret',(-45,12,-45));mark('read',(30,6,-8));mark('view',(-4,6,6))
    groups((-13,.24,34,3),(16,6,4,4),(-15,12,-22,3))

def drums(x,y,z,a,n):
    with yaw(a,(x,y,z)):
        col((n,1.43,0),(2*n,2.85,1.33))
        for j in range(n+1):
            slab(2*j,0,0,.22,3.51,.32,red,W)
            if j<n:
                rod((2*j+1,.31,0),(2*j+1,3,0),.11,fe,M)
                mark('drum',(2*j+1,1.55,0))
        for h in (.23,2.86):
            slab(n,h,0,2*n+.68,.41,1.51,red,W)
        slab(n,3.27,0,2*n+1,.24,1.86,sn,N)
def order_rocks():
    # Fracture planes skirting each stair landing
    for x,z,h,r in [(-33,31,14,7),(-27,32,12,4),(-10,31,14,5),(-3,31,15,6),(6,29,14,6),(13,29,17,5),(21,29,21,5),(28,29,25,6),(37,32,29,6),(43,30,32,5),(43,20,29,7),(42,9,31,7),(41,0,37,7),(-23,10,14,6),(-15,1,25,8),(-8,1,34,6),(3,0,43,6),(14,-6,42,8),(24,-7,41,7),(-32,-5,29,6),(-28,18,14,5)]:
        with at((x,0,z)):
            if far:
                form([(-30,r*1.42,r*1.85),(h-2,r*.87,r)],rock,R,6)
                continue
            for j in range(4):
                v=r*(1-.18*j);dx=r*sin(j*3.7)*.69;dz=j*1.5
                k=h-2-j*2.6+rng.random()
                form([(-30,v*1.38,v*1.56,dx,dz),(.2*k,v*1.39,v*1.19,dx,dz+1),(.78*k,v,v*.97,dx,dz),(k,v*.78,v*.84,dx,dz)],vary(rock),R,7,jag=.65)
                form([(k-.81,v*.86,v*.95,dx,dz),(k+.12,v*.76,v*.85,dx,dz)],sn,N,7,jag=.64)
def order_detail():
    order_rocks()
    for x,z,y,n in [(-8,19,15,5),(-8,31,15,5),(15,-12,45,7),(19,-32.5,45,4)]:
        drums(x,y,z,0,n)
    for x,z in [(-11,21.45),(-11,28.5)]:desk(x,15,z,0 if z<25 else 180)
    for x,y,z,w,a in [(-12,15,31.4,4,0),(-7,45,-10.5,13,0),(43,30,25,13,90),(43,45,-24,26,90),(-31,45,-31,10,90),(-59,45,-31,22,90)]:
        fence(x,y,z,w,a,red,True)
    for x,z in ((-17,-15),(-8,-15)):
        bench(x,45,z,180,red)
    # Hollow bronze fire cup and kindling
    with at((-1,45,-21)):
        form([(0,1.62),(.47,1.76),(.68,1.19),(1.72,2.26),(1.95,2.22)],fe,M,14)
        form([(1.54,2.16),(1.77,2.38)],br,M,14)
        form([(1.98,2.08),(2.11,1.67)],'ff6929','paint',12,e=1.35)
        for i in range(9):
            with yaw(i*40):rod((0,2,1.01),(0,2.7+rng.random(),.46),.43,lit,'paint',.014,n=6,e=1.25)
        b.flame((0,2,0),3.8,3.5);mark('warm',(0,3.8,0))
        roundcol(0,0,0,2,2)
    with at((-15,45,-42)):
        for i in range(3):slab(0,.24*i,0,5-i,.24,4-i,red,W,True)
        slab(0,.72,0,2.1,.6,1.6,och,F,True)
        slab(0,1,-.76,2.2,2.1,.26,red,W,True)
        for s in pm:
            slab(s*1.08,1,0,.32,.81,1.86,br,M)
            for i in range(4):
                slab(s*7,0,i*3-4,3.77,.25,1.8,ox,F)
                slab(s*7,.25,i*3-4,2,.14,1.45,och,F)
            for i in range(3):
                slab(s*(4.5+i*2.2),2,-5.48,1.69,6,.1,red,F)
                slab(s*(4.5+i*2.2),2.43,-5.37,.49,4,.054,au,F)
    with at((31,45,-43)):
        for s in pm:
            for i in range(3):
                z=i*3.6-3.6
                slab(6*s,0,z,4.5,.51,1.67,wood,W,True)
                slab(6*s,.51,z,4.49,.21,1.69,och,F)
                slab(7.46*s,.72,z,.62,.21,1.29,iv,F)
                slab(5*s,.72,z,2.51,.12,1.78,red,F)
                if i<2:slab(6*s,.41,z+1.8,5,4,.13,ox,W,True)
            stacks(s*2,0,-5.1,0)
    ladder(40,45,-34,0)
    for i in range(10):
        z=-29+i*1.35
        with yaw(90,(40,45,z)):
            slab(0,0,0,.18,6+i%2,.18,wood,W)
            slab(-.51,3,0,.89,2.71,.075,vary(red if i%2 else och),F)
    for level in range(3):
        for i in range(-2,3):window(-15+i*(3-level*.54),56+8*level,-40+(20-4*level)*.36,1.45,4.36)
    # A solitary kettle on the hermit's ledge
    bench(-56,45,-31,90,wood,False)
    desk(-54,45,-34,0,False)
    lamp(-54,47,-34,.66,True)
    mark('entry',(-19,0,71));mark('act',(7,45,-25.4));mark('secret',(-54,45,-31));mark('read',(31,45,-46))
    mark('view',(21,45,-17))
    groups((-17,15,24,3),(37,30,25,3),(-9,45,-21,4))

routes={
 'college':[(.6,[(-10,47),(-10,17),(-4,8),(0,4.28)]),(0,[(-10,17),(-8,8),(-8,-4),(-32,-4)]),(0,[(0,5),(8,3),(8,-21)]),(0,[(13,36),(25,34),(25,23)])],
 'evening':[(0,[(-12,60),(-12,6),(12,6),(12,-20),(17,-20),(17,-22.7)]),(2.24,[(-12,36),(-33,36)]),(8,[(12,6),(21,6),(25,6),(34,6),(34,-3)])],
 'order':[(0,[(-19,71),(-19,25),(36,25),(36,-17),(10,-17),(7,-25.4)]),(45,[(10,-17),(-9,-18),(-15,-27),(-15,-38)]),(45,[(34,-17),(31,-32),(31,-44)]),(15,[(-19,25),(-29,25),(-29,-6),(4,-6),(4,-16)]),(45,[(-15,-23),(-51,-23),(-51,-39),(-30,-39)])]}
def audit():
    global marks
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector as v
    with open(os.path.join(GAME,'models','qb_'+site+'.glb'),'rb') as f:raw=f.read()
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
    if site!='college':
        k=len(colv);colv.extend([(-80,0,-80),(-80,0,80),(80,0,80),(80,0,-80)]);faces.append([k,k+1,k+2,k+3])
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
    for key,(x,y,z) in marks.items():
        if key.split('#')[0] not in ('stand','entry','act','trade','secret','sit','read','view'):continue
        f=foot(x,y,z)
        if f is None or abs(y-f)>.1 or hit((x,y+.1,z),(0,1,0),1.78) is not None:print('BAD MARK',key,(x,y,z),f)
    print('MARKS',site,marks,flush=True)

def views(site):
    high={'college':16,'evening':24,'order':41,'college_dais':3}[site]
    target=(0,high,0)
    q={'hero':((124,121,245),target,42 if site=='college' else 57),
       'far5000':((1800,42,4664),target,640 if site=='college' else 825)}
    if site=='college':
        q.update(entry=((-10,2.28,47),(-9,6,26),18),view=((-10,1.69,17),(3,10,-5),17),
                 library=((-26.4,6.68,-4),(-37,8,-.5),17),bindery=((25,1.68,27),(25,1.77,19),17),
                 gallery=((-21,6.69,-4),(1,6,0),18),upper=((8,9.69,-21),(0,3,8),19),
                 below=((-72,-92,103),(0,-20,0),32))
    elif site=='evening':
        q.update(entry=((-12,1.68,60),(-11,8,28),19),view=((-4,9.68,6),(14,23,-32),16),
                 canal=((0,3.92,36),(0,9,-4),19),high=((-5,15.68,-24),(18,23,-33),17),
                 cafe=((-26,3.94,36),(-37,4.31,36),16),salon=((34,9.68,1.9),(34,10,-7),17),
                 lock=((17,15.68,-17),(17,18,-25),20))
    elif site=='order':
        q.update(entry=((-19,1.68,71),(-19,12,45),18),view=((21,46.68,-17),(5,54,-29),16),
                 drums=((-16,16.7,25),(6,18,25),16),passage=((36,31.68,28),(36,39,10),16),
                 sanctum=((-15,46.68,-32),(-15,48,-42),16),cells=((31,46.68,-37.7),(30,47,-45),15),
                 refuge=((-53,46.68,-23),(-21,48,-28),20))
    else:q={'hero':((8,6,12),(0,3,0),43),'far5000':((1800,4,4664),target,11000)}
    if '--review' in args:return {v:a for v,a in q.items() if v in ('entry','view','cafe','sanctum','library','lock','hero')}
    return {v+suffix:a for v,a in q.items() for suffix in ('','_night')}

def lockring(i):
    r=(1.05,1.79,2.53)[i]
    loop((0,0,0),r,.119,.15,br,M,12 if far else 36)
    with at(r=(0,0,120*i)):moon(0,r,.104,.46)
for i in range(3):
    name='evening_moon_'+str(i+1)
    names={name:lambda i=i:lockring(i),**names}
    extras['evening'].append((name,(17,17.18,-24.18+i*.036)))
def pennant(x,y,z,w,h,c):
    with at((x,y,z)):
        rod((-w*.67,h,0),(w*.67,h,0),.084,br,M)
        with at((0,0,0)):b.extr([(-w/2,h),(-w/2,.68),(0,0),(w/2,.68),(w/2,h)],.09,F,c)
        for s in pm:
            slab(w*.426*s,.81,.052,.056,h-.88,.018,au,F)
        loop((0,h*.62,.061),w*.31,.067,.026,au,F,8)
        slab(0,.97,.07,.081,h-.99,.018,au,M)
def door(x,y,z,a,c):
    with yaw(a,(x,y,z)):
        slab(0,0,0,3.42,4.72,.36,dk,M)
        for s in pm:
            slab(.807*s,0,.24,1.57,4.58,.14,c,W)
            for i in range(3):slab(.95*s,.46+i*1.72,.35,1.43,.14,.13,br,M)
            slab(1.94*s,0,.12,.41,4.8,.67,cl,V)
            loop((s*.32,1.76,.42),.17,.058,.064,au,G,10)
            with b.detail():
                for j in range(6):
                    rod((1.58*s,.36+j*.77,.4),(1.58*s,.71+j*.77,.4),.074,au,M)
        slab(0,4.72,0,4.65,.38,.97,br,M)
def college_finish():
    door(-21,0,36.83,0,jade);door(2,0,36.83,0,jade)
    for x in (-15.05,-4.93):pennant(x,3.35,32.65,1.86,5.5,vio)
    for x in (19.73,30.27):pennant(x,1,28.88,2,5.9,jade)
    # Charts of the fault, in the west wall alcoves
    with yaw(90,(-40.13,5,-4)):
        for i in (-1,0,1):
            x=4.7*i
            slab(x,1,0,4.12,5.89,.13,vio,F)
            for r in (.91,1.69):loop((x,4,.09),r,.075,.069,au,M,22)
            beam((x-1.87,2.15,.1),(x+1.81,5.87,.1),.075,.08,au,M)
            lamp(x,6.65,.61,.88)
    for x in (-43,-37):
        slab(x,5,10,1.11,2.55,1.24,cl,S,True)
        lamp(x,8,10)
    # Meridian stripes and the oculus above the gate
    for s in pm:
        for x in (2.72,3.05):slab(s*x,.009,14,.1,.034,11,br,M)
    loop((-10,9.24,31),1.52,.25,.39,cu,M,24)
    loop((-10,9.24,31),1.08,.085,.22,br,M,24)
    for x in (-11,-9):beam((x,8.3,31),(-10,9.24,31),.13,.16,au,M)
    # Counterweights on the high armillary forks
    for s in pm:
        with at((s*5.65,0,0)):
            form([(0,.91),(.49,.79),(3.16,.35),(5.66,.21)],jade,M,8)
            for y in (.31,3.16,5.03):turn((0,y,0),[(0,.54),(.31,.53)],br,M,8)
            col((0,2.6,0),(1.31,5.2,1.31))
    for i in range(16):
        with yaw(i*22.5):
            r=2.91
            slab(0,.4,r,.31,.42,.29,jade,M)
    # Broken vault throat descends to the island tip
    for j in range(5):
        with yaw(72*j):
            beam((0,-24,37),(0,-49,12),1.32,1.6,cu,M)
    with at((-8,-48,5)):
        for j in range(3):rim((0,-3*j,0),14-j*3.3,.61,1.12,br,M,24)
    for x,z in [(42,-13),(44,-12),(44,-14)]:
        slab(x,0,z,1.45,1.28,1.45,wood,W,True)
        for s in pm:slab(x+s*.49,0,z,.086,1.35,1.51,fe,M)
def night_finish():
    # Guild screens, cupola shutters and illuminated curtains of water
    for s in pm:
        slab(34+s*5.27,6,10,.58,7.84,.61,sky,V,True)
        slab(34+s*5.27,6,10,.97,1.38,.96,br,M)
    slab(34,13.62,10,12,.43,.72,br,M)
    sag((28.73,13.56,10),(39.27,13.56,10),.37,.055,au,M)
    for x,y,z in ((34,.24,35),(34,6,3),(-37,6,8.5)):
        if z!=3:door(x,y,z+.21,0,bl)
        for s in pm:pennant(x+6.34*s,y+1,z+.47,1.37,5.66,wine)
    for j,y in enumerate((6,12)):
        z=(17,-15)[j]
        for i in range(32):
            x=rng.uniform(-5.78,5.78)
            slab(x,y-7.18+rng.random(),z+.31,rng.uniform(.04,.13),rng.uniform(1.24,4.52),.06,'5ac8cb','glassdark',e=.25)
            b.rock((x,y-7.15,z+.6),(.61,.31,.76),'paint','9edcda',1)
        for s in pm:
            slab(5.77*s,y-7.63,z+.43,.68,7.66,1.1,sky,V)
            slab(5.77*s,y-.28,z+.43,.92,.38,1.27,au,M)
    for x,y,z in ((12,.24,36),(-12,.24,36),(-12,6,6),(12,6,6),(12,12,-21)):
        for r in (2.31,2.65):rim((x,y+.008,z),r,.12,.03,bl,V,28)
    for j,y in enumerate((.24,6,12)):
        for s in pm:
            x=s*49;z=32-j*32
            fence(x,y,z,29,90,sky)
            for k in (-1,1):cypress(x-s*1.7,y,z+12*k,11.5 if k==1 else 8)
    for j in (-1,1):
        for i in range(3):
            with at((-36+j*(3.4+i*.74),12.02,-22.7),(90,0,45)):
                box((0,0,0),(.32,.32,.057),br,M)
    lamp(-45,14.43,-46)
    desk(-43,12,-46,0,False)
    for z in (-42,-36,-30):
        turn((-32,12,z),[(0,.55),(.66,.73),(1.3,.55)],wood,W)
        for h in (.22,1.01):rim((-32,12+h,z),.672,.058,.121,fe,M,12)
    # Open shutters between the two pavilions, laundry strung below the eave
    for x in (25,42):slab(x,.24,20.5,.17,6.3,.17,br,M,True)
    sag((25,6.54,20.5),(42,6.54,20.5),1.36,.057)
    for i in range(7):
        t=(i+1)/8
        slab(25+t*17,5.07-5.44*t*(1-t),20.5,1.24,1.51,.057,iv if i%2 else wine,F)
def order_finish():
    # Spoked repoussé and a suspended beater
    with at((7,56,-28.22)):
        for i in range(32):
            with at(r=(0,0,i*11.25)):
                with at((0,5.06,-.22)):b.extr([(-.43,0),(0,-1.39),(.43,0),(0,1.36)],.16,M,'855127')
                rod((0,7.78,-.46),(0,7.78,-.11),.151,au,G)
        for r in (2.19,3.83,6.47):loop((0,0,0),r,.087,.15,br,G,56)
        for s in pm:
            for t in range(4):
                slab(s*10,-10+t*6,1.22,3.69,.61,5.19,ox,W)
                slab(s*10,-9.42+t*6,1.22,3.87,.17,5.33,sn,N)
            pennant(11.92*s,-6,2,1.25,15,red)
    for x in (0,14):
        slab(x,45,-24,1.12,2.3,1.12,rock,S,True)
        lamp(x,47.81,-24,1.24)
    for x,y,z,a in [(-19,0,59,0),(2,15,25,-90),(36,30,19,0)]:
        with yaw(a,(x,y,z)):
            for s in pm:
                pennant(4.18*s,1.46,1.01,1.06,4.4,ox)
                for j in range(3):
                    slab(4.18*s,5.8+j*.47,0,1.64+j*.61,.35,2+j*.75,och,W)
                for f in (-1,1):beam((4.14*s,4.84,0),(4*s,7.56,2.46*f),.32,.41,red,W)
            loop((0,6.86,1.03),.97,.22,.22,br,M,16)
            rod((0,6.86,.71),(0,6.86,1),.67,ox,M,n=10)
            loop((0,6.86,1.16),.41,.083,.14,au,G,8)
    # Deep timber galleries and snow on the projecting sills
    for j in range(4):
        y=45 if not j else 47+8*j;w=23 if not j else (30-j*4.6)*.69;d=17 if not j else (24-4*j)*.72
        h=9 if not j else 7
        with at((-15,y,-40)):
            for i in range(4):
                with yaw(i*90):
                    u,v=(w,d) if i%2==0 else (d,w)
                    for k in range(6):
                        x=u*(k/5-.5)
                        slab(x,0,v/2,.48,h,.67,red,W)
                        slab(x,h-.83,v/2,.9,.49,1.21,br,M)
                        if i and j and k<5:window(x+u*.1,1,v/2,1.38,4.41)
                    slab(0,h-.31,v/2,u+1,.47,1.31,ox,W)
                    if j:
                        slab(0,.24,v/2,u+.8,.45,1.38,ox,W)
                        slab(0,.69,v/2,u+1,.16,1.49,sn,N)
    for s in pm:
        pennant(-15+5*s,46,-31.17,2.08,7.7,red)
        pennant(31+5*s,46,-36.11,1.72,4.82,red)
        for j in range(3):
            lamp(-15+s*9,47,-45+j*5,.84)
    for x in (-48,-32):
        for z in (-23,-39):
            for s in pm:
                slab(x,45,z+s*1.61,.42,2.21,.49,red,W,True)
                slab(x,47.22,z+s*1.61,.56,.19,.56,sn,N)
    # Split logs, abandoned bowl and a low wall around the high ledge
    for i in range(3):
        for j in range(4-i):rod((-57,45.25+i*.48,-26+j*.56+i*.28),(-54,45.25+i*.48,-26+j*.56+i*.28),.29,wood,W,n=8)
    col((-55.5,45.73,-25.16),(3,1.45,2.21))
    for x,z,w in ((-10,-52,37),(26,-52,33),(-54,-20,10),(-54,-42,10)):
        slab(x,45,z,w,1.16,.74,rock,S,True)
        slab(x,46.16,z,w+.21,.16,.89,sn,N)

def sheets():
    from PIL import ImageDraw,ImageFont
    def font(size):
        try:return ImageFont.load_default(size=size)
        except TypeError:return ImageFont.load_default()
    label={'college':'THE LECTERN','order':'THE QUIET ORDER','evening':'THE EVENING TERRACES','college_dais':'ARRIVAL DAIS'}
    def tile(im,name,key,x,y,w,h):
        with Image.open(os.path.join(out,'qb_'+name+'_'+key+'.png')) as src:
            im.paste(src.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y))
    for nm in label:
        for suffix in ('','_night'):
            rows=1 if nm=='college_dais' else 3
            cols=2 if rows==1 else 3
            im=Image.new('RGB',(cols*368+8,rows*308+40),'#151a25')
            draw=ImageDraw.Draw(im)
            draw.text((10,9),label[nm]+'    /    '+('NIGHT' if suffix else 'DAY'),fill='#edd29a',font=font(16))
            for i,v in enumerate(list(views(nm))[::2]):
                x=8+(i%cols)*368;y=36+(i//cols)*308
                tile(im,nm,v+suffix,x,y,360,281)
                draw.text((x,y+284),dict(hero='Arrival dais' if nm=='college_dais' else '300 m',far5000='5 km  /  far mesh',view='Reveal',entry='Arrival').get(v,v.title()),fill='#e5eaf1',font=font(14))
            im.save(os.path.join(out,nm+suffix+'_sheet.png'))
    im=Image.new('RGB',(1440,790),'#121823')
    draw=ImageDraw.Draw(im)
    for j,(nm,suf) in enumerate((('college',''),('evening','_night'),('order',''))):
        x=8+478*j
        draw.text((x+3,12),label[nm],fill='#f4cf90',font=font(18))
        for k,shot in enumerate(('hero','view')):
            tile(im,nm,shot+suf,x,40+374*k,468,365)
    im.save(os.path.join(out,'Quarters.png'))


build()



if '--sheets' in args:sheets()





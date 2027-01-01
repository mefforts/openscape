"""First Lamp | background Blender. Build all, or -- --draft --views=study
--check just audits, --review uses existing exports, --views=all for the plates.
Coordinates throughout are metres in game space. No generated dependencies."""
import sys,os,math,runpy
from math import sin,cos,tan,pi,radians as rad,degrees as deg,sqrt,atan2
from contextlib import nullcontext
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.path.join(ROOT,'tools'))
import bpy,mathutils
from kit import B,rot,norm,np,GAME
from PIL import Image
A=np.array
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='--draft' in args
S='marble';M='brushed';P='paint';G='gold';T='flagstone'
iv='fff1d5'; cool='b7d7d4';jade='168c88';sea='115364';pitch='182c40'
deep='193948';gold='efae4a';bronze='995029';sun='ffdd83';ice='59fff0'
white='fffad6';hot='ff932b';earth='693337';sides=(-1,1);O=(0,0,0)
def at(*a,**kw):return b.at(*a,**kw)
def yaw(d,p=O):return at(p,(0,d,0))
def pt(d,r,y=0):return (r*sin(rad(d)),y,r*cos(rad(d)))
def box(p,s,c,l=M,v=0,e=0,col=False,t=1):
    b.box(p,s,l,c,v,emit=e,taper=t)
    if col and not far:b.colbox(p,s)
def rod(a,z,r,c,l=M,t=None,n=8,e=0,cap=True):
    b.cyl(a,z,r,t,l,c,n,False,emit=e,cap=cap)
def disc(x,y,z,r,d,c,l=M,n=12,e=0):rod((x,y,z-d/2),(x,y,z+d/2),r,c,l,n=n,e=e)
def turn(pr,c,l=M,n=24,e=0,cap=False,p=O):
    b.lathe(pr,l,c,n,p,False,emit=e,cap=cap)
def beam(a,z,w,h,c,l=M,e=0,col=False,v=0):
    a=A(a);z=A(z);u=z-a
    with at((a+z)/2,(-deg(atan2(u[1],math.hypot(u[0],u[2]))),deg(atan2(u[0],u[2])),0)):
        box(O,(w,h,np.linalg.norm(u)),c,l,v,e,col)
def tube(seq,c,l=M,n=8,e=0,cap=True,sq=1,sm=False):
    b.loft([(p[:3],p[3],p[-1]) for p in seq],l,c,n,sm,emit=e,cap=cap,sq=sq)
    # Resolve winding from the first span for curves bending through >90 degrees
    d=b.cur['s'][-1];q=d['p'][:2*n]
    ori=(b.M@np.r_[.5*(A(seq[0][:3])+seq[1][:3]),1])[:3]
    if (np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])*(q.mean(1)-ori)).sum()<0:
        for k,x in d.items():
            m=2*n*(len(seq)-1);y=x.copy();y[:m]=x[:m,::-1]
            if k=='n' and not sm:y[:m]*=-1
            d[k]=y
def egg(p,s,c,l=S,n=10,e=0,sq=1):
    x,y,z=p;w,h,d=s
    tube([(x,y+h*i,z,w*j,d*j) for i,j in [(-1,.36),(-.65,.8),(.02,1),(.68,.76),(1,.32)]],c,l,n,e,sq=sq)
def strip(a,z,c,l=M,e=0,flip=False):
    # Corresponding longitudinal polylines
    q=np.stack([a[:-1],z[:-1],z[1:],a[1:]],1)
    q=q[:,[0,1,2,0,2,3]].reshape(-1,3,3)
    b.tri(q[:,::-1] if flip else q,None,None,l,c,emit=e)
def band(r,w,h,c,l=M,n=32,e=0,y=0,start=0,arc=360,be=0):
    a=w/2;d=h/2
    P=[(a,-d),(a,d),(-a,d),(-a,-d)] if not be else [(a,-d+be),(a,d-be),(a-be,d),(-a+be,d),(-a,d-be),(-a,-d+be),(-a+be,-d),(a-be,-d)]
    lines=[[pt(start+i*arc/n,r+x,y+z) for i in range(n+1)] for x,z in P]
    for i,u in enumerate(lines):strip(lines[i-1],u,c,l,e,True)
    if arc<360:
        for j in [0,-1]:
            v=[u[j] for u in lines];b.poly(v,[list(range(len(P)))[::-1 if j else 1]],l,c,emit=e,orient=False)
def diamond(x,y,z,w,h,d,c,l=M,e=0):
    with at((x,y,z)):b.extr([(-w,0),(0,h),(w,0),(0,-h)],d,l,c,emit=e)
def hull(points):
    if far:return
    Q=A(points)@b.M[:3,:3].T+b.M[:3,3]
    b.col.append(Q[[[0,1,2],[0,2,3],[4,6,5],[4,7,6]]+
        [[i,(i+1)%4,(i+1)%4+4] for i in range(4)]+[[i,(i+1)%4+4,i+4] for i in range(4)]])
def cylcol(pr,n=10):
    if far:return
    for (r,y),(R,Y) in zip(pr,pr[1:]):
        for i in range(n//2):
            hull([v for w,h in [(r,y),(R,Y)] for v in [(0,h,0),pt(720*i/n,w,h),pt((720*i+360)/n,w,h),pt(720*(i+1)/n,w,h)]])
def lip(r,w,h,c,l=M,n=24,e=0,y=0):
    # Omit buried back of a moulding
    turn([(r-w*.62,y-h*.5),(r+w*.5,y-h*.43),(r+w*.5,y+h*.38),(r-w*.62,y+h*.5)],c,l,n,e)
# Eight meridian shutters. The long edges lie in the common radial planes
# in the shut pose. Gold backing on -Z takes the light from the orbit.
OPEN=82; H=254; HR=36; FIRE=349
meridian=[(0,36),(16,54),(40,73),(68,82),(94,84),(116,80),(139,71),(159,56),(176,36),(190,17),(205,0)]
def shutter():
    lines=[meridian[i] for i in (0,2,4,6,8,10)] if far else meridian
    def curve(u,d,sign=1,start=0,end=None):
        return [(sign*u*r*tan(pi/8),y,r-HR+d*min(1,r/28,y/10+.25)) for y,r in lines[start:end]]
    with at(r=(OPEN,0,0)):
        for j in sides:
            # tangent in x crossed with increasing height points out
            profile=[(0,6,iv),(.72,4,gold),(.91,2,sea),(1,0,bronze),(.90,-2,gold),(0,-1,sun)] if far else [
                (0,7,gold),(.07,6.9,sea),(.14,6,iv),(.66,4.5,iv),(.79,3.5,cool),(.82,3,sea),
                (.87,2.85,gold),(.97,2,sun),(1,0,bronze),(.94,-2,gold),(.88,-3,sun),(.7,-2.7,gold),(.35,-2.4,sun),(.06,-2,gold),(0,-3,bronze)]
            for (u,d,c),(v,f,_) in zip(profile,profile[1:]):
                strip(curve(u,d,j),curve(v,f,j),c,S if c in (iv,cool) else M,e=(.72 if far and c==gold else .24 if far and c==sun else 0),flip=j<0)
            if far:continue
            for u,d,c,w,e,st,en in [(.89,3,gold,.94,0,1,-1),(.85,3.35,ice,.61,1.6,2,-2),(.09,6.7,sun,.65,.6,1,-1),(.85,-3,sun,.68,1,1,-1),]:
                path=curve(u,d,j,st,en)
                tube([(*p,w*(.34 if i in (0,len(path)-1) else 1)) for i,p in enumerate(path)],c,M,4,e,cap=False)
            for i in (2,5,7):
                x,y,z=curve(.78,4,j)[i]
                with at((x,y,z),(deg(atan2(lines[i+1][1]-lines[i-1][1],lines[i+1][0]-lines[i-1][0])),0,0)):
                    diamond(0,0,0,1.7,3.8,1.5,gold)
        if far:
            disc(0,91,54.2,10,5,ice,P,7,1.12)
            return
        # dawn reflected in a needle compass
        start=len(b.cur["s"])
        with at((0,91,52)):
            diamond(0,0,0,19,43,7,sea)
            diamond(0,0,3,14,38,3,gold)
            diamond(0,0,4,9,32,3,pitch)
            disc(0,0,5,14,4,gold,n=20)
            disc(0,0,7,11.6,2,sea,n=20)
            disc(0,0,8,8,2,ice,P,16,1.15)
            for a in range(0,360,45):
                with at(r=(0,0,a)):diamond(0,15,6,2.3,7 if a%90 else 11,2.7,sun)
        for q in b.cur["s"][start:]:
            # bend the repoussé with the shell, update flat normals
            uv=q['p']@rot(OPEN)
            uv[:,:,2]+=np.interp(uv[:,:,1],*zip(*meridian))-84
            q['p']=uv@rot(OPEN).T
            u,v,w=q['p'].transpose(1,0,2)
            q['n']=np.repeat(norm(np.cross(v-u,w-u))[:,None],3,axis=1)
        for s in sides:
            for i in (3,5,7):
                x,y,z=curve(.5,-3,s)[i]
                ang=deg(atan2(lines[i+1][1]-lines[i-1][1],lines[i+1][0]-lines[i-1][0]))
                with at((x,y,z),(ang,0,0)):
                    diamond(0,0,0,2.6,6.7,1.6,bronze)
        rod((-11,0,0),(11,0,0),5.2,deep,n=12)
        for j in sides:rod((9*j,0,0),(12.2*j,0,0),5.8,gold,n=10)
        for i in (2,4,6,8):
            r=lines[i][1];y=lines[i][0]
            with at((0,y,r-HR-3),(deg(atan2(lines[i+1][1]-lines[i-1][1],lines[i+1][0]-lines[i-1][0])),0,0)):
                diamond(0,0,0,5,12,2,bronze)
                diamond(0,0,-1,3.5,9,1.5,white,P,1.2)

orbits=[(68,90,0),(54,62,56),(39,58,-11)]
def orbit(idx):
    r,tilt,az=orbits[idx]
    with at(r=(tilt,az,0)):
        if far:
            band(r,5.4,5,[gold,"2bbdbc",gold][idx],M,28,.39)
            for d in range(0,360,90):
                with yaw(d):rod((0,0,r),(0,0,r+7),4,sun,t=.3,n=4,cap=False)
            return
        # Sea glass between parallel meridians. Inlaid islands against the enamel
        band(r,4.2,3.6,[jade,'2ddddd','ff9246'][idx],P,52,.64)
        for s in sides:band(r,5.54,1.25,gold,M,52,.18,s*2.14)
        for i in range(12):
            with yaw(i*30):
                band(r,3.49,5.97,['52ebff','47fff2','ffa71b'][idx],P,4,1.06,0,4,10)
                band(r,3.63,5.86,sea,M,3,.21,0,-14,11)
                # ragged coast in bas relief 
                with yaw(-8):
                    with at((0,2.96,r),(90,0,0),k=(r/56,1,1)):
                        b.extr([(-3,-.44),(-1,1.32),(.8,.86),(2.6,.04),(.4,-1.44),(-.6,-1.23)],.92,M,sun)
                        diamond(3,1,0,.64,.66,1.07,gold)
                box((0,0,r),(2.75,6.7,6.7),bronze)
                diamond(0,0,r+3.4,2,3.6,1.4,sun,M,.55)
                if i%3==0:
                    rod((0,0,r+2),(0,0,r+8),4,gold,t=.32,n=6)
                    disc(0,0,r+3.3,2.2,2,white,P,8,1.6)
def heart():
    # Offset, twisted brilliant-cut levels with a rising tongue
    n=8 if far else 16
    q=[(0,-29,1),(-2,-21,14),(0,-12,21),(1,-3,22),(0,8,16),(-3,17,9),(1,23,4),(5,30,.21)]
    C=[hot,'ffbf36','fff3a3','fffde3','ffeb69','ffb822','ff6726']
    V=[[A(pt(360*j/n+i*13,r,y))+[x,0,0] for j in range(n)] for i,(x,y,r) in enumerate(q)]
    for i in range(7):
        for j in range(n):
            k=(j+1)%n
            b.poly([V[i][j],V[i][k],V[i+1][k],V[i+1][j]],[(0,1,2,3)],P,C[i if j%3 else max(i-1,0)],emit=2.4 if i in (2,3,4) else 1.4,orient=False)
    if far:return
    for j in range(9):
        with yaw(j*40):
            h=21+6*sin(5*j)
            tube([(-8,-24,7,.55),(-4,-14,18,4),(3,-5,21,4.9),(7,6,18,3.5),(8,h,10,.17)],'ff7920' if j%2 else 'ffcc21',P,6,1.72)
            diamond(-4,10+sin(j*4)*7,20,1.6,5,2.4,white,P,2.4)
            diamond(1,17+cos(j*3)*6,19,.77,2,1.35,hot,P,1.8)


# Splines with horizontal cross sections keep the pointed ribs crisp.
def spine(path,c,l=S,n=8,e=0,col=False,phase=0):
    # (height, radius, tangent width, radial depth [,azimuth])
    V=[]
    for y,r,w,h,*a in path:
        m=rot(0,a[0] if a else 0)
        V.append([m@A([w*sin(rad(360*i/n+phase)),y,r+h*cos(rad(360*i/n+phase))]) for i in range(n)])
    for i in range(n):strip([q[i-1] for q in V],[q[i] for q in V],c,l,e)
    if col and not far:
        for u,v in zip(V,V[1:]):hull(u[::n//4]+v[::n//4])
    if not far:
        for j in [0,-1]:b.poly(V[j],[list(range(n))[::1 if j else -1]],l,c,emit=e,orient=False)
def shaft():
    # Pendulum and resonator
    if far:
        turn([(35,70),(27,91),(6,112)],sea,S,10)
        turn([(1,142),(13,176),(10,203),(32,239),(39,254)],gold,M,12)
        turn([(5,105),(3,158)],ice,P,6,1.1)
        turn([(37,248),(29,260),(1,269)],iv,S,12)
    else:
        pr=[(35,69),(35,76),(30,82),(28,91),(15,102),(6,112)]
        turn(pr,sea,S,40,cap=True);cylcol([pr[0],pr[2],pr[3],pr[5]],16)
        for y,r in [(73,36),(80,32.5),(90,29),(100,19),(108,11)]:
            lip(r,3,2.5,gold,M,20,y=y)
        turn([(10,106),(7,111),(3,117),(1.7,154)],ice,P,16,1.8)
        bulb=[(.3,139),(7,157),(13,172),(14,186),(11,202),(14,218),(27,234),(33,238),(34,246)]
        turn(bulb,gold,M,32,cap=True);cylcol(bulb[::2],12)
        turn([(9,165),(15,172),(15,186),(10,200)],sea,M,32)
        for y,r in [(157,8),(172,16),(186,16),(201,13),(220,18),(234,31)]:
            lip(r,2.4,2,sun,M,16,.24,y)
        for i in range(16):
            with yaw(i*22.5):
                diamond(0,179,15,1.9,8,1.6,ice,P,1.35)
                spine([(202,11,1,1),(225,20,3,2),(235,30,4,2)],iv,n=6)
        dome=[(31,235),(38,240),(38,244),(34,251),(36,256),(27,263),(11,267),(6,268),(1,269)]
        turn(dome,iv,S,40,cap=True);cylcol([dome[i] for i in (0,1,4,6,8)],16)
        for y,r,w,c,e in [(239,38,3,bronze,0),(244,38,2,gold,0),(248,36,2,sea,0),(253,34,2,ice,1),(262,29,2,gold,0),(267,14,3,sun,.6),(268,8,2,hot,1.7)]:
            lip(r,3,w,c,M,24,e,y)
        for i in range(8):
            with yaw(i*45):
                for s in sides:
                    with at((s*12.6,251,35)):
                        box((0,-3,-1),(4.6,13,12),gold,v=1.1)
                        rod((-3,3,1),(3,3,1),6,bronze,n=12)
                        rod((-3.4,3,1),(3.4,3,1),4.3,sun,n=10)
    # Five rising pairs like parted warp threads
    arch=[(72,31,13,10,0),(90,32,12,9,2),(109,40,10,8,8),(131,52,8,7,16),(157,57,7,6,24),(178,55,7.8,6,30),(200,46,9,7,34),(220,35,11,9,36),(240,28,14,10,36)]
    wing=[(88,31,7,8),(105,43,9,8),(120,58,8,9),(137,73,7,9),(157,85,6,7),(181,92,4,4),(203,95,.22,.35)]
    for i in range(5):
        with yaw(i*72):
            if far:
                spine([arch[k] for k in (0,2,4,6,8)],iv,n=5)
                spine([(80,33,4,4),(155,49,5,5,-24),(236,27,4,4,-36)],gold,M,4,.49)
                spine([wing[k] for k in (0,3,4,6)],gold,n=4)
                spine([(110,49,6,6,-6),(150,91,6,8,-8),(185,118,.4,.6,-10)],iv,n=4)
                continue
            spine(arch,iv,n=8,col=True)
            spine([(y,r+h-.5,w*.61,2,a) for y,r,w,h,a in arch],jade,M,5)
            spine([(y,r+h+1,w*.25,1.25,a) for y,r,w,h,a in arch],gold,M,4)
            spine([(y,r+h+2.1,.73,.59,a) for y,r,w,h,a in arch],white,P,5,1.32)
            spine([(y,r-h+.1,w*.4,1.8,a) for y,r,w,h,a in arch],gold,M,4)
            # counter-wound golden thread
            spine([(y,r-5,w*.4,3.4,-a) for y,r,w,h,a in arch],gold,M,4,col=True)
            spine([(y,r-2,w*.16,.91,-a) for y,r,w,h,a in arch],ice,P,4,1)
            spine(wing,iv,n=8,col=True)
            for sign in sides:
                spine([(y,r+sign*h,w*.37,min(w*.4,1.6)) for y,r,w,h in wing],gold,M,4,.32)
            for k in range(3):
                with yaw(-3-k*3.6):
                    spine([(99+k*9,39+k*9,4.2,4),(119+k*11,60+k*10,5,6),(139+k*12,86+k*9,3.3,6),(163+k*11,100+k*9,.2,.2)],cool if k==0 else iv,n=8,col=True)
                    spine([(119+k*11,65+k*10,2,2),(139+k*12,91+k*9,2,2),(163+k*11,100+k*9,.2,.34)],gold,M,6)
            # pendant bell between quills, tether through the eave
            rod((0,128,70),(0,98,70),.64,gold,n=6)
            turn([(6,93),(5.8,94),(4,96),(3,101),(1,103)],gold,M,14,cap=True,p=(0,0,70))
            turn([(5.8,94),(5,96)],sea,M,14,p=(0,0,70))
            diamond(0,91,70,1.7,4,2.5,ice,P,1.4)
            with yaw(36):
                diamond(0,218,45,7,18,5,bronze)
                diamond(0,218,48,5.7,15,3.8,gold)
                diamond(0,218,50,3,10,2,white,P,1.5)
# One chain, arclength parameterised, broken lower oval
def chain():
    def q(t):return A((t*104,-173*t+84*t*t,0))
    ts=np.linspace(0,1,500)
    length=np.r_[0,np.cumsum(np.linalg.norm(np.diff([q(t) for t in ts],axis=0),axis=1))]
    def p(s):return q(np.interp(s,length,ts))
    if far:
        tube([(*p(s),2.4) for s in range(0,121,15)],deep,M,5)
        return
    for i in range(12):
        s=10*i;t=np.interp(s,length,ts)
        with at(p(s),(0,0,deg(atan2(-173+168*t,104)))):
            with at(r=(90*(i%2)+12,0,0)):
                # capsule, rectangular cross-section with chamfered corners
                th=[(j*45,3) for j in range(5)]+[(180+j*45,-3) for j in range(5)]
                if i==11:th=th[2:]+th[:1]
                else:th=th+[th[0]]
                V=[[(dx+(4.28+d)*sin(rad(a)),(4.28+d)*cos(rad(a)),z) for a,dx in th] for d,z in [(1.1,.6),(.65,1.1),(-1.1,1),(-1.1,-.85),(.58,-1.1),(1.1,-.6)]]
                for j,c in enumerate([sea,bronze,deep,pitch,sea,'449083']):
                    strip(V[j-1],V[j],c,M)
                if i==11:
                    for k in (0,-1):
                        b.poly([u[k] for u in V],[list(range(6))[::1 if k else -1]],M,sun,orient=False)
    rod((0,-3,0),(0,3,0),2.65,gold,n=8)


def rail(a,z,n=5):
    a=A(a);z=A(z)
    for h,w,c in [(.16,.62,cool),(1.23,.39,gold)]:
        t=A([0,h,0]);beam(a+t,z+t,w,.28,c,S if h<1 else M)
    for i in range(n+1):
        p=a+(z-a)*i/n
        box(p+[0,.67,0],(.56 if i in (0,n) else .34,1.34,.46),iv,S,t=.75)
    with at((a+z)/2+[0,.66,0],(-deg(atan2((z-a)[1],math.hypot(*(z-a)[::2]))),deg(atan2((z-a)[0],(z-a)[2])),0)):
        b.colbox(O,(.52,1.34,np.linalg.norm(z-a)))
def stair(start,y,w=12):
    for i in range(20):
        h=(i+1)*.20
        z=start-.4*i
        u=[(-w/2,y+a,z+k) for a,k in [(h-.201,0),(h,0),(h,-.4)]]
        strip(u,[(w/2,p,q) for x,p,q in u],iv if i%5 else cool,T)
        if i%5==4:box((0,y+h-.04,start-.4*i),(w,.062,.06),gold)
    hull([(x,a+off,z) for a,z in [(y,start),(y+4,start-8)] for x,off in [(-w/2,0),(w/2,0),(w/2,-1),(-w/2,-1)]])
    for s in sides:
        rail((s*w*.5,y,start),(s*w*.5,y+4,start-8),3)
        with at((s*w/2,0,start),(0,90,0)):b.extr([(0,y), (8,y),(8,y+4.04)],.38,S,cool)
def harbour():
    if far:
        turn([(83,48),(108,57),(108,62),(38,70)],sea,S,20,cap=True)
        lip(107,3,4,gold,M,20,.17,60)
        turn([(74,63),(74,66),(47,66.1),(47,70)],iv,S,20)
    else:
        turn([(2,48),(75,48.1),(99,51),(107,56),(108,62)],sea,S,40,cap=True)
        cylcol([(76,48),(108,56),(108,62)],40)
        for r,y,c,e in [(102,53,gold,0),(107,56,deep,0),(108,59,jade,0),(108,61,iv,0),(106,58,ice,.8)]:
            lip(r,2.6,1.6,c,S if c==iv else M,40,e,y)
        for r,y in [(74,66),(47,70)]:
            turn([(r,y-4),(r,y)],cool,T,40,cap=True)
            cylcol([(r,y-4),(r,y)],40)
            band(r,.84,.65,gold,M,40,y=y-.42)
        for i in range(4):
            with yaw(45+90*i):
                disc(0,56,107,5,5,bronze,n=10)
                disc(0,56,110,3.5,3,gold,n=10)
    for i in range(5):
        with yaw(72*i):
            with at((0,0,88)):
                if far:
                    turn([(30,-40),(22,26),(33,62)],sea,S,10,cap=True)
                    box((0,1,43),(29,8,45),jade)
                    turn([(25,9),(24,14)],jade,M,10,.17)
                else:
                    pr=[(31,-40),(30,0),(27,9),(22,26),(22,38),(28,53),(32,59),(32,61.94)]
                    turn(pr,sea,S,16,cap=True);cylcol(pr[::2]+pr[-1:],16)
                    for r,y,c,h in [(28,5,jade,6),(27,10,bronze,2),(23,21,jade,3),(23,37,gold,2),(27,51,jade,3),(31,57,gold,2),(32,61,iv,2)]:
                        lip(r,2,h,c,S if c==iv else M,16,y=y)
                    for a in (-52,0,52):
                        with yaw(a):
                            spine([(3,27,4,4),(22,22,3,4),(37,21,3,4),(57,29,5,4)],jade,n=6,col=True)
                            diamond(0,30,25,2,9,2,gold)
                            diamond(0,30,26,1,6,1.2,ice,P,.86)
                    rail((-17,62,25),(0,62,31),6);rail((0,62,31),(17,62,25),6)
                    # sea stairs and pilot's landing
                    box((0,-4,51),(32,16,31),jade,T,col=True)
                    box((0,3.5,51),(32.4,1,31.4),cool,T,col=True)
                    box((0,2,34),(30,12,21),sea,S,col=True)
                    box((0,7.5,34),(30.6,1,21.3),iv,T,col=True)
                    stair(52.5,4,13)
                    for s in sides:
                        rail((s*15,4,66),(s*15,4,45),5)
                        rail((s*14,8,44),(s*14,8,25),4)
                        x=s*11
                        turn([(1.1,3.8),(.7,5.4),(1.2,5.6),(1.2,6)],bronze,M,8,cap=True,p=(x,0,62))
                        # salt rosettes clustered on stone, tassels of bladderwrack
                        for k in range(4):
                            x=s*(8+5*b.r.random());y=12+4*b.r.random()
                            radius=27-(y-9)*5/17
                            # face apothem for an octadecant of the pier
                            z=radius-abs(x)*.198912 if abs(x)<radius*.38268 else radius*1.17958-abs(x)*.66818
                            with at((x,y,z),(77,s*24,0),.4+b.r.random()):
                                turn([(1,-.5),(.62,.6),(.25,.41)],'e7b88e',S,5)
                        for k in range(6):
                            x=s*(8+k*3.1);z=sqrt(31**2-x**2)
                            y=56-b.r.uniform(5,20)
                            tube([(x,60,z-1,1.3),(x,54,z+1,.86),(x+1,y+3,z,.77),(x,y,z+.6,.12)],['32755c','739444','428770'][k%3],P,4,cap=False)
        # ship gate, along the chord between adjacent piers
        with yaw(72*i+36):
            with at((0,0,71.2)):
                for s in sides:
                    with at(k=(s,1,1)):
                        curve=[(30,18),(28,30),(22,39),(13,45),(0,47)]
                        if far:curve=curve[::2]
                        for (x,y),(u,v) in zip(curve,curve[1:]):
                            V=[(a,h,z) for z in (-15,15) for a,h in ((x,y),(u,v),(u,53),(x,53))]
                            b.poly(V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(3,2,6,7),(0,3,7,4)],S,jade)
                            if not far:
                                hull(V)
                                beam((x,y,15),(u,v,15),2.4,2.5,gold)
                                beam((x,y+3,15),(u,v+3,15),1.9,1.6,iv,S)
                if far:continue
                diamond(0,48,16,4,5,4,gold)
                diamond(0,48,18,2,3,2,ice,P,1)
            stair(82,62,14);stair(55,66,14)
            # Square off the last tread against the forty-sided terrace.
            for y,z in ((66,74),(70,47)):
                box((0,y-2.007,z-.52),(14,4,1.04),cool,T,col=True)
            with at((0,62,92),(90,0,0)):
                diamond(0,0,0,4,7,.083,gold)
                diamond(0,0,-.045,3.46,5.92,.048,jade)
                diamond(0,0,-.073,.83,3.33,.04,iv)
            for k in range(-2,2):rail(pt(k*10,106,62),pt((k+1)*10,106,62),4)
            for s in sides:
                for x in (9,):
                    box((x*s,62.04,94),(.48,.1,23),gold)
                    box((x*s,66.04,64),(.48,.1,18),gold)
                    for y,z in [(62,82),(66,55)]:
                        box((x*s,y+1,z),(2,2,2),deep,S,col=True,t=.82)
                        turn([(1.4,2),(.85,2.5),(.28,4.2)],sun,P,6,1.1,True,(x*s,y,z))
            diamond(0,57,109,5,5,3,gold)
            diamond(0,57,111,3,3,2,ice,P,1)



def sideshape(x,y,z,p,d,c,l=S,e=0):
    with at((x,y,z)):b.extr(p,d,l,c,emit=e)
def hoop(p,r,w,d,c=gold,n=16):
    with at(p,(90,0,0)):band(r,w,d,c,M,n)
def votive():
    with at((0,14,15.2)):
        turn([(.85,-1.8),(1.7,-1.2),(2.85,-.2),(3.1,.44)],bronze,M,12,cap=True)
        lip(3,.5,.76,gold,M,12,y=.4)
        turn([(1.4,.4),(2.1,2.6),(1.56,4.65)],'ffb922',P,10,1.7,True)
        for i in range(6):
            with yaw(60*i):
                rod((0,.53,1.96),(0,4.6,1.96),.15,bronze,n=4,cap=False)
        turn([(2.6,4.56),(2.6,5.08),(.71,6.13),(.24,7.05)],gold,M,10,cap=True)
        b.mark('warm',(0,2.3,17.8-15.2))
def simple_lord(k,skin,cloth,accent):
    spine([(0,-2,10,10),(13,-4,9,8),(26,-1,14,9),(31,1,7,6)],cloth,n=6)
    spine([(27,3,6,5),(35,5,9,8),(42 if k in 'abc' else 39,4,6,6)],skin,n=6)
    for s in sides:
        with at(k=(s,1,1)):
            tube([(5,4,-10,4),(6,4,8,5),(6,5,12,3)],skin,S,5,cap=False)
            tube([(10,27,0,6),(14,14,6,4),(2,12,15,3)],accent,M,5,cap=False)
            if k=='d':
                tube([(10,4,-4,3),(17,23,-7,8),(21,40,-8,.2)],cloth,S,4,cap=False)
            if k in 'bde':rod((5,35,5),(10 if k!='e' else 7,45,3),3,gold,t=.15,n=4,cap=False)
    if k=='a':disc(0,35,12,6,3,deep,n=6)
    if k=='b':rod((0,33,9),(0,30,17),4,skin,t=3,n=6)
    rod((0,12,15),(0,20,15),2.5,hot,P,1.6,5,1.8)
def lord(k):
    skin,cloth,accent,trim={
        'a':('c78139',sea,'276969',gold),
        'b':('bb9260','354839','72824a','edca75'),
        'c':('d56039','823935','ef8952','57c9be'),
        'd':('6b789c','292843','4b4269','ffc56a'),
        'e':('934939','332636','542e40','ffaa40')}[k]
    if far:return simple_lord(k,skin,cloth,accent)
    lower=skin if k in 'bc' else accent
    # Adjust the mass above the hips independently of the hands
    start=len(b.cur.get("s",[]))
    # folded legs. feet tucked under the seat, separate greaves and thigh plates
    for s in sides:
        with at(k=(s,1,1)):
            tube([(5,3.4,-15,2.6,3),(5,3.55,-9,3.9,3.55),(6,3.5,6,4.5,3.5),(6,4.4,10.9,3.3,3.2)],cloth,S,8,sq=.67)
            tube([(5,10,-7.3,4,4),(5.2,9,-2,5.1,5.4),(6,6.7,7,5,4.7),(6.6,5,11,4.6,3.8)],lower,S,8,sq=.7)
            with at((6.3,5,10),(14,-8,0)):
                tube([(0,0,-1,4.7,4.2),(0,0,1.4,4.94,4),(0,0,3,3.75,3.26),(0,0,3.6,1.7,1.6)],skin,S,8,sq=.62)
                disc(0,0,1.88,4.38,.72,trim,n=8)
                diamond(0,0,3.54,1.04,1.73,1.14,trim)
            rod((5,3.5,-11),(5,3.5,-9),3.65,trim,n=8)
    # leaning silhouette and wide shoulder line
    tube([(0,6,-5,9,7),(0,13,-4,10.1,7.7),(0,18,-3,9.4,7.8),(0,25,-.5,12.7,9),(0,29,1,11,7.5),(0,31,2,6,6)],cloth,S,12,sq=.8)
    tube([(0,13,-4,10.5,8),(0,14.5,-3.5,10.4,8.4)],trim,M,12,cap=False)
    tube([(0,21,-1,11.4,9),(0,25,0,13,9.5),(0,29,1,10.3,8),(0,31,2,6,6)],accent,S,12)
    diamond(0,24,9.43,3.65,5,1.55,trim)
    diamond(0,24,10.3,2.3,3.35,.66,cloth)
    for s in sides:
        with at(k=(s,1,1)):
            # shoulders, bent arms, gauntlets and cupped palms
            tube([(10.5,26,0,5.1),(13,21,1.4,4.65),(14,14,4.6,4),(13.2,13,7.2,3.4)],cloth,S,8)
            tube([(14,14,4,3.3),(12,13.5,7,4.18),(8.7,12,11.4,3.74),(6.4,12.2,13.5,2.85)],lower,S,8,sq=.8)
            rod((8.4,12,11.47),(7.1,12,12.88),4.11,trim,M,3.66,10)
            egg((11.9,25.6,.8),(6.6,6.1,6.5),accent,S,10,sq=.77)
            tube([(11.5,24,1,6.6,6.88),(11.5,25.1,1,7,7)],trim,M,10,cap=False)
            tube([(7.2,12.1,13,2.9,2.55),(4,11.7,14.7,3.5,2.2),(1.24,11.75,15.5,2.62,1.65)],skin,S,8)
            for i in range(3):
                tube([(4.4,10.5+i*1.21,16,1.04),(2.6,10.65+i*1.21,17.57,.83),(.32,11.2+i*1.18,17.2,.68)],skin,S,6)
            tube([(5.9,12.7,14.5,1.36),(4,14.2,15.6,1.08),(2.8,15,15,.72)],skin,S,6)
    lamp_start=len(b.cur["s"])
    votive()
    lamp_end=len(b.cur["s"])
    if k=='a':
        # broad brass diving hood with cross grille and two valved air tanks
        for s in sides:
            with at(k=(s,1,1)):
                turn([(2,10),(3,12),(3,28),(2,30)],bronze,M,10,cap=True,p=(6,0,-9))
                tube([(6,28,-9,1.3),(9,34,-7,1.55),(11,36,-1,1.34),(8,35,4,1.3)],pitch,M,8)
                for y in [14,25]:rod((6,y,-9),(6,y+1,-9),3.33,gold,n=8)
                rod((10,25,6),(10,28,6),2.03,gold,n=8)
                # salt-pitted shoulder plates, hose unions 
                disc(12,26,6.4,2.88,2.3,bronze)
                disc(12,26,7.55,2.28,1.23,gold)
                disc(12,26,8.15,1.16,.66,deep,n=8)
                for j in range(3):
                    x=5.34+j*1.77
                    with at((x,6.5+j*.4,12.72),(70,20,0)):
                        turn([(.78,-.5),(.53,.48),(.3,.32)],iv,S,6)
                tube([(13,20,4,.68),(10,18,7,.59),(7,18,8,.56),(6,21,8.4,.54),(7,25,7,.59)],bronze,M,6)
        with at((0,35.3,4.32),(20,0,0)):
            turn([(9,-7),(10.7,-5),(10.7,-4),(9,-3)],gold,M,16,cap=True)
            egg(O,(9.1,8.61,8.7),skin,M,16)
            for s in sides:
                rod((s*7.6,0,0),(s*9.52,0,0),3.55,bronze,n=12)
                rod((s*9.3,0,0),(s*10.4,0,0),2.75,gold,n=10)
            disc(0,.15,6.9,6.87,3,bronze,n=20)
            disc(0,.15,8.1,6.4,1.8,gold,n=20)
            disc(0,.15,9,5.4,.6,'103143',P,20)
            hoop((0,.15,9.25),5.48,.31,.3,ice)
            for i in range(10):
                with at((0,.15,9.15),(0,0,i*36)):disc(0,5.92,-.08,.37,.62,deep,n=6)
            for i in (-1,0,1):
                box((i*2.7,0,9.48),(.42,10.8-abs(i)*1.62,.51),bronze)
                box((0,.17+i*2.7,9.5),(10.8-abs(i)*1.62,.42,.51),gold)
            turn([(2.9,8),(2.8,9),(2,9.6)],gold,M,10,cap=True)
    elif k=='b':
        bark='73503a'
        with at((0,34.1,4),(19,0,0)):
            egg(O,(8.54,7.9,8.54),skin,S,12)
            tube([(0,-2,4,5.34,4.25),(0,-2.6,10,4.3,3.25),(0,-2.5,14,3.32,2.45)],'ead4a0',S,10,sq=.69)
            egg((0,-1.6,14),(3.4,2.14,1.67),deep,M,8)
            tube([(0,-4,4,4),(0,-6,8,3.67),(0,-5,13,2.2)],bark,S,8)
            for s in sides:
                with at(k=(s,1,1)):
                    tube([(5,3,0,3,3),(8,7,-2,3,2),(10,10,-4,.2,.2)],bark,S,8)
                    tube([(4,-2,4,1.36),(6,1,5.2,1.56),(6,5,4.1,1.26),(3,9,1,.25)],trim,M,7)
                    tube([(1.49,2.05,7.92,.44),(3.54,1.34,7.94,.62),(5.86,2.28,5.69,.35)],pitch,M,6)
                    tube([(1,3.19,7.78,.55),(3.7,2.82,7.64,.93),(6.4,3.36,5,.38)],iv,S,7)
                    for i in range(3):
                        tube([(4,1,5-i*3,2.3),(7,-3,6-i*3,2.74),(9,-7,5-i*3,2),(8,-11,6-i*3,.2)],bark if i%2 else skin,S,7)
            diamond(0,4,7.15,1.68,3.1,2.8,trim)
        for s in sides:
            with at(k=(s,1,1)):
                for i in range(3):
                    tube([(7+i,28,-3-i*2,1.4),(12+i,31,1-i*2,1.62),(16+i,27,4-i*2,1.3),(14+i,21,5-i*2,.92),(11+i,19,7-i*2,.17)],bark if i%2 else skin,S,6)
                for i in range(3):
                    tube([(12,28,-1,1),(16,31-i,1+i,1.64),(20,33-i*2,2+i,.17)],'98b958',S,5)
                # a root binds the foreleg and ends in shoots
                for i in range(2):
                    tube([(15,17-i,4,1.12),(14,15-i,10,1),(10,14-i,13,.73),(6,11-i,13,.13)],bark,S,6)
                    tube([(10,14,12,.48),(12,16,13,1.33),(12+i*2,18+i,12,.12)],'97bc61',S,5)
                for i in range(4):
                    rod((4+i*1.31,3.66,13),(4+i*1.31,2.47,14.5),.65,iv,S,.13,6)
    elif k=='c':
        with at((0,35,4),(20,0,0)):
            turn([(4,-8),(6,-6),(9,0),(8.6,4.7),(6.6,6.83),(6.4,8)],skin,S,16,cap=True)
            turn([(6.35,6.7),(7.5,7.6),(7.5,9),(5.6,9.2),(5.5,8.18)],accent,S,16,cap=False)
            lip(8.9,.85,1.25,trim,M,16,y=3)
            lip(7.46,.72,.65,gold,M,16,y=8)
            diamond(0,.5,8.82,1.3,3.31,2.13,accent,S)
            for s in sides:
                with at(k=(s,1,1)):
                    with yaw(25,(3.62,.05,7.77)):
                        disc(0,0,0,2.72,1,earth,S)
                        disc(0,0,.52,2.24,.67,accent,S)
                        tube([(-1.72,.1,1,.22),(0,-.53,1,.45),(1.84,.31,1,.18)],earth,S,6)
                    hoop((8.45,1,0),3.2,1.4,2,accent,12)
                    for i in range(3):
                        with yaw(45+30*i):diamond(0,5.01,8.27,1,1.25,1.04,iv)
            tube([(-3,8,7,.17),(-4,4,7.72,.23),(-2.5,3,8.9,.21),(-4,2.2,8.1,.2)],gold,M,5)
            box((0,-4.33,7.28),(3.5,.57,.5),earth)
        for s in sides:
            with at(k=(s,1,1)):
                hoop((13,26,6),3.7,.86,1.34,trim,14)
                disc(13,26,6.52,1.85,.9,skin,S,10)
                for i in range(3):
                    with at((13,26,7),(0,0,120*i)):diamond(0,2.36,0,.7,1,1,iv)
                disc(13,26,6.75,3.15,.89,earth,S,12)
                disc(13,26,7.3,2.57,.55,accent,S,12)
                diamond(13,26,7.7,.97,2,1,trim)
                for j in range(3):
                    with at((6.6,5,13.4),(0,0,j*120)):
                        diamond(0,2,.08,.54,.81,.85,iv)
                for j in range(2):
                    rod((10+j*1.7,13+j*.25,10-j*1.78),(10.5+j*1.7,13.08+j*.25,9.5-j*1.78),4.13,iv,S,n=10,cap=False)
        # repaired rim
        tube([(-4,30,10,.17),(-3,28,10.6,.21),(-5,26,8.92,.2),(-5.4,25,8.5,.21)],gold,M,6)
    elif k=='d':
        for s in sides:
            with at(k=(s,1,1)):
                for i in range(5):
                    x=21-i*2.26
                    tube([(6,17,-6,2.8,3.2),(x*.89,19+i*2,-7-i,3.5,3.4),(x+1,32+i,-7-i,3,2.3),(x+3,42-i*1.42,-5-i,.17,.17)],skin if i%2 else accent,S,6)
                    tube([(x*.89,19+i*2,-3-i,.94),(x+1,32+i,-4.91-i,.88),(x+3,42-i*1.42,-5-i,.18)],trim,M,4,cap=False)
                tube([(9,27,-5,4),(17,24,-2,4),(20,16,-4,2.8),(17,5,-7,.31)],skin,S,7)
                for i in range(3):
                    diamond(12+i*1.7,25.4-i,7-i,1.25,4.5,3.6,trim)
                    tube([(10,27,-2,2.1),(14+i*2.8,31,1,1.99),(15+i*3,34+i*2,-1,.13)],accent,S,6)
                    tube([(14,16,7,1.3),(13,16,11+i,.88),(9-i,14+i*.65,13+i,.12)],skin,S,5)
                for i in range(4):
                    tube([(12+i,24,-6-i,2.15),(14+i*1.2,32,-7-i,2.32),(17+i*1.6,42-i,-7-i,.12)],'ae7894',S,6)
                for j in range(3):
                    rod((2,10.5+j*1.23,17.7),(.23,11+j*1.14,18.4),.53,trim,M,.12,5)
        with at((0,33.5,4.84),(23,0,0)):
            egg(O,(7.41,7.3,7.67),cloth,S,12)
            for s in sides:
                with at(k=(s,1,1)):
                    tube([(4,2,0,4),(9,4,1,3.35),(12,8,1,2.45),(11,10,-1,1.64),(8,11.2,-2,.14)],trim,M,8)
                    with yaw(24,(3,-.2,6.12)):
                        sideshape(0,1,0,[(-3,-4),(5,-2),(8,4),(0,2)],2,skin)
                        tube([(-2,-.25,1.6,.53),(1,-.73,1.4,.62),(4,.35,1,.26)],gold,M,6)
                        tube([(-2,1.4,1,1.25),(3,2,1,1.24),(7,5,1,.25)],trim,M,6)
            tube([(0,2,6,2.4),(0,-2,9,2),(0,-6,8,.27)],gold,M,7)
            diamond(0,3,7,1.5,4,2.74,skin)
    elif k=='e':
        with at((0,33,4.25),(18,0,0)):
            egg(O,(8,7.8,7.75),cloth,S,12,sq=.67)
            turn([(7.66,2),(8,4),(8.3,6)],bronze,M,16,cap=True)
            for i in range(10):
                with yaw(i*36):
                    tube([(0,5,7.42,2.7),(0,7,7.65,2),(0,11 if i%2==0 else 9,8,.23)],trim,M,5)
                    diamond(0,5,8.21,.91,1.65,1.44,hot,P,.7)
            lip(8.3,1.4,1.5,trim,M,16,y=4)
            for s in sides:
                with at(k=(s,1,1)):
                    with yaw(24,(3.5,.5,6.63)):
                        tube([(-2.8,.6,1.3,.79),(.52,1,1,1.14),(4,1.64,1,.76)],skin,S,7)
                        tube([(-2.3,-.46,1,.28),(0,-.97,1,.35),(3,-.16,1,.2)],hot,P,6,.66)
                    for i in range(3):
                        x=.95+i*2.1
                        tube([(x,-2,6.7-i,1.63),(x,-5,8.8-i,1.45),(x*.8,-10+i,8.7,.42)],bronze if i%2 else skin,S,6)
                        rod((x,-5,10.2-i),(x*.85,-9+i,9.26-i*.19),.29,hot,P,n=4,e=.85)
            diamond(0,-.4,8,1.33,3.21,2.95,trim)
        for s in sides:
            with at(k=(s,1,1)):
                for i in range(3):
                    x=10+i*2.67
                    turn([(2,25),(2,32-i),(2.6,33-i),(2.6,34-i)],skin,S,8,cap=True,p=(x,0,-2.8))
                    rod((x,31-i,-2.8),(x,32-i,-2.8),2.5,gold,n=8,cap=False)
                    diamond(x,26,7-i*.7,.7,3,2.53,hot,P,.6)


        for s in sides:
            with at(k=(s,1,1)):
                for i in range(3):
                    rod((10+2.5*i,26,5.6-i*.3),(10+2.5*i,30-i,6-i*.38),1.46,bronze,n=6)
                    diamond(10+2.5*i,26,7.1-i*.37,.42,1.66,1.3,sun,P,1)
                for i in range(2):
                    tube([(14,16,7,1.3),(13,16,11+i,.82),(10-i,14+i,13+i,.16)],gold,M,6)
    # Shoulder breadth, folds of the robe and inclination vary by sitter
    sx,lean={'a':(1.07,0),'b':(.9,3),'c':(1.08,-1),'d':(.93,1.6),'e':(1.13,.6)}[k]
    for q in b.cur["s"][start:lamp_start]+b.cur["s"][lamp_end:]:
        u=q['p'];f=np.clip((u[:,:,1]-15)/9,0,1)
        u[:,:,0]*=1+(sx-1)*f
        u[:,:,2]+=lean*f
        u[:,:,1]=np.maximum(0,u[:,:,1])
        a,v,w=u.transpose(1,0,2)
        q['n']=np.repeat(norm(np.cross(v-a,w-a))[:,None],3,1)
limits=dict(base=(24000,1200),shaft=(14000,700),petal=(1800,120),heart=(1200,120),chain=(1600,100))
jobs=dict(base=harbour,shaft=shaft,petal=shutter,heart=heart,chain=chain)
for i,a in enumerate('abc'):
    jobs['ring_'+a]=lambda i=i:orbit(i)
    limits['ring_'+a]=(3000,260)
for a in 'abcde':
    jobs['statue_'+a]=lambda a=a:lord(a)
    limits['statue_'+a]=(4500,300)
from mathutils.bvhtree import BVHTree
def islands(name):
    if name in ('heart','chain'):return
    # components of all connected or intersecting shells (allow a 3 cm joint)
    values=[d['p'] for d in b.k['s'] if len(d['p'])]
    C=np.cumsum([len(v) for v in values])
    owner=np.repeat(np.arange(len(C)),[len(v) for v in values])
    V=np.concatenate(values).reshape(-1,3)
    tree=BVHTree.FromPolygons(V.tolist(),np.arange(len(V)).reshape(-1,3).tolist(),all_triangles=True,epsilon=.03)
    pairs=tree.overlap(tree)
    adj=[set() for _ in C]
    for i,j in pairs:
        a=owner[i];z=owner[j]
        if a!=z:adj[a].add(z);adj[z].add(a)
    groups=[];todo=set(range(len(adj)))
    while todo:
        comp=set();front=[todo.pop()]
        while front:
            u=front.pop();comp.add(u)
            for k in adj[u]&todo:todo.remove(k);front.append(k)
        P=np.concatenate([values[j] for j in comp]).reshape(-1,3)
        groups.append((len(P)//3,P.min(0),P.max(0)))
    print('GROUPS',name,len(groups))
    for count,m,n in sorted(groups,reverse=True,key=lambda x:x[0])[:16]:
        print(count,'center',((m+n)/2).round(1),'box',(n-m).round(1))


def build():
    global b,far
    for name,fn in jobs.items():
        if any(s.startswith('--only=') and name not in s[7:].split(',') for s in args):continue
        b=B(321)
        for far in (False,True):
            with b.far() if far else nullcontext():fn()
        counts=[]
        for data in (b.k,b.farv):
            for d in data['s']:
                a,v,w=d['p'].transpose(1,0,2)
                use=np.linalg.norm(np.cross(v-a,w-a),axis=1)>1e-6
                if not use.all():
                    for key in d:d[key]=d[key][use]
            p=np.concatenate([d['p'] for d in data['s']])
            if data is b.k:bounds=p.min((0,1)).round(2),p.max((0,1)).round(2)
            assert np.isfinite(p).all()
            counts.append(len(p))
        assert all(len(c)==12 for c in b.col)
        ok=all(x<=y for x,y in zip(counts,limits[name]))
        print('AUDIT',name,counts,len(b.col),*bounds,'OK' if ok else 'OVER',flush=True)
        if '--islands' in args:islands(name)
        if '--check' in args:continue
        if not draft:assert ok
        b.save('fl1_'+name,0 if draft else dict(base=14,shaft=17,petal=11,chain=3).get(name,5),20,ground=name.startswith('statue'))
if __name__=='__main__' and '--review' not in args:build()


def picture(views):
    argv=sys.argv;sys.argv=['preview.py','--']
    prev=runpy.run_path(os.path.join(ROOT,'tools','preview.py'));sys.argv=argv
    sc=bpy.context.scene;sc.cycles.samples=3 if draft else 5
    sc.cycles.max_bounces=2;sc.render.threads_mode='AUTO'
    sc.view_settings.look='AgX - Medium High Contrast'
    for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
    def link(n,data):
        ob=bpy.data.objects.new(n,data);sc.collection.objects.link(ob);return ob
    cam=bpy.data.cameras.new('glass');co=link('Camera',cam);sc.camera=co;cam.clip_end=60000;cam.clip_start=.15
    def xyz(p):return mathutils.Vector((p[0],-p[2],p[1]))
    oblist=[]
    for key in jobs:
        path=os.path.join(GAME,'models','fl1_'+key+'.glb')
        if not os.path.isfile(path):continue
        bpy.ops.import_scene.gltf(filepath=path)
        for src in list(bpy.context.selected_objects):
            lod=src.name.split('.')[0];src.hide_render=True
            if lod not in ('mesh','far'):continue
            prev['opt'].update(_col=src.data.color_attributes[0].name,_uv=src.data.uv_layers[1].name)
            mat=prev['material'](key);src.material_slots[0].material=mat
            tree=mat.node_tree;N=tree.nodes.new;L=tree.links.new
            bs=tree.nodes['Principled BSDF'];bs.inputs['Roughness'].default_value=.42
            sep=next(n for n in tree.nodes if n.bl_idname=='ShaderNodeSeparateXYZ')
            metal=N('ShaderNodeMath');metal.operation='COMPARE';metal.inputs[1].default_value=21;metal.inputs[2].default_value=.1
            L(sep.outputs[0],metal.inputs[0]);mul=N('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=.42;L(metal.outputs[0],mul.inputs[0]);L(mul.outputs[0],bs.inputs['Metallic'])
            # preview as single sided geometry
            trans=N('ShaderNodeBsdfTransparent');geo=N('ShaderNodeNewGeometry');mix=N('ShaderNodeMixShader')
            L(geo.outputs['Backfacing'],mix.inputs[0]);L(bs.outputs[0],mix.inputs[1]);L(trans.outputs[0],mix.inputs[2]);L(mix.outputs[0],tree.nodes['Material Output'].inputs[0])
            instances=[(O,0)]
            if key=='petal':instances=[(pt(i*45,HR,H),i*45) for i in range(8)]
            if key=='chain':instances=[(pt(45+i*90,111,56),-45+i*90) for i in range(4)]
            if key.startswith('statue'):
                d=72*'abcde'.index(key[-1]);instances=[(pt(d,88,62),d)]
            if key.startswith('ring') or key=='heart':instances=[((0,FIRE,0),0)]
            for p,d in instances:
                ob=link('lamp_'+key,src.data)
                oblist.append((key,ob,lod,p,d))
    # sea and sky
    bpy.ops.mesh.primitive_plane_add(size=64000);seaob=bpy.context.object
    water=bpy.data.materials.new('channel');water.use_nodes=True;seaob.data.materials.append(water)
    tree=water.node_tree;N=tree.nodes.new;L=tree.links.new
    bs=tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.009,.112,.146,1);bs.inputs['Roughness'].default_value=.24;bs.inputs['Metallic'].default_value=.31
    tc=N('ShaderNodeTexCoord');noise=N('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.18
    L(tc.outputs['Object'],noise.inputs['Vector']);bump=N('ShaderNodeBump');L(noise.outputs[0],bump.inputs['Height']);bump.inputs['Strength'].default_value=.35;bump.inputs['Distance'].default_value=.3;L(bump.outputs[0],bs.inputs['Normal'])
    sky=bpy.data.worlds.new('Sky');sky.use_nodes=True;sc.world=sky
    tree=sky.node_tree;N=tree.nodes.new;L=tree.links.new
    tc=N('ShaderNodeTexCoord');sep=N('ShaderNodeSeparateXYZ');L(tc.outputs['Normal'],sep.inputs[0])
    scale=N('ShaderNodeMath');scale.operation='MULTIPLY';L(sep.outputs[2],scale.inputs[0])
    ramp=N('ShaderNodeValToRGB');L(scale.outputs[0],ramp.inputs[0]);L(ramp.outputs[0],tree.nodes['Background'].inputs[0])
    path=N('ShaderNodeLightPath');fac=N('ShaderNodeMixRGB');L(path.outputs['Is Camera Ray'],fac.inputs[0]);L(ramp.outputs[0],fac.inputs[2]);L(fac.outputs[0],tree.nodes['Background'].inputs[0])
    sunlamp=bpy.data.lights.new('sun','SUN');lo=link('sun',sunlamp);sunlamp.angle=.055
    sun2=bpy.data.lights.new('rim','SUN');rim=link('rim',sun2);sun2.angle=.14
    fire=bpy.data.lights.new('spill','POINT');fire.color=(1,.52,.17);fire.shadow_soft_size=27
    link('light from the heart',fire).location=xyz((0,FIRE,0))
    if not draft or '--bloom' in args:
        nt=bpy.data.node_groups.new('Lens','CompositorNodeTree');sc.compositing_node_group=nt
        nt.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
        src=nt.nodes.new('CompositorNodeRLayers');gl=nt.nodes.new('CompositorNodeGlare');gl.inputs['Type'].default_value='Fog Glow';gl.inputs['Quality'].default_value='High'
        gl.inputs['Threshold'].default_value=1.68;gl.inputs['Strength'].default_value=.66;gl.inputs['Size'].default_value=.57
        out=nt.nodes.new('NodeGroupOutput');nt.links.new(src.outputs[0],gl.inputs[0]);nt.links.new(gl.outputs[0],out.inputs[0])
    figure=[]
    def sphere(p,s,c):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,location=xyz(p))
        f=bpy.context.object;f.scale=(s[0],s[2],s[1]);figure.append(f)
        m=bpy.data.materials.new('pilgrim');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1)
        f.data.materials.append(m)
    for side in sides:
        sphere((side*.14,.42,0),(.089,.42,.11),(.01,.03,.05))
        sphere((side*.26,1.06,0),(.09,.35,.09),(.02,.06,.08))
    sphere((0,1.06,0),(.255,.47,.19),(.073,.12,.16))
    sphere((0,1.594,0),(.176,.206,.18),(.65,.104,.01))
    sphere((0,1.39,0),(.31,.112,.23),(.91,.34,.02))
    sphere((0,1,.164),(.293,.43,.098),(.65,.055,.01))
    for s in sides:
        sphere((s*.14,.058,-.04),(.101,.064,.185),(.012,.017,.025))
    for f in figure:f.location+=xyz(pt(36,99,62));f.rotation_euler.z=rad(36)
    for view in views:
        low=view.startswith('8km') or view=='far'
        night='night' in view;fold=view=='folded';stat=view.startswith('statue');land=view=='landing'
        for key,ob,lod,p,d in oblist:
            ob.hide_render=(lod=='far')!=low
            ob.location=xyz(p);ob.rotation_euler=(rad(-OPEN if fold and key=='petal' else 0),0,rad(d))
        for f in figure:f.hide_render=not land
        az=20;dist=2500;alt=1.8;aim=(0,206,0);span=544;aspect=1
        if low:dist=8000;az=30;span=786
        if fold:alt=170;dist=940;az=25;span=542
        if view=='flight':alt=525;dist=545;az=-24;span=603;aim=(0,234,0)
        if view=='crown':alt=411;dist=310;az=17;span=219;aim=(0,340,0)
        if view=='body':alt=121;dist=380;az=25;span=302;aim=(0,150,0)
        if view=='harbor':alt=12;dist=218;az=8;span=116;aim=(0,21,108);aspect=1.4
        if view=='dial':alt=397;dist=121;az=0;span=90;aim=(0,391,0);aspect=1.4
        if view=='quay':alt=31;dist=272;az=26;span=252;aim=(0,53,0);aspect=1.34
        if stat:
            az='abcde'.index(view[-1])*72;alt=85;dist=81
            aim=pt(az,91,84.7);span=62 if view.endswith("d") else 56.5;aspect=1
        if land:
            az=36;alt=63.24;dist=105.2;aim=pt(36,46,95);span=140;aspect=.74
        eye=pt(az,dist,alt)
        if stat:eye=A(pt(az,88))+pt(az+[19,-25,17,21,-19]["abcde".index(view[-1])],dist,alt)
        co.location=xyz(eye);axis=xyz(aim)-co.location;co.rotation_euler=axis.to_track_quat('-Z','Y').to_euler()
        cam.lens=36*axis.length/span
        lo.rotation_euler=(rad(52),0,rad(az-42));rim.rotation_euler=(rad(67),0,rad(az+137))
        sunlamp.energy=.81 if night else 4.4;sunlamp.color=(.38,.65,1) if night else (1,.88,.68)
        sun2.energy=.65 if night else 2.3;sun2.color=(.41,.78,1)
        fire.energy=0 if fold else 106000 if night else 36000
        if not draft or '--bloom' in args:
            gl.inputs['Threshold'].default_value=1.11 if night else 1.95
            gl.inputs['Strength'].default_value=1.21 if night else .30
        scale.inputs[1].default_value=-1.10*axis.length/span
        ramp.color_ramp.interpolation="EASE"
        fac.inputs[1].default_value=(.013,.039,.103,1) if night else (.34,.48,.7,1)
        for el,col in zip(ramp.color_ramp.elements,[(.045,.116,.187,1),(.003,.006,.032,1)] if night else [(.89,1.27,1.46,1),(.048,.212,.53,1)]):el.color=col
        h=(448 if draft else 872 if stat else 1100 if view in ("2.5km","2.5km_night","flight") else 948)
        sc.render.resolution_x=int(h*aspect);sc.render.resolution_y=h
        sc.render.filepath=os.path.join(ROOT,'studies' if draft else 'pictures',view+'.png')
        bpy.ops.render.render(write_still=True)
for flag in args:
    if flag.startswith('--views='):
        v=flag.split('=')[1]
        picture((['2.5km','8km','2.5km_night','8km_night','landing','folded','flight','crown','quay','harbor']+['statue_'+a for a in 'abcde']) if v=='all' else v.split(','))


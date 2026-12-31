"""Frost, noon and deep water. Run in Blender with -- block|study|proof|count|build|tour|far|audit|sweep [icehall sundial glasshouse]."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import DEEPS as D
from DEEPS import B,hexc,norm,L,Vector,BVHTree,bpy,np,box,block,rod,turn,tube,face,arc,band,rim,disc,count,sides,mode,args,out,tau
from math import sin,cos,pi,tan,atan2,degrees,radians,sqrt
names=['icehall','sundial','glasshouse']
D.names=names
def plan():
    x,z=0,4
    for j,(w,d,h,dx) in enumerate([
          [(14,13,18,11),(17,12,14,-12),(15,13,23,11),(18,12,16,-11),(21,21,27,0)],
          [(16,12,25,-11),(19,12,20,-12),(14,14,33,-11),(18,12,28,-11),(21,21,36,0)],
          [(16,12,15,11),(15,14,18,13),(19,12,15,-13),(15,13,20,-11),(21,21,28,0)]][t]):
        yield j,x,z-d,w,d,h,dx
        x+=dx;z-=2*d+10
D.plan=plan
def palette(i):
    global t,wall,wc,skin,metal,trim,deep,hot,light,base
    D.t=t=i
    wall,wc,skin,metal,trim,deep,hot,light,base=[
      ('marble','245599','planks','a4493c','d79452','202542','df8438','64c6ca','5786a9'),
      ('castle','ad6442','brushed','bd6035','dfac53','16306b','dfc581','4298c7','a77053'),
      ('marble','135659','brushed','986535','dbad63','162236','dba2c3','ab68df','36635e')][i]
    D.hot,D.metal,D.skin=hot,metal,skin
def reset(f=False):
    global b,far
    D.b=b=B(124+t)
    D.far=far=f
def outline(j,w,d):
    if j==4 or t==2 or (t==1 and j==2):
        n=16 if j==4 else (12 if t==1 else [10,10,12,8][j])
        return np.array([(w*sin(a)/cos(pi/n),-d*cos(a)/cos(pi/n)) for a in (np.arange(n)*2-1)*pi/n])
    if t==1:
        c=[1,5,0,3][j]
        return np.array([(-w+c,-d),(w-c,-d),(w,-d+c),(w,d-c),(w-c,d),(-w+c,d),(-w,d-c),(-w,-d+c)],float)
    a=[6,11,7,9][j];k=(-1)**j
    return np.array([(-a,-d),(a,-d),(w-2,-d+4),(w,2*k),(w-3,d-4),(a,d),(-a,d),(-w+1,d-5),(-w,-3*k),(-w+4,-d+3)],float)
def span(p,q,y=0):
    u,v=(p+q)*.5
    return b.at((u,y,v),(0,degrees(atan2(p[1]-q[1],q[0]-p[0])),0))
def wallpart(a,z,h):
    if z-a>.001:block(((a+z)*.5,h/2,-.39),(z-a,h,.78),wall,wc)
def entry(j,s,l,H):
    for u in sides:wallpart(*sorted([u*3,u*(l/2+.04)]),H)
    block((0,3+H/2,-.39),(6,H-6,.78),wall,wc)
    if s>0 and j==0:
        block((0,3,-.4),(6,6,.4),'paint','dfc992',e=1)
        tube(arc(3,3,3,.18),.29,trim)
        for u in sides:
            with b.at(k=(u,1,1)):
                for k in range(6):
                    a=k/2;c=a+.5
                    b.extr([(a,6.1),(c,6.1),(c,3+sqrt(9-c*c)),(a,3+sqrt(9-a*a))],.23,skin,deep)
    if s<0 and not far:b.mark('gate'+str(j+1),(0,0,0))
    if simple():
        for u in sides:box((u*3.52,3,.4),(1,6,.82),skin,metal)
        box((0,6.45,.4),(8,.9,.85),skin,hot,e=.52)
    else:frame(j,s)
def simple():return far or mode=='block'
def connector(dx):
    m=abs(dx)/2+3.85
    with b.at((dx/2,0,0),k=(1 if dx>0 else -1,1,1)):
        block((0,-.35,0),(2*m,.7,10),'flagstone',base)
        box((0,7.68,0),(2*m,.76,9.4),wall,wc)
        for u in sides:
            block((u*(m+.35),3.65,0),(.7,7.3,9.3),wall,wc)
            with b.at(r=(0,90-90*u,0)):
                block((-3.425,3.67,-4.67),(2*m-6.85,7.34,.37),wall,wc)
                block((m-.42,3.67,-4.66),(.84,7.34,.38),wall,wc)
                if not simple():turnway(m)
        if not simple():
            for a in (-1,0,1):box((a*m*.68,7.01,0),(.46,.6,8.8),skin,deep)
def shell(j,w,d,h,dx):
    P=outline(j,w,d);H=[11 if j!=2 else 14,h-4 if j!=2 else 9,7.8][t] if j!=4 else [13,23,11][t]
    block((0,-.4,0),(2*w+1.8,.8,2*d),'flagstone' if t else 'marble',base)
    for i,p in enumerate(P):
        q=P[(i+1)%len(P)];l=np.linalg.norm(q-p)
        door=i==len(P)//2 or (i==0 and j!=4)
        with span(p,q):
            if door:entry(j,-1 if i==0 else 1,l,H)
            else:wallpart(-l/2-.11,l/2+.11,H)
            if not simple():bay(j,i,l,H,door,len(P))
    if simple():
        for a,y,c,v in [(1,H,.48,h),(.48,h,.001,h)]:
            for i,p in enumerate(P):
                q=P[(i+1)%len(P)]
                face([(p[0]*a,y,p[1]*a),(q[0]*a,y,q[1]*a),(q[0]*c,v,q[1]*c),(p[0]*c,v,p[1]*c)],wc,wall)
        if j==4:
            if t==1:band(15,1,.02,hot,e=.6)
            else:rod((0,7,0),(0,h,0),6 if not t else 3,metal,r1=.4,cap=True)
        elif t==1:
            for s in sides:box((11*s,H/2,0),(1,H,2),'paint',hot,e=.7)
        else:
            for s in sides:
                for z in [-5,4]:box((s*(w-3),4,z),(3,8,3),skin,metal)
    else:
        roof(j,P,H,h)
        dress(j,w,d,h,P,H)
    if dx:
        with b.at((0,0,-d-5)):connector(dx)
    if far:return
    if j==4:b.mark('boss',(0,0,0))
    else:
        for x,z in [(-5,-3),(4,4),(3,-6),(-4,5),(0,0)][: [3,4,4,5][j]]:b.mark('foe'+str(j+1),(x,0,z))
def rooms():
    for j,x,z,w,d,h,dx in plan():
        with b.at((x,0,z)):shell(j,w,d,h,dx)
        print(names[t],j+1,count(b.cur)+count(b.detv),flush=True)

def gem(x,y,z,w,h,c,e=.45,m='paint',depth=.22):
    b.loft([((x,y-h,z),.01,.01),((x,y,z),w,depth),((x,y+h,z),.01,.01)],m,c,4,False,False,emit=e)
def seal(k=1):
    with b.at(k=k):
        if t==0:
            for a in range(6):
                with b.at(r=(0,0,a*60)):
                    gem(0,.87,0,.21,.75,light,.85)
                    for s in sides:
                        with b.at((s*.22,.84,0),(0,0,-s*41)):gem(0,0,0,.09,.39,trim,0)
            gem(0,0,.14,.34,.5,hot,1)
        elif t==1:
            for a in range(12):
                with b.at(r=(0,0,a*30)):gem(0,1.04,0,.18,.45 if a%3==0 else .28,trim,.23)
            disc(0,0,0,.87,.25,metal)
            disc(0,0,.16,.68,.14,hot,e=1)
            disc(0,0,.26,.29,.12,deep,n=8)
        else:
            for a in range(5):
                with b.at(r=(0,0,a*72)):gem(0,.8,0,.44,.74,hot,.67)
            disc(0,0,.12,.51,.29,metal,n=10)
            disc(0,0,.3,.36,.17,light,n=10,e=1)
def frame(j,s):
    for u in sides:
        block((u*3.54,3,.43),(1.08,6,1.18),skin,deep,.09)
        for a in [.45,5.55]:box((u*3.69,a,.51),(1.38,.83,1.43),skin,metal,.08)
        box((u*3.23,3,1.06),(.14,4.3,.08),'paint',hot,e=.92 if s<0 else .12)
        if s<0:
            gem(3.73*u,3.14,1.17,.47,1,light if t!=1 else hot,.97)
            b.mark('warm' if t==1 else 'cool',(u*3.67,3.26,1.93))
    box((0,6.4,.46),(8.3,.8,1.27),skin,metal,.09)
    box((0,6.12,1.13),(7.8,.14,.09),'brushed',trim)
    if s>0:return
    if t==0:
        for u in sides:
            with b.at((u*2,7.98,.68),(0,0,-u*26)):
                box((0,0,0),(6.7,.67,.79),skin,metal,.09)
                box((0,.33,0),(6.5,.22,.85),'snow','89b7c8')
    if t==1:
        for k in range(3):
            box((0,6.8+.6*k,.44),(10.4-2*k,.64,1.6),skin,deep if k!=1 else trim,.07)
    if t==2:
        for u in sides:
            tube([(u*4,0,.4),(u*4.2,5.6,.4),(u*3.6,7,.55),(u*2,8,.5),(0,8.65,.43)],.27,metal)
    disc(0,7.62,1.19,1.56,.4,deep,n=12)
    with b.at((0,7.62,1.52)):seal(.94)
def turnway(m):
    c=light if t==0 else hot
    u=m-3.85
    for y in [.45,5.91]:
        box((-3.45,y,-4.34),(2*m-7.04,.3,.32),skin,metal)
        box((-m+.1,y,0),(.3,.3,8.85),skin,metal)
    for k in range(3):
        for s in sides:
            with b.at((-u+k,s*.42+3.27,-4.32),(0,0,s*49)):
                box((0,0,0),(.25,1.43,.32),'paint',c,e=.84)
    for x,z,w,d in [(-u,2.7,.23,4.6),(-u*.5,.4,u+.2,.23)]:
        box((x,.014,z),(w,.028,d),'paint',c,e=.53)
    box((0,.014,0),(.22,.028,.84),'paint',c,e=.53)
    if t==0:
        for x in range(7):
            rod((x-7,7,-3),(x-7,5.1+b.r.random(),-3),.47,light,'marble',5,.2,.02)
    elif t==1:
        for x in [-m+.54,-1.5]:box((x,3.6,-4.13),(.81,7.2,.56),skin,deep)
    else:
        tube([(-m+.45,0,1),(-m+.45,5,1),(-m+1,6.31,1),(-m+2,6.6,1),(0,6.6,1)],.28,metal)
def shutter():
    block((0,3,0),(6,6,.5),skin,deep,.11)
    for u in sides:
        with b.at(r=(0,90-90*u,0)):
            for i in range(9):
                x=(i-4)*.65
                box((x,3,.27),(.62,5.9,.19),skin,metal if not t else deep,.06)
                if t==0:gem(x,4.43,.44,.32,1.54,light,.32)
                if t==1:box((x,3,.39),(.05,5.88,.1),skin,trim)
                if t==2:tube([(x,.15,.4),(x*.41,2,.46),(x*.41,4,.46),(x,5.85,.4)],.095,metal)
            for y in [.41,5.59]:
                box((0,y,.48),(5.98,.55,.25),skin,metal,.06)
                for i in range(-3,4):disc(.82*i,y,.63,.13,.09,trim,n=6)
            disc(0,3,.55,1.95,.3,trim,n=16)
            disc(0,3,.69,1.81,.25,deep,n=16)
            with b.at((0,3,.93)):seal(1.12)
def bay(j,i,l,H,door,n):
    if t==0:frostwall(j,i,l,H,door,n)
    if t==1:sunwall(j,i,l,H,door,n)
    if t==2:pane(j,i,l,H,door,n)
def roof(j,P,H,h):
    if t==0:icecap(j,P,H,h)
    if t==1:sunroof(j,P,H,h)
    if t==2:canopy(j,P,H,h)
def dress(j,w,d,h,P,H):
    if j==4:
        with b.at((0,0,-17.7)):
            turn([(1.6,0),(1.5,.25),(.88,.4),(.59,1.25),(1.1,1.53),(1.13,1.79)],metal,skin,10)
            turn([(1.15,1.64),(1.15,1.76)],hot,'paint',10,e=.95)
            b.colbox((0,.9,0),(2.17,1.8,2.17));b.mark('prize',(0,0,0))
    for s in sides:
        for z in ([7,-7] if j==4 else [6]):
            x=17 if j==4 else min(10,w-4)
            with b.at((s*x,0,z)):
                if j==4:
                    # Recessed floor beacons leave the perimeter clear.
                    band(.63,.18,.034,light,'paint',.69,10)
                b.mark('warm' if t==1 or (t==0 and j==3) else 'cool',(0,3.2,0))
    if t==0:feast(j,w,d,h)
    if t==1:court(j,w,d,h)
    if t==2:nursery(j,w,d,h)
def strip(A,B,c,m,e=0):
    for i in range(len(A)):
        k=(i+1)%len(A)
        face([A[i],A[k],B[k],B[i]],c[i%len(c)] if isinstance(c,list) else c,m,e)
def loop(P,f,y):
    return [(x*f,y,z*f) for x,z in P]
def lid(P,f,y,c,m,e=0):
    face(loop(P,f,y),c,m,e)
def spin():
    (drum,armillary,wheel)[t]()
def save(name):
    for ds in (b.k,b.detv,b.farv):
        for a in ds.get('s',[]):
            assert a['u2'][0,0,0]>0
            assert a['c'][...,:3].max()<=.75
    if name in names:assert count(b.k)+count(b.detv)>=60000
    D.save(name)
def validate():
    D.validate()
    for pts in (np.concatenate(b.col),np.concatenate([a['p'] for a in b.k['s']])):
        lo=pts.min(1);hi=pts.max(1)
        for key,(x,y,z) in b.anchor.items():
            if key.startswith('foe'):
                mask=(lo[:,1]<4)&(hi[:,1]>.07)&(lo[:,0]<x+2)&(hi[:,0]>x-2)&(lo[:,2]<z+2)&(hi[:,2]>z-2)
                # The box test is conservative for long diagonal walls.
                if mask.any():
                    v=pts[mask].reshape(-1,3)
                    near=BVHTree.FromPolygons(v.tolist(),np.arange(len(v)).reshape(-1,3).tolist(),all_triangles=True)
                    for Y in np.arange(.05,2.06,.1):
                        assert near.find_nearest((x,Y,z))[3]>=2.001,(key,x,Y,z,near.find_nearest((x,Y,z)))

frost=['285799','267eaa','365897','3a95b1','1c497b']
snow='9cbfc9'
def spike(p,r,h,up=-1,c='60b7c9'):
    x,y,z=p
    b.loft([((x,y,z),r,r*.81),((x+r*.18,y+up*h*.21,z),r*.87,r*.8),((x+r*.48,y+up*h,z),.018,.017)],'marble',c,5,False,False,emit=.19,tints=[frost[1],c,snow])
def dancer(x,y,z,k,s):
    # Negative silhouette with a luminous, receding rim
    with b.at((x,y,z),(0,0,s*12),(k*s,k,k)):
        for off,c,size,e in [(0,'132954',1.21,0),(.09,'62c5c6',1,.63)]:
            with b.at((0,1.5,off),k=(size,size,1)):
                disc(.06,1.36,0,.31,.06,c,n=9,e=e)
                for pts in [[(-.33,1),(.36,1),(.21,.06),(-.17,.1)],[(-.16,.37),(.2,.38),(.85,-.48),(-.94,-.34)]]:
                    b.extr(pts,.05,'paint',c,emit=e)
                for path in [[(-.2,.88,0),(-.68,1.19,0),(-1,1.96,0)],[(.22,.88,0),(.84,.57,0),(1.49,.92,0)],[(.26,-.28,0),(.3,-.91,0),(.56,-1.63,0)],[(-.24,-.18,0),(-.6,-.97,0),(-1.42,-.82,0)]]:
                    tube(path,[.153,.122,.056],c,'paint',5,e)
def frostwall(j,i,l,H,door,n):
    if not door:
        N=max(3,int(l/1.45))
        for k in range(N):
            x=l*((k+.5)/N-.5);r=l/N
            with b.at((x,-.21,0)):
                y=b.r.uniform(.38,.99)*H
                b.box((0,y*.5,.03),(r*1.38,y,b.r.uniform(.65,1.84)),wall,frost[(i+k)%5],.12,taper=.52)
                spike((0,H,.62),.54,b.r.uniform(1.5,5.3))
        if i in ([1,4,6,8,9] if j==0 else [1,n-1] if j in [1,3] else [2,5,10,14] if j==4 else []):
            box((0,2.84,.91),(4.43,5.72,.26),wall,'21518a',.11)
            box((0,5.94,1.12),(4.64,.48,.81),'snow',snow,.11)
            for s in sides:
                spike((s*2.34,0,1.31),.81,5.8,1)
                spike((s*.71,6,1.3),.73,.87)
            dancer(0,.54,1.11,1.2,1 if i%2 else -1)
        b.colbox((0,2,.44),(l-.1,4,.91))
    if j>0 and (not door or l>10):
        with b.at((-l/2+.66,0,.87)):
            turn([(.94,0),(1,.5),(.69,1.5),(.61,H-2),(.94,H-.6),(.84,H)],metal,'planks',8)
            b.colbox((0,H/2,0),(1.43,H,1.47))
            for a in [1.2,H-2]:turn([(.76,a),(.83,a+.19),(.75,a+.48)],trim,n=8)
            gem(0,3,.71,.42,1.15,light,.53)
def icecap(j,P,H,h):
    A=loop(P,1,H)
    for k,(r,y) in enumerate([(.83,H+1.4),(.56,h-2),(.21,h)]):
        C=[(x,Y+b.r.uniform(-.7,.7),z) for x,Y,z in loop(P,r,y)]
        strip(A,C,frost[k:]+frost[:k],wall,.13)
        A=C
    face(A,'173465',wall,.22)
    if j in [1,2,3]:
        for s in sides:
            box((s*11,9.57,0),(.97,.95,26),skin,metal,.1)
        for z in [-5,4]:
            for s in sides:
                tube([(s*15,8,z),(s*8,H-1,z),(0,h-1.8,z)],[.9,.63,.51],metal,skin,6)
            box((0,9.55,z),(29,.77,.76),skin,metal,.09)
    if j==4:
        for a in range(16):
            with b.at(r=(0,a*22.5,0)):
                for k in range(4):spike((k*1.7-2.5,14,-19),.82,b.r.uniform(2,6))
def table(z,length):
    with b.at((0,0,z)):
        block((0,1.13,0),(2.15,.32,length),skin,metal,.08)
        b.colbox((0,.51,0),(2.08,1.02,length))
        box((0,1.306,0),(.82,.044,length),'fabric','7e2842')
        for z in [-4,0,4]:
            box((0,.55,z),(1.81,1.1,.42),skin,metal,.07)
            turn([(.38,0),(.46,.53),(.31,.87),(.16,.98),(.2,1.28)],'6194b2','marble',8,(0,1.33,z),.14)
            for u in sides:
                box((1.046*u,1.12,z),(.16,.61,1.34),skin,trim,.04)
                gem(1.12*u,1.12,z,.17,.29,deep,0,depth=.47)
        for u in sides:
            for k in range(9):
                spike((u,1.19,-5.8+1.37*k),.13,b.r.uniform(.22,.87))
        for s in sides:
            box((0,.56,s*(length/2-.72)),(1.72,1.12,.37),skin,deep,.07)
            for i in range(int(length/1.5)):
                p=(s*.59,1.3,-length/2+1.5*i+.88)
                turn([(.29,0),(.38,.1)],trim,'brushed',8,p)
                turn([(.14,0),(.07,.24),(.2,.36),(.19,.57)],light,wall,6,(s*.29,1.3,p[2]+.49),.21)
def ship():
    with b.at((12.1,0,1.15)):
        b.colbox((0,2.2,0),(4.9,4.4,15.2))
        for i in range(6):
            y=.3+i*.69;w=1.1+.27*i
            b.loft([((0,y+1.75,-9),.19,.49),((0,y+.32,-6),w*.82,.53),((0,y,1),w,.54),((0,y+.69,8),w,.63)],skin,metal if i%2 else '892c30',8,False,sq=.52)
        tube([(0,1,-7),(0,4,-8.7),(0,7,-8.8),(0,9,-8.1),(0,9.5,-9.1)],[.32,.71,.7,.55,.72],trim,skin,8)
        with b.at((0,9.5,-9.3),(9,0,0)):
            box((0,0,-.48),(1.47,1.27,2.25),skin,metal,.23)
            box((0,-.41,-1.46),(1.24,.72,1.41),skin,trim,.15)
            for s in sides:
                rod((s*.42,.39,0),(s*.72,1.87,.54),.44,trim,skin,6,r1=.03)
                gem(s*.76,.16,-.66,.28,.35,light,1)
                for a in range(3):spike((s*.46,-.68,-.95-a*.46),.19,.63)
        for i in range(6):
            with b.at((-2.41,3.63,-4.8+1.81*i),(0,-90,0)):
                disc(0,0,0,.88,.21,trim,n=12)
                disc(0,0,.12,.76,.18,deep,n=12)
                gem(0,0,.24,.47,.69,light,.48)
def organ():
    for k in range(-6,7):
        x=1.02*k;h=5+abs(k)*1.39
        rod((x,0,0),(x,h,0),.48,trim,n=10,cap=True)
        box((x,h-1,.48),(.5,.81,.14),skin,deep)
        box((x,3.66,.46),(.49,1.53,.16),skin,deep)
        gem(x,4.33,.56,.23,.45,light,.62,depth=.06)
        for y in [h-.24,h-1.51,1]:rod((x,y,0),(x,y+.22,0),.53,metal,n=10,cap=True)
        spike((x,h,.49),.31,1+b.r.random()*3)
    b.colbox((0,2,0),(13.5,4,1.1))
def hearth():
    block((0,.64,0),(9,1.28,4),'basalt','5a5378',.17)
    box((0,4,-.51),(8,7,.41),'basalt',deep)
    for s in sides:block((3.8*s,3.66,0),(1.28,5,3.8),skin,metal,.16)
    box((0,6.42,0),(9.84,.95,4.2),skin,metal,.14)
    box((0,8.85,0),(8.91,4,3.43),'brick','90434b',.14,t=.66)
    for i in range(13):
        x=b.r.uniform(-2.48,2.48);y=1.34;h=b.r.uniform(1.2,4.67)-abs(x)*.28;z=b.r.uniform(.21,1.6)
        b.loft([((x,y,z),.39,.39),((x-.23,y+h*.35,z),.54,.48),((x+.25,y+h*.78,z),.22,.22),((x,y+h,z),.02,.02)],'paint',hot,6,False,emit=.98,tints=['dfb73c','df7528','d93318','c63619'])
    for i in range(11):spike((i*.81-4,6.1,1.91),.37,b.r.uniform(.6,2.3))
def lustre(h):
    spike((.53,h+.3,.41),2.1,10.1)
    with b.at((0,13.4,0),(7,0,-19)):
        turn([(.14,-4.6),(.95,-2.1),(1.42,-1),(.62,1),(.43,4),(.83,5)],trim,n=12)
        for r,y,N in [(7,-1,18),(4,2,12)]:
            rim(r,y,.43,metal,n=N*2)
            rim(r,y+.36,.12,trim,n=N*2)
            for i in range(N):
                with b.at(r=(0,i*360/N,0)):
                    if i%3==0:
                        tube([(0,y+.51,0),(0,y-.61,r*.58),(0,y,r)],.24,trim,n=6)
                        tube([(0,4.5,0),(0,y+1.57,r*.53),(0,y,r)],.094,trim,n=5)
                    turn([(.19,0),(.57,.68),(.47,.93)],trim,n=7,p=(0,y,r))
                    turn([(.34,.87),(.32,1.75),(.02,2.39)],hot,'paint',7,(0,y,r),.96)
                    spike((0,y-.25,r),.47,1.74+i%3*.55)
def drum():
    turn([(1.63,-2.1),(1.8,-1.9),(1.63,-1.52),(1.6,1.53),(1.8,1.93),(1.63,2.1)],'397392',wall,24)
    for y in [-1.83,1.83]:rim(1.72,y,.14,trim,n=24)
    for i in range(24):
        with b.at(r=(0,i*15,0)):
            for k in range(4):
                box((0,((k*3+i*i+2*i)%11-5)*.26,1.67),(.23,.16,.31),'brushed',trim if k else light,e=.45)
def sky():
    # Folded curtains with the brightest colour concentrated at the hem.
    for a in [-23,47,119]:
        with b.at((0,0,0),(0,a,0)):
            for k in range(48):
                def v(i,j):
                    x=i*.46-11
                    z=-6+2*sin(i*.23)+.63*cos(i*.46)
                    return [x,19.3+sin(i*.21)+j*2.12,z+j*.14]
                p,q,r,u=v(k,0),v(k+1,0),v(k+1,1),v(k,1)
                for j in range(2):
                    A,B,C,E=v(k,j),v(k+1,j),v(k+1,j+1),v(k,j+1)
                    cols=['43caa2','19618f','192d5a']
                    c=hexc(cols[j])*.9;d=hexc(cols[j+1])
                    b.tri([[A,B,C],[A,C,E]],None,None,'paint',[[c,c,d],[c,d,d]],emit=.66+.26*sin(k))
    for i in range(265):
        x,z=b.r.uniform(-12,12,2)
        if x*x+z*z<154:
            r=b.r.uniform(.025,.102)
            gem(x,24-.031*(x*x+z*z),z,r,r*1.56,snow,.99,depth=r)
def pennant():
    box((0,.11,0),(3.82,.23,.24),'brushed',trim)
    for k in range(7):
        y=-2.34+.25*abs(k-3);x=.43*(k-3)
        box((x,y,.05*cos(2*k)),(.453,-2*y,.128),'fabric','942742' if k not in (0,6) else trim)
    gem(0,-2,.16,.82,1.54,trim,.13,depth=.09)
    gem(0,-2,.24,.54,1.09,deep,0,depth=.08)
    gem(0,-2,.31,.26,.72,light,.41,depth=.06)
def frostfloor(j,d):
    # Branching fissures, inlaid in the marble surface
    for a in range(9 if j<4 else 17):
        with b.at(r=(0,a*137,0)):
            x=b.r.uniform(-1,1)
            for k in range(6):
                z=(.36+k*.105)*d;X=x+b.r.uniform(-1.25,1.25)
                b.prism([(x-.04,z),(X,z+.105*d),(x+.06,z)],.002,.009,'marble',light,emit=.36)
                x=X
    if j>0:
        for s in sides:
            for x,w,c in [(6,.23,trim),(6.52,.69,deep),(7,.13,light)]:
                box((x*s,.015,0),(w,.024,d*2),skin,c,e=.5 if c==light else 0)
            for z in range(-int(d)+2,int(d),2):
                with b.at((6.53*s,.036,z),(0,42,0)):box((0,0,0),(.38,.014,.38),skin,trim)
    if j==4:
        for a in range(12):
            with b.at(r=(0,a*30,0)):
                b.prism([(-.24,7),(0,1),(.24,7),(0,9)],.013,.027,skin,deep)
                for s in sides:
                    with b.at((0,0,5),(0,s*41,0)):
                        box((0,.028,1.41),(.17,.012,2.83),skin,deep)
        for r in [3,9.4,10.1,15]:band(r,.21,.041,trim,n=64)
def feast(j,w,d,h):
    frostfloor(j,d)
    if j==4:sky()
    if j in [1,2,3]:
        for s in sides:
            for z in [-5,4]:
                if j==1 and s==1 and z==-5:continue
                with b.at((s*8,9.6,z+.46)):pennant()
    if j==4:
        for a in range(1,16,2):
            with b.at(r=(0,a*22.5,0)):
                with b.at((0,11,-19.6)):pennant()
    if j==0:
        for z in (-10,8):
            for s in sides:
                tube([(s*13,6,z),(s*8.3,11,z),(s*.88,16,z+.91)],[2.53,2.06,.33],frost[1],wall,6,cap=True)
                for i in range(5):spike((s*(4+i),14.1-.48*i,z),.61,b.r.uniform(1,2.7))

    for s in sides:
        for z in [-5,5] if j!=4 else [-9,0,9]:
            x=w-3 if j!=4 else 17-abs(z)*.24
            if j in (1,2,3) and (s<0 or j==2):continue
            for i in range(5):
                spike((s*(x+b.r.random()*1.47),-.34,z+b.r.uniform(-2,2)),b.r.uniform(.64,1.67),b.r.uniform(2.4,10),1)
            b.colbox((s*(x+.69),1.94,z),(2.82,4,4.82))
    if j==1:
        for z in [-5,4]:
            with b.at((-11,0,z)):
                for x in [-2,0]:spike((x,0,0),1.21,4+b.r.random()*4,1)
        ship()
        with b.at((-11.35,0,0)):table(0,14)
    if j==2:
        for s in sides:
            with b.at((s*12.48,0,0),(0,-90*s,0)):organ()
        b.mark('spin',(0,10.85,-8.77))
        rod((0,9,-8.77),(0,21,-8.77),.31,trim)
        turn([(.54,13.07),(.72,13.83),(.39,14.21)],metal,n=12,p=(0,0,-8.77))
    if j==3:
        with b.at((-13,0,0),(0,90,0)):hearth()
        with b.at((11.64,0,0)):table(0,15)
    if j==4:
        lustre(h)
        for a in range(8):
            with b.at(r=(0,a*45,0)):
                tube([(0,13,19.86),(0,15,18.2),(0,21.2,13.91),(0,24,8.61)],.27,light,'marble',6,.29)
                for p in range(4):
                    gem(0,15+p*1.4,18-p, .37,1.14,light,.71,depth=.52)
    if j==3:
        for i in range(9):
            with b.at((-10.76,0,(i-4)*.67)):
                spike((0,1.24,0),.34,b.r.uniform(.87,2.44),1)
    if j in [1,2,3]:
        for s in sides:
            for a in range(7):
                x=s*(5.74+a*.57)
                spike((x,11,-d+.63),.48,b.r.uniform(1.71,5.51))
                spike((x,0,-d+1),.75,b.r.uniform(.94,3.71),1)
            if j==3:
                with b.at((s*7.21,0,-d+1.32)):pennant_post()
    if j==1:
        for a in range(9):
            spike((9.91,-.4,3.46+.55*a),.76,2.26+a*.51,1)
def pennant_post():
    block((0,4.53,0),(1.46,9,1.65),skin,metal,.12)
    for y in [.43,1,6.44,8.48]:
        box((0,y,0),(1.76,.33,1.86),'brushed',trim,.05)
    for y in [2.66,4.82]:gem(0,y,.84,.5,1.05,light,.51)


sand='df9a39'
ivory='dfbf87'
def glyph(x,y,z,k,seed):
    with b.at((x,y,z),k=k):
        for i in range(5):
            a=seed*17+i*3
            with b.at((.21*((a//3)%3-1),.78-i*.38,0),(0,0,[0,0,45,-45,90][a*a%7%5])):
                box((0,0,0),(.85 if i%3 else .56,.136,.1),'brushed',trim,e=.36)
        gem(.68,.38,0,.13,.23,hot,.75)
def sunwall(j,i,l,H,door,n):
    if l<3:return
    if not door or l>12:
        for y,w,c in [(1,1.95,deep),(2,.22,trim),(H-1.2,2.31,deep),(H-2.41,.23,trim)]:
            box((0,y,.14),(l,w,.34),skin,c) if not door else [box((u*(l/4+2),y,.13),(l/2-4,w,.31),skin,c) for u in sides]
        if j!=2:
            for k in range(round(l/3)):
                x=-l/2+1.5+3*k
                if not door or abs(x)>5:glyph(x,H-1.24,.41,.79,k+i)
    if j==2:
        if not door:box((0,4.58,.06),(l,9,.09),'marble','195188',e=.19)
        return
    if not door or l>15:
        x=-l*.5+1.26
        with b.at((x,0,.66)):
            block((0,H/2,0),(1.94,H,1.83),'castle','bd794d',.14)
            box((0,H*.48,.92),(1.37,H*.88,.18),skin,deep)
            for y in np.arange(2.36,H-1,4.9):glyph(0,y,1.03,.8,int(y)+i)
            for y in [.61,H-1.32]:box((0,y,0),(2.5,1.23,2.41),skin,metal,.1)
    if l>6:
        for u in (sides if l>13 else [1]):
            x=u*l*.32
            if door and abs(x)<5:continue
            box((x,H*.64,.27),(.74,H*.72,.44),'paint',hot,e=.99)
            for s in sides:box((x+s*.62,H*.64,.29),(.43,H*.72,.61),skin,deep)
            # Narrow projected bar, caught by the lower frieze
            box((x,H*.14,.38),(.7,H*.28,.08),'paint',sand,e=.44)
            if not door and j!=4:
                face([(x-.36,.011,.3),(x+2.91,.011,8),(x+3.93,.011,8),(x+.36,.011,.3)],hot,'paint',.62)
def sunroof(j,P,H,h):
    A=loop(P,1,H)
    if j==2:
        for f,y,c in [(.94,11,'498190'),(.62,14,'2d6c86'),(.2,16,'184660'),(.16,17,trim),(.58,20,'40899a'),(.95,23,'216076'),(1,h,deep)]:
            C=loop(P,f,y)
            strip(A,C,c,'marble',.28)
            for i in range(len(A)):rod(A[i],C[i],.23,trim,n=6)
            rim(f*14.48,y,.22,metal,n=24)
            A=C
        lid(P,1,h,hot,'paint',.83)
        return
    for f,y,c in [(.92,H,deep),(.92,H+1,metal),(.75,H+1,deep),(.75,h-2,'703840'),(.36,h-2,deep),(.33,h,trim)]:
        C=loop(P,f,y);strip(A,C,c,wall if c!=trim else skin);A=C
    lid(P,.33,h,hot,'paint',1)
def fall(x,z,H,w):
    with b.at((x,0,z)):
        for k in range(9):
            a=w*((k+.5)/9-.5)
            box((a,H*.5,.1*sin(k*2)),(w*.114,H,.24),'sand',[sand,'dfb857','ce7331'][k%3],e=.31+.22*sin(k*3))
        for i in range(17):
            a,y=b.r.uniform(-.68,.68)*w,b.r.uniform(.3,H)
            gem(a,y,b.r.uniform(.21,.7),.044,.32,hot,.91)
        turn([(1.65,0),(1.44,.31),(.6,1.14)],sand,'sand',10,e=.24)
def glass(k=1,broken=False):
    with b.at(k=k):
        for u in sides:
            with b.at((0,5.4,0),(0 if u>0 else 180,0,0)):
                turn([(.29,0),(.45,.53),(1.83,2),(2.05,3.31),(1.88,4.7)],'318caa','marble',16,e=.18)
                turn([(1.72,4.62),(2.54,4.68),(2.63,5.19),(2.41,5.4)],metal,n=16)
                rim(2.55,5.14,.13,trim,n=16)
                if u<0:turn([(2,4.6),(2.15,3.1),(.43,2.43)],sand,'sand',16,e=.42)
                else:turn([(2.08,3.18),(2.17,2.32),(.59,.45)],sand,'sand',16,e=.32)
                for a in range(6):
                    with b.at(r=(0,a*60,0)):
                        tube([(0,0,.33),(0,2.1,1.9),(0,3.36,2.13),(0,4.69,1.93)],.048,ivory,n=5,e=.44)
        for a in range(4):
            with b.at(r=(0,45+90*a,0)):
                turn([(.37,0),(.21,1),(.17,5.2),(.27,5.51),(.16,6),(.28,10.2)],trim,n=7,p=(0,0,2.27))
        rod((0,2,0),(0,8,0),.38,sand,'sand',10,.39)
        if broken:
            for u in range(3):
                tube([(0,8.65,2.13),(.52,8,2.17),(-.27,7.4,1.95),(.38,6.9,1.58)],.092,deep,n=5)
                with b.at((.45*u-.8,1.72,2.11),(0,u*12,0)):
                    gem(0,0,0,.39,1.25,light,.27)
            fall(0,2.31,8,1)
    b.colbox((0,4,0),(4.68*k,8,4.68*k))
def king():
    block((0,.75,0),(6.94,1.5,6.3),wall,'c2814a',.21)
    box((0,6,-2.06),(6.77,12,2.2),skin,deep,.26)
    box((0,6.7,0),(4.94,6,3.62),wall,ivory,.24,t=1.25)
    box((0,9.48,0),(6.12,1.38,4.32),skin,deep,.22)
    box((0,11.75,0),(3.93,4.47,3.56),wall,ivory,.37,t=.78)
    box((0,13.76,0),(5.76,1.4,4.27),skin,deep,.26)
    box((0,14.38,0),(6.22,.43,4.66),skin,trim,.1)
    box((0,11.54,1.87),(.76,1.71,.89),skin,metal,.14,t=.54)
    for u in sides:
        with b.at(k=(u,1,1)):
            box((1.08,12.14,1.82),(1.14,.26,.28),'paint',hot,e=.95)
            box((2.11,10.9,.41),(1.18,5.14,2.81),skin,deep,.17)
            box((1.66,4,1.86),(2.49,5,3.77),wall,'cc9253',.33)
            box((1.66,2,3.41),(2.69,1.48,2.12),skin,metal,.23)
            tube([(3,9,0),(3.65,6.1,.61),(3.46,6.57,3.91)],[1.13,.87,.91],ivory,wall,8,cap=True)
            box((3.48,6.5,3.57),(1.94,1.86,.7),skin,deep,.15)
            for i in range(4):box((3.04+.31*i,6.36,4.33),(.26,1.1,.69),wall,ivory,.09)
    with b.at((0,13.81,2.31)):seal(.77)
    turn([(1.85,0),(3.09,.54),(3.13,.75)],metal,n=14,p=(0,5.83,2.48))
    for k in range(21):
        with b.at((b.r.uniform(-2.2,2.2),6.41,b.r.uniform(2.21,3.94)),(b.r.uniform(-30,30),0,b.r.uniform(-37,37))):
            gem(0,.66,0,.38,b.r.uniform(.86,1.65),['30a699',light,'84c8c3'][k%3],.52,depth=.45)
    b.colbox((0,4,.84),(7.7,8,7.1))
def throne():
    block((0,.74,0),(3.87,1.46,3.39),wall,ivory,.14)
    box((0,3.54,-1.33),(3.85,5.41,1.12),skin,metal,.19)
    box((0,3.58,-.71),(3.21,4.7,.4),skin,deep,.12)
    box((0,1.52,.4),(3.37,.52,2.24),'fabric','ac4331',.12)
    for s in sides:
        box((1.67*s,2,.16),(.68,1.51,2.95),skin,trim,.14)
        disc(1.67*s,2,1.67,.33,.22,deep,n=8)
    glyph(0,4.12,-.42,1.27,2)
    b.colbox((0,3,-1.22),(3.85,6,1.15))
def dial(h):
    for r,w,c in [(1,1,hot),(2,.42,deep),(5,.17,metal),(9,.49,deep),(11,.22,trim),(14,2,deep),(16,.47,metal),(18,.19,deep),(20,.97,trim)]:
        band(r,w,.016,c,e=.76 if c==hot else .08,n=96)
    for k in range(60):
        with b.at(r=(0,k*6,0)):
            big=k%5==0
            box((0,.026,13.71),(.23 if big else .1,.02,5.28 if big else 2.2),skin,hot if big else trim,e=.61 if big else .13)
            if big:
                b.prism([(-.58,11),(0,2.55),(.58,11),(0,12)],.02,.034,skin,deep)
    block((-9, .55,-15),(5.51,1.1,3.35),wall,'a45836',.12)
    with b.at((-9,.51,-15),(0,24,19)):
        b.extr([(-3,0),(2,0),(1.6,6),(-2,21)],1.68,skin,deep)
        tube([(-3,0,.86),(-2,21,.86),(1.6,6,.86),(2,0,.86)],.21,trim)
        for a in range(5):
            glyph(-.38-a*.2,2.1+a*2.41,.94,.86-a*.1,a+2)
        b.colbox((-.45,4,0),(4.6,8,1.75))
    for k in range(1,16):
        if k in (7,8,9):continue
        with b.at(r=(0,k*22.5+180,0)):
            with b.at((0,0,-19)):throne()
    # The noon ray has no opaque core.
    for i in range(26):
        with b.at(r=(0,i*137,0)):
            x=b.r.uniform(1.2,2.4)
            rod((x,.05,0),(x*.7,h,0),b.r.uniform(.012,.034),hot,'paint',4,1.7,.053)
            for k in range(4):gem(x,b.r.uniform(.3,h),0,.053,.17,hot,1)
def court(j,w,d,h):
    if j==4:dial(h);return
    if j in (0,1):
        for s in sides:
            if j==0:
                with b.at((s*10.37,0,-d+.82)):
                    block((0,4,0),(2.13,8,1.61),'castle','c38454',.16)
                    turn([(1.86,0),(1.4,1.83),(.72,2.13)],metal,n=8,p=(0,8,0))
                    gem(0,12.4,0,1.1,2.71,hot,.83,depth=.81)
                    for k in range(3):glyph(0,1.72+k*2.43,.87,.87,k)
            else:
                for i in range(5):
                    x=s*(1.95+.98*i)
                    box((x,12.92,.49-d),(.91,4.3-.75*i,.62),'brushed',deep)
                    gem(x,13.11,.84-d,.32,1.55-.23*i,trim,.08)
        if j==1:
            disc(0,12.67,1-d,2.77,.7,deep,n=16)
            disc(0,12.67,1.39-d,2.33,.34,trim,n=16)
            disc(0,12.67,1.6-d,1.93,.33,hot,n=16,e=.67)
            disc(-.48,12.99,1.83-d,1.62,.24,deep,n=16)

    for k in range(4):
        with b.at(r=(0,k*90+45,0)):
            for r in [4,7,10]:
                box((0,.017,r),(2*r,.027,.17),skin,trim if r!=7 else deep)
    for r in [1.2,2.4,8]:
        band(r,.21,.033,metal if r<8 else deep,n=24)
    for u in sides:
        for a in range(6):
            x=5.72+.46*a
            box((u*x,3.8+a*.41,-d+.31),(.37,7.6+a*.82,.75),skin,deep if a%2 else metal)
            gem(u*x,7.62+a*.82,-d+.71,.18,.52,hot,.77)
        for x,wid in [(2.53,.13),(2.84,.22)]:
            box((u*x,.015,-d+2),(wid,.03,4),'brushed',trim,e=.38)
    if j==2:
        for i in range(12):
            with b.at(r=(0,i*30,0)):
                if i%6:
                    for a in range(4):
                        rod(((a-1.5)*1.55,0,-14),((a-1.5)*1.55,9,-14),.061,trim,n=5)
                    if i%3==0:
                        fall(0,-12.16,9,2.51)
                        block((0,.37,-11.54),(5.6,.74,3.59),'sand',sand,.11,e=.28)
                    else:
                        for a in range(3):
                            with b.at((2*a-2,3,-13.62)):
                                glyph(0,1.5,0,1.2,i+a)
        for u in sides:
            for a in range(13):
                z=a*1.36-8
                box((u*(10.67-.008*z*z),.11,z),(1.44,.21,1.38),'sand',sand,e=.42)
                box((u*(9.83-.021*z*z),.36,z),(.31,.72,1.41),skin,trim)
            b.colbox((u*9.89,.36,0),(1.54,.72,17.8))
        return
    for s in sides:
        with b.at((s*(w-2),0,0),(0,-90*s,0)):
            if j==0:
                glass(1.32 if s==1 else 1,s<0)
                fall(6*s,.22,18,1.76)
            if j==1:
                with b.at((0,0,.1),k=(1,1.08,1)):king()
            if j==3:
                for u in sides:
                    with b.at((u*5,0,-.13)):glass(.89,u*s>0)
                fall(0,1,h-3,2.3)
        block((s*9.78,.27,0),(.47,.48,2*d-.21),skin,deep,.08)
        box((s*9.78,.46,0),(.53,.15,2*d-.21),skin,trim)
        for i in range(9):
            box((s*(10.25+i*.23),.431,0),(.12,.03,2*d-.12),'sand',ivory if i%3 else metal,e=.59 if i%3 else .13)
        box((s*11.09,.23,0),(2.27,.36,2*d),'sand',sand,e=.35)
    if j==3:
        b.mark('spin',(0,12.9,-7.27))
        rod((0,12.9,-12),(0,12.9,-7.25),.52,metal,cap=True)
        disc(0,12.9,-11.73,4.52,.67,deep,n=24)
        with b.at((0,12.9,-11.19),(90,0,0)):rim(4.58,0,.22,trim,n=32)
def armillary():
    for i in range(4):
        with b.at(r=(23+i*28,0,i*46)):
            rim(3.51-i*.41,0,.14,trim if i%2 else metal,n=32)
            for a in [0,120,240]:
                with b.at(r=(0,a,0)):turn([(.12,-.36),(.39,0),(.12,.36)],hot,'paint',8,(0,0,3.51-i*.41),.85)
    turn([(.12,-1.35),(1.13,-.66),(1.34,0),(1.13,.66),(.12,1.35)],hot,'paint',16,e=1)

iron='122438'
jade='389b79'
mint='78d7ac'
plum='592955'
def leaf(p,k,r,c,glow=0):
    with b.at(p,r,k):
        V=[(0,0,0),(-.43,.76,0),(-.29,1.33,-.15),(0,1.86,-.49),(.29,1.33,-.15),(.43,.76,0),(0,.91,.22),(0,.91,-.17)]
        b.poly(V,[(i,(i+1)%6,a) for a in (6,7) for i in range(6)],'paint',c,emit=glow)
def spray(p,k,N=8):
    with b.at(p,k=k):
        for i in range(N):
            leaf((0,0,0),b.r.uniform(.67,1.3),(b.r.uniform(17,75),i*137,0),[jade,'186352',mint,'51904f'][i%4],.12)
def pane(j,i,l,H,door,n):
    if not door:
        block((0,.72,.21),(l,1.45,.69),'basalt','396367')
        box((0,1.47,.42),(l,.23,.45),skin,metal)
        for k in [-1,0,1]:
            x=l*k/3
            box((x,4.69,.05),(l/3-.06,6.25,.16),wall,['146561','186973','248473'][(i+k)%3],e=.24)
            box((x-l/6,4.69,.17),(.154,6.25,.24),skin,iron)
        box((0,5.86,.23),(l,.14,.23),skin,iron)
        if i%2==0:
            for a in range(3):
                with b.at((l*(a-1)*.22,4.53+b.r.uniform(-.74,.78),.46),k=b.r.uniform(.42,.96)):
                    gem(0,0,.16,1.43,.54,deep,0,depth=.04)
                    b.extr([(-1.03,0),(-1.96,.6),(-1.8,-.61)],.04,skin,deep)
                    gem(.78,.06,.06,.093,.093,mint,.84)
        if i%4==1:
            box((0,1.47,.74),(3.91,.38,1.2),skin,iron,.07)
            with b.at((0,1.26,.58),(17,0,-7)):
                b.extr([(-1.68,0),(1.43,0),(.81,4.21),(-1.32,2.42)],.2,wall,'389192',emit=.26)
                tube([(-1.68,0,0),(-1.32,2.42,0),(.81,4.21,0),(1.43,0,0)],.088,mint,n=5,e=.44)
                tube([(-.43,.18,.12),(.28,1.37,.12),(-.58,2.82,.12)],.032,mint,n=4,e=.71)
                rod((.28,1.37,.12),(1.17,1.72,.12),.037,mint,n=4,e=.71)
                box((.04,.67,.14),(2.72,.14,.13),skin,metal)
            b.colbox((0,1.52,1.04),(3.21,3.04,1.43))
    if not door or l>10:
        x=-l/2+.43
        block((x,H/2,.37),(.71,H,.74),skin,iron,.07)
        for y in [1.4,H-.62]:box((x,y,.42),(.96,.46,.98),skin,metal,.05)
        if not door and i not in (1,n-1,n//2-1,n//2+1):spray((x+.32,1.62,.72),1.15)
def canopy(j,P,H,h):
    m=len(P);N=7 if j==4 else 5
    A=loop(P,1,H)
    for k in range(N):
        a=pi*.47*(k+1)/N
        f=cos(a);y=H+(h-H)*sin(a)
        C=loop(P,f,y)
        strip(A,C,['186558','195865','227061','278078'] if k<N-2 else ['398879','509f99'],wall,.22+k*.036)
        for i in range(m):
            rod(A[i],C[i],.27 if j!=4 else .37,iron,n=6)
            rod(A[i],A[i-1],.14,metal if k==0 else iron,n=6)
            if j==4:
                if k<N:
                    p=np.mean([A[i],A[i-1]],axis=0)
                    q=np.mean([C[i],C[i-1]],axis=0)
                    rod(p,q,.1,iron,n=5)
                if (k+i)%4==0:
                    mid=(np.array(A[i])+np.array(C[i-1]))*.47
                    for p in [A[i],A[i-1],C[i-1]]:rod(p,mid,.058,mint,n=4,e=.51)
        A=C
    lid(P,f,y,mint,'paint',.93)
    for i in range(6):
        with b.at((0,0,0),(0,60*i+15,0)):
            for a in range(3):
                with b.at((a*1.63-3,h-.116*(a+1)-1.93,-3.4-i%3),(76,0,-17),b.r.uniform(.67,1.43)):
                    gem(0,0,0,1.43,.46,'103244',0,depth=.14)
                    b.extr([(-.94,0),(-1.96,.57),(-1.8,-.51)],.07,skin,'103244')
                    gem(.78,.06,.14,.08,.08,mint,.77,depth=.05)

def jar(x,y,z,k=1):
    with b.at((x,y,z),k=k):
        turn([(.84,0),(.94,.19),(.87,.33)],metal,n=10)
        turn([(.75,.3),(.75,1.6),(.63,2),(.23,2.27)],'265069',wall,10,e=.12)
        for s in sides:
            tube([(.68*s,.35,.37),(.68*s,1.56,.37),(.51*s,1.98,.37),(0,2.27,.37)],.047,mint,n=5,e=.68)
        gem(0,2.42,0,.24,.31,trim,.27)
        tube([(0,.31,.79),(-.05,.85,.8),(.14,1.37,.81)],.057,mint,n=5,e=.84)
        for u in sides:leaf((0,.87,.79),.34,(0,0,54*u),light,.97)
        gem(.16,1.54,.78,.26,.4,hot,.94)
def flytrap():
    tube([(0,15,-4),(2.7,13,-2),(2.2,11,.4),(0,10,1.2)],[.47,.66,.78,.94],jade,n=8,cap=True)
    with b.at((0,11.1,1.77),(43,0,-14)):
        for s in sides:
            with b.at(k=(1,s,1)):
                b.loft([((0,.27,-1),2,.46),((0,.87,.24),3.4,1.11),((0,.71,1.71),3.96,.8),((0,.33,3),3.11,.44)],'paint',plum,16,False,tints=[jade,'7f3363','b74a77','db87a0'])
                tube([(-3.21,.28,2.67),(-2,.15,3.08),(0,.12,3.24),(2,.15,3.08),(3.21,.28,2.67)],.21,hot,n=7,e=.43,cap=True)
                for i in range(-5,6):
                    x=i*.51+.14*s
                    rod((x,.17,3.31-.06*x*x),(x+.12,-.58,3.67-.06*x*x),.169,'dbd6a8','paint',6,.29,.014)
                for k in range(-3,4):leaf((k*.72,.48,.1),1.83,(32,0,k*27),jade)
def bud(h):
    with b.at((0,11,0)):
        tube([(0,h-11,0),(1,11,-.6),(-.61,8.45,.66),(0,4,0)],[.44,.64,.61,.98],jade,n=10,cap=True)
        turn([(.17,-4),(2.42,-1.91),(2.92,1),(2.04,3.48),(.46,4.64)],light,'paint',16,e=.71)
        for k in range(10):
            with b.at(r=(0,k*36,0)):
                b.loft([((0,4,.74),.17,.27),((-.4,2.7,2.3),.91,.53),((-.46,.5,2.77),1.17,.78),((0,-1.34,2.58),.89,.56),((.27,-3.18,1.52),.53,.33),((0,-4.61,0),.04,.04)],'paint',hot,8,False,emit=.41,tints=[plum,'963271','d66a9a',hot,'dbb4ce',light])
                tube([(0,5,0),(-.25,3.21,1.97),(-.66,1.69,3.08),(-.57,.17,3.71)],[.46,.83,.53,.03],jade,n=7)
                tube([(-.34,1.98,3.1),(-.52,.27,3.55),(0,-1.32,3.13),(.28,-3.23,1.84),(0,-4.61,0)],.062,hot,n=5,e=1.02)
        spray((0,4.22,0),2.34,14)
def wheel():
    with b.at(r=(90,0,0)):fan()
def fan():
    for r in (1,3.86,3.63):rim(r,0,.149,trim,n=36)
    for i in range(12):
        with b.at(r=(0,i*30,0)):
            with b.at((0,0,0),(0,0,14)):
                b.prism([(-.18,.6),(-.71,3.41),(.48,3.55),(.27,.6)],-.12,.12,skin,metal)
            rod((0,0,0),(0,0,3.87),.088,trim,n=6)
    turn([(1,-.51),(1.16,.1),(.47,.76)],metal,n=16)
    turn([(.49,.7),(.36,.86)],light,'paint',12,e=.87)
def nursery(j,w,d,h):
    for s in sides:
        for x,wid,c in [(2.85,.23,trim),(3.21,.46,iron),(3.45,.12,metal)]:
            box((x*s,.018,0),(wid,.033,d*2),skin,c)
        for z in range(-d+1,d,2):
            box((s*3.18,.042,z),(.4,.027,.41),skin,trim)
        if j!=4:
            for y in [.45,1]:
                box((s*9.86,y,0),(.21,.24,13.1),skin,metal)
            for z in range(-6,7,2):
                for u in sides:
                    with b.at((9.73*s,.76,z+.44*u),(0,0,0)):
                        gem(0,0,0,.15,.38,light,.77,depth=.23)
            for z in ([-2,7] if j in (1,3) else [-7,6]):
                with b.at((s*9,7,z)):
                    tube([(s*(w-10),0,0),(0,1.33,0),(-s*3,1,0),(-s*6,2,0),(-s*9,4.5,0)],.167,jade,n=6)
                    rod((-s*9,4.5,0),(-s*9,h-7,0),.113,metal,n=5)
                    for k in range(6):
                        with b.at((-s*k,1+.17*k,0)):
                            l=b.r.uniform(.87,2.78)
                            tube([(0,0,0),(.32,-l*.4,0),(.12,-l,0)],.078,'397046',n=5)
                            for u in sides:leaf((.28,-l*.6,0),.61,(0,0,114*u),jade)
                            gem(.12,-l,0,.22,.48,light,.77)
    for z in np.arange(-d+.5,d,1):
        box((0,.017,z),(5.52,.034,.954),skin,'826041' if int(z+.5)%4 else metal)
        for s in sides:box((s*2.42,.043,z),(.24,.021,.24),skin,trim)
    for r,c in [(5,metal),(5.53,trim),(8.7,iron),(9.1,trim)]:
        band(r,.19,.06,c,n=44)
    for a in range(12):
        with b.at(r=(0,a*30,0)):
            b.prism([(0,5.85),(-.62,7.41),(0,8.57),(.62,7.41)],.042,.058,skin,metal)

    if j==4:
        for a in range(16):
            with b.at(r=(0,(a+.5)*22.5+({7:-4.5,8:4.5}.get(a,0)),0)):
                with b.at((0,0,-19.55)):
                    tube([(0,0,0),(.41,2,0),(-.74,9,0),(0,12,.36),(0,17,2.2)],[1.58,1.14,.87,1.17,.61],'293039','junglebark',9,cap=True)
                    b.colbox((0,5,0),(2.13,10,2.23))
                    spray((0,13,.53),3,11)
                    if a not in (0,7,8,15):spray((0,.15,1),1.63,7)
        bud(h)
        for i in range(13):
            with b.at(r=(0,i*360/13,0)):
                tube([(0,15.64,1),(0,13.62,10),(0,16.8,19.8)],.12,'246444',n=5)
                gem(0,13.15,10.1,.24,.68,light,.81)
    else:
        for s in sides:
            with b.at((s*11.68,0,0),(0,-90*s,0)):
                block((0,.67,0),(13,1.34,3.6),skin,iron,.14)
                box((0,1.27,0),(13.24,.28,3.81),skin,metal,.06)
                for x in [-5.4,-2.7,0,2.7,5.4]:
                    if j==0:jar(x,1.4,.52,1.31)
                    if j==2:
                        for y in [1.4,3.65,5.91]:
                            box((x,y,0),(2.7,.22,2.64),skin,metal)
                            box((x+1.3,y+1,0),(.18,2.2,2.64),skin,metal)
                            for z in [-.61,.61]:
                                turn([(.51,0),(.62,.44),(.57,1.31),(.39,1.64)],['338673',plum,deep][int(b.r.integers(3))],'marble',8,(x+z,y+.12,.22))
                                gem(x+z,y+.91,.81,.22,.38,hot if b.r.random()<.5 else light,.79)
                                box((x+z,y+1.85,.22),(.94,.24,.99),skin,trim)
                    if j in [1,3]:spray((x,1.38,.42),1.53,11)
                if j==1:
                    for k in range(4):
                        x=3*k-4.5
                        tube([(x,1,-1),(x,5+k,-1),(x,6+k,0),(x+.6,6+k,2),(x+1,5+k,2)],[.36,.32,.31,.28,.45],metal,n=8,cap=True)
                        for y in [3,4]:turn([(.43,0),(.43,.26)],trim,n=8,p=(x,y,-1))
                        for y in range(3):gem(x+.98,3.3+k+.61*y,2,.134,.27,mint,.85)
        if j==1:
            b.mark('spin',(0,11.4,-6.58))
            for u in sides:tube([(u*6,7,-10),(u*4,9,-8.2),(0,11.4,-7.93)],.29,metal)
            rod((0,11.4,-14),(0,11.4,-6.58),.54,metal)
        if j==3:
            with b.at((0,0,-d+1.6)):
                flytrap()
                for s in sides:
                    tube([(s*7,0,.1),(s*6,3,.18),(s*5,6,.68),(s*4.7,8.3,1.28),(s*2,10,1.5)],[.62,.56,.36,.51,.31],jade,n=7)
                    for a in range(7):
                        leaf((s*(6.78-.29*a),1.4+a,1.08),1.14,(39,0,(-1)**a*54),jade if a%2 else '308966')
            for k in range(8):
                with b.at(r=(0,k*45,0)):
                    gem(0,14.5,8,.43,.77,light,.65)
                    rod((0,14.5,8),(0,18.3,8),.061,metal,n=5)
                    turn([(.51,0),(.14,.36)],metal,n=7,p=(0,14.83,8))
        if j==2:
            for s in sides:
                with b.at((s*11.7,0,0),(0,-90*s,0)):
                    box((0,8.2,0),(14,.56,3.13),skin,metal,.091)
                    for x in [-6.77,6.77]:
                        box((x,4.79,1.06),(.48,7.17,.86),skin,iron,.07)
                    with b.at((0,8.34,1.8)):
                        disc(0,0,0,1.15,.45,iron,n=12)
                        seal(.83)


atlas=None
def textured(tree,m,ds,v,n,rgb,mat,emit,col,shade):
    global atlas
    # Generate the same albedo patterns as the game and sample the kit UVs.
    if atlas is None:
        import textures
        atlas=bpy.data.images.new('pigments',width=2048,height=2048,float_buffer=True)
        keys='brick junglebark flagstone basalt brushed castle planks bark marble obsidian snow sand fabric gold'.split()
        pix=np.ones((2048,2048,4),'f')
        for i,key in enumerate(keys):
            ar=textures.make(key)[0][:,:,:3].astype(float)/255
            u=i%4*512;v0=i//4*512
            pix[v0:v0+512,u:u+512,:3]=np.clip(ar/ar.mean()**.82,.19,1.4)**1.6
        atlas.pixels.foreach_set(pix.ravel());atlas.update()
        atlas['keys']=keys
    lookup={L[key]:i for i,key in enumerate(atlas['keys'])}
    layer=np.array([lookup.get(int(l),15) for l in mat[:,0]])
    for key,val in [('coord',np.concatenate([a['uv'] for a in ds]).reshape(-1,2)),('tile',np.c_[layer%4,layer//4])]:
        a=m.uv_layers.new(name=key)
        a.uv.foreach_set('vector',np.asarray(val,'f').ravel())
    w=tree.nodes.new;link=tree.links.new
    uv=w('ShaderNodeUVMap');uv.uv_map='coord'
    tile=w('ShaderNodeUVMap');tile.uv_map='tile'
    def vec(a,action,d=None):
        x=w('ShaderNodeVectorMath');x.operation=action;link(a,x.inputs[0])
        if d is not None:
            if isinstance(d,float):x.inputs[1].default_value=(d,d,d)
            else:link(d,x.inputs[1])
        return x.outputs[0]
    im=w('ShaderNodeTexImage');im.image=atlas
    link(vec(vec(vec(uv.outputs[0],'FRACTION'),'ADD',tile.outputs[0]),'MULTIPLY',.25),im.inputs[0])
    fill=np.array([[.12,.24,.48],[.26,.18,.24],[.19,.22,.34]][t])*shade
    fill*=.5 if mode=='far' else 1
    for j,x,z,wd,d,h,dx in plan():
        lamps=[((x,h*.47,z),['98dbff','ffe2ab','80efcd'][t],11,1.17)]
        if t==2:
            lamps.extend([((x+s*11,4,z),'ff85e5',7,1.55) for s in sides])
        if t==0:
            lamps.extend([((x+s*10,3,z),'43edff',7,1.41) for s in sides])
            if j==3:lamps.append(((x-10,4,z),'ff7126',7,4))
            if j==4:lamps.append(((x,13,z),'ffb35c',9,3))
        if t==1:
            lamps.extend([((x+s*9,7,z),'ffd87a',8,1.53) for s in sides])
            if j==4:lamps.append(((x,7,z),'ffe197',8,4))
        for key,p in b.anchor.items():
            if key.startswith(('warm','cool')) and abs(p[2]-z)<d:
                lamps.append((p,'ffbd60' if key.startswith('warm') else '88dffa',4,3.7))
        mask=abs(v[:,2]-z)<d+6
        for p,c,r,pow in lamps:
            delta=p-v[mask];dist=np.linalg.norm(delta,axis=1)[:,None]
            nd=np.sum(n[mask]*delta,axis=1)[:,None]/(dist+.1)
            fill[mask]+=hexc(c)*pow*(.22+np.maximum(0,nd))/(1+(dist/r)**3)
    a=m.color_attributes.new(name='ink',type='FLOAT_COLOR',domain='POINT')
    a.data.foreach_set('color',np.c_[rgb*(fill*col[:,3:]**1.25+emit*3.25),np.ones(len(v))].astype('f').ravel())
    ink=w('ShaderNodeVertexColor');ink.layer_name='ink'
    result=w('ShaderNodeEmission');link(vec(ink.outputs[0],'MULTIPLY',im.outputs[0]),result.inputs[0])
    return result.outputs[0]



D.textured=textured

def exported_checks():
    import json,struct
    D.audit()
    for i,name in enumerate(names):
        palette(i);reset()
        for suffix in ['', '_gate','_spin']:
            fn='dp_'+name+suffix
            ds=D.read(fn);lod=D.read(fn,'far')
            for part in ds+lod:
                assert np.isfinite(part['p']).all() and np.isfinite(part['n']).all()
                assert part['u2'][...,0].min()>=1
                assert part['c'][...,:3].max()<=.75
                if t==0:
                    ice=part['u2'][...,0]==L['marble']
                    assert np.max(part['c'][ice,:3],initial=0)<=.6
            raw=open(os.path.join(D.GAME,'models',fn+'.glb'),'rb').read()
            info=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
            if suffix!='_spin':assert any(u['name']=='col' for u in info['nodes'])
            if not suffix:
                mesh=next(node['mesh'] for node in info['nodes'] if node['name']=='col')
                pr=info['meshes'][mesh]['primitives'][0]
                def getdata(k,dtype,n):
                    ac=info['accessors'][k]
                    chunk=info['bufferViews'][ac['bufferView']]
                    start=28+struct.unpack_from('<I',raw,12)[0]+chunk['byteOffset']
                    return np.frombuffer(raw,dtype,ac['count']*n,offset=start)
                vertices=getdata(pr['attributes']['POSITION'],'f4',3).reshape(-1,3)
                b.col=[vertices[getdata(pr['indices'],'u4',1)].reshape(-1,3,3)]
                b.k['s']=ds
                validate()
                clearance()
            if suffix=='_gate':
                verts=np.concatenate([d['p'] for d in ds]).reshape(-1,3)
                assert np.allclose(verts.min(0)[:2],[-3,0]) and np.allclose(verts.max(0)[:2],[3,6])
        assert [sum(k.startswith('foe'+str(j)) for k in b.anchor) for j in range(1,5)]==[3,4,4,5]
        assert all(2<=p[1]<=5 for k,p in b.anchor.items() if k.startswith(('warm','cool')))
        print('material, gate, lamp and encounter checks passed',name)
def clearance():
    # Sample a full 18 m fighting circle, then follow both bends to the next gate.
    c=np.concatenate(b.col).reshape(-1,3)
    tree=BVHTree.FromPolygons(c.tolist(),np.arange(len(c)).reshape(-1,3).tolist(),all_triangles=True)
    for j,x,z,w,d,h,dx in plan():
        for r in np.arange(0,9.01,.3):
            for a in np.arange(0,tau,.04):
                v=(x+r*sin(a),3,z+r*cos(a))
                p=tree.ray_cast(v,(0,-1,0),3.1)[0]
                assert p and abs(p.y)<.006,(j,v,p)
        if dx:
            path=[(x,z-d+2),(x,z-d-5),(x+dx,z-d-5),(x+dx,z-d-12)]
            for A,B in zip(path,path[1:]):
                for X,Z in np.linspace(A,B,28):
                    for a in np.arange(0,tau,.24):
                        v=(X+2.94*sin(a),5.95,Z+2.94*cos(a))
                        p=tree.ray_cast(v,(0,-1,0),6)[0]
                        assert p and abs(p.y)<.006,(j,v,p)

def turning_space():
    # Mesh intersections with the central axle are intentional.
    good=[]
    for t0,nm in enumerate(names):
        palette(t0);reset()
        def tri(ds):
            return np.concatenate([a['p'] for a in ds])
        def tree(p):
            p=p.reshape(-1,3)
            return BVHTree.FromPolygons(p.tolist(),np.arange(len(p)).reshape(-1,3).tolist(),all_triangles=True)
        room=tri(D.read('dp_'+nm))
        rotor=tri(D.read('dp_'+nm+'_spin'))
        center=np.array(b.anchor['spin'])
        room=room-center
        radius=np.linalg.norm(rotor.reshape(-1,3),axis=1).max()
        room=room[((room.min(1)<radius)&(room.max(1)>-radius)).all(1)]
        axis=1 if t0==0 else 2
        radial=np.delete(room,axis,axis=2)
        room=room[np.max(np.linalg.norm(radial,axis=2),axis=1)>.62]
        fixed=tree(room)
        from kit import rot
        hits=set()
        for a in range(0,360,10):
            r=rot(0,a,0) if axis==1 else rot(0,0,a)
            hits.update(i for i,k in fixed.overlap(tree(rotor@r.T)))
        print(nm,'fixed triangles touched outside axle',len(hits))
        if hits:
            collision=room[sorted(hits)]
            print(collision.min((0,1)),collision.max((0,1)),collision[:2])
        good.append(not hits)
    assert all(good),good

def inspect():
    D.setup(dict(block=272,study=416,far=328,tour=800,proof=432).get(mode,448))
    if mode in ('tour','far','close'):D.readback()
    else:
        D.show(b.k['s']+b.detv.get('s',[]))
        if 'spin' in b.anchor:
            prev=b.k;b.k=b.cur={}
            with b.at(b.anchor['spin']):spin()
            D.show(b.k['s']);b.k=b.cur=prev
    views=[]
    for j,x,z,w,d,h,dx in plan():
        sx=[(0,-1.6,0,1.3,0),(0,1.74,0,-1.7,0),(0,0,-1.75,0,0)][t][j]
        views.append(((x+sx,1.75,z+d-(4 if j==0 else 1)),(x-sx*1.6,((8 if (j==3 or j==1) else 6) if j<4 else (4.1 if t==1 else 11)),z-6),16))
        if mode=='block' and dx:
            views.extend([((x,1.75,z-d+1),(x+dx*.28,2,z-d-6),16),((x,1.75,z-d-5),(x+dx,2,z-d-8),16),((x+dx,1.75,z-d-5),(x+dx,3,z-d-13),16)])
        elif mode in ('tour','study','close','proof'):
            s=[[1,-1,1,-1,1],[1,-1,1,1,-1],[1,-1,1,-1,1]][t][j]
            target=[[(10,4,-7),(12,6,-3),(12,7,0),(-13,4,-1),(3,19,-6)],
                    [(13,7,-1),(-14,8,-1),(6,13,-4),(13,5,-3),(-9,4,-14)],
                    [(11,3,-3),(-11,5,-3),(11,4,-1),(0,10,-10),(3,14,-5)]][t][j]
            a,y,c=target
            views.append(((x,1.8,z),(x+a,y,z+c),15))
            if t==0 and j==1:views[-1]=((x-1.6,1.8,z),(x+12,5.48,z-3),16)
            if t==1 and j==1:views[-1]=((x,1.8,z+2.8),(x-16,8.67,z),16)
            if t==2 and j==4:views[-1]=((x+2,1.8,z+1.64),(x,14,z-4.9),14)
            if t==1 and j==4:views[-1]=((x-1.8,2,z-1.2),(x-9,5,z-14),14)
        if mode=='study':D.lamp((x,9,z),['76daff','ffcc83','8dfff1'][t],2600)
    if mode=='study':
        for k,p in b.anchor.items():
            if k.startswith(('warm','cool')):D.lamp(p,'ffaf57' if k.startswith('warm') else '66ccff',650)
    D.sheet(views,4 if mode=='block' else 2,mode+'_'+names[t])
    if mode=='tour':
        from PIL import Image
        with Image.open(os.path.join(out,'tour_'+names[t]+'.jpg')) as sheet:
            sheet.resize((960,1440),Image.Resampling.LANCZOS).save(os.path.join(out,'check_'+names[t]+'.jpg'),quality=91)
def main():
    global far
    if mode=='audit':exported_checks();return
    if mode=='sweep':turning_space();return
    for i,name in enumerate(names):
        if args[1:] and name not in args[1:]:continue
        palette(i);reset()
        if mode=='gate':
            shutter()
            with b.far():box((0,3,0),(6,6,.54),skin,metal)
            save(name+'_gate')
            continue
        if mode not in ('tour','far','close'):rooms()
        if mode=='proof':
            import traceback
            try:validate()
            except AssertionError:traceback.print_exc()
        if mode in ('build','count'):
            validate()
            clearance()
            D.far=far=True
            with b.far():rooms()
            D.far=far=False
            if mode=='build':save(name)
            for suffix,fn in [('_gate',shutter),('_spin',spin)]:
                reset();fn()
                with b.far():
                    if suffix=='_gate':box((0,3,0),(6,6,.54),skin,metal)
                    elif t==0:rod((0,-2,0),(0,2,0),1.55,metal,cap=True)
                    else:disc(0,0,0,2.8,.6,metal,n=12)
                if mode=='build':save(name+suffix)
                else:print(suffix,count(b.k))
        else:inspect()
if __name__=='__main__':main()

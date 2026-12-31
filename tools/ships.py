"""Vessels and tidal works of the Dawn Ray fleet. All distances in metres."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from math import pi,sin,cos,sqrt,degrees,atan2,hypot,ceil
from kit import B,frame

P,W,M,F,G='paint','planks','brushed','fabric','gold'
ink,iron,blue,sea,foam='182337','34445b','143653','087783','51c5b9'
honey,sun,bronze,red='ebb056','ffdb83','a36239','cc4334'
pine,oak,deck,bone='885039','cb8750','ffe0aa','fff1c8'
tar,light,ice='392c35','ffb344','53fff0'
both=(-1,1)

def end(b,name,ao):
    def size(k): return sum(len(d['p']) for ds in k.values() for d in ds)
    a=np.concatenate([d['p'] for d in b.k['s']+b.detv.get('s',[])]).reshape(-1,3)
    print('sh_'+name,'near',size(b.k)+size(b.detv),'far',size(b.farv),'bounds',a.min(0).round(2),a.max(0).round(2),flush=True)
    b.save('sh_'+name,ao,24,ground=name in ['crane','lighthouse_small'])

def beam(b,p,q,w,color,h=None,l=P,cap=True,col=False):
    p,q=np.array(p),np.array(q)
    x,y,d=frame(q-p)
    x*=w*.5
    y*=(h or w)*.5
    V=[v+x*i+y*j for v in (p,q) for i,j in ((1,1),(-1,1),(-1,-1),(1,-1))]
    with b.collide(col):
        b.poly(V,[(k,(k+1)%4,(k+1)%4+4,k+4) for k in range(4)]+([(0,1,2,3),(4,5,6,7)] if cap else []),l,color)

def rod(b,p,q,r,color=tar,n=5,l=P,cap=False,r2=None,e=0):
    b.cyl(p,q,r,r2,l,color,n,cap=cap,emit=e)
def line(b,points,r,color=tar,n=4,l=P):
    for p,q in zip(points,points[1:]): rod(b,p,q,r,color,n,l)
def collar(b,p,r,h,c=honey,n=8,l=M):
    x,y,z=p
    rod(b,(x,y-h/2,z),(x,y+h/2,z),r,c,n,l,True)
def profile(b,xy,z,d,c,l=P,e=0):
    with b.at((0,0,z)): b.extr(xy,d,l,c,emit=e)
def panel(b,ps,c,l=F,e=0,double=True):
    face=list(range(len(ps)))
    b.poly(ps,[face,[face[0]]+face[:0:-1]] if double else [face],l,c,emit=e,orient=False)
def sheet(b,a,d,c,l=F,e=0,double=True):
    for i in range(len(a)-1):
        panel(b,[a[i],a[i+1],d[i+1],d[i]],c[i] if isinstance(c,list) else c,l,e,double)
def prism_ring(b,a,d,c,l=P,first=False,last=False,e=0):
    n=len(a)
    faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    if first: faces.append(tuple(range(n)))
    if last: faces.append(tuple(range(n,2*n)))
    b.poly(a+d,faces,l,c,emit=e)

def hoop(b,p,r,w,d,c,n=16,l=M,e=0):
    # axial ring, normal +Z
    def row(a):
        return [p+np.array([cos(a)*x,sin(a)*x,z]) for x,z in [(r-w,-d),(r+w,-d),(r+w,d),(r-w,d)]]
    for i in range(n): prism_ring(b,row(2*pi*i/n),row(2*pi*(i+1)/n),c,l,e=e)

def steps(b,p,yaw,width,rise,run,count,c=deck):
    with b.at(p,(0,yaw,0)):
        dy,dz=rise/count,run/count
        for i in range(count):
            b.box((0,(i+.5)*dy,-(i+.5)*dz),(width,dy,dz+.012),W,c if i%2 else 'ffcb8b')
        for s in both:
            beam(b,(s*(width/2-.1),-.21,0),(s*(width/2-.1),rise-.21,-run),.18,pine,.36)
        with b.at((0,rise/2,-run/2),(degrees(atan2(rise,run)),0,0)):
            b.colbox((0,-.065,0),(width,.25,hypot(run,rise)+.24))

def lamp(b,p,k=1,mark=True):
    with b.at(p,k=k):
        b.lathe([(.16,-.47),(.34,-.32),(.34,-.24)],M,ink,6,smooth=False)
        b.lathe([(.27,-.27),(.355,.3)],P,light,6,smooth=False,emit=.92,cap=False)
        b.lathe([(.435,.28),(.39,.37),(.09,.64)],M,blue,6,smooth=False)
        collar(b,(0,.67,0),.092,.18,honey,6)
        for a in range(0,360,120):
            with b.at(r=(0,a,0)): rod(b,(.27,-.3,0),(.36,.32,0),.041,bronze,4)
        if mark:b.mark('warm',(0,0,0))


# Stations are z, half breadth, sheer deck. The plank keel follows the rake.
stations=[(-20,3.25,7),(-17,4.66,7),(-11,5.32,7),(-11,5.32,4),
          (-5,5.65,4),(3,5.7,4),(8,5.38,4),(11,4.95,4),(11,4.95,5.6),
          (15,3.83,5.6),(18,2.12,5.6),(20,.19,5.6)]
def big_hull(b,sky,far=False):
    ss=stations
    def lower(z,w):
        k=max(0,abs(z)-13)
        zd=z-k*(.53 if z>0 else -.36)
        return [(w,4,z),(w*1.035,2.54,z),(w*1.024,.92,z-.07*k*np.sign(z)),
                (w*.89,-.62,z-.20*k*np.sign(z)),(w*.54,-2.56+.18*k,zd),(.18,-3.46+.21*k,zd)]
    a=[(z,w) for z,w,y in ss if y==4 or abs(z)>11]
    for i,((z,w),(Z,v)) in enumerate(zip(a,a[1:])):
        u,t=lower(z,w),lower(Z,v)
        rings=[p+[(-x,y,j) for x,y,j in p[::-1]] for p in (u,t)]
        if not far:
            with b.collide():
                old=b.cur;b.cur={}
                prism_ring(b,*rings,blue,first=i==0,last=i==len(a)-2)
                b.cur=old
        for s in both:
            with b.at(k=(s,1,1)):
                for j,col in enumerate([blue,sea if sky else '235666',ink,'833d32' if not sky else bronze,'542b2b' if not sky else blue]):
                    panel(b,[u[j],t[j],t[j+1],u[j+1]],col,P,double=False)
                if not far:
                    for j,c,h in [(1,honey,.14),(2,bronze,.2),(3,red if not sky else honey,.14)]:
                        beam(b,u[j],t[j],.155,c,h,M,False)
        panel(b,[rings[0][5],rings[1][5],rings[1][6],rings[0][6]],tar,P,double=False)
        if i in (0,len(a)-2):
            ring=rings[0 if i==0 else 1]
            # positive X down around to -X up faces aft
            panel(b,ring if i==0 else ring[::-1],blue,P,double=False)
    rail=1.54 if sky else 1.22
    for (z,w,y),(Z,v,Y) in zip(ss,ss[1:]):
        if z==Z:
            b.box((0,(y+Y)/2,z),(2*w,abs(y-Y),.12),P,blue)
            if not far:b.colbox((0,(y+Y)/2,z),(2*w,abs(y-Y),.1))
            continue
        with b.collide(not far):
            b.prism([(-w,z),(w,z),(v,Z),(-v,Z)],3.78 if y==4 else 3.99,y,W,deck)
        for s in both:
            with b.at(k=(s,1,1)):
                if y>4:
                    panel(b,[(w+.01,3.97,z),(w+.01,y,z),(v+.01,y,Z),(v+.01,3.97,Z)],blue if z<0 else sea,P,double=False)
                railspan(b,(w,y,z),(v,y,Z),rail,far)
                if not far and y>4:
                    beam(b,(w,4,z),(v,4,Z),.32,bronze,.28,M)
    for z,w,y in [ss[0],ss[-1]]:
        railspan(b,(-w,y,z),(w,y,z),rail,far)
    for z,w,y,ang in [(-11,5.32,7,0),(11,4.95,5.6,180)]:
        for s in both:
            with b.at(k=(s,1,1)):
                railspan(b,(0,y,z),(2.35,y,z),rail,far)
                railspan(b,(w-.51,y,z),(w,y,z),rail,far)
                if not far:
                    run=4.75 if z<0 else 2.85
                    steps(b,((2.35+w-.51)/2,4,z-(run if z>0 else -run)),ang,w-2.86,y-4,run,14 if z<0 else 8)
                    for x in [2.36,w-.51]:
                        q=(x,4+rail,z-np.sign(z)*run)
                        beam(b,(x,y+rail,z),q,.14,honey,.14,M,col=True)
                        beam(b,q,(q[0],4,q[2]),.17,pine)
    if not far:
        for s in both:
            with b.at(k=(s,1,1)):
                beam(b,(2.35,7,-11),(2.35,4,-6.25),.17,bronze)
                rod(b,(.167,4.989,-10.84),(.167,4.989,-10.59),.114,honey,6,M,True)
                b.box((.47,4.23,-10.758),(.919,.134,.076),M,bronze)
                beam(b,(.98,4,-10.88),(.98,6.39,-10.88),.16,honey)
        b.box((0,5.15,-10.9),(1.87,2.3,.19),W,oak)
        b.box((0,6.35,-10.83),(2.4,.22,.32),M,bronze)
        b.box((0,5.6,-10.795),(1.45,.44,.05),P,light,emit=.7)
        b.box((0,5.15,-10.75),(.08,2.3,.08),M,iron)

def railspan(b,p,q,h,far):
    p,q=np.array(p),np.array(q)
    L=np.linalg.norm(q-p)
    up=np.array([0.,1,0])
    beam(b,p,q,.44,honey,.23,M,False)
    if far:return
    beam(b,p+up*.27,q+up*.27,.26,blue,.46,col=False)
    beam(b,p+up*h,q+up*h,.25,honey,.15,M)
    beam(b,p+up*(h-.15),q+up*(h-.15),.17,pine,.17,P,False)
    k=b.cur;b.cur={}
    beam(b,p+up*h*.5,q+up*h*.5,.22,ink,h,col=True)
    b.cur=k
    for t in np.arange(0,1,1/ceil(L/1.32)):
        a=p+(q-p)*t
        beam(b,a+up*.38,a+up*h,.17,bronze,.17,M,False)

def gallery(b,far):
    # A bowed, cantilevered seven-light stern.
    def ring(y,m):
        return [(x*m,y,z) for x,z in [(-4.33,-19.7),(-3.8,-20.88),(-2.24,-21.4),(2.24,-21.4),(3.8,-20.88),(4.33,-19.7),(3.44,-18.25),(-3.44,-18.25)]]
    layers=[(3.32,.75),(4.31,1),(4.56,1.04),(6.62,1.04),(6.86,1.1),(7.035,.94)]
    for i,c in enumerate([blue,honey,ink,honey,sea]):
        prism_ring(b,ring(*layers[i]),ring(*layers[i+1]),c,M if c==honey else P,i==0,i==4)
    for x in range(-3,4):
        with b.at((np.sign(x)*[0,1.39,3.07,4.19][abs(x)],4.64,[-21.46,-21.46,-21.21,-20.42][abs(x)]),(0,0 if abs(x)<2 else -x*9 if abs(x)==2 else -x*21,0)):
            profile(b,[(-.493,0),(.493,0),(.493,1.36),(0,1.78),(-.493,1.36)],0,.21,light,P,.83)
            if far:continue
            b.box((0,.84,-.124),(.084,1.77,.10),M,bronze)
            b.box((0,.93,-.127),(1.014,.1,.11),M,bronze)
            beam(b,(-.675,-.16,0),(-.675,2.1,0),.19,honey,.33,M)
            if x==3:beam(b,(.675,-.16,0),(.675,2.1,0),.19,honey,.33,M)
    if far:return
    for s in both:
        with b.at(k=(s,1,1)):
            beam(b,(2.8,1.55,-19.74),(3.36,4.54,-21.17),.45,bronze,.54,M)
            lamp(b,(3.19,8.97,-20),1.32)
            collar(b,(3.19,7.82,-20),.19,1.56,bronze)
            for z,w,ang in [(-17.73,4.37,23),(-15.76,4.87,6),(-14.17,5.04,6),(-12.58,5.21,6)]:
                with b.at((w,4.64,z),(0,90-ang,0)):
                    profile(b,[(-.55,0),(.55,0),(.55,1.26),(0,1.74),(-.55,1.26)],.04,.2,light,P,.69)
                    b.box((0,.85,.16),(.093,1.75,.10),M,bronze)
                    b.box((0,.82,.17),(1.17,.12,.1),M,bronze)
                    b.box((.75,.91,.04),(.21,2.75,.39),M,honey)
            for j in range(3):
                beam(b,(.36,7.25,-21.5),(1.35+j*.99,8.73-j*.48,-21.16),.2,honey,.24,M)
    hoop(b,(0,7.65,-21.38),.87,.14,.16,honey,12)
    profile(b,[(0,6.29),(.51,7.69),(0,9.21),(-.51,7.69)],-21.42,.38,foam,M)

def beast(b,far):
    # Lantern-jawed tide drake, local Z runs toward the nose.
    with b.at((0,4.25,19.35),k=(1.14,1.12,1.05)):
        def curve(seq,c,n=7,l=M):
            b.loft([((0,y,z),w,h) for z,y,w,h in seq],l,c,n,False)
        curve([(-.84,-2.2,1,.81),(.45,-.24,.88,.93),(1.15,1.71,.69,.84),(2.32,2.44,.76,.72),(3.55,2.44,.5,.44),(4.18,2.72,.42,.32)],honey)
        if far:return
        curve([(1.25,1.87,.66,.55),(2.71,1.65,.57,.23),(3.86,1.77,.31,.12)],bronze)
        for s in both:
            with b.at(k=(s,1,1)):
                b.loft([((x,y,z),r,r) for x,y,z,r in [(.47,2.75,2.4,.38),(.83,3.35,1.52,.29),(1.24,3.44,.37,.187),(1.43,4.1,-.52,.018)]],M,bone,5,False)
                for i in range(3):
                    y=2.42-.64*i
                    b.loft([((.48,y,1.52-i*.25),.3,.45),((1.29,y+.04,.36-i*.31),.17,.41),((1.75,y+.56,-.76-i*.31),.015,.025)],P,red if i==1 else sea,5,False)
                rod(b,(.53,2.51,2.64),(.79,2.51,2.64),.34,ink,7,M,True)
                rod(b,(.78,2.51,2.64),(.84,2.51,2.64),.183,ice,6,P,True,e=1.3)
                rod(b,(.72,2.87,2.06),(.8,2.71,3.09),.19,bronze,5,M,True,.071)
                rod(b,(.246,2.74,3.82),(.43,2.79,4.025),.112,tar,5,M,True,.082)
                rod(b,(.41,2.39,3.72),(.4,1.84,3.62),.137,bone,5,P,False,.01)
        curve([(-.2,-1.88,.56,.49),(.98,-.48,.58,.49),(1.42,.67,.54,.37),(2.21,1.56,.46,.27)],bone,6)
        for i in range(3):
            rod(b,(0,2.68,2.33-i*.55),(0,3.77+.32*i,1.98-i*.87),.29,red,5,P,False,.02)

def ports(b,sky):
    for s in both:
        with b.at(k=(s,1,1)):
            for z in np.arange(-14,14.1,3.5):
                w=np.interp(z,*zip(*[(z,w) for z,w,y in stations]))
                ang=degrees(atan2(np.interp(z+1,*zip(*[(z,w) for z,w,y in stations]))-np.interp(z-1,*zip(*[(z,w) for z,w,y in stations])),2))
                with b.at((w*1.037,1.77,z),(0,90-ang,0)):
                    if sky:
                        profile(b,[(-1.,0),(0,.61),(1.,0),(0,-.61)],0,.23,honey,M)
                        profile(b,[(-.67,0),(0,.39),(.67,0),(0,-.39)],.12,.085,ice,P,1.1)
                    else:
                        b.box((0,0,0),(1.48,1.29,.17),M,bronze)
                        b.box((0,0,.09),(1.21,1.02,.08),P,ink)
                        with b.at((0,.72,.44),(-14,0,0)):
                            b.box((0,0,0),(1.48,.15,1.02),P,red)
                        rod(b,(0,0,0),(0,0,.83),.326,iron,7,M,False,.25)
                        rod(b,(0,0,.76),(0,0,.94),.292,ink,7,M,True)

def banner(b,p,size):
    with b.at(p,k=size):
        a=[(0,.12,0),(.36,.19,-1.7),(.25,-.12,-3.26),(-.31,.32,-5.25)]
        d=[(0,-1.12,0),(.36,-1,-1.7),(.25,-1,-3.26),(-.31,-.52,-5.25)]
        sheet(b,a[:3],d[:3],red)
        m=(0,-.37,-4)
        for t in [a,d]:panel(b,[t[2],t[3],m],red)
        panel(b,[a[2],m,d[2]],red)

def square_sail(b,y,z,w,h,turn,dark,crest,far):
    with b.at((0,y,z),(0,turn,0)):
        rod(b,(-w*1.11,0,0),(w*1.11,0,0),.16,pine,6,P,True)
        def pt(u,t):
            return (w*u*(1+.041*t-.096*sin(t*pi)), -h*t+.125*h*t*(1-u*u)-.13,
                    .13+h*(.06*t+.275*sin(pi*t))*(1-.57*u*u))
        U=[-1,-.88,-.5,0,.5,.88,1] if not far else [-1,0,1]
        T=[0,.24,.48,.73,.91,1] if not far else [0,.53,1]
        for a,d in zip(T,T[1:]):
            cols=[(honey if a==.91 else sea) if i in (0,len(U)-2) else
                  (honey if a==.91 and dark else red if a==.91 else blue if dark else bone)
                  for i in range(len(U)-1)]
            sheet(b,[pt(u,a) for u in U],[pt(u,d) for u in U],cols if not far else (sea if dark else bone))
        if far:return
        for s in both:
            line(b,[(0,1.4,-.52),(s*w*1.054,0,0),pt(s,1)],.054)
            rod(b,(s*w,0,0),(s*w*1.098,0,0),.19,honey,6,M,True)
        if crest:
            # Map the emblems exactly to the triangles of the cloth.
            def decal(poly,c):
                if sum(x*Y-X*y for (x,y),(X,Y) in zip(poly,poly[1:]+poly[:1]))<0:poly=poly[::-1]
                for i,(u,v) in enumerate(zip(U,U[1:])):
                    for a,d in zip(T,T[1:]):
                        for tri in [[(u,a),(v,a),(v,d)],[(u,a),(v,d),(u,d)]]:
                            out=poly
                            for (x,y1),(X,Y) in zip(tri,tri[1:]+tri[:1]):
                                src,out=out,[]
                                def test(p):return (X-x)*(p[1]-y1)-(Y-y1)*(p[0]-x)
                                for r,q in zip(src,src[1:]+src[:1]):
                                    f,g=test(r),test(q)
                                    if f>=0:out.append(r)
                                    if (f<0<g or g<0<f):out.append(tuple(m+(n-m)*f/(f-g) for m,n in zip(r,q)))
                            if len(out)<3:continue
                            xyz=np.array([pt(*r) for r in tri])
                            xf=np.linalg.solve(np.c_[tri,np.ones(3)],xyz)
                            Q=np.c_[out,np.ones(len(out))]@xf
                            # Reverse parametric winding on the windward surface.
                            for s in both:panel(b,(Q+[0,0,.024*s])[::-s],c,F,double=False)
            c=sun if dark else sea
            for s in both:
                decal([(0,.32),(.67*s,.16),(.46*s,.346),(.17*s,.427)],c)
                decal([(.155*s,.46),(.438*s,.39),(.255*s,.524),(.135*s,.55)],c)
            decal([(0,.342),(.127,.44),(0,.785),(-.127,.44)],bone if dark else red)
            decal([(0,.074),(.077,.189),(0,.282),(-.077,.189)],red if dark else honey)


def mast(b,z,base,top,tn,far):
    rod(b,(0,base,z),(0,top,z),.425,pine,8 if not far else 5,P,True,.15)
    banner(b,(0,top-.13,z),1.1 if top>30 else .81)
    if far:return
    for y,r,h,c in [(base+.26,.65,.52,ink),(base+.58,.56,.16,honey),(base+1,.47,.16,bronze),
                     (tn-.67,.32,.49,ink),(tn+.33,.36,.21,honey),(top,.23,.29,honey)]:
        collar(b,(0,y,z),r,h,c)
    b.lathe([(.35,-.87),(1.24,-.18),(1.27,.29)],P,blue,9,(0,tn,z),False)
    collar(b,(0,tn+.29,z),1.32,.18,honey,9)
    b.colbox((0,base+2,z),(.77,4,.77))

def rig(b,far):
    rod(b,(0,5.72,16),(0,10.67,26.32),.29,pine,7,P,True,.12)
    for z,base,top,nest,sails in [
        (-13.65,7,25.2,16.68,[(22.7,5,5.57,27,False),(16.12,6.31,6.71,27,True)]),
        (-2,4,36.7,21.3,[(34.32,5.43,5.82,12,True),(28,7.83,6.4,12,False),(20.74,10.26,11.26,12,True)]),
        (10,4,30.41,18.94,[(28.2,5.63,8.55,14,True),(18.43,8.36,9.87,14,False)])]:
        mast(b,z,base,top,nest,far)
        for y,w,h,ang,dark in sails:
            square_sail(b,y,z+.5,w,h,ang,dark,h>8,far)
        if far:continue
        for s in both:
            with b.at(k=(s,1,1)):
                bot=np.array([4.92 if z<-10 else 5.35,base+.3,z-1.18])
                peak=np.array([.22,nest-.31,z])
                for d in [-1.21,0,1.21]:
                    rod(b,bot+[0,0,d],peak,.058)
                with b.detail():
                    for t in np.arange(.1,.86,.055):
                        p=peak*t+bot*(1-t)
                        u=np.array([0,0,1.27])*(1-t)
                        rod(b,p-u,p+u,.037,tar,3)
                for y,w,h,ang,dark in sails:
                    if h>6:
                        r=ang*pi/180
                        a=(w*cos(r),y,z+.5-s*w*sin(r))
                        rod(b,a,bot+[0,0,-1],.05)
    rod(b,(0,30.34,10),(0,30.32,12.43),.118,pine,6,P,True,.084)
    for off in (0,5.07):
        a=(0,30.32,12.38-off*.123)
        d=(0,10.61-off*.37,26.25-off*.75)
        q=(0,10.05-off*.28,20.4-off*.427)
        if not far:line(b,[a,d,q,(0,6,17)],.069)
        def t(u,v):
            return (sin(u*pi)*v*1.4,(1-v)*a[1]+v*((1-u)*q[1]+u*d[1]+.63*sin(pi*u)),(1-v)*a[2]+v*((1-u)*q[2]+u*d[2]))
        U=[0,.24,.51,.86,1]
        for j,(u,v) in enumerate(zip(U,U[1:])):
            panel(b,[a,t(u,.89),t(v,.89)],(bone if off==0 else sea) if j<3 else honey)
            panel(b,[t(u,.89),t(u,1),t(v,1),t(v,.89)],red if not off else honey)
    if not far:
        for t in [.15,.36,.69,.93]:
            p=np.array((0,5.72,16))+np.array((0,4.95,10.32))*t
            rod(b,p,p+[0,.108,.225],.312-.15*t,honey,7,M,True)
        line(b,[(0,8,-19.8),(0,25,-13.65),(0,36.4,-2),(0,30,10)],.067)
        for s in both:
            rod(b,(s*3.88,5.6,14.72),(0,10.62,26.24),.062)

def large(b,sky,far):
    big_hull(b,sky,far)
    gallery(b,far)
    beast(b,far)
    if not far:
        ports(b,sky)
        fittings(b,sky)
    if sky: flight(b,far)
    else:rig(b,far)

def galleon():
    b=B()
    with b.at(k=(1,1,.958)):
        large(b,False,False)
        with b.far():large(b,False,True)
    end(b,'galleon',4.7)




def fittings(b,sky):
    for s in both:
        p=(s*3.81,7.89 if sky else 7.55,15.0)
        lamp(b,p,1.05)
        collar(b,(p[0],p[1]-.74,p[2]),.114,.71,bronze,6)
    # Quarterdeck compass in a gimballed bronze binnacle.
    with b.at((0,7,-16.55)):
        b.lathe([(.76,0),(.78,.21),(.45,.37),(.37,1.01),(.68,1.18),(.68,1.32)],P,blue,8,smooth=False)
        collar(b,(0,1.32,0),.73,.17,honey,8)
        b.lathe([(.58,1.4),(.48,1.69),(.21,1.86),(.04,1.89)],P,ice if sky else foam,7,smooth=False,emit=.72 if sky else .15)
        hoop(b,(0,1.51,0),.79,.067,.063,honey,10)
        b.colbox((0,1,0),(1.32,2,1.32))
    # Flush hatch grating and bollards, fixed capstan on the forecastle.
    b.box((0,4.046,3.28),(3.4,.1,4.29),P,ink)
    for s in both:
        b.box((1.71*s,4.09,3.28),(.21,.18,4.65),M,bronze)
        b.box((0,4.09,3.28+s*2.21),(3.24,.18,.23),M,bronze)
        for z in (-18.12,15.21):
            x=(3.24 if z<0 else 2.81)*s
            y=7 if z<0 else 5.6
            collar(b,(x,y+.36,z),.22,.74,ink,6)
            collar(b,(x,y+.74,z),.31,.18,honey,6)
    for i in range(-4,5):b.box((i*.352,4.11,3.28),(.128,.11,4.29),M,iron)
    for i in range(-5,6):b.box((0,4.107,3.28+i*.36),(3.3,.084,.128),M,iron)
    b.lathe([(.79,0),(.82,.23),(.55,.39),(.46,1.12),(.79,1.24),(.8,1.52),(.61,1.6)],P,pine,8,(0,5.6,13.42),False)
    for y,r in [(5.87,.77),(7.19,.74)]:collar(b,(0,y,13.42),r,.13,honey)
    for a in (0,90):
        with b.at((0,6.95,13.42),(0,a,0)):b.box((0,0,0),(3.65,.13,.13),W,deck)
    b.colbox((0,6.36,13.42),(1.4,1.52,1.4))

def skyship():
    b=B()
    with b.at(k=.81):
        large(b,True,False)
        with b.far():large(b,True,True)
        b.mark('prop',(0,1.9,-22.8))
    end(b,'skyship',3.85)

def sailfin(b,paths,colors,far):
    # Each spar has a root, an elbow and a tip, with concave scallops between.
    for i,path in enumerate(paths):
        if not far or i==0: line(b,path,.21 if not i else .113,honey if i%2==0 else bronze,5,M)
        if not i:continue
        p,q=np.array(paths[i-1]),np.array(path)
        U=[0,.5,1] if far else [0,.12,.52,.91,1]
        T=[0,.5,1] if far else [0,.22,.5,.79,.925,1]
        def point(t,u):
            k=0 if t<=.5 else 1
            a=p*(1-u)+q*u
            f=2*t-k
            return a[k]*(1-f)+a[k+1]*f+np.array([.67*sin(pi*t)-1.52*t**4,.77*sin(t*pi)-1.03*t**3,1.27*t**3])*sin(u*pi)
        for t,v in zip(T,T[1:]):
            c=colors[i-1]
            cols=[(sun if t>.9 else sea if t>.77 else blue if j==0 and c!=blue else c) for j in range(len(U)-1)]
            sheet(b,[point(t,u) for u in U],[point(v,u) for u in U],c if far else cols)

def flight(b,far):
    rod(b,(0,1.9,-19.21),(0,1.9,-22.83),1.11,iron,9,M,True,.58)
    for s in both:
        with b.at(k=(s,1,1)):
            for z in (-8.6,7.9):
                p=(8.7,8.32,z)
                beam(b,(4.16,1.1,z),p,.61,bronze,.8,M)
                if not far:
                    rod(b,(5.36,3.57,z-2.87),p,.18,iron,6,M)
                    rod(b,(4.39,3.59,z+2.32),p,.21,iron,6,M)
                with b.at(p,(0,90,-12)):
                    hoop(b,(0,0,0),2.73,.28,.46,honey,10 if far else 16)
                    if not far:
                        hoop(b,(0,0,0),2.16,.067,.13,sun,12,G)
                        for a in range(0,360,90):
                            with b.at(r=(0,0,a)):b.box((0,2.51,0),(.74,1.04,1.18),M,blue)
                    b.loft([((0,y,0),r,r*.8) for y,r in [(-2.18,.03),(-.38,1.24),(.34,1.15),(2.18,.03)]],P,ice,5,False,emit=1.27)
                    if not far:
                        collar(b,(0,-.16,0),1.25,.26,bronze,6)
            beam(b,(8.7,10.91,10.6),(8.7,10.91,-11.15),.44,blue,.48)
            sailfin(b,[
                [(8.7,11,10.4),(13.7,17.6,8.6),(19.85,22.94,-1)],
                [(8.7,11,6),(14.79,16.5,1),(21.21,20.83,-8.64)],
                [(8.7,11,1),(14.99,15.47,-5.87),(20.38,17.86,-15.56)],
                [(8.7,11,-4.4),(14.19,13.56,-12.5),(17.7,14.94,-21.47)],
                [(8.7,11,-11),(11.83,12.12,-16.32),(13.82,12.11,-24.5)]],
                [bone,sea,bone,red],far)
            sailfin(b,[
                [(4.69,2,8.3),(8.9,1.31,4),(12.32,2.36,-3)],
                [(5,1.8,2.45),(8.51,.47,-2.8),(12.3,-1.79,-11)],
                [(4.61,1.4,-4.41),(7.35,-.17,-9.3),(10.13,-3.56,-16.67)]],
                [sea,blue],far)
            for z in [-8.6,7.9]:
                line(b,[(4.1,4,z+5),(8.72,10.91,z),(0,16,-1)],.079,tar)
                if not far:rod(b,(8.7,10.91,z),(1,7.28,-13.6 if z<0 else 15),.069)
    mast(b,-1,4,21,16,far)
    banner(b,(0,19.27,-1),1.68)
    sailfin(b,[[(0,9,-1),(0,15,-1),(0,20.05,-1)],
               [(0,8.89,-5.2),(0,13.59,-7.41),(0,17.26,-11.5)],
               [(0,9.017,-11.7),(0,11.72,-14.8),(0,14,-20.9)]],[red,bone],far)
    rod(b,(0,9,-1),(0,9.06,-13.7),.13,bronze)
    rod(b,(0,9.061,-12),(0,6.88,-13.1),.18,pine)
    if not far:
        for s in both:
            for z in (-12,-5,2,9):
                w=np.interp(z,*zip(*[(z,w) for z,w,y in stations]))
                line(b,[(s*w*1.03,2.41,z),(s*w*.9,-.57,z),(s*w*.55,-2.55,z),(0,-3.46,z)],.14,honey,5,M)
            rod(b,(0,20.4,-1),(s*2.81,5.8,16.11),.069)
    rod(b,(0,-3.49,-13.5),(0,-3.49,13.55),.27,blue,6,M,True)
    if not far:
        for z in [-10,-5,0,5,10]:
            with b.at((0,-3.28,z)):
                b.loft([((0,y,0),x,r) for y,x,r in [(-1.14,.03,.06),(-.35,.87,2.05),(.27,.94,2.27)]],P,ice,6,False,emit=1.12)
                b.loft([((0,y,0),x,r) for y,x,r in [(-.48,.81,2.02),(-.11,1.15,2.41),(.34,1.29,2.56)]],M,bronze,6,False,cap=False)
        for s in both:
            for z in [-8.6,7.9]:
                with b.at((s*8.7,8.32,z),(0,90*s,0)):
                    for a in [45,135,225,315]:
                        with b.at(r=(0,0,a)):
                            profile(b,[(-.34,2.72),(0,3.79),(.34,2.72),(0,2.27)],0,.34,honey,M)
                            profile(b,[(-.14,2.77),(0,3.35),(.14,2.77),(0,2.54)],.181,.069,sea,P)

def skyship_prop(target=None):
    b=target or B()
    def screw(far):
        with b.at(k=.81):
            rod(b,(0,0,-.73),(0,0,.64),.79,blue,10,M,True)
            if not far:
                hoop(b,(0,0,-.63),.7,.13,.18,honey,12)
                rod(b,(0,0,-.97),(0,0,-.72),.26,ice,8,P,True,.52,1.3)
            for a in range(0,360,90):
                with b.at(r=(0,0,a+25)):
                    def section(y,x,w,f):
                        return [(x-w,y,-f),(x,y,-.195),(x+w,y,f),(x,y,.195)]
                    rows=[section(*q) for q in [(.48,0,.26,.17),(1.22,0,.43,.32),(2.76,.34,.76,.24),(3.77,1.06,.57,.13),(4.02,1.34,.34,.081)]]
                    for i,c in enumerate([bronze,sea,sea,sun]):
                        prism_ring(b,rows[i],rows[i+1],c,M,last=i==3)
                    if not far:collar(b,(0,1.21,0),.53,.24,honey)
    screw(False)
    if target is not None:return
    with b.far():screw(True)
    end(b,'skyship_prop',.63)

def build(jobs):
    selected=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for job in jobs:
        if not selected or job.__name__ in selected:job()




def boat(b,S,y,depth,far,c,sk=False):
    # Small craft share the same clinker construction. Open well above y.
    def ring(z,w,h):
        return [(w*.45,depth,z*.87),(w*.86,y-.084,z*.96),(w,h-.14,z),(w,h,z),
                (w*.87,h,z),(w*.78,y,z*.94)]
    for (z,w,h),(Z,v,H) in zip(S,S[1:]):
        a,q=ring(z,w,h),ring(Z,v,H)
        for s in both:
            with b.at(k=(s,1,1)):
                for i,col in enumerate([pine,c,red if c==blue else blue,honey,oak]):
                    panel(b,[a[i],a[i+1],q[i+1],q[i]],col,P,double=False)
                if not far and not sk:
                    beam(b,a[3],q[3],.135,honey,.105,M)
                    beam(b,a[1],q[1],.115,bronze,.096)
        def span(i):
            x,y0,u=a[i];X,Y,U=q[i]
            return [(x,y0,u),(X,Y,U),(-X,Y,U),(-x,y0,u)]
        panel(b,span(0),tar,P,double=False)
        panel(b,span(5)[::-1],deck,W,double=False)
        if not far:
            with b.collide():
                old=b.cur;b.cur={}
                b.prism([(-w,z*.94),(w,z*.94),(v,Z*.94),(-v,Z*.94)],depth,y,W)
                b.cur=old
    for z,w,h in [S[0],S[-1]]:
        a=ring(z,w,h)
        for i,j in [(0,1),(1,3),(4,5)]:
            x,u,v=a[i];X,U,V=a[j]
            panel(b,[(x,u,v),(-x,u,v),(-X,U,V),(X,U,V)],c if i<3 else honey,P)
        if not far and not sk:b.box((0,h,z),(2*w,.11,.14),M,honey)

def skiff():
    b=B()
    for far in [False,True]:
        b.cur=b.farv if far else b.k
        boat(b,[(-2,.47,.54),(-1.26,.813,.429),(-.32,.91,.38),(.72,.81,.419),(1.54,.51,.51),(2,.083,.72)],.044,-.32,far,sea,True)
        if far: continue
        for z,w in [(-1.41,1.13),(-.34,1.58),(.92,1.21)]:
            b.box((0,.313,z),(w,.085,.37),W,deck)
            b.colbox((0,.216,z),(w,.28,.37))
        for s in both:
            with b.at(k=(s,1,1)):
                with b.at((.865,.457,-.08),(0,-34,9)):
                    rod(b,(0,0,.97),(0,0,-1.46),.048,oak,6,P,True)
                    b.prism([(-.058,-1.21),(-.15,-1.89),(-.096,-2.02),(.106,-2.02),(.15,-1.89),(.058,-1.21)],-.036,.036,W,deck)
                    b.box((0,0,-1.77),(.292,.083,.12),P,red)
                b.box((.858,.428,-.08),(.17,.16,.21),M,bronze)
                for z in (-.96,.56):
                    beam(b,(.52,.07,z),(.75,.39,z),.083,pine)
                for z,w,h in [(-1.26,.813,.429),(-.32,.91,.38),(.72,.81,.419),(1.54,.51,.51)]:
                    beam(b,(w*.74,.021,z*.94),(w*.89,h-.04,z),.065,bronze)
                rod(b,(.87,.505,-.09),(.87,.565,-.09),.079,honey,6,M,True)
        beam(b,(0,-.27,1.73),(0,.8,2.03),.13,bronze)
    end(b,'skiff',.47)

def sloop():
    b=B()
    for far in [False,True]:
        b.cur=b.farv if far else b.k
        boat(b,[(-4.41,1.01,1.23),(-3.28,1.54,1.07),(-1.43,1.77,.92),(.77,1.78,.89),(2.56,1.38,1.11),(3.76,.74,1.37),(4.51,.128,1.76)],.491,-.91,far,blue)
        rod(b,(0,.49,.76),(0,10.72,.76),.164,pine,7,P,True,.081)
        rod(b,(0,6.97,.76),(0,9.43,-3.37),.087,oak,6,P,True)
        rod(b,(0,2.03,.76),(0,2.24,-4.24),.103,pine,6,P,True)
        banner(b,(0,10.68,.76),.57)
        def sail(u,t):
            return (.78*sin(pi*u)*(.24+sin(t*pi)*.76),2.045+.208*u+t*(4.81+u*2.23)+.21*sin(pi*u)*(1-t),.636-u*(4.825-t*.81))
        U=[0,.54,1] if far else [0,.16,.37,.59,.82,.96,1]
        T=[0,.33,1] if far else [0,.087,.144,.47,.75,.94,1]
        for t,v in zip(T,T[1:]):
            col=[(red if t==0 or i==len(U)-2 else honey if t==.087 or t>.9 else sea if i==0 else bone) for i in range(len(U)-1)]
            sheet(b,[sail(u,t) for u in U],[sail(u,v) for u in U],bone if far else col)
        a=(0,9.73,.76)
        d=(0,1.89,4.38)
        line(b,[a,d,(0,1.5,4.37)],.037)
        for i in range(5):
            def f(u):return (.53*sin(pi*u),2.19+.31*sin(pi*u)-.23*u,1.21+3.03*u)
            u,v=i/5,(i+1)/5
            panel(b,[a,f(u),f(v)],honey if i==4 else sea)
            panel(b,[f(u),f(v),np.array(f(v))-[0,.26,0],np.array(f(u))-[0,.26,0]],red)
        if far:continue
        for s in both:
            line(b,[(s*1.66,.9,-.69),(0,9.89,.76),(s*.86,1.25,3.51)],.036)
            b.box((s*1.113,.68,-1.29),(.392,.397,2.54),W,'ffd097',.045)
            for z in (-3.52,2.35):
                collar(b,(s*(1.39 if z<0 else 1.44),1.18,z),.085,.43,bronze,6)
        with b.detail():
            for u in (.11,.28,.45,.62,.79,.96):
                for t in (0,1):
                    rod(b,sail(u,t),(0,2.03+.21*u+t*(4.94+2.25*u),.76-u*(5-t*.87)),.031,'e5c992',4)
            for y in (2.25,3.7,5.37,6.8):rod(b,(0,y,.76),(0,y,.56),.043,bone,5)
            line(b,[(0,1.91,.76),(0,1.93,1.21),(0,2.2,1.21)],.032)
        for y in (.7,1.61,2.15,6.96,9.8,10.73):collar(b,(0,y,.76),.185,.15,honey,6)
        b.colbox((0,4,.76),(.28,7,.28))
        b.prism([(-.95,-4.18),(.95,-4.18),(1.39,-3.07),(-1.39,-3.07)],.81,1.074,W,deck)
        b.colbox((0,.78,-3.62),(2,.58,1.08))
        b.prism([(-1.33,1.61),(1.33,1.61),(.91,3.04),(-.91,3.04)],.48,1.21,P,sea)
        b.prism([(-1.39,1.56),(1.39,1.56),(.93,3.08),(-.93,3.08)],1.2,1.29,W,deck)
        b.box((0,1.32,2.29),(1.38,.091,.96),M,bronze,.037)
        b.box((0,1.36,2.29),(1.26,.057,.82),W,'f9bb78')
        for x in [-.53,.53]:b.box((x,1.397,2.29),(.09,.047,.92),M,iron)
        for z,w in [(-3.52,1.39),(2.35,1.44)]:
            for s in both:collar(b,(s*w,1.39,z),.115,.06,honey,6)
        for s in both:
            line(b,[(s*1.37,1.34,-3.52),(s*1.67,1.24,-1.43),(s*1.68,1.23,.77),(s*1.42,1.34,2.35)],.039,bronze)
            for z in [-1.43,.77]:collar(b,(s*1.675,1.055,z),.063,.43,pine,5)
        b.colbox((0,.89,2.32),(2.23,.82,1.43))
        lamp(b,(0,1.461,-3.89),.76)
        rod(b,(0,1.929,-4.16),(0,6.92,.76),.027)
    end(b,'sloop',1.12)

def barrel(b,p,k=1):
    with b.at(p,k=k):
        b.lathe([(.391,0),(.49,.48),(.49,.77),(.391,1.21)],W,'ffcc89',9,smooth=False)
        for y in (.21,1.):rod(b,(0,y-.064,0),(0,y+.064,0),.46,iron,9,M)
        collar(b,(.16,1.23,0),.072,.06,pine,5)

def barge():
    b=B()
    for far in [False,True]:
        b.cur=b.farv if far else b.k
        boat(b,[(-7,1.86,1.45),(-5.39,2.48,1.01),(-3.1,2.51,1.01),(4.55,2.51,1.01),(6.19,2.2,1.37),(7,1.58,1.68)],.68,-.65,far,sea)
        for z,w,h,D,c in [(-2.45,1.82,2.83,4.14,'ba5733'),(1.73,1.61,2.39,3.66,'478f85')]:
            def fold(t):
                delta=.09*cos(t*4*pi)
                a=[(w+.01,.69),(w-.09+delta,h-.73),(w*.61,h+delta),(0,h+.21+delta)]
                return [(x,y,z+D*t/2) for x,y in a+[(-x,y) for x,y in a[-2::-1]]]
            n=2 if far else 9
            for j in range(n):
                a,d=fold(j*2/n-1),fold((j+1)*2/n-1)
                prism_ring(b,a,d,c if j not in (1,7) else honey,F,j==0,j==n-1)
            if far: continue
            for t in [-.8,-.23,.23,.8]:
                line(b,[(x*1.036,y+.055,u) for x,y,u in fold(t)],.058,'e6bd7c',5)
            for s in both:
                beam(b,(s*w,.896,z-D/2),(s*w,.896,z+D/2),.15,pine,.37)
                for t in both:
                    line(b,[(s*(w+.05),.8,z+t*(D/2+.02)),(0,h-.45,z+t*(D/2+.09)),(-s*w,h-.71,z+t*(D/2+.026))],.052,'e0b177',5)
            b.colbox((0,(h+.68)/2,z),(2*w,h-.68,D))
        p=(-1.34,.68,5.69)
        rod(b,p,(-1.34,4.59,5.69),.137,pine,7,P,True,.087)
        beam(b,(-1.57,4.29,5.69),(.36,4.29,5.69),.167,oak)
        if far:rod(b,(.13,3,5.69),(.13,4.29,5.69),.32,light,5,P,True,e=.82)
        else:lamp(b,(.13,3.46,5.69),1.12)
        if far:continue
        beam(b,(-1.34,3.27,5.69),(-.42,4.26,5.69),.13,bronze)
        for y in (.96,3.22,4.38):collar(b,(-1.34,y,5.69),.179,.21,bronze)
        for x,z in [(1.18,4.51),(.18,4.25),(-1.16,-5.45),(-.13,-5.82)]:barrel(b,(x,.68,z),.91)
        for s in both:
            for z in (-4.99,4.51):
                collar(b,(s*2.35,1.19,z),.146,.69,iron,6)
                collar(b,(s*2.35,1.54,z),.207,.127,honey,6)
            for z in (-3,0,3):
                collar(b,(s*2.51,1.12,z),.199,.105,bronze,6)
            for z in (-3,0,3):
                rod(b,(s*2.51,.27,z),(s*2.51,1.12,z),.187,pine,6,P,True)
    end(b,'barge',1.5)




def dock(b,terminal,far):
    Z=1 if terminal else 4
    length=Z+4
    z=Z-length/2
    if not far:b.colbox((0,1.403,z),(4,.394,length))
    N=14 if terminal else 22
    if far:b.box((0,1.42,z),(4,.36,length),W,deck)
    else:
        for i in range(N):
            zz=-4+length*(i+.5)/N
            w=length/N
            b.box((0,1.49,zz),(4,.22,w-.012),W,['ffd69c','efbd86','ffddad','f6c98f','ffd49c'][i%5])
        for x in [-1.69,0,1.69]:
            b.box((x,1.18,z),(.36,.42,length),P,pine)
    A=-2.55
    D=.49 if terminal else 2.55
    for s in both:
        with b.at(k=(s,1,1)):
            if not far:
                beam(b,(1.43,-1.21,A),(1.43,1.06,D),.25,oak)
                beam(b,(1.73,1.06,A),(1.73,-1.21,D),.25,pine)
                b.box((1.96,1.27,z),(.08,.168,length),M,bronze)
            for u in (A,D):
                x=1.598
                rod(b,(x,-6,u),(x,2.08,u),.275,pine,8 if not far else 5,P,True,.24)
                if far:continue
                b.colbox((x,-1.93,u),(.46,8.14,.46))
                b.lathe([(.39,-1.99),(.39,-.22),(.32,.08)],'castle','a5a19e',7,(x,0,u),False)
                for y in (.72,1.86,2.08):collar(b,(x,y,u),.284,.12 if y<2 else .09,iron if y<2 else honey,7)
                if u==A:
                    beam(b,(1.15,1.94,u),(1.94,1.94,u),.116,iron)
                if not terminal:
                    with b.detail():
                        for q in [1.68,1.76]:collar(b,(x,q,u),.279,.065,'eac38d',7,'leather')
    if not far:
        for u in (A,D):
            b.box((0,.924,u),(3.92,.32,.35),W,deck)
            for s in both:beam(b,(s*1.59,-.53,u),(s*.31,.93,u),.2,oak)
    if terminal:
        if not far:
            steps(b,(0,.04,3.91),0,2.59,1.56,2.91,8)
            for s in both:
                beam(b,(s*1.332,1.54,1),(s*1.332,-.03,3.91),.23,pine,.31)
                beam(b,(s*1.172,-1.6,3.57),(s*1.172,.18,3.57),.21,pine)
                beam(b,(s*1.312,2.53,1),(s*1.312,.98,3.87),.119,bronze)
                for y,u in [(1.54,1),(.04,3.87)]:
                    beam(b,(s*1.312,y-.22,u),(s*1.312,y+1,u),.138,pine)
        else:beam(b,(0,1.48,1),(0,-.09,4),2.6,deck,.32,W)
        for s in both:
            rod(b,(s*1.598,2,D),(s*1.598,3.6,D),.14,blue,6,M,True,.1)
            if far:rod(b,(s*1.598,3.56,D),(s*1.598,4.14,D),.31,light,5,P,True,e=.84)
            else:lamp(b,(s*1.598,3.91,D),.922)

def pier():
    b=B()
    dock(b,False,False)
    with b.far():dock(b,False,True)
    end(b,'pier',1.24)

def pier_end():
    b=B()
    dock(b,True,False)
    with b.far():dock(b,True,True)
    end(b,'pier_end',1.24)



WHEEL=(1.61,2.85,-1.58)
def tread(b,far):
    # Wheel drawn in XY, then placed on the X axle.
    with b.at(r=(0,90,0)):
        n=16
        if far:hoop(b,(0,0,0),2.04,.19,.58,oak,10,P)
        else:
            for s in both:
                hoop(b,(0,0,s*.578),2.1,.152,.093,pine,n,P)
            for i in range(n):
                with b.at(r=(0,0,360*i/n)):
                    b.box((0,1.99,0),(.765,.151,1.18),W,deck if i%2 else 'edbb82')
                    b.box((0,2.16,.68),(.16,.18,.07),M,honey)
        for i in range(0,360,45):
            with b.at(r=(0,0,i)):beam(b,(0,.17,.48),(0,2.07,.48),.169,oak,.19,P,False)
        rod(b,(0,0,-.84),(0,0,.68),.359,iron,8,M,True)
        if not far:rod(b,(0,0,.67),(0,0,.86),.29,honey,8,M,True,.19)

def crane_wheel():
    b=B()
    tread(b,False)
    with b.far():tread(b,True)
    end(b,'crane_wheel',.91)

def derrick(b,far):
    stone='999193'
    with b.collide(not far):
        b.box((0,.206,-.55),(4.83,.412,5.5),'castle',stone,0 if far else .13)
        b.box((0,.473,-.55),(4.59,.135,5.31),W,deck)
        b.box((0,4.63,-.52),(.73,8.24,.73),P,pine)
    for y,c in [(.83,iron),(3.14,iron),(6.34,iron),(8.57,honey)]:
        b.box((0,y,-.52),(.89,.34,.92),M,c)
    for s in both:
        with b.at(k=(s,1,1)):
            beam(b,(.47,.69,-2.53),(.47,7.48,5.19),.41,oak,.5,P,col=not far)
            beam(b,(.47,6.11,-.53),(.47,5.37,2.79),.34,pine,.3)
            beam(b,(.47,.53,1.76),(.47,3.77,-.46),.32,pine,.37,col=not far)
            beam(b,(.63,.57,-2.91),(.37,6.58,-.42),.34,pine,.34,col=not far)
            if not far:
                for z in (-2.69,1.64):b.box((.59,.81,z),(.71,.52,.78),M,iron,.064)
                for y,z in [(3.92,1.11),(6.31,3.86),(7.24,4.94)]:
                    with b.at((.47,y,z),(-41.34,0,0)):
                        b.box((0,0,0),(.51,.59,.31),M,iron)
                        rod(b,(.21,0,0),(.31,0,0),.11,honey,6,M,True)
                line(b,[(.32,6.43,-.53),(.47,7.37,5.16)],.067,tar)
    rod(b,(-1.04,2.85,-1.58),(1.45,2.85,-1.58),.226,iron,8,M,True)
    rod(b,(-.66,2.85,-1.58),(.71,2.85,-1.58),.464,'c38a54',9,'leather',True)
    line(b,[(0,2.85,-2.01),(0,8.35,-1),(0,8.48,-.43),(0,7.69,5.12),(0,7.42,5.43),(0,3.8,5.43)],.078,tar,6)
    if far:return
    for y,z in [(7.39,5.1),(8.24,-.87)]:
        rod(b,(-.34,y,z),(.34,y,z),.336,iron,9,M,True)
        rod(b,(-.72,y,z),(.72,y,z),.127,honey,7,M,True)
    for z in (-.96,-2.22):
        beam(b,(-.85,.57,z),(-.85,3.1,-1.58),.29,pine,.31)
    collar(b,(0,8.89,-.52),.34,.34,blue)
    banner(b,(0,8.83,-.52),.84)
    for s in both:
        for z in (-2.69,1.64):
            rod(b,(.88*s,.84,z),(1.023*s,.84,z),.141,bronze,7,M,True)
            b.box((s*.59,1.04,z),(.75,.131,.81),M,bronze)
        for y in [6.41,8.53]:
            rod(b,(s*.41,y,-.52),(s*.526,y,-.52),.128,honey,7,M,True)
    for i in range(5):
        x=-.36+i*.18
        rod(b,(x-.049,2.85,-1.58),(x+.049,2.85,-1.58),.492,bone,9,'leather')
    b.box((0,6.87,-.52),(.91,.22,.94),M,bronze)
    b.box((0,7.53,-.52),(.746,1.08,.75),P,sea)
    # Twin-bound block and forged return hook.
    b.box((0,3.87,5.43),(.47,.67,.54),M,bronze,.081)
    collar(b,(0,3.86,5.43),.394,.16,iron)
    b.loft([((0,y,z),r,r) for y,z,r in [(3.69,5.43,.112),(3.36,5.43,.118),(3.12,5.59,.134),(2.85,5.55,.137),(2.74,5.28,.111),(2.94,5.07,.082),(3.14,5.04,.009)]],M,iron,6,False)
    b.colbox(WHEEL,(1.38,4.1,4.06))
    b.mark('wheel',WHEEL)

def crane():
    b=B()
    derrick(b,False)
    with b.far():derrick(b,True)
    end(b,'crane',1.13)


def beacon(b,far):
    n=12 if not far else 8
    def turn(points,c,l=P,cap=False,e=0):
        b.lathe(points,l,c,n,smooth=False,cap=cap,phase=pi/n,emit=e)
    def radius(y):return 2.34-.108*y
    turn([(2.94,0),(2.94,.33),(2.74,.54),(2.61,1.11),(2.23,1.46)],'838395','castle',True)
    turn([(2.71,1.02),(2.72,1.22),(2.47,1.37)],blue,M,True)
    for u,v,c in [(1.29,4.54,bone),(4.54,5.96,red),(5.96,8.39,bone)]:
        turn([(radius(u),u),(radius(v),v)],c,'plaster' if c==bone else P)
    turn([(1.5,8.29),(1.73,8.49),(2.18,8.88),(2.21,9.13)],blue,M,True)
    turn([(2.24,8.98),(2.26,9.14),(2.17,9.21)],honey,M,True)
    turn([(1.4,9.2),(1.4,9.56),(1.17,9.73)],red,P,True)
    turn([(1.17,9.69),(1.22,10.57),(1.13,11.22)],'ffbf55',P,False,.98)
    turn([(1.64,11.17),(1.65,11.37),(1.31,11.49),(.42,12.39),(.17,12.49)],sea,M,True)
    turn([(.16,12.35),(.22,12.58),(.094,12.74),(.027,13.24)],honey,M,True)
    if far:return
    b.mark('warm',(0,10.39,0))
    for y,r,c in [(1.46,2.28,bronze),(4.55,1.91,bronze),(5.96,1.75,bronze),(8.24,1.52,red),(9.78,1.26,bronze),(10.35,1.27,bronze),(11.18,1.68,honey)]:
        turn([(r,y-.067),(r,y+.063)],c,M,True)
    old=b.cur;b.cur={}
    with b.collide():turn([(2.94,0),(2.94,.39),(2.25,1.46),(1.48,8.22),(2.2,9.2),(1.32,9.26),(1.32,11.49),(.17,12.61)],ink,P,True)
    b.cur=old
    for i in range(n):
        with b.at(r=(0,i*360/n,0)):
            x=sin(pi/n)*2.09
            for y in (9.62,10.22):beam(b,(-x,y,2.018),(x,y,2.018),.084,bronze if y<10 else honey,.081,M,False)
            beam(b,(x,9.14,2.018),(x,10.28,2.018),.093,blue)
            beam(b,(0,7.81,1.34),(0,8.978,2.028),.22,iron,.25,M)
            beam(b,(.32,9.62,1.139),(.32,11.23,1.139),.142,blue,.16,M)
            beam(b,(.334,11.42,1.27),(.065,12.41,.251),.072,blue,.094,M)
            if i%3==0 or i in (2,5,8,11):
                y=7.01 if i%3==0 else 3.02
                z=radius(y)*.966
                with b.at((0,y,z),(-6.14,0,0)):
                    for w,d,c,e in [(.344,.117,blue,0),(.199,.157,light,.74)]:
                        profile(b,[(-w,-.51),(w,-.51),(w,.34),(0,.61),(-w,.34)],d*.44,d,c,P,e)
                    b.box((0,-.534,.13),(.872,.129,.31),M,bronze)
                    b.box((0,.079,.165),(.426,.063,.067),M,iron)
            if i and i%2:
                b.box((0,.69,2.563),(.97,.48,.21),'castle','b4a69a',.048)
    for w,z,c,l in [(1.064,2.13,iron,'castle'),(.834,2.29,blue,P),(.688,2.39,oak,W)]:
        profile(b,[(-w,.57),(w,.57),(w,2.78),(w*.69,3.19),(0,3.4),(-w*.69,3.19),(-w,2.78)],z,.23,c,l)
    for y in [1.2,2.17]:b.box((0,y,2.52),(1.41,.128,.108),M,iron)
    b.box((0,1.49,2.54),(.056,1.81,.098),M,bronze)
    profile(b,[(-.387,2.54),(.387,2.54),(.387,2.831),(0,3.13),(-.387,2.831)],2.546,.066,light,P,.84)
    for s in both:
        beam(b,(s*.89,2.89,2.483),(0,3.578,2.483),.186,honey,.22,M)
    steps(b,(0,.018,3.89),0,2.18,1.061,1.59,5)
    for i in range(5):
        h=.217*(i+1)
        b.box((0,h/2-.025,3.731-.318*i),(2.28,h,.327),'castle','adabb3')
    for s in both:
        beam(b,(s*1.11,.092,3.86),(s*1.11,1.129,2.3),.213,iron,.214,M)
    for s in both:
        lamp(b,(s*1.37,2.56,2.29),.76)
        beam(b,(s*1.37,3.08,2.29),(s*1.37,3.08,1.11),.119,iron)
        rod(b,(s*.145,1.74,2.55),(s*.145,1.74,2.67),.081,honey,6,M,True)
    for i in range(0,360,90):
        with b.at(r=(0,i,0)):
            profile(b,[(-.53,5.27),(0,4.68),(.53,5.27),(0,5.84)],1.733,.158,honey,M)
            profile(b,[(-.3,5.27),(0,4.93),(.3,5.27),(0,5.63)],1.843,.094,sea,P)

def lighthouse_small():
    b=B()
    beacon(b,False)
    with b.far():beacon(b,True)
    end(b,'lighthouse_small',1.32)

def proof():
    """Optional assembled review using preview.py and temporary local GLBs."""
    import runpy
    from kit import GAME
    names=[]
    def check(name,b):
        s='sh_proof_'+name
        path=os.path.join(GAME,'models',s+'.glb')
        if os.path.exists(path):raise FileExistsError(path)
        b.save(s,1.2,12)
        names.append(s)
    try:
        b=B()
        derrick(b,False)
        with b.at(WHEEL):tread(b,False)
        check('crane',b)
        b=B()
        for z,t in [(-8,False),(0,True)]:
            with b.at((0,0,z)):dock(b,t,False)
        check('dock',b)
        b=B()
        with b.at(k=.81):large(b,True,False)
        with b.at((0,1.539,-18.468)):skyship_prop(b)
        check('flight',b)
        sys.argv=['preview.py','--']+names+['--view=hero,back','--size=648']
        runpy.run_path(os.path.join(os.path.dirname(__file__),'preview.py'),run_name='__main__')
    finally:
        for nm in names:os.remove(os.path.join(GAME,'models',nm+'.glb'))

def framed():
    """Allow a little air above the finial and beneath the landing steps."""
    import runpy,bpy
    def fit(scene,*_):
        scene.camera.data.lens=34 if 'lighthouse' in scene.render.filepath else 37
    bpy.app.handlers.render_init.append(fit)
    try:
        sys.argv=['preview.py','--','sh_lighthouse_small','sh_pier_end','sh_sloop','--view=hero','--size=662']
        runpy.run_path(os.path.join(os.path.dirname(__file__),'preview.py'),run_name='__main__')
    finally:bpy.app.handlers.render_init.remove(fit)

def closeups():
    """Player-scale inspections of the exported galleon."""
    import runpy,bpy
    from mathutils import Vector
    def focus(scene,*_):
        cam=scene.camera
        def look(at,eye):
            cam.location=Vector(eye)
            cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler()
        if '_low.' in scene.render.filepath:look((0,-20.52,5.85),(9.4,-27.7,7.06))
        if '_top.' in scene.render.filepath:look((0,10.38,5.76),(1.8,-4.65,7.09))
        if '_back.' in scene.render.filepath:look((0,19.4,5.42),(-10.3,34.55,8.34))
    bpy.app.handlers.render_init.append(focus)
    try:
        sys.argv=['preview.py','--','sh_galleon','--view=low,top,back','--size=680']
        runpy.run_path(os.path.join(os.path.dirname(__file__),'preview.py'),run_name='__main__')
    finally:bpy.app.handlers.render_init.remove(focus)

if __name__=='__main__':
    if 'proof' in sys.argv:proof()
    elif 'closeups' in sys.argv:closeups()
    elif 'framed' in sys.argv:framed()
    else:build([galleon,skyship,skyship_prop,skiff,sloop,barge,pier,pier_end,crane,crane_wheel,lighthouse_small])












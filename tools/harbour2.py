"""The Narrows. Run in Blender, or append -- review 1 (2, 3) to inspect saved GLBs."""
import sys, os, math, runpy
from math import sin, cos, pi, tau, radians, degrees, atan2
from contextlib import contextmanager
H=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,H)
import numpy as np
from kit import B, hexc, norm, GAME, L
from PIL import Image
W,M,R,F,S='planks','brushed','leather','fabric','crag'
tar,oak,old,cut='352e2b','674733','81624a','ad8960'
iron,edge,bronze='33353b','666469','9d7146'
rope,cord='ab8e67','675443'
grey=['857869','978b79','a69881','897c69','796e62']
stones=['565461','605d60','675f59','55555b','706b66']
signs=(-1,1)
zero=(0,0,0)
axle=(1.61,2.85,-1.58)
root=os.path.join(H,'..','pictures')
names='pier pier_end lighthouse_small crane crane_wheel barge sloop skiff'.split()
def out(b,name):
    b.crisp()
    def count(k):
        return sum(len(d['p']) for ds in k.values() for d in ds)
    v=np.concatenate([d['p'] for k in [b.k,b.detv] for ds in k.values() for d in ds]).reshape(-1,3)
    print('COUNT',name,count(b.k)+count(b.detv),count(b.farv),v.min(0).round(3),v.max(0).round(3),flush=True)
    b.even();b.save('sh_'+name,dict(skiff=.55,pier=1,pier_end=1,crane_wheel=.8).get(name,1.55),20,ground=name in ('crane','lighthouse_small'))

def mix(a,c,t):
    return hexc(a)*(1-t)+hexc(c)*t

@contextmanager
def plain(b):
    # Small fittings, end grains hidden in joinery, low polygon details
    n=len(b.solids)
    yield
    del b.solids[n:]

def box(b,p,size,c=oak,l=W,bev=.022):
    b.box(p,size,l,c,bev if b.cur is b.k else 0)

def beam(b,p,q,w,c=oak,h=None,l=W,bev=.023):
    x,y,z=np.subtract(q,p)
    with b.at(np.add(p,q)*.5,(-degrees(atan2(y,math.hypot(x,z))),degrees(atan2(x,z)),0)):
        box(b,zero,(w,h or w,math.dist(p,q)),c,l,bev)

def pin(b,p,q,r,c=iron,n=8,l=M,end=True,r2=None,e=0):
    # Explicit end frames keep collars and tenons on the same pitch circle
    r2=r if r2 is None else r2
    b.loft([(p,r,r,0),(q,r2,r2,0)],l,c,n,cap=end,emit=e,us=1)

def tube(b,points,r,c=cord,n=5,l=R,cap=False):
    b.loft([(p,r,r,0) for p in points],l,c,n,cap=cap,us=1)

def band(b,y,r,h,c=iron,n=12,l=M):
    pin(b,(0,y-h*.5,0),(0,y+h*.5,0),r,c,n,l)

def loop(b,p,r,t,c=rope,n=16,sides=5,layer=R):
    # Circular rope in XZ plane
    a=np.arange(n+1)*tau/n
    tube(b,np.column_stack((r*np.cos(a),0*a,r*np.sin(a)))+p,t,c,sides,layer)

def coil(b,p,r,k=3):
    with b.at(p,(0,23,0),(1,1,1.22)):
        a=np.linspace(0,k*tau,14*k+1)
        rad=r*.39+(r*.61)*a/(k*tau)
        tube(b,np.column_stack((rad*np.cos(a),r*(.11+.014*np.sin(3*a)),rad*np.sin(a))),r*.105,rope,5,cap=True)

def lamp(b,p,k=1,far=False):
    with b.at(p,k=k):
        pin(b,(0,-.29,0),(0,.28,0),.224,'ffab54',8,'paint',True,.263,1.48)
        if far:
            pin(b,(0,.24,0),(0,.52,0),.349,iron,6,M,True,.1)
            pin(b,(0,-.42,0),(0,-.26,0),.135,iron,6,M,True,.28)
            return
        b.mark('warm',zero)
        b.lathe([(.14,-.46),(.29,-.32),(.29,-.255),(.22,-.24)],M,iron,8,smooth=False)
        b.lathe([(.33,.24),(.355,.31),(.13,.47),(.105,.58)],M,iron,8,smooth=False)
        with plain(b):
            for i in range(4):
                with b.at(r=(0,45+90*i,0)):
                    beam(b,(0,-.28,.22),(0,.27,.261),.05,iron,l=M)
            band(b,.19,.264,.04,bronze,8)

def pier(end=False):
    b=B(71+end)
    D=.49 if end else 2.55
    Z=1 if end else 4
    length=Z+4
    mid=Z-length*.5
    b.colbox((0,1.403,mid),(4,.394,length))
    for far in [False,True]:
        with b.far() if far else b.at():
            if far:box(b,(0,1.48,mid),(4,.24,length),'948374')
            else:
                N=13 if end else 21
                for i in range(N):
                    step=length/N
                    z=-4+(i+.5)*step
                    if i==5:
                        # splintered stub on the shoreward bearer
                        with b.at((0,0,z)):
                            b.prism([(-2,-.17),(-1.16,-.18),(-.84,-.09),(-1.38,.17),(-2,.16)],1.37,1.59,W,old)
                        continue
                    if i in (0,N-1):
                        # Square butt joint, flush bearers through the seam
                        with plain(b):
                            box(b,(0,1.49,z+(-.006 if not i else .006)),(4,.22,step-.012),grey[0])
                    else:
                        with b.at((0,1.49+b.r.uniform(-.023,.016),z),(b.r.uniform(-2,2),b.r.uniform(-.18,.18),b.r.uniform(-.35,.35))):
                            box(b,zero,(b.r.uniform(3.86,4.04),.22,step-.024),b.r.choice(grey) if i!=6 else old,bev=.026)
                            with b.detail(),plain(b):
                                for s in signs:
                                    if abs(z-D)<.34 or abs(z+2.55)<.34:continue
                                    box(b,(s*1.62,.111,.04*s),(.054,.017,.054),iron,M)
                                    if b.r.random()<.52:
                                        b.prism([(s*1.92,-.04),(s*1.92,.01),(s*b.r.uniform(.83,1.6),-.03)],.106,.112,W,tar)
            with plain(b):
                for x in [-1.6,0,1.6]:box(b,(x,1.18,mid),(.34,.42,length),tar)
            for z in (-2.55,D):
                box(b,(0,.89,z),(4,.31,.42),oak)
            for s in signs:
                with b.at(k=(s,1,1)):
                    beam(b,(1.85,-.61,-2.55),(1.85,.99,D),.235,oak)
                    if not far:beam(b,(1.39,.97,-2.55),(1.39,-.6,D),.21,tar)
                    for z in (-2.55,D):
                        if not far:
                            beam(b,(1.61,-.37,z),(.42,.9,z),.21,old)
                        with b.at((1.6,0,z)):
                            top=2.09+b.r.uniform(-.09,.07)
                            if far:
                                pin(b,(0,-6,0),(0,top,0),.286,tar,7,W)
                                band(b,1.726,.324,.145,rope,7,R)
                            else:
                                b.colbox((0,-1.96,0),(.48,8.08,.48))
                                b.loft([((0,y,0),r,r,0) for y,r in [(-6,.29),(-.45,.31),(.18,.336),(.34,.285),(top-.06,.25),(top,.21)]],'bark',tar,10,us=1,
                                       tints=['211f23','27302c','4c5538','2a2628','443730','97795b'])
                                band(b,top-.12,.27,.129,iron,10)
                                if not end or z<0:
                                    for y in [1.654,1.75]:
                                        band(b,y,.306,.087,rope,10,R)
                                if not end:
                                    with plain(b):box(b,(0,1.87,0),(.18,.115,.88),iron,M)
                                with b.detail():
                                    for i in range(8 if not end else 5):
                                        a=b.r.uniform(0,360)
                                        with b.at((0,b.r.uniform(.065,.267),0),(0,a,0)):
                                            pin(b,(0,0,.286),(0,.024,.409),.083,b.r.choice(['d6c9ab','98856a']),4,S,False,.033)
                                            with plain(b):
                                                # Narrow kelp attached below the shells
                                                with b.at((0,0,.322)):
                                                    b.extr([(0,-.04),(.078,-.02),(.06,-b.r.uniform(.16,.45))],.044,'moss','858044')
                    if not end or s<0:
                        tube(b,[(0+1.62,1.77,-2.55),(1.87,1.75,-2.24),(2.06,1.36,-1.94),(2.09,1.07,(D-2.55)/2-.48),(2.095,.995,(D-2.55)/2),(2.09,1.05,(D-2.55)/2+.48),(2.056,1.4,D-.5),(1.88,1.74,D-.22),(1.63,1.78,D)],.057,rope,5)
            if end:
                for i in range(8):
                    y=1.6-.195*(i+1)
                    z=1+(i+.5)*.365
                    box(b,(0,y-.099,z),(2.62,.198,.39),grey[i%5] if i<6 else oak)
                    if not far:b.colbox((0,y-.1,z),(2.59,.2,.365))
                for s in signs:
                    with b.at(k=(s,1,1)):
                        beam(b,(1.33,1.48,.94),(1.33,-.13,3.96),.22,tar,.33)
                        beam(b,(1.33,2.55,.57),(1.33,.98,3.85),.126,old)
                        for y,z in [(1.55,.75),(.04,3.77)]:
                            beam(b,(1.33,-1.4,z),(1.33,y+1,z),.17,oak)
                        pin(b,(1.6,1.94,D),(1.6,3.61,D),.16,oak,8,W,True,.119)
                        lamp(b,(1.6,3.91,D),1,far)
                        if not far:
                            b.colbox((1.6,2.92,D),(.26,1.94,.26))
                            with plain(b):
                                with b.at((1.33,1.08,3.77)):
                                    band(b,-.094,.136,.13,iron,8)
                                beam(b,(1.6,2.04,.49),(1.33,2.49,.93),.136,oak)
                                for y in [2.25,3.36]:box(b,(1.6,y,D),(.34,.108,.34),iron,M)
            elif not far:
                coil(b,(1.21,1.61,1.59),.415)
    out(b,'pier_end' if end else 'pier')


def strip(b,loops,c,l,caps=True):
    # Successive quadrilateral cross sections. One skin per face for hard chines.
    for i,(u,v) in enumerate(zip(loops,loops[1:])):
        f=[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]
        if not i and caps:f.append((0,1,2,3))
        if i==len(loops)-2 and caps:f.append((4,5,6,7))
        with plain(b):b.poly(list(u)+list(v),f,l,c)

def arc(b,y,r,h,w,c,n=24,l=M):
    def sec(a):
        return [(u*sin(a),y+v,u*cos(a)) for u,v in [(r,-h/2),(r,h/2),(r-w,h/2),(r-w,-h/2)]]
    strip(b,[sec(i*tau/n) for i in range(n+1)],c,l,caps=False)

def blocks(b,y,Y,r,Rt,n,offset,course):
    # The blocks have individual rakes and an irregular chamfer on the dressed face.
    a=np.arange(n)*tau/n+offset+b.r.uniform(-.074,.074,n)
    for j,u in enumerate(a):
        v=a[(j+1)%n]+(tau if j==n-1 else 0)
        m=(v+u)/2
        wear=max(0,sin(m+.19))**1.25
        c=mix(b.r.choice(stones),'e1dcc7',wear*b.r.uniform(.33,1))
        if course<2:c=mix(c,'434836',.68)
        if course in [2,10,17]:c=mix(c,'9e9280',.29)
        dr=b.r.uniform(-.014,.058)
        def face(pad,inset):
            pts=[]
            for a0,t,rad,s in [(u,y,r,1),(v,y,r,-1),(v,Y,Rt,-1),(u,Y,Rt,1)]:
                k=pad*b.r.uniform(.41,1.86)
                a1=a0+s*(k+.009)/rad
                d=rad+dr-inset
                pts.append((d*sin(a1),t+(k+.005)*(1 if t==y else -1),d*cos(a1)))
            return pts
        V=face(0,.29)+face(0,.047)+face(.044,0)
        faces=[(8,9,10,11),(3,2,1,0)]
        for k in [0,4]:
            for i in range(4):
                h=(i+1)%4
                faces.append((k+i,k+h,k+h+4,k+i+4))
        with plain(b):b.poly(V,faces,S,c)
        d=b.k['s'][-1]
        # Soot under courses, a pale upper water stain
        f=(d['p'][...,1]-y)/(Y-y)
        d['c'][...,:3]*=(.73+.29*f[...,None])

def entry(b,far):
    if not far:
        box(b,(0,-.16,2.74),(2.12,2.012,.55),'4a4540',S)
    for i in range(5):
        y=.196*(i+1)
        box(b,(0,(y-.22)/2,3.88-i*.315),(2.31-i*.04,y+.22,.39),stones[i],S,.043)
        if not far:b.colbox((0,(y-1)/2,3.88-i*.315),(2.23,y+1,.35))
    for s in signs:
        beam(b,(s*1.13,-.05,4.02),(s*1.13,.99,2.56),.25,'56524f',.37,S)
        with b.at((s*1.37,2.56,2.29)):
            if not far:
                beam(b,(0,-.37,.02),(0,-.37,-.73),.13,iron,l=M)
                beam(b,(0,-.39,0),(0,-.88,-.55),.097,iron,l=M)
            if far:box(b,(0,-.202,-.33),(.112,.144,.78),iron,M)
            lamp(b,zero,.83,far)
    with b.at((0,0,2.49)):
        box(b,(0,1.93,0),(1.52,2.09,.28),tar)
        if far:
            box(b,(0,3,0),(2.15,.37,.55),'857a6d',S)
            return
        for i in range(8):
            x=(i-3.5)*.167
            h=1.5+math.sqrt(.675**2-x*x)
            box(b,(x,.96+h/2,.177),(.162,h,.104),b.r.choice([oak,old,'755238']))
        for s in signs:
            for i in range(4):
                box(b,(s*.89,1.163+.397*i,.065),(.394,.392,.72+b.r.uniform(-.06,.06)),b.r.choice(stones),S,.042)
        for j in range(11):
            def pt(k,r):return (cos(k*pi/11)*r,2.53+sin(k*pi/11)*r)
            key=j==5
            shape=[pt(j+.014,.698),pt(j+.014,1.256 if key else 1.096),pt(j+.986,1.256 if key else 1.096),pt(j+.986,.698)]
            with b.at((0,0,.071)):
                b.extr(shape,.934 if key else .744,S,'b3a086' if key else b.r.choice(stones),bev=.03)
        for y in [1.27,2.43]:
            box(b,(-.21,y,.267),(1.02,.112,.079),iron,M)
            with b.detail(),plain(b):
                for x in [-.64,-.42,.206]:
                    pin(b,(x,y,.292),(x,y,.334),.04,bronze,7)
        with b.at((.418,1.944,.31),(90,0,0)):
            band(b,-.048,.139,.136,iron)
            loop(b,(0,.028,.095),.105,.022,bronze,14,5,M)
        b.box((0,2.777,.239),(.58,.27,.04),'paint','ffb660',emit=.80)
        for x in [-.25,0,.25]:box(b,(x,2.78,.274),(.036,.32,.045),iron,M)

def lighthouse_small():
    b=B(36)
    # Taper from the wet plinth through the battered shoulder to the corbel table
    radii=[2.72,2.67,2.6,2.61,2.42,2.34,2.27,2.2,2.13,2.05,1.98,2,1.87,1.81,1.75,1.7,1.65,1.61,1.77]
    ys=np.linspace(-.33,8.42,len(radii))
    for far in (False,True):
        with b.far() if far else b.at():
            if far:
                b.lathe([(2.68,-1),(2.57,1.1),(2.35,1.25),(1.62,8.19),(2.32,8.99)],S,'736e69',9)
                b.lathe([(2.38,8.83),(2.38,9.25),(1.48,9.26),(1.56,9.76)],M,iron,8)
            else:
                b.lathe([(2.64,-1.15),(2.6,.04),(2.34,1.21),(1.48,8.44),(2.21,8.96)],'castle','37363a',28)
                for j,(y,Y) in enumerate(zip(ys,ys[1:])):
                    blocks(b,y,Y,radii[j],radii[j+1],16 if j<8 else 13,.201*(j%2),j)
                for y,r,h in [(.38,2.52,2.76),(2.91,2.21,2.32),(5.29,1.91,2.58),(7.52,1.61,2.21),(9.13,2.29,.33),(10.45,1.46,2.52)]:
                    for a in (0,45):
                        with b.at(r=(0,a,0)):b.colbox((0,y,0),(r*.87,h,2*r))
                b.lathe([(1.64,8.15),(1.92,8.65),(2.39,8.93),(2.4,9.13),(2.32,9.23)],S,'554e4c',24)
                b.lathe([(1.55,9.17),(1.55,9.36),(1.44,9.49),(1.48,9.79)],M,iron,24)
                for i in range(12):
                    with b.at(r=(0,i*30,0)):
                        with b.at((0,0,1.54),(0,-90,0)):
                            b.extr([(0,7.74),(.245,7.89),(.768,8.93),(-.19,8.93)],.336,S,'6d6560',bev=.048)
                        box(b,(0,9.7,2.244),(.093,1.09,.106),iron,M)
                        box(b,(0,9.31,2.244),(.176,.28,.157),edge,M)
                arc(b,10.19,2.32,.104,.125,iron)
                arc(b,9.65,2.28,.051,.064,edge)
                arc(b,9.02,2.424,.14,.1,iron)
                arc(b,9.67,1.535,.09,.148,bronze)
            entry(b,far)
            for ang,y,r in [(74,3.41,2.18),(166,4.64,2.02),(252,2.32,2.37),(4,6.32,1.79),(115,6.87,1.75),(237,6.73,1.78)]:
                with b.at(r=(0,ang,0)):
                    r-=.102 if not far else .107
                    box(b,(0,y,r-.108),(.67,1.21,.598),iron,M)
                    b.box((0,y,r+.196),(.39,.93,.049) if not far else (.42,.93,.084),'paint','ffb669',emit=.8)
                    if not far:
                        for s in signs:box(b,(s*.281,y,r+.216),(.168,1.08,.32),'736b60',S)
                        box(b,(0,y-.59,r+.184),(.93,.18,.552),'877866',S)
                        box(b,(0,y+.57,r+.18),(.826,.23,.5),'716758',S)
                        box(b,(0,y+.04,r+.211),(.43,.054,.093),iron,M)
            if not far:b.mark('warm',(0,10.39,0))
            for i in range(8 if far else 12):
                with b.at(r=(0,(45 if far else 30)*i,0)):
                    b.box((0,10.49,1.326),(1.116 if far else .717,1.594,.092),'paint','ffc278',emit=.80)
                    box(b,(.557 if far else .369,10.49,1.369),(.126,1.67,.154),iron,M)
                    if not far:
                        with plain(b):
                            box(b,(.37,9.846,1.36),(.194,.33,.237),bronze,M)
                            box(b,(0,10.84,1.395),(.754,.069,.064),iron,M)
            b.lathe([(1.46,11.22),(1.902,11.49),(1.91,11.63),(.39,12.58)],M,iron,8 if far else 24)
            if not far:
                for row in range(3):
                    for i in range(24):
                        with b.at(r=(0,(i+.5*(row%2))*15,0)),plain(b):
                            def sec(t):
                                r=1.979-.51*t
                                y=11.578+.342*t
                                return [(s*r*.13,y+h,r) for s,h in [(-1,0),(1,0),(1,.087),(-1,.087)]]
                            strip(b,[sec(row),sec(row+1.12)],b.r.choice(['424450','4a4950','393d47','56515a']),'slate')
                arc(b,11.437,1.86,.097,.25,bronze)
            b.lathe([(.48,12.48),(.4,12.74),(.162,12.8),(.087,13.23)],M,bronze,5 if far else 16)
    out(b,'lighthouse_small')


def crane_wheel():
    b=B(27)
    for far in (False,True):
        with b.far() if far else b.at():
            with b.at(r=(0,0,90)):
                pin(b,(0,-.817,0),(0,.782,0),.354,oak,8 if far else 24,W)
                if far:
                    arc(b,0,2.2,1.41,.241,old,24,W)
                    # Darken the outside of each felloe without a second hoop
                    for face in b.farv['s'][-24:]:
                        face['c'][2:4,:,:3]=hexc(tar)
                else:
                    for s in signs:
                        arc(b,s*.64,2.244,.19,.301,oak,32,W)
                        arc(b,s*.64,2.282,.125,.068,iron,32)
                        band(b,s*.76,.398,.094,iron,20)
                    band(b,-.82,.228,.122,bronze,16)
                    band(b,-.88,.132,.057,iron,12)
            for i in range(8):
                with b.at(r=(45*i+12,0,0)):
                    for s in signs:
                        box(b,(s*.618,1.128,0),(.18,1.92,.204),old)
                        if far:continue
                        box(b,(s*.621,.481,0),(.21,.158,.234),iron,M)
                        with b.detail():
                            for y in [2.101,.48]:
                                pin(b,(s*.673,y,0),(s*.76,y,0),.062,bronze,7)
                    if not far:
                        beam(b,(.649,1.425,0),(.649,1.68,.99),.113,oak)
            if not far:
                with plain(b):
                    for i in range(36):
                        with b.at(r=(10*i,0,0)):
                            box(b,(0,2.046,0),(1.21,.145,.339),b.r.choice([cut,old,'967552','735338']))
                            if i%3==0:box(b,(0,1.934,0),(1.08,.085,.108),oak)
    # Axisymmetric, non-animated collision envelope
    for a in range(0,180,45):
        with b.at(r=(a,0,0)):b.colbox(zero,(1.45,4.284,1.72))
    out(b,'crane_wheel')

def crab(b,p,q,w,h,far,c=oak,ferrules=(.12,.87)):
    # Strap the beam across its grain. Pegged iron shoes sit proud at both cheeks.
    x,y,z=np.subtract(q,p)
    length=math.dist(p,q)
    with b.at(p,(-degrees(atan2(y,math.hypot(x,z))),degrees(atan2(x,z)),0)):
        box(b,(0,0,length/2),(w,h,length),c,W,.041)
        if far:
            if h==.521:
                for t in ferrules[::3]:box(b,(0,0,t*length),(w+.069,h+.074,.209),iron,M)
            return
        b.colbox((0,0,length/2),(w,h,length))
        for t in ferrules:
            box(b,(0,0,t*length),(w+.066,h+.069,.183),iron,M)
            with b.detail(),plain(b):
                for s in signs:
                    pin(b,(s*w/2,0,t*length),(s*(w/2+.067),0,t*length),.056,bronze,7)
        with b.detail(),plain(b):
            for s in signs:
                with b.at((s*w/2,0,0),(0,90,0)):
                    for i in range(3):
                        y=b.r.uniform(-h*.37,h*.37)
                        z=-length*b.r.uniform(.32,.94)
                        b.extr([(z,y),(z+.136,y+.028),(z+length*.29,y-.006)],.006,W,tar)

def crane():
    b=B(37)
    b.mark('wheel',axle)
    for far in (False,True):
        with b.far() if far else b.at():
            if far:box(b,(0,.177,-.83),(4.58,.555,6.41),'514c49',S)
            else:
                box(b,(0,-.491,-.83),(4.46,1.36,6.32),'45413f','castle')
                b.colbox((0,-.355,-.83),(4.58,1.59,6.41))
                for i in range(5):
                    for j in range(4):
                        box(b,((j-1.5)*1.159,.207+b.r.uniform(-.018,.018),(i-2)*1.3-.83),(1.15,.46,1.289),b.r.choice(stones),S,.049)
            for s in signs:
                x=s*.485
                crab(b,(x,.678,-4.3),(x,.678,2.48),.49,.49,far,tar,(.042,.28,.76,.944))
                crab(b,(x,.807,-1.58),(x,8.69,-1.58),.464,.521,far,old,(.057,.24,.321,.637,.911,.977))
                crab(b,(x,.76,-3.97),(x,6.94,-1.605),.372,.344,far,oak)
                crab(b,(x,.8,1.954),(x,5.49,-1.59),.386,.421,far,oak)
                crab(b,(s*.304,.675,-1.242),(s*.304,6.91,5.34),.312,.554,far,old,(.12,.53,.849,.955))
                crab(b,(s*.29,5.32,-1.64),(s*.29,5.988,4.39),.268,.296,far,oak)
                tube(b,[(x,8.32,-1.58),(s*.412,6.91,5.19)],.061,cord,5 if far else 8)
                tube(b,[(x,8.23,-1.58),(x,1.25,-4.19)],.065,cord,5 if far else 8)
                if not far:
                    crab(b,(s*.438,3.72,-1.54),(s*.423,4.27,2.545),.21,.272,False,tar)
                    for y,z in [(5.227,-1.56),(2.945,.316),(.835,1.98),(.84,-3.89),(6.11,4.446)]:
                        pin(b,(s*.253,y,z),(s*.774,y,z),.11,iron,12)
                        pin(b,(s*.737,y,z),(s*.81,y,z),.074,bronze,8)
            for y in [5.37,8.459]:
                box(b,(0,y,-1.58),(1.76,.324,.57),tar)
            if not far:
                for z in [-3.73,1.99]:
                    box(b,(0,.568,z),(3.54,.353,.365),oak)
                # Stone-filled ballast crib; rear landing and service ladder
                for j in range(6):
                    box(b,(-.754,.802,-4.484+j*.245),(2.821,.171,.239),old)
                for s in signs:
                    for j in range(3):
                        box(b,(-.72,1+j*.25,-3.89+s*.664),(2.91,.219,.109),b.r.choice([oak,old,tar]))
                    for z in [-4.56,-3.23]:
                        box(b,(-.715+s*1.275,1.177,z),(.151,1.04,.137),tar)
                for i in range(10):
                    b.rock((b.r.uniform(-1.94,.36),1.434,b.r.uniform(-4.23,-3.61)),(.471,.413,.385),S,b.r.choice(stones),1)
                box(b,(-.722,1.08,-3.87),(2.766,.471,1.21),'4c4a49',S)
                for s in signs:
                    beam(b,(-.943,.43,-1.61+.343*s),(-.778,7.13,-1.61+.343*s),.106,tar)
                with plain(b):
                    for i in range(17):
                        box(b,(-.941+i*.01,.784+.37*i,-1.61),(.123,.112,.84),old)
                b.colbox((-.718,1.16,-3.85),(2.811,.94,1.33))
                # Drum and bound crosshead
                for z in [-1.58,5.192]:
                    y=2.85 if z<0 else 6.81
                    pin(b,(-.878,y,z),(.974 if z<0 else .625,y,z),.19,iron,16)
                    pin(b,(-.29,y,z),(.29,y,z),.36,oak,24,W)
                    for x in [-.165,-.055,.055,.165]:
                        pin(b,(x-.049,y,z),(x+.049,y,z),.389,rope,16,R,False)
                with b.at((0,8,-1.58)):
                    for y in [-.219,-.126,-.032]:
                        with plain(b):box(b,(0,y,0),(1.49,.081,.606),rope,R)
                    box(b,(0,.843,0),(1.61,.23,.773),iron,M)
                    box(b,(0,1.006,0),(1.41,.135,.654),edge,M)
            else:
                box(b,(-.726,1.15,-3.87),(2.87,1,1.36),tar)
            if far:
                pin(b,(-.84,2.85,-1.58),(1,2.85,-1.58),.221,iron,7)
                pin(b,(-.61,6.81,5.19),(.61,6.81,5.19),.409,iron,7)
            else:
                for x in signs:
                    pin(b,(x*.443,6.81,5.19),(x*.55,6.81,5.19),.302,iron,16)
                    pin(b,(x*.545,6.81,5.19),(x*.638,6.81,5.19),.142,bronze,12)
                    box(b,(x*.485,1.295,-4.19),(.234,1.233,.263),old)
                    for y in [1.187,1.315,1.44]:
                        with plain(b):box(b,(x*.485,y,-4.19),(.276,.091,.304),rope,R)
                with b.at((0,6.173,4.593),(-43.45,0,0)),plain(b):
                    for j in range(4):box(b,(0,0,.084*j),(.991,.632,.068),cord,R)
            tube(b,[(0,2.533,-1.41),(0,6.371,5.32),(0,6.63,5.56),(0,3.318,5.56)],.063,rope,6)
            with b.at((0,3.32,5.56),(0,45,0)):
                pin(b,(0,-.299,0),(0,.253,0),.269,old,8 if far else 16,W)
                if not far:
                    for y in [-.255,.196]:band(b,y,.295,.123,iron)
                    band(b,.323,.121,.179,bronze)
                tube(b,[(0,-.22,0),(0,-.51,0),(.264,-.726,0),(.299,-.911,0),(.143,-1.13,0),(-.112,-1.144,0),(-.276,-.952,0),(-.288,-.751,0)],.085,edge,5 if far else 10,M,True)
    out(b,'crane')


# z, gunwale half breadth and sheer. Raked stem above a narrower waterplane.
stations={
 'barge':[(-6.96,1.69,1.53),(-6.13,2.27,1.386),(-4.47,2.544,1.19),(-2,2.59,1.142),(1.73,2.59,1.14),(4.34,2.55,1.23),(5.91,2.274,1.47),(7,1.604,1.752)],
 'sloop':[(-4.247,1.016,1.66),(-3.48,1.405,1.403),(-2.315,1.694,1.196),(-.84,1.824,1.11),(.712,1.829,1.148),(1.973,1.595,1.312),(3.052,1.096,1.484),(3.828,.518,1.692),(4.329,.085,1.99)],
 'skiff':[(-1.9,.475,.568),(-1.39,.77,.478),(-.738,.92,.417),(.067,.967,.389),(.841,.852,.431),(1.567,.485,.558),(2.017,.056,.767)]}

def hull(b,name,far):
    A=stations[name]
    small=name=='skiff'
    wide=name=='barge'
    d=.302 if small else .62 if wide else .914
    k=.59 if small else 1
    deck=.083 if small else .91 if wide else .916
    num=2 if far else 5 if small else 7 if wide else 8
    def at(a,t,u=0,v=0):
        z,w,y=a
        x=w*(1-(1-t)**2*(.21 if wide else .579))
        return (x+u*k,-d+t*(y+d)+v*k,z*(1-(1-t)*(.098 if wide else .12)))
    def plank(a,i):
        p,q=i/num,(i+1)/num
        return [at(a,p,.046,-.018),at(a,q,0),at(a,q,-.124),at(a,p,-.099,-.018)]
    for s in signs:
        with b.at(k=(s,1,1)):
            for i in range(num):
                c=['302c2a','33312e','463528','684737','79543d','594032','674532','422f27'][int(i*8/num)]
                if i==num-1:c='503933' if small else '39343a'
                if far:
                    strip(b,[plank(a,i) for a in A],tar if not i else oak,W)
                else:
                    mid=(i%3)+2
                    strip(b,[plank(a,i) for a in A[:mid+1]],c,W)
                    strip(b,[plank(a,i) for a in A[mid:]],mix(c,old,.114 if i%2 else .042),W)
            strip(b,[[at(a,1,u,v) for u,v in [(.072,-.046),(.072,.094),(-.169,.094),(-.169,-.046)]] for a in A],old if wide else 'aa8258',W)
            if not far:
                if not small:
                    strip(b,[[at(a,.796,u,v) for u,v in [(.088,-.076),(.088,.057),(-.031,.057),(-.031,-.076)]] for a in A],tar,W)
                with plain(b):
                    for a in A[1:-1]:
                        z,w,y=a
                        beam(b,at(a,1,-.168,-.045),at(a,.32 if small else .55,-.21),.116*k,oak)
                        if not small:
                            pin(b,at(a,.795,.071),at(a,.795,.113),.059,edge,7)
    for a in [A[0],A[-1]]:
        if a[1]<.11:
            beam(b,(0,-d,a[0]*.88),(0,a[2]+.182*k,a[0]+.053),.194*k,tar,.242*k)
            if not far:
                beam(b,(0,-d*.38,a[0]*.907+.095*k),(0,a[2]+.18*k,a[0]+.154*k),.142*k,edge,.066*k,M)
        else:
            def end(t):
                x,y,z=at(a,t)
                return [(s*x,y,z+v*k) for s,v in [(-1,-.086),(1,-.086),(1,.086),(-1,.086)]]
            with plain(b):
                strip(b,[end(0),end(1)],oak,W)
                box(b,(0,a[2]+.022*k,a[0]),(2*a[1]+.148*k,.147*k,.225*k),old)
                if not far:
                    for i in range(1,4):
                        x,y,z=at(a,i/4)
                        box(b,(0,y,z),(2*x,.042*k,.209*k),tar)
    def floor(a):
        t=(deck+d)/(a[2]+d)
        x,y,z=at(a,t)
        if far:x=a[1]*(1-((1-t)*.5 if t>.5 else 1-1.5*t)*(.21 if wide else .579))
        x=max(.029,x-(.048 if small else .036*k))
        return [(s*x*((.63 if small else .846) if v else 1),deck+v*k,z*(.979 if v else 1)) for s,v in [(-1,0),(1,0),(1,-.182),(-1,-.182)]]
    strip(b,[floor(a) for a in A],'8d7154',W)
    if far:return
    with plain(b):
        for a,c in zip(A,A[1:]):
            z0,z1=floor(a)[0][2],floor(c)[0][2]
            b.colbox((0,deck-.14,(z0+z1)/2),(a[1]+c[1]-.159*k,.28,z1-z0))
            for j in range(1 if small else 3):
                t=(j+.5)/(1 if small else 3)
                w=-floor(a)[0][0]*(1-t)-floor(c)[0][0]*t
                box(b,(0,deck+.004,z0+(z1-z0)*t),(w*1.94,.012,.024*k),tar)
        for s in signs:
            with b.at(k=(s,1,1)):
                for a,c in zip(A,A[1:]):
                    p=at(a,0);q=at(c,0)
                    b.prism([(0,p[2]),(p[0],p[2]),(q[0],q[2]),(0,q[2])],-d-.019,-d+.097,W,tar)

def skiff():
    b=B(23)
    for far in [False,True]:
        with b.far() if far else b.at():
            hull(b,'skiff',far)
            for z,w in [(-1.23,1.41),(-.138,1.776),(1.021,1.191)]:
                box(b,(0,.329,z),(w,.093,.296),old if z<0 else cut)
                if not far:b.colbox((0,.322,z),(w,.092,.289))
            for s in signs:
                with b.at((s*.913,.493,-.322),(-6,-s*47,0)):
                    pin(b,(0,0,.602),(0,0,-1.472),.048,old,6 if far else 10,W)
                    with b.at((0,0,-1.299)):
                        b.prism([(-.038,.31),(-.113,-.194),(-.078,-.367),(.091,-.367),(.108,-.117),(.04,.31)],-.024,.024,W,cut)
                    if not far:
                        with plain(b):
                            for x in [-.09,.09]:box(b,(x,-.014,0),(.05,.262,.06),iron,M)
                        box(b,(0,-.085,0),(.26,.086,.18),tar)
                        for z in [-.063,0,.063]:
                            with b.at((0,-.04,z),(90,0,0)):
                                loop(b,zero,.119,.026,cord,12,5)
                        pin(b,(0,0,.43),(0,0,.619),.064,tar,8,R)
            if not far:
                coil(b,(-.27,.382,-1.242),.233,3)
                # Fishing net over the starboard rail
                for j in range(9):
                    u=j*.072+.104
                    x=.96-(u-.06)*.138
                    tube(b,[(x-.289,.289,u),(x-.135,.468,u),(x+.051,.496,u),(x+.066,.13+.064*cos(j*.71),u)],.012,cord,4)
                for j in range(5):
                    tube(b,[(1.017-.138*u,.168+.071*j+.04*cos(8*u),u) for u in np.linspace(.101,.687,7)],.014,rope,4)
                for u in [.114,.336,.571]:
                    pin(b,(1.036-u*.138,.315,u),(1.032-u*.138,.428,u),.047,cut,7,W)
                tube(b,[(0,.88,2.062),(-.132,.606,1.62),(.115,.403,1.151),(.263,.383,.928),(.34,.134,.673),(.577,.114,.566)],.032,cord,6,cap=True)
    out(b,'skiff')

def cask(b,p,k=1):
    with b.at(p,k=k):
        b.lathe([(.341,0),(.401,.23),(.428,.58),(.386,.927),(.345,1.031)],W,old,12,smooth=False)
        for y,r in [(.104,.388),(.598,.444),(.958,.382)]:band(b,y,r,.079,iron,9)
        band(b,1.041,.302,.026,oak)
        for i in range(3):
            with b.at(r=(0,i*120,0)),plain(b):
                beam(b,(0,.17,.378),(0,.521,.433),.028,oak)
                beam(b,(0,.521,.433),(0,.946,.38),.028,oak)

def crate(b,p,k=1,yaw=0,far=False):
    with b.at(p,(0,yaw,0),k):
        box(b,(0,.427,0),(1,.903,1),oak)
        if far:return
        b.colbox((0,.436,0),(1,.872,1))
        with plain(b):
            for a in [0,90,180,270]:
                with b.at(r=(0,a,0)):
                    for y in [.073,.82]:box(b,(0,y,.51),(1.09,.122,.094),old)
                    for x in [-.44,.44]:box(b,(x,.431,.511),(.115,.69,.07),old)
                    beam(b,(-.383,.134,.511),(.383,.766,.511),.097,old,.075)
            for x in [-.323,.33]:box(b,(x,.449,0),(.073,.954,1.056),tar,M)


def fabric(b,grid,colour,thick):
    # Sampled cloth with a return on all four edges. Face normals follow the wind.
    p=np.asarray(grid)
    m,n=p.shape[:2]
    for sign in signs:
        q=p+np.array(thick)*sign*.5
        for i in range(m-1):
            for j in range(n-1):
                v=[q[i,j],q[i+1,j],q[i+1,j+1],q[i,j+1]]
                if np.dot(np.cross(v[1]-v[0],v[3]-v[0]),thick)*sign<0:v.reverse()
                b.poly(v,[(0,1,2,3)],F,colour(i,j),orient=False)
    border=list(p[0])+list(p[1:,-1])+list(p[-1,-2::-1])+list(p[-2:0:-1,0])
    for u,v in zip(border,border[1:]+border[:1]):
        h=np.array(thick)*.5
        w=[u-h,v-h,v+h,u+h]
        if np.dot(np.cross(v-u,h),np.mean(w,0)-p.mean((0,1)))<0:w.reverse()
        b.poly(w,[(0,1,2,3)],F,'786049',orient=False)

def hold(b,far):
    # Battened cargo under a sagging waxed cover. Patches replace whole panels.
    with b.at((0,.91,-1.69)):
        box(b,(0,.702,0),(3.38,1.453,5.95),tar)
        if not far:b.colbox((0,1.23,0),(3.68,2.46,6))
        cross=[(-1.99,.75),(-1.89,1.615),(-1.62,2.24),(-.56,2.592),(.36,2.642),(1.56,2.27),(1.87,1.78),(1.995,.621)]
        if far:
            b.extr(cross,6.12,F,'887963')
            for z in [-2.93,0,2.93]:
                tube(b,[(x*1.024,y+.055,z) for x,y in cross],.085,cord,4)
            return
        with plain(b):
            b.extr([(x*.79,y*.79) for x,y in cross],6.026,F,'77664f')
        rows=[]
        for j in range(25):
            z=-3.108+j*.259
            sag=sin(pi*(j%6)/6)
            rows.append([(x*(1-.043*sag)+b.r.uniform(-.022,.022),y-.129*sag+b.r.uniform(-.036,.036),z) for x,y in cross])
        fabric(b,rows,lambda i,j:('726858' if (i in (3,4,5,6) and j in (4,5)) or (i in (17,18,19) and j==0) else ['92816b','ac9470','9a8569','a38d72'][i//6]),(0,.065,0))
        for j in [0,6,12,18,24]:
            z=rows[j][0][2]
            tube(b,[(-2.322,.106,z)]+[(x*1.023,y+.042,z) for x,y,z in rows[j]]+[(2.312,.109,z)],.052,rope,6)
            for s in signs:
                with plain(b):
                    box(b,(2.29*s,.186,z),(.164,.36,.18),oak)
        for s in signs:
            for j in range(4):
                z=-3.108+1.554*j
                tube(b,[(s*2.283,.201,z),(s*2.09,1.579,z+.636),(s*1.61,2.341,z+1.554)],.03,cord,5)
                tube(b,[(s*2.283,.201,z+1.554),(s*2.09,1.514,z+.72),(s*1.61,2.341,z)],.03,cord,5)

def barge():
    b=B(87)
    for far in [False,True]:
        with b.far() if far else b.at():
            hull(b,'barge',far)
            hold(b,far)
            box(b,(-.64,2.535,5.69),(.211,3.484,.225),old)
            box(b,(-.294,4.136,5.69),(1.256,.171,.2),tar)
            lamp(b,(.13,3.46,5.69),1.204,far)
            if not far:
                b.colbox((-.64,2.523,5.69),(.23,3.36,.23))
                beam(b,(-.64,3.422,5.69),(-.216,4.143,5.69),.108,old)
                for y in [1.18,3.52,4.14]:
                    box(b,(-.64,y,5.69),(.259,.132,.267),iron,M)
                coil(b,(.735,.918,5.226),.499,3)
                for s in signs:
                    for z,w,y in [(-5.952,2.365,1.55),(-3.84,2.62,1.35),(.09,2.624,1.324),(3.782,2.62,1.431),(5.8,2.36,1.692)]:
                        with b.at((s*w,0,z)):
                            pin(b,(0,.09,0),(0,y,0),.158,tar,8,W)
                            with plain(b):box(b,(-s*.144,y-.161,0),(.35,.111,.189),oak)
                            for h in [y-.108,y-.218]:band(b,h,.176,.084,cord,8,R)
                            band(b,.46,.18,.41,iron,8)
                for x,z,k in [(-1.4,3.62,1.226),(-.343,3.481,1.12),(-1.3,4.733,.938),(.874,-5.539,.963),(1.278,2.083,1.057)]:
                    cask(b,(x,.91,z),k)
            for x,y,z,k,a in [(-1.221,.91,2.11,1.262,-7),(.084,.91,2.147,1,6),(-1.217,2.005,2.143,.868,8),(1.21,.91,3.541,1.215,14),(-.948,.91,-5.547,1.175,5)]:
                crate(b,(x,y,z),k,a,far)
    out(b,'barge')


def canvas(b,jib,far):
    # Each breadth bellies downwind, creasing at its bolt rope. Keep the cut panels
    # on the same grid so the mends follow the load in the sail.
    m,n=(3,3) if far else (23,16)
    def point(t,u):
        if jib:
            h=2.072+7.76*t
            z=.763+.14*t+u*(3.43-3.33*t)
            y=h+.213*(1-u)*(1-t)-.169*sin(pi*u)*(1-t)
            fullness=(1-t)**.63
        else:
            z=.389-u*(4.22-.653*t)-.096*sin(pi*t)*u
            y=2.473+.157*u+(4.176+1.856*u)*t-.197*sin(pi*u)*(1-t)**3
            fullness=.91
        xf=(.82+.231*sin(pi*t))*sin(pi*u)*fullness
        xf+=fullness*(.072*cos(8*pi*u+1.8*t)*sin(pi*u)+.063*sin(pi*(7*t-u*2))*sin(pi*t))
        return (xf+.026,y,z)
    grid=[[point(i/m,j/n) for j in range(n+1)] for i in range(m+1)]
    def paint(i,j):
        if far:return '938d80' if jib else 'bca17b'
        patch=(i in range(4,8) and 7<=j<=9) or (i in range(13,16) and 1<=j<=3)
        if patch:return '766958' if jib else '8d8270'
        if j in [0,n-1] or i in [0,m-1]:return '7b7569' if jib else '91775a'
        colours=['9d978a','ada895','aaa38f','a29b8a'] if jib else ['b79972','c3a580','c9ad85','bfa17c']
        return mix(colours[j//4],'51483f',max(0,.36-i*.053))
    fabric(b,grid,paint,(.037,0,0))
    if far:return
    if jib:
        for i in range(0,m+1,4):
            x,y,z=grid[i][-1]
            tube(b,[(0,y,.613+(10.322-y)*.444),(x,y,z)],.03,cord,5)
        tube(b,[grid[-1][-1],(0,10.346,.613)],.039,rope,5)
    if not jib:
        for j in range(0,n+1,2):
            x,y,z=grid[-1][j]
            h=6.646+(.56-z)*.5426
            tube(b,[(x,y-.036,z),(-.123,h,z),(0,h+.123,z),(.114,h,z),(x,y-.036,z)],.024,rope,5)
        for j in [0,n]:
            x,y,z=grid[0][j]
            tube(b,[(x,y+.024,z),(0,2.382-z*.025,z)],.047,cord,6)
    for v in [grid[0],grid[-1],[r[0] for r in grid],[r[-1] for r in grid]]:
        tube(b,v,.038,rope,5)
    with b.detail():
        for j in [4,8,12]:
            tube(b,[r[j] for r in grid],.022,'a8906e' if not jib else '8a8576',4,F)
        for i in [4,8]:
            for j in [7,8,9]:
                for s in signs:
                    d=np.array((s*.022,0,0))
                    tube(b,[grid[i][j]+d,grid[i][j+1]+d],.011,'ccb58e',4,F)
        if not jib:
            for j in range(2,n,2):
                x,y,z=grid[3][j]
                tube(b,[(x-.052,y+.053,z),(x+.069,y,z),(x+.064,y-.148,z+.017),(x+.105,y-.363,z-.067)],.019,cord,4)

def sloop():
    b=B(511)
    for far in (False,True):
        with b.far() if far else b.at():
            hull(b,'sloop',far)
            pin(b,(0,.896,.613),(0,10.864,.613),.193,old,7 if far else 24,W,True,.117)
            for p,q in [((0,2.372,.668),(0,2.493,-4.129)),((0,6.646,.56),(0,8.837,-3.478))]:
                pin(b,p,q,.116,oak,6 if far else 16,W,True,.084)
            for jib in (False,True):canvas(b,jib,far)
            for line in [[(0,10.322,.613),(0,1.903,4.351)],[(0,10.169,.613),(0,8.652,-3.205)],[(0,8.707,-3.285),(0,1.61,-4.211)]]:
                tube(b,line,.039,cord,4 if far else 6)
            for s in signs:
                tube(b,[(s*1.69,1.174,-.424),(0,9.433,.613)],.043,cord,4 if far else 6)
            lamp(b,(0,1.46,-3.89),.865,far)
            if far:
                box(b,(0,1.036,-3.89),(.38,.291,.414),tar)
                with b.at((0,10.67,.613),(0,90,0)):
                    b.extr([(0,-.315),(1.79,-.224),(1.62,.116),(0,.214)],.062,F,'784335')
            if far:continue
            box(b,(0,1.008,-3.89),(.403,.212,.427),iron,M)
            b.colbox((0,5.761,.613),(.353,9.65,.353))
            with b.at((0,0,.613)):
                for y,r,h in [(1.013,.328,.207),(1.262,.273,.179),(2.283,.223,.182),(6.579,.219,.17),(9.303,.17,.206),(10.374,.176,.317),(10.829,.169,.144)]:band(b,y,r,h,iron,16)
                for y in [1.532,1.638,1.744,9.589,9.698,10.079,10.184]:band(b,y,.217 if y<2 else .163,.094,rope)
                for y in [2.976,3.86,4.745,5.627,6.434]:
                    loop(b,(0,y,-.072),.228,.03,cord,12)
                # Wind-torn strip on the spar
                flag=[]
                for i in range(9):
                    v=i/8
                    flag.append([(.127*sin(v*8),10.311+.147*sin(v*4)+j*.321,-1.864*v+(.38 if i==8 and j==1 else 0)) for j in range(3)])
                fabric(b,flag,lambda i,j:'784335',(.041,0,0))
            for z in [-3.824,-3.68,-1.894,-.071]:
                pin(b,(0,2.392-.025*z,z),(0,2.392-.025*z,z-.081),.137,cord,12,R)
            for s in signs:
                for z in [-1.328,.426]:
                    tube(b,[(1.706*s,1.173,z),(1.532*s,1.871,z+.086),(.057*s,9.379,.613)],.029,cord,5)
                    pin(b,(s*1.754,.972,z),(s*1.658,1.513,z+.046),.096,tar,12,W)
                    pin(b,(s*1.713,1.363,z),(s*1.65,1.584,z+.079),.109,rope,12,R)
                with plain(b):
                    for i in range(11):
                        t=.068*i
                        x=s*1.532*(1-t)+s*.057*t
                        y=1.871+7.508*t
                        tube(b,[(x,y,z*(1-t)+.613*t) for z in [-1.244,.506]],.021,rope,4)
                tube(b,[(s*1.114,1.442,-3.485),(.013,2.461,-3.824)],.039,cord,5)
                tube(b,[(s*1.637,1.225,1.291),(.03,2.272,.789)],.034,rope,5)
            with b.at((0,0,-2.273)):
                box(b,(0,1.018,0),(1.522,.24,1.341),tar)
                for j in range(5):box(b,((j-2)*.277,1.148,0),(.268,.093,1.238),old if j!=3 else cut)
                for z in [-.492,.492]:box(b,(0,1.221,z),(1.477,.064,.133),iron,M)
                b.colbox((0,1.093,0),(1.479,.311,1.323))
            cask(b,(-.947,.916,1.443),.931)
            crate(b,(.72,.916,2.289),.829,8)
            coil(b,(.761,.915,1.052),.39)
            coil(b,(-.65,.923,-1.097),.33)
            # Stern knees and raised foredeck
            for s in signs:
                beam(b,(s*.862,1.535,-4.113),(s*1.321,1.392,-3.379),.156,old)
            for j in range(6):
                z=2.76+j*.211
                box(b,(0,1.137+j*.058,z),(1.847-j*.281,.144,.209),grey[j%5])
            beam(b,(0,1.098,2.685),(0,1.355,3.872),.266,tar)
    out(b,'sloop')

def review(turn,group):
    """Use the studio preview shader on the exported GLBs. Distances from water's edge.
    Two rows, day then night. Player on left, distant on right."""
    import bpy
    from mathutils import Vector
    sys.argv=['preview.py','--']
    studio=runpy.run_path(os.path.join(H,'preview.py'))
    sc=studio['S']
    sc.render.threads=10
    sc.cycles.samples=4 if turn<3 else 7
    sc.cycles.max_bounces=2
    width=[0,480,510,640][turn]
    height=int(width*.8)
    sc.render.resolution_x=width
    sc.render.resolution_y=height
    sc.view_settings.look='AgX - Medium High Contrast'
    def link(data,pos):
        o=bpy.data.objects.new('stage',data)
        sc.collection.objects.link(o)
        o.location=pos
        return o
    for name in group:
        if name=='crane_wheel':continue
        harbour=name=='harbour'
        dock=name.startswith('pier')
        tower=name.startswith('light')
        dry=tower or name=='crane'
        frames=[]
        for far in ([False] if harbour else [False,True]):
            for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
            lights=[]
            def load(n,xyz,yaw=0):
                before=set(bpy.data.objects)
                bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models','sh_'+n+'.glb'))
                for o in set(bpy.data.objects)-before:
                    base=o.name.split('.')[0]
                    if yaw:
                        from mathutils import Matrix
                        o.matrix_world=Matrix.Rotation(radians(yaw),4,'Z')@o.matrix_world
                    o.location+=Vector(xyz)
                    if base.startswith('at_warm'):lights.append(o.location.copy())
                    if o.type!='MESH':continue
                    if base not in (['far'] if far else ['mesh','det']):o.hide_render=True;continue
                    studio['opt'].update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
                    for s in o.material_slots:s.material=studio['material']('timber')
            if harbour:
                load('pier',(0,8,0))
                load('pier_end',zero)
                load('lighthouse_small',(-9.2,16.4,1.6))
                load('crane',(6.6,14.66,1.6))
                load('crane_wheel',(8.21,16.24,4.45))
                load('sloop',(-8.174,.1,0),-33)
                load('barge',(10.12,1.37,0),52)
                load('skiff',(-.28,-7.43,0),-38)
                bpy.ops.mesh.primitive_cube_add(location=(0,21.131,-.42))
                quay=bpy.context.object
                quay.scale=(18,9,2.02)
                quay.data.materials.append(bpy.data.materials.new('backdrop'))
                quaymat=quay.data.materials[0]
                quaymat.use_nodes=True
                quaymat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.076,.072,.069,1)
                bevel=quay.modifiers.new('lip','BEVEL')
                bevel.width=.018
                # A neutral, preview-only stone plinth under the land pieces
                for level in range(3):
                    for i in range(15):
                        bpy.ops.mesh.primitive_cube_add(location=(-17+2.27*i+1.12*(level%2),12.017,.204+level*.573))
                        block=bpy.context.object
                        block.dimensions=(2.264,.36 if level!=2 else .55,.572)
                        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
                        block.data.materials.append(quaymat)
                        bevel=block.modifiers.new('stone edge','BEVEL')
                        bevel.width=.034
            else:load(name,zero)
            if name=='crane':load('crane_wheel',(1.61,1.58,2.85))
            if name=='pier_end':load('pier',(0,8,0))
            bpy.ops.mesh.primitive_plane_add(size=2500 if harbour else 500,location=zero)
            g=bpy.context.object
            mat=bpy.data.materials.new('quay' if dry else 'sound')
            mat.use_nodes=True
            bs=mat.node_tree.nodes['Principled BSDF']
            bs.inputs['Base Color'].default_value=(.105,.097,.086,1) if dry else (.03,.075,.089,1)
            bs.inputs['Roughness'].default_value=.84 if dry else .29
            if harbour:
                tex=mat.node_tree.nodes.new('ShaderNodeTexNoise')
                tex.inputs['Scale'].default_value=6690
                bump=mat.node_tree.nodes.new('ShaderNodeBump')
                bump.inputs['Strength'].default_value=.26
                bump.inputs['Distance'].default_value=.053
                mat.node_tree.links.new(tex.outputs['Fac'],bump.inputs['Height'])
                mat.node_tree.links.new(bump.outputs[0],bs.inputs['Normal'])
            g.data.materials.append(mat)
            w=bpy.data.worlds.new('haze')
            sc.world=w
            w.use_nodes=True
            sun=bpy.data.lights.new('key','SUN')
            sun.angle=.095
            link(sun,zero).rotation_euler=(.914,0,.57 if turn==3 else -.52)
            bulbs=[]
            for p in lights:
                lamp=bpy.data.lights.new('amber','POINT')
                lamp.color=(1,.37,.105)
                lamp.shadow_soft_size=.5
                link(lamp,p+Vector((.13,-.5,-.23)))
                bulbs.append(lamp)
            cam=bpy.data.cameras.new('eye')
            sc.camera=eye=link(cam,zero)
            target,span,depth=dict(harbour=(4,37,0),pier=(1.1,10,4),pier_end=(1.94,11,4),lighthouse_small=(5.4,16.8,2.5),crane=(4.21,16.34 if not far else 13.8,3.6),barge=(1.97,16 if far else 20.3,5),sloop=(5.26,16.8,3),skiff=(.29,5.85,0))[name]
            for night in [False,True]:
                sun.energy=.56 if night else 4.1
                sun.color=(.57,.73,1) if night else (1,.845,.68)
                w.node_tree.nodes['Background'].inputs[0].default_value=(.076,.118,.202,1) if night else (.44,.551,.72,1)
                for m in bulbs:m.energy=140 if night else 10
                a=radians(([49,125,37] if not tower else [29,145,-24])[turn-1] if not night else [ -34,80,22 ][turn-1])
                if tower:
                    target,span=(6.62,18.9) if far else (4.32,18.9)
                if name=='crane':a=radians(([49,128,70] if not night else [34,81,53])[turn-1])
                if name in ['sloop','barge']:a=radians([67,132,69][turn-1] if not night else [-55,-112,-68][turn-1])
                if dock and night and turn==2:a=pi
                if name=='skiff' and turn==3:a=radians(32 if not night else 116)
                r=80 if far else 6+depth
                eye.location=(r*sin(a),-r*cos(a),1.69 if not dock or turn==2 else 3.27)
                eye.rotation_euler=(Vector((0,0,target))-eye.location).to_track_quat('-Z','Y').to_euler()
                cam.lens=36*r/span
                sc.render.filepath=os.path.join(root,'sh_'+name+('_80m' if far else '_6m')+('_night' if night else '')+'.png')
                if harbour:
                    sc.render.resolution_x=1584
                    sc.render.resolution_y=944
                    sc.cycles.samples=13
                    sun.energy=2.86
                    w.node_tree.nodes['Background'].inputs[0].default_value=(.215,.322,.477,1)
                    sun.color=(1,.777,.564)
                    sun.angle=.105
                    for m in bulbs:m.energy=150
                    eye.location=(26.8,-40.4,16.9)
                    eye.rotation_euler=(Vector((.6,6,4.91))-eye.location).to_track_quat('-Z','Y').to_euler()
                    cam.lens=44
                    sc.render.filepath=os.path.join(root,'harbour.png')
                    bpy.ops.render.render(write_still=True)
                    return
                bpy.ops.render.render(write_still=True)
                frames.append(Image.open(sc.render.filepath).convert('RGB'))
        sheet=Image.new('RGB',(width*2,height*2))
        for j,im in enumerate(frames):sheet.paste(im,((j//2)*width,(j%2)*height))
        if turn==3:sheet.thumbnail((1050,840))
        sheet.save(os.path.join(root,name+str(turn)+'.jpg'),quality=92)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    group=[n for n in names if n in args] or names
    if 'overview' in args:review(3,['harbour'])
    elif 'review' not in args:
        for n in group:
            if n.startswith('pier'):pier(n=='pier_end')
            else:globals()[n]()
    if 'review' in args or 'look' in args:review(int(args[1]),group)




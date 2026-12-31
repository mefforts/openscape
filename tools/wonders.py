"""Skyline monuments. Run from tools with Blender in background mode."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import B, np, stairs
from math import pi, sin, cos, radians, degrees


M='brushed'
F='flagstone'
P='paint'
W='planks'
H='holystone'
G='efb763'
BR='b67142'
INK='273249'
JADE='348688'
MILK='ffe6bc'
ASH='819497'
FIRE='ff9a36'
O=(0,0,0)
sides=(-1,1)
tau=pi*2
V=np.array

def polar(a,r,y=0):
    return V([r*sin(a),y,r*cos(a)])

def spin(b,i,n,p=O):
    return b.at(p,(0,i*360/n,0))

def rod(b,a,d,r,t,l=M,n=6,r2=None,e=0,cap=True):
    b.cyl(a,d,r,r2,l,t,n,False,emit=e,cap=cap)

def stem(b,path,t,l=M,n=7,smooth=False,sq=1,cap=True):
    b.loft([(p[:3],p[3],p[-1]) for p in path],l,t,n,smooth,cap,sq=sq)

def gem(b,c,r,t,l=M,n=10,e=0):
    with b.at(c,k=r):
        # Collision vertices are welded on a millimetre grid.
        tip=.02 if b.solid else .001
        b.lathe([(tip,-1),(.71,-.71),(1,0),(.71,.71),(tip,1)],l,t,n,smooth=False,cap=False,emit=e)

def hoop(b,r,y,w,h,t,l=M,n=32,e=0):
    # square section with hard inside and outside normals
    a,d=r-w/2,r+w/2
    u,v=y-h/2,y+h/2
    sweep(b,[(a,u),(d,u),(d,v),(a,v),(a,u)],t,l,n,e)

def sweep(b,prof,t,l,n,e=0,start=0,end=tau):
    T=[]
    for a,c in zip(np.linspace(start,end,n+1),np.linspace(start,end,n+1)[1:]):
        for (r,y),(s,z) in zip(prof,prof[1:]):
            p,q,u,v=polar(a,r,y),polar(c,r,y),polar(c,s,z),polar(a,s,z)
            T.extend([[p,q,u],[p,u,v]])
    b.tri(T,None,None,l,t,emit=e)

def count(k):
    return sum(len(d['p']) for a in k.values() for d in a)

def make(fn):
    b=B(183)
    fn(b,False)
    with b.far():
        fn(b,True)
    p=np.concatenate([d['p'] for a in b.k.values() for d in a]).reshape(-1,3)
    assert count(b.k)+count(b.detv)<=20000 and 0<count(b.farv)<2000
    if not fn.__name__.startswith('spindle_'):
        assert b.col and p[:,1].min()<=-4 and 18<=np.ptp(p,axis=0).max()<=45
        assert len(b.anchor)==2
    print('METRICS',fn.__name__,count(b.k)+count(b.detv),count(b.farv),sum(map(len,b.col)),p.min(0).round(2),p.max(0).round(2),flush=True)
    b.save('wo_'+fn.__name__,3.7,20,ground=not fn.__name__.startswith('spindle_'))

def chips(b,x,z,r,h=1,n=9,t=ASH,l=F):
    for i in range(n):
        a=i*tau/n+b.r.uniform(-.2,.2)
        s=h*b.r.uniform(.42,1.3)
        with b.at((x+r*sin(a),0,z+r*cos(a)),(0,b.r.uniform(0,180),0)):
            with b.collide():
                b.rock((0,.17*s,0),(s,s*.86,s*.73),l,t,1)

def leaf(b,x,y,z,angle,h,w,t,l=M):
    with b.at((x,y,z),(0,0,angle)):
        b.poly([(0,0,0),(-w,h*.46,0),(-w*.74,h*.76,0),(0,h,0),(w*.84,h*.63,0),(w*.7,h*.24,0),(0,h*.5,.27*w)],
               [(i,(i+1)%6,6) for i in range(6)]+[(5,4,3,2,1,0)],l,t)

def door(b,f):
    with b.collide(not f):
        b.box((0,-1.87,0),(18,4.26,5.5),F,'656477',0 if f else .24)
        b.box((0,23.25,0),(16.6,2,2.9),H,'dfc396',0 if f else .22)
        b.extr([(-8,24),(8,24),(0,27.6)],2.45,F,INK)
    if not f:
        for s in sides:
            stairs(b,(0,0,3.35*s),90-90*s,11,.3,.66,2)
            with b.at(k=(1,1,s)):
                for i in sides:
                    rod(b,(0,27.54,1.17),(8.8*i,23.86,1.17),.26,G)
                for j in range(-6,7):
                    b.box((j,24.12+(3.24-.45*abs(j))/2,1.24),(.38,3.24-.45*abs(j),.24),M,JADE)
                gem(b,(0,25.6,1.42),(.94,1.48,.47),G)
                gem(b,(0,25.6,1.78),(.49,.89,.22),FIRE,P,8,.65)
        chips(b,-7,0,3,1.22)
        chips(b,7,0,3,1.12)
    for s in sides:
        with b.at(k=(s,1,1)):
            with b.collide(not f):
                b.box((6.86,11.3,0),(2.46,22.2,2.64),F,'c5ad93',0 if f else .23)
                for y,h,w in [(1.58,2.7,3.8),(21.48,1.5,3.35),(24.65,2,2.22)]:
                    b.box((6.86,y,0),(w,h,w),M,INK,0 if f else .16,taper=.85)
            if not f:
                for y in (1.2,2.72,4,20,21,22.32,24.12):
                    b.box((6.86,y,0),(3.48 if y<3 else 3.1,.23,3.51 if y<3 else 3.1),M,G,.045)
                for d in sides:
                    b.box((6.86,12,1.29*d),(1.25,16,.44),M,INK,.14)
                    for i in range(5):
                        with b.at((6.86,6+3*i,1.54*d),(0,0,45)):
                            b.box(O,(.69,.69,.16),M,G,.07)
                b.lathe([(1.1,25.5),(.76,26.3),(.09,28.7)],M,G,5,(6.86,0,0),False)
                for i in range(5):
                    with b.detail(): b.box((6.86,5.5+3*i,0),(2.52,.065,2.7),F,'796257')
            # One leaf stands forward of the other
            with b.at((5.65,.3,0),(0,3.6 if s==1 else 0,0)):
                with b.collide(not f):
                    b.box((-2.785,11,0),(5.57,22,.84),W,'497778',0 if f else .12)
                b.box((-5.568,11,0),(.14,21.97,.92),P,'ffc054',emit=1.9)
                if f:
                    for j in range(5):
                        for a in sides:
                            leaf(b,-2.7,3+j*3,.48,39*a,2.93,.72,G)
                    b.box((-2.7,11,.47),(.33,16,.17),M,G)
                    continue
                b.mark('warm',(-5.58,5 if s<0 else 15,1))
                for j in range(7):
                    b.box((-.44-.78*j,11,0),(.754,21.4,.94),W,('477471','396461','507d75')[j%3],.07)
                for x in (-.3,-5.24):
                    b.box((x,11,0),(.4,21.95,1.19),M,BR,.08)
                for y in (.55,2.35,19.65,21.45):
                    b.box((-2.78,y,0),(5.5,.43,1.24),M,G,.08)
                    for j in range(6):
                        rod(b,(-.54-.9*j,y,-.68),(-.54-.9*j,y,.68),.12,INK)
                for d in sides:
                    with b.at(k=(1,1,d)):
                        path=[(-2.8+.65*sin(j*.98),2.44+j*1.42,.53,.23-.012*j) for j in range(13)]
                        stem(b,path,G,n=6)
                        for j,(x,y,z,r) in enumerate(path[:-1]):
                            for a in sides:
                                leaf(b,x,y,.55,-a*(36+12*cos(j)),2.16-a*.71*sin(j*.98),.56,('c28b46','f2c77c','86ba95')[(j+(a==1))%3])
                        for y in (1.45,20.55):
                            for j in range(4):
                                leaf(b,-1.55-j,y-.6,.5,0,1.2,.38,G)
                        rod(b,(-4.24,8,.5),(-4.24,8,.99),.71,INK,n=10)
                        gem(b,(-4.24,8,1.05),.36,G,n=6)
                        with b.at((-4.24,7.17,1.1),(90,0,0)):
                            hoop(b,.86,0,.21,.21,G,n=12)

def bell(b,f):
    # Lean affects the arch only. The suspended mass hangs plumb.
    for s in sides:
        with b.collide(not f):
            b.box((s*10,-1.4,0),(6.6,5.2,7.6),F,'786e65',0 if f else .3)
        if not f: chips(b,s*10,0,4,1.74,13)
    with b.at(r=(0,0,9)):
        for s in sides:
            with b.at((10*s,0,0)):
                with b.collide(not f):
                    b.box((0,9,0),(4,24,4.4),'castle','aaaba1',0 if f else .32)
                    for y,w,h in [(2,5.3,3.4),(20.3,5.26,1.56)]:
                        b.box((0,y,0),(w,h,w+.3),F,'665f5b',0 if f else .2)
                if not f:
                    for j in range(6):
                        b.box((0,4+j*3,0),(4.35,.21,4.72),F,'716e69',.04)
                    for d in sides:
                        b.box((0,11.6,2.23*d),(1.75,15,.5),F,INK,.16)
                        for j in range(4):
                            b.box((0,6+j*3.6,2.5*d),(.24,2.9,.14),M,G)
                    for y in (3.65,19.6,20.92):
                        b.box((0,y,0),(5.37,.26,5.64),M,G,.045)
        with b.at((0,20.8,0),(90,0,0)):
            n=9 if f else 17
            for i in range(n):
                a=pi*(i/n-.5)+.003
                c=pi*((i+1)/n-.5)-.003
                k=i==n//2
                # local -Z points up
                with b.collide(not f):
                    b.prism([(r*sin(u),-r*cos(u)) for r,u in [(7.98,a),(7.98,c),(14 if k else 12.2,c),(14 if k else 12.2,a)]],-2.4-k*.4,2.4+k*.4,F,('bcb9a7','918f89','aaa99d')[i%3] if not k else INK)
                if not f:
                    for d in sides:
                        with spin(b,-((a+c)/2)/tau,1):
                            b.box((0,2.4*d,-10.15),(.48,.39,3),M,G,.08)
                            rod(b,(0,2.48*d,-9),(0,2.94*d,-9),.41,JADE,n=5,r2=.09)
            if not f:
                sweep(b,[(12.1,-2.52),(12.6,-2.52),(12.6,2.52),(12.1,2.52)],INK,F,34,start=pi/2,end=pi*1.5)
        b.box((0,23,0),(20,1.55,1.82),W,'784132',0 if f else .22)
    with b.at((-3.58,0,0)):
        rod(b,(0,16,0),(0,23,0),.61,INK,n=8)
        rod(b,(0,3.61,0),(0,15,0),.28,BR,n=7)
        gem(b,(0,3.61,0),1.16,BR,n=6 if f else 12)
        hoop(b,1.13,3.61,.18,.21,'ffa641',P,10 if f else 16,1.3)
        if not f:
            b.mark('warm',(0,3.61,1.39))
            b.mark('warm',(0,3.61,-1.39))
        prof=[(5.95,5.8,.34),(6.1,6.24,.3),(5.42,6.68,.245),(4.76,7.6,.22),(4.26,9,.18),(3.88,11,.14),(3.64,12,.08),(3.59,13,.09),(3.52,15.45,.016),(3,16.5,0),(1.7,17.2,0),(.6,17.4,0)]
        if f:
            sweep(b,[(5.7,5.8),(6.1,6.6),(4.4,8.4),(3.55,15.6),(1.32,17.3)],'478b7b',M,14,start=.74,end=tau+.49)
            sweep(b,[(6.13,5.81),(6.13,6.69)],G,M,14,start=.74,end=tau+.49)
            return
        prof=[(r-.44,y,w) for r,y,w in prof[::-1]]+prof
        def point(j,i):
            r,y,w=prof[j]
            shift=[.19,.15,.14,.025,-.13,-.02,-.09,.07,-.06,.01,0,0][j-12 if j>=12 else 11-j]
            return polar(.55+shift+w/2+(tau-w)*i/28,r,y)
        for j in range(len(prof)-1):
            col='255455' if j<11 else G if j in (11,12,13,20) else '468579'
            T=[]
            for i in range(28):
                a,c,d,h=point(j,i),point(j,i+1),point(j+1,i+1),point(j+1,i)
                T.extend([[a,c,d],[a,d,h]])
            b.tri(T,None,None,M,col)
        for i in (0,28):
            for j in range(12,23):
                q=[point(k,i) for k in (j,j+1,22-j,23-j)]
                b.poly(q,[(0,1,2,3),(3,2,1,0)],M,'583e31',orient=False)
        for r,y,w in [(4.82,7.62,.24),(4.58,8.25,.12),(3.65,13.6,.23),(3.64,14.97,.14),(3.54,15.45,.28)]:
            sweep(b,[(r-.24,y-w),(r+.12,y-w),(r+.12,y+w),(r-.24,y+w)],G,M,28,start=.74,end=tau+.33)
        for i in range(18):
            with spin(b,i,18):
                if i in (1,2):continue
                with b.at((0,13.36,3.6),(8,0,180)):
                    leaf(b,0,0,0,0,3.85,.55,'acb378')
                gem(b,(0,14.32,3.6),.27,G,n=5)
        for y,r in [(17.4,1.7),(18.2,1),(20.45,.95),(21.5,.91)]:
            b.lathe([(r,y-.22),(r,y+.26)],M,G,12)
        for s in sides:
            stem(b,[(s*1.42,16.9,0,.42),(s*1.65,18.9,0,.36),(s*.8,19.54,0,.33),(0,19.5,0,.31)],G)


def gear(b,x,z,r,y,t,n):
    with b.at((x,y,z)):
        hoop(b,r*.81,0,r*.23,.42,t,n=n*2)
        for i in range(n):
            with spin(b,i,n):
                b.box((0,0,r*.953),(r*2.8/n,.39,r*.21),M,t)
                if i%(n//6)==0:
                    b.box((0,0,r*.42),(r*.14,.28,r*.74),M,t)
        b.lathe([(r*.28,-.68),(r*.28,.26),(r*.15,.34)],M,INK,10)
        b.lathe([(r*.12,.33),(r*.12,.43)],M,G,8)

def clock(b,f):
    with b.at((0,2,0),(29,0,0)):
        with b.collide(not f):
            b.lathe([(12.5,-2.8),(13,-2.3),(13,0)],M,INK,16 if f else 48,smooth=False)
            hoop(b,12.44,.44,1.14,1.22,G,n=16 if f else 48)
            if f:
                b.lathe([(11.91,-.1),(11.91,.38)],F,MILK,16)
                hoop(b,10.7,.45,2.19,.19,JADE,n=16)
                for i in range(12):
                    with spin(b,i,12):
                        b.box((0,.58,10.6),(.71,.29,1.86),M,G)
            else:
                for i in range(24):
                    with spin(b,i,24):
                        a=pi/24-.002
                        def tile(lo,hi,h,t):
                            b.prism([(r*sin(c),r*cos(c)) for r,c in [(lo,-a),(lo,a),(hi,a),(hi,-a)]],-.09,h,H,t)
                        tile(9.41,12,.45,'438489')
                        if i not in range(7,12) and i not in (17,18):
                            tile(2.45,9.38,b.r.uniform(.52,.62),('e9dbbd','f5e5c5','fff0cc')[i%3])
                for r in (9.4,11.77):
                    hoop(b,r,.48,.18,.35,G,n=48)
        if not f:
            for i in range(60):
                with spin(b,i,60):
                    if i%5:
                        b.box((0,.55,11.16),(.16,.18,.78),M,MILK)
                    else:
                        with b.at((0,.59,10.6),(0,45,0),(.67,1,1.24)):
                            b.box(O,(1.18,.38,1.18),M,G,.09)
                        for s in sides:
                            with b.at((s*.27,.74,8.4),(0,s*17,0)):
                                b.box(O,(.23,.29,1.43),M,INK)
                        b.box((0,.83,12.39),(.65,.66,1.32),M,BR,.1)
            for args in [(5.62,-4.41,2.21,.34,G,18),(2.33,-6.75,1.72,.38,BR,12),(3.58,-2.26,1.12,.39,BR,12),(-7.02,-1.91,1.55,.32,G,12),(-4.57,-1,1.04,.31,BR,12)]:
                gear(b,*args)
            hoop(b,2.65,.56,.57,.35,BR)
            hoop(b,9.64,-2.81,.62,.33,BR,n=24)
            hoop(b,5.91,-2.81,.28,.21,G,n=22)
            for i in range(12):
                with spin(b,i,12):
                    b.box((0,-2.85,7.83),(.45,.3,6.94),M,'627083')
                    b.box((0,-1.18,12.89),(.83,2.27,.39),M,BR)
        for a,r,h in ((-33,10.15,.99),(74,7.85,1.36)):
            with b.at((0,h,0),(0,180+a,0)):
                with b.collide(not f):
                    b.prism([(-.92,-2.86),(-.69,r-1.67),(0,r),(.69,r-1.67),(.92,-2.86)],-.19,.18,M,INK)
                if not f:
                    b.prism([(-.29,-2.62),(-.18,r-1.6),(0,r-.47),(.18,r-1.6),(.29,-2.62)],.18,.24,M,G)
                    with b.collide(),b.at((0,0,-2.85),(0,90,0)):
                        b.extr([(0,-.19),(0,.18),(1.54,.64-h),(1.54,.53-h)],1.64,M,BR)
                    b.box((0,.25,r*.48),(.14,.07,r*.81),P,FIRE,emit=1.5)
        with b.collide(not f):
            b.lathe([(2,0),(1.74,.88),(1.18,1.77),(.77,1.97)],M,G,8 if f else 16)
        gem(b,(0,1.88,0),(.68,.35,.68),JADE,n=6 if f else 12)
    if not f:
        for s in sides:
            chips(b,11*s,1,2.74,1.42,11,'ab9580')
            b.mark('warm',(s*3.5,5.91 if s<0 else 4.74,-3 if s<0 else -1.45))

def chess(b,f):
    with b.collide(not f):
        b.box((0,-1.8 if f else -2,0),(33.6,4.4 if f else 4,33.6),F,'494159',0 if f else .34)
    for i in range(8):
        for j in range(8):
            x,z=4*i-14,4*j-14
            t='e9d8b1' if (i+j)%2 else '34415b'
            if f:
                a=[(x+u,.44,z+v) for u,v in ((-2,-2),(-2,2),(2,2),(2,-2))]
                b.poly(a,[(0,1,2,3)],F,t,orient=False)
            else:
                b.loft([((x,y,z),r,r) for r,y in [(1.995,-.19),(1.995,.35),(1.89,.455)]],F,t,4,False,sq=.001,phase=pi/4)
    if not f:
        b.colbox((0,.2,0),(32,.51,32))
        for i in range(4):
            with spin(b,i,4):
                for j in range(8):
                    x=4*j-14
                    with b.collide():
                        b.box((x,.04,16.4),(3.98,.79,.79),M,BR)
                    b.box((x,.44,16.4),(3.65,.035,.19),M,G)
                stairs(b,(0,0,18),0,7,.46,1.27,3)
    for i,(x,z,k,c,a) in enumerate([
          (-14,-10,'R',0,0),(2,-10,'K',0,0),(10,-6,'N',0,0),(-10,2,'P',0,0),(6,2,'P',0,0),
          (-6,10,'N',1,0),(2,10,'Q',1,0),(14,14,'R',1,0),(-2,-2,'B',1,0),
          (-14,10,'P',1,72),(10,-14,'B',1,87),(-10,-6,'P',0,-33)]):
        t='ffefd3' if c else '302b42'
        ac='328387' if c else 'cf6b46'
        with b.at((x,2.2 if a else .46,z),(95 if a else 0,a if a else 180*c,0)):
            h=dict(P=2.5,R=4.8,N=2.72,B=5.1,Q=6.6,K=7.55)[k]
            if f:
                if k in ('K','Q'):
                    gem(b,(0,h+2.61,0),(1.43,1.74,1.43),ac,P,5,.69)
                if k=='N':
                    b.box((0,h+2.42,.67),(1.36,1.69,2.64),H,t)
                b.lathe([(1.66,0),(.74,h*.52),(1.22,h),(.57,h+dict(N=4,K=3.6,Q=3.5,B=2.88,R=1.8,P=2)[k])],H,t,5,smooth=False)
                continue
            b.colbox((0,.47,0),(3.02,.96,3.02))
            b.colbox((0,h*.5,0),(1.85,h,1.85))
            b.lathe([(1.62,0),(1.78,.19),(1.78,.58),(1.54,.86),(1.32,.91),(.83,h*.68),(.76,h-.51),(1.27,h-.18),(1.22,h+.13)],H,t,10)
            for y,r in [(.63,1.78),(.98,1.39),(h-.23,1.32)]:
                b.lathe([(r,y-.09),(r,y+.09)],M,G if y==.63 else ac,8,cap=False)
            with b.at((0,h,0)):
                if k=='P':
                    gem(b,(0,1.02,0),1.08,t,H)
                elif k=='R':
                    b.lathe([(1,0),(1.52,.59),(1.52,1.2)],H,t,12)
                    for j in range(6):
                        with spin(b,j,6):
                            b.box((0,1.5,1.13),(.88,.76,.72),H,t,.1)
                elif k=='N':
                    with b.at(r=(0,40,0)):
                        b.extr([(-1.31,0),(-1.12,2.65),(-.36,4.13),(.69,3.3),(.56,2.52),(.95,.02)],1.24,H,t)
                        b.extr([(-.5,3.21),(.34,3.71),(1.88,2.4),(1.66,1.78),(1.08,1.81),(-.33,2.4)],1.32,H,t)
                        for s in sides:
                            rod(b,(.54,3.07,.58*s),(.54,3.07,.73*s),.2,ac)
                            rod(b,(-.04,3.44,s*.4),(-.36,4.58,s*.56),.34,t,H,5,.04)
                        for j in range(6):
                            with b.at((-.63-.14*j,3.56-.49*j,0),(0,0,34)):
                                b.box(O,(.82,1.04,1.37),M,ac,.12 if j%2==0 else 0)
                elif k=='B':
                    b.lathe([(.6,0),(1.14,1.26),(.88,2.02),(.08,3.02)],H,t,12)
                    gem(b,(0,2.97,0),.24,G,n=6)
                else:
                    b.lathe([(.71,0),(1.2,1.91),(1.37,2.09)],H,t,12)
                    hoop(b,1.14,1.86,.33,.36,ac,n=12)
                    for j in range(8):
                        with spin(b,j,8):
                            rod(b,(0,1.99,1.01),(0,3.15 if j%2 else 3.54,1.55),.41,G,n=4,r2=.045)
                    gem(b,(0,2.39,0),(.82,2.01 if k=='K' else 1.32,.82),'ff8442' if not c else '60dacc',P,8,.79)
                    b.mark('warm',(0,3.5,1.12))
                height=dict(P=2.1,R=1.96,N=4.04,B=2.81,Q=3.2,K=3.87)[k]
                b.colbox((0,height*.5,0),(2,height,2))


def orrery(b,f):
    with b.collide(not f):
        b.lathe([(15.5,-4),(15.5,.24),(14,.46)],F,'958780',16 if f else 40,smooth=False)
        b.lathe([(4,.4),(3,2),(1.11,3.45),(.56,13)],M,BR,6 if f else 16)
    if not f:
        for r,w,t in [(14.44,.43,INK),(13.8,.13,G),(10,.34,INK),(9.55,.1,G),(4,.4,G)]:
            if r>14:hoop(b,r,.419,w,.18,t,n=40)
            else:sweep(b,[(r+w/2,.482),(r-w/2,.482)],t,M,32)
        for i in range(24):
            with spin(b,i,24):
                b.poly([(-.34,.49,10.53),(0,.49,13.21),(.34,.49,10.53),(0,.49,10.25)],[(0,1,2,3)],M,G if i%3 else INK,orient=False)
                with b.detail(): b.box((0,.474,6.82),(.08,.042,5.1),M,INK)
                if not i%3:
                    with b.collide():
                        b.lathe([(.9,.37),(.87,.88),(.48,1.25),(.57,1.95)],F,INK,6,(0,0,14.42),False)
                    gem(b,(0,2.1,14.42),(.48,.28,.48),G,n=6)
        for y,r in [(1.22,3.72),(3.44,1.38),(4,1.29),(8,1.04),(8.6,1)]:
            b.lathe([(r,y),(r,y+.27)],M,G,16)
    with b.at((0,13.4,0)):
        gem(b,O,2.98,'ff9a3d',M,8 if f else 20,.67)
        if not f:
            for s in sides:
                b.mark('warm',(s*3,0,1))
            for i in range(16):
                with b.at(r=(44,0,0)),spin(b,i,16):
                    rod(b,(0,0,2.77),(0,0,4 if i%2 else 4.83),.31,G,n=4,r2=.03,cap=False)
        plans=[((72,14,21),12.6),((-38,17,-28),11.41),((16,24,-9),9.86),((62,-24,-36),7.3)]
        for j,(ang,r) in enumerate(plans):
            with b.at(r=ang):
                hoop(b,r,0,.41,.54,BR if j%2 else G,n=12 if f else 36)
                if not f:
                    hoop(b,r+.202,0,.11,.155,INK if j%2 else JADE,n=32)
                    for k in range(12):
                        with spin(b,k,12):
                            b.box((0,0,r),(.32,.7,.63),M,'ffda91')
        for i,(j,a,r,t) in enumerate([(0,166,1.68,'64bfbc'),(0,48,1.31,'bd5050'),(1,249,1.94,'e88648'),(1,65,.95,'afe382'),(2,5,1.56,'596bbd'),(2,212,1.3,'c591cc'),(3,128,1.09,MILK)]):
            with b.at(r=plans[j][0]),spin(b,a,360),b.at((0,0,plans[j][1]),(12*i,0,-23),r):
                gem(b,O,1,t,'marble',5 if f else 12)
                if not f:
                    hoop(b,.98,0,.09,.16,MILK if i%2 else INK,n=16)
                    for s in sides:
                        rod(b,(0,s*.86,0),(0,s*1.19,0),.25,G,n=6,r2=.15)
                    if i in (0,2,4):
                        hoop(b,1.48,0,.39,.105,G,n=20)

def rotor(b,f,r,num,t):
    with b.at(r=(90,0,0)):
        hoop(b,r,0,.82,.96,t,n=12 if f else 40)
        if f:
            hoop(b,r-.43,0,.12,.28,'42c9fe',P,10,1.4)
            return
        hoop(b,r-.42,0,.07,.33,'37d9ff',P,40,1.55)
        for i in range(num):
            with spin(b,i,num):
                b.box((0,0,r),(1.11,1.49,1.38),M,INK,.14)
                b.box((0,0,r),(.37,1.58,1.54),M,G,.065)
                for s in sides:
                    b.box((1.28*s,0,r-.12),(.78,1.12,.52),M,BR)
                    b.box((0,.8*s,r),(.16,.09,.91),P,'53dbff',emit=1.6)

def spindle_outer(b,f):
    rotor(b,f,8.82,8,'b58656')

def spindle_inner(b,f):
    rotor(b,f,5.97,6,'437981')

def spindle(b,f):
    for i in range(3):
        with spin(b,i+.5,3),b.at((0,0,12.6)):
            with b.collide(not f):
                b.box((0,-1.43,0),(5.89,5.14,6.62),F,'685d63',0 if f else .38,taper=.79)
                stem(b,[(0,.3,0,3.1),(0,4,.3,2.51),(0,13,.66,1.52),(0,18,.45,2.05),(0,23,-.66,.34)],INK,'basalt',5 if f else 8,sq=.62)
            if f:continue
            for s in sides:
                with b.at(k=(s,1,1)):
                    stem(b,[(2.45,1,.36,.81),(1.45,8,.76,.58),(1.22,15,.72,.48),(1.68,19,.34,.61),(1.23,24,-1,.07)],'ab6442',n=5)
            for y,r in [(2,3.32),(3.24,3.21),(16.9,2.39),(17.7,2.57),(18.4,2.42)]:
                b.lathe([(r,y),(r,y+.36)],M,G if y!=17.7 else JADE,8,(0,0,.4),False)
            rod(b,(0,16,-.61),(0,16,-2.81),1.29,BR,n=8,r2=.74)
            rod(b,(0,16,-2.77),(0,16,-3.01),.61,'40baff',P,8,.31,1)
            stem(b,[(0,3.2,3.16,.32),(0,9,2.82,.23),(0,16,2.66,.14)],JADE,n=5)
            for s in sides:
                with b.at((0,10,.68),k=(1,1,s)):
                    for j in range(3):
                        with b.at((0,1.77*j-1,2.06-j*.12),(0,0,45)):
                            b.box(O,(1.04,1.04,.38),M,BR,.09)
                            b.box((0,0,.21),(.52,.52,.11),P,'279acf',emit=1.27)
            chips(b,0,0,3.25,1.28,6)
    with b.at((0,16,0)):
        gem(b,O,(2.21,3.77,2.21),'1686ff',P,6 if f else 10,1.16)
        if not f:
            for s in sides:
                b.mark('warm',(0,1,2.85*s))
                rod(b,(0,s*2.72,0),(0,s*4.52,0),1.16,INK,n=7,r2=.04)
            hoop(b,2.27,0,.43,.48,MILK,n=16)
            for i in range(6):
                with spin(b,i,6):
                    b.box((0,0,2.22),(.32,1.53,.51),M,G,.075)
    with b.at((1,1.5,.5),(-11,6,-6)):
        with b.collide(not f):
            hoop(b,9.7,0,1.18,1.14,BR,n=14 if f else 36)
        if not f:
            for i in range(9):
                with spin(b,i,9):
                    with b.collide():
                        b.box((0,0,9.7),(1.77,1.68,1.82),M,INK,.2)
                    b.box((0,0,9.7),(.47,1.76,1.86),M,G)
            hoop(b,9.7,.56,.32,.12,JADE,n=36)

def assembly(b,f):
    spindle(b,f)
    for fn,a in [(spindle_outer,(8,16,0)),(spindle_inner,(-29,-23,0))]:
        with b.at((0,16,0),a):
            fn(b,f)


def review():
    """For preview.py only. Compose the separate rotating parts at their rest angles."""
    if 'wo_assembly' in sys.argv:
        from pathlib import Path
        from kit import GAME
        import atexit
        tmp=Path(GAME)/'models'/'wo_assembly.glb'
        if not tmp.exists():
            atexit.register(tmp.unlink,missing_ok=True)
            make(assembly)


def library(b,f):
    # Rising cloister with a continuous stair on the outside of the stacks.
    with b.collide(not f):
        b.lathe([(13.3,-4),(13.3,.17)],F,'827172',16 if f else 32,smooth=False)
    colors=['b65945','467781','636586','d29660','95424a','69857e',MILK]
    for i in range(24):
        y=.17+i*.8
        with spin(b,i+3,16):
            z=8.51
            with b.collide(not f):
                b.box((0,y+2.36,z),(3.42,5.23,1.42),W,'5b3740',0)
                if i<5:
                    b.box((0,(y-1)/2,z),(3.41,y+1,1.28),'castle','917a72')
                if f:
                    if i>=5 and i%2:
                        h=y+1 if i<16 else 8.1
                        b.box((0,y-h/2,8.61),(1.55,h+.41,1.74),F,'655b61')
                    b.box((0,y,10.78),(4.6,.78,3.38),F,MILK)
                    continue
            for j in range(4):
                with spin(b,j-1.5,64):
                    a=pi/64
                    with b.collide():
                        b.prism([(r*sin(u),r*cos(u)) for r,u in [(9,-a),(9,a),(12.64,a),(12.64,-a)]],y-.62+j*.2,y+.2+j*.2,F,'d9c9b5')
            for j in range(4):
                b.box((0,y+.54+j*1.4,z),(3.45,.2,1.89),M,BR if j!=3 else G)
            for j in range(3):
                x=-1.46
                while x<1.15:
                    w=min(b.r.uniform(.54,.93),1.47-x)
                    h=b.r.uniform(.72,1.21)
                    k=y+.64+1.4*j
                    with b.at((x+w*.5,k+h*.5,9.29),(0,0,-9 if x< -1.45 and i%3==1 else 0)):
                        a=w*.5-.017
                        b.poly([(x1,y1,z1) for x1 in (-a,a) for y1 in (-h*.5,h*.5) for z1 in (-.19,.195)],[(1,3,7,5),(0,1,3,2),(4,5,7,6),(2,3,7,6)],'leather',b.r.choice(colors))
                        if w>.78:
                            for u in (-.27,.3):
                                with b.detail(): b.poly([(-w*.44,h*u,.2),(w*.44,h*u,.2),(w*.44,h*u+.064,.2),(-w*.44,h*u+.064,.2)],[(0,1,2,3)],M,G,orient=False)
                    x+=w
            with spin(b,-.5,16):
                b.box((0,y+2.26,8.64),(.42,5.68,2.24),M,INK)
                b.box((0,y+4.96,8.64),(.58,.32,2.38),M,G)
                if i%4==0:
                    gem(b,(0,y+5.52,8.67),(.37,.78,.37),FIRE,P,5,.76)
                rod(b,(0,y-.4,12.41),(0,y+1.44,12.41),.145,INK,n=4)
                rod(b,(0,y+1.36,12.41),polar(tau/16,12.41,y+2.16),.105,BR,n=4,cap=False)
                with b.collide():
                    h=y+1 if i<16 else 8.1
                    b.box((0,y-h/2,8.69),(.89,h+.58,2.33),F,'655b61')
                b.box((0,y-.52,8.69),(1.24,.46,2.61),M,BR)
                if i>3:
                    rod(b,(0,y-2.67,9.46),(0,y-.55,12.29),.19,INK,n=4,cap=False)
    if f:return
    with spin(b,2.5,16):
        with b.collide():
            b.box((-.47,.1,10.75),(.99,.35,3.47),F,'e0d6bd')
    with spin(b,26.5,16):
        rod(b,(0,18.97,12.41),(0,20.66,12.41),.145,INK,n=4)
        b.box((0,21.27,8.66),(.39,5.61,2.13),M,INK)
    with b.collide():
        b.lathe([(3.59,.16),(3.44,.62),(2.67,1.16)],F,'534861',12)
    with b.at((0,1.23,0),(15,0,0)):
        for d in sides:
            with b.at(k=(d,1,1)):
                with b.collide():
                    b.box((1.65,.1,0),(3.34,.36,4.92),M,BR,.1)
                    b.extr([(0,.24),(3.09,.24),(3.1,.81),(1.21,1.26),(0,.78)],4.54,H,MILK)
                for j in range(5):
                    b.box((3.105,.32+.105*j,0),(.04,.037,4.54),F,'a78f7c')
                for j in range(3):
                    rod(b,(.02,.71,0),(.81+.52*j,2.67-.36*j,.13),.077,G,n=4)
                    with b.at((0,.75,0),(0,0,33-j*12)):
                        b.box((.03,1.04,0),(.075,2.08,3.79),H,'f6dbb7')
    for i in (0,12):b.mark('warm',polar(tau*(i+2.5)/16,9.48,i*.8+5.72))

def whale(b,f):
    # +Y along the body, +Z at the throat.
    with b.at((-1,0,-4),(9,-46,-22)):
        body=[(0,-6,0,3.32,3.39),(0,1,0,4.57,4.47),(0,7,0,5.89,5.49),(0,13,0,6.71,6.56),(0,18,0,6.61,6.61),(0,23,-.24,5.69,5.68),(0,27,-.76,4.36,4.24),(0,29.3,-1.14,2.81,2.43),(0,30,-1.41,.83,.71)]
        with b.collide(not f):
            stem(b,body[::2] if f else body,'486383','cliff',9 if f else 22,True,.85)
            stem(b,[(0,1,3.52,1.81,1.23),(0,9,4.07,4.51,2.9),(0,16,3.5,6.14,4.2),(0,22,3.13,5.52,3.88),(0,26,2.04,4.32,2.72),(0,28.71,.86,2.22,1.72),(0,29.37,.18,.67,.87)],'c1c8bc',H,8 if f else 20,True)
            stem(b,[(0,7,-4,.9,2),(0,6,-7,.74,1.76),(0,3,-10.89,.18,.42)],'314660','cliff',5 if f else 9)
        for d in sides:
            with b.at(k=(d,1,1)):
                with b.collide(not f):
                    stem(b,[(4.58,13.19,2.42,2.61,1.4),(7.61,11.62,3.47,2.32,1.22),(11.64,10.9,4.54,2.08,.96),(15.1,10.2,4.23,1.16,.63),(17.1,10.4,3.1,.22,.17)],'375277','cliff',5 if f else 10,True)
                if f:
                    for y,a,r in [(10,133,6),(16,136,6.7),(21,158,6.26),(24,139,5.54),(8,63,6)]:
                        rod(b,polar(radians(a),r-.94,y),polar(radians(a),r+1.16,y),1.58,'c29c79',F,5,.81)
                        rod(b,polar(radians(a),r+1.1,y),polar(radians(a),r+1.22,y),.72,FIRE,P,4,e=.8)
                    continue
                stem(b,[(6.31,16.8,2.19,.08),(6.19,18.15,2.6,.27),(5.69,21,2.84,.27),(5.11,23.41,2.81,.24),(4.17,26,2.32,.22),(2.62,28.18,1.62,.18),(.08,29.36,.79,.15)],INK,'basalt',7)
                with b.at((6.51,16.49,1.08),(0,77,0)):
                    gem(b,O,(1.12,.92,.42),INK,n=10)
                    gem(b,(0,0,.35),(.54,.47,.2),'ffb754',P,9,.74)
                    gem(b,(.06,0,.48),(.21,.38,.16),INK,n=7)
                for j in range(5):
                    a=(j+.5)*.25
                    stem(b,[(r*sin(a),y,z+h*cos(a),.091) for y,z,r,h in [(5,3.71,3.1,2.16),(9,4.07,4.51,2.9),(16,3.5,6.14,4.2),(22,3.13,5.52,3.88),(26,2.04,4.32,2.72),(28.71,.86,2.22,1.72)]],'728d93',F,5)
                for y,a,r,w in [(7,120,5.65,1.25),(10,133,6,1.61),(10,108,6.32,.72),(13,115,6.61,1.14),(16,136,6.7,1.46),(19,126,6.36,.76),(21,158,6.26,1.42),(24,139,5.54,1.05),(24,114,5.29,.74),(8,63,6,1.13),(5,53,5.29,.64)]:
                    with b.at(r=(0,a,0)),b.at((0,y,r-.54),(90,0,0),w):
                        b.lathe([(1.16,-.68),(1.26,.14),(.83,1.13),(.68,1.29)],F,'d5b89b',8,smooth=False)
                        hoop(b,.58,1.3,.29,.28,BR,n=8)
                        rod(b,(0,1.28,0),(0,1.36,0),.52,'ffae45',P,8,e=.9)
                        for j in range(2):
                            with spin(b,j,4):
                                b.box((0,1.4,0),(.098,.18,1.17),M,INK)
                        if y==10 and a==133:b.mark('warm',(0,1.61,0))
                for j in range(6):
                    a=radians(86+7*j)
                    with b.at(r=(0,degrees(a),0)):
                        gem(b,(0,25.51+.82*sin(j*1.4),4.93+.54*cos(j*1.4)),( .49,.57,.54),'8eabae','cliff',6)
    if not f:
        chips(b,-1,-4,5.3,2.56,23,'718493','cliff')
        for j in range(14):
            with spin(b,j,14,(-1,0,-4)):
                with b.collide():
                    stem(b,[(0,-4,5.29,1.69),(0,1,5.88,1.52),(0,b.r.uniform(2.5,6.9),7.19,.17)],'8cabad','cliff',5)


def tree(b,f,c,k,colors):
    with b.at(c,k=k):
        with b.collide(not f):
            stem(b,[(0,-.51,0,1.22),(-.52,1.52,.26,.91),(-.25,2.8,.34,.78),(1.12,4.3,0,.67),(1.64,6.5,-.44,.4),(1.16,8.81,-.63,.23)],'6d3e35','bark',5 if f else 9)
        if not f:
            for j in range(6):
                with spin(b,j,6):
                    stem(b,[(0,1.47,.31,.56),(0,.43,1.21,.36),(.54,.12,2.69,.06)],'693d35','bark',5)
        for j,(x,y,z,r) in enumerate([(1.41,9,-.74,3.66),(4.89,7.35,-.15,2.67),(-3.51,6.34,.72,3.09),(-1.81,7.67,-2,2.12),(1.3,5.73,2.8,1.87)]):
            if f and j>2: continue
            if f:rod(b,(.36,3.64,.12),(x,y,z),.49,'724534','bark',4,.21)
            if not f:
                stem(b,[(.36,3.64,.12,.5),(x*.5,4.78,z*.66,.38),(x*.86,y-1.66,z,.24),(x,y,z,.11)],'724534','bark',6)
                rod(b,(x*.69,y-2,z),(x+1,y-.24,z),.18,'724534','bark',5,.06)
            for i in range(1 if f else 7):
                a=i*2.4
                s=r*(.52 if i else 1)
                p=(x+r*.81*sin(a)*(i>0),y+.6*sin(i*4),z+.77*r*cos(a)*(i>0))
                b.rock(p,(s,s*.57,s*.82),'forest',colors[(i+j)%len(colors)],1 if i or f else 2,.39,.63,3)

def hands(b,f):
    t='dac2a4'
    for d in sides:
        with b.at(k=(d,1,1)):
            with b.collide(not f):
                stem(b,[(10,-5,0,4.31,4.7),(9,1,0,3.68,4.47),(8,5,0,2.98,3.14),(7,8,0,2.67,3.21),(6.19,11,0,2.42,4.58),(6.23,13,0,2.14,5.28),(6.66,14.48,0,1.84,4.71)],t,H,6 if f else 14,True,.72)
                for i,(z,h) in enumerate([(-3.58,5.96),(-1.23,7.6),(1.32,7.2),(3.67,5.59)]):
                    x=7.22-.094*z*z
                    path=[(x-.27,12.65,z,1.43),(x+.83,14.66,1.08*z,1.36),(x+1.4,13.3+h*.53,z*1.29,1.24),(x+1.31,13.68+h*.79,z*1.4,1.13),(x+.67,13.87+h,z*1.47,.89),(x+.21,14.47+h,z*1.48,.53)]
                    stem(b,path[::2] if f else path,t,H,4 if f else 9,True,.74,not f)
                    if not f:
                        with b.at((x+1.46,13.79+h,z*1.46),(0,-z*7,31)):
                            gem(b,O,(.24,.89,.66),'fbe4bf',H,7)
                stem(b,[(6.39,10.23,3.19,2),(5.21,11.83,5.7,1.84),(3.16,13.95,7.12,1.48),(1.95,15.9,7.36,1.24),(1.51,16.74,7.08,.81)],t,H,5 if f else 10,True,.75)
            with b.at((8.34,3.71,0),(0,0,14)):
                b.lathe([(4.92,-2.41),(4.28,1.96)],M,JADE,7 if f else 14,smooth=False)
                if not f:
                    for y,r in [(-2.38,5.17),(-1.63,5.01),(1.38,4.64),(2,4.63)]:
                        b.lathe([(r,y-.21),(r,y+.21)],M,G,14)
                    for i in range(14):
                        with spin(b,i+.5,14),b.at((0,0,4.45),(-7,0,45)):
                            b.box(O,(1.46,1.46,.38),M,INK)
                            b.box((0,0,.19),(.88,.88,.28),M,G)
            if not f:
                chips(b,10,0,4.53,1.84,14,'8b9b91')
    with b.collide(not f):
        b.lathe([(2.32,9.83),(5.73,12.34),(7.65,15.55),(7.7,16.13)],F,INK,10 if f else 32,smooth=False)
        b.lathe([(7.21,16.12),(7.21,16.36)],P,'36bccc',10 if f else 32,emit=.31)
        b.lathe([(2.41,16.27),(1.75,16.97)],'mossrock','91ae67',7 if f else 13,smooth=False)
    if not f:
        for y,r in [(12.34,5.73),(14.84,7.32),(16.19,7.65)]:
            hoop(b,r,y,.61,.43,G,n=32)
        for r in (2.76,3.09,5.13):
            hoop(b,r,16.36,.081,.04,'abfdf0',P,32,.51)
        for j in range(13):
            with spin(b,j,13):
                r=b.r.uniform(3.1,6.5)
                gem(b,(0,16.41,r),(.67,.069,.57),'548648',n=6)
                if j%3==0:
                    gem(b,(0,16.59,r),.23,'ffbd88',P,5,.67)
        for s in sides:b.mark('warm',(s*3,17,2))
    tree(b,f,(0,16.92,0),1.22,['ce3f35','ff7737','fcac3e','b7393e'])


def giant(b,f):
    t='98aaa4'
    stone='cliff'
    with b.collide(not f):
        b.box((0,.57,-4),(14,9.14,10.6),'mossrock','6a7676',0 if f else .91,taper=.9)
        stem(b,[(0,4,-3,5.42,4),(0,8,-4,5.3,4.3),(0,15,-4.32,6.94,4.85),(0,18,-4.05,7.5,4.25),(0,19,-3.56,5.95,3.71),(0,20,-3,3.43,2.92)],'506776',F,6 if f else 12,False,.68)
    for s in sides:
        with b.at(k=(s,1,1)):
            with b.collide(not f):
                stem(b,[(2.8,6.6,-4,3.44),(4,7.48,.5,3.24),(5,8.1,4.42,2.86)],'596774',F,5 if f else 10,False,.68)
                stem(b,[(5,1,6,2.29),(5.18,5.41,5.41,2.39),(5,8.56,4.44,2.81),(5,9.85,4,2.19)],t,stone,5 if f else 10,False,.73)
                stem(b,[(5,-.63,7.48,2.53,4.01),(5,1.35,7.74,2.72,3.92),(5,2.78,6.31,2.31,2.61)],t,stone,5 if f else 10,False,.71)
                stem(b,[(5.57,16.67,-4,3.01),(8.2,16.39,-3.27,3.25),(9.29,12.87,-2.22,2.63),(9.09,9.65,-1.4,2.41)],t,stone,6 if f else 10,False)
                stem(b,[(8.99,9.75,-1.7,2.43),(8.93,10.28,1.45,2.34),(8 if s==1 else 6.81,11.69,5.15,1.77)],t,stone,5 if f else 10,False)
                gem(b,(7.91 if s==1 else 5.88,11.87,7.25 if s==1 else 5.71),(2.94,1.48,2.91),t,stone,5 if f else 10)
            if f:
                for j in range(3):
                    rod(b,(6+j*1.68,17.6,-3),(6+j*1.68,19.98,-3),.91,'c68541',W,5,1.46)
                continue
            for j in range(4):
                x=6.06+j*1.24
                if s==1:
                    path=[(x,11.85,8,.81),(x+.22,12.29,10.11,.68),(x+.25,13.1-.12*j,11.19,.55),(x,13.64-.17*j,11.37,.36)]
                else:
                    path=[(x-2.2,11.88,6.18,.78),(x-2.32,11.17,7.98,.71),(x-2.39,9.42+.21*j,8.34,.57)]
                stem(b,path,t,stone,6)
                gem(b,(3.18+1.22*j,1.11,10.98-j*.16),(.75,1.01,1.41),t,stone,6)
            stem(b,[(6 if s==1 else 4,12,5.41,1.12),(4.74 if s==1 else 2.61,12.69,6.66,.97),(4.53 if s==1 else 2.36,13.46,7.86,.57)],t,stone)
            for j in range(2):
                rod(b,(8.55,10.66,2+j*.95),(8.43,10.83,2.66+j*.95),2.46-j*.12,BR if j else INK,n=10)
                b.lathe([(2.66,2.51+j*.67),(2.64,2.91+j*.67)],M,INK if j else BR,10,(5,0,5.94),False)
            for j in range(7):
                a=j*2.4
                x,z=(7.59+2.38*sin(a),-3.4+2.46*cos(a)) if j else (7.31,-3.25)
                y=(18.35 if j else 19.43)-.27*max(0,x-8)
                with b.at((x,y,z),(0,13*j,0),1.28 if not j else .87):
                    b.lathe([(.78,-1.14),(1.28,.12),(1.13,.61)],'thatch','96502e',7,smooth=False)
                    hoop(b,1.12,.51,.46,.33,'d7984b',W,7)
                    for k in range(4):
                        with spin(b,k+.24*j,4):
                            rod(b,(-1,.33,1),(1.43,.76,1),.11,'f4b565',W,4)
                    for k in range(2):
                        gem(b,(k*.65-.28,.78,.11),(.32,.43,.31),'b9e6d1',H,5)
            chips(b,5,7,4.43,1.12,6)
    with b.at((0,19.8,-2.96),(11,17,-5)):
        stem(b,[(0,-.44,0,2.78,2.68),(0,1.4,0,3.46,3.24),(0,5.01,0,3.94,3.71),(0,7.12,0,3.44,3.31),(0,8.46,0,2.04,1.97)],t,stone,7 if f else 12,False,.69)
        stem(b,[(0,-4.53,3.89,.67,.63),(0,-1.81,3.02,2.21,1.36),(0,1.42,2.1,3.27,1.72)],'728488',stone,5 if f else 9)
        if f:
            b.box((0,3.17,3.38),(1.32,2.98,1.84),H,t)
            b.box((0,4.38,3.46),(5.91,.81,.81),F,'54635e')
        if not f:
            for s in sides:
                with b.at(k=(s,1,1)):
                    gem(b,(3.65,2.96,.14),(.76,1.51,.99),t,stone,8)
                    stem(b,[(.21,4.63,3.46,.62),(1.47,4.57,3.46,.66),(3.21,4.92,2.59,.33)],'647671',stone,6)
                    stem(b,[(.72,3.51,3.49,.12),(1.52,3.33,3.45,.23),(2.8,3.61,3,.085)],INK,stone,6)
                    stem(b,[(.12,1.55,3.94,.45),(1.22,1.39,3.74,.63),(2.72,.25,3.28,.41)],'536667',F,6)
                    for j in range(3):
                        stem(b,[(.36+j,1.36,3.37-j*.19,.72),(.34+.87*j,-.61,3.99-j*.25,.6),(.21+.45*j,-4.73+j*.96,4.21,.28)],'6b8181',F,6)
            stem(b,[(0,1.91,3.68,.64),(0,2.39,4.02,.96),(0,4.85,3.26,.49)],t,H,6,False,.58)
            b.lathe([(4.11,5.38),(4.26,6.29),(3.71,6.72)],'mossrock','698060',12,smooth=False,sq=.72)
            for j in range(8):
                with spin(b,j,8):
                    b.rock((0,7.23,2.05),(1.85,1.56,1.82),'mossrock','88995c',1)
    if not f:
        for s in sides:
            with b.at(k=(s,1,1)):
                stem(b,[(5,18,-6.97,.52),(3.68,16,-8.32,.6),(3.1,12,-8.4,.5),(3.31,7,-7.92,.46)],'384b61',F,6)
                stem(b,[(5.35,18.35,-2.1,.51),(4.16,17.1,.49,.42),(2.43,14.53,.82,.41),(0,12.92,.76,.39)],BR,n=6)
                for j in range(3):
                    gem(b,(1.27+j*.91,13.74+j*.89,.84),.57,JADE,n=6)
                b.box((3,1.76,-9.04),(6,.38,.73),F,'87928a')
                chips(b,5,-6,3,1.38,8)
        with b.at((0,12.21,.81),(0,0,45)):
            b.box(O,(2.13,2.13,.67),M,G,.24)
            b.box((0,0,.37),(1.21,1.21,.24),M,JADE,.08)
    with b.at((7.86,13,7.69)):
        b.lathe([(1.12,.21),(1.44,2.89)],P,'ffb545',6 if f else 8,emit=.96)
        b.lathe([(1.83,2.89),(.51,4.27)],M,INK,6 if f else 8,smooth=False)
        if f:return
        b.lathe([(1.66,-.19),(1.61,.56)],M,BR,8)
        for j in range(8):
            rod(b,polar(j*pi/4,1.19,.49),polar(j*pi/4,1.54,3.12),.11,INK,n=4)
        for y,r in [(.41,1.64),(2.87,1.82),(4.12,.65)]:
            b.lathe([(r,y),(r,y+.23)],M,G,8)
        with b.at((0,4.94,0),(90,0,0)):
            hoop(b,.76,0,.18,.19,G,n=10)
        for d in sides:b.mark('warm',(0,1.71,d*1.61))


def airship(b,f):
    # Two sheared halves with torn fabric stretched over hoops.
    wood='976141'
    for s in sides:
        with b.at((2.18*s,.23,0),(0,s*8,0),k=(s,1,1)):
            with b.at(r=(0,0,18 if s==1 else 5)):
                deck=[(0,-3.4),(9,-3.41),(13,-2.57),(16.6,0),(13,2.57),(9,3.41),(0,3.4)]
                with b.collide(not f):
                    b.prism(deck,-.77,0,W,'cc9665')
                    stem(b,[(.1,-2.09,0,1.29,2.31),(9,-1.62,0,1.65,3.22),(13,-1.24,0,1.29,2.31),(16.2,-.32,0,.43,.31)],wood,W,5 if f else 9,False,.68)
                    if not f:
                        for j in range(7):
                            x=1.14+j*2.03
                            with b.at((x,0,0),(0,b.r.uniform(-9,9),0)):
                                b.box((-1.61 if not j else 0,-.29,0),(4.4 if not j else .42,.45,6.51 if j<5 else 4.5),W,'b47a51')
                for d in sides:
                    with b.at(k=(1,1,d)):
                        path=[(0,.16,3.4,.23),(9,.16,3.4,.23),(13,.29,2.57,.24),(16.6,.77,0,.29)]
                        stem(b,path,G,n=4 if f else 6)
                        if f:
                            for x in (4,10):rod(b,(x,0,3.4),(x,11,5.72),.23,wood,W,3)
                        if not f:
                            for i in range(7):
                                x=.55+i*1.98
                                r=3.4-max(x-9,0)*.21
                                with b.collide():
                                    stem(b,[(x,-2.62,r*.45,.21),(x,-1.57,r*.85,.24),(x,.15,r,.21),(x,b.r.uniform(1,3.34),r+.16,.13)],wood,W,5)
                            for j,x in enumerate((3.7,9.41,13.8)):
                                rod(b,(x,0,2.94 if j<2 else 2),(x-.2,10.93,5.94 if j<2 else 4.89),.106,'614235',W,4,cap=False)
                                rod(b,(x,1,3.2),(x+1.21,8.21,4.88 if j<2 else 3.46),.08,BR,W,4,cap=False)
                if not f:
                    for i in range(5):
                        with b.at((b.r.uniform(-.7,.4),0,i*1.21-2.42),(0,0,b.r.uniform(-28,10))):
                            b.box((-1,.07,0),(b.r.uniform(1.8,3.23),.18,.72),W,'d3a374')
                    rod(b,(14,.09,0),(19.81,2.31,0),.41,G,n=7,r2=.082)
                # stations along the long axis
                sta=[(-1,4.9),(2.21,5.8),(5.42,6.23),(8.63,6.21),(11.84,5.64),(15,4.18),(17.61,1.91),(18.6,.42)]
                def p(j,a,r=0):
                    x,w=sta[j]
                    return V([x,11.18+(w+r)*cos(a),(w+r)*sin(a)])
                n=8 if f else 16
                if not f:
                    for j in (1,2,3,4,5):
                        with b.at((sta[j][0],11.18,0),(0,0,90)):
                            hoop(b,sta[j][1],0,.28,.38,BR if j%2 else '6d4038',W,16)
                for i in range(n):
                    a,c=tau*i/n,tau*(i+1)/n
                    if i%2==0:
                        stem(b,[(*p(j,a),.15) for j in (range(1,8,2) if f else range(8))],G if i%4==0 else wood,n=3 if f else 5,cap=False)
                    col=('b73535','d6533b','e5894c','f5d593','b53731','902a37','e4b278','c24630')[(i*16//n)%8]
                    start=(1,2,4,4,5,3,5,3,1,2,2,1,3,1,2,1)[i*16//n]
                    if s<0:start=max(1,start-1)
                    if f:start=3
                    js=list(range(start,8,2)) if f else list(range(start,8))
                    if js[-1]!=7:js.append(7)
                    tris=[]
                    for j,k in zip(js,js[1:]):
                        u,v,w,x=p(j,a),p(j,c),p(k,c),p(k,a)
                        tris.extend([[u,v,w],[u,w,x]])
                        if j==start and not f:
                            for m in range(3):
                                q=u+(v-u)*m/3
                                h=u+(v-u)*(m+1)/3
                                tris.append([q,h,(q+h)/2+V([-b.r.uniform(.81,3.96),-b.r.uniform(.97,4.38),1.21])])
                    t=V(tris)
                    b.tri(np.concatenate([t,t[:,::-1]]),None,None,'fabric',col)
                if not f:
                    rod(b,(17.57,11.18,0),(19.11,11.18,0),1.94,INK,n=10,r2=.52)
                    if s<0:
                        for j in range(3):
                            with b.at((18.99,11.18,0),(17+120*j,0,0)):
                                b.extr([(-1.42,.41),(.24,0),(.56,6.04),(-.32,5.19)],.39,M,BR)
                if f and s<0:
                    for j in range(3):
                        with b.at((18.99,11.18,0),(17+120*j,0,0)):
                            b.box((0,3,0),(1.11,6.16,.43),M,BR)
                if s>0:
                    with b.collide(not f):
                        b.box((10,1,0),(4,2.7,4.04),W,wood,0 if f else .17)
                    if f:b.box((10,1.26,0),(3.44,.98,4.13),P,FIRE,emit=.83)
                    if not f:
                        b.box((10,2.57,0),(4.44,.54,4.44),M,JADE,.11)
                        for d in sides:
                            for j in range(3):
                                b.box((8.76+1.21*j,1.26,d*2.04),(.82,.98,.12),P,FIRE,emit=.83)
                            b.mark('warm',(10,1.34,d*2.56))
        with b.collide(not f):
            b.box((8*s,-1.76,-.88),(6,4.48,4.5),'rubble','806556',taper=.85)
    tree(b,f,(-4.11,0,1.37),1.21,['649444','9ebf56','307569','44824c'])
    if f:return
    for j,(x,z,y) in enumerate([(-6,5,1),(-4,5.4,.84),(-5.2,5.37,2.69),(1.3,6,.87),(4.1,4.3,.89),(8.3,5.6,.82),(2.4,8.8,.81)]):
        with b.at((x,y,z),(6,33*j,4)):
            with b.collide():
                b.box(O,(1.71,1.71,1.71),W,'d59a62',.11)
            for d in sides:
                b.box((d*.66,0,0),(.19,1.79,1.81),M,INK)
            with b.at(r=(0,0,41)):
                b.box(O,(.21,1.97,1.82),W,'804b39')
    chips(b,1,0,5,1,12)


def dragon(b,f):
    ivory='e8d3ac'
    joint='ad8564'
    def bone(path,r=6,t=ivory):
        stem(b,path,t,'marble',r,False,.86)
    def back(i):
        a=radians(-48-i*10.45)
        return polar(a,11.1+.74*cos(i*.35),.69+7.72*np.exp(-((i-11.7)/7.12)**2)+1.12*np.exp(-(i/4)**2))
    def width(i):
        return 1.36-(max(0,i-15)/15)*1.15
    # Bent chain of vertebrae with transverse arches.
    for i in range(29):
        if f and i%2:continue
        a,c=back(i),back(i+(2 if f else 1))
        r=width(i)
        with b.collide(not f):
            rod(b,a,c,r,joint if not f else ivory,H,4 if f else 7,width(i+1),cap=False)
        if f:
            if i in (4,6,8,10,12,14,16,18,20):
                rod(b,a,a+V([.76,3.47,0]),1.12,ivory,H,4,.1,cap=False)
            continue
        with b.at(a,(0,-48-i*10.45,0)):
            with b.collide():
                gem(b,O,(r*1.14,r*1.33,r*1.48),ivory,H,6)
            bone([(0,r,0,r*.61),(-.41*r,1.99*r,.15,r*.36),(-1.02*r,2.89*r,.42,.06)],5)
    for j in range(11):
        i=6+j
        if f and j%2:continue
        h=back(i)[1]
        w=min(5.01,h*.71)
        for s in sides:
            with b.at(back(i),(0,-48-i*10.45,0),k=(1,1,s)),b.collide(not f):
                path=[(0,.27,.63,.71),(-.18,-.62,w*.84,.55),(-.48,-h*.36,w,.41),(-.53,-h*.74,w*.84,.36),(-.94,-h-.47,w*.41,.25)]
                if f:
                    rod(b,path[0][:3],path[2][:3],.52,ivory,H,3,cap=False)
                    rod(b,path[2][:3],path[-1][:3],.43,ivory,H,3,cap=False)
                else:bone(path)
    for j,s in enumerate(sides):
        # Wing joints and three long finger rays
        a=back(9+j*3)
        p=(-13+8*j,12.7+2*j,-6-6*j)
        q=(-7+8*j,18.3-j*3,-11-5*j)
        for u,v in [(a,p),(p,q)]:
            rod(b,u,v,.81,ivory,H,4 if f else 8,.56,cap=False)
        if not f:
            gem(b,p,1.07,joint,H,8)
            gem(b,q,.96,ivory,H,8)
            bone([(*q,.78),(q[0]-.51,q[1]+1.21,q[2],.49),(q[0]+.25,q[1]+2.7,q[2]+.42,.05)])
        for k in range(3):
            end=(7+k*3,.17+k*.26,-15+k*5-5*j)
            m=(2+k*2,14+2*k-j*2,-14+2.66*k-4*j)
            if f:
                rod(b,q,end,.58,ivory,H,3,.22,cap=False)
            else:
                bone([(*q,.52),(*m,.43),(*end,.26)])
                with b.collide():
                    bone([(*end,.32),(end[0]+1.57,-.27,end[2]+.56,.04)],5,joint)
                gem(b,m,.54,joint,H,6)
                bone([(*m,.44),(m[0]+1.36,m[1]+.76,m[2],.06)],5)
        if not f:
            with b.collide():
                foot=((6 if j else -7),.6,-1)
                bone([(*back(14 if j else 7),.83),(s*10,3,1.11,.78),(*foot,.59)])
                for u in range(3):
                    bone([(*foot,.56),(foot[0]+(u-1),.79,.57,.42),(foot[0]+(u-1)*1.63,.11,1.82,.08)],5)
    with b.at(back(0),(-7,75,0)):
        with b.collide(not f):
            bone([(0,.11,-1.55,2.07,1.87),(0,.66,.5,3.39,2.79),(0,.09,2.43,2.47,1.79),(0,-.41,4.82,1.83,1.03),(0,-.44,6.18,1.59,.92)],6 if f else 10)
            bone([(0,-1.02,0,2.58,.81),(0,-2.05,4.15,1.91,.62),(0,-1.95,6.09,1.66,.53)],6 if f else 9,joint)
        for s in sides:
            with b.at(k=(s,1,1)):
                bone([(1.89,1.87,-.16,1.06),(3.18,3.21,-1.22,.91),(4.18,4.82,-3.54,.51),(4.11,6.13,-5.71,.05)],4 if f else 8)
                if f:
                    gem(b,(2.31,1.12,1.13),(.87,1.07,.92),INK,F,5)
                    continue
                bone([(2.24,.24,.34,.92),(4.64,1.51,-.57,.63),(6.39,2.22,-2.53,.05)])
                with b.at((2.63,1.06,1.28),(0,51,0)):
                    gem(b,O,(1.57,1.26,.76),'372c34','basalt',10)
                    bone([(-1.62,1.09,.17,.56),(.04,1.51,.32,.59),(1.78,.96,.11,.43)])
                    bone([(-1.64,-.21,.23,.37),(-.07,-1.04,.51,.39),(1.66,-.39,.27,.32)])
                gem(b,(.87,-.24,6.18),(.39,.31,.16),'443133',F,7)
                for i in range(6):
                    z=2.83+i*.6
                    x=2.2-i*.14
                    rod(b,(x,-.86,z),(x+.03,-1.91-.39*(i%2),z+.12),.32,MILK,H,5,.04)
        if not f:
            for i in range(4):
                bone([(0,1.84-i*.5,1.45+i,.51),(0,3-i*.61,1+i,.085)],5)
    with b.collide(not f):
        b.lathe([(4.71,-4),(4.76,.31),(3.28,.83)],'basalt','443f55',8 if f else 14,smooth=False)
        b.lathe([(1.17,.66),(2.49,1.87),(2.72,3.63),(2.1,5.87),(.89,7.13),(.15,7.44)],P,'ff7540',6 if f else 18,emit=.89)
    if f:return
    for i in range(13):
        with spin(b,i,13):
            h=b.r.uniform(2.34,4.83)
            stem(b,[(0,.04,3.61,.89),(0,1.41,3.01,.71),(0,h,2.79,.04)],'61394c','obsidian',5)
            y=4.64+.64*sin(i*2)
            with b.at((0,y,2.69-(y-3.63)*.28),(-17,0,0)):
                gem(b,O,(.24,.57,.1),'ffcf59',P,5,1.1)
    for s in sides:b.mark('warm',(2.9*s,3.12,1.23))
    chips(b,0,0,4.21,1.35,15,'605366','basalt')


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for name in 'door bell clock chess orrery spindle spindle_outer spindle_inner library whale hands giant airship dragon'.split():
        if not args or name in args:
            make(globals()[name])

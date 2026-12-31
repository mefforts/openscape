"""Pocket worlds. Blender -b --factory-startup --python hidden.py [-- library ...]
Optional --draft skips AO. --review renders the exported assets from in-game cameras.
"""
import os, sys, math, random
HOME=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HOME)
from kit import B, norm, np, hexc, GAME
from math import sin,cos,pi,radians,degrees,atan2,sqrt
V=np.array
O=(0,0,0)
S=(-1,1)
T=2*pi
P,M,W,F,H,BK='paint','brushed','planks','flagstone','holystone','bark'
ink,coal,iron,wood,copper,gold,ivory,cream,jade,red,light,ice='202036','34283b','45506a','a85837','d77b49','ffbf5c','fff0ce','ffd695','20938b','ba3444','ffae43','88f9ff'
names='library tide orchard clockwork snow forge garden choir'.split()
def polar(a,r,y=0): return V([sin(a)*r,y,cos(a)*r])
def angles(n): return np.arange(n)*T/n
def box(p,s,c,l=P,d=0,e=0,t=1,col=False):
    b.box(p,s,l,c,0 if far else d,emit=e,taper=t)
    if col and not far: b.colbox(p,s)
def block(x,y,z,w,h,d,c,l=P,r=.1,col=True):
    box((x,y+h/2,z),(w,h,d),c,l,r,col=col)
def post(p,r,h,c,l=M,n=10,e=0,r2=None,col=False):
    x,y,z=p
    b.cyl(p,(x,y+h,z),r,r2,l,c,n if not far else min(n,8),emit=e,smooth=n>=8)
    if col and not far: b.colbox((x,y+h/2,z),(r*1.72,h,r*1.72))
def lat(p,prof,c,l=M,n=16,e=0,sm=True):
    b.lathe(prof,l,c,n,p,sm,emit=e)
def ball(p,s,c,l=P,n=12,k=7,e=0,sq=1,sm=True):
    if far:n,k=7,4
    x,y,z=p
    a=np.linspace(-pi/2,pi/2,k+1)
    b.loft([((x,y+s[1]*np.sign(sin(t))*abs(sin(t))**sq,z),max(.0002,s[0]*cos(t)**sq),max(.0002,s[2]*cos(t)**sq)) for t in a],l,c,n,sm,False,emit=e,sq=sq)
def tube(pts,r,c,l=M,n=7,e=0,cap=True):
    if np.isscalar(r):r=[r]*len(pts)
    b.loft([(p,v,v) for p,v in zip(pts,r)],l,c,n,n>5,cap,emit=e)
def beam(p,q,w,c,l=M,d=0,h=None,col=False,e=0):
    v=V(q)-p
    with b.at((V(p)+q)/2,(-degrees(atan2(v[1],math.hypot(v[0],v[2]))),degrees(atan2(v[0],v[2])),0)):
        box(O,(w,h or w,np.linalg.norm(v)+.01),c,l,d,e,col=col)
def ring(p,r,w,c,l=M,n=32,m=6,e=0,vertical=False,span=(0,T)):
    pts=[polar(a,r) for a in np.linspace(*span,n+1)]
    with b.at(p,(90 if vertical else 0,0,0)):tube(pts,w,c,l,m,e,False)
def disk(p,r,h,c,l=M,n=24,e=0):
    with b.at(p,(90,0,0)):post((0,-h/2,0),r,h,c,l,n,e)
def strip(rows,c,l=P,e=0,rev=False,solid=False,both=False):
    a=V(rows)
    v=np.stack((a[:-1,:-1],a[1:,:-1],a[1:,1:],a[:-1,1:]),axis=-2).reshape(-1,4,3)
    v=v[:,[0,1,2,0,2,3]].reshape(-1,3,3)
    if rev:v=v[:,::-1]
    if both:v=np.concatenate([v,v[:,::-1]])
    with b.collide(solid and not far): b.tri(v,None,None,l,c,emit=e)
def hoop(p,r,w,h,c,l=M,n=40,e=0):
    strip([[V(p)+polar(a,R,y) for R,y in [(r-w,0),(r,0),(r,h),(r-w,h),(r-w,0)]] for a in np.linspace(0,T,n+1)],c,l,e)
def mark(p): b.mark('warm',p)
def rock(p,s,c,l='cliff',n=2): b.rock(p,s,l,c,n,flat=.9)
def gem(p,r,c=light,e=.9):
    lat(p,[(.001,-1.55*r),(r,0),(.001,r*1.55)],c,P,5,e,False)
def count(k):return sum(len(d['p']) for ds in k.values() for d in ds)
def book(x,y,z,w,h,d,c,lean=0):
    with b.at((x,y,z),(0,0,lean)):
        box((0,h/2,0),(w,h,d),c,'leather',min(w*.23,.12))
        for Y in (.14,.79):
            box((0,Y*h,d/2),(w*.88,.042*h,.07),gold,M)
def library():
    # fireside
    with b.at((12,0,-12),(0,-24,0)):
        block(0,0,0,14,14,5,'814354','brick',.35)
        block(0,13,0,10,13,4.5,'6e3948','brick',.3)
        block(0,.2,2.6,9,8,.5,ink,'basalt')
        block(0,9,0,16,1.15,7,wood,W,.25)
        if not far:
            for s in S:
                for i in range(5):block(5.35*s,i*1.83,3,2.4,1.78,1.4,'b87758',F,.13)
            for i in range(-4,5):
                with b.at((0,3.55,3.2),(0,0,i*17)):
                    box((0,4.65,0),(1.42,1.84,1.5),cream if i==0 else 'd59870',F,.1,t=1.25)
            block(0,0,4,13,.5,5,'92656a',F)
            for i in range(5):
                tube(([(-4,.96+i*.29,4+i%2),(4,.96+i*.29,5-i%2)]),.42,coal,BK)
            for i in range(18):
                x=R.uniform(-3.4,3.4);h=R.uniform(2,6)-abs(x)*.42;z=R.uniform(4,5.7)
                tube([(x,1,z),(x-.36,1+h*.46,z),(x+.4,1+h*.78,z),(x+.14,h+1,z)],[.56,.66,.29,.005],R.choice(['ff5522','ff9226','ffda54']),P,7,1)
            mark((0,3.8,6))
            disk((0,17,2.5),4,.6,coal)
            ring((0,17,2.89),3.5,.22,gold,vertical=True)
            for s in S: beam((0,17,3),(s*1.8,18.2+s,3),.22,cream)
    colors=['963346','3e8186','386076','dd793d','8e4963','b89555','724344']
    for x,z,a,h in [(-10,-21,0,26),(2,-22,0,29),(-20,-10,64,23),(-22,3,90,18),(-19,14,112,13),(21,2,-90,16),(19,14,-110,12)]:
        with b.at((x,0,z),(0,a,0)):
            block(0,0,0,12,h,3.4,'512637',W,.22)
            if far:continue
            for s in S:block(5.7*s,0,1.7,.7,h,1.4,wood,W)
            for j in range(int(h/3.3)):
                y=j*3.3
                box((0,y+.25,2.1),(12,.42,1.6),'ac5740',W,.08)
                u=-5.3
                while u<4.62:
                    w=R.uniform(.81,1.56)
                    book(u+w/2,y+.46,2.18,w-.05,R.uniform(1.72,2.77),R.uniform(1,1.53),R.choice(colors))
                    u+=w
            box((0,h,0),(13,.85,5),copper,W,.15)
            if x in (-20,19,-19,2):
                for s in S:beam((s*1.04,0,6),(s*1.04,h*.8,2.9),.22,cream,W,.04,col=True)
                for i in range(int(h)):
                    box((0,.8*i,6-3.1*i/h),(2.2,.17,.34),gold,W,.04)
    with b.at((-5,0,-9),(0,14,0)):
        block(0,1,0,13,3,11,'863140','leather',.65)
        box((0,11,-4.2),(14,18,4),'a52d44','fabric',1.9,col=True)
        ball((0,17,-4),(7,4,2.2),'ad3049','fabric',20,10)
        box((0,4.65,1),(10.8,2.3,10),'e15a58','fabric',1,col=True)
        for s in S:
            box((6*s,5,0),(3.5,7,11),'ab3048','fabric',1.38,col=True)
            tube([(6*s,8,-5),(6*s,8,5.7)],2,'d64449','fabric',16)
            if far:continue
            for z in S:post((5*s,0,z*4),.66,2,wood,W)
            disk((6*s,8,5.8),1.44,.3,'9f253d','fabric')
            ring((6*s,8,6),1.21,.09,gold,vertical=True)
            disk((6*s,8,6),.4,.25,copper)
            ball((s*6,15,-3),(1.65,5.3,2.7),'d44350','fabric',16,8)
        if not far:
            for j in range(5):
                for i in range(-2,3-(j%2)):
                    disk((i*2+j%2,7.4+j*2.42,-2.15),.28,.35,'ff9962',M,10)
    # open at the very last sentence
    with b.at((-6,0,4),(0,18,0)):
        with b.at((0,2.16,0),(24,0,0)):
            for s in S:
                with b.at(r=(0,0,s*12)):
                    box((s*4.2,0,0),(8.6,.6,9.5),'247478','leather',.14,col=True)
                    box((s*4.1,.78,0),(8,1,9),ivory,'plaster',.22,col=True)
                    if far:continue
                    for i in range(11 if s<0 else 5):
                        for j in range(3):
                            box((s*(1.9+j*2.23),1.302,-3.4+i*.63),(R.uniform(1.25,2.14),.024,.15),coal)
                    for j in range(4):box((s*4.1,.48+j*.21,4.51),(7.4,.037,.04),copper)
            if not far:box((.14,1.4,1),(.51,.07,8),red,'fabric')


def house(x,y,z,w,h,c,roof,angle=0):
    with b.at((x,y,z),(0,angle,0)):
        block(0,0,0,w,h,w,c,'plaster',.09)
        b.extr([(-w*.61,h-.14),(w*.61,h-.14),(0,h+w*.72)],w*1.27,'rooftile',roof)
        if far:return
        for s in S:
            beam((s*w*.61,h-.13,w*.64),(0,h+w*.72,w*.64),.14,cream,W)
        block(.32*w,h,0,.16*w,w*.76,w*.18,c,'brick',.04,False)
        for a in [0,90,-90]:
            with b.at(r=(0,a,0)):
                for i in range(max(1,int(h/1.6))):
                    for s in S:
                        box((w*.22*s,.88+i*1.52,w*.51),(.21*w,.82,.16),light if R.random()<.77 else ink,P,e=.8)
                        box((w*.22*s,.42+i*1.52,w*.53),(.28*w,.1,.24),coal)
def tide():
    with b.at((-3,11,-7),(0,-8,0)):
        profile=[(-16,1),(-16,8.4),(-15.6,9.5),(-14.5,10), (7,10),(9,9.7),(11,8.8),(13.6,6),(15,4.1),(16,3.75),(24,3.75)]
        for x,r in [(-16,9),(-14,10),(7,10),(16,3.9),(23,3.95),(24,3.96)]:
            with b.at((x,0,0),(0,0,90)):
                if not far:ring(O,r,.37 if x>=23 else .17,ice,P,48,6,.45)
                if x in (-14,7):hoop((0,-.29,0),r+.19,.32,.58,gold,M,12 if far else 48)
        for a in ([0,180] if far else [0,4,17,152,179,193,235,278,301,323,345,357]):
            tube([(x,r*cos(radians(a)),r*sin(radians(a))) for x,r in profile],.14 if a%10==0 else .063,ice,P,4,.55)
        tube([(22,0,0),(26.7,0,0)],[3.58,3.94],'cd8252',BK,12)
        for s in S:
            box((s*10,-10,0),(2,2,16),wood,W,.24,col=True)
            if not far:
                for d in S:beam((s*10,-10,d*5),(s*10,-5,d*9),1.42,copper,W,.15,col=True)
        block(-2,-8,0,23,4,12,'226086','marble',.9)
        block(-2,-4.5,-1,21,1,9,'ffc27c',F,.4)
        for j in range(3):
            for i in range(6):
                if i in (2,3) and j>0:continue
                house(-11+i*3.36,-3.5,2-j*3,2.86,R.uniform(2,4)+j*2,R.choice(['ea7246','faaf5b','fff2b0','41abb3']),R.choice([red,'18628b','d43e35']),R.uniform(-10,10))
        with b.at((-2,-3.5,-2),k=.78):
            post(O,2,13,ivory,'plaster',20,r2=1.1)
            for i in (0,2,4):
                post((0,i*2,0),2.09-i*.14,2,'da3940',P,16,r2=1.96-i*.14)
            post((0,12,0),2.2,.55,ink)
            post((0,12.55,0),1.37,2.7,light,P,12,1)
            post((0,15.25,0),2,1.8,red,M,14,r2=.06)
            if not far:
                mark((0,14,2))
                for a in angles(8):post(polar(a,1.38,12.46),.11,2.86,ink,M,5)
    # curling cross sections with trailing ribbons of foam
    for s in S:
        with b.at((s*23,0,0),(0,-s*17,0),(s,1,1)):
            for j,z in enumerate([-9,1,11]):
                path=[(-11,0),(-6,1),(-3,3),(0,7),(2,12),(1,15),(-2,16),(-4,15),(-5,13),(-4,12)]
                h=[1.14,.87,.49][j]
                pts=[(x*h,y*h,z-i*.38) for i,(x,y) in enumerate(path)]
                tube(pts,V([.35,1.7,2.8,3,2.63,2,1.44,1,.65,.04])*h,['164066','127198','19bcc2'][j],P,7 if far else 14)
                if far:continue
                for k in range(3):
                    tube([(x,y+k*.68*h-.46,z0+(2.2-.08*i)*h) for i,(x,y,z0) in enumerate(pts)],.14,ice if k==1 else '32dadd',P,6,.32)
                for i in range(21):
                    x,y,d=R.choice(pts[4:9]);r=R.uniform(.32,1.54)*h
                    ball((x+R.uniform(-2,2),y+1.1*h,d+R.uniform(-1.9,1.9)),(r,r,r),ivory if i%2 else ice,P,9,5,.23)
def lantern(p,r):
    with b.at(p,k=r):
        lat(O,[(.38,-1),(.91,-.61),(1,.25),(.59,.95)],light,P,8,.92)
        for s in S:post((0,s*.94-.13,0),.67,.26,copper,M,8)
        for a in angles(4):post(polar(a,.68,-.93),.065,1.9,coal,M,4)
def tree(up):
    trunk='65364a' if up else '583452'
    tube([(0,0,0),(-.73,3,0),(.55,6,0),(-.23,10,0),(1,13,.5)],[2,1.56,1.37,.94,.26],trunk,BK,9)
    if not far:b.colbox((0,5,0),(3,10,3))
    for j,a in enumerate(angles(9 if not far else 3)):
        h=R.uniform(6,10);r=R.uniform(4,7)
        p=polar(a,r,h+3)
        tube([(0,h-3,0),polar(a+.36,r*.52,h-1),polar(a,r*.84,h),p],[.93,.76,.42,.11],trunk,BK,6)
        cs=['a72f50','e5485e','fc7056','ffab66'] if up else ['193053','275378','178084','49ba96']
        if not far:
            tube([polar(a+.36,r*.5,h-1),polar(a+.74,r*.8,h+.7),polar(a+.61,r,h+2)],[.42,.26,.06],trunk,BK,5)
            rock(p,(3.7,2.5,3.4),cs[1],'grass')
            for k in range(4):
                rock(p+V([R.uniform(-2,2),R.uniform(-1.7,2),R.uniform(-2,2)]),(2.22,1.83,2.21),cs[R.randrange(4)],'grass',1)
            tube([(0,1,0),polar(a,2.8,-1),polar(a+.26,4,-3),polar(a,5.8,-4.1)],[1,.66,.35,.03],trunk,BK,7)
            if j%2==0:
                q=polar(a,r*.81,h-R.uniform(3.4,5.6))
                tube([polar(a,r*.81,h),q],.058,gold,M,4)
                lantern(q,.71)
        else:ball(p,(4,3.3,4),cs[2],'grass')
    ball((0,13,0),(6,3.7,6),'fb6868' if up else '30857c','grass')
def orchard():
    if not far:
        for a in angles(16):
            with b.at(polar(a,12.12,.73)+(0,0,-10),(0,degrees(a),0)):b.colbox(O,(5,1.49,1.11))
    for i in range(4):
        post((0,i*1.55,-10),13-i*2,1.58,['355563','327068','5a9063','9eba60'][i],'grass',20,r2=12-i*2,col=True)
    with b.at((0,6,-10),k=1.24):tree(True)
    for j,(x,z,k) in enumerate([(-16,-14,1.07),(16,-12,1.19),(-17,2,.88),(15,4,.73),(-16,14,.58),(16,15,.53)]):
        with b.at((x,k*15.3,z),(180,j*53,0),k):tree(False)
def gear(p,r,c,n=18,turn=0):
    with b.at(p,(0,0,turn),r):
        with b.at(r=(90,0,0)):hoop((0,-.1,0),.91,.19,.2,c,M,14 if far else 2*n)
        disk(O,.32,.33,c,M,8 if far else 16)
        for i in range(6):
            with b.at(r=(0,0,i*60)):box((0,.48,0),(.14,.6,.14),c,M,.023)
        if far:return
        disk((0,0,.19),.21,.09,ink)
        disk((0,0,.25),.14,.12,gold,M,12)
        ring((0,0,.108),.79,.024,gold,M,2*n,5,vertical=True)
        for a in angles(n):
            with b.at(r=(0,0,degrees(a))):
                box((0,.94,0),(2.87/n,.19,.185),c,M,.022,t=.76)
def clockwork():
    with b.at((-1,19,-16)):
        for r,w,c in [(13,1,wood),(12,.33,gold),(10,.19,gold)]:
            if far and r!=13:continue
            ring(O,r,w,c,M,18 if far else 72,5 if far else 10,vertical=True)
        if not far:
            for i in range(60):
                with b.at(r=(0,0,i*6)):
                    box((0,11,0),(.52 if i%5==0 else .13,1.88 if i%5==0 else .53,.36),cream,M,.05,.64)
            for a,h in [(0,10),(-120,7.7)]:
                with b.at((0,0,1),(0,0,a)):
                    box((0,h*.38,0),(.57,1.18*h,.38),red,M,.12,t=.4)
                    with b.at((0,h*.86,0),(0,0,45)):box(O,(1.37,1.37,.44),gold,M,.09)
            disk((0,0,1),1.2,1.1,gold)
    for x,y,z,r,c in [(-17,8,-10,10,copper),(16,6,-8,9.5,jade),(-9,4,-6,5,jade),(20,3,3,6,copper),(19,17,-13,5,copper),(-19,18,-15,6,jade),(-20,3,6,5,gold)]:
        with b.at((x,y,z),(0,-x*2,0)):
            gear(O,r,c,18 if r>6 else 13,x)
            if not far:b.colbox((0,0,0),(r*1.8,r*1.84,r*.24))
    with b.at((0,0,-1)):
        post(O,8.48,1.4,'86294b','fabric',64,col=True)
        post((0,1.4,0),8.72,.18,ivory,'fabric',64)
        if not far:
            ring((0,1.37,0),8.66,.095,gold,M,64)
            for i,a in enumerate(angles(40)):
                with b.at(polar(a,7.86,1.58),(0,degrees(a),0)):
                    post(O,.55,.07,jade,P,12)
                    lat((0,.07,0),[(.17,0),(.31,.34),(.32,.48),(.26,.47),(.23,.39)],ivory,P,12)
                    post((0,.45,0),.244,.03,wood,P,10)
                    ring((.32,.36,0),.14,.042,gold,M,8,4,vertical=True)
                    box((0,-.7,1.74),(.96,.18,.89),wood,W,.08,col=True)
                    box((0,-.23,2.13),(.9,1.17,.17),red,'fabric',.07)
                    for s in S:box((s*.32,-1.21,1.76),(.16,.85,.53),coal,W)
        with b.at((0,1.58,0),k=.79):
            ball((0,3.3,0),(4.7,3.56,4.7),jade,'tile',32,16)
            tube([(-3,2,0),(-5.3,2.73,0),(-6,5.3,0),(-7.45,6.56,0)],[1.66,1.26,.66,.92],jade,P,14)
            ring((4.4,3.86,0),2.69,.54,jade,M,14 if far else 32,6 if far else 10,vertical=True)
            lat((0,6,0),[(3,0),(3.4,.45),(2.3,1.12),(.5,1.4)],gold,M,10 if far else 28)
            ball((0,7.8,0),(.82,.85,.82),red)
            if not far:
                for h,r in [(1.16,3.8),(1.56,4.1),(5.2,4),(5.51,3.75)]:ring((0,h,0),r,.09,gold,M,48)
                for a in angles(14):gem(polar(a,4.69,3.43),.61,cream,.13)


snowcap='def7ff'
def pine(x,z,h):
    with b.at((x,0,z),k=h):
        post(O,.065,.52,wood,BK,7,col=True)
        for i in range(2 if far else 4):
            r=.275-i*.044
            post((0,.13+i*.18,0),r,.39,'20405a','grass',9,r2=.01)
            post((0,.205+i*.18,0),r*.93,.36,snowcap,'snow',9,r2=.005)
def snow():
    for i in range(13):
        a=(i-6)*.242+pi
        if not far or i%2==0:pine(26*sin(a),26*cos(a),R.uniform(11,23))
    for s in S:
        for i in range(2 if far else 4):pine((17+i)*s,16-i*4,R.uniform(5,12))
    with b.at((-6,0,5),(0,-6,0)):
        for s in S:box((s*1.87,.12,-5),(.28,.24,40),iron,M,.05)
        if not far:
            for i in range(35):box((0,.04,15-i*1.16),(5.5,.16,.54),wood,W,.05)
        block(0,1.5,-11,5,1,27,'a12538',M,.16)
        tube([(0,4.36,-10),(0,4.36,2)],2.44,'254359',M,14 if far else 32)
        disk((0,4.36,2.13),2.18,.52,ink,M,20)
        post((0,6,0),.76,4,ink,M,12,r2=1.13)
        post((0,9.4,0),1.34,.56,copper)
        for z,h in [(-11,6),(-20,5.35)]:
            block(0,2.4,z,5.62,h,6.8,red if z==-11 else jade,W,.18)
            box((0,h+2.52,z),(6.5,.61,7.62),snowcap,'snow',.29)
            if not far:
                for s in S:
                    for j in range(3):box((s*2.82,h+1,z+j*2),( .08,1.85,1.63),light,P,.02,.86)
                    box((s*1.41,h+1.02,z+3.44),(1.99,1.69,.12),light,P,.04,.82)
        if not far:
            b.colbox((0,4,-5),(5,5.5,15))
            ring((0,4.36,2.42),2.05,.14,gold,vertical=True)
            disk((0,4.36,2.53),1.12,.38,iron)
            for z in (-1,-5,-7.8):ring((0,4.36,z),2.45,.117,copper,vertical=True)
            for s in S:
                disk((s*1.86,2.49,2.96),.56,.86,coal)
                disk((s*1.86,2.49,3.42),.39,.09,cream,P,14,1)
                mark((s*1.86,2.49,3.75))
                for j in range(5):
                    beam((s*(.18+j*.57),.28,4.66-j*.26),(s*(.18+j*.57),1.9,3),.28,red,M,.04)
                with b.at((2.34*s,0,0),(0,90*s,0)):
                    for j in range(8):
                        with b.at((s*(j*3.11),1.7,0)):
                            disk(O,1.53,.48,coal,M,18)
                            ring((0,0,.28),1.27,.13,red,M,16,5,vertical=True)
                            for a in range(4):
                                with b.at((0,0,.26),(0,0,a*45)):box(O,(.15,2.45,.12),copper,M)
                            disk((0,0,.32),.38,.24,gold,M,8)
                    box((s*5,1.35,.62),(11,.24,.18),cream,M,.06)
            disk((0,6.93,2.05),.86,1,copper)
            disk((0,6.93,2.58),.68,.1,ivory,P,18,1)
            mark((0,7,3))
            for i in range(26):
                t=i/25;r=R.uniform(.58,1.54)+t*2
                ball((-t*t*8+sin(i*3),10+11*t,-t*7+cos(i*2)*1.54),(r,r,r),'9bb6d3' if i%2 else snowcap,'snow',11,6)
    with b.at((11,0,-7),(0,-22,0)):
        house(0,0,0,9,9,'973c35',snowcap)
        box((0,7.73,0),(10.5,2.22,10),light,P,.12,.88,col=True)
        block(0,5.5,0,11,.5,11,coal,W)
        if not far:
            for a in range(4):
                with b.at(r=(0,90*a,0)):
                    for i in range(-3,4):box((i*1.69,7.33,5.05),(.2,3.46,.64),wood,W,.04)
            mark((0,7.73,5.7))
            post((-5.85,0,6),.24,13,iron,col=True)
            box((-4.37,12,6),(4.4,.85,.32),red,M,.11)
            disk((-5.85,12,6.34),.66,.49,ink)
            disk((-5.85,12,6.62),.42,.11,'ff3a29',P,12,1.2)
def forge():
    with b.at((0,0,-6)):
        block(0,4,0,34,2.1,13,'a45936',W,.32)
        for s in S:
            for d in S:block(14*s,0,d*4.4,3,4.5,3,wood,W)
            box((s*12,9.5,0),(3.3,9,6),iron,M,.43,col=True)
            box((s*11,13,0),(4,5,6.7),copper,M,.35,col=True)
            tube([(s*11,9,0),(s*19,9,0)],.89,coal,M,10)
        if not far:
            for i in range(-5,6):box((i*2.98,6.12,0),(2.95,.2,12.96),'c17945',W,.08)
            post((19,6,0),.24,6,cream,M,8)
            with b.at((-14,9,0),(0,0,90)):
                for i in range(9):ring((0,i*.51,0),.98,.13,iron,M,12,5)
        # a globe dipped in honey, silver still shows through
        with b.at((0,16.5,0),(0,0,-18)):
            for j,c in enumerate(['58638a','ffbe57']):
                aa=np.linspace(-pi/2+j*pi/2,(j+1)*pi/2-pi/2,6 if far else 15)
                b.loft([((0,10*sin(a),0),max(.001,10*cos(a)),max(.001,10*cos(a))) for a in aa],H,c,14 if far else 48,True,False,emit=.62*j)
            if not far:
                b.colbox(O,(14,14,14))
                for j in range(38):
                    with b.at(r=(0,R.random()*360,0)):
                        a=R.uniform(-58,66);r=R.uniform(.36,1.46)
                        with b.at(r=(a,0,0)):
                            ring((0,0,9.97),r,.16,'ef8e38' if a<0 else '879ac6',H,16,5,.3 if a<0 else 0,True)
                            disk((0,0,10),r,.16,'e88c2b' if a<0 else '414567',H,14,.37 if a<0 else 0)
                for a in angles(30):
                    h=R.uniform(.8,6)
                    tube([polar(a,10*cos(t),-10*sin(t)) for t in np.linspace(-.05,h*.1,6)],[.65,.51,.3,.28,.36,.035],gold,P,8,.7)
                for j in range(2):
                    pts=[]
                    for i in range(13):
                        x=(i-6)*1.18;y=-3.42+j*6.25+R.uniform(-1,1)
                        pts.append((x,y,sqrt(100-x*x-y*y)+.12))
                    tube(pts,.145,cream if not j else coal,M,6,.84 if not j else 0)
                    for x,y,z in pts[1::2]:beam((x-.33,y-.53,z),(x+.33,y+.54,z),.19,ivory,M,.04,e=.35)
    for s in S:
        with b.at((19*s,0,2),(0,-s*14,-s*21)):
            post(O,.67,16,wood,W,14,col=True)
            if s==1:
                box((0,16,0),(8,4,4),iron,M,.45,col=True)
                for d in S:box((3.68*d,16,0),(.7,4.36,4.36),copper,M,.15)
            else:
                post((0,15,0),1.42,4,copper,M,16,r2=2)
                lat((0,19,0),[(2,0),(2.26,2.5),(1.64,4),(.03,6)],gold,'fur',16,.53)
def lily(p,r,c,petals=0):
    with b.at(p,k=r):
        post((0,-.22,0),1,.22,c,'grass',16,r2=.98)
        if far:return
        for a in angles(8):
            beam(O,polar(a,.94,.008),.009,'9ccb68')
        for i in range(petals):
            with b.at(r=(0,i*137,0)):
                with b.at((0,0,.08),(-26-i*3,0,0)):
                    ball((0,0,.31),(.186,.093,.4),'ffaac2' if i<7 else ivory,P,8,4,.15)
        if petals:ball((0,.35,0),(.24,.29,.24),gold,P,10,5,.66)
def garden():
    with b.at((0,-2,-4)):
        for a in angles(20 if not far else 12)+pi/(20 if not far else 12):
            with b.at(r=(0,degrees(a),0)):
                pts=[(0,y,r) for y,r in [(0,24),(9,24),(14,23),(19,19),(23,12),(25,5),(27,0)]]
                if cos(a)>.98:
                    pts[0]=(math.copysign(4.4,sin(a)),0,23.45)
                    pts[1]=(math.copysign(3.4,sin(a)),9,23.45)
                tube(pts,.34,'206260',M,5)
                if not far:b.colbox((pts[0][0],5,pts[0][2]),(.81,12,.81))
                if far:continue
                if cos(a)<.45:
                    with b.at((3.7,5,23.41),(0,9,0)):b.colbox(O,(7.63,12,.39))
                    for j in (0,1,2,3,4):
                        y,r=pts[j][1:];Y,D=pts[j+1][1:]
                        if R.random()<.3:continue
                        strip([[polar(t,d,h) for t in (0,T/20)] for d,h in ((r,y),(D,Y))],R.choice(['224861','246970','3f8593','477387']),M,.18,both=True)
                for s in S:
                    tube([(0,8,24),(s*.78,12,23.48),(s*2.5,14,23),(s*3.5,14.6,22.37)],.14,copper,M,6)
        for y,r in [(9,24),(14,23),(23,12),(25,5)]:
            ring((0,y,0),r,.26,copper,M,24 if far else 60,5)
    lily((0,1,-6),10,'37816c')
    with b.at((0,3,-5),(7,-22,-7)):
        ball(O,(3.2,2.6,4),'3b7783',F,20,12)
        for i in range(9):
            r=1.84-i*.13
            ball((sin(i*.58)*3,i*.73,-3.5-i*1.58),(r,r,1.49),'93b39b' if i%2 else '487890',F)
        ball((0,.32,4.16),(3.7,2.54,2.39),'7cb6a2',H,20,10)
        if not far:b.colbox((0,0,2),(6,4,8))
        for s in S:
            ball((s*2,1,5.8),(1.44,1.39,1.1),'295469',M,16,9)
            if not far:
                tube([(s*(2+t),.92+t*t*.4,6.98-t*t*.38) for t in np.linspace(-1,1,10)],.094,gold,M,6,.9)
                tube([(s,2,4),(s*1.7,4,4.3),(s*3,5,4.6)],[.22,.14,.06],iron)
                gem((s*3,5,4.6),.32)
            for i in range(2):
                with b.at((s*2,1,-i*2),(0,s*i*24,s*(22+23*i))):
                    length=13-i*2
                    ball((s*length*.5,0,0),(length*.55,.55,2.89),'90d6cc' if i else '62bebf',H,20,10,.17)
                    if far:continue
                    tube([(s*length*t,.51,0) for t in np.linspace(0,1,8)],.15,gold)
                    for j in range(1,8):
                        for d in S:beam((s*j*length*.11,.52,0),(s*(j+.9)*length*.11,.18,d*2.73*sin(pi*j/9)**.6),.1,cream)
def choir():
    for i in range(17):
        a=(i-8)*.164+pi
        with b.at(polar(a,23),(0,degrees(a)+180,0)):
            h=10+12*abs(cos(a))**4+3*sin(i*1.7)
            for j in range(3):
                Ht=h+R.uniform(0,5)
                x=(j-1)*1.24
                post((x,0,-1),.61,Ht,copper if i%2 else gold,M,10)
                if far:continue
                post((x,Ht-.23,-1),.72,.36,gold)
                post((x,Ht+.13,-1),.51,.04,coal)
                box((x,Ht-2.3,-.39),(.68,1.68,.13),ink)
                box((x,Ht-3.01,-.31),(.77,.17,.2),cream)
    for i in range(9):
        a=(i-4)*.368+pi
        with b.at(polar(a,16),(0,degrees(a)+180,0)):
            h=9+3*cos(i*2)
            box((0,h*.5,0),(4.36,h,4.2),'68618c' if i%2 else '444467',F,.94,t=1.18,col=True)
            if far:continue
            for s in S:
                tube([(s*.43,h*.78,2.53),(s*.91,h*.73,2.56),(s*1.63,h*.79,2.53)],.11,cream,P,6,.74)
                box((s*2,h*.45,1.9),(.37,h*.63,.52),copper,M,.14)
            ball((0,h*.48,2.32),(.74,h*.15,.4),ink)
            ball((0,h*.46,2.48),(.46,h*.107,.4),light,P,10,6,.94)
            gem((0,h*.91,2.56),.52,gold,.4)
            post((0,h,0),2.27,.51,copper,M,8)
    with b.at((0,0,-4)):
        lat(O,[(5,0),(4,1),(3,1.47),(5,3),(5.3,3.44)],'796192',H,12 if far else 36)
        post((0,3.45,0),5,.1,gold,P,32,.86)
        lat(O,[(.1,5),(2.6,5.6),(4,7.66),(4.26,10),(3.7,12),(1.82,15.2),(.61,18),(.01,21)],'ffce66',P,10 if far else 40,1.25)
        if not far:
            b.colbox((0,1.8,0),(8,3.6,8))
            mark((0,6,4))
            for i in range(3):
                with b.at((0,11,0),(i*24,0,30*i)):
                    ring(O,6.7+i*.83,.13,gold,M,64,6,.63,True)


styles=[
('713c46',W,'412a42'),('198ba2',P,'154473'),('719651','grass','443652'),('76444b',W,'35334a'),
('c5e1f4','snow','455276'),('514050',W,'39283b'),('216779',P,'253d59'),('56517b',H,'393253')]
routes=[
[(0,23),(1,19),(5,16),(6.8,12),(5,8.4),(4.8,4.4)],
[(0,23),(-1,19),(-5,15),(-5,11),(.5,7),(3,4.8)],
[(0,23),(-1,19),(-4,15),(-3.2,11),(1.3,8),(2.4,5.3)],
[(0,23),(-3,20),(-6,17),(-9,14),(-11.4,10),(-12,6.5)],
[(0,23),(1,19),(4,16),(5.6,12),(4.6,7.6),(2.2,4.4)],
[(0,23),(-1,19),(-5,16),(-5,12),(0,8.5),(3,5)],
[(0,23),(1,20),(4.5,17),(5.5,14),(4,11.5),(.5,9),(-2,6.4)],
[(0,23),(-2,19),(-5,16),(-5,12),(-1,8),(1.5,4.5)]]
palette=[
('971f42','ff9965','693244'),('a16b4a','61fffa','225773'),('dbad6c','ffbd46','5a3349'),('266069','ffcb62','6a3547'),
('7786a2','fff3b1','224464'),('753f40','ff912e','51405f'),('32896f','a2edb2','17484f'),('8874a7','ffdc91','443969')]
def ground():
    # Same level everywhere. The deep rim is separate from the safety rail.
    n=16 if far else 64
    with b.collide(not far):lat(O,[(31,-.76),(31,0)],floor,layer,n)
    if far:
        lat(O,[(4,-14),(24,-7),(30,-2),(31,-.5)],base,'cliff',16,sm=False)
        return
    path,lit,trim=palette[index]
    lat(O,[(1,-15),(9,-12),(20,-9),(29,-5),(30.5,-.6)],base,'cliff',32,sm=False)
    for j,a in enumerate(angles(40)):
        with b.at(r=(0,degrees(a),0)):
            y=R.uniform(-12,-6)
            col=R.choice([base,trim,iron])
            b.loft([((0,y,24),.54,.69),((0,y*.48,26),2.74,3.38),((0,-2.4,27.6),2.81,3.6),((0,-.8,28),2.48,2.81)],'cliff',col,7,False,sq=.65)
            if j%2==0:
                tube([(0,-1.4,25),(0,-7,21),(0,-12,9),(0,-14,2)],[1.34,1.55,1,.42],trim,M,6)
                gem((0,y,24),.63,lit,.64)
            # the balustrade
            u,v=polar(0,30.35),polar(T/40,30.35)
            box((0,.67,30.35),(.42,1.38,.44),trim,M,.07,t=.73)
            box((0,1.36,30.35),(.56,.2,.56),gold,M,.04)
            for h in (.29,1.18):beam(u+(0,h,0),v+(0,h,0),.21,trim if h<1 else copper,M,.04)
            with b.at((2.376,1.55,30.165),(0,4.5,0)):b.colbox(O,(4.94,3.5,.27))
    for y,r,w,c in [(-.6,30.91,.25,copper),(-1.09,30.72,.12,lit),(-1.44,30.55,.32,trim),(-11.8,9,.24,gold)]:
        ring((0,y,0),r,w,c,M,64,5,.56 if c==lit else 0)
    lat(O,[(.05,-19),(2,-15.2),(4.8,-14),(4.7,-13.5)],lit,M,14,.43,False)
    # threshold echoes the triangular crown outside
    with b.at((0,0,29),(0,180,0)):
        for s in S:
            block(1.66*s,0,0,.57,4.8,.64,trim,M,.073)
            for y in (.3,4.12,4.67):box((1.66*s,y,0),(.83,.26,.91),gold,M,.06)
            box((1.66*s,2.37,.354),(.118,3.22,.09),lit,P,e=.79)
            beam((2.25*s,4.77,0),(0,5.94,0),.27,gold,M,.04)
            for i in range(3):gem((1.66*s,1.5+.78*i,.41),.2,gold,.24)
        block(0,4.31,0,4.26,.47,.8,trim,M)
        b.extr([(-2,4.7),(2,4.7),(0,5.91)],.47,H,base)
        gem((0,5.18,.35),.4,lit)
def curve(route,n=6):
    pts=[(x,0,z) for x,z in route]
    p=V([pts[0]]+pts+[pts[-1]],float)
    a,q,r,d=[arr[:,None,:] for arr in (p[:-3],p[1:-2],p[2:-1],p[3:])]
    u=np.arange(n)[None,:,None]/n
    line=q+.5*((r-a)*u+(2*a-5*q+4*r-d)*u**2+(-a+3*q-3*r+d)*u**3)
    return np.vstack((line.reshape(-1,3),p[-1]))
def wayside(p,lit,trim):
    with b.at(p,k=[.61,.56,.46,.63,.68,.48,.51,.6][index]):
        lat(O,[(.46,0),(.46,.21),(.29,.41),(.14,1.2),(.36,1.43)],trim,M,8)
        post((0,1.42,0),.47,.12,gold,M,8)
        if index in (1,4):
            box((0,2,0),(.72,.94,.72),cream if index==4 else light,P,.09,.88)
            for a in angles(4):
                post(polar(a+pi/4,.51,1.49),.048,1,trim,M,4)
        elif index in (2,6):
            lat((0,1.53,0),[(.16,0),(.57,.33),(.44,.71),(.08,1.12)],cream if index==6 else light,P,8,.86)
            for a in angles(5):tube([(0,1.49,0),polar(a,.44,1.73),polar(a,.71,2.11)],[.11,.23,.01],jade,P,4)
        elif index==5:
            tube([(0,1.49,0),(.12,1.88,0),(-.12,2.36,0),(.11,2.53,0)],[.42,.46,.21,.001],light,P,9,1.04)
        elif index==7:
            gem((0,2,0),.52,ivory)
        else:lantern((0,1.99,0),.48)
        if index not in (2,5,6,7):post((0,2.44,0),.52,.44,trim if index!=4 else snowcap,M,8,r2=.06)
        if index not in (2,5,6,7):gem((0,2.91,0),.102,lit)
        b.colbox((0,1,0),(.61,2.36,.61))
        mark((0,2.03,0))
def walk():
    c,lit,trim=palette[index]
    line=curve(routes[index])
    normal=np.cross(norm(np.gradient(line,axis=0)),(0,1,0))
    end=line[-1]
    if name=='garden':
        # Roots support the pad edges above a thin sheet of water
        dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
        pads=np.stack([np.interp(np.linspace(0,dist[-1],10),dist,v) for v in line.T],axis=1)
        for i,q in enumerate(pads):
            with b.collide():post(q,1.85,.098+.013*i,'366855',P,16)
            lily(q+(0,.103+.013*i,0),1.94,R.choice(['548e55','72a85c','598048']))
    else:
        for i,(p,q) in enumerate(zip(line,line[1:])):
            left,right=normal[i:i+2]*1.91
            poly=[(x,z) for x,y,z in (p-left,p+left,q+right,q-right)]
            b.prism(poly,.002,.067,'fabric' if index in (0,3) else W if index in (1,5) else F,c)
        for s in S:
            for w,t,h,col in [(1.82,.1,.074,trim),(1.68,.045,.08,gold),(1.51,.028,.078,lit)]:
                strip([ [p+(0,h,0)+v*s*r for r in (w-t,w+t)] for p,v in zip(line,normal)],col,M,.33 if col==lit else 0,s>0)
        for i in range(2,len(line)-3,3):
            for s in S:
                with b.at(line[i]+s*normal[i]*1.25+(0,.076,0),(0,45,0)):
                    box(O,(.21,.017,.21),gold,M)
    for i in (3,12,21):
        for s in S:wayside(line[i]+normal[i]*s*2.72,lit,trim)
    with b.at(end):
        post(O,2,.15,trim,H,24)
        ring((0,.155,0),1.85,.065,lit,P,36,5,.7)
        lat(O,[(.94,.15),(.94,.28),(.64,.4),(.41,.91),(.46,1.05),(.85,1.18),(.9,1.29)],trim,H,10,sm=False)
        for y,r in [(.34,.8),(.95,.52),(1.28,.95)]:post((0,y,0),r,.09,gold,M,12)
        post((0,1.37,0),.78,.06,lit,P,20,.63)
        for a in angles(6):gem(polar(a,.52,.78),.139,lit)
        b.colbox((0,.71,0),(1.49,1.42,1.49))
        b.mark('gift',(0,2.43,0))

def scatter(x,z,r,line):
    return math.hypot(x,z)<29-r and min(np.linalg.norm(line-(x,0,z),axis=1))>r+2.82 and (z<21 or abs(x)>4+r)
def glints(n,r,line):
    for j in range(n):
        x=R.uniform(-27,27);z=R.uniform(-18,26)
        if scatter(x,z,r,line):
            with b.at((x,.024,z),(0,R.uniform(-20,20),0)):
                for k in range(3):
                    box((k*.28,0,k*.29),(R.uniform(.33,r*1.8),.012,.066),ice,P,e=.47)
def library_props(line):
    # lectern, inkwell, an abandoned goose quill
    with b.at((-6,0,4),(0,18,0)):
        for s in S:
            beam((s*2,0,-1),(s*6,3.35,-2),.8,wood,W,.1,col=True)
        block(0,0,-2,8,2.48,3,wood,W,.16)
    with b.at((-5,0,13),(0,23,0)):
        lat(O,[(1.7,0),(2.01,.32),(1.99,2),(1,2.57),(.93,3.28)],'2a284a','glassdark',12)
        b.colbox((0,1.4,0),(3.4,2.8,3.4))
        for y,r in [(2.65,1),(3.28,1.1),(.38,2)]:ring((0,y,0),r,.11,gold,n=16)
        with b.at((0,2.6,0),(0,0,26)):
            tube([O,(0,8.7,0)],[.14,.04],copper)
            for i in range(12):
                for s in S:
                    w=(1.38 if s>0 else .82)*sin((i+1)/14*pi)**.63
                    beam((0,1+i*.5,0),(s*w,2.2+i*.5,0),.14,cream if i%3==1 else ivory,'feather',.04,.46)
    for x,z in [(-12,14),(-9,20),(13,10),(10,17),(15,16),(-11,-2),(6,-5)]:
        h=0
        for j in range(R.randrange(2,6)):
            with b.at((x,h,z),(0,R.uniform(-28,28),0)):
                c=R.choice([jade,red,'4d3355',wood])
                box((0,.31,0),(4,.6,2.74),cream,'plaster',.08)
                for y in (.06,.65):box((0,y,0),(4.17,.13,2.87),c,'leather',.05)
                box((0,.34,1.38),(4.14,.67,.26),c,'leather',.11)
                for s in S:box((s*1.64,.34,1.53),(.16,.59,.07),gold)
                h+=.725
        b.colbox((x,h/2,z),(4,h,2.8))
    for j in range(90):
        x,z=R.uniform(-16,16),R.uniform(6,24)
        if scatter(x,z,1,line):
            with b.at((x,.021+j*.0005,z),(0,j*132,0)):
                box(O,(.78,.012,1.17),ivory,'plaster')
                with b.detail():
                    for i in range(2):box((0,.009,-.4+i*.155),(.52,.004,.036),wood)
    for j in range(68):gem((R.uniform(4,12),R.uniform(1,11),R.uniform(-7,0)),R.uniform(.024,.118),light)
def tide_props(line):
    glints(230,1.32,line)
    # a string of toy fishing smacks caught in the swell
    for j,(x,z,yaw) in enumerate([(-11,14,59),(10,10,-47),(13,19,-66),(-10,21,63),(-23,6,32),(11,-17,74)]):
        with b.at((x,0,z),(0,yaw,0),.78 if j%2 else 1.14):
            b.loft([((0,y,0),w,d) for y,w,d in [(0,.6,1.6),(.68,1.24,2.71),(1.1,1.28,3.1)]],W,red if j%2 else wood,12)
            b.colbox((0,.5,0),(2.18,1.2,4.92))
            post((0,1.1,0),.1,4.5,wood,W,8)
            for s in S:
                strip([[((u-.5)*.4,1.45+v*(3.87 if s==1 else 3.1),s*(.14+u*(1.94-v*1.93))) for u in (0,1)] for v in [0,.4,.8,1]],ivory if s==1 else 'ff824f','fabric',both=True)
                beam((0,1.35,0),(0,1.35,s*2.4),.1,copper)
            for r in (3.12,3.54):
                with b.at(k=(.59,1,1)):ring((0,.04,0),r,.064,ice,P,24,4,.34)
    for i in range(6):
        x=-11+i*3.52
        with b.at((-3,11,-7),(0,-8,0)), b.at((x,-6,6.06)):
            ring(O,.64,.14,ivory,n=16,vertical=True)
    for i in range(60):
        s=R.choice(S)
        ball((s*R.uniform(16,25),R.uniform(3,15),R.uniform(-8,11)),(.16,.29,.16),ice,P,6,4,.48)
    for i in range(13):
        with b.at((R.uniform(-14,14),R.uniform(17,24),R.uniform(-9,3)),(0,R.uniform(-60,60),R.uniform(-25,25))):
            for s in S:tube([O,(s*.57,.4,0),(s*1.24,.25,0)],[.068,.17,.012],ivory,'feather',5)
    for s in S:b.colbox((s*22,3,0),(6,6,24))
    b.colbox((-4,3,-7),(25,6,13))
def bloom_patch(line):
    for i in range(96):
        x,z=R.uniform(-22,22),R.uniform(-9,26)
        if not scatter(x,z,.74,line):continue
        with b.at((x,0,z),(0,161*i,0),R.uniform(.46,1.2)):
            for a in angles(5):
                tube([polar(a,.1),polar(a,.39,.46),polar(a,.72,.61)],[.09,.18,.004],R.choice(['97bf42','349568','acc949']),'grass',4)
            if i%2:
                post(O,.047,1.12,jade,P,4)
                ball((0,1.13,0),(.3,.32,.3),R.choice([ivory,'ff6274',gold]),P,7,4,.32)
def orchard_props(line):
    for i in range(125):
        x,z=R.uniform(-19,19),R.uniform(-15,21)
        if scatter(x,z,.5,line):
            rock((x,.02,z),(.88,.41,.66),R.choice(['95b753','d49357','49766b']),'grass',1)
    bloom_patch(line)
    for x,z,k in [(-16,-14,1.07),(16,-12,1.19),(-17,2,.88),(15,4,.73),(-16,14,.58),(16,15,.53)]:
        b.colbox((x,2.35*k,z),(11*k,5*k,11*k))
        
    for i in range(151):
        p=(R.uniform(-12,12),R.uniform(1,21),R.uniform(-15,13))
        with b.at(p,(i*214,0,i*135)):
            b.extr([(-.08,0),(0,.31),(.11,.14),(0,-.26)],.042,'fabric',R.choice(['ff6163','ff965a',gold]),emit=.45)
    for i in range(3):
        for a in angles(19):
            rock(polar(a,12.43-2*i,i*1.55+1.25)+(0,0,-10),(1.74,.64,1.64),R.choice(['559960','88a854','b1c852']),'mossrock',1)
def clockwork_props(line):
    # Bakelite supports and spindles behind the dial
    for x,y,z in [(-17,8,-10),(16,6,-8),(-9,4,-6),(20,3,3),(19,17,-13),(-19,18,-15),(-20,3,6),(-1,19,-16)]:
        with b.at((x,0,z),(0,-x*2,0)):
            block(0,0,-3.65,1.9,y+1,2,iron,M,.24)
            disk((0,y,-2),.94,4,copper,M,12)
            for h in (1,y-.6):post((0,h,-3.65),1.4,.5,gold,M,8)
    for x,z,r in [(9,15,5.2),(-16,16,3.53),(4,21,2.25),(15,9,2.69),(-15,-3,4)]:
        with b.at((x,.025,z),(90,0,0),r):
            disk(O,.86,.03,ink,M,22)
            for j in range(14):
                with b.at(r=(0,0,j*360/14)):box((0,.89,0),(.2,.22,.04),copper,M)
            for j in range(3):
                with b.at(r=(0,0,j*60)):box(O,(.15,1.57,.063),gold,M)
            disk(O,.23,.1,copper,M,10)
    for i in range(12):
        with b.at(polar(i*pi/6,5.72,1.6)+(0,0,-1)):
            post(O,.74,.13,gold,M,10)
            for j in range(3):post((0,.15+.19*j,0),.56,.2,ivory if j==1 else red,'fabric',10)
            ball((0,.85,0),(.2,.24,.2),red,P,7,4)
    for i in range(12):
        with b.at((-1,19,-16),(0,0,i*30)):gem((0,9.21,.23),.42,gold,.6)

def snow_props(line):
    # benches with a single forgotten case
    for x,z,a in [(11,14,-72),(-13,16,63),(2,-6,90),(12,7,-64)]:
        with b.at((x,0,z),(0,a,0)):
            for s in S:
                box((s*1.61,.37,0),(.23,.75,1.5),iron,M,.05)
                box((s*1.61,.88,-.54),(.22,1.72,.21),iron,M,.05)
            for j in range(4):box((0,.69,j*.34-.4),(4.5,.18,.32),wood,W,.03)
            for j in range(3):box((0,1.06+j*.3,-.48),(4.5,.24,.18),red,W,.05)
            box((0,1.82,-.49),(4.6,.22,.47),snowcap,'snow',.09)
            box((-.82,.81,.14),(2.83,.14,1.01),snowcap,'snow',.06)
            b.colbox((0,.75,0),(4.56,1.58,1.42))
            if z==14:
                box((1.12,1.26,0),(1.4,.96,.56),wood,'leather',.12)
                for s in S:box((1.12+.41*s,1.26,0),(.13,.98,.59),cream,M,.03)
                ring((1.12,1.75,0),.18,.05,coal,n=12,vertical=True)
    for i in range(92):
        a=R.uniform(0,T);r=R.uniform(14,29);x=r*sin(a);z=r*cos(a)
        if not scatter(x,z,2.91,line) or abs(x+6+(z-5)*.105)<3.31:continue
        k=R.uniform(.7,2.3)
        ball((x,0,z),(1.6*k,.67*k,k),R.choice(['ddeef9','b0c7e8',snowcap]),'snow',10,6)
        if k>1.28:b.colbox((x,.22*k,z),(2.04*k,.54*k,1.31*k))
    for j in range(37):
        x=-8.43+R.uniform(-3,3);z=R.uniform(9,18)
        ball((x,.12,z),(1,.39,.67),snowcap,'snow',8,4)
    with b.at((-6,0,5),(0,-6,0)):
        for a in angles(12):disk(polar(a,0,0)+(1.76*sin(a),4.36+1.76*cos(a),2.51),.107,.17,gold,M,6)
        for i in range(3):
            with b.at((0,4.36,2.75),(0,0,i*60)):box(O,(.21,1.69,.19),copper,M,.05)
        disk((0,4.36,2.92),.38,.17,gold)
        for i in range(8):
            z=-.88-i*1.23
            ball((0,6.66,z),(1.46,.41,.96),snowcap,'snow')
        for j in range(2):
            for i in range(11):
                post((-2.73+i*.53,8.22-j*.65,-7.49-j*9),.014,R.uniform(.23,.9),ice,'snow',5,r2=.092)
    with b.at((11,0,-7),(0,-22,0)):
        for s in S:beam((s*5.48,8.86,5.79),(0,15.6,5.79),.45,wood,W,.08)
        disk((0,11.82,5.83),1.63,.34,coal)
        disk((0,11.82,6.03),1.37,.18,cream,P,20,.74)
        for s in S:beam((0,11.82,6.18),(s*.91,12.28+s*.49,6.18),.12,ink,M)
        block(0,0,4.59,2.03,4.12,.32,wood,W,.12)
        block(0,1.68,4.77,1.41,1.97,.1,cream,P,.02,False)
        for i in range(10):
            beam((-4.8,5.34-i*.52,5.45+i*.54),(-1.91,5.34-i*.52,5.45+i*.54),.5,wood,W,.05,col=True)
        for s in S:beam((-3.35+s*1.42,5.49,5.42),(-3.35+s*1.42,.14,10.61),.22,cream,W)
    for i in range(176):gem((R.uniform(-18,18),R.uniform(.3,17),R.uniform(-16,22)),R.uniform(.026,.086),ivory,.6)
def forge_props(line):
    for x,z,r in [(-12,9,3),(12,14,2.25),(-14,17,1.86),(7,18,1.38),(-20,-9,3.41),(19,-12,2.6)]:
        with b.at((x,0,z),k=r):
            lat(O,[(.86,0),(.99,.09),(.93,1.38),(1,1.45)],iron,M,20)
            b.colbox((0,.74,0),(1.56,1.55,1.56))
            for y in [.15,1.29,1.45]:ring((0,y,0),.97,.058,copper,M,24)
            c=R.choice([light,'ff732b','76ddff'])
            post((0,1.46,0),.94,.035,c,P,24,.89)
            for a in angles(8):
                h=R.uniform(.22,1.23)
                tube([polar(a,1,1.48),polar(a,1.01,1.31),polar(a,.99,1.43-h)],[.18,.09,.035],c,P,7,.89)
            for i in range(8):ball((R.uniform(-.58,.58),R.uniform(1.56,2.5),R.uniform(-.5,.5)),(.064,.082,.064),c,P,6,4,.97)
            mark((0,1.81,0))
    # gilt drawer fronts and keyholes
    for i in range(5):
        x=(i-2)*5.2
        box((x,5,.64),(5.12,1.64,.38),wood,W,.16)
        box((x,5,.84),(4.53,1.18,.17),'893b37',W,.08)
        ring((x,4.91,1.16),.39,.09,gold,M,16,6,vertical=True)
        disk((x,5.26,1.06),.18,.41,gold,M,8)
        for s in S:disk((x+2*s,5,.94),.139,.16,gold,M,8)
    for s in S:
        with b.at((12*s,9,-6)):
            disk((0,0,3),1.54,.7,coal,M,18)
            disk((0,0,3.42),.74,.65,gold,M,6)
            for a in angles(8):disk((1.14*sin(a),1.14*cos(a),3.42),.14,.23,copper,M,6)
            for i in range(4):box((0,2.58+i*.93,3.41),(3.52,.24,.24),gold,M,.06)
        beam((s*14,3,-2),(s*10.54,0,-2),1.16,wood,W,.14,col=True)
        with b.at((19*s,0,2),(0,-s*14,-s*21)):
            for i in range(7):post((0,2+i*.87,0),.77,.61,red,'leather',12)
            for y in [1,8,13.81]:post((0,y,0),.81,.4,gold,M,14)
    for i in range(68):
        x,z=R.uniform(-20,20),R.uniform(-14,26)
        if not scatter(x,z,1.24,line):continue
        with b.at((x,0,z),k=R.uniform(.35,1.11)):
            if i%2:
                post(O,.62,.42,copper,M,6)
                post((0,.42,0),.31,.06,coal,M,8)
            else:
                rock((0,.01,0),(.8,.08,.71),gold,P,2)
    for j in range(4):
        with b.at(((j-1.5)*5,0,-17)):
            post(O,2.37,3.74,iron,M,12,col=True)
            ball((0,5,0),(2.26,2.26,2.26),['898abb','f7764c','ffcc63','61a89d'][j],H,20,10,.3)
            for a in angles(6):gem(polar(a,2.27,1.34),.47,light)
    for j in range(108):gem((R.uniform(-15,15),R.uniform(.21,19),R.uniform(-4,7)),R.uniform(.023,.13),light)
def garden_props(line):
    glints(117,1.31,line)
    for i in range(18):
        a=i*2.39;r=R.uniform(12,22)
        p=polar(a,r,.13+i*.006)+(0,0,-2)
        if scatter(p[0],p[2],1.43,line):lily(p,R.uniform(1.4,2.51),'42836c',11)
    for i in range(36):
        a=i*2.4
        x,y,z=polar(a,21)+(0,0,-4)
        if not scatter(x,z,1.4,line):continue
        with b.at((x,0,z)):
            rock(O,(2.46,1.36,1.86),'497469','mossrock')
            for j in range(6):
                a=R.random()*T;h=R.uniform(1.62,5)
                tube([O,polar(a,1,h*.74),polar(a,1.94,h)],[.14,.35,.01],R.choice(['4da582','64af70','2d815b']),'grass',5)
            post(O,.1,3.88,jade,P,5)
            post((0,3.88,0),.22,.86,gold,P,6,.48)
    ring((0,16,-4),20,.14,copper,M,48,5)
    for a in angles(16):
        p=polar(a,20,16)+(0,0,-4)
        h=R.uniform(2,9.24)
        tube([p,p-(0,h,0)],.062,copper,M,5)
        lantern(p-(0,h,0),.68)
    # stone legs tucked beneath the wings
    for s in S:
        for i in range(3):
            tube([(0,2,-3-i*2),(s*(4+i),3,-2-i*2),(s*(5+i),1.1,-i*2)],[.41,.38,.22],'407275',F)
    b.colbox((0,.42,-6),(15,.96,15))
def choir_props(line):
    # five raked rows interrupted by the centre aisle
    for j in range(5):
        r=12+j*3.24
        for s in S:
            for i in range(11):
                a=s*(.61+(i+.5)*.087)
                h=.68+j*.85
                with b.at(polar(a,r),(0,degrees(a),0)):
                    w=r*.086
                    box((0,h*.5,0),(w,h,3.23),'474065' if j%2 else '5f5280',H,.11,col=True)
                    box((0,h,0),(w*1.04,.26,3.24),'bc8f83',F,.075)
                    box((0,h+.27,1),(w*.84,.32,.75),red if i%3 else 'b65162','fabric',.106)
                    box((0,h-.21,-1.638),(w*.86,.054,.078),gold,M,e=.73)
            with b.at(polar(s*.61,r),(0,degrees(s*.61),0)):
                post(O,.41,h+.55,copper,M,8,col=True)
                gem((0,h+1.2,0),.5,light)
    for a in angles(24):
        with b.at((0,0,-4),(0,degrees(a),0)):
            beam((0,.1,4.91),(0,2.9,4.86),.24,copper,M,.04)
            gem((0,3,5.1),.28,light)
            gem((0,11+cos(a*4)*2,5.6),.19,gold,.92)
    for i in range(92):
        a=i*2.43
        gem(polar(a,R.uniform(5,14),R.uniform(.42,17))+(0,0,-4),R.uniform(.042,.19),cream)
    for i in range(17):
        a=(i-8)*.164+pi
        with b.at(polar(a,23),(0,degrees(a)+180,0)):
            b.colbox((0,5,-1),(3.96,10,1.65))
            for y in (2,5,8):
                box((0,y,-1),(3.76,.43,1.68),iron,M,.08)
                gem((0,y,-.01),.22,gold,.6)


def check():
    from mathutils.bvhtree import BVHTree
    p=np.concatenate(b.col).reshape(-1,3)
    collision=BVHTree.FromPolygons(p.tolist(),np.arange(len(p)).reshape(-1,3).tolist(),all_triangles=True)
    line=curve(routes[index],40)
    side=np.cross(norm(np.gradient(line,axis=0)),(0,1,0))
    tests=[(x,0,z) for x in np.linspace(-3,3,25) for z in np.linspace(23,28.5,24)]
    for i,p in enumerate(line):
        if np.linalg.norm(line[-1]-p)>1.47:
            tests.extend(p+side[i]*u for u in np.linspace(-1.12,1.12,13))
    for a in angles(720):
        assert collision.ray_cast(polar(a,29.75,1.67),polar(a,1),1.05)[0] is not None
    bad=[]
    for x,y,z in tests:
        hit=collision.ray_cast((x,.30,z),(0,1,0),2.05)[0]
        floorhit=collision.ray_cast((x,.30,z),(0,-1,0),.35)[0]
        if hit is not None or floorhit is None:bad.append((round(float(x),2),round(float(z),2)))
    verts=np.concatenate([d['p'] for d in b.k['s']]).reshape(-1,3)
    print('Audit',name,'col',len(np.concatenate(b.col)), 'bounds',np.round(np.ptp(verts,0),2),'warm',sum(key.startswith('warm') for key in b.anchor),'blocked',len(bad),bad[::1+len(bad)//5],flush=True)
    if '--draft' not in args:
        assert not bad and 6<=sum(k.startswith('warm') for k in b.anchor)<=14
        assert 45000<=count(b.k)+count(b.detv)<=140000 and count(b.farv)<8000


# A slow revolution about the empty, in model-local coordinates.
pivots=[(-6,9,6),(-2,24,-6),(0,13,-10),(-1,19,-13.6),(11,16.1,-7),(0,16.5,-6),(4,4.4,6),(0,11,-4)]
def mobile():
    if name=='clockwork':
        gear(O,1.84,copper,12)
    elif name=='snow':
        beam((-2,0,0),(2,0,0),.15,gold)
        b.extr([(-1.5,-.71),(-1.5,.71),(-2.63,0)],.18,M,red)
        for s in S:beam((1.35,0,0),(2.26,.59*s,0),.23,gold)
        post((0,-.61,0),.13,1.16,coal)
        gem((0,.61,0),.29,gold,.3)
    else:
        for i,a in enumerate(angles(3 if index in (0,1,6) else 7)):
            r=[2.7,5,10,0,0,12.4,2.42,6.1][index]
            with b.at(polar(a,r,.86*sin(3*a+1)+i*.18),(12,degrees(a),20)):
                if index in (0,1,6):
                    tube([(-.49,0,0),(.49,0,0)],[.13,.04],cream if index==1 else copper,P,6)
                    for s in S:
                        if index==1:
                            tube([O,(0,.45,s*.73),(0,.27,s*1.64)],[.11,.17,.01],ivory,'feather',5)
                        else:
                            with b.at((0,.36,s*.43),(-s*40,0,0)):
                                ball(O,(.44,.083,.69),gold if index==0 else 'ff8ca5',P,9,5,.79)
                if index==2:
                    lantern(O,.45) if not far else gem(O,.45)
                if index==5:
                    ball(O,(.71,.71,.71),cream if i%2 else gold,H,12,8,.57)
                    if not far:ring(O,1,.07,gold,M,18,5,.63)
                if index==7:
                    for s in S:gem((0,.71*s,0),.43,cream)
                    gem(O,.61,gold)
def save_mobile():
    global b,far
    b=B(40+index)
    far=False
    mobile()
    far=True
    with b.far():mobile()
    print('motion',name,count(b.k),count(b.farv),flush=True)
    b.save('hp_'+name+'_spin',0 if '--draft' in args else .7,12,ground=False)


def keel():
    # Each of the eight suspended rosettes has its own silhouette from below.
    if index==0:
        for a in angles(16):
            with b.at(r=(0,degrees(a),0)):
                box((0,-8.51,21.6),(2.2,1.4,4.52),wood,W,t=.78)
                box((0,-9.23,21.6),(1.14,.13,3.57),gold,M,e=.27)
    if index==1:
        for a in angles(26):
            x=polar(a,25,-5)
            tube([x,x+polar(a,-2,-4),x+polar(a,-4,-6),x+polar(a,-6,-7.5),x+polar(a,-7,-10-sin(a*7)*3)],[1.61,1.31,.87,.52,.1],'2ab2c2',P,7,.21)
            gem(x+polar(a,-7,-11-sin(a*7)*3),.6,ice)
    if index==2:
        for a in angles(14):
            tube([polar(a,25,-4),polar(a+.1,24,-10),polar(a+.3,19,-13),polar(a+.38,14,-14),polar(a+.64,10,-16)],[1.62,1.21,.65,.33,.02],wood,BK,6)
    if index==3:
        with b.at((0,-13,0),(90,0,0)):gear(O,12,copper,18)
    if index==4:
        for i in range(64):
            a=i*T/64
            h=3+3*sin(i*87)
            tube([polar(a,25,-4),polar(a,24,-8),polar(a,22,-10-h)],[1.13,.76,.035],'8ad3ff','snow',6,.27)
    if index==5:
        for i,a in enumerate(angles(24)):
            with b.at(r=(0,degrees(a),0)):
                tube([(0,-3,29),(0,-7,28),(0,-11,21),(0,-12,14),(0,-15,4)],[.74,.72,.7,.7,.74],copper,M,8)
                for h,r in [(-7,28),(-11,21)]:
                    ball((0,h,r),(.98,.98,.98),iron,M,8,4)
                    gem((0,h-.66,r+.69),.47,light)
    if index==6:
        for i,a in enumerate(angles(15)):
            tube([polar(a,27,-4),polar(a,25,-9),polar(a+.3,19,-12),polar(a+.58,19,-14-sin(a*3)*2)],[.55,.47,.23,.045],jade,M,6)
            gem(polar(a+.58,19,-14-sin(a*3)*2),.91,'ffc2ab')
    if index==7:
        for i,a in enumerate(angles(36)):
            h=-12-2.6*cos(a*6)
            lat(polar(a,21,h),[(.48,-.36),(.93,0),(.7,1),(.54,8)],gold,M,8)
            gem(polar(a,21,h-1),.66,ivory)

def distance_details():
    c,lit,trim=palette[index]
    line=curve(routes[index],2)
    v=np.cross(norm(np.gradient(line,axis=0)),(0,1,0))
    strip([[p+(0,.12,0)+a*s*1.88 for s in S] for p,a in zip(line,v)],c,layer,.13,True)
    strip([[polar(a,31,y) for y in [-.68,-.43]] for a in np.linspace(0,T,17)],lit,M,.43)
    for i in (1,4,7):
        for s in S:box(line[i]+v[i]*s*2.72+(0,1.08,0),(.64,1,.64),light,P,e=.83)
    for s in S:box((1.66*s,2.36,29),(.58,4.72,.61),trim,M)
    box((0,4.59,29),(4.31,.75,.8),gold,M,e=.26)
    if name=='library':
        with b.at((12,0,-12),(0,-24,0)):
            for j in range(-2,3):post((j*1.21,.3,4),1.27,6-abs(j),light,P,6,.94,.09)
            disk((0,17,2.4),3.8,.6,gold,M,12)
        for x,z,a,h in [(-10,-21,0,26),(2,-22,0,29),(-20,-10,64,23),(-22,3,90,18),(-19,14,112,13),(21,2,-90,16),(19,14,-110,12)]:
            with b.at((x,0,z),(0,a,0)):
                for i in range(int(h/3.3)):
                    box((0,.32+i*3.3,2.12),(12,.51,1.61),copper,W)
                    for j in range(4):box((j*2.7-4,1.83+i*3.3,1.94),(2.61,2.44,1.26),R.choice([red,jade,wood,cream]),W)
    elif name=='tide':
        with b.at((-3,11,-7),(0,-8,0)):
            for x,r in [(-16,9),(-14,10),(7,10),(23,3.89)]:
                with b.at((x,0,0),(0,0,90)):ring(O,r,.23,ice,P,16,4,.5)
            for j in range(6):box((-11+j*3.36,-2.11,3.48),(1.18,1,.16),light,P,e=.8)
        for s in S:
            for j in range(3):
                ball((s*(17+j),15-j*.61,-4+j),(1.6,1.48,1.6),ice,P,e=.45)
    elif name=='orchard':
        for x,z,k in [(-16,-14,1.07),(16,-12,1.19),(-17,2,.88),(15,4,.73),(-16,14,.58),(16,15,.53),(0,-10,1.13)]:
            for a in angles(3):box(polar(a,4*k,k*11)+(x,0,z),(1,1.36,1),light,P,e=.89)
    elif name=='clockwork':
        with b.at((-1,19,-16)):
            for j in range(12):
                with b.at(r=(0,0,j*30)):box((0,11,0),(.7,2.1,.61),gold,M,e=.72)
            for a in (0,-120):
                with b.at(r=(0,0,a)):box((0,4,1),(.6,9,.44),red,M,e=.22)
        for a in angles(20):box(polar(a,9.64,1)+(0,0,-1),(1,2,1),red,W)
    elif name=='snow':
        with b.at((-6,0,5),(0,-6,0)):
            disk((0,6.91,2.4),.76,.2,cream,P,8,.94)
            for i in range(6):
                ball((-i*i*.29,10+2.1*i,-1.27*i),(1+i*.35,1+i*.4,1+i*.41),snowcap,'snow')
            for s in S:
                for j in range(6):box((s*2.84,6.88,-9-j*2.56),(.1,1.7,1.85),light,P,e=.86)
    elif name=='forge':
        for x,z,r in [(-12,9,3),(12,14,2.25),(-14,17,1.86),(7,18,1.38),(-20,-9,3.41),(19,-12,2.6)]:
            post((x,0,z),r,1.47*r,iron)
            post((x,1.47*r,z),r,.13,light,P,8,1)
        with b.at((0,16.5,-6),(0,0,-18)):
            for a in angles(21):
                tube([polar(a,10.1),polar(a,9.55,-R.uniform(2.3,4.3))],[.61,.18],gold,P,6,.74)
    elif name=='garden':
        for a in angles(12):box(polar(a,20,11)+(0,0,-4),(1,1.6,1),light,P,e=.83)
        for i in range(10):
            post(polar(i*2.39,17),2.5,.43,jade,'grass',8)
    elif name=='choir':
        for s in S:
            for i in range(9):
                with b.at(r=(0,s*(37+i*6),0)):
                    box((0,1,18),(2.56,2,13),'75649a',H)
                    box((0,3,24),(2.77,2,6),red,'fabric')
        for i in range(9):
            a=(i-4)*.368+pi
            box(polar(a,13.74,4.2),(1.2,2.4,1.2),light,P,e=.89)

def assemble():
    ground()
    globals()[name]()
    if not far:
        walk()
        keel()
        globals()[name+'_props'](curve(routes[index]))
        b.mark('spin',pivots[index])
        if index==4:post((11,15.26,-7),.17,.9,copper,M,8)
    else:distance_details()
def make():
    global far,R,b
    b=B(index+72)
    for far in (False,True):
        R=random.Random(258+index)
        if far:
            with b.far():assemble()
        else:assemble()
    print(name,count(b.k),count(b.detv),count(b.farv),len(b.anchor),flush=True)
    check()
    if '--test' in args:return
    b.save('hp_'+name,0 if '--draft' in args else 5,14,ground=False)
    save_mobile()
def review():
    import bpy,mathutils
    from mathutils import Vector
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=5 if '--draft' in args else 12
    scene.cycles.max_bounces=2
    scene.cycles.use_denoising=True
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    size=next((int(x.split('=')[1]) for x in args if x.startswith('--size=')),640)
    scene.render.resolution_x=size
    scene.render.resolution_y=int(size*.61)
    for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
    nm='hp_'+name
    bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models',nm+'.glb'))
    old=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models',nm+'_spin.glb'))
    x,y,z=pivots[index]
    for obj in set(bpy.data.objects)-old:obj.location=Vector((x,-z,y))
    gift=Vector(O)
    for o in list(bpy.data.objects):
        if o.name=='at_gift':gift=o.location.copy()
        if o.type!='MESH':continue
        if o.name.split('.')[0] not in ('mesh','det'):o.hide_render=True;continue
        m=bpy.data.materials.new('paint');m.use_nodes=True;nt=m.node_tree
        shader=nt.nodes['Principled BSDF']
        rgb=nt.nodes.new('ShaderNodeVertexColor');rgb.layer_name=o.data.color_attributes[0].name
        ao=nt.nodes.new('ShaderNodeMixRGB');ao.blend_type='MULTIPLY';ao.inputs[0].default_value=.85
        link=nt.links.new
        link(rgb.outputs[0],ao.inputs[1]);link(rgb.outputs[1],ao.inputs[2]);link(ao.outputs[0],shader.inputs['Base Color'])
        uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map=o.data.uv_layers[1].name
        sep=nt.nodes.new('ShaderNodeSeparateXYZ');link(uv.outputs[0],sep.inputs[0])
        power=nt.nodes.new('ShaderNodeMath');power.operation='MULTIPLY_ADD'
        link(sep.outputs[1],power.inputs[0]);power.inputs[1].default_value=-2.5;power.inputs[2].default_value=2.5
        link(power.outputs[0],shader.inputs['Emission Strength']);link(rgb.outputs[0],shader.inputs['Emission Color'])
        for slot in o.material_slots:slot.material=m
    world=bpy.data.worlds.new('stars');scene.world=world;world.use_nodes=True
    nt=world.node_tree;bg=nt.nodes['Background'];bg.inputs[0].default_value=(.23,.33,.6,1)
    mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.26,.36,.61,1);mix.inputs[2].default_value=(.009,.006,.037,1)
    nt.links.new(nt.nodes.new('ShaderNodeLightPath').outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],bg.inputs[0])
    for a,strength,color in [((.83,0,-.65),3.7,(1,.83,.64)),((1.07,0,2.46),2.7,(.42,.67,1))]:
        data=bpy.data.lights.new('sun','SUN');data.energy=strength;data.color=color;data.angle=.08
        ob=bpy.data.objects.new('sun',data);scene.collection.objects.link(ob);ob.rotation_euler=a
    cam=bpy.data.cameras.new('camera');co=bpy.data.objects.new('camera',cam);scene.collection.objects.link(co);scene.camera=co
    for view in next((x.split('=')[1] for x in args if x.startswith('--view=')),'landing').split(','):
        p,q,lens={'landing':((0,-26,1.65),(0,5,9),17),'outside':((62,-85,28),(0,0,4),32),'gift':(gift+Vector((0,3.22,-.64)),(0,-25,3),17),'under':((-47,66,-28),(0,0,-4),29),'top':((0,-.1,88),O,27)}[view]
        co.location=p;co.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler();cam.lens=lens
        scene.render.filepath=os.path.join(HOME,'..','pictures',nm+'_'+view+'.png')
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for index,name in enumerate(names):
        if any(x in names for x in args) and name not in args:continue
        floor,layer,base=styles[index]
        if '--only' not in args:make()
        if '--review' in args:review()









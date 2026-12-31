"""The saffron road. Background Blender, optional -- wagon inn ..."""
import os, sys
from math import sin,cos,pi,atan2,degrees,hypot
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import B, np, norm, rot

W,F,M,G,S,P='planks','fabric','brushed','gold','flagstone','paint'
oak,cedar,umber='ffc585','c4764b','783e33'
iron,ink,gold,brass='374053','282438','ffbd46','db813a'
cream,red,wine,sea,blue,sky='fff0bf','eb4530','982642','159d98','19526a','52d7bf'
fire='ff9d32'
both=(-1,1)
O=(0,0,0)
def mirror(b):
    for i in both:
        with b.at(k=(i,1,1)):yield i

class Road(B):
    lod=False
    def block(b,c,d,t=oak,l=W,v=0,k=1,e=0):
        b.box(c,d,l,t,0 if b.lod else v,taper=k,emit=e)
    def beam(b,a,c,w,t=cedar,l=W,d=None,v=0):
        mid=np.add(a,c)/2
        x,y,z=np.subtract(c,a)
        with b.at(mid,(0,degrees(atan2(-z,x)),degrees(atan2(y,hypot(x,z))))):
            b.block(O,(np.linalg.norm([x,y,z])+.004,w,d or w),t,l,v)
    def rod(b,a,c,r,t=iron,l=M,n=6,end=None,cap=True,e=0):
        b.cyl(a,c,r,end,l,t,n,False,cap=cap,emit=e)
    def pipe(b,q,r,t,l=M,n=5,cap=True):
        b.loft([(p,r,r) for p in q],l,t,n,False,cap)
    def pot(b,p,q,t,l=M,n=8,cap=True,e=0,phase=0):
        # radius, height pairs. Can return down the inside.
        V=[(p[0]+r*cos(a),p[1]+h,p[2]+r*sin(a)) for r,h in q for a in np.arange(n)*2*pi/n+phase]
        fs=[(i+j,i+j+n,i+k+n,i+k) for i in range(0,len(V)-n,n) for j in range(n) for k in [(j+1)%n]]
        if cap: fs+=[tuple(range(n)),tuple(range(len(V)-1,len(V)-n-1,-1))]
        b.poly(V,fs,l,t,orient=False,emit=e)
    def disc(b,p,r,d,t,l=M,n=8,e=0):
        with b.at(p,(90,0,0)):b.pot(O,[(r,-d/2),(r,d/2)],t,l,n,e=e)
    def ball(b,p,r,t,l=P,n=8,m=4,smooth=True,e=0,sq=1):
        x,y,z=r
        b.loft([((p[0],p[1]+y*sin(a),p[2]),max(.006,x*cos(a)),max(.006,z*cos(a))) for a in np.linspace(-pi/2,pi/2,m+1)],l,t,n,smooth,False,emit=e,sq=sq)
    def cut(b,pts,z,d,t,l=W,e=0):
        with b.at((0,0,z)):b.extr(pts,d,l,t,emit=e)
    def sheet(b,q,t,l=F,e=0,two=True):
        f=tuple(range(len(q)))
        b.poly(q,[f],l,t,orient=False,emit=e)
        if two:b.poly(np.array(q)-norm(np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0])))*.002,[f[::-1]],l,t,orient=False,emit=e)
    def lozenge(b,x,y,z,w,h,t=gold,l=P):
        b.sheet([(x-w,y,z),(x,y-h,z),(x+w,y,z),(x,y+h,z)],t,l,two=False)
    def light(b,p,r,mark=True,t=fire):
        with b.at(p,k=r):
            b.pot(O,[(.69,-1.22),(1,-.7),(1,.71),(.69,1.22)] if not b.lod else [(.87,-1.2),(.87,1.2)],t,P,6,e=.9)
            if b.lod:return
            b.pot(O,[(1.24,.96),(1.24,1.13),(.36,1.72)],iron,M,6)
            b.pot(O,[(.38,-1.63),(1,-1.18),(1,-1)],brass,M,6)
            b.pot(O,[(1.27,.85),(1.27,1.03)],gold,G,6,False)
            if mark:b.mark('warm',(0,0,1.18))
    def hit(b,p,d):
        if not b.lod:b.colbox(p,d)

def finish(fn,limit,ao,scale=1.,offset=O):
    # The same placement correction applies to lights, hulls and both levels of detail.
    b=Road(163)
    with b.at(offset,k=scale):
        fn(b)
        b.lod=True
        with b.far():fn(b)
    counts=[]
    for group in (b.k,b.detv,b.farv):
        parts=group.get('s',[])
        counts.append(sum(len(d['p']) for d in parts))
        for d in parts:
            assert np.isfinite(d['p']).all() and np.isfinite(d['n']).all()
    pts=np.concatenate([d['p'] for o in (b.k,b.detv) for d in o.get('s',[])]).reshape(-1,3)
    print(fn.__name__,counts,'remaining',limit-sum(counts),'bounds',pts.min(0).round(3),pts.max(0).round(3),flush=True)
    assert sum(counts)<=limit*3 and counts[-1] and b.col, (fn.__name__,counts)
    assert len([a for a in b.anchor if a.startswith('warm')])<=4
    b.save('wy_'+fn.__name__,ao,22)

def balloon(b):
    # Twelve inflated gores with a narrower waist at the binding tapes.
    far=b.lod
    m=1 if far else 4
    profile=[(5.05,1.26),(5.42,1.36),(6,1.75),(7.5,2.91),(8,3.26),(9.6,4.19),(10.1,4.39),(11.58,4.77),(12.15,4.82),(13.65,4.67),(15.25,4.04),(16.45,3.02),(17.18,2.04),(17.65,.94),(17.74,.21)]
    if far:profile=[profile[i] for i in (0,3,6,8,10,12,14)]
    def point(i,u,j,dr=0,dy=0):
        a=pi/2+(i+u-.5)*pi/6
        y,r=profile[j]
        r*=1 if far else 1+.046*sin(u*pi)
        return (cos(a)*(r+dr),y+dy,sin(a)*(r+dr))
    for i in range(12):
        base=[red,'ff9321',cream,sea][i%4]
        for j in range(len(profile)-1):
            for k in range(m):
                u,v=k/m,(k+1)/m
                t=base if far else {0:gold,1:blue,2:blue,3:gold,5:cream,12:gold,13:blue}.get(j,base)
                a,c,d,f=point(i,u,j),point(i,u,j+1),point(i,v,j+1),point(i,v,j)
                if not far and j in (4,11):
                    # pointed border is part of the skin
                    if j==11:a,c,d,f=d,f,a,c
                    if k%2:a,c,d,f=f,d,c,a
                    for poly,color in (([a,d,f],gold if i%4!=1 else wine),([a,c,d],t)):
                        b.sheet(poly[::-1] if k%2 else poly,color,two=False)
                else:b.sheet([a,c,d,f],t,F,two=False)
        if far:continue
        for j in range(13):
            b.sheet([point(i,u,h,.037) for u,h in [(-.016,j),(-.016,j+1),(.016,j+1),(.016,j)]],brass,F,two=False)
        # hanging festoons
        b.pipe([point(i,k/4,7,.085,-.68*sin(k*pi/4)) for k in range(5)],.047,cream,F,3,False)
        b.pot(point(i,0,7,.08),[(.045,-.84),(.19,-.47),(.06,0)],gold,G,5)
        if i in (0,3,5,8,10):
            # offset contrasting repairs with thick blanket stitches
            def patch(u,v,h=.04):
                return (1-v)*np.array(point(i,u,8,h))+v*np.array(point(i,u,9,h))
            for k in range(2):
                a=.25+k*.25
                b.sheet([patch(a,.15),patch(a,.9),patch(a+.25,.9),patch(a+.25,.15)],wine if i%2 else blue)
            with b.detail():
                for u in (.25,.75):
                    for v in (.25,.52,.8):b.sheet([patch(x,y,.086) for x,y in [(u-.06,v),(u-.06,v+.05),(u+.06,v+.09),(u+.06,v+.04)]],cream,two=False)
    b.pot(O,[(.84,17.63),(.46,17.95),(.12,18)],brass,M,8)
    b.pot(O,[(1.32,4.98),(1.38,5.24)],iron,M,12)
    for i in range(6):
        with b.at(r=(0,i*60,0)):
            b.rod((0,2.31,1.17),(0,5.1,1.26),.057,umber,F,4)
            if far:continue
            b.rod((0,2.24,1.14),(-.59,5.11,1.14),.033,oak,F,4,cap=False)
            b.pot((0,1.18,1.23),[(.16,0),(.25,.13),(.21,.55),(.075,.82),(.15,.98)],cream,'leather',7)
            b.rod((0,2,1.21),(0,2.42,1.19),.055,umber,F,4)
    b.hit((0,1.4,0),(2,2,2))
    b.pot(O,[(.94,.45),(1.23,2.43),(1.11,2.43),(1.06,2.01)],'d99347','thatch',12)
    b.pot(O,[(1.28,2.19),(1.3,2.46)],wine,'leather',12)
    for s in both:
        b.rod((s*1.14,2.34,0),(s*4.5,.22,.44),.066,oak,F,5)
        b.rod((s*4.5,-.05,.44),(s*4.66,.68,.44),.15,cedar,W,5)
    if far:
        b.pot(O,[(.41,3.94),(.21,5)],fire,P,5,e=.95)
        for s in both:b.beam((.97*s,2.39,0),(.34*s,4.07,0),.12,brass,M)
        return
    for y in (.54,.78,1.82,2.12,2.45):
        r=.94+(y-.45)*.145+.042
        b.pot(O,[(r,y-.048),(r,y+.048)],gold if y>2 else umber,W,12,False)
    for i in range(12):
        with b.at(r=(0,i*30,0)):b.beam((0,.5,.96),(0,2.27,1.21),.082,cedar)
    for s in both:
        with b.at((s*1.24,5.09,0),(0,15,0),(s,1,1)):
            for h,t in [(0,red),(-.24,gold)]:
                q=[(0,0,0),(.72,-.26,.12),(1.35,-.9,0),(2.09,-.99,-.21),(2.66,-1.46,.14)]
                for a,c in zip(q,q[1:]):
                    b.sheet([np.add(p,(0,h+v,0)) for p,v in ((a,0),(a,-.21),(c,-.21),(c,0))],t)
    b.pot(O,[(.45,3.52),(.65,4.03),(.65,4.18)],iron,M,8)
    b.pot(O,[(.46,4.16),(.32,4.76),(.12,5.06)],fire,P,8,e=1)
    b.mark('warm',(0,4.46,.5))
    for s in both:b.beam((.97*s,2.39,0),(.44*s,3.87,0),.107,brass,M)
    for i in range(6):
        with b.at((-.67+.24*i,2.06,-.46+.12*(i%3)),(9*i-30,0,25-i*9)):
            h=1.16+.21*(i%3)
            b.pot(O,[(.14,0),(.14,h),(.086,h),(.086,h-.13)],cream if i%2 else 'ffca7f',F,7)
            b.pot(O,[(.15,h-.46),(.15,h-.34)],red,F,7,False)
    with b.at((.38,2.51,1.32),(0,18,-8)):
        b.sheet([(-.42,-.51,0),(.42,-.51,0),(.42,0,0),(-.42,0,0)],cream)
        b.sheet([(-.42,0,0),(.42,0,0),(.42,.27,-.86),(-.42,.27,-.86)],cream)
        b.lozenge(-.178,-.224,.006,.168,.209,sea)
        b.lozenge(-.178,-.224,.009,.074,.086,cream)
        with b.detail():
            for i in range(5):
                b.lozenge(.108+.119*sin(i*1.59),-.078-.083*i,.012,.023,.022,red)
            for x in (-.385,.385):b.block((x,-.245,.003),(.018,.467,.008),brass,F)
    for s in both:
        with b.at((s*4.5,.22,.44),(0,0,-s*12)):
            for y in (-.044,.062):b.pot(O,[(.167,y),(.167,y+.077)],cream,F,6,False)

def tower(b):
    far=b.lod
    # storm footing, lookout and fire deck
    b.pot(O,[(2.32,-.13),(2.24,.51),(1.63,2.54),(1.62,2.91)],'97949a','castle',8,phase=pi/8)
    b.hit((0,1.4,0),(3.42,3,3.42))
    b.block((0,2.9,0),(3.65,.32,3.65),umber,W,.06)
    b.block((0,8.73,0),(4.79,.36,4.79),cedar,W,.06)
    b.hit((0,8.73,0),(4.79,.36,4.79))
    b.block((0,10.02,0),(3.04,2.24,3.04),red,W,.04)
    b.hit((0,10,0),(3,2.3,3))
    b.block((0,10.43,0),(3.1,.86,3.1),fire,P,e=.68)
    b.block((0,11.62,0),(4.84,1.17,4.84),blue,'slate',.05,.65)
    b.block((0,12.28,0),(3.55,.24,3.55),cedar,W,.03)
    b.hit((0,12.28,0),(3.55,.24,3.55))
    for a in range(0,360,90):
        with b.at(r=(0,a,0)):
            b.beam((1.48,2.9,1.48),(1.14,8.67,1.14),.39,cedar,v=.055)
            if not far:
                with b.at((1.31,5.8,1.31),( -3.4,0,3.4)):b.hit(O,(.4,5.8,.4))
            for y,x,r in [(3.15,1.45,1.35),(5.92,1.29,1.18)]:
                b.beam((-x,y,x),(r,y+2.58,r),.23,oak)
                if not far:
                    b.beam((x,y,x-.18),(-r,y+2.58,r-.18),.23,cedar)
                    b.block((0,y,x),(2*x+.5,.31,.36),umber)
                    b.block((x,y,x),(.53,.45,.53),iron,M)
                    b.disc((x,y,x+.275),.117,.05,gold,G,6)
            if not far:
                b.block((1.19,1.28,1.19),(1.13,2.68,1.13),'baad99','castle',.065,.66)
                b.block((0,.51,2.06),(1.84,.27,.28),'cebaa7',S)
                b.block((0,2.49,1.53),(1.38,.22,.23),'cebaa7',S)
                b.block((0,8.48,2.23),(4.51,.28,.28),umber)
                b.block((0,10,1.55),(3.22,.14,.14),gold,W)
                b.block((0,11.16,2.42),(4.96,.15,.13),brass,M)
                b.block((0,12.13,1.66),(3.58,.16,.18),gold,M)
                for x in (-1.49,-.51,.51,1.49):
                    b.block((x,10.04,1.57),(.19,2.2,.16),umber)
                b.lozenge(0,9.49,1.53,.45,.4,cream)
                b.lozenge(0,9.49,1.54,.21,.23,wine)
                for x in (-2.18,0,2.18):
                    if not a and not x:continue
                    b.block((x,9.36,2.19),(.16,1.13,.16),umber)
                    b.block((x,9.92,2.19),(.23,.16,.23),gold,M,k=.69)
                for y in (9.24,9.75):
                    if a:b.block((0,y,2.2),(4.45,.13,.13),oak)
                    else:
                        for s in both:b.block((1.38*s,y,2.2),(1.68,.13,.13),oak)
                for s in both:
                    b.beam((1.2*s,6.93,1.2),(1.98*s,8.56,2.08),.25,cedar)
                    b.beam((1.45*s,10.48,1.45),(1.95*s,11.08,1.95),.16,oak)
                b.block((1.5,12.84,1.5),(.17,1.07,.17),umber)
                b.block((0,13.22,1.5),(3.12,.16,.16),oak)
    for s in both:
        b.beam((s*.47,0,2.9),(s*.47,9.85,2.25),.15,oak,v=.025)
    if far:
        for y in np.arange(.5,9,.65):
            b.sheet([(x,y+d,2.979-.066*y) for x,d in ((-.53,0),(.53,0),(.53,.151),(-.53,.151))],oak,W)
    if not far:
        for i in range(23):
            y=.34+.39*i
            b.block((0,y,2.95-.066*y),(1.15,.113,.158),cedar)
        b.mark('warm',(0,10.4,1.82))
        b.mark('warm',(1.78,10.4,0))
        for s in both:
            b.block((s*1.66,8.04,2.39),(.82,1.84,.07),red,F)
            b.lozenge(s*1.66,7.99,2.435,.38,.71,gold)
            b.lozenge(s*1.66,7.99,2.445,.21,.4,wine)
            b.light((s*2.15,8.03,2.3),.215)
    b.pot(O,[(.51,12.36),(.48,12.76),(1.17,13.41),(1.2,13.64)],iron,M,10)
    if not far:
        b.pot(O,[(1.23,13.44),(1.23,13.61)],gold,M,10,False)
        for i in range(8):
            with b.at(r=(0,i*45,0)):b.beam((0,13,.66),(0,13.94,1.38),.145,brass,M)
        b.flame((0,13.56,0),2.4,2.05)
    for x,z,h in [(0,0,2),(.55,0,1.03),(-.44,.25,1.4),(.14,.49,.85)][:1 if far else 4]:
        b.loft([((x,13.58,z),.52,.48),((x+.11,13.58+h*.45,z),.38,.32),((x+.57,13.58+h,z),.02,.02)],P,fire,6,False,False,emit=1,tints=['ffdb5a',fire,red])
    b.rod((1.5,11.8,-1.5),(1.5,15.97,-1.5),.1,umber,W,7,.063)
    with b.at((1.5,15.68,-1.5)):
        def wave(i,v):
            x=[0,.89,1.73,2.66,3.83][i]
            return (x-(1-abs(2*v-1))*(1 if i==4 else 0),.21*sin(x*2)-v*(1.62-.11*x),.31*sin(x*2.1))
        for i in range(4):
            for a,c,t in [(0,.14,gold),(.14,.5,red),(.5,.85,red),(.85,1,wine)]:
                b.sheet([wave(i,a),wave(i+1,a),wave(i+1,c),wave(i,c)],t)
        if not far:
            for s in both:
                for j in (0,2):
                    b.sheet([np.add(wave(i,v),(0,0,.021*s)) for i,v in ((j,.5),(1,.16),(1,.84))],cream)
            b.rod((0,.13,0),(0,.32,0),.14,gold,G,7,.04)

lichen='7fa236'
fern='437444'
granite='95a39c'
lightstone='b7bca6'
def bird(b,p,k,t=ink):
    with b.at(p,k=k):
        b.ball((0,.42,0),(.5,.39,.34),t,'feather',6,3)
        b.ball((.32,.76,0),(.3,.31,.29),t,'feather',6,3)
        b.rod((.52,.77,0),(.91,.71,0),.146,gold,P,5,.01)
        b.rod((-.18,.41,0),(-.94,.69,0),.16,iron,'feather',4,.08)
        with b.detail():
            for s in both:
                b.disc((.39,.82,.27*s),.055,.045,cream if t==ink else ink,P,5)
def troll(b):
    far=b.lod
    def mass(p,r,t=granite,n=9,m=5,l='mossrock',sq=.78):
        b.ball(p,r,t,l,5 if far else n,3 if far else m,False,sq=sq)
    # granite outcrop behind the slumped back
    for p,r in [((-.44,1.92,-1.64),(2.95,3.14,1.79)),((1.96,.93,-1.5),(1.63,1.81,1.44)),((-2.7,.55,-.4),(1.1,1.13,1.2))]:
        b.rock(p,r,'cliff','65747b',1 if far else 2,flat=.63,cuts=3)
    for d in b.cur['s']:d['p'][:,:,1]=np.maximum(d['p'][:,:,1],-.07)
    if not far:
        for x,y,z,k in [(-1.85,3.48,.28,.67),(-2.08,3.26,.5,.53),(-2.39,3.03,.29,.35),(-.66,4.26,-1.85,.95),(-1.56,3.96,-2.14,.7),(1.46,1.71,1.55,.45)]:
            b.rock((x,y,z),(k,.29,k*.84),'grass',lichen,1,cuts=0)
    b.hit((0,1.86,-1.21),(5,3.72,3.07))
    b.hit((0,2,.6),(3.56,4,2.58))
    mass((0,1.84,.14),(2.05,2.17,1.55))
    mass((0,1.67,.85),(1.67,1.6,1.22),lightstone,10,6)
    for s in mirror(b):
        # elbows, palms tucked over tummy
        mass((1.79,2.49,.04),(.82,1.17,.88))
        mass((1.79,1.93,.73),(.79,.74,1.18))
        with b.at((1.13,2.05,1.73),(0,26,12)):
            mass(O,(.89,.52,.51),granite,8,4)
            if not far:
                for i in range(3):
                    mass((-.58,.26-i*.255,.31),(.51-i*.06,.176,.21),lightstone,6,3)
                mass((-.22,.41,.13),(.5,.23,.25),lightstone,6,3)
        with b.at((1.43,.78,1.46),(0,17,0)):
            mass(O,(.93,1.02,.91))
            mass((0,-.09,.89),(.83,.79,.78),granite,9,5)
            b.hit((0,-.04,.35),(1.55,1.63,2))
            if far:continue
            for j in range(3):
                mass((-.46+.48*j,.25-j*.087,1.47),(.344-.031*j,.35-.032*j,.37),lightstone,6,3)
            mass((.03,-.23,1.59),(.59,.39,.12),'78847f',6,3)
    with b.at((-.22,4.24,.39),(9,-7,10)):
        mass(O,(1.66,1.43,1.25),granite,14,8)
        mass((0,-.53,.54),(1.39,.83,1),lightstone,12,6)
        for s in mirror(b):
            b.loft([((1.3,-.09,0),.4,.48),((1.74,.06,0),.29,.5),((2.34,.54,0),.04,.065)],'mossrock',granite,7,False)
            if not far:
                mass((.95,-.29,.84),(.54,.45,.54),'abb19c',8,4)
                with b.at((.69,.12,1.13),(0,20,0)):
                    mass(O,(.54,.29,.19),lightstone,9,4)
                    b.pipe([(-.42,-.015,.136),(-.21,-.1,.18),(.04,-.13,.19),(.28,-.09,.18),(.46,-.01,.12)],.042,ink,S,5)
                    b.pipe([(-.47,.44,.13),(-.17,.57,.16),(.31,.53,.09),(.59,.36,0)],.134,fern,'grass',6)
                b.loft([((.79,-.79,1.34),.157,.15),((.84,-.57,1.41),.12,.11),((.84,-.38,1.43),.024,.02)],S,cream,7)
        mass((0,-.14,1.33),(.57,.417,.54),lightstone,10,5)
        if not far:
            for s in both:mass((.255*s,-.32,1.78),(.094,.052,.04),'566063',6,3)
            b.pipe([(-.98,-.47,1.31),(-.72,-.61,1.439),(-.38,-.68,1.53),(0,-.7,1.56),(.38,-.68,1.53),(.72,-.61,1.439),(.98,-.47,1.31)],.045,ink,S,5)
        mass((0,1.06,-.18),(1.66,.66,1.24),fern,11,5,'grass')
        if not far:
            for j in range(10):
                a=j*.628
                b.rock((1.32*sin(a),.92+.12*cos(a*3),.92*cos(a)),(.53,.51,.49),'grass',[lichen,'628b38',fern][j%3],2 if j==0 else 1,flat=.92,cuts=1)
            for j in range(9):
                a=j*2.4
                b.rock((.9*sin(a),1.52,.68*cos(a)),(.54,.28,.42),'grass','9ebd46' if j%2 else lichen,1,cuts=0)
    for d in b.cur['s']:d['p'][:,:,1]=np.maximum(d['p'][:,:,1],-.025)
    if far:return
    for x,y,z,r in [(-1.84,3.71,.53,.106),(-2.17,3.456,.68,.138),(-.68,5.815,1.34,.132),(-.927,5.737,1.286,.076)]:
        with b.at((x,y,z),(-24,21,0)):
            for a in range(5):
                with b.at(r=(0,0,a*72)):b.lozenge(0,r,0,r*.56,r,'ff9641')
            b.disc(O,r*.59,.066,cream,P,6)
    with b.at((2.17,3.35,.34),(0,13,-7)):
        b.pot(O,[(.31,0),(.74,.32),(.7,.54),(.53,.55),(.42,.3)],'c18a48','thatch',10)
        b.pot(O,[(.69,.22),(.78,.37),(.72,.4)],umber,W,9,False)
        bird(b,(-.23,.42,0),.69,'ff8026')
        with b.at((.27,.43,.12),(0,180,0)):bird(b,O,.48,gold)

def wheel(b,p,r):
    with b.at(p,k=r):
        if b.lod:
            b.disc(O,1,.24,umber,W,8)
            return
        with b.at(r=(90,0,0)):
            b.pot(O,[(.76,-.122),(.98,-.122),(.98,.122),(.76,.122),(.76,-.122)],cedar,W,14,False)
            b.pot(O,[(1,-.131),(1,.131)],iron,M,14,False)
        for i in range(4):
            with b.at(r=(0,0,i*45)):b.block(O,(.1,1.65,.137),oak)
        b.disc(O,.284,.37,umber,W)
        b.disc((0,0,.191),.207,.104,gold,G)
        b.disc((0,0,.255),.121,.1,iron)
def jug(b,p,k,t):
    with b.at(p,k=k):
        b.pot(O,[(.63,0),(1,.57),(.95,1.08),(.56,1.46),(.67,1.62),(.46,1.62),(.42,1.24)],t,P,6)
        b.pot(O,[(1.01,.72),(.99,.92)],gold,M,6,False)
def cage(b,p,k):
    with b.at(p,k=k):
        b.pot(O,[(.84,0),(1,.16),(1,.35)],brass,M,8)
        b.pot(O,[(1,1.72),(.33,2.53),(.18,2.68)],gold,M,8)
        for i in range(6):
            with b.at(r=(0,i*60,0)):b.block((0,1,.93),(.088,1.52,.09),gold,M)
        b.pot(O,[(1,.68),(1,.78)],gold,M,8,False)
        b.block((0,.94,0),(1.97,.1,.11),oak)
def rug(b,p,k,t):
    with b.at(p,k=k):
        b.block(O,(.81,1.26,.05),t,F)
        if b.lod:return
        for s in both:
            b.block((0,.54*s,.029),(.809,.056,.012),gold,F)
            b.block((.34*s,0,.029),(.045,1.23,.012),cream,F)
        for i in range(8):
            x=i*.102-.36
            b.sheet([(x-.038,-.62,0),(x,-.77,.03),(x+.037,-.62,0)],cream)
        for j,c in enumerate((cream,blue,gold)):
            b.lozenge(0,0,.034+j*.006,.29-.09*j,.48-.148*j,c)
def wagon(b):
    far=b.lod
    with b.at((-.81,0,0)):
        b.block((0,1.07,0),(4.08,.29,1.91),umber,W,.05)
        b.hit((0,1.81,0),(4,1.82,1.97))
        b.hit((-.29,3,0),(3.44,1.21,1.74))
        b.block((-.21,1.59,0),(3.59,.87,1.78),sea,W,.034)
        for s in both:
            x=-1.28 if s==-1 else 1.13
            r=.863 if s==-1 else .714
            if not far:b.rod((x,r,-1.24),(x,r,1.24),.143,iron,M)
            for h in both:
                with b.at(k=(1,1,h)):
                    wheel(b,(x,r,1.09),r)
                    b.hit((x,r,1.08),(1.69*r,1.88*r,.32))
            a,c=(1.58,1.06,.68*s),(3.79,.065,.69*s)
            b.beam(a,c,.143,oak,v=.03)
            if not far:
                with b.at((2.68,.56,.68*s),(0,0,-24)):b.hit(O,(2.43,.15,.15))
                b.beam((3.33,.269,.69*s),c,.159,iron,M)
                b.block((-.2,1.94,.91*s),(3.88,.135,.15),oak)
                b.block((0,1.21,.947*s),(4.07,.12,.12),brass,M)
                for x in (-1.93,-.96,.56,1.46):
                    b.block((x,1.79,.964*s),(.123,1.38,.115),cedar)
        # arched hood and two open ends
        arc=[(-1.12,2.54),(-1.08,3.08),(-.85,3.58),(-.49,3.87),(0,3.95),(.49,3.87),(.85,3.58),(1.08,3.08),(1.12,2.54)]
        xs=[-2.13,-1.95,-1.19,-.38,.47,1.27,1.52]
        with b.at((-.3,0,0),(0,90,0)):
            b.cut([(-1,1.94),(-1,3.09),(-.7,3.59),(0,3.86),(.7,3.59),(1,3.09),(1,1.94)],0,3.06,blue,F)
        for i,(x,X) in enumerate(zip(xs,xs[1:])):
            for (z,y),(Z,Y) in zip(arc,arc[1:]):
                b.sheet([(x,y,z),(X,y,z),(X,Y,Z),(x,Y,Z)],(gold,sea,'35b7ac',sea,'35b7ac',gold)[i],two=not far)
        rug(b,(-.17,1.66,1.17),1.04,red)
        b.block((1.72,1.58,0),(.65,.31,1.72),cedar,W,.023)
        if far:
            b.block((-.66,4.146,0),(1.08,.685,1.65),wine,F)
            for s in both:
                b.block((-.29,2.533,1.125*s),(4.217,.156,.159),umber)
                for x in (-2.21,1.682):
                    b.sheet([(x+u,2.25+v,s*1.16) for u,v in ((-.185,-.22),(.185,-.22),(.185,.22),(-.185,.22))],fire,P,.91)
            with b.at((1.24,2.92,0),(0,90,0)):b.disc(O,.42,.132,fire,P,6,.63)
            return
        with b.at((1.24,2.92,0),(0,90,0)):
            b.disc(O,.546,.095,brass,M,12)
            b.disc((0,0,.061),.425,.05,fire,P,12,.69)
            for a in (45,-45):
                with b.at(r=(0,0,a)):b.block((0,0,.098),(.078,.93,.06),umber)
        for x in xs:
            b.pipe([(x,y+.018,z*1.016) for z,y in arc],.046,umber,'leather',3,False)
        for s in both:
            with b.at(k=(1,1,s)):
                b.beam((-2.33,2.63,1.14),(1.75,2.63,1.14),.108,cedar)
                for i in range(9):
                    x=-1.92+i*.404
                    b.sheet([(x+u,v,1.143) for u,v in [(-.202,2.61),(-.194,2.38),(0,2.245),(.194,2.38),(.202,2.61)]],wine if i%2 else red)
                    b.lozenge(x,2.4,1.162,.093,.11,gold)
                b.block((-.31,2.03,1.208),(3.57,.09,.61),oak)
                b.light((1.7,2.21,1.15),.191)
                b.rod((1.7,2.4,1.15),(1.7,2.67,1.15),.03,n=4)
                b.block((1.47,1.94,.76),(.13,.82,.13),umber)
                b.block((-1.31,.161,.99),(.47,.32,.28),umber)
        b.block((1.45,2.01,0),(.17,.58,1.74),red,'leather')
        cage(b,(-1.54,1.79,1.752),.287)
        cage(b,(.91,1.95,1.69),.231)
        for x,z in [(-1.54,1.752),(.91,1.69)]:
            b.block((x,2.634,1.46),(.12,.116,.82),oak)
            b.rod((x,2.487,z),(x,2.68,z),.037,n=4)
        for x,k,t in [(-.87,.25,brass),(-.39,.196,cream),(.144,.254,red)]:
            jug(b,(x,2.071,1.435),k,t)
        for x,k,t in [(-1.43,.36,brass),(-.76,.3,red),(.96,.35,gold)]:
            jug(b,(x,2.049,-1.27),k,t)
        with b.at(r=(0,180,0)):rug(b,(-.09,1.62,1.13),1.13,gold)
        for s in both:
            b.block((-2.15,1.21,.6*s),(.44,.14,.59),cedar)
            b.light((-2.27,2.21,1.15*s),.183)
            b.rod((-2.27,2.43,1.15*s),(-2.27,2.65,1.15*s),.033,n=4)
        # piled goods on the luggage rack
        for x,y,r,t in [(-.97,4.088,.256,wine),(-.38,4.06,.32,cream),(-.68,4.42,.22,red)]:
            b.disc((x,y,0),r,1.77,t,F,9)
            with b.detail():b.disc((x,y,.889),r*.56,.024,brass if t==cream else gold,F,7)
            for z in (-.54,.54):b.rod((x,y,z-.061),(x,y,z+.061),r+.029,umber,'leather',8,cap=False)
        with b.at((-2.14,1.24,0),(0,-90,0)):
            b.block((0,.51,0),(1.47,1,.53),oak,W,.035)
            for y in (.18,.85):b.block((0,y,.262),(1.56,.11,.1),umber)
            b.block((0,1.47,.052),(1.54,.115,.467),cedar)
            for x in (-.611,.611):b.block((x,1.191,0),(.103,.521,.153),umber)
            rug(b,(0,1.02,.301),.9,wine)

def gable(b,w,base,rise,back,front,t):
    # bowed rafters; ridge ends kick up like the tips of the barge boards
    for s in mirror(b):
        path=[(0,base+rise),(.39*w,base+.47*rise),(.7*w,base+.147*rise),(w,base)]
        for i,((x,y),(X,Y)) in enumerate(zip(path,path[1:])):
            b.cut([(x,y),(X,Y),(X,Y-.17),(x,y-.17)],(back+front)/2,front-back,t,'slate')
            if b.lod:continue
            for z in (back,front):
                b.beam((x,y-.04,z),(X,Y-.04,z),.209,cedar,W,.22)
                b.beam((x,y+.067,z),(X,Y+.067,z),.06,gold,M,.23)
            b.block((X,Y,(front+back)/2),(.124,.09,front-back+.1),blue,M)
        if not b.lod:
            b.block((w,base-.12,(front+back)/2),(.23,.23,front-back+.46),umber)
            for z in (back,front):b.beam((w*.92,base+.02,z),(w+.12,base+.24,z),.165,brass,M)
    b.block((0,base+rise,(front+back)/2),(.26,.25,front-back+.54),blue,M,.044)
    if not b.lod:
        for z in (back-.26,front+.26):
            b.pot((0,base+rise,z),[(.18,0),(.184,.2),(.036,.44)],gold,G,6)
def teapot(b,p,k):
    with b.at(p,k=k):
        b.pot(O,[(.65,0),(1,.55),(.93,1),(.56,1.35)],'309c97',M,10)
        b.pot(O,[(.65,1.28),(.71,1.41),(.24,1.56),(.16,1.81)],gold,G,9)
        b.loft([((-.63,.52,0),.32,.32),((-1.18,.82,0),.175,.175),((-1.46,1.42,0),.14,.14),((-1.61,1.54,0),.2,.2)],M,sea,7,False)
        b.pipe([(.71,1.16,0),(1.28,1.23,0),(1.46,.81,0),(1.27,.36,0),(.7,.29,0)],.103,brass,M)
        b.pot(O,[(1.01,.62),(.981,.8)],gold,G,10,False)
        for j in range(2):
            b.loft([((-1.56+.16*j+.16*sin(i*1.7+j*2),1.58+.45*i,.08*j),r,r) for i,r in enumerate((.048,.096,.126,.053,.009))],P,'fff6d3',5,False,False,emit=.45)
def inn(b):
    far=b.lod
    b.block((0,.13,-.13),(6.55,.34,5.93),'bcaba0',S,.065)
    b.hit((0,.13,-.13),(6.55,.34,5.93))
    b.block((0,.089,2.95),(4.13,.185,.51),oak,W,.035)
    b.hit((0,.089,2.95),(4.13,.185,.51))
    b.block((0,1.72,-2.86),(5.92,2.93,.23),cream,'plaster')
    b.hit((0,1.72,-2.86),(5.92,2.93,.23))
    b.block((0,3.27,-1.36),(6.2,.26,3.53),umber)
    b.hit((0,3.27,-1.36),(6.2,.26,3.53))
    b.cut([(-2.96,3.34),(-2.96,3.92),(-1.26,4.83),(0,6.06),(1.26,4.83),(2.96,3.92),(2.96,3.34)],-2.91,.17,cream,'plaster')
    gable(b,3.42,4,2.22,-3.26,.73,blue)
    b.block((-1.98,4.97,-1.91),(.88,3.73,.84),'ae7161','brick',.043,.78)
    b.block((-1.98,6.75,-1.91),(.99,.32,1.02),umber,W,.045)
    for s in mirror(b):
        b.block((2.88,2.09,-1.4),(.21,3.69,3.02),cream,'plaster')
        b.hit((2.88,2.09,-1.4),(.21,3.69,3.02))
        for z in (-2.82,.04,2.52):
            h=2.87 if z>1 else 3.96
            b.block((2.86,h/2,z),(.242,h,.246),cedar,W,.026)
            b.hit((2.86,h/2,z),(.242,h,.246))
            if far:continue
            b.block((2.86,.55,z),(.397,.55,.392),iron,S,.027,.87)
            b.block((2.86,.856,z),(.36,.121,.34),brass,M)
        b.block((2.86,2.66,1.33),(.19,.24,2.66),umber)
        if far:
            b.block((2.998,1.95,-1.39),(.034,1.39,1.62),fire,P,e=.67)
            b.light((2.46,2.354,2.627),.239)
            b.block((1.61,.71,1.56),(.317,.821,.317),cedar)
            b.pot((1.61,0,1.56),[(.68,.98),(.73,1.147)],oak,W,6)
            continue
        for z in (.08,-2.89):
            b.block((1.32,4.115,z),(.151,1.52,.2),cedar)
            b.beam((1.31,3.4,z),(2.14,4.06,z),.149,cedar)
            if s>0:b.block((0,4.84,z),(.18,2.27,.198),umber)
            b.block((1.16,4.016,z),(2.32,.16,.2),umber)
        b.beam((2.86,2.01,2.52),(2.86,2.54,1.92),.136,cedar)
        b.beam((2.86,1.98,2.52),(2.27,2.55,2.52),.136,cedar)
        with b.at((3,0,-1.39),(0,90,0)):
            b.block((0,1.95,0),(1.57,1.36,.09),fire,P,e=.67)
            for y in (1.27,2.06,2.64):b.block((0,y,.067),(1.91,.12,.16),umber)
            for x in (-.8,-.32,.32,.8):b.block((x,1.94,.064),(.095,1.34,.13),cedar)
            for y in (.98,3.32,3.86):b.block((0,y,-.01),(3.16,.152,.138),cedar)
        # low tea tables with spindle feet and round stools
        with b.at((1.61,.3,1.56)):
            b.pot(O,[(.32,0),(.157,.18),(.146,.56),(.45,.68)],umber,W)
            b.pot(O,[(.68,.636),(.739,.69),(.74,.79),(.68,.837)],oak,W,12)
            b.hit((0,.413,0),(1.23,.826,1.23))
            for x in (-.98,.98):
                b.pot((x,0,0),[(.228,0),(.156,.33),(.304,.366)],cedar,W,7)
                b.block((x,.397,0),(.55,.124,.55),red,F,.044)
                b.hit((x,.205,0),(.48,.41,.48))
                with b.detail():
                    b.pot((x*.36,.834,0),[(.065,0),(.1,.146),(.079,.146),(.073,.091)],cream,P,7)
            if s==1:jug(b,(0,.836,-.14),.153,sea)
    # striped canvas, curved in section
    b.block((0,2.77,2.54),(6.34,.18,.2),umber)
    for i in range(13):
        x=-3.25+i*.5
        t=red if i%2==0 else 'ffbb40'
        q=[(.18,3.58),(.99,3.09),(1.82,2.916),(2.74,2.852)]
        for (z,y),(Z,Y) in zip(q,q[1:]):
            b.sheet([(x,y,z),(x,Y,Z),(x+.5,Y,Z),(x+.5,y,z)],t,two=not far)
        if not far:
            b.sheet([(x+u,y+.142,2.74) for u,y in [(0,2.711),(.013,2.45),(.119,2.35),(.38,2.35),(.487,2.45),(.5,2.711)]],t)
            b.lozenge(x+.25,2.662,2.752,.108,.123,cream)
    b.block((-.43,.8,-.46),(4.44,1.02,.78),sea,W,.045)
    b.hit((-.43,.8,-.46),(4.44,1.02,.78))
    b.block((-.43,1.31,-.46),(4.68,.14,.98),oak,W,.029)
    if far:return
    for i in (-1,1):
        for x in (1.63,2.145,2.66):
            b.block((x*i,3.76,.213),(.118,.551,.119),cedar)
        b.block((2.147*i,3.99,.214),(1.326,.135,.194),oak)
        b.block((i*2.47,2.52,2.69),(.045,.584,.055),iron,M)
    b.block((0,3.58,.167),(6.25,.15,.21),cedar)
    for x in (-2.43,-1.09,.25,1.58):b.block((x,.8,-.039),(.12,1,.105),umber)
    for y in (.41,1.17):b.block((-.43,y,-.05),(4.5,.103,.116),cedar)
    for x in (-1.8,-.42,.91):b.lozenge(x,.78,-.04,.27,.289,cream)
    teapot(b,(-1.62,1.14,1.59),.326)
    for x in (-2.46,2.46):
        b.light((x,2.119,2.69),.219)
        b.rod((x,2.4,2.69),(x,2.71,2.69),.037,n=4)
    b.light((-1.91,2.38,-.51),.24)
    b.rod((-1.91,2.7,-.51),(-1.91,3.24,-.51),.044)
    for x,k,t in [(0,.25,sea),(-1.94,.235,red),(-1.41,.17,cream),(.97,.21,brass)]:jug(b,(x,1.38,-.34),k,t)
    b.block((0,1.85,-2.7),(3.31,1.51,.15),fire,P,e=.68)
    for x in (-1.68,-.82,0,.82,1.68):b.block((x,1.86,-2.59),(.13,1.51,.164),umber)
    for y in (1.14,2.03,2.61):b.block((0,y,-2.56),(3.65,.142,.21),cedar)
    # sleeping loft, blanket roll and pillow
    b.block((-.2,3.528,-.493),(2.36,.191,1.22),wine,F,.077)
    b.block((-.42,3.665,-.483),(1.81,.125,1.22),red,F,.057)
    b.block((.78,3.727,-.45),(.51,.223,.95),cream,F,.09)
    b.disc((-.938,3.92,-.428),.343,1.27,sea,F,12)
    for z in (-.87,-.162):b.disc((-.938,3.92,z),.352,.11,brass,'leather',10)
    b.disc((-.938,3.92,.218),.205,.035,cream,F)
    b.light((.02,4.66,.26),.201)
    b.rod((.02,4.97,.26),(.02,5.97,.26),.036)
    for x in (-2.83,-1.31,0,1.31,2.83):b.block((x,1.88,-3),(.18,3.34,.177),cedar)
    for y in (.89,2.85,3.45):b.block((0,y,-3),(6.19,.17,.18),umber)
    with b.at((0,4.43,-3.05),(0,180,0)):
        b.disc(O,.675,.12,cedar,W,12)
        b.disc((0,0,.072),.548,.111,fire,P,12,.62)
        for a in (45,-45):
            with b.at(r=(0,0,a)):b.block((0,0,.136),(.1,1.26,.116),umber)
        for s in both:b.beam((s*.61,-.78,0),(s*1.96,-.26,0),.139,cedar)

def rune(b,p,k,j,t=cream):
    # brushed strokes on the face of a board
    with b.at(p,k=k):
        strokes=[[(-2,3),(2,0),(-2,-3),(-2,1)],[(0,-3),(0,3),(-2,1),(2,-1),(2,2)],[(2,2),(-2,3),(-1,-2),(2,-3),(1,0)],[(-2,-2),(2,2),(-2,2),(2,-2)]]
        line=strokes[j%4]
        for i,(a,c) in enumerate(zip(line,line[1:])):
            d=norm(np.subtract(c,a)[::-1]*[-1,1])*.48
            b.sheet([(*v,i*.023) for v in (a+d,a-d,c-d,c+d)],t,P,two=False)
def sign(b):
    far=b.lod
    b.block((0,1.73,0),(.274,3.54,.296),cedar,W,.041,.71)
    b.hit((0,1.76,0),(.3,3.54,.3))
    b.pot(O,[(.44,-.053),(.42,.269),(.24,.58)],'869598',S,7)
    b.block((0,3.51,0),(.417,.12,.411),oak,W,.025)
    for i,(a,k,t,u) in enumerate([(35,1.31,red,-8),(-20,1.56,sea,3),(6,1.33,oak,-4),(-47,1.21,wine,7),(-9,1.56,blue,4)]):
        with b.at((0,1.714+.37*i,0),(0,a,0),(-1 if i%2 else 1,1,1)):
            with b.at((0,0,.17),(0,0,u)):
                b.cut([(-.21,-.135),(k,-.149),(k+.27,.012),(k,.166),(-.21,.147)],0,.117,t,W)
                if far:continue
                b.disc((0,0,.067),.069,.042,iron,M,6)
                for j in range(4):
                    rune(b,(.274+j*(k-.33)/4,0,.063),.034,i+j,cream if i!=2 else umber)
                b.lozenge(k,0,.066,.137,.081,gold)
                with b.at(r=(0,180,0)):
                    for j in range(3):rune(b,(-.4-j*(k-.32)/3,0,.063),.034,i+j,cream if i!=2 else umber)
                with b.detail():
                    for y in (-.117,.119):
                        b.beam((.13,y,.062),(k,y,.062),.015,brass,M)
                b.disc((0,0,.098),.041,.04,gold,G,6)
    b.beam((-.07,3.465,0),(-1.34,3.3,.12),.114,umber)
    b.light((-1.31,2.71,.12),.212)
    if far:
        b.beam((-1.31,2.91,.12),(-1.22,3.32,.12),.064,brass,M)
        return
    b.rod((-1.31,3.02,.12),(-1.22,3.32,.12),.035,brass,M)
    b.beam((-.08,3.08,0),(-.69,3.41,.05),.102,oak)
    for y in (.59,.75,1.44,3.39):b.block((0,y,0),(.3,.079,.311),brass if y==.75 else iron,M)
    bird(b,(0,3.567,0),.45)
    for j in range(3):
        with b.at((0,1.214+j*.069,0),(0,0,9)):
            b.block(O,(.32,.078,.332),red,F)
    for i in range(2):
        b.sheet([(-.1,1.22,.16),(-.22,.79-i*.11,.21),(-.41,.67-i*.14,.26),(-.22,1.26,.16)],red if i else gold)
def lamp(b):
    far=b.lod
    b.pot((-.53,0,0),[(.427,-.036),(.35,.35),(.23,.73)],'817d7b',S,6)
    b.hit((-.48,1.82,0),(.42,3.73,.41))
    q=[(-.53,.53,0),(-.31,2.53,0),(-.65,4.18,0),(.32,4.39,0),(1.18,4.21,0)]
    for a,c in zip(q,q[1:]):b.beam(a,c,.231,cedar)
    b.light((.89,3.239,0),.351)
    b.beam((-.46,3.15,0),(.39,4.39,0),.141,oak)
    if far:
        b.beam((.89,3.56,0),(.89,4.31,0),.081,brass,M)
        return
    b.rod((.89,3.77,0),(.89,4.31,0),.042,gold,M)
    for x,y in [(-.53,.716),(-.32,2.56),(-.625,4.12),(.32,4.35),(.92,4.268)]:
        b.block((x,y,0),(.319,.247,.326),iron,M)
        b.disc((x,y,.165),.076,.028,gold,G,6)
    for s in both:b.beam((.59 if s<0 else 1.19,2.85,0),(.59 if s<0 else 1.19,3.58,0),.052,brass,M)
    for s in both:b.beam((.89+s*.156,2.875,.285),(.89+s*.156,3.583,.285),.047,brass,M)
    b.block((.89,2.46,0),(.13,.51,.123),red,F,k=.47)

def flowers(b,p,k):
    with b.at(p,k=k):
        for i in range(5):
            x=(i-2)*.077
            y=.252+.14*cos(i*1.42)**2
            b.rod(O,(x,y,0),.011,fern,P,3,cap=False)
            b.disc((x,y,0),.073,.053,('ff5781',gold,cream,red,cream)[i],P,6)
            b.disc((x,y,.03),.031,.02,gold,P,5)
def mile(b):
    far=b.lod
    b.hit((0,.53,0),(.776,1.096,.551))
    b.loft([((0,y,0),w,d) for y,w,d in [(-.05,.526,.361),(.18,.464,.343),(.93,.384,.305),(1.122,.312,.286),(1.211,.137,.184)]],S,'b4ada2',6 if far else 10,False,sq=.54)
    if far:
        b.rock((-.207,1.133,.129),(.265,.13,.181),'grass',lichen,1,cuts=0)
        b.block((0,.835,.334),(.14,.238,.163),lightstone,S)
        return
    for s in mirror(b):
        with b.at((.174,.866,.283),(0,9,11)):
            b.disc(O,.101,.067,'62636b',S,7)
            b.block((0,.084,.06),(.282,.059,.112),lightstone,S)
        b.rock((.29,.107,.16),(.274,.155,.27),'grass',fern,1,cuts=0)
    b.cut([(-.086,.69),(.098,.69),(.048,.969),(-.029,.978)],.34,.165,lightstone,S)
    b.pipe([(-.146,.635,.302),(0,.593,.333),(.153,.648,.308)],.018,iron,S,4)
    for x,y,z,r in [(-.221,1.111,.098,.174),(-.35,1,.106,.102),(-.086,1.193,.048,.135)]:
        b.rock((x,y,z),(r,.099,r*1.31),'grass',lichen,1,cuts=0)
    rune(b,(0,.392,.357),.044,1,brass)
    with b.at((.186,.004,.381),(10,0,-24),.86):flowers(b,O,1)

def cairn(b):
    b.hit((0,.71,0),(.766,1.51,.656))
    for i,(x,y,r,h,t) in enumerate([(0,.16,.66,.219,'797585'),(.037,.508,.536,.182,sea),(-.056,.796,.482,.146,'c79973'),(.072,1.07,.413,.161,red),(.027,1.359,.328,.143,cream),(-.077,1.599,.237,.127,blue),(-.038,1.84,.156,.155,gold)]):
        with b.at((x,y,0),(0,i*41,4*cos(i*3))):
            b.loft([((0,h*v,0),r*k,r*k*.84) for v,k in ([(-1,.6),(0,1),(1,.59)] if b.lod else [(-1,.56),(-.17,1),(.62,.89),(1,.51)])],S,t,4 if b.lod else 6,False,True)
    if b.lod:return
    for i in range(3):
        with b.at((.108,1.414,.115),(0,-37+i*32,0)):
            q=[(0,0,0),(.28,-.048,0),(.445,-.43,.09),(.71,-.65,.1),(.816,-1,.02)]
            for a,c in zip(q,q[1:]):
                b.sheet([np.add(p,(v,-.37*v,.011 if v else 0)) for p,v in ((a,0),(a,.088),(c,.088),(c,0))],[red,gold,sky][i])

def bench(b):
    far=b.lod
    for s in mirror(b):
        b.block((.91,.258,.1),(.328,.517,.62),cedar,W,.03,.74)
        b.beam((.91,.39,-.122),(.91,1.29,-.397),.139,umber)
        if far:continue
        b.block((.92,.67,.245),(.132,.334,.131),umber)
        b.block((.919,.82,.054),(.192,.117,.83),oak,W,.026)
        b.disc((.926,.245,.413),.087,.03,gold,G,6)
    b.block((0,.505,.066),(2.48,.154,.699),oak,W,.043)
    b.hit((0,.286,.06),(2.36,.572,.674))
    b.hit((0,.9,-.256),(2.23,.74,.143))
    with b.at((0,.951,-.245),(-15,0,0)):
        b.cut([(-1.212,-.206),(-1.201,.162),(-.349,.306),(.13,.389),(.99,.198),(1.216,.086),(1.17,-.206)],0,.127,cedar)
        if not far:
            b.disc((0,.054,.072),.217,.058,gold,G,10)
            b.disc((0,.054,.117),.139,.079,sea,P,8)
            for s in mirror(b):
                for i in range(3):
                    x=.366+i*.234
                    b.lozenge(x,.044,.068,.107,.153-i*.027,cream)
                b.beam((.24,-.159,.069),(1.17,-.159,.069),.037,gold,M)
    with b.at((1.694,0,-.123),(0,-18,0)):
        b.block((0,.808,0),(.15,1.617,.15),cedar)
        b.hit((0,.98,0),(.195,1.98,.195))
        b.cut([(-.27,1.59),(-.27,2.14),(0,2.38),(.27,2.14),(.27,1.59)],0,.476,sea,W)
        for s in mirror(b):b.beam((0,2.411,.033),(.391,2.087,.033),.088,red,W,.74)
        if far:return
        b.block((0,2.389,.03),(.103,.126,.826),cedar)
        b.block((0,.271,0),(.218,.551,.231),umber,W,.025)
        b.block((0,1.64,.065),(.663,.094,.645),oak)
        b.disc((0,1.986,.245),.145,.039,cream,W,10)
        b.disc((0,1.986,.269),.101,.039,ink,W,10)
        b.disc((0,1.788,.319),.036,.269,oak,W,6)
        b.beam((0,1.24,0),(0,1.62,.315),.076,umber)
def broken(b):
    with b.at((-.43,.424,-.05),(19,0,-4)):
        with b.at(r=(0,180,0)):wheel(b,(0,.02,.781),.741)
        b.block((0,.358,0),(2.02,.163,1.433),cedar,W,.027)
        b.hit((0,.69,0),(1.99,.81,1.423))
        b.hit((0,0,-.774),(1.24,1.32,.213))
        for s in both:
            b.beam((.63,.315,.471*s),(2.79,-.016,.47*s),.136,oak)
            if s<0:b.block((-.92,.741,0),(.124,.74,1.389),oak)
            b.block((0,.629,.69*s),(2.03,.323,.125),cedar)
            b.block((-.244,.989,.763*s),(1.53,.268,.109),oak)
        if not b.lod:
            for s in both:
                for x in (-.858,.36):b.beam((x,.29,s*.702),(x,1.206,.841*s),.119,umber)
            for s in both:
                for x in (-.858,.36):b.disc((x,.941,s*.846),.047,.066,iron,M,6)
                b.beam((2.38,.05,.47*s),(2.79,-.016,.47*s),.154,iron,M)
                with b.at((1.71,.145,.47*s),(0,0,-9)):b.hit(O,(2.24,.146,.16))
            b.block((0,.144,0),(.289,.31,1.3),umber)
            b.rod((0,0,-.87),(0,0,.94),.115,iron,M)
            b.rod((0,0,.91),(0,0,1.074),.086,oak,W,6,.042)
            with b.at((-.246,.881,.87),(0,0,13)):
                b.block(O,(.43,.533,.01),cream,F)
                for i in range(4):
                    b.block((-.023,.078-i*.063,.009),(.26-i*.028,.016,.005),umber,P)
                b.disc((0,.197,.029),.044,.06,iron,M,6)
                b.disc((.105,-.168,.018),.059,.028,red,P,7)
    with b.at((-1.361,.21,1.25),(81,22,0)):wheel(b,O,.74)
    if b.lod:return
    load=[(-.56,.581,-.243),(-.235,.581,-.231),(.091,.581,-.229),(-.421,.791,-.086),(.408,.581,-.115),(.64,.581,.181)]
    spill=[(.61,.99),(.52,1.334),(.887,1.286),(.15,1.56),(-.23,1.21),(.56,1.86),(1.42,1.543),(1.147,.82),(-.27,1.933)]
    fruit=[np.array([-.43,.424,-.05])+rot(19,0,-4)@p for p in load]
    for i,(x,y,z) in enumerate(fruit+[(x,.119,z) for x,z in spill]):
        b.rock((x,y,z),(.162,.164,.16),P,[red,'f56a27','b71935'][i%3],1,rough=.06,flat=.9,cuts=0)
        with b.detail():
            b.rod((x,y+.122,z),(x+.031,y+.217,z),.014,umber,W,3,cap=False)
            b.sheet([(x,y+.189,z),(x-.111,y+.238,z+.027),(x-.082,y+.154,z+.067)],lichen,P)

def shrine(b):
    far=b.lod
    b.block((0,.118,0),(2.62,.274,1.87),'838898',S,.065)
    b.block((0,.39,-.11),(2.33,.341,1.39),'adac98',S,.039,.91)
    b.hit((0,.284,0),(2.41,.561,1.74))
    b.block((0,1.39,-.628),(1.66,1.84,.156),wine,W,.025)
    b.hit((0,1.39,-.628),(1.66,1.84,.156))
    with b.at((0,.03,0),k=(.78,.74,.71)):gable(b,1.679,2.986,.69,-1.222,1.072,sea)
    b.block((0,2.144,-.054),(2.23,.157,1.49),umber)
    b.block((0,.652,.034),(1.46,.204,.946),cedar,W,.022)
    b.hit((0,.648,.034),(1.46,.21,.946))
    for s in mirror(b):
        b.block((.946,1.3,.047),(.228,1.738,.252),red,W,.024)
        b.hit((.946,1.3,.047),(.228,1.738,.252))
        if not far:
            for y in (.622,1.914,2.067):
                b.block((.946,y,.047),(.313,.103,.341),gold if y!=2.067 else blue,M)
            b.beam((.946,1.67,.047),(.58,2.089,.047),.117,oak)
            b.block((.942,1.218,.181),(.208,.768,.035),sea,F)
            for y in (1,1.22,1.44):b.lozenge(.942,y,.206,.068,.082,cream)
    b.disc((0,1.46,-.413),.589,.185,gold,M,14,.27)
    b.pot((0,.748,-.126),[(.39,0),(.443,.184),(.284,.605)],'5d9585','marble',9)
    if far:
        b.ball((0,1.418,-.091),(.47,.371,.316),sky,S,5,3,False)
        return
    b.cut([(-.795,2.21),(0,2.648),(.795,2.21)],-.622,.105,wine)
    with b.at((0,1.38,-.719),(0,180,0)):
        b.lozenge(0,0,.003,.59,.72,gold)
        b.lozenge(0,0,.007,.505,.608,sea)
        rune(b,(0,0,.014),.109,0)
        for s in both:b.block((.77*s,0,0),(.14,1.78,.129),cedar)
    # little stone night-watchman with wing-shaped eyebrows
    b.disc((0,1.451,-.305),.496,.059,wine,M,12)
    b.ball((0,1.418,-.091),(.47,.371,.316),sky,'marble',10,5,False)
    for s in mirror(b):
        b.disc((.18,1.463,.167),.168,.112,cream,S,9)
        b.disc((.171,1.455,.24),.089,.061,ink,S,8)
        b.disc((.15,1.494,.281),.027,.023,gold,G,5,.71)
        b.cut([(.021,1.548),(.13,1.707),(.523,1.784),(.33,1.55)],.132,.177,sea,S)
        b.cut([(.239,1.119),(.43,1.291),(.491,.969),(.31,.8)],.071,.12,sea,S)
    b.cut([(-.093,1.402),(0,1.235),(.093,1.402),(0,1.48)],.253,.114,gold,G)
    b.lozenge(0,1.014,.278,.127,.135,gold)
    for x,y,z,h in [(-.843,.56,.44,.36),(-.61,.56,.457,.243),(-1.094,.258,.691,.271),(.924,.56,.44,.299),(.768,.56,.455,.182),(.505,.757,.393,.245)]:
        b.pot((x,y,z),[(.067,0),(.073,h)],cream,P,7)
        b.pot((x,y+h,z),[(.019,0),(.043,.052),(.008,.157)],fire,P,5,e=1.34)
        b.flame((x,y+h,z),.087,.163)
    for x in (-.77,.76):b.mark('warm',(x,.99,.59))
    b.pot((0,.751,.424),[(.123,0),(.257,.158),(.216,.158),(.14,.043)],brass,M,9)
    for i in range(3):b.rock((.115*i-.115,.92+.067*(i%2),.411),(.086,.082,.086),P,red if i%2 else gold,1,cuts=0)
    flowers(b,(-.352,.729,.315),.76)



if __name__=='__main__':
    selected=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for entry in [
        (sign,1800,.46,.987),
        (mile,700,.19,.9375),
        (shrine,2500,.44,.975),
        (wagon,5000,.72,.948,(.14,0,-.2)),
        (inn,6000,.88,.978,(0,0,.17)),
        (tower,4000,1.6),
        (broken,1800,.45,1,(-.135,0,-.49)),
        (bench,900,.31,1,(-.48,0,.05)),
        (troll,5000,.84,.976,(.14,0,.04)),
        (cairn,600,.26),
        (lamp,600,.51,1,(-.19,0,0)),
        (balloon,5000,1.85)
    ]:
        if not selected or entry[0].__name__ in selected:
            finish(*entry)

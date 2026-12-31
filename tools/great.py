"""The seven capital halls. Blender -b --factory-startup -P great.py
Optional after -- : style names, --review=pass_name (also renders inspection sheets).
Local origin in plans is twelve metres behind the edge of the square.
"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE)
import numpy as np
from math import sin,cos,pi,atan2,hypot,degrees,radians,tan
from kit import B,L

S=(-1,1)
gold='ffbd51'
oak='bb7042'
ink='472d35'
cream='ffebbf'
honey='ffbb58'
red='c63b32'
jade='18998d'
navy='25334e'
brass='dc8945'
iron='393648'
mint='7dffed'
tau=2*pi

def box(x,y,z,w,h,d,c,l='paint',be=0,e=0,solid=False):
    assert l in L
    b.box((x,y,z),(w,h,d),l,c,be if not far else 0,emit=e)
    if solid and not far: b.colbox((x,y,z),(w,h,d))

def rod(a,q,r,c,l='planks',end=None,n=6,cap=True,e=0):
    b.cyl(a,q,r,end,l,c,n,False,cap=cap,emit=e)

def beam(a,q,w,c,l='planks',d=None,be=0):
    x,y,z=np.subtract(q,a)
    with b.at(np.add(a,q)/2,(degrees(atan2(hypot(x,z),y)),degrees(atan2(x,z)),0)):
        box(0,0,0,w,hypot(x,y,z),d or w,c,l,be)

def turn(p,c,l='paint',n=12,e=0,cap=False,smooth=False,ph=0):
    b.lathe(p,l,c,n,smooth=smooth,cap=cap,phase=ph,emit=e)

def face(p,c,l='paint',e=0,two=False):
    t=[[p[0],u,v] for u,v in zip(p[1:],p[2:])]
    b.tri(t+[q[::-1] for q in t] if two else t,None,None,l,c,emit=e)

def panel(x,y,z,w,h,c,l='paint',e=0,two=False):
    face([(x+a*w/2,y+d*h/2,z) for a,d in [(-1,-1),(1,-1),(1,1),(-1,1)]],c,l,e,two)

def strip(a,q,w,c,l='paint',e=0,two=False):
    x,y,z=np.subtract(q,a)
    v=np.array([-y,x,0])*w/2/hypot(x,y)
    face([a-v,q-v,q+v,a+v],c,l,e,two)

def wheel(x,y,z,r,w,c,n=20,l='brushed',e=0):
    for i in range(n):
        def p(j,u,v):
            return (x+u*cos(tau*j/n),y+u*sin(tau*j/n),z+v)
        for (u,v),(a,d) in zip([(r,-.088),(r,.088),(r-w,.088)],[(r,.088),(r-w,.088),(r-w,-.088)]):
            face([p(i,u,v),p(i+1,u,v),p(i+1,a,d),p(i,a,d)],c,l,e)

def diamond(x,y,z,w,h,c,e=0):
    face([(x,y-h,z),(x+w,y,z),(x,y+h,z),(x-w,y,z)],c,'paint',e)

def plinth(w,d,c,l='flagstone',round_=False):
    if round_:
        for r,y,h,t in [(11.92,-4,4.17,c),(11.57,.17,.21,trim),(11.23,.38,.22,c)]:
            if far and y>0: continue
            with b.collide(not far):
                turn([(r,y),(r,y+h if not far else .6)],t,l,16 if not far else 8,cap=True,ph=pi/8)
        box(0,-1.7,10.88,8,4.6,2.24,c,l,solid=True)
    else:
        box(0,-1.7,0,w*2+1,4.6,d*2+1,c,l,solid=True)
        box(0,-1.7,(12+d)/2,8,4.6,12-d,c,l,solid=True)
    if not far:
        for i in range(4):
            y=.15*(i+1)
            box(0,y/2,14.45-i*.7,8-.28*i,y,.70,c,l,.035)
            box(0,y-.055,14.807-i*.7,7.93-.28*i,.047,.04,accent,'brushed')
        # Smooth ramp over the visible treads, as in kit.stairs.
        save=b.cur
        b.cur={}
        with b.collide():
            face([(-3.56,.6,12),(-4,0,14.8),(4,0,14.8),(3.56,.6,12)],c)
        b.cur=save
        for s in S:
            box(3.73*s,.56,12.15,.78,1.12,1.65,trim,l,.08,solid=True)
            box(3.73*s,1.13,12.15,.9,.19,1.8,accent,l,.045)

def lantern(x,y,z,r=.4,c=honey,mark=False):
    if far:
        panel(x,y,z,2*r,2.6*r,c,e=.97)
        return
    with b.at((x,y,z),k=r):
        turn([(.56,-1.35),(1,-.72),(1,.74),(.56,1.31)],c,'paint',8,.98,True,True)
        turn([(.92,.97),(1.13,1.15),(.42,1.78),(.29,2.09)],trim,'brushed',8,cap=True)
        turn([(.19,-1.98),(.92,-1.23),(.88,-.98)],accent,'brushed',8,cap=True)
        with b.detail():
            for i in range(4):
                with b.at(r=(0,45+90*i,0)):
                    box(0,0,.99,.105,2.14,.12,trim)
        if mark: b.mark('warm',(0,0,.68))

def patharch(r,h,style):
    if style=='point':
        return [(r,0),(.94*r,h*.32),(.76*r,h*.55),(.45*r,h*.76),(0,h)]
    if style=='beam': return [(r,0),(.68*r,h*.76),(.39*r,h),(0,h)]
    return [(r*cos(a),h*sin(a)) for a in np.linspace(0,pi/2,7)]

def archtrim(x,y,z,r,h,style,w,d,c,l='paint'):
    p=patharch(r,h,style)
    q=patharch(r+w,h+w,style)
    for s in S:
        with b.at((x,y,z),k=(s,1,1)):
            for i in range(len(p)-1):
                b.extr([p[i],q[i],q[i+1],p[i+1]],d,l,c)

def window(x,y,z,w,h,style='round',c=honey,grid=False):
    rise=min(w*.78,h*.44)
    if far:
        panel(x,y+h*.47,z+.1,w,h*.94,c,e=.72)
        return
    with b.at((x,y+h-rise,z)):
        for rim,depth,t,em in [(.19,.07,trim,0),(0,.16,c,.68)]:
            p=patharch(w/2+rim,rise+rim,style)
            a=[(-w/2-rim,rise-h-rim),(w/2+rim,rise-h-rim)]+p+[(-u,v) for u,v in p[-2::-1]]
            face([(u,v,depth+.065) for u,v in a],t,e=em)
        box(0,rise-h-.16,.14,w+.75,.21,.62,accent,'brushed')
        with b.detail():
            for i in ([-1,0,1] if w>1.6 else [0]):
                panel(i*w*.266,-h*.5+rise-abs(i)*rise*.16,.238,.091,h-abs(i)*rise*.30,trim)
            for v in [0,(rise-h)*.82]:
                panel(0,v,.241,w,.092,trim)
            if grid:
                for i in range(3):
                    for j in range(4):
                        u=w/4;v=(h-rise)/3
                        for s in S:
                            strip(((j-2)*u,-i*v-(s>0)*v,.25),((j-1)*u,-i*v-(s<0)*v,.25),.059,trim)

def entrance(z,c,l,style):
    r=2.74
    rise=3.05 if style=='point' else 2.12
    spring=7.3-rise
    if far:
        for u,d,t in [(.56,.49,trim),(0,.56,'23192a')]:
            w=r+u
            h=rise+u
            pts=[(-w,.57),(w,.57),(w,spring),(.71*w,spring+h*.66),(0,spring+h),(-.71*w,spring+h*.66),(-w,spring)]
            face([(x,v,z+d) for x,v in pts],t)
        for s in S:panel(3.39*s,3.08,z+1.61,.84,1.05,light,e=.94)
        return
    for s in S:
        p=patharch(r,rise,style)
        with b.at((0,spring,z),k=(s,1,1)):
            for i,((a,h),(u,v)) in enumerate(zip(p,p[1:])):
                q=[(a,h),(a,rise+.01),(u,rise+.01)]
                if i<len(p)-2: q.append((u,v))
                b.extr(q,.799,l,c)
        box(s*3.04,(spring+.6)/2,z,.62,spring-.6,1.42,trim,l,.065,solid=True)
        box(s*3.08,spring-.12,z,.93,.35,1.68,accent,'brushed',.045)
        box(s*3.08,1.14,z,.88,1.12,1.65,trim,l,.08)
        box(s*3.04,(spring+1.4)/2,z+.724,.14,spring-1.4,.06,accent,'brushed')
        box(3.39*s,4.42,z+.93,.25,.2,1.67,trim,'brushed')
        rod((3.39*s,4.42,z+1.61),(3.39*s,3.82,z+1.61),.056,accent,'brushed')
        lantern(s*3.39,3.08,z+1.61,.417,light,True)
    archtrim(0,spring,z,r,rise,style,.54,1.38,trim,l)
    archtrim(0,spring,z+.71,r+.12,rise+.12,style,.105,.07,accent,'brushed')
    box(0,7.5,z+.67,.81,.96,.46,accent,'brushed',.065)
    diamond(0,7.49,z+.91,.29,.39,light,.67)
    b.colbox((0,6.62,z),(5.55,1.38,.81))

def hall(w,h,c,l,style='round',round_=False,grid=False):
    d=w if round_ else 10.35
    plinth(w,d,floor,'flagstone',round_)
    n=8 if round_ else 4
    for i in range(n):
        with b.at(r=(0,i*360/n,0)):
            a=w*tan(pi/8) if round_ else (d if i%2 else w)
            z=d if i%2==0 else w
            if i==0 and not far:
                for s in S:
                    box(s*(a+2.74)/2,(h+.6)/2,z,a-2.74,h-.6,.8,c,l,solid=True)
                box(0,(7.3+h)/2,z,5.48,h-7.3,.8,c,l,solid=True)
            elif far: panel(0,h/2,z+.4,2*a+.8,h,c,l)
            else: box(0,(h+.6)/2,z,a*2+(.32 if round_ else .76),h-.6,.8,c,l,solid=True)
            if i==0: entrance(z,c,l,style)
            if not far:
                for y,t,v in [(1,trim,.77),(1.46,accent,.13),(h-.48,trim,.78),(h-.99,accent,.16)]:
                    for s in S:
                        gap=3.2 if i==0 and y<7 else 0
                        box((a+gap+.18)*s/2,y,z,a-gap+.18,v,1.13,t,l)
            if i==0 and round_: continue
            for u in ([0] if round_ else ([-.67,.67] if not i else [-.67,0,.67])):
                x=u*a*(.743 if grid and i==0 else .8 if grid else 1)
                window(x,2.47,z+.4,2.2,4.36,style,light,grid)
                if not far:
                    with b.at((x,0,z-.4),(0,180,0)):
                        window(0,2.47,0,2.2,4.36,style,light,grid)
    if far:return
    if round_: turn([(d*1.083,h-.07),(d*1.085,h+.18)],trim,l,8,cap=True,ph=pi/8)
    else: box(0,h+.08,0,2*w+1,.32,2*d+1,trim,l)
    for s in S:
        for a in S:
            with b.at((s*4.9,0,a*4.72)):
                turn([(.87,.6),(.87,1.05),(.66,1.33),(.53,1.46),(.45,h-1.5),(.67,h-1.23),(.99,h-.65),(.99,h)],trim,l,8,cap=True,ph=pi/8)
                b.colbox((0,(h+.6)/2,0),(1.12,h-.6,1.12))
                for y,r in [(1.37,.72),(1.7,.59),(h-1.42,.65),(h-.85,.98)]:
                    turn([(r,y),(r,y+.16)],accent,'brushed',8,cap=True,ph=pi/8)
                for j in range(4):
                    with b.at(r=(0,j*90,0)):
                        beam((0,h-2.63,.25),(0,h-.24,2.51),.33,trim,l,d=.54)
                if a<0:
                    box(-.86*s,5.08,0,1.61,.14,.19,accent,'brushed')
                    rod((-1.5*s,4.2,0),(-1.5*s,5.08,0),.055,trim)
                    lantern(-1.5*s,3.54,0,.4,light,True)
        box(4.9*s,h-.24,0,.72,.63,17.55 if round_ else 20.6,accent,l)
        box(0,h-.47,4.72*s,17.4 if round_ else 2*w,.66,.78,trim,l)

def rug(r,t,c,round_=False):
    with b.at((0,.612,0),(-90,0,0)):
        n=16 if round_ else 8
        for rr,y,col in [(r,0,c),(r-.14,.004,t),(r-.31,.008,c),(r-.44,.012,t)]:
            face([(rr*cos(i*tau/n),rr*sin(i*tau/n),y) for i in range(n)],col,'fabric')
        for i in range(24):
            with b.at(r=(0,0,i*15)):
                diamond(0,r*.745,.018,.255,.41,c)

def palette(a,t,f,glow=honey):
    global accent,trim,floor,light
    accent,trim,floor,light=a,t,f,glow


def gable(w,d,y,h,t,wall,edge,l='rooftile',wl='plaster',lip=.54):
    b.extr([(-w,y),(w,y),(0,y+h)],2*d,wl,wall)
    for s in S:
        with b.at(k=(s,1,1)):
            with b.at((0,0,0)):
                b.extr([(-.09,y+h),(w+lip,y-h*lip/w),(w+lip+.1,y-h*lip/w+.49),(0,y+h+.67)],2*(d+lip),l,t)
            if not far:
                for a in S:
                    beam((0,y+h+.35,a*(d+lip)),(w+lip,y-h*lip/w+.15,a*(d+lip)),.4,edge,'planks',.52)
                box(w+lip,y-h*lip/w,0,.39,.46,2*d+lip*2,edge,'planks')

def pennants(a,q,n):
    def at(f):return np.array(a)+(np.subtract(q,a)*f)-[0,1.49*sin(pi*f),0]
    for i in range(n):
        u,v=at(i/n),at((i+1)/n)
        rod(u,v,.039,ink,n=4,cap=False)
        face([u+.08*(v-u),v-.08*(v-u),(u+v)*.5+[.16,-1.15,.24]],(red,gold,jade,'4184c4')[i%4],'fabric',two=True)

def clock():
    rod((0,0,-.1),(0,0,.34),3.43,ink,'brushed',n=12 if far else 32)
    rod((0,0,.34),(0,0,.38),3.05,cream,'paint',n=12 if far else 32,e=.64)
    if not far:
        wheel(0,0,.365,3.31,.24,gold,32)
        wheel(0,0,.39,2.26,.085,brass,32)
        for i in range(12):
            with b.at(r=(0,0,i*30)):
                diamond(0,2.64,.51,.14,.36,ink)
    for a,h in [(57,1.83),(-29,2.56)]:
        with b.at(r=(0,0,a)):
            strip((0,-.53,.54),(0,h,.54),.24,ink)
            diamond(0,h,.55,.28,.42,ink)
    if not far: rod((0,0,.49),(0,0,.73),.34,brass,'gold',n=10)

def down():
    palette('ffca76','774032','e2ae71')
    hall(10.6,9.9,'ffc275','castle')
    box(0,12.8,0,22.4,6,22,cream,'plaster')
    with b.at(r=(0,90,0)): gable(11,11.2,15.8,9.6,'b24532',cream,ink)
    for i in range(4):
        with b.at(r=(0,90*i,0)):
            z=11.2 if i%2 else 11
            for x in (-9,-5.45,5.45,9) if not i else (-9,-5.45,-1.8,1.8,5.45,9):
                if far: panel(x,13.2,z+.12,1.47,2.54,honey,e=.63)
                else:
                    panel(x,13.2,z+.05,1.74,2.44,ink)
                    for s in S:
                        panel(x+s*.386,13.2,z+.105,.65,2.17,honey,e=.72)
                    box(x,13.62,z+.16,1.66,.113,.16,ink)
                    for s in S:
                        strip((x+1.75*s,10.86,z+.08),(x+s*.53,12.01,z+.08),.25,ink,'planks')
            if not far:
                for y in [10.04,10.7,15.57]:
                    box(0,y,z,22.92,.43,.65,ink,'planks')
                for j in range(-3,4):
                    box(j*3.66,12.97,z+.11,.35,5.74,.43,ink,'planks')
                if i%2:
                    for j in range(-2,3):
                        h=9.6-abs(j)*3.07
                        box(j*3.52,15.8+h*.5,z,.36,h,.47,ink,'planks')
                    box(0,19,z,15,.43,.43,ink,'planks')
    with b.at((0,0,6.7)):
        box(0,21.66,0,8.67,24.28,8.7,'f7d693','castle')
        for i in range(4):
            with b.at(r=(0,i*90,0)):
                with b.at((0,29.15,4.35)): clock()
                if far:
                    for s in S:panel(s*4.01,23.15,4.54,.54,19.72,ink)
                if not far:
                    for s in S:
                        box(4.03*s,23,4.24,.54,20.82,.57,ink,'planks')
                        window(s*1.4,17,4.36,1.24,5.5)
                    for y in (15.66,24.38,33.15):
                        box(0,y,4.31,9.14,.54,.62,ink,'planks')
        box(0,33.88,0,10.26,.91,10.26,ink,'planks')
        box(0,34.28,0,10.39,.16,10.39,gold,'brushed')
        turn([(7.35,34.33),(4.9,36.34),(2.69,39.64)],'238682','slate',4,cap=True,ph=pi/4)
        turn([(2.35,39.19),(2.35,42.32)],ink,'planks',8,cap=True,ph=pi/8)
        for i in range(8):
            with b.at(r=(0,i*45,0)):
                panel(0,40.78,2.19,1.09,2.16,honey,e=.76)
        turn([(3.16,42.27),(2.05,43.72),(.24,50.68)],'268882','slate',8,cap=True)
        turn([(.14,49.8),(.66,50.57),(.13,51.29),(.06,53.39)],gold,'gold',6)
        face([(0,53.28,0),(3.54,52.75,.35),(0,51.46,0)],red,'fabric',two=True)
    if far:
        for j in range(4):
            with b.at(r=(0,j*90,0)):
                z=11.38 if j%2 else 11.19
                for k in range(-3,4):
                    panel(3.66*k,12.81,z,.45,5.6,ink)
                for y in [10.13,15.46]:panel(0,y,z+.01,22.54,.61,ink)
                for s in S:
                    if j==0:panel(s*4.61,6.79,11.29,1.47,3.33,'177975')
        for s in S:
            with b.at((s*7.63,0,8.4)):
                box(0,16.51,0,4.8,2.32,5,cream,'plaster')
                gable(2.39,2.51,17.64,3.96,'31858a',cream,ink,lip=.35)
                panel(0,17.4,2.64,1.4,2.85,honey,e=.7)
        for x in (-1.4,1.4):panel(x,19.7,11.18,1.28,5.42,honey,e=.69)
        for y in (10,15.63,24.37):box(0,y,11.12,22.6 if y<20 else 9,.67,.58,ink)
        box(-8.28,25,-1,1.74,9,1.7,'a84b37','brick')
        return
    for s in S:
        strip((s*.22,11.06,11.41),(s*3.33,15.34,11.41),.37,ink)
        strip((s*.22,15.34,11.42),(s*3.33,11.06,11.42),.37,ink)
    with b.at((0,13.25,11.51)):
        for a,c,z in [(1.57,ink,0),(1.37,gold,.06),(1.19,'177975',.12)]:diamond(0,0,z,a,a,c)
        for s in S:strip((0,-.7,.17),(s*.54,.39,.17),.14,cream)
    # A pair of wing dormers and a nesting platform on the chimney.
    for s in S:
        with b.at((s*7.63,0,8.4)):
            box(0,16.51,0,4.8,2.32,5,cream,'plaster')
            gable(2.39,2.51,17.64,3.96,'31858a',cream,ink,lip=.35)
            window(0,16.19,2.54,1.39,2.61)
        pennants((s*3.9,12.18,11.46),(s*11,10.81,11.55),7)
    pennants((-4,10.62,11.59),(4,10.62,11.59),9)
    with b.at((-8.28,0,-1)):
        box(0,25,0,1.54,8,1.58,'a84b37','brick')
        box(0,28.88,0,2.17,.56,2.17,ink,'castle')
        turn([(1,29),(1.84,29.49),(1.68,29.88)],oak,'thatch',10,cap=True)
        for i in range(16):
            with b.at(r=(0,22.5*i,0)):
                rod((-1.36,29.29,1.48),(1.22,29.77+.24*(i%2),1.55),.098,oak if i%2 else trim,n=4,cap=False)
        for s in S: rod((s*.16,29.7,0),(s*.16,30.93,0),.06,red)
        b.rock((0,30.97,0),(.73,.44,.49),'feather',cream,1,.03)
        rod((.39,31,0),(.68,32.05,0),.164,cream,'feather')
        b.rock((.68,32.09,0),(.28,.28,.26),'feather',cream,1,.03)
        rod((.84,32.07,.02),(1.57,31.93,.16),.124,red,'paint',.014)
    # Guild colours hang between buttresses. Their forked ends pick up the two pans.
    for j in range(4):
        with b.at(r=(0,90*j,0)):
            for s in S:
                z=10.94 if not j%2 else 11.2
                box(s*10.27,5.31,z,.89,9.48,.82,'d68e52','castle',.076)
                for y in (1.33,8.86):box(s*10.27,y,z,1.08,.39,1.02,cream,'castle')
                with b.at((s*4.57,0,z+.27)):
                    box(0,8.45,0,1.92,.15,.19,gold,'brushed')
                    for a in S:
                        with b.at(k=(a,1,1)):
                            face([(0,8.38,0),(0,5.42,.14),(.7,4.61,.29),(.7,8.38,0)],'177975','fabric')
                    diamond(0,6.92,.24,.52,.86,gold)
                    diamond(0,6.92,.25,.27,.56,red)
    rug(4,'882934',gold)
    # The guild's suspended balance
    turn([(2,.64),(2,.91),(1.44,1.26),(.53,1.48),(.25,5.92),(.62,6.37),(.09,7.3)],brass,'brushed',10,cap=True)
    b.colbox((0,1.02,0),(3.22,.86,3.22))
    wheel(0,5.93,.34,.7,.18,ink,12)
    rod((0,5.93,.26),(0,5.93,.59),.32,jade,'brushed',n=8,e=.41)
    for s in S:
        beam((s*.25,5.27,0),(s*2.58,5.92,0),.152,ink)
    beam((-3,5.96,0),(3,5.96,0),.29,gold,'brushed',be=.055)
    for s in S:
        with b.at((s*2.53,0,0)):
            turn([(.16,2.61),(1.09,3.12),(1.13,3.31),(.04,3.17)],gold,'brushed',12,cap=True)
            for i in range(3):
                with b.at(r=(0,120*i,0)):
                    rod((0,5.96,0),(0,3.19,1.02),.043,gold,'brushed',n=4)

def dragon(k):
    with b.at(k=k):
        p=[(-1.86,-.47),(-.4,-.05),(.5,1.52),(.35,2.36),(1.14,1.67),(2.09,1.41),(1.95,.95),(.95,.94),(.63,.08),(-.64,-.81)]
        for f in [(0,1,8,9),(1,2,7,8),(2,3,4,7),(4,5,6,7)]:
            b.extr([p[j] for j in f],.59,'planks',oak)
        if far:return
        for a in S:
            rod((.88,1.41,.29*a),(.88,1.41,.39*a),.163,honey,'gold',n=6,e=.85)
            with b.at(k=(1,1,a)):
                for i in range(3):
                    strip((-.58+i*.32,-.29+i*.37,.31),(-.1+i*.32,-.24+i*.37,.31),.12,gold)

def north():
    palette('ffa954','683533','b78360','ff993d')
    hall(9.7,9.64,'b16b46','planks','beam')
    for j,(w,d,y,r) in enumerate([(11.46,9.89,9.68,8.6),(9.09,9.24,16,8.07),(6.88,7.24,22.48,7.62),(4.94,5.24,28.57,7.44),(3.03,3.48,34.98,8.96)]):
        with b.at(r=(0,90*(j%2),0)):
            if j:box(0,y-1.42,0,1.67*w,3.28,d*1.87,'9b4c32','planks')
            gable(w,d,y,r,'24485b','994929',oak,'shingle','planks')
            for s in S:
                with b.at(r=(0,90*s,0)):
                    with b.at((d+.24,y+r+.57,0)): dragon(1.15 if j==4 else .87)
                    if not far:
                        box(0,y+r+.46,0,d*2+.72,.44,.49,oak,'planks')
                with b.at(r=(0,90+90*s,0)):
                    for i in (-1,0,1):
                        x=i*w*.31
                        panel(x,y+1.53,d+.15,w*.126,2.2,light,e=.69)
                        if not far:
                            for a in S:box(x+w*.08*a,y+1.74,d+.12,.19,3.16,.33,ink,'planks')
                    if far:
                        for a in S:strip((a*(w+.27),y+.12,d+.64),(0,y+r+.46,d+.64),.51,oak)
                        panel(0,y+.21,d+.63,2*w,.5,oak)
                    if not far:
                        box(0,y+.12,d+.32,2*w+.57,.49,.48,oak,'planks')
                        for a in S:
                            beam((a*(w+.28),y+.12,d+.46),(0,y+r+.42,d+.46),.17,gold)
                            beam((a*w*.63,y+.16,d+.18),(0,y+r*.71,d+.18),.31,ink)
                            with b.at((a*(w-.42),y+.28,d+.28),k=(a,1,1)):dragon(.69)
    if far:
        for x in (-8.86,-4.37,4.37,8.86):panel(x,4.9,11.08,.71,9.31,trim)
        return
    for j in (1,2,3):
        with b.at(r=(0,90*j,0)):
            for a in S:
                with b.at((a*3.24,4.57,9.23 if j%2 else 9.88),(0,180,0)):
                    for y,t in [(-1.13,red),(1.13,'287784')]:
                        rod((0,y,0),(0,y,.23),1,t,'planks',n=8)
                        wheel(0,y,.26,1,.115,accent,8)
                        rod((0,y,.24),(0,y,.51),.29,iron,'brushed',.15,8)
    for s in S:
        # Painted notches in the two uprights
        for x in [4.37,8.86]:
            for i in range(5):
                diamond(s*x,2.68+.91*i,11.226,.28,.437,gold)
                diamond(s*x,2.68+.91*i,11.239,.154,.31,ink)
        for a in S:
            with b.at((s*7.03,8.26,10.93),(0,90+90*a,0)):
                if a<0:
                    rod((0,0,-.38),(0,0,.09),.87,'1f696b','planks',n=10)
                    wheel(0,0,.13,.94,.17,oak,10)
                    rod((0,0,.11),(0,0,.4),.29,gold,'brushed',.21,6)
        for x in [4.37,8.86]:
            box(s*x,4.9,10.83,.67,9.31,.77,trim,'planks',.076)
            for y in (1.93,6.93,7.72):box(s*x,y,10.86,.83,.21,.83,accent,'brushed')
        for a in S:
            with b.at((s*3.5,0,a*3.6)):
                box(0,1.02,0,3.3,.27,.87,oak,'planks',.05,solid=True)
                for u in S:box(1.29*u,.79,0,.35,.42,.73,ink,'planks')
    turn([(2.71,.61),(2.71,.95),(2.43,1.43),(2.04,1.44)],iron,'basalt',14)
    turn([(1.99,.88),(1.99,1.06)],'ff5920','paint',12,1,True)
    b.colbox((0,1,0),(4.32,.81,4.32))
    for i in range(10):
        with b.at(r=(0,36*i,0)):
            rod((0,1.14,1.76),(0,2.54,-.56),.21,ink,'bark',n=6)
            b.loft([((0,1.12,1),.61,.56),((0,1.97,.79),.35,.38),((.41,2.8+i%4*.53,.34),.016,.016)],'paint','ff8822' if i%2 else 'ffcf59',5,False,emit=1.33)
    for i in range(3):
        with b.at(r=(0,60+120*i,0)): rod((0,1,2.55),(0,6.3,0),.098,iron,'brushed')
    turn([(.19,3.89),(.87,4.28),(.96,4.91),(.74,5.17)],iron,'brushed',12,cap=True)
    rod((0,5,0),(0,6.38,0),.092,iron,'brushed')
    turn([(.97,4.87),(.97,5.06)],brass,'brushed',12)


def sand():
    clay='ffddaa';sea='137d8e';aqua='1abdb6'
    palette(gold,'17697a','f7cfa4','ffce80')
    hall(10.5,12,clay,'marble','point',grid=True)
    box(0,12.37,0,22.45,1.08,22.44,sea,'tile')
    box(0,13,0,22.71,.29,22.66,gold,'brushed')
    for s in S:
        for a in S:
            if not far:b.colbox((s*9.06,6,a*9.05),(4.34,12,4.33))
    turn([(9,13),(9,21)],clay,'marble',12,cap=True,ph=pi/12)
    for j in range(12):
        with b.at(r=(0,30*j,0)):
            if not far:
                archtrim(0,17.12,8.76,1.16,2,'point',.26,.31,sea,'tile')
                for s in S:box(s*1.29,15.76,8.78,.26,2.76,.31,sea,'tile')
            panel(0,15.86,8.75,2.29,2.56,honey,e=.68)
            face([(-1.14,17.14,8.75),(1.14,17.14,8.75),(0,19.12,8.75)],honey,e=.68)
    turn([(9.04,19.9),(9.56,20.68),(9.51,21.54)],sea,'tile',12,cap=True,ph=pi/12)
    turn([(9.58,21.33),(9.58,21.73)],gold,'brushed',12,ph=pi/12)
    dome=[(8.86,21.52),(10.04,23.56),(10.67,26.66),(10.31,29.98),(8.89,32.71),(6.56,34.96),(3.42,36.64),(1.26,38),(.37,39.6)]
    turn(dome,aqua,'tile',12 if far else 36,smooth=True)
    if not far:
        for i in range(18):
            with b.at(r=(0,i*20,0)):
                for (r,y),(u,h) in zip(dome,dome[1:]):
                    face([(-.107,y,r+.046),(.107,y,r+.046),(.107,h,u+.046),(-.107,h,u+.046)],gold,'brushed')
                diamond(0,26.68,10.7,.61,1.49,sea)
    turn([(1.38,38),(.47,39.6),(1.18,40.35),(.26,41.4),(.04,44.72)],gold,'brushed',8,cap=True)
    for s in S:
        for a in S:
            h=26.33 if a<0 else 19.54
            with b.at((s*9.06,0,a*9.05)):
                box(0,h*.5,0,4.34,h,4.33,clay,'plaster',.17)
                box(0,h,0,4.84,1,4.84,sea,'tile')
                box(0,h+5.44,0,4.93,.72,4.93,clay,'marble')
                box(0,h+2.87,0,4.26,4.76,4.26,navy)
                for j in range(4):
                    with b.at(r=(0,j*90,0)):
                        if far:
                            for u in (-1.86,-.65,.65,1.86):panel(u,h+2.92,2.16,.41,4.88,clay)
                            if j in (0,1,3):
                                for v in [4.15,11.7]:panel(0,v,2.2,1.18,4.3,sea)
                        else:
                            for u in (-1.96,-.65,.65,1.96):
                                box(u,h+2.88,2.14,.39,4.74,.46,clay,'marble')
                            box(0,h+5.02,2.33,4.9,.32,.33,gold,'brushed')
                            if j in (0,1,3):
                                for v in [2,9.55]:
                                    panel(0,v+2.15,2.184,1.24,4.31,sea,'tile')
                                    diamond(0,v+2.19,2.19,.51,1.68,gold)
    if far:
        for j in range(4):
            with b.at(r=(0,90*j,0)):panel(0,9.86,11,14.05,1.18,sea)
        return
    for j in range(4):
        with b.at(r=(0,90*j,0)):
            d=10.96 if j%2 else 10.79
            box(0,9.86,d,14.05,1.18,.28,sea,'tile')
            for k in range(-7,8):
                diamond(k*.9,9.86,d+.16,.4,.49,gold)
                diamond(k*.9,9.86,d+.17,.22,.31,aqua)
            for s in S:
                box(6.76*s,6.12,d,.54,11.64,.51,sea,'tile')
    # Reading niches and a mirror of the dome
    for a in S:
        for s in S:
            with b.at((a*9.92,0,s*3.12),(0,-90*a,0)):
                box(0,3.4,.31,3.69,4.83,.66,ink,'planks')
                for j in range(6):
                    box(0,1.3+j*.83,.74,3.81,.13,.89,oak,'planks')
                    if j==5:continue
                    for k in range(12):
                        v=b.r.uniform(.43,.74)
                        panel(-1.54+.28*k,1.36+j*.83+v/2,.94,.254,v,b.r.choice([red,sea,cream,jade,brass]),'leather')
                b.colbox((0,3.4,.52),(3.79,4.83,1.08))
    turn([(3.82,.61),(3.91,.82),(3.88,1.21),(3.49,1.22)],sea,'tile',16)
    turn([(3.914,.83),(3.914,.95)],gold,'brushed',16)
    turn([(3.58,1.14),(3.58,1.189)],'18a9be','glassdark',16,.39,True)
    b.colbox((0,.92,0),(6.49,.61,6.49))
    for i in range(12):
        with b.at(r=(0,i*30,0)):
            for j in range(3):
                x,z=.24*j,1.57+.41*j
                face([(x-.19,1.204,z),(x,1.204,z+.051),(x+.43,1.204,z),(x+.19,1.204,z-.06)],'a2fcff',e=.94)
    for s in S:
        with b.at((s*2.43,1.19,-.6)):
            turn([(.19,.01),(.65,.097)],jade,'paint',9,cap=True)
            for i in range(7):
                with b.at(r=(0,i*360/7,0)):
                    face([(-.19,.12,.09),(0,.47,.48),(.19,.12,.09)],'ff9aba',e=.57,two=True)

def swept(y,w,top,h,j):
    # Eight channels curve up at the eaves.
    n=8
    def p(i,r,v,k):
        return (sin(tau*i/n)*r,y+v+k*(i%2),cos(tau*i/n)*r)
    for i in range(n):
        row=[(w*.86,0,0),(w,.31,1.34),(w*.794,.89,.38),(top,h,0)]
        for k,(a,q) in enumerate(zip(row,row[1:])):
            face([p(i,*a),p(i+1,*a),p(i+1,*q),p(i,*q)],gold if k==0 else '224255','brushed' if k==0 else 'slate',two=not far)
        if not far:
            if i%2:
                for a,q in zip(row[1:],row[2:]):rod(p(i,*a),p(i,*q),.116,brass,'brushed',n=3,cap=False)
                rod(p(i,w,.98,0),p(i,w+.25,1.91,0),.185,gold,'brushed',.019,5)
            x,v,z=p(i,w*.955,.25,.57)
            rod((x,v,z),(x,v-.81,z),.079,ink,n=3,cap=False)
            with b.at((x,v-1.07,z),r=(0,45*i,0)):
                turn([(.055,-.61),(.48,-.34),(.48,.28),(.065,.63)],'ff6929' if i%2 else honey,'paint',5,.93,False,True)
                turn([(.084,-.94),(.23,-.53)],gold,'brushed',4)
        else:
            with b.at(r=(0,45*i,0)):panel(0,y-.81+.59*(i%2),w*.955,1,1.25,'ff792c',e=.93)
    if not far:turn([(w*.858,y),(w*.865,y+.12)],ink,'planks',n,cap=True)
    else:face([p(i,w*.862,0,0) for i in reversed(range(n))],ink)

def lamp():
    palette(gold,'9d281e','dbaa83','ffd075')
    hall(9,9.45,'ffe5c2','plaster','beam',True)
    for j in range(9):
        y=9.44+j*4.56
        w=11.83-j*.835
        top=w*.61
        if j:
            prev=(w+.835)*.61
            turn([(prev+.05,y-2.53),(prev+.05,y)],red,'paint',8)
            for i in range(8):
                with b.at(r=(0,i*45+22.5,0)):
                    panel(0,y-1.27,prev*.924+.07,.52*prev,1.65,'ffce84',e=.67)
                    if not far:
                        panel(0,y-1.27,prev*.924+.1,.14,1.75,trim)
        swept(y,w,top if j<8 else .51,2.3 if j<8 else 4.24,j)
    turn([(.63,49.87),(.14,54.89)],gold,'brushed',6,cap=True)
    if far:
        for i in range(8):
            with b.at(r=(0,i*45,0)):
                panel(0,8.87,9.52,7.9,1.17,trim)
                panel(0,1,9.52,7.9,.72,trim)
                if i:
                    for s in S:panel(s*2.36,4.92,9.54,.9,5.58,trim)
        return
    for y in (50.53,51.29,52.06,52.84):turn([(1.01,y),(.22,y+.45)],brass,'brushed',8,cap=True)
    for j in range(8):
        with b.at(r=(0,j*45+22.5,0)):
            box(0,4.8,9.83,.51,8.53,.55,trim,'planks')
            box(0,7.91,9.92,.86,.37,.68,gold,'brushed')
    rug(4.82,red,gold,True)
    for i in range(8):
        with b.at(r=(0,i*45,0)):
            box(0,8.32,8.94,7.54,.33,1.26,trim,'planks')
            if i:
                for s in S:
                    face([(s*1.93,2.16,9.45),(s*2.86,2.16,9.45),(s*2.86,7.48,9.45),(s*1.93,7.48,9.45)][::s],trim,'planks')
                    for k in range(4):
                        diamond(s*2.4,2.84+1.28*k,9.47,.39,.61,gold)
    turn([(.85,.6),(.74,1.45),(.53,1.78),(.53,9.52)],trim,'planks',10,cap=True)
    b.colbox((0,5,0),(1.19,9,1.19))
    for j in range(40):
        y=.6+.174*min(j+1,36)
        with b.at(r=(0,12*j-23,0)):
            p=[(r*sin(a),r*cos(a)) for a,r in [(-.106,.48),(-.106,3.54),(.106,3.54),(.106,.48)]]
            b.prism(p,y-.182,y,'planks',oak)
            # Continuous climbing surface, one collision strip per tread.
            save=b.cur
            b.cur={}
            with b.collide():
                v=.174 if j<36 else 0
                face([(x,y-v*(k<2),z) for k,(x,z) in enumerate(p)],oak,two=True)
                if j>0:
                    x0,z0=p[1];x1,z1=p[2]
                    face([(x0,y-v,z0),(x1,y,z1),(x1,y+1,z1),(x0,y+1-v,z0)],oak,two=True)
            b.cur=save
            if j%3==0:rod((0,y,3.42),(0,y+1.09,3.42),.082,trim,n=4)
            if j<39:beam((0,y+1.04,3.42),(.711,y+1.04+.174*(j<35),3.35),.118,gold)
            if j==39:
                box(0,y+1.04,2, .14,.14,2.91,gold,'brushed')
                b.colbox((0,y+.52,2),(.14,1.04,2.91))

def cog(x,y,z,r,n):
    with b.at((x,y,z),k=r):
        wheel(0,0,0,.91,.182,brass,n*2)
        for i in range(n):
            with b.at(r=(0,0,i*360/n)):
                box(0,.942,0,2.68/n,.24,.176,brass,'brushed')
        for i in range(3):
            with b.at(r=(0,0,i*60)):
                box(0,0,0,.142,1.61,.129,brass,'brushed')
        rod((0,0,-.42),(0,0,.16),.29,iron,'brushed',n=8)
        rod((0,0,.16),(0,0,.22),.16,gold,'gold',n=6)

def kiln():
    slag='524859';copper='cb6634';hot='ff681a'
    palette(brass,iron,'908486','ff9030')
    hall(10.7,11.04,'9e5144','brick','beam')
    box(0,12,0,22.53,2.61,22.47,slag,'clinker')
    box(0,13.18,0,23.29,.62,23.27,brass,'brushed')
    box(0,14.95,0,21.53,3.04,21.51,'87443b','brick')
    for j in range(4):
        with b.at(r=(0,j*90,0)):
            for i in range(-4,5):panel(i*2.24,14.95,10.81,1.47,2.05,hot,e=.72)
            if far:
                for x in (-9.36,-4.23,4.23,9.36):panel(x,5.44,11.18,.86,10.51,slag)
                panel(0,16.48,10.98,22.32,.6,iron)
            if not far:
                box(0,16.48,10.64,22.39,.46,1.01,iron,'brushed')
                for x in (-9.36,-4.23,4.23,9.36):
                    box(x,5.6,10.74,.82,10.98,.92,slag,'clinker')
                    for y in (1.53,7.2,9.56):
                        box(x,y,10.84,1.13,.47,1.14,copper,'brushed')
                cog(-2.18,10.27,11.39,2.54,16)
                cog(2.04,10,11.4,1.83,12)
    with b.at((-3.4,0,-2)):
        turn([(8.13,16.42),(8.1,19.74),(6.32,23.24),(4.34,43),(5.05,48.7)],'a35643','brick',12,ph=pi/12)
        for r,y in [(8.31,19.33),(6.8,23.74),(6.23,31.17),(5.13,41.83)]:
            turn([(r,y),(r,y+.87)],iron,'brushed',12,cap=True,ph=pi/12)
            if not far:turn([(r+.056,y+.24),(r+.056,y+.47)],brass,'brushed',12,ph=pi/12)
        turn([(5.03,46.86),(5.79,47.81),(5.79,50.04),(4.32,50.04)],slag,'clinker',12)
        turn([(5.82,48.12),(5.82,48.65)],hot,'paint',12,1.08)
        for i in range(12):
            with b.at(r=(0,i*30,0)):
                panel(0,44.85,5.083,1.13,3.31,hot,e=.92)
                if not far:
                    beam((0,42.27,4.49),(0,47.88,5.37),.66,iron,'brushed')
                    box(0,49.95,5.22,1.63,1.51,1.44,copper,'brushed',.1)
                    beam((0,23.84,6.19),(0,41.87,4.23),.44,slag,'brushed')
        if not far:
            for y,r in ((31.12,6.7),(41.62,5.75)):
                turn([(r,y),(r,y+.38)],copper,'brushed',16,cap=True)
                turn([(r,y+1.36),(r,y+1.49)],brass,'brushed',16)
                for i in range(16):
                    with b.at(r=(0,22.5*i,0)):box(0,y+.86,r,.149,1.31,.149,iron)
    if far:
        for x,y,r in [(-2.18,10.27,2.54),(2.04,10,1.83)]:
            for i in range(10):
                with b.at((x,y,11.61),(0,0,i*36)):
                    face([(-.31*r,.954*r,0),(-.21*r,.646*r,0),(.21*r,.646*r,0),(.31*r,.954*r,0)],brass)
                    if i%2==0:panel(0,.32*r,0,.21*r,.76*r,brass)
    # Casting sample hung in the side frame
    with b.at((7.09,0,5.63)):
        for s in S:box(3.32*s,22.45,0,.92,12.45,1.47,iron,'brushed')
        box(0,28.85,0,8.37,1.16,2.13,copper,'brushed')
        rod((0,24,0),(0,28.51,0),.49,iron,'brushed')
        if not far:
            for v,r in [(20.21,3.09),(21.47,2.27),(24.29,1.94)]:
                turn([(r,v),(r,v+.191)],iron,'brushed',12)
            for s in S:beam((s*3.28,25.48,0),(s*1.29,28.52,0),.43,iron,'brushed')
        turn([(3.06,19.62),(3.12,20.05),(2.25,20.98),(1.77,24.69),(.86,25.91),(.18,26.1)],brass,'brushed',12,cap=True,smooth=True)
        turn([(.22,18.47),(.72,18.97),(.43,19.81)],iron,'brushed',6,cap=True)
    for s in S:
        with b.at((8.41,0,-3.1+s*3.67)):
            h=32+4*s
            turn([(2.21,16.49),(1.53,h)],copper,'brushed',8,cap=True)
            turn([(1.8,h-.86),(1.8,h+.67)],iron,'brushed',8,cap=True)
    if far:return
    with b.at((0,.37,0),k=(.92,.38,.92)): ladle(hot,slag)

def ladle(hot,slag):
    turn([(2.71,.6),(2.96,1.33),(2.15,1.62),(2.75,4.36),(2.95,4.46),(2.95,4.95),(2.51,4.96)],iron,'clinker',14)
    turn([(2.58,4.73),(2.58,4.925)],'ffba42','paint',14,1.68,True)
    for y,r in [(1.16,2.92),(3.5,2.69),(4.39,2.96)]:turn([(r,y),(r,y+.23)],brass,'brushed',14)
    for i in range(14):
        with b.at(r=(0,360*i/14,0)):
            face([(-.1,1.55,2.25),(.1,1.55,2.25),(.26,4.49,2.76),(-.26,4.49,2.76)],hot,e=.91)
    for i in range(9):
        with b.at(r=(0,40*i,0)):
            y=5.1+(i*7%5)*.49
            turn_r=.57+i*.17
            with b.at((0,y,turn_r)):
                turn([(.089,0),(.148,.26),(.036,.87)],'ffba36','paint',4,1.42,True)
    for s in S:
        rod((s*2.36,3.18,0),(s*3.81,3.18,0),.42,brass,'brushed',n=10)
        box(s*3.31,2,0,.69,2.84,1.16,slag,'brushed',.09,solid=True)
    b.colbox((0,2.71,0),(4.47,4.21,4.47))

def shard(x,y,z,k,tilt,t=mint):
    with b.at((x,y,z),(0,0,tilt),k=k):
        turn([(.26,0),(.48,2.39),(.04,3.62)],t,'paint',5 if far else 7,.63,True)
        if not far:
            face([(-.32,2.26,.34),(.02,2.45,.477),(.02,3.49,.087)],'f0ffff',e=.86,two=True)

def parasol(r,y,h,c,main):
    n=(14 if main else 7) if far else (32 if main else 10)
    prof=[(.23,-.2),(.71,-.21),(.94,-.112),(1,.05),(.95,.34),(.81,.63),(.51,.89),(.21,.99),(.009,1)]
    with b.at((0,y,0),k=(r,h,r)):
        if far:
            turn([prof[0],prof[3]],'ff9ab8','fabric',n,.38,smooth=True)
            turn([prof[j] for j in ((3,5,6,8) if main else (3,6,8))],c,'fabric',n,smooth=True)
            return
        turn(prof[:4],'ff9ab8','fabric',n,.38,smooth=True)
        turn(prof[3:],c,'fabric',n,smooth=True)
        turn([(1.003,.044),(.994,.143)],'ff9fc7','fabric',n,.31,smooth=True)
        for i in range(n):
            with b.at(r=(0,i*360/n,0)):
                face([(-.011,-.196,.244),(.011,-.196,.244),(.052,-.205,.73),(0,-.279,.83)],'ffd7b6',e=.42,two=True)
                if main:
                    v=.26+.61*((13*i)%31)/31
                    u=np.interp(v,[y for x,y in prof[3:]],[x for x,y in prof[3:]])
                    with b.at((0,v,u-.012),k=.045+.082*(i%3==0)):
                        b.rock((0,0,0),(1,.84,.63),'paint',cream if i%3 else mint,1,.08,.99,0,emit=.52)

def glow():
    plum='70406e';blush='c13279';stem='ebc9ed'
    palette('ffbb8d',plum,'c0a2c9','ffb990')
    hall(8.62,10.6,stem,'plaster','round',True)
    trunk=[(10.28,9.12),(9.93,10.91),(8.15,13.51),(6.46,17.1),(5.21,24.68),(5.42,30.04),(7.52,36.08)]
    turn(trunk,stem,'plaster',10 if far else 24,smooth=True,cap=False)
    parasol(11.89,36.17,10.81,blush,True)
    if far:
        for j in range(12):
            with b.at(r=(0,30*j,0)):
                diamond(0,38.75,11.29,.78,.72,mint,.59)
                diamond(0,33.29-j%3,10.1,.41,.81,mint,.72)
    for i,(a,y,r,t) in enumerate([(77,12.5,4.29,blush),(-61,15.4,4.6,'ac589d'),(177,16.6,3.75,blush),(13,21.03,3.71,blush),(117,23.76,4.47,'b95694'),(-83,26.42,5.41,blush),(45,30.23,4.28,'9e4e92')]):
        u=np.interp(y,[h for w,h in trunk],[w for w,h in trunk])
        with b.at(r=(0,a,0)):
            with b.at((0,0,u-.72)):
                parasol(r,y,r*.51,t,False)
                if not far:
                    for j in range(-2,3):
                        with b.at(r=(0,33*j,0)):
                            rod((0,y+r*.067,r*.911),(0,y+1.45,r*.911),.083,plum,n=4,cap=False)
                            if j<2:beam((0,y+1.27,r*.911),(.496*r,y+1.27,.765*r),.13,gold)
            if i<6:
                panel(0,y+2.11,u+.06,1.41,2.61,mint,e=.74)
                if not far:
                    wheel(0,y+2.36,u+.16,1.41,.21,plum,10)
                    for s in S:strip((s*.81,y+1.46,u+.28),(-s*.81,y+3.17,u+.28),.13,plum)
    for i in range(8):
        with b.at(r=(0,22.5+i*45,0)):
            if not far:
                b.loft([((0,.51,10.34),1.49,1.21),((0,2.62,9.54),1.04,1.13),((0,7.49,9.44),.71,.89),((0,13.17,7.94),.56,.64),((.7,18.73,5.34),.21,.21)],'bark','cc96c2',7)
                b.colbox((0,2.82,9.62),(1.69,4.46,1.89))
            shard(0,.57,10.53,1.47 if i%2 else 1.14,12*(-1)**i)
            if not far:shard(-.81,.58,10.18,.83,24,'a297fa')
    if far:return
    turn([(10.23,9.08),(10.34,9.32),(10.19,9.66)],plum,'fabric',24)
    for i in range(16):
        with b.at(r=(0,22.5*i,0)):
            u=10.21
            diamond(0,9.27,10.35,.25,.27,mint,.72)
            for x,h in [(-.36,10.39),(.13,10.81),(.64,11.19)]:
                diamond(x,h,10.2-(h-9.6)*.19,.107,.19,'fd99fa',.67)
            v=32.83-i%5*.85
            rod((0,34.8,u),(0,v,u),.055,plum,n=4)
            turn_colour=mint if i%2 else 'ffa2df'
            with b.at((0,v,u)):turn([(.027,-.8),(.38,-.22),(.26,.33),(.064,.52)],turn_colour,'paint',5,.78,True)
    rug(4.44,'593069','ffc995',True)
    turn([(2.72,.65),(2.48,1.17),(1.97,1.52)],plum,'mossrock',12,cap=True)
    shard(0,1.26,0,1.84,-5)
    b.colbox((0,1.09,0),(4.26,1,4.26))
    for i in range(8):
        with b.at(r=(0,i*45,0)):
            shard(.17,1.19,1.21,.69+.33*(i%3),-22,'74dbff' if i%2 else 'b49afa')
            with b.at((0,0,2.24),k=.29):
                rod((0,1.97,0),(0,5,0),.51,stem,'plaster')
                turn([(.35,4.77),(1.71,5.16),(.93,6.04),(.06,6.27)],blush,'fabric',7,.24,True,True)

def standard(x,z,h):
    with b.at((x,0,z)):
        rod((0,.56,0),(0,h,0),.211,oak,'planks',.113,5)
        turn([(.18,h-.21),(.58,h+.46),(.21,h+1.16),(.08,h+2.61)],gold,'brushed',6)
        if far:
            face([(-.81,h-.42,0),(0,h-.34,0),(.87,h-4.81,0),(-.78,h-3.88,0)],ink,'fur',two=True)
            return
        b.colbox((0,3.4,0),(.49,6,.49))
        for i in range(3):
            y=h-1.13-4.26*i
            turn([(.35,y-.24),(.62,y+.31),(.59,y+.74)],gold,'brushed',7,cap=True)
            for j in range(5):
                with b.at(r=(0,j*72,0)):
                    b.loft([((.37,y-3.68,.92),.037,.03),((0,y-1.92,.79),.46,.33),((0,y+.09,.24),.23,.19)],'fur',cream if i==1 else ink,5,False)

def steppe():
    sky='2866af';felt='fff1cc'
    palette('ffb733','863534','d48e57','ffbd5a')
    hall(9.45,10.63,felt,'fabric','beam',True)
    n=16
    # Tensioned canvas cut into gores around the high smoke hole
    prof=[(11.85,10.28),(11.26,11.74),(7.61,15.83),(5.37,20.04),(4.1,24.56),(3.21,29.91),(2.99,32.38)]
    turn(prof,felt,'fabric',12 if far else n)
    for y,r,w,c in [(9.36,10.87,.71,sky),(10.03,11.81,.49,red),(10.58,11.82,.31,gold),(15.61,8.07,.68,sky),(24.12,4.42,.51,red),(31.4,3.21,1.26,sky)]:
        turn([(r,y),(r,y+w)],c,'fabric',10 if far else n)
    turn([(3.51,32.37),(3.59,32.82),(.76,34.16),(.25,37.19)],gold,'brushed',12,cap=True)
    for i in range(n):
        with b.at(r=(0,i*22.5,0)):
            if not far:
                for (u,v),(q,h) in zip(prof,prof[1:]):
                    face([(-.118,v,u+.044),(.118,v,u+.044),(.118,h,q+.044),(-.118,h,q+.044)],red,'fabric')
                diamond(0,11.82,11.27,.65,1.23,sky)
            if i in (0,1,15):continue
            t=red if i%3 else sky
            rod((0,.3,10.71),(0,13.71,10.71),.13,oak,n=4,cap=not far)
            face([(-1.19,12.63,11.89),(-.92,7.88,11.83),(0,6.86,11.86),(.92,7.88,11.83),(1.19,12.63,11.89)],t,'fabric',two=True)
            if not far:
                beam((-1.48,12.74,11.86),(1.48,12.74,11.86),.19,gold)
                beam((0,12.75,10.67),(0,12.75,11.88),.18,oak)
                diamond(0,10.25,11.9,.71,1.42,gold)
                diamond(0,10.25,11.92,.45,.96,t)
                diamond(0,10.25,11.95,.26,.58,cream)
                panel(0,8.21,11.91,1.89,.18,gold)
    for s in S:
        standard(s*6.74,8.23,23.56)
        standard(s*10.26,3.66,18.66)
    with b.at((0,38.58,0)):
        wheel(0,0,0,3.24,.51,gold,16 if far else 32)
        rod((0,0,-.29),(0,0,.27),1.42,gold,'brushed',n=12,e=.54)
        for j in range(12):
            with b.at(r=(0,0,j*30)):
                b.extr([(-.59,3.11),(.59,3.11),(0,4.86 if j%2==0 else 4.17)],.19,'brushed',gold,emit=.31)
                if j%2==0:box(0,2,0,.23,2.22,.24,gold,'brushed')
    if far:return
    for i in range(8):
        with b.at(r=(0,45*i,0)):
            for s in S:
                if i:
                    for j in range(3):
                        x=s*2.71
                        h=2.94+1.87*j
                        for a in S:
                            strip((x+.88*a,h-.94,9.89),(x-.88*a,h+.94,9.89),.146,red)
                            strip((x-.88*a,h+.94,9.02),(x+.88*a,h-.94,9.02),-.138,brass)
                        diamond(x,h,9.94,.34,.54,sky)
                with b.at((0,0,0),(0,22.5*s,0)):
                    if s>0:box(0,5.01,10.18,.29,8.96,.52,oak,'planks')
            box(0,8.55,9.88,8.13,.69,.31,red,'fabric')
            for j in range(-4,5):
                diamond(.86*j,8.55,10.05,.39,.26,gold)
    rug(5.2,sky,gold,True)
    with b.at((0,0,-1.53)):
        box(0,.83,0,5.89,.39,4.51,oak,'planks',.079,solid=True)
        box(0,1.14,-.3,5.23,.31,3.79,red,'fabric',.061,solid=True)
        box(0,2,-.71,3.49,1.49,2.42,trim,'planks',.11,solid=True)
        box(0,2.81,-.66,3.38,.42,2.44,sky,'fabric',.14)
        for i in range(-3,4):diamond(i*.46,2,.52,.18,.53,gold)
        box(0,4.31,-1.79,3.54,4.46,.51,red,'fabric',.11)
        wheel(0,5,-1.43,1.19,.16,gold,20)
        diamond(0,5,-1.29,.91,.91,gold,.26)
        diamond(0,5,-1.27,.54,.54,red)
        diamond(0,5,-1.25,.34,.34,cream,.6)
        for s in S:
            box(1.68*s,2.97,-.77,.42,.77,2.57,gold,'brushed',.076)
            turn_pos=(1.71*s,0,-1.66)
            with b.at(turn_pos):turn([(.21,1.31),(.21,6.58),(.47,6.89),(.05,7.73)],gold,'brushed',8,cap=True)

def check(name):
    from mathutils.bvhtree import BVHTree
    # The placement contract applies to both levels, in game coordinates.
    for model in (b.k,b.farv):
        p=np.concatenate([d['p'] for d in model['s']]).reshape(-1,3)
        assert np.isfinite(p).all()
        lo,hi=p.min(0),p.max(0)
        assert lo[0]>=-13 and hi[0]<=13 and lo[2]>=-24 and hi[2]<=3,(name,lo,hi)
        assert lo[1]==-4 and 38<=hi[1]<=55
    assert len(b.anchor)==4 and all(key.startswith('warm') for key in b.anchor)
    assert count(b.k)+count(b.detv)<=14000 and count(b.farv)<1200
    c=np.concatenate(b.col).reshape(-1,3).round(3)
    tree=BVHTree.FromPolygons(c.tolist(),np.arange(len(c)).reshape(-1,3).tolist(),all_triangles=True)
    for x in (-1.7,.1,1.7):
        for y in (.65,1.54,2.73):
            assert tree.ray_cast((x,y,3.1),(0,0,-1),8.65)[0] is None,(name,x,y)
        for z in np.arange(2.75,-6.4,-.12):
            hit=tree.ray_cast((x,2.81,z),(0,-1,0),4)[0]
            assert hit is not None and abs(hit.y-(.6 if z<0 else .6*(1-z/2.8)))<.17,(name,z,hit)
    print(name,'validated',flush=True)

def count(which):
    return sum(len(d['p']) for parts in which.values() for d in parts)

def build(fn):
    global b,far
    b=B(27)
    for far in (False,True):
        b.cur=b.farv if far else b.k
        with b.at((0,0,-12)):fn()
    name='gt_'+fn.__name__
    p=np.concatenate([d['p'] for k in [b.k,b.detv,b.farv] for d in k['s']]).reshape(-1,3)
    print(name,count(b.k),'+',count(b.detv),'=',count(b.k)+count(b.detv),'far',count(b.farv),'col',sum(map(len,b.col)),p.min(0).round(2),p.max(0).round(2),flush=True)
    check(name)
    if '--stat' not in args: b.save(name,4.1,4 if review and review!='final' else 20)

def inspect(names,tag):
    import bpy,mathutils
    from PIL import Image
    sys.argv=['great','--']
    import preview as pv
    S=pv.S
    S.cycles.samples=4 if tag=='final' else 3
    S.render.threads=12
    S.render.image_settings.file_format='PNG'
    S.render.resolution_percentage=100
    S.render.use_persistent_data=True
    for nm in names:
        sheet=Image.new('RGB',(1250,890))
        for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
        bpy.ops.import_scene.gltf(filepath=os.path.join(HERE,'..','game','models','gt_'+nm+'.glb'))
        parts={}
        for o in list(bpy.data.objects):
            if o.name.startswith('at_warm'):
                L=bpy.data.lights.new('fire','POINT')
                L.energy=520;L.color=(1,.47,.17);L.shadow_soft_size=.6
                ob=bpy.data.objects.new('fire',L);S.collection.objects.link(ob);ob.location=o.matrix_world.translation
            if o.type!='MESH':continue
            parts[o]=o.name.split('.')[0]
            if parts[o]=='col':o.hide_render=True;continue
            pv.opt.update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
            for slot in o.material_slots:slot.material=pv.material('s')
        top=max((o.matrix_world@mathutils.Vector(q)).z for o in parts for q in o.bound_box)
        bpy.ops.mesh.primitive_plane_add(size=1200,location=(0,0,-.003))
        g=bpy.context.object;mat=bpy.data.materials.new('court');mat.diffuse_color=(.23,.19,.17,1);g.data.materials.append(mat)
        world=bpy.data.worlds.new('sky');world.use_nodes=True;S.world=world
        sky=world.node_tree.nodes['Background'].inputs
        L=bpy.data.lights.new('sun','SUN');L.angle=.08
        obj=bpy.data.objects.new('sun',L);S.collection.objects.link(obj);obj.rotation_euler=(.82,0,.68)
        cam=bpy.data.cameras.new('view');co=bpy.data.objects.new('view',cam);S.collection.objects.link(co);S.camera=co
        for view,eye,target,fov,w,h,ix,iy in [
          ('square',(13,-36,3),(0,12,top*.416),65,428,564,0,0),
          ('road',(-60,-178.79,2),(0,12,top*.477),18.2,280,390,428,0),
          ('distant',(-60,-178.79,2),(0,12,top*.477),18.2,280,390,708,0),
          ('night',(19,-50,7),(0,12,top*.44),50,262,390,988,0),
          ('inside',(-1.4,3.29,2.36),(0,13,3.55),91,822,500,428,390),
          ('gate',(-4,-13.5,1.68),(0,2,4.89),66,428,326,0,564)]:
            if tag in ('r2','r3'):
                if view not in ('square','inside'):continue
                if tag=='r3':
                    eye=(-19,-42,11) if view=='square' else (-2.7,4.2,2.7)
                    fov=56 if view=='square' else 98
                w,h=int(w*.72),int(h*.72)
            night=view=='night'
            sky[0].default_value=(.04,.07,.18,1) if night else (.46,.65,.95,1)
            sky[1].default_value=.36 if night else .74
            L.energy=.38 if night else 4.15;L.color=(.53,.7,1) if night else (1,.89,.73)
            for o,part in parts.items():o.hide_render=part not in (['far'] if view=='distant' else ['mesh','det'])
            S.render.resolution_x=w;S.render.resolution_y=h
            cam.angle=radians(fov);co.location=eye;co.rotation_euler=(mathutils.Vector(target)-co.location).to_track_quat('-Z','Y').to_euler()
            S.render.filepath=os.path.join(pv.OUT,'gt_'+nm+'_'+view+'.png')
            if view=='distant' or '--distance-refresh' not in args:
                bpy.ops.render.render(write_still=True)
            with Image.open(S.render.filepath) as im:sheet.paste(im,(ix,iy))
        if tag in ('r2','r3'):
            sheet.paste(sheet.crop((428,390,1019,750)),(308,0))
            sheet=sheet.crop((0,0,899,406))
        sheet.save(os.path.join(pv.OUT,'gt_'+nm+'_'+tag+'.jpg'),quality=94)
        print('Reviewed views saved for',nm,flush=True)
    if tag=='final' and len(names)==7:
        collection=Image.new('RGB',(7*300,2*395))
        for j,nm in enumerate(names):
            for i,v in enumerate(('square','inside')):
                with Image.open(os.path.join(pv.OUT,'gt_'+nm+'_'+v+'.png')) as im:
                    region=im if v=='square' else im.crop((221,0,601,500))
                    collection.paste(region.resize((300,395),Image.Resampling.LANCZOS),(j*300,i*395))
        collection.save(os.path.join(pv.OUT,'gt_capitals.jpg'),quality=95)

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
review=next((a.split('=')[1] for a in args if a.startswith('--review=')),None)
styles=[n for n in 'down north sand lamp kiln glow steppe'.split() if n in globals() and (n in args or not any(a[0]!='-' for a in args))]
if '--only-pics' not in args:
    for style in styles: build(globals()[style])
if review:inspect(styles,review)


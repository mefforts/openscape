"""Street houses. Run in background Blender, optionally passing style names after --."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from math import pi, sin, cos, atan2, degrees, radians
import numpy as np
from kit import B

WOOD='ffe0ad'
OAK='efba90'
INK='473340'
IRON='494152'
MILK='ffedcd'
HONEY='ffc979'
BRASS='efb657'
TEAL='389b94'
RED='d64a3b'
BLUE='4075b4'
S=(-1,1)

def box(x,y,z,w,h,d,t=WOOD,l='planks',be=0,e=0):
    b.box((x,y,z),(w,h,d),l,t,0 if far else be,emit=e)

def roof_collision(rings,n=8):
    """Convex approximation without adding faces to the visible shell."""
    if far: return
    with b.collide():
        keep=b.cur
        b.cur={}
        b.loft([((0,y,0),w,d) for y,w,d in rings],0,n=n,smooth=False,phase=pi/n)
        b.cur=keep

def block(x,y0,y1,z,w,d,t,l='plaster',be=.075):
    cy=(y0+y1)/2
    box(x,cy,z,w,y1-y0,d,t,l,be)
    if not far: b.colbox((x,cy,z),(w,y1-y0,d))

def turn(x,z,prof,t,l='paint',n=10,e=0,cap=True,flat=False):
    b.lathe(prof,l,t,n,(x,0,z),smooth=not flat,emit=e,cap=cap)

def rod(a,c,r,t=WOOD,l='planks',r2=None,n=6):
    b.cyl(a,c,r,r2,l,t,n,False)

def beam(a,c,w,t=WOOD,l='planks',depth=None,be=0):
    x,y,z=np.subtract(c,a)
    with b.at(np.add(c,a)/2,(degrees(atan2(np.hypot(x,z),y)),degrees(atan2(x,z)),0)):
        box(0,0,0,w,np.linalg.norm([x,y,z]),depth or w,t,l,be)

def panels(points,t,l='fabric',double=True,e=0):
    tris=[]
    for a,c in zip(points,points[1:]):
        tris.extend([[a[0],c[0],c[1]],[a[0],c[1],a[1]]])
    b.tri(tris+[p[::-1] for p in tris] if double else tris,None,None,l,t,emit=e)

def pane(x,y,z,w,h,t,l='paint',e=0):
    b.poly([(x+u*w/2,y+v*h/2,z) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,1,2,3)],l,t,emit=e)

def arch(x,y,z,w,h,d,t,l='paint',e=0):
    with b.at((x,y,z)):
        p=[(-w*.5,0),(w*.5,0)]+[(cos(a)*w*.5,h-(1-sin(a))*w*.41) for a in np.linspace(0,pi,7)]
        b.extr(p,d,l,t,emit=e)

def win(x,y,z,w=.88,h=1.12,a=0,trim=OAK,light=HONEY,style='',shut=None):
    with b.at((x,y,z),(0,a,0)):
        if far:
            pane(0,0,.11,w,h,light,e=.76)
            return
        if style=='arch':
            arch(0,-h/2-.09,.015,w+.24,h+.24,.22,trim)
            arch(0,-h/2,.14,w,h,.055,light,e=.8)
        else:
            box(0,0,.01,w+.23,h+.22,.22,trim,'paint' if style=='paper' else 'planks')
            pane(0,0,.13,w,h,light,e=.76)
        box(0,-h/2-.12,.105,w+.42,.13,.38,trim,'paint' if style=='paper' else 'planks')
        with b.detail():
            for u in ([-.23,.23] if style=='paper' or w>1.35 else [0]):
                box(u*w,0,.172,.06,h,.05,INK,'paint')
            for v in ([-.24,.22] if style=='paper' else [.09]):
                box(0,v*h,.174,w,.061,.054,INK,'paint')
        if shut:
            for s in S:
                box(s*(w*.68+.13),0,.05,w*.36,h+.15,.12,shut,'paint')
                for v in S: box(s*(w*.68+.13),v*h*.38,.13,w*.36,.085,.06,MILK,'paint')

def light(x,y,z,r=.19,t=HONEY,paper=False,hook=True):
    if far: return
    with b.at((x,y,z),k=r):
        if hook: box(0,1.95,-1.95,.44,.45,4.62,OAK)
        turn(0,0,[(.54,-1.2),(1,-.67),(1,.67),(.54,1.2)],t,'paint',8,.98,flat=not paper)
        turn(0,0,[(1.01,1.04),(.44,1.62),(.28,2.)],INK,'paint',6)
        turn(0,0,[(.54,-1.55),(.9,-1.08)],INK,'paint',6)
        if paper: rod((0,-1.42,0),(0,-2.3,0),.13,RED,'fabric',.33)
        else:
            with b.detail():
                for s in S: box(.69*s,0,.71,.11,2.35,.11,INK,'paint')
        b.mark('cool' if t=='92ffef' else 'warm',(0,0,1.65))

def door(x,z,t,trim=WOOD,y=0,lamp=1,roundtop=True):
    with b.at((x,y,z)):
        if far:
            pane(0,1.1,.21,1.46,2.2,t)
            return
        if roundtop:
            arch(0,-.035,.025,1.66,2.38,.32,trim)
            arch(0,0,.196,1.21,2.14,.10,t)
        else:
            box(0,1.14,.02,1.62,2.3,.32,trim,'paint',.045)
            box(0,1.05,.19,1.24,2.1,.12,t,'paint',.035)
        box(0,-.035,.4,1.83,.21,.82,'d1baa4','cobble',.05)
        for v in (.36,1.46):
            box(0,v,.27,1.21,.107,.065,IRON,'brushed')
        with b.detail():
            for i in S:
                box(i*.28,.91,.251,.022,1.78,.017,INK,'paint')
                for v in (.36,1.46): rod((i*.45,v,.29),(i*.45,v,.33),.039,BRASS,'gold')
            rod((.39,.98,.25),(.39,.98,.398),.05,BRASS,'gold',.096)
        if lamp: light(lamp*1.02,1.88,.45)

def rail(x,y,z,w,t=TEAL):
    with b.at((x,y,z)):
        if far:
            box(0,.45,0,w+.1,.95,.139,t,'paint')
            return
        box(0,.88,0,w+.16,.14,.18,t,'paint',.026)
        box(0,.22,0,w,.14,.14,t,'paint')
        n=round(w/.37)
        for i in range(n+1):
            q=i in (0,n)
            box(w*(i/n-.5),.48,0,.15 if q else .087,1.06 if q else .8,.14,t if q else WOOD,'paint' if q else 'planks')
            if q: box(w*(i/n-.5),1.04,0,.2,.1,.2,BRASS,'brushed')

def deck(x,y,z,w,d,t):
    block(x,y-.27,y,z+d*.46,w+.24,d+.28,OAK,'planks',.04)
    rail(x,y,z+d,w,t)
    for s in S:
        with b.at((x+s*w/2,y,z+d/2),(0,90,0)):
            rail(0,0,0,d,t)
        if not far:
            beam((x+s*w*.41,y-1,z-.2),(x+s*w*.41,y-.17,z+d),.19,OAK)

def flowers(x,y,z,w=1.36):
    if far:return
    box(x,y,z,w,.24,.38,TEAL,'paint',.035)
    for i in range(7):
        u=x+(i-3)*w/7
        b.rock((u,y+.21,z),(.215,.15,.22),'paint','649143',1)
        b.rock((u,y+.35+.08*sin(i*2),z+.11),(.118,.124,.14),'paint',['ff6176','ffd464','fff3dd'][i%3],1)

def shade(x,y,z,w,d,drop,t,u,n=9):
    with b.at((x,y,z)):
        if far:
            panels([[(-w/2,0,0),(w/2,0,0)],[(-w/2,-drop,d),(w/2,-drop,d)]],t)
        else:
            for i in range(n):
                a,c=w*(i/n-.5),w*((i+1)/n-.5)
                col=(t,u)[i%2]
                panels([[(v,-drop*q-.21*sin(q*pi),q*d) for v in (a,c)] for q in (0,.33,.67,1)],col)
                panels([[(v,-drop,d),(v,-drop-.21-.12*sin(pi*q),d+.03)] for v,q in [(a,0),((a+c)/2,.5),(c,1)]],col)
            box(0,-drop-.05,d-.09,w+.12,.14,.14)
        for s in S:
            block(s*(w/2-.12),-y-1.2,-drop+.15,d-.11,.15,.15,WOOD,'planks',0)

def gable(x,z,w,d,y,r,layer,t,wall,wl='plaster',angle=0,edge=OAK,ov=.68):
    """Continuous bent roof with a broad ridge, boxed verge and flared eaves."""
    with b.at((x,0,z),(0,angle,0)):
        X=w/2+ov
        f=lambda v:y+r*(1-abs(v)*1.20+.2*v*v)
        thick=.46 if layer=='thatch' else .31
        for s in S:
            us=[0,.53,1] if far else [0,.12,.4,.68,.9,1]
            P=[(s*X*u,f(u)) for u in us]
            for (u,k),(v,j) in zip(P,P[1:]):
                b.extr([(u,k),(v,j),(v,j-thick),(u,k-thick)],d+ov*1.75,layer,t)
            if not far and layer=='thatch':
                for u,k in P[2:-1]:
                    rod((u,k,-d/2-ov*.88),(u,k,d/2+ov*.88),.067,'ecc27e','thatch',n=5)
            for u,v in zip(us,us[1:]):
                v=min(v,w/2/X)
                if v<=u:break
                b.extr([(s*X*u,y-.74),(s*X*v,y-.74),(s*X*v,f(v)-.09),(s*X*u,f(u)-.09)],d-.019,wl,wall)
            if not far:
                for q in S:
                    for (u,k),(v,j) in zip(P,P[1:]):
                        a=q*(d/2+ov*.88)
                        beam((u,k-thick*.74,a),(v,j-thick*.74,a),.185,edge,'paint' if layer=='grass' else 'planks',.18)
                box(s*(X-.09),y-thick*.81,0,.23,.19,d+ov*1.84,edge,'paint')
        if not far:
            rod((0,y+r-.05,-d/2-ov),(0,y+r-.05,d/2+ov),.22,t,layer,n=8)
            with b.collide():
                keep=b.cur
                b.cur={}
                b.extr([(-X,y-.28),(X,y-.28),(0,y+r)],d+ov*1.75,0)
                b.cur=keep

def stack(x,z,y,h,w=.84):
    box(x,(h+y)/2,z,w,h-y,w,'c4a18c','brick',.05)
    box(x,h,z,w+.2,.22,w+.2,'f0cda5','cobble',.04)
    if not far:
        for s in S: turn(x+s*w*.22,z,[(.14,h),(.154,h+.45),(.19,h+.49),(.18,h+.59)],'d37d51','rooftile',7)

def timber(x,z,w,d,lo,hi,n=3):
    if far:return
    for v in (lo,hi):
        box(x,v,z,w+.26,.21,d+.26,OAK)
    for s in S:
        for u in np.linspace(-w/2,w/2,n+1):
            box(x+u,(lo+hi)/2,z+s*d/2,.18,hi-lo,.2,OAK)
        for v in S:
            box(x+s*w/2,(lo+hi)/2,z+v*d*.27,.18,hi-lo,.2,OAK)
            beam((x+s*(w/2-1),lo,z+v*(d/2+.014)),(x+s*w/2,lo+.98,z+v*(d/2+.014)),.15,OAK)

def down_a():
    block(0,-1.2,3.26,-.4,4.6,4.86,'d2bb9f','cobble')
    block(0,3.17,6.37,-.4,5.55,5.6,'f6e5c1')
    timber(0,-.4,5.55,5.6,3.24,6.23)
    gable(0,-.4,5.6,5.55,6.83,3.58,'thatch','f6d997','f6e5c1',angle=90)
    block(-.86,3.18,6.42,2.42,3.11,1.02,'fff1d2')
    gable(-.86,1.84,3.11,2.18,6.79,2.62,'thatch','ffe2a1','fff1d2',ov=.48)
    stack(1.94,-1.61,6,11.04)
    if not far:
        box(-.86,8.83,2.94,.17,.92,.16,OAK)
    door(1.05,2.03,TEAL,lamp=-1)
    win(-1.19,1.55,2.03,1.08,1.17,shut='6bbca5')
    win(-.86,4.87,2.93,1.44,1.56,shut='62ae92')
    if not far:
        for s in S:
            with b.at((2.775*s,0,-.4),(0,90*s,0)):
                for q in S:
                    beam((q*2.62,6.25,.04),(q*.73,9.12,.04),.16,OAK)
                    beam((q*1.6,2.42,-.48),(q*1.6,3.26,.02),.21,OAK)
        for x in (-1.74,.02):
            beam((x,3.33,2.95),(-.86,4.06,2.95),.143,OAK)
        box(0,.31,-.4,4.72,.26,4.98,'be9678','flagstone',.04)
    win(-.86,7.3,2.93,.7,.92,style='arch')
    win(1.78,4.88,2.4,.84,1.4)
    flowers(-.86,3.73,3.22,1.94)
    flowers(-1.19,.69,2.34)
    for s in S:
        win(s*2.3,1.58,-.5,1.2,1.14,90*s)
        win(s*2.775,4.83,-.4,1.22,1.31,90*s,shut=TEAL)
        win(s*2.775,7.48,-.4,1,1.22,90*s)
        win(s*1.81,4.89,-3.2,.91,1.18,180)
        if not far:
            box(-.86+s*1.48,4.81,2.94,.2,3.2,.2,OAK)
            for u in (-1.83,-.28,1.83): beam((u,2.29,s*2.33-.4),(u,3.21,s*2.96-.4),.19,OAK)
    if not far:
        box(-.86,6.32,2.95,3.35,.22,.2,OAK)
        box(-.86,3.19,2.86,3.34,.28,.5,WOOD)
        win(0,1.61,-2.83,1.5,1,180)

def oven(x,z,pot=False):
    with b.at((x,0,z)):
        turn(0,0,[(1.18,-1.2),(1.18,.96),(1.09,1.69),(.76,2.29),(.43,2.48)],'df8c54' if pot else 'c26344','brick',8 if far else 14,flat=True)
        if pot:
            turn(0,0,[(.52,2.2),(.33,3.64),(.45,3.74),(.45,3.92)],'c16540','brick',9)
        if far:
            pane(0,1.16,1.2,1.16,.67,'ff8b35',e=.94)
            return
        b.colbox((0,.52,0),(2.04,3.44,2.06))
        turn(0,0,[(1.2,.68),(1.2,.84)],'f5c291','cobble',14,flat=True)
        arch(0,.76,1,1.59,1.26,.58,'ffe2ae','brick')
        arch(0,.84,1.29,1.24,1.02,.09,'381f26')
        arch(0,.85,1.35,1,.72,.06,'ff5728',e=.98)
        box(0,.81,1.28,1.92,.18,.68,'d2ab90','flagstone',.048)
        for i in range(5):
            turn((i-2)*.18,1.42,[(.12,.89),(.075,1.1),(.01,1.31+.13*sin(i*2))],'ffb136',n=5,e=1)
        for i in range(7):
            a=(i+.5)*pi/7
            with b.at((.72*cos(a),1.38+.57*sin(a),1.316),(0,0,degrees(a)-90)):
                box(0,0,0,.226,.23,.14,'f2c490','brick',.025)
        b.mark('warm',(0,1.4,1.7))

def down_b():
    block(0,-1.2,.52,-1.25,8.52,4.93,'d9bfa1','cobble')
    block(0,.44,3.75,-1.25,8.32,4.78,'f6e5c1')
    timber(0,-1.25,8.32,4.78,.5,3.57,4)
    gable(0,-1.25,4.78,8.32,4.05,2.89,'thatch','f4d598','f6e5c1',angle=90)
    stack(-3.1,.44,2.2,7.14,1)
    block(1.28,3.78,4.87,.53,2.14,1.32,'fff0cf')
    gable(1.28,.26,2.14,1.87,5.23,1.46,'thatch','ffe6ac','fff0cf',ov=.34)
    win(1.28,4.92,1.19,.94,.93,shut=TEAL)
    if not far:
        box(1.28,4.11,1.25,2.26,.22,.36,OAK)
        for i in range(5):
            box(1.38+.59*i,.46,3.75,.54,.8,.08,RED if i%2==0 else MILK,'paint')
        for y in (.1,.86):
            box(2.56,y,3.82,3.15,.13,.13,OAK)
    oven(-3,2.64)
    door(-.75,1.14,'bf4940',lamp=1)
    if not far:
        turn(-3,2.45,[(.33,2.31),(.28,2.87),(.34,2.96),(.34,3.14)],'ad5340','brick',8)
        for i in S:
            box(-.75+i*.85,1.16,1.19,.16,2.36,.18,OAK)
        box(-.75,2.47,1.2,1.95,.21,.22,OAK,'planks',.03)
    shade(2.53,3.52,1,3.96,2.88,.74,RED,'fff3cf')
    win(2.65,1.91,1.14,1.68,1.41)
    for s in S:
        win(s*4.16,1.87,-1.25,1.18,1.24,s*90,shut=TEAL)
        win(s*4.16,4.7,-1.25,.83,1,s*90)
        win(s*2.9,1.91,-3.64,1.29,1.2,180)
    block(2.56,-1.2,.96,3.19,3.1,1.05,WOOD,'planks')
    if far:
        box(2.56,1.41,3.22,3.16,.93,.78,'e5a257','paint')
        return
    for s in S: box(2.56+s*1.42,1.42,3,.12,1.11,.48,OAK)
    for i in range(2):
        y=1+i*.62
        box(2.56,y,3.24,3.27,.13,1.14-i*.32,OAK,'planks',.028)
        for j in range(5):
            with b.at((1.43+j*.564,y+.07,3.35-i*.14),(-10,15,0)):
                b.loft([((0,v,0),r,r*1.62) for v,r in [(0,.18),(.14,.25),(.28,.19),(.335,.08)]],'paint',['f19a42','ffbd57','df8832'][j%3],7)
                with b.detail():
                    for q in (-1,0,1): beam((-.115,.292,.17*q-.05),(.115,.292,.17*q+.05),.046,MILK,'paint')



def north_roof(w,d,y,r,z,small=False):
    gable(0,z,w,d,y,r,'shingle' if small else 'grass','77665e' if small else '9ebc60',WOOD,'planks',edge='367c91',ov=.77)
    if far:
        if not small:
            beam((0,y+r-.29,z+d/2+.24),(0,y+r+1.33,z+d/2+.69),.41,OAK)
            beam((0,y+r+1.31,z+d/2+.61),(0,y+r+1.21,z+d/2+1.32),.37,OAK)
        return
    for s in S:
        u=w/2+.77
        beam((s*u,y-.36,z+d/2+.76),(0,y+r-.34,z+d/2+.76),.2,'32647a','paint')
        beam((s*.48,y+r-.78,z+d/2+.76),(-s*.68,y+r+.55,z+d/2+.76),.19,RED,'paint')
        with b.at((s*u,y-.3,z+d/2+.84),(90,0,0)):
            turn(0,0,[(.225,-.05),(.23,.07),(.09,.155)],BRASS,'brushed',8)
    if small: return
    with b.at((0,y+r,z+d/2+.49)):
        b.loft([(p,r,r*.79) for p,r in [((0,-.09,-.74),.28),((0,.29,-.03),.33),((0,1.01,.06),.24),((0,1.29,.38),.3),((0,1.17,.86),.09)]], 'planks',OAK,7,False)
        for s in S:
            rod((s*.14,1.35,.24),(s*.3,1.81,-.04),.13,MILK,'marble',.02)
            rod((0,1.35,.47),(s*.25,1.35,.47),.09,BRASS,'gold')

def logwall(x,z,w,d,h):
    block(x,-1.2,.56,z,w+.31,d+.31,'aaa698','mossrock')
    block(x,.5,h,z,w,d,'edbf8d','planks')
    if far:return
    for s in S:
        for u in S:
            box(x+s*w/2,h/2+.24,z+u*d/2,.38,h-.4,.38,OAK,'planks',.042)
            for y in np.arange(.73,h,.48):
                box(x+s*w/2,y,z+u*d/2,.47,.26,.54,WOOD)
        for y in np.arange(1.02,h,.48):
            box(x+s*w/2,y,z,.085,.079,d,WOOD)
            box(x,y,z+s*d/2,w,.079,.085,WOOD)

def shield(x,y,z,t):
    with b.at((x,y,z),(90,0,0)):
        turn(0,0,[(.43,0),(.44,.09)],BRASS,'brushed',12)
        turn(0,0,[(.38,.09),(.37,.115)],t,n=12)
        turn(0,0,[(.15,.115),(.127,.19),(.06,.238)],IRON,'brushed',8)

def north_a():
    logwall(0,-.47,5.42,4.94,3.42)
    north_roof(5.42,4.94,3.82,2.42,-.47,True)
    block(0,3.74,6.86,-.43,3.83,4.08,'f2c79b','planks')
    north_roof(3.83,4.08,7.18,2.77,-.43)
    deck(0,3.25,2.0,3.61,1.15,'36798a')
    door(0,2,'317f92')
    win(0,4.34,2,1.23,1.81,shut=RED)
    win(0,7.88,1.61,.81,.93)
    for s in S:
        win(s*1.86,1.71,2,.66,1)
        win(s*1.18,6.05,1.61,.6,.86)
        win(s*2.71,1.79,-.47,1.06,1.05,s*90,shut=RED)
        win(s*1.915,5.81,-.43,1,1.1,s*90)
        win(s*1.32,1.79,-2.94,1,1,180)
        if not far:
            box(s*1.62,1.04,3.06,.24,4.42,.24,OAK)
            b.colbox((s*1.62,1.04,3.06),(.24,4.42,.24))
            box(s*1.81,5.81,1.64,.23,2.26,.26,RED,'paint')
    if not far:
        for i in (-1,0,1): shield(i*1.05,3.79,3.26,RED if i==0 else '32657c')
        win(0,6.56,-2.47,1.12,1.08,180)

def skiff():
    # Curved strakes along a short keel. Narrow ends rise into painted stems.
    with b.at((-1.37,0,2.62),k=(.85,1,1)):
        if far:
            with b.at((0,0,0),(0,0,90)):
                b.loft([((v,u,0),r,w) for v,u,r,w in [(1.13,-2.55,.14,.14),(.9,-1.74,.48,.81),(.9,1.74,.48,.81),(1.13,2.55,.14,.14)]],'paint',TEAL,5,False)
            for s in S:
                beam((s*2.16,.53,0),(s*3.15,2.41,0),.26,OAK)
                box(s*1.36,.24,0,.34,.57,1.82,OAK)
            return
        b.colbox((0,.86,0),(5.08,1.46,1.54))
        for s in S:
            def hull(u,v):
                return (u*(2.21+.82*v),.38+.98*v+(.15+.63*v)*u**4,s*(.09+(.35+.52*v)*(1-u**4)))
            for j,t in enumerate([OAK,'36778b','3b94a1','f6c565']):
                panels([[hull(u,j/4),hull(u,(j+1)/4)] for u in np.linspace(-1,1,13)],t,'planks' if j==0 else 'paint')
            beam((s*2.1,.42,0),(s*3.19,2.46,0),.21,OAK)
            beam((s*2.98,2,0),(s*3.19,2.46,0),.235,RED,'paint')
            box(s*1.36,.13,0,.38,.56,2.03,OAK)
            box(s*1.36,.45,0,.45,.17,2.15,WOOD)
        box(0,.4,0,4.44,.11,.91,WOOD)
        for i in (-1,0,1): box(i*1.21,1.16,0,.33,.11,1.68,WOOD)
        for i in range(4): shield(-1.5+i,1.19,1.01,RED if i%2 else MILK)

def north_b():
    logwall(0,-1.46,8.74,3.84,3.67)
    north_roof(8.74,6.28,4.09,3.56,-.24)
    for s in S:
        block(s*4.36,-1.2,3.83,3.16,.36,.36,OAK,'planks',.035)
        win(s*4.37,1.8,-1.5,.84,1.08,90*s,shut='407987')
        win(s*2.14,1.8,-3.38,1.16,1.12,180)
    door(3.26,.46,RED,lamp=-1)
    win(0,5.45,-3.38,1.23,1.37,180)
    win(0,5.37,2.89,1.44,1.4,shut='387987')
    box(0,3.53,3.07,9.16,.35,.48,OAK)
    skiff()
    if far:return
    win(-2.42,1.92,.46,1.56,1.23)
    for s in S:
        beam((s*4.35,2.28,3.15),(s*3.04,3.58,3.15),.24,WOOD)
        box(s*4.32,3.41,1.8,.25,.32,3.4,WOOD)
    for x in (1.12,2.48):
        block(x,-1.2,2.77,3.85,.15,.16,WOOD,'planks',0)
        beam((x,2.06,3.85),(x,2.99,3.14),.095,WOOD)
    for s in S:
        beam((s*3.65,3.51,3.14),(s*1.54,5.91,3.14),.215,OAK)
        box(s*1.61,4.8,2.91,.16,2.54,.17,OAK)
    for y in (1.46,2.62):
        box(1.8,y,3.85,1.68,.13,.15,WOOD)
        for i in range(4):
            x=1.32+i*.32
            with b.at((x,y,3.85),(0,0,6*cos(i*3)),.89+.07*sin(i*2)):
                rod((0,0,0),(0,-.32,0),.026,MILK,'fabric',n=4)
                b.loft([((0,h,0),r,r*.6) for h,r in [(-1.14,.04),(-.91,.16),(-.59,.15),(-.39,.055),(-.19,.153)]],'brushed','c6e7eb' if i%2 else '98b9ce',6)
                rod((0,-.93,0),(0,-.93,.101),.041,INK,'paint',n=5)
    for i in range(7):
        box(-3.51+1.17*i,3.67,3.345,.26,.29,.23,WOOD)
    light(-3.54,2.88,3.52)



AQUA='35aeca'
CLAY='edc793'

def clay(x,z,w,d,y,h,t=CLAY):
    block(x,y,h,z,w,d,t,'plaster',.14)
    box(x,h,z,w+.29,.43,d+.29,'ffdcab','plaster',.096)
    if far:return
    box(x,h-.39,z,w+.08,.14,d+.08,AQUA,'tile')
    for s in S:
        for u in np.linspace(-w*.4,w*.4,round(w/.81)+1):
            rod((x+u,h-.69,z+s*(d/2-.1)),(x+u,h-.69,z+s*(d/2+.39)),.106,WOOD,n=5)
        for a in S:
            box(x+a*(w/2-.18),h+.29,z+s*(d/2-.18),.47,.59,.47,t,'plaster')

def dome(x,y,z,r):
    with b.at((x,y,z),k=r):
        roof_collision([(0,1,1),(.65,.99,.99),(1.48,.17,.17)])
        turn(0,0,[(1,0),(1.04,.47),(.84,.9),(.46,1.24),(.07,1.52)],AQUA,'tile',9 if far else 18)
        if far:return
        turn(0,0,[(1.07,.02),(1.07,.18)],'18628c','tile',18)
        turn(0,0,[(1.06,.18),(1.06,.24)],BRASS,'brushed',18,cap=False)
        turn(0,0,[(.075,1.42),(.13,1.58),(.055,1.67),(.082,1.78),(.018,2.05)],BRASS,'gold',8)
        for q in range(8):
            with b.at(r=(0,q*45,0)):
                b.loft([((0,v,u),.031,.031) for u,v in [(1.04,.46),(.84,.9),(.46,1.24),(.07,1.52)]],'tile','9df4de',4)

def sw(x,y,z,a=0,w=.72,h=1.38):
    win(x,y,z,w,h,a,'b85e3c','ffcf74','arch')

def rug(x,y,z,w,h,t=RED):
    with b.at((x,y,z)):
        box(0,-h/2,0,w,h,.088,t,'fabric')
        if far:return
        for s in S:
            box(s*(w/2-.102),-h/2,.051,.063,h,.014,BRASS,'fabric')
            for i in (-1,1):
                box(0,-h/2+s*(h/2-.186+i*.064),.053,w,.061,.017,MILK,'fabric')
        for k,col in [(.53,BRASS),(.37,'324683'),(.19,MILK)]:
            with b.at((0,-h/2,.087-k*.034),(0,0,45)):
                box(0,0,0,k*min(w,h),k*min(w,h),.014,col,'fabric')
        with b.detail():
            for u in np.linspace(-w*.45,w*.45,10):
                rod((u,-h,0),(u,-h-.157,.02),.021,MILK,'fabric',.035,4)

def sand_a():
    clay(0,-.59,5.93,5.62,-1.2,3.58)
    clay(-.89,-.78,4.08,4.86,3.51,7.96,'e5b781')
    dome(-.89,8.12,-.78,1.84)
    clay(1.92,-1.52,2.09,3.76,3.49,5.94)
    if not far:
        box(0,.33,-.59,5.99,.19,5.71,'ca8056','tile')
        for s in S: 
            box(2.18*s,3.62,2.46,.2,.34,.25,'18698b','tile')
    door(1.39,2.22,AQUA,'be6a44',lamp=-1)
    sw(-1.61,1.63,2.22,w=1.16)
    deck(-.86,4.17,1.62,4.01,1.55,'18698b')
    for x in (-2.12,-.89,.34): sw(x,5.89,1.65,h=2.34)
    for s in S:
        sw(s*2.965,1.58,-.81,s*90)
        sw(1.15 if s==1 else -2.93,6.58,-.49,90*s,h=.97)
        sw(-.89+s*.81,5.91,-3.21,180)
        sw(1.58*s,1.75,-3.4,180)

    if not far:
        for i in range(5):
            box(-1.61+.29*(i-2),.74,2.27,.2,.2,.13,TEAL,'tile')
    if far:
        panels([[(u,7.21,1.55),(u,6.65,3.32)] for u in (-2.92,1.14)],'ed8947')
        for u in (-2.64,.86): box(u,5.44,3.11,.17,2.52,.17)
    rug(-1.62,5.14,3.31,1.28,1.88)
    if not far:
        sw(2.965,4.64,-1.56,90,w=.69,h=1.08)
        sw(2,4.7,.36,w=.68,h=.91)
        for x in (-2.64,.86):
            box(x,5.44,3.11,.16,2.54,.16)
            beam((x,6.64,3.15),(x,7.2,1.55),.13)
        for i in range(7):
            panels([[(x,7.21-.54*q-.14*sin(q*pi),1.55+1.77*q) for x in (-2.92+i*.58,-2.34+i*.58)] for q in (0,.5,1)],'eb7542' if i%2==0 else 'ffdb80')
        box(-.89,6.63,3.14,4.15,.13,.19)
        light(.48,6.04,3.16,.214,hook=False)
        box(.48,6.5,3.16,.07,.33,.07)
        flowers(.18,4.47,3.37,.95)

def jar(x,y,z,k,t,glow=False,shape=0):
    with b.at((x,y,z),k=k):
        w=.5 if shape else .37
        n=6 if glow else 8
        turn(0,0,[(.23,0),(w,.43),(w*.86,.74),(.17,.88),(.17,1)],t,'paint' if glow else 'tile',n,.88 if glow else 0)
        turn(0,0,[(.22,.92),(.224,1.04),(.14,1.041)],OAK if glow else t,'planks' if glow else 'tile',n)
        turn(0,0,[(.143,1.04),(.14,1.105 if glow else 1.049)],BRASS if glow else INK,'brushed' if glow else 'paint',n)
        if not glow:
            turn(0,0,[(w*1.009,.434),(w*.955,.57)],MILK,'tile',n,cap=False)

def sand_b():
    clay(0,-1.82,8.84,4.53,-1.2,3.74)
    clay(-2.12,-2.13,3.6,3.4,3.72,5.77,'d79b69')
    dome(-2.12,5.9,-2.13,1.38)
    sw(-2.12,4.66,-.43,w=1,h=.89)
    door(-.51,.445,AQUA,'b36642',lamp=-1)
    for s in S:
        sw(4.42*s,1.67,-1.85,90*s,w=1.06)
        sw(2.19*s,1.51,-4.085,180)
        sw(2.89*s,1.6,.445,w=1.14)
    oven(-3.19,2.17,True)
    shade(2.62,3.34,.44,3.9,2.6,.61,AQUA,'fff0c9',7)
    block(2.72,-1.2,.75,2.65,3.5,1.12,'c98358','plaster')
    if far:
        for i in range(3):
            turn(1.72+i,2.69,[(.43,.75),(.46,1.39),(.23,1.91)],['d47743',AQUA,'b84d30'][i],'tile',5)
    block(4.21,-1.2,.43,1.57,.6,2.52,CLAY)
    if far:return
    box(-2.12,4.03,-.37,2.18,.12,.37,'a15837','tile')
    box(2.68,.33,3.23,3.49,.22,.14,AQUA,'tile')
    for i,k in enumerate((.8,1.2,.93)):
        turn(1.34+i, -.54,[(.2,3.93),(.4,3.93+k*.52),(.166,3.93+k*.92),(.217,3.93+k)],['e18546','bf5e38',AQUA][i],'tile',7)
    box(2.72,.75,2.65,3.59,.14,1.21,'ffcda1','tile',.03)
    for i,k in enumerate([1.36,.83,1.19,.87,1.42]):
        jar(1.38+i*.68,.82,2.57+.15*(i%2),k,['ca6635',AQUA,'e3934a','296195','be5033'][i])
    for i,k in enumerate([1.2,.85,1.1]):
        jar(1.56+i*1.25,-.04,3.75,k,['e38948','c25430',AQUA][i],shape=1)
        b.colbox((1.56+i*1.25,.45,3.75),(.78,.92,.72))



SCARLET='d94a34'
NIGHT='344663'
PAPER='fff1d2'

def hip(x,z,w,d,y,r,top=.68):
    # Loft each plane from an upturned eave to a short flat ridge.
    X,Z=w/2,d/2
    u,v=top+max(X-Z,0),top+max(Z-X,0)
    with b.at((x,y,z)):
        roof_collision([(-.1,1.4*X,1.4*Z),(.34*r,.69*(X+u),.69*(Z+v)),(r,1.43*u,1.43*v)],4)
        for side in range(4):
            with b.at(r=(0,side*90,0)):
                a,c,h,k=(X,Z,u,v) if side%2==0 else (Z,X,v,u)
                def row(t):
                    return [(p*(a+(h-a)*t),r*t**1.67+.68*abs(p)**3*(1-t)**2,c+(k-c)*t)
                            for p in np.linspace(-1,1,5 if far else 7)]
                rows=[row(t) for t in ([0,.5,1] if far else [0,.22,.48,.75,1])]
                for bottom,high in zip(rows,rows[1:]):
                    panels(list(zip(bottom,high)),'6584a3','slate',False)
                    if not far:
                        panels([(np.subtract(p,[0,.19,0]),np.subtract(q,[0,.19,0])) for p,q in zip(high,bottom)],OAK,'planks',False)
                panels([(np.subtract(p,[0,.19,0]),p) for p in rows[0]],SCARLET,'paint',not far)
                if not far:
                    b.loft([((p[0],p[1]+.03,p[2]),.121,.11) for p in rows[0]],'slate',NIGHT,5)
                    b.loft([((p[0],p[1]+.084,p[2]),.13,.14) for p in [q[0] for q in rows]],'slate',NIGHT,6)
                    rod((-a,.71,c),(-a,1.17,c),.164,BRASS,'brushed',.034)
        box(0,r,0,2*u+.3,.33,2*v+.3,NIGHT,'slate',.065)

def lacquer(x,z,w,d,y,h,n=2):
    block(x,y,h,z,w,d,PAPER)
    for v in (y+.14,h-.26):
        box(x,v,z,w+.3,.25,d+.3,SCARLET,'paint')
    if far:return
    for s in S:
        for q in np.linspace(-w/2,w/2,n+1):
            box(x+q,(y+h)/2,z+s*d/2,.19,h-y,.21,SCARLET,'paint')
        box(x+s*w/2,(y+h)/2,z,.2,h-y,.19,SCARLET,'paint')

def screen(x,y,z,a=0,w=1.24,h=1.55):
    win(x,y,z,w,h,a,'a33c2b','ffcc7a','paper')

def paperlamp(x,y,z,length=.43,k=.29):
    if far:return
    light(x,y,z,k,'ff773f',True,False)
    rod((x,y+k*1.5,z),(x,y+length+.16,z),.038,INK,'brushed',n=4)

def lamp_a():
    block(0,-1.2,.38,0,4.88,4.58,'9da2ac','flagstone')
    lacquer(0,0,4.52,4.22,.32,3.44,3)
    hip(0,0,7.49,7.38,3.24,1.54)
    lacquer(0,0,3.92,3.72,3.73,7.36)
    hip(0,0,6.77,6.57,7.14,2.56,.44)
    turn(0,0,[(.25,9.8),(.34,10.16),(.17,10.43),(.22,10.73),(.048,11.72)],BRASS,'brushed',6 if far else 9)
    if not far:
        box(0,6.85,0,4.12,.12,3.94,BRASS,'paint')
        box(0,4.47,0,4.07,.11,3.94,SCARLET,'paint')
    deck(0,4.22,1.86,4.46,1.19,SCARLET)
    door(0,2.11,'287680',SCARLET,roundtop=False,lamp=0)
    for s in S:
        screen(1.51*s,1.58,2.11,w=.87,h=1.26)
        screen(.98*s,5.61,1.86,h=2.04)
        screen(1.96*s,5.75,-.88,s*90,1.11,1.53)
        screen(.98*s,5.79,-1.86,180,1.03)
        screen(2.26*s,1.68,1.06,s*90)
        paperlamp(2.9*s,2.61,3.23,.89,.34)
        paperlamp(2.29*s,6.36,2.68,.83,.245)
        if not far:
            block(2.24*s,-1.2,3.44,2.85,.25,.25,SCARLET,'paint',0)
            beam((s*2.24,2.29,2.85),(s*2.24,3.29,3.61),.145,BRASS,'paint')
            box(s*2.24,3.23,2.84,.31,.18,1.7,SCARLET,'paint')
    if not far:
        screen(0,1.64,-2.11,180,1.96)
        rug(-.78,5.16,3.189,1.49,1.63,'2b758c')

def lamp_b():
    block(0,-1.2,.16,-.17,8.91,6.5,'a7a4a8','flagstone')
    lacquer(0,-1.55,8.32,2.96,.12,3.83,4)
    hip(0,0,10.46,8.5,3.81,2.9)
    door(-3.05,-.07,TEAL,SCARLET,.15,0,False)
    if not far:
        for s in S:
            with b.at((4.16*s,0,1.42),(0,90,0)):
                rail(0,.16,0,2.89,SCARLET)
            box(s*1.06,6.79,0,.18,.39,1.66,BRASS,'paint')
            rod((1.52*s,6.79,0),(1.83*s,7.22,0),.219,NIGHT,'slate',.126)
    for x in (-4.16,-1.96,4.16):
        block(x,-1.2,3.84,2.92,.25,.27,SCARLET,'paint',.023)
        if not far:
            for y in (.3,3.17,3.54): box(x,y,2.92,.37,.15,.39,BRASS,'brushed')
    box(0,3.56,2.92,8.92,.45,.36,SCARLET,'paint')
    for x in (-1.04,1.04,3.12): screen(x,1.92,-.07,w=1.67,h=2.15)
    for s in S:
        screen(s*4.16,1.89,-1.55,s*90,1.32)
        screen(s*2.96,1.97,-3.03,180)
    for x in (-3.12,-.93,1.24,3.28): paperlamp(x,2.89,3.11,.58,.292)
    for x in (-.88,3.16):
        block(x,.15,.51,1.64,1.1,2.48,OAK,'planks',.043)
        for z in (.98,2.18):
            if not far:
                box(x,.642,z,1,.28,.94,RED,'fabric',.114)
                box(x,.644,z,1.021,.058,.956,BRASS,'fabric')
    block(1.15,.16,.71,1.69,1.1,1.83,SCARLET,'paint')
    box(1.15,.743,1.69,1.38,.17,2.08,WOOD,'planks',.039)
    if far:return
    for s in S:
        box(1.14+s*1.51,.212,1.67,.09,.036,2.71,BRASS,'fabric')
    for x in (-1.03,1.03): screen(x,1.86,-3.03,180,1.23,1.23)
    for i in range(3):
        box(-3.08+.57*(i-1),2.91,2.84,.53,1.05,.057,'38758e','fabric')
        box(-3.08+.57*(i-1),2.5,2.879,.53,.061,.032,BRASS,'fabric')
    box(1.14,.179,1.65,5.64,.03,2.76,'38758e','fabric')
    for x in (-.85,3.16):
        for z in (1.19,2.29):
            turn(1.14+(x-1.14)*.24,z,[(.089,.83),(.138,1.05),(.128,1.081)],PAPER,'tile',8)
    turn(1.14,1.62,[(.22,.83),(.32,1),(.276,1.29),(.19,1.34),(.245,1.39),(.066,1.43),(.089,1.52)],TEAL,'tile',12)
    rod((1.39,1.035,1.62),(1.7,1.39,1.62),.126,TEAL,'tile',.072)
    b.loft([((.92+.224*cos(a),1.149+.18*sin(a),1.62),.042,.042) for a in np.linspace(1.25,5,8)],'tile',TEAL,5)
    for x in (-3,1.15):
        w=1.84 if x<0 else 5.92
        for s in S:
            beam((x+s*(w*.5-.71),3.42,2.93),(x+s*w*.5,2.66,2.93),.154,SCARLET,'paint')



COPPER='cc7748'
STONE='9e9493'
SLAG='585568'

def drum(x,z,r,y,h,cone,windows):
    with b.at((x,0,z)):
        with b.collide(not far):
            b.lathe([(r,y),(r,h)],'basalt',STONE,8,smooth=False,phase=pi/8)
        roof_collision([(h-.08,r*1.12,r*1.12),(h+cone,.34*r,.34*r)])
        turn(0,0,[(r*1.14,h-.16),(r*1.1,h+.15),(r*.65,h+cone*.63),(r*.31,h+cone)],COPPER,'brushed',8 if far else 12,flat=True)
        for a,v in windows:
            with b.at(r=(0,a,0)): port(0,v,.9238*r)
        if far:return
        for v,t in [(max(y,.18),SLAG),(h-.46,SLAG),(h-.14,BRASS)]:
            turn(0,0,[(1.04*r,v-.1),(1.045*r,v+.14)],t,'brushed',12,flat=True)
        for i in range(6):
            with b.at(r=(0,i*60,0)):
                b.loft([((0,v,u),.106,.11) for v,u in [(h,r*1.13),(h+cone*.63,r*.65),(h+cone,r*.31)]],'brushed',BRASS,5,False)
        turn(0,0,[(r*.37,h+cone-.16),(r*.37,h+cone+.13)],SLAG,'brushed',10,flat=True)

def port(x,y,z,k=1):
    if far:
        pane(x,y,z+.05,k*.81,k*.81,'ff9b44',e=.88)
        return
    with b.at((x,y,z),(90,0,0),k):
        turn(0,0,[(.68,-.098),(.68,.14),(.54,.23)],BRASS,'brushed',10,flat=True)
        turn(0,0,[(.5,.23),(.5,.244)],'ff9e4e',n=10,e=.83)
        for s in S:
            box(s*.162,.255,0,.079,.076,.95,SLAG,'brushed')

def stackpipe(x,z,y,h,r):
    with b.at((x,0,z)):
        with b.collide(not far and y<1):
            turn(0,0,[(r*1.26,y),(r*.89,h-.65),(r*1.14,h)],'a75945','brick',6 if far else 10,flat=True)
        if far:return
        for v,w in [(y+(h-y)*.34,1.22),(y+(h-y)*.63,1.11),(h-.62,1.13),(h-.09,1.23)]:
            turn(0,0,[(r*w,v-.13),(r*w,v+.12)],SLAG,'brushed',10,flat=True)
        turn(0,0,[(r*.92,h+.03),(r*.91,h+.05)],'ff7928',n=9,e=.86)

def pipe(path,r):
    if far:return
    b.loft([(p,r,r) for p in path],'brushed',COPPER,8)
    for a,c in zip(path,path[1:]):
        if np.linalg.norm(np.subtract(a,c))>1:
            m=np.add(c,a)/2
            u=.086*np.subtract(c,a)/np.linalg.norm(np.subtract(a,c))
            rod(m-u,m+u,r*1.31,BRASS,'brushed',n=8)

def kiln_a():
    drum(-.44,-.32,2.86,-1.2,3.56,1.92,[(a,1.68) for a in (-135,-90,-45,45,90,180)])
    drum(-.44,-.32,2.18,3.82,7.69,2.44,[(a,6.19) for a in (-90,-45,0,45,90,180)])
    stackpipe(2.09,-1.53,-1.2,12.48,.64)
    stackpipe(2.66,-.19,-1.2,10.13,.45)
    stackpipe(-.44,-.32,10,11.17,.46)
    door(-.44,2.32,RED,BRASS)
    deck(-.44,4.94,1.65,2.97,1.13,SLAG)
    if far:return
    for q in range(8):
        with b.at((-.44,0,-.32),(0,22.5+45*q,0)):
            box(0,5.98,2.16,.19,2.81,.139,COPPER,'brushed')
    for s in S:
        beam((-.44+s*1.21,3.49,2.26),(-.44+s*1.21,4.86,2.69),.2,SLAG,'brushed')
    for i in range(12):
        with b.at((-.44,0,-.32),(0,i*30,0)):
            box(0,3.47,3.12,.32,.44,.24,BRASS,'brushed')
            rod((0,3.47,3.16),(0,3.47,3.31),.084,SLAG,'brushed',n=6)
    pipe([(-2.45,1.06,1.66),(-2.84,1.27,1.72),(-2.95,1.67,1.72),(-2.95,4.09,1.72),(-2.85,4.52,1.72),(-2.49,4.67,1.51),(-1.73,4.67,.81)],.179)
    pipe([(1.09,7,0),(2.53,7,0),(2.92,6.82,0),(3.12,6.43,0),(3.12,2.12,0),(2.98,1.69,0),(2.61,1.54,0),(1.98,1.54,0)],.21)
    for x in (-1.46,.58):
        block(x,-1.2,3.48,2.35,.32,.41,SLAG,'brushed',.045)
        for y in (.35,2.74):
            box(x,y,2.35,.41,.19,.5,BRASS,'brushed')

def bell(x,y,z,k):
    with b.at((x,y,z),k=k):
        turn(0,0,[(1,0),(.66,.46),(.49,1.36),(.16,1.62)] if far else
             [(1,0),(1.03,.126),(.84,.235),(.651,.57),(.54,1.19),(.48,1.4),(.27,1.58),(.16,1.61)],
             'e3a54d','brushed',7 if far else 14)
        if far:return
        for v,r in ((.18,.989),(.47,.747),(1.19,.578)):
            turn(0,0,[(r,v),(r-.022,v+.061)],'ffdf82','gold',14,cap=False)
        turn(0,0,[(.103,1.56),(.146,1.74),(.14,1.96)],SLAG,'brushed',8)
        turn(0,0,[(.08,-.3),(.193,-.19),(.112,.01)],SLAG,'brushed',8)
        for i in range(8):
            with b.at(r=(0,i*45,0)):
                with b.at((0,.845,.615),(-9,0,45)):
                    box(0,0,0,.205,.205,.052,SLAG,'brushed')

def kiln_b():
    drum(-2.01,-1.03,2.78,-1.2,4.68,2.35,[(a,2.03) for a in (-45,-90,180,135)])
    door(-2.01,1.534,RED,BRASS,lamp=-1)
    stackpipe(-3.95,-2.84,-1.2,9.11,.61)
    stackpipe(-2.6,-3.16,-1.2,8.33,.47)
    block(1.99,-1.2,4.23,-1.52,4.74,4.12,STONE,'basalt')
    block(2.07,4.01,4.49,.12,5.86,7.64,COPPER,'brushed')
    box(2.07,4.49,.12,6.19,.22,7.87,BRASS,'brushed',.065)
    for s in S:
        block(2.06+s*2.34,-1.2,4.11,3.22,.46,.56,SLAG,'brushed')
        with b.at((2.04+s*1.1,2.04,-3.58),(0,180,0)):
            port(0,0,0)
        if not far:
            beam((2.06+s*2.34,2.47,3.23),(2.06+s*.91,3.99,3.23),.27,COPPER,'brushed')
            for v in (.42,2.36,3.75):
                box(2.06+s*2.34,v,3.22,.59,.23,.69,BRASS,'brushed')
    block(2.05,-1.2,.16,2.1,4.95,3.78,'86808b','flagstone')
    bell(2.06,1.18,2.94,1.32)
    if far:
        stackpipe(3.44,-2.35,4.52,6.83,.65)
        pane(1.99,1.52,.61,2.51,2.31,'ff7036',e=.82)
        box(2.06,3.76,2.96,.75,.91,.74,BRASS,'brushed')
        return
    b.colbox((2.06,2.23,2.94),(2.22,2.17,2.24))
    box(2.06,3.79,2.96,4.86,.54,.58,SLAG,'brushed',.056)
    box(2.06,3.76,2.96,.75,.72,.74,BRASS,'brushed',.048)
    arch(1.99,.24,.46,3.29,3.24,.48,IRON,'brick')
    arch(1.99,.31,.74,2.73,2.81,.14,'ff6527',e=.94)
    for x in np.linspace(.91,3.05,7): box(x,1.65,.86,.15,2.87,.17,SLAG,'brushed')
    for x,k in [(-4.08,.76),(-3.12,.5)]:
        bell(x,.029,3.24,k)
        b.colbox((x,.6*k,3.24),(k,1.2*k,k))
    with b.at((4.36,0,-1.52),(0,90,0)):
        for s in S: port(1.02*s,2.19,0)
        box(0,.43,0,4.2,.39,.26,SLAG,'brushed')
        pipe([(-1.76,1.17,0),(-1.76,1.17,.42),(-1.36,.94,.45),(1.49,.94,.45),(1.72,1.2,.45),(1.72,3.35,.45),(1.53,3.61,.45),(-.68,3.61,.45),(-.68,3.61,0)],.128)
    for x in (.18,1.26,2.34,3.42,4.5):
        box(x,4.63,.12,.113,.12,8.05,COPPER,'brushed')
    stackpipe(3.44,-2.35,4.52,6.83,.65)
    light(-.3,3.16,3.98,.235)
    for u in (-1,1):
        for v in (.73,2.22,3.61):
            rod((2.06+u*2.34,v,3.41),(2.06+u*2.34,v,3.59),.094,BRASS,'brushed')
    b.mark('warm',(2,1.46,1.33))



MINT='92ffef'
STEM='e0d1eb'
PLUM='6e416c'

def cap(x,y,z,r,h,t):
    with b.at((x,y,z),k=(r,h,r)):
        roof_collision([(-.14,.87,.87),(.06,1,1),(.51,.89,.89),(.98,.24,.24)])
        n=10 if far else 18
        prof=[(.28,-.13),(.81,-.18),(1,-.04),(.93,.39),(.63,.79),(.23,.98),(.016,1)]
        if far:
            turn(0,0,[prof[i] for i in (1,2,3,4,6)],t,'fabric',n)
            return
        # Luminous underside under a rolled lip
        turn(0,0,prof[:3],'ffaddd','fabric',n,.45,cap=False)
        turn(0,0,prof[2:],t,'fabric',n,cap=False)
        turn(0,0,[(.043,.995),(.026,1.002)],t,'fabric',8)
        turn(0,0,[(1.006,-.046),(1.012,.024),(.983,.093)],'ed91c5','fabric',n,cap=False)
        for i in range(15):
            a=i*137.51
            f=.19+.58*((i*7)%15)/15
            R=np.interp(f,[v for u,v in prof[2:]],[u for u,v in prof[2:]])
            with b.at(r=(0,a,0)):
                k=.063+.054*(i%3==0)
                b.rock((0,f,R-.018),(k,k*.84,k*.54),'paint',MINT,1,.07,.93,1,emit=.68)

def stem(x,z,r,h):
    with b.at((x,0,z)):
        with b.collide(not far):
            turn(0,0,[(r*1.19,-1.2),(r,.2),(r*.9,h*.63),(r*1.1,h)],STEM,'plaster',8 if far else 16)

def crystal(x,z,k):
    if far:return
    with b.at((x,0,z),k=k):
        for i in (-1,0,1):
            b.loft([((i*.1,-.14,0),.16,.15),((i*.27,.78-.24*abs(i),0),.14,.15),((i*.37,1.16-.4*abs(i),0),.014,.015)],'paint',MINT if not i else '9081ff',5,False,emit=.59)
        b.colbox((0,.34,0),(.55,.88,.24))

def podwin(x,y,z,a,k=1):
    with b.at((x,y,z),(0,a,0),k):
        if far:
            pane(0,0,.103,.86,1.24,MINT,e=.78)
            return
        with b.at(r=(90,0,0),k=(1,1,1.29)):
            turn(0,0,[(.7,-.34),(.69,.11),(.56,.25)],PLUM,'paint',10)
            turn(0,0,[(.51,.23),(.48,.29),(.11,.351)],MINT,'paint',10,.78)
        for s in S:
            beam((s*.29,.52,.359),(-s*.29,-.52,.359),.079,PLUM,'paint')

def glow_a():
    stem(-.21,-.1,2.17,7.25)
    cap(-.21,7.14,-.1,3.71,4.44,'8146a7')
    stem(2.24,-1.01,1.05,3.68)
    cap(2.24,3.65,-1.01,1.67,1.84,'ce518c')
    door(-.21,2,'237c83',PLUM,lamp=0)
    if not far:
        for s in S:
            b.loft([((-.21+s*u,h,v),r,r) for u,h,v,r in [(1.29,-.17,1.89,.28),(1.16,.37,1.72,.21),(1.06,1.81,1.58,.136),(.59,2.41,1.81,.112),(0,2.63,1.94,.086)]],'paint',PLUM,6)
    for y,angles in [(1.79,(-61,55,146,208)),(4.85,(0,63,130,202,293))]:
        for a in angles:
            with b.at((-.21,0,-.1),(0,a,0)):
                podwin(0,y,2.01,a=0,k=1 if y<3 else 1.17)
    deck(-.21,3.52,1.62,3.32,1.48,'8d4d91')
    if not far:
        podwin(3.044,1.89,-.334,50,.76)
        for i in range(7):
            with b.at((-1.62+i*.47,3.74,3.19)):
                b.rock((0,.03,0),(.275,.13,.17),'paint','388e90',1)
                b.rock((0,.187,0),(.119,.145,.109),'paint','f696ce',1,emit=.37)
    crystal(-2.22,1.96,1.48)
    crystal(1.59,2.23,.99)
    light(-1.14,2,2.38,.202,MINT)
    if far:return
    for a in range(0,360,45):
        with b.at((-.21,0,-.1),(0,a,0)):
            b.loft([((0,v,u),.093,.093) for u,v in [(1.88,5.6),(2.25,6.41),(2.94,6.38),(3.67,6.98)]],'paint','ea93da',5)
    for s in S:
        light(-.21+s*2.58,5.48,1.44,.158,MINT,True,False)
        rod((-.21+s*2.58,5.73,1.44),(-.21+s*2.58,6.52,1.44),.043,PLUM,'paint')

def glow_b():
    stem(-1.44,-.55,2.57,4.33)
    cap(-1.44,4.32,-.55,3.79,3.47,'693d92')
    stem(2.54,-.66,1.61,3.29)
    cap(2.54,3.31,-.66,2.62,2.52,'3979af')
    door(-1.44,1.96,'327c85',PLUM,lamp=0)
    for a in (-65,-127,174,48):
        with b.at((-1.44,0,-.55),(0,a,0)):
            podwin(0,1.82,2.27,0)
    podwin(4.04,1.6,-.46,90)
    light(-2.42,2.24,2.16,.2,MINT)
    crystal(-3.77,1.61,1.73)
    if not far:
        with b.at((2.54,0,-.66),(0,155,0)):
            podwin(0,1.52,1.44,0,.86)
    block(2.26,-1.2,.78,2.77,4.41,1.54,PLUM,'paint',.11)
    if far:
        for i in range(6):
            box(.46+i*.716,1.45,2.93,.62,1.34,.72,[MINT,'e99aea',HONEY][i%3],'paint',e=.68)
        return
    for j in (-1,0,1):
        x=2.54+j*1.09
        rod((x,2.48,1.27),(x,3.25,1.27),.025,PLUM,'paint',n=4)
        b.rock((x,2.58,1.27),(.14,.23,.14),'paint',MINT,1,emit=.64)
    for i in range(7):
        with b.at((.51+i*.58,.436,3.56),(0,0,45)):
            box(0,0,0,.35,.35,.057,'b4639f','tile')
            box(0,0,.045,.139,.139,.044,MINT,'paint',e=.43)
    for row in (0,1):
        y=.81+row*.67
        box(2.26,y,3.14-.78*row,4.56,.17,.87,WOOD,'planks',.046)
        for i in range(6):
            jar(.45+i*.717,y+.09,3.13-row*.79,.64+.41*((i+row*2)%3)/2,['54f1e0','ff87c9','a2a2ff','ffe27b'][(i+row)%4],True)
    for s in S:
        box(2.26+s*1.96,1.16,2.38,.19,.72,.64,OAK)
    cap(-3.94,1.41,.48,1.07,1.1,'d85095')
    stem(-3.94,.48,.45,1.48)
    b.mark('cool',(2.26,1.29,3.74))



FELT='faf0d8'
SKY='387dc2'
SUN='ffba38'

def ger(x,z,r,y,h,rise,top=.23):
    with b.at((x,0,z)):
        n=8 if far else 16
        with b.collide(not far):
            b.lathe([(r,y),(r,h)],'fabric',FELT,n,smooth=False,phase=pi/n)
        roof_collision([(h-.05,r*1.14,r*1.14),(h+rise,r*top,r*top)])
        turn(0,0,[(r*1.13,h-.08),(r*1.08,h+.21),(r*top,h+rise)],FELT,'fabric',n,flat=True)
        turn(0,0,[(r*top*1.05,h+rise-.09),(r*top*1.05,h+rise+.22)],RED,'paint',n,flat=True)
        if far:return
        for v,t,w in [(h-.41,SKY,.235),(h-.62,SUN,.09),(max(y,.07)+.21,RED,.23)]:
            turn(0,0,[(r*1.018,v),(r*1.018,v+w)],t,'fabric',16,cap=False,flat=True)
        for i in range(16):
            with b.at(r=(0,i*22.5,0)):
                beam((0,h+.097,r*1.12),(0,h+rise+.052,r*top),.077,RED if i%2 else SUN,'fabric')
                if i%2:
                    box(0,(h+max(0,y))/2,r*.993,.108,h-max(y,0),.09,OAK)
                with b.at((0,h-.105,r*1.12),(0,0,45)):
                    box(0,0,0,.221,.221,.076,SKY if i%2 else RED,'fabric')

def banner(x,z,h,k,t):
    block(x,-1.2,h,z,.147,.15,WOOD,'planks',0)
    with b.at((x,h,z),k=k):
        def pt(u,v):
            return (.04+u*1.23,-.18-2.28*v-.24*u+.31*sin(u*pi)*v,.178*sin(u*5+v*1.8))
        if far:
            panels([[pt(u,v) for v in (0,1)] for u in (0,1)],t)
            return
        for v,j,c in ((0,.16,t),(.16,.23,SUN),(.23,.79,t),(.79,.87,SUN),(.87,1,t)):
            panels([[pt(u,a) for a in (v,j)] for u in np.linspace(0,1,7)],c)
        turn(0,0,[(.06,-.22),(.149,.03),(.023,.58)],BRASS,'gold',7)
        beam((0,-.18,0),(.96,-.36,-.13),.072,WOOD)

def roundwins(x,z,r,y,angles):
    for a in angles:
        with b.at((x,0,z),(0,a,0)):
            win(0,y,r*.975,.75,.95,trim=OAK,light='ffbd61',style='arch')

def steppe_a():
    ger(0,0,3.18,-1.2,3.14,1.67,.53)
    ger(0,0,1.76,4.58,7.06,2.22)
    banner(-2.79,2.32,10.61,1.18,RED)
    banner(2.27,2.71,8.79,1.09,SKY)
    roundwins(0,0,3.18,1.56,[-45,45,-113,113,180])
    roundwins(0,0,1.76,5.77,[-90,0,90,180])
    door(0,3.105,SKY,RED,roundtop=False)
    if far:return
    for s in S:
        b.loft([((s*u,v,0),r,r) for u,v,r in [(.22,9.44,.14),(.71,9.88,.146),(.96,10.69,.032)]],'marble',MILK,7)
    for x,z,h in [(-2.79,2.32,9.81),(2.27,2.71,8.68)]:
        def at(u):
            return (x*u,h+(9.35-h)*(1-u)-1.88*u*(1-u),z*u)
        for i in range(8):
            a,c=at(i/8),at((i+1)/8)
            beam(a,c,.042,MILK,'fabric')
            v=np.add(a,c)/2+[0,-.51,.11]
            b.tri([[a,c,v],[v,c,a]],None,None,'fabric',[SKY,RED,SUN,TEAL][i%4])
    for s in S:
        for v in (1.28,2.68,5.27,7.17):
            turn(-2.79 if s<0 else 2.27,2.32 if s<0 else 2.71,[(.125,v),(.125,v+.24)],RED if s>0 else SKY,n=7)
        beam((s*2.15,.11,2.18),(s*2.57,2.67,2.38),.102,WOOD)
    box(-1.38,2.52,2.96,1.16,.084,.12,WOOD)
    for s in S:
        box(-1.38+s*.34,2.51,2.72,.087,.109,.62,WOOD)
    rug(-1.38,2.48,2.983,.88,1.53,RED)

def loom():
    with b.at((2.44,0,3.16)):
        for s in S:
            block(1.51*s,-1.2,2.68,0,.22,.24,WOOD,'planks',.029)
        for v in (.4,2.42):
            box(0,v,0,3.69,.231,.28,OAK,'planks',.04)
        rug(0,1.49,.17,2.46,1.36,'c93d37')
        if far:return
        b.colbox((0,1.16,0),(2.91,2.31,.28))
        for s in S:
            box(s*1.51,.116,0,.34,.26,1.45,OAK,'planks',.034)
            beam((s*1.51,.12,-.61),(s*1.51,1.46,0),.151)
            for v in (.4,2.42):
                rod((s*1.51,v,.09),(s*1.51,v,.196),.123,BRASS,'brushed')
        for s in S:
            box(1.49*s,1.02,0,.284,.39,.299,RED,'paint')
            for j,t in enumerate((SUN,RED,SKY)):
                turn(1.05*s+j*.27*s,-.018,[(.12,2.51),(.12,2.81)],t,'fabric',8)
        rod((-1.78,1.48,.13),(1.78,1.48,.13),.098,WOOD,n=8)
        with b.detail():
            for i,u in enumerate(np.linspace(-1.2,1.2,31)):
                box(u,1.96,.08,.041,.98,.053,[SUN,MILK,MILK,SKY,MILK][i%5],'fabric')
        for s in S:
            for j,col in enumerate([SKY,MILK,SUN]):
                with b.at((s*(.72+.138*j),.81,.235),(0,0,45)):
                    box(0,0,0,.19,.19,.035,col,'fabric')

def steppe_b():
    ger(-1.57,-.86,3.08,-1.2,2.91,1.91)
    door(-1.57,2.15,RED,SKY,lamp=-1,roundtop=False)
    roundwins(-1.57,-.86,3.08,1.49,[-56,-110,169,95])
    shade(2.44,3.91,-.38,4.81,4.39,.72,SKY,SUN)
    for x in (.19,4.73):
        block(x,-1.2,4.01,-.37,.19,.18,OAK,'planks',0)
    banner(-4.55,1.36,6.72,1.06,RED)
    loom()
    if far:return
    # A knee brace and a narrow side panel close the outside corner.
    beam((4.73,2.05,-.37),(4.73,3.64,.85),.17,OAK)
    beam((4.73,2.05,3.87),(4.73,3.13,2.77),.17,OAK)
    with b.at((4.73,0,.71),(0,90,0)):
        box(0,3.26,0,2.35,.16,.2,WOOD)
        rug(0,3.24,0,1.83,2.64,SKY)
    light(.24,2.62,4,.177,hook=False)
    rod((.24,2.8,4),(.24,3.15,4),.044,OAK)
    box(2.44,3.84,-.36,4.94,.19,.18,WOOD)
    for s in S:
        beam((2.44+s*2.26,3.84,-.36),(2.44+s*2.26,3.08,3.91),.106,OAK)
    for j,t in enumerate([SKY,RED,SUN]):
        y=.23 if j<2 else .66
        x=-3.8+.57*j if j<2 else -3.51
        with b.at((x,y,2.81),(90,0,0)):
            turn(0,0,[(.284,-.76),(.284,.76)],t,'fabric',10)
            turn(0,0,[(.128,.76),(.131,.8)],MILK,'fabric',8)
            for v in S: turn(0,0,[(.29,v*.52),(.29,v*.52+.11)],BRASS,'fabric',10,cap=False)
    b.colbox((-3.5,.36,2.81),(1.09,.84,1.5))


def build(fn):
    global b,far
    name='hs_'+fn.__name__
    b=B(783)
    far=False
    fn()
    with b.far():
        far=True
        fn()
    def pts(*parts):
        return np.concatenate([d['p'] for part in parts for ds in part.values() for d in ds])
    p=pts(b.k,b.detv)
    v=p.reshape(-1,3)
    # Centre on the full envelope, carrying the anchors, collision and LOD together.
    lo,hi=v.min(0),v.max(0)
    offset=(hi+lo)*np.array([.5,0,.5])
    b.col=[q-offset for q in b.col]
    for part in (b.k,b.detv,b.farv):
        for ds in part.values():
            for d in ds: d['p']=d['p']-offset
    b.anchor={k:(np.array(v)-offset).tolist() for k,v in b.anchor.items()}
    nf=len(pts(b.farv))
    tall=name.endswith('_a')
    print(name,len(p),nf,len(np.concatenate(b.col)),(hi-lo).round(3),round(hi[1],3),len(b.anchor),flush=True)
    assert np.isclose(lo[1],-1.2) and (not tall or 9<=hi[1]<=13)
    assert np.all((hi-lo)[[0,2]]<=([8,8] if tall else [11,9]))
    assert len(p)<=24000 and nf<2200 and 0<len(b.anchor)<=4
    b.save(name,1.43,14)

if __name__=='__main__':
    only=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for fn in (down_a,down_b,north_a,north_b,sand_a,sand_b,lamp_a,lamp_b,
               kiln_a,kiln_b,glow_a,glow_b,steppe_a,steppe_b):
        if not only or fn.__name__.split('_')[0] in only or fn.__name__ in only:
            build(fn)

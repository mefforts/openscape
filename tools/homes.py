# -*- coding: utf-8 -*-
"""Fourteen doorways. Background Blender, no switches builds all.
Examples after the -- separator
  down_a sand_b                 rebuild a subset
  read review four sheet        render all four views from saved GLBs
  audit                         check saved geometry and markers
  review four sheet check       build, render and check
Draft skips the shade bake. Use read with review to leave GLBs untouched.
The review mode reads the actual exported game buffers.
"""
import os,sys,struct,json
from math import *
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,mathutils
from kit import B,hexc,norm,np,GAME,L as layers
import roomkit as R
from roomkit import (box,rod,lat,ball,slab,panel,gem,sun,star,line,band,face,art,up,
                     loop,ring,cut,disk,brass,honey,teal,red,oak,nut,ink,dark,sea,blue,
                     wine,iron,light,bone,rust,moss,lilac,P,F,G,M,S)
root=os.path.dirname(GAME)
pics=os.path.join(root,'pictures')
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
wood='ebbe97'
clay='f3ca9b'
copper='df8150'
aqua='6bfff1'
iris='8852ad'
saff='ffad27'
ice='bdeaff'
colors=[teal,red,saff,'2471ad',sea,wine,'df5333']
# wall paint, substrate, timbers, trim, field, embroidery, floor
pal={
'down':('ffebbb','plaster','773d2a','db8746','298270','fff0b1','dca87e'),
'north':('976562','planks','402538','bd7145','226078','8addda','c68964'),
'sand':('ffe1ae','plaster','993c2f','f39d49','167790','f8cf68','e9aa86'),
'steppe':('fce1af',F,'952d31','e98a32','205898','faca49','c38358'),
'lamp':('db725d','brick','492538','c64135','193f56','ffc964','c48874'),
'glow':('b09cd9','plaster','462558','a85985','2b5986','8cfff0','9475ae'),
'kiln':('5c5262','basalt','2d2534','cd6334','9e2830','ffc356','8f7e86')}
homes=[w+'_'+v for w in pal for v in 'ab']
def dims(k):
    w=k[:-2]
    return (4.88,4.88,3.38) if w in ('steppe','glow') else (4.6 if w=='lamp' else 5.6,4.8,
       dict(down=4.35,north=3.55,sand=3.7,lamp=5.98 if k=='lamp_a' else 4.6,kiln=4.85)[w])
def place(x,z,a=0,y=0,k=1):return b.at((x,y,z),(0,a,0),k)
def item(f,x,z,a=0,y=0,k=1):
    with place(x,z,a,y,k):f()
def ray(x,y,z,dx,dy,dz,w,c,l=P,d=None,v=0):
    with b.at((x+dx/2,y+dy/2,z+dz/2),(0,degrees(atan2(-dz,dx)),degrees(atan2(dy,hypot(dx,dz))))):
        box(0,0,0,hypot(dx,dy,dz),w,d or w,c,v,l)
def beam(p,q,w,c,l=P,d=None,v=0):ray(*p,*(np.array(q)-p),w,c,l,d,v)
def patch(points,c,l=P,e=0,toward=None):
    if toward is not None and np.dot(np.cross(np.subtract(points[1],points[0]),np.subtract(points[2],points[0])),toward)<0:points=points[::-1]
    face(points,c,l,e)
def flat(x1,x2,y1,y2,z,c,l=P):
    if x2-x1>1e-6 and y2-y1>1e-6:art([(x1,y1),(x2,y1),(x2,y2),(x1,y2)],z,c,l)
def arc(r,n=16,off=0):return [(r*cos(off+tau*i/n),r*sin(off+tau*i/n)) for i in range(n)]
def pairs(q):return zip(q,q[1:]+q[:1])
def tube(q,r,c,l=M,n=6,cap=True,e=0):
    b.loft([(p,r,r) for p in q],l,c,n,cap=cap,emit=e)
def hoop(x,y,z,r,t,c,n=20,l=M):
    # ring in XY, with continuous circular tube
    a=np.arange(n+1)*tau/n
    p=np.array([(x+r*cos(i),y+r*sin(i),z) for i in a])
    tube(p,t,c,l,6,False)
def marker(x,z,a,y=0,seat=False):
    with place(x,z,a,y):
        b.mark('seat' if seat else 'host',(0,0,0))
        b.mark('seatface' if seat else 'face',(0,0,1))
def polar(i):return place(0,0,i*22.5)
def circ(i,r):return (-sin(radians(i*22.5))*r,-cos(radians(i*22.5))*r)
def wallpos(i):
    if roundhouse:return place(*circ(i,D),i*22.5)
    return place(*[(0,-D),(-X,0),(0,D),(X,0)][i],i*90)

def window(x,y,w,h,n=12,lit=True,stained=False):
    # Fill a rectangular cut back to the polygon. Include all four corners.
    with place(x,0,y=y):
        a=w/2;d=h/2
        q=arc(1,n,pi/n if n==4 else 0)
        if n==4:q=[(np.sign(i),np.sign(j)) for i,j in q]
        shape=[(i*a,j*d) for i,j in q]
        for ((u,v),(s,t)),(p,f) in zip(pairs(q),pairs(shape)):
            a0=atan2(v,u)%tau;a1=atan2(t,s)%tau
            if a1<a0:a1+=tau
            def out(i,j):return (a*i/max(abs(i),abs(j)),d*j/max(abs(i),abs(j)))
            outer=[out(u,v)]+[(a*round(cos(m)*1.414),d*round(sin(m)*1.414)) for m in np.arange(pi/4,3*pi,pi/2) if a0+1e-5<m<a1-1e-5]+[out(s,t)]
            pts=[p]+outer+[f]
            for j in range(1,len(pts)-1):
                art([pts[0],pts[j],pts[j+1]],0,wall,wl)
            patch([(*p,.01),(*f,.01),(*f,-.32),(*p,-.32)],trim)
            beam((*p,.058),(*f,.058),.145,frame,P,.24,.022)
            beam((*p,.183),(*f,.183),.044,edge,M,.04)
        if not stained:art(shape,-.31,ice if way!='glow' else '80eafa',P,.5)
        if n==4:
            count=10 if stained else 3
            for i in range(count):
                for j in range(2):
                    xx=-a+w*(i+.5)/count;yy=d*(j-.5)
                    if stained:
                        c=['ff6845','feb643','35c3c2','ff3950','7d96ff'][(i+j*3)%5]
                        with place(xx,-.31,y=yy):
                            art(cut(w/count,d,0),0,c,P,.5)
                            gem(0,0,.015,.27,.46,light)
                if i:box(-a+w*i/count,0,-.14,.056,h,.08,frame)
            box(0,0,-.14,w,.065,.08,frame)
        else:
            for i in range(6 if n==6 else 4):
                m=i*tau/(6 if n==6 else 4)
                beam((a*.32*cos(m),d*.32*sin(m),-.12),(a*cos(m),d*sin(m),-.12),.067,frame)
            with b.at((0,0,-.12),k=(a,d,1)):hoop(0,0,0,.328,.045,trim,12)
        box(0,-d,.055,w+.42,.135,.59,trim,.031)
        if lit:b.mark('cool',(0,0,.48))
def door():
    b.mark('door',(0,0,.5))
    panel(0,1.31,.05,2.26,2.72,.12,frame,.36)
    panel(0,1.27,.13,1.94,2.56,.1,trim,.31)
    panel(0,1.23,.194,1.75,2.48,.068,frame,.3)
    for j in range(-3,4):
        h=2.408-.23*(abs(j)/3)**4
        box(j*.236,h/2,.24,.23,h,.063,field,.013)
    for i in S:
        box(1.052*i,1.09,.15,.19,2.18,.34,frame,.036)
        for y in (.28,1.99):box(1.052*i,y,.15,.226,.125,.363,trim,.018)
        for y in (.41,1.76):
            box(.57*i,y,.291,.591,.12,.045,iron,.01,M)
            for u in (.345,.746):R.pin(i*u,y,.32,.032)
    sun(0,1.82,.277,.36,frame,12)
    loop(0,1.82,.283,.337,.034,edge)
    star(0,1.82,.29,.265,edge)
    hoop(-.543,1.05,.367,.123,.028,brass,12)
    rod((-.543,1.155,.27),(-.543,1.155,.4),.058,brass)
    box(0,.028,.22,2.28,.056,.54,trim,.012)
def bay(i,w,windows):
    with wallpos(i):
        b.colbox((0,H/2,-.06),(w+.02,H,.12))
        left=-w/2
        for op in sorted(windows):
            x,y,a,d=op[:4]
            flat(left,x-a/2,0,H,0,wall,wl)
            flat(x-a/2,x+a/2,0,y-d/2,0,wall,wl)
            flat(x-a/2,x+a/2,y+d/2,H,0,wall,wl)
            window(*op)
            left=x+a/2
        flat(left,w/2,0,H,0,wall,wl)
        front=i==(8 if roundhouse else 2)
        if front:door()
        for y,h,z,c in [(.18,.36,.065,frame),(.38,.076,.115,trim),(H-.15,.3,.115,frame),(H-.34,.067,.105,trim)]:
            box(0,y,z/2,w,h,z,c)
        if roundhouse:
            box(-w/2,H/2,.062,.123,H,.142,frame,.021)
            if way=='steppe' and not windows and not front:
                for j in range(6):
                    for sg in S:
                        yy=.3+j*.447
                        beam((-w/2,yy,.06),(-w/2+w*.5,yy+.76*sg,.06),.053,trim) if 0<=yy+.76*sg<=H else None
                        if 0<=yy+.76*sg<=H:beam((w/2,yy,.06),(0,yy+.76*sg,.06),.053,trim)
                for j in range(5):gem(0,.61+.447*j,.113,.118,.16,red)
            return
        for x in np.linspace(-w/2+.115,w/2-.115,5):
            if front and abs(x)<1:continue
            if any(abs(x-a[0])<a[2]/2+.21 for a in windows):continue
            box(x,H/2,.098,.218,H,.215,frame,.036)
            for y in (.49,H-.55):
                box(x,y,.12,.302,.176,.276,trim,.028,M if way=='kiln' else P)
                gem(x,y,.263,.121,.12,edge)
            if way not in ('sand','lamp'):
                for sg in S:
                    if abs(x+sg*.94)<w/2 and not any(abs(x+sg*.68-a[0])<a[2]/2+.37 for a in windows):
                        beam((x,H-1.18,.101),(x+.94*sg,H-.16,.101),.159,frame,P,.15,.023)
        if way in ('north','kiln'):
            for y in np.arange(.54,H-.4,.39 if way=='north' else .82):
                a=-w/2
                for x,u,d,h,*_ in sorted(windows):
                    if abs(y-u)<h/2:
                        flat(a,x-d/2,y,y+.023,.009,frame)
                        a=x+d/2
                flat(a,w/2,y,y+.023,.009,frame)
        if way in ('sand','lamp'):
            y=.77
            flat(-w/2,w/2,.31,y,.025,field,'tile')
            for t in (.44,.78):box(0,t,.053,w,.07,.08,trim)
            for x in np.arange(-w/2+.21,w/2,.39):gem(x,.605,.036,.22,.218,edge)
def ground():
    # Single surface, including the two recessed floors.
    l={'sand':'tile','kiln':'flagstone'}.get(way,'planks')
    if roundhouse:
        q=[(*circ(i+.5,D/cos(pi/16)),) for i in range(16)]
        with b.collide():patch([(x,0,z) for x,z in q],floor,l,toward=(0,1,0))
        return
    def rect(x0,x1,z0,z1):
        with b.collide():face([(x0,0,z1),(x1,0,z1),(x1,0,z0),(x0,0,z0)],floor,l)
    if key in ('sand_a','lamp_b'):
        x,z,a,d=(.0,-2.56,2.48,1.86) if key=='sand_a' else (0,-.41,1.74,1.92)
        rect(-X,x-a,-D,D);rect(x+a,X,-D,D)
        rect(x-a,x+a,-D,z-d);rect(x-a,x+a,z+d,D)
        with place(x,z):recess(a,d)
    else:rect(-X,X,-D,D)
def roof():
    if roundhouse or way=='sand':
        top=5.92 if way=='sand' else 5.39
        n=16
        if roundhouse:levels=[(D/cos(pi/n),H)]
        else:levels=[(4.55,H)]
        if way=='sand':levels.extend([(4.14,4.5),(3.3,5.14),(2.16,5.65),(1.02,top)])
        elif way=='glow':levels.extend([(4.39,4.36),(3.11,5.04),(1.04,top)])
        else:levels.append((1.65 if key=='steppe_a' else 1.14,top))
        def pt(i,j):
            r,y=levels[j];x,z=circ(i+.5,r)
            return (x,y,z)
        for i in range(n):
            if not roundhouse:
                def border(k):
                    x,_,z=pt(k,0);m=max(abs(x)/X,abs(z)/D)
                    return (x/m,H,z/m)
                p,q=border(i),border(i+1)
                seq=[p]
                if abs(abs(p[0])-abs(q[0]))>.01 and abs(abs(p[2])-abs(q[2]))>.01:
                    seq.append((copysign(X,p[0]),H,copysign(D,p[2])))
                seq.extend([q,pt(i+1,0),pt(i,0)])
                patch(seq,clay,'plaster',toward=(0,-1,0))
            for j in range(len(levels)-1):
                a,d,e,f=pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)
                c={'sand':clay,'steppe':'ffdc99','glow':['80469a','ac669e'][i%2]}[way]
                if key=='sand_a' and (j==1 or j==2 and i%2):
                    # star-shaped hole cut into the planar panel, with a luminous backing

                    mid=np.mean([a,d,e,f],0)

                    far=[(p*(4-t)+q*t)/4 for p,q in pairs(list(map(np.array,[a,d,e,f]))) for t in range(4)]
                    near=[mid+(p-mid)*(.55 if m%2==0 else .236) for m,p in enumerate(far)]
                    for m in range(16):
                        h1,h2=near[m-1],near[m]
                        patch([far[m-1],far[m],h2,h1],c,wl,toward=(0,-1,0))
                        patch([h1,h2,mid],light,P,.82,(0,-1,0))
                elif key=='glow_a' and j==0 and i==15:
                    p,q,r,s=[np.array(t) for t in (a,d,e,f)]
                    center=(p+q+r+s)/4
                    inner=[center+.69*(t-center) for t in (p,q,r,s)]
                    for (u,v),(g,h) in zip(pairs([p,q,r,s]),pairs(inner)):
                        patch([u,v,h,g],c,F,toward=(0,-1,0));beam(g,h,.135,frame,P,.27,.023)
                    patch(inner,aqua,P,.5,(0,-1,0))
                    for l,m in [(0,1),(1,2)]:beam((inner[l]+inner[m])*.5,(inner[l-2]+inner[m-2])*.5,.063,trim)
                else:patch([a,d,e,f],c,F if way!='sand' else wl,toward=(0,-1,0))
                beam(a,f,.115 if way!='glow' else .21,trim if way!='glow' else 'e18aba',P,v=.028)
                if j==0 or j==len(levels)-2:beam(a,d,.14,frame)
            beam(pt(i,-1),pt(i+1,-1),.165,trim)
        patch([pt(i,-1) for i in range(n)],field,P,toward=(0,-1,0))
        return
    if way in ('lamp','kiln'):
        face([(-X,H,-D),(X,H,-D),(X,H,D),(-X,H,D)],wood if way=='lamp' else wall, 'planks' if way=='lamp' else wl)
        for z in np.linspace(-D+.16,D-.16,6):
            box(0,H-.135,z,2*X,.27,.24,frame,.036)
            box(0,H-.27,z,2*X,.04,.125,trim)
        return
    boat=key=='north_b'
    q=[(-X,H),(0,5.89),(X,H)] if not boat else [(X*sin(t*pi/12),H+2.4*cos(t*pi/12)) for t in range(-6,7)]
    for sg in S:
        with place(0,-sg*D,90-90*sg):art(q,0,wall,wl)
    for (x,y),(u,v) in zip(q,q[1:]):
        patch([(x,y,-D),(u,v,-D),(u,v,D),(x,y,D)],wood if way=='down' else 'ae7660','planks',toward=(0,-1,0))
        for z in np.linspace(-D+.16,D-.16,7 if boat else 5):
            beam((x,y-.09,z),(u,v-.09,z),.262,frame,P,.219,.032 if not boat else 0)
            beam((x,y-.195,z),(u,v-.195,z),.088,trim,P,.114)
    box(0,5.68,0,.42,.47,D*2,frame,.048)
    if not boat:
        for z in (-2.32,2.32):box(0,H-.036,z,X*2,.24,.24,frame,.035)
def shell(ops):
    ground()
    for i in range(16 if roundhouse else 4):
        bay(i,2*D*tan(pi/16) if roundhouse else 2*(D if i%2 else X),ops.get(i,[]))
    roof()

def carpet(x,z,w,d,c,a=0,y=.016,style=0):
    with up(x,y,z,a):
        for i,(off,col) in enumerate([(0,frame),(.061,c),(.158,edge),(.196,c),(.27,field if c!=field else wine)]):
            art(cut(w-off*2,d-off*2,.17),.002*i,col,F)
        for sg in S:
            for u in np.arange(-w*.5+.34,w*.5-.23,.258):
                gem(u,sg*(d/2-.112),.01,.115,.078,edge)
            for u in np.arange(-d*.5+.38,d*.5-.22,.33):
                gem(sg*(w/2-.118),u,.01,.083,.15,edge)
        r=min(w,d)*.32
        for s,t in ((1,edge),(.944,c),(.69,frame),(.65,edge),(.59,c)):
            gem(0,0,.016-.006*s,2*r*s,2*r*s,t)
        if style: R.rosette(0,0,.019,r*.44,edge,c,trim)
        else:star(0,0,.019,r*.48,edge)
        for i in S:
            for j in S:
                gem(i*w*.286,j*d*.29,.011,.47,.46,trim)
                gem(i*w*.286,j*d*.29,.013,.33,.31,c)
def puff(x,y,z,w,h,d,c,a=0):
    with place(x,z,a,y):
        b.loft([((0,h*t,0),w*s,d*s) for s,t in [(.37,-.5),(.5,-.22),(.49,.26),(.35,.5)]],F,c,12,sq=.46)
        box(0,.01,0,w*1.008,.026,d*.95,edge,.006,F)
def cot(x,z,a=0,y=0,c=None):
    with place(x,z,a,y):
        b.colbox((0,.34,0),(2.35,.68,1.27))
        for i in S:
            box(1.112*i,.366,0,.16,.732,1.36,frame,.038)
            box(1.112*i,.75,0,.206,.113,1.41,trim,.023)
        box(0,.312,0,2.2,.243,1.32,frame,.048)
        puff(0,.487,0,2.194,.28,1.28,bone)
        puff(-.765,.719,0,.537,.225,1.02,light,7)
        box(.324,.636,0,1.436,.137,1.353,c or field,.03,F)
        box(.324,.478,.66,1.429,.401,.078,c or field,.017,F)
        box(-.316,.708,0,.242,.109,1.38,trim,.022,F)
        band(.324,.339,.701,1.4,.029,edge)
        for j in range(6):gem(-.236+.224*j,.51,.701,.156,.194,edge)
        b.mark('bed',(0,0,1.39 if y else 1.19))
def lightdrop(x,y,z,top,k=1,c=light,mark=True):
    rod((x,y,z),(x,max(top,H if way in ('kiln','lamp') else 5.35 if roundhouse else 5.83),z),.022,frame)
    with place(x,z,y=y,k=k):
        lat(0,0,0,[(.127,-.301),(.251,-.167),(.257,.127),(.161,.26)],c,10,P,.96)
        for sg in S:
            lat(0,.249*sg,0,[(.191,-.052),(.2,.047),(.122,.084)],frame,10,M)
            disk(0,.261*sg,0,.202,.027,brass,10)
        if way=='lamp':
            for h in [-.14,-.01,.123]:disk(0,h,0,.264,.016,red,10,P)
            lat(0,-.62,0,[(.064,0),(.03,.24),(.07,.302)],red,7,F)
        else:
            for i in range(4):
                with place(0,0,i*90):box(0,0,.224,.04,.45,.065,brass)
        if mark:b.mark('warm',(0,-.38,.08))
def furnace(x,z,a=0,k=1):
    with place(x,z,a,k=k):
        b.colbox((0,.615,0),(1.22,1.23,1.13))
        lat(0,0,0,[(.72,0),(.75,.134),(.67,.206),(.54,.244),(.649,.388),(.644,1.034),(.55,1.18)],frame,12,M)
        for h in (.219,.359,1.016,1.176):lat(0,h,0,[(.667,0),(.694,.048),(.659,.091)],copper,12,M)
        lat(0,1.251,0,[(.592,0),(.496,.132),(.204,.189),(.168,.41),(.161,(5.39 if key=='steppe_a' else 4.81)/k-1.25)],iron,12,M)
        for h in (1.55,1.72,2.84,3.01):disk(0,h,0,.197,.073,copper,12)
        for i in range(-2,3):
            with place(0,0,i*30):
                panel(0,.708,.632,.315,.559,.058,copper,.085,M)
                panel(0,.708,.666,.268,.484,.032,ink,.079)
                with place(0,.686):art([(x,y+.708) for x,y in cut(.216,.411,.064)],0,'ff6419',P,1.31)
                box(0,.707,.699,.029,.444,.034,iron)
                gem(.064,.659,.703,.048,.188,light)
        b.mark('warm',(0,.79,1.021))
    with place(x,z,a):b.mark('hearth',(0,0,k*.81+.64))
def chest(x,z,a=0,c=None):
    with place(x,z,a):
        box(0,.38,0,1.64,.685,.813,c or field,.046)
        box(0,.738,0,1.716,.184,.87,trim,.036)
        box(0,.078,0,1.686,.156,.834,frame,.027)
        for sg in S:
            box(.62*sg,.416,0,.111,.832,.876,frame,.022,M)
            for h in (.211,.606):R.pin(.62*sg,h,.444,.036)
            gem(.376*sg,.414,.411,.29,.298,edge)
            gem(.376*sg,.414,.412,.21,.223,trim)
        panel(0,.593,.453,.185,.33,.046,brass)
        hoop(0,.436,.493,.074,.016,brass,10)
        b.colbox((0,.415,0),(1.68,.83,.84))
def keepsake(x,y,z,j):
    # Painted lockets, standing on small wooden feet
    with place(x,z,y=y):
        slab(0,.03,0,.288,.06,.154,frame,.031)
        sun(0,.164,.034,.137,brass,10)
        sun(0,.164,.036,.11,field,10)
        if j%3==0:star(0,.164,.041,.09,light)
        elif j%3==1:
            sun(0,.164,.04,.084,edge,6)
            gem(0,.164,.044,.082,.137,red)
        else:
            sun(0,.164,.039,.083,light)
            sun(.032,.189,.041,.069,field)
        hoop(0,.164,0,.131,.019,brass,12)
        hoop(0,.315,0,.032,.01,brass,8)
        b.mark('find',(0,.164,.05))
def desk(x,z,a,w=2.56,kind='',found=True):
    with place(x,z,a):
        R.feet(w-.35,.731,.83,.146,frame)
        box(0,.706,0,w-.17,.192,.82,frame,.033)
        box(0,.853,0,w,.129,1.05,trim,.031)
        b.colbox((0,.459,0),(w,.918,1.009))
        if found:keepsake(w*.33,.918,.306,homes.index(key))
        with place(-.42,0,y=.919):R.runner(.61,0,1.053,.5,field)
        if kind=='ink':
            for i in range(3):
                with b.at((-.21,.957+i*.115,-.236),(0,-7+12*i,90)):
                    rod((0,-.586,0),(0,.586,0),.078,bone,n=9,l=P)
                    for t in (-.39,.39):rod((0,t-.039,0),(0,t+.039,0),.084,red)
            R.jug(-.86,.936,.235,blue)
            for i in range(3):rod((-.86,1.151,.235),(-.861+i*.123,1.571,.235),.02,honey)
        elif kind=='meal':
            for i in range(3):
                x=-.69+.31*i
                disk(x,.934,.117,.164,.031,teal)
                ball(x,.999,.117,.116,.076,.108,[rust,moss,honey][i],7)
            R.jug(.47,.922,-.195,blue,1.54)
            R.mug(-.91,.921,-.23)
def back():
    j=homes.index(key)
    if roundhouse:
        with polar(6):
            chest(0,-4.263,c=wine)
            R.jug(-.36,.83,-4.27,teal,1.5)
            R.candle(.24,.83,-4.153,.3)
            lightdrop(0,2.46,-4.05,3.84,.925,saff)
        with polar(10):
            item(R.armchair,0,-4.016)
            marker(0,-3.95,0,.517,True)
        with polar(7):item(R.shelf_books if j%2 else R.shelf_goods,0,-4.408)
        with polar(9):item(R.plant,0,-4.21)
        return
    with wallpos(2):
        side=1
        with place(0,0,k=(side,1,1)):
            item([R.shelf_jars,R.shelf_goods,R.shelf_books][j%3],2.37,.469)
            if key!='lamp_a':
                item(R.armchair,-2.29,.875,-16)
                marker(-2.311,.955,-16,.517,True)
                item(R.plant,3.621 if key=='lamp_b' else -3.621,.75)
            if X>5:
                item(R.wardrobe if j%2 else R.clock,4.153,.544)
            lightdrop(1.44,2.545,.835,H+.01,.863,saff)
            if key!='lamp_a':
                for u in (-2.87,-2.08):
                    panel(u,2.23,.223,.714,1.075,.08,frame)
                    panel(u,2.23,.274,.61,.943,.052,field)
                    R.rosette(u,2.236,.304,.257,edge,trim,frame)
                    line(u-.21,2.623,u+.22,2.623,.31,.031,trim)
        carpet(0,1.315,2.48,1.52,wine,style=1)
def scaffold(x0,x1,z,h,stair=False):
    # gallery along rear wall
    w=x1-x0;z0=-D
    with b.collide():box((x0+x1)/2,h-.143,(z0+z)/2,w,.286,z-z0,wood,.036,'planks')
    box((x0+x1)/2,h-.118,z,w,.33,.242,frame,.038)
    for x in (x0+.13,x1-.134):
        box(x,h*.5,z-.128,.234,h,.256,frame,.039)
        for t in (.3,h-.34):box(x,t,z-.128,.316,.17,.324,trim,.021)
        beam((x,.67*h,z-.13),(x+copysign(.829,(x0+x1)/2-x),h-.213,z-.13),.134,frame)
    lo=x0+(.0 if stair else 1.05);hi=x1-(1.65 if stair else 0)
    rail(lo,hi,z,h)
    if not stair:
        with place(x0,z,-90,h):rail(z0-z,0,0,0)
        for i in S:
            x=x0+.52+i*.407
            beam((x,0,z+.973),(x,h+.48,z-.023),.113,oak,P,v=.021)
        for i in range(10):
            y=.219+i*.26
            box(x0+.52,y,z+.973-(.996*y/(h+.48)),.89,.091,.146,honey,.019)
        with b.at((x0+.52,h/2,z+.548),(-degrees(atan2(.996,h+.48)),0,0)):b.colbox((0,0,0),(.94,h+.11,.13))
    else:
        run=4.817;x=x1-.884
        for i in range(15):
            u=z+run*(i+.5)/15;y=h*(15-i)/15
            box(x,y-.111,u,1.601,.221,run/15+.018,frame,.022)
            box(x,y-.031,u+.033,1.606,.064,run/15+.027,trim,.014)
            if i%3==0:box(x-.798,y+.346,u,.112,.995,.119,frame,.017)
        for sg in S:
            beam((x+sg*.753,h-.18,z),(x+sg*.753,-.149,z+run),.262,frame)
        beam((x-.796,h+.86,z),(x-.796,.86,z+run),.115,trim,P,v=.026)
        with b.at((x,h*.5-.085,z+run/2),(degrees(atan2(h,run)),0,0)):
            b.colbox((0,0,0),(1.623,.156,hypot(h,run)+.12))
            b.colbox((-.794,.45,0),(.1,.98,hypot(h,run)))
def rail(lo,hi,z,h):
    for i,x in enumerate(np.linspace(lo+.06,hi-.06,ceil((hi-lo)*2.85)+1)):
        box(x,h+.448,z,.123 if i%3==0 else .073,.916,.117,frame,.014 if i%3==0 else 0)
        if i%3==0:box(x,h+.719,z,.157,.113,.163,brass)
    for t in (.191,.862):box((lo+hi)/2,h+t,z,hi-lo,.117,.154,trim,.025)
    b.colbox(((lo+hi)/2,h+.44,z),(hi-lo,.88,.139))

def oven():
    with place(-1.67,-3.87):
        b.colbox((0,1,0),(2.62,2,1.689))
        box(0,.362,0,2.79,.724,1.727,'aa5940',.08,'brick')
        box(0, .741,.116,2.958,.171,1.974,'dda375',.041,'flagstone')
        box(0,2.99,-.285,1.407,4.38,1.1,'c6714a',.062,'brick')
        b.loft([((0,h,0),w,w*.686) for h,w in [(.81,1.318),(1.4,1.298),(1.9,1.107),(2.42,.659),(2.65,.322)]],'plaster',clay,16,sq=.74)
        panel(0,1.306,.879,1.577,1.046,.157,ink,.32)
        for j in range(11):
            a=j*pi/10
            with b.at((.868*cos(a),1.151+.743*sin(a),.931),(0,0,18*j)):
                box(0,0,0,.288,.236,.292,[oak,'c55c37',honey][j%3],.031)
        for i in S:box(.868*i,.918,.931,.284,.215,.298,oak,.03)
        panel(0,1.205,.967,1.372,.745,.029,'c62612',.29)
        for i in range(-3,4):
            x=i*.169
            b.loft([((x+dx,.83+y*(1-.049*i*i),1.002),r,r*.5) for y,r,dx in [(0,.09,0),(.21,.14,0),(.43,.073,.066),(.706,.009,-.047)]],P,'ff6512',7,emit=1.35)
        b.mark('warm',(0,1.34,1.395));b.mark('hearth',(0,0,1.82))
        box(0,2.526,.292,1.855,.137,.469,oak,.026)
        for j in range(4):R.jug((j-1.5)*.421,2.595,.308,colors[j],1.1)
        for sg in S:ball(sg*1.059,.946,.683,.253,.159,.248,honey,9)
    with place(.296,-2.543,-26):
        lat(0,0,0,[(.391,0),(.633,.475),(.564,.532)],honey,16,'thatch')
        for h in (.128,.231,.343,.467):disk(0,h,0,.426+.467*h,.044,oak,16,P)
        puff(0,.526,0,1.137,.19,1.097,red)
        ball(.04,.763,0,.489,.323,.341,bone,12,'feather')
        ball(.107,.764,.237,.338,.212,.139,'f3d7a6',10,'feather')
        b.loft([((u,h,0),r,r) for u,h,r in [(-.203,.79,.229),(-.344,1.05,.147),(-.328,1.29,.119),(-.459,1.532,.124)]], 'feather',bone,10)
        ball(-.498,1.544,0,.217,.182,.178,bone,10)
        rod((-.603,1.53,0),(-.913,1.451,0),.11,rust,.054,8,P)
        for sg in S:
            ball(-.546,1.586,.164*sg,.038,.046,.026,ink,7)
            ball(-.559,1.599,.186*sg,.013,.014,.011,light,6)
        b.colbox((0,.376,0),(1.021,.75,.99))
def down_a():
    shell({0:[(-4.16,2.21,1.811,2.093,4)],1:[(-.369,2.183,2.81,2.244,4)],3:[(1.17,2.211,1.616,2.12,4,False)]})
    scaffold(0.912,X,-1.787,2.57)
    cot(3.851,-3.981,y=2.57,c=red)
    oven()
    item(R.shelf_jars,2.651,-4.288);item(R.shelf_goods,4.256,-4.278)
    item(R.plant,-4.527,-3.788)
    with place(-3.172,-.852,78,k=(1.294,1,1.12)):
        R.table_long()
    with place(-4.982,.028,90):
        chest(0,0);keepsake(0,.83,.267,0)
    carpet(-.212,.299,4.527,3.412,red,6)
    item(R.barrels,4.556,.312)
    lightdrop(-3.258,2.647,-.483,4.83,1.276)
    lightdrop(2.618,1.94,-3.248,2.417,.834)
    marker(2.79,.81,-58)
def honeyjar(x,y,z,k):
    with place(x,z,y=y,k=k):
        lat(0,0,0,[(.155,0),(.197,.064),(.201,.329),(.142,.409),(.148,.468)],'e05d02',10,P,.16,True)
        disk(0,.419,0,.165,.076,oak,10,P)
        lat(0,.454,0,[(.204,0),(.147,.073)],bone,10,F)
        sun(0,.219,.206,.103,light,6);gem(0,.219,.209,.087,.142,frame)
        line(-.135,.279,-.135,.336,.154,.023,bone)
def down_b():
    shell({0:[(-2.48,2.613,3.974,3.26,6)],1:[(.16,2.298,2.185,2.03,4)],3:[(-.428,2.32,1.94,1.862,4,False)]})
    with place(2.207,-4.425):
        panel(0,2.081,0,4.51,3.196,.344,frame,.312)
        panel(0,2.081,.184,4.336,3.037,.167,honey,.297)
        panel(0,2.081,.271,4.112,2.859,.092,ink,.286)
        for u in range(-5,6):
            for v in range(-2,3):
                x=.329*u;y=1.977+(.5*(u%2)+v)*.382
                c=['ffa914','e77111','9a3f14','ffdc62','812f23'][int(b.r.integers(5))]
                with place(x,.361,y=y):
                    art(arc(.216,6),0,oak)
                    art(arc(.185,6),.006,c,P,.38)
                    if (u+v)%5==0:
                        ball(0,.016,.046,.107,.071,.046,ink,6)
                        box(-.012,.021,.085,.052,.112,.029,saff)
                        for sg in S:gem(.059*sg,.086,.083,.096,.116,bone)
        # glare on the observation glass, glass kind in the game
        # (no pane: the game draws glass solid, and the bees would be hidden)
        for x in (-1.726,.686,.872):line(x,1.409,x+.531,2.644,.514,.04 if x<.8 else .126,light)
        for x in (-2,-.664,.664,2):box(x,2.082,.534,.083,2.866,.094,trim,.018)
        b.colbox((0,1.862,.247),(4.496,3.724,.536))
        lightdrop(1.81,3.404,.836,4.64,.87,saff)
    desk(-2.444,-3.807,0,3.913)
    for j in range(7):honeyjar(-4.021+j*.518,.918,-4.004,1+.416*(j%3==1))
    for j in range(3):honeyjar(-3.645+j*.562,.922,-3.527,.833)
    cot(4.615,.47,-90)
    furnace(-4.618,-1.29,62)
    carpet(.184,-.193,5.138,4.06,'bd4726',-6,style=1)
    item(R.plant,4.613,-2.421);item(R.barrels,-4.563,1.71)
    lightdrop(-.557,3.04,-2.775,5.78,.859,saff)
    item(R.shelf_jars,4.995,2.621,-90)
    item(R.plant,-.046,-3.477)
    marker(1.732,-2.235,-21)


def init(k):
    global b,key,X,D,H,way,roundhouse,wall,wl,frame,trim,field,edge,floor
    key=k;way=k[:-2];X,D,H=dims(k);roundhouse=way in ('steppe','glow')
    wall,wl,frame,trim,field,edge,floor=pal[way]
    b=R.b=B(410+homes.index(k))
def finish(k,ao):
    # Give broad walls and floors enough vertices for a soft AO gradient.
    if not k.endswith('spin'):
        large=[d for d in b.k['s'] if len(d['p'])<=16 and np.ptp(d['p'],axis=(0,1)).max()>3.2 and np.sort(np.ptp(d['p'],axis=(0,1)))[1]>1.65]
        b.refine({'s':large},2.42)
    b.farv={}
    count=0
    for part in [b.k,b.detv]:
        for kind,ds in part.items():
            for d in ds:
                p=d['p'];cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
                flip=(cross*d['n'].mean(1)).sum(1)<0
                keep=np.linalg.norm(cross,axis=1)>1e-8
                for v,t in d.items():
                    if flip.any():t=t.copy();t[flip]=t[flip,::-1]
                    d[v]=t[keep]
                count+=sum(keep)
                assert (d['u2'][...,0]>0).all()
                c=d['c'][...,:3];c*=np.minimum(1,.748/np.maximum(c.max(2,keepdims=True),.001))
            part[kind]=[d for d in ds if len(d['p'])]
    print('SOURCE',k,count,flush=True)
    if 'count' in args:return
    b.save('in_'+k,0 if 'draft' in args else ao,12,ground=False)
def build(k):
    init(k);globals()[k]();back();special();finish(k,1.04)
    if k=='sand_b':
        init(k);orrery();finish(k+'_spin',.48)
def read(k):
    raw=open(os.path.join(GAME,'models','in_'+k+'.glb'),'rb').read()
    n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+n])
    def acc(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
        return np.frombuffer(raw,{5126:'<f4',5125:'<u4',5121:'u1'}[a['componentType']],offset=28+n+v['byteOffset'],count=v['byteLength']//(1 if a['componentType']==5121 else 4)).reshape(a['count'],-1)
    data=[];marks={}
    for nd in doc['nodes']:
        if 'mesh' not in nd:marks[nd['name'][3:]]=nd['translation'];continue
        for p in doc['meshes'][nd['mesh']]['primitives']:
            data.append((nd['name'],acc(p['indices']).reshape(-1,3),{v:acc(i) for v,i in p['attributes'].items()}))
    return data,marks
def review(k):
    from mathutils import Vector
    init(k)
    sc=bpy.context.scene
    for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
    sc.render.engine='CYCLES';sc.cycles.samples=3 if 'draft' in args else (6 if not ('night' in args or 'reverse' in args) else 4)
    sc.cycles.use_denoising=True;sc.cycles.max_bounces=3
    sc.render.resolution_percentage=100
    sc.render.resolution_x=next((int(t[2:]) for t in args if t.startswith('w=')),512 if 'draft' in args else 864)
    if 'four' in args and ('night' in args or 'reverse' in args):sc.render.resolution_x=min(sc.render.resolution_x,448)
    sc.render.resolution_y=int(sc.render.resolution_x*.6667)
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.world.color=(0,0,0);sc.world.use_nodes=False
    def add(n,dt):
        o=bpy.data.objects.new(n,dt);sc.collection.objects.link(o);return o
    # Y up -> Z up. Use baked vertex shade, tint and emission as in preview.py.
    cv=lambda p:Vector((p[0],-p[2],p[1]))
    data,marks=read(k)
    def mesh(data,shift):
        for nm,ix,attr in data:
            if nm=='col' or 'COLOR_0' not in attr:continue
            p=attr['POSITION']+np.array(shift)
            v=p[:,[0,2,1]];v[:,1]*=-1
            me=bpy.data.meshes.new('room');me.from_pydata(v.tolist(),[],ix.tolist());me.update()
            add(nm,me)
            no=attr['NORMAL'][:,[0,2,1]];no[:,1]*=-1
            me.shade_smooth();me.normals_split_custom_set_from_vertices(no.tolist())
            c=attr['COLOR_0'].astype('f')/255
            u=attr['TEXCOORD_1']
            if np.all(u[:,0]==layers['glassdark']):glass=True
            else:glass=False
            c[:,:3]*=.28+.72*c[:,3:]
            c[:,3]=np.clip(u[:,1]/3,0,1)
            if 'night' in args:
                window_pixels=u[:,1]==.5
                c[window_pixels,:3]*=.09;c[window_pixels,3]=.02
            ca=me.color_attributes.new(name='pigment',type='FLOAT_COLOR',domain='POINT')
            ca.data.foreach_set('color',c.ravel())
            m=bpy.data.materials.new('Interior');m.use_nodes=True;nt=m.node_tree
            bs=nt.nodes['Principled BSDF']
            col=nt.nodes.new('ShaderNodeVertexColor');col.layer_name='pigment'
            for dest in ['Base Color','Emission Color']:nt.links.new(col.outputs[0],bs.inputs[dest])
            mult=nt.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=12
            nt.links.new(col.outputs[1],mult.inputs[0]);nt.links.new(mult.outputs[0],bs.inputs['Emission Strength'])
            bs.inputs['Roughness'].default_value=.55
            if glass:bs.inputs['Alpha'].default_value=.114
            me.materials.append(m)
    mesh(data,[0,0,0])
    if 'spin' in marks:mesh(read('sand_b_spin')[0],marks['spin'])
    for n,p in marks.items():
        warm=n.startswith('warm')
        if not warm and not n.startswith('cool'):continue
        if not warm and 'night' in args and way!='glow':continue
        dt=bpy.data.lights.new(n,'POINT')
        dt.energy=235 if warm else 446
        dt.color=((.98,.471,.214) if way!='glow' else (1,.296,.335)) if warm else ((.39,.729,1) if way!='glow' else (.212,.53,1))
        dt.shadow_soft_size=.347 if warm else .78
        add(n,dt).location=cv(p)
    cam=bpy.data.cameras.new('eye');cam.angle=radians(70);sc.camera=co=add('cam',cam)
    rev='reverse' in args
    eye=((-2.36 if roundhouse else -3.66),1.7,-2.489 if roundhouse else -3.216) if rev else (0,1.7,D-.52)
    target=(0,1.61,D-1.424) if rev else (0,2.33 if k in ('sand_b','lamp_a') else 1.96,-2.93)
    if rev:eye=reverse_eyes.get(k,eye)
    co.location=cv(eye);co.rotation_euler=(cv(target)-co.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=os.path.join(pics,k+suffix()+'.png')
    bpy.ops.render.render(write_still=True)
reverse_eyes={'lamp_a':(-3.371,1.7,-2.619),'lamp_b':(-2.646,1.7,-2.685),'north_b':(-3.27,1.7,-2.861),'sand_a':(3.472,1.7,-3.381),'glow_a':(2.286,1.7,-2.155),'glow_b':(2.122,1.7,-2.557),'kiln_b':(3.293,1.7,-2.818),'down_a':(-3.923,1.7,-2.729),'down_b':(3.576,1.7,-2.82)}
def suffix():return ('_reverse' if 'reverse' in args else '_door')+('_night' if 'night' in args else '')
def sheet(keys):
    from PIL import Image,ImageDraw,ImageFont
    w=next((int(t[2:]) for t in args if t.startswith('s=')),456)
    h=int(w*2/3);C=2 if len(keys)<=4 else 4
    if 'pairs' in args:C=2
    out=Image.new('RGB',(C*(w+10)+10,ceil(len(keys)/C)*(h+34)+10),'#171625')
    g=ImageDraw.Draw(out)
    names=json.load(open(os.path.join(root,'homes.json'),encoding='utf-8-sig'))
    for i,k in enumerate(keys):
        x=10+i%C*(w+10);y=10+i//C*(h+34)
        if len(keys)==14 and C==4 and i>=12:x+=w+10
        im=Image.open(os.path.join(pics,k+suffix()+'.png'))
        out.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        g.text((x+4,y+h+4),k.upper().replace('_','   /   ')+'    +    '+names['in_'+k]['name'],fill='#efd9ab',font=ImageFont.load_default(size=16))
    if len(keys)==14 and C==4:
        # The two open corners label each contact sheet when viewed out of order.
        for col,small,big,caption in [
                (0,'INTERIORS     /     01 - 14','Fourteen homes','Seven regions, two households each'),
                (3,'70 DEGREE FIELD OF VIEW','Far corner' if 'reverse' in args else 'At the door',
                 ('Lamplight' if 'night' in args else 'Daylight')+'    /    Eye height 1.7 m')]:
            x=col*(w+10)+int(w*.094)
            y=10+3*(h+34)+int(h*.332)
            g.line((x,y-19,x+int(w*.77),y-19),fill='#70534a',width=1)
            g.line((x,y-19,x+int(w*.14),y-19),fill='#f8bd71',width=3)
            for dy,sz,txt,c in [(0,.033,small,'#e6ad70'),(.064,.084,big,'#fff1d9'),(.184,.039,caption,'#c0bbd0')]:
                g.text((x,y+w*dy),txt,font=ImageFont.load_default(size=int(sz*w)),fill=c)
    out.save(os.path.join(pics,'fourteen'+suffix()+'.jpg'),quality=94)
def main():
    keys=[k for k in homes if k in args] or homes
    for k in keys:
        if not any(t in args for t in ('read','audit','onlysheet')):build(k)
        if 'review' in args:
            if 'four' in args:
                for opts in [[],['reverse'],['night'],['reverse','night']]:
                    args.extend(opts);review(k)
                    for op in opts:args.remove(op)
            else:review(k)
    if 'sheet' in args:
        sheet(keys)
        if 'four' in args:
            for opts in [['reverse'],['night'],['reverse','night']]:
                args.extend(opts);sheet(keys)
                for op in opts:args.remove(op)
    if 'audit' in args or 'check' in args:audit(keys)


def fish(x,y,z,w):
    box(x,y,z,w,.112,.129,trim,.02)
    for i in range(7):
        with b.at((x+w*(i-3)/8,y,z),(0,i*11-30,5*cos(i)),.85+.19*sin(i)):
            h=-.56-.17*cos(4*i)
            rod((0,0,0),(0,h,0),.016,bone)
            lat(0,h,0,[(.024,-.488),(.094,-.293),(.078,-.105),(.02,0),(.084,.121)],ice if i%2 else '66afc1',7,'feather')
            sun(0,h-.374,.072,.02,ink)
            gem(.075,h-.246,.01,.121,.177,teal)
def skin(x,z,a):
    with up(x,.032,z,a):
        for j,(k,c) in enumerate([(1,'9c6744'),(.907,'ffdfaa')]):
            with b.at((0,0,j*.004),k=(k,k,1)):
                for u in range(-12,13):
                    d=.756+.266*cos(u*.61)+b.r.uniform(0,.159)
                    art([(-d,.115*u),(d,.115*u),(.841*d,.115*u+.12),(-d*.927,.115*u+.12)],0,c,'fur')
def north_a():
    shell({0:[(-.16,2.046,1.745,1.842,4)],3:[(.151,2.033,2.332,1.852,4)]})
    for i in S:
        with place(i*3.252,-3.919):
            cot(0,0,c=wine if i==1 else teal)
            for sg in S:
                box(1.369*sg,1.37,0,.216,2.741,1.72,frame,.04)
                box(1.369*sg,1.386,.853,.246,2.71,.218,trim,.035)
                for j in range(6):gem(1.369*sg,.372+.372*j,.97,.143,.223,field)
                b.loft([((1.061*sg,h,.767),w,.109) for h,w in [(.71,.269),(1.416,.092),(2.349,.434)]],F,wine if i==-1 else blue,9)
                disk(1.061*sg,1.31,.763,.145,.114,brass,9)
            box(0,2.457,0,3.001,.324,1.857,frame,.054)
            box(0,2.59,0,3.136,.127,1.96,trim,.025)
            for j in range(-4,5):gem(.286*j,2.401,.94,.198,.152,edge)
            lightdrop(-.93*i,1.938,.972,2.451,.71)
    with place(-.693,-1.238):
        for i in range(14):
            with place(0,0,i*360/14):box(0,.171,.942,.409,.342,.389,'a48173',.046,'flagstone')
        disk(0,0,0,.85,.213,ink,16)
        for i in range(7):
            with place(0,0,i*51.43):
                rod((0,.314,.742),(.113,.576,-.188),.126,oak,n=7,l='bark')
                b.loft([((0,h,z),r,r) for h,z,r in [(.27,.372,.24),(.62,.29,.231),(.895,.225,.122),(1.11+.282*cos(i),.314,.008)]],P,'ff5716',7,emit=1.36)
        b.mark('warm',(0,1.207,.166));b.mark('hearth',(0,0,1.765))
        lat(0,0,0,[(1.228,2.05),(1.251,2.24),(.434,3.124),(.36,3.321),(.36,5.68)],iron,12,M)
        for h,r in [(2.051,1.267),(2.241,1.248),(3.128,.479),(3.413,.411)]:disk(0,h,0,r,.095,copper,12)
        for j in range(12):
            with place(0,0,30*j):
                beam((0,2.25,1.201),(0,3.123,.399),.072,copper)
                gem(0,2.187,1.229,.118,.094,edge)
        b.colbox((0,.218,0),(1.931,.436,1.931))
    chest(.065,-4.138,c=wine)
    for j in range(3):R.jug(-.46+.43*j,.83,-4.168,colors[j],1.24)
    item(R.barrels,-4.63,-2.015,k=.87)
    fish(3.552,3.41,-2.914,3.124)
    desk(-4.819,-.338,90,2.733,'meal')
    item(R.shelf_jars,4.994,2.061,-90)
    with place(4.742,-1.418,-72):
        for i in S:
            with b.at((.256*i,.014,.173),(0,0,i*7)):
                box(0,1.182,0,.206,2.517,.102,trim,.025)
                beam((0,2.41,0),(0,2.73,.188),.105,trim,P,.185)
                for h in (.624,1.032):box(0,h,0,.252,.127,.183,field)
                gem(0,2.096,.057,.153,.419,teal)
    skin(1.973,-.463,16);skin(-2.266,1.465,-63)
    marker(1.878,1.08,-32)
def north_b():
    shell({0:[(-3.823,1.973,1.744,1.744,20),(-1.495,1.973,1.744,1.744,20,False),(1.495,1.973,1.744,1.744,20,False),(3.823,1.973,1.744,1.744,20,False)],1:[(.144,2.081,2.442,1.965,4)]})
    with place(1.868,-3.456,-6):
        for sg in S:
            def railpt(j,y):
                t=j/10
                return ((t-.5)*4.177,.123+y+.37*abs(t*2-1)**3,sg*(.07+sin(pi*t)**.61*(.613+.29*y)))
            for j in range(10):
                for m,c in enumerate([frame,oak,teal,sea]):
                    y=m*.205
                    pts=[railpt(j,y),railpt(j+1,y),railpt(j+1,y+.205),railpt(j,y+.205)]
                    patch(pts,c,toward=(0,0,sg));patch(pts[::-1],c,toward=(0,0,-sg))
                beam(railpt(j,.81),railpt(j+1,.81),.124,trim,P,v=.022)
                beam(railpt(j,.63),railpt(j+1,.63),.042,brass)
            for j in (0,10):beam(railpt(j,0),railpt(j,1.126),.146,frame)
        for sg in S:box(1.195*sg,.162,0,.247,.324,1.461,frame,.04)
        box(0,.372,0,2.961,.389,1.066,frame,.064)
        puff(0,.63,0,2.986,.293,1.28,wine)
        for j in range(2):puff(-.961+j*1.946,.893,0,.719,.322,1.136,bone,j*8)
        b.colbox((0,.486,0),(3.968,.973,1.456));b.mark('bed',(0,0,1.479))
    item(R.workbench,-2.635,-3.862)
    item(R.barrels,-4.656,-3.821)
    item(R.shelf_goods,5.019,-.307,-90)
    desk(-4.765,.073,90,2.943,'ink')
    furnace(4.488,1.732,-67)
    lightdrop(-2.137,2.938,-2.961,5.829,1.281)
    lightdrop(3.725,2.788,-2.631,5.342,.831)
    carpet(-.233,-.181,5.36,3.451,red,-7)
    skin(2.547,-1.478,78)
    for i in S:
        with b.at((0,2.995,-4.381),(0,0,22*i)):
            rod((-2.6,0,0),(1.825,0,0),.063,trim)
            panel(2.082,0,0,1.141,.342,.095,teal)
            for j in range(3):box(2.372-j*.092,0,0,.05,.351,.107,edge)
    with place(0,-4.186,y=2.98):
        hoop(0,0,0,.86,.112,frame)
        hoop(0,0,.082,.86,.036,brass)
        for j in range(8):
            with b.at(r=(0,0,45*j)):
                box(0,.58,0,.073,1.16,.074,trim)
                ball(0,1.139,0,.088,.14,.092,honey,6)
        rod((0,0,-.125),(0,0,.164),.224,brass,n=10)
    marker(-1.747,-2.187,28)


def recess(a,d):
    if key=='lamp_b':
        with b.at((0,-.548,0)):
            box(0,0,0,a*2,.036,d*2,'0886a3',0,P,e=.47)
            for j in range(58):
                with up(b.r.uniform(-1.417,1.417),.036,b.r.uniform(-1.659,1.659),b.r.uniform(-20,20)):
                    art([(-.254,0),(-.097,.033),(.202,.054),(.296,.026)],0,aqua if j%3 else ice,P,.847)
        for sg in S:
            box(a*sg,-.311,0,.156,.644,2*d,frame)
            box(0,-.311,d*sg,2*a,.644,.155,frame)
        b.colbox((0,-.061,0),(a*2,.12,d*2))
        for j in range(-2,3):
            box(a*j/2,-.017,0,.086,.127,d*2+.037,trim,.023,M)
            box(0,-.019,d*j/2,a*2+.022,.119,.086,trim,.023,M)
        with up(0,.015,0):
            for j in range(3):
                line(-1.434+j*.384,-.845,-.674+j*.384,.721,0,.032,ice)
        return
    with b.collide():box(0,-.544,0,a*2,.112,d*2,field,0,'tile')
    for sg in S:
        with b.collide():
            box(sg*(a-.359),-.208,0,.718,.572,d*2,blue,.047,'tile')
            box(sg*(a-.333),.044,0,.818,.108,d*2,field,.023,'tile')
            box(0,-.208,-d+.36,2*a-1.431,.57,.72,blue,.038,'tile') if sg==1 else None
            box(sg*1.297,-.21,d-.372,.93,.566,.751,field,.042,'tile')
        for i in range(4):
            puff(sg*(a-.333),.221,(i-1.5)*.846,.817,.245,.785,colors[(i+sg)%7],i*4)
        for i in range(3):
            with b.at((sg*(a-.056),.535,(i-1.27)*.923),(0,0,-12*sg)):
                puff(0,0,0,.295,.801,.794,colors[i+1])
        marker(2.14*sg,.409,-90*sg,.345,True)
    for j in range(4):puff((j-1.5)*.836,.22,-1.515,.803,.262,.696,colors[j+1])
    for j in range(3):
        box(0,-.305-j*.062,d-.146-j*.29,1.674,.366-.122*j,.308,clay,.012,'tile')
    # descending ramp in collision
    with b.at((0,-.283,d-.445),(-29,0,0)):b.colbox((0,0,0),(1.721,.08,1.059))
    lat(0,-.486,0,[(.547,0),(.305,.126),(.238,.457),(.862,.63),(.921,.725)],trim,12,M)
    disk(0,.24,0,.956,.087,brass,12)
    disk(0,.328,0,.892,.022,teal,12,P)
    with up(0,.353,0):star(0,0,0,.798,light)
    b.colbox((0,-.073,0),(1.619,.847,1.619))
    lat(0,.36,0,[(.126,0),(.235,.098),(.199,.28),(.109,.352),(.168,.389),(.048,.457),(.056,.514)],brass,12,M)
    tube([(.128,.45,0),(.388,.579,0),(.421,.807,0),(.54,.837,0)],.05,brass)
    hoop(-.233,.595,0,.155,.029,brass,12)
    for i in range(5):
        with place(0,0,i*72):
            disk(0,.356,.615,.143,.022,brass)
            lat(0,.381,.615,[(.056,0),(.092,.186)],light,8)
            disk(0,.566,.615,.074,.009,nut)
def sand_a():
    shell({0:[(-3.627,2.253,1.418,2.238,12),(0,2.253,2.223,2.235,16,False),(3.627,2.253,1.418,2.238,12)],1:[(1.229,2.121,2.631,1.942,4,False)]})
    item(R.plant,-2.892,-3.722);item(R.plant,2.921,-3.722)
    cot(4.646,-2.207,-90)
    furnace(-4.568,-2.417,68)
    desk(-4.734,.439,90,2.487,'meal')
    item(R.shelf_jars,5.096,.313,-90)
    lightdrop(-2.117,2.477,-3.387,4.71,1.19,saff)
    lightdrop(2.112,2.477,-3.387,4.71,1.19,saff)
    for i in S:
        with place(i*1.914,-4.477):
            box(0,2.018,0,.978,2.993,.069,wine,.016,F)
            R.rosette(0,2.13,.041,.451,trim,edge,field)
            for j in S:
                gem(0,2.13+j*.833,.041,.45,.614,edge)
                gem(0,2.13+j*.833,.042,.328,.443,field)
    carpet(0,1.271,4.871,3.564,red)
    marker(2.905,.351,-33)
def sand_b():
    shell({0:[(-4.217,2.173,1.359,2.314,12),(0,2.219,2.76,2.522,20,False),(4.217,2.173,1.359,2.314,12)],3:[(.429,2.196,1.886,2.08,4,False)]})
    b.mark('spin',(0,3.39,-2.044))
    rod((0,4.892,-2.044),(0,5.783,-2.044),.095,brass)
    desk(-.17,-3.904,0,3.518,'ink')
    item(R.globe,-3.177,-3.927)
    item(R.shelf_books,2.413,-4.336)
    item(R.shelf_books,-2.151,-4.357,k=.802)
    cot(4.656,.434,-90)
    furnace(-4.604,.268,90)
    item(R.plant,4.245,-3.416)
    carpet(-.265,-.499,5.964,4.623,blue,3,style=1)
    lightdrop(-2.776,2.813,-3.582,4.018,.94,saff)
    lightdrop(2.731,2.097,-3.613,4.15,.88,saff)
    # framed shutters under the sloped dome spring
    with b.at((-4.679,3.641,-2.28),(180,0,0)):
        box(0,0,0,1.682,.129,1.649,frame,.029)
        for j in range(6):box(.241*(j-2.5),.089,0,.229,.103,1.388,trim,.021)
        for sg in S:box(0,.154,.52*sg,1.488,.066,.125,iron)
        with b.at(r=(90,0,0)):hoop(0,0,-.174,.182,.03,brass)
    with place(-4.464,-2.314):
        R.feet(.59,.59,.573)
        disk(0,.57,0,.544,.13,trim,10)
        marker(0,0,90,.7,True)
        b.colbox((0,.348,0),(.91,.696,.91))
    marker(-1.713,-2.012,31)
def orrery():
    rod((0,-1.354,0),(0,1.595,0),.044,brass,n=12)
    ball(0,0,0,.471,.473,.471,saff,16)
    lat(0,0,0,[(.388,-.259),(.488,-.068),(.488,.063),(.389,.269)],light,16,P,1.14)
    for i in S:
        lat(0,1.244*i,0,[(.074,-.196),(.168,-.01),(.103,.126),(.047,.226)],brass,10,M)
    for j,(r,a,t) in enumerate([(1.105,31,-27),(1.68,59,26),(2.113,83,-11)]):
        with b.at(r=(a,0,t)):
            hoop(0,0,0,r,.046,brass,36)
            for m in range(2):
                with b.at(r=(0,0,180*m+17*j)):
                    s=.204+.095*((j+m)%2)
                    rod((0,0,0),(r,0,0),.019,brass)
                    ball(r,0,0,s,s,s,[teal,'f55136',blue,sea,wine,'ed823e'][2*j+m],12)
                    with b.at((r,0,0),(61,4,17)):hoop(0,0,0,s*1.28,.025,brass,14)


def kite(x,y,z,a,k,j):
    with b.at((x,y,z),(6,8*sin(j),a),k):
        pts=[(0,1.072,0),(-.911,.198,0),(0,-1.143,0),(.911,.198,0)]
        for i,(p,q) in enumerate(pairs(pts)):
            if i==2 and j%3==1:continue
            patch([p,q,(0,.136,.22)],colors[(i+j)%7],F,toward=(0,0,1))
            patch([p,q,(0,.136,.22)],colors[(i+j)%7],F,toward=(0,0,-1))
        for i in range(4):
            rod(pts[i],pts[i-1],.023,trim)
            rod(pts[i],(0,.136,.22),.019,bone)
        gem(0,.136,.228,.506,.706,edge);gem(0,.136,.23,.319,.45,teal)
        q=[(.294*sin(.78*i),-1.128-.147*i,.07*i) for i in range(10)]
        tube(q,.018,light,F,5)
        for i in (1,4,8):
            with b.at(q[i],(0,0,25*sin(i))):
                for sg in S:
                    art([(0,0),(.181*sg,.097),(.147*sg,-.102)],0,colors[(i+j)%7],F)
def tent():
    shell({2:[(0,1.974,1.39,1.616,12)],14:[(0,1.974,1.39,1.616,12)]})
    with polar(13):cot(0,-3.803,c=red)
    with polar(4):desk(0,-3.959,0,2.432,'meal' if key=='steppe_a' else '')
    for t in (1,15):
        with polar(t):chest(0,-4.146,c=field if t==1 else wine)
    for i in range(16):
        with polar(i):
            box(0,3.043,-4.684,1.882,.311,.118,field)
            for j in range(-2,3):
                x=j*.353
                gem(x,3.043,-4.615,.289,.234,edge)
                gem(x,3.043,-4.613,.159,.131,red)
    for j in range(2):lightdrop((-1)**j*2.62,2.429,-2.889,3.929,.904,saff)
def steppe_a():
    tent()
    furnace(-.19,-1.317,k=1.024)
    for i in S:
        with place(1.601*i,-3.783,-22.5*i,y=.837):
            # saddle blankets, high pommel and stirrups
            box(0,.188,0,1.292,.364,.838,wine,.076,F)
            box(0,.363,0,1.343,.094,.916,field,.019,F)
            for sg in S:
                with b.at((.456*sg,.582,0),(0,0,-sg*18)):
                    box(0,0,0,.164,.544,.734,oak,.038,'leather')
                box(.295*sg,.251,.486,.078,.628,.063,frame,.012,'leather')
                hoop(.295*sg,-.104,.486,.136,.029,brass,10)
            puff(0,.483,0,.934,.226,.716,oak)
    with polar(0):
        item(R.shelf_goods,0,-4.462)
    for sg in S:carpet(2.271*sg,-.48,2.52,4.637,wine,sg*13)
    carpet(.14,1.703,4.099,2.303,red,0,.046,1)
    skin(.382,-2.141,72)
    marker(1.513,-1.418,-24)
def steppe_b():
    tent()
    furnace(3.923,.654,-99)
    for j,(x,y,z,a,s) in enumerate([(-2.612,2.64,-2.914,21,0.812),(-1.344,2.291,-3.219,-17,0.824),(0.127,2.82,-2.693,8,1.136),(1.749,2.157,-3.212,-21,0.715),(2.713,3.246,-1.869,-33,0.843),(-2.98,3.55,-0.198,35,0.7)]):
        kite(x,y,z,a,s,j)
        rod((x,y,z),(x,5.35,z),.009,light)
    with polar(0):
        chest(0,-4.217,c=teal)
        for i in range(6):
            x=(i-2.5)*.225
            rod((x,.831,-4.191),(x,1.529,-4.191),.097,colors[i],l=F)
            disk(x,1.529,-4.191,.047,.054,trim)
    for i in (3,11):
        with polar(i):
            box(0,2.257,-4.56,1.741,.091,.129,trim)
            for j in range(4):
                x=(j-1.5)*.37;h=1.46+.382*cos(j*5)
                box(x,2.251-h/2,-4.482,.356,h,.084,colors[(i+j)%7],.018,F)
                box(x,2.438-h,-4.476,.364,.052,.099,edge)
    carpet(-.44,-.408,4.312,4.174,red,11,style=1)
    marker(-1.946,-1.747,33)


def lamp_a():
    shell({0:[(-1.022,4.569,2.163,2.17,24),(1.97,1.661,1.536,1.746,4,False)],1:[(-.569,2.21,2.212,2.259,4)]})
    scaffold(-X,X,-1.714,2.994,True)
    cot(-1.223,-3.959,y=2.994,c=wine)
    item(R.plant,1.168,-3.87,y=2.994)
    desk(-.453,-3.916,0,3.316)
    for i in range(3):
        with place(-1.556+.703*i,-3.94,y=.941):
            lat(0,0,0,[(.166,0),(.244,.146),(.229,.426),(.135,.537)],(red,saff,teal)[i],10,F,.315)
            for h in (0,.482):disk(0,h,0,.187,.069,frame)
    item(R.shelf_goods,-3.357,-4.279)
    chest(2.237,-4.157,c=field)
    for j in range(3):R.jug(1.79+j*.414,.832,-4.158,colors[2+j],.926)
    for i in range(7):
        x=-3.114+i*.855
        lightdrop(x,1.964+.201*cos(i*3),-3.479+.116*sin(i*3),2.87,.823 if i%2 else 1.048,(saff,'ff3e16',light)[i%3],i==2)
    for i in range(4):
        lightdrop(-3.205+i*1.522,3.947+.245*cos(3*i),-.67,5.922,1.026,(red,light,saff,'ff5924')[i],i==2)
    furnace(-3.725,1.61,83,.916)
    carpet(-.532,.059,3.678,4.786,red,1)
    marker(-1.736,-1.16,29)
    with place(-3.218,-1.668,83):
        marker(0,0,0,.512,True)
        disk(0,.437,0,.406,.076,trim)
        R.feet(.441,.414,.459)
        b.colbox((0,.242,0),(.669,.481,.654))
def chart():
    with place(.131,-4.488):
        panel(0,2.327,0,7.164,3.628,.139,frame,.175)
        panel(0,2.327,.092,6.897,3.366,.085,'f7d691',.138)
        for sg in S:
            rod((3.465*sg,.427,.131),(3.465*sg,4.205,.131),.122,bone,n=10,l=P)
            for j in range(2):disk(3.465*sg,.441+3.632*j,.131,.136,.084,brass)
        for j in range(15):line(-3.193+.446*j,.77,-3.193+.446*j,3.897,.138,.009,'c28554')
        for j in range(8):band(0,.839+.407*j,.139,6.58,.011,'c28554')
        # inked archipelago, with the remaining eastern shores just outlined
        for j,(x,y,w,h) in enumerate([(-1.966,2.698,.853,.665),(-1.46,2.239,1.169,.739),(-.294,3.191,.686,.421),(.493,2.011,.607,.726),(1.816,2.751,.946,.537),(2.441,1.786,.446,.437),(-2.684,1.448,.309,.253)]):
            q=[(x+w*r*cos(a),y+h*r*sin(a)) for a,r in [(i*tau/24,b.r.uniform(.696,1.207)) for i in range(24)]]
            for p,f in pairs(q):
                line(*p,*f,.148+j*.002,.057,teal if j<4 else oak)
                if j<4:art([(x,y),p,f],.147+j*.002,'6aa56d')
            for u in range(3):
                if j<4:
                    t=x+(u-1)*.229
                    art([(t-.149,y-.093),(t,y+.192),(t+.13,y-.093)],.166,frame)
                    art([(t-.065,y+.062),(t,y+.192),(t+.053,y+.062)],.167,bone)
        for j in range(26):
            x=j*.19-2.359;y=2.494+.432*sin(j*.312)
            if j%4==0:sun(x,y,.179,.073,red)
            else:band(x,y,.176,.096,.042,wine)
        star(2.562,3.436,.171,.49,red)
        loop(2.562,3.436,.175,.29,.026,frame,24)
        for j in range(9):R.pin(-3.122+.766*j,3.88,.156,.044)
def lamp_b():
    shell({1:[(-1.464,2.273,2.29,2.381,4)],3:[(.088,2.22,2.778,2.309,4)]})
    chart();desk(-.161,-3.534,0,3.23,'ink')
    item(R.globe,2.432,-3.655)
    item(R.shelf_books,-3.832,-3.343,45)
    cot(3.733,.553,-90)
    furnace(-3.78,1.467,93,.889)
    for sg in S:lightdrop(2.88*sg,2.688,-3.073,H,1.194,'ff8b26')
    marker(2.376,-2.126,-39)
    item(R.plant,-3.661,-1.487)


def mus(x,y,z,s,c=aqua):
    with place(x,z,y=y,k=s):
        b.loft([((u,h,0),r,r) for u,h,r in [(0,0,.192),(.083,.32,.133),(.025,.607,.098),(0,.807,.165)]],P,'d1b5f5',8)
        lat(0,.722,0,[(.218,0),(.497,.08),(.468,.196),(.293,.413),(.098,.491)],c,10,P,.776,True)
        for i in range(4):
            with place(0,0,i*90):
                ball(0,1.024,.359,.075,.062,.076,bone,6)
def potion(x,y,z,s,c):
    with place(x,z,y=y,k=s):
        lat(0,0,0,[(.111,0),(.18,.068),(.2,.211),(.076,.355),(.067,.501)],c,8,P,.79,True)
        disk(0,.432,0,.093,.071,brass,8)
        disk(0,.501,0,.061,.066,honey,7,P)
        gem(.019,.188,.201,.072,.146,bone)
def grove():
    shell({0:[(0,2.213,1.618,1.789,16,False)],13:[(0,2.034,1.434,1.856,12,False)]})
    for sg in S:
        with polar(sg*2):
            mus(0,0,-4.038,1.642,aqua)
            mus(.63,0,-4.072,.916,'d95dff')
            mus(-.549,0,-3.836,.613,ice)
            b.mark('cool',(0,1.833,-3.388))
    furnace(3.867,.432,-94,.832)
    lightdrop(2.605,2.817,-2.337,4.963,.921,'ff928e')
    lightdrop(-1.714,3.012,-2.671,5.036,.787,'ff9bca')
    with up(-.283,.021,.233):
        sun(0,0,0,2.099,field,32);loop(0,0,.003,2.05,.109,lilac,32)
        for j in range(12):
            with b.at(r=(0,0,30*j)):
                gem(0,1.311,.005,.418,1.146,iris)
                gem(0,1.371,.006,.227,.702,sea)
        R.rosette(0,0,.009,.823,iris,edge,trim)
def glow_a():
    grove()
    # A rising sequence of bracket shelves on the inner curve
    for j in range(10):
        i=4-j
        if i==0:continue
        with polar(i):
            y=.73+j*.318
            slab(0,y,-4.381,1.853,.135,.744,frame,.235)
            box(0,y-.017,-4.028,1.434,.049,.087,sea,.01,P,e=.347)
            for sg in S:beam((sg*.534,y-.428,-4.756),(sg*.534,y,-4.158),.107,trim)
            if i==4:keepsake(.544,y+.068,-4.177,10)
            if i in (-2,1,4,-4):
                for u in range(5 if i==4 else 7):
                    R.book(-.662+.169*u,y+.068,-4.248,.36+.13*sin(2.39*u),.159,[wine,teal,lilac,blue,red,sea,iris][u],-12 if u==6 else 0)
            elif i%3==0:
                mus(-.445,y+.068,-4.346,.612,iris)
                mus(.227,y+.068,-4.332,.451)
            else:
                for u in range(3):
                    if not (i==4 and u==2):potion(-.506+.514*u,y+.068,-4.328,.796+.223*sin(j*u),[aqua,'bd6dff','5b84ff'][u])
            if y<2:b.colbox((0,y,-4.387),(1.813,.125,.706))
    with place(-.365,-2.722):
        for sg in S:
            rod((sg*2.036,0,0),(sg*2.231,5.161,0),.131,frame,.103,9,'bark')
            for h in (1.619,1.732,1.854):disk(sg*2.114,h,0,.148,.084,trim)
            for u in range(5):rod((sg*2.125,1.78,0),(sg*1.49,1.074+.073*(u-2)**2,(u-2)*.302),.026,light,l=F)
        def pt(i,j):return (i*.249,.549+.529*(i/6)**2+.289*(j/3)**2,j*.223)
        for i in range(-6,6):
            for j in range(-3,3):
                q=[pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)]
                c=[teal,iris,wine,lilac,sea,teal][j+3]
                face(q,c,F);face(q[::-1],c,F)
            for sg in S:
                beam(pt(i,sg*3),pt(i+1,sg*3),.049,edge,F)
                if sg>0:
                    x,y,z=pt(i,3)
                    with place(x,z,y=y):art([(-.107,0),(.12,0),(0,-.217)],.025,trim,F)
        puff(-.883,.884,0,.687,.278,.824,light)
        b.colbox((0,.829,0),(3.192,.652,1.351))
        b.mark('bed',(0,0,1.24))
    marker(1.987,-1.492,-26)
def glow_b():
    grove()
    cot(-3.757,.194,90,c=iris)
    desk(.412,-3.34,0,2.71)
    for j in range(5):potion(-.636+.487*j,.935,-3.531,.861+.553*(j%2),'62e6ff' if j%2==0 else '99ff66')
    with place(-1.64,-2.961):
        path=[(0,0,0),(.073,.388,0),(.453,1.26,0),(.286,2.384,.121),(.779,3.394,.079),(.754,4.607,0),(1.111,5.281,0)]
        b.loft([(p,r,r) for p,r in zip(path,[.835,.584,.361,.398,.317,.26,.183])],'bark','864b84',10,False)
        b.colbox((.196,1.692,0),(1,3.384,1.042))
        for j in range(7):
            with place(0,0,j*360/7):
                b.loft([((0,h,z),r,r) for h,z,r in [(.031,1.314,.036),(.153,.633,.187),(.486,0,.302)]],'bark','9c5890',7,False)
        for j in range(6):
            t=radians(47+j*51)
            x=.514+cos(t)*2.172;z=.955+sin(t)*.956;y=3.181+.373*(j%3)
            b.loft([((.407,2.2,.133),.246,.246),((.463+.453*x,2.969,z*.673),.159,.159),((x,y,z),.076,.076)],'bark','855289',7,False)
            for i in range(3):
                ball(x+.426*cos(i*2),y+.189*i,z+.42*sin(i*2),.659,.461,.586,['3854a5','267d96','8a50c3'][i],7,F)
            tube([(x,y,z),(x+.136,y-.739,z+.074),(x-.04,y-1.169,z+.115)],.026,teal)
            for i in range(4):
                with place(x+.114,y= y-.323*i,z=z+.134):gem(.069*(-1)**i,0,0,.231,.36,sea)
        mus(.721,.179,.254,.453)
    with polar(-1):
        for side in S:
            box(.714*side,1.893,-4.586,.15,2.072,.168,frame,.028)
            beam((.714*side,.988,-4.562),(.714*side,1.49,-3.952),.109,trim)
        slab(0,2.947,-4.54,1.652,.133,.318,trim,.045)
        for j in range(3):
            slab(0,1.527+.601*j,-4.256,1.685,.088,.778,frame,.135)
            for i in range(4):potion((i-1.5)*.402,1.571+.601*j,-4.224,.852,[aqua,'ff5599','8b66ff',saff][(i+j)%4])
    marker(1.786,-2.12,-18)


def kiln_a():
    shell({0:[(-3.412,2.389,2.016,2.016,16),(2.486,2.422,2.233,2.234,16)],1:[(.715,2.283,1.736,1.736,12,False)]})
    with place(-.657,-1.817):
        lat(0,0,0,[(1.134,0),(1.06,.433),(.909,.803),(.889,1.294),(.651,1.706),(.614,4.836)],wall,12,'brick')
        for h,r in [(.618,1.009),(1.323,.907),(1.788,.716),(2.237,.731),(4.366,.725),(4.683,.774)]:
            lat(0,h,0,[(r,0),(r+.049,.048),(r+.049,.146),(r,.177)],copper,12,M)
        for j in range(12):
            with place(0,0,j*30):
                for m in range(2):
                    with place(0,0,15*m):box(0,.147+.254*m,1.241,.66,.263,.573,('b8492b','cb6737','953428')[(m+j)%3],.038,'brick',e=.106)
                panel(0,1.036,.881,.303,.504,.094,frame,.086,M)
                with place(0,.936,y=1.036):art(cut(.206,.404,.086),0,'ff6613',P,1.786)
                box(0,1.036,.951,.043,.404,.049,iron)
                box(0,3.343,.61,.078,1.98,.061,copper)
                if j%3==0:R.rosette(0,3.209,.679,.291,trim,edge,ink)
        with b.collide():disk(0,0,0,1.484,.531,wall,16)
        b.colbox((0,2.432,0),(1.226,4.864,1.226))
        b.mark('warm',(0,1.137,1.288));b.mark('hearth',(0,0,2.062))
        marker(1.31,0,90,.538,True);marker(-1.31,0,-90,.538,True)
    cot(2.496,-3.734)
    cot(4.72,-1.128,-90,c=blue)
    item(R.shelf_goods,4.488,-4.352)
    item(R.table_long,-3.695,-3.451,5)
    chest(-4.85,-.936,90)
    with place(-4.85,-.936,90):keepsake(0,.831,.238,12)
    item(R.anvil,-4.593,.944)
    lightdrop(-3.672,2.484,-2.959,H,1.254,saff)
    lightdrop(3.154,2.577,-3.151,H,1.159)
    carpet(2.891,.747,2.271,3.996,teal,7)
    marker(-3.052,.819,51)
def glassball(x,y,z,k,j):
    rod((x,y,z),(x,H,z),.013,iron)
    with place(x,z,y=y,k=k):
        prof=[[(.097,-.48),(.365,-.344),(.405,-.119),(.228,.188),(.069,.514)],[(.057,-.637),(.267,-.183),(.286,.063),(.051,.577)],[(.078,-.415),(.409,-.214),(.448,.12),(.269,.329),(.113,.399)]][j%3]
        c=['ec1903','a40d26','fe5b02','ff9807','780527','c22806','f36406'][j%7]
        lat(0,0,0,prof,c,12,P,.169,True)
        disk(0,prof[-1][1]-.039,0,.117,.12,brass,10)
        disk(0,prof[2][1],0,prof[2][0]+.015,.027,brass,12)
        for u in (0,90,180,270):
            with place(0,0,u):
                gem(0,prof[2][1]-.073,prof[2][0]+.009,.044,.196,bone)
def kiln_b():
    shell({0:[(.096,2.02,7.433,1.712,4,True,True)],3:[(1.011,2.406,1.844,1.847,16)]})
    for j in range(14):
        glassball(-4.376+.674*j,3.344+.584*sin(3.74*j),-2.842+.479*sin(2.47*j),.738+.441*(j%4==0),j)
    for j in range(5):
        glassball(-3.635+.367*j,2.119+.35*sin(j*3.78),-2.163,.592,j*4)
    lightdrop(-2.74,2.926,-2.754,H,.82,saff)
    lightdrop(2.652,2.254,-3.742,H,1.11,'ff5f21')
    desk(-.94,-3.711,0,3.572)
    for i in range(4):potion(-2.271+i*.468,.931,-3.785,1.056+.486*cos(i),['ff7126',sea,'ff3945',saff][i])
    item(R.workbench,2.525,-3.812)
    item(R.shelf_jars,4.667,-4.046,-26)
    furnace(-4.214,-2.91,54,1.284)
    cot(4.637,.204,-90)
    item(R.shelf_goods,-5.143,.396,90)
    carpet(-.358,-.242,5.321,3.916,blue,-4,style=1)
    marker(.911,-2.349,-16)


def drawing(x,y,z,m):
    with b.at((x,y,z),(0,0,7*m)):
        panel(0,0,0,.89,.712,.019,bone,.021,F)
        sun(.249,.184,.012,.098,saff)
        for i in range(3):
            with b.at((-.272+i*.219,-.209,.016),k=.77 if i==1 else 1):
                for sg in S:
                    line(0,.142,sg*.084,-.036,0,.023,blue)
                    line(0,.221,sg*.102,.287,0,.022,red)
                line(0,.111,0,.262,0,.028,wine)
                loop(0,.359,0,.082,.021,rust,8)
                for sg in S:sun(.029*sg,.374,.004,.015,ink)
        R.pin(0,.29,.017,.038)
def threshold():
    # Small trades and mementos visible on the way out
    with wallpos(8 if roundhouse else 2):
        if roundhouse:
            with place(0,.228,y=2.87):
                if way=='glow':
                    slab(0,-.048,0,1.847,.112,.45,frame,.119)
                    for i in range(-2,3):mus(.348*i,0,0,.31+.1*cos(i),iris if i%2 else aqua)
                else:
                    for i in S:
                        with b.at((.44*i,0,0),(0,0,i*12)):
                            panel(0,0,0,.707,.389,.067,field)
                            R.rosette(0,0,.045,.147,edge,trim,frame)
            if key=='steppe_b':
                kite(.127,1.861,.358,8,.49,6)
            return
        if key=='north_a':fish(-2.54,3.21,.646,2.424)
        if key=='lamp_a':
            item(R.plant,3.596,.69)
            for j in range(3):lightdrop(-2.184+.69*j,3.06+.59*cos(j*3),.778,H,.867,colors[j+1],False)
        if key in ('down_a','kiln_a'):
            drawing(1.914,2.87,.225,1);drawing(3.019,2.998,.249,-1)
        if key=='down_b':
            for j in range(5):honeyjar(1.83+.294*j,2.384,.413,.563+.123*(j%2))
        if key=='north_b':
            for sg in S:
                with b.at((0,2.991,.279),(0,0,9*sg)):
                    rod((-1.841,0,0),(1.841,0,0),.054,trim)
                    panel(1.932,0,0,.721,.251,.117,teal)
        if way=='sand':
            with place(0,.26,y=3.064):
                for j in range(-7,8):
                    gem(j*.365,0,.016,.303,.422,field)
                    gem(j*.365,0,.017,.183,.277,edge)
                    gem(j*.365,0,.018,.117,.161,trim)
        if way=='kiln':
            for sg in S:
                tube([(sg*1.281,0,.164),(sg*1.281,2.734,.164),(sg*.954,3.213,.164),(0,3.213,.164)],.102,copper)
                for h in (.53,2.16,2.649):disk(sg*1.281,h,.164,.133,.107,iron)
        if key=='kiln_b':
            for j in range(5):glassball(-3.511+j*.451,2.78+.272*sin(j*3.91),.744,.565,j)
        if key=='lamp_b':
            item(R.clock,-3.952,.526)
            for j in range(4):
                lightdrop(-2.91+j*1.573,3.351+.261*sin(j*4),.796,H,1.108,(red,saff,light,red)[j],False)
            with place(2.37,.515,y=2.391):
                for j in range(4):rod((-.454,.064+j*.126,0),(.461,.064+j*.126,0),.069,light)
def special():
    threshold()
    if key=='kiln_a':
        with place(.644,-4.712):
            drawing(0,1.658,.065,-1)
            drawing(-.346,2.463,.071,1)
        for i in range(3):
            with place(2.112+.293*i,-3.151,y=.733,k=.482):
                ball(0,.288,0,.198,.238,.172,[honey,sea,rust][i])
                ball(0,.568,0,.212,.188,.192,[honey,sea,rust][i])
                for sg in S:
                    ball(.152*sg,.709,0,.095,.121,.082,[honey,sea,rust][i],6)
                    sun(.076*sg,.592,.179,.024,ink)
    if key=='north_a':
        for sg in S:
            with place(sg*3.122,-4.149,y=2.656):puff(0,.156,0,1.282,.261,.813,'f1c383')
    if key=='steppe_a':
        with polar(5):
            for j in range(3):puff(0,.156+j*.261,-4.083,1.381,.259,.864,colors[j],-5*j)
    if key=='lamp_b':
        with place(-.715,-3.471):
            for j in range(5):
                rod((-1.889+j*.124,.003,.244),(-1.799+j*.218,1.168+.138*sin(j),.253),.071,bone,n=8)
        item(R.barrels,3.612,-2.286,k=.83)
        item(R.banner,-3.685,4.658,180,y=1.977,k=.639)
    if key=='lamp_a':
        item(R.shelf_jars,-4.174,-1.794,90,k=.828)
    if key=='down_a':
        drawing(-1.67,3.413,-3.588,-1)
    if key=='down_b':
        with place(2.228,-3.263):
            box(0,.392,0,3.846,.761,.711,frame,.062)
            box(0,.801,0,3.952,.118,.764,trim,.023)
            for i in range(-2,3):
                panel(.719*i,.414,.371,.681,.533,.036,oak)
                R.pin(.719*i,.457,.403,.048)
                if i!=0:honeyjar(.719*i,.866,.006,.636)
            b.colbox((0,.438,0),(3.897,.876,.738))
    if key=='glow_a':
        for i in range(10):
            x=1.914*sin(i*1.853);y=3.183+.379*sin(i*.931);z=-2.531+.383*cos(i)
            tube([(x,5.069,z),(x-.096,y+.453,z),(x,y,z)],.012,teal)
            lat(x,y,z,[(.016,-.187),(.086,0),(.019,.152)],aqua if i%2 else 'ff88cf',6,P,1.29)
    if key=='glow_b':
        for j in range(13):
            x=-1.124+1.873*cos(j*2.399)
            y=3.526+.366*sin(j*2.399)
            z=-1.36+.722*sin(j*2.399)
            rod((x,y,z),(x,y-.542,z),.012,teal)
            lat(x,y-.572,z,[(.012,-.19),(.107,-.019),(.043,.084)],'ff86cc',7,P,1.213)


def audit(keys):
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    meta=json.load(open(os.path.join(root,'homes.json'),encoding='utf-8-sig'))
    assert set(meta)=={'in_'+k for k in homes}
    for record in meta.values():
        assert record['name'] and 0<len(record['enter'])<60 and 2<=len(record['find'].split())<=3 and record['line']
    for k in keys+(['sand_b_spin'] if 'sand_b' in keys else []):
        data,marks=read(k);v=[];col=[];issues=[]
        for nm,ix,a in data:
            assert nm in ['mesh','det','col']
            p=a['POSITION'][ix]
            assert all(np.isfinite(u).all() for u in a.values())
            area=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            if nm=='col':
                col.extend(p);continue
            if np.any(np.linalg.norm(area,axis=1)<1e-9):issues.append('degenerate')
            if np.any((area*a['NORMAL'][ix].mean(1)).sum(1)<-1e-8):issues.append('reversed')
            assert a['COLOR_0'][:,:3].max()<=191
            assert a['TEXCOORD_1'][:,0].min()>0
            v.extend(p)
        p=np.asarray(v);lo=p.min((0,1));hi=p.max((0,1))
        if not k.endswith('spin'):
            init(k)
            if not 22000<=len(p)<=32000:issues.append('budget')
            def tag(n):return np.asarray([v for t,v in marks.items() if t.split('#')[0]==n])
            for n in ['door','host','seat','bed','hearth','find','warm','cool']:
                if not 1<=len(tag(n))<={'warm':4,'cool':2,'seat':3,'host':2,'bed':2}.get(n,1):issues.append(n)
            assert len(tag('warm'))>=3 and abs(tag('door')[0][0])<.01
            for s,t in [('host','face'),('seat','seatface')]:
                assert np.allclose(np.linalg.norm(tag(t)-tag(s),axis=1),1)
            def tree(q):return BVHTree.FromPolygons(np.asarray(q).reshape(-1,3).tolist(),np.arange(len(q)*3).reshape(-1,3).tolist(),all_triangles=True)
            bv=tree(p)
            # Stratified rays from eye height against front-facing game geometry
            missed=[]
            for j in range(8192):
                y=(j+.5)/4096-1;r=sqrt(1-y*y)
                d=Vector((r*sin(2.39996323*j),y,r*cos(2.39996323*j)))
                pos=Vector((.464,1.743,1.273))
                for t in range(24):
                    end,normal,index,dist=bv.ray_cast(pos,d,22)
                    if end is None:
                        missed.append(tuple(round(i,2) for i in d));break
                    if normal.dot(d)<0:break
                    pos=end+.00005*d
            if missed:issues.append('missed '+str(len(missed))+' '+str(missed[:2]))
            cb=tree(col)
            # Empty capsule at the scripted arrival, with a solid walking surface.
            spawn=Vector((0,0,D-1.6))
            for y in (.42,.94,1.48):
                if cb.find_nearest(spawn+Vector((0,y,0)),.34)[0] is not None:issues.append('spawn')
            if cb.ray_cast(spawn+Vector((0,.54,0)),Vector((0,-1,0)),.61)[0] is None:issues.append('spawn floor')
            if not k.endswith('spin') and ('spin' in marks)!=(k=='sand_b'):issues.append('socket')
            for t in ['door','host','hearth','bed']:
                for point in tag(t):
                    q=Vector(point);hit=cb.ray_cast(q+Vector((0,1.74,0)),Vector((0,-1,0)),2)[0]
                    if hit is None or abs(hit[1]-point[1])>.11:issues.append(t+' floor')
            # Find an axis-aligned 4 m patch clear through standing and camera height.
            q=np.array(col)
            q=q[(q[:,:,1].max(1)>.081)&(q[:,:,1].min(1)<3.19)][:,:,[0,2]]
            bounds=np.array([q.min(1),q.max(1)])
            free=[]
            for x in np.arange(-1.5,1.51,.1):
                for z in np.arange(-1.5,2.51,.1):
                    a=np.array([x,z])
                    if np.any(np.all((bounds[1]>a-1.999)&(bounds[0]<a+1.999),axis=1)):continue
                    if k=='sand_a' and z<1.3:continue
                    free.append((round(x*x+z*z,4),round(float(x),2),round(float(z),2)))
            if not free:issues.append('clearance')
            else:print('clear',min(free)[1:])
        print('AUDIT',k,len(p),len(col),np.round(hi-lo,3),lo.round(3),hi.round(3),issues,flush=True)


if __name__=='__main__':main()




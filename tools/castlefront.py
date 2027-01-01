"""Relief masonry for Hollowcrown. Every wall frame has local +Z facing out."""
import os
import sys
from math import pi, sin, cos, atan2, degrees, hypot, acos
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import B, coarse, hexc, norm

STONE, CUT, METAL, WOOD = 'castle', 'flagstone', 'brushed', 'planks'
LIME, BONE, ASH, SOIL, SHADE = 'c3b69f', 'd8cab1', '968b7c', '786e62', '494441'
IRON, RUST, BRASS, OAK = '373538', '70513b', 'ad8252', '704932'
SIDES = (-1, 1)


def pick(b, colors=(LIME, 'b1a593', 'bfb09b', 'ac9f91')):
    return colors[b.r.integers(len(colors))]


def sweep(b, path, section, color, layer=CUT, loop=False, emit=0):
    """Sweep a mason's profile. Positive offsets are on the right of the path.
    Section starts at the inner bed and runs round via the exposed face."""
    p = np.asarray(path, float)
    t = norm(np.roll(p, -1, axis=0) - p)
    a = np.roll(t, 1, axis=0)
    if not loop:
        a[0], t[-1] = t[0], a[-1]
    m = (a+t) / (1+(a*t).sum(1, keepdims=True))
    u, z = np.array(section).T
    v = np.empty((len(p), len(u), 3))
    v[:, :, :2] = p[:, None, :] + (m[:, None, ::-1]*[1,-1])*u[None,:,None]
    v[:, :, 2] = z
    i, j = np.indices((len(p) if loop else len(p)-1, len(u)))
    k, l = (i+1)%len(p), (j+1)%len(u)
    faces = np.stack([v[i,j], v[i,l], v[k,l], v[k,j]], 2).reshape(-1,4,3)
    tris = faces[:,[0,1,2,0,2,3]].reshape(-1,3,3)
    if not loop:
        lids = [[q[0],q[g],q[g+1]] for q in (v[0,::-1],v[-1]) for g in range(1,len(u)-1)]
        tris = np.concatenate((tris,lids))
    b.tri(tris, None, None, layer, color, emit=emit)


def strip(b, path, w, back, face, color=LIME, bevel=0, layer=CUT, loop=False):
    r = w*.5
    f = min(bevel, r*.84, (face-back)*.85)
    prof = [(-r,back),(-r,face),(r,face),(r,back)]
    if f:
        prof = [(-r,back),(-r,face-f),(-r+f,face),(r-f,face),(r,face-f),(r,back)]
    sweep(b,path,prof,color,layer,loop)


def slab(b, points, back, face, color, layer=CUT, emit=0, bevel=0):
    """Convex cut stone or pane with an optional chamfer on the front."""
    p = np.array(points,float)
    if np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)) < 0:
        p = p[::-1]
    q = p
    if bevel:
        t = norm(np.roll(p,-1,axis=0)-p)
        a = np.roll(t,1,axis=0)
        q = p+(a+t)[:,::-1]*[-bevel,bevel]/(1+(a*t).sum(1,keepdims=True))
    layers = [(p,back),(p,face-bevel)] if bevel else [(p,back)]
    layers.append((q,face))
    rings = [np.column_stack([xy, np.full(len(p),z)]) for xy,z in layers]
    tris = [[v[0],v[i],v[i+1]] for v in (rings[0][::-1],rings[-1]) for i in range(1,len(p)-1)]
    for a,c in zip(rings,rings[1:]):
        for i in range(len(p)):
            tris.extend(((a[i-1],a[i],c[i]),(c[i],c[i-1],a[i-1])))
    b.tri(tris,None,None,layer,color,emit=emit)


def block(b,x,y,w,h,d,c=LIME,z=-.05,bev=.035,layer=CUT):
    l,r = x-w/2,x+w/2
    slab(b,[(l,y-h/2),(r,y-h/2),(r,y+h/2),(l,y+h/2)],z,d,c,layer,
         bevel=min(bev,.28*w,.28*h,(d-z)*.5))


def chain(b,x,y0,y1,w,d,n,layer=STONE,z=-.05):
    ys = np.linspace(y0,y1,n+1)
    ys[1:-1] += b.r.uniform(-.08,.08,n-1)
    for i,(a,e) in enumerate(zip(ys,ys[1:])):
        h = e-a
        l,r = x-w/2,x+w/2
        chip = b.r.uniform(.07,.19) if b.r.random()<.18 else 0
        poly = [(l,a),(r,a),(r,e-chip)] + ([(r-chip,e)] if chip else []) + [(l,e)]
        slab(b,poly,z,d+b.r.uniform(-.022,.022),pick(b),layer,bevel=.035)


def course(b,x,y,w,d,scale=1):
    # Drip, hollow, sloping bed and cap.
    p = [(a*scale,z*d) for a,z in ((-.31,-.15),(-.31,.67),(-.23,1),
         (-.10,1),(-.065,.78),(.005,.75),(.06,.9),(.12,.89),(.28,.49),(.28,-.15))]
    sweep(b,[(x-w/2,y),(x+w/2,y)],p,LIME)


def circle(r,n=32,x=0,y=0):
    return [(x+r*cos(2*pi*i/n),y+r*sin(2*pi*i/n)) for i in range(n)]


def hoop(b,x,y,r,w,z,d,c,layer=CUT,n=24,f=0):
    strip(b,circle(r,n,x,y),w,z,d,c,f,layer,True)


def arc(r,h,n=8,shift=.32):
    a = acos(shift/(1+shift))
    q = [(r*((1+shift)*cos(i*a/n)-shift), h*sin(i*a/n)/sin(a)) for i in range(n+1)]
    return q+[(-x,y) for x,y in q[-2::-1]]


def arch(r,spring,rise,n=8,base=None,shift=.32):
    v = [(x,y+spring) for x,y in arc(r,rise,n,shift)]
    return v if base is None else [(r,base)]+v+[(-r,base)]


def wedges(b,path,w,z,d,bev=.025):
    p = np.array(path)
    t = norm(np.diff(p,axis=0))
    a = np.vstack([t[0],t])
    e = np.vstack([t,t[-1]])
    off = (a+e)[:,::-1]*[.5*w,-.5*w]/(1+(a*e).sum(1,keepdims=True))
    for i in range(1,len(p)):
        slab(b,[p[i-1]-off[i-1],p[i-1]+off[i-1],p[i]+off[i],p[i]-off[i]],
             z,d+b.r.uniform(-.022,.022),pick(b),bevel=bev)


def beam(b,a,c,w,h,col=OAK,layer=WOOD):
    a,c = np.array(a),np.array(c)
    x,y,z = c-a
    with b.at((a+c)/2,(-degrees(atan2(y,hypot(x,z))),degrees(atan2(x,z)),0)):
        b.box((0,0,0),(w,h,np.linalg.norm(c-a)),layer,col,.022)


def stain(b,x,y,z,size=1,c='8f8774',n=3):
    for i in range(n):
        w = b.r.uniform(.06,.16)*size
        h = b.r.uniform(.45,1.65)*size
        u = x + b.r.normal()*.15*size
        slab(b,[(u-w,y),(u+w,y),(u+w*.74,y-h*.54),(u+w*.32,y-h),
                (u-w*.49,y-h*.92)],
             z-.048,z+.008+.003*i,c,'mossrock')


def rose(b):
    # The old tiles stand 25 cm proud. The inner disc buries their edges.
    start = len(b.k['s'])
    slab(b,circle(4.85,48),-.06,.36,'28262e','glassdark')
    wedges(b,circle(5.43,40)+[(5.43,0)],.94,-.05,.61,.05)
    for r,w,d,col in ((5.95,.21,.72,ASH),(5.77,.22,.85,BONE),
                      (5.02,.35,.82,LIME),(4.81,.13,.61,SOIL),(4.68,.09,.54,BRASS)):
        hoop(b,0,0,r,w,.23,d,col,METAL if col==BRASS else CUT,48,.045)
    # Twelve lancets, each with its own leaded blade and roundel.
    for i in range(12):
        with b.at(r=(0,0,i*30)):
            glass = '592332' if i%3 else '693229'
            for s in SIDES:
                with b.at(k=(s,1,1)):
                    slab(b,[(.035,1.1),(.44,1.67),(.72,2.95),(.48,3.57),(.035,3.82)],
                         .31,.398,glass,'paint',.42)
                    slab(b,[(.08,1.57),(.28,2.16),(.39,2.98),(.08,3.45)],
                         .36,.419,'996634','paint',.42)
                    slab(b,[(.67,2.29),(1.19,4.43),(.50,4.25)],
                         .31,.39,'334157','paint',.35)
                    strip(b,[(.28,1.06),(.77,2.79),(.78,3.12),(.62,3.47),(.29,3.76),(0,3.9)],
                          .15,.34,.62,LIME,.045)
                    strip(b,[(0,2.35),(.68,2.52)],.05,.37,.455,IRON,layer=METAL)
            strip(b,[(0,1.02),(0,3.85)],.064,.36,.49,IRON,layer=METAL)
            hoop(b,0,4.27,.337,.115,.32,.60,BONE)
            slab(b,circle(.276,24,0,4.27),.34,.40,'91623c','paint',.51)
            with b.at(r=(0,0,15)):
                strip(b,[(0,.96),(0,4.95)],.21,.32,.68,BONE,.065)
                hoop(b,0,3.77,.39,.105,.31,.585,ASH)
                slab(b,circle(.31,24,0,3.77),.33,.406,'506583','paint',.46)
                block(b,0,4.58,.36,.28,.74,LIME,.38)
                block(b,0,5.4,.30,.78,.78,LIME,.40)
                b.rock((0,5.38,.78),(.14,.15,.11),METAL,BRASS,1,.12,1,0)
    hoop(b,0,0,1.1,.25,.30,.79,LIME,n=32,f=.06)
    for i in range(6):
        with b.at(r=(0,0,60*i)):
            slab(b,circle(.29,24,0,.65),.32,.49,'9c4641','paint',.56)
            hoop(b,0,.65,.303,.09,.38,.66,BRASS,METAL)
    slab(b,circle(.34),.32,.68,'dbab65','paint',.8)
    hoop(b,0,0,.368,.125,.4,.81,BONE,f=.035)
    b.wheel = b.k['s'][start:]
    del b.k['s'][start:]


def portal(b):
    for s in SIDES:
        for i in range(3):
            x = s*(3.03+i*.61)
            d = .30+i*.22
            chain(b,x,2,6.61,.63,d,7)
            block(b,x,2.33,.625,.66,min(.89,d+.245),ASH)
            block(b,x,6.55,.63,.21,d+.32,BONE)
            block(b,x,6.921,.623,.62,d+.134,ASH)
            b.lathe([(.3,0),(.3,.12),(.22,.24),(.26,.31),(.19,.45),(.17,1.1),
                     (.165,3.16),(.215,3.27),(.19,3.34),(.3,3.64),(.305,3.78)],
                    CUT,[SOIL,ASH,SOIL][i],24,(x,2.65,d))
            for y in (3.0,5.92):
                b.lathe([(.24,0),(.24,.07)],METAL,BRASS,24,(x,y,d),cap=False)
            for k in range(5):
                a = (k-2)*.56
                b.loft([((x+.18*sin(a),6,d+.18*cos(a)),.055,.04),
                        ((x+.234*sin(a),6.32,d+.31*cos(a)),.091,.085),
                        ((x+.317*sin(a),6.4,d+.39*cos(a)),.025,.02)],CUT,LIME,5,False)
        b.colbox((s*3.67,4.4,.405),(1.78,4.8,.9))
        for y in (2.64,6.64,7.18):
            course(b,s*3.72,y,1.9,.88,.51)
    start = len(b.k['s'])
    for i in range(3):
        p = arch(3.03+i*.61,7.21,3.29+i*.445,12)
        d = .43+i*.255
        wedges(b,p,.63,-.05,d,.034)
        strip(b,p,.24,d-.065,d+.14,SOIL,.079)
        for s in SIDES:
            strip(b,arch(3.03+i*.61+s*.20,7.21,3.29+i*.445+s*.16,14),
                  .095,d-.06,d+.09,BONE,.038)
        if i==1:
            for a,c in zip(p,p[1:]):
                x,y = (np.array(a)+c)/2
                b.rock((x,y,d+.14),(.103,.103,.083),METAL,BRASS,1,.06,1,0)
    p=arch(4.65,7.17,4.58,16)
    strip(b,p,.23,-.06,1.21,LIME,.07)
    slab(b,[(-.29,10.42),(.29,10.42),(.56,11.69),(0,12.1),(-.56,11.69)],.5,1.32,BONE,bevel=.06)
    hoop(b,0,11.23,.236,.105,1.26,1.43,BRASS,METAL,f=.025)
    b.orders=b.k['s'][start:]
    del b.k['s'][start:]
    b.colbox((0,10.47,.46),(4.8,1.76,1.06))
    for s in SIDES:
        b.colbox((s*3.77,7.64,.45),(1.77,2.07,1.04))
        # Wrought baskets borne by the outer orders, clear of the landing.
        x = s*4.24
        block(b,x,4.52,.24,.94,1.04,IRON,.74,layer=METAL)
        beam(b,(x,4.13,.89),(x,4.58,1.48),.13,.12,IRON,METAL)
        b.lathe([(.06,0),(.16,.12),(.13,.23),(.31,.43),(.33,.58),(.255,.597),(.23,.617)],
                METAL,IRON,24,(x,4.38,1.42))
        b.lathe([(.325,0),(.345,.075)],METAL,BRASS,24,(x,4.84,1.42),cap=False)
        for k in range(6):
            with b.at((x,4.85,1.42),(0,k*60,0)):
                b.box((0,.14,.31),(.05,.33,.059),METAL,RUST,taper=.44)
        b.flame((x,4.93,1.42),.55,1.07)
        b.mark('warm',(x,5.28,1.72))


def niche(b,w,base,h,back=.05,depth=.46,tint=SOIL):
    r = w*.5
    y = base+h-r*1.35
    p = arch(r,y,r*1.35,6,base)
    slab(b,p,-.05,back,tint,STONE)
    strip(b,p,.22,back-.105,depth,LIME,.045)
    strip(b,arch(r*.80,y,r*1.08,5,base),.095,back-.035,depth*.71,ASH)
    block(b,0,base,w+.42,.23,depth+.13,BONE)
    for s in SIDES:
        block(b,s*r,y,.33,.23,depth+.07,LIME)


def king(b,i):
    """Processional effigies in folded mantles. One of the crowns has fallen."""
    c = pick(b,('c4b59a','b9ab97','ccbaa0'))
    b.loft([((0,y,z),r,d) for y,z,r,d in
            ((0,0,.52,.32),(.26,0,.46,.30),(1.4,0,.325,.24),(2.15,0,.52,.31),
             (2.29,.02,.47,.28),(2.46,.01,.17,.18))],CUT,c,9,False)
    for k in range(5):
        x=(k-2)*.176
        b.loft([((x,.04,.25-abs(x)*.23),.132,.15),((x*.84,.62,.225),.109,.11),
                ((x*.58,1.72,.17),.05,.06)],CUT,pick(b),5,False)
    for s in SIDES:
        b.loft([((s*.42,.15,-.12),.19,.22),((s*.36,1.53,-.08),.17,.22),
                ((s*.43,2.17,0),.20,.27),((s*.28,2.36,0),.2,.19)],STONE,ASH,6,False)
        y=1.63+s*(.1+.045*(i%3))
        b.loft([((s*.44,2.22,0),.165,.19),((s*.48,1.66,.17),.18,.18),
                ((s*.19,y,.39),.12,.14)],CUT,c,7,False)
        b.rock((s*.12,y,.405),(.146,.14,.136),CUT,BONE,1,.09,1,0)
    block(b,0,.95,.143,1.57,.47,ASH,.32)
    block(b,0,1.35,.64,.1,.5,LIME,.345)
    b.rock((0,1.96,.41),(.14,.165,.154),CUT,LIME,1,.06,1,0)
    with b.at((0,2.36,.056),(7,(i%3-1)*14,0)):
        b.loft([((0,0,0),.19,.20),((0,.24,0),.276,.262),((0,.52,0),.24,.22)],
               CUT,c,8,False)
        b.loft([((0,-.21 if i%2 else -.052,.27),.06,.04),((0,.11,.19),.207,.146),
                ((0,.21,.18),.205,.09)],CUT,ASH,7,False)
        block(b,0,.319,.448,.064,.262,SHADE,.155,.01)
        block(b,0,.395,.5,.09,.31,LIME,.15,.024)
        b.box((0,.28,.285),(.094,.187,.147),CUT,BONE,taper=.47)
        b.lathe([(.28,.43),(.317,.53),(.316,.603)],CUT,LIME,9,smooth=False)
        for k in range(7 if i!=3 else 3):
            with b.at(r=(0,360*k/7,0)):
                b.box((0,.664,.263),(.124,.237,.099),CUT,c,taper=.26)


def hound(b,y,d):
    with b.at((0,y,d)):
        b.loft([((0,-.46,-.4),.36,.36),((0,-.18,.36),.29,.29),
                ((0,.18,.81),.34,.285)],CUT,ASH,8,False)
        for s in SIDES:
            b.loft([((s*.24,.14,.66),.155,.15),((s*.34,.52,.66),.12,.095),
                    ((s*.50,.84,.32),.027,.035)],CUT,SOIL,6,False)
            b.rock((s*.242,.24,1.04),(.125,.076,.096),CUT,SHADE,1,.07,1,0)
            beam(b,(s*.058,.34,1.09),(s*.36,.425,.883),.166,.123,LIME,CUT)
            b.loft([((s*.25,-.12,1.38),.018,.019),((s*.238,.145,1.33),.067,.069)],CUT,BONE,5,False)
        block(b,0,.03,.57,.313,1.51,SOIL,.9,.07)
        block(b,0,.12,.66,.23,1.46,ASH,.9,.064)
        block(b,0,-.26,.50,.15,1.36,LIME,.68)
        block(b,0,-.105,.383,.19,1.21,'302a28',.78)


def finial(b,x,y,z,r,h):
    b.loft([((x,y+t*h,z),r*u,r*u) for t,u in
            ((0,1),(.12,1),(.16,1.21),(.21,.94),(.76,.246),(.8,.36),(.85,.2),(1,.028))],
           CUT,ASH,8,False,phase=pi/8)
    for s in SIDES:
        for k in (-1,1):
            b.loft([((x+s*r*.57,y,z+k*r*.57),r*.31,r*.31),
                    ((x+s*r*.57,y+.16*h,z+k*r*.57),r*.25,r*.25),
                    ((x+s*r*.57,y+.43*h,z+k*r*.57),.018,.018)],CUT,LIME,5,False)


def pier(b,h):
    for i,(a,e,w,d) in enumerate(((2,6.58,1.44,.84),(6.58,11.32,1.31,1.13),
                                  (11.32,17.15,1.15,.93),(17.15,h,.96,.73))):
        chain(b,0,a,e,w,d,round((e-a)/.74))
        course(b,0,e,w+.32,d+.16,.86)
        if i in (1,3):
            strip(b,arch(.25,e-.97,.48,5,a+.51),.123,d-.05,d+.16,ASH,.037)
        if i<2:
            b.colbox((0,(a+e)/2,d/2),(w,e-a,d))
    block(b,0,2.45,1.61,.9,.879,ASH,bev=.061)
    hound(b,17.02,.93)
    finial(b,0,h+.12,.38,.76,4.74)


def scar(b):
    # Fracture stitched across the nose of the eastern pier.
    p = [(-.4,11.26),(-.17,10.36),(.24,9.63),(.08,9.43),(.17,8.96),
         (-.26,8.52),(-.12,7.88),(-.2,7.53),(.18,6.62)]
    strip(b,p,.073,1.07,1.159,'463935')
    strip(b,[p[4],(.45,8.62),(.66,8.19)],.038,1.05,1.157,SHADE)
    for x,y,a in ((-.07,10.1,17),(.11,9.36,-8),(-.14,8.03,9)):
        with b.at((x,y,1.146),(0,0,a)):
            block(b,0,0,.82,.116,.106,IRON,-.12,.017,METAL)
            for s in SIDES:
                block(b,s*.38,0,.17,.34,.14,RUST,-.12,.023,METAL)
                b.rock((s*.38,0,.15),(.07,.07,.065),METAL,IRON,1,.1,1,0)


def scaffold(b):
    # Putlogs enter the masonry. The lower deck is missing its outer boards.
    xs = (6.04,8.84,11.69,13.42)
    for i,x in enumerate(xs):
        beam(b,(x,8.15,1.66),(x+.08,16.42-(i==2)*1.17,1.71),.185,.18)
        beam(b,(x,6.97,-.14),(x,9.34,1.71),.17,.19)
        for y in (9.44,13.46):
            beam(b,(x,y,-.10),(x,y,2.08),.23,.21)
            for j in range(3):
                b.box((x+.055,y+.12*j,1.69),(.245,.08,.257),'leather','977655')
            block(b,x,y,.114,.115,2.13,IRON,2,.017,METAL)
        if i:
            beam(b,(xs[i-1],9.52,1.82),(x,13.4,1.81),.13,.11,'946844')
    for y in (9.635,13.65):
        for j in range(4):
            w=8.07 if y>11 or j<2 else 5.42
            with b.at((5.7+w/2,y,.53+j*.329),(0,0,b.r.uniform(-.30,.30))):
                b.box((0,0,0),(w,.145,.307),WOOD,pick(b,('875e3c',OAK,'805738')),.023)
        b.colbox((9.74,y,.99),(8,.19,1.31 if y>11 else .68))
    beam(b,(5.9,14.65,1.68),(13.66,14.43,1.72),.154,.133)
    for x in (6.95,7.66):
        beam(b,(x,9.65,2.02),(x,14.95,1.48),.11,.108)
    for i in range(11):
        beam(b,(6.88,9.94+i*.385,1.99-.039*i),(7.73,9.94+i*.385,1.99-.039*i),.086,.09)


def front(b):
    with b.at((0,0,1.75)):
        portal(b)
        with b.at((0,17.86,0)):
            rose(b)
        for s in SIDES:
            with b.at(k=(s,1,1)):
                # A carved sunken shield sits in each spandrel of the great door.
                with b.at((3.775,11.627,0)):
                    slab(b,[(-.87,.84),(.87,.84),(.75,-.25),(0,-1),(-.75,-.25)],
                         -.058,.208,ASH,STONE,bevel=.091)
                    hoop(b,0,.138,.426,.126,.152,.34,SOIL,f=.035)
                    for k in SIDES:
                        strip(b,[(0,-.54),(0,.11),(.315*k,.46)],.125,.188,.352,LIME,.03)
                for x,h in ((5.53,28.42),(12.62,22.12)):
                    with b.at((x,0,0)):
                        pier(b,h)
                        if s==1 and x>10:
                            scar(b)
                block(b,9.04,9.89,7.3,15.77,.042,'a99e8d',layer=STONE)
                for y,d in ((2.49,.48),(10.97,.53),(11.42,.88),(17.25,.86)):
                    course(b,9.04,y,7.31,d,.96)
                for i,x in enumerate((6.85,8.98,11.11)):
                    with b.at((x,0,0)):
                        niche(b,1.77,2.95,7.2,.073,.345,'938977')
                        niche(b,1.48,11.78,4.91,.12,.59,SHADE)
                        with b.at((0,11.85,.45)):
                            king(b,i+3*(s>0))
                        niche(b,1.62,17.81,8.56-i*1.9,.06,.32,'83796c')
                        stain(b,0,2.89,.049,.55)
                        for s1 in SIDES:
                            stain(b,.61*s1,9.08,.073,1.23,'796e5a')
                            stain(b,.44*s1,15.72,.121,.69,'383431')
                        block(b,0,11.52,1.68,.34,1,ASH)
                        b.colbox((0,11.59,.416),(1.62,.52,.96))
                strip(b,[(.01,34.42),(14.44,20.8)],.65,-.06,1,LIME,.085)
                strip(b,[(.03,33.74),(13.36,21.12)],.19,-.04,.53,SOIL,.059)
                for i in range(16):
                    with b.at((.52+i*.877,34.30-i*.827,.886),(0,0,-43.36)):
                        block(b,0,0,1.21,.37,.34,pick(b),-.63,.054)
                if s<0:
                    scaffold(b)
        for x,h in ((-2.36,5.14),(0,7.61),(2.36,5.14)):
            with b.at((x,0,0)):
                niche(b,1.95,24.31,h,.06,.456,'695e53')
        course(b,0,24,10.6,.72)
        finial(b,0,33.67,.9,.72,3.84)


def window(b,w,h,chapel=False):
    """Origin at the exterior sill of an opening in kit.wall."""
    r = w*.5
    spring = h-min(w*.62,h*.45)
    # Two glass faces sandwich the old chapel tiles within the reveal.
    z = -.35 if chapel else -.51
    slab(b, [(-r-.04,-.04),(r+.04,-.04),(r+.04,h+.04),(-r-.04,h+.04)],
         -.65 if chapel else -.61,z,pick(b,('a37348','966440','b0824e')),'paint',.8)
    p = arch(r,spring,h-spring,7,0,.05)
    strip(b,p,.28,z-.05,.14,ASH,.045)
    wedges(b,arch(r+.154,spring,h-spring+.19,6,shift=.05),.36,-.05,.332)
    for s in SIDES:
        chain(b,s*(r+.145),0,spring,.365,.315,max(4,round(spring/.64)))
        block(b,s*(r+.145),spring,.5,.22,.397,BONE)
        strip(b,[(s*(r-.156),0),(s*(r-.156),spring)],.087,z-.02,.07,SOIL,.03)
    strip(b,arch(r+.36,spring,h-spring+.405,8,shift=.05),.119,-.055,.429,LIME,.036)
    course(b,0,-.148,w+1.15,.478,.83)
    block(b,0,-.06,w+.28,.14,.17,ASH,z-.14)
    # Dark stone forks rise from a common mullion into a circular light.
    t = r-.11
    y = spring-.23*t
    block(b,0,y/2,.145,y+.07,.016,SOIL,z-.035)
    for s in SIDES:
        with b.at((s*t*.5,0,0)):
            strip(b,arch(t*.5,y,t*.7,5),.123,z-.034,.054,SOIL,.028)
        stain(b,s*r*.78,-.29,0,.92)
    hoop(b,0,spring+.749*t,.329*t,.119,z-.04,.099,ASH,f=.021)
    for i in range(1,max(3,int(y/.81))):
        block(b,0,y*i/max(3,int(y/.81)),w-.16,.056,z+.094,IRON,z-.037,0,METAL)
    if chapel:
        # This face is also visible from the nave.
        block(b,0,y*.5,.12,y,-.593,SOIL,-.804)
        for i in range(1,5):
            block(b,0,i*h*.195,w,.065,-.61,IRON,-.733,0,METAL)


def hall_windows(b):
    for s in SIDES:
        for z in (-3.5,-13,-19.5,-26,-36):
            with b.at((s*13.75,11.3,z),(0,90*s,0)):
                window(b,2.4,6.6)
        with b.at((s*13.75,0,-22.5),(0,90*s,0)):
            course(b,0,10.6,46,.34,.75)
            course(b,0,18.9,46,.46)
    with b.at((0,3.2,-46.75),(0,180,0)):
        window(b,2.2,3.4)


def gate(b):
    # z +/-2.8 is the chamber between arch walls, ceiling y=10.15.
    for s in SIDES:
        with b.at((s*3.4,0,0),(0,-s*90,0)):
            for i in range(8):
                block(b,-2.45+i*.7,.113,.692,.337,b.r.uniform(.281,.344),
                      pick(b,(SOIL,'686255','605e55')),bev=.064)
            for i in range(4):
                block(b,-2.1+i*1.4,.558,1.403,.634,.061,'575745',layer='mossrock')
            for x in (-2.5,0,2.5):
                chain(b,x,.26,9.67,.497,.174,13)
                course(b,x,6.19,.756,.317,.58)
                for y in (.48,9.55):
                    block(b,x,y,.74,.38,.32,ASH)
            # Blackened recess and wrapped torch with two iron retaining hoops.
            x = -s*.98
            for k in range(6):
                stain(b,x+b.r.uniform(-.21,.21),4.55+b.r.uniform(-.34,.4),.009,.8,'49403b',2)
            block(b,x,2.47,.319,.793,.083,IRON,-.07,.025,METAL)
            beam(b,(x,2.23,0),(x,2.39,.2),.11,.1,IRON,METAL)
            b.cyl((x,2.11,.169),(x,2.97,.208),.059,.079,WOOD,OAK,24)
            for y in (2.42,2.73,2.93):
                b.lathe([(.091,0),(.12,.02),(.122,.083),(.107,.097)],METAL,
                        RUST if y==2.73 else IRON,24,(x,y,.204))
            b.flame((x,3.01,.21),.26,.65)
            b.mark('warm',(x,3.19,.51))
        # Chipped jambs and voussoirs follow the existing segmented arch.
        with b.at((0,0,4.4*s),(0,90-90*s,0)):
            spring=8.6-6.4*.62
            p=[(3.38*sin(i*pi/16),spring+4.169*cos(i*pi/16)**.8) for i in range(9)]
            p=p[::-1]+[(-x,y) for x,y in p[1:]]
            wedges(b,p,.543,-1.62,.24)
            strip(b,p,.624,-1.69,-1.49,SOIL,.046)
            strip(b,arch(3.63,spring,4.43,12,shift=.01),.166,-.06,.30,ASH,.052)
            for k in SIDES:
                chain(b,k*3.39,0,spring,.566,.221,8,z=-1.64)
                block(b,k*3.39,spring,.78,.249,.31,LIME)
                for j in range(4):
                    block(b,k*3.15,.134,.265,.355,-.4*j+.146,SOIL,-.4*j-.423,.054)
                stain(b,k*3.35,4.5,.244,.96)
    # Iron shoes and riveted straps over the old raised lattice.
    for i in range(7):
        x = -2.7+.9*i
        block(b,x,8.38,.178,3.21,2.304,IRON,2.099,.019,METAL)
        slab(b,[(x,6.45),(x-.165,6.93),(x+.165,6.93)],2.064,2.352,RUST,METAL,bevel=.024)
        for j in range(3):
            y=7.1+j*.9
            block(b,x,y,.26,.27,2.406,IRON,2.184,.024,METAL)
            b.rock((x,y,2.402),(.078,.078,.059),METAL,BRASS,1,.05,1,0)
    for y in (7.1,8,8.9):
        block(b,0,y,6.31,.147,2.362,RUST,2.23,.022,METAL)
    # Shallow cross ribs in each bay, keep the crown within 34 cm of the soffit.
    for z in (-2.5,0,2.5):
        with b.at((0,0,z)):
            strip(b,[(3.3-6.6*i/12,9.91+.282*sin(pi*i/12)) for i in range(13)],
                  .195,-.146,.146,ASH,.044)
    for z in (-1.25,1.25):
        for k in SIDES:
            with b.at((0,0,z),(0,k*20.75,0)):
                strip(b,[(3.52-7.04*i/12,9.92+.182*sin(pi*i/12)) for i in range(13)],
                      .214,-.12,.12,LIME,.043)
        b.lathe([(.18,0),(.32,.089),(.34,.286)],CUT,SOIL,8,(0,9.832,z),False)
        for x in (-1.72,1.72):
            with b.at((x,10.15,z),(90,0,0)):
                block(b,0,0,.85,.39,.036,'201d1b',-.05,layer=STONE)
                strip(b,[(-.43,-.2),(.43,-.2),(.43,.2),(-.43,.2)],.149,-.05,.179,ASH,.04,loop=True)


def chapel_pier(b,height):
    for a,y,w,d in ((.01,2.11,1.31,.86),(2.11,6.84,1.06,.69),(6.84,height,.786,.44)):
        chain(b,0,a,y,w,d,round((y-a)/.61))
        course(b,0,y,w+.13,d+.116,.62)
        if d>.5:
            b.colbox((0,(a+y)/2,d/2),(w,y-a,d))
    block(b,0,.26,1.44,.62,.93,SOIL,layer='mossrock')
    for s in SIDES:
        stain(b,.32*s,2.02,.884,.68)


def porch(b):
    # Pillars stand well outside the passage, inside the eaves of the roof.
    for s in SIDES:
        x=2.45*s
        chain(b,x,0,4.37,.866,.655,7)
        for y in (.284,4.24):
            block(b,x,y,1,.51,3.31,ASH,2.31,.07)
            with b.at((0,0,2.81)):
                course(b,x,y+.25,1.1,.587,.49)
        b.lathe([(.453,0),(.42,.25),(.32,.37),(.28,3.28),(.37,3.43),(.443,3.58)],
                CUT,SOIL,24,(x,.5,2.81))
        b.colbox((x,2.22,2.81),(.82,4.45,.82))
        b.colbox((x,2.2,.28),(.84,4.4,.635))
        block(b,x,4.73,.65,.52,3.54,OAK,-.084,.055,WOOD)
        beam(b,(x,3.56,2.84),(x,4.53,1.71),.23,.24)
        for i in range(11):
            with b.at((s*(.21+i*.294),7.3-i*.245,1.74),(0,0,-s*39.8)):
                for j in range(5):
                    b.box((0,.055,.785*(j-2)),(.492,.146,.775),'slate',
                          pick(b,('474854','595961','50505a')),.026)
        beam(b,(0,7.29,3.67),(s*3.55,4.33,3.67),.305,.34,OAK)
        block(b,x,4.986,.18,.84,3.878,IRON,3.623,.031,METAL)
        for y in (4.745,5.223):
            b.rock((x,y,3.88),(.07,.07,.055),METAL,BRASS,1,0,1,0)
    wedges(b,arch(2.39,4.37,1.92,8),.48,2.46,3.186)
    strip(b,arch(2.11,4.37,1.65),.198,2.55,3.24,SOIL,.047)
    strip(b,arch(1.85,3.48,2.19,9,.01),.49,-.054,.531,LIME,.068)
    strip(b,arch(1.61,3.48,1.97,9,.01),.166,-.048,.348,SOIL,.039)
    for z in (.24,1.76,3.22):
        for s in SIDES:
            beam(b,(0,7.05,z),(s*3.26,4.33,z),.245,.237)
    block(b,0,7.27,.446,.39,3.96,ASH)
    b.colbox((0,6.32,1.71),(2.6,.48,3.67))


def chapel(b):
    for s in SIDES:
        with b.at((7.5*s,0,0),(0,90*s,0)):
            for z in (10,4,-4,-10):
                with b.at((z,2.8,0)):
                    window(b,1.6,6,True)
            for z in (-13.46,-7,0,7,13.46):
                with b.at((z,0,0)):
                    chapel_pier(b,10.42)
            for y in (.49,2.16,10.32):
                course(b,0,y,28.48,.421,.78)
            for i in range(29):
                block(b,i-14,10.774,.99,.40,.726,pick(b,('545058','646069','494953')),
                      -.14,.04,'slate')
        with b.at((0,0,14.5*s),(0,90-90*s,0)):
            for k in SIDES:
                with b.at((k*6.48,0,0)):
                    chapel_pier(b,10.95)
                    finial(b,0,10.95,.17,.531,2.69)
                with b.at((k*4.52,0,0)):
                    niche(b,1.78,1.82,7.85,.103,.39,'948878')
                    course(b,0,.54,4.4,.47,.78)
                strip(b,[(0,19.31),(k*7.88,10.76)],.462,-.11,.817,LIME,.064)
                for i in range(13):
                    with b.at((k*(.32+i*.625),19.481-i*.674,.57),(0,0,-k*47)):
                        block(b,0,0,.92,.34,.482,pick(b),-.86,.047)
            course(b,0,10.59,14.87,.533)
            if s==1:
                porch(b)
                with b.at((0,8.971,0)):
                    slab(b,circle(1.34),-.059,.083,'494039',STONE)
                    hoop(b,0,0,1.264,.26,-.05,.447,LIME,f=.062)
                    for i in range(6):
                        with b.at(r=(0,0,i*60)):
                            hoop(b,0,.734,.365,.128,.05,.278,ASH)
                            slab(b,circle(.327,24,0,.734),.037,.151,'8f5b38','paint',.8)
            else:
                with b.at((0,3,0)):
                    window(b,3.4,7,True)
            for k in (-1,0,1):
                with b.at((k*1.99,0,0)):
                    niche(b,1.504,11.18,5.55-abs(k)*2.29,.061,.318,SOIL)
    for i in range(31):
        block(b,0,19.256,.812,.631,-14.31+i*.99,pick(b),-15.32+i*.99,.061)
    # A split-arm processional cross carried on a stone corbel in front of the belfry.
    with b.at((0,18.84,15.24)):
        block(b,0,.465,.86,1.18,.56,ASH,-.94)
        block(b,0,2.12,.283,2.71,.36,SOIL,-.11)
        hoop(b,0,2.44,.753,.187,-.076,.38,LIME,f=.032)
        for t in (0,90,-90):
            with b.at((0,2.44,0),(0,0,t)):
                slab(b,[(-.139,0),(.139,0),(.147,.97),(-.147,.97)],-.147,.415,LIME,bevel=.03)
                for k in SIDES:
                    strip(b,[(0,.731),(k*.263,1.123)],.167,-.118,.376,ASH,.039)
        slab(b,circle(.213,24,0,2.44),.348,.501,BRASS,METAL,bevel=.038)


def ivy(b,x,h):
    for k in SIDES:
        a=b.r.uniform(-.61,.61)
        path=[]
        for i in range(10):
            t=i/9
            u=x+k*(.31*sin(i+a)+1.42*t**2)+a*t
            y=t*h*(.91+.09*k)
            path.append(((u,y,.066),.146*(1-.88*t),.115*(1-.80*t)))
            if i<2: continue
            for j in range(3):
                sc=b.r.uniform(.78,1.26)
                b.card((u,y,.133),(k*b.r.uniform(-.84,.95),-.93,.16),
                       (1,b.r.uniform(-.35,.35),b.r.uniform(-.41,.41)),1.18*sc,1.35*sc,
                       'vine' if j==1 else 'broad',pick(b,('3e492d','4f5838','626036','39412e')),
                       (0,.38,1),.89,.115)
        b.loft(path,'bark','514332',6,False)


def ward_run(b,length,n,green):
    span=length/n
    for i in range(n):
        m=(i+.5)*span
        for j in range(3):
            x=(i+(j+.5)/3)*span
            block(b,x,10.64,span/3,.533,.83,pick(b))
            block(b,x,10.28,span/3,.231,.621,ASH,bev=0)
            with b.at((x,0,0),(0,90,0)):
                slab(b,[(.12,8.86),(-.174,8.86),(-.459,9.65),(-.792,10.20),
                        (-.792,10.4),(.12,10.4)],-.38,.38,pick(b),STONE,bevel=.038)
            block(b,x,9.83,1.02,.234,.663,ASH)
            b.colbox((x,10.53,.32),(span/3,.724,.8))
        # Slits splayed to the yard, set in a short surround.
        block(b,m,5.62,.74,2.26,.038,'25232a')
        for k in SIDES:
            block(b,m+k*.318,5.61,.403,2.32,.258,ASH,bev=.076)
        block(b,m,6.92,1.364,.346,.395,LIME)
        block(b,m,4.48,1.272,.273,.376,LIME)
        stain(b,m,4.36,0,1.13)
        if i%3==green:
            ivy(b,m+span*.26,b.r.uniform(5,9.84))
    for i in range(n+1):
        with b.at((i*span,0,0)):
            block(b,0,2.29,1.581,4.61,.931,'968c7b',layer=STONE)
            block(b,0,7.07,1.26,4.67,.633,'b8ad99',layer=STONE)
            for y,width,d in ((.53,1.85,1.084),(4.66,1.74,1.03),(9.5,1.53,.76)):
                block(b,0,y,width,.398,d,pick(b),bev=.071)
            b.colbox((0,2.31,.416),(1.57,4.71,1.02))
            b.colbox((0,7.09,.282),(1.25,4.86,.691))


def ward(b):
    for s in SIDES:
        for z,a,inner in ((102.2,180,19),(-102.2,0,9)):
            with b.at((s*(inner+1),0,z),(0,a,0),(s*(1 if not a else -1),1,1)):
                ward_run(b,96-inner,6,1 if s>0 else 2)
        for lo,hi,n in ((-94,-59,3),(-38,-18,2),(6,26,2),(47,94,4)):
            with b.at((s*104.2,0,lo),(0,-90*s,0),(s,1,1)):
                ward_run(b,hi-lo,n,0 if s>0 else 1)
        for z in (-55,30):
            # The open side of the stair is at x=101.7. Anchor each post
            # below the tread nose and keep the 2.4 m walking surface clear.
            with b.at((s*101.622,0,z+15),(0,0,0),(s,1,1)):
                for j in range(18):
                    y=11*j/17
                    p=-15*j/17
                    block(b,0,y+.45,.166,1.61,p+.109,OAK,p-.1,.025,WOOD)
                    block(b,0,y+1.23,.226,.21,p+.13,IRON,p-.132,.023,METAL)
                    block(b,.09,y-.085,.406,.305,p+.146,ASH,p-.151)
                for y in (.39,1.126):
                    beam(b,(0,y,.19),(0,11+y,-15.093),.187,.169)
                with b.at((0,6.21,-7.48),(36.25,0,0)):
                    b.colbox((0,0,0),(.15,1.02,18.618))


def retaining_bay(b,width,full):
    # Existing blind panel stands .27 proud, at y=2.2 to 9.4 above the court.
    w=(width-1.2)*.62
    r=w/2
    if full:
        block(b,0,5.694,w-.08,6.996,.324,'887f71',.16,.045,STONE)
    for s in SIDES:
        block(b,s*r,5.832,.438,7.207,.484,LIME,.035,.052,STONE)
        block(b,s*r,9.26,.66,.311,.61,BONE)
    strip(b,arch(r,9.326,1.221,5),.405,.038,.508,LIME,.061 if full else 0)
    block(b,0,2.14,w+.968,.35,.635,ASH)
    block(b,0,2.391,w+.69,.19,.473,LIME)
    if full:
        strip(b,arch(r*.754,8.22,1.466,5,2.47),.188,.211,.419,SOIL,.044)
    block(b,0,13.498,width-1.18,.161,.423,SOIL,.211)
    if full:
        block(b,0,12.561,width-1.16,.197,.45,ASH,.21)
    for s in SIDES:
        stain(b,s*r*.74,2.062,0,1.08,'646445')
        for i in range(2 if full else 1):
            u=s*(r*.7+b.r.uniform(-.81,.81))
            b.rock((u,.081,.116),(.513,.154+b.r.uniform(.08,.51),.252),
                   'mossrock',pick(b,('5b603e','676441','4d5539')),1,.43,.47,1)
    if full:
        with b.at((0,11.19,.383),k=.64):
            hound(b,0,.1)
        stain(b,0,9.917,.325,1.576,'595644')
        b.colbox((0,11.19,.9),(.392,.364,1.05))
    else:
        block(b,0,11.312,.784,.61,.683,ASH)
        block(b,0,11.293,.426,.304,.691,SHADE,.532)


def terrace(b):
    for x,z,yaw,length,n in ((-52,11,0,42.4,4),(9.6,11,0,42.4,4),
                             (52,11,90,87,10),(52,-76,180,104,12),
                             (-52,-76,-90,87,10)):
        with b.at((x,0,z),(0,yaw,0)):
            for i in range(n):
                with b.at(((i+.5)*length/n,0,0)):
                    retaining_bay(b,length/n,yaw==0 or i%5==2)


def out(b,name):
    b.farv=coarse(b,0.6)
    # The 60 cm grid welds the web to the rear disc. At distance only keep
    # outward bevels and faces of the wheel and arch in their exact positions.
    for d in b.wheel + b.orders:
        mask=d['n'][:,0,2]>.48
        if mask.any():
            b.farv['s'].append({k:v[mask].copy() for k,v in d.items()})
    b.k['s'].extend(b.wheel + b.orders)
    b.even();b.save(name,2.,14,split=5.)


def castle_front():
    b=B(608)
    with b.at((0,12.4,0)):
        front(b)
        hall_windows(b)
    with b.at((0,0,104)):
        gate(b)
    with b.at((62,0,44)):
        chapel(b)
    ward(b)
    terrace(b)
    out(b,'castle_front')


if __name__=='__main__':
    castle_front()


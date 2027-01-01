"""Lamp towns. Run in Blender background. Optional arguments after --:
piece suffixes to build a subset, and/or eye, high, rear, night, distant, street
to photograph the exports. 'look' skips rebuilding, 'draft' skips AO for studies.
"""
import os, sys, math, random
from contextlib import nullcontext
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE)
from kit import B,hexc,norm,GAME
from math import sin,cos,pi,ceil,hypot,degrees,atan2

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
wood='573830'; bark='392932'; grain='805139'; honey='ad754a'; tar='28222a'
red='873e30'; iron='36343a'; bronze='ae8050'; ash='77716a'; slate='515866'
cap='707784'; mud='594738'; lime='c1a887'; chalk='d2bc98'; moss='697044'
stone=['82796a','696866','8e8276','716963','605958','85807a']
timber=[wood,'654338','6d4534','644233','4d3531']
tile=['59616e','535965','636875','4b515e','626875']
amber='ffb257'
S=(-1,1)
def tone(c,a):
    return hexc(c)*a
def col(b,p,d):
    if not b.dist:b.colbox(p,d)
def count(k):return sum(len(d['p']) for ds in k.values() for d in ds)
def detail(b):return b.detail() if not b.dist else nullcontext()

# Rings in counterclockwise order looking down the shaft of a timber.
def strip(b,a,z,c,layer,soft=False,wear=0,ends=True):
    a=np.array(a); z=np.array(z); n=len(a); v=np.concatenate((a,z))
    i=np.arange(n); j=(i+1)%n
    t=np.concatenate((np.stack([i,j,j+n],1),np.stack([i,j+n,i+n],1)))
    if ends:
        k=np.arange(1,n-1)
        t=np.concatenate([t,np.stack([k*0,k+1,k],1),np.stack([k*0,k,k+1],1)+n])
    pts=v[t]; normals=None
    if soft:
        nn=norm(np.cross(np.roll(a,-1,axis=0)-a,z-a))
        # Broader planes stay flat; the cut corners interpolate their normals.
        normals=np.tile(np.repeat(nn[1::2],2,0), (2,1))
        normals=np.roll(normals,1,axis=0)[t]
        if ends:
            e=norm(z.mean(0)-a.mean(0))
            normals[2*n:3*n-2]=-e;normals[3*n-2:]=e
    b.tri(pts,normals,None,layer,c)
    if wear:
        d=(b.detv if b.det and not b.dist else b.cur)['s'][-1]
        d['c'][:2*n:2,:,:3]*=1+wear
        d['u2']=d['u2'].copy();d['u2'][:2*n:2,:,0]+=.25

def beam(b,p,q,w,h=None,c=wood,cut=.16,layer='boards',ends=True):
    h=h or w
    p=np.array(p,float);q=np.array(q,float);u=norm(q-p)
    v=norm(np.cross((0,1,0) if abs(u[1])<.91 else (0,0,1),u));l=np.cross(u,v)
    if b.dist or (b.compact and cut<=.16 and max(w,h)<.345):cut=0
    x=w*.5;y=h*.5;t=min(x,y)*cut*2
    ring=[(-x,-y+t),(-x+t,-y),(x-t,-y),(x,-y+t),(x,y-t),(x-t,y),(-x+t,y),(-x,y-t)] if t else [(-x,-y),(x,-y),(x,y),(-x,y)]
    r=np.array(ring);d=r[:,:1]*v+r[:,1:]*l
    with detail(b) if min(w,h)<.15 else nullcontext():
        strip(b,d+p,d+q,c,layer,bool(cut),.22 if cut else 0,ends)
def box(b,p,d,c=wood,l='boards',bev=False):
    x,y,z=p;w,h,r=d
    if bev:
        if h>max(w,r):beam(b,(x,y-h/2,z),(x,y+h/2,z),w,r,c,.14,l)
        elif w>r:beam(b,(x-w/2,y,z),(x+w/2,y,z),r,h,c,.15,l)
        else:beam(b,(x,y,z-r/2),(x,y,z+r/2),w,h,c,.15,l)
        return
    with detail(b) if min(d)<.15 else nullcontext():
        b.box(p,d,l,c)
        # small square cuts and hidden stock don't need the kit's second bevel
        if not b.dist:b.solids.pop()
def stake(b,x,z,y,h,w=.32,c=wood):
    box(b,(x,(y+h)/2,z),(w,h-y,w),c,bev=True)
def rock(b,p,d,c=None,l='crag'):
    # a split, bruised block, seldom squared on all four corners
    rng=b.rand;w,h,r=d
    if b.dist:box(b,p,d,c or ash,l);return
    pts=[]
    for Y in [-.5,.5]:
        ring=[]
        for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]:
            a=rng.uniform(.11,.38)*min(w,r)
            for i in (1,0) if x==y else (0,1):
                ring.append([x*(w/2-a*(1-i)),Y*h+rng.uniform(-.115,.115)*h,y*(r/2-a*i)])
        pts.append(np.array(p)+ring)
    strip(b,pts[1],pts[0],c or rng.choice(stone),l,False,.16)
def log(b,p,q,r,c=wood,n=8,r2=None,l='bark'):
    with detail(b) if r<.075 else nullcontext():
        b.cyl(p,q,r,r2,l,c,n=n,smooth=False)
def peg(b,x,y,z,r=.055):
    if not b.dist:
        with detail(b):b.cyl((x,y,z-.05),(x,y,z+.03),r,r*.88,'boards',honey,n=5,smooth=False)
def slab(b,a,z,c,layer='slates'):
    strip(b,a,z,c,layer)

def foundation(b,w,d,h=.86,door=0,n=3):
    # Entire footing, including the walls on slopes.
    box(b,(0,(h-1.55)/2,-.105),(w+.12,h+1.55,d-.21),'70685f' if b.dist else '494342','ashlar')
    col(b,(0,(h-1.55)/2,0),(w+.36,h+1.55,d-.15))
    if b.dist:return
    for j,(span,dep) in enumerate([(w,d),(d,w)]*2):
        with b.at(r=(0,90*j,0)):
            for i in range(n):
                y=-.29+(h+.29)*(i+.5)/n
                start=-span/2-(.28 if (i+j)%2 else -.22);end=-start
                runs=[(start,end)]
                if not j and door is not None:runs=[(start,door-.74),(door+.74,end)]
                for a,z in runs:
                    m=max(1,round((z-a)/(1.404 if b.code=='02' else 1.03)))
                    for k in range(m,0,-1):
                        L=(z-a)/k*(b.rand.uniform(.73,1.24) if k>1 else 1)
                        rock(b,(a+L/2,y,dep/2+.03), (L-.012,(h+.29)/n-.01,.56-.076*i+b.rand.random()*.146))
                        a+=L
            for s in S:
                x=s*(span*.5-b.rand.random()*.83)
                b.rock((x,-.07,dep*.5+.25),(.59,.31,.4),'lightearth',mud,1)
                for i in range(3):
                    b.rock((x+b.rand.uniform(-.44,.44),.07,dep*.5+.37),(.21,.15,.19),'lightmoss',b.rand.choice([moss,'575739',ash]),1)

def lamp(b,p,drop=.78,k=1,mark=True):
    with b.at(p,k=k):
        y=-drop/k
        if not b.dist and mark:b.mark('warm',(0,y,0))
        if b.dist:
            box(b,(0,y+.32,0),(.08,.38,.08),iron)
            b.box((0,y,0),(.4,.55,.4),'paint','ff8c37',emit=1.2)
            return
        log(b,(0,.03,0),(0,y+.25,0),.028,tar,6)
        b.lathe([(.126,-.28),(.203,-.2),(.239,-.09),(.236,.11),(.2,.21),(.124,.28)],'fabric','ff8939',10,(0,y,0),emit=1.45,tints=['b64a22','ed672a','ffab42','ffbf59','ff8129','cf5121'])
        for s in S:
            log(b,(0,y+s*.247,0),(0,y+s*.326,0),.162,iron,10,.13,'brushed')
            with detail(b):
                for v,r in [(.18,.219),(.098,.244)]:
                    log(b,(0,y+s*v,0),(0,y+s*(v+.016),0),r,'9d4926',10)
        log(b,(0,y-.3,0),(0,y-.51,0),.03,bronze,6,.07,'fabric')
def window(b,x,y,w=1.49,h=1.27,shut=1):
    # Wall origin on outside plaster. The paper sits 32cm inside the opening.
    with b.at((x,y,0)):
        if b.dist:
            box(b,(0,0,.03),(w+.24,h+.23,.17),bark)
            box(b,(0,0,.141),(.112,h,.084),wood)
            if b.code not in ('02','d','c'):box(b,(0,h*.221,.145),(w,.099,.09),wood)
            b.poly([(-w/2,-h/2,.128),(w/2,-h/2,.128),(w/2,h/2,.128),(-w/2,h/2,.128)],[(0,1,2,3)],'paint','d89752',emit=.80)
            return
        b.poly([(-w/2,-h/2,-.32),(w/2,-h/2,-.32),(w/2,h/2,-.32),(-w/2,h/2,-.32)],[(0,1,2,3)],'paint',amber,emit=.80)
        for s in S:
            box(b,(s*(w/2+.066),0,-.087),(.17,h+.16,.55),wood)
            box(b,(0,s*(h/2+.072),-.063),(w+.57,.186,.65),grain if s<0 else wood,bev=True)
            peg(b,s*w*.5,h/2+.07,.273)
        with detail(b):
            for i in range(1,6):
                box(b,((i/6-.5)*w,0,-.262),(.074 if i==3 else .043,h,.085),bark)
            for a in [-.31,.18,.31]:
                box(b,(0,h*a,-.251),(w,.044,.078),wood)
            if shut:
                a=shut*(w/2-.066)
                for i in range(3):box(b,(a+shut*(i-1)*.137,0,.13),(.132,h,.105),b.rand.choice(timber))
                for s in S:box(b,(a,s*h*.35,.19),(.46,.086,.07),grain)
def doorleaf(b,x):
    with b.at((x,.21,0)):
        box(b,(0,1.145,.082 if b.dist else -.18),(1.39,2.29,.25),bark if not b.dist else '875037')
        if b.dist:
            box(b,(0,2.39,.14),(2.1,.26,.44),tar)
            if b.code not in ('02','d'):
                for s in S:stake(b,s*.779,.142,.015,2.43,.204,wood)
            return
        patina(b)
        for i in range(7):
            box(b,((i-3)*.19,1.15,-.022),(.184,2.26,.128),b.rand.choice(['81503a','935e41','774332']))
        for s in S:
            stake(b,s*.82,.054,-.04,2.52,.315,red if s<0 else wood)
            rock(b,(.82*s,.145,.04),(.44,.55,.56))
            box(b,(0,1.16+s*.81,.078),(1.39,.164,.13),wood,bev=True)
            box(b,(-.47,1.16+s*.81,.164),(.55,.094,.055),iron,'brushed')
            for a in [-.61,-.36,.57]:peg(b,a,1.16+s*.81,.19,.037)
            peg(b,s*.8,2.41,.36,.074)
        beam(b,(-1.19,2.41,.04),(1.2,2.446,.04),.63,.286,grain)
        box(b,(0,2.61,0),(2.17,.127,.61),tar,bev=True)
        box(b,(.43,1.09,.064),(.21,.33,.087),iron,'brushed',True)
        with detail(b):
            log(b,(.43,1.14,.10),(.43,1.14,.205),.061,bronze)
            for i in range(8):
                def handle(a):return (.43+.086*cos(a*pi/4),1.054+.09*sin(a*pi/4),.194)
                log(b,handle(i),handle(i+1),.017,bronze,5)
        rock(b,(0,-.144,.2),(1.85,.295,.91),'988574')
        rock(b,(.087,-.302,.98),(1.57,.312,.78),'847867')
        col(b,(0,-.13,.18),(1.84,.29,.91))
        col(b,(.08,-.29,.96),(1.53,.31,.74))
def chimney(b,x,z,y,h,w=.96):
    y-=.66;h+=.66
    with b.at((x,y,z)):
        box(b,(0,h/2,0),(w*.94,h,w*.9),'5c5350','ashlar')
        col(b,(0,h/2,0),(w,h+.28,w))
        if b.dist:box(b,(0,h,0),(w+.24,.27,w+.18),ash);return
        n=ceil(h/(.532 if b.code=='02' else .4))
        for i in range(n):
            with b.at((0,h*(i+.5)/n,0),(0,90*i+b.rand.uniform(-3,3),0)):
                for s in S:rock(b,(s*w*.257,0,0),(.514*w,h/n,1.04*w),b.rand.choice(stone) if i<n-2 else '524c4a')
        rock(b,(0,h+.05,0),(w+.27,.21,w+.29))
        for s in S:box(b,(s*w*.35,h+.235,0),(.15,.29,w*.69),tar,'crag')
        rock(b,(0,h+.45,0),(w+.21,.185,w+.19),'635e59')
        col(b,(0,h+.33,0),(w,.4,w))

def roof(b,W,D,y,H,gable=0,shift=0,sweep=.59,small=False,one=False):
    """W,D are half spans, y is the top at the low point. Local ridge along X.
    Split the skin at the pitch changes, lap separate pans across the drip edge."""
    rng=b.rand
    def point(u,t,h=0):
        return (W*u,y+H*max(0,1-t)**1.53+sweep*(abs(u)**3.1*(.61+.46*t)+u*.163-.056*(1-u*u))+h,shift+(D-shift)*t)
    thick=.32 if small else .455
    for side in ([1] if one else S):
        with b.at(k=(1,1,side)):
            old=shift; shift*=side
            def panel(a,e,v,f,h,th,c,l='slates',front=0,back=0):
                def path(u):
                    return [point(u,v,h+back),point(u,f,h+front),point(u,f,h+front-th),point(u,v,h+back-th)]
                slab(b,path(a),path(e),c,l)
            m=3 if b.dist else (4 if small or b.code=='02' else 6)
            n=2 if b.dist else (4 if small and H>2.33 else 3 if small else 5)
            for i in range(m):
                a=i*2/m-1;e=(i+1)*2/m-1
                for j in range(n):
                    v=j/n;f=(j+1)/n
                    panel(a,e,v,f,-.139 if not b.dist else 0,thick-.139 if not b.dist else thick,slate if b.dist else '3e3333','slates' if b.dist else 'boards')
                if not b.dist:
                    beam(b,point(a,1,-thick+.11),point(e,1,-thick+.11),.195,.245,grain,.16,ends=False)
            if not b.dist:
                # four sloped collision slabs per pitch
                for j in range(3 if small else 4):
                    N=3 if small else 4
                    p=np.array(point(0,j/N));q=np.array(point(0,(j+1)/N))
                    with b.at((p+q)/2+[0,.1-thick*.38,0],(degrees(atan2(p[1]-q[1],q[2]-p[2])),0,0)):
                        col(b,(0,0,0),(2*W,thick+.14,np.linalg.norm(q-p)+.12))
                rows=max(3,round(hypot(H,D-shift)/(.804 if small or b.code=='02' else .61)))
                for j in range(rows):
                    v=j/rows;f=(j+1)/rows;lip=j==rows-1
                    pieces=round(2*W/(.49 if not small and b.code!='02' else .61)) if lip else m
                    for i in range(pieces):
                        a=2*i/pieces-1;e=2*(i+1)/pieces-1
                        mossy=(side<0 and i in [1,2] and j>=rows-3)
                        c=rng.choice(tile) if lip else tone(slate,rng.uniform(.89,1.23)) if not mossy else '55595a'
                        end=f+(.035+rng.uniform(-.018,.014) if lip else .008)
                        if lip and i==pieces-3 and side==1:end=f-.022
                        panel(a+.0006,e-.0006,v-.006,end,.01,.239 if lip else .226,c,front=.058+rng.uniform(-.014,.018))
                # Raised seam on the last two courses, clay half rounds at verge.
                for i in range(0,pieces+1,1 if not small else 2):
                    u=2*i/pieces-1
                    if abs(u)<.96:
                        with detail(b):
                            log(b,point(u,1-.95/rows,.041),point(u,1.039,.068),.071,cap,6,.088,'slates')
                for s in S:
                    for j in range(n):
                        beam(b,point(s,j/n,-thick*.49),point(s,(j+1)/n,-thick*.49),.22,thick*.91,wood,.18,ends=False)
                    for j in range(rows):
                        log(b,point(s,j/rows-.011,.074),point(s,(j+1)/rows+.013,.092),.126,rng.choice(tile),7,.155,'slates')
                for i in range(3 if small else 8):
                    u=rng.uniform(-.91,.91) if side<0 else rng.choice([-.68,.83])+rng.uniform(-.11,.11)
                    t=1-rng.randint(0,min(2,rows-1))/rows
                    b.rock(point(u,t-.02,.064),(.21+rng.random()*.31,.103,.23),'lightmoss',rng.choice(['777955',moss,'565c42']),1)
            if gable:
                for s in S:
                    u=s*gable/W
                    y0=y-.47
                    for j in range(n):
                        t1=j/n;t2=(j+1)/n
                        p=point(u,t1,-.14);q=point(u,t2,-.144)
                        def prof(x):return [(x,y0,p[2]),(x,p[1],p[2]),(x,q[1],q[2]),(x,y0,q[2])]
                        # normal of Y cross Z is X
                        slab(b,prof(u*W-.13),prof(u*W+.13),'87684e','boards')
                        if not b.dist:
                            beam(b,point(u+s*.039,t1,-.48),point(u+s*.039,t2,-.48),.24,.235,bark,.14,ends=False)
                    if not b.dist:
                        beam(b,(u*W,y0,shift),(u*W,y+H-.22,shift),.37,.41,grain)
                        if H>1.6:
                            beam(b,(u*W,y0+.14,shift+(D-shift)*.67),(u*W,y+.47*H,shift),.22,.23,wood)
                            for f in [.12,.22,.32]:
                                box(b,(u*W+s*.131,y+.337*H,shift+f*(D-shift)),(.09,H*(.74-f*1.69),.15),tar)
            shift=old
    if one:return
    def ridge(u,h=.18):return point(u,0,h)
    m=3 if b.dist else round(2*W/.62)
    for i in range(m):
        a=2*i/m-1;e=2*(i+1)/m-1
        beam(b,ridge(a-.002,.09),ridge(e+.002,.09),.51,.43,rng.choice(tile),.28,'slates',ends=i in [0,m-1])
        if not b.dist:log(b,ridge(a-.006,.334),ridge(e+.004,.334),.151,cap,6,.18,'slates')
    col(b,ridge(0,.197),(W*2,.45,.52))
    for s in S:
        p=ridge(s,.03)
        beam(b,p,(p[0]+s*.067,p[1]+.735,p[2]),.44,.39,slate,.23,'slates')
        if not b.dist:
            log(b,(p[0],p[1]+.54,p[2]),(p[0]+s*.19,p[1]+.54,p[2]),.196,iron,8,.159,'brushed')
            log(b,(p[0]+s*.18,p[1]+.54,p[2]),(p[0]+s*.21,p[1]+.54,p[2]),.092,bronze,8)
def corbel(b,x,y,reach):
    if b.dist:return
    with b.at((x,y,0)):
        beam(b,(0,-.94,0),(0,-.24,reach*.78),.19,.23,wood,0)
        box(b,(0,-.32,reach*.26),(.33,.21,reach*.69+.3),grain)
        box(b,(0,-.115,reach*.36),(.255,.235,reach+.36),wood)
        peg(b,0,-.113,reach*.86+.18,.065)

def level(b,w,d,y,top,openings,door=None,paint=lime,posts=3,over=.86):
    # Continuous inner core, thick segmented outer walls and deep jambs.
    h=top-y;cy=(top+y)/2
    col(b,(0,cy,0),(w+.16,h,d+.16))
    box(b,(0,cy,0),(w-.74,h,d-.74) if not b.dist else (w,h,d),paint if b.dist else bark,'plaster')
    for i,(span,dep) in enumerate([(w,d),(d,w)]*2):
        with b.at(r=(0,i*90,0)):
            with b.at((0,0,dep/2)):
                ops=[]
                if i==0 and door!=None:
                    ops.append((door,1.42,y,2.63));doorleaf(b,door)
                for j,x,a,*rest in openings:
                    if i!=j:continue
                    W,H,shut=(rest+[1.47,1.28,1][len(rest):])
                    ops.append((x,W,a-H/2,a+H/2))
                    window(b,x,a,W,H,shut)
                if not b.dist:
                    def panel(l,r,base,head):
                        if r-l<.001 or head-base<.001:return
                        box(b,((l+r)/2,(base+head)/2,-.214),(r-l,head-base,.429),paint,'plaster')
                    prev=-span/2
                    for a,m,base,head in sorted(ops):
                        panel(prev,a-m/2,y,top)
                        panel(a-m/2,a+m/2,y,base);panel(a-m/2,a+m/2,head,top)
                        prev=a+m/2
                    panel(prev,span/2,y,top)
                for yy in (y+.053,top-.21):
                    if b.dist and i and yy==y+.053:continue
                    if not i and yy<1.25 and door!=None:
                        for s in S:
                            beam(b,(door+s*.74,yy,0),(s*(span/2+.21),yy,0),.34,.24,wood)
                    else:box(b,(0,yy,.016),(span+.48,.28,.343),wood,bev=not i)
                bays=posts if not i%2 else max(2,round(span/2.64))
                us=[-span/2]+[span*(j/bays-.5) for j in range(1,bays) if all(abs(a-span*(j/bays-.5))>m/2+.29 for a,m,_,_ in ops)]
                for j,x in enumerate(us):
                    if b.dist and j and (i or b.code=='02'):continue
                    stake(b,x,0,y-.095,top+.066,.36 if not j else .242,bark if not j else wood)
                    if not b.dist:
                        box(b,(x,y+.28,0),(.42 if not j else .3,.177,.415),iron,'brushed')
                        if over and i in (over if isinstance(over,tuple) else (0,2)):corbel(b,x,top-.01,.93)
                if b.dist:continue
                # Unlit bays are braced, board the damp lower edge.
                for s in S:
                    if not any(abs(x-s*span/2)<1.28+m/2 for x,m,_,_ in ops):
                        beam(b,(s*span*.5,top-1.49,.022),(s*(span/2-1.28),top-.26,.022),.177,.202,grain)
                if (i or door==None) and h>2.19:
                    for j in range(2):
                        box(b,(0,y+.216+j*.159,.064),(span,.15,.085),b.rand.choice(timber))
                if not ops and span>3.25:
                    # closed shutters
                    with b.at((-1.08 if span>4.25 and bays%2==0 else 0,cy+.085,.061)):
                        box(b,(0,0,0),(1.52,1.36,.178),bark)
                        for k in range(6):
                            box(b,((k-2.5)*.24,0,.086),(.231,1.29,.09),b.rand.choice(timber))
                        for s in S:box(b,(0,s*.551,.142),(1.66,.135,.13),grain)
def shop(b):
    foundation(b,7.45,6.94,door=-.33)
    level(b,7.45,6.94,.84,3.59,[(0,-2.36,1.79,1.41),(0,1.98,1.79,2.05),(1,0,1.85)],-.33,paint='906c53',over=(0,))
    level(b,7.59,6.8,3.59,6.88,[(0,-1.86,5.13,1.83),(0,1.66,5.13,1.56,1.41,-1),(3,.21,5.16),(2,-1.6,5.12)])
    roof(b,4.78,4.59,7.11,2.91,3.79,-.39)
    chimney(b,-2.6,-1.89,8.43,2.17)
    with b.at((0,3.3,3.26)):roof(b,4.36,1.91,0,.72,small=True,one=True,sweep=.17)
    lamp(b,(.87,3.595,4.27))
    drying(b,2.971,2.984,4.592,.859)
    goods(b,2.24,.0,4.17,2.23)
    if not b.dist:pot(b,(-2.97,-.026,4.18),1.35,'644439',True)



def pot(b,p,k=1,c='934e32',lid=False):
    with b.at(p,k=k):
        if b.dist:
            log(b,(0,0,0),(0,.55,0),.26,c,5)
            return
        b.lathe([(.158,0),(.248,.12),(.263,.342),(.226,.41),(.136,.478),(.162,.535),(.129,.554),(.105,.477)],'marble',c,n=18,smooth=False)
        log(b,(0,.479,0),(0,.488,0),.112,tar)
        if lid:log(b,(0,.542,0),(0,.607,0),.171,honey,9,.136,'boards')
def table(b,x,y,z,w,h=.78,r=.71):
    with b.at((x,y,z)):
        col(b,(0,h/2,0),(w,h,r))
        box(b,(0,h-.087,0),(w,.18,r),grain,bev=True)
        for s in S:
            box(b,(s*(w*.5-.235),h*.4,0),(.178,h*.85,r*.81),wood,bev=True)
            if not b.dist:peg(b,s*(w*.5-.235),h*.7,r*.41)
        if not b.dist:box(b,(0,h*.32,0),(w-.16,.13,.22),bark)
def pile(b,p,width=1.96,n=4,angle=0):
    with b.at(p,(0,angle,0)):
        height=.306*n
        col(b,(0,height*.5,0),(width,height,1.03))
        box(b,(0,height*.48,0),(width-.08,height*.99,.79),grain if b.dist else bark,'bark')
        if b.dist:return
        for s in S:stake(b,s*(width*.5+.042),.015,-.27,height+.14,.155)
        for i in range(n):
            nlog=round(width/.35)
            for j in range(nlog):
                x=width*((j+.49)/nlog-.5)+.032*(-1)**i
                y=.149+.308*i;z=b.rand.uniform(.446,.574)
                r=width/nlog*.525
                log(b,(x,y,-.499),(x,y,z),r,b.rand.choice(timber),6)
                with detail(b):log(b,(x,y,z-.008),(x,y,z+.015),r*.79,b.rand.choice([grain,'b88353',honey]),6)
def rail(b,x,y,z,w,level=.88):
    box(b,(x,y+level,z),(w+.24,.132,.184),grain,bev=True)
    if not b.dist:box(b,(x,y+.214,z),(w+.07,.15,.125),wood)
    parts=2 if b.dist else round(w/1.58)
    for i in range(1+parts):
        stake(b,x+w*(i/parts-.5),z,y-.21,y+level+.12,.19,bark)
    if b.dist:return
    n=round(w/.333)
    for i in range(n):
        box(b,(x+w*((i+.5)/n-.5),y+level*.58,z),(.08,level-.23,.091),wood)
def deck(b,p,w,d,rails=True):
    with b.at(p):
        box(b,(0,-.146,0),(w,.286,d),wood,bev=True)
        col(b,(0,-.146,0),(w,.286,d))
        if not b.dist:
            for i in range(4):
                box(b,(0,.012,d*((i+.5)/4-.5)),(w-.063,.065,d/4-.014),b.rand.choice([grain,'906344','895a43']))
        if rails:
            rail(b,0,0,d/2-.095,w-.22)
            for s in S:
                beam(b,(s*w*.39,-1.22,-d/2),(s*w*.39,-.205,d*.39),.213,.245,grain)
                box(b,(s*(w/2-.11),.88,0),(.152,.134,d),wood)
def goods(b,x,y,z,w):
    table(b,x,y,z,w,.958)
    if b.dist:return
    for i in range(4):pot(b,(x+(i-1.5)*.233*w,y+.956,z),[.72,1.04,.78,.57][i],[ash,'875438','9e6844','59504b'][i],i!=1)
def highhouse(b):
    foundation(b,5.16,5.04,.91,.21)
    level(b,5.16,5.04,.9,3.52,[(1,-.42,1.93),(0,-1.56,1.86,1.13,1.22,-1)],.21,'84614b',2,(0,))
    level(b,5.52,5.14,3.52,6.57,[(0,.53,4.97,1.87),(3,.85,4.89)],paint='b5926f',posts=2,over=0)
    level(b,4.72,4.65,6.57,9.57,[(0,0,8.08,2.19,1.54),(1,-.51,8.07),(2,.12,7.96)],paint=chalk,posts=2,over=(1,3))
    deck(b,(0,6.64,2.897),6.35,1.38)
    with b.at(r=(0,-90,0)):roof(b,3.68,3.59,9.77,3.61,2.33,.32,.65)
    with b.at((0,3.19,2.42)):roof(b,3.29,1.26,0,.69,small=True,one=True,sweep=.19)
    lamp(b,(-.904,3.29,3.17))
    drying(b,1.935,2.841,3.122,.986)
    table(b,1.91,.0,2.97,1.42,.53)
    if not b.dist:pot(b,(2.22,.53,2.93),.92,'635955',True)
def twins(b):
    # A shared party wall, offset doors, two gables with different pitches.
    for side in S:
        high=side>0;z=.26*side;top=6.45 if high else 4.22
        with b.at((2.32*side,0,z)):
            foundation(b,4.59,4.27,.73,-side*.79,n=2)
            level(b,4.59,4.27,.72,3.38 if high else top,
                [(0,side*1.119,1.82,1.19,1.37,side),(1 if high else 3,0,1.88)],-side*.79,'a68360' if high else lime,2,(0,))
            if high:level(b,4.62,4.33,3.38,top,[(0,-.235,4.98,1.92),(2,.36,4.9)],paint=chalk,posts=2,over=0)
            with b.at((side*.411,0,0),(0,-90,0)):
                roof(b,3.09,2.643,top+.24,2.77 if high else 2.174,2.14,-.38*side,.364,True)
            if high:
                deck(b,(0,3.54,2.62),4.37,1.12)
                lamp(b,(-1.87,3.276,2.84))
            else:
                table(b,-1.147,0,2.67,1.67,.5)
                if not b.dist:pot(b,(-1.5,.5,2.66),.86)


def pedestal(b,x,z,h=1.83,k=1,light=True):
    # Hollow stone lantern, split cap and a pierced throat
    with b.at((x,0,z),k=k):
        col(b,(0,(h-1.5/k)/2,0),(.739,h+1.5/k,.739))
        a=h-.84
        if b.dist:
            box(b,(0,(a-1.5/k)/2,0),(.44,a+1.5/k,.44),ash,'crag')
            b.box((0,a+.29,0),(.44,.51,.44),'paint','ed9843',emit=.51 if light else 0)
            box(b,(0,h-.21,0),(.87,.33,.87),ash)
            return
        rock(b,(0,-.75/k,0),(.713,1.65/k,.71))
        b.lathe([(.515,-.06),(.462,.21),(.294,.289),(.203,.372),(.192,a-.19),(.337,a-.13),(.481,a-.057),(.436,a+.05)],'crag',ash,8,smooth=False,phase=pi/8)
        b.box((0,a+.264,0),(.453,.466,.453),'paint','ffad58' if light else tar,emit=.54 if light else 0)
        for s in S:
            for t in S:box(b,(s*.23,a+.286,t*.23),(.107,.52,.108),'605953','crag')
        b.lathe([(.415,a+.48),(.576,a+.543),(.531,a+.602),(.199,a+.743),(.138,a+.844),(.063,a+.91)],'crag','686767',8,smooth=False,phase=pi/8)
        b.rock((-.213,h-.164,.17),(.28,.104,.25),'lightmoss',moss,1)

def tools(b,p,left=False):
    if b.dist:return
    with b.at(p,(0,0,-9 if left else 9)):
        log(b,(0,-.047,0),(0,1.8,-.447),.049,honey,7,.038,'boards')
        box(b,(0,1.646,-.404),(.615,.152,.129),iron,'brushed',True)
        for j in range(5):box(b,((j-2)*.116,1.78,-.442),(.04,.31,.064),iron,'brushed')
def eaveposts(b,x,z,top,y=0,w=.306):
    with b.at((x,0,z)):
        stake(b,0,0,y,top,w)
        col(b,(0,(top+y)/2,0),(w,top-y,w))
        if not b.dist:
            if not y:rock(b,(0,-.62,0),(.51,1.84,.54))
            for a in (y+.32,top-.318):box(b,(0,a,0),(w+.07,.147,w+.08),iron,'brushed')
            peg(b,0,top-.272,w*.5+.03)
            box(b,(0,top-.18,0),(w+.28,.21,w+.18),grain,bev=True)

def cottage(b):
    with b.at((-.435,0,.086)):
        foundation(b,6.604,6.56,.91,.43)
        level(b,6.604,6.56,.89,3.91,[(0,-1.57,1.97,1.819),(0,2.258,1.99,1.195),(1,.41,2.03),(2,-1.57,1.91),(3,-1.03,2.01)],.43,paint='ab8867')
        roof(b,4.15,4.23,4.028,2.94,3.29,-.87,.54)
        chimney(b,-2.24,-1.93,5.37,1.851,1.116)
        with b.at((0,3.07,3.26)):
            roof(b,3.524,1.85,0,.9,sweep=.24,small=True,one=True)
        for s in S:eaveposts(b,s*3.1,4.796,3.12)
        lamp(b,(-.878,3.18,4.62))
        deck(b,(-1.92,.21,4.012),2.36,1.416,False)
        table(b,-2.13,.236,3.954,1.68,.52)
        tools(b,(-1.063,.22,3.88))
        pile(b,(3.994,0,.72),2.52,4,90)
        if not b.dist:pot(b,(2.32,0,4.01),1.24,'755441',True)
    # stepped tool shed on the uphill wall
    with b.at((2.718,2.466,-1.479),(0,90,0)):
        roof(b,1.96,1.808,0,.694,sweep=.184,small=True,one=True)
        for s in S:eaveposts(b,s*1.6,1.386,.02,-2.466)
        if not b.dist:tools(b,(.3,-2.456,.59))

def yardhouse(b):
    with b.at((-1.748,0,-.151)):
        foundation(b,5.91,5.15,.863,1.305)
        level(b,5.91,5.15,.85,3.577,[(0,-.958,1.896,1.86),(1,-.61,1.961),(2,0,1.91),(3,.46,1.763)],1.305,'b59775',2,(1,3))
        with b.at(r=(0,-90,0)):
            roof(b,3.517,3.797,3.85,2.371,2.569,-.578,.39)
        chimney(b,-1.785,-1.31,4.418,1.61,.862)
        beam(b,(.134,2.882,2.448),(.134,2.882,3.594),.164,.158,grain)
        lamp(b,(.134,2.914,3.472))
        tools(b,(-2.14,.01,3.07),True)
        table(b,-1.093,0,3.084,1.61,.47)
    with b.at((2.918,1.767,-3.104)):
        roof(b,2.245,1.581,0,.627,small=True,one=True,sweep=.168)
    for x in (1.501,4.818):
        eaveposts(b,x,-1.721,1.784)
    pile(b,(3.72,0,-2.29),2.41,4)
    pedestal(b,4.421,1.925,1.68)
    with b.at((5.12,0,-.17),(0,90,0)):
        for x in (-2.914,0,2.914):eaveposts(b,x,0,1.622)
        rail(b,0,.007,0,5.82,1.294)
        col(b,(0,.643,0),(5.824,1.33,.218))
    with b.at((3.16,0,-3.082)):
        rail(b,0,0,0,3.955,1.241)
        col(b,(0,.616,0),(3.976,1.246,.229))
    if not b.dist:
        for i in range(5):
            rock(b,(2.604+.297*sin(i*1.6),-.094,2.84-i*.99),(1.172,.291,.894))
        for x,z in [(4.564,-.436),(3.989,.05),(3.871,-.543),(1.876,1.471)]:
            b.rock((x,0,z),(.575,.63,.512),'crag',ash,1)
            for j in range(3):
                b.rock((x+b.rand.uniform(-.38,.38),.111,z+.266),(.399,.282,.21),'lightmoss',moss,1)
        for i in range(3):pot(b,(.962+i*.636,-.021,2.99-i*.14),1.23-i*.17,['7a503c',ash,'655648'][i],i==1)
def smith(b):
    # Common ridge carried out over an open bay for the whetstone.
    with b.at((-1.857,0,-.213)):
        foundation(b,4.94,5.896,.924,1.04)
        level(b,4.94,5.896,.882,4.191,[(0,-1.157,1.972,1.55),(1,-.98,2.29),(2,.564,2.039),(3,.6,2.346)],1.04,'89694f',2,(0,2))
        chimney(b,-1.136,-.541,6.278,2.048,1.13)
    roof(b,5.11,4.036,4.394,2.465,4.31,.16,.481)
    for z in [-3.144,-.21,2.741]:
        eaveposts(b,4.289,z,4.316,w=.41)
        beam(b,(4.289,3.021,z),(3.213,4.02,z),.238,.243,grain)
        box(b,(2.438,4.056,z),(4.364,.36,.338),wood,bev=True)
    box(b,(4.309,4.03,-.206),(.402,.384,6.504),bark,bev=True)
    with b.at((.78,0,-1.005),(0,90,0)):
        table(b,0,0,.56,3.687,.948,.982)
        if not b.dist:
            for i in range(4):
                box(b,(.97-i*.1,.997+i*.108,.49),(.929,.11,.28),iron,'brushed',True)
            tools(b,(-1.9,.012,.394))
            pot(b,(-.995,.95,.58),.96,'705045')
    pile(b,(2.897,0,-2.935),2.107,3)
    with b.at((2.431,0,1.703),(0,59,0)):
        table(b,0,0,0,1.66,.438,.94)
        log(b,(0,1.016,-.21),(0,1.016,.21),.716,ash,16,None,'crag')
        log(b,(0,1.016,-.614),(0,1.016,.661),.143,bark)
        for s in S:
            stake(b,0,s*.357,.368,1.149,.225)
        col(b,(0,1.048,0),(1.271,1.36,.553))
        if not b.dist:
            box(b,(0,1.206,.634),(.129,.592,.113),iron,'brushed')
            log(b,(0,1.48,.592),(0,1.48,.906),.068,grain)
    beam(b,(.296,2.926,2.619),(.296,2.973,3.826),.19,.17)
    lamp(b,(.296,2.973,3.59))
    drying(b,3.066,3.549,2.697)
    if not b.dist:tools(b,(-3.773,.012,3.273))


def crest(b,x,y,z,r=1):
    # The local shutter maker's mark: inset diamond, forked ends
    with b.at((x,y,z),k=r):
        with b.at(r=(0,0,45)):
            box(b,(0,0,0),(.91,.91,.19),bark,bev=True)
            box(b,(0,0,.085),(.72,.72,.1),bronze,'brushed')
            box(b,(0,0,.137),(.577,.577,.081),tar)
        if b.dist:return
        for i in S:
            beam(b,(0,-.19,.202),(i*.245,.05,.202),.061,.062,honey,0)
        box(b,(0,.111,.205),(.079,.429,.075),bronze,'brushed')
def crown(b,w,d,y,h,finial=1):
    # Four pitches converge at one short bronze lightning rod.
    for j in range(4):
        W,D=(w,d) if j%2==0 else (d,w)
        with b.at(r=(0,90*j,0)):
            def p(u,t,dh=0):
                return (W*u*t,y+h*max(0,1-t)**1.77+abs(u)**3*t**3*.334+dh,D*t)
            n=1 if b.dist else 6;m=2 if b.dist else 4
            for i in range(n):
                a=i*1./n+.018;z=(i+1)/n+.019
                for k in range(m):
                    def prof(u):
                        return [p(u,a),p(u,z,.068),p(u,z,-.32),p(u,a,-.303)]
                    slab(b,prof(2*k/m-1),prof(2*(k+1)/m-1),slate if b.dist else b.rand.choice(tile))
                if not b.dist:log(b,p(1,a-.018,.118),p(1,z,.118),.152,cap,5,.175,'slates')
            if not b.dist:
                for i in range(-5,6):
                    log(b,p(i/6,.853,.034),p(i/6,1.04,.084),.087,cap,6,.103,'slates')
            for i in range(2):
                q=np.array(p(0,i*.5));v=np.array(p(0,(i+1)*.5))
                with b.at((v+q)/2,(degrees(atan2(q[1]-v[1],v[2]-q[2])),0,0)):
                    col(b,(0,0,0),(W*(1+i),.51,np.linalg.norm(v-q)))
    b.lathe([(.421,-.386),(.359,.03),(.228,.116),(.37,.296),(.322,.496),(.126,.573),(.059,finial)],'brushed','665042',n=6 if b.dist else 10,c=(0,y+h,0),smooth=False)
def garden(b):
    # A narrow enclosed stair is the only earthbound part of the dwelling.
    with b.at((0,0,1.069)):
        foundation(b,2.745,2.544,.763,0,n=2)
        level(b,2.745,2.544,.753,3.73,[],0,'785440',posts=1,over=0)
    for s in S:
        for z in (-2.581,.061,2.619):
            x=s*3.431
            eaveposts(b,x,z,3.897,w=.444)
            beam(b,(x,2.06,z),(s*2.252,3.688,z),.274,.283,grain)
            if z:beam(b,(x,1.914,z),(x,3.601,z*.39),.28,.23,wood)
        box(b,(0,3.711,s*2.604),(8.673,.396,.406),wood,bev=True)
        for i,z in enumerate([2.54,.354,-1.83]):
            if b.dist and i>0:continue
            pedestal(b,s*[2.203,2.46,1.541][i],z,[2.07,1.58,1.892][i],1 if s<0 else .869,i!=1)
        if not b.dist:
            for i in range(10):
                b.rock((s*b.rand.uniform(1.631,3.537),.024,b.rand.uniform(-2.594,2.727)),(.493,.33,.388),'lightmoss',b.rand.choice([moss,ash,'514f4c']),1)
    deck(b,(0,4.023,0),8.253,6.947,False)
    rail(b,0,4.06,3.282,7.92)
    level(b,7.439,5.078,4.017,7.696,[(0,-1.709,5.766),(0,1.669,5.766),(1,0,5.849),(3,.23,5.72),(2,-.58,5.66)],paint='c8ae89')
    roof(b,4.78,3.697,7.846,2.522,3.716,.41,.612)
    with b.at((-.846,0,.08)):
        box(b,(0,10.883,0),(3.19,4.286,2.91),'73523d')
        col(b,(0,10.883,0),(3.19,4.286,2.91))
        for j in range(4):
            with b.at(r=(0,90*j,0)):
                z=1.46 if not j%2 else 1.599
                box(b,(0,11.473,z),(2.368,1.338,.12),tar)
                if not b.dist:
                    for i in range(6):box(b,(0,10.936+.207*i,z+.084),(2.398,.094,.182),grain)
                stake(b,-(3.057-z),z,9.594,12.653,.283,bark)
                box(b,(0,12.479,z),(3.735,.293,.4),wood)
        crown(b,2.626,2.375,12.723,2.207,1.167)
    lamp(b,(-.976,3.793,3.054),1.03)
    if not b.dist:
        pot(b,(1.157,-.007,3.012),1.167,'755242')
        tools(b,(-1.242,.01,2.78))

def hall(b):
    foundation(b,12.071,9.476,1.016,0,2)
    level(b,12.071,9.476,1.013,4.517,[(0,-3.439,2.31,2.187,1.66),(0,3.539,2.31,2.192,1.66,-1),(1,-1.636,2.271),(3,.173,2.301)],0,'926e52',4,(0,))
    level(b,12.29,9.657,4.517,8.551,[(0,0,6.366,2.683,1.75),(0,4.132,6.442,1.728,1.738),(2,-2.32,6.48,1.941,1.66)],paint='bea27f',posts=5)
    roof(b,7.442,6.313,8.819,5.52,6.137,-.28,.861)
    chimney(b,4.162,-2.184,11.406,3.857,1.387)
    deck(b,(0,4.59,5.719),13.636,2.121)
    for x in [-5.949,-2.492,2.492,5.949]:
        eaveposts(b,x,6.151,4.458,w=.474)
        beam(b,(x,3.126,6.151),(x+(.986 if x<0 else -.986),4.171,6.151),.244,.25,grain)
    # Steep cross gable on the porch, backed into the great hall
    with b.at((0,0,5.184),(0,-90,0)):
        roof(b,2.861,3.452,8.514,3.416,2.216,0,.514,True)
    for s in S:
        eaveposts(b,2.458*s,6.389,8.476,4.53,.391)
        lamp(b,(s*2.553,4.339,6.686),1.176,1.285)
    box(b,(0,8.247,6.743),(6.762,.432,1.453),wood,bev=True)
    crest(b,0,9.303,7.652,1.574)
    for s in S:
        table(b,s*4.058,.019,5.473,2.452,.534)
        if not b.dist:pot(b,(s*5.562,0,5.623),1.736,'82583c',True)


def bucket(b,p):
    with b.at(p):
        log(b,(0,.024,0),(0,.45,0),.221,bark,10,.268,'boards')
        if b.dist:return
        log(b,(0,.45,0),(0,.46,0),.242,tar,12,.235)
        for i in range(12):
            with b.at(r=(0,i*30,0)):
                beam(b,(0,0,.22),(0,.49,.265),.052,.115,b.rand.choice(timber),0)
        for y in (.104,.405):
            r=.259+.095*y
            log(b,(0,y-.028,0),(0,y+.028,0),r,iron,12,r,'brushed')
        for s in S:log(b,(s*.279,.397,0),(0,.77,0),.024,iron,6)


def springtrim(b):
    for s in S:
        with b.at((s*1.974,0,0)):
            box(b,(0,2.685,-.71),(.363,.396,.411),bark,bev=True)
            box(b,(0,2.443,.703),(.437,.221,.543),grain,bev=True)
        # Sitting stones either side of the spring, on the third step.
        with b.at((s*1.37,0,-2.193),(0,-s*36,0)):
            for t in S:
                rock(b,(t*.576,.248,0),(.381,.485,.548))
            rock(b,(0,.571,0),(1.816,.241,.643),'978979')
            col(b,(0,.298,0),(1.83,.649,.62))
    if b.dist:return
    # Four pegs and the frayed cord that binds the ends of the lintel.
    for s in S:
        for i in range(4):
            log(b,(s*1.992,.983+i*.08,0),(s*1.992,1.036+i*.08,0),.278,'94744c',9)
    for t in [-1,1]:
        def line(i):return (i*.48,2.402+.021*i*i,.81*t)
        for i in range(-4,4):
            log(b,line(i),line(i+1),.028,'ac8958',6)
        for i in [-3,-2,2,3]:
            with b.at(line(i),r=(0,12*i,8*i)):
                log(b,(0,.031,0),(0,-.148,0),.023,bark,5)
                box(b,(0,-.217,0),(.119,.226,.077),grain,bev=True)
                peg(b,0,-.213,.044,.035)
    for i in range(12):
        with b.at(r=(0,30*i,0)):
            rock(b,(.028,.282,1.573),(.511,.209,.242),'6a655c')
            if i in [1,2,4,5,10]:
                for j in range(3):
                    b.rock((b.rand.uniform(-.23,.246),.386,1.631),(.213,.104,.207),'lightmoss',moss,1)

def well(b):
    # Cold spring. Lip, basin and access steps are concentric but staggered.
    log(b,(0,-1.55,0),(0,.048,0),2.73,'655e54',12,2.56,'ashlar')
    col(b,(0,-.72,0),(3.98,1.56,3.98))
    log(b,(0,.01,0),(0,.271,0),2.196,'585350',12,2.19,'ashlar')
    log(b,(0,.25,0),(0,.544,0),1.414,'36383b',16,1.41,'crag')
    log(b,(0,.55,0),(0,.58,0),1.113,'384349',16,1.1,'brushed')
    if not b.dist:
        for i in range(16):
            with b.at(r=(0,i*22.5,0)):
                rock(b,(0,.027,2.457),(.942,.214,.724))
                rock(b,(.024,.151,1.912),(.744,.281,.663),'8a8071')
                if i%4==1:
                    for j in range(5):
                        b.rock((b.rand.uniform(-.48,.42),.15,2.248+b.rand.random()*.518),(.226,.128,.188),'lightmoss',moss,1)
    for i in range(12):
        with b.at(r=(0,i*30,0)):
            if not b.dist:
                rock(b,(0,.431,1.327),(.71,.356,.566))
                rock(b,(0,.939,1.349),(.705,.243,.692),'988976')
                with b.at(r=(0,15,0)):rock(b,(0,.703,1.315),(.701,.261,.569))
            else:box(b,(0,.635,1.321),(.74,.83,.565),ash,'crag')
            col(b,(0,.634,1.357),(.729,.829,.586))
    for s in S:
        x=s*1.968
        eaveposts(b,x,0,2.746,w=.343)
        if not b.dist:
            for j in range(2):rock(b,(x,.477+.371*j,0),(.71-j*.109,.377,.786))
            for j in S:beam(b,(x,1.75,0),(x,2.431,j*.769),.173,.192,grain)
            beam(b,(x,1.83,0),(x-s*.664,2.58,0),.194,.175,grain)
            box(b,(x,2.641,0),(.257,.246,2.235),wood,bev=True)
            for j in range(4):box(b,(x,1.17+.076*j,0),(.391,.061,.391),bronze,'leather')
    log(b,(-2.475,2.079,0),(2.511,2.079,0),.136,grain,10)
    log(b,(-.566,2.079,0),(.566,2.079,0),.247,'896743',12)
    if not b.dist:
        for i in range(15):
            x=-.489+.07*i
            log(b,(x,2.079,0),(x+.06,2.079,0),.258,b.rand.choice([honey,'976e48']),10)
        for s in S:log(b,(s*.553,2.079,0),(s*.687,2.079,0),.313,bark,10)
        log(b,(0,.51,.21),(0,2.18,.21),.03,honey)
        box(b,(2.438,1.751,0),(.163,.916,.193),iron,'brushed',True)
        log(b,(2.392,1.384,0),(2.82,1.384,0),.082,grain)
        col(b,(0,2.078,0),(4.776,.39,.374))
    # One shallow spanning canopy, the ends finish in little bronze hooks.
    with b.at((0,2.491,-.924)):
        roof(b,2.693,2.015,0,.633,0,0,.179,True,True)
    box(b,(0,2.641,-.762),(5.104,.26,.312),wood,bev=True)
    for s in S:
        pedestal(b,s*3.018,-.431,1.74,.826)
        if not b.dist:
            for i in range(5):
                b.rock((s*(2.582+b.rand.random()*.731),0,-.518+b.rand.uniform(-.43,.47)),(.275,.239,.369),'lightmoss',b.rand.choice([moss,ash]),1)
    springtrim(b)
    bucket(b,(-.869,1.036,1.125))
    bucket(b,(1.443,.25,-1.209))
    lamp(b,(-1.959,2.591,.814),.638,.884)
def gate(b):
    for s in S:
        x=s*4.622
        box(b,(x,.35,0),(2.049,3.79,3.297),'6f6960','ashlar')
        col(b,(x,.39,0),(2.341,3.88,3.661))
        if not b.dist:
            for i in range(5):
                span=2.498-.05*i
                for t in S:
                    if i%2:rock(b,(x,.097+.478*i,t*.901),(span,.528,1.856))
                    else:
                        for a in S:rock(b,(x+a*span*.241,.097+.478*i,t*.901),(span*.524,.511,1.851))
            rock(b,(x,2.414,0),(2.56,.367,3.91),'887867')
        if b.dist:box(b,(x,2.302,0),(2.57,.426,3.89),ash,'crag')
        for t in S:
            z=t*1.145
            stake(b,x,z,2.249,8.256,.73,red if s<0 else wood)
            col(b,(x,5.264,z),(.761,5.937,.788))
            for y in [2.779,5.764,7.784]:
                box(b,(x,y,z),(.831,.31,.854),iron,'brushed',True)
            beam(b,(x,4.412,z),(s*2.4,6.145,z),.393,.398,grain)
            beam(b,(x,6.271,z),(s*5.913,8.027,z),.339,.329,wood)
            if not b.dist:
                for y in [3.218,5.392]:
                    peg(b,x,y,z+t*.373,.123)
        box(b,(x,6.212,0),(.756,.43,4.126),grain,bev=True)
        box(b,(x,7.714,0),(.55,.421,4.353),wood,bev=True)
        lamp(b,(x,6.108,1.933),1.349,1.34)
    for s in S:
        box(b,(0,6.183,s*1.147),(11.865,.599,.528),wood,bev=True)
        box(b,(0,7.949,s*1.226),(12.219,.443,.57),grain,bev=True)
        crest(b,0,7.046,s*1.554,1.937) if s>0 else None
    col(b,(0,7.048,0),(11.64,2.264,2.791))
    box(b,(0,7,0),(9.574,1.527,2.122),bark)
    if not b.dist:
        for i in range(-9,10):box(b,(i*.449,7.031,0),(.179,1.486,2.349),wood)
        for s in S:
            with b.at(r=(0,0 if s>0 else 180,0)):
                for x in [-4.617,4.617]:corbel(b,x,8.323,2.286)
    ties(b)
    roof(b,6.739,2.329,8.499,3.484,4.669,0,.78,True)
def stall(b):
    for s in S:
        for z in [-.948,1.21]:
            eaveposts(b,s*2.3,z,2.712,w=.231)
        box(b,(s*2.292,2.672,.12),(.262,.22,2.698),wood,bev=True)
        beam(b,(s*2.3,1.965,1.19),(s*1.724,2.61,1.19),.177,.172,grain)
        box(b,(s*2.276,.716,.143),(.193,.962,2.221),wood)
        col(b,(s*2.275,.597,.133),(.223,1.236,2.281))
    box(b,(0,2.619,1.216),(5.051,.22,.238),wood,bev=True)
    with b.at((0,2.691,-1.172)):roof(b,2.96,2.828,0,.824,0,0,.321,True,True)
    table(b,0,0,.934,4.603,1.01,.884)
    box(b,(0,.393,1.243),(4.259,.799,.163),bark)
    if not b.dist:
        for i in range(-9,10):
            box(b,(i*.219,.422,1.337),(.209,.794,.103),b.rand.choice(timber))
        for s in S:box(b,(0,.454+s*.276,1.406),(4.452,.142,.15),grain,bev=True)
        for i in range(3):pot(b,(-1.825+i*.444,1.01,.907),[.714,1.033,.766][i],['99613e','90633e',ash][i],True)
        for j in range(2):
            x=.108+1.268*j
            box(b,(x,1.074,.949),(1.191,.14,.821),bark)
            for s in S:
                box(b,(x+s*.554,1.211,.956),(.114,.271,.859),grain)
                box(b,(x,1.199,.954+s*.38),(1.102,.218,.077),honey)
            for i in range(13):
                b.rock((x+(i%4-1.5)*.236,1.252+b.rand.random()*.123,.69+(i//4)*.166),(.169,.16,.153),'paint',b.rand.choice(['93603b','b76f33'] if j else ['a59b60','868251']),1)
    frames(b)
    if b.dist:
        for x in (.108,1.376):
            box(b,(x,1.153,.939),(1.18,.286,.79),grain)
            for j in range(3):
                log(b,(x-.365+j*.347,1.23,.922),(x-.365+j*.347,1.489,.922),.223,'ac7244' if x>1 else '959052',6,.143)
        for i in range(3):pot(b,(-1.825+i*.444,1.01,.907),.812,'976446')
        for z in [-.946,1.211]:
            for s in S:box(b,(s*2.299,2.533,z),(.417,.222,.427),grain)
        for s in S:beam(b,(s*2.331,1.683,-.942),(s*2.331,2.547,.038),.154,.146,wood)
    crest(b,-.857,.451,1.531,.658)
    lamp(b,(1.815,2.694,1.388),.639,.825)
    if not b.dist:b.mark('stall',(0,2.4,1.7))


def drying(b,x,y,z,k=1):
    if b.dist:return
    with b.at((x,y,z),k=k):
        beam(b,(-.707,0,0),(.707,0,0),.079,.079,grain,0)
        for s in S:log(b,(s*.589,0,0),(s*.589,.428,0),.026,bark,5)
        for i in range(5):
            with b.at(((i-2)*.262,0,0),r=(0,i*42,-6+i*3),k=.88+.108*cos(i*8)):
                for j in range(4):
                    a=j*pi*.5
                    log(b,(0,-.076,0),(.082*cos(a),-.53,.082*sin(a)),.027,['7f6a3d','9c7842','73663f','745434'][j],5,.086,'needles')
                log(b,(0,.029,0),(0,-.181,0),.051,honey,6,.056,'leather')
def frames(b):
    # Side racks of the trader. A clear aisle behind the counter.
    for s in S:
        box(b,(s*2.284,1.139,.089),(.481,.154,2.35),grain,bev=True)
        col(b,(s*2.284,1.139,.089),(.481,.154,2.35))
        for j in range(3):
            at=(s*2.257,1.208,-.526+j*.564)
            pot(b,at,.859+.1*j,[ash,'7f4d36','845a44'][j],j==0)
        if b.dist:continue
        for j in range(6):
            box(b,(s*2.393,.654,-.613+j*.312),(.088,1.015,.295),b.rand.choice(timber))
        for z in (-.942,1.227):
            box(b,(s*2.294,2.66,z),(.463,.213,.416),grain,bev=True)
            box(b,(s*2.294,2.417,z),(.317,.199,.316),iron,'brushed')
        beam(b,(s*2.331,1.683,-.942),(s*2.331,2.547,.038),.154,.146,wood)
    drying(b,-1.204,2.293,1.112,.936)
    box(b,(0,2.758,-.928),(5.39,.299,.307),bark,bev=True)
    if not b.dist:
        for i in range(-3,4):
            beam(b,(i*.834,3.109,-1.133),(i*.834,2.381,1.658),.149,.16,wood)
def ties(b):
    for s in S:
        for t in S:
            x=s*4.622;z=t*1.148
            col(b,(x,2.363,z), (2.482,.423,1.589))
            with b.at((x,0,z),r=(0,0 if t>0 else 180,0)):
                for y in [3.073,5.027]:
                    box(b,(0,y,0),(.768,.127,.771),bark)
                    if not b.dist:
                        box(b,(0,y,.363),(.283,.248,.093),iron,'brushed',True)
                        peg(b,0,y,.429,.061)
                beam(b,(0,5.439,0),(0,6.164,.809),.241,.247,grain)
        box(b,(s*4.622,4.006,0),(.457,.355,3.824),wood,bev=True)
        col(b,(s*4.622,4.006,0),(.457,.355,3.824))
        beam(b,(s*4.622,2.717,-1.121),(s*4.622,4.056,1.081),.279,.281,grain)
    if not b.dist:
        with b.at((0,7.046,-1.554),(0,180,0)):crest(b,0,0,0,1.622)
def patina(b):
    # Split repair on sun-exposed cedar. Sloped end on the scarf hides
    # the joint under the top rail.
    if b.dist or b.code in ['02','03','gate','04']:return
    for s in S:
        with b.at((s*.819,0,.217)):
            for j in range(2 if s<0 else 1):
                a=.28+b.rand.random()*.299
                x=b.rand.uniform(-.095,.094)
                beam(b,(x,a,0),(x+.013,a+.292+.274*b.rand.random(),0),.022,.033,'684536',0)
            if s>0:
                box(b,(0,1.841,.009),(.184,.55,.046),grain,bev=True)
                for y in (1.647,2.024):peg(b,0,y,.041,.031)

def name_of(code):
    return 'tk_gate_lamp' if code=='gate' else ('hm_lamp_' if code.isdigit() else 'hs_lamp_')+code


def weather(b):
    # Damp at the base, cold blue in rain-dark grain, smoked plaster under
    # eaves. Values are in linear space. Keep the shader's lamp codes intact.
    from kit import L
    grain_ids={L[n] for n in ('planks','bark','boards')}
    rock_ids={L[n] for n in ('crag','ashlar')}
    for group in (b.k,b.detv,b.farv):
        for d in group.get('s',[]):
            layer=int(d['u2'][0,0,0])
            if d['u2'][0,0,1]>0:continue
            x,y,z=np.moveaxis(d['p'],-1,0)
            c=d['c'][...,:3]
            wet=np.clip(1-y,0,1)
            noise=np.sin(5*x+3*z+2*y)+.5*np.cos(2*x+7*z-3*y)
            if layer in grain_ids:
                c*=[.743,.845,.86]
                t=.95+.095*noise-.293*wet
                if np.ptp(y)>.96:t*=.71+.35*((y-y.min())/np.ptp(y))
            elif layer in rock_ids:
                c*=[.892,.938,.972]
                t=.961+.126*noise-.35*wet
                c[...,0]*=1-.22*wet
            elif layer==L['plaster']:
                c*=[.705,.834,.902]
                t=.933+.098*noise-.24*wet-.31*(y>y.mean())
            elif layer==L['slates']:
                c*=[.81,.896,.945];t=.95+.099*noise
                c[...,2]*=1-.208*np.clip(-z*.29,0,1)
            else:continue
            c*=t[...,None]

def audit(b):
    """Look for islands above ground, including separate small fittings."""
    from mathutils.bvhtree import BVHTree
    parts=[d['p'].reshape(-1,3) for k in (b.k,b.detv) for d in k['s']]
    lo=np.array([p.min(0) for p in parts]);hi=np.array([p.max(0) for p in parts])
    forest=[BVHTree.FromPolygons(p.tolist(),np.arange(len(p)).reshape(-1,3).tolist(),all_triangles=True,epsilon=.0015) for p in parts]
    todo=set(np.where(lo[:,1]>.003)[0])
    reached=list(set(range(len(parts)))-todo)
    while reached:
        i=reached.pop()
        for j in np.where(((hi>=lo[i]-.003)&(lo<=hi[i]+.003)).all(1))[0]:
            if j in todo and forest[i].overlap(forest[j]):
                todo.remove(j);reached.append(j)
    while todo:
        group=[todo.pop()]
        for i in group:
            for j in list(todo):
                if forest[i].overlap(forest[j]):group.append(j);todo.remove(j)
        v=np.vstack([parts[i] for i in group])
        print('check',len(group),np.round((v.min(0)+v.max(0))/2,3),np.round(np.ptp(v,axis=0),3))

def out(b,name):
    weather(b)
    print(name, count(b.k)+count(b.detv),count(b.farv),len(b.col),b.anchor,flush=True)
    if 'audit' in args:audit(b);return
    b.even();b.save(name,0 if 'draft' in args else 1.73,14)
    near=count(b.k)+count(b.detv)
    limit=9000 if b.code in ('gate','04') else 24000 if b.code in ('02','03') else 20000
    assert near<=limit and 700<=count(b.farv)<=1500,(name,near,count(b.farv))
    if b.code not in ('04','03','gate'):
        assert 14000<=near and 20<=len(b.col)<=60
    print('checked',name,near,count(b.farv),len(b.col),flush=True)

def build(code,fn):
    b=B(147);b.code=code;b.compact=code in ['02','d','gate','04']
    for b.dist in [False,True]:
        b.rand=random.Random(714+ord(code[-1]))
        with b.far() if b.dist else nullcontext():fn(b)
    out(b,name_of(code))

def pictures(keys,mode):
    import bpy,mathutils
    from PIL import Image
    from mathutils import Vector
    folder=os.path.join(HERE,'..','pictures')
    sc=bpy.context.scene;sc.render.engine='CYCLES'
    sc.cycles.samples=3;sc.cycles.max_bounces=1;sc.cycles.use_denoising=True
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    street=mode=='street'
    def material(o,night):
        mat=bpy.data.materials.new('tint');mat.use_nodes=True;n=mat.node_tree
        sh=n.nodes['Principled BSDF'];sh.inputs['Roughness'].default_value=.76
        c=n.nodes.new('ShaderNodeVertexColor');c.layer_name=o.data.color_attributes[0].name
        u=n.nodes.new('ShaderNodeUVMap');u.uv_map=o.data.uv_layers[1].name
        split=n.nodes.new('ShaderNodeSeparateXYZ');n.links.new(u.outputs[0],split.inputs[0])
        multiply=n.nodes.new('ShaderNodeMixRGB');multiply.blend_type='MULTIPLY'
        multiply.inputs[0].default_value=.77
        n.links.new(c.outputs[0],multiply.inputs[1]);n.links.new(c.outputs[1],multiply.inputs[2])
        n.links.new(multiply.outputs[0],sh.inputs['Base Color'])
        n.links.new(c.outputs[0],sh.inputs['Emission Color'])
        em=n.nodes.new('ShaderNodeMath');em.operation='MULTIPLY_ADD'
        n.links.new(split.outputs[1],em.inputs[0]);em.inputs[1].default_value=-2.2;em.inputs[2].default_value=2.2
        if street and not night:
            # Daylit version of the room shader, keep paper lamps visible.
            test=n.nodes.new('ShaderNodeMath');test.operation='GREATER_THAN'
            test.inputs[1].default_value=2.08
            n.links.new(em.outputs[0],test.inputs[0])
            add=n.nodes.new('ShaderNodeMath');add.operation='MULTIPLY_ADD'
            n.links.new(test.outputs[0],add.inputs[0]);add.inputs[1].default_value=1.92;add.inputs[2].default_value=.023
            n.links.new(add.outputs[0],sh.inputs['Emission Strength'])
        else:n.links.new(em.outputs[0],sh.inputs['Emission Strength'])
        return mat
    def light(kind,p,c,power,r):
        m=bpy.data.lights.new(kind,kind);m.color=c;m.energy=power
        if kind=='POINT':m.shadow_soft_size=r
        else:m.angle=r
        o=bpy.data.objects.new(kind,m);sc.collection.objects.link(o);o.location=p;return o
    def shot(codes,night,path):
        for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
        far=mode=='distant';points=[]
        for i,code in enumerate(codes):
            bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models',name_of(code)+'.glb'))
            shift=12*(i-(len(codes)-1)/2)
            for o in list(bpy.context.selected_objects):
                if o.type=='MESH':
                    if o.name.split('.')[0] not in (['far'] if far else ['mesh','det']):o.hide_render=True;continue
                    o.location.x+=shift
                    mat=material(o,night)
                    for slot in o.material_slots:slot.material=mat
                    points.extend([o.matrix_world@Vector(p) for p in o.bound_box])
                if o.name.startswith('at_warm') and night:
                    light('POINT',o.location+Vector((shift,0,0)),(1,.36,.092),226,.34)
        height=max(p.z for p in points);width=max(p.x for p in points)-min(p.x for p in points)
        bpy.ops.mesh.primitive_plane_add(size=420,location=(0,0,-.006))
        mat=bpy.data.materials.new('ground');mat.use_nodes=True
        mat.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.165,.151,.124,1);bpy.context.object.data.materials.append(mat)
        sc.world.use_nodes=True;bg=sc.world.node_tree.nodes['Background']
        bg.inputs[0].default_value=(.081,.139,.32,1) if night else (.49,.637,.83,1)
        bg.inputs[1].default_value=.838 if night else .91
        light('SUN',(0,0,9),(.54,.69,1) if night else (1,.84,.64),1.238 if night else 3.8,.075).rotation_euler=(.97,0,.73)
        cam=bpy.data.cameras.new('lens');ob=bpy.data.objects.new('camera',cam);sc.collection.objects.link(ob);sc.camera=ob
        size=838 if len(keys)==1 else 508
        xres,yres=size,round(size*.885)
        target=Vector((0,0,height*.485))
        span=max(height*1.578,width*1.801)
        dist=span*1.35
        loc=(.53*dist,-.79*dist,.41*dist+height*.36)
        if mode in ('eye','night','close'):
            loc=(4.45,-8.96,1.7);span*=1.14 if code in ('03','04','e','gate') else 1.25
            if code=='02':loc=(1.2,-9.928,1.7);target.z=5.98
            if mode=='close':loc=(-2.7,-7.73,1.7);target=Vector((-.35,-3.46,1.88));span=5.82
        if mode=='rear':loc=(-.68*dist,.75*dist,height*.69)
        if far:loc=(-24,-76.315,1.7);span=max(18,span)
        if street:
            xres,yres=3024,690;loc=(-8,-257,20.1);target=Vector((-1.44,0,7.16));span=12*len(codes)+10
            sc.cycles.samples=7
        ob.location=loc;v=target-ob.location
        ob.rotation_euler=v.to_track_quat('-Z','Y').to_euler();cam.lens=36*v.length/span
        sc.render.resolution_x=xres;sc.render.resolution_y=yres
        sc.render.filepath=path;bpy.ops.render.render(write_still=True)
        return Image.open(path).convert('RGB')
    if street:
        houses=[k for k in ('02','a','e','01','b','c','d','00') if k in keys]
        ims=[shot(houses,n,os.path.join(folder,'street_'+('night' if n else 'day')+'.jpg')) for n in (False,True)]
        cols=1
    else:
        ims=[shot([k],mode=='night',os.path.join(folder,name_of(k)+'_'+mode+'.jpg')) for k in keys]
        cols=min(len(keys),3)
    if len(ims)>1:
        w,h=ims[0].size;sheet=Image.new('RGB',(w*cols,h*ceil(len(ims)/cols)))
        for i,im in enumerate(ims):sheet.paste(im,((i%cols)*w,(i//cols)*h))
        sheet.save(os.path.join(folder,mode+'.jpg'),quality=95)

if __name__=='__main__':
    jobs={'01':shop,'a':highhouse,'c':twins,'00':cottage,'e':yardhouse,'b':smith,'d':garden,'02':hall,'03':well,'gate':gate,'04':stall}
    keys=[k for k in jobs if k in args] or list(jobs)
    if 'look' not in args:
        for k in keys:build(k,jobs[k])
    for mode in args:
        if mode in ('close','eye','high','rear','distant','night','street'):
            pictures(['01'] if mode=='close' else keys,mode)

"""The Down country. Y up, metres. Run in Blender, optional -- 01 a ..."""
import sys, os, random, math
from math import sin, cos, pi, atan2, degrees, hypot
from contextlib import nullcontext
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kit import B, norm, hexc, SC

oak='46352e'
tar='33292a'
split='79563d'
iron='393438'
rust='6e5140'
madder='803e34'
lime=['bba37d','aa9679','b1a38d','c3ae8b','a99983']
grit=['817669','736c64','887f72','948776','796e63','686462','877866']
straw=['836742','745a38','6c563d','7c6543','715b40']
shale=['52545b','494b51','5b5b60','42454a','545255']
moss=['5e5e38','727046','505236']
rng=random.Random()
u=rng.uniform
pick=rng.choice
signs=(-1,1)
def shade(t,v):
    return hexc(t)*v

# Use a single strip with rounded shoulders for the hundreds of dressed faces.
# Explicit normals let us spend the other triangles on chips and uneven beds.
def skin(b,rings,layer,t,cap=True,soft=0.,grain=False,emit=0):
    V=np.array(rings,float)
    m,n,_=V.shape
    i=np.arange((m-1)*n)
    j=i+1-(i%n==n-1)*n
    F=np.concatenate((np.stack((i,j,j+n),1),np.stack((i,j+n,i+n),1)))
    if cap:
        a=np.arange(1,n-1)
        e=np.stack((a*0,a+1,a),1)
        F=np.concatenate((F,e,e[:,::-1]+(m-1)*n))
    P=V.reshape(-1,3)[F]
    N=norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))
    if N[0]@(P[0].mean(0)-V[:2].mean((0,1)))<0:
        P=P[:,::-1]; F=F[:,::-1]; N=-N
    uv=None
    if grain:
        sc=SC.get(layer,2.)
        uv=np.stack((np.cumsum(np.linalg.norm(V-np.roll(V,1,1),axis=2),axis=1),
                     -np.linalg.norm(V-V[0],axis=2)),axis=2).reshape(-1,2)[F]/sc
    NN=None
    if soft:
        R=norm(V-V.mean(1,keepdims=True)).reshape(-1,3)[F]
        NN=N[:,None]+soft*R
        if cap: NN[-2*(n-2):]=N[-2*(n-2):,None]
    b.tri(P,NN,uv,layer,t,emit=emit)

def face(b,Q,layer,t,emit=0):
    b.tri(np.array(Q)[[[0,1,2],[0,2,3]]],None,None,layer,t,emit=emit)

def plaque(b,x,y,z,w,h,t,layer='boards',emit=0):
    face(b,[(x-w/2,y-h/2,z),(x+w/2,y-h/2,z),(x+w/2,y+h/2,z),(x-w/2,y+h/2,z)],layer,t,emit)

def box(b,p,d,t=oak,l='boards',edge=0,far=False,col=False):
    if col: b.colbox(p,d)
    if far:
        with b.far(): b.box(p,d,l,t)
    with b.detail() if min(d)<.15 else nullcontext():
        if edge and not b.macro:
            x,y,z=p; a,h,c=np.array(d)*.5
            r=min(a,h,c,edge*1.4)
            prof=[(-a+r,-h),(a-r,-h),(a,-h+r),(a,h-r),(a-r,h),(-a+r,h),(-a,h-r),(-a,-h+r)]
            skin(b,[[(x+X,y+Y,z+k*c) for X,Y in prof] for k in signs],l,t,soft=.23)
        else:
            x,y,z=p; a,h,c=np.array(d)*.5
            skin(b,[[(x+s*a,y+v*h,z+k*c) for s,v in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in signs],l,t)

def beam(b,A,Z,w,d=None,t=oak,far=False,col=False,bow=0,layer='boards'):
    d=d or w
    A=np.array(A); Z=np.array(Z); D=Z-A
    length=np.linalg.norm(D)
    if abs(D[2])>.001:
        angles=(degrees(atan2(hypot(D[0],D[2]),D[1])),degrees(atan2(D[0],D[2])),0)
    else: angles=(0,0,-degrees(atan2(D[0],D[1])))
    with b.at((A+Z)*.5,angles):
        if col: b.colbox((0,0,0),(w,length,d))
        if far:
            with b.far(): b.box((0,0,0),(w,length,d),layer,t)
        if w<.15 or d<.15 or (b.macro and w<.31):
            box(b,(0,0,0),(w,length,d),t,layer)
            return
        a,c=w/2,d/2
        e=min(a,c)*.31
        prof=[(-a,-c),(a,-c),(a,c-e),(a-e,c),(-a+e,c),(-a,c-e)]
        rings=[]
        for v in ([-1,0,1] if bow else signs):
            rings.append([(x*(1+.045*v)+(bow if v==0 else 0),v*length/2,z) for x,z in prof])
        skin(b,rings,layer,t,soft=.27,grain=True)

def rod(b,A,Z,r,t=iron,l='brushed',n=7,r2=None):
    with b.detail() if r<.075 else nullcontext():
        b.cyl(A,Z,r,r2,layer=l,tint=t,n=n,smooth=r<.11)

def stone(b,x,y,z,w,h,d,t=None,full=False):
    a,c=w/2,h/2
    r=min(a,c)
    e,f,g,k=[r*u(.14,.52) for _ in range(4)]
    prof=[(-a+e,-c),(a-f,-c),(a,-c+f*.65),(a,c-k),(a-k,c),(-a+g,c),(-a,c-.67*g),(-a,-c+e*.78)]
    V=[(X+u(-.14,.14)*r,Y+u(-.17,.17)*r) for X,Y in prof]
    R=[[(x+X*s,y+Y*s,z+Z+u(-.008,.008)*r) for X,Y in V] for s,Z in
       ([(.88,-d/2),(1,-d*.32),(1,d*.26),(.87,d/2)] if full else [(1,-d/2),(1,d*.26),(.88,d/2)])]
    if not full:
        ix=pick([[0,1,3,4,6,7],[0,2,3,5,6,7],[1,2,4,5,6,7]])
        R=[[v[j] for j in ix] for v in R]
        # back sunk in mortar, trim sides to two bands
        R=R[1:]
        R[0]=[(X,Y,z-d/2) for X,Y,_ in R[0]]
    if full: R=[R[0],R[1],R[3]]
    if b.macro and full:
        R=[[row[j] for j in (0,1,3,4,5,7)] for row in (R[0],R[-1])]
    skin(b,R,'lightrock',t if t is not None else pick(grit),soft=.48)

def heap(b,x,z,s=1):
    b.rock((x,-.03,z),(.79*s,.22,.38),'lightearth','544635',1)
    for i in range(5):
        b.rock((x+u(-.55,.55)*s,u(-.05,.06),z+u(-.08,.16)),(u(.1,.36),u(.09,.24),.19),'mossrock',pick(moss+grit[:2]),1)
    with b.detail():
        for i in range(12):
            p=(x+u(-.53,.53)*s,.02,z+u(0,.27))
            b.cyl(p,(p[0]+u(-.14,.14),u(.23,.55),p[2]+.06),.025,.004,'grass',pick(moss),4,False)

def peg(b,x,y,z):
    rod(b,(x,y,z-.065),(x,y,z+.028),.043,split,'boards',6)

def window(b,x,y,w,h,shut=0):
    # wall face z=0, inside edge of the reveal at -0.32
    with b.at((x,y,0)):
        box(b,(0,0,-.37),(w+.05,h+.04,.07),tar)
        plaque(b,0,0,-.32,w,h,'ffae58','paint',.80)
        with b.far():
            plaque(b,0,0,.02,w+.28,h+.29,tar)
            plaque(b,0,0,.04,w,h,'ffae58','paint',.8)
            plaque(b,0,0,.05,.09,h,tar)
        for s in signs:
            box(b,(s*(w/2+.045),0,-.105),(.145,h+.11,.49),oak,'boards',.018)
            beam(b,(-w/2-.23,s*(h/2+.065),-.065),(w/2+.23,s*(h/2+.065)-.018,-.065),.175,.56,split if s<0 else oak,bow=.025)
        for i in range(1,3 if w>1.3 else 2):
            box(b,(-w/2+w*i/(3 if w>1.3 else 2),0,-.25),(.086,h,.16),tar)
        box(b,(0,h*.16,-.275),(w,.054,.08),tar)
        if shut:
            for j in range(3):
                box(b,(shut*(w/2+.25+.145*j),0,.11),(.14,h+.09,.105),shade(split,u(.65,1)))
            for s in signs: box(b,(shut*(w/2+.39),s*h*.32,.178),(.48,.072,.065),tar)

def lantern(b,x,y,z=0,yaw=0):
    with b.at((x,y,z),(0,yaw,0)):
        box(b,(0,.23,0),(.14,.58,.18),iron,'brushed')
        rod(b,(0,.47,0),(0,.47,.58),.043)
        rod(b,(0,.06,.04),(0,.47,.39),.033)
        rod(b,(0,.48,.46),(0,.25,.46),.032)
        b.mark('warm',(0,0,.46))
        with b.far():
            b.box((0,0,.46),(.28,.4,.27),'paint','ffab46',emit=1.35)
            b.box((0,.29,.25),(.12,.19,.56),'brushed',iron)
        b.lathe([(.118,-.19),(.169,.15)],'paint','ffb548',6,(0,0,.46),False,emit=1.45)
        b.lathe([(.20,.13),(.206,.17),(.08,.27),(.057,.31)],'brushed',iron,6,(0,0,.46))
        b.lathe([(.075,-.26),(.16,-.215),(.16,-.17)],'brushed',iron,6,(0,0,.46))
        for a in range(0,6,2 if b.macro else 1):
            v=a*pi/3
            rod(b,(.12*cos(v),-.19,.46+.12*sin(v)),(.17*cos(v),.16,.46+.17*sin(v)),.016,n=5)
        rod(b,(0,-.31,.46),(0,-.22,.46),.049,rust)

def door(b,x=0,red=True):
    with b.at((x,0,0)):
        t=madder if red else split
        box(b,(0,1.29,-.28),(1.55,2.51,.2),tar)
        with b.far(): plaque(b,0,1.32,.085,1.42,2.33,t)
        for i in range(7):
            X=(i-3)*.19
            H=2.32-.022*(i-3)**2
            box(b,(X,.14+H/2,-.11),(.185,H,.19),shade(t,u(.78,1.13)),'boards',.016)
        for s in signs:
            beam(b,(s*.81,.04,.01),(s*.77,2.48,.01),.24,.47,oak,True,bow=s*.025)
            stone(b,s*.84,.255,.025,.38,.52,.63,full=True)
            beam(b,(s*.79,2.035,.04),(s*.34,2.51,.04),.21,.45)
            for j in range(3): peg(b,s*.8,2.24+j*.12,.252)
        beam(b,(-1.04,2.56,.015),(1.04,2.53,.015),.235,.52,oak,True,bow=.047)
        for y in (.54,1.93):
            box(b,(-.32,y,.018),(.91,.115,.063),iron,'brushed')
            rod(b,(-.658,y-.13,.04),(-.658,y+.13,.04),.051)
            for j in range(4): rod(b,(-.55+j*.2,y,.04),(-.55+j*.2,y,.074),.026,rust)
            with b.at((.14,y,.03),(0,0,45)): box(b,(0,0,0),(.15,.15,.055),iron,'brushed')
        box(b,(.43,1.25,.01),(.185,.33,.064),iron,'brushed')
        rod(b,(.43,1.29,.024),(.43,1.29,.143),.056,rust)
        for i in range(10):
            def ring(j): return (.43+.105*sin(j*pi/5),1.19+.105*cos(j*pi/5),.124)
            rod(b,ring(i),ring(i+1),.019,'90704c')
        for j in range(2):
            stone(b,-.05*j,.056-.104*j,.16+j*.56,1.92-.33*j,.25,.72,full=True)
            b.colbox((0,.01-.09*j,.16+.56*j),(1.85-.32*j,.3,.64))

def stack(b,x,y,z,h,w=1,pots=1):
    with b.at((x,y,z)):
        box(b,(0,h/2,0),(w-.1,h,.81),'564c46','rubble',far=True,col=True)
        n=round(h/.36)
        for i in range(n):
            wide=i%2==0
            t=pick(grit) if i<n-2 else '5c5046'
            for s in signs:
                if wide:
                    stone(b,0,(i+.5)*h/n,s*.292,w+.02,h/n,.315,t)
                    stone(b,s*(w/2-.13),(i+.5)*h/n,0,.29,h/n,.34,t)
                else:
                    stone(b,s*w*.25,(i+.5)*h/n,0,w*.51,h/n,.9,pick(grit) if i<n-2 else t)
        box(b,(0,h,0),(w+.22,.2,1.11),'5b534c','lightrock',.052,True,True)
        for j in range(pots):
            X=(j-(pots-1)*.5)*.53
            H=.62-.145*j
            b.lathe([(.24,0),(.185,H-.14),(.22,H-.12),(.214,H),(.13,H),(.125,H-.26)],'brick','70503f',8,(X,h+.06,0),False)
            rod(b,(X,h+.02,0),(X,h+H-.1,0),.131,'262327','ash')
            with b.far(): b.box((X,h+H/2,0),(.37,H,.37),'brick','544039')


def roof(b,a,d,y,h,reed=True,lean=.18,sag=.32,density=1):
    """Local ridge along z. Four strips of collision per pitch follow the bell."""
    palette=straw if reed else shale
    base=palette[2 if reed else 1]
    layer='lightthatch' if reed else 'slates'
    thick=.48 if reed else .33
    def pt(s,v,z,lift=0):
        q=z/d
        return (s*a*v+lean*(1-v)+.09*(1-q*q),y+h*(1-v)-sag*(1-q*q)*(1.2-v*.65)-min(.31,h*.076)*sin(pi*v)+lift,z)
    for s in signs:
        for i in range(4):
            x1,y1,_=pt(s,i/4,0);x2,y2,_=pt(s,(i+1)/4,0)
            with b.at(((x1+x2)/2,(y1+y2+thick+sag*.5)/2,0),(0,0,degrees(atan2(y2-y1,x2-x1)))):
                b.colbox((0,0,0),(hypot(y1-y2,x1-x2)+.12,thick*.83,2*d))
        for low in (False,True):
            n=2 if low else 4 if b.macro else 6
            with b.far() if low else nullcontext():
                for i in range(n):
                    V=[]
                    for j in range(n+1):
                        z=d*(2*j/n-1)
                        V.append([pt(s,(i+k)/n,z,lift) for k,lift in [(0,0),(1,0),(1,thick),(0,thick)]])
                    skin(b,V,layer,base)
        rows=round(hypot(h,a)/(.77 if reed else .55)*density)
        for i in range(rows):
            outer=i==rows-1
            n=round(2*d/(.49 if reed else .55)*density)
            cuts=[-d]+[d*(2*(j+u(-.26,.26))/n-1) for j in range(1,n)]+[d]
            for j,(z1,z2) in enumerate(zip(cuts,cuts[1:])):
                verge=j in (0,n-1)
                if not (outer or verge) and (u(0,1)<(.53 if reed else .17)): continue
                v2=(i+1+u(-.09,.12))/rows
                v1=max(0,(i-.24)/rows)
                color=pick(moss) if u(0,1)<(.24 if z1<0 and reed else .046) else pick(palette)
                if not reed and u(0,1)<.07: v2+=.2/rows
                depth=thick+.10+u(-.028,.044)
                rings=[]
                for v,bot,top in [(v1,.08 if verge else thick-.07,thick+.025),(v2,-.04 if outer else .06 if verge else thick-.07,depth)]:
                    lip=.085 if reed else .044
                    zlo=z1-.048 if j==0 else z1-.013
                    zhi=z2+.048 if j==n-1 else z2+.013
                    rings.append([pt(s,v,z,l) for z,l in [(zlo,bot),(zhi,bot),(zhi,top-lip),(zhi-lip,top),(zlo+lip,top),(zlo,top-lip)]])
                with b.detail() if not (reed or outer or verge) else nullcontext():
                    if not (outer or verge): rings=[[r[k] for k in (0,1,3,4)] for r in rings]
                    skin(b,rings,'lightthatch' if reed else 'lightrock',color,soft=.4 if reed else .16,grain=reed)
        for f in signs:
            z=f*(d-.12)
            for i in range(2):
                beam(b,pt(s,i/2,z,.015),pt(s,(i+1)/2,z,.015),.235,.26,oak,bow=-s*.045)
            beam(b,pt(s,.14,z,.06),pt(s,-.11,z,.02),.16,.19,split,True)
        for i in range(3):
            beam(b,pt(s,.91,d*(i*2/3-1),-.015),pt(s,.91,d*((i+1)*2/3-1),-.015),.2,.25,col=True)
    n=round(2*d/.53)
    for low in (False,True):
        m=3 if low else n
        with b.far() if low else nullcontext():
            for j in range(m):
                R=[]
                for z in [d*(2*j/m-1)-.05,d*(2*(j+1)/m-1)+.05]:
                    x,Y,_=pt(1,0,z,thick)
                    R.append([(x+X,Y+v,z) for X,v in [(-.39,-.38),(-.38,-.14),(-.11,.13),(.09,.16),(.42,-.14),(.41,-.38)]])
                skin(b,R,layer,base if low else pick(palette),soft=.34)
                if reed and not low and j%2==0:
                    for s in signs:
                        for k in range(2):
                            beam(b,pt(s,.03*k,z,thick+.175-.05*k),pt(s,.03*(k+1),z,thick+.125-.05*k),.064,.069,tar)


def sides(a,d):
    return [(0,d,a,0),(a,0,d,90),(0,-d,a,180),(-a,0,d,-90)]

def gaps(start,end,holes,y0,y1,border=0):
    lo=start
    for x,y,w,h in sorted(holes):
        if y-h/2>=y1 or y+h/2<=y0: continue
        right=x-w/2-border
        if right>lo+.06: yield lo,right
        lo=x+w/2+border
    if end>lo+.06: yield lo,end

def wallface(b,a,H,holes,stonework,coat,rows=6):
    # Entire shell has a dark backing. The openings pass through the mantle.
    ys=sorted({0,H}|{y+s*h/2 for x,y,w,h in holes for s in signs})
    for bot,top in zip(ys,ys[1:]):
        if top-bot<.02: continue
        for l,r in gaps(-a,a,holes,bot+.001,top-.001):
            box(b,((l+r)/2,(top+bot)/2,-.228),(r-l,top-bot,.456),
                '6a6053' if stonework else shade(coat,u(.91,1.05)),'rubble' if stonework else 'plaster')
    if stonework:
        levels=[0]+[(i+u(-.12,.12))*H/rows for i in range(1,rows)]+[H]
        for i,(bot,top) in enumerate(zip(levels,levels[1:])):
            q=.49 if i%2==0 else .74
            for x,y,w,h in holes:
                if y+h/2>bot and y-h/2<top:
                    q=min(q,max(.16,a-abs(x)-w/2-.08))
            for l,r in gaps(-a+q,a-q,holes,bot,top,.04):
                n=max(1,round((r-l)/(.86 if rows>5 else 1.14)))
                cuts=[l]+[l+(r-l)*(j+u(-.28,.28))/n for j in range(1,n)]+[r]
                for X,Z in zip(cuts,cuts[1:]):
                    if Z-X<.16: continue
                    t=pick(grit if i>0 else grit[1:3]+moss)
                    stone(b,(X+Z)/2,(top+bot)/2+u(-.027,.027),u(-.02,.028),Z-X-.007,top-bot+.014,.21,t)
            stone(b,-a+q/2-.06,(bot+top)/2,.005,q+.16,top-bot+.025,.37,pick(grit[2:]),True)
            stone(b,a-q/2+.04,(bot+top)/2,-.018,q+.1,top-bot,.31,pick(grit))
        for s in signs:
            with b.far(): plaque(b,s*(a-.19),H/2,.014,.4,H,grit[3],'rubble')

def base(b,a,d,H,entry,windows,red=True,rows=6,vestibule=0):
    box(b,(0,-.735,0),(2*a+.19,1.53,2*d+.19),'58534a','rubble',far=True,col=True)
    box(b,(0,H/2,0),(2*a-.76,H,2*d-.76),tar,'rubble')
    b.colbox((0,H/2,0),(2*a+.15,H,2*d+.15))
    with b.far(): b.box((0,H/2,0),(2*a,H,2*d),'rubble',grit[1])
    for i,(X,Z,w,rot) in enumerate(sides(a,d)):
        with b.at((X,0,Z),(0,rot,0)):
            holes=[p[1:] for p in windows if p[0]==i]
            if i==0 and entry!=None: holes.append((entry,1.25,1.47,2.5))
            wallface(b,w,H,holes,True,None,rows)
            if i==0 and entry!=None:
                with b.at((entry,0,vestibule)):
                    if vestibule:
                        box(b,(0,H/2,-vestibule/2-.24),(2.86,H,vestibule+.12),oak,'planks',far=True,col=True)
                        for s in signs:
                            beam(b,(s*1.31,.12,-.13),(s*1.33,H,-.13),.24,.39,tar,True)
                            stone(b,s*1.31,.35,-.13,.45,.75,.61,full=True)
                            beam(b,(s*1.32,2.63,-.11),(s*.36,3.74,-.11),.22,.32,split)
                        beam(b,(-1.49,2.78,-.13),(1.49,2.78,-.13),.25,.36,oak)
                    door(b,0,red)
            for x,y,W,h in holes:
                if h<2: window(b,x,y,W,h)
            beam(b,(-w-.08,H-.045,.025),(w+.08,H-.09,.025),.27,.34,tar,True,bow=.039)
            if i in [1,2,3] and w>2.1: heap(b,-w*.46,.19)
            # projecting ends of joists
            n=round(2*w/1.02)
            for j in range(n):
                x=-w+(j+.5)*w*2/n
                box(b,(x,H-.055,.17),(.22,.25,.61),pick([oak,split]),'boards',.034)
                if j in (0,n-1): beam(b,(x,H-.75,.03),(x,H-.14,.4),.17,.17)

def scar(b,x,y,s=1):
    with b.at((x,y,.008),k=s):
        with b.detail():
            for i in range(6):
                w=[.35,.62,.48,.85,.66,.31][i]
                X=u(-.08,.08)
                box(b,(X,i*.097,0),(w,.107,.03),'655441','lightearth')
                box(b,(X,i*.097,.023),(w-.032,.051,.04),pick([split,'896c49']))
            for j in range(5):
                X=u(-.4,.4)
                box(b,(X,-u(.05,.14),-.002),(.037,u(.15,.51),.013),'887459','plaster')

def storey(b,a,d,Y,H,windows,coat,post=1.85,depth=True,party=-1):
    with b.at((0,Y,0)):
        box(b,(0,H/2,0),(2*a-.79,H,2*d-.79),tar)
        b.colbox((0,H/2,0),(2*a+.14,H,2*d+.14))
        with b.far(): b.box((0,H/2,0),(2*a,H,2*d),'plaster',coat)
        for i,(X,Z,w,rot) in enumerate(sides(a,d)):
            with b.at((X,0,Z),(0,rot,0)):
                if i==party:
                    box(b,(0,H/2,0),(2*w+.02,H,.23),oak)
                    continue
                holes=[p[1:] for p in windows if p[0]==i]
                wallface(b,w-(.446 if i%2 else .012),H,holes,False,coat)
                for j in (0,1):
                    beam(b,(-w-.07,H*j+.04,.018),(w+.07,H*j-.015,.018),.24,.31,oak,True,bow=.053)
                for x,y,W,h in holes:
                    window(b,x,y,W,h,1 if x<-.6 and i==0 else 0)
                    with b.detail():
                        for s in signs:
                            X=x+s*(W*.5+.064)
                            Y=y-h/2-.08
                            h1=.24+.085*sin(X*5)
                            with b.at((X,Y,0)):
                                skin(b,[[(-.063,.07,Z),(.073,.066,Z),(.021,-h1,Z),(-.017,-h1*.88,Z)] for Z in (-.01,.012)],'plaster',shade(coat,.63))
                n=max(2,round(2*w/post))
                posts=[-w]+[v for v in [-w+2*w*j/n+u(-.13,.13) for j in range(1,n)] if all(abs(v-p[0])>p[2]/2+.23 for p in holes)]+[w]
                for j,v in enumerate(posts):
                    beam(b,(v,0,.025),(v+u(-.085,.085),H,.025),.22,.245,oak,i==0 or j==0,bow=u(-.04,.04))
                    peg(b,v,.19,.15)
                for j,(l,r) in enumerate(zip(posts,posts[1:])):
                    full=not any(l<x<r for x,*_ in holes)
                    sg=1 if (r+l<0) else -1
                    x=l if sg>0 else r
                    W=r-l
                    if full:
                        beam(b,(x,.18,.018),(x+sg*(W-.07),H-.18,.018),.168,.204,oak,i==0,bow=sg*.07)
                        if (j+i)%2==0 and not b.macro: scar(b,x+sg*W*.71,.28,min(1,W*.41))
                    else:
                        for s in signs:
                            v=(l+r+s*W)*.5
                            beam(b,(v,.12,.041),(v-s*min(.64,W*.28),.74,.041),.155,.2)
                        beam(b,(l,.73,.027),(r,.69,.027),.15,.182)
                if i and not holes and not b.macro and depth and w>3: scar(b,-w*.58,H*.56,.75)

def gable(b,a,d,y,h,coat,lean=.18):
    # recessed ends under oversailing verge
    for f in signs:
        with b.at((0,y,f*d),(0,90-90*f,0)):
            for low in (False,True):
                with b.far() if low else nullcontext():
                    with b.at((0,0,-.17)): b.extr([(-a,-.18),(a,-.18),(lean*f,h+.085)],.34,'plaster',coat)
            beam(b,(-a,0,.025),(a,0,.025),.26,.31,tar,True,bow=.067)
            beam(b,(0,0,.028),(lean*f,h,.028),.26,.28,oak,True,bow=.055)
            for s in signs:
                v=s*a
                beam(b,(v,.03,.028),(lean*f,h,.028),.23,.26,oak,bow=s*.048)
                beam(b,(v*.51,.07,.02),(v*.49+lean*f*.5,h*.51,.02),.184,.21)
                beam(b,(v*.06,.07,.04),(v*.51,h*.45,.04),.19,.22,oak,f==1)
                peg(b,v*.13,.29,.15)
            beam(b,(-a*.54+lean*f*.48,h*.48,.063),(a*.54+lean*f*.48,h*.48,.063),.19,.23,oak,True)
            if h>2.35:
                box(b,(lean*f*.64,h*.65,.053),(.54,h*.24,.13),'272225')
                for j in range(5): box(b,(lean*f*.64,h*(.55+.047*j),.129),(.56,.075,.115),split)
                for s in signs: box(b,(lean*f*.64+s*.3,h*.65,.123),(.085,h*.28,.18),oak)

def weather(b):
    # Damp at the foot, smoke at the chimney head and darkened cuts of reed.
    # Vertex stain continues across joints, including the coarse model.
    from kit import L
    for group in (b.k,b.farv,b.detv):
        for d in group['s']:
            layer=int(d['u2'][0,0,0])
            if layer not in (L['boards'],L['lightthatch'],L['lightrock'],L['plaster'],L['rubble'],L['slates']): continue
            x,y,z=d['p'].transpose(2,0,1)
            exposure=.5+.5*np.sin(3.11*x+z+np.sin(x+z*4.3))
            wet=np.clip((1.26-y)*(.5+.34*exposure),0,1)
            grime=(1-.43*wet)*(.92+.08*exposure)
            if layer in (L['lightthatch'],L['slates']):
                grime*=.76+.24*np.maximum(0,d['n'][:,:,1])
            d['c'][...,:3]*=grime[...,None]

def out(b,name):
    def count(group): return sum(len(z['p']) for ds in group.values() for z in ds)
    b.crisp()
    weather(b)
    P=np.concatenate([d['p'] for k in [b.k,b.detv] for d in k['s']]).reshape(-1,3)
    print('AUDIT',name,count(b.k)+count(b.detv),count(b.farv),len(b.col),P.min(0).round(2),P.max(0).round(2),flush=True)
    b.even();b.save(name,1.5,16)

def shop(b):
    base(b,3.57,3.56,3.24,.61,[(0,-1.78,1.57,1.94,1.32),(1,.9,1.62,.74,1.1)],rows=5)
    lantern(b,1.92,2.14,3.69)
    for j in range(5): vessel(b,-2.66+j*.315,.97,4.04,u(.10,.155))
    storey(b,3.86,3.87,3.24,3.16,[(0,-1,1.49,.94,1.28),(0,1,1.49,.94,1.28),(1,-.94,1.49,.88,1.28),(2,0,1.49,1,1.29),(3,1,1.49,.92,1.28)],lime[0])
    gable(b,3.92,3.87,6.4,4.48,lime[1])
    roof(b,4.48,4.49,5.96,4.92,False,density=.82)
    stack(b,-2.65,7.14,1.58,4.42,1.21,2)
    box(b,(-1.87,.88,.39+3.56),(2.64,.18,.79),split,'boards',.04,True,True)
    for x in (-2.83,-.96): beam(b,(x,.24,3.65),(x,.84,4.17),.162,.182)
    for x in (-2.99,-.66):
        beam(b,(x,2.12,3.61),(x,2.82,4.51),.165,.19)
    with b.at((-1.8,2.84,4.14),(15,0,0)):
        box(b,(0,0,0),(2.96,.22,1.43),oak,'boards',.045,True,True)

def build(key,fn):
    rng.seed(234+ord(key))
    b=B(ord(key))
    b.macro=key in '2g'
    fn(b)
    out(b,'hm_down_0'+key if key.isdigit() else 'tk_gate_down' if key=='g' else 'hs_down_'+key)
def main():
    ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for key,fn in jobs.items():
        if not ids or key in ids: build(key,fn)



def vessel(b,x,y,z,r):
    b.lathe([(r*.57,0),(r,r*.89),(.88*r,1.46*r),(.52*r,1.7*r),(.62*r,1.88*r),(.35*r,1.88*r),(.33*r,1.52*r)],'cliff',pick(['976946','84614d','635645']),8,(x,y,z),False)

def seat(b,x,z,w=1.56,y=.55):
    box(b,(x,y,z),(w,.162,.54),split,'boards',.035,True,True)
    for s in signs:
        beam(b,(x+s*w*.4,-.23,z),(x+s*w*.33,y,z),.155,.43,far=True)
    beam(b,(x-w*.44,y-.24,z),(x+w*.44,y-.24,z),.12,.13)
    vessel(b,x-w*.31,y+.081,z,.134)

def wood(b,x,z,w=1.84,n=5):
    box(b,(x,.118*n,z),(w,.24*n,.68),oak,'bark',far=True,col=True)
    for j in range(n):
        m=round(w/.254)
        for k in range(m):
            X=x+w*((k+.5)/m-.5)+.04*(j%2)
            y=.125+j*.24
            Z=z+u(.37,.49)
            b.cyl((X,y,z-.36),(X,y,Z),.138,.123,'bark',pick([oak,tar,split]),7,False)
            with b.detail():
                rim=[(X+.102*cos(i*2*pi/7),y+.102*sin(i*2*pi/7),Z+.006) for i in range(7)]
                b.tri([[rim[0],rim[i],rim[i+1]] for i in range(1,6)],None,None,'boards',pick(['956c48','a27c55',split]))
    for s in signs: beam(b,(x+s*(w/2+.07),-.23,z),(x+s*(w/2+.105),.24*n+.24,z),.15,.21)

def awning(b,x,z,w,d,h,drop,posts=False):
    with b.at((x,h-drop/2,z+d/2),(degrees(atan2(drop,d)),0,0)):
        box(b,(0,0,0),(w,.215,hypot(drop,d)),tar,'boards',.038,True,True)
        n=round(w/.32)
        for j in range(n): box(b,(w*((j+.5)/n-.5),.112,0),(w/n-.012,.12,hypot(drop,d)+u(-.04,.12)),pick([oak,split,'624832']))
    for s in signs:
        X=x+s*(w/2-.22)
        beam(b,(X,h-drop-(.5 if d>2 else 1),z),(X,h-drop-.06,z+d-.19),.165,.195)
        if posts:
            beam(b,(X,-.22,z+d-.27),(X,h-drop,z+d-.2),.23,.24,oak,True,True)
            stone(b,X,.22,z+d-.27,.39,.62,.41,full=True)

def narrow(b):
    base(b,2.46,2.52,3.02,-.31,[(0,1.27,1.52,.63,1.05),(3,.2,1.48,.71,1.02)],rows=5)
    lantern(b,-1.58,2.17,2.63)
    storey(b,2.69,2.71,3.02,2.81,[(0,.1,1.39,1.24,1.16),(1,-1,1.4,.84,1.17)],lime[2])
    with b.at((.13,5.83,.12),(0,0,-1.5)):
        storey(b,2.76,2.81,0,2.51,[(0,-1.34,1.3,.78,1.13),(0,1.3,1.3,.77,1.13),(2,0,1.27,.96,1.08)],lime[1])
        gable(b,2.78,2.81,2.51,3.58,lime[0],-.37)
        roof(b,3.15,3.27,2.06,4.04,True,-.37,.45,.79)
    stack(b,-1.86,8.96,-1.51,3.21)
    awning(b,-.29,2.49,2.6,1.09,2.99,.37)
    seat(b,1.41,2.98,1.19)
    bucket(b,-1.97,.015,2.89,.282)
    bucket(b,-1.52,.015,3.37,.23)
    # hoarding below the loft
    box(b,(0,5.85,3.29),(4.68,.23,1.17),oak,'boards',.05,True,True)
    for X in [-2.18,-.74,.74,2.18]:
        beam(b,(X,5.83,3.74),(X,6.83,3.78),.15,.155)
        beam(b,(X,4.88,2.72),(X,5.79,3.66),.184,.19,oak,True)
    for y in [6.24,6.75]: beam(b,(-2.31,y,3.76),(2.31,y,3.76),.16,.171,split,True,bow=.051)
    for s in signs: beam(b,(2.2*s,6.74,2.76),(2.2*s,6.74,3.76),.16,.16)

def close(b):
    base(b,4.61,2.38,2.91,-1.28,[(0,-3.35,1.49,.9,1.03),(0,3.35,1.47,.9,1.04),(1,-.52,1.52,.75,1.15),(0,1.28,1.25,1.47,2.5)],rows=4)
    with b.at((0,0,2.38)): door(b,1.28,False)
    lantern(b,-.18,2.13,2.54)
    seat(b,3.21,2.94)
    for s in signs:
        h=2.77+.31*s
        Y=2.91+h
        with b.at((2.35*s,0,s*.07)):
            storey(b,2.32,2.6,2.91,h,[(0,0,1.37,1.21,1.11),(2,0,1.34,.83,1.09)],lime[1 if s<0 else 3],2.24,party=1 if s<0 else 3)
            gable(b,2.35,2.6,Y,3.11+s*.31,lime[4 if s<0 else 0],s*.27)
            roof(b,2.59,3.09,Y-.34,3.45+s*.31,s<0,s*.27,.26,.64)
    stack(b,.04,6.21,-.69,3.64,1.12,2)

def crossroof(b,a,d,y,h,t,reed=True,lean=.26,density=1):
    with b.at((0,0,0),(0,90,0)):
        gable(b,d,a,y,h,t,lean)
        roof(b,d+.55,a+.55,y-.41,h+.41,reed,lean,.38,density)

def dormer(b,x,y,z,w,h,depth,reed=True):
    with b.at((x,y,z)):
        with b.far(): b.box((0,.62,-.22),(w,1.26,.45),'plaster',lime[0])
        box(b,(0,.62,-depth/2-.22),(w,1.26,depth-.44),lime[1],'plaster',far=True,col=True)
        wallface(b,w/2,1.27,[(0,.62,.78,.83)],False,lime[0])
        window(b,0,.62,.78,.83)
        for s in signs:
            beam(b,(s*(w/2-.06),0,0),(s*(w/2-.06),1.33,0),.17,.19)
        with b.at((0,0,-depth/2)):
            gable(b,w/2,depth/2,1.27,h,lime[0])
            roof(b,w/2+.27,depth/2+.24,1.08,h+.19,reed,.04,.09,.86)

def cottage(b):
    base(b,3.62,2.84,3.13,-.78,[(0,1.59,1.52,1.28,1.22),(1,.6,1.51,.85,1.12),(2,-1.17,1.47,.79,1.22),(3,0,1.43,.91,1.12)],rows=7)
    lantern(b,.41,2.21,2.97)
    crossroof(b,3.62,2.84,3.13,4.18,lime[0],True,-.16,1.01)
    dormer(b,-.98,3.12,3.11,2.11,1.78,2.06)
    stack(b,2.48,4.62,-1.47,3.43,1.19,2)
    seat(b,1.89,3.43,1.97)
    wood(b,-2.72,3.36,1.45,5)
    awning(b,-.78,2.93,2.43,1.35,3.05,.45)

def yard(b):
    with b.at((-1.78,0,-.08)):
        base(b,3.17,2.73,2.97,1.19,[(0,-1.39,1.49,1.21,1.21),(1,.45,1.46,.95,1.13),(3,-.63,1.59,.91,1.17),(2,.68,1.48,.83,1.02)],rows=7)
        crossroof(b,3.17,2.73,2.97,3.42,lime[2],True,.29,1.13)
        stack(b,-2.28,4.03,.73,3.27)
        lantern(b,.03,2.03,2.82)
        seat(b,-1.47,3.23,2.2)
    # split oak, drying shed and a path onto the eaves
    awning(b,3.55,-2.71,4.19,2.42,3.14,.64,True)
    box(b,(3.57,1.12,-2.72),(4.26,3.89,.27),oak,'planks',far=True,col=True)
    for x in (1.76,3.45,5.41):
        beam(b,(x,-.15,-2.58),(x,3.12,-2.58),.22,.23,split)
    wood(b,3.59,-2.04,2.58,5)
    wood(b,4.88,.37,1.68,6)
    for j in range(5):
        z=-2.72+1.44*j
        beam(b,(5.67,-.62,z),(5.67,1.12+u(-.14,.14),z),.18,.21,oak,True)
        if j<4:
            for y in [.39,.88]: beam(b,(5.67,y,z),(5.67,y-.03,z+1.44),.15,.17,split,True)
    b.colbox((5.67,.46,.12),(.21,1.1,5.81))
    for j in range(4): vessel(b,1.89,.01,.57*j,.22+.03*j)
    heap(b,5.32,2.72)



def smith(b):
    with b.at((-1.62,0,-.34)):
        base(b,2.67,3.14,3.04,.97,[(0,-1.24,1.52,1.05,1.19),(2,0,1.55,.81,1.04),(3,1.32,1.52,.94,1.11)],rows=7)
        lantern(b,-.074,2.17,3.29)
        gable(b,2.72,3.14,3.04,4.09,lime[1],-.47)
        roof(b,3.12,3.87,2.56,4.57,False,-.47,.37,1.04)
        stack(b,1.98,3.13,-1.82,4.36,1.22,2)
        seat(b,-1.28,3.81,1.88)
    with b.at((1.04,0,-.11),(0,90,0)):
        awning(b,0,-.17,6.41,3.72,3.53,.94,True)
        beam(b,(-3.12,2.51,3.29),(3.12,2.48,3.29),.22,.23,tar,True,True,bow=.06)
        for x in [-2.96,2.96]:
            beam(b,(x,1.71,3.27),(x*.69,2.52,3.27),.17,.18)
        # workbench and the files hanging above it
        seat(b,-1.34,.52,2.76,.91)
        box(b,(-1.33,1.93,.134),(2.37,.17,.21),split,'boards',.014)
        for i in range(6):
            x=-2.23+i*.34
            rod(b,(x,1.39,.28),(x,2.1,.28),.042,split,'boards')
            box(b,(x,1.98,.3),(.268,.132,.15),iron,'brushed')
        wood(b,1.95,.61,1.82,5)
        for j in range(5):
            stone(b,1.66,.185+.345*j,2.17,1.06,.36,1.03,full=True)
        box(b,(1.66,.91,2.17),(.97,1.82,.95),'625b53','rubble',far=True,col=True)
        box(b,(1.66,1.77,2.17),(1.23,.23,1.17),tar,'basalt',.053)
        with b.far():
            for i in range(6): b.box((-2.23+i*.34,1.98,.3),(.268,.132,.15),'brushed',iron)
        # anvil with a drawn horn
        b.lathe([(.37,-.2),(.315,.64),(.35,.71)],'bark',split,11,(-1.42,0,2.24),False)
        with b.far(): b.box((-1.42,.31,2.24),(.61,.79,.61),'bark',split)
        b.colbox((-1.42,.52,2.24),(.7,1.23,.67))
        for w,y,h in [(.62,.76,.14),(.34,.92,.28),(.73,1.13,.18)]:
            box(b,(-1.42,y,2.24),(w,h,.32),iron,'brushed',.032,True)
        rod(b,(-1.16,1.117,2.24),(-.61,1.17,2.24),.152,iron,r2=.028)
        heap(b,2.56,2.99)

def cone(b,n,r,y,h,top,slate=True,rows=6,off=0):
    # each course overlaps the next, broader kick near the gutter
    def point(j,v,k=0):
        a=2*pi*(j-.5)/n
        R=r*(1-v)+top*v-.29*sin(v*pi)+k
        return (R*sin(a)+v*off,y+v*h+.086*cos(a*3+v),R*cos(a))
    for low in (False,True):
        with b.far() if low else nullcontext():
            skin(b,[[point(j,v,k) for j in range(n)] for v,k in [(0,-.31),(.018,.015),(.43,0),(1,0)]],'slates' if slate else 'lightthatch',shale[1] if slate else straw[1],soft=.28)
    for i in range(rows):
        cnt=max(n,round(n*(3-2*i/rows)))
        for j in range(cnt):
            v=(i+u(-.12,.05))/rows
            e=min((i+1.27)/rows,1)
            if i and i<rows-1 and u(0,1)<.13: continue
            rings=[]
            for t,k in [(v,u(.06,.17)),(e,.045)]:
                rings.append([point((j+a)*n/cnt,t,L) for a,L in [(0,-.21),(1.02,-.21),(1.02,k),(0,k)]])
            skin(b,rings,'lightrock' if slate else 'lightthatch',pick(shale if slate else straw),soft=.24)
    for i in range(n):
        with b.at((0,y,0),(0,i*360/n,0)):
            a=r*cos(pi/n)
            with b.at((0,h*.5,(a+top)*.48),(-degrees(atan2(a-top,h)),0,0)):
                b.colbox((0,0,0),(a*.65,hypot(a-top,h),.43))

def mill(b):
    n=10
    # battered fieldstone drum and iron hoops
    for j,(Y,H,r,stonework) in enumerate([(-1.5,1.53,3.07,True),(0,3.06,2.99,True),(3.06,2.64,2.66,True),(5.7,2.21,2.54,False)]):
        a=r*math.tan(pi/n)
        b.lathe([(r-.4,Y),(r-.4,Y+H)],'rubble',tar,n,smooth=False,phase=0)
        with b.far(): b.lathe([(r/cos(pi/n),Y),(r/cos(pi/n),Y+H)],'rubble' if j!=3 else 'plaster',grit[1] if j!=3 else lime[1],n,smooth=False,phase=0)
        for i in range(n):
            with b.at((0,Y,0),(0,360*i/n,0)):
                if j in (1,2): b.colbox((0,H*.5,r/2),(2*a,H+(3 if j==1 else 0),r*1.95))
                with b.at((0,0,r)):
                    if not j:
                        box(b,(0,H/2,-.21),(2*a+.11,H,.53),'56534a','rubble')
                        continue
                    entrance=j==1 and i==0
                    lit=i in (2,8) if j==1 else i in (1,4,7,9) if j==2 else i==5
                    holes=[(0,1.25,1.46,2.5)] if entrance else [(0,H*.54,.81,1.04)] if lit else []
                    wallface(b,a,H,holes,stonework,lime[1],5)
                    if lit: window(b,*holes[0])
                    if entrance: door(b)
                    if j==3:
                        beam(b,(-a,0,0),(-a+.07,H,0),.218,.24,oak,True)
                        if not lit: beam(b,(-a,.11,.03),(a,H-.11,.03),.16,.17,oak,i%2==0)
                        beam(b,(0,-1.26,.07),(0,-.07,.82),.202,.23,tar,True)
                        beam(b,(-a*1.31,0,.42),(a*1.31,0,.42),.2,1.04,oak,True,True)
                        if i:
                            beam(b,(-a*1.31,0,.86),(-a*1.31,.94,.86),.15,.17)
                            for y in [.46,.93]: beam(b,(-a*1.31,y,.86),(a*1.31,y,.86),.15,.15,split,y>.6)
                    if j==2 and i%3==0 and not lit: scar(b,.34, .52,.68)
        if j:
            for low in (False,True):
                with b.far() if low else nullcontext():
                    b.lathe([(r/cos(pi/n)+.12,H+Y-.21),(r/cos(pi/n)+.1,H+Y+.03)],'boards',tar,n,smooth=False,phase=0)
    lantern(b,1.13,2.12,2.91)
    with b.at((0,0,0),(0,-36,0)): seat(b,0,3.41,1.35)
    with b.at((0,0,0),(0,59,0)):
        with b.at((0,.64,3.43),(13,0,0)):
            for low in (0,1):
                with b.far() if low else nullcontext():
                    profile=[(.183,-.18),(.714,-.18),(.772,-.13),(.767,.114),(.69,.168),(.175,.168),(.183,-.18)]
                    for i in range(12):
                        a=i*pi/6
                        skin(b,[[(r*cos(t),r*sin(t),z) for r,z in profile[:-1]] for t in (a,a+pi/6)],'lightrock','988c76',False)
            for j in range(10):
                with b.at(r=(0,0,36*j)):
                    box(b,(.057,.447,.168),(.033,.41,.018),'695f4e','cliff')
    cone(b,10,3.41,7.78,3.41,.63,True,7,-.39)
    b.lathe([(.77,11.1),(.72,11.39),(.37,11.56),(.11,12.37)],'brushed',iron,10,(-.39,0,0))
    stack(b,1.84,8.22,-1.37,2.19,.78)
    # Seized spindle. Only one broken lattice still has some canvas.
    with b.at((0,7.67,3.24),(0,0,-28)):
        rod(b,(0,0,-1.15),(0,0,.59),.43,oak,'boards',12)
        rod(b,(0,0,.45),(0,0,.67),.297,iron,n=10)
        rod(b,(0,0,.61),(0,0,.76),.162,rust)
        for j,L in enumerate([4.4,2.04,3.59,3.94]):
            with b.at(r=(0,0,j*90)):
                beam(b,(0,0,.16),(.086,L,.16),.295,.32,oak,True,True,bow=.06)
                for y in [.62,.84,1.19]: box(b,(0,y,.16),(.39,.094,.38),iron,'brushed')
                if j!=1:
                    beam(b,(-.89,1.39,.09),(-.83,L-.31,.09),.118,.132,split,True)
                    for k in range(6):
                        Y=1.34+(L-1.63)*k/5
                        beam(b,(-1.03,Y,.12),(.31,Y,.12),.089,.097,split)
                    if j==0 or j==3:
                        for k in range(4 if not j else 2):
                            y=1.42+k*(L-1.61)/5
                            with b.at((-.41,y+.17,.049),(0,0,u(-4,3))):
                                box(b,(0,0,0),(.93,.56,.059),'968365','fabric',far=True)
    heap(b,2.13,2.29)



def hall(b):
    # The old guildhall has a raised crosswing above a deep public porch.
    with b.at((-.55,0,.09)):
        base(b,7.82,4.61,3.95,.53,[(0,-5.71,1.84,1.27,1.61),(0,5.44,1.84,1.23,1.61),(1,1.72,1.91,.97,1.42)],rows=5,vestibule=1.72)
        storey(b,8.02,4.82,3.95,3.81,[(0,-5.39,1.68,1.32,1.62),(0,5.78,1.68,1.32,1.62),(2,0,1.68,1.4,1.61)],lime[4],2.7)
        crossroof(b,8.02,4.82,7.76,7.88,lime[0],False,-.35,.55)
    for x in (-2.83,2.83):
        beam(b,(x,-.56,7.28),(x+.055,4.19,7.28),.43,.46,tar,True,True)
        beam(b,(x,.27,4.73),(x,3.91,4.73),.36,.37,oak,True)
        for i in range(3): stone(b,x,.21+i*.36,7.28,.88-.103*i,.41,.84-.095*i,full=True)
        beam(b,(x,2.52,7.28),(x*.51,3.89,7.28),.27,.32,oak,True)
        beam(b,(x,2.28,7.28),(x,3.81,5.78),.27,.33)
        lantern(b,x,2.48,7.48)
        beam(b,(x,3.97,4.42),(x,3.97,7.79),.38,.33,oak,True)
    box(b,(0,4.14,6.04),(6.46,.47,3.45),oak,'planks',.07,True,True)
    with b.at((0,4.21,7.59)):
        with b.far(): b.box((0,2.71,-.21),(6.31,5.48,.43),'plaster',lime[0])
        scar(b,-1.75,1.58,1.37)
        scar(b,2.55,.32,.93)
        box(b,(0,2.71,-1.76),(6.31,5.52,2.72),lime[1],'plaster',far=True,col=True)
        wallface(b,3.15,5.43,[(0,2.8,1.86,2.49)],False,lime[0])
        window(b,0,2.8,1.86,2.49)
        for s in signs:
            for x in [1.17,3.09]:
                beam(b,(s*x,0,.042),(s*x,5.45,.042),.287,.31,oak,True,bow=.055*s)
            for j in range(2):
                beam(b,(s*3.09,2.65*j+.18,.04),(s*1.17,2.65*j+2.7,.04),.228,.27,oak,True,bow=.1)
                beam(b,(s*3.12,j*2.64,-2.81),(s*3.12,j*2.64+2.8,0),.24,.32)
            beam(b,(0,.14,.02),(s*1.14,1.37,.02),.26,.25)
        for y in [1.37,4.23]: beam(b,(-3.21,y,.042),(3.21,y,.042),.21,.29,tar,True,bow=.053)
    with b.at((0,0,4.69)):
        gable(b,3.17,2.97,9.66,4.53,lime[0],-.22)
        roof(b,3.78,3.47,9.05,5.14,True,-.22,.31,.62)
    stack(b,-6.11,10.82,1.88,5.72,1.48,2)
    seat(b,-5.42,5.21,2.92)
    for i in range(3): bucket(b,3.56+i*.53,.014,5.22+i*.22,.25)
    seat(b,5.29,5.23,2.51)

def bucket(b,x,y,z,r=.34):
    b.lathe([(.7*r,0),(r,1.27*r),(.84*r,1.29*r),(.64*r,.19*r)],'boards',split,12,(x,y,z),False)
    for j in [.26,1.06]:
        R=(.75+.22*j)*r
        b.lathe([(R,j*r),(R+.01,(j+.135)*r)],'brushed',iron,12,(x,y,z),False)
    for j in range(8):
        def p(k): return (x+cos(k*pi/8)*r,y+r*(1.21+sin(k*pi/8)),z)
        rod(b,p(j),p(j+1),.024)

def well(b):
    # A covered draw well with carved, out-turned hounds on the ridge.
    for i in range(14):
        with b.at((0,0,0),(0,i*360/14,0)):
            stone(b,0,.026,1.89,.86,.24,.71,full=True)
            b.colbox((0,.29,1.31),(.689,1.56,.61))
    for j,(R,h,y,n) in enumerate([(1.37,1.56,-.74,15),(1.37,.43,.32,14),(1.32,.39,.71,13),(1.31,.21,1,15)]):
        for i in range(n):
            with b.at((0,0,0),(0,(i+.5*j)*360/n,0)):
                w=2*R*math.tan(pi/n)
                box(b,(0,y,R),(w,h,.5),'625d54','rubble',far=True)
                if j: stone(b,0,y,R,w*1.04,h+.031,.64 if j<3 else .76,pick(grit[2:]),True)
    b.lathe([(1.09,.214),(1.09,.237)],'glassdark','334343',22)
    for s in signs:
        X=1.34*s
        beam(b,(X,-.28,0),(X+.04,4.11,0),.327,.38,oak,True,True,bow=.057)
        for y in [1.23,1.49,2.39,3.48]:
            box(b,(X,y,0),(.412,.096,.464),iron,'brushed')
        for f in signs:
            beam(b,(X,2.64,0),(X,3.83,f*1.41),.185,.21,oak,True)
        beam(b,(X,2.9,.02),(s*.38,3.93,.02),.19,.23)
    rod(b,(-1.67,2.24,0),(1.81,2.24,0),.173,split,'boards',12)
    for j in range(12):
        x=-.42+j*.06
        rod(b,(x,2.24,0),(x+.059,2.24,0),.214,'a18559','fabric',10)
    rod(b,(-.21,.22,.193),(-.21,2.27,.193),.034,'967a50','fabric')
    beam(b,(1.76,1.67,0),(1.76,2.37,0),.135,.14,iron)
    rod(b,(1.71,1.74,0),(2.21,1.74,0),.071,split,'boards')
    bucket(b,-.79,1.1,1.16)
    lantern(b,1.34,2.96,.21)
    with b.at(r=(0,90,0)):
        gable(b,1.29,1.41,3.87,1.44,lime[0])
        roof(b,1.77,1.89,3.52,1.86,True,.03,.13,1.59)
    with b.far():
        b.box((0,2.24,0),(3.52,.36,.36),'boards',split)
        b.box((-.21,1.33,.19),(.06,1.99,.06),'fabric','a18559')
        b.box((-.79,1.32,1.16),(.57,.47,.57),'boards',split)
    for s in signs:
        with b.at((s*1.58,5.699,0),(0,90-90*s,0)):
            beam(b,(0,-.29,0),(.192,.32,0),.27,.26,split,True)
            beam(b,(.07,.32,0),(.54,.21,0),.256,.243,oak,True)
            for f in signs:
                peg(b,.211,.33,.13*f)
                beam(b,(.15,.38,.064*f),(.016,.61,.091*f),.109,.095)
    for i in (2,5,9,11):
        with b.at(r=(0,i*360/14,0)): heap(b,.01,1.76,.64)


def gate(b):
    for s in signs:
        with b.at((4.79*s,0,0)):
            box(b,(0,2.55,0),(2.56,8.1,4.34),'645e58','rubble',far=True,col=True)
            for f in signs:
                with b.at((0,0,2.16*f),(0,90-90*f,0)):
                    for j in range(10):
                        w=1.54 if j%2 else .93
                        y=.31+j*.611
                        for x,W in [(-1.32+w/2,w),(w/2,2.64-w)]:
                            stone(b,x,y,0,W,.628,.32,pick(grit))
                    lantern(b,-s*f*.46,2.96,.13)
                    for x in [-1.13,1.13]:
                        beam(b,(x,.23,.09),(x,6.17,.09),.283,.31,oak,True)
                        stone(b,x,.42,.11,.524,.93,.49,full=True)
                    beam(b,(0,4.54,0),(0,6.62,.78),.32,.31,tar,True)
            for j in range(6):
                box(b,(0,.26+1.02*j,0),(2.79,.23,4.52),pick(grit),'lightrock',.043)
                for f in ([1,-1] if j in (0,2,4) else [-s]):
                    with b.at((1.28*f,0,0),(0,90*f,0)):
                        stone(b,(-1 if j%2 else 1)*1.13,.75+1.02*j,0,1.89,.85,.34)
            box(b,(0,6.15,0),(2.92,.39,4.81),oak,'boards',.055,True,True)
    box(b,(0,6.46,0),(11.86,.62,4.78),oak,'boards',.055,True,True)
    for f in signs:
        with b.at((0,0,2.03*f),(0,90-90*f,0)):
            for s in signs:
                beam(b,(s*3.61,5.17,0),(s*1.64,6.32,0),.42,.51,oak,True,True)
                beam(b,(s*3.46,5.51,0),(s*2.62,6.26,0),.24,.46,split)
            beam(b,(-6,6.25,.36),(6,6.25,.36),.36,.47,tar,True,bow=.135)
            for i in range(7): box(b,((i-3)*1.81,6.58,.46),(.252,.26,.66),split)
    box(b,(0,7.62,0),(11.36,1.86,4.66),lime[1],'plaster',far=True,col=True)
    for f in signs:
        with b.at((0,0,2.36*f),(0,90-90*f,0)):
            for j in range(7):
                X=(j-3)*1.88
                beam(b,(X,6.62,0),(X+.06,8.59,0),.218,.24,oak,True)
                if j in [0,2,3,5]:
                    beam(b,(X,6.72,0),(X+1.84,8.46,0),.2,.21,oak,True)
                if j in (1,4):
                    box(b,(X+.95,7.51,.02),(.53,1.13,.151),'241f20','boards',far=True)
                    box(b,(X+.95,6.94,.08),(.9,.17,.28),oak)
            beam(b,(-5.87,8.54,0),(5.87,8.54,0),.24,.31,tar,True)
    crossroof(b,5.68,2.36,8.55,3.33,lime[1],False,.02,.57)

def market(b):
    b.mark('stall',(0,2.4,1.7))
    for s in signs:
        for z in (-1.08,1.09):
            x=s*2.69
            beam(b,(x,-1.5,z),(x-.051,2.88,z),.19,.19,oak,True,True,bow=.031*s)
            stone(b,x,.121,z,.38,.44,.423,full=True)
            beam(b,(x,1.94,z),(x-s*.86,2.83,z),.164,.168,split,True)
            for y in [.39,2.62]: box(b,(x,y,z),(.235,.088,.25),iron,'brushed')
        beam(b,(s*2.69,2.7,-1.24),(s*2.69,2.7,1.43),.18,.21,oak,True)
        box(b,(s*2.69,.65,0),(.16,.87,2.06),oak,'planks',far=True,col=True)
        for y in [.18,.99]: beam(b,(s*2.68,y,-1.14),(s*2.68,y,1.23),.158,.21,split,True)
    for z in [-1.11,1.14]: beam(b,(-2.89,2.78,z),(2.89,2.81,z),.228,.24,oak,True,bow=.067)
    with b.at((0,0,.198),(0,90,0)):
        roof(b,1.44,2.97,2.43,.841,True,.04,.131,1.09)
    box(b,(0,.358,.78),(5.34,1.16,.81),oak,'planks',far=True,col=True)
    for j in range(21):
        box(b,((j-10)*.249,.49,1.183),(.237,.83,.094),pick([split,oak,'604333']),far=j%2==0)
    for y in [.16,.81]: beam(b,(-2.68,y,1.23),(2.68,y,1.23),.16,.162,oak,True)
    box(b,(0,.973,.79),(5.59,.157,1.21),split,'boards',.047,True,True)
    for j in range(4):
        with b.at((1.19*(j-1.5),1.04,.815)):
            for s in signs:
                box(b,(0,.118,.363*s),(1.12,.21,.082),oak,'planks',far=True)
                box(b,(s*.54,.118,0),(.074,.21,.702),split,'planks')
            if j==3:
                for x in [-.34,0,.34]:
                    for z in [-.155,.155]: vessel(b,x,.017,z,u(.117,.163))
            else:
                for i in range(16):
                    x=(i%4-1.5)*.23
                    z=(i//4-1)*.205 if i<12 else 0
                    y=.143 if i<12 else .318
                    b.rock((x+u(-.05,.05),y,z),(.141,.146,.157),'grass' if j==1 else 'lightearth',shade(['9c713f','787644','ab8354'][j],u(.79,1.15)),1)
                with b.far(): b.box((0,.174,0),(.98,.272,.62),'grass',['9c713f','787644','ab8354'][j])
    # braids of dried herbs and a red merchant's tally
    for x in [-2.31,-1.95,1.89,2.27]:
        rod(b,(x,2.71,1.14),(x,2.37,1.14),.021,split)
        for i in range(8):
            rod(b,(x,2.43,1.14),(x+u(-.16,.16),u(1.89,2.22),1.14+u(-.13,.13)),.026,pick(moss),'grass',5,.075)
    for x in [-.36,.36]: rod(b,(x,2.74,1.34),(x,2.37,1.34),.025)
    box(b,(0,2.236,1.33),(.99,.476,.158),madder,'boards',.052,True)
    for s in signs:
        beam(b,(s*.26,2.37,1.43),(0,2.07,1.43),.058,.05,'b89a68')
    beam(b,(0,2.37,1.43),(0,2.08,1.43),.057,.051,'b89a68')
    bucket(b,2.14,0,-.37)
    bucket(b,1.49,0,-.49,.294)
    seat(b,-1.86,-.53,1.16)

jobs={'1':shop,'a':narrow,'c':close,'0':cottage,'e':yard,'b':smith,'d':mill,'2':hall,'3':well,'g':gate,'4':market}
if __name__=='__main__': main()

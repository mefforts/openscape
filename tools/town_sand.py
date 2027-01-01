"""Salt road. Run with Blender from tools. +Y up, +Z road.
Optional function or asset names following -- restrict a bake to those pieces.
"""
import sys, os, math, itertools
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import B, np, hexc, norm
from math import sin, cos, pi, sqrt
from contextlib import nullcontext

mud='be885f'; lime='dec092'; clay='ad704e'; ash='977057'
bone='d8b58a'; shade='51352c'; wood='644234'; cedar='906044'; end='ab7e54'
iron='392f30'; brass='b38854'; blue='303757'; flax='c19a69'; hide='975638'
W='boards'; P='plaster'; R='lightrock'; I='brushed'; F='fabric'
sides=(-1,1)
def tint(c,a):
    return hexc(c)*a

# Block templates. A rounded block uses the same corner normals as the
# adjoining planes on either side of each bevel. Save the larger bevels first.
def template(soft):
    v=[];n=[];faces=[]
    for axis in range(3):
        i,j=(axis+1)%3,(axis+2)%3
        for s in sides:
            f=[]
            for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
                q=[0]*3;q[axis]=s;q[i]=a;q[j]=b
                f.append(len(v));v.append(q);n.append([s*int(k==axis) for k in range(3)])
            faces.append(f)
    v=np.array(v,float);n=np.array(n,float)
    if soft:
        for i in range(3):
            for a,b in itertools.product(sides,repeat=2):
                ix=[k for k,p in enumerate(v) if p[(i+1)%3]==a and p[(i+2)%3]==b and n[k,i]==0]
                ix.sort(key=lambda k:(v[k,i],v[k,i]*abs(n[k,(i+1)%3])))
                faces.append(ix)
        for p in itertools.product(sides,repeat=3):
            faces.append([k for k,q in enumerate(v) if tuple(q)==p])
    t=[]
    for f in faces:
        for j in range(2,len(f)):
            h=[f[0],f[j-1],f[j]]
            x,y,z=(v*.7+n*.3)[h]
            if np.cross(y-x,z-x)@x<0:h.reverse()
            t.append(h)
    return v[np.array(t)],n[np.array(t)]
templates=[template(i) for i in (0,1)]

def count(data):
    return sum(len(d['p']) for ds in data.values() for d in ds)

class Salt(B):
    def __init__(b,seed):
        super().__init__(seed)
        b.upgrades=[];b.distant=[];b.seed=seed
        b.u=b.r.uniform
    def bake_ao(b,k,*args):
        super().bake_ao(k,*args)
        # The dry, pale upper crust grades to darker, damp clay at the foot.
        for d in k.get('s',[]):
            layer=int(d['u2'][0,0,0])
            if layer not in (kit.L[P],kit.L[R],kit.L['bricks']):continue
            x,y,z=d['p'].transpose(2,0,1)
            f=np.clip((y-.16)/2.8,0,1)
            wave=.059*np.sin(2.85*x+1.366*z+3.17*y)+.052*np.sin(2.48*z-1.27*x+1.779*y)
            stain=np.clip((1.12-y+.177*np.sin(4*x+2*z)),0,1)
            d['c'][...,:3]*=(.75+f*.26+wave)[...,None]
            d['c'][...,:3]*=1-stain[...,None]*np.array([.27,.155,.19])
    def batch(b):
        return (b.detv if b.det and b.cur is b.k else b.cur)
    def block(b,x,y,z,w,h,d,c=wood,l=W,bev=0,far=False,col=False,lean=0,rough=0):
        p=np.array([x,y,z]);size=np.array([w,h,d])
        if col:b.colbox(p,size)
        # lean is an inset per side, at the top
        if far:
            with b.far(): b.block(x,y,z,w,h,d,c,l,lean=lean)
        if b.cur is b.k and min(size)<.15 and not b.det:
            with b.detail():return b.block(x,y,z,w,h,d,c,l,bev,lean=lean,rough=rough)
        def make(soft):
            v,n=templates[soft]
            t=v*(size*.5)
            t[...,(0,2)]-=v[...,(0,2)]*(v[...,1:2]+1)*lean*.5
            if soft:
                k=min(bev,min(size)*.32)
                t-=(v-n)*k
                if rough:
                    t+=jitter[((v+1)@[2,1,.5]).astype(int)]
            b.tri(t+p,n,None,l,c)
            o=b.batch()['s'][-1]
            if soft:
                m=o['u2'].copy();m[12:,:,0]+=.25;o['u2']=m
            return o
        o=make(0)
        if not far and b.cur is b.k and min(size)>=.15:
            b.distant.append((np.prod(size)**.33*max(size)**.2,o.copy()))
        if bev and b.cur is b.k:
            jitter=b.u(-1,1,(8,3))*min(rough,bev*.6)
            alt=make(1);b.batch()['s'].pop()
            b.upgrades.append((bev*(1+min(sum(size),4)*.11)*b.u(.93,1.07),o,alt))
    def beam(b,a,e,r,c=wood,l=W,far=False,bev=.026):
        a=np.array(a);e=np.array(e);v=e-a
        ang=math.degrees(math.atan2(v[0],v[2]))
        with b.at((a+e)/2,(-math.degrees(math.atan2(v[1],math.hypot(*v[::2]))),ang,0)):
            b.block(0,0,0,r,r,np.linalg.norm(v),c,l,bev,far)
    def plane(b,pts,c,l=P,em=0,rev=False):
        if rev:pts=pts[::-1]
        b.tri([[pts[0],pts[i-1],pts[i]] for i in range(2,len(pts))],None,None,l,c,emit=em)
    def panel(b,x,y,z,w,h,c,l=P,em=0):
        b.plane([(x+u*w/2,y+v*h/2,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],c,l,em)
    def stone(b,x,y,z,w,h,d,c=bone,s=.067):
        with b.at((x,y,z),(b.u(-2,2),b.u(-3,3),b.u(-2,2))):
            b.block(0,0,0,w,h,d,tint(c,b.u(.77,1.09)),R,s,rough=s*.55)
    def turn(b,x,y,z,prof,c,l='rooftile',n=10,em=0):
        b.lathe(prof,l,c,n,(x,y,z),emit=em,us=1 if n<=12 else None)
    def shaft(b,x,y,z,r,h,c=wood,l=W,n=8):
        with b.detail() if r<.075 else nullcontext():b.cyl((x,y,z),(x,y+h,z),r,layer=l,tint=c,n=n)

def lamp(b,x,y,z,hook=True,k=1):
    with b.at((x,y,z),k=k):
        b.mark('warm',(0,0,0))
        if hook:
            b.block(0,.59,-.33,.14,.16,.93,wood,W,.028)
            b.beam((0,.24,-.63),(0,.59,-.2),.1,wood)
        b.shaft(0,.26,0,.024,.37,iron,I)
        b.turn(0,0,0,[(.095,-.24),(.175,-.135),(.15,.15),(.09,.23)],'ffb053','paint',8,1.4)
        for s in sides:
            b.turn(0,0,0,[(.185,.14*s),(.19,.18*s),(.09,.26*s),(.04,.32*s)],iron,I,8)
            b.turn(0,.165*s,0,[(.198,-.018),(.198,.018)],brass,I,8)
        with b.detail():
            for a in np.arange(6)*pi/3:
                b.beam((.18*sin(a),-.16,.18*cos(a)),(.156*sin(a),.16,.156*cos(a)),.025,iron,I)

def jar(b,x,y,z,k=1,c=hide,handles=False):
    with b.at((x,y,z),k=k):
        if b.seed==517:
            with b.far():b.turn(0,0,0,[(.18,0),(.346,.54),(.177,.911)],c,n=7)
        b.turn(0,0,0,[(.195,0),(.235,.045),(.346,.42),(.337,.59),(.29,.68),(.152,.81),(.155,.89),(.19,.9),(.19,.958),(.124,.965)],c,n=11)
        b.turn(0,0,0,[(.127,.94),(.127,.968)],'291e20',n=11)
        b.turn(0,0,0,[(.349,.49),(.353,.52),(.344,.55)],tint(c,1.4),n=11)
        if handles:
            with b.detail():
                for s in sides:
                    b.loft([((s*a,h,0),.04,.04) for a,h in ((.29,.58),(.4,.69),(.36,.79),(.14,.84))],'rooftile',c,6)

def archpt(t,r,h):
    a=pi*t/2
    return (r*sin(a),h*(cos(a)**1.35))
def arch(b,r,h,y,width,z,d,c=bone,n=10,tile=False):
    # voussoirs with a slightly proud dropped key
    for i in range(n):
        a=-1+2*i/n;g=a+2/n;key=i==n//2 and n%2
        outer=width*(1.26 if key else b.u(.96,1.05))
        def band(u,v,depth,mid,col,layer):
            q=[archpt(t,r+k,h+k) for t,k in ((a+.003,u),(g-.003,u),(g-.003,v),(a+.003,v))]
            with b.at((0,y,mid)):b.extr(q,depth,layer,col)
        band(-.04 if key else 0,outer,d+b.u(-.02,.02)+.055*key,z,tint(c,b.u(.79,1.07)),R)
        if tile and (i+b.seed)%5 not in (0,3):
            with b.detail():band(.06,width-.047,.064,z+d*.5+.022,blue,'tile')

def door(b,lit=1):
    # inside face of the porch; the leaf rises from the top of the sill
    b.block(0,1.24,-.42,1.5,2.52,.17,shade)
    for i in range(8):
        b.block((i-3.5)*.17,1.285,-.324,.165,2.27,.095,tint(wood,b.u(.61,.95)),W,.014)
    for s in sides:
        for j in range(5):
            b.stone(s*.868,.196+j*.39,-.078,.36,.391,.84,('cda67c',bone,'bb906c')[b.seed%3],.066)
        tiles=[j for j in (0,1,2,3) if (b.seed+j*3+2*s)%7<3]
        for j in tiles:
            b.block(s*.86,.196+j*.39,.349,.195,.32,.052,blue,'tile',.015)
        for y in (.47,1.57,1.93):
            b.block(.39*s,y,-.256,.58,.09,.064,iron,I,.012)
            with b.detail():
                for x in (.16,.39,.6):b.block(x*s,y,-.212,.047,.049,.036,brass,I)
        with b.detail():
            for a in sides:
                for t in sides:
                    if b.seed%3==1:
                        b.beam((.34*s,.99+.38*t,-.259),(.34*s+.217*a,.99,-.259),.055,cedar)
                    elif b.seed%3==2:
                        b.block(.34*s+.212*a,.99+.216*t,-.259,.062,.469,.065,cedar)
                    elif a==t:
                        b.beam((.34*s-.244*t,.594,-.258),(.34*s+.244*t,1.385,-.258),.059,cedar)
            b.block(.34*s,.99,-.216,.13,.19,.065,iron,I)
    b.block(0,1.25,-.257,.07,2.19,.068,cedar,W,.018)
    # solid tympanum and stepped arched surround
    b.block(0,2.44,-.165,1.46,.42,.33,wood,W,.035)
    arch(b,.69,.65,1.95,.31,-.042,.74,('cda67c',bone,'bb906c')[b.seed%3],11,True)
    for s in sides:
        b.block(.88*s,1.915,.01,.47,.14,.84,ash,R,.04)
        for i in range(3):
            with b.at((s*(.14+i*.185),2.328-i*.076,.013),(0,0,45)):
                b.block(0,0,0,.107,.107,.04,end,W,.015)
    b.stone(0,.033,.07,1.82,.24,1.14,ash)
    b.stone(-.14,-.057,.786,1.44,.21,.59,bone)
    b.colbox((0,.036,.1),(1.78,.23,1.06))
    if lit:lamp(b,lit*1.22,2.03,.56)
    with b.far():
        b.block(0,1.25,.03,2.01,2.5,.46,ash,P)
        b.panel(0,1.16,.27,1.39,2.32,shade,W)
        b.panel(0,2.379,.278,1.187,.271,shade,W)
        b.block(0,2.53,.04,1.49,.44,.39,bone,P)

def screen(b,w,h,z):
    # diagonal half-lapped cedar strips clipped to the panel
    with b.detail():
        for s in sides:
            for t in np.arange(-w/2-h/2+.18,w/2+h/2,.32):
                a=max(-w/2,t-h/2);e=min(w/2,t+h/2)
                if e-a>.045:b.beam((a,h*.5+s*(a-t),z),(e,h*.5+s*(e-t),z),.046,cedar)
def window(b,w,h,style):
    b.panel(0,h/2,-.321,w+.015,h+.015,'f18a3e','paint',.80)
    for s in sides:
        b.block(s*(w/2-.05),h/2,-.257,.115,h,.146,wood,W,.019)
    b.block(0,h-.025,-.196,w,.14,.28,wood,W,.02)
    b.block(0,h/2,-.231,.069,h,.085,wood,W,.014)
    b.block(0,h*.61,-.222,w,.064,.083,wood,W,.013)
    b.stone(0,-.032,-.023,w+.39,.18,.86,ash,.047)
    with b.far():
        b.panel(0,h/2,.06,w+.22,h+.26,shade,W)
        b.panel(0,h/2,.069,w*.74,h*.82,'f18a3e','paint',.80)
        b.panel(0,h/2,.078,.088,h*.821,wood,W)
    if style=='bay':
        # box oriel behind a screen; consoles below, returned cheeks
        for s in sides:
            x=s*(w/2+.048)
            b.block(x,h/2,.19,.155,h+.1,.67,wood,W,.026,True)
            b.block(x,h/2,.556,.127,h+.24,.13,cedar,W,.021)
            b.beam((x,-.64,-.092),(x,-.125,.54),.17,wood)
            for y in (.06,h-.06,h*.4):
                b.block(x,y,.545,.21,.1,.175,end,W,.02)
        for y in (-.088,h+.094):
            b.block(0,y,.265,w+.57,.174,.98,wood,W,.034,True)
            b.block(0,y,.75,w+.61,.07,.06,end,W,.014)
        screen(b,w,h,.485)
        b.block(0,h*.4,.513,w,.095,.12,wood,W,.017)
        b.colbox((0,h*.46,.23),(w+.31,h+.25,.73))
    elif style=='arch':
        rise=w*.51
        arch(b,w/2,rise,h-rise,.19,-.067,.52,bone,7)
        for s in sides:
            b.block((w/2+.081)*s,(h-rise)*.5,-.03,.172,h-rise,.39,bone,P,.029)
            with b.at((0,0,-.078)):
                b.extr([(s*w*.5,h-rise),(s*w*.5,h),(0,h),(s*w*.35,h-rise*.44)],.38,P,mud)
    else:
        b.block(0,h+.047,-.02,w+.47,.2,.6,wood,W,.035,True)
        if style=='grate':screen(b,w,h,-.045)
        if style=='shutter':
            for i in range(3):
                b.block(-w*.5-.106-i*.152,h*.49,.136,.148,h*.94,.118,tint(cedar,1-i*.15),W,.02)
            for y in (.19,h-.21): b.block(-w*.5-.246,y,.2,.5,.085,.07,iron,I)

def chimney(b,x,y,z,k=1):
    with b.at((x,y,z),k=k):
        b.block(0,.79,0,1.03,2.04,.99,clay,P,.13,True,True,.18,.052)
        for j in range(4):
            with b.at(r=(0,j*90,0)):
                for i in range(2):b.stone(.19-i*.39,1.81,.27,.39,.24,.28,ash,.043)
                b.block(.268,2.08,.268,.19,.44,.19,ash,R,.042)
        b.block(0,2,0,.52,.5,.52,iron,'ash',.05,True)
        b.block(0,2.32,0,.97,.21,.98,ash,R,.063,True,True)
        b.block(0,2.455,0,.71,.1,.72,shade,'ash',.035)


def edge(b,length,c,rail,rafters):
    n=max(2,round(length/1.13))
    for i in range(n):
        x=(i+.5-n/2)*length/n
        sag=.11*(2*x/length)**2-.07
        if rafters:
            with b.at((x,-.42+sag,b.u(-.033,.073)),(b.u(-4,6),b.u(-4,4),b.u(-6,6))):
                b.block(0,0,0,.228,.265,1.14,tint(wood,b.u(.6,1)),W,.039)
                b.block(0,0,.57,.162,.174,.03,cedar,W,.009)
        with b.at((x,.003+sag,0),(0,0,-9*x/length)):
            b.block(0,0,0,length/n+.014,.188,.68,tint(bone,b.u(.82,1.07)),R,.052,rough=.024)
            if rail:
                h=rail+b.u(-.086,.072)
                b.block(0,h*.5,-.06,length/n+.036,h,.475,c,P,.103,lean=.044,rough=.046)
                b.block(0,h,-.06,length/n+.014,.165,.505,tint(c,1.07),P,.05,rough=.028)
    if rail:
        b.colbox((0,rail*.5,-.06),(length,rail,.43))
        with b.far():b.block(0,rail*.5,-.06,length,rail+.04,.46,c,P)

def scars(b,x,y,amt,c,lean):
    # a broken edge of lime wash over sun-baked brick
    with b.detail():
        for j in range(amt):
            for i in range(amt-j):
                u=x+(i-.5*(amt-1-j))*.365;v=y+.166*j
                with b.at((u,v,-v*lean-.046),(0,0,b.u(-3,3))):
                    b.block(0,0,0,b.u(.31,.365),.155,.153,tint(c,b.u(.49,.84)),'bricks',.025,rough=.011)

def vents(b,x,y,z,w):
    with b.at((x,y,z)):
        b.block(0,.383,-.044,w+.39,.154,.434,wood,W,.036)
        b.block(0,-.36,-.022,w+.24,.14,.386,ash,R,.042)
        for i in range(3):
            u=(i-1)*w*.342
            b.block(u,.006,-.026,w*.207,.575,.181,shade,'ash',.04)
            b.block(u,.106,.051,w*.245,.056,.079,cedar,W,.009)
def face(b,L,H,c,ops,base,rail,lean,rafters,rich):
    half=L*.5; width=half-.29-H*lean
    # outer wall runs from z=0 inwards. The inside of each cut is solid.
    def fill(a,e,v,t):
        if e-a<.001 or t-v<.001:return
        # Subdivide to let baked light and earth tones follow the facade.
        cuts=[a]+[x for x in xcuts if a+.01<x<e-.01]+[e]
        for l,r in zip(cuts,cuts[1:]):
            b.plane([(x,y,-lean*y) for x,y in ((l,v),(r,v),(r,t),(l,t))],c)
    holes=[]
    for x,s,w,h,kind in ops:
        holes.append((x-w/2,x+w/2,s,s+h))
        rim=[(u,v,-lean*v) for u,v in ((x-w/2,s),(x+w/2,s),(x+w/2,s+h),(x-w/2,s+h))]
        for p,r in zip(rim,rim[1:]+rim[:1]):
            b.plane([p,r,(r[0],r[1],-.61),(p[0],p[1],-.61)],tint(c,.74))
        with b.at((x,s,-s*lean)):
            if kind in ('door','left','off'):door(b,{'door':1,'left':-1,'off':0}[kind])
            elif kind=='upper':
                b.block(0,h/2,-.31,w+.08,h+.04,.23,wood,W,.04)
                for j in range(6):b.block((j-2.5)*w/6,h/2,-.191,w/6-.011,h,.071,tint(cedar,.53+.2*(j%2)),W,.014)
                for j in (.32,1.41,1.84):b.block(0,j,-.142,w,.11,.09,iron,I,.014)
                for a in sides:
                    b.block((w/2+.082)*a,h*.5,.034,.194,h,.27,wood,W,.027)
                    for j in (0,1):b.stone((w/2+.107)*a,.176+j*.341,.061,.32,.35,.423,ash)
                b.block(.316,1.084,-.116,.137,.224,.134,brass,I,.029)
                b.block(0,h,-.045,w+.33,.26,.61,cedar,W,.04)
                b.stone(0,.01,.057,w+.23,.16,.71,bone)
                with b.far():b.panel(0,h/2,.02,w,h,wood,W)
            else:window(b,w,h,kind)
    step=2.46 if b.seed==211 else 1.65
    xcuts=sorted(set([x for h in holes for x in h[:2]]+list(np.arange(-width+step,width-.26,step))))
    levels=sorted(set([0,H]+[t for hole in holes for t in hole[2:]]+list(np.arange(.67,H-.23,step))))
    for v,t in zip(levels,levels[1:]):
        x=-width
        for a,e,y,k in sorted(holes):
            if y<=v and k>=t:
                assert a>=x-1e-5 and e<=width+.001,(L,width,a,e)
                fill(x,a,v,t);x=e
        fill(x,width,v,t)
    for s in sides:
        # vertical returns meet the next battered face at a 45 degree arris
        def pt(x,y,z):return (s*x,y,z)
        a=half;h=H*lean
        v=[pt(x,y,z) for y,j in ((0,0),(H,h)) for x,z in
           ((width,-j),(a-j-.17,-j),(a-j,-j-.17),(a-j,-.72),(width,-.72))]
        for j in range(2):
            for y,t in zip(levels,levels[1:]):
                def q(k,Y):
                    return np.array(v[k])*(1-Y/H)+np.array(v[k+5])*(Y/H)
                b.plane([q(j,y),q(j+1,y),q(j+1,t),q(j,t)],c,rev=s<0)
    # baked-in washes of salt and rain channels on the battered face
    with b.detail():
        for i in range(max(2,int(L*1.1))):
            x=b.u(-width,width);y=H-.32
            stop=max([k for a,e,j,k in holes if a-.24<x<e+.24]+[.12])
            for _ in range(3):
                t=min(y-stop,b.u(.45,H*.47))
                if t<.16:continue
                u=x+b.u(-.095,.095);w=b.u(.036,.158)
                pts=[(u-w,y),(u-w*.69,y-.44*t),(u-.032,y-t),(u+w*.34,y-.33*t),(u+w*.67,y)]
                b.plane([(i,j,.006-j*lean) for i,j in pts],tint(c,b.u(.68,.89)))
    if base:
        for j in range(2):
            n=round(L/(1.05 if j else 1.26))
            for i in range(n):
                u=L/n;x=(i+.5-n/2)*u
                if any(a-.09<x+u/2 and x-u/2<e+.09 and y==0 for a,e,y,k in holes):continue
                b.stone(x,.033+j*.336,-.095,u-.008,.36,.574-j*.125,ash if j==0 else 'b08361',.072)
        for i in range(3 if rich else 1):
            x=b.u(-width,width)
            if any(a-.64<x<e+.64 and y==0 for a,e,y,k in holes):continue
            b.rock((x,-.063,.094),(b.u(.41,.87),.225,.36),'lightearth','a17c5b',1,smooth=True)
            for j in range(3):
                with b.detail():b.rock((x+b.u(-.44,.44),.027,b.u(.25,.47)),(.127,.078,.106),R,ash,1)
    for j in range(5 if base and rich else 3):
        d=.34+j*.314 if base else H-.42-j*.27
        x=half-d*lean
        b.stone(x-.23,d,-d*lean-.174,.665 if j%2 else .52,.33 if base else .27,.492 if j%2 else .65,tint(c,.79),.063)
    if not ops and L>2.55:
        vents(b,.07,H*.536,-lean*H*.536,min(L*.438,1.633))
    if rich:
        for s in sides:
            y=.58 if base else .33
            if any(a-.64<s*(width-.53)<e+.64 and v<y+.5 for a,e,v,k in holes):continue
            scars(b,s*(width-.53),y,3 if s>0 else 2,c,lean)
    with b.at((0,H,-lean*H)):edge(b,L-2*lean*H,c,rail,rafters)

def room(b,x,y,z,w,d,h,c,front=(),right=(),back=(),left=(),rail=.54,rafters=True,rich=True):
    base=y==0
    lean=min(.046,.31/h)
    a=h*lean
    with b.at((x,y,z)):
        if base:
            b.block(0,-.77,0,w+.08,1.57,d+.08,ash,'rubble',.08,True,True)
        with b.far():b.block(0,h/2,0,w,h,d,c,P,lean=a)
        for i in range(2):
            b.colbox((0,(i+.5)*h/2,0),(w-(i+.4)*a,h*.5,d-(i+.4)*a))
        b.block(0,h-.222,0,w-2*a+.46,.407,d-2*a+.46,tint(c,.82),P,.113,True,True,rough=.05)
        b.block(0,h-.045,0,w-2*a,.15,d-2*a,ash,'lightearth',.03)
        for i,ops in enumerate((front,right,back,left)):
            with b.at(r=(0,90*i,0)):
                with b.at((0,0,(w if i%2 else d)*.5)):
                    face(b,d if i%2 else w,h,c,ops,base,rail,lean,rafters,rich)
def D(x=0,kind='door'):return (x,0,1.46,2.64,kind)
def V(x,s=1.24,style='arch',w=.86,h=1.21):return (x,s,w,h,style)

def out(b,name):
    # Explicit soft edges, including on the detail mesh.
    b.solids.clear()
    cap=9000 if name.endswith(('04','gate_sand')) else 24000 if name.endswith(('02','03')) else 20000
    raw=count(b.k)+count(b.detv)
    for _,old,new in sorted(b.upgrades,key=lambda q:-q[0])[:max(0,(cap-raw-(1420 if cap==9000 else 0))//32)]:old.update(new)
    for _,d in sorted(b.distant,key=lambda q:-q[0]):
        if count(b.farv)+len(d['p'])>1420:continue
        b.farv.setdefault('s',[]).append({k:v.copy() for k,v in d.items()})
    near=count(b.k)+count(b.detv)
    p=np.concatenate([d['p'] for data in (b.k,b.detv) for d in data['s']]).reshape(-1,3)
    print('CHECK',name,raw,near,count(b.farv),len(b.col),p.min(0).round(3),p.max(0).round(3),b.anchor,flush=True)
    assert 700<=count(b.farv)<=1500 and near<=cap
    b.even();b.save(name,1.55,16)

def shop():
    b=Salt(25)
    room(b,0,0,0,6.58,6.33,6.89,mud,
         [D(.93),V(-1.44,1.14,'grate',1.68),V(-1.27,4.03,'bay',1.63,1.74),V(1.55,4.39)],
         [V(-.71,4.24,'shutter'),(1.912,3.58,1.18,2.19,'upper')],[V(-1.3,1.51),V(.46,4.16,'grate')],[V(.54,1.32)])
    chimney(b,1.94,6.83,-1.89)
    for j in range(3):
        b.stone(4.047,.17+j*.335,-3.286,1.478,.343,.419,ash)
    yardwall(b,4.021,-3.231,1.46,4.181)
    # The landing parapet returns along the outside of the stair
    b.block(4.682,3.942,-2.58,.218,.841,1.287,clay,P,.067,True,True)
    with b.at((-3.16,0,-.732),(0,-90,0)):vents(b,-.7,4.764,-.008,1.37)
    tower(b,-1.38,6.82,-1.22,2.59,5.18)
    awning(b,-1.58,3.02,3.01,3.26,2.23,2.46,0,hide)
    counter(b,-1.57,0,4.51,2.83)
    stair(b,4.03,3.4,1.39,3.63,5.37,13)
    b.block(4.03,1.735,-2.63,1.55,3.72,1.43,clay,P,.094,True,True)
    awning(b,1.26,9.38,.22,2.86,2.42,8.68,6.9,flax)
    jar(b,2.48,0,3.62,1.19,clay,True)
    jar(b,2.81,0,4.19,.61,ash)
    out(b,'hm_sand_01')





def tower(b,x,y,z,w,h,c=lime):
    with b.at((x,y,z)):
        neck=h*.48
        b.block(0,neck*.5-.13,0,w,neck+.45,w,c,P,.15,True,True,.128,.046)
        b.block(0,neck-.15,0,w-.04,.29,w-.04,ash,R,.068,True)
        b.block(0,(neck+h)*.5,0,w-.49,h-neck,w-.49,shade,W,.027,True,True)
        for i in range(4):
            with b.at(r=(0,i*90,0)):
                z=w/2-.171
                b.block(z,(neck+h)/2,z,.39,h-neck+.1,.39,c,P,.073,True)
                b.block(0,(neck+h)/2,z,.173,h-neck+.05,.31,bone,P,.04)
                for j in range(5):
                    with b.at((0,neck+.22+(h-neck-.4)*j/5,z-.087),(27,0,0)):
                        b.block(0,0,0,w-.51,.156,.437,tint(cedar,.84+.042*j),W,.018)
                with b.far():
                    for j in range(3):b.panel(0,neck+.41+j*(h-neck-.66)*.333,z+.074,w-.5,.139,cedar,W)
                for j in sides:
                    b.block(j*w*.318,h-.272,z,.147,.21,.885,wood,W,.035)
                    b.block(j*z,h+.27,z,.37,b.u(.66,.96),.37,c,P,.08,lean=.052)
        b.block(0,h,0,w+.34,.35,w+.34,ash,R,.088,True,True,rough=.04)
        b.block(0,h+.19,0,w+.14,.19,w+.14,bone,P,.054,True)

def awning(b,x,y,z,w,d,end_y,floor,c,back=True):
    # Two spars. Cut panels sag across the span and down the slope.
    with b.at((x,0,z)):
        dz=d-.13
        for j,H in enumerate((y,end_y)):
            b.block(0,H-.04,j*dz,w+.25,.144,.157,wood,W,.024,True)
            if not back and j==0:continue
            for s in sides:
                X=s*(w/2-.108)
                start=floor-(.08 if floor else 1.5)
                b.block(X,(start+H)/2,j*dz,.153,H-start+.22,.166,wood,W,.023,True,True)
                b.beam((X,H-.57,j*dz),(X-s*.497,H-.06,j*dz),.105,wood)
                for t in range(3): b.block(X,H-.255+t*.063,j*dz,.185,.052,.193,flax,'leather',.009)
        n=max(5,int(w*2));m=4
        def pt(i,j):
            u=i/n;t=j/m
            edge=sin(u*pi)
            return ((u-.5)*w,y*(1-t)+end_y*t+.062-.43*sin(t*pi)*(.7+.3*edge)+.063*cos(u*pi*6+.4)*sin(t*pi),d*t)
        top=[];rim=[]
        def pair(q,a):a.extend([[q[0],q[1],q[2]],[q[0],q[2],q[3]]])
        for i in range(n):
            for j in range(m):
                a,e,f,g=pt(i,j),pt(i,j+1),pt(i+1,j+1),pt(i+1,j)
                pair([a,e,f,g],top)
                for p,r,ok in ((a,e,i==0),(e,f,j==m-1),(f,g,i==n-1),(g,a,j==0)):
                    if ok:pair([r,p,np.array(p)-[0,.048,0],np.array(r)-[0,.048,0]],rim)
                if (i==1 and j==2) or (i==n-2 and j==1):
                    with b.detail():
                        T=np.array([a,e,f,g])
                        patch=T*.86+.14*T.mean(0)+[0,.014,0]
                        b.plane(patch,tint(c,1.38),F)
                        for t in (.19,.49,.79):
                            p=t*patch[0]+(1-t)*patch[1]
                            b.block(*p,.089,.025,.025,wood,'leather')
            with b.at(((i+.5-n/2)*w/n,end_y-.043,d-.02),(b.u(-18,10),0,b.u(-4,4))):
                h=b.u(.143,.35)
                with b.detail():b.extr([(-.5*w/n,.09),(.5*w/n,.09),(.455*w/n,-h*.75),(.14*w/n,-h),(-.48*w/n,-h*.88)],.064,F,tint(c,b.u(.8,1.03)))
        b.tri(top,None,None,F,c)
        b.tri(np.array(top)[:,::-1]-[0,.048,0],None,None,F,tint(c,.73))
        b.tri(rim,None,None,F,c)
        with b.far():
            b.tri(top,None,None,F,c)
            b.tri(np.array(top)[:,::-1]-[0,.044,0],None,None,F,c)
        with b.at((0,(y+end_y)*.5-.214,d*.5),(math.degrees(math.atan2(y-end_y,d)),0,0)):
            b.colbox((0,0,0),(w,.134,math.hypot(d,y-end_y)))

def counter(b,x,y,z,w):
    with b.at((x,y,z)):
        b.block(0,.405,0,w,.97,.797,wood,W,.046,True,True)
        for i in range(10):
            b.block((i-4.5)*w*.1,.422,.409,w*.098,.806,.08,tint(cedar,b.u(.6,1.1)),W,.02)
        for y in (.083,.83):b.block(0,y,.42,w+.09,.106,.167,wood,W,.027)
        b.block(0,.92,0,w+.185,.14,.949,end,W,.035,True)
        for i in range(3):
            X=(i-1)*w*.314
            with b.far():b.turn(X,.985,0,[(.21,0),(.335,.249),(.054,.367)],(bone,clay,'837347')[i],n=7)
            b.turn(X,.985,0,[(.21,0),(.335,.169),(.34,.247),(.295,.25)],ash if i==0 else hide,n=10)
            b.turn(X,1.2,0,[(.309,0),(.199,.09),(.04,.169)],(bone,'9e643b','837347')[i],'gravel',9)
            with b.detail():
                for _ in range(6):
                    a=b.u(0,6.28)
                    b.rock((X+.177*cos(a),1.292,.179*sin(a)),(.07,.062,.08),R,(lime,clay,'857348')[i],1)
def stair(b,x,z,w,h,d,n):
    for i in range(n):
        top=h*(i+1)/n;Z=z-d*(i+.5)/n
        b.block(x,(top-1.5)/2-.05,Z,w,top+1.4,d/n+.01,clay,P,.038)
        b.colbox((x,(top-1.5)/2,Z),(w,top+1.5,d/n))
        b.stone(x,top-.08,Z,w+.076,.16,d/n+.078,bone,.042)
        with b.far():b.block(x,top*.5-.14,Z,w,top+.27,d/n+.03,mud,P)
    for i in (0,n//2,n-1):
        b.block(x+w/2-.103,h*(i+1)/n+.352,z-d*(i+.5)/n,.142,.99,.15,wood,W,.024)
    b.beam((x+w/2-.103,.81,z),(x+w/2-.103,h+.81,z-d),.151,cedar,far=True)





def finial(b,x,y,z,s=1):
    with b.at((x,y,z),k=s):
        b.turn(0,0,0,[(.33,0),(.33,.16),(.17,.26),(.086,.5),(.179,.65),(.12,.76),(.034,1.33)],'80563d',I,10)
        b.turn(0,0,0,[(.208,.24),(.215,.3),(.133,.346)],brass,I)
        with b.far():b.shaft(0,0,0,.118,1.29,cedar,I,5)

def dome(b,x,y,z,r,c=lime,tall=1,flutes=8):
    with b.at((x,y,z),k=(r,r*tall,r)):
        prof=[(1.04,-.11),(1.04,.16),(.984,.24),(.981,.354),(.91,.611),(.78,.83),(.56,1.052),(.29,1.206),(.081,1.295)]
        b.turn(0,0,0,prof,c,P,24)
        b.turn(0,0,0,[(1.04,.134),(1.083,.178),(1.077,.226),(.991,.251)],ash,R,24)
        for j in range(flutes):
            with b.at(r=(0,j*360/flutes,0)):
                b.loft([((0,v,u-.014),.046,.041) for u,v in prof[2:]],P,tint(c,1.12),6)
        b.colbox((0,.258,0),(1.782,.69,1.782));b.colbox((0,.836,0),(1.146,.522,1.146))
        with b.far():b.turn(0,0,0,[prof[i] for i in (0,3,5,7,8)],c,P,10)
    finial(b,x,y+1.245*r*tall,z,min(r*.65,1.41))

def bench(b,x,z,w=1.64,work=False):
    with b.at((x,0,z)):
        h=.88 if work else .47
        for s in sides:
            b.block(s*(w/2-.21),h/2-.1,0,.21,h+.16,.495,wood,W,.041)
            b.beam((s*(w/2-.21),.13,0),(s*.136,h-.055,0),.105,cedar)
        for s in sides:b.block(0,h-.055,.157*s,w,.127,.31,cedar,W,.034,rough=.013)
        b.colbox((0,h/2,0),(w,h,.6))
        with b.far():b.block(0,h*.5,0,w,h,.53,wood,W)
        if work:
            for i in range(3):
                b.block(.34,.957+.113*i,0,.96,.116,.33,tint(end,1-.16*i),W,.023)
            b.beam((-.62,h+.036,.233),(-.37,h+.039,-.19),.082,end)
            with b.at((-.39,h+.113,-.139),(0,-28,0)):b.block(0,0,0,.365,.201,.15,iron,I,.021)
        else:jar(b,.452,h,0,.414,ash,True)
def logs(b,x,z,w=1.84):
    with b.at((x,0,z)):
        for s in sides:b.block(0,.094,s*.38,w+.24,.189,.215,wood,W,.026)
        for j in range(4):
            for i in range(6-j):
                X=(i-(5-j)*.5)*w/6;y=.28+j*.253;d=b.u(.47,.648)
                b.cyl((X,y,-.6),(X,y,d),.146,layer='bark',tint=wood,n=7)
                with b.detail():b.cyl((X,y,d-.012),(X,y,d+.011),.114,layer=W,tint=tint(end,b.u(.68,1.1)),n=7)
        b.colbox((0,.586,0),(w,1.172,1.2))
        with b.far():b.block(0,.56,0,w,1.12,1.18,cedar,W,lean=.36)
def balcony(b,x,y,z,w,d):
    with b.at((x,y,z)):
        b.block(0,-.112,d/2-.11,w,.231,d+.25,wood,W,.047,True,True)
        for j in range(4):
            X=(j-1.5)*(w-.43)/3
            b.block(X,-.285,d*.4,.194,.208,d*1.2+.46,cedar,W,.03)
            b.beam((X,-1.32,-.221),(X,-.28,d*.88),.194,wood,far=True)
        for s in sides:
            for Z in (.055,d-.108):
                b.block((w/2-.12)*s,.367,Z,.172,1.12,.17,wood,W,.034)
            b.block((w/2-.12)*s,.78,d/2,.189,.174,d+.13,cedar,W,.032)
        for Y in (.131,.79):b.block(0,Y,d-.11,w+.13,.155,.18,cedar,W,.022,True)
        b.colbox((0,.41,d-.11),(w,.836,.179))
        with b.at((0,.174,d-.11)):screen(b,w-.21,.55,0)

def slender():
    b=Salt(59)
    room(b,0,0,-.46,5.38,5.56,7.38,'b67b55',
         [D(-.39),V(-.77,4.49,'grate',1.34,1.66)],[V(-.76,1.39),V(1,4.91)],
         [V(.38,3.1,'shutter')],[V(-.63,2.46,'bay',1.31,1.61)],.36)
    balcony(b,-.31,3.69,2.117,4.12,1.51)
    awning(b,-.31,6.72,2.046,4.18,1.58,6.12,3.67,flax,False)
    room(b,.406,7.34,-.857,3.714,3.95,3.52,bone,[V(.266,.66,'bay',1.48,1.76)],left=[V(.51,.947,'grate')],rail=.27,rich=False)
    dome(b,.48,10.88,-.86,1.61,'a96143',1.19,9)
    with b.at((.398,7.34,-2.774),(0,180,0)):vents(b,0,1.213,0,1.53)
    chimney(b,-1.82,7.35,-1.71,.78)
    jar(b,1.58,-.031,2.87,1.24,hide,True);jar(b,2.16,0,3.24,.74,ash)
    bench(b,-1.98,2.912,1.17)
    for s in sides:
        b.block(s*2.48,1.609,1.301,.797,4.17,1.21,clay,P,.112,True,True,.264)
    out(b,'hs_sand_a')

def row():
    b=Salt(324)
    room(b,-2.976,0,-.31,3.12,5.28,6.33,clay,
         [(-.033,0,1.133,2.16,'upper'),V(.104,3.42,'shutter')],left=[V(.4,1.62,'grate')],rail=.49,rich=False)
    room(b,0,0,-.066,3.346,5.174,9.47,'d7ad7c',
         [D(),V(.012,3.792,'bay',1.553,1.71),V(-.212,7.42,'arch',.736,1.086)],
         back=[V(0,5.49)],rail=.62,rich=False)
    room(b,2.954,0,-.504,3.18,4.77,7.593,'ac7859',
         [(.07,0,1.251,2.29,'upper'),V(-.303,3.82,'grate',1.09,1.577)],
         right=[V(.366,4.913,'shutter')],rail=.34,rich=False)
    for X in (-1.428,1.467):
        b.block(X,1.728,-2.807,.795,6.494,.765,ash,P,.111,True,True,.22,rough=.041)
    chimney(b,-3.34,6.31,-1.43,.834)
    awning(b,3.075,9.46,-1.476,2.36,2.777,8.988,7.57,hide)
    for x,z in ((-2.976,2.249),(2.954,1.79)):
        b.block(x,2.49,z+.36,2.53,.174,1.09,wood,W,.028,True,True)
        for s in sides:b.beam((x+.88*s,1.77,z-.041),(x+.88*s,2.457,z+.809),.155,cedar)
    jar(b,-1.857,-.03,2.938,.912,clay,True);bench(b,4.166,2.421,1.293)
    out(b,'hs_sand_c')

def little():
    b=Salt(42)
    room(b,0,0,.056,6.145,5.535,3.798,'c79164',
         [D(.197),V(1.932,1.46,'grate',.716,1.16)],[V(.12,1.19,'grate')],
         [V(.852,1.39)],[V(-.572,1.443)],rail=.392)
    room(b,-1.09,3.764,-.78,3.474,3.27,2.886,bone,[V(.03,.591,'bay',1.41,1.506)],
         back=[V(.24,.792,'grate')],rail=.344,rich=False)
    chimney(b,-2.096,6.642,-1.374,.854)
    awning(b,1.79,6.665,-1.83,1.751,3.661,5.953,3.798,hide)
    logs(b,-1.993,3.729)
    awning(b,-1.914,2.96,2.694,2.117,1.985,2.464,0,flax,False)
    bench(b,1.989,3.406,1.68)
    jar(b,2.71,0,4.003,.854,clay,True)
    out(b,'hm_sand_00')

def yardwall(b,x,z,w,h,rot=0):
    with b.at((x,0,z),(0,rot,0)):
        b.block(0,(h-1.5)*.5,0,w,h+1.5,.53,clay,P,.09,True,True,.077)
        n=max(1,round(w/.82))
        for j in range(n):
            X=(j+.5-n/2)*w/n
            b.stone(X,h,0,w/n,.194,.631,bone,.055)
            b.stone(X,.112,.102,w/n,.34,.55,ash)
def yard():
    b=Salt(233)
    room(b,-1.69,0,-.19,6.99,6.043,3.63,'ca9465',
         [D(1.23,'left'),V(-1.529,1.068,'bay',1.48,1.555)],
         [V(1.278,1.28,'grate')],[V(-1.02,1.29)],[V(-.563,1.132,'shutter')],.452)
    dome(b,-2.469,3.668,-.24,1.95,'dbb37d',.76,11)
    chimney(b,.437,3.592,-1.818)
    with b.at((.31,0,-3.093),(0,180,0)):vents(b,2.856,2.27,.023,1.268)
    yardwall(b,3.551,-2.928,3.78,1.67)
    yardwall(b,5.204,-.176,5.75,1.237,90)
    yardwall(b,4.538,2.69,1.957,.762)
    awning(b,3.527,3.353,-2.45,3.161,3.226,2.624,0,flax)
    logs(b,4.113,1.661)
    bench(b,3.63,-1.862,2.036,True)
    for i in range(3):jar(b,-4.33+.628*i,0,3.373+.187*sin(i*2),1.08-.193*i,(ash,clay,hide)[i],True)
    jar(b,.968,0,3.344,1.28,hide,True)
    out(b,'hs_sand_e')





def workshop():
    b=Salt(142)
    room(b,-1.413,0,-.642,5.266,6.321,4.79,'a96f50',
         [D(.65,'left'),V(-1.475,1.472,'grate',.831,1.54)],[V(.29,1.382,'shutter')],
         [V(-.46,1.146)],[V(.81,1.351,'grate')],.291)
    room(b,-1.697,4.768,-1.637,3.896,3.45,3.029,mud,[V(.35,.769,'bay',1.32,1.471)],
         right=[V(.12,.84)],rail=.437,rich=False)
    chimney(b,-2.898,7.724,-2.33,1.16)
    # lean-to for a potter; open across the right return
    yardwall(b,2.648,-3.364,3.65,3.341)
    awning(b,2.838,3.977,-3.201,3.137,5.996,2.873,0,flax)
    for s in sides:
        X=2.838+1.46*s
        b.block(X,.986,-.27,.21,4.992,.222,wood,W,.032,True,True)
        b.beam((X,3.75,-3.14),(X,2.635,2.62),.163,wood,far=True)
    bench(b,2.918,-2.69,2.31,True)
    with b.at((1.762,0,.269),(0,90,0)):bench(b,0,0,2.097,True)
    logs(b,-2.84,3.317)
    for i in range(3):jar(b,2.293+.68*i,0,2.437-.173*i,1.254-.194*i,(hide,clay,ash)[i],True)
    b.colbox((2.964,.479,2.283),(2.041,.957,.7))
    # open clay oven with a sooted hood
    b.turn(3.383,0,-.52,[(.81,-1.51),(.816,.604),(.777,1.27),(.62,1.643),(.29,1.89),(.24,2.098)],clay,'bricks',16)
    b.turn(3.383,0,-.52,[(.276,1.926),(.27,2.133),(.194,2.146)],shade,'ash',12)
    b.colbox((3.383,.201,-.52),(1.43,3.39,1.42))
    with b.at((3.383,0,.252)):
        b.block(0,.684,0,.784,.746,.169,iron,'ash',.072)
        arch(b,.367,.407,.818,.184,.025,.323,ash,7)
        for s in sides:b.stone(s*.443,.56,.012,.19,.54,.31,ash)
        b.stone(0,.341,.126,1.29,.172,.659,bone)
    with b.far():b.turn(3.383,0,-.52,[(.81,0),(.752,1.29),(.22,2.09)],clay,P,7)
    out(b,'hs_sand_b')

def baths():
    b=Salt(96)
    room(b,-1.847,0,-.447,5.207,5.991,5.355,'daab79',
         [D(.698,'left'),V(-1.491,1.587,'grate',.835,1.742)],
         [V(-1.303,2.43)],[V(.874,1.53)],[V(.42,1.646,'grate')],.366)
    room(b,2.31,0,-1.938,3.831,2.972,4.347,mud,
         [V(.418,1.63,'arch',1,1.58)],right=[V(.11,1.35,'grate')],rail=.276,rich=False)
    dome(b,-1.805,5.378,.053,2.176,'bd8054',1.062,12)
    dome(b,2.48,4.32,-1.906,1.52,bone,.97,8)
    tower(b,-3.17,5.29,-2.117,2.164,6.743,mud)
    # a deep loggia over a small plunge pool
    awning(b,2.652,4.116,-.459,3.738,3.892,3.442,0,'8d5038')
    b.block(2.617,-.596,1.587,3.268,1.816,3.315,ash,R,.117,True,True)
    b.block(2.617,.323,1.587,3.058,.112,3.097,'39494a','glassdark',.043,True)
    for i in range(4):
        with b.at((2.617,0,1.587),(0,90*i,0)):
            for j in range(4):b.stone((j-1.5)*.744,.414,1.487,.744,.379,.39,bone,.103)
            b.colbox((0,.379,1.487),(2.988,.401,.374))
            b.block(0,.344,1.487,3.05,.187,.32,ash,R,.036)
    # A spillway on the shaded return. Its lip and falling water clear the rim.
    with b.at((.662,0,1.681),(0,90,0)):
        b.block(0,1.019,.036,.739,1.664,.447,ash,R,.106,True,True,.041)
        b.stone(0,1.886,.097,.906,.215,.566,bone)
        for s in sides:
            b.block(.161*s,1.498,.498,.093,.213,1.08,cedar,R,.025)
        b.block(0,1.439,.507,.352,.156,1.102,bone,R,.047,True)
        b.loft([((0,1.546,.135),.091,.076),((0,1.546,1.019),.091,.066),
                ((0,1.478,1.141),.077,.055),((0,1.293,1.18),.057,.047),
                ((0,.349,1.212),.044,.046)],'glassdark','91a3a2',8)
        b.turn(0,.368,1.216,[(.117,0),(.183,.056),(.078,.092)],'849895','glassdark',8)
    jar(b,-3.529,0,3.162,1.237,clay,True);jar(b,-2.948,0,3.559,.783,ash)
    jar(b,.135,0,3.174,.958,hide,True)
    out(b,'hs_sand_d')

def arcade(b,x,y,z,span,n,h,rise,thick,deep):
    with b.at((x,y,z)):
        for j in range(n+1):
            X=(j-.5*n)*span
            b.block(X,(h-1.5)/2,0,thick,h+1.5,deep,mud,P,.092,True,True,.057)
            for i in range(3):b.stone(X,.135+i*.364,0,thick+.128-i*.044,.367,deep+.074,ash)
            b.block(X,h-.156,0,thick+.19,.237,deep+.169,ash,R,.044,True)
            b.block(X,h+.039,0,thick+.36,.165,deep+.251,bone,R,.038)
        for j in range(n):
            X=(j+.5-n/2)*span
            with b.at((X,h,0)):
                r=(span-thick)*.5
                arch(b,r,rise,0,thick*.54,0,deep,bone,13)
                # two halves of the bearing wall above each arch
                for s in sides:
                    for k in range(4):
                        a,e=[archpt(u/4,r+.093,rise+.1) for u in (k,k+1)]
                        if k==3:e=(r+thick*.5,.016)
                        q=[(s*a[0],a[1]),(s*e[0],e[1]),(s*e[0],rise+thick*.51),(s*a[0],rise+thick*.51)]
                        b.extr(q,deep-.143,P,mud)
                        with b.far():
                            b.extr(q,deep,P,bone)
                    b.colbox((s*(r-.225),rise*.812,0),(.473,rise*.408,deep))
    b.block(x,y+h+rise+thick*.51,z,n*span+thick+.394,.43,deep+.31,ash,R,.062,True,True)

def inn():
    b=Salt(211)
    room(b,0,0,-.746,14.263,9.465,6.321,mud,
         [D(0,'off'),V(-4.43,1.802,'grate',1.42,1.877),V(4.43,1.802,'grate',1.42,1.877)],
         [V(.28,2.314,'bay',1.444,1.91)],[V(2.8,2.544,'grate')],[V(-.684,2.063,'arch',1.1,1.62)],.511,rich=False)
    with b.at((0,0,-5.335),(0,180,0)):
        for x in (-5.384,-1.56,5.63):
            b.block(x,1.86,.078,1.091,6.729,.944,clay,P,.139,True,True,.279)
        vents(b,-3.417,3.393,.01,1.293)
    # three aisles, the central one kept clear
    arcade(b,0,0,6.893,4.353,3,3.292,1.989,.844,1.17)
    b.block(0,5.916,5.463,14.263,.543,3.95,clay,P,.117,True,True)
    with b.at((0,6.182,7.352)):edge(b,14.14,bone,.466,True)
    for s in sides:
        lamp(b,s*2.174,2.922,7.91,True,1.218)
        bench(b,s*4.27,4.59,3.08)
        jar(b,s*5.847,0,5.491,1.52,clay,True)
        jar(b,s*1.502,0,4.72,1.014,hide)
    room(b,-.813,6.26,-.439,8.123,7.763,4.316,bone,
         [V(-1.756,.84,'bay',1.911,2.116),V(1.756,.84,'bay',1.911,2.116)],
         rail=.351,rich=False)
    tower(b,5.063,6.21,-3.077,3.485,8.822,'b27955')
    dome(b,-.708,10.581,-.477,3.699,'ad6746',1.147,14)
    chimney(b,-6.043,6.24,1.149,1.478)
    out(b,'hm_sand_02')

def spring():
    # The eight mouths. An octagonal cistern underneath a vaulted shade.
    b=Salt(832)
    b.turn(0,0,0,[(2.573,-1.53),(2.573,.128),(2.42,.24)],ash,R,24)
    b.turn(0,0,0,[(2.226,.212),(2.224,.37),(2.123,.442)],bone,R,24)
    b.turn(0,0,0,[(1.553,.423),(1.545,.925)],'414d50','glassdark',24)
    for i in range(3):
        with b.at(r=(0,60*i,0)):b.colbox((0,-.576,0),(2.104,1.884,4.25))
    b.colbox((0,.754,0),(2.374,.707,2.374))
    for i in range(8):
        with b.at(r=(0,i*45,0)):b.colbox((0,.842,1.524),(1.27,.829,.476))
    with b.far():
        b.turn(0,0,0,[(2.56,-1.5),(2.55,.32),(1.79,.354),(1.77,1.17)],ash,R,12)
    for i in range(16):
        with b.at(r=(0,i*22.5,0)):
            for j in range(3):
                with b.at(r=(0,(j%2)*11.25,0)):
                    b.stone(0,.543+j*.239,1.569,.609,.252,.364,(ash,mud,bone)[j])
            b.stone(0,1.164,1.567,.621,.188,.545,bone)
            b.stone(0,.174,2.342,.906,.188,.454,ash,.037)
    b.turn(0,0,0,[(.696,.849),(.717,1.19),(.575,1.293),(.397,1.435),(.321,1.909),(.647,2.044),(.955,2.197),(.986,2.321),(.42,2.349),(.213,2.45),(.156,2.877),(.321,2.937),(.372,3.079),(.089,3.172)],bone,R,24)
    b.turn(0,0,0,[(.963,2.173),(1.019,2.242),(1.014,2.283)],'806047',I,24)
    with b.far():b.turn(0,0,0,[(.64,1.084),(.335,1.855),(.91,2.21),(.153,2.49),(.153,3.09)],bone,R,9)
    b.colbox((0,1.634,0),(1.053,1.473,1.053))
    for i in range(8):
        with b.at(r=(0,i*45,0)):
            b.block(0,2.25,1.011,.181,.169,.329,ash,R,.045)
            b.loft([((0,2.26,1.13),.053,.047),((0,2.206,1.204),.04,.04),
                    ((0,2.04,1.242),.032,.037),((0,.914,1.293),.024,.022)],'glassdark','769598',7)
            b.turn(0,.926,1.289,[(.084,0),(.123,.034),(.057,.057)],'8d9990','glassdark',9)
            with b.at((0,0,1.741),(0,0,45)):
                b.block(.649,.649,0,.171,.171,.086,blue,'tile',.026)
    for j in range(4):
        with b.at(r=(0,90*j,0)):
            b.block(-1.673,2.376,1.673,.369,4.524,.369,wood,W,.068,True,True,.042)
            b.block(-1.673,.641,1.673,.562,1.05,.562,ash,R,.081,True)
            for y in (1.162,1.33,3.182,4.043,4.264):
                b.block(-1.673,y,1.673,.466,.136,.466,cedar,W,.027)
            for s in sides:
                b.beam((s*1.666,3.203,1.673),(s*.518,4.35,1.673),.175,cedar,far=True)
                b.beam((s*1.666,3.733,1.673),(s*.943,4.32,1.673),.098,wood)
            b.block(0,4.46,1.673,4.252,.329,.327,wood,W,.059,True,True)
            b.block(0,4.666,1.673,3.771,.159,.444,end,W,.032)
            arch(b,1.452,.838,3.418,.212,1.679,.249,cedar,11)
            for s in sides:
                b.block(s*1.594,4.806,1.614,.304,.339,.289,wood,W,.046)
            b.beam((0,4.571,1.691),(0,5.331,.026),.148,wood,far=True)
    # curved copper petals with standing seams swept up to a single spire
    prof=[(2.733,4.751),(2.753,4.942),(2.327,5.01),(1.77,5.216),(1.103,5.749),(.482,6.377),(.247,6.685)]
    b.turn(0,0,0,prof,'965839',I,32)
    b.turn(0,0,0,[(2.714,4.698),(2.789,4.836),(2.786,4.923)],brass,I,32)
    with b.far():b.turn(0,0,0,prof[::2],hide,I,12)
    for j in range(16):
        with b.at(r=(0,22.5*j,0)):
            b.loft([((0,y+.011,r),.069,.055) for r,y in prof[1:]],I,brass,7)
            b.block(0,4.73,2.664,.146,.362,.17,cedar,W,.034)
            b.turn(0,4.45,2.669,[(.038,0),(.113,.094),(.086,.194),(.037,.233)],brass,I,8)
    finial(b,0,6.541,0,1.009)
    b.shaft(0,4.352,0,.048,.531,iron,I)
    lamp(b,0,3.975,0,False,1.386)
    b.colbox((0,4.874,0),(4.33,.393,4.33))
    b.colbox((0,5.49,0),(1.988,.965,1.988))
    for i in sides:jar(b,.95*i,.428,1.799*i,.566,clay,True)
    out(b,'hm_sand_03')

def gate():
    b=Salt(88)
    arcade(b,0,0,0,8.91,1,5.628,3.789,2.036,4.198)
    for s in sides:
        x=4.455*s
        with b.at((5.448*s,0,0),(0,90*s,0)):vents(b,0,3.424,0,1.848)
        b.block(x,7.84,0,2.422,5.496,4.456,clay,P,.137,True,True,.189,.056)
        tower(b,x,10.257,0,2.263,3.716 if s==-1 else 4.54,bone)
        for t in sides:
            with b.at((x,0,2.049*t),(0,90-90*t,0)):
                b.block(0,2.409,0,1.627,6.83,.79,mud,P,.113,True,True,.265)
                for i in range(6):
                    b.stone(.232*(-1)**i,.24+i*.425,.271,.936,.426,.53,ash,.076)
                lamp(b,0,4.213,.717,True,1.266)
                b.block(0,7.408,.213,1.552,.284,.679,ash,R,.047,True)
                b.block(0,8.462,.017,1.271,1.964,.361,mud,P,.071,True)
                for j in (-1,0,1):
                    b.block(.343*j,8.443,.186,.189,1.765,.149,shade,W,.023)
                b.block(0,9.361,.125,1.56,.183,.613,wood,W,.043)
                b.stone(0,9.524,.066,1.747,.198,.567,bone)
                for j in range(3):b.stone(-.524+j*.528,2.943+.312*(j==1),.149,.529,.264,.454,ash)
            with b.at(r=(0,90-90*t,0)):
                for j in range(7):
                    b.block((j-3)*.995,10.972,1.882,.617,.925,.641,bone,P,.079,lean=.108)
                for j in range(8):
                    b.block((j-3.5)*1.029,10.078,2.164,.219,.227,.939,wood,W,.036)
    for s in sides:
        b.colbox((4.455*s,2.157,0),(1.587,5.904,4.711))
    b.block(0,10.715,0,9.057,.521,4.21,mud,P,.092,True,True)
    out(b,'tk_gate_sand')

def stall():
    b=Salt(517)
    awning(b,0,3.591,-1.139,5.756,2.764,2.694,0,'a36a49')
    counter(b,0,0,.803,3.108)
    # balances hung from the western brace
    b.beam((-2.744,3.424,-1.14),(-2.744,2.591,1.5),.151,wood)
    b.beam((-2.8,2.846,.641),(-1.489,2.846,.652),.136,wood)
    with b.far():
        b.block(-2.044,2.936,.649,1.464,.11,.129,wood,W)
        b.block(-2.044,2.511,.649,.09,.866,.09,iron,I)
        b.block(-2.044,2.143,.649,1.128,.095,.082,brass,I)
        for s in sides:
            b.block(-2.044+s*.507,1.828,.649,.064,.677,.064,iron,I)
            b.turn(-2.044+s*.507,1.506,.649,[(.114,-.111),(.257,.037)],brass,I,7)
        b.block(0,2.639,1.609,5.756,.236,.075,hide,F)
    b.shaft(-2.044,2.074,.643,.035,.875,iron,I)
    b.beam((-2.588,2.201,.649),(-1.483,2.09,.649),.078,brass,I)
    for s in sides:
        x=-2.044+s*.507;y=1.506-s*.054
        for a in np.arange(3)*2*pi/3:
            b.beam((x,y+.642,.649),(x+.248*sin(a),y,.649+.248*cos(a)),.024,iron,I)
        b.turn(x,y,.649,[(.088,-.12),(.225,-.055),(.267,.018),(.238,.037)],brass,I,10)
    for i in range(3):jar(b,1.963+i*.313,0,1.098-.633*i,1.304-i*.251,(clay,ash,hide)[i],True)
    b.colbox((2.209,.538,.465),(.839,1.077,1.961))
    for j in range(2):
        b.block(-2.029,j*.484+.211,-.291,1.294,.481,1.227,cedar,W,.042,True,True)
        for k in sides:
            b.block(-2.029+k*.474,j*.484+.212,-.291,.096,.523,1.256,wood,W,.014)
    # Slabs of salt wrapped for the road, behind the weighing pans
    for i in range(3):
        with b.at((-2.03,.997+.158*i,-.38),(0,-6+i*8,0)):
            b.stone(0,0,0,1.065,.161,.693,'e2cfae',.045)
            for s in sides:b.block(.327*s,0,0,.068,.176,.728,shade,'leather',.012)
    with b.far():b.block(-2.03,1.15,-.38,1.06,.469,.69,bone,R)
    for i in range(3):
        b.block((i-1)*1.024,.931,.806,.938,.062,.888,ash,F,.012,True)
    b.mark('stall',(0,2.4,1.7))
    out(b,'hm_sand_04')



pieces=[shop,slender,row,little,yard,workshop,baths,inn,spring,gate,stall]
names=['hm_sand_01','hs_sand_a','hs_sand_c','hm_sand_00','hs_sand_e','hs_sand_b',
       'hs_sand_d','hm_sand_02','hm_sand_03','tk_gate_sand','hm_sand_04']
if __name__=='__main__':
    selected=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for fn,name in zip(pieces,names):
        if not selected or fn.__name__ in selected or name in selected:fn()





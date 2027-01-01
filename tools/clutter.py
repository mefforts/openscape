"""Street furniture for the spaces between houses. Y up, south is +Z."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import B, norm, hexc
import numpy as np
from math import pi, sin, cos, atan2, degrees, hypot

TAU = pi*2
S = (-1,1)
WOOD = '92684f'
OAK = 'b48b67'
END = 'd2aa7a'
DARK = '614438'
PITCH = '372920'
IRON = '39383b'
EDGE = '85817b'
ROPE = 'b6996c'
FLAX = 'd5bd93'
CLAY = 'a3593c'
W = 'boards'
F = 'fabric'
I = 'brushed'
A = np.array

def tint(c,k):
    return hexc(c)*k

def pick(b,*cs):
    return cs[b.r.integers(len(cs))]

def box(b,p,d,c=WOOD,l=W,e=0):
    b.box(p,d,l,c,e)

def beam(b,p,q,w,d=None,c=WOOD,l=W):
    v=A(q)-p
    with b.at((A(p)+q)/2,(0,-degrees(atan2(v[2],v[0])),degrees(atan2(v[1],hypot(v[0],v[2]))))):
        box(b,(0,0,0),(np.linalg.norm(v),w,d or w),c,l)

def rod(b,p,q,r,c=WOOD,l=W,n=8,r2=None):
    b.cyl(p,q,r,r2,l,c,n,smooth=n>=6)

def cord(b,pts,r=.022,c=ROPE,n=6,l=F):
    b.loft([(p,r,r) for p in pts],l,c,n,cap=False)
    # A loop can return behind its starting tangent. Use the local radial
    # normals to orient the strip even when its two endpoints coincide.
    d=(b.detv if b.det and b.cur is b.k else b.cur)['s'][-1]
    p=d['p']
    cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    inv=(cross*d['n'].mean(1)).sum(1)<0
    if inv.any():
        for key,val in d.items():
            d[key]=np.where(inv[:,None,None],val[:,::-1],val)

def face(b,pts,c,l=W):
    b.tri([[pts[0],v,w] for v,w in zip(pts[1:],pts[2:])],None,None,l,c)

def split(b,x,y,z,length,h=.017):
    with b.detail():
        face(b,[(x,y-h,z),(x+length*.65,y+h*.3,z+.001),(x+length,y+h,z),(x+length*.4,y+h*.65,z+.001),(x,y+h,z)][::1 if length>0 else -1],PITCH)

def pin(b,x,y,z,r=.024):
    with b.detail():
        rod(b,(x,y,z-.012),(x,y,z+.013),r,IRON,I,6,r*.8)

def foot(b,x,z,w,d,h=.07,c=DARK):
    box(b,(x,(h-.5)/2,z),(w,h+.5,d),c)

def post(b,x,z,h,w=.14,dx=0):
    beam(b,(x,-.51,z),(x+dx,h,z),w,w,DARK)
    if b.cur is b.farv:return
    with b.at((x+dx,h,z),(0,0,-degrees(atan2(dx,h+.51)))):
        box(b,(0,-.008,0),(w+.006,.027,w+.006),OAK)
        box(b,(0,-.105,0),(w+.018,.066,w+.018),IRON,I)
        pin(b,0,-.105,w/2+.01)
        split(b,-.012,-.33,w/2+.001,.02,.13)
    box(b,(x+dx*.24,.105,z),(w+.022,.097,w+.022),IRON,I)
    pin(b,x+dx*.24,.1,z+w/2+.012)

def spin(b,prof,c,l=W,n=24,staves=False):
    """Closed or open turned surfaces. Follow the section up and back inside."""
    a=np.linspace(0,TAU,n,endpoint=False)
    rings=A([np.stack((r*np.cos(a),y+0*a,r*np.sin(a)),1) for r,y in prof])
    normals=[]
    for j,(r,y) in enumerate(prof):
        dr,dy=A(prof[min(j+1,len(prof)-1)])-prof[max(0,j-1)]
        normals.append(norm(np.stack((dy*np.cos(a),-dr+0*a,dy*np.sin(a)),1)))
    T=[];N=[];C=[]
    for j in range(len(prof)-1):
        for i in range(n):
            k=(i+1)%n
            for t in (((j,i),(j+1,i),(j+1,k)),((j,i),(j+1,k),(j,k))):
                if any(prof[g][0]==0 and sum(h==g for h,_ in t)>1 for g,_ in t):continue
                T.append([rings[g,u] for g,u in t])
                N.append([normals[g][u] for g,u in t])
                C.append([hexc(c)*([1,.74,.87,1.1,.9,.71,.95][i%7] if staves and prof[j][0] and prof[j+1][0] else 1)]*3)
    b.tri(T,N,None,l,A(C))

def band(b,r,y,h,c=IRON,l=I,n=24):
    spin(b,[(r-.023,y),(r,y),(r,y+h),(r-.023,y+h)],c,l,n)

def barrel(b,r,h,far=False):
    with b.at(k=(r,h,r)):
        if far:
            b.lathe([(.84,0),(1,.5),(.84,1)],W,WOOD,7,smooth=False)
            return
        spin(b,[(0,.02),(.82,0),(.86,.035),(.976,.32),(1,.53),(.96,.74),(.86,.985),(.82,1),(.77,1),(.77,.95)],OAK,n=24,staves=True)
        for y,rad in ((.045,.93),(.26,1.015),(.68,1.01),(.875,.93)):
            band(b,rad,y,.071)
            spin(b,[(rad+.002,y+.062),(rad+.002,y+.071)],EDGE,I)
        # Inset head with joints, bung, and iron strap nails.
        spin(b,[(.8,.948),(0,.948)],WOOD)
        with b.detail():
            for z in (-.5,-.16,.18,.51):
                x=(.76**2-z*z)**.5
                face(b,[(-x,.951,z),(x,.951,z),(x,.951,z-.017),(-x,.951,z-.017)],PITCH)
            rod(b,(.27,.94,.32),(.27,.971,.32),.1,END,W,8)
            for a in (.3,1.64,3.23,4.79):
                with b.at(r=(0,degrees(a),0)):
                    for y,rad in ((.08,.93),(.715,1.01)):
                        pin(b,0,y,rad,.044)

def skin(b,fn,m,n,c,thick=(0,0,.014),layer=F):
    """Two woven faces, joined along the selvage. Per-vertex normals follow folds."""
    P=A([[fn(i/m,j/n) for i in range(m+1)] for j in range(n+1)])
    N=norm(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0)))
    D=N*thick if np.isscalar(thick) else A(thick)+0*N
    for sign in S:
        T=[];M=[]
        for j in range(n):
            for i in range(m):
                for t in (((j,i),(j,i+1),(j+1,i)),((j+1,i),(j,i+1),(j+1,i+1))):
                    T.append([(P[p]+sign*D[p]*.5) for p in t[::sign]])
                    M.append([sign*N[p] for p in t[::sign]])
        b.tri(T,M,None,layer,c)
    for a,d in ((P[0],D[0]),(P[:,-1],D[:,-1]),(P[-1,::-1],D[-1,::-1]),(P[::-1,0],D[::-1,0])):
        for p,q,u,v in zip(a,a[1:],d,d[1:]):
            face(b,[p+u/2,p-u/2,q-v/2,q+v/2],tint(c,.72),layer)

def straw(b,p,extent,count):
    with b.detail():
        for _ in range(count):
            a=b.r.uniform(0,TAU)
            q=A(p)+b.r.uniform(-1,1,3)*extent
            v=A([cos(a),b.r.uniform(-.26,.26),sin(a)])*b.r.uniform(.065,.18)
            rod(b,q-v,q+v,.013,pick(b,END,'ceb06a','9d753f'), 'thatch',3,.006)

def crate(b,w,h,d,broken=False):
    x=w/2;z=d/2
    if b.cur is b.farv:
        box(b,(0,h/2,0),(w,h,d),OAK)
        for y in (.08,h-.08):box(b,(0,y,0),(w+.03,.13,d+.04),DARK)
        beam(b,(-x,.08,z),(x,h-.08,z),.12,.055,WOOD)
        return
    if not broken:
        box(b,(0,h/2,0),(w-.07,h-.065,d-.07),PITCH)
        for i in range(5):
            box(b,((i-2)*(w-.12)/5,h-.05,0),((w-.12)/5-.009,.065,d-.08),pick(b,WOOD,OAK))
    for s in S:
        for t in S:
            box(b,(s*(x-.056),h/2,t*(z-.056)),(.114,h,.114),DARK)
        for j in range(4):
            y=(j+.5)*h/4
            box(b,(s*(x-.038),y,0),(.048,h/4-.012,d-.18),pick(b,WOOD,OAK,'a17a5c'))
            if broken and s==1 and j>=2:
                for k in S:
                    with b.at((k*(x-.09),y,z-.04),k=(k,1,1)):
                        b.extr([(0,-.094),(0,.094),(-.18,.094),(-.29+j*.048,-.02),(-.31,-.094)],.062,W,OAK)
            else:
                box(b,(0,y,s*(z-.03)),(w-.18,h/4-.012,.05),pick(b,OAK,'ae805d','997055'))
        for y in (.066,h-.066):
            if not (s==1 and broken and y>.3):
                box(b,(0,y,s*z),(w+.018,.132,.077),WOOD)
                for k in S:pin(b,k*(x-.06),y,s*z+.038)
        if not (s==1 and broken):
            beam(b,(-x+.11,.133,s*z),(x-.11,h-.133,s*z),.117,.072,END)
        split(b,s*(x-.114),h*.36,z-.003,-s*w*.23)

def stack(b,far):
    for x,y,z,w,h,d,a,broken in ((-.79,.02,-.04,1.48,1.06,1.48,0,False),(-.82,1.08,-.139,1.29,1.06,1.23,-2,False),(.66,.015,-.35,1.28,.99,.9,2,False),(.46,.015,.455,.94,.71,.69,-6,True)):
        with b.at((x,y,z),(0,a,0)):
            crate(b,w,h,d,broken)
            if not far:
                if y<.1:foot(b,0,0,w-.09,d-.08)
                b.colbox((0,h/2-.17 if y<.1 else h/2,0),(w,h+(.34 if y<.1 else 0),d))
            if broken:
                b.rock((0,.381,.063),(.403,.231,.32),'thatch','b19153',1 if far else 2)
                if not far:
                    straw(b,(0,.50,.32),(.171,.084,.101),37)
                    straw(b,(0,.008,.361),(.24,.008,.025),8)
                    for i in range(9):
                        x=b.r.uniform(-.145,.145)
                        cord(b,[(x,.475,.177),(x+.04,.408,.374),(x+b.r.uniform(-.078,.116),b.r.uniform(.081,.259),b.r.uniform(.405,.484))],.014,pick(b,END,'ba9655'),3,'thatch')
    with b.at((1.3,-.055,.48)):
        barrel(b,.355,1.01,far)
        if not far:b.colbox((0,.38,0),(.6,1.1,.6))
    def cover(u,v):
        x=-1.6+1.54*u
        wave=.033*sin(24*u+v*2)+.014*cos(37*u)
        if v<=.6:return x,2.176+wave*.43,-.85+v*2.42
        t=(v-.6)*2.5
        return x+.045*sin(7*t)*u,2.17-t*(.73+.15*sin(u*6)+wave),.607+wave+.096*t+.06*sin(t*pi+4*u)
    skin(b,cover,6 if far else 19,5 if far else 10,'677164',.026)
    if far:return
    for x in (-1.37,-.34):
        u=(x+1.6)/1.54
        cord(b,[(x,.94,-.803),(x,1.95,-.89),(x,2.22,-.87),(x,2.225,.625),(x,2.09,.694),(x,1.5,.81),(x,.96,.773)],.028)
        pin(b,x,.96,.751,.047)
        with b.at(r=(0,180,0)):pin(b,-x,.94,.786,.048)
    with b.detail():
        for j in range(3):
            cord(b,[(.53+(.24+.012*cos(a*3))*cos(a),1.04+.05*j,-.32+.215*sin(a)) for a in np.linspace(0,TAU,17)],.032)
        cord(b,[(.77,1.14,-.32),(.81,1.052,-.04),(1.08,1.036,.018),(1.28,1.01,-.067),(1.346,.74,-.119)],.029)



def billet(b,r,length):
    # Split face and three bark facets, lighter sapwood at each cut
    xy=A([(-1,-.47),(.42,-.69),(.99,-.23),(.86,.48),(.31,.93),(-.66,.77)])*r
    xy*=b.r.uniform(.9,1.08,(6,1))
    p=np.column_stack([xy,b.r.uniform(-.025,.025,6)+length/2])
    q=p.copy();q[:,2]=-length/2
    bark=pick(b,DARK,'72503c','513d35')
    cut=pick(b,END,OAK,'c5925f','bc925e')
    for j in range(6):
        face(b,[q[j-1],q[j],p[j],p[j-1]],bark if 2<=j<=5 else OAK,'bark')
    for s,end in ((1,p),(-1,q)):
        inner=end.copy();inner[:,:2]*=.85;inner[:,2]+=s*.009
        for j in range(6):
            face(b,[end[j-1],end[j],inner[j],inner[j-1]][::s],bark)
            face(b,[inner[j-1],inner[j],(0,0,s*(length/2+.01))][::s],tint(cut,.95+.05*(j%3)))
    with b.detail():
        if b.r.random()<.63:
            a=b.r.integers(6)
            v=p[a].copy();v[2]+=.004
            face(b,[v,[-.03*r,0,length/2+.016],v*.76+p[(a+1)%6]*.24],DARK)

def logs(b,far):
    with b.at((-.52,0,-.18)):
        for s in S:
            for t in S:post(b,1.015*s,.424*t,1.69+.098*t,.142,s*.018)
            box(b,(s*1.025,1.548,0),(.14,.115,1.12),WOOD)
            box(b,(0,.105,s*.396),(2.15,.156,.143),DARK)
        with b.at((0,1.697,0),(-10,0,0)):
            box(b,(0,0,0),(2.34,.116,1.19),DARK)
            if far:
                box(b,(0,.078,0),(2.39,.095,1.27),'585a60','slate')
            else:
                b.colbox((0,.05,0),(2.38,.18,1.24))
                for j in range(3):
                    for i in range(6):
                        with b.at(((i-2.5)*.397,.065+j*.037,(j-1)*.369+b.r.uniform(-.026,.026)),(6,b.r.uniform(-2,2),0)):
                            b.prism([(-.192,-.27),(.195,-.27),(.195,.203),(.14,.26),(-.171,.25),(-.192,.209)],0,.052,'slate',pick(b,'63646a','4e535b','747377'),bev=.012)
        if far:
            box(b,(0,.83,0),(1.92,1.42,1.04),OAK)
            for j in range(6):
                for i in range(3):
                    box(b,((i-1)*.62,.27+j*.211,.52),(.587,.19,.065),[END,OAK,WOOD][(i+2*j)%3])
        else:
            b.colbox((0,.605,0),(2.15,2.21,1.06))
            for j in range(7):
                for i in range(8-(j==6)):
                    with b.at(((i-3.5)*.234+.017*(j%2),.274+.194*j+b.r.uniform(-.018,.017),b.r.uniform(-.063,.063)),(0,0,b.r.uniform(-35,35)+180*(i%2))):
                        billet(b,b.r.uniform(.118,.139),b.r.uniform(.936,1.1))
            for s in S:
                beam(b,(s*1.083,.19,-.436),(s*1.083,1.45,.436),.085,.078,WOOD)
    with b.at((.96,0,.185)):
        if far:
            rod(b,(0,-.5,0),(0,.624,0),.391,DARK,'bark',8,.33)
        else:
            b.colbox((0,.063,0),(.67,1.125,.68))
            spin(b,[(.433,-.5),(.42,.05),(.369,.19),(.34,.58),(.32,.62)],DARK,'bark',24,True)
            spin(b,[(.323,.62),(.265,.625),(.206,.623),(0,.625)],END)
            for r in (.128,.226,.288):spin(b,[(r,.626),(r-.006,.627)],WOOD)
            for i in range(9):
                with b.at(r=(0,i*40,0)):
                    face(b,[(0,.628,.322),(.005,.628,.13),(.024,.628,.316)],PITCH)
                    rod(b,(0,-.12,.386),(.03,b.r.uniform(.19,.58),.332),.058,DARK,'bark',5,.012)
        with b.at((0,.604,0),(0,19,-18)):
            beam(b,(-.057,.131,0),(.58,.795,0),.07,.061,'a56039')
            if far:box(b,(-.066,.121,0),(.296,.28,.115),IRON,I)
            else:
                b.extr([(-.204,.042),(-.124,-.067),(.067,-.02),(.063,.24),(-.02,.316)],.105,I,IRON)
                b.extr([(-.204,.042),(-.124,-.067),(.067,-.02),(.047,.024),(-.108,.003)],.112,I,EDGE)
                box(b,(.005,.195,0),(.148,.137,.125),IRON,I)
                pin(b,.01,.2,.063,.036)
                with b.at((.484,.69,0),(0,0,46)):
                    box(b,(0,0,0),(.255,.085,.078),DARK,'leather')
    if far:return
    with b.detail():
        for i in range(35):
            a=b.r.uniform(0,TAU);r=b.r.uniform(.416,.603)
            with b.at((.96+r*cos(a),.009,.125+r*sin(a)),(b.r.uniform(-9,9),degrees(a*3),0)):
                b.prism([(-.074,0),(.061,-.032),(.034,.038)],-.012,.021,W,pick(b,OAK,END,WOOD))

def weave(b,length,count,far):
    def path(j,x):
        return (length*(x-.5),.073+j*.083+.014*sin(10*x+j),.055*cos(x*count*pi+j*pi))
    if far:
        box(b,(0,.208,0),(length,.444,.092),WOOD)
        return
    b.colbox((0,.002,0),(length,.99,.14))
    for i in range(count):
        x=length*(i/count-.5)
        rod(b,(x,-.5,0),(x+.012,b.r.uniform(.492,.59),0),.054,DARK,'bark',5,.038)
    for j in range(5):
        pts=[path(j,i/(count*2)) for i in range(count*2+1)]
        b.loft([(p,.023,.043) for p in pts],W,pick(b,OAK,WOOD,'825d45'),4,False,phase=.785,sq=.14)

def leaf(b,p,w,h,tilt,c):
    # Cupped blade with a raised central rib
    with b.at(p,(tilt,0,0)):
        q=[(0,0,0),(-w,.45*h,-w*.27),(-w*.74,h*.914,-w*.6),(0,h,-w*.49),(w*.78,h*.91,-w*.6),(w,.44*h,-w*.3)]
        for i in range(6):
            t=[q[i],(0,h*.55,.027),q[(i+1)%6]]
            face(b,t,c,'moss')
            face(b,t[::-1],tint(c,.79),'moss')

def can(b):
    spin(b,[(0,.01),(.186,.01),(.202,.045),(.194,.289),(.153,.339),(.12,.34),(.114,.283)],'65665c',I)
    band(b,.208,.043,.03)
    band(b,.195,.282,.022,EDGE)
    cord(b,[(.154,.075,0),(.232,.092,0),(.313,.153,0),(.326,.255,0),(.291,.312,0),(.164,.318,0)],.022,IRON,8,I)
    cord(b,[(.124,.264,.114),(.135,.437,.13),(.079,.525,.078),(-.076,.528,-.082),(-.137,.435,-.126),(-.122,.29,-.126)],.019,IRON,8,I)
    rod(b,(-.122,.066,0),(-.484,.407,0),.067,'65665c',I,12,.026)
    rod(b,(-.46,.38,0),(-.53,.448,0),.033,'9f774b',I,12,.074)

def plot(b,far):
    for s in S:
        with b.at((s*2.39,0,0),(0,s*90,0)):weave(b,3.38,7,far)
        with b.at((s*1.438,0,1.69)):weave(b,1.91,4,far)
        with b.at((s*.48,0,1.69)):
            rod(b,(0,-.5,0),(0,.64,0),.073,DARK,W,5,.066)
    with b.at((0,0,-1.69)):weave(b,4.78,10,far)
    for i,(x,z,w,d) in enumerate(((-1.49,.43,1.16,2.01),(1.44,.42,1.22,2.01),(0,-1.113,4.21,.786))):
        with b.at((x,0,z)):
            b.loft([((0,y,0),w*r,d*r) for y,r in ((-.5,.5),(.086,.51),(.19,.423))],'loam','513528',8 if far else 12,False,sq=.32)
            if not far:
                b.colbox((0,-.16,0),(w,.66,d))
                for s in S:
                    box(b,(s*w*.48,.065,0),(.053,.217,d),DARK)
                    box(b,(0,.055,s*d*.5),(w,.22,.054),WOOD)
            if i==2:continue
            for j in range(6):
                with b.at(((-1)**j*.254,.163,(j//2-1)*.586),(0,b.r.uniform(0,90),0),b.r.uniform(.77,1.04)):
                    if far and j%2:continue
                    b.rock((.21 if far else 0,.206,0),(.48 if far else .153,.168,.157),'moss','99aa5b',1,rough=.1)
                    if not far:
                        for k in range(7):
                            with b.at(r=(0,k*137,0)):
                                leaf(b,(0,.05,.037),.145,.329,51 if k<4 else 25,pick(b,'617641','798e48','526d3b'))
    for i in range(7):
        x=(i-3)*.611
        if far:
            if i%2:continue
            b.rock((x,.719,-1.12),(.465,.762,.316),'moss','5e753c',1)
            continue
        for s in S:rod(b,(x,.14,-1.11+s*.287),(x+.052,1.396,-1.11-s*.048),.031,OAK,W,5,.019)
        for j in range(8):
            y=.248+.135*j
            with b.at((x+.04,y,-1.11+(-1)**j*(1.3-y)*.24),(0,j*132+71*i,0)):
                leaf(b,(0,0,0),.119,.266,48+j*4,pick(b,'4b6334','788a40','648037'))
                if j in (4,6):
                    rod(b,(0,0,0),(.02,.059,.126),.01,'869d4a','moss',4)
                    rod(b,(.02,.059,.126),(.04,-.103,.163),.025,'acc058','moss',5,.006)
    if far:return
    rod(b,(-1.98,1.25,-1.11),(2,1.25,-1.11),.036,WOOD,W,6)
    with b.at((.208,.004,1.582),(0,24,0)):can(b)
    with b.at((-.463,-.04,1.63),(0,-18,14)):
        b.extr([(-.126,.265),(-.115,.078),(0,0),(.12,.09),(.13,.265)],.048,I,IRON)
        cord(b,[(0,.164,0),(0,.35,0),(.043,.62,-.053),(.01,1.066,.012)],.037,OAK,9,W)
        cord(b,[(.01,1.04,0),(-.098,1.16,0),(-.1,1.265,0),(.106,1.265,0),(.101,1.16,0),(.01,1.04,0)],.026,DARK,7,W)



def rack(b,far):
    for s in S:
        post(b,s*1.577,-.116,2.247,.159,.022*s)
        for z in S:
            beam(b,(s*1.577,.04,.63*z),(s*1.577,.765,-.116),.102,.115,WOOD)
        if not far:
            b.colbox((s*1.577,.85,-.116),(.19,2.7,.21))
            box(b,(s*1.58,.036,0),(.197,.16,1.39),DARK)
    rod(b,(-1.8,2.033,0),(1.8,2.033,0),.043 if far else .074,WOOD,W,6 if far else 16)
    if not far:b.colbox((0,1.367,0),(3.22,1.49,.195))
    for i,(x,w,h,c) in enumerate(((-1.052,.89,1.385,'d8c5a6'),(-.035,.955,1.166,'955739'),(.975,.917,1.554,'afa487'))):
        def hang(u,v):
            a=u*TAU
            wave=sin(3*a+i)+.51*sin(5*a+4*v)
            edge=0
            if i==1:
                edge=.179*sin(3*pi*u)**2+.024*cos(6*a)
            if v<.375:
                t=1-v/.375
                y=2.036-t*(.718+.09*cos(a))
                z=-.095-t*(.112+.047*wave)
            elif v<=.625:
                t=0
                y=2.036+.098*sin(4*pi*(v-.375))
                z=-.097*cos(4*pi*(v-.375))
            else:
                t=(v-.625)/.375
                y=2.036-t*(h+.027*wave+.079*cos(a*.73+i)-edge)
                z=.103+t*(.123+.069*wave+.075*sin(a+t*2))+.063*sin(pi*t)
            dx=(u-.5)*(1+.053*t*sin(3*v+i))
            if i==1:dx*=.89+.124*cos(v*9)+.066*cos(28*v)
            return x+dx*w,y,z
        if far:
            skin(b,hang,4,5,c,.05)
            continue
        skin(b,hang,20,16,c,.024,'leather' if i==1 else F)
        for u in (.119,.878):
            with b.at((x+w*(u-.5),2.1,0),(0,0,b.r.uniform(-9,9))):
                box(b,(0,.027,0),(.055,.066,.236),DARK)
                for s in S:box(b,(0,-.043,s*.109),(.051,.241,.04),OAK)
                pin(b,0,.003,.134,.015)
        if i!=1:
            with b.detail():
                cord(b,[A(hang(u,.988))+[0,0,.012] for u in np.linspace(0,1,21)],.012,tint(c,.62),4)
    with b.at((-.937,0,.258)):
        if far:rod(b,(0,-.05,0),(0,.484,0),.236,OAK,W,7,.371)
        else:
            b.colbox((0,.174,0),(.591,.54,.58))
            spin(b,[(0,-.025),(.217,-.025),(.332,.28),(.353,.45),(.325,.45),(.303,.278),(.183,.04),(0,.04)],WOOD,staves=True)
            for j in range(6):
                band(b,min(.366,.28+.022*j),.08+.069*j,.04,OAK,W,16)
            for s in S:
                cord(b,[(s*.31*cos(a),.43+.228*sin(a),.144*s) for a in np.linspace(0,pi,11)],.021,DARK)
            b.rock((0,.387,0),(.321,.166,.304),F,FLAX,2)

def jug(b,p,r,h,c,far=False,handle=True,open_bowl=False):
    with b.at(p,k=(r,h,r)):
        if far:
            b.lathe([(.63,0),(1,.38),(.49,1)],'paint',c,6,smooth=False)
            return
        if open_bowl:
            section=[(0,0),(.56,0),(.62,.17),(.93,.73),(1,.98),(.9,1),(.78,.65),(.5,.19),(0,.19)]
        else:
            section=[(0,.002),(.61,0),(.92,.17),(1,.433),(.882,.624),(.435,.8),(.419,.915),(.52,.956),(.5,1),(.363,1),(.332,.811),(.63,.66),(0,.61)]
        spin(b,section,c,'plaster')
        if handle and not open_bowl:
            cord(b,[(.38,.882,0),(.739,.851,0),(1.081,.806,0),(1.218,.681,0),(1.154,.559,0),(.922,.436,0)],.115,c,8,'plaster')

def casks(b,far):
    with b.at(k=(.947,1.075,1.065)):cellar(b,far)

def cellar(b,far):
    if not far:b.colbox((0,.041,-.172),(2.62,1.104,1.02))
    for s in S:
        z=-.172+s*.452
        box(b,(0,.503,z),(2.735,.202,.183),DARK)
        for t in S:
            foot(b,t*1.073,z,.214,.204,.453)
            beam(b,(t*1.044,.13,z),(t*.69,.433,z),.109,.115,WOOD)
        if not far:
            for x in (-1.33,-.684,0,.684,1.33):
                with b.at((x,.584,z)):
                    b.extr([(-.127,0),(.127,0),(.055,.155),(-.055,.155)],.177,W,WOOD)
                    pin(b,0,.062,.088)
            for x in (-1.07,1.07):pin(b,x,-.069+.574,.093+z,.043)
    for j,x in enumerate((-1.02,-.34,.34,1.02,0)):
        y=.914 if j<4 else 1.509
        with b.at((x,y,-.723+.026*(j%3)),(90,0,0)):
            if far:
                b.lathe([(.29,0),(.351,.54),(.293,1.131)],W,OAK,8,smooth=False)
                continue
            b.colbox((0,.565,0),(.655,1.13,.65))
            spin(b,[(0,.017),(.248,.017),(.264,0),(.282,0),(.301,.045),(.34,.44),(.342,.628),(.305,1.056),(.296,1.13),(.272,1.134),(.267,1.092)],pick(b,WOOD,OAK,'946447'),W,24,True)
            for z,r in ((.053,.321),(.289,.342),(.785,.344),(1.026,.319)):
                spin(b,[(r,z),(r,z+.055),(r-.02,z+.063)],IRON,I)
            spin(b,[(.277,1.093),(0,1.093)],OAK)
            with b.at(r=(0,17*j,0)):
                for z in (-.167,-.057,.06,.17):
                    dx=(.264**2-z*z)**.5
                    face(b,[(-dx+.026,.014,z-.008),(dx-.026,.014,z-.008),(dx-.026,.014,z),(-dx+.026,.014,z)],DARK)
                    face(b,[(-dx,1.097,z),(dx,1.097,z),(dx,1.097,z-.008),(-dx,1.097,z-.008)],DARK)
            if j!=2:rod(b,(0,1.088,.147),(0,1.113,.147),.037,DARK,W,7)
    if far:
        jug(b,(.884,0,.598),.204,.539,CLAY,True)
        return
    brass='ae7942'
    rod(b,(.34,.793,.377),(.34,.793,.65),.049,brass,I,14)
    rod(b,(.34,.793,.407),(.34,.793,.453),.086,IRON,I,16)
    rod(b,(.34,.81,.625),(.34,.677,.625),.041,brass,I,12)
    rod(b,(.34,.818,.56),(.34,.917,.56),.02,IRON,I)
    rod(b,(.259,.919,.56),(.425,.919,.56),.029,brass,I)
    b.rock((.34,.004,.577),(.344,.014,.291),'paint','342622',2,rough=.4)
    jug(b,(.946,.002,.553),.19,.535,CLAY)
    jug(b,(-.853,.003,.549),.223,.416,'845742')
    jug(b,(-.519,.002,.707),.125,.29,'ba8660',handle=False)


def awning(b,far):
    for s in S:
        for t in S:
            x=1.54*s;z=1.037*t
            post(b,x,z,(2.164 if far else 2.281)+.084*s-.045*t,.122,t*.106)
            if far:
                beam(b,(x+.1*t,2.22,z),(2.034*s,-.104,1.412*t),.034,.033,ROPE,F)
                continue
            if not far:
                b.colbox((x+.055*t,.938,z),(.162,2.876,.152))
            p=(s*2.035,.21,t*1.417)
            rod(b,(p[0],-.5,p[2]),p,.045,DARK,W,5)
            cord(b,[(x+.1*t,2.239+.084*s-.045*t,z),(1.85*s,1.1,1.288*t),p],.021,ROPE,3 if far else 6)
        if not far:
            beam(b,(-1.54+.1*s,2.06-.045*s,1.04*s),(1.54+.1*s,2.228-.045*s,1.04*s),.102,.093,DARK)
            beam(b,(s*1.54-.1,2.254+.085*s,-1.04),(s*1.54,2.919+.085*s,0),.084,.084,WOOD)
            beam(b,(s*1.54,2.919+.085*s,0),(s*1.54+.1,2.17+.085*s,1.04),.084,.084,WOOD)
    beam(b,(-1.688,2.782,0),(1.688,2.95,0),.115,.1,DARK)
    def roof(u,v):
        z=(v-.5)*2.68
        x=3.56*(u-.5)+.096*z
        e=max(0,abs(z)-1.083)
        f=sin(pi*u)
        rip=.042*cos(41*u+z*3)+.014*sin(63*u+z)
        y=3.05+.053*x-.044*z-abs(z)*.628-.086*f+.026*f*abs(z)+rip*(.21+e*3)-e*(.61+.22*sin(19*u))
        return x,y,z-e*.639*(1 if z>0 else -1)
    skin(b,roof,4 if far else 23,6 if far else 12,'c9ad82',.033)
    if not far:
        for u,v,w,h,c in ((.667,.76,.171,.166,'93604a'),(.214,.556,.109,.179,'94775b'),(.562,.146,.176,.15,'94775b')):
            def patch(a,d):
                return A(roof(u+w*a+.014*d,v+h*d-.009*a))+[0,.021,0]
            skin(b,patch,6,4,c,.022)
        for s in S:
            cord(b,[roof(u,.5+s*.496) for u in np.linspace(0,1,32)],.026,'835539')
            with b.at((0,2.571,s*.564),(s*34,0,3)):
                b.colbox((0,0,0),(3.49,.145,1.393))
    box(b,(-.123,-.011,.08),(2.438,.071,1.936),'836444',F)
    if not far:
        for s in S:
            for j in range(13):
                x=-1.255+j*.188
                rod(b,(x,.025,.08+s*.941),(x+.048*s,.012,.08+s*1.061),.017,ROPE,F,4)
    with b.at((-.082,0,-.197),(0,-6,0)):
        if far:
            box(b,(0,.68,0),(1.837,.117,.813),OAK)
        else:
            b.colbox((0,.163,0),(1.811,1.163,.8))
            for i in range(4):
                box(b,(0,.685,(i-1.5)*.204),(1.83,.113,.196),pick(b,OAK,WOOD,'a47956'))
        for s in S:
            for t in S:foot(b,s*.726,t*.266,.144,.142,.649)
            if not far:
                box(b,(0,.555,.268*s),(1.672,.142,.106),DARK)
                pin(b,.732*s,.551,.329,.032)
        jug(b,(-.534,.743,-.098),.196,.482,CLAY,far)
        jug(b,(.56,.743,-.091),.168,.313,'b86c4c',far)
        if not far:
            jug(b,(-.248,.743,.164),.133,.088,'955438',open_bowl=True)
            rod(b,(.091,.74,.1),(.091,.806,.1),.217,DARK,W,24)
            jug(b,(.091,.806,.1),.145,.168,'bf8061',open_bowl=True)
            b.rock((.573,.775,.186),(.151,.105,.123),'plaster',CLAY,2)
            beam(b,(-.729,.756,.231),(-.492,.756,.275),.026,.038,END)
    for x,z in ((-.846,.622),(1.036,.243)):
        with b.at((x,0,z)):
            rod(b,(0,.388,0),(0,.482,0),.274,OAK,W,6 if far else 24)
            if far:box(b,(0,.149,0),(.305,.561,.306),DARK)
            if not far:
                b.colbox((0,0,0),(.436,.963,.436))
                for j in range(3):
                    with b.at(r=(0,j*120,0)):
                        rod(b,(0,-.494,.306),(0,.41,.144),.052,DARK,W,8)
                        rod(b,(0,.468,.134),(0,.488,.134),.031,WOOD,W,8)



def timber(b,length,r,deep,hollow,far):
    # Section in the YZ plane. First edge runs from the back lip to the belly.
    n=8 if far else 32
    def arc(x,f):
        return [(x,-deep*f*sin(a),-r*f*cos(a)) for a in np.linspace(0,pi,n+1)]
    def join(p,q,c,layer=W,grain=False):
        for i in range(len(p)-1):
            shade=tint(c,[.75,.93,1.1,.86,1.035][i%5]) if grain else c
            face(b,[p[i],q[i],q[i+1],p[i+1]],shade,layer)
    L=length*.5
    join(arc(-L,1),arc(L,1),DARK,'bark',True)
    for s in S:
        ring=arc(s*L,1)
        for i in range(n):
            face(b,[ring[i],ring[i+1],(s*L,0,0)][::-s],OAK)
        if not far:
            for k in (.336,.51,.731,.924):
                join(arc(s*(L+.002),k+.018)[::s],arc(s*(L+.002),k)[::s],WOOD)
            for j in range(4):
                with b.at((s*(L+.004),0,0),(0,s*90,0)):
                    v=-.55+j*.407
                    face(b,[(r*sin(v),-deep*cos(v),0),(r*.78*sin(v),-deep*.41*cos(v),0),(r*sin(v)-.014,-deep*cos(v)+.004,0)],DARK)
            # The hoops are sunk slightly into the bark.
            x=(L-.248)*s
            join(arc(x-.047,1.041),arc(x+.047,1.041),IRON,I)
            for t in S:
                join(arc(x+t*.044,1.045),arc(x+t*.052,1.045),EDGE,I)
    if hollow:
        l=L-.151
        join(arc(l,.749),arc(-l,.749),WOOD)
        for s in S:
            ring=arc(s*l,.749)
            for i in range(n):
                face(b,[ring[i],ring[i+1],(s*l,0,0)][::s],WOOD)
            box(b,(s*(L-.076),-.014,0),(.154,.042,r*2),END)
            box(b,(0,-.016,r*.874*s),(l*2,.044,r*.253),OAK)
        face(b,[(-l,-.058,-r*.726),(-l,-.058,r*.726),(l,-.058,r*.726),(l,-.058,-r*.726)],'303f41','paint')
    else:
        box(b,(0,-.013,0),(length,.05,2*r),OAK)
    if not far:
        for s in S:
            x=s*(L-.25)
            box(b,(x,-.061,r*1.009),(.116,.164,.036),IRON,I)
            pin(b,x,-.079,r*1.049,.033)
        with b.detail():
            for j in range(35):
                a=b.r.uniform(.43,pi-.11)
                x=b.r.uniform(-L+.165,L-.165)
                p=(x,-deep*1.008*sin(a),-r*1.008*cos(a))
                rod(b,p,(x+b.r.uniform(-.16,.16),p[1]+.017,p[2]),.014,pick(b,WOOD,'482e28'),W,3,.003)

def trough(b,far):
    with b.at((0,.586,.176)):
        timber(b,2.737,.445,.509,True,far)
        if not far:b.colbox((0,-.254,0),(2.658,.521,.831))
    for s in S:
        post(b,1.088*s,-.462,1.147,.175,-s*.04)
        if far:
            box(b,(s*.91,-.124,.17),(.29,.732,.92),EDGE,'mossrock')
            box(b,(s*1.1,.44,.584),(.124,.301,.054),IRON,I)
            continue
        b.colbox((s*1.083,.32,-.462),(.18,1.63,.18))
        with b.at((s*.91,0,.161)):
            b.colbox((0,-.137,0),(.322,.724,.924))
            box(b,(0,-.181,0),(.296,.659,.912),'6f6557','mossrock',.014)
            for t in S:
                with b.at((0,.162,t*.372),(t*24,0,0)):
                    box(b,(0,0,0),(.281,.131,.215),DARK)
    beam(b,(-1.33,1.054,-.35),(1.33,1.054,-.35),.152,.13,WOOD)
    if far:
        cord(b,[(.43+.19*cos(a),.81+.339*sin(a),-.25) for a in np.linspace(0,TAU,12)],.041,DARK,4)
        return
    b.colbox((0,1.054,-.35),(2.672,.162,.14))
    for s in S:
        pin(b,s*1.05,1.054,-.283,.047)
        split(b,s*.925,1.028,-.284,-s*.444)
        for x in (.77,.818,.866):
            cord(b,[(s*x,1.049+.104*cos(a),-.35+.088*sin(a)) for a in np.linspace(0,TAU,14)],.023,ROPE)
    for i in range(3):
        cord(b,[(.421+.166*cos(a)+i*.026,.835+.315*sin(a),-.33+.133*cos(a)+.066*(1-sin(a))+.017*i) for a in np.linspace(0,TAU,29)],.019,'874831',7,'leather')
    bandpos=(.222,.838,-.431)
    rod(b,bandpos,(.321,.838,-.431),.067,'ab8052',I,12)
    cord(b,[(.23,.796,-.416),(.237,.844,-.415),(.204,1.12,-.438),(.184,1.16,-.34),(.17,1.134,-.24),(.106,.883,-.23),(.056,.613,-.188),(.128,.577,-.117)],.026,'82462d',8,'leather')
    with b.detail():
        for j in range(2):
            for i in range(4):
                x=-.684+.782*j+.061*i
                z=.042+.037*i+.234*j
                face(b,[(x,.529,z),(x+.036,.529,z+.009),(x+.31-i*.045,.529,z-.021)],'77827b','paint')

def bench(b,far):
    with b.at((0,.551,.008)):
        timber(b,2.364,.384,.272,False,far)
    for s in S:
        with b.at((s*.78,0,0),(0,s*7,0)):
            box(b,(0,-.172,0),(.441,.668,.819),'655e54','mossrock',.012 if not far else 0)
            box(b,(0,.222,0),(.528,.176,.881),'857968','lightrock',.012 if not far else 0)
            if not far:
                b.colbox((0,-.081,0),(.481,.838,.789))
                for t in S:
                    b.rock((.082,.269,.335*t),(.171,.111,.126),'lightrock','716757',2)
    if not far:b.colbox((0,.439,0),(2.337,.251,.706))
    with b.at((-.142,.564,.008),(0,-9,0)):
        box(b,(0,.029,0),(.732,.062,.549),DARK)
        if not far:
            box(b,(0,.059,0),(.675,.024,.492),END)
            # Two intersecting tides. Counters move around the loops.
            for s in S:
                cord(b,[(s*.119+.168*cos(a),.072,.186*sin(a)) for a in np.linspace(0,TAU,25)],.008,DARK,5,W)
                for i in (0,2,3,5,6):
                    a=i*pi*.25
                    b.rock((s*(.119+.166*cos(a)),.093,.182*sin(a)),(.037,.031,.039),'lightrock',PITCH if s<0 else 'eee0bd',2)
    with b.at((.706,.565,-.031),(0,-22,0)):
        if far:b.rock((0,.108,0),(.252,.19,.226),F,'935038',1)
        else:
            with b.at(k=(1,1,.87)):
                spin(b,[(0,0),(.218,0),(.234,.065),(.225,.138),(.191,.219),(.143,.25),(.082,.268),(0,.273)],'954b35',F)
            with b.at(k=(1,1,.875)):
                band(b,.243,.021,.077,'743729','leather')
                band(b,.246,.087,.012,'bf7850',F)
            rod(b,(0,.259,0),(0,.294,0),.032,DARK,F,12)
            for s in S:
                cord(b,[(0,.275,0),(0,.244,.133*s),(0,.173,.181*s),(0,.089,.202*s)],.008,'b16e51',6)
    p=[(-.619,-.02,.569),(-.871,.546,.412),(-1.021,.899,.289)]
    if far:
        beam(b,p[0],(-1.028,.948,.29),.058)
        cord(b,[(-.924+.098*cos(a),.924+.117*sin(a),.29) for a in np.linspace(pi,-.37,7)],.036,WOOD,4,W)
        for s in S:
            box(b,(s*.93,.468,.385),(.094,.163,.05),IRON,I)
            box(b,(s*.78,.212,.344),(.362,.28,.153),EDGE,'lightrock')
    else:
        cord(b,p+[(-.924+.098*cos(a),.914+.117*sin(a),.29) for a in np.linspace(pi,-.37,16)],.031,WOOD,12,W)
        rod(b,p[0],(-.671,.104,.534),.037,IRON,I,12)
        rod(b,(-.955,.748,.341),(-1.02,.896,.289),.039,ROPE,F,12)
        for i in range(5):
            with b.at((-.91,.563,.263-.127*i),(0,0,0)):
                face(b,[(0,.001,0),(.522,.001,.004),(.035,.001,-.009)],WOOD)



def sack(b,far,p,r,h,lean,c,burst=False):
    with b.at(p,k=(r,h,r*.882)):
        if far:
            b.loft([((x,y,0),w,w) for y,x,w in ((0,0,.86),(.42,0,1),(.96,lean,.485))],F,c,7,False)
            return
        def bag(u,v):
            a=u*TAU
            x=np.interp(v,[0,.24,.62,.81,1],[0,-.05,lean*.34,lean,lean+.122])
            width=np.interp(v,[0,.099,.335,.553,.69,.816,.863,1],[.635,.97,1,.925,.782,.277,.228,.481])
            if burst:width=np.interp(v,[0,.18,.51,.93,1],[.65,1,.973,.74,.807])
            w=width*(1+.053*sin(5*a+4*v)+.041*cos(9*a-3*v)+.119*sin(a*8)*v**4+.053*sin(27*v+2*a))
            sag=.035*sin(a*3+.6)*v-.019*v*sin(8*a)
            if burst:sag-=v**3*.328*max(0,sin(a))
            return x+w*cos(a),v+sag,w*sin(a)
        # Body is one continuous sack. Only the folded mouth has an inner wall.
        m=24
        pts=A([[bag(i/m,v) for i in range(m+1)] for v in (0,.096,.246,.431,.615,.719,.809,.867,.964,1)])
        N=norm(np.cross(np.gradient(pts,axis=0),np.gradient(pts,axis=1)))
        N[:,0]=N[:,-1]=norm(N[:,0]+N[:,-1])
        for j in range(9):
            T=[];M=[]
            for i in range(m):
                for f in (((j,i),(j+1,i),(j+1,i+1)),((j,i),(j+1,i+1),(j,i+1))):
                    T.append([pts[p] for p in f]);M.append([N[p] for p in f])
            b.tri(T,M,None,F,tint(c,.68+.04*j))
        ring=pts[-1]
        inner=(ring-[lean+.122,0,0])*[.866,1,.866]+[lean+.122,-.014,0]
        for i in range(m):
            face(b,[ring[i],inner[i],inner[i+1],ring[i+1]],FLAX,F)
            face(b,[inner[i],(lean,.643,0),inner[i+1]],tint(c,.47),F)
        if burst:
            b.rock((lean+.107,.729,.22),(.667,.214,.617),'thatch','cfaa63',2)
        else:
            for y in (.811,.851):
                cord(b,[(lean+.319*cos(a),y+.021*cos(a),.326*sin(a)) for a in np.linspace(0,TAU,17)],.061,DARK)
            cord(b,[(lean+.13,.82,.291),(lean+.406,.797,.458),(lean+.375,.684,.762),(lean+.36,.58,.911)],.047,ROPE)
        b.colbox((0,.342,0),(1.637,.789,1.568))

def sacks(b,far):
    for s in S:
        beam(b,(-.864,.302,-.277+s*.201),(1.103,.561,-.277+s*.309),.096,.084,WOOD)
        if far:
            beam(b,(.463,-.502,-.277+s*.269),(.316,.443,-.277+s*.26),.094,.112,DARK)
        if not far:
            beam(b,(.463,-.502,-.277+s*.269),(.316,.443,-.277+s*.26),.086,.11,DARK)
            beam(b,(.825,.524,-.277+s*.292),(1.093,.561,-.277+s*.309),.102,.093,DARK,'leather')
            box(b,(-.043,.618,-.276+s*.358),(1.178,.181,.067),WOOD)
            for x in (-.518,.426):
                box(b,(x,.594,-.277+s*.389),(.081,.33,.067),DARK)
                pin(b,x,.632,-.277+s*.389+.036)
    with b.at((-.772,.285,-.277),(90,0,0)):
        if far:rod(b,(0,-.075,0),(0,.075,0),.306,DARK,W,10)
        else:
            spin(b,[(.22,-.063),(.294,-.063),(.295,.063),(.22,.063),(.22,-.063)],WOOD)
            band(b,.308,-.06,.12)
            rod(b,(0,-.261,0),(0,.261,0),.062,IRON,I,16)
            rod(b,(0,-.119,0),(0,.119,0),.099,OAK,W,16)
            for i in range(4):
                with b.at(r=(0,i*45,0)):
                    box(b,(0,0,0),(.484,.06,.046),OAK)
    if far:box(b,(-.043,.504,-.277),(1.182,.134,.789),WOOD)
    else:
        for i in range(5):box(b,(-.043,.517,-.277+(i-2)*.143),(1.185,.101,.139),pick(b,WOOD,OAK))
        b.colbox((-.176,.109,-.274),(1.531,.867,.714))
    for p,r,h,lean,c,burst in (((-.33,.549,-.264),.294,.746,.328,'c4a475',False),((.217,.555,-.247),.304,.684,-.212,'a48662',False),((-.563,-.043,.362),.368,.746,.391,'aa8d64',False),((.056,-.026,.367),.342,.638,-.21,'d1b586',True)):
        sack(b,far,p,r,h,lean,c,burst)
    if far:return
    b.rock((.038,.205,.606),(.104,.293,.099),'thatch','c39a5e',2)
    b.rock((.251,.038,.505),(.433,.104,.223),'thatch','c39a5e',2)
    with b.detail():
        for i in range(42):
            x,z=b.r.uniform(-1,1,2)
            y=.106-.063*(x*x+z*z)
            rod(b,(.268+.312*x,y,.536+.14*z),(.286+.312*x,y+.008,.536+.14*z),.014,END,'thatch',4)
        for i in range(24):
            x=b.r.uniform(-.065,.065)
            y=b.r.uniform(.12,.42)
            z=.606+.09*(max(0,1-(x/.104)**2-((y-.205)/.293)**2))**.5
            rod(b,(.038+x,y,z),(.04+x,y+.023,z),.012,pick(b,END,'bc8b55'),'thatch',4,.009)
    with b.at((.682,.12,.424),(0,-18,-8)):
        # Hollow wooden scoop with a hewn socket
        with b.at(r=(0,0,90)):
            spin(b,[(0,-.126),(.1,-.115),(.116,-.061),(.116,-.03),(.098,-.027),(.094,-.084),(0,-.093)],OAK)
        def blade(u,v):
            a=(u-.5)*(pi+.86-.64*v)
            return .044-.239*v,-.105*cos(a),.104*sin(a)
        skin(b,blade,14,3,OAK,.021,W)
        
        rod(b,(.105,0,0),(.439,.046,0),.039,WOOD,W,12,.053)

def hen(b,far,c):
    if far:
        b.rock((0,.126,0),(.197,.188,.166),'feather',c,1)
        return
    def soft(p,r,col,n=12):
        x,y,z=p;w,h,d=r
        b.loft([((x,y+h*sin(a),z),w*cos(a),d*cos(a)) for a in np.linspace(-1.45,1.45,7)],'feather',col,n)
    soft((0,.126,0),(.205,.158,.168),c,16)
    soft((.092,.239,.069),(.108,.104,.108),tint(c,1.12))
    soft((-.017,.133,.118),(.139,.086,.066),tint(c,.704))
    rod(b,(-.097,.114,-.014),(-.231,.263,-.029),.072,tint(c,.51),'feather',8,.047)
    rod(b,(.149,.211,.112),(.202,.174,.158),.033,'b17d3a',W,6,.007)
    for j in range(2):soft((.086+.046*j,.338,.065),(.035,.041,.026),'8e4133',8)
    cord(b,[(.114,.251,.171),(.139,.241,.164),(.16,.251,.152)],.008,PITCH,5)

def coop(b,far):
    with b.at((-.493,0,-.309)):
        for s in S:
            for t in S:
                foot(b,.495*s,.389*t,.122,.124,.773)
                if not far:
                    box(b,(s*.495,.151,t*.389),(.142,.084,.144),IRON,I)
        box(b,(0,.691,0),(1.184,.157,.982),DARK)
        if far:
            box(b,(0,1.142,0),(1.105,.788,.9),OAK)
            box(b,(0,1.006,.463),(.451,.526,.062),PITCH)
        else:
            b.colbox((0,.517,0),(1.123,2.034,.92))
            box(b,(0,1.131,-.418),(1.123,.803,.098),DARK)
            # Rear egg hatch. Strap hinges on the right, an oak turn button on the left.
            with b.at((0,1.137,-.471),(0,180,0)):
                for j in range(5):
                    box(b,((j-2)*.166,0,.027),(.161,.587,.071),pick(b,OAK,WOOD))
                for s in S:
                    box(b,(0,.287*s,.058),(.895,.084,.068),DARK)
                    box(b,(.337,.168*s,.082),(.329,.054,.039),IRON,I)
                    pin(b,.224,.168*s,.105,.02)
                    box(b,(.467,.168*s,.053),(.061,.104,.112),IRON,I)
                beam(b,(-.521,-.069,.091),(-.325,.03,.091),.058,.052,END)
                pin(b,-.469,-.044,.122)
            for j in range(4):
                y=.855+j*.184
                for s in S:
                    box(b,(s*.529,y,0),(.076,.178,.895),pick(b,OAK,WOOD))
                    box(b,(s*.395,y,.419),(.324,.176,.081),pick(b,OAK,'986e4e'))
            box(b,(0,1.424,.417),(.511,.188,.084),OAK)
            for s in S:
                box(b,(s*.249,1.074,.476),(.089,.628,.089),DARK)
                box(b,(s*.518,1.14,.46),(.087,.828,.093),DARK)
                pin(b,s*.518,.89,.509)
                pin(b,s*.25,1.302,.527)
            box(b,(0,1.362,.478),(.673,.099,.101),WOOD)
            straw(b,(0,.796,.318),(.249,.031,.226),24)
        b.extr([(-.624,1.481),(.624,1.481),(0,1.939)],1.01,W,DARK)
        for s in S:
            with b.at((s*.326,1.724,0),(0,0,-s*34)):
                if far:box(b,(0,0,0),(.834,.099,1.142),'605754')
                else:
                    b.colbox((0,0,0),(.824,.126,1.115))
                    box(b,(0,-.044,0),(.764,.095,1.152),WOOD)
                    for i in range(3):
                        for j in range(5):
                            with b.at(((i-1)*.254*s,.067-.028*i,(j-2)*.231),(0,0,-s*8)):
                                box(b,(0,0,0),(.344+b.r.uniform(-.032,.028),.049,.225),pick(b,'655a51','786858','514745'),'lightshingle')
        box(b,(0,1.992,0),(.134,.107,1.218),DARK)
        if not far:
            for s in S:
                beam(b,(s*.675,1.503,.583),(0,1.951,.583),.091,.064,WOOD)
                pin(b,s*.523,1.599,.617)
            box(b,(0,1.937,.59),(.112,.136,.074),DARK)
            pin(b,0,1.933,.63,.035)
        with b.at((.011,.353,.799),(45,-2,0)):
            box(b,(0,0,0),(.456,.076,1.135),WOOD)
            if not far:
                b.colbox((0,0,0),(.464,.109,1.135))
                for j in range(6):box(b,(0,.055,(j-2.5)*.181),(.407,.062,.065),OAK)
        with b.at((0,.796,.282)):hen(b,far,'c79458')
    for x,z,w,a in ((.625,.753,1.024,0),(.61,-.706,1.072,0),(1.102,.013,1.469,90),(.128,.415,.675,90)):
        with b.at((x,0,z),(0,a,0)):
            if far:
                box(b,(0,.19 if z>.7 else .337,0),(w,.38 if z>.7 else .676,.057),WOOD)
                continue
            b.colbox((0,.095,0),(w,1.18,.089))
            for y in ((.074,.249) if z>.7 else (.119,.527)):box(b,(0,y,0),(w,.062,.046),DARK)
            n=round(w/.158)
            for j in range(n):
                h=b.r.uniform(.318,.403) if z>.7 else b.r.uniform(.569,.716)
                box(b,((j+.48)*w/n-w*.5,h/2,.039),(.07,h,.049),pick(b,WOOD,OAK))
    for x,z in ((.128,.741),(1.115,.743),(1.116,-.71)):
        foot(b,x,z,.106,.104,.765)
    for x,z,a,c in ((.444,.459,-12,'c0a584'),(.847,.356,29,'ad7247')):
        with b.at((x,.116,z),(0,a,0)):
            if not far:b.rock((0,-.074,0),(.262,.124,.22),'thatch','a28051',2)
            hen(b,far,c)
            if not far:straw(b,(0,.037,0),(.157,.023,.142),10)

def out(b,name):
    b.even();b.save('tk_'+name,.42,20)
    count=lambda k:sum(len(d['p']) for ds in k.values() for d in ds)
    pts=np.concatenate([d['p'] for k in (b.k,b.detv) for d in k.get('s',[])]).reshape(-1,3)
    print(name,count(b.k)+count(b.detv),count(b.farv),len(b.col),np.round(pts.min(0),3),np.round(pts.max(0),3),flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for make in (stack,logs,plot,rack,casks,awning,trough,bench,sacks,coop):
        if args and make.__name__ not in args:continue
        b=B(427)
        make(b,False)
        with b.far():make(b,True)
        out(b,make.__name__)







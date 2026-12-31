"""Roadside histories. Run in Blender in background mode, optionally -- name ..."""
import os, sys, math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import B, norm
import numpy as np
from math import sin, cos, pi, degrees, atan2, hypot
V=np.array
W='planks'
M='brushed'
C='fabric'
P='paint'
S='flagstone'
D='302936'
iron='404453'
steel='818995'
edge='c3c5bb'
rust='965339'
brass='ce9050'
honey='f4c476'
oak='dbac83'
wood='ae795a'
red='a0292a'
teal='276361'
green='849645'
cream='ffe4ac'
soil='967153'
sides=(-1,1)
def ring(n):
    return [2*pi*i/n for i in range(n)]
def box(b,p,s,t=oak,m=W,**kw):
    b.box(p,s,m,t,**kw)
def rod(b,p,q,r,t=iron,m=M,e=None,n=8,soft=False,**kw):
    b.cyl(p,q,r,e,m,t,n,soft,**kw)
def beam(b,p,q,w,d,t=oak,m=W):
    x,y,z=V(q)-V(p)
    with b.at((V(p)+V(q))/2,(degrees(atan2(z,hypot(x,y))),0,-degrees(atan2(x,y)))):
        box(b,(0,0,0),(w,np.linalg.norm([x,y,z]),d),t,m)
def shape(b,pts,t=steel,m=M,n=10,smooth=True,sq=1,**kw):
    b.loft([(a[:3],a[3],a[-1]) for a in pts],m,t,n,smooth,sq=sq,**kw)
def turn(b,p,pr,t=steel,m=M,n=10,smooth=False,**kw):
    b.lathe(pr,m,t,n,c=p,smooth=smooth,**kw)
def path(b,pts,r,t=iron,m=M,n=6):
    b.loft([(a,r,r) for a in pts],m,t,n,False)
def hoop(b,p,rx,ry,r,t=brass,m=M,n=16,s=6):
    # Swept ring in XY, with true through hole and no end caps.
    def pt(a,h):
        return V(p)+[cos(a)*(rx+r*cos(h)),sin(a)*(ry+r*cos(h)),r*sin(h)]
    tris=[]
    for a in ring(n):
        for h in ring(s):
            u=a+2*pi/n
            v=h+2*pi/s
            A,B_,E,F=pt(a,h),pt(u,h),pt(u,v),pt(a,v)
            tris.extend([(A,B_,E),(A,E,F)])
    b.tri(tris,None,None,m,t)
def rim(b,p,r,a,t=brass,m=M,n=16,s=5):
    with b.at(p,(90,0,0)):
        hoop(b,(0,0,0),r,r,a,t,m,n,s)
def cut(b,p,profile,d,t,m=M):
    with b.at(p):
        b.extr(profile,d,m,t)
def peb(b,p,r,t=soil,m='gravel',sub=1):
    b.rock(p,r,m,t,sub=sub,flat=.84)
def scatter(b,p,w,d,n,t='bdac8d',size=.11):
    R=b.r.uniform
    for i in range(n):
        a=R(.3,1)*size
        peb(b,(p[0]+R(-w,w),p[1]+a*.21,p[2]+R(-d,d)),(a,a*R(.35,1),a*R(.6,1.6)),t)
def tuft(b,p,h=.3,n=8,colors=('778344','a3a452','c3ad66')):
    R=b.r.uniform
    with b.at(p):
        for a in ring(n):
            k=R(.54,1.25)*h
            with b.at((R(-.3,.3)*h,0,R(-.3,.3)*h),(R(6,62),degrees(a),R(-14,14))):
                rod(b,(0,-.12,0),(0,k,.09*k),k*.097,colors[b.r.integers(len(colors))],P,.001,3)
def dais(b,x,z,r,h,t='a09483',m='cliff',n=9):
    a,c=r
    shape(b,[(x,-1.24,z,a*.9,c*.9),(x,.02,z,a,c),(x,h*.74,z,a*.94,c*.95),(x,h,z,a*.78,c*.8)],t,m,n,False)
def stake(b,x,z,y,w,d=None,t=oak):
    box(b,(x,(y-1.25)/2,z),(w,y+1.25,d or w),t)
def lantern(b,p,k=1):
    with b.at(p,k=k):
        turn(b,(0,0,0),[(.105,0),(.156,.044),(.156,.084),(.12,.097)],iron)
        turn(b,(0,0,0),[(.11,.082),(.133,.32),(.126,.345)],'ffb441',P,8,emit=.96)
        turn(b,(0,0,0),[(.18,.336),(.18,.365),(.068,.457),(.051,.51)],iron, n=8)
        for y,r in [(.089,.129),(.333,.151),(.465,.069)]:
            rim(b,(0,y,0),r,.012,brass,n=10)
        for a in ring(6):
            with b.at(r=(0,degrees(a),0)):
                rod(b,(0,.08,.119),(0,.345,.142),.012,iron,n=5)
        hoop(b,(0,.568,0),.067,.078,.013,iron,n=10)
        b.mark('warm',(0,.228,0))
def chair(b,base=-1.24,far=False,t=oak):
    if far:
        box(b,(0,(base+.46)/2,0),(.48,.46-base,.46),wood)
        box(b,(0,.78,-.203),(.5,.68,.08),t)
        return
    for a in sides:
        x=a*.21
        for s in sides:
            y=.46 if s>0 else 1.13
            box(b,(x,(base+y)/2,s*.2),(.071,y-base,.074),t)
        box(b,(x,.205,0),(.05,.048,.4),wood)
    box(b,(0,.466,0),(.524,.078,.49),t)
    box(b,(0,.38,.18),(.45,.09,.071),wood)
    box(b,(0,1.016,-.2),(.44,.168,.05),t)
    box(b,(0,.72,-.2),(.117,.47,.045),wood)
    b.colbox((0,(base+.5)/2,0),(.5,.5-base,.46))
    b.colbox((0,.79,-.2),(.5,.68,.08))
def blade(b,L=1.05,trim=brass,far=False):
    # Point down, guard centred on the origin
    if far:
        box(b,(0,-L*.5+.14,0),(.093,L+.28,.052),edge,M)
        box(b,(0,0,0),(.48,.075,.076),trim,M)
        return
    shape(b,[(0,-L,0,.004,.002),(0,-L*.81,0,.042,.012),(0,-.1,0,.068,.019),(0,0,0,.057,.021)],edge,M,4,False)
    rod(b,(0,.012,0),(0,.296,0),.03,'673e34','leather')
    for a in sides:
        cut(b,(0,0,0),[(0,.044),(a*.214,.018),(a*.26,-.048),(a*.203,-.038),(0,-.019)],.064,trim)
    turn(b,(0,0,0),[(.038,.248),(.058,.285),(.056,.325),(.022,.362)],trim,n=8)
    with b.detail():
        for y in (.055,.108,.161,.214):
            rod(b,(0,y,0),(0,y+.011,0),.033,trim,n=7)
        for s in sides:
            rod(b,(0,0,s*.029),(0,0,s*.06),.059,iron,e=.031,n=6)
            rod(b,(0,-.07,s*.019),(0,-L*.78,s*.013),.009,iron,e=.003,n=4)
def shield(b,far=False,t=teal):
    prof=[(0,-.15),(-.437,.44),(-.49,1.055),(0,1.235),(.49,1.055),(.437,.44)]
    if far:
        b.extr(prof,.11,P,t)
        box(b,(0,.677,.061),(.129,.89,.036),brass,M)
        return
    b.extr(prof,.093,M,brass)
    cut(b,(0,.046,.057),[(x*.89,y*.91) for x,y in prof],.043,t,P)
    cut(b,(0,0,.081),[(0,.104),(-.055,.68),(0,1.182),(.055,.68)],.018,brass)
    for s in sides:
        for i in range(2):
            y=.61+i*.135
            cut(b,(0,y,.082),[(0,0),(s*.38,.21),(s*.285,.068),(0,-.073)],.019,honey)
        box(b,(s*.256,.64,-.065),(.062,.727,.043),wood)
    rod(b,(0,.67,.07),(0,.67,.117),.15,iron,n=10)
    rod(b,(0,.67,.117),(0,.67,.19),.119,brass,e=.038,n=10)
    with b.detail():
        for s in sides:
            for x,y in [(.413,.51),(.431,.79),(.454,1.03),(.218,1.113)]:
                rod(b,(x*s,y,.045),(x*s,y,.063),.017,iron,e=.012,n=5)
def helm(b,t=steel):
    # Gorget, round skull, black slit beneath brow, fluted bevor
    turn(b,(0,0,0),[(.178,0),(.14,.07),(.156,.24),(.117,.315),(.046,.359)],t,n=12,smooth=True)
    turn(b,(0,0,0),[(.163,.118),(.174,.204),(.156,.238)],'161521',n=12)
    turn(b,(0,0,0),[(.177,.202),(.177,.22),(.159,.23)],brass,n=12)
    shape(b,[(0,.012,.024,.137,.142),(0,.123,.049,.157,.158),(0,.157,.047,.165,.155)],t,M,10,False,.7)
    for s in sides:
        rod(b,(.14*s,.184,0),(.184*s,.184,0),.048,brass,e=.036)
        for i in range(3):
            x=s*(.034+.026*i)
            rod(b,(x,.063,.19-i*.006),(x,.122,.211-i*.006),.007,D,n=4)
    cut(b,(0,0,.167),[(-.03,.214),(0,.094),(.03,.214)],.055,brass)

def laststand(b,f):
    R=b.r.uniform
    for i in range(9):
        with b.at(r=(0,40*i,0)):
            with b.at((0,0,1.73),(R(-12,6),R(-6,6),R(-8,8))):
                shield(b,f,teal if i%3 else '344d56')
                if not f:
                    stake(b,0,-.074,.91,.089)
                    b.colbox((0,.35,0),(.93,1.25,.17))
            h=R(1.12,2.15)
            with b.at((-.32,0,1.5),(R(-9,13),0,R(-14,14))):
                if f: box(b,(0,h/2,0),(.065,h,.065),oak)
                else:
                    rod(b,(0,-1.31,0),(0,h,0),.046,oak,W)
                    rod(b,(0,h-.26,0),(0,h-.145,0),.053,iron)
                    for x in (-.02,.016):
                        rod(b,(x,h-.02,0),(x*1.45,h+R(.035,.21),0),.024,cream,W,.002,4)
    with b.at((-.28,0,-.42),(3,0,-11)):
        rod(b,(0,-1.3,0),(0,3.65,0),.089,wood,W,n=5 if f else 10)
        beam(b,(-.82,3.19,0),(.87,3.38,0),.083,.084,brass,M)
        with b.at((0,3.28,.062),(0,0,6)):
            if f: box(b,(0,-.68,0),(1.36,1.36,.065),red,C)
            else:
                for i in range(12):
                    x=(i-5.5)*.117
                    h=1.08+abs(x)*.59+R(-.25,.28)
                    z=.06*sin(i*1.3)
                    cut(b,(x,0,z),[(-.06,0),(.06,0),(.06,-h+.24),(-.04,-h)],.064,red if i%4 else '851e28',C)
                    box(b,(x,-.8+abs(x)*.63,z+.033),(.12,.092,.012),honey,C)
                    if i%2: hoop(b,(x,.009,-.023),.024,.09,.014,brass,n=8,s=4)
        if not f:
            b.colbox((0,1,0),(.19,4,.19))
            for y in (.3,2.03,3.45): rod(b,(0,y,0),(0,y+.13,0),.107,brass)
            for i in range(4):
                rod(b,(-.065+i*.04,3.64,0),(-.082+i*.05,3.72+R(.01,.27),0),.026,oak,W,.001,5)
    if f:
        rod(b,(.26,.506,.49),(.26,.646,.49),.044,'ffb637',P,e=.003,n=4,emit=1)
        return
    with b.at((.26,.324,.49),(180,162,0),1.18): helm(b)
    rim(b,(.26,.343,.49),.19,.021,brass)
    rod(b,(.26,.32,.49),(.26,.341,.49),.174,'17131a',n=16)
    p=(.26,.32,.49)
    rod(b,p,(.26,.528,.49),.045,cream,C,e=.041,n=12)
    for a in ring(6):
        x,z=.26+.04*cos(a),.49+.04*sin(a)
        rod(b,(x,R(.34,.5),z),(x,.524,z),.009,cream,C,e=.013)
    with b.detail():
        for i in range(8):
            a=i*pi/4
            x,z=.26+.043*cos(a),.49+.043*sin(a)
            rod(b,(x,.338,z),(x,.35,z),.042,'ecd2a3',C,.023,7)
    shape(b,[(.26,.52,.49,.008),(.26,.55,.49,.029),(.27,.604,.49,.015),(.251,.65,.49,.001)],'ffb637',P,8,emit=1)
    b.mark('look',(.26,.48,.49))
    b.mark('warm',(.26,.596,.49))
    scatter(b,(0,0,0),.85,.88,22)
def cart(b,f):
    # Wagon lying on its left cheek, the open load bed faces the lane
    R=b.r.uniform
    with b.at((-1,0,-1)):
        for x in (-1.29,1.29):
            rod(b,(x,-.1,-.239),(x,2.65,-.239),.134,wood,W,n=6)
            for y in (0,2.32):
                if f:
                    rod(b,(x,y,-.239),(x,y+.16,-.239),.83,wood,W,n=8)
                    continue
                with b.at((x,y,-.239)):
                    rim(b,(0,0,0),.762,.105,oak,W,20,6)
                    rim(b,(0,0,0),.859,.047,iron,M,20,5)
                    for a in ring(10):
                        with b.at(r=(0,degrees(a),0)):
                            box(b,(0,0,.408),(.085,.094,.704),wood)
                            rod(b,(0,.081,.767),(0,.117,.767),.026,iron,n=5)
                    turn(b,(0,0,0),[(.176,-.16),(.221,-.09),(.185,.118),(.171,.18)],iron)
                    rod(b,(0,.18,0),(0,.22,0),.128,brass,e=.11)
                    b.colbox((0,0,0),(1.42,.19,1.42))
        for s in sides:
            y=1.16+s*.835
            box(b,(0,y,-.22),(4.26,.167,.23),wood)
            if f: box(b,(0,y,.28),(4,.11,.56),teal,P)
            else:
                for j in range(5):
                    box(b,(0,y,.057+j*.111),(4.04,.098,.108),[teal,'356458',wood][j%3],P if j%3!=2 else W)
                for x in (-1.88,-.62,.62,1.88):
                    box(b,(x,y+s*.085,.172),(.12,.11,.845),wood)
                    for z in (.09,.493):rod(b,(x,y+s*.135,z),(x,y+s*.166,z),.037,brass,n=6)
                b.colbox((0,y,.14),(4.08,.18,.89))
        if f:
            box(b,(0,1.16,0),(4,1.7,.16))
            for y in (.62,1.73):
                beam(b,(1.78,y,-.25),(3.48,y,-.16),.162,.165)
                beam(b,(3.448,y,-.172),(3.673,y-.282,-.143),.113,.115,wood)
        else:
            for i in range(8):box(b,(0,.43+.207*i,0),(4,.2,.126),oak if i%2 else wood)
            b.colbox((0,1.16,0),(4,1.72,.25))
            for x in (-1.88,1.88):
                for i in range(4): box(b,(x,1.16,.106+i*.128),(.111,1.64,.122),oak)
            for y in (.62,1.73):
                beam(b,(1.66,y,-.25),(3.38,y,-.16),.136,.138)
                box(b,(3.25,y,-.16),(.19,.174,.178),iron,M)
                beam(b,(3.38,y,-.16),(3.68,y-.29,-.144),.108,.052,'6f3d29','leather')
                box(b,(3.687,y-.308,-.144),(.081,.026,.054),cream,'leather')
        with b.at((1.29,2.43,.642),(0,-6,0)):
            if f: box(b,(0,-.35,.06),(.56,.75,.13),red,C)
            else:
                shape(b,[(0,-.772,.09,.289,.099),(0,-.406,.067,.206,.073),(0,-.099,.048,.229,.106),(0,.048,0,.174,.14)],'bd3025',C,12,True,.57)
                shape(b,[(0,.008,-.116,.154,.154),(0,.092,-.061,.184,.146),(0,.175,.007,.09,.074)],red,C)
                for s in sides:
                    shape(b,[(s*.311,-.512,.118,.073),(s*.299,-.325,.115,.076),(s*.218,-.062,.043,.106),(s*.156,.004,0,.086)],red,C,9)
                    rod(b,(s*.311,-.54,.118),(s*.311,-.458,.118),.084,cream,C)
                    beam(b,(s*.16,.031,.104),(0,-.149,.161),.071,.045,cream,C)
                with b.detail():
                    for i in range(4):
                        y=-.183-i*.112
                        rod(b,(0,y,.127),(0,y,.18),.023,honey,n=8)
                b.mark('look',(0,-.27,.17))
        for i in range(5):
            if f:
                box(b,(-1.32+i*.65,.21,1.171),(.713,.443,1.81),'bc5a39','rooftile')
                for j in range(2):
                    with b.at(((i-2)*(1.06+.31*j),.052,2.55+j*.826+.257*sin(i)),(0,16*(i-2),0)):
                        box(b,(0,0,0),(.71,.151,1.204),rust if j else 'cd6642','redrock')
                continue
            for j in range(8):
                x=(i-2)*(.592+j*.134)+R(-.441,.441)
                z=.67+j*.436+R(-.23,.23)
                h=max(0,.54-j*.14)
                with b.at((x,h+.049,z),(R(-9,10),R(-56,56)+i*9-18,R(-10,10))):
                    box(b,(0,0,0),(.412,.083,.586),['ca613d','ae4028','de7744'][j%3],'redrock')
                    box(b,(-.171,.046,0),(.081,.066,.582),'d57046','redrock')
                if h>.05:box(b,(x,h/2,z),(.394,h,.567),rust,'rooftile')
            if not f:
                stake(b,(i-2)*.87,.48,.32,.119)
                for j in range(5):
                    peb(b,((i-2)*1.06+R(-.6,.6),.018,R(1.36,4.65)),(.132,.054,.174),'bc5637','redrock')
def gauntlet(b,f):
    # Palm hollow between rolled cuff, thenar plate and articulated knuckles
    R=b.r.uniform
    with b.at((0,0,-.36),(0,-12,0)):
        shape(b,[(0,-.39,0,1.82,2.02),(0,.35,0,2.06,2.05),(0,.74,0,1.75,1.85)],iron,M,8 if f else 16,False,.64)
        for s in sides:
            shape(b,[(s*1.3,.26,-1.96,.72,.44),(s*1.67,.61,-.45,.63,.63),(s*1.76,.68,1.45,.418,.494)],steel,M,6 if f else 12,False)
        for j in range(1 if f else 3):
            z=-1.58-j*.87
            with b.at((0,.41,z if not f else -2.53),(0,0,0)):
                hoop(b,(0,0,0),1.68+.27*j,1.51+j*.242,.88 if f else .552,iron if j%2 else '616772',M,8 if f else 16,4 if f else 8)
                if not f:
                    hoop(b,(0,0,-.374),1.95+.27*j,1.78+j*.242,.117,brass,M,16)
                    for a in ring(14)[:8]:
                        x,y=(2.02+.27*j)*cos(a),(1.85+.242*j)*sin(a)
                        rod(b,(x,y,-.21),(x*1.08,y*1.08,-.23),.099,brass,e=.063)
                    b.colbox((0,1.64+.23*j,0),(2.86,.7,.98))
                    for s in sides:b.colbox((s*(1.63+.24*j),.56,0),(.84,1.83,.92))
        for i,(x,l,ang) in enumerate([(-1.56,2.45,-19),(-.53,3.13,-6),(.53,3.5,7),(1.56,3.12,21),(1.87,2.66,64)]):
            with b.at((x,.39,1.35 if i<4 else -.69),(0,ang,0)):
                h=[1.22,1.85,2.59,2.11,1.47][i]
                pts=[(0,0,-.36),(0,.14,l*.41),(0,h*.39,l*.79),(0,h,l*.884)]
                if f:
                    shape(b,[(*pts[j],.51 if j<3 else .34) for j in (0,2,3)],steel,M,5,False)
                    continue
                for j in range(3):
                    a,c=V(pts[j]),V(pts[j+1])
                    v=norm(c-a)
                    r=.513-.05*j
                    rod(b,a-v*.078,c+v*.09,r,iron,e=r*.88)
                    shape(b,[(*(a+v*.063),r*1.12,r*1.049),(*(.32*a+.68*c),r,r),(*(c+.18*v),r*.83,r*.83)],['757984','646978','828490'][j],M,10,False,.61)
                    rod(b,a+v*.069,a+v*.16,r*1.27,brass if j==2 else '3d414d',n=10)
                    for s in sides:
                        p=a+v*.23+[s*r,0,0]
                        rod(b,p-[s*.12,0,0],p+[s*.09,0,0],.131,brass,e=.081)
                    with b.at((a+c)/2,(degrees(atan2(v[2],v[1])),0,0)):
                        b.colbox((0,0,0),(r*2,np.linalg.norm(c-a),r*2))
                tip=V(pts[-1])
                v=norm(tip-V(pts[-2]))
                rod(b,tip-.203*v,tip-.091*v,.456,brass,n=10)
                rod(b,tip-.071*v,tip+.193*v,.393,iron,e=.271,n=10)
                rod(b,tip+.19*v,tip+.321*v,.274,steel,e=.112,n=10)
                if i in (0,3,4):
                    y,z=pts[2][1:]
                    for j in range(9):
                        peb(b,(-.51+R(-.09,.09),y+.12-j*.044,z+R(-.08,.08)),(.111,.136,.095),cream,'fur',2)
                    with b.detail():
                        for j in range(8):
                            x=-.485+R(-.11,.11)
                            path(b,[(x,y+.105,z+.04),(x-.024,y-.12,z+.118),(x,y-.278,z+.108),(x-.037,y-.362,z+.093)],.012,cream,'fur',4)
                    if i==3:b.mark('look',(-.53,y,z))
        if f:
            box(b,(0,.681,3.296),(4.88,.28,.199),oak)
            box(b,(-2.91,.216,1.599),(.654,.682,1.744),wood)
            for x in (-1.29,.02,1.64):
                stake(b,x,3.31,1.228,.101)
            return
        b.colbox((0,-.26,0),(3.7,1.95,3.84))
        for x,z,ang in [(-1.29,3.34,-10),(.08,3.68,0),(1.54,3.63,15),(3.1,1.79,46),(-3,-.15,-26)]:
            with b.at((x,0,z),(0,ang,0)):
                for s in sides:stake(b,s*.63,0,1.23,.093)
                for j in range(5):
                    beam(b,(-.83,.24+j*.191,0),(.83,.195+j*.194,0),.082,.069,oak if j%2 else wood)
                beam(b,(-.59,.19,.06),(.6,1.09,.06),.068,.05)
                b.colbox((0,.482,0),(1.44,1.3,.1))
        with b.at((-2.98,0,1.58),(0,-66,0)):
            for s in sides:
                stake(b,s*.72,0,.57,.17,.64,wood)
                box(b,(0,.38,s*.264),(1.64,.39,.078))
            box(b,(0,.309,0),(1.6,.071,.47),'517579',P)
            b.colbox((0,.18,0),(1.72,.74,.64))
        for i in range(16):tuft(b,(R(-2.48,2.2),0,R(3.56,4.5)),.32)
def duel(b,f):
    R=b.r.uniform
    for s in sides:
        with b.at((s*.54,0,s*.048),(0,-s*69,0)):
            t='566270' if s==1 else '91826b'
            trim=brass if s==1 else 'abae9e'
            if f:
                box(b,(0,.461,0),(.5,1.01,.476),iron,M)
                rod(b,(0,.83,0),(0,1.55,.316),.373,t,e=.28,n=6)
                rod(b,(0,1.47,.406),(0,1.87,.43),.198,t,n=6)
                for a in sides:
                    rod(b,(a*.346,1.438,.185),(a*.357,1.027,.276),.163,t,e=.111,n=6)
            else:
                b.colbox((0,.46,0),(.67,1.36,.473))
                b.colbox((0,1.24,.221),(.72,1.04,.53))
                for a in sides:
                    with b.at((a*.177,0,a*.135),(0,a*19,0)):
                        shape(b,[(0,-.084,.051,.126,.213),(0,.124,.048,.121,.191),(0,.183,-.008,.105,.092)],iron,M,10,False,.65)
                        shape(b,[(0,.101,0,.087,.089),(0,.36,.075,.119,.13),(0,.534,.101,.099,.105)],t)
                        shape(b,[(0,.45,.116,.117),(0,.539,.139,.146),(0,.627,.128,.115)],trim,M,8,False)
                        rod(b,(0,.55,.086),(0,.907,.011),.125,t,e=.158,n=10)
                with b.at((0,.84,0),(24,0,0)):
                    shape(b,[(0,-.072,0,.246,.196),(0,.26,0,.22,.173),(0,.477,.032,.314,.237),(0,.637,0,.271,.181),(0,.711,0,.161,.145)],t,M,12,False,.78)
                    for j in range(5):
                        y=j*.072-.096
                        shape(b,[(0,y,0,.309-.015*j,.248-.011*j),(0,y+.084,0,.287-.015*j,.231-.011*j)],iron if j!=3 else trim,M,10,False,.68)
                    for a in sides:
                        shape(b,[(a*.335,.408,0,.164),(a*.323,.617,0,.19),(a*.294,.74,0,.137),(a*.285,.776,0,.062)],t,M,10,False)
                        rod(b,(a*.335,.464,0),(a*.335,.514,0),.178,trim,n=10)
                        rod(b,(a*.33,.425,0),(a*.368,.119,.06),.116,iron,e=.092)
                        rod(b,(a*.368,.154,.06),(a*.364,.051,.344),.112,t,e=.082,n=10)
                        peb(b,(a*.364,.05,.384),(.098,.09,.106),iron,M,2)
                        for j in range(4):
                            box(b,(a*(.306+j*.038),.049,.449),(.036,.097,.048),t,M)
                        for j in range(14):
                            peb(b,(a*.339+R(-.106,.106),.701+R(-.035,.049),R(-.079,.074)),(.084,.048,.065),green,'grass')
                        for j in range(6):
                            x=a*.438
                            z=R(-.111,.111)
                            rod(b,(x,.68,z),(a*.519,R(.19,.59),z),.034,green,'grass',.004,5)
                with b.at((0,1.472,.341),(17,0,0),1.07):helm(b,t)
                for i in range(13):
                    x,z=R(-.32,.32),R(-.29,.27)
                    peb(b,(x,.06,z),(.138,R(.097,.261),.116),green,'grass')
                    if i%2==0:tuft(b,(x,0,z),.31)
                dais(b,0,0,(.58,.49),.091,'91836a')
        with b.at((s*.268,1.023,s*.221),(0,0,-s*109)):
            blade(b,1.68,brass if s>0 else edge,f)
    if f:
        rod(b,(0,1.8,0),(0,1.906,0),.169,wood,W,e=.225,n=6)
        return
    with b.at((0,1.759,.045)):
        turn(b,(0,0,0),[(.071,-.053),(.196,.051),(.208,.109),(.146,.118),(.112,.067)],wood,W,13)
        for j in range(4):
            rim(b,(0,.036+j*.022,0),.19+j*.006,.013,oak if j%2 else wood,W,16,4)
        for i in range(57):
            with b.at(r=(R(-16,16),R(0,360),0)):
                rod(b,(-.149,.068,.157),(.144,.092,.147),.013,oak if i%3 else wood,W,e=.007,n=5)
        for x,z in [(-.063,.021),(.045,.036),(.013,-.052)]:
            shape(b,[(x,.068,z,.022),(x,.118,z,.043),(x,.159,z,.036),(x,.19,z,.013)],'a4ded1',P,9)
        b.mark('look',(0,.115,.017))

def table(b,f):
    R=b.r.uniform
    for i in range(3):
        x=(i-1)*1.74
        if f:
            box(b,(x,.78,0),(1.74,.15,1.36))
            box(b,(x,-.15,0),(.18,1.82,1.22),wood)
            continue
        for j in range(6):box(b,(x,.795,(j-2.5)*.22),(1.736,.105,.216),oak if j%3 else 'cc9872')
        for s in sides:
            stake(b,x,s*.474,.77,.15)
            beam(b,(x,.285,s*.47),(x,.739,s*.11),.1,.09,wood)
        box(b,(x,.691,0),(.2,.109,1.26),wood)
        b.colbox((x,.76,0),(1.74,.17,1.32))
        b.colbox((x,.156,0),(.2,1.1,1.14))
    box(b,(0,.856,0),(5.24,.014,.396),red,C)
    if not f:
        for s in sides:
            box(b,(0,.865,s*.164),(5.24,.009,.014),honey,C)
            box(b,(s*2.626,.551,0),(.025,.634,.396),red,C)
            box(b,(s*2.642,.3,0),(.009,.025,.396),honey,C)
        for j in range(10):
            for s in sides:
                x=s*2.629
                rod(b,(x,.241,(j-4.5)*.037),(x,.163+.014*sin(j*2.41),(j-4.5)*.037),.011,honey,C,.006,4)
        for x in (-1.45,-.278,1.31):
            turn(b,(x,.867,0),[(.091,0),(.147,.052),(.129,.233),(.061,.279),(.057,.364),(.079,.396)],'446b69',P,10,True)
            hoop(b,(x+.121,1.08,0),.086,.092,.022,brass,n=10,s=4)
            rod(b,(x,1.258,0),(x,1.271,0),.054,D,P)
    for i in range(12):
        x=(i%6-2.5)*.826
        s=1 if i<6 else -1
        last=i==3
        z=.661 if last else R(1.195,1.96)
        with b.at((x,0,z*s),(0,(180 if s==1 else 0)+(0 if last else R(-34,34)),0)):
            chair(b,far=f,t='ba8862')
            if f and i<6:box(b,(0,.969,-.249),(.181,.139,.032),'71432d',W)
        if not f:
            with b.at((x,.85,s*.44),(0,0 if s==1 else 180,0)):
                turn(b,(0,0,0),[(.121,0),(.183,.038),(.179,.053),(.122,.023)],'ece3c3',P,12)
                rim(b,(0,.049,0),.174,.006,teal,n=12,s=3)
                turn(b,(-.244,0,-.106),[(.054,0),(.029,.025),(.022,.067),(.049,.076),(.064,.17),(.049,.17),(.039,.119)],brass,M,8)
                rod(b,(-.244,.17,-.106),(-.244,.174,-.106),.049,'5a1a29',P)
                if last:
                    with b.detail():
                        for a in ring(3):
                            peb(b,(.044*cos(a),.056,.053*sin(a)),(.044,.042,.037),'792a41',P,2)
                box(b,(.232,.012,0),(.026,.023,.243),edge,M)
                box(b,(.232,.018,.1),(.037,.031,.104),iron,M)
    if f:box(b,(.413,1.06,.116),(.206,.433,.196),'ffaf32',P,emit=.91)
    else:
        lantern(b,(.413,.87,.104),.894)
        b.mark('look',(.413,1.05,.104))
def ram(b,f):
    R=b.r.uniform
    with b.at((-2.43,0,-.64)):
        def limb(points,t='b8a492'):
            shape(b,points,t,'bark',4 if f else 10,False)
        limb([(0,-1.31,0,1.52),(.19,.5,0,1.243),(-.19,2.29,0,1.068),(-.49,3.86,-.28,.76),(.16,5.71,-.47,.52),(-.03,6.76,-.19,.37),(.48,8.02,-.43,.046)])
        branches=[
            [(-.4,3.1,0,.569),(-1.86,4.1,.42,.41),(-2.31,5.44,.33,.263),(-2.12,6.5,.58,.029)],
            [(-2.23,5.14,.36,.224),(-3.46,5.47,.66,.145),(-3.97,6.19,.12,.025)],
            [(-.1,4.53,-.25,.46),(1.16,5.27,-.67,.336),(2.8,5.34,-.925,.231),(3.78,6.43,-.86,.052)],
            [(1.08,5.19,-.67,.25),(1.89,6.49,-.931,.171),(1.76,7.173,-.548,.016)],
            [(.09,6.13,-.34,.226),(-1.059,7.296,-.71,.124),(-1.249,8.1,-.98,.019)],
            [(-.39,3.29,-.18,.41),(-.221,4.305,-1.47,.312),(-1.26,5.95,-2.164,.049)],
            [(-.34,3.905,.099,.38),(.069,4.266,1.316,.19),(.925,5.68,1.71,.03)]]
        for j,pts in enumerate(branches):
            limb(pts)
            if not f:
                x,y,z,r=pts[-2]
                for i in range(3):
                    a=R(0,6.28)
                    limb([(x,y,z,r*.49),(x+cos(a)*.59,y+.475,z+sin(a)*.58,.072),(x+cos(a)*.927,y+R(.73,1.65),z+sin(a)*.76,.008)],'d3bd96')
        for a in ring(4 if f else 11):
            with b.at(r=(0,degrees(a),0)):
                limb([(0,-.26,R(1.96,3.32),.189),(0,.379,1.39,.4),(0,1.57,.77,.404)],'98816c')
                if not f:
                    tuft(b,(0,.02,1.61),.563)
                    scatter(b,(0,0,2.14),.34,.57,6,size=.167)
        if not f:
            b.colbox((-.12,1.32,0),(1.96,4.97,1.817))
            # callus lips climbing over the bronze
            for s in sides:
                limb([(.46,.188,s*.77,.349),(1.03,.99,s*.56,.209),(.627,1.711,s*.59,.17),(.649,2.322,s*.48,.266),(-.183,3.355,s*.496,.156)],'ce9e75')
                for i in range(5):
                    limb([(R(.32,.73),2.63,s*.583,.076),(R(.016,.459),3.363,s*.52,.048),(R(-.4,.1),4.722,s*.446,.014)],'dac3a2')
    with b.at((-1.59,1.59,-.64),(0,-16,-9)):
        rod(b,(1,0,0),(6.66,0,0),.456,oak,'bark',.361,6 if f else 14)
        if not f:
            for x in (1.99,4.62,6.38):
                for a in ring(3):
                    with b.at((x,0,0),(degrees(a),0,0)):
                        beam(b,(0,.388,0),(.514,.403,.135),.021,.038,'764438',W)
            b.colbox((3.41,0,0),(6.87,.81,.818))
            for i in range(6):
                x=1.802+.876*i
                r=.51-i*.016
                rod(b,(x,0,0),(x+.174,0,0),r,iron,n=12)
                for a in ring(9):
                    rod(b,(x+.083,r*.91*sin(a),r*.91*cos(a)),(x+.083,r*1.08*sin(a),r*1.08*cos(a)),.046,brass,e=.032,n=5)
                if i%2:
                    box(b,(x+.079,-.316,0),(.164,.158,2.016),wood)
                    for s in sides:rod(b,(x+.079,-.316,s*.735),(x+.079,-.316,s*1.1),.115,iron)
        if f:
            for x in (2.68,5.405):box(b,(x,0,0),(.202,.92,.92),iron,M)
        bronze='b07643'
        shape(b,[(-.46,-.18,0,.354),(.093,-.068,0,.564,.565),(.571,.115,0,.778,.713),(1.147,.181,0,.721,.687),(1.686,0,0,.493,.49)],bronze,M,7 if f else 14,False)
        for s in sides:
            if f:
                rod(b,(.844,.361,s*.424),(1.16,.432,s*.899),.515,brass,n=5)
                continue
            with b.at((1.04,.312,s*.74),k=(1,1,s)):
                pts=[]
                for j in range(18):
                    a=2.361-j*.397
                    r=.86-j*.038
                    pts.append((r*cos(a),r*sin(a),j*.024,.229-j*.011))
                shape(b,pts,brass,M,10,False)
                for j in range(1,16):
                    p=V(pts[j][:3])
                    d=norm(V(pts[j+1][:3])-V(pts[j-1][:3]))
                    rod(b,p-.028*d,p+.028*d,pts[j][3]*1.121,'764733',n=9)
                peb(b,(-.728,-.225,.168),(.187,.113,.1),D,M,2)
                peb(b,(-.73,-.236,.246),(.071,.056,.055),'71ada0',P,2)
                shape(b,[(-1.46,-.54,-.262,.163),(-1.31,-.42,-.084,.287),(-.815,-.27,-.031,.331),(-.489,-.151,-.168,.241)],bronze,M,9,False)
                beam(b,(-.924,-.17,.198),(-.552,-.031,.19),.067,.128,brass,M)
                if s==1:
                    shape(b,[(-.753,-.577,.317,.021),(-.753,-.517,.34,.045),(-.736,-.245,.289,.013)],'f8a533',P,8,emit=.27)
                    b.mark('look',(-.736,-.324,.318))
def furrow(b,f):
    R=b.r.uniform
    # a six metre forged oval, sitting in the last gouge
    with b.at((0,.732,-1.94),(7,-14,-17)):
        hoop(b,(0,0,0),2.62,1.773,.38,'565568',M,14 if f else 32,5 if f else 12)
        if not f:
            for a in ring(20):
                with b.at((2.62*cos(a),1.773*sin(a),0),(0,0,degrees(atan2(1.773*cos(a),-2.62*sin(a))))):
                    b.colbox((0,0,0),(.833,.699,.702))
                    if a<pi:
                        rod(b,(-.081,0,0),(.081,0,0),.398,rust if a>2 else iron,n=12)
                        rod(b,(0,0,.35),(0,0,.459),.064,brass,e=.041,n=6)
            for a in [.06,.142,.224,.306,.388]:
                with b.at((-2.62*cos(a),1.773*sin(a),0),(0,0,-degrees(a)*1.43)):
                    rod(b,(0,-.038,0),(0,.038,0),.412,wood,'leather',n=16)
    for s in sides:
        for j in range(4):
            z=-2.82+j*2.32
            x=s*(1.041 if j>1 else 2.036)
            if f:box(b,(x,-.124,z),(.865,.62,2.49),soil,'dirt')
            else:
                dais(b,x,z,(.881,1.65),R(.29,.543),soil,'dirt')
                for i in range(7):
                    peb(b,(x+R(-.794,.794),.256,z+R(-1.197,1.198)),(.317,.293,.414),wood if i%2 else soil,'dirt')
        if f:
            for j in range(4):
                z=-4.051+j*2.716
                x=s*(4.122 if j<2 else 3.018)
                box(b,(x,.008,z),(2.21,.308,2.751),'a49655','dirt')
            continue
        for j in range(3):
            for i in range(9):
                z=-5.06+i*1.294
                x=s*(2.02+j*.813+1.453*math.exp(-((z+1.89)/2.65)**2))
                dais(b,x,z,(.409,.934),.165,'987344','dirt',6)
                for k in range(2):tuft(b,(x,.138,z+k*.52),.484,5)
    if f:return
    for j in range(5):
        dais(b,0,-3.4+j*2.04,(1.39,1.43),.043,'533c34','dirt')
        scatter(b,(0,.036,-3.4+j*2.04),.64,.854,9,soil,.156)
    with b.at((-.855,2.829,-1.023),(0,-14,-13)):
        shape(b,[(.184,-1.97,.169,.041),(-.049,-1.19,.158,.048),(.043,-.718,.12,.045),(0,.058,0,.048)],oak,W,8)
        for y in (-.71,-1.382):
            rod(b,(-.022,y,.127),(-.291,y,.21),.043,wood,W)
        for i in range(8):
            a=i/8
            c=(i+1)/8
            def xy(u,v):return (1.36*u,.071+.103*u-.578*u*u-v*(1-u*.943))
            cut(b,(0,0,.011),[xy(a,0),xy(c,0),xy(c,.208),xy(a,.208)],.054,edge)
            beam(b,(*xy(a,0),0),(*xy(c,0),0),.049,.074,iron,M)
        path(b,[(0,.031,0),(0,.208,-.281),(0,.185,-.709),(0,-.053,-.957)],.038,iron)
        rod(b,(0,-.226,0),(0,.081,0),.066,iron)
        b.mark('look',(.346,-.465,.056))
def wellhouse(b,f):
    R=b.r.uniform
    if f:
        rod(b,(0,-1.23,0),(0,1.165,0),1.513,'a59c88',S,n=12)
        shape(b,[(0,1.145,0,1.68),(0,1.959,0,.477)],wood,W,10,False)
        for a in range(4):
            with b.at(r=(0,a*90+45,0)):
                beam(b,(0,1.204,1.643),(0,1.956,.272),.131,.106,iron,M)
    else:
        for j in range(4):
            for a in ring(13):
                with b.at(r=(0,degrees(a)+13*(j%2),0)):
                    bottom=-1.24 if j==0 else j*.286
                    k=1.068 if j==3 else 1
                    b.prism([(-.266,1.061),(.266,1.061),(.376,1.466*k),(-.376,1.466*k)],bottom,(j+1)*.286-.008,S,['c3bda9','958f87','b2a597'][b.r.integers(3)])
                    if j==2:b.colbox((0,.06,1.28),(.69,2.6,.48))
                    if j==0:
                        scatter(b,(0,0,1.54),.267,.14,6)
                        if a<4:tuft(b,(0,0,1.61),.382)
        for j in range(11):
            z=(j-5)*.251
            x=math.sqrt(2.69-z*z)
            h=.606*(1-(z/1.516)**2)
            for s in sides:
                beam(b,(0,1.171+h,z),(s*x,1.167,z),.137,.243,[wood,oak,'bd906b'][b.r.integers(3)])
                for dz in sides:
                    y=1.238+h*.158
                    rod(b,(s*x*.852,y,z+dz*.071),(s*x*.852,y+.06,z+dz*.071),.032,iron,n=6)
            b.colbox((0,1.101,z),(x*2,.206+h,.252))
        for s in sides:
            for a in sides:
                with b.at((a*1.191,0,s*.959)):
                    stake(b,0,0,1.403,.147)
                    box(b,(0,1.305,0),(.168,.097,.171),iron,M)
        for a in (-39,39):
            with b.at(r=(0,a,0)):
                for j in range(-10,11):
                    x=j*.159
                    y=1.956-.364*abs(x)-.213*max(0,abs(x)-1.29)
                    with b.at((x,y,0),(0,0,(20 if j<0 else -20))):
                        with b.at(r=(85*(j%2),0,0)):hoop(b,(0,0,0),.109,.061,.021,iron,M,8,4)
    with b.at((.097,1.917,-.068),(10,0,-9)):
        if f:
            rod(b,(0,0,0),(0,.409,0),.729,'bfb19b','cliff',n=16)
            return
        for i in range(22):
            with b.at(r=(0,360*i/22,0)):
                b.prism([(-.019,.132),(.019,.132),(.105,.731),(-.105,.731)],0,.411,'cliff','c4b7a1' if i%5 else 'afa38f')
                if i%2:box(b,(0,.409,.518),(.031,.01,.39),'796f66',S)
        b.colbox((0,.192,0),(1.245,.403,1.26))
    for s in sides:
        # dark binding plates on the staves
        for j in range(9):
            z=(j-4)*.251
            x=math.sqrt(2.69-z*z)
            h=.606*(1-(z/1.516)**2)
            with b.at((s*x*.852,1.238+h*.158,z),(0,0,-s*degrees(atan2(h,x)))):
                box(b,(0,0,0),(.127,.033,.198),iron,M)
    # a nail being levered out, splinters around it
    with b.at((.48,1.44,1.029),(8,0,-26)):
        rod(b,(0,-.07,0),(0,.236,0),.024,iron)
        rod(b,(0,.21,0),(0,.249,0),.059,rust,n=7)
        with b.detail():
            for i in range(6):
                rod(b,(0,0,0),(R(-.212,.18),R(.051,.153),R(-.068,.071)),.028,cream,W,.001,4)
        b.mark('look',(0,.17,0))

def graves(b,f):
    R=b.r.uniform
    for j in range(8):
        x=(j-3.5)*1.532
        with b.at((x,0,0),(0,R(-4,4),0)):
            if j<7:
                if f:box(b,(0,-.473,0),(1.15,1.51,2.36),soil,'dirt')
                else:
                    dais(b,0,0,(.692,1.41),.337,soil,'dirt',11)
                    for a in ring(21):
                        peb(b,(.599*cos(a),.172,1.227*sin(a)),(.156,R(.093,.211),.219),'aea18d','gravel')
                    for i in range(3):tuft(b,(R(-.46,.46),.229,R(-.937,.867)),.308)
                    b.colbox((0,-.4,0),(1.11,1.465,2.26))
                with b.at((0,R(1.046,1.319),-.627),(R(-7,9),R(-30,30),R(-10,10)),1.186):
                    blade(b,1.161,brass if j%3 else steel,f)
                    if f:box(b,(.167,-.155,0),(.087,.382,.044),red,C)
                    if not f:
                        box(b,(0,-1.556,-.035),(.051,1.603,.053),iron,M)
                        b.colbox((0,-.51,0),(.101,1.56,.098))
                        with b.at((.129,0,0),(3,0,-16)):
                            cut(b,(0,0,.046),[(-.051,.023),(.042,.023),(.086,-.46),(-.024,-.341)],.025,red,C)
            else:
                # Soil rim above grade makes a dark open cut without terrain edits.
                box(b,(0,-.595,0),(1.114,1.25,2.094),'302326','dirt')
                for s in sides:
                    if f:box(b,(s*.57,0,0),(.235,.52,2.476),soil,'dirt')
                    else:
                        stake(b,s*.568,0,.256,.154,2.298,soil)
                        stake(b,0,s*1.114,.232,1.223,.174,soil)
                        for i in range(11):
                            peb(b,(s*.624,.155,i*.213-1.087),(.153,R(.148,.272),.191),soil,'dirt')
                        for i in range(5):peb(b,(i*.235-.47,.134,s*1.148),(.176,.199,.173),soil,'dirt')
                if f:
                    box(b,(.743,.821,-.621),(.085,1.751,.085),oak)
                    continue
                dais(b,.872,-.072,(.451,1.216),.576,'ab805f','dirt')
                scatter(b,(.891,.481,-.114),.224,.719,15,soil,.176)
                with b.at((.747,0,-.293),(6,-26,-11)):
                    rod(b,(0,-1.284,0),(0,1.488,0),.039,oak,W)
                    cut(b,(0,0,.034),[(0,.247),(-.164,.396),(-.159,.681),(.159,.681),(.164,.396)],.048,steel)
                    rod(b,(0,.494,0),(0,.793,0),.056,iron)
                    hoop(b,(0,1.592,0),.131,.143,.032,iron,n=12)
                    rod(b,(-.104,1.691,0),(.104,1.691,0),.039,wood,W)
                with b.at((.396,.333,1.137),(0,16,0)):
                    for i in range(4):
                        box(b,(.012*i,i*.053,0),(.573-.022*i,.077,.368),teal if i%2 else '253f48',C)
                        box(b,(-.139,i*.053,.179),(.034,.05,.019),brass,C)
                    rim(b,(.065,.208,.053),.079,.012,brass,n=12)
                    rod(b,(-.021,.224,.097),(.142,.224,.027),.009,honey,n=6)
                    for a in range(11):
                        rod(b,(-.233+a*.048,.128,.158),(-.246+a*.048,.021,.216),.009,brass,C,n=4)
                    b.mark('look',(.065,.213,.053))
def gallows(b,f):
    R=b.r.uniform
    for i,(x,z,h) in enumerate([(0,0,.816),(-1.552,.16,.636),(1.398,-.184,.554),(-.341,-1.449,.616),(-.262,1.254,.537)]):
        if f:box(b,(x,-.387,z),(2.39,1.914,2.144),soil,'dirt')
        else:
            dais(b,x,z,(1.47,1.39),h,'99865f','dirt',12)
            b.colbox((x,(h-1.2)/2,z),(2.06,1.2+h,2.067))
            for a in ring(12):
                peb(b,(x+1.249*cos(a),.129,z+1.14*sin(a)),(.381,R(.271,.49),.37),'a69a81','mossrock')
                tuft(b,(x+1.28*cos(a),.396,z+1.203*sin(a)),.42,6)
    stake(b,-.955,0,4.867,.327,.348,wood)
    box(b,(.139,4.463,0),(3.476,.309,.352),oak)
    beam(b,(-.962,3.042,0),(.412,4.46,0),.212,.23,wood)
    for s in sides:beam(b,(-.955,.152,s*1.306),(-.955,2.239,0),.179,.197)
    rod(b,(1.216,4.466,0),(1.216,3.191,0),.039,oak,'leather',n=5)
    if f:
        box(b,(1.216,2.718,0),(.412,.524,.412),'ffb437',P,emit=.87)
        rod(b,(1.216,2.961,0),(1.216,3.235,0),.317,iron,e=.051,n=6)
        rod(b,(1.216,2.311,0),(1.216,2.474,0),.187,iron,e=.235,n=6)
        return
    b.colbox((-.955,1.821,0),(.365,6.13,.361))
    for y in (1.108,2.308,3.019,4.722):
        box(b,(-.955,y,0),(.376,.114,.393),iron,M)
        rod(b,(-.955,y,.19),(-.955,y,.239),.042,brass,e=.031,n=6)
    for x in (-1.335,1.676):box(b,(x,4.463,0),(.126,.356,.403),iron,M)
    for i in range(7):
        rim(b,(1.216,3.418+.051*i,0),.067,.031,wood,'leather',10,4)
        with b.at((1.07+.05*i,4.462,0),(0,90,0)):
            hoop(b,(0,0,0),.224,.194,.027,wood,'leather',8,4)
    with b.at((1.216,3.282,0),(0,90,0)):
        hoop(b,(0,0,0),.063,.121,.019,iron,n=10)
    lantern(b,(1.216,2.303,0),1.481)
    with b.at((.774,.813,.346),(0,32,0),1.206):
        shape(b,[(0,0,.05,.111,.214),(0,.069,.058,.109,.22),(0,.151,.008,.091,.156),(0,.219,-.061,.084,.114),(0,.341,-.067,.119,.121)],'84442c','leather',12,True,.72)
        shape(b,[(0,-.016,.061,.114,.217),(0,.035,.061,.119,.226)],D,'leather',12,False,.68)
        turn(b,(0,.307,-.068),[(.131,0),(.145,.077),(.104,.066)],wood,'leather',12)
        rod(b,(0,.381,-.068),(0,.398,-.068),.105,D,'dirt',n=12)
        for j in range(4):
            for s in sides:
                rod(b,(s*.069,.209-j*.02,.048+j*.042),(s*.069,.254-j*.022,.076+j*.041),.016,brass,n=6)
            y,z=.256-j*.022,.076+j*.041
            path(b,[(-.072,y,z),(0,y+.026,z+.031),(.072,y+.003,z)],.011,cream,C,6)
        for j in range(9):
            x,y,z=R(-.241,.241),R(.51,.891),R(-.183,.09)
            rod(b,(0,.327,-.069),(x,y,z),.009,green,P,n=5)
            with b.at((x,y,z),(R(-61,26),R(-71,66),0)):
                for a in ring(5):
                    peb(b,(.038*cos(a),.038*sin(a),0),(.034,.036,.017),cream if j%3 else 'e48b36',P)
                peb(b,(0,0,.013),(.028,.029,.02),brass,P)
        tuft(b,(0,.356,-.067),.274,13)
        b.mark('look',(0,.299,0))
def pyre(b,f):
    R=b.r.uniform
    coal='342b30'
    for j,a in enumerate(ring(12)):
        h=R(1.278,3.624)
        with b.at(r=(0,degrees(a),0)):
            with b.at((0,0,3.476),(R(-17,15),0,R(-16,16))):
                rod(b,(0,-1.4,0),(0,h,0),.315,coal,'bark',.206,5 if f else 9)
                if not f:
                    b.colbox((0,h/2-.426,0),(.451,h+1.087,.45))
                    for i in range(6):
                        x,z=.124*cos(i),.124*sin(i)
                        rod(b,(x,h-.49,z),(x*1.43,h+R(.048,.672),1.43*z),.093,coal,'bark',.004,5)
                    for y in (.528,h*.76):
                        rod(b,(0,y,0),(0,y+.144,0),.332-.084*y/h,iron,n=9)
            if f:box(b,(0,-.01,3.136),(1.821,.541,2.701),coal,'ash')
            else:
                dais(b,0,3.252,(1.361,2.063),.105+.034*cos(j*2.9),'514752','ash')
                for i in range(3):
                    with b.at((i*.757-.753,0,4.287),(0,R(-21,24),R(-13,16))):
                        for s in sides:
                            peb(b,(s*.174,.151,0),(.216,.379,.343),'847674','basalt')
                scatter(b,(0,.083,2.848),.637,1.135,5,'ac9b8e',.131)
                if j in (1,4,8,10):
                    with b.at((.028,.219,2.908),(R(-32,39),180,12),(1.52, .784,1.316)):
                        helm(b,'6e5551')
                for i in range(4):
                    x,z=R(-.461,.525),R(2.12,3.229)
                    shape(b,[(x,.087,z,.31,.265),(x,.17,z,.242,.153),(x+.079,.29,z,.106,.111)],'72605a',M,8,False)
    if f:
        rod(b,(0,-.124,0),(0,.157,0),1.607,'9db64e','grass',n=10)
        return
    dais(b,0,0,(1.72,1.72),.144,'95b257','grass',20)
    for a in ring(28):
        tuft(b,(1.349*cos(a),.129,1.349*sin(a)),R(.179,.447),6,('70893a','b0c956','8bae4b'))
    with b.at((0,.144,0),(0,-12,0)):
        shape(b,[(-.269,.283,0,.068),(-.152,.29,0,.141),(.167,.285,0,.128),(.245,.328,0,.074)],oak,W,9,False)
        cut(b,(0,0,0),[(.037,.322),(.164,.584),(.272,.572),(.228,.26)],.148,oak,W)
        cut(b,(0,0,0),[(.144,.524),(.194,.604),(.303,.571),(.421,.437),(.359,.372),(.232,.433)],.143,oak,W)
        beam(b,(-.186,.356,0),(-.393,.14,0),.085,.094,wood)
        for s in sides:
            rod(b,(.196,.574,s*.053),(.149,.698,s*.07),.038,wood,W,.004,5)
            rod(b,(.274,.51,s*.069),(.274,.51,s*.079),.018,D)
            for a in sides:
                beam(b,(a*.163,.269,s*.074),(a*.221,.006,s*.101),.067,.069)
        box(b,(0,.423,0),(.171,.048,.231),red,C)
        for a in sides:box(b,(0,.314,a*.113),(.176,.211,.032),red,C)
        b.mark('look',(.06,.382,0))
    b.colbox((0,-.59,0),(2.42,1.432,2.42))
def watch(b,f):
    R=b.r.uniform
    for i,(x,z,y) in enumerate([(0,0,1.584),(-1.436,-.211,1.381),(1.245,-.359,1.41),(.421,1.517,1.16),(.656,2.43,.662),(-.91,1.871,.891)]):
        if f:box(b,(x,(y-1.21)/2,z),(2.147,y+1.21,2.126),'908879','cliff')
        else:
            dais(b,x,z,(1.632,1.609),y,'938d86','cliff',9)
            b.colbox((x,(y-1.26)/2,z),(2.107,y+1.26,2.138))
            for a in ring(5):
                peb(b,(x+1.43*cos(a),.326,z+1.317*sin(a)),(.697,R(.57,1.134),.71),'736f72','cliff',2)
    for s in sides:
        stake(b,s*1.3,-1.061,3.328,.178)
        stake(b,s*1.3,.814,4.012,.284,.232)
        if not f:
            beam(b,(s*1.3,2.34,-1.012),(s*1.3,3.733,.851),.134,.118,wood)
            beam(b,(s*1.3,3.14,-1.45),(s*1.3,4.038,1.24),.137,.152,wood)
            b.colbox((s*1.3,1.266,.81),(.29,5.493,.24))
            b.colbox((s*1.3,1,-1.061),(.21,4.652,.21))
            for y in (1.714,3.675,3.844):box(b,(s*1.3,y,.814),(.321,.092,.26),iron,M)
    with b.at((0,3.728,-.111),(-18,0,0)):
        if f:box(b,(0,0,0),(3.715,.162,3.144),teal,P)
        else:
            for i in range(14):
                box(b,((i-6.5)*.265,0,0),(.262,.132,3.192+R(-.099,.104)),oak if i%2 else wood)
            for j in range(4):
                box(b,(0,.092+j*.016,-1.21+j*.794),(3.742,.067,.871),['315458',teal][j%2],P)
            for s in sides:box(b,(s*1.783,.131,0),(.128,.188,3.251),wood)
    with b.at((-.348,1.581,.071),(0,-11,0)):
        chair(b,0,f)
    stake(b,.715,.325,2.012,.147)
    turn(b,(.715,1.964,.325),[(.136,0),(.297,.218),(.31,.353)],iron,n=6 if f else 12)
    if f:
        box(b,(0,1.981,-1.077),(2.75,1.49,.09),wood)
        rod(b,(.71,2.212,.325),(.71,2.704,.325),.21,'ff8c29',P,.011,5,emit=.8)
        return
    for a in ring(10):
        with b.at((.715,2.261,.325),(0,degrees(a),0)):
            rod(b,(0,-.052,.265),(0,.192,.348),.036,iron,e=.021,n=6)
            x,z=R(-.176,.176),R(-.134,.135)
            shape(b,[(x,0,z,.086),(x,.122,z,.073),(x+.028,R(.224,.479),z,.004)],'ff8c2b' if a<4 else 'ffe075',P,6,False,emit=.88)
    rim(b,(.715,2.412,.325),.333,.029,brass)
    b.mark('warm',(.715,2.474,.325))
    for i in range(23):
        a=R(-2.8,2.8)
        tuft(b,(2.42*cos(a),.067,2.42*sin(a)),.41,7)
    for i in range(9):
        box(b,((i-4)*.31,2.009,-1.077),(.293,1.464,.088),wood if i%3 else oak)
    b.colbox((0,1.981,-1.077),(2.75,1.49,.09))
    for i in range(12):
        peb(b,(R(-1.86,1.65),.058,2.957),(.269,R(.16,.4),.318),'9a887b','cliff')
    # Four groups of five in each of twenty rows, the last diagonal crosses its four cuts
    with b.detail():
        for row in range(20):
            for group in range(4):
                for j in range(5):
                    x=-1.3+(group-1.5)*.064
                    y=3.508-row*.078
                    w=.002 if row<18 else .009
                    if j==4:a,c=(x-.027,y-.019),(x+.027,y+.019)
                    else:
                        x+=(j-1.5)*.012
                        a,c=(x-.003+R(-w,w),y-.026+R(-w,w)),(x+.003+R(-w,w),y+.026)
                    beam(b,(*a,.931),(*c,.931),.005,.004,'593727',P)
        b.mark('look',(-1.302,2.182,.936))

def boat(b,f):
    R=b.r.uniform
    # Station coordinates along the keel. Missing strakes expose the ribs.
    def station(i,j,s=1):
        u=(i-5)/5
        return V([3.36*u,.801+.852*sin(j*pi/14)-.231*u**4,s*(1.017-.983*abs(u)**2.05)*cos(j*pi/14)])
    for x in (-1.731,1.731):
        box(b,(x,.725,0),(.194,.154,2.265),wood)
        for s in sides:
            beam(b,(x,-1.321,s*1.434),(x,.756,s*.492),.155,.179)
        if not f:
            box(b,(x,.242,0),(.094,.124,1.587),wood)
            b.colbox((x,-.201,0),(.183,1.971,1.786))
    if f:
        for i in range(0,10,2):
            a,c=station(i,0),station(i+2,0)
            shape(b,[(a[0],a[1]+.34,0,a[2],.399),(c[0],c[1]+.34,0,c[2],.399)],teal,P,8,False,.69)
            beam(b,station(i,7),station(i+2,7),.163,.149,wood)
        return
    for i in range(10):
        beam(b,station(i,7),station(i+1,7),.142,.13,wood)
        for s in sides:
            beam(b,station(i,0,s),station(i+1,0,s),.104,.102,brass,M)
            for j in range(7):
                if s==1 and (i in (3,4) and j in (2,3,4) or i==5 and j==3):continue
                col=teal if j<4 else ['39817a','376765','224e51'][j-4]
                m=P
                if j==1:col='d1a260'
                if s==1 and i in (5,6) and j in (2,3,4,5):col,m=oak,W
                pts=[station(a,c,s) for a,c in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
                off=V([0,sin((j+.5)*pi/14),s*cos((j+.5)*pi/14)])*.068
                vs=pts+[p-off for p in pts]
                b.poly(vs,[(0,1,2,3),(4,5,6,7),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m,col)
                if j%2==0:
                    p=(pts[0]+pts[3])*.5
                    rod(b,p-off*.15,p+off*.32,.019,brass,n=5)
            if i:
                path(b,[station(i,j,s)-[0,.071,s*.069] for j in range(8)],.057,wood,W,6)
    for s in sides:
        beam(b,(3.334*s,.516,0),(3.466*s,1.571,0),.14,.169,wood)
        for i in (2,5,8):rod(b,(station(i,0)[0],.859,-.91),(station(i,0)[0],.859,.91),.044,iron)
    b.colbox((0,1.086,0),(4.69,.662,1.694))
    for s in sides:b.colbox((s*2.779,1.008,0),(1.147,.639,.695))
    with b.at((2.65,1.089,.469),(-18,37,-5)):
        eye=[(-.47,0),(-.213,.155),(.069,.193),(.277,.122),(.472,0),(.114,-.178),(-.178,-.144)]
        cut(b,(0,0,0),eye,.055,iron,P)
        cut(b,(0,0,.029),[(x*.841,y*.774) for x,y in eye],.021,cream,P)
        for z,r,t in [(.047,.142,brass),(.057,.099,teal),(.068,.064,D)]:
            rod(b,(0,0,z-.018),(0,0,z),r,t,P,n=14)
        rod(b,(.033,.037,.064),(.033,.037,.074),.021,cream,P)
        b.mark('look',(0,0,.079))
    with b.at((-.454,0,1.696),(0,-6,0)):
        box(b,(0,.504,0),(1.916,.099,.571),oak)
        for s in sides:stake(b,s*.791,0,.492,.154,.461,wood)
        b.colbox((0,-.309,0),(1.871,1.719,.541))
        for i in range(5):
            x=(i-2)*.341
            rod(b,(x,.589,.213),(x,.589,-.174),.032,wood,W)
            if i<2:
                rod(b,(x-.119,.618,-.105),(x+.119,.618,-.105),.062,steel if i else oak,M if i else W,n=8)
            else:
                box(b,(x,.589,-.119),(.138-.018*i,.046,.236),edge,M)
                rod(b,(x,.589,-.016),(x,.589,.016),.041,brass)
        for j in range(3):
            box(b,(.123,.05+j*.087,.548),(2.458,.079,.172),oak)
    for s in sides:
        with b.at((s*1.732,0,.68)):
            for j in range(6):
                rim(b,(0,.015+j*.034,0),.274+.023*sin(j),.024,wood,'leather',14,4)
            scatter(b,(0,.027,.51),.421,.42,14,oak,.068)
def mirrorstone(b,f):
    R=b.r.uniform
    # Corresponding turns in the break, with the two halves leaning apart
    ys=[-1.22,.44,1.561,2.03,3.737,4.514,5.463,6.062]
    seam=[0,.124,-.241,.059,-.247,.124,-.171,-.055]
    width=[2.43,2.494,2.326,2.179,2.192,2.061,1.923,1.334]
    for s in sides:
        with b.at((s*.128,0,0),(0,0,-s*2.081)):
            for j in range(7):
                def edgept(k):return (s*width[k],ys[k]-(.327 if k==7 and s==1 else 0))
                prof=[(seam[j],ys[j]),edgept(j),edgept(j+1),(seam[j+1],ys[j+1])]
                cut(b,(0,0,0),prof,1.298,'6a7373' if s==1 else '838981','cliff')
                if f:continue
                b.colbox((s*1.109,(ys[j]+ys[j+1])/2,0),(1.988,ys[j+1]-ys[j],1.244))
                beam(b,(*edgept(j),.558),(*edgept(j+1),.558),.123,.231,'b5aa91',S)
                for z in sides:
                    beam(b,(seam[j]+s*.048,ys[j],z*.581),(seam[j+1]+s*.048,ys[j+1],z*.581),.092,.19,'bb905e','cliff')
            if f:continue
            def hand(x,y,k,angle):
                # A deep shadow cut and a pale stone face share the same profile
                with b.at((s*x,y if s<0 else 5.94-y,.646),(0,0,angle+(180 if s>0 else 0)),k):
                    palm=[(-.164,-.317),(-.266,-.036),(-.262,.166),(-.062,.233),(.242,.172),(.251,-.068),(.134,-.324)]
                    for z,t,q in [(0,'313a43',1.12),(.044,'d2c6a5',1)]:
                        cut(b,(0,0,z),[(a*q,c*q) for a,c in palm],.068,t,S)
                        for j,(a,c,h) in enumerate([(-.194,-.294,.479),(-.072,-.107,.671),(.063,.093,.718),(.188,.268,.588),(.204,.466,.198)]):
                            v=.127 if j<4 else -.146
                            rod(b,(a,v,z),(c,h,z),.065*q,t,S,e=.045*q,n=7)
                        cut(b,(0,0,z),[(-.145*q,-.226),(-.201*q,-.92),(.101*q,-.8),(.127*q,-.223)],.073,t,S)
                    for j in range(3):
                        box(b,(-.013,-.381-j*.068,.089),(.328,.039,.053),brass if j==1 else '575452',S)
                    cut(b,(0,-.041,.087),[(0,-.132),(-.079,0),(0,.119),(.079,0)],.029,'92432d',P)
            hand(1.096,2.71,1.534,-8)
            hand(.63,.935,.64,9)
            hand(1.795,1.408,.528,3)
            hand(1.255,4.656,.849,12)
            for j in range(17):
                y=R(.43,5.258)
                x=s*R(.354,1.953)
                cut(b,(x,y,.65),[(0,0),(.07,.025),(.31,.31)],.008,'464443','cliff')
            for j in range(13):
                x=s*R(.033,2.41)
                z=R(.674,1.184)
                peb(b,(x,.06,z),(.317,R(.19,.524),.274),'9d9786','cliff',2)
                if j%2:tuft(b,(x,0,z+.221),.447)
    if f:return
    # Two small prints on opposite lips of the cleft
    for s in sides:
        with b.at((s*.454-.149,1.695,.692),(0,0,--s*79),.361):
            peb(b,(0,0,0),(.24,.289,.104),'aa4731',P,2)
            for j in range(5):
                x=(j-2)*.109
                rod(b,(x,.048,0),(x*1.45,.692-abs(j-2)*.145,0),.065,'aa4731',P,.041,6)
    b.mark('look',(-.131,1.689,.711))
def bridgehead(b,f):
    R=b.r.uniform
    x=-2.458
    if f:
        box(b,(x,1.356,0),(1.382,5.287,1.26),'b9ac96',S)
        box(b,(x,4.018,0),(1.756,.379,1.651),'948373',S)
        rod(b,(x,4.124,0),(x,4.956,0),.823,iron,e=.073,n=4)
    else:
        for i in range(10):
            y=.429*i
            w=[1.75,1.592,1.33,1.33,1.33,1.33,1.33,1.412,1.71,1.87][i]
            h=.415 if i else 1.655
            box(b,(x,y+.412-h/2,0),(w,h,w*.904),['ada796','c4bca9','968e81'][i%3],S)
        b.colbox((x,1.531,0),(1.542,5.557,1.473))
        with b.at((x,4.214,0),(0,45,0)):rod(b,(0,0,0),(0,.943,0),1.266,iron,'slate',.108,4)
        turn(b,(x,5.114,0),[(.121,0),(.205,.12),(.158,.262),(.012,.46)],brass,n=8)
        for s in sides:
            box(b,(x+s*.531,2.318,.614),(.123,2.123,.108),wood)
            box(b,(x,2.101,s*.628),(.886,1.63,.086),teal,P)
            for j in range(3):
                with b.at((x,1.669+j*.381,s*.692)):
                    cut(b,(0,0,0),[(0,-.016),(.327,.125),(0,-.181),(-.327,.125)],.045,brass)
        scatter(b,(x,0,0),1.339,1.138,41,'ae977e',.185)
    stake(b,3.684,0,1.224,.207)
    box(b,(.715,1.184,.19),(6.448,.247,.221),red,P)
    box(b,(-1.581,1.181,.413),(.471,.612,.876),iron,M)
    if f:
        box(b,(x,2.13,.668),(.812,1.77,.106),teal,P)
        stake(b,-4.4,.346,1.876,.161)
        box(b,(-4.303,1.79,.437),(.19,.166,1.375))
        for i in range(7):
            box(b,(-.884+.683*i,1.186,.316),(.249,.248,.034),cream,P)
    if not f:
        b.colbox((.861,1.074,.198),(6.26,.433,.244))
        for i in range(10):
            a=-1.021+i*.512
            cut(b,(a,1.184,.307),[(-.165,-.118),(.021,-.118),(.174,.118),(-.014,.118)],.017,cream,P)
            if i%2==0:box(b,(a-.154,1.188,.184),(.065,.282,.275),iron,M)
        rod(b,(-1.581,1.181,.793),(-1.581,1.181,.981),.211,brass,e=.138,n=10)
    with b.at((-3.813,0,.168),(0,-26,0)):
        for s in sides:stake(b,s*.716,0,.447,.177,.477,wood)
        box(b,(0,.451,0),(1.857,.096,.536))
        if not f:
            b.colbox((0,-.365,0),(1.857,1.741,.536))
            stake(b,-.81,-.436,1.94,.126)
            box(b,(-.727,1.769,0),(.133,.126,1.372),wood)
            rod(b,(-.729,1.809,.528),(-.729,1.367,.528),.021,iron)
            hoop(b,(-.73,1.192,.528),.203,.227,.021,iron)
            turn(b,(-.73,.842,.528),[(.129,0),(.236,.115),(.208,.282),(.17,.301),(.185,.336),(.068,.389)],iron,n=12,smooth=True)
            rod(b,(-.73,1.218,.528),(-.73,1.287,.528),.044,brass)
            shape(b,[(-.611,.964,.528,.08),(-.433,1.042,.528,.061),(-.33,1.21,.528,.036)],iron)
    with b.at((-2.438,0,1.156)):
        stake(b,0,0,.885,.271)
        box(b,(0,.898,0),(.791,.078,.481),wood)
        if f:return
        b.colbox((0,.06,0),(.768,2.167,.422))
        for s in sides:
            box(b,(0,.997,s*.216),(.789,.179,.051),wood)
            box(b,(s*.366,.997,0),(.061,.184,.432))
            box(b,(s*.299,.997,.243),(.063,.193,.023),iron,M)
        box(b,(0,1.254,-.202),(.794,.434,.052),oak)
        for i in range(34):
            x,z=R(-.303,.303),R(-.142,.158)
            h=R(.104,.174)
            rod(b,(x,.934,z),(x,.930+h,z),.053,['4b977e',brass,'4c7465'][i%3],M,n=10)
            for j in range(3):
                rod(b,(x,.927+h-j*.03,z),(x,.942+h-j*.03,z),.056,'94b994' if j%2 else 'b39258',M,n=10)
            rod(b,(x,.94+h,z),(x,.949+h,z),.036,'bb954d' if i%3 else '6da384',M,n=8)
            peb(b,(x+.023,.945+h,z),(.047,.019,.036),'53a18a',P)
        b.mark('look',(0,1.078,.099))
    for j in range(22):tuft(b,(R(-4,4),0,R(-.265,.597)),.483,7)
def throne(b,f):
    R=b.r.uniform
    # Captured round shields laid face up in overlapping courses
    for i in range(7):
        a=i*pi/3
        x,z=(1.061*cos(a),1.061*sin(a)) if i<6 else (0,0)
        if f:
            rod(b,(x,-1.257,z),(x,.765 if i==6 else .514,z),.633,teal if i%2 else red,n=7)
            rod(b,(x,.495,z),(x,.536,z),.645,brass,n=7)
            continue
        dais(b,x,z,(.604,.601),.183,'8d715c','dirt')
        count=5 if i==6 else 3
        for j in range(count):
            y=.203+j*.133
            with b.at((x+R(-.055,.055),y,z+R(-.055,.055)),(R(-4,3),R(-31,31),R(-3,4)) if i<6 else (0,0,0)):
                turn(b,(0,0,0),[(.518,-.065),(.601,-.024),(.598,.029),(.497,.066),(.119,.113)],[teal,red,iron,'724332'][(j+i)%4],P,12)
                rim(b,(0,.015,0),.586,.036,brass if (i+j)%2 else steel,M,12,4)
                if j==count-1:
                    turn(b,(0,0,0),[(.149,.104),(.117,.157),(.047,.194)],iron,n=10)
                    for h in ring(6):
                        with b.at(r=(0,degrees(h),0)):
                            rod(b,(0,.108,.155),(0,.071,.478),.05,honey,e=.007,n=4)
        b.colbox((x,-.292,z),(.995,2.046 if i==6 else 1.644,1.007))
    with b.at((0,.806,0),(0,8,0)):
        chair(b,-.038,f)
        if f:
            box(b,(0,.763,-.142),(.322,.366,.049),wood)
            return
        with b.at((0,.516,.037)):
            rim(b,(0,0,0),.149,.012,'734331',n=16)
            rim(b,(0,.049,0),.157,.012,'985d38',n=16)
            with b.detail():
                for a in ring(17):
                    with b.at(r=(0,degrees(a),0)):
                        h=R(.135,.245)
                        rod(b,(0,.006,.15),(0,h,.184),.016,rust if a>4 else steel,e=.002,n=4)
                        rod(b,(0,0,.148),(0,.025,.151),.026,iron,n=5)
            b.mark('look',(0,.083,0))
    for a in ring(18):
        with b.at(r=(0,degrees(a),0)):
            dais(b,0,2.224,(.638,1.441),.124+R(-.028,.049),'85724f','dirt',7)
            scatter(b,(0,.125,2.213),.394,.875,3,'94856a',.149)
            for z in (1.676,2.609,3.131):
                tuft(b,(R(-.36,.36),.104,z),R(.278,.589),6)


def build(fn):
    b=B(147)
    # Centre both levels on the above-ground composition, keeping grade fixed.
    dx,dz=dict(cart=(.945,-.66),gauntlet=(-.24,0),ram=(.93,.51),
               table=(0,-.11),graves=(-.29,0),watch=(0,-.75),furrow=(0,-.22),
               boat=(0,-.473),mirrorstone=(-.045,-.52),bridgehead=(.49,-.096)).get(fn.__name__,(0,0))
    with b.at((dx,0,dz)):
        fn(b,False)
        with b.far():fn(b,True)
    b.save('sc_'+fn.__name__,.85,18)
    print(fn.__name__,*[sum(len(d['p']) for v in m.values() for d in v) for m in (b.k,b.detv,b.farv)],'col',len(b.col),flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for fn in (laststand,cart,gauntlet,duel,table,ram,furrow,wellhouse,graves,gallows,pyre,watch,boat,mirrorstone,bridgehead,throne,):
        if not args or fn.__name__ in args:build(fn)

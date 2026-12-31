# -*- coding: utf-8 -*-
"""The other side of town. Run with Blender -b, optionally pass keys after --.
draft review four sheet    quick pictures, skipping the AO bake
read review four sheet     proof the existing game files
audit                      verify the existing game files
"""
import os,sys,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from math import *
import homes as h, roomkit as R
from homes import (box,rod,lat,ball,slab,panel,gem,sun,star,line,band,face,art,up,
                   loop,ring,cut,disk,brass,honey,teal,red,oak,nut,ink,dark,sea,blue,
                   wine,iron,light,bone,rust,moss,lilac,P,F,G,M,S,wood,clay,copper,
                   aqua,iris,saff,ice,beam,patch,flat,arc,pairs,tube,hoop,marker,place,
                   item,puff,mus,args,np,B)
import bpy
# clear half widths, eaves, peak, roof type
plans={
'down_c':(5.8,4.9,4.25,5.85,'hip'),
'down_d':(5.15,4.8,3.75,5.96,'gable'),
'north_c':(5.9,4.55,4.15,5.74,'hip'),
'north_d':(5.3,4.95,4.25,5.99,'gable'),
'sand_c':(5.55,5,3.56,5.94,'dome'),
'sand_d':(5.85,4.55,3.94,5.71,'dome'),
'steppe_c':(4.5,5,3.55,4.72,'wagon'),
'steppe_d':(4.98,4.98,3.52,5.66,'tent'),
'lamp_c':(4.7,4.95,4.86,5.99,'gable'),
'lamp_d':(5.97,4.98,4.56,5.75,'hip'),
'glow_c':(5.3,4.9,4.56,5.92,'dome'),
'glow_d':(5.72,4.62,3.86,5.59,'dome'),
'kiln_c':(5.8,4.94,4.35,5.84,'hip'),
'kiln_d':(5.5,4.52,3.96,5.34,'gable')}
keys=list(plans)
reverse=[(3.706,-3.314),(-3.46,-2.9),(3.668,-2.034),(-2.912,-2.718),
         (-2.036,-2.746),(-3.41,-2.99),(-2.64,-3.417),(-2.7,-2.53),
         (-2.87,-3.22),(-4.038,-1.914),(2.196,-2.147),(-2.092,-1.08),
         (3.14,-2.41),(-3.3,-2.74)]
h.reverse_eyes.update({k:(x,1.7,z) for k,(x,z) in zip(keys,reverse)})
h.homes=keys
h.dims=lambda k:plans[k][:3]
def init(k):
    global b,key,X,D,H,T,form,way,wall,wl,frame,trim,field,edge,floor,j
    h.init(k)
    b=h.b;key=k;X,D,H,T,form=plans[k];way=h.way;j=keys.index(k)
    wall,wl,frame,trim,field,edge,floor=h.pal[way]
    field=h.field=[teal,'8b3243','335c86','168684','177690','913458','1b667b',rust,'1d5b69','16656c','454391','883e78',teal,'a62234'][j]
    if way=='glow':wall=h.wall='7769a1'
    if way=='north':wall=h.wall='99615a'
    if key=='steppe_c':h.roundhouse=False

def rect(x,u,z,v,y=0,c=None,l=None):
    with b.collide():patch([(x,y,z),(u,y,z),(u,y,v),(x,y,v)],c or floor,l or groundmat(),toward=(0,1,0))
def groundmat():
    return 'sand' if key=='kiln_c' else {'sand':'tile','kiln':'flagstone','glow':'bark'}.get(way,'planks')
def ramp(x,z,w,h,d,n,c=wood,l='planks'):
    with place(x,z):
        for i in range(n):
            u=h*(i+1)/n
            box(0,u/2,-d*(i+.5)/n,w,u,d/n+.008,c,.019,l)
            box(0,u-.032,-d*i/n,w+.018,.064,.06,trim,.015)
        with b.at((0,h/2-.08,-d/2),(degrees(atan2(h,d)),0,0)):
            b.colbox((0,0,0),(w,.16,hypot(h,d)))
def archwall(width,ops,front=False):
    parts=4 if form=='tent' else 1
    for i in range(parts):
        b.colbox((width*((i+.5)/parts-.5),H/2,-.07),(width/parts+.01,H,.14))
    last=-width/2
    for x,y,w,d,n,lit in sorted(ops):
        assert x-w/2>=last-.001 and x+w/2<=width/2+.001 and y+d/2<=H+.001
        flat(last,x-w/2,0,H,0,wall,wl)
        flat(x-w/2,x+w/2,0,y-d/2,0,wall,wl)
        flat(x-w/2,x+w/2,y+d/2,H,0,wall,wl)
        if n<0:clockface(x,y,w)
        else:h.window(x,y,w,d,n,lit)
        last=x+w/2
    flat(last,width/2,0,H,0,wall,wl)
    if front:h.door()
    for y,a,d,c in [(.16,.32,.086,frame),(.35,.065,.12,trim),(H-.115,.23,.16,frame),(H-.263,.066,.17,trim)]:
        if not any(abs(y-v)<dd/2+a/2 for _,v,_,dd,*_ in ops):box(0,y,.5*d,width,a,d,c)
    for s in S:
        x=s*(width*.5-.104)
        box(x,H/2,.085,.219,H,.208,frame,.03)
        for y in (.48,H-.44):box(x,y,.113,.276,.166,.258,trim,.023,M)
    for x in np.linspace(-width/2,width/2,max(1,round(width/2.52))+1)[1:-1]:
        if (front and abs(x)<1.4) or any(abs(x-u)<w/2+.24 for u,y,w,*_ in ops):continue
        if way in ('sand','glow'):continue
        box(x,H/2,.071,.183,H,.18,frame,.028)
        for s in S:
            if not any(abs(x+s*.62-u)<w/2+.39 for u,y,w,*_ in ops):
                beam((x,H-1,.111),(x+s*.77,H-.15,.111),.147,trim,P,.151,.018)
        for y in (.49,H-.99):
            box(x,y,.103,.236,.153,.225,trim,.013)
            gem(x,y,.217,.105,.129,edge)
    if way=='sand':
        flat(-width/2,width/2,.38,.837,.011,field,'tile')
        for x in np.arange(-width/2+.24,width/2,.34):
            gem(x,.602,.016,.281,.366,edge)
            gem(x,.602,.019,.17,.194,teal)
        box(0,.838,.04,width,.07,.089,trim)
    if way=='north':
        for y in np.arange(.53,H-.32,.376):
            last=-width/2
            for u,v,w,d,*_ in sorted(ops):
                if abs(y-v)<d/2+.03:
                    flat(last,u-w/2,y,y+.021,.008,frame);last=u+w/2
            flat(last,width/2,y,y+.021,.008,frame)

def shell(windows,clip=0):
    # vertices walk clockwise in x,z. Each wall has its own local inward +Z.
    q=[(-X,-D),(X,-D),(X,D),(-X,D)]
    if clip:q=[(-X+clip,-D),(X-clip,-D),(X,-D+clip),(X,D),(-X,D),(-X,-D+clip)]
    if form=='tent':q=[(D*sin((i-.5)*pi/6)/cos(pi/12),-D*cos((i-.5)*pi/6)/cos(pi/12)) for i in range(12)]
    front=q.index((X,D)) if form!='tent' else 6
    for i,((x,z),(u,v)) in enumerate(pairs(q)):
        a=degrees(atan2(z-v,u-x))
        with place((u+x)/2,(v+z)/2,a):
            archwall(hypot(x-u,z-v),windows.get(i,()),i==front)
    if key not in ('lamp_d','sand_c'):
        with b.collide():patch([(x,0,z) for x,z in q],floor,groundmat(),toward=(0,1,0))
    roofmat=F if way=='steppe' else 'planks' if way in ('north','lamp') else wl
    col={'down':'ffdfa4','north':'ac7554','steppe':'f6d28c','glow':'51457e','lamp':'a27165','sand':'f3c494','kiln':'746278'}[way]
    if key=='sand_d':col='246079'
    if form in ('gable','wagon'):
        wagon=form=='wagon'
        p=[(X*sin(i*pi/12),H+(T-H)*cos(i*pi/12)) for i in range(-6,7)] if wagon else [(-X,H),(0,T),(X,H)]
        for (x,y),(u,v) in zip(p,p[1:]):
            patch([(x,y,-D),(u,v,-D),(u,v,D),(x,y,D)],col if not wagon else [field,red,saff,teal][p.index((x,y))%4],roofmat,toward=(0,-1,0))
            for sg in S:patch([(x,y,sg*D),(u,v,sg*D),(0,H,sg*D)],wall,wl,toward=(0,0,-sg))
            for z in np.linspace(-D+.135,D-.135,6 if wagon else 4):
                beam((x,y-.066,z),(u,v-.066,z),.171,frame,P,.218,.019 if not wagon else 0)
            box(x,y-.04,0,.138,.141,D*2,trim)
            if wagon:
                for z in np.arange(-D+.48,D,.67):
                    with b.at(((x+u)/2,(y+v)/2-.016,z),(90,0,degrees(atan2(v-y,u-x)))):
                        gem(0,0,0,.405,.467,bone)
                        gem(0,0,.002,.238,.205,rust)
    else:
        levels=[(1,H),(.23,T)]
        if form=='dome':levels=[(1,H),(.927,H+(T-H)*.39),(.76,H+(T-H)*.71),(.51,H+(T-H)*.91),(.21,T)]
        if form=='tent':levels=[(1,H),(.25,T)]
        for i,((x,z),(u,v)) in enumerate(pairs(q)):
            for idx,((r,y),(s,g)) in enumerate(zip(levels,levels[1:])):
                patch([(r*x,y,r*z),(r*u,y,r*v),(s*u,g,s*v),(s*x,g,s*z)],col,roofmat,toward=(0,-1,0))
                beam((r*x,y-.061,r*z),(s*x,g-.067,s*z),.156,frame,v=.021)
                if idx in (1,3) or len(levels)==2:beam((s*x,g-.056,s*z),(s*u,g-.056,s*v),.11,trim)
                if hypot(x-u,z-v)>5:beam((r*(x+u)/2,y-.05,r*(z+v)/2),(s*(x+u)/2,g-.05,s*(z+v)/2),.124,trim)
        patch([(x*s,T,z*s) for x,z in q],field,roofmat,toward=(0,-1,0))
        for r in (.95,.83,.39):
            with b.at((0,T-.014,0),(90,0,0)):loop(0,0,0,r,.05,edge,24)
def drop(x,y,z,k=1,c=None,mark=True):
    # Run the suspension cord up through the local roof slope.
    rod((x,y,z),(x,T,z),.021,frame)
    with place(x,z,y=y,k=k):
        lat(0,0,0,[(.086,-.393),(.283,-.147),(.277,.117),(.133,.318)],c or ('ff91bb' if way=='glow' else 'ffcd70'),8,P,1)
        for a,r in [(-.395,.108),(-.16,.29),(.125,.285),(.299,.156)]:
            disk(0,a,0,r,.039,brass if a<.28 else frame,8)
        for i in range(4):
            with place(0,0,90*i):
                box(0,0,.272,.033,.29,.042,frame)
                if way=='sand':
                    for g in (-.106,.106):
                        gem(g,0,.25,.124,.218,ink);gem(g,0,.252,.058,.128,brass)
                if way=='lamp':
                    for m in (-.072,.056):box(0,m,.258,.225,.017,.016,red)
        rod((0,-.377,0),(0,-.559,0),.018,brass,.064,l=F)
    if mark:b.mark('warm',(x,y-.56*k,z+.122))
def stove(x,z,a,k=1,drum=False):
    with place(x,z,a):
        with place(0,0,k=k):
            b.colbox((0,.64,0),(1.32,1.28,1.29))
            lat(0,0,0,[(.785,0),(.768,.142),(.585,.192),(.69,.321),(.69,1.147),(.758,1.22),(.731,1.3)],iron,14,M)
            for y in (.13,.32,1.121,1.286):disk(0,y,0,.73,.062,copper,14)
            for i in range(14):
                with place(0,0,i*360/14):
                    if drum:
                        for s in S:beam((0,.36,.7),(.151*s,1.14,.7),.042,brass,M)
                    elif i in range(2,13):gem(0,.758,.681,.144,.647,brass)
            panel(0,.74,.672,.954,.735,.11,copper,.182,M)
            panel(0,.74,.734,.842,.63,.04,ink,.159)
            art([(x,y+.738) for x,y in cut(.716,.552,.128)],.757,'ff480e',P,1.36)
            for i in (-1,0,1):
                box(i*.181,.735,.775,.043,.605,.046,iron)
                gem(.087+i*.18,.694,.763,.093,.273,light)
            lat(0,1.34,-.245,[(.339,0),(.186,.221),(.165,T/k-1.34)],iron,10,M)
            for y in (1.56,1.93,3.16):disk(0,y,-.245,.207,.084,brass,10)
            if drum:
                for s in S:
                    rod((.227*s,1.39,.45),(.29*s,2,.133),.035,honey)
                    ball(.29*s,2,.133,.105,.107,.112,bone)
            else:R.jug(.175,1.352,.216,field,1.62)
        b.mark('hearth',(0,0,.83*k+.61));b.mark('warm',(0,.8*k,.83*k+.32))

def rug(x,z,r,c,a=0,stretch=1,y=.013):
    with place(x,z,a,y,(r,1,r*stretch)),up(0,0,0):
        n=[8,24,12,6][j%4]
        for i,(s,t) in enumerate([(1,frame),(.972,c),(.864,edge),(.846,c),(.79,frame),(.774,field),(.49,c),(.465,trim),(.443,c)]):
            art(arc(s,n),i*.001,t,F)
        R.rosette(0,0,.011,.388,edge,field,trim)
        for i in range(24):
            with b.at(r=(0,0,i*15)):
                gem(0,.902,.005,.141,.056,edge)
                gem(0,.614,.008,.133,.239,c if i%2 else edge)
                gem(0,.618,.009,.071,.159,field)
def seat(x,z,a=0,y=0,c=None):
    with place(x,z,a,y):
        for s in S:
            for t in S:rod((s*.253,0,t*.222),(s*.187,.401,t*.167),.047,frame,.062)
        box(0,.4,0,.679,.116,.613,trim,.032)
        puff(0,.496,0,.652,.154,.607,c or field)
        b.colbox((0,.266,0),(.63,.532,.586));marker(0,0,0,.576,True)
def sleep(x,z,a,c=None,y=0):
    with place(x,z,a,y):
        h.cot(0,0,c=c or field)
        for s in S:
            puff(-.774,.803,s*.298,.392,.211,.514,field if s<0 else trim,s*9)
        with up(.361,.714,.021):R.rosette(0,0,0,.397,bone,trim,edge)
def token(x,y,z,i=None):
    # Small enamelled keepsakes in hinged cases, all with different contents.
    if i is None:i=j
    with place(x,z,y=y):
        slab(0,.028,0,.41,.056,.284,frame)
        panel(0,.172,-.066,.382,.325,.054,brass,.076,M)
        panel(0,.172,-.034,.351,.291,.024,field,.061,F)
        b.mark('find',(0,.17,.04))
        if i in (0,7,8,9,12):
            hoop(0,.169,.017,.115,.021,brass,12)
            if i==8:
                for m in range(8):
                    with b.at((0,.169,0),(0,0,m*45)):box(0,.127,0,.048,.048,.067,brass)
            elif i==7:gem(0,.169,.03,.062,.139,light)
            elif i==9:
                for s in S:beam((-.071*s,.088,.044),(.071*s,.248,.044),.024,bone)
            else:ball(0,.159,.031,.078,.078,.047,ice if not i else copper,8,M)
        elif i in (1,4,11):ball(0,.149,.023,.134,.102,.083,[saff,aqua,bone][(1,4,11).index(i)],10)
        else:
            for s in S:
                with b.at((s*.052,.166,.022),(0,0,-s*(19+i*3))):
                    ball(0,0,0,.043,.118,.05,light if i!=10 else aqua)
            ball(0,.15,.062,.038,.037,.035,brass)
def supper(x,z,a,w=2.25,found=True):
    with place(x,z,a):
        h.desk(0,0,0,w,'meal',False)
        if found:token(w*.335,.918,.317)
def barrel(x,z,k=1,y=0):
    with place(x,z,y=y,k=k):
        R.barrel();b.colbox((0,.482,0),(.751,.964,.751))


def front(x):
    return place(-x,D,180)
def banner(x,y,z,c,scale=1):
    with place(x,z,y=y,k=scale):
        rod((-.625,.898,0),(.625,.898,0),.044,brass)
        art([(-.49,.89),(.49,.89),(.49,-.705),(0,-1),(-.49,-.705)],.016,c,F)
        for s in S:
            line(.432*s,.867,.432*s,-.683,.023,.029,edge)
            line(.432*s,-.683,0,-.924,.023,.029,edge)
        R.rosette(0,0,.024,.394,edge,trim,bone)
        for m in (-.584,.552,.712):gem(0,m,.037,.125,.133,edge)
def rack(x,z,a,w=2.1,typ=0):
    with place(x,z,a):
        b.colbox((0,.992,0),(w,1.984,.536))
        box(0,1,-.202,w,1.986,.111,frame)
        for s in S:box((w/2-.071)*s,1,0,.139,2.064,.545,trim,.023)
        for m in range(4):
            y=.206+.599*m
            box(0,y,0,w+.084,.114,.624,trim,.022)
            if m==3:continue
            for i in range(5):
                u=(i-2)*(w-.31)/5
                c=[teal,rust,light,red,sea,blue][(i+m+j)%6]
                if (m+typ)%3==0:R.bottle(u,y+.059,.02,c,1.04+.21*(i%2))
                elif (m+typ)%3==1:
                    box(u,y+.235,.022,.298,.355,.405,c,.022,F)
                    box(u,y+.235,.022,.061,.366,.419,brass)
                else:R.jug(u,y+.059,0,c)
def entry(mode=0):
    # domestic side of the room, at the return wall
    s=(-1 if mode%2 else 1)
    with front(s*(X*.5+.566)):
        sleep(0,.86,0,teal if j%2 else wine)
        if mode<2:
            for t in S:banner(t*.87,2.044,.258,field,.83)
            h.drawing(0,1.83,.237,1)
        else:
            box(0,1.786,.283,2.7,.112,.566,trim,.022)
            for i in range(6):
                R.jug(i*.406-1.032,1.845,.311,[teal,red,bone][(i+j)%3],1.33)
            h.drawing(.153,2.721,.227,-1)
        drop(-s*1.411,2.541,1.07,.87,mark=key!='sand_d')
    with front(-s*(X*.5+.474)):
        if mode in (0,3):supper(0,.774,0)
        elif mode in (1,2):rack(0,.472,0)
        if mode in (0,3):
            banner(-.84,2.36,.228,field,.76)
            banner(.84,2.36,.228,wine,.76)
def minewindows(side=1):
    return {side:[(-1.1,2.22,2.24,1.947,4,True)],4-side:[(1.6,2.314,1.688,1.861,8,True)]}

# ---- green country
def down_c():
    shell({0:[(1.883,2.37,2.914,2.31,4,True)],3:[(.3,2.29,2.115,2.02,8,True)]})
    entry()
    # Old spiral flight on a coursed stone pier, now enclosed by the cottage.
    with place(-1.63,-2.6):
        for i in range(10):
            with place(0,0,18*(i%2),i*.497):
                lat(0,0,0,[(.623,0),(.663,.042),(.663,.464),(.622,.497)],['a79891','94898d','b79e89'][i%3],10,'castle')
                for m in range(5):
                    with place(0,0,m*72+18):box(0,.239,.629,.016,.417,.017,'625562')
        b.colbox((0,2.36,0),(1.23,4.72,1.23))
        # clockwise climb, ruled collision strip directly beneath the treads
        last=None
        for i in range(21):
            y=.202*(i+1);a=110+i*17
            def pt(deg,r,h):return (sin(radians(deg))*r,h,cos(radians(deg))*r)
            pp=[pt(a+g,r,0) for g,r in [(-8.6,.564),(-8.6,1.976),(8.6,1.976),(8.6,.564)]]
            b.prism([(x,z) for x,_,z in pp],y-.239,y,'castle',['c6b39c','b5a492','dbbea2'][i%3])
            with b.collide():patch([pt(a+t,r,y-.101+t*.202/17) for t,r in [(-8.5,.59),(-8.5,1.97),(8.5,1.97),(8.5,.59)]],wall,toward=(0,1,0))
            if i%2==0:
                p=pt(a,1.892,y+.85)
                rod(pt(a,1.892,y-.076),p,.049,frame,n=8)
                ball(*p,.093,.093,.093,brass)
                if last:beam(last,p,.116,trim,v=.017)
                last=p
        drop(1.653,2.531,1.024,1.06)
    # four bundles of ten differently carved walking sticks
    for x,z,a in [(-4.99,-.54,90),(-4.99,1.1,90),(.47,-4.46,0),(4.46,-4.39,0)]:
        with place(x,z,a):
            box(0,.183,0,1.42,.366,.535,field,.041)
            b.colbox((0,.631,0),(1.425,1.26,.55))
            for i in range(10):
                u=(i%5-2)*.247;v=.113 if i<5 else -.102
                t=1.27+.19*sin(i*3.8)+.27*(i//5)
                with b.at((u,.36,v),(0,0,-u*9)):
                    rod((0,0,0),(0,t-.36,0),.032,[honey,nut,clay,oak,iron][i%5],.043,5,P)
                    disk(0,t-.519,0,.049,.062,brass,5)
                    if i%2:ball(0,t-.34,0,.077,.085,.074,[teal,copper,brass][i%3],5)
                    else:tube([(0,t-.392,0),(0,t-.28,0),(.045,t-.234,0),(.127,t-.237,0),(.167,t-.318,0)],.041,trim,P,5)
            band(0,.23,.276,1.4,.047,brass)
    with place(2.052,-3.052, -64):
        for i in range(3):
            with place(0,0,i*120):
                beam((0,.02,.795),(0,1.571,0),.118,frame,v=.019)
                rod((0,.735,.427),(0,.728,0),.035,brass)
        b.colbox((0,.773,0),(.94,1.546,.865))
        with b.at((0,1.72,0),(69,0,0)):
            for i,r in enumerate([.29,.222,.169,.102]):
                y=-1.11+.566*i
                disk(0,y,0,r,.569,brass if i%2 else teal,12)
                for t in (0,.49):disk(0,y+t,0,r+.038,.076,copper,12)
            disk(0,1.141,0,.109,.036,ink,12)
    stove(4.86,.302,-90,.86)
    seat(3.207,-2.132,-105)
    marker(.64,-1.235,114);rug(.53,.82,1.932,wine,13,.699)
def wheel(x,y,z,r,c,n=9):
    with place(x,z,y=y):
        lat(0,0,0,[(r*.924,0),(r,.045),(r,.275),(r*.905,.313)],c,n,P,s=True)
        box(0,.163,r*.955,.157,.124,.038,red)
        gem(0,.164,r+.003,.083,.086,light)
def down_d():
    shell(minewindows())
    entry(2)
    for row in range(8):
        y=.216+row*.605;w=min(9.67,9.9-max(0,y+.565-H)*4.72)
        box(0,y,-4.178,w,.149,.979,frame,.028)
        box(0,y,-3.68,w,.067,.065,honey)
        for i in range(int(w/.844)):
            if i==2 and row in (2,3):continue
            wheel((i-(int(w/.844)-1)/2)*.844,y+.076,-4.141,.395,[saff,'f98c25','ffcc55','e86425'][int(i*1.75+row)%4],8)
    for i in range(-2,3):
        y=4.91-max(0,abs(i)-1)*1.22
        box(2.102*i,y/2,-3.631,.156,y,.164,trim,.028)
    b.colbox((0,1.91,-4.171),(9.71,3.82,1.148))
    with place(-1.45,-2.26,-12):
        box(0,.447,0,2.644,.894,1.043,teal,.081)
        for y in (.149,.754):box(0,y,.523,2.618,.055,.053,brass,.011,M)
        box(0,.94,0,2.777,.147,1.179,trim,.032)
        b.colbox((0,.992,0),(2.71,1.985,1.11))
        for s in S:
            box(.914*s,1.91,0,.223,2.149,.366,frame,.04)
            box(.914*s,2.68,0,.273,.198,.405,copper,.022)
            wheel(0,1.018+(.326 if s>0 else 0),0,.529,bone,12)
        disk(0,1.66,0,.579,.145,honey,12)
        disk(0,1.796,0,.172,.88,frame,10)
        with b.at((.51,2.534,0),(0,0,-9)):
            box(0,0,0,4.036,.266,.277,teal,.042)
            for s in S:rod((1.786,0,s*.084),(1.786,-.711,s*.212),.027,brass)
            lat(1.786,-1.175,0,[(.338,0),(.371,.243),(.275,.54)],iron,9,M)
        token(-1.089,1.016,.382)
        for m in range(7):gem((m-3)*.342,.485,.528,.286,.381,edge)
    # ceremonial cushion and sleeping ginger tom
    with place(2.923,-2.4,-25):
        for r,y,c in [(1,0,frame),(.921,.159,brass),(.855,.257,wine)]:disk(0,y,0,r,.19,c,12)
        b.colbox((0,.357,0),(1.68,.714,1.668))
        puff(0,.531,0,1.553,.324,1.46,red)
        for s in S:
            box(.658*s,1.388,-.53,.084,2.196,.091,brass)
            with b.at((.667*s,1.786,-.435),(0,0,-6*s)):puff(0,0,0,.319,1.329,.333,field)
        lat(0,2.39,0,[(1.044,0),(1.043,.131),(.298,.549),(.078,.667)],wine,12,F)
        disk(0,2.393,0,1.061,.081,brass,12)
        ball(0,3.096,0,.13,.19,.13,brass)
        ball(.076,.853,0,.514,.248,.373,rust)
        ball(-.268,.91,.24,.263,.226,.236,honey)
        for s in S:
            rod((-.276+s*.135,1.011,.218),(-.276+s*.214,1.251,.218),.102,honey,.018)
            line(-.268+s*.051,.941,-.268+s*.132,.96,.469,.022,ink)
        ball(-.268,.89,.482,.052,.032,.024,wine)
        tube([(.384,.921,.109),(.547,.854,.354),(.396,.788,.521),(.129,.792,.483)],.082,honey,F)
    drop(1.512,3.074,-1.634);drop(-3.342,3.056,-2.722)
    stove(-4.298,.464,90,.88)
    seat(3.72,1.19,-70);marker(-.572,-.927,24)
    rug(.38,.88,2.279,'b04b33',0,.647)



saved=h.read
def proof(k):
    # The review helper loads the first set's orrery when a spin socket exists.
    h.read=lambda name:saved('lamp_c_spin' if name=='sand_b_spin' else name)
    try:h.review(k)
    finally:h.read=saved
def main():
    subset=[k for k in keys if k in args] or keys
    modes=[[],['reverse'],['night'],['reverse','night']] if 'four' in args else [[]]
    for k in subset:
        if not any(a in args for a in ('read','audit','onlysheet')):
            init(k);globals()[k]();details();finishwork();lived_in();h.finish(k,1.19)
            if k=='lamp_c':
                init(k);cog(0,0,0,.753,16,brass);h.finish(k+'_spin',.31)
        if 'review' in args:
            for opts in modes:
                args.extend(opts);proof(k)
                for a in opts:args.remove(a)
    if 'sheet' in args:
        for opts in modes:
            args.extend(opts);h.sheet(subset)
            for a in opts:args.remove(a)
    if 'audit' in args or 'check' in args:audit(subset)


# ---- the fjords
def lute(x,y,z,a,k=1,c=honey):
    with b.at((x,y,z),(0,0,a),k):
        for t,r in ((-.131,.367),(.206,.279)):
            ball(0,t,0,r,r*1.09,.127,c,10)
            with b.at((0,t,.114),k=(1,1.117,1)):loop(0,0,0,r*.773,.025,brass)
        sun(0,.058,.138,.118,ink,12);loop(0,.058,.14,.124,.014,light)
        box(0,.856,.106,.118,1.031,.081,frame,.017)
        panel(0,1.427,.101,.204,.28,.122,c)
        for i in (-1,0,1):box(.036*i,.594,.155,.01,1.624,.011,bone)
        for s in S:
            for t in (1.35,1.483):rod((0,t,.095),(.161*s,t,.095),.023,brass,.039)
        box(0,-.22,.15,.34,.061,.049,frame)
def north_c():
    shell({0:[(-2.7,2.49,1.71,2.15,8,True),(2.7,2.49,1.71,2.15,8,True)]},1.36)
    entry(1)
    with front(-2.89):h.drawing(0,2.581,.261,1)
    with place(3.883,-.936,-71):
        h.chest(0,0,c=red);token(.326,.836,.264)
    for i,x in enumerate([-1.37,-.469,.469,1.37]):
        lute(x,1.92,-4.226,8*(-1)**i,1.039,[rust,brass,teal,honey][i])
    for s in S:
        with place(-s*X,.5,s*90):
            for i in range(4):lute(-2.35+i*1.36,2.034,.256,27,.841,teal if i%2 else copper)
    with front(1.8):lute(0,2.27,.327,-14,.743)
    # triple coil contra-bass horn with rolled lip and actual dark throat
    with place(-1.47,-2.29,6):
        slab(0,.143,0,2.76,.286,1.335,frame,.191)
        slab(0,.313,0,2.64,.081,1.244,brass,.177,M)
        b.colbox((0,1.29,0),(2.61,2.58,1.22))
        for s in S:
            box(s*.624,.432,0,.216,.17,1.044,teal,.041)
            box(s*.624,.314,.663,.236,.276,.074,brass,.018,M)
        for i in range(3):
            x=.696-.382*i;z=-.246+.241*i
            tube([(x,2.274,z),(x,.977,z),(x-.151,.693,z),(x-.359,.552,z),(-.88,.552,z),(-1.068,.748,z),(-1.113,1.263,z),(-1.012,1.562,z),(-.765,1.717,z),(-.382,1.717,z),(-.247,1.523,z),(-.236,.915,z)],.126-i*.024,[brass,copper,honey][i],M,10)
        for i in range(3):
            x=-.677+i*.228
            disk(x,.771,.412,.082,.674,brass)
            disk(x,1.38,.412,.045,.268,iron)
            disk(x,1.611,.412,.095,.076,bone)
        tube([(-.623,1.038,.414),(-1.212,1.038,.413),(-1.406,1.251,.398),(-1.406,2.087,.398),(-1.297,2.244,.449),(-1.146,2.256,.593)],.048,brass)
        tube([(-.052,1.504,.236),(.282,1.884,.136),(.678,2.18,-.194)],.123,copper)
        with b.at((.688,2.059,-.24),(53,-28,-12)):
            pr=[(.142,-.28),(.193,.236),(.317,.662),(.587,.952),(1.037,1.175),(1.066,1.268)]
            b.lathe(pr,M,brass,24,cap=False)
            # inside rings
            for i,((r,y),(u,v)) in enumerate(zip(pr,pr[1:])):
                for (p,q),(g,f) in pairs(arc(1,24)):
                    patch([(p*(r-.047),y,q*(r-.047)),(g*(r-.047),y,f*(r-.047)),(g*(u-.047),v,f*(u-.047)),(p*(u-.047),v,q*(u-.047))],[ink,dark,nut,copper,brass][i],M,toward=(-p,0,-q))

            with up(0,1.255,0):hoop(0,0,0,1.043,.065,light,32)
    stove(2.284,-2.916,-16,1.205,True)
    for s in S:
        drop(3.491*s,2.936,-1.789,.978)
        seat(2.89*s,.392,-s*66,c=red)
    marker(.917,-1.287,-40);rug(.44,.61,2.382,red,0,.73)
def north_d():
    shell({0:[(-3.658,2.251,1.422,2.331,4,True),(3.658,2.251,1.422,2.331,4,True)]})
    entry(3)
    with place(0,-3.648):
        b.colbox((0,2.43,0),(5.22,4.86,1.284))
        for s in S:
            box(2.471*s,2.52,0,.286,5.04,.369,trim,.046)
            box(2.471*s,.147,0,.531,.294,2.049,frame,.047)
            beam((2.474*s,.19,.87),(2.474*s,1.861,.09),.177,frame,v=.022)
            for y in (.447,1.352,3.541,4.822):
                box(2.471*s,y,0,.33,.216,.441,frame,.031)
                gem(2.471*s,y,.229,.147,.183,edge)
        for y in (.64,3.611,4.84):
            rod((-2.83,y,0),(2.83,y,0),.162,honey,n=12,l='planks')
            for s in S:rod((2.68*s,y,0),(2.758*s,y,0),.187,brass)
        for i in range(46):
            u=(i-22.5)*.095
            box(u,2.704,.048,.021,4.33,.025,bone if i%3 else saff)
        # stepped tapestry, incomplete sky with individual trailing wefts
        for i in range(41):
            u=(i-20)*.103
            p=2.92-abs(u+.14)*.957 if abs(u+.14)<1.27 else 0
            v=max(2.316-abs(u-1.189)*.98,2.156-abs(u+1.32)*.782,p)
            y=2.953+.134*sin(i*.534)+.036*(i%3)
            for bot,top,c in [(.716,y,'bb3851'),(.722,v,ice),(.71,v-.306-.095*(i%3),blue if u<-.144 else '345790'),(.694,1.51+.186*sin(u*3),teal),(.67,1.124+.096*cos(u*5),field)]:
                flat(u-.052,u+.052,bot,top,.146+(.716-bot)*.441 if bot!=.722 else .147,c,F)
            if i%4==1:rod((u,y,.154),(u-.018,y-.321,.174),.014,saff,l=F)
        for u in np.arange(-1.82,1.9,.225):gem(u,.893,.186,.166,.216,light)
        sun(-1.409,2.568,.171,.238,saff,16)
        for i in range(11):
            x=i*.324-1.648
            with b.at((x,1.009,.234),k=.68+.23*cos(i*2.11)):
                art([(-.278,0),(0,.798),(.278,0)],0,'122f49',F)
        for s in S:
            for m in range(5):box(s*(2.012+m*.051),1.76,.124,.045,2.151, .045,[red,saff,teal,bone,red][m],0,F)
        for s in S:
            with place(s*2.476,0):
                hoop(0,1.39,.271,.314,.062,brass,12)
        rod((-2.31,.594,.249),(2.31,.594,.249),.17,red,n=12,l=F)
    dyes=['f74e37','f89e33','f6dc59','85c952','249c85','2fcbe5','325baa','aa52b1','df4172']
    for s in S:
        with place(s*3.32,-1.24,-s*55):
            box(0,3.628,0,3.218,.155,.149,frame,.026)
            for t in S:rod((t*1.427,3.64,0),(t*1.427,T,0),.034,brass)
            for i,c in enumerate(dyes):
                x=(i-4)*.337;y=2.35-.263*cos(i*1.669)
                tube([(x-.079,y+.32,.16),(x-.093,y,.128),(x,y-.077,.111),(x+.095,y,.123),(x+.087,3.541,.119),(x+.004,3.737,0),(x-.095,3.577,-.104),(x-.079,y+.32,.16)],.087,c,F,7)
                disk(x,y+.287,.109,.177,.153,light,8,F)
    drop(-1.931,3.14,-2.29);drop(2.729,2.995,-2.184)
    stove(4.395,1.42,-90,.83)
    seat(.454,-2.089,180);marker(-1.884,-1.734,100)
    rug(-.672,.621,2.361,wine,18,.718)


# ---- water and paper
def water(x,z,w,d,y,deep=False):
    c='113954' if deep else '087db2'
    with place(x,z,y=y):
        with up(0,0,0):art([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)],0,c,P,.121 if deep else .328)
        for _ in range(96):
            u=b.r.uniform(-w*.467,w*.467);v=b.r.uniform(-d*.46,d*.46)
            with place(u,v,b.r.uniform(-21,21),.006),up(0,0,0):
                l=min(w*.056,b.r.uniform(.076,.517))
                art([(-l,0),(0,.016),(l,0),(.08,-.018)],0,['3493b2','83e9ed','ffb354' if deep else '57bbdd'][_%3],P,.371)
def sand_c():
    shell({0:[(0,2.199,2.271,2.17,12,True)],3:[(-.66,2.12,1.468,2.27,6,True)]})
    rect(-X,-2.23,-D,D);rect(2.23,X,-D,D)
    rect(-2.23,2.23,-D,-3.41);rect(-2.23,2.23,.424,D)
    rect(-2.23,2.23,-3.41,.424,-.731,teal,'tile')
    # broad marble stair runs down opposite the incoming player
    with place(0,.424,y=-.731):
        with place(0,-1.21,180):ramp(0,0,4.46,.731,1.21,4,'cee1df','marble')
    for i in range(3):
        x,z,a,w=[(0,-3.41,0,4.47),(-2.23,-1.493,90,3.845),(2.23,-1.493,-90,3.845)][i]
        with place(x,z,a):
            box(0,-.413,-.021,w,.866,.06,field,0,'tile')
            for m in range(12):
                u=(m-5.5)*w/12
                box(u,.076,-.072,w/12-.006,.164,.298,bone,.019,'marble')
                gem(u,-.232,.017,.284,.343,brass)
                gem(u,-.233,.02,.176,.214,aqua)
    water(0,-2.067,4.446,2.687,-.424)
    for s in S:
        x=2.808*s
        for z in (-3.445,-.248):
            lat(x,0,z,[(.476,0),(.501,.199),(.36,.369),(.268,.566),(.211,2.91),(.428,3.163),(.492,3.48),(.375,3.87),(.32,5.12)],clay,10,'marble')
            b.colbox((x,1.78,z),(.698,3.56,.698))
            for y,r in ((.187,.476),(.57,.296),(2.892,.268),(3.31,.498)):disk(x,y,z,r,.087,teal,10)
        drop(s*2.15,2.62,-2.709,.94)
        # long-necked water pots on the far ledge
        for i in range(3):
            with place((1.57-i*.546)*s,-4.028,y=0,k=1.031-i*.176):
                lat(0,0,0,[(.224,0),(.365,.426),(.318,.683),(.109,.82),(.138,1.03)],teal if i%2 else rust,12,P,s=True)
                R.handle(.263,.581,0,teal,2.02);disk(0,1.015,0,.169,.068,brass)
        with place(s*1.716,-3.692):
            rod((0,.143,0),(0,2.15,0),.084,brass)
            tube([(0,2.113,0),(0,2.311,.034),(0,2.4,.301),(0,2.222,.543),(0,2.09,.55)],.11,brass)
            b.cyl((0,-.428,.553),(0,2.156,.553),.039,.057,P,'60d9ff',8,emit=.662)
            for m in range(3):ring(0,-.402,.553,.086+m*.086,.021,aqua)
    for m in range(13):
        with place(0,0,m*360/13):
            for g in range(4):
                with b.at((0,T-.035-g*.053,.35+g*.529),(90+g*8,0,0)):
                    for i in S:
                        art([(0,.078),(.414*i,-.08),(.622*i,-.396),(.406*i,-.147)],0,'6cbace',P,.278)
    entry(0);stove(4.763,1.664,-90,.79)
    seat(-3.542,1.238,95);marker(-1.495,.985,140)
def bird(x,y,z,a,k):
    with b.at((x,y,z),(7,a,-11),k):
        for s in S:
            for q,c in [([(-.381,0,0),(.169,-.136,.046*s),(.32,.046,0)],bone),
                        ([(.151,-.116,.04*s),(.378,.356,0),(.297,.048,0)],light),
                        ([(.309,.34,0),(.495,.298,0),(.343,.265,.044*s)],saff),
                        ([(-.219,.025,0),(.134,-.071,.04*s),(-.294,.362,.493*s)],bone),
                        ([(.137,-.069,.04*s),(.093,.133,.412*s),(-.294,.362,.493*s)],'f3bb87')]:
                face(q,c);face(q[::-1],c)
def sand_d():
    shell({2:[(1.949,2.26,1.782,1.984,6,True)],4:[(-.948,2.243,1.654,2.122,8,True)]},1.086)
    entry(1)
    box(.277,.219,-3.201,8.897,.438,2.701,'ebba96',.045,'tile')
    b.colbox((.277,.219,-3.201),(8.897,.438,2.701))
    ramp(.277,-.891,8.884,.438,.967,3,'f0c6a4','marble')
    with place(0,-4.137):
        box(0,2.085,-.151,8.265,3.271,.173,'582836')
        b.colbox((0,2.045,0),(8.271,3.21,.482))
        for i in range(6):box(0,.522+i*.624,.044,8.267,.077,.498,trim,.013)
        for i in range(21):box((i-10)*.411,2.068,.033,.058,3.182,.464,honey)
        for i in range(20):
            x=(i-9.5)*.411
            for m in range(5):
                y=.561+m*.624
                if (i*7+m*3)%9<3:continue
                for t in range(1+(m+i)%3):
                    box(x,y+.051+t*.105,.13,.298,.096,.383,[bone,clay,teal,red][(i+m+t)%4])
                box(x,y+.064,.334,.057,.114,.025,red)
        for i in range(10):
            rod(((i-4.5)*.82,3.701,0),((i-4.5)*.82,3.957,0),.153,brass,.008)
    with place(.315,-2.616,y=.438):
        h.desk(0,0,0,3.192,'ink',False)
        token(1.016,.918,.279)
        with up(.39,.924,.216,11):
            art(cut(.56,.363,.017),0,bone)
            sun(.181,-.061,.003,.048,red)
        bird(.831,.991,-.181,-35,.659)
    for i in range(3):drop((i-1)*1.976+.27,2.831-.21*abs(i-1),-2.569,1.09)
    for i in range(14):
        x=(i-6.5)*.565;y=3.646+.287*sin(i*.661);z=-1.918+.429*cos(i)
        rod((x,y,z),(x,T,z),.006,trim,n=4)
        bird(x,y,z,-23+i*38,.684+.226*(i%3))
    stove(-4.954,.589,90,.84)
    seat(2.389,-2.397,-82,.438);marker(-1.884,-2.449,83,.438)
    rug(.447,1.029,1.82,teal,4,.812)


# ---- painted wagons and felt
def hub(x,y,z,r,c):
    with place(x,z,y=y,k=r):
        hoop(0,0,0,1,.092,c,24)
        hoop(0,0,.072,.954,.041,brass,24)
        for i in range(12):
            with b.at(r=(0,0,i*30)):
                beam((0,.097,0),(0,.963,0),.068,trim,v=.013)
                gem(0,.801,.042,.087,.153,bone)
        rod((0,0,-.194),(0,0,.153),.202,frame,n=12)
        rod((0,0,.133),(0,0,.224),.147,brass,n=12)
        star(0,0,.226,.118,red)
def steppe_c():
    shell({0:[(0,2.161,1.92,1.669,8,True)],1:[(.289,2.212,1.789,1.423,4,True)]})
    for s in S:
        with place(s*X,0,-s*90):
            if s>0:box(0,1.758,.198,9.49,3.516,.266,field)
            for i in range(6):
                x=(i-2.5)*1.536
                if s<0 and abs(x)<1.63:continue
                panel(x,1.764,.368,1.482,2.986,.204,frame,.13)
                panel(x,1.76,.488,1.308,2.768,.062,red,.123)
                panel(x,1.76,.536,1.209,2.667,.061,field,.113)
                R.rosette(x,2.542,.57,.413,saff,bone,rust)
                for y in (.84,1.278,1.576):
                    gem(x,y,.579,.782,.378,saff)
                    gem(x,y,.583,.565,.246,red)
                for y in (.591,1.84,2.915):
                    box(x-.58,y,.591,.259,.111,.077,brass,.016)
                    R.pin(x-.526,y,.64)
            b.colbox((0,1.67,.265),(9.59,3.34,.54))
            # two wheel wells, latched folding leaf and chain stays
            for u in (-3.12,3.12):
                hub(u,.542,.65,.897,frame)
                b.colbox((u,.669,.626),(1.947,1.338,.417))
            if s>0:
                sleep(0,1.256,0,wine)
                box(0,1.723,.651,2.44,2.475,.126,ink,.031)
                for t in S:
                    rod((1.082*t,.636,1.905),(1.082*t,2.655,.711),.028,brass)
                    rod((1.082*t,.66,.605),(1.082*t,.66,.802),.121,copper)
            else:
                box(0,.871,1.039,2.38,.132,1.081,trim,.031)
                b.colbox((0,.465,1.048),(2.36,.93,1.048))
                for t in S:
                    beam((1.018*t,.802,1.422),(1.018*t,.189,.314),.08,red)
                    disk(t*.879,.938,1.167,.168,.034,bone)
                    R.mug(t*.745,.977,1.201,71)
                token(.172,.94,1.294)
                seat(-.475,2.083,180)
    # narrow the painted inner aisle toward a seat for the driver
    with place(0,-4.194):
        for t in S:
            hub(t*2.537,1.902,-.309,1.146,red)
            banner(t*1.354,2.171,-.53,field,.672)
        box(0,.344,0,2.644,.688,1.015,red,.07)
        puff(0,.666,0,2.673,.288,1.094,field)
        b.colbox((0,.381,0),(2.636,.762,1.04))
        for t in S:puff(t*.922,.944,0,.633,.432,.773,saff,t*13)
        marker(0,.126,0,.814,True)
        drop(-1.413,2.627,1.092,.818)
    for s in S:
        with front(s*2.606):
            h.chest(0,.761,c=field)
            banner(0,2.187,.338,red)
    stove(2.415,-2.679,-49,.538)
    drop(1.714,2.632,2.839,.864)
    marker(-.927,-2.586,38)
    for i in range(3):rug(0,(i-1)*2.218,1.26,red,0,.853)
def foal():
    chestnut='ad4827'
    ball(0,.586,0,.836,.456,.426,chestnut,12,'fur')
    ball(-.592,.596,0,.439,.475,.427,chestnut,10,'fur')
    for s in S:
        with place(s*.367,.302,s*9):
            ball(0,.344,0,.457,.154,.189,oak)
            ball(-.291,.327,.038,.137,.123,.177,ink)
    tube([(-.856,.568,0),(-1.042,.559,.081),(-1.182,.35,.23),(-1.046,.308,.589)],.138,dark,F,9)
    b.loft([((x,y,z),r,r*.878) for x,y,z,r in [(.34,.538,0,.334),(.626,.977,0,.365),(.71,1.378,.08,.237)]],'fur',chestnut,12)
    with place(.747,.187,31,1.356):
        ball(0,0,0,.321,.373,.374,chestnut,12)
        ball(0,-.133,.217,.257,.26,.338,honey,12)
        ball(0,-.212,.471,.271,.173,.204,'56343f',12)
        ball(0,.028,.316,.068,.253,.103,bone,8)
        for s in S:
            with b.at((.214*s,.226,0),(0,0,-s*19)):
                lat(0,0,0,[(.086,0),(.111,.198),(.019,.434)],chestnut,8)
                gem(0,.203,.101,.119,.259,wine)
            ball(.135*s,-.191,.646,.047,.042,.03,ink,6)
            with b.at((s*.249,.033,.207),(0,s*41,0)):
                loop(0,.04,.037,.086,.023,ink,8,196,344)
        for i in range(6):ball(.078*sin(i),.326-.123*i,-.065-i*.103,.146,.139,.176,dark,8,'fur')
def steppe_d():
    shell({1:[(0,2.213,1.439,1.467,8,True)],11:[(0,2.213,1.439,1.467,8,True)]})
    # Interrupted annular sleeping platform. Front quadrants remain flush.
    for i in range(-3,4):
        with place(0,0,30*i):
            p=[(s*(r*tan(pi/12)+.003),-r) for r,s in [(3.16,-1),(4.98,-1),(4.98,1),(3.16,1)]]
            with b.collide():b.prism(p,0,.376,'planks',wood)
            box(0,.219,-3.166,1.704,.319,.065,frame)
            for x in np.arange(-.696,.756,.226):gem(x,.224,-3.128,.173,.221,saff)
            if i%2==0:
                with place(0,-4.166,y=.376,k=.904):sleep(0,0,0,[red,teal,blue][i//2+1])
                b.anchor[list(b.anchor)[-1]]=(b.M@np.array([0,0,-2.746,1]))[:3].tolist()
                if i==0:
                    b.anchor.pop(list(b.anchor)[-1]);banner(0,2.41,-4.734,field,.886)
            elif abs(i)==3:
                with place(0,0,y=.376):h.chest(0,-4.184,c=red)
            else:
                for t in S:puff(.366*t,.529,-4.103,.681,.301,.901,saff if t>0 else red)
            if abs(i)==2:drop(0,2.75,-3.426,.847)
    with place(0,-1.417):
        disk(0,0,0,1.582,.186,honey,20,'thatch')
        for i in range(150):
            a=b.r.random()*tau;r=1.52*sqrt(b.r.random())
            with b.at((r*sin(a),.194,r*cos(a)),(b.r.uniform(-18,18),i*137,0)):
                box(0,0,0,.357,.038,.042,[saff,light,honey][i%3],0,'thatch')
        for i in range(12):
            with place(0,0,i*30):
                lat(0,0,1.579,[(.097,0),(.078,.72),(.137,.822),(.064,.937)],frame,7)
                disk(0,.649,1.579,.103,.114,brass)
                for y in (.271,.604):
                    if i in (0,11) and y>.5:continue
                    beam((0,y,1.58),(.79,y,1.369),.106,trim,v=.017)
                b.colbox((.199,.382,1.457),(.84,.764,.236))
        b.colbox((0,.565,0),(2.231,1.13,1.681))
        with place(0,0,9):foal()
    for s in S:
        with place(0,0,131*s):
            banner(0,2.224,-4.683,red,.94)
            if s<0:
                supper(0,-4.201,0,2.131)
                seat(-.273,-3.221,180)
                drop(-.831,2.492,-3.857,.877)
            else:stove(0,-4.126,0,.894)
    rug(0,2.146,1.625,blue,0,.783)
    marker(1.837,.363,-121)


# ---- along the canal
def cog(x,y,z,r,n,c):
    with place(x,z,y=y,k=r):
        for i in range(n):
            with b.at(r=(0,0,i*360/n)):
                box(0,.916,0,2.47/n,.173,.171,c,.018,M)
                b.extr([(-2.77/n,.704),(2.77/n,.704),(2.8/n,.873),(-2.8/n,.873)],.121,M,c)
        for i in range(6):
            with b.at(r=(0,0,i*60)):
                box(0,.422,0,.098,.64,.108,c,.016,M)
                R.pin(0,.783,.071,.041)
        rod((0,0,-.127),(0,0,.114),.238,c,n=12)
        rod((0,0,.112),(0,0,.151),.121,iron,n=8)
def clockface(x,y,w):
    h.window(x,y,w,w,32,True)
    with place(x,0,y=y):
        for r,c in [(1.991,frame),(1.467,frame),(1.392,brass),(.53,iron),(.372,copper)]:
            hoop(0,0,.197,r,.043 if r!=1.991 else .106,c,32)
        for i in range(60):
            with b.at(r=(0,0,i*6)):
                box(0,1.731,.197,.105 if not i%5 else .043,.404 if not i%5 else .143,.103,frame)
                if not i%5:
                    gem(0,1.73,.255,.071,.136,brass)
                    if i%15:beam((0,.396,.055),(0,1.465,.055),.051,iron)
        for a,r in [(47,1.663),(-66,1.232)]:
            with b.at((0,0,.252+a*.0008),(0,0,a)):
                box(0,r*.37,0,.107,1.14*r,.115,frame)
                gem(0,r*.848,.069,.308,r*.324,iron)
                gem(0,r*.848,.071,.141,r*.184,brass)
        rod((0,0,-.28),(0,0,.568),.197,brass,n=12)
        cog(0,0,.469,.541,12,copper)
def lamp_c():
    shell({0:[(-.718,2.424,4.15,4.15,-1,True)],1:[(.24,2.258,1.657,2.333,4,True)]})
    with place(2.37,-3.458):
        for s in S:
            box(.888*s,2.217,0,.177,4.434,.281,frame,.022)
            box(.888*s,.191,0,.327,.382,1.251,trim,.035)
        for y in (.81,2.23,3.973):box(0,y,0,2.24,.204,.227,frame,.041)
        b.colbox((0,2.069,0),(2.146,4.138,.625))
        b.mark('spin',(0,2.23,.586))
        for x,y,r,n in [(-.639,3.201,.483,10),(.432,3.47,.653,14),(-.758,1.165,.664,14),(.459,1.246,.396,9)]:
            cog(x,y,.43,r,n,copper if x<0 else honey)
            rod((x,y,-.546),(x,y,.43),.079,iron)
        rod((0,2.23,-.18),(0,2.23,.67),.086,iron)
        for s in S:
            rod((s*.688,3.6,.823),(s*.688,.574,.823),.02,brass)
            lat(.688*s,.347,.823,[(.133,0),(.165,.077),(.164,.417),(.081,.552)],brass,10,M)
    sleep(3.747,-1.558,-90,'a93644')
    with place(-3.83,-2.183,90):
        supper(0,0,0,2.311)
        seat(.817,1.121,149)
        drop(-.36,2.461,.148)
    stove(-3.826,1.449,90,.887)
    with front(2.485):rack(0,.494,0)
    with front(-2.489):
        h.chest(0,.81,c=field)
        for s in S:banner(s*.541,2.351,.29,red,.831)
        drop(0,2.066,1.411,.764)
    marker(-1.497,-2.928,79)
    drop(.838,3.644,-2.259,.914)
    rug(.049,.804,2.422,'b93c4d',2,.819)
def skiff():
    # double-ended, clinker planked boat with an open gunwale
    def p(t,s,r=1,y=0):
        return (t*3.374,.153+.63*abs(t)**3+y,(1-.989*abs(t)**1.819)*s*r)
    for s in S:
        for i in range(14):
            a,d=[m/7-1 for m in (i,i+1)]
            for m in range(4):
                y=m*.179;r=(.276,.611,.812,.936,1)
                q=[p(a,s,r[m],y),p(a,s,r[m+1],y+.184),p(d,s,r[m+1],y+.184),p(d,s,r[m],y)]
                patch(q,[iron,teal,'17898c',honey][m],toward=(0,0,s));patch([(x,h,z-.027*s) for x,h,z in q],wood,toward=(0,0,-s))
                beam(q[1],q[2],.075 if m<3 else .112,frame if m!=2 else brass)
            beam(p(a,s,.319,0),p(d,s,.319,0),.096,frame)
            patch([p(a,s,.3),p(d,s,.3),p(d,0),p(a,0)],frame,toward=(0,-1,0))
    for x in (-1.64,0,1.64):
        box(x,.739+.054*abs(x),0,.408,.084,1.754-.343*abs(x),wood,.016,'planks')
    for t in (-.63,.63):
        for s in S:
            x,y,z=p(t,s,1.083,.66)
            tube([(x,.201,0),(x,.299,z*.731),(x,y,z),(x,2.084,z*.749),(x,2.293,0)],.056,light,F,7)
        rod((x,2.149,0),(x,4.03,0),.048,brass)
        hoop(x,2.383,0,.222,.054,frame)
def lamp_d():
    shell({0:[(-3.665,2.423,1.468,2.541,4,True),(3.665,2.423,1.468,2.541,4,True)]})
    rect(-X,X,-.727,D)
    rect(-X,X,-D,-.727,-.694,ink,'brick')
    water(0,-2.848,X*2,4.247,-.314,True)
    for s in S:
        with place(s*X,-2.85,-s*90):flat(-2.14,2.14,-.711,.02,0,ink,'brick')
    flat(-X,X,-.712,.02,-D,ink,'brick')
    box(0,-.353,-.669,2*X,.706,.176,frame,0,'brick')
    b.colbox((0,-.071,-.663),(2*X,1.096,.18))
    for i in range(14):box((i-6.5)*.851,.014,-.706,.844,.105,.48,'bea198',.023,'flagstone')
    for x in (-4.75,-2.48,2.48,4.75):
        lat(x,-.699,-.857,[(.181,0),(.189,1.304),(.236,1.36),(.234,1.469)],oak,10,'planks')
        for g in range(3):disk(x,.33+g*.067,-.857,.217,.056,light,10,F)
        b.colbox((x,.153,-.857),(.392,1.29,.392))
    for i in (-1,0,1):
        a,d=[-4.75,-2.48,2.48,4.75][i+1:i+3]
        tube([(a,.44,-.85),((a+d)/2,.148,-.85),(d,.44,-.85)],.039,honey,F,7)
    with place(.13,-2.959,-8,.721):skiff()
    for s in S:
        with place(s*4.71,-2.669):
            box(0,2.002,0,.345,5.381,.438,frame,.049)
            box(0,3.655,0,.493,.415,.573,copper,.049)
            beam((0,2.721,0),(-1.315*s,4.201,0),.29,frame,v=.041)
            drop(-.521*s,2.461,.139,1.132)
            drop(-1.22*s,.668,.543,.756,brass,False)
    box(0,4.271,-2.669,2*X,.32,.389,frame,.042)
    entry(0)
    stove(-5.037,.977,90,1.064)
    with place(5.174,.798,-90):
        rack(0,0,0,2.118)
        barrel(-1.618,.138)
    marker(-2.332,.778,41)
    seat(2.724,1.639,-66);rug(.458,1.904,1.943,wine,0,.7)


# ---- fungal groves
def caps(x,z,k=1):
    with place(x,z,k=k):
        for i in range(4):
            mus((-.38,.13,.437,-.056)[i],0,(-.236,-.313,.212,.468)[i],(1.255,1.831,1.085,.714)[i],[iris,aqua,'7797ff','f598f4'][i])
        b.colbox((0,.674,0),(1.089,1.348,1.178))
        b.mark('cool',(.156,1.633,.743))
def moth(x,y,z,k=1):
    with b.at((x,y,z),(0,0,-13),k):
        for s in S:
            with b.at(k=(s,1,1)):
                for i,poly in enumerate([
                    [(0,.072),(.454,.526),(1.12,.871),(1.461,.839),(1.312,.279),(.973,-.061),(.414,-.243)],
                    [(.086,.075),(.848,-.036),(1.077,-.451),(.964,-.882),(.645,-.691),(.499,-1.246),(.276,-.632)]]):
                    u,v=(.704,.254) if not i else (.559,-.339)
                    for n,(r,c) in enumerate([(1,ink),(.938,'f3cd92'),(.88,iris if i else teal),(.764,'a26fdf' if i else '48d8d2')]):
                        q=[(u+(a-u)*r,v+(d-v)*r) for a,d in poly]
                        for a,d in pairs(q):art([(u,v),a,d],n*.014-i*.071,c,F,.206 if n==3 else 0)
                    for a,d in poly:line(.089,.039,a*.91,d*.91,.062-i*.072,.019,iris if i else teal)
                    for g,(r,c) in enumerate([(.239,ink),(.194,saff),(.154,wine),(.104,ink)]):
                        sun(u+.13,v,.073+.007*g-i*.072,r*(1-.265*i),c,12)
                    star(u+.086,v+.031,.108-.072*i,.066,bone)
                    for m in range(4):
                        gem(.592+.161*m,.484+.077*m if not i else -.512,.091-i*.072,.065,.093,bone)
                tube([(.009,.322,.182),(.138,.672,.16),(.317,.793,.117),(.476,.81,.108)],.021,ink)
                ball(.474,.811,.112,.056,.056,.046,light)
        for i in range(6):
            r=.173-.017*i
            ball(0,.263-i*.153,.152,r,.138,r,ink if i%2==0 else wine)
        ball(0,.381,.188,.217,.178,.164,dark)
        for s in S:loop(s*.088,.418,.351,.051,.014,light,7,187,353)
def glow_c():
    shell({0:[(0,2.372,3.735,3.735,24,False)]},1.941)
    with place(0,-4.292):moth(0,2.428,0,1.055)
    for s in S:
        caps(3.48*s,-2.861,1.149)
        with place(s*3.213,-2.657):
            for i in range(5):
                x=s*(-1.032+.511*i);z=.456+.521*sin(i*4.43)
                y=2.609+.652*cos(i*2.12+s)
                rod((x,y,z),(x,5.151,z),.012,ice,l=F)
                with place(x,z,y=y,k=.85+.22*sin(i)):
                    lat(0,0,0,[(.046,-.661),(.251,-.128),(.245,.228),(.064,.529)],['ff9caf','ffcb8e','ee8bff'][i%3],9,F,.829,True)
                    for m in range(6):
                        with b.at((0,.116*m-.339,0),(m*16-42,0,0)),up(0,0,0):
                            hoop(0,0,0,.244-.027*abs(m-3),.013,bone,9,F)
                if i==2:b.mark('warm',(x,y-.707,z+.22))
            for y,z in [(1.446,-.742),(4.67,.891)]:
                beam((-2.237,y,z),(2.237,y,z),.052,frame)
            for g in (-1.655,1.655):
                rod((g,1.44,-.742),(g,4.69,.891),.034,brass,n=5)
            for i in range(9):
                x=s*(i*.32-1.457)
                for t in S:
                    rod((x,1.446,-.742),(x+.779*t,4.67,.891),.012,'c7d4fa',n=4,l=F)
            for i in range(7):
                y=2.271+i*.274
                z=-.742+(y-1.446)*1.633/3.224
                tube([(-1.66,y,z),(0,y-.155,z-.078),(1.66,y,z)],.012,ice,F,4)
    with place(-.417,-3.629):
        h.chest(0,0,c=iris)
        token(-.396,.832,.243)
        h.potion(.387,.832,.037,1.681,aqua)
    with front(-3.013):
        sleep(0,.908,0,iris);banner(0,2.378,.234,blue)
        drop(.96,2.452,1.44,.92)
    with front(2.937):
        rack(0,.509,0);moth(0,2.94,.281,.581)
    stove(-4.299,.691,90,.791)
    seat(2.357,-1.214,-63);marker(-1.788,-1.296,23)
    rug(-.227,.082,2.374,iris,0,.86)
def dough(x,y,z,k=1):
    with place(x,z,y=y,k=k):
        lat(0,0,0,[(.191,0),(.366,.203),(.376,.336)],teal,12,P)
        disk(0,.281,0,.394,.072,brass,12)
        lat(0,.314,0,[(.352,0),(.339,.115),(.215,.204),(.064,.219)],'ffc678',12,F,.742,True)
        for m in range(5):
            with place(0,0,m*72):gem(0,.199,.366,.081,.144,bone)
def glow_d():
    shell({4:[(1.216,2.255,2.162,2.036,10,False)]},.938)
    with place(-.31,-3.11):
        b.colbox((0,1.53,0),(3.391,3.061,2.387))
        lat(0,0,0,[(1.79,0),(1.861,.266),(1.614,.719),(1.628,1.788),(1.54,2.138),(1.13,2.734),(.582,3.064),(.469,4.905)],'925375',18,'brick',s=True)
        for y,r in [(.211,1.927),(.721,1.74),(2.961,.861),(3.241,.592)]:disk(0,y,0,r,.154,brass,16)
        with place(0,1.532,y=1.625):
            for i in range(16):
                with b.at(r=(0,0,i*22.5)):
                    box(0,1.052,0,.42,.416,.518,['9d6183','c4777c','cd968b'][i%3],.058,'castle')
                    gem(0,1.04,.263,.123,.253,brass)
            hoop(0,0,.103,.862,.054,copper,24)
            sun(0,0,.08,.884,ink,24)
            for u in range(6):
                r=.802-u*.103
                art(arc(r,24),.086+u*.003,['a32531','cb3233','f54528','ff711b','ff9249','ffb646'][u],P,.22+.092*u)
            for i in range(9):
                x=(i-4)*.151
                art([(x-.133,-.436),(x+.133,-.433),(x+.085,-.195),(x+.09*sin(i),.358+.251*sin(6*i))],.131,'ffb743',P,.964)
        box(0,1.042,1.763,2.179,.16,.743,copper,.037,M)
        for m in range(3):ball((m-1)*.572,1.246,1.824,.265,.148,.181,honey)
        b.mark('hearth',(0,0,2.815));b.mark('warm',(0,1.463,2.289))
    for s in S:
        x=s*2.893-.306
        with place(x,-2.82):
            for m in range(5):
                p=[(1.243*s,0,(m-2)*.548),(.265*s,.24,(m-2)*.332),(0,.916,(m-2)*.192),(-s*.198,2.381,0),(-s*.526,3.617,0),(-s*1.915,4.612,.143),(-s*2.73,5.446,.411)]
                b.loft([((u+s*.333*sin(m),y,z+.356*cos(m)),r,r) for (u,y,z),r in zip(p,[.179,.434,.467,.411,.449,.351,.247])],'bark',['3a2751','68395c','834667','5a355f','46244c'][m],9)
            b.colbox((0,1.719,0),(1.421,3.438,1.485))
            caps(.799*s,1.324,.99)
        with place(s*3.315,-.68,-s*38):
            box(0,.47,0,2.124,.94,.857,field,.056)
            box(0,.967,0,2.288,.115,.951,trim,.023)
            b.colbox((0,.511,0),(2.251,1.022,.934))
            for i in range(3):
                if i==0 and s>0:token(-.672,1.027,.017)
                else:dough((i-1)*.713,1.027,0,.854+.171*sin(i))
            for i in range(5):R.rosette((i-2)*.367,.498,.434,.163,brass,lilac,edge)
            drop(.763,2.946,-.083,1)
    with front(2.892):
        sleep(0,.921,0);banner(0,2.121,.28,iris)
    with front(-3.041):
        rack(0,.465,0);drop(.46,2.715,1.376,.917)
    marker(-1.565,1.288,35);seat(2.586,1.395,-85)
    rug(-.583,2.126,1.739,'cb5466',0,.826)


# ---- copper district
def bell(x,y,z,k,c=brass):
    with place(x,z,y=y,k=k):
        lat(0,0,0,[(.72,0),(.766,.087),(.631,.182),(.472,.468),(.366,1.021),(.262,1.189),(.094,1.231)],c,12,M,s=True)
        for y,r in [(.167,.671),(.252,.596),(.857,.437)]:disk(0,y,0,r,.038,frame,12)
        hoop(0,1.299,0,.107,.034,c,10)
        for i in range(8):
            with place(0,0,i*45):gem(0,.591,.477,.13,.231,light)
def kiln_c():
    shell({0:[(-3.212,2.531,1.861,2.598,6,True),(3.212,2.531,1.861,2.598,6,True)]})
    entry(1)
    with place(-.601,-1.721):
        # cast bell set mouth upwards into sand
        lat(0,0,0,[(1.196,-.102),(1.34,.317),(1.708,.775),(1.857,.833),(1.902,.96),(1.788,1.084)],copper,28,M,s=True)
        for y,r,c in [(.27,1.374,brass),(.522,1.545,frame),(.842,1.916,brass),(.956,1.922,brass)]:
            disk(0,y,0,r,.059,c,28)
        lat(0,1.084,0,[(1.707,0),(1.707,.013)],'168d94',28,P,.218)
        for i in range(20):
            with place(0,0,i*18):
                with b.at((0,.655,1.631),(39,0,0)):
                    gem(0,0,.018,.314,.204,light)
                    gem(0,0,.028,.176,.122,red)
                ball(0,.017,1.453,.446,.133+.067*cos(i*4),.617+.105*sin(i*22),'dca770' if i%2 else 'e7ba81',7,'sand')
                b.colbox((0,.461,1.538),(.616,1.041,.574))
        b.colbox((0,.492,0),(2.441,1.017,2.441))
        for m in range(13):
            a=m*2.436
            ball(1.442*cos(a),1.134,1.416*sin(a),.12,.081,.127,ice,7)
        box(1.123,1.175,0,.577,.104,3.319,wood,.023,'planks')
        token(1.132,1.231,1.285)
        R.bottle(1.116,1.236,.403,blue,1.41)
        R.mug(1.108,1.231,.738)
        # water delivery
        tube([(-1.949,0,-.369),(-1.949,1.393,-.369),(-1.854,1.696,-.369),(-1.639,1.782,-.369),(-1.436,1.746,-.369),(-1.436,1.511,-.369)],.091,brass,M,10)
        for i in range(3):ring(-1.434,1.101,-.369,.116+i*.106,.019,aqua)
        for s in S:
            box(2.474*s,2.118,-1.246,.305,4.236,.418,iron,.04,M)
            b.colbox((2.474*s,2.118,-1.246),(.326,4.236,.418))
            beam((2.474*s,2.792,-1.246),(s*1.213,4,-1.246),.207,copper,M,v=.034)
            for y in (.291,2.896,3.865):box(2.474*s,y,-1.246,.407,.228,.514,copper,.034,M)
            drop(2.488*s,2.219,-.42,1.081)
        box(0,4.096,-1.246,5.84,.408,.454,copper,.05,M)
        hub(0,3.681,-.934,.561,iron)
        for s in S:rod((s*.48,3.694,-.861),(s*.48,2.683,-.861),.042,brass)
        box(0,2.773,-.875,1.129,.217,.233,iron,.029)
        tube([(0,2.771,-.876),(0,2.416,-.876),(.117,2.259,-.876),(.293,2.287,-.876),(.348,2.471,-.876)],.066,brass)
    for i in range(3):
        bell(3.605+.895*sin(i*3.562),0,-3.701+i*1.316,[1.41,.81,.666][i],['8e6763',copper,brass][i])
    b.colbox((3.811,.544,-2.731),(1.883,1.088,3.421))
    stove(-4.846,.58,90)
    seat(2.876,.721,-74);marker(-2.48,.514,53)
def bucket(x,z,k=1):
    with place(x,z,k=k):
        lat(0,0,0,[(.276,0),(.351,.542),(.37,.618)],red,10,M)
        disk(0,.609,0,.388,.054,brass,10)
        lat(0,.657,0,[(.355,0),(.166,.088)],light,10,'sand')
        tube([(.374*cos(i*pi/12),.51+.478*sin(i*pi/12),0) for i in range(13)],.023,iron)
        gem(0,.31,.327,.21,.222,bone)
def rocket(x,y,z,c,k=1):
    with place(x,z,y=y,k=k):
        disk(0,0,0,.025,.796,wood,6,P)
        disk(0,.419,0,.136,.559,c,10,P)
        for t in (.434,.884):disk(0,t,0,.144,.062,brass,10)
        rod((0,.971,0),(0,1.307,0),.207,rust,.017,10,P)
        star(0,.691,.141,.103,bone)
        for s in S:
            art([(s*.127,.516),(s*.227,.297),(s*.079,.375)],0,brass)
def kiln_d():
    shell(minewindows(3));entry(2)
    for s in S:
        with place(3.471*s,-3.877):
            box(0,1.734,-.283,2.856,3.464,.132,ink)
            b.colbox((0,1.72,0),(2.861,3.44,.73))
            for t in S:box(1.371*t,1.79,0,.173,3.58,.751,copper,.025,M)
            for i in range(5):
                y=.168+i*.827
                box(0,y,0,2.847,.112,.761,copper,.016,M)
                if i==4:break
                for m in range(5):
                    x=(m-2)*.488;c=[red,teal,blue,rust][(i+int(s))%4]
                    disk(x,y+.057,.083,.201,.606,c,8,M)
                    disk(x,y+.594,.083,.22,.076,brass,8)
                    gem(x,y+.337,.292,.196,.237,light)
                    gem(x,y+.337,.294,.094,.133,c)
    with place(0,-4.251,y=2.379):
        panel(0,0,.032,3.343,2.957,.211,copper,.166,M)
        panel(0,0,.153,3.172,2.811,.092,brass,.129,M)
        panel(0,0,.207,3.037,2.667,.064,'ab7263',.105,'brick')
        for i in range(51):
            with b.at((0,0,.249+i*.0002),(0,0,i*137.1)):
                t=b.r.uniform(.55,1.251)
                art([(-.267,.139),(.279,.16),(.144,t*.655),(0,t)],0,['593a44','422838','2e2030'][i%3],'ash')
                if i%2:sun(.174,t,.001,.04,ink)
        sun(0,0,.269,.674,'231b27',21)
        # untouched outline where a spanner hung
        with b.at((.024,0,.284),(0,0,-32)):
            band(0,0,0,.166,1.365,copper)
            loop(0,.717,0,.263,.112,copper,14,128,412)
            loop(0,-.69,0,.197,.082,copper,12)
        for s in S:
            for t in S:R.pin(1.551*s,1.32*t,.223,.044)
    with place(0,-2.449):
        h.desk(0,0,0,3.068,'',False)
        for i in range(3):rocket(-1.11+i*.311,.934,-.084,[field,teal,blue][i],.751+.181*sin(i))
        box(-.797,1.094,-.08,1.03,.328,.446,iron,.036,M)
        token(1.166,.921,.27)
        for x in (.319,.678):disk(x,.924,-.019,.156,.263,teal);disk(x,1.186,-.019,.17,.041,brass)
    for s in S:
        drop(s*1.896,2.891,-2.616)
        for i in range(2):bucket(s*(2.182+.901*i),-2.312+.206*i,1.021)
    stove(4.741,.469,-90,.716)
    seat(-1.187,-1.391,154);marker(1.471,-1.037,-74)
    rug(.49,.761,1.882,'235460',0,.734)

def audit(keys):
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    meta=json.load(open(os.path.join(h.root,'homes.json'),encoding='utf-8-sig'))
    assert set(meta)=={'in_'+k for k in plans}
    for record in meta.values():
        assert record['name'] and 0<len(record['enter'])<60 and 2<=len(record['find'].split())<=3 and record['line']
    failures=[]
    for k in keys+(['lamp_c_spin'] if 'lamp_c' in keys else []):
        data,marks=saved(k);v=[];col=[];issues=[]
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
            if not k.endswith('spin') and ('spin' in marks)!=(k=='lamp_c'):issues.append('socket')
            for t in ['door','host','hearth','bed']:
                for point in tag(t):
                    q=Vector(point);hit=cb.ray_cast(q+Vector((0,1.74,0)),Vector((0,-1,0)),2)[0]
                    if hit is None or abs(hit[1]-point[1])>.11:issues.append(t+' floor')
            for t in ['seat','host','bed','hearth']:
                for point in tag(t):
                    q=Vector(point)
                    for height in (.33,.643,.947):
                        if cb.find_nearest(q+Vector((0,height,0)),.247)[0] is not None:
                            issues.append(t+' body');break
            # Find an axis-aligned 4 m patch clear through standing and camera height.
            q=np.array(col)
            q=q[(q[:,:,1].max(1)>.081)&(q[:,:,1].min(1)<3.19)][:,:,[0,2]]
            bounds=np.array([q.min(1),q.max(1)])
            free=[]
            for x in np.arange(-1.5,1.51,.1):
                for z in np.arange(-1.5,2.51,.1):
                    a=np.array([x,z])
                    if np.any(np.all((bounds[1]>a-1.999)&(bounds[0]<a+1.999),axis=1)):continue
                    if k=='sand_c' and z<2.424:continue
                    free.append((round(x*x+z*z,4),round(float(x),2),round(float(z),2)))
            if not free:issues.append('clearance')
            else:print('clear',min(free)[1:])
        print('AUDIT',k,len(p),len(col),np.round(hi-lo,3),lo.round(3),hi.round(3),issues,flush=True)
        if issues:failures.append((k,issues))
    assert not failures,failures



# Household tools and personal possessions
def yarn(x,z,k=1):
    with place(x,z,k=k):
        lat(0,0,0,[(.334,0),(.473,.447),(.46,.548)],honey,12,'thatch')
        for t in (.041,.386,.456,.531):disk(0,t,0,.484 if t>.2 else .384,.049,frame,12)
        for i in range(7):
            with place(0,0,i*60):
                a=.271 if i<6 else 0;y=.548 if i<6 else .734
                ball(0,y,a,.146,.164,.161,[rust,saff,teal,lilac,red,sea,bone][i],8,F)
                with b.at((0,y,a),(28,0,i*15)):
                    hoop(0,0,0,.153,.018,light,9,F)
        for i in S:rod((.14*i,.339,0),(.241*i,1.186,.127*i),.021,brass)
        b.colbox((0,.306,0),(.814,.612,.816))
def oars(x,y,z,k=1):
    with place(x,z,y=y,k=k):
        for s in S:
            with b.at((0,0,s*.093),(0,0,58*s)):
                rod((0,-1.523,0),(0,1.391,0),.052,honey,.044,9,P)
                panel(0,1.203,0,.32,.837,.148,teal,.122)
                gem(0,1.23,.078,.206,.502,brass)
                for t in (.692,.788,-1.326):disk(0,t,0,.067,.086,copper)
                ball(0,-1.48,0,.145,.066,.069,frame)
        rod((0,0,.136),(0,0,.247),.136,copper)
def bunch(x,y,z,k=1,c=moss):
    with place(x,z,y=y,k=k):
        for i in range(8):
            with place(0,0,i*45):
                h=-.567+.147*cos(i*3.02)
                tube([(0,.12,0),(0,-.257,.109),(0,h,.204)],.041,c,F,5)
                for u in range(3):
                    with b.at((0,h+.095*u,.221),(19+u*5,0,(u-1)*31)):
                        ball(0,-.124,0,.064,.186,.047,c if u!=2 else 'b6bd51',6,F)
        disk(0,-.078,0,.107,.125,rust)
def details():
    if key=='down_c':
        item(R.plant,-4.294,-2.212,k=1.351)
        item(R.plant,4.39,2.297,k=.844)
        with place(-4.276,-3.961,24):
            h.chest(0,0,c=field)
            banner(0,2.544,-.467,teal,1.184)
        with place(2.031,-4.558):
            box(0,1.006,0,2.251,.122,.507,frame,.026)
            for m in range(5):R.bottle(-.887+.388*m,1.069,.021,[red,teal,sea][m%3],1.24)
        for i in range(20):
            with place(-1.63,-2.6,110+i*17,i*.202+.204):
                box(.049,0,1.299,.057,.012,1.218,trim)
    if key=='down_d':
        barrel(-3.888,-1.09,1.18)
        barrel(-3.207,-.402,.864)
        item(R.plant,4.039,.254,k=1.012)
        with place(2.923,-2.4,-25):
            for i in range(12):
                with place(0,0,30*i):
                    gem(0,.344,.834,.172,.168,brass)
                    ball(0,2.359,1.02,.043,.092,.043,saff,6)
        with front(.091):
            box(0,2.894,.227,2.849,.089,.411,honey)
            for i in range(4):wheel((i-1.5)*.662,2.943,.244,.284,saff)
    if key=='north_c':
        with front(2.529):
            for i in range(3):R.mug(.387*i-.683,2.041,.543,i*48)
        for s in S:
            with place(4.686*s,-2.328,-s*52):
                for i in range(3):
                    x=(i-1)*.433
                    lat(x,0,0,[(.156,0),(.162,.238),(.077,.36),(.071,1.757+.394*i)],brass,8,M)
                    for y in (.766,1.04,1.42):disk(x,y,0,.093,.064,copper)
                box(0,.189,0,1.399,.378,.435,frame,.04)
                b.colbox((0,.886,0),(1.387,1.772,.435))
    if key=='north_d':
        yarn(-3.199,-2.119,1.194);yarn(3.461,-1.898)
        yarn(-3.876,1.647,.983)
        with place(-4.975,.743,90):banner(0,2.19,.036,red,1.445)
        for s in S:
            with place(2.471*s,-3.648):
                for i in range(5):R.rosette(0,1.851+.302*i,.193,.116,brass,edge,red)
    if key=='sand_c':
        for s in S:
            item(R.plant,4.153*s,-3.957,k=1.328)
            item(R.plant,3.849*s,-1.674,k=.79)
            with place(0,-3.741):
                for r in (.362,.454,.611):ring(s*1.716,-.397,.604,r,.018,edge,24)
        rug(.051,2.455,1.796,teal,0,.831)
        # streaks of reflected pool light around the springing of the vault
        for s in S:
            with place(0,-4.928):
                for i in range(3):
                    for m in range(9):
                        x=s*(m*.426+.33);y=3.627+.122*i+.143*sin(m*1.231+i)
                        with b.at((x,y,.076*i),(0,0,s*17*cos(m*1.231+i))):
                            art([(-.326,0),(.052,.054),(.313,-.036),(.036,.014)],0,'6ac2df',P,.341)
        for i in range(14):
            with place(0,0,360*i/14):
                with up(0,T-.291,1.53):gem(0,0,.009,.283,.754,aqua)
    if key=='sand_d':
        item(R.plant,-4.168,-2.629,y=.438,k=1.082)
        item(R.plant,3.734,-2.647,y=.438,k=1.184)
        with place(4.814,.828,-90):
            h.chest(0,0,c=teal)
            for i in range(5):
                bird(-.548+.273*i,1.025,.097,i*41,.388)
        for i in range(16):
            with place(3.78,-.884,y=.072):
                with b.at((-i*.471,.244,-.122),(0,0,0)):gem(0,0,0,.314,.064,teal)
        with front(2.682):
            for s in S:banner(.646*s,2.764,.308,teal,.571)
    if key=='steppe_c':
        with front(-2.606):
            for i in range(3):R.bottle(.324*i-.298,.834,.841,[red,blue,teal][i],1.474)
        with place(0,-4.191):
            for i in range(10):gem((i-4.5)*.236,.318,.516,.199,.31,light)
            for s in S:rod((1.165*s,.33,.55),(1.165*s,.478,.55),.073,brass)
    if key=='steppe_d':
        for s in S:
            with place(0,0,s*120):
                for i in range(5):
                    for t in S:
                        beam((0,1.102+i*.457,-4.818),(t*1.266,.471+i*.457,-4.818),.071,honey)
                        gem(t*.637,1.007+i*.457,-4.773,.183,.22,field)
            with place(0,0,s*60):
                for u in (-.637,.637):banner(u,2.144,-4.761,teal,.753)
        with place(0,0,-90,.376):yarn(.327,-3.531,.53)
    if key=='lamp_c':
        with front(-2.49):
            cog(0,1.69,.355,.427,9,copper)
            for s in S:rod((.767*s,2.583,.363),(.767*s,1.073,.363),.028,brass)
        with place(-3.713,-3.961,22):barrel(0,0)
    if key=='lamp_d':
        oars(0,3.179,-4.59,1.041)
        with front(.084):oars(0,3.382,.293,.779)
        with place(5.199,.844,-90):
            box(0,2.643,0,2.716,.129,.841,trim,.027)
            for i in range(3):
                bunch(.82*(i-1),2.546,.363,.562)
        with place(-4.612,2.387,90):barrel(0,0,.901)
        with front(-3.151):
            for i in range(4):R.bottle((i-1.5)*.371,.923,.321,[teal,blue,red,teal][i],1.114)
    if key=='glow_c':
        with place(0,-3.617):
            for i in range(2):mus((i*2-1)*1.276,0,.221,.543+.285*i,'f8abf2')
        with front(.229):
            for i in range(4):
                u=(i-1.5)*.791
                rod((u,2.953,.384),(u,4.371,.384),.013,ice)
                lat(u,2.944,.384,[(.023,0),(.134,.236),(.027,.524)],aqua,7,F,.616)
    if key=='glow_d':
        for s in S:
            with place(s*3.315,-.68,-s*38):
                rod((.879,0,.141),(.824,2.115,.182),.041,honey)
                with b.at((.824,2.246,.162),(0,0,21*s)):
                    panel(0,0,0,.449,.571,.081,wood,.118)
            with place(s*2.177-.263,-2.623):
                bunch(0,3.684,.317,.833)
                for x,y,z,r in [(0,1.541,.517,.159),(-s*.28,1.074,.467,.107)]:
                    tube([(x+.34*s,y-.412,-.297),(x,y-.124,z-.147),(x,y+.068,z)],r,'663759','bark',7)
                mus(0,1.541,.517,.763,'ee88ce')
                mus(-s*.28,1.074,.467,.464,aqua)
        with front(-3.032):
            for i in range(3):dough((i-1)*.539,2.041,.533,.658)
        with front(0):moth(0,3.407,.245,.396)
    if key=='kiln_c':
        for i in range(3):
            x=-4.169+.241*i
            bell(x,0,-3.61+i*1.003,1.037-i*.166,'c27854')
        b.colbox((-3.918,.551,-2.672),(1.36,1.102,2.97))
        with front(3.374):
            for i in range(4):bell((i-1.5)*.432,2.041,.419,.284,brass)
        with place(4.526,1.393,-90):
            h.chest(0,0,c=blue)
            for i in range(3):bell((i-1)*.439,.833,0,.271,copper)
        with front(.021):
            box(0,3.659,.311,3.378,.178,.177,honey,.027)
            for i in range(5):
                x=(i-2)*.543
                bell(x,2.83,.297,.351,copper)
                rod((x,3.237,.297),(x,3.64,.297),.021,brass)
    if key=='kiln_d':
        with front(-3.224):
            for i in range(7):rocket((i-3)*.241,2.043,.493,[teal,red,blue][i%3],.674)
            box(0,2.158,.491,1.881,.225,.374,iron,.024,M)
        for s in S:
            with place(s*3.465,-3.834):
                for i in range(7):
                    x=(i-3)*.347
                    rocket(x,3.528,0,[teal,blue,wine][i%3],.464+.158*(i%2))
                box(0,3.632,0,2.519,.233,.416,iron,.028,M)
        with place(-4.747,1.372,90):
            h.chest(0,0,c=teal)
            with place(0,0,y=.833):bucket(.322,.091,.651)


def finishwork():
    # Door surrounds and local motifs
    with front(0):
        if way=='north':
            for s in S:
                beam((1.567*s,2.283,.197),(0,3.306,.197),.153,trim,v=.024)
                for i in range(5):
                    with place(1.299*s,.189,y=.624+i*.329):
                        gem(0,0,.027,.206,.293,brass)
                        gem(0,0,.03,.138,.201,teal)
                for i in range(5):
                    panel(s*(1.631+.233*i),3.331,.283,.171,.241+.144*sin(i),.134,honey,.046)
        if way=='sand':
            for s in S:
                lat(s*1.333,0,.204,[(.239,0),(.237,.331),(.147,.456),(.144,2.37),(.229,2.467),(.212,2.601)],bone,12,'marble')
                for y in (.307,.44,2.29,2.455):disk(s*1.333,y,.196,.222,.091,field,12)
            for i in range(13):
                with b.at((0,2.538,.181),k=(1.36,.643,1)):
                    with b.at(r=(0,0,(i-6)*13.8)):
                        box(0,1.029,0,.248,.282,.325,teal if i%2 else trim,.024,'tile')
                        gem(0,1.037,.165,.112,.156,light)
        if way=='down':
            for s in S:
                with place(s*1.356,.284):
                    box(0,1.473,0,.235,.24,.263,honey,.035)
                    rod((0,1.462,0),(0,1.462,.261),.042,brass)
                    tube([(0,1.487,.234),(.081,1.215,.247),(.038,1.084,.255),(-.101,1.166,.25),(0,1.487,.234)],.023,frame,F)
                    if key=='down_c':
                        lat(0,.857,.226,[(.086,0),(.223,.176),(.166,.32),(.079,.398)],teal,10,F)
                        disk(0,1.201,.226,.172,.089,brass,10)
                    else:R.mug(0,1.308,.217)
        if way=='kiln':
            for s in S:
                box(1.348*s,1.352,.118,.373,2.704,.279,iron,.041,M)
                for y in (.38,2.411):
                    box(1.347*s,y,.167,.386,.281,.311,copper,.022,M)
                    for x in (-.082,.082):R.pin(1.347*s+x,y,.327,.052)
        if way=='lamp':
            for s in S:
                box(1.298*s,1.369,.158,.193,2.738,.272,trim,.026)
                beam((1.461*s,2.364,.321),(1.359*s,2.202,.457),.057,brass)
                with place(1.359*s,.439,y=1.964,k=.467):
                    lat(0,0,0,[(.229,-.381),(.311,-.152),(.309,.23),(.217,.398)],'ff7852',10,P,.686)
                    for y in (-.36,-.112,.097,.232):disk(0,y,0,.323,.036,brass,10)
        if way=='glow':
            box(0,2.744,.251,2.685,.139,.582,frame,.033)
            for i in (range(7) if key=='glow_c' else (0,1,5,6)):
                u=(i-3)*.349
                y=2.812
                with place(u,.279,y=y,k=.247+.116*sin(i*4)):
                    mus(0,0,0,.986,aqua if i%2 else iris)
    if key=='sand_c':
        for s in S:
            for v in (-3.446,-.249):
                with place(2.808*s,v):
                    for i in range(12):
                        with place(0,0,i*30):
                            gem(0,.298,.467,.166,.186,teal)
                            gem(0,3.209,.468,.149,.211,brass)
                            rod((0,.639,.244),(0,2.871,.208),.014,trim,n=4)
        for m in range(3):
            for i in range(12):
                with b.at(((i-5.5)*.368,-.731+.731*(3-m)/4-.092,.424-(m+1)*.3025+.008)):
                    gem(0,0,0,.178,.102,field)
    if key=='sand_d':
        for s in S:
            with place(s*2.783,-3.261,y=.438):
                lat(0,0,0,[(.246,0),(.321,.261),(.311,.52),(.271,.593)],field,12)
                disk(0,.533,0,.317,.092,brass,12)
                for i in range(6):
                    with place(0,0,i*60):
                        rod((0,.352,.119),(0,.852+i*.078,.227),.071,bone,n=7,l=P)
                        rod((0,.735,.199),(0,.778,.207),.084,red,n=7)
        with front(-.025):
            bird(0,3.276,.587,-36,1.17)
            rod((0,3.242,.587),(0,4.42,.587),.009,honey)
    if key=='steppe_d':
        for s in S:
            with place(0,0,s*90):
                for u in (-.842,.842):
                    with place(u,-4.609,y=.369):
                        lat(0,0,0,[(.139,0),(.211,.276),(.073,.361)],teal,8)
    if key=='lamp_c':
        with place(-.718,-4.951,y=2.424):
            for i in range(12):
                with b.at(r=(0,0,i*30)):
                    gem(0,1.271,.323,.129,.206,brass)
                    gem(0,1.271,.325,.074,.109,field)
    if key=='glow_d':
        for s in S:
            with place(3.666*s,1.791,-s*33):
                h.potion(0,0,0,1.91,iris)
                h.potion(.576*s,0,0,1.449,'ff9e58')
    if key=='kiln_c':
        with place(-.601,-1.721):
            for i in range(16):
                with place(0,0,22.5*i):
                    ball(0,1.137,1.213,.059,.061,.064,aqua,6)


def lived_in():
    if key=='down_c':
        # Mason's bands on the pier and a few sprigs of ivy down one side
        with place(-1.63,-2.6):
            for y in (.097,.514,.994):
                disk(0,y,0,.69,.084,'887474',10,'castle')
            for i in range(2):
                x=-1.344-.229*i
                q=[(x-.057*sin(a),3.185-a*.193,.954-.096*i) for a in range(6-i)]
                tube(q,.017,moss,P,5)
                for a,(u,y,z) in enumerate(q):
                    with b.at((u,y,z),(0,0,(-1)**a*37)):
                        ball(.045,-.044,0,.077,.134,.037,'66813e',6)
    elif key=='down_d':
        # A plate with the only slice the inspector hasn't touched
        with place(-1.45,-2.26,-12):
            disk(.663,1.018,.392,.204,.037,bone,10)
            b.prism([(.543,.403),(.732,.303),(.774,.47)],1.058,1.174,P,saff)
            for m in range(3):sun(.61+.047*m,1.114,.452+m*.014,.015,honey)
    elif key=='north_c':
        with place(-1.47,-2.29,6):
            for m in range(9):
                u=(m-4)*.269
                gem(u,.156,.673,.175,.159,brass)
                gem(u,.156,.674,.097,.078,red)
            # keys joined to coils by a small valve chest
            box(-.446,1.077,.327,.714,.417,.191,copper,.038,M)
            for i in range(3):disk(-.677+i*.228,1.384,.412,.093,.079,teal,8)
    elif key=='north_d':
        # shuttle on top of the wound weft
        with place(.981,-3.256,2,.754):
            slab(0,0,0,.94,.114,.186,brass,.079,M)
            rod((-.218,0,0),(.218,0,0),.095,teal,n=10,l=F)
            tube([(.205,0,0),(.438,.116,-.027),(.646,.25,-.149),(.694,.491,-.221)],.017,teal,F)
    elif key=='steppe_c':
        with place(0,-4.19):
            for s in S:
                # retaining straps across the driver's folding bench
                box(s*.583,.342,.51,.088,.615,.043,frame,.011,'leather')
                box(s*.583,.44,.532,.146,.127,.037,brass,.008,M)
                box(s*.583,.44,.554,.079,.058,.017,frame)
    elif key=='steppe_d':
        # feed pan, well inside the rail
        with place(-.531,-.416,y=.206):
            lat(0,0,0,[(.189,0),(.304,.124),(.303,.171)],teal,12)
            disk(0,.174,0,.316,.026,brass,12)
            for s in S:ball(s*.106,.236,0,.104,.086,.105,rust if s>0 else moss)
    elif key=='lamp_d':
        # wood cleats under the block and tackle
        for x in (-2.014,2.225):
            box(x,4.059,-2.661,.521,.264,1.181,copper,.034,M)
            for s in S:rod((x+.164*s,3.985,-2.063),(x+.164*s,3.985,-2.149),.067,brass)
    elif key=='glow_d':
        for m in range(3):
            with place(-.31+(m-1)*.572,-1.287):
                for a in (-1,0,1):
                    with b.at((a*.117,1.364,.031),(0,23,0)):
                        ball(0,0,0,.021,.015,.108,light,5)
    elif key=='kiln_d':
        with place(0,-2.449):
            for s in S:
                for i in range(3):
                    x=s*(1.042+.109*i)
                    box(x,.691,.436,.071,.137,.032,brass,.009,M)

if __name__=='__main__':main()




























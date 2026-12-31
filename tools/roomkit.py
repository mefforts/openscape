"""Furniture for the copper coast. Run from tools with Blender in background mode.
No arguments builds all thirty. Arguments after -- select a task:
  all audit                       rebuild and inspect the exported buffers
  hall | shop | rest              build just that group
  sheets --view=hero --size=900   contact sheets using preview.py materials
  rooms [pick feast study cat]    eye-height Cycles interiors using existing GLBs
"""
import sys, os, math
from math import sin,cos,pi,radians
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import B, hexc, np, norm, GAME
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
P='paint'; F='fabric'; M='brushed'; L='leather'; G='gold'
oak='ae603b'; honey='dc8847'; nut='713838'; dark='432539'; ink='242036'
iron='414156'; brass='efad51'; light='ffdf92'; bone='fff0c5'; teal='17747a'; sea='53c1ae'
blue='24416a'; red='b42e45'; rust='db5531'; wine='681e42'; moss='82953f'; lilac='906496'
S=(-1,1); tau=2*pi
def box(x,y,z,w,h,d,c=oak,v=0,l=P,t=1,e=0):
    b.box((x,y,z),(w,h,d),l,c,v,taper=t,emit=e)
def cut(w,h,r):
    return [(-w/2+r,-h/2),(w/2-r,-h/2),(w/2,-h/2+r),(w/2,h/2-r),(w/2-r,h/2),(-w/2+r,h/2),(-w/2,h/2-r),(-w/2,-h/2+r)]
def slab(x,y,z,w,h,d,c=oak,r=.04,l=P):
    with b.at((x,y,z)): b.prism(cut(w,d,r),-h/2,h/2,l,c)
def panel(x,y,z,w,h,d,c,r=.05,l=P):
    with b.at((x,y,z)): b.extr(cut(w,h,r),d,l,c)
def rod(a,d,r,c=brass,r2=None,n=6,l=M):
    b.cyl(a,d,r,r2,l,c,n,False)
def lat(x,y,z,pro,c,n=8,l=P,e=0,s=False):
    b.lathe(pro,l,c,n,(x,y,z),s,emit=e)
def disk(x,y,z,r,h,c,n=8,l=M):
    lat(x,y,z,[(r,0),(r,h)],c,n,l)
def face(q,c,l=P,e=0):
    b.poly(q,[range(len(q))],l,c,orient=False,emit=e)
def art(q,z,c,l=P,e=0):
    if sum(a*d-bb*cc for (a,bb),(cc,d) in zip(q,q[1:]+q[:1]))<0:q=q[::-1]
    face([(x,y,z) for x,y in q],c,l,e)
def gem(x,y,z,w,h,c=brass):
    art([(x-w/2,y),(x,y-h/2),(x+w/2,y),(x,y+h/2)],z,c)
def line(x,y,u,v,z,w,c):
    a,d=norm(np.array([y-v,u-x]))*w*.5
    art([(x+a,y+d),(x-a,y-d),(u-a,v-d),(u+a,v+d)],z,c)
def sun(x,y,z,r,c=light,n=8):
    art([(x+r*cos(t*tau/n),y+r*sin(t*tau/n)) for t in range(n)],z,c)
def star(x,y,z,r,c=light):
    for j in range(8):
        with b.at((x,y,z),(0,0,j*45)):
            t=r*(.71 if j%2 else 1)
            art([(-.13*r,.18*r),(0,t),(.13*r,.18*r)],0,c)
    sun(x,y,z+.001,r*.25,c)
def band(x,y,z,w,h,c=brass):
    line(x-w/2,y,x+w/2,y,z,h,c)
def loop(x,y,z,r,t,c=brass,n=12,start=0,end=360,l=M):
    for j in range(n):
        a,d=[radians(start+(end-start)*i/n) for i in (j,j+1)]
        art([(x+u*cos(k),y+u*sin(k)) for k,u in [(a,r),(d,r),(d,r-t),(a,r-t)]],z,c,l)
def ring(x,y,z,r,t,c,n=12):
    with b.at((x,y,z),(-90,0,0)):loop(0,0,0,r,t,c,n)
def up(x,y,z,angle=0):
    return b.at((x,y,z),(-90,0,angle))
def chip(x,y,z,w,c=honey):
    with b.detail():
        for a,d in [(-.36,.12),(-.22,.035),(.3,.052),(.21,.018)]:
            art([((a-.02)*w+x,y),((a+d)*w+x,y),(a*w+x,y-.009)],z,c)
def ball(x,y,z,w,h,d,c,n=8,l=P):
    b.loft([((x,y+u*h,z),w*v,d*v) for u,v in [(-1,.4),(-.46,.92),(.34,1),(.93,.58),(1,.22)]],l,c,n,True)
def pin(x,y,z,r=.024,c=brass):
    with b.detail(): rod((x,y,z-.006),(x,y,z+.016),r,c,r*.8,6,G)
def collide(w,h,d,x=0,z=0):b.colbox((x,h/2,z),(w,h,d))
def flame(x,y,z,k=1):
    with b.at((x,y,z),k=k):
        b.loft([((0,0,0),.018,.018),((0,.034,0),.032,.032),((.017,.105,0),.002,.002)],P,'ffae27',5,emit=1)
        gem(0,.031,.032,.023,.055,bone)
def candle(x,y,z,h=.18):
    disk(x,y,z,.063,.022,brass,6)
    disk(x,y+.02,z,.039,h,bone,7,P)
    flame(x,y+h+.02,z)
def bottle(x,y,z,c,k=1,n=7):
    with b.at((x,y,z),k=k):
        lat(0,0,0,[(.077,0),(.078,.17),(.033,.216),(.032,.306)],c,n)
        with b.detail():
            b.lathe([(.042,0),(.042,.026)],M,brass,n,(0,.28,0),False,cap=False)
            box(0,.312,0,.054,.051,.054,honey)
            gem(0,.114,.079,.084,.106,bone)
            gem(0,.114,.08,.046,.055,red)
def handle(x,y,z,c,k=1):
    with b.at((x,y,z),k=k):
        b.loft([((a,h,0),.017,.017) for a,h in [(0,.115),(.069,.115),(.085,.06),(.063,.006),(0,0)]],P,c,5)
def jug(x,y,z,c,k=1):
    with b.at((x,y,z),k=k):
        lat(0,0,0,[(.081,0),(.133,.085),(.125,.172),(.073,.255),(.095,.309)],c,7)
        handle(.092,.083,0,c,1.23)
        disk(0,.297,0,.099,.022,brass,7)
        ring(0,.321,0,.081,.081-.001,dark,7)
def mug(x,y,z,angle=0):
    with b.at((x,y,z),(0,angle,0)):
        lat(0,0,0,[(.071,0),(.081,.152)],honey,7)
        disk(0,.136,0,.089,.025,iron,7)
        disk(0,.16,0,.074,.008,bone,7,P)
        handle(.066,.019,0,iron)
def feet(w,d,h,r=.095,c=nut):
    for i in S:
        for j in S:
            x=i*w/2; z=j*d/2
            box(x,h*.5,z,r,h,r,c,t=1.28)
            box(x,.038,z,r*1.28,.076,r*1.28,iron,t=.8)
            box(x,h*.69,z,r*1.34,.052,r*1.34,honey)
def runner(w,y,d,drop,c=red):
    box(0,y+.006,0,w,.012,d-.014,c,l=F)
    for i in S:
        with b.at((0,y,i*d*.5),(0,90-90*i,0)):
            b.extr([(-w/2,.0126),(w/2,.0126),(w/2,-drop*.74),(0,-drop),(-w/2,-drop*.74)],.019,F,c)
            for j in S:
                line(j*w*.44,0,j*w*.44,-drop*.7,.012,.018,light)
                line(j*w*.45,-drop*.7,0,-drop*.926,.012,.018,brass)
            star(0,-drop*.41,.013,min(drop*.34,w*.35))
            with up(0,.014,d*-.5):line(.44*w,-d*.5,.44*w,d*.5,.001,.018,brass)
def table_long():
    for i in S:
        x=i*.98
        slab(x,.07,0,.27,.14,.92,nut)
        with b.at((x,0,0),(0,90,0)):
            b.extr([(-.42,.12),(.42,.12),(.23,.35),(-.23,.35)],.18,P,oak)
            b.extr([(-.18,.33),(.18,.33),(.48,.745),(-.48,.745)],.17,P,oak)
        box(x,.35,0,.21,.09,.51,brass)
        box(x,.665,0,.22,.14,.88,nut)
    box(0,.312,0,2.37,.14,.14,nut)
    for i in S:box(1.135*i,.31,0,.046,.242,.094,honey)
    slab(0,.726,0,2.69,.096,.97,dark)
    for j,c in enumerate([honey,oak,'c5723d',honey]):
        slab(0,.787,(j-1.5)*.27,2.84,.093,.267,c,.025)
    chip(0,.832,.5395,2.8,light)
    runner(.68,.834,1.08,.45,teal)
    jug(-1.07,.834,-.188,teal,1.22)
    with b.at((1.03,.834,.116),(0,154,0)):jug(0,0,0,rust)
    for x,z,a in [(-.83,.23,12),(.762,-.22,-16)]:
        with b.at((x,.834,z),(0,a,0)):
            lat(0,0,0,[(.19,0),(.23,.038)],blue,8)
            ring(0,.04,0,.222,.012,light,8)
            ball(0,.117,0,.208,.091,.114,'e88429',6)
            with b.detail(),up(0,.213,0,-12):
                for j in (-1,0,1):
                    x=j*.069
                    for s in S:
                        q=[(x-.016,0,-.003*abs(j)),(x+.016,0,-.003*abs(j)),
                           (x+.008,.042*s,-.005-abs(j)*.004),(x-.008,.042*s,-.005-abs(j)*.004)]
                        face(q if s>0 else q[::-1],bone)
                        q=[q[3],q[2],(x,.079*s,-.037)]
                        face(q if s>0 else q[::-1],light)
    disk(0,.846,0,.309,.038,blue,12)
    ring(0,.885,0,.303,.019,light,12)
    # Blackberry tart, exposed filling and pinched crust
    with b.at((0,.885,0),(0,-12,0)):
        def p(i,r):return (r*cos(i*pi/8),r*sin(i*pi/8))
        for i in range(5,19):
            q=[(0,0),p(i,.235),p(i+1,.235)]
            face([(q[1][0],0,q[1][1]),(q[1][0],.096,q[1][1]),(q[2][0],.096,q[2][1]),(q[2][0],0,q[2][1])],wine)
            if i in (5,18):
                a,d=q[1 if i==5 else 2];p0=[(0,0,0),(0,.113,0),(a,.113,d),(a,0,d)]
                face(p0 if i==5 else p0[::-1],wine)
            face([(a,.113,d) for a,d in q[::-1]],'ffa739')
            b.prism([p(i,.207),p(i,.256),p(i+1,.256),p(i+1,.207)],.033,.126+.008*(i%2),P,'f38c29')
        with up(0,.116,0):
            for j in range(7):
                with b.at(r=(0,0,45*j-135)):gem(0,.117,0,.025,.093,nut)
    collide(2.79,.84,1.05)
    with b.far():
        box(0,.762,0,2.84,.145,1.08)
        for i in S:box(i*.98,.36,0,.2,.72,.71,nut)
        box(0,.841,0,.68,.02,1.11,teal)
        for i in S:box(i,.99,-i*.14,.22,.31,.22,rust if i>0 else teal,t=.55)
        box(0,.926,0,.46,.16,.46,honey)
def table_round():
    lat(0,0,0,[(.36,0),(.364,.086),(.17,.185),(.115,.55),(.33,.69)],nut,8)
    for y in (.18,):disk(0,y,0,.179,.05,brass)
    lat(0,.66,0,[(.64,0),(.776,.062),(.78,.154),(.763,.17)],oak,12)
    ring(0,.832,0,.73,.028,brass,12)
    ring(0,.833,0,.658,.657,teal,12)
    ring(0,.834,0,.613,.012,light,12)
    for j in range(4):
        with b.at(r=(0,j*90+14,0)):
            with b.at((0,0,1.045),(0,j*23,0)):
                for i in range(3):
                    with b.at(r=(0,120*i,0)):
                        box(0,.218,.126,.068,.428,.07,nut,t=1.27)
                        
                lat(0,.405,0,[(.201,0),(.246,.043),(.239,.101)],honey,7)
                ring(0,.507,0,.204,.203,red,7)
            if j!=1:mug(.32,.834,.368,j*55)
            with b.detail():
                for i in range(3 if j!=1 else 1):
                    with up(-.128+i*.078,.838+i*.003,.353+i*.012,15-i*18):
                        art(cut(.093,.146,.007),0,bone)
                        gem(0,0,.001,.055,.074,red if (j+i)%2 else blue)
                        for u in S:gem(u*.03,u*.054,.001,.013,.018,ink)
    with b.detail():
        for i in range(3):disk(.044*sin(2*i),.835+.01*i,.042*cos(2*i),.038,.012,brass,5,G)
    with b.detail():
        for j in range(4):
            with up(0,.836,0,90*j+14):
                for i in (-1,0,1):gem(.543,.063*i,0,.057,.039,light)
    collide(1.91,.83,1.91)
    with b.far():
        disk(0,.697,0,.78,.134,oak,6,P)
        box(0,.35,0,.42,.7,.42,nut)
        for j in range(4):
            with b.at(r=(0,j*90+14,0)):box(0,.26,1.045,.351,.52,.351,red,t=1.24)
def bar():
    box(0,.49,.619,2.844,.98,.58,nut)
    for j in range(3):
        x=(j-1)*.924
        panel(x,.53,.918,.828,.667,.047,teal,.081)
        gem(x,.54,.945,.616,.582,blue)
        loop(x,.54,.948,.182,.019,brass,8)
        star(x,.54,.951,.17)
        for i in S:
            for u in S:gem(x+.329*i,.54+.248*u,.944,.059,.078,brass)
    for j in range(4):
        x=(j-1.5)*.924
        box(x,.505,.966,.105,.927,.115,oak,t=.78)
        for y in (.156,.843):box(x,y,.968,.126,.092,.132,brass)
    box(0,.087,.666,2.99,.174,.74,dark)
    box(0,.951,.652,2.975,.085,.776,brass)
    slab(0,1.044,.642,3,.123,.846,oak,.066)
    chip(0,1.102,1.066,2.97,light)
    box(0,1.26,-.999,2.75,2.52,.129,dark)
    for i in S:box(1.33*i,1.26,-.846,.143,2.52,.413,oak)
    for j in range(3):
        y=1.007+.496*j
        box(0,y-.053,-.8,2.71,.105,.487,nut)
        box(0,y-.024,-.551,2.71,.039,.025,honey)
        for u in range(3 if j!=2 else 2):
            x=[-1.1,-.81,.46,.833][u]+(.35 if j==1 else .0)
            if j==2:x+=1.74
            bottle(x,y,-.728,[sea,red,moss,brass,teal][(u+j)%5],1.21-.17*(u%2),5)
    box(0,2.52,-.809,2.95,.16,.5,oak)
    band(0,2.532,-.557,2.76,.035,brass)
    for i in S:
        x=-.83+i*.23
        lat(x,1.105,.62,[(.097,0),(.049,.052),(.05,.305),(.072,.342)],brass,5,M)
        rod((x,1.367,.62),(x,1.365,.81),.043,iron,n=5)
        rod((x,1.35,.81),(x,1.493,.86),.021,red,.044)
        rod((x,1.366,.805),(x,1.289,.816),.033,brass,.02)
    with b.detail():
        for j in range(3):
            with up(.59+.013*j,1.107+j*.006,.828,7*j):
                art(cut(.281,.199,.024),0,[wine,bone,teal][j],L)
        for j in range(3):sun(.86+j*.073,.573,.945,.009,light,5)
    collide(2.97,1.1,.758,z=.642)
    with b.far():
        box(0,.54,.64,2.97,1.08,.8,oak)
        box(0,1.3,-.89,2.79,2.6,.34,dark)
        for j in range(3):box(0,.95+.5*j,-.68,2.8,.1,.32,oak)
        for j in S:box(.71*j,.52,1.05,1.2,.65,.02,teal)
def hearth():
    stone=['8f7c78','af907c','998886','bea799']
    box(0,1.08,-.393,2.22,2.16,.293,'716370')
    box(0,.804,-.23,1.58,1.46,.069,ink)
    slab(0,.104,0,2.6,.208,1.1,'746676',.093)
    for i in S:
        for j in range(4):
            panel(.952*i,.346+.287*j,.041,.449,.28,.71,stone[(j+i)%4],.033)
        box(.956*i,1.365,.044,.541,.151,.764,'d2b299')
        for j in range(3):
            a=j*pi/6
            q=[(i*r*cos(t),1.286+h*sin(t)) for r,h,t in [(.737,.449,a),(.737,.449,a+.512),(1.181,.781,a+.512),(1.181,.781,a)]]
            with b.at((0,0,.042)): b.extr(q,.735,P,stone[j])
    box(0,1.887,-.04,2.32,.412,.628,stone[0])
    panel(0,1.924,.381,.298,.502,.156,'dfbb90',.074)
    gem(0,1.916,.461,.212,.343,nut)
    star(0,1.919,.463,.096)
    slab(0,2.094,-.036,2.595,.156,.983,nut,.084)
    slab(0,2.182,-.036,2.55,.059,.944,honey,.075)
    for i in S:
        x=i*.71
        candle(x,2.212,.06,.211-.064*i)
    jug(-.206,2.212,.008,teal,.87)
    for i in range(3):
        with b.at((0,.326+i*.093,.075),(0,(-1)**i*22,(-1)**i*6)):
            rod((-.595,0,0),(.588,0,0),.092,dark,.106,7,'bark')
    for j in range(7):
        x=(j-3)*.15; h=[.318,.694,.57,1.01,.685,.86,.367][j]; z=.163+.119*cos(j*4)
        for u,c in enumerate(['ff5715','ffcf30']):
            with b.at((x,.37,z+u*.09),k=1-.369*u):
                b.loft([((0,0,0),.108,.099),((.066,.24*h,0),.144,.105),((-.04,h*.586,0),.081,.067),((.056*cos(j),h,0),.002,.002)],P,c,4,False,emit=.97)
    b.mark('warm',(0,.846,.555))
    collide(2.35,2.2,.981)
    with b.far():
        box(0,.105,0,2.59,.21,1.1,stone[1])
        box(0,1,-.355,2.26,2,.32,dark)
        for i in S:box(i*.962,.866,0,.476,1.34,.78,stone[0])
        box(0,1.844,0,2.37,.623,.84,stone[1])
        box(0,.717,.12,1.15,.89,.284,'ff7811',t=.31,e=1)
        box(0,2.13,0,2.59,.145,.986,nut)
def barrel():
    n=11
    for j in range(n):
        a=tau*j/n
        for (r,y),(u,h) in zip([(.335,0),(.4,.32),(.4,.646)],[(.4,.32),(.4,.646),(.335,.96)]):
            face([(v*cos(k),t,v*sin(k)) for k,v,t in [(a,r,y),(a,u,h),(a+tau/n,u,h),(a+tau/n,r,y)]],[oak,'b67139','ce7b42','95412e'][j%4])
    for y,r,v in [(.047,.36,.378),(.304,.408,.417),(.584,.417,.408),(.832,.377,.36)]:
        b.lathe([(r,0),(v,.08)],M,iron,n,(0,y,0),False,cap=False)
    disk(0,.916,0,.344,.044,honey,n,P)
    ring(0,.962,0,.311,.021,nut,n)
    with up(0,.965,0):
        for x in [-.156,0,.156]:line(x,-.296+abs(x)*.27,x,.296-abs(x)*.27,0,.009,oak)
        sun(.091,.117,.003,.042,dark)
    with b.detail():
        for j in range(4):
            with b.at(r=(0,90*j+8,0)):
                for y in (.34,.629):gem(0,y,.402,.054,.049,brass)
def barrels():
    for i in S:
        with b.at((.403*i,0,-.31),(0,12*i,0)):barrel()
    with b.at((.024,0,.36),k=.84):barrel()
    collide(1.47,.94,1.185)
    with b.far():
        for i in S:disk(.403*i,0,-.31,.398,.96,oak,7,P)
        disk(.024,0,.36,.34,.82,honey,7,P)
def chandelier():
    lat(0,-1.31,0,[(.012,0),(.146,.24),(.051,.37),(.051,1.2),(.18,1.223),(.179,1.31)],brass,8,M)
    with b.at((0,-1.036,0),(0,22.5,0)):
        hoop(.829,.707,.142,8,iron)
        for i in S:
            with b.at((0,i*.061,0)):hoop(.838,.701,.029,8,brass)
    for j in range(8):
        with b.at(r=(0,45*j,0)):
            if j%2==0:
                rod((0,-.279,0),(0,-.981,.749),.027,brass)
                rod((0,-1.05,0),(0,-1.05,.75),.043,iron,n=5)
            with b.at((0,-1.036,.718)):

                gem(0,0,.061,.121,.104,light)
                candle(0,.07,0,.197+.047*(j%2))
                with b.at((0,-.161,0)):
                    b.extr([(-.047,.085),(0,-.119),(.047,.085)],.046,P,sea)
    b.mark('warm',(0,-1.35,0))
    b.colbox((0,-.984,0),(1.343,.383,1.343))
    with b.far():
        box(0,-.57,0,.085,1.14,.085,brass)
        disk(0,-1.12,0,.802,.17,iron,8)
        for j in range(4):
            with b.at(r=(0,j*90,0)):
                b.cyl((0,-.94,.73),(0,-.66,.73),.052,.04,P,'ffcf63',3,emit=.9,cap=False)
def banner():
    rod((-.76,2.115,0),(.76,2.115,0),.041,nut,n=8)
    for i in S:rod((.676*i,2.115,0),(.811*i,2.115,0),.083,brass,.018,8,G)
    # Printed cloth, then bend both fabric and print over the same folds.
    waves=[-.53,-.457,-.34,-.261,-.15,0,.15,.261,.34,.457,.53]
    depths=[.033,.096,.026,.015,.069,.108,.069,.015,.026,.096,.033]
    def drape(q,c,offset,reverse=False):
        for j,(a,d) in enumerate(zip(waves,waves[1:])):
            p=q
            for x,k in [(a,1),(d,-1)]:
                t=[]
                for (u,v),(r,h) in zip(p,p[1:]+p[:1]):
                    if k*(u-x)>=0:t.append((u,v))
                    if (u-x)*(r-x)<0:t.append((x,v+(h-v)*(x-u)/(r-u)))
                p=t
            if len(p)>=3:
                pts=[(u,v,depths[j]+(u-a)/(d-a)*(depths[j+1]-depths[j])+offset) for u,v in p]
                if np.cross(np.subtract(pts[1],pts[0]),np.subtract(pts[2],pts[0]))[2]<0:pts.reverse()
                face(pts[::-1] if reverse else pts,c,F)
    for j in range(5):box((j-2)*.213,2.052,.04,.129,.192,.111,red,l=F)
    for j in range(3):
        w=.53-.036*j;y=.048*j
        q=[(-w,.426+y),(0,y),(w,.426+y),(w,2.036-.05*j),(-w,2.036-.05*j)]
        drape(q,[wine,brass,red][j],j*.002)
        if j==0:
            drape(q,wine,-.004,True)
    def print_(q,c=light,z=.008):drape(q,c,z)
    for i in S:
        for j in range(3):
            y=1.42-j*.182
            print_([(i*.052,y-.113),(i*.391,y+.148-j*.021),(i*.292,y-.065),(i*.094,y-.216)])
        for j in range(4):
            y=.563+j*.345
            print_([(i*.402,y),(i*.364,y+.048),(i*.402,y+.096),(i*.438,y+.048)],bone)
    print_([(-.076,1.244),(0,.414),(.076,1.244),(0,1.657)],brass,.011)
    print_([(0,1.829),(.208,1.559),(0,1.323),(-.208,1.559)],wine,.013)
    print_([(0,1.796),(.131,1.559),(0,1.369),(-.131,1.559)],bone,.015)
    print_([(0,1.66),(.063,1.559),(0,1.448),(-.063,1.559)],teal,.017)
    with b.far():
        b.extr([(-.53,.426),(0,0),(.53,.426),(.53,2.06),(-.53,2.06)],.055,F,red)
        box(0,2.114,0,1.54,.08,.08,brass)
        gem(0,1.21,.032,.66,1.32,light)
def trophy():
    q=[(0,0),(.397,.279),(.442,.825),(0,.967),(-.442,.825),(-.397,.279)]
    b.extr(q,.124,P,nut)
    for j,c in enumerate([brass,blue,teal]):
        k=.955-j*.066
        with b.at((0,.493*(1-k),.069+j*.017),k=(k,k,1)):b.extr(q,.023,P,c)
    for i in S:
        for x,y in [(.352,.762),(.317,.34),(.19,.219)]:pin(i*x,y,.117)
        with b.at((0,0,0),k=(i,1,1)):
            def tine(q):
                b.loft([((x,y,z),r,r) for x,y,z,r in q],P,bone,6,False)
            tine([(.055,.616,.202,.081),(.289,.744,.268,.067),(.526,.934,.218,.056),(.727,1.26,.143,.042),(.778,1.523,.237,.003)])
            tine([(.246,.727,.253,.051),(.238,.987,.285,.036),(.357,1.206,.277,.003)])
            tine([(.445,.852,.237,.052),(.466,1.189,.176,.032),(.57,1.423,.201,.003)])
            tine([(.611,1.067,.191,.044),(.883,1.221,.174,.033),(.978,1.447,.214,.003)])
            tine([(.349,.791,.273,.046),(.584,.865,.438,.003)])
            rod((.157,.666,.23),(.224,.705,.244),.083,brass,.082,8,G)
    b.loft([((0,y,z),r,r*.75) for y,z,r in [(.224,.323,.058),(.442,.269,.094),(.574,.217,.191),(.716,.186,.156),(.763,.171,.061)]],P,'f3d69f',8,False)
    for i in S:
        with b.at((i*.117,.507,.317),(0,i*34,i*16)):
            gem(0,0,0,.103,.159,dark)
            gem(0,0,.002,.067,.108,ink)
    gem(0,.606,.366,.094,.183,brass)
    gem(0,.606,.367,.043,.094,red)
    with b.far():
        b.extr(q,.134,P,teal)
        box(0,.477,.19,.138,.415,.173,bone,t=2.22)
        for i in S:
            rod((0,.614,.214),(i*.669,1.081,.214),.074,bone,.054,4)
            rod((i*.66,1.041,.214),(i*.81,1.521,.214),.063,bone,.005,3)
def harp():
    slab(0,.064,0,1.24,.128,.485,nut,.091)
    slab(0,.136,0,1.159,.052,.441,brass,.077)
    b.extr([(-.542,.16),(-.132,.16),(.583,1.503),(.421,1.506)],.266,P,oak)
    b.extr([(-.508,.173),(-.47,.255),(.412,1.559),(.448,1.416)],.291,P,honey)
    lat(-.47,.154,0,[(.144,0),(.153,.145),(.081,.224),(.068,1.411),(.132,1.56),(.125,1.716)],nut,9)
    for y,r in [(.29,.15),(.393,.102),(1.548,.092),(1.725,.152),(1.849,.137)]:disk(-.47,y,0,r,.046,brass,9,G)
    neck=[(-.583,1.877),(-.343,1.935),(-.105,1.835),(.148,1.564),(.367,1.437),(.52,1.478),(.571,1.647)]
    for j,((x,y),(u,v)) in enumerate(zip(neck,neck[1:])):
        b.extr([(x,y),(x,y-.171),(u,v-.171),(u,v)],.226,P,oak)
        for i in S:
            with b.at(k=(1,1,i)):line(x,y-.039,u,v-.039,.115,.023,light)
    for x,y in [(-.47,1.98),(.538,1.644)]:
        ball(x,y,0,.109,.115,.122,brass,7,G)
        gem(x,y,.126,.125,.174,sea)
    for j in range(12):
        x=-.323+.057*j
        y=np.interp(x,*zip(*neck))-.101
        rod((x,.234+(x+.455)*1.475,0),(x,y,0),.0065,light if j%4 else rust,n=4,l=P)
        pin(x,y,.114,.02)
    for j in range(4):
        x=-.21+.164*j; y=.365+.269*j
        star(x,y,.136,.103-.014*j)
    with b.at(r=(0,180,0)):
        for j in range(4):gem(.21-.164*j,.365+.269*j,.136,.073,.118,brass)
    collide(1.08,1.73,.342)
    with b.far():
        box(0,.083,0,1.24,.166,.475,nut)
        box(-.47,.975,0,.193,1.71,.201,oak)
        b.extr([(-.53,.171),(-.138,.171),(.569,1.485),(.401,1.498)],.265,P,oak)
        rod((-.519,1.851,0),(.512,1.37,0),.132,honey,n=5)
def chest_open():
    with b.at((0,0,.113)):
        slab(0,.067,0,1.341,.134,.748,nut)
        for i in S:
            box(0,.284,.329*i,1.276,.391,.083,oak)
            box(.603*i,.29,0,.085,.421,.619,nut)
            box(0,.487,.335*i,1.33,.058,.101,honey)
            box(.614*i,.487,0,.102,.059,.618,honey)
            for j in S:box(.478*i,.286,.366*j,.113,.47,.041,iron)
            for y in (.131,.412):pin(.478*i,y,.387)
        panel(0,.395,.395,.19,.205,.039,brass,.045)
        gem(0,.393,.417,.064,.102,ink)
        with b.at((0,.482,-.34),(-19,0,0)):
            panel(0,.353,0,1.325,.741,.094,nut,.058)
            panel(0,.366,.055,1.18,.586,.027,wine,.075,F)
            star(0,.588,.073,.104)
            for i in S:
                gem(.428*i,.522,.073,.229,.113,brass)
                box(.477*i,.349,-.048,.11,.681,.028,iron)
        slab(0,.424,0,1.154,.142,.591,teal,.074,F)
        box(.109,.521,0,.907,.126,.604,sea,.031,F)
        box(-.39,.502,.095,.344,.141,.642,red,.032,F)
        box(-.39,.405,.398,.336,.326,.069,red,.015,F)
        for y in (.301,.343):band(-.39,y,.434,.314,.018,light)
        # Sleeping marmalade mouser
        ball(.193,.673,-.023,.319,.156,.251,'e88138',10,'fur')
        ball(-.013,.694,.111,.161,.139,.143,'ffa743',9)
        for i in S:
            with b.at((-.013+i*.097,.781,.105),(0,0,-i*17)):
                b.extr([(-.064,0),(.064,0),(0,.139)],.072,P,'ee8634')
                art([(-.038,.014),(.038,.014),(0,.104)],.037,'a9403b')
            x=-.013+i*.067
            for j in S:line(x,.695,x+j*.029,.711,.252,.011,ink)
            gem(x,.744,.244,.034,.065,nut)
            sun(-.013+i*.027,.663,.259,.038,bone)
        with b.detail():
            for i in S:
                for j in range(2):
                    line(-.013+i*.032,.662+j*.008,-.013+i*.124,.642+j*.037,.26,.004,bone)

        art([(-.037,.686),(.01,.686),(-.013,.661)],.262,dark)
        b.loft([((x,y,z),r,r) for x,y,z,r in [(.378,.695,-.111,.072),(.483,.664,.078,.071),(.382,.633,.206,.06),(.172,.631,.244,.058),(.085,.648,.234,.032)]],P,'ffac4a',7,True,tints=[oak,honey,'ffad49',oak,bone])
    with b.at((0,0,.113)),b.at((0,.482,-.34),(-19,0,0)),b.at(r=(0,180,0)):
        panel(0,.343,.051,.807,.525,.024,oak,.069)
        gem(0,.342,.065,.599,.337,nut)
        star(0,.342,.066,.152,honey)
    collide(1.31,.67,.827)
    with b.far():
        box(0,.252,.113,1.34,.504,.747,oak)
        box(0,.833,-.343,1.336,.726,.125,nut)
        box(0,.516,.113,1.147,.134,.635,sea)
        box(.167,.67,.13,.601,.245,.434,honey,t=.68)
hall=[table_long,table_round,bar,hearth,barrels,chandelier,banner,trophy,harp,chest_open]
def build(f):
    global b
    b=B(177)
    f()
    def pts(k):return np.concatenate([d['p'] for d in k.get('s',[])]) if k else np.empty((0,3,3))
    p=np.concatenate([pts(b.k),pts(b.detv)])
    lo=p.min((0,1));hi=p.max((0,1))
    shift=-(lo+hi)/2;shift[1]=-hi[1] if f==chandelier else -lo[1]
    for k in [b.k,b.detv,b.farv]:
        for d in k.get('s',[]):
            # The endpoints of a curled handle give loft an ambiguous winding.
            # Keep outward normals and reorder every affected vertex stream together.
            v=d['p'];v+=shift
            a=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
            flip=(a*d['n'].mean(1)).sum(axis=1)<0
            if flip.any():
                for key,values in d.items():
                    d[key]=values.copy()
                    d[key][flip]=values[flip,::-1]
    for a in b.col:a+=shift
    for key in b.anchor:b.anchor[key]=(shift+b.anchor[key]).tolist()
    print('CHECK',f.__name__,len(p),len(pts(b.farv)),(hi-lo).round(3),shift.round(3),flush=True)
    b.save('rm_'+f.__name__,max(hi-lo)*.135,24,ground=f not in (chandelier,trophy,banner))
def run(group,jobs):
    if not args or group in args or 'all' in args:
        for f in jobs:build(f)

def review(groups):
    # Use preview's Cycles shader on imported GLBs. Arrange each inspection
    # sheet in camera space so even the undersides can be checked together.
    import bpy, mathutils
    orig=sys.argv;sys.argv=orig[:orig.index('--')+1]+[x for x in args if x.startswith('--')]
    import preview as pv
    sys.argv=orig
    V=mathutils.Vector;Sce=pv.S
    Sce.render.threads=12;Sce.cycles.samples=4;Sce.cycles.max_bounces=2
    def clear():
        for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    def take(n):
        before=set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=f'{GAME}/models/rm_{n}.glb')
        objs=[]
        for o in set(bpy.data.objects)-before:
            if o.type!='MESH':continue
            if o.name.split('.')[0] not in (['far'] if pv.part=='far' else ['mesh','det']):
                o.hide_render=True;continue
            objs.append(o)
            pv.opt['_col']=o.data.color_attributes[0].name;pv.opt['_uv']=o.data.uv_layers[1].name
            for s in o.material_slots:s.material=pv.material('s')
        return objs
    def light(p,t,energy,c,size,kind='AREA'):
        d=bpy.data.lights.new('key',kind);d.energy=energy;d.color=c
        if kind=='SUN':d.angle=.21
        else:d.shape='DISK';d.size=size
        o=bpy.data.objects.new('key',d);Sce.collection.objects.link(o);o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
    def camera(p,t,lens):
        c=bpy.data.cameras.new('eye');o=bpy.data.objects.new('eye',c);Sce.collection.objects.link(o);Sce.camera=o
        o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();c.lens=lens
        return o
    def shoot(n,w,h):
        Sce.render.resolution_x=w;Sce.render.resolution_y=h
        Sce.render.filepath=os.path.join(pv.OUT,n+'.png')
        bpy.ops.render.render(write_still=True)
    def sky(c):
        w=bpy.data.worlds.new('sky');Sce.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(*c,1)
    if 'rooms' in args:
        interiors(clear,take,light,camera,shoot,sky,Sce)
        return
    for group,jobs in groups.items():
        if not ('sheets' in args or 'see'+group in args):continue
        clear();sky((.042,.066,.13) if pv.night else (.24,.308,.44))
        light((3,-4,6),(0,0,0),.42 if pv.night else 4,(.58,.74,1) if pv.night else (1,.85,.65),0,'SUN')
        light((-3,3,4),(0,0,0),.3 if pv.night else 2.2,(.56,.8,1),0,'SUN')
        for v in pv.views:
            d=V(dict(hero=(.53,-1,.54),back=(-.56,1,.32),front=(-.09,-1,.245),top=(-.26,-.55,.95),side=(1,-.22,.03),low=(.19,-1,-.22))[v]).normalized()
            cam=camera(d*22,(0,0,0),45);cam.data.type='ORTHO';cam.data.ortho_scale=16
            R=cam.rotation_euler.to_matrix()
            for i,f in enumerate(jobs):
                parts=take(f.__name__)
                pp=np.array([tuple(R.transposed()@V(p)) for o in parts for p in (v.co for v in o.data.vertices)])
                lo=pp.min(0);hi=pp.max(0)
                k=min(4.78/(hi[0]-lo[0]),3.02/(hi[1]-lo[1]))
                for o in parts:
                    o.scale*=k;o.location=R@(V(((i%2-.5)*5,(2-i//2)*3.2,0))-V((lo+hi)*.5)*k)
            shoot(group+'_'+v+('_night' if pv.night else '')+('_far' if pv.part=='far' else ''),pv.W,int(1.6*pv.W))
            for o in list(bpy.data.objects):
                if o.type!='LIGHT':bpy.data.objects.remove(o,do_unlink=True)

def case(w,h,ys,c=oak):
    box(0,h*.48,-.186,w-.094,h*.946,.075,dark)
    for i in S:
        x=i*(w/2-.10)
        box(x,h*.49,0,.116,h*.966,.408,c)
        line(x,.167,x,h-.165,.206,.022,honey)
        for y in (.162,h-.197):gem(x,y,.209,.083,.143,brass)
    slab(0,.068,0,w,.136,.467,nut)
    slab(0,h-.061,0,w,.122,.49,c)
    band(0,h-.088,.246,w-.11,.019,brass)
    chip(0,h-.004,.247,w-.15)
    for y in ys:
        box(0,y-.036,.024,w-.234,.072,.401,c)
        band(0,y-.016,.226,w-.297,.014,honey)
    with b.detail():
        for y in ys:chip(0,y-.006,.228,w-.371,light)
    with b.at(r=(0,180,0)):
        for i in S:
            box(i*(w/2-.124),h*.49,.228,.101,h-.217,.034,nut)
            band(0,h*.5+i*h*.36,.226,w-.27,.075,nut)
    collide(w-.07,h,.445)
    with b.far():
        box(0,h/2,0,w-.052,h,.406,c)
        box(0,h/2,.201,w-.318,h-.278,.022,dark)
        for y in ys:box(0,y-.031,.216,w-.228,.062,.028,honey)
def book(x,y,z,h,w,c,a=0):
    with b.at((x,y+abs(sin(radians(a)))*w*.5,z),(0,0,a)):
        box(0,h/2,0,w-.003,h,.259,c,l=L)
        with b.detail():
            for t in (.12,.86):band(0,h*t,.131,w-.006,.012,brass)
            if c in [red,moss,blue]:
                band(0,h*.638,.133,w*.74,.058,light)
                for m in (-1,0,1):band(0,h*.638+.014*m,.134,w*(.51 if m else .32),.006,nut)
            elif w>.093:gem(0,.634*h,.132,w*.58,h*.241,light)
            with up(0,h+.001,0):art(cut(w*.78,.21,.012),0,'ecd09f')
def shelf_books():
    ys=[.212,.739,1.254,1.737]
    case(1.628,2.4,ys)
    for j,y in enumerate(ys):
        x=-.645
        for i in range([9,7,10,8][j]):
            w=b.r.uniform(.088,.146);h=b.r.uniform(.261,.411)
            if j==3:h+=.085
            c=[teal,red,honey,blue,wine,moss,rust][(i*3+j*j)%7]
            a=16 if i==[8,6,9,7][j] else 0
            if x+w+sin(radians(a))*h>.651:break
            x+=sin(radians(a))*h
            book(x+w*.5,y,b.r.uniform(-.011,.061),h,w,c,a)
            x+=w+.002
        with b.far():
            band(0,y+.179,.234,1.21,.358,[red,teal,honey,red][j])
    for j in range(3):
        with b.at((.454,.789+j*.10,.016),(0,10*j-9,0)):
            box(0,0,0,.314,.096,.248,[red,teal,blue][j])
            band(0,0,.126,.29,.065,bone)
def jar(x,y,c,k=1):
    with b.at((x,y,.028),k=k):
        lat(0,0,0,[(.111,0),(.151,.075),(.13,.266),(.084,.305)],c,7)
        disk(0,.30,0,.103,.047,honey,7,P)
        with b.detail():
            gem(0,.164,.144,.135,.151,light)
            gem(0,.163,.146,.081,.089,red)
            gem(0,.163,.147,.032,.061,bone)
def shelf_jars():
    ys=[.216,.77,1.32,1.774]
    case(1.485,2.355,ys,teal)
    for j,y in enumerate(ys):
        for i in range(3):
            x=(i-1)*.373
            c=[sea,red,lilac,moss,rust,blue,teal,brass][(i+j*3)%8]
            if (i+j)%3==1:bottle(x-.018,y,.038,c,1.118,6)
            else:jar(x,y,c,[1.17,.89,.966,1.06][j]-.081*(i%2))
        with b.far():band(0,y+.147,.239,1.056,.294,[rust,sea,moss,lilac][j])
def parcel(x,y,w,h,c):
    box(x,y+h/2,0,w,h,.311,c)
    box(x,y+h*.5,.001,.034,h+.006,.319,bone)
    band(x,y+h*.49,.157,w,.029,bone)
    gem(x,y+h*.49,.162,.065,.079,red)
def shelf_goods():
    ys=[.215,.725,1.241,1.786]
    case(1.671,2.348,ys)
    parcel(-.361,.215,.569,.378,honey)
    parcel(.306,.215,.643,.285,oak)
    for j in range(3):
        x=-.529+j*.221
        box(x,.953,0,.198,.456,.324,[teal,rust,wine][j],.034,F)
        band(x,1.023,.164,.159,.042,light)
        band(x,1.074,.164,.151,.015,brass)
    parcel(.362,.725,.537,.18,honey)
    parcel(.321,.905,.412,.204,red)
    for i in range(5):
        x=-.526+i*.264
        for j in range(2 if i<3 else 1):
            y=1.354+j*.216
            rod((x,y,-.106),(x,y,.173),.109,[wine,moss,sea,red,lilac,blue][i+j],n=8,l=F)
            loop(x,y,.175,.067,.013,bone,9);sun(x,y,.176,.031,dark)
    for i in S:parcel(i*.446,1.786,.369,.334,teal if i==1 else honey)
    jar(.002,1.786,rust,1.15)
    with b.far():
        for j,y in enumerate(ys):band(0,y+.181,.216,1.237,.362,[oak,red,sea,honey][j])
def lamp(x,y,z,k=1):
    with b.at((x,y,z),k=k):
        lat(0,0,0,[(.113,0),(.12,.044),(.055,.084),(.076,.161)],brass,8,M)
        lat(0,.144,0,[(.092,0),(.103,.148),(.064,.254)],'ffc044',8,P,.94)
        lat(0,.379,0,[(.104,0),(.117,.041),(.048,.116),(.041,.157)],iron,8,M)
        for i in S:
            for j in S:rod((i*.069,.134,j*.069),(i*.072,.416,j*.072),.012,brass,n=4)
        disk(0,.42,0,.115,.015,brass)
        b.mark('warm',(0,.287,.159))
def desk():
    feet(1.548,.642,.698,.127)
    slab(0,.769,0,1.94,.142,.954,nut)
    slab(0,.841,0,2.008,.068,1.004,honey)
    chip(0,.873,.503,1.78,light)
    for i in S:
        x=.626*i
        panel(x,.649,.37,.482,.217,.133,oak,.034)
        pin(x,.65,.446,.046)
        box(x,.644,.002,.511,.212,.681,nut)
    box(0,.879,.006,1.261,.01,.802,teal,l=L)
    with b.at((-.125,.889,.077),(0,11,0)):
        box(0,0,0,.907,.006,.552,'f3cb92')
        for i in S:rod((i*.436,.037,-.296),(i*.436,.037,.296),.046,bone,n=8,l=P)
        with up(0,.005,0):
            for i in S:
                band(0,.241*i,.001,.769,.006,nut)
                line(i*.382,-.24,i*.382,.24,.001,.006,nut)
            star(.291,.151,.002,.079,nut)
            for i in range(9):
                x=-.358+i*.066
                a=.004+.071*sin(i*1.48);d=.004+.071*sin((i+1)*1.48)
                art([(x,a),(x+.066,d),(x+.066,.214),(x,.214)],.002,'baae63')
                line(x,a,x+.066,d,.003,.008,nut)
                if i in (0,3,4,6):art([(x,.117),(x+.042,.191),(x+.081,.117)],.004,oak)
                if i<8:line(x,-.079+.042*cos(i),x+.037,-.079+.042*cos(i+.57),.005,.009,red)
            for i in range(8):
                line(-.331+.076*i,-.152+.056*sin(i),-.255+.076*i,-.152+.056*sin(i+1),.004,.013,teal)
            for i in S:line(.206+i*.035,-.189,.206-i*.035,-.101,.005,.014,red)
    lamp(.714,.876,-.238)
    for j in range(3):
        with b.at((-.784,.919+j*.088,-.226),(0,12-8*j,0)):
            box(0,0,0,.301,.086,.247,[wine,teal,red][j])
            band(0,0,.126,.288,.048,bone)
    lat(.493,.886,.198,[(.068,0),(.074,.109),(.041,.132),(.052,.163)],blue,7)
    rod((.491,1.017,.199),(.683,1.405,.238),.009,brass,n=4)
    with b.at((.537,1.104,.214),(0,0,-26)):
        b.extr([(-.056,.176),(0,0),(.052,.114),(.021,.252),(0,.341)],.007,P,bone)
        line(0,0,0,.29,.005,.009,honey)
    collide(1.941,.877,.943)
    with b.far():
        box(0,.745,0,1.99,.244,.971,oak)
        for i in S: box(.743*i,.345,0,.263,.69,.696,nut)
        box(0,.88,.06,.954,.02,.568,bone)
        box(.714,1.122,-.238,.19,.51,.19,'ffbf43',e=.73)
def globe():
    lat(0,0,0,[(.38,0),(.402,.084),(.256,.156),(.137,.217),(.076,.54),(.183,.651)],nut,10)
    for y,r in [(.092,.383),(.182,.222),(.531,.109),(.614,.18)]:disk(0,y,0,r,.044,brass,10,G)
    with b.at((0,1.138,0),(0,0,-21)):
        rod((0,-.538,0),(0,.539,0),.046,brass)
        with b.at(r=(90,0,0)):
            # holed brass meridian
            hoop(.53,.486,.054,24,brass)
        R=.437
        def pt(x,y,s=1):
            a=radians(x);v=radians(y)
            return (R*sin(a)*cos(v)*s,R*sin(v)*s,R*cos(a)*cos(v)*s)
        # Carve out adjacent regions of a continuous sphere. Stagger the
        # meridians to break up jagged coasts without lifting off the surface.
        islands=[(-39,27,31,20),(-18,9,25,16),(-4,-14,19,25),(2,-39,11,16),
                 (52,47,36,19),(38,24,14,18),(113,-8,25,39),(161,14,41,22),
                 (-134,28,38,26),(-112,-31,27,19),(39,-26,11,10),(-61,-19,8,9)]
        cols=26; rows=16
        def sample(i,j):
            a=(i+.5*(j%2))*360/cols
            y=-90+180*j/rows
            return pt(a,y)
        for j in range(rows):
            for i in range(cols):
                u,v,w,t=sample(i,j),sample(i+1,j),sample(i+1,j+1),sample(i,j+1)
                for q in ([(u,v,w),(u,w,t)] if j%2 else [(u,v,t),(v,w,t)]):
                    if min(np.linalg.norm(np.subtract(q[a],q[a-1])) for a in range(3))<1e-6:continue
                    dx,dy,dz=norm(np.mean(q,axis=0))
                    a=math.degrees(math.atan2(dx,dz));y=math.degrees(math.asin(dy))
                    d=min((((a-x+180)%360-180)/w0)**2+((y-y0)/h0)**2 for x,y0,w0,h0 in islands)
                    c=['24829a','237b93','1b6683','275678','273558'][min(4,int(abs(y)/18))]
                    if d<1.08:c='ebbe68' if d>.56 else ('9da64a' if d>.22 else '618448')
                    if abs(y)>78:c='99dad1'
                    b.tri([q],[[norm(p) for p in q]],None,P,c)
    collide(.887,1.52,.807)
    with b.far():
        box(0,.338,0,.536,.676,.536,nut,t=.471)
        lat(0,.671,0,[(.182,0),(.451,.285),(.451,.645),(.18,.922)],teal,8)
def hoop(r,u,h,n,c):
    for j in range(n):
        a,d=j*tau/n,(j+1)*tau/n
        q=[(v*cos(t),v*sin(t)) for t,v in [(a,r),(d,r),(d,u),(a,u)]]
        for i in S:
            face([(x,i*h/2,z) for x,z in (q if i<0 else q[::-1])],c,M)
            v=r if i>0 else u
            pts=[(v*cos(t),s*h/2,v*sin(t)) for t,s in [(a,-1),(a,1),(d,1),(d,-1)]]
            face(pts if i==1 else pts[::-1],c,M)
def loom():
    for i in S:
        x=.658*i
        slab(x,.064,0,.221,.128,.867,nut)
        box(x,1.021,0,.156,1.871,.178,oak,.021)
        for y in (.21,1.798):
            box(x,y,0,.182,.086,.21,brass)
            gem(x,y,.108,.058,.073,nut)
        for j in S:
            rod((x,.14,j*.338),(x,.575,0),.049,honey,n=5,l=P)
    for y in (.541,1.898):
        rod((-.842,y,0),(.842,y,0),.082,nut,n=9,l=P)
        for i in S:rod((.789*i,y,0),(.883*i,y,0),.113,brass,.079,8)
    for i in range(29):
        x=(i-14)*.036
        box(x,1.514,0,.011,.751,.012,bone if i%3 else honey)
    box(0,.871,0,1.033,.729,.038,teal,l=F)
    rod((-.535,.54,0),(.535,.54,0),.113,red,n=10,l=F)
    box(0,1.389,.043,1.164,.079,.092,honey,.012)
    for i in S:
        with b.at(k=(1,1,i)):
            for j in S:line(.453*j,.617,.453*j,1.232,.021,.032,brass)
            for j in range(3):
                y=.776+.161*j
                for u in range(5):
                    x=(u-2)*.168
                    gem(x,y,.021,.166,.161,[red,sea,brass][(j+u)%3])
                    gem(x,y,.022,.074,.082,bone)
    with b.at((.106,1.448,.117),(0,0,5)):
        b.extr([(-.278,0),(-.104,-.051),(.104,-.051),(.278,0),(.114,.059),(-.122,.059)],.086,P,nut)
        box(0,0,0,.163,.116,.103,red,l=F)
    for j in S:
        box(j*.658,1.379,.071,.109,.127,.115,nut)
        pin(j*.658,1.379,.137,.038)
    with b.detail():
        for i in S:chip(.654*i,1.93,.091,.147,light)
    collide(1.466,1.956,.51)
    with b.far():
        for i in S:
            box(i*.657,1,0,.16,2,.184,oak)
            box(i*.657,.064,0,.221,.128,.867,nut)
        box(0,.864,0,1.055,.763,.08,teal)
        box(0,1.547,0,1.034,.652,.026,'d6b286')
        box(0,1.894,0,1.687,.162,.167,nut)
def hammer(x,y,z,a,k=1):
    with b.at((x,y,z),(0,a,0),k=k):
        rod((-.334,.046,0),(.134,.046,0),.031,honey,.025,7,P)
        rod((-.345,.046,0),(-.19,.046,0),.036,nut,n=7,l=L)
        box(.089,.06,0,.113,.12,.31,iron,.017,M)
        for i in S:box(.089,.06,i*.134,.121,.134,.059,'89869a',.01,M)
def anvil():
    lat(0,0,0,[(.407,0),(.398,.061),(.323,.205),(.338,.462),(.349,.565)],oak,12,'bark')
    for y,r in [(.095,.396),(.431,.353)]:
        disk(0,y,0,r,.071,iron,12)
        for j in range(9):
            with b.at(r=(0,j*40,0)):pin(0,y+.038,r*.978,.019)
    disk(0,.563,0,.348,.035,honey,12,P)
    slab(0,.636,0,.678,.079,.464,iron,.044,M)
    box(0,.728,0,.582,.136,.37,'57556c',.025,M,.64)
    box(0,.816,0,.354,.105,.214,iron,l=M)
    box(0,.901,0,.372,.142,.234,'665f73',l=M,t=1.733)
    slab(.049,.996,0,.79,.107,.392,iron,.027,M)
    slab(.064,1.058,0,.808,.052,.413,'9393a6',.022,M)
    rod((-.279,.972,0),(-.496,1.003,0),.114,'787287',.083,9)
    rod((-.496,1.003,0),(-.811,1.055,0),.083,'9992a1',.019,9)
    for i in S:
        with b.at(k=(1,1,i)):
            gem(0,.995,.199,.125,.083,brass)
            gem(0,.995,.201,.049,.043,ink)
            chip(0,1.082,.208,.683,bone)
    hammer(.11,1.087,.016,5,.81)
    with b.detail(),up(.329,1.086,.106):
        art(cut(.083,.083,.009),0,ink)
        band(0,-.039,.001,.07,.006,bone)
    collide(1.038,1.09,.701,x=-.066)
    with b.far():
        disk(0,0,0,.37,.63,oak,7,P)
        box(0,.806,0,.36,.405,.28,iron)
        box(.031,1,0,.872,.165,.408,iron)
        rod((-.276,.993,0),(-.776,1.053,0),.124,iron,.012,5)
def workbench():
    feet(1.61,.624,.811,.133)
    box(0,.272,0,1.61,.078,.683,nut)
    parcel(-.36,.312,.521,.341,honey)
    parcel(.299,.312,.549,.234,'925238')
    box(0,.751,0,1.834,.156,.784,nut)
    for j in range(4):
        slab(0,.874,(j-1.5)*.224,2.07,.143,.221,[oak,honey,'c9743a','d87c39'][j],.018)
    chip(0,.943,.448,1.96,light)
    for i in S:
        box(i*.792,1.202,-.347,.105,1.011,.123,nut)
        box(i*.792,1.677,-.347,.131,.081,.156,iron)
        for y in (.724,.873):pin(i*.793,y,.447 if y>.8 else .392)
    for j in range(3):box(0,1.171+.194*j,-.342,1.701,.184,.092,oak)
    for j in range(4):
        x=-.591+j*.174
        box(x,1.263,-.244,.044,.281+j*.041,.032,'b2b8c7',l=M)
        rod((x,1.396,-.247),(x,1.613,-.247),.032,[nut,blue,red,nut][j],.043,6,P)
        disk(x,1.392,-.247,.041,.043,brass,6)
    box(-.336,1.381,-.196,.812,.065,.095,iron)
    for x in [-.69,.018]:box(x,1.381,-.242,.051,.068,.167,brass)
    with b.at((.367,1.373,-.265),(0,0,14)):
        b.extr([(-.306,-.123),(.191,-.061),(.224,.074),(-.304,.085)],.023,M,'acafbd')
        for j in range(13):
            x=-.3+j*.037; y=-.116+j*.0046
            art([(x,y),(x+.019,y-.039),(x+.037,y+.005)],.011,iron)
        panel(.233,.007,.013,.161,.246,.067,nut,.042)
        gem(.238,.007,.049,.089,.163,brass)
    hammer(.316,.956,.153,-21,1.16)
    box(-.626,.955,.076,.572,.019,.365,teal,l=L)
    for j in range(3):box(-.688+.115*j,1.014,.076,.094,.116,.272,'d78249',l=M,t=.8)
    box(.686,.848,.482,.321,.226,.161,iron,.023,M)
    rod((.686,.842,.42),(.686,.842,.664),.051,brass,n=8)
    rod((.588,.618,.634),(.762,1.016,.634),.026,iron)
    with b.detail():
        for i in range(6):
            with up(-.164+.036*i,.948,.252,41-i*13):
                line(0,-.073,0,.074,0,.008,nut)
    collide(1.991,.958,.993)
    with b.far():
        box(0,.85,0,2.068,.194,.89,oak)
        for i in S:box(i*.796,.417,0,.171,.834,.74,nut)
        box(0,1.303,-.346,1.701,.721,.134,oak)
        box(0,.255,0,1.632,.076,.689,nut)
def scales():
    slab(0,.071,0,1.572,.142,.829,nut)
    box(0,.493,0,1.416,.813,.719,teal,.029)
    for i in S:
        box(.663*i,.53,0,.135,.822,.779,oak)
        for y in (.187,.83):box(.663*i,y,0,.154,.094,.792,brass)
    panel(0,.51,.366,1.13,.622,.038,blue,.078)
    for i in S:
        for j in S:line(0,.51+.262*j,i*.507,.51,.388,.021,brass)
        gem(.353*i,.511,.39,.151,.123,sea)
    star(0,.511,.39,.212)
    slab(0,.954,0,1.635,.149,.868,oak,.057)
    chip(0,1.025,.436,1.451,light)
    lat(0,1.029,-.045,[(.184,0),(.184,.044),(.063,.116),(.039,.592),(.071,.675),(.007,.814)],brass,9,M)
    with b.at((0,1.646,-.046),(0,0,7)):
        b.extr([(-.589,.041),(0,-.063),(.589,.041),(0,.055)],.061,M,brass)
        for i in S:
            x=.531*i
            pin(x,.029,.038,.043)
            with b.at((x,.038,0),(0,0,-7)):
                for j in range(3):
                    with b.at(r=(0,120*j,0)):rod((0,0,0),(0,-.349,.18),.007,light,n=4)
                lat(0,-.43,0,[(.085,0),(.202,.072),(.209,.101)],brass,10,M)
                ring(0,-.327,0,.194,.193,'ba6726',10)
    with b.at((0,1.646,.021),(90,0,0)):disk(0,0,0,.092,.046,iron,10)
    star(0,1.646,.069,.085)
    for j in range(3):
        lat(.221+j*.171,1.029,.272,[(.068,0),(.048,.078+j*.027),(.026,.097+j*.027),(.034,.129+j*.027)],iron,6,M)
        gem(.221+j*.171,1.083,.341,.027,.049,light)
    with b.detail():
        for i in range(4):disk(-.521,1.292+i*.012,-.049,.053,.012,light,7,G)
        for i in S:
            for j in S:pin(.516*i,.509+j*.179,.392)
    with b.at(r=(0,180,0)):
        panel(0,.516,.364,1.131,.589,.021,nut,.046)
        for j in S:
            box(j*.275,.539,.389,.526,.393,.051,oak)
            pin(j*.275,.536,.423,.049)
    collide(1.55,1.077,.814)
    with b.far():
        box(0,.491,0,1.47,.982,.75,teal)
        box(0,.947,0,1.62,.159,.85,oak)
        box(0,1.41,0,.106,.779,.097,brass)
        box(0,1.659,0,1.123,.075,.075,brass)
        for i in S:
            box(i*.503,1.326,0,.282,.095,.312,brass)
            line(i*.503,1.34,i*.503,1.646,.016,.018,light)
def postbox():
    # Floor-standing sorting wall with a writing lip.
    box(0,1.048,-.201,2.31,2.096,.125,dark)
    box(0,.296,0,2.298,.592,.496,nut)
    for i in S:
        box(1.123*i,1.045,0,.135,2.09,.521,oak)
        panel(.531*i,.307,.247,.971,.452,.043,teal,.064)
        star(.531*i,.307,.272,.165)
    slab(0,2.106,0,2.4,.151,.578,oak)
    band(0,2.099,.29,2.27,.023,brass)
    slab(0,.639,.038,2.4,.102,.653,honey)
    for i in range(5):box((i-2)*.35,1.361,-.017,.045,1.364,.421,oak)
    for j in range(5):
        y=.693+j*.271
        if j:box(0,y-.028,-.011,2.124,.056,.445,honey)
        for i in range(6):
            x=(i-2.5)*.35
            band(x,y-.028,.368 if j==0 else .213,.122,.039,brass)
            gem(x,y-.028,.369 if j==0 else .214,.032,.031,nut)
            if (i+j*2)%4==0:continue
            if j==0 or (2*i+j)%4==1:
                for u in range(3):
                    with b.at((x,y+.022+.043*u,.038),(0,4*u-5,0)):
                        box(0,0,0,.251,.042,.292,[bone,'db9452','edba82'][u])
                        band(0,0,.149,.026,.041,red)
            else:
                with b.at((x,y+.089,.133),(-17,0,(-1)**i*6)):
                    box(0,0,0,.254,.153,.021,bone if j%2 else 'f4cc8e')
                    art([(-.126,.076),(0,-.027),(.126,.076)],.013,'df9e54')
                    sun(0,.003,.016,.03,red,6)
    with b.detail():
        for i in S:
            for j in S:gem(.54*i+.298*j,.311,.276,.147,.094,brass)
        chip(0,.685,.366,2.217,light)
    with b.at(r=(0,180,0)):
        for i in S:
            box(i*.978,1.04,.276,.082,1.994,.034,nut)
            band(0,1.301+i*.543,.271,1.938,.087,nut)
    collide(2.36,2.147,.561)
    with b.far():
        box(0,1.087,0,2.369,2.174,.503,oak)
        box(0,1.363,.251,2.12,1.345,.022,dark)
        for j in range(5):box(0,.664+.271*j,.265,2.18,.057,.037,honey)
shop=[shelf_books,shelf_jars,shelf_goods,desk,globe,loom,anvil,workbench,scales,postbox]


def rosette(x,y,z,r,c1=red,c2=bone,c3=brass):
    with b.at((x,y,z)):
        for j in range(8):
            with b.at(r=(0,0,j*45)):
                gem(0,.587*r,0,.404*r,.822*r,c1 if j%2==0 else c2)
                gem(0,.638*r,.0006,.144*r,.388*r,c3)
        sun(0,0,.001,r*.281,c3)
        sun(0,0,.0015,r*.161,c1)
def bed():
    for i in S:
        for j in S:
            h=.866-.239*j
            x=.706*i;z=1.053*j
            box(x,h*.5,z,.138,h,.139,nut,.017)
            box(x,.083,z,.171,.166,.179,oak,t=.811)
            box(x,h-.047,z,.155,.052,.157,brass)
            lat(x,h,z,[(.056,0),(.098,.064),(.012,.174)],honey,5)
        box(.696*i,.333,0,.092,.202,2.12,oak)
    panel(0,.699,-1.058,1.382,.937,.105,nut,.17)
    panel(0,.839,-.997,1.231,.519,.041,teal,.113)
    rosette(0,.934,-.974,.158,red,light,brass)
    for i in S:
        gem(i*.343,.942,-.974,.297,.122,sea)
        gem(i*.343,.942,-.973,.157,.069,bone)
    box(0,.383,1.046,1.356,.332,.094,oak,.019)
    band(0,.491,1.095,1.299,.021,brass)
    box(0,.462,0,1.342,.294,2.024,'f0c99a',.062,F)
    for i in S:
        with b.at((i*.329,.697,-.724),(9,i*5,0)):
            box(0,0,0,.601,.187,.416,bone,.045,F)
            for j in S:box(.23*j,0,0,.021,.192,.405,'e6af68',l=F)
    slab(0,.604,.259,1.396,.115,1.449,wine,.047,F)
    for i in S:
        box(i*.684,.479,.243,.057,.324,1.426,red,.013,F)
        with b.at((.714*i,.475,.244),(0,90*i,0)):
            for y in (-.069,-.11):band(0,y,0,1.381,.018,brass)
            for j in range(7):gem((j-3)*.192,.037,0,.152,.123,light)
    with up(0,.663,.249):
        for j in range(5):
            for i in range(5):
                x=(i-2)*.268;y=(j-2)*.28
                with b.at((x,y,0)):
                    c=[teal,rust,wine,sea,red][(j+3*i)%5]
                    art(cut(.266,.277,.009),0,c,F)
                    if (i+j)%2:
                        gem(0,0,.002,.229,.231,brass)
                        gem(0,0,.003,.138,.136,c)
                    else:star(0,0,.002,.107,bone)
    box(0,.682,-.427,1.403,.103,.184,teal,.024,F)
    collide(1.51,.696,2.174)
    with b.far():
        box(0,.321,0,1.441,.642,2.186,nut)
        box(0,.591,-1.03,1.521,1.182,.153,oak)
        box(0,.601,.276,1.453,.216,1.403,red)
        for i in S:box(i*.335,.689,-.72,.618,.19,.421,bone)
def wardrobe():
    box(0,1.044,-.033,1.401,1.872,.639,nut,.032)
    slab(0,.142,0,1.627,.156,.798,oak)
    slab(0,2.036,0,1.591,.161,.781,honey,.072)
    slab(0,2.132,0,1.669,.104,.827,nut,.095)
    with b.at((0,0,.265)):
        b.extr([(-.623,2.164),(-.311,2.31),(0,2.397),(.311,2.31),(.623,2.164)],.147,P,oak)
        gem(0,2.261,.075,.375,.171,brass)
        gem(0,2.261,.077,.163,.093,teal)
    for i in S:
        for j in S:box(i*.654,.068,j*.284,.149,.136,.148,nut,t=1.19)
        x=.313*i
        box(i*.692,1.1,.041,.119,1.761,.622,oak)
        panel(x,1.085,.311,.611,1.72,.102,oak,.045)
        panel(x,1.26,.369,.514,1.248,.036,nut,.107)
        panel(x,1.26,.389,.452,1.166,.024,teal,.093)
        panel(x,.435,.366,.485,.305,.036,nut,.045)
        gem(x,.437,.386,.343,.193,honey)
        gem(x,1.275,.404,.372,.968,blue)
        for j in S:
            gem(x,1.274+.329*j,.406,.103,.273,light)
            y=1.116+.615*j
            box(.621*i,y,.391,.194,.073,.031,iron)
            pin(.567*i,y,.412)
        rosette(x,1.271,.409,.197,brass,sea,bone)
        pin(.087*i,1.09,.405,.048)
        loop(.095*i,1.013,.439,.087,.021,brass,10)
        with b.at((i*.753,1.083,-.014),(0,90*i,0)):
            panel(0,0,0,.498,1.591,.027,nut,.062)
            gem(0,0,.016,.429,1.278,oak)
    with b.detail():
        chip(0,2.112,.393,1.47,light)
        for i in S:
            for j in S:
                x=.312*i
                for k in S:
                    line(x+.149*k,1.26+.501*j,x+.184*k,1.26+.433*j,.404,.008,sea)
            chip(i*.312,.582,.387,.393,honey)
    with b.at(r=(0,180,0)):
        for i in S:
            box(i*.562,1.075,.354,.104,1.706,.025,dark)
            band(0,1.076+i*.748,.358,1.192,.093,dark)
    collide(1.51,2.161,.741)
    with b.far():
        box(0,1.045,0,1.482,2.09,.714,nut)
        box(0,2.066,0,1.664,.198,.828,honey)
        for i in S:box(.321*i,1.14,.369,.571,1.48,.044,teal)
        b.extr([(-.639,2.146),(0,2.399),(.639,2.146)],.351,P,oak)
def armchair():
    feet(.772,.683,.289,.09)
    box(0,.279,0,1.009,.209,.872,nut,.049)
    box(0,.411,.08,.778,.212,.733,red,.049,L)
    band(0,.386,.448,.673,.016,brass)
    with b.at((0,.307,-.298),(-9,0,0)):
        panel(0,.541,0,1.051,1.214,.249,wine,.164,L)
        box(0,.596,.116,.881,1.052,.222,red,.054,L)
        for j in range(3):
            y=.417+j*.242
            for i in range(3-j%2):
                x=(i-1+.5*(j%2))*.288
                gem(x,y,.23,.133,.183,'9c193c')
                pin(x,y,.234,.022)
                for a in S:
                    for d in S:line(x,y,x+a*.134,y+d*.112,.229,.008,wine)
        for i in range(9):pin((i-4)*.092,1.06,.224,.014)
    for i in S:
        x=i*.439
        box(x,.48,.023,.172,.428,.831,wine,.04,L)
        rod((x,.691,-.416),(x,.691,.493),.134,red,n=10,l=L)
        with b.at((x,.691,.496)):
            loop(0,0,0,.117,.018,brass,10);star(0,0,.002,.081)
        for j in range(3):pin(x,.331+j*.075,.441,.015)
    with b.at((-.113,.652,-.006),(-22,2,13)):
        box(0,0,0,.396,.396,.179,teal,.043,F)
        rosette(0,0,.091,.153,light,sea,brass)
    with b.at((0,.307,-.298),(-9,0,0)), b.at(r=(0,180,0)):
        for i in S:line(i*.416,.051,i*.416,.926,.127,.019,red)
        gem(0,.657,.127,.283,.433,red)
        gem(0,.657,.129,.149,.216,wine)
    collide(1.036,1.03,.93)
    with b.far():
        box(0,.308,0,.995,.41,.892,red)
        box(0,.845,-.376,1.016,1.156,.312,wine)
        for i in S:box(.443*i,.516,0,.213,.563,.897,red)
def rug_round():
    disk(0,0,0,1.36,.016,wine,32,F)
    with up(0,.017,0):
        for i,(r,t,c) in enumerate([(1.338,.036,brass),(1.274,.204,teal),(1.056,.034,bone),(.977,.973,red),(.934,.018,brass),(.704,.701,blue),(.627,.027,sea)]):
            loop(0,0,i*.0005,r,t,c,32,l=F)
        for j in range(32):
            with b.at(r=(0,0,j*11.25)):
                gem(0,1.17,.005,.193,.187,bone if j%2 else brass)
                gem(0,1.17,.006,.098,.094,wine)
                if j%2:gem(0,.809,.006,.137,.168,light)
                else:
                    gem(0,.781,.006,.166,.284,sea)
                    gem(0,.807,.007,.061,.149,teal)
        rosette(0,0,.009,.621,rust,sea,bone)
    with b.far():
        disk(0,0,0,1.36,.015,red,14,F)
        ring(0,.016,0,.831,.83,blue,14)
def rug_long():
    slab(0,.007,0,1.572,.014,3.954,wine,.071,F)
    with up(0,.015,0):
        for i,(w,h,c) in enumerate([(1.48,3.861,brass),(1.433,3.814,blue),(1.159,3.541,sea),(1.097,3.479,teal)]):art(cut(w,h,.064),i*.001,c,F)
        for i in S:
            for j in range(16):
                y=(j-7.5)*.226
                gem(i*.646,y,.005,.114,.21,brass)
                gem(i*.646,y,.006,.057,.118,red)
            for j in range(6):gem((j-2.5)*.193,1.837*i,.005,.178,.11,bone)
            for j in range(23):
                x=(j-11)*.062
                art([(x-.023,i*1.961),(x-.025,i*2.101),(x+.016,i*2.078),(x+.023,i*1.961)],-.004,bone if j%2 else honey,F)
            for j in S:star(i*.362,j*.566,.006,.141,light)
        for j in (-1,0,1):
            y=j*1.123
            for i,(r,c) in enumerate([(1.074,brass),(.999,wine),(.879,red),(.728,blue)]):
                gem(0,y,.005+i*.0007,r,r*1.080,c)
            rosette(0,y,.009,.304,sea,light,rust)
    with b.far():
        box(0,.008,0,1.571,.016,3.95,blue)
        with up(0,.018,0):
            band(0,0,0,1.159,3.541,teal)
            for j in (-1,0,1):gem(0,j*1.123,.002,1.062,1.133,red)
def plant():
    lat(0,0,0,[(.224,0),(.217,.053),(.312,.196),(.325,.42),(.267,.562),(.276,.611)],teal,12)
    disk(0,.584,0,.313,.068,'ef9155',12,P)
    disk(0,.65,0,.276,.01,dark,12,P)
    for j in range(12):
        with b.at(r=(0,j*30+15,0)):
            gem(0,.327,.314,.145,.202,brass)
            gem(0,.329,.316,.066,.095,red)
    for j in range(19):
        with b.at(r=(0,j*137,0)):
            h=.676+.042*j;w=.548-.022*j; r=.106-.002*j
            tint=[moss,'459a69','79ba45','238171','94c243'][j%5]
            darkleaf=['487531','11695a','5f963b'][j%3]
            rows=[(.094,.593,.017),(.124,h*.28+.536,r*.53),(.137+w*.38,h*.61+.387,r),(.101+w*.811,h*.53+.479,r*.739),(.116+w,h*.353+.456,.004)]
            for a,d in zip(rows,rows[1:]):
                for i in S:
                    p=[(s*u*i,y-u*.3*s,z+.031*s) for (z,y,u),s in [(a,0),(d,0),(d,1),(a,1)]]
                    face(p,tint if i==1 else darkleaf);face(p[::-1],darkleaf)
    for j in range(3):
        with b.at(r=(0,120*j+36,0)):
            y=1.477+j*.134
            rod((0,.656,0),(0,y,.243),.016,moss,n=5,l=P)
            lat(0,y-.075,.243,[(.034,0),(.103,.091),(.027,.246)],[rust,red,'ff8432'][j],7)
            disk(0,y+.153,.243,.029,.067,light,6)
            for i in range(6):
                with b.at((0,y,.243),(0,60*i,0)):
                    face([(-.04,.021,.089),(.04,.021,.089),(0,.127,.046)],light)
    collide(.664,1.177,.627)
    with b.far():
        disk(0,0,0,.292,.64,teal,7,P)
        lat(0,.62,0,[(.19,0),(.513,.436),(.109,1.069)],moss,7)
def lantern_floor():
    lat(0,0,0,[(.337,0),(.342,.076),(.225,.144),(.171,.218),(.089,.293),(.058,.681),(.149,.786)],iron,9,M)
    for y,r in [(.071,.333),(.213,.174),(.312,.106),(.636,.091),(.745,.139)]:disk(0,y,0,r,.042,brass,9,G)
    lat(0,.768,0,[(.147,0),(.294,.084),(.286,.147)],teal,8)
    lat(0,.911,0,[(.204,0),(.25,.536)],'ffbf43',8,P,1)
    for j in range(8):
        with b.at(r=(0,j*45,0)):
            rod((0,.866,.229),(0,1.484,.283),.029,iron,n=5)
            with b.at(r=(0,22.5,0)):
                with b.at((0,1.173,.219),(4.55,0,0)):
                    gem(0,0,0,.179,.377,nut)
                    gem(0,0,.004,.132,.288,'ffe591')
                    gem(0,0,.006,.047,.147,rust)
    lat(0,1.42,0,[(.333,0),(.359,.048),(.197,.137),(.103,.272),(.074,.346)],teal,8)
    disk(0,1.417,0,.349,.039,brass)
    disk(0,1.692,0,.112,.041,brass)
    lat(0,1.744,0,[(.084,0),(.091,.077),(.009,.207)],brass,8,G)
    b.mark('warm',(0,1.207,.278))
    with b.detail():
        for j in range(9):
            with b.at(r=(0,j*40+20,0)),b.at((0,.138,.222),(-49,0,0)):gem(0,0,0,.078,.053,honey)
    collide(.531,1.724,.519)
    with b.far():
        box(0,.102,0,.58,.204,.58,iron,t=.58)
        box(0,.509,0,.159,.872,.159,brass)
        lat(0,.879,0,[(.221,0),(.28,.561)],'ffb32b',6,P,1)
        lat(0,1.424,0,[(.361,0),(.061,.448)],teal,6)
def bath():
    with b.at(k=(1.52,1,1)):
        for j in range(22):
            a,d=(j+.017)*tau/22,(j+.983)*tau/22
            q=[(r*cos(t),r*sin(t)) for t,r in [(a,.633),(d,.633),(d,.567),(a,.567)]]
            h=.676+.036*cos(a*2)+.007*cos(j*5)
            b.prism(q,0,h,P,[oak,'be703e',honey,'a05232'][j%4])
        disk(0,.027,0,.593,.541,nut,22,P)
        for y in (.096,.481):
            disk(0,y,0,.647,.087,iron,22)
            for j in range(11):
                with b.at(r=(0,j*360/11,0)):sun(0,y+.046,.642,.022,brass,6)
        disk(0,.56,0,.575,.031,'d6faf2',22,P)
        with up(0,.592,0):
            for i in range(17):
                a=i*2.4;r=.472-.047*(i%4)
                sun(cos(a)*r,sin(a)*r,.00018*i,.039+.043*(i%3),'fffcee',7)
            for j in range(4):loop(-.147,.031,.0036,.116+.065*j,.011,'7ed1cb',10,24,237)
    box(.481,.726,0,.252,.094,1.282,honey,.014)
    box(.459,.811,.197,.145,.083,.21,bone,.019)
    for j in range(2):
        with b.at((.477,.835+j*.118,-.173),(0,j*13-8,0)):
            box(0,0,0,.301,.121,.358,[teal,sea][j],.029,F)
            for i in S:band(0,i*.024,.181,.241,.011,bone)
    collide(1.742,.691,1.17)
    with b.far(),b.at(k=(1.52,1,1)):
        disk(0,0,0,.647,.623,oak,12,P)
        ring(0,.626,0,.574,.572,bone,12)
def screen():
    # Contiguous landscape in the flat cloth's coordinates, folded at hinges.
    for i in (-1,0,1):
        with b.at((i*.621,0,.141*abs(i)),(0,-i*25,0)):
            for j in S:
                box(j*.284,.996,0,.083,1.992,.079,nut,.012)
                box(j*.284,.087,0,.091,.097,.088,brass)
            panel(0,1.867,0,.621,.293,.078,oak,.092)
            box(0,.251,0,.568,.109,.075,oak)
            box(0,1.036,0,.507,1.491,.042,'efb26e',l=F)
            for k in S:
                with b.at(k=(1,1,k)):
                    gem(0,1.895,.044,.379,.121,nut)
                    gem(0,1.895,.046,.164,.079,brass)
                    band(0,1.693,.023,.488,.033,rust)
                    if i==0:
                        sun(0,1.348,.024,.214,red,16)
                        sun(.037,1.376,.025,.16,'ffdf8f',16)
                    for u in range(5):
                        x=-.208+.104*u
                        h=.81+.3*sin(3*i+.8*u)
                        art([(x-.047,h),(x+.047,h),(x+.052,h+.027),(x-.067,h+.027)],.026,bone)
                    for j,(c,h) in enumerate([(rust,.796),(lilac,.59),(blue,.412)]):
                        for u in range(3):
                            x=-.25+u/6
                            def crest(t):return h+.091*cos(t*1.7+i*5.1+j*4)+.044*sin(t*5.1)
                            art([(x,.296),(x+1/6,.296),(x+1/6,crest(u+1)),(x,crest(u))],.027+j*.002,c,F)
                    if i:
                        x=i*.127
                        line(x,.33,x*.46,1.456,.037,.034,ink)
                        for j in range(6):
                            y=.655+j*.134;f=(-1)**j
                            a=x*(1.16-y*.45);d=a-.172*i if f==1 else a+.115*i
                            line(a,y,d,y+.123,.038,.021,ink)
                            for m in range(3):
                                gem(d+(m-1)*.039,y+.123+.045*(m%2),.04,.085,.087,teal)
                    else:
                        for j in range(3):
                            x=-.119+.111*j;y=1.25+.134*sin(2*j)
                            for s in S:art([(x,y),(x+s*.054,y+.056),(x+s*.023,y+.013)],.041,ink)
            with b.far():
                box(0,1.106,0,.641,1.795,.077,'d89463')
                box(0,.494,.04,.622,.399,.014,blue)
                if i:band(i*.282,.994,.047,.067,1.988,nut)
    collide(1.837,1.928,.303)
def clock():
    slab(0,.093,0,.742,.186,.559,nut)
    slab(0,.212,0,.679,.079,.514,honey)
    box(0,.933,-.026,.549,1.413,.369,oak,.029)
    panel(0,.94,.166,.429,1.174,.047,nut,.121)
    panel(0,.94,.196,.365,1.104,.027,ink,.119)
    for i in S:
        x=.266*i
        box(x,.92,.142,.083,1.306,.107,nut)
        for y in (.298,1.49):box(x,y,.146,.108,.091,.127,brass)
    rod((0,1.498,.22),(-.036,.673,.22),.018,brass)
    with b.at((-.036,.665,.224),(90,0,0)):
        lat(0,0,0,[(.13,0),(.146,.038),(.097,.067)],brass,12,G)
    star(-.036,.665,.293,.09,nut)
    slab(0,1.571,0,.746,.116,.517,honey)
    panel(0,1.941,0,.695,.722,.436,nut,.093)
    with b.at((0,1.959,.211),(90,0,0)):
        disk(0,0,0,.322,.061,brass,16)
        disk(0,.057,0,.283,.021,bone,16,P)
    for i in range(12):
        with b.at((0,1.959,.293),(0,0,i*30)):
            gem(0,.231,0,.038,.083 if i%3==0 else .052,blue)
    for i,a in enumerate([55,-71]):
        with b.at((0,1.959,.296+i*.004),(0,0,a)):
            art([(-.023,0),(0,.137+i*.077),(.023,0),(0,-.073)],0,ink)
    sun(0,1.959,.305,.026,red)
    with b.detail():
        loop(0,1.959,.294,.263,.006,honey,24)
        chip(0,1.627,.261,.616,light)
    slab(0,2.321,0,.811,.113,.555,oak,.059)
    b.extr([(-.343,2.37),(0,2.55),(.343,2.37)],.416,P,nut)
    gem(0,2.433,.211,.212,.093,brass)
    for i in S:lat(.323*i,2.376,0,[(.054,0),(.078,.077),(.012,.177)],brass,7)
    with b.at(r=(0,180,0)):
        panel(0,.921,.212,.426,1.154,.031,nut,.051)
        for i in S:band(0,1.943+.231*i,.221,.52,.04,oak)
    collide(.676,2.368,.481)
    with b.far():
        box(0,1.111,0,.557,2.222,.421,oak)
        box(0,1.958,0,.719,.779,.458,nut)
        box(0,.117,0,.748,.234,.533,nut)
        with b.at((0,1.949,.229),(90,0,0)):disk(0,0,0,.291,.041,bone,8,P)
        b.extr([(-.342,2.341),(0,2.548),(.342,2.341)],.419,P,nut)
rest=[bed,wardrobe,armchair,rug_round,rug_long,plant,lantern_floor,bath,screen,clock]
groups=dict(hall=hall,shop=shop,rest=rest)
def interiors(clear,take,light,camera,shoot,sky,sc):
    import bpy
    # Back wall at 2.25. Coordinates in Blender space for the review stage.
    def setpiece(x,y,z,w,d,h,c,bevel=.008):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
        o=bpy.context.object
        for v in o.data.vertices:
            v.co.x*=w;v.co.y*=d;v.co.z*=h
        mat=bpy.data.materials.get(c) or bpy.data.materials.new(c)
        mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*hexc(c),1);o.data.materials.append(mat)
        if bevel:
            m=o.modifiers.new('edge','BEVEL');m.width=bevel;m.segments=1
    def put(n,x,y,angle=0,h=0):
        for o in take(n):
            o.location=(x,y,h);o.rotation_mode='XYZ';o.rotation_euler.z=radians(angle)
    def stage(key,items,eye,target,lens,embers=()):
        if 'pick' in args and key not in args:return
        clear();sky((.135,.18,.35))
        sc.cycles.samples=6 if 'draft' in args else 10
        w=800 if 'draft' in args else 1280
        setpiece(0,2.38,2.15,24,.26,4.3,'675766')
        setpiece(0,2.29,.522,24,.13,1.046,'412738')
        for h in (.09,1.03,3.34,3.56):setpiece(0,2.206,h,24,.094,.107,'794338')
        for j in range(-8,9):
            setpiece(j*1.563,2.206,2,.128,.102,4,'4a2931')
            setpiece(j*1.563,2.192,3.226,.241,.159,.138,'8f5145')
        for j in range(30):
            setpiece(0,2.062-j*.347,-.051,24,.345,.099,['865246','774840','84534b','76423e'][j%4])
        for item in items:put(*item)
        light((-3.5,-1.6,4.1),(0,.4,.2),415,(1,.696,.414),3.7)
        light((3.6,-1.2,3.4),(0,.4,1),336,(.57,.755,1),2.8)
        light((.12,1.87,3.65),(0,.5,.1),290,(1,.614,.305),2.5)
        for p,energy in embers:
            d=bpy.data.lights.new('warm','POINT');d.energy=energy;d.color=(1,.37,.08);d.shadow_soft_size=.28
            o=bpy.data.objects.new('warm',d);sc.collection.objects.link(o);o.location=p
        camera((*eye,1.62),target,lens)
        shoot('room_'+key,w,int(w*.64))
    feast=[('table_long',0,-.12,-5),('hearth',-.51,1.569),('banner',1.66,2.014,0,.586),('harp',1.93,1.174,-11),('barrels',-2.878,1.245,8),('rug_long',0,-.12,85),('chandelier',-.12,.471,0,3.487)]
    stage('feast',feast,(1.7,-4.362),(0,.463,1.635),27,[((-.51,.96,.797),106),((.467,.165,2.656),65)])
    stage('supper',feast,(-.973,-1.843),(-.09,.029,.944),30,[((-.51,.96,.797),91)])
    stage('taproom',[('table_round',-1,-.568),('bar',1.45,.997),('trophy',-1.432,1.931,0,1.207),('barrels',-1.756,1.355),('lantern_floor',-2.877,.355)],(-1.852,-3.99),(-.396,.194,1.013),26,[((-2.877,.122,1.235),82)])
    stage('study',[('desk',-.227,-.212,-7),('shelf_books',-.226,1.845),('globe',1.294,.482,-16),('armchair',-1.637,.862,14),('clock',1.292,1.821),('plant',-2.629,1.309)],(1.203,-2.955),(-.064,.504,1.143),26,[((.391,-.153,1.272),41)])
    stage('market',[('shelf_goods',-1.73,1.83),('shelf_jars',0,1.827),('postbox',2.08,1.741),('scales',-.527,-.15,-5),('rug_long',.628,-.566,90)],(1.133,-3.486),(.187,.45,1.097),25)
    stage('atelier',[('loom',-1.802,1.47,11),('workbench',.37,1.458),('anvil',.416,-.11,13),('barrels',2.417,1.21),('shelf_goods',-3.574,1.842)],(-1.19,-3.062),(-.397,.558,.966),27)
    stage('suite',[('bed',-.533,.864),('wardrobe',1.315,1.61),('chest_open',1.36,-.692,-16),('rug_long',.09,-.986,81),('lantern_floor',-1.77,1.349),('screen',-3.22,1.531,23)],(-.628,-3.987),(-.132,.173,1.06),28,[((-1.69,1.104,1.214),87)])
    stage('cat',[('chest_open',.21,-.454,-7),('armchair',-1.093,.322,19),('rug_round',0,-.45),('clock',.29,1.764),('shelf_books',-1.548,1.83),('plant',1.48,.464)],(-.643,-2.037),(.114,-.314,.687),36)
    stage('baths',[('bath',-.41,-.187,8),('screen',.176,1.175,-8),('plant',-1.519,.857),('lantern_floor',1.604,.511),('rug_round',-.265,-.323),('wardrobe',-3,1.511)],(.699,-3.36),(-.069,.201,.82),30,[((1.579,.316,1.222),88)])
def audit():
    """Read back exported streams, including the quantized/welded index buffer."""
    import json,struct
    for jobs in groups.values():
        for f in jobs:
            name=f.__name__
            with open(f'{GAME}/models/rm_{name}.glb','rb') as src:raw=src.read()
            n=struct.unpack_from('<I',raw,12)[0]
            doc=json.loads(raw[20:20+n])
            def read(i):
                a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
                return np.frombuffer(raw,{5126:'<f4',5125:'<u4',5121:'u1'}[a['componentType']],offset=28+n+v['byteOffset'],count=v['byteLength']//(1 if a['componentType']==5121 else 4)).reshape(a['count'],-1)
            counts={};pos=[];bad=0;flipped=0
            for node in doc['nodes']:
                k=node['name']
                if 'mesh' not in node:continue
                for prim in doc['meshes'][node['mesh']]['primitives']:
                    ix=read(prim['indices']).reshape(-1,3)
                    counts[k]=counts.get(k,0)+len(ix)
                    attr={key:read(j) for key,j in prim['attributes'].items()}
                    assert all(np.isfinite(u).all() for u in attr.values())
                    p=attr['POSITION'][ix];a=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
                    bad+=int((np.linalg.norm(a,axis=1)<1.e-9).sum())
                    if k=='col':assert len(ix)==12 and len(attr['POSITION'])==8
                    else:
                        flipped+=int(((a*attr['NORMAL'][ix].mean(1)).sum(axis=1)<-1.e-8).sum())
                    if k in ('mesh','det'):pos.append(p)
            assert ('col' in counts)==(f not in (banner,trophy,rug_long,rug_round))
            count=counts['mesh']+counts.get('det',0)
            assert 300<=count<=3000 and 0<counts['far']<200
            p=np.concatenate(pos);lo=p.min((0,1));hi=p.max((0,1))
            assert abs((hi if f==chandelier else lo)[1])<.0001 and max(abs((lo+hi)[[0,2]]))<.0001
            assert not bad and not flipped
            print(f'AUDIT {name:15s} {count:4d}/{counts["far"]} {hi-lo} degenerate={bad} reversed={flipped}',flush=True)
if __name__=='__main__':
    for group,jobs in groups.items():
        run(group,jobs)
    if 'audit' in args:audit()
    if any(t.startswith('see') or t in ('sheets','rooms') for t in args):review(groups)

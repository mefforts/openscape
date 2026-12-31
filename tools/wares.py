"""The Seven Shops. Blender -b --factory-startup --python wares.py [-- build check proofs ranges --night --far lineup]
Same Y-up millimetre workbench and Cycles studio as the boss rewards.
"""
import os,sys,json
sys.dont_write_bytecode=True
from pathlib import Path
from math import sin,cos,pi,radians
import numpy as np
import bpy
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT)]
from kit import rot
# The two supplied libraries are archived one level above tools.
argv=sys.argv
args=argv[argv.index('--')+1:] if '--' in argv else []
sys.argv=[argv[0],'--','wares']
import trophies as t
from trophies import box,rod,tube,line,lat,ball,gem,disc,hoop,plate,cut,jewel,mirror
from wear import hoop as spun
sys.argv=argv
t.ROOT=ROOT
t.PIC=ROOT/'pictures'
t.CACHE=ROOT/'.cache'
t.OUT=ROOT/'game/models'
os.environ['OPTIX_CACHE_PATH']=str(t.CACHE)
O=(0,0,0)
S=(-1,1)
M='brushed';P='paint';W='fabric';H='leather'
ink='1b1934'; coal='30203a'; cream='ffedc1';ice='bffaff';gold='ffb63e';pale='ffdb78';bronze='ae4c27';brown='693447'
navy='203455';blue='2257aa';lagoon='0e909d';teal='0b545e';mint='4cffe3';pink='ff5390';red='e2303c';wine='90223b';orange='ff6724'
def spin(rows,c,n=16,z=0,l=M,**kw):
    spun(b,rows,c,n,z,l,**kw)
def pin(p,q,r,c=gold,n=5,l=M):
    rod(p,q,r,c,n=n,l=l,cap=False)
def facet(points,c,l=P,e=0):
    b.poly(points,[tuple(range(len(points)))],l,c,emit=e,orient=False)
def badge(x,y,z,w,h,c=gold,d=6):
    jewel(x,y,z,w,h,d,c)
def band(c=teal,y=125):
    spin([(116,y,160),(155,y+2,192),(164,y+12,202),(161,y+55,202),(165,y+62,204),(152,y+71,192),(125,y+66,170),(116,y,160)],
         [ink,bronze,c,gold,pale,bronze,ink],16,-12)
def harness():
    box((43,-149,-70),(140,249,140),brown,14,H)
    for x in [0,82]:
        box((x,-161,-31),(32,255,82),'b3502c',0,H)
        box((x,-232,-29),(42,28,87),gold)
def perch(c):
    with b.at((52,67,0),(0,0,-9)):
        spin([(84,-53,94),(143,-39,147),(143,-22,147),(120,35,132),(70,74,92),(1,82,2)],[ink,gold,c,c,teal],9)
# The hatter. The skep coils are sections of a single spun shell.
def hive():
    profile=[(112,134,168),(206,136,241),(212,150,249),(205,164,238),(181,167,218)]
    cols=[brown,'d27621',pale,bronze]
    for j,r in enumerate([199,193,178,153,113,65]):
        y=167+j*52
        q=r+max(0,3-j)*11
        profile.extend([(r,y+13,q),(r-1,y+34,q-1),(r-22,y+52,q-23)])
        cols.extend(['cd661b','ffb327' if j%2==0 else 'ff9823','ffce58'])
    profile.append((1,482,1));cols.append(gold)
    spin(profile,cols,12,-8,W)
    spin([(182,177,218),(204,181,237),(203,216,237),(186,220,222)],[teal,'178660',teal],14,-8,W)
    with b.at((0,264,216),(-10,0,0)):
        for z,w,c in [(0,62,bronze),(7,49,ink)]:
            plate([(-w,-41),(w,-41),(w,10),(.74*w,42),(0,53),(-.74*w,42),(-w,10)],z,16,c,P)
        box((0,-40,22),(142,15,64),gold,6)
    for a,y,z,r in [(1,392,85,11),(-1,312,-54,-14),(1,205,-207,-21)]:
        x=a*(289 if y>250 else 239)
        line([(a*104,y-71,z*.51),(x*.86,y-60,z*.92),(x,y,z)],3.9,ink,4)
        with b.at((x,y,z),(0,a*30,r),(-a,1,1)):
            with b.at(r=(0,0,-90)):
                lat([(-56,0),(-35,26),(-18,30),(0,32),(21,30),(32,21)],[ink,gold,ink,gold,ink],7,P,smooth=True)
            ball((35,3,0),28,coal,7,3)
            for s in S:
                ball((47,10,s*19),7,cream,5,2)
                ball((-9,35,s*17),(17,35,13),ice,5,3,P,.21,(s*30,0,32))
    for a,h in [(53,41),(62,20),(-34,29)]:
        with b.at((0,0,-8),(0,a,0)):
            tube([(0,225,190,14),(0,202,218,10),(0,210-h,220,8)],gold,5,P,.14)
    with b.at((0,0,-8),(0,180,0)):
        for x in [-44,0,44]:
            jewel(x,202,235-abs(x)*.12,23,27,9,bronze,pale)
def brim():
    def curl(x,y,z,t):
        return x,y+max(0,abs(x)-261)*.25+25*cos(t)+6*sin(3*t),z
    spin([(119,151,164),(391,148,327),(474,158,387),(483,176,392),(474,186,387),(251,183,241),(158,178,205)],
         [brown,'e09535',red,pale,'ffca66',gold],24,l=W,warp=curl)
    spin([(157,139,199),(193,154,214),(182,225,203),(161,288,181),(143,312,172),(1,316,1)],
         ['ce7524',wine,'eaa144','ffca66',gold],16,-4,W)
    # gingham overhang with the cloth tucked up at the outer corners
    for j in range(-6,6):
        def edge(i,k):
            t=i*pi/22
            r,h,d=[(209,189,222),(303,194,299),(478,194,391),(490,138,400),(489,92+8*(i%2),399)][k]
            return curl(-r*sin(t),h,-d*cos(t),t+pi)
        for k in range(4):
            c=[[cream,'ff9a92'],['ff9a92',red]][j%2][k%2]
            pts=[edge(j,k),edge(j+1,k),edge(j+1,k+1),edge(j,k+1)]
            facet(pts[::-1],c,W);facet(pts,c,W)
    for i in range(-6,6):
        def check(j,k):
            a=j*pi/24
            return curl((464+k*18)*sin(a),[188,174,154][k],(381+k*9)*cos(a),a)
        for k in (0,1):
            col=[cream,'ff8790',red][k+i%2]
            facet([check(i,k+1),check(i+1,k+1),check(i+1,k),check(i,k)],col,W)
    with b.at((-265,214,92),(0,-21,-7)):
        for y,c,s in [(14,'ee9933',159),(32,'7bbc32',183),(45,wine,165),(59,'ffbe20',183),(76,'ffde87',163)]:
            with b.at((0,y,0),(0,y%17,0)):
                b.prism([(-s*.5,-85),(s*.5,-85),(0,101)],-10,10,W if c==wine else P,c)
        rod((0,68,0),(0,146,0),5,brown,n=5)
        ball((0,120,0),(29,24,27),'78ad30',7,3)
    with b.at((276,168,-65),(0,0,6)):
        lat([(0,41),(11,48),(122,48),(148,25),(181,21),(185,28),(199,28),(202,19),(218,17)],
            [teal,lagoon,teal,lagoon,gold,pale,teal,'ce7950'],9,P,smooth=True)
        rod((0,38,0),(0,92,0),49,cream,n=9,l=W)
        jewel(0,65,49,19,24,6,red,orange)
    for x,z,s in [(270,112,1),(-225,-110,.83)]:
        with b.at((x,202 if z>0 else 176,z),k=s):
            ball((0,45,0),(64,63,60),red,9,5)
            rod((0,91,0),(-12,135,0),7,brown,n=5)
            gem((14,120,0),(32,13,17),'54b540',r=(0,0,27))
    for a in (0,180):
        with b.at((0,0,-4),(0,a,0)):jewel(0,220,208,38,32,11,gold,pale)

# High pass. The snowline is cut into the rock, with one wandering traverse.
def peak():
    with b.at((0,168,152),(-4,0,0)):
        lat([(-9,164,146),(0,194,167),(14,195,166),(21,162,148)],[ink,red,'ef5639'],12,P,smooth=True)
    spin([(124,134,158),(179,145,197),(196,155,216),(195,206,218),(179,245,213),(143,279,197)],
         [navy,blue,'186993',ice,navy],16,-8,W)
    def crag(x,y,z,r,h,d,n):
        with b.at((x,y,z)):
            pts=[]
            for i in range(n):
                a=2*pi*i/n;rad=r*(1+.13*sin(i*4))
                pts.append(np.array([rad*sin(a),0,rad*cos(a)]))
            for i in range(n):
                def ridge(k):
                    u=pts[k%n]
                    tip=np.array([d,h,-r*.22])
                    a=.29+.26*((k%n)%2)+.07*cos(k*8)
                    return (u,u*(1-a)*1.14+tip*a,u*.19+tip*.84,tip)
                v,w=ridge(i),ridge(i+1)
                for j,palette in enumerate([['30639a','214784','4e8dc1'],['8ad8ff','e3ffff','b2edff'],['e0ffff','c5fdff','e8ffff']]):
                    facet([v[j],w[j],w[j+1],v[j+1]] if j<2 else [v[j],w[j],v[j+1]],palette[i%3])
    crag(-27,203,6,211,305,11,12)
    crag(111,203,-47,112,212,31,8)
    crag(-134,203,-1,90,167,-34,7)
    rod((-16,464,-41),(-16,582,-41),5,ink,n=5)
    plate([(-16,580),(-122,558),(-16,533)],-41,7,red,W)
    trail=[(-156,264,130),(-53,313,160),(52,372,101)]
    for i,(x,y,z) in enumerate(trail):
        with b.at((x,y,z),(0,8,14)):
            ball((0,27,0),(20,27,17),[red,orange,red][i],6,3,W)
            ball((0,56,0),18,gold,6,3)
            ball((5,55,11),(14,9,9),ink,5,3)
            for s in S:
                pin((s*7,15,0),(s*19,-5,-27),7,navy)
                pin((s*14,35,0),(s*29,31+s*17,-15),6,red)
            pin((32,60,-18),(26,-19,-43),3,coal)
        if i:
            p=trail[i-1];line([(p[0],p[1]+29,p[2]+12),(x-55,y-21,max(z,p[2])+14),(x,y+29,z+12)],4,orange,5,W)

    for a in range(0,360,45):
        with b.at(r=(0,a,0),k=1):
            jewel(0,181,218-20*abs(sin(radians(a))),18,24,10,cream,pale)
    for x,y,z,h in [(75,229,-147,102),(132,212,-118,82),(-131,214,-136,115),(-80,225,-154,80),(-177,227,72,70)]:
        with b.at((x,y,z)):
            lat([(-24,24),(10,42),(h*.6,17)],teal,6,P)
            lat([(h*.27,34),(h*.56,29),(h,0)],['138279',ice],6,P)
    with b.at((0,179,-218)):
        jewel(0,0,0,56,34,12,navy,red)
        jewel(0,0,-7,24,24,12,pale,cream)
def prism():
    band('a95420')
    spin([(150,186,196),(132,250,193),(66,305,91),(1,320,1)],[navy,'163875',blue],12)
    palette=[('39dddf','1078ab'),('ff5f94','9a236e'),('ff9833','d7372b'),('5083ff','4427a9'),('43ecb3','086480'),('f560c0','8a3593')]
    for j in range(12):
        k=min(j,12-j);a=j*pi/6
        x,z=148*sin(a),192*cos(a)-12
        hi,lo=palette[k%6]
        with b.at((x,176,z),(21+(j%2)*6,j*30,0)):
            h=[358,184,297,143,245,160,285][k];w=52 if j%2==0 else 39
            v=[(-w*.68,-8,0),(w*.68,-8,0),(w,h*.67,0),(-w*.26,h,0),(-w,h*.81,0),(0,h*.54,37),(0,h*.61,-27)]
            for i,c in enumerate([lo,hi,ice,'d7fcff',lo]):
                b.poly(v,[(i,(i+1)%5,5)],P,c,emit=.16)
                b.poly(v,[(i,(i+1)%5,6)],P,hi if i%2 else lo,emit=.1)
            cut([(-w*.74,0),(w*.74,0),(w*.56,49),(0,84),(-w*.56,49)],12,24,bronze,gold)
            jewel(0,24,36,16,26,7,hi,ice,.25)
            jewel(-w*.24,h*.67,20,7,28,10,cream,ice,.46)
            pin((-w*.68,5,0),(-w,h*.81,0),4,pale,4)
        with b.at((0,0,-12),k=(1,1,1.23)):
            with b.at(r=(0,30*j+15,0)):
                jewel(0,161,159,27,28,9,gold,pale)
                jewel(0,161,165,13,17,7,teal,mint)
    spin([(154,128,198),(169,137,206),(169,148,206),(157,151,199)],[bronze,gold,pale],16,-12)

    with b.at((0,184,200)):
        jewel(0,21,11,55,69,28,gold,pale)
        jewel(0,19,25,36,52,23,teal,mint,.28)
        jewel(0,24,44,11,26,7,cream,ice,.54)
def globe():
    band(blue,117)
    # Open meridians above the eye line, flanked by the two pivot bearings.
    for a in (0,59,121):
        hoop((0,152,-11),216,13,gold,14,5,r=(0,a,0),arc=(-6,186))
    hoop((0,190,-11),247,14,bronze,18,5,r=(84,22,0))
    hoop((0,193,-11),254,8,pale,18,4,r=(84,22,0))
    for s in S:
        box((s*178,155,-10),(83,29,38),bronze)
        disc((s*217,154,-9),39,34,bronze,8)
        disc((s*217,154,11),29,16,gold,9)
        jewel(s*217,154,23,16,20,8,teal,mint)
    for j in [1,2,3,4,5]:
        with b.at((0,0,-12),k=(1,1,1.24)):
            with b.at(r=(0,60*j,0)):
                jewel(0,155,161,20,29,8,gold,pale)
    jewel(0,407,-11,30,63,24,gold,pale)
    jewel(0,410,-11,54,16,20,gold,pale)
    with b.at((169,183,188),(0,39,6)):
        lat([(-19,61,21),(-10,85,37),(21,116,47),(32,123,48),(38,94,35)],[ink,teal,gold,bronze],8)
        rod((0,28,0),(0,223,0),6,brown,n=5)
        plate([(0,224),(-80,210),(0,196)],0,6,red,W)
        for s in S:
            with mirror(s):
                cut([(2,57),(107,51),(2,190 if s>0 else 155)],0,27,cream,'ffbe61',W)
        jewel(39,87,22,14,22,12,red,orange)

def pot():
    # Two matching bascinets, meeting at their crowns.
    for top in [False,True]:
        with b.at((0,608 if top else 58,-9),(0,0,180 if top else 0),.81 if top else 1):
            spin([(124,83,169),(169,91,208),(179,108,218),(171,122,211),(169,207,213),(151,258,191),(96,294,129),(46,307,64),(1,311,1)],
                 [ink,bronze,gold,'4d6185','8394ad','a5bed6',gold,navy],14)
            with b.at((0,0,0),k=(1,1,1.28)):
                for s in S:
                    with mirror(s):
                        for i in range(4):
                            a=i*pi/10
                            def visor(r,h,t):return r*sin(t),h,r*cos(t)
                            for y,u,r,c in [(150,192,174,ink),(192,211,179,gold),(121,150,177,'76899f')]:
                                facet([visor(r,y,a),visor(r,y,a+pi/10),visor(r,u,a+pi/10),visor(r,u,a)],c,M)
                        with b.at((172,176,0),(0,90,0)):
                            disc(O,34,26,gold,8)
                            badge(0,0,16,21,23,red,9)
            jewel(0,169,225,34,70,21,bronze,gold)
            for s in S:
                with mirror(s):
                    for a in (26,50):
                        with b.at(k=(1,1,1.26)):
                            with b.at(r=(0,a,0)):
                                jewel(0,237,160,9,10,9,gold,pale)
            for s in S:
                with mirror(s):
                    for j in range(3):
                        with b.at((0,0,0),k=(1,1,1.28)):
                            with b.at(r=(0,12+j*11,0)):
                                jewel(0,134,178,8,15,9,ink,coal)
            with b.at(r=(0,180,0)):
                jewel(0,182,211,34,53,11,bronze,gold)
                jewel(0,182,218,18,30,8,wine,red)
    rod((0,491,-9),(0,517,-9),134,brown,n=12,l=H)
    tube([(0,475,-9,15),(5,568,-9,14),(-36,625,-6,10),(-44,661,0,9)],'448538',7,P)
    for s in S:
        gem((4+s*63,572,-12),(81,29,37),'66bb35' if s>0 else '13a358',r=(0,0,s*24))
    with b.at((-44,670,0),(-17,-14,12)):
        for i in range(8):
            with b.at(r=(0,0,45*i)):
                ball((0,61,0),(35,53,24),orange if i%2 else 'ffae18',6,3)
        ball((0,0,15),(52,52,33),gold,9,4)
        ball((0,0,36),(35,35,18),brown,7,3)

hats=[hive,brim,peak,prism,globe,pot]
def build(group,items):
    for fn in items:
        global b
        t.fresh();b=t.b
        fn()
        key='wr_'+group+'_'+fn.__name__
        t.save(key,dict(h=.064,b=.103,s=.048)[group])
def wear(key,yaw,pose=0,far=False):
    a=rot(0,yaw)
    yield from t.item('hero',yaw,pose=pose)
    for s in S if key[3]=='s' else [1]:
        p=dict(h=(0,1.58,0),s=(.195*s,1.435,0),b=(0,1.4,-.17))[key[3]]
        yield from t.item(key,yaw,a@p,k=(s,1,1),far=far)
def proofs(group,items,label):
    names=['wr_'+group+'_'+f.__name__ for f in items]
    angles=dict(h=[(-22,9),(105,13),(175,9)],b=[(160,9),(90,12),(-12,9)],s=[(-32,13),(-95,7),(154,15)])[group]
    closeups(group,names,angles,label)

# Painted runners curl away from the rider. A strapped roll doubles as a bumper.
def sledge():
    harness()
    with b.at((57,-50,-164),(0,180,-8)):
        for s in S:
            x=156*s
            path=[(x,-359,84),(x,216,84),(x,273,70),(x,311,31),(x,314,-16),(x,288,-46),(x,250,-44)]
            tube([(*p,22) for p in path],[bronze,orange,red,red,red,wine,bronze],8,P,sq=.63)
            line([(x,y,z+19) for x,y,z in path[:4]],7,pale,5)
            gem((x,250,-44),26,gold)
            for y in (-261,42,187):
                box((x,y,27),(33,43,116),brown,0,H)
                disc((x,y,85),14,9,gold,6)
        for y in [-265,39,186]:
            box((0,y,-23),(352,35,26),bronze,0,M)
        for i in range(-2,3):
            box((i*57,-50,0),(55,545+13*(2-abs(i)),34),[red,'c42035',wine][abs(i)],8,P)
            for y in (-279,190):disc((i*57,y,16),8,10,gold,6)
        for y in [-127,140]:
            box((0,y,18),(287,24,14),navy)
            box((0,y,25),(287,7,6),ice)
        for a in range(6):
            with b.at((0,10,22),(0,0,a*60)):
                jewel(0,55,0,15,63,8,cream,ice)
                for s in S:
                    with mirror(s):
                        cut([(0,55),(36,86),(32,65),(0,38)],1,6,ice,cream)
        jewel(0,10,32,26,34,11,gold,pale)
        with b.at((0,-240,102),(0,0,90)):
            lat([(-220,46),(-208,68),(-197,78),(197,78),(208,68),(220,46)],['15968a',mint,'188c85',mint,'15968a'],12,W,smooth=True)
            for s in S:
                rod((0,96*s,0),(0,135*s,0),83,brown,n=12,l=H)
                box((0,116*s,82),(53,49,16),gold)
                box((0,116*s,92),(32,25,8),brown)
                rod((0,166*s,0),(0,182*s,0),80,cream,n=12,l=W,cap=False)
                rod((0,219*s,0),(0,225*s,0),32,teal,n=10,l=W)
        rod((147,96,6),(172,463,6),7,navy,n=6)
        gem((172,461,6),19,gold)
        with b.at((169,443,6),(0,-14,-4)):
            plate([(0,0),(166,-51),(0,-98)],0,9,'ff451f',W)
            jewel(40,-47,6,24,30,5,cream,pale)

def kite():
    harness()
    with b.at((89,22,-218),(0,180,3)):
        box((0,-103,-52),(119,228,118),navy,13)
        rod((0,-242,3),(0,218,3),14,bronze,n=7)
        for s in S:
            with mirror(s):
                # Each sail has two fabric skins and a raised bamboo ridge.
                edge=[(0,213,2),(99,124,14),(281,269,-19),(492,306,-56),(387,114,2),(230,-5,22),(74,-84,33),(178,-279,-6),(0,-168,12)]
                hub=np.array((80,54,100))
                for i,(p,q) in enumerate(zip(edge,edge[1:])):
                    p=np.array(p);q=np.array(q)
                    stops=[0,.16,.23,.58,.68,1]
                    cols=[navy,cream,lagoon,mint,blue] if i in (1,2,3,4,5) else [ink,orange,red,wine,red]
                    if i==3:cols=[ink,gold,red,orange,wine]
                    if i==6:cols=[navy,gold,blue,teal,navy]
                    for (a,d),c in zip(zip(stops,stops[1:]),cols):
                        v=[p+(hub-p)*a,q+(hub-q)*a,q+(hub-q)*d,p+(hub-p)*d]
                        facet(v[::-1],c,W)
                        facet(np.array(v)-[0,0,4],c,W)
                for p,q in zip(edge,edge[1:]):pin(p,q,6,ink)
                pin(edge[3],hub,7,gold)
                for p in [edge[0],edge[5],edge[8]]:
                    pin(p,hub,6,cream)
                for i in (1,2,3,4,5):
                    p,q=np.array(edge[i]),np.array(edge[i+1])
                    c=.37*hub+.315*(p+q)
                    cut([c[:2]+v for v in [(0,24),(16,0),(0,-24),(-16,0)]],c[2]+4,15,pale,cream)
                facet([edge[0],hub,edge[-1]],navy,W)
                facet([edge[-1],hub,edge[0]],navy,W)
                pin(hub,edge[7],6,bronze)
                # Long doubled ribbons with a kick at the tip
                for j,col in enumerate([red,gold]):
                    seq=[(159,-242,0,25),(162,-323,12,30),(245,-383,56,24),(268,-464,71,18),(210,-551,52,9)]
                    seq=[(x-j*min(39,12+k*17),y+j*(12-23*k)+(s-1)*k*6,z+j*min(27,k*17),w-j*6) for k,(x,y,z,w) in enumerate(seq)]
                    for k,((x,y,z,w),(X,Y,Z,Wd)) in enumerate(zip(seq,seq[1:])):
                        v=[(x-w,y,z),(x+w,y,z),(X+Wd,Y,Z),(X-Wd,Y,Z)]
                        facet(v[::-1],col,W);facet(v,col,W)
                    for k in [1,3]:
                        x,y,z,_=seq[k]
                        for u in S:cut([(x,y),(x+u*45,y+19),(x+u*39,y-27)],z,9,lagoon if j else orange,pale,W)
        cut([(0,226),(66,167),(92,46),(0,-156),(-92,46),(-66,167)],66,63,ink,navy)
        for s in S:
            with mirror(s):
                cut([(10,134),(27,169),(55,185),(46,138)],101,14,gold,cream)
        jewel(0,189,87,29,72,45,bronze,gold)
        jewel(0,19,113,66,118,30,cream,gold)
        jewel(0,11,139,32,81,15,red,orange)
        for s in S:
            with mirror(s):
                gem((32,154,108),(12,15,10),ice,.26)
                line([(0,208,61),(78,52,98),(0,-149,63)],6,gold,5)

def maps():
    harness()
    with b.at((47,-63,-218),(0,180,-16)):
        lat([(-320,82),(-295,122),(-264,129),(106,144),(140,153),(170,153),(184,127)],
            [bronze,gold,'813d31','73324a',bronze,pale],14,H,smooth=True)
        for y,r in [(-252,132),(91,149)]:
            lat([(y-16,r-7),(y-13,r),(y+16,r),(y+21,r-8)],[bronze,gold,pale],14,M,smooth=True)
        for i,(x,z,y,a,c) in enumerate([(-69,-38,380,17,'ffc877'),(64,-23,322,-24,cream),(4,52,262,-3,'ffd794')]):
            with b.at((x,148,z),(-7 if i<2 else 11,0,a)):
                lat([(-21,42),(y-6,52),(y,49),(y,33),(y-42,32)],[c,pale,cream,'964729'],9,W,smooth=True,cap=False)
                rod((0,y-47,0),(0,y-41,0),33,brown,n=6)
                for h,r,col in [(y-38,52,bronze),(y-69,52,teal),(60,49,red)]:
                    rr=42+10*(h+21)/(y+15)
                    lat([(h-3,rr-1),(h,rr+2),(h+14,rr+2.6)],col,9,W,smooth=True,cap=False)
                jewel(0,y-115,50,19,38,5,bronze,red)
                jewel(0,y-115,53,8,18,5,cream,pale)
        # Fluted compass rose and a brass terrestrial on a bent bracket
        disc((0,-73,133),112,24,navy,10)
        hoop((0,-73,145),99,10,gold,11,4)
        for j in range(8):
            with b.at((0,-73,149),(0,0,45*j)):
                jewel(0,42,0,20,71 if j%2==0 else 34,12,orange if j==0 else gold,cream)
        gem((0,-73,170),25,mint)
        line([(-100,126,89),(-144,201,142),(-144,272,142)],14,bronze)
        with b.at((-144,287,142),(0,0,26)):
            ball(O,85,'0c949c',10,5,P)
            hoop(O,99,10,gold,13,4)
            for a in [0,90]:hoop(O,86,6,pale,11,4,r=(a,0,0))
            for s in S:gem((0,s*99,0),18,gold)
            cut([(-65,19),(-40,60),(-6,51),(-17,24),(-44,6)],62,18,gold,pale)
            cut([(4,14),(49,32),(70,-4),(40,-42),(19,-67)],64,22,gold,pale)

def jar():
    harness()
    with b.at((22,-76,-257),(0,180,0)):
        # Solid blown glass. Two-tone moths are set into its outer surface.
        tube([(0,-246,0,121),(0,-212,0,164),(0,-142,0,176),(0,96,0,176),(0,170,0,156),(0,202,0,103),(0,249,0,104)],
             ['177b96','58d9dc','245b9a','5341a0','928dea','83efff','2f819c'],16,P,.13)
        lat([(-260,100),(-255,143),(-236,165),(-211,169),(-197,160)],[ink,bronze,gold,teal],16,M,smooth=True)
        lat([(184,123),(194,131),(217,118),(224,122),(249,122),(259,104)],[bronze,gold,teal,ice,lagoon],14,M,smooth=True)
        lat([(247,92),(310,103),(322,96)],['ba5a35','ffb966'],12,H)
        hoop((0,345,0),54,11,gold,13,5)
        rod((0,315,0),(0,338,0),31,bronze,n=9)
        for a in [0,180]:
            with b.at(r=(0,a,0)):
                jewel(0,213,127,33,41,12,bronze,pale)
                jewel(0,213,138,16,25,6,teal,mint,.4)
                jewel(0,-225,169,26,29,8,teal,gold)
        for s in S:
            with mirror(s):
                line([(98,198,0),(154,166,0),(180,88,0),(180,-138,0),(151,-221,0)],12,gold,6)
                with b.at(r=(0,64,0)):
                    jewel(0,28,174,14,102,9,ice,mint,.55)
                    jewel(0,-95,174,8,16,5,ice,mint,.55)
        for a,y,k,r in [(0,14,1.15,-21),(-43,-115,.58,19),(37,105,.56,18),(122,-24,.88,32),(-127,39,.76,-15)]:
            with b.at((0,y,0),(0,a,0)):
                with b.at((0,0,174),(0,0,r),k):
                    for s in S:
                        with mirror(s):
                            cut([(4,1),(35,59),(93,81),(85,25),(51,-7)],-4,20,'ff973e','ffdc5a',P,.92)
                            cut([(4,5),(60,-11),(54,-47),(29,-72),(12,-31)],0,13,pink,orange,P,.73)
                            jewel(54,32,11,12,17,6,cream,pale,1.18)
                            pin((0,28,5),(22,54,4),3,pale,4)
                    jewel(0,-3,8,13,46,15,cream,pale,1.4)
        for a,y in [(-20,116),(-39,51),(28,-81),(16,-126),(-12,-108),(51,-26)]:
            with b.at(r=(0,a,0)):
                jewel(0,y,175,9,19,8,ice,mint,1.1)
backs=[sledge,kite,maps,jar]

# Shoulder pairs, drawn on +X. The same mesh is reflected at the other socket.
def flask():
    perch('713364')
    with b.at((122,195,0),(0,0,-17)):
        tube([(0,y,0,r) for y,r in [(-131,46),(-105,88),(-59,125),(-16,138),(1,139),(41,133),(82,112),(113,76),(125,43),(153,41)]],
             ['104086','278ec5','572776','cd385f','ff612d','ffad64','ef8fde','97e8fc','99edff',ice],14,P,.18)
        lat([(131,44),(137,57),(155,56),(161,39),(193,44),(201,39)],[bronze,gold,cream,'a04e27',gold],10)
        for a in (25,155):
            with b.at(r=(0,a,0)):
                plate([(-51,-3),(51,-3),(44,24),(23,43),(0,49),(-23,43),(-44,24)],138,6,'ffdd60',P,.84)
                for s in S:
                    with mirror(s):
                        cut([(16,-14),(92,11),(107,-27),(67,-45)],120,17,navy,'52276c')
                        jewel(0,-24-s*11,135,34 if s>0 else 17,5,10,pale,orange,.75)
                jewel(-61,58,105,12,34,11,ice,cream,.72)
                jewel(-43,82,100,6,8,6,ice,cream,.72)
        rod((0,-110,0),(0,-94,0),102,gold,n=12)
        with b.at(r=(0,90,0)):
            jewel(0,18,140,12,49,6,ice,cream,.56)
            jewel(23,49,130,7,17,6,ice,cream,.46)
            jewel(0,-54,128,22,10,11,'fb75a4',orange,.38)
        for a in (0,180):
            with b.at(r=(0,a,0)):
                jewel(0,144,56,15,24,8,bronze,pale)
    jewel(64,64,139,17,23,10,gold,pale)
def reel():
    perch(teal)
    with b.at((112,151,0),(0,14,-9)):
        with b.at(r=(90,0,0)):
            profile=[];colors=[]
            for j,c in enumerate([wine,red,orange,gold,mint,lagoon,blue]):
                y=-84+j*24
                profile.extend([(83,y),(94,y+7),(94,y+20)])
                colors.extend([c,c,c])
            spin(profile,colors,8,l=W)
            for s in S:
                with b.at(k=(1,s,1)):
                    lat([(76,95),(84,132),(106,132),(114,116)],[wine,gold,teal],9)
        for s in S:
            with b.at(k=(1,1,s)):
                for j in range(5):
                    with b.at(r=(0,0,j*72)):
                        jewel(0,68,115,27,48,7,red,orange)
                disc((0,0,122),46,24,bronze,8)
                gem((0,0,136),28,gold)
        box((27,21,141),(88,17,14),gold,r=(0,0,38))
        disc((60,46,160),17,43,red,7)
        line([(83,34,-78),(103,-13,16),(89,-36,85)],6,pale,5,W)
def caps():
    perch('233267')
    for x,y,z,k,a,c in [(107,220,5,1,-16,'179faf'),(47,136,72,.65,17,'cf297c'),(62,129,-85,.71,13,'8145db'),]:
        with b.at((x,y,z),(0,0,a),k):
            tube([(0,-158,0,35),(-11,-81,0,22),(0,-6,0,33)],[teal,'50d7c9',cream],6,P,.4)
            spin([(17,-16),(88,-7),(105,7),(103,20),(71,57),(37,72),(1,74)],[cream,ice,mint,(P,c,.44),(P,c,.39),(P,c,.44)],8,l=P)
            for j in range(4):
                with b.at(r=(0,j*90+20,0)):
                    gem((0,42,82),(16,12,10),ice,.95,4,(35,0,0))
    with b.at((124,293,5),(0,14,-13),1.17):
        ball((12,7,0),(65,15,24),orange,6,3)
        ball((60,25,0),21,gold,6,3)
        ball((0,38,0),(41,42,28),'fc6438',7,3)
        hoop((0,39,23),20,7,gold,7,4,arc=(-112,194))
        for s in S:
            pin((61,34,s*6),(73,62,s*17),4,brown,4)
            gem((73,62,s*17),9,ink)
def door():
    perch(navy)
    with b.at((96,116,115),(0,33,-10)):
        arch=[(-128,-96),(128,-96),(128,78),(113,125),(68,170),(0,195),(-68,170),(-113,125),(-128,78)]
        plate(arch,0,48,navy)
        plate([(x*.82,y*.88) for x,y in arch],26,18,wine,P)
        for i in range(-2,3):
            h=[162,145,106][abs(i)]
            box((i*40,(h-80)/2,37),(37,h+80,11),red if i%2==0 else 'b41d32',0,P)
        for s in S:
            with mirror(s):
                for p,q in [((118,-87),(118,74)),((118,74),(98,121)),((98,121),(57,161)),((57,161),(0,181))]:
                    pin((*p,33),(*q,33),17,'74869f',5)
                for y in (-55,83):
                    box((75,y,52),(95,25,16),ink)
                    jewel(34,y,59,26,22,6,bronze,gold)
                    disc((102,y,61),8,9,gold,6)
                box((118,-71,30),(38,47,54),'8598b1')
        jewel(0,73,50,42,57,18,bronze,gold)
        disc((0,64,70),24,27,gold,8)
        hoop((0,19,88),48,15,gold,12,6)
        jewel(0,172,46,27,42,11,gold,pale)
        jewel(0,172,54,12,24,9,teal,mint)
        box((0,-89,36),(269,20,43),gold)
        plate([(x*.80,y*.85) for x,y in arch],-24,10,teal)
        for r in (-32,32):
            box((0,62,-33),(20,203,10),bronze,r=(0,0,r))
        jewel(0,62,-41,26,39,11,gold,pale)
shoulders=[flask,reel,caps,door]
groups={'h':hats,'b':backs,'s':shoulders}
keys=['wr_'+g+'_'+fn.__name__ for g,fns in groups.items() for fn in fns]
def verify():
    from mathutils.bvhtree import BVHTree
    def tree(v,i):
        return BVHTree.FromPolygons(v.tolist(),i.tolist(),all_triangles=True)
    _,h,hi=next(t.read('hero'))
    arms=[]
    vp=next(t.item('hero'))[0]
    # The long tail of the red scarf is skinned with the upper torso.
    sc=(vp[:,2]<-.085)&(vp[:,0]<-.025)&(vp[:,1]>1.1)&(vp[:,1]<1.58)&(h['COLOR_0'][:,0]>h['COLOR_0'][:,2]*1.8)
    scarf=tree(vp,hi[sc[hi].all(axis=1)])
    # Distinguish the top shoulder armour (intentional overlap) from arm and gauntlet.
    for mode in range(4):
        v=next(t.item('hero',pose=mode))[0]
        mask=np.isin(h['JOINTS_0'][:,0],[5,6,7,11,12,13])
        mask&=h['POSITION'][:,1]<1.362
        arms.append(tree(v,hi[mask[hi].all(axis=1)]))
    # Two ends of a running arm swing. Rotate the skinned arms at their sockets.
    for phase in [-1,1]:
        v=vp.copy()
        for sign,j in [(1,5),(-1,11)]:
            at=np.array([sign*.195,1.435,0])
            wt=(h['WEIGHTS_0']*np.isin(h['JOINTS_0'],[j,j+1,j+2])).sum(1)[:,None]
            v+=wt*((vp-at)@rot(phase*sign*32,0,sign*10).T+at-vp)
        arms.append(tree(v,hi[mask[hi].all(axis=1)]))
    for key in keys:
        (node,d,f),=t.read(key)
        v=d['POSITION'];n=d['NORMAL'];q=v[f]
        assert node=='mesh' and len(f)<=dict(h=5000,s=3000,b=6000)[key[3]]
        assert all(np.isfinite(x).all() for x in d.values())
        glow=d['TEXCOORD_1'][:,1]
        assert glow.min()>=0 and glow.max()<=dict(h_hive=.21,h_prism=.54,b_kite=.26,b_jar=1.4,s_flask=.84,s_caps=.95,s_door=0).get(key[3:],0)+.0001
        assert d['COLOR_0'][:,:3].max()<=191 and (d['TEXCOORD_1'][:,0]>0).all()
        cross=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
        assert (np.linalg.norm(cross,axis=1)>1e-11).all()
        assert np.min(np.linalg.norm(n,axis=1))>.99
        assert (np.sum(cross*n[f].mean(1),axis=1)>=-1e-10).all()
        w,_,_,_,i=t.assemble(list(wear(key,0))[1:])
        tr=tree(w,i)
        hits=[len(tr.overlap(a)) for a in arms]
        assert not any(hits) and not tr.overlap(scarf),key
        print(key,'x'.join('%.3f'%r for r in np.ptp(v,axis=0)),len(f),'arm',hits,'scarf',len(tr.overlap(scarf)),'layers',np.unique(d['TEXCOORD_1'][:,0]))
        if 'islands' in args:
            graph=list(range(len(f)))
            def root(j):
                while j!=graph[j]:
                    graph[j]=graph[graph[j]];j=graph[j]
                return j
            for a,c in tree(v,f).overlap(tree(v,f)):
                graph[root(a)]=root(c)
            seen={}
            for j,points in enumerate(q):
                for p in points:
                    k=tuple(p.round(5))
                    if k in seen:graph[root(j)]=root(seen[k])
                    seen[k]=j
            islands={}
            for j in range(len(f)):islands.setdefault(root(j),[]).append(j)
            print(' smaller islands (mm)',[(len(s),np.rint(q[s].mean((0,1))*1000).astype(int).tolist()) for s in sorted(islands.values(),key=len,reverse=True)[1:]][:15])
from PIL import Image,ImageFont,ImageDraw
catalog=json.loads((ROOT/'tools/wares.json').read_text(encoding='utf-8-sig'))
assert set(catalog)=={k[3:] for k in keys} and len(catalog)==14
assert all(1<=len(d['name'].split())<=4 and 0<len(d['line'])<70 for d in catalog.values())
shops=['Hatter','Mountain outfitter','Glass blower','Kite maker','Map seller','Light catcher','Armourer']
order=['wr_'+id for id in catalog]
def font(file,sz):
    try:return ImageFont.truetype('C:/Windows/Fonts/'+file+'.ttf',sz)
    except OSError:return ImageFont.load_default(size=sz)
def ranges(keys,label,night=False):
    # Project sets of three perspective views to an orthographic contact sheet.
    # A focal length of 750 pixels is shared by all distances. Y=1.43 at centre.
    out=Image.new('RGB',(1758,58+395*len(keys)),(16,24,45))
    draw=ImageDraw.Draw(out)
    for dist,width,x0 in [(3,354,24),(8,136,1120),(25,60,1556)]:
        draw.text((x0+width*1.5,26),f'{dist} m',font=font('segoeuib',22),fill='#ffdd90',anchor='mm')
        tiles=[]
        # Keep the full figure in each optical projection before cropping.
        ht={3:748,8:268,25:100}[dist]
        for j,key in enumerate(keys):
            for k,yaw in enumerate([0,-90,180]):
                for v,n,c,u,i in wear(key,yaw,far=dist==25):
                    p=v-[0,1.43,0]
                    p[:,:2]*=750/(dist-p[:,2:])
                    p[:,0]+=(k-1)*width
                    p[:,1]+=((len(keys)-1)/2-j)*ht+{3:(205 if key[3]=='b' else 117 if key[3]=='s' else 85),8:32,25:10}[dist]
                    p[:,2]*=750/dist
                    tiles.append((p*.001,n,c,u,i))
        ob=t.studio_model('distance',*t.assemble(tiles));me=ob.data
        t.cam.location=(0,-30,0);t.cam.rotation_euler=(pi/2,0,0)
        w,h=3*width,len(keys)*ht
        t.cam.data.ortho_scale=.001*max(w,h)
        t.bg.inputs[0].default_value=(.13,.187,.38,1) if night else (.57,.71,1,1)
        t.bg.inputs[1].default_value=.48 if night else .63
        t.key.energy=.76 if night else 3.2;t.key.color=(.47,.62,1) if night else (1,.84,.66)
        t.rim.energy=1.72 if night else 4;t.fill.energy=.44 if night else .94
        t.sc.render.resolution_x=w;t.sc.render.resolution_y=h
        t.sc.render.filepath=str(t.CACHE/'distance.png')
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(me)
        im=Image.open(t.sc.render.filepath).convert('RGBA')
        for j,key in enumerate(keys):
            y0=j*395+58
            col=([27,37,59] if night else [99,122,150])
            draw.rectangle((x0,y0,x0+w-1,y0+387),fill=tuple(a+j%2*7 for a in col))
            sub=im.crop((0,j*ht,w,j*ht+min(ht,388)))
            out.paste(sub,(x0,y0+(388-sub.height)//2),sub)
            if dist==3:
                draw.text((x0+13,y0+10),key[3:],font=font('segoeuib',16),fill='white')
        del tiles
    out.save(t.PIC/(label+'.png'))
    out.thumbnail((1300,2050));out.save(t.CACHE/(label+'.png'))
def lineup():
    # Seven equal shop bays. Both rows use the same metre scale and floor.
    t.setup()
    t.sc.cycles.samples=16
    t.sc.view_settings.exposure=.12
    t.PIC=t.CACHE
    cell=600;w=7*cell;h=1350
    header=134
    canvas=Image.new('RGB',(w,header+h*2),'#18263c')
    D=ImageDraw.Draw(canvas)
    f=font('segoeuib',33);title=font('georgiab',44)
    for j,shop in enumerate(shops):
        x=j*cell+cell//2
        D.text((x,header//2-3),shop.upper(),anchor='mm',font=f,fill='#fdd489')
        if j:
            x-=cell//2
            D.polygon([(x,48),(x+12,67),(x,86),(x-12,67)],fill='#ca8543')
    for r,(indices,angles) in enumerate([([0,3,5,7,9,11,13],[-19,13,-16,-32,9,17,-18]),([1,2,4,6,8,10,12],[-13,166,-15,182,170,157,-21])]):
        el=6
        def row():
            for j,(ix,yaw) in enumerate(zip(indices,angles)):
                for v,n,c,u,i in wear(order[ix],yaw):
                    yield v+[(j-3)*1.2,0,0],n,c,u,i
            # Unused framing points keep the line of boots at the same height.
            bounds=np.array([[-4.2,-.27,0],[4.2,2.43,0]])@rot(el)
            yield bounds,np.tile([0,1.,0],(2,1)),np.ones((2,4)),np.zeros((2,2)),np.zeros((0,3),int)
        t.shoot('lineup_row',[(row(),el)],1,w,h,pad=1.)
        y=header+h*r
        canvas.paste(Image.open(t.CACHE/'lineup_row.png'),(0,y))
        for j,ix in enumerate(indices):
            name=catalog[order[ix][3:]]['name']
            D.text((j*cell+cell//2,y+h-60),name,anchor='mm',font=title,fill='#162239')
        D.line((0,y,w,y),fill='#f6d08a',width=4)
    t.PIC=ROOT/'pictures'
    canvas.save(t.PIC/'lineup.png')
    canvas.thumbnail((1850,1370));canvas.save(t.CACHE/'lineup.png')




def closeups(group,names,angles,label):
    # Keep triangles intact at the edge of the portrait by framing after render.
    def framed(name,a,e):
        low,high=-.18,2.52
        for v,n,c,u,i in wear(name,a):
            yield v,n,c,u,i
        yield np.array([[-.72,low,0],[.72,high,0]])@rot(e),np.tile([0,1.,0],(2,1)),np.ones((2,4)),np.zeros((2,2)),np.zeros((0,3),int)
    t.PIC=t.CACHE
    w,h=576,1080
    t.shoot('contact',[(framed(name,a,e),e) for name in names for a,e in angles],3,w,h,pad=1)
    im=Image.open(t.CACHE/'contact.png')
    y,H=dict(h=(33,452),b=(145,616),s=(180,402))[group]
    out=Image.new('RGB',(3*w,len(names)*H))
    for j in range(len(names)):
        out.paste(im.crop((0,j*h+y,3*w,j*h+y+H)),(0,j*H))
    t.PIC=ROOT/'pictures'
    out.save(t.PIC/(label+group+'.png'))
    out.thumbnail((1260,1750));out.save(t.CACHE/(label+group+'.png'))

def main():
    if not args or 'build' in args:
        for group,fns in groups.items():build(group,fns)
    if not args or 'check' in args:verify()
    if 'proofs' in args:
        t.setup()
        for group,fns in groups.items():proofs(group,fns,'close_')
    if 'ranges' in args:
        t.setup()
        for j in [0,1]:ranges(order[j::2],'distances_'+str(j+1))
    if '--night' in args or '--far' in args:
        t.setup()
        views=[(wear(key,163 if key[3]=='b' else -13,far='--far' in args),5) for key in order[::2]+order[1::2]]
        t.shoot('night_far',views,7,235,446,'--night' in args,.93)
    if 'lineup' in args:lineup()
if __name__=='__main__':main()


"""Relics of the night road. Y up, +Z forward. Dimensions here in mm."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import B,hexc,norm
import numpy as np
from math import sin,cos,pi,radians
G='ffcd72';U='fff1b0';C='d67b48';D='252039';N='263e58';T='128889'
A='57eee1';I='fff1ca';R='c13d47';F='ff762c';P='673a80';L='552c32'
Y='ffc043';M='brushed';E='paint';W='fabric'
def hoop(b,prof,cols,n=16,z=0,layer=M,phase=0,warp=None,closed=False,flat=False):
    # A spun section. Follow outer wall upwards and the inside down.
    a=np.arange(n)*2*pi/n+phase
    V=[]
    for r in prof:
        x,y=r[:2];depth=r[2] if len(r)>2 else x
        V.append(np.array([warp(x*sin(t),y,z+depth*cos(t),t) if warp else (x*sin(t),y,z+depth*cos(t)) for t in a]))
    if closed:V.append(V[0])
    for i,(q,p) in enumerate(zip(V,V[1:])):
        color=cols if isinstance(cols,str) else cols[i%len(cols)]
        l,c,e=(layer,color,0) if isinstance(color,str) else color
        u=np.stack([q,np.roll(q,-1,0),np.roll(p,-1,0),p],axis=1)
        ts=u[:,[[0,1,2],[0,2,3]]].reshape(-1,3,3)
        ns=norm(np.cross(np.roll(q,-1,0)+np.roll(p,-1,0)-np.roll(q,1,0)-np.roll(p,1,0),p-q))
        nn=np.stack([ns,np.roll(ns,-1,0),np.roll(ns,-1,0),ns],1)
        b.tri(ts,None if flat else nn[:,[[0,1,2],[0,2,3]]].reshape(-1,3,3),None,l,c,emit=e)
def pipe(b,path,c,n=6,l=M,e=0,cap=True,s=True):
    b.loft([(p[:3],p[3],p[-1]) for p in path],l,c if isinstance(c,str) else c[0],n,s,cap,emit=e,tints=None if isinstance(c,str) else c)
    if s:
        # On curled paths the end-to-end vector can run against the first tangent.
        data=b.k['s'][-1]
        p=data['p']
        bad=(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])*data['n'].mean(1)).sum(1)<0
        if bad.any():
            for key,v in data.items():
                a=v.copy()
                a[bad]=v[bad,::-1]
                data[key]=a
def rod(b,p,q,r,c,n=6,l=M,e=0,r2=None,cap=True):
    b.cyl(p,q,r,r if r2 is None else r2,l,c,n,emit=e,cap=cap)
def box(b,p,d,c,v=0,l=M,e=0,t=1):
    b.box(p,d,l,c,v,emit=e,taper=t)
def bead(b,p,r,c,n=7,l=E,e=0):
    x,h,z=r if type(r)==tuple else (r,)*3
    with b.at(p):
        pipe(b,[(0,-h,0,x*.32,z*.32),(0,-h*.35,0,x,z),(0,h*.48,0,x*.94,z*.94),(0,h,0,x*.28,z*.28)],c,n,l,e)
def gem(b,p,w,h,d,c,e=0,l=E):
    with b.at(p):
        b.poly([(0,h,0),(w,0,0),(0,-h,0),(-w,0,0),(0,0,d),(0,0,-d)],[(i,(i+1)%4,k) for i in range(4) for k in (4,5)],l,c,emit=e)
def mirror(b,side):
    return b.at(k=(side,1,1))
def plaque(b,xy,z,d,c,l=M,e=0):
    with b.at((0,0,z)):b.extr(xy,d,l,c,emit=e)
def fire(b,p,k=1):
    with b.at(p,k=k):
        pipe(b,[(0,0,0,6),(0,17,0,16),(6,35,0,10),(1,56,0,.6)],[R,F,Y,F],5,E,.85)
        gem(b,(0,17,0),10,17,18,'ffda53',1)
def circlet(b,c,base=130):
    hoop(b,[(131,base-7,173),(152,base-3,196),(155,base+8,198),(149,base+44,195),(151,base+51,197),(124,base+49,164),(122,base,165)],[D,C,c,G,U,L,D],16,-18,closed=True,warp=lambda x,y,z,t:(x,y,z+58*sin(2*t)**2 if z>0 else z))
def lantern(b):
    # Curving pagoda roof and luminous clerestory
    hoop(b,[(134,108,174),(201,132,233),(212,146,246),(204,154,238),(166,171,215),(149,222,196),(111,276,154),(40,316,52),(10,322,12)],
         [L,C,G,N,'247682','205370',N,G],12,-12,warp=lambda x,y,z,t:(x,y+max(y-250,0)*.12+max(0,190-y)*.23*cos(4*t),z+max(y-160,0)*.4+32*sin(2*t)**2*(z>0)),flat=True)
    for j in range(0,12,2):
        t=pi*j/6
        def rib(x,y,d):
            z=d*cos(t)-12
            return (x*sin(t),y+max(y-250,0)*.12+max(0,190-y)*.23*cos(4*t),z+max(y-160,0)*.4+32*sin(2*t)**2*(z>0),7)
        path=[rib(*q) for q in [(40,316,52),(111,276,154),(149,222,196),(166,171,215),(212,146,246)]]
        pipe(b,path,G,5)
        x,y,z,_=path[-1]
        rod(b,(x,y,z),(x,y-35,z),3,C,4)
        gem(b,(x,y-44,z),11,22,11,Y,.52)
    with b.at((0,0,50)):
        hoop(b,[(54,301),(85,318),(81,330),(57,333),(53,397),(99,405),(100,416),(56,434),(26,451),(2,453)],
             [C,G,N,(E,Y,.66),L,G,'26727c',N,G],8,flat=True)
        for j in range(4):
            with b.at(r=(0,45+90*j,0)):rod(b,(0,323,55),(0,405,55),10,L,5)
        fire(b,(0,444,0),1.55)
    for a in [0,180]:
        with b.at((0,0,-12),(0,a,0)):
            gem(b,(0,151,247),21,34,14,G)
            gem(b,(0,153,252),12,19,12,R)
    for i in range(6):
        t=(i+.5)*pi/3
        with b.at((145*sin(t),194,-9+197*cos(t)+(39 if cos(t)>.2 else 0)),(0,i*60+30,0)):
            gem(b,(0,0,4),17,33,24,G)
            gem(b,(0,0,18),9,19,15,A,.26)
def antler(b):
    circlet(b,'446e5f')
    for side in [-1,1]:
        with mirror(b,side):
            pipe(b,[(112,154,0,34),(191,209,-30,31),(252,233,-64,24),(311,304,-91,21),(330,393,-60,15),(309,455,-29,1)],[L,C,'e8ac66',I,I,U],8,'marble')
            for x,y,z,dx,dy,dz in [(190,207,-24,-5,172,53),(249,234,-63,8,148,22),(310,301,-90,92,106,-31),(321,369,-73,-55,63,-9)]:
                pipe(b,[(x,y,z,20),(x+dx*.65,y+dy*.48,z+dz*.6,13),(x+dx,y+dy,z+dz,1)],['df9455',I,U],6,'marble')
            rod(b,(153,182,-15),(176,200,-24),37,G,8)
            for x,y,z,h in [(251,231,-66,98),(372,358,-110,128)]:
                rod(b,(x,y,z),(x,y-h,z),3,G,4)
                gem(b,(x,y-h+18,z),10,13,10,R)
                gem(b,(x,y-h-14,z),17,31,15,G)
                gem(b,(x,y-h-14,z),10,21,18,A,.35)
            for j in range(3):
                with b.at((0,0,50 if j<2 else -18),(0,24+24*j,0)):
                    gem(b,(0,169,172-j*12),19,38,25,G)
    for a in (0,180):
        with b.at((0,0,-18),(0,a,0)):
            gem(b,(0,167,199),34,54,12,G)
            gem(b,(0,167,202),22,39,16,A,.24)
    for s in [-1,1]:
        with mirror(b,s):
            for j in range(2):
                with b.at((201+j*66,220+j*33,-44-j*26),(0,0,26+j*14)):
                    rod(b,(-6,0,0),(6,0,0),32,T,7)
def diver(b):
    hoop(b,[(118,-11,153),(171,-7,225),(184,7,236),(177,19,219),(190,80,240),(182,180,230),(165,242,230),(133,302,205),(65,327,120),(3,335,5)],
         [D,C,G,'b75e32','ed9949','ffba5f','e98c3e',G,C],16,-26,warp=lambda x,y,z,t:(x,y,z+max(0,y-220)*.31))
    for ang,z,r in [(0,251,110),(180,247,86),(90,187,63),(-90,187,63)]:
        with b.at((0,117,-26),(0,ang,0)):
            with b.at((0,0,z),(90,0,0),r/100):
                hoop(b,[(127,-36),(130,2),(119,12),(116,30),(102,39),(92,33),(88,14)],[L,N,C,G,'fff0ad',L],10)
                rod(b,(0,-4,0),(0,17,0),95,'143951',12,E)
                for v in [-1,1]:
                    for j in [-1,1]:
                        with b.at(r=(0,v*45,0)):rod(b,(30*j,21,-86),(30*j,21,86),6,'70beb7' if ang else C,4,cap=False)
                if ang in (0,180):
                    for j in range(6):
                        with b.at(r=(0,60*j,0)):gem(b,(0,37,109),8,7,9,N)
    for side in [-1,1]:
        with mirror(b,side):
            pipe(b,[(80,25,-195,21),(147,46,-188,20),(168,68,-139,18),(154,114,-104,21)],'368582',6)
    rod(b,(0,315,-26),(0,364,-26),32,N,8)
    rod(b,(0,351,-26),(0,371,-26),53,G,8)
    hoop(b,[(80,316),(89,329),(86,338),(74,340)],[N,G,L],8,-4)
def crown(b):
    circlet(b,R,145)
    for j in range(7):
        t=2*pi*j/7;h=[194,136,181,116,169,125,185,145,129][j]
        with b.at((153*sin(t),177,200*cos(t)-18),(0,360/7*j,0)):
            hoop(b,[(15,-20),(37,3),(40,19),(30,22),(28,h-20),(31,h-10),(23,h),(2,h-4)],[C,G,L,'ffcf8c',I,I,Y],6,flat=True)
            rod(b,(0,h-13,26),(0,h-53,26),6,I,4,E,r2=4)
            fire(b,(0,h-3,0),.88)
            gem(b,(0,-19,12),18,31,8,G)
        a=t+pi/7
        gem(b,(151*sin(a),164,198*cos(a)-18+max(0,58*sin(2*a)**2)*(cos(a)>.1)),11,18,9,Y,.38)
def moth(b):
    circlet(b,P,146)
    for s in [-1,1]:
        with mirror(b,s):
            pipe(b,[(48,155,202,16),(81,253,112,11),(171,373,57,9),(228,402,33,2)],G,6)
            for i in range(7):
                x=90+17*i;y=261+i*19;z=107-i*9
                pipe(b,[(x,y,z,8),(x-9,y+43,z-14,12,6),(x+7,y+81-i*5,z-21,1)],[P,'ee799a',U],4,'feather')
            with b.at((0,0,173),(0,14,0)):
                for pts,c in [([(3,91),(41,151),(198,207),(180,119),(94,55),(50,49)],D),
                              ([(7,94),(46,145),(185,193),(170,125),(102,74),(48,55)],'ad497d'),
                              ([(33,58),(94,101),(147,38),(111,-22),(63,12)],P)]:
                    plaque(b,pts,10 if c==D else 19,17 if c==D else 12,c,'feather')
                for x,y,r,c in [(109,134,40,G),(109,134,29,D),(111,137,15,A),(97,38,14,'ffa281')]:
                    rod(b,(x,y,21),(x,y,27+40/r*2),r,c,8,E,.3 if c==A else 0)
                gem(b,(47,88,31),35,20,8,D)
                gem(b,(47,88,33),25,9,9,A,.45)
            with b.at((0,0,-208),(0,-20,0)):
                gem(b,(68,167,2),57,38,16,G)
                gem(b,(68,167,-2),48,30,17,P)
                gem(b,(68,167,-7),24,21,18,A,.25)
    gem(b,(0,110,190),28,83,25,G)
    gem(b,(0,118,201),19,49,21,'fe5283')
    for side in [-1,1]:
        with mirror(b,side):
            with b.at((0,0,-217),(0,-21,0)):
                plaque(b,[(0,165),(26,108),(102,85),(91,142),(48,163)],2,14,'ba4e85','feather')
                gem(b,(54,126,-7),17,22,11,G)
                gem(b,(55,126,-12),8,14,10,D)
    gem(b,(0,167,-226),17,45,17,G)
def witch(b):
    def ripple(x,y,z,t):
        f=(x*x+z*z)/160000
        return x,y+f*(52*cos(t*3+.8)-34*sin(t)+34),z
    hoop(b,[(121,129,162),(288,122,285),(401,112,361),(427,126,381),(424,137,380),(292,151,281),(159,180,192)],
         ['412445',P,'e29449',G,'633983','483272'],20,-8,W,warp=ripple)
    pipe(b,[(0,142,0,182,212),(0,222,12,165,184),(31,323,34,127,141),(68,411,0,86),(71,472,-58,71),(-2,521,-86,51),(-103,513,-90,32),(-159,444,-61,2)],
         [D,P,'553782','473572',P,'8c467c',P,D],12,W)
    hoop(b,[(185,157,216),(185,171,214),(173,223,198),(169,231,195)],[C,'922f43',G],16,8,'leather')
    for a in [0,180]:
        with b.at((0,200,8),(0,a,0)):
            gem(b,(0,0,211),43,31,14,G)
            gem(b,(0,0,220),26,20,14,A,.25)
    for pos,rot in [((8,310,-110),(-6,189,-18)),((79,314,158),(-20,17,19)),((128,421,14),(-24,68,-21))]:
        with b.at(pos,rot):
            box(b,(0,0,0),(77,73,20),'bd5659',0,W)
            for s in [-1,1]:
                for j in [-1,0,1]:box(b,(34*s,j*22,11),(23,5,4),I,0,W)
    # sleepy puffbird
    with b.at((-265,236,-104),(0,160,3)):
        bead(b,(0,0,0),(76,58,65),'ff9141',8,'feather')
        bead(b,(26,35,12),(55,47,49),Y,8,'feather')
        bead(b,(-18,2,38),(57,40,27),'b74645',6,'feather')
        gem(b,(74,27,29),26,12,13,L)
        pipe(b,[(14,46,63,4),(36,34,64,5),(58,46,52,4)],D,4)
        gem(b,(-79,18,0),51,20,24,R)
    gem(b,(-157,425,-60),14,29,14,G)
    for i in range(4):
        with b.at((-248,220,-146),(14,-145,i*16-23)):
            gem(b,(i*6,0,0),12,25,8,'ffb048')
def mason(b):
    # Matched fracture edges on separate dressed courses
    n=16
    cut=[132,161,124,136,91,142,163,111,145,113,87,118,145,97,122,101]
    def crack(x,y,z,t):
        if y in (110,118):y+=cut[round(t*n/(2*pi))%n]-110
        return x,y,z
    hoop(b,[(127,43,187),(165,46,219),(176,62,228),(178,110,230),(180,118,231),(176,200,229),(156,258,208),(121,301,174),(104,318,151),(2,319,3)],
         ['3d3655','828699','6a728c',(E,A,1.55),'aeb2be','dcd7cb','b0adab',I,'969da7'],n,-15,'marble',warp=crack,flat=True)
    for a in [0,180]:
        with b.at((0,0,-15),(0,a,0)):
            for s in [-1,1]:
                with mirror(b,s):
                    with b.at((82,0,207),(0,25,0)):
                        plaque(b,[(-72,76),(-51,32),(39,48),(72,87),(64,108),(-15,96)],0,38,'515576','marble')
                        gem(b,(0,76,22),53,9,5,A,1.1)
                    with b.at((143,0,112),(0,58,0)):
                        plaque(b,[(-46,54),(-36,-19),(12,-34),(41,9),(46,84)],0,37,'9591a2','marble')
                        gem(b,(0,27,20),14,30,8,G)
            gem(b,(0,199,221),38,58,20,'453859')
            gem(b,(0,201,228),22,39,17,A,.8)
            if a:continue
            for j in range(3):
                with b.at(((j-1)*62,300,12),(0,0,(1-j)*12)):
                    box(b,(0,24,25),(54,92 if j==1 else 65,89),'9198b1',9,'marble')
    for s in [-1,1]:
        with mirror(b,s):
            with b.at((155,0,-22),(0,90,0)):
                gem(b,(0,186,21),40,59,12,'595974')
                gem(b,(0,186,25),21,38,14,G)
    for j in [-1,1]:
        with mirror(b,j):
            pipe(b,[(67,214,-212,4),(88,190,-211,6),(77,174,-225,4),(110,126,-199,3)],A,4,E,1.1)
def heron(b):
    hoop(b,[(123,60,171),(154,60,201),(169,80,212),(164,131,212),(163,230,226),(120,291,191),(63,309,112),(4,312,6)],
         [N,G,'246386','b6dde0','f1f6eb','b2dfed',G],16,-14,warp=lambda x,y,z,t:(x,y,z+max(y-200,0)*.42+(24*sin(t*2)**2 if z>0 and y<250 else 0)))
    for s in [-1,1]:
        with mirror(b,s):
            with b.at((135,125,-16),(0,90,0)):
                rod(b,(0,0,-9),(0,0,40),66,N,10)
                gem(b,(0,0,49),54,63,19,G)
                gem(b,(0,0,57),37,42,18,A,.32)
                for i in range(3):
                    pipe(b,[(13,12,34-i*7,15),(95,23+i*41,27-i*7,34,12),(249-i*40,17+78*i,2,1)],[N,'6ad7d7',I],5,'feather')
            pipe(b,[(8*s,263,73,24),(66,390,-14,35,21),(125,430,-140,36,16),(214,354,-306,3)],[N,'20acb6',A,I],6,'feather')
    pipe(b,[(0,277,126,32),(0,406,35,43,22),(15,494,-113,32,19),(27,488,-234,1)],[C,R,'fa6943',G],7,'feather')
    b.poly([(-140,118,102),(140,118,102),(0,196,157),(0,87,454),(0,102,112)],[(0,1,2),(0,2,3),(1,2,3),(0,3,4),(1,3,4),(0,4,1)],M,G)
    for s in [-1,1]:
        with mirror(b,s):
            pipe(b,[(122,113,117,10),(88,103,235,8),(0,86,454,1)],N,5)
            gem(b,(63,156,186),23,10,11,N)
    with b.at((0,0,-223)):
        gem(b,(0,134,0),57,63,13,N)
        gem(b,(0,128,-7),33,47,16,G)
        for j in [-1,1]:
            with mirror(b,j):
                pipe(b,[(13,138,-16,8),(69,151,-4,15,7),(127,188,47,1)],['237384',T,A],5)
    for j in [-1,1]:
        with mirror(b,j):
            pipe(b,[(34,136,195,12),(81,147,194,10),(126,171,143,7)],N,6)
            gem(b,(83,156,196),20,8,11,A,.48)
def kettle(b):
    hoop(b,[(132,55,180),(172,55,224),(186,72,234),(203,130,245),(188,215,230),(140,276,188),(99,294,144),(110,311,160),(94,324,140),(54,342,82),(4,345,5)],
         [L,G,'9a4131','d85735','ef7041',C,L,G,'af4433',C],16,-23)
    rod(b,(0,332,-23),(0,374,-23),28,L,8,r2=44)
    pipe(b,[(0,135,-246,16),(0,197,-283,18),(0,394,-270,19),(0,469,-163,20),(0,472,116,20),(0,401,218,18),(0,143,218,16)],N,8)
    rod(b,(0,470,-138),(0,472,96),29,L,8,'leather')
    for a in [0,180]:
        with b.at((0,150,-23),(0,a,0)):
            rod(b,(0,0,214),(0,0,254),42,G,9)
            rod(b,(0,0,244),(0,0,264),21,N,8)
    pipe(b,[(141,121,0,79),(256,144,0,56),(307,220,0,36),(334,279,0,43)],['ae492e','f16d33',C,G],10)
    rod(b,(332,272,0),(343,294,0),49,G,10)
    rod(b,(341,290,0),(344,296,0),37,L,10)
    for i in range(2):
        with b.at((339+25*i,310,0),k=1-.28*i):
            pipe(b,[(0,0,0,3),(-22,47,3,9),(0,78,6,13),(43,93,7,14),(49,132,10,11),(19,156,5,1)],['a9bace','bee3eb',I,I,'c5e0e9','a5dfee'],5,E,.14)
    pipe(b,[(-166,101,-22,19),(-260,124,-22,22),(-281,210,-22,22),(-248,256,-22,22),(-144,237,-22,20)],N,7)
    for i in range(12):
        a=radians(i*30)
        with b.at((193*sin(a),100,240*cos(a)-23),(0,30*i,0)):
            gem(b,(0,0,0),15,21,11,G)
    for h,r in [(184,195),(201,192)]:
        hoop(b,[(r,h,r+42),(r-1,h+7,r+41)],'fca74e',16,-23)
def halo(b):
    for i in range(8):
        t=i*pi/4
        with b.at((245*sin(t+.16),415+39*cos(2*t+.3),245*cos(t+.16)),(0,45*i+9,0)):
            hoop(b,[(4,-64),(38,-40),(39,-31),(31,-26),(39,24),(59,29),(57,38),(21,59),(3,75)],
                 [C,G,D,(E,Y if i%2 else 'ff9240',.82),N,G,T,G],6,flat=True)
            for s in [-1,1]:
                rod(b,(31*s,-31,0),(38*s,30,0),5,N,4,cap=False)
            gem(b,(0,-81,0),11,27,11,A,.45)
            gem(b,(0,-2,37),11,14,5,N)
            gem(b,(0,-2,-37),11,14,5,N)

hats=[lantern,antler,diver,crown,moth,witch,mason,heron,kettle,halo]
def bind(b):
    box(b,(30,-115,-66),(205,360,101),L,18,'leather')
    for x in [-39,96]:
        box(b,(x,-132,-19),(41,371,54),'ab5941',7,'leather')
        box(b,(x,-239,-14),(51,28,62),G)
def line(b,p,q,r,c):rod(b,p,q,r,c,5,cap=False)
def wings(b):
    # Tracery over paired fans of jewel-tone glass
    box(b,(0,-155,-87),(167,265,175),N,23,t=.91)
    for s in [-1,1]:
        with mirror(b,s):
            gem(b,(80,-153,-87),11,104,62,G)
            gem(b,(84,-153,-87),12,78,40,T)
            gem(b,(87,-153,-87),13,44,21,A,.3)
    for s in [-1,1]:
        with mirror(b,s):
            with b.at((0,0,-175),(0,14,0)):
                # top spans the scarf. elongated inner feathers fold underneath
                root=(51,124);hub=(293,151)
                arc=[(293,326),(404,267),(430,136),(411,2),(369,-101),(311,-188),(229,-266),(113,-401),(36,-286)]
                colors=['ffbb3f','fe743f','e73965','9d4589','6948c1','4274da','26caca','40eee1']
                for j,(p,q) in enumerate(zip(arc,arc[1:])):
                    end=((p[0]+q[0])/2+(74 if j<5 else 15),(p[1]+q[1])/2-(118 if j>1 else -65))
                    r=hub if j<5 else (81,-118)
                    pts=[r,p,end,q]
                    plaque(b,pts,0,17,colors[j],E,.28)
                    for a,d in [(p,end),(q,end),(r,p),(r,q)]:
                        line(b,(*a,-11),(*d,-11),8,N if r in (a,d) else G)
                    gem(b,(*end,-11),10,14,11,G)
                for a,d,c in [(root,arc[0],A),(root,(75,64),T),((273,-130),arc[5],'3799b9')]:
                    plaque(b,[hub,a,d],0,18,c,E,.25)
                    line(b,(*a,-11),(*d,-11),10,G)
                plaque(b,[(81,-118),(273,-130),arc[5]],0,15,T,E,.3)
                for a,d in [(root,hub),((75,64),hub),(hub,(273,-130)),((273,-130),(81,-118)),(hub,arc[0])]:line(b,(*a,-10),(*d,-10),11,N)
                for r,z,c in [(78,-17,N),(63,-24,G),(49,-32,R)]:
                    rod(b,(*hub,z+19),(*hub,z),r,c,10)
                gem(b,(*hub,-38),23,44,12,Y,.6)
                pipe(b,[(22,-188,51,33),(55,-53,21,30),(59,115,0,23),(210,267,0,16),(293,326,0,3)],[N,T,G,U,G],6)
                gem(b,(60,103,-24),24,41,15,G)
    gem(b,(0,-151,-174),64,114,49,G)
    gem(b,(0,-151,-203),45,82,39,A,.44)
def clock(b):
    bind(b)
    with b.at((65,-3,-166)):
        box(b,(0,-153,17),(238,437,145),'713947',20,'leather')
        box(b,(0,-216,-59),(183,257,16),D,6)
        for s in [-1,1]:
            with mirror(b,s):
                rod(b,(102,-360,-73),(102,-62,-73),16,C,8)
                for h in [-333,-143]:rod(b,(102,h,-73),(102,h+23,-73),20,G,6)
                gem(b,(98,-405,0),18,49,25,G)
        box(b,(0,-372,-7),(290,57,200),N,10)
        box(b,(0,-365,-10),(299,13,206),G)
        with b.at((0,25,0),(-90,0,0)):
            rod(b,(0,-66,0),(0,94,0),157,L,16)
            hoop(b,[(160,48),(172,61),(172,87),(158,106),(145,111),(134,99),(134,91)],[C,N,G,U,C,L],16)
            rod(b,(0,90,0),(0,96,0),140,I,16,E)
            for i in range(12):
                with b.at(r=(0,i*30,0)):
                    gem(b,(0,99,113),11 if i%3==0 else 7,6,19 if i%3==0 else 12,R if i%3==0 else D)
            for a,h in [(42,99),(-61,78)]:
                with b.at(r=(0,a,0)):
                    gem(b,(0,107,h*.39),12,6,h*.68,N)
            rod(b,(0,97,0),(0,125,0),17,G,8)
        for s in [-1,1]:
            with mirror(b,s):
                with b.at((81,204,0),(0,0,-28)):
                    box(b,(0,0,0),(205,44,208),N,9)
                    box(b,(0,-16,-3),(212,12,214),G)
        gem(b,(0,228,-92),28,60,18,G)
        for s in [-1,1]:
            with mirror(b,s):
                with b.at((118,-208,10),(0,90,0)):
                    gem(b,(0,0,0),46,101,8,C)
                    gem(b,(0,0,5),25,67,8,G)
        rod(b,(0,-154,-65),(0,-154,-97),18,G,10)
    with b.detail():
        with b.at((65,-157,-273),(0,0,10)):
            rod(b,(0,0,0),(0,-121,0),10,G)
            for r,z,c in [(51,7,C),(47,-7,G),(33,-16,T)]:
                rod(b,(0,-123,z+18),(0,-123,z),r,c,12)
            gem(b,(0,-123,-18),19,32,13,A,.3)
def clock_clip():
    # Keep the moving mesh in this file. Recenter baked geometry at the pin.
    import json,struct
    from common import GAME
    path=os.path.join(GAME,'models','wr_b_clock.glb')
    data=open(path,'rb').read();end=20+struct.unpack_from('<I',data,12)[0]
    j=json.loads(data[20:end]);blob=bytearray(data[end+8:])
    node=j['nodes'][1];mesh=j['meshes'][1]
    node['name']=mesh['name']='pendulum'
    node['translation']=[.065,-.157,-.273]
    a=j['accessors'][mesh['primitives'][0]['attributes']['POSITION']]
    p=np.frombuffer(blob,'<f4',a['count']*3,j['bufferViews'][a['bufferView']]['byteOffset']).reshape(-1,3)
    p-=node['translation'];a.update(min=p.min(0).tolist(),max=p.max(0).tolist())
    del p
    def track(x,t):
        a=dict(bufferView=len(j['bufferViews']),componentType=5126,count=len(x),type=t)
        if t=='SCALAR':a.update(min=[0],max=[1.6])
        j['accessors'].append(a);v=np.asarray(x,'<f4').tobytes()
        j['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=len(v)))
        blob.extend(v);return len(j['accessors'])-1
    t=np.linspace(0,1.6,33);angles=np.radians(10*(np.cos(t*pi*1.25)-1))/2
    sm=dict(input=track(t,'SCALAR'),output=track([[0,0,sin(a),cos(a)] for a in angles],'VEC4'),interpolation='LINEAR')
    j['animations']=[dict(name='swing-loop',samplers=[sm],channels=[dict(sampler=0,target=dict(node=1,path='rotation'))])]
    j['buffers'][0]['byteLength']=len(blob)
    js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,len(js)+len(blob)+28,len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
def post(b):
    bind(b)
    with b.at((72,-70,-173)):
        box(b,(0,40,0),(300,602,221),'ab5038',26,'leather',t=.91)
        box(b,(0,81,-106),(296,190,56),T,15,W,t=1.07)
        for x in [-103,103]:
            box(b,(x,16,-12),(32,578,271),L,6,'leather')
            box(b,(x,34,-155),(49,49,20),G,5)
            box(b,(x,34,-166),(25,23,5),L)
        box(b,(0,-154,-120),(263,154,91),'e0833d',18,'leather')
        for i in range(3):
            with b.at(((i-1)*47,-44-i*18,-176-i*12),(0,0,25-25*i)):
                box(b,(0,0,0),(131,113,11),[I,'ffa957',I][i],0,E)
                plaque(b,[(-66,44),(66,44),(0,-12)],-7,4,'ffc078' if i==1 else 'f3c789',E)
                gem(b,(0,-10,-13),13,13,6,R)
        box(b,(0,-171,-198),(258,117,71),C,12,'leather')
        box(b,(0,-126,-232),(258,19,18),G)
        with b.at((0,355,-65),(0,0,-90)):
            rod(b,(0,-221,0),(0,221,0),94,R,12,W)
            for i in [-1,1]:
                rod(b,(0,i*214,0),(0,i*230,0),91,'f9a95a',10,W)
                rod(b,(0,i*230,0),(0,i*233,0),59,R,10,W)
                rod(b,(0,i*90,0),(0,i*127,0),99,L,10,'leather')
            box(b,(56,0,65),(50,426,39),'dd5339',6,W)
        with b.at((194,0,0)):
            pipe(b,[(-70,101,0,10),(0,161,0,10),(37,132,0,9),(37,90,0,9)],G,5)
            with b.at((37,-9,0)):
                hoop(b,[(5,-108),(63,-78),(65,-59),(49,-54),(48,47),(76,50),(76,65),(22,95),(6,110)],
                     [C,N,G,(E,Y,.8),G,N,T,G],6,flat=True)
                for j in range(3):
                    with b.at(r=(0,120*j,0)):rod(b,(0,-71,47),(0,57,47),7,N,4)
        for s in [-1,1]:
            with mirror(b,s):
                with b.at((152,129,0),(0,90,0)):
                    box(b,(0,0,0),(166,128,19),C,6,'leather')
                    gem(b,(0,12,15),29,33,8,G)
        gem(b,(0,-177,-237),31,24,10,G)
        for x in [-75,0,75]:
            gem(b,(x,108,-135),21,29,9,G)
        for s in [-1,1]:
            with mirror(b,s):
                with b.at((221,355,-65),(0,90,0)):
                    pipe(b,[(cos(i*.59)*(8+3*i),sin(i*.59)*(8+3*i),16,6) for i in range(18)],I,4,W)
def quiver(b):
    bind(b)
    with b.at((36,-278,-179)):
        hoop(b,[(11,-99),(105,-62),(111,-36),(96,-21),(126,227),(144,235),(146,263),(104,266),(102,200)],
             [L,G,N,'ba4138',C,G,N,L],10,flat=True)
        for i in range(6):
            with b.at((0,198,-7-i*7),(0,0,-55+22*i)):
                length=[428,495,565,565,495,428][i]
                rod(b,(0,-82,0),(0,length+150,0),7,G,5)
                with b.at((0,length,0)):
                    c=['ee4355','ff992a','ffd74c','38dfa9','18a0d2','af5ebf'][i]
                    for j in [-1,1]:
                        with mirror(b,j):
                            b.poly([(0,145,0),(96,0,0),(0,-169,0),(0,0,-44)],[(0,1,3),(1,2,3),(0,2,3),(0,1,2)],W,c if j<0 else hexc(c)*.65)
                            for y in [145,-169]:line(b,(0,y,0),(96,0,0),5,U)
                            line(b,(0,0,-44),(96,0,0),5,L)
                    gem(b,(0,0,-41),24,51,12,I)
                    pipe(b,[(0,-154,0,7),(19,-212,-26,10),(-6,-280,-34,1)],c,4,W)
        gem(b,(0,120,-120),56,81,14,G)
        gem(b,(0,120,-128),34,59,15,N)
        for i in range(10):
            with b.at(r=(0,18+36*i,0)):
                gem(b,(0,44,103),15,38,7,G)
        for s in [-1,1]:
            with mirror(b,s):
                pipe(b,[(0,118,-122,5),(66,146,-102,6),(114,211,-28,5)],U,5)
def kiln(b):
    bind(b)
    with b.at((53,-162,-171)):
        hoop(b,[(9,-178),(161,-163),(182,-138),(177,-111),(165,-105),(165,95),(151,143),(96,202),(68,211),(68,302),(84,314),(84,341),(63,345),(62,273)],
             [N,C,N,G,'c75b3b','ea8043','d16139',C,L,G,N,G,D],12,flat=True)
        for y in [-99,87]:
            hoop(b,[(162,y),(176,y+4),(176,y+23),(162,y+28)],[L,N,C],12,flat=True)
        for i in range(8):
            with b.at(r=(0,i*45,0)):
                box(b,(0,-5,161),(23,183,17),C)
                for h in [-83,103]:gem(b,(0,h,174),11,10,9,G)
        for s in [-1,1]:
            with mirror(b,s):
                pipe(b,[(100,141,-73,17),(131,92,-132,17),(131,-95,-132,17),(100,-134,-78,17)],L,6,'leather')
        with b.at((0,0,-168),(-90,0,0)):
            hoop(b,[(113,-58),(120,7),(112,25),(98,31),(88,24),(87,7)],[D,N,G,C,L],12)
            rod(b,(0,-6,0),(0,11,0),94,F,12,E,.88)
            for j in [-1,0,1]:
                rod(b,(j*42,18,-76),(j*42,18,76),9,N,6)
            rod(b,(-88,18,-25),(88,18,-25),9,N,5)
        rod(b,(0,277,0),(0,297,0),65,R,9,E,.7)
        for a in [-90,90]:
            with b.at(r=(0,a,0)):
                for i in [-1,1]:gem(b,(37*i,1,157),21,50,13,L)
                gem(b,(0,0,175),17,29,10,Y,.62)
        for i in range(6):
            with b.at(r=(0,60*i,0)):
                box(b,(0,242,66),(18,45,6),F,0,E,.62)
def shell(b):
    bind(b)
    with b.at((83,-104,-173)):
        path=[];cols=[]
        for i in range(43):
            t=i/42;angle=t*3.85*pi-1.4;r=14+172*t**1.52
            x=r*cos(angle);y=r*sin(angle);z=-178+164*t**2
            w=11+72*t*t
            path.append((x,y,z,w,w*1.22))
            cols.append(['ffbb86','f48b74','cd5754','f59476','ffedbf','ffe7b1'][i%6])
        pipe(b,path,cols,10,'marble')
        bead(b,(0,0,16),(180,186,115),'c85952',12,'marble')
        with b.at((18,-150,-142)):
            plaque(b,[(-99,-99),(99,-99),(99,20),(67,83),(0,120),(-67,83),(-99,20)],81,154,L)
            for r,z,c in [(100,0,N),(88,-16,G),(76,-28,T)]:
                plaque(b,[(-r,-r),(r,-r),(r,22),(.7*r,22+.68*r),(0,r+22),(-.7*r,22+.68*r),(-r,22)],z,31,c)
            for x in [-44,0,44]:box(b,(x,-24,-47),(5,93,6),N)
            rod(b,(0,23,-42),(0,23,-55),40,G,12)
            rod(b,(0,23,-54),(0,23,-61),29,Y,10,E,.6)
            gem(b,(42,-43,-55),12,12,10,G)
            box(b,(0,-100,39),(212,24,225),N,6)
            for s in [-1,1]:
                gem(b,(s*98,-47,55),8,36,29,G)
                gem(b,(s*101,-47,55),10,24,19,Y,.48)

        pipe(b,[(p[0],p[1],p[2]-p[4]+2,4+i*.116) for i,p in enumerate(path)],'ab4a45',4)
backs=[wings,clock,post,quiver,kiln,shell]
def seat(b,c=N):
    with b.at((47,44,0),(0,0,-19)):
        hoop(b,[(83,-92,95),(140,-86,136),(144,-65,140),(140,-53,138),(116,31,124),(85,86,101),(42,111,65),(2,117,4)],
             [D,C,G,c,c,c,G],10)
        for s in [-1,1]:
            gem(b,(0,3,s*128),32,43,10,G)
            gem(b,(0,3,s*132),19,27,11,T)
def leaf(b):
    seat(b,'235256')
    for angle in [0,45,90,135,180]:
        with b.at((69,152,0),(0,angle,0),k=1 if angle%90==0 else .90):
            # Waterfall of cupped leaves around the cap
            half=[(0,0),(27,33),(21,48),(47,64),(47,83),(32,95),(54,111),(53,135),(34,145),(37,170),(0,200)]
            def p(x,t):return x,-t*t*.0046+abs(x)*.13,11+t*1.48-t*t*.0031-abs(x)*.43
            for s in [-1,1]:
                edge=[p(x*s,y) for x,y in half]
                for i in range(len(edge)-1):
                    a,d=edge[i:i+2];r=p(0,half[i][1]);q=p(0,half[i+1][1])
                    ts=([r,d,q] if not i else [r,a,q] if i==9 else [r,a,d,r,d,q])
                    ts=np.array(ts).reshape(-1,3,3)
                    b.tri(np.concatenate([ts,ts[:,::-1]]),None,None,M,('ffb047' if s>0 else 'c6722a') if angle%90==0 else ('ffa94e' if s<0 else 'cc643b'))
            pipe(b,[(*p(0,j),4) for j in [1,49,95,141,195]],U,4,cap=False)
    gem(b,(69,161,0),42,23,41,G)
def lamp(b):
    seat(b)
    with b.at((102,129,0)):
        rod(b,(-21,-25,0),(0,66,0),27,N,8,r2=14)
        hoop(b,[(12,37),(53,67),(54,79),(44,83),(58,176),(79,179),(80,189),(55,203),(18,239),(6,240)],
             [T,G,L,(E,'ffad3d',.85),N,G,T,N,C],6,flat=True)
        for j in range(6):
            with b.at(r=(0,j*60,0)):
                rod(b,(0,71,45),(0,181,58),6,N,4,cap=False)
        gem(b,(0,241,0),14,31,14,G)
        for j in [-1,1]:
            pipe(b,[(0,13,0,8),(0,32,j*63,8),(0,72,j*71,7),(0,84,j*44,6)],C,5)
    with b.at((159,47,0),(0,90,-14)):
        gem(b,(0,0,0),39,56,18,C)
        gem(b,(0,0,12),26,40,13,Y,.5)
    for s in [-1,1]:
        with b.at((101,261,0),(0,0,0)):
            gem(b,(0,12,s*47),13,21,5,G)
def stone(b):
    with b.at((76,14,0),(0,0,-17)):
        box(b,(0,-37,0),(258,126,265),'606580',16,'marble',t=.91)
        box(b,(0,33,0),(217,62,240),'898995',11,'marble')
        box(b,(0,86,0),(244,58,276),'bfbdad',12,'marble')
        for s in [-1,1]:
            gem(b,(0,26,s*118),39,56,15,N)
            gem(b,(0,26,s*123),23,34,14,G)
        for i,(x,z,w,h) in enumerate([(-60,-90,48,22),(8,-98,66,31),(76,-91,41,41),(67,-33,49,28),(62,63,53,37),(6,97,56,23),(-53,89,52,29)]):
            b.rock((x,113,z),(w,h,w*.86),'fabric',['76a342','a4c441','418258'][i%3],1)
        for j in range(4):
            gem(b,(74+j*7,159,-50+j*22),11,33,16,'a6d950')
        for s in [-1,1]:
            with mirror(b,s):
                gem(b,(122,-34,0),9,43,44,N)
                gem(b,(126,-34,0),11,32,27,G)
                box(b,(0,-69,130*s),(225,10,8),C)
                for x in [-76,76]:gem(b,(x,-35,131*s),10,18,7,G)
def bell(b):
    seat(b,L)
    with b.at((139,32,0),(0,0,-42)):
        for j in range(3):
            with b.at((0,109-j*70,0),k=1-j*.093):
                hoop(b,[(75,-64),(131,-61),(142,-47),(139,-35),(108,-24),(94,31),(77,58),(37,73),(4,74)],
                     [L,C,G,U,'d78936',G,C,G],8)
                for a in range(5):
                    with b.at(r=(0,a*72,0)):gem(b,(0,0,101),14,24,7,N)
        rod(b,(0,80,0),(0,-136,0),14,L,6)
        gem(b,(0,-135,0),44,54,45,G)
        with b.at((0,185,0),(-90,0,0)):
            hoop(b,[(27,-12),(49,-13),(49,13),(27,12)],G,9,closed=True)
def drake(b):
    seat(b,'753c59')
    with b.at((91,151,0),(0,0,-14)):
        bead(b,(0,-11,14),(92,70,101),'c0384b',9,'feather')
        pipe(b,[(-4,1,61,42),(87,-11,71,36),(111,-13,-1,31),(88,-18,-92,22),(51,6,-119,12),(28,28,-120,2)],[R,'e64839',R,'fe6641',Y,G],7)
        with b.at((-6,28,-64),(0,190,0)):
            bead(b,(0,0,0),(70,58,59),'ed5145',8)
            bead(b,(0,-19,51),(48,27,41),'ffa456',7)
            for j in [-1,1]:
                with mirror(b,j):
                    pipe(b,[(37,35,-12,17),(56,78,-44,11),(51,100,-69,2)],G,5)
                    pipe(b,[(14,14,57,4),(32,7,54,5),(52,21,42,3)],D,4)
                    gem(b,(21,-10,88),5,7,5,L)
        for j in range(3):
            gem(b,(0,61-j*5,5+j*32),15,34-j*4,23,G)
        for j in [-1,1]:
            with mirror(b,j):
                b.poly([(30,30,-27),(81,109,-11),(92,85,72),(80,23,135),(98,20,53)],[(0,1,4),(1,2,4),(2,3,4),(0,4,3),(0,3,2,1)],'feather','ff9741')
                pipe(b,[(25,29,-27,11),(81,110,-11,10),(94,86,72,8),(80,23,135,2)],R,5)
def cloud(b):
    seat(b,T)
    with b.at((78,96,0),(0,0,-19)):
        for x,y,z,r in [(34,7,70,75),(16,46,-22,96),(-36,12,-61,72),(78,0,-56,64)]:
            bead(b,(x,y,z),(r,r*.82,r),I,8,'marble')
        for s in [-1,1]:
            with b.at((0,0,129*s),(0,0 if s==1 else 180,0)):
                pipe(b,[(-71,-7,-22,9),(-20,1,0,10),(40,5,5,11),(58,34,-5,9),(33,55,-7,8),(15,35,0,3)],'7ccdcc',5)
        for j in range(5):
            t=(j-2)*.72;x=cos(t)*122;z=sin(t)*132;y=-87-35*(j%2)
            rod(b,(x,17,z),(x,y,z),4,G,4)
            gem(b,(x,y-14,z),18,36,17,Y,.25)
shoulders=[leaf,lamp,stone,bell,drake,cloud]
def build():
    for prefix,group,dist in [('h',hats,.064),('b',backs,.103),('s',shoulders,.048)]:
        for fn in group:
            b=B()
            with b.at(k=.001):fn(b)
            b.save('wr_'+prefix+'_'+fn.__name__,dist,24,ground=False)
            if fn==clock:clock_clip()
if __name__=='__main__':build()

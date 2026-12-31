"""Iron of the fallen roads. Positive Z forward, Y up. Workshop dimensions in mm.
Blender -b --factory-startup --python-exit-code 1 --python armour.py
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from math import sin,cos,pi,radians
from kit import B,hexc,norm,rot

M='brushed'
L='leather'
F='fabric'
P='paint'
N='171923'
V='0d0d14'
O='554038'
T='99704a'
G='d8ad6b'
D='222c3a'
W='38485e'
H='59687a'
I='ede3c8'
BONE='c6b493'
ICE='a1ebff'
A='ff530e'
C='382e33'
S='555056'
U='9b5137'
LE='653823'
both=(-1,1)

def mirror(b,s):return b.at(k=(s,1,1))
def plate(b,xy,z,d,c,l=M,e=0):
    with b.at((0,0,z)):b.extr(xy,d,l,c,emit=e)
def box(b,p,size,c,l=M):
    b.box(p,size,l,c)
def tube(b,path,c,n=7,l=M,e=0,soft=False,cap=True):
    # give the loft radius in metres so its automatic edge treatment scales correctly
    with b.at(k=1000):
        b.loft([(np.array(q[:3])*.001,q[3]*.001,q[-1]*.001) for q in path],l,c if type(c)==str else c[0],n,soft,cap,emit=e,tints=c if type(c)==list else None)
def bar(b,p,q,r,c,n=6,r2=None,l=M,e=0):
    tube(b,[(*p,r),(*q,r if r2 is None else r2)],c,n,l,e)
def stud(b,x,y,z,r=8,c=G):
    bar(b,(x,y,z-7),(x,y,z+r*.66),r,c,5,r*.7)
def gem(b,p,w,h,d,c,e=0,l=M):
    with b.at(p):
        b.poly([(0,h,0),(w,0,0),(0,-h,0),(-w,0,0),(0,0,d),(0,0,-d)],[(i,(i+1)%4,k) for i in range(4) for k in (4,5)],l,c,emit=e)
def cast(b,rings,c,n=12,sq=.8,l=M,phase=0,warp=None):
    # Each course is a closed casting. Ring order y, half width, half depth, z, x.
    v=[]
    for row in rings:
        y,w,d,z,x=(*row,0,0)[:5]
        for j in range(n):
            a=j*2*pi/n+phase
            def f(t):return math.copysign(abs(t)**sq,t)
            p=(x+w*f(sin(a)),y,z+d*f(cos(a)))
            v.append(warp(*p,a) if warp else p)
    m=len(v)
    faces=[tuple(range(n)),tuple(range(m-n,m))]+[(i+j,i+(j+1)%n,i+(j+1)%n+n,i+j+n) for i in range(0,m-n,n) for j in range(n)]
    b.poly(v,faces,l,c)
def band(b,y,w,d,h,c,z=0,x=0,n=12,sq=.8,l=M,scale=1,warp=None):
    cast(b,[(y-h/2,w,d,z,x),(y+h/2,w*scale,d*scale,z,x)],c,n,sq,l,warp=warp)
def ridge(b,xy,z,d,lift,c,l=M):
    # creased plate with a chased medial spine
    m=len(xy)
    v=[(x,y,z-d) for x,y in xy]+[(x,y,z+lift*(1-abs(x)/max(abs(q[0]) for q in xy))) for x,y in xy]
    f=[tuple(range(m))]+[(i,(i+1)%m,(i+1)%m+m,i+m) for i in range(m)]
    k=next(i for i in range(1,m) if xy[i][0]==0)
    f.extend([tuple(range(m,m+k+1)),tuple(range(m+k,m*2))+(m,)])
    b.poly(v,f,l,c)
def kite(b,w,t,low,z,d,c,lift=12,cut=.5,l=M):
    ridge(b,[(0,t),(w,t*cut),(w*.82,-low*.51),(0,-low),(-w*.82,-low*.51),(-w,t*cut)],z,d,lift,c,l)
def nick(b,x,y,z,a,length,wide=4,c='beaf92',l=M):
    with b.at((x,y,z),(0,0,a)):
        plate(b,[(-wide,0),(0,length*.7),(wide*.35,2),(0,-length*.3)],0,2,c,l)
def seam(b,ps,r=4,c=A,e=1.1):
    for i,(p,q) in enumerate(zip(ps,ps[1:])):
        bar(b,p,q,r*(.36 if i==0 else 1),c,5,r2=r*(.23 if i==len(ps)-2 else 1),l=P,e=e)
def fault(b,x,y,z,k=1):
    with b.at((x,y,z),k=k):
        seam(b,[(-24,48,0),(-4,20,0),(-12,11,0),(9,-6,0),(3,-16,0),(18,-43,0)],3.8)
        seam(b,[(-8,11,0),(-24,4,0),(-31,-8,0)],2.7,'f13809',.8)
def boss(b,x,y,z,r=50):
    with b.at((x,y,z),k=r/50):
        for a,h,sz,c in [(-13,8,53,O),(5,17,49,T),(15,23,39,N),(21,29,27,H),(27,53,21,G)]:
            bar(b,(0,0,a),(0,0,h),sz,c,10,sz if h<45 else 4)
def wing(b,x,y,z,k=1,count=3):
    with b.at((x,y,z),k=k):
        for s in both:
            with mirror(b,s):
                for i in range(count):
                    with b.at((0,29-i*25,0)):
                        plate(b,[(12,-12),(35,-15),(94+i*6,49),(90+i*6,56),(28,11)],0,18,T if i else G)
        boss(b,0,0,4,39)
def helm_core(b,c,top,base=D):
    # The hood rises to a peak far forward of the joint. Tail flares at the nape.
    cast(b,[(-46,145,230,-34),(26,157,232,-30),(93,150,201,-12),(164,148,192,0),(246,125,182,13),(302,75,140,42)],c,16,.78)
    cast(b,[(176,151,202,0),(258,129,180,17),(309,86,141,47),(326,42,84,54)],top,12,.8)
    cast(b,[(-45,154,235,-33),(-15,161,235,-33)],base,12,.77)
def temple(b,c,trim):
    for s in both:
        with mirror(b,s):
            with b.at((134,103,-15),(0,90,0)):
                plate(b,[(-94,30),(-59,83),(55,76),(129,-20),(81,-91),(-45,-114)],0,31,c)
                bar(b,(0,31,4),(0,31,34),37,trim,10)
                stud(b,0,31,35,20,N)
def warden_helm(b):
    helm_core(b,D,W,O)
    temple(b,W,T)
    # mail-black recess, deep brow and grooved, wedge-shaped bevor
    cast(b,[(61,155,224,-2),(147,157,223,-2)],V,12,.72)
    cast(b,[(129,165,234,-1),(166,164,229,-1)],T,12,.76)
    cast(b,[(159,162,227,-3),(228,141,207,3)],W,12,.76)
    for s in both:
        with mirror(b,s):
            with b.at((0,0,232),(0,19,0)):
                plate(b,[(0,100),(109,109),(117,117),(0,111)],-6,9,'ffac42',P,.44)
                plate(b,[(0,116),(108,125),(147,146),(123,180),(0,153)],4,26,D)
                plate(b,[(0,117),(116,126),(117,135),(0,130)],17,16,G)
                plate(b,[(0,-43),(121,-5),(146,80),(119,102),(0,91)],0,36,W)
                plate(b,[(0,-51),(127,-8),(126,10),(0,-27)],19,17,T)
                for i in range(4):
                    x=25+21*i
                    plate(b,[(x,8+i*6),(x+8,20+i*5),(x+12,67+i*3),(x+2,62+i*3)],18,5,V)
                stud(b,108,61,21)
            with b.at((0,0,-251),(0,201,0)):
                plate(b,[(-6,-5),(121,37),(142,115),(7,73)],-12,31,W)
                plate(b,[(0,41),(122,86),(132,108),(0,68)],2,16,T)
    gem(b,(0,119,254),22,105,24,T)
    gem(b,(0,153,269),13,30,14,G)
    with b.at((0,216,0),(0,90,0)):
        plate(b,[(-195,13),(-147,87),(-36,123),(66,112),(172,46),(185,-7)],0,53,O)
        plate(b,[(-187,28),(-147,95),(-44,134),(68,124),(168,57),(180,19)],0,36,T)
        for i,(x,y,h) in enumerate([(-140,86,74),(-85,111,133),(-28,120,98),(28,117,115),(83,102,54),(139,68,73)]):
            with b.at((x,y,0),(0,0,-i*7+8)):
                tube(b,[(0,-15,0,27,19),(4,22,0,24,17),(12,h,0,[14,2,14,3,16,4][i],10)],[D,H,T if i%2 else 'a58962'],5)
                for s in both:gem(b,(0,-15,s*24),8,10,6,G)
    for s in both:
        with mirror(b,s):
            for j in range(2):
                x=51+j*51
                tube(b,[(x,284-j*18,-27,25),(x+7,318-j*18,-41,21),(x+28,404-34*j,-72,5 if j else 13)],[O,T,'9d845b'],6)
    with b.at((32,192,209),(-12,12,0)):
        for i in range(3):nick(b,9*i,-6*i,0,-36,34-i*6)
def ash_helm(b):
    helm_core(b,N,C,O)
    temple(b,C,U)
    cast(b,[(74,159,221),(175,153,213)],V,12,.76)
    for s in both:
        with mirror(b,s):
            with b.at((0,0,226),(0,23,0)):
                plate(b,[(4,80),(34,76),(122,138),(75,126)],1,14,A,P,1.25)
                plate(b,[(0,94),(0,203),(86,220),(149,193),(127,149)],9,40,S)
                plate(b,[(0,101),(15,142),(143,193),(129,157)],28,17,C)
                plate(b,[(0,-49),(103,-18),(146,105),(104,93),(0,42)],0,38,C)
                for i in range(3):
                    x=28+i*38
                    plate(b,[(x,-45+i*19),(x+30,6+i*24),(x+23,68+i*19),(x+3,50+i*19)],21,18,N if i!=1 else S)
                fault(b,51,172,30,.78)
            path=[(103,197,19,64),(168,218,39,62),(222,261,-3,53),(251,308,-99,43)]
            if s==1:path.extend([(251,335,-209,34),(224,368,-295,24),(188,438,-337,12),(174,489,-335,2)])
            else:path.append((260,323,-134,39))
            tube(b,path,[O,U,C,'67524a','95806a','b29873',BONE,I][:len(path)],10)
            for i in range(3):
                p,q=np.array(path[i]),np.array(path[i+1])
                a=p*.67+q*.33
                t=p*.45+q*.55
                bar(b,a[:3],t[:3],a[3]+7,T if i==0 else D,10,t[3]+6)
            if s<0:
                for j in range(3):
                    bar(b,(245+12*j,298+j*17,-116),(259+j*10,320+j*15,-165-17*(j%2)),17,BONE,5,3)
            with b.at((0,0,-247),(0,200,0)):
                plate(b,[(0,22),(90,75),(107,151),(0,129)],0,32,C)
                fault(b,44,87,17,.87)
            tube(b,[(38,225,-106,33),(57,291,-88,38),(75,383,-139,2)],[C,'6d5346',T],6)
    kite(b,28,192,8,249,48,N,18)
    seam(b,[(0,253,189),(-9,206,225),(7,177,248),(0,109,268),(0,0,267)],5)
    gem(b,(0,96,-253),21,65,19,U)

def rime_helm(b):
    helm_core(b,'465767','738898',H)
    temple(b,H,BONE)
    cast(b,[(39,153,224),(179,155,206)],N,12,.8)
    for s in both:
        with mirror(b,s):
            with b.at((0,0,230),(0,23,0)):
                plate(b,[(0,142),(19,281),(88,244),(130,174),(86,162),(40,130)],-15,54,I,'marble')
                plate(b,[(20,112),(63,139),(104,142),(70,111),(37,99)],-4,14,ICE,P,.8)
                plate(b,[(44,47),(78,48),(138,122),(147,181),(121,183),(97,117)],6,34,BONE,'marble')
                plate(b,[(0,-68),(64,-53),(141,38),(121,76),(0,17)],2,45,'8094a2')
                plate(b,[(0,-70),(62,-56),(134,26),(128,43),(0,-42)],22,22,D)
                for j in range(3):
                    x=31+j*26
                    plate(b,[(x,-28+16*j),(x+19,-13+16*j),(x+17,34+16*j),(x,22+16*j)],24,15,H)
            # Forked brow tines and the long palm with rear prongs
            path=[(78,233,78,44),(145,296,82,40),(204,322,50,33),(284,341,-8,26),(348,406,-43,20),(389,497,-40,12),(385,586,12,1)]
            tube(b,path,[O,'967557',BONE,I,BONE,I,I],8,'marble')
            for i,(x,y,z,w) in enumerate(path[1:5]):
                dx,dy,dz=[(-15,135,88),(24,163,62),(40,200,-22),(133,102,-63)][i]
                tube(b,[(x,y,z,w*.74),(x+dx*.47-12,y+dy*.44,z+dz*.65,w*.52),(x+dx,y+dy,z+dz,1)],[BONE,I,I],6,'marble')
            bar(b,(100,252,80),(129,281,82),50,H,10,46)
            bar(b,(119,270,81),(128,280,82),52,ICE,10,49,P,.32)
            with b.at((0,0,-244),(0,201,0)):
                plate(b,[(0,-24),(107,63),(128,195),(65,150),(0,80)],0,30,'829daf')
                plate(b,[(0,-27),(95,47),(110,79),(0,0)],14,17,ICE,P,.42)
                plate(b,[(0,48),(86,118),(91,142),(0,76)],16,18,I)
            tube(b,[(43,255,-84,29),(102,291,-159,22),(172,341,-209,2)],[BONE,I,I],6)
    ridge(b,[(0,285),(74,219),(42,117),(0,66),(-42,117),(-74,219)],232,52,29,I,'marble')
    ridge(b,[(0,172),(40,104),(30,6),(0,-30),(-30,6),(-40,104)],266,55,31,'ded2b1','marble')
    for s in both:
        with mirror(b,s):
            plate(b,[(5,-9),(25,6),(24,49),(12,28)],293,13,N)
    gem(b,(0,219,257),16,53,11,H)
    gem(b,(0,210,266),8,25,7,ICE,.41)
    gem(b,(0,98,-256),22,108,20,I)
def pilgrim_helm(b):
    # Open sallet with riveted hide ear flaps, deep sloping brim
    cast(b,[(147,154,207,-3),(210,141,193,1),(290,96,153,35),(321,40,88,49)],'626774',12,.76)
    with b.at((0,0,-122)):
        cast(b,[(-46,107,111,-32),(3,135,135,-13),(147,151,138,15),(214,120,98,29)],'41444d',12,.74)
        band(b,-23,124,117,32,LE,-25)
    for s in both:
        with mirror(b,s):
            with b.at((117,48,0),(0,90,0)):
                plate(b,[(-128,94),(-112,-48),(-45,-99),(87,-60),(148,47),(100,128)],0,48,LE,L)
                plate(b,[(-139,94),(-114,-20),(-70,-44),(22,-4),(57,110)],16,28,'777885')
                for j in range(3):stud(b,-95+j*40,16+j*15,31,9,T)
            with b.at((0,0,180),(0,29,0)):
                plate(b,[(76,130),(85,14),(128,-48),(159,49),(162,124)],0,38,'555762')
    cast(b,[(126,234,293,-10),(149,225,286,-8),(187,146,210,3)],'494a52',16,.86)
    band(b,133,237,297,18,T,-10,n=16,sq=.86,scale=.98)
    cast(b,[(171,161,222),(212,148,207)],U,12,.76,L)
    with b.at((0,0,0),(0,90,0)):
        plate(b,[(-194,197),(-176,271),(-82,341),(49,325),(171,206)],0,38,'8b8a89')
    for j in range(12):
        a=j*pi/6
        with b.at((155*math.copysign(abs(sin(a))**.76,sin(a)),192,215*math.copysign(abs(cos(a))**.76,cos(a))),(0,j*30,0)):
            stud(b,0,0,1,10,G)
    with b.at((0,0,174),(-8,0,0)):
        kite(b,21,168,-9,34,22,'83848b')
    for i in range(12):
        a=i*pi/6
        with b.at((222*sin(a),140,276*cos(a)-10),(0,i*30,0)):
            stud(b,0,0,2,9,'bca579')
    bar(b,(0,297,42),(0,336,42),43,T,10,32)
    bar(b,(0,333,42),(0,396,18),26,'626571',7,3)
def king_helm(b):
    # Broken through both faces. Two ragged fracture lines share the same clamp.
    dark='403022'
    brown='76522b'
    for s in both:
        with mirror(b,s):
            for j in range(5):
                a,beta=j*pi/5,(j+1)*pi/5
                def pt(t,y,ext=0):
                    return (sin(t)*(166+ext),y,cos(t)*(216+ext)-5)
                if j not in (0,4):
                    b.prism([(pt(t,0,d)[0],pt(t,0,d)[2]) for t,d in ((a,-20),(a,14),(beta,14),(beta,-20))],133,287,M,dark)
                m=a+pi/10
                h=[269,161,255,164,231][j]+(26 if s==1 else 0)
                with b.at(pt(m,0,0),(0,18+36*j,0)):
                    ridge(b,[(0,261+h),(58,296),(50,213),(0,156),(-50,213),(-58,296)],12,34,24,brown)
                    ridge(b,[(0,228+h),(42,291),(35,230),(0,194),(-35,230),(-42,291)],27,27,19,'2d2521')
                    gem(b,(0,357,42),12,h*.30,13,G)
                    gem(b,(0,334,49),9,29,10,'98632f')
            for angle in [0,180]:
                with b.at((0,0,-5),(0,angle,0)):
                    edge=[(-6,132),(13,197),(-8,237),(19,285),(-9,324),(12,379),(-10,443),(9,509),(2,634 if s==1 else 585)]
                    for i,((x,y),(u,v)) in enumerate(zip(edge,edge[1:])):
                        def crack(a):return a*s+6
                        right=[95,96,92,84,74,65,52,44,21]
                        with b.at(r=(0,0,0)):
                            plate(b,[(crack(x),y),(right[i],y),(right[i+1],v),(crack(u),v)],235,42,dark)
                            plate(b,[(crack(x),y),(crack(x)+6,y),(crack(u)+6,v),(crack(u),v)],256,5,'bd8e47')
                    with b.at(r=(0,0,0)):
                        plate(b,[(49,278),(78,278),(31,494)],259,16,brown)
                        gem(b,(52,313,269),12,43,9,G)
    for y,h,w,d,c in [(151,25,187,243,'926530'),(212,57,211,288,H),(193,16,214,290,D),(237,14,212,290,'797a78')]:
        band(b,y,w,d,h,c,-5,n=16)
    for i in range(16):
        a=i*pi/8
        with b.at((211*math.copysign(abs(sin(a))**.8,sin(a)),215,288*math.copysign(abs(cos(a))**.8,cos(a))-5),(0,i*22.5,0)):
            stud(b,0,0,0,13,'ccb583')


sets='warden ash rime pilgrim king'.split()
parts=dict(h='helm',s='shoulder',b='back',c='chest',g='arm',l='shin')
def temper(b):
    # Vary the finish across the casting. Keep the polished high edges in the kit's wear channel.
    b.crisp()
    for part in b.k['s']:
        # At a near-tangent intersection the winding of a sub-micron sliver
        # may reverse on conversion to glTF float32. Check at export precision.
        p=part['p'].astype('f4').astype(float)
        cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        reverse=(cross*part['n'].astype('f4').mean(1)).sum(1)<0
        if reverse.any():
            for key,data in part.items():
                part[key]=data.copy()
                part[key][reverse]=data[reverse,::-1]
        if part['u2'][0,0,1]>0:continue
        x,y,z=(part['p']*1000).transpose(2,0,1)
        wav=np.sin(.042*x+.069*y+.013*z)*np.cos(.017*x-.043*z)
        stain=np.sin(1.4*x+2.1*y+1.7*z)
        burnish=(part['u2'][...,0]%1>.1)
        colour=part['c'][...,:3]
        colour*=np.clip(.92+.21*wav+.09*stain+.17*burnish,.53,1.34)[...,None]
        colour+=((.008+.038*np.maximum(0,wav+stain-.65))*burnish)[...,None]
def construct(name,slot,fn):
    b=B(66)
    with b.at(k=.001):
        if slot=='s':
            # Reduce crown height while retaining the hem at the elbow.
            drop=dict(warden=27,ash=21,rime=13,pilgrim=13)[name]
            with b.at((0,-.78*drop,0),k=(1,1-drop/320,1)):fn(b)
        elif slot=='g':
            with b.at((25,0,0),k=(.923,1,1)):fn(b)
        else:fn(b)
    return b

def build():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for name in sets:
        for slot,part in parts.items():
            if args and not any(x in (slot,name,slot+'_'+name) for x in args):continue
            fn=globals().get(name+'_'+part)
            if not fn:continue
            b=construct(name,slot,fn)
            temper(b)
            b.save('wr_'+slot+'_'+name,dict(h=.061,s=.058,b=.092,c=.068,g=.038,l=.048)[slot],20,ground=False)

def link(b,p,angle=0,k=1,c='857668',twist=0):
    with b.at(p,(0,twist,angle),k):
        tube(b,[(21*cos(i*pi/4),14*sin(i*pi/4),0,5.5) for i in range(9)],c,4,cap=False)
def shoulder_base(b,c,trim):
    # articulated lames skirt the old upper arm
    with b.at((60,-40,0),(0,0,-13)):
        for i in range(3):
            y=-166+i*57
            w=113+i*10
            d=116+i*14
            cast(b,[(y,w+3,d+8),(y+62,w*.89,d*.89)],c if i!=1 else D,10,.72)
            band(b,y+4,w+4,d+4,16,trim,n=10,sq=.72)
def warden_shoulder(b):
    shoulder_base(b,W,O)
    with b.at((94,-68,0),(0,0,-17)):
        cast(b,[(-97,188,191),(-38,159,181),(59,143,164),(108,104,124),(136,54,81),(140,29,46)],W,16,.98)
        cast(b,[(-102,195,198),(-68,179,191)],T,16,.99)
        band(b,-68,182,192,13,O,n=16,sq=.99,scale=.96)
        band(b,2,159,181,25,D,n=16,sq=.99,scale=.98)
        for i in range(0,9):
            a=i*pi/8
            with b.at((184*sin(a),-86,192*cos(a)),(0,22.5*i,0)):
                stud(b,0,0,2,8,G)
                with b.at((0,15,-8),( -15,0,0)):
                    gem(b,(0,55,-6),13,40 if i%2 else 60,13,T)
        for a in [0,180]:
            with b.at((0,0,0),(0,a,0)):
                with b.at((0,28,171),(-13,0,0)):
                    boss(b,0,0,0,40)
                    for i in range(3):nick(b,-53-i*7,37-i*9,-17-i*4,-36,51-i*9)
        with b.at((151,17,0),(-10,90,0)):
            boss(b,0,0,0,57)
def ash_shoulder(b):
    shoulder_base(b,C,U)
    with b.at((95,-66,0),(0,0,-14)):
        cast(b,[(-103,156,172),(35,148,164),(108,93,111),(128,37,46)],N,12,.86)
        for j,a in enumerate(range(-7,208,47)):
            r=radians(a)
            with b.at((134*sin(r),0,150*cos(r)),(-14,a,0)):
                for i in range(2):
                    with b.at((0,51-98*i,22-17*i),(-6,0,0)):
                        if i==0 and j==3:kite(b,70,60,101,8,33,O,20)
                        kite(b,63,59,83,18,36,C if i==0 else S,16)
                        if (i+2*j)%5==0:fault(b,5,-10,33,1.22)
                if j in (2,3,4):
                    tube(b,[(0,28,4,37),(0,74,50,35),(0,117,130,3)],[N,C,U],6)
        for i in range(10):
            t=(i-.2)*pi/9
            link(b,(191*sin(t),-12-38*cos(t*2)**2,199*cos(t)),14*sin(t*4),1.76,'907f6a' if i%2 else H,i*20+(41 if i%2 else 0))
def fur(b,x,y,z,a,k=1):
    with b.at((x,y,z),(0,a,0),k):
        tube(b,[(0,15,-22,30),(0,7,7,49,33),(9,-21,56,29,22),(19,-78,86,2)],['6f6860','bdb6a8','e6e3d6','b4a896'],6,'fur')
def rime_shoulder(b):
    shoulder_base(b,H,'89afba')
    with b.at((92,-69,0),(0,0,-14)):
        cast(b,[(-92,161,166),(43,139,159),(106,94,125),(121,42,63)],H,12,.8)
        for i in range(3):
            with b.at((75-22*i,-126+62*i,0),r=(0,0,3*i)):
                blade=[(-27,55),(63,71),(206+i*43,57+i*15),(155,2),(2,-50)]
                with b.at((0,0,0),k=(1,1,.89)):
                    verts=[(x,y,s*135*(1-.00245*x)) for s in both for x,y in blade]
                    b.poly(verts,[(0,1,2,3,4),(5,6,7,8,9)]+[(j,(j+1)%5,(j+1)%5+5,j+5) for j in range(5)],M,'4e687c')
                    for s in both:
                        with b.at(k=(1,1,s)),b.at((0,0,135),(0,18.3,0),(1.05,1,1)):
                            plate(b,blade,0,27,ICE,P,.27)
                            plate(b,[(-18,68),(64,85),(202+i*43,63+i*15),(144,12),(2,-32)],12,28,'93acbd')
                            plate(b,[(60,54),(181+i*32,58+i*14),(72,25),(14,11)],27,15,'526a82')
                            stud(b,60,39,35,7,I)
        for a in [0,180]:
            with b.at(r=(0,a,0)):
                with b.at((0,-3,159),(-7,0,-17)):
                    kite(b,64,93,127,7,34,D)
                    kite(b,52,76,111,17,20,BONE)
                    gem(b,(0,6,32),19,74,10,H)
                    gem(b,(0,15,37),10,36,9,ICE,.51)
        for i in range(9):
            a=i*pi/8
            fur(b,114*sin(a),92+16*sin(6*a),127*cos(a),22.5*i,1.1+.16*sin(i*5))
def pilgrim_shoulder(b):
    shoulder_base(b,'504345',LE)
    with b.at((80,-49,0),(0,0,-14)):
        cast(b,[(-88,151,169),(44,136,156),(95,99,102),(116,44,52)],'646670',12,.73)
        band(b,-82,160,177,32,LE,n=12,sq=.73,scale=.97,l=L)
        for j in range(3):
            with b.at((94-j*17,-97+j*56,0),(0,90,0)):
                kite(b,139,77,69,84,50,LE,23,l=L)
                kite(b,125,71,55,94,29,'797b83',23)
                for s in both:stud(b,89*s,0,102,9,T)
        for a in [0,180]:
            with b.at(r=(0,a,0)):
                with b.at((14,10,158),(-10,0,-9)):
                    plate(b,[(-20,-100),(24,-100),(25,45),(-21,52)],0,22,U,L)
                    for i in [-61,20]:stud(b,0,i,14,11,G)
                    for i in range(2):nick(b,-54+i*13,15+i*7,-2,-29,47-i*9)


def cuirass(b,c,trim,light,name):
    # back and overhanging plackart. Hold the bottom of the back close for the cape.
    cast(b,[(-245,174,154,6),(-106,182,179,20),(30,234,201,13),(121,254,197,9),(179,194,181,12)],c,12,.65)
    cast(b,[(-64,161,102,98),(9,212,138,90),(125,218,134,83),(177,171,99,79)],light,12,.8)
    cast(b,[(-2,223,80,-103),(82,237,105,-110),(173,151,77,-103)],c,12,.75)
    for i in range(2):
        y=106-i*60
        with b.at((0,y,-213),(0,180,0)):
            kite(b,166,51,78,2,36,trim if i else light,20)
    # The fixed shoulder flange covers the joint as the cap rolls out.
    cast(b,[(88,253,175),(147,302,166),(199,297,137),(219,261,86)],c,12,.54)
    cast(b,[(184,302,147),(210,298,121),(225,247,76)],light,12,.55)
    for s in both:
        with mirror(b,s):
            with b.at((219,202,1),(0,0,-10)):
                band(b,7,67,132,30,trim,n=8,sq=.78)
            if name=='ash':
                with b.at((252,178,0),(0,0,-12)):
                    cast(b,[(-52,106,122),(9,94,106),(34,73,88)],C,10,.77)
                    band(b,16,94,105,19,N,n=10,scale=.9)
    # stacked neck defence
    cast(b,[(115,214,213,-1),(189,185,193,0),(249,166,173,0)],c,12,.68)
    band(b,230,187,203,64,trim,n=12,sq=.68,scale=.97)
    band(b,216,187,204,16,light,n=12,sq=.68)
    for i in range(3):
        y=-178+57*i
        w=184+9*i
        d=170+i*10
        def dip(x,h,z,t):return x,h-27*abs(cos(t))**5,z
        cast(b,[(y,w,d,15),(y+68,w-5,d-4,17)],c if i!=1 else light,12,.65,warp=dip)
        band(b,y+4,w+3,d+2,16,trim,16,n=12,sq=.65,warp=dip)
    band(b,-231,192,180,73,LE,11,n=12,sq=.68,l=L)
    for y in [-261,-204]:band(b,y,195,183,13,trim,11,n=12,sq=.68)
    for s in both:
        with mirror(b,s):
            for j in range(2):
                with b.at((84,-283+46*j,155+13*j),(0,18,-6)):
                    kite(b,93,62,67,27,33,trim,19)
                    kite(b,87,61,50,38,29,light if j else c,18)
                    for x in (-61,61):stud(b,x,8,45,7,trim if j==0 else G)
            with b.at((157,-289,24),(0,76,-5)):
                kite(b,122,76,77,23,38,trim,15)
                kite(b,108,73,65,31,28,c,14)
            with b.at((116,63,191),(0,27,0)):
                plate(b,[(-104,-77),(5,-47),(100,24),(79,105),(-57,90)],-7,33,trim)
                plate(b,[(-101,-59),(8,-27),(104,41),(73,125),(-45,104)],2,27,c)
                for x,y in [(64,57),(31,19)]:stud(b,x,y,17,10,G if name!='rime' else I)
            with b.at((122,-225,161),(0,30,0)):
                box(b,(0,0,11),(29,84,27),O,L)
                stud(b,0,16,27,9,trim)
    with b.at((0,-210,0)):kite(b,58,63,56,212,33,trim,19)
    gem(b,(0,-206,232),39,47,19,N)
def warden_chest(b):
    cuirass(b,D,T,W,'warden')
    with b.at((0,66,220)):
        kite(b,115,103,134,4,35,D,19)
        wing(b,0,9,28,1.05,4)
    for s in both:
        with mirror(b,s):
            with b.at((0,0,218),(0,16,0)):
                plate(b,[(0,138),(156,176),(132,215),(0,179)],0,22,T)
                plate(b,[(0,152),(148,188),(135,214),(0,184)],9,19,W)
            for i in range(3):nick(b,139+10*i,100-i*8,197-5*i,-28,52-5*i)
    boss(b,0,-205,237,30)
def ash_chest(b):
    cuirass(b,N,U,C,'ash')
    for s in both:
        with mirror(b,s):
            for i in range(3):
                with b.at((61+i*48,57+25*i,220-21*i),(0,26,-23)):
                    kite(b,52,84,126,8,35,C if i!=1 else S,22)
                    if i==0:fault(b,-5,-33,27,1.17)
            for j in range(5):
                x=21+j*37
                link(b,(x,91+13*j+2*j*j,278-j*18),19+3*j,1.25,'a69277',22+j%2*40)
            with b.at((91,-288,224),(0,18,0)):fault(b,7,0,0,.6)
    with b.at((0,58,251)):
        kite(b,58,126,117,5,41,N,29)
        gem(b,(0,14,38),25,60,18,U)
        gem(b,(0,14,49),13,43,14,A,1.27)
    gem(b,(0,-206,249),12,25,9,A,.62)
def rime_chest(b):
    cuirass(b,'425a6c','a6c6ce','8095a7','rime')
    for s in both:
        with mirror(b,s):
            for i in range(3):
                with b.at((0,30+i*44,238),(0,24,0)):
                    plate(b,[(0,-108),(131,1),(155,49),(0,-37)],0,31,BONE)
                    plate(b,[(0,-87),(127,9),(157,69),(0,-15)],13,22,I)
            for j in range(3):
                fur(b,49+j*55,181+15*j,181-24*j,14+j*12,.89+j*.1)
    gem(b,(0,46,267),46,141,23,'5e7383')
    gem(b,(0,73,286),24,63,13,ICE,.48)
    gem(b,(0,-202,247),19,36,12,I)
def pilgrim_chest(b):
    cuirass(b,'494954',U,'777883','pilgrim')
    with b.at((0,57,219)):
        kite(b,125,137,135,9,36,'82818a',24)
        gem(b,(0,33,36),13,85,7,'b6aca0')
    for i in range(5):
        with b.at((125-i*52,158-i*88,[196,245,254,212,178][i]),([-26,-5,14,16,11][i],21-10*i, -30)):
            box(b,(0,0,0),(63,126,28),LE,L)
            for x in [-23,23]:stud(b,x,9,14,6,T)
            if i==1:
                for x in [-35,35]:box(b,(x,4,17),(12,66,17),T)
                for y in [-24,31]:box(b,(0,y,18),(77,13,17),G)
                box(b,(0,12,19),(11,46,12),G)
    for i in range(3):nick(b,60+i*8,24-10*i,242-i*3,-31,57-i*6)
    boss(b,0,-208,242,30)

def vambrace(b,c,t,h):
    cast(b,[(-237,71,76,16,33),(-96,91,103,3,43),(-22,94,103,2,42)],c,10,.73)
    for i,(y,w,z) in enumerate([(-212,89,14),(-169,94,8),(-31,105,1)]):
        band(b,y,w-8,w+4,25 if i!=1 else 17,t if i!=1 else O,z,42,n=10,sq=.73)
    # Floating wrist lames extend over the back of the fist only
    for j in range(3):
        with b.at((83+j*6,-298+j*36,28),(0,90,0)):
            kite(b,72,47,46,28,38,h if j!=1 else c,10)
            for x in (-48,48):stud(b,x,2,32,6,t)
    for a in [0,180]:
        with b.at((40,-106,6),(-9,a,0)):
            kite(b,66,103,114,97,29,h,14)
            for side in both:
                stud(b,side*41,42,104,7,t)
                with b.at((side*20,-13,106),(0,12*side,0)):
                    nick(b,0,0,0,side*34,48,3,'a49a88')
            gem(b,(0,5,114),12,74,9,t)
def warden_arm(b):
    vambrace(b,D,T,W)
    with b.at((116,-104,0),(-9,90,0)):
        kite(b,88,129,122,15,42,T,21)
        kite(b,79,112,108,26,30,D,23)
        boss(b,0,17,47,41)
        for i in range(3):nick(b,-30+i*8,-31-i*7,41+i*2,-28,41-i*6)
def ash_arm(b):
    vambrace(b,N,U,C)
    with b.at((121,-102,3),(-12,90,0)):
        for j in range(2):
            with b.at((0,j*75-43,15*j)):
                kite(b,84,74,80,25,45,C if j else S,19)
                fault(b,0,-16,44,1.15)
        tube(b,[(0,0,44,34),(0,64,85,28),(0,104,108,1)],[C,S,U])
def rime_arm(b):
    vambrace(b,'465564',BONE,'92a6b5')
    with b.at((116,-153,3),(-14,90,0)):
        for j in range(2):
            with b.at((0,j*62-36,j*20)):
                kite(b,84,96,87,20,36,'8297ae',30)
                gem(b,(0,13,49),22,75,14,I)
                gem(b,(0,31,59),7,44,10,ICE,.43)
    for j in range(3):fur(b,91,-76,-54+j*54,134-j*43,.6)
def greave(b,c,t,h):
    cast(b,[(-440,94,127,12,2),(-312,93,127,1,3),(-191,107,147,-5,8),(-92,96,137,0,6),(-16,82,116,9,3)],c,12,.75)
    for i,(y,w,d,z) in enumerate([(-430,102,132,13),(-373,99,131,7),(-128,108,151,-3),(-76,102,143,1)]):
        band(b,y,w,d,24 if i!=1 else 18,t if i%2==0 else h,z,6,n=12,sq=.75)
    with b.at((3,-426,118),(-39,0,0)):
        kite(b,91,64,58,31,42,h,20)
    # Front instep and flared catches at the sides of the poleyn
    with b.at((5,-438,145),(-47,0,0)):
        kite(b,93,52,43,24,48,c,20)
        for s in both:stud(b,61*s,-3,33,7,t)
    with b.at((108,-47,0),(0,90,0)):
        for j in range(2):
            with b.at((0,-58*j,0)):
                kite(b,95,68,74,13,42,c if j else t,16)
    with b.at((7,-248,122),(5,0,0)):
        ridge(b,[(0,197),(85,146),(59,-108),(0,-196),(-59,-108),(-85,146)],9,57,32,h)
    with b.at((7,-23,106)):
        kite(b,100,119,108,33,74,t,31)
        kite(b,92,109,91,46,53,c,34)
    with b.at((116,-60,21),(0,90,0)):
        kite(b,88,102,109,13,36,h,24)
        stud(b,0,4,37,16,t)
def warden_shin(b):
    greave(b,D,T,W)
    with b.at((8,-248,162),(5,0,0)):
        gem(b,(0,0,0),16,175,12,T)
        for j in range(3):nick(b,29+6*j,72-j*6,-10-j*2,-33,44-j*6)
    boss(b,7,-12,182,47)
    with b.at((7,-226,-134),(0,180,0)):
        kite(b,56,104,133,7,28,W,17)
        gem(b,(0,14,23),14,88,9,T)
def ash_shin(b):
    greave(b,N,U,C)
    for i in range(2):
        with b.at((7,-298+i*115,144+i*7)):
            kite(b,73,97,102,8,35,S if i else C,18)
            fault(b,-4,-3,25,1.61)
    gem(b,(7,-16,179),28,61,15,U)
    gem(b,(7,-16,189),14,40,12,A,.79)
    with b.at((10,-203,-153),(0,180,0)):fault(b,0,5,0,1.04)
def rime_shin(b):
    greave(b,'476175',BONE,'8ba0af')
    gem(b,(7,-14,183),43,101,25,I)
    gem(b,(7,-10,201),17,60,14,ICE,.53)
    with b.at((7,-238,162),(5,0,0)):
        gem(b,(0,-16,2),25,162,16,I)
    for j in range(4):
        a=j*pi/3
        fur(b,10+90*sin(a),-88,118*cos(a),60*j,.8)

def harness(b):
    box(b,(28,-155,-74),(156,277,117),O,L)
    for x in [-31,85]:
        box(b,(x,-162,-106),(34,302,101),LE,L)
        box(b,(x,-244,-144),(51,46,76),T)
def rag(b,p,width,height,c,seed,burn=False):
    # strips share their folds until the last row, then tear separately
    rng=np.random.default_rng(seed)
    m=13
    with b.at(p):
        grid=[]
        turns=rng.uniform(-.08,.08,m+1)
        for j,h in enumerate([0,.18,.48,.73,1]):
            row=[]
            for i in range(m+1):
                t=i/m
                v=h if j!=4 else h+rng.uniform(-.25,.21)
                side=.25 if burn else .18
                x=width*(t+side*v+v*.14*sin(v*5.4+t*2.7)+v*turns[i])
                y=-height*v+(t*36 if burn else -t*43)
                z=width*(.068*cos(1.6*i-v*3)+.05*sin(v*8))-height*(.12 if burn else .18)*v
                row.append((x,y,z))
            grid.append(row)
        for j,(u,v) in enumerate(zip(grid,grid[1:])):
            for i in range(m):
                if j==3 and i in (2,8):continue
                tri=np.array([[u[i],u[i+1],v[i]],[u[i+1],v[i+1],v[i]]])
                if j==3 and i%3==0:tri=tri[:1]
                colour=hexc(c)*(.65+.35*cos(i*1.6))*[1,.88,.62,.36][j]
                b.tri(np.concatenate([tri,tri[:,::-1]]),None,None,F,colour)
                if burn and j==3 and i%2:bar(b,v[i],u[i+1],1.7,A,4,.7,P,.63)
def warden_back(b):
    harness(b)
    rag(b,(193,-64,-130),215,546,'b83622',9)
    rag(b,(221,-137,-156),153,627,'6f1d18',4)
    with b.at((129,-269,-217),(-10,180,-6)):
        def shape(w,top,low):
            return [(0,top),(w,top-94),(w,-105),(0,low),(-w,-105),(-w,top-94)]
        plate(b,shape(238,389,-462),-15,81,D)
        plate(b,shape(236,387,-453),25,38,T)
        plate(b,shape(211,356,-407),45,22,N)
        for j in range(10):
            x1=-206+41.2*j
            x2=x1+39
            def lo(x):return -389+abs(x)*1.405
            def hi(x):return 348-abs(x)*.442
            plate(b,[(x1,lo(x1)),(x2,lo(x2)),(x2,hi(x2)),(x1,hi(x1))],53,21,['396054','325955','407066','385954'][j%4])
        gem(b,(0,-13,65),28,381,23,T)
        with b.at((0,101,87),k=1.85):
            wing(b,0,0,0,1,5)
        for s in both:
            with mirror(b,s):
                for j in range(7):stud(b,223,265-j*58,45,10,'483327')
                for j in range(4):
                    stud(b,46+j*50,355-j*21,45,9,O)
                    stud(b,191-j*46,-151-j*68,45,10,O)
                for i in range(3):
                    with b.at((99,-86-i*34,65),(0,0,-45)):
                        plate(b,[(-6,-76),(5,-63),(1,108)],0,6,'243732')
                        nick(b,6,2,2,0,124,6,'879d7e')
        for i in range(5):nick(b,-209+i*7,8-i*13,65,38,97-i*9,5,'bba27a')
        for i in range(4):nick(b,152+i*7,260-i*7,64,-46,50-i*4,5,'8c7953')
def ash_back(b):
    harness(b)
    for s in both:
        with mirror(b,s):
            h=756 if s==1 else 654
            with b.at((0,-46,-188+s*27),(0,0,-40)):
                bar(b,(0,-655,0),(0,h,0),22,'483335',9,18,L)
                for y in [-635,-509,257,h-137,h-43]:
                    bar(b,(0,y,0),(0,y+36,0),27,D,8)
                    bar(b,(0,y+14,0),(0,y+25,0),29,T,8)
                for j in range(4):
                    a=j*pi/2
                    bar(b,(10*sin(a),h-20,10*cos(a)),(23*sin(a),h+30+21*(j%3),23*cos(a)),11,'a57a50',5,2,L)
                bar(b,(-63,h-86,0),(230,h-86,0),16,'584644',7,13)
                for j in [-45,207]:
                    bar(b,(j,h-86,0),(j+23,h-86,0),20,T,7)
                rag(b,(6,h-87,-6),194,392 if s==1 else 244,'872e19' if s==1 else '574142',8+s,True)
                for x in [27,99,175]:
                    box(b,(x,h-89,-1),(22,45,39),O,L)
    with b.at((0,-48,-219),(0,180,0)):
        kite(b,105,145,146,16,68,C,24)
        kite(b,76,105,119,39,41,N,22)
        fault(b,2,0,61,1.84)
        for s in both:
            with mirror(b,s):
                for i in range(8):
                    link(b,(i*28,-53-87*sin(i*.21)-i*15,39-i*11),-55+i*4,1.39,T if i%2 else H,42*(i%2))
def rime_back(b):
    harness(b)
    path=[(-294,-187,-177,19),(-235,-286,-193,26),(-139,-331,-208,35),(-14,-322,-217,49),(102,-271,-218,69),(200,-175,-206,89),(258,-42,-213,103),(288,98,-233,124),(335,232,-282,151)]
    tube(b,path,[O,BONE,'b2a181',I,'c9b696',I,'d4c3a8',I,'a69277'],16,'marble')
    bar(b,(-288,-199,-179),(-323,-143,-176),23,D,10,16)
    bar(b,(-313,-157,-177),(-326,-138,-176),23,T,10,25)
    for i in (0,2,4,5,6):
        p,q=np.array(path[i]),np.array(path[i+1])
        for a,d,c,dr in [(.28,.74,D,12),(.26,.36,'8798a4',16),(.65,.75,'8798a4',16)]:
            v=p+(q-p)*a
            w=p+(q-p)*d
            bar(b,v[:3],w[:3],v[3]+dr,c,12,w[3]+dr)
    with b.at((333,223,-279),(-23,0,-19)):
        band(b,-22,164,164,66,D,n=16,sq=1,scale=1.03)
        band(b,-45,172,172,14,H,n=16,sq=1)
        band(b,7,178,178,25,'9bafbc',n=16,sq=1)
        bar(b,(0,18,0),(0,21,0),146,N,16)
        bar(b,(0,20,0),(0,23,0),117,V,16)
        for i in range(12):
            with b.at(r=(0,i*30,0)):
                gem(b,(0,-42,164),15,44,13,I)
                stud(b,0,-12,171,8,T)
    with b.at((22,-111,-154),(0,180,0)):
        kite(b,85,125,151,16,44,D,27)
        kite(b,67,106,124,31,29,H,28)
        gem(b,(0,24,57),25,82,19,BONE)
    with b.at((69,-138,-267),(0,180,0)):
        tube(b,[(-101,115,-19,12),(-105,26,20,12),(-55,-126,28,12),(20,-178,24,12),(155,-197,-26,12)],O,7,L)
        for i in range(3):
            with b.at((-91+i*67,2-i*64,28)):
                bar(b,(0,19,0),(0,-81,0),5,T)
                gem(b,(0,-125,0),17,64,13,I)
                gem(b,(0,-111,11),9,26,9,ICE,.58)
if __name__=='__main__':build()

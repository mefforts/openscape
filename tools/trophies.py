"""The Long Evening. Background Blender, millimetre drawing space, Y up.
No arguments rebuilds the mount only. -- mount contacts audit final pose saddle blend
"""
import sys,os,json,struct
from pathlib import Path
from math import sin,cos,pi,atan2,radians,degrees,sqrt
import numpy as np
import bpy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from kit import B,hexc,rot,norm,L
from contextlib import contextmanager
OUT=ROOT/'game/models'
PIC=ROOT/'pictures'
CACHE=ROOT/'.cache'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['mount']
O=(0,0,0)
S=(-1,1)
M='brushed';P='paint';W='fabric';H='leather';K='bark';F='feather';R='marble'
ink='18172e'; black='101229'; ivory='ffedbd'; white='e0ffff';gold='ffbc51'; pale='ffe190'; copper='bc5931'; brown='633043'
navy='203655';teal='13777f';blue='2845b0';lapis='14276c';sky='4dbfe9';ice='91edff';snow='e1faff';flame='ff9235'
wine='872e42';oak='713845';bark='492638';wood='b16550';moss='66a548';green='248264';pine='144c49';lilac='ff92ff';mint='8cffe2'
def side(s):return 'l' if s>0 else 'r'
def mirror(s):return b.at(k=(s,1,1))
def box(p,d,c,v=0,l=M,e=0,r=O,t=1):
    with b.at(p,r):b.box(O,d,l,c,v,emit=e,taper=t)
def tube(rows,c,n=7,l=M,e=0,cap=True,smooth=True,sq=1,phase=0):
    rr=[(q[:3],q[3],q[-1]) for q in rows]
    b.loft(rr,l,c if type(c)!=list else c[0],n,smooth,cap,emit=e,sq=sq,phase=phase,tints=c if type(c)==list else None)
def rod(p,q,w,c,d=None,n=7,l=M,e=0,cap=True,smooth=True):
    tube([(*p,w),(*q,w if d is None else d)],c,n,l,e,cap,smooth)
def line(points,w,c,n=6,l=M,e=0):
    tube([(*p,w) for p in points],c,n,l,e)
def lat(rows,c,n=10,l=M,e=0,smooth=False,sq=1,cap=True,phase=0):
    # Stationary cross sections, also used for turned metal with sharp lips.
    a=np.arange(n)*2*pi/n+phase
    def f(v):return np.sign(v)*abs(v)**sq
    def ring(y,x,z=None,d=0,h=0):
        return np.stack([f(np.cos(a))*x+h,np.full(n,y),f(np.sin(a))*(x if z is None else z)+d],-1)
    rings=[ring(*q) for q in rows]
    for i,(u,v) in enumerate(zip(rings,rings[1:])):
        q=np.stack([u,v,np.roll(v,-1,0),np.roll(u,-1,0)],1)
        tr=q[:,[0,1,2,0,2,3]].reshape(-1,3,3)
        ns=None
        if smooth:
            N=norm(np.cross(v-u,np.roll(u+v,-1,0)-np.roll(u+v,1,0)))
            ns=np.stack([N,N,np.roll(N,-1,0),N,np.roll(N,-1,0),np.roll(N,-1,0)],1).reshape(-1,3,3)
        b.tri(tr,ns,None,l,c[i] if isinstance(c,list) else c,emit=e)
    if cap:
        for i in (0,-1):
            u=rings[i][::-1] if i else rings[i]
            if rows[i][1]>0:b.tri([[u[0],u[j],u[j+1]] for j in range(1,n-1)],None,None,l,c[i] if isinstance(c,list) else c,emit=e)
def ball(p,w,c,n=8,m=4,l=P,e=0,r=O,sm=True,sq=1):
    with b.at(p,r,w):
        a=np.linspace(-pi/2,pi/2,m+1)
        b.loft([((0,sin(i),0),cos(i),cos(i)) for i in a],l,c,n,sm,False,emit=e,sq=sq)
        if sm:
            d=(b.detv if b.det else b.k)['s'][-1]
            A=np.linalg.inv(b.M[:3,:3])
            d['n']=norm((d['p']-b.M[:3,3])@A.T@A)
def gem(p,w,c,e=0,n=5,r=O,l=P):ball(p,w,c,n,2,l,e,r,False)
def disc(p,w,t,c,n=12,l=M,e=0):
    x,y,z=p;rod((x,y,z-t/2),(x,y,z+t/2),w,c,n=n,l=l,e=e)
def hoop(p,w,t,c,n=16,h=5,e=0,r=O,l=M,arc=(0,360)):
    with b.at(p,r):
        a=np.deg2rad(np.linspace(*arc,n+1))
        if arc==(0,360):
            a=np.deg2rad(np.arange(-1,n+2)*360/n)
            tube([(w*cos(i),w*sin(i),0,t) for i in a],c,h,l,e,False)
            d=(b.detv if b.det else b.k)['s'][-1]
            for key in d:d[key]=d[key][2*h:-2*h]
        else:tube([(w*cos(i),w*sin(i),0,t) for i in a],c,h,l,e)
def plate(points,z,d,c,l=M,e=0):
    with b.at((0,0,z)):b.extr(points,d,l,c,emit=e)
def cut(points,z,d,c,light=None,l=M,e=0,centre=None):
    # cut stone with a convex outline and raised ridge on either face
    xy=np.array(points);x,y=centre if centre is not None else xy.mean(0)
    V=[(*q,z) for q in points]+[(x,y,z+d),(x,y,z-d)]
    n=len(points)
    for i in range(n):b.poly(V,[(i,(i+1)%n,n),(i,(i+1)%n,n+1)],l,light if i%2 and light else c,emit=e)
def jewel(x,y,z,w,h,d,c,light=None,e=0):
    cut([(x,y-h),(x+w,y),(x,y+h),(x-w,y)],z,d,c,light,P,e)
def blade(rows,c,l=M,e=0):
    # double edged curved rail (centre x,y,z, half width vector, keel)
    V=[]
    for x,y,z,dx,dy,d in rows:V.extend([(x-dx,y-dy,z),(x,y,z+d),(x+dx,y+dy,z),(x,y,z-d)])
    for j in range(4):
        f=[]
        for i in range(0,len(V)-4,4):
            a=i+j;u=i+(j+1)%4;f.extend([[V[a],V[u],V[u+4]],[V[a],V[u+4],V[a+4]]])
        b.tri(f,None,None,l,c[j%len(c)] if isinstance(c,list) else c,emit=e)
    b.poly(V,[(0,1,2,3),(-1,-2,-3,-4)],l,c[0] if isinstance(c,list) else c,emit=e)
def fresh(origin=O):
    global b
    b=B();b.M[:3,:3]*=.001;b.M[:3,3]=-np.array(origin)*.001
def stats(b):return [sum(len(d['p']) for d in k.get('s',[])) for k in (b.k,b.detv)]
def save(name,ao=.07):
    for k in (b.k,b.detv,b.farv):
        for d in k.get('s',[]):
            assert (d['u2'][...,0]>0).all()
            d['c'][...,:3]=np.minimum(d['c'][...,:3],.75)
            # remove zero-area triangles at tips, and after indexing
            p=np.round(d['p'],5)
            ok=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>1e-11
            cross=np.cross(d['p'][:,1]-d['p'][:,0],d['p'][:,2]-d['p'][:,0])
            weak=np.linalg.norm(d['n'],axis=-1)<.97
            if weak.any():d['n']=np.where(weak[...,None],norm(cross)[:,None,:],d['n'])
            bad=(cross*d['n'].mean(1)).sum(1)<0
            if bad.any():
                for q in d:
                    d[q]=d[q].copy()
                    d[q][bad]=d[q][bad,::-1]
            if not ok.all():
                for q in d:d[q]=d[q][ok]
    b.save(name,ao,24,ground=False)
    print('   split',*stats(b),flush=True)
def haft(kind,base,leather,trim):
    r,y,h={0:(19,-180,116),1:(24,-786,960),2:(27,-197,914)}[kind]
    lat([(y-5,r),(y+30,r-1.55),(h-18,r-1.55),(h,r+9)],base,10,K if base==oak else M, smooth=True)
    for a,d in ([(-116,82),(402,612)] if kind==1 else [(y+35,80 if not kind else 332)]):
        rod((0,a,0),(0,d,0),r,leather,n=10,l=H)
        for yy in [a,d]:
            lat([(yy-9,r+1),(yy-6,r+6),(yy+5,r+6),(yy+9,r+1)],[copper,trim,pale],10)
        with b.detail():
            for yy in range(a+22,d-12,26 if kind!=2 else 31):
                with b.at((0,yy,0),(0,0,-12)):
                    lat([(-5,r+.9),(2,r+2.85),(5,r+.9)],'a45142' if leather==wine else '3c8080' if leather==pine else '38567a' if leather==navy else 'ad5c43',10,H,cap=False)
    lat([(y-44,4),(y-25,r+15),(y-13,r+17),(y+5,r+12),(y+12,r+14),(y+20,r)],[trim,base,base,trim,copper],10)
def hearth():
    haft(0,navy,wine,gold)
    # glacier facets and iron cage
    blade([(0,128,0,42,0,26),(0,221,0,85,0,38),(0,355,0,72,17,31),(2,726,0,55,51,21),(15,844,0,42,30,17),(44,954,0,0,0,0)],['287ed1','53cde9'],P)
    for s in S:
        with mirror(s):
            blade([(38,150,0,19,0,21),(72,236,0,26,5,23),(61,372,0,22,8,18),(47+7*s,739,0,15,18,13),(44*s,954,0,0,0,0)],["77daf8",white],P)
            blade([(67,161,0,15,0,14),(88,234,0,13,3,19),(103,336,0,0,0,0)],['5cbbea',snow],P)
            tube([(0,123,0,32),(70,120,0,25),(132,152,0,22),(154,212,0,16),(150,247,0,1)],[navy,ink,navy,'587590',ice],8,M,smooth=False)
            rod((123,141,0),(135,161,0),26,gold,n=8)
            cut([(60,136),(115,146),(139,184),(69,171)],0,26,snow,ice,P)
            tube([(32,112,0,12),(74,97,0,10),(116,111,0,10),(149,149,0,3)],copper,6)
            for k in S:
                jewel(100,135,19*k,13,17,9,copper,gold)
            for j in range(2):rod((85+j*23,122,0),(93+j*25,60+j*31,0),14,ice,0,5,P,smooth=False)
            with b.at(k=(s,1,s)):
                blade([(0,166,34,17,0,7),(-5,242,39,26,2,9),(4,346,32,17,0,10),(2,667,24,11,0,6),(19,823,19,0,0,2)],['245889','357fac'],P)
                blade([(0,173,46,8,0,4),(-4,251,50,14,0,4),(6,343,44,11,0,5),(3,650,31,8,0,3),(21,825,21,0,0,0)],['ff5b23','ffc244'],P,1.25)
                blade([(0,270,50,8,0,3),(-28,323,37,6,4,4),(-30,406,26,0,0,0)],flame,P,.95)
                blade([(1,437,40,4,0,3),(24,492,27,5,4,3),(37,574,19,0,0,0)],flame,P,.86)
                jewel(0,145,34,57,71,22,copper,gold)
                jewel(0,145,46,41,53,20,ink,navy)
                jewel(0,145,57,27,43,18,flame,pale,1)
                with b.detail():
                    for i in range(3):
                        jewel(32+i*8,320+i*43,22-i*4,5,14,4,white)
                    for d in S:
                        cut([(d*15,467),(d*41,592),(d*23,566)],23,3,ice,white,P)
    lat([(70,22),(86,28),(102,26),(118,45)],[copper,gold,navy],10)
def noon():
    haft(1,blue,navy,gold)
    for y in (-730,-322,352,681,760):
        lat([(y-16,25),(y-7,33),(y+7,33),(y+16,25)],[copper,gold,pale],10)
    lat([(749,25),(800,50),(975,43),(1030,24)],[gold,lapis,blue],10)
    with b.at((0,1062,0)):
        # crescent dial with open centre and long knife point
        def band(a,b_,r,u,d,c,n):
            ang=np.deg2rad(np.linspace(a,b_,n+1))
            for a1,a2 in zip(ang,ang[1:]):
                plate([(x*cos(t),x*sin(t)) for x,t in [(r,a1),(u,a1),(u,a2),(r,a2)]],0,d,c)
        band(-86,90,196,263,51,blue,18)
        band(-86,90,190,204,60,gold,18)
        band(-86,90,254,274,60,pale,18)
        blade([(298*cos(a),298*sin(a),0,28*cos(a),28*sin(a),29) for a in np.linspace(-1.46,1.53,19)], [gold,pale])
        blade([(115,240,0,91,-49,27),(55,300,0,64,-33,24),(-10,393,0,0,0,0)],[gold,pale])
        blade([(0,-239,0,32,0,30),(0,48,0,29,0,37),(0,268,0,25,0,21),(0,355,0,0,0,0)],[copper,gold])
        for i in range(-4,5):
            with b.at(r=(0,0,i*18)):
                cut([(191,-19),(191,19),(146 if i%2 else 122,0)],0,16,copper,gold)
                if i%2==0:cut([(283,-42),(422 if i==0 else 388,0),(283,42)],0,26,gold,pale)
                else:cut([(286,-27),(354,0),(286,27)],0,22,copper,gold)
                for s in S:
                    jewel(228,0,s*27,25,12,9,gold,pale)
                    with b.detail():
                        if i<4:
                            with b.at(r=(0,0,9)):box((237,0,s*26),(24,5,5),ivory)
        disc(O,102,69,copper,16);disc(O,92,80,gold,16)
        for s in S:
            with b.at(r=(0 if s==1 else 180,0,0)):
                disc((0,0,43),76,13,lapis,16)
                disc((0,0,53),57,13,flame,16,P,.86)
                with b.at(r=(0,0,s*32)):
                    cut([(0,-28),(299,0),(0,28)],59,9,flame,pale,P,1.25,(58,0))
                gem((0,0,60),(37,37,23),pale,.94,10,r=(90,0,0))
        blade([(-25,-71,0,27,-30,21),(-116,6,0,28,-18,18),(-136,139,0,0,0,0)],[gold,pale])
        with b.detail():
            for s in S:
                for i in range(6):
                    with b.at(r=(0,0,60*i)):jewel(84,0,42*s,9,6,7,pale)

def bud(p,k=1,small=False):
    with b.at(p,k=k):
        lat([(-53,1),(-28,24),(-3,29),(12,13)],[mint,'f276eb','b52c8e'],6,P,.82)
        for a in range(0,360,120):
            with b.at(r=(0,a,0)):gem((0,1,15),(14,26,12),green if small else pine,n=4,r=(-24,0,0))
def root():
    haft(2,oak,pine,gold)
    tube([(0,333,0,26),(14,436,5,39),(-24,615,0,44),(14,795,-13,70),(0,925,0,81)],oak,9,K,smooth=False)
    # buttressed chapel, repeated voussoirs and leaded rosette
    plate([(-284,789),(-264,1160),(-103,1248),(188,1198),(274,1128),(300,816),(204,778)],0,269,'908486','castle')
    box((14,804,0),(615,100,327),'756273',17,'flagstone')
    for s in S:
        with mirror(s):
            box((264,986,0),(112,378,327),'b8ac99',20,'flagstone',t=.8)
            box((264,1142,0),(129,74,354),ivory,11,'marble')
            box((276,842,0),(134,81,354),'ead1a8',11,R)
            with b.at((0,993,0),k=(s,1,s)):
                disc((0,0,133),210,43,bark,16,R)
                disc((0,0,154),192,26,pine,16)
                hoop((0,0,172),176,17,ivory,16,5)
                for i in range(8):
                    with b.at(r=(0,0,i*45)):
                        plate([(30,0),(98,-36),(139,-30),(157,0),(139,30),(98,36)],173,13,'f06cec' if i%2 else '41f1c5',P,.72)
                        with b.detail():
                            jewel(100,0,181,49,16,6,white,ivory,.62)
                            jewel(154,61,175,12,10,8,pale)
                disc((0,0,181),52,17,gold,10)
                disc((0,0,192),40,14,lilac,10,P,.92)
            tube([(5,702,-8,42),(-62,777,-86,44),(-205,813,-175,47),(-252,935,-174,31),(-272,1083,-169,24),(-219,1195,-150,1)],oak,7,K,smooth=False)
            tube([(74,1190,-66,32),(137,1238,-116,24),(213,1202,-169,18),(212,1142,-181,0)],wood,6,K)
            tube([(19,681,1,46),(66,789,112,57),(211,824,158,51),(320,912,128,39),(308,1062,96,30),(235,1197,61,23),(127,1276,0,1)],[bark,oak,wood,oak,bark,oak,wood],8,K,smooth=False)
            tube([(293,999,113,28),(311,1123,184,24),(334,1186,202,1)],oak,6,K)
            tube([(0,1188,22,52),(100,1236,95,44),(184,1227,163,38),(205,1141,192,22),(153,1086,202,1)],oak,7,K,smooth=False)
            ball((139,1238,4),(144,69,151),green,8,4,sm=False)
            ball((189,1233,122),(82,41,77),moss,7,3,sm=False)
            with b.detail():
                for i in range(3):gem((165+i*19,1190,157),(18,68-i*9,23),pine,n=4)
    tube([(-19,333,14,10),(-25,452,43,16),(10,602,37,17),(35,697,14,28),(65,777,-45,20),(37,806,-79,1)],wood,6,K)
    tube([(13,1161,0,57),(-31,1278,0,39),(22,1358,0,21),(13,1417,0,0)],[bark,oak,ivory,ivory],7,K,smooth=False)
    rod((-20,1270,0),(-115,1331,-23),25,wood,1,6,K)
def fracture(rows,c=gold,e=1):
    for (x,y,z,w),(u,v,t,r) in zip(rows,rows[1:]):
        plate_=[(x-w,y,z),(x+w,y,z),(u+r,v,t),(u-r,v,t)]
        f=[[plate_[0],plate_[1],plate_[2]],[plate_[0],plate_[2],plate_[3]]]
        b.tri(f,None,None,P,c,emit=e)
def toll():
    haft(2,navy,oak,gold)
    # heavy offset clapper end beneath the shackle
    lat([(715,54),(795,182),(877,243),(1010,259),(1114,220),(1190,101),(1230,75)],[copper,'145067',teal,'12606b',navy,gold],16,smooth=True)
    lat([(863,243),(879,257),(896,258),(904,254)],[copper,gold,pale],16)
    lat([(1013,262),(1023,266),(1081,248),(1088,234)],[gold,navy,gold],16)
    lat([(1123,215),(1136,206),(1152,185)],[copper,gold],16)
    hoop((0,1251,0),88,32,gold,14,7)
    for i in range(12):
        with b.at(r=(0,i*30,0)):
            jewel(0,1052,253,37,35,14,copper,gold)
            jewel(0,1052,261,18,26,14,ice,teal)
            with b.detail():gem((0,880,258),(12,12,10),navy,n=5)
    for a in (0,151,254):
        with b.at(r=(0,a,0)):
            fracture([(0,781,169,2),(-57,818,204,13),(25,886,264,15),(0,947,262,11),(38,1018,268,13),(6,1104,234,8),(13,1155,170,1)],pale,1.3)
            fracture([(0,947,260,12),(-74,976,252,9),(-106,1004,241,0)],gold)
    # right handed laid cord
    a=np.linspace(0,2*pi*13,13*9+1)
    tube([(34*cos(t),324+t*3.88,34*sin(t),14) for t in a],'efa958',4,H)
    for y in (334,654,705):
        lat([(y-11,37),(y,50),(y+14,47),(y+23,30)],[copper,gold,copper],10)
    with b.at((0,696,0)):
        ball((0,0,0),(71,56,67),sky,9,4,W)
        for s in S:
            with mirror(s),b.at(r=(0,15*s,-9*s)):
                blade([(16,0,0,13,19,37),(86,-36,15,39,24,35),(112,-141,34,41,8,28),(173,-213,45,28,38,22),(242,-245,14,4,50,14)],[sky,'228bdc'],W)
                for sign in S:
                    line([(175,-181,38),(202,-227,32+sign*21),(222,-270,28)],6,pale,5,W)
                
def hut():
    # back faces out along -Z. Leave the scarf channel open on the left.
    with b.at((38,-159,-210),(0,180,0)):
        for s in S:
            with mirror(s):
                tube([(91,-176,-112,24,16),(91,-143,-183,27,21),(91,71,-211,23,19),(91,121,-148,25,18),(91,112,-92,23,15)],wine,7,H,sq=.52)
                box((91,-92,-192),(55,28,48),gold,5)
        box(O,(383,283,236),brown,14,'planks')
        plate([(-189,126),(189,126),(0,263)],0,229,oak,'planks')
        for j in range(5):
            box((0,-98+j*49,0),(390,45,245),['a35036','c47144'][j%2],0,'bark')
        box((0,-139,0),(436,43,286),navy,7)
        box((0,-107,97),(419,23,94),snow,6,P)
        for s in S:
            with mirror(s):
                for z in (-112,112):box((173,12,z),(35,261,38),brown,0,K)
                with b.at((111,186,0),(0,0,-32)):
                    box(O,(282,46,313),navy,6)
                    box((0,33,0),(295,58,334),snow,13,'snow')
                for j in range(4):
                    rod((222,118,-99+68*j),(225,56+(-1)**j*18,-99+68*j),16,ice,1,5,P,smooth=False)
        # hearth, cellar, little four-pane bullseye
        disc((0,172,124),52,24,navy,12)
        disc((0,172,138),43,8,gold,12,P,.97)
        for a in [0,90]:box((0,172,145),(9,93,9),brown,r=(0,0,a))
        box((-76,-6,125),(132,202,28),bark)
        box((-76,-6,140),(102,176,7),flame,l=P,e=.83)
        with b.at((-130,-6,146),(0,-21,0)):
            box((51,0,0),(106,183,16),'326281',5,K)
            for y in [-67,67]:box((49,y,10),(101,16,12),navy)
            ball((86,0,14),10,gold,6,3)
        box((85,9,131),(130,134,35),brown)
        box((85,9,149),(106,111,7),flame,l=P,e=.9)
        for a in [0,90]:box((85,9,155),(10,120,9),wine,r=(0,0,a))
        box((85,-60,149),(150,21,56),snow,4,P)
        for s in S:
            with mirror(s):
                for y in [-73,91]:box((184,y,123),(29,21,25),copper,3)
                for z in [-64,65]:box((198,-4,z),(12,183,17),brown,l=K)
                box((199,-10,0),(14,17,186),brown,r=(-49,0,0))
        box((-128,249,-53),(65,195,70),navy,6)
        box((-128,333,-53),(87,31,92),'496783',6)
        box((-128,355,-53),(93,24,96),snow,5,P)
        box((-128,368,-53),(50,4,54),ink)
def crown():
    with b.at((0,0,-7)):
        hoop((0,382,0),225,7,gold,32,5,1.25,(90,0,0))
        for i in range(-2,4):
            with b.at(r=(0,21*i+48,0)):
                h=[460,533,627,561,527,483][i+2]
                
                with b.at((0,0,225)):
                    plate([(-43,375),(43,375),(46,426),(0,h),(-46,426)],0,36,gold)
                    for s in S:
                        with b.at(r=(0,0 if s==1 else 180,0)):
                            plate([(-35,394),(35,394),(36,425),(0,h-22),(-36,425)],20,7,blue)
                            jewel(0,431,25,22,37,9,copper,pale)
                            jewel(0,431,32,10,21,6,flame)
                    if i in (-1,0,1):jewel(0,h-36,0,14,37,24,pale,gold)
        for j in [-1,1]:
            with b.at(r=(0,48+21*j,0)):
                cut([(-27,463),(0,548),(27,463),(0,429)],246,20,blue,lapis)
                jewel(0,467,261,14,29,12,pale,gold)
        for a in [-11,131,-31,151]:
            with b.at(r=(0,a,0)):
                jewel(0,393,225,26,40 if a!=-31 else 24,21,blue,gold)
                jewel(0,396,241,10,18,7,pale)
def garden():
    with b.at((61,34,0),(0,0,-14)):
        lat([(-62,124,142),(-33,155,164),(19,149,163),(67,116,129),(99,36,59)],[bark,pine,green,moss],9)
        for i in range(6):
            with b.at(r=(0,60*i,0)):
                gem((0,-7,139),(55,84 if i%2 else 67,35),green if i%2 else pine,n=5,r=(-14,0,0))
        with b.at((8,64,21),(0,29,14)):
            for i in range(-2,3):
                h=129-abs(i)*19
                box((i*34,h/2,0),(10,h,13),ink)
                gem((i*34,h,0),(13,24,10),gold,n=4)
            for y in (30,78):box((0,y,0),(174,10,14),copper)
            for x in S:box((87*x,37,0),(26,112,36),'a88680',l=R)
        for x,y,z in [(92,71,53),(-69,56,72),(34,65,-85),(61,58,100)]:
            ball((x,y,z),(49,27,39),green if x>80 else moss,6,3,sm=False)
        for i,(x,z,y) in enumerate([(30,171,-102),(146,94,-165),(159,-68,-128),(44,-162,-91)]):
            line([(x*.7,26,z*.7),(x,-12,z),(x,y,z)],6,pine,4,K)
            bud((x,y,z),1.14 if i==1 else .93,True)
def bellhat():
    with b.at((0,0,-12),k=(1,1,1.13)):
        lat([(92,213),(102,235),(121,236),(129,211),(170,186),(191,176),(268,157),(287,145),(317,108),(323,52)],[copper,gold,navy,teal,copper,navy,teal,gold,copper],16)
        lat([(163,194),(174,191),(182,184)],[gold,pale],16)
        lat([(263,163),(274,166),(280,154)],[gold,copper],16)
        for i in range(1,12):
            with b.at(r=(0,30*i,0)):
                jewel(0,222,171,31,38,13,copper,gold)
                jewel(0,222,177,16,26,12,teal,sky)
        hoop((0,349,0),46,16,gold,12,6)
        fracture([(-21,103,235,8),(11,149,218,33),(-39,232,180,24),(19,276,168,10),(-11,318,115,4)],flame,.86)
        fracture([(-37,226,180,7),(-89,250,149,8),(-106,286,103,2)],gold,.83)
        with b.at((0,179,213),(7,0,0)):
            ball(O,(92,82,41),brown,12,5,M)
            ball((0,-4,8),(82,77,44),gold,12,5,M)
            ball((0,-5,23),(72,66,39),pale,14,6,P,.83)
            ball((2,-1,54),(36,48,19),ink,12,6)
            ball((-13,21,68),(12,15,6),white,6,3,P,.9)

gear={'we_hearth':hearth,'we_noon':noon,'we_root':root,'we_toll':toll,'wr_b_hut':hut,'wr_h_noon':crown,'wr_s_garden':garden,'wr_h_bell':bellhat}
def equipment():
    for name,draw in gear.items():
        fresh()
        with b.at(r=(0,-90 if name.startswith('we') else 0,0)):draw()
        save(name,.085 if name.startswith('we') else .048)
if 'gear' in args or 'build' in args:equipment()
def read(name):
    path=OUT/(name+'.glb') if name!='hero' else ROOT/'game/models/hero.glb'
    buf=path.read_bytes()
    size=struct.unpack_from('<I',buf,12)[0]
    js=json.loads(buf[20:20+size])
    def get(i):
        acc=js['accessors'][i];v=js['bufferViews'][acc['bufferView']]
        k={5126:'<f4',5125:'<u4',5121:'u1',5123:'<u2'}[acc['componentType']]
        return np.frombuffer(buf,k,v['byteLength']//np.dtype(k).itemsize,28+size+v.get('byteOffset',0)).reshape(acc['count'],-1)
    for m in js['nodes']:
        if 'mesh' not in m:continue
        for p in js['meshes'][m['mesh']]['primitives']:
            yield m['name'],{k:get(i) for k,i in p['attributes'].items()},get(p['indices']).reshape(-1,3)
def item(name,yaw=0,p=O,r=None,k=1,far=False,pose=0):
    a=rot(0,yaw) if r is None else r
    for node,d,i in read(name):
        if node not in (('mesh',) if far else ('mesh','det')):continue
        v=d['POSITION'];n=d['NORMAL'];c=d['COLOR_0']/255.;u=d['TEXCOORD_1']
        if name=='hero':
            v=v@rot(0,180);n=n@rot(0,180)
            if pose:
                v,n=posehero(d,v,n,pose)
        t=a*np.broadcast_to(k,(3,))
        if np.linalg.det(t)<0:i=i[:,::-1]
        yield (v@t.T+p,n@np.linalg.inv(t),c,u,i)
def posehero(d,v,n,pose):
    points=v.copy();ns=n.copy()
    for s in S:
        sh=np.array([s*.195,1.435,0]);el=[s*.235,1.165,0]
        if pose==3:
            target=np.array([s*.137,1.156,.4])
            hip=[s*.095,.97,0];knee=np.array([s*.105,.52,0])
            thigh=rot(-75,0,43*s)
            shin=rot(10,0,6*s)
            for l in range(3):
                wt=(d['WEIGHTS_0']*(d['JOINTS_0']==(8 if s>0 else 14)+l)).sum(1)[:,None]
                t=thigh if l==0 else shin
                orig=hip if not l else knee
                dest=hip if not l else hip+thigh@(knee-hip)
                points+=wt*((v-orig)@t.T+dest-v)
                ns+=wt*(n@t.T-n)
        elif pose==2:
            rad= -65
            target=np.array([-.226,1.077,.386])+rot(0,0,rad)@np.array([0,.507 if s>0 else 0,0])

        elif s==-1:
            target=np.array([-.447,1.119,.347])
        else:continue
        hand=np.array([s*.264,.85,.026])
        u=np.linalg.norm(np.subtract(el,sh))
        vlen=np.linalg.norm(np.subtract(hand,el))
        direction=norm(target-sh)
        dist=np.linalg.norm(target-sh)
        along=(u*u-vlen*vlen+dist*dist)/(2*dist)
        bend=np.array([s*.54,-1.,-.39])
        elbow=sh+direction*along+norm(bend-direction*(direction@bend))*sqrt(max(0,u*u-along*along))
        def basis(q):
            y=norm(q);z=norm(np.cross([1,0,0],y));return np.stack([np.cross(y,z),y,z],1)
        upper=basis(elbow-sh)@basis(np.subtract(el,sh))
        lower=basis(target-elbow)@basis(np.subtract(hand,el))
        j=5 if s>0 else 11
        for l in range(3):
            w=(d['WEIGHTS_0']*(d['JOINTS_0']==j+l)).sum(1)[:,None]
            t=upper if l==0 else lower
            here=[sh,el,hand][l];to=[sh,elbow,target][l]
            points+=w*((v-here)@t.T+to-v)
            ns+=w*(n@t.T-n)
    if pose==3:
        wt=(d['WEIGHTS_0']*((d['JOINTS_0']>=17)&(d['JOINTS_0']<=20))).sum(1)[:,None]
        pivot=[0,1.42,-.13];t=rot(46)
        points+=wt*((v-pivot)@t.T+pivot-v)
        ns+=wt*(n@t.T-n)
    return points,norm(ns)
def outfit(j,back=False,far=False):
    yaw=157 if back else -14
    t=rot(0,yaw)
    yield from item('hero',yaw,pose=2 if j==1 else 1)
    if j==1:pos=(-.226,1.077,.386);a=rot(0,0,-65)@rot(0,-83)
    else:pos=(-.447,1.119,.347);a=rot(0,0,18)@rot(0,-107)
    yield from item(list(gear)[j],p=t@pos,r=t@a,far=far)
    name=list(gear)[j+4]
    for s in S if j==2 else [1]:
        pt=[(0,1.4,-.17),(0,1.58,0),(.195*s,1.435,0),(0,1.58,0)][j]
        yield from item(name,yaw,t@pt,k=(s,1,1))
def view(name,back=False,far=False,angle=0):
    if name in gear or name=='hero':
        yaw= (-69 if name.startswith('we_') else 151 if name=='wr_b_hut' else -31 if name=='wr_s_garden' else -24)
        yield from item(name,yaw+180*back,far=far)
    else:
        t=rot(0,148 if back else -38)
        yield from assembly(name,t,far,angle)
def assemble(batch):
    v,n,c,u,i=zip(*batch);offset=np.cumsum([0]+[len(q) for q in v])
    return (*(np.vstack(q) for q in [v,n,c,u]),np.vstack([f+o for o,f in zip(offset,i)]))
def setup():
    global cam,sc,material,bg,key,rim,fill
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    def obj(data):
        o=bpy.data.objects.new('studio',data);sc.collection.objects.link(o);return o
    cam=obj(bpy.data.cameras.new('Portrait'));cam.data.type='ORTHO';cam.data.clip_end=200;sc.camera=cam
    sc.render.engine='CYCLES';sc.cycles.samples=8 if 'final' in args else 3
    sc.cycles.use_denoising=True;sc.cycles.max_bounces=2
    pref=bpy.context.preferences.addons['cycles'].preferences
    devices=pref.get_devices_for_type('OPTIX')
    if devices:
        pref.compute_device_type='OPTIX';sc.cycles.device='GPU'
        for dev in devices:dev.use=dev.type=='OPTIX'
        sc.cycles.denoiser='OPTIX'
    sc.render.film_transparent=True
    sc.render.resolution_percentage=100;sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.world=bpy.data.worlds.new('atelier');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes['Background']
    def sun(az,el,col,ang):
        o=obj(bpy.data.lights.new('day','SUN'));o.rotation_euler=(radians(90-el),0,radians(az));o.data.color=col;o.data.angle=ang;return o.data
    key=sun(-43,51,(1,.81,.64),.27);rim=sun(137,33,(.59,.79,1),.36);fill=sun(55,14,(.72,.81,1),.52)
    material=bpy.data.materials.new('enamel');material.use_nodes=True
    nt=material.node_tree;bs=nt.nodes['Principled BSDF']
    for k,v in [('tint','Base Color'),('glow','Emission Color'),('metal','Metallic')]:
        attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name=k
        nt.links.new(attr.outputs[0],bs.inputs[v])
    bs.inputs['Emission Strength'].default_value=1.93
    bs.inputs['Roughness'].default_value=.45;bs.inputs['Specular IOR Level'].default_value=.29
def studio_model(label,v,n,c,u,i):
    me=bpy.data.meshes.new(label);me.from_pydata(v[:,[0,2,1]]*[1,-1,1],[],i)
    me.polygons.foreach_set('use_smooth',np.ones(len(i),dtype=bool))
    me.normals_split_custom_set_from_vertices(norm(n[:,[0,2,1]]*[1,-1,1]).tolist())
    def attr(k,x):
        at=me.color_attributes.new(name=k,type='FLOAT_COLOR',domain='POINT')
        at.data.foreach_set('color',np.ascontiguousarray(np.c_[x,np.ones(len(x))],np.float32).ravel())
    attr('tint',c[:,:3]*(.2+.8*c[:,3:]))
    attr('glow',c[:,:3]*np.maximum(u[:,1:],0))
    attr('metal',np.repeat(np.isin(u[:,0],[21,24])[:,None]*.47,3,axis=1))
    me.materials.append(material)
    ob=bpy.data.objects.new(label,me);sc.collection.objects.link(ob)
    return ob
def shoot(label,groups,cols,w,h,night=False,pad=.86):
    from PIL import Image,ImageFilter
    rows=(len(groups)+cols-1)//cols
    bg.inputs[0].default_value=(.13,.187,.38,1) if night else (.57,.71,1,1)
    bg.inputs[1].default_value=.5 if night else .62
    key.energy=1.03 if night else 3.28;key.color=(.44,.66,1) if night else (1,.85,.69)
    rim.energy=1.68 if night else 4;fill.energy=.42 if night else .89
    if label.startswith('mt_evening'):
        if night:
            key.energy=1.65;key.color=(.52,.69,1)
            rim.color=(1,.46,.25);rim.energy=3.85;fill.energy=.63
            bg.inputs[1].default_value=.72
        else:
            rim.color=(.68,.78,1);fill.energy=1.11
    else:rim.color=(.59,.79,1)
    allg=[]
    for j,(g,el) in enumerate(groups):
        v,n,c,u,i=assemble(list(g))
        a=rot(el);v=v@a.T;n=n@a.T
        allraw=v
        size=np.ptp(v,axis=0)
        k=pad/max(size[0]/(w/h),size[1])
        v=(v-.5*(v.max(0)+v.min(0)))*k+[((j%cols)-(cols-1)/2)*w/h,(rows-1)/2-j//cols,0]
        allg.append((v,n,c,u,i))
    v,n,c,u,i=assemble(allg)
    ob=studio_model(label,v,n,c,u,i)
    me=ob.data
    cam.location=(0,-30,0);cam.rotation_euler=(pi/2,0,0);cam.data.ortho_scale=max(cols*w/h,rows)
    sc.render.resolution_x=w*cols;sc.render.resolution_y=h*rows
    staged=label.startswith('lineup') or label in ('mt_evening','mt_evening_night')
    if staged:
        # The lineup shares a single floor. Keep all distances in game units.
        floor=(np.array([0.,-.004,0.])@a.T-.5*((allraw.max(0)+allraw.min(0))))*k
        bpy.ops.mesh.primitive_plane_add(size=80,location=(0,-floor[2],floor[1]),rotation=(radians(el),0,0))
        pl=bpy.context.object;mat=bpy.data.materials.new('slate');mat.use_nodes=True
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.047,.068,.14,1) if label=='mt_evening_night' else (.146,.206,.298,1)
        mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.88
        pl.data.materials.append(mat)
    lamp=None
    if night and label.startswith('mt_evening'):
        # Use the lantern glass, the only large luminous volume, as the source.
        lit=(u[:,1]>.85)&(u[:,1]<.87)
        loc=v[lit].mean(0)
        lamp=bpy.data.objects.new('Tail light',bpy.data.lights.new('Hearth','POINT'))
        sc.collection.objects.link(lamp)
        lamp.location=loc[[0,2,1]]*[1,-1,1]
        lamp.data.color=(1,.39,.116);lamp.data.energy=10*k*k;lamp.data.shadow_soft_size=.32*k
    sc.render.filepath=str(CACHE/'proof.png')
    bpy.ops.render.render(write_still=True)
    if lamp:bpy.data.objects.remove(lamp,do_unlink=True)
    if staged:bpy.data.objects.remove(pl,do_unlink=True)
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(me)
    im=Image.open(sc.render.filepath).convert('RGBA')
    y,x=np.ogrid[:h,:w];f=np.maximum(0,1-1.75*((x/w-.5)**2+(y/h-.42)**2))
    base,extra=([10,14,33],[20,27,42]) if night else ([49,62,89],[60,71,75])
    tile=np.uint8(base+f[...,None]*extra)
    if night and label.startswith('mt_evening_'):
        # Dusk behind the transparent Cycles pass. Stars stop at the horizon.
        t=np.linspace(0,1,h)
        sky=np.array([np.interp(t,[0,.39,.78,1],stops) for stops in
                      [(8,34,86,179),(13,37,59,93),(39,89,119,106)]]).T
        tile=np.uint8(sky[:,None,:]+f[...,None]*[9,14,23])
        rng=np.random.default_rng(112)
        for j in range(int(w*h/4200)):
            xx,yy=rng.integers([1,1],[w-1,h*.8])
            tile[yy,xx]=np.minimum(255,tile[yy,xx]+rng.uniform(27,157)*(1-yy/h))
    A=Image.fromarray(np.tile(tile,(rows,cols,1)))
    A.paste(im,(0,0),im)
    if night:
        threshold,radius,strength=(152,.012,.65) if label.startswith('mt_evening') else (128,.026,.41)
        bright=np.maximum(np.float32(A)-threshold,0)
        glow=Image.fromarray(np.uint8(np.minimum(bright*1.8,255))).filter(ImageFilter.GaussianBlur(w*radius))
        A=Image.fromarray(np.uint8(np.minimum(np.float32(A)+np.float32(glow)*strength,255)))
    A.save(PIC/(label+'.png'))
    if label=='review' and 'final' in args:
        for j,name in enumerate(list(gear)+list(pets)):
            x=(j%cols)*w;y=(j//cols)*h
            A.crop((x,y,x+w,y+h)).save(PIC/((name if j<8 else 'pt_'+name)+'.png'))
    print('Saved',label,flush=True)
def boards():
    setup()
    big='final' in args
    for mode in ['review','back','night','far']:
        if mode not in args:continue
        back=mode=='back';far=mode=='far';night=mode=='night'
        names=list(gear)
        if 'eight' not in args:names+=list(pets)
        if far:names=names[:4]+names[8:]
        w,h=(864,1140) if big else (330,386)
        shoot(mode,[(view(name,back,far),12 if not name.startswith('we') else 5) for name in names],4,w,h,night)
    if 'fit' in args:
        shoot('fittings',[(outfit(j,back),6) for back in [False,True] for j in range(4)],4,720 if big else 365,880 if big else 444)



manifest={}
@contextmanager
def part(key,origin=O):
    fresh(origin)
    yield
    name=prefix+who+'_'+key
    save(name,.047 if prefix=='pt_' else .19)
    data=entry['parts'][key]=dict(origin=(np.array(origin)*.001).round(7).tolist(),mesh=stats(b)[0],det=stats(b)[1])
    if 'warm' in b.anchor:data['warm']=b.anchor['warm']
def eye(x,y,z,w,h,ang=0,c=ink):
    with b.at((x,y,z),(0,ang,0)):
        ball(O,(w,h,w*.59),c,9,5)
        with b.detail():
            ball((-w*.26,h*.42,w*.52),(w*.3,w*.32,w*.14),white,6,3,P,.22)
            gem((w*.31,-.42*h,w*.52),(.14*w,.12*h,.09*w),sky,n=4)
def drift():
    with part('body',(0,157,0)):
        lat([(95,75,76),(116,151,117),(168,160,132),(246,126,116),(288,72,80)],['589ed7',ice,snow,white],11,P,smooth=True)
        tube([(-66,271,-67,37),(-129,227,-108,34),(-192,189,-168,24),(-208,156,-205,27)],wine,6,W,sq=.5)
        with b.detail():
            for j in range(3):rod((-203+j*14,166,-201),(-222+j*14,122,-224),6,flame,n=5,l=W)
        for y in [153,202]:disc((0,y,129),13,9,navy,7)
    with part('head',(0,250,0)):
        lat([(223,84,70),(247,133,112),(297,143,125),(354,106,102),(368,73,78)],['83c7ed',snow,white,snow],12,P,smooth=True)
        lat([(217,132,122),(233,158,138),(268,146,131),(278,124,116)],[wine,'dc3c37',flame],12,W,smooth=True)
        for s in S:
            with mirror(s):
                eye(58,311,110,17,24,23)
                with b.detail():ball((86,292,99),(18,9,6),'eb847d',6,3,r=(0,30,0))
        rod((0,294,112),(-11,290,193),18,'ff6926',3,8,P)
        with b.at((0,356,0),(-4,10,-7)):
            box((0,63,0),(157,150,136),'bb5938',9,K)
            plate([(-80,117),(0,196),(80,117)],0,133,brown,K)
            for s in S:
                with mirror(s):
                    with b.at((49,153,0),(0,0,-37)):
                        box(O,(142,30,181),navy,5)
                        box((0,19,0),(148,32,189),snow,7,P)
                    box((69,62,65),(16,136,16),brown)
                    with b.detail():rod((92,112,50),(92,66,50),12,ice,0,5,P)
            for y in (15,56,99):box((0,y,-67),(149,35,10),wood,l=K)
            jewel(0,55,-74,28,36,7,gold)
            for z in (-43,38):box((0,50,z),(166,123,12),brown,l=K)
            disc((0,81,70),50,14,brown,10)
            disc((0,81,80),39,11,flame,10,P,1.1)
            rod((0,21,61),(0,21,117),10,gold)
            box((0,-1,0),(187,24,158),navy)
            b.mark('warm',(0,81,96))
            box((0,83,89),(79,7,7),copper)
            box((0,84,89),(7,79,7),copper)
    for s in S:
        with part('leg_'+side(s),(s*74,128,0)),mirror(s),b.at((74,0,0),(0,12,0)):
            lat([(0,57,82,15),(18,66,91,15),(54,62,88,15),(74,54,60),(122,54,55),(149,39,40)],[ink,navy,'406389',navy,brown],8,W,sq=.7)
            lat([(77,55),(88,65),(107,64),(111,51)],[copper,'db5140',gold],8,W)
            with b.detail():
                for i in range(3):box((i*15-15,96,61),(7,16,5),ivory,r=(0,0,29))
        with part('arm_'+side(s),(s*132,216,0)),mirror(s):
            tube([(116,229,0,22),(165,179,21,29),(187,148,56,32)],snow,7,P)
            ball((189,146,54),(47,59,46),'cc3639',7,4,W,r=(-20,0,24))
            gem((174,158,94),(23,28,24),wine)
            rod((164,179,24),(172,171,34),40,navy,n=7)
def quadruped(cat):
    c,d,t=(gold,'de8941',lapis) if cat else (oak,bark,pine)
    x,h,z,back=(81,145,117,-131) if cat else (69,242,124,-143)
    with part('body',(0,h+34,-20)):
        tube([(0,h+58,back-80,33,43),(0,h+58,back,111,112),(0,h+46,-28,105,94),(0,h+57,94,107,116),(0,h+83,z+52,62,75)], [d,c,c,d,c] if cat else [pine,green,green,pine,bark],10,R if cat else K,smooth=False,sq=.83)
        if cat:
            for s in S:
                with b.at(r=(0,90*s,0)):
                    fracture([(-133,147,90,3),(-80,184,110,15),(-93,208,113,9),(-29,220,111,9),(-6,243,105,7),(9,266,93,2) ],ivory,1.31)
                    fracture([(-78,184,111,10),(17,172,112,6),(42,190,112,1)],flame,1.18)
            lat([(228,99,103,99),(243,117,117,97),(282,108,103,114),(289,101,98,114)],[gold,blue,pale],10)
            disc((0,218,218),53,26,copper,12)
            disc((0,218,235),46,13,pale,12)
            disc((0,218,245),33,9,flame,10,P,.91)
            with b.detail():
                for i in range(8):
                    with b.at((0,218,231),(0,0,45*i)):jewel(0,52,0,8,15,6,gold)
        else:
            tube([(0,301,86,87),(0,352,131,78),(0,441,146,62)],[oak,wood,ivory],8,K)
            for s in S:
                with mirror(s):
                    for i in range(4):
                        gem((49,363,-158+i*60),(55,48,52),green,n=6)
                        gem((73,360,-140+i*61),(45,62-(i%2)*13,56),[moss,green][i%2],n=5,r=(-34,0,-18))
                        with b.detail():gem((101,324,-120+i*53),(7,13,12),ivory,n=5)
    for s in S:
        for j,u in enumerate([z,back]):
            with part('leg_'+('b' if j else 'f')+side(s),(s*x,h,u)),mirror(s),b.at((x,0,u),(0,7,0)):
                if cat:
                    lat([(0,45,61,9),(24,54,69,10),(57,49,53),(87,36,40),(145,52,57),(197,42,40)],[d,ivory,c,d,c],7,R)
                    lat([(57,51,54),(75,46,49),(83,44,45)],[blue,pale],7)
                else:
                    lat([(0,29,39,9),(38,34,41,5),(57,20),(127,18,21,-26 if j else 8),(193,29,31),(252,46,51),(300,25)],[bark,ivory,oak,wood,oak,bark],7,K)
                    with b.detail():rod((0,121,-22 if j else 7),(8,159,-56 if j else -29),14,oak,1,5,K)
    with part('tail',(0,h+79,back-71)):
        if cat:
            tube([(0,212,-174,36),(17,203,-278,28),(69,260,-330,28),(102,387,-314,32),(99,443,-270,40),(61,455,-221,39),(41,446,-207,26)],[d,gold,d,blue,lapis,blue,pale],8,R,smooth=False)
            ball((47,449,-211),(39,38,33),pale,7,4,R,sm=False)
            with b.detail():rod((95,356,-318),(99,379,-316),37,pale,39,8)
        else:
            tube([(0,315,-186,25),(0,349,-232,41),(0,420,-249,2)],[ivory,moss,pine],7,K,smooth=False)
    if cat:cathead()
    else:fawnhead()
def cathead():
    with part('head',(0,278,127)):
        with b.at((0,375,154),(0,-5,6)):
            lat([(-110,64,62),(-76,134,96),(-24,158,128),(56,139,116),(95,98,78),(103,47,48)],['dc8748',gold,'ffcf79',gold,'f09c42'],12,R,sq=.82)
            for s in S:
                with mirror(s):
                    cut([(43,68),(153,32),(135,176),(99,149)],6,72,lapis,blue)
                    cut([(77,76),(138,56),(125,146)],56,29,blue,sky)
                    eye(69,1,116,28,36,21)
                    for i in range(2):
                        with b.at(r=(0,81+i*25,0)):
                            cut([(-18,54),(0,-15),(18,54),(0,78)],136-i*5,9,copper,'df7235',R)
                    with b.at(r=(0,153,0)):
                        cut([(-21,57),(2,-16),(20,57),(0,96)],112,10,copper,'dc8742',R)
                    ball((30,-44,111),(46,32,23),ivory,7,3,R)
                    with b.detail():
                        for j in range(2):rod((81,-30-j*14,106),(161,-24-j*23,129),4,navy,1,4)
                        jewel(67,46,109,22,6,5,copper)
            gem((0,-27,137),(19,13,8),wine,n=5)
            jewel(0,60,119,21,34,9,blue,lapis)
            jewel(0,61,126,9,19,7,pale)
def fawnhead():
    with part('head',(0,406,149)):
        with b.at((0,464,167),(-3,5,-5)):
            lat([(-97,31,46,56),(-55,85,98,18),(19,109,103),(77,87,72),(92,53,54)],[ivory,wood,oak,bark],10,K)
            for s in S:
                with mirror(s):
                    cut([(56,39),(113,102),(201,117),(165,46),(86,8)],0,39,pine,green)
                    cut([(83,43),(176,101),(141,46)],29,19,'ffbd90',ivory)
                    eye(61,0,85,21,29,28)
                    tube([(47,60,4,23),(70,126,0,15),(107,168,-10,14),(127,227,-26,1)],[bark,oak,wood,ivory],6,K,smooth=False)
                    rod((99,159,-9),(163,185,9),12,ivory,1,5,K)
                    rod((75,131,0),(55,185,8),11,wood,0,5,K)
                    gem((55,70,-39),(54,42,62),pine,n=6)
                    gem((33,60,-67),(40,63,45),green,n=5,r=(0,0,27))
                    gem((38,68,56),(39,57,40),green,n=5,r=(0,0,-27))
                    with b.detail():
                        for i in range(3):gem((77+i*7,-29+i*9,78-i*9),(6,5,6),ivory,n=4)
            ball((0,-46,93),(56,42,54),ivory,8,4)
            ball((0,-33,143),(28,16,13),ink,7,3)
            for j in range(3):
                gem((0,-92-j*26,65-j*11),(47-j*6,44,29),ivory,n=5)
            line([(52,98,19),(14,139,37),(0,140,77),(0,112,100)],6,pine,5,K)
            bud((0,109,109),1.29)
            b.mark('warm',(0,62,127))
def bellpet():
    with part('body'):
        lat([(-142,144),(-127,179),(-109,184),(-99,162),(-47,129),(57,109),(95,96),(111,64),(115,36)],[copper,gold,navy,teal,'115574',navy,gold,copper],14,smooth=True)
        for y,r in [(-57,139),(64,111)]:
            lat([(y-8,r),(y,r+5),(y+10,r-3)],[gold,pale],14)
        for i in range(1,10):
            with b.at(r=(0,i*36,0)):
                jewel(0,5,121,32,51,12,copper,pale)
                jewel(0,5,129,18,35,9,sky,teal)
        lat([(108,31),(127,40),(150,25),(203,22),(216,34),(236,33),(247,13)],[gold,navy,wine,navy,gold,pale],9)
        hoop((0,271,0),37,11,gold,10,5)
        rod((0,-123,0),(0,-179,0),15,copper)
        ball((0,-179,0),33,gold,9,4,M)
        # Monocle over one very self-satisfied eye
        with b.at((0,-12,128),(-11,0,0)):
            disc(O,92,46,brown,12)
            disc((0,0,24),85,16,gold,12)
            ball((0,0,30),(72,72,30),gold,12,4,P,.89)
            eye(3,8,57,33,51,0,ink)
            tube([(-65,54,45,7),(-16,79,49,14),(34,70,49,10),(67,53,45,2)],ink,6)
            with b.detail():
                for i in range(11):gem((72+i*4,-50-10*i,24-i*3),6,gold,n=4)
    for s in S:
        with part('arm_'+side(s),(s*101,22,0)),mirror(s):
            with b.at((105,22,0),(0,0,10*s)):
                blade([(0,2,0,0,-19,20),(48,-20,11,-16,-37,18),(95,-42,22,4,-46,16),(142,-4,38,32,-27,14),(178,42,42,24,-30,13),(215,61,35,9,-45,12),(264,54,22,-9,-54,9)],[sky,'2586d7'],W)
                for z in [-1,1]:
                    line([(215,104,35),(215,61,35+z*13),(215,17,35)],5,pale,5)
                    with b.detail():
                        jewel(241,60,30+z*10,10,18,4,gold)
                ball((7,0,0),32,gold,7,3,M)

pets={'drift':('two','The Winter That Walked',drift),'sandcat':('four','The Buried Noon',lambda:quadruped(True)),'fawn':('four','Grandmother Root',lambda:quadruped(False)),'bell':('float','The Bell Nobody Rang',bellpet)}

def distant():
    with part('all'):
        if who=='drift':
            lat([(86,122,104),(178,153,137),(317,138,120),(367,89,84)],snow,7,P)
            lat([(214,159,148),(263,153,144)],wine,7,W)
            box((0,420,0),(167,147,146),wood)
            plate([(-118,471),(0,582),(118,471)],0,199,snow,P)
            disc((0,444,79),45,20,pale,6,P,1)
            for s in S:
                box((72*s,66,0),(111,132,177),navy)
                gem((193*s,147,47),(51,67,52),wine,n=4)
                gem((56*s,313,108),(21,29,15),ink,n=4)
            gem((0,293,149),(18,21,44),flame,n=4)
        elif who=='bell':
            lat([(-147,169),(-98,158),(83,99),(118,38)],[gold,teal,gold],8)
            gem((0,181,0),(43,115,43),gold,n=6)
            disc((0,0,142),86,37,pale,9,P,.87)
            gem((0,3,176),(39,61,19),ink)
            for s in S:
                tube([(s*96,11,0,25),(s*214,-30,22,51),(s*316,79,79,37)],sky,4,W)
        else:
            cat=who=='sandcat';y=366 if cat else 471
            gem((0,y,154),(172,145,153) if cat else (139,127,150),gold if cat else wood,n=8)
            with b.at((0,y,154)):
                lat([(-88,109,104),(37,148 if cat else 95,120),(93,82,82)],gold if cat else oak,7,P)
            tube([(0,y-160,-212,80),(0,y-160,120,117)],gold if cat else green,7,P)
            for s in S:
                for z in (-123,121):rod((73*s,0,z),(73*s,y-145,z),48 if cat else 26,ivory if cat else oak,42,4,K)
                gem((61*s,y,271),(24,29,16),ink,n=4)
                if cat:gem((106*s,469,164),(55,89,65),blue,n=4)
                else:
                    rod((48*s,y+43,169),(124*s,y+211,156),23,ivory,0,4,K)
                    gem((127*s,y+51,161),(72,41,43),green,n=4)
            if cat:
                gem((0,224,231),(56,48,23),flame,.94)
                tube([(0,205,-191,28),(61,266,-317,39),(102,452,-303,34)],blue,4)
            else:gem((0,574,265),(46,51,33),lilac,.92)
def creature(name,build,source,fn,mount=False):
    global prefix,who,entry
    who=name;prefix='mt_' if mount else 'pt_'
    entry=manifest[name]=dict(build=build,source=source,parts={})
    fn()
    if not mount:distant()
    p=entry['parts']
    entry['triangles']=[sum(m[k] for key,m in p.items() if key!='all') for k in ('mesh','det')]+[p.get('all',{}).get('mesh',0)]
    print(name,entry['triangles'],flush=True)
def hangs(key):
    if key in ('body','all'):return None
    if key=='head':return 'neck'
    if key=='tail_b':return 'tail_a'
    if key.startswith('wing_') and key[-1]!='a':
        return key[:-1]+('a' if key[-1]=='b' else 'b')
    return 'body'

def motion(key,angle=0,fold=0,flying=False):
    if key.startswith('wing_'):
        s=1 if key[5]=='l' else -1
        yaw={'a':0,'b':-1.9,'c':2.1}[key[-1]]
        return rot(0,s*degrees(yaw)*fold,s*angle/3)
    if flying and key.startswith('leg_'):return rot(32)
    return np.eye(3)

def assembly(name,t,far=False,angle=0,off=O,fold=0,flying=False):
    pre='mt_' if name=='evening' else 'pt_'
    parts=manifest[name]['parts']
    frames={}
    for key,d in parts.items():
        if (key=='all')!=far:continue
        parent=hangs(key) if name=='evening' else None
        p=np.array(d['origin'])
        a=t
        if parent:
            a,base=frames[parent]
            p=base+a@(p-parts[parent]['origin'])
        else:p=t@p+off
        if name=='evening':a=a@motion(key,angle,fold,flying)
        frames[key]=(a,p)
        yield from item(pre+name+'_'+key,p=p,r=a,far=far)
joints=ROOT/'joints.json'
if joints.exists():manifest.update(json.loads(joints.read_text()))
if 'pets' in args or 'build' in args:
    for name,spec in pets.items():creature(name,*spec)
    joints.write_text(json.dumps(manifest,indent=2))

# Evening. The primary vanes are cut in a shallow dihedral around a flat
# strip. The inset windows share this strip's frame on both wing surfaces.
midnight='242047';aubergine='442860';iris='6343ac';periwinkle='9381e4'
berry='a23f85';coral='f46560';apricot='ffa657';butter='ffe28d'
claret='892c3c';oxblood='511c34';red='c84135';turq='40c9c9'
def plume(p,q,w,cols,depth=.42,bow=O,n=5):
    p,q=np.array(p),np.array(q)
    rows=[(*(p*(1-t)+q*t+np.array(bow)*4*t*(1-t)),w*k,w*k*depth) for t,k in [(0,.52),(.31,1),(.7,.69),(1,0)]]
    tube(rows,cols,n,F,smooth=False,cap=False)
def vane(p,q,w,h,cols,bend=0,sweep=0,light=0):
    d=np.subtract(q,p)
    x=norm(np.cross([0,1,0],d))
    y=norm(np.cross(d,x))
    def pos(t):return p+t*d+(bend*y+sweep*x)*4*t*(1-t)
    profile=[(0,.66,.64),(.27,1.04,1),(.57,1,.85),(.78,.75,.65),(.93,.32,.3),(1,0,0)]
    if not light:
        # Keep each covert parallel to the wing, even around the fan.
        profile=[(0,.43,.56),(.32,1,1),(.68,.82,.81),(1,0,0)]
        cols=[cols[i] for i in (0,1,3,5)]
    pts=[]
    for t,a,c in profile:
        u=w*a*x;v=h*c*y
        pts.append(pos(t)+np.array([-u,-.39*u+v,.39*u+v,u,.39*u-v,-.39*u-v]))
    tri=[];cc=[]
    for i,(r,s) in enumerate(zip(pts,pts[1:])):
        for j in range(6):
            k=(j+1)%6
            # rings run clockwise about the shaft
            col=np.array([hexc(c) for c in cols[i:i+2]])*[1,.95,.77,.7,.86,.96][j]
            tri.extend([[r[j],s[j],s[k]],[r[j],s[k],r[k]]])
            cc.extend([col[[0,1,1]],col[[0,1,0]]])
    b.tri(tri,None,None,F,np.array(cc))
    b.poly(np.vstack(pts),[(0,1,2,3,4,5)],F,cols[0])
    if light:
        for sign in S:
            # Arched gable with a dark surround and an amber sill.
            def xy(a,t,e):
                f=(t-.57)/.21
                return pos(.57)*(1-f)+pos(.78)*f+a*x+y*sign*((.85-.20*f)*h+e)
            def panel(poly,e,c,emit=0):
                v=[xy(*pt,e) for pt in poly]
                if sign==1:v.reverse()
                b.tri([[v[0],v[i],v[i+1]] for i in range(1,len(v)-1)],None,None,P,c,emit=emit)
            r=min(63,w*.26)*light
            m=.693;dt=1/np.linalg.norm(d)
            def pane(a,h,u,e,c,em):
                panel([(-a,m-h*dt),(a,m-h*dt),(a,m+u*dt),(0,m+(u+a*.9)*dt),(-a,m+u*dt)],e,c,em)
            pane(r+15,r*1.87+13,r*.85,2,midnight,0)
            pane(r,r*1.87,r*.74,4,butter,.94)
            panel([(-r,m-.42*r*dt),(r,m-.42*r*dt),(r,m-.12*r*dt),(-r,m-.12*r*dt)],6,copper)
            with b.detail():
                panel([(-4,m-1.87*r*dt),(4,m-1.87*r*dt),(4,m+1.45*r*dt),(-4,m+1.45*r*dt)],7,copper)
# Root, elbow and wrist on one straight line. Use the same planform in
# the game mesh and the single distance model. Rows run from the tip inward.
HINGES=(359,1740,3170)
HUB=1215
EDGE=412
FLIGHTS=[
    [(1510,1660,-1550),(1070,1170,-1380),(615,642,-1090)],
    [(2820,3370,-1700),(2390,2810,-1760),(1930,2230,-1690)],
    [(3090,5500,384),(3080,5310,-289),(3060,4970,-877),
     (3050,4500,-1328),(3020,3940,-1597)]]

def quills(j):
    for i,(x,tx,tz) in enumerate(FLIGHTS[j]):
        z=EDGE-(i*117 if j==2 else 55)
        p=np.array([x,HUB,z])
        q=np.array([tx,HUB,tz])
        yield i,p,q

def wing(j):
    # Broad overlapping humeral, carpal and metacarpal sections. Each end
    # passes the following pivot, with a tapered lip inside the next section.
    rows=[
        [(201,0,0,222,207),(534,38,-35,269,220),(1190,28,-75,221,167),
         (1710,0,0,176,152),(1895,0,0,0,0)],
        [(1585,0,0,0,0),(1750,0,0,157,134),(2430,16,81,182,130),
         (3115,0,0,157,111),(3325,0,0,0,0)],
        [(3015,0,0,0,0),(3170,0,0,149,116),(3820,37,51,121,88),
         (4500,23,65,0,0)]][j]
    cols=[[aubergine,iris,iris,berry,berry],[berry,berry,coral,apricot,apricot],
          [coral,apricot,butter,apricot]][j]
    tube([(x,HUB+y,EDGE+z,w,h) for x,y,z,w,h in rows],cols,8,F)
    if j==1:ball((1740,HUB,EDGE),(181,154,182),berry,8,3,F)
    if j==0:ball((359,HUB,EDGE),(258,245,285),aubergine,8,3,F)
    # A continuous underwing behind the leading spar, shingled at the cuts.
    web=[
        [(315,201,-292),(880,311,-570),(1750,327,-957),(1900,258,-855)],
        [(1580,263,-860),(1735,358,-945),(2510,371,-1045),(3320,307,-908)],
        [(3010,241,-655),(3250,349,-787),(3710,334,-506),(4175,239,-45)]][j]
    for k,(left,right) in enumerate(zip(web,web[1:])):
        def section(row):
            x,z,u=row
            return np.array([(x,HUB,z),(x,HUB+53,z*.62+u*.38),(x,HUB,u),(x,HUB-35,z*.62+u*.38)])
        b.poly(np.vstack([section(left),section(right)]),([(0,1,2,3)] if k==0 else [])+([(4,5,6,7)] if k==2 else [])+
               [(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],F,'cf5383')
    for i,p,q in quills(j):
        index=[8,5,0][j]+i
        w=[287,325,313][j]
        cols=[butter,apricot,'f35e6b','873590','5935a0',midnight] if index%2==0 else [apricot,'ff8965','c64781','753798','493698',midnight]
        vane(p,q,w,86,cols,0,72 if j==2 else 35,(1 if index%2==0 else .76) if index<9 else 0)
        # Lift the second row just clear of the window insets.
        tip=p*.43+q*.57
        vane(p+[0,48,0],tip+[0,90,0],w*.92,76,[butter,'ffce70',apricot,'f57949',coral,berry],73,35)
        # Smaller row on the underside frames the panes from the ground.
        with (b.detail() if j!=2 else b.at()):
            vane(p+[0,-46,0],tip+[0,-86,0],w*.99,67,
                 [coral,butter,apricot,'f87b51',coral,berry],-75,25)
    if j<2:
        for i in range(5):
            x=HINGES[j]+i*261
            p=np.array([x,HUB+64,EDGE+14])
            c=[berry,aubergine,iris,periwinkle,coral,gold] if not j else [coral,berry,coral,apricot,gold,butter]
            vane(p,p+[516,69,-552],199,94,c,96,42)
            with b.detail():
                vane(p-[0,117,0],p+[525,-163,-536],197,89,c,-86,44)
        with b.detail():
            for i in range(4):
                x=HINGES[j]+i*288
                plume((x,HUB+50,EDGE+116),(x+484,HUB-71,EDGE+76),122,
                    [midnight,iris,berry,apricot] if not j else [berry,coral,apricot,butter],.65,(22,21,113))
    if j==2:
        # The round wrist covers both ends of the tucked spars.
        ball((3170,HUB,EDGE),(192,150,171),apricot,8,4,F)
    if j==1:
        tube([(2920,1250,420,72),(3120,1289,535,105),(3330,1351,656,56),(3535,1380,602,0)],
             [aubergine,berry,gold,butter],7,smooth=False)
def dragonhead():
    with b.at((0,2020,1240),(-4,0,0)):
        tube([(0,-72,-316,161,145),(0,-6,-158,284,275),(0,0,66,295,261),(0,-36,212,222,188),(0,-94,344,167,107)], [aubergine,iris,periwinkle,coral,apricot],12,F,sq=.86)
        # cushion of cream down and a hooked bill
        tube([(0,-118,97,179,123),(0,-170,271,171,83),(0,-169,419,124,67),(0,-157,487,61,41)],ivory,10,F)
        tube([(0,-98,187,167,100),(0,-122,349,168,64),(0,-133,476,103,36),(0,-161,540,43,25)],midnight,10)
        tube([(0,-6,200,138,81),(0,-37,356,167,104),(0,-61,464,114,78),(0,-110,542,68,52),(0,-183,557,9,14)],[butter,apricot,gold,copper,aubergine],10,P,smooth=False)
        for s in S:
            with mirror(s):
                # ear fans behind swept gold-tipped horns
                for i in range(4):
                    plume((178,101-i*67,19),(468-i*22,296-i*155,-433+i*59),112,[midnight,iris,berry if i<2 else coral,apricot],.59,(62,-56,0))
                tube([(149,139,-51,86),(197,237,-152,81),(236,285,-298,60),(267,351,-464,38),(236,483,-582,2)],[aubergine,berry,coral,apricot,butter],8,M,smooth=False)
                with b.detail():rod((186,218,-131),(213,256,-189),96,gold,87,8)
                with b.detail():rod((231,293,-301),(356,370,-411),42,gold,1,6)
                # expressive eye masks, brows and freckled cheeks
                with b.at((216,20,163),(0,49,0)):
                    ball((0,0,4),(129,142,51),midnight,9,4,F,r=(0,0,15))
                    ball((-8,-15,23),(101,111,56),'ffd076',10,5)
                    ball((-14,-14,42),(77,102,58),ink,11,6)
                    with b.detail():ball((-12,-32,67),(61,78,38),'352451',10,5)
                    with b.detail():ball((-21,-11,78),(41,64,35),black,9,5)
                    ball((-37,22,100),(19,26,11),white,7,4,P,.23)
                    with b.detail():gem((11,-57,99),(11,12,6),ice,.24)
                    tube([(-113,67,28,21),(-49,114,32,39),(53,134,26,46),(147,158,-19,29),(224,209,-84,0)],[apricot,butter,ivory,coral,berry],7,F)
                    for i in range(3):
                        with b.detail():gem((66+i*23,-94+i*23,29-i*9),(14,10,13),ivory,n=5)
                with b.detail():ball((128,-36,417),(13,12,29),brown,7,3,r=(0,-28,-27))
                plume((110,-175,144),(363,-204,-228),121,[ivory,ivory,butter,coral],.55,(39,-54,0))
                # delicate whiskers streaming back
                with b.detail():tube([(134,-118,335,15),(277,-111,368,19),(408,-180,256,14),(504,-282,47,12),(550,-255,-217,10),(557,-197,-411,2)], [gold,butter,gold,apricot,coral,berry],6,F)
        for i in range(3):
            plume((0,113+i*43,195-i*126),(0,319+i*54,-154-i*193),91-i*11,[coral,apricot,butter,ivory],.68,(0,74,0))
        jewel(0,103,260,51,88,48,gold,butter)
        with b.detail():jewel(0,105,286,31,61,38,berry,coral)
def saddle():
    # raised cantle and twin hand holds
    with b.at((0,1550,-238)):
        lat([(-299,398,422),(-120,445,469),(-78,430,436),(-31,398,417)],[oxblood,gold,claret],12,H,sq=.74)
        lat([(-52,327,368),(5,350,340),(59,245,287),(70,194,215)],[oxblood,red,claret],12,H,sq=.72)
        tube([(-252,31,-202,66),(-173,96,-261,74),(0,139,-283,69),(173,96,-261,74),(252,31,-202,66)],claret,8,H)
        with b.detail():tube([(-252,61,-242,14),(-173,134,-308,15),(0,176,-333,14),(173,134,-308,15),(252,61,-242,14)],copper,6)
        for s in S:
            with mirror(s):
                tube([(211,-19,226,43),(193,169,331,30),(181,345,400,26),(93,345,400,26),(67,179,331,30),(42,5,267,36)],gold,6,cap=False)
                with b.detail():rod((181,345,400),(93,345,400),31,brown,n=8,l=H)
                with b.at((372,-134,-86),(0,90,0)):
                    cut([(-189,89),(189,89),(196,-46),(0,-316),(-196,-46)],0,74,claret,red,H)
                    jewel(0,-79,69,71,106,18,gold,copper)
                    jewel(0,-79,84,44,69,17,iris)
                    with b.detail():
                        for i in range(5):
                            box((112-21*i,-94-27*i,19),(9,17,8),butter,r=(0,0,-38))
def neck():
    tube([(0,1047,608,340,327),(0,1241,797,347,371),(0,1454,919,282,308),(0,1791,1004,229,260),(0,1945,1141,211,215)],
         [iris,berry,coral,apricot,ivory],12,F,cap=False)
    tube([(0,975,891,232,111),(0,1233,1086,218,123),(0,1620,1217,187,117),(0,1840,1361,168,109)],
         [butter,ivory,ivory,butter],9,F,cap=False)
    for s in S:
        with mirror(s):
            for i in range(4):
                plume((164,1764-i*142,1171-i*61),(324+i*20,1468-i*156,664-i*67),140,[butter,apricot,coral,berry],.64,(12,-49,11))
            for j in range(3):
                plume((86,1420+j*138,1194+j*62),(59,1163+j*143,1202+j*68),102,[butter,ivory,ivory,'ffc87f'],.6,(0,0,38))
    for i in range(4):
        plume((0,1757-i*131,869-i*62),(0,1872-i*140,475-i*54),116,[coral,berry,iris,midnight],.81,(0,47,0))

def torso():
    tube([(0,907,-1118,199,226),(0,933,-816,413,421),(0,956,-472,416,440),(0,925,-44,363,418),(0,985,412,447,528),(0,1145,697,366,425),(0,1334,828,271,295)],
         [midnight,iris,aubergine,midnight,iris,berry,coral],12,F)
    tube([(0,565,-551,188,79),(0,540,-88,246,97),(0,604,462,305,149),(0,838,813,300,163),(0,1126,1031,206,122)],
         ['ae5073',coral,apricot,butter,ivory],10,F)
    for s in S:
        with mirror(s):
            plume((164,1196,927),(404,844,396),140,[butter,apricot,coral,berry],.64,(12,-49,11))
            for i in range(3):
                plume((0,1023-i*85,950-i*34),(191+i*55,621-i*47,728-i*73),126,[ivory,butter,apricot,coral],.6,(46,0,88))
            for i in range(3):
                plume((227+i*51,1181-i*64,-535),(246+i*95,961-i*145,-1425+i*97),132,[aubergine,iris,berry,coral],.64,(28,54,0))
    # Riding breastplate with a sun setting behind two hills
    for s in S:
        with mirror(s):
            tube([(325,1351,-29,48),(392,1252,405,54),(353,1135,775,56),(240,1045,988,51),(68,938,1077,42)],claret,6,H)
            with b.detail():tube([(258,1044,1008,11),(193,995,1072,13),(70,928,1102,10)],gold,5)
    with b.at((0,949,1081),(21,0,0)):
        jewel(0,0,0,171,214,60,copper,gold)
        jewel(0,0,32,140,180,63,midnight,iris)
        disc((0,20,90),78,22,butter,9)
        cut([(-93,28),(0,-114),(89,28),(0,-12)],98,18,red,coral)
    saddle()
def talon(x,z,j):
    with b.at((x,0,z)):
        a=109 if not j else 152
        tube([(0,131,0,72),(4,276,-70,61),(8,445,-a,85),(0,592,11,121),(0,796,47,157),(0,1020,0,109)], [copper,gold,midnight,iris,aubergine,iris],7,F,cap=False)
        for i in range(2):
            plume((32,751,21-i*108),(123,353-i*53,-288-i*85),113,[iris,berry,coral,apricot],.62,(36,0,-24))
        with b.detail():lat([(108,106,137,36),(145,99,102,12),(180,81,81,-12)],[midnight,gold],8)
        for i in (-1,0,1):
            tube([(0,101,21,65),(72*i,68,142-28*abs(i),62),(94*i,45,216-36*abs(i),45),(103*i,0,295-53*abs(i),0)],[copper,gold,ivory,butter],5,M,smooth=False,cap=False)
        ball((0,78,-13),(105,78,117),copper,7,3,M)
def tail_base():
    tube([(0,935,-812,269),(-34,922,-1281,235),(-124,860,-1847,139),(-129,871,-2130,116),(-115,906,-2250,87)], [midnight,iris,berry,iris,iris],9,F)
    for s in S:
        with mirror(s):
            for i in range(3):
                plume((81-i*49,1043-i*21,-1059-i*154),(677-i*158,688-i*106,-2095-i*217),144,[coral,berry,iris,midnight],.55,(88,10,0))
def tail_tip():
    tube([(-128,858,-1950,119),(-129,885,-2100,130),(-98,982,-2415,102),(117,1284,-2816,81),(427,1574,-3036,66),(743,1599,-3134,45),(881,1480,-3175,26)], [berry,iris,iris,periwinkle,coral,apricot,gold],9,F)
    for i in range(3):
        plume((251+i*95,1450+i*54,-2990-i*23),(227+i*201,1830+i*73,-3681+i*61),95,[aubergine,iris,berry,apricot],.55,(0,42,0))
    with b.at((881,1117,-3175)):
        hoop((0,287,0),80,17,gold,9,4)
        lat([(-248,17),(-198,98),(-182,162),(-151,161),(-131,133)],[copper,gold,midnight,gold],8)
        lat([(-156,119),(-29,154),(127,124)],[flame,butter],8,P,.86,cap=False)
        lat([(113,161),(131,179),(164,124),(223,51),(239,44)],[gold,midnight,iris,gold],8)
        for i in range(4):
            with b.at(r=(0,i*90,0)):
                with b.detail():tube([(0,-168,131,15),(0,-29,170,16),(0,120,136,16)],midnight,5)
        b.mark('warm',(0,0,0))
def evening():
    entry['seat']=[0,1.62,-.238]
    entry['grip']=[0,1.895,.162]
    with part('body',(0,1215,0)):torso()
    with part('neck',(0,1220,780)):neck()
    with part('head',(0,1880,1042)):dragonhead()
    with part('tail_a',(0,935,-812)):tail_base()
    with part('tail_b',(-129,885,-2100)):tail_tip()
    for s in S:
        for j,x in enumerate(HINGES):
            with part('wing_'+side(s)+'_'+'abc'[j],(s*x,HUB,EDGE)),mirror(s):wing(j)
        for j,(x,z) in enumerate([(298,506),(283,-716)]):
            with part('leg_'+('b' if j else 'f')+side(s),(s*x,827,z)),mirror(s):talon(x,z,j)
    with part('all'):skyfar()
def skyfar():
    tube([(0,940,-1081,239),(0,960,-622,469),(0,925,27,413),(0,996,514,454),(0,1440,920,298),(0,2021,1223,235)], [midnight,iris,aubergine,berry,coral,butter],6,F,cap=False)
    ball((0,2020,1222),(291,280,375),iris,7,4,F)
    rod((0,1980,1390),(0,1861,1793),189,gold,37,4,P)
    box((0,1430,-240),(733,380,692),claret,t=.7)
    for s in S:
        with mirror(s):
            rod((175,2123,1110),(245,2489,753),95,coral,0,4,cap=False)
            gem((210,2013,1428),(117,151,84),midnight,n=4)
            gem((335,2122,1041),(137,207,244),berry,n=4)
            for z in (501,-722):
                tube([(286,72,z+104,93),(300,419,z-103,87),(299,913,z,146)],[gold,midnight,iris],4,F,cap=False)
                gem((286,64,z+118),(155,64,191),gold,n=4)
            # One continuous folded surface on each side. Shared valleys
            # avoid separate open roots and preserve the notched silhouette.
            tips=[q for j in range(3) for _,_,q in reversed(list(quills(j)))]
            front=[(225,511),(806,609),(1271,556),(1702,550),(2240,653),(2662,661),
                   (3043,635),(3400,634),(3732,618),(4010,610),(4120,561),(4650,512)]
            border=[(255,-668),(865,-911),(1350,-1101),(1870,-1195),
                    (2370,-1276),(2902,-1296),(3406,-1253),(3916,-1006),
                    (4310,-665),(4658,-278),(4750,66),(4978,450)]
            def point(p):return np.array([p[0],HUB,p[1]])
            def patch(a,b0,c,colors,face,light=0):
                if np.cross(b0-a,c-a)[1]*face<0:
                    b0,c=c,b0
                    colors=[colors[i] for i in (0,2,1)]
                b.tri([[a,b0,c]],None,None,F,np.array([[hexc(color) for color in colors]]),emit=light)
            for face in S:
                for i,tip in enumerate(tips):
                    a0,a1=map(point,front[i:i+2])
                    c0,c1=map(point,border[i:i+2])
                    def lift(k):
                        return np.array([0,face*(148 if k<9 else 78),0]) if 0<k<11 else np.zeros(3)
                    b0=.65*a0+.35*c0+lift(i)
                    b1=.65*a1+.35*c1+lift(i+1)
                    base=iris if i<4 else coral if i<7 else apricot
                    sun=apricot if i%2 else butter
                    edge='993679' if i%2 else 'a53a89'
                    patch(a0,a1,b0,[base,base,sun],face)
                    patch(b0,a1,b1,[sun,base,sun],face)
                    patch(b0,b1,c0,[sun,sun,edge],face)
                    patch(b1,c1,c0,[sun,edge,edge],face)
                    patch(c0,c1,tip,[edge,edge,midnight],face)
                    if i>1:
                        # One inlaid diamond on each side of the flat tip.
                        d=(c0+c1)*.5
                        centre=.74*d+.26*tip+[0,face*7,0]
                        v=(tip-d)*.23;u=(c1-c0)*.155
                        for a in S:patch(centre-u,centre+u,centre+v*a,[butter]*3,face,.94)
            tube([(309,1232,483,171),(1591,1248,462,145),(2891,1239,515,106),(3630,1226,566,0)],[iris,iris,berry,apricot],4,F,cap=False)
            gem((236,791,-1650),(231,143,769),iris,n=4,r=(-17,-14,0))
    gem((402,1684,-3306),(202,144,380),berry,n=6,r=(36,0,0))
    tube([(0,902,-932,224),(-89,826,-1986,156),(85,1258,-2816,83),(702,1601,-3134,64),(880,1311,-3174,33)],[iris,berry,iris,coral,gold],5,F,cap=False)
    with b.at((881,1117,-3175)):
        lat([(-216,66),(-156,150),(129,153),(218,61)],[gold,butter,iris],4,P,.73)
if 'mount' in args or 'build' in args:
    creature('evening','sky','All four lords',evening,True)
    joints.write_text(json.dumps(manifest,indent=2))
def skyview(yaw,el,angle=0,far=False,fold=0,flying=False):
    return (assembly('evening',rot(0,yaw),far,angle,fold=fold,flying=flying),el)

def gallery():
    from PIL import Image
    setup()
    final='final' in args
    width=2560 if final else 1120
    h=width*9//16
    def single(label,pose,night=False):
        shoot(label,[pose],1,width,h,night,.915)
    def board(paths,cols,name):
        thumb=width//2
        sheet=Image.new('RGB',(thumb*cols,(h//2)*(len(paths)//cols)))
        for j,path in enumerate(paths):
            with Image.open(PIC/(path+'.png')) as im:
                sheet.paste(im.resize((thumb,h//2),Image.Resampling.LANCZOS),((j%cols)*thumb,(j//cols)*(h//2)))
        sheet.save(PIC/(name+'.png'))
    for dark in (False,True):
        suffix='_night' if dark else ''
        names=['mt_evening'+suffix]
        single(names[0],skyview(-29,15,fold=1),dark)
        for tag,a in [('level',0),('raised',40),('lowered',-40)]:
            names.append('mt_evening_'+tag+suffix)
            single(names[-1],skyview(170,-45,a,flying=True),dark)
        board(names,2,'lantern' if dark else 'flight')
        if not dark:board(names[1:],1,'mt_evening_wings')
    single('mt_evening_above',skyview(163,63,flying=True))
    single('mt_evening_far',skyview(-39,35,far=True))
    single('mt_evening_dusk',skyview(-38,32,32,flying=True),True)

if any(s in args for s in ['review','back','fit','night','far']):boards()
if 'pose' in args:gallery()

def ridden(yaw,angle):
    t=rot(0,yaw)
    yield from assembly('evening',t,False,angle)
    yield from item('hero',p=t@[0,.739,-.238],r=t,pose=3)
if 'saddle' in args:
    setup()
    shoot('saddle',[(ridden(-68,-20),12),(ridden(-36,-14),22),skyview(-32,14,fold=-1),skyview(0,49,0,True)],2,930,563)
    shoot('close',[(item('mt_evening_head',-38),9),(item('mt_evening_tail_b',-78),6),
                   (item('mt_evening_wing_l_c',0),61),(item('mt_evening_body',-42),19)],2,724,530)

def parade():
    x=0
    groups=[(item('hero',21),0)]
    for j,name in enumerate(pets):
        groups.append((outfit(j,back=j==0),0))
        groups.append((assembly(name,rot(0,24 if j%2 else -25)),.55 if j==3 else 0))
    groups.append((assembly('evening',rot(0,-53),False,2),0))
    for g,h in groups:
        v,n,c,u,i=assemble(list(g))
        yield v+[x-v[:,0].min(),h,0],n,c,u,i
        x+=np.ptp(v[:,0])+.177
if 'lineup' in args:
    setup()
    shoot('lineup',[(parade(),7)],1,5340 if 'final' in args else 1720,1270 if 'final' in args else 409,False,.925)
    if 'final' in args:
        shoot('lineup_night',[(parade(),7)],1,4200,1000,True,.925)
def audit():
    names=list(gear)
    for who_,value in manifest.items():
        pre='mt_' if who_=='evening' else 'pt_'
        for key in value['parts']:names.append(pre+who_+'_'+key)
    for name in names:
        for key,d,i in read(name):
            assert key in ('mesh','det')
            p=d['POSITION'][i]
            f=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            assert np.min(np.linalg.norm(f,axis=1))>1e-11,name
            assert np.allclose(np.linalg.norm(d['NORMAL'],axis=1),1,atol=.002),name
            assert (.75*255+.5>=d['COLOR_0'][:,:3]).all()
            assert (d['TEXCOORD_1'][:,0]>0).all()
            assert all(np.isfinite(a).all() for a in d.values())
            if name not in gear:
                _,asset,partname=name.split('_',2)
                assert len(i)==manifest[asset]['parts'][partname][key]
    for name in list(gear)+list(manifest):
        if name in gear:
            v=assemble(list(item(name)))[0]
            n={key:len(i) for key,_,i in read(name)}
            tri=[n['mesh'],n.get('det',0),0]
            if name.startswith('we_'):assert tri[0]<=6500 and tri[1]<=2200
            else:assert tri[0]<=dict(h=1400,b=1800,s=800)[name[3]]
        else:
            v=assemble(list(assembly(name,np.eye(3))))[0]
            tri=manifest[name]['triangles']
            if name in pets:assert (np.array(tri)<=[2400,600,220]).all()
        print('AUDIT',name,'x'.join('%.3f'%a for a in np.ptp(v,axis=0)),*tri)
    print('Verified',len(names),'GLBs')
if 'audit' in args:audit()
def contacts():
    """Test the actual exported main surfaces, without relying on det."""
    from mathutils.bvhtree import BVHTree
    def tree(t):
        return BVHTree.FromPolygons(t.reshape(-1,3).tolist(),np.arange(t.size//3).reshape(-1,3).tolist(),all_triangles=True)
    entry=manifest['evening']
    parts=entry['parts']
    expected={'body','neck','head','tail_a','tail_b','leg_fl','leg_fr','leg_bl','leg_br','all'}
    expected.update('wing_'+s+'_'+q for s in 'lr' for q in 'abc')
    assert set(parts)==expected
    assert (np.array(entry['triangles'])<=[9000,3000,700]).all()
    origin={k:np.array(d['origin']) for k,d in parts.items()}
    surfaces={};trees={};count=0
    for k,p in origin.items():
        t=next(d['POSITION'][idx] for node,d,idx in read('mt_evening_'+k) if node=='mesh')
        surfaces[k]=t
        trees[k]=tree(t+p)
    for k,t in surfaces.items():
        parent=hangs(k)
        if not parent:continue
        if k.startswith('wing_'):
            rotations=[rot(0,0,a) for a in range(-40,41,2)]
            if k[-1]!='a':rotations.extend(motion(k,fold=f) for f in np.linspace(-1,1,81))
        elif k.startswith('leg_'):rotations=[rot(a) for a in range(-32,33,4)]
        else:rotations=[rot(a,y) for a in (-8,0,8) for y in range(-12,13,2)]
        for r in rotations:
            crosses=trees[parent].overlap(tree(t@r.T+origin[k]))
            assert crosses,(parent,k,r)
            count+=1
    print('Verified',count,'parent/child contacts on exported mesh nodes')
if 'contacts' in args:contacts()
def workshop():
    # Preserve the other twelve rewards in the existing inspection scene.
    global sc,material
    path=ROOT/'Trophies.blend'
    if path.exists():
        bpy.ops.wm.open_mainfile(filepath=str(path))
        sc=bpy.context.scene
        material=bpy.data.materials['enamel']
        old=sc.objects.get('mt_evening')
        if old:
            for ob in list(old.children_recursive)[::-1]+[old]:
                mesh=ob.data
                bpy.data.objects.remove(ob,do_unlink=True)
                if mesh and not mesh.users:bpy.data.meshes.remove(mesh)
    else:
        setup()
        sc.render.film_transparent=False
        bg.inputs[0].default_value=(.52,.67,1,1);bg.inputs[1].default_value=.61
        key.energy=3.25;rim.energy=3.8;fill.energy=.8
    sc.render.fps=24
    sc.frame_start=1;sc.frame_end=72
    sc.render.resolution_x=3360;sc.render.resolution_y=1230
    camera=sc.camera
    camera.location=(1.19,-30,8.63) if path.exists() else (4.96,-30,8.63)
    camera.rotation_euler=(radians(78),0,0);camera.data.ortho_scale=18.85 if path.exists() else 12
    def marker(name,parent,p):
        o=bpy.data.objects.new(name,None);o.empty_display_size=.12
        sc.collection.objects.link(o);o.location=(p[0],-p[2],p[1]);o.parent=parent
        return o
    root=marker('mt_evening',None,(4.96,0,0))
    root.rotation_euler.z=radians(-29)
    info=manifest['evening']
    parts=info['parts']
    nodes={}
    for k,d in parts.items():
        if k=='all':continue
        name='mt_evening_'+k
        parent=hangs(k)
        p=np.array(d['origin'])-(parts[parent]['origin'] if parent else np.zeros(3))
        ob=nodes[k]=studio_model(name,*assemble(list(item(name))))
        ob.parent=nodes[parent] if parent else root
        ob.location=(p[0],-p[2],p[1])
    for k in ('seat','grip'):
        marker(k,nodes['body'],np.subtract(info[k],parts['body']['origin']))
    marker('warm',nodes['tail_b'],parts['tail_b']['warm'])
    sc.timeline_markers.clear()
    for frame,label in [(1,'Folded'),(13,'Rest'),(25,'Raised 40'),(31,'Level'),(37,'Lowered 40'),(61,'Land')]:
        sc.timeline_markers.new(label,frame=frame)
    # The game axes (X, Y, Z) map to Blender (X, Z, -Y).
    for frame,fold,angle,z in [(1,1,0,0),(13,0,0,0),(25,0,40,1.67),(31,0,0,1.86),
                               (37,0,-40,2.04),(43,0,0,1.89),(49,0,40,1.62),
                               (61,0,0,0),(73,1,0,0)]:
        root.location.z=z
        root.keyframe_insert(data_path='location',index=2,frame=frame)
        for k,ob in nodes.items():
            if k.startswith('wing_'):
                s=1 if k[5]=='l' else -1
                ob.rotation_euler.y=-s*radians(angle/3)
                ob.rotation_euler.z=s*fold*dict(a=0,b=-1.9,c=2.1)[k[-1]]
            elif k.startswith('leg_'):ob.rotation_euler.x=radians(32) if z else 0
            else:continue
            ob.keyframe_insert(data_path='rotation_euler',frame=frame)

    # Compare the linked scene against the independently assembled GLBs.
    for frame,fold,angle in [(1,1,0),(13,0,0),(25,0,40),(31,0,0),(37,0,-40)]:
        sc.frame_set(frame)
        poses=iter(assembly('evening',np.eye(3),angle=angle,fold=fold,flying=frame>13))
        for k,ob in nodes.items():
            src=np.empty(len(ob.data.vertices)*3,dtype='f')
            ob.data.vertices.foreach_get('co',src)
            a=np.array(root.matrix_world.inverted()@ob.matrix_world)
            v=src.reshape(-1,3)@a[:3,:3].T+a[:3,3]
            dest=np.vstack([next(poses)[0] for _ in read('mt_evening_'+k)])
            assert np.allclose(v[:,[0,2,1]]*[1,1,-1],dest,atol=2e-5),(frame,k)
    sc.frame_set(13)
    bpy.ops.object.select_all(action='DESELECT')
    sc.render.filepath='//pictures/workshop.png'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    bpy.ops.render.render(write_still=True)
if 'blend' in args:workshop()

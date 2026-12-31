"""Processional mounts. Run in background Blender. See NOTES.md.
Dimensions in mm here and metres in exports. Geometry basics and GLB writer adapted from PETS.py.
"""
import os,sys,math,struct,json
from pathlib import Path
from contextlib import contextmanager
from math import pi,sin,cos,radians
import numpy as np
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
ROOT=H.parent
OUT=ROOT/'game'/'models'
PIC=ROOT/'pictures'
for folder in (OUT,PIC):folder.mkdir(parents=True,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
O=(0,0,0)
S=(-1,1)
ink='1d1930'; coal='302838'; navy='203453'; ocean='225783'; blue='378bc3'; sky='88dafa'; ice='8effff'
iron='455278'; steel='8396ac'; silver='c4dfdf'; soot='39384b'; ash='706a80'
wood='91422b'; cedar='bd622d'; tan='e59545'; honey='ffbf5c'; bone='ffdfaa'; butter='fff4d5'
gold='ffb53a'; brass='c4702c'; bronze='74382a'; lemon='fff783'; peach='ffb286'
mint='95ffb9'; jade='26b392'; pine='126967'; lake='145369'; lime='c4f744'; fern='66b637'
wine='832038'; red='d93a32'; fire='ff6523'; pink='ff8180'; blush='eb6452'; rose='d13564'
plum='512b65'; grape='823d99'; lilac='bc77ed'; violet='623fc6'; acid='c5ff39'
A=np.eye(3);P=np.zeros(3);lev=0
def rot(x=0,y=0,z=0):
    a,b,c=map(radians,(x,y,z))
    return np.array([[cos(c),-sin(c),0],[sin(c),cos(c),0],[0,0,1]])@np.array([[cos(b),0,sin(b)],[0,1,0],[-sin(b),0,cos(b)]])@np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
@contextmanager
def at(p=O,r=O,k=1):
    global P,A
    old=P,A
    P=P+A@p;A=A@rot(*r)*k
    yield
    P,A=old
def flip(s):return at(k=(s,1,1))
@contextmanager
def detail():
    global lev
    prev=lev;lev=1
    yield
    lev=prev
def norm(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)
def emit(f,c,e=0):
    t=np.asarray(f,dtype=float)@A.T+P
    if np.linalg.det(A)<0:t=t[:,::-1]
    pts=norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]))
    good=np.linalg.norm(pts,axis=1)>.5
    if good.any():parts[tag][lev].append((t[good],c,e))
def fan(v,rev=False):
    if rev:v=v[::-1]
    return [[v[0],v[j],v[j+1]] for j in range(1,len(v)-1)]
def skin(rings,c,e=0,cap=True,closed=False):
    for i,(a,b) in enumerate(zip(rings,rings[1:]+rings[:int(closed)])):
        f=[]
        for j in range(len(a)):
            k=(j+1)%len(a)
            f.extend([[a[j],a[k],b[k]],[a[j],b[k],b[j]]])
        if cap and i==0:f+=fan(a,True)
        if cap and i==len(rings)-2:f+=fan(b)
        emit(f,c if isinstance(c,str) else c[i],e)
def lat(rows,c,n=10,e=0,phase=0,cap=True):
    u=np.arange(n)*2*pi/n+radians(phase)
    rings=[]
    for row in rows:
        y,w,*q=row
        d,x,z=(q+[0,0,0])[:3]
        rings.append(np.stack([x+w*np.sin(u),u*0+y,z+(d if q else w)*np.cos(u)],axis=1))
    skin(rings,c,e,cap)
def xyz(w):return (w,w,w) if np.isscalar(w) else w
def ball(p,w,c,n=8,e=0,m=4):
    x,y,z=p;a,b,d=xyz(w)
    lat([(y-b*cos(i*pi/m),a*sin(i*pi/m),d*sin(i*pi/m),x,z) for i in range(m+1)],c,n,e)
def gem(p,w,c,e=0,n=5):ball(p,w,c,n,e,2)
def tube(rows,c,n=6,e=0,closed=False):
    q=np.array([r[:3] for r in rows],float)
    seg=norm(np.diff(q,axis=0))
    tang=[seg[0],*norm(seg[1:]+seg[:-1]),seg[-1]]
    if closed:tang=norm(np.roll(q,-1,axis=0)-np.roll(q,1,axis=0))
    u=np.eye(3)[np.argmin(abs(tang[0]))]
    t=np.arange(n)*2*pi/n
    rr=[]
    for p,r,b in zip(q,rows,tang):
        u=norm(u-b*(u@b))
        rr.append(p+np.outer(r[3]*np.cos(t),u)+np.outer(r[-1]*np.sin(t),np.cross(b,u)))
    skin(rr,c,e,not closed,closed)
def rod(p,q,w,c,n=6,e=0,w2=None):tube([(*p,w),(*q,w if w2 is None else w2)],c,n,e)
def tip(p,q,w,c,n=6,e=0):rod(p,q,w,c,n,e,0)
def hoop(p,w,t,c,n=12,h=4,e=0,r=O):
    a,b,_=xyz(w)
    with at(p,r):tube([(a*cos(i*2*pi/n),b*sin(i*2*pi/n),0,t) for i in range(n)],c,h,e,True)
def plate(v,z,t,c,edge=None,e=0,b=.16):
    v=np.array(v,float)
    if sum(v[:,0]*np.roll(v[:,1],-1)-v[:,1]*np.roll(v[:,0],-1))<0:v=v[::-1]
    u=np.c_[v,v[:,0]*0+z-t/2];w=u+[0,0,t]
    if edge:skin([u,w-[0,0,t*.4],w+(w.mean(0)-w)*b],[edge,c],e)
    else:skin([u,w],c,e)
def box(p,w,c,b=0,r=O,e=0):
    x,y,z=np.array(xyz(w))*.5
    with at(p,r):
        if b:
            b=min(b,x*.96,y*.96,z*.96)
            def octo(h,d):
                a=x-b;f=z-b
                return np.array([(a,h,f+d),(a+d,h,f),(a+d,h,-f),(a,h,-f-d),(-a,h,-f-d),(-a-d,h,-f),(-a-d,h,f),(-a,h,f+d)])
            skin([octo(-y,0),octo(-y+b,b),octo(y-b,b),octo(y,0)],c,e)
        else:plate([(-x,-y),(x,-y),(x,y),(-x,y)],0,z*2,c,e=e)
def oval(p,w,c,n=10,e=0,r=O):
    a,b,d=xyz(w)
    with at(p,r):plate([(a*cos(i*2*pi/n),b*sin(i*2*pi/n)) for i in range(n)],0,d,c,e=e)
def star(p,w,c=lemon,e=1.12):
    with at(p):
        for a in range(0,360,90):
            with at(r=(0,0,a)):plate([(-w*.24,w*.23),(0,w),(w*.24,w*.23),(0,0)],0,3,c,e=e)
def eye(p,w=23,h=33,ang=0,c=ink,g=butter,e=0,tilt=0):
    with at(p,(0,ang,tilt)):
        oval((0,0,-4),(w*1.15,h*1.13,14),coal,10)
        oval((0,0,3),(w,h,8),c,10,e)
        with detail():
            oval((-w*.29,h*.39,8),(w*.29,w*.29,3),g,7,.48)
            if not e:oval((w*.25,-h*.53,8),(w*.32,h*.1,2),iron,6)
def smile(x,y,z,w,c=ink):
    tube([(x-w,y+7,z-3,3),(x-w*.5,y,z,4),(x,y-2,z,4),(x+w*.55,y+1,z,4),(x+w,y+9,z-3,3)],c,4)
def leaf(p,q,w,c,d,vein=True):
    p,q=np.array(p),np.array(q)
    a=norm(np.cross(q-p,[0,0,1]))*w;v=(q+p)*.5
    m=v+[0,0,w*.45];l=v+a;r=v-a
    for h,col in [(l,c),(r,d)]:
        t=np.array([p,h,m,q])
        if np.linalg.det(t[1:]-p)<0:t=t[[0,2,1,3]]
        emit(t[[[0,2,1],[0,1,3],[0,3,2],[1,2,3]]],col)
    if vein:
        with detail():tube([(*p,3),(*(m+[0,0,1]),3),(*q,0)],mint,4)
def bell(p,w):
    with at(p,k=w/30):
        lat([(-25,13),(-12,26),(4,29),(19,22),(24,12)],[brass,gold,honey,gold],8)
        rod((0,-25,0),(0,-31,0),11,ink,6)
        with detail():
            box((0,-12,24),(5,19,4),bronze);oval((0,-5,27),(6,6,3),bronze,6)
def start(name,build,height,where):
    global parts,piv,who,meta,lights,lev
    who=name;meta=build,height,where;parts={};piv={};lights={};lev=0
def part(name,p):
    global tag
    tag=name;piv[name]=np.array(p,float);parts[name]=[[],[]]
def mark(p):lights[tag]=P+A@p
def side(s):return 'l' if s>0 else 'r'
def lin(c):
    s=np.array(list(bytes.fromhex(c)))/255
    return np.where(s<.04045,s/12.92,((s+.055)/1.055)**2.4)
def unpack(items):
    t=np.concatenate([p for p,c,e in items])
    co=np.repeat(np.array([[*lin(c),e] for p,c,e in items]),[len(p) for p,c,e in items],axis=0)
    return t,co

DATA={};INFO={}; AXES={}
dusk='212039'; saddlehide='542637'; ox='982f38'; sand='efc37e'; pearl='ffefd1'; snow='fafbf5'; shale='57617b'; enamel='12777c'; aqua='2de6e6'; black='11152a'; amber='ff8c21'; sun='ffe663'
def mount(name,build,where,seat=1510,z=0,grip=400,rise=275):
    global Y,Z,G
    Y,Z=seat,z;G=(0,Y+rise,Z+grip)
    start(name,build,seat,where)
    INFO[name]=((0,Y,Z),G)
    part('body',(0,Y-405,0))

# Cross-sections in transverse planes, back to front. z, centre height, half width, half height [, lateral offset].
def hull(rows,c,n=10,e=0,phase=0):
    u=np.arange(n)*2*pi/n+radians(phase)
    skin([np.stack([w*np.cos(u)+(x[0] if x else 0),y+h*np.sin(u),u*0+z],axis=1) for z,y,w,h,*x in rows],c,e)
def lens(p,q,w,d,c,r=0,n=6,e=0):
    a=np.array(q)-p
    with at(p,(0,math.degrees(math.atan2(a[0],a[2])),0)),at(r=(-math.degrees(math.atan2(a[1],np.linalg.norm(a[::2]))),0,r)):
        l=np.linalg.norm(a)
        hull([(0,0,w*.28,d*.45),(.36*l,0,w,d),(.7*l,0,w*.72,d*.7),(l,0,0,0)],c,n,e)
def coin(p,w,c,d=gold,r=O,e=0,n=8):
    with at(p,r):
        oval(O,(w,w,24),d,n)
        oval((0,0,14),(.77*w,.77*w,13),ink,n)
        gem((0,0,23),(w*.55,w*.7,w*.24),c,e,4)
def glare(p,w,c,ang,trim=ink):
    with at(p,(0,ang,16),w/70):
        v=[(-81,21),(68,39),(88,6),(39,-38),(-32,-28)]
        plate(v,0,24,ink,trim)
        plate([(-58,13),(62,22),(30,-21),(-19,-20)],16,11,c,e=1.64)
        with detail():
            gem((8,1,24),(7,24,5),coal,0,4)
            tip((-93,34,12),(110,58,-6),18,trim,5)
def tassel(p,h,c,d=gold):
    with at(p,k=h/200):
        lat([(-200,39),(-177,42),(-85,22),(-68,27),(-55,24),(-32,11),(0,9)],[d,c,d,d,c,d],6)
def saddle(cloth,trim,accent,wide=400,drop=440,style='',handle=True):
    # Bow, dipped seat, cantle and a fitted double skirt.
    with at((0,Y,Z)):
        hull([(-390,-119,184,76),(-318,-76,292,131),(-191,-99,298,94),(60,-97,250,91),(246,-83,241,116),(310,-105,206,108)],saddlehide,12)
        hull([(-342,-17,223,65),(-273,-8,263,62),(-152,-30,220,30),(100,-27,193,27),(246,19,207,47)],'aa5231',8)
        hull([(-398,-38,202,68),(-373,-22,268,113),(-326,-18,280,119),(-304,-24,268,105)],[trim,cloth,trim],10)
        coin((0,-10,-408),66,accent,trim,(0,180,0),.48)
        for s in S:
            with flip(s):
                # Mantle bends over ribs with a pointed hem
                def skirt(dx,dy,z,d,c):
                    pts=[]
                    for x,y,k,shift in [(112,-81,.82,0),(wide*.76,-132,1,0),(wide,-257,1,0),(wide+16,-drop+dy,.85,-28),(wide+12,-drop+dy-93,.035,-90)]:
                        u=z+shift
                        pts.append([(x+dx-24,y,u+d*k),(x+dx,y,u+d*k),(x+dx,y,u-d*k),(x+dx-24,y,u-d*k)])
                    skin(pts[::-1],c)
                skirt(0,0,-69,378,trim)
                skirt(9,39,-69,350,cloth)
                if style=='rug':
                    skirt(19,114,-69,345,trim);skirt(26,144,-69,336,red)
                    for i in range(7):
                        tassel((wide+10,-drop-89+abs(i-3)*33,-165+(i-3)*89),106,ox)
                    with detail():
                        for i in range(5):
                            gem((wide+41,-drop+137+abs(i-2)*25,-158+100*(i-2)),(9,35,33),butter,0,4)
                with detail():
                    for j in range(5):gem((wide+20,-drop+52+abs(j-2)*41,-164+(j-2)*98),(22,15,15),trim)
                    # hanging stirrup
                    tube([(211,-30,55,21),(wide+47,-239,56,19),(wide+66,-490,103,19)],saddlehide)
                    with at((wide+66,-559,103),(0,90,0)):
                        tube([(-81,-68,0,16),(-80,0,0,14),(0,83,0,13),(80,0,0,14),(81,-68,0,16)],trim,5,closed=True)
                if handle:
                    tube([(158,-79,234,44),(155,98,263,28),(123,G[1]-Y,G[2]-Z,26)],trim,7)
                    rod((62,G[1]-Y,G[2]-Z),(211,G[1]-Y,G[2]-Z),32,saddlehide,8)
                    ball((212,G[1]-Y,G[2]-Z),43,trim,6,m=3)
        with detail():
            for s in S:
                with flip(s):
                    tube([(247,-51,-285,13),(211,-58,-142,14),(192,-52,65,12),(195,7,229,13)],trim,5)
                    for j in range(5):
                        rod((70+33*j,12-j*5,-400),(88+33*j,9-j*5,-400),6,honey,4)
        if handle:rod((-80,G[1]-Y,G[2]-Z),(80,G[1]-Y,G[2]-Z),24,trim)
def paw(x,z,w,c,nail,hoof):
    with at((x,0,z),k=w/125):
        if hoof:
            lat([(0,112,151,0,56),(32,126,160,0,52),(117,104,127,0,20),(159,87,91,0,0)],[black,nail,soot],8)
            with detail():tip((0,16,216),(0,118,147),11,ink,4)
        else:
            lat([(0,119,149,0,40),(47,132,168,0,45),(117,126,142,0,28),(179,82,94,0,-10)],[ink,c,c],8)
            for j in range(-1,2):
                with at((77*j,0,148-27*abs(j)),(0,11*j,0)):
                    lat([(0,50,68),(57,61,89),(106,41,53),(130,16,19)],c,6)
                    tip((0,63,57),(0,3,128),34,nail,5)
def limbs(x,f,b,h,w,c,d,trim,shoe,hoof=True,sky=False):
    for rear,z in enumerate((f,b)):
        for s in S:
            id='leg_'+('b' if rear else 'f')+side(s)
            k=w/150
            knee=(x+22,556 if rear else 625,z+(-135 if rear else -60))
            a,y,t=knee
            foot=z+(-136 if rear else 12)
            part(id if sky else id+'_a',(x*s,h,z))
            with flip(s):
                ball((x,h-37,z),(w*1.39,342 if rear else 312,w*(1.98 if rear else 1.68)),c,10,m=6)
                tube([(x,h+20,z,w*1.04),(a,h-231,z+(137 if rear else 8),w*1.12),(a,y+123,t+88,w*.74),(*knee,w*.71)],c,8)
                ball(knee,(w*.81,w*.88,w*.81),d,8)
                if not sky:part(id+'_b',(s*a,y,t))
                tube([(*knee,.68*w),(a,y-114,t-21,.63*w),(a,259,foot-44,w*.44),(a,157,foot,w*.58),(a,86,foot+35,.6*w)],[d,d,c,d],8)
                lat([(168*k,87*k,99*k,a,foot),(206*k,99*k,103*k,a,foot-13),(236*k,98*k,108*k,a,foot-21),(268*k,86*k,94*k,a,foot-33)],[trim,shoe,trim],8)
                paw(a,foot,w*(.8 if hoof else 1.02),d,shoe,hoof)
                with detail():
                    coin((a+w*.73,y,t),w*.39,trim,shoe,(0,90,0))
                    tip((a,253*k,foot-95),(a,164*k,foot-161),31,shoe)

bark='f6f2dc'; shade='b4bbba'; grove='0a5453'; ochre='d9871b'
def stag():
    mount('stag','four','Silver woods',1530,-65)
    hull([(-1043,1150,104,147),(-874,1123,317,339),(-631,1147,366,373),(-235,1120,317,292),(218,1078,368,359),(618,1102,393,425),(920,1144,277,333),(1025,1244,143,182)],bark,12)
    saddle(grove,gold,mint,379,405)
    for s in S:
        with flip(s):
            tube([(245,1398,-454,42),(419,1310,-720,44),(332,1160,-974,44),(114,1050,-1055,41)],grove)
            tassel((315,1169,-977),269,ochre)
            for i in range(4):
                lens((76,1483,-460-96*i),(323,1458-i*56,-728-i*78),92,49,[gold,honey,ochre],-30)
    limbs(272,645,-672,1153,122,bark,shade,ochre,coal)
    for s in S:
        for j in ('f','b'):
            global tag
            tag='leg_'+j+side(s)+'_a'
            with flip(s),at((272,1142,645 if j=='f' else -672)):
                for i in range(4):
                    lens((131,260-i*79,112),(251,95-i*82,-224),94,54,[ochre,gold,honey] if j=='f' else [shade,bark,bark],66)
                with detail():
                    for i in range(5):tip((152,28-i*67,98-i*18),(168,-5-i*63,-42-i*14),13,coal,4)
    part('neck',(0,1314,690))
    tube([(0,1080,715,330),(0,1383,814,352),(0,1610,936,272),(0,1930,994,188),(0,2093,1099,170)],bark,12)
    for s in S:
        with flip(s):
            for j in range(7):
                lens((66,2051-j*97,993-j*42),(93,2020-j*109,660-j*53),94,69,[shade,bark,bark],15)
            for j in range(4):
                lens((48,1421+j*76,1210),(410-j*21,1287+j*52,762),147,97,[ochre,gold,honey],47)
            tube([(0,1063,1051,51),(246,1241,994,52),(328,1460,794,52),(210,1580,677,46)],grove,7)
    lens((0,1561,1154),(0,1116,1084),149,86,grove)
    lens((0,1496,1207),(0,1124,1103),81,56,gold)
    coin((0,1103,1084),132,mint,gold,e=1)
    for s in S:
        with flip(s):lens((39,1017,1090),(122,784,1074),56,27,gold)
    part('head',(0,2050,1070))
    with at((0,2090,1135),(15,0,0)):
        hull([(-225,-13,77,105),(-98,0,203,214),(109,0,196,188),(268,-28,137,110),(433,-44,112,94),(478,-39,78,58)],bark,12)
        hull([(391,1,100,51),(456,-6,116,61),(502,-14,87,44)],coal,8)
        for s in S:
            with flip(s):
                lens((113,78,-47),(437,268,-136),113,52,[shade,bark,bark],34)
                lens((177,124,-6),(387,242,-95),60,30,grove,41)
                glare((156,57,169),64,mint,60,grove)
                lens((65,141,136),(255,138,5),55,46,gold)
                with detail():
                    tip((63,-81,469),(118,-74,329),10,coal)
                    for i in range(3):tip((176,-4-i*39,116),(208,14-i*42,50),11,coal)
        lens((0,193,18),(0,76,302),83,32,gold)
        gem((0,144,187),(39,66,38),mint,1,5)
    for s in S:
        with flip(s),at((129,2201,1069)):
            tube([(0,0,0,91),(83,193,7,74),(348,326,-55,69),(643,454,-167,57),(788,712,-167,34),(767,936,-88,0)],[bronze,cedar,wood,cedar,honey],8)
            for x,y,z,dx,dy,dz in [(146,228,0,-69,531,158),(366,341,-52,57,607,-41),(551,417,-141,-7,362,216),(689,538,-166,318,281,-26),(783,723,-159,190,291,99)]:
                tube([(x,y,z,49),(x+dx*.7+41,y+dy*.46,z+dz*.5,31),(x+dx,y+dy,z+dz,0)],[cedar,honey])
                leaf((x+7,y+15,z),(x-98,y+182,z+57),49,grove,jade,False)
                leaf((x+9,y+42,z),(x+145,y+230,z+86),54,ochre,gold,False)
            for i,(x,y,z) in enumerate([(285,294,-40),(604,453,-148),(888,709,-166)]):
                rod((x,y,z),(x,y-148,z),8,red,5)
                bell((x,y-186,z),58)
                with detail():gem((x,y-104,z),23,mint,.9)
            rod((16,36,0),(34,96,0),95,gold,8)
    part('tail_a',(0,1257,-910))
    tube([(0,1257,-864,119),(0,1324,-1083,126),(0,1194,-1210,95)],bark,8)
    part('tail_b',(0,1194,-1210))
    for i in range(-1,2):lens((0,1275,-1180),(109*i,891+abs(i)*125,-1245-55*abs(i)),88,71,[shade,bark,bark])
def ram():
    mount('ram','four','Northern passes',1570,-65)
    wool='ecf5ff'; blu='87b7dd'; horn='2489ca'
    hull([(-1145,987,170,184),(-874,1039,465,481),(-545,1053,471,474),(0,971,424,459),(636,1061,525,540),(1054,1010,334,406)],wool,12)
    saddle('174677',gold,ice,478,545,'rug')
    for j in range(3):
        for s in S:
            with flip(s):
                ball((205+j*88,1321-j*128,-771-j*65),(230,212,274),wool,8)
                lens((174,1452,-508),(394,1197-j*122,-990-j*51),141,113,[blu,wool,wool],47)
    for s in S:
        with flip(s):
            tube([(120,1508,-426,70),(261,1505,-706,73),(418,1379,-886,83),(493,1171,-991,85),(321,1012,-1144,79),(0,939,-1218,75)],'163766',8)
            for j,(x,y,z) in enumerate([(246,1541,-689),(444,1394,-897),(491,1162,-1017),(305,1011,-1187),(139,954,-1228)]):
                with at((x,y,z),(0,130 if j==2 else 180,0)):
                    gem(O,(81,97,78),gold,0,4)
                    gem((0,3,42),(52,58,51),ox,0,4)
                    if j in (2,3):tassel((0,-52,0),224,red)
                    with detail():
                        gem((0,7,81),(23,29,15),ice,.6,4)
    limbs(328,633,-661,1002,187,wool,shale,gold,navy)
    for s in S:
        for j in ('f','b'):
            global tag
            tag='leg_'+j+side(s)+'_a'
            with flip(s),at((328,974,633 if j=='f' else -661)):
                for i in range(3):
                    ball((133,84-105*i,78-99*i),(138,192,182),wool,7,m=3)
    part('neck',(0,1286,759))
    ball((0,1266,825),(555,579,521),blu,12,m=6)
    for a in range(0,360,30):
        with at((0,1294,841),(0,0,a)):
            lens((0,281,898-841),(0,677,247),206,158,[blu,wool,wool])
            ball((0,417,233),(201,204,208),wool,8)
    part('head',(0,1499,1064))
    with at((0,1486,1291),(24,0,0)):
        hull([(-296,0,207,188),(-93,34,343,372),(135,22,285,289),(327,-67,185,169),(493,-83,166,126),(544,-75,126,93)],[navy,shale,navy,shale,navy],10)
        for s in S:
            with flip(s):
                glare((229,42,213),82,ice,59,black)
                lens((45,167,266),(331,107,119),74,51,gold)
                lens((206,34,-1),(577,-85,-122),110,63,navy)
                gem((91,-59,535),(41,32,16),black)
                lens((59,-169,318),(113,-506,167),110,83,wool)
        lens((0,-127,364),(0,-612,216),147,100,[blu,wool,wool])
        lens((0,289,134),(0,18,430),103,51,gold)
        gem((0,189,314),(64,96,48),ice,1)
        for j in range(-1,2):ball((129*j,285-abs(j)*28,73),(157,125,168),wool,8)
    for s in S:
        with flip(s):
            rows=[]
            for j in range(20):
                a=radians(32+j*17)
                r=474-j*16
                rows.append((225+min(j,8)*44+j*5,1463+r*sin(a),1162+r*cos(a),202-j*9 if j<19 else 0))
            tube(rows,[navy,horn,blu,sky,horn,sky,blue,horn,blue,horn,blue,horn,blue,sky,horn,sky,blue,sky,ice],9)
            for j in (2,4,9,14):
                a,b=np.array(rows[j]),np.array(rows[j+1])
                tube([a+[0,0,0,9],a*.7+b*.3+[0,0,0,9]],gold if j in (2,9) else ice,9,.48 if j in (4,14) else 0)
            with detail():
                for j in range(4,18):
                    x,y,z,r=rows[j];gem((x+r*.96,y,z),(11,19,18),ice,.84,4)
    part('tail_a',(0,1117,-1001))
    ball((0,1118,-1080),(220,220,204),wool,9)
    part('tail_b',(0,1005,-1183))
    lens((0,1128,-1165),(0,742,-1201),157,148,[blu,wool,wool])

glaze='302439';char='1c1526'; clay='a33928'; magma='ff4c0e'; root='643125';oak='9e5029'; moss='45703b'
def beast(cat):
    if cat:mount('kilncat','four','Lord of the Everkiln',1490,-61)
    else:mount('roothound','four','Old Digger',1500,-82)
    c,d,t,g,n=(glaze,char,gold,magma,clay) if cat else (oak,root,sand,amber,moss)
    hull([(-1310,1081,108,133),(-1082,1104,344,368),(-812,1109,386,373),(-404,1121,327,268),(-27,1081,325,306),(388,1040,395,391),(786,1104,462,450),(1133,1128,268,284)],c if cat else d,12)
    saddle(ox if cat else pine,t,g,411,370)
    for s in S:
        with flip(s):
            tube([(249,1354,-429,45),(281,1457,-812,53),(344,1326,-1097,47),(91,1144,-1310,46)],ox if cat else pine)
            with detail():
                for i in range(4):
                    p=(115+i*69,1179+i*52,-1303+i*54)
                    gem(p,(21,30,26),gold,0,4)
                for j in range(3):
                    if cat:
                        tube([(74,1457,-571-147*j,8),(213,1446,-663-147*j,9),(287,1396,-751-147*j,6)],gold,5,.4)
                    else:
                        lens((109,1464,-467-133*j),(319,1486-j*41,-870-143*j),104,49,[pine,moss,fern],-30)

            if cat:
                for j in range(3):
                    lens((63,1450,-608-147*j),(371,1360,-754-143*j),73,54,[clay,magma,clay],-40,e=.57)
            else:
                for j in range(5):
                    x=286+19*j
                    tube([(x-82,1267,-463+194*j,70),(x+35,986,-400+194*j,59),(x,786,-309+194*j,39),(157,741,-196+194*j,17)],[root,oak,cedar])
                    tube([(x,1148,-358+194*j,30),(x+37,955,-296+194*j,31),(x-18,782,-207+194*j,14)],amber,6,1.42)
    limbs(316,777,-839,1115,157,c,d,t,brass if cat else oak,False)
    global tag
    for s in S:
        for j in ('f','b'):
            tag='leg_'+j+side(s)+'_a'
            with flip(s),at((316,1100,777 if j=='f' else -839)):
                if cat:
                    for i in range(3):
                        with at((165,119-i*98,0),(0,90,0)):
                            v=[(-164,75),(-13,97),(195,57),(284,-26),(44,3),(-107,-45)]
                            plate(v,24,63,glaze,clay)
                            tube([(-105,-38,59,6),(30,7,61,15),(255,-20,61,4)],magma,5,1.25)
                    with detail():
                        tube([(218,204,-54,10),(232,84,-81,10),(232,4,-36,10),(232,-117,-59,9),(208,-204,-2,6)],gold,4,.3)
                        tip((232,4,-36),(231,-29,81),8,gold,4)
                else:
                    for i in range(3):
                        tube([(61,222,127-i*103,87),(176,74,118-i*116,86),(198,-115+71*i,20-i*118,51),(90,-428+143*i,103-i*179,7)],[oak,wood,root],7)
                    if j=='f':
                        for i,(x,y,z,w) in enumerate([(167,276,-26,142),(54,353,-94,119),(204,172,-183,96),(189,130,139,70)]):
                            with at((x,y,z),(9,6,-27 if i!=1 else -6),w/120):
                                lat([(-92,45),(42,28),(64,59)],bone,7)
                                lat([(45,39),(34,113),(51,127),(72,121),(132,71),(141,33)],[butter,honey,ox,red,fire],9)
                                with detail():
                                    for a in (0,90,180,270):gem((74*cos(radians(a)),111,74*sin(radians(a))),(18,12,18),butter)
                    for i in range(3):leaf((125,94,-158),(280,196-i*133,-311),74,moss,fern,False)
                    tag='leg_'+j+side(s)+'_b'
                    for i in (-1,1):
                        tube([(51,-465,(-136 if j=='b' else -60)+65*i,45),(122,-627,-97,37),(76,-828,(-88 if j=='b' else -42)-39*i,19)],oak,5)
    part('neck',(0,1248,896))
    tube([(0,1090,760,388),(0,1308,952,429),(0,1439,1181,326),(0,1480,1347,278)],d,12)
    for a in range(0,360,24):
        with at((0,1334,1032),(0,0,a)):
            lens((0,251,289),(0,575,-238),162,95,[n,c,d] if cat else [cedar,oak,root])
            lens((0,299,177),(0,546,-43),88,51,[n,g,n] if cat else [pine,moss,fern],e=.41 if cat else 0)
    part('head',(0,1448,1239))
    with at((0,1449,1423),(9,0,0)):
        hull([(-317,-25,190,235),(-138,12,375,364),(104,10,362,323),(260,-45,266,212),(341,-82,196,136)],c,12)
        l=442 if cat else 652
        hull([(141,-164,221,144),(l-64,-168,156,82),(l,-151,121,41)],d,8)
        hull([(178,-52,204,134),(l-75,-43,174,115),(l,-48,138,73)],clay if cat else oak,10)
        hull([(l-85,7,96,61),(l-14,2,131,65),(l+32,1,87,44)],black,7)
        for s in S:
            with flip(s):
                if cat:
                    ball((102,-91,337),(122,103,123),glaze,8)
                    lens((176,-103,362),(167,-382,407),53,51,[gold,bone,pearl])
                else:
                    lens((149,-120,486),(180,-269,435),32,33,butter)
                glare((238,56,268),96,g,46,d)
                lens((29,125,287),(396,215,57),91,79,[t,c,d],25)
                with at((224,192,-54),(1,25,-15)):
                    plate([(-128,-59),(-91,98),(86,248 if cat else 347),(114,17),(91,-64)],0,141,c,d)
                    plate([(-77,19),(65,181 if cat else 248),(71,12)],78,14,n)
                for i in range(3):
                    lens((218,35-i*71,209),(465-i*20,-31-i*119,-72),102,63,[n,c,d],48)
                    if cat:tip((283,4-i*68,221),(406,-41-i*109,16),15,g,5,1)
                with detail():
                    if cat:
                        tube([(27,310,61,8),(86,245,204,9),(47,172,279,10),(96,81,309,6)],gold,5,.37)
                        tip((86,245,204),(200,209,169),7,gold,4)
                    else:
                        for i in range(4):tip((138,-106,579-52*i),(168,-182,569-52*i),19,bone)
        gem((0,178,278),(58,93,54),g,1.55,4)
        if not cat:
            for i in range(-1,2):lens((89*i,-194,186),(145*i,-525+abs(i)*68,184),88,76,[cedar,oak,root])
    part('tail_a',(0,1149,-1152))
    if cat:
        tube([(0,1149,-1083,126),(0,1031,-1360,110),(66,844,-1541,86),(224,801,-1778,86)],glaze,9)
        part('tail_b',(224,801,-1778))
        tube([(178,793,-1724,87),(336,848,-1888,87),(465,1044,-1992,82),(434,1228,-2090,87),(381,1282,-2133,106),(290,1412,-2148,110),(124,1512,-2203,0)],[glaze,glaze,gold,magma,clay,magma],9)
        for i in range(3):lens((425-i*19,1222,-2102),(290-124*i,1551-i*81,-2160),82,59,[clay,fire,sun],e=.8)
    else:
        tube([(0,1152,-1133,145),(0,1301,-1440,147),(0,1576,-1577,102)],root,8)
        part('tail_b',(0,1576,-1577))
        with detail():
            for s in S:
                with flip(s):
                    for j in range(3):leaf((0,1744,-1597),(354,1800+j*92,-1735+j*44),79,fern,lime,False)
        for i in (-1,0,1):
            tube([(29*i,1498,-1558,84),(98*i,1750,-1562,76),(120*i,1879,-1459,51),(60*i,1871,-1319,21)],oak)
            leaf((68*i,1739,-1594),(283*i,2028-105*abs(i),-1601),92,pine,fern,False)
def kilncat():beast(True)
def roothound():beast(False)

copper='c45b32'; patina='12626a'; ceramic='1eaaa6'
def gear(p,r,n,c):
    with at(p,k=r/200):
        hoop(O,158,31,c,n*2,4)
        for i in range(n):
            with at(r=(0,0,i*360/n)):
                box((0,187,0),(38,42,32),c)
                if i%3==0:rod(O,(0,161,0),23,c,4)
        oval(O,(64,64,76),bronze,10)
        oval((0,0,39),(46,46,11),gold,8)
def strider():
    mount('strider','two','Canyons',1510,-75)
    AXES[who]={'spin_a':('x',130)}
    hull([(-1032,1241,99,94),(-806,1167,325,291),(-476,1080,402,398),(126,1077,412,346),(553,1207,323,312),(759,1247,183,176)],patina,12)
    for j in range(3):
        z=-940+177*j
        hull([(z,1211-j*24,213+j*83,197+j*79),(z+62,1209-j*24,288+j*78,245+j*74),(z+181,1200-j*24,310+j*67,246+j*69)],[gold,copper],10)
    saddle(ox,honey,aqua,395,293)
    for s in S:
        with flip(s):
            with at((346,1020,183),(0,90,0)):
                oval(O,(358,358,150),dusk,20)
                hoop((0,0,99),332,46,copper,20,6)
                hoop((0,0,146),302,15,gold,20)
                with detail():
                    gear((182,-112,112),69,9,brass)
                    for j in range(12):
                        with at(r=(0,0,j*30)):gem((0,333,143),17,honey)
                # domed water-blue glass; open brass surround
                hull([(152,0,297,297),(202,0,226,226),(232,0,86,86)],'74dfed',16,.021)
                with detail():
                    tube([(-232,29,202,4),(-209,100,202,10),(-182,139,202,3)],ice,5,.44)
            for j in range(3):
                lens((334,1298-j*97,-313),(496,1386-j*124,-1250+j*106),98,45,[gold,ceramic,patina],74)
    part('spin_a',(0,1055,239))
    rod((-476,1055,239),(476,1055,239),49,brass,10)
    for s in S:
        with flip(s),at((477,1055,239),(0,90,0)):
            gear(O,207,15,gold)
            gem((0,0,51),(29,29,14),ice,1.2)
    for s in S:
        part('leg_'+side(s)+'_a',(s*387,1108,-373))
        with flip(s):
            a=(447,1108,-373);b=(457,579,-545)
            tube([(*a,152),(480,867,-198,137),(*b,93)],[copper,navy],8)
            rod((477,999,-406),(479,650,-571),52,steel,8)
            with at(a,(0,90,0)):
                hull([(-113,0,217,217),(48,0,247,247),(89,0,233,233),(146,0,166,166)],[bronze,gold,ceramic],12)
                coin((0,0,147),113,aqua,honey,e=1)
            ball(b,128,bronze,9)
            part('leg_'+side(s)+'_b',(s*b[0],*b[1:]))
            tube([(*b,97),(459,502,-425,99),(448,176,30,63),(450,114,107,89)],[copper,patina,gold],8)
            coin((574,579,-545),85,copper,gold,(0,90,0))
            with detail():rod((523,526,-514),(518,158,-7),22,honey)
            with at((445,0,92)):
                for j in (-1,0,1):
                    with at(r=(0,28*j,0)):
                        hull([(-51,81,59,64),(115,63,64,63),(243,48,47,48),(331,0,0,0)],[bronze,copper,navy],8)
                tip((0,95,-7),(0,0,-214),59,navy)
    part('neck',(0,1274,529))
    for s in S:
        with flip(s):
            for j in range(3):
                lens((62,1379-j*100,973-j*143),(296,1296-j*75,508-j*91),124,56,[gold,copper,brass],-20)
            with detail():
                for j in range(3):
                    gem((155,1361-j*81,768-j*126),23,honey)
    coin((0,1329,994),96,aqua,gold,e=1.1)
    tube([(0,1145,419,248),(0,1383,727,290),(0,1572,799,190),(0,1935,691,115),(0,2110,891,133)],[copper,ceramic,bronze,copper],10)
    for j in range(4):
        with at((0,1586+j*93,798-31*j),( -16,0,0)):
            w=197-j*18
            lat([(-52,w),(-32,w+8),(23,w-14),(41,w-18)],[gold,patina,ceramic],10)
    for s in S:
        with flip(s):tube([(131,1424,566,29),(144,1690,548,24),(136,1935,551,21),(91,2075,745,22)],gold)
    part('head',(0,2087,857))
    with at((0,2129,955),(10,0,0)):
        hull([(-328,20,86,81),(-149,0,228,215),(79,0,242,230),(216,-20,177,161),(272,-43,109,93)],[bronze,copper,ceramic,gold],12)
        hull([(167,-41,165,96),(337,-26,150,99),(551,-45,84,64),(654,-137,0,0)],[bronze,gold,brass],8)
        lens((0,-115,208),(0,-139,576),113,59,navy)
        for s in S:
            with flip(s):
                coin((223,12,28),108,ice,brass,(0,84,0),1.4,12)
                lens((67,98,212),(262,131,-107),76,48,gold)
                lens((95,66,-125),(236,177,-647),74,52,[brass,ox,red],60)
                with detail():gem((114,-12,403),(13,14,38),bronze)
        lens((0,145,94),(0,346,-551),87,93,[gold,red,ox])
    part('tail_a',(0,1208,-850))
    hull([(-1348,1385,166,126),(-1096,1252,217,152),(-788,1222,249,203)],[gold,copper])
    part('tail_b',(0,1381,-1297))
    for j in range(-3,4):
        with at((0,1383,-1242),(0,12*j,0)):
            lens((0,0,72),(0,257-abs(j)*57,-980+abs(j)*98),159,62,[gold,ceramic if j%2 else ox,patina if j%2 else red],11*j)

amethyst='6e40af';scale='392354';poison='c4ff47'; sakura='f57d91';paper='fff1d6'
def wingpart(s,j,x,y,z):
    part('wing_'+side(s)+'_'+'abc'[j],(x*s,y,z))
def foil(rows,c,under=None):
    # lobed airfoil sections along X
    rr=[]
    for x,y,z,b,h in rows:
        d=z-b
        rr.append([(x,y+h,b+.68*d),(x,y+h*.62,z-d*.09),(x,y,z),(x,y-h*.65,z-d*.1),(x,y-h,b+.6*d),(x,y-h*.32,b+.1*d),(x,y,b),(x,y+h*.32,b+.08*d)])
    if not under:skin(rr,c);return
    for a,b in zip(rr,rr[1:]):
        for i in range(8):
            k=(i+1)%8
            emit([[a[i],a[k],b[k]],[a[i],b[k],b[i]]],under if 2<=i<6 else c)
    emit(fan(rr[0],True)+fan(rr[-1]),c)
def panel(v,y,d,c,e=0):
    # Tessellate notches in the wyvern's trailing edge.
    with at((0,y,0),(90,0,0)):
        if len(v)<=4:
            plate(v,0,d,c,e=e);return
        from mathutils import Vector
        from mathutils.geometry import tessellate_polygon
        v=np.asarray(v,dtype=float)
        if (v[:,0]*np.roll(v[:,1],-1)-v[:,1]*np.roll(v[:,0],-1)).sum()<0:v=v[::-1]
        low=np.c_[v,np.full(len(v),-d/2)]
        top=low+[0,0,d]
        skin([low,top],c,e,False)
        ix=np.array(tessellate_polygon([[Vector(p) for p in top]]))
        if np.cross(top[ix[0,1]]-top[ix[0,0]],top[ix[0,2]]-top[ix[0,0]])[2]<0:ix=ix[:,::-1]
        emit(np.vstack((top[ix],low[ix[:,::-1]])),c,e)
def flightlegs(dragon):
    for s in S:
        part('leg_'+side(s),(350*s,1041,-599))
        with flip(s):
            if dragon:
                ball((348,977,-619),(243,356,364),scale,9)
                tube([(343,1038,-600,206),(385,782,-447,189),(435,457,-819,119),(458,151,-637,82)],amethyst,9)
                for j in range(3):
                    lens((459,1156-j*119,-374),(593,934-j*103,-935),131,81,[amethyst,scale,ink],62)
                rod((445,338,-743),(454,239,-691),128,gold,8)
                tip((447,534,-796),(487,574,-1142),88,bone)
                paw(457,-608,166,scale,bone,False)
            else:
                lens((317,1241,-486),(419,626,-438),181,207,[shade,snow,black])
                tube([(348,1031,-519,70),(418,587,-853,61),(420,104,-726,43)],[black,red],8)
                ball((418,587,-853),95,black,7)
                rod((419,516,-824),(419,448,-814),68,gold)
                for i in (-1,0,1):
                    tube([(419,93,-733,51),(416+89*i,34,-544,34),(420+188*i,0,-297+abs(i)*85,0)],ox)
                tip((417,84,-733),(422,0,-944),41,black)
def drake():
    mount('drake','sky','The Tyrant',1620,-144)
    hull([(-1483,963,169,180),(-967,1004,414,387),(-379,1101,443,408),(34,1044,464,416),(682,1076,546,515),(1167,1127,347,355)],scale,12)
    saddle('722761',gold,poison,469,481)
    for j in range(5):lens((0,1328-j*64,-593-j*168),(0,1610-j*83,-887-j*175),94,93,[grape,amethyst,ink])
    for s in S:
        with flip(s):
            for j in range(3):
                lens((76,1459-j*49,-473-j*228),(453,1212-j*79,-1116-j*187),137,68,[amethyst,scale,ink],-29)
    flightlegs(True)
    part('neck',(0,1284,850))
    tube([(0,1077,773,431),(0,1367,1098,394),(0,1793,1185,296),(0,1974,1512,269)],amethyst,10)
    for i in range(5):
        lens((0,1320+i*126,912+i*47),(0,1458+i*173,460+i*72),118,98,[amethyst,ink,plum])
        for s in S:
            with flip(s):
                lens((37,1114+i*158,1373+i*41),(434-i*21,1316+i*155,969+i*23),141,88,[lilac,amethyst,scale],27)
    part('head',(0,1951,1436))
    with at((0,1986,1675),(14,0,0)):
        hull([(-311,-49,162,213),(-111,6,368,335),(168,-9,348,256),(449,-61,225,145),(707,-89,198,116),(781,-114,144,67)],[scale,amethyst,scale,amethyst,scale],10)
        hull([(137,-172,265,146),(383,-202,204,93),(691,-221,164,67),(747,-193,107,42)],ink,8)
        for s in S:
            with flip(s):
                glare((253,42,301),116,poison,54,ink)
                lens((61,129,298),(443,219,-80),112,86,[gold,amethyst,ink])
                for j in range(3):
                    lens((218,92-72*j,160),(512-j*15,151-j*175,-349),106,75,[amethyst,scale,ink],49)
                    tip((153,-36-j*2,658-91*j),(190,98,605-92*j),32,ink)
                    with detail():tip((182+21*j,-131,651-j*106),(181+21*j,-292+j*24,628-j*113),39,bone)
                tube([(201,162,-67,132),(337,313,-261,104),(403,402,-657,0)],[scale,ink],8)
                # fractured diadem
                tube([(74,188,218,81),(202,241,63,86),(323,228,-94,58)],gold,7)
                for j in range(2):
                    x=144+j*127
                    h=280 if (s==1 and j==1) else 440+143*j
                    tube([(x,213,142-j*151,77),(x+25,310,90-j*151,71),(x+53,h+42,13-j*217,45 if h==280 else 0)],[brass,gold],5)
        lens((0,118,347),(0,575,73),101,66,[brass,gold,honey])
        gem((0,249,302),(57,101,52),poison,1.2)
    part('tail_a',(0,1004,-1139))
    tube([(0,1037,-973,296),(0,889,-1582,218),(97,776,-2196,153)],scale,10)
    part('tail_b',(97,776,-2196))
    tube([(88,781,-2101,163),(271,736,-2721,127),(286,873,-3212,87),(155,1065,-3784,17)],[amethyst,scale,gold],9)
    for j in range(4):
        lens((193+j*26,923,-2272-231*j),(224+j*32,1139,-2541-209*j),81,77,[amethyst,scale,ink])
    for s in S:
        with flip(s):
            lens((s*271,821,-3120),(s*148+342,915,-3585),101,62,[amethyst,plum,poison])
    lens((269,897,-3192),(95,1223,-4078),184,105,[gold,scale,poison])
    for s in S:
        with flip(s):
            for j,(x,z,xx,zz,r,b,bb) in enumerate([(351,672,1740,267,252,-1177,-1497),(1740,267,3170,1132,183,-1497,-1866),(3170,1132,5520,-554,143,-1866,-676)]):
                wingpart(s,j,x,1220,z)
                tube([(x-87,1220,z,r),(x*.62+xx*.38,1282,z*.59+zz*.41,r*.85),(xx,1220,zz,10 if j==2 else r*.71)],[scale,amethyst],8)
                for i in range(4):
                    a=i/4;k=(i+1)/4
                    l=x*(1-a)+xx*a;u=x*(1-k)+xx*k
                    m=(l+u)/2;f=z*(1-a)+zz*a;h=z*(1-k)+zz*k
                    p=b*(1-a)+bb*a;q=b*(1-k)+bb*k
                    tooth=([562,217,845,386,279,814,201,523,780,175,676,256][j*4+i])*(1-a if j==2 else 1)
                    panel([(l-28,f+13),(u+26,h+19),(u+19,q+91),(m+31,(p+q)*.5-tooth),(m-92,p+132),(l-28,p+79)],1221,65,'853177' if i%2 else 'a33780')
                    lens((l,1241,f),(m+32,1220,(p+q)*.5-tooth),67,57,[scale,grape,scale])
                    with detail():
                        lens((l+84,1251,f-49),(m+39,1266,(p+q)*.5-tooth+186),26,15,lilac)
                for i in range(3):
                    t=(i+.3)/3
                    X=x*(1-t)+xx*t;C=z*(1-t)+zz*t;R=r*(1-t*.49)
                    lens((X-79,1233,C+R*.47),(X+467,1370,C-418),R*.83,R*.7,[grape,amethyst,scale],12)
                if j<2:
                    with at((xx,1229,zz),(90,0,0)):
                        hoop(O,220,38,gold,9,4)
                    ball((xx,1222,zz),(231,202,231),scale,8)
                    tip((xx,1303,zz),(xx+217,1496,zz+390),117,gold)
                else:
                    for i in range(3):
                        tip((x+109*i,1261,z-113*i),(x+101+i*261,1360,z+562-i*224),115,bone)
def heron():
    mount('heron','sky','River shrines',1590,-58)
    hull([(-1501,1277,96,76),(-852,1129,374,345),(-277,1060,414,394),(454,1054,463,467),(934,1131,334,361),(1137,1211,145,157)],snow,8)
    saddle(ox,gold,red,428,398)
    flightlegs(False)
    part('neck',(0,1240,753))
    tube([(0,1037,712,319),(0,1151,1125,264),(0,1469,1398,184),(0,1791,1358,138),(0,2160,1023,133),(0,2577,1156,145),(0,2731,1402,156)],paper,7)
    for i in range(3):
        with at((0,2124+i*83,1065-21*i),(-25,0,0)):
            lat([(-39,151),(-13,166),(28,151)],red if i!=1 else gold,9)
    for s in S:
        with flip(s):
            lens((73,1580,1413),(172,635,712),154,99,[snow,paper,shade])
            tube([(0,2220,997,22),(254,2089,871,27),(340,1986,422,23),(419,1836,-292,21),(581,1739,-1143,5)],red,6)
    part('head',(0,2710,1339))
    hull([(-0+1101,2708,126,109),(1324,2748,244,229),(1576,2741,234,196),(1812,2695,137,119)],snow,8)
    hull([(1667,2708,163,110),(1929,2690,142,99),(3066,2608,0,0)],[brass,gold],5)
    lens((0,2632,1777),(0,2605,2950),111,38,black)
    lens((0,2859,1678),(0,2902,908),168,98,red)
    for s in S:
        with flip(s):
            lens((109,2756,1804),(229,2804,447),127,78,black,79)
            glare((187,2760,1662),71,amber,58,black)
    part('tail_a',(0,1211,-959))
    hull([(-1842,1342,344,71),(-1318,1277,339,178),(-835,1221,295,221)],black,6)
    part('tail_b',(0,1317,-1663))
    for i in range(-2,3):
        lens((121*i,1330,-1364),(339*i,1553-62*abs(i),-2792+231*abs(i)),216,69,[red,black,snow if i%2 else black],n=4)
    for s in S:
        with flip(s):
            for j,(x,z,u,v,b,q) in enumerate([(354,609,1837,779,-966,-1089),(1837,779,3421,989,-1089,-931),(3421,989,5120,495,-931,346)]):
                wingpart(s,j,x,1240,z)
                foil([(x-111,1253,z,b,173-j*33),(u,1230,v,q,152-j*39)],snow)
                for i in range(6):
                    a=i/6;X=x+(u-x)*a;Z=z+(v-z)*a;B=b+(q-b)*a
                    w=(u-x)/6
                    lens((X,1236,Z-527),(X+569+j*201,1192-i*7,B-742+107*(i%2)),w,101,[shale,black,black],-12,n=4)
                    lens((X,1354,Z-49),(X+496,1321,B-178),w*.83,144,[paper,snow,'98a6b7'],-12,n=4)
                    with detail():
                        lens((X+13,1327,Z-679),(X+534+j*193,1211-i*7,B-625),17,12,steel,n=4)
                for i in range(4):
                    t=i/4
                    X=x+(u-x)*t;F=z+(v-z)*t
                    lens((X,1321,F-26),(X+676,1441,F-860),246,94,[snow,paper,'ccb698'] if j==1 else [paper,snow,shade],-8,n=4)
                tube([(x-34,1253,z-61,94),(u,1242,v-45,91)],red if j==1 else black,5)
                if j==1:
                    for i in range(3):lens((u-298,1478,v-271*i),(u+311,1479,v-489-275*i),126,53,red,n=4)

def moth():
    mount('moth','sky','Lantern groves',1600,-32)
    inkblue='242045'; peacock='11637a'; coral='ff5e44'
    hull([(-1267,1067,214,224),(-803,1061,433,420),(0,1074,426,412),(786,1118,503,461),(1155,1227,264,312)],inkblue,12)
    saddle(peacock,gold,sun,457,411)
    for s in S:
        for j in range(2):
            z=627-j*1326
            part('leg_'+('f' if j==0 else 'b')+side(s),(s*327,939,z))
            with flip(s):
                tube([(288,992,z,127),(615,728,z+125,109),(552,165,z+146-321*j,55),(566,50,z+321-412*j,50)],inkblue,8)
                lens((352,936,z),(733,659,z+192),126,94,[gold,pearl,sand])
                rod((573,327,z+139-222*j),(564,254,z+151-264*j),69,gold,7)
                tip((566,52,z+321-412*j),(556,0,z+577-362*j),51,brass)
    part('tail_a',(0,1127,-858))
    hull([(-1765,1053,292,314),(-1591,1067,337,351),(-1492,1071,347,362),(-1151,1077,419,416),(-1066,1081,422,427),(-782,1093,362,383)],[peacock,gold,inkblue,gold,peacock],12)
    part('tail_b',(0,1052,-1660))
    hull([(-2489,1142,72,93),(-2122,1108,221,234),(-1941,1084,274,276),(-1764,1057,301,317),(-1599,1060,284,303)],[coral,sand,inkblue,gold],12)
    global tag
    for j,h in enumerate([1490,1476,1436,1408,1357,1338]):
        tag='tail_a' if j<4 else 'tail_b'
        gem((0,h,-973-225*j),(69,59,74),sun,.91,4)
    part('neck',(0,1179,868))
    ball((0,1226,946),(602,617,406),sand,12,m=5)
    for i in range(18):
        with at((0,1231,964),(0,0,20*i)):
            lens((0,310,203),(0,783-i%2*98,-237),194,165,[paper,pearl,sand])
            lens((0,269,243),(0,622,123),141,129,[sand,pearl,paper])
    part('head',(0,1341,1125))
    ball((0,1359,1367),(439,399,384),inkblue,12,m=6)
    for s in S:
        with flip(s):
            with at((297,1423,1589),(4,45,23)):
                ball(O,(156,198,74),gold,10)
                ball((0,2,23),(141,179,92),black,10)
                gem((0,7,112),(56,132,22),lemon,1.3,6)
            tube([(127,1608,1417,52),(312,1959,1411,38),(604,2159,1235,23),(861,2179,992,0)],gold)
            for j in range(7):
                x=232+78*j;y=1880+min(j,4)*69;z=1414-52*j
                lens((x,y,z),(x-89,y+301-j*9,z-174),68,43,coral if j%2 else gold)
    lens((0,1353,1647),(0,863,1841),95,94,gold)
    with at((0,695,1801)):
        lat([(-264,101),(-209,151),(-123,201),(121,201),(217,149),(247,109)],honey,12,1.23)
        mark(O)
        for h in (-244,-141,0,141,244):
            w=158 if abs(h)>200 else 207
            lat([(h-16,w),(h+16,w)],inkblue,12)
        tassel((0,-245,0),248,red)
    for s in S:
        with flip(s):
            lens((36,1516,1697),(362,1641,1519),58,48,[sand,gold,pearl])
    # Each cell has an opaque lead frame and a luminous inset on both faces.
    for s in S:
        with flip(s):
            sections=[(303,891,-904),(1031,1453,-1681),(1826,1950,-2287),(2619,2336,-1915),(3408,2531,-539),(4247,2380,11),(4864,2075,776),(5186,1712,1594)]
            colors=[peacock,ceramic,'72e7cf',honey,coral,rose]
            for j,(l,r) in enumerate([(0,2),(2,4),(4,7)]):
                wingpart(s,j,sections[l][0],1210,420)
                for i in range(l,r):
                    x,f,b=sections[i];u,h,q=sections[i+1]
                    def column(x,f,b,k):
                        return np.array([(x,f),(x+36,f*.86+b*.14),(x-78,f*.66+b*.34),(x+51,f*.42+b*.58),(x-49,f*.19+b*.81),(x,b)])
                    a=column(x,f,b,i);d=column(u,h,q,i+1)
                    if i==6:d[:,0]=u
                    for k in range(5):
                        v=np.array([a[k],d[k],d[k+1],a[k+1]])
                        m=v.mean(0)
                        panel(m+(v-m)*1.055,1210+j*5,74,inkblue)
                        base=[[1,2,3,4,5,4,3],[2,3,4,5,0,3,4],[3,4,5,0,1,2,5],[4,5,0,1,2,1,0],[5,0,1,2,0,0,1]][k][i]
                        panel(m+(v-m)*.872,1210+j*5,84,colors[base],.39 if base!=0 else .13)
                        with detail():
                            if k in (0,4):
                                gem((m[0],1262+j*5,m[1]),(71,16,61),sun,.83,4)
                    rod((x,1211,f),(u,1211,h),66,gold,7)
                    rod((x,1213,b),(u,1213,q),61,inkblue,7)
                if j<2:
                    x,f,b=sections[r]
                    tube([(x,1210,f,77),(x-31,1210,(f+b)/2,59),(x,1210,b,72)],inkblue,7)
                if j==1:
                    lens((1790,1210,-1528),(1311,1139,-3266),284,76,[peacock,rose,gold])
                if j in (1,2):
                    x,z,w=(2464,-592,464) if j==1 else (3905,1424,402)
                    with at((x,1219,z),(90,0,0)):
                        for ratio,c,t in [(1,inkblue,101),(.83,gold,112),(.7,coral,123),(.53,inkblue,136),(.29,sun,148)]:
                            oval(O,(w*ratio,w*1.22*ratio,t),c,10,.7 if c==sun else 0)
def ray():
    mount('ray','sky','Dawn cloudbanks',1600,-324)
    slate='3e5476'; edge='1b3052';cloth='f7d994'
    foil([(-764,1022,1396,-1566,271),(-353,1047,1812,-1977,416),(353,1047,1812,-1977,416),(764,1022,1396,-1566,271)],slate,sakura)
    saddle('ad4636',honey,ice,514,370)
    for s in S:
        with flip(s):
            for i in range(2):
                z=522-1388*i
                tube([(0,1464-i*132,z,94),(382,1458-i*121,z,94),(793,1260-i*38,z-142,85),(867,1031,z-139,76),(528,795,z,71),(0,725,z,73)],cloth,6)
                coin((558,1424-i*93,z-82),124,ice,brass,(-72,0,0),.8)
            for i in range(4):
                lens((285,1438-i*52,287-291*i),(808,1297-i*48,261-324*i),119,46,[sand,cloth,pearl])
    part('head',(0,1047,1190))
    hull([(992,1075,568,328),(1463,1014,852,393),(1908,1007,715,275),(2174,953,405,163),(2268,939,129,98)],slate,12)
    hull([(1392,866,647,218),(1902,881,679,178),(2202,885,362,99),(2290,898,156,60)],sakura,10)
    for s in S:
        with flip(s):
            tube([(547,996,1633,208),(847,913,2088,163),(993,976,2559,114),(838,1208,2889,0)],[edge,slate,sakura],9)
            ball((490,1084,1948),(143,109,116),edge,8)
            glare((561,1115,2031),111,ice,41,edge)
            for j in range(3):
                lens((103+j*91,1314,1851-j*159),(433+j*121,1267,1696-j*188),61,33,sky,e=.22)
    for s in S:
        with flip(s):
            lens((82,1367,1564),(814,1208,1236),144,68,[edge,slate,sky])
            for i in range(3):
                lens((122+i*39,906,2107-91*i),(623+i*54,824,1653-101*i),92,54,[pearl,sakura,slate])
    part('tail_a',(0,993,-1379))
    tube([(0,981,-1313,311),(0,863,-2173,182),(0,907,-3171,101)],[slate,edge],9)
    part('tail_b',(0,907,-3171))
    tube([(0,897,-3071,111),(-157,956,-4312,74),(-202,1157,-5183,56),(-204,1236,-5812,0)],[edge,slate,brass],8)
    for s in S:
        with at((-199,1114,-4987)),flip(s):
            lens((0,0,472),(537,167,-643),169,51,[brass,gold,honey])
            lens((0,0,191),(269,143,-789),72,34,[brass,ice,gold],e=.47)
    for s in S:
        with flip(s):
            points=[(582,1561,-1609,313),(1312,1472,-1132,272),(2101,1243,-907,223),(2821,972,-1018,186),(3522,666,-1277,148),(4311,301,-1634,119),(4989,-253,-1994,79),(5574,-1006,-2194,46),(5804,-1979,-2305,17)]
            for j,(a,b) in enumerate([(0,2),(2,4),(4,8)]):
                x,f,p,h=points[a]
                wingpart(s,j,x,1025,0)
                rows=[(x-136,1011,f-38,p+36,h*.94)]+[(x,1025,f,p,h) for x,f,p,h in points[a:b+1]]
                foil(rows,slate,sakura)
                for i in range(a,b):
                    x,f,p,h=points[i];u,g,q,k=points[i+1]
                    rod((x,1018,f),(u,1018,g),h*.29,edge,6,w2=k*.29)
                    lens((x-53,1032+h*.96,.7*f+.3*p),(u+8,1026+k*.93,.43*g+.57*q),149,33,edge)
                    lens((x-63,1026+h*.39,.14*f+.86*p),(u,1038+k*.36,.18*g+.82*q),87,34,sakura)
                    with detail():
                        for l in range(3):
                            v=.18+l*.264
                            gem((x+v*(u-x),1039+.95*(h*(1-v)+k*v),(.65*f+.35*p)*(1-v)+(.65*g+.35*q)*v),(41,26,53),ice,.86)
                    lens((x-52,1023+h*.7,.43*f+.57*p),(u+14,1024+k*.75,.29*g+.71*q),119,33,'6986a0')
                if j<2:
                    x,f,p,h=points[b]
                    tube([(x-53,1025,p,41),(x-25,1025+.38*h,p*.88+f*.12,57),(x,1036+h,p*.32+f*.68,61),(x,1025,f,49)],cloth)

def whirler():
    mount('whirler','sky','Neon city',1610,-130)
    AXES[who]={'spin_a':('y',840),'spin_b':('y',-840),'spin_c':('z',1220)}
    teal='118589';deep='0d414d';pat='21b6ac';neon='24fcff';rim='e69d47'
    hull([(-1685,1027,179,166),(-1272,958,424,332),(-743,985,613,449),(67,949,616,461),(951,1042,525,482),(1531,1153,369,407),(2028,1342,146,238),(2221,1456,49,116)],[black,deep,black,deep,teal,teal,rim],10)
    hull([(-1473,1141,246,147),(-914,1145,664,274),(-471,1139,642,275),(37,1108,636,281),(718,1203,569,378),(1184,1305,501,347),(1800,1422,289,224),(2160,1441,116,151)],[teal,teal,deep,teal,pat,teal,deep],10)
    box((0,1356,-122),(648,306,703),black,77)
    saddle(deep,rim,neon,402,362)
    hull([(-1185,1383,284,148),(-786,1385,424,185),(-647,1396,404,204),(-561,1406,356,188)],[deep,rim,teal],10)
    for s in S:
        with flip(s):
            tube([(204,1133,-1442,81),(569,1120,-964,89),(621,1127,-203,91),(612,1176,541,86),(492,1229,1215,82),(261,1337,1846,69),(26,1437,2180,62)],rim,7)
            tube([(235,1082,-1432,24),(631,1084,-957,29),(691,1086,-203,26),(679,1136,542,28),(563,1187,1211,28),(333,1297,1846,24),(61,1391,2199,17)],neon,6,1.96)
            # cockpit rails and instrument bank
            tube([(341,1271,-678,41),(412,1516,-487,39),(438,1548,328,37),(418,1512,993,34)],rim,7)
            lens((189,1491,319),(354,1634,1551),181,96,[black,deep,teal])
            with detail():
                for i in range(4):
                    box((296,1646-i*4,768+149*i),(181,41,61),neon,8,(0,-18,0),1.31)
            box((839,981,89),(825,283,606),deep,74)
            box((851,1017,112),(754,251,351),rim,57)
            with at((530,1274,-1142),(0,90,0)):
                plate([(-594,-251),(-541,83),(488,631),(754,607),(420,-161)],0,136,teal,rim)
                plate([(-115,121),(471,483),(633,508),(551,395)],74,19,neon,e=1.4)
            with at((389,912,-1387),(0,180,0)):
                hull([(-498,0,188,203),(-141,0,193,216),(-68,0,213,222),(0,0,206,207),(1,0,158,159),(-47,0,151,152)],[deep,rim,black,rim,black],12)
                oval((0,0,-39),(155,155,11),neon,12,1.45)
                oval((0,0,-19),(97,97,34),deep,10)
            with at((1889,1027,96)):
                rod((0,-197,0),(0,-63,0),99,rim,9)
                for j in range(3):
                    with at(r=(0,120*j,0)):box((0,-151,351),(67,61,631),deep)
                lat([(-231,724),(-179,794),(-119,835),(107,835),(163,811),(194,747),(182,655),(125,623),(-103,622),(-216,647),(-231,724)],[black,rim,teal,pat,teal,rim,deep,black,deep,black],24,cap=False)
                lat([(-77,843),(-21,843)],neon,24,1.84,cap=False)
                for i in range(8):
                    with at(r=(0,i*45,0)):
                        box((0,171,717),(119,71,188),deep,17)
                        with detail():
                            box((0,213,714),(67,12,124),rim)
                            gem((0,227,708),(14,13,19),black)
                with detail():
                    hoop((0,118,0),630,15,neon,24,4,1.52,(90,0,0))
    with at((0,1514,2079),(0,0,0)):
        hull([(-364,14,299,118),(-28,44,213,133),(102,44,154,92)],[deep,rim],8)
        oval((0,44,121),(131,66,34),black,8)
        oval((0,47,142),(102,41,11),neon,8,1.64)
    hull([(583,1450,304,162),(749,1498,372,203),(983,1493,328,179),(1372,1518,166,111)],black,8)
    coin((0,1545,569),121,neon,rim,(0,180,0),1)
    lens((0,1575,1268),(0,1662,2191),117,98,rim)
    with at((0,1191,-1807)):
        hoop(O,524,75,teal,24,6)
        hoop((0,0,-51),504,27,rim,24,4)
        for i in (-1,1):rod((i*478,0,21),(i*378,-85,594),62,deep,7)
        rod((0,0,396),(0,0,0),103,rim,10)
    for name,x in [('spin_a',1889),('spin_b',-1889),('spin_c',0)]:
        p=(x,1027,96) if x else (0,1191,-1807)
        part(name,p)
        with at(p,(90 if x else 0,0,0),1 if x else .715):
            for i in range(7):
                with at(r=(0,0,360*i/7)):
                    plate([(-43,114),(41,89),(174,453),(154,564),(21,591),(-82,357)],0,43,steel if i%2 else teal,deep)
                    with detail():plate([(9,486),(166,461),(156,514),(21,541)],-24,10,neon,e=1.4)
            hull([(-156,0,64,64),(-91,0,156,156),(-37,0,177,177),(95,0,151,151),(111,0,112,112)],[rim,teal,black,rim],12)
            coin((0,0,-146),90,neon,rim,(0,180,0),1.1)

def rider(name):
    global parts,piv,tag
    parts={};piv={};part('rider',O)
    seat,grip=INFO[name]
    with at(seat):
        lat([(1,124,141),(148,167,141),(226,142,113),(469,216,133,0,54),(564,176,137,0,65),(616,83,85,0,77)], [navy,bronze,navy,ocean,blue],10)
        lat([(176,169,136),(221,161,131)],gold,10)
        ball((0,712,106),(132,154,145),black,10)
        lat([(716,144,152,0,103),(759,148,153,0,105),(838,108,113,0,91),(871,46,47,0,86)],[gold,red,ox],10)
        gem((0,683,244),(83,19,8),ice,.92)
        for s in S:
            with flip(s):
                ball((211,521,38),(99,97,128),red,8)
                tube([(227,514,67,86),(263,281,168,75),(137,grip[1]-seat[1],grip[2]-seat[2],54)],[ocean,navy],8)
                ball((137,grip[1]-seat[1],grip[2]-seat[2]),64,brass,7)
                tube([(94,113,0,110),(285,33,118,102),(398,-169,224,92)],navy,8)
                tube([(398,-159,224,87),(455,-263,178,94),(455,-499,109,69),(455,-539,223,61)],[gold,coal,bronze],8)
                ball((456,-534,207),(84,61,141),coal,8)
        lens((0,566,-53),(0,328,-626),148,36,[ox,red,honey])
    return unpack(parts[tag][0])
def distance():
    part('all',O)
    n=who
    def body(c,w,a,b,h=390,y=1080):
        hull([(a,y,103,122),(a*.64,y,w,h),(0,y,w*.94,h*.88),(.64*b,y,w*1.12,h*1.08),(b,y,151,168)],c,7)
    def legs4(x,f,b,w,c,d):
        for s in S:
            for z in (f,b):
                tube([(x*s,1190,z,w*1.47),(x*s,641,z-87,w*.73),(x*s,161,z,w*.6),(x*s,0,z+65,w*.88)],[c,d,d],5)
    if n=='stag':
        body(bark,363,-1072,997,378,1123)
        legs4(280,645,-666,136,bark,ash)
        tube([(0,1124,677,368),(0,1576,909,314),(0,2126,1113,177)],bark,7)
        tube([(0,2052,947,173),(0,2096,1234,201),(0,1922,1614,93)],bark,7)
        for s in S:
            with flip(s):
                tube([(126,2160,1067,91),(260,2413,1072,74),(787,2686,920,66),(891,3176,1011,0)],[wood,cedar,honey],5)
                for i in range(3):tip((250+267*i,2397+129*i,1047-60*i),(202+377*i,2966+64*i,1127),57,cedar,5)
                gem((366,2409,1011),66,gold)
                lens((91,2151,1145),(421,2334,994),98,51,bark,n=4)
                gem((377,1200,631),(98,204,191),gold)
        lens((0,1371,-929),(0,911,-1253),166,153,bark)
    if n in ('kilncat','roothound'):
        cat=n=='kilncat';c=glaze if cat else root
        body(c,414,-1274,1100,387)
        legs4(329,777,-829,179,c,c)
        ball((0,1314,1011),(506,491,473),clay if cat else oak,7)
        hull([(1044,1441,209,227),(1393,1463,399,353),(1690,1422,277,249),(1917 if cat else 2116,1289,120,118)],c,7)
        for s in S:
            tip((236*s,1593,1335),(353*s,1911,1311),126,c)
            gem((236*s,1504,1699),(94,37,36),magma if cat else amber,1)
            if not cat:
                gem((444*s,1428,726),(175,167,187),red)
                for j in range(3):rod((s*391,988,-241+184*j),(s*308,771,-153+184*j),27,amber,4,1)
            else:
                for z in (721,-842):
                    for i in range(3):tip((526*s,1201-i*108,z+133),(538*s,1143-i*101,z-224),28,magma,4,1)
        if cat:tube([(0,1149,-1113,133),(102,817,-1575,101),(394,967,-1988,82),(366,1298,-2122,112),(179,1548,-2160,0)],[c,c,gold,fire])
        else:
            tube([(0,1147,-1108,159),(0,1559,-1577,141),(0,1902,-1509,76)],oak)
            gem((0,1872,-1611),(274,142,139),fern)
    if n=='ram':
        body(snow,494,-1129,1142,499,990)
        legs4(334,638,-658,208,snow,navy)
        ball((0,1292,813),(617,651,588),snow,9)
        tube([(0,1549,1023,336),(0,1456,1461,303),(0,1156,1757,162)],navy,7)
        for s in S:
            tube([(279*s,1642,1538,203),(416*s,1866,1067,190),(507*s,1547,767,162),(612*s,1180,1066,125),(659*s,1371,1384,81),(697*s,1613,1144,0)],[sky,blue,sky,blue,ice],6)
            rod((s*116,1453,-528),(s*426,1045,-1004),77,navy)
    if n=='strider':
        body(patina,434,-966,771)
        for s in S:
            tube([(s*434,1123,-337,171),(s*454,585,-511,119),(s*439,83,91,77),(s*455,0,371,53)],[copper,navy,brass],5)
            with at((429*s,1044,171),(0,90,0)):oval(O,(349,349,155),gold,9)
            gem((s*483,1103,-381),(148,249,227),copper)
            lens((0,1212,-716),(464*s,1623,-2112),243,151,ceramic)
        tube([(0,1119,427,299),(0,1559,772,207),(0,1948,684,126),(0,2151,899,155)],[copper,ceramic,copper])
        hull([(424,2350,51,72),(887,2131,242,221),(1159,2128,197,184),(1589,1918,0,0)],[red,ceramic,gold],7)
    if n=='drake':
        body(scale,486,-1377,1169,479)
        tube([(0,1178,829,403),(0,1801,1201,318),(0,2001,1580,336),(0,1684,2421,154)],amethyst,7)
        tube([(0,1045,-969,311),(0,757,-2178,177),(291,808,-3155,97),(129,1211,-4044,15)],[scale,amethyst,gold])
        for s in S:
            with flip(s):
                tip((142,2218,1752),(327,2669,1526),124,gold)
                tip((213,2194,1523),(486,2515,1055),134,ink)
                tube([(352,1114,-621,225),(439,467,-809,122),(465,0,-521,139)],scale)
                tube([(276,1217,626,242),(1744,1217,276,183),(3177,1215,1121,139),(5512,1214,-572,16)],scale)
                for j,(x,z,u,v) in enumerate([(343,625,1740,272),(1740,272,3179,1120),(3179,1120,5517,-564)]):
                    for i in range(3):
                        a=x+(u-x)*i/3;f=z+(v-z)*i/3;w=(u-x)/3
                        panel([(a,f),(a+w,f+(v-z)/3),(a+w,-1348 if j<2 else -1412+i*281),(a+.5*w,-1872-438*(i%2)+j*111),(a,-1192)],1210,81,'973371')
    if n=='heron':
        body(snow,426,-1482,1086,396)
        tube([(0,1095,649,336),(0,1459,1385,203),(0,2130,1063,146),(0,2637,1201,127),(0,2758,1559,236),(0,2622,3049,0)],[snow,snow,snow,paper,gold])
        lens((0,2891,1683),(0,2853,611),168,92,red)
        lens((0,1191,-660),(0,1532,-2763),538,168,black)
        for s in S:
            with flip(s):
                tube([(324,1063,-545,121),(413,603,-844,76),(437,0,-559,54)],[black,red],5)
                foil([(297,1241,608,-977,198),(3409,1241,1011,-949,159),(5302,1241,373,168,82)],snow)
                for i in range(7):
                    x=329+699*i
                    lens((x,1221,-248+max(i-4,0)*327),(x+902,1181,-1735+max(i-4,0)*549),578,107,black,n=4)
    if n=='moth':
        body(ink,413,-1891,1109,425)
        for s in S:
            for z in (631,-671):tube([(321*s,1034,z,95),(598*s,719,z,91),(511*s,0,z,44)],ink,4)
        ball((0,1224,889),(669,641,516),bone,8)
        ball((0,1372,1345),(457,433,413),ink,7)
        gem((0,688,1756),(215,341,207),honey,1)
        tip((0,1092,-1574),(0,1146,-2475),292,red)
        for s in S:
            with flip(s):
                tip((173,1648,1388),(821,2289,1018),93,gold)
                for x,f,b,u,g,q,c in [(319,838,-949,1794,1902,-2291,rose),(1794,1902,-2291,3407,2545,-557,honey),(3407,2545,-557,4279,2331,37,rose),(4279,2331,37,5180,1712,1335,ceramic)]:
                    panel([(x,f),(u,g),(u,q),(x,b)],1211,72,c,.31)
                    panel([(x,f),(u,g),(u,g*.7+q*.3),(x,f*.7+b*.3)],1214,87,ceramic,.21)
                for x,z in [(2464,-592),(3905,1424)]:
                    with at((x,1222,z),(90,0,0)):
                        oval(O,(412,531,117),ink,7)
                        oval(O,(254,303,127),gold,6)
    if n=='ray':
        body('3e5476',716,-1966,2148,407,1017)
        for s in S:
            with flip(s):
                foil([(509,1023,1592,-1594,331),(2111,1023,1241,-932,198),(3522,1023,679,-1246,144),(4981,1023,-244,-2019,92),(5801,1023,-1901,-2304,17)],'3e5476',sakura)
                tube([(572,991,1572,228),(924,909,2315,156),(866,1223,2845,0)],[navy,sakura])
                rod((257,1448,433),(809,1201,298),113,bone)
                lens((-s*204,1118,-4773),(-s*204+531,1265,-5644),187,74,gold)
        tube([(0,1007,-1421,293),(0,887,-2966,131),(-208,1147,-4994,79),(-207,1242,-5788,0)],[navy,navy,gold])
    if n=='whirler':
        hull([(-1717,1022,187,211),(-946,1011,626,428),(583,1039,622,498),(1555,1191,406,403),(2217,1447,66,117)],enamel,8)
        hoop((0,1187,-1811),493,94,brass,10)
        box((0,1014,74),(3299,214,352),black)
        for s in S:
            with flip(s):
                tip((462,1013,-832),(577,1901,-1753),241,enamel)
                rod((643,1125,-689),(127,1397,2089),69,gold)
                with at((1889,1022,98)):
                    lat([(-214,719),(-73,838),(34,838),(191,751),(163,599),(0,599)],[teal_far,aqua,teal_far,gold,ink],12,cap=False)
                    rod((0,-91,0),(0,152,0),135,gold)
                    for i in range(3):
                        with at(r=(0,120*i,0)):box((0,0,313),(138,52,543),iron)
    if n in ('stag','strider','ram'):
        for s in S:
            x,y,z={'stag':(155,2132,1337),'strider':(221,2155,953),'ram':(244,1453,1556)}[n]
            gem((x*s,y,z),(67,45,51),ink)
    if n=='whirler':
        with at((0,1187,-1811)):
            for i in range(4):
                with at(r=(0,0,90*i)):box((0,199,0),(118,473,49),steel)
    if n in ('kilncat','roothound','ram','stag'):
        for s in S:
            for z in ([761,-850] if n in ('kilncat','roothound') else [643,-661]):
                x=(286 if n=='stag' else 330)*s
                w=107 if n=='stag' else 157
                lat([(0,w,w*1.27,x,z+43),(141,w,w,x,z)],ink,5)
    with at((0,Y-91,Z)):
        box(O,(566,158,638),saddlehide)
        box((0,73,-317),(531,156,132),gold)
        for s in S:
            with flip(s):
                gem((353,-219,0),(123,261,369),red if n not in ('stag','roothound') else pine,0,4)
    for t,c,e in parts['all'][0]:t[:,:,1]=np.maximum(0,t[:,:,1])
teal_far='118589'

def audit():
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    def tree(t):
        return BVHTree.FromPolygons(t.reshape(-1,3).tolist(),np.arange(t.size//3).reshape(-1,3).tolist(),all_triangles=True,epsilon=.01)
    for key,pair in parts.items():
        if key=='all':continue
        tris,col=unpack(pair[0]+pair[1])
        T=tree(tris)
        # Group by shared vertices or intersecting triangles.
        group=list(range(len(tris)))
        def find(i):
            while group[i]!=i:
                group[i]=group[group[i]]
                i=group[i]
            return i
        owners={}
        for i,t in enumerate(tris):
            for v in t:
                k=tuple(np.round(v,3))
                if k in owners:group[find(i)]=find(owners[k])
                else:owners[k]=i
        for i,j in T.overlap(T):
            group[find(i)]=find(j)
        groups={}
        for i in range(len(tris)):groups.setdefault(find(i),[]).append(i)
        for ids in sorted(groups.values(),key=len,reverse=True)[1:]:
            t=tris[ids].reshape(-1,3)
            if t[:,0].mean()<-1:continue
            point=Vector(t.mean(0))
            d=min(np.linalg.norm(tris[i].mean(0)-point) for i in range(len(tris)) if find(i)!=find(ids[0]))
            if d>32:print('isolated',key,len(ids),t.mean(0).round(),round(d))

def check_contacts(name,entry):
    from mathutils.bvhtree import BVHTree
    def tree(t):
        return BVHTree.FromPolygons(t.reshape(-1,3).tolist(),np.arange(t.size//3).reshape(-1,3).tolist(),all_triangles=True)
    ps=entry['parts']
    pieces={key:np.concatenate([t for k,node,t,c in checked[name] if k==key and node=='mesh']) for key in ps if key!='all'}
    for key,t in pieces.items():
        parent=parent_of(key,ps)
        if not parent or key.startswith('spin'):continue
        base=tree(pieces[parent])
        p=np.array(ps[key]['origin'])
        for a in [-1,0,1]:
            if key.startswith('wing'):r=rot(0,0,a*(30 if key.endswith('_a') else 18))
            elif key.startswith('leg'):r=rot(a*(32 if name in FLY else 45))
            else:r=rot(8*a,12*a)
            if not base.overlap(tree((t-p)@r.T+p)):print('CHECK CONTACT',name,key,a,flush=True)

def save_glb(path,groups,pivot,k,light=None):
    """Rigid GLB. Mesh and optional det nodes, linear vertex tints, UV2.y emission.
    Standard PBR materials are a standalone fallback for viewers without a world shader.
    """
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    raw=bytearray()
    J=dict(asset=dict(version='2.0',generator='mounts.py'),meshes=[],nodes=[],materials=[],
           bufferViews=[],accessors=[],scene=0,scenes=[dict(nodes=[])])
    if light is not None:
        J['extensionsUsed']=['KHR_lights_punctual']
        J['extensions']={'KHR_lights_punctual':dict(lights=[dict(name='warm',type='point',color=[1,.49,.18],intensity=.85,range=1.15)])}
        J['nodes'].append(dict(name='warm',translation=light.tolist(),extensions={'KHR_lights_punctual':dict(light=0)}))
        J['scenes'][0]['nodes'].append(0)
    def add(a,idx=False):
        ar=np.ascontiguousarray(a,dtype='<u4' if idx else '<f4')
        assert np.isfinite(ar).all()
        J['bufferViews'].append(dict(buffer=0,byteOffset=len(raw),byteLength=ar.nbytes,target=34963 if idx else 34962))
        raw.extend(ar.tobytes())
        J['accessors'].append(dict(bufferView=len(J['bufferViews'])-1,componentType=5125 if idx else 5126,count=len(ar),type='SCALAR' if idx else 'VEC'+str(ar.shape[1]),min=np.atleast_1d(ar.min(0)).tolist(),max=np.atleast_1d(ar.max(0)).tolist()))
        return len(J['accessors'])-1
    # Bake local occlusion independently, keeping rotating joints free of ghost shadows.
    if not path.stem.endswith('_all'):
        triangles=np.concatenate([p for g in groups for p,c,e in g])
        tree=BVHTree.FromPolygons(triangles.reshape(-1,3).tolist(),np.arange(triangles.size//3).reshape(-1,3).tolist(),all_triangles=True)
    else:tree=None
    rays=[Vector((cos(i*2.4)*math.sqrt(1-a*a),a,sin(i*2.4)*math.sqrt(1-a*a))) for i,a in enumerate(np.linspace(-.95,.95,20))]
    for nodename,g in zip(['mesh','det'],groups):
        if not g:continue
        t,c=unpack(g)
        normal=norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]))
        if tree is not None:
            groups_ao=np.c_[normal,np.sum(t[:,0]*normal,axis=1),c]
            _,face=np.unique(groups_ao.round(4),return_inverse=True,axis=0)
            face=face.ravel()
            ao=np.ones(len(c))
            for j,(p,n) in enumerate(zip(t.mean(1),normal)):
                if c[j,3]:continue
                N=Vector(n);origin=Vector(p)+N*.45
                occ=0
                for ray in rays:
                    w=N.dot(ray)
                    if w<.1:continue
                    dist=tree.ray_cast(origin,ray,74)[3]
                    if dist is not None:occ+=w*(1-dist/74)
                ao[j]=1-min(.27,.067*occ)
            c[:,:3]*=(np.bincount(face,ao)/np.bincount(face))[face,None]
        J['scenes'][0]['nodes'].append(len(J['nodes']))
        J['nodes'].append(dict(name=nodename,mesh=len(J['meshes'])))
        primitives=[]
        J['meshes'].append(dict(name=nodename,primitives=primitives))
        for light_rgb in np.unique(c[:,:3]*c[:,3:],axis=0):
            mask=np.all(c[:,:3]*c[:,3:]==light_rgb,axis=1)
            q=t[mask].reshape(-1,3)
            pos=(q-pivot)*k
            normals=np.repeat(normal[mask],3,axis=0)
            rgba=np.repeat(c[mask],3,axis=0)
            uv=np.stack([q[:,0]+.41*q[:,2],q[:,1]-.62*q[:,2]],axis=1)/500
            uv2=np.c_[np.zeros(len(q)),rgba[:,3]]
            rgba[:,3]=1
            packed=np.c_[pos,normals,rgba,uv,uv2].astype('<f4')
            verts,ix=np.unique(packed,return_inverse=True,axis=0)
            attr={a:add(verts[:,b:d]) for a,b,d in [('POSITION',0,3),('NORMAL',3,6),('COLOR_0',6,10),('TEXCOORD_0',10,12),('TEXCOORD_1',12,14)]}
            primitives.append(dict(attributes=attr,indices=add(ix.ravel(),True),material=len(J['materials'])))
            J['materials'].append(dict(name='paint',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.71),emissiveFactor=np.minimum(light_rgb,1).tolist()))
            if np.isclose(rgba[0,0],lin('74dfed')[0],atol=.04) and np.isclose(c[mask][0,3],.021):
                J['materials'][-1].update(alphaMode='BLEND',name='glass')
                J['materials'][-1]['pbrMetallicRoughness'].update(baseColorFactor=[1,1,1,.22],roughnessFactor=.18)
    J['buffers']=[dict(byteLength=len(raw))]
    hdr=json.dumps(J,separators=(',',':')).encode()
    hdr+=b' '*(-len(hdr)%4)
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(hdr)+len(raw),len(hdr),0x4e4f534a)+hdr+struct.pack('<II',len(raw),0x004e4942)+raw)
def read_glb(path):
    buf=path.read_bytes()
    magic,ver,total,h=struct.unpack_from('<4sIII',buf)
    assert (magic,ver,total)==(b'glTF',2,len(buf))
    doc=json.loads(buf[20:20+h])
    def attr(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
        return np.frombuffer(buf,offset=28+h+v['byteOffset'],count=v['byteLength']//4,dtype='<u4' if a['componentType']==5125 else '<f4').reshape(a['count'],-1)
    for node in doc['nodes']:
        if 'mesh' not in node:continue
        for pr in doc['meshes'][node['mesh']]['primitives']:
            ii=attr(pr['indices']).reshape(-1,3)
            data={name:attr(i) for name,i in pr['attributes'].items()}
            p=data['POSITION'][ii].astype(float)
            n=data['NORMAL'][ii[:,0]]
            cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            assert (np.sum(n*cross,axis=1)>1e-10).all(),path
            assert np.all(np.linalg.norm(n,axis=1)>.99)
            e=data['TEXCOORD_1'][ii[:,0],1]
            assert e.max()<=2.4
            yield node['name'],p,np.c_[data['COLOR_0'][ii[:,0],:3],e]
checked={}
def build():
    manifest={}
    for name,((build,h,where),ps,anchors,lamps,k,d) in DATA.items():
        entry=manifest[name]=dict(build=build,source=where,parts={})
        entry['seat'],entry['grip']=[(np.array(v)*.001).round(5).tolist() for v in INFO[name]]
        counts=np.zeros(3,dtype=int)
        for key,groups in ps.items():
            path=OUT/('mt_'+name+'_'+key+'.glb')
            origin=(anchors[key]+d)*k if key!='all' else np.zeros(3)
            light=(lamps[key]+d)*k-origin if key in lamps else None
            save_glb(path,groups,origin/k-d,k,light)
            totals=[0,0]
            for node,t,c in read_glb(path):
                totals[node=='det']+=len(t)
                checked.setdefault(name,[]).append((key,node,t+origin,c))
            assert totals==[sum(len(t) for t,c,e in g) for g in groups]
            if key=='all':counts[2]=totals[0]
            else:counts[:2]+=totals
            entry['parts'][key]=dict(origin=origin.round(7).tolist(),mesh=totals[0],det=totals[1])
            if key.startswith('spin'):
                axis,speed=AXES[name][key];entry['parts'][key].update(axis=axis,degrees_per_second=speed)
            if light is not None:entry['parts'][key]['warm']=light.round(7).tolist()
        assert (counts<=[9000,3000,700]).all(),(name,counts)
        mesh=np.vstack([t.reshape(-1,3) for key,node,t,c in checked[name] if key!='all'])
        assert name in ('ray','whirler') or abs(mesh[:,1].min())<1e-6
        check_contacts(name,entry)
        entry['triangles']=counts.tolist()
        print('verified',name,*counts,flush=True)
    (ROOT/'joints.json').write_text(json.dumps(manifest,indent=2))
    notes(manifest)


def review():
    import bpy
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
    sc.render.use_persistent_data=False
    sc.render.threads_mode='FIXED';sc.render.threads=10
    pref=bpy.context.preferences.addons['cycles'].preferences
    if pref.get_devices_for_type('OPTIX'):
        pref.compute_device_type='OPTIX';sc.cycles.device='GPU'
        for dev in pref.get_devices_for_type('OPTIX'):dev.use=dev.type=='OPTIX'
        sc.cycles.denoiser='OPTIX'
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    def obj(d):
        o=bpy.data.objects.new('studio',d);sc.collection.objects.link(o);return o
    cam=obj(bpy.data.cameras.new('lens'));sc.camera=cam;cam.data.type='ORTHO';cam.data.clip_end=300
    sc.world=bpy.data.worlds.new('studio');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes['Background']
    def sun(key,r,col,angle):
        o=obj(bpy.data.lights.new(key,'SUN'));o.rotation_euler=r;o.data.color=col;o.data.angle=angle;return o.data
    key=sun('key',(.86,0,-.74),(1,.82,.63),.28)
    rim=sun('edge',(-1.1,0,-.98),(.62,.86,1),.25)
    fill=sun('fill',(1.28,0,.88),(.77,.83,1),.54)
    bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,-.001))
    g=bpy.context.object;gm=bpy.data.materials.new('floor');gm.use_nodes=True
    ground=gm.node_tree.nodes['Principled BSDF']
    g.data.materials.append(gm)
    mat=bpy.data.materials.new('pigment');mat.use_nodes=True
    nt=mat.node_tree;bs=nt.nodes['Principled BSDF']
    for k,v in [('pigment','Base Color'),('glow','Emission Color')]:
        attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name=k
        nt.links.new(attr.outputs[0],bs.inputs[v])
    attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name='glass'
    nt.links.new(attr.outputs[0],bs.inputs['Alpha'])
    bs.inputs['Emission Strength'].default_value=1.8
    bs.inputs['Roughness'].default_value=.69
    bs.inputs['Specular IOR Level'].default_value=.24
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'

    def snap(mode,names,file,px):
        night=mode=='night';line=mode=='lineup';far=mode=='far'
        bg.inputs[0].default_value=(.055,.091,.218,1) if night else (.62,.77,1,1)
        bg.inputs[1].default_value=.69 if night else .52
        key.energy=.72 if night else 3.15;rim.energy=1.6 if night else 3.3;fill.energy=.39 if night else .83
        key.color=(.38,.52,1) if night else (1,.84,.7)
        ground.inputs[0].default_value=(.037,.054,.098,1) if night else (.115,.161,.232,1)
        a=radians(dict(back=32,pose=17,night=23,lineup=12,far=23).get(mode,21 if names[0] in FLY else 15))
        cols=len(names) if line else 2 if len(names)>1 else 1
        rows=math.ceil(len(names)/cols)
        W=1.81 if names[0] in FLY else 1.21
        width=cols*W;height=rows
        batch=[];colors=[];off=0
        for i,name in enumerate(names):
            t,c=assemble(name,far,mode=='pose',line)
            yaw= (157 if name in FLY else 151) if mode=='back' else (-66 if name not in FLY else -21) if mode=='pose' else -49 if line and name in GROUND else -35 if line else (-32 if name in FLY else -48)
            t=t@rot(0,yaw).T
            u=t.reshape(-1,3)
            if line:
                t[:,:,0]+=off-u[:,0].min()
                off=u[:,0].max()+.5
            else:
                screen=u[:,1]*cos(a)-u[:,2]*sin(a)
                f=min((W-.08)/np.ptp(u[:,0]),.9/np.ptp(screen))
                t*=f
                t[:,:,0]+=(i%cols-(cols-1)*.5)*W-(u[:,0].max()+u[:,0].min())/2
                if mode=='pose' and name not in ('whirler','ray'):t[:,:,1]-=u[:,1].min()
                screen=u[:,1]*cos(a)-u[:,2]*sin(a)
                t[:,:,2]+=((max(screen)+min(screen))*.5+(i//cols-(rows-1)*.5))/sin(a)
            batch.append(t);colors.append(c)
        g.location.z=-.001
        t=np.concatenate(batch).reshape(-1,3);c=np.concatenate(colors)
        if line:
            width=off;height=5.3;t[:,0]-=(width-.5)/2;t[:,1]-=1.99;g.location.z=-1.991
        me=bpy.data.meshes.new(mode)
        me.from_pydata((t[:,[0,2,1]]*[1,-1,1]).tolist(),[],np.arange(len(t)).reshape(-1,3).tolist())
        for label,col in [('glass',np.repeat(np.where(np.isclose(c[:,3:],.021),.17,1),3,axis=1)),('pigment',c[:,:3]),('glow',c[:,:3]*c[:,3:])]:
            attr=me.color_attributes.new(name=label,type='FLOAT_COLOR',domain='POINT')
            attr.data.foreach_set('color',np.repeat(np.c_[col,np.ones(len(c))],3,axis=0).astype('f').ravel())
        me.materials.append(mat);o=obj(me)
        cam.location=(0,-65*cos(a),65*sin(a));cam.rotation_euler=(pi/2-a,0,0)
        cam.data.ortho_scale=max(width,height)

        sc.cycles.samples=10 if 'final' in args else 3
        sc.render.resolution_x=round(px*width);sc.render.resolution_y=round(px*height)
        sc.render.filepath=str(PIC/(file+'.png'))
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(me)

    if 'blend' in args:
        def conv(p):return (p[0],-p[2],p[1])
        offset=0
        for name,rec in json.loads((ROOT/'joints.json').read_text()).items():
            group=bpy.data.collections.new('mt_'+name);sc.collection.children.link(group)
            base=bpy.data.objects.new(name,None);base.empty_display_size=.21;group.objects.link(base)
            pos=np.vstack([t.reshape(-1,3) for k,n,t,c in checked[name] if k!='all'])
            offset-=pos[:,0].min();base.location=(offset,0,0);offset+=pos[:,0].max()+.75
            nodes={}
            for k,info in rec['parts'].items():
                if k=='all':continue
                p=np.array(info['origin'])
                tt,cc=zip(*[(t,c) for k2,n,t,c in checked[name] if k2==k])
                t=np.concatenate(tt).reshape(-1,3)-p;c=np.concatenate(cc)
                mesh=bpy.data.meshes.new(name+'_'+k)
                verts,ix=np.unique(t.round(7),return_inverse=True,axis=0)
                mesh.from_pydata((verts[:,[0,2,1]]*[1,-1,1]).tolist(),[],ix.reshape(-1,3).tolist())
                for label,col in [('glass',np.repeat(np.where(np.isclose(c[:,3:],.021),.17,1),3,axis=1)),('pigment',c[:,:3]),('glow',c[:,:3]*c[:,3:])]:
                    attr=mesh.color_attributes.new(name=label,type='FLOAT_COLOR',domain='CORNER')
                    attr.data.foreach_set('color',np.repeat(np.c_[col,np.ones(len(c))],3,axis=0).astype('f').ravel())
                mesh.color_attributes.active_color=mesh.color_attributes['pigment']
                mesh.materials.append(mat)
                o=nodes[k]=bpy.data.objects.new('mt_'+name+'_'+k,mesh);group.objects.link(o)
                par=parent_of(k,rec['parts'])
                o.parent=nodes[par] if par else base
                o.location=conv(p-np.array(rec['parts'][par]['origin']) if par else p)
            for k in ('seat','grip'):
                marker=bpy.data.objects.new(name+'_'+k,None);marker.empty_display_size=.095;group.objects.link(marker)
                marker.parent=nodes['body'];marker.location=conv(np.array(rec[k])-rec['parts']['body']['origin'])
        bg.inputs[0].default_value=(.62,.77,1,1);bg.inputs[1].default_value=.52
        key.energy=3.15;rim.energy=3.3;fill.energy=.83
        ground.inputs[0].default_value=(.115,.161,.232,1)
        cam.data.ortho_scale=offset+.5;cam.location=((offset-.75)*.5,-37,12);cam.rotation_euler=(Vector(((offset-.75)*.5,0,1.62))-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.resolution_x=7970;sc.render.resolution_y=784;sc.cycles.samples=10
        for area in bpy.context.screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.overlay.show_overlays=False
                area.spaces.active.region_3d.view_perspective='CAMERA'
                area.spaces.active.shading.color_type='VERTEX'
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Mounts.blend'),compress=True)
        for group in sc.collection.children:group.hide_render=True
    for mode in args:
        if mode=='lineup':snap(mode,list(DATA),mode,153 if 'final' in args else 50)
        if mode in ['front','back','night','far','pose']:
            if 'final' in args and mode!='far':
                for name in DATA:snap(mode,[name],name+'_'+mode,1050 if name in FLY else 1250)
            else:
                for j,group in enumerate([GROUND,FLY]):
                    names=[n for n in DATA if n in group]
                    if names:snap(mode,names,mode+str(j),552 if 'final' in args else 363)


def parent_of(key,parts):
    if key in ('body','all'):return None
    if key=='head' and 'neck' in parts:return 'neck'
    if key=='tail_b':return 'tail_a'
    if key.startswith(('wing','leg')) and key.endswith(('_b','_c')):
        return key[:-1]+('a' if key[-1]=='b' else 'b')
    return 'body'
def notes(data):
    def vec(v):return '('+', '.join(('%0.3f'%x).rstrip('0').rstrip('.') for x in v)+')'
    rows=['# Ten mounts','',
    'Assemble `game/models/mt_NAME_PART.glb` from `joints.json` in metres, +Y up, +Z forward, left at +X. The origins, seat and centre of the handgrip are absolute in the rest pose. Subtract the parent origin for a child’s local offset. Hands sit 0.137 m either side of grip. The seats are under 0.60 m wide. The ray and whirler hover.','',
    '|Mount|Source|Build|W × H × L (m)|Mesh / det / far|Seat|Grip|','|---|---|---|---|---|---|---|']
    for name,rec in data.items():
        p=np.vstack([t.reshape(-1,3) for key,node,t,c in checked[name] if key!='all'])
        rows.append('|'+ '|'.join([name,rec['source'],rec['build'],' × '.join('%.2f'%x for x in np.ptp(p,axis=0)),' / '.join(map(str,rec['triangles'])),vec(rec['seat']),vec(rec['grip'])])+'|')
    rows+=['','### Suggested motion','',
    '- Parent the neck to the body and the head to the neck. The ray’s head attaches directly to its body. Pitch around X ±6° and turn around Y ±9° at 0.8 Hz. Sway tail_a then tail_b around Y ±12° with a quarter-cycle delay. Bob the body by 0.04 m and roll ±3° around Z at stride frequency.',
    '- Ground legs swing about X at 1.7 Hz, diagonal pairs together. Use ±32° at the hip and up to 45° at the knee. On flyers, tuck the single legs 32° about X. Flap the left wing +30° about Z, right −30°, at 0.9 Hz. Follow with ±9° elbow and ∓18° wrist bends. Chain a → b → c from the body.',
    '- Parent all spinners to the body. Strider spin_a turns +130°/s on X. Whirler spin_a and spin_b turn +840 and −840°/s on Y, spin_c +1220°/s on Z.','',
    '### Files and checks','',
    'Use mesh and optional det together near the camera. Swap the whole assembly for all at distance. No collision. The mounted 1.8 m scale figure appears only in the lineup. In Blender, run `-b --factory-startup --python-exit-code 1 --python tools/mounts.py -- export blend final lineup front back pose night far`. The blend contains the assembled rigid parts with local pivots.',
    '',
    'The shared kit was absent. This build uses the companion vertex-colour format, baked occlusion and TEXCOORD_1.y for emission. The strider’s glass uses alpha blending. Check it and the moth’s warm point light in Godot. The rigid cloth and feathers overlap at extreme bends. The far meshes simplify ornament and wing patterns.']
    (ROOT/'NOTES.md').write_text('\n'.join(rows)+'\n',encoding='utf8')


GROUND=['stag','strider','kilncat','ram','roothound'];FLY=['drake','moth','heron','ray','whirler']
def assemble(name,far=False,pose=False,line=False):
    meta,ps,anchors,lamps,k,d=DATA[name]
    ts=[];cs=[];moves={}
    for key,pair in ps.items():
        if (key=='all')!=far:continue
        if name in checked:
            tt,cc=zip(*[(t,c) for key2,node,t,c in checked[name] if key2==key]);t=np.concatenate(tt)*1000;c=np.concatenate(cc)
        else:t,c=unpack(pair[0]+pair[1])
        if pose:
            p=anchors[key];R=np.eye(3);parent='body'
            if key.startswith('leg_'):
                s=(1 if 'l' in key[3:] else -1)*(-1 if 'b' in key[4:5] else 1)
                if key.endswith('_b'):
                    parent=key[:-1]+'a'
                    if name=='strider':R=rot(22 if s==1 else 34)
                    elif key[4]=='b':R=rot(17 if s==1 else 36)
                    else:R=rot(-45 if s==1 else 12)
                else:R=rot(s*(34 if name=="strider" else 45 if s==-1 else 31) if name in GROUND else 32)
            if key.startswith('wing_'):
                s=1 if key[5]=='l' else -1
                if key.endswith('a'):R=rot(0,0,s*30)
                else:parent=key[:-1]+('a' if key[-1]=='b' else 'b');R=rot(0,0,s*(9 if key[-1]=='b' else -18))
            if key.startswith('tail'):R=rot(7,12);parent='tail_a' if key.endswith('b') else 'body'
            if key in ('neck','head'):R=rot(-6 if key=='neck' else 9,8);parent='neck' if key=='head' else 'body'
            if key.startswith('spin'):R=rot(*[43 if q==AXES[name][key][0] else 0 for q in 'xyz'])
            B,d0=moves.get(parent,(np.eye(3),np.zeros(3)))
            B,d0=moves[key]=(B@R,B@(p-R@p)+d0)
            t=t@B.T+d0
        ts.append(t);cs.append(c)
    if line:
        t,c=rider(name);ts.append(t);cs.append(c)
    return np.concatenate(ts)*.001,np.concatenate(cs)

if __name__=='__main__':
    for name in GROUND+FLY:
        if name not in globals() or (set(args)&set(GROUND+FLY) and name not in args):continue
        globals()[name]()
        if 'distance' in globals():distance()
        for g in parts['all']:
            for i,(t,c,e) in enumerate(g):
                ok=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)>.01
                g[i]=(t[ok],c,e)
        if 'audit' in args:audit()
        pts=np.vstack([t.reshape(-1,3) for key,pair in parts.items() if key!='all' for group in pair for t,c,e in group])
        sums=np.sum([[sum(len(p) for p,c,e in g) for g in pair] for key,pair in parts.items() if key!='all'],axis=0)
        print(name,sums,'mm',np.round(np.ptp(pts,axis=0)),'bottom',pts[:,1].min(),'far',sum(len(t) for t,c,e in parts.get('all',[[]])[0]),flush=True)
        DATA[name]=(meta,parts,piv,lights,.001,np.zeros(3))
    if 'export' in args:build()
    if set(args)&set('front back pose night far lineup blend'.split()):review()

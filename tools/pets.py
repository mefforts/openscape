"""The followers. Blender -b --factory-startup --python-exit-code 1 --python pets.py
Pass -- proof, back, night, far, lineup or gallery after the filename for pictures.
Local geometry is authored in mm, right handed Y up. No external runtime files.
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
def legs(x,h,w,c,d,z=0,back=None,trim=gold,shoe=False):
    for u,f in ([(z,'' )] if back==None else [(z,'f'),(back,'b')]):
        for s in S:
            part('leg_'+f+side(s),(s*x,h,u))
            with flip(s),at((x,0,u),(0,9,0)):
                lat([(0,.84*w,w,4,w*.22),(w*.33,w,1.18*w,4,w*.2),(.94*w,w*.8,w*.85,4,w*.13),(w*1.24,.61*w,.61*w,3,0),(h*.88,w*.87),(h+w*.25,w*.57)],[ink,d,d,c,c],7)
                lat([(w*.89,w*.83,w*.9,4,w*.12),(w*1.1,w*.8,w*.82,4,w*.11)],trim,7)
                if shoe:
                    with detail():gem((5,w*.67,w*1.24),(10,11,5),gold)
def arms(x,y,w,c,d,z=0,pose=0):
    for s in S:
        part('arm_'+side(s),(s*x,y,z))
        with flip(s),at((x,y,z),(pose if s<0 else -6,0,14)):
            lat([(-2*w,.68*w),(-1.25*w,w),(-w,w*1.04),(-w*.4,w*.84),(w*.29,w*.9),(w*.66,w*.47)],[c,gold,c,c,c],7)
            ball((0,-2*w,3),(w*.85,w,w*.89),d,7)
            gem((-w*.49,-1.77*w,.56*w),.45*w,d)

def twig():
    start('twig','two',550,'Felling')
    legs(65,147,44,wood,cedar,trim=pine)
    part('body',(0,138,0))
    lat([(91,103,89),(108,147,115),(166,112,99),(234,105,95)],[wood,cedar,wood])
    lat([(155,124,109),(181,146,123),(213,135,116)],[pine,jade],12)
    leaf((-91,181,81),(-189,121,133),29,pine,jade)
    bell((0,156,120),28)
    part('head',(0,195,0))
    lat([(191,106,94),(211,147,120),(282,159,135),(379,146,126),(397,135,119),(400,116,101)],[wood,cedar,cedar,wood,honey],12)
    for i in range(12):
        with at(r=(0,30*i,0),k=(1,1,.86)):
            a=244+(i*59)%84
            if 2<=i<=10:
                plate([(-25,386),(-31,a),(2,a-25),(29,a+4),(34,382)],144,18,[tan,wood,cedar][i%3],wood)
            with detail():
                tip((0,389,143),(9,338-i%3*13,151),7,wood,4)
                tip((13,213,145),(-2,241+i%4*11,157),6,wood,4)
    for s in S:
        with flip(s):
            eye((66,293,121),22,33,22)
            oval((102,257,102),(18,9,9),fire,r=(0,42,0))
            rod((41,344,123),(83,350+s*8,107),7,wood,5)
    plate([(-41,260),(-17,236),(15,238),(49,266),(6,250)],137,7,ink)
    with detail():
        tip((19,244,142),(48,266,141),4,bone,4)
        for r in (44,79):hoop((0,401,0),(r,r*.84,0),3,cedar,12,3,r=(90,0,0))
    with at((0,285,-132),(0,180,0)):
        oval(O,(41,51,14),wood,9)
        oval((0,0,10),(28,40,10),tan,9)
        tip((3,-13,14),(-27,19,49),16,wood)
        leaf((-25,15,46),(-95,52,55),19,pine,fern,False)
    tube([(-38,385,-9,18),(-33,441,-2,12),(-7,470,0,7)],wood)
    leaf((-19,457,0),(136,542,12),50,fern,lime)
    gem((26,480,26),(12,19,9),lemon,1)
    for s in S:
        part('arm_'+side(s),(s*113,157,0))
        with flip(s),at((113,157,0),(0,0,24 if s==1 else 122)):
            tube([(0,0,0,26),(15,-55,12,22),(17,-94,33,26),(12,-117,34,10)],[wood,cedar,tan])
            tip((17,-75,27),(47,-96,31),15,wood)
            tip((14,-71,24),(-12,-87,62),16,cedar)
            if s<0:leaf((6,-99,40),(-25,-147,39),15,jade,fern,False)
def geode():
    start('geode','hop',450,'Delving')
    part('body',O)
    lat([(0,105,102),(35,164,147),(121,215,181),(173,208,181),(185,182,153),(159,145,126),(152,83,79)],[ink,iron,soot,ash,lilac,violet],11)
    for i in range(11):
        a=i*360/11
        with at(r=(0,a,0),k=(1,1,.855)):
            h=110+i*31%47
            plate([(-47,113),(-39,60),(12,43),(52,108),(28,h)],182,24,[soot,iron,coal][i%3],ash)
            if i%3==0:gem((0,112,195),(13,24,11),lilac,.65)
    for i in range(9):
        with at(r=(0,i*40,0)):
            lat([(138,25,25,0,123),(193,32,32,0,131),(215+i%3*16,0,0,0,147)],[violet,lilac],5,.38)
    ball((0,198,30),(122,85,102),grape,9,.12)
    for s in S:
        with flip(s):
            eye((49,226,121),18,25,17,lemon, butter,.95)
            tip((124,159,39),(169,271,61),34,violet,5,.45)
    part('head',(0,170,-144))
    with at((0,170,-144),(-21,0,0)),at((0,-170,144)):
        lat([(171,120,99),(164,169,143),(182,210,174),(195,209,173),(236,200,167),(306,161,143),(358,90,81),(366,53,51)],[grape,lilac,violet,iron,soot,iron,ash],11)
        for i in range(9):
            with at(r=(0,i*40,0)):
                tip((0,197,131),(0,122+i%2*26,146),31,lilac,5,.39)
                if i%2==0:
                    tube([(0,238,161,8),(-23,277,151,6),(7,299,140,4),(0,343,93,1)],violet,4,.63)
                    gem((0,233,166),(19,26,9),lilac,.45)
                else:gem((0,263,156),(36,50,24),iron)
        for x,h in [(-54,413),(0,450),(58,410)]:
            lat([(340,23,24,x,0),(h-27,30,29,x*1.28,1),(h,0,0,x*1.5,4)],[grape,lilac],5,.35)
        with detail():
            for i in range(11):
                with at(r=(0,360*i/11,0),k=(1,1,.84)):
                    gem((0,195,207),(14,21+i%3*7,8),lilac,.6)
    part('tail',(0,93,-140))
    tube([(0,93,-122,32),(23,86,-225,22),(83,111,-251,13)],soot)
    gem((95,119,-257),(37,48,41),lilac,.52,6)
def bucketfish():
    start('bucketfish','two',600,'Angling')
    legs(71,136,38,red,fire,trim=honey)
    part('body',(0,124,0))
    lat([(94,116),(114,131),(317,172),(332,167),(332,148),(309,144)],[wood,cedar,tan,honey,lake],12)
    for i in range(12):
        with at(r=(0,i*30,0)):
            rod((0,114,131),(0,319,172),3,wood,4)
            with detail():
                tip((13,149,136),(18,256,156),4,tan,4)
                gem((0,285,171),7,honey)
    for y,r in [(128,139),(282,169)]:
        lat([(y-17,r-5),(y-13,r),(y+12,r+4),(y+17,r+1)],[steel,iron,steel],12)
    tube([(176*cos(i*pi/12),298-143*sin(i*pi/12),-176*sin(i*pi/12),7) for i in range(13)],brass,5)
    rod((-61,160,-172),(61,160,-172),16,pine,8)
    with detail():
        hoop((0,216,154),30,5,gold)
        plate([(-22,218),(1,233),(22,218),(1,205)],159,6,honey)
        tip((24,217,162),(39,217,162),13,gold,4)
    part('head',(0,309,0))
    with at((0,305,0),(-9,0,-7)):
        lat([(-30,101,110),(42,143,142),(122,139,141),(186,97,102),(204,48,62)],[red,fire,fire,blush],12)
        for i in range(3):
            plate([(-25,191),(-35-i*8,259-i*18),(27,225),(33,178)],-13-i*33,34,red,honey)
        with at((0,60,-88),(0,26,0)):
            plate([(-17,-19),(-109,64),(-30,103),(19,47)],-84,37,red,fire)
            plate([(-16,39),(-59,159),(38,141),(34,39)],-87,37,fire,honey)
        for s in S:
            with flip(s):
                with at((89,116,103),(0,39,0)):
                    oval(O,(42,47,15),bone)
                    eye((-5,1,11),23,28,c=navy)
                    rod((-23,42,8),(29,53,3),8,wine)
                with detail():
                    for j in range(3):oval((140,84-j*9,26-j*26),(10,18,7),honey,7,r=(0,90,-12))
        oval((0,73,141),(53,21,21),wine)
        oval((1,64,151),(41,14,17),honey)
        oval((0,87,155),(52,15,18),honey)
        gem((0,10,141),(27,28,14),lemon,.78)
    for s in S:
        part('arm_'+side(s),(s*127,367,0))
        with flip(s),at((132,367,1),(0,0,30+s*24)):
            plate([(0,18),(75,-8),(99,-61),(78,-119),(22,-70),(-23,-11)],0,51,fire,red)
            with detail():
                for i in range(3):tip((11,-13,27),(79,-49-23*i,26),4,honey,4)
def mouse():
    start('saddlemouse','four',500,'Riding')
    fur='938299';pelt='d4aeaa'
    legs(81,145,40,fur,peach,132,-136,wood)
    part('body',(0,180,-34))
    ball((0,175,-48),(154,129,234),fur,12,m=6)
    with at((0,235,-57)):
        lat([(-85,157,114),(-61,160,117),(43,135,124),(62,103,95)],[gold,wine,red],10)
        lat([(45,106,122),(67,124,139),(89,87,115),(96,67,88)],[bronze,cedar,wood],10)
        ball((0,93,-110),(112,54,46),wood,9)
        rod((0,63,87),(0,108,97),19,bronze);ball((0,110,103),(34,17,24),gold)
        for s in S:
            with flip(s):
                box((151,-29,-1),(14,104,30),wood,4,(0,0,9))
                hoop((159,-103,-1),32,6,gold,8,4,r=(0,90,0))
                gem((145,11,0),17,gold)
    part('head',(0,207,111))
    with at((0,241,197)):
        ball((0,4,0),(141,125,146),fur,12,m=6)
        ball((0,-28,98),(98,68,98),pelt,10)
        for s in S:
            with flip(s):
                with at((122,135,-36),(0,24,-13)):
                    ball(O,(109,114,51),fur,12)
                    oval((0,1,39),(81,88,19),pink,12)
                    oval((0,-13,51),(56,65,9),blush)
                eye((77,21,121),20,29,28)
                rod((51,48,129),(96,71,89),9,coal)
                tube([(0,98,84,10),(101,80,63,10),(136,3,28,10),(92,-65,86,10),(59,-56,171,10)],wood)
                hoop((137,-11,38),25,5,gold,8,4,r=(0,76,0))
                tube([(132,-7,46,6),(171,-54,-105,6),(118,52,-227,5)],wood,5)
                with detail():
                    for j in range(2):tip((54,-21-19*j,177),(166,-7-48*j,181),3,bone,4)
        with detail():
            with at((178,83,14),(0,16,0)):
                hoop(O,24,5,gold,9,4)
                gem((0,-27,7),(11,18,9),mint,.9)
            for s in S:
                with flip(s):
                    for j in range(3):gem((105+j*15,143+j%2*11,21-j*6),(7,10,9),peach)
        ball((0,-13,186),(32,24,24),wine)
        gem((0,90,103),(18,30,10),mint,1)
    part('tail',(0,161,-238))
    tube([(0,160,-239,23),(20,114,-324,18),(98,63,-361,15),(197,51,-325,14),(263,84,-247,13),(276,145,-219,11),(254,177,-218,10),(222,175,-226,9),(211,153,-234,8),(225,140,-237,4)],blush,7)
def boot():
    start('boot','hop',550,'Wayfaring')
    part('body',O)
    lat([(0,117,190,0,33),(28,140,221,0,40),(58,139,221,0,40),(71,130,210,0,40),(127,135,202,0,42),(161,121,176,0,35),(175,91,141,0,23)],[ink,coal,tan,wood,cedar,wood],12)
    lat([(99,126,130,0,-48),(211,116,128,0,-49),(304,141,148,0,-68),(329,125,130,0,-71)],[wood,wood,cedar],12)
    lat([(263,139,150,0,-63),(280,156,159,0,-64),(333,153,160,0,-69),(348,144,149,0,-67),(346,127,128,0,-66)],[brass,tan,honey,bronze],12)
    ball((0,111,166),(121,59,98),cedar,10)
    for s in S:
        with flip(s):
            for i in range(3):
                y=172+i*44;z=141-i*22
                ball((65,y,z-14),(15,15,13),gold,6,m=3)
                rod((60,y,z),(-59,y+31,z-15),7,bone,5)
            with detail():
                box((118,179,-70),(14,69,67),tan,5,(15,0,0))
                for j in range(3):rod((126,152+j*19,-59),(126,159+j*19,-40),3,bone,4)
    hoop((0,344,-216),(34,53,0),10,wood,9)
    with detail():
        for i in (-1,0,1):
            rod((i*34-10,153,239-abs(i)*6),(i*34+5,163,221-abs(i)*6),4,wood,4)
        for i in range(-3,4):
            with at((0,0,-62),(0,22*i,0)):box((0,309,155),(23,6,6),bone)
        hoop((-81,285,96),28,6,gold,9,4,r=(8,-10,0))
    part('head',(0,316,9))
    tube([(0,301,-15,84),(0,365,30,80),(0,404,100,67)],jade,10)
    ball((0,412,109),(105,64,81),jade,10)
    smile(0,400,190,24)
    for s in S:
        with flip(s):
            tube([(45,422,131,23),(73,496,144,17),(105,548,158,15)],pine)
            ball((105,548,158),36,mint,8,.24)
            eye((105,547,190),17,23)
            oval((60,407,174),(14,8,7),pink,r=(0,25,0))
    part('tail',(0,346,-105))
    with at((0,402,-125),(0,32,0)):
        ball(O,(127,125,104),pine,12,m=6)
        for s in S:
            with at(k=(1,1,s)):
                tube([(cos(i*.56)*r,sin(i*.56)*r,108-r*.38,11) for i,r in enumerate(np.linspace(9,112,21))],honey,5)
        gem((0,0,-111),19,lemon,1)

DATA={}
def lin(c):
    s=np.array(list(bytes.fromhex(c)))/255
    return np.where(s<.04045,s/12.92,((s+.055)/1.055)**2.4)
def unpack(items):
    t=np.concatenate([p for p,c,e in items])
    co=np.repeat(np.array([[*lin(c),e] for p,c,e in items]),[len(p) for p,c,e in items],axis=0)
    return t,co
def finish():
    global lev,tag
    pts=np.vstack([t.reshape(-1,3) for pair in parts.values() for group in pair for t,c,e in group])
    build,h,where=meta
    size=np.ptp(pts,axis=0)
    scale=h/(size[0 if who=='kite' else 1]*1000)
    offset=np.array([0,-pts[:,1].min() if build!='air' else 0,0])
    sums=np.sum([[sum(len(p) for p,c,e in g) for g in pair] for pair in parts.values()],axis=0)
    print(who,sums,'mm',np.round(size*scale*1000),'bottom',pts[:,1].min(),flush=True)
    distance()
    print('  far',sum(len(t) for t,c,e in parts['all'][0]),flush=True)
    if who=='kite':
        for key,pair in parts.items():
            piv[key]=rot(34)@piv[key]
            for g in pair:
                for t,c,e in g:t[:]=t@rot(34).T
    DATA[who]=(meta,parts,piv,lights,scale,offset)
def assemble(name,far=False,mid=False):
    if name in checked:
        tt,cc=zip(*[(t,c) for key,node,t,c in checked[name] if (key=='all')==far and (not mid or node=='mesh')])
        return np.concatenate(tt),np.concatenate(cc)
    meta,ps,_,_,k,d=DATA[name]
    t,c=unpack([a for tag,pair in ps.items() if (tag=='all')==far for g in pair[:1 if mid else 2] for a in g])
    return (t+d)*k,c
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
    bs.inputs['Emission Strength'].default_value=1.8
    bs.inputs['Roughness'].default_value=.69
    bs.inputs['Specular IOR Level'].default_value=.24
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    def snap(mode):
        night=mode in ('night','dusk')
        line=mode in ('lineup','dusk','horizon')
        gallery=mode.startswith('pair')
        far=mode in ('far','horizon')
        back=mode=='back'
        bg.inputs[0].default_value=(.078,.116,.285,1) if night else (.62,.77,1,1)
        bg.inputs[1].default_value=.62 if night else .56
        key.energy=.8 if night else 3.35;rim.energy=1.82 if night else 3.6;fill.energy=.21 if night else .72
        key.color=(.42,.61,1) if night else (1,.83,.68)
        ground.inputs[0].default_value=(.042,.063,.126,1) if night else (.126,.19,.273,1)
        names=list(DATA)
        if gallery:
            names=names[int(mode[4:])*5:int(mode[4:])*5+5]
            names=[n for n in names for j in (1,2)]
        cols=20 if line else 2 if gallery else min(5,len(names))
        rows=math.ceil(len(names)/cols)
        a=radians(6 if line else 12)
        width=16.8 if line else cols*1.31
        height=2.16 if line else rows*1.14
        batch=[];colors=[]
        for i,name in enumerate(names):
            t,c=assemble(name,far,'mid' in args)
            isback=back or (gallery and i%2)
            yaw=142 if isback else -18 if line else -6 if gallery else 0
            if name in ('foxlamp','saddlemouse','goatlet','diggerpup') and not isback and line:yaw=-27
            t=t@rot(0,yaw).T
            u=t.reshape(-1,3)
            if line:
                t+=[(i-9)*.795+(.045 if name=='spyowl' else 0), .94 if DATA[name][0][0]=='air' else 0,0]
                t[:,:,1]-=.94
            else:
                dx=np.ptp(u[:,0]);dy=np.ptp(u[:,1]*cos(a)-u[:,2]*sin(a))
                f=min(1.17/dx,.953/dy)
                t*=f
                t[:,:,0]+=(i%cols-(cols-1)*.5)*1.31-(u[:,0].max()+u[:,0].min())/2
                t[:,:,1]-=u[:,1].min()
                if DATA[name][0][0]=='air':t[:,:,1]+=.09
                screen=u[:,1]*cos(a)-u[:,2]*sin(a)
                t[:,:,2]+=((max(screen)+min(screen))*.5+(i//cols-(rows-1)*.5)*1.14)/sin(a)
            batch.append(t);colors.append(c)
        if line:
            global parts,tag
            parts={'post':[[],[]]};tag='post'
            box((-7.96,.9,0),(.12,1.8,.12),bone)
            for j in range(1,10):box((-7.96,j*.2-.015,0),(.23 if j in (3,6,9) else .137,.03,.134),gold if j%3==0 else wood)
            t,c=unpack(parts[tag][0]);batch.append(t-[0,.94,0]);colors.append(c)
        g.location.z=-.941 if line else -.001
        t=np.concatenate(batch).reshape(-1,3);c=np.concatenate(colors)
        me=bpy.data.meshes.new(mode)
        me.from_pydata((t[:,[0,2,1]]*[1,-1,1]).tolist(),[],np.arange(len(t)).reshape(-1,3).tolist())
        for label,col in [('pigment',c[:,:3]),('glow',c[:,:3]*c[:,3:])]:
            attr=me.color_attributes.new(name=label,type='FLOAT_COLOR',domain='POINT')
            attr.data.foreach_set('color',np.repeat(np.c_[col,np.ones(len(c))],3,axis=0).astype('f').ravel())
        me.materials.append(mat);o=obj(me)
        cam.location=(0,-65*cos(a),65*sin(a));cam.rotation_euler=(pi/2-a,0,0)
        cam.data.ortho_scale=max(width,height)
        px=(332 if line else 444 if gallery else 298 if 'final' in args else 232)
        sc.cycles.samples=8 if 'final' in args else 3
        sc.render.resolution_x=round(px*width);sc.render.resolution_y=round(px*height)
        sc.render.filepath=str(PIC/(mode+'.png'))
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(me)
    if 'blend' in args:
        # Save the assembled rest poses with the same pivot-local geometry as the GLBs.
        data=json.loads((ROOT/'joints.json').read_text())
        bg.inputs[0].default_value=(.62,.77,1,1);bg.inputs[1].default_value=.56
        key.energy=3.35;rim.energy=3.6;fill.energy=.72
        ground.inputs[0].default_value=(.126,.19,.273,1)
        cam.data.ortho_scale=17.9
        cam.location=(0,-14,3.4);cam.rotation_euler=(Vector((0,0,.58))-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.resolution_x=4800;sc.render.resolution_y=600
        sc.cycles.samples=12
        def convert(v):return (v[0],-v[2],v[1])
        for i,(name,entry) in enumerate(data.items()):
            group=bpy.data.collections.new('pt_'+name);sc.collection.children.link(group)
            root=bpy.data.objects.new('pt_'+name,None);group.objects.link(root)
            root.empty_display_size=.05
            root.location=((i-9.5)*.86,0,.89 if entry['build']=='air' else 0)
            for keyname,info in entry['parts'].items():
                if keyname=='all':continue
                pivot=np.array(info['origin'])
                tt,cc=zip(*[(t,c) for key2,node,t,c in checked[name] if key2==keyname])
                t=np.concatenate(tt).reshape(-1,3)-pivot
                c=np.concatenate(cc)
                me=bpy.data.meshes.new(name+'_'+keyname)
                verts,ix=np.unique(t.round(7),return_inverse=True,axis=0)
                me.from_pydata((verts[:,[0,2,1]]*[1,-1,1]).tolist(),[],ix.reshape(-1,3).tolist())
                for label,col in [('pigment',c[:,:3]),('glow',c[:,:3]*c[:,3:])]:
                    attribute=me.color_attributes.new(name=label,type='FLOAT_COLOR',domain='CORNER')
                    attribute.data.foreach_set('color',np.repeat(np.c_[col,np.ones(len(c))],3,axis=0).astype('f').ravel())
                me.materials.append(mat)
                o=bpy.data.objects.new('pt_'+name+'_'+keyname,me);group.objects.link(o)
                o.parent=root;o.location=convert(pivot)
                if 'warm' in info:
                    lamp=bpy.data.lights.new('warm','POINT');lamp.color=(1,.49,.18)
                    lamp.energy=1.3;lamp.shadow_soft_size=.12;lamp.use_shadow=False
                    lamp_obj=bpy.data.objects.new('warm',lamp);group.objects.link(lamp_obj)
                    lamp_obj.parent=o;lamp_obj.location=convert(info['warm'])
        for area in bpy.context.screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.overlay.show_overlays=False
                area.spaces.active.region_3d.view_perspective='CAMERA'
                area.spaces.active.shading.color_type='VERTEX'
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Companions.blend'),compress=True)
        for group in sc.collection.children:group.hide_render=True
    for mode in args:
        if mode in ('proof','back','far','lineup','night','dusk','horizon'):snap(mode)
        if mode=='gallery':
            for i in range(4):snap('pair'+str(i))

def goatlet():
    start('goatlet','four',600,'Clambering')
    fleece='f6e6c7';shade='deac73'
    legs(84,170,48,shade,iron,124,-135,steel)
    for k in list(piv):
        partname=k
        def piton(k):
            global tag
            tag=k
            with at(piv[k]*[1,0,1]):
                tip((0,32,34),(0,3,98),23,silver,4)
                with detail():hoop((48 if k.endswith('l') else -48,47,11),16,5,brass,7,3,r=(0,90,0))
        piton(k)
    part('body',(0,227,0))
    box((0,226,-27),(310,240,408),fleece,63)
    box((0,291,-43),(326,157,192),red,33)
    for s in S:
        with flip(s):
            for i in range(3):tip((125,188,72-i*106),(156,114,-i*106),42,fleece,5)
            box((159,244,-33),(21,120,36),bronze)
            gem((172,231,-33),(9,20,20),gold)
    for j in range(4):
        hoop((0,363+25*j,-55),(115,102,0),16,tan if j%2==0 else honey,12,5,r=(90,0,0))
    for s in S:box((s*114,403,-55),(41,118,29),pine,6)
    part('head',(0,271,126))
    with at((0,337,177)):
        box(O,(281,226,228),fleece,55)
        box((0,-51,97),(158,104,99),shade,31)
        for s in S:
            with flip(s):
                tube([(71,76,0,45),(88,150,-21,35),(103,211,-72,23),(90,267,-154,0)],[bronze,wood,ink],7)
                rod((90,159,-28),(96,176,-40),37,gold,7,w2=33)
                plate([(101,57),(218,51),(191,-9),(158,-28),(110,1)],5,51,shade,fleece)
                eye((78,1,112),22,29,9,c=lake)
                oval((33,-39,147),(10,6,5),wood,6)
                rod((44,41,117),(95,57,105),10,wood,5)
        tip((0,-89,101),(0,-162,109),47,fleece)
        for x in (-34,35):tip((x,78,94),(x-29,27,132),45,fleece)
        smile(0,-64,148,24)
        bell((0,-170,85),31)
        gem((0,-176,117),(13,14,7),lemon,1.2)
    tube([(-115,451,-37,12),(-131,422,-93,12),(-69,357,-180,12),(1,337,-212,11),(90,315,-204,10),(130,277,-178,8)],honey)
    with detail():
        for i in range(8):
            with at((0,402,-56),(0,i*45+23,0)):
                rod((-12,-45,108),(12,-21,115),4,cedar,4)
                rod((-12,6,108),(12,30,115),4,cedar,4)
    part('tail',(0,255,-192))
    tube([(0,255,-185,34),(0,304,-257,52),(0,379,-271,0)],[shade,fleece])
def puffin():
    start('puffin','two',550,'Swimming')
    legs(73,122,51,fire,fire,trim=tan)
    part('body',(0,132,0))
    ball((0,214,-7),(164,161,163),navy,12,m=6)
    ball((0,202,68),(131,140,115),butter,12)
    with at((0,193,0),(-6,0,0)):
        hoop(O,198,52,tan,20,8,r=(90,0,0))
        for i in range(4):
            with at(r=(0,i*90+45,0)):
                rod((-37,0,195),(37,0,195),56,red,8)
                for s in S:rod((s*32,0,195),(s*42,0,195),57,bone,8)
        hoop(O,249,6,bone,24,4,r=(90,0,0))
    tip((0,246,-113),(0,308,-289),75,navy)
    part('head',(0,317,0))
    with at((0,391,12)):
        ball((0,0,-7),(167,143,146),navy,14,m=6)
        lat([(9,174,152),(32,174,152)],wood,14)
        box((0,19,-158),(76,43,16),gold,6)
        box((0,19,-169),(49,24,10),wood)
        for s in S:
            with flip(s):
                ball((62,-7,78),(92,103,66),butter,9)
                with at((74,22,131),(0,19,0)):
                    rod((0,0,-27),(0,0,20),67,brass,12)
                    oval((0,0,22),(60,60,11),lake,12)
                    hoop((0,0,27),56,9,gold,12,4)
                    eye((-5,-1,29),23,33,c=ink)
                    with detail():tip((21,42,35),(45,5,35),12,ice,5,1.02)
                tip((0,97,-30),(46,158,-157),46,navy)
        box((0,20,150),(37,24,26),gold,5)
        tube([(0,-33,112,56),(0,-39,163,52),(0,-57,197,39),(0,-83,224,0)],[honey,fire,red],7)
        gem((0,-23,193),(15,12,9),lemon,1)
    for s in S:
        part('arm_'+side(s),(s*129,306,0))
        with flip(s):
            tube([(120,300,9,39),(181,288,11,50),(239,257,3,39),(293,225,-32,0)],[navy,navy,iron],7)
def kite():
    start('kite','air',800,'Skyfaring')
    part('body',O)
    tube([(0,11,197,0),(0,4,124,96,57),(0,0,12,131,60),(0,-4,-149,36,21),(0,-11,-210,0)],[gold,jade,pine,navy],10)
    for s in S:
        with flip(s):
            tube([(59,0,88,28),(99,0,175,22),(89,23,227,0)],[navy,honey])
            with at((53,48,115),(-43,14,0)):
                eye(O,24,29,c=navy)
            for j in range(3):rod((24,59-j*8,34-34*j),(61,48-8*j,57-33*j),5,bone,4)
            with at((0,0,0),(90,0,0)):
                rod((0,-109,26),(0,145,44),6,brass,5)
    gem((0,65,51),(21,9,32),lemon,1.2)
    for s in S:
        part('wing_'+side(s),(s*86,0,42))
        with flip(s):
            v=np.array([(69,14,149),(210,15,111),(400,88,15),(253,-8,-43),(150,-34,-141),(42,0,-140),(111,16,12),(232,8,23)])
            for a,b,d,c in [(0,1,6,red),(6,1,7,honey),(7,1,2,red),(7,2,3,pine),(6,7,3,jade),(4,6,3,blue),(4,5,6,lake),(0,6,5,navy)]:
                u=v[[a,b,d]];w=u-[0,11,0]
                skin([w,u],c)
            tube([(71,14,145,9),(210,19,111,10),(395,88,15,5)],gold,5)
            tube([(68,6,-43,5),(232,12,23,5),(395,87,16,4)],bone,5)
            with at((187,8,39),(-76,0,0)):
                oval(O,(38,31,14),navy,8)
                oval((0,0,8),(25,17,9),bone,8)
                gem((0,0,14),(14,14,5),fire)
            tip((132,-23,-113),(166,-46,-189),17,honey,4)
    part('tail',(0,-6,-141))
    tube([(0,-3,-128,19,6),(78,-163,-142,22,9),(175,-255,-110,19,8),(173,-347,-102,19,8),(52,-446,-93,18,8),(-35,-516,-122,22,8)],[red,fire,red,fire,red],4)
    for x,y,z,c in [(80,-165,-141,honey),(171,-350,-102,jade),(-33,-513,-122,gold)]:
        with at((x,y,z),(-23,0,0)):
            for s in S:tip((59*s,7,0),(0,0,0),27,c,4)
            gem(O,19,bone)
def parcel():
    start('parcel','two',500,'Carrying')
    legs(69,113,44,wood,bronze,trim=red,shoe=True)
    paper='da9148'
    part('body',(0,112,0))
    box((0,148,0),(328,121,259),wood,24)
    box((0,146,0),(336,76,265),paper,13)
    box((0,149,0),(33,85,270),bone,4)
    part('head',(0,192,0))
    box((0,302,0),(370,252,296),paper,28)
    for s in S:
        with flip(s):
            with at((184,302,0),(0,90,0)):
                plate([(-120,98),(0,-16),(120,98)],0,7,tan,cedar)
                plate([(-121,-95),(0,1),(121,-95)],0,7,tan,wood)
            eye((91,300,147),23,32,tilt=-s*6)
            rod((73,352,148),(111,357+s*9,148),6,bronze)
            oval((116,265,149),(18,8,6),blush)
            with at((0,425,0),(0,23,0)):
                hoop((52,29,0),(54,25,0),10,bone,10,5,r=(0,0,23))
                tube([(0,11,0,13),(47,16,37,12),(103,8,109,8)],bone,4)
    box((0,300,0),(19,263,308),bone,5)
    box((0,385,0),(385,14,307),bone,4)
    gem((0,442,1),(27,22,25),gold)
    with at((0,278,156),(0,0,-11)):
        box(O,(81,80,10),butter,3)
        box((0,0,6),(68,67,6),red)
        star((0,0,11),28,lemon)
        with detail():
            for s in S:
                for j in range(-2,3):
                    box((j*15,s*41,1),(8,6,10),bone)
                    box((s*41,j*15,1),(6,8,10),bone)
    with at((54,300,-155),(0,180,-9)):
        box(O,(124,70,9),bone,5)
        for i in range(3):box((14,14-i*15,6),(46+i*11,7,3),wood)
        gem((-41,0,7),(11,22,5),red)
    with detail():
        for s in S:
            with flip(s):
                for i in range(4):box((47+i*24,122,134),(12,5,5),wood)
    arms(163,211,40,cedar,wood,pose=-25)
def foxlamp():
    start('foxlamp','four',700,'Friendship')
    fur='e95320'
    legs(83,202,45,fur,coal,123,-139,bronze)
    part('body',(0,248,-15))
    ball((0,246,-28),(144,132,231),fur,12,m=6)
    ball((0,230,116),(122,131,87),bone,10)
    lat([(247,135,125,0,109),(286,151,132,0,111),(305,134,113,0,110)],[pine,jade],12)
    bell((0,223,211),36)
    part('head',(0,292,138))
    with at((0,399,179)):
        lat([(-117,62,77),(-66,156,133),(-10,193,157),(81,161,142),(126,89,91),(134,48,53)],[bone,bone,fur,fur,fire],12)
        for s in S:
            with flip(s):
                with at((111,72,-30),(3,21,-12)):
                    plate([(-79,21),(-49,98),(42,240),(86,77),(65,-24)],0,82,fur,coal)
                    plate([(-42,49),(37,192),(62,62),(37,15)],46,19,wine,peach)
                    tip((34,57,59),(45,115,63),23,bone)
                tip((127,-43,38),(232,-4,19),58,bone)
                tip((126,-55,34),(201,-79,21),48,bone)
                with at((84,1,135),(0,25,7)):
                    eye(O,20,34)
                    tip((16,-4,5),(49,29,5),11,ink,4)
                    gem((0,58,-7),(28,12,11),bone)
                oval((119,-37,111),(22,9,8),peach,r=(0,37,0))
        ball((0,-45,135),(72,48,58),bone,9)
        ball((0,-27,184),(29,19,20),coal)
        smile(0,-57,191,23)
    with detail():
        for s in S:
            with flip(s):
                for j in range(3):
                    tip((66+24*j,473-14*j,63+8*j),(67+22*j,415-13*j,30+9*j),17,cedar,4)
    part('tail',(0,239,-204))
    tube([(0,239,-184,52),(113,218,-322,72),(229,273,-362,60),(284,341,-368,48)], [fur,fire,coal],9)
    with at((298,355,-368),(0,0,-21)):
        lat([(-29,47),(0,62),(13,65),(28,91),(84,120),(187,107),(248,67),(263,41),(291,28)],[coal,brass,fire,honey,peach,honey,fire,brass],12,.75)
        for y,w in [(4,68),(27,93),(83,122),(188,110),(248,70),(266,49)]:lat([(y-4,w),(y+4,w)],bronze if y in (4,266) else red,12)
        for i in range(6):
            with at(r=(0,i*60,0)):tube([(0,23,89,4),(0,84,121,4),(0,187,109,4),(0,251,66,4)],brass,4)
        tip((0,283,0),(-28,343,12),25,gold)
        mark((0,129,0))

def spyowl():
    start('spyowl','air',550,'Seeing')
    part('body',O)
    lat([(-204,72,72),(-157,161,139),(-42,219,181),(92,208,168),(174,134,121),(201,64,52)],[bronze,wood,cedar,wood,bronze],14)
    ball((0,-65,84),(159,131,101),bone,10)
    for i in range(3):
        for j in range(3-i):
            x=(j-1+i*.5)*62
            tip((x,-72-i*34,177-i*11-abs(x)*.18),(x,-108-i*34,178-i*14-abs(x)*.2),23,tan,4)
    for s in S:
        with flip(s):
            plate([(31,138),(231,233),(201,100),(142,65)],4,98,wood,bronze)
            tip((143,131,42),(216,196,58),36,honey,4)
            with at((105,56,128),(0,5,0)):
                for a,b,r,c in [(-47,28,111,bronze),(15,41,116,brass),(40,112,96,navy),(62,73,103,brass),(106,141,112,gold),(139,144,94,bronze)]:
                    rod((0,0,a),(0,0,b),r,c,12)
                oval((0,0,146),(86,86,8),lake,14)
                hoop((0,0,152),62,7,ice,12,4,.79)
                oval((-7,0,154),(44,58,9),ink,12)
                with detail():
                    star((-20,28,161),23,butter,.7);gem((18,-28,162),9,sky,.76)
                    for i in range(6):
                        with at(r=(0,0,i*60)):box((0,98,125),(9,30,8),brass)
            tip((72,-141,54),(96,-214,100),40,gold)
    tip((0,0,204),(0,-82,247),48,gold,5)
    for s in S:
        part('wing_'+side(s),(s*183,37,0))
        with flip(s):
            for i in range(3):
                tube([(163,41,-40+i*44,56),(265,56-i*37,-95+i*68,59),(402-i*49,119-i*97,-155+i*61,0)],[wood,tan if i==1 else cedar])
    global tag
    tag='body'
    for i in range(3):
        for j in range(5-i):
            with at(r=(0,180+(j-2+.5*i)*26,0)):
                y=95-i*68;z=170+abs(j-2+.5*i)*8
                with at((0,y,z),(-13+i*14,0,0)):
                    plate([(-45,11),(0,43),(45,11),(32,-19),(0,-55),(-32,-19)],0,23,[wood,tan,cedar][i],bronze)
                    with detail():tip((0,4,13),(0,-36,13),12,honey,4)
    part('tail',(0,-122,-104))
    for s in [-1,0,1]:tip((s*53,-125,-89),(s*117,-313+abs(s)*44,-229),63,wood if s else cedar)
def door():
    start('door','two',600,'Dreaming')
    legs(77,133,46,navy,lake,trim=gold,shoe=True)
    part('body',(0,115,0))
    arch=[(-170,99),(170,99),(170,450),(151,507),(108,559),(55,591),(0,601),(-55,591),(-108,559),(-151,507),(-170,450)]
    plate(arch,-18,112,navy,ocean,b=.06)
    plate([(x*.88,123+(y-100)*.921) for x,y in arch],43,15,'251d61',violet)
    box((0,119,6),(365,48,166),blue,12)
    for x,y,w in [(105,415,27),(61,492,32),(119,301,14),(96,217,24),(0,388,13),(-32,240,20),(76,334,12)]:
        star((x,y,57),w,ice)
    with at((0,355,-78),(0,180,0)):
        oval((0,30,0),(93,93,15),ocean,12)
        hoop((0,30,12),78,9,gold)
        star((0,30,20),59,ice)
        for y in [-154,161]:box((0,y,0),(258,19,15),blue)
    part('head',(-144,340,68))
    with at((-144,0,68),(0,-39,0)),at((144,0,0)):
        face=[(x*.838,141+(y-99)*.855) for x,y in arch]
        plate(face,0,43,blue,navy,b=.06)
        for j in range(-2,3):
            x=j*53
            box((x,295,21),(4,273,4),ocean)
        for y in (192,436):
            box((0,y,27),(269,23,16),ocean,5)
            box((-101,y,39),(98,31,14),brass,4)
            gem((-62,y,49),9,gold)
        oval((0,488,25),(29,29,10),gold)
        gem((0,488,34),(17,24,6),ice,1)
        for s in S:eye((s*56,343,25),22,34,c=ink)
        oval((1,287,28),(13,16,9),navy)
        plate([(-15,257),(0,287),(15,257)],28,9,navy)
        ball((101,265,54),28,gold)
    with detail():
        for i in (-1,1):
            for y in (151,251,465):
                gem((i*149,y,37),(8,8,9),gold)
            for y in (201,516):
                star((i*79,y,-89),18,honey,.68)
    arms(157,258,37,blue,navy,pose=-21)
def flame(p,w,h):
    with at(p,k=(w,h,w)):
        lat([(0,.42),(.24,1),(.55,.74,.74,-.14,0),(.77,.37,.37,.14,0),(1,0,0,.48,0)],[fire,honey,fire,red],8,1.05)
        gem((0,.35,.77),(.51,.35,.31),lemon,1.37)
def candle():
    start('candle','two',550,'Lightbearing')
    wax='ffdf9b'
    legs(57,115,36,brass,bronze,trim=gold)
    part('body',(0,101,0))
    lat([(80,87),(101,125),(139,172),(157,168),(169,121),(269,111)],[bronze,brass,gold,bronze,wax],12)
    hoop((-145,189,-19),62,16,brass,r=(0,-25,0))
    part('head',(0,238,0))
    lat([(210,101),(234,122),(364,126),(393,132),(409,123),(396,89),(379,61)],[wax,wax,butter,butter,wax,honey],14)
    for i in range(12):
        with at(r=(0,30*i,0)):
            y=320+[10,24,-13,22,-46,4,-82,0,7,-18,12,35][i]
            tube([(0,386,112,23),(0,y+12,120,16),(0,y,120,9)],butter,7)
    for s in S:
        with flip(s):
            eye((53,300,113),17,29,24)
            rod((31,336,127),(69,344+s*8,106),7,wood)
            oval((79,266,94),(16,7,11),pink,7,r=(0,38,0))
    for i in (-1,0,1):
        y=161+abs(i)*36
        tube([(i*31,248,104,23),(i*31,221,119,23),(i*29+6,y+13,127,17),(i*29+7,y,126,6)],butter,7)
    smile(0,260,124,23)
    rod((0,371,0),(-6,436,0),10,ink)
    with detail():
        for i in range(9):
            with at(r=(0,40*i,0)):
                gem((0,143,170),(13,12,6),honey)
        with at((0,271,-137),(0,180,0)):
            oval(O,(33,39,30),wine,9)
            gem((0,0,17),(13,26,7),honey)
    flame((-4,412,0),55,140)
    mark((0,471,0))
    arms(111,218,37,wax,bronze,pose=-37)
    part('arm_l',(110,217,0))
    tube([(110,217,0,32),(161,179,40,27),(213,230,92,31)],[wax,honey])
    with at((216,236,97),(-7,0,-16)):
        ball(O,39,bronze)
        rod((0,-65,0),(0,100,0),11,navy)
        ball((0,-65,0),22,red)
        lat([(39,15),(52,55),(67,58),(73,19)],[bronze,gold,brass],8)
        tip((0,64,0),(0,292,0),17,silver,7)
        hoop((0,110,0),(14,29,0),5,silver,8,4)
def forkling():
    start('forkling','air',500,'Mending')
    part('body',O)
    tube([(-92,240,0,29),(-92,1,0,31),(-66,-48,0,31),(0,-71,0,35),(66,-48,0,31),(92,1,0,31),(92,240,0,29)],silver,8)
    for s in S:
        with flip(s):
            lat([(165,32,32,92,0),(202,37,37,92,0),(214,39,39,92,0),(239,34,34,92,0),(250,22,22,92,0)],[lake,gold,blue,ice],8)
            rod((92,48,0),(92,68,0),35,gold,8)
    ball((0,-74,16),(109,74,72),lake,10)
    for s in S:eye((s*43,-64,83),16,26,ang=s*15,c=ice,e=1.1)
    gem((0,-111,91),(14,11,7),gold)
    hoop((0,171,0),183,8,ice,28,5,1.55,r=(68,0,6))
    for s in S:
        part('wing_'+side(s),(s*65,-49,-19))
        with flip(s),at((57,-45,-28),(0,19,6)):
            plate([(0,0),(73,112),(229,204),(311,193),(319,139),(254,32),(156,-12),(41,-24)],0,26,blue,navy)
            plate([(0,-5),(127,1),(212,-52),(202,-111),(147,-140),(70,-119)],-4,28,pine,lake)
            plate([(31,6),(174,99),(278,144),(206,41)],14,9,sky)
            oval((229,114,22),(41,51,9),lake,10,r=(0,0,-35))
            gem((229,114,29),(24,28,7),ice,.58)
            with detail():
                for i in range(4):
                    gem((90+i*29,108+i*16,17),(12,9,5),bone)
                    gem((73+i*33,-75-i*7,15),(11,14,7),sky)
            plate([(23,16),(156,115),(277,160),(197,49)],-14,8,blue)
            oval((229,114,-21),(40,52,9),sky,10,r=(0,0,-35))
            gem((229,114,-32),(25,29,10),lake)
            for i in (0,1,2):gem((77+i*39,-57-11*i,-21),(13,24,6),jade)
            tip((50,-29,14),(158,-118,14),19,jade,5)
    part('tail',(0,-125,0))
    lat([(-250,17),(-235,34),(-191,33),(-177,30),(-111,23)],[gold,lake,gold,brass],8)
    gem((0,-213,28),(14,19,7),ice,1)
def foreman():
    start('foremanling','two',700,'Salvage')
    legs(91,178,62,lake,brass,trim=gold,shoe=True)
    part('body',(0,167,0))
    lat([(131,118,93),(161,153,112),(195,154,124),(271,149,118),(352,172,138),(391,117,102)],[navy,bronze,lake,pine,lake],12)
    lat([(197,161,132),(214,165,132) ],brass,12)
    oval((0,267,119),(58,58,25),brass)
    oval((0,267,137),(44,44,9),bone)
    rod((0,265,146),(22,297,146),5,red,5)
    part('head',(0,365,0))
    lat([(329,140),(345,191),(371,196),(383,166),(457,211),(554,206),(622,167),(664,98),(666,49)],[bronze,brass,gold,brass,brass,brass,tan,bronze],14)
    lat([(655,67),(686,76),(700,57)],[lake,gold],10)
    for s in S:
        with flip(s):
            rod((154,500,0),(230,500,0),78,bronze,10)
            rod((216,500,0),(245,500,0),71,gold,10)
            rod((241,500,0),(250,500,0),52,navy,8)
            with detail():
                for i in (-1,0,1):box((252,500+i*22,0),(6,10,77),brass)
    with at((0,499,169)):
        rod((0,0,-38),(0,0,53),150,bronze,14)
        hoop((0,0,49),134,21,gold,14,5)
        oval((0,0,60),(119,119,16),navy,14)
        for s in S:
            eye((s*49,6,69),21,44,c=ice,e=1.15)
            with detail():
                for j in range(5):
                    with at(r=(0,0,36*j+90*s)):gem((0,136,70),10,bronze)
        with detail():
            for s in S:
                tip((s*72,54,72),(s*23,70,72),10,jade,4)
        for j in range(3):box((21*j-21,-67,72),(10,26,11),lake)
    for s in S:
        part('arm_'+side(s),(s*149,310,0))
        with flip(s),at((149,310,0),(-22-s*18,0,31)):
            lat([(-155,36),(-127,56),(-96,58),(-28,46),(7,58),(31,39)],[bronze,gold,navy,lake,pine],8)
            for j in S:tube([(j*13,-144,0,22),(j*43,-184,0,20),(j*39,-221,0,16),(j*12,-241,0,4)],[brass,steel,silver],5)
    with at((0,511,-193),(0,180,0)):
        oval(O,(103,97,52),bronze,12)
        oval((0,0,29),(89,81,9),navy,10)
        for j in range(-2,3):box((0,24*j,38),(140-12*abs(j),12,12),brass)
    with detail():
        for i in range(10):
            with at(r=(0,36*i,0)):gem((0,359,193),12,bronze)
    part('tail',(0,263,-109))
    rod((0,263,-80),(0,263,-263),23,bronze)
    rod((0,263,-130),(0,263,-170),51,gold)
    for s in S:hoop((s*58,263,-259),55,18,gold,10,5)

def diggerpup():
    start('diggerpup','four',600,'Root delves')
    bark='874331'
    legs(82,160,49,cedar,wood,122,-143,fern)
    part('body',(0,209,-8))
    ball((0,205,-31),(151,127,220),bark,11,m=6)
    for s in S:
        with flip(s):
            for i in range(3):
                x=30+51*i
                tube([(x*.86,261,94,34),(x,313-27*i,-34,39),(x,290-25*i,-147,30),(x*.69,220-19*i,-232,5)],cedar if i%2==0 else tan,5)
            leaf((24,304,-44),(125,364,-148),40,fern,jade)
            leaf((39,304,-55),(109,323,14),32,fern,lime)
    lat([(189,134,111,0,112),(233,155,134,0,109),(249,143,124,0,109)],[pine,jade])
    bell((0,184,229),27)
    part('head',(0,247,123))
    with at((0,303,171)):
        ball(O,(161,129,143),cedar,12,m=6)
        for s in S:
            with flip(s):
                tube([(110,58,-7,48),(164,60,11,54),(193,-30,14,57),(180,-111,46,41),(164,-121,71,16)],bark,7)
                tip((190,1,62),(184,-86,94),18,tan)
                with at((73,5,124),(0,26,0)):
                    oval(O,(45,50,16),wood)
                    eye((0,1,12),20,28)
                    tip((34,46,1),(-19,43,9),13,bone)
                ball((35,-42,147),(58,42,43),honey,8)
                with detail():
                    for i in range(3):gem((39+i*12,-38-i%2*12,189-i*2),4,wood)
        ball((0,-20,184),(40,26,23),ink)
        ball((16,-82,154),(22,34,18),pink)
        with at((-12,93,-14),(5,0,11)):
            lat([(-12,102),(64,122),(69,139),(104,138),(113,129),(114,111)],[red,bronze,fire,tan,wood],12)
            lat([(111,102),(116,111),(120,88) ],bronze,10)
            lat([(20,116),(34,119)],honey,12)
            rod((13,110,0),(29,161,0),26,bone)
            with at((31,157,0),(0,0,-18)):
                lat([(-11,64),(-1,91),(20,84),(53,57),(62,21)],[bone,red,red,blush],10)
                for i in range(5):
                    with at(r=(0,i*72,0)):gem((0,25,78),(14,17,8),lemon,.69)
    with detail():
        for s in S:
            with flip(s):
                for i in range(3):
                    tip((185,301-i*21,236),(192,285-i*21,236),6,honey,4)
        with at((-12,396,157),(5,0,11)):
            for j in range(10):
                with at(r=(0,j*36,0)):gem((0,86,138),(14,13,5),bone)
    part('tail',(0,229,-206))
    tube([(0,229,-202,34),(48,206,-301,29),(119,243,-361,27),(143,330,-358,16),(121,376,-309,8)],wood)
    leaf((140,337,-352),(244,415,-338),40,fern,lime)
    leaf((140,327,-352),(71,410,-308),36,pine,jade)
def firstling():
    start('firstling','two',650,'Kiln')
    clay='c55237';light='ee7848'
    legs(93,173,64,clay,light,trim=tan)
    part('body',(0,153,0))
    lat([(112,100,88),(148,145,122),(222,174,146),(298,155,123),(360,90,81)],[wood,clay,light,clay],12)
    lat([(282,166,141),(328,170,133),(363,132,118)],[pine,jade],12)
    plate([(-127,320),(-104,246),(-64,195),(0,169),(76,207),(113,272),(119,324)],135,46,jade,pine)
    plate([(-86,296),(-53,235),(0,207),(59,240),(83,297)],160,7,pine)
    star((0,259,167),38,mint)
    part('head',(0,358,0))
    with at((-6,478,0),(-4,0,8)):
        lat([(-135,87,77),(-118,147,126),(-58,203,158),(60,192,151,12,3),(113,148,121,31,7),(135,99,82,33,5)],[wood,clay,light,clay,clay],12)
        with at((35,116,9),(0,0,-18)):
            lat([(-18,94),(-6,122),(21,125),(29,110),(28,94),(18,89)],[clay,clay,light,honey,wood],10)
            lat([(18,90),(21,90)],bronze,10)
        for s in S:
            with flip(s):
                hoop((181,-2,9),(46,65,0),20,clay,10,5,r=(0,27,0))
                eye((78,1,145),25 if s==1 else 32,35+s*6,24,c=navy)
                oval((112,-46,127),(24,10,9),red,r=(0,31,0))
        tube([(128,106,63,5),(97,78,107,5),(116,60,116,4),(96,31,137,4)],gold,4,.55)
        oval((0,-54,166),(19,21,12),ink)
        box((0,-39,172),(15,11,8),bone,2)
        with at((0,0,0),(0,180,0)):
            tube([(59,115,85,6),(49,80,136,6),(92,42,139,6),(69,3,150,5),(103,-31,139,4),(101,-86,129,1)],gold,5)
            tube([(70,3,150,5),(16,3,156,4),(-16,-23,158,2)],gold,5)
            with detail():
                for i in range(5):gem((-47-i*17,-31+7*(i%2),148-i*6),(5,7,7),honey)
        tube([(104,114,109,7),(75,87,128,7),(95,58,140,6),(64,38,152,4)],gold,4)
    arms(149,286,55,clay,light,pose=-46)
def wick():
    start('wick','two',750,'Lamplighting')
    legs(65,161,41,navy,wood,trim=gold,shoe=True)
    part('body',(0,159,0))
    lat([(37,169,142),(54,181,148),(72,174,144),(242,115,104),(336,156,125),(385,89,84)],[navy,brass,lake,pine,lake],12)
    lat([(209,130,119),(252,126,115) ],bronze,12)
    for s in S:
        with flip(s):
            plate([(0,53),(63,42),(32,222),(0,216)],135,13,navy,brass)
            plate([(0,247),(112,351),(71,375)],118,27,jade,pine)
    box((0,233,119),(76,52,25),gold,6)
    box((0,233,135),(41,24,11),navy)
    for j in range(3):gem((1,101+38*j,145),10,gold)
    with detail():
        for i in range(12):
            with at(r=(0,30*i,0),k=(1,1,.83)):
                gem((0,87,171),(12,19,6),tan)
    part('head',(0,355,0))
    lat([(300,112,102),(344,166,145),(382,153,144),(403,124,116)],[wine,red,fire],12)
    for i in range(2):
        with at((0,353,-125),(19,0,-20+48*i)):
            plate([(-34,22),(-43,-134-i*45),(19,-174-i*45),(36,22)],0,23,red,wine)
            box((-8,-115-i*45,14),(64,13,6),gold)
    ball((0,465,0),(157,150,153),pine,12,m=6)
    oval((0,464,129),(121,99,66),navy,12)
    for s in S:eye((s*52,461,165),17,36,c=lemon,e=1.09,tilt=s*5)
    with at((0,543,0),(-6,0,-8)):
        lat([(-19,170,176),(0,224,197),(13,219,194),(37,146,144),(84,128,117),(147,71,61,21,-28),(188,26,27,79,-53),(164,4,8,120,-65)],[navy,gold,lake,wood,pine,jade,pine],12)
        box((0,57,134),(71,54,25),gold,6)
        gem((0,57,153),(16,20,9),jade)
        bell((122,148,-66),25)
    arms(135,329,51,lake,wood)
    part('arm_r',(-132,321,0))
    tube([(-130,320,0,48),(-183,255,53,56),(-229,288,116,58),(-246,299,131,42)],[lake,lake,gold],8)
    ball((-254,292,139),43,wood)
    with at((-252,294,144),(4,0,7)):
        rod((0,-239,0),(0,185,0),14,bronze)
        rod((0,-245,0),(0,-210,0),18,gold)
        lat([(146,22),(176,54),(194,59),(204,44)],[brass,gold,bronze],8)
        lat([(192,39),(288,46)],lemon,8,1.18)
        lat([(279,57),(291,64),(333,17),(350,13)],[brass,navy,gold],8)
        for i in range(4):
            with at(r=(0,i*90+45,0)):rod((0,187,40),(0,286,49),6,bronze,5)
        hoop((0,362,0),23,6,gold,8,4)
        mark((0,244,0))
def crown(p,w,h,c,d,r=O,n=7):
    with at(p,r):
        lat([(0,w*.85),(h*.22,w*.96),(h*.43,w)],[d,c],n*2)
        for j in range(n):
            with at(r=(0,360*j/n,0)):
                plate([(-w*.45,h*.33),(0,h*(.82 if j%2 else 1)),(w*.45,h*.33)],w*.91,w*.14,c,d)
                gem((0,h*.27,w*.98),(w*.11,h*.13,6),red)
def tyrant():
    start('tyrantling','two',600,'Tyrant')
    legs(88,129,55,plum,ink,trim=gold)
    part('body',(0,129,0))
    ball((0,200,-7),(168,140,130),plum,12,m=5)
    lat([(113,157,116),(142,174,124),(176,170,127)],[gold,ink],10)
    for j in range(3):
        y=155+39*j
        plate([(-104,y+46),(0,y-4),(104,y+46),(83,y+58),(0,y+31),(-83,y+58)],135,16,lilac,plum)
    gem((0,273,151),(27,41,16),acid,1)
    for s in S:
        with flip(s):
            tube([(121,240,21,46),(153,191,82,39),(105,164,127,41)],[grape,ink])
            for i in range(2):tip((95+i*23,159,153),(76+i*21,128,153),11,bone,4)
    tube([(0,193,-103,21),(-33,133,-192,16),(57,97,-212,14),(145,131,-231,11),(164,187,-222,9)],grape,6)
    tip((164,172,-222),(163,233,-214),30,rose,4)
    part('head',(0,286,0))
    with at((0,373,13),(4,0,-8)):
        lat([(-104,86,77),(-60,154,126),(32,186,151),(103,142,111),(116,83,71)],[ink,plum,grape,plum],12)
        for s in S:
            with flip(s):
                plate([(132,53),(267,91),(192,-21),(121,-35)],0,48,rose,plum)
                tube([(104,70,0,44),(161,110,-11,41),(180,160,-4,25),(153,222,32,0)],[ink,wood,bone],7)
                with at((76,1,135),(0,26,12)):
                    oval(O,(51,44,16),ink)
                    oval((0,0,9),(34,29,9),acid,10,.87)
                    gem((-7,0,16),(10,28,6),ink)
                    rod((-53,15,15),(39,38,10),12,plum)
                tip((44,-46,131),(41,-80,139),11,bone)
        tube([(-53,-50,129,5),(0,-39,145,5),(57,-48,124,5)],ink,5)
        crown((-5,101,6),87,98,honey,bone,(0,0,21),6)
    for s in S:
        part('arm_'+side(s),(s*117,244,-70))
        with flip(s),at((110,246,-81),(0,19,0)):
            for u,v,w in [((0,0),(171,212),(94,-149)),((94,-149),(171,212),(261,-76)),((261,-76),(171,212),(371,-127))]:
                plate([u,v,w],0,21,grape,plum)
            tube([(0,0,0,27),(165,218,0,31),(312,134,0,22),(373,-126,0,4)],ink)
            tip((164,215,0),(203,282,0),26,bone)
            plate([(169,214),(311,134),(371,-127)],0,21,rose,plum)
            for x,y in [(94,-149),(261,-76)]:
                for j in S:tip((171,216,12*j),(x,y,13*j),16,lilac,5)
            with detail():
                for i in range(3):
                    gem((165,84-43*i,-13),(14-i*3,16-i*3,6),rose)
                    gem((165,84-43*i,13),(14-i*3,16-i*3,6),rose)
def ember():
    start('emberling','hop',500,'Caldera')
    part('body',O)
    lat([(0,126,123),(31,192,167),(115,206,179),(204,174,155),(272,108,99),(298,97,88)],[ink,soot,iron,soot,fire],12)
    for i in range(12):
        with at(r=(0,30*i,0),k=(1,1,.89)):
            h=76+i*73%61
            lat([(6,39,30,0,151),(31,54,40,0,171),(h-19,51,38,0,184),(h,36,26,0,183)],[ink,coal if i%2 else soot,iron],6)
            if i not in (0,1,11):
                tube([(0,287,95,11),(14,229,155,9),(-5,178,187,7),(18,h-3,206,3)],[honey,fire,red],5,.85)
            if i in (0,3,6,9):gem((0,55,215),(12,24,7),fire,1)
    for s in S:
        with flip(s):
            eye((72,163,157),25,32,23,c=lemon,e=1.25)
            rod((48,210,149),(92,219-s*11,128),11,ink)
            oval((113,129,141),(22,10,11),fire,8,.65,r=(0,35,0))
    oval((0,136,175),(17,20,9),ink,9)
    part('head',(0,261,0))
    crown((0,246,0),122,113,gold,brass,(0,0,-6))
    lat([(265,102),(296,111),(308,83),(313,45)],[red,fire,honey],12,1)
    with detail():
        for i in range(6):
            with at(r=(0,60*i,0),k=(1,1,.88)):
                for j in range(2):
                    gem((22+j*18,51+j*18,212),(7,11,7),ash)
    part('tail',(0,299,0))
    for x,y,z,w in [(0,334,0,30),(23,377,-7,34),(-18,416,-19,49),(31,447,-33,55),(77,428,-46,35)]:ball((x,y,z),w,ash if y>395 else soot,8,m=4)
    for x,y,w in [(-61,379,9),(101,377,12),(-93,452,13),(18,406,9)]:
        gem((x,y,28),(w,w*1.6,w),honey,1)

def distance():
    part('all',O)
    def blob(p,w,c,e=0):ball(p,w,c,6,e,3)
    def dots(x,y,z,c=ink,w=24,h=32,e=0):
        for s in S:gem((s*x,y,z),(w,h,18),c,e,4)
    def feet(x,h,w,c,z=0):
        for s in S:
            for u in S if z else [0]:
                rod((s*x,0,u*z+10),(s*x,h,u*z),w,c,4)
    def paws(x,y,d,c):
        for s in S:rod((s*x,y,0),(s*(x+41),y-d,25),37,c,4)
    if who=='twig':
        feet(65,140,49,wood)
        lat([(96,132,110),(172,130,110),(208,140,120),(382,151,128),(398,123,105)],[cedar,jade,cedar,tan],8)
        dots(66,293,118)
        paws(115,172,84,wood)
        rod((-34,385,0),(-19,461,0),15,wood,4)
        leaf((-19,457,0),(136,542,12),49,fern,lime,False)
    if who=='geode':
        lat([(0,119,101),(93,210,181),(171,207,181),(188,171,146),(259,176,146),(274,202,165),(358,154,131),(416,65,62)],[iron,soot,lilac,violet,lilac,soot,iron],8)
        dots(50,226,143,lemon,20,29,1)
        for s in (-1,0,1):tip((s*53,386,0),(s*72,489-abs(s)*41,0),33,lilac,4)
        gem((64,101,-215),51,lilac)
    if who=='bucketfish':
        feet(71,121,42,fire)
        lat([(96,123),(139,138),(287,165),(330,174),(338,142),(458,143),(511,77)],[iron,cedar,iron,honey,fire,fire],8)
        for s in S:tip((s*113,393,0),(s*257,345,0),60,fire,4)
        dots(91,420,111)
        gem((0,382,147),(61,27,34),honey)
        tip((0,479,0),(-18,564,-47),48,red,4)
        tip((0,354,-105),(-89,456,-223),62,red,4)
        gem((0,218,155),29,gold)
    if who in ('saddlemouse','goatlet','foxlamp','diggerpup'):
        a=['saddlemouse','goatlet','foxlamp','diggerpup'].index(who)
        c=['938299',butter,'e95320',cedar][a]
        h=[241,337,399,303][a]
        feet(81,[182,207,221,192][a],49,[peach,iron,coal,wood][a],128)
        blob((0,h*.37+80,-29),(160,147,243),c)
        blob((0,h,171),(166,133,151),c)
        dots(73,h,299)
        gem((0,h-33,335),(64,37,50),[peach,tan,bone,honey][a])
        if a!=1:gem((0,h-23,374),23,ink)
        for s in S:
            if a==0:blob((121*s,378,160),(103,114,54),pink)
            if a==1:
                tip((64*s,400,155),(114*s,600,72),54,bronze,5)
                tip((126*s,355,170),(224*s,341,153),45,tan,4)
            if a==2:tip((96*s,437,140),(193*s,697,113),105,coal,5)
            if a==3:rod((125*s,370,183),(184*s,185,202),50,wood,4)
        if a==0:
            box((0,281,-55),(259,99,233),wood)
            tube([(0,154,-215,22),(115,66,-350,15),(261,105,-242,11),(231,179,-202,2)],blush,4)
        if a==1:rod((0,313,-70),(0,449,-70),122,tan,7)
        if a==2:
            rod((0,231,-179),(280,349,-368),65,c,4)
            blob((343,478,-368),(114,171,118),honey,.9)
        if a==3:
            rod((0,384,154),(-30,499,154),124,red,6)
            gem((0,535,157),(94,70,91),fire)
            tip((0,179,-191),(170,379,-362),54,fern,5)
    if who=='boot':
        lat([(0,129,195,0,35),(55,146,226,0,42),(146,134,207,0,39),(183,123,126,0,-42),(273,141,148,0,-62),(345,150,155,0,-68)],[coal,cedar,wood,wood,tan],8)
        blob((0,400,-106),(122,133,131),pine)
        blob((0,402,97),(108,71,95),jade)
        for s in S:
            rod((s*40,399,111),(s*104,550,151),17,jade,4)
            gem((s*104,550,151),40,mint)
        dots(104,550,179)
    if who=='puffin':
        feet(74,122,51,fire)
        lat([(58,91),(117,161),(154,238),(222,242),(244,162),(314,131),(376,170),(476,141),(534,78)],[bone,bone,tan,tan,navy,navy,navy,navy],7)
        for s in S:
            tip((s*121,309,0),(299*s,220,-27),60,iron,4)
            gem((s*72,414,144),(82,86,41),gold,0,6)
        dots(73,414,175,navy,41,47)
        tip((0,361,140),(0,303,235),56,fire,5)
    if who=='kite':
        blob((0,2,0),(126,63,206),jade)
        for s in S:
            with flip(s):
                skin([np.array([(69,9,149),(400,88,15),(150,-32,-141),(46,0,-119)])+[0,j,0] for j in (0,12)],red)
                tip((81,0,79),(93,9,231),29,gold,4)
        dots(52,48,113,ink,25,23)
        tube([(0,0,-115,18),(77,-164,-141,18),(171,-350,-102,19),(-33,-513,-122,18)],fire,4)
        for p in [(77,-164,-141),(171,-350,-102),(-33,-513,-122)]:gem(p,(62,29,17),gold)
    if who=='parcel':
        feet(69,123,50,wood);paws(158,222,114,wood)
        box((0,257,0),(370,340,294),tan,25)
        box((0,255,0),(20,348,306),bone)
        box((0,385,0),(381,19,306),bone)
        box((0,277,157),(77,76,21),red)
        dots(91,301,148)
        for s in S:gem((s*52,453,0),(69,42,25),bone)

    if who=='spyowl':
        blob(O,(221,210,186),wood)
        for s in S:
            rod((s*101,51,120),(s*101,51,272),113,gold,7)
            gem((s*101,51,268),(99,97,31),lake,0,7)
            tip((s*132,0,0),(s*396,79,-90),97,cedar,4)
            tip((s*114,98,0),(s*228,234,0),62,bronze,4)
            tip((s*49,-109,-90),(s*79,-299,-236),67,cedar,4)
        dots(101,53,290,ice,50,59,1)
        tip((0,0,184),(0,-107,241),48,gold,4)
    if who=='door':
        feet(77,119,41,navy);paws(139,246,103,blue)
        arch=[(-168,99),(168,99),(168,462),(115,561),(0,601),(-115,561),(-168,462)]
        plate(arch,-20,110,navy,blue)
        with at((-144,0,68),(0,-39,0)):
            plate([(144+x*.85,142+(y-99)*.86) for x,y in arch],0,48,blue)
            gem((235,258,29),30,gold)
            dots2=[gem((144+s*56,334,23),(21,33,9),ink) for s in S]
        for y in (219,370,472):gem((101,y,51),(19,33,11),ice,1)
    if who=='candle':
        feet(55,92,42,bronze)
        lat([(80,88),(140,169),(160,161),(166,115),(394,127)],[brass,gold,brass,bone],7)
        dots(52,301,116)
        gem((0,473,0),(67,82,61),honey,1)
        rod((98,211,0),(219,224,90),43,bronze,4)
        tip((201,203,96),(290,502,71),19,silver,5)
        hoop((-142,181,0),62,17,brass,7,3)
    if who=='forkling':
        tube([(-93,248,0,35),(-93,-39,0,27),(0,-63,0,35),(93,-39,0,27),(93,248,0,35)],silver,4)
        blob((0,-74,16),(114,76,77),lake)
        dots(41,-62,79,ice,19,26,1)
        for s in S:
            with flip(s):
                plate([(19,-64),(312,171),(361,104),(243,-52),(174,-168)],-84,38,blue)
        hoop((0,171,0),183,11,ice,12,3,1.3,r=(68,0,6))
        rod((0,-88,0),(0,-248,0),31,gold,4)
    if who=='foremanling':
        feet(89,169,69,brass);paws(146,307,159,lake)
        lat([(126,132),(293,156),(352,178),(377,171),(478,221),(588,198),(680,89)],[lake,pine,gold,brass,brass,tan],6)
        rod((0,495,129),(0,495,225),151,gold,6)
        gem((0,495,226),(143,142,25),navy,0,6)
        dots(48,501,246,ice,22,49,1)
        rod((0,266,-86),(0,266,-268),29,bronze,4)
        for s in S:gem((s*55,266,-263),(68,64,24),gold,0,4)
    if who=='firstling':
        feet(89,171,61,clay:='c55237');paws(155,290,133,clay)
        blob((0,239,0),(188,154,148),clay)
        lat([(345,111,98),(416,204,162),(564,196,147,21,0),(634,107,94,40,0)],[wood,'ee7848',clay],8)
        dots(81,478,149)
        gem((0,271,133),(146,118,39),jade)
        gem((0,264,168),26,mint,1)
        for s in S:gem((s*184,473,0),(56,78,28),clay)
    if who=='wick':
        feet(64,100,42,wood)
        lat([(42,182,149),(294,138,120),(369,160,146),(535,161,152),(553,221,185),(589,149,123),(714,49,41,60,-40)],[lake,red,navy,gold,lake,pine],8)
        dots(54,461,146,lemon,22,45,1)
        paws(137,338,103,lake)
        rod((-218,49,121),(-291,502,145),18,wood,4)
        rod((-287,475,145),(-308,594,145),47,lemon,5,1)
        tip((-307,583,145),(-315,647,145),62,navy,5)
    if who=='tyrantling':
        feet(88,142,52,ink)
        blob((0,181,0),(184,158,148),plum);blob((0,376,29),(195,142,151),grape)
        dots(72,365,164,acid,39,27,1)
        for s in S:
            with flip(s):
                tip((116,416,0),(177,580,0),57,bone,4)
                plate([(41,239),(268,473),(403,366),(464,129),(207,89)],-161,41,grape,plum)
        rod((0,450,0),(-33,565,0),74,honey,6)
    if who=='emberling':
        lat([(0,167,133),(83,213,180),(193,186,157),(264,118,111),(319,122,114)],[coal,iron,soot,gold],8)
        dots(72,158,158,lemon,24,36,1)
        blob((12,427,-26),(85,71,74),ash)
        gem((0,355,0),44,soot)
        gem((0,300,0),(91,54,86),fire,1)
        for i in range(6):
            with at(r=(0,i*60,0)):tip((0,311,103),(0,355,119),32,gold,4)

def save_glb(path,groups,pivot,k,light=None):
    """Rigid GLB. Mesh and optional det nodes, linear vertex tints, UV2.y emission.
    Standard PBR materials are a standalone fallback for viewers without a world shader.
    """
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    raw=bytearray()
    J=dict(asset=dict(version='2.0',generator='pets.py'),meshes=[],nodes=[],materials=[],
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
        counts=np.zeros(3,dtype=int)
        for key,groups in ps.items():
            path=OUT/('pt_'+name+'_'+key+'.glb')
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
            if light is not None:entry['parts'][key]['warm']=light.round(7).tolist()
        assert (counts<=[2400,600,220]).all(),(name,counts)
        mesh=np.vstack([t.reshape(-1,3) for key,node,t,c in checked[name] if key!='all'])
        assert abs(np.ptp(mesh,axis=0)[0 if name=='kite' else 1]-.001*h)<1e-6
        assert build=='air' or abs(mesh[:,1].min())<1e-6
        entry['triangles']=counts.tolist()
        print('verified',name,*counts,flush=True)
    (ROOT/'joints.json').write_text(json.dumps(manifest,indent=2))
    notes(manifest)

def notes(manifest):
    def num(x):
        return ('%.4f'%x).rstrip('0').rstrip('.') if abs(x)>.00005 else '0'
    def vec(p):return '('+','.join(map(num,p))+')'
    rows=['# Twenty followers','',
    'Use `game/models/pt_NAME_PART.glb`. Assemble translation-only from `joints.json` in metres, +Y up and +Z forward. Roots are on the ground or at the hovering body centre. The separate `all` file replaces the entire pet at distance. No collision or skinning.',
    '',
    'Joint columns give body, head, arms or wings, legs and tail in rest space. A single limb vector means mirror X for the right side. Two leg vectors give front then back. Asymmetric pairs give left then right. Kite size is span. All other sizes are heights. Counts give moving meshes / additional detail / static far.',
    '',
    '|Pet|Source|Build|m|Tris|Body|Head|Arms / wings|Legs|Tail|','|---|---|---|---|---|---|---|---|---|---|']
    for name,rec in manifest.items():
        def joint(*tags):
            if tags[0] not in rec['parts']:return '-'
            p=[rec['parts'][tag]['origin'] for tag in tags]
            if len(p)==2 and np.allclose(p[0],np.array(p[1])*[-1,1,1]):p=p[:1]
            return ' '.join(map(vec,p))
        b,h,w=DATA[name][0]
        limb='wing_' if b=='air' else 'arm_'
        rows.append('|'+ '|'.join([name,w,b,num(h*.001),'/'.join(map(str,rec['triangles'])),joint('body'),joint('head'),joint(limb+'l',limb+'r'),joint('leg_fl','leg_bl') if b=='four' else joint('leg_l','leg_r'),joint('tail')])+'|')
    rows+=['','### Suggested motion in local axes','',
    '- Two and four at 2 Hz. Pitch legs around X by 18 degrees in opposing pairs, arms by 12 degrees opposite the legs, roll body around Z by 3 degrees. Turn heads and wag tails about Y by 9 degrees at 1 Hz. Door swings about its Y hinge. Foreman key spins about +Z at 60 degrees/s. Keep Wick?s staff within 4 degrees of rest.',
    '- Air at 1.6 Hz. Bob body by 3 cm in Y. Flap opposite wings about Z by 16 degrees and pitch tail about X by 8 degrees. Use 7 degrees for the forkling to clear its halo.',
    '- Hop at 1.7 Hz. Lift root by 6 cm, squash body Y by 7% at landing. Nod heads and tails about X by 6 degrees. Geode lid opens another 12 degrees about -X. Emberling lifts its crown 1 cm and smoke 4 cm along Y on every third beat.',
    '',
    '### Integration','',
    'Blender in background mode runs `tools/pets.py`. Append `-- proof back night far lineup gallery blend final` to render the boards. Pairs 0-3 follow table order in groups of five. The lineup uses a 1.8 m post with 20 cm graduations.',
    '',
    'The shared kit, textures and preview scripts were absent. The module writes vertex-painted GLBs with baked local occlusion, PBR fallback, mesh and optional det nodes, emission in TEXCOORD_1.y and warm punctual lights for the lanterns and candle. Verify the world shader and light import in Godot. Motion values are suggestions for the game controller.']
    (ROOT/'NOTES.md').write_text('\n'.join(rows)+'\n',encoding='utf8')
if __name__=='__main__':
    for func in (twig,geode,bucketfish,mouse,boot,goatlet,puffin,kite,parcel,foxlamp,spyowl,door,candle,forkling,foreman,diggerpup,firstling,wick,tyrant,ember):
        func()
        finish()
    if 'draft' not in args:build()
    if any(mode in args for mode in ['proof','back','night','far','lineup','horizon','dusk','gallery','blend']):review()


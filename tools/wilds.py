"""Wilds | Blender background build. Append -- review for proofs, -- draft for
fast checks only, -- reuse to review existing GLBs. Optional names filter builds. Use -- update
with names to re-export those models and refresh the complete tables.
Y up, +Z forward. Authoring units are local to each sculpt.
"""
import os,sys,struct,json,types
from pathlib import Path
from math import pi,cos,sin,radians,sqrt
from contextlib import contextmanager
import numpy as np
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
root=here.parent
out=root/'game'/'models'
pic=root/'pictures'
for folder in [out,pic]:folder.mkdir(parents=True,exist_ok=True)
sys.path[:0]=[str(here),str(root)]
# The job packet has kit.py in its root, without the atlas or a game tree.
if not (here/'kit.py').exists():
    sys.modules['common']=types.SimpleNamespace(GAME=str(root/'game'))
if not any((p/'textures.py').exists() for p in (here,root)):
    sys.modules['textures']=types.SimpleNamespace(LAYERS=['grass']+['']*19+['paint','brushed'])
import kit
from kit import B,rot,norm
kit.GAME=str(root/'game')
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
names='rime drift skate usher plinth scarab mirage bramble bogback wisp winter sunken mother toll'.split()
limits=dict(zip(names,[4000,6500,4500,4000,6500,4500,3500,4000,6500,3500,26000,26000,26000,22000]))
heights=dict(zip(names,[2.3,4,1.5,2.5,4.2,1.5,1.8,2.3,4,1.6,11,12,9.5,9]))
lords=names[-4:]
air=['mirage','wisp','toll']
beasts=['skate','scarab','mother']
groups=dict(rimebound=names[:3],court=names[3:7],overgrown=names[7:10],lords=lords)
O=(0,0,0)
S=(-1,1)
# Pigments, specified in display space. All linear channels capped below .75.
ink='101427'; dusk='242037'; iron='344561'; steel='678096'; ash='9fadc0'
night='122642'; blue='21528b'; fjord='3078ac'; ice='70c2de'; snow='cfdeDF'; teal='28ffdf'; white='bdfff9'
fur='534153'; tan='ad8272'; bronze='ab6138'; brass='e39b51'; gold='ffd069'; deep='602d31'
lapis='153583'; cobalt='225ec1'; azure='479fdf'; sand='d69b62'; cream='ffdaa1'; clay='995033'; copper='e06a35'; amber='ff8412'; sun='fff141'
bark='342134'; wood='603441'; rootwood='965449'; moss='326349'; bud='89b93f'; bone='efdfb8'; ivory='e9ad85'; vine='16675d'; mint='4aff91'; violet='b449fe'; lilac='f699ff'; plum='71296b'
bell='23505a'; patina='448478'; sky='39a9ed'
metals={iron,steel,ash,bronze,brass,gold,copper,bell,patina}
def layer(c,e):
    if c in metals and not e:return 'brushed'
    if not e:
        for l,colors in [('bark',(bark,wood,rootwood)),('fabric',(fur,sky)),('marble',(clay,sand,cream)),('mossrock',(moss,))]:
            if c in colors and kit.L.get(l):return l
    return 'paint'
def color(c):return np.minimum(kit.hexc(c),.748)
def tri(f,c,e=0):
    a=np.array(f,float)
    a=a[np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)>1e-7]
    if len(a):b.tri(a,None,None,layer(c,e),color(c),emit=e)
def fan(v):return [[v[0],v[i],v[i+1]] for i in range(1,len(v)-1)]
def skin(rr,c,e=0,closed=False,cap=True):
    for i,(a,d) in enumerate(zip(rr,rr[1:]+rr[:int(closed)])):
        f=[]
        for j in range(len(a)):
            k=(j+1)%len(a)
            f.extend([[a[j],a[k],d[k]],[a[j],d[k],d[j]]])
        if cap and not closed:
            if i==0:f+=fan(a[::-1])
            if i==len(rr)-2:f+=fan(d)
        tri(f,c if isinstance(c,str) else c[i],e)
def lat(rows,c,n=8,e=0,phase=0,sq=1,cap=True):
    t=np.arange(n)*2*pi/n+radians(phase)
    u,v=[np.sign(a)*np.abs(a)**sq for a in [np.sin(t),np.cos(t)]]
    rr=[]
    for y,w,*more in rows:
        d,x,z=(more+[0,0,0])[:3]
        rr.append(np.stack([x+w*u,u*0+y,z+v*(d if more else w)],1))
    skin(rr,c,e,cap=cap)
def orb(p,r,c,n=8,e=0,m=4):
    x,y,z=p;w,h,d=(r,r,r) if np.isscalar(r) else r
    lat([(y-h*cos(t),w*sin(t),d*sin(t),x,z) for t in np.linspace(0,pi,m+1)],c,n,e)
def gem(p,r,c,e=0,n=5):orb(p,r,c,n,e,2)
def path(rr,c,n=6,e=0,loop=False):
    a=np.array([r[:3] for r in rr],float)
    d=norm(np.diff(a,axis=0))
    axes=norm(np.roll(a,-1,0)-np.roll(a,1,0)) if loop else [d[0],*norm(d[1:]+d[:-1]),d[-1]]
    x=np.eye(3)[np.argmin(abs(axes[0]))]
    u=np.arange(n)*2*pi/n
    rings=[]
    for p,r,z in zip(a,rr,axes):
        x=norm(x-(x@z)*z)
        rings.append(p+np.outer(np.cos(u)*r[3],x)+np.outer(np.sin(u)*r[-1],np.cross(z,x)))
    skin(rings,c,e,loop)
def rod(p,q,w,c,n=6,e=0,v=None):path([(*p,w),(*q,w if v is None else v)],c,n,e)
def thorn(p,q,w,c,n=5,e=0):rod(p,q,w,c,n,e,0)
def hoop(p,r,w,c,n=12,h=5,e=0,ang=O):
    x,y=(r,r) if np.isscalar(r) else r
    with b.at(p,ang):path([(x*cos(t),y*sin(t),0,w) for t in angles(n)],c,h,e,True)
def angles(n):return np.arange(n)*2*pi/n
def radial(n):return range(0,360,360//n) if 360%n==0 else np.arange(n)*360/n
def disc(p,r,t,c,n=12,e=0):
    x,y,z=p;rod((x,y,z-t*.5),(x,y,z+t*.5),r,c,n,e)
def plate(v,z,t,c,edge=None,e=0,be=.18):
    v=np.array(v,float)
    if sum(v[:,0]*np.roll(v[:,1],-1)-v[:,1]*np.roll(v[:,0],-1))<0:v=v[::-1]
    a=np.c_[v,v[:,0]*0+z-t*.5];d=a+[0,0,t]
    if edge:
        edgecol=[edge,c,edge]
        rr=[a+(a.mean(0)-a)*be,a+[0,0,t*.27],d-[0,0,t*.27],d+(d.mean(0)-d)*be]
        # Both inset faces in the main colour.
        skin(rr,edgecol,e,cap=False);tri(fan(rr[0][::-1])+fan(rr[-1]),c,e)
    else:skin([a,d],c,e)
def box(p,w,c,bev=0,r=O,e=0):
    with b.at(p,r):b.box(O,w,layer(c,e),color(c),bev,emit=e)
def crest(p,w,h,d,c,edge=None,e=0):
    with b.at(p,k=(w,h,d)):
        plate([(-1,.48),(-.62,.9),(.62,.9),(1,.48),(.78,-.32),(0,-1),(-.78,-.32)],0,1,c,edge,e)
def flip(s):return b.at(k=(s,1,1))
def lr(s):return 'l' if s>0 else 'r'
def joint(p,w):orb(p,w,glow,6,1.12,3)
def lo():return b.far()
def fine():return b.detail()
def part(tag,p=O):
    global b
    b=B(33);parts[tag]=(b,np.array(p,float))
def sigil(p,s,c,metal=brass):
    with b.at(p,k=s):
        plate([(-.87,0),(0,1.24),(.87,0),(0,-1.24)],0,.49,night,metal)
        gem((0,0,.29),(.48,.94,.34),c,1.5,6)
def burst(p,r,c,e=0,n=8):
    with b.at(p):
        for a in radial(n):
            with b.at(r=(0,0,a)):gem((0,r*.66,0),(r*.105,r*.33,r*.09),c,e,4)
def flower(p,k):
    with b.at(p,k=k):
        for i in range(2):
            for a in radial(6):
                with b.at(r=(0,0,a+30*i)):
                    plate([(-1,1),(-.8,2.4),(0,3),(.8,2.4),(1,1),(0,0)],i*1.2,1.5,[plum,violet][i],None,i*.66)
        orb((0,0,2.3),1.6,mint,7,1.6,3)
def mushroom(p,k,tilt=0,n=8):
    with b.at(p,(0,0,tilt),k):
        lat([(-1,.28),(0,.35),(.42,.56)],ivory,n)
        lat([(0,.45),(.25,1.7),(.52,1.8),(1,1.25),(1.3,.55)],[ivory,bone,bone,ivory],n)
def sandfall(p,h,w=1):
    x,y,z=p
    for i in range(2):
        with b.at((x+i*w*1.25,y,z),k=(w,h,w)):
            path([(0,0,0,.68),(.2,-.36,.23,.49),(-.38,-1+i*.35,0,0)],cream if i else brass,3,.17)
def frost(p,q,r,n=5):
    a=np.array(p);v=np.array(q)-a
    path([(*a,r*.65),(*(a+v*.27),r),(*(a+v*.78),r*.41),(*q,0)],[blue,ice,snow],n)
def crack(points,w=.36,c=deep,e=0):
    path([(*p,w*(.13 if i==len(points)-1 else 1)) for i,p in enumerate(points)],c,4,e)

def greaves(x,h,w,c,d,trim,shoe,heavy=False):
    for s in S:
        part('leg_'+lr(s),(x*s,h,0))
        with flip(s),b.at((x,0,0),(0,9,0),k=(w,h,w)):
            joint((0,.96,0),(.64,.135,.58))
            lat([(.12,.62,.67),(.52,.71,.76,0,.16),(.65,.63,.61),(.84,.82,.77),(.93,.68,.64)],[c,trim,c,d],7)
            lat([(.0,.88,1.35,0,.44),(.055,1.04,1.48,0,.41),(.18,1.01,1.32,0,.37),(.29,.81,.84),(.37,.76,.77)],[ink,shoe,d,trim],8,sq=.52)
            lat([(.29,.85,.87),(.48,.96,.9,0,.17),(.54,.78,.86,0,.19)],[d,trim],7)
            crest((0,.53,1),.65,.14,.41,d,trim)
            if heavy and who!='bogback':
                with fine():
                    for u in [-.6,0,.6]:box((u,.123,1.71-.35*abs(u)),(.45,.14,.44),trim,.041)
                    gem((0,.52,1.23),(.3,.08,.24),glow,.86)
            with lo():
                lat([(0,1,1.38,0,.34),(.48,.93,.91),(.99,.74,.77)],[d,c],4,phase=45,sq=.32)

def sentinel():
    thorny=who=='bramble';court=who=='usher'
    x,y,w=(18,74,3.7) if court else (21,74,5.1)
    h=47 if court else 41
    c,d,t,a=(lapis,cream,gold,copper) if court else (bark,iron,rootwood,moss) if thorny else (night,ice,bronze,blue)
    greaves(6.3,h-1,w,c,d,t,a)
    part('body',(0,h,0))
    lat([(h-4,8,6),(h,11,7),(h+6,8,6),(69,x-7,9),(75,x-6,8),(80,7,6)],[c,a,c,d,c],8,sq=.73)
    lat([(h,11,7.5),(h+2,11.5,8),(h+5,10,7),(h+6,10,7)],[t,c,t])
    joint((0,81,2),5)
    for s in S:
        joint((s*(x-4),y,0),(6,3,3))
        joint((s*6,h-2,0),(3,4,3))
    with lo():
        lat([(h-4,10,7),(56,8,6),(74,x-5,9),(81,7,6)],[c,a,d],5)
        gem((0,69,9),(4,7,2),glow,1.4)
    if court:
        # Stone pleats carried on the hips
        for i,ang in enumerate(radial(12)):
            with b.at(r=(0,ang,0)):
                bot=32+4*cos(radians(ang*2))
                lat([(bot,3.6,1.65,0,13),(bot+2,3.65,1.7,0,13),(47,2.7,1.52,0,9)],[gold,cream if i%2 else sand],4,phase=45,sq=.31)
        lat([(68,9,8),(69,12,9),(75,14,10),(77,13,9)],[gold,lapis,gold],12)
        for i in [-1,0,1]:box((i*3.1,57,7.9),(2.2,19-abs(i)*6,1.5),a,.36)
        disc((0,71,10),4.6,2,gold);disc((0,71,11.3),3.25,1,amber,10,1.4)
        with lo():lat([(33,15,15),(48,10,10)],sand,6)
    elif thorny:
        crest((0,68,7),13,11,6,iron,steel)
        for s in S:
            with flip(s):
                path([(6,46,3,2),(12,60,5,2),(6,67,11,1.8),(14,83,4,0)],wood,5)
                for i in range(3):thorn((10,62+5*i,7),(15,66+6*i,12),1.9,ivory)
                thorn((4,47,-3),(13,23,-7),6,moss)
                thorn((5,65,-6),(14,92,-14),5,bark)
        sigil((0,68,10),5,violet,moss)
        mushroom((6,70,-8),2.8,-18)
    else:
        lat([(26,14,10,0,-3),(30,15,10,0,-3),(42,10,7),(45,10,7)],[bronze,night,blue],8)
        crest((0,68,7.5),13,12,5,blue,ice)
        sigil((0,68,10),6,teal)
        for s in S:
            with flip(s):
                for i in range(3):
                    frost((10,74,5-i*5),(14-i,88+i*3,8-i*9),3.5)
                thorn((9,75,-6),(14,52,-14),6,ice)
        with lo():lat([(26,15,11),(46,9,7)],night,5)
    part('head',(0,82,2))
    with lo():
        gem((0,90,3),(10,11,10),d if court else c,0,6)
        gem((0,88,11),(4,5,2.5),glow,1.45)
    if court:
        lat([(80,3,4,0,3),(83,5,6,0,3),(91,5.7,6,0,2),(93,5,5,0,2)],[gold,sand,clay])
        lat([(90,9,9),(91,9.5,9.5),(93,6,6),(104,7,6,0,-4),(106,7.5,7,0,-4),(107,5,5,0,-4)],[copper,gold,lapis,gold,copper],10)
        crest((0,98,5),2,6,2,copper,gold)
        for s in S:
            box((s*2.5,87,8),(4.1,1.25,1.2),amber,0,(0,15*s,12*s),1.35)
            sandfall((s*5,90,4),13)
        with lo():lat([(90,7),(106,8,7,0,-4)],lapis,5)
    elif thorny:
        lat([(80,5,6),(88,8,8),(94,6,6),(96,2,3)],[bark,iron,steel])
        flower((0,88,8),2.62)
        for s in S:
            with flip(s):
                path([(5,85,2,2.7),(10,94,0,2),(8,102,-4,0)],wood)
                thorn((9,93,0),(15,99,1),1.7,bone)
    else:
        lat([(79,6,6),(87,10,10),(95,8,8,0,-1),(100,3,3,0,-3)],[night,blue,night])
        hoop((0,88,8),(8,9),2.8,tan,11,5)
        orb((0,88,8),(7,8,3),ink,9)
        gem((0,87,11),(2.6,6,1.7),teal,1.45)
        for i in range(9):
            u=i*pi/8;thorn((8*cos(u),88+8*sin(u),8),(12*cos(u),84+12*sin(u),9),2.8,fur if i%2 else tan)
    for s in S:
        part('arm_'+lr(s),(s*x,y,0))
        with flip(s),b.at((x,0,0)):
            joint((0,74,0),w*.85)
            lat([(31,w*.8),(40,w*.69),(54,w*.7),(59,w*.47),(70,w*.92),(75,w*.82)],[c,t,c,a,c],6)
            lat([(38,w),(41,w*1.22),(53,w*1.46),(55,w*1.41)],[t,d,t],7)
            orb((0,74,0),(w*1.48,6,w*1.6),d,7)
            orb((0,32,1),(w,6,w),c,6,0,3)
            with lo():lat([(27,w),(53,w*1.3),(59,w*.69),(78,w*1.32)],[d,c,d],4)
            if court:
                sandfall((2,71,2),15,.8);sandfall((3,44,1),19,.84)
                if s>0:
                    # A fork from the hand to the dial and the bow stave.
                    path([(0,32,2,1.9),(8,33,3,1.8),(13,42,4,1.65)],copper,6)
                    rod((6,33,3),(20,33,2),1.26,gold,5)
                    with lo():rod((0,32,2),(21,34,2),2,gold,4)
                    # Ecliptic bow, graduated limb, central gnomon
                    with b.at((9,42,4),(0,9,0)):
                        rr=[(26*cos(u)-13,36*sin(u),0,1.1+2.7*cos(u)) for u in np.linspace(-1.56,1.56,13)]
                        path(rr,[gold,copper,lapis,gold]*3,6)
                        rod((-13,-36,0),(-13,36,0),.26,amber,4,.92)
                        rod((-8,0,0),(14,0,0),1.7,gold)
                        disc((5,0,0),7,3,lapis)
                        hoop((5,0,2),6,.8,gold)
                        disc((5,0,2),3.3,1,amber,8,1.43)
                        thorn((5,0,2),(7,11,4),1.6,gold)
                        for i in range(-5,6):
                            u=i*.242
                            thorn((26*cos(u)-13,36*sin(u),0),(34*cos(u)-13,43*sin(u),0),1.5,gold)
                        with lo():path(rr[::3],gold,4)
            elif thorny:
                for i in range(3):thorn((2,73,4-4*i),(12+i,84+i*2,8-i*9),3.5,wood)
                thorn((3,45,0),(12,59,0),3,bone)
                if s<0:
                    rr=[(0,46,0,4),(4,27,1,3.6),(12,15,0,3.4),(24,17,0,3),(31,28,0,2.6),(27,41,0,2),(20,45,0,1.7),(16,36,0,0)]
                    path(rr,wood,7)
                    for i,(u,v,z,r) in enumerate(rr[1:-1]):
                        thorn((u,v,0),(u+(u-17)*.57,v+(v-29)*.65,4),r*.89,bone)
                    path([(u,v,r,r*.25) for u,v,z,r in rr],mint,4,1.06)
                    with lo():path(rr,bark,3)
            else:
                frost((2,74,0),(10,82,-2),5)
                for i in [-1,1]:frost((4,51,i*3),(7,33,i*4),2.5)
                if s<0:
                    rod((5,12,2),(7,59,2),1.8,bronze)
                    blade=[(2,40),(7,59),(21,83),(20,58),(15,42),(7,35)]
                    plate(blade,2,5,ice,snow)
                    plate([(5,43),(8,59),(18,75),(12,53)],4.65,.75,teal,None,1.28)
                    frost((6,20,2),(5,4,2),3.7)
                    with lo():
                        rod((5,4,2),(7,53,2),2,bronze,4)
                        plate(blade,2,5,ice)
    if court:
        part('arrow',(-x,32,3))
        rod((-x,32,-19),(-x,32,20),.65,gold)
        thorn((-x,32,17),(-x,32,25),2.5,amber,6,1.4)
        for ang in radial(3):
            with b.at((-x,32,-16),(0,0,ang)):box((0,1,0),(.5,3,6),lapis)
        with lo():rod((-x,32,-19),(-x,32,25),1,amber,3,1)

def boat():
    # Broken transom, overlapping clinker planks, projecting ribs and a snapped oar
    with b.at((0,71,-23),(-9,0,-22)):
        for s in S:
            with flip(s):
                for i in range(5):
                    x=3.5*i;z=-8+i*1.8
                    path([(x*.7,-31+((i+2*s)%4)*4,z+4,2.1),(x,-8,z,2.45),(x,12,z,2.35),(x*.72,25,z+2,2),(1,37,4,1.5)],rootwood if i%2 else wood,5)
                path([(10,-24,2,2),(16,-7,1,2),(15,14,1,2),(10,27,3,2),(0,38,5,2)],tan,5)
        for y in (-14,0,15):
            path([(-15,y,0,1.4),(-9,y,-8,1.4),(0,y,-11,1.4),(9,y,-8,1.4),(15,y,0,1.4)],bronze,5)
        rod((0,-25,-8),(0,37,2),1.8,tan)
        rod((-22,-19,-12),(26,35,-11),1.3,tan)
        with lo():lat([(-26,10,6),(11,17,10),(38,1,1)],rootwood,5)
def giant():
    wet=who=='bogback';court=who=='plinth'
    c,d,a,t=(clay,cream,lapis,gold) if court else (bark,wood,moss,rootwood) if wet else (iron,ice,night,bronze)
    x=37 if court else 39
    greaves(10,32,9,c,d,t,a,True)
    part('body',(0,34,0))
    lat([(29,14,11),(38,17,13),(48,16,14),(68,25,19),(79,24,16),(86,12,10)],[c,a,c,d,a],10,sq=.68)
    lat([(33,17,14),(36,19,15),(41,18,15),(43,17,15)],[t,a,t],10)
    crest((0,38,16),6,6,3,c,t)
    joint((0,80,14),8)
    for s in S:
        joint((s*(x-8),72,0),(12,6,6))
        joint((s*10,32,0),6)
    with lo():lat([(30,16,13),(48,17,14),(68,29,20),(85,18,13)],[a,c,d],6)
    if wet:
        boat()
        orb((0,62,4),(25,24,20),moss,10,0,5)
        for s in S:
            with flip(s):
                for i in range(5):
                    z=20-i*1.1
                    path([(3+i*4,78,9,3),(6+i*3.8,67,z,3),(4+i*3.3,54,z+1,2.7),(8+i*2,43,14,2),(5+i*2,30-i*2,14,0)],wood if i%2 else bark,5)
                for i in range(3):mushroom((16+i*2,69+i*6,11-i*3),3+i*.53,-21)
        flower((0,59,24),2.5)
    elif court:
        lat([(61,21,18),(65,25,20),(78,25,19),(81,23,18)],[gold,lapis,copper],12)
        for s in S:
            with flip(s):
                for i in range(3):
                    box((9+i*4,69+i*2,19-i*2),(3,12,2),gold,.7,(0,23,-23))
                sandfall((21,68,9),33,1.35)
                box((13,58,-17),(6,39,4),lapis,.8,(0,0,-19))
        for z in [-19,21]:
            with b.at((0,65,z),(0,180 if z<0 else 0,0)):
                disc(O,10,4,copper);disc((0,0,2),8,2,gold);disc((0,0,3.5),5,1,amber,10,1.3)
    else:
        for s in S:
            with flip(s):
                for z in [-1,1]:
                    path([(12,41,z*11,3.6),(10,58,z*18,3.6),(17,75,z*16,4),(18,82,z*6,4)],fur,6)
                    box((12,61,z*19),(8,7,3),brass,.85,(0,0,-16))
                for i in range(4):
                    frost((6+i*3,73,17-i),(10+i*4,54+i*3,23-i),4)
        sigil((0,60,20),9,teal)
        crest((0,69,-18),12,12,5,blue,bronze)
    with lo():gem((0,62,21),(7,10,4),glow,1.4)
    part('head',(0,79,14))
    with b.at((0,82,15)):
        if court:
            lat([(-6,5,6,0,3),(-1,8,8,0,3),(9,9,9),(14,7,7)],[copper,sand,cream],8,sq=.55)
            lat([(9,11),(11,12),(15,11),(18,10)],[copper,lapis,gold],8)
            for s in S:
                box((s*8,3,3),(5,20,9),lapis,1.3,(0,0,s*12))
                box((s*4,5,11),(7,1.7,2),amber,0,(0,10*s,12*s),1.38)
                sandfall((s*8,2,7),16)
            crest((0,1,11),1.6,5,3,cream,gold)
            box((0,-5,9),(4,8,4),copper,.6)
        else:
            orb((0,2,3),(11,10,10),c,9)
            crest((0,1,11),9,9,4,bark if wet else night,t)
            for s in S:
                orb((s*4,3,13.3),(2,3,1.4),mint,6,1.4,3) if wet else box((s*4,3,13.3),(6,1.9,1.5),glow,0,(0,0,14*s),1.38)
                for i in range(3):
                    thorn((s*(2+i*3),-1,12-i),(s*(1+i*3),-12+3*i,15),2.25,bone if wet else ice)
            if wet:
                mushroom((0,9,1),8,22)
                mushroom((-7,7,1),3,26)
            else:
                orb((0,8,2),(12,6,11),snow,9,0,3)
                for s in S:frost((s*6,5,10),(s*13,9,11),3)
        with lo():
            gem((0,4,3),(13,15,13),c if wet else d,0,6)
            gem((0,3,13),(7,3,2),glow,1.45)
    for s in S:
        part('arm_'+lr(s),(x*s,72,0))
        with flip(s),b.at((x,0,0)):
            joint((0,72,0),9)
            lat([(17,8),(27,11),(47,9),(51,7),(62,10),(73,9)],[c,d,t,c,d],8)
            lat([(24,11),(28,14),(43,15),(46,14)],[t,a,t],8,sq=.6)
            with lo():
                lat([(11,13),(39,14),(54,8),(72,16),(85,10)],[d,a,c,d],5)
            if court:
                box((0,73,0),(24,22,27),sand,3)
                for y,w,col in [(66,24,gold),(79,26,lapis),(83,27,gold)]:
                    box((0,y,0),(w,4,w+2),col,1)
                sandfall((8,67,8),26,1.7)
                sandfall((2,48,11),22,1.2)
                for y,w,h,col in [(11,35,6,sand),(15,33,3,gold),(24,28,16,cream),(33,32,4,copper),(38,35,6,sand)]:
                    box((2,y,1),(w,h,w),col,1.2)
                for i in (-1,0,1):
                    box((2+i*8,24,15),(4,14,3),clay,.7)
                    box((2+i*8,24,-13),(4,14,3),clay,.7)

                with b.at((16,24,1),(0,90,0)):
                    disc(O,7,2,lapis);disc((0,0,1.3),4,1,amber,10,1.23)
                with lo():box((2,24,1),(34,29,34),sand)
            else:
                orb((3,72,0),(17,17,18),bark if wet else iron,9,0,5)
                for i in range(4 if wet else 5):
                    u=i*2.4
                    p=(4+11*cos(u),71+2*i+4*s if wet else 77+2*i,10*sin(u))
                    orb(p,(12,10,12),moss if wet else steel,6,0,4)
                    orb(np.array(p)+(0,6,0),(11,5,11),moss if wet else snow,6,0,3)
                if wet:
                    for i in range(4):
                        path([(3+i*4,81,-9,2.6),(7+i*4,78,9,3),(4+i*4,68,14,2),(8+i*3,48+i*3,16,0)],wood,5)
                    mushroom((12,81+4*s,4),6,-18)
                    mushroom((21,77+4*s,1),3,-31)
                else:
                    for i in range(4):frost((1+5*i,78,13),(6+5*i,54+i*3,18),4)
                    lat([(56,11),(61,13) ],fur,8)
                orb((1,21,1),(13,13,13),c,8)
                if s>0:
                    for i in range(4):crest((-8+6*i,19,12-abs(i-1.5)),3.3,10,6,d,t)
                elif wet:
                    with b.at((7,21,11),(0,20,0)):
                        hoop(O,13,7,steel,16,8)
                        hoop((0,0,6),13,1.2,ash,16,4)
                        for ang in radial(12):
                            with b.at(r=(0,0,ang)):box((0,14,6.42),(1,8,1),iron,0,(0,0,18))
                        disc((0,0,-2),6,2,mint,9,1.3)
                        with lo():disc(O,20,12,steel,8)
                else:
                    with b.at((7,22,10),(0,0,12)):
                        box((0,6,0),(8,39,9),iron,1.5)
                        box((0,15,0),(31,6,10),bronze,1)
                        hoop((0,26,0),6,2.4,brass,10)
                        for j in S:
                            with flip(j):
                                plate([(-2,-13),(4,-16),(19,-9),(23,4),(11,-4)],0,9,steel,ice)
                                thorn((16,-6,1),(25,10,1),6,ice)
                        sigil((0,-6,5),6,teal)
                        with lo():box((0,-6,0),(44,15,10),iron)

def quadruped():
    beetle=who=='scarab';big=who=='mother'
    c,d,t,a=(lapis,copper,gold,clay) if beetle else (bark,wood,moss,bone) if big else (night,ice,bronze,blue)
    width=22 if big or beetle else 13
    span=34 if big else 19 if beetle else 25
    z0=span+14
    part('body',(0,46,0))
    with b.at((0,46,0),(90,0,0)):
        lat([(-z0-4,6,8),(-span,width,15),(-span*.36,width*.7,10),(6,width*.81,13),(span,width,19),(z0,11,12)],[c,d,c,c,a],10)
        with lo():lat([(-z0,8,8),(-span,width,14),(0,width*.8,11),(span,width,18),(z0,11,12)],[c,d,c,d],5)
    joint((0,49,z0),9)
    joint((0,46,-z0),6)
    for s in S:
        for f in S:joint((s*width,46,f*span),8)
    if beetle:
        lat([(32,19,27),(42,25,32),(51,26,31),(56,21,21)],[copper,gold,lapis],10)
        disc((0,62,1),20,6,copper,18)
        disc((0,62,5),17,4,amber,18,1.24)
        hoop((0,62,8),15,1.5,gold,16)
        burst((0,62,7.5),14,sun,1.14)
        disc((0,62,-3),15,3,gold,16)
        with lo():disc((0,62,1),20,7,amber,8,1)
        for s in S:
            with flip(s),b.at((16,49,9),(-27,0,-31)):
                lat([(-5,8,14),(3,13,19),(32,13,16,0,-7),(46,8,11,0,-10),(53,1,2,0,-14)],[gold,lapis,cobalt,lapis],8,sq=.73)
                path([(0,1,19,1.6),(0,32,9,1.6),(0,46,1,1.5),(0,53,-13,.7)],gold,5)
                path([(0,1,-19,2),(0,32,-23,2),(0,45,-21,1.6),(0,53,-14,.7)],copper,5)
                crest((0,22,12),6,11,4,copper,gold)
                with lo():lat([(0,12,18),(31,14,16,0,-7),(54,0,0,0,-13)],lapis,5)
    elif big:chapel()
    else:
        # Ice pennants torn backwards by the run
        for i in range(6):
            z=29-11*i;h=29-i*3+4*(i%2)
            with b.at((0,55,z),(0,90,0)):
                plate([(-4,0),(6,0),(15,h),(3,h-5)],0,5,blue,ice)
                plate([(8,h*.55),(14,h),(32,h-4),(19,h*.56)],0,3,ice,snow)
                with lo():plate([(0,0),(6,0),(28,h-4),(6,h)],0,6,ice)
        for s in S:
            with flip(s):
                for i in range(3):
                    frost((9,56,19-10*i),(14,43,3-10*i),5)
        sigil((0,42,z0),7,teal)
    for f in S:
        for s in S:
            x=width+(7 if big else 5 if beetle else 3)
            h=47 if f>0 else 44
            part('leg_'+('f' if f>0 else 'b')+lr(s),(s*x,h,f*span))
            with flip(s),b.at((x,0,f*span)):
                joint((0,h,0),6)
                if beetle:
                    rr=[(0,47,0,8),(14,55,4*f,7),(22,50,7*f,6),(31,17,13*f,5),(28,0,18*f,0)]
                    path(rr,[copper,lapis,gold,clay],7)
                    thorn((20,50,7*f),(32,61,10*f),6,lapis)
                    crest((21,50,7*f+5),6,9,3,lapis,gold)
                    sandfall((10,51,4*f),29,1.6)
                    with lo():path(rr[::2],copper,4)
                else:
                    w=10 if big else 7
                    j=-10 if f<0 else 1
                    lat([(4,4,5,1,j),(13,4,4,1,j-4),(27,5,6,0,j-4),(39,w,10,0,4),(49,w,10),(56,w*.7,7)],[c,a,c,d,c],8)
                    lat([(12,4.8,5,1,j-4),(15,6,6,1,j-4),(24,5.8,7,0,j-4)],[t,d],7)
                    orb((0,49,0),(w+1,11,11),d,8)
                    if big:treeleg(j,f,s)
                    else:
                        orb((1,6,j+2),(5,4,9),blue,7,0,3)
                        with b.at((1,0,j),(0,90,0)):
                            plate([(-16,8),(-10,0),(10,0),(14,5),(-8,4)],0,2.8,ice,snow)
                            thorn((-10,2,0),(-20,10,0),2,teal,4,1.1)
                        frost((0,49,-4),(3,56,-17),5)
                    with lo():
                        lat([(1,w*.61,10,1,j+1),(19,w*.64,6,1,j-4),(45,w,11),(60,6,7)],[a,c,d],4)
                        if not big:box((1,1.5,j),(3,3,31),ice)
    part('head',(0,49,z0))
    with b.at((0,49,z0)):
        joint(O,8)
        if beetle:
            orb((0,0,8),(19,14,15),lapis,10)
            crest((0,2,20),13,13,6,cobalt,gold)
            disc((0,4,24),5,3,amber,10,1.45)
            for s in S:
                with flip(s):
                    rr=[(11,-4,10,6),(26,-10,25,6),(26,-3,39,5),(10,14,48,0)]
                    path(rr,[copper,gold,copper],8)
                    thorn((26,-6,32),(16,-4,36),3.5,gold)
                    path([(8,7,11,2),(14,16,25,1.4),(22,19,29,.5)],copper,5)
                    gem((22,19,29),2.8,amber,1.15)
                    with lo():path(rr,copper,4)
            with lo():gem((0,0,9),(19,15,15),lapis)
        elif big:elder()
        else:
            lat([(-9,6,11,0,7),(0,11,13,0,8),(10,9,11,0,4),(15,4,6)],[night,blue,ice])
            path([(0,-2,10,7),(0,-5,22,5),(0,-3,26,3)],[ice,night],7)
            path([(0,-6,8,5),(0,-12,22,2.5)],blue,6)
            for s in S:
                with flip(s):
                    thorn((6,9,5),(12,26,-2),5.5,ice)
                    thorn((6,9,8),(11,21,2),2.5,night)
                    frost((8,2,10),(16,0,-10),6)
                    box((6,3,16),(7,2.4,3),teal,0,(0,24,18),1.5)
                    thorn((4,-4,20),(4,-13,21),1.9,snow)
                    with lo():thorn((6,7,5),(12,26,-2),6,ice,4)
            with lo():
                gem((0,2,7),(14,15,16),blue)
                gem((0,-4,19),(8,8,11),ice)
    part('tail',(0,46,-z0))
    with b.at((0,46,-z0)):
        if beetle:
            crest((0,0,-2),12,14,11,lapis,copper)
            disc((0,1,-8),7,3,gold)
            sandfall((0,-7,-6),23,1.6)
            with lo():gem(O,(12,14,10),lapis)
        else:
            rr=[(0,0,0,6),(0,3,-12,8),(4,-7,-27,10),(9,-13,-39,6),(11,-10,-51,0)]
            path(rr,[c,d,a,d],8)
            if big:
                for i in range(9):
                    p=cos(i*2.4)*7;q=sin(i*2.4)*8
                    path([(p,0,0,3),(p,5+q,-16,3.4),(4-p,-7+q,-30,3),(10-p,-15,-42,2),(10-p*2,-6+q,-55,0)],wood if i%2 else moss)
                    if i%2:lantern((p+7,-10+q,-34),1)
            else:
                for i in range(3):frost((i*3,2-4*i,-12-i*6),(i*4,7-6*i,-34-i*7),5)
            with lo():path(rr,d,5)

def flyer():
    wild=who=='wisp'
    y=90
    part('eye',(0,y,0))
    with b.at((0,y,0)):
        if wild:
            lat([(-28,3),(-18,14),(-6,20),(9,17),(21,7),(27,0)],[bark,plum,violet,moss,vine],10)
            for a in radial(8):
                with b.at(r=(0,a,0)):
                    path([(0,-26,0,2),(0,-15,16,2.8),(0,5,18,3),(0,18,11,2),(0,27,0,0)],wood,5)
            crest((0,-7,18),15,18,6,ink,ivory)
            orb((0,0,22),(10,9,5),mint,9,1.5)
            gem((0,0,27),(2.1,8,1),ink)
            for s in S:
                with flip(s):
                    path([(0,-27,7,3),(10,-20,18,3),(16,-10,12,3),(18,3,6,1)],bone)
                    for i in range(3):thorn((3+4*i,-23+3*i,19),(3+4*i,-13+2*i,23),2,bone)
        else:
            lat([(-29,0),(-10,17),(3,22),(18,14),(29,0)],[copper,lapis,cobalt,azure],8)
            for s in S:
                with flip(s):
                    path([(0,-29,0,1.4),(12,-10,12,2),(16,3,16,2),(10,18,10,2),(0,29,0,1)],gold,5)
            sigil((0,1,22),11,amber,gold)
            hoop(O,26,1.4,gold,18,5,0,(68,0,19))
        with lo():
            gem(O,(22,29,22),plum if wild else lapis,0,7)
            gem((0,1,22),(9,12,4),glow,1.45)
    part('ring',(0,y,0))
    with b.at((0,y,0)):
        if wild:
            hoop((0,0,-7),(32,34),2.7,wood,14,6)
            for s in S:
                with flip(s):
                    rr=[(12,-28,-6,3),(32,-8,-6,4.5),(44,9,-5,3.8),(40,26,-4,3.2),(52,42,-5,0)]
                    path(rr,[bark,wood,rootwood,bone],7)
                    path([(42,18,-4,3),(30,28,-6,2.3),(31,54,-4,0)],ivory)
                    path([(42,6,-5,3),(55,12,-4,2),(63,29,-2,0)],bone)
                    thorn((32,32,-5),(21,42,-4),2.6,bone)
                    for i in range(3):
                        with b.at((35+i*9,9+8*i,-2),(0,0,i*36)):gem(O,(3,6,3),violet,1.1)
                    mushroom((29,-9,-5),3.4,-41)
                    thorn((23,-23,-5),(46,-18,1),5,moss)
                    with lo():
                        path(rr,wood,4)
                        thorn((41,14,-3),(31,54,-4),4,bone)
                        thorn((43,7,-3),(63,29,-2),4,bone)
            with lo():hoop((0,0,-6),33,3,wood,9,3)
        else:
            for i,a in enumerate(radial(12)):
                with b.at(r=(0,0,a)),b.at((0,43,-3),(16*(-1)**i,12,0)):
                    h=16 if i%3==0 else 11
                    v=[(-8,-5),(-6,7),(0,h),(6,7),(8,-5),(0,-11)]
                    plate(v,0,4,copper,gold)
                    with b.at(k=.81):
                        plate(v,2.6,2,azure if i%2 else ice,gold)
                        plate([(-5,4),(1,9),(4,7),(-5,-4)],3.68,.33,snow)
                    gem((0,-11,1),2.4,amber,1.26)
                    with lo():plate(v,0,5,ice)
            hoop((0,0,-5),41,.64,gold,24,4)
    part('veil',(0,y-23,-19))
    with b.at((0,y-23,-19)):
        for s in S:
            with flip(s):
                if wild:
                    for i in range(2):
                        with b.at((2,-1,-7-i*4),(0,0,-i*22)):
                            plate([(0,0),(38,-4),(51,-19),(31,-26),(13,-19)],0,4,plum if i else vine,ivory)
                            plate([(1,-1),(36,-8),(42,-15),(19,-12)],2.2,.6,violet,None,.5)
                            disc((32,-17,2.5),5,1,bone,8);disc((32,-17,3.2),3.5,1,plum,7)
                            with lo():plate([(0,0),(40,-3),(51,-19),(26,-25)],0,4,plum)
                else:sandfall((10,0,5),30,1.6)
                for i in range(4):
                    h=41-i*5
                    rr=[(i*4,4,-4,3),(i*7,-14,1,4),(i*8-3,-h+8,4,3),(i*8,-h,0,0)]
                    path(rr,[vine,moss,bud] if wild else [copper,gold,cream],5)
                    if not wild:
                        for j in range(3):
                            with b.at((i*6,-6-j*9,4),(0,0,8*i)):
                                plate([(-3,3),(3,3),(3,-3),(0,-6),(-3,-3)],0,1,brass if j%2 else gold)
                    if i%2==0:
                        with lo():path(rr,moss if wild else gold,3)

joints={};stats={};raw={};record={}
def count(k):return sum(len(d['p']) for d in k.get('s',[]))
def gather(k,key):return np.concatenate([d[key] for d in k['s']])
def build(name):
    global who,parts,glow,b
    who=name;parts={}
    glow=teal if name in groups['rimebound']+['winter'] else mint if name in groups['overgrown']+['mother'] else amber
    if name in beasts:quadruped()
    elif name in air[:2]:flyer()
    elif name in ['rime','bramble','usher']:sentinel()
    elif name in ['drift','plinth','bogback']:giant()
    else:globals()[name]()
    embellish(name)
    refinement(name)
    clearance(name)
    far_markers(name)
    pts=np.concatenate([gather(obj.k,'p') for obj,p in parts.values()]).reshape(-1,3)
    L=pts.min(0);U=pts.max(0)
    unit=heights[name]/(60 if name=='skate' else U[1]-L[1] if name in air else U[1])
    joints[name]={}
    total=B()
    costs=[]
    for key,(obj,p) in parts.items():
        joints[name][key]=(p*unit).round(6).tolist()
        for k in (obj.k,obj.detv,obj.farv):
            for d in k.get('s',[]):
                if k is obj.farv:total.k.setdefault('s',[]).append(dict(d,p=d['p']*unit,c=d['c'].copy(),uv=d['uv']*unit))
                d['p']=(d['p']-p)*unit;d['uv']=d['uv']*unit
        costs.append((count(obj.k)+count(obj.detv),count(obj.farv)))
    cost,far=map(int,np.sum(costs,0))
    print(name,cost,far,costs,'range',(L*unit).round(2),(U*unit).round(2),flush=True)
    parts['all']=(total,np.zeros(3))
    stats[name]=(cost,far,(U-L)*unit)
    saving=not {'draft','reuse'}&set(args) and ('update' not in args or name in args)
    if saving:
        assert cost<=limits[name]*2.2 and far<=(4000 if name in lords else 900)
        horizon(total,name)
    for key,(obj,p) in parts.items():
        if saving:
            obj.save('fo_'+name+'_'+key,heights[name]*.09,14,ground=key.startswith('leg') or key=='all')
        for level,k in [('mesh',obj.k),('det',obj.detv),('far',obj.farv)]:
            if count(k):
                raw[name,key,level]=(gather(k,'p'),gather(k,'c'),gather(k,'u2'))
def main():
    choices=names if 'update' in args else [name for name in names if name in args] or names
    for name in choices:
        build(name)
        if 'motion' in args:motion(name)
    if 'draft' not in args:
        for name in choices:validate(name)
        if len(choices)==14:notes()
    if any(opt in args for opt in ['review','turn','line','play','proof']):review(choices)

def pose(name,mode='rest',u=1):
    j={k:np.array(v) for k,v in joints[name].items()}
    data={k:(v,np.eye(3)) for k,v in j.items()}
    if mode=='rest':return data
    stroke=mode=='stroke'
    m=0 if stroke else ['wind','blow','stagger','sweep'].index(mode)
    def R(x=0,y=0,z=0):return rot(x*u,y*u,z*u)
    if name in air:
        data['eye']=(j['eye'],R([4,-5,5,0][m],[8,0,-10,0][m]))
        data['ring']=(j['ring'],R(0,0,[26,79,-21,0][m]))
        data['veil']=(j['veil'],R([9,-8,9,0][m],0,[6,0,-6,0][m]))
    else:
        dog=name in beasts
        A=R(*([(-8,9,0),(9,0,0),(-7,-10,5),(0,16,0)] if dog else [(-14,-14,0),(30,0,0),(-18,8,-9),(0,26,0)])[m])
        if stroke:A=rot(-14+44*u,-14*(1-u),0)
        o=j['body']
        for key,p in j.items():
            q=o+A@(p-o);D=A
            s=1 if key.endswith('l') else -1
            if key.startswith('leg'):
                if not dog:continue
                front=key.startswith('leg_f')
                D=R(([-42,18,25,-15] if front else [21,39,-22,8])[m]*.86+8*s,0,6*s)
            elif key.startswith('arm'):
                hit=s==(-1 if name!='usher' else 1)
                bulk=name in ('plinth','drift','bogback','winter','sunken')
                arc=8 if bulk else 21
                D=A@R(*([(-175,0,s*5),(-98,0,s*6),(-49,s*5,s*9),(-91,-s*arc,0)] if hit else [(-38,0,s*18),(-23,0,s*16),(8,0,s*21),(-93,s*(12 if bulk else 32),0)])[m])
                if stroke:D=A@rot(-175+77*u,0,s*(5+u)) if hit else A@rot(-38+15*u,0,s*(18-2*u))
            elif key=='head':D=A@R([8,-14,-8,0][m],[6,0,-12,0][m])
            elif key=='tail':D=A@R(0,[14,-7,12,0][m])
            data[key]=(q,D)
        if 'arrow' in j:
            q,D=data['arm_r'];data['arrow']=(q+D@(j['arrow']-j['arm_r']),D)
    return data

def assembly(name,mode='rest',yaw=0,lod=False):
    aa=[];cc=[];ee=[]
    for tag,(p,A) in ({'all':(np.zeros(3),np.eye(3))} if lod else pose(name,mode)).items():
        for lev in ['mesh','det']:
            if (name,tag,lev) not in raw:continue
            t,c,v=raw[name,tag,lev]
            aa.append((t@A.T+p)@rot(0,yaw).T)
            cc.append(c);ee.append(v)
    return tuple(np.concatenate(k) for k in (aa,cc,ee))
def studio():
    global sc,cam,world,key,rim,ground,mat
    for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.max_bounces=1
    sc.cycles.use_denoising=True
    sc.render.threads_mode='FIXED';sc.render.threads=10;sc.render.use_persistent_data=True;sc.render.resolution_percentage=100
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.compression=20
    def obj(data):
        o=bpy.data.objects.new('Proof',data);sc.collection.objects.link(o);return o
    cam=obj(bpy.data.cameras.new('Lens'));sc.camera=cam
    cam.data.clip_end=800;cam.data.sensor_fit='HORIZONTAL'
    sc.world=bpy.data.worlds.new('Studio');sc.world.use_nodes=True
    world=sc.world.node_tree.nodes['Background']
    key=obj(bpy.data.lights.new('Key','SUN'));key.rotation_euler=(.91,0,-.7);key.data.angle=.18
    rim=obj(bpy.data.lights.new('Edge','SUN'));rim.rotation_euler=(-1.3,0,-.88);rim.data.angle=.21;rim.data.color=(.54,.82,1)
    bpy.ops.mesh.primitive_plane_add(size=1800,location=(0,0,-.009))
    ground=bpy.context.object
    g=bpy.data.materials.new('Floor');g.use_nodes=True
    g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.082,.116,.166,1)
    ground.data.materials.append(g)
    mat=bpy.data.materials.new('Wilds');mat.use_nodes=True
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    sh=nodes['Principled BSDF']
    for attr,socket in [('Tint','Base Color'),('Light','Emission Color'),('Metal','Metallic')]:
        v=nodes.new('ShaderNodeVertexColor');v.layer_name=attr
        links.new(v.outputs[0],sh.inputs[socket])
    sh.inputs['Emission Strength'].default_value=2.7;sh.inputs['Roughness'].default_value=.42
def place(data,offset=O):
    p,c,v=data
    mesh=bpy.data.meshes.new('Form')
    V=(p.reshape(-1,3)+offset)[:,[0,2,1]]*[1,-1,1]
    mesh.from_pydata(V.tolist(),[],np.arange(len(V)).reshape(-1,3).tolist())
    rgb=c[...,:3]*(.29+.71*c[...,3:])
    for name,a in [('Tint',rgb),('Light',c[...,:3]*v[...,1:]),('Metal',np.broadcast_to(.58*(v[...,0:1]==21),rgb.shape))]:
        attr=mesh.color_attributes.new(name,'FLOAT_COLOR','POINT')
        attr.data.foreach_set('color',np.c_[a.reshape(-1,3),np.ones(len(V))].astype('f').ravel())
    mesh.materials.append(mat)
    o=bpy.data.objects.new('cast',mesh);sc.collection.objects.link(o)
    return p.reshape(-1,3)+offset
def clear():
    for ob in list(sc.objects):
        if ob.name.startswith('cast'):bpy.data.meshes.remove(ob.data,do_unlink=True)
def shot(title,w,h,f,nite=False):
    key.data.energy=.36 if nite else 4.1;rim.data.energy=1.55 if nite else 3.7
    key.data.color=(.48,.61,1) if nite else (1,.88,.76)
    world.inputs[0].default_value=(.014,.023,.054,1) if nite else (.38,.49,.69,1)
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.cycles.samples=f
    sc.render.filepath=str(pic/(title+'.png'))
    bpy.ops.render.render(write_still=True)
def ortho(w,h,y,span,angle=.09):
    cam.data.type='ORTHO';cam.data.ortho_scale=span
    cam.location=(0,-70,y+70*np.tan(angle));cam.rotation_euler=(pi/2-angle,0,0)
def lineup(group,items,lod=False,turn=False):
    arr=[]
    for name in items:
        for angle in ([0,88,158] if turn else [(-28 if name not in beasts else -56)]):
            arr.append(assembly(name,yaw=angle,lod=lod))
    H=max(a[0][...,1].max() for a in arr)
    if not turn:
        post=B();post.box((0,.9,0),(.13,1.8,.13),'paint',color(brass))
        post.box((0,1.76,0),(.38,.08,.14),'paint',color(gold),emit=.65)
        arr.insert(0,tuple(gather(post.k,k) for k in ['p','c','u2']))
    gap=H*(.065 if turn else .105)
    W=sum(np.ptp(a[0][...,0])+gap for a in arr)
    x=-W*.5+gap*.5
    for a in arr:
        place(a,(x-a[0][...,0].min(),0,0))
        x+=np.ptp(a[0][...,0])+gap
    W+=gap;hh=H*1.24
    px=(1380 if turn else 2340) if 'draft' not in args else (980 if turn else 1480)
    py=int(px*hh/W)
    ortho(px,py,H*.5,W,.068)
    shot(group+('_far' if lod else ''),px,py,3 if 'draft' in args else (4 if turn or lod else 7))
    clear()
def review(choices):
    studio()
    if 'review' in args or 'line' in args:
        for group,items in groups.items():
            if set(items)<=set(choices) and ('update' not in args or set(items)&set(args)):
                for lod in (False,True):lineup(group,items,lod)
    for name in choices:
        if 'update' in args and name not in args:continue
        if 'review' in args or 'turn' in args:lineup(name,[name],turn=True)
        if 'review' in args or 'play' in args:combat(name)

def hearth():
    with b.at((0,74,-11)):
        box((0,-1,0),(42,4,36),fur,.9)
        box((0,9,0),(34,19,26),wood,.8)
        for i in range(7):
            y=1+i*2.6
            for s in S:
                rod((-18,y,12.7*s),(18,y,12.7*s),1.55,rootwood if i%2 else wood,7)
                rod((16.5*s,y,-14),(16.5*s,y,14),1.51,rootwood,7)
        plate([(-17,17),(17,17),(0,31)],0,26,rootwood)
        for s in S:
            with flip(s):
                with b.at((11,23,0),(0,0,-36)):
                    box(O,(29,3.1,36),night,.8)
                    box((0,2,0),(29,3.7,36),snow,1.2)
                    for z in [-17,17]:
                        box((0,-1,z),(29,3,2),bronze,.4)
                for i in range(9):
                    z=-16+i*4
                    frost((23,15,z),(23,9-5*sin(i*1.7)**2,z),1.25)
                rod((16,0,15),(16,21,15),1.5,bronze)
                for z in [-1,1]:
                    with b.at((0,0,15*z)):
                        box((9,9,0),(12,12,2),deep,.56)
                        box((9,9,1.14*z),(9.6,9,1),amber,.4,e=1.2)
                        box((9,9,2*z),(1,11,1),wood)
                        box((9,10,2*z),(11,1,1),wood)
                        box((9,3,2*z),(13,1.4,3),snow,.54)
                        box((9,16,z),(13,1.4,3),snow,.54)
                with b.at((18,9,0),(0,90,0)):
                    box(O,(14,12,2),deep,.5)
                    for i in [-4,0,4]:box((i,0,1),(3,8,1),amber,.3,e=1.13)
        for z in [-1,1]:
            with b.at((0,22,14*z),(0,180 if z<0 else 0,0)):
                disc(O,4.2,2,deep)
                hoop((0,0,1),3.9,.63,brass)
                disc((0,0,1),3,1,sun,12,1.36)
                box((0,0,1.67),(1,7,1),wood);box((0,0,1.67),(7,1,1),wood)
        box((-12,28,-6),(6,20,6),iron,.6)
        for y in [24,29,35,38]:box((-12,y,-6),(7.4,1.6,7.4),snow if y==38 else steel,.4)
        for i in range(3):
            rod((-18+i*5,0,-16),(-18+i*5,6,-16),.7,bronze)
        # Porch lamp on the high side
        rod((-17,17,16),(-23,17,16),.6,brass)
        rod((-22,17,16),(-22,14,16),.31,brass)
        with b.at((-22,12,16)):
            lat([(-3,1),(-2,2.1),(2,2.3),(3,1)],bronze)
            orb(O,2.56,amber,8,1.3)
            for s in S:rod((s*2,-2,1),(s*2,2,1),.32,brass)
        with lo():
            box((0,9,0),(35,19,26),wood)
            plate([(-24,15),(0,34),(24,15)],0,36,snow)
            box((-12,28,-6),(7,21,7),iron)
            for z in S:
                for s in S:box((s*9,10,15*z),(10,10,3),amber,e=1.3)
                disc((0,22,18*z),3,2,sun,6,1.22)
def winter():
    greaves(11,29,10,night,blue,bronze,iron,True)
    part('body',(0,31,0))
    lat([(24,18,14),(30,21,16),(38,17,13),(50,22,19),(66,27,21,0,3),(74,23,20),(78,14,15)],[night,blue,night,fjord,blue,iron],14)
    lat([(19,23,19,0,-5),(21,24,20,0,-5),(25,23,19,0,-5),(38,17,15),(41,17,15)],[bronze,fur,night,bronze],14)
    for i,a in enumerate(radial(18)):
        with b.at(r=(0,a,0)):
            frost((0,40,15),(0,14+6*sin(i*2.1),25),4.3)
            if 2<i<16:
                frost((0,59,18),(0,81+6*cos(i),32),6)
    for s in S:
        joint((s*11,30,0),7);joint((s*29,62,3),(13,6,7))
        with flip(s):
            path([(11,31,13,3.1),(14,48,18,3.5),(20,63,18,4),(20,72,5,4),(20,68,-19,4),(10,33,-13,3)],fur,8)
            for i in range(4):
                box((15+i,48+i*4,20),(7,2.2,3.3),bronze,.5,(0,8,-14))
            for i in range(5):
                orb((16+i*2,69+i%2*3,12-7*i),(9,7,9),snow if i%2 else ice,8)
        with lo():
            frost((s*16,52,0),(s*27,84,-16),10)
    sigil((0,42,20),8,teal)
    joint((0,66,20),10)
    hearth()
    with lo():
        lat([(20,22,17),(41,18,14),(64,30,23),(75,22,21)],[night,blue,ice],8)
        gem((0,42,21),(5,8,4),teal,1.2)
    part('head',(0,66,20))
    with b.at((0,66,23),(12,0,0)):
        lat([(-10,10,9),(0,15,14),(10,14,12),(16,11,11,0,-4),(19,4,5,0,-9)],[iron,night,blue,snow],12)
        orb((0,0,10),(12,12,6),ink,12,0,6)
        hoop((0,1,10),(13,14),3.4,fur,18,7)
        for i,u in enumerate(np.linspace(-1.9,1.9,17)):
            with b.at((13*sin(u),1+14*cos(u),10),(0,0,-np.degrees(u))):
                orb(O,(4.3,5,4.6),tan if i%2 else fur,7,0,3)
                thorn((0,0,1),(0,4,6),3.2,snow,6)
        for s in S:
            with flip(s):
                with b.at((5,2,15.7),(0,17,15)):
                    orb(O,(4,1.26,1.1),teal,8,1.65)
                    crest((.4,3,.3),5,2,3,ice,snow)
                    thorn((2,3,0),(10,8,-1),2,snow)
                for i in range(6):
                    x=1+i*2.1;z=17-5*(i/5)**2
                    path([(x,-3,z,2.6),(x+2,-9,z+2,3),(x*.84,-19+1.9*i,z+3,2),(x*.7,-29+i*3.3,z+6,0)],[blue,fjord,ice],6)
                    frost((x,-3,z+2),(x*.6,-24+i*3,z+8),1.8)
                path([(1,-3,19,2),(7,-5,20,2.8),(12,-4,17,2),(17,0,15,0)],snow,6)
                with lo():
                    gem((5,2,16),(4,2,1.8),teal,1.5)
                    frost((5,-3,16),(3,-28,22),7)
        plate([(-2.5,-4),(0,4),(2.5,-4),(0,-7)],18,6,blue,ice)
        with lo():
            orb((0,2,1),(17,18,16),night,8)
            hoop((0,1,10),14,4,tan,10,4)
    for s in S:
        part('arm_'+lr(s),(s*40,62,2))
        with flip(s),b.at((40,0,2)):
            joint((0,62,0),8)
            path([(0,62,0,10),(1,48,1,9),(0,41,3,8),(2,27,7,10),(2,21,8,7)],[night,fur,blue,iron],10)
            orb((0,63,0),(14,14,16),fjord,10)
            for i in range(7):
                u=i*2.4
                p=(4+9*sin(u),66+i%3*2,11*cos(u))
                orb(p,(9,10,9),ice,7)
                orb(np.array(p)+(0,7,0),(9,6,10),snow,7)
            for i in range(9):
                u=i*.6
                frost((14*sin(u),67,15*cos(u)),(18*sin(u),45+i%3*4,19*cos(u)),4.3)
            with b.at((2,32,6),(-14,0,0)):
                lat([(-10,9),(-8,11),(-6,11),(3,13),(7,13),(8,12)],[fur,brass,blue,bronze,brass],12)
                for a in radial(10):
                    with b.at(r=(0,a,0)):
                        crest((0,0,12),3.66,6,2.5,fjord,ice)
                        gem((0,0,13.6),(1,2,1),snow)
            orb((2,19,10),(10,10,10),iron,10)
            for i in range(4):
                with b.at((-5+4.8*i,16,17-abs(i-1.5)),(12,6*i-10,0)):
                    box(O,(4.5,12,6),fjord,1.2)
                    frost((0,4,2),(0,-8,4),2.3)
            if s<0:
                with b.at((7,0,13),(0,0,-9)):
                    path([(-10,19,-3,5),(-4,19,0,6),(1,21,0,5)],ice,8)
                    for i in range(4):frost((-9,16+2.6*i,3),(3,18+2.6*i,5),2.2)
                    with lo():rod((-11,19,0),(0,21,0),6,ice)
                    rr=[(0,3,0,4),(-2,22,0,4.6),(1,47,1,3.4),(-1,73,0,3),(3,88,-2,2),(2,105,0,0)]
                    path(rr,wood,10)
                    for i in range(7):
                        u=i*2.4
                        path([(x+cos(u)*r,y,z+sin(u)*r,.66 if r else 0) for x,y,z,r in rr],rootwood,4)
                    for i in range(8):
                        with b.at((0,48+6*i,0),(0,i*137,0)):
                            path([(0,0,0,2),(7,3,1,1.3),(13,6,2,0)],wood)
                            if i>=3:
                                frost((8,4,2),(11,-7,2),2.7)
                                orb((7,5,1),(7,2,4),snow,7,0,3)
                    for y in [6,31,43,70,74]:
                        with b.at((0,y,0)):lat([(-1,5),(1,5)],bronze)
                    for a in radial(6):
                        with b.at(r=(0,a,0)):frost((0,70,3),(0,91+8*cos(a),9),4)
                    sigil((0,80,6),7,teal)
                    with lo():
                        path(rr,wood,6)
                        for j in S:frost((0,70,0),(12*j,92,0),6)
            with lo():
                lat([(10,10,10,2,10),(32,13,12,2,6),(48,9),(63,19),(79,12)],[iron,blue,fjord,snow],7)

def sunwheel():
    with b.at((0,82,-30)):
        # Eroded sun, with opposed long and short rays
        disc(O,29,4,copper,48)
        for z in S:
            with b.at(r=(0,180 if z<0 else 0,0)):
                disc((0,0,2),26,1,lapis,40)
                disc((0,0,3),19,1,brass,32)
                hoop((0,0,3),28,1.7,gold,48,6)
                hoop((0,0,3),22,.6,gold,36,4)
                disc((0,0,4),13,1,amber,24,.87)
                burst((0,0,4.7),21,gold,0,16)
                for a in radial(24):
                    with b.at(r=(0,0,a)):gem((0,25,3),(1.5,2.3,1.1),gold if a%30 else amber,.9 if a%30==0 else 0)
        for i,a in enumerate(radial(24)):
            with b.at(r=(0,0,a)):
                h=39 if i%2 else 46
                plate([(-3.5,28),(-3,33),(0,h),(3,33),(3.5,28)],0,3,brass,gold)
                if not i%2:plate([(-1.4,32),(0,42),(1.4,32)],1.6,.6,amber,None,1.1)
                with lo():thorn((0,27,0),(0,h,0),4,gold,4)
        with lo():
            disc(O,30,6,gold,18)
            for z in S:disc((0,0,z*3.4),23,1,amber,14,.86)
def noonface():
    # A fitted stone cheek on one side. Lost courses expose a faceted light well.
    with b.at((0,93,4),(7,0,0)):
        lat([(-10,4,5,0,2),(-6,8,8),(-1,10,9),(7,10,9),(12,7,7),(14,2,3)],[clay,copper,sand,cream,clay],16)
        for s in S:
            with flip(s):
                path([(9,9,0,4),(12,3,0,4),(12,-10,-2,3),(15,-18,-3,1.6)],[lapis,cobalt,lapis],8)
                for j in range(6):
                    box((11+j*.37,4-j*3,2),(6.3,1.3,5),gold if j%2 else copper,.42)
                hoop((11,-7,5),(2.3,4.5),.73,gold,14,5)
                gem((11,-11,5),(1.6,3,1.3),amber,1.12)
        # Irregular fracture line from temple to chin
        for i,(v,z) in enumerate([([(-1,9),(7,8),(10,3),(3,1),(-3,4)],8),
                                 ([(-3,4),(3,1),(10,3),(9,-2),(0,-4)],8.3),
                                 ([(0,-4),(9,-2),(6,-7),(2,-10),(-2,-8)],7.9)]):
            plate(v,z,3.5,amber,None,1.28)
        for i in range(6):
            with b.at((3,0,9),(0,0,23*i-120)):
                thorn((0,1,0),(0,10+i%3*2,4),1,sun,5,1.22)
        plate([(-9,5),(-2,6),(0,2),(-3,-1),(-9,0)],8.1,3,sand,cream)
        plate([(-9,0),(-3,0),(0,-4),(-2,-9),(-6,-7)],8.1,3,cream,sand)
        plate([(-6,-7),(0,-6),(2,-9),(0,-11),(-3,-10)],8,2.6,sand,cream)
        plate([(-2,3),(0,2),(1,-4),(-2,-3)],10,2,cream,sand)
        plate([(-10,2),(-2,.3),(-3,-.8),(-7,-.3)],9.85,.62,lapis)
        box((-5,.25,10.25),(4.9,.74,.45),amber,0,(0,0,-9),1.47)
        box((-5.7,2.2,9.83),(6.9,.8,.6),deep,.14,(0,0,-12))
        plate([(-5,-5),(-1,-4.5),(.5,-5.8),(-2,-6.2)],9.9,.8,copper)
        crack([(-7,-1,9.72),(-6,-3,9.72),(-7,-4,9.72),(-6,-6,9.72)],.22)
        crack([(-2,8,9.74),(-4,5,9.74),(-3,3,9.74)],.19)
        for i in range(4):sandfall((3.3+1.65*i,-5+i,8),12+4*sin(i),.57)
        lat([(6,11,11),(7,13,12),(10,12,11),(13,13,12),(15,12,11)],[gold,lapis,copper,gold],16)
        for i,a in enumerate(range(-150,181,30)):
            with b.at(r=(0,a,0)):
                h=13+5*cos(radians(a))
                crest((0,h,12),3,7+3*cos(radians(a)),2.1,lapis,gold)
                gem((0,h-2,13.6),(1.3,2.6,1),amber,1.14)
        disc((0,17,12),4,3,gold)
        disc((0,17,14),2.84,1.6,sun,12,1.25)
        with lo():
            lat([(-10,4,6),(-3,10,10),(7,12,11),(14,13,12)],[sand,cream,lapis],8)
            gem((5,0,9),(6,10,3),amber,1.4)
            for i in [-1,0,1]:thorn((i*6,11,7),(i*9,25-abs(i)*6,9),4,gold)
def sunken():
    global b
    greaves(8,51,6.5,lapis,cream,gold,copper,True)
    part('body',(0,52,0))
    lat([(46,11,9),(51,16,10),(57,14,9),(63,10,7),(69,11,8),(76,17,12,0,1),(81,18,10),(85,7,6),(90,5,5)],[clay,sand,lapis,copper,sand,cream,sand,gold],16)
    sunwheel()
    # Overlapping lappets with staggered ends around a split skirt
    for i,a in enumerate(radial(16)):
        # The pleated apron rides on the thighs so planted knees remain covered
        # as the upper body pitches forward. Split on the central seams.
        b=parts['leg_l' if i<8 else 'leg_r'][0]
        with b.at(r=(0,a,0)):
            length=29+10*sin(radians(a))**2+6*(i%2)
            if i in [1,15]:length=22
            if not i:length=41
            bot=55-length
            with b.at((0,55,12),(-15,0,0)):
                v=[(-3.3,0),(3.3,0),(4.4,-length+4),(0,-length),(-4.4,-length+4)]
                plate(v,0,2,lapis if i%2==0 else cobalt,gold,be=.07)
                gem((0,6-length,1),(2.7,4,1),gold)
                gem((0,6-length,2),(1.4,2,1),copper)
                box((0,-length*.43,1.25),(.68,length*.7,.5),brass)
                with lo():plate(v,0,2,lapis)
    b=parts['body'][0]
    for y,w in [(54,16),(59,13),(65,11)]:
        lat([(y-1,w,w*.73),(y,w+1,w*.73+1),(y+1,w,w*.73)],[brass,gold],14)
    joint((0,86,3),5)
    for s in S:
        joint((s*8,49,0),5)
        joint((s*21,79,0),(9,4,4))
        with flip(s):
            for i in range(5):
                box((6+i*2.8,74+i*1.85,13-i*1.82),(3.5,14,3),gold if i%2 else copper,.7,(0,24,-31))
            for i in range(4):
                path([(2,62-i*3,10+i,1),(10,67-i*3,7+i,1),(14,69-i*2,-1,1)],brass,5)
            sandfall((15,55,5),34,1)
    for i in range(3):
        path([(-15,81,6+i,1.2),(0,70-i*3,12+i,1.3),(15,81,6+i,1.2)],lapis if i==1 else gold,6)
    disc((0,72,15),7,3,lapis,18)
    hoop((0,72,17),6.7,.94,gold,18)
    disc((0,72,17),4.9,2,amber,16,1.23)
    burst((0,72,18),6,sun,.76)
    crest((0,54,13),5,9,3,copper,gold)
    with lo():
        lat([(45,14,11),(62,11,9),(78,20,12),(86,7,6)],[lapis,sand,gold],9)
        disc((0,72,15),6,4,amber,8,1.3)
    part('head',(0,86,3));noonface()
    for s in S:
        part('arm_'+lr(s),(s*27,79,0))
        with flip(s),b.at((27,0,0)):
            joint((0,79,0),5.7)
            lat([(31,4),(45,5),(54,4),(60,4.3),(72,6.2),(79,5.7)],[clay,cream,sand,cream,sand],12)
            lat([(70,7),(73,10),(81,11),(85,8),(87,4)],[gold,lapis,copper,gold],12)
            for i in range(3):
                with b.at((4+3*i,79+i,2),(0,0,-26)):
                    crest((0,0,3),4,8,5,lapis,gold)
            for i in range(5):
                y=34+4*i
                lat([(y,5.9+i*.47),(y+1,6.3+i*.47),(y+4,6.2+i*.47)],[gold,copper if i%2 else lapis],12)
            crest((0,43,8),4,9,3,gold,copper)
            gem((0,43,10),(2.3,5,1),amber,1.21)
            sandfall((4,71,4),22,1.1);sandfall((-3,54,4),13,.75)
            orb((0,29,1),(5.7,7,5),sand,10)
            for i in range(4):
                x=-3.6+2.4*i
                path([(x,29,4,1.35),(x,22+abs(i-1),4,1.2),(x,19+abs(i-1),1,.86)],cream,7)
                rod((x,24,4),(x,25.4,4),1.5,gold,8)
            crack([(-1,70,5.9),(1,66,5.6),(-1,64,5.2),(1,61,4.8)],.38)
            with lo():lat([(19,3),(32,6),(51,8),(55,4),(75,9),(86,10)],[cream,lapis,copper,sand,gold],7)
            if s<0:
                with b.at((6,0,3),(0,0,-7)):
                    path([(-11,29,-2,4),(-4,30,-1,4),(0,31,0,5),(0,42,0,3)],copper,9)
                    for i in range(4):box((-2,26+2.5*i,3),(8,2.37,5),gold,.65)
                    with lo():rod((-11,29,0),(0,31,0),4,copper)
                    rod((0,5,0),(0,72,0),2.6,lapis,10)
                    for y in [9,16,26,41,50,54]:
                        with b.at((0,y,0)):lat([(-1,3),(0,4),(1,3)],[copper,gold],10)
                    thorn((0,10,0),(0,1,0),4,gold,8)
                    for j in S:
                        with flip(j):
                            plate([(1,45),(9,52),(13,68),(7,59),(0,55)],0,5,copper,gold)
                            plate([(0,69),(5,73),(9,85),(0,117)],0,6,gold,cream)
                            plate([(.1,74),(4,85),(.1,108)],3.3,1,amber,None,1.51)
                            with lo():plate([(0,49),(12,68),(8,85),(0,117)],0,6,gold)
                    hoop((0,67,0),12,2.2,gold,20,7)
                    disc((0,67,0),8,4,lapis,16)
                    hoop((0,67,3),7,1,gold,18)
                    disc((0,67,3),5,2,sun,16,1.6)
                    with lo():
                        rod((0,1,0),(0,70,0),3,lapis,6)
                        disc((0,67,3),8,4,amber,10,1.36)

def lantern(p,k):
    with b.at(p,k=k):
        path([(0,1,0,.48),(.4,-4,0,.34),(0,-7,0,.32)],vine,5)
        lat([(-13,0),(-11,2.5),(-8,2),(-6,0)],[violet,lilac,violet],7,1.03)
        for a in radial(4):
            with b.at(r=(0,a,0)):
                thorn((0,-7,0),(0,-10,3.3),1.25,moss)
                thorn((0,-11,2),(0,-15,1),1,violet,4,.58)
        gem((0,-14,0),1.28,mint,1.35)
def chapel():
    # Two windows through the nave, set behind the ribs and between the legs.
    for s in S:
        with flip(s),b.at((20,47,0),(0,90,0)):
            v=[(-17,-16),(-17,5),(-13,14),(0,24),(13,14),(17,5),(17,-16)]
            plate(v,0,8,iron,steel)
            with b.at((0,0,4.26),k=.86):plate(v,0,1,plum)
            for i in [-1,0,1]:
                with b.at((9*i,-3,5)):
                    h=12-abs(i)*2
                    plate([(-4,-10),(-4,h-5),(0,h),(4,h-5),(4,-10)],0,.7,violet,None,1.04)
                    plate([(-3,-6),(0,h-3),(3,-6),(0,-9)],.55,.7,mint,None,1.19)
                    for y in (-6,1):box((0,y,1),(8,.86,1),iron)
            disc((0,12,5.8),6.8,2,bark,18)
            hoop((0,12,7),6.2,.8,ivory,18)
            burst((0,12,7),7,mint,1.3,7)
            disc((0,12,7),2.4,1,lilac,12,1.31)
            box((0,-15,5),(36,3,6),steel,.68)
            for j in S:
                with flip(j):
                    for i in range(4):
                        box((15,-10+i*5.7,4),(4.6,5.5,6),steel if i%2 else ash,.6)
                    path([(15,8,4,2.3),(11,14,4,2.3),(1,22,4,2.3)],ash,7)
                    for i in range(3):
                        path([(4,26,-10+i*3,3),(15+i*4,16,1,2.5),(19+i*2,2,5,3),(17+i,-13,6,2),(5+i*4,-19,8,0)],bone if i==1 else wood,7)
                    for i in range(4):
                        thorn((10+i*2,17-i,7),(10+i*2,9-i*4,9),2,moss)
            with lo():
                plate(v,2,6,steel)
                with b.at((0,0,6),k=.78):plate(v,0,2,violet,None,1.1)
                for i in [-1,1]:box((i*5,0,8),(2,28,2),bark)
                disc((0,12,8),5,2,mint,8,1.3)
    for i in range(12):
        a=i*2.4
        path([(11*cos(a),47+10*sin(a),-46,4),(14*cos(a),51+12*sin(a),-27,4),(14*sin(a),52+14*cos(a),0,5),(16*cos(a),52+12*sin(a),28,4),(7*cos(a),48+8*sin(a),46,3)],wood if i%3 else moss,6)
    for i in range(10):
        p=(10*sin(i*2.4),63+4*cos(i*2.4),-40+i*8)
        orb(p,(12,7,12),moss if i%3 else vine,7)
        mushroom(p,3+i%3,12*sin(i))
        if i in [1,5,8]:
            with lo():gem(p,(13,13,11),moss)
    for s in S:
        with flip(s):
            for i in range(5):
                x=18-i*2
                p=(x,62+4*sin(i),-30+i*15)
                mushroom(p,3.5+i%3,-12,10)
                if i in [0,2,4]:
                    with lo():gem(p,(10,5,10),bone)
            for i in range(5):
                lantern((7+i*3,49,43-i*2),1.3+.28*(i%3))
def treeleg(j,f,s):
    # Twisting stems converge into buttressed hooves.
    for i,t in enumerate(angles(7)):
        x,z=cos(t),sin(t)
        path([(9*x,50,10*z,3.3),(10*z,37,7*x,3),(6*z,23,j-4+7*x,2.7),(5*x,12,j-3+5*z,2.4),(9*x,1.21,j+9*z,2)],wood if i%3 else rootwood,6)
        thorn((6*x,9,j+5*z),(10*x,.2,j+11*z),3,bone,6)
    lat([(0,8,10,0,j),(5,9,11,0,j),(11,6,7,0,j-2)],[bark,wood])
    for i in range(3):
        mushroom((7,42+i*6,-5+i*3),2.4+i*.74,-21)
        path([(5,51,4,2),(11,40,5-i*4,3),(13,28+i*2,4-i*3,0)],moss)
    flower((7,32,4),1.12)
    if f>0:lantern((0,47,9),1.13)
def elder():
    with b.at((0,4,4),(17,0,0)):
        path([(0,-1,-5,12),(0,4,8,16),(0,3,19,12),(0,-2,30,8),(0,-5,39,6)],[bark,moss,bark,wood],12)
        path([(0,-3,12,10),(0,-12,25,6),(0,-12,35,4)],[wood,bark],9)
        orb((0,-5,39),(7,5,5),bark,10)
        for s in S:
            with flip(s):
                path([(4,11,8,5),(7,13,17,5),(4,8,26,4),(3,0,36,2),(2,-5,39,0)],bone,8)
                path([(13,-3,8,4),(11,-4,19,3.4),(6,-8,28,2.7),(5,-4,36,0)],ivory,7)
                with b.at((10,4,21),(0,38,23)):
                    orb(O,(7,5,2.8),ink,10)
                    orb((0,0,2),(5,2.4,1.52),mint,9,1.5)
                    gem((0,0,3.4),(1.3,2.4,.82),violet,.9)
                    thorn((-3,4,1),(13,5,0),3,bone,6)
                for i in range(5):
                    thorn((6+i*.7,-5,33-i*2),(6+i*.82,-13+i*.5,34-i*2),1.6,bone,6)
                plate([(9,4),(16,12),(32,15),(25,4),(15,-1)],6,5,wood,moss)
                plate([(13,5),(28,13),(22,6)],8.6,1,violet,None,.63)
                for i in range(6):
                    x=13+4*sin(i*.9);z=19-i*5
                    path([(7,6,z,4),(x,4,z,5),(x+5,-6,z,5),(x+1,-23+5*sin(i),z+5,0)],moss if i%2 else vine)
                    lantern((x+4,-8,z),1.14+(i%3)*.42)
                with lo():
                    gem((11,4,22),(6,4,3),mint,1.5)
                    for i in range(4):
                        thorn((15,4,17-i*6),(18,-29,20-i*6),6,moss)
                        gem((18,-26,20-i*6),(3,6,3),violet,1.2)
        flower((0,11,23),2.4)
        with lo():
            path([(0,0,0,15),(0,3,14,16),(0,-4,39,7)],[bark,wood],8)
            gem((0,12,21),6,mint,1.4)
    for s in S:
        with flip(s):
            rr=[(7,11,7,6),(15,25,4,5.4),(32,29,3,4.5),(46,39,0,4),(51,53,-5,3),(48,69,-11,0)]
            path(rr,[bark,wood,rootwood,ivory,bone],10)
            for i in range(5):
                path([(x+sin(i*2.4+y*.14)*r,y,z+cos(i*2.4+y*.14)*r,r*.21) for x,y,z,r in rr],wood if i%2 else rootwood,5)
            for i,(x,y,z,r) in enumerate(rr[1:-1]):
                sign=1 if i%2 else -1
                br=[(x,y,z,r*.85),(x+sign*6,y+8,z+3,3.1),(x+sign*9,y+19,z+1,2),(x+sign*6,y+28-i*2,z-3,0)]
                path(br,[wood,ivory,bone],7)
                thorn((x+sign*8,y+14,z+3),(x+sign*16,y+22,z+4),2.3,bone)
                if i<3:
                    mushroom((x,y+3,z),2.5,-11)
                    lantern((x+4,y,z),1.23)
                with lo():path(br,ivory,5)
            for i in range(3):
                path([(15,25,6+i,1.5),(20+3*i,17-i*2,7,1.3),(36,29,5,1.3)],vine,5)
            with lo():path(rr,wood,6)

def belfry(i):
    with b.at((0,44,0),(0,0,(-1)**i*7),.9+.13*(i%3)):
        box(O,(15,8,14),iron,1)
        box((0,4,0),(17,2,16),steel,.46)
        for s in S:
            for f in S:
                box((5*s,10,5*f),(3,12,3),ash,.4)
                box((5*s,6,5*f),(3.8,2,3.8),steel,.37)
                box((5*s,14,5*f),(3.8,2,3.8),steel,.37)
            for j in S:
                with flip(j):plate([(1,16),(4,12),(5,12),(5,16)],s*5,3,ash)
        box((0,16,0),(16,3,16),iron,.55)
        lat([(17,12),(18,12),(22,7),(31-i%3*3,2)],[brass,bell,patina],4,phase=45)
        if i%3!=2:thorn((0,26,0),(0,36-i%3*3,0),2,gold)
        else:box((1,26,0),(5,2,5),steel,.3,(0,0,-15))
        with b.at((0,14,0),(0,0,12*(-1)**i)):
            lat([(-6,3.6),(-5,3.6),(-3,2.4),(0,2),(1,1)],[gold,bronze,brass,gold],9)
            gem((0,-6,0),1.4,amber,1.2)
        for j in [-1,0,1]:
            thorn((j*4,-3,0),(j*5,-9+3*sin(i+j),2),3,iron)
        with lo():
            box(O,(15,9,15),iron)
            for s in S:box((s*5,10,0),(3,12,10),ash)
            box((0,16,0),(16,3,16),iron)
            lat([(17,12),(33,0)],bell,4,phase=45)
            gem((0,10,0),3,amber,1)
def casting():
    # The outer and inner courses share the same wandering fracture.
    profile=[(4,34),(6,36),(9,36),(11,32),(14,29),(17,26),(21,24),(25,23),(31,22),(38,21),(43,19),(46,16),(48,10),(49,4)]
    zig=[-10,-9,-7,1,4,1,10,17,12,16,14,24,27,28]
    rr=[];inside=[];N=42
    for i,(y,r) in enumerate(profile):
        gap=2+6*(1-i/13)**2
        t=np.radians(np.linspace(zig[i]+gap,zig[i]+360-gap,N+1))
        rr.append(np.stack([r*np.sin(t),t*0+y,r*np.cos(t)],1))
        inside.append(np.stack([(r-2)*np.sin(t),t*0+y,(r-2)*np.cos(t)],1))
    for i,(a,d) in enumerate(zip(rr,rr[1:])):
        for shell_,c,rev in [(rr,[bronze,brass,gold,bell,patina,bronze,bell,bell,bell,patina,brass,bronze,bell][i],False),(inside,deep,True)]:
            v=[]
            for j in range(N):
                q=[shell_[i][j],shell_[i][j+1],shell_[i+1][j+1],shell_[i+1][j]]
                v+=fan(q[::-1] if rev else q)
            tri(v,c)
        for j in [0,-1]:
            q=[a[j],d[j],inside[i+1][j],inside[i][j]]
            tri(fan(q if j==0 else q[::-1]),amber,1.26)
        for j in ([0,-1] if i==0 else []):
            for k in range(N):
                q=[rr[j][k],inside[j][k],inside[j][k+1],rr[j][k+1]]
                tri(fan(q if j==0 else q[::-1]),brass)
    lat([(5,31),(15,25),(27,19),(42,18),(48,6)],amber,28,.94)
    for i in [4,6,9,10,11]:
        path([(*p,.7) for p in rr[i]],gold,5)
    for i in range(1,18):
        if i==1:continue
        with b.at(r=(0,i*20,0)):
            with b.at((0,30,22),(-9,0,0)):
                plate([(-3,-6),(-3,4),(0,9),(3,4),(3,-6)],0,1.7,patina,bronze)
                gem((0,1,1.2),(1.5,4,.7),gold)
            gem((0,7.5,36),(1.9,1.6,1.1),bronze)
    lat([(47,7),(50,7),(51,4),(54,4)],[brass,bronze,gold],16)
    hoop((0,56,0),7,2.3,brass,18,7)
    hoop((0,56,0),7,2.3,bronze,18,7,0,(0,90,0))
    with lo():
        lat([(4,35),(10,35),(16,27),(24,23),(40,21),(49,9)],[brass,patina,bell,bell,bronze],16)
        hoop((0,56,0),7,2.5,brass,9,4)
        path([(*rr[i][0],1.7) for i in range(0,len(rr),2)],amber,4,1.35)
def toll():
    part('eye',(0,104,0))
    with b.at((0,104,0)):
        casting()
        # Clapper socket and luminous striated iris
        orb((0,-4,2),(21,21,21),bronze,18,0,9)
        orb((0,-5,11),(20,19,19),ink,22,0,10)
        with b.at((0,-7,27),(13,0,0)):
            hoop(O,(18,15),2.6,brass,26,6)
            orb(O,(17,14,8),amber,26,1.28,8)
            disc((0,0,7.1),10,2,deep,28)
            for i in range(30):
                with b.at(r=(0,0,i*12)):
                    gem((0,9,8.3),(.87,3+i%4*.42,.62),sun if i%2 else amber,1.27,4)
            orb((0,0,9),(5.6,10,2.5),ink,16,0,6)
            orb((-3,5,11),2.37,white,10,1.54)
            orb((3,-5,11),1,amber,8,1.3)
        for s in S:
            with flip(s):
                path([(0,-23,12,2.3),(14,-19,13,2.8),(23,-9,7,2.7),(29,5,0,3)],gold)
                for j in range(4):thorn((16+j*2,-15+j*4,10),(20+j*4,-25+j*5,9),2.5,brass)
        with lo():
            orb((0,-6,6),21,bronze,10)
            disc((0,-8,25),17,9,amber,12,1.35)
            gem((0,-9,30),(6,11,3),ink)
    part('ring',(0,98,-56))
    with b.at((0,98,-56)):
        hoop(O,45,4.5,bell,40,7)
        hoop((0,0,4),44,1.2,gold,40,5)
        hoop((0,0,-4),45,1.6,brass,40,5)
        for i,a in enumerate(radial(8)):
            with b.at(r=(0,0,a)):
                belfry(i)
                with b.at(r=(0,0,22.5)):
                    crest((0,45,5),4.6,9,3,bronze,gold)
                    gem((0,45,7),(2,5,1),amber,1.12)
        with lo():hoop(O,45,4.6,bronze,24,4)
    part('veil',(0,71,-15))
    with b.at((0,71,-15)):
        hoop((0,1,0),18,2,brass,20,5,0,(90,0,0))
        for i in range(11):
            t=i*2*pi/11;x=17*sin(t);z=17*cos(t);h=35+15*(.5+.5*cos(i*2.4))
            rr=[(x,2,z,1.23),(x*1.34,-11,z-4,1.32),(x*1.42+5,-22,z-2,1.2),(x*1.42,-h,z+1,1.2)]
            path(rr,tan)
            for j in range(2):
                path([(u+(-1)**(j+k),v,w+1,.43) for k,(u,v,w,r) in enumerate(rr)],brass if j else wood,4)
            with b.at(rr[-1][:3]):
                lat([(-5,2),(-3,2.7),(-1,2.7),(1,1.4)],[bronze,gold,wood])
                hoop((0,-8,0),3,1,brass,10,5)
            with lo():path(rr,tan,4)
        for i in range(5):
            with b.at(((i-2)*16,-2,-6-4*(i%2)),(0,(i-2)*12,(i-2)*9)):
                length=46-5*abs(i-2)+8*(i%2)
                rod((-9,0,0),(9,0,0),1.25,brass)
                for j in range(5):
                    x=(j-2)*3.1;h=length-(j%3)*4
                    rr=[(x,0,0,1.9,.52),(x,-10,3+cos(j*1.3),1.9,.72),(x+4,-21,-1+cos(j*1.3),1.9,.68),(x+2,-h+8,5,1.86,.7),(x-1,-h,6,0)]
                    path(rr,[lapis,sky if j%2 else azure,sky,ice],4)
                with lo():plate([(-8,0),(8,0),(10,-length+6),(0,-length),(-6,-length+7)],1,2,sky)


def motion(name):
    # Report rigid-shell contacts away from the socket, excluding lights.
    from itertools import combinations
    triangles={}
    for key in joints[name]:
        a=[]
        for lev in ['mesh','det']:
            if (name,key,lev) in raw:
                t,c,v=raw[name,key,lev]
                a.append(t[v[:,0,1]<1])
        triangles[key]=np.concatenate(a)
    reports={}
    for mode in ['wind','blow','stagger','sweep']+(['stroke'] if 'arm_l' in triangles else []):
        for u in np.linspace(0,1,9):
            trans=pose(name,mode,u)
            V={k:triangles[k]@R.T+p for k,(p,R) in trans.items()}
            trees={}
            def tree(k):
                if k not in trees:
                    v=V[k].reshape(-1,3)
                    trees[k]=BVHTree.FromPolygons(v.tolist(),np.arange(len(v)).reshape(-1,3).tolist(),all_triangles=True)
                return trees[k]
            for a,b2 in combinations(V,2):
                if not len(V[a]) or not len(V[b2]):continue
                if a.startswith('leg') and b2.startswith('leg'):continue
                if a=='arrow' and b2=='arm_r' or a=='arm_r' and b2=='arrow':continue
                if a=='body' and b2=='head' or b2=='body' and a=='head':continue
                if 'body' in (a,b2) and ('leg' in a+b2 or 'tail' in a+b2):continue
                pairs=tree(a).overlap(tree(b2))
                if pairs:
                    reports.setdefault((a,b2),[]).append((len(pairs),mode,u))
    print('contact',name,[(a,b,max(v)) for (a,b),v in reports.items()],flush=True)
def combat(name):
    # Perspective projection into a sheet, then one Blender render with flat
    # preview lighting per triangle. Keep the eye at 1.8 m. Distances measured
    # in the ground plane from the nearest surface. Last column uses a longer lens.
    global mat
    w=260 if 'draft' in args else 360
    dst=[15,60,200] if name in lords else [5,10,25]
    allp=[];allc=[]
    def tile(p,c,x,y):
        allp.append(p+[x,-y,0]);allc.append(c)
    for i,(mode,yaw) in enumerate(zip(['wind','blow','stagger'],[29,14,-42])):
        t,c,v=assembly(name,mode,yaw)
        N=norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]))
        ctr=t.mean(1)
        for j,d in enumerate(dst):
            C=np.array([0,1.8,d+t[...,2].max()])
            front=((C-ctr)*N).sum(1)>0
            A=t[front];n=N[front]
            f=norm(np.array([0,(t[...,1].max()+t[...,1].min())*.5,0])-C)
            R=np.array([[1.,0.,0.],[0.,-f[2],f[1]],-f])
            p=(A-C)@R.T
            p[...,:2]/=-p[...,2:]
            a=p[...,:2].min((0,1));h=p[...,:2].max((0,1))
            span=max(max(h-a)*1.11,([.75,.43,.21] if name in lords else [.63,.4,.24])[j])
            p[...,:2]=(p[...,:2]-(a+h)*.5)/span
            p[...,2]=-.99/p[...,2]*d
            V=norm(C-A.mean(1))
            L=norm(np.array([-.6,.86,.62]))
            K=np.maximum(n@L,0)[:,None]
            B=np.maximum(n@norm(np.array([.8,.6,-.5])),0)[:,None]
            spec=np.maximum((n*norm(V+L)).sum(1),0)[:,None]**26
            T=c[front,:,:3].mean(1);ao=c[front,:,3].mean(1)[:,None]
            shine=np.where(v[front,0,:1]==21,.52,.085)
            for ni in [0,1]:
                col=T*(.22+.78*ao)*([.048,.071,.14]+K*[.08,.13,.22]+B*[.21,.45,.74] if ni else [.31,.38,.51]+K*[1.17,1.05,.91]+B*[.45,.65,.86])
                col+=spec*shine*(.22 if ni else 1.)+T*v[front,0,1:]*[2.2,3.1][ni]
                tile(p,col,j+3*ni,i)
                u=.494
                plane=np.array([[[-u,-u,0],[u,-u,0],[u,u,0]],[[-u,-u,0],[u,u,0],[-u,u,0]]])
                tile(plane,np.tile([.016,.024,.057] if ni else [.25,.33,.46],(2,1)),j+ni*3,i)
    P=np.concatenate(allp);colors=np.concatenate(allc)
    mesh=bpy.data.meshes.new('Proof')
    vv=P.reshape(-1,3);N=len(P)
    mesh.vertices.add(len(vv));mesh.vertices.foreach_set('co',vv.astype('f').ravel())
    mesh.loops.add(len(vv));mesh.loops.foreach_set('vertex_index',np.arange(len(vv),dtype='i'))
    mesh.polygons.add(N);mesh.polygons.foreach_set('loop_start',np.arange(0,len(vv),3,dtype='i'))
    mesh.update()
    col=mesh.color_attributes.new('Face','FLOAT_COLOR','POINT')
    col.data.foreach_set('color',np.repeat(np.c_[colors,np.ones(N)],3,0).astype('f').ravel())
    shader=bpy.data.materials.new('Pose');shader.use_nodes=True
    nt=shader.node_tree;attr=nt.nodes.new('ShaderNodeVertexColor');attr.layer_name='Face'
    em=nt.nodes.new('ShaderNodeEmission');nt.links.new(attr.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs[0])
    shader.cycles.emission_sampling='NONE'
    mesh.materials.append(shader)
    ob=bpy.data.objects.new('cast',mesh);sc.collection.objects.link(ob)
    cam.data.type='ORTHO';cam.data.ortho_scale=6;cam.location=(2.5,-1,7);cam.rotation_euler=O
    ground.hide_render=True;sc.cycles.use_denoising=False
    shot(name+'_combat',6*w,3*w,2 if 'draft' in args else 4,True)
    ground.hide_render=False;sc.cycles.use_denoising=True
    clear()


def embellish(name):
    global b
    def use(tag):
        global b
        b=parts[tag][0]
    if name in ['rime','bramble','usher']:
        use('body')
        if name=='rime':
            for s in S:
                with flip(s):
                    path([(4,46,7,1.45),(10,57,6,1.6),(10,69,-4,2),(6,76,-8,2),(1,56,-8,1.6)],fur,6)
                    frost((4,42,10),(7,21,14),3.8)
                    for i in range(4):thorn((5+i*2,78,-4),(7+i*2,57+3*i,-11),3.6,ice)
            sigil((0,44,8),3,ice)
            use('head')
            for i in range(13):
                u=2*pi*i/13
                p=(8*cos(u),88+9*sin(u),9)
                thorn(p,(12*cos(u),85+12*sin(u),13),2.6,tan if i%2 else fur)
            for s in S:
                with flip(s):
                    plate([(0,94),(10,96),(7,91),(1,90)],11,2,blue,ice)
            use('arm_r')
            frost((-23,42,4),(-32,56,6),3)
            frost((-26,37,3),(-37,44,5),3)
        if name=='bramble':
            with b.at((0,70,-8),(0,180,0)):flower(O,1.9)
            for s in S:
                with flip(s):
                    for i in range(3 if s==1 else 0):
                        crest((0,52+4*i,7+i*.5),8+i,4,3,iron,steel)
                    path([(4,48,6,2),(8,43,8,2),(14,38,4,1.8),(15,26,0,0)],vine,6)
                    for i in range(4):
                        thorn((7,46,3-i*2),(14,30-3*i,6-i*5),3,moss)
                    mushroom((7,73,-8),2,-18)
        if name=='usher':
            for s in S:
                with flip(s):
                    path([(6,78,-4,2),(8,65,-9,2.7),(6,43,-12,2.7),(10,22,-15,0)],lapis,5)
                    for i in range(0 if s==1 else 1,3):box((s*2.9*i,43,11.4),(2,18-i*4,1.7),lapis,.28)
            disc((0,48,12),3.6,1,gold)
            use('head')
            for i in range(4):
                lat([(93+i*3,6.6,6.6,0,-i),(93.8+i*3,6.6,6.6,0,-i)],gold,9)
            gem((0,99,6.4),(1.46,3,1),amber,1.22)
        for s in S:
            use('arm_'+lr(s))
            with flip(s),b.at((18 if name=='usher' else 21,0,0)):
                if name=='bramble':
                    path([(1,70,3,2),(6,57,2,2),(3,49,6,2),(-4,41,5,1),(1,35,5,0)],wood)
                    for i in range(4):thorn((3,45+3*i,4),(9,42+4*i,8),1.4,ivory)
                    mushroom((6,75,3),1.8,-38)
                elif name=='rime':
                    crest((0,48,6),4.5,8,3,blue,bronze)
                    frost((0,53,7),(0,39,9),2.4)
                    for i in range(3):thorn((i*3-2,72,5),(4*i-2,61,7),3,snow)
                else:
                    for i in range(3):lat([(42+i*3,5.4),(43+i*3,5.4)],gold,8)
                    crest((0,73,5),4.5,5,2.5,lapis,gold)
                with fine():
                    for i in range(3):box((2.2*i-2,31,3.7),(1.9,6,2.8),steel if name!='usher' else gold,.44)
                with lo():rod((0,74,0),(-9,74,0),3,iron if name!='usher' else gold,4)
    if name in ['drift','plinth']:
        cold=name=='drift';use('body')
        if cold:
            with b.at((0,67,-21),(0,180,0)):sigil(O,7,teal)
            for s in S:
                with flip(s):
                    for i in range(4):frost((3+5*i,42,11-i*2),(6+6*i,20+i*2,19-i*2),4)
        else:
            for s in S:
                with flip(s):
                    for i in range(3):
                        crest((3+i*5,33+i,15-i),2.95,12-i*2,4,lapis,gold)
            burst((0,65,24),8,gold)
            use('head')
            disc((0,95,27),4,2,gold)
            gem((0,95,29),(2,3,1),amber,1.24)
        for s in S:
            use('arm_'+lr(s))
            with flip(s),b.at((39 if cold else 37,0,0)):
                if cold:
                    for i in range(4):
                        with b.at((8+i*3,76,7-i*6),(0,0,-20)):
                            frost(O,(2,16+i%2*6,0),5)
                    crest((1,37,14),10,10,4,blue,bronze)
                    for i in [-1,0,1]:frost((1+5*i,42,16),(1+6*i,27+3*abs(i),18),2.8)
                    for i in range(5):
                        box((0,34,-14),(3,15,3),bronze,.6,(0,0,i*33))
                else:
                    crest((0,74,14),9,8,4,lapis,gold)
                    disc((0,74,17),4,2,copper)
                    for z in S:
                        for i in range(7):gem((2+i*4-12,38,z*17.7+1),(1.9,2,1),lapis)
                        crack([(12,41,1+z*17.6),(9,39,1+z*17.6),(11,35,1+z*17.6)],.54)
                    for i in [-1,1]:sandfall((i*11,33,15),23,1.23)
                with lo():rod((0,72,0),(-18,72,0),7,iron if cold else sand,5)
    if name=='skate':
        use('head')
        for s in S:
            with flip(s),b.at((0,49,39)):
                for i in range(3):
                    frost((8,7-i*3,11),(16+i*2,9-i*6,0),3.5)
                crest((5,6,15),5,3,2,blue,ice)
                for i in range(3):thorn((4,-5,19-i*2),(4,-9,19-i*2),1,snow)
        use('body')
        for s in S:
            with flip(s):
                path([(9,42,31,2),(13,55,24,2),(8,59,9,2),(10,41,4,2),(5,36,16,2)],bronze)
                for i in range(4):thorn((7,44,i*7-20),(7,32-i,7*i-23),3,ice)
            for f in ['f','b']:
                use('leg_'+f+lr(s))
                with flip(s),b.at((16,0,25 if f=='f' else -25)):
                    for i in range(2):frost((6,48-i*6,0),(12,51-i*6,-11),3)
                    crest((0,43,11),5,9,2,blue,bronze)
                use('body')
    if name=='scarab':
        use('body')
        for s in S:
            with flip(s),b.at((16,49,9),(-27,0,-31)):
                for j in S:
                    for i in range(4):
                        zz=18-i*3 if j>0 else -19-i
                        box((5,8+i*8,zz),(12,2,2),gold,.42,(0,15*j,-32))
        use('head')
        for s in S:
            with flip(s),b.at((0,49,33)):
                thorn((14,-4,21),(4,6,36),5,copper)
                orb((12,5,17),3.6,amber,8,1.4)
                for i in range(3):crest((17+4*i,-6,19+5*i),4,6,4,lapis,gold)
        for s in S:
            for f in ['f','b']:
                use('leg_'+f+lr(s))
                with flip(s),b.at((27,0,19 if f=='f' else -19)):
                    zz=1 if f=='f' else -1
                    path([(25,38,9*zz,6.6),(27,34,10*zz,7),(30,22,13*zz,5),(31,20,13*zz,5)],[gold,lapis,gold],8)
                    thorn((28,31,10*zz),(39,38,11*zz),3,copper)
    if name in ['mirage','wisp']:
        use('veil')
        for s in S:
            with flip(s),b.at((0,67,-19)):
                for i in range(3):
                    if name=='wisp':
                        lantern((8*i,-16+i*2,2),1.92-.28*i)
                    else:
                        path([(0,0,0,1),(16+i*3,-9,4,1),(20+i*4,-29+3*i,2,.69)],gold,4)
                        gem((20+i*4,-32+3*i,2),(3,6,2),amber,.6)
        use('eye')
        if name=='mirage':
            burst((0,91,-20),18,gold)
            sigil((0,91,-23),9,amber)
        else:
            with b.at((0,94,-18),(0,180,0)):flower(O,2.6)
    if name in ['winter','sunken']:
        for s in S:
            use('arm_'+lr(s))
            with lo():rod(parts['arm_'+lr(s)][1],(s*10,62 if name=='winter' else 79,0),6,blue if name=='winter' else sand,5)


def clearance(name):
    # Translate the entire socket in author space, including simplified pieces.
    global b
    def shift(tag,offset):
        obj,p=parts[tag];p+=offset
        for group in [obj.k,obj.detv,obj.farv]:
            for d in group.get('s',[]):d['p']+=offset
    if name in ['mirage','wisp']:
        shift('veil',(0,0,-13))
        if name=='wisp':
            obj,p=parts['ring']
            for group in [obj.k,obj.farv]:
                for d in group['s']:d['p'][...,:2]=(d['p'][...,:2]-[0,90])*1.18+[0,90]
    if name=='skate':
        shift('head',(0,0,12))
        b=parts['body'][0]
        path([(0,47,34,10),(0,50,44,9),(0,48,52,7)],blue,8)
        crest((0,42,49),8,8,6,blue,ice)
        sigil((0,41,53),5,teal)
        with lo():rod((0,47,34),(0,48,52),8,blue,5)
    if name=='mother':
        shift('head',(0,2,6))
        b=parts['body'][0]
        rod((0,48,42),(0,50,55),9,bark,9)
        with lo():rod((0,48,42),(0,50,55),9,bark,5)
    for s in S:
        arm='arm_'+lr(s)
        if arm in parts:
            move=dict(rime=2,usher=3,bramble=3,plinth=5,drift=6.6,bogback=6,winter=9,sunken=5)[name]
            shift(arm,(s*move,0,0))
            if name=='usher' and s<0:shift('arrow',(-move,0,0))
            b=parts['body'][0]
            x,y,z=parts[arm][1]
            w=abs(x)*.142
            rod((x*.55,y,z),(x,y,z),w,glow,8,1.04)
            with lo():rod((x*.5,y,z),(x,y,z),w,glow,4,1.03)

def horizon(total,name):
    global b
    b=total
    j=joints[name]
    H=heights[name]
    with b.far(),b.at(k=H):
        if name in air:
            if name=='toll':
                lat([(.57,.185),(.61,.19),(.68,.13),(.81,.106),(.86,.04)],[brass,bell,bell,gold],8)
                gem((0,.535,.1),(.14,.12,.11),amber,1.1,6)
                hoop((0,.54,-.34),.27,.035,iron,12,3)
                for a in radial(8):
                    with b.at((0,.54,-.34),(0,0,a)):thorn((0,.24,0),(0,.456,0),.086,steel,4)
                for i in range(5):thorn(((i-2)*.08,.36,-.08),((i-2)*.116,.073,-.09),.06,sky if i%2 else brass,4)
            else:
                y=j['eye'][1]/H;wild=name=='wisp'
                gem((0,y,0),(.23,.26,.21),plum if wild else lapis)
                gem((0,y,.18),.12,glow,1.2)
                hoop((0,y,-.02),.358,.047,wood if wild else gold,9,3)
                for s in S:
                    thorn((.14*s,y-.15,-.13),(.23*s,y-.56,-.15),.14,moss if wild else gold)
                    if wild:thorn((s*.3,y,0),(s*.5,y+.4,0),.086,bone)
        elif name in beasts:
            big=name=='mother';bug=name=='scarab'
            c=bark if big else lapis if bug else blue
            gem((0,.42 if big else .68,0),(.24,.21,.64),c,0,6)
            for key,p in j.items():
                x,y,z=np.array(p)/H
                if key.startswith('leg'):
                    rod((x*1.45 if bug else x,0,z),(x,y+.08,z),.04,c,3,0,.115)
                if key=='tail':thorn((0,y,z+.14),(0,y-.1,z-(.4 if big else .68)),.125,c)
                if key=='head':
                    gem((0,y,z+.12),(.17,.18,.32),c)
                    gem((0,y,z+.34),.068,glow,1)
                    for s in S:
                        thorn((.07*s,y,z),(.44*s if big else .14*s,1 if big else y+.31,z),.09,bone if big else c)
                        if big:
                            thorn((s*.21,.61,z),(s*.13,.91,z),.052,bone)
                            gem((s*.21,.43,0),(.07,.16,.17),violet,1.1)
            if bug:
                for s in S:gem((.27*s,.7,-.1),(.21,.3,.23),lapis)
            if not big and not bug:thorn((0,.77,0),(0,1.39,-.3),.28,ice)
        else:
            big=name in ('winter','drift','plinth','bogback')
            c,d=(night,ice) if glow==teal else (lapis,sand) if glow==amber else (bark,moss)
            x,y,z=np.array(j['arm_l'])/H
            w=x*.71
            lat([(j['body'][1]/H-.07,w*.81,w*.6),(y,w*1.18,w*.73),(y+.09,w*.58,w*.52)],[c,d],5)
            for s in S:
                l,h,_=np.array(j['leg_l'])/H
                rod((s*l,0,0),(s*l,h,0),l*.94,c,3)
                rod((s*x,.14 if big else .26,.02),(s*x,y+.08,z),.135 if big else .057,d,4)
            hx,hy,hz=np.array(j['head'])/H
            gem((0,hy+.07,hz),(.115,.144,.12),d)
            gem((0,y-.06,w*.76),.05,glow,1.35)
            if name=='winter':
                box((0,.73,-.11),(.34,.18,.28),wood)
                plate([(-.22,.8),(0,.96),(.22,.8)],-.11,.31,snow)
                box((0,.77,.042),(.18,.074,.02),amber,e=1.2)
                rod((-.5,0,.12),(-.65,.92,.12),.039,wood,4)
            elif name=='sunken':
                disc((0,.65,-.23),.294,.05,gold,14)
                for a in radial(12):
                    with b.at((0,.65,-.23),(0,0,a)):thorn((0,.24,0),(0,.36,0),.05,gold,4)
                rod((-.31,.02,0),(-.42,.89,0),.035,brass,4)
                gem((-.39,.62,.02),(.09,.26,.07),amber,1)
            elif name=='bogback':thorn((0,.48,-.15),(.18,1,-.24),.22,wood)
            elif name=='rime':thorn((-.28,.1,0),(-.43,.83,0),.074,ice)
            elif name=='usher':path([(x,.05,0,.02),(x+.21,.38,0,.04),(x,.73,0,.02)],gold,3)
            elif name=='bramble':path([(-x,.4,0,.04),(-.38,.1,0,.04),(-.56,.36,0,.02)],wood,3)
            elif name=='drift':box((-x,.2,.1),(.51,.11,.11),iron)


def refinement(name):
    global b
    # Keep the actual striking plane bright, in particular when the wrist turns.
    if name=='toll':
        b=parts['veil'][0]
        for i in range(5):
            with b.at((0,71,-15),(0,i*72,0)):
                path([(0,-3,17,1),(0,7,13,.94),(0,12,8,.48)],amber,4,1.02)
        for i in range(5):
            with b.at(((i-2)*16,69,-21-4*(i%2)),(0,(i-2)*12,(i-2)*9)):
                for s in S:thorn((s*7,-10,3),(s*9,-28,2),1.86,ice)
                gem((0,-9,4),(3.4,6.7,1),gold)
    if name=='mother':
        b=parts['head'][0]
        with b.at((0,53,52),(17,0,0)):
            for s in S:
                with flip(s):
                    path([(3,-9,39,1.4),(6,-12,41,1),(7,-19,43,0)],ivory)
                    for i in range(4):
                        thorn((11,7-i,14),(19,9-i*3,18),2.2,moss)
                    path([(6,11,18,1.3),(12,12,15,1),(16,18,8,.5)],mint,5,.78)
                    mushroom((13,8,6),2.4,-21)
                    for i in range(3):
                        u=9+6*i
                        path([(11,-3,u,1.4),(8,-5,u+2,1.6),(6,-4,u+4,.1)],bone)
            crest((0,1,35),3.6,5.6,3,wood,ivory)
            gem((0,1,37),(1.4,3,1),mint,1.16)
        b=parts['body'][0]
        for s in S:
            with flip(s):
                for i in range(6):
                    with b.at((19+3*cos(i),61+4*sin(i),-30+i*11),(0,i*41,17)):
                        for j in range(3):
                            thorn((0,0,0),(7+j*3,9-j,2*j),2.1,moss if j%2 else bud)
    if name=='winter':
        b=parts['body'][0]
        # Slung pack, coiled rope, bedroll and spare lantern beneath the hut
        with b.at((0,50,-19),(0,180,0)):
            box(O,(24,23,11),fur,2)
            for s in S:
                box((s*8,0,5),(3,26,3),bronze,.64)
                box((s*8,1,7),(4.5,4.5,2),brass,.6)
            rod((-14,10,5),(14,10,5),5,blue,12)
            for x in [-11,11]:rod((x-1,10,5),(x+1,10,5),5.6,bronze,10)
            for i in range(3):hoop((0,-4,6+i),6+.4*i,.85,tan,16,5)
            sigil((0,-4,8),4,teal)
        b=parts['arm_r'][0]
        with flip(-1),b.at((40,0,2)),b.at((7,0,13),(0,0,-9)):
            for i in range(3):
                with b.at((0,6+3*i,0)):lat([(-1,5.1),(1,5.1)],teal,9,1.15)
            gem((0,4,0),(4.5,3,4.5),teal,1.22)
            for i in range(7):
                with b.at((0,61+i*4,0),(0,i*137,0)):
                    path([(0,0,0,1.35),(6,3,1,1),(11,8,2,0)],wood)
                    thorn((6,3,1),(11,4,5),1.4,snow)
        for s in S:
            b=parts['leg_'+lr(s)][0]
            with flip(s),b.at((11,0,0)):
                for i in range(5):
                    frost((-8+i*4,12,10),(i*5-10,5,16),2.2)
        b=parts['head'][0]
        with b.at((0,66,23),(12,0,0)):
            for s in S:
                with flip(s):
                    path([(8,-5,17,1),(11,-11,21,.88),(5,-23,23,0)],teal,5,1.1)
                    for i in range(4):
                        thorn((11+i,-2,10),(18+i,-13+i*2,14-i),2.6,ice)
    if name=='sunken':
        b=parts['body'][0]
        for s in S:
            with flip(s):
                path([(9,60,-6,2),(11,70,-18,3),(19,83,-26,2)],gold,8)
                path([(7,80,-6,2),(5,86,-16,3),(6,95,-27,3)],copper,8)
                for i in range(4):
                    with b.at((8+3*i,77-i*3,-14-i*2),(0,0,-16)):
                        crest(O,3,12,5,cobalt,gold)
            b=parts['leg_'+lr(s)][0]
            with flip(s),b.at((8,0,0)):
                for y in [8,12,16,19]:
                    lat([(y,6.8,7.3,0,2),(y+1,7.2,7.8,0,2),(y+2,7,7.4,0,2)],[copper,gold],12)
                crack([(2,13,10),(4,9,11),(2,5,11),(3,2,11)],.32)
                for i in range(3):gem((3*i-3,6,11),(1.6,2,1.6),lapis)
            b=parts['arm_'+lr(s)][0]
            with flip(s),b.at((27,0,0)):
                for a in radial(10):
                    with b.at(r=(0,a,0)):
                        gem((0,75,10),(1.7,3,1.16),gold)
                        crest((0,48,7.7),1.5,4,1,copper,gold)
                sandfall((0,73,-8),26,1.6)
                if s<0:
                    with b.at((6,0,3),(0,0,-7)):
                        gem((0,6,0),(3.4,4,3.4),amber,1.23)
                        with b.at((0,6,0)):lat([(-1,4.1),(1,4.1)],sun,9,1.3)
                        with b.at((0,67,-3),(0,180,0)):
                            disc((0,0,1),6,3,gold)
                            burst((0,0,3),9,amber,1.14)
            b=parts['body'][0]
    if name in ['plinth','drift','bogback','usher','rime','bramble']:
        for s in S:
            b=parts['arm_'+lr(s)][0]
            with flip(s):
                if name=='plinth':
                    with b.at((39,8,1),(90,0,0)):
                        disc(O,14,2,lapis,16)
                        hoop((0,0,1),12,1,gold,14,4)
                        disc((0,0,1.6),7,2,copper,14)
                        burst((0,0,2.6),12,gold)
                        disc((0,0,3),5,1,amber,10,1.48)
                if name=='bogback':
                    for i in range(4):
                        path([(30+i*6,46,9,2),(33+i*5,40,14,2),(35+i*5,29,12,1.4),(35+i*5,22,12,0)],wood,4)
                    if s<0:
                        with b.at((46,21,11),(0,20,0)):
                            hoop((0,0,6.8),10,.72,mint,14,4,1.24)
                if name=='drift':
                    with b.at((39,0,0)):
                        for i in range(5):
                            frost((-8+i*5,80,5),(i*7-9,95+5*cos(i),2),4)
                        if s<0:
                            with b.at((7,22,10),(0,0,12)):
                                for j in S:
                                    with flip(j):
                                        path([(0,-15,1,1.24),(17,-9,1,1.11),(24,7,1,0)],teal,5,1.4)
                if name=='rime' and s<0:
                    path([(26,15,4,.85),(27,42,5,.74),(33,54,7,.57),(42,82,5,0)],teal,5,1.27)
                    with b.at((21,0,0)):
                        for i in range(4):box((5,22+i*3,2),(6,1.6,6),bronze,.42)
                if name=='usher' and s>0:
                    with b.at((9+18,42,4),(0,9,0)):
                        hoop((5,0,3),7.6,.55,amber,14,4,1.18)
                        for i in range(-4,5):
                            u=i*.26
                            gem((26*cos(u)-13,36*sin(u),3),1.2,amber,1.15,4)
                if name=='bramble' and s<0:
                    for i in range(4):gem((28+5*i,21+(-1)**i*3,3),1.68,violet,1.22)
    if name=='skate':
        for s in S:
            for f in 'fb':
                b=parts['leg_'+f+lr(s)][0]
                with flip(s):rod((17,1.52,(25 if f=='f' else -35)-9),(17,1.52,(25 if f=='f' else -35)+9),1.48,teal,5,1.08)
    if name=='scarab':
        b=parts['head'][0]
        for s in S:
            with flip(s),b.at((0,49,33)):
                path([(22,-9,23,1.4),(24,-4,39,1.5),(10,14,48,0)],amber,6,1.18)
                thorn((25,-7,31),(35,1,33),3,gold)
    if name in ['wisp','mirage']:
        b=parts['ring'][0]
        with b.at((0,90,0)):
            if name=='wisp':
                for s in S:
                    with flip(s):
                        path([(22,-24,-3,1),(32,-7,-2,1),(43,13,-2,1),(42,26,-1,0)],violet,5,1.1)
                        for i in range(3):
                            thorn((41,13+i*5,-4),(48+2*i,25+5*i,0),2.3,vine)
            else:
                for a in radial(6):
                    with b.at(r=(0,0,a)):
                        gem((0,59,-4),(2.4,5,1),gold)
                        thorn((0,33,-2),(0,27,0),2,amber,5,1)


def validate(name):
    # Read every exported accessor back, including both LOD levels.
    total=0
    record[name]={}
    for tag in [*joints[name],'all']:
        f=out/('fo_'+name+'_'+tag+'.glb')
        blob=f.read_bytes()
        magic,version,length,jlen=struct.unpack_from('<4sIII',blob)
        assert magic==b'glTF' and version==2 and length==len(blob)
        doc=json.loads(blob[20:20+jlen])
        def read(i):
            a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
            typ={5126:'<f4',5121:'u1',5125:'<u4'}[a['componentType']]
            arr=np.frombuffer(blob,typ,v['byteLength']//np.dtype(typ).itemsize,28+jlen+v.get('byteOffset',0))
            assert np.isfinite(arr).all()
            return arr.reshape(a['count'],-1)
        costs={}
        for node in doc['nodes']:
            lev=node['name']
            assert lev in ['mesh','det','far'] and set(node)=={'name','mesh'}
            prim=doc['meshes'][node['mesh']]['primitives'][0]
            idx=read(prim['indices']).reshape(-1,3)
            g={a:read(i) for a,i in prim['attributes'].items()}
            p=g['POSITION'][idx];c=g['COLOR_0'][idx]/255;v=g['TEXCOORD_1'][idx]
            assert np.all(v[...,0]>=1) and np.all(c[...,:3]<=.75) and np.max(v[...,1])<=2.4
            assert len(idx)>0 and np.all(np.linalg.norm(g['NORMAL'],axis=1)>.95)
            raw[name,tag,lev]=p,c,v
            costs[lev]=len(idx)
        full=costs['mesh']+costs.get('det',0)
        record[name][tag]=(full,costs['far'])
        if tag!='all':total+=full
    assert total==stats[name][0]<=limits[name]
    assert record[name]['all'][0]==stats[name][1]<=(4000 if name in lords else 900)
    # Whole mesh is exactly the union of part far meshes in bind position.
    cloud=np.concatenate([raw[name,tag,'far'][0]+p for tag,p in joints[name].items()])
    assert np.allclose(cloud,raw[name,'all','mesh'][0],atol=2e-6)
    print('verified',name,total,record[name]['all'],flush=True)
def notes():
    (root/'joints.json').write_text(json.dumps(joints,indent=2)+'\n',encoding='utf8')
    rows=['# Wilds · placement and animation','',
          'Rigid parts in metres, +Y up, +Z forward. Append each joint name to the prefix. Coordinates are absolute from ground between the feet, arms down. Paired signs give left (+X) then right (−X). Subtract parent pivots when nesting. The separate all substitute sits at (0,0,0). No collision or skeletons. Counts include close detail.','',
          '| Prefix · territory | W × H × D (m) | Joint offsets (x,y,z) | Moving total | all / horizon |',
          '|---|---|---|---:|---:|']
    areas=['snow pass','avalanche basin','ice lakes · 1.5 m shoulder','salt road','canyon gate','savannah','dune field','haunted wood','fen','mushroom grove','alpine quarter','desert quarter','forest quarter','belfry quarter']
    for name,place in zip(names,areas):
        j=joints[name];items=[]
        for k in ['body','head','arm_l','leg_l','leg_fl','leg_bl','tail','eye','ring','veil','arrow']:
            if k not in j:continue
            x,y,z=j[k];paired=k.startswith(('arm_','leg_')) and k.endswith('l')
            item=k
            if paired:item+='/'+k[:-1]+'r'
            def fmt(v):return str(round(v,5)) if v else '0'
            items.append(item+' ('+('±' if paired else '')+','.join(map(fmt,[x,y,z]))+')')
        cost,far,dim=stats[name]
        size=' × '.join('%.2f'%k for k in dim)
        rows.append(f'| **fo_{name}_** · {place} | {size} | '+ '<br>'.join(items)+f' | {cost} | {far} / {record[name]["all"][1]} |')
    rows+=['','**Motion** · See pose() in tools/wilds.py. Walk with opposed X swings at 1 Hz for sentinels, 0.6 Hz for heavies, 1.8 Hz for quadrupeds and 0.32 Hz for lords. Pitch the body about X at half stride rate. Keep biped legs planted. Turn head or eye about Y at 30°/s. Sweep tails about Y at 1 Hz. Spin rings about Z at 22°/s (Toll 6°/s), sway veils ±8° about X at 0.5 Hz. Carry the arrow with arm_r and launch along +Z at 32 m/s.',
    '','**Attack** · Raise the striking arm to −175° X with 5° outward splay, then drive to −98° at 140°/s with up to 30° of torso pitch. For a chest sweep use −91° X, 8° inward yaw on heavy arms or 21° on light arms, plus 26° body yaw. Use the sampled poses as guides. Test blended motion and ground clearance in Godot.',
    '','**Proofs** · In pictures, combat rows show wind-up, blow and stagger. Left half day, right half night. Within each half the 1.8 m camera is 5, 10 and 25 m from the nearest surface (lords 15, 60 and 200 m), cropped with longer lenses at distance. The gold post marks 1.8 m. Group far pictures show the assembled substitute. Thin sand, ropes and ice points fade first. The packet lacks textures.py and preview.py, so this build uses paint 20 and brushed 21 and custom Blender proofs. Combat sheets approximate the lighting. The queen’s split skirt follows her thighs. Rebuild in Blender background mode with tools/wilds.py and append `-- motion review` for checks and pictures.']
    (root/'NOTES.md').write_text('\n'.join(rows)+'\n',encoding='utf8')
    (root/'triangles.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')



def far_markers(name):
    global b
    if name in ['rime','usher','bramble']:
        b=parts['head'][0]
        with lo():
            if name=='rime':
                hoop((0,88,9),8,2.7,tan,8,3)
                gem((0,87,11),(3,6,2),teal,1.4)
            if name=='usher':lat([(90,10),(92,10)],gold,5)
            if name=='bramble':gem((0,88,10),(8,8,5),violet,1.12,6)
            for s in S:
                with flip(s):
                    if name=='bramble':thorn((5,85,1),(13,102,1),4,wood,4)
        for s in S:
            b,p=parts['arm_'+lr(s)]
            with lo(),flip(s),b.at((abs(p[0]),0,0)):
                if name=='usher':
                    gem((0,75,0),(6,6,6),gold)
                    if s>0:disc((15,42,6),6,4,amber,6,1.23)
                else:
                    thorn((-2,68,0),(13,86,0),6,wood if name=='bramble' else ice,5)
                    gem((0,74,0),(8,7,7),iron if name=='bramble' else blue)
                    if name=='bramble':
                        thorn((3,47,0),(13,60,0),4,bone,4)
                        if s<0:
                            for i in [1,3,5]:thorn((5*i,18,0),(6*i,9,0),3,bone,4)
        if name=='bramble':
            b=parts['body'][0]
            with lo():
                for s in S:thorn((6*s,43,0),(15*s,21,-6),6,moss,4)
    if name in ['drift','plinth','bogback']:
        for s in S:
            b,p=parts['arm_'+lr(s)]
            with lo(),flip(s),b.at((abs(p[0]),0,0)):
                if name=='plinth':
                    box((0,72,0),(24,23,26),sand)
                    box((2,37,1),(35,6,35),gold)
                    box((2,12,1),(35,7,35),cream)
                elif name=='drift':
                    gem((5,81,0),(23,18,19),snow,0,6)
                    for i in range(2):thorn((6+8*i,76,10),(10+9*i,53,16),6,ice,4)
                    if s<0:
                        with b.at((7,22,10),(0,0,12)):
                            for j in S:thorn((j*15,-6,0),(j*25,10,0),8,ice,4)
                            gem((0,-7,7),6,teal,1.31)
                else:
                    gem((3,75,0),(22,18,19),moss,0,6)
                    gem((12,82+4*s,0),(12,6,10),bone)
                    if s<0:disc((11,21,20),6,4,mint,6,1.13)
        b=parts['head'][0]
        with lo():
            if name=='bogback':gem((0,94,17),(16,6,14),bone)
            elif name=='drift':thorn((0,85,25),(0,70,31),7,ice,5)
            else:box((0,95,15),(21,7,21),gold)
    if name=='scarab':
        b=parts['head'][0]
        with lo():
            disc((0,53,55),6,4,amber,6,1.24)
            for s in S:
                thorn((s*8,55,44),(s*24,70,62),3,gold,4)
        for s in S:
            for f in 'fb':
                b,p=parts['leg_'+f+lr(s)]
                with lo(),b.at(p),flip(s):
                    gem((20,4,7 if f=='f' else -7),(9,10,9),lapis)
                    thorn((20,4,7 if f=='f' else -7),(32,16,9 if f=='f' else -9),6,gold,4)
    if name=='skate':
        b,p=parts['head']
        with lo(),b.at(p):
            for s in S:gem((s*6,4,18),(4,2,2),teal,1.42)
    if name=='mirage':
        b,p=parts['ring']
        with lo(),b.at(p):
            for a in radial(6):
                with b.at(r=(0,0,a)):gem((0,32,0),3,amber,1.2,4)
    if name=='wisp':
        b,p=parts['veil']
        with lo(),b.at(p):
            for s in S:
                with flip(s):
                    gem((15,-29,3),(5,12,4),violet,1.04)
                    gem((28,-12,2),(7,9,3),lilac,.68)
    if name in ['winter','sunken']:
        for s in S:
            b,p=parts['arm_'+lr(s)]
            with lo(),flip(s),b.at((abs(p[0]),0,0)):
                if name=='winter':
                    for i in range(3):
                        thorn((i*6,66,14),(i*7,44,18),5,ice)
                        gem((i*6,70,9-i*8),(12,12,12),snow)
                    lat([(24,11,11,2,7),(28,13,13,2,7)],bronze)
                    for i in range(3):thorn((-4+5*i,18,15),(-3+5*i,8,18),4,ice)
                else:
                    lat([(70,8),(74,11),(83,11),(87,5)],[gold,lapis,copper])
                    gem((0,44,7),(4,9,2),gold)
        b=parts['body'][0]
        with lo():
            if name=='winter':
                for i in range(10):
                    with b.at(r=(0,i*36,0)):thorn((0,38,15),(0,14,25),7,ice)
                box((0,50,-21),(27,23,12),fur)
            else:
                for i in [-1,1]:
                    rod((i*13,78,8),(0,67,13),3,brass)
    if name=='mother':
        for s in S:
            for f in 'fb':
                b,p=parts['leg_'+f+lr(s)]
                with lo(),b.at(p),flip(s):
                    gem((8,0,0),(8,12,10),moss)
                    gem((11,4,0),(7,5,8),bone)
                    box((0,-p[1]+4,1 if f=='f' else -10),(15,8,20),bark)
        b=parts['body'][0]
        with lo():
            for s in S:
                for i in range(4):
                    gem((17*s,58+5*sin(i),-25+i*17),(10,9,12),moss)
                    gem((19*s,65+5*sin(i),-25+i*17),(9,4,8),bone)
    if name=='toll':
        b,p=parts['eye']
        with lo(),b.at(p):
            hoop((0,-7,28),(17,15),2.7,gold,12,4)
            for s in S:thorn((s*27,4,0),(s*24,-22,4),5,brass)

if __name__=='__main__':main()






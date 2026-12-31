"""The Kept | Blender background. Default builds & verifies all.
-- review for proof sheets, -- draft skips export, -- reuse reads existing GLBs.
Optional names after -- select figures. Local modelling units are hundredths of stature.
"""
import os,sys,json,struct,ast
from math import sin,cos,pi,radians,sqrt
from pathlib import Path
import numpy as np
import bpy
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
root=here.parent
pic=root/'pictures'
out=root/'game'/'models'
for folder in pic,out: folder.mkdir(exist_ok=True,parents=True)
try: import PIL
except ModuleNotFoundError:
    # Blender builds without Pillow can still read the atlas index.
    import types
    source=ast.parse((here/'textures.py').read_text(encoding='utf-8-sig'))
    sys.modules['textures']=types.SimpleNamespace(LAYERS=next(ast.literal_eval(q.value) for q in source.body if isinstance(q,ast.Assign) and getattr(q.targets[0],'id','')=='LAYERS'))
import kit
from kit import B,norm,rot
kit.CRISP=False  # custom rims, bevels and rolled hems
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
names='warder pike bolt maul mastiff censer castellan gaunt'.split()
lords=names[-2:]
limits=dict(zip(names,[7000,6500,6500,10000,6000,5000,30000,16000]))
heights=dict(zip(names,[2.3,2.4,2.3,4,1.5,2,5.6,4.4]))
joints,raw,stats,record,reach={},{},{},{},{}
O=(0,0,0)
S=(-1,1)
void='0c0e17'; black='1c202a'; mail='30303a'; iron='344151'; steel='586b7b'; rim='93a3a8'
edge='c9c9bb'; rust='91422a'; ox='66312a'; brass='ad7441'; gold='daa95e'; bronze='725037'
wine='641c2a'; red='a63330'; plum='352033'; blue='25485c'; teal='31747a'; hem='bc8052'
leather='4c2e28'; hide='874933'; wood='72412c'; stone='858080'; ash='b4aa93'; vellum='ccc092'
glow='e1db90'; wick='e1e1b7'
def layer(c,e):
    if e:return 'paint'
    if not isinstance(c,str):return 'brushed'
    if c in (wine,red,plum,blue,teal,hem,vellum):return 'fabric'
    if c in (leather,hide):return 'leather'
    if c==wood:return 'planks'
    if c in (stone,ash):return 'flagstone'
    if c==gold:return 'gold'
    return 'brushed'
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

def shell(rows,c,n=10,sq=.85,bend=0,phase=0):
    # Draw down the front of each course into a Gothic point.
    t=angles(n)+radians(phase)
    a,d=[np.sign(k)*abs(k)**sq for k in (np.sin(t),np.cos(t))]
    rr=[]
    for r in rows:
        y,w,h,x,z=(*r,0,0)[:5]
        rr.append(np.stack([x+w*a,y-bend*np.maximum(0,d)**5,z+h*d],1))
    skin(rr,c)
def kite(p,w,h,t,c,trim=None,peak=.47):
    with b.at(p):
        V=np.array([(0,h,0),(-w,h*peak,0),(-w*.85,-h*.37,0),(0,-h,0),(w*.85,-h*.37,0),(w,h*peak,0)])
        u=V*.88+[0,0,t*.28] if trim else V
        if trim:skin([V,u],trim,cap=False)
        tri([[a,d,(0,h*.1,t)] for a,d in zip(u,np.roll(u,-1,0))],c)
        skin([V-[0,0,t*.55],V],c,cap=False)
        tri(fan((V-[0,0,t*.55])[::-1]),c)
def strap(a,d,r,c=brass,n=4):
    rod(a,d,r,c,n)
def nail(x,y,z,r=.54,c=gold):gem((x,y,z),(r,r,r*.82),c,0,5)
def wound(p,k=1):
    with b.at(p,(0,0,-13),k):
        path([(-.55,3,0,.06),(.12,1,0,.26),(-.37,-.35,0,.31),(.3,-1.2,0,.2),(.12,-3,0,.03)],ox,4)
        for y in (-1.1,1.24):
            path([(-1,y,-.6,.17),(-.85,y,.38,.22),(.84,y+.22,.38,.22),(1,y+.22,-.7,.18)],gold,4)
def tatters(p,w,h,c,k=7,back=0,wind=0):
    # Folded pieces with double-sided torn ends. Positive back trails behind.
    with b.at(p):
        for i in range(k):
            x=(i+.5)*w/k-w*.5
            a=w/k*.56
            rr=[]
            L=h*(.67+.33*(.5+.5*sin(i*31.8+2)))
            for j,u in enumerate([0,.34,.76,1]):
                f=1+u*.28
                rr.append([(x*f+a*v*(f if j<3 else .78)+wind*u*u,
                    -u*L+(h*.15*sin(i*3.1+v*2) if j==3 else 0),
                    -back*u**1.36+(1-abs(v))*.26*a+sin(i*25.9+u*4)*u*a*.53) for v in [-1,0,1]])
            for j,(r,t) in enumerate(zip(rr,rr[1:])):
                F=[]
                for m in range(2):F.extend([[r[m],t[m],t[m+1]],[r[m],t[m+1],r[m+1]]])
                tri(F+[q[::-1] for q in F],c if i%3 or j<2 else (plum if c==wine else c))
def seam(p,q,w,c=gold):
    # scraped grooves
    a=np.array(p);d=np.array(q)
    u=norm(np.cross(d-a,[0,0,1]))*w
    m=a*.35+d*.65
    t=[[a,m+u,d],[a,d,m-u]]
    tri(t+[v[::-1] for v in t],c)
def arch(p,w,h,c=gold):
    with b.at(p):
        for s in S:
            path([(s*w,-h*.63,0,w*.12),(s*w,h*.4,0,w*.14),(.61*s*w,h*.72,0,w*.16),(0,h,0,w*.08)],c,4)
def leg(s):
    part('leg_'+lr(s),(s*6.8,45,0))
    with flip(s),b.at((6.8,0,0)):
        # cuisse over chausses, ridged poleyn and strapped greave
        shell([(21,3.55,3.8,1.25,1),(29,4.55,4.5,1,.8),(41,5.9,6.1),(47,4.7,5)],mail,7)
        shell([(26,4.35,4.6,1,1),(27,4.65,5,1,1),(37,5.6,5.95,.4),(41,5.3,5.7)], [bronze,A,D],8,bend=1.2)
        shell([(3,3.7,4,2),(7,3.3,3.65,2),(15,4.45,4.65,1.7,-.25),(19.5,4.6,4.2,1.5,.48),(22.8,3.85,3.8,1.3,1)],[D,A,A,bronze],8)
        with b.at((1.6,13,3.95),(-7,0,0)):
            kite(O,3.28,8.5,1.48,A,E)
            gem((0,1,1.45),(.36,6,.28),E)
        kite((1.26,22.5,4.6),4.5,5.32,2.65,D,T)
        gem((1.26,23.2,7.04),(1.18,2.74,.52),T)
        with b.at((5.2,23,1.2),(3,74,12)):kite(O,3.4,3.78,1.4,A,E)
        shell([(5.6,3.97,4.23,2),(6.7,3.85,4.13,2)],bronze,8)
        with b.at((2,0,0),(0,9,0)):
            shell([(0,4.44,7.75,0,2.8),(1.45,4.55,7.87,0,2.8),(3.1,4.26,7.49,0,2.6),(5.7,3.7,4.75,0,.2)],[leather,A,D],8,.52,phase=22.5)
            for i in range(2):
                with b.at((0,3.92-i*.95,4.3+i*2.72),(21,0,0)):
                    shell([(-.7,4.1,2.16),(0,4.31,2.25),(.61,3.84,1.79)],[E,A],6,.52)
        # articulated tassets travel with the thigh
        for i in range(2):
            with b.at((.37,38+i*5,5.7-i*.42),(-9,7,-5)):
                kite(O,5.99,6.25,2.07,D if i else A,T if i else E,.69)
                for u in S:nail(4.36*u,1.3,.68,.44)
        if elite or heavy:
            for y,z in [(11,-.36),(17,.05),(30,1)]:
                shell([(y,4.66,4.77,1.6,z),(y+1.15,4.64,4.75,1.6,z)],bronze,10)
            for u in S:
                strap((1.25,24,6.9),(1.26+u*3.3,25,5),.25,T)
                nail(1.26+u*2.85,22,5.94,.58)
            wound((-.6,38.5,7.38),.86)
        with lo():
            shell([(0,4.66,7,2,2.5),(6,3.7,4,2),(23,5,5,1,1),(46,6.5,7)], [D,A,D],6 if elite else 5)
            if elite:
                kite((.3,40,6),6.1,8,2,A,T)
                kite((1.26,22,4),5,5,3,A,T)
def chest():
    part('body',(0,46,0))
    shell([(40,12,7.2),(45,13,8.7),(55,10,7),(68,13.1,8.7),(78,14,7.4)],mail,10)
    # cuirass, rolled rims, articulated lower lames
    for j in range(3):
        w=14.7-j*1.46
        shell([(43+j*4,w,9-j*.44),(44+j*4,w+.07,9.18-j*.44),(48+j*4,w-1.25,8.28-j*.44)], [bronze if j==0 else E,D],10,bend=1)
    shell([(53,11.94,8.63),(57,11,8.15),(64,13,9.8),(70,16.25,11.66),(74,16.9,11.75),(79.3,15,8.1),(81.5,9.51,7.2)], [leather,D,A,A,A,D],12,.86,2)
    for i in range(2):
        shell([(57+i*4,11.56+i*1.31,8.98+i*.77),(57.78+i*4,11.79+i*1.31,9.31+i*.77),(61.83+i*4,13.2+i*1.6,10.18+i*1.03)], [T if not i else E,D],12,bend=3)
    shell([(49.2,13.8,9.46),(52.7,13,9.19)],leather,12,.76)
    kite((0,50.7,9.44),3.95,3.47,1.5,bronze,T)
    nail(0,50.7,10.95,1)
    tatters((0,49,9.18),7.6,24 if not elite else 33,C,5,-2.6,-1.4)
    if not elite:tatters((0,53,-9.2),21,29,C,7,8,-3)
    shell([(77,8.3,7.6),(83.77,6.75,6.7),(85.82,6.43,6.5)], [black,bronze],10)
    orb((0,84,1),(5.8,4.9,5.6),glow,8,.88,3)
    for s in S:
        with flip(s):
            rod((11,77,0),(X,77,0),4.26,black,8,v=4.88)
            rod((14.6,77,0),(X,77,0),4.38,glow,7,.78)
            # lines of the ogival breastplate
            with b.at((0,0,.1)):
                path([(0,59,10,.17),(5,65,10.91,.54),(10,71,9.77,.57),(14,74.6,7.24,.07)],E,4)
            for i in range(3):nail(6.4+i*1.88,70.6+i*2.06,11.03-i*.84,.45)
            strap((8.7,77,-7.4),(3,61,-9.41),.71,bronze)
        with lo():rod((10*s,77,0),(s*X,77,0),4,mail,4)
    kite((0,70.8,11.67),4.4,9,1.6,D,T)
    gem((0,70,13.08),(1.5,5.66,.92),void)
    gem((0,70.9,13.87),(.52,2.86,.36),glow,1)
    wound((-6.6,71,10.84),.97)
    if who=='bolt':shield(True)
    if who!='bolt':harness()
    if elite:mantle()
    if who!='bolt':livery()
    with lo():
        if not elite:
            gem((0,70,11.15),(3.3,6,1.8),brass,0,4)
            gem((0,70,12.97),(.78,3,.57),glow,1,4)
        shell([(39,14,9),(56,10.5,8),(72,17.5,12),(82,12,8)],[D,D,A],8 if elite else 6)
        thorn((0,49,8),(0,25,11),5,C,4)
        if elite:
            shell([(49,14,9.5),(52,13,9.3)],bronze,8)
            kite((0,70,11),5,10,2,D,T)
            shell([(77,12,10),(83,9,9)],bronze)


def arm(s):
    part('arm_'+lr(s),(X*s,77,0))
    with flip(s),b.at((X,77,0)):
        shell([(-32,3.53,3.5,1,4),(-20,4.19,4.26,1,-.12),(-10,4.06,4.1,.64),(-1,4.96,5.5)],mail,8)
        shell([(-17,4.41,4.56,1),(-15.8,4.67,4.82,1),(-9,5,5,.58)], [bronze,D],8)
        orb((1,-18.2,-.3),(4.72,4.6,4.7),D,7,0,3)
        with b.at((5,-18.1,-.4),(0,87,13)):kite(O,5,4.69,2,A,E)
        with b.at((1,-25,1.96),(-18,0,0)):
            shell([(-6,3.75,3.71),(-5.15,4,4),(-3.97,3.71,3.83),(3.8,5.15,5.04),(4.8,5.26,5.25),(5.59,5,4.98)],[T,D,A,E,D],8)
            kite((0,.1,4.05),3.63,6.7,1.27,D,E)
            gem((0,0,5.38),(.59,4.69,.48),T)
        with b.at((1,-34,5)):
            orb(O,(4.02,4.39,4.29),void,7,0,3)
            orb((0,2.7,-.6),(3.76,2.95,3.89),wick if s<0 else glow,8,1.94 if s<0 else .78,3)
            for i in range(4):
                box((-.4,-1,-2.77+i*1.91),(6.87,5.39,1.76),D,.31 if elite else 0,(0,0,9))
            kite((0,0,3.75),3.77,3.16,1.53,A,T)
            with b.at((3.11,.12,0),(0,90,-7)):
                kite(O,4.18,3.98,1.64,A,E)
            if s<0:
                with b.at((3.97,1,0),(0,90,-7)):
                    gem((0,0,.71),(1.25,2,.69),wick,2.12)
                weapon()
            if who=='warder' and s>0:shield()
        paul(s)
        with lo():
            shell([(-38,3.88,4.29,1,5),(-19,4.84,4.78,1),(-4,5.53,5.36)],[A,D],6 if elite else 5)
            shell([(-10,7.34,8.7,1),(-2,8,9,1),(6,5,5)], [D,A],7 if elite else 5)
            if who!='bolt':
                gem((1,-31,4.72),(3.98,1.42,4.1),wick if s<0 else bronze,1.7 if s<0 else 0,4)
            if elite:
                kite((1,-25,6),3.9,6.72,2.35,D,T)
                kite((1,-1,8.29),6.14,7.75,2.44,A,T)
                for j in [-1,1]:
                    thorn((4,1,5*j),(9,11,6*j),4.1,A,5)
                if who=='castellan':
                    for i in range(9):
                        a=i*2*pi/9
                        thorn((1+8.15*sin(a),1,9.1*cos(a)),(1+8.88*sin(a),-11,9.72*cos(a)),1.55,brass if i%2 else gold,4)
                shell([(-11,8.3,9,1),(-9,8,9,1)],T,6)
                orb((1,-31,5),4.34,glow,5,1.65 if s<0 else .6,2)
def paul(s):
    w=1 if who!='pike' else .8
    with b.at((.88,0,0),(0,0,12),(w,1,1)):
        for i in range(2):
            y=-11.18+i*3.2
            shell([(y,6.78+i*.3,7.24+i*.6),(y+.67,6.93+i*.3,7.46+i*.6),(y+4.1,6+i*.54,7+i*.6)], [T if not i else E,D],9,.83,1)
        shell([(-4.4,8.33,9.02),(-3.48,8.68,9.3),(-2.45,8.55,9.14),(2.1,7.79,8.49),(5.8,5.2,5.39),(6.67,2.3,2.87)], [T,bronze,A,A,E],10,.82,1)
        kite((.38,-.42,8.96),4.3,5.3,1.6,D,T)
        nail(.38,-.3,10.61,1.49)
        for i in S:nail(4.83*i,-2,8.14,.58)
        with b.at((7.87,-.43,0),(0,90,0)):
            kite(O,5.1,5.87,2.35,A,T)
            if s==1 or elite:wound((0,0,2.16),1.1)
        if who in ('maul','gaunt','castellan'):
            for j in range(3):
                with b.at((4.5,2.8,(j-1)*4.92),(0,(1-j)*26,-32)):
                    kite((0,2.1,0),3.18,6.2-j*.63,1.87,D,T)
                    gem((0,2.2,1.46),(.57,3.71,.74),T)
        if who=='castellan':keys(1)
        if elite:flutes(s)
def helmet():
    part('head',(0,84,1))
    with b.at((0,84,1),k=(.86,.895,.87) if heavy else (.91,.942,.95) if not elite else (1,.941 if who=='gaunt' else 1,1)):
        if heavy:bell()
        elif who=='castellan':lock()
        else:
            joust=who=='gaunt'
            long=who=='pike'
            shell([(-3,5,5),(2,6.5,6.9),(9,6.87,7.38),(13,4.73,5)],[D,void,black],12)
            orb((0,6.53,1.4),(6.84,1.92,7.89),wick,12,1.38,3)
            shell([(-.95,5.87,6.13,0,1),(0,6.98,7.38,0,1),(4.16,7.12,8.69,0,1.14),(5.76,7.09,9.16,0,1.16)], [T,A,A],12,.83,1.05)
            # Slotted falling bevor
            for s in S:
                with flip(s):
                    with b.at((3.11,2.34,8.99),(-12,30,0)):
                        for i in range(4 if joust else 3):
                            x=i*1.3-1.39
                            gem((x,.26,x*-.21),(.39,1.64,.45),void)
                            if i==1:gem((x,.54,.28),(.16,1,.15),glow,.83)
                    nail(6.14,4.56,5.64,.69)
                    with b.at((6.83,6.88,.14),(0,90,0)):disc(O,1.39,1.6,brass,8)
            # swept tail or heavy tilting helm
            tail=8.9 if long else (2.7 if not joust else 0)
            shell([(8,7.74,8.93+tail*.5,0,-tail*.5),(8.76,7.9,9.46+tail*.5,0,-tail*.5),(10.35,7.5,8.33+tail*.25,0,-tail*.42),(14,6,6.7,0,-.74),(15.82,2.09,3.17,0,-1),(16,0,0,0,-1)], [T,D,A,A,E],12,.9,1.75)
            for s in S:
                with flip(s):
                    path([(0,6.21,9.58,.41),(4.27,7.27,8.07,.53),(7.3,8.02,3.1,.23)],T,5)
            gem((0,6.1,9.61),(.61,3.42,1.41),T)
            if joust:
                tournament()
                for s in S:
                    with flip(s):
                        with b.at((3.8,1.63,6.64),(0,41,0)):
                            plate([(-5,2.42),(-5,-3.9),(3,-4.3),(5,3.89)],1.67,1.51,D,T)
                            for i in range(5):gem((-3.46+i*1.6,-.14,2.51),(.33,1.94,.34),black)
                shell([(-3,9.46,9.32),(-2,9.18,9.45),(1,7.62,8.12)],[gold,D],14,.73,1.52)
            elif who=='bolt':
                shell([(7.7,11,11),(8.34,11.48,11.52),(11.94,6.98,7.32)], [T,D],12,bend=.7)
            if not long:
                path([(0,8.66,9,.3),(0,14.23,5.3,.86),(0,16,-1,1.03),(0,12,-6,.54),(0,6,-8,.18)],T,5)
            with lo():
                shell([(-1,6,7),(5,7.3,9.45),(7,7.3,9.65),(10,8,9+tail*.48,0,-tail*.5),(16,4,4)], [A,glow,D,A],6)
                if who=='bolt':lat([(8,11.72),(10.4,6.9)],D,6)
                if joust:
                    shell([(-2,8,8,0,1),(5,7.7,10,0,1)],A,8,bend=1)
                    shell([(7,8.5,10.32),(8.7,8,10)],T,8,bend=1.41)
def bell():
    shell([(-3,11.8,11.8),(-2.15,12.12,12.12),(-.88,11.74,11.74),(1,9.31,9.31),(4.3,8.46,8.46),(11.9,7.64,7.64),(13.5,6.46,6.46),(14.38,3.13,3.13)],[gold,bronze,brass,bronze,brass,bronze,T],16)
    hoop((0,14.1,0),2.88,1.13,bronze,10)
    for y,r in [(1.8,9.47),(3,9.03),(10.88,8.16),(12,8.13)]:lat([(y,r),(y+.52,r-.11)],T,16)
    for i in range(12):
        with b.at(r=(0,i*30,0)),b.at((0,6.97,7.92),(-6,0,0)):
            kite(O,1.43,3.67,.51,void,bronze)
            gem((0,0,.46),(.5,2.34,.23),glow,1.09)
    with b.at((-2,0,10.54),(-28,0,0)):wound(O,1.41)
    with lo():
        lat([(-3,12),(4,8.7),(13,7.37),(16,2)],[bronze,brass,T],8)
        for i in range(6):
            with b.at(r=(0,i*60,0)):gem((0,7,8.27),(1,3,1.14),wick,1.23,4)


def shield(back=False):
    # Rabbeted boards, raised midrib and defaced gate crest
    loc=(0,62,-15.5) if back else (4,1,12)
    with b.at(loc,(0,180,0) if back else (0,12,-3),.89 if back else 1):
        v=[(0,34),(-13.5,29.4),(-15,24),(-14,-23),(-10,-29),(0,-33),(10,-29),(14,-23),(15,24),(13.5,29.4)]
        plate(v,0,3.2,leather,bronze,be=.08)
        with lo():plate(v,0,4,D,T,be=.13)
        for s in S:
            with flip(s):
                with b.at(r=(0,10,0)):
                    plate([(0,33),(13,28.73),(14.22,23),(13.3,-22),(9.5,-28),(0,-32)],3.45,2.76,D,T,be=.105)
                    for y in [-23,-12,0,12,23]:nail(12,y,4.94,.66)
                    for i in range(3):
                        seam((1+i*2,-13+i*1.5,4.9),(6+i*2,-3+i*2,4.91),.28,E)
                    plate([(0,19),(9,16),(8,4),(0,-3)],5,.54,C,brass)
                    for i in range(2):
                        x=1.5+i*3.87
                        box((x,9,5.47),(1.64,11-i*4,.56),brass)
                        gem((x,14.8-i*2,5.51),(1.54,1.92,.41),gold)
                    for i in range(6):
                        y=1+i*2.41+sin(i*3.7)
                        h=y+s*(4+3*sin(i*4.8))
                        seam((-.2,y,5.86),(9,h,5.81),.52+.35*sin(i),black)
                        seam((0,y-.37,5.9),(9,h-.7,5.9),.23,rim)
                for y in [-13,13]:strap((0,y,-2),(s*12,y,-1.6),1,bronze)
        gem((0,-16,5.21),(1.61,14,1.74),A)
        kite((0,25,5.13),3.69,6,1.42,A,T)
        wound((-8,-16,3.63),1.62)
        if not back:
            rod((0,0,-12),(0,0,0),1.8,leather)
            with lo():rod((0,0,-12),(0,0,0),2,leather,4)
        else:
            for s in S:rod((s*7,10,-1),(s*7,10,-8),1.8,leather,5)
def weapon():
    if who=='bolt':
        rod((-2,0,0),(10,0,0),1.58,leather,6)
        with lo():rod((0,0,0),(11,0,0),2,brass,4)
        with b.at((9.5,-2.5,2)):bow()
        return
    # All blade and shaft axes local +Y
    angle=dict(warder=78,pike=82,maul=82,castellan=87,gaunt=87)[who]
    with b.at(k=(1/.83,1,1/.92) if who=='pike' else (1/1.08,1,1) if who=='castellan' else 1), b.at(r=(angle,18 if who!='pike' else 8,0)), b.at(r=(0,(68 if who=='pike' else 57) if who!='maul' else 0,0)):
        if who in ('castellan','warder'):sword()
        if who=='pike':
            rod((0,-43.33333333,0),(0,127,0),1.04,wood,9)
            for y in [-42,-14,10,47,94,108,116]:
                lat([(y,1.51),(y+1.89,1.42),(y+2.38,1.24)],[brass,D],8)
            thorn((0,116,0),(0,140,0),3.9,A,6)
            gem((0,128,2),(1.07,11,.87),rim)
            plate([(0,111),(-10,106),(-6,115),(-1,119)],0,1.74,D,E)
            plate([(0,112),(12,102),(11,111),(13,125),(0,118)],0,2.23,A,edge)
            plate([(0,114),(7,110),(9,119),(0,117)],1.27,.45,D,T)
            kite((0,115,2),2.72,6.23,1.13,bronze,T)
            with b.at((0,107,0),(-82,0,-68)):tatters(O,6.2,22,red,4,5,5)
            with lo():
                rod((0,-43,0),(0,123,0),1.33,wood,5)
                thorn((0,114,0),(0,140,0),4,A,4)
                plate([(-10,111),(12,103),(13,123),(0,118)],0,2,A)
        if heavy:
            box((0,19,0),(3.6,70,3.6),wood,.39)
            for y in [-15,-6,6,28,34,49,53]:lat([(y,3.22),(y+1.46,3.09)],bronze if y>0 else brass,8)
            for i in range(6):box((0,10+i*2,0),(4.16,1.79,4.16),leather,0,(0,0,7))
            with b.at((0,43,0),(0,90,0)):
                box(O,(32,17,16),stone,2.08)
                for s in S:
                    with flip(s):
                        box((14.67,0,0),(3.33,18,17),ash,1)
                        box((11.21,0,0),(2.31,17.86,16.52),bronze,.44)
                        for t in S:
                            for y in [-6,0,6]:nail(11.3,y,t*8.31,.69)
                            with b.at((15,0,0),(0,90,0)):
                                kite((0,0,.99),7,8,1.1,stone,bronze)
                for t in S:
                    with b.at(r=(0,0 if t==1 else 180,0)):
                        kite((0,0,8),6.96,7.46,1.18,stone,ash)
                        wound((2,.52,9.32),1.7)
                with lo():box(O,(33,18,17),stone,.91)
            with lo():box((0,17,0),(4,68,4),wood)
        if who=='gaunt':lance()
def sword():
    king=who=='castellan'
    m=-21.285714 if king else -10
    end=68 if king else 54
    g=11 if king else 6
    rod((0,m+2,0),(0,g+2,0),1.54,leather,8)
    gem((0,m+3,0),(3,3,3),brass,0,8)
    for y in np.arange(m+6,g,2.09):lat([(y,1.8),(y+.65,1.75)],bronze,7)
    for s in S:
        with flip(s):
            plate([(0,g-1.74),(6,g-1),(12,g-4),(10,g),(5,g+2),(0,g+2)],0,3,A,T)
            if king:gem((10,g-.3,0),(1.68,5,1.76),gold)
    # Lenticular cutting edge, chipped belly
    rr=[]
    for y,x,w,t in ([(g,0,4.35,2),(21,0,5.14,2),(53,0,4.8,1.92),(60,0,5.74,1.82),(end,0,0,0)] if king else [(g,0,2.5,1.31),(22,.4,3.69,1.35),(41,2,5.13,1.32),(46,2.3,4.84,1.23),(end,6.6,0,0)]):
        rr.append(np.array([(x+a*w,y,d*t) for a,d in [(0,1),(.7,.76),(1,0),(.7,-.76),(0,-1),(-.7,-.76),(-1,0),(-.7,.76)]]))
    skin(rr,D if king else steel)
    for q in b.k['s'][-(len(rr)-1):]:
        for i in [1,2,5,6]:q['c'][i*2:i*2+2,:,:3]=color(edge)
    for t in S:
        with b.at(r=(0,0 if t==1 else 180,0)):
            kite((0,g,1.64),4.43,5.2,1.83,bronze,T)
            if king:
                gem((0,35,2),(.68,23,.45),brass)
                for y in [18,28,38,48,57]:
                    kite((0,y,2.19),2.26,3.22,.6,D,T)
                    nail(0,y,2.76,.66)
                for y in [19,55]:
                    box((0,y,0),(10.18,1.65,4.32),bronze,.28)
            else:seam((-.69,12,1.4),(2.1,46,1.47),.36,edge)
    with lo():
        rod((0,m,0),(0,g,0),2,leather,4)
        box((0,g,0),(22,3,3),T)
        skin([rr[0][::2],rr[-3][::2],rr[-1][::2]],steel)
def bow():
    # Stock along +Z. recurved limbs lie across X.
    box((0,4,9),(4.6,4.38,52),wood,.57)
    box((0,6.3,11),(3.36,.63,46),A)
    box((0,3.42,-13),(5.2,7.2,13),hide,.7)
    for z in [-17,0,18,31]:box((0,4,z),(5.17,4.74,1.63),bronze)
    for s in S:
        with flip(s):
            path([(0,4,25,2.5),(13,4,25,2.04),(23,4,21,1.47),(30,4,14,.92),(33,4,16,.31)],A,6)
            path([(30,5,14,.28),(0,8,-5,.27)],ash,4)
            rod((29,3.91,15.22),(31,4,13.63),1.36,T,6)
            with b.at((5,4,-6),(0,90,0)):
                disc(O,4.1,2.31,D,9)
                disc((0,0,1),2.93,.93,brass,9)
                if s==1:
                    rod(O,(0,6,2),.62,T)
                    rod((0,6,2),(0,6,5),.79,hide)
            with lo():path([(0,4,25,2.86),(18,4,24,2.1),(33,4,14,1)],A,4)
    hoop((0,4,36),(4,5),.74,bronze,8,4,ang=(90,0,0))
    with lo():box((0,4,8),(5,5,54),wood)
def arrow():
    p=(-X-10.5,48.5,23)
    part('arrow',p)
    with b.at(p):
        rod((0,0,-22),(0,0,19),.61,ash,6)
        thorn((0,0,16),(0,0,22),2.04,rim,5)
        for s in S:box((s,-.14,-16),(1.03,.48,7),red,0,(0,s*6,0))
        with lo():rod((0,0,-22),(0,0,22),.76,ash,3)
def knight():
    global X,A,D,E,T,C,elite,heavy
    elite=who in lords
    heavy=who=='maul'
    X=dict(warder=20,pike=19.5,bolt=20,maul=21.5,castellan=21,gaunt=20.6)[who]
    A,D,E,T,C=dict(warder=(steel,iron,rim,brass,wine),pike=('48616a','273643','8f9f9e',brass,teal),
        bolt=('675458','392f38','a58f80',brass,red),maul=('505563','292c38',rim,brass,wine),
        castellan=('343649','171826','827161',gold,plum),gaunt=('707984','393748','aeaeb7','cab899',blue))[who]
    for s in S:leg(s)
    chest()
    helmet()
    for s in S:arm(s)
    if who=='bolt':arrow()
    finishing()


def build(name):
    global who,parts
    who=name;parts={}
    if name=='mastiff':mastiff();hound_trim();hocks()
    elif name=='censer':censer();scripture()
    else:knight()
    scale=dict(warder=(1,1,1),pike=(.83,1,.92),bolt=(.96,1,1),maul=(1.51,1,1.18),castellan=(1.08,1,1),gaunt=(.91,1,.94)).get(name,(1,1,1))
    pts=np.concatenate([gather(obj.k,'p') for obj,p in parts.values()]).reshape(-1,3)
    span=np.ptp(pts[:,1]) if name=='censer' else (100 if name=='mastiff' else pts[:,1].max())
    unit=heights[name]/(span if name=='censer' else 100)
    battle_damage(name)
    joints[name]={}
    total=B()
    costs=[]
    allpoints=[]
    for key,(obj,p) in parts.items():
        joints[name][key]=(p*unit*scale).round(6).tolist()
        for k in (obj.k,obj.detv,obj.farv):
            for d in k.get('s',[]):
                if key=='head' and name!='mastiff':
                    d['p'][...,1]=84+(d['p'][...,1]-84)*16/(span-84)
                if key.startswith('leg') and name!='mastiff':
                    stance=np.clip(1-d['p'][...,1]/45,0,1)
                    sign=1 if key=='leg_l' else -1
                    d['p'][...,0]+=sign*stance*(3 if name!='pike' else 2)
                    d['p'][...,2]+=sign*stance*3
                d['p']*=scale
                d['n']=norm(d['n']/scale)
                d['uv']=d['uv']*unit
                if k is obj.farv:total.k.setdefault('s',[]).append(dict(d,p=d['p']*unit,c=d['c'].copy()))
                else:
                    allpoints.append(d['p']*unit)
                    temper(d)
                d['p']=(d['p']-p*scale)*unit
        costs.append((count(obj.k)+count(obj.detv),count(obj.farv)))
    pts=np.concatenate(allpoints).reshape(-1,3)
    L=pts.min(0);U=pts.max(0)
    cost,far=map(int,np.sum(costs,0))
    print(name,cost,far,costs,'range',(L).round(3),(U).round(3),flush=True)
    parts['all']=(total,np.zeros(3))
    stats[name]=(cost,far,U-L)
    saving=not {'draft','reuse'}&set(args)
    if saving:
        assert cost<=limits[name] and far<=(1800 if name in lords else 500)
        horizon(total,name,unit,scale)
    for key,(obj,p) in parts.items():
        if saving:
            obj.save('fo_'+name+'_'+key,heights[name]*.085,14,ground=key.startswith('leg') or key=='all')
        for level,k in [('mesh',obj.k),('det',obj.detv),('far',obj.farv)]:
            if count(k):
                raw[name,key,level]=(gather(k,'p'),gather(k,'c'),gather(k,'u2'))
def temper(d):
    if d['u2'][0,0,1]:return
    x,y,z=d['p'].transpose(2,0,1)
    grain=np.sin(x*4+y*5+z*7)
    p=np.sin(x*.75+z*.72)*np.cos(y*.64-z*.73)
    c=d['c'][...,:3]
    c*=np.clip(.97+.25*p+.095*grain,.65,1.34)[...,None]
    if d['u2'][0,0,0]==kit.L['brushed']:
        r=np.clip((p-.54)*1.32,0,.6)[...,None]
        c[:]=c*(1-r)+r*color(rust)
    np.minimum(c,.748,out=c)
def main():
    choices=[name for name in names if name in args] or names
    for name in choices:build(name)
    if 'draft' not in args:
        for name in choices:validate(name)
        if len(choices)==8:
            (root/'joints.json').write_text(json.dumps(joints,indent=2)+'\n')
            (root/'triangles.json').write_text(json.dumps(record,indent=2)+'\n')
    for name in choices:measure(name)
    if 'motion' in args:
        for name in choices:motion(name)
    if any(opt in args for opt in ['review','turn','line','play','night','outline']):
        studio()
        if 'review' in args or 'line' in args:
            for lod in [False,True]:lineup('kept',choices,lod)
        for name in choices:
            if 'review' in args or 'turn' in args:lineup(name,[name],turn=True)
            if 'review' in args or 'play' in args:combat(name)
        if 'outline' in args or 'review' in args:lineup('outline_40m',choices,outline=True)
        if 'review' in args or 'night' in args:lineup('vigil',choices,night=True)
air=['censer']
beasts=['mastiff']

def count(k):return sum(len(d['p']) for d in k.get('s',[]))
def gather(k,key):return np.concatenate([d[key] for d in k['s']])
def pose(name,mode='rest',u=1):
    j={k:np.array(v) for k,v in joints[name].items()}
    data={k:(v,np.eye(3)) for k,v in j.items()}
    if mode=='rest':return data
    if mode=='guard':
        if name in air:return data
        if name=='mastiff':
            data['head']=(j['head'],rot(6,11,0))
            return data
        data['arm_l']=(j['arm_l'],rot(-9,0,6))
        data['arm_r']=(j['arm_r'],rot(-10,0,-8))
        if 'arrow' in j:
            q,D=data['arm_r'];data['arrow']=(q+D@(j['arrow']-j['arm_r']),D)
        return data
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
                hit=s<0
                arc=10 if name in ('castellan','maul','pike') else 18
                strike=dict(warder=-31,maul=-21,pike=-26,castellan=-20,gaunt=-24,bolt=-30)[name]
                D=A@R(*([(-168,0,s*12),(strike,10,s*10),(-29,s*5,s*14),(-14,-s*arc,s*10)] if hit else [(-38,0,s*18),(-23,0,s*16),(8,0,s*21),(-31,s*15,s*21)])[m])
                if stroke:D=A@rot(-168+(168+strike)*u,10*u,s*(12-2*u)) if hit else A@rot(-38+15*u,0,s*(18-2*u))
                if hit and name=='bolt':
                    D=A@R(*[(-65,0,-22),(-30,0,-12),(-22,-14,-19),(-22,15,-19)][m])
            elif key=='head':D=A@R([8,-14,-8,0][m],[6,0,-12,0][m])
            elif key=='tail':D=A@R(0,[14,-7,12,0][m])
            data[key]=(q,D)
        if 'arrow' in j:
            q,D=data['arm_r'];data['arrow']=(q+D@(j['arrow']-j['arm_r']),D)
        if dog:
            bottom=min((raw[name,k,'mesh'][0]@R.T+x)[...,1].min() for k,(x,R) in data.items())
            data={k:(x-[0,bottom,0],R) for k,(x,R) in data.items()}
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
    sc.render.threads_mode='FIXED';sc.render.threads=14;sc.render.use_persistent_data=True;sc.render.resolution_percentage=100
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
    mat=bpy.data.materials.new('Garrison');mat.use_nodes=True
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
    key.data.energy=.52 if nite else 4.1;rim.data.energy=2.12 if nite else 3.7
    key.data.color=(.48,.61,1) if nite else (1,.88,.76)
    world.inputs[0].default_value=(.014,.023,.054,1) if nite else (.38,.49,.69,1)
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.cycles.samples=2 if title=='outline_40m' else f
    sc.render.filepath=str(pic/(title+'.png'))
    bpy.ops.render.render(write_still=True)
def ortho(w,h,y,span,angle=.09):
    cam.data.type='ORTHO';cam.data.ortho_scale=span
    cam.location=(0,-70,y+70*np.tan(angle));cam.rotation_euler=(pi/2-angle,0,0)
def lineup(group,items,lod=False,turn=False,night=False,outline=False):
    arr=[]
    for name in items:
        for angle in ([0,79,158] if turn else [(-28 if name not in beasts else -56)]):
            if outline:
                angle=dict(warder=6,pike=-19,bolt=6,maul=-24,mastiff=-65,censer=2,castellan=-34,gaunt=-36)[name]
            if night:
                angle=dict(warder=-12,pike=-23,bolt=16,maul=-26,mastiff=-56,censer=-8,castellan=-22,gaunt=30)[name]
            arr.append(assembly(name,mode='guard' if night else 'rest',yaw=angle,lod=lod))
    H=max(a[0][...,1].max() for a in arr)
    if not turn:
        post=B();post.box((0,.9,0),(.13,1.8,.13),'paint',color(brass))
        post.box((0,1.76,0),(.38,.08,.14),'paint',color(gold),emit=.65)
        arr.insert(0,tuple(gather(post.k,k) for k in ['p','c','u2']))
    gap=H*(.36 if outline else .065 if turn else .105)
    W=sum(np.ptp(a[0][...,0])+gap for a in arr)
    x=-W*.5+gap*.5
    for idx,a in enumerate(arr):
        center=x-a[0][...,0].min()
        place(a,(center,0,0))
        if night and idx>0:
            light=bpy.data.lights.new('Fire','POINT')
            light.energy=112;light.color=(1,.45,.13);light.shadow_soft_size=.44
            ob=bpy.data.objects.new('Fire',light);sc.collection.objects.link(ob)
            ob.location=(center-.87,-1.51,min(a[0][...,1].max()*.8,2.25))
        x+=np.ptp(a[0][...,0])+gap
    W+=gap;hh=H*1.24
    px=(1610 if turn else 3120) if 'draft' not in args else (980 if turn else 1480)
    py=int(px*hh/W)
    ortho(px,py,H*.5,W,.068)
    if outline:
        cam.data.type='PERSP'
        cam.data.lens=cam.data.sensor_width*40/(W*1.07)
        cam.location=(0,-40,1.8)
        cam.rotation_euler=(pi/2+np.arctan((H*.5-1.8)/40),0,0)
        mat_black=bpy.data.materials.new('Outline')
        mat_black.use_nodes=True
        nt=mat_black.node_tree
        em=nt.nodes.new('ShaderNodeEmission')
        em.inputs[0].default_value=(.004,.007,.018,1)
        nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs[0])
        for ob in sc.objects:
            if ob.name.startswith('cast'):ob.data.materials[0]=mat_black
        ground.hide_render=True
        px=2100;py=int(px*hh/W)
    shot(group+('_far' if lod else ''),px,py,2 if 'draft' in args else (4 if turn or lod else 6),night)
    ground.hide_render=False
    clear()
def combat(name):
    # Perspective projection into a sheet, then one Blender render with flat
    # preview lighting per triangle. Keep the eye at 1.8 m. Distances measured
    # in the ground plane from the nearest surface. Last column uses a longer lens.
    global mat
    w=155 if 'draft' in args else 320
    dst=[5,10,25]
    allp=[];allc=[]
    def tile(p,c,x,y):
        allp.append(p+[x,-y,0]);allc.append(c)
    for i,(mode,yaw) in enumerate(zip(['guard','wind','blow','stagger'],[-24,58,-41,-16])):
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
                col=T*(.22+.78*ao)*([.095,.11,.19]+K*[1.76,.76,.23]/(1+.15*np.linalg.norm(C-A.mean(1),axis=1)[:,None])+B*[.21,.45,.74] if ni else [.31,.38,.51]+K*[1.17,1.05,.91]+B*[.45,.65,.86])
                col+=spec*shine*(.22 if ni else 1.)+T*v[front,0,1:]*[2.2,3.1][ni]
                tile(p,col,j+3*ni,i)
                u=.494
                plane=np.array([[[-u,-u,0],[u,-u,0],[u,u,0]],[[-u,-u,0],[u,u,0],[-u,u,0]]])
                tile(plane,np.tile([.023,.035,.069] if ni else [.159,.218,.33],(2,1)),j+ni*3,i)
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
    cam.data.type='ORTHO';cam.data.ortho_scale=6;cam.location=(2.5,-1.5,7);cam.rotation_euler=O
    ground.hide_render=True;sc.cycles.use_denoising=False
    shot(name+'_combat',6*w,4*w,2 if 'draft' in args else 4,True)
    ground.hide_render=False;sc.cycles.use_denoising=True
    clear()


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
            assert np.all(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>1e-11), (name,tag,lev)
            assert len(idx)>0 and np.all(np.linalg.norm(g['NORMAL'],axis=1)>.95)
            raw[name,tag,lev]=p,c,v
            costs[lev]=len(idx)
        full=costs['mesh']+costs.get('det',0)
        record[name][tag]=(full,costs['far'])
        if tag!='all':total+=full
    assert total==stats[name][0]<=limits[name]
    assert record[name]['all'][0]==stats[name][1]<=(1800 if name in lords else 500)
    # Whole mesh is exactly the union of part far meshes in bind position.
    cloud=np.concatenate([raw[name,tag,'far'][0]+p for tag,p in joints[name].items()])
    assert np.allclose(cloud,raw[name,'all','mesh'][0],atol=2e-6)
    if name=='bolt':
        from mathutils.bvhtree import BVHTree
        def tree(p):return BVHTree.FromPolygons(p.reshape(-1,3).tolist(),np.arange(p.size//3).reshape(-1,3).tolist(),all_triangles=True)
        aa=raw[name,'arrow','mesh'][0]+joints[name]['arrow']
        arm=tree(raw[name,'arm_r','mesh'][0]+joints[name]['arm_r'])
        print('arrow rail contacts',[len(tree(aa+[0,0,k]).overlap(arm)) for k in np.linspace(0,1.3,10)])
    print('verified',name,total,record[name]['all'],flush=True)

def keybit(p,turn,tilt,k,i):
    c=[brass,gold,bronze,'a39371','95603a'][i%5]
    with b.at(p,(0,turn,tilt),k):
        # pierced bows, square pin and stepped wards
        hoop(O,1.03,.266,c,6 if i%4 else 4,3)
        rod((0,-.84,0),(0,-4.99,0),.256,c,4)
        box((.57,-4.41,0),(1.47,.73,.51),c)
        if i%3:box((.38,-3.55,0),(1.12,.36,.51),c)
        if i%6==1:rod((0,-1.84,0),(0,-1.29,0),.41,gold,5)
def keys(side=0):
    # Short rows over separate pauldrons. The rest hang on the cope.
    r=np.random.default_rng(37+side)
    if side:
        for j in range(3):
            for i in range(13):
                a=(i-1)*pi/10
                x=9.02*sin(a);z=10.17*cos(a)
                keybit((x,1.3-j*3.48,z),np.degrees(a)+r.uniform(-34,34),r.uniform(-14,14),r.uniform(.78,1.19),i+j*2)
        return
    for face in S:
        with b.at(r=(0,180 if face<0 else 0,0)):
            for j in range(6):
                for i in range(12):
                    x=(i-5.5)*2.48+r.uniform(-.39,.39)
                    y=81.3-j*3.61-3.27*(1-abs(x)/14)+r.uniform(-.54,.54)
                    z=13.76-4.2*(x/14)**2 if face==1 else 16.02+(78-y)*.31
                    keybit((x,y,z),r.uniform(-41,41)+x*1.74,r.uniform(-12,12),r.uniform(.8,1.2),i+3*j)
def mantle():
    king=who=='castellan'
    # Overlapping folded panels. Broad at hem, wind catches one corner.
    col=plum if king else blue
    cope(king)
    for s in S:
        with flip(s):
            path([(2,79,-13,2.47),(10,80,-12,3.57),(13,82,0,3.42),(11,78,8,3.01),(6,76,11,1.62)],col,7)
            with b.at((10.26,76.05,9.63),(0,27,0)):
                disc(O,3.37,1.58,bronze,12)
                hoop((0,0,.85),2.81,.45,T,10,4)
                nail(0,0,1.26,1.74)
            for i in range(4):
                path([(1,76-i*2,-14,.18),(7,77-i*1.93,-13.26,.39),(13,79-i*1.64,-10,.25)],E,4)
    if king:
        keys()
        shell([(75,10,9),(81,11,10),(83,12.46,11.16)],[D,T],16,bend=1)
        for i in range(12):
            with b.at(r=(0,i*30,0)):
                h=6 if i in [0,1,11] else (14 if i%2 else 10)
                with b.at((0,81,10.86),(11,0,0)):
                    plate([(-3,-1),(3,-1),(1.84,h*.48),(0,h),(-1.84,h*.48)],0,1.44,D,T)
                    gem((0,h*.35,.78),(.92,h*.37,.66),gold)
    else:
        # chain clasp and a long salt-stained sash
        for i in range(11):
            hoop(((i-5)*1.73,71+(i-5)**2*.19,13.66-(i-5)**2*.111),(1.29,.83),.31,T,8,4,ang=(i%2*56,0,(i-5)*10))
        for i in range(2):
            with b.at((0,79-i*2,0),(0,0,4-i*8)):
                shell([(-1,10.52,10.29),(1.3,11,10.44),(2.71,9.37,9.62)], [C,teal],14,bend=3.15)
        with b.at((6.37,51,9.72),(0,3,-5)):
            tatters(O,4,35,teal,4,-2.9,-2)
    with lo():
        tatters((0,80,-12),35,62 if king else 73,col,6,20,-10)
        if not king:
            for s in S:
                with flip(s):rod((2,72,12),(12,78,9),1.44,T,5)
        if king:
            for t in range(12):
                with b.at(r=(0,30*t,0)):
                    thorn((0,79,10),(0,87 if not t else 92,12),2.73,T,4)
            for i in range(17):
                x=13*sin(i*.56)
                thorn((x,78,13-abs(x)*.21),(x,56+i%4*2,13-abs(x)*.19),1.3,brass if i%2 else gold,4)
def lock():
    # Floating lock and its cold column of fire, open negative space under the bow
    orb((0,.87,0),(5.92,6,5.85),glow,12,1.24)
    for i in range(13):
        a=i*2.4
        gem((5*cos(a),3+(i*7)%6,4*sin(a)),(.66,2+i%4,.6),wick,1.42)
    path([(-4,7,3.5,1.34),(-4,11.3,3.5,1.31),(-2.79,13.55,3.5,1.22),(0,14.74,3.5,1.22),(2.79,13.55,3.5,1.22),(4,11.3,3.5,1.31),(4,7,3.5,1.34)],brass,9)
    v=[(-6.42,2.1),(-6.42,7.88),(-4.69,9.08),(4.69,9.08),(6.42,7.88),(6.42,2.1),(0,.1)]
    plate(v,4.33,5,brass,gold)
    for t in S:
        with b.at((0,0,4.33),(0,0 if t==1 else 180,0)):
            disc((0,5.26,2.59),3.13,.39,bronze,14)
            hoop((0,5.26,2.84),2.93,.26,gold,14)
            disc((0,5.82,2.92),1.39,.36,void,10)
            plate([(-.49,5),(-1.2,2.48),(1.2,2.48),(.49,5)],2.94,.34,void)
            gem((0,5.16,3.17),(.42,1.68,.24),glow,1.2)
            for s in S:
                for y in (3.23,7.24):nail(4.71*s,y,2.54,.48)
    with lo():
        orb((0,3,0),(6,8,5),glow,7,1.32,3)
        plate(v,4.36,5,brass,gold)
        hoop((0,10.56,4),4.21,1.4,brass,8,4)
        gem((0,5,7),(.99,2.52,.54),black)
def lance():
    rod((0,-17,0),(0,16,0),1.58,wood,9)
    gem((0,-16,0),(2.4,3,2.4),T)
    for y in np.arange(-12,5,1.64):lat([(y,1.86),(y+.42,1.87)],bronze,8)
    lat([(4,2),(8,8.3),(9,8.44),(9.8,7.8),(13,5.4),(34,3.12),(39,2.86)], [D,T,E,A,wood,hide],12)
    for i in range(12):
        with b.at(r=(0,30*i,0)):
            gem((0,11,6.53),(.78,2.84,.82),T)
            with b.at((0,23,4.27),(-6,0,0)):
                gem(O,(1.13,10.77,.44),C if i%2 else ash)
            thorn((0,36,1.49),(.16,39+(i*7%13),2.83),1.15,wood if i%2 else hide)
    for y in (14,31,35):
        r=5.87-(y-14)*.096
        lat([(y,r),(y+1.23,r+.07),(y+1.57,r-.18)],[bronze,T],12)
    thorn((0,36,0),(1.4,56,.84),2.21,ash,7)
    tatters((0,31,4.6),4,20,C,4,-6,-7)
    with lo():
        rod((0,-17,0),(0,9,0),2,wood,5)
        lat([(5,3),(9,8),(12,6),(36,3),(56,0)],[D,T,wood,ash],7)

def tournament():
    # The crest has been cut down, leaving the battered mounting.
    for s in S:
        with flip(s):
            with b.at((6.83,6.74,.24),(0,90,0)):
                hoop(O,2.36,.42,T,10)
                nail(0,0,1.12,1.31)
                plate([(-3,0),(0,4),(6,5),(4,0)],0,1.56,A,T)
    with b.at((0,0,0)):
        shell([(5,7,9,0,1),(6,7.51,10.82,0,1),(6.45,7.31,10,0,1)],[E,D],14,bend=1.1)
        for s in S:
            path([(0,8,10,.61),(5*s,8.37,7.86,.64),(7.7*s,8.7,2.5,.6),(7*s,8.79,-3,.41)],T,5)
        shell([(13.21,4.84,5.18),(14.78,4.43,5.17),(16.95,1.21,3.74)],[D,A],12)
def harness():
    for s in S:
        with flip(s):
            path([(12,78,-6,1.04),(7.72,72,-10.43,1.11),(0,66,-11.63,1.11),(-6.1,60,-9.39,1.14),(-10,52,-6.4,1.06)],hide,5)
            with b.at((7.7,72,-11),(0,150,25)):
                box(O,(3.44,2.18,.72),bronze)
                nail(0,0,.39,.67)
    with b.at((0,66,-11.63),(0,180,0)):
        kite(O,4.63,5,1.84,D,T)
        nail(0,0,1.84,1.19)
    if heavy:
        for t in S:
            with b.at(r=(0,0 if t==1 else 180,0)):
                for i in range(13):
                    x=i*2.15-12.9
                    hoop((x,62+.074*x*x,11.7-.021*x*x),(1.56,1.14),.43,bronze,7,4,ang=(i%2*51,0,x*6))

def mastiff():
    global A,D,T,E
    A=steel;D=iron;T=brass;E=rim
    part('body',(0,68,0))
    # tucked belly, deep sternum, sloping withers
    path([(0,67,-65,10,12),(0,69,-49,21,21),(0,68,-23,17,16),(0,67,9,22,24),(0,68,34,25,31),(0,73,51,19,22),(0,78,63,17,17)], [mail,black,leather,mail,D,black],10)
    for i,(z,y,w,h) in enumerate([(-46,72,23,21),(-27,73,21,17),(-10,72,22,19),(7,72,25,24),(23,71,26,29)]):
        with b.at((0,y,z),(90,0,0)):
            shell([(-12,w,h),(-10,w+.1,h+.12),(10,w-2,h-1)], [brass if i%2==0 else rim,A if i%2==0 else D],9)
    for s in S:
        with flip(s):
            with b.at((22,64,-8),(0,90,0)):
                tatters(O,44,21,wine,6,-4,5)
                kite(O,12,14,4,D,brass)
                nail(0,0,4.1,2.7)
            for z in [-27,-12,4]:
                with b.at((22,72,z),(0,90,0)):nail(0,0,1,1.52)
    path([(0,70,42,21),(0,76,58,22),(0,77,64,21),(0,77,74,18)], [hide,brass,leather],12)
    for i in range(10):
        with b.at((0,76,60),(0,0,i*36)):
            thorn((0,21,0),(0,30,-2.2),3.31,brass)
    for i in range(7):
        hoop((i*1.74,53-5.16*i,61+i*.42),(3.47,4.12),1.05,bronze,8,4,ang=(0,i%2*66,18))
    path([(10,20,64,1.2),(9,14,63,1),(12,10,61,1),(16,12,59,1),(16,16,60,.18)],brass,5)
    with lo():
        path([(0,68,-62,16),(0,69,-45,23),(0,69,-17,18),(0,68,32,27,32),(0,76,67,20)], [D,black,iron,D],7)
        rod((0,55,59),(13,12,61),2,bronze,4)
    part('tail',(0,70,-57))
    path([(0,70,-56,7),(0,67,-74,6),(-5,51,-88,4.8),(-14,43,-106,3.3),(-20,47,-117,0)], [iron,mail,D,bronze],7)
    for i in range(3):
        with b.at((-i*1.8,67-i*5.39,-73-i*4.76),(46,0,-16)):
            lat([(0,6.73-i*.37),(2,6.99-i*.37)],brass,7)
    with lo():path([(0,70,-56,8),(-4,56,-85,6),(-18,46,-116,0)],D,4)
    part('head',(0,77,67))
    with b.at((0,77,67),(9,0,0)):
        orb((0,1,16),(22,21,23),mail,10,0,5)
        shell([(1,21,22,0,14),(3,23,23,0,14),(12,20,22,0,12),(19,15,15,0,11),(21,7,8,0,11)],[brass,D,A,A],12,.75,3.5)
        # muzzle, blunt black nose and luminous bite
        shell([(-23,11,12,0,31),(-20,15,19,0,29),(-16,16,18,0,29)], [D,bronze],9,.52)
        shell([(-16,13,16,0,30),(-12,14,17,0,30)],glow,9,.57)
        orb((0,-14,32),(14,3,16),glow,9,1.54,3)
        shell([(-12,16,17,0,31),(-9,17,19,0,31),(-2,14,15,0,32),(1,10,12,0,31)],[bronze,A,D],10,.56)
        shell([(-8,8,5,0,48),(-3,10,6,0,47),(1,8,4,0,46)],[void,black],8,.61)
        with b.at((0,5,35),(-33,0,0)):
            kite(O,7,16,5,D,T)
            gem((0,3,5),(1.43,9,1.8),brass)
        for s in S:
            with flip(s):
                with b.at((15,15,6),(-21,14,-23)):
                    plate([(-9,0),(0,21),(7,9),(7,-6)],0,7,D,bronze)
                    kite((0,6,3.51),4,10,1.32,wine)
                with b.at((13,1,32),(-9,29,22)):
                    gem(O,(10,5,2),void)
                    gem((0,0,1.45),(7.3,1.66,1.05),wick,1.48)
                    gem((0,3.21,2),(11,2.11,2.1),brass)
                with b.at((20,-5,16),(-4,73,-11)):
                    kite(O,12,18,6,A,brass)
                    wound((2,2,5.71),2)
                for j in range(4):
                    x=5.6+j*3.19
                    thorn((x,-10,48-j*1.76),(x+.42,-16.5-j*.77,48.5-j*1.88),1.8,rim)
                nail(5.34,-4,52.78,1.7,black)
        with lo():
            orb((0,0,16),22,D,7,0,3)
            shell([(-21,13,14,0,31),(-15,17,18,0,31),(-11,17,18,0,31),(0,13,16,0,31)],[D,glow,A],6)
            for s in S:
                thorn((s*13,12,9),(s*22,35,3),10,D,5)
                gem((s*13,0,32),(6,2,3),glow,1.26,4)
    for front in (True,False):
        for s in S:
            x=21 if front else 18
            z=33 if front else -44
            part('leg_'+('f' if front else 'b')+lr(s),(x*s,72,z))
            with flip(s),b.at((x,0,z)):
                j=-8 if front else 10
                a=1 if front else -13
                path([(3,6,a,6),(3,18,a-3,5.72),(3,31,a-2,7.68),(2,44,j,9),(1,63,j*.37,13),(0,74,0,11)], [mail,D,hide,black,mail],8)
                shell([(0,10,13,3,a+5),(5,10.5,13,3,a+5),(11,7,9,3,a+1)],[black,iron],8,.6)
                for i in (-1,0,1):
                    gem((3+i*5.72,3.52,a+15-abs(i)*2),(3.49,3.51,7),rim)
                with b.at((3,23,a-2)):
                    shell([(-10,6.6,7),(-8,7,7.4),(6,8.41,8.48),(9,8.6,8.62)], [bronze,A,T],8)
                    kite((0,0,6.66),6.22,10,3.6,D,E)
                with b.at((1,66,1),(0,0,-12),1 if front else .85):
                    shell([(-14,15,19),(-12,15.47,19.55),(6,15.6,20),(17,12,15),(23,6,9)],[T,D,A,A],10,bend=3)
                    kite((0,0,19.1),10,15,4,D,T)
                    nail(0,0,23,2.52)
                    with b.at((15,1,0),(0,90,0)):
                        kite(O,14,18,4.61,D,bronze)
                        gem((0,0,4.55),(2.7,10,1.6),brass)
                    if front:thorn((4,19,0),(9,31,-7),5.84,brass,6)
                with lo():
                    path([(3,6,a,7),(3,27,a-2,7),(1,47,j,10),(0,77,0,15)],D,5)
                    shell([(0,10,14,3,a+6),(10,9,11,3,a+5)],iron,5)
                    orb((0,69,0),(15,22,19),A,5,0,2)


def censer():
    part('eye',(0,80,0))
    lat([(51,1),(55,8),(60,13),(62,14),(64,12),(66,10)], [brass,black,brass,iron,bronze],10)
    lat([(89,11),(91,14),(93,14),(94,13),(99,9),(111,2),(113,0)], [iron,brass,black,iron,black,brass],10)
    hoop((0,114,0),4.91,1.14,brass,10,5)
    orb((0,77,0),(6,13,6),glow,10,1.18,4)
    for i in range(6):
        with b.at(r=(0,30+i*60,0)):
            lathepoint=10.88
            rod((0,64,lathepoint),(0,92,lathepoint),1.26,black,6)
            gem((0,91,12),(1.86,7,1.89),brass)
            gem((0,62,12),(1.36,6,1.38),bronze)
            for s in S:
                path([(0,79,11,1),(s*2.16,84,10.77,1.06),(s*5.55,88,9.68,.95)],black,4)
            with b.at(r=(0,30,0)):
                kite((0,71,10.4),3,7,1.2,iron,brass)
                gem((0,72,11.61),(1.22,2.21,.85),gold)
                thorn((0,93,11),(0,107,5),1.37,bronze,4)
    with lo():
        lat([(52,2),(62,14),(66,10),(90,10),(92,14),(114,0)],[black,brass,black,brass,iron],7)
        for s in S:
            gem((0,78,10*s),(5,11,3),glow,1.36)
    part('ring',(0,80,-20))
    with b.at((0,80,-20)):
        hoop(O,25.5,2,black,24,5)
        hoop(O,28.3,.61,brass,24,4)
        for i in range(12):
            with b.at(r=(0,0,i*30)):
                kite((0,25,1.13),3.01,6.12,1.27,bronze,gold)
                nail(0,25.2,2.45,.94)
                lat([(27,1.55),(28.81,3.32),(29.92,3.18)],[iron,brass],7)
                l=33+i*7%4
                lat([(29.2,1.69),(l,1.38)],vellum,6)
                gem((0,l+2,0),(1.29,3.99,1.3),wick,1.42)
                thorn((0,24,0),(0,17.11,0),1.32,brass,4)
        with lo():
            hoop(O,26,2.91,bronze,16,3)
            for i in range(12):
                with b.at(r=(0,0,i*30)):
                    rod((0,26,0),(0,34,0),2.14,vellum,4)
                    gem((0,35,0),(1.68,3,1.63),glow,1.51,4)
    part('veil',(0,56,0))
    for i in range(7):
        with b.at(r=(0,i*360/7,0)):
            h=23+10*(.5+.5*sin(i*17))
            with b.at((0,57,6.9),(-10,0,-8)):
                tatters(O,6.16,h,vellum if i%2 else wine,1,-3,2)
                for j in range(4):
                    with b.at((j*.14,-3-j*4,1.21+j*.37),(0,0,17*j)):
                        gem(O,(.97,1.43,.11),ox if i%2 else gold,0,4)
    for i in [-1,0,1]:
        for j in range(9 if not i else 6):
            hoop((i*(7+j*.76),55-3.65*j,1),(1.47,2.64),.49,brass if j%2 else iron,6,3,ang=(0,j%2*63,-i*11))
    gem((0,21,1),(2.5,4.8,2.5),brass)
    with lo():
        for i in range(7):
            with b.at(r=(0,i*360/7,0)):thorn((0,57,6),(0,21+i%3*4,13),3.68,vellum if i%2 else wine,4)

def motion(name):
    from mathutils.bvhtree import BVHTree
    worst={}
    seq=[(m,1) for m in ('rest','guard','wind','blow','sweep','stagger')]
    seq+=[('stroke',u) for u in np.linspace(0,1,12)] if name not in air+beasts+['bolt'] else []
    for m,u in seq:
        D=pose(name,m,u)
        v={k:raw[name,k,'mesh'][0]@R.T+x for k,(x,R) in D.items()}
        def tree(a):return BVHTree.FromPolygons(a.reshape(-1,3).tolist(),np.arange(a.size//3).reshape(-1,3).tolist(),all_triangles=True)
        trees={k:tree(a) for k,a in v.items()}
        for k,a in v.items():
            if a[...,1].min()<-.005:worst['floor '+k]=min(worst.get('floor '+k,(0,'')),(round(float(a[...,1].min()),3),m))
            for l in v:
                if k>=l or 'arrow' in (k,l):continue
                hits=trees[k].overlap(trees[l])
                if not hits:continue
                s=k+' '+l
                for limb,t,idx in [(k,l,0),(l,k,1)]:
                    if limb.startswith('arm') and t=='body':
                        dis=np.linalg.norm(raw[name,limb,'mesh'][0][[h[idx] for h in hits]].mean(1),axis=1)
                        if dis.max()>.20*heights[name]:
                            worst[limb+' distal']=max(worst.get(limb+' distal',(0,'')),(round(float(dis.max()),2),m))
                worst[s]=max(worst.get(s,(0,'')),(len(hits),m))
    print(name,'motion',worst,flush=True)

def cope(king):
    # Woven gores sewn together to below the waist, with an uneven split skirt.
    tint=wine if king else blue
    n=36
    rows=[]
    for i,y in enumerate([80,75,66,54,40,29,19,9]):
        row=[]
        for j in range(n+1):
            u=j/n*2-1
            d=80-y
            fold=sin(7*pi*u+d*.062)+.38*sin(12*pi*u-.09*d)
            width=15+d*.143
            h=y+2.9*abs(u)+max(0,3-i)*.72+max(0,i-4)*2.61+max(0,i-4)*(.9+2.37*sin(29*u+.7)+1.17*sin(j*3.75))
            x=u*width-(d/71)**2*10+.58*fold
            z=-13.1-d*.278-(d/71)**2*5+fold*(1+d*.028)+u*u*1.86
            row.append(np.array([x,h,z]))
        rows.append(row)
    for i,(a,t) in enumerate(zip(rows,rows[1:])):
        for j in range(n):
            if i>=5 and j in (2,7,23,30,31) or i==6 and j%6==3:continue
            f=[[a[j],a[j+1],t[j+1]],[a[j],t[j+1],t[j]]]
            tri(f+[v[::-1] for v in f],hem if j in (1,34) else (plum if king else '1d3048') if j%5==1 else tint)
    for j in (3,32):
        for i in range(2,6):
            p=rows[i][j]+[0,0,-.14]
            gem(p,(.78,2.47,.27),hem,0,4)
    if not king:
        for s in S:
            with flip(s):
                # Broken arch picked out down the spine of the cloak
                path([(0,70,-18,.29),(6,63,-20,.51),(8.2,55,-23,.31),(7,44,-26,.17)],hem,5)
        with b.at((-1,55,-22.3),(0,180,0)):
            kite(O,3.62,8.34,.84,iron,T)
            gem((0,1,1),(1,4,.81),brass)
def livery():
    if who=='castellan':
        # Blackened ground behind the rows of keys
        shell([(55,11,9.66),(61,14.25,11.91),(71,17.31,13.26),(78,16,11.54),(81,12,9.52)], [bronze,D,D,bronze],16,.77)
        for i in range(3):
            for s in S:
                with flip(s):
                    path([(0,78-i*6,13.9,.31),(7,79-i*6,12.33,.43),(14,81-i*6,9.6,.35)],brass,5)
        # raised lock in a hollow nimbus
        for i in range(14):
            with b.at((0,91,0),(0,0,i*360/14)):
                gem((0,6.42,0),(.48,2.38,.47),glow,1.07)
        hoop((0,91,-.5),6.9,.63,gold,18,5)
    if who=='gaunt':
        # Fluted bevor, tall arch and scalloped ribs
        for s in S:
            with flip(s):
                for i in range(4):
                    path([(2.6+i,62-i*.54,10.52,.14),(5+i,67,11-.34*i,.48),(8+i,72,10.67-i*.59,.57),(9+i,76,9-i*.5,.16)],E,5)
                    nail(5+i*1.81,54.38,8.43-i*.62,.45)
                tatters((8,50,-8.5),7,24,C,4,4,2)
    if who=='pike':
        with b.at((0,81,0),(0,0,-7)):
            shell([(-4,10.8,9.82),(-1,11.4,9.97),(1,9.22,8.57),(3,7.22,7.58)],[teal,blue,teal],12,bend=2.8)
        tatters((-7,80,-10.52),8,32,teal,4,12,-9)
        for i in range(2):
            with b.at((-7.9,74,-8.64),(0,180,0)):nail(i*2,0,2.46)
    if who in ('maul','warder'):
        # shredded shoulder sash
        path([(12.5,78,-6.5,1.43),(10.67,81,1,1.74),(9.43,76,8.4,1.58),(5,71,11.2,1.14)],C,6)
        tatters((10.3,79,-8.64),6,34,C,4,7,2)
        with b.at((6,72,11.33),(0,22,0)):
            disc(O,2.16,1.22,bronze,9)
            nail(0,0,.83,1.45)
    if who=='maul':
        for s in S:
            with flip(s):
                # steel ribbing protects a split in the belly plate
                for i in range(3):
                    path([(4,53+i*3.5,8.86+i*.75,.31),(9,55+i*3.5,6.73+i*.52,.55),(12,57+i*3.5,2.77,.31)],brass,5)
def flutes(s):
    for i in range(-2,3):
        with b.at(r=(0,25*i+90,0)):
            path([(0,-3.96,9.22,.19),(0,.71,8.93,.38),(0,4,7.05,.46),(0,6.28,3.67,.12)],brass if who=='castellan' else rim,5)
    if who=='gaunt':
        with b.at((3.58,2.4,4.13),(0,16,-6)):
            # raised guard on the left side of the jousting harness
            if s==1:
                plate([(-7,2),(-6,9),(1,12),(8,6),(6,-3),(0,-9)],1,2.2,D,E)
                kite((0,3,2.2),4.2,8,1.65,A,T)
                for i in [-1,0,1]:gem((i*2,3,3.9-abs(i)*.8),(.5,5-abs(i)*1.7,.46),E)
                wound((3,2,3.26),1)
            else:tatters((1,0,-11),5,24,teal,5,4,4)
        for j in range(3):
            y=-5.81-j*2.43
            for i in S:nail(4.14*i,y,7.3-j*.42,.54)
def hound_trim():
    global b
    b=parts['head'][0]
    with b.at((0,77,67),(9,0,0)):
        for s in S:
            with flip(s):
                path([(0,19,20,1.21),(8,16,22,1.19),(17,11,22,.6),(20,4,20,.22)],brass,5)
                for i in range(3):
                    nail(17+i*1.8,6,26-i*2.7,1.13)
                with b.at((18,-9.11,32),(0,80,0)):wound(O,1.86)
                strap((15,-18,30),(17,-11,31),.91,bronze)
        gem((0,16,29),(2.62,6.81,2.2),brass)
    b=parts['body'][0]
    for i in range(4):
        with b.at((0,[89,86,91,96][i],-37+i*17),(6,0,0)):
            shell([(-1,7.9,9.59),(2,7.34,9.22),(4,4,6)], [bronze,D],7)
            thorn((0,2,0),(0,9,-7),3.6,iron,5)
    for k in ('leg_fl','leg_fr','leg_bl','leg_br'):
        b,p=parts[k]
        with flip(1 if p[0]>0 else -1),b.at((abs(p[0]),0,p[2])):
            f=k.startswith('leg_f')
            with b.at((3,24,-1 if f else -15)):
                lat([(-12,7.42),(-10,7.31)],brass,8)
                for s in S:nail(s*4,1,6.59,.99)
def scripture():
    global b
    b=parts['eye'][0]
    for i in range(6):
        with b.at(r=(0,60*i,0)):
            arch((0,82.5,10.1),3.68,5.9,brass)
            gem((0,84.61,10.51),(.71,2.36,.86),black)
    b=parts['veil'][0]
    for i in range(7):
        with b.at(r=(0,i*360/7,0)),b.at((0,57,6.9),(-10,0,-8)):
            for j in range(4):
                y=-4-j*3
                with b.at((j*.13,y,1.24+j*.39),(0,0,10*(-1)**j)):
                    box(O,(3.64 if j%2 else 2,.39,.26),gold if i%2==0 else ox)


def battle_damage(name):
    # Strike individual triangles inward. Leave a torn lip round the cavity.
    global b
    count_hits=dict(warder=19,pike=21,bolt=5,maul=14,castellan=53,gaunt=51,mastiff=18,censer=4)
    rng=np.random.default_rng(523+names.index(name))
    hits=[]
    for tag,(obj,p) in parts.items():
        for d in obj.k['s']:
            if d['u2'][0,0,0]!=kit.L['brushed']:continue
            q=d['p']
            area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)
            for i in np.flatnonzero((area>8)&(abs(d['n'][:,0,1])<.75)):
                if (d['c'][i,0,:3].max()<.042):continue
                hits.append((obj,d,i))
    chosen={}
    for index in rng.permutation(len(hits))[:count_hits[name]]:
        b,d,i=hits[index]
        a=d['p'][i]
        c=a.mean(0)
        n=d['n'][i,0]
        size=min(np.linalg.norm(a-c,axis=1))*.17
        lip=c+(a-c)*rng.uniform(.36,.77)+n*size*.24
        bottom=c+(lip-c)*.52-n*size
        # From the outside perimeter towards the puncture
        for v,w,t in [(a,lip,d['c'][i,0,:3]),(lip,bottom,ox)]:
            for j in range(3):
                k=(j+1)%3
                tri([[v[j],v[k],w[k]],[v[j],w[k],w[j]]],t if j or isinstance(t,str) else rim)
        lit=index%5==1
        tri([bottom],glow if lit else void,.92 if lit else 0)
        chosen.setdefault(id(d),(d,[]))[1].append(i)
    for d,indices in chosen.values():
        for k in d:d[k]=np.delete(d[k],indices,axis=0)
    for obj,p in parts.values():obj.k['s']=[d for d in obj.k['s'] if len(d['p'])]
def horizon(total,name,unit,scale):
    global b
    b=total
    with b.far(),b.at(k=np.array(scale)*unit):
        if name=='mastiff':
            gem((0,78,109),(15,3,6),glow,1.3,4)
            path([(0,70,-65,18),(0,70,32,30),(0,77,83,17)],iron,6)
            gem((0,76,91),(23,23,29),steel,0,6)
            for s in S:
                for z in (-43,33):rod((22*s,0,z),(21*s,78,z),14,iron,4)
                thorn((14*s,84,86),(21*s,108,78),9,brass,4)
            thorn((0,72,-53),(-18,44,-119),9,black,4)
        elif name=='censer':
            lat([(26,1),(63,13),(93,12),(117,0)],[wine,iron,black],6)
            hoop((0,80,-20),28,3.5,brass,10,3)
            gem((0,77,11),(6,11,4),glow,1.35,4)
        else:
            shell([(38,14,9),(75,17,12),(83,9,8)],D,4)
            gem((0,90,1),(11 if heavy else 9,10,10),brass if heavy or name=='castellan' else A,0,5)
            for s in S:
                rod((11*s,0,2),(s*7,46,0),6.62,D,4)
                rod((X*s,41,5),(X*s,83,0),7.14,A,4,v=9)
            if elite:thorn((0,77,-10),(-10,9,-27),16,C,5)
            # Last pinpricks of light, still present beyond the assembled LOD.
            gem((-X-1,46,6.8),(6,2.58,4.4),wick,1.8,3)
            if name=='castellan':
                gem((0,91,6.8),(4.5,6,3.3),glow,1.2,3)
                for s in S:thorn((s*8,81,2),(s*13,97,3),4.8,gold,3)
            else:gem((0,90,8),(6.88,1.78,3),glow,1.3,4)
            if name=='bolt':
                rod((-21,43,5),(-30.5,45,5),2,bronze,3)
                box((-30.5,45,16),(5,4,52),wood)
                rod((-63,45,31),(2,45,31),3,bronze,3)
            else:
                with b.at((-X-1,43,5),(82,-15,0)):
                    rod((0,-42 if name=='pike' else -10,0),(0,dict(warder=54,pike=140,gaunt=54,castellan=68,maul=46)[name],0),1.53 if name=='pike' else 3.3,wood if name in ('pike','maul','gaunt') else steel,4)
                    if heavy:box((0,43,0),(16,17,33),stone)
                if name=='warder':box((25,43,17),(29,64,4),D)
    print('horizon',name,count(b.farv))
    assert count(b.farv)<=120

def finishing():
    global b
    for s in S:
        b,p=parts['leg_'+lr(s)]
        with flip(s),b.at((6.8,0,0)):
            # sabaton roll and low heel, blued edge
            with b.at((2,0,0),(0,9,0)):
                shell([(1.23,4.56,7.93,0,2.79),(1.69,4.55,7.91,0,2.79)],bronze,8,.52,phase=22.5)
                if who!='bolt':
                    for i in S:nail(i*2.56,2.47,9.58,.42)
            if who!='bolt':
                shell([(15.71,4.97,4.87,1.67),(16.72,4.94,4.83,1.67)],bronze,9)
                with b.at((5.84,16,.4),(0,90,0)):nail(0,0,.35,.65)
            if elite:
                # extra articulated knee wings and chased ribs
                with b.at((5.78,22,0),(0,90,18)):
                    kite(O,4,6,1.8,D,T)
                    disc((0,0,1.17),1.68,1.2,bronze,10)
                    nail(0,0,1.96,1.29)
                for i in S:
                    with b.at((1.7,14,4.53),(0,i*22,0)):
                        path([(0,-7,0,.13),(i*1.88,-1,.37,.32),(i*2.41,3,.61,.46),(i*3,5,.58,.11)],T,5)
                    for j in range(2):nail(1.41+3.47*i,10+j*5,3.1,.42)
                with b.at((.32,40.23,7.69),(-11,8,-4)):
                    kite(O,3.22,3.87,.77,A,T)
                    gem((0,0,.78),(.46,2.84,.46),T)
                for j in range(3):
                    with b.at((2,4.8-.77*j,3+2.4*j),(23,0,0)):
                        box(O,(7.58,.58,1.96),A,.21)
        b,p=parts['arm_'+lr(s)]
        with flip(s),b.at((X,77,0)):
            if who in ('pike','warder','maul') or elite:
                for t in S:
                    nail(1+t*2.41,-24.6,6.67,.41)
                with b.at((1,-19,-4.43),(0,180,0)):kite(O,3.68,5.23,1.52,D,T)
            if elite:
                # plackart on the outside of the forearm
                with b.at((5.14,-25,2),(0,90,16)):
                    kite(O,4.12,7.64,2.28,D,T)
                    kite((0,1.27,1.43),2.46,5.1,1.64,A,T)
                    for i in S:nail(i*2.98,1.72,.84,.62)
                for i in range(4):
                    with b.at((1,-33.9,2.13+i*1.98),(0,0,7)):
                        box((2.52,-1.36,0),(3.28,3.93,1.72),A,.34)
                        box((2.61,-2.77,0),(3.42,.66,1.79),T)
                with b.at((1,-23,1.48),(-18,0,0)):
                    for t in range(2):
                        lat([(-1-t*2,4.98-t*.18),(-.56-t*2,4.9-t*.18)],bronze,10)
        if who=='maul' and s<0:
            # tie bars buried into the stone both ends
            with flip(s),b.at((X+1,43,5),(82,18,0)),b.at((0,43,0),(0,90,0)):
                for i in S:
                    with b.at((0,0,i*8.14)):
                        for j in S:
                            seam((3.7*j,-2,.42*i),(9*j,-6,.42*i),.38,bronze)
                            nail(j*7,3,.38*i,1.18,brass)
                        box((0,6,0),(24,1.16,.61),bronze)
        if who=='bolt' and s<0:
            with flip(s),b.at((X+1,40.5,7)):
                for u in S:
                    with b.at((u*17,4,23.4),(0,u*18,0)):box(O,(2.16,4.52,4.35),brass)
    if elite:
        b,p=parts['body']
        for t in S:
            with flip(t):
                for i in range(4):
                    with b.at((4+i*2.54,50.56,9.42-i*1.03),(0,18+i*9,0)):
                        box(O,(1.97,3.48,.58),bronze)
                        nail(0,0,.44,.59)
                for i in range(3):
                    with b.at((8.9,47.82-i*1.87,7.88),(0,29,0)):
                        strap((-4,0,.49),(4,0,-.49),.28,T,5)
    if who=='gaunt':
        b,p=parts['head']
        with b.at((0,84,1)):
            for s in S:
                with flip(s):
                    path([(0,15.89,2,.41),(3,15.1,3,.53),(5,13.39,4.64,.64),(6,9.22,5.1,.24)],E,5)
                    for i in range(4):nail(2.24+i*1.38,8.64+i*.21,9.42-i*.93,.4)
                    with b.at((6.7,5,.5),(0,84,0)):
                        wound((.88,2.47,1.04),.85)
                        disc(O,1.89,1.13,bronze,9)
                        nail(0,0,1.02,1.48)
def hocks():
    global b
    for s in S:
        b,p=parts['leg_b'+lr(s)]
        with flip(s),b.at((18,0,-44)):
            path([(3,28,-12,8.1),(3,30,-10,8.57),(2,43,9,9.83),(2,45,11,9.78)],[brass,iron,bronze],8)
            with b.at((10,40,6),(0,90,34)):
                kite(O,7,10,3,steel,brass)
                nail(0,0,3,1.55)
        b,p=parts['leg_f'+lr(s)]
        with flip(s),b.at((21,0,33)):
            with b.at((3,42,-6),(-17,0,0)):
                shell([(-7,9,10),(-5,9.4,10.5),(6,10,11)],[brass,D],7)
                kite((0,1,10),6.45,9.25,3,A,brass)
def measure(name):
    tags={'mastiff':['head'],'censer':['ring'],'warder':['arm_r','arm_l'],'bolt':['arm_r','arrow']}.get(name,['arm_r'])
    for tag in tags:
        spans=[]
        for mode in ['rest','guard','wind','blow','sweep','stagger']:
            data=pose(name,mode)
            x,R=data[tag]
            rel=raw[name,tag,'mesh'][0]@R.T+x-data['eye' if name=='censer' else 'body'][0]
            spans.append([np.max(np.linalg.norm(rel,axis=2)),rel[...,2].max(),np.max(np.linalg.norm(rel[...,[0,2]],axis=2))])
        print('reach',name,tag,'rest,blow,max R/Z/XZ',np.round([spans[0],spans[3],np.max(spans,0)],3).tolist(),flush=True)
main()

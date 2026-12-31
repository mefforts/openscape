"""Hill champions. Background Blender. Append -- review motion for proofs and BVH tests, draft skips export, reuse reads GLBs. Constructors use hundredths of stature and weapons use cm. Geometry and studio helpers adapted from the supplied Kept."""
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
GIFT={'thorn':'bramble','bell':'ringer','crown':'fourth'} # weapons whose plain names were taken already
kit.CRISP=False  # custom rims, bevels and rolled hems
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
joints,raw,stats,record,reach={},{},{},{},{}
O=(0,0,0)
S=(-1,1)
void='0c0e17'; black='1c202a'; mail='30303a'; iron='344151'; steel='586b7b'; rim='93a3a8'
edge='c9c9bb'; rust='91422a'; ox='66312a'; brass='ad7441'; gold='daa95e'; bronze='725037'
wine='641c2a'; red='a63330'; plum='352033'; blue='25485c'; teal='31747a'; hem='bc8052'
leather='4c2e28'; hide='874933'; wood='72412c'; stone='858080'; ash='b4aa93'; vellum='ccc092'
glow='e1db90'; wick='e1e1b7'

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
def count(k):return sum(len(d['p']) for d in k.get('s',[]))
def gather(k,key):return np.concatenate([d[key] for d in k['s']])


# enamel, shadow metal, livery, trim, source of light
catalog="""
golden husk 5 polearm 3c4246 242132 ab5024 e0ae55 e19b28 The Last Reaper
thorn husk 5.4 hammer 426055 202931 556936 b58750 b1df48 The Warden of Antlers
bell mason 6 hammer 996040 18404a 2b827b d89c62 60e1cb The Drowned Ringer
salt husk 4.6 sword bccbd0 445779 dddac9 93bbcf 67c9e1 The White Pilgrim
high hound 3.4 polearm 82bfce 43566e a3acb4 d9dfdc 50d7e1 The Avalanche
storm husk 5.2 polearm 40527d 191835 39326b d99d50 b58ce1 The Lightning-Struck King
fjord mason 6 hammer 975037 29222b 9a2c29 d7a267 e16332 The Oarbreaker
silver husk 4.8 sword d7d2b7 2b3441 47706a 9abbac c6e174 The Paper Knight
violet hound 3.6 polearm a56c46 412b49 9462ac e1b675 e18ddb The Riderless
ochre mason 6.4 hammer c47341 543432 137277 e1ac66 e17626 The Stair-Mason
copper glare 4 polearm 40958b 23454b 31867e d88a54 47cde1 The Dowser
bone husk 5.4 sword d6bd8e 46313c b49068 d19853 e16238 The Vulture Priest
amber husk 5 sword a83722 431d32 d36924 e1b450 e18a1a The Autumn Duke
blossom husk 5 sword 792639 251e32 443349 dfae68 e18ba8 The Gardener of Stones
"""
data={row.split()[0]:row.split(maxsplit=9)[1:] for row in catalog.strip().splitlines()}
names=list(data);heights={a:float(d[1]) for a,d in data.items()}
air=['copper'];beasts=['high','violet'];lords=names
hay='ca9037';straw='e1bf72';moss='778842';ice='badde1';glass='302b53';silk='c193ca';ink='363336'
def layer(c,e):
    if e:return 'paint'
    if c in (hay,straw):return 'thatch'
    if c in (wood,'9b603a','61382a') or c==A and who=='fjord':return 'planks'
    if c in (moss,'485831'):return 'mossrock'
    if c in (leather,hide):return 'leather'
    if c in (ice,glass):return 'glassdark' if c==glass else 'marble'
    if c==A and who in ('salt','bone','ochre','high','silver'):return dict(salt='marble',bone='plaster',ochre='redrock',high='marble',silver='plaster')[who]
    if c==C and who=='high':return 'fur'
    if c in (C,silk,red,wine,blue,vellum,plum,hem):return 'fabric'
    if c==gold:return 'gold'
    return 'brushed'
def choose(name):
    global who,body,kind,A,D,C,E,G,title,heavy,rng,parts
    who=name;body,_,kind,A,D,C,E,G,title=data[name]
    heavy=body=='mason';rng=np.random.default_rng(120+names.index(name));parts={}
def ring(y,r,h,c,n=10,x=0,z=0):
    lat([(y-h/2,r*.91,r*.91,x,z),(y-h*.31,r,r,x,z),(y+h*.31,r,r,x,z),(y+h/2,r*.91,r*.91,x,z)],c,n)
def leaf(p,q,w,c,vein=None,roll=0):
    # pointed, folded leaves with cut shoulders
    a=np.array(p);d=np.array(q)-a;t=norm(d)
    x=norm(np.cross(t,[0,0,1] if abs(t[2])<.96 else [0,1,0]))
    x=w*(cos(roll)*x+sin(roll)*np.cross(t,x));z=np.cross(x,t)
    v=[a,a+d*.23-x*.8,a+d*.52-x,a+d*.47-x*.64,a+d*.71-x*.72,a+d,a+d*.68+x*.65,a+d*.42+x*.61,a+d*.53+x,a+d*.22+x*.8]
    for s in S:
        tri([[m,n,a+d*.42+z*.32*s][::s] for m,n in zip(v,v[1:]+v[:1])],c)
    if vein:rod(a,a+d*.48+z*.32,w*.082,vein,4,v=w*.026)
def forged(rows,c,edgecol=None):
    # ribbon in XY. row = centre x, centre y, half-width across the curve, half-depth
    rr=[]
    for (x,y,w,t),d in zip(rows,np.gradient(np.array(rows,float)[:,:2],axis=0)):
        X,Y=norm(d)
        rr.append(np.array([(x+i*w*Y,y-i*w*X,t*j) for i,j in [(1,0),(.68,-.63),(0,-1),(-.7,-.63),(-1,0),(-.7,.63),(0,1),(.68,.63)]]))
    for k,(r,u) in enumerate(zip(rr,rr[1:])):
        for i in range(8):
            j=(i+1)%8
            tri([[r[i],r[j],u[j]],[r[i],u[j],u[i]]],edgecol if edgecol and i in [0,3,4,7] else c)
    tri(fan(rr[0][::-1])+fan(rr[-1]),c)
def dragon(k=1):
    with b.at(k=k):
        forged([(-15,0,9,10),(-16,14,11,9),(-12,25,11,8),(-4,33,10,8),(8,34,10,8),(21,28,8,7),(32,25,6,6)],A,E)
        path([(4,30,0,7),(7,16,0,5),(22,14,0,3),(29,16,0,.2)],A,7)
        for s in S:
            path([(0,38,4*s,4),(-8,48,6*s,3),(-22,51,9*s,0)],E,6)
            disc((7,35,s*8),4,2,D)
            disc((8,35,s*9.1),2.3,1,G,8,2.1)
            for i in range(3):thorn((16+6*i,24-i*1.4,s*3),(18+6*i,16-i,s*3),2.45,edge)
        for i in range(4):thorn((-19+i**2,9+9*i,0),(-35+2*i*i,16+10*i,0),6,D)
        box((29,26,0),(8,11,14),E,1.4,(0,0,-12))
def headwork():
    # hero-scale implements in profile, +X maps to +Z
    if who=='golden':
        forged([(-12,124,6,2),(4,128,9,3),(24,129,8.5,2.6),(47,124,7,2.1),(67,114,6,1.7),(84,100,4,1.2),(98,78,0,0)],iron,edge)
        path([(1,136,0,2.3),(23,136,0,2.3),(47,130,0,1.7),(70,118,0,.3)],E,5)
        for i in range(6):
            x=6+i*4
            leaf((x,134,0),(x-9,147-1.6*i,0),2,hay if i%2 else straw)
        for s in S:path([(5,127,s*3,1),(26,126,s*2.6,.8),(48,121,s*2,.6),(77,105,s*1,0)],G,4,1.4)
        path([(0,91,0,2),(12,104,0,2),(20,126,0,2)],bronze,6)
        thorn((0,118,0),(-25,111,0),4.2,E)
    if who=='thorn':
        for i in range(5):
            x=i*7
            plate([(x,78-i*2.1),(x+6.8,76-i*2.1),(x+6.8,125-i*i*1.35),(x,126-max(0,i-1)**2*1.35)],0,9,'9b603a',wood)
        forged([(31,64,1,1),(35,78,6,4),(37,95,6,4),(35,109,6,4),(28,121,1,1)],steel,edge)
        for i in (84,104):
            box((16,i,0),(36,4,11),D,.6)
            for s in S:
                for x in [7,22,30]:gem((x,i,s*5.6),1.65,E)
        hoop((14,97,6),5,1,E,12,4);disc((14,101,6),2,3,E,7)
        path([(0,101,0,5),(-15,111,0,4),(-22,133,0,0)],A)
        thorn((-14,108,0),(-30,115,0),3,E)
    if who=='bell':
        path([(-39,82,0,1),(-30,105,0,6),(-17,117,0,6),(0,121,0,7),(17,117,0,6),(30,105,0,6),(39,82,0,1)],D,9)
        for s in S:
            with flip(s):
                plate([(21,96),(37,76),(45,105),(36,110)],0,8,A,E)
                box((12,73,0),(24,6,7),A,1)
                hoop((22,73,0),5,1.4,E,10,4)
                for i in range(4):gem((12+i*5,118-i*i*1.22,5),(3,3,2),edge)
        rod((0,68,0),(0,119,0),4.3,iron,9,v=7)
    if who=='salt':
        forged([(0,12,5,2),(0,22,6,1.9),(-1,38,3,1.2),(.3,82,1.8,.8),(2,93,0,0)],A,'e1e1e1')
        for s in S:
            with flip(s):
                forged([(1,13,4,3),(10,15,3,2),(20,26,.1,.1)],D,E)
                for i in range(4):thorn((4+i*2,14+i,0),(6+4*i,27+i*3,0),2.6,A,4)
                path([(0,19,s*2,.65),(-1,36,s*1.26,.46),(0,66,s*.91,.1)],G,4,1.45)
    if who=='high':
        forged([(-22,111,7,5),(0,120,9,6),(14,122,9,5),(30,114,6,4),(47,91,.1,.1)],A,ice)
        for i in range(6):thorn((12+i*4,117-i*2,0),(11+i*4,102-i*1.7,0),3,steel,4)
        for s in S:
            path([(-18,113,5*s,2),(0,123,6*s,3),(20,123,4*s,2),(37,107,1*s,0)],D)
        box((-22,111,0),(8,16,13),D,1.6,(0,0,22))
        thorn((0,118,0),(-5,139,0),5,steel)
        for i in range(4):ring(94+i*2.7,4,2.6,rust,8)
    if who=='storm':
        forged([(0,94,3,3),(1,111,6,4),(-3,120,4,3),(0,142,0,0)],glass,E)
        for s in S:
            with flip(s):
                path([(1,99,0,3),(12,111,0,2.5),(12,126,0,1),(9,131,0,0)],E)
                gem((12,125,0),2.2,brass)
                path([(0,104,4*s,.73),(2,114,4*s,.71),(-3,113,s*4,.52),(0,134,1*s,0)],G,5,1.8)
        for i in range(5):hoop((0,81+4*i,0),5-i*.54,1.16,brass,10,4,ang=(90,0,0))
    if who=='fjord':
        with b.at((10,81,0),k=.88):dragon()
        for i in range(4):box((-3,71+i*5,0),(21,4,19),E if i==2 else wood,.85)
    if who=='silver':
        forged([(0,12,3.8,1.8),(0,32,2.75,1.5),(0,85,1.4,.65),(0,96,0,0)],rim,edge)
        for s in S:
            with flip(s):
                forged([(0,14,3,2),(8,18,3,2),(15,12,2,1),(21,2,0,0)],A,E)
                kite((0,24,s*1.37),2.5,10,1,D,E)
                leaf((3,15,0),(10,28,0),2.3,C,E)
        for i in range(6):box((0,32+3*i,0),(3-i*.28,.8,3.2-i*.14),ink,0,(0,0,22))
    if who=='violet':
        lat([(74,4),(80,8),(87,8),(108,4),(132,1.5),(141,0)],[E,A,D,E,edge],12)
        for i in radial(6):
            with b.at(r=(0,i,0)):kite((0,91,6.5),2.5,13,1.4,C,E)
        ring(82,9,2.2,E)
        for i in range(3):
            path([(2,79-i,0,2),(18,83-i*4,1,2),(27,82-i*4,-3,1),(48-6*i,69-i*5,-5,0)],C if i!=1 else silk,4)
        lat([(10,11),(12,12),(18,5),(22,3)],[E,A,D],10)
    if who=='ochre':
        for i in range(5):
            box((0,75+i*10,0),(32+10*min(i,4-i),10,28+7*min(i,4-i)),A if i!=2 else D,1.2)
        for s in S:
            with flip(s):
                box((25,95,0),(9,23,34),E,1.4)
                box((30,95,0),(3,16,24),D,.7)
                for t in S:box((0,95,t*22),(11,13,2),C,.5,(0,0,45))
        lat([(123,9),(128,7),(135,0)],E)
    if who=='copper':
        for s in S:
            with flip(s):
                forged([(0,95,4,3),(13,106,4,3),(17,119,3,2),(14,129,2,1),(7,139,0,0)],A,E)
                path([(3,87,0,2),(20,104,0,2),(26,118,0,1),(22,128,0,0)],brass)
                gem((17,116,0),4,E)
        hoop((0,117,0),9,1,A,16,5)
        lat([(112,0),(115,4),(119,4),(125,0)],G,9,1.81)
    if who=='bone':
        forged([(0,12,4,2),(-4,38,3.4,2),(-1,50,4,2),(10,62,6,2.6),(14,73,6,2.3),(9,85,4,1.8),(-2,93,0,0)],A,edge)
        for i in range(7):
            x=-i*.6;y=17+3.7*i
            box((x,y,0),(8.3,2.6,5),D if i%2 else E,.57,(0,0,10))
        for s in S:
            with flip(s):path([(0,14,0,3),(11,16,0,2.5),(16,25,0,0)],A)
    if who=='amber':
        forged([(0,12,2,1.6),(0,30,2.6,1.3),(0,91,1.24,.61),(0,99,0,0)],rim,edge)
        hoop((8,2,0),(9,13),1.4,E,15,5)
        for s in S:
            with flip(s):
                path([(0,13,0,2),(14,15,0,1.8),(21,9,0,1),(17,6,0,0)],E)
                for i in range(4):leaf((2,13,i-2),(12+i*2,27-4*i,i*1.7-3),3,A if i%2 else C,E)
        lat([(10,3),(14,10),(16,10),(20,2)],[A,E,D],10)
    if who=='blossom':
        forged([(0,13,4,2.3),(0,52,4,2.2),(-3,80,3.6,2),(-7,93,3.5,2)],'9b603a',D)
        hoop((0,12,0),9,2,E,16,5,ang=(90,0,0))
        lat([(11,9),(14,9)],D,12)
        for x,y,ang in [(0,20,0),(0,27,0),(-6,90,17)]:
            box((x,y,0),(8.6,5,5.5),A,.7,(0,0,ang))
            box((x,y+1,0),(8.9,1,5.8),E,.18,(0,0,ang))
        for i in range(3):path([(3,26,0,1),(12,31+i,0,.85),(15+i*3,15,1,1),(11+i*5,1+i*3,0,0)],red,5)


# boss, projection from shaft
bosses=dict(zip(names,[(126,4),(95,6),(114,7),(15,3.3),(116,7),(100,4),(79,10),(15,3.6),(83,9),(95,24),(93,4),(14,3.6),(15,10),(22,3)]))
def measuregrip():
    global bot,radius,top,tang,pole,sword
    pole=kind=='polearm';sword=kind=='sword'
    bot,radius,top,tang=(-83,2.4,137,99) if pole else (-22.5,1.9,92.5,13) if sword else (-24,2.7,126,87)
def weapon(hero=True):
    measuregrip()
    y,z=bosses[who]
    end= max(y, tang) if not sword else 15
    rod((0,bot+4,0),(0,end,0),radius*.96,wood if not sword else D,10)
    for mid,L in ([(0,22),(50.7,21)] if pole else [(0,22)] if sword else [(0,29)]):
        a=mid-.5*L
        rod((0,a,0),(0,a+L,0),radius,leather if not sword else D,10)
        for j in [a,a+L]:ring(j,radius*1.26,1.45,E,8)
        if hero:
            with fine():
                for j in range(9):
                    with b.at((0,a+2.2*(j+1)*(L/22),0),(0,0,-15)):
                        lat([(-.45,radius*1.07),(.45,radius*1.07)],C if j%3 else hide,8)
    if pole:
        lat([(bot,0),(bot+9,3.2),(bot+10,3.2),(bot+15,2.3)],[A,E,D],9)
        for h in [-59,-55,28,68]:
            lat([(h,2.8),(h+2,2.8)],E,8)
    else:
        lat([(bot,1.8),(bot+1.5,4),(bot+5,4.4),(bot+10,2.2),(bot+12,2.2)],[E,A,D,E],10)
        if not sword:
            for h in [22,58,64]:ring(h,3.6,2,E,8)
            lat([(33,2.7),(40,3.3),(52,3.3),(57,2.8)],[A,C,D],9)
    with b.at(r=(0,-90,0)):
        headwork()
        g=2.84 if sword else 3.8 if pole else 5.3
        if sword:
            for s in S:
                with b.at((0,y,s*(z+.08)),(0,0,0 if who!='silver' else 45)):
                    kite(O,4.5,6,1.2,D,E)
                    for a in S:
                        gem((0,4.5*a,s*.7),.83,E)
                for i in range(3):
                    with b.at((0,-17,0),(0,i*60,0)):
                        gem((0,0,s*4.15),(.96,2.25,1),C if i!=1 else E)
                if who=='blossom':
                    for i in range(5):
                        with b.at((0,49,s*2.2),(0,0,i*72)):gem((0,1.75,0),(1,1.5,.42),silk)
                elif who=='bone':
                    path([(-1,48,2*s,.7),(11,62,s*2.6,.8),(14,74,2.36*s,.62),(9,85,s*1.81,0)],bronze,4)
                elif who=='salt':
                    for i in range(5):
                        with flip(s):path([(6+i*1.6,16+i,0,1),(8+3*i,24+i*2,0,1),(10+4*i,30+i*2,0,0)],ice,5)
                elif who=='amber':
                    path([(0,20,s*1.6,.48),(0,33,s*1.26,.6),(0,80,s*.74,0)],E,4)
                else:
                    for i in range(3):leaf((s*2,13,0),(s*(11+4*i),24-5*i,0),2.45,A,ink)
            if hero:
                ring(-11.8,2.9,1.3,E,8)
                ring(8.3,2.54,1.25,E,8)
                for i in range(4):disc((0,-17,0),1.97-i*.23,8.1+i*.42,D if not i else E if i<3 else C,8)
        if who=='golden':
            for i in range(5):box((5+i*4,132,.06),(1.55,9,6),brass,.28,(0,0,-15))
        if who=='thorn':
            for i in range(3):leaf((-11,110,0),(-16-i*6,121-i*5,0),3,moss,E)
        if who=='ochre':
            for s in S:
                for i in range(3):box((-12+i*12,116,s*17.62),(8,6,1),C,.26)
                for i in S:box((i*15,95,s*23),(9,9,2),E,.6,(0,0,45))
        if who=='bell' and hero:
            for i in range(6):hoop((-5-2.8*i,71-6.25*i,0),(3.3,5.25),1.1,A,8,4,ang=(0,55*(i%2),-24))
        if who=='high':
            path([(0,122,0,1.5),(-9,128,0,1.7),(-29,85,0,1.1),(-21,73,0,.95),(0,84,0,1)],red,5)
        if pole and hero:
            for i in radial(5):
                with b.at(r=(0,i,0)):
                    kite((0,-51,2.4),1.29,8,.66,A,E)
                    kite((0,71,2.4),1.2,5,.73,D,E)
        disc((0,y,0),g*1.38,z*2+.5,D,10)
        for s in S:
            disc((0,y,s*(z+.4)),g*1.12,1,E,4+names.index(who)%7)
            disc((0,y,s*(z+1)),g*.8,.7,void,9)
            gem((0,y,s*(z+1.5)),(g*.56,g*(.76 if who not in ('thorn','bell','bone','high') else .41),1.35),G,2.26,5)
    if hero:
        with fine():
            for i in radial(4):
                with b.at(r=(0,i,0)):
                    kite((0,bot+7,3.1),1.23,4,1,E)
    with lo():smallweapon()
def smallweapon(tiny=False):
    measuregrip()
    y,z=bosses[who]
    rod((0,bot,0),(0,top if not sword else 17,0),radius*1.3,wood if not sword else D,3 if tiny else 5)
    with b.at(r=(0,-90,0)):
        if sword:
            if who=='bone':
                path([(0,14,0,4),(-2,47,0,4),(15,72,0,6),(-2,93,0,0)],A,3 if tiny else 5)
            else:
                rod((0,14,0),(-5 if who=='blossom' else 0,top,0),3.2,edge if who!='blossom' else wood,4,v=.54 if who!='blossom' else 3.8)
            if not tiny:box((0,14,0),(32,5,6),E)
        elif who in ('high','golden'):
            path([(-13,y,0,8),(25,y+3,0,9),*([(68,114,0,6)] if who=='golden' and not tiny else []),(49 if who=='high' else 96,82,0,0)],A,3 if tiny else 5)
        elif who=='copper':
            for s in S:rod((0,95,0),(s*18,137,0),4,A,4)
        elif who=='bell':path([(-40,83,0,4),(0,131,0,12),(40,83,0,4)],A,3 if tiny else 6)
        elif heavy or who=='thorn':
            box(((18 if who=='thorn' else 0),99,0),(40 if who=='thorn' else 53,49,z*1.88),A)
        else:thorn((0,86,0),(0,142,0),9,A,5)
        if not tiny:
            gem((0,y,0),(3.7,3.7,z+4),G,1.7,5)
            if who=='thorn':
                for i in [83,106]:box((15,i,0),(38,5,15),D)
                box((38,95,0),(7,48,10),edge)
                thorn((-1,96,0),(-20,129,0),5,A)
            if who=='bell':
                box((0,74,0),(49,6,7),E)
                for s in S:thorn((32*s,98,0),(37*s,78,0),12,A)
            if who=='storm':
                for s in S:path([(0,98,0,4),(12*s,110,0,2.8),(12*s,132,0,0)],E,4)
            if who=='golden':
                path([(0,89,0,2),(14,103,0,2),(19,124,0,2)],bronze,4)
                path([(0,132,0,2),(29,133,0,2),(65,119,0,1.4),(93,90,0,.35)],E,4)
            if who=='amber':hoop((8,2,0),(9,13),1.9,E,8,3)
gifts={};gstats={}
def reward(name):
    global b
    choose(name);b=B()
    with b.at(k=.01):weapon()
    costs=[count(k) for k in [b.k,b.detv,b.farv]]
    print('gift',name,costs,sum(costs[:2]),flush=True)
    if 'draft' not in args and 'reuse' not in args:
        assert 1500<=sum(costs[:2])<=2800
        b.save('we_'+GIFT.get(name,name),.12,12,ground=False)
    gifts[name]=tuple(np.concatenate([gather(k,q) for k in [b.k,b.detv]]) for q in ['p','c','u2'])
    p=gifts[name][0].reshape(-1,3)
    y,z=bosses[name]
    gstats[name]=[sum(costs[:2]),np.linalg.norm(p,axis=1).max(),p[:,1].max(),np.ptp(p,0),(-(z+1.5)*.01,y*.01,0)]
def gallery():
    arr=[]
    for name in sorted(gifts,key=names.index):
        p,c,v=gifts[name]
        arr.append((p@rot(0,75).T,c,v))
    gap=.15;W=sum(np.ptp(a[0][...,0])+gap for a in arr);x=-W*.5+gap*.5
    for a in arr:
        p=a[0];place(a,(x-p[...,0].min(),-p[...,1].min(),0));x+=np.ptp(p[...,0])+gap
    ortho(2800,800,1.12,W,.04);px=2150 if 'draft' in args else 4200
    shot('rewards',px,int(px*2.59/W),5)
    clear()

def studio():
    global sc,cam,world,key,backlight,ground,mat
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
    backlight=obj(bpy.data.lights.new('Edge','SUN'));backlight.rotation_euler=(-1.3,0,-.88);backlight.data.angle=.21;backlight.data.color=(.54,.82,1)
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
    key.data.energy=.52 if nite else 4.1;backlight.data.energy=2.12 if nite else 3.7
    key.data.color=(.48,.61,1) if nite else (1,.88,.76)
    world.inputs[0].default_value=(.014,.023,.054,1) if nite else (.38,.49,.69,1)
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.cycles.samples=2 if title=='outline_40m' else f
    sc.render.filepath=str(pic/(title+'.png'))
    bpy.ops.render.render(write_still=True)
def ortho(w,h,y,span,angle=.09):
    cam.data.type='ORTHO';cam.data.ortho_scale=span
    cam.location=(0,-70,y+70*np.tan(angle));cam.rotation_euler=(pi/2-angle,0,0)



if 'gifts' in args:
    for name in names:reward(name)
    studio();gallery()

# Figures are drawn in bind space, sockets are subtracted after construction.
def proportions():
    global X,H,J,W,F,L,fy,grip,sw,hip
    X,H,J,W,F,L,fy,hip={
        'golden':(20,77,84,1,.9,6,43,46),
        'thorn':(24,74,79,1.17,1.14,7.5,38,43),
        'bell':(35,75,81,1.81,1.74,11,34,39),
        'salt':(17,78,85,.84,.84,5.5,46,48),
        'storm':(22,76,82,1.03,1,6,41,46),
        'fjord':(33,73,80,1.65,1.61,10,35,40),
        'silver':(17,77,84,.81,.78,5.4,44,45),
        'ochre':(37,74,80,1.91,1.92,12,33,37),
        'bone':(18,80,85,.88,.76,5.6,49,54),
        'amber':(21,77,83,1,1,6,42,46),
        'blossom':(21,75,82,1.03,1,6.5,41,43)
    }[who]
    sw={'polearm':.56,'hammer':.65,'sword':.72}[kind]
    if who=='amber':sw=.92
    if who=='fjord':sw=.8
    grip=(-X-F*2,fy,21 if who=='fjord' else 6*F)
def attach():
    # X pitch carries the cutting edge, with a shallow outward cant.
    return b.at(grip,(82,-2 if kind=='polearm' else -22,0),sw)
def knee(s):
    part("leg_"+lr(s),(L*s,hip-1,0))
    with flip(s),b.at((L,0,0),k=(L/6.5,hip/46,L/6.5)):
        sculpt_leg(s)
        with lo():
            shell([(1,4.1,5.7,2,1),(22,4.5,5,1,1),(43,5.3,5.68)],D,6)
            box((2,2,4),(9,4,12),A)
            rod((.5,32,0),(0,44,0),6,A,6)
def arm(s):
    part('arm_'+lr(s),(X*s,H,0))
    with flip(s),b.at((X,0,0)):
        with b.at((0,H,0),k=F):
            orb(O,(6.1,6.48,6.2),D,10,m=5)
            orb((-5.5,0,0),2.31,G,7,.44)
        el=(H+fy)/2+.6
        path([(0,H,0,4.8*F),(2*F,el+3,0,4.45*F),(2*F,el,0,3.78*F),(2*F,fy+3,5*F,3.32*F)],D,9)
        with b.at((2*F,el,0),k=F):
            joint_arm(s)
        with b.at((2*F,fy+3.2*F,5.2*F),(-19 if not heavy else -29,0,0),(F,(el-fy)/17,F)):
            bracer(s)
        if who=='fjord':
            path([(2*F,fy+14,2,7),(2*F,fy+5,14,6),(2*F,fy,20,5)],A,9)
        hand(s)
        with b.at((0,H,0),k=F*(1.12 if s>0 else .97)):
            shoulder(s)
            outer(s)
        with lo():
            rod((0,H,0),(2*F,el,0),5.2*F,D,6)
            rod((2*F,el,0),(2*F,fy-4*F,6*F),5.9*F,A,6)
            orb((0,H,0),(9*F,8*F,9*F),A,7,m=3)
    if s<0:
        b.start=len(b.k["s"])
        if who=='fjord':ram()
        elif who=='ochre':weight()
        else:
            with attach(),b.at(r=(0,-36 if who=='golden' else -11 if who=='thorn' else -28,0)):
                weapon(False)
        b.end=len(b.k['s'])
def antler(p,k=1):
    with b.at(p,k=k):
        path([(0,0,0,2.57),(4,5,0,2.1),(12,7,-2,1.62),(19,13,-5,1.09),(21,20,-7,0)],[A,bronze,ash,edge],8)
        for i in range(4):
            x=4+i*4;y=4+i*1.6
            path([(x,y,-i,1.45),(x-1,y+5,-i-1,1),(x+i*.68,y+10+i,-i-2,0)],[ash,edge],6)
        path([(11,7,-2,1.36),(18,6,1,.89),(25,10,1,0)],ash,6)
def sheaf(p,q,w,i):
    a=np.array(p);v=np.array(q)-a
    path([(*a,w*.35),(*(a+.3*v),w*.6),(*(a+.69*v),w),(*(a+.88*v),w*.92),(*q,.08)],[bronze,hay if i%2 else brass,hay,straw],5)
    rod(a+.51*v,a+.575*v,w*.9,leather,5)
    for j in S:
        thorn(a+.8*v+np.array([j*.5,0,0])*w,a+v*(1.09+.1*sin(i+j))+np.array([j*1.15,0,.1])*w,w*.53,straw if j>0 else hay,4)
def shard(p,q,w,c=None):
    a=np.array(p);v=np.array(q)-a
    path([(*a,w*.65),(*(a+.73*v),w),(*q,0)],[c or A,edge if not c else ice],4)
def growth(p,n,k=1):
    with b.at(p,k=k):
        for i in range(n):
            x,y,z=rng.uniform(-3,3),rng.uniform(-3,3),rng.uniform(0,.78)
            r=rng.uniform(.58,1.52)
            rod((x,y,z-1.9),(x,y,z+.78),r,ash,6,v=r*.73)
            disc((x,y,z+.78),r*.48,.12,D,5)
def shoulder(s):
    if who=='golden':
        for i in range(5):sheaf((i*2-4,4,3),(3+i*2,-9-i%3*3,10-i*.35),2.23,i)
    if who=='thorn':
        for i in range(10):
            x=6*sin(i*6.28/10);z=6*cos(i*6.28/10)
            orb((x,4,z),(3,2,2.8),moss if i%2 else C,6,m=3)
            thorn((x,5,z),(1.59*x,-5-i%3*4,z*1.5),2.64,C,5)
        if s==1:antler((3,4,0),.55)
    if who in ('salt','storm'):
        for i in range(9 if s>0 else 4):
            x=4*sin(i*2.4);z=4*cos(i*2.4)
            shard((x,2,z),(x*1.54+2,9+i%4*3 if s>0 else 8,z*2),2.32,glass if who=='storm' and s>0 else A)
    if who=='bell':
        growth((0,0,8),11)
        for i in range(3):ring(5+i,5.69-i*.36,1,bronze,9)
    if who=='fjord':
        for i in range(3):box((i-1,4.2-i*3.5,.25),(14+i,3.1,18+i),wood if i%2 else A,.54,(0,0,-14))
        thorn((3,5,0),(12,13,-2),3.52,E)
    if who=='silver':
        for i in range(4):kite((2-i,2-i*2,7+i*.4),7,6,2,A,ink)
    if who=='bone':
        for i in range(5):
            path([(-3,4,i*3-5,1.66),(5,6,i*3-5,2.04),(10,1,i*3-5,1.28),(11,-7,i*3-6,0)],A,6)
    if who=='ochre':
        for i in range(3):box((1,i*3,0),(17-i*3,3.6,18-i*3),A if i!=1 else D,.57)
    if who=='amber':
        for i in range(12 if s>0 else 5):
            a=i*2.4
            leaf((0,6,0),(12*sin(a)+3,-6-i%4*3,12*cos(a)),4.14,[C,A,E,red][i%4],gold,a*.3)
    if who=='blossom':
        for i in range(4):
            box((6+i*.9,4-i*3,0),(6,3.74,17),A,.64,(0,0,16))
            box((6+i*.9,3-i*3,0),(6.3,.75,17.4),E,0,(0,0,16))
            for j in S:gem((6+i*.9,4-i*3,j*8.58),.78,C)


def face():
    part('head',(0,J,2))
    with b.at((0,J,2),k=1.08 if heavy else 1):
        lat([(-3,4.7,4.7),(1,4.5,4.8),(6,6,6.6),(10,6,6.3),(13,4.4,5),(14,1,1)],D,12)
        if who in ('golden','salt','bone'):
            shell([(-3,9,8,0,-1),(4,7.5,7.45,0,-1),(12,6.6,7),(16,3.4,4,0,-1),(17,.1,.1,0,-1)],C,12,.9,2)
        # recess behind the mask and its lit slots
        kite((0,5.6,6.65),5.59,7.65,1.14,void,D)
        for s in S:
            with flip(s):
                if who in ('golden','thorn','bone'):
                    path([(4,10,5,1.94),(5.7,7,6,1.84),(4,2,7,1.31),(1,-2,9,0)],A,5)
                else:
                    with b.at((3.91,4.3,6.66),(0,18,12)):kite(O,2.45,5.88,1.22,A,E)
                if who not in ('salt','golden','silver','ochre'):
                    gem((2.15,6.78,7.78),(1.41,.51,.65),G,1.42)

        if who in ('salt','golden','silver','ochre'):
            gem((0,6.23,7.98),(.64,3,.65),G,1.46)
        if who=='golden':
            for s in S:
                with flip(s):
                    for i in range(5):thorn((i+1,5,8-.17*i),(i*1.34+1,-3-i%3*2,9),.78,hay,5)
            for i in range(9):
                with b.at(r=(0,i*40,0)):sheaf((0,9,3),(0,17+i%3,7),1.78,i)
            ring(10,7.5,2.55,A)
        elif who=='thorn':
            for s in S:
                with flip(s):antler((4,8,-2),1 if s>0 else .85)
            path([(0,14,1,3),(0,10,6,2),(0,4,9,1.2),(0,-1,10,0)],ash)
            for i in [-1,1]:tatters((i*15,15,-4),3.6,12,C,3)
        elif who=='bone':
            path([(0,11,4,4.72),(0,8,11,3.63),(0,5,17,2.29),(0,0,20,.95),(0,-3,19,0)],[A,A,E,bronze],7)
            for s in S:
                disc((s*3.4,8,10),1.24,1,black,7)
                disc((s*3.4,8,10.6),.57,.33,G,7,1.2)
            for i in range(4):ring(i+9,7.3-i*.55,1.35,A if i%2 else C,12)
        elif who=='blossom':
            with b.at((0,9,0),(7,0,-5)):
                lat([(0,19),(.65,19.4),(1.4,18.8),(7,7),(9,3),(9.4,.5)],[D,E,hay,straw,D],24)
                for a in radial(24):
                    with b.at(r=(0,a,0)):rod((0,8,4.4),(0,.77,19),.24,brass,4)
                ring(7.4,6,1,A)
            tatters((6,10,6),2,16,A,2,2,4)
        elif who=='storm':
            for i in radial(11):
                h=14+6*(sin(radians(i))+.9)
                with b.at(r=(0,i,0)):
                    rod((0,9,5),(0,h,9),.74,E,6,v=.33)
                    gem((0,h,9),.9,brass)
            ring(10,7,2.72,E,12)
            for i in range(5):shard((1,6,7),(5+i*1.4,11+i%3*4,8-i),1.33,glass)
        elif who=='salt':
            for i in range(17):
                with b.at(r=(0,i*360/17,0)):
                    shard((0,10,5),(0,16+rng.uniform(0,5),8),rng.uniform(1,2.33))
            for s in S:
                tatters((3.9*s,5,7.9),5,14,C,4,-3,s*2)
        elif who=='amber':
            for i in range(19):
                a=i*2.4
                leaf((sin(a)*5,10,cos(a)*5),(sin(a)*9+6,16+i%5*1.94,cos(a)*8),2.5,[A,C,E][i%3],gold,a)
            ring(10,6.68,2.62,A)
            kite((0,11,7),2.8,4,1.23,E,D)
        elif who=='silver':
            for s in S:
                with flip(s):plate([(1,10),(1,18),(8,14),(7,6)],5,2,A,E)
            for i in range(3):crest((0,10+i*1.9,5-i),6-i,2,4,A,D)
        elif who=='bell':
            lat([(8,10),(9,10),(10,7),(14,5),(15,3)],[E,A,A,D],14)
            hoop((0,16,0),3.4,1,E)
            growth((4,10,6),7,.79)
        elif who=='fjord':
            for s in S:
                path([(s*4,8,1,2.6),(s*10,10,0,2.11),(s*14,20,-3,0)],E)
                for j in range(3):thorn((s*(j+1),4,7),(s*(j+1)*1.55,-6+j,11),1.39,wood)
            crest((0,11,5),6.2,4,5,A,E)
        else:
            for i in range(3):box((0,10+i*3,-1),(17-i*4,3.2,17-i*3),A if i!=1 else E,.69)
        with lo():
            shell([(-2,6,6),(9,7,7),(15,3,3)],A,8)
            gem((0,6,7),(4.3,1.31,1.57),G,1.33)
            if who=='thorn':
                for s in S:
                    path([(s*4,8,0,3),(s*17,16,-2,1.98),(s*23,28,-6,0)],ash,5)
                    thorn((s*13,14,-1),(s*11,26,-3),2.2,ash)
            if who=='bone':thorn((0,10,6),(0,2,21),4,A)
            if who=='blossom':lat([(9,19),(18,2)],hay,11)
            if who in ('amber','storm','salt','silver'):
                for i in range(5):thorn((0,9,0),((i-2)*5,20+i%3*4,0),3.6,E if who!='salt' else A,4)
def robe():
    # the signature outer surface of each torso
    if who=='golden':
        tatters((0,78,-6),29,52,C,13,14,9)
        for j in range(2):
            for i in range(20):
                a=(i-9.5)*.24+pi;x=sin(a);z=cos(a)
                h=42+19*j+5*sin(i*1.64)
                sheaf((10*x,78+j*3,7*z),(18*x+4,h,16*z-3),2.82,i+j)
        for s in S:
            with flip(s):
                for i in range(5):
                    path([(3+i,79,8,.57),(12-i,70,10,.62),(7-i,60,10,.46)],A,5)
    if who=='thorn':
        tatters((0,75,-6),29,49,'485831',14,15,-4)
        for i in range(24):
            a=i*2.4
            x=13*sin(a);z=9*cos(a)
            orb((x,76,z),(4,2.74,3),moss if i%3 else C,6,m=3)
            path([(x,77,z,1.84),(x*1.17,70,z*1.28,1.36),(x*1.05,61-i%9,z*1.31,0)],C,4)
        for s in S:
            with flip(s):antler((1,66,11),.49)
    if who=='bell':
        for j in range(3):
            with b.at((0,42+13*j,0),(0,0,(-1)**j*4),1+j*.12):
                lat([(0,18),(.68,19),(2,19),(3.2,17),(6,15),(13,13),(15,11),(17,7)],[D,E,A,bronze,A,A,E],18)
                ring(5,16.13,.86,E,18)
                for i in radial(10):
                    with b.at(r=(0,i,0)):
                        gem((0,7.4,14.88),(1.14,1.87,.69),E)
                growth((10,5,13),6)
        hoop((0,85,-7),8,2.3,A,14,6)
        for i in range(10):
            x=sin(i*.6)*17
            tatters((x,50,-9),4,21+i,C,2,7,-4)
    if who=='fjord':
        for j in range(7):
            y=47+j*5;w=15+j*1.42
            shell([(y,w,w*.69),(y+1,w+.9,w*.69+.8),(y+5,w+.5,w*.69+.63)],[D,A if j%2 else '61382a'],12,.65,3)
            for i in [-3,-2,2,3]:nail(i*w*.24,y+1.4,w*.66-abs(i)+2,.76,E)
        path([(0,42,-10,3),(0,77,-18,4),(0,97,-17,4),(0,108,-10,.45)],A,7)
        for i in range(5):
            box((0,53+i*9,-17),(11,2,9),D,.43)
        for s in S:
            path([(0,47,13,2.12),(s*12,63,16,2),(s*17,80,14,2),(s*10,91,7,.36)],E,6)
        tatters((0,70,-13),38,46,C,11,12,11)
    if who=='ochre':
        for j in range(6):
            w=30+4*j;y=44+j*6
            box((0,y,0),(w,6.26,w*.72),A if j!=2 else D,.86)
            for i in range(5):
                box(((i-2)*w*.18,y,w*.36),(.92*w*.14,3.65,1.05),D if j==5 else E if j%2 else bronze,.38)
        for i in range(12):
            box((0,40+i*4.3,-27+i*1.49),(16,4.42,17),A,.56)
            box((0,41+i*4.3,-35+i*1.49),(17,1.12,2),E,.15)
        tatters((0,73,17),9,29,C,5,-5)
    if who=='salt':
        for i in range(31):
            a=i*2.4
            x=sin(a);z=cos(a)
            shard((x*6,64+rng.uniform(-7,9),z*6),(x*14,84+6*x+rng.uniform(-6,6),z*12),rng.uniform(1.75,4.4))
        tatters((0,80,-6),26,61,C,15,19,11)
        for i in range(9):shard((i-4,56,7),((i-4)*2,31-i%3*6,13),1.95,ice)
    if who=='storm':
        tatters((-6,78,-6),19,58,C,12,17,-8)
        for i in range(22):
            y=rng.uniform(51,78);x=rng.uniform(0,9)
            shard((x,y,4),(x+4,y+8+rng.uniform(0,9),rng.uniform(8,14)),rng.uniform(1.35,3.3),glass)
        for i in range(3):
            path([(2,82-i*10,12,.37),(-2,74-i*10,11,.33),(1,75-i*10,11,.22),(-3,67-i*10,11,0)],G,4,1.2)
        for i in range(8):shard((3,70,-5),(7+i*1.24,78+i%4*6,-13),3.17,glass)
    if who=='silver':
        tatters((0,73,-6),21,45,C,8,12,-15)
        for i in range(5):
            with b.at((0,57+i*5,9.4+i*.43),(0,0,(-1)**i*8)):
                kite(O,9+i,6.1,1.83,A,D)
                for j in range(9):
                    box((j-4,0,1.97-.12*abs(j-4)),(.32,.74+1.78*abs(sin(j*4+i)),.38),ink,0,(0,0,j%3*22))
        for i in range(13):
            with b.at(((i-6)*1.64,71,-8),(15,165,(i-6)*5)):
                kite((0,-14,0),3.1,21,2.2,A,D)
    if who=='bone':
        for i in range(7):
            y=56+i*3.93
            box((0,y,-9),(6,3.76,5),A,.64)
            thorn((0,y,-10),(0,y+3,-15),1.79,A)
            for s in S:
                w=8+i*.84
                path([(0,y,-9,1.31),(s*w,y,-3,1.47),(s*w,y-1,5,1.53),(s*6,y-4,10,1.14),(s*1.45,y-6,11,.52)],A,7)
        tatters((0,78,-9),17,54,C,10,10,9)
        for i in range(3):
            with b.at((0,58+i*2.24,0),(0,0,-11)):lat([(-1,10.34),(1,10.94)],vellum,10)
    if who=='amber':
        tatters((4,77,-8),24,46,wine,10,12,13)
        for i in range(66):
            a=i*2.4;u=i/66
            x=13*sin(a);z=10*cos(a)
            y=80-u*28
            if z<0:y=80-u*60;z-=u*12;x+=u*18
            leaf((.84*x,y,z*.83),(x*1.28+3,y-10-i%6,z*1.25),3.37,[C,A,red,hay][i%4],E if i%3==0 else None,a*.44)
    if who=='blossom':
        for i in range(6):
            w=10+i*.69;y=51+i*4.5
            shell([(y,w,9),(y+.79,w+.4,9.42),(y+4.4,w,9.33)],[E,A],12,.65,1.3)
            for j in [-2,-1,1,2]:gem((j*4,y+1.77,9.4-.68*abs(j)),.57,C)
        tatters((0,76,-8),29,51,C,16,15,-6)
        for i in range(23):
            x=i-11
            path([(x,78,-8,.75),(x*1.33,61,-14,.74),(x*1.51-2,43,-19,.54),(x*1.69-6,20+i%3*4,-25,0)],hay if i%4 else straw,4)
def torso():
    part('body',(0,hip,0))
    with b.at(k=(W,1,W)):
        shell([(hip-5,8,7),(hip,11,7.5),(hip+7,8,6.4),(H-11,10,8.68),(H,14,8.5),(H+4,9,6),(J,5,5)],D,12)
        for s in S:
            rod((s*10,H,0),(s*(X/F-1),H,0),4.25,D,8)
        foundation()
    robe()
    with lo():
        shell([(hip-4,11*W,8*W),(hip+9,10*W,8*W),(H-2,16*W,11*W),(J,8*W,6*W)],[C,D,A],9)
        for i in range(3):
            y=hip+4+i*10
            w=(11+i*2)*W
            shell([(y,w,9*W),(y+6,w*.91,8.6*W)],A,7)
        if not heavy:tatters((0,77,-6),27,48,hay if who=='golden' else C,5,12,5)
        if who in ('fjord','ochre'):box((0,69,-16),(12,57,11),A)


def build(name):
    global b
    choose(name)
    if name in beasts:animal()
    elif name in air:dowser()
    else:
        proportions()
        for s in S:knee(s);arm(s)
        torso();face()
    finish()
    finesse()
    distance_trim()
    if who in fits: hems()
    tailor()
    personality()
    joints[name]={};total=B()
    pts=np.concatenate([gather(obj.k,'p') for obj,p in parts.values()]).reshape(-1,3)
    height=100 if name in beasts else np.ptp(pts[:,1]) if name in air else pts[:,1].max()
    unit=heights[name]/height
    cost=[]
    for key,(obj,p) in parts.items():
        joints[name][key]=(p*unit).round(6).tolist()
        for k in (obj.k,obj.detv,obj.farv):
            for d in k.get('s',[]):
                d['uv']=d['uv']*unit
                if k is obj.farv:total.k.setdefault('s',[]).append(dict(d,p=d['p']*unit,c=d['c'].copy()))
                elif not d['u2'][0,0,1]:
                    x,y,z=d['p'].transpose(2,0,1)
                    c=d['c'][...,:3]
                    grain=np.sin(x*1.82+y*.79+z*1.1)*np.cos(y*2.21-z*2.2)
                    c*=np.clip(.97+.15*grain+.16*np.sin(x*.4+y*.33-z*.6),.68,1.32)[...,None]
                    np.minimum(c,.748,out=c)
                d['p']=(d['p']-p)*unit
        cost.append((count(obj.k)+count(obj.detv),count(obj.farv)))
    cost0,far=map(int,np.sum(cost,0))
    print('budget',name,cost0,far,cost,'span',height,flush=True)
    stats[name]=(cost0,far,np.ptp(pts,0)*unit)
    parts['all']=(total,np.zeros(3))
    save=not set(args)&{'draft','reuse'}
    if save:
        assert 13000<=cost0<=17000 and far<=1400
        horizon(total,unit)
    for tag,(obj,p) in parts.items():
        if save:obj.save('fo_'+name+'_'+tag,heights[name]*.084,12,ground=tag.startswith('leg') or tag=='all')
        for lev,k in [('mesh',obj.k),('det',obj.detv),('far',obj.farv)]:
            if count(k):raw[name,tag,lev]=tuple(gather(k,q) for q in ('p','c','u2'))

# Fast, backface-culled projection sheets from Blender. One depth test for both light rigs.
def tile(arr,width,dist=0,sil=False):
    t,c,v=arr
    N=norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]))
    C=np.array([0,1.8,dist+(t[...,2].max() if dist!=40 else 0)]) if dist else np.array([0,11.,80.])
    f=norm(np.array([0,(t[...,1].max()+t[...,1].min())*.5,0])-C)
    R=np.array([[1.,0.,0.],[0.,-f[2],f[1]],-f])
    p=(t-C)@R.T
    p[...,:2]/=-p[...,2:];p[...,2]=-1/p[...,2]
    L=p[...,:2].min((0,1));U=p[...,:2].max((0,1))
    w=width*2
    p[...,:2]=(p[...,:2]-(L+U)*.5)*w/(max(U-L)*1.085)+w*.5-.5
    a,d,g=p.transpose(1,0,2);dx=d-a;dy=g-a
    det=dx[:,0]*dy[:,1]-dx[:,1]*dy[:,0]
    lo=np.ceil(p[...,:2].min(1)).astype(int);hi=np.floor(p[...,:2].max(1)).astype(int)
    size=hi-lo+1
    cnt=np.where(det>1.e-9,size[:,0]*size[:,1],0)
    ids=np.repeat(np.arange(len(t)),cnt)
    off=np.arange(len(ids))-np.repeat(np.cumsum(cnt)-cnt,cnt)
    x=off%size[ids,0]+lo[ids,0];y=off//size[ids,0]+lo[ids,1]
    u=x-a[ids,0];v0=y-a[ids,1]
    m=(u*dy[ids,1]-v0*dy[ids,0])/det[ids]
    n=(v0*dx[ids,0]-u*dx[ids,1])/det[ids]
    mask=(m>=0)&(n>=0)&(m+n<=1.00001)
    face=ids[mask];pix=y[mask]*w+x[mask]
    z=a[face,2]+m[mask]*dx[face,2]+n[mask]*dy[face,2]
    Z=np.zeros(w*w);np.maximum.at(Z,pix,z);hit=z>=Z[pix]
    face=face[hit];pix=pix[hit]
    view=norm(C-t.mean(1))
    L=norm(np.array([-.55,.76,.62]))
    sun=np.maximum(N@L,0)[:,None]
    rim0=np.maximum(N@norm(np.array([.78,.56,-.46])),0)[:,None]
    spec=np.maximum((N*norm(view+L)).sum(1),0)[:,None]**27
    T=c[:,:,:3].mean(1);ao=c[:,:,3].mean(1)[:,None]
    shine=np.where(v[:,0,:1]==21,.54,.085)
    pictures=[]
    for ni in [False,True]:
        col=T*(.26+.74*ao)*([.115,.132,.24]+sun*[.54,.26,.14]+rim0*[.25,.49,.87] if ni else [.33,.41,.54]+sun*[1.27,1.09,.94]+rim0*[.47,.71,1.09])
        col+=spec*shine*(.26 if ni else 1.)+T*v[:,0,1:]*(3.6 if ni else 2.67)
        img=np.empty((w*w,3),'f');img[:]=[.64,.71,.81] if sil else [.024,.035,.065] if ni else [.197,.255,.345]
        img[pix]=[.007,.009,.02] if sil else col[face]
        img=img.reshape(width,2,width,2,3).mean((1,3));img[[0,-1]]=img[:,[0,-1]]=.014
        pictures.append(img)
    return pictures
def sheet(path,rows):
    rgb=np.vstack([np.hstack(row) for row in rows])
    h,w,_=rgb.shape
    im=bpy.data.images.new(path,w,h,float_buffer=True)
    im.pixels.foreach_set(np.concatenate([rgb,np.ones((h,w,1),'f')],2).astype('f').ravel())
    im.filepath_raw=str(pic/(path+'.png'));im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
def charts(group):
    n=int(args[args.index('pass')+1]) if 'pass' in args else 0
    rows=[];w=330 if n<3 else 436
    for i,name in enumerate(group):
        yaw=([ -63,19,128,-48] if name in beasts else [-29,9,149,-58] if name not in air else [-8,42,160,2])[n]
        mode=['rest','guard','stagger','guard'][n]
        a=tile(assembly(name,mode,yaw),w,([10,5,25,10])[n])
        if i%4==0:rows.insert(0,[])
        rows[0].append(a[int(n==2)])
    while len(rows[0])<min(4,len(group)):rows[0].append(rows[0][-1]*0+.023)
    sheet('pass'+str(n),rows)


def ram():
    with b.at((0,fy,21)):
        rod((-48,0,0),(48,0,0),4.46,A,10)
        for s in S:
            with flip(s):
                for i in [15,23,45]:rod((i-1,0,0),(i+1,0,0),5.27,E,10)
                path([(26,0,0,4),(22,-4,11,4.5),(10,-4,32,5.1)],wood,8)
                for i in range(4):
                    box((s*0+11,-1+i*3,22),(6,3.92,39-i*4),A if i%2 else wood,.76,(0,-11,0))
        path([(0,0,0,12),(0,-4,33,14),(0,4,49,11)],wood,10)
        with b.at((0,-9,61),(0,-90,0),1.12):dragon()
        for i in range(6):
            with b.at((0,-2,7+i*6),(90,0,0)):
                ring(0,13,1.5,D if i%3 else E,10)
        with lo():
            rod((-48,0,0),(48,0,0),5,A,6)
            path([(0,0,0,13),(0,0,51,13),(0,29,58,11),(0,21,94,5)],wood,6)
def weight():
    with b.at(grip,(81,-18,0),.88):
        rod((0,-17,0),(0,70,0),3.64,D,10)
        for i in range(7):ring(17+i*7,4.1,1.88,E if i%2 else C)
        with b.at((0,69,0),(-84,0,0)):
            hoop(O,7.3,2.4,E,14,6)
            rod((0,-3,0),(0,-13,0),2.1,C)
            lat([(-37,0),(-27,11),(-24,14),(-21,15),(-18,13),(-15,11),(-12,8),(-11,6)],[E,A,D,E,A,A,bronze],10)
            for i in radial(10):
                with b.at(r=(0,i,0)):
                    kite((0,-21,14.51),3,3.3,1,D,E)
                    gem((0,-21,15.6),(1.27,1.62,1),G,1.95)
        with lo():
            rod((0,-16,0),(0,70,0),4,D,5)
            rod((0,69,0),(0,69,20),3.5,E,5)
            lat([(51,0,0,0,21),(66,16,16,0,21),(73,16,16,0,21),(78,6,6,0,21)],[A,D,E],8)
def clasp(p,w,c=None):
    with b.at(p,k=w):
        disc(O,1,.28,D,12)
        hoop((0,0,.18),.9,.123,E,12,4)
        for a in radial(6):
            with b.at(r=(0,0,a)):gem((0,.55,.27),(.131,.29,.12),c or A)
        gem((0,0,.39),(.31,.42,.23),G,1.08,6)
def braid(a,d,w,c1,c2):
    a=np.array(a);d=np.array(d)
    x,y,_=kit.frame(d-a)
    for j in [0,pi]:
        path([(*(a+(d-a)*u+w*(x*sin(u*24+j)+y*cos(u*24+j))*.53),w*.72) for u in np.linspace(0,1,19)],c1 if not j else c2,4)
def fall(p,q,w,c,k=8):
    # banded asymmetric streamers with a weighted embroidered selvedge
    p=np.array(p);v=np.array(q)-p
    for i in range(k):
        x=(i/k-.5)*w;u=w/k
        a=p+[x,0,0];d=v+[x*.54,4.75*sin(i*4.1),.25*x]
        t=a+d*.38+[0,0,1.5*cos(i*1.7)]
        e=a+d*.89
        path([(*a,u*.71,.54),(*t,u*.75,.49),(*e,u*.66,.41),(*(e+d*.036),u*.66,.39),(*(a+d),u*.41,.15)],[c,c,E,c],4)
def finish():
    global b
    if body in ('glare','hound'):return
    b,_=parts['body']
    if who=='golden':
        fall((0,80,-6),(-8,23,-21),23,hay,8)
        for i in S:
            with flip(i):
                for j in range(4):
                    sheaf((j+4,80,6),(8+j*2,57+j%3*4,12.8-j*.6),2.34,j)
        braid((-10,76,10),(7,58,11),.94,leather,hay)
        with b.at((1,65,11.2)):
            disc(O,3,1,A,9)
            thorn((0,2,1),(0,-6,1),2.32,bronze)
    if who=='bell':
        for s in S:
            with flip(s):
                for i in range(6):
                    a=i*.18
                    hoop((sin(a)*22,62+14*a*a,cos(a)*21),(2,2.93),.76,bronze,8,4,ang=(0,50*i,-55+i*6))
        b,_=parts['arm_r']
        for i in range(21):
            a=i*.73
            hoop((grip[0]+10.6*sin(a),fy+5+i*.77,7+10.4*cos(a)),(4.7,2.35),.96,A if i%3 else iron,9,4,ang=(60*(i%2),a*180/pi,6))
        for i in range(6):hoop((grip[0]+2*i,fy-6-i*3.7,11),(2.23,3.1),.88,bronze,9,4,ang=(0,i*58,24))
        b,_=parts['head']
        with b.at((0,J+1,11)):kite(O,6,5,2,D,E);gem((0,1,2),(4.2,.83,1),G,1.5)
    if who=='thorn':
        fall((0,79,-8),(-7,17,-22),28,'485831',12)
        braid((-14,78,9),(10,55,11),.92,leather,bronze)
        kite((1,64,13),2.2,6,1.31,D,bronze)
        for i in range(24):
            x,z=rng.uniform(-13,13),rng.uniform(10.1,12.4)
            y=72+abs(x)*.5
            leaf((x,y,z),(x+1,y-6-i%5,z+2),1.69,moss if i%2 else C,hay)
        for i in range(5):tatters((i*4-9,48,10),4,17+i*3,C,2,-4,3)
    if who=='salt':
        for i in range(3):
            fall((0,81-i*4,-6),(19+i*2,13+i*6,-25-i*6),18,C if i!=1 else D,10)
        for s in S:
            with flip(s):
                for j in range(12):
                    i=j%6
                    shard((i+2,77-j*.71,6),(i+(j%3)*2,63-j*1.61,11+rng.uniform(0,2)),1.6,A if j%2 else ice)
            braid((s*10,73,9),(s*2,56,11),.54,E,D)
        gem((0,60,12),(1.76,6,1.74),ice)
        b,_=parts['head']
        for i in range(17):
            a=i*.28+.92
            shard((5*sin(a),J+9,2+7*cos(a)),(11*sin(a),J-7-i%3*2,2+10*cos(a)),1.82,A)
    if who=='storm':
        fall((-4,78,-6),(-18,21,-24),21,C,12)
        fall((1,68,-10),(16,17,-19),17,glass,8)
        for i in range(6):
            a=i*.36
            path([(-14,77-i*.9,4,1),(-7,69-i,11,.69),(-4,69-i,11,.7),(-1,73-i*.68,11,.86)],E,6)
        for i in range(5):
            with b.at((7,61+i*4,12),(0,0,-19+i*4)):kite(O,4,6,1.52,glass,steel)
        for i in range(3):
            braid((-9,78-i*3,9),(-4,60-i*4,11),.61,E,bronze)
        clasp((-5,70,12),4)
        b,_=parts['arm_l']
        for i in range(14):shard((X+3,fy+5+i*2,4),(X+7+i%4*2,fy+15+i*2,7),2.65,glass)
    if who=='fjord':
        for s in S:
            with flip(s):
                for i in range(4):
                    x=8+i*3;y=76-i*6
                    with b.at((x,y,-17+i*.76),(0,160,0)):
                        disc(O,5.68,1.74,C,10)
                        disc((0,0,.89),4.73,.52,A,10)
                        gem((0,0,1.34),2.46,bronze)
                braid((18,79,12),(4,57,16),1.35,brass,leather)
                for i in range(6):box((15+i,58+i*4,14),(2,2,3),D,.34)
        clasp((0,60,17),5.8)
        fall((4,63,-19),(17,18,-34),32,C,11)
    if who=='silver':
        for i in range(19):
            x=rng.uniform(-9,9)
            with b.at((x,47,7.4-abs(x)*.19),(0,x*3,rng.uniform(-19,19))):
                h=8+4*rng.random();kite((0,-h,2.54),3,h,1.74,A,ink)
                for j in range(5):
                    box((0,-h*1.2+j,4.26),(rng.uniform(.86,2.95),.31,.27),ink,0,(0,0,j%3*12))
        fall((0,81,-5),(22,35,-24),19,A,12)
        braid((11,77,9),(-8,54,9),.92,C,D)
        with b.at((6,76,12)):
            disc(O,2.81,2.56,wine,10)
            gem((.1,0,1.61),1.23,brass)
        b,_=parts['head']
        with b.at((0,J+12,0),(0,0,19)):
            for i in range(6):
                leaf((0,0,0),(-9+i*2,7+i*1.48,-9),2.68,A,ink,i*.6)
    if who=='ochre':
        for s in S:
            with flip(s):
                braid((s*18,75,19),(0,56,16),1.28,C,bronze)
                for i in range(5):
                    with b.at((17+i,48+i*6,-5),(0,90,0)):box(O,(13,4.98,5),A,.65)
        fall((0,58,16),(-4,25,19),13,C,7)
        box((0,68,20),(6,7,2),bronze,.44,(0,0,45))
        for i in range(2):ring(83+i*4,10-i*2,2.3,E)
        b,_=parts['head']
        for j in range(6):
            for x in S:
                box((x*(4+j),J+6-j,7),(.92,12-j*.76,3),D if j%2 else E,.27)
    if who=='bone':
        fall((0,60,-7),(9,12,-21),22,vellum,12)
        for i in range(6):
            with b.at((0,57-i*2.1,0),(0,0,i*5-8)):
                shell([(0,10.6,9.6),(2.16,11,10)],C if i%2 else vellum,10)
        for s in S:
            with flip(s):
                for i in range(8):
                    gem((1+i*1.47,69+i**2*.16,12.1-i*.32),1.19,E if i%2 else D)
                    thorn((1+i*1.47,69+i**2*.16,12.1-i*.32),(2+i*1.47,62+i**2*.16,13.1-i*.32),.89,A)
        with b.at((0,63,13)):
            hoop(O,2.6,.54,D,11,5)
            thorn((0,1,0),(0,-9,1),1.88,A)
        b,_=parts['head']
        for i in range(11):
            with b.at(r=(0,i*22+70,0)):leaf((0,J+5,6),(0,J-13-i%3,13),3.64,ink if i%2 else D,C,1.56)
    if who=='amber':
        for i in range(34):
            x=9+i*.59;y=75-i*1.58;z=-6-i*.58
            leaf((x,y,z),(x+rng.uniform(-7,10),y-rng.uniform(6,11),z+4),3.22,[E,C,A,red][i%4],E,i*1.67)
        for i in range(4):
            path([(-12,76-i,7,.66),(-6,69-i*2,12,.54),(3,68-i*2,12,.5),(11,77-i,9,.59)],gold,7)
        with b.at((-6,72,13)):
            for i in radial(7):
                with b.at(r=(0,0,i)):leaf(O,(0,5,1),1.43,E)
            gem((0,0,.68),1.4,wine)
        fall((0,76,-9),(21,24,-26),16,wine,10)
        for s in S:
            with flip(s):braid((12,78,8),(2,61,12),.78,E,bronze)
    if who=='blossom':
        fall((0,67,-9),(-12,19,-27),26,hay,13)
        for x in [-8,-5,5,8]:
            braid((x,74,9),(x,53,9.5),.78,red,leather)
        for i in range(5):
            with b.at((0,64,10),(0,0,i*72)):gem((0,2.2,1),(1.68,2.33,1.3),silk)
        gem((0,64,12),1,E)
        for j in range(7):
            path([(-11,49-j*.75,3,.73),(-3,49-j*.79,10,.76),(6,49-j*.83,9,.8),(11,49-j*.78,3,.78)],C if j%2 else D,6)

    # Mid-distance silhouette features.
    b,_=parts['body']
    with lo():
        if who=='bell':
            for j in range(3):
                rod((0,42+13*j,0),(0,45+13*j,0),19+j*2,E,10)
        elif who=='ochre':
            for j in range(4):box((0,45+j*9,0),(33+j*6,7,33),A)
        elif who=='bone':
            for j in range(5):box((0,58+j*5,7),(18+j,2.3,6),A)
        else:
            for i in range(12):
                a=i*pi/6
                c=hay if who=='golden' else C if who in ('amber','thorn') else A
                thorn((10*W*sin(a),74,8*W*cos(a)),(16*W*sin(a),46+8*(i%3) if who not in ('storm','salt') else 86,14*W*cos(a)),4.4,c,5)
    for s in S:
        b,_=parts['arm_'+lr(s)]
        with lo(),flip(s),b.at((X,H,0),k=F):
            rod((1,-4,0),(0,4,0),9,A,7,v=7.6)
            orb((2,(fy-H)/F,6),5,D,7,m=3)
        b,_=parts['leg_'+lr(s)]
        with lo(),flip(s),b.at((L,0,0),k=(L*.155,hip/46,L*.155)):
            rod((2,7,0),(1,21,0),4.38,A,6,v=5.1)
            kite((0,37,5),5,9,2.38,C,E)


def haunch(s,front):
    z=37 if front else -45
    x=14 if horse else 21
    y=72 if front else 69
    part('leg_'+('f' if front else 'b')+lr(s),(s*x,y,z))
    k=1 if front else -1
    with flip(s),b.at((x,0,z)):
        with b.at(k=(.83 if horse else 1,1,1)):
            orb((0,y,0),(11 if horse else 15,21 if horse else 25,16 if horse else 21),D if horse else C,10,m=6)
            path([(0,y,0,10 if horse else 14),(1,54,4*k,9 if horse else 12),(2,42,6*k if front else 7,6.5 if horse else 10),(3,28,-3 if front else -11,5.24 if horse else 7.8),(4,12,-4 if front else -10,4.7 if horse else 6.6),(4,6,0 if front else -6,6 if horse else 8.1)],D if horse else C,10)
            with b.at((3,27,-3 if front else -11),(-13 if front else -32,0,0)):
                for j in range(3):
                    shell([(-5+4*j,6+j,6.6+j),(-4+4*j,6.35+j,6.9+j),(-.42+4*j,6.4+j,6.9+j)],[E,A],9,.82,1.64)
            with b.at((4,0,0 if front else -6)):
                if horse:
                    shell([(0,7,8,0,1),(1.7,7.52,8.6,0,1),(6,6.5,7.5),(9,5,5.86)],[E,black,A],10,.76)
                    for i in range(3):thorn((4,15,-2),(4+i*1.5,6,-10),2.7,C)
                else:
                    orb((0,6,0),(10,5.55,11),C,9)
                    for i in range(4):
                        xx=(i-1.5)*5.26
                        lat([(0,3.26,6,xx,7),(3,3.5,6.6,xx,7),(7,2.89,5.64,xx,6),(9,1,2,xx,4)],C,7)
                        shard((xx,4,10),(xx,1,17-abs(xx)*.4),2.15,ice)
            if horse:
                for j in range(3):
                    with b.at((9,69-j*6,1),(0,90,0)):crest(O,14-j,8.45,4,A if j!=1 else D,E)
                clasp((1,44,(6 if front else 7)+7),4.34)
            else:
                for i in range(9):
                    a=i*2.34
                    shard((7*cos(a),68,11*sin(a)),(20*cos(a),54+i%4*6,24*sin(a)-6),5.6,A if i%2 else ice)
            with lo():
                path([(0,y,0,13),(2,42,6,8),(3,27,-3 if front else -11,6),(4,2,0 if front else -6,6)],D if horse else C,6)
                box((4,4,2 if front else -4),(13 if horse else 20,8,16 if horse else 23),black if horse else C)
                orb((0,y,0),(13,19,16),A,7,m=3)
def muzzle():
    p=(0,115,69) if horse else (0,77,62)
    part('head',p)
    with b.at(p,(23 if horse else 4,0,0)):
        if horse:
            path([(0,2,-6,10),(0,3,6,14),(0,1,15,11),(0,-8,34,7.2),(0,-10,39,8.32)],D,12)
            orb((0,-11,37),(8.66,7.85,8.43),black,10)
            path([(0,10,3,13,4),(0,12,13,11,4),(0,4,26,6,3),(0,-3,38,4,2)],A,7)
            for s in S:
                with flip(s):
                    path([(6,10,0,4.1),(10,18,-4,3.2),(12,29,-7,0)],D,6)
                    rod((10,7,13),(8,-10,35),1.74,E)
                    gem((11,5,16),(2,1.5,3.41),G,1.44)
                    hoop((9,-14,34),3.6,.79,E,10,5,ang=(0,90,0))
                    path([(8,-14,34,1),(16,-22,11,.94),(24,-19,-13,.81),(24,-10,-36,.54)],leather)
                    gem((5,-8,44),(1.7,1.2,.73),void)
                    for i in range(4):
                        leaf((1,13,5),(s*(4+i*3),26+i%3*4,-18-i*3),4,C,E,i*.76)
            with b.at((0,7,22),(32,0,0)):kite(O,6,11,4.84,E,D)
            with lo():
                path([(0,4,-5,11),(0,3,12,14),(0,-10,41,8)],D,8)
                for s in S:thorn((7*s,11,0),(13*s,27,-7),5,A)
        else:
            orb((0,0,14),(24,22,24),C,13,m=7)
            orb((0,-12,26),(14,10,12),D,10)
            for s in S:
                with flip(s):
                    orb((14,16,4),(7,7,5),D,8)
                    orb((6.5,-6,33),(8.63,7.38,9),edge,9)
                    path([(4,7,32,4),(11,11,31,5),(22,9,21,1)],A)
                    gem((10,4,34),(5.9,3,2.6),D)
                    gem((10,4,36),(3,1.23,1.17),G,1.67)
                    thorn((9,-9,37),(8,-26,38),3.37,ice,7)
                    for i in range(8):
                        shard((17,10-i*2,17),(30+i%3*3,-10-i*3,17-i*3),5.68,A if i%2 else C)
                    for j in range(3):thorn((6,-7-j,39),(26,-7-j*3,40),.44,D,4)
            gem((0,-4,42),(7.12,4.42,3.1),black,0,7)
            shard((0,9,20),(0,2,38),8.7,A)
            for i in range(27):
                a=i*2.4
                x=sin(a);y=cos(a)
                path([(x*17,y*17,2,7),(x*26,y*26,3,9),(x*(33+i%4*3),y*34-9,-16-i%4*3,0)],A if i%3 else ice,5)
            with lo():
                orb((0,0,10),(29,27,32),C,10,m=4)
                for i in range(9):
                    a=i*2.4
                    thorn((0,0,8),(sin(a)*40,cos(a)*35,-11),12,A,4)
def animal():
    global horse
    horse=who=='violet'
    for s in S:
        for front in (True,False):haunch(s,front)
    muzzle()
    part('tail',(0,78,-65))
    if horse:
        path([(0,78,-60,6),(3,73,-80,8),(11,48,-91,9),(25,19,-106,2)],D,9)
        for i in range(13):
            x=rng.uniform(-7,7)
            path([(x,75,-72,3),(x+6,62,-82-i*.56,3.46),(x*2+13,41,-92,3),(x+27,11+i%5*4,-112,0)],C if i%3==0 else D,5)
    else:
        path([(0,77,-66,5),(6,55,-90,5.7),(27,40,-108,4.5),(46,53,-114,5.87),(48,71,-100,1.6)],C,10)
        for i in range(7):shard((45,53,-111),(46+i*2,72+i%3*5,-112+i*3),3.59,A)
    with lo():path([(0,76,-62,7),(9,53,-85,8),(25 if horse else 49,15 if horse else 56,-108,4)],D if horse else C,6)
    part('body',(0,72,0))
    r=1 if horse else 1.2
    path([(0,72,-68,10,13),(0,72,-50,22*r,25),(0,72,-21,20*r,21),(0,70,9,24*r,24),(0,72,34,24*r,28),(0,75,56,16,20)],D if horse else C,14)
    if horse:
        path([(0,70,39,21),(0,92,48,19),(0,109,59,14),(0,119,72,11)],D,12)
        for i in range(15):
            y=96+i*1.92;z=31+i*2
            path([(0,y-6,z+7,6),(0,y+3,z,6.6),(-5,y+11,z-14,0)],C if i%3==1 else D,5)
        for s in S:
            with flip(s):

                with b.at((0,0,0),(0,90,0)):
                    fall((37,86,21),(54,42,29),47,C,12)
                    fall((-28,80,22),(-22,44,27),23,silk,6)
                for i in range(5):
                    with b.at((20+i*.71,83-i*6,37),(0,74,0)):
                        crest(O,18,10,4,A,E)
                        gem((0,1,2.42),1.44,E)
                path([(0,78,58,2),(17,68,55,2.4),(25,65,28,1.5),(19,84,9,1.85)],E)
                # greaves hanging off a hollow saddle
                path([(10,98,-7,6.9),(21,91,2,8.1),(28,83,6,6.3),(32,67,0,5.6),(34,57,4,5.82)],black,8)
                for i in range(4):
                    with b.at((32-i,60+i*5,1+i),(0,0,11)):
                        lat([(0,6.5),(1,7.1),(5.68,7.38)],[E,A if i%2 else steel],9)
                box((34,55,8),(13,9,21),D,1.9)
                with b.at((36,55,9),(0,73,0)):
                    hoop((0,5,0),(10,12),1.57,E,14)
                    rod((0,17,0),(8,43,-17),1.3,leather)
                with b.at((30,84,7),(0,90,0)):kite(O,9,10,4,A,E)
        box((0,96,-7),(35,8,34),leather,2)
        for t in S:box((0,101,-8+t*14),(33,12,7),A,1.81,(t*18,0,0))
        for i in range(5):box((0,100.2,-16+i*4),(24,1.64,2),hide,.54)
        # splintered shaft projecting from a crushed breastplate
        clasp((0,73,58),8.5)
        b.start=len(b.k['s'])
        with b.at((-5,68,53),(109,-23,0)):
            rod(O,(0,58,0),3.65,wood,9)
            for i in range(6):
                a=i*pi/3
                thorn((2*sin(a),53,2*cos(a)),(4*sin(a),63+i%3*4,4*cos(a)),1.59,hay)
            for i in range(4):ring(18+i*4,4.58,2,E if i%2 else C)
            lat([(7,4),(10,9),(12,10),(19,4)],[C,E,A],10)
        b.end=len(b.k['s'])
    else:
        path([(0,74,33,26),(0,78,64,21)],C,10)
        for i in range(48):
            z=rng.uniform(-58,45);x=rng.uniform(-20,20)
            y=89-.37*abs(x)+rng.uniform(-6,4)
            shard((x,y-11,z),(x*1.63,y+7+i%4*4,z-23),6+i%5,ice if i%3 else A)
        for s in S:
            with flip(s):
                for i in range(22):
                    z=rng.uniform(-60,44)
                    leaf((22,83,z),(34,48+i%4*4,z-17),7,C if i%3 else D,None,1.49)
        for i in range(4):
            path([(-29,42,-25+i*2,1.14),(-32,81,-25+i*2,1.14),(-12,106,-20+i*2,1.14),(14,105,-16+i*2,1.14),(33,79,-8+i*2,1.14),(34,42,-17+i*2,1.14),(17,38,-23,1.14),(-18,39,-31,1.14)],red if i%2 else rust,6,loop=True)
        for s in S:
            with flip(s):
                for j in range(3):
                    p=(33,76+j*5,-26+j*7)
                    rod((18,72,-19+j*7),p,1.36,iron)
                    hoop(p,3.12,.81,E,11,4,ang=(0,90,0))
                with b.at((35,69,-17),(0,90,0)):
                    for i in range(5):hoop((0,0,i*1.44),(10,19),1.06,red if i%2 else rust,13,4)
                path([(34,76,-22,1.06),(36,35,-31,1.26),(35,15,-46,.76)],red,6)
    with lo():
        path([(0,72,-68,14),(0,72,-41,24),(0,71,30,26),(0,74,57,17)],D if horse else C,8)
        if horse:
            rod((0,74,39),(0,118,69),18,D,7,v=12)
            box((0,96,-6),(41,11,33),A)
            rod((-5,68,55),(-31,48,116),3.67,wood)
            for s in S:
                rod((s*18,92,0),(s*34,53,4),7,A,6)
                box((s*24,68,-39),(9,41,38),C)
        else:
            for i in range(12):shard((i%4*11-17,83,40-i*8),(i%4*14-20,109,19-i*8),11,A)


def dowser():
    part('eye',(0,84,0))
    with b.at((0,84,0)):
        lat([(-11,.5),(-10,4),(-7,7),(-2,8.2),(3,7),(9,4),(18,.35)],['286379',C,G,G,'81dbe1',G],16,1.71)
        for a in radial(10):
            with b.at(r=(0,a,0)):
                path([(0,-9.1,5,.14),(0,-6,7.47,.35),(0,-1,8.45,.33),(0,7,5.23,.12)],ice if a<108 else G,5,1.91)
        with lo():lat([(-11,1),(-4,8.4),(3,7),(18,0)],G,9,1.67)
    part('ring',(0,84,0))
    with b.at((0,84,0)):
        for j,(r,t,z,ang) in enumerate([(46,2.14,-5,0),(39,1.68,1,35),(32,1.92,-1,-37)]):
            with b.at((0,0,z),(ang,0,j*42)):
                hoop(O,r,t,A if j!=1 else E,40,7)
                hoop(O,r+t,.49,brass,40,4)
                for i in radial(12):
                    with b.at(r=(0,0,i)):
                        box((0,r,0),(2.54,2*t+1,2*t+1),bronze if j==1 else E,.48)
                        gem((0,r,t+.65),.89,D)
                        if not j:
                            shard((0,r+1,0),(0,r+(11 if i%90==0 else 5),0),2.37,E)
                            gem((0,r,2.61),(.61,1.44,.62),G,.84)
        for a in radial(8):
            with b.at(r=(0,0,a+22.5)):
                with b.at((0,45,-5),k=.9):
                    hoop(O,(4,6),.91,brass,11,5)
                    kite((0,2,1.5),2.34,7,2.13,A,E)
        with lo():
            hoop((0,0,-5),46,2.71,A,22,4)
            hoop(O,39,1.96,E,20,4,ang=(35,0,42))
            hoop(O,32,2,A,18,4,ang=(-37,0,84))
            for i in radial(12):
                with b.at(r=(0,0,i)):thorn((0,46,-5),(0,54,-5),3.26,E)
    part('veil',(0,65,0))
    with b.at((0,65,0)):
        # a spun basin and its return lip
        profile=[(-20,3),(-19,10),(-17,11),(-15,11),(-13,17),(-8,23),(-1,28),(0,29),(2,29),(2.7,27),(1,26),(-6,21),(-11,15),(-13,9),(-13,1)]
        lat(profile,[bronze,E,D,E,A,A,E,E,brass,A,D,C,A,D],28)
        for i in radial(20):
            with b.at(r=(0,i,0)):
                path([(0,-16,10,.68),(0,-13,18,.87),(0,-8,24,.64),(0,0,28,.81)],E,5)
                gem((0,-6,25.9),(1.43,2.78,1.23),C)
                if i%36==0:
                    path([(0,-17,10,.68),(0,-29,14,.52),(0,-43+i%7,10,.43)],brass,5)
                    kite((0,-42+i%7,10),2.74,6,1.72,A,E)
                    gem((0,-43+i%7,11.89),.93,G,.96)
        for i in S:
            with flip(i):
                path([(24,0,0,1.2),(30,5,0,1.2),(29,11,0,.71),(24,24,0,.64),(16,47,0,.45)],E)
                hoop((17,46,0),3.8,.76,A)
        with lo():
            lat([(-19,5),(-8,24),(2,29),(3,26),(-12,9)],A,16)
            for a in radial(8):
                with b.at(r=(0,a,0)):thorn((0,-15,10),(0,-46,12),2,A,4)


def finesse():
    global b
    if body=='glare':
        b,_=parts['veil']
        with b.at((0,65,0)):
            for a in radial(12):
                with b.at(r=(0,a+9,0)):
                    with b.at((0,-7,25),(-38,0,0)):
                        kite(O,3.7,6.83,1.57,D,E)
                        kite((0,.41,1.72),1.78,4,.64,A,E)
                        gem((0,2,2.39),1.1,E)
                    path([(0,1.2,25,1.15),(0,1.87,29,1.34),(0,2.6,31,1.38)],bronze,7)
            for i in range(5):
                a=.87*i
                path([(-18,1,19,1.45),(-20-i*1.52,-3,25,1),(-17-i*2.2,-17-i*5,22,.93),(-12-i*1.87,-32-i*4,18,0)],C if i%2 else A)
            hoop((0,1,0),29.56,.68,E,32,5,ang=(90,0,0))
            with lo():
                hoop((0,1,0),29,.99,E,18,4,ang=(90,0,0))
        b,_=parts['ring']
        with b.at((0,84,0)):
            for i in radial(12):
                with b.at(r=(0,0,i)):
                    disc((0,46,-2.5),2.86,1.58,bronze,9)
                    hoop((0,46,-1.5),2,.42,E,10,4)
                    gem((0,46,-.85),1.55,A)
            for i in range(3):
                with b.at(r=(0,0,74+i*8)):
                    hoop((0,46,-5),4.57,1.13,D,14,5,ang=(0,90,0))
        return
    if body=='hound':
        b,_=parts['body']
        if horse:
            for s in S:
                with flip(s):
                    with b.at((0,0,0),(0,90,0)):
                        for j in range(5):
                            with b.at((22+8*j,74,23+j*.61)):
                                kite((0,0,0),5,14,2.44,C,E)
                                gem((0,3,2.34),(2.5,4,1.07),E)
                                leaf((0,-7,2),(0,-26-j%3*6,6),3.92,D,brass)
                        braid((53,82,22),(17,74,25),1.06,E,leather)
                        clasp((51,76,26),5.6)
                    ring(85,6,2.4,E,10,27,6)
                    with b.at((32,79,5),(0,90,0)):
                        clasp(O,4.3)
                    path([(12,98,6,2),(18,101,2,1.63),(25,95,-8,1.86),(26,88,-16,2)],E,6)
                    for j in range(3):
                        path([(7,99,-12,1.57),(17,95,-20-j*2,1.27),(31,73-j*3,-17,1.36),(40,59-j*4,-17,.54)],C,5)
            b,_=parts['head']
            with b.at((0,115,69),(23,0,0)):
                for s in S:
                    with flip(s):
                        with b.at((12,3,9),(0,69,0)):
                            clasp(O,3.11)
                        for j in range(4):kite((s*4,12-j,10+j*5),4,5,3,A,E)
        else:
            for i in range(48):
                a=i*2.4;x=sin(a);y=cos(a)
                z=29+i%5*4
                path([(21*x,74+15*y,z,6),(31*x,73+22*y,z+1,8),(36*x,65+27*y,z-8,5),(41*x,57+29*y,z-22,0)],[D,C,A if i%3==0 else C],6)
            for s in S:
                with flip(s):
                    braid((33,76,-18),(28,95,13),1.55,rust,red)
                    path([(30,82,-28,1.65),(37,72,-35,1.5),(39,47,-38,1.63),(35,39,-16,1.48),(29,69,-11,1.22)],red,7)
            b,_=parts['head']
            with b.at((0,77,62),(4,0,0)):
                for i in range(22):
                    a=i*2.4
                    path([(19*sin(a),20*cos(a),17,5.91),(23*sin(a),23*cos(a),14,6.3),(30*sin(a),28*cos(a)-13,4,0)],C if i%2 else ice,6)
                for s in S:
                    with flip(s):
                        path([(5,7,35,1.6),(12,9,34,2.23),(21,11,26,1.19)],D,6)
                        for i in range(5):thorn((i*2,-16,31),(i*2,-36+i,23),3.37,C,5)
        for s in S:
            for side in ('f','b'):
                b,p=parts['leg_'+side+lr(s)]
                with b.at(p),flip(s):
                    for i in range(4):
                        if horse:
                            with b.at((4,-52+i*2,-4 if side=='f' else -10)):
                                lat([(0,6),(1.46,6)],E if i==0 else leather,8)
                        else:shard((10,i*3-16,-2),(17,-29+i*4,-16),4,ice)
                    with lo():kite((0,-19,11),11,18,4,A,E)
        return
    b,_=parts["body"]
    if who=='fjord':
        # weathered tarred wale and teeth
        for j in range(5):box((0,48+j*6,15),(28,1.13,2),D,.41)
    garments()
    relics()
    mends()


def horizon(total,unit):
    global b
    b=total
    with lo(),b.at(k=unit):
        if body=='glare':
            hoop((0,84,0),46,3.8,A,14,3)
            lat([(41,3),(65,29),(67,23)],E,5)
            gem((0,85,0),(9,14,9),G,1.64,5)
        elif body=='hound':
            path([(0,70,-64,18),(0,70,26,32),(0,77,57,16)],D if horse else C,5)
            for s in S:
                for z in [-43,37]:rod(((18 if horse else 25)*s,0,z),((14 if horse else 21)*s,74,z),8 if horse else 13,D if horse else C,4)
            thorn((0,76,-57),(22,20,-101),10,D,4)
            if horse:
                rod((0,76,39),(0,123,69),16,D,4)
                gem((0,113,83),(14,21,26),A,0,5)
                box((0,95,-7),(38,16,34),A)
            else:
                gem((0,77,70),(35,34,42),A,0,6)
                for s in S:thorn((15*s,84,81),(34*s,112,62),12,ice,4)
        else:
            h0,spread,stride,lean,low,hs,drop,xscale,extra,gesture=fits[who]
            head=parts['head'][1];j=head[1];z=head[2]
            shell([(h0-5,11*W,8*W),(H,18*W,12*W,0,lean*.75),(J+1,8*W,7*W,0,lean)],[D,A],4)
            gem((0,j+7*hs,z),(8*hs,11*hs,9*hs),D if who not in ('bone','salt') else A,0,5)
            for s in S:
                p=parts['arm_'+lr(s)][1]
                q=p+(rot(*gesture) if s>0 else np.eye(3))@np.array([s*2*F,fy-H+(extra if s>0 else 0),grip[2]])
                rod(((L+2+spread)*s,0,s*stride),(L*s,h0,0),L*.99,D,3)
                rod(q,p+[0,6*F,0],(8.3 if heavy or (s>0 and who=='storm') else 5.6)*F,A,4,v=9.36*F)
            with b.at(parts['arm_r'][1]-[-X,H,0]):
                if who=='fjord':
                    rod((-44,fy,21),(44,fy,21),6,wood,3)
                    path([(0,fy,21,14),(0,fy+3,51,14),(0,fy+27,62,13),(0,fy+17,92,5)],A,3)
                elif who=='ochre':
                    with b.at(grip,(81,-18,0),.88):
                        rod((0,-12,0),(0,69,0),4,D,3)
                        gem((0,69,15),(17,17,23),A)
                else:
                    with attach(),b.at(r=(0,-36 if who=='golden' else -22,0)):smallweapon(True)
            if who in ('thorn','storm','silver'):
                for s in S:
                    thorn((s*3,j+6,z),(s*23,j+22,z-3) if who=='thorn' else (s*10,j+22,z) if who=='storm' else (s*29,H+13,0),5 if who!='silver' else 11,ash if who=='thorn' else E if who=='storm' else A,3)
            elif who=='blossom':thorn((0,j+8,z),(0,j+17,z),20,hay,6)
            elif who=='bone':thorn((0,j+9,z+2),(0,j+1,z+17),5.4,A,4)
            elif who=='amber':thorn((0,j+8,z),(12,j+22,z-4),6,C,4)
            elif who=='bell':rod((0,49,1),(0,56,1),21,bronze,5)
            if count(b.farv)<=108:
                shell([(14 if not heavy else 24,18*W,6,9 if who in ('amber','salt','silver') else -3,-18),(H,14*W,6,0,lean-6)],hay if who in ('golden','blossom') else C,4)
            if count(b.farv)<=114:gem((0,j+6,z+6),(4.5,1.62,2.6),G,1.4,3)
    assert count(b.farv)<=120,(who,count(b.farv))
def scan(file):
    blob=file.read_bytes()
    magic,version,length,jlen=struct.unpack_from('<4sIII',blob)
    assert magic==b'glTF' and version==2 and length==len(blob)
    doc=json.loads(blob[20:20+jlen])
    def read(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
        typ={5126:'<f4',5121:'u1',5125:'<u4'}[a['componentType']]
        arr=np.frombuffer(blob,typ,v['byteLength']//np.dtype(typ).itemsize,28+jlen+v.get('byteOffset',0))
        assert np.isfinite(arr).all()
        return arr.reshape(a['count'],-1)
    res={}
    for node in doc['nodes']:
        lev=node['name']
        assert lev in ['mesh','det','far'] and set(node)=={'name','mesh'}
        prim=doc['meshes'][node['mesh']]['primitives'][0]
        idx=read(prim['indices']).reshape(-1,3)
        g={a:read(i) for a,i in prim['attributes'].items()}
        p=g['POSITION'][idx];c=g['COLOR_0'][idx]/255;v=g['TEXCOORD_1'][idx]
        assert np.all(v[...,0]>=1) and np.all(c[...,:3]<=.75) and np.max(v[...,1])<=2.4,file
        assert np.all(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>1e-11),(file,lev)
        assert len(idx)>0 and np.all(np.linalg.norm(g['NORMAL'],axis=1)>.95),file
        res[lev]=p,c,v
    assert 'mesh' in res and 'far' in res
    return res
def verify(name):
    choose(name)
    record[name]={}
    for tag in [*joints[name],'all','reward']:
        f=out/(('fo_'+name+'_'+tag if tag!='reward' else 'we_'+GIFT.get(name,name))+'.glb')
        r=scan(f)
        costs={lev:len(d[0]) for lev,d in r.items()}
        record[name][tag]=[costs['mesh']+costs.get('det',0),costs['far']]
        if tag=='reward':
            gifts[name]=tuple(np.concatenate([d[j] for l,d in r.items() if l!='far']) for j in range(3))
            p=gifts[name][0].reshape(-1,3)
            y,z=bosses[name]
            gstats[name]=[len(gifts[name][0]),np.linalg.norm(p,axis=1).max(),p[:,1].max(),np.ptp(p,0),(-(z+1.5)*.01,y*.01,0)]
        else:
            for lev,d in r.items():raw[name,tag,lev]=d
    cloud=np.concatenate([raw[name,tag,'far'][0]+p for tag,p in joints[name].items()])
    assert np.allclose(cloud,raw[name,'all','mesh'][0],atol=2e-6)
    total=sum(record[name][t][0] for t in joints[name])
    assert 13000<=total<=17000 and 1500<=record[name]['reward'][0]<=2800
    assert record[name]['all'][0]<=1400 and record[name]['all'][1]<=120
    p=assembly(name)[0].reshape(-1,3)
    stats[name]=(total,len(cloud),np.ptp(p,0))
    print('verified',name,total,record[name]['all'],record[name]['reward'],flush=True)


def tailor():
    global b
    if body=='glare':
        # all three moving hoops pass behind the bowl, even at the limit of its sway
        b,p=parts['ring'];p[2]=-44
        for level in (b.k,b.farv):
            for d in level['s']:
                d['p'][...,2]=d['p'][...,2]*.52-44
                d['n']=norm(d['n']/[1,1,.52])
        return
    if body=='hound':
        b,p=parts['tail']
        for level in (b.k,b.farv):
            for d in level['s']:
                v=d['p'];v[...,2]-=np.clip((76-v[...,1])*.65,0,15)
        if horse:
            b,_=parts['body']
            for s in S:
                with flip(s):
                    with b.at((15,96,-5),(0,0,-24)):
                        lat([(0,7),(6,8),(7,8),(7,6.5),(2,5.6)],[steel,E,black,void],12)
                    for i in range(4):
                        rod((29,56+i*2,14),(39,56+i*2,14),.69,bronze,5)
        else:
            b,_=parts['body']
            for s in S:
                with flip(s):
                    for i in range(12):
                        x=rng.uniform(14,22);y=rng.uniform(66,83);z=rng.uniform(-57,-20)
                        path([(x,y,z,4.76),(x+5,y-3,z-2,6.43),(x+8,y-11,z-9,4.21),(x+7,y-20,z-19,0)],[C,C,ice],6)
                    with b.at((33,74,-25),(0,90,0)):
                        hoop(O,(5,9),1.23,steel,14,6)
                        box((4,-1,0),(3.3,6.4,3),E,.54,(0,0,-17))
            b,_=parts['head']
            for s in S:
                with flip(s):
                    for i in range(6):
                        shard((10+i,81,89),(18+i*2,81-i*3,93),1.85,C)
        return
    if who=='fjord':
        # curled fingers close on the continuous cross-bar
        b,_=parts['arm_l']
        path([(38,30,23,2.88),(35,27,24,2.45),(32,31,24,2.11),(33,34,25,1.76)],A,8)
    if who in ('golden','thorn','salt','storm','bone','amber','blossom','silver'):
        b,_=parts['body']
        cloak={'thorn':'485831','golden':hay,'amber':wine}.get(who,C)
        # scalloped cloth lining underneath the split hems
        for i in range(11):
            x=(i-5.5)*1.86;rr=[]
            for j,(y,z) in enumerate([(76,-6),(65,-12),(45,-17),(33,-21),(31,-21.25),(23,-23)]):
                a=j/5;wave=sin(a*4+1)
                f=1+1.04*a
                drift={'amber':15,'salt':13,'silver':10,'blossom':-7,'storm':-4}.get(who,1)*a*a
                rr.append([(x*f+q*1.86*f+drift+wave*2,
                            y-(6*sin(x*.33+1.22)+3*sin(x*3))*(a**2),
                            z-(1-abs(q*2-1))*1.66+.026*x*x+1.4*sin(2*a+x*.39)) for q in (0,.5,1)])
            for j,(a,h) in enumerate(zip(rr,rr[1:])):
                for z in range(2):
                    f=[[a[z],a[z+1],h[z+1]],[h[z+1],h[z],a[z]]]
                    tri(f+[t[::-1] for t in f],E if j==3 else cloak)
        if who in ('golden','thorn','bone'):
            for s in S:
                with flip(s):
                    braid((10,75,-8),(0,61,-15),.74,bronze,E)
            with b.at((0,61,-15),(0,180,0)):clasp(O,3.76)
    b,_=parts['body']
    for k in [b.k,b.farv]:
        for d in k['s']:
            v=d['p']
            x,y,z=v.transpose(2,0,1)
            if who=='amber':y+=np.clip((30-y)*.44,0,11)
            if who=='salt':y+=np.clip((30-y)*.31,0,7)
            if kind=='polearm':
                # Leave a channel for the counterweight behind the right arm.
                x+=np.maximum(-x-10,0)*np.clip((-z-6)*.11,0,.87)
            if not heavy:
                atside=np.clip((H-7-y)*.095,0,1)*np.clip((z+19)*.1,0,1)
                x[:]=x*(1-.83*atside)+.83*atside*np.clip(x,-X+6*F,X-6*F)
                # flare downwind after clearing the elbows
                away=np.clip((-z-10)*.09,0,1)*np.clip((57-y)*.07,0,1)
                z-=away*4
                x+=away*(6 if kind=='polearm' else 1)
    if who in ('salt','bone','thorn'):
        b,_=parts['head']
        for k in (b.k,b.farv):
            for d in k['s']:
                x,y,z=d['p'].transpose(2,0,1)
                x*=1-.28*np.clip((J+8-y)*.066,0,1)
                if who=='thorn':x*=.86
                if who=='salt':x*=.9
    if who=='bell':
        b,_=parts['head']
        for k in (b.k,b.farv):
            for d in k['s']:d['p'][...,2]+=np.clip((d['p'][...,1]-J+4)*.76,0,6)
        with b.at((0,J+6,20)):kite(O,6.5,5,1.72,D,E);gem((0,0,1.94),(4.2,.74,1),G,1.38)
    if who in ('storm','fjord','ochre'):
        b,_=parts['head']
        for s in S:
            with flip(s):path([(1,J+5,9,1),(3,J+7,10,1),(6,J+8,8,.85)],E,5)

# Batch the tangent-frame calculation used by kit's hemisphere AO baker.
def bake(self,k,rays=14,dist=.4,ground=True):
    if 's' not in k:return
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    P=gather(k,'p');V=P.reshape(-1,3);N=gather(k,'n').reshape(-1,3)
    pts=V.tolist();polys=np.arange(len(V)).reshape(-1,3).tolist()
    if ground:
        g=len(V);y=V[:,1].min()-.007
        pts.extend([(-15,y,-15),(15,y,-15),(15,y,15),(-15,y,15)])
        polys.append([g,g+1,g+2,g+3])
    cast=BVHTree.FromPolygons(pts,polys).ray_cast
    _,idx,rev=np.unique(np.c_[V.round(3),N.round(2)],axis=0,return_index=True,return_inverse=True)
    org=V+.06*(np.repeat(P.mean(1),3,0)-V)+N*min(.012,dist*.035)
    Z=N[idx];X=norm(np.cross(np.eye(3)[(abs(Z[:,1])<.9).astype(int)],Z));Y=np.cross(Z,X)
    a=(np.arange(rays)+.5)/rays;ph=np.arange(rays)*2.39996
    H=np.stack([np.sqrt(1-a)*np.cos(ph),np.sqrt(1-a)*np.sin(ph),np.sqrt(a)],1)
    rays0=(H@np.stack([X,Y,Z],axis=1))
    oc=[]
    for pt,dirs in zip(org[idx].tolist(),rays0.tolist()):
        pt=Vector(pt);h=0.
        for direction in dirs:
            t=cast(pt,Vector(direction),dist)[3]
            if t is not None:h+=1-.7*t/dist
        oc.append(max(.18,1-h/rays*1.05))
    vals=np.asarray(oc)[rev.reshape(-1)].reshape(-1,3)
    j=0
    for d in k['s']:
        end=j+len(d['p']);d['c'][...,3]*=vals[j:end];j=end
B.bake_ao=bake


def stance(name):
    return -56 if name in beasts else -10 if name in air else -48 if name=='fjord' else -29
def lineup(group,level='near'):
    # Render equally scaled at the same baseline. Gold post at the origin of each sheet.
    post=B()
    post.box((0,.9,0),(.13,1.8,.13),'paint',color(brass))
    post.box((0,1.76,0),(.35,.08,.18),'paint',color(gold),emit=.45)
    all0=[tuple(gather(post.k,k) for k in ('p','c','u2'))]
    for name in group:
        if level=='horizon':
            t,c,v=raw[name,'all','far']
            arr=(t@rot(0,stance(name)).T,c,v)
        else:arr=assembly(name,'rest',stance(name),level=='far')
        all0.append(arr)
    H=max(a[0][...,1].max() for a in all0)
    gap=.63
    W=sum(np.ptp(a[0][...,0])+gap for a in all0)+gap
    x=gap-W/2
    for a in all0:
        place(a,(x-a[0][...,0].min(),0,0))
        x+=np.ptp(a[0][...,0])+gap
    ortho(0,0,H*.5,W,.059)
    px=6200 if level=='near' else 3840
    shot('champions'+('' if level=='near' else '_'+level),px,int(px*H*1.22/W),5 if level=='near' else 3)
    clear()
def rangeproof(name):
    rows=[];sample=[]
    for mode,yaw in zip(['guard','wind','blow','stagger'],[stance(name),53,-52,-16]):
        if name in air:yaw={'wind':18,'blow':-15,'stagger':2}.get(mode,yaw)
        if name in beasts and mode=='stagger':yaw=41
        d=assembly(name,mode,yaw)
        views=[tile(d,320,dist) for dist in (5,10,25)]
        rows.insert(0,[v[0] for v in views]+[v[1] for v in views])
        sample.append([v[i%2] for i,v in enumerate(views)])
    sheet(name+'_combat',rows)
    sheet(name,[[tile(assembly(name,'rest',ang),460,0)[0] for ang in [0,85,162]]])
    return sample
def plateproof(group):
    # Compare high, assembled, and horizon at the same bearing.
    for i in range(0,len(group),4):
        subset=group[i:i+4];rows=[]
        for name in subset:
            yaw=stance(name);t,c,v=raw[name,'all','far']
            rows.insert(0,[tile(d,285,25)[0] for d in [assembly(name,'rest',yaw),assembly(name,'rest',yaw,True),(t@rot(0,yaw).T,c,v)]])
        sheet('distance_'+str(i//4+1),rows)
def proofs(group):
    review='review' in args
    if 'motion' in args:
        for name in group:motion(name)
    if review or 'pose' in args:
        for name in group:
            rangeproof(name)
            print('combat proof',name,flush=True)
    if 'refresh' in args:
        for name in ['high','copper']:rangeproof(name)
    if len(group)==14 and len(cuts)==12:
        (root/'.cache'/'ranges.json').write_text(json.dumps(cuts))
    if len(group)==14 and 'reuse' in args and (root/'.cache'/'ranges.json').exists():
        cuts.update(json.loads((root/'.cache'/'ranges.json').read_text()))
    if review or 'outline' in args:
        if len(cuts)==12:silhouettes()
        sheet('outline_40m',[[tile(assembly(name,'rest',stance(name)),272,40,True)[0] for name in group]])
        plateproof(group)
    if 'distance' in args:
        studio()
        plateproof(group)
        for level in ['far','horizon']:lineup(group,level)
    if review or 'line' in args or 'gallery' in args:
        studio()
        if review or 'gallery' in args:gallery()
        if review or 'line' in args:
            for level in ['near','far','horizon']:lineup(group,level)
    if 'chart' in args:
        args.extend(['pass','3'])
        charts(group)
    if len(group)==14:document()
    if 'watch' in args:watch()


territories=['tawny downs','black pinewood','cold coast','salt flats','snow mountains','storm crags','wet fjords','birch wood','lilac steppe','stepped mesas','red canyons','white dunes','permanent October','quiet terraces']
sources=['mask slit','helm slits','visor','veil slit','eyes','crown visor','visor','mask slit','eyes','tower slit','suspended drop','beak sockets','visor','under brim']
def reachof(name):
    tag={'high':'head','violet':'body','copper':'ring'}.get(name,'arm_r')
    def reach0(mode):
        D=pose(name,mode);x,R=D[tag];t=raw[name,tag,'mesh'][0]
        if name=='violet':t=t[t[...,2].mean(1)>1.92]
        p=t@R.T+x-D['eye' if name in air else 'body'][0]
        return np.linalg.norm(p[...,[0,2]],axis=2).max()
    return ' → '.join('%.2f'%reach0(mode) for mode in ['rest','blow'])
def vec(p,n=2):
    return ', '.join(f'{x:.{n}f}' if round(float(x),n) else '0' for x in p)
def document():
    lines=['# Who stands alone on the hill','',
    '[The watch](pictures/watch.png) · [Unarmed](pictures/unarmed.png) · [Lineup](pictures/champions.png) · [Distance](pictures/champions_far.png) · [Horizon](pictures/champions_horizon.png) · [40 m silhouettes](pictures/outline_40m.png) · [Rewards](pictures/rewards.png) · [Absolute pivots](joints.json) · [Part counts](triangles.json)','',
    'Use `fo_NAME_PART.glb` and `we_NAME.glb`. All dimensions are metres. The post is 1.8 m. Replace the rigid set with `all` at the ground origin for distance. Counts show moving total / all / horizon. Hound height is at the shoulder, Dowser height spans the hovering figure. Reach is the horizontal radius from the body pivot at rest → blow, including the striking arm, jaws, broken lance or ring. Light colours are sRGB tints before emission.','',
    '| Country · views | Champion · poses | Body · height | Triangles | Reach | Lit feature | Reward · tris | Tip radius / +Y | Glow XYZ · shared colour |',
    '|---|---|---|---:|---|---|---|---|---|']
    for i,name in enumerate(names):
        choose(name)
        a,r,y,w,p=gstats[name]
        tag='eye' if name in air else 'head'
        points,col,v=raw[name,tag,'mesh']
        mask=v[:,0,1]>.1
        pos=points[mask].mean((0,1))+joints[name][tag]
        if name in air:pos=np.array(joints[name]['eye'])
        lines.append(f'| [{name}](pictures/{name}.png) · {territories[i]} | [{title}](pictures/{name}_combat.png) | {body} · {heights[name]:g} | {stats[name][0]} / {record[name]["all"][0]} / {record[name]["all"][1]} | {reachof(name)} | {sources[i]} ({vec(pos)}) | {kind} · {a} | {r:.3f} / {y:.3f} | ({vec(p,3)}) #{G.upper()} |')
    lines.extend(['',
    '**Mounting.** +Y up, +Z forward, +X left. Subtract the parent pivot when nesting. No skin or collision. Grip is the origin, tip +Y, cutting side +Z. Grip diameters are 38, 48 and 54 mm for sword, polearm and hammer. Polearms take a second hand at (0, .507, 0) on the .402–.612 wrap. The listed weapon light is the stone on the −X side. The matching stone is mirrored on +X.','',
    '**Movement.** Follow `pose()` in [champs1.py](tools/champs1.py). Keep biped feet in root space. Swing arms about X at 1 Hz on husks and .6 Hz on masons. Pitch the torso to 30°, raise the striking arm to −168° and drive down at 140°/s. Use 26° body yaw for sweeps. Keep both Fjord arms in sync through the −131° to −22° ram stroke. Turn heads about Y at 30°/s. Hounds stride around X at 1.8 Hz with root lift and sweep the tail around Y at 1 Hz. Turn the drop around Y at 20°/s, ring about Z at 22°/s and basin ±8° about X at .5 Hz.','',
    '**Proofs.** Each combat sheet shows guard, wind-up, blow and stagger from a 1.8 m eye. Day then dusk, each at 5, 10 and 25 m from the front extent, reframed. Blender projections approximate light without the painted atlas. Plate sockets, fingers around the ram, hanging cloth and fur overlap at joints. The lion’s mane brushes the forelegs. Check these contacts during blended Godot motion. Thin cords and foliage merge first at distance. Rebuild with background Blender and `tools/champs1.py -- review motion watch`. Use `-- reuse review` for proofs from disk.'])
    (root/'NOTES.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')


def distance_trim():
    global b
    if who=='high':
        b,_=parts['body']
        with b.at((-24,99,-32),(-16,-10,-37),.3):
            # Climber's pick wedged deep in the crest, tangerine leash still attached
            with b.at((0,-115,0),(0,-90,0)):
                headwork()
                rod((0,-13,0),(0,121,0),3.5,D,8)
                for i in range(7):ring(4+i*4,4.6,2.5,rust,7)
                hoop((0,-14,0),7,2.1,steel,10,4)
                path([(0,-14,0,1.9),(-20,-24,14,1.8),(-34,27,15,1.7),(-22,83,11,1.6),(4,128,4,1.2)],red,6)
                gem((0,119,7),3,G,1.77)
                with lo():
                    rod((0,-13,0),(0,121,0),4,D,5)
                    rod((-22,118,0),(32,112,0),8,A,4)
    if body=='glare':
        b,_=parts['veil']
        # bowed suspension wires nearly meet the moving assembly behind
        for s in S:
            with flip(s):
                path([(26,65,0,1.75),(32,69,-7,1.21),(32,78,-17,.86),(29,90,-25,.72),(22,106,-27,.69)],E)
                hoop((22,106,-27),3.4,.98,A,10,5,ang=(0,40,0))
                with lo():path([(25,65,0,1.8),(31,74,-10,1.53),(22,106,-27,.93)],E,4)
        with lo():
            for i in radial(12):
                with b.at((0,65,0),(0,i,0)):rod((0,-16,11),(0,1,29),1.28,E,4)
        b,_=parts['ring']
        with lo():
            for i in radial(8):
                with b.at((0,84,0),(0,0,i+22.5)):gem((0,46,0),(3.5,6,4),A,0,5)
        return
    if body=='hound':
        b,_=parts['body']
        with lo():
            for s in S:
                with flip(s):
                    if horse:
                        with b.at((35,60,9),(0,73,0)):hoop(O,(12,13),2.25,E,9,3)
                        box((34,55,7),(13,10,25),black)
                        for i in range(3):box((25,73-i*6,36),(10,6,34),A if i!=1 else E)
                        for i in range(4):thorn((25,82,-22-i*9),(32,32+4*(i%2),-32-i*9),6.4,silk if i==1 else C)
                        path([(0,79,57,3),(21,68,50,3),(23,74,8,3)],E,4)
                    else:
                        with b.at((34,72,-19),(0,90,0)):
                            hoop(O,(11,21),3,rust,10,4)
                        rod((31,79,-17),(39,22,-33),1.6,red,4)
                        for i in range(4):thorn((19,79,43-i*7),(39,33+i*7,30-i*8),12,A)
            if horse:
                for i in range(4):thorn((0,95+i*6,40+i*6),(-3,107+i*8,15+i*6),9,C)
            else:
                path([(-34,76,-21,3.1),(-13,103,-20,3.1),(16,104,-19,3.1),(35,75,-17,3.1)],red,5)
        b,_=parts['head']
        with lo():
            if horse:
                with b.at((0,115,69),(23,0,0)):
                    path([(0,11,0,10),(0,14,13,11),(0,-3,38,3)],A,5)
                    for s in S:
                        rod((11*s,9,8),(8*s,-9,36),1.8,E,4)
                        gem((11*s,5,16),3.72,G,1.11)
            else:
                with b.at((0,77,62)):
                    for s in S:
                        gem((10*s,4,36),(5,2.5,3),G,1.28)
                        thorn((8*s,-6,36),(8*s,-26,38),4.7,ice)
                    orb((0,-7,34),(15,8,10),edge,8,m=3)
                    gem((0,-4,43),(8,5,3),black)
        return
    b,_=parts['body']
    with lo():
        shell([(hip-1,11*W,8*W),(hip+5,11*W,8.6*W)],C,7)
        if not heavy:
            col=hay if who=='golden' else C
            for i in range(5):
                x=(i-2)*5
                thorn((x,47,6),(x*1.4-2,24+i%3*4,12),5.6,col,4)
                thorn((x,72,-5),(x*1.63+(11 if who in ('amber','salt') else -5),17+i%2*5,-23),7,col,5)
            gem((0,69,11),(3,4,2),E)
        elif who=='bell':
            for j in range(3):
                w=18+j*2
                lat([(42+13*j,w),(49+13*j,w*.77),(56+13*j,w*.67)],A,10)
        elif who=='fjord':
            for i in range(4):box((0,52+i*7,0),(38+i*5,5.5,32),wood)
            for s in S:
                rod((s*17,82,15),(0,54,17),2.37,E,4)
        elif who=='ochre':
            for i in range(7):box((0,43+i*6,-25+i*1.63),(17,5,16),A)
            box((0,60,18),(9,37,2),C)
        if who=='silver':
            for j in range(4):kite((0,58+5*j,10),12,6,2,A,D)
    for s in S:
        b,_=parts['arm_'+lr(s)]
        with lo(),flip(s),b.at((X,H,0),k=F):
            if who in ('salt','storm','amber','golden','thorn'):
                for i in range(3):
                    a=i*2.1
                    thorn((6*sin(a),2,6*cos(a)),(6+9*sin(a),18-i*3 if who in ('salt','storm') else -13,9*cos(a)),4.72,hay if who=='golden' else C,4)
            elif who in ('ochre','fjord','blossom'):
                for i in range(3):box((3,4-3*i,0),(16,3,17),A)
            if heavy:
                rod((1,-4,0),(2,-10,1),5.5,C,6)
                box((2,(fy-H)/F,6),(11,10,11),D)
    if who=='fjord':
        b,_=parts['arm_r']
        with lo(),b.at((0,fy,21)):
            for s in S:
                thorn((6*s,34,60),(13*s,47,40),6,E)
                gem((10*s,30,69),4,G,1.87)
            path([(0,23,61,7),(0,8,70,6),(0,9,91,3)],A,5)
            rod((0,0,10),(0,0,49),15,D,7)
    b,_=parts['head']
    with lo(),b.at((0,J,2)):
        if who=='golden':
            lat([(8,8),(10,9),(17,6)],C,8)
            for i in range(5):thorn((0,9,0),(5*sin(i*2),20,7*cos(i*2)),2.91,straw,4)
        if who=='bell':
            lat([(7,10),(15,3)],A,9)
            hoop((0,16,0),4,1.7,E,8,3)
        if who=='ochre':
            box((0,11,0),(16,6,16),E)
            box((0,17,0),(11,6,11),A)
        if who=='thorn':
            for s in S:
                for i in range(3):thorn((s*(10+4*i),14+i,0),(s*(8+i*5),24+i*2,-4),2.22,ash,4)
        if who=='blossom':
            rod((0,8,0),(0,10,0),19,D,10)
        if who=='bone':
            for s in S:thorn((5*s,8,0),(8*s,-9,-1),6,C)


def watch():
    # Four continuous terraces, spaced out in depth so their contact shadows stay local.
    # The separate straight lineup remains the scale drawing.
    studio()
    ground.hide_render=True
    sky=bpy.data.materials.new('Haze');sky.use_nodes=True
    nt=sky.node_tree;nodes=nt.nodes
    coords=nodes.new('ShaderNodeTexCoord')
    separate=nodes.new('ShaderNodeSeparateXYZ')
    ramp=nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=(.24,.27,.31,1)
    ramp.color_ramp.elements[1].color=(.014,.026,.065,1)
    mid=ramp.color_ramp.elements.new(.37);mid.color=(.078,.135,.19,1)
    sh=nodes.new('ShaderNodeEmission')
    for f,t in [(coords.outputs['Generated'],separate.inputs[0]),(separate.outputs[1],ramp.inputs[0]),(ramp.outputs[0],sh.inputs[0]),(sh.outputs[0],nodes['Material Output'].inputs[0])]:nt.links.new(f,t)
    sky.cycles.emission_sampling='NONE'
    groups=[names[:4],names[4:7],names[7:10],names[10:]]
    angle=.088
    span=35;h0=7.5
    ortho(0,0,(h0*2-.62)/cos(angle),span,angle)
    def point(p,col,w):
        lamp=bpy.data.lights.new('Ember','POINT')
        lamp.energy=w;lamp.shadow_soft_size=.62;lamp.color=col
        ob=bpy.data.objects.new('Ember',lamp);sc.collection.objects.link(ob)
        ob.location=p
    for row,group in enumerate(groups[::-1]):
        y=row*24;z=(row*h0-y*sin(angle))/cos(angle)
        bpy.ops.mesh.primitive_plane_add(size=2,location=(0,y,z-.012))
        floor=bpy.context.object;floor.scale=(19,8,1)
        floor.data.materials.append(ground.data.materials[0])
        bpy.ops.mesh.primitive_plane_add(size=2,location=(0,y+7.98,z+2.99),rotation=(pi/2,0,0))
        panel=bpy.context.object;panel.scale=(19,3.035,1)
        panel.data.materials.append(sky)
        for prop in ('visible_diffuse','visible_glossy','visible_shadow'):setattr(panel,prop,False)
        arr=[]
        for name in group:
            yaw=dict(thorn=-16,golden=-23,high=60,fjord=-49,storm=-39,ochre=-37,blossom=-37,amber=-23,violet=-63,bone=-26,copper=-4,silver=-28,bell=-16,salt=-17)[name]
            arr.append(assembly(name,'guard',yaw))
        widths=np.array([np.ptp(a[0][...,0]) for a in arr])
        gap=(span-widths.sum())/(len(arr)+1)
        print('margin',row,round(gap,3),flush=True)
        x=-span/2+gap
        for a,w,name in zip(arr,widths,group):
            pos=x-a[0][...,0].min()
            place(a,(pos,z,-y))
            point((pos+1.45,y-2.1,z+2.82),(1,.4,.14),132)
            point((pos-2.2,y+1,z+3.45),(.2,.53,1),350)
            x+=gap+w
    ground.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.048,.073,.105,1)
    sc.view_settings.exposure=.51
    shot('watch',2520,2160,5)


# Second carving. Each foot has a different contact patch and longitudinal profile.
def sculpt_leg(s):
    if who=='golden':
        path([(0,45,0,5.51),(0,33,0,4.2),(1,25,4,2.2),(1.7,19,2,3.2),(2,7,-2,1.72)],wood,7)
        shell([(0,4.4,9,2,3),(2,4.8,9.5,2,3),(3.8,4.24,8.88,2,3),(6,3,5.3,2,-1),(8.6,3,3,2,-1)],[D,leather,hide,leather],8)
        for a in radial(10):
            with b.at((2,0,-1),(0,a,0)):
                path([(0,20,1.4,.89),(0,15,2.75,.85),(0,9,2.67,.83),(0,5+a%7*.33,4.68,.24)],hay if a%3 else brass,4)
        for j in range(4):
            with b.at((2,10+1.64*j,0),(0,0,7*(-1)**j)):lat([(0,3.9),(.97,4)],leather,8)
        with b.at((1,25,4),(0,87,0)):
            disc(O,3,6,A);disc((0,0,3),1.66,2,bronze)
        for i in range(3):rod((-.4+i*1.53,23,4.4),(i*1.91,38,2.6),.49,A)
    elif who=='thorn':
        # cloven hooves, long reverse hock caught in roots
        path([(0,46,0,6),(1,34,5,6.2),(3,28,6,6.43),(4,14,-5,4.3),(4,6,-1,4)],D,9)
        for i in S:
            with b.at((4+i*2.86,0,3),(0,12*i,0)):
                shell([(0,2.96,7.1),(1,3.3,7.5),(5,2.81,6.11,0,-1),(9,1.61,4,-i,-3)],[black,bronze,D],9,.74)
        for i in range(5):
            a=i*1.27
            path([(4+2.8*sin(a),6,-1+3*cos(a),1.1),(4+4*sin(a),13,-6+4*cos(a),1.53),(4+4.33*sin(a+.52),18,-2+4.2*cos(a+.52),1),(2+5*sin(a+1),27,5+4*cos(a+1),1.56)],wood,6)
        crest((3,28,10),5.7,6.8,4,A,bronze)
        for i in range(7):leaf((3,31,8),(1+sin(i)*8,19-i%3*5,5+cos(i)*6),1.97,C,None,i)
    elif who=='bell':
        if s<0:
            lat([(0,4),(1,4.3),(6,4.3),(8,3.42),(29,4.1),(35,6.7),(47,7)],[bronze,D,A,wood,D,A],12)
            for i in range(4):ring(22+i*2.1,5.16,1.84,leather)
            growth((0,9,3.5),6,.84)
            for i in range(3):rod((-2+i*2,5,3.7),(-1+i*2,27,4),.32,bronze)
        else:
            shell([(0,7,10,2,3),(2,7.12,10.4,2,3),(5,7,10,2,3),(10,5.5,7,2,0),(23,5,6,1,0),(35,7,7),(45,6,6)],[D,bronze,leather,D,C,D],10,.65)
            lat([(10,7),(12,8),(15,8),(19,6),(28,5),(33,7)],[bronze,A,D,A,bronze],10)
            growth((4,14,5),8)
            for i in range(6):hoop((6,32-i*3,4),(1.3,2.4),.67,D,9,4,ang=(0,60*i,0))
    elif who=='salt':
        shell([(0,1.44,2.67),(3,2,4.6,0,2),(13,2.53,3.64,0,-.73),(28,3.2,4),(39,4,5),(46,5,5)],D,6,.63)
        for i in range(13):
            a=i*2.4;u=cos(a);v=sin(a)
            z=4.6*u+6*max(u,0)
            shard((2*v,10+i%3*3,1),(4.6*v,.25+1.2*abs(u),z),1.7,ice if i%3 else A)
        for i in range(8):
            a=i*.79
            shard((2*sin(a),9,cos(a)*3),(5*sin(a),23+i%4*4,6*cos(a)),2.87,A if i%3 else ice)
        for i in range(4):lat([(17+i*3,4.33),(18.8+i*3,4.73)],C if i%2 else D,7)
    elif who=='storm':
        if s>0:
            path([(0,44,0,6),(0,26,2,5.6),(2,8,0,4)],glass,7)
            for i in range(17):
                a=i*2.4
                lat([(0,2.64,3.66,2+5.4*sin(a),4+8*cos(a)),(6,3.6,4.75,2+4*sin(a),1+6*cos(a)),(11+i%7*4,0,0,2+6*sin(a),5*cos(a))],glass if i%4 else A,5)
            for i in range(7):shard((1,20,1),(12,23+i*3,i*2.56-8),3.57,glass)
            path([(5,27,5,.46),(1,15,6,.3),(5,17,6,.31),(2,5,11,.12)],G,4,.71)
        else:
            shell([(0,4.4,8.68,1,3),(1.5,4.82,9,1,3),(4.41,4,8,1,3),(9,3.8,4.51),(18,4,5),(29,6,6),(31,4,4),(45,5,5)],[black,A,D,A,A,brass,D],9,.74)
            for i in range(6):
                with b.at((0,5+i*3.7,2),(0,0,-4)):
                    shell([(0,4.5,4),(1,4.6,4.2),(4,4.9,4.1)],[bronze,A],9,.74,2.2)
            kite((0,27,6),4.8,8.7,2.5,A,E)
    elif who=='fjord':
        shell([(0,6,12,2,4),(1.5,6.2,12.44,2,4),(6,5,10,2,3),(12,4,6,2,-1),(30,6,6),(46,6,7)],D,8,.47)
        for i in range(6):
            with b.at((2,0,0),(0,i*60,0)):
                box((0,19,5),(4.42,23+i%3*4,2.83),wood if i%2 else A,.43,(-7,0,0))
                for h in (12,23):nail(0,h,6.8,.83,iron)
        for i in range(3):ring(12+8*i,7.34,2.4,D,10,2,0)
        for i in S:box((2+i*3,4,10),(6,4,13),A,.71,(7,0,0))
        thorn((2,7,13),(2,16,18),3,bronze)
    elif who=='silver':
        # concertina folds and a pointed turnshoe
        path([(0,46,0,4.3),(-1,24,3,3.4),(.5,5,-1,2.1)],D,6)
        shell([(0,3.4,9,1,4),(1.2,3.4,9.4,1,4),(4,3,6,1,1),(5,2.7,3,1,-1)],[ink,D,C],6,.75)
        for i in S:
            with b.at((1,0,5),(0,-90,0)):
                plate([(-5,1),(7,.7),(15,7),(0,5)],i*1.46,1.69,A,D)
        for i in range(7):
            with b.at((0,8+i*4,1),(0,0,10*(-1)**i)):
                shell([(0,3.16+i*.21,3.51+i*.25),(.5,3.62+i*.2,4+i*.27),(5,2.98+i*.25,3.3+i*.24)],[D,A],6,.76,2.64)
                for j in range(3):box((j-1.5,0,3.94+i*.28),(.22,1+j*.23,.48),ink,0,(0,0,23))
    elif who=='ochre':
        for i,(h,w,d,z) in enumerate([(2,14,22,4),(6,13,20,3),(11,12,16,2),(16,10,11,0),(22,9,9,0),(28,13,15,2),(34,11,12,1),(40,10,11,0),(45,9,11,0)]):
            box((1,h,z),(w,4 if i==0 else 6.38,d),D if i in (0,3,6) else A,.76)
        for i in range(3):
            for j in range(4):
                box((1+(i-1)*4,4+j*2.93,14-j*1.52),(3.72,2.9,3),bronze if i==0 else A,.35)
        for i in range(3):box((1,28,10+i*.69),(8-i*2,8-i*2,1),[D,C,E][i],.24,(0,0,45))
    elif who=='bone':
        # digitigrade bird leg with a rear claw
        path([(0,46,0,4.5),(1,38,5,3.7),(2,22,-6,2.6),(2,4,0,1.8)],A,8)
        for i in [-1,0,1]:
            path([(2,3,0,2),(2+i*3.4,2,5,1.9),(2+i*6,1.42,10-abs(i)*1.8,1.35),(2+i*7,.26,14-abs(i)*2,0)],[A,ash,D],7)
            orb((2+i*3.4,2,5),1.7,A,7,m=3)
        thorn((2,5,0),(2,0,-8),2,D)
        orb((2,22,-6),3.6,A,9)
        for i in range(6):
            with b.at((2,6+i*1.62,-1-i*.58),(-15,0,0)):lat([(0,2.49),(1.63,2.72)],leather if i%3 else C,8)
        for j in S:rod((2+j*1.83,22,-6),(1+j*2.67,39,4),1.06,ash,7)
        for i in range(7):leaf((0,42,4),(5*sin(i*2),23+i%3,-7+4*cos(i*2)),2.34,D,bronze,i*.3)
    elif who=='amber':
        # high heels and damascened stockings
        box((1,2,-3),(5.6,4,5),leather,.48)
        shell([(0,4,5,1,8),(1.4,4.4,6.46,1,8),(3.6,4,9,1,4),(7,3.6,6,1,0),(10,3,4),(19,4.2,5),(25,3.35,4),(33,4.72,5),(46,5.74,6)],[D,A,leather,D,D,leather,wine,D],10)
        for j in range(3):
            ring(21+j*2,4.8,.9,bronze,8)
            leaf((1,4,9),(1+(j-1)*4,7,17),2.67,A,E,1.23)
        for j in range(12):
            a=j*.54
            leaf((sin(a)*3,30,cos(a)*4),(sin(a)*6,21-j%4*2,cos(a)*6),2.06,A if j%2 else C,bronze,a)
    elif who=='blossom':
        for z in [-2,7]:box((2,1.73,z),(9.4,3.46,3.4),wood,.45)
        box((2,4,3),(10,2,17),D,.48)
        shell([(5,4.3,8,2,3),(7,4,7.3,2,3),(10,3.2,3.93,1,-1),(29,4.54,5),(46,5,6)],black,9)
        for j in S:rod((2,7.27,9),(2+j*4.2,7.51,1),.83,A)
        for j in range(6):
            with b.at((1,12+j*2.8,0),(0,0,7*(-1)**j)):
                shell([(0,3.99+j*.22,4.77+j*.17),(2.68,4.35+j*.23,4.88+j*.19)],leather if j%2 else D,9)
        for i in range(4):box((-2+i*2,19,5),(1.88,15,1.72),A,.38,(0,0,4))
        for j in range(4):rod((-3,14+j*3.46,5.8),(5,14+j*3.46,5.8),.41,bronze,5)


def joint_arm(s):
    if who=='golden':
        for i in range(3):rod((i*2-2,-3,0),(i*3-4,13,1),1.63,wood)
        with b.at(r=(0,90,0)):disc(O,3,11,A,8)
        ring(4,5,2,leather)
    if who=='thorn':
        orb(O,(5,6,5),C,9)
        for j in range(6):thorn((2,3,0),(5+4*sin(j),2+j,-8+4*cos(j)),2.6,wood)
    if who=='bell':
        lat([(-3,6),(-1,6.4),(7,5),(9,5.5)],[bronze,A,D],12)
        growth((3,0,4),6,.67)
    if who=='salt':
        for i in range(6):shard((0,-4,0),(sin(i)*6,9+i,cos(i)*6),2,ice)
    if who=='storm':
        if s>0:
            for i in range(10):shard((0,-4,0),(7*sin(i)+4,8+i,7*cos(i)),3.52,glass)
        else:
            with b.at(r=(0,90,0)):disc(O,4,10,D);disc((0,0,5),3,1,brass)
    if who=='fjord':
        for i in range(4):box((0,i*2.8-2,0),(10,2.74,10),wood if i%2 else D,.47,(0,i*12,0))
    if who=='silver':
        for j in range(4):kite((0,2*j,3+j*.34),5+j,4,1.64,A,ink)
    if who=='ochre':
        box(O,(12,13,13),A,1.12)
        for j in range(3):box((6+j,0,0),(2,11-3*j,11-3*j),D if j%2 else bronze,.28)
    if who=='bone':
        orb(O,4.32,ash,9)
        for j in range(5):leaf((0,6,0),(sin(j)*6,-9,-10-j*1.6),3,D,bronze,j)
    if who=='amber':
        shell([(-4,4,4),(0,6,6),(6,7.6,7),(11,4,4)],wine,10)
        for a in radial(9):
            with b.at(r=(0,a,0)):rod((0,0,6),(0,8,7),.49,A)
    if who=='blossom':
        for j in range(5):
            with b.at((0,j*2,0),(0,0,8)):lat([(0,5),(1.84,5.3)],C if j%2 else D,8)
def bracer(s):
    if who=='golden':
        for i in range(6):
            a=i*pi/3
            rod((3*cos(a),0,3*sin(a)),(4.14*cos(a+.2),16,4.14*sin(a+.2)),1.14,wood if i%2 else bronze,6)
        for j in [1,4,12]:ring(j,4.75,2.28,leather if j!=4 else A,9)
        for j in range(4):thorn((4,11,j-2),(7,1-j*1.5,j*1.8-3),1.63,hay)
    if who=='thorn':
        shell([(0,4.5,4.36),(3,5.7,5.72),(9,6.73,6.83),(15,5.22,5.53)],[D,A,A],11)
        for i in range(7):
            a=i*.92
            path([(3*sin(a),0,4*cos(a),1),(6*sin(a),6,6*cos(a),1.38),(7*sin(a+.36),12,7*cos(a+.36),1.22),(10*sin(a+.55),20+i%4,10*cos(a+.55),0)],wood)
        for i in range(4):leaf((3,14,5),(7,-i*2,i*3-2),2.2,moss,None,i)
    if who=='bell':
        lat([(0,7),(1,7.7),(2,7.77),(4,6.37),(9,5.27),(13,4.92),(14,5.23)],[D,bronze,A,A,A,D],13)
        if s>0:growth((3,3,6),9,.71)
    if who=='salt':
        for i in range(12):
            a=i*.527
            shard((2.11*sin(a),1,2*cos(a)),(6*sin(a),12+i%5*2.62,6*cos(a)),2.27,A if i%3 else ice)
        for j in range(4):ring(j*1.56,4.11,.84,C,8)
    if who=='storm':
        if s>0:
            for i in range(10):shard((5*sin(i),-4,4*cos(i)),(9*sin(i+.4),11+i,8*cos(i+.4)),4.23,glass)
            path([(5,0,6,.36),(2,10,8,.46),(6,9,7,.42),(5,16,7,.21)],G,5,.93)
        else:
            lat([(0,4.45),(1,5),(4,4),(13,6),(15,7),(17,6)],[E,A,D,A,bronze],10)
            for i in radial(7):
                with b.at(r=(0,i,0)):rod((0,2,4),(0,14,6.43),.63,brass)
    if who=='fjord':
        for i in range(8):
            with b.at(r=(0,45*i,0)):box((0,6,5),(4.14,16+i%4,2.6),A if i%3 else wood,.41,(5,0,0))
        for y in [1,12]:ring(y,7,1.86,D)
    if who=='silver':
        for j in range(5):
            with b.at((0,j*3,0),(0,18*j,0)):lat([(0,4),(3,6),(4,4)],[A,ink],5,phase=20)
        for i in range(5):kite((2,i*2.41,5),3.44,4.37,1.29,A,D)
    if who=='ochre':
        for j in range(4):
            box((0,j*4,0),(14-j,4,13-j),D if j==1 else A,.46)
            for k in S:box((k*6,j*4,0),(2.4,2.13,6),bronze,.35)
    if who=='bone':
        for j in S:
            path([(j*2,0,2,1.78),(j*3,5,3,1.24),(j*3.5,12,1,1.44),(j*2,16,1,2.31)],A,8)
        for j in range(5):
            with b.at((0,1+j*2.4,0),(0,0,12*(-1)**j)):lat([(0,4.3),(1,4.63),(2,4.71)],C if j%2 else vellum,9)
    if who=='amber':
        lat([(0,4.2),(2,3.97),(10,4.71),(14,5.28)],A,10)
        for j in range(11):
            a=j*.58
            leaf((3.54*sin(a),1,3.54*cos(a)),(7*sin(a),13+j%4*2,7*cos(a)),2.64,A if j%2 else C,E,a)
    if who=='blossom':
        for j in range(5):
            shell([(-1+j*3,5.34,5),(j*3,5.42,5.19),(3+j*3,4.73,4.48)],[bronze,A],8,.74,1.6)
            for k in S:nail(k*2,j*3+1,4.78,.6,leather)
def outer(s):
    if who=='golden':
        for i in range(6):
            sheaf((-3,5,i-3),(8+i,-16-i%3*4,i*2.44-9),2.3,i)
    if who=='thorn':
        shell([(-4,9,9),(-1,9.2,9.44),(5,7,8),(8,3,3)],A,9)
        if s<0:thorn((4,4,0),(16,10,0),4.8,wood)
    if who=='salt':
        for j in range(4):shard((0,-6,0),(2+j*2,5+j*2,5),3.6,ice)
    if who=='bell':
        lat([(-5,9),(-4,10),(-2,9.5),(3,7.4),(6,5.6)],[bronze,A,A,A],14)
    if who=='storm' and s<0:
        for j in range(3):
            shell([(j*3-6,9-j,9-j),(j*3-5,9-j,9-j),(j*3,7-j,7-j)],[bronze,A],10,.87,1)
    if who=='silver':
        for j in range(5):
            with b.at((j,4-j*2,0),(0,90,21)):
                kite(O,9-j*.48,9,2.1,A,ink)
    if who=='amber' and s<0:
        for i in range(8):leaf((-4,6,1),(11,-5,i*2-7),3,A,E,i*.7)
    if who=='blossom':
        for j in range(5):rod((-5,4,-6+j*3),(8,5,-6+j*3),1.65,D)
def hand(s):
    # Radius, reach, digit count and material reflect what survived.
    r,l,n,c,kn={
      'golden':(.96,1.5,4,wood,A),'thorn':(1.22,1.2,4,wood,moss),'bell':(1.18,1,3,A,bronze),
      'salt':(.99,1.4,5,ice,A),'storm':((1.54 if s>0 else 1),1.23,4,glass if s>0 else D,brass),
      'fjord':(1.25,.8,4,wood,iron),'silver':(.97,1.32,4,A,ink),'ochre':(1.18,1,3,A,bronze),
      'bone':(1,1.66,4,A,D),'amber':(1,1.13,5,leather,A),'blossom':(1.11,1,4,D,A)
    }[who]
    with b.at((2*F,fy,grip[2]),k=F*r):
        close=s<0 or who=='fjord'
        if who=='ochre':box(O,(8.5,7.6,10.5),c,1.29)
        elif who=='fjord':orb(O,(4,3.66,4.78),leather,9,m=4)
        elif who=='salt':
            for i in range(6):shard((1,6,0),(3*cos(i),-6,6*sin(i)),2.68,A)
        elif who=='bone':
            for j in range(4):rod((0,5,0),(2,-3,j*2.36-3.5),1.33,A)
        else:orb(O,(4.76,5.27,5.83),c,9,m=5)
        if who=='blossom' and s>0:
            # open hand holding a river stone
            orb((-4,0,6),(4.5,4.3,4.14),stone,9,m=5)
            for j in range(4):
                path([(0,-2,j*2-2,1.57),(-4,-4,j*2,1.46),(-8,-3,5+j*1.73,1.18),(-8,1,7+j*1.23,.81)],D)
        else:
            for j in range(n):
                z=(j-(n-1)*.5)*10/n
                m=(1-.115*abs(j-1.6))*l
                if s>0 and j==n-1 and who in ('golden','bell','thorn'):m*=.52
                v=5.3/n
                if close:q=[(3,-1,z,v*1.28),(2,-4.4,z,v*1.1),(-2.81,-4.26,z,v),(-4.57,-.44,z,v*.83)]
                elif who in ('bone','thorn','storm','salt'):
                    q=[(2,-1,z,v*1.3),(3,-6*m,z*1.1,v),(1,-9*m,z*1.32,v*.81),(-3-j*.53,-11*m,z*1.54,0)]
                elif who=='ochre':
                    for i in range(2):box((2-i*2,-5-i*3,z),(6-i,5,3.47),A,.48)
                    continue
                else:q=[(2,-1,z,v*1.26),(3,-6*m,z,v*1.19),(.65,-9*m,z*1.12,v),(-2,-10*m,z,v*.49)]
                path(q,[c,kn if who in ('bell','silver','golden','blossom') else c,c],7 if who not in ('silver','salt') else 4)
                gem((3.52,-2.81,z),v*1.09,kn)
                if who in ('amber','blossom','silver','golden'):rod((4,2,z*.6),(4.4,-2.69,z),.61,kn)
        path([(0,3,3,2.18),(-4,2,5,2.21),(-5,-1,4,1.92),(-5,-3,1,1.04)],c,7)
        if who=='bell':growth((1,2,5),5,.71)
        if who=='storm' and s>0:
            for i in range(7):shard((0,1,0),(8,6+i,sin(i)*8),3.1,glass)
        if who=='thorn':
            for j in range(5):leaf((3,2,2),(7,-6,2*j-4),1.5,moss,None,j)
        if who=='amber' and s>0:ring(4,5.4,2,E)


def foundation():
    if who=='golden':
        shell([(43,9,8),(48,9.36,8),(60,7,6),(74,13.4,9),(79,13,8)],leather,9)
        for i in range(4):
            with b.at((0,47+i*1.2,0),(0,0,-6)):lat([(0,10),(1,10.34)],hay if i%2 else leather,10)
    if who=='thorn':
        shell([(41,14,9),(50,8.43,8),(63,11,9),(71,14,10),(78,12,9)],[D,A,A,D],11,.76,3)
        for i in range(3):
            with b.at((0,50+i*4,0),(0,0,-9)):shell([(0,12+i,9),(1,12.5+i,9.4),(5,10+i,8)],[bronze,A],10,.87,3)
    if who=='bell':
        lat([(34,11),(37,12.3),(40,10),(46,9)],[D,C,D],13)
        for i in range(7):gem((8*sin(i),39,7*cos(i)),2.8,bronze)
    if who=='salt':
        shell([(43,13,8),(55,8,7),(71,9,9),(80,13,9)],C,7)
        for j in range(7):
            shard((sin(j)*8,57,7),(sin(j)*12,34,12),3.15,ice)
    if who=='storm':
        for j in range(5):
            with b.at((0,47+j*5.3,0),(0,0,8-j)):
                shell([(0,10+j,8+j*.5),(.53,10.5+j,8.5+j*.5),(6,10+j,8+j*.5)],[brass,A],11,.68,3)
        for i in range(5):shard((3,54,3),(12,29+3*i,7-i*4),3.9,glass)
    if who=='fjord':
        for i in range(3):box((0,37+i*3,0),(21+i,3.37,16),D if i%2 else wood,.54)
    if who=='silver':
        for i in range(4):shell([(41+i*3,12,8),(45+i*3,10,7.6)],[C],6,.81,4)
    if who=='ochre':
        box((0,38,0),(20,7,14),D,1.32)
        for i in range(5):box(((i-2)*3.7,39,7),(3.31,6,3),bronze,.5)
    if who=='bone':
        for s in S:
            path([(s*3,47,6,1.74),(s*11,50,6,2.72),(s*13,59,0,3.3),(s*7,60,-8,2.1),(0,55,-7,2.8)],A,9)
    if who=='amber':
        shell([(41,13,8),(53,8,6),(64,10,8),(71,14,9),(80,12,9)],[wine,D,A,D],13)
        for i in range(5):gem((0,51+i*4,8+i*.5),1.15,bronze)
        for i in range(3):
            with b.at((0,46+i*2,0),(0,0,-16)):lat([(0,11.53),(1.65,11.86)],leather if i%2 else A,10)
    if who=='blossom':
        for i in range(3):
            shell([(41+i*3,12.1,9.46),(44+i*3,12,9.6)],D if i%2 else C,10,.84)
        for s in S:
            with b.at((8*s,44,7),(0,39*s,9*s)):
                for j in range(5):
                    box((0,-j*3,1+j*.89),(14,3.45,2),A if j%2 else D,.39)
                    for x in [-5,-2,2,5]:nail(x,-j*3,2.11+j*.89,.46,leather)
def drape(rows,palette,n=16,tear=5,trim=None):
    # A single pleated sheet with weighted bottom folds. Coordinates in walking space.
    prev=None
    for j,(x,y,z,w,sag) in enumerate(rows):
        t=j/(len(rows)-1)
        curr=[]
        for i in range(n*2+1):
            u=i/n-1;a=u*1.5
            rip=tear*(.54*sin(i*2.56)+.36*cos(i*4.42)+.64*sin(a*3))*(t**4)
            curr.append([x+u*w+1.11*sin(4*t+3*u),y+rip+sag*(u*u-.41),z+u*u*w*.28+(.77+1.42*t)*(-1)**i+sin(t*5+u*8)*1.24])
        if j:
            for i in range(2*n):
                c=palette[i//2%len(palette)]
                if j==len(rows)-2 and trim:c=trim
                f=[[prev[i],prev[i+1],curr[i]],[prev[i+1],curr[i+1],curr[i]]]
                tri(f+[r[::-1] for r in f],c)
        prev=curr
def garments():
    # wind and gravity through the silhouette
    if who=='golden':
        drape([(0,81,-9,14,1),(2,69,-13,17,1),(3,50,-16,18,0),(6,24,-23,21,-1),(8,8,-28,24,-1)],[hay,bronze,hay,brass,wood],22,5)
        drape([(-1,52,9,9,1),(-1,42,11,10,1),(-4,26,14,11,0),(-6,16,15,12,3)],[leather,hide,leather],9,6)
        for i in range(13):thorn((-11+i*2,63,-14),(-12+i*2.6,10+i%4*5,-27),1.32,hay,4)
    if who=='thorn':
        drape([(-1,78,-8,14,-2),(1,61,-16,16,0),(0,39,-20,19,2),(-4,23,-23,22,1),(-7,13,-25,23,0),(-8,9,-26,24,1)],[C,'485831',D,'485831'],18,6,leather)
        drape([(3,56,9,9,-2),(3,45,12,10,1),(7,26,14,10,-4),(8,14,16,10,-5)],['485831',C],10,7)
        for i in range(9):
            x=-13+i*3.1
            path([(x,78,-8,.89),(x*1.3,64,-14,1.47),(x*1.45,42,-18,1),(x-4,26,-24,.36)],wood)
            for j in range(3):leaf((x,56-j*12,-18-j*3),(x-4,46-j*14,-21-j*3),2.54,moss)
    if who=='bell':
        drape([(-2,56,-12,20,0),(-4,37,-16,23,-5),(-6,28,-18,24,-3),(-11,12,-19,25,1)],[D,C,D],12,9)
        for i in range(8):
            with b.at(r=(0,27*i-80,0)):
                thorn((0,49,16),(0,24-i%4*4,18),2.34,C)
    if who=='salt':
        for j in [-1,1]:
            drape([(0,82,-6,9,0),(j*5,62,-10,10,0),(j*8,42,-14,12,0),(j*11,21,-15,14,3),(j*12,13,-16,14,2),(j*13,8,-18,15,1)],[C,A,C,C],17,4,E)
        drape([(0,66,9,8,0),(-1,51,10,9,1),(0,28,13,11,4),(2,9,15,13,6)],[C,A,C],12,4)
    if who=='storm':
        drape([(-7,78,-8,10,0),(-8,64,-13,13,1),(-11,47,-17,13,2),(-14,30,-21,16,1),(-15,21,-24,17,2),(-18,13,-25,18,5)],[C,D,C],16,8,bronze)
        drape([(-5,54,9,7,0),(-6,42,11,8,1),(-6,28,12,9,1),(-10,17,13,9,-1)],[C,D,C],10,7)
    if who=='fjord':
        drape([(0,73,-17,21,0),(3,54,-21,24,2),(8,43,-23,26,-1),(12,25,-26,28,1),(14,16,-28,30,4)],[C,wine,C],18,8)
        for j in S:
            with flip(j):
                for i in range(3):
                    path([(21,80-i*4,7,1.63),(19,69-i*4,15,1.43),(13,65-i*4,18,1.3),(6,64-i*4,15,.52)],bronze,7)
    if who=='silver':
        drape([(0,74,-7,9,0),(4,59,-13,11,2),(11,39,-20,13,-1),(18,30,-25,16,1),(20,25,-28,16,1)],[C,D,C],12,5,A)
        for j in range(6):
            with b.at((-10+j*4,42,8),(0,j*9-28,4)):
                kite((0,-11,0),3.42,12,1.87,A,ink)
    if who=='ochre':
        drape([(0,71,-18,17,2),(2,51,-28,20,3),(3,31,-36,20,5),(4,19,-38,21,3),(4,14,-39,21,4)],[D,leather,bronze],13,6)
        for s in S:
            with flip(s):
                for j in range(5):box((17+j,42-j*2.6,1),(6,3,17),D if j%2 else A,.44,(0,0,11))
    if who=='bone':
        drape([(0,80,-11,10,0),(2,66,-14,12,0),(0,49,-16,15,2),(2,36,-19,16,0),(9,19,-25,19,-2),(14,13,-28,21,3)],['82725d',C,C,leather],18,9)
        drape([(0,58,9,8,-2),(-3,40,13,8,0),(-4,22,15,10,-1),(-7,11,17,9,4)],[C,vellum,C],13,6)
        for j in range(13):leaf((-9+1.5*j,78,-9),(j*2-12,57-j%4*4,-17),3.1,D,bronze,j*.23)
    if who=='amber':
        drape([(4,77,-7,11,2),(9,62,-11,16,0),(14,39,-18,19,2),(19,21,-26,20,1),(20,17,-28,21,0),(22,12,-30,23,4)],[wine,A,wine],15,6,leather)
        for i in range(15):leaf((13+i*1.44,43,-17),(24+i*1.41,32-i%4*6,-18-i%3*3),3.31,C if i%3==1 else A,bronze,i)
    if who=='blossom':
        drape([(0,76,-7,14,0),(-1,62,-14,17,3),(-3,48,-17,19,2),(-4,30,-20,21,0),(-6,20,-25,23,0),(-7,13,-27,24,-1)],[hay,brass,hay,wood],24,6)
        drape([(0,47,9,7,0),(0,37,11,8,1),(0,27,13,10,1),(0,16,14,11,4)],[C,D],12,1)


# rest length to pelvis, spread, stride, stoop, shoulder slope, head scale and sinking,
# shoulder span, free hand length correction, free hand gesture
fits={
 'golden':(50,3,7,13,-4,.8,-5,1.03,-8,(-13,9,10)),
 'thorn':(39,5,5,12,3,.91,-6,1.17,-8,(-8,-28,12)),
 'bell':(32,4,-4,6,4,.77,-2,1,-3,(-13,35,16)),
 'salt':(48,-1,-4,3,-3,.75,-3,.93,2,(-18,-13,18)),
 'storm':(44,5,-4,2,5,.82,-4,1.04,-9,(-15,-15,21)),
 'fjord':(36,6,7,8,0,.8,-2,1,0,(0,0,0)),
 'silver':(52,4,7,6,2,.75,-4,.96,0,(10,-28,11)),
 'ochre':(31,6,-3,2,-1,.87,-1,1.09,-2,(-4,-5,5)),
 'bone':(60,2,7,17,-5,.82,-6,1,-5,(-7,4,16)),
 'amber':(49,1,-6,1,4,.84,-3,1.06,2,(-12,18,14)),
 'blossom':(40,2,3,5,-3,.94,-5,1,-1,(-32,-35,11))}
def personality():
    global b
    if who=='high':
        for tag,(obj,p) in parts.items():
            if tag.startswith('leg'):
                for d in obj.k['s']:
                    if d['p'][...,1].min()<0:d['p'][...,1]-=d['p'][...,1].min()
    if who in fits:
        h0,spread,stride,lean,low,hs,drop,xscale,extra,gesture=fits[who]
        for tag,(obj,p) in parts.items():
            s=1 if tag.endswith('l') else -1
            pivot=p.copy()
            if tag=='body':p[1]=h0
            if tag.startswith('leg'):p[1]=h0-1
            if tag=='head':
                p[1]+=drop;p[2]+=lean+(4 if who in ('bone','bell','golden','thorn') else 1.8)
            if tag.startswith('arm'):
                p[0]*=xscale
                p[1]+=low*s if s>0 else (-low*.33 if who!='fjord' else 0)
                p[2]=lean*.75
            for k in [obj.k,obj.farv]:
                for i,d in enumerate(k.get('s',[])):
                    v=d['p'];x,y,z=v.transpose(2,0,1)
                    if tag=='head':
                        v[:]=(v-pivot)*hs+p
                    if tag.startswith('leg'):
                        f=np.clip((hip-y)/(hip-7),0,1)
                        y*=h0/hip
                        x+=s*f*spread;z+=s*f*stride
                        if who=='bone':z+=f*6
                    if tag=='body':
                        top=np.clip((y-hip)/(J-hip),0,1)
                        lower=np.clip(1-y/hip,0,1)
                        y+=np.minimum(np.clip(y/hip,0,1),1-top)*(h0-hip)
                        y+=low*np.clip(x/X,-1,1)*top
                        z+=lean*top
                        x*=1+(xscale-1)*top
                        if who=='bell':x*=1+.13*(1-top)
                        if who=='silver':x*=.94
                        if who in ('bone','golden','salt'):
                            x*=1-.17*np.exp(-((y-58)/12)**2)
                        if who=='amber':x+=2.3*top
                        if who=='bone':z-=2*np.sin(top*pi)
                        if who=='ochre':z+=np.clip((-z-13)*.35,0,8)*lower
                        if who in ('golden','salt','storm','bone','amber','blossom','thorn','ochre','fjord','bell'):
                            m=6+.34*np.maximum(-z-7,0)+.065*np.abs(x)
                            y+=np.maximum(m-y,0)*.88
                    if tag.startswith('arm'):
                        flex=rot(*gesture) if s>0 else np.eye(3)
                        if s>0:y+=extra*np.clip((H-y)/(H-fy),0,1)
                        v[:]=(v-pivot)@flex.T+p
                        if s>0:d['n']=d['n']@flex.T
        # re-evaluate flat normals after changes of stance
    for tag,(obj,p) in parts.items():
        for k in (obj.k,obj.farv):
            for i,d in enumerate(k.get('s',[])):
                v=d['p']
                if who in fits:
                    a=norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]))
                    d['n']=np.repeat(a[:,None],3,1)
                if d['u2'][0,0,1]>0:continue
                x,y,z=v.transpose(2,0,1)
                isweapon=tag=='arm_r' and k is obj.k and obj.start<=i<obj.end
                T=d['c'][...,:3]
                # Old dye, iron oxidation and road dust. Restrict polished colours to the upper third.
                if isweapon:continue
                tint=np.array(dict(golden=[.96,.82,.66],thorn=[.74,.79,.72],bell=[.69,.8,.79],salt=[.91,.96,1],
                    high=[.79,.94,1],storm=[.83,.81,.9],fjord=[.85,.77,.7],silver=[.94,.95,.86],violet=[.86,.73,.86],
                    ochre=[.87,.73,.57],copper=[.89,.9,.81],bone=[.95,.86,.71],amber=[.96,.73,.59],blossom=[.86,.73,.73])[who])
                level=np.clip((y-5)/85,0,1)
                if who=='copper':level=.62+0*level
                if tag=='head':level=1+0*level
                lum=T@[.27,.57,.16]
                desat=(.19+.31*(1-level))[...,None]
                T[:]=((1-desat)*T+lum[...,None]*desat)*tint
                dust=(np.sin(.71*x+.36*z+.71*y)*np.cos(.22*y+.66*x)+1)*.5
                time=(.17 if tag=='head' else .41 if who not in ('high','salt') else .33)
                T[:]*=(.96-time*(1-level*.92)-.13*dust)[...,None]
                T[:]+=np.array([.031,.02,.016])*(dust*(1-level)**2)[...,None]
                np.minimum(T,.748,out=T)
    if who in fits or who=='violet':
        obj,_=parts['body' if who=='violet' else 'arm_r']
        start=sum(len(q['p']) for q in obj.k['s'][:obj.start])
        end=sum(len(q['p']) for q in obj.k['s'][:obj.end])
        cuts[who]=[start,end]
cuts={}
def silhouettes():
    rows=[]
    for row in (names[:7],names[7:]):
        r=[]
        for name in row:
            tag=(name,'body' if name=='violet' else 'arm_r','mesh')
            if name in cuts:
                aa=raw[tag];a,e=cuts[name];raw[tag]=tuple(np.concatenate((t[:a],t[e:])) for t in aa)
            r.append(tile(assembly(name,'rest',-47 if name in beasts else -5 if name in air else -12),288,40,True)[0])
            if name in cuts:raw[tag]=aa
        rows.insert(0,r)
    sheet('unarmed',rows)


def relics():
    global b
    b,_=parts['body']
    if who=='salt':
        for i in range(21):
            x=rng.uniform(-11,11)
            y=rng.uniform(15,44)
            a=(x,y,11+.25*abs(x))
            shard(a,(x*1.17,y+7,15+.21*abs(x)),1.18,ice)
        for s in S:
            with flip(s):
                braid((s*10,77,9),(2*s,55,11),.66,D,E)
                for j in range(5):
                    with b.at((s*(j+1)*2,63+j*2,10),(0,0,-9*j)):
                        kite(O,1.76,9+j,1.78,ice,D)
                for i in range(7):
                    x=2+i*1.76
                    path([(x,78-i,8,.41),(x*.83,68-i*1.34,12,.43),(x*1.04,54-i*2.1,13,.35)],E,5)
                    gem((x*1.04,54-i*2.1,13),(.92,2.17,.64),ice)
            b,_=parts['arm_'+lr(s)]
            with flip(s),b.at((X,H,0)):
                drape([(0,4,0,5,0),(2,-5,-6,6,-2),(5,-15,-8,7,0),(5,-25,-12,6,1)],[C,A],8,5)
            b,_=parts['body']
        b,_=parts['head']
        with b.at((0,J,2)):
            for i in range(9):
                x=i-4
                path([(x,5,8,.37),(x*1.23,0,9,.35),(x*1.5,-9-i%4,10,.28)],A,4)
                shard((x*1.5,-8-i%4,10),(x*1.7,-16-i%4,11),.81,ice)
    if who=='storm':
        # thunderhead, hanging shards caught in the remains of court dress
        for i in range(26):
            y=rng.uniform(27,76);x=rng.uniform(2,12)
            shard((x-2,y,2),(x+1,y+10,11+i%4),2.7,glass)
        for i in range(5):
            with b.at((0,0,0),(0,-i*5,0)):
                path([(-13,77-i*1.4,7,.68),(-11,72-i*2.45,12,.58),(-5,70-i*3,14,.52),(1,71-i*2.12,13,.37)],bronze,6)
        for i in range(3):
            with b.at((-8-i*1.72,58,10),(0,0,-8)):
                for j in range(8+i):
                    hoop((0,-j*2.77,1),(1.36,2.23),.48,brass if i!=1 else D,7,4,ang=(0,53*(j%2),0))
                kite((0,-27-i*2.42,1),2,5,1.44,glass,E)
        b,_=parts['arm_r']
        with b.at((-X,H,0)):
            drape([(0,6,-2,7,0),(-3,-8,-9,9,0),(-6,-23,-11,8,2),(-10,-40,-14,8,3)],[C,D,C],9,6)
            for i in range(7):
                with b.at(r=(0,i*50,0)):
                    rod((0,2,6),(0,11+i%3,9),.72,brass)
                    gem((0,11+i%3,9),1.27,bronze)
        b,_=parts['leg_l']
        for j in range(6):
            path([(7+j,9,4,.11),(7+j,16,6,.41),(9+j,15,6,.33),(8+j,22,4,.16)],E,4)
    if who=='fjord':
        b,_=parts['arm_r']
        with b.at((0,fy,21)):
            for j in range(5):
                with b.at((0,0,21+j*5),(90,0,0)):ring(0,14.6,1.37,bronze if j%3 else iron,13)
            for s in S:
                with flip(s):
                    for j in range(3):
                        path([(8,5,25+j*7,1.13),(14,-3,25+j*7,1.26),(3,-14,25+j*7,1.63)],wood,6)
                        gem((14,0,25+j*7),1.51,bronze)
            for j in range(7):thorn((0,5+j*3,40),(0,11+j*4,27),4,A)
        b,_=parts['head']
        with b.at((0,J,2)):
            for s in S:
                for i in range(5):
                    path([(s*(1+i),9,7,.89),(s*(1+i),1,8,1),(s*(2+i),-6-i,10,0)],bronze)
    if who=='silver':
        for i in range(10):
            x=i*2.2-10
            with b.at((x,71,-8),(0,180,15-x*2.6)):
                # fanned bark folios, their lower ends folded over the windward side
                h=23+i%4*4
                plate([(-2,3),(2,4),(4,-h+6),(1,-h),(-3,-h+2)],2,.77,A,ink)
                for j in range(9):
                    box((0,-4-j*1.83,2.39),(1.3+sin(j*.4+i)*.86,.45,.26),ink,0,(0,0,j%4*9))
        for s in S:
            b,_=parts['arm_'+lr(s)]
            with flip(s),b.at((X,H,0)):
                for i in range(5):
                    with b.at((1,3,-3+i*1.8),(0,0,-22+i*6)):
                        plate([(-5,-2),(1,6),(14+i,8), (11,-5)],0,1.3,A,ink)
                        for j in range(5):box((3+j,1,.74),(.31,1+j*.61,.25),ink,0,(0,0,j*7))
    if who=='ochre':
        for i in range(11):
            for s in S:
                box((s*8,43.26+i*4.3,-35+i*1.49),(2.38,4.26,3.22),D if i%4 else bronze,.43)
        b,_=parts['arm_l']
        for j in range(6):
            with b.at((X+10,fy+9+j*3.51,11),(0,33,0)):
                box((0,0,0),(11,2.41,3),D,.41)
                gem((0,0,1.66),1.3,bronze)
    if who=='bone':
        for j in range(10):
            with b.at((0,48+j*3.44,-16),(0,0,4*sin(j))):
                box((0,0,0),(6,3.44,6),A,.8)
                for s in S:
                    thorn((s*1.5,0,0),(s*6,2,-3),1.64,ash)
                thorn((0,0,-2),(0,1,-9),1.43,A)
        braid((0,45,-15),(0,80,-14),1.32,bronze,A)
    if who=='blossom':
        for j in range(3):
            for x in (-3,0,3):
                leaf((x,75,-10),(x*2+j-3,51-j*3,-23),2.6,hay,bronze,0)


def mends():
    global b
    b,_=parts['body']
    if who=='golden':
        # the porter’s yoke, with straw protruding beyond the leather binding
        path([(-18,76,-2,2.72),(-7,80,-4,3.23),(7,80,-4,2.9),(18,76,-2,2.34)],wood,8)
        for s in S:
            with flip(s):
                for j in range(5):
                    sheaf((5,77,3-j*2),(19+j,71-j,10-3*j),2.54,j)
    if who=='thorn':
        for i in range(9):
            x=i*3-14
            with b.at((x,74,-10),(0,178,0)):
                path([(0,1,0,1.61),(2,-9,3,1.28),(-1,-14,5,1.18),(-3,-22,7,.67)],wood)
                for j in range(3):leaf((-1,-10-j*3,5),(2,-20-j*5,8),1.76,moss,None,i*.23)
    if who=='bell':
        for i in range(3):
            with b.at((-9,53+i*12,13)):growth(O,5,.81)
    if who=='salt':
        for i in range(7):
            x=i*2-6
            shard((x,61,11),(x*1.4,39-i%3*4,15),1.6,D)
            for j in range(4):gem((x*1.14,57-j*3,13.43),(.64,1.44,.61),ice)
    if who=='storm':
        b,_=parts['head']
        with b.at((0,J+11,2)):
            for j in range(5):
                with b.at(r=(0,j*72,0)):path([(0,0,6,.69),(0,7,8,.78),(0,13,9,.15)],bronze,6)
    if who=='fjord':
        for s in S:
            b,_=parts['arm_'+lr(s)]
            with flip(s),b.at((X+2*F,fy,grip[2]),k=F):
                for i in range(4):
                    with b.at((4.4,0,(i-1.5)*3)):
                        box((0,-1,0),(5,8,2.91),wood,.61,(0,0,8))
                        nail(2.4,1,0,.72,bronze)
                        box((-1.6,-5,0),(5,3.47,2.75),A,.62)
                rod((6,1,-6),(6,1,6),1.27,iron)
    if who=='ochre':
        for s in S:
            b,_=parts['arm_'+lr(s)]
            with flip(s),b.at((X+2*F,fy,grip[2]),k=F):
                for j in range(3):box((5.1,-1,(j-1)*4),(3,8,3.35),A,.52)
                box((5.6,2.61,0),(2.79,3,12),bronze,.56)
    if who=='silver':
        for s in S:
            with flip(s):
                for j in range(4):
                    with b.at((6+j*1.31,73-j*4,8),(0,j*9,-23)):kite(O,4.8,6.75,1.72,A,ink)
    if who=='amber':
        for s in S:
            with flip(s):
                for i in range(13):
                    a=i*.51
                    leaf((6,79,3*sin(a)),(19+3*cos(a),77+7*cos(a),10*sin(a)),4.67,[wine,A,C][i%3],bronze,a)
        for j in range(13):
            a=j*.5
            path([(5*sin(a),78,6*cos(a),1.1),(8*sin(a),81,8*cos(a),1.64),(11*sin(a),84,11*cos(a),.87)],C,5)
    if who=='bone':
        for s in S:
            with flip(s):
                for i in range(6):leaf((4,81,0),(17+i,69-i%3*4,9-i*3),3.24,D,bronze,i)
    if who=='blossom':
        for i in range(10):
            x=i*3-13
            path([(x,76,-3,.6),(x*.88,78,-7,1.32),(x*1.24,61,-15,.68),(x*1.49,31,-23,.24)],hay)


def hems():
    global b
    b,_=parts['body']
    col={'golden':hay,'blossom':hay,'amber':wine,'ochre':leather}.get(who,C)
    sweep={'golden':6,'salt':12,'storm':-16,'amber':20,'silver':17,'fjord':13,'bone':11}.get(who,-6)
    with lo():
        for i in range(7):
            x=(i-3)*3.67
            end=(26 if who=='silver' else 19 if heavy else 10)+3*sin(i*2)
            path([(x*W,H,-6*W,3.6*W,2.5),(x*W*1.47+sweep,end,-22*W,3.7*W,1.2)],col,4)
        if who in ('golden','salt','bone','storm','blossom'):
            for i in range(4):
                x=i*4-6
                path([(x,hip,9,3,1.78),(x-3,18+i%2*3,15,3.3,1.5)],leather if who=='golden' else C,4)
    if who in ('storm','silver','golden','salt','bone','ochre'):
        for s in S:
            b,_=parts['arm_'+lr(s)]
            with lo(),flip(s),b.at((X,H,0),k=F):
                if who=='storm' and s>0:
                    path([(0,2,0,9),(7,-23,0,10),(3,-42,5,6.4),(0,-58,8,0)],glass,6)
                if who=='silver':thorn((0,0,0),(20,14,0),10,A,5)
                if who=='golden':thorn((0,3,0),(13,-16,5),10,hay,5)
                if who=='salt':shard((0,0,0),(8,18 if s>0 else 9,0),6,A)
                if who=='bone':thorn((0,3,0),(10,-9,0),6.4,A,5)
                if who=='ochre':box((2,-17,3),(14,16,13),A)

# next

def pose(name,mode='rest',u=1):
    j={k:np.array(v) for k,v in joints[name].items()}
    data={k:(v,np.eye(3)) for k,v in j.items()}
    if mode=='rest':return data
    if mode=='guard':
        if name in air:return data
        if name in beasts:
            data['head']=(j['head'],rot(6,11,0))
            return data
        data['arm_l']=(j['arm_l'],rot(-9,0,6))
        data['arm_r']=(j['arm_r'],rot(-10,0,-8))
        if name=='fjord':data['arm_r']=(j['arm_r'],rot(-12));data['arm_l']=(j['arm_l'],rot(-12))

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
                arc=20 if name not in ['thorn','blossom'] else 14
                strike={'golden':-42,'bell':-44}.get(name,-27)
                D=A@R(*([(-168,0,s*12),(strike,10,s*10),(-29,s*5,s*14),(-14,-s*arc,s*10)] if hit else [(-38,0,s*18),(-23,0,s*16),(8,0,s*21),(-31,s*15,s*21)])[m])
                if stroke:D=A@rot(-168+(168+strike)*u,10*u,s*(12-2*u)) if hit else A@rot(-38+15*u,0,s*(18-2*u))

                if name=='fjord':D=A@rot(-131+109*u if stroke else [-131,-22,-17,-26][m]*u)
            elif key=='head':D=A@R([8,-14,-8,0][m],[6,0,-12,0][m])
            elif key=='tail':D=A@R(0,[14,-7,12,0][m])
            data[key]=(q,D)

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
def motion(name):
    from mathutils.bvhtree import BVHTree
    worst={}
    seq=[(m,1) for m in ('rest','guard','wind','blow','sweep','stagger')]
    seq+=[('stroke',u) for u in np.linspace(0,1,12)] if name not in air+beasts else []
    for m,u in seq:
        D=pose(name,m,u)
        v={k:raw[name,k,'mesh'][0]@R.T+x for k,(x,R) in D.items()}
        def tree(a):return BVHTree.FromPolygons(a.reshape(-1,3).tolist(),np.arange(a.size//3).reshape(-1,3).tolist(),all_triangles=True)
        trees={k:tree(a) for k,a in v.items()}
        for k,a in v.items():
            if a[...,1].min()<-.005:worst['floor '+k]=min(worst.get('floor '+k,(0,'')),(round(float(a[...,1].min()),3),m))
            for l in v:
                if k>=l:continue
                hits=trees[k].overlap(trees[l])
                if not hits:continue
                s=k+' '+l
                if 'trace' in args and m in ('wind','blow','stagger') and (s in ('leg_bl tail','leg_br tail') or k.startswith('arm') and l=='body' and name in ('ochre','fjord')):
                    points=raw[name,k,'mesh'][0][[h[0] for h in hits]].mean(1)
                    i=np.argmax(np.linalg.norm(points,axis=1))
                    print('contact',name,m,s,points[i].round(3),v[k][hits[i][0]].mean(0).round(3),flush=True)
                for limb,t,idx in [(k,l,0),(l,k,1)]:
                    if limb.startswith('arm') and t=='body':
                        dis=np.linalg.norm(raw[name,limb,'mesh'][0][[h[idx] for h in hits]].mean(1),axis=1)
                        if dis.max()>.20*heights[name]:
                            worst[limb+' distal']=max(worst.get(limb+' distal',(0,'')),(round(float(dis.max()),2),m))
                worst[s]=max(worst.get(s,(0,'')),(len(hits),m))
    print(name,'motion',worst,flush=True)


if 'pass' in args:
    group=[name for name in names if name in args] or names
    for name in group:build(name)
    charts(group)
    if len(group)==14:silhouettes()
    if 'motion' in args:
        for name in group:motion(name)

def main():
    choices=[name for name in names if name in args] or names
    if 'reuse' in args:
        joints.update(json.loads((root/'joints.json').read_text()))
    else:
        if (root/'joints.json').exists():joints.update(json.loads((root/'joints.json').read_text()))
        for name in choices:
            reward(name)
            build(name)
            (root/'joints.json').write_text(json.dumps(joints,indent=2)+'\n')
    if 'fullcheck' in args:choices=names
    for name in choices:verify(name)
    if len(choices)==14:(root/'triangles.json').write_text(json.dumps(record,indent=2)+'\n')
    proofs(choices)
if not set(args)&{'pass','gifts'}:main()

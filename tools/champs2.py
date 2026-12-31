"""Fourteen countries. Geometry in hundredths of height, weapons in cm.
Base geometry helpers, review studio and GLB readback adapted from kept.py.
Blender -b --factory-startup --python-exit-code 1 --python tools/champs2.py -- build motion review notes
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
GIFT={'thorn':'bramble','bell':'ringer','crown':'fourth'} # weapons whose plain names were taken already
kit.CRISP=False  # custom rims, bevels and rolled hems
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []

names='crown titan iron fen jade halcyon dusk ember cinder glimmer hollow grey fold last'.split()
heights=dict(zip(names,[5.4,7,5.2,6,3.4,5.4,4,5.6,3.4,5,5,5.4,5,5.2]))
beasts=['jade','cinder']
air=['dusk']
big=['titan','fen','halcyon']
kinds={x:('hound' if x in beasts else 'glare' if x in air else 'mason' if x in big else 'husk') for x in names}
typeset=dict(zip(names,'hammer hammer polearm hammer sword hammer polearm sword hammer polearm sword polearm polearm sword'.split()))
lights=dict(zip(names,'df9d39 e5b984 d85026 b6d15e 65e7a7 fba894 ffa955 ffc987 ff561c 51e9ed ffaf47 8ed8df e04535 ffcb67'.split()))
joints,raw,stats,record,reach={},{},{},{},{}
O=(0,0,0)
S=(-1,1)
void='0c0e17'; black='1c202a'; mail='30303a'; iron='344151'; steel='586b7b'; rim='93a3a8'
edge='c9c9bb'; rust='91422a'; ox='66312a'; brass='ad7441'; gold='daa95e'; bronze='725037'
wine='641c2a'; red='a63330'; plum='352033'; blue='25485c'; teal='31747a'; hem='bc8052'
leather='4c2e28'; hide='874933'; wood='72412c'; stone='858080'; ash='b4aa93'; vellum='ccc092'
glow='e1db90'; wick='e1e1b7'

oak='92573a';peat='47362b';rootwood='614735';bark='40332d';yew='44502c';fern='808040';lichen='ac9e64';weed='636435'
slab='807569';chalk='c2af91';shale='494148';slag='382d2e';coal='232129';sea='365557';shellred='9b4638';coral='c5674a';pearl='e2cba1'
jade='308272';jade2='86c69a';jet='172b30';glass='44acb2';ice='ade0db';lilac='7b6388';violet='4e3d69';dust='b69799';ashcloth='695d5b'
rose='b55e43';dawn='df9561';darkgold='896030';sun='eec76e';ivory='dbccae';cord='937559';rope='b3986b'
materials={'bark':[peat,bark,rootwood],'planks':[wood,oak],'mossrock':[weed,yew,fern,lichen],'flagstone':[slab,chalk,shale,stone,ash],'clinker':[slag,coal],'obsidian':[jet],'marble':[jade,jade2,glass,ice,pearl],'leather':[leather,hide,ashcloth,cord,rope],'fabric':[lilac,violet,dust,wine,red,plum,blue,teal,hem,vellum,sea],'gold':[gold,sun],'ore':[rust,ox]}
def layer(c,e):
    if e:return 'paint'
    return next((k for k,v in materials.items() if c in v),'brushed')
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

def count(k):return sum(len(d['p']) for d in k.get('s',[]))
def gather(k,key):return np.concatenate([d[key] for d in k['s']])

def line(points,r,c,n=5,e=0):
    path([(*p,r if np.isscalar(r) else r[i]) for i,p in enumerate(points)],c,n,e)
def jewel(p,w,h,d,c,trim=None):
    x,y,z=p
    if trim:gem(p,(w*1.45,h*1.3,d*.7),trim,0,6)
    gem((x,y,z+d*.36),(w,h,d),c,1.13 if c==light else 0,6)
def collar(x,y,z,w,d,h,c,n=12,sq=.82):
    shell([(y-h/2,w*.95,d*.95,x,z),(y-h*.33,w,d,x,z),(y+h*.38,w,d,x,z),(y+h*.5,w*.95,d*.95,x,z)],c,n,sq)
def beads(p,w,d,r,c,n=12,slope=0):
    x,y,z=p
    for t in angles(n):gem((x+w*sin(t),y-slope*cos(t),z+d*cos(t)),r,c)
def loop(p,w,d,r,c,n=16,h=5,e=0):
    hoop(p,(w,d),r,c,n,h,e,(90,0,0))
def torc(p,w,d,r,c,drop=2):
    x,y,z=p;ts=np.linspace(.26,2*pi-.26,20)
    out=[(x+w*sin(t),y-drop*cos(t),z+d*cos(t)) for t in ts]
    line(out,r,c,7)
    for q in out[::19]:orb(q,r*1.7,gold)
def facet(p,q,w,d,c,n=7):
    a=np.array(p);v=np.array(q)-a
    path([(*a,w*.6,d*.6),(*(a+v*.17),w,d),(*(a+v*.8),w*.78,d*.78),(*q,0,0)],c,n)
def rack(p,n,r,c,turn=0):
    for t in range(n):
        with b.at(p,(0,turn,0)):
            gem(((t-(n-1)/2)*r*3,0,0),r,c)
def cloth(p,w,h,c,wind=0,back=0,k=12,fray=.15,border=None):
    # Faceted double-sided fabric, with a weighted broken hem and raised piping
    x,y,z=p;rows=[]
    ends=rng.uniform(-fray,fray,k+1);ends[::3]-=fray*.66
    for j,t in enumerate([0,.2,.61,.91,1]):
        row=[]
        for i in range(k+1):
            u=i/k-.5
            row.append([x+w*u*(.81+.39*t)+wind*t*t,y-h*t+h*ends[i]*t**8-h*.1*(1-4*u*u)*(1-t),z+back*t+(1+.5*t)*w*(.038*cos(i*2.9)-.19*u*u)+.048*h*sin(t*pi)])
        rows.append(np.array(row))
    for j,(a,d) in enumerate(zip(rows,rows[1:])):
        f=[]
        for i in range(k):
            f.extend([[a[i],d[i],a[i+1]],[a[i+1],d[i],d[i+1]]])
        tri(f+[q[::-1] for q in f],c)
    if border:
        for i in [0,-1]:line([u[i] for u in rows],w*.016,border,4)
        line(rows[-2],w*.014,border,4)
def branch(p,q,w,c,leaves=False):
    a=np.array(p);d=np.array(q)-a
    pts=[a,a+d*.39+[w,0,0],a+d*.68+[0,0,w],q]
    line(pts,[w,w*.81,w*.56,.045],c,6)
    for i in (1,2):
        u=pts[i];v=u+d*.39+[(-1)**i*w*3,w,w]
        thorn(u,v,w*.58,c)
        if leaves:
            for j in range(4):
                t=j*pi/2
                facet(v,v+[2*w*sin(t),3*w*cos(t),w*2],w*.75,w*.38,[fern,yew][j%2],4)
def stoneblock(p,w,c,r=O,n=8):
    with b.at(p,r):
        a,h,d=np.array(w)*.5
        rows=[]
        for t,g in [(-1,.78),(-.74,.97),(.68,1),(1,.82)]:
            ring=[]
            for u in angles(n)+pi/n:
                ring.append((a*g*np.sign(sin(u))*abs(sin(u))**.39*rng.uniform(.86,1.12),h*(t+rng.uniform(-.12,.12)),d*g*np.sign(cos(u))*abs(cos(u))**.42*rng.uniform(.85,1.12)))
            rows.append(np.array(ring))
        skin(rows,[shale if c==slab else c,c,c])
def shaft(y,Y,r,c,n=10,v=None,e=0):rod((0,y,0),(0,Y,0),r,c,n,e,v)
def wheel(p,r,a,t,c,n=8):
    hoop(p,r,t,c,24,7);x,y,z=p
    for u in angles(n):
        rod(p,(x+r*cos(u),y+r*sin(u),z),a,c,6)
    disc(p,r*.28,3*t,brass,12)
    disc((x,y,z+1.5*t),r*.18,t,c,8)
def teeth(p,q,w,c):
    for t in np.linspace(.1,.9,5):
        a=np.array(p)*(1-t)+np.array(q)*t
        thorn(a,a+[0,w*.8,w*2],w,c,4)


# Reward forge. Cross sections of blades run from spine to edge.
def blade(rows,c,bevel,fuller=False):
    rr=[]
    for y,z,w,d in rows:
        rr.append(np.array([(d*x,y,z+w*u) for x,u in [(0,-1),(-.86,-.78),(-1,-.31),(-.68,.57),(0,1),(.68,.57),(1,-.31),(.86,-.78)]]))
    # from +X towards -Z is positive around +Y
    for a,r in zip(rr,rr[1:]):
        for i in range(8):
            j=(i+1)%8
            tri([[a[i],a[j],r[j]],[a[i],r[j],r[i]]],bevel if i in (2,3,6,7) else c)
    tri(fan(rr[0][::-1])+fan(rr[-1]),c)
    if fuller:
        for s in S:
            line([(s*d,y,z-w*.275) for y,z,w,d in rows[:-1]],.49,light,5,1.46)
def haft():
    typ=typeset[who];sword=typ=='sword';pole=typ=='polearm'
    r={'sword':1.9,'hammer':2.7,'polearm':2.4}[typ]
    bottom,top=(-22.5,14) if sword else (-83,94) if pole else (-24,81)
    shaft(bottom+4,top,r*.94,core,12)
    for y,Y in [(-12,9) if sword else (-16,14)]+([(40.2,61.2)] if pole else []):
        shaft(y,Y,r,handle,12)
        for h in [y-1,Y]:shaft(h,h+1,r*1.28,trim,10)
        with fine():
            path([((r+.035)*sin(t*2*pi*6),y+(Y-y)*t,(r+.035)*cos(t*2*pi*6),.155) for t in np.linspace(0,1,58)],cord if who in ('grey','fen','fold','iron') else bronze,4)
    if pole:
        for y in [-69,-58,-54,29,75,79,90]:shaft(y,y+1.65,3,trim)
        shaft(-81,-68,3.1,iron,8,2.6)
    elif not sword:
        for y in [21,49,54,66]:shaft(y,y+2.6,3.5,trim)
        shaft(53,80,3.3,core,10,5)
    else:
        lat([(10,2.2),(12,3.5),(16,3),(17,2)],trim,10)
    lat([(bottom,.86),(bottom+2,1.47*r),(bottom+4,1.6*r),(bottom+6,r),(bottom+7,1.25*r)],trim,10)
    beads((0,bottom+3,0),r*1.49,r*1.49,.42,core,8)
def lit(p,r):
    orb(p,r,light,10,1.72,4)
def forge():
    global b,core,trim,handle
    b=B();core,trim,handle={
    'crown':(darkgold,gold,wine),'titan':(shale,chalk,leather),'iron':(rust,rim,plum),
    'fen':(oak,brass,peat),'jade':(jet,gold,sea),'halcyon':(shellred,pearl,leather),
    'dusk':(violet,gold,plum),'ember':(coal,rust,leather),'cinder':(slag,rust,ox),
    'glimmer':(jet,ice,sea),'hollow':(iron,brass,leather),'grey':(rootwood,rim,sea),
    'fold':(rootwood,brass,yew),'last':(rose,sun,wine)}[who]
    haft()
    if who=='crown':
        lat([(67,3),(71,7),(73,7),(76,5),(84,10),(92,11),(95,9),(101,7),(114,5),(119,3),(126,.05)],
            [gold,brass,bronze,brass,darkgold,gold,bronze,iron,gold,sun],12)
        lit((0,105,0),(9,10,9))
        for a in radial(7):
            with b.at(r=(0,a,0)):
                plate([(4,76),(14,85),(18,97),(14,96),(8,91)],0,5,darkgold,gold)
                plate([(8,91),(14,95),(20,117),(11,109)],0,4,gold,sun)
                gem((14,102,2),(2,4,1.4),wine)
        loop((0,93,0),14,14,1.6,gold)
    if who=='titan':
        lat([(67,4),(70,11),(73,15),(79,16),(82,12),(111,12),(113,16),(118,17),(121,16)], [slab,chalk,slab,shale,slab,chalk,shale,slab],12)
        box((0,121,0),(35,10,36),slab,2.3)
        for a in radial(10):
            with b.at(r=(0,a,0)):
                lat([(80,2.5,2.5,0,11),(84,3,3,0,11),(108,2.9,2.9,0,11),(113,2.3,2.3,0,11)],chalk,6)
        lit((0,115,0),(17.65,1.45,17.65))
        for s in S:box((0,118,s*16),(14,9,4),bronze,1,(0,0,8))
    if who=='iron':
        lat([(83,2),(91,5),(94,4),(113,3),(115,6),(120,3),(137,0)], [iron,brass,rust,rim,rust,rim])
        rod((0,107,-13),(0,107,37),2.1,iron,8)
        for z in (-13,0,11,22,34):
            hoop((0,104,z),3.7,.83,brass,9,4)
            thorn((0,107,z),(0,116+z*.13,z),2.1,rim)
        for z in (12,28):
            with b.at((0,102,z),(0,90,0)):cloth(O,6,11+z*.38,wine,-4,1,5,.24)
        lit((0,108,0),(4.75,5,4.75))
    if who=='fen':
        # A hollow log boat, gunwales, two internal thwarts and lashings.
        R=[(51,1,-6),(59,7,-2),(74,12,0),(101,13,0),(117,9,4),(126,.2,14)]
        for s in S:
            rows=[]
            for y,w,z in R:
                rows.append(np.array([(s*w*u,y,z+w*v) for u,v in [(0,-.88),(0,-.65),(.5,-.43),(.81,.57),(1,.66),(.78,-.52)]]))
            skin(rows if s==1 else [row[::-1] for row in rows],oak)
            line([(s*w,y,z+w*.66) for y,w,z in R],1.04,brass)
        for y in (76,98,107):
            rod((-11,y,3),(11,y,3),1.54,peat)
            loop((0,y,0),12,10,.82,rope,13,5)
        lit((0,111,7),(4.7,7,3))
        for s in S:line([(0,93,-4),(s*5,111,8),(0,122,13)],1.6,bronze)
    if who=='jade':
        blade([(13,0,4,2),(19,0,10,4),(28,-1,11,4),(46,-2,9,3.6),(65,0,7,3),(82,6,4,2),(92.5,14,0,0)],jade,jade2,True)
        for s in S:
            path([(0,14,0,4),(0,15,s*11,3),(0,21,s*16,2),(0,26,s*16,0)],gold,7)
            for y in (24,32,40):
                line([(s*3,y-4,-7),(s*4,y,1),(s*3,y+4,3)],.79,gold)
        lit((0,18,0),(5.2,6,6))
    if who=='halcyon':
        shaft(70,97,4,bronze,10,7)
        with b.at((0,100,0),(0,90,0)):
            wheel(O,23,2.8,3,coral,6)
            for t in angles(6):orb((23*cos(t),23*sin(t),0),3.45,pearl,6,0,3)
        lit((0,100,0),(9,5,5))
    if who=='dusk':
        path([(0,84,0,3),(0,103,-4,4),(0,122,0,4),(0,132,10,4),(0,133,21,4),(0,126,31,3.5),(0,115,32,2),(0,110,27,0)],gold,9)
        for y in [85,90,95]:shaft(y,y+2,4.5,brass)
        rod((0,134,16),(0,118,16),.75,bronze)
        with b.at((0,110,16)):
            lantern(1,True)
        lit((0,110,16),(4.2,6,4.2))
    if who=='ember':
        blade([(14,0,5,2),(23,0,6,2.2),(53,0,6.4,2.2),(66,1,6,2),(88,1,5.4,1.5),(92.5,-1,3,1)],rust,dawn)
        for s in S:
            with b.at(r=(0,90,0)):plate([(-4,13),(-3,17),(0,24),(1,28),(3,24),(3,12)],s*2.2,1,slag,rust)
            rod((0,13,0),(0,11,s*14),2.3,coal,8,0,1.15)
            for j in range(4):
                y=34+j*12
                line([(s*2.25,y,-4),(s*2.4,y+4,0),(s*2.1,y+10,1)],.65,light,5,1.45)
        lit((0,77,1),(2.55,15,4.6))
    if who=='cinder':
        box((0,98,0),(28,29,33),slag,4,(0,0,7))
        for z in [-15,15]:
            with b.at((0,98,z),(90 if z>0 else -90,0,0)):
                lat([(-5,13),(2,16),(6,14),(10,17),(13,15)],[iron,rust,slag,rim],9)
                shaft(12,13.4,10,coal)
        for s in S:
            path([(s*8,100,0,8),(s*17,110,0,6),(s*18,121,1,4),(s*15,126,2,1)],slag,8)
            for z in [-10,10]:box((s*13,98,z),(4,31,5),iron,1)
        lit((0,99,0),(16,7,6))
    if who=='glimmer':
        blade([(74,0,2,2),(93,0,6,4),(103,2,12,5),(110,5,10,4),(137,17,0,0)],glass,ice,True)
        for s in S:
            facet((0,82,s*2),(0,116,s*16+1),3,5,jet)
            facet((0,83,s*3),(0,106,s*19),3,3,glass)
            with b.at((s*4,96,0),(0,90,0)):
                kite(O,5,15,1.6,iron,ice)
        lit((0,101,1),(6,7,4))
    if who=='hollow':
        shaft(18,92.5,3.1,iron,8)
        blade([(22,0,4,3),(29,0,6,3),(65,0,4,2.7),(84,0,4,2.65),(92.5,0,1,1)],steel,rim,True)
        for y in (64,71,84):
            box((0,y,7),(5,5,11 if y<80 else 18),brass,.72)
        box((0,76,10),(4,13,4),brass,.56)
        with b.at((0,17,0),(0,90,0)):
            for s in S:hoop((s*10,0,0),(7,5.5),1.65,brass,12,5)
        lit((0,17,0),5)
        for s in S:line([(s*3.05,69,1),(s*3.08,76,1),(s*3,82,1)],.66,light,5,1.5)
    if who=='grey':
        path([(0,80,0,2),(0,95,0,4),(0,112,0,3),(0,137,0,0)],rim,8)
        path([(0,92,0,3),(0,102,12,3.5),(0,103,19,3),(0,99,24,3),(0,92,25,2),(0,76,19,0)],steel,9)
        for y in (81,87,106,110):shaft(y,y+1.6,3.85,bronze)
        with b.at((0,89,-6),(0,90,0)):
            hoop(O,5,1.3,rim)
            for i in range(3):hoop((0,-7-i*6,0),(2,4),.77,bronze,8,4,ang=(0,i*65,0))
            gem((0,-25,0),(3,6,3),iron)

    if who=='fold':
        for s in S:
            with b.at((s*1.5,88,0),(s*15,0,0)):
                blade([(0,0,2,1),(9,0,4,1.6),(35,-s,3.4,1.6),(49,s*1.5,0,0)],iron,edge)
                hoop((0,-13,0),(5,12),1.3,bronze,12,5,ang=(0,90,0))
                for j in range(3):thorn((0,11+7*j,s*3),(0,8+j*7,s*7),1.35,rust)
        rod((-4,88,0),(4,88,0),5,brass,10)
        lit((0,88,0),(5,3,3))
    if who=='last':
        blade([(13,0,3,2),(21,0,5.4,2.2),(42,0,6,2.3),(64,-2,6,2.3),(78,-6,7.5,2),(86,-12,5,1.8),(92.5,-21,0,0)],rose,sun,True)
        with b.at((0,14,0),(0,90,0)):
            path([(-19,-2,0,0),(-14,-3,0,2),(0,0,0,3),(14,4,0,2),(18,8,0,0)],sun,8)
            hoop(O,7,1.35,gold,16,5)
            for t in angles(10):thorn((7*cos(t),7*sin(t),0),(10*cos(t),10*sin(t),0),1,sun)
        lit((0,14,0),(4,5,5))
    if who=='dusk':
        for s in S:
            with b.at((s*2,85,0),(0,90,0)):
                kite((6,5,0),4,12,1.2,violet,dust)
                kite((-6,5,0),4,12,1.2,violet,dust)
                jewel((0,1,0),1.4,4,1,light)
        loop((0,-70,0),4,4,1,gold,12)
    if who=='iron':
        for y in (67,71,75):
            with b.at((0,y,0),(16,0,0)):loop(O,2.6,2.6,.8,wine,9)
    if who=='fold':
        for i in range(5):
            with b.at((0,66+i*3,0),(0,120*i,0)):
                thorn((0,0,1),(0,-3,7),1.2,rootwood)
                orb((0,-1,3),1.35,red,6,0,3)
    if who=='glimmer':
        for j in range(4):
            with b.at(r=(0,j*90,0)):
                facet((0,64,2),(0,84,6),1.18,1.28,glass)
                gem((0,76,4),(1.64,2,1.4),ice)
    if who=='grey':
        for i in range(4):
            with b.at((0,70+i*2,0),(12,0,0)):loop(O,2.64,2.64,.95,cord,9,4)
        lit((0,101,12),(4.8,4.2,4.3))
    finishing_grip()
    return b
def lantern(s,on):
    with b.at(k=s):
        lat([(-10,.3),(-6,5),(-5,5.5),(4,5.5),(6,6),(9,1.5)], [brass,gold,void,gold,bronze],6)
        for a in radial(6):
            with b.at(r=(0,a,0)):
                rod((0,-6,5),(0,5,5),.55,brass,4)
                if on:box((0,0,4.92),(3.6,7,.7),light,e=1.48)


def studio():
    global sc,cam,world,key,backlamp,ground,mat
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
    backlamp=obj(bpy.data.lights.new('Edge','SUN'));backlamp.rotation_euler=(-1.3,0,-.88);backlamp.data.angle=.21;backlamp.data.color=(.54,.82,1)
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
    key.data.energy=.52 if nite else 4.1;backlamp.data.energy=2.12 if nite else 3.7
    key.data.color=(.48,.61,1) if nite else (1,.88,.76)
    world.inputs[0].default_value=(.014,.023,.054,1) if nite else (.38,.49,.69,1)
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.cycles.samples=2 if title=='outline_40m' else f
    sc.render.filepath=str(pic/(title+'.png'))
    bpy.ops.render.render(write_still=True)
def ortho(w,h,y,span,angle=.09):
    cam.data.type='ORTHO';cam.data.ortho_scale=span
    cam.location=(0,-70,y+70*np.tan(angle));cam.rotation_euler=(pi/2-angle,0,0)

def gallery(title,arr,px=2250,night=False,ink=False):
    H=max(a[0][...,1].max() for a in arr)
    gap=H*(.188 if ink else .094)
    W=sum(np.ptp(a[0][...,0])+gap for a in arr)+gap
    x=-W*.5+gap
    for a in arr:
        step=np.ptp(a[0][...,0])+gap
        centre=x-a[0][...,0].min()
        if ink:
            # Simulate a separate centred 40 m eye for each silhouette.
            p,c,v=a;p=p.copy();p[...,0]-=centre*p[...,2]/40
            a=p,c,v
        place(a,(centre,0,0))
        x+=step
    py=int(px*H*1.16/W)
    ortho(px,py,H*.5,W,.074)
    if ink:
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

    shot(title,px,py,3 if 'draft' in args else (4 if title in names or title in ['far','horizon','outline_40m'] else 6),night)
    ground.hide_render=False
    clear()
def combined(b):
    return tuple(np.concatenate([gather(b.k,k)]+([gather(b.detv,k)] if b.detv else [])) for k in ['p','c','u2'])
def armsheet():
    global who,rng,light
    studio();arr=[]
    for who in names:
        light=lights[who];rng=np.random.default_rng(12)
        obj=forge()
        p,c,v=combined(obj)
        print(who,len(p),p[...,1].min(),p[...,1].max(),flush=True)
        arr.append(((p@rot(0,72).T+[0,84,0])*.01,c,v))
    gallery('forge',arr)
def finishing_grip():
    if typeset[who]=='sword':
        for s in S:
            with b.at((s*2.7,-19,0),(0,s*90,0)):
                disc(O,2.5,1.5,core,9);hoop((0,0,.6),2,.48,trim,10,4);gem((0,0,.91),1.35,trim)
        for y in (-15,9):shaft(y,y+.6,2.7,trim)
    if who=='cinder':
        for s in S:
            line([(16*s,98,-9),(16*s,99,2),(17*s,106,5),(17*s,114,1)],1,light,6,1.53)
            disc((0,98,s*28.5),5,.92,light,8,1.25)
    if who=='titan':
        for a in radial(4):
            with b.at(r=(0,a,0)):
                box((0,116,18),(13,2.6,1.35),light,e=1.45)
                for s in S:gem((s*9,121,18),1.42,bronze)
    if who=='fen':
        for s in S:
            line([(s*12.2,100,0),(s*11.75,109,2.1),(s*8.9,117,6),(s*4,122,11)],.79,light,6,1.6)
            gem((s*11.75,109,2.1),(1.23,3,2),light,1.6)
        for y in [81,87,93]:loop((0,y,-1),12,10,1.02,rope,15,5)
    if who=='halcyon':
        for a in radial(6):
            with b.at((0,100,0),(a,0,0)):thorn((0,16,0),(0,21,10),2.4,pearl)
if 'forge' in args:armsheet()


def start(tag,p):
    global b
    part(tag,p);b.M[:3,3]=p
def leg(s,x,y,z=0):
    part('leg_'+lr(s),(s*x,y,z))
def arm(s,x,y,z=0):start('arm_'+lr(s),(s*x,y,z))
def head(y,z,x=0):start('head',(x,y,z))
def grip(p,scale,pitch,yaw,roll=0):
    global carry,cut
    cut=count(b.k)
    carry=(b.M.copy(),p,scale,(pitch,yaw,roll))
    with b.at(p,(pitch,yaw,roll),scale):
        for d in weapon.k['s']:
            b.tri(d['p'],None,None,d['u2'][0,0,0],d['c'][...,:3],emit=d['u2'][0,0,1])
def knuckles(p,s,w,c,accent,curl=0):
    with b.at(p,(0,0,curl),k=(s*w,w,w)):
        shell([(-3,3,3),(-1,4,5),(3,4,4),(5,3,3)],c,9,.64)
        for i in range(4):
            z=3.4-2.23*i
            path([(2,1,z,1.37),(3,-2,z,1.38),(2,-4,z,1.21),(-.6,-4.35,z,.84)], [accent,c,c],6)
            gem((3.43,-1.4,z),(.84,.91,.84),accent)
        path([(-2,3,3,1.55),(-3,0,4,1.4),(-1,-1,5,1.04)],accent)
def links(a,d,w,c,n):
    v=np.array(d)-a;l=np.linalg.norm(v)/n
    with b.at(a,(0,0,np.degrees(np.arctan2(v[0],-v[1])))):
        for i in range(n):hoop((0,-l*(i+.5),0),(w,l*.76),w*.31,c,8,4,ang=(0,58*(i%2),0))
def kings():
    for s in S:
        leg(s,6.7,46)
        with flip(s):
            z=s*4
            shell([(0,5.8,10,10,z+3),(1.4,6.2,10.3,10,z+3),(4,6,10,10,z+2),(7,4.2,5,10,z),(12,4,4,10,z),(20,5.8,5,9,z*.75),(24,5,5,9,z*.75),(29,5.7,6,8,z*.7),(40,6.2,7,7,0),(48,5.2,5,6.7,0)],[void,bronze,iron,iron,darkgold,bronze,leather,iron,mail],10,.68)
            for i in range(3):collar(10,3+i*1.35,z+7-i*2.6,5.7-i*.48,5,1.74,[brass,darkgold,bronze][i],9)
            with b.at((9,17,z*.8+4),(3,0,-5)):
                kite(O,4.6,9.8,2.1,darkgold,brass)
                kite((0,1,1.5),1.13,7,1,gold)
            collar(9,23,z*.73,6.1,6,2,brass)
            crest((8,26,z*.7+6),5,5,3,brass,gold)
            for i in range(3):
                with b.at((8,33+i*4,z*.53),(0,0,8)):
                    shell([(-3,7,8),(-2.2,7.3,8.1),(3,6.1,7)],[gold,darkgold],10,.71,2)
            cloth((7.5,46,8),10,17,wine,2,z*.5,7,.1,hem)
    part('body',(0,46,0))
    shell([(41,11,8),(46,14,9),(55,10,7),(65,12,9),(75,19,12,0,1),(80,18,10),(84,9,7)],[plum,mail,leather,bronze,darkgold,brass],16)
    cloth((-2,83,-6),30,67,wine,5,-19,19,.14,hem)
    cloth((4,77,-8),24,62,plum,6,-19,13)
    for i in range(4):
        w=11+abs(i-1)*1.6
        shell([(49+4*i,w,8.6),(50+4*i,w+.4,9),(55+4*i,w-1,8.3)], [brass,iron],14,.72,2.5)
    shell([(62,11,9),(65,16,11),(74,20,13),(79,18,12),(82,11,8)], [gold,darkgold,brass,bronze],16,.81,4)
    torc((0,81,0),14,13,1.2,gold,7)
    for s in S:
        with flip(s):
            for j in range(3):
                with b.at((6+j*3,69+j*2,12-j*.96),(0,20, -36)):kite(O,2.1,7,1.13,gold,sun)
            for j in range(5):gem((s*2+5+j*2.2,63+j*1.25,11-j*.9),.6,brass)
    kite((0,69,13),4.4,9,2.4,wine,gold)
    jewel((0,70,15),1.25,3,1,light,sun)
    for p,ang in [((-10,73,11),-28),((6,65,11),29),((-4,55,9),-15)]:
        with b.at(p,(0,p[0]*2,ang)):
            box(O,(7,4,.85),steel,.34);rack((0,1,.55),3,.62,bronze)
            line([(-4,2,.61),(0,0,.61),(1,-3,.61)],.25,void)
    collar(0,83,0,10,9,4,darkgold)
    head(84,1)
    shell([(-3,5,5),(2,6,6),(8,6.3,6.4),(12,5.6,6),(14,3,4),(16,.2,.2)],[mail,void,darkgold,brass,gold],14)
    for s in S:
        with flip(s):
            plate([(0,4),(6,6),(5,0),(1,-3)],5,3,darkgold,gold)
            rod((.35,6,6.28),(5,7,4.5),.52,light,6,.97)
            facet((4,6,1),(9,15,-2),2.4,2,gold)
    kite((0,7,6.4),1,6,1,gold,sun)
    loop((0,9,0),6.33,6.52,.69,gold)
    for s in S:
        arm(s,23,78+s*2)
        with flip(s):
            path([(0,3,0,6),(0,-3,0,7.7),(1,-15,-2,5),(2,-19,-1,5.4),(3,-25,2,5),(4,-33,5,3.6)],mail,10)
            for i in range(3 if s<0 else 4):
                y=-9+i*4
                shell([(y,9,10),(y+1,9.4,10.3),(y+5,8,9),(y+7,6,7)],[gold,darkgold,brass],12,.82,2)
                beads((0,y+2,0),9,10,.58,gold,10,1.8)
            for a in [-50,0,50]:
                with b.at((0,0,0),(0,a,0)):
                    facet((0,2,6),(0,11 if s<0 else 15,9),2.1,1.4,gold)
            with b.at((3,-25,2),(-22,0,6)):
                shell([(-8,4,4),(-6,4.6,4.6),(4,6,6),(7,6.7,6.7)],[gold,darkgold,brass],10)
                kite((0,0,5),3,9,1.8,brass,gold)
            knuckles((4,-35,6),1,1.2,bronze,gold)
        if s<0:grip((-4,-36,6),.56,73,-25)
        else:
            for i in S:links((4,-37,7),(4+i*8,-53,7),1.18,gold,8)
            with b.at((4,-55,7),(12,0,-10)):
                for y in (-3,1):loop((0,y,0),9,9,.93,gold,18,6)
                for a in radial(9):
                    with b.at(r=(0,a,0)):
                        kite((0,2,9),2.85,5.4,1,brass,sun)
                        gem((0,1,10),1,wine)
def quarry():
    for s in S:
        leg(s,11,32)
        with flip(s):
            z=-6*s
            path([(18,6,z,8),(16,20,z*.6,10),(11,33,0,10)],shale,9)
            box((18,4,z+3),(21,8,30),shale,2.5,(0,-10,0))
            for i in range(3):stoneblock((11+7*i,6,z+13-i),(6.9,9,11),slab,(0,-7,0))
            stoneblock((17,15,z),(19,15,21),slab,(0,8,6))
            stoneblock((13,26,z*.52),(20,12,22),shale,(0,-8,13))
            stoneblock((15,22,z*.8+10),(12,13,7),chalk,(8,-8,-15))
            for y in [11,17]:loop((17,y,z),11,11,.87,bronze,12)
    part('body',(0,32,0))
    shell([(26,15,14),(33,22,16),(51,23,18),(64,30,22,0,-1),(78,33,20,0,1),(85,22,14,0,2)],[shale,shale,slab,shale,slab],11,.62)
    for i in range(4):
        y=42+i*10
        for s in S:
            w=18+i*3
            stoneblock((s*(w*.5+1),y,7+i*2),(w+2,14,17),slab,(3,s*13,s*(9-i*5)))
            stoneblock((s*w*.6,y,-12),(w,13,14),shale,(0,-s*11,-4))
    for j in range(3):loop((0,36+j*2.2,0),24,19+j*.56,1.3,cord,17)
    for s in S:
        for i in range(3):
            with b.at((s*(5+i*7),66+i*2,22-i*.9),(0,s*12,s*-19)):
                kite(O,2.7,6,2,shale,bronze)
                kite((0,0,1.5),.9,3.5,1,chalk)
    # child's effigy
    with b.at((10,32,22),(10,0,-16)):
        links((0,10,0),(0,4,0),1.34,bronze,3)
        stoneblock((0,1,0),(8,8,7),chalk)
        stoneblock((0,-6,0),(6,8,5),slab)
        for s in S:
            stoneblock((s*2,-12,0),(3.4,6,4),chalk)
            stoneblock((s*5,-5,0),(3,7,4),chalk,(0,0,s*28))
            disc((s*1.6,1,3.45),.73,.88,shale)
        loop((0,-2,0),4,3,1,wine)
    head(78,15,-4)
    stoneblock((0,1,0),(20,20,18),shale,(-11,0,-4))
    stoneblock((0,8,1),(22,10,20),slab,(-9,0,-6))
    box((0,1,10),(15,5,4),void,.92)
    box((0,1,12),(11,.96,.56),light,e=.88)
    for s in S:
        stoneblock((s*6,-4,10),(6,10,7),chalk,(0,s*11,s*-17))
        disc((s*10,4,9),2,3,bronze,8)
    stoneblock((0,-1,12),(4,14,4),slab,(-6,0,0))
    for s in S:
        arm(s,39,72-s*5,-3)
        with flip(s):
            path([(0,2,0,12),(3,-20,-1,10),(6,-40,5,9),(5,-48,9,8)],shale,10)
            stoneblock((1,2,0),(29,24 if s<0 else 32,33),slab,(8,4,s*12))
            stoneblock((3,12,-3),(26,12,29),chalk,(7,9,-8))
            for j in range(3):stoneblock((7+j*3,12-j*9,11),(9,12,12),shale,(3,17,-14))
            stoneblock((2,-15,-1),(20,13,22),slab,(0,14,7))
            stoneblock((5,-32,3),(25,23,26),slab,(-17,0,5))
            for y,z in [(-24,1),(-38,5)]:
                collar(5,y,z,14,14,3.4,bronze,10,.5)
                beads((5,y,z),14,14,1.18,brass,10)
            stoneblock((6,-47,9),(18,16,21),shale)
            for j in range(4):
                z=17-j*5.6
                stoneblock((13,-49+j*.42,z),(9,12,5.9),slab,(-4,2,-12))
                stoneblock((9,-55+j*.42,z),(10,6,5.6),chalk,(0,0,14))
            stoneblock((0,-47,17),(10,8,7),slab)
        if s<0:grip((-6,-50,9),.61,85,-24)


def moor():
    for s in S:
        leg(s,5.2,53)
        with flip(s):
            z=7*s
            shell([(0,4.5,9,8,4+z),(1.6,4.9,10,8,4+z),(5,3.5,6,8,z),(12,3,3,8,z),(25,4,4,7,z),(30,4,5,6,z),(46,5.4,6,5,z*.3),(55,4,5,5,0)], [void,leather,ox,iron,rust,leather,mail],9,.7)
            for i in range(5):
                collar(8,6+i*3,z,4,4.45,1.6,rust if i%2 else bronze,8)
            facet((6,26,z+4),(8,9,z+3),3.8,2.6,steel)
            kite((6,28,z+5),4,6,2,rust,rim)
            cloth((5,52,6),11,24 if s<0 else 15,plum,2,z,8,.28)
    part('body',(0,53,0))
    shell([(48,9,7),(57,9,5),(68,7,6,0,-2),(78,14,10),(84,11,8,0,4)],[iron,leather,ox,rust],12)
    cloth((-2,79,-8),23,59,wine,-7,-21,16,.28)
    cloth((3,74,-9),18,45,plum,-3,-22)
    for i in range(5):
        w=9+i*1.36
        shell([(55+4*i,w,7+i,0,-1),(56+4*i,w+.3,7+i,0,-1),(62+4*i,w-.6,6+i,0,-1)],[steel,ox if i%2 else rust],12,.72,3)
    # The fallen. A full hundred iron tongues buried between the shoulders.
    for i in range(100):
        a=rng.uniform(-1.56,1.56);u=rng.uniform(0,1)
        y=59+u*19
        p=(8*sin(a),y,-5)
        q=(sin(a)*rng.uniform(29,53),y+u*rng.uniform(16,34)+rng.uniform(-3,6),-rng.uniform(14,39))
        with b.at(p,(0,rng.uniform(-9,9),0)):
            d=np.subtract(q,p);w=rng.uniform(.7,1.55)
            path([(*O,w,.38),(*(d*.82),w*.74,.27),(*d,0,0)],rng.choice([steel,iron,rust,ox,rim]),4)
            if i%3==0:
                v=d*.49
                rod(v-[3,0,0],v+[3,0,0],.53,bronze,4)
    for j in range(3):torc((0,82-j*2,2),14,11,1.6,wine,4)
    head(80,9)
    shell([(-3,4,5),(2,5,5),(7,5.5,6),(10,4,5),(14,1,1,0,-4)],[iron,void,rust,iron],12)
    collar(0,8,1,8,8,2,rust)
    for s in S:
        with flip(s):
            plate([(0,-4),(5,-1),(6,5),(0,3)],5,3,ox,steel)
            rod((.3,4,6),(5,5,5),.47,light,5,1.1)
    facet((0,7,6),(0,-3,8),1.4,1.1,rim)
    for s in S:
        arm(s,18,77-s*4,3)
        with flip(s):
            path([(0,1,0,6),(1,-6,0,5.5),(2,-18,-2,3.7),(4,-24,3,4.5),(4,-34,8,3.1)],iron,9)
            for j in range(3):
                with b.at((1,-10+j*4,0),(0,0,19)):
                    shell([(-2,7,8),(-1,7.2,8.4),(4,5.6,7),(6,3,4)],[steel,rust,ox],9)
            for i in range(4):collar(3,-21-i*3,1+i*1.6,5-i*.3,5,2.8,[rust,ox,rust,bronze][i],8)
            knuckles((4,-36,9),1,.96,iron,rust)
            for i in range(10 if s==1 else 4):
                x=rng.uniform(-5,5);y=rng.uniform(4,12)
                rod((0,0,2),(x,y,6),.35,weed,4)
                for j in range(5):gem((x+.7*sin(4*j),y-j*.96,6+.68*cos(4*j)),.98,[red,wine,red][j%3])
            if s==1:cloth((1,3,6),12,44,wine,6,-3,10,.25)
        if s<0:grip((-4,-36,9),.6,70,-9)
def bog():
    for s in S:
        leg(s,10,38)
        with flip(s):
            z=5*s
            path([(11,4,z,6),(14,14,z-4,7),(12,27,z+2,9),(10,39,0,9)],peat,9)
            for i in range(6):
                a=i*pi/3
                x=12+7*sin(a)
                path([(11,32,0,4),(x,20,z+5*cos(a),3.6),(x,6,z+9*cos(a),4),(x+4*sin(a),2,z+17*cos(a),2),(x+4*sin(a),.24,z+22*cos(a),.1)],[bark,rootwood,peat,bark],6)
            torc((13,16,z-3),10,10,1,bronze)
    part('body',(0,38,0))
    shell([(25,18,14),(41,23,18),(58,17,16,0,-1),(71,28,19,0,-6),(82,23,16,0,-7),(90,9,9,0,-6)],[peat,rootwood,bark,peat,bark],14,.84)
    for i,t in enumerate(angles(17)):
        a,d=sin(t),cos(t);y=rng.uniform(75,94)
        path([(20*a,24,15*d,1),(19*a,44,15*d,4),(16*a,60,14*d,3.4),(23*a,74,17*d-4,5),(22*a,y,15*d-7,1.4)],rng.choice([rootwood,peat,bark]),6)
        if d<0:branch((19*a,76,12*d-6),(34*a,y+8,23*d-8),2,peat)
    for i in range(3):torc((0,79-4*i,0),23-i,21-i,1.66,brass if i!=1 else bronze,12+i)
    for i in range(18):
        t=i*2.4
        with b.at((20*sin(t),49+rng.uniform(-6,7),17*cos(t)),(0,np.degrees(t),0)):
            cloth(O,9,rng.uniform(15,31),[weed,yew,peat][i%3],3,5,5,.31)
    head(74,14)
    shell([(-5,6,6),(2,9,9),(12,9,8),(17,6,6),(19,2,2)],[bark,peat,rootwood,peat],9)
    for s in S:
        with flip(s):
            branch((5,8,0),(13,25,-6),2.1,peat)
            plate([(0,7),(8,11),(8,4),(1,-4)],7,4,rootwood,brass)
            rod((1,7,9.36),(6,9,8.96),.64,light,5,1)
            for i in range(4):cloth((2+i*1.7,3-i,8-i*.65),3.3,rng.uniform(9,21),[weed,fern,yew][i%3],1,5,4,.19)
    for s in S:
        arm(s,32,70+s*4,-3)
        with flip(s):
            path([(0,4,0,9),(3,-9,-1,10),(6,-26,1,6),(6,-35,5,8),(7,-46,10,5)],peat,9)
            for t in angles(8):
                a=cos(t);d=sin(t)
                path([(a*8,9+6*d,7*d,1),(2+a*8,-7,8*d,4),(6+5*a,-24,1+5*d,2.4),(6+7*a,-35,6+7*d,3.1),(6+a*4,-47,11+5*d,1.8)],[bark,rootwood,peat,rootwood],5)
            for j in range(3):torc((6,-35-j*3,6+j*1.6),10-j,10-j,1.17,brass)
            for i in range(7):
                t=i*pi/6
                cloth((2+10*cos(t),2,10*sin(t)),6,rng.uniform(15,34),[yew,weed,fern][i%3],-2,5,5,.27)
            orb((7,-48,12),(6,7,8),peat)
            for j in range(4):
                z=18-j*4
                path([(9,-47,z,2.4),(13,-53,z,2.16),(10 if s<0 else 12,-57,z,1.65),(4 if s<0 else 8,-57 if s<0 else -63,z+1,.54)],rootwood,6)
            branch((3,-46,14),(4,-53,20),2.5,peat)
        if s<0:grip((-7,-53,12),.58,86,-28)


def draft(name,fn):
    global parts,who,light,rng,weapon,cut,b
    parts={};who=name;light=lights[name];rng=np.random.default_rng(112+names.index(name));cut=0
    weapon=forge()
    fn()
    enrich()
    chisel()
    costs={k:len(combined(o)[0]) for k,(o,p) in parts.items()}
    print(name,sum(costs.values()),costs,flush=True)
    allp=[];joints[name]={}
    for k,(o,p) in parts.items():
        a,c,v=combined(o)
        joints[name][k]=(p*heights[name]/100).tolist()
        raw[name,k,'mesh']=(a-p)*heights[name]/100,c,v
        allp.append(a)
    return np.concatenate(allp)
def trial(names,fns):
    studio()
    for i in range(0,len(names),4):
        arr=[]
        for name,fn in zip(names[i:i+4],fns[i:i+4]):
            draft(name,fn)
            angle=40 if name in beasts else 23
            arr.append(assemble(name,angle))
        gallery('draft'+str(i),arr,1320)
def assemble(name,angle=0):
    return tuple(np.concatenate(k) for k in zip(*[((raw[name,tag,'mesh'][0]+p)@rot(0,angle).T,*raw[name,tag,'mesh'][1:]) for tag,p in joints[name].items()]))


def temple():
    part('body',(0,66,0))
    path([(0,61,-75,12,12),(0,66,-61,25,24),(0,64,-39,21,22),(0,61,-12,17,18),(0,64,19,25,27),(0,68,40,29,29),(0,65,63,20,23)],jet,14)
    for i in range(8):
        z=-61+15*i;w=[24,22,18,17,21,25,28,26][i]
        with b.at((0,65,z),(90,0,0)):
            shell([(-8,w+1,w+1),(-6,w+1.3,w+2),(6,w,w),(10,w*.81,w*.84)],[brass,jade,jet],12)
        with b.at((0,65+w,z),(71,0,0)):
            kite(O,12,13,3,jade,gold)
        for s in S:
            with b.at((s*w,68,z),(0,s*90,-22)):
                kite(O,7,14,2.3,jade,brass)
                kite((0,1,2),3,8,1,jade2)
    for s in S:
        for i in range(4):
            line([(s*18,70-i*4,-56),(s*22,57-i*3,-38),(s*18,53-i*3,-5),(s*20,68-i*4,33)],[2.4,1.7,1.37,2],weed,6)
    for s in S:
        for f in [True,False]:
            x=23 if f else 20;z=40 if f else -51;y=68 if f else 64
            part('leg_'+('f' if f else 'b')+lr(s),(s*x,y,z))
            with flip(s):
                lead=14*s*(1 if f else -.7)
                # flexed wrists in front, raised hocks behind
                k=z+(-9 if f else 17)+lead*.46
                a=z+(6 if f else -13)+lead
                path([(x,y+5,z,14,17),(x+2,y-6,z,15,18),(x+3,39,k,10,11),(x+5,23,a-3,7,8),(x+7,9,a,6,7)],jet,10)
                orb((x,y+7,z),(15,25 if f else 21,19),jade,12,0,6)
                with b.at((x+13,y+6,z),(0,90,0)):
                    disc(O,13,3,jet,10);hoop((0,0,2),11,1.3,gold,12)
                    kite((0,0,2),7,10,3,jade,brass)
                    gem((0,0,5),2.5,gold)
                for i in range(3):
                    line([(x+7,43+i*4,k),(x+12,29+i*3,(k+a)*.5),(x+9,17+i*2,a)],1.45,weed,5)
                collar(x+6,15,a-2,9,10,5,brass,10)
                collar(x+6,21,a-2,9,10,7,jade,10)
                shell([(0,10,13,x+7,a+6),(4,12,15,x+7,a+6),(10,9,12,x+6,a+4),(12,7,7,x+6,a)],jet,10)
                for j in range(4):
                    u=x-2+j*6
                    orb((u,4.1,a+15),(3.7,4.1,6),jade,7,0,3)
                    thorn((u,4,a+18),(u,1,a+26-abs(j-1)*2),2.25,ivory)
    start('head',(0,66,56))
    path([(0,0,-9,18,20),(0,1,9,25,22),(0,0,24,23,18),(0,-6,34,15,12)],jet,12)
    shell([(-22,12,12,0,24),(-18,16,17,0,24),(-13,15,18,0,24)],jade,10)
    for s in S:
        with flip(s):
            plate([(9,15),(24,11),(26,31),(16,27)],7,11,jade,gold)
            plate([(15,17),(23,16),(24,26)],13,3,jet,brass)
            with b.at((16,0,24),(0,34,0)):
                kite((0,0,2),11,17,5,jade,brass)
                kite((2,-2,6),4,10,2,jet,gold)
                disc((3,-6,7),2.5,2,gold)
            plate([(1,5),(7,2),(20,10),(11,19),(2,16)],26,9,jade,gold)
            rod((4,3,33.4),(16,8,31),1.42,light,7,1.24)
            kite((0,7,33),3.4,9,2,jade2,gold)
            orb((7,-6,33),(9,7,8),jade,10)
            path([(10,-8,36,3.4),(10,-15,38,3),(9,-23,36,1.4),(8,-27,33,0)],jade2,8)
            for i in range(3):line([(8,-6-i*2,39),(21,-3-i*4,38),(33,-9-i*5,34)],.51,gold,4)
    kite((0,11,26),7,13,6,jade2,gold)
    kite((0,-3,40),6,4,2,jet,gold)
    start('tail',(0,65,-64))
    line([(0,0,0),(1,4,-23),(13,7,-48),(25,21,-66),(34,43,-71),(37,57,-65),(31,61,-55)],[9,8,6,5,4,4,2],jet,10)
    for i in range(4):
        with b.at((2+i*3,5+i*.8,-25-i*6),(83,-24,0)):collar(0,0,0,8-i*.5,8-i*.5,4,[gold,jade][i%2])
    facet((35,49,-69),(23,71,-44),7,8,jade)
    facet((35,49,-69),(34,70,-42),4,5,jade2)
def bull():
    global b
    part('body',(0,65,0))
    path([(0,65,-72,15,17),(0,63,-56,33,29),(0,58,-25,30,29),(0,65,10,38,40),(0,72,34,41,45),(0,66,56,35,32),(0,59,69,26,25)],coal,14)
    for i in range(6):
        y=[65,63,60,65,71,70][i];w=[31,31,32,38,43,39][i];z=-54+20*i
        with b.at((0,y,z),(87,0,0)):
            shell([(-7,w,w),(-5,w+2,w+2),(6,w+1,w+1),(8,w,w)],[rust if i%2 else iron,slag,iron],12,.74)
            for t in angles(12):gem(((w+2)*cos(t),1,(w+2)*sin(t)),2,bronze)
        stoneblock((0,y+w,z),(15,9+i*2,18),slag,(-19,0,0))
    for s in S:
        for i in range(4):
            b=parts["body"][0]
            x=33+5*sin(i)
            with b.at((s*x,83,6+i*14),(0,s*90,0)):
                kite(O,11,29,9,iron,rust)
                for j in range(3):box((0,9-j*5,8),(10,2,2),void,.57)
        for f in [True,False]:
            x=28 if f else 24;z=38 if f else -46;y=67 if f else 61
            part('leg_'+('f' if f else 'b')+lr(s),(s*x,y,z))
            with flip(s):
                k=z+(-3 if f else 8)
                a=z+s*9+(4 if f else -5)
                path([(x,y+10,z,16),(x+3,50,k,15),(x+4,32,k,10),(x+4,16,a,8)],coal,10)
                stoneblock((x+2,y,z),(36,42,44),slag,(12,0,3))
                with b.at((x+19,y,z),(0,90,0)):
                    disc(O,15,5,iron,10);hoop((0,0,3),11,2,rust,10)
                    disc((0,0,3),7,4,slag,6)
                for j in range(3):
                    collar(x+4,16+j*7,a+(k-a)*j*.3,11+j,13+j,7,[rust,slag,iron][j],9,.6)
                for j in S:
                    shell([(0,6.1,16,x+5+j*6.4,a+5),(3,6.3,16,x+5+j*6.4,a+5),(11,5.4,12,x+5+j*5,a+2),(16,4,8,x+4+j*4,a)],[iron,slag,coal],8,.55)
    start('head',(0,57,61))
    path([(0,3,-8,25,23),(0,-2,15,32,27),(0,-9,30,25,23),(0,-15,43,19,14)],slag,12)
    kite((0,6,37),17,26,9,iron,rust)
    for s in S:
        with flip(s):
            with b.at((18,0,32),(0,27,0)):
                kite(O,16,21,8,slag,iron)
                rod((-6,1,9.1),(10,7,7.9),1.28,light,7,1.15)
                facet((-7,3,7),(18,14,3),4,6,iron)
            with b.at((20,7,12),(15,0,-36)):
                lat([(0,10),(12,12),(23,10),(32,8),(49,8),(54,10),(59,9),(61,8)],[iron,slag,rust,slag,iron,rust,iron],10)
                shaft(61,61.4,6.4,void)
                shaft(61.4,61.8,3.4,light,e=1.45)
                for t in [-.6,.6]:
                    line([(11*sin(t),11,11*cos(t)),(9*sin(t),28,9*cos(t)),(8*sin(t),35,8*cos(t)),(8*sin(t),52,8*cos(t))],.66,light,5,1.25)
                for i in range(3):loop((0,21+12*i,0),10-i,10-i,1.3,iron)
            with b.at((0,0,56),(0,30,0)):
                plate([(0,-37),(31,-21),(34,-9),(5,-17),(0,-19)],0,6,steel,rim)
                rod((1,-36,3),(31,-21,3),1.4,edge)
                rack((13,-22,3),4,1.2,bronze)
    box((0,-13,44),(40,17,19),coal,4)
    for s in S:disc((s*10,-12,54),4,2,iron)
    hoop((0,-19,56),7,1.4,brass)
    start('tail',(0,68,-65))
    path([(0,0,0,6),(-3,-6,-15,5),(-7,-27,-24,3),(-12,-47,-21,2)],coal,8)
    for i in range(5):facet((-12,-40,-21),(-14+4*cos(i),-61+3*sin(i),-18+5*sin(i)),3.6,3,slag)


def tides():
    for s in S:
        leg(s,14,35)
        with flip(s):
            z=9*s
            path([(12,36,0,9),(22,24,4+z*.4,10),(19,13,z-6,7),(21,6,z,7)],ox,9)
            orb((22,24,z+2),(12,11,13),shellred,10)
            for i in range(3):
                x=14+i*7
                path([(19,12,z,5),(x,6,z+4,5),(x+1,2,z+12-i*2,2),(x+2,.2,z+21-i*4,0)],[ox,shellred,pearl])
            path([(20,13,z-4,6),(23,6,z-12,5),(24,.2,z-19,0)],ox)
            crest((22,24,z+14),8,9,4,coral,ivory)
            beads((20,16,z-1),9,10,1.34,pearl)
            for j in range(4):thorn((28,25-j*3,z),(39-j,29-j*4,z),2.2,coral)
    part('body',(0,35,0))
    shell([(27,14,12),(42,22,16),(62,29,19),(75,32,22),(80,20,15)],[ox,ox,shellred,ox],14)
    orb((0,69,-12),(38,26,22),shellred,16,0,7)
    for j in range(7):
        x=(j-3)*8
        with b.at((x,69,-12-21*sqrt(1-(x/38)**2)),(0,180-x*.98,0)):
            kite(O,6.5,20-.28*abs(x),3,ox,coral)
            for i in range(3):gem((0,2+i*4,3-.61*i),1.12,pearl)
    for i in range(5):
        w=14+i*4
        shell([(32+i*8,w,14+i),(34+i*8,w+1,15+i),(41+i*8,w-3,15+i)],[pearl if i==4 else coral,shellred],14,.82,5)
    for s in S:
        with flip(s):
            for i in range(4):
                a=20+i*12
                with b.at((0,69,-11),(0,0,-a)):
                    facet((0,21,-1),(0,35+i,0),5,6,coral)
            for i in range(3):
                path([(20,50-i*3,-10,4),(33,46-i*7,-19,4),(41-i*5,35-i*7,-19,3),(38-i*4,28-i*7,-17,0)],shellred,7)
            for i in range(4):
                with b.at((9+i*5,69+i*2,18-i*3),(0,16,-30)):
                    kite(O,5,13,3,coral,pearl)
                    orb((0,-2,3),1.72,pearl)
    disc((0,62,20),7,3,bronze)
    hoop((0,62,22),6,1,gold)
    orb((0,62,22),4,pearl)
    head(73,15)
    orb((0,4,0),(11,11,10),void,10)
    shell([(6,15,12),(8,16,13),(13,12,10),(17,6,6),(18,1,1)],[pearl,shellred,coral,shellred],12,.82,2)
    for s in S:
        with flip(s):
            rod((1,2,10),(8,4,8),.78,light,6,1.14)
            plate([(0,0),(9,2),(8,-5),(0,-9)],8,4,shellred,ivory)
            branch((7,10,1),(15,24,-4),1.7,coral)
            hoop((10,-2,3),3,.77,gold)
    for s in S:
        arm(s,39,68+s*3,1)
        with flip(s):
            path([(0,3,0,10),(3,-12,-3,9),(7,-25,1,8),(8,-35,10,6)],ox,9)
            orb((1,1,0),(16,15,18),shellred,12,0,6)
            for i in range(6):
                a=i*.52;x=15*cos(a);z=17*sin(a)
                facet((x*.7,6,z*.7),(x*1.5,15,z*1.37),4,5,coral)
                orb((x,1,z),1.9,pearl,7,0,3)
            for j in range(2):
                collar(5,-13-5*j,-2,11,12,5,coral,10)
            if s<0:
                orb((7,-29,5),(11,13,12),shellred,10)
                for i in range(4):
                    with b.at((7,-40,14-i*3)):
                        path([(0,5,0,4),(6,0,0,3.1),(5,-6,0,2.6),(-1,-9,0,.4)],[shellred,coral,pearl])
                path([(5,-30,9,5),(-1,-39,11,4),(-2,-44,11,3),(4,-49,11,0)],coral)
            else:
                disc((8,-30,7),13,19,bronze,12)
                wheel((8,-30,18),24,2.4,3.75,shellred)
                for i,t in enumerate(angles(12)):
                    a=8+24*sin(t);d=-30+24*cos(t)
                    orb((a,d,21),2.8,pearl,7,0,3)
                    if i<5:branch((a,d,17),(a+7,d+9,19),1.34,coral)
                hoop((8,-30,19),17,1.2,brass,18)
        if s<0:grip((-7,-43,11),.53,81,-18)
def bishop():
    start('eye',(0,74,4))
    orb(O,(15,17,11),plum,16,0,7)
    for s in S:
        with flip(s):
            plate([(0,6),(11,0),(13,14),(0,30)],4,6,violet,dust)
            line([(0,28,8),(12,14,8),(9,4,8)],.77,gold)
            path([(9,7,0,1.1),(18,18,-1,1),(24,22,-3,.66),(32,23,-4,.1)],dust)
            for i in range(7):thorn((13+i*2,12+i*1.74,0),(15+i*2,20+i,-2),.76,dust)
            for i in range(4):
                with b.at((8+i*2,-7+i*3,7-i),(0,0,30)):
                    kite(O,2.85,13,2,lilac,dust)
    for r,z,c in [(11,9,brass),(9,11,void),(6,12,dust)]:hoop((0,0,z),(r,r*.82),1.5,c,18)
    orb((0,0,10),(8,6,5),void,12)
    orb((0,0,14),(2.34,5.1,2),light,10,1.27)
    jewel((0,17,7.4),2,5,1,gold,brass)
    start('ring',(0,74,-41))
    for r,t,c in [(36,1.62,bronze),(39,.86,brass),(33,.55,lilac)]:hoop(O,r,t,c,36)
    for i in range(13):
        with b.at(r=(0,0,i*360/13)):
            kite((0,36,0),4,6,2,violet,gold)
            rod((0,37,0),(0,43,0),1,gold)
            with b.at((0,46,0)):
                lantern(.52,i==0)
    start('veil',(0,67,0))
    shell([(-54,12,8,0,-2),(-26,9,8),(-8,16,10),(3,10,8)],plum,11)
    for s in S:
        with flip(s):
            cloth((9,1,3),20,56,violet,7,-5,12,.23,dust)
            for j in range(2):
                # Veins over curved, folded wing cases
                with b.at((5,0,7-j*9),(0,j*27,j*22-9)):
                    rows=[(-60+j*13,1,1,21,-11),(-46+j*11,9,4,19,-6),(-25,14,6,15,0),(-9,16,7,13,0),(2,12,6,9,0),(6,4,3,7,0)]
                    shell(rows,[plum,violet,lilac,violet,dust],12)
                    for a in np.linspace(-1.33,1.33,6):
                        line([(x+w*sin(a),y,z+d*cos(a)) for y,w,d,x,z in rows],.49,dust,4)
                    with b.at((15,-21,6)):
                        for r,c in [(9,plum),(7,dust),(5,void)]:
                            disc((0,0,1-r*.14),r,1,c,10)
                        jewel((0,0,1),1.1,4,.63,gold)
                    for i in range(5):gem((8+i*4,-34+2*sin(i),2.5),1.42,dust)
            for i in range(3):
                line([(4,0,8),(12,-6,15),(20,-20-i*6,17),(9,-40-i*5,10),(6,-53-i*4,4)],.45,brass)
                gem((6,-53-i*4,4),(1.35,4,1.35),gold)
    cloth((0,0,13),9,50,lilac,0,3,8,.08,gold)
    for y in range(-9,-44,-9):kite((0,y,17),3,5,1.3,gold,plum)


def smith():
    for s in S:
        leg(s,9,40)
        with flip(s):
            z=-s*6
            shell([(0,8,13,14,z+3),(2,8,13,14,z+3),(6,8,12,14,z+4),(9,6,7,14,z),(18,6,6,13,z),(26,7,7,12,z*.7),(34,9,9,10,z*.5),(43,8,8,9,0)],[void,slag,leather,ashcloth,leather,coal,ashcloth],12,.56)
            box((14,4,z+11),(15,7,10),slag,2)
            for i in range(3):
                collar(13,10+4*i,z,7,7,2,bronze if i==1 else coal)
                rack((14,4+i*.5,z+16),4,.73,bronze)
            crest((12,22,z+6),6,7,4,slag,rust)
            cloth((10,42,10),17,24-s*4,leather,5,z+3,10,.14,ashcloth)
    part('body',(0,40,0))
    shell([(33,15,12),(42,20,14),(55,20,16),(70,24,17,0,2),(79,23,15),(84,14,11)],[coal,ashcloth,leather,coal,slag],16,.68)
    for x in (-14,14):
        line([(x,48,12),(x,74,15),(x,84,0),(x,76,-13),(-x,43,-13)],2.1,hide,7)
        for j in range(4):disc((x,52+6*j,15.4),.93,1.6,bronze)
    cloth((0,56,16),33,27,leather,3,3,19,.17,hide)
    cloth((-7,49,16),22,26,coal,-4,3,13,.22)
    collar(0,48,0,22,18,5,leather,16,.64)
    box((0,48,18),(10,6,2),bronze,1)
    # kiln
    with b.at((0,66,17)):
        plate([(-13,-11),(-13,5),(-9,11),(9,11),(13,5),(13,-11)],0,9,slag,iron)
        plate([(-10,-9),(-10,4),(-7,8),(7,8),(10,4),(10,-9)],5,1.2,void,rust)
        for j in range(5):
            x=j*3.7-7.4
            box((x,-1,5.9),(1.55,11-abs(x)*.55,.55),light,e=1.25)
            box((x,-6,6.4),(1.75,4,.62),red,e=.88)
        for y in [-6,1,6]:box((0,y,6.67),(21,1.35,1.42),iron,.31)
        for s in S:
            for y in [-7,0,6]:disc((s*11,y,5),.74,1.5,brass)
            box((s*13,0,3),(2.2,8,4),rust,.51)
        hoop((9,-5,8),2.7,.8,bronze)
    for x in [-12,-4,5,12]:
        with b.at((x,79,-10),(rng.uniform(-24,-5),0,-x)):
            h=rng.uniform(11,21)
            lat([(0,4),(h-4,4),(h-3,5),(h,5)],[slag,iron,rust])
            shaft(h,h+.25,3.6,void)
            shaft(h+.27,h+.32,1.7,red,e=.83)
    head(82,7,2)
    shell([(-3,6,5),(3,7,7),(12,7,7),(16,4,4)],[iron,coal,slag],10,.66)
    plate([(-8,11),(8,11),(6,-1),(0,-4),(-6,-1)],7,4,iron,rust)
    box((0,6,9),(11,4,1.42),void,.6)
    box((0,6,9.8),(8,1,.6),light,e=1.08)
    rack((0,0,9),4,.72,bronze)
    for s in S:
        arm(s,31,75-s*3,0)
        with flip(s):
            path([(0,3,0,8),(2,-7,-1,10),(5,-17,-4,7),(6,-23,-1,7),(5,-31,6,5)],coal,12)
            orb((1,0,0),(10,11,12),slag,11,0,5)
            for j in range(3):collar(2,-7-3*j,-1,10-j,10-j,2.5,ox)
            with b.at((6,-29,5),(-38,0,0)):
                shell([(-8,6,6),(-5,7,7),(5,9,9),(8,10,10)],[bronze,leather,hide],11)
                for a in radial(8):
                    with b.at(r=(0,a,0)):
                        box((0,0,7.7),(4,12,1.35),iron,.46,(10,0,0))
                        disc((0,4,9),.88,1,bronze,7)
            knuckles((5,-38,12),1,1.61,coal,slag)
        if s<0:grip((-5,-38,12),.75,78,-21)
        else:
            for i in S:
                path([(2,-37,3+i*3,1.4),(12,-41,22-i*2,1.7),(20,-44,31-i*5,1.7),(23,-52,32-i*5,1.3),(24,-55,30-i*2,1)],iron,7)
            rod((5,-40,16),(13,-40,16),2,brass)
def tuned():
    for s in S:
        leg(s,4,51)
        with flip(s):
            z=s*4
            shell([(0,2.5,5,7,z),(3,3.6,5,7,z),(8,3.2,4,7,z),(24,1.7,2,6,z),(32,4,4,5,z),(40,3.3,4,4,z*.5),(52,5,5,4,0)],[iron,jet,jet,glass,jet,iron],6,.8)
            for i in range(3):
                x=4+i*3
                facet((x,8,z),(x,0,z+11-abs(i-1)*3),1.6,2,jet)
                facet((x,30,z+2),(x,8,z+2),1.7,1.6,glass if i==1 else steel)
            collar(5,30,z,4.4,4.4,1.37,ice,8)
            for j in range(3):
                facet((6+j,49,z+3),(5+j*2,32+j*2,z+5),2.45,1.75,jet)
    part('body',(0,51,0))
    shell([(43,4,4),(51,10,7),(59,5,4),(66,4,4),(75,15,7),(80,8,5)],[jet,iron,jet,jet,steel],8)
    for s in S:
        with flip(s):
            for i in range(6):
                y=57+i*3.5;w=6+i*1.6
                path([(0,y-3,5,1.35),(w,y+3,2,2),(w,y+4,-4,1.7),(0,y,-6,1.1)],[glass,iron,jet],5)
            for i in range(6):
                x=3+i*1.66
                with b.at((x,67,-4-i),(0,0,-8-i*6)):
                    h=28-i*1.7
                    facet(O,(0,h,0),1.34,1.7,glass if i%2 else ice)
                    shaft(4,7,2.32,bronze,7)
                    shaft(7,8,2,edge,7)
    for i in range(6):collar(0,52+i*2,0,5.5,5.6,.81,steel,8)
    kite((0,73,7),5,9,2,iron,ice)
    jewel((0,73,9),1.6,4,.87,light)
    head(79,0)
    path([(-6,21,0,2.45),(-6,6,0,2.5),(-4,3,0,2.5),(0,2,0,2.5),(4,3,0,2.5),(6,6,0,2.5),(6,21,0,2.45)],jet,8)
    for s in S:
        for y in (8,17,20):collar(s*6,y,0,2.88,2.88,1.4,ice,8)
        rod((s*4.1,6,0),(s*4.1,20,0),.48,light,6,1.06)
    gem((0,8,0),(2,5,2),glass,0,8)
    jewel((0,8,1),.83,2,1,light)
    for s in S:
        arm(s,18,76+s*3,1)
        with flip(s):
            orb(O,5.6,jet,10)
            for i in range(5):
                t=2*pi*i/5;x=3*sin(t);z=3*cos(t)
                path([(x,1,z,1.68),(x+2,-18,z-3,1.36),(x+4,-29,z+2,1.25),(x+6,-40,z+8,.92)],glass if i%2 else jet,6)
            for j in range(4):
                collar(2,-16-j*2,-3+j*.6,5,5,1.2,[iron,ice][j%2],8)
            for j in range(5):
                facet((5,-37,7),(6+j*2,-20+j,1),2.1,2.8,glass if j==3 else jet)
            collar(6,-38,7,4,4,3,steel)
            if s>0:
                for j in range(4):
                    x=3+j*2
                    path([(x,-38,7,1.37),(x+2,-46,9,1.2),(x,-51-j,12,.93),(x-1,-54-j,17,0)], [jet,glass,ice],5)
            else:knuckles((6,-41,9),1,.93,jet,steel)
        if s<0:grip((-6,-41,9),.59,70,-17)
def doorward():
    for s in S:
        leg(s,8,39)
        with flip(s):
            z=4*s
            shell([(0,8,12,10,z+3),(2,8.5,13,10,z+4),(6,8,11,10,z+4),(11,6,7,10,z),(19,7,6,11,z),(27,7,8,10,z*.5),(41,8,9,8,0)],[wood,leather,hide,leather,iron,mail],12,.62)
            for i in range(3):
                collar(10,9+i*4,z,7.6,7.6,2.64,wood,10)
                beads((10,10+i*4,z),7.7,7.7,.88,iron,10)
            disc((10,24,z+7),6,4,iron)
            hoop((10,24,z+9),5,.85,brass)
    part('body',(0,39,0))
    shell([(29,17,14),(40,19,16),(52,16,13),(66,18,15),(76,23,18),(84,18,14),(90,11,11)], [leather,rootwood,iron,bronze,yew,weed],12)
    for i in range(20):
        a=2*pi*i/20
        with b.at((17*sin(a),81,15*cos(a)),(0,18*i,0)):
            h=rng.uniform(25,47) if cos(a)>.4 else rng.uniform(45,74)
            cloth((0,3,0),10,h,[yew,weed,peat,fern][i%4],3,11,7,.17)
            orb((0,-2,0),(8,8,7),weed if i%3 else fern,7,0,3)
            for j in range(3):facet((j,-5,3),(3+j,-14-j*3,8),2,1,yew)
    torc((0,80,1),21,23,2.2,iron,12)
    for i in range(16):
        t=i*2*pi/16
        p=np.array([22*sin(t),80-12*cos(t),1+24*cos(t)])
        rod(p,p+[sin(t)*4,1,cos(t)*4],.74,bronze)
        gem(p+[sin(t)*4,1,cos(t)*4],1.65,steel)
    head(80,13,-3)
    shell([(-1,9,9),(6,10,10),(14,9,9),(19,5,5),(23,0,0,0,-7)],[peat,yew,weed,fern],12)
    disc((0,6,8),8,6,void)
    hoop((0,6,11),8,1.5,bronze)
    for j in range(-2,3):box((j*2.6,4,11),(1.36,9-abs(j),2),iron,.42)
    box((0,7,12),(10,1.3,1),light,e=.86)
    for s in S:
        arm(s,27,71+s*3,3)
        with flip(s):
            path([(1,6,0,7),(3,-5,0,8),(5,-19,-1,5),(5,-28,8,6),(4,-33,12,4)],leather,10)
            for i in range(3):
                collar(4,-16-i*4,-1+3*i,7,9,3.6,[iron,rootwood,iron][i])
            for j in range(7):
                t=j*2*pi/7
                cloth((6*sin(t),8,7*cos(t)),9,19+4*sin(t),[weed,fern,yew][j%3],2,4,6,.24)
            knuckles((4,-35,15),1,1.28,leather,iron)
        if s<0:grip((-4,-35,15),.73,75,-9)
        else:
            with b.at((4,-27,26),(0,12,0)):
                disc(O,30,5,peat,32)
                for j in range(-4,5):
                    h=sqrt(30**2-(j*6.4)**2)
                    box((j*6.4,0,3),(6.26,2*h,3),oak if j%2 else wood,.65)
                hoop((0,0,3),30,2.3,iron,32,7)
                hoop((0,0,5),27,.86,brass,32)
                for i,t in enumerate(angles(24)):
                    disc((29*sin(t),29*cos(t),5.1),1.15,1.4,steel,7)
                for j in S:
                    box((8,j*14,5.5),(35,4,2),iron,.61)
                    rack((8,j*14,6.5),5,1.1,brass)
                    kite((-10,j*14,6),5,4,1.4,iron)
                disc(O,8,13,iron)
                disc((0,0,7),6,2,brass)
                hoop((0,-5,10),6.4,1.43,gold,16)
                orb((0,1,9),2.34,bronze)


def net(p,w,h,z,n,m):
    def point(i,j):
        u=i/n;t=j/m
        return (p[0]+w*(u-.5)*(1+.22*t),p[1]-h*t-5*sin(pi*u),p[2]+z*t+3*sin(pi*u)-(1 if p[2]>0 else -1)*w*.38*abs(2*u-1)**2)
    for sign in S:
        for i in range(-m,n+1):
            pts=[point(i+j if sign==1 else n-i-j,j) for j in range(m+1) if 0<=i+j<=n]
            if len(pts)>1:line(pts,.32,cord,4)
    for j in range(n+1):
        q=point(j,m)
        gem(q,(1.42,2.55,1.4),steel)
        thorn(q,np.add(q,(0,-rng.uniform(4,10),0)),.56,sea)
def passenger():
    for s in S:
        leg(s,3.5,51)
        with flip(s):
            z=-3*s
            path([(3,53,0,3.6),(4,42,z*.5,3),(5,30,z+3,2.1),(6,19,z,3),(7,6,z,1.65),(7,2,z+4,2.4)],bark,8)
            for i in range(4):
                x=4+i*1.82
                path([(7,5,z,1.6),(x,1.6,z+5,1.3),(x-1,.63,z+11-i,.58)],slateblue,6)
            for j in range(3):loop((6,14+3*j,z),3.2,3.2,.74,cord,10)
            cloth((4,51,4),8,28+9*s,sea,2,z+3,8,.29)
    part('body',(0,51,0))
    shell([(44,8,6),(55,7,6),(65,5,4,0,-3),(77,9,7,0,-4),(84,11,9,0,-1),(91,5,6,0,5)], [sea,slateblue,peat,sea,slateblue],10)
    for i in range(10):
        t=i*pi*.2
        with b.at((8*sin(t),78,7*cos(t)-2),(0,36*i,0)):
            cloth(O,7,rng.uniform(45,64),[sea,slateblue,blue][i%3],-4,9,6,.23)
    net((0,85,8),22,42,8,8,11)
    net((0,79,-13),25,56,-5,8,12)
    for s in S:
        for i in range(4):
            line([(s*9,80-i*9,7),(s*11,74-i*10,-2),(s*10,71-i*10,-13)],.5,cord,5)
    for j in range(6):
        with b.at((0,79+j,0),(7,0,13-j*6)):
            loop(O,13,12,.97,[cord,rope,peat][j%3],14)
    head(85,8,3)
    shell([(-3,4,4),(1,6,7),(9,6,6),(11,9,8),(13,4,5),(15,1,1)], [slateblue,void,sea,sea,slateblue],12)
    with b.at((0,9,0),(11,0,-12)):
        lat([(-1,14),(.5,15),(4,8),(5,6)],[cord,slateblue,sea],16)
        loop(O,14,14,.67,rope)
    jewel((0,5,7),.73,2.1,1,light)
    for i in range(9):
        x=i-4
        path([(x,1,6,.53),(x*1.13,-5,8,.49),(x*1.48,-rng.uniform(10,25),10,.1)],sea,4)
    for s in S:
        arm(s,14,80+s*5,1)
        with flip(s):
            path([(0,2,0,4),(1,-9,-2,3.6),(2,-23,0,2.4),(5,-37,3,3),(7,-47,6,2)],bark,8)
            cloth((0,4,3),9,34+4*s,slateblue,6,4,8,.34)
            net((1,1,5),10,26,2,4,6)
            for j in range(7):loop((6,-33-j*1.66,3+j*.42),3.3,3.4,.76,cord,9)
            if s==1:
                for i in range(4):
                    path([(7,-45,6,1.3),(5+i*1.6,-52,6,1),(6+i,-58-i,8,.72),(5+i,-61-i,12,0)],slateblue,5)
                links((8,-51,7),(9,-68,7),1.4,iron,7)
                gem((9,-70,7),(4,6,4),steel)
            else:knuckles((7,-49,6),1,.85,bark,slateblue)
        if s<0:grip((-7,-49,6),.61,83,-10)
slateblue='34444c';materials['fabric'].append(slateblue)
def berries(p,k=1):
    with b.at(p,k=k):
        for i in range(5):
            x,y=cos(i*2.4),sin(i*2.4)
            orb((x*1.6,y*1.6,0),1.14,red,6,0,3)
            gem((x*1.6,y*1.6,.97),.36,void)
def hedges():
    for s in S:
        leg(s,7,45)
        with flip(s):
            z=s*6
            path([(7,46,0,6),(9,29,3+z*.5,5),(13,17,z,4),(12,4,z,4)],peat,8)
            for i in range(5):
                x=7+i*3
                path([(11,26,z,2.1),(x,12,z-2,1.9),(x,2,z+3,1.7),(x+3,.1,z+15-i*4,0)],rootwood,6)
            with b.at((12,18,z),(0,0,10)):
                shell([(-9,5,6),(-6,6,6),(6,7,7),(8,6,6)],[bronze,iron,brass],9,.76,4)
                kite((0,0,6),4,10,2,steel,bronze)
            branch((11,23,z),(19,31,z+2),1.42,yew,True)
            for i in range(2):crest((9,30+i*6,z*.5+6),6,6,4,iron,bronze)
    part('body',(0,45,0))
    shell([(38,11,9),(45,14,9),(54,9,8),(68,17,11),(77,17,11),(83,7,7)],[rootwood,iron,bark,iron,steel],12)
    for i in range(4):
        w=11+2*i
        shell([(52+5*i,w,9+i),(54+5*i,w+.4,9+i),(60+5*i,w-1,8+i)],[bronze,iron],12,.78,4)
    for s in S:
        with flip(s):
            for j in range(4):
                branch((2,60,-5),(22+j*3,87+5*sin(j),-13-j*3),2,yew,True)
            branch((0,42,10),(13,76,12),1.66,rootwood,True)
            branch((8,57,10),(17,69,9),1.44,yew,True)
            cloth((7,47,9),12,22+s*7,yew,5,3,9,.28,bronze)
    berries((5,56,13));berries((-11,70,15),1.3)
    head(80,3)
    shell([(-4,6,6),(2,7,7),(9,7,7),(13,4,4),(14,0,0)],[rootwood,void,iron,steel],12)
    for s in S:
        with flip(s):
            plate([(0,-5),(6,1),(6,7),(0,4)],6,3,steel,bronze)
            line([(0,5,7),(6,7,6)],.57,light,5,1)
            branch((4,7,0),(9,24 if s>0 else 17,-5),1.66,rootwood,True)
            loop((0,9+s,0),7,7,.89,yew)
    berries((5,10,5),.93)
    for s in S:
        arm(s,21,75-s*3,-1)
        with flip(s):
            for i in range(7):
                t=i*2*pi/7;a=3.5*sin(t);d=3*cos(t)
                path([(a,2,d,2.8),(a+2,-15,d-2,1.9),(3-a,-24,3-d,1.6),(5+a,-36,6+d,1.35)],rootwood,5)
            for j in range(3):
                shell([(-10+j*4,9,9),(-9+j*4,9,9),(-3+j*4,7,7),(1+j*4,3,3)],[brass,iron,steel],10,.72,3)
            for i in range(4 if s>0 else 2):
                branch((1,-3,0),(16+i*3,10-i*6,3+i),2,yew,True)
            berries((10,1,5))
            with b.at((4,-27,3),(-24,0,6)):
                shell([(-7,4,5),(-6,4,5),(4,6,6),(7,8,8)],[brass,steel,iron],9)
                branch((4,2,1),(11,11,0),1.3,yew,True)
            if s>0:
                for j in range(4):branch((4+j,-33,7),(3+j*2,-46-j,11),1.54,bark)
            else:knuckles((5,-37,7),1,1.11,peat,rootwood)
        if s<0:grip((-5,-37,7),.58,73,-9)
def morning():
    for s in S:
        leg(s,5,49)
        with flip(s):
            z=-7*s
            shell([(0,4,10,9,z+5),(1,4.3,10,9,z+5),(4,4,8,9,z+4),(8,3,4,9,z),(22,4.5,5,8,z),(28,4,4,7,z),(41,6,6,5,z*.4),(50,5,5,5,0)],[void,bronze,leather,rose,leather,plum,wine],12,.75)
            facet((9,2,z+6),(9,6,z+18),3.3,3,brass)
            with b.at((8,18,z+4)):
                kite(O,3.4,12,1.7,rose,dawn)
                kite((0,2,1.4),1,8,.7,gold)
            for i in range(4):
                collar(8,23+i*1.5,z,5,5.5,1.02,brass if i%2 else rose,10)
            for i in range(3):
                with b.at((6,36+i*5,z*.45),(0,0,7)):
                    shell([(-4,6.5,7),(-3,6.8,7),(3,6,6)],[dawn,bronze],10,.7,2.4)
            cloth((6,48,8),9,17+s*4,wine,3,z+.4,8,.11,gold)
    part('body',(0,49,0))
    shell([(43,9,7),(49,12,9),(57,8,6),(68,10,8),(76,15,10),(81,11,8),(85,6,6)],[plum,bronze,wine,rose,dawn,bronze],14)
    for j in range(5):
        shell([(51+j*4,10+j*.73,8+j*.5),(52+j*4,10.3+j*.73,8+j*.5),(57+j*4,9+j*.73,7.4+j*.5)],[dawn,rose],14,.78,3)
    for s in S:
        with flip(s):
            for j in range(5):
                with b.at((3+j*2.5,72+j*.89,10-j*.93),(0,14,-43)):
                    kite(O,2.6,7-j*.34,1.2,rose,gold)
    disc((0,71,11),4,3,brass)
    jewel((0,71,13),2.4,2.4,1.23,light)
    for j in range(3):
        cloth((3+j*3,81-j*2,-6),17-j*3,62-j*7,[wine,plum,red][j],26+j*4,-26+j,10,.16,gold if j==0 else None)
    with b.at((0,84,-8)):
        disc(O,18,2,brass,36)
        for j in [6,12,17]:hoop((0,0,-1.1),j,.46,bronze,24,4)
        for a in radial(12):
            with b.at(r=(0,0,a)):kite((0,11,-1.36),1.27,5,.7,gold,bronze)
        for r,c in [(18,gold),(16,bronze),(13,sun),(9,gold)]:hoop((0,0,1),r,.56,c,32)
        for a in radial(24):
            with b.at(r=(0,0,a)):
                kite((0,14,1),1.34,5 if a%3 else 8,1,sun if a%2 else gold)
                gem((0,10,1),.64,bronze)
    head(82,3)
    shell([(-1,4,5),(5,5,6),(11,5,5),(15,2,3),(17,0,0)],[bronze,void,rose,gold],14)
    for s in S:
        with flip(s):
            plate([(0,0),(4,1),(5,7),(0,5)],5,2.3,rose,gold)
            rod((.43,6,6),(5,8,4),.43,light,5,1.3)
            facet((4,5,0),(9,15,-4),2,1.3,dawn)
            links((5,6,0),(6,-2,0),.87,gold,4)
    kite((0,9,6),1.42,7,1,sun)
    for s in S:
        arm(s,18,76+s*2,1)
        with flip(s):
            path([(0,0,0,5),(1,-8,0,4.3),(3,-17,-3,3.4),(4,-24,2,4),(5,-31,8,2.73)],plum,10)
            orb((0,0,0),(7,7,8),rose,12,0,5)
            for j in range(4):
                with b.at((3+j,1-j*2,3),(0,17,-44)):
                    kite(O,3,10-j,1.6,dawn,gold)
            with b.at((4,-24,2),(-39,0,5)):
                shell([(-9,3,3),(-8,3.3,3.3),(4,5,5),(7,4.5,4.5)],[gold,rose,bronze],12)
                for i in range(4):collar(0,-6+i*3,0,3.8+i*.51,3.8+i*.51,1,gold,10)
            if s>0:
                cloth((2,3,-6),13,59,wine,17,-8,11,.17,gold)
                orb((6,-34,10),(3.6,5,3.6),bronze)
                for j in range(4):
                    path([(6,-34,13-j*2,1.14),(9,-39,14-j*2,1),(8,-43,16-j*2,.88),(6,-44,17-j*2,.3)],rose,6)
            else:knuckles((5,-34,10),1,1,bronze,rose)
        if s<0:grip((-5,-34,10),.75,58,-24)
builders=[kings,quarry,moor,bog,temple,tides,bishop,smith,bull,tuned,doorward,passenger,hedges,morning]


def use(key):
    global b
    b=parts[key][0];b.M=np.eye(4)
def enrich():
    # Secondary shapes. Restore absolute local frames for each part.
    if who=='crown':
        use('body')
        with b.at((0,47,10)):
            disc(O,5,2,brass)
            hoop((0,0,1),4,.7,gold)
            crest((0,0,2),2,3,1,wine,gold)
        for s in S:
            for j in range(3):
                with b.at((s*(8+2*j),48+j*5,7-j),(0,s*30,-s*15)):
                    box(O,(5,3,1),bronze,.46)
                    rack((0,0,.5),3,.52,gold)
            use('leg_'+lr(s))
            with flip(s):
                hoop((8,26,s*2.8+7.6),3.3,.53,gold)
                for i in range(3):rack((8,32+i*4,8+s*2.12),4,.67,brass)
            use('body')
        use('head')
        with b.at((0,84,1)):
            for s in S:
                with flip(s):
                    for i in range(4):
                        line([(1+i,4+i*.23,6.7),(1+i*.78,1+i*.5,6.7)],.19,void)
                    hoop((s*6,6,0),2,.64,gold,12,5,ang=(0,90,0))
            jewel((0,11,5.7),1,1.64,.84,wine,gold)
    if who=='titan':
        for s in S:
            use('leg_'+lr(s))
            with flip(s):
                stoneblock((14,24,4*s),(21,14,19),slab)
                for j in range(3):
                    stoneblock((11+j*7,4,17-j-6*s),(5,4,4),shale)
                for j in range(5):
                    x=10+j*3
                    line([(x,13,-6*s+10),(x+1,16,-6*s+11),(x-1,18,-6*s+10)],.41,shale,4)
            use('arm_'+lr(s))
            with b.at(parts['arm_'+lr(s)][1]),flip(s):
                for j in range(4):
                    stoneblock((12,-47,18-j*5.6),(8,6,6),shale,(0,0,13))
                for j in [-24,-38]:
                    with b.at((5,j,16 if j==-24 else 20)):
                        box(O,(9,5,2),bronze,.6)
                        rack((0,0,1),3,.93,brass)
                for j in range(4):
                    line([(-6+j*5,-1,15),(-5+j*5,-5,16),(-6+j*5,-8,15)],.68,shale)
                stoneblock((2,-32,14),(10,8,4),shale,(0,0,-14))
                for i in range(3):stoneblock((4+3*i,14+i,-5),(8,10,13),slab)
        use('body')
        for j in range(9):
            x=rng.uniform(-19,19)
            y=rng.uniform(44,72)
            line([(x,y,18),(x+3,y+4,20),(x+1,y+5,20),(x+6,y+10,19)],.58,shale)
        for j in range(4):
            stoneblock((-16+j*9,81,-9),(13,11,16),slab)
        use('head')
        for s in S:
            with b.at((-4,78,15)),flip(s):
                stoneblock((10,0,4),(5,9,9),slab)
                line([(7,2,11),(4,3,13),(1,3,13)],.74,bronze)
        with b.at((-4,78,15)):
            rack((0,7,11),4,1.1,shale)
    if who=='iron':
        use('body')
        cloth((0,53,8),12,39,wine,-5,6,11,.27,ox)
        for s in S:
            with flip(s):
                for j in range(6):
                    h=66+j*2
                    line([(4,h,0),(16+j*2,h+8,-10),(29+j*3,h+12+3*sin(j),-14)],.46,steel)
                    berries((18+j*2,h+9,-11),.65)
                for j in range(4):rack((6,54+j*4,7+j),3,.53,brass)
            use('leg_'+lr(s))
            with flip(s):
                for j in range(4):
                    line([(4,8+j*4,s*7),(8,11+j*4,s*7+4),(12,14+j*4,s*7)],.69,leather)
            use('body')
        use('head')
        with b.at((0,80,9)):
            for a in radial(12):
                with b.at(r=(0,a,0)):
                    gem((0,8,8),.67,brass)
                    thorn((0,9,6),(0,13,7),.91,ox)
            cloth((0,4,-3),8,25,wine,11,-12,7,.21)
    if who=='fen':
        use('body')
        for s in S:
            with flip(s):
                branch((3,65,17),(10,51,20),1.3,peat,True)
                for i in range(3):
                    with b.at((8+i*3,47,19-i)):
                        hoop(O,2.7,.73,brass)
                        facet((0,-3,0),(1,-12-i*2,1),1.8,2,ivory)
    if who=='jade':
        for s in S:
            for f in [True,False]:
                use('leg_'+('f' if f else 'b')+lr(s))
                x=23 if f else 20;z=40 if f else -51;y=68 if f else 64
                lead=14*s*(1 if f else -.7)
                k=z+(-9 if f else 17)+lead*.46
                a=z+(6 if f else -13)+lead
                with flip(s):
                    for i in range(4):
                        line([(x+11,57,z+8-i*4),(x+13,43,k+5-i*3),(x+11,33,(a+k)*.5+6-i*3),(x+11,19,a+6-i*3)],[1.54,1.19,1.15,.68],[weed,fern,yew,weed][i],7)
                    with b.at((x+12,38,k),(0,90,0)):
                        kite(O,9,14,3,jade,gold)
                        kite((0,1,2),4,8,2,jet,jade2)
                    beads((x+6,15,a-2),9,10,1.26,gold,12)
                    for j in range(4):
                        with b.at((x-2+j*6,7,a+13),(-45,0,0)):
                            kite(O,2.7,5,1.3,jade,brass)
                    with b.at((x+14,y+6,z),(0,90,0)):
                        for i in radial(10):
                            with b.at(r=(0,0,i)):
                                kite((0,14,0),2.1,3.7,1,jade2,gold)
            use('head')
            with b.at((0,66,56)),flip(s):
                for j in range(4):
                    line([(10+j*2,15,24),(14+j*2,11,24),(16+j*2,5,24)],.49,brass)
                hoop((21,18,14),3,.72,gold)
                for j in range(3):gem((3+j*3,-5,41),.89,jet)
                loop((10,-11,37),3.5,3.5,.85,gold,12)
        use('body')
        for j in range(5):
            with b.at((0,65,12+7*j),(90,0,0)):
                loop(O,24+j,24+j,.96,weed if j!=3 else gold)
    if who=='halcyon':
        for s in S:
            use('leg_'+lr(s))
            with flip(s):
                for i in range(3):
                    x=14+i*7
                    with b.at((x,7,s*9+6),(-26,0,0)):
                        kite(O,3.8,6,2,shellred,coral)
                for i in range(4):orb((18+i*2,27,s*9+16),1,pearl)
                loop((21,11,s*9),10,10,1.11,bronze)
            use('arm_'+lr(s))
            with b.at(parts['arm_'+lr(s)][1]),flip(s):
                for j in range(5):
                    t=j*.67
                    with b.at((14*cos(t),4,16*sin(t)),(0,90-np.degrees(t),0)):
                        kite(O,4,7,1.6,shellred,coral)
                        for i in range(3):gem((0,-3+i*2,1.5),.7,pearl)
                    branch((12*cos(t),6,11*sin(t)),(17*cos(t),19+4*cos(t),17*sin(t)),1.54,coral)
                for j in range(2):beads((6,-13-j*5,-2),11,12,1.1,brass)
            use('body')
            with flip(s):
                for j in range(5):
                    line([(2,33+j*8,16+j),(7+j*3,38+j*8,14+j),(12+j*3,40+j*8,12)],.65,ox)
                for i in range(3):branch((12+i*4,85,-10),(15+i*6,99-i*3,-11),2,coral)
                for j in range(8):gem((4+j*3,64+j*.85,21-j*.9),1.2,pearl)
        use('head')
        with b.at((0,73,15)):
            beads((0,7,0),15,12,1,pearl,18,2)
            for s in S:
                with flip(s):
                    for j in range(4):thorn((3+j*2,11,8),(4+j*2,19-j,7),1.4,coral)
    if who=='dusk':
        use('ring')
        with b.at((0,74,-41)):
            for i in range(13):
                with b.at(r=(0,0,i*360/13)):
                    hoop((0,46,0),(5,6.6),.64,brass,13,4)
                    gem((0,39,1),1,pearl)
                    kite((8.4,35,0),2,6,1.5,brass,dust)
        use('veil')
        with b.at((0,67,0)):
            for s in S:
                with flip(s):
                    with b.at((5,0,7),(0,0,-9)):
                        for i in range(5):
                            with b.at((6+i*4,-14+cos(i),6)):
                                kite(O,1.37,3,.72,plum,dust)
                        for r,c in [(10,brass),(5.6,gold)]:hoop((15,-21,6),r,.53,c,17)
                        for j in range(6):
                            with b.at((10+j*3,-41+3*sin(j),-1)):
                                kite(O,1.57,6,1,plum,dust)
                                gem((0,0,1),.89,ivory)
                    for j in range(4):
                        line([(j,1,10),(9+j*2,-3,13),(22+j*2,-21,13),(26+j*2,-40,8),(17+j*3,-64+j,2)],.51,dust)
                        gem((17+j*3,-64+j,2),(1,3,1),brass)
        use('eye')
        with b.at((0,74,4)):
            for t in angles(18):orb((11*cos(t),9*sin(t),11),.86,pearl,6,0,3)


    if who=='ember':
        use('head')
        with b.at((2,82,7)):
            for s in S:
                with flip(s):
                    disc((6,8,9),.93,1,brass)
                    for i in range(4):box((1.5+i,1,9),( .44,3,.7),void,.18,(0,0,-9))
                    with b.at((7,6,1),(0,90,0)):
                        disc(O,4,3,iron)
                        hoop((0,0,2),3.1,.63,bronze)
            collar(0,12,0,8,8,2,iron)
        use('body')
        for x in (-12,-4,5,12):loop((x,83,-11),4.4,4.4,1.25,iron,10)
        for s in S:
            with flip(s):
                for j in range(7):
                    line([(10,53-j*3,18),(13,51-j*3,18)],.41,cord)
                    disc((16,66-j*3,12),1.14,2,bronze)
            use('arm_'+lr(s))
            with b.at(parts['arm_'+lr(s)][1]),flip(s):
                for i in range(4):
                    with b.at((6,1,8-i*3),(0,45,-19)):
                        stoneblock(O,(6,10,5),slag)
                        rod((-1,3,2),(-2,0,3),.3,red,4,.68)
                loop((1,-6,0),10,11,1.1,iron)
                beads((1,-6,0),10,11,.86,bronze)
            use('body')
        for i in range(5):
            x=-13+i*6
            facet((x,52,18),(x+2,36,20),1.31,1.1,ashcloth)
    if who=='cinder':
        for s in S:
            for f in [True,False]:
                use('leg_'+('f' if f else 'b')+lr(s))
                x=28 if f else 24;z=38 if f else -46;y=67 if f else 61
                a=z+s*9+(4 if f else -5)
                with flip(s):
                    with b.at((x+19,y,z),(0,90,0)):
                        for t in angles(8):disc((10*cos(t),10*sin(t),5),1.42,2,brass,6)
                        hoop((0,0,4),6,1.22,bronze,10)
                        for j in range(3):
                            box((0,5-j*5,6),(11,2,2),coal,.5)
                    for j in range(2):beads((x+4,17+j*12,a),11+j*2,13+j*2,1.55,bronze,10)
                    for j in range(3):
                        facet((x+10,48,z-j*4),(x+21,32,a-j*5),4,4,slag)
            use('body')
            with flip(s):
                for j in range(5):
                    stoneblock((20,93,42-14*j),(18,23-j*3,17),slag,(4,0,-20))
                    thorn((23,95,42-14*j),(32,111-4*j,38-14*j),4.3,iron,7)
                for j in range(5):
                    with b.at((30,62,-50+j*9),(0,90,0)):
                        kite(O,6,19,6,slag,iron)
            use('head')
            with b.at((0,57,61)),flip(s):
                for j in range(4):
                    line([(11,7-j*2,44),(19,11-j*2,40),(31,14-j*3,32)],1.16,iron)
                with b.at((20,7,12),(15,0,-36)):
                    for j in range(3):beads((0,15+j*18,0),11-j,11-j,1.24,bronze,9)
                    loop((0,59,0),8,8,1.5,iron,12)
    if who=='glimmer':
        for s in S:
            use('leg_'+lr(s))
            with flip(s):
                for j in range(4):
                    x=4+j*1.8
                    line([(x,43,3),(x,32,4*s+2),(x+1,10,4*s+3)],.43,steel)
                for j in range(5):
                    collar(6,11+j*2,4*s,3.5,3.5,.83,iron,8)
                with b.at((5,30,s*4+4)):
                    hoop(O,3.6,.53,brass)
                    gem(O,(1.66,4,1.5),glass,0,7)
            use('arm_'+lr(s))
            with b.at(parts['arm_'+lr(s)][1]),flip(s):
                for i in range(5):
                    with b.at((2,-1,-3+i*1.6),(0,0,-34-i*7)):
                        h=19-i*2
                        facet(O,(0,h,0),1.44,2,glass if i%2 else jet)
                        for y in (4,6):shaft(y,y+1,2,brass,7)
                for i in range(3):loop((1,-7-i*2,-1),5,5,.63,brass,12)
                with b.at((1,0,4)):
                    disc(O,5.7,2,iron)
                    hoop((0,0,1),4,.67,ice)
                    kite((0,0,2),2,5,1,glass)
            use('body')
            with flip(s):
                for i in range(5):
                    x=4+i*2
                    facet((x,56,-2),(x+4,33+i*2,-6),1.85,2,jet)
                    line([(x,55,1),(x+1,49,1),(x+4,37+i*2,-4)],.44,glass)
                for i in range(6):
                    with b.at((3+i*1.66,67,-4-i),(0,0,-8-i*6)):
                        shaft(19-i*1.5,20-i*1.5,1.43,brass,6)
                        rod((0,7,1.23),(0,21-i*1.57,1.23),.29,glass,5,.45)
        use('head')
        with b.at((0,79,0)):
            for s in S:
                for i in range(6):collar(s*6,9+i*1.3,0,2.64,2.64,.57,steel,8)
            hoop((0,9,0),(3.6,6),.42,brass,16)
    if who=='hollow':
        use('arm_l')
        with b.at(parts['arm_l'][1]),b.at((4,-27,26),(0,12,0)):
            for j in S:
                for i in range(3):
                    line([(17-j*2,14*j,6),(12,18*j,6),(4+i*3,22*j,5)],.72,bronze)
            box((-15,0,5),(6,9,2),bronze,.81)
            disc((-15,1,6.1),1.64,1,void)
            box((-15,-1,6.1),(1.36,3,1),void)
    if who=='grey':
        use('head')
        with b.at((3,85,8)),b.at((0,9,0),(11,0,-12)):
            for t in angles(21):
                line([(5*sin(t),5,5*cos(t)),(14*sin(t),.75,14*cos(t))],.31,cord,4)
                if cos(t)<0:thorn((14*sin(t),0,14*cos(t)),(14*sin(t),-rng.uniform(4,17),14*cos(t)),.63,sea)
        use('body')
        for s in S:
            with flip(s):
                for j in range(4):
                    with b.at((9,73-j*6,9+j)):
                        hoop(O,2.76,.63,bronze)
                        gem((0,-3,0),1.6,stone)
    if who=='fold':
        use('body')
        for s in S:
            with flip(s):
                for j in range(6):
                    thorn((9,71,5),(22+j*2,92-5*j,1),1.36,rootwood)
                    thorn((5,56,9),(14,62+j*3,14),1.3,yew)
            use('leg_'+lr(s))
            with flip(s):
                for j in range(3):
                    with b.at((12,18,s*6),(0,0,10)):
                        loop((0,j*4-4,0),6.5,7,.67,peat,10)
                berries((16,24,s*6+5),.77)
            use('body')
        use('head')
        with b.at((0,80,3)):
            for j in range(5):box((-2+j,-.4,7.5),(.52,4,.8),void,.22)
    if who=='last':
        for s in S:
            use('arm_'+lr(s))
            with b.at(parts['arm_'+lr(s)][1]),flip(s):
                for i in range(3):
                    with b.at((0,2-i*3,0),(0,0,18)):
                        shell([(-2,8,9),(-1,8.6,9.3),(3,7,8)],[gold,rose],12,.81,2)
                        beads((0,-1,0),8.5,9,.45,sun,12,2)
                for i in range(3):
                    facet((2,1,-2),(8+i*4,13-i*2,-6),2.52,2,rose)
            use('body')
            with flip(s):
                for j in range(5):
                    line([(1,50+4*j,8+j*.5),(8,54+4*j,6.6+j*.5),(10+j,54+4*j,0)],.41,brass)
                for j in range(4):
                    with b.at((6+j,51,-2-j*2),(0,0,18)):
                        kite(O,4,10,2,rose,gold)
        use('head')
        with b.at((0,82,3)):
            collar(0,10,0,5.3,6,1.36,brass)
            for j in range(7):
                with b.at((0,10,0),(0,25*j-75,0)):gem((0,0,6),.76,sun)


def chisel():
    # Routed grooves in the biggest exposed faces. Keep narrow slivers
    # just above the plane, with a pale lip on the down-light side.
    if who=='titan':
        for s in S:
            use('arm_'+lr(s))
            with b.at(parts['arm_'+lr(s)][1]),flip(s):
                for j in range(3):
                    with b.at((14,3-j*3,0),(0,90,0)):
                        box(O,(22,1.35,2),bronze,.51)
                        rack((0,0,1),5,1.18,brass)
        use('body')
        for i in range(2):
            with b.at((-10,35+i*4,19),(0,-15,0)):
                box(O,(11,4,2),bronze,.51)
                rack((0,0,1),4,1,brass)
    if who=='halcyon':
        for s in S:
            use('arm_'+lr(s))
            with b.at(parts['arm_'+lr(s)][1]),flip(s):
                for i in range(7):
                    x=2+i*1.8
                    path([(x,8,11,1),(x+3,14,13,1.2),(x+1,19+sin(i)*3,12,.94),(x+3,20+sin(i)*3,12,0)],coral,6)
                    orb((x+1,18+sin(i)*3,12),1.31,pearl,6,0,3)
    if who=='glimmer':
        use('body')
        for s in S:
            with flip(s):
                for j in range(4):
                    x=5+2*j
                    for i in range(3):collar(x,45-i*3,-4,2.3,2.3,.77,brass,8)
                line([(2,73,7),(7,78,7),(11,78,6),(14,75,4)],.67,ice)
    if who=='jade':
        use('tail')
        with b.at((0,65,-64)):
            for i in range(4):
                with b.at((31+i,35+5*i,-70),(0,0,-18)):
                    collar(0,0,0,5.6,5.6,2.4,[jade,gold][i%2])
            for j in range(3):facet((33,52,-61),(24+7*j,70+j*3,-55),3.5,3,jade)
    if who in ('crown','last','ember'):
        use('body')
        for s in S:
            with flip(s):
                for i in range(4):
                    y=54+i*4;w=10+i
                    if who=='ember':w=19
                    with b.at((w,y,2),(0,90,0)):
                        box(O,(8,2,1),bronze,.46)
                        rack((0,0,.5),3,.62,brass)
    n=sum(count(o.k) for o,p in parts.values())
    pool=[]
    for tag,(obj,p) in parts.items():
        t,c,v=combined(obj)
        if tag=='arm_r':t=t[:cut]
        area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)
        for i in np.where((area>6)&(v[:len(t),0,1]==0))[0]:
            pool.append((area[i]*rng.uniform(.25,1),tag,t[i],c[i,0,:3],int(v[i,0,0])))
    for _,tag,t,col,m in sorted(pool,key=lambda r:-r[0])[:max(0,min(400,(14200-n)//4))]:
        use(tag)
        a,d,f=t
        u=norm(np.cross(d-a,f-a))
        q=np.array([(.64,.2,.16),(.27,.49,.24),(.08,.71,.21),(.28,.46,.26),(.25,.5,.25)])@t+u*.055
        v=q[[0,1,2,3,4]]
        for i,j in [(0,1),(1,2),(2,3),(3,0)]:
            face=np.array([v[i],v[j],v[4]+.025*u])
            if np.cross(face[1]-face[0],face[2]-face[0])@u<0:face=face[::-1]
            b.tri([face],None,None,m,np.clip(col*(.38 if i<2 else 1.47),0,.745))


if 'second' in args:trial(names,builders)

# Low meshes are built as continuous closed masses with a small number
# of separately modelled identifying features. No triangles sampled away.
def local_frame(p):return b.at(p)
def proxies(total):
    global b
    def at(tag):
        global b
        b=parts[tag][0];b.M=np.eye(4);b.cur=b.farv
        return parts[tag][1]
    def lowhead(w,h,d,c):
        p=at('head')
        with b.at(p):
            shell([(-3,w*.68,d*.7),(2,w,d),(h*.69,w,d),(h,w*.52,d*.52)],c,8)
            box((0,h*.4,d),(w*1.49,1.45,1.4),light,e=1.1)
    if who in beasts:
        cat=who=='jade';c=jade if cat else slag
        at('body')
        path([(0,65,-73,15),(0,65,-52,24 if cat else 34),(0,60,-11,19 if cat else 36),(0,68,34,30 if cat else 45),(0,65,62,21 if cat else 34)],jet if cat else coal,9)
        for i in range(4):
            with b.at((0,64,18*i-5),(90,0,0)):
                w=([19,24,30,26] if cat else [37,41,45,38])[i]
                lat([(-7,w),(6,w+1.5)],c,8)
        for s in S:
            for f in [True,False]:
                x,y,z=at('leg_'+('f' if f else 'b')+lr(s));x=abs(x)
                a=z+((6 if f else -13)+14*s*(1 if f else -.7) if cat else s*9+(4 if f else -5))
                with flip(s):
                    k=z+((-9 if f else 17)+s*(6 if f else -4) if cat else (-3 if f else 8))
                    shell([(0,10,14,x+6,a+6),(8,12,15,x+6,a+6),(17,8,8,x+5,a),(39,10,11,x+3,k),(y-4,15,17,x,z),(y+18,12,13,x,z)], [coal,jet,iron,jet,c],7)
                    orb((x,y+6,z),(16,25,19),c,6,0,3)
                    disc((x,y,z+17),7,4,brass if cat else iron,6)
        p=at('head')
        with b.at(p,k=1 if cat else 1.22):
            path([(0,1,-7,19),(0,0,13,26),(0,-6,27,21),(0,-11,37,14)],jet if cat else slag,9)
            kite((0,6,28),16,16,6,c,brass if cat else iron)
            for s in S:
                with flip(s):
                    rod((3,0,31),(17,6,27),1.72,light,5,1.34)
                    if cat:
                        thorn((16,11,9),(22,33,8),10,jade)
                        thorn((9,-8,35),(9,-26,35),4,jade2)
                        orb((8,-6,32),(8,7,9),jade,6,0,3)
                    else:
                        rod((17,4,10),(47,45,21),9,iron,8,0,6)
                        rod((45,42,20),(48,46,22),8,rust,7)
                        gem((48,46,22),4,light,1)
                        plate([(0,-31),(26,-11),(0,-15)],42,5,rim)
        with local_frame(at('tail')):
            if cat:
                path([(0,0,0,9),(6,5,-33,7),(24,20,-65,5),(37,50,-70,4),(26,69,-45,2)],jet)
                facet((35,51,-70),(26,69,-45),8,7,jade)
            else:line([O,(-4,-7,-18),(-12,-57,-19)],4,coal)
    elif who=='dusk':
        with local_frame(at('ring')):
            hoop(O,36,2,brass,24,4)
            for j in range(13):
                with b.at(r=(0,0,j*360/13)):
                    rod((0,36,0),(0,43,0),1.3,brass,4)
                    box((0,46,0),(6,9,6),void if j else light,e=1.4 if not j else 0)
        with local_frame(at('eye')):
            orb(O,(14,16,11),plum,10)
            kite((0,18,4),11,13,5,violet,gold)
            hoop((0,0,9),10,1.88,brass,12,4)
            gem((0,0,13),(3,6,3),light,1.2)
        with local_frame(at('veil')):
            for s in S:
                with flip(s):
                    for i in range(2):
                        with b.at((4,0,-8*i),(0,24*i,19*i-8)):
                            shell([(-58,1,2,20,-6),(-31,12,6,16,0),(-10,17,7,11,0),(3,9,6,9,0)],violet if i else lilac,7)
                            disc((13,-24,6),9,2,plum,8)
                            disc((13,-24,7),5,1,dust,7)
            cloth((0,0,11),11,49,violet,k=5)
    else:
        # pelvic half width, thorax, limb radii, colours, foot and toe
        w,W,r,l,c,f,h,legc,x,z={
          'crown':(12,19,6,6,darkgold,brass,15,iron,10,4),
          'titan':(21,31,12,10,slab,slab,14,shale,18,-6),
          'iron':(8,14,5,4,rust,ox,14,iron,8,7),
          'fen':(22,25,9,9,peat,rootwood,19,peat,13,5),
          'halcyon':(18,33,11,10,shellred,coral,16,ox,21,9),
          'ember':(18,23,8,7,slag,coal,16,leather,14,-6),
          'glimmer':(8,14,4,3.5,jet,glass,19,jet,7,4),
          'hollow':(19,24,7,7,weed,yew,21,leather,10,4),
          'grey':(7,11,3,2.5,sea,sea,14,bark,7,-3),
          'fold':(11,18,6,5,iron,iron,14,bark,12,6),
          'last':(10,15,5,4.3,rose,dawn,15,bronze,9,-7)}[who]
        y=at('body')[1];a=parts['head'][1][1]
        shell([(y-6,w*.84,w*.71),(y+1,w,w*.82),((y+a)*.5,W*.7,W*.55),(a-6,W,W*.69),(a+2,W*.64,W*.5)],[legc,legc,c,f],10,.76)
        if who in ['last','crown','iron']:cloth((0,a,-6),25,a-20,wine,21 if who=='last' else -3,-21,9)
        if who in ['hollow','fen','grey','ember','fold']:
            shell([(13 if who in ['grey','hollow'] else 25,w*1.22,w),(y,w*1.14,w*.94),(a-5,W*.97,W*.76)],dict(hollow=yew,fen=weed,grey=sea,ember=leather,fold=peat)[who],9)
        if who=='last':disc((0,84,-8),19,3,gold,16)
        if who=='iron':
            for t in np.linspace(-1.45,1.45,16):thorn((0,69,-3),(46*sin(t),75+31*cos(t),-29),2.36,steel,4)
        if who=='ember':
            box((0,66,17),(24,23,9),iron)
            for i in range(4):box((i*5-7,65,22),(2,10,1),light,e=.98)
        if who=='titan':
            box((10,27,23),(6,12,6),slab)
            box((10,34,23),(9,8,7),chalk)
        if who=='halcyon':orb((0,71,-11),(39,25,23),shellred,9)
        for s in S:
            if who in ['glimmer','fold','fen']:
                for j in range(5):
                    thorn((s*6,69,-6),(s*(10+j*6),96-j*2,-14),2.6,glass if who=='glimmer' else yew,5)
        lowhead(10 if who in big+['hollow'] else 6,h,10 if who in big+['hollow'] else 6,void if who=='glimmer' else f)
        if who=='glimmer':
            use('head');b.cur=b.farv
            b.farv['s'].clear()
            for s in S:rod((s*6,80,0),(s*6,100,0),2.65,jet,6)
            box((0,81,0),(13,5,5),steel)
            gem((0,87,0),2,light,1)
        if who=='grey':disc((3,95,8),10,2,sea)
        for s in S:
            p=at('leg_'+lr(s))
            with flip(s):
                shell([(0,l*1.22,l*2,x,s*z+l*.6),(l,l*1.32,l*2,x,s*z+l*.6),(l*2,l*.77,l,x,s*z),(y*.61,l,l*1.13,x*.94,s*z*.86),(y+2,l,l*1.12,abs(p[0]),0)], [legc,legc,legc,mail],7,.74)
                collar(x*.94,y*.57,s*z*.86,l*1.17,l*1.32,l*1.35,c,7)
            p=at('arm_'+lr(s));M,g,k,R=carry
            with b.at(p),flip(s):
                X,Y,Z=g
                path([(0,r,0,r),(0,-4,0,r*1.36),(3,Y*.48,-2,r*.74),(4,Y*.76,Z*.45,r),(abs(X),Y,Z,r*.72)], [f,c,legc,c],7)
                orb((abs(X),Y,Z),(r,r,r*1.12),legc,7,0,3)
                orb((0,0,0),(1.47*r,1.67*r,1.68*r),c,8,0,3)
                if s==1:
                    if who=='hollow':disc((4,-27,26),31,6,oak,16);hoop((4,-27,30),29,2,iron,14,4)
                    if who=='halcyon':wheel((8,-30,18),24,2,3,shellred,5)
                    if who=='crown':
                        for u in S:rod((4,-35,7),(4+8*u,-55,7),.69,gold,4)
                        loop((4,-55,7),9,9,2,gold,10,4)
                    if who=='grey':rod((8,-48,7),(9,-70,7),1,iron,4);gem((9,-70,7),4,steel)
                    if who=='last':cloth((2,1,-5),13,56,wine,17,-9,5)
                    if who=='fold':
                        for j in range(5):thorn((0,0,0),(18+j*3,14-j*7,3),3,yew,4)
            if s<0:
                with b.at(p),b.at(g,R,k):lowweapon()
    for o,p in parts.values():o.cur=o.k
def lowweapon():
    t=typeset[who]
    if t=='hammer':
        shaft(-24,100,3.7,core,6)
        if who=='halcyon':hoop((0,100,0),22,4,coral,12,4,ang=(0,90,0))
        elif who=='fen':shell([(52,2,2),(72,12,10),(105,13,10),(126,1,1,0,13)],oak,7)
        else:lat([(69,5),(82,14),(106,17),(124,13)],core,8)
        gem((0,100,0),(18,5,6),light,1.34)
    elif t=='polearm':
        shaft(-83,113,2.95,core,6)
        if who=='grey':path([(0,95,0,4),(0,103,18,4),(0,96,24,3),(0,78,19,0)],rim,5)
        elif who=='iron':rod((0,106,-13),(0,106,37),3,iron,6)
        elif who=='dusk':path([(0,89,0,4),(0,124,0,4),(0,134,18,4),(0,121,32,4),(0,112,29,0)],gold,6)
        elif who=='fold':
            for s in S:facet((0,86,0),(0,135,s*15),4,3,rim,5)
        else:facet((0,82,0),(0,137,17),9,8,glass)
        if who in ['iron','grey']:thorn((0,98,0),(0,137,0),5,rim)
        gem((0,106,14 if who=='dusk' else 0),5,light,1.45)
    else:
        shaft(-22,20,2.4,handle,6)
        rod((0,14,-16),(0,14,16),2.4,trim,5)
        z={'last':-21,'jade':14}.get(who,0)
        shell([(13,3,6),(27,3,9),(66,3,6),(92,1,1,0,z)],core if who not in ['jade','ember'] else jade if who=='jade' else dawn,6)
        if who=='hollow':box((0,76,8),(6,22,10),brass)
        gem((0,16,0),5,light,1.35)


def horizon(obj):
    global b
    b=obj;b.cur=obj.farv
    if who in beasts:
        cat=who=='jade';c=jet if cat else slag
        path([(0,65,-72,21),(0,62,0,26 if cat else 43),(0,66,62,26 if cat else 38)],c,5)
        for s in S:
            for z in [-49,42]:rod((s*23,70,z),(s*28,.8,z),15,c,4,0,10)
            if not cat:thorn((s*20,59,70),(s*61,118,92),12,iron,4)
        rod((0,65,49),(0,51,98),25,jade if cat else slag,5,0,19)
        thorn((0,65,-61),(18,100 if cat else 12,-122 if cat else -85),10,c,4)
    elif who=='dusk':
        hoop((0,74,-41),38,3,brass,12,3)
        gem((0,79,0),(16,24,15),lilac)
        for s in S:thorn((s*12,67,0),(s*21,4,0),21,violet,6)
    else:
        p=parts['arm_l'][1];y=parts['body'][1][1];w=p[0]*.79
        r=w*.39
        c=dict(crown=brass,titan=slab,iron=ox,fen=peat,halcyon=shellred,ember=coal,glimmer=jet,hollow=yew,grey=sea,fold=iron,last=rose)[who]
        shell([(y-5,.75*w,w*.58),(p[1]-3,w,w*.8),(p[1]+9,w*.6,w*.5)],c,5)
        x,Y,z=parts['head'][1]
        rod((x,Y-5,z),(x,100,z),r*1.17,c,4,0,r*.68)
        for s in S:
            leg=parts['leg_'+lr(s)][1]
            rod(leg,(s*(leg[0]*s+4),1,0),r,iron,4,0,r*.84)
            a=parts['arm_'+lr(s)][1]
            g=carry[1]
            q=a+[abs(g[0])*s,g[1],g[2]]
            rod(a,q,r*1.44,c,4,0,r*.86)
            if s<0:
                D=rot(*carry[3]);v=D[:,1]*carry[2]
                end=q+v*dict(hammer=115,sword=92,polearm=132)[typeset[who]]
                rod(q-v*15,end,2,trim,3,0,4)
                if typeset[who]=='hammer':gem(end,9,c,0,4)
        if who=='hollow':disc((29,45,26),30,6,oak,6)
        if who=='last':disc((0,84,-8),18,4,gold,6)
        if who=='iron':
            for s in S:thorn((0,73,-7),(44*s,96,-32),10,iron,4)
    b.cur=b.k
def sockets():
    # Buried round seats centred on the hinge even when the limb rotates
    if who in beasts+air:return
    for s in S:
        use('body')
        p=parts['arm_'+lr(s)][1];w=p[0]
        r=.305*w
        rod(p*[.54,1,1],p,r*1.18,mail if who not in ('fen','titan') else peat if who=='fen' else shale,9,0,r*.78)
        orb(parts['leg_'+lr(s)][1],.265*w,legshade(),9)
    if who=='crown':
        for s in S:
            use('arm_'+lr(s))
            with b.at(parts['arm_'+lr(s)][1]),flip(s):
                line([(1,4,7),(4,5,7),(7,7,3)],.61,sun)
                gem((1,4,7),1.36,wine)
    if who=='halcyon':
        use('body')
        for s in S:rod((s*14,35,0),(s*21,24,s*6),10,ox,9)
def legshade():return {'titan':shale,'fen':peat,'fold':bark,'halcyon':ox,'grey':sea}.get(who,mail)
def age(d,unit,gift=False):
    p=d['p']
    d['uv']=d['uv']*unit
    if d['u2'][0,0,1]:return
    x,y,z=p.transpose(2,0,1)
    t=.57*np.sin(.54*x+.73*y-.39*z)+.37*np.cos(z*.66+y*.32)+.38*np.sin(x*3.9+z*1.2-y*4.7)
    c=d['c'][...,:3]
    layer=int(d['u2'][0,0,0])
    if layer in (21,24,29):
        q=np.clip(.32*t-.16,0,.33)[...,None]
        c[:]=c*(1-q)+q*color(bronze if who!='grey' else sea)
    c*=np.clip(.92+.26*t,.52,1.35)[...,None]
    if not gift:c*=np.clip(.54+y*.006,.5,1.1)[...,None]
    np.clip(c,0,.747,out=c)
def prune(obj):
    for k in (obj.k,obj.farv,obj.detv):
        for d in k.get('s',[]):
            p=d['p'].astype('f')
            good=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>1e-9
            if not good.all():
                for key in d:d[key]=d[key][good]
        if 's' in k:k['s']=[d for d in k['s'] if len(d['p'])]
def previewdata(obj,name,key):
    for level,k in [('mesh',obj.k),('det',obj.detv),('far',obj.farv)]:
        if count(k):raw[name,key,level]=tuple(gather(k,j) for j in ('p','c','u2'))
def setup(name):
    global b
    p=draft(name,builders[names.index(name)])
    sockets()
    # Tuck the cut ends high enough to clear the floor through a forward lean.
    if name not in air:
        floor=dict(crown=10,iron=14,hollow=10,grey=11,last=13,fen=7).get(name,0)
        for tag,(obj,piv) in parts.items():
            if tag=='body' and floor:
                for d in obj.k['s']:
                    Y=d['p'][...,1]
                    Y[:]=np.where(Y<floor+7,floor+7-(floor+7-Y)*.22,Y)
            if tag.startswith('leg'):
                bottom=gather(obj.k,'p')[...,1].min()
                for d in obj.k['s']:
                    Y=d['p'][...,1];Y[:]-=bottom*np.clip(1-Y/12,0,1)
    total=B()
    proxies(total)
    extra_lod()
    horizon(total)
    if name in ('iron','hollow','glimmer','grey','fold'):
        ob,piv=parts['arm_r']
        R=rot(0,0,-8 if name!='grey' else -6)
        for k in (ob.k,ob.farv):
            for d in k['s']:
                d['p']=(d['p']-piv)@R.T+piv
                d['n']=d['n']@R.T
    joints[name]={}
    # Keep the shoulder datum of hounds independent of ears, spines and horns.
    unit=heights[name]/(100 if name in beasts else np.ptp(p[...,1]) if name in air else p[...,1].max())
    offset=np.array([0, .31-unit*p[...,1].min() if name in air else 0,0])
    if name in beasts:
        unit=3.4/(100 if name=='jade' else 92)
    costs=0
    for tag,(obj,pivot) in parts.items():
        joints[name][tag]=(pivot*unit+offset).round(6).tolist()
        for k in [obj.k,obj.farv]:
            for d in k['s']:
                age(d,unit)
                d['p']=(d['p']-pivot)*unit
        prune(obj)
        for d in obj.farv['s']:total.k.setdefault('s',[]).append(dict(d,p=d['p']+joints[name][tag],c=d['c'].copy()))
        costs+=count(obj.k)
        previewdata(obj,name,tag)
    for d in total.farv['s']:
        age(d,unit);d['p']=d['p']*unit+offset
    prune(total)
    parts['all']=(total,np.zeros(3))
    previewdata(total,name,'all')
    b=weapon;b.cur=b.farv
    lowweapon();b.cur=b.k
    # Offset only the projecting head for precise starter lengths.
    top={'sword':92.5,'polearm':137,'hammer':126}[typeset[name]]
    hi=combined(b)[0][...,1].max()
    for k in [b.k,b.detv,b.farv]:
        for d in k['s']:
            age(d,.01,True)
            Y=d['p'][...,1];Y[:]=Y+np.maximum(0,Y-63)*(top-hi)/(hi-63)
            d['p']=d['p']*.01
    prune(b)
    previewdata(b,name,'reward')
    stats[name]=costs,count(total.k),count(total.farv),count(b.k)+count(b.detv),count(b.farv)
    cutlist[name]=(cut,count(weapon.k))
    print('SUMMARY',name,stats[name],flush=True)
    return unit
cutlist={}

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
        A=R(*([(-8,9,0),(9,0,0),(-7,-10,5),(0,16,0)] if dog else [(-14,-14,0),(30,0,0),(-14,8,-7),(0,26,0)])[m])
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
                arc=5 if name in big else 9
                strike=hits[name]
                D=A@R(*([(-168,0,s*15),(strike,0,s*12),(-29,s*5,s*14),(-14,-s*arc,s*10)] if hit else [(-38,0,s*18),(-36,0,s*16),(8,0,s*21),(-31,s*15,s*21)])[m])
                if stroke:D=A@rot(-168+(168+strike)*u,0,s*(15-3*u)) if hit else A@rot(-38+2*u,0,s*(18-2*u))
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

hits=dict(zip(names,[-27,-36,-22,-45,0,-36,0,-29,0,-26,-29,-36,-24,-21]))
def clearance(name):
    for mode in ['guard','wind','blow','sweep','stagger']:
        d=pose(name,mode)
        pts={key:float(np.min((raw[name,key,'mesh'][0]@A.T+q)[...,1])) for key,(q,A) in d.items() if not key.startswith('leg')}
        if min(pts.values())<-.01:print('GROUND',name,mode,min(pts,key=pts.get),round(min(pts.values()),3),flush=True)
    if name in beasts+air:return
    for mode in ['rest','wind','blow','sweep','stagger']:
        q,A=pose(name,mode)['arm_r']
        u,v=cutlist[name]
        p=raw[name,'arm_r','mesh'][0][u:u+v]@A.T+q
        if mode=='rest':print('CHECK',name,'shaft ext',p[...,1].min().round(2), 'foot',assembly(name)[0][...,1].min().round(2),flush=True)
def settle(name):
    if name not in big:return
    u,v=cutlist[name]
    t=raw[name,'arm_r','mesh'][0][u:u+v]
    # Lower a heavy strike until the outer edge reaches the floor.
    lo=-56;hi=15
    for i in range(16):
        hits[name]=(lo+hi)*.5
        p,A=pose(name,'blow')['arm_r']
        m=np.min(t@A[1]+p[1])
        if m<.025:hi=hits[name]
        else:lo=hits[name]
    hits[name]=round(lo,2)
    print('CONTACT',name,hits[name],flush=True)
if 'cost' in args:
    for name in names:setup(name);clearance(name)


def motion(name):
    from mathutils.bvhtree import BVHTree
    def tree(p):return BVHTree.FromPolygons(p.reshape(-1,3).tolist(),np.arange(p.size//3).reshape(-1,3).tolist(),all_triangles=True)
    if name in beasts+air:return
    u,v=cutlist[name]
    hits=[]; low=10
    for mode,t in [('rest',1),('guard',1),('stagger',1),('sweep',1)]+[('stroke',t) for t in np.linspace(0,1,18)]:
        d=pose(name,mode,t)
        q,A=d['arm_r']
        axe=raw[name,'arm_r','mesh'][0][u:u+v]@A.T+q
        low=min(low,axe[...,1].min())
        for k,(o,R) in d.items():
            if k=='arm_r':continue
            other=raw[name,k,'mesh'][0]@R.T+o
            if np.any(axe.max((0,1))<other.min((0,1))) or np.any(axe.min((0,1))>other.max((0,1))):continue
            overlap=tree(other).overlap(tree(axe))
            if overlap:hits.append((mode,round(float(t),2),k,len(overlap)))
    print('SWING',name,round(float(low),3),hits,flush=True)
def extra_lod():
    global b
    def select(tag):
        global b
        b,p=parts[tag];b.M=np.eye(4);b.cur=b.farv
        return p
    if who in air:
        with local_frame(select('eye')):
            for s in S:thorn((s*6,10,0),(s*32,24,-4),2,dust)
    if who in beasts:
        for s in S:
            with local_frame(select('head')),flip(s):
                if who=='jade':
                    kite((16,3,23),8,12,5,jade,gold)
                    rod((11,-4,32),(31,-4,34),.85,gold,4)
                else:
                    line([(20,9,20),(44,39,31),(57,54,30)],1,light,4,1.08)
            select('body')
            for j in range(4):facet((s*14,76,-37+j*18),(s*29,83 if who=='jade' else 112,-52+j*18),4,6,jade if who=='jade' else slag,4)
    if who=='crown':
        select('body');kite((0,69,12),6,9,3,wine,gold)
        for s in S:
            with local_frame(select('arm_'+lr(s))):
                for j in range(2):loop((0,j*6-6,0),9,9,.99,gold,8,3)
    if who=='titan':
        select('body')
        for i in range(3):
            box((0,48+12*i,14),(42+5*i,11,15),slab,2.4)
        for s in S:
            with local_frame(select('arm_'+lr(s))):
                box((0,3,0),(30,28,32),slab,3)
                loop((s*5,-31,4),13,14,2,bronze,9,4)
            select('leg_'+lr(s));box((s*16,7,-6*s+5),(20,14,26),shale,2)
    if who=='iron':
        select('body');cloth((0,51,7),11,36,wine,1,7,6)
        loop((0,81,2),14,14,3,wine,10)
    if who=='fen':
        select('body')
        for j in range(2):
            with b.at((0,74-5*j,0),(23,0,0)):loop(O,23,23,1.61,brass,10,4)
        for s in S:
            with local_frame(select('arm_'+lr(s))):
                cloth((0,4,9),18,28,yew,4,3,5)
                thorn((0,5,0),(s*7,21,-4),4,peat)
    if who=='grey':
        select('body')
        for s in S:
            for i in range(5):
                rod((-10*s,78-i*6,11),(10*s,61-i*6,15),.69,cord,4)
            cloth((s*7,51,7),9,37,sea,4,6,5)
        with local_frame(select('head')):lat([(7,16),(9,16),(15,3)],sea,9)
    if who=='last':
        select('body')
        for t in angles(15):
            thorn((13*cos(t),84+13*sin(t),-8),(21*cos(t),84+21*sin(t),-8),3,sun,4)
        kite((0,71,12),5,7,2,gold)
    if who=='fold':
        for s in S:
            with local_frame(select('arm_'+lr(s))):
                for j in range(5):
                    x=s*(6+j*4)
                    rod(O,(x,12-j,0),1,peat,4)
                    gem((x,12-j,0),3,weed)
        with local_frame(select('head')):
            for s in S:thorn((s*5,8,0),(s*11,22,0),2,yew)
    if who=='ember':
        select('body')
        for x in [-12,0,11]:rod((x,73,-10),(x,97,-15),4.6,slag,7)
        for s in S:
            with local_frame(select('arm_'+lr(s))):
                loop((5*s,-24,4),8,8,2,bronze,10,4)
    if who=='glimmer':
        select('body');kite((0,74,6),6,9,3,jet,ice)
        for s in S:
            with local_frame(select('arm_'+lr(s))):
                for i in range(4):
                    facet((0,-4,0),(s*(10+i*2),14-i*4,0),2,2,glass,4)
                facet((s*5,-36,8),(s*15,-20,-2),4,4,jet,6)
    if who=='hollow':
        select('body')
        for t in angles(10):
            gem((20*cos(t),78,17*sin(t)),8,weed)
        with local_frame(select('arm_l')):hoop((4,-27,32),7,2,gold,8,4)
    for ob,p in parts.values():ob.cur=ob.k
if 'swing' in args:
    for name in names:
        setup(name);settle(name);clearance(name);motion(name)
        pts=raw[name,'all','mesh'][0].reshape(-1,3)
        print('extent',name,pts[:,1].min(),pts[:,1].max(),flush=True)


def validate(name):
    # Read every exported accessor back, including both LOD levels.
    total=0
    record[name]={}
    for tag in [*joints[name],'all','reward']:
        f=out/('fo_'+name+'_'+tag+'.glb')
        if tag=='reward':f=out/('we_'+GIFT.get(name,name)+'.glb')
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
        if tag not in ('all','reward'):total+=full
    assert total==stats[name][0]<=17000 and total>=13000
    assert record[name]['all'][0]==stats[name][1]<=1400
    points=raw[name,'all','mesh'][0].reshape(-1,3)
    print('extent',name,points.min(0),points.max(0),flush=True)
    if name in air:assert points[:,1].min()>0 and points[:,1].max()>3.8
    else:assert points[:,1].min()>-.2 and points[:,1].max()>=heights[name]*.83,(name,points[:,1].min(),points[:,1].max())
    # Union of the part proxies in bind position, within the kit's weld grid.
    cloud=np.concatenate([raw[name,tag,'far'][0]+p for tag,p in joints[name].items()])
    assert np.allclose(cloud,raw[name,'all','mesh'][0],atol=1.01e-4)

    assert 1500<=record[name]['reward'][0]<=2800 and record[name]['all'][1]<=120
    print('verified',name,total,record[name]['all'],flush=True)
    return record[name]
def bake(obj,label,radius,ground):
    obj.save(label,radius,10,ground=ground)
def export(name):
    for tag,(obj,p) in parts.items():
        bake(obj,'fo_'+name+'_'+tag,.085*heights[name],tag.startswith('leg') or tag=='all')
    bake(weapon,'we_'+GIFT.get(name,name),.067,False)
    validate(name)
def write_records():
    for label,doc in [('joints',joints),('triangles',record),('ranges',cutlist)]:
        (root/(label+'.json')).write_text(json.dumps(doc,indent=2)+'\n')
def make():
    for name in names:
        setup(name)
        if 'only' in args and name not in args:validate(name)
        else:export(name)
    write_records()
    for name in names:settle(name)
if not args or 'build' in args:make()

def combat(name):
    # Perspective projection into a sheet, then one Blender render with flat
    # preview lighting per triangle. Keep the eye at 1.8 m. Distances measured
    # in the ground plane from the nearest surface. Last column uses a longer lens.
    global mat
    w=155 if 'draft' in args else 288
    dst=[5,10,25]
    allp=[];allc=[]
    def tile(p,c,x,y):
        allp.append(p+[x,-y,0]);allc.append(c)
    for i,(mode,yaw) in enumerate(zip(['guard','wind','blow','stagger'],([-53,74,-63,31] if name in beasts else [-30,56,-46,-14]))):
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
            span=max(max(h-a)*1.11,([.64,.39,.21])[j])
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
    shot(name+'_combat',6*w,4*w,2 if 'draft' in args else 3,True)
    ground.hide_render=False;sc.cycles.use_denoising=True
    clear()


def readback():
    global joints,cutlist
    joints=json.loads((root/'joints.json').read_text())
    cutlist=json.loads((root/'ranges.json').read_text())
    counts=json.loads((root/'triangles.json').read_text())
    for name in names:
        a=counts[name]
        stats[name]=[sum(k[0] for t,k in a.items() if t not in ('all','reward')),a['all'][0]]
        validate(name)
    for name in names:settle(name)
def silhouette(n):
    a=[]
    for k,p in joints[n].items():
        t,c,v=raw[n,k,'mesh']
        if k=='arm_r':
            u,w=cutlist[n];mask=np.ones(len(t),bool);mask[u:u+w]=False
            t=t[mask];c=c[mask];v=v[mask]
        a.append(((t+p)@rot(0,-62 if n in beasts else -9).T,c,v))
    return tuple(np.concatenate(j) for j in zip(*a))
def lineup():
    post=B()
    post.box((0,.9,0),(.13,1.8,.13),'paint',color(brass))
    post.box((0,1.76,0),(.38,.08,.14),'paint',color(gold),emit=.65)
    for mode in ['far','outline_40m','horizon','weapons','lineup','dusk_line']:
        if 'outline' in args and mode!='outline_40m':continue
        arr=[combined(post)] if mode!='weapons' else []
        for n in names:
            angle=-58 if n in beasts else -27 if n!='dusk' else -8
            if mode=='outline_40m':a=silhouette(n)
            elif mode=='weapons':
                p,c,v=(np.concatenate([raw[n,'reward',lev][i] for lev in ('mesh','det') if (n,'reward',lev) in raw]) for i in range(3))
                a=(p@rot(0,64 if n!='fen' else 45).T+[0,.86,0],c,v)
            elif mode=='horizon':
                p,c,v=raw[n,'all','far'];a=p@rot(0,angle).T,c,v
            else:a=assembly(n,'guard' if mode=='dusk_line' else 'rest',angle,mode=='far')
            arr.append(a)
        gallery(mode,arr,dict(lineup=6200,dusk_line=4700,weapons=3100,outline_40m=4060,far=4100,horizon=2900)[mode],mode=='dusk_line',mode=='outline_40m')
def review():
    studio()
    if 'review' in args or 'line' in args or 'outline' in args:lineup()
    if 'review' in args or 'combat' in args:
        for n in names:combat(n)
    if 'review' in args or 'turn' in args:
        for n in names:
            arr=[assembly(n,'rest',angle) for angle in (0,-69,152)]
            gallery(n,arr,1680)
if 'reuse' in args:readback()
if 'motion' in args:
    for name in names:clearance(name);motion(name)


places=['kings’ land','giant steps','heather moor','black water','cliff jungle','southern beach','lantern marsh','falling embers','ash barrens','humming ground','door hills','mist lakes','old hedges','sunrise']
loci=['visor, breast, sceptre','slit, column capital','visor, crossbar','mask, canoe bow','eyes','visor, valve hub','eye, one lantern','visor, grate, blade','horn mouths, eyes','fork, breast, glaive','slit, key bow','veil, hook elbow','visor, hinge','visor, heart, guard']
souls=['Fourth King','Small One','Standard-Bearer','Peat Mother’s Son','Temple Cat','Tidekeeper','Moth Bishop','Smith Who Stayed','Ashen Bull','Tuned Man','Doorward','Ferryman’s Other Passenger','Hedge Knight','Morning’s Guard']
def tupletext(a):return '('+', '.join(f'{x:.3f}' if abs(x)>.0005 else '0' for x in a)+')'
def notes():
    rows=[];arows=[]
    for i,n in enumerate(names):
        a=assembly(n)[0]
        sizes=' × '.join('%.2f'%v for v in np.ptp(a.reshape(-1,3),0))
        tag='ring' if n in air else 'head' if n in beasts else 'arm_r'
        r=[]
        for mode in ['rest','blow']:
            d=pose(n,mode)
            p,R=d[tag]
            t=raw[n,tag,'mesh'][0]
            if tag=='arm_r':
                u,v=cutlist[n];t=t[u:u+v]
            t=t@R.T+p-d['eye' if n in air else 'body'][0]
            r.append(np.linalg.norm(t[...,[0,2]],axis=2).max())
        colour='#'+''.join(f'{min(224,int(lights[n][j:j+2],16)):02X}' for j in range(0,6,2))
        rows.append(f'| [{n}](pictures/{n}.png) · {souls[i]} | {places[i]} | {kinds[n]} · {heights[n]:g} | {sizes} | {stats[n][0]} / {record[n]["all"][0]} / {record[n]["all"][1]} | [{r[0]:.2f} → {r[1]:.2f}](pictures/{n}_combat.png) | {loci[i]} {colour} |')
        p,c,v=raw[n,'reward','mesh']
        tip=np.linalg.norm(p,axis=2).max()
        glow=p[v[:,0,1]==v[:,0,1].max()].reshape(-1,3)
        q=(glow.min(0)+glow.max(0))*.5
        # Pick a visible luminous feature on the positive face for broad solids.
        q={'titan':(.169,1.15,0),'cinder':(.16,.99,.02),'dusk':(0,1.1,.16),'fen':(0,1.11,.07)}.get(n,q)
        arows.append(f'| [we_{n}](game/models/we_{n}.glb) | {typeset[n]} | {record[n]["reward"][0]} | {tip:.3f} / {p[...,1].max():.3f} | {tupletext(q)} {colour} |')
    header="""# Fourteen countries · Hill champions

[Day](pictures/lineup.png) · [Dusk](pictures/dusk_line.png) · [Unarmed at 40 m](pictures/outline_40m.png) · [Assembled distance meshes](pictures/far.png) · [Horizon](pictures/horizon.png) · [Rewards](pictures/weapons.png) · [Absolute pivots](joints.json) · [Counts](triangles.json)

Use `fo_NAME_PART.glb` in [game/models](game/models), +Y up, +Z forward. The 1.8 m post sets scale. X is positive on the champion’s left. Subtract parent positions for nested transforms. Swap the whole figure for `all` at ground origin, then its `far` mesh. Each joint also has its own `far`. No skin or collision.

The first height is the design height in metres, measured at the shoulder for hounds and across the vertical span for the hovering Bishop. Dimensions include the weapon. Reach is the maximum horizontal radius from the body pivot to the weapon in rest and blow poses, using the head for hounds and the ring about the eye for Dusk. Follow the reach links for combat sheets.

| Model · champion | Country | Body · m | W × H × D | Moving / all / far | Reach (m) | Light · sRGB |
|---|---|---|---|---:|---:|---|
"""
    middle="""

## Inheritance

The hand sits at the origin. The blade points along +Y and the working edge faces +Z. Polearms have a second grip at (0, 0.507, 0) on the 0.402–0.612 m wrap. Nominal grip diameters are 38 / 48 / 54 mm for swords / polearms / hammers. Tip gives radial distance and maximum Y in metres. Glow gives a local feature centre. Tints precede atlas shading and glow strength.

| Reward | Kind | Mesh + detail | Tip / +Y | Glow XYZ · sRGB |
|---|---|---:|---:|---|
"""
    foot="""

**Motion** · [champs2.py](tools/champs2.py) includes the reference poses. Parent shoulders and neck to body. Leave biped hips in root space. Swing limbs about X at 0.65 Hz for husks, 0.42 Hz for masons, 1.5 Hz for hounds. Turn heads about Y at 30°/s and sweep tails about Y at 1 Hz. Raise the striking arm to −168° X with 15° outward splay. Drive it at 140°/s using the end angles in `hits` after `settle()` and up to 30° of body pitch. Use 26° body yaw for the sweep. For Dusk, turn the eye about Y at 20°/s, spin the ring about Z at 16°/s and sway the veil ±8° about X at 0.45 Hz.

**Review** · Combat rows show guard, wind-up, blow and stagger. Day and dusk each show a 1.8 m eye at 5, 10 and 25 m from the nearest forward surface, reframed to fit. Lighting is approximate and omits the game atlas. Fine nets, vines and chains simplify first. Rigid layers overlap at joints. The sampled poses do not cover arbitrary animation blends in Godot.

**Blender** · [Inspection scene](Champions.blend) has the fourteen champions in separate collections and a second row of weapons. Frames 1–6 are still poses in order of rest, guard, wind-up, blow, stagger and sweep. Use the GLBs for the game. The scene is Z up with preview materials.

**Rebuild** · Run background Blender from this folder with `-b --factory-startup --python-exit-code 1 --python tools/champs2.py -- build motion review notes studio`. Use `reuse` instead of `build` to read the GLBs and review them again. [Ranges](ranges.json) lists the first weapon triangle and count inside each right arm for the unarmed proofs.
"""
    (root/'NOTES.md').write_text(header+'\n'.join(rows)+middle+'\n'.join(arows)+foot,encoding='utf-8')
if 'notes' in args or not args:notes()
if set(args)&{'review','line','combat','turn','outline'}:review()




def inspection():
    """Editable Z-up inspection copy. Frame markers are separate poses."""
    from mathutils import Matrix,Vector
    studio()
    mat.name='Atlas preview | tint, occlusion and emission'
    sc.render.resolution_x=5400;sc.render.resolution_y=660
    sc.frame_start=1;sc.frame_end=6
    key.data.energy=4.1;backlamp.data.energy=3.7
    key.data.color=(1,.88,.76)
    world.inputs[0].default_value=(.38,.49,.69,1)
    ground.name='Scale floor'
    modes=['rest','guard','wind','blow','stagger','sweep']
    for i,m in enumerate(modes):sc.timeline_markers.new(m,frame=i+1)
    C=np.array([[1,0,0],[0,0,-1],[0,1,0]])
    def collection(name):
        v=bpy.data.collections.new(name);sc.collection.children.link(v)
        return v
    def piece(n,tag,group):
        a=[raw[n,tag,k] for k in ['mesh','det'] if (n,tag,k) in raw]
        p,c,v=[np.concatenate(z) for z in zip(*a)]
        # Weld positions only. Keep different paint, metal and AO per corner.
        verts,idx=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
        mesh=bpy.data.meshes.new(('we_'+n) if tag=='reward' else ('fo_'+n+'_'+tag))
        mesh.from_pydata((verts@C.T).tolist(),[],idx.reshape(-1,3).tolist())
        rgb=c[...,:3]*(.29+.71*c[...,3:])
        for attr,data in [('Tint',rgb),('Light',c[...,:3]*v[...,1:]),('Metal',np.broadcast_to(.58*(v[...,0:1]==21),rgb.shape))]:
            u=mesh.color_attributes.new(attr,'FLOAT_COLOR','CORNER')
            u.data.foreach_set('color',np.c_[data.reshape(-1,3),np.ones(p.size//3)].astype('f').ravel())
        mesh.color_attributes.active_color=mesh.color_attributes.get('Tint')
        mesh.materials.append(mat)
        item=bpy.data.objects.new(mesh.name,mesh);group.objects.link(item)
        return item
    gifts=collection('15 | Inheritance')
    for j,n in enumerate(names):
        group=collection(f'{j+1:02} | '+souls[j])
        base=bpy.data.objects.new(n,None);group.objects.link(base)
        base.empty_display_size=.22
        base.location=((j-6.5)*10,0,0)
        base.rotation_euler[2]=radians(-58 if n in beasts else -8 if n in air else -28)
        poses=[pose(n,m) for m in modes]
        for tag in joints[n]:
            item=piece(n,tag,group);item.parent=base
            item.rotation_mode='QUATERNION'
            for frame,d in enumerate(poses,1):
                p,A=d[tag];item.location=C@p;item.rotation_quaternion=Matrix(C@A@C.T).to_quaternion()
                item.keyframe_insert(data_path='location',frame=frame)
                item.keyframe_insert(data_path='rotation_quaternion',frame=frame)
            for layer in item.animation_data.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            for point in fc.keyframe_points:point.interpolation='CONSTANT'
        gift=piece(n,'reward',gifts);gift.location=((j-6.5)*.94,-11,.87);gift.rotation_euler[2]=radians(64)
    sc.frame_set(1)
    ortho(5400,660,3.5,144,.045)
    sc.render.resolution_y=384
    cam.name='Champions'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active;space.overlay.show_overlays=False
            space.shading.type='SOLID';space.shading.color_type='VERTEX'
            space.clip_end=900
            region=space.region_3d
            region.view_distance=10
            region.view_location=Vector((-65,0,2.8))
            region.view_rotation=Matrix.Rotation(radians(84),3,'X').to_quaternion()
            region.view_perspective='ORTHO'
    sc.render.filepath='//pictures/studio.png'
    assert len([x for x in sc.objects if x.type=='MESH' and x!=ground])==97
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'Champions.blend'),compress=True)
if 'studio' in args:inspection()



def audit():
    from mathutils.bvhtree import BVHTree
    def tree(p):
        return BVHTree.FromPolygons(p.reshape(-1,3).tolist(),np.arange(p.size//3).reshape(-1,3).tolist(),all_triangles=True)
    for n in names:
        expected={'husk':'body head arm_l arm_r leg_l leg_r','mason':'body head arm_l arm_r leg_l leg_r','hound':'body head leg_fl leg_fr leg_bl leg_br tail','glare':'eye ring veil'}[kinds[n]]
        assert set(expected.split())==set(joints[n])
        p,c,u=raw[n,'reward','mesh']
        length={'polearm':2.2,'sword':1.15,'hammer':1.5}[typeset[n]]
        assert abs(np.ptp(p[...,1])-length)<1e-4 and u[...,1].max()>1
        for y in ([0,.507] if typeset[n]=='polearm' else [0]):
            ends=p[(p[...,1].min(1)<y)&(p[...,1].max(1)>y)]
            radius=np.linalg.norm(ends[...,[0,2]],axis=2).max()
            grip={'polearm':.024,'sword':.019,'hammer':.027}[typeset[n]]
            assert len(ends) and abs(radius-grip)<.0001,(n,radius)
        for mode in ('rest','guard','wind','blow','stagger','sweep'):
            surf=assembly(n,mode)[0]
            assert surf[...,1].min()>-.002,(n,mode,surf[...,1].min())
        if n in beasts+air:continue
        i,count=cutlist[n];contacts=0
        for t in np.linspace(0,1,13):
            d=pose(n,'sweep',t);p,A=d['arm_r']
            sword=raw[n,'arm_r','mesh'][0][i:i+count]@A.T+p
            for k,(q,R) in d.items():
                if k=='arm_r':continue
                obj=raw[n,k,'mesh'][0]@R.T+q
                if (obj.max((0,1))<sword.min((0,1))).any() or (sword.max((0,1))<obj.min((0,1))).any():continue
                contacts+=len(tree(sword).overlap(tree(obj)))
        print('sweep',n,contacts,flush=True)
    gap=10
    for x in [-9,0,9]:
        veil=raw['dusk','veil','mesh'][0]@rot(x).T+joints['dusk']['veil']
        ring=raw['dusk','ring','mesh'][0]+joints['dusk']['ring']
        gap=min(gap,veil[...,2].min()-ring[...,2].max())
    print('Lantern clearance along Z',gap,flush=True)
if 'audit' in args:audit()

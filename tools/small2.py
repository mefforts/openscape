"""Wildlife for small.gdshader. Run in background Blender. Optional arguments after --
are species names, birds, land, check, islands, read (skip build), plate=1/2/3, floor, night and far."""
import os,sys,math,struct,json
from pathlib import Path
from contextlib import contextmanager
from math import pi,sin,cos,radians
import numpy as np
os.environ.setdefault('OPTIX_CACHE_MAXSIZE','0')
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
ROOT=H.parent
OUT=ROOT/'game'/'models'
PIC=ROOT/'.cache'/'small2'
for folder in (OUT,PIC):folder.mkdir(parents=True,exist_ok=True)
args=[s.lstrip('-') for s in sys.argv[sys.argv.index('--')+1:]] if '--' in sys.argv else []
O=(0,0,0)
A=np.eye(3);P=np.zeros(3)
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

def norm(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)
def emit(f,c,e=0):
    t=np.asarray(f,dtype=float)@A.T+P
    if np.linalg.det(A)<0:t=t[:,::-1]
    pts=norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]))
    good=np.linalg.norm(pts,axis=1)>.5
    if good.any():parts[tag].append((t[good],c,e))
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
def lin(c):
    s=np.array(list(bytes.fromhex(c)))/255
    return np.where(s<.04045,s/12.92,((s+.055)/1.055)**2.4)
def unpack(items):
    t=np.concatenate([p for p,c,e in items])
    co=np.repeat(np.array([[*lin(c),e] for p,c,e in items]),[len(p) for p,c,e in items],axis=0)
    return t,co

# Rigid animation palette and compact glTF writer adapted from EXPORTER.py
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
def write(path,t,c,part):
    raw=bytearray()
    J=dict(asset=dict(version='2.0',generator='small2.py'),meshes=[],nodes=[],materials=[],
           bufferViews=[],accessors=[],scene=0,scenes=[dict(nodes=[])])
    def add(a,idx=False):
        ar=np.ascontiguousarray(a,dtype='<u4' if idx else '<f4')
        assert np.isfinite(ar).all()
        J['bufferViews'].append(dict(buffer=0,byteOffset=len(raw),byteLength=ar.nbytes,target=34963 if idx else 34962))
        raw.extend(ar.tobytes())
        J['accessors'].append(dict(bufferView=len(J['bufferViews'])-1,componentType=5125 if idx else 5126,count=len(ar),type='SCALAR' if idx else 'VEC'+str(ar.shape[1]),min=np.atleast_1d(ar.min(0)).tolist(),max=np.atleast_1d(ar.max(0)).tolist()))
        return len(J['accessors'])-1
    m=bpy.data.meshes.new('mesh')
    # Weld inside each rigid part before letting Blender find smooth fans.
    v,inv=np.unique(np.c_[np.round(t.reshape(-1,3),8),part.repeat(3)],axis=0,return_inverse=True)
    f=inv.reshape(-1,3)
    m.from_pydata(v[:,:3].tolist(),[],f.tolist())
    assert not m.validate()
    m.update()
    m.shade_smooth()
    m.set_sharp_from_angle(angle=radians(50))
    smooth=np.asarray([l.vector[:] for l in m.corner_normals]).reshape(t.shape)
    original=c[:,:3].copy()
    n=np.array([p.normal[:] for p in m.polygons])
    assert np.all(np.linalg.norm(n,axis=1)>.99)
    tree=BVHTree.FromPolygons([v.co for v in m.vertices],[p.vertices[:] for p in m.polygons],all_triangles=True)
    rays=[Vector((cos(i*2.4)*math.sqrt(1-a*a),a,sin(i*2.4)*math.sqrt(1-a*a))) for i,a in enumerate(np.linspace(-.97,.97,32))]
    reach=np.ptp(t.reshape(-1,3),axis=0).max()*.105
    for i,(center,normal) in enumerate(zip(t.mean(1),n)):
        if c[i,3]:continue
        N=Vector(normal);p=Vector(center)+N*reach*.009
        occ=0
        for ray in rays:
            w=ray.dot(N)
            if w<.05:continue
            d=tree.ray_cast(p,ray,reach)[3]
            if d!=None:occ+=w*(1-d/reach)
        c[i,:3]*=(1-min(.36,occ*.058))*(.935+.065*normal[1])
    # Preserve the shadow bake, interpolating its attenuation across smooth faces.
    gain=c[:,0]/original[:,0]
    groups=np.unique(np.c_[inv.ravel(),np.round(smooth.reshape(-1,3),5),c[:,3].repeat(3)],
                     axis=0,return_inverse=True)[1].ravel()
    ao=(np.bincount(groups,gain.repeat(3))/np.bincount(groups))[groups]
    colors=original.repeat(3,0)
    # Blend only the marked washes. Keep feather bars, facial marks and lids crisp.
    mask=wash_ids.repeat(3)
    g=groups[mask]
    for channel in colors.T:
        channel[mask]=np.bincount(g,channel[mask])[g]/np.bincount(g)[g]
    pigment=(colors*ao[:,None]).reshape(t.shape)

    bpy.data.meshes.remove(m)
    J['nodes']=[dict(name='mesh',mesh=0)]
    J['scenes'][0]['nodes']=[0]
    prim=[]
    J['meshes']=[dict(name='mesh',primitives=prim)]
    for alpha in np.unique(c[:,4]):
        mask=c[:,4]==alpha
        k=c[mask]
        data=np.c_[k[:,4],part[mask],np.zeros((len(k),2)),k[:,3]]
        packed=np.c_[t[mask].reshape(-1,3),smooth[mask].reshape(-1,3),pigment[mask].reshape(-1,3),np.repeat(data,3,axis=0)].astype('<f4')

        verts,ix=np.unique(packed,return_inverse=True,axis=0)
        attr={a:add(verts[:,b:d]) for a,b,d in [('POSITION',0,3),('NORMAL',3,6),('COLOR_0',6,10),('TEXCOORD_0',10,12),('TEXCOORD_1',12,14)]}
        prim.append(dict(attributes=attr,indices=add(ix.ravel(),True),material=len(J['materials'])))
        J['materials'].append(dict(name='plumage' if alpha==1 else 'glass',doubleSided=True,alphaMode='OPAQUE' if alpha==1 else 'BLEND',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.65)))
    J['buffers']=[dict(byteLength=len(raw))]
    hdr=json.dumps(J,separators=(',',':')).encode()
    hdr+=b' '*(-len(hdr)%4)
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(hdr)+len(raw),len(hdr),0x4e4f534a)+hdr+struct.pack('<II',len(raw),0x004e4942)+raw)

names='finch gull heronet raven snowbunting parakeet sandgrouse lanternfinch kitehawk owl cinderwing paperbird morpho amberwing glassmoth dragonfly petalfly sparkbeetle hare frog crab lizard fennec squirrel penguin hedgecone skink tumblebeetle'.split()
sizes=[.45,1.3,1.5,1.2,.5,.7,.7,.45,2.2,1.4,.9,.6,.28,.26,.34,.36,.24,.16,.75,.32,.45,.7,.7,.6,.8,.4,.6,.5]

import re
source=(ROOT/'small.gd').read_text(encoding='utf8').split('const PIV := {')[1].split('}')[0]
joints={key:np.array(json.loads(arr),float) for key,arr in re.findall(r'(\w+) = (\[\[.*?\]\])',source)}
birds='raven finch gull heronet snowbunting parakeet sandgrouse lanternfinch kitehawk owl cinderwing'.split()
land='hare squirrel fennec frog lizard skink crab penguin hedgecone tumblebeetle'.split()
S=(1,-1)
def part(k):
    global tag
    tag=k
def mirror(s):return at(k=(s,1,1))
def tint(c,f):
    return bytes(np.clip(np.rint(np.array(list(bytes.fromhex(c)))*f),1,[240,236,226]).astype('u1')).hex()

washes=set()
@contextmanager
def wash():
    start=len(parts[tag])
    yield
    washes.update(id(v) for v,c,e in parts[tag][start:])

ink='15191b';ivory='e9e2d2';horn='382e27';dark='0c1012';sand='c79459'
def oval(p,w,c,n=12,m=7,r=O,e=0):
    with at(p,r):ball(O,w,c,n,e,m)
def eye(p,r,yaw=58,iris='956539',rim=ink,slant=0):
    # Forward-facing local -Z. Recessed orbit, iris and a single catchlight.
    with at(p,(0,-yaw,slant),r):
        lathe=[(-.59,0),(-.52,.57),(-.39,.83),(-.27,.95),(-.24,1.18),(.33,1.23)]
        with at(r=(90,0,0),k=(1,.95,.93)):
            lat([(z,w) for z,w in lathe],[dark,dark,iris,ink,rim],10)
        gem((-.21,.29,-.582),(.215,.215,.14),'efeada',.12,6)

def barrel(rows,c,n=16):
    """Body sections (z, height of centre, half width, half depth)."""
    with at(r=(90,0,0)):
        lat([(z,w,h,0,-y) for z,y,w,h in rows],c,n)

def vane(p,q,w,c,tipcol=None,bar=None,glow=0,thick=1,bow=0):
    # Arched vanes overlap at the broad end. A ridge keeps a highlight along the shaft.
    a=np.array(p,float);d=np.array(q)-a;x=norm(np.cross([0,1,0],d));y=norm(np.cross(d,x))
    rows=[(0,0),(.31,.94),(.72,1),(.898 if glow else .955,.58),(1,0)]
    short=thick in (3.4,3) or bar
    if short:rows=[(0,0),(.41,.99),(.92,.8),(1,0)]
    if bar:rows=[(0,0),(.39,1),(.6,1),(.84,.9),(1,0)]
    rings=[]
    for t,f in rows:
        o=a+d*t+sin(t*pi)*(y*thick*1.3+x*bow)
        rings.append([o+x*w*f,o+y*thick*f*2,o-x*w*f,o-y*thick*f])
    cols=[tint(c,.82),c,c,tipcol or c] if not bar else [c,bar,c,bar,c,tipcol or c]
    if short:cols=[c,bar,c,tipcol or c] if bar else [c,c,tipcol or c]
    for i,C in enumerate(cols):
        skin(rings[i:i+2],C,glow if i==len(cols)-1 else 0,False)

# mantle, scapular, pale fringe, flight, tip, crown, breast, belly, bill, tarsus
palette=[
'71513b 937052 e4be81 473933 a7845d 71503a c3833a e3c391 a37c54 875b3f',
'707f8b 88959e dfded5 788691 26282e eae7df e7e3d7 dcdad1 d89b3b c38443',
'839199 9da8a8 c6ccc7 475460 384451 d3d5cc c8ceca 9daaad c59345 635c43',
'222e3b 324457 40576a 161e28 202d3c 202a34 141d26 222931 171b20 272729',
'aea298 c1b7a8 ece6da e2ded4 484541 e7e4d9 ece7dc dedad0 b28751 574337',
'67743a 868e41 b6ac59 414e38 293b31 889342 a1a34a 858949 a67a4a 584c40',
'b58a55 d1ab73 ecc990 775032 493027 c9a576 aa6538 d6b382 514239 92734b',
'503c32 73533c af8253 362e2b c69a5c 4a342b 935126 b08053 7e5638 634735',
'994628 b26136 e6c392 54372a 241f1e b9ab95 b4582f d38b54 473830 bc843a',
'654733 906b47 d5b484 543d2f b38a5d 76563b b3885e dec49d 695036 72523d',
'393937 514840 8b5330 282827 cd632a 302e2c 4c372b 312f2d 211f1c 48342b']
def wing(i,s,pal):
    base,cover,fringe,flight,end=pal[:5]
    X=J[1,0];W=J[3,0];Z=J[3,2]*.48+39
    b=[69,47,72,85,64,65,65,71,78,95,72][i]
    # Wrist clearance on landing, including the shader's fixed 1 cm drop.
    H=max(48,(.523*(W-X)-lift+32)/.853)+(6 if i in (5,6) else 0)
    part(1+(s<0))
    def point(t,u,dy=0):
        return (X+(W-X)*t,18+(H-18)*t+7*sin(t*pi)+dy,Z*t+u*b*(.83+.17*sin(pi*t))-14*(1-t))
    # Padded leading edge, tapering towards the wrist.
    def spar(pts,col):
        with at(r=(0,0,-90)):
            lat([(x,h,l,-y,z) for x,y,z,h,l in pts],col,8)
    spar([(*point(-.09,-.28),4,9),(*point(.07,-.25),24,b*.73),
          (*point(.42,-.32),19,b*.77),(*point(.82,-.39),15,b*.69),
          (*point(1,-.4),12,b*.58),(*point(1.13,-.39),7,b*.47)],base)
    for j in range(7):
        t=(j+.53)/7
        z=.99+.18*sin(pi*t)
        col=flight if i!=1 else cover
        vane(point(t,-.58,2),point(t-.07+.08*t,z,-7),21,col,
             end if i!=1 else ivory,cover if i in (8,9) else None,.55 if i==10 else 0,2.8,-4)
        vane(point(t,-.76,14-4*t),point(t-.05,.67,5),21,cover if j%3 else base,
             fringe,None,0,3.4,-3)
    part(3+(s<0))
    spar([(W-24,H-5,Z-b*.48,8,29),(W,H,Z-b*.41,13,b*.55),
          (W+43,H-3,Z-b*.38,11,b*.49),(W+112,H-9,Z-b*.22,5,b*.32),
          (W+144,H-12,Z-b*.06,1,3)],base)
    sweep=[-37,57,24,-45,9,54,25,-44,-65,-46,-72][i]
    fanwidth=[111,78,95,138,100,98,88,119,166,178,137][i]
    for j in range(8):
        t=j/7
        x=500-(500-W+6)*t**(1.75 if i in (3,8,9,10) else 1.15)
        if i in (3,8,9,10):x=482 if j==0 else 500 if j==1 else x
        z=(sweep+25)*(1-t)+t*(Z+b*.83)+sin(t*pi)*fanwidth*.36
        y=H-11+10*sin(t*pi)-6*t
        root=(W-9+42*(1-t),H-3+t*3,Z+b*(-.8+t*.89))
        col=flight if i!=1 or j>3 else '303438'
        vane(root,(x,y,z),23 if i==1 else 26,tint(col,1+.055*(j%3)),end if i!=1 or j>1 else ivory,
             fringe if i in (8,9) else None,.72 if i==10 else 0,2.4,5)
        if j%2==0:
            vane((W-5,H+6,Z-b*(.74-t*.35)),(W+(x-W)*.6,H+4,Z+(z-Z)*.59),
                 19,cover,fringe,None,0,3)
    # The shader reflects X at the wrist but leaves Y intact. Grade the
    # distal plane down to follow the inner plane after this reflection.
    for t,_,_ in parts[tag]:
        dx=np.maximum(0,np.abs(t[:,:,0])-W)
        t[:,:,1]-=dx*.82*(H-18)/(W-X) + (12 if i in (1,2,8,9) else 6)*np.minimum(1,dx/52)

def feet(i,pal):
    part(0)
    C=pal[-1]
    for s in S:
        with mirror(s):
            a=lift
            if i==2:
                tube([(16,-6,62,14),(20,-a*.52,130,7),(20,-a+6,231,6),(25,-a+6,380,4)],C,8)
                for k in (-1,0,1):tip((25,-a+6,372),(25+k*14,-a,432-abs(k)*9),4,C,5)
                continue
            tube([(19,-20,9,10),(22,-a*.61,27,5.6),(23,-a*.92,9,4),(23,-a+5,4,5)],C,7)
            for k in (-1,0,1):
                tube([(23,-a+6,7,4),(23+k*9,-a+3,-13,3),(23+k*15,-a+1,-32+abs(k)*9,0)],C,5)
            tip((23,-a+6,9),(23,-a+1,26),4,C,5)
            if i==1:emit([[(9,-a+2,-24),(23,-a+4,9),(37,-a+2,-24)]],C)



def bird(i):
    pal=palette[i].split()
    base,cover,fringe,flight,end,crown,chest,belly,bill,leg=pal
    R=[69,48,46,59,66,59,65,70,51,67,56][i]
    L=J[6,2]/.57
    part(0)
    # Full keel with a rising, narrower rump.
    with at(k=(R,R,L)):
        breast(i,[(-1,0,0,0,-.29),(-.9,.48,.44,0,-.26),(-.67,.78,.79,0,-.19),
             (-.34,.95,.99,0,-.10),(.06,1,1.12,0,-.04),(.44,.9,1.04,0,.015),
             (.75,.66,.77,0,-.08),(.92,.34,.5,0,-.18),(1,0,0,0,-.22)],
            [belly,belly,chest,chest,chest if i in (1,2,4,8,9) else base,base,cover,base],16)
    for s in S:
        with mirror(s):wing(i,s,pal)
    part(6)
    length=[249,218,181,276,218,377,285,245,311,194,322][i]
    for j in range(-3,4):
        f=abs(j)/3
        l=length-f**1.6*[21,9,13,51,18,160,92,28,-104,18,109][i]
        if i==8:l-=104
        vane((j*4,6,L*.54),(j*(21 if i==8 else 14),10-f*10,l),14,
             base if i in (8,1,2,5) else flight,end if i!=1 else ivory,
             cover if i in (8,9) else None,.62 if i==10 else 0,3)
    feet(i,pal)
    r=[54,39,34,51,53,57,44,58,43,79,47][i]
    Y=[41,28,84,38,42,40,37,44,35,51,40][i]
    Z=-[86,119,191,111,85,110,109,89,127,94,100][i]
    if i==2:
        part(5)
        tube([(0,6,-45,41),(0,6,-104,33),(0,16,-124,30),(0,37,-132,26),(0,58,-135,24),(0,75,-148,24),(0,81,-182,25)],
             [belly,chest,chest,chest,crown,crown],10)
    else:
        with wash():oval((0,24,Z*.72),(r*.94,r*1.05,r*1.2),[chest,chest,chest,chest,base,base],12,6)
    part(5)
    with at((0,Y,Z),k=r):
        cols=[chest,chest,crown,crown,crown,crown,crown,crown]

        if i==2:cols[-3:]=[flight]*3
        if i==9:cols=[base]*8
        if i==5:
            a=np.arange(16)*pi/8
            rhead=[np.stack([np.sin(a)*sin(h*pi/8),a*0-.97*cos(h*pi/8),
                            1.08*np.cos(a)*sin(h*pi/8)],1) for h in range(9)]
            for h,(b,d) in enumerate(zip(rhead,rhead[1:])):
                for j in range(16):
                    edge=abs(7.5-j)
                    red=(h==4 and edge<1 or h==5 and edge<2 or h==6 and edge<2)
                    C=('a2452c' if h==5 else '893925') if red else cols[h]
                    k=(j+1)%16
                    emit([[b[j],b[k],d[k]],[d[k],d[j],b[j]]],C)
        else:oval(O,(1,.97,1.08),cols,12,8)
        for s in S:
            with mirror(s):
                if i==9:
                    with at((.426,.018,-.78),(0,-16,0)):
                        oval(O,(.55,.72,.215),['977252','d6bb90','e3cba1','dcc29a','b3885e'],10,5)
                        eye((0,0,-.177),.248,0,'c28432',horn)
                    tip((.41,.51,-.12),(.87,1.01,.23),.29,base,7)
                else:
                    eye((.797,.137,-.564),.192 if i in (1,3,8) else .213,57,
                        '554134' if i!=2 else 'd6aa4c',fringe if i not in (3,8,10) else ink)
                    if i in (3,8,10,2,0,6,7):
                        tube([(.57,.31,-.7,.07),(.82,.39,-.38,.133),(.94,.36,.03,.096),(.77,.24,.77,0)],
                             flight if i in (2,8) else cover,6)
                    if i in (0,4,5,6,7):
                        oval((.924,-.18,-.086),(.073,.19,.425),fringe,8,4,(11,0,0))
                if i in (3,10,2):
                    tip((.26,.61,.23),(.43,.73,1.65 if i!=2 else 2.5),.225,base if i!=2 else flight,6)
        d=[1.56,2.43,3.84,2.38,1.55,1.61,1.66,1.56,1.86,1.38,2][i]
        hook=i in (3,5,8,9,10)
        w=.36 if i!=2 else .26
        barrel([(-d,-(.49 if hook else .21),0,0),(-d+.056,-.276 if hook else -.2,.085,.107),
                (-d+.24,-.115,.184,.177),
                (-1.04,-.024,w*.85,.22),(-.68,-.04,w,.29)], [tint(bill,.72),bill,bill,bill],8)
        barrel([(-d+.13,-.285,0,0),(-1.13,-.294,w*.68,.099),(-.71,-.205,w,.192)],tint(bill,.67),8)
        if i==3:
            for j in range(-2,3):
                tip((j*.29,-.49,-.62),(j*.395,-1.78+abs(j)*.20,-.49),.248,base if j%2 else chest,6)
    part(0)
    if i==7:
        with wash():oval((0,1,-108),(42,46,38),['a24c1c','d68531','e2a143','d6842b','b65a1d'],12,5,e=.81)

def breast(i,rows,colors,n):
    a=np.arange(n)*2*pi/n
    R=[np.stack([w*np.sin(a),a*0+y,d*np.cos(a)+z],1) for y,w,d,x,z in rows]
    for h,(bottom,top) in enumerate(zip(R,R[1:])):
        for j in range(n):
            u,v=bottom[j-1],bottom[j]
            l,r=top[j-1],top[j]
            if i in (0,3,6,7,8,9,10) and h in ((2,3) if i in (7,9) else (1,2,3)) and 5<=j<=12:
                scale=i in (6,9)
                a=l*.79+u*.21; b=r*.79+v*.21
                k=(.46 if scale else .114)*(.93+.17*cos(2.2*j+3*h))
                p,q=(a+b)*.5+(b-a)*k,(a+b)*.5-(b-a)*k
                d=(u+v)*.406+(l+r)*.094
                with wash():emit([[u,v,d],[v,p,d],[p,v,r],[r,l,p],[p,l,q],[q,l,u],[u,d,q]],colors[h])
                C=palette[i].split()[1 if i==3 else 3]
                b=(q+p)*.42+d*.16
                if scale:
                    with wash():emit([[b,p,q]],colors[h])
                    emit([[d,p,b],[d,b,q]],C)
                else:
                    emit([[d,p,q]],tint(C,.79 if i==3 else 1.25))
            else:
                with wash():emit([[u,v,r],[r,l,u]],colors[h])

def build(nm):
    global parts,J,lift,tag,wash_ids
    washes.clear()
    tag=0;parts=[[] for _ in range(11)]
    i=names.index(nm)
    J=joints[nm]*1000
    if nm in birds:
        J/=sizes[i]
        lift=.22*(J[3,0]+50/sizes[i])+20/sizes[i]
        bird(i)
    else:ground(nm)
    t,c=unpack(sum(parts,[]))
    wash_ids=np.repeat([id(v) in washes for v,b,e in sum(parts,[])],[len(v) for v,b,e in sum(parts,[])])
    ids=np.repeat(np.arange(11),[sum(len(a) for a,b,e in g) for g in parts])
    axis=0 if nm in birds else 1 if nm=='penguin' else 2
    if nm in land:t[:,:,1]-=t[:,:,1].min()
    k=sizes[i]/np.ptp(t[:,:,axis])
    print(nm,len(t),'tris',np.bincount(ids),'scale',round(k*1000,4),flush=True)
    write(OUT/('sm_'+nm+'.glb'),t*k,np.c_[c,np.ones(len(c))],ids)


def read(name):
    data=(OUT/('sm_'+name+'.glb')).read_bytes()
    off=20+struct.unpack_from('<I',data,12)[0]
    J=json.loads(data[20:off]);assert J['nodes']==[dict(name='mesh',mesh=0)]
    def get(i):
        a=J['accessors'][i];b=J['bufferViews'][a['bufferView']]
        return np.frombuffer(data,'<u4' if a['componentType']==5125 else '<f4',offset=off+8+b['byteOffset'],count=b['byteLength']//4).reshape(a['count'],-1)
    out=[]
    for pr in J['meshes'][0]['primitives']:
        f=get(pr['indices']).reshape(-1,3)
        p,n,c,u,v=[get(pr['attributes'][a])[f] for a in ('POSITION','NORMAL','COLOR_0','TEXCOORD_0','TEXCOORD_1')]
        assert np.isfinite(n).all() and np.allclose(np.linalg.norm(n,axis=-1),1,atol=.001)
        assert not np.any(u[:,:,1]) and np.array_equal(u,u.round()) and not np.any(np.ptp(u[:,:,0],axis=1))

        assert not v[:,:,0].any() and (c[:,:,3]==1).all()
        return p.copy(),n.copy(),c[:,:,:3].copy(),v[:,:,1:].copy(),u[:,0,0].astype(int)

def pose(nm,mode):
    t,n,c,gl,ids=read(nm)
    j=joints[nm]
    def turn(mask,o,r):
        t[mask]=(t[mask]-o)@r.T+o
        n[mask]=n[mask]@r.T
    def x(a):return rot(math.degrees(a))
    def y(a):return rot(0,math.degrees(a))
    def z(a):return rot(0,0,math.degrees(a))
    if nm in birds:
        fold=mode in ('fold','peck')
        phase={'soar':.22,'beat':.99,'low':-.91}.get(mode,0)
        for k in (3,4,1,2):
            s=1 if k%2 else -1
            mask=ids==k
            if k>=3:
                if fold:
                    t[mask,:,0]=j[k,0]-.82*(t[mask,:,0]-j[k,0])
                    t[mask,:,1]-=.01
                else:turn(mask,j[k],z(s*sin(phase-.9)*.55))
            else:
                r=y(-s*1.28)@z(-s*.55) if fold else z(s*(sin(phase)*.78+.1))
                turn(mask|(ids==k+2),j[k],r)
        if fold:
            t[ids==5,:,1]+=.02
            turn(ids==5,j[5],y(sin(4)*.7 if mode=='peck' else 0)@x(-1.1 if mode=='peck' else 0))
            t[:,:,1]+=.22*(j[3,0]+.05)+.02
    else:
        leg={'run':.91,'bound':-.82}.get(mode,0)
        for k in range(7,11):
            same=nm in ('hare','squirrel','fennec','frog')
            s=1 if (k<9 if same else k in (7,10)) else -1
            turn(ids==k,j[k],x(.75*s*leg))
        for k in (1,2):turn(ids==k,j[k],z((3-2*k)*(.12+abs(leg)*.35)))
        turn(ids==5,j[5],y(0 if leg else .13)@x(.06))
        turn(ids==6,j[6],y(leg*.28)@x(.08))
    return t,n,c,gl,ids

def studio(group,edition,night=False,far=False,floor=False):
    sc=bpy.context.scene
    for ob in list(sc.objects):bpy.data.objects.remove(ob,do_unlink=True)
    sc.render.engine='CYCLES'
    sc.cycles.samples=8 if edition<3 else 16
    sc.cycles.max_bounces=1
    sc.cycles.use_denoising=True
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
    def sunlamp(r,col,power):
        o=obj(bpy.data.lights.new('key','SUN'));o.rotation_euler=r;o.data.color=col;o.data.angle=.32;o.data.energy=power
    sunlamp((0,-.82,.42),(.4,.56,1) if night else (1,.84,.67),.69 if night else 3.35)
    sunlamp((0,2.17,.84),(.55,.78,1),1.5 if night else 3.1)
    sunlamp((1.08,.6,0) if floor else (.3,.6,0),(.79,.84,1),.18 if night else 1.42 if floor else .71)
    mat=bpy.data.materials.new('pigment');mat.use_nodes=True
    nt=mat.node_tree;bs=nt.nodes['Principled BSDF']
    for k,v in [('pigment','Base Color'),('glow','Emission Color')]:
        attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name=k
        nt.links.new(attr.outputs[0],bs.inputs[v])
    bs.inputs['Emission Strength'].default_value=2.7 if night else .5
    bs.inputs['Roughness'].default_value=.62
    bs.inputs['Specular IOR Level'].default_value=.22
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    bg.inputs[0].default_value=(.033,.055,.1,1) if night else (.24,.31,.39,1)
    bg.inputs[1].default_value=.62
    isbird=group[0] in birds
    modes=[('soar',26,48),('fold',61,14),('beat',-46,-16)] if isbird else [('idle',40,14),('run',78,10),('bound',-29,41)]
    if edition==2:
        modes=[('low',-4,23),('fold',87,11),('peck',-39,22)] if isbird else [('idle',6,6),('bound',105,19),('run',-49,27)]
    if edition>=3:
        modes=[('soar',-23,49),('fold',53,13),('beat',69,18)] if isbird else [('idle',34,15),('run',74,12),('bound',-54,29)]
    cols=3.52
    cam.location=(cols*.5,-.34*len(group),10)
    cam.data.ortho_scale=max(cols,.68*len(group))
    res=340 if edition<3 or far else 495
    sc.render.resolution_x=int(cols*res);sc.render.resolution_y=int(.68*len(group)*res)
    V=[];N=[];C=[];E=[]
    if floor:
        sc.cycles.samples=16
        sc.render.resolution_x=2048;sc.render.resolution_y=1190
        cam.data.ortho_scale=6.15
        cam.location=(0,-10,5.5)
        cam.rotation_euler=(Vector((0,0,.22))-cam.location).to_track_quat('-Z','Y').to_euler()
        bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.001))
        platform=bpy.data.materials.new('earth');platform.use_nodes=True
        platform.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.173,.171,.143,1)
        bpy.context.object.data.materials.append(platform)
        sc.cycles.max_bounces=2
        for row,band in enumerate((birds[:6],birds[6:],land[:5],land[5:])):
            for j,nm in enumerate(band):
                az=[-38,47,-58,49,-35,45][j]*(-1 if row%2 else 1)
                t,n,c,gl,ids=pose(nm,'fold' if row<2 else 'idle')
                r=rot(90)@rot(0,180+az)
                t=t@r.T
                k=min(.865/np.ptp(t[:,:,0]),.615/np.ptp(t[:,:,2]),.96/np.ptp(t[:,:,1]))
                t*=k
                t[:,:,:2]-=(t.min((0,1))+t.max((0,1)))[:2]*.5
                if nm=='frog':t[:,:,1]+=.16
                t+=((j+.5-len(band)/2)*5.94/len(band),(1.5-row)*1.74,0)
                V.append(t);N.append(n@r.T);C.append(c);E.append(c*gl)
        group=['wildlife']
    for row,nm in enumerate([] if floor else group):
        for col,(mode,az,el) in enumerate(modes+modes[:2]):
            t,n,c,gl,ids=pose(nm,mode)
            dist=20 if col>=3 or far else 4
            size=(1.75 if isbird else 1.45)*(.72 if nm in 'kitehawk owl heronet gull penguin'.split() else 1)
            # Project each camera crop into an orthographic atlas, retaining depth.
            r=rot(el)@np.diag([-1,1,-1])@rot(0,az)
            t=(t-(t.min((0,1))+t.max((0,1)))*.5)@r.T*size
            n=n@r.T
            uv=t[:,:,:2]/(dist-t[:,:,2:])
            zoom=min(.935/np.ptp(uv[:,:,0]),.606/np.ptp(uv[:,:,1])) if dist==4 else 1.72
            t[:,:,:2]=(uv-(uv.min((0,1))+uv.max((0,1)))*.5)*zoom
            t[:,:,2]*=zoom/dist
            t+=((col+.5 if col<3 else 3.25),(-row-.5)*.68+(0 if col<3 else .15 if col==3 else -.15),0)
            V.append(t);N.append(n);C.append(c);E.append(c*gl)
    m=bpy.data.meshes.new('plate')
    v=np.concatenate(V).reshape(-1,3)
    m.from_pydata(v.tolist(),[],np.arange(len(v)).reshape(-1,3).tolist());m.update()
    m.shade_smooth();m.normals_split_custom_set(np.concatenate(N).reshape(-1,3).tolist())
    for k,a in [('pigment',C),('glow',E)]:
        layer=m.color_attributes.new(k,'FLOAT_COLOR','POINT')
        layer.data.foreach_set('color',np.c_[np.concatenate(a).reshape(-1,3),np.ones(len(v))].astype('f').ravel())
    m.materials.append(mat);obj(m)
    label=('night' if night else 'far' if far else 'round'+str(edition))+'_'+group[0]
    if floor:label='wildlife'
    sc.render.filepath=str(PIC/(label+'.png'));bpy.ops.render.render(write_still=True)

def main():
    chosen=[nm for nm in birds+land if nm in args or ('birds' in args and nm in birds) or ('land' in args and nm in land)] or birds+land
    if 'read' not in args:
        for nm in chosen:build(nm)
    edition=next((int(a.split('=')[1]) for a in args if a.startswith('plate=')),0)
    if 'floor' in args:studio(chosen,3,floor=True)
    for batch in (birds[:6],birds[6:],land[:5],land[5:]):
        q=[nm for nm in batch if nm in chosen]
        if not q:continue
        if edition:studio(q,edition)
        if 'night' in args:studio(q,3,True)
        if 'far' in args:studio(q,3,False,True)




# Ground forms in millimetres. Sleeves extend past the actual joint so the
# rounded end of a limb stays inside its socket through a stride.
def ear(kind,color):
    if kind=='hare':
        rows=[(0,19,15,0,0),(51,34,21,3,0),(133,38,18,6,6),(190,29,13,9,15),(222,18,9,9,24),(237,0,0,8,32)]
    elif kind=='fennec':
        rows=[(0,29,18,0,0),(26,49,24,1,0),(67,55,22,6,6),(111,40,16,14,14),(145,22,11,19,25),(170,0,0,21,35)]
    else:
        rows=[(0,12,10,0,0),(20,24,16,1,0),(38,23,15,3,6),(56,14,10,5,11),(79,6,6,7,20),(96,0,0,9,31)]
    # An inward scoop with a warm lining and a dark rolled margin.
    rr=[]
    for y,w,d,x,z in rows:
        rr.append([(x+w*a,y,z+d*b) for a,b in [(0,.95),(.71,.69),(1,-.12),(.86,-.87),(.64,-1),(.41,-.63),(0,-.47),(-.41,-.63),(-.64,-1),(-.86,-.87),(-1,-.12),(-.71,.69)]])
    for h,(a,b) in enumerate(zip(rr,rr[1:])):
        for j in range(12):
            C=color if h<3 else '4b3027' if h==3 else horn
            if 4<=j<8 and h<4:C=['654033','935e4d','bf8471','925641'][h]
            if j in (3,8) and h<4:C='e0bb83'
            k=(j+1)%12
            emit([[a[j],a[k],b[k]],[a[j],b[k],b[j]]],C)
    if kind=='squirrel':
        for j in range(3):tip((j*7-4,45,14),(j*9-4,88-j*5,33+j*5),7,color,5)
    else:
        for j in range(3):tip((j*7-9,15,-7),(j*13-12,49-6*j,-19),9,'e6ceaa',6)

def mammal(nm):
    h=nm=='hare';f=nm=='fennec'
    coat,shadow,flame,cream=('987353','624839','bc8c5a','e1ccb1') if h else ('cca069','90532d','dcab68','ebe0c7') if f else ('a94d26','702e1c','ca6b35','e6c5a0')
    # pear-shaped pelvis, saddle, forward-leaning chest
    with wash():
        if h:
            lat([(82,0,0,0,57),(100,74,146,0,40),(143,108,218,0,30),(200,121,242,0,13),
                 (267,119,231,0,14),(319,99,200,0,9),(352,73,149,0,17),(372,0,0,0,17)],
                [cream,cream,flame,coat,coat,shadow,shadow],18)
        elif f:
            lat([(78,0,0,0,-118),(89,33,82,0,-105),(117,55,129,0,-85),(152,62,138,0,-91),
                 (185,54,122,0,-103),(207,34,91,0,-122),(219,0,0,0,-147)],
                [cream,cream,flame,coat,coat,shadow],16)
        else:
            lat([(51,0,0),(72,58,87,0,-43),(111,76,119,0,-54),(157,70,126,0,-61),
                 (201,61,114,0,-81),(240,56,86,0,-110),(275,41,63,0,-133),(288,0,0,0,-124)],
                [cream,cream,flame,coat,coat,coat,shadow],16)
        x,y,z=J[5]
        r=94 if h else 63 if f else 60
        oval((0,y-6,z-11),(r*.84,r*1.12,r*.92),[cream,cream,cream,flame,coat,coat],12,6,(26,0,0))
    part(6)
    if h:
        with wash():oval((0,222,262),(57,61,108),[cream,cream,cream,cream,coat,shadow,shadow],12,7,(-25,0,0))
    elif f:
        with wash():tube([(0,138,-28,24),(0,139,47,36),(0,97,122,47),(0,67,203,54),(0,64,271,45),(0,78,318,31),(0,108,366,0)],
                         [coat,flame,flame,coat,shadow,horn],12)
        for s in S:
            with mirror(s):tip((20,74,249),(32,96,333),22,shadow,7)
    else:
        path=np.array([(0,143,-9,23),(0,126,66,40),(0,117,145,62),(0,146,218,80),(0,229,253,86),
                       (0,316,234,91),(0,386,177,87),(0,405,104,66),(0,396,45,43),(0,359,-6,0)])
        def soften(path):
            a=path[:-1];b=path[1:]
            return np.vstack([a[0],np.stack([.73*a+.27*b,.27*a+.73*b],1).reshape(-1,4),b[-1]])
        with wash():tube(soften(path),[shadow,coat,coat,flame,flame,flame,flame,coat,coat,coat,coat,flame,flame,coat,coat,shadow,shadow,shadow,shadow],12)
        for s in S:
            with mirror(s):
                for j in range(6):
                    a=j*.49-1.21
                    tube([(44,252+130*sin(a),125+133*cos(a),23),
                          (71,252+138*sin(a+.31),125+138*cos(a+.31),21),
                          (68,252+169*sin(a+.79),125+169*cos(a+.79),0)],flame if j%2 else coat,7)
    part(5)
    with at((0,y+.57*r,z-.68*r),k=r):
        with wash():
            oval(O,(1,.94,1.12),[cream,cream,flame,coat,coat,coat,shadow,coat],16,8)
            barrel([(-1.83 if f else -1.47,-.29,0,0),(-1.52 if f else -1.25,-.32,.31,.22),
                    (-1.13 if f else -.94,-.27,.45,.35),(-.69,-.19,.64,.52),(-.3,-.15,.72,.61)],
                    [cream,cream,flame,coat],12)
        for s in S:
            with mirror(s):
                oval((.224,-.442,-1.04 if not f else -1.17),(.29,.234,.32),cream,10,5)
                if f:
                    tip((.65,-.24,-.26),(1.21,-.4,.35),.37,cream,8)
                    tip((.62,-.44,-.26),(.9,-.81,.23),.27,cream,7)
                oval((.771,-.038,-.63),(.34,.267,.105),cream,10,5,(0,-48,0))
                eye((.747,.071,-.708),.175 if f else .195,48,'754529',shadow)
                tube([(.42,.31,-.85,.035),(.659,.373,-.63,.09),(.897,.282,-.27,0)],flame if h else cream,7)
                for j in range(3):
                    a=.28+.29*j; b=.12-.22*j
                    gem((.224+.29*sin(a)*cos(b),-.442+.234*sin(b),
                         (-1.17 if f else -1.04)-.32*cos(a)*cos(b)),.042,shadow)
                with at((.47,.59,.13),(19+15*(s<0) if h else 7,-19,-(14 if h else 23 if f else 11)),1/r):
                    ear(nm,coat)
        oval((0,-.259,-1.72 if f else -1.423),(.186,.123,.114),[horn,ink,ink,horn],9,4)
        rod((0,-.31,-1.42),(0,-.54,-1.344),.022,horn,5)
    for s in S:
        with mirror(s):
            for hind in (False,True):
                k=9 if hind else 7
                part(k+(s<0));x,y,z=J[k]
                w=36 if h else 20 if f else 19
                if hind:
                    with wash():oval((x,y+9,z),(w*1.98,w*3.49,w*2.91),[flame,coat,coat,coat,coat,shadow],12,6,(24,0,0))
                    rows=[(x,y,z-11,1.52*w),(x*1.22,y*.56,z-w*.87,w*1.17),(x*1.23,y*.32,z+1.51*w,w*.68),(x*1.22,w*.56,z+1.25*w,w*.57)]
                else:
                    rows=[(x*.78,y+32,z,w*.64),(x*1.1,y*.92,z,w*1.2),(x*1.11,y*.61,z+12,w*.93),(x*1.09,y*.24,z-w*.75,w*.57),(x*1.09,.55*w,z-w,w*.53)]
                    if nm=='squirrel':
                        rows=[(x*.67,y+16,z,w*.83),(x*1.22,y*.83,z+9,w*1.23),(x*1.1,y*.59,z-16,w*.67),(x*.69,y*.55,z-64,w*.53)]
                with wash():tube(rows,([coat,flame,cream] if len(rows)==4 else [coat,coat,flame,cream]),9)
                if hind:oval(rows[-2][:3],(.7*w,.7*w,.73*w),flame,8,4)
                x,yy,z,_=rows[-1]
                py=.49*w if hind or nm!='squirrel' else yy
                l=w*(2.26 if hind and not f else 1.37)
                oval((x,py,z-.64*l),(.82*w,.49*w,l),cream if nm!='squirrel' else flame,10,6)
                for j in range(-1,2):
                    oval((x+j*w*.435,py-.1*w,z-l*1.31+abs(j)*.16*w),(.29*w,.32*w,.62*w),tint(cream,.85) if h or f else shadow,6,4)

def ground(nm):
    if nm in land[:3]:mammal(nm)
    elif nm in ('lizard','skink'):reptile(nm)
    else:globals()[nm]()



def amphibian_toes(p,width,length,color,count=4):
    x,y,z=p
    for k in np.linspace(-1,1,count):
        tube([(x,y,z,width),(x+k*length*.26,y*.62,z-length*.45,width*.67),
              (x+k*length*.61,width*.68,z-length*(1-.28*abs(k)),width*.59)],color,6)
        oval((x+k*length*.61,width*.69,z-length*(1-.28*abs(k))),(width*.88,width*.68,width*1.05),color,6,3)

def frog():
    reed='737841';moss='525e34';mud='393827';light='c2ac58';cream='ddcb93'
    with wash():
        lat([(19,0,0,0,31),(27,69,92,0,34),(39,92,120,0,26),(71,108,120,0,33),
             (94,99,107,0,32),(118,73,89,0,32),(143,0,0,0,11)],
            [cream,cream,light,moss,moss,reed],20)
    for s in S:
        with mirror(s):
            tube([(61,111,-27,11),(59,118,16,9),(52,110,76,8),(31,86,132,0)],light,8)
            for x,y,z,r in [(25,132,21,13),(37,124,54,10),(82,101,30,11),(71,102,71,8)]:
                oval((x,y,z),(r,6,r*1.35),mud,8,4,(8,0,-23))
    part(5)
    with wash():
        lat([(25,0,0,0,-63),(32,60,71,0,-61),(53,90,91,0,-61),(65,101,104,0,-60),
             (72,100,104,0,-60),(93,91,87,0,-59),(113,76,66,0,-54),(137,0,0,0,-36)],
            [cream,cream,cream,mud,reed,reed,moss],18)
    for s in S:
        with mirror(s):
            oval((54,111,-83),(35,36,40),[mud,mud,moss,reed,reed,light],12,6)
            eye((71,119,-112),19,28,'c49332',mud)
            oval((30,92,-139),(6,4,9),mud,8,4,(35,0,0))
            part(7+(s<0))
            with wash():tube([(71,76,-23,22),(113,60,-5,27),(122,44,-7,20),(137,17,-65,14),(133,11,-79,10)],[moss,reed,reed,light],10)
            oval((113,57,-8),(28,25,26),moss,9,5)
            amphibian_toes((133,11,-75),6,57,light)
            part(9+(s<0))
            oval((111,71,79),(52,48,88),[cream,light,reed,moss,reed,reed,reed],12,7,(12,-26,0))
            tube([(141,73,18,26),(165,44,64,26),(144,31,153,20),(125,24,165,16),(132,14,85,13)],[moss,reed,moss,light],10)
            oval((162,46,62),(26,27,29),moss,9,5)
            oval((126,25,155),(19,20,21),light,8,4)
            amphibian_toes((131,13,88),7,59,light)
            with at((111,71,79),(12,-26,0)):
                for j in range(3):
                    oval((16,42 if j==1 else 39,32*j-32),(13,11,10),mud,7,4)
        part(5)

def reptile(nm):
    sk=nm=='skink'
    scale=1 if not sk else .6/.7
    warm,base,line,flank,chin,spots=('705139','332f29','d2ad67','191f20','958166','946338') if sk else ('caa36a','977046','e0be79','724633','e6c790','583929')
    def stripes(rows,n=20):
        a=np.arange(n)*2*pi/n
        rings=[np.stack([np.sin(a)*w,np.full(n,y)+np.cos(a)*h,np.full(n,z)],1) for z,y,w,h in rows]
        for i,(b,c) in enumerate(zip(rings,rings[1:])):
            for j in range(n):
                k=(j+1)%n
                m=min(j,n-j-1)
                C=([base,warm,base,line,flank,flank,line,chin,chin,chin] if sk else
                   [warm,base,base,line,flank,base,warm,chin,chin,chin])[m]
                if not sk and i%3==1 and m in (1,2,5):C=spots
                if sk and i%3==0 and m==1:C=base
                emit([[b[k],b[j],c[j]],[c[j],c[k],b[k]]],C)
    with at(k=scale):
        stripes([(-203,86,26,28),(-174,81,46,41),(-149,78,51,42),(-121,71,62,46),
                 (-91,67,67,51),(-61,61,69,53),(-28,58,69,51),(0,58,66,49),(31,61,60,43),(61,65,46,36),(89,63,27,26),(109,60,0,0)])
        part(6)
        stripes([(20,58,0,0),(51,63,44,36),(85,65,48,40),(120,62,44,35),(163,54,37,31),(217,40,28,25),(278,27,21,19),(341,16,13,12),(385,13,7,7),(421,22,0,0)])
        part(5)
        with at((0,8 if sk else 0,-16 if not sk else 0),k=(1,.89 if sk else 1,.93 if not sk else 1)),wash():
            lat([(47,0,0,0,-208),(53,39,48,0,-213),(67,56,69,0,-209),(73,62,71,0,-209),
                 (79,63,71,0,-209),(103,57,65 if sk else 54,0,-206),(124,44,49,0,-206),(132,26,26,0,-204),(134,0,0,0,-197)],
                [chin,chin,chin,flank,warm,base,base,base],16)
        for s in S:
            with mirror(s):
                part(5)
                if not sk:
                    tube([(25,117,-236,8),(49,119,-219,10),(55,110,-183,0)],line,7)
                oval((43,101 if sk else 105,-228),(14,15,24),base,9,5)
                eye((53,101 if sk else 105,-236),11,64,'9d662b',line)
                oval((25,99 if sk else 98,-261 if sk else -252),(5,3,7),flank,7,4,(34,-14,0))
                tip((56,103,-219),(52,86,-146),9,flank,7)
                for j in range(3):oval((58-j*2,83,-206+15*j),(7,5,7),line,7,4)
                for hind in (True,False):
                    part((9 if hind else 7)+(s<0));x,y,z=J[9 if hind else 7]/scale
                    sign=-1 if hind else 1
                    xl=120 if not sk else 85
                    with wash():
                        tube([(x-15,y,z,18),(x+18,y,z,25 if hind else 20),(xl-16,y-12,z+sign*38,20),
                              (xl,y-23,z+sign*39,16),(xl+11,15,z-sign*9,12),(xl+22,10,z-sign*23,8)],
                             [base,base,warm,base,line],9)
                    oval((xl-6,y-18,z+sign*38),(20,18,18),base,9,5)
                    amphibian_toes((xl+17,10,z-sign*23),4.3,47 if not sk else 33,warm,5)

def crab():
    shell='87492d';deep='4c2d20';warm='b56c41';cream='e2bc83'
    with wash():
        lat([(47,0,0,0,33),(55,95,86,0,35),(76,134,118,0,29),(103,156,132,0,20),
             (114,154,126,0,22),(138,121,98,0,24),(155,74,61,0,16),(164,0,0,0,14)],
            [cream,cream,deep,warm,shell,shell,warm],20)
    for s in S:
        with mirror(s):
            part(0)
            for j in range(5):
                a=(j-2)*.42
                tip((121*cos(a),105,22+96*sin(a)),(178*cos(a),121,22+158*sin(a)),18,shell,6)
            for j in range(3):
                oval((43+25*j,157-j*7,-14+23*j),(14-j,6,19-j*2),cream,8,4,(0,-12,-17))
            part(5)
            tube([(35,94,-48,14),(47,133,-102,11),(47,156,-112,12)],deep,8)
            eye((47,161,-116),16,18,'a15d33',deep)
            part(7+(s<0))
            with wash():tube([(91,95,11,19),(147,83,-45,29),(192,66,-95,25),(186,94,-153,28),(165,119,-173,31)],
                             [deep,shell,warm,shell],9)
            with at((144,135,-179),(0,-20,22)):
                oval(O,(61,45,52),[cream,cream,warm,shell,shell,warm],12,6)
                tube([(-25,-19,-18,26),(-64,-22,-38,17),(-98,-6,-45,11),(-118,14,-43,0)],[shell,cream,deep],8)
                tube([(-22,18,-12,27),(-52,35,-27,21),(-86,44,-42,13),(-114,32,-44,0)],[warm,cream,deep],8)
                for j in range(2):tip((-51-j*17,24,-38),(-55-j*18,6,-37),8,cream,5)
            part(9+(s<0))
            for j in range(4):
                z=j*52-39; x=271-abs(j-1)*17
                tube([(99,83,21+j*22,17),(164,64,z*.86,20),(x-31,107,z*1.13,14),
                      (x,69,z*1.39,13),(x+11,34,z*1.53,8),(x,0,z*1.67,0)],
                     [deep,shell,cream,warm,deep],8)
                oval((x-31,107,z*1.13),(15,14,15),cream,8,4)



def penguin():
    slate='283746';back='36485a';black='1c232a';snow='e9e5d7';gold='ca883c'
    def mantle(rows,n,pattern):
        a=np.arange(n)*2*pi/n
        rr=[np.stack([w*np.sin(a),y+a*0,z+d*np.cos(a)],1) for y,w,d,z in rows]
        for i,(b,c) in enumerate(zip(rr,rr[1:])):
            for j in range(n):
                k=(j+1)%n
                f=abs(j+.5-n*.5)
                C=snow if f<pattern[i] else slate if f<.36*n else back
                if i>=6 and pattern[i]-1<=f<pattern[i]:
                    lo,hi=(j,k) if j<n/2 else (k,j)
                    tri=[[b[j],b[k],c[hi]],[c[hi],c[lo],b[lo]]] if lo==j else [[b[j],b[k],c[hi]],[c[hi],b[lo],c[lo]]]
                    emit(tri[:1],snow)
                    emit(tri[1:],slate)
                else:emit([[b[j],b[k],c[k]],[b[j],c[k],c[j]]],C)
    mantle([(28,0,0,34),(53,88,111,42),(105,155,172,27),(175,194,203,17),(260,202,206,6),
             (347,196,201,-2),(419,172,181,-12),(475,146,154,-19),(526,131,130,-21),
             (572,111,112,-29),(594,0,0,-29)],24,[6,6,6,6,6,6,5,4,3,2])
    part(6)
    barrel([(64,163,58,48),(171,131,81,69),(226,90,69,34),(290,47,0,0)],slate,10)
    part(5)
    with wash():oval((0,628,-38),(146,170,150),[slate,slate,black,black,black,black,slate,slate,back,back],20,10)
    barrel([(-333,603,0,0),(-310,622,24,16),(-242,637,41,26),(-181,641,51,38),(-138,640,56,43)],
           [horn,black,black,black],12)
    barrel([(-312,601,0,0),(-256,603,32,14),(-149,602,46,24)],[gold,'bc672c'],10)
    for s in S:
        with mirror(s):
            part(5)
            eye((106,661,-132),18,49,'79634f',black)
            with wash():
                tube([(115,570,-90,26),(133,599,-55,34),(134,633,-4,26),(117,668,29,17),(92,698,47,0)],
                     [snow,'e6bb66',gold,'ab572c'],10)
            part(1+(s<0))
            with wash():tube([(131,468,-43,24,51),(177,428,-46,39,83),(209,366,-36,35,89),
                              (246,265,2,29,72),(272,195,53,21,46),(286,152,114,0,0)],
                             [slate,back,back,slate,black],12)
            part(9+(s<0))
            tube([(88,129,0,57),(95,52,-8,46),(96,26,-72,36)],[slate,black],10)
            oval((92,24,-95),(66,24,112),horn,12,6)
            for j in range(-1,2):
                tube([(93+22*j,26,-95,25),(94+46*j,17,-181+abs(j)*14,15),(95+58*j,6,-224+abs(j)*21,0)],[horn,black],7)
                if j<1:emit([[(94+46*j,16,-181+abs(j)*14),(94,21,-91),(94+46*(j+1),16,-181+abs(j+1)*14)]],horn)

def hedgecone():
    nut='70442b';deep='442d20';wood='9e6437';cream='d6b68a'
    with wash():oval((0,123,62),(129,109,164),[cream,cream,wood,nut,deep,deep,deep,deep],16,8)
    # Shingled seed scales with darker bases and bevelled honey-coloured lips.
    for k in range(8):
        t=-1.02+k*.297
        for j in range(11-(k%2)):
            a=(j-5+.5*(k%2))*.326
            x=sin(a)*cos(t);y=cos(a)*cos(t);z=sin(t)
            p=(x*113,126+y*98,62+z*143)
            with at(p,(math.degrees(-t),0,-math.degrees(a))):
                col=[nut,wood,'82502a','935932'][(j*3+k*5)%4]
                barrel([(-25,0,0,0),(4,18,25*cos(t*.54),14),(29,31,21*cos(t*.54),10),(48,39,0,0)],
                       [deep,col,tint(col,1.29)],6)
    part(5)
    with wash():
        barrel([(-163,74,0,0),(-135,79,29,25),(-108,96,54,48),(-74,114,82,71),(-35,126,85,79),(10,123,68,71),(50,123,0,0)],
               [nut,wood,cream,cream,nut,nut],14)
    oval((0,84,-151),(22,17,17),ink,9,5)
    for s in S:
        with mirror(s):
            part(5)
            oval((54,118,-98),(17,19,19),nut,9,4)
            eye((64,126,-114),13,52,'6d4527',deep)
            oval((77,165,-56),(24,33,15),deep,9,4,(0,-34,-21))
            oval((84,168,-66),(16,23,9),'ad6f53',8,4,(0,-34,-21))
            for k in (7,9):
                part(k+(s<0))
                x,y,z=J[k]
                tube([(x,y+14,z,22),(x+17,27,z+8,17),(x+19,19,z-2,15),(x+18,12,z-20,13)],[nut,deep,deep],9)
                for j in (-1,0,1):tip((x+17+j*9,13,z-14),(x+20+13*j,0,z-44),8,horn,6)

def tumblebeetle():
    bronze='965e33';rim='ba8743';shell='533d29';dark='272421';soil='533c28'
    # Compressed dung with a ragged crust of dried grass.
    ball((0,103,-147),(102,103,103),soil,14,m=10)
    rng=np.random.default_rng(27)
    for j in range(37):
        d=norm(rng.normal(size=3))
        p=(0,103,-147)+d*93
        oval(p,(15,12,21),[tint(soil,1.23),tint(soil,.8),'82603a'][j%3],6,3,rng.uniform(0,180,3))
    oval((0,94,146),(86,63,104),dark,14,7)
    with wash():oval((0,119,81),(83,56,61),[dark,shell,bronze,bronze,rim,shell],14,6)
    part(5)
    oval((0,103,22),(59,38,53),shell,12,6)
    tube([(0,112,4,17),(0,150,-7,13),(0,184,11,9),(0,196,41,0)],[dark,bronze,rim],7)
    for s in S:
        with mirror(s):
            part(5)
            eye((48,120,-1),10,55,'815b30',dark)
            tube([(29,98,0,5),(49,118,-26,4),(69,146,-33,7)],[dark,rim],6)
            part(0)
            with wash():oval((39,123,171),(49,54,79),[dark,shell,bronze,bronze,bronze,rim],12,6,(13,0,0))
            for j in range(3):
                x=14+j*23
                tube([(x,150,120,3),(x+3,176-7*abs(j-1),151,4),(x+3,171-7*abs(j-1),179,4),(x,151-7*abs(j-1),214,3),(x,110,236,0)],rim,6)
            for j in range(3):
                part((7 if j==0 else 9)+(s<0))
                y=67 if j==0 else 13;z=j*73+31
                tube([(36,98,67 if j==0 else z,17),(100,65,z,17),(126,101,z+36*(j-1),11),
                      (143,y+19,z+64*(j-1),13),(127,y,z+83*(j-1),8),(91 if j==0 else 147,67 if j==0 else 0,z+106*(j-1),0)],
                     [shell,bronze,dark,shell,dark],7)
                for k in range(2):
                    pos=np.array((126,101,z+36*(j-1)))*(1-.36*(k+1))+np.array((143,y+19,z+64*(j-1)))*.36*(k+1)
                    tip(pos,pos+(21,8,3),7,bronze,5)



def audit():
    def hull(q):
        return BVHTree.FromPolygons(q.reshape(-1,3).tolist(),np.arange(q.size//3).reshape(-1,3).tolist(),all_triangles=True)
    for nm in birds+land:
        t,n,c,e,ids=read(nm)
        isbird=nm in birds
        axis=0 if isbird else 1 if nm=='penguin' else 2
        assert abs(np.ptp(t[:,:,axis])-sizes[names.index(nm)])<1e-6
        assert isbird or abs(t[:,:,1].min())<1e-6
        assert 0<=ids.min()<=ids.max()<=10
        assert (e.max()>0.5)==(nm in ('cinderwing','lanternfinch'))
        assert np.all(c>=0) and c.max()<.88
        if 'islands' in args:
            # Include contacts between meshes that share no vertices.
            root=list(range(len(t)))
            def find(i):
                while root[i]!=i:
                    root[i]=root[root[i]]
                    i=root[i]
                return i
            visited={}
            for a,row in enumerate(t.tolist()):
                for v in row:root[find(a)]=find(visited.setdefault(tuple(v),a))
            b=hull(t)
            for a,k in b.overlap(b):
                root[find(a)]=find(k)
            index=np.array([find(i) for i in range(len(t))])
            for key in np.unique(index):
                mask=index==key
                if mask.sum()<len(t)/2:
                    print(nm,'island',ids[mask][0],mask.sum(),np.rint(t[mask].mean((0,1))*1000).astype(int))
        failed=[]
        for mode in (['fold','peck','soar','beat','low'] if isbird else ['idle','run','bound']):
            p=pose(nm,mode)[0]
            body=hull(p[ids==0])
            for k in sorted(set(ids)-{0}):
                parent=hull(p[ids==k-2]) if k in (3,4) else body
                if not parent.overlap(hull(p[ids==k])):failed.append((mode,int(k)))
            if mode=='fold':
                foot=p[ids==0,:,1].min()
                wing=p[(ids>=1)&(ids<=4),:,1].min()
        print('audit',nm,len(t),('foot/wing mm %.2f %.2f'%(foot*1000,wing*1000) if isbird else ''),failed,flush=True)
        assert not failed and (not isbird or (abs(foot)<.001 and wing>=0))
        assert (1500<=len(t)<=3000 if isbird else 2000<=len(t)<=4000)
if __name__=='__main__':
    main()
    if 'check' in args:audit()


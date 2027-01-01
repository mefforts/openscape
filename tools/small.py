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
    J=dict(asset=dict(version='2.0',generator='small.py'),meshes=[],nodes=[],materials=[],
           bufferViews=[],accessors=[],scene=0,scenes=[dict(nodes=[])])
    def add(a,idx=False):
        ar=np.ascontiguousarray(a,dtype='<u4' if idx else '<f4')
        assert np.isfinite(ar).all()
        J['bufferViews'].append(dict(buffer=0,byteOffset=len(raw),byteLength=ar.nbytes,target=34963 if idx else 34962))
        raw.extend(ar.tobytes())
        J['accessors'].append(dict(bufferView=len(J['bufferViews'])-1,componentType=5125 if idx else 5126,count=len(ar),type='SCALAR' if idx else 'VEC'+str(ar.shape[1]),min=np.atleast_1d(ar.min(0)).tolist(),max=np.atleast_1d(ar.max(0)).tolist()))
        return len(J['accessors'])-1
    m=bpy.data.meshes.new('mesh')
    m.from_pydata(t.reshape(-1,3).tolist(),[],np.arange(t.size//3).reshape(-1,3).tolist())
    assert not m.validate()
    m.update()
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
    bpy.data.meshes.remove(m)
    J['nodes']=[dict(name='mesh',mesh=0)]
    J['scenes'][0]['nodes']=[0]
    prim=[]
    J['meshes']=[dict(name='mesh',primitives=prim)]
    for alpha in np.unique(c[:,4]):
        mask=c[:,4]==alpha
        k=c[mask]
        data=np.c_[n[mask],k[:,:3],k[:,4],part[mask],np.zeros((len(k),2)),k[:,3]]
        packed=np.c_[t[mask].reshape(-1,3),np.repeat(data,3,axis=0)].astype('<f4')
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
joints={};counts={}
def part(i,p):
    global tag
    tag=i
    piv[i]=P+A@p
def begin(i):
    global parts,piv,tag,idx,name
    idx=i;name=names[i];parts=[[] for k in range(11)];piv=np.zeros((11,3));tag=0
def finish():
    t,c=unpack(sum(parts,[]))
    c=np.c_[c,np.where(c[:,3]<0,.36,1)]
    c[:,3]=np.maximum(0,c[:,3])
    ids=np.repeat(np.arange(11),[sum(len(a) for a,b,e in g) for g in parts])
    axis=0 if idx<18 else 1 if idx==24 else 2
    k=sizes[idx]/np.ptp(t[:,:,axis])
    delta=np.zeros(3)
    if idx>=18:
        delta[1]=-t[:,:,1].min()
        delta[2]=-(t[:,:,2].min()+t[:,:,2].max())/2
    joints[name]=[(np.round((p+delta)*k,7).tolist() if i and g else list(O)) for i,(g,p) in enumerate(zip(parts,piv))]
    counts[name]=len(t)
    print(name,len(t),flush=True)
    write(OUT/('sm_'+name+'.glb'),(t+delta)*k,c,ids)
def flip(s):return at(k=(s,1,1))
def patch(v,c,e=0):emit(fan(v),c,e)
def dome(p,r,d,c,n=7,e=0,h=1):
    # Disc facing -Z with a raised centre
    u=[(p[0]+r*cos(-j*2*pi/n),p[1]+r*h*sin(-j*2*pi/n),p[2]) for j in range(n)]
    emit([[u[j-1],u[j],(p[0],p[1],p[2]-d)] for j in range(n)],c,e)
def eye(p,r,yaw=44,rim=gold,e=0,h=1.13):
    with at(p,(6,-yaw,0),r):
        if rim:dome((0,0,.16),1.29,.53,rim,8,e,h)
        dome((0,0,0),1,.56,'110f23',8,0,h)
        patch([(-.39,.52,-.42),(-.48,.18,-.45),(-.13,.14,-.54),(-.08,.51,-.46)],'ffffff',.32)
def feather(p,q,w,c,b=None,f=.72,e=0,rise=1):
    # tapered, creased vane, shoulder and tip colours
    p=np.array(p,float);q=np.array(q,float);d=q-p
    v=norm(np.array([d[2],0,-d[0]]))*w
    center=p+d*f
    l=center-v*.68;r=center+v*.68
    a=p-v;b0=p+v;m=center+[0,rise,0]
    patch([a,l,m,b0],c);patch([b0,m,r],c)
    patch([l,q,m],b or c,e);patch([m,q,r],b or c,e)
def sidepart(s,i,p):part(i+(s<0),p)

white='fff9ea'; snow='e4f4ff'; black='17172b'; teal='09cbbe'; ruby='ee2744'; sun='ffcd16'
# Shoulder, covert, bar, primaries, tips, crown, throat, beak
swatches=[
(sun,'f79b0c',butter,black,'40405a',black,sun,fire),
(silver,'a5bdcf',snow,iron,black,white,white,gold),
(white,'d3e4f1',white,'9db8cc',snow,white,white,fire),
('352752','473387','7953ce','211937','493677','242039','533897','151327'),
(snow,steel,white,navy,'38496b',white,snow,gold),
('67dc25','06b986',sun,'0848a5','00bbeb',ruby,lemon,'ff9834'),
('dc8940',wood,'ffe2a1','5b3030','dba36a',honey,bone,coal),
('30336d',violet,'ffac26','221a42','795ccb',navy,gold,peach),
('a94425','df702c',bone,'352637','574044',white,'d67a34',gold),
('ffe4b1','cf9261',white,'9d6351',bone,brass,white,bronze),
(coal,'631e38',fire,'231a2a','ff4619',black,'a33231',fire),
(white,'ff97a2',ruby,'e14369',pink,white,white,ruby)]
# wrist x, leading edge, chord, tip trail, primary rake, secondary rake
wings=[(48,-17,37,-2,37,0),(53,-23,23,9,22,-6),(51,-13,33,7,38,0),(49,-21,40,-8,54,1),(48,-14,36,1,37,0),(47,-22,33,8,31,-6),(50,-16,33,-1,35,1),(47,-18,38,1,42,1),(54,-18,33,-8,45,0),(48,-24,46,-6,49,0),(48,-16,35,-12,56,2),(49,-19,36,-21,51,0)]
def wing(i,s):
    a,b,c,d,f,*_=swatches[i]
    x,z,w,u,v,r=wings[i];gl=i==10
    sidepart(s,1,(5 if i==2 else 7,2,0))
    if i==11:
        patch([(3,1,-14),(50,2,-20),(45,1,18),(4,0,23)],white)
        patch([(4,1,23),(44,2,18),(50,6,-20)],pink)
        patch([(3,1,-14),(50,6,-20),(4,1,23)],'ffd6cf')
        sidepart(s,3,(47,2,0))
        patch([(44,1,-18),(100,1,-21),(49,2,18)],ruby)
        patch([(43,2,-20),(100,1,-21),(65,6,2),(48,2,18)],white)
        patch([(49,2,18),(65,6,2),(100,1,-21)],'f590a8')
        patch([(44,2,-20),(64,7,2),(49,2,18)],'ffb4b5')
        patch([(79,2,-20),(100,1,-21),(76,4,-6)],rose)
        sidepart(s,1,(7,2,0))
        for j in range(5):
            xx=6+7.6*j
            patch([(xx,1,11),(xx+5,3,13),(xx+8,0,26-j),(xx,0,23-j)],rose)
            patch([(xx,1,11),(xx+4,1,25-j),(xx+5,3,13)],pink)
            patch([(xx,1,11),(xx+8,0,26-j),(xx+4,1,25-j)],white)
        for x0,z0,y0,k in [(29,-3,5.6,7),(17,-9,4.9,3.6),(61,-10,5.6,4.7)]:
            sidepart(s,3 if x0>50 else 1,(47,2,0) if x0>50 else (7,2,0))
            for j in range(5):
                with at((x0,y0,z0),(0,72*j,0),k):
                    patch([(0,0,0),(-.42,0,.65),(-.14,0,1.07),(.42,0,.65)],ruby)
                    patch([(0,.03,0),(.28,.03,.74),(.42,.03,.65)],rose)
            patch([(x0+k*.26*cos(j*1.256),y0+.27,z0+k*.26*sin(j*1.256)) for j in range(5)],sun)
        return
    def arc(xx,y,zz,ww):
        return np.array([(xx,y+dy,zz+ww*t) for dy,t in [(0,0),(2.4,.28),(1.4,.53),(.6,.66),(0,1)]])
    rings=[arc(0.7 if i in (2,1) else 3,1,-13,w*.94),arc(x*.62,2,z*.86,w*1.07),arc(x+3,1,z,w)]
    for j,(l,h) in enumerate(zip(rings,rings[1:])):
        for m,co in enumerate([a,b,c,d]):
            patch([l[m],l[m+1],h[m+1],h[m]],co,.86 if gl and m==2 else 0)
    for j in range(4):
        xx=11+j*(x-10)/4
        zz=np.interp(xx,[3,x*.62,x+3],[w*.94-13,z*.86+w*1.07,z+w])
        feather((xx,3,zz-10),(xx+6,0,zz+5+2*(j%2)),6,d,f,.72,.91 if gl else 0)
    sidepart(s,3,(x,2,z+w*.5))

    # swept fan with a joined membrane right out to the finger slots
    count=7 if i in (3,8,9,10) else 6
    broad=i in (3,8,9,10,2)
    def root(t):return np.array([x-3,1+2.1*sin(t*pi),z+w*t])
    def end(t):return np.array([100-(40*t**(2.7 if i==9 else 2.1 if broad else .8 if i==1 else 1.18)),.25,u+v*t+(z+w+4-u-v)*t**5])
    for j in range(count):
        t=j/count;h=(j+1)/count
        l=root(t);m=root(h)
        q=end(t*.98)
        if i in (3,10):q+=np.array([0 if j==0 else (-8 if j%2 else 0),0,(-4 if j%2 else 1)])
        if j==count-1 and i in (2,3,5,8,10):q=end(.97)
        ll=l+(end(t)-l)*(.58 if broad else .77)
        mm=m+(end(h)-m)*(.58 if broad else .77)
        if j==0:ll=l+(q-l)*.72
        patch([l,m,mm,ll],d if j%2 else ('333147' if i==0 else d))
        cut=ll*.33+q*.67;cut2=mm*.33+(end(t+.78/count) if i in (0,1,4,6,7,9) else q)*.67
        patch([ll,mm,cut2,cut],d)
        if i in (0,1,4,6,7,9):
            q2=end(t+.78/count)
            patch([cut,cut2,q2,q*.32+q2*.68+[.48 if j else 0,0,0],q],f)
        else:patch([cut,cut2,q],f,1.3 if gl else 0)
        if j< count-1:
            a1=l+.28*(ll-l)+[0,1.45,0];a2=m+.28*(mm-m)+[0,1.45,0]
            patch([l+[0,1,0],m+[0,1,0],a2,a1],a if j<3 else b)
            patch([a1,a2,(ll+mm)*.29+(l+m)*.21+[0,1.35,0]],c,1 if gl else 0)
    sidepart(s,1,(5 if i==2 else 7,2,0))
    if i==4:
        for j in range(3):
            xx=24+j*7
            patch([(xx-3,4,-1),(xx,4.6,2),(xx+4,4,-1),(xx,4.2,-5)],snow)
    if i in (6,9,7):
        for j in range(4):
            xx=17+j*8
            zz=z*.86+w*.28
            yy=4.63-abs(xx-x*.62)*.036
            patch([(xx-3,yy,zz),(xx,yy-.21,zz+5),(xx+4,yy,zz-1),(xx,yy-.53,zz-4)],d if i in (6,9) else c,.9 if i==7 else 0)
def bird(i):
    a,b,c,d,f,h,g,bill=swatches[i]
    R=[14,9,7,11,13,11,13,17,10,16,11,8][i]
    L=[23,25,24,25,23,25,25,24,27,25,24,23][i]
    # keel, saddle and nape
    if i==11:
        tube([(0,0,-28,0),(0,1,-7,10),(0,0,14,7),(0,4,30,0)], [pink,white,'ffd3ca'],4)
    else:
        with at(k=(R,R,L)):
            lat([(-1,0,0,0,-.24),(-.68,.76,.78,0,-.16),(-.09,1,1),(.56,.84,.86,0,.02),(.89,0,0)],[g,g,a,b],9)
    for s in S:
        with flip(s):wing(i,s)
    part(6,(0,0,L*.57))
    tl=[48,44,37,52,42,86,57,43,59,38,61,67][i]
    if i==11:
        for s in S:
            with flip(s):
                patch([(0,6,10),(0,21,tl),(10,-1,17)],white)
                patch([(0,21,tl),(0,-4,12),(10,-1,17)],pink)
                tip((2,0,12),(6,5,41),2,ruby,4)
    else:
        for j in range(-2,3):
            if i==8:
                if j:feather((j*2,1,12),(j*10,0,60 if abs(j)==2 else 44),6,wood,black,.72)
                else:feather((0,1.8,12),(0,0,34),6,cedar,wood)
                continue
            length=tl-abs(j)*[2,1,1,4,2,16,7,0,-7,1,7][i]-(15 if i==8 else 0)
            feather((j*2,1-abs(j)*.55,12),(j*[7,6,5,8,6,5,6,8,9,7,7][i],-1-abs(j)*.6,length),4.8,d if i!=5 or j else ruby,c if i!=5 else teal,.79,.84 if i==10 else 0)
    if i==2:
        for s in S:
            with flip(s):
                sidepart(s,9,(3,0,13))
                tube([(3,-1,9,2.1),(4,-4,37,1.4),(6,-4,71,1),(8,-4,80,0)], [ruby,red,wine],4)
    # face
    part(5,(0,R*.32,-L*.51))
    if i in (2,11):
        tube([(0,0,-9,6),(0,3,-25,4.6),(0,14,-34,3.6),(0,16,-45,4.3)], [white,white,white if i==2 else pink],5 if i==2 else 3)
    y,z,w=[(7,-18,11),(5,-23,8),(16,-45,6),(7,-22,10),(7,-17,10.5),(7,-22,11),(6,-21,9),(8,-17,13),(6,-23,9),(6,-18,16),(7,-21,10),(16,-45,6)][i]
    with at((0,y,z),k=w):
        if i==11:
            tube([(0,0,.7,0),(0,0,0,1),(0,0,-.63,.68),(0,-1,-2,0)], [white,ruby,wine],4)
            for s in S:
                with flip(s):eye((.6,.16,-.43),.22,55,None)
            return
        lat([(-1,0,0),(-.6,.86,.82),(.18,1,1),(.76,.67,.7),(1,0,0)],[g,g if i in (1,2,4,8) else h,h,h],9,phase=20)
        for s in S:
            with flip(s):
                if i==9:
                    with at((.409,.04,-.875),(0,-17,0)):
                        dome(O,.59,.23,butter,10,0,1.14)
                        eye((0,.025,-.22),.293,0,'ffa90c',.12)
                    tip((.48,.53,0),(1,.97,.43),.31,bone,4)
                else:
                    eye((.66,.143,-.707),.234,44,[sun,fire,'ffb21a',lilac,iron,bone,wood,lemon,brass,None,fire][i],1.6 if i==10 else .12)
                    if i in (0,5,6,7,10):
                        patch([(.94,-.08,-.48),(1.03,.06,.07),(.93,-.39,.31),(.90,-.45,-.36)],butter if i!=10 else fire,.99 if i==10 else 0)
                if i==4:
                    patch([(.79,.28,-.66),(.98,.32,-.14),(1.03,.01,.26),(.83,.02,-.56)],navy)
                    tip((.25,.71,.05),(.28,.95,.9),.25,snow,4)
                if i==1:
                    patch([(.81,.19,-.65),(1.03,.23,-.03),(.89,.07,-.46)],iron)
                if i in (3,8,10):
                    tip((.49,.44,-.56),(1,.51,.92),.22,black if i==8 else b,4)
        length=[1.62,2.42,3.9,2.12,1.5,1.53,1.69,1.48,1.77,1.24,1.8][i]
        if i in (5,8,9,3):
            tube([(0,-.06,-.72,.39),(0,-.078,-length+.22,.29),(0,-.56,-length,0)],[bill,black if i!=9 else gold],5)
        else:
            tube([(0,-.14,-.67,.36),(0,-.13,-1.05,.30),(0,-.22,-length,0)],[bill,bill],5)
        if i in (3,10):
            for side in S:
                with flip(side):
                    tip((.29,.58,.27),(.61,1.08,1.52),.32,b if i==3 else coal,5)
        if i in (0,7,5,10,2):
            tip((0,.74,.04),(0,1.28,1.45),.36,a if i!=2 else navy,5)
            tip((.17,.67,.24),(.36,.93,1.68),.26,b,4)
    part(0,O)
    if i==7:
        ball((0,-8,-13),(14,11.6,13),['ff7316','ffad16','ffdf51'],8,1.32,3)
    if i==3:
        for j in (-1,0,1):tip((j*4,-4,-16),(j*6,-14,1),4,h,4)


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
        out.append((p,np.c_[c[:,0],v[:,0,1]],u[:,0,0]))
    return [np.concatenate(a) for a in zip(*out)]
def pose(name,phase):
    t,c,ids=read(name)
    i=names.index(name)
    for k in (3,4,1,2,5,6,7,8,9,10):
        s=1 if k%2 else -1
        mask=ids==k
        if k<5:
            if k<3 and i not in (15,17):mask|=ids==k+2
            r=rot(0,0,s*phase*(39 if k<3 or i==15 else 15))
        elif k<7:r=rot(phase*(6 if k==5 else 12),phase*(9 if k==5 else -8))
        else:r=rot(phase*(-19 if k<9 else 32) if i in (18,19,23) else phase*s*(-8 if k<9 else 12) if i in (20,27) else phase*s*(-27 if k<9 else 31))
        p=np.array(joints[name][k])
        t[mask]=(t[mask]-p)@r.T+p
    return t,c
def render(mode):
    night=mode=='night';far=mode=='far';back=mode=='back'
    test=mode in ('proof','back','motion')
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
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
    def sunlamp(key,r,col,angle,power):
        o=obj(bpy.data.lights.new(key,'SUN'));o.rotation_euler=r;o.data.color=col;o.data.angle=angle;o.data.energy=power
    sunlamp('key',(.86,0,-.74),(.4,.56,1) if night else (1,.84,.69),.25,.69 if night else 3.2)
    sunlamp('edge',(-1.1,0,-.98),(.54,.84,1),.32,1.77 if night else 3.25)
    sunlamp('fill',(1.28,0,.88),(.77,.83,1),.54,.15 if night else .79)
    bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,-.001))
    g=bpy.context.object;gm=bpy.data.materials.new('floor');gm.use_nodes=True
    ground=gm.node_tree.nodes['Principled BSDF']
    g.data.materials.append(gm)
    mat=bpy.data.materials.new('pigment');mat.use_nodes=True
    nt=mat.node_tree;bs=nt.nodes['Principled BSDF']
    for k,v in [('pigment','Base Color'),('glow','Emission Color')]:
        attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name=k
        nt.links.new(attr.outputs[0],bs.inputs[v])
        if k=='pigment':nt.links.new(attr.outputs['Alpha'],bs.inputs['Alpha'])
    bs.inputs['Emission Strength'].default_value=2.3 if night else 1.3
    bs.inputs['Roughness'].default_value=.66
    bs.inputs['Specular IOR Level'].default_value=.2
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    bg.inputs[0].default_value=(.048,.09,.22,1) if night else (.62,.77,1,1)
    bg.inputs[1].default_value=.58
    ground.inputs[0].default_value=(.016,.027,.08,1) if night else (.132,.204,.293,1)
    chosen=list(joints)
    if night:chosen=[names[j] for j in [7,10,14,17,26] if names[j] in joints]
    if far:chosen=['finch']*20
    cols=4 if not night else len(chosen)
    rows=math.ceil(len(chosen)/cols)
    width=cols*1.4;height=rows*1.11
    labels=mode in ('contact','up','down')
    if labels:
        lm=bpy.data.materials.new('caption');lm.use_nodes=True
        bs=lm.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value=(.012,.025,.063,1)
        bs.inputs['Roughness'].default_value=1
    a=radians(21 if night else 24)
    if far:
        a=radians(-5)
        width=11.65;height=6.55
        cam.data.type='PERSP';cam.data.lens=36*15/width
        # Dawn over a distant ridge, true perspective
        bpy.data.objects.remove(g,do_unlink=True)
        ntw=sc.world.node_tree
        tex=ntw.nodes.new('ShaderNodeTexCoord')
        sep=ntw.nodes.new('ShaderNodeSeparateXYZ')
        ntw.links.new(tex.outputs['Normal'],sep.inputs[0])
        remap=ntw.nodes.new('ShaderNodeMapRange')
        remap.inputs[1].default_value=-.30
        remap.inputs[2].default_value=.12
        ntw.links.new(sep.outputs[2],remap.inputs[0])
        ramp=ntw.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color=(.16,.47,.89,1)
        ramp.color_ramp.elements[1].color=(1.55,.63,.34,1)
        ramp.color_ramp.elements.new(.68).color=(.96,1.26,1.5,1)
        ntw.links.new(remap.outputs[0],ramp.inputs[0])
        ntw.links.new(ramp.outputs[0],bg.inputs[0])
        bg.inputs[1].default_value=1.15
        rng=np.random.default_rng(832)
        for layer in range(3):
            row=[]
            d=88-20*layer
            for x in range(-80,81):
                e=x/80
                h=-.034-layer*.044+.024*cos(9*e+layer*2)+.022*sin(18*e-layer*2)+rng.uniform(-.008,.008)
                row.extend([(d*e,d-15,d*h-1.31),(d*e,d-15,-40)])
            land=bpy.data.meshes.new('ridge')
            land.from_pydata(row,[],[(j,j+1,j+3,j+2) for j in range(0,len(row)-2,2)])
            rmat=bpy.data.materials.new('haze');rmat.use_nodes=True
            rmat.node_tree.nodes['Principled BSDF'].inputs[0].default_value=[(.47,.44,.48,1),(.27,.34,.42,1),(.115,.235,.295,1)][layer]
            land.materials.append(rmat);obj(land)
        formation=[(-4.6,-.65),(-4,-.15),(-3.6,-.75),(-3.25,.54),(-2.7,-.42),(-2.5,.16),(-2.1,1.05),(-1.55,.55),(-1.4,-.36),(-.84,1.4),(-.58,.2),(.18,1.06),(.36,.25),(1.15,.53),(1.56,1.61),(1.84,1.04),(2.54,.32),(3.4,.73),(3.7,1.54),(4.75,1.16)]
    batch=[];colors=[]
    for j,nm in enumerate(chosen):
        i=names.index(nm)
        phase=0 if mode in ('proof','contact') else (-.95 if (i%3==1) else .87)
        if mode=='up':phase=.96
        if mode=='down':phase=-.96
        if night:phase=[.74,-.48,.56,.63,.26][j]
        if far:
            t,c=pose(nm,rng.uniform(-1.18,1.18))
            t=t@rot(rng.uniform(-12,18),rng.uniform(-64,19),rng.uniform(-32,30)).T
            x,y=formation[j]
            t+=[-x,y*cos(a),-y*sin(a)]
            batch.append(t);colors.append(c)
            continue
        t,c=pose(nm,phase)
        yaw=142 if back else -37 if i<12 else -28 if i<18 else 29 if i==20 else -29 if i in (19,24) else -58 if i in (21,26,27) else -48
        if mode in ('up','down','motion') and i<12:yaw=-19 if phase>0 else 24
        if night:yaw=[-21,-25,-31,140,-57][j]
        t=t@rot(0,yaw).T
        t=t@rot((14 if night and i==7 else -9 if i<12 else -26 if i<18 else 0)).T
        u=t.reshape(-1,3)
        dx=np.ptp(u[:,0]);dy=np.ptp(u[:,1]*cos(a)+u[:,2]*sin(a))
        scale=min(1.25/dx,(.87 if labels else .94)/dy)
        t*=scale
        t[:,:,0]+=((cols-1)*.5-j%cols)*1.4-(u[:,0].max()+u[:,0].min())/2
        t[:,:,1]-=u[:,1].min()
        if i<18:t[:,:,1]+=.17
        elif phase and i in (18,19,22,23):t[:,:,1]+=.10
        screen=u[:,1]*cos(a)+u[:,2]*sin(a)
        t[:,:,2]+=(-(max(screen)+min(screen))*.5-(j//cols-(rows-1)*.5)*1.11)/sin(a)
        if labels:
            t[:,:,2]+=.045/sin(a)
            font=bpy.data.curves.new(nm,'FONT')
            font.body='%02d   %s'%(i+1,nm.upper())
            font.align_x='CENTER';font.align_y='CENTER';font.size=.044
            font.space_character=1.21
            label=obj(font);label.data.materials.append(lm)
            line=-(j//cols-(rows-1)*.5)*1.11-.465
            label.location=((j%cols-(cols-1)*.5)*1.4,line*sin(a)-12*cos(a),line*cos(a)+12*sin(a))
            label.rotation_euler=(pi/2-a,0,0)
            label.visible_shadow=False
        batch.append(t);colors.append(c)
    t=np.concatenate(batch);c=np.concatenate(colors)
    m=bpy.data.meshes.new('wildlife')
    # Camera looks along +Y, convert game up to Z
    q=t[:,:,[0,2,1]].copy();q[:,:,0]*=-1
    m.from_pydata(q.reshape(-1,3).tolist(),[],np.arange(t.size//3).reshape(-1,3).tolist())
    for k,values in [('pigment',c[:,:4]),('glow',np.c_[c[:,:3]*c[:,4:],np.ones(len(c))])]:
        m.color_attributes.new(name=k,type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',np.repeat(values,3,axis=0).astype('f').ravel())
    obj(m);m.materials.append(mat)
    cam.location=(0,-20*cos(a),20*sin(a));cam.rotation_euler=(pi/2-a,0,0)
    if far:cam.location=(0,-15*cos(a),15*sin(a))
    cam.data.ortho_scale=max(width,height)
    sc.cycles.samples=5 if test else 16 if labels else 26
    px=310 if test else 210 if far else 550
    sc.render.resolution_x=int(width*px);sc.render.resolution_y=int(height*px)
    sc.render.filepath=str(PIC/(mode+'.png'))
    bpy.ops.render.render(write_still=True)
    for o in list(sc.objects):bpy.data.objects.remove(o,do_unlink=True)
def build():
    for i in range(11,18): # the birds and beasts are made by small2.py
        begin(i)
        if i<12:bird(i)
        elif i<18:flutter(i)
        else:grounded(i)
        finish()
    (ROOT/'joints.json').write_text('{\n'+',\n'.join('  '+json.dumps(n)+': '+json.dumps(v) for n,v in joints.items())+'\n}\n')
    for i,nm in list(enumerate(names))[11:18]:
        t,c,ids=read(nm)
        lo,hi=(60,160) if 12<=i<18 or i==27 else (250,450) if i<12 or i==24 else (250,600)
        axis=0 if i<18 else 1 if i==24 else 2
        assert lo<=len(t)<=hi and abs(np.ptp(t[:,:,axis])-sizes[i])<1e-6,(nm,len(t))
        assert i<18 or abs(t[:,:,1].min())<1e-6
        assert np.all((ids>=0)&(ids<=10)) and np.all(np.isfinite(c))
    notes()
    for mode in args:
        if mode=='audit':audit()
        else:render(mode)




def flutter(i):
    glass=i==14;dragon=i==15;beetle=i==17
    body=[navy,ink,teal,pine,'b42d62',navy][i-12]
    jewel=[ice,gold,mint,teal,sun,lime][i-12]
    if dragon:
        tube([(0,0,-23,0),(0,0,-9,9),(0,0,7,6),(0,0,40,4),(0,0,46,4),(0,0,75,3),(0,0,83,3),(0,0,97,0)],[navy,teal,lake,mint,teal,mint,navy],4)
    elif beetle:
        tube([(0,0,-24,0),(0,0,-12,16),(0,0,6,17),(0,0,23,13),(0,0,30,0)], [navy,pine,navy,teal],6)
        part(6,(0,0,14))
        tube([(0,0,9,8),(0,0,25,14),(0,0,44,12),(0,0,54,0)],['ff9715',sun,lemon],5,1.54)
    else:
        tube([(0,0,-25,0),(0,0,-11,7),(0,0,11,5),(0,0,44,0)],[body,body,body],5)
    part(5,(0,0,-15))
    gem((0,1,-23),12 if beetle else 9,body,n=3 if glass or i==12 else 4)
    for s in S:
        with flip(s):
            gem((6,2,-26),7 if dragon else 4,jewel,.68 if glass else .17,n=3 if i==16 else 4)
            if not (dragon or beetle):
                patch([(2,3,-23),(5,4,-23),(23,8,-60)],body)
                patch([(18,7,-54),(24,9,-65),(25,9,-57)],jewel,1 if glass else 0)
            if dragon or beetle:
                for j in range(2):
                    sidepart(s,1+2*j,(6,3,-10+16*j))
                    if beetle and j:
                        # elytra held open
                        patch([(5,3,-17),(28,26,-6),(36,34,34),(14,20,18)],navy)
                        patch([(5,3,-17),(13,26,10),(28,26,-6)],teal)
                        patch([(13,26,10),(28,26,-6),(36,34,34)],ocean)
                        patch([(13,26,10),(5,3,-17),(14,20,18),(36,34,34)],lake)
                        patch([(17,27.7,9),(22,28.9,3),(27,31,15),(23,31,18)],lemon,.7)
                        continue
                    if j==0:pts=[(4,-14),(80,-48),(100,-44),(94,-32),(57,-15),(5,-6)]
                    else:pts=[(4,1),(76,-4),(94,4),(82,16),(46,25),(5,10)]
                    u=[(x,1,z) for x,z in pts]
                    mid=(57,3,-26 if j==0 else 9)
                    for k in range(len(u)):
                        patch([u[k-1],u[k],mid],sky if k%2 else ice,-1)
                    for k in range(1,6):
                        a=np.array(u[k-1]);b=np.array(u[k])
                        patch([a,b,b*.71+np.array(mid)*.29,a*.71+np.array(mid)*.29],navy if k==2 else teal)
                    patch([u[0],(mid[0],4,mid[2]+4),u[3]],teal,.31)
                    patch([u[1],u[2],(mid[0],4,mid[2])],ice,.22)
                continue
            fore,hind,trim,edge=[
                ('0056ee','00b6ff','49faff','101035'),
                ('ff7812','ffc11b','fff2b7','321733'),
                (ice,'93d8ff',mint,'12f9d1'),
                None,
                ('ff6694','ffadbb','fff6cd','de245f')][i-12]
            sidepart(s,1,(3,0,-2))
            # Shared root and a pair of lobes
            roots=[(-17,-52,-1),(-2,-5,52)]
            for j,(z,l,r) in enumerate(roots):
                base=(2,1,z);pt=(49,3,l);q=(49,2,r);mid=(39,5,(l+r)*.5)
                col=hind if j else fore
                patch([base,q,mid],col,-1 if glass else 0)
                patch([base,mid,pt],fore if j else hind,-1 if glass else 0)
                patch([mid,q,pt],col,-1 if glass else 0)
                patch([base,pt,(49,3.3,l+4)],edge,1.33 if glass else 0)
                patch([base,(49,3.5,r-4),q],edge,1.33 if glass else 0)
                patch([base,mid,(46,4,(l+r)*.5+3)],trim,1.28 if glass else 0)
            sidepart(s,3,(44,2,0))
            lobes=[
             [[(38,-46),(72,-71),(96,-64),(100,-37),(92,-14),(77,-1),(38,-1)],[(38,-6),(78,-5),(85,17),(72,43),(60,55),(38,46)]],
             [[(38,-46),(88,-82),(100,-69),(96,-39),(89,-14),(73,2),(38,-1)],[(41,-5),(73,-5),(86,14),(68,34),(56,66),(38,46)]],
             [[(38,-46),(68,-68),(100,-59),(95,-28),(84,-12),(72,-1),(38,-1)],[(38,-6),(68,-4),(76,15),(58,36),(66,91),(38,46)]],
             None,
             [[(38,-46),(72,-73),(89,-68),(86,-51),(100,-49),(87,-21),(65,-6),(38,-1)],[(38,-6),(75,-6),(91,9),(79,31),(68,30),(66,46),(38,46)]]][i-12]
            for j,vs in enumerate(lobes):
                ctr=np.array([57,4,19 if j else -27])
                for k in range(1,len(vs)):
                    a,b=[np.array([x,1,z]) for x,z in vs[k-1:k+1]]
                    d=.92 if glass else .72 if i!=16 else .83
                    aa=ctr+(a-ctr)*d;bb=ctr+(b-ctr)*d
                    patch([a,aa,bb,b],edge if i!=16 else hind,1.28 if glass else 0)
                    patch([aa,ctr,bb],(fore,hind)[(k+j)%2],-1 if glass else 0)
                    if glass and (k>1 or j==1):patch([ctr,aa,aa*.92+bb*.08],edge,1.55 if glass else 0)
                patch([ctr,(vs[0][0],1,vs[0][1]),(vs[-1][0],1,vs[-1][1])],col,-1 if glass else 0)
                if not glass:
                    x,z=(58,26) if j else (75,-41)
                    for size,co in [(11,edge),(6,trim)]:
                        if i==16 and size==11:continue
                        y=5-size*.063
                        patch([(x-size,y,z),(x,y,z+size),(x+size,y,z),(x,y,z-size)],co)
            if i==12: 
                for x,z in [(87,-25)]:
                    patch([(x-4,4,z),(x,4,z+4),(x+3,4,z),(x,4,z-5)],butter)





def ear(i):
    if i==18:
        rows=[(9,4,4,7,2),(26,7,4,12,6),(46,6.5,3,18,15),(54,5,2.8,19,18),(63,0,0,20,24)]
        c=['b66532',tan,coal,ink]
        pts=[(8,15,-1),(7,29,3),(16,47,11),(17,37,7),(16,25,2)]
    elif i==22:
        rows=[(7,7,5,9,3),(17,15,6,16,3),(31,14,4,26,5),(43,6,2.5,36,7),(49,0,0,40,8)]
        c=[bone,honey,tan,bronze]
        pts=[(11,11,-2),(6,18,-2),(17,30,-.5),(37,44,3.6),(36,31,1.7),(29,20,-1)]
    else:
        rows=[(8,5,3,8,1),(18,5.5,4,11,2),(26,2.7,2,12,6),(32,0,0,13,9)]
        c=[cedar,'a9301e',wine]
        pts=[(9,12,-2),(8,19,-2.3),(12,25,3),(15,18,-1)]
    lat(rows,c,5)
    center=np.mean(pts,axis=0)-[0,2,2.6]
    for j in range(len(pts)):patch([pts[j-1],center,pts[j]],'f67d61' if j<len(pts)-1 else 'ae4239')
def mammal(i):
    hare=i==18;fox=i==22;sq=i==23
    coat,back,cream=[('c37a47','8f4a37','ffedc5'),('ffb854','e08035','fff3d1'),('e8541d','a3231c','ffce84')][0 if hare else 1 if fox else 2]
    if sq:
        lat([(10,0,0),(15,16,23,0,4),(30,18,21,0,2),(46,14,15,0,-6),(55,0,0,0,-9)],[cream,coat,coat,back],9)
        yc,zc=54,-16
    elif hare:
        lat([(10,0,0),(15,18,29),(28,21,33,0,2),(41,16,24,0,4),(48,0,0,0,7)],[cream,coat,coat,back],9)
        yc,zc=42,-26
    else:
        lat([(17,0,0),(20,13,24),(31,15,30),(42,12,24),(47,0,0)],[cream,cream,coat,back],9)
        yc,zc=45,-25
    # Pale ruff
    ball((0,yc-14,zc+5),(14,16,13),[cream,cream,coat],5,0,3)
    for s in S:
        with flip(s):
            x=14 if not fox else 10
            sidepart(s,9,(x-3,24,13))
            ball((x,22,12),(11 if not fox else 7,16 if hare else 12,15 if not fox else 10),[coat,coat,back],5,0,3)
            tube([(x,23,13,7),(x,12,21,5),(x,4,16,4)],[coat,bronze if fox else coat],4)
            lat([(0,5,10,x,8),(4,6.3,14,x,9),(8,0,0,x,12)],[cream,cream if hare else coat],5)
            sidepart(s,7,(9,yc-15,zc+8))
            if sq:
                tube([(10,41,-10,5),(13,31,-17,5),(6,34,-26,3.8),(4,38,-27,0)],[coat,coat,bronze],5)
            else:
                tube([(9,29,-15,6.6),(10,16,-14,4.3),(10,4,-19,3.4)],[coat,bronze if fox else bone],5)
                lat([(0,4,7,10,-22),(4,5,9,10,-22),(8,0,0,10,-20)],[cream,cream],5)
    part(5,(0,yc-9,zc+6))
    with at((0,yc,zc)):
        lat([(-15,0,0,0,-2),(-10,14,13,0,-1),(1,18,17),(12,14,12),(17,0,0,0,1)],[cream,cream if fox else coat,coat,coat],10,phase=18)
        for s in S:
            with flip(s):
                ear(i)
                eye((11,2,-13.12),4.2,39,bronze if not sq else wine)
                if fox or sq:
                    tip((12,-5,-4),(24,1,5),8,cream if fox else coat,5)
                patch([(8,8.4,-12.7),(13.8,6,-8.9),(9,10,-11.5)],cream)
        tube([(0,-5,-9,10,8),(0,-5,-19,7,5),(0,-4,-24 if fox else -22,3,2)],[cream,cream],7)
        gem((0,-3,-24 if fox else -22),(4,3,3),ink if fox else '532637',n=5)
    part(6,(0,26,20))
    if hare:ball((0,32,32),(12,12,13),[bone,cream,white],6,0,3)
    elif fox:
        tube([(0,28,15,7),(2,21,37,10),(8,18,52,14),(13,22,68,13),(17,30,78,8),(18,38,84,0)],[back,coat,coat,cream,bronze],6)
    else:
        tube([(0,21,12,7),(0,18,32,10),(0,30,49,14),(0,55,54,18),(0,75,42,18),(0,85,26,12),(0,88,6,0)],[back,back,coat,coat,fire,honey],7)
        for s in S:
            with flip(s):
                tip((9,49,51),(12,80,66),11,'ff731d',5)
                tip((7,68,43),(8,97,33),11,'ff9822',5)
def frog():
    green='19af68';dark='06645a';belly='e4ed80'
    lat([(1,18,23),(9,36,36),(25,38,40),(37,27,32),(44,0,0)],[belly,lime,green,dark],10)
    part(5,(0,28,-12))
    lat([(9,0,0,0,-24),(14,29,24,0,-24),(25,39,31,0,-26),(27,40,32,0,-26),(40,31,22,0,-24),(45,0,0,0,-16)],[belly,belly,dark,green,green],10)
    for s in S:
        with flip(s):
            part(5,(0,28,-12))
            ball((22,39,-34),(14,16,14),green,7,0,3)
            eye((27,42,-46.4),8.7,27,sun,.18,.94)
            gem((10,32,-53),(2,1.6,2),dark,n=3)
            sidepart(s,9,(26,17,17))
            ball((35,16,17),(18,15,25),[green,green,dark],6,0,3)
            tube([(42,18,9,9),(49,8,35,7),(57,3,15,4),(61,2,8,0)],[lime,green,lime],5)
            for j in range(3):gem((54+j*5,2,13+j*2),(3.4,2,6),lime,n=3)
            sidepart(s,7,(28,20,-15))
            tube([(27,19,-14,8),(46,14,-11,6),(39,4,-34,5)],[green,lime],5)
            for j in range(3):
                x=30+9*j;z=-45+abs(j-1)*4
                tip((39,4,-32),(x,3,z),4,lime,4)
                gem((x,2.6,z),(4,2.6,4),honey,n=4)
            part(0,O)
            for x,y,z,r in [(12,40,12,6),(24,34,17,5),(16,33,26,3)]:
                gem((x,y,z),(r,2,r),lime,n=5)
def crab():
    coral='fa4035';hot='ff7247';shade='ae1833'
    lat([(13,17,14),(18,38,27),(30,46,31),(41,36,27),(48,0,0)],[peach,peach,coral,hot],10)
    for s in S:
        with flip(s):
            for j in range(3):
                tip((35,30,-13+12*j),(53,34,-12+13*j),7,coral,4)
            for j in range(4):
                sidepart(s,9,(30,23,4))
                z=-16+j*12
                tube([(26,22,z,5),(52+j*2,24,z*1.63,4.5),(62+7*sin(j),12,z*1.97,3.8),(65+8*sin(j),0,z*2.4,0)],[shade,coral,bronze],3)
            part(5,(0,33,-17))
            rod((15,34,-18),(18,51,-27),4.5,coral,5)
            ball((18,52,-28),(7,9,7),ink,6,0,3)
            gem((17,55,-34),2.5,white,.29,n=4)
            sidepart(s,7,(28,25,-15))
            tube([(25,22,-12,8),(48,19,-31,6),(47,33,-51,9)],[shade,coral],5)
            with at((47,36,-53),(0,-39,22),1.17 if s==1 else .68):
                ball(O,(18,16,16),[red,coral,hot],8,0,3)
                tube([(7,3,-4,11),(13,19,-8,9),(12,34,-13,6),(0,42,-18,0)],[coral,hot,bone],5)
                tube([(-6,4,-4,10),(-16,19,-9,7),(-14,32,-16,0)],[coral,bone],5)
            part(0,O)
            for j in range(3):gem((11+j*7,46-j*1.7,2+j*3),(3.8,1.5,4),bone,n=4)


def reptile(sk):
    main,band,base,light,hot=('282354','176db5','6768b2','18cfff',ice) if sk else ('168678','ffaf12','ffee9a','ffc224','ff5119')
    lat([(4,0,0),(7,9,23),(15,12,28),(19,11,25),(21,9,23),(25,0,0)],[base,main,main,band,main],10)
    part(5,(0,15,-20))
    lat([(7,0,0,0,-28),(10,13,16,0,-31),(14,16,19,0,-31),(15,16,19,0,-31),(23,14,13,0,-28),(27,0,0,0,-29)],[base,base,ink,main,main],9,phase=20)
    for s in S:
        with flip(s):
            part(5,(0,15,-20))
            eye((12.3,20,-38.3),3.8,50,hot,.65 if sk else .15)
            patch([(12,19,-36),(17,20,-27),(10,22,-15),(13,17,-24)],band)
            gem((6,18,-46),1.3,ink,n=4)
            for j in range(2):
                z=-14 if j==0 else 15
                k=-1 if j==0 else 1
                sidepart(s,7+2*j,(8,12,z))
                tube([(6,13,z,5),(19,9,z-9*k,4),(23,3,z+3*k,3),(25,2,z+6*k,0)],[main,main,band],5)
                for h in range(3):
                    tube([(23,2,z+3*k,2),(24+h*2,1.3,z+4*k-4,1.4),(21+h*6,0,z+4*k-10+2*h,0)],[band,base],3)
    part(0,O)
    for j in range(5):
        z=-18+j*8
        if not sk:tip((0,22,z),(0,39-2.7*j,z+9),5,hot if j<2 else band,5)
        else:gem((0,24-abs(j-2)*1.3,z),(2.7,1.6,4),light,.82,n=5)
    part(6,(0,12,19))
    if not sk:tube([(0,13,13,8),(0,10,30,7),(3,8,42,6),(11,6,53,5),(23,5,62,4),(36,7,65,3),(50,11,61,0)],[main,band,main,light,light,hot],7)
    else:tube([(0,13,13,8),(0,10,30,7),(4,8,44,6)],[main,band],7)
    if sk:tube([(4,8,41,5.8),(11,6,53,5.4),(23,5,62,4.6),(36,7,65,3.6),(50,11,61,0)],[blue,light,light,ice],7,1.47)
def penguin():
    dark='172341'
    lat([(6,0,0),(10,22,19),(33,29,24),(53,26,22),(69,17,16),(71,0,0)],[dark,dark,navy,dark,dark],10)
    ball((0,35,-15),(23,28,17),[silver,white,white,white],9,0,4)
    part(5,(0,64,0))
    lat([(54,0,0),(63,21,19),(80,23,21),(93,18,16),(100,0,0)],[dark,navy,dark,dark],10)
    for s in S:
        with flip(s):
            part(5,(0,64,0))
            with at((9,75,-18),(0,-24,0)):
                dome(O,10.8,7,white,12,0,1.27)
                eye((1,3,-6.7),4.3,9,navy)
            patch([(13,83,-18),(23,82,-9),(26,91,9),(18,87,-5)],gold)
            sidepart(s,9,(11,13,-1))
            lat([(0,9,15,12,-8),(4,11,19,12,-8),(12,6,7,11,0),(15,0,0,11,0)],[brass,gold,fire],6)
            sidepart(s,1,(20,55,0))
            tube([(17,59,0,8,9),(29,48,1,6,11),(38,29,-4,4,8),(41,19,-12,0,0)],[navy,navy,dark],6)
    part(5,(0,64,0))
    tube([(0,69,-14,8,5),(0,69,-23,8,4),(0,68,-33,0,0)],[fire,gold],6)
    part(6,(0,19,14));tip((0,20,12),(0,11,39),10,navy,6)
def hedge():
    lat([(5,10,19),(13,26,35),(33,31,36),(48,25,30),(57,0,0)],[bone,cedar,wood,bronze],9)
    for j in range(4):
        a=.36+j*.375
        for k in range(7):
            th=(k-3)*.48+(-.09 if j%2 else .09)
            x=30*sin(th);y=25+30*cos(th)
            with at((x*sin(a+.4),y-1,-21+15*j),(20-j*16,0,-math.degrees(th))):
                top=(0,17,14)
                v=[(-10,0,-6),(0,5,-12),(10,0,-6),(10,4,6),(0,6,13),(-10,4,6)]
                for h in range(6):
                    patch([v[h-1],v[h],top],[wood,cedar,'ca6339',bronze,'71332c',tan][h])
                patch([(-5,13,10),top,(5,13,10),(0,11,4)],honey)
    part(5,(0,27,-19))
    tube([(0,28,-11,20),(0,27,-31,23),(0,22,-44,14),(0,18,-57,6)],[cedar,tan,bone],9)
    gem((0,20,-57),(6,5,6),ink,n=6)
    for s in S:
        with flip(s):
            part(5,(0,27,-19))
            eye((15,28,-41),5.2,42,wood)
            ball((21,40,-31),(8,10,6),bronze,6,0,3)
            dome((21,40,-36),5,2,peach,6)
            for j in range(2):
                z=-19+39*j
                sidepart(s,7+j*2,(15,15,z))
                lat([(0,6,9,16,z-3),(6,8,11,16,z-3),(16,7,7,15,z)],[bronze,coal],5)
def tumble():
    # a separate glass shell on the body palette
    ball((0,26,-41),26,'52cff9',7,-1,4)
    for s in S:
        with flip(s):
            patch([(8,46,-53),(17,39,-54),(19,32,-56),(13,38,-59)],ice,.42)
    tube([(0,17,-13,0),(0,20,4,15),(0,22,20,19),(0,21,30,15),(0,17,39,0)],[gold,'186087',teal,navy],5)
    part(5,(0,18,-2))
    gem((0,17,-7),(14,13,12),violet,n=5)
    for s in S:
        with flip(s):
            gem((8,23,-11),4.8,sun,.48,n=3)
            sidepart(s,7,(10,17,0))
            tube([(9,18,2,4),(22,13,-9,3),(16,30,-25,0)],[gold,navy],3)
            sidepart(s,9,(11,18,18))
            for j in (0,1):
                tube([(9,17,10+j*12,4),(23,22,7+j*22,3),(29,0,2+j*36,0)],[navy,gold],3)
def grounded(i):
    if i in (18,22,23):mammal(i)
    if i==19:frog()
    if i==20:crab()
    if i in (21,26):reptile(i==26)
    if i==24:penguin()
    if i==25:hedge()
    if i==27:tumble()





def audit():
    def hull(q):
        return BVHTree.FromPolygons(q.reshape(-1,3).tolist(),np.arange(q.size//3).reshape(-1,3).tolist(),all_triangles=True)
    for i,nm in list(enumerate(names))[11:18]:
        t,c,ids=read(nm)
        for k in sorted(set(map(int,ids))-{0}):
            parent=k-2 if k in (3,4) and i not in (15,17) else 0
            b=hull(t[ids==parent]);p=np.array(joints[nm][k])
            bad=[]
            for a in [-60,-30,0,30,60]:
                r=rot(0,0,a) if k<5 else rot(0,a) if k in (5,6) else rot(a)
                seg=(t[ids==k]-p)@r.T+p
                if not b.overlap(hull(seg)):bad.append(a)
            assert not bad,(nm,k,bad)
    print('All active pivots passed intersection checks.')




def notes():
    places='meadow|coast|reed marsh|haunted moors|snowfields|jungle|desert|night orchards|plateau and savannah|winter woods|ash slopes|blossom country|jungle flowers|meadow flowers|moon gardens|reeds|blossom groves|dusk flowers|heath|marsh|rock pools|sunny rocks|dunes|woodland|northern ice|pine forest|caves|salt flats'.split('|')
    hz=[6,2.2,1.8,2.9,5,4.3,4,5,1.4,2,3.6,2.8,5,6,4,24,7,13,2.4,1.6,3,4,3,3.2,2,2.7,3.8,3]
    doc=['# Small wildlife','',
       'All 28 files live in `game/models/sm_NAME.glb`. One node `mesh`, metres, +Y up, facing -Z. Size is level span through sparkbeetle, then full length including tail or prop, except penguin height. Pictures fit each subject separately. The flock uses a 15 m camera depth.',
       '',
       'Pivot triples below are XYZ in **millimetres**, rounded to 0.1 mm. [joints.json](joints.json) has all 11 in metres keyed by NAME. Body 0 and unused slots are zero. Mirror X for the second ID in each pair. Hz suggests a full flap or gait cycle.',
       '',
       '|NAME|m|tris|habitat|Hz|1/2 wing|3/4 outer|5 head|6 tail|7/8 fore|9/10 hind|',
       '|---|---:|---:|---|---:|---|---|---|---|---|---|']
    def triple(p):
        return ','.join('%g'%round(v*1000,1) for v in p) if any(p) else '-'
    for i,nm in list(enumerate(names))[11:18]:
        j=joints[nm]
        for k in (1,3,7,9):assert np.allclose(np.array(j[k])*[-1,1,1],j[k+1])
        doc.append('|'+'|'.join([nm,str(sizes[i]),str(counts[nm]),places[i],str(hz[i])]+[triple(j[k]) for k in (1,3,5,6,7,9)])+'|')
    doc+=['',
      'Rotate around rest pivots. Wings roll oppositely on Z (+X rises for positive angle). Apply wrist bend first, then shoulder to both segments. Try 39 degrees plus 15 at the wrist. Dragonfly rear wings and sparkbeetle cases pivot independently on 3/4. Kitehawk glides solo. Penguin flippers use 1/2. Legs swing around X in opposing pairs up to 30 degrees, together on hops. Crab 7/8 drive claws and 9/10 each drive a bank of feet. Tumblebeetle pushes a fixed glass ball. Head and tail yaw on Y at 0.6 and 1.2 Hz, about 10 degrees each.',
      '',
      'Use linear baked COLOR_0, hard IDs in TEXCOORD_0.x, zero in .y and emission in TEXCOORD_1.y. Keep two-sided rendering and vertex alpha on glass surfaces. Standard viewers need the game shader for glow. Checked in Blender, including rigid hinge contact through 60 degrees. Godot import and glass sorting remain untested.',
      '',
      'Rebuild from this folder with `blender -b --factory-startup --python-exit-code 1 --python tools/small.py -- audit contact up down far night back`.']
    (ROOT/'NOTES.md').write_text('\n'.join(doc)+'\n',encoding='utf8')
if __name__=='__main__':build()


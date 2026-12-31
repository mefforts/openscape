"""Common Unlit. Background Blender, append -- review motion for the full proof set.
Projection, studio, GLB checks and AO helpers from the supplied champs1.py."""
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
kit.CRISP=False
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
joints,raw,stats,record,reach={},{},{},{},{}
O=(0,0,0)
S=(-1,1)
def count(k):return sum(len(d['p']) for d in k.get('s',[]))
def gather(k,key):return np.concatenate([d[key] for d in k['s']])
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
    for attr,socket in [('Tint','Base Color'),('Light','Emission Color'),('Metal','Metallic'),('Rough','Roughness')]:
        v=nodes.new('ShaderNodeVertexColor');v.layer_name=attr
        links.new(v.outputs[0],sh.inputs[socket])
    sh.inputs['Emission Strength'].default_value=2.7;sh.inputs['Roughness'].default_value=.42
def place(data,offset=O):
    p,c,v=data
    mesh=bpy.data.meshes.new('Form')
    V=(p.reshape(-1,3)+offset)[:,[0,2,1]]*[1,-1,1]
    mesh.from_pydata(V.tolist(),[],np.arange(len(V)).reshape(-1,3).tolist())
    rgb=c[...,:3]*(.29+.71*c[...,3:])
    rough=np.full_like(rgb,.52)
    for surface,amount in [('brushed',.39),('lightrock',.67),('fabric',.84),('leather',.51),('snow',.73),('palebark',.59)]:
        rough[v[...,0]==kit.L[surface]]=amount
    for name,a in [('Rough',rough),('Tint',rgb),('Light',c[...,:3]*v[...,1:2]),('Metal',np.broadcast_to(.58*(v[...,0:1]==21),rgb.shape))]:
        attr=mesh.color_attributes.new(name,'FLOAT_COLOR','POINT')
        attr.data.foreach_set('color',np.c_[a.reshape(-1,3),np.ones(len(V))].astype('f').ravel())
    mesh.polygons.foreach_set("use_smooth",np.ones(len(mesh.polygons),dtype=bool))
    mesh.normals_split_custom_set_from_vertices((v[...,2:].reshape(-1,3)[:,[0,2,1]]*[1,-1,1]).tolist())
    mesh.materials.append(mat)
    o=bpy.data.objects.new('cast',mesh);sc.collection.objects.link(o)
    return p.reshape(-1,3)+offset
def clear():
    for ob in list(sc.objects):
        if ob.name.startswith('cast'):bpy.data.meshes.remove(ob.data,do_unlink=True)
def shot(title,w,h,f,nite=False):
    key.data.energy=1.05 if nite else 4.1;backlight.data.energy=2.12 if nite else 3.7
    key.data.color=(.48,.61,1) if nite else (1,.88,.76)
    world.inputs[0].default_value=(.058,.074,.123,1) if nite else (.38,.49,.69,1)
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.cycles.samples=2 if title=='outline_40m' else f
    sc.render.filepath=str(pic/(title+'.png'))
    bpy.ops.render.render(write_still=True)
def ortho(w,h,y,span,angle=.09):
    cam.data.type='ORTHO';cam.data.ortho_scale=span
    cam.location=(0,-70,y+70*np.tan(angle));cam.rotation_euler=(pi/2-angle,0,0)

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
    u=m[mask][hit,None];w1=n[mask][hit,None]
    def interp(x):
        return x[face,0]*(1-u-w1)+x[face,1]*u+x[face,2]*w1
    N=norm(interp(v[...,2:]))
    view=norm(C-t.mean(1))[face]
    L=norm(np.array([-.55,.76,.62]))
    sun=np.maximum(N@L,0)[:,None]
    rim0=np.maximum(N@norm(np.array([.78,.56,-.46])),0)[:,None]
    spec=np.maximum((N*norm(view+L)).sum(1),0)[:,None]**32
    rgba=interp(c);T=rgba[:,:3];ao=rgba[:,3:]
    shine=np.where(v[face,0,:1]==21,.42,.08)
    pictures=[]
    for ni in [False,True]:
        col=T*(.26+.74*ao)*([.115,.132,.24]+sun*[.54,.26,.14]+rim0*[.25,.49,.87] if ni else [.33,.41,.54]+sun*[1.27,1.09,.94]+rim0*[.47,.71,1.09])
        col+=spec*shine*(.26 if ni else 1.)+T*v[face,0,1:2]*(3.6 if ni else 2.67)
        img=np.empty((w*w,3),'f');img[:]=[.64,.71,.81] if sil else [.024,.035,.065] if ni else [.197,.255,.345]
        img[pix]=[.007,.009,.02] if sil else col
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
        res[lev]=p,c,np.concatenate([v,g['NORMAL'][idx]],2)
    assert 'mesh' in res and 'far' in res
    return res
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



import random
heights=dict(whirl=1.98,rime=2.52,drift=4.704,skate=1.76,usher=2.80,plinth=5.192,scarab=1.76,bramble=2.30,bogback=4.,wisp=1.6)
air=['whirl','wisp']
quad=['skate','scarab']
heavy=['drift','plinth','bogback']
A=np.array
U=random.uniform
pick=random.choice
coal='191c22'; pitch='0d1218'; iron='414955'; steel='697783'; silver='acb8b8'
rust='945331'; brass='bc9057'; bronze='765036'; rope='ad906b'; leather='52382f'; oak='76523e'; wood='9b7651'
wine='63303a'; red='994638'; bone='d1c3a5'; flax='b6a886'; horn='928470'
snow='dbe4e3'; firn='afcad3'; ice='78a5ba'; blue='3f6073'; deep='243748'; slate='505768'
bark='47342e'; bog='302c29'; moss='656938'; sage='919460'; green='414933'; lake='2a5551'; clay='a86344'
rock='9b8973'; sand='c8b393'; chalk='dbceaf'; ochre='b88146'
def layer(c):
    if c in (iron,steel,silver,rust,brass,bronze):return 'brushed'
    if c in (wine,red,rope,flax):return 'fabric'
    if c in (leather,deep,blue,coal):return 'leather'
    if c in (wood,oak,bark,bog):return 'palebark'
    if c in (rock,sand,chalk,slate,horn):return 'lightrock'
    if c in (sage,moss,green):return 'lightmoss'
    if c in (firn,snow):return 'snow'
    return 'paint'
def part(tag,p=O):
    global b
    b=B();parts[tag]=(b,A(p,float))
    return b
def lr(s):return 'l' if s==1 else 'r'
def mirror(s):return b.at(k=(s,1,1))
def angles(n):return np.arange(n)*2*pi/n
def rgb(c):return np.minimum(kit.hexc(c),.746)
def tris(P,c,e=0,N=None):
    P=A(P,float)
    ok=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)>1.e-7
    if ok.any():b.tri(P[ok],None if N is None else N[ok],None,layer(c) if not e else 'paint',rgb(c),emit=e)
def skin(R,c,e=0,soft=0,cap=True,loop=False):
    R=A(R);m,n=R.shape[:2]
    ij=np.arange(n*m).reshape(m,n)
    h=np.stack([ij,np.roll(ij,-1,1),np.roll(np.roll(ij,-1,1),-1,0),np.roll(ij,-1,0)],-1)
    idx=h[:m if loop else m-1].reshape(-1,4)[:,[[0,1,2],[0,2,3]]].reshape(-1,3)
    if cap and not loop:
        ends=np.stack([np.zeros(n-2,int),np.arange(1,n-1),np.arange(2,n)],1)
        idx=np.vstack([idx,ends[:,::-1],ends+n*(m-1)])
    T=R.reshape(-1,3)[idx];N=None
    if soft:
        F=norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))
        G=np.zeros((n*m,3))
        for j in range(3):
            u=norm(T[:,j-1]-T[:,j]);v=norm(T[:,(j+1)%3]-T[:,j])
            np.add.at(G,idx[:,j],F*np.arccos(np.clip((u*v).sum(1),-1,1))[:,None])
        for j in [0,m-1]:
            if np.ptp(R[j],0).max()<1e-6:G[ij[j]]=G[ij[j]].sum(0)
        N=norm(soft*norm(G)[idx]+(1-soft)*F[:,None])
    tris(T,c,e,N)
def bodymesh(P,X,Z,W,D,c,n,e,sq,soft,keep,phase=0,loop=False):
    def form(ids,k,lod):
        a=angles(k)+phase
        sc=lambda t:np.sign(t)*np.abs(t)**sq
        x,z=sc(np.sin(a)),sc(np.cos(a))
        R=P[ids,None]+(X*W[:,None])[ids,None]*x[None,:,None]+(Z*D[:,None])[ids,None]*z[None,:,None]
        skin(R,c,e,(.86 if soft>.2 else soft) if lod else soft,not loop,loop)
    m=len(P)
    form(np.arange(m),n,False)
    if keep:
        with b.far():
            k=min(n,keep)
            ids=np.arange(m)
            if loop:ids=np.arange(0,m,2)
            elif m>4:
                ids=np.unique([0,m-1,*np.linspace(1,m-2,2 if m<7 else 3).round().astype(int)])
            form(ids,k,True)
def lat(rows,c,n=10,sq=1,soft=.98,k=0,e=0,phase=0):
    # height, half-width, half-depth, centre x z
    P=[];W=[];D=[]
    for y,w,*r in rows:
        d,x,z=(r+[0,0,0])[:3]
        P.append((x,y,z));W.append(w);D.append(d if r else w)
    bodymesh(A(P),A([1,0,0]),A([0,0,1]),A(W),A(D),c,n,e,sq,soft,k,phase)
def egg(p,r,c,n=8,m=4,k=0,e=0,sq=1,soft=1):
    x,y,z=p;w,h,d=(r,r,r) if np.isscalar(r) else r
    lat([(y-h*cos(a),w*sin(a),d*sin(a),x,z) for a in np.linspace(0,pi,m+1)],c,n,sq,soft,k,e)
def line(rows,c,n=6,k=0,e=0,soft=.97,loop=False,sq=1):
    P=A([r[:3] for r in rows],float)
    W=A([r[3] for r in rows]);D=A([r[-1] for r in rows])
    Y=norm(np.roll(P,-1,0)-np.roll(P,1,0)) if loop else norm(np.gradient(P,axis=0))
    x=A([1,0,0]) if abs(Y[0,0])<.9 else A([0,0,1])
    X=[]
    for d in Y:
        x=norm(x-d*(x@d))
        if x@x<.5:x=kit.frame(d)[0]
        X.append(x)
    X=A(X)
    bodymesh(P,X,np.cross(X,Y),W,D,c,n,e,sq,soft,k,loop=loop)
def rod(p,q,w,c,n=6,k=0,v=None,e=0):line([(*p,w),(*q,w if v is None else v)],c,n,k,e)
def spike(p,q,w,c,n=5,k=0):rod(p,q,w,c,n,k,0)
def hoop(p,r,w,c,n=14,h=5,ang=O,e=0,k=0,ratio=1):
    with b.at(p,ang):line([(r*sin(t),0,r*ratio*cos(t),w) for t in angles(n)],c,h,k,e,loop=True)
def block(p,d,c,be=0,r=O,k=False):
    with b.at(p,r):
        b.box(O,d,layer(c),rgb(c),be)
        if k:
            with b.far():b.box(O,d,layer(c),rgb(c))
def slab(v,z,t,c,border=None,k=False):
    v=A(v,float);a=v.mean(0)
    if np.cross([*(v[1]-v[0]),0],[*(v[2]-v[1]),0])[2]<0:v=v[::-1]
    def ring(f,h):return np.c_[a+(v-a)*f,np.full(len(v),z+h*t)]
    skin([ring(.88,-.5),ring(1,-.27),ring(1,.27),ring(.88,.5)],c)
    if border:skin([ring(1.008,.27),ring(.88,.514)],border,cap=False)
    if k:
        with b.far():skin([ring(1,-.5),ring(1,.5)],c)
def strip(ps,w,c,side=(1,0,0),e=0,far=False):
    # two sided, slightly twisted ribbons with a cropped point
    P=A(ps,float);D=norm(np.gradient(P,axis=0));v=norm(np.cross(D,np.cross(side,D)))
    W=A(w if not np.isscalar(w) else np.linspace(w,w*.16,len(P)))
    r=v*W[:,None];u=P+r;l=P-r
    T=[]
    for i in range(len(P)-1):
        T.extend([[u[i],l[i],u[i+1]],[l[i],l[i+1],u[i+1]]])
    T=A(T)
    G=norm(np.cross(-v,D))
    M=A([[G[i],G[i],G[i+1]] if j==0 else [G[i],G[i+1],G[i+1]] for i in range(len(P)-1) for j in (0,1)])
    N=norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))
    M=np.where((M*N[:,None]).sum(2,keepdims=True)>.24,M,N[:,None])
    tris(np.concatenate([T,T[:,::-1]]),c,e,np.concatenate([M,-M[:,::-1]]))
    if far:
        with b.far():tris([T[0][[0,1]].tolist()+[P[-1]], [P[-1],l[0],u[0]]],c,e)
def fringe(p,rx,rz,h,pal,num,wind=0,flare=1.25,span=pi,off=0,width=1):
    x,y,z=p
    for i in range(num):
        t=off+U(-span,span);u,v=sin(t),cos(t)
        a=U(.74,1.03);j=U(.3,1.12)*h;w=U(.45,1.5)*width
        strip([(x+rx*u*a,y+U(-1,1),z+rz*v*a),(x+rx*u*1.04+wind*.22,y-j*.4,z+rz*v*1.06),(x+rx*u*flare+wind+U(-2,2),y-j,z+rz*v*flare+U(-2,2))],[w,w*U(.56,1.2),w*.04],pick(pal),(v,U(-.3,.3),-u),far=i%6==0)
def pegs(p,w,c=brass):
    egg(p,w,c,5,2)
def crack(p,q,w,c=coal):
    p,q=A(p),A(q);d=q-p
    strip([p,p+d*.32+[w*2,0,0],p+d*.5-[w,0,0],q],w,c,side=(1,-.6,0))


def merge(rows):return tuple(np.concatenate(a) for a in zip(*rows))
def readmesh(k):return gather(k,'p'),gather(k,'c'),np.concatenate([gather(k,'u2'),gather(k,'n')],2)
def spun(v,R):return np.concatenate([v[...,:2],v[...,2:]@R.T],2)
def build(name):
    global parts,who
    who=name;parts={}
    random.seed(141+list(heights).index(name)*19)
    constructors[name]()
    if name not in air:
        for obj,_ in parts.values():
            for group in (obj.k,obj.farv):
                for item in group.get('s',[]):
                    y=item['p'][...,1]
                    if y.min()<0:y[:]-=y.min()*np.maximum(0,1-y/6)/(1-y.min()/6)
    pts=np.concatenate([gather(o.k,'p') for o,p in parts.values()]).reshape(-1,3)
    # Lock the approved pivot grid. Fit only the free tips above the rig.
    unit=dict(whirl=.01748200365112,wisp=.01419538941007,rime=.024164946222,usher=.02643422542866,
              skate=1.76/98,scarab=.0176,drift=.04529972463694,plinth=.04711100997086,
              bramble=2.3/104,bogback=.03726841066387)[name]
    ymax=pts[:,1].max()
    top=heights[name]/unit+(pts[:,1].min() if name in air else 0)
    cut=max(p[1] for o,p in parts.values())+1
    stretch=(top-cut)/(ymax-cut)
    pts[:,1]=np.minimum(pts[:,1],cut)+np.maximum(0,pts[:,1]-cut)*stretch
    total=B();joints[name]={}
    costs={}
    for tag,(o,p) in parts.items():
        joints[name][tag]=(p*unit).round(6).tolist()
        for coll in [o.k,o.detv,o.farv]:
            for d in coll.get('s',[]):
                x,y,z=d['p'].transpose(2,0,1)
                d['n'][...,1]/=np.where(y>cut,stretch,1.)
                d['n']=norm(d['n'])
                y[:]=np.minimum(y,cut)+np.maximum(0,y-cut)*stretch
                if not d['u2'][0,0,1]:
                    grain=np.sin(x*.71+y*.54+z*.37)*np.cos(y*.83-z*.73)
                    rain=np.sin(.39*x+.31*z+.067*y+np.sin(.16*y))
                    patina=np.cos(x*.13-y*.09+z*.11)*np.sin(.33*x+.24*y+.16*z)
                    dirt=np.clip(1-y/32,0,1) if name not in air else .04
                    n=d['n'][...,1]
                    f=(.92+.13*grain+.18*patina+.10*rain+.15*n)
                    rgb0=d['c'][...,:3]
                    warmth=rain*.067+patina*.09
                    tone=np.stack([1+warmth,1+.02*grain,1-warmth],-1)
                    tone*=1-np.asarray(dirt)[...,None]*[.32,.45,.54]
                    if d['u2'][0,0,0]==kit.L['brushed']:
                        tone*=1-np.maximum(0,-rain[...,None])**4*[.12,.36,.45]
                    if name=='plinth':
                        stain=np.clip((np.cos(x*.34+z*.22+.13*np.sin(y*.25))-.48)*1.8,0,1)
                        tone*=1-(stain*np.clip(.68-n*.5,0,1))[...,None]*[.46,.33,.26]
                    if name=='usher':
                        grey=rgb0.mean(-1,keepdims=True)
                        rgb0[:]=.31*rgb0+.69*grey*[1.09,1.01,.89]
                    else:rgb0[:]=.81*rgb0+.19*rgb0.mean(-1,keepdims=True)
                    rgb0[:]=np.minimum(.746,rgb0*tone*f[...,None])
                d['uv']=d['uv']*unit
                if coll is o.farv:total.k.setdefault('s',[]).append(dict(d,p=d['p']*unit,c=d['c'].copy()))
                d['p']=(d['p']-p)*unit
        costs[tag]=[count(o.k)+count(o.detv),count(o.farv)]
    a,f=map(int,np.sum(list(costs.values()),0))
    print(name,a,f,'span',np.round(np.ptp(pts,0)*unit,3),costs,flush=True)
    if 'draft' not in args:
        assert 13000<=a<=17000 and 900<=f<=1100
    # Horizon retains the larger forms and removes thin hems and splinters.
    ds=total.k['s']
    total.farv['s']=[dict(d,c=d['c'].copy()) for d in ds if len(d['p'])>=8 or d['u2'][0,0,1]]
    if count(total.farv)<900:total.farv['s']=[dict(d,c=d['c'].copy()) for d in ds]
    parts['all']=(total,A(O))
    for tag,(o,p) in parts.items():
        if 'draft' not in args:o.save('fo_'+name+'_'+tag,heights[name]*.089,15,ground=tag.startswith('leg') or tag=='all')
        for lev,k in [('mesh',o.k),('det',o.detv),('far',o.farv)]:
            if count(k):raw[name,tag,lev]=readmesh(k)
def assembly(name,mode=0,yaw=0,lev='mesh',u=1,split=False):
    J={t:A(j) for t,j in joints[name].items()}
    if lev in ['all','horizon']:
        p,c,v=raw[name,'all','mesh' if lev=='all' else 'far']
        return p@rot(0,yaw).T,c,spun(v,rot(0,yaw))
    B0=J.get('body',J.get('eye'));l=name in quad
    R=rot(*([0,0,0] if not mode else A([[0,0,0],[9,-9,2],[-14,20,-5],[30,-16,4],[-25,-8,13],[7,11,-4]][mode])*u))
    if name=='usher' and mode in (2,3):R=rot(2,-1 if mode==2 else -12,0)
    res={}
    for t,p in J.items():
        s=-1 if t.endswith('r') else 1
        r=R;x=B0+R@(p-B0)
        if t.startswith('leg'):
            a=[0,3 if name=='usher' else 10,-14,20,-25,45][mode]*s*(-1 if t.startswith('leg_b') else 1)
            if not l:r=rot(a*u);x=p
            else:r=R@rot(a*u)
        if t.startswith('arm'):
            swing=s<0 or name in heavy
            if name=='usher':swing=s>0
            a=([0,-34,-175,-98,38,-36] if swing else [0,-16,-33,24,-60,36])[mode]
            if name=='usher' and mode in (2,3):a=-90 if swing else -48
            r=R@rot(a*u,0,s*[0,7,5,4,23,4][mode]*u)
        if t=='arrow':
            ax,ar=res['arm_r'];x=ax+ar@(p-J['arm_r']);r=ar
        if t=='head':r=R@rot(-[0,6,-5,18,-8,4][mode]*u,-[0,-13,24,-18,20,8][mode]*u)
        if t=='tail':r=R@rot(0,mode*8*u)
        if t=='ring':r=rot(0,0,mode*51*u);x=p
        if t=='veil':r=rot(9*sin(mode*2)*u,0,5*sin(mode)*u);x=p
        if t=='eye':r=rot(mode*3*u,8*sin(mode)*u)
        res[t]=x,r
    if name=='usher' and mode in (2,3):
        from mathutils import Vector
        # A rigid bow. Rotate its long axis upright and seat the nock against the string.
        pitch0=-90 if mode==2 else -84
        aim=rot(pitch0,8 if mode==2 else 0)@rot(0,-12,0)
        left=res['arm_l'][0];right=res['arm_r'][0]
        unit=(J['arm_r'][1]-J['arrow'][1])/37
        grip=left+aim@(A([2,-37,3])*unit)
        direction=-aim[:,1]
        nock=grip-13*unit*direction
        hand=J['arrow']-J['arm_r']
        pull=A(Vector(hand).rotation_difference(Vector(nock-right)).to_matrix())
        if mode==3:pull=rot(-52,17,-18)
        res['arm_l']=left,aim
        res['arm_r']=right,pull
        res['arrow']=nock+direction*(29*unit+(.83 if mode==3 else 0)),aim@rot(90)
    if split:return res
    data=[]
    for t,(x,r) in res.items():
        for level in ['mesh','det']:
            if (name,t,level) in raw:
                p,c,v=raw[name,t,level];data.append(((p@r.T+x)@rot(0,yaw).T,c,spun(v,rot(0,yaw)@r)))
    return merge(data)
def check(name):
    costs={};pts=[]
    for t in [*joints[name],'all']:
        levels=scan(out/('fo_'+name+'_'+t+'.glb'))
        for lev,d in levels.items():
            raw[name,t,lev]=d
            if t!='all' and lev!='far':pts.append(d[0]+joints[name][t])
        costs[t]={lev:len(d[0]) for lev,d in levels.items()}
    span=np.ptp(np.concatenate(pts).reshape(-1,3),0)
    record[name]=dict(size_m=span.round(4).tolist(),parts=costs)
    print('verified',name,span,flush=True)
def proofs(names):
    if ('draft' in args or 'views' in args) and 'cost' not in args:
        for name in names:
            w=288
            rows=[]
            for poses in [[(0,0),(0,-90),(0,167),(0,33)],[(1,-35),(2,23),(3,-55),(4,155)]]:
                row=[]
                for mode,y in poses:row.append(tile(assembly(name,mode,y),w,3 if mode==0 else 8)[0])
                rows.insert(0,row)
            rows.insert(0,[tile(assembly(name,0,y,'all'),w,25)[i] for y,i in [(0,0),(-50,0),(152,0),(15,1)]])
            sheet(name+'_views',rows)
            print('views',name,flush=True)
    if 'review' in args:
        for name in names:
            rows=[]
            for i in range(1,6):
                tests=[tile(assembly(name,i,y),247,d) for y,d in zip((25,-64,145) if i%2 else (-28,80,170),(3,8,25))]
                rows.insert(0,[t[light] for light in range(2) for t in tests])
            sheet(name+'_motion',rows)
            print('pose sheet',name,flush=True)
    if len(names)==10 and ('review' in args or 'outline' in args):
        proofs_outlines()
def proofs_outlines():
    order=list(heights)
    sheet('outlines',[[tile(assembly(n,0,(49 if n in quad else 27),'all'),272,40,True)[0] for n in order[j:j+5]] for j in (5,0)])
def run_job():
    choices=[name for name in heights if name in args] or list(constructors)
    path=root/'joints.json'
    if path.exists():joints.update(json.loads(path.read_text()))
    for name in choices:
        if 'reuse' not in args:build(name)
        if 'draft' not in args:check(name)
    if not set(args)&{'reuse','draft'}:
        path.write_text(json.dumps(joints,indent=2)+'\n')
        statsfile=root/'triangles.json'
        totals=json.loads(statsfile.read_text()) if statsfile.exists() else {}
        totals.update(record)
        statsfile.write_text(json.dumps(totals,indent=2)+'\n')
    if 'motion' in args:test_motion(choices)
    proofs(choices)
    if 'studio' in args:
        if 'update' in args:
            for name in heights:
                if name not in choices:check(name)
            gallery(list(heights))
            proofs_outlines()
        else:gallery(choices)
constructors={}
def creature(f):constructors[f.__name__]=f;return f


@creature
def whirl():
    ember='ea7536'
    part('eye',(0,64,0))
    with b.at((0,64,0)):
        egg(O,(18,17,15),coal,16,9,6,soft=.94)
        for j in range(5):
            hoop(O,16+j*.76,1.7 if j%2 else .84,pick([iron,bronze,rust]),17,5,(60+j*23,27*j,25))
        for a in angles(11):
            with b.at(r=(0,0,a*180/pi)):
                line([(0,16,0,2),(6,15,-8,4),(8,9,-14,3),(3,2,-17,1),(-1,0,-17,0)],pick([coal,iron,'524848']),6)
        for j in range(13):
            with b.at(r=(0,0,j*360/13)):
                z=U(10,12)
                line([(4,4,z+3,1.7),(0,10,z+3,4),(U(-9,-5),15,z-2,2.6),(-12,17,z-6,0)],pick([coal,iron,'363135']),6,3 if j%3==0 else 0)
        hoop((0,0,15.3),6.7,1.25,rust,20,6,(90,0,0))
        hoop((0,0,16),5.45,.55,ember,21,4,(90,0,0),1.45,3)
        egg((0,0,15.1),(2.6,4.9,1.2),ember,8,4,4,1.8)
    part('ring',(0,64,0))
    with b.at((0,64,0)):
        for j in range(4):
            spiral=[]
            for t in angles(50):
                r=29+j*1.85+5*sin(t*3+j)
                spiral.append((r*cos(t),r*sin(t),6*sin(t*4+j*2)-1,.39 if j%2 else .72))
            line(spiral,ember if j==1 else [iron,iron,rust,bronze][j],4,3 if j==1 else 0,1.25 if j==1 else 0,loop=True)
        for i in range(3):
            line([((23+4*sin(3*t))*cos(t),(23+4*sin(3*t))*sin(t),13*sin(t*2+i*2),.35+i*.31) for t in angles(29)],ember if i==0 else rust,5,3 if i==0 else 0,.92 if i==0 else 0,loop=True)
        for j in range(9):
            with b.at(r=(0,0,40*j+U(-7,7))):
                f=U(.75,1.18);z=U(-7,6)
                line([(-13,19,z-4,.3),(-7,26,z,3.5,2.7),(3,32,z+2,5,3),(16,34,z+3,3,1.6),(34*f,30,z+4,0)],pick([iron,coal,'4e4646']),8,4,soft=.9)
                for i in range(14):
                    t=U(22,39);a=U(16,35)
                    strip([(-6,t-5,z),(7,t,z+U(-5,6)),(a,t+U(-4,4),z+6)],U(.21,1.25),pick([iron,bronze,coal,slate]),(0,1,0))
                for i in range(6):
                    x=U(0,28);y=U(29,42)
                    with b.at((x,y,z+U(-8,6)),(10,20,U(-38,18))):egg(O,(U(.8,4),U(.45,1.9),U(.5,2)),pick([coal,slate,rust,'817875']),5,2)
        for i in range(14):
            with b.at(r=(0,0,i*360/14)):
                for j in range(3):
                    line([(-7,27+j*2,3,1.4),(3,30+j*2,6,1.2),(18+j*2,29+j*3,5,0)],pick([iron,coal,'66524c']),5)
    part('veil',(0,51,-4))
    for j in range(8):
        line([((17-t*11)*sin(t*3+j)+10*t,57-41*t,(17-10*t)*cos(t*3+j)-6-t*6,4.75*(1-t)**.77) for t in np.linspace(0,1,7)],pick([iron,coal,'514d4e']),5,3 if j%2 else 0)
    for j in range(32):
        t=U(0,6.28);y=U(7,45);r=y*.4+4
        egg((r*sin(t)+7,y,r*cos(t)-8),(U(.4,2.1),.8,1.4),pick([rust,coal,slate,iron]),5,2)
    for j in range(194):
        a=U(0,2*pi);h=U(24,55);r=U(11,26)
        P=[]
        for f in np.linspace(0,1,8):
            t=a+f*h*.056;d=r*(1-.74*f)
            P.append((d*sin(t)+10*f*f,58-h*f,d*cos(t)-5-8*f))
        strip(P,U(.15,1.24),pick([iron,coal,'6a5a50',slate,coal]),(cos(a),-.72,-sin(a)),far=j%4==0)
    for a in angles(60):
        with b.at((0,64,0),(0,0,a*180/pi)):
            y=32+6*sin(a*4)
            strip([(-12,y-7,4),(0,y,5),(11,y+2,5),(20,y+1,3),(34,y-4,0)],.53+.32*cos(a*23),iron if sin(a)>0 else coal,(0,1,0),far=True)
    for i in range(6):
        line([((14-t*8)*sin(t*4+i)+9*t,55-46*t,(17-11*t)*cos(4*t+i)-5-7*t,1.7*(1-t)) for t in np.linspace(0,1,9)],ember if i==3 else coal,4,3 if i in (0,2,3,4) else 0,.8 if i==3 else 0)
@creature
def wisp():
    gas='cbdc80'
    part('eye',(0,71,0))
    with b.at((0,71,0)):
        lat([(-15,0),(-9,6),(-3,6),(4,4,5,1,0),(12,4,4,-1,0),(22,0,0,5,0)],gas,16,k=5,e=.87)
        for i in range(9):
            with b.at(r=(0,i*40,0)):
                tendon([(0,-20,2,2),(3,-12,7,3.4),(4,-4,9,2),(1,U(2,13),9,0)],pick([green,bronze,bark]),6,3 if i%2 else 0)
        hoop((0,-14,0),9,1.3,bronze,17,6)
        for i in range(14):
            egg((U(-10,10),U(-9,16),U(-10,10)),U(.34,.82),gas,5,2,e=1.2)
    part('ring',(0,71,0))
    with b.at((0,71,0)):
        for i in range(10):
            a=i*36+15
            with b.at(r=(0,a,0)):
                w=U(1.6,3.5);s=1 if i%2 else -1
                tendon([(0,-28,2,w),(3*s,-21,11,w*1.4),(6*s,-11,19,w),(0,4,21,w*.75),(-6*s,15,16,w),(-6*s,22,7,w*.7),(1,26,1,w*.67),(8,U(28,36),U(2,15),0)],pick([bark,oak,green,'614a36']),7,4)
                line([(2,-19,12,1.7),(6*s,-11,20,1.3),(s*10,-6,23,1),(s*15,4,25,0)],pick([oak,bark,horn]),5)
                for j in range(4):
                    y=U(-7,12);x=U(-5,3)
                    line([(x,y,19,1.1),(x-2,y+4,24,1.3),(x-1,y+U(6,12),27,0)],pick([green,sage,moss]),4)
        for j in range(3):
            hoop((0,24+j,0),8-j,1.3,pick([oak,bronze,bark]),15,5,(U(-10,10),0,9))
        for j in range(2):
            hoop(O,24+j*4,1.1 if j else 2.1,oak if j else bark,23,5,(86+j*5,7,0),k=3)
        for i in range(7):
            with b.at(r=(0,0,40+i*9)):
                line([(0,21,1,2.3),(5,29,1,2.9),(16,33,0,1.2),(24,31,0,0)],green if i%2 else oak,6,3 if i%3==0 else 0)
                for j in range(5):
                    strip([(6,29,1),(12,34,j-2),(U(16,25),U(31,38),j-2)],1.2,pick([sage,moss,green]),(0,1,0))
        for t in angles(12):
            with b.at(r=(0,0,t*180/pi)):
                line([(0,23,0,2.1),(4,27,0,1.65),(6,34,3,0)],pick([oak,green,bark]),5,3 if t<3 else 0)
        for j in range(12):
            with b.at(r=(0,0,j*30)):
                for i in range(2):
                    egg((i*1.6,24.6,-1),(2.8-i,1.55,1.8),sage if j%3 else green,6,3)
    part('veil',(0,51,0))
    egg((0,50,0),(12,9,12),bog,10,5,5)
    for i in range(13):
        with b.at(r=(0,28*i,0)):
            h=U(23,44)
            line([(0,52,5,2.2),(1,42,10,1.85),(-2,32,9,1),(2,53-h,11,0)],pick([green,moss,bog]),5,3 if i%4==0 else 0)
            egg((1,42,11),(1.4,2.7,1.4),pick([ochre,wood,green]),6,3)
    for j in range(198):
        a=U(0,2*pi);h=U(16,53);r=U(4,15);w=U(.16,1.21)
        P=[]
        for f in np.linspace(0,1,9):
            d=r*(1-.48*f+.13*sin(7*f+a))
            P.append((d*sin(a+f)+6*f*f+sin(7*f+a),54-h*f,d*cos(a+f)-15*f*f))
        strip(P,[w*.6,w,w*.95,w*.85,w*.77,w*.66,w*.47,w*.23,.03],pick([moss,bog,green,green,lake,sage]),(cos(a),.1,-sin(a)),far=j%2==0)
        if j%11==0:egg(P[-1],(.49,1.2,.49),lake,6,3)
    for i in range(9):
        with b.at((0,49,0),(0,i*40,0)):
            line([(0,4,4,3),(2,-3,11,2.6),(0,-14,12,1.2),(-2,U(-38,-19),9,0)],pick([green,oak,bark]),5,3 if i%3==1 else 0)

def curve(rows,steps=2):
    # Interpolate all channels together, preserving each designed station.
    q=A(rows,float);d=np.gradient(q,axis=0)
    t=np.arange(steps)[None,:,None]/steps
    seg=q[:-1,None]+(q[1:]-q[:-1])[:,None]*t*t*(3-2*t)+t*(1-t)*((1-t)*d[:-1,None]-t*d[1:,None])
    return np.vstack((seg.reshape(-1,q.shape[1]),q[-1]))
def sculpt(rows,c,n,warp=None,k=0,steps=2,sq=1):
    a=angles(n)
    R=[]
    for y,w,d,x,z in curve(rows,steps):
        sc=lambda u:np.sign(u)*abs(u)**sq
        ring=[]
        for t in a:
            u=sc(sin(t));v=sc(cos(t))
            pt=A([x+w*u,y,z+d*v])
            ring.append(pt if warp is None else pt+warp(y,u,v,t))
        R.append(ring)
    skin(R,c,soft=1)
    if k:
        with b.far():lat([rows[i] for i in np.linspace(0,len(rows)-1,5).round().astype(int)],c,k,sq)
def tendon(rows,c,n=9,k=0,steps=2):
    line(curve(rows,steps),c,n,soft=1)
    if k:
        with b.far():line([rows[i] for i in np.linspace(0,len(rows)-1,min(5,len(rows))).round().astype(int)],c,k)
def hand(p,size,c,closed=True,k=4):
    with b.at(p,k=size):
        sculpt([(-2.1,1.14,2.7,.94,0),(-1,1.76,3.47,1,0),(1,1.78,3.45,.96,0),(2.6,1.84,2.95,.45,0),(4.4,2.2,2.57,.1,0)],c,12,k=k,sq=.85)
        nail={sand:rock,bark:horn,slate:iron,flax:horn}.get(c,oak)
        for i in range(4):
            z=(i-1.5)*1.61;h=[.84,1,1.06,.95][i]
            if closed:
                rows=[(1.63,.4,z,.94),(1.8,-1.83*h,z,.98),(1.24,-2.72*h,z,.88),(.1,-3.14*h,z,.86),(-1.36,-2.62*h,z,.84),(-1.98,-1.9*h,z,.75),(-1.97,-.6*h,z,.61),(-1.89,-.36*h,z,.26)]
            else:
                rows=[(1.4,.38,z,.87),(1.67,-1.77,z,.99),(1,-3.46*h,z*1.16,.83),(.82,-5.2*h,z*1.27,.84),(-.01,-6.3*h,z*1.37,.71),(-.57,-7.55*h,z*1.42,.68),(-1.57,-8.27*h,z*1.48,.48),(-1.96,-8.35*h,z*1.49,.09)]
            line(rows,c,7,sq=.89)
            with b.at((-2.58,-1.22*h,z) if closed else (-1.04,-8.32*h,z*1.46),(0,0,7 if closed else -56)):
                egg(O,(.18,.61,.48),nail,6,3)
            if c!=leather:
                line([(.75,3.25,z*.7,.19),(1.91,1.41,z*.85,.34),(2.23,-1.74,z,.07)],c,5)
        tendon([(0,2.6,1.3,1.4),(-1.42,1.36,2.48,1.27),(-2.6,.45,2.41,1),(-2.92,-.41,1.46,.91),(-2.72,-1.21,.35,.66),(-2.51,-1.4,.1,.24)],c,7)
def boot(p,size,c,cleat=False):
    with b.at(p,k=size):
        lat([(0,4.5,8.3,0,2.6),(1.4,4.9,8.7,0,2.6),(2,4.6,8.4,0,2.6)],pitch,10,.48)
        lat([(1,4.6,8.6,0,2.6),(3.4,4.6,8.4,0,2.6),(5.2,4.25,6,0,1.2),(7,3.7,4),(12,4,4)],c,10,.62,k=4)
        for j in range(3):
            block((0,5+j*2.3,5.6-j*.85),(6.5,.63,1),oak if cleat else bronze,.16,(0,0,(-1)**j*9))
        if cleat:
            for t in angles(8):
                spike((4.6*sin(t),2,2.6+8.7*cos(t)),(5.25*sin(t),0,2.6+9.7*cos(t)),.88,steel)
            block((0,2.55,10.7),(6.9,2,1.9),steel,.53)
def icepick(p,q,w,k=0):
    p=A(p);q=A(q)
    line([(*p,w*.56),(*(p*.75+q*.25),w),(*(p*.25+q*.75),w*.58),(*q,0)],pick([firn,ice,'87a8b9']),5,k,soft=.03)
    strip([p+[-.3*w,0,.54*w],p*.75+q*.25+[-.48*w,0,.8*w],q],w*.19,snow)
def uniform(s,r):
    x=6.3 if r else 5.1;hip=43 if r else 47
    part('leg_'+lr(s),(x*s,hip,0))
    with mirror(s):
        with b.at((x,0,0),k=1 if r else .83):
            h=hip/(1 if r else .83)
            def knee(y,u,v,t):
                a=sin(4*t+y*.13+1.4)+.4*cos(7*t-y*.25)
                f=.41*a+.52*cos(y*1.38+2*u)*np.exp(-((y-h*.58)/5)**2)
                return A([u*f,.66*sin(t*2+y*.26),v*f])
            sculpt([(6,3.4,3.4,2,0),(14,3.72,4,2,-1),(h*.46,5,5,1.4,1),(h*.52,4.6,4.7,1.25,1.4),(h*.56,5.3,5.1,1,1.63),(h*.63,4.89,5,1,1.1),(h*.79,6,6.5,.3,.6),(h,5.83,6,0,0),(h+4,2.4,3,0,0)],deep if r else '373138',16,knee,5)
            sculpt([(6,3.99,4,2,0),(11,4.24,4.17,2,0),(13,4.78,4.66,1.9,0),(15,4.39,4.4,1.8,0),(h*.45,5,5,1.5,.4),(h*.48,5.49,5.56,1.4,.7)],leather if r else coal,12,lambda *a:knee(*a)*.52,3)
            for i in range(2):
                with b.at((1.6,12+i*4,0),(6,0,i*12-5)):lat([(0,4.86),(.34,5.14),(1.22,5)],oak if r else iron,12)
            boot((2,0,0),1,leather if r else coal,r)
            egg((1,h*.55,5.2),(4,4.1,1.5),steel if r else leather,7,3)
    a=16 if r else 14;y=73 if r else 76;hy=39
    part('arm_'+lr(s),(s*a,y,0))
    with mirror(s):
        def sleeve(h,u,v,t):
            f=.38*sin(4*t+.22*h)+.27*cos(6*t-.08*h)+.78*sin(h*1.17+2*u+v)*np.exp(-((h-57)/9)**2)
            return A([u*f,.65*cos(3*t+h*.17),v*f])
        sculpt([(41,3,3,a+2,3),(49,4.58,4.88,a+2,1),(52,5.01,5.42,a+2,0),(55,4.41,4.5,a+2,-1),(57,4.92,5.01,a+2,-1.48),(59,5.64,5.1,a+1.8,-1),(y-9,5.81,6,a+1,.1),(y-3,6.49,7,a,.2),(y+1,6.14,6,a,0),(y+5,3,4,a,0)],blue if r else wine,12,sleeve,5,3)
        lat([(41,3.94,4.1,a+2,3),(44,5.4,5.4,a+2,2.5),(50,5.71,5.85,a+2,0),(51,5.45,5.5,a+2,0)],leather if r else coal,12,.89,k=3)
        for j in range(2):lat([(43+6*j,5.7+j*.28,5.7+j*.28,a+2,2.55-j*2.25),(44+6*j,5.7+j*.28,5.7+j*.28,a+2,2.55-j*2.25)],oak if r else brass,9)
        hand((a+2,hy,3),1.1 if r else .92,leather if r else flax,not r or s<0)
        if r:
            sculpt([(68,6.2,6,a+1,0),(71,7.93,8.33,a,0),(75,7.8,8.4,a,0),(79,6,6,a,0),(81,2,2,a,0)],ice if s>0 else deep,14,sleeve,4)
            if s>0:
                for j in range(4):
                    tendon([(23-j*2,77,3,2.3),(23-j*2,69,5,2.7),(24-j,60,4,1.52),(24-j,48+j*2,4,0)],firn if j==1 else ice,7)
            for i in range(15 if s==1 else 2):
                z=U(-6,6);u=U(0,6)
                icepick((17+u,73,z),(20+u*1.7,U(83,98) if s>0 else U(76,84),z-6),U(1.5,4.1),3 if i<1 else 0)
            for i in range(9 if s==1 else 1):icepick((22,U(52,68),U(-3,3)),(U(23,27),U(41,54),0),1.6)
        else:
            egg((a,y+1,0),(7.2,4,7),coal,10,4,4)
            hoop((a,y+1,0),6.7,.72,brass)
            fringe((a,y+1,0),6.5,6.4,10,[brass,bronze,rope],23,1,width=.78)
@creature
def rime():
    global b
    for s in S:uniform(s,True)
    part('body',(0,44,0))
    def parka(y,u,v,t):
        f=(.68*sin(7*t+.065*y)+.44*sin(11*t-.04*y)+.64*sin(y*.94+u*3+v*1.2)*np.exp(-((y-52)/10)**2))
        return A([u*f,.94*sin(2*t-y*.11),v*f])
    sculpt([(35,13,10,0,0),(36,15,11,0,0),(40,15.1,11.6,0,0),(46,13.6,10.6,0,0),(50,11.8,9,0,0),(53,13.4,10,0,.2),(56,12,9.4,0,.6),(64,15,10,0,1),(72,19,12,0,0),(76,15,10,0,0),(81,7,7,0,2),(84,5,5,0,3)],blue,32,parka,6,sq=.88)
    for j in range(3):
        tendon([(-10,53+j*2,6,.04),(-4,53+j*2,10,.93),(3,55+j*2,10.7,.74),(10,60+j*2.4,7,.2)],blue,6)
    lat([(47,14,11),(51,13,10)],leather,13,.71)
    block((0,49,11),(5,4.5,1.4),brass,.45)
    with b.at((0,66,-12),(9,0,0)):
        sculpt([(-14,8,4,0,0),(-12,10.8,6.2,0,0),(-7,11,6.95,0,0),(4,10.9,6,0,0),(10,11,6.45,0,0),(14,9,5,0,0)],leather,16,lambda *a:parka(*a)*.38,5,sq=.52)
    with b.at((0,66,-12),(9,0,0)):
        block((0,8,-7),(22,10,3),oak,1)
        block((0,-6,-7),(15,10,3),leather,1.2)
        for s in S:
            block((7*s,0,-8.6),(2,25,1),bronze,.27)
            block((7*s,4,-9),(3.4,3.7,1),brass,.3)
            for j in range(6):
                x=s*U(1,11)
                icepick((x,12,-6),(x+2,U(-5,9),-11),U(.8,2.7))
    rod((-13,79,-14),(13,79,-14),4.4,oak,10,4)
    for s in S:
        with mirror(s):
            line([(9,50,6,1.7),(9,62,9.5,1.9),(11,73,8,2),(11,78,1,2),(10,78,-12,2)],leather,6)
            block((9,47,9),(7,6,4),oak,.7,(4,30,0))
            hoop((8,79,-14),4.47,.69,bronze,12,4,(0,0,90))
            for i in range(5):
                x=U(1,13)
                icepick((x,U(55,66),8),(x+3,U(36,51),12),U(.7,2))
    for i in range(5):
        hoop((-9+i*.48,51,11+i*.38),4.3+i*.19,.58,rope,14,4,(83,-17,8),ratio=1.74)
    for i in range(12):
        x=U(4,14)
        icepick((x,72,8),(x-9,U(46,66),13),U(1,3.3),3 if i%4==0 else 0)
    for i in range(12):
        x=-10+i*1.7
        strip([(x,39,10),(x-1,35,12),(x+2,32+sin(i*2)*2,13)],1.1,deep if i%2 else blue)
    egg((0,77,3),(16,6,13),wine,12,4,5)
    fringe((0,78,2),14,12,12,[flax,horn,bone,silver],75,3,width=1.6)
    for i in range(4):
        strip([(6,77,-7),(16,74,-14),(25,64,-17),(U(27,35),U(46,57),-22)],U(1.6,3.5),pick([wine,red]),(0,1,0),far=True)
    part('head',(0,80,3))
    egg((0,85,5),(10,13,12.3),deep,16,10,5)
    egg((0,85,11),(8,8.7,6),coal,10,5)
    with b.at((0,86,13),(-76,0,0)):
        hoop(O,8.3,2.4,horn,16,6,ratio=1.16)
        for t in angles(39):
            line([(8*sin(t),0,9*cos(t),1.6),(9*sin(t),-2,10*cos(t),1.25),(11*sin(t)+2,-4,11*cos(t)-2,0)],pick([flax,horn,bone]),4)
    egg((0,81,14),(7.2,6,5.2),deep,10,4)
    for s in S:
        with mirror(s):
            egg((3.3,87,16),(3.8,1.9,2.5),steel,8,4)
            egg((3.3,87,17),(3.3,1.55,2.1),pitch)
            with b.far():rod((3.1,87,9),(3.1,87,18.9),2.4,pitch,4,v=1.6)
            egg((3.1,87,19),(1.45,.23,.19),'9ed8e1',6,3,3,e=1)
    for i in range(9):
        x=U(-9,6)
        icepick((x,91,15),(x-2,U(76,87) if x>1 else U(87,91),20),U(1,2.4),3 if i%3==0 else 0)
        icepick((x,90,6),(x+6,U(96,102),U(-6,4)),U(1,3),3 if i<2 else 0)
    with b.at((0,87,17),(12,0,0)):
        egg((0,3,0),(9,2.35,4),ice,10,4,4)
    for i in range(13):
        x=U(-7,7)
        icepick((x,83,17),(x+2,U(68,79),19),U(.63,1.95),3 if i%4==0 else 0)
    b=parts['arm_l'][0]
    icepick((17,70,-2),(36,102,-12),5.5,4)
    icepick((21,71,-3),(39,90,-10),3.9,3)
    icepick((20,70,4),(33,85,5),3.2,3)
    b=parts['arm_r'][0]
    with b.at((-18,39,3),(0,50,-14)):
        line([(17,1,0,.7),(14,0,0,1.6),(-12,0,0,1.35),(-29,-5,0,1.54),(-36,-6,0,1.25)],wood,8,4)
        for i in range(8):rod((i-5,0,0),(i-4.15,0,0),1.64,leather if i%2 else bronze,7)
        slab([(-39,-8),(-33,-8),(-34,2),(-37,8),(-39,8)],0,4.3,iron,steel,True)
        slab([(-38,6),(-36,9),(-27,16),(-33,8)],0,2.6,steel,silver,True)
        slab([(-39,-7),(-34,-6),(-31,-15),(-40,-14)],0,2.3,iron,silver,True)
        for s in S:pegs((-36,-5,2.35*s),1,brass)
        hoop((13,-3,0),4,.5,oak,12,4,(90,0,0),ratio=1.55)
    # Splay the sleeves a little to clear the bulky belted parka.
    for s in S:
        arm,pivot=parts['arm_'+lr(s)]
        m=rot(0,0,s*7)
        for coll in (arm.k,arm.farv):
            for d in coll['s']:
                d['p']=(d['p']-pivot)@m.T+pivot
                d['n']=d['n']@m.T
@creature
def usher():
    global b
    for s in S:uniform(s,False)
    part('body',(0,47,0))
    def velvet(y,u,v,t):
        f=.43*sin(8*t+.11*y)+.48*sin(6*t-.1*y)+.32*cos(y*1.15+2*t)
        return A([u*f,.72*sin(2*t-y*.11),v*f])
    sculpt([(40,11,8,0,0),(47,11,8,0,0),(55,8,6,0,0),(64,9,7,0,0),(74,15,9,0,0),(78,14,7,0,0),(80,5,5,0,0),(85,4,4,0,2)],wine,24,velvet,6)
    # Full bias-cut back. Each gore follows the shoulder and flares behind the knees.
    def hem(a,t):
        gap=.73+.25*sin(t*4)+.3*t
        theta=gap+(2*pi-2*gap)*a
        radius=np.interp(t,[0,.12,.32,.42,.51,.8,1],[13,15,9.5,11,13,18,22])
        wave=sin(18*pi*a+1.9*t+.64*sin(a*27+t*4))+.41*sin(34*pi*a-t)
        r=radius+wave*(.94+1.53*t)
        return A([r*sin(theta)+1.86*t*t,78-71*t+t**7*(4*sin(32*a)+2*cos(61*a)),r*.8*cos(theta)-8*t*t])
    def train(n,m):
        R=A([[hem(a,t) for a in np.linspace(0,1,n)] for t in np.linspace(0,1,m)])
        D=norm(np.cross(np.gradient(R,axis=0),np.gradient(R,axis=1)))
        for j in [-1,1]:
            T=[];N=[]
            for i in range(m-1):
                for l in range(n-1):
                    for tri in [[(i,l),(i+1,l),(i+1,l+1)],[(i,l),(i+1,l+1),(i,l+1)]]:
                        T.append([R[p] for p in tri[::j]]);N.append([D[p]*j for p in tri[::j]])
            tris(T,wine,0,A(N))
    train(46,11)
    with b.far():train(10,5)
    for i in range(103):
        a=U(0,1);start=U(.47,.91);end=U(max(.9,start+.06),1.008)
        p=[hem(a,t)+[sin(a*6.28)*.33,0,cos(a*6.28)*.47] for t in np.linspace(start,end,5)]
        p[-1][1]=max(.03,p[-1][1]-U(1,8))
        strip(p,[.5,1.1,1.45,.73,.045],pick([wine,'482f34','574043',coal,'794e47']),(cos(a*5+1),0,-sin(a*5+1)),far=i%13==0)
    for s in S:
        with mirror(s):
            for i in range(3):
                tendon([(3+i,53,6,.24),(6+i,46,6.8,.94),(8+i*1.5,36,6-i,1.38),(9+i*2,23,5-i*1.6,.86),(12+i*2,9+i*2,2-i,0)],wine if i!=1 else '573a40',6)
            slab([(1,57),(4,72),(13,80),(12,73),(8,70),(10,69)],8,2,coal,bronze,True)
            for i in range(5):
                x=3+i*.56;y=56+3*i
                pegs((x,y,7.9),.91)
                strip([(x,y,7.85),(x+1.8,y-.52,6.93),(x+3.7,y+1,4.6)],.39,brass,(0,1,0))
            line([(3,79,-3,2),(8,81,-5,2),(13,86,-7,0)],coal,6)
    slab([(-5,77),(5,77),(0,62)],8,2,flax,rope)
    for i in range(4):egg((0,76-i*2,10),(5-i*.8,1.95,2.34),bone,8,3)
    lat([(50,10,7.6),(54,9,7.3)],coal,10)
    with b.at((0,67,-9),(0,0,24)):
        lat([(-20,3.1),(-16,3.6),(7,4.5),(10,5)],leather,9,k=4)
        for i in [-15,6,9]:lat([(i,4.85),(i+1,4.88)],brass,10)
        for i in range(6):
            x,z=U(-3,3),U(-2,2);h=U(18,27)
            rod((x,8,z),(x*1.6,h,z*1.5),.44,wood,5)
            for j in S:strip([(x,h-8,z),(x*1.5+j,h-5,z),(x*1.6,h,z)],.81,red,(1,0,1))
    for s in S:
        with mirror(s):
            for i in range(6):
                line([(3+i*.9,79,-4,.55),(8,72-i*.7,-8,.48),(13,73+i*.7,-5,.4)],bronze if i%2 else brass,4)
            for j in range(18):
                strip([(6,53,4),(9,42,6),(U(11,15),U(15,34),U(0,4))],1.35,pick([wine,'432f31','745045']),far=j%5==0)
    part('head',(0,80,1))
    egg((0,86,2),(6.5,8,7),coal,14,7,5)
    lat([(79,1.3,1,0,8),(83,4,2.6,0,7),(88,5.9,3.9,0,6),(92,5.7,3.3,0,5)],bone,16,.85,k=4)
    for s in S:
        with mirror(s):
            slab([(1,86.6),(4.7,87.9),(3.5,86),(1.6,85.6)],9.57,1.34,pitch)
            with b.far():egg((2.7,86.5,10.05),(1.88,.69,.91),pitch,4,2)
            tendon([(.16,87.04,9.6,.28),(2,87.67,9.79,.71),(4.37,88,8.64,.73),(5.2,87.9,7,.08)],bone,8)
            spike((2.3,85.8,9.94),(2.3,82.3,9.48),.43,bronze)
            rod((5,86,6),(6,80,6),.27,brass)
            egg((6,80,6),(.8,1.6,.8),brass)
    line([(0,88,9.4,.65),(0,84,11,1),(0,83.6,10,.34)],chalk,5)
    with b.at((0,91,2),(-8,0,7)):
        lat([(-1,9,8),(0,10,9),(1,9,8),(1.3,6,6),(10,7,7),(11,6,6)],coal,18,k=5)
        for i in [2,9]:lat([(i,6.98),(i+.74,7.2)],brass,12)
        egg((-6,5,3),(2,3.5,2),brass,8,4)
        tendon([(-4,4,4,1.6),(-12,13,1,2.6),(-16,14,-2,2.9),(-21,10,-8,0)],wine,8,3)
        for i in range(32):
            strip([(-5,3,3),(-10,12,2),(-16,16,-3),(U(-24,-17),U(7,17),U(-15,-6))],U(.4,1.4),pick([wine,red,bronze]),(1,-1,0),far=i%6==0)
    b=parts['arm_l'][0]
    for i in range(6):
        y=41+i*1.9
        pegs((16,y,7.3-i*.38),.74,brass)
    for j in range(7):
        with b.at((16,39,3)):
            rod((0,-.2,j-4),(0,-.2,j-3.2),1.66,leather if j%2 else wine,7)
    with b.at((16,39,3),(0,12,0)):
        for s in S:
            with b.at(k=(1,1,s)):
                line([(0,0,0,1.55),(0,-2,11,2.2),(0,1,24,1.6),(0,10,39,1.15),(0,13,48,1.6),(0,12,51,1.2)],bronze,8,4)
                line([(0,1,0,.6),(0,-.3,11,.71),(0,2.1,24,.55),(0,11,39,.4)],brass,5)
                for z,y in [(8,-1.5),(12,-2),(26,2),(45,12)]:
                    hoop((0,y,z),2.08,.51,brass,10,4,(90,0,0))
                egg((0,12,51),(2.52,2.52,3.9),brass,8,4,3)
                spike((0,12,53),(0,12,59),1.45,bronze,7)
                rod((0,13,49),(0,13,0),.164,rope,4)
                for j in range(9):
                    strip([(0,12,47),(2,6,48),(U(1,6),U(-9,3),U(41,52))],.67,pick([red,wine,rope]),(0,0,1))
    # repaired slide and old curtain hooks still on the stave
    with b.at((16,39,3),(0,12,0)):
        for i in range(5):
            z=14+3*i
            hoop((0,-3+i*.55,z),2.5,.47,brass,10,4,(90,0,0))
            line([(0,-5+i*.55,z,.33),(.3,-7,z,.39),(1,-7.3,z,.29),(1,-6.1,z,0)],bronze,4)
        for s in S:
            with b.at(k=(1,1,s)):
                for i in range(6):
                    rod((0,5.4+.42*i,31+i),(0,5.78+.42*i,31.87+i),1.62,wine if i%2 else rope,6)
    part('arrow',(-16,39,3))
    with b.at((-16,39,3)):
        rod((0,0,-29),(0,0,24),.52,wood,8,4)
        for t in (0,120,240):
            with b.at(r=(0,0,t)):
                strip([(0,0,-27),(0,1.3,-24),(0,0,-17)],.92,red,(0,1,0))
                spike((0,.91,23),(0,0,30),1.4,steel,5,3)


def skatefoot(s,f):
    z=37*f;x=24
    part('leg_'+('f' if f==1 else 'b')+lr(s),(s*x,54,z))
    with mirror(s),b.at((x,0,z)):
        tendon([(-6,57,0,8,8),(0,53,0,12,15),(6,39,-3,10,12),(9,31,2*f,7,8),(12,19,-9,4.6,5),(13,7,0,4.1,5)],deep,14,5,3)
        tendon([(2,48,8,6),(6,35,8,6.8),(10,25,4,3),(13,11,3,0)],blue,7)
        egg((13,9,0),(7.9,6,12),deep,12,7,3)
        with b.at((13,0,0),(0,90,0)):
            slab([(-21,1),(11,0),(22,4),(12,8),(-10,7)],5,4,bone,horn,True)
            slab([(-21,1),(-10,6),(-25,13),(-34,24)],5,3,sand,bone,True)
            slab([(-21,1),(11,0),(11,1),(-21,2)],5,4.15,silver)
            for j in range(4):
                spike((-6+j*6,6,6),(-12+j*6,2.6,7.7),1.85,horn,5)
            for j in range(3):pegs((j*9-10,4.6,7.22),1.1,horn)
        for j in range(3):
            tendon([(10+j*3,12,4,2),(10+j*3,8,10,2.6),(13+j*2,6,16,1.6),(17+j,5,19+j,0)],'455764',6)
        for j in range(5):
            line([(14+j,11,-9,1.9),(16+j,9,-2,1.9),(17+j,6,6,1.3),(17+j,6,12+j,0)],horn if j%2 else flax,6)
            line([(6,42-j*4,0,2),(13,39-j*4,-5,3),(18,34-j*4,-16,0)],pick([iron,deep,blue]),5)
@creature
def skate():
    for s in S:
        for f in S:skatefoot(s,f)
    part('body',(0,57,0))
    # One unbroken disc from tip to tip. Thick breast, rolled leading edge,
    # thin scalloped trailing edge and waves travelling down the fins.
    profile=A([(0,58,-2,72,28),(12,58,-2,71,26),(24,58,-1,69,21),(35,59,-2,66,15),(47,60,-5,59,9),(60,59,-14,52,6.5),(76,56,-33,41,4.6),(91,50,-55,31,3.4),(105,44,-81,19,2),(113,43,-103,.18,.21)])
    def wing(x,y,mid,l,h,t):
        z=sin(t);v=cos(t);f=abs(x)/113
        ripple=(sin(x*.144+z*2.1)+.47*sin(x*.31+z*5))*f
        fall=(1-z)*.5
        return A([x,y+v*h*(1+.25*z)+ripple*(3+5*fall**2)-6*fall**2+2.7*f*z,mid+l*z+4*ripple*fall**3])
    def disc(n,prof):
        R=A([[wing(*p,t) for t in angles(n)] for p in np.vstack((prof[:0:-1]*[-1,1,1,1,1],prof))])
        skin(R,'1c3043',soft=1)
        g=b.cur['s'][-1]
        x,y,z=g['p'].transpose(2,0,1)
        light=np.clip(-g['n'][...,1]*1.9,0,1)
        fleck=np.sin(.42*x+.19*z+.77*np.cos(.25*z))*np.cos(.45*z-.075*x)
        pale=np.exp(-((abs(x)-53)/34)**2)*(np.maximum(0,fleck)**2+.46*np.maximum(0,np.cos(.69*abs(x)+z*.17))**6)
        g['c'][...,:3]+=light[...,None]*[.119,.143,.146]+pale[...,None]*[.093,.14,.148]
    disc(42,curve(profile,4))
    with b.far():disc(12,profile[[0,2,4,6,8,9]])
    for s in S:
        with mirror(s):
            for j in range(6):
                z=40-7*j
                tendon([(3,34,z,0),(11,32,z+1,1.37),(21,36,z,1.7),(31,44,z-6,0)],'354451',7)
    for i in range(4):
        z=34-21*i
        tendon([(0,75-i*2,z,4,10),(0,84-i*2,z-10,3.3,9),(0,94-i*3,z-26,1.8,5),(0,98-i*3,z-36,0,0)],'1c2a3d',10,3)
    part('head',(0,57,55))
    tendon([(0,56,41,14,13),(0,57,57,31,20),(0,55,76,32,15),(0,51,96,20,9),(0,47,106,9,3)],'203547',20,6,4)
    tendon([(0,46,57,18,11),(0,42,75,22,8),(0,43,95,15,3)],'49575f',14,4,4)
    for s in S:
        with mirror(s):
            tendon([(18,54,65,7),(26,48,81,7),(34,43,103,5),(29,51,121,0)],deep,8,4)
            line([(23,46,75,2),(30,42,95,2.5),(29,51,121,0)],horn,6)
            with b.at((23,62,84),(-14,42,0)):
                egg(O,(7,3.2,2.4),pitch,9)
                with b.far():rod((0,0,-10),(0,.25,2.09),2.8,pitch,4,v=1.73)
                egg((0,.25,2.1),(2.03,.51,.68),'8ebec7',7,3,3,e=.67)
                tendon([(-10,1,-1,0),(-4,3,1,2.7),(5,4,1,2.2),(13,4,-3,0)],blue)
            for i in range(5):
                z=64-5*i
                line([(17,72,z,2),(28,67,z-3,3),(36,57,z-5,0)],blue)
            for j in range(4):
                x=8+j*3.55
                tendon([(x,69-j*.94,67,2.4),(x+6,68-j*1.2,60,3),(x+12,62-j*1.5,49,1.8),(x+14,55-j*1.7,39,0)],'455a69' if j==0 else deep,6)
            line([(3,54,102,1),(9,61,91,2),(16,68,76,3),(18,73,59,1)],blue,8)
            line([(17,51,81,4),(22,45,84,5),(25,33,92,3.1),(23,27,104,0)],horn,7,3)
            for j in range(4):
                x=9+j*3
                line([(x,52,95-j*2,1.2),(x+5,54,90-j*2,1.7),(x+7,57,84-j*2,0)],iron)
    for s in S:
        with mirror(s):
            line([(2,60,99,0),(5,67,86,1.1),(8,73,72,1.7),(11,76,64,1),(14,73,52,0)],'517584',6)
            for i in range(4):
                line([(4,53,102-i,1.4),(8,56,99-i,1.1),(13,57,95-i,0)],iron,5)
    part('tail',(0,53,-57))
    tendon([(0,54,-46,14),(0,55,-69,12),(4,51,-95,7),(14,53,-123,4),(17,62,-154,2.7),(11,78,-189,0)],deep,14,5,4)
    for i in range(10):
        z=-72-i*10;x=14*sin(i*.197)
        spike((x,55+i*.94,z),(x,66+i*1.36,z-16),3.6-i*.17,horn if i>6 else blue,6)
    for i in range(12):
        z=-73-i*7;x=16*sin(i*.15)
        for s in S:line([(x,54,z,3),(x+s*(10-i*.4),53,z-8,2.2),(x+s*(16-i*.7),49,z-23,0)],blue if i%2 else deep,5)
    line([(16,62,-152,3),(14,73,-175,4),(8,85,-208,0)],sand,6,3)
def bugleg(s,f):
    x=37;z=f*30
    part('leg_'+('f' if f>0 else 'b')+lr(s),(x*s,42,z))
    with mirror(s),b.at((x,0,z)):
        tendon([(-9,43,0,9),(4,39,0,11),(21,35,f*8,7),(36,45,f*16,6)],coal,10,4)
        egg((2,39,0),(14,13,13),iron,9,5)
        for i in range(5):
            line([(3,37+i*.9,4*f,2.2),(17,32+i*1.7,(11+i)*f,2),(31,42+i,(17+i)*f,1.1)],bronze if i%2 else '604031',5)
        tendon([(13,36,f*3,8),(17,36,f*4,9),(34,45,f*15,7),(43,50,f*20,0)],bronze,8,3)
        tendon([(34,46,f*15,6),(41,44,f*21,7),(48,25,f*31,5),(50,8,f*37,3)],'372729',8,4)
        tendon([(38,46,f*17,5),(42,44,f*21,9),(48,27,f*30,6),(53,19,f*36,0)],'54413a',8,3)
        for j in range(3):
            tendon([(40+j*2,45,17*f,2),(45+j*1.7,38,23*f,1.7),(48+j*1.5,28,30*f,1.22),(51,16,34*f,0)],'694e3f',6)
        for j in range(4):
            spike((45+j*1.6,41-j*7,(22+j*4)*f),(57+j,44-j*8,(28+j*4)*f),3,ochre if j==0 else bronze)
        for j in S:
            line([(50,10,37*f,3.8),(51+j*3,4,43*f,3),(50+j*6,0,51*f,0)],iron,6,3)
        for j in range(3):
            with b.at((39+j*2,43-j*5,(20+3*j)*f),(0,0,18)):
                lat([(-1,8.62-j*.75),(1,8.55-j*.75)],bronze if j else brass,8)
def tilepoint(a,t,r):
    return A([56*sin(a)*sin(t)*r,43+55*cos(a)*r,-9+73*sin(a)*cos(t)*r])
@creature
def scarab():
    global b
    for s in S:
        for f in S:bugleg(s,f)
    part('body',(0,43,0))
    egg((0,44,-7),(54,40,70),'49322a',18,10)
    shell=[[tilepoint(a,t,.945+.009*sin(3*t+a)) for t in angles(36)] for a in np.linspace(.025,1.87,18)]
    skin(shell[::-1],'514037',soft=1)
    for i in range(6):
        z=-53+i*16
        egg((0,32,z),(47-abs(z+10)*.28,21,17),coal if i%2 else '3a2c2b',10,4)
    with b.far():
        lat([(10,21,32,0,-8),(38,55,70,0,-8),(65,51,66,0,-8),(87,34,46,0,-8),(97,12,18,0,-8)],sand,14)
        shell=b.cur['s'][-1]
        shell['c'][...,:3]*=np.where(shell['p'][...,1:2]<43,.19,.98)
        for a in [.54,1.23]:
            for j in range(12):
                t=j*pi/6
                pts=[tilepoint(u,t+v,1.01) for u,v in [(a-.026,-.26),(a+.026,-.26),(a+.026,.26),(a-.026,.26)]]
                tris([[pts[0],pts[1],pts[2]],[pts[2],pts[3],pts[0]]],bronze)
    for i in range(7):
        egg((0,28,-51+14*i),(42-abs(i-3)*3,18-abs(i-3),17),'58413b' if i%2 else iron,11,5)
    # slipped voussoirs of an old glazed dome
    for j,num in enumerate([6,10,14,16]):
        for i in range(num):
            if (i,j) in [(2,3),(10,2),(7,3),(1,2),(2,2),(8,1),(13,3),(5,0),(5,2)]:continue
            a0=.15+j*.36;a1=a0+.345
            t=2*pi*(i+.5*(j%2))/num;d=pi/num-.012
            c=pick([sand,chalk,bone,'bda78b',clay if j==2 else rock])
            h=U(1.004,1.039)
            def panel(u,r):
                return [tilepoint(a,t+v,r) for a,v in [(a0+u,-d+u),((a0+a1)/2,-d+u),(a1-u,-d+u),(a1-u,0),(a1-u,d-u),((a0+a1)/2,d-u),(a0+u,d-u),(a0+u,0)]]
            skin([panel(0,.913),panel(0,h-.028),panel(.023,h),panel(.073,h+.006)],c,soft=.26)
            skin([panel(.026,h+.004),panel(.056,h+.014)],brass if j==2 else sand,cap=False,soft=.88)
            if (i+j)%3==0:
                edgepts=[tilepoint(a0+f,t+g*d,h+.016) for f,g in [(.045,.5),(.13,-.21),(.18,.06),(.31,-.69)]]
                strip(edgepts,.74,bronze,(cos(t),0,-sin(t)))
            if j==1:
                u=(cos(t),0,-sin(t))
                strip([tilepoint(a0+f,t,h+.018) for f in (.05,.17,.29)],[.01,4,.01],clay,u)
            if j==2:
                strip([tilepoint(a,t,h+.008) for a in np.linspace(a0+.025,a1-.025,4)],2.9,lake,(cos(t),0,-sin(t)))
            if j==3:
                with b.far():skin([panel(0,.84)[::2],panel(0,h)[::2]],sand)
                pegs(tilepoint(a0+.18,t,h),1.9,brass)
    egg((0,97,-9),(13,3,15),brass,12,4,4)
    hoop((0,98,-9),9,1.6,lake,16,5,ratio=1.26)
    for s in S:
        with mirror(s):
            line([(5,97,-8,3),(20,95,-13,3),(41,84,-15,3),(53,64,-17,2.5),(57,43,-19,2)],bronze,7)
    part('head',(0,45,47))
    tendon([(0,46,36,28,23),(0,46,60,36,24),(0,44,77,29,19),(0,42,90,17,10)],'2f2829',18,6,4)
    for s in S:
        with mirror(s):
            tendon([(15,40,71,10),(27,33,86,8),(27,34,103,6),(13,38,114,0)],bronze,8,4)
            for i in range(3):spike((26,35,90+i*6),(15,36,94+i*5),3.3,horn)
            egg((26,47,75),(8,6.4,9),pitch,9,5)
            for i in range(3):egg((26+i,48,83-i*.83),(.94,1.16,1),'de973c',5,2,3 if i==2 else 0,e=.9)
            tendon([(16,62,64,7),(24,57,74,6),(31,54,78,3),(40,52,83,0)],sand,9,3)
            line([(31,45,64,2),(44,50,75,1.7),(51,64,85,1.2),(54,69,98,.83)],bronze,6)
            egg((54,69,98),(2,3,6),iron)
            line([(4,60,95,7),(13,70,103,5),(17,87,102,0)],bronze,7,3)
    b=parts['body'][0]
    for i in range(6):
        z=-46+i*15
        line([(-41,30,z,1.2),(-29,21,z+5,2.8),(0,10.4,z+8,3),(29,21,z+5,2.8),(41,30,z,1.2)],bronze if i%2 else '54403a',6)
    for j in range(16):
        t=2*pi*j/16
        if j in [2,7]:continue
        line([(*tilepoint(1.576,p,1),2.4) for p in np.linspace(t-.18,t+.18,4)],bronze if j%3==0 else clay,6)
        line([(*tilepoint(1.54,p,1.02),1.15) for p in np.linspace(t-.18,t+.18,4)],brass,5)
    b=parts['head'][0]
    line([(0,45,72,16),(0,55,89,14),(0,66,100,8),(0,78,100,4)],'544039',9,4)
    for s in S:
        with mirror(s):
            for i in range(6):
                line([(3,45,79,2),(8+i,39-i,91,2),(15+i*2,32-i*1.7,103,0)],iron if i%2 else bronze,5)
            for j in range(6):
                spike((43+j*1.8,50+j*2.5,75+j*4),(54+j*1.3,53+j*3.1,81+j*4),1.7,bronze)
            line([(7,49,85,2),(8,57,95,2.4),(7,66,100,1.5),(14,78,102,0)],brass,7)
    for j in range(7):
        line([(-11,46+j*2,86+j*2,1.27),(0,46+j*2,90+j*2,1.6),(11,46+j*2,86+j*2,1.3)],bronze if j%2 else '684634',6)
    part('tail',(0,46,-56))
    tendon([(0,45,-46,21,21),(0,42,-69,26,20),(0,40,-82,16,13),(0,43,-94,0,0)],coal,14,5,3)
    for i in range(4):
        egg((0,53-i*3,-67-i*5),(26-i*4,7,8),bronze if i%2 else clay,9,4)


def shale(p,r,c,k=0,n=9,tilt=O,sq=.68):
    x,y,z=r
    with b.at(p,tilt):
        lat([(-y,x*.7,z*.7),(-y*.62,x,z),(y*.48,x*.91,z*.98,x*.07,0),(y,x*.72,z*.68,x*.06,-z*.09)],c,n,sq,.29,k,phase=.2)
        # Fractures follow a common bedding plane but vary along its length.
        piece=b.k['s'][-1]
        q=piece['p'];u,v,w=q.transpose(2,0,1)
        wave=np.sin(.42*u+.24*w)+.48*np.cos(.62*w-.29*v)
        q[...,1]+=wave*min(.17*y,.85)
        q[...,0]+=.063*x*np.sin(.45*w+.24*v)
        q[...,2]+=.084*z*np.sin(.32*u-.13*v)
        F=norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]))
        piece['n']=norm(.51*piece['n']+.49*F[:,None])
def giantleg(s,x,pal):
    c,d,f=pal
    part('leg_'+lr(s),(s*x,33,0))
    with mirror(s):
        def calf(y,u,v,t):
            radial=.54*cos(t*3+.18*y)+.32*sin(t*5-y*.16)
            return A([u*radial,.36*sin(2*t+y*.34),v*radial+max(0,v)**5*1.25])
        sculpt([(4,8,8,x+4,2),(9,7.23,8,x+3,1),(13,7,7.9,x+3,-1),(17,8.4,9,x+3,0),(21,8.9,9.4,x+2,2),(24,9,8.9,x+1,2),(29,10.3,10.3,x+1,1),(34,11,11,x,0),(39,8.1,8.4,x,0),(41,4,5,x,0)],d,16,calf,5)
        sculpt([(0,8.7,12,x+4,3),(1.5,9.52,13.3,x+4,3),(4,9.91,13.1,x+4,3),(7,9.2,11.47,x+4,2.7),(10,7.54,8,x+3,.4),(13,6,7,x+3,.1)],c,14,k=4,sq=.77)
        for i in range(5):
            w=2.45-.19*i;u=x-3.3+i*3.7;z=21-i*.93
            line([(u,5,10,w,w*1.32),(u,4,14,w*1.06,w*1.24),(u,3.2,z-2,w,w*1.14),(u,2.83,z,w*.95,w*.92),(u,2.67,z+1,w*.56,w*.54)],c,7)
            egg((u,4.65-i*.18,z-.62),(w*.69,.53,1.39),f,6,3)
        for i in (-1,1):
            line([(x+3+i*4,19,6,1),(x+3+i*3,12,6.7,1.3),(x+3+i*4,8,9,1.2),(x+3+i*5,5.6,15,0)],d,6)
def bank(p,r,c,tilt=O,k=0):
    # Snow cornices curl up on the lee side and undercut on the windward.
    with b.at(p,tilt,r):
        def wind(y,u,v,t):
            return A([.13*y*y+.05*sin(t*3+y),.13*sin(t*2+y*.42)+.18*u+.06*v,.07*cos(3*t+1.2*y)])
        sculpt([(-1,.28,.31,-.12,0),(-.75,.71,.79,-.08,0),(-.34,.92,.94,-.06,0),(.18,1,1,.01,0),(.47,.99,.97,.09,.02),(.62,.84,.86,.14,.03),(.86,.58,.65,.2,.01),(1,.16,.2,.34,0)],c,14,wind,k)
def sled(s):
    part('arm_'+lr(s),(39*s,67,0))
    with mirror(s),b.at((39,67,0)):
        shale((0,0,0),(13,11,14),slate,4)
        line([(0,4,0,9),(3,-14,0,9),(6,-34,1,6),(6,-46,3,7)],bark,8,4)
        for j in S:
            line([(j*7,4,0,3,5),(j*7+3,-17,0,3,5),(j*7+6,-43,1,3,5),(j*7+7,-52,6,3,4),(j*7+7,-54,15,2.6,3),(j*7+7,-51,20,2,2)],oak if j<0 else wood,7,4,sq=.42)
            for i in range(3):
                x=j*7+5+i*.62
                strip([(x,-21,5.3),(x+2,-35,5.9),(x+2,-44,6.4)],.38,leather)
            spike((j*7+7,-51,20),(j*7+6,-45,22),2.5,bone)
        for i in range(5):
            y=-10-i*8;x=3+i
            block((x,y,5),(23,3.9,4),pick([oak,wood,bark]),.72,(0,0,U(-5,6)))
            if i in (1,4):
                with b.far():block((x,y,5),(23,4,4),wood)
            for j in S:pegs((x+8*j,y,7.2),1.2,iron)
        for i in range(3):
            line([(-6+i,-15,8,.66),(5+i,-22,8,.64),(16+i,-36,8,.58)],rope,5)
            line([(15+i,-15,8,.72),(7+i,-23,8.2,.64),(-3+i,-37,8,.57)],rope,5)
        for i in [-14,-16,-35,-38]:
            with b.at((4 if i>-20 else 6,i,0),(7,0,U(-9,9))):lat([(-.9,12.6,8.2),(.9,12.6,8.2)],rope,10,.49)
        hand((5,-48,0),1.93,slate,s<0,3)
        bank((1,7,-1),(18,17,20),snow,(10,-4,-8),5)
        tendon([(-13,8,4,1),(-8,10,13,3),(4,9,18,4.3),(14,7,12,3.1),(20,9,-1,0)],firn,9)
        for j in range(13):
            x=U(-10,15)
            icepick((x,9,12),(x+4,U(-19,2),16),U(1.1,2.92))
@creature
def drift():
    for s in S:
        giantleg(s,12,(slate,'434650',rock))
        with mirror(s):
            bank((14,23,-1),(12,14,12),firn,(5,2,-11),4)
            shale((13,16,7),(10,4,7),slate,0,7,(0,14,-7))
        sled(s)
    part('body',(0,34,0))
    def scour(y,u,v,t):
        wave=sin(t*2+.12*y)*2.1+sin(t*3-.05*y)*1.5
        lip=2.3*sin(.42*y-.18*u*10+v)
        return A([u*(wave+lip),u*4+wave,v*(lip+wave)])
    sculpt([(23,12,13,0,0),(29,21,17,0,0),(38,23,18,0,1),(49,26,20,-1,1),(60,34,21,0,-2),(68,41,23,0,-2),(76,39,25,0,-4),(85,34,24,1,-5),(92,24,20,3,-6),(96,12,12,5,-6),(98,5,6,9,-7)],firn,28,scour,8,3)
    for i,(x,y,z,w,h) in enumerate([(-11,36,11,14,7),(9,40,12,10,6),(-4,47,17,15,6),(-22,53,9,10,5),(16,52,10,12,5),(-8,57,15,19,6),(7,65,13,23,6),(19,58,13,9,3)]):
        shale((x,y,z),(w,h,10),[slate,'373e48','696970',iron][i%4],4 if i==3 else 0,8,(U(-9,9),-x*.6,U(-9,17)))
        for j in range(2):
            shale((x+U(-w*.7,w*.7),y+h*.7,z+7),(U(1,4),U(1,2.5),2),pick([slate,steel,rock]),0,5,(17,3,U(-16,18)))
    # Sweeping drifts over the cairn, narrow shadow under each lip.
    for j,(h,w,angle) in enumerate([(48,24,21),(66,36,-8),(83,44,3)]):
        with b.at((0,h,-6),(U(-8,9),5,angle)):
            tendon([(-31,0,-5,1,1),(-24,-2,-10,8,12),(-11,-5,-15,13,13),(9,-6,-18,11,11),(w*.8,-3,-18,5,9),(w+5,5,-21,0,0)],snow if j!=1 else firn,12,4,2)
    for j,(h,tilt) in enumerate([(41,-12),(54,14),(70,3)]):
        with b.at((0,h,0),(0,0,tilt)):
            tendon([(-31,-6,5,0,0),(-18,-7,15,1.8,3),(-6,-6,20,2.6,3),(12,0,19,4.7,5),(25,8,12,6,10),(35,11,2,0,0)],snow if j!=1 else firn,10,4 if j==1 else 0,2)
    tendon([(-33,81,-11,1,2),(-24,89,-7,7,17),(-8,92,-8,9,22),(14,90,-7,7,19),(31,93,-13,5,12),(54,104,-23,0,0)],snow,14,5,3)
    for j in range(22):
        x=-23+j*1.8
        icepick((x,65+x*.24,22-abs(x)*.14),(x+4,62+x*.24-U(4,19),26-abs(x)*.14),U(.68,1.9))
    part('head',(0,73,16))
    for i in range(4):
        shale((i-3,69+i*5,22-i),(14-1.4*i,4.3,12),[iron,slate,coal,slate][i],4,8,(5,-8,U(-8,10)))
    bank((0,85,22),(20,9,14),snow,(2,-4,-6),5)
    tendon([(-17,83,24,0),(-7,85,33,1.9),(3,84,35,1.65),(15,85,29,1),(22,89,22,0)],firn,7)
    for j in range(9):
        x=-13+j*1.24
        icepick((x,82,32),(x+2,U(68,78),35),U(.38,1.09))
    for s in S:
        with mirror(s):
            egg((5,78,32),(2.94,.57,.83),'95cbd7',7,3,3,e=.78)
            for i in range(9):icepick((U(1,12),74,30),(U(3,13),U(54,69),33),U(.61,1.57))
def pillar(p,w,h,d,c,k=False):
    x,y,z=p
    block(p,(w,h,d),c,min(1.6,h*.21),k=k)
    for s in S:
        block((x,y+s*h*.41,z),(w+2,h*.15,d+2),sand,.7,k=k)
        block((x,y+s*h*.28,z),(w+1,h*.06,d+1),bronze,.25)
    for i in range(5):
        u=x+U(-w*.46,w*.46)
        crack((u,y+h*.33,z+d*.5+.07),(u+U(-3,3),y-h*U(0,.41),z+d*.5+.14),.35,leather)
def marblearm(s):
    part('arm_'+lr(s),(s*35,69,0))
    with mirror(s):
        def muscle(y,u,v,t):
            bump=lambda a,h,s,w:np.exp(-((y-h)/w)**2-((t-a)/s)**2)
            r=1.73*sin(t*3+y*.12)+.54*cos(t*5-y*.37)
            r*=.65
            return A([u*r+1.36*bump(1.3,67,1,9),.54*sin(t*2+y*.21),v*r+max(v,0)**2*3*np.exp(-((y-57)/8)**2)])
        sculpt([(20,5.8,6,41,6),(25,6.6,7,41,5),(33,8,9,41,2),(39,10.6,10,40,0),(44,10,9,40,-1),(49,7.9,8,39,-2),(53,8.2,9,39,-1),(60,10,10.7,38,0),(65,11.9,12,37,0),(70,13,13,35,0),(76,10,10.8,34,0),(80,5,6,33,0),(81,2.5,3,32,0)],sand,14,muscle,6,2)
        for j in range(3):
            tendon([(34+j*3,48,3,.52),(36+j*3,40,8,1.65),(39+j*2,32,10,1.34),(40+j,22,11,.16)],sand,7)
        # A fragment of the carved mantle remains on only one shoulder.
        if s==1:
            path=curve([(-12,58),(-14,69),(-11,76),(-5,81),(1,82),(9,79),(13,73),(13,65)],2)
            def folds(u,i):
                z,h=path[i];t=i/(len(path)-1)
                f=1.36*sin(8*pi*u+3*t)+.57*cos(15*pi*u+t)
                x=23+u*21+5*t-4*sin(t*pi)
                dy=(2.76+f-6*(u-.5)**2)
                return A([x,h+sin(t*pi)*dy+t**6*(9*u+2.8*sin(u*13)),z-cos(t*pi)*dy-5*u*u])
            R=[]
            for i in range(len(path)):
                row=A([folds(u,i) for u in np.linspace(0,1,24)])
                R.append(np.vstack([row[::-1],row[::4]*[1,.94,.74]]))
            skin(R,'bba991',soft=.96)
            with b.far():
                for x in (26,36):
                    line([(x,65,-12,3),(x,81,0,4),(x+3,76,11,3),(x+6,68,12,1)],sand,3)
        else:
            crack((36,74,11.6),(41,65,13.4),.5,rock)
        with b.at((41,31,3),(-11,7,-5)):
            lat([(-5,9.4),(-4,10),(-3,9.41),(3,9.66),(4,10.1),(5,9.92)],rock,16,k=4)
            for j in range(6):
                with b.at(r=(0,60*j,0)):slab([(-2,-3),(1,-3),(2,3),(-1,3)],9.61,1.27,sand)
        hand((41,21,6),1.99,sand,s==-1)

@creature
def plinth():
    for s in S:
        giantleg(s,11,(sand,rock,sand))
        with mirror(s):
            shale((14,6,-4),(11,5.4,11),rock,4,8,(3,10,5))
        marblearm(s)
    part('body',(0,34,0))
    def relief(y,u,v,t):
        # Paired pectorals, depression along sternum, costal arch, obliques, scapula.
        x=abs(u);h=y+u*1.23
        g=lambda a,w:np.exp(-(a/w)**2)
        chest=5.1*g(x-.43,.4)*g(h-65-2*x,7.4)-2.35*g(x,.073)*g(y-62,14)
        rib=-1.73*g(h-58+2*x,1.5)*g(x-.42,.43)
        belly=(2.3+.94*cos((h-46)*1.1))*g(x-.25,.23)*g(y-50,9)
        flank=2.1*g(x-.78,.17)*g(h-53,10)
        back=3.56*g(x-.54,.32)*g(h-67,11)-1.71*g(x,.09)*g(y-60,16)
        return A([u*flank,-1.7*abs(u)+.54*sin(t*2),v*(chest+rib+belly+flank if v>0 else back)])
    sculpt([(24,13,12,0,0),(31,21,16,0,0),(40,19,14,0,0),(47,18,15,0,0),(55,21,16,0,0),(61,25,18,0,-1),(68,31,19,0,-1),(73,33,17,0,-2),(77,26,14,0,-2),(80,15,12,0,1),(84,9,8,0,7)],sand,40,relief,9,3,sq=.91)
    for s in S:
        with mirror(s):
            tendon([(2,72,17,0),(10,74,16,1.28),(20,74,12,1.73),(30,71,7,0)],sand,8,3)
            tendon([(7,82,12,1.4),(5,76,14,1.7),(2,71,17,0)],sand,7)
            with b.at((0,0,0),(0,0,-5)):
                for j in range(4):
                    x=4+j*3.74
                    h=17+j*2 if s>0 else 25+j*1.43
                    line([(x,36,16,2.2),(x+1,32,17,3.1),(x+4,28,16,3.15),(x+6,h,14,2.3),(x+5,h-U(1,4),13,1.74)],sand if j%2 else 'b7a58b',8,3 if j==1 else 0)
    with b.at((0,37,1),(3,-6,-4)):pillar(O,47,12,36,'806951',True)
    with b.at((0,73,-18),(-9,0,9)):
        for i in range(12):
            if not 3<=i<=8:continue
            with b.at(r=(0,0,i*26-104)):
                slab([(-6,25),(6,25),(8,34),(-8,34)],0,12,rock if i%3 else sand,sand,True)
                slab([(-8,33),(8,33),(8.6,36),(-8.6,36)],0,14,sand)
    with b.at((0,73,-18),(-9,0,9)):
        for j in range(6):
            with b.at(r=(0,0,(j+3)*26-104)):
                block((0,28,6.2),(10,1.8,1),bronze,.42)
                crack((-5,33,6.2),(1,25,6.2),.42,bark)
        with b.at(r=(0,0,-39)):
            for i in range(4):
                line([(3,27+i*2,0,2.1),(-2,27+i*2,0,1.5),(-7+i,27+i*2,1,0)],rock,5)
    for s in S:
        with mirror(s):
            line([(16,45,-9,.1),(20,62,-14,2.5),(16,73,-16,3),(10,79,-14,1)],rock,8)
    # Spalled edge, mortar scars and runnels breaking the plinth moulding.
    with b.at((0,37,1),(3,-6,-4)):
        for i in range(8):
            x=U(-22,21);w=U(.43,2.42);y=pick([-5.25,5.28])
            slab([(x-w,y+.61),(x+w,y+.78),(x+w*.35,y-1.13),(x-w,y-.6)],19,.83,rock)
    for a in (1,-1):
        with mirror(a):
            line([(2,69,17,.19),(9,71,18.6,.47),(12,69,20.34,.21),(17,69,19.73,0)],rock,5)
    part('head',(0,77,10))
    def visage(y,u,v,t):
        return A([0,.54*u,v*max(0,v)*(1.55*np.exp(-((y-80)/2)**2)-1.24*np.exp(-((y-84)/2)**2))])
    sculpt([(71,4,5,0,17),(73,6,7,0,17),(77,8.3,8.7,0,15),(81,10.3,9,0,14),(85,11,10,0,13),(91,11.5,11,0,12),(97,10,10,0,11),(100,5,6,0,11)],sand,20,visage,7,2)
    for s in S:
        with mirror(s):
            with b.far():
                line([(.35,85,23,1),(4,86,23.5,1.63),(9,86,18,1.22)],sand,4)
            with b.at((4.58,83.7+s*.26,21.36),(0,19,s*4)):
                egg(O,(3.35,1.7,1.09),'625446',10,5,4)
                egg((0,0,.91),(1.35,.41,.43),'edbe70',8,4,3,e=.55)
                tendon([(-4,1,0,.41),(-2,1.45,.95,1.41),(1,2.05,1,1.57),(4,1.8,-.8,.97),(6,.6,-3,.1)],sand,8)
                tendon([(-3,-.1,0,.37),(0,-1.35,.42,.84),(3,-1.16,-.24,.74),(4,0,-.9,.21)],sand,6)
            for j in range(4):
                tendon([(6,96,18-j*4,3.6),(10,91,20-j*4,3.13),(12,84,17-j*4,2.14),(11,79-j,14-j*4,.4)],'ac987d',6,3 if j==2 else 0)
    with b.far():
        line([(0,86,21,1),(0,81,25,2),(0,78,24,1)],sand,4)
        line([(-4,76,22,1),(0,76,24,1),(4,76,22,1)],rock,4)
    tendon([(0,89,21,1),(0,84,22.7,1.44),(0,80,25.6,1.82),(0,79.4,24.7,1.58)],sand,9)
    for h,d,c in [(76.53,.83,rock),(77.14,1.36,sand),(75.88,1.19,sand)]:
        line([(-4,h-.46,22.3,.11),(-2,h+.16,23.86,d*.63),(0,h-.05,24.15,d*.56),(2,h+.09,23.86,d*.6),(4,h-.61,22.34,.1)],c,7)
    crack((-4,92,22.8),(-7,86,22.13),.39,bronze)
    crack((-7,86,22.15),(-4,79,24.39),.24,rock)
    for j in range(9):
        with b.at((0,0,12),(0,j*40,0)):
            tendon([(-1,91,11,1.5),(2,94,11,3.1),(2,98,8,3.6),(-2,99,5,2.3),(-3,97,6,.1)],'ae987c',6,3 if j%3==0 else 0)


def cane(rows,k=0,num=5,c=None):
    c=c or pick([oak,bark,bog,'573d32'])
    line(rows,c,6,k,soft=.94)
    # Young whips wind round last winter's canes. A hooked spur grows from each fork.
    rng=random.Random(len(b.k.get('s',[]))+int(rows[0][1]*41))
    for j in range(5):
        i=rng.randrange(len(rows)-1)
        p,q=A(rows[i][:3]),A(rows[i+1][:3])
        u,v,d=kit.frame(q-p);a=rng.random()*6.28
        r=u*cos(a)+v*sin(a);l=v*cos(a)-u*sin(a)
        start=p*.78+q*.22
        m=(p+q)/2+r*(rows[i][3]+rng.uniform(1,3))
        end=m+d*rng.uniform(3,10)+r*rng.uniform(2,8)+l*rng.uniform(-4,4)
        line([(*start,.68),(*m,.51),(*(m*.48+end*.52+l),.34),(*end,0)],rng.choice([bark,oak,green,'503d31']),3)
        spike(m,m+r*2.7-d*2.4,.67,rng.choice([horn,oak,bark]),3)
    for j in range(num):
        i=random.randrange(len(rows)-1)
        p,q=rows[i:i+2];t=U(.14,.91);d=norm(A(q[:3])-p[:3])
        w=(1-t)*p[3]+t*q[3];a=U(0,2*pi);v=kit.frame(d)[0]*cos(a)+kit.frame(d)[1]*sin(a)
        h=U(2.2,5.4);P=A(p[:3])*(1-t)+A(q[:3])*t+v*w*.65
        line([(*P,w*.52),(*(P+v*h*.52),w*.36),(*(P+v*h-d*h*.8),0)],pick([horn,oak,bark]),4)
def caught():
    line([(-22,50,0,2.1),(-27,49,5,1.8),(-28,45,6,1.2),(-29,42,8,1),(-33,45,8,0)],oak,7,3)
    hoop((-28,46,6),2.2,.69,bronze,12,5,(0,0,90))
    with b.at((-32,31,6),(0,-8,-17)):
        lat([(-11,8),(-9,8.5),(-8,8.5)],bronze,14,k=5)
        for i in range(12):
            with b.at(r=(0,i*30,0)):
                line([(0,-9,8,.38),(0,4,8,.38),(0,9,6,.38),(0,12,1,.38)],brass if i%3 else bronze,4,3 if i%3==0 else 0)
        for i in [-6,4,7]:hoop((0,i,0),8 if i<7 else 7.2,.52,bronze)
        hoop((0,14,0),2.4,.6,brass,12,4,(90,0,0))
        cane([(0,-9,0,1.5),(1,-4,3,1),(-3,1,4,.72),(-6,5,5,0)],0,4)
@creature
def bramble():
    for s in S:
        part('leg_'+lr(s),(7*s,41,0))
        with mirror(s):
            cane([(6,46,0,4),(7,38,0,5),(9,24,4,3.8),(10,14,-2,3),(11,4,0,3)],5,10)
            for i in range(4):
                z=U(-3,3)
                line([(5+i,42,z,1.9),(11,29,3+z,1.74),(7+i,15,z,1.2),(10+i,4,2,1),(8+i,0,13,0)],pick([oak,bark,green]),5,3 if i==0 else 0)
            for j in range(11):
                a=2*pi*j/11
                line([(8+3*sin(a),38,4*cos(a),.8),(9+5*sin(a+1),25,4+4*cos(a+1),.7),(10+4*sin(a+2),14,-2+5*cos(a+2),.47),(11+8*sin(a+3),7+j%5,7*cos(a+3),0)],(green,oak,bark)[j%3],4)
                spike((9+4*sin(a+1),25,4+4*cos(a+1)),(10+8*sin(a+1),29,5+9*cos(a+1)),.74,oak,4)
            if s<0:
                boot((11,0,0),1.15,leather)
                lat([(8,5,5,11,0),(16,5.5,5.6,11,0),(17,6,6,11,0)],oak,9,k=4)
                fringe((11,16,0),5.3,5,7,[leather,oak],16,1)
            else:
                for i in range(6):
                    line([(10,9,1,1.6),(8+i,2,1,1.5),(4+i*3,1,U(7,16),.66),(4+i*3,0,16,0)],bark,5,3 if i%2 else 0)
        part('arm_'+lr(s),(s*17,70,0))
        with mirror(s):
            cane([(14,71,0,4),(18,68,0,5.3),(23,55,-3,3.8),(21,49,1,4),(25,34,5,3)],5,14)
            for i in range(4):
                z=U(-5,4)
                line([(18,71,z,2),(21+i,60,z,2),(18+i,52,z,1.4),(24+i,34,z+3,1)],pick([oak,bark,green]),5,3 if i==1 else 0)
            for i in range(5):
                z=(i-2)*1.76
                cane([(24,38,4,1.9),(27,32,5+z,1.3),(28,25,6+z*1.5,1.1),(24,U(15,24),9+z*1.6,0)],3 if i%2==1 else 0,2)
            if s>0:
                cane([(22,45,1,3),(29,46,6,3),(34,53,12,2),(33,57,21,1.4),(29,58,29,0)],4,9)
                cane([(25,41,5,1.6),(32,46,10,1.7),(37,53,14,0)],3,5)
            else:cane([(20,52,1,2),(28,50,5,1.6),(39,47,6,0)],3,4)
        if s<0:caught()
    part('body',(0,42,0))
    egg((0,43,0),(11,7,8),bog,9,4,4)
    line([(0,39,0,7),(-3,54,-3,5),(2,64,-4,7),(0,71,-2,7),(0,80,4,4)],bog,8,4)
    for s in S:
        with mirror(s):
            cane([(0,42,0,4),(8,49,1,3),(11,61,0,4),(17,70,0,6),(24,77,-5,2.4),(32,82,-14,0)],5,9)
            for i in range(5):
                y=51+i*4;w=10+i*1.54
                cane([(0,y,-6,2.2),(w-4,y+3,-6,2),(w,y,1,2),(w-3,y-4,7,1.4),(-2,y-7,7,0)],3 if i%2==0 else 0,3)
            for i in range(4):
                x=U(14,26);h=U(72,96) if s>0 else U(72,84)
                cane([(12,68,-1,2.6),(x,76,-4,2),(x+4,h,-12,1),(x+9,h+3,-17,0)],3 if i%2 else 0,6)
            fringe((12,69,-3),7,8,21,[moss,bark,green,oak],23,4,width=1.23)
    for s in S:
        with mirror(s):
            for i in range(4):
                x=U(9,14)
                cane([(3,48,-4,1.2),(x,61,-6,2),(x+4,69,-6,1.7),(x+9,U(72,84),-9,0)],0,6)
            for j in range(7):
                line([(0,46,-4,1.6),(j+1,58,-8,1.6),(j+5,65,-9,1),(16,69,-6,0)],pick([green,oak,bark]),4)
    # torn herald's pennon, dragged through the thicket
    for i in range(29):
        x=U(-16,-5)
        strip([(x,68,0),(x-2,60,6),(x-1,50,9),(x-5,U(30,52),8)],U(.5,1.38),pick([wine,leather,'71402f']),far=i%7==0)
    part('head',(0,76,3))
    egg((0,81,4),(8,9,8),bog,9,5,4)
    with b.at((0,84,5),(12,-11,-14)):
        lat([(-1,10),(0,14),(1,14),(2,9.8),(7,8.2),(10,5),(12,0)],iron,22,k=6,soft=.98)
        lat([(1,10),(3,10)],rust,14)
        for t in angles(12):pegs((10*sin(t),2,10*cos(t)),.56,brass)
        for s in S:
            with mirror(s):
                slab([(5,0),(9,0),(8,-9),(5,-12)],6,2.6,iron,rust)
        spike((0,11,0),(0,16,0),2.2,bronze)
    for s in S:
        with mirror(s):
            with b.far():rod((3,80,6),(3,80,10.92),1.6,bog,4,v=1.22)
            egg((3,79.6,12.32),(1.29,.34,.53),'dc9146',6,3,3,e=1.1)
            for j in range(3):
                cane([(5,79,6,1.4),(7,74,10,1.4),(j*3,65,14,0)],0,2)
    for s in S:
        with mirror(s):
            tendon([(.2,81,10,.51),(3,81,12.06,.86),(6,81,10,.82),(8,80,6,.1)],bark,6)
            egg((3,79.6,11.64),(2.11,1.24,.76),pitch,9,5)
    for t in angles(10):
        line([(4*sin(t),81,4+5*cos(t),2.2),(8*sin(t),77,4+8*cos(t),1.5),(10*sin(t),68,4+11*cos(t),0)],bark,5)
    cane([(4,84,4,3),(9,93,1,2.4),(16,96,-1,1.7),(18,104,1,0)],4,5)
def fern(p,ang,size):
    with b.at(p,(U(-18,16),ang,0),size):
        line([(0,0,0,.61),(0,9,3,.55),(0,14,10,.53),(0,16,19,.42),(0,13,26,0)],sage,4,0)
        for i in range(8):
            z=2+2.75*i;h=7+8.6*sin(z*.096);w=5.6*sin((i+2)*.31)
            for s in S:
                strip([(0,h,z),(s*w*.72,h+1,z+2),(s*w,h-.4,z+5)], [.7,1.63,.06],pick([green,moss,sage]),(0,0,1),far=False)
def bell():
    with b.at((-10,83,-12),(-14,12,22)):
        lat([(-6,15),(-4,16),(-2,15),(0,13),(8,10),(15,9),(18,6),(19,3)],'627463',16,k=6)
        for y,r in [(0,13),(13,9.5),(16,9)]:
            hoop((0,y,0),r,.77,bronze if y==13 else brass,16,5)
        hoop((0,21,0),4,1.63,bronze,14,6,(90,0,0),k=3)
        for a in angles(5):
            with b.at(r=(0,a*180/pi,0)):
                slab([(-1.4,10),(0,13),(1.4,10),(0,5)],10.4,1.4,bronze)
@creature
def bogback():
    def mire(y,u,v,t):
        a=sin(3*t+.09*y)+.38*cos(7*t+.21*y)
        a+=.75*sin(.71*y+2*u+v)*np.exp(-((y-43)/11)**2)
        return A([a*u,a*.79,a*v])
    def lichen(p,rx,rz,h,count):
        x,y,z=p
        for i in range(count):
            a=U(0,6.28);l=U(.28,1.24)*h;w=U(.48,2.2)
            u,v=sin(a),cos(a)
            strip([(x+u*rx*scale+2*sin(a*5+t*6)*t,y-t*l,z+v*rz*scale+3*t*t)
                   for t,scale in [(0,.86),(.28,1.025),(.64,1.07),(1,1.08)]],
                   [w*.77,w,w*.59,.05],pick([bog,green,moss,'566143','3c4636']), (v,.17,-u),far=i%10==0)
    for s in S:
        giantleg(s,13,(bog,bark,oak))
        with mirror(s):
            fringe((15,24,2),11,12,20,[bog,green,moss,bark],17,-1,1.14,width=2.3)
        part('arm_'+lr(s),(s*36,63,0))
        with mirror(s):
            sculpt([(20,7,7,47,8),(29,9,10,46,5),(38,12,12,45,0),(45,10.8,10.3,44,-2),(51,10,11,42,-4),(59,13,13,39,-2),(64,16,16,36,0),(70,14,14,33,0),(74,8,9,31,0)],'453e34',16,mire,5)
            for i in range(9):
                a=i*2*pi/9;x=cos(a);z=sin(a)
                line([(36+10*x,66,9*z,2.6),(41+10*x,50,11*z-3,2.4),(47+11*x,37,10*z,1.8),(46+7*x,19,9*z+8,.38)],pick([bark,oak,bog,green]),6,3 if i%3==0 else 0)
            hand((47,19,9),2.11,bark,False)
            egg((38,65,0),(18,14,20),green,16,8,5)
            lichen((38,69,0),17,20,37,49)
            for j in range(2):
                fern((36+6*j,72,0),69+j*43,U(.6,1))
    part('body',(0,34,0))
    sculpt([(21,12,13,0,1),(25,22,21,0,3),(32,29,26,-2,4),(38,31,27,-2,3),(47,30,25,-1,1),(55,33,27,0,-2),(61,39,30,0,-5),(68,41,31,1,-7),(73,39,28,1,-8),(76,32,22,0,-11)],'443e35',26,lambda *a:mire(*a)*1.9,8,2)
    for s in S:
        with mirror(s):
            for i in range(5):
                line([(30,62,-11,2),(29,56-i*3,9,2.3),(21,52-i*4,20,1.65),(9,46-i*4,27,1),(2,44-i*4,28,0)],pick([green,bark,bog]),7,3 if i==1 else 0)
    with b.at((0,74,-12)):
        sculpt([(-19,26,20,0,0),(-12,36,30,0,0),(-3,41,34,0,0),(5,40,34,0,0),(6,36,30,0,0)],bog,22,lambda y,u,v,t:mire(y,u,v,t)*[1,.16,1],7)
        # Flat water, radial triangles. Don't extend rim normals across the water.
        for far,n in [(False,32),(True,10)]:
            rim=A([(36*sin(a),6.49,30*cos(a)) for a in angles(n)])
            surface=A([[(0,6.49,0),rim[i],rim[(i+1)%n]] for i in range(n)])
            if far:
                with b.far():tris(surface,lake)
            else:tris(surface,lake)
        line([((39+1.32*sin(6*a))*sin(a),6+1.8*sin(a*3)+1.2*cos(a*7),34*cos(a),4.31+1.29*sin(7*a)) for a in angles(40)],green,8,loop=True)
        for i in range(9):
            egg((U(5,25),6.61,U(-16,14)),(U(1,5),.38,U(1,5)),pick([sage,green,moss]),7,2)
        lichen((0,7,0),40,36,37,76)
    bell()
    for j in range(3):fern((26,78,-15+j*5),30+j*36,U(.8,1.2))
    for j in range(8):
        x=5+j*2
        strip([(x,81,-42),(x,73,-49),(x+1,46+j,-46),(x,32+j*3,-48)],1.8,'3d6967' if j%2 else lake,far=j%3==0)
    for j in range(4):
        with b.at((26,78,-12),(0,55+j*27,0)):
            with b.far():line([(0,0,0,2),(0,11,10,3),(0,12,24,0)],green,3)
    part('head',(0,61,19))
    tendon([(0,62,7,14,14),(0,61,20,19,15),(0,56,31,18,14),(0,50,41,14,11),(0,46,48,11,7),(0,45,51,7,5)],'463f35',18,6,3)
    egg((0,43,42),(12,7,10),bog,12,5)
    for s in S:
        with mirror(s):
            tendon([(6,61,23,6),(14,58,27,7),(18,46,36,4),(16,37,45,3),(11,34,51,0) if s>0 else (14,35,46,2.41)],horn,10,4)
            with b.at((11,56.6+s*.51,43.3),(0,31,-14)):
                egg(O,(4.8,2.34,2.51),pitch,12,6,4)
                egg((-.54,.05,2.22),(1.25,.75,.67),'d1ad60',8,4,3,e=.48)
                tendon([(-6,1,0,.64),(-3,2,1,1.83),(1,2.44,1,2.21),(6,1,-2,.34)],'524836',8)
                tendon([(-5,0,0,.76),(-1,-1.62,1.69,1.22),(3,-1.4,1,.94),(6,-2,-1,0)],'594c39',7)
            tendon([(3,61,41,2),(11,62,37,3.3),(18,62,31,3),(26,66,19,0)],green,8)
            egg((5,48,51.7),(1.72,.91,1.4),pitch,8,4)
    lichen((0,68,26),17,13,17,28)

def test_motion(names):
    from mathutils.bvhtree import BVHTree
    def tree(T):
        return BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(T.size//3).reshape(-1,3).tolist(),all_triangles=True)
    for name in names:
        if name in air:continue
        m={};fail=[]
        for mode in range(6):
            for u in ([1] if mode==0 else [.33,.67,1]):
                R=assembly(name,mode,u=u,split=True)
                for lev in ('mesh','far'):
                    tr={}
                    for t,(x,r) in R.items():
                        if t=='arrow':continue
                        p=raw[name,t,lev][0]
                        tr[t]=tree(p@r.T+x)
                    for t in tr:
                        if t=='body':continue
                        n=len(tr[t].overlap(tr['body']))
                        m[lev,t]=min(n,m.get((lev,t),99999))
                        if not n:fail.append((lev,t,mode,u))
        print('motion',name,'minimum',min(m.values()),'gaps',fail,flush=True)
        assert not fail,(name,fail)
def gallery(names):
    global b
    studio()
    sc.render.threads=12
    angles0=dict(rime=-32,whirl=18,drift=-26,skate=54,scarab=-38,usher=24,plinth=-25,bramble=-22,bogback=31,wisp=15)
    def display(group,title,dist='mesh',post=False,night=False,angle=.14):
        global b
        clear()
        allrows=[]
        for name in group:
            p,c,v=assembly(name,1 if dist=='mesh' and name not in quad else 0,angles0[name],dist)
            allrows.append((p,c,v))
        if post:
            b=B()
            block((0,.9,0),(.116,1.8,.116),wood,.014)
            for y in [.1,.9,1.7]:block((0,y,0),(.124,.075,.124),brass,.004)
            allrows.insert(len(group)//2,readmesh(b.k))
        co=0;data=[]
        for p,c,v in allrows:
            lo=p[:,:,0].min();hi=p[:,:,0].max()
            data.append((p+[co-lo,0,0],c,v))
            co+=hi-lo+(.47 if post else .62)
        t,c,v=merge(data)
        t[:,:,0]-=(t[:,:,0].min()+t[:,:,0].max())*.5
        place((t,c,v))
        yy=t[:,:,1]*cos(angle)-t[:,:,2]*sin(angle)
        span=np.ptp(t[:,:,0])*(1.04 if post else 1.09)
        hh=np.ptp(yy)*1.18
        w=3840 if post else 1760
        h=int(w*hh/span)
        ortho(w,h,(yy.min()+yy.max())*.5/cos(angle),span,angle)
        shot(title,w,h,5 if post else 7,night)
    if len(names)==10 and 'pairs' not in args:
        group='whirl rime drift skate usher plinth scarab bramble bogback wisp'.split()
        if 'distant' not in args:display(group,'lineup',post=True,angle=.048)
        if 'near-only' not in args:display(group,'distance','all',True,True,.048)
    if 'line' in args:return
    for g,title in [('rime drift','pass'),('scarab skate','hunters'),('bramble usher','captives'),('plinth bogback','relics'),('whirl wisp','lights')]:
        if 'update' in args and not set(g.split()).intersection(args):continue
        if set(g.split())<=set(names):display(g.split(),title,angle=.28 if title in ('hunters','relics') else .13)

if __name__=='__main__':run_job()

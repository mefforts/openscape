"""Masters of the deeps. Blender background. Append -- review motion for plates and clearance checks.
Drawing units mm, Y up, +Z front. Drawing and Cycles helpers adapted from TROPHIES.py."""
import sys
sys.dont_write_bytecode=True
import os,json,struct
from pathlib import Path
from math import sin,cos,pi,atan2,radians,degrees,sqrt
import numpy as np
import bpy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from kit import B,rot,norm

OUT=ROOT/'game/models'
PIC=ROOT/'pictures'
CACHE=ROOT/'.cache'
os.environ['OPTIX_CACHE_PATH']=str(CACHE)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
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
def clean(b):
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
def read(name):
    path=OUT/(name+'.glb') if name!='hero' else ROOT/'refs/hero.glb'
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
def item(name,yaw=0,p=O,r=None,k=1,far=False):
    a=rot(0,yaw) if r is None else r
    for node,d,i in read(name):
        if node not in (('mesh',) if far else ('mesh','det')):continue
        v=d['POSITION'];n=d['NORMAL'];c=d['COLOR_0']/255.;u=d['TEXCOORD_1']
        if name=='hero':
            v=v@rot(0,180);n=n@rot(0,180)

        t=a*np.broadcast_to(k,(3,))
        if np.linalg.det(t)<0:i=i[:,::-1]
        yield (v@t.T+p,n@np.linalg.inv(t),c,u,i)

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
    rim.color=(.59,.79,1)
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
    staged=label.startswith('lineup')
    if staged:
        # The lineup shares a single floor. Keep all distances in game units.
        floor=(np.array([0.,-.004,0.])@a.T-.5*((allraw.max(0)+allraw.min(0))))*k
        bpy.ops.mesh.primitive_plane_add(size=80,location=(0,-floor[2],floor[1]),rotation=(radians(el),0,0))
        pl=bpy.context.object;mat=bpy.data.materials.new('slate');mat.use_nodes=True
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.047,.068,.14,1) if night else (.146,.206,.298,1)
        mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.88
        pl.data.materials.append(mat)
    sc.render.filepath=str(CACHE/'proof.png')
    bpy.ops.render.render(write_still=True)

    if staged:bpy.data.objects.remove(pl,do_unlink=True)
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(me)
    im=Image.open(sc.render.filepath).convert('RGBA')
    y,x=np.ogrid[:h,:w];f=np.maximum(0,1-1.75*((x/w-.5)**2+(y/h-.42)**2))
    base,extra=([10,14,33],[20,27,42]) if night else ([49,62,89],[60,71,75])
    tile=np.uint8(base+f[...,None]*extra)
    A=Image.fromarray(np.tile(tile,(rows,cols,1)))
    A.paste(im,(0,0),im)
    if night:
        threshold,radius,strength=(128,.026,.41)
        bright=np.maximum(np.float32(A)-threshold,0)
        glow=Image.fromarray(np.uint8(np.minimum(bright*1.8,255))).filter(ImageFilter.GaussianBlur(w*radius))
        A=Image.fromarray(np.uint8(np.minimum(np.float32(A)+np.float32(glow)*strength,255)))
    A.save(PIC/(label+'.png'))

    print("Rendered",label,flush=True)

masters={'cantor':7.5,'hours':8,'gardener':6.5}
pets={'chorister':('two','The Cantor'),'minute':('float','The Keeper of Hours'),'sprout':('four','The Head Gardener')}
hats=['note','glass','bloom']
manifest={};table={}
def part(key,p=O):
    global b
    fresh()
    parts[key]=b,np.array(p,dtype=float)*.001
def dist():return b.far()
def count(k):return sum(len(d['p']) for d in k.get('s',[]))
def pts(k):return np.vstack([d['p'].reshape(-1,3) for d in k['s']])
def label(name):return ('fo_' if name in masters else 'pt_' if name in pets else 'wr_h_')+name
def build(name):
    global parts,b
    parts={}
    globals()[name]()
    boss=name in masters
    for obj,p in parts.values():clean(obj)
    allv=np.vstack([pts(k) for obj,p in parts.values() for k in (obj.k,obj.detv) if count(k)])
    size=np.ptp(allv,axis=0)
    k=np.ones(3)
    if boss:
        k[:]=masters[name]/size[1]
        if name=='gardener':k[2]=9/size[2]
    print(name,'bounds',allv.min(0).round(3),allv.max(0).round(3),flush=True)
    far=B();cnt={};j={}
    for key,(obj,p) in parts.items():
        p=np.round(p*k,6)
        j[key]=p.tolist()
        for g in (obj.k,obj.detv,obj.farv):
            for d in g.get('s',[]):
                d['p']=d['p']*k
                d['n']=norm(d['n']/k)
                if g is obj.farv:far.k.setdefault('s',[]).append(dict(d,c=d['c'].copy()))
                d['p']=d['p']-p
        cnt[key]=[int(x) for x in (*stats(obj),count(obj.farv))]
        if not boss:obj.farv={}
        parts[key]=obj,p
    costs=np.sum(list(cnt.values()),axis=0).tolist()
    if name in pets:
        for row in cnt.values():row[2]=0
    print(name,costs,cnt,flush=True)
    if name not in hats:
        parts['all']=far,np.zeros(3)
        if boss:
            manifest[name]=j
            b=far
            b.M[:3,:3]=np.diag(k*.001)
            with dist():horizon(name)
            clean(b)
        else:
            typ,src=pets[name]
            manifest[name]=dict(build=typ,source=src,parts={key:dict(origin=j.get(key,list(O)),mesh=stats(obj)[0],det=stats(obj)[1]) for key,(obj,p) in parts.items()},triangles=costs)
        cnt['all']=[*stats(far),count(far.farv)]
    if 'draft' not in args:
        if boss:assert sum(costs[:2])<=24000 and 0<costs[2]<=1200
        elif name in pets:assert costs[0]<=2400 and costs[1]<=600 and costs[2]<=220
        else:assert costs[0]<=1400 and costs[1]==0
    table[name]=dict(size=(size*k).round(3).tolist(),triangles=costs,parts=cnt if name not in hats else {'mesh':cnt['']})
    for key,(obj,p) in parts.items():
        if 'reuse' in args:continue
        obj.save(label(name)+('_'+key if key else ''),0 if 'quick' in args else .53 if boss else .047,18,ground=key.startswith('leg') or key=='all' and name!='minute')
def joint(p,w,c):ball(p,w,c,10,5,P,.78)
def band(y,r,h,c,n=14,z=None):
    d=r if z==None else z
    lat([(y-h*.5,r*.96,d*.96),(y-h*.3,r,d),(y+h*.3,r,d),(y+h*.5,r*.96,d*.96)],c,n,smooth=True)
def point(p,q,w,c,l=P,e=0,n=6):
    rod(p,q,w,c,0,n,l,e,smooth=False)
def roundel(p,r,c,trim=gold):
    with b.at(p,k=r):
        disc(O,1,.32,copper,14)
        disc((0,0,.21),.93,.16,trim,14)
        disc((0,0,.32),.73,.09,ink,14)
        jewel(0,0,.42,.42,.67,.26,c,trim)
def icefire(p,k):
    with b.at(p,k=k):
        lat([(0,91),(75,209),(202,235,169,0,-18),(335,141,108,0,-60),(455,87,64,0,-43),(610,0,0,0,89)],['2987c3','419ad0',sky,ice,snow],8,P,.34)
        for s in S:
            with mirror(s):
                lat([(47,20,23,0,87),(132,102,73,0,181),(265,58,46,0,239),(365+66*s,0,0,0,223)],[blue,sky,ice],6,P,.43)
                with b.at(r=(0,90-90*s,0)):
                    lat([(20,49,42,137),(132,117,68,176),(236,74,46,167),(348,0,0,94,-58)],[flame,pale,white],6,P,1.15)
def cantor():
    part('body',(0,1920,0))
    # Robe, double hem, velvet placket
    rows=[(940,1670,1300),(1050,1840,1420),(1270,1860,1440),(2120,1720,1430),(3120,1930,1610),(3760,1980,1600),(4430,1890,1480),(5010,1630,1180),(5340,1290,1000),(5490,790,790)]
    lat(rows,['131737','212454','20356b','183469','1c3f83','1c3f83','234a93',navy,ink],32,W,smooth=True)
    band(1130,1894,128,gold,32,1469)
    band(1305,1862,42,copper,32,1444)
    for a in range(0,360,15):
        with b.at(r=(0,a,0),k=(1,1,1+.275*abs(sin(radians(a))))) :
            if 24<a<336:
                lat([(997,15,20,1480),(1180,228,102,1490),(2080,160,75,1470),(3020,55,45,1580)],['113358','24559a','1d4277'],6,W)
                jewel(0,1190,1586,75,141,32,gold,pale)
    for s in S:
        with mirror(s):
            tube([(480,1040,1370,60),(438,1840,1415,60),(440,3180,1592,60),(460,3980,1533,60),(650,4990,1145,90)],gold,7)
    lat([(785,0,0,1470),(1080,460,76,1430),(1880,416,78,1455),(3180,442,76,1620),(3950,480,69,1570),(4940,689,104,1160)],['6c1834','9e1e40','aa2242','a61839',wine],12,W,sq=.38)
    for y,z,w in [(1170,1524,282),(1670,1532,143),(2150,1582,111),(2580,1650,74)]:
        jewel(0,y,z,w,w*.82,46,gold,pale)
        jewel(0,y,z+40,w*.54,w*.48,37,navy,sky)
    # Pipe ranks arc from the ribs over the shoulders
    for s in S:
        with mirror(s):
            for i,a in enumerate([23,36,49,62,75,88,101,114,127,140,153,166]):
                y=1950+80*(i%3)
                top=[4190,4520,4870,5120,5290,5400,5750,6450,7020,6790,6150,5740][i]
                with b.at(r=(0,a,0)):
                    with b.at((0,y,1615 if i<2 or i>9 else 1810 if i in (2,9) else 1900),((3 if i<3 else -3 if i<7 else 5),0,0)):
                        h=top-y
                        lat([(0,34),(290,144),(400,168),(h-395,171),(h-285,163),(h-215,167),(h-125,196),(h-40,197),(h,167),(h,125),(h-130,119),(h-134,0)],[sky,ice,'4386ae',navy,snow,sky,ice,snow,gold,navy,ink],10,P,cap=False)
                        band(398,175,108,gold,8)
                        band(h-399,187,72,gold,8)
                        box((0,h-270,158),(153,128,31),ink)
                        jewel(0,h-204,184,89,48,23,pale)
                        point((-95,h-110,117),(-94,h-422-(i%3)*70,147),56,ice)
            tube([(0,4160,1510,252),(631,4360,1450,300),(1340,4830,977,388),(1570,5200,261,429),(1320,5350,-723,427),(540,5470,-1060,366),(0,5470,-1060,366)],'971d39',10,W)
            tube([(0,3940,1635,55),(690,4190,1540,70),(1440,4600,1090,78),(1730,5100,286,77),(1420,5210,-880,72),(560,5260,-1310,71),(0,5260,-1310,71)],gold)
            joint((1990,4830,0),(565,340,340),ice)
    roundel((0,3700,1790),327,sky)
    joint((0,5360,530),539,ice)
    with dist():
        lat([rows[i] for i in [0,1,4,6,8]],[gold,navy,'214181',wine],10)
        lat([(860,372,78,1397),(3490,450,129,1540),(4950,680,75,1200)],wine,5)
        for s in S:
            with mirror(s):
                for a in [32,54,120,139]:
                    with b.at(r=(0,a,0)):rod((0,2110,1620),(0,4610 if a<90 else 7000,1670),158,sky,242,5)
                rod((1230,4830,0),(2460,4830,0),377,wine,n=5)
                tube([(0,4200,1310,246),(1120,4700,1160,366),(1400,5170,0,389)],wine,6)
                for a in [18,75,157]:
                    with b.at(r=(0,a,0)):rod((0,2120,1700),(0,4810 if a<100 else 6260,1770),106,sky,186,4)
        jewel(0,3610,1760,312,436,173,gold,pale)
    part('head',(0,5370,570))
    with b.at((0,5380,620)):
        ball((0,558,0),(1096,1010,952),navy,18,9)
        lat([(663,1070,953),(890,1171,1026),(1110,1114,973),(1390,955,817),(1560,661,519),(1640,359,319),(1660,101,139)],[ink,'831835','ab2543','9c163b',wine,ink],22,W,smooth=True)
        band(932,1187,175,gold,24,1044)
        band(1090,1143,59,copper,24,1005)
        for i in range(12):
            with b.at(r=(0,i*30,0)):
                jewel(0,970,1022+142*abs(sin(i*pi/6)),129,179,76,gold,pale)
        jewel(0,1090,1087,251,357,93,copper,gold)
        jewel(0,1090,1170,152,250,86,sky,snow)
        lat([(1490,337),(1670,291),(1750,105),(1870,130),(2000,0)],[gold,copper,sky,ice],10)
        for s in S:
            with mirror(s):
                for j in range(5):
                    x=235+j*166;z=1040-35*j*j
                    tube([(x*.81,489,z-270,261),(x,78,z-54,245),(x,-275,z+26,209),(x*.81,-1210+169*j,z+178,0)],[navy,sky,ice,snow],6,P,smooth=False)
                ball((464,577,776),(329,157,178),ink,10,4)
                tube([(196,536,969,16),(385,470,974,35),(568,495,925,32),(748,580,869,10)],ice,6,P,.56)
                tube([(117,673,964,59),(352,802,952,128),(665,801,872,118),(959,933,739,0)],snow,6,P,smooth=False)
                tube([(110,342,1150,134),(321,309,1209,138),(636,227,1112,173),(946,303,949,119),(1190,573,746,0)],[ice,snow,ice,sky,white],7,P,smooth=False)
                roundel((959,548,386),197,sky)
        for j in range(-2,3):
            point((177*j,-563+33*j*j,1150-29*j*j),(142*j,-1490+173*abs(j),1450-39*j*j),162,ice if j else snow)
        with b.at((0,-136,1120),(17,0,0),(1,1.13,1)):
            for z,w,h,c,e in [(0,591,608,'204779',0),(67,538,560,ink,0),(88,460,492,'471325',0),(112,345,400,'be2717',.54),(145,270,325,'ff6915',1.35),(186,146,190,'ffcf52',1.85)]:
                ball((0,0,z),(w,h,96),c,16,6,P,e)
        gem((0,422,1106),(219,219,268),'6388aa',n=7)
        with dist():
            lat([(-861,202,219,1170),(125,1101,1010,275),(903,1105,997),(1040,1110,993),(1620,486,511)],[ice,navy,gold,wine],8)
            gem((0,-88,1271),(504,571,202),flame,1.5,7)
            point((0,1580,0),(0,2000,0),266,ice)
            for s in S:
                with mirror(s):
                    cut([(36,537),(423,456),(818,615),(242,716)],1167,79,ice,snow)
                    point((249,-260,1120),(136,-1320,1410),219,ice)
    for s in S:
        part('leg_'+side(s),(s*751,1540,0))
        with mirror(s),b.at((751,0,0)):
            lat([(0,571,764,187),(78,651,835,182),(205,654,835,182),(425,548,723,130),(593,486,464),(1236,457,417),(1439,368,375)],[ink,copper,'362036',brown,navy,ink],12,sq=.65)
            band(638,552,194,gold,12)
            jewel(0,508,629,235,257,130,copper,gold)
            joint((0,1430,0),363,sky)
            with dist():lat([(0,603,852,198),(419,598,770,165),(1480,441,420)],[brown,navy],6)
        part('arm_'+side(s),(s*2420,4810,0))
        with mirror(s),b.at((2420,4810,0)):
            ball(O,548,navy,14,6)
            tube([(0,99,0,511),(58,-320,0,620),(134,-820,5,451),(224,-1410,144,506),(301,-1900,295,633)],'224389',12,W)
            with b.at((0,0,0)):
                lat([(-508,621),(-418,697),(-288,679),(56,620),(366,452),(514,221),(570,39)],[copper,gold,wine,'af2242',wine,gold],16,W,smooth=True)
                band(-351,710,87,gold,16)
                for a in range(0,360,30):
                    with b.at(r=(0,a,0)):
                        jewel(0,-166,662,122,175,46,gold,pale)
                        point((0,-425,639),(0,-804,712),118,ice)
            with b.at((281,-1710,263),(-17,0,9)):
                lat([(-307,595),(-246,682),(-120,678),(106,620),(178,638),(255,579)],[copper,gold,wine,gold,copper],14)
                roundel((0,-44,646),167,ice)
            ball((350,-2284,504),(511,484,478),ink,12,6)
            for j in range(4):
                box((138+j*148,-2310,857),(157,484,304),navy,65,t=.92)
                box((138+j*148,-2205,1016),(129,106,34),gold,12)
            ball((-14,-2230,740),(211,213,297),wine,8,4)
            with dist():
                lat([(-2690,441,546,568,343),(-1770,637,664,217,254),(-1570,571,592,188,229),(-620,491,498,0,93),(-364,714),(392,503)],[navy,gold,blue,gold,wine],7)
            if s<0:
                with b.at((369,-2260,836),(9,0,-12)):
                    lat([(-2090,0),(-1780,156),(-1650,95),(2320,110),(2430,157),(2650,158),(2720,301),(2820,354),(2900,373),(2930,321)],[ice,gold,brown,copper,gold,navy,gold,pale,ice],12)
                    for y in [-1220,-861,617,1992,2137]:band(y,141,90,gold,10)
                    icefire((0,2890,0),1.76)
                    for u in S:
                        with mirror(u):
                            tube([(194,2732,0,88),(403,2942,0,103),(548,3248,0,64),(582,3521,0,0)],gold,7)
                    with dist():
                        rod((0,-2060,0),(0,2930,0),95,gold,126,6)
                        gem((0,3251,0),(538,674,350),sky,.86,6)
            else:
                with b.at((359,-3640,713),(-7,9,-6)):
                    box(O,(1250,1330,458),ivory,69,P)
                    box((-613,0,0),(187,1468,590),brown,73,H)
                    for u in S:
                        with b.at(r=(0,90-90*u,0)):
                            box((0,0,245),(1390,1450,114),wine,38,H)
                            box((0,0,299),(1101,1226,38),gold,16)
                            box((0,0,319),(1027,1150,33),navy,15)
                            for i in range(-2,3):
                                box((125*i,50,364),(86,621-116*abs(i),61),gold,22)
                            for v in S:
                                for w in S:
                                    jewel(v*564,w*590,319,129,132,37,pale,gold)
                            for j in range(8):
                                with b.at((-558+159*j,671-197*j,406),(0,0,39)):
                                    hoop(O,131,36,copper if j%2 else gold,8,4,r=(0,64*(j%2),0))
                    for j in range(4):hoop((0,641+j*120,-113),131,37,gold,8,4,r=(0,j%2*79,0))
                    for j in range(6):
                        point((-553+211*j,683,291),(-476+211*j,347-176*(j%3),403),129,ice)
                    with dist():
                        box(O,(1380,1460,605),wine);box((0,0,322),(924,1070,53),gold)
                        rod((0,591,-115),(0,1310,-112),113,gold,n=5)
                        rod((-612,632,386),(615,-620,386),72,brown,n=4)
                        point((342,686,313),(414,59,405),210,ice)


foot_cache={}
def foot_vertices(name,q):
    if (name,q) not in foot_cache:
        foot_cache[name,q]=np.vstack([d['POSITION'] for k,d,i in read(label(name)+'_'+q) if k!='far'])
    return foot_cache[name,q]
def pose(name,mode='rest',u=1):
    j=manifest[name]
    if name in pets:j={q:d['origin'] for q,d in j['parts'].items() if q!='all'}
    root=np.array(j['body'])
    a,y,z= {'rest':O,'wind':(-14,-23,0),'blow':(30,15,0),'sweep':(4,28,0),'stagger':(-21,-12,12)}[mode]
    beast=name=='gardener'
    if beast:z*=.45;y*=.46
    R=rot(a*u,y*u,z*u)
    for q,v in j.items():
        s=1 if q.endswith('l') else -1
        A=R; pos=root+R@(np.array(v)-root)
        if beast:
            # Vault over the front pair on the downbeat.
            pos[1]+=.53*(abs(a*u)/30)**1.5
            if q=='head':pos+=R[:,2]*max(a*u/30,0)*.38
        if q.startswith('leg'):
            if not beast:A=np.eye(3);pos=v
            else:
                direction=1 if q[4]=='f' else -1
                A=rot(a*.67*u,y*u,s*(4+abs(a)*.33)*u*(mode!='rest'))
                pos=np.array(pos)
                pos[1]=max(pos[1]-.11*u*(mode!='rest'),-(foot_vertices(name,q)@A[1]).min())
        if q=='tail':A=R@rot(-a*.86*u,-y*2*u,0)
        if q=='head':A=R@rot(-a*(.64 if beast else .59)*u,-y*.58*u,0)
        if q.startswith('arm'):
            pitch,turn,roll=dict(wind=(-173,0,5),blow=(-102,0,6),sweep=(-92,9 if s<0 else 34,3),stagger=(-34,0,23),rest=O)[mode]
            if s==1 and mode in ('wind','blow'):pitch=-45 if mode=='wind' else -111;roll=17
            A=R@rot(pitch*u,turn*u,roll*u*s)
            if name=='hours' and s<0 and mode in ('blow','sweep'):
                A=A@rot(0,49*u,0)
        yield q,np.array(pos),A
def model(name,yaw=0,off=O,mode='rest',lod='near'):
    r=rot(0,yaw)
    if name in hats or name=='hero':
        yield from item('hero' if name=='hero' else label(name),yaw,off)
        return
    for key,p,A in ([('all',np.zeros(3),np.eye(3))] if lod!='near' else pose(name,mode)):
        for node,d,i in read(label(name)+'_'+key):
            if (node=='far')!=(lod=='horizon'):continue
            t=r@A
            yield d['POSITION']@t.T+r@p+off,d['NORMAL']@t.T,d['COLOR_0']/255.,d['TEXCOORD_1'],i
def main():
    names=[*masters,*hats,*pets]
    choices=[n for n in names if n in args] or names
    for n in choices:build(n)
    if choices==names and 'draft' not in args:
        for nm,d in [('joints',manifest),('triangles',table)]:
            (ROOT/(nm+'.json')).write_text(json.dumps(d,indent=2)+'\n')
    if 'blend' in args:workshop()
    if 'audit' in args:audit(choices)
    if 'motion' in args:check(choices)
    if set(args)&{'review','look','distance','loot','test'}:
        setup()
        for n in choices:
            if n in masters:
                shoot(n,[(model(n,a),e) for a,e in [(0,2),(-41,12),(89,5),(154,12)]],2,540,490,pad=.93)
        if set(args)&{'review','distance'}:review(choices)
        if 'test' in args:shoot('articulation',[(model('gardener',a,mode=m),4) for a in (-62,42) for m in ('wind','blow','stagger')],3,528,492)
        if 'loot' in args or 'review' in args and len(choices)==9:rewards()
def horizon(n):
    if n=='cantor':
        lat([(0,1391,1024),(1420,1772,1440),(4110,2011,1730),(5290,1650,1150)],navy,7)
        lat([(4620,771,780,970),(6080,1100,1020,596),(7040,825,805,595)],[ice,wine],6)
        gem((0,5190,1847),(517,554,296),flame,1.4)
        for s in S:
            with mirror(s):
                rod((2220,4870,0),(2610,1990,603),666,blue,555,5)
                rod((1093,4610,-944),(1320,6920,-905),450,sky,213,4)
        box((2680,1310,676),(1340,1810,619),wine)
        rod((-2180,373,499),(-3370,5814,1400),128,gold,n=4)
        gem((-3370,5814,1400),472,sky,.8)
    else:other_horizon(n)



sand='e8ad60';sun='ffecb0'; terra='b4492c'; russet='76312b';cobalt='193ca3';indigo='131f54';glassblue='84c9dc'
def hourplate(y,r):
    with b.at((0,y,0),k=r/1000):
        lat([(-184,804),(-142,933),(-101,1010),(-59,1024),(61,1024),(98,1024),(133,904),(165,873)],[terra,copper,gold,indigo,gold,copper,terra],24,smooth=True)
        for a in range(0,360,15):
            with b.at(r=(0,a,0)):
                jewel(0,-6,1026,62 if a%45 else 104,57 if a%45 else 124,35,sand if a%45 else copper,pale)
def hours():
    part('body',(0,2890,0))
    # Exposed center with painted glass on the back and two bright cut edges
    hourplate(2940,1020);hourplate(5750,1060)
    lat([(2500,342),(2580,538),(2730,742),(2880,814)],[terra,cobalt,indigo],16)
    lat([(3070,717),(3140,797),(3290,810),(3440,729),(3500,611),(3570,403),(3680,192),(3750,7)],['be6428',sand,'ffc14a','ffc14a',pale,sun,white],24,P,.48,smooth=True)
    rod((0,3660,0),(0,4580,0),26,sun,36,9,P,1.43)
    lat([(4280,46),(4530,93),(4780,282),(5060,568),(5230,663),(5320,721),(5340,689)],[sun,pale,sand,sand,gold,sun],20,P,.41,smooth=True)
    profile=[(3080,748),(3210,860),(3440,835),(3660,711),(4070,290),(4220,145),(4350,108),(4480,145),(4610,290),(5040,717),(5260,842),(5490,852),(5650,735)]
    for s in S:
        with mirror(s):
            for j in range(6):
                a=j*pi/12
                def edge(h,r,t):return (r*cos(t),h,r*sin(t))
                for ((y,r),(h,t)) in zip(profile,profile[1:]):
                    v=[edge(y,r,a),edge(h,t,a),edge(h,t,a+pi/12),edge(y,r,a+pi/12)]
                    # glazing on rear hemisphere
                    v=np.array(v)*[1,1,-1]
                    b.poly(v,[(0,1,2,3),(3,2,1,0)],P,'4483a0' if j else glassblue,orient=False)
            for a in [0,22]:
                with b.at(r=(0,-a,0)):
                    tube([(w,y,0,46 if a==0 else 23) for y,w in profile],glassblue if not a else white,6,P,.23)
            for a in [55,125]:
                with b.at(r=(0,a,0)):
                    tube([(0,3080,878,97),(0,3290,1020,86),(0,4230,684,59),(0,4500,684,59),(0,5450,1020,86),(0,5650,888,96)],copper,8)
                    for u in S:
                        with b.at((0,4360,0),k=(1,u,1)):
                            lat([(818,71,71,926),(1010,132,132,1006),(1100,156,156,1009),(1159,134,134,1014),(1260,108,108,918)],[gold,cobalt,gold,terra],8)
                    with b.at((0,4330,691)):
                        jewel(0,0,0,195,504,127,copper,gold)
                        jewel(0,0,110,125,315,74,indigo,cobalt)
                        jewel(0,0,171,58,147,42,pale,sun,.42)
            joint((1320,5760,0),260,pale)
            # Gnomon and index at ends of shoulder plate
            cut([(501,5820),(1385,5820),(1190,5960),(741,6430)],-119,129,cobalt,indigo)
            line([(622,6420,-119),(746,6453,-119),(1325,5870,-119)],42,gold)
            jewel(1182,5730,0,376,223,406,copper,sand)
    with b.at((0,5800,0),k=(1.44,1,.82)):
        lat([(-71,721),(-18,970),(30,970),(94,905),(108,600)], [terra,gold,copper,indigo],32)
        for a in range(0,360,10):
            with b.at(r=(0,a,0)):
                box((0,103,794 if a%30 else 744),(28 if a%30 else 47,19,171 if a%30 else 267),pale)
    for y in (4256,4414):band(y,178,61,gold)
    lat([(5870,493),(6050,412),(6200,242),(6420,213)],[lapis,copper,indigo],14)
    joint((0,6180,0),256,sun)
    with dist():
        rod((-1614,5760,0),(1614,5760,0),177,copper,n=6)
        rod((0,5720,0),(0,6520,170),316,indigo,n=6)
        for y in (2890,5700):lat([(y-162,938),(y+16,1118),(y+196,936)],[indigo,copper],9)
        lat([(3060,776),(3420,796),(3780,13)],sand,8,P,.6)
        lat([(4370,25),(5160,681),(5560,771)],[sand,glassblue],8,P,.46)
        rod((0,3680,0),(0,4400,0),39,pale,n=4,e=1)
        for s in S:
            tube([(754*s,3020,0,69),(759*s,3650,0,57),(125*s,4370,0,50),(771*s,5070,0,51),(782*s,5530,0,72)],glassblue,5,P,.25)
        for s in S:
            for u in S:
                tube([(s*807,3020,u*455,101),(s*568,4350,u*327,72),(s*807,5660,u*455,104)],copper,5)
    part('head',(0,6140,0))
    with b.at((0,6110,65)):
        # porcelain half-smile mask and lapis nemes
        lat([(-102,227),(226,534),(673,620),(982,580),(1134,422),(1250,197)],[indigo,lapis,cobalt,indigo,copper],16,sq=.71)
        lat([(0,64,85,492),(152,249,191,430),(507,492,293,394),(789,480,284,357),(930,393,202,325)],[sand,'ffdc91','ffda95',sand],16,R,sq=.68)
        for s in S:
            with mirror(s):
                with b.at((252,538,662),(-4,21,0)):
                    if s<0:
                        cut([(-194,-12),(20,106),(236,95),(122,-45),(-35,-84)],0,40,indigo,ink)
                        ball((0,1,37),(96,80,44),white,12,5,P,1.22)
                        gem((0,0,78),(23,68,12),copper)
                    else:
                        tube([(-183,-6,18,7),(-68,-53,34,25),(65,-34,30,28),(251,61,10,0)],indigo,7)
                    cut([(-207,71),(17,188),(241,195),(149,142),(-58,105)],36,32,copper,terra)
                with b.at((535,604,49),(0,90,0)):
                    roundel(O,318,cobalt)
                with b.at((540,411,88),(0,0,11)):
                    lat([(-664,69,111),(-530,126,213),(-180,148,199),(0,125,176),(139,103,181)],[gold,cobalt,lapis,copper],10)
                    for y in [-432,-322,-216]:band(y,150,39,gold,10,215)
                    jewel(0,-701,0,88,183,99,pale,gold)
                # twin swept crests, discontinuous heights
                h=1702+s*188
                tube([(332,863,45,213),(537,1110,-57,235),(651,1388,-178,161),(691,h-94,-244,86),(688,h,-288,0)],[terra,copper,gold,pale,sun],7,M,smooth=False)
                cut([(298,963),(441,1356),(498,h-103),(267,h-298),(47,1116)],-27,96,indigo,cobalt)
        cut([(-76,394),(0,643),(72,391),(18,312)],681,118,copper,sand)
        tube([(-159,227,614,4),(-83,205,650,19),(8,200,657,20),(103,251,645,4)],'80313d',6)
        jewel(0,889,641,225,306,111,copper,gold)
        jewel(0,889,727,137,203,80,lapis,cobalt)
        for j in range(7):
            with b.at((0,660,-537),(0,180,0)):
                with b.at(r=(0,0,(j-3)*22)):
                    jewel(0,211,28,59,242,73,copper,gold)
        lat([(1050,256),(1230,227),(1330,112),(1492,76),(1601,0)],[copper,gold,indigo,gold],9)
        with dist():
            lat([(0,221,232,282),(549,574,601,110),(947,578,516),(1220,437,415)],[sand,sand,indigo],7)
            gem((-213,526,702),(147,95,62),white,1)
            jewel(0,931,596,211,302,123,cobalt)
            for s in S:
                point((434*s,978,0),(s*702,1702+s*188,-219),271,copper)
                rod((495*s,541,0),(590*s,-253,0),177,lapis,n=5)
    for s in S:
        part('leg_'+side(s),(425*s,2780,0))
        with mirror(s),b.at((425,0,0)):
            # Long sabatons with upturned tips
            lat([(0,232,449,116),(75,272,542,173),(206,289,512,166),(344,211,333,40),(461,171,212)],[indigo,copper,lapis,cobalt],12,sq=.61)
            tube([(0,180,329,245,154),(0,176,681,180,127),(0,244,879,96,89),(0,414,965,0,0)],gold,8)
            lat([(233,169),(517,147),(989,232),(1328,280),(1536,207),(1635,160),(1828,154),(2278,288),(2580,303),(2740,198)],[terra,cobalt,cobalt,indigo,copper,sand,terra,'dc8846',indigo],14)
            for y,r,h in [(401,198,105),(580,192,76),(1409,271,112),(1858,194,96),(2494,348,143)]:
                band(y,r,h,gold,12)
            jewel(0,996,198,143,556,81,copper,gold)
            roundel((0,1594,169),234,cobalt)
            joint((0,2670,0),254,sun)
            with dist():
                lat([(0,249,530,198),(320,208,319,117),(1520,211),(1620,177),(2740,302)],[copper,lapis,gold,sand],6)
        part('arm_'+side(s),(1570*s,5760,0))
        with mirror(s),b.at((1570,5760,0)):
            ball(O,301,indigo,12,6)
            with b.at((238,0,0),(0,90,0)):
                roundel(O,225,sun)
                for a in range(0,360,45):
                    with b.at(r=(0,0,a)):
                        jewel(0,236,26,43,82,44,copper,sand)
            roundel((0,0,215),238,cobalt)
            with b.at(r=(0,0,7)):
                lat([(-1880,147),(-1610,166),(-1450,264),(-1090,169),(-633,191),(-402,264),(-196,219)], [copper,cobalt,indigo,sand,sand,terra],12)
                for y,r in [(-318,276),(-540,238),(-1280,235),(-1520,251),(-1730,202)]:band(y,r,71,gold,12)
                roundel((0,-1411,197),211,sand)
                with b.at((194,-1411,0),(0,90,0)):roundel(O,216,cobalt)
                for i in range(5):
                    with b.at(r=(0,i*72,0)):jewel(0,-924,179,67,286,35,copper,gold)
                with dist():lat([(-1960,188),(-1490,248),(-490,193),(100,320)],[cobalt,sand,copper],6)
                if s>0:
                    tube([(0,-1767,0,134),(0,-2200,151,188),(0,-2416,265,144),(0,-2600,340,99)],cobalt,10)
                    with b.at((0,-2550,321),(-8,0,-12),1.23):
                        band(49,165,122,gold,12)
                        ball((0,-182,0),(172,216,121),copper,10,5)
                        for i in range(4):
                            x=(i-1.5)*78;h=[612,509,446,385][i]
                            tube([(x,-279,0,51),(x*1.31,-403,49,43),(x*1.53,-h+30,104,32),(x*1.39,-h,176,8)],sand,7)
                            gem((x,-326,52),44,cobalt)
                        tube([(-116,-161,44,73),(-231,-261,79,62),(-235,-395,166,20)],gold)
                        jewel(0,-158,120,82,131,38,lapis,cobalt)
                    with dist():rod((0,-1800,0),(0,-3070,616),165,copper,117,5)
                else:scythe()
def scythe():
    # Minute hand, its toothed counterweight and a long return edge
    lat([(-3230,90),(-2920,159),(-2380,89),(-2100,219),(-1842,177)], [gold,indigo,cobalt,copper],12)
    for y,r in [(-2015,237),(-2217,184),(-2865,176)]:band(y,r,97,gold,12)
    for u in S:
        with b.at(r=(0,90-90*u,0)):
            roundel((0,-3220,170),422,cobalt)
            disc((0,-3220,344),307,73,indigo,24)
            for j in range(12):
                with b.at((0,-3220,397),(0,0,j*30)):
                    box((0,253,0),(26,72,19),pale)
            for a,h in [(34,226),(-62,143)]:
                with b.at((0,-3220,429),(0,0,a)):
                    cut([(-34,32),(0,h),(34,32),(0,-61)],0,22,pale,gold)
            gem((0,-3220,453),54,white,1)
            for i in range(12):
                with b.at((0,-3220,0),r=(0,0,i*30)):
                    box((0,403,0),(110,94,251),gold,18)
    jewel(-89,-3712,0,199,624,142,terra,gold)
    jewel(-89,-3832,130,105,405,49,cobalt,indigo)
    # Curved blade with bevels and a luminous inlaid leading edge
    data=[(71,-3300,327),(536,-3094,387),(1010,-2790,367),(1460,-2398,314),(1820,-1920,271),(2090,-1320,218),(2205,-707,130),(2209,-288,71),(2160,205,0)]
    def arc(lo,hi,depth,z,c,e=0):
        rows=[]
        for j,(x,y,w) in enumerate(data):
            u,v=norm(np.subtract(data[min(j+1,8)][:2],data[max(j-1,0)][:2]))
            r=w*(hi+lo)*.5;d=w*(hi-lo)*.5
            rows.append((x+v*r,y-u*r,z if w else 0,v*d,-u*d,depth*w/321))
        blade(rows,c,M if not e else P,e)
    arc(-1,1,139,0,[cobalt,indigo,indigo,cobalt])
    arc(.52,1.08,80,0,[gold,copper,copper,gold])
    arc(-1.19,-.69,73,0,white,1.24)
    for j in range(1,7):
        x,y,w=data[j]
        a=degrees(atan2(y-data[j-1][1],x-data[j-1][0]))
        with b.at((x,y,0),(0,0,a)):
            for s in S:
                with b.at(r=(0,90-90*s,0)):
                    jewel(0,0,w*.425,w*.38,w*.31,w*.16,copper,pale)
            if j<5:point((0,-w*.86,0),(-66,-w*1.53,0),w*.23,gold)
    with dist():
        rod((0,-1910,0),(0,-3640,0),187,gold,n=5)
        arc(-1.15,1,174,0,[sun,copper,copper,sun],.65)
        disc((0,-3220,0),401,553,gold,9)
        disc((0,-3220,264),279,91,indigo,8)
        point((-103,-3410,0),(-95,-4250,0),199,copper)


def other_horizon(n):
    if n=='hours':
        lat([(2580,744),(3070,1006),(3460,812),(4320,72),(5480,900),(5860,1256),(5990,388)],[copper,sand,sun,glassblue,indigo,gold],6)
        gem((0,6720,0),(755,1090,617),sand,n=6)
        for s in S:
            rod((426*s,0,0),(425*s,2820,0),211,cobalt,285,4)
            rod((1410*s,5850,0),(1920*s,2560,0),261,copper,169,4)
        tube([(-1900,2560,0,272),(-3080,3150,0,379),(-3900,4250,0,263),(-3890,5890,0,0)],sun,4,e=.45)
    else:garden_far()

iron='182437';edge='465366';bottle='096350';leaf='30a56c';bud='9acf56';pink='ff97bf';violet='af48ff';lily='ffcce1';brass='d48f46'
def petal(p,q,w,c,d,depth=.4):
    # folded leaf
    x,y,z=p
    with b.at(p,(degrees(atan2(q[2]-z,np.hypot(q[0]-x,q[1]-y))),0,-degrees(atan2(q[0]-x,q[1]-y)))):
        h=np.linalg.norm(np.subtract(q,p))
        cut([(0,0),(-w,.43*h),(-.74*w,.68*h),(0,h),(.74*w,.68*h),(w,.43*h)],0,w*depth,c,d)
def flower(p,k,r=O,small=False):
    with b.at(p,r,k):
        for a in range(0,360,60):
            with b.at(r=(0,0,a)):
                cut([(-28,34),(-73,114),(-63,174),(0,215),(63,174),(73,114),(28,34)],0,48,pink,'e969ab',P,.43)
                if not small:
                    with b.at((0,0,44),(22,0,30)):
                        cut([(-12,17),(-46,98),(0,157),(46,98),(12,17)],0,30,'630abe',violet,P,.74)
        gem((0,0,67),(80,80,62),violet if small else 'ffb04a',1.06,8)
def garden_far():
    lat([(1500,828,1790),(3230,1400,2070),(4460,1230,1760),(6130,130,1630)],[iron,bottle,glassblue],6,sq=.5)
    for s in S:
        for z in [-1400,1400]:
            rod((1670*s,0,z),(1490*s,2930,z),350,iron,479,4)
            gem((1480*s,4180,z*.61),461,pink,1,4)
    gem((0,2520,2520),(1190,1170,1234),bottle)
    rod((0,2400,2790),(0,2040,4680),529,edge,208,5)
    tube([(0,2500,-1700,222),(1020,2660,-3680,168),(1510,4450,-4050,126)],iron,4)
    gem((1510,4550,-4090),531,pink,1)
def gardener():
    part('body',(0,2510,0))
    lat([(1340,569,1181),(1570,907,1540),(2190,1235,1946),(2740,1324,1996),(3160,1190,1840),(3390,942,1571)],[iron,pine,bottle,green,pine],16,M,sq=.61)
    for s in S:
        with mirror(s):
            for j in range(6):
                z=1190-j*476
                tube([(670,1640,z-240,151),(1060,2050,z-86,201),(1227,2590,z,195),(1156,3100,z+118,126)],bottle if j%2 else iron,8)
            for z in (1380,-1370):
                joint((1304,2670,z),(447,406,418),violet)
    for s in S:
        with mirror(s):
            tube([(136,2520,-1924,96),(630,2524,-1981,123),(1035,2890,-1857,112),(974,3180,-1690,104)],green,7,K)
            for j in range(4):
                petal((360+169*j,2401+j*126,-1816),(523+j*173,1834+j*175,-2033),193,bottle,leaf)
    joint((0,2520,1841),(748,688,597),violet)
    # Iron potting bench and the boarded back of the glasshouse
    box((0,3220,-226),(2690,448,3651),pine,136,t=1.12)
    box((0,3420,-226),(2972,135,3842),brass,50)
    box((0,4100,-305),(1159,1419,3051),'347a80',104,P)
    for z in (-1950,1500):
        with b.at((0,0,z)):
            plate([(-1360,3420),(1360,3420),(1360,4680),(0,6000),(-1360,4680)],0,80,'498f9a',P)
            for s in S:
                with mirror(s):
                    for x in [478,1000]:
                        box((x,4060,0),(77,1320,161),iron)
                    line([(0,4750,0),(616,5390,0)],54,iron)
            box((0,4700,0),(2910,156,189),iron,46)
            box((0,4050,0),(124,1260,181),iron)
            with b.at(r=(0,0 if z>0 else 180,0)):
                flower((0,4830,117),2)
                for s in S:
                    with mirror(s):
                        petal((87,4740,91),(1117,4150,91),168,bottle,leaf)
                        petal((77,4780,90),(701,4950,90),111,leaf,bud)
    for s in S:
        with mirror(s):
            # skylights
            for j in range(3):
                with b.at((729,5350,-1375+1150*j),(0,0,-42)):
                    box(O,(1960,104,1130),'8fc5ce' if j%2 else '71acbf',40,P)
                    for x in [-331,315]:box((x,64,0),(49,77,1173),iron)
                    box((-117,61,-305),(1369,14,70),'c3e1dd',l=P,r=(0,14,0))
            box((1433,4710,-225),(190,209,3790),iron,44)
            box((1440,4780,-225),(210,61,3830),brass,21)
            for j in range(4):
                z=1500-1150*j
                box((1400,4012,z),(157,1417,149),iron,39)
                line([(0,6020,z),(480,5666,z),(1474,4718,z)],101,iron,7)
                with b.at((1400,0,z)):
                    band(3610,151,160,brass,8)
                    band(4510,141,125,brass,8)
                point((1450,4770,z),(1450,5079,z),123,brass,M)
            for j in range(3):
                with b.at((1150,3450,-1375+j*1150),(0,90,0)):
                    tube([(0,-21,0,98),(-120,256,116,74),(21,611,163,51),(86,723,140,21)],green,6,K)
                    for u in S:
                        with mirror(u):
                            petal((0,135,160),(510,470,336),158,bud,leaf)
                            petal((0,114,209),(411,155,495),122,leaf,bottle)
                            petal((0,400,77),(363,1011,113),124,violet,leaf)
                    flower((0,669,229),2.1 if j==1 else 1.53,(-8,j*14-14,18*j))
                    for u in S:
                        tube([(148*u,224,237,43),(237*u,347,335,46),(364*u,563,369,41),(379*u,847,352,31)],green,6)
                        gem((379*u,888,352),(84,172,98),violet,.84,n=7)
            for j in range(4):
                z=1370-j*1120
                with b.at((1482,4625,z),(0,90,0)):
                    tube([(0,106,-110,47),(-155,26,53,68),(-235,-151,129,54),(-291,-344,135,38)],bottle,6,K)
                    for x in range(3):
                        h=130*x
                        petal((-186,-h,126),(-476,-h-110,222),83,bud,leaf)
                        gem((-188,-h-58,183),(78,119,81),violet,.68)
                    gem((-300,-446,139),(83,164,89),pink,.51)
            tube([(1389,3177,1423,119),(1648,3410,900,128),(1679,3294,188,133),(1550,3129,-622,116),(1480,3445,-1298,71),(1408,3940,-1837,24)],green,6,K)
            for j in range(9):
                z=1545-j*386
                with b.at((1480,3197,z),(0,90,0)):
                    petal((0,100,0),(225,-321-j%4*85,128),185,leaf,bottle)
    for u in S:
        with b.at((0,0,1500 if u==1 else -1950),(0,90-90*u,0)):
            for s in S:
                with mirror(s):
                    tube([(1090,3410,0,99),(1403,4000,107,79),(1276,4767,195,77),(891,5137,220,63),(716,5400,142,41)],green,7,K)
                    for i in range(5):
                        with b.at((1270-165*i,4780+168*i,206),(0,0,-28)):
                            petal(O,(239,285,32),103,bud,leaf)
                            petal(O,(-134,-288,-4),97,leaf,bottle)
                    flower((1137,4920,240),.97,(0,20,-20),True)
    box((0,6026,-225),(231,193,3801),brass,61)
    for j in range(7):
        with b.at((0,6090,1500-j*575)):
            lat([(0,136),(103,97),(167,117),(410 if not j%3 else 536,0)],[iron,brass,iron],7)
    with dist():
        lat([(1370,639,1519),(2480,1380,2060),(3470,1378,1813),(4730,1430,1826,-227),(6060,107,1742,-227)],[iron,bottle,pine,glassblue],8,sq=.41)
        for s in S:
            for z in [-1390,-225,935]:
                gem((s*1400,4140,z),(227,420,461),pink,.91,6)
            for z in [1410,-1840]:rod((s*1440,4700,z),(0,6090,z),115,iron,n=4)
            box((1390*s,4700,-230),(228,221,3820),iron)
            for z in [1395,301,-870,-1840]:box((s*1325,4025,z),(159,1367,130),iron)
        box((0,3410,-242),(2915,134,3792),brass)
        box((0,6010,-225),(283,198,3683),brass)
        for z in [-1810,1410,-200]:point((0,6060,z),(0,6590,z),152,iron)
        gem((0,4770,1550),(390,403,219),pink,.85)
    garden_head()
    for s in S:
        for f in (True,False):garden_leg(s,f)
    part('tail',(0,2410,-1740))
    hose=[(0,2410,-1740,264),(0,2250,-2460,219),(280,2020,-3190,207),(849,1980,-3704,176),(1470,2229,-4019,161),(1950,2720,-4180,142),(2150,3490,-4130,134),(2010,4074,-3874,134),(1660,4430,-3630,157)]
    tube(hose,iron,12)
    for j in range(1,8):
        p=np.array(hose[j][:3]);v=norm(np.subtract(hose[j+1][:3],hose[j-1][:3]))
        for d in [-135,135]:rod(p+(d-15)*v,p+(d+15)*v,hose[j][-1]*1.09,edge,n=9)
    for j in [1,3,5,7]:
        p=np.array(hose[j][:3]);v=norm(np.subtract(hose[j+1][:3],hose[j-1][:3]))
        rod(p-96*v,p+96*v,hose[j][-1]*1.18,brass,n=10)
    for s in S:
        petal((2020,3980,-3890),(2000+620*s,4750,-3880),255,leaf,bud)
    flower((1680,4450,-3590),2.83,(-10,-17,0))
    flower((1680,4450,-3690),2.64,(10,163,0),True)
    with dist():
        tube(hose[::2],iron,6)
        gem((1670,4450,-3590),(562,527,248),pink,1,6)
def garden_head():
    part('head',(0,2470,1760))
    with b.at((0,2440,2410),(6,0,0)):
        lat([(-862,471,530),(-691,830,704),(-285,966,895),(459,939,841),(757,750,672),(820,469,459)],[iron,bottle,'14795d',bottle,iron],18,sq=.78)
        band(630,887,144,brass,16,799)
        band(-599,896,117,iron,16,799)
        for s in S:
            with mirror(s):
                # Recurved blades that sweep past one another
                with b.at((226,-509,781),(0,-90,0)):
                    disc(O,356,467,iron,14)
                    for u in S:
                        with b.at(r=(0,90-90*u,0)):roundel((0,0,234),281,violet)
                    for u in S:
                        with b.at((0,0,98*u),r=(0,0,-2 if u>0 else -4),k=(1,u,1)):
                            blade([(-71,0,0,0,-144,99),(517,254,0,20,-175,106),(900,389,0,4,-155,94),(1260,440,0,-11,-111,60),(1590,391,0,-67,-69,32),(1711,305,0,0,0,0)],['8295a7','cee8ef',edge,'adcddc'])
                            tube([(188,3,0,18),(542,88,0,24),(896,238,0,27),(1254,331,0,27),(1598,332,0,17),(1704,305,0,4)],'e19dff',5,P,.72)
                # brow, luminous slitted eyes and thorny ears
                with b.at((583,181,761),(0,29,18)):
                    ball(O,(416,221,139),iron,10,5)
                    ball((0,0,96),(328,145,92),violet,10,5,P,1.27)
                    gem((0,-4,184),(49,137,17),ink,n=6)
                    tube([(-412,65,124,52),(-269,168,123,96),(69,251,96,140),(532,258,0,0)],bottle,7)
                with b.at((893,126,0),(0,90,0)):
                    roundel(O,302,green)
                for j in range(3):
                    x=774+94*j
                    petal((x,214,-201),(x+355+j*73,1207-231*j,-513),212,green,leaf)
            # hat handle arcs behind the crown
        tube([(-835,361,-159,94),(-1130,808,-238,93),(-896,1230,-251,97),(-480,1410,-250,116),(478,1410,-250,116),(896,1230,-251,97),(1130,808,-238,93),(835,361,-159,94)],iron,9)
        rod((-529,1410,-250),(529,1410,-250),143,brass,n=10)
        # Flared watering rose
        tube([(0,53,630,391),(0,65,990,331),(0,101,1324,199),(0,214,1607,153),(0,289,1787,224)],bottle,14)
        with b.at((0,293,1760), (70,0,0)):
            lat([(-125,193),(-34,221),(96,394),(181,418),(223,398),(253,315)],[brass,iron,bottle,brass,'bc713f'],16)
            for a in range(0,360,36):
                with b.at(r=(0,a,0)):
                    rod((0,248,227),(0,261,227),46,iron,n=7)
            rod((0,250,0),(0,272,0),126,violet,n=12,e=1.37)
        with b.at((162,896,184),(9,13,-11)):
            lat([(-36,347),(-28,734),(29,753),(68,426),(252,358),(348,327),(371,233)],[brown,sand,pale,'c3873f',sand,pale],20,'thatch',smooth=True)
            band(153,437,114,wine,18)
            flower((287,139,316),.77,(0,32,0),True)
        with dist():
            lat([(-850,633,670),(445,1030,900),(767,720,658)],[bottle,pine],8)
            rod((0,712,0),(0,1121,0),712,sand,329,6)
            rod((0,0,634),(0,347,1966),257,green,259,6)
            rod((0,249,1772),(0,371,1981),359,brass,379,6)
            tube([(-898,490,-111,122),(-866,1240,-433,126),(866,1240,-433,126),(898,490,-111,122)],iron,5)
            for s in S:
                gem((593*s,158,849),(341,149,161),violet,1.3)
                tube([(0,-510,658,153),(0,-510+378*s,1703,147),(0,-510+312*s,2420,10)],edge,5)
def garden_leg(s,f):
    z=1430 if f else -1414
    part('leg_'+('f' if f else 'b')+side(s),(1540*s,2670,z))
    with mirror(s),b.at((1540,0,z)):
        t=1 if f else -1
        ball((0,2670,0),483,iron,10,6)
        tube([(0,2670,0,381),(172,2320,-169*t,383),(282,1810,-481*t,272),(308,1590,-422*t,244)],iron,10)
        tube([(300,1770,-415*t,257),(361,1360,-205*t,252),(382,810,155*t,316),(412,419,278*t,236)],bottle,10)
        for j in [-1,1]:
            tube([(j*173,2540,125,142),(153+j*289,2095,-63*t,139),(348+j*229,1678,-339*t,117),(369,1211,-209*t,150),(422-j*295,759,162*t,126),(404-j*182,288,252*t,61)],green if j>0 else leaf,7,K)
        for x,y,d,w in [(0,2670,0,459),(311,1660,-439*t,343)]:
            ball((x,y,d),w,bottle,10,5,M)
            with b.at((x+w*.81,y,d),(0,90,0)):roundel(O,w*.72,green,brass)
        with b.at((403,0,270*t)):
            band(497,388,162,brass,10)
            band(691,378,116,iron,10)
            ball((0,270,0),(412,259,418),iron,10,5,M)
            if f:
                box((0,242,298),(1176,252,316),brass,76)
                for i in range(-2,3):
                    x=i*224
                    tube([(x,254,338,98),(x,252,595,106),(x,175,810,81),(x,36,904,48)],edge,7)
                    point((x,91,863),(x,0,981),61,'9ab6bb')
            else:
                with b.at((0,0,0),(0,0,0)):
                    lat([(0,318,539,316),(134,467,708,313),(245,380,580,201),(364,236,256,90)],[edge,'71888b',iron],8)
                    for j in [-1,1]:petal((0,246,372),(j*248,94,775),81,brass,gold)
        for j in range(3):
            petal((385,661,288*t),(685+j*49,981+j*73,310*t+315-j*273),114,green,leaf)
        petal((57,2680,-177),(671,2960,-331),201,leaf,bud)
        with dist():
            tube([(0,2780,0,425),(290,1700,-458*t,298),(411,280,279*t,319)],iron,6)
            box((407,170,270*t+193),(1028,324,924),brass if f else edge)
            gem((563,2580,0),315,brass,n=4)
            if f:
                for j in range(-1,2):point((401+307*j,221,832),(401+307*j,5,1280),140,edge,n=4)

def check(names):
    from mathutils.bvhtree import BVHTree
    import itertools
    for n in names:
        if n not in masters:continue
        raw={}
        for k in manifest[n]:
            raw[k]=np.vstack([a['POSITION'][i] for node,a,i in read(label(n)+'_'+k) if node!='far'])
        log={}
        for mode in ('rest','wind','blow','stagger','sweep'):
            for u in ([1] if mode=='rest' else np.linspace(.1,1,10)):
                models={}; piv={}
                for q,p,R in pose(n,mode,u):
                    t=raw[q]@R.T+p
                    piv[q]=p
                    models[q]=t,BVHTree.FromPolygons(t.reshape(-1,3).tolist(),np.arange(t.size//3).reshape(-1,3).tolist(),all_triangles=True)
                    if t[...,1].min()<-.001:
                        key=(q,'floor')
                        log[key]=max(log.get(key,(0,)),(round(float(-t[...,1].min()),3),mode,round(float(u),1)))
                for a,d in itertools.combinations(models,2):
                    t,A=models[a];v,D=models[d]
                    pairs=A.overlap(D)
                    if not pairs:continue
                    if a=='body':
                        away=np.linalg.norm(v[np.unique(np.array(pairs)[:,1])].mean(1)-piv[d],axis=1).max()
                    else:away=99
                    key=(a,d)
                    log[key]=max(log.get(key,(0,)),(round(float(away),3),mode,round(float(u),1),len(pairs)))
        print('Contacts',n,log,flush=True)

# The three head sockets sit directly on top of the hood.
def base(c,w=225):
    lat([(119,146,187,-14),(135,167,221,-14),(177,172,218,-14),(188,168,214,-14),(261,161,208,-14),(271,w,w+20,-14),(287,w,w+20,-14),(301,w-21,w-1,-14)],[ink,c,gold,c,gold,copper,gold],16)
    b.M[1,3]=.091
    for j in range(10):
        with b.at(r=(0,j*36,0)):
            jewel(0,127,214-45*(sin(j*pi/5)**2)-14*cos(j*pi/5),31,43,15,brass,gold)
def note():
    part('')
    base(wine,192)
    lat([(198,151),(216,178),(243,209),(272,203),(280,165),(249,121)],[terra,copper,gold,pale,navy],16)
    for i in range(10):
        with b.at(r=(0,36*i,0)):
            jewel(0,252,191,47,82 if i%2 else 112,21,gold,pale)
            jewel(0,252,209,24,42,12,blue,sky)
    icefire((0,251,0),.53)
def glass():
    part('')
    base(cobalt,268)
    with b.at((0,319,-7),(0,0,-90)):
        for s in S:
            with b.at(k=(1,s,1)):
                lat([(0,16),(31,24),(95,81),(142,104),(192,97)],[ice,glassblue,sky,'49879f'],12,P,smooth=True)
                lat([(180,105),(185,125),(196,133),(221,133),(231,119),(237,104)],[terra,gold,cobalt,copper,gold],14)
                # Horizontally settled luminous sand with a level top
                for a in (0,180):
                    with b.at(k=(1,1,1 if a==0 else -1)):
                        rows=[(0,20),(36,34),(101,96),(149,112),(183,109)]
                        for (y,r),(u,h) in zip(rows,rows[1:]):
                            def f(v,d,j):return (d*sin(j*pi/10),v,d*cos(j*pi/10))
                            b.poly([f(y,r,i) for i in range(6)]+[f(u,h,i) for i in range(6)],[(i,i+1,i+7,i+6) for i in range(5)],P,sun,emit=1.07)
        for a in [0,120,240]:
            with b.at(r=(0,a,0)):rod((0,-190,118),(0,190,118),10,gold,n=6)
        band(0,37,38,brass,9)
    for s in S:
        with b.at((s*237,319,-7),(0,90*s,0)):
            disc(O,77,9,cobalt,10)
            jewel(0,0,7,39,72,17,pale,gold)
    jewel(0,120,207,52,61,25,copper,gold)
    jewel(0,120,228,28,39,17,sky,ice)
def bloom():
    part('')
    base(bottle,203)
    # cutaway bell, a painted back with a pale glass rim
    for j in range(8):
        a=pi*j/8
        z=[(208,184),(410,184),(487,155),(535,80),(551,14)]
        v=[(cos(t)*r,y,-sin(t)*r) for y,r in z for t in (a,a+pi/8)]
        b.poly(v,[f for i in range(0,8,2) for f in [(i,i+2,i+3,i+1),(i+1,i+3,i+2,i)]],P,'87c1cf' if j%7==0 else '5693a6',orient=False)
    for s in S:
        with mirror(s):
            line([(184,203,0),(184,404,0),(157,483,0),(80,542,0),(0,550,0)],14,ice,6,P)
            line([(122,203,137),(122,404,137),(106,477,117),(50,535,68),(0,550,0)],7,white,5,P,.31)
            petal((0,213,45),(151,336,61),49,bud,green)
            for x,y,z,w in [(127,429,131,17),(118,321,133,14),(113,372,137,9),(165,469,10,12)]:
                gem((x,y+s*42,z),(w,w*1.45,w),ice,.57,6)
    for j in range(7):
        with b.at(r=(0,114+22*j,0)):
            gem((0,251+31*((2*j)%6),185),(12,19,13),ice,.48,6)
    band(213,195,33,brass)
    tube([(0,196,26,19),(-21,276,51,15),(0,389,70,12)],leaf,7)
    flower((0,389,70),.61,(-4,0,10))
    lat([(539,57),(566,39),(598,59),(620,38),(633,8)],[brass,bottle,brass,gold],10)
def eyes(x,y,z,w,c=ink,r=0):
    for s in S:
        with mirror(s),b.at((x,y,z),(0,r,-9)):
            ball(O,(w,1.35*w,.57*w),c,8,4)
            gem((-w*.21,w*.41,w*.57),w*.31,white,.59,5)
def chorister():
    part('body',(0,143,0))
    lat([(68,142,115),(92,165,128),(125,163,123),(227,117,92),(270,112,88)],[ink,gold,cobalt,navy],12,W)
    lat([(185,117,103),(211,152,127),(266,163,132),(285,101,94)],[gold,wine,copper],12)
    with dist():lat([(61,159,119),(219,138,114),(282,121,99)],[cobalt,wine],6)
    part('head',(0,264,4))
    lat([(235,69,62,19),(262,129,118,21),(331,162,135,15),(427,158,134),(466,110,93)],[navy,blue,navy,ink],12,P,smooth=True)
    eyes(68,371,134,27,ink,20)
    for s in S:
        with mirror(s):
            tube([(31,404,134,6),(51,426,135,17),(103,418,113,13),(143,421,85,0)],ice,5,P)
            for j in range(2):point((108+j*28,349,101-j*41),(74+j*38,236+j*33,137-j*32),41,ice,n=5)
    for z,w,h,c,e in [(155,46,53,ink,0),(163,31,41,flame,.93)]:
        ball((0,314,z),(w,h,14),c,9,4,P,e)
    lat([(413,154,139),(436,183,157),(464,175,155),(511,136,133),(549,67,70,0,-35),(558,24,26,0,-61)],[gold,'a3183b',wine,'a92743',wine],12,W)
    jewel(0,454,159,43,52,17,gold,pale)
    gem((-61,555,0),44,ice,.34,7)
    for j in range(1,12):
        with b.at(r=(0,30*j,0)):
            jewel(0,448,156+19*abs(sin(j*pi/6)),23,34,11,gold,pale)
            if j%2==0:point((0,421,155),(0,370,160),17,ice,n=5)
    with dist():
        lat([(234,98,91),(325,164,144),(439,171,142),(556,69,76)], [ice,navy,wine],6)
        gem((0,317,161),(39,49,13),flame,1.2,4)
        for s in S:gem((66*s,374,140),(29,38,19),ink,n=4)
    for s in S:
        part('leg_'+side(s),(s*64,102,0))
        with mirror(s),b.at((64,0,0)):
            lat([(0,54,89,21),(20,65,107,27),(49,62,92,21),(72,48,54),(114,44,47)],[ink,brown,navy,navy],7)
            with dist():box((0,49,21),(109,98,159),brown)
        part('arm_'+side(s),(s*127,212,0))
        with mirror(s):
            tube([(124,211,0,54),(167,158,79,54),(169,167,157,47)],blue,7,W)
            ball((168,155,198),(48,53,47),wine,8,5)
            ball((141,171,227),(22,30,23),wine,7,4)
            with dist():gem((155,158,176),(50,58,71),wine,n=4)
        if s==1:
            with b.at((0,153,210),(-12,0,0)):
                box(O,(333,204,15),ivory,6,P)
                for y in [-100,100]:rod((-182,y,0),(182,y,0),17,sand,n=7,l=P)
                with b.detail():
                    for y in [-43,-16,11,38]:box((0,y,10),(257,5,3),brown)
                    for i in range(5):
                        with b.at((-105+51*i,[-23,15,0,-29,16][i],14)):
                            disc(O,13,6,ink,6)
                            box((10,21,0),(6,42,6),ink)
                            box((20,41,0),(21,8,6),ink,r=(0,0,-24))
                with dist():
                    box(O,(333,204,19),ivory)
                    for y in [-43,0,43]:box((0,y,13),(241,10,4),brown)
def minute():
    part('body')
    lat([(-158,84),(-141,113),(-91,107),(-19,27),(19,27),(98,105),(148,110),(159,82)],['5696a8',glassblue,glassblue,gold,glassblue,sky,glassblue],12,P,smooth=True)
    for s in S:
        with b.at(k=(1,s,1)):
            lat([(141,111),(151,146),(166,151),(187,142),(196,121),(204,92)],[copper,gold,indigo,gold,copper],12)
            with b.detail():
                for j in range(10):
                    with b.at(r=(0,j*36,0)):
                        jewel(0,175,148,13,21,7,pale,gold)
    lat([(-151,113),(-124,118),(-104,108),(-83,73,64,39),(-65,6,5,69)], [sand,gold,pale,sun],12,P,.67)
    rod((0,-86,88),(0,66,82),8,sun,n=6,e=1.18)
    for s in S:
        with mirror(s):
            line([(114,-146,0),(127,-46,0),(127,36,0),(114,158,0)],13,copper)
            with b.at((71,98,88),(0,19,0)):
                disc(O,56,44,indigo,10)
                disc((0,0,22),51,14,gold,10)
                disc((0,0,29),42,14,white,10,P,.57)
                ball((10,0,37),(24,36,11),ink,7,4)
                gem((5,14,47),9,white,.72)
    jewel(0,53,116,27,33,28,gold,pale)
    for s in S:
        with mirror(s):
            tube([(30,131,134,4),(65,165,128,12),(132,177,74,3)],indigo,6)
            with dist():gem((69,101,92),(43,51,36),white,.5)
    for j in range(4):
        with b.at((0,0,0),(0,90*j,0)):
            jewel(0,4,27,14,36,14,pale,copper)
    hoop((0,244,0),42,13,gold,12,5)
    with dist():
        lat([(-199,126),(-115,117),(0,23),(113,111),(192,148)],[gold,sun,sky,copper],7)
    for s in S:
        part('arm_'+side(s),(128*s,34,0))
        with mirror(s),b.at((128,34,0),(0,0,-11)):
            for i in range(3):
                with b.at((0,-i*11,-i*13),(0,0,33-i*25),1-.14*i):
                    cut([(-9,-3),(82,-49),(157,-34),(247,49),(154,30),(53,41)],0,25,white,glassblue,F)
                    with b.detail():jewel(117,-5,23,67,12,6,pale,gold)
            roundel(O,59,cobalt)
            with dist():
                gem(O,(89,75,58),gold,n=4)
                cut([(-39,0),(131,-92),(219,0),(166,138),(58,69)],0,36,white)
def sprout():
    global b
    part('body',(0,202,0))
    lat([(111,113,142),(125,155,171),(154,153,175),(296,152,169),(319,167,180),(334,143,143)], [iron,brass,bottle,brass,gold],12,sq=.78)
    with dist():lat([(109,130,178),(313,160,173)],bottle,7)
    part('head',(0,321,3))
    lat([(309,138,147),(344,145,152),(374,103,98),(382,64,62)],[bottle,green,brass],12)
    tube([(0,370,0,29),(6,456,-8,13),(-17,499,-16,12)],green,7,K)
    petal((1,421,0),(173,537,24),55,leaf,bud)
    petal((-9,471,0),(-166,600,14),68,bud,leaf)
    flower((-4,396,103),.265,(0,0,0),True)
    with dist():
        gem((0,317,0),(154,77,170),green,0,5)
        for s in S:petal((0,371,0),(151*s,567,0),53,bud,leaf)
    part('tail',(0,236,-137))
    tube([(0,140,-121,27),(0,130,-227,28),(0,183,-294,28),(0,302,-298,29),(0,337,-251,24),(0,314,-136,24)],iron,8)
    rod((0,185,-298),(0,289,-298),37,brass,n=9)
    with dist():tube([(0,151,-117,27),(0,152,-263,27),(0,314,-263,27),(0,314,-118,27)],iron,4)
    for s in S:
        for f in S:
            z=96*f
            part('leg_'+('f' if f>0 else 'b')+side(s),(s*92,123,z))
            with mirror(s),b.at((92,0,z)):
                lat([(0,51,57,12),(24,63,72,13),(62,45,48,0,14),(97,32,33,0,22),(151,46,43)],[bark,brown,wood,bark],7,K)
                with b.detail():
                    for u in S:
                        point((u*19,34,44),(u*36,5,102),21,wood,K,n=5)
                    petal((44,46,10),(82,104,53),22,bud,leaf)
                with dist():box((0,66,12),(85,132,109),brown)
    b=parts['body'][0]
    tube([(0,198,121,58),(0,207,201,46),(0,237,277,38),(0,258,318,48)],green,9)
    with b.at((0,258,318),(55,0,0)):
        lat([(-24,44),(14,72),(36,76),(46,64)],[brass,bottle,gold],10)
        for j in range(6):
            with b.at(r=(0,60*j,0)):rod((0,46,38),(0,50,38),9,ink,n=5)
    eyes(84,255,159,29,ink,20)
    for s in S:
        with mirror(s):
            with b.at((151,223,-12),(0,90,0)):
                flower(O,.226,(0,0,0),True)
                petal((-11,1,0),(-84,-47,0),23,bud,leaf)
                petal((14,6,0),(74,46,0),18,bud,leaf)
            with dist():gem((84,247,155),(28,31,17),ink,n=4)
    with dist():rod((0,204,144),(0,317,341),53,green,n=5)
def rewards():
    groups=[]
    for h,p in zip(hats,pets):
        for a in (-22,90,158):
            g=list(model('hero',a))+list(model(h,a,(0,1.58,0)))
            v,n,c,u,i=assemble(g)
            i=i[(v[i,1]>1.36).all(1)]
            idx,inv=np.unique(i,return_inverse=True)
            groups.append(([(v[idx],n[idx],c[idx],u[idx],inv.reshape(-1,3))],6))
        for a in (-26,122):
            groups.append((model(p,a),9))
    shoot('rewards',groups,5,382,392)
    for night in (False,True):
        g=[]
        for j,(h,p) in enumerate(zip(hats,pets)):
            a=19 if night else -23
            x=(j-1)*1.63
            g.extend(model('hero',a,(x,0,0)));g.extend(model(h,a,(x,1.58,0)))
            g.extend(model(p,a,(x+.78,.55 if j==1 else 0,.13)))
        shoot('lineup_rewards'+('_night' if night else ''),[(g,4)],1,1740,815,night,.94)

def combat(name):
    from PIL import Image,ImageFilter
    from mathutils import Vector
    w=400
    board=Image.new('RGB',(6*w,3*w),'#101729')
    sc.render.resolution_x=sc.render.resolution_y=w-3
    sc.render.filepath=str(CACHE/'combat.png')
    cam.data.type='PERSP'
    for j,mode in enumerate(['wind','blow','stagger']):
        yaw=([43,-36,64] if name=='gardener' else [27,-31,39])[j]
        batch=assemble(list(model(name,yaw,mode=mode)))
        v=batch[0];ob=studio_model('Fight',*batch)
        for k,d in enumerate((5,10,25)):
            eye=np.array([0,1.8,v[:,2].max()+d])
            # Fit near and distant poses with lens shift, never change the eye height.
            c=(v.min(0)+v.max(0))/2
            direction=norm(c-eye)
            right=norm(np.cross(direction,(0,1,0)))
            up=np.cross(right,direction)
            xy=((v-eye)@np.array([right,up]).T)/((v-eye)@direction)[:,None]
            span=max(np.ptp(xy,axis=0).max()*1.13,[.86,.59,.398][k])
            cam.location=eye[[0,2,1]]*[1,-1,1]
            cam.rotation_euler=Vector(direction[[0,2,1]]*[1,-1,1]).to_track_quat('-Z','Y').to_euler()
            cam.data.lens=cam.data.sensor_width/span
            cam.data.shift_x,cam.data.shift_y=(xy.min(0)+xy.max(0))*.5/span
            for night in (False,True):
                bg.inputs[0].default_value=(.083,.123,.314,1) if night else (.57,.71,1,1)
                bg.inputs[1].default_value=.37 if night else .62
                key.energy=.66 if night else 3.28;key.color=(.44,.66,1) if night else (1,.85,.69)
                rim.energy=1.45 if night else 4;fill.energy=.28 if night else .89
                bpy.ops.render.render(write_still=True)
                im=Image.open(sc.render.filepath).convert('RGBA')
                a=Image.new('RGB',im.size,(18,24,46) if night else (99,120,149))
                a.paste(im,(0,0),im)
                if night:
                    light=Image.fromarray(np.uint8(np.maximum(np.float32(a)-122,0))).filter(ImageFilter.GaussianBlur(7))
                    a=Image.fromarray(np.uint8(np.minimum(np.float32(a)+np.float32(light)*.71,255)))
                board.paste(a,((k+3*night)*w,j*w))
        me=ob.data;bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(me)
    board.save(PIC/(name+'_combat.png'))
    cam.data.shift_x=cam.data.shift_y=0;cam.data.type='ORTHO'
def review(choices):
    for n in choices:
        if n in masters and 'review' in args:combat(n)
    if len(choices)==9:
        for lod in ('near','far','horizon'):
            g=[]
            for n,x,a in zip(masters,(-7.8,1.3,8.6),(16,14,-46)):
                g+=list(model(n,a,(x,0,0),lod=lod))
            g+=list(model('hero',-32,(4.07,0,1)))
            shoot('lineup_'+lod,[(g,6)],1,2320,922,False,.95)
        shoot('sweep',[(model(n,-25,mode='sweep'),0) for n in masters],3,644,629,True)
        shoot('companions_far',[(model(n,-25,lod='far'),7) for n in pets],3,370,355)

def audit(names):
    # Read accessor data back from GLBs, including the far and detail nodes.
    from mathutils.bvhtree import BVHTree
    layers=set();total=0
    for name in names:
        for tag,cost in table[name]['parts'].items():
            path=label(name)+('_'+tag if tag and name not in hats else '')
            actual=[0,0,0]
            for node,d,i in read(path):
                actual[['mesh','det','far'].index(node)]+=len(i)
                p=d['POSITION'];n=d['NORMAL'];tex=d['TEXCOORD_1'];c=d['COLOR_0']
                assert set(d)=={'POSITION','NORMAL','COLOR_0','TEXCOORD_0','TEXCOORD_1'}
                assert all(np.isfinite(v).all() for v in d.values())
                assert c[:,:3].max()<=191 and tex[:,0].min()>0 and tex[:,1].max()<=2.4
                assert (tex[:,0]==np.floor(tex[:,0])).all()
                layers.update(int(x) for x in np.unique(tex[:,0]))
                t=p[i].astype(float)
                f=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
                bad=np.linalg.norm(f,axis=1)<1e-11
                inv=(f*n[i].mean(1)).sum(1)<-1e-9
                assert not (bad.any() or inv.any()),(path,node,bad.sum(),inv.sum())
                assert np.min(np.linalg.norm(n,axis=1))>.95,path
            assert actual==cost,(path,actual,cost)
            total+=1
        if name in hats:
            def obj(n,off):
                v,_,_,_,i=assemble(list(model(n,0,off)))
                return v,i,BVHTree.FromPolygons(v.tolist(),i.tolist(),all_triangles=True)
            a,f,t=obj('hero',O);v,i,h=obj(name,(0,1.58,0))
            touch=t.overlap(h)
            print('Fit',name,len(touch),'hood triangles at',np.round(a[f[[x for x,y in touch]]].mean(1).mean(0),3) if touch else '-')
    print('Verified GLBs',total,'layers',sorted(layers),flush=True)

def workshop():
    """Editable near models. Map game XYZ to Blender X,-Z,Y once, at import."""
    from mathutils import Vector
    setup()
    bg.inputs[0].default_value=(.47,.62,.94,1);bg.inputs[1].default_value=.62
    key.energy=3.28;rim.energy=4;fill.energy=.89
    cam.data.ortho_scale=27
    cam.location=(0,-40,11.4)
    cam.rotation_euler=(Vector((0,0,3.45))-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=2420;sc.render.resolution_y=1070
    sc.render.film_transparent=False
    sc.render.filepath='//pictures/workshop.png'
    def root(n,x,y,z,angle):
        ob=bpy.data.objects.new(n,None);sc.collection.objects.link(ob)
        ob.empty_display_size=.2
        ob.location=(x,-z,y);ob.rotation_euler.z=radians(angle)
        return ob
    for j,n in enumerate(masters):
        for creature,x,z,y,a in [(n,[-8.45,.55,8.35][j],0,0,[15,14,-43][j]),
                                   (list(pets)[j],[-5.2,2.74,10.89][j],3.54,.55 if j==1 else 0,-20)]:
            parent=root(creature,x,y,z,a)
            piv=manifest[creature]
            if creature in pets:piv={k:d['origin'] for k,d in piv['parts'].items() if k!='all'}
            for q,p in piv.items():
                tag=label(creature)+'_'+q
                ob=studio_model(tag,*assemble(list(item(tag))))
                ob.parent=parent;ob.location=(p[0],-p[2],p[1])
        h=hats[j];parent=root(h,[-6.13,1.94,10.12][j],0,3.38,-16)
        ob=studio_model('Fitting',*assemble(list(item('hero'))));ob.parent=parent
        ob=studio_model(label(h),*assemble(list(item(label(h)))));ob.parent=parent;ob.location.z=1.58
    bpy.ops.mesh.primitive_plane_add(size=160,location=(0,0,-.004))
    mat=bpy.data.materials.new('Slate');mat.use_nodes=True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.146,.204,.298,1)
    bpy.context.object.data.materials.append(mat)
    bpy.ops.object.select_all(action='DESELECT')
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active;space.region_3d.view_perspective='CAMERA'
            space.overlay.show_overlays=False;space.shading.color_type='VERTEX'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Masters.blend'),compress=True)
    bpy.ops.render.render(write_still=True)
main()

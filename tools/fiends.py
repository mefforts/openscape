"""Western island adversaries. Blender -b --factory-startup --python-exit-code 1
--python fiends.py [-- review] . Optional individual names, motion, turn, play,
lineup, quick (proof quality), reuse (do not overwrite models).
"""
import os,sys,runpy,json,struct,itertools
sys.dont_write_bytecode=True
H=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,H)
from math import sin,cos,pi,radians
import numpy as np
from contextlib import contextmanager
from kit import B,GAME,rot,norm
import foes as f
from foes import box,rod,shell,gem,loop,mirror,split_arm,split_leg,count,blade
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
limits=dict(imp=3500,gnasher=4500,brute=6500,gazer=3500,tyrant=24000,
            cinder=4000,magma=6500,whirl=3500,kilnlord=26000)
height=dict(zip(limits,[1.4,1.6,4,1.6,9,2.4,4.4,1.8,11]))
lords=('tyrant','kilnlord')
air=('gazer','whirl')
O=(0,0,0)
signs=(-1,1)
P='paint'; M='brushed'
ink='160f22'; night='292039'; plum='533465'; lilac='93659e'; grape='862d78'; rose='db507d'
bone='ffe6ba'; horn='bf825e'; brass='cb7839'; gold='ffc456'; acid='85ff24'; lime='e5ff74'; jade='18bc68'
coal='161a29'; rock='303446'; slate='50566a'; ash='8a8691'; glass='204163'; blue='349cdb'; ice='91faff'
rust='aa3024'; lava='ff4811'; hot='ff920e'; white='fff19b'
pivots={};meshes={};solid={};totals={};sizes={}
def start(name):
    global who,whole,light
    who=name;whole=B();pivots[name]={}
    light=ice if name=='whirl' else hot if name in ('kilnlord','magma','cinder') else acid
def export(tag):
    name='fo_'+who+'_'+tag
    totals[name]=tuple(count(k) for k in (b.k,b.detv,b.farv))
    ds=b.k['s']+b.detv.get('s',[])
    meshes[who,tag]=np.concatenate([d['p'] for d in ds])
    solid[who,tag]=np.concatenate([d['p'][d['u2'][:,0,1]<1.] for d in ds])
    sizes[name]=np.ptp(meshes[who,tag].reshape(-1,3),axis=0)
    if 'reuse' not in args:
        b.save(name,.098*height[who],6 if 'quick' in args else 16,ground=tag.startswith('leg') or tag=='all')
@contextmanager
def part(tag,pivot):
    global b
    b=f.b=B(71);pivots[who][tag]=pivot
    with b.at(-np.array(pivot)):
        with b.at(k=(dict(gazer=.9435,whirl=.9641).get(who,1.),1,1)):yield
    for ds in b.farv.values():
        whole.k.setdefault('s',[]).extend(dict(d,p=d['p']+pivot,c=d['c'].copy()) for d in ds)
    export(tag)
def finish():
    global b
    b=f.b=whole
    dims=np.concatenate([meshes[who,k]+p for k,p in pivots[who].items()]).reshape(-1,3)
    costs=np.sum([totals['fo_'+who+'_'+k] for k in pivots[who]],axis=0)
    print('TOTAL',who,costs[:2].sum(),costs,'bounds',dims.min(0).round(3),dims.max(0).round(3),flush=True)
    horizon()
    export('all')
def joint(p,w):gem(p,w,light,1.38,6,P)
def circ(N,a=0):
    for i in range(N):yield i,a+360*i/N
def bead(p,w,c,e=0,n=8,l=P):
    x,y,z=p
    if np.isscalar(w):w=(w,w,w)
    shell([(y+w[1]*i,w[0]*r,w[2]*r,x,z) for i,r in [(-1,.21),(-.66,.76),(0,1),(.66,.76),(1,.21)]],c,n,l,e=e)
def disk(p,r,t,c,n=8,e=0):
    x,y,z=p;rod((x,y,z-t*.5),(x,y,z+t*.5),r,c,n=n,e=e)
# Parallel transport along a spline, with per-section colour and true pointed ends.
def curl(rows,c,n=6,e=0,l=M,cap=True):
    q=np.array([a[:3] for a in rows],float)
    tang=norm(np.diff(q,axis=0))
    axes=[tang[0],*norm(tang[1:]+tang[:-1]),tang[-1]]
    x=np.eye(3)[np.argmin(abs(axes[0]))]
    t=np.arange(n)*2*pi/n
    rings=[]
    for a,w,d in zip(q,rows,axes):
        x=norm(x-d*(x@d))
        rings.append(a+np.outer(np.cos(t)*w[3],x)+np.outer(np.sin(t)*w[-1],np.cross(d,x)))
    for i,(u,v) in enumerate(zip(rings,rings[1:])):
        tri=[]
        for j in range(n):
            k=(j+1)%n
            if rows[i][3]:tri.append([u[j],u[k],v[j]])
            if rows[i+1][3]:tri.append([v[j],u[k],v[k]])
        if cap and i==0 and rows[0][3]:tri.extend(u[[0,j+1,j]] for j in range(1,n-1))
        if cap and i==len(rows)-2 and rows[-1][3]:tri.extend(v[[0,j,j+1]] for j in range(1,n-1))
        b.tri(tri,None,None,l,c if isinstance(c,str) else c[i],emit=e)
def spike(p,q,r,c=bone,n=5,e=0):
    curl([(*p,r),(*q,0)],c,n,e)
def plate(prof,z,t,c,edge=None,bev=.14,e=0,l=M):
    # Bevel a convex outline. Positive Z faces the player.
    p=np.array(prof,float);n=len(p)
    if np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))<0:p=p[::-1]
    a=np.c_[p,np.full(n,z-t/2)];d=a+[0,0,t*(.69 if edge else 1.)]
    faces=[a[[0,j+1,j]] for j in range(1,n-1)]
    for j in range(n):
        k=(j+1)%n;faces.extend([[a[j],a[k],d[j]],[a[k],d[k],d[j]]])
    if edge:
        v=d+(d.mean(0)-d)*bev+[0,0,t*.31]
        rim=[]
        for j in range(n):
            k=(j+1)%n;rim.extend([[d[j],d[k],v[j]],[d[k],v[k],v[j]]])
        b.tri(rim,None,None,l,edge,emit=e);d=v
    faces.extend(d[[0,j,j+1]] for j in range(1,n-1))
    b.tri(faces,None,None,l,c,emit=e)
def scale(p,w,h,c,edge,t):
    x,y,z=p
    plate([(x+w*u,y+h*v) for u,v in [(-1,.31),(-.62,.9),(.62,.9),(1,.31),(.73,-.36),(0,-1),(-.73,-.36)]],z,t,c,edge)
def flame(p,r,h,green=False,n=6):
    cols=[jade,acid,lime] if green else [lava,hot,white]
    with b.at(p,k=(r,h,r)):
        curl([(0,0,0,.32),(.05,.24,0,1),(-.26,.53,0,.61),(.24,.78,0,.29),(.04,1,0,0)],[cols[i] for i in (1,0,0,1)],n,1.12,P)
        curl([(0,.03,.35,.2),(.08,.26,.6,.53),(-.2,.48,.52,.19),(.07,.65,.33,0)],[cols[2],cols[2],cols[1]],5,1.62,P)
        for s in signs:
            curl([(.52*s,.1,0,.14),(s,.36,.05,.34),(.87*s,.51,.08,.17),(s*1.24,.62+.16*s,0,0)],cols[1],4,1.32,P)
def tinybody(y,a,w,c,accent):
    shell([(y,w*.64,w*.49),(y+(a-y)*.36,w*.54,w*.46),(a,w,w*.62),(a+w*.34,w*.57,w*.42)],[c,accent,c],6)
    gem((0,a-.28*w,.59*w),(.35*w,.55*w,.13*w),light,1.25)
def imp():
    start('imp')
    with part('body',(0,.47,0)):
        shell([(.46,.102,.088),(.51,.145,.115),(.61,.113,.09),(.72,.165,.11),(.765,.131,.10)],[night,grape,plum,rose],8)
        shell([(.487,.135,.11),(.504,.148,.123),(.55,.142,.12)],[brass,ink],8)
        gem((0,.529,.127),(.046,.036,.02),gold)
        # Pilfered warning light, with a cage of brass and a swinging bow
        with b.at((0,.636,.126),(-8,0,0)):
            shell([(-.082,.073,.07),(-.05,.092,.092),(.043,.099,.099),(.071,.086,.086)],[brass,acid,gold],6,e=.76)
            for i,a in circ(6):
                with b.at(r=(0,a,0)):box((0,0,.093),(.012,.113,.014),brass)
            shell([(.058,.114,.114),(.071,.115,.115),(.091,.046,.046)],[gold,night],6)
            loop((0,.108,0),.035,.007,gold,8,3)
        for s in signs:
            with mirror(s):
                joint((.207,.703,0),(.104,.037,.04))
                joint((.085,.449,0),(.04,.061,.044))
                curl([(.035,.692,-.051,.039),(.087,.689,-.17,.042),(.173,.728,-.29,.026)],[night,brass],6)
                with b.at((0,0,-.21),(0,24,0)):
                    for u,v,w in [((.09,.66),(.41,.89),(.34,.607)),((.41,.89),(.34,.607),(.54,.67)),((.41,.89),(.54,.67),(.687,.713))]:
                        plate([u,v,w],0,.022,grape)
                    curl([(.08,.65,0,.027),(.397,.887,0,.041),(.572,.858,0,.022),(.692,.704,0,0)],night,5)
                    spike((.401,.893,0),(.529,.963,0),.036)
                    spike((.396,.88,.01),(.327,.56,.012),.019,plum)
                    spike((.413,.885,0),(.549,.648,.012),.015,lilac)
                    spike((.345,.609,0),(.536,.667,0),.018,rose)
        loop((0,.632,.228),.039,.008,brass,8)
        gem((0,.631,.23),(.015,.031,.013),lime,1.5)
        joint((0,.787,.04),(.071,.059,.055))
        curl([(0,.5,-.068,.026),(.113,.386,-.25,.023),(.346,.348,-.32,.018),(.415,.492,-.352,.012)],grape,5)
        spike((.407,.457,-.35),(.413,.584,-.36),.051,rose,4)
        with b.far():
            tinybody(.45,.717,.163,plum,night)
            gem((0,.622,.142),.107,acid,1)
            for s in signs:
                with mirror(s):plate([(.078,.64),(.434,.919),(.65,.712),(.315,.596)],-.35,.035,grape)
    with part('head',(0,.813,.049)):
        with b.at((0,0,.054)):
            shell([(.805,.074,.075,0,.046),(.857,.155,.142,0,.03),(.985,.242,.18),(1.101,.206,.155),(1.158,.12,.102)],[grape,plum,grape,plum],10,P)
            for s in signs:
                with mirror(s):
                    with b.at((0,0,-.051),(0,37,0)):
                        plate([(.123,1.061),(.614,1.223),(.369,1.006),(.19,.922)],-.036,.089,rose,plum,.29)
                        plate([(.237,1.044),(.528,1.16),(.334,1.026),(.219,.979)],.013,.012,grape)
                    curl([(.12,1.068,0,.083),(.204,1.175,-.02,.072),(.224,1.281,-.05,.047),(.176,1.4,-.02,0)],[ink,horn,bone],7)
                    with b.at((0,0,-.051),(0,37,0)):
                        loop((.333,.989,.013),.044,.01,gold,8)
                        gem((.333,.945,.013),(.013,.029,.012),acid,1.15)
                    with b.at((.098,.992,.156),(0,23,17)):
                        bead(O,(.099,.071,.029),ink,0,7)
                        bead((0,-.004,.021),(.072,.048,.019),lime,1.1,7)
                        gem((-.016,.002,.042),(.013,.045,.005),ink)
                        plate([(-.09,.006),(.107,.043),(.041,.078),(-.069,.034)],.052,.018,night)
                    with b.at((0,0,.19),(0,22,0)):
                        plate([(0,.84),(0,.908),(.181,.95),(.109,.871)],0,.025,ink)
                        for j in range(4):
                            x=.022+.041*j;y=.905+.009*j
                            spike((x,y,.016),(x-.005,y-[.044,.032,.067,.027][j],.02),.019,bone,4)
            for i in range(3):
                y=1.125-i*.092
                curl([(0,y,-.064,.062),(0,y+.045,-.184,.04),(0,y+.12,-.243,0)],[night,lilac],5)
            gem((0,.932,.205),(.038,.028,.042),rose)
        with b.far():
            shell([(.8,.094,.08,0,.074),(.997,.242,.196,0,.054),(1.145,.147,.12,0,.054)],grape,6)
            for s in signs:
                with mirror(s):
                    spike((.166,1.055,0),(.536,1.22,0),.103,rose,4)
                    curl([(.12,1.05,0,.083),(.217,1.23,0,.062),(.178,1.4,0,0)],bone,4)
                    gem((.092,1,.218),(.087,.048,.029),lime,1.25)
    for s in signs:
        with part(split_arm(s),(.296*s,.704,0)),mirror(s),b.at((.04,0,0)):
            curl([(.247,.719,0,.049),(.283,.58,-.012,.038),(.318,.457,.063,.059),(.316,.387,.089,.053)],[grape,plum,ink])
            with b.at((.319,.46,.064),(-20,0,12)):
                shell([(-.044,.062,.065),(.027,.072,.073),(.048,.065,.065)],[night,gold],6)
            gem((.31,.369,.104),(.078,.093,.073),grape,0,6)
            for j in range(3):
                gem((.32,.468+j*.019,.14),.009,gold)
                x=.258+.052*j
                curl([(x,.354,.123,.027),(x+.008,.282,.122,.017),(x-.022,.244+.014*j,.171,0)],[plum,bone],5)
            spike((.272,.38,.136),(.228,.32,.185),.027)
            with b.far():curl([(.25,.737,0,.054),(.321,.377,.105,.079),(.28,.235,.164,0)],plum,5)
        with part(split_leg(s),(.086*s,.422,0)),mirror(s):
            curl([(.087,.405,0,.045),(.124,.303,.054,.073),(.151,.144,-.032,.043),(.153,.079,0,.048)],[grape,plum,night])
            shell([(0,.087,.121,.157,.039),(.061,.085,.113,.157,.036),(.124,.049,.052,.153,0)],[ink,night],6)
            for j in signs:spike((.157+j*.043,.047,.118),(.153+j*.058,.007,.206),.037)
            gem((.127,.302,.129),(.022,.035,.012),gold)
            scale((.127,.287,.106),.057,.079,night,brass,.029)
            with b.far():shell([(0,.089,.137,.157,.042),(.129,.05,.064,.151,0),(.419,.067,.066,.088,0)],night,5)
    finish()

def pose(name,mode,u=1.):
    piv=pivots[name];hip=np.array(piv.get('body',O))
    out={}
    for k,p in piv.items():
        a=30*u if mode in ('strike','slam') else -30*u if mode=='lean' else 0
        R=rot(a);q=hip+R@(p-hip)
        s=1 if k.endswith('l') else -1
        if k.startswith('leg'):
            R=rot(0);q=np.array(p)
            if name=='gnasher' and mode=='run':
                R=rot(((-39 if '_f' in k else 41)+s*11)*u)
                q[1]+=.13*u+.067*sin(pi*u)
        elif k.startswith('arm'):
            if mode=='raised':R=rot(-175*u,0,6*s*u)
            if mode=='strike':R=R@rot(-55*u)
            if mode=='slam':R=R@rot(-175+120*u,0,6*s*(1-u))
            if mode=='sweep':R=rot(-92*u,((25 if name=="kilnlord" else 31) if s<0 else 49)*u)
            if mode=='cast':R=rot(((-12 if name=='tyrant' else -40) if s==1 else -128)*u,0,13*s*u)
        elif mode=='fly':
            R=rot(0,0,(360 if 'rotation' in args else 29)*u) if k=='ring' else rot(18*u if k=='veil' else 0,-9*u)
        elif mode=='run':
            q[1]+=.13*u+.067*sin(pi*u)
            if k=='tail':R=rot(14*u,-24*u)
            if k=='head':R=rot(9*u)
        out[k]=(q,R)
    return out
def check(name):
    from mathutils.bvhtree import BVHTree
    modes=['fly'] if name in air else ['run'] if name=='gnasher' else ['raised','strike','sweep','cast','lean','slam']
    for mode in ['rest']+modes:
        hits={}
        for u in ([1.] if mode=='rest' else np.linspace(0,1,13 if 'motion' in args else 4)[1:]):
            trees={}
            low=0.
            for k,(q,R) in pose(name,mode,u).items():
                low=min(low,(meshes[name,k]@R[1]).min()+q[1])
                v=solid[name,k].reshape(-1,3)@R.T+q
                trees[k]=BVHTree.FromPolygons(v.tolist(),np.arange(len(v)).reshape(-1,3).tolist(),all_triangles=True)
            if low<-.01:print('floor',name,mode,round(float(u),3),round(float(low),3))
            for a,c in itertools.combinations(trees,2):
                d=trees[a].overlap(trees[c])
                if d and (a,c) not in hits:
                    q,m=pose(name,mode,u)[c]
                    pts=solid[name,c][[j for i,j in d]]@m.T+q
                    hits[a,c]=(round(float(u),2),pts.mean((0,1)).round(2).tolist())
        if hits:print('contact',name,mode,hits,flush=True)

def audit():
    """Inspect actual GLB buffers, including the separate detail and distance nodes."""
    for name,parts in pivots.items():
        near,details,distant=np.sum([totals['fo_'+name+'_'+tag] for tag in parts],axis=0)
        proxy=totals['fo_'+name+'_all']
        assert near+details<=limits[name]
        assert proxy[0]==distant and sum(proxy)<=(1500 if name in lords else 400)
    buffers={}
    for filename,expect in totals.items():
        with open(os.path.join(GAME,'models',filename+'.glb'),'rb') as file:
            buf=file.read()
        assert struct.unpack_from('<4sII',buf)==(b'glTF',2,len(buf))
        h=struct.unpack_from('<I',buf,12)[0]
        gltf=json.loads(buf[20:20+h])
        def read(idx):
            a=gltf['accessors'][idx]
            v=gltf['bufferViews'][a['bufferView']]
            dt={5126:'<f4',5125:'<u4',5121:'u1'}[a['componentType']]
            offset=28+h+v['byteOffset']
            length=v['byteLength']
            return np.frombuffer(buf[offset:offset+length],dt).reshape(a['count'],-1)
        measured=dict(mesh=0,det=0,far=0)
        for obj in gltf['nodes']:
            assert set(obj)=={'name','mesh'} and 'skins' not in gltf
            for prim in gltf['meshes'][obj['mesh']]['primitives']:
                idx=read(prim['indices']).reshape(-1,3)
                att={k:read(j) for k,j in prim['attributes'].items()}
                assert all(np.isfinite(a).all() for a in att.values())
                assert np.linalg.norm(att['NORMAL'],axis=1).min()>.98,filename
                assert att['TEXCOORD_1'][:,1].max()<=2.4
                xyz=att['POSITION'][idx]
                normal=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
                assert (np.sum(normal*att['NORMAL'][idx].mean(axis=1),axis=1)>0).all(),filename
                buffers[filename,obj['name']]=xyz
                area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)
                assert area.min()>1.e-9,(filename,area.min())
                measured[obj['name']]+=len(idx)
        assert tuple(measured.values())==expect and measured["far"]>0
    # The assembled proxy must agree with all independently animated LODs
    # transformed back to the standing pose, down to the exporter's weld precision.
    for name,parts in pivots.items():
        base='fo_'+name+'_'
        restored=np.concatenate([buffers[base+k,'far']+p for k,p in parts.items()])
        assert np.max(np.abs(restored-buffers[base+'all','mesh']))<.00011,name
    print('CHECKED',len(totals),'rigid models and',len(pivots),'assemblies',flush=True)

def review():
    import bpy
    from mathutils import Vector,Matrix
    old=sys.argv;sys.argv=['preview.py','--']
    env=runpy.run_path(os.path.join(H,'preview.py'))
    sys.argv=old
    sc=env['S'];out=env['OUT']
    sc.render.use_persistent_data=True;sc.render.threads=12;sc.cycles.samples=2;sc.cycles.max_bounces=2
    sc.view_settings.look='AgX - Medium High Contrast'
    objects={};materials={}
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    def get(name,lod):
        if (name,lod) not in objects:
            bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models',name+'.glb'))
            for o in bpy.context.selected_objects:
                o.hide_render=True
                tag=o.name.split('.')[0]
                if tag not in ('mesh','det','far'):continue
                mesh=o.data
                key=mesh.color_attributes[0].name,mesh.uv_layers[1].name
                if key not in materials:
                    env['opt']['_col'],env['opt']['_uv']=key
                    materials[key]=env['material']('s')
                for sl in o.material_slots:sl.material=materials[key]
                objects[name,tag]=o
        return objects[name,lod]
    def obj(data):
        o=bpy.data.objects.new('studio',data);sc.collection.objects.link(o);return o
    cam=obj(bpy.data.cameras.new('cam'));sc.camera=cam
    sc.world=bpy.data.worlds.new('studio');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes['Background']
    key=obj(bpy.data.lights.new('key','SUN'));key.rotation_euler=(.91,0,-.72);key.data.angle=.16
    rim=obj(bpy.data.lights.new('rim','SUN'));rim.rotation_euler=(-1.26,0,-.76);rim.data.color=(.65,.88,1);rim.data.angle=.21
    bpy.ops.mesh.primitive_plane_add(size=440,location=(0,0,-.006))
    g=bpy.context.object;gm=bpy.data.materials.new('floor');gm.use_nodes=True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.092,.133,.19,1);g.data.materials.append(gm)
    T=np.array([[1,0,0],[0,0,-1],[0,1,0]])
    def place(name,x,ang,mode='rest',lod='full'):
        U=rot(0,ang)
        parts=pose(name,mode) if lod=='full' else {'all':(np.zeros(3),np.eye(3))}
        for k,(p,R) in parts.items():
            nm='fo_'+name+'_'+k
            mesh=get(nm,'far' if lod=='far' else 'mesh')
            for o in [mesh]+([objects[nm,'det']] if (nm,'det') in objects else []):
                cp=o.copy();sc.collection.objects.link(cp)
                cp.hide_render=False;cp.name='actor'
                cp.matrix_world=Matrix.Translation(Vector(T@(U@p+[x,0,0])))@Matrix(T@U@R@T.T).to_4x4()
    def post(x):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,0,.9))
        p=bpy.context.object;p.scale=(.19,.19,1.8);p.name='actor'
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,0,1.768))
        p=bpy.context.object;p.scale=(.41,.2,.064);p.name='actor'
    def snap(file,eye,target,width,w,h,ortho=False,night=False):
        bg.inputs[0].default_value=(.034,.062,.155,1) if night else (.45,.59,.88,1)
        bg.inputs[1].default_value=.32 if night else .71
        key.data.energy=.34 if night else 3.6;key.data.color=(.59,.71,1) if night else (1,.885,.71)
        rim.data.energy=.78 if night else 2.65
        sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=65 if 'quick' in args else 100
        cam.data.type='ORTHO' if ortho else 'PERSP'
        cam.data.ortho_scale=width;cam.data.lens=36*(Vector(target)-Vector(eye)).length/width
        cam.location=eye;cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.join(out,file+'.png')
        bpy.ops.render.render(write_still=True)
        for o in list(sc.objects):
            if o.name.startswith('actor'):bpy.data.objects.remove(o,do_unlink=True)
    for name in pivots:
        dog=name=='gnasher'
        h=height[name];mid=1.6 if name in air else h*(.65 if dog else .55)
        if set(args)&{'turn','review','front','back'}:
            d=h*dict(gnasher=2.68,tyrant=1.5,magma=1.46,kilnlord=1.48,gazer=1.32,whirl=1.18).get(name,1.23)
            for i,angles in enumerate([(0,-51 if dog else -34),(-90,157)]):
                if ('front' in args and i) or ('back' in args and not i):continue
                for x,a in zip((-.5*d,.5*d),angles):place(name,x,a)
                snap(name+('_back' if i else '_front'),(0,-5*h,mid+.69*h),(0,0,mid),2*d,1700 if name in lords else 1300,round((1700 if name in lords else 1300)*(1.61 if dog else 1.26)*h/(2*d)),True)
        if set(args)&{'play','review','action'} and ('retake' not in args or name in ('tyrant','cinder')):
            mode='run' if dog else 'fly' if name in air else 'cast' if name in ('tyrant','cinder','imp','kilnlord') else 'sweep'
            for dist in ([5] if 'action' in args else [5,10,25]):
                a=-53 if dog else (-47 if name=='kilnlord' else -40 if name=='brute' else 6 if name=='magma' else -23 if name=='tyrant' else -12)
                pts=np.concatenate([(meshes[name,k].reshape(-1,3)@R.T+p)@rot(0,a).T for k,(p,R) in pose(name,mode).items()])
                depth=dist+float(pts[:,2].max())
                Y=pts[:,1]-1.8;Z=depth-pts[:,2]
                angles=np.arctan2(Y,Z);t=(angles.min()+angles.max())*.5
                D=Z*cos(t)+Y*sin(t)
                size=max(np.max(abs(pts[:,0])/D),np.max(abs(Y*cos(t)-Z*sin(t))/D)*1.25)
                width=max(.85*dist,2.18*size*depth/cos(t))
                for night in ([False] if 'action' in args else [False,True]):
                    place(name,0,a,mode)
                    snap('%s_%02dm_%s'%(name,dist,'night' if night else 'day'),(0,-depth,1.8),(0,0,1.8+depth*np.tan(t)),width,640,512,False,night)
    if set(args)&{'lineup','review','far'}:
        # Use projected bounds including wing tips, tails and hammer faces.
        cast=[('tyrant',13),('brute',16),('gnasher',54),('imp',10),('gazer',14),
              ('post',0),('whirl',-12),('cinder',-16),('magma',-14),('kilnlord',-13)]
        for lod in (['far'] if 'far' in args else ['full','all','far','company']):
            layout=[];x=0
            for name,a in cast:
                if name=='post':lo,hi=-.17,.17
                elif name not in pivots or (lod=='company' and name in lords):continue
                else:
                    v=np.concatenate([(meshes[name,k].reshape(-1,3)+p)@rot(0,a)[0] for k,p in pivots[name].items()])
                    lo,hi=v.min(),v.max()
                layout.append((name,x-lo,a));x+=hi-lo+.44
            center=(x-.44)*.5
            for name,u,a in layout:
                if name=='post':post(u-center)
                else:place(name,u-center,a,lod='full' if lod=='company' else lod)
            sc.cycles.samples=4 if lod in ('full','company') else 2
            mid=2.21 if lod=='company' else 5.36
            w=dict(full=4000,company=2500,all=2350,far=1740)[lod]
            width=x+1.5
            snap('fiends_'+lod,(0,-72,mid+5),(0,0,mid),width,w,round(w*(2*mid+1.54)/width),True)

def main():
    for name in limits:
        if (set(args)&limits.keys() and name not in args):continue
        globals()[name]()
        check(name)
    audit()
    if 'stats' in args:
        for name,parts in pivots.items():
            for tag,p in [*parts.items(),('all',O)]:
                nm='fo_'+name+'_'+tag
                print("PART",nm,tuple(round(x,4) for x in p),sizes[nm].round(3),totals[nm],flush=True)
    if set(args)&{'review','front','back','turn','action','play','lineup','far'}:review()

def gnasher():
    start('gnasher')
    with part('body',(0,1.16,0)):
        with b.at(r=(90,0,0)):
            shell([(-.96,.16,.17,0,-1.05),(-.69,.333,.31,0,-1.085),(-.26,.213,.223,0,-1.22),(.23,.346,.364,0,-1.215),(.57,.378,.409,0,-1.186),(.736,.274,.258,0,-1.213)],[night,plum,grape,night,plum],10)
        for j in range(7):
            z=.61-.238*j;y=1.585-.045*j
            with b.at((0,y,z),(0,0,0)):
                shell([(-.228,.23,.128),(-.045,.158,.146),(.013,.076,.081)],[night,plum],6)
                curl([(0,-.06,0,.107),(0,.125,-.074,.065),(0,.27-.02*j,-.27,0)],[horn,bone],5)
                gem((0,-.01,-.099),(.06,.042,.074),acid,1.3)
        for s in signs:
            with mirror(s):
                for i in range(4):
                    with b.at((.328-.032*i,1.24,.389-.177*i),(0,5,-13)):
                        curl([(-.138,.227,0,.064),(.04,.063,-.07,.055),(-.01,-.191,-.135,.039),(-.165,-.305,-.101,0)],[lilac,plum,night],5)
                        spike((0,.05,-.024),(-.073,-.254,-.016),.038,acid,5,1.3)
                for x,y,z in ((.415,1.21,.468),(.351,1.073,-.657)):joint((x,y,z),(.19,.104,.107))
        joint((0,1.21,.778),(.205,.172,.153))
        joint((0,1.08,-1.021),(.068,.079,.164))
        with b.far():
            curl([(0,1.063,-.97,.23),(0,1.14,-.609,.314),(0,1.21,-.1,.242),(0,1.201,.406,.427),(0,1.19,.773,.288)],plum,6)
            for j in range(3):spike((0,1.455-.07*j,.48-.42*j),(0,1.89-.11*j,.18-.42*j),.15,bone,4)
    with part('head',(0,1.19,.804)):
        # The wedge of negative space between two long arcades is the mouth.
        with b.at(r=(90,0,0)):
            shell([(.823,.223,.247,0,-1.218),(.995,.387,.314,0,-1.29),(1.251,.412,.182,0,-1.444),(1.733,.309,.117,0,-1.584),(1.844,.207,.091,0,-1.604)],[ink,grape,plum,night],10,sq=.65)
            shell([(.872,.225,.114,0,-1.095),(1.181,.421,.138,0,-.914),(1.71,.362,.12,0,-.696),(1.946,.248,.109,0,-.683)],[plum,grape,night],10,sq=.57)
            shell([(1.012,.27,.232,0,-1.182),(1.16,.243,.166,0,-1.15),(1.24,.184,.14,0,-1.146)],[jade,acid],8,e=1.22)
        with b.at((0,1.05,1.174),(61,0,-7)):flame(O,.142,.532,True)
        for s in signs:
            with mirror(s):
                curl([(.232,1.144,.97,.083),(.382,1.269,1.238,.083),(.291,1.471,1.777,.057),(.173,1.498,1.84,.052)],ink,6)
                curl([(.235,1.063,.958,.071),(.379,.991,1.237,.083),(.326,.761,1.728,.072),(.205,.761,1.911,.061)],plum,6)
                for j in range(7):
                    z=1.132+j*.104;x=.354-.012*j;y=1.227+.043*j
                    spike((x,y,z),(x-.027,y-[.127,.196,.127,.233,.156,.307,.203][j],z-.054),.062,bone,5)
                    z+=.053;y=.995-.048*j
                    spike((x,y,z),(x-.044,y+[.102,.168,.114,.256,.161,.177,.258][j],z-.068),.061,bone,5)
                spike((.094,1.538,1.799),(.07,1.376,1.739),.076)
                spike((.086,.719,1.883),(.062,.896,1.826),.077)
                curl([(.193,.678,1.856,.102),(.297,.883,1.974,.071),(.334,1.12,1.946,.045),(.341,1.324,1.827,0)],[horn,bone,bone],6)
                with b.at((.353,1.463,1.246),(0,55,17)):
                    bead(O,(.227,.103,.065),night)
                    gem((0,-.016,.053),(.16,.064,.028),lime,1.4)
                    gem((-.027,-.01,.082),(.018,.059,.009),ink)
                    spike((-.15,.018,.055),(.303,.141,.014),.067,plum)
                curl([(.216,1.483,1.135,.112),(.391,1.654,.976,.074),(.435,1.787,.716,0)],[horn,bone],6)
                spike((.31,1.213,1.087),(.545,1.42,.764),.087,night)
                disk((.145,1.632,1.849),.053,.047,ink,6)
                curl([(.327,.687,1.715,.045),(.411,.807,1.388,.049),(.397,.978,1.043,.037)],horn,5)
                for j in range(3):
                    spike((.318,.805+.061*j,1.668-.142*j),(.411,.623+.054*j,1.544-.142*j),.065,plum)
                spike((.256,1.578,1.569),(.296,1.741,1.353),.062,horn)
        with b.far():
            curl([(0,1.168,.821,.286),(0,1.426,1.21,.427,.217),(0,1.618,1.837,.301,.128)],night,6)
            curl([(0,1.124,.885,.254,.157),(0,.718,1.911,.348,.156)],grape,6)
            gem((0,1.12,1.266),(.314,.23,.315),acid,1.5)
            for s in signs:
                with mirror(s):
                    for j in range(3):spike((.31,1.32+.079*j,1.32+.189*j),(.278,1.132,1.28+.19*j),.08,bone,4)
                    spike((.237,.76,1.852),(.337,1.306,1.819),.102,bone,4)
    for s,front in itertools.product(signs,(True,False)):
        x,y,z=(.58,1.249,.468) if front else (.507,1.089,-.657)
        with part('leg_'+('f' if front else 'b')+('l' if s==1 else 'r'),(s*x,y,z)),mirror(s),b.at((x,0,z)):
            a=.045 if front else .158
            curl([(0,y+.033,0,.113),(.062,y-.225,a,.174),(.038,.442,-.145,.072),(.061,.143,.037,.085)],[grape,plum,night],7)
            shell([(y-.268,.14,.16,.026,0),(y,.2,.233,.026,0),(y+.173,.157,.21,.015,0),(y+.241,.089,.102,.012,-.069)],[night,plum,lilac],7)
            with b.at((.199,y-.03,0),(0,90,0)):
                scale(O,.168,.242,night,brass,.063)
                gem((0,.026,.038),(.054,.108,.036),acid,1.2)
            spike((.058,y+.141,-.077),(.16,y+.351,-.322),.086,horn)
            curl([(.044,.196,.011,.083),(.052,.387,-.091,.119),(.066,.508,-.152,.108)],[plum,brass],6)
            spike((.071,.475,-.175),(.08,.684,-.344),.069,bone)
            shell([(0,.136,.213,.062,.133),(.088,.152,.198,.062,.133),(.183,.094,.115,.06,.082)],[ink,night],6)
            for j in range(3):
                spike((-.043+j*.102,.08,.252),(-.07+j*.131,.015,.416-(j%2==0)*.046),.068,bone,5)
            with b.far():
                curl([(0,y+.192,0,.16),(.049,y-.183,a,.182),(.051,.431,-.151,.082),(.061,.061,.129,.128)],plum,4)
                gem((.061,.076,.175),(.143,.076,.241),night)
    with part('tail',(0,1.072,-1.071)):
        curl([(0,1.071,-1.076,.095),(.064,1.043,-1.33,.079),(.19,1.209,-1.689,.051),(.176,1.504,-1.927,.038)],[plum,grape,night],7)
        curl([(.175,1.452,-1.88,.091),(.156,1.64,-1.994,.117),(.058,1.87,-1.949,0)],[plum,bone],6)
        for i in range(3):gem((.19,1.461+.054*i,-1.89-.048*i),.081,acid if i==1 else brass,1.18 if i==1 else 0,6)
        with b.far():curl([(0,1.068,-1.062,.082),(.16,1.187,-1.652,.063),(.147,1.615,-1.96,.11),(.071,1.879,-1.961,0)],plum,4)
    finish()

def gazer():
    start('gazer')
    with part('eye',(0,1.62,0)):
        bead((0,1.62,0),(.32,.313,.282),bone,0,14)
        disk((0,1.62,.26),.214,.049,jade,14,.62)
        loop((0,1.62,.287),.22,.024,ink,16)
        for i,a in circ(14):
            with b.at((0,1.62,0),(0,0,a)):
                spike((0,.182,.314),(0,.136,.319),.021,lime,4,1.41)
        disk((0,1.62,.296),.181,.039,acid,16,1.32)
        bead((0,1.62,.324),(.069,.184,.046),ink,0,10)
        gem((-.069,1.705,.37),(.048,.052,.016),white,1.6)
        for s in signs:
            with mirror(s):
                curl([(0,1.767,.248,.048),(.174,1.824,.167,.048),(.241,1.866,.109,0)],[plum,night],6)
                # folded web, recessed well behind the revolving crown
                curl([(.048,1.624,-.163,.065),(.203,1.727,-.389,.047),(.55,1.998,-.463,.055),(.782,2.188,-.427,0)],plum,6)
                for i in range(4):
                    x=.371+.125*i;y=1.304+.137*i
                    p=(.29+.122*i,1.829+.096*i)
                    plate([p,(x,y),(x+.102,y+.141),(.761,2.091)],-.463,.028,grape if i%2 else rose)
                    spike((x-.002,y+.055,-.465),(x+.093,y+.15,-.465),.021,rose)
                curl([(.211,1.763,-.386,.043),(.545,2.019,-.446,.052),(.624,2.16,-.438,0)],[night,bone],5)
                for i in range(4):
                    x=.371+.125*i;y=1.304+.137*i
                    p=(.29+.122*i,1.829+.096*i)
                    spike((*p,-.441),(x,y-.053,-.441),.036,night)
        with b.far():
            bead((0,1.62,0),.311,bone,0,6)
            disk((0,1.62,.287),.203,.041,acid,7,1.32)
            gem((0,1.62,.327),(.065,.173,.037),ink)
            for s in signs:
                with mirror(s):plate([(.092,1.671),(.79,2.154),(.712,1.669),(.383,1.261)],-.44,.062,grape)
    with part('ring',(0,1.62,0)),b.at((0,1.62,0)):
        loop(O,.42,.047,night,20,5)
        loop((0,0,.04),.42,.014,brass,20,3)
        for i,a in circ(10):
            with b.at(r=(0,0,a)):
                h=.712 if i%2==0 else .62
                curl([(0,.407,-.026,.077),(.049,h-.146,.025,.089),(.022,h-.051,.147,.052),(-.043,h,.261,0)],[plum,horn,bone],6)
                scale((0,.46,.093),.085,.109,night,lilac,.071)
                gem((0,.449,.137),(.036,.069,.027),lime,1.26)
                spike((.077,.412,-.03),(.225,.474,-.118),.041,brass)
        with b.far():
            loop(O,.421,.059,night,12,3)
            for i,a in circ(10):
                with b.at(r=(0,0,a)):
                    curl([(0,.42,0,.096),(.052,.565,.06,.063),(0,.691,.237,0)],[plum,bone],4)
    with part('veil',(0,1.301,-.255)):
        for j in range(-2,3):
            x=.095*j;y=.702+.097*abs(j)
            curl([(x*.53,1.368,-.252,.04),(x,1.117,-.314,.061),(x*.88,y+.124,-.367,.025),(x*1.49,y,-.309,0)],[grape,plum,lilac],5)
            gem((x*.988,y+.162,-.337),.037,acid,1.22)
        joint((0,1.371,-.187),.101)
        loop((0,1.27,-.326),.082,.016,brass,10)
        gem((0,1.185,-.379),(.054,.127,.045),acid,1.19)
        with b.far():
            for j in (-1,0,1):spike((.094*j,1.341,-.22),(.21*j,.713+.127*abs(j),-.351),.089,plum,4)
    finish()

def collar(y,r,h,c,d,n=10):
    shell([(y+a*h,r*k,r*k) for a,k in [(-.5,.88),(-.33,1),(.35,1),(.5,.9)]],[d,c,d],n,cap=False)
def chain(points,r,c,angle=0,N=8):
    for i,p in enumerate(points):
        with b.at(p,(0,angle+(-1)**i*41,0),(1,1.32,1)):loop(O,r,.264*r,c,N,4)
def keyring():
    loop((.06,1.035,.426),.262,.039,brass,14,5)
    for j in range(3):
        with b.at((.06,1.035,.426),(0,19*j-19,(j-1)*39)):
            loop((0,-.283,.01),.077,.019,gold,7)
            box((0,-.535,.021),(.045,.381,.044),brass)
            for k in range(2):
                box((.032,-.693+.082*k,.02),(.137-.025*k,.05,.062),gold)
def warden_boot(lord):
    # cloven sabatons, high articulated shins
    shell([(0,.337,.437,0,.112),(.067,.359,.452,0,.112),(.242,.353,.431,0,.09),(.364,.249,.281)],[brass,ink,night],8,sq=.56)
    for s in signs:
        with mirror(s):
            shell([(.059,.157,.292,.183,.31),(.18,.166,.311,.182,.294),(.269,.102,.229,.167,.251)],[night,plum],6,sq=.58)
            spike((.212,.169,.53),(.217,.025,.743),.11,horn,6)
    shell([(.269,.191,.191),(.629,.225,.228,0,-.06),(.952,.292,.301,0,.051),(1.135,.223,.23),(1.258,.214,.199)],[plum,night,ink,grape],8)
    for i in range(3):
        y=.352+.173*i
        shell([(y,.211+i*.024,.239+i*.024),(y+.184,.266+i*.019,.296+i*.016),(y+.204,.265+i*.019,.297+i*.016)],[night if i%2 else plum,brass],8,cap=False)
    scale((0,.901,.323),.267,.337,night,lilac,.176)
    spike((0,1.019,.392),(0,.661,.447),.099,brass)
    if lord:
        for s in signs:
            with mirror(s):
                for j in range(3):
                    with b.at((.21,.428+j*.154,.152),(0,51,0)):
                        disk(O,.034,.065,gold)
                        spike((.084,.031,-.039),(.273,.183,-.05),.062,horn)
                curl([(.19,.824,.304,.043),(.227,1.047,.311,.064),(.139,1.151,.316,0)],[horn,bone],7)
                with b.at((.279,.941,0),(0,90,0)):
                    disk(O,.171,.103,plum,10)
                    loop((0,0,.061),.12,.023,brass)
                    gem((0,0,.088),(.065,.106,.056),lime,1.41)
        gem((0,.987,.47),(.051,.083,.036),acid,1.35)
        for j in range(3):collar(1.113+.049*j,.246,.038,brass,ink,10)
def gauntlet(lord):
    if not lord:
        shell([(.872,.218,.242,0,.05),(1.132,.314,.336),(1.311,.253,.276)],[plum,night],8)
        for j in range(4):
            box((-.201+.141*j,1.05,.229),(.14,.341,.217),night,.042,t=1.04)
            gem((-.201+.141*j,1.113,.341),.054,lilac)
        keyring()
    else:
        # Supinated palm. Fingers curl around the flame
        curl([(0,1.452,.028,.201),(0,1.224,.284,.237),(0,1.232,.579,.286)],night,10)
        with b.at((0,1.388,.56),(90,0,0)):loop(O,.251,.036,brass,14)
        for i in range(4):
            x=(i-1.5)*.158;h=1.687-.071*abs(i-1.5)
            curl([(x*.81,1.236,.568,.095),(x*1.21,1.27,.884,.082),(x*1.44,h-.09,.977,.061),(x*1.41,h,.938,.049),(x*1.15,h+.136,.811,0)],[plum,night,brass,bone],7)
            gem((x*1.2,1.201,.902),.064,brass)
        curl([(-.172,1.249,.364,.108),(-.387,1.393,.468,.084),(-.403,1.582,.526,.06),(-.302,1.697,.603,0)],[plum,night,bone],8)
        flame((0,1.414,.557),.232,.926,True,10)
        for j,a in circ(9):
            with b.at((0,1.414,.557),(0,a,0)):
                gem((0,.354+j%3*.213,.251),(.03,.07,.024),lime,1.64)
def knife(lord):
    if not lord:
        with b.at((0,0,.139),(0,-27,0)):
            plate([(-.313,.409),(-.321,1.419),(.191,1.631),(.462,1.35),(.56,.452),(.432,.237)],0,.228,night,plum)
            plate([(.298,1.503),(.506,1.401),(.678,.487),(.435,.208),(.397,.497)],0,.11,bone,horn)
            for s in signs:
                with b.at(k=(1,1,s)):
                    disk((-.164,.57,.119),.086,.027,ink)
                    loop((-.164,.57,.139),.082,.014,brass,8,3)
                    for i in range(3):
                        plate([(-.122,.923+.144*i),(.263,.758+.144*i),(.227,.854+.144*i)],.12,.025,acid,e=1.27)
    else:
        # Diamond section two-handed execution sword, forged into the arm.
        with b.at((0,1.612,.049),(-56,27,0)):
            collar(-.094,.283,.247,night,brass,12)
            for s in signs:
                with mirror(s):
                    curl([(0,-.203,0,.126),(.364,-.187,0,.134),(.564,-.339,0,.073),(.584,-.568,0,0)],[night,brass,bone],8)
                    for j in range(3):
                        spike((.196+.098*j,-.164,0),(.274+.109*j,.093+.042*j,0),.058,plum)
            rows=[(-2.442,0,.003,0,.004),(-2.049,0,.168,0,.066),(-.941,0,.219,0,.097),(-.63,0,.312,0,.118),(-.449,0,.258,0,.13),(-.21,0,.168,0,.093)]
            blade(rows,[plum,night,plum,night])
            for s in signs:
                with mirror(s):
                    for a,d in zip(rows,rows[1:]):
                        def border(v):
                            y,_,w,_,t=v
                            return [(w*.76,y,t*.26),(w*1.056,y,0),(w*.76,y,-t*.26)]
                        b.poly(border(a)+border(d),[(0,1,4,3),(1,2,5,4),(0,3,5,2),(0,1,2),(3,4,5)],M,bone)
                    with b.at(k=(1,1,s)):
                        curl([(0,-.445,.131,.033),(0,-.619,.12,.043),(0,-.979,.099,.025),(0,-2.17,.056,0)],acid,5,1.42)
                        scale((0,-.346,.127),.144,.224,ink,brass,.076)
                        gem((0,-.344,.172),(.067,.137,.044),lime,1.53)
                        for i in range(6):
                            y=-.68-i*.169
                            for g in signs:
                                spike((.102*g,y,.074-i*.005),(.069*g,y-.098,.089-i*.006),.024,gold,4)
def warden_arm(lord,s):
    shell([(1.304,.231,.249),(1.601,.224,.237),(2.09,.317,.325),(2.267,.212,.231),(2.698,.25,.271),(2.978,.245,.256)],[night,plum,ink,grape,night],8)
    for j in range(2):
        collar(1.493+.526*j,.319+.061*j,.19,night,brass,10)
    scale((0,1.856,.291),.246,.407,night,plum,.157)
    gem((0,1.895,.369),(.079,.206,.032),acid,1.24)
    for j in range(2):
        with b.at((.294,1.738+.236*j,0),(0,0,-29)):
            spike(O,(.186,.363,-.139),.122,horn)
    shell([(2.432,.294,.331),(2.531,.464,.465),(2.943,.494,.512),(3.114,.388,.427),(3.18,.199,.27)],[brass,night,plum,lilac],10,sq=.74)
    scale((0,2.825,.472),.342,.344,plum,night,.13)
    curl([(.178,3.046,0,.173),(.384,3.27,-.023,.127),(.461,3.583,-.113,0)],[horn,bone],7)
    spike((.38,2.94,0),(.778,3.197,-.04),.117,bone)
    if lord:
        for j in range(4):
            collar(2.218+.085*j,.253,.061,brass,ink)
        for j in range(2):
            collar(2.499+j*.155,.479+j*.012,.065,plum,brass,12)
        for i,a in circ(12):
            with b.at(r=(0,a,0)):
                gem((0,2.55,.491),.038,gold)
                gem((0,1.507,.329),.034,brass)
                if i in (0,1,2,3,4,5,6):
                    curl([(0,3.024,.356,.087),(0,3.168,.456,.06),(0,3.282,.598,0)],[night,horn],6)
        for j in range(3):
            with b.at((.307,1.644+j*.176,0),(0,90,0)):
                plate([(-.212,.09),(0,-.091),(.197,.104),(0,.117)],0,.048,brass)
        with b.at((.47,2.847,0),(0,90,0)):
            disk(O,.271,.136,night,12)
            loop((0,0,.081),.239,.031,gold,14)
            gem((0,0,.103),(.119,.218,.069),lime,1.23)
        loop((0,2.809,.565),.185,.033,brass,14)
        disk((0,2.809,.556),.154,.063,ink,12)
        gem((0,2.818,.612),(.068,.131,.062),acid,1.28)
        for g in signs:
            with mirror(g):
                curl([(.157,2.871,.555,.059),(.207,2.984,.576,.042),(.154,3.139,.601,0)],[horn,bone],6)
    else:
        for j in range(3):
            gem((.135*(j-1),2.824,.544),(.042,.134-.032*abs(j-1),.027),brass)
    if s==1:gauntlet(lord)
    else:knife(lord)


def regalia():
    # Stepped throne with finials and narrow gilded flutes.
    for i in range(-4,5):
        h=3.901-.158*abs(i)
        with b.at((i*.177,0,-.519-.038*abs(i)),(-4,0,-i*2)):
            shell([(2.502,.117,.117),(h-.258,.087,.092),(h-.16,.122,.096),(h-.11,.075,.069)],[night,plum,brass],6)
            spike((0,h-.136,0),(0,h+.058,0),.092,gold,6)
            for s in signs:
                box((0,h-.392,.089*s),(.024,.493,.021),brass)
                gem((0,h-.169,.093*s),(.043,.084,.027),acid,1.1)
    for s in signs:
        with mirror(s):
            # Mantle of folded wings. A single hinged fan behind each shoulder.
            with b.at((0,0,-.87)):
                top=(.392,2.716,-.038)
                for j in range(6):
                    x=.121+.407*j
                    y=.653+.125*j+.206*(j%2)
                    a=(x*.76+.135,2.91+j*.066,-.26-j*.037)
                    c=(x*1.06,1.855+j*.093,-.463-j*.068)
                    d=(x,y,-.55-.119*j)
                    curl([(*top,.098),(*a,.116),(*c,.081),(*d,0)],[plum,night,lilac],7)
                    if j:
                        for u,v,w in [(a,c,prev[0]),(prev[0],c,prev[1]),(c,d,prev[1]),(prev[1],d,(x-.196,y+.355,d[2]+.066)),(prev[1],(x-.196,y+.355,d[2]+.066),prev[2])]:
                            V=np.array([u,v,w])
                            b.poly(np.concatenate([V,V+[0,0,.041]]),[(0,1,2),(3,4,5),(0,1,4,3),(0,2,5,3),(1,2,5,4)],'fabric',grape if j%2 else '651d55')
                    prev=a,c,d
                    curl([(*a,.116),(a[0]+.11,a[1]+.122,a[2],.072),(a[0]+.086,a[1]+.331,a[2],0)],[horn,bone],7)
                curl([(.29,2.932,.397,.153),(.631,3.153,-.316,.142),(1.381,3.289,-.483,.113),(1.851,2.564,-.719,.094),(1.986,1.164,-1.034,0)],[night,plum,night,plum],9)
                chain([(.303+i*.085,2.747-.345*sin(i*pi/16),-.457-.023*i) for i in range(17)],.061,brass)
def mask(lord):
    shell([(3.024,.078,.12,0,.526),(3.107,.223,.244,0,.496),(3.373,.316,.295,0,.428),(3.586,.26,.229,0,.389),(3.673,.092,.116,0,.383)],[night,ink,plum,night],10,sq=.73)
    scale((0,3.486,.698),.157,.199,night,brass,.114)
    gem((0,3.513,.769),(.049,.093,.026),acid,1.26)
    for s in signs:
        with mirror(s):
            with b.at((0,0,.786),(0,27,0)):
                plate([(.026,3.267),(.237,3.329),(.299,3.426),(.031,3.359)],0,.073,acid,e=1.42)
                plate([(.012,3.339),(.305,3.414),(.393,3.568),(.102,3.493)],.054,.109,plum,lilac)
                plate([(.123,3.092),(.26,3.158),(.319,3.361),(.115,3.268)],.028,.106,night,brass)
                spike((.141,3.242,.109),(.093,2.973,.162),.068,bone,6)
                for j in range(2):spike((.023+j*.047,3.217,.042),(.026+j*.043,3.146,.057),.028,bone,4)
            if lord:
                # Spiral horns, broad root alternating with narrower ivory collars
                profile=[(.178,3.45,.384,.171),(.411,3.52,.403,.165),(.594,3.587,.436,.146),(.782,3.725,.467,.128),(.708,3.883,.562,.106),(.498,3.909,.649,.083),(.405,3.882,.729,.061),(.433,3.751,.827,.034),(.547,3.719,.896,0)]
                curl(profile,[night,horn,horn,bone,bone,horn,bone,bone],12)
                for i in range(1,7):
                    p=np.array(profile[i][:3]);v=norm(np.subtract(profile[i+1][:3],profile[i-1][:3]))
                    r=profile[i][3]
                    curl([(*(p-.031*v),r*.97),(*p,r*1.094),(*(p+.023*v),r*.965)],[brass,gold] if i<3 else [horn,bone],12,cap=False)
                for j in range(3):
                    curl([(.204,3.324+.068*j,.552,.063),(.352,3.33+.09*j,.37,.068),(.415,3.373+.113*j,.122,0)],[grape,rose],6)
                loop((.316,3.183,.532),.091,.017,gold,12)
                for j in range(3):gem((.22+j*.031,3.439+j*.009,.791-.013*j),.019,gold)
            else:
                curl([(.192,3.39,.351,.128),(.396,3.528,.384,.122),(.491,3.711,.403,.089),(.431,4,.54,0)],[night,horn,bone],8)
    if lord:
        for i in range(-2,3):
            spike((i*.078,3.574,.533),(i*.14,3.982-.118*abs(i),.589),.076,gold,6)
        spike((0,3.385,.832),(0,3.153,.923),.054,horn)
def warden(lord):
    start('tyrant' if lord else 'brute')
    k=2.25 if lord else 1
    ax=1.555 if lord else 1.522
    with part('body',(0,1.467*k,0)),b.at(k=k):
        shell([(1.513,.468,.309),(1.802,.546,.386),(2.078,.632,.461),(2.533,.851,.556),(2.89,.816,.523),(3.031,.406,.331,0,-.051)],[plum,ink,night,plum,lilac],12,sq=.73)
        shell([(1.509,.49,.292),(1.572,.617,.428),(1.698,.612,.459),(1.741,.557,.422)],[brass,night,brass],10)
        scale((0,1.625,.459),.229,.145,ink,brass,.129)
        gem((0,1.632,.534),(.098,.122,.048),acid,1.42)
        flame((0,1.866,.547),.194,.801,True)
        bead((0,2.322,.447),(.516,.465,.199),jade,.87,12)
        for s in signs:
            with mirror(s):
                for j in range(4):
                    w=.549+.068*j;y=1.83+.207*j
                    curl([(w*.91,y+.198,.013,.118),(w,y+.157,.378,.111),(w*.69,y+.091,.586,.084),(.046+.019*j,y-.044,.696,.041)],[night,plum,bone if j%2==0 else horn],7)
                plate([(.033,2.689),(.684,2.544),(.74,2.753),(.568,2.914),(.272,2.933)],.46,.249,night,plum)
                joint((ax-.556,2.82,0),(.252,.132,.126))
                joint((.381,1.351,0),(.156,.174,.12))
        joint((0,3.024,.395),(.134,.13,.119))
        if lord:
            regalia()
            for s in signs:
                with mirror(s):
                    for j in range(3):
                        with b.at((.252+.145*j,2.799,.613)):
                            spike(O,(.061,.035,.172),.061,brass)
                    chain([(.082+j*.073,1.67-.116*sin(pi*j/8),.532-j*.016) for j in range(9)],.049,brass)
            scale((0,2.526,.716),.214,.411,ink,brass,.116)
            gem((0,2.587,.789),(.121,.227,.06),lime,1.35)
        else:
            for i in range(3):
                with b.at((.271*(i-1),2.28,-.433),(0,180,0)):
                    scale(O,.204,.591,plum,night,.242)
                    gem((0,0,.134),(.052,.281,.039),acid,1.1)
        with b.far():
            tinybody(1.45,2.803,.915,night,plum)
            if lord:
                for s in signs:
                    with mirror(s):
                        for j in range(4):
                            x=.256+.418*j
                            curl([(.36,2.92,-.65,.19),(x,3.179,-1.173,.291),(x,.61+.213*j,-1.691,0)],grape,5)
                        for j in range(3):
                            spike((.115+j*.237,2.791,-.42),(.151+j*.322,3.979-j*.16,-.87),.176,night)
                        for j in range(3):
                            curl([(.731,2.112+.232*j,.26,.114),(.081,1.906+.224*j,.663,.067)],horn,4)
    with part('head',(0,3.04*k,.411*k)),b.at(k=k):
        mask(lord)
        with b.far():
            shell([(3.026,.152,.177,0,.517),(3.43,.316,.324,0,.428),(3.699,.164,.175,0,.38)],night,8 if lord else 5)
            for s in signs:
                with mirror(s):
                    if lord:curl([(.149,3.44,.398,.144),(.578,3.581,.428,.145),(.708,3.816,.534,.112),(.516,3.91,.668,.081),(.412,3.861,.782,.056),(.526,3.739,.897,0)],bone,7)
                    else:curl([(.17,3.411,.351,.123),(.476,3.661,.438,.109),(.431,4,.54,0)],bone,4)
                    gem((.147,3.323,.712),(.143,.066,.069),acid,1.41)
    for s in signs:
        with part(split_arm(s),(ax*s*k,2.82*k,0)),b.at(k=k),mirror(s),b.at((ax,0,0)):
            warden_arm(lord,s)
            with b.far():
                shell([(.94 if s==1 else 1.412,.31,.29),(2.153,.308,.313),(2.354,.206,.197),(2.613,.476,.463),(3.121,.449,.429)],night,9 if lord else 5)
                spike((.226,3.078,0),(.481,3.585,-.123),.169,bone)
                if lord:
                    gem((0,2.808,.484),(.207,.221,.094),acid,1.2)
                    if s==1:
                        gem((0,1.288,.596),(.321,.177,.453),night)
                        flame((0,1.421,.564),.246,.882,True,5)
                    else:
                        with b.at((0,1.612,.049),(-56,27,0)):
                            curl([(0,-.23,0,.177), (0,-.591,0,.295),(0,-2.442,0,0)],plum,6)
                            spike((0,-.55,.264),(0,-2.31,.037),.056,acid,4,1.4)
                            box((0,-.243,0),(1.126,.182,.189),horn)
                elif s<0:
                    with b.at((0,0,.139),(0,-27,0)):
                        plate([(-.32,1.53),(.49,1.397),(.577,.221),(-.314,.401)],0,.184,plum)
        with part(split_leg(s),(.393*s*k,1.239*k,0)),b.at(k=k),mirror(s),b.at((.393,0,0)):
            warden_boot(lord)
            with b.far():
                shell([(0,.359,.498,0,.164),(.326,.31,.36),(.958,.324,.335),(1.303,.215,.214)],[ink,plum,night],8 if lord else 5)
                if lord:
                    scale((0,.901,.314),.262,.362,night,brass,.145)
                    for g in signs:spike((.169*g,.177,.435),(.186*g,.027,.71),.122,bone)
    finish()
def brute():warden(False)
def tyrant():warden(True)

# The Everkiln. Fractured columns, long splits of liquid fire and cold glass.
def column(p,w,h,c=rock,n=6,tilt=0,edge=slate):
    with b.at(p,(0,0,tilt)):
        shell([(h*y,w*r,w*r) for y,r in [(-.5,.79),(-.423,1),(.308,1),(.447,.9),(.5,.65)]],[coal,c,edge,c],n,phase=pi/n)
def whirl():
    start('whirl')
    with part('eye',(0,1.65,0)),b.at((0,1.65,0)):
        bead(O,(.337,.329,.285),rock,0,12)
        disk((0,0,.243),.26,.07,coal,12)
        loop((0,0,.285),.23,.022,blue,14,4,1.15)
        disk((0,0,.294),.182,.081,slate,10)
        loop((0,0,.34),.125,.018,gold,10)
        gem((0,0,.352),(.072,.124,.052),ice,1.61)
        for i,a in circ(8):
            with b.at(r=(0,0,a)):
                plate([(-.109,.284),(.083,.219),(.145,.283),(.041,.369)],.106,.173,glass if i%2==0 else rock,slate)
                spike((0,.302,.195),(-.186,.274,.187),.031,ice,4,1.29)
                spike((0,.236,-.172),(-.102,.075,-.313),.047,blue,4,.84)
        with b.far():
            bead(O,.335,rock,0,6)
            disk((0,0,.303),.216,.055,blue,8,1.18)
            gem((0,0,.364),(.117,.144,.044),ice,1.57)
    with part('ring',(0,1.65,0)),b.at((0,1.65,0)):
        for i,a in circ(8,11):
            with b.at(r=(0,0,a)):
                with b.at((0,.625,0),(0,0,34)):
                    column(O,.149,.37,slate if i%2 else rock,6)
                    column((.014,.246,.016),.151,.097,rock,6,6,ash)
                    rod((0,.164,0),(0,.217,0),.111,ice,n=6,e=1.32)
                    rod((0,-.131,0),(0,-.103,0),.155,gold,n=6)
                    plate([(-.038,-.076),(.019,-.042),(.019,.104)],.135,.011,ice,e=1.52)
                curl([(-.297,.541,-.006,.027),(-.184,.709,.012,.017),(-.094,.694,.054,.024),(-.042,.821,.044,0)],ice,4,1.44)
                gem((.165,.746,-.041),(.059,.097,.061),glass)
        with b.far():
            for i,a in circ(8,11):
                with b.at(r=(0,0,a)):
                    with b.at((0,.625,0),(0,0,34)):
                        shell([(-.184,.142,.142),(.112,.142,.142),(.158,.141,.141),(.276,.152,.142)],[rock,ice,slate],4)
    with part('veil',(0,1.386,-.562)),b.at((0,1.386,-.562)):
        joint((0,.081,.204),(.078,.103,.218))
        for i,a in circ(5):
            with b.at(r=(0,a,0)):
                def wind(t,w):
                    r=.236*(1-t)**.69+.049
                    return (.06-.146*t+r*sin(6*t),.047-t*(.83+i*.049),r*cos(6*t),w)
                # Flat whorls each carry a narrow line of white charge.
                rows=[wind(t,.089*(1-t)**.69) for t in np.linspace(0,1,12)]
                curl(rows,[glass,blue,slate][i%3],4)
                pts=[(*wind(t,0)[:3],.022*(1-t)) for t in np.linspace(.03,1,10)]
                curl([(x+.064,y,z+.03,r) for x,y,z,r in pts],ice,3,1.46)
                curl([(.192,-.351,-.114,.014),(.273,-.527,-.104,.018),(.174,-.581,-.076,.012),(.215,-.72,-.088,0)],ice,4,1.6)
        with b.far():
            for i,a in circ(3):
                with b.at(r=(0,a,0)):
                    curl([(.231,0,0,.096),(-.109,-.53,.042,.112),(.072,-.97,-.192,0)],blue,4,.53)
    finish()

def cinder():
    start('cinder')
    with part('body',(0,1.062,0)):
        curl([(0,1.073,0,.123),(.035,1.212,-.013,.082),(-.026,1.492,.011,.191),(0,1.613,0,.108),(0,1.728,0,.056)],[hot,lava,hot,white],9,.78)
        flame((0,1.205,.069),.103,.467)
        shell([(1.021,.199,.159),(1.081,.222,.18),(1.209,.131,.108),(1.229,.122,.104)],[slate,rock,gold],8)
        for s in signs:
            with mirror(s):
                joint((.301,1.564,0),(.174,.043,.041))
                joint((.126,1.019,0),(.069,.119,.064))
                for j in range(3):
                    y=1.205+.123*j;x=.193+.053*j
                    curl([(.076,y-.055,-.061,.036),(x,y,0,.058),(x*.847,y+.024,.145,.044),(.039+.017*j,y+.085,.25,0)],[rock,slate,coal],5)
                for j in range(2):
                    curl([(.066,1.068,-.073,.084),(.177,1.012,-.194-j*.111,.065),(.304,.794-j*.096,-.323-j*.11,.052),(.39,.727-j*.135,-.38-j*.155,0)],[rock,glass,slate],5)
                curl([(.033,1.18,-.096,.058),(.107,1.48,-.189,.065),(.229,1.811,-.216,0)],[rock,coal],5)
        for s in signs:
            with mirror(s):
                for j in range(3):
                    with b.at((0,1.129,-.109),(0,22*j,0)):
                        curl([(.061,0,0,.044),(.236,-.101,-.222,.071),(.343,-.328,-.396,.041),(.361,-.483,-.563,0)],[glass,rock,slate],5)
                        spike((.278,-.251,-.318),(.349,-.437,-.489),.017,hot,5,1.23)
                gem((.156,1.476,.197),(.022,.046,.026),gold)
        gem((0,1.112,.175),(.048,.088,.03),gold)
        collar(1.561,.217,.083,rock,gold,10)
        joint((0,1.683,0),.086)
        with b.far():
            tinybody(1.033,1.562,.244,rock,lava)
            for s in signs:
                with mirror(s):spike((.143,1.148,-.091),(.307,.681,-.235),.117,glass)
    with part('head',(0,1.711,0)):
        bead((0,1.841,0),(.139,.153,.134),white,1.12)
        flame((0,1.81,-.048),.15,.59)
        curl([(0,1.909,-.042,.084),(.026,2.109,-.166,.118),(.162,2.196,-.296,.083),(.326,2.143,-.421,.052),(.481,2.241,-.459,0)],[hot,lava,rust,lava],7,1.13)
        for i in range(3):
            curl([(.034,2.012,-.122,.038),(.116,2.117+i*.057,-.258,.042),(.291,2.078+i*.073,-.41,.029),(.391+i*.042,2.076+i*.096,-.52,0)],hot,4,1.23)
        for s in signs:
            with mirror(s):
                with b.at((0,0,.153),(0,32,0)):
                    plate([(.008,1.716),(.103,1.739),(.196,1.899),(.016,1.809)],0,.042,rock,slate)
                    plate([(0,1.867),(.147,1.968),(.204,2.128),(.027,1.997)],.012,.065,coal,gold)
                    spike((.083,1.762,.019),(.017,1.696,.043),.035,glass)
                loop((.175,1.799,.046),.042,.01,gold,8,3)
                gem((.175,1.741,.046),(.021,.058,.022),hot,1.2)
        gem((0,1.955,.159),(.042,.122,.031),gold)
        with b.far():
            gem((0,1.837,0),(.19,.186,.182),rock,0,6)
            spike((0,1.939,-.053),(.077,2.406,-.147),.131,hot,6,1.4)
            gem((0,1.862,.154),(.16,.036,.03),white,1.44)
    for s in signs:
        with part(split_arm(s),(.431*s,1.567,0)),mirror(s):
            curl([(.422,1.61,0,.056),(.468,1.289,-.063,.043),(.504,.946,.082,.055),(.561,.789,.17,0)],[hot,lava,white],6,1.36)
            column((.442,1.487,0),.097,.246,coal,7,13)
            with b.at((.442,1.487,0),(0,0,13)):
                collar(-.056,.102,.028,glass,gold,8)
                gem((0,.032,.104),(.041,.057,.014),hot,1.24)
            curl([(.388,1.469,0,.067),(.498,1.599,-.013,.085),(.644,1.756,-.056,0)],[rock,glass],6)
            with b.at((.486,1.121,.008),(-22,0,8)):
                collar(-.106,.087,.083,glass,gold,7)
                for j,a in circ(3):
                    with b.at(r=(0,a,0)):
                        curl([(0,-.111,.056,.042),(.02,.029,.076,.056),(.057,.197,.098,0)],[rock,slate],5)
            for j in range(3):
                x=.464+.043*j
                curl([(x,.938,.087,.025),(x+.026,.836,.098,.021),(x+.07,.757+j*.021,.187,0)],[rock,gold],4)
            with b.far():
                curl([(.438,1.658,0,.108),(.47,1.303,-.073,.049),(.509,.988,.078,.093),(.562,.743,.164,0)],[coal,hot,rock],5)
        with part(split_leg(s),(.129*s,.954,0)),mirror(s):
            curl([(.123,.946,0,.074),(.172,.672,.069,.063),(.198,.471,.025,.069),(.193,.225,-.069,.054),(.161,0,.108,0)],[lava,hot,white,hot],7,1.35)
            column((.148,.807,.029),.117,.254,rock,7,11)
            gem((.179,.64,.183),(.036,.065,.026),hot,1.28)
            scale((.179,.61,.144),.087,.136,glass,gold,.062)
            with b.at((.199,.413,-.012),(18,0,0)):
                collar(.034,.107,.089,coal,gold,8)
                for i,a in circ(4):
                    with b.at(r=(0,a,0)):
                        spike((0,.042,.069),(.019,-.198,.069),.053,rock)
            for j in signs:
                curl([(.181,.32,-.035,.022),(.191+j*.063,.14,-.017,.046),(.207+j*.098,.028,.031,0)],lava,4,1.16)
            with b.far():
                curl([(.125,.941,0,.122),(.185,.622,.063,.073),(.202,.361,-.036,.094),(.153,0,.115,0)],[rock,glass,hot],5)
    finish()

def basalt(rows,n=8,shade=rock,phase=0):
    # Stepped dark crust with a hot fissure. Each row is an independent raft.
    for i,(y,h,r,d,x,z) in enumerate(rows):
        shell([(y+h*a,r*k,d*k,x,z) for a,k in [(-.5,.85),(-.373,1),(.289,1),(.426,.923),(.5,.78)]],[coal,shade if i%2==0 else rock,slate,shade],n,sq=.62,phase=phase)
def fault(x,y,z,h,r,back=False):
    with b.at((x,y,z),(0,180 if back else 0,0),k=(r,h,r)):
        curl([(0,0,0,0),(.14,.256,0,.078),(-.042,.363,.023,.046),(.149,.684,.038,.081),(-.073,.834,0,.043),(.097,1,0,0)],[lava,hot,white,hot,lava],4,1.36)
        spike((.128,.684,.035),(.41,.751,.017),.046,lava,4,1.48)
def crater(lord):
    # The caldera is open and shelved down to a luminous lake.
    y=3.479 if lord else 3.64
    z=-.529 if lord else -.357
    with b.at((0,y,z)):
        shell([(-.866,.731,.621),(-.438,.857,.664),(-.179,.745,.525),(.025,.62,.416)],[rock,rust,lava],12,e=.42)
        shell([(.023,.573,.392),(.067,.447,.309)],hot,12,e=1.31)
        for i,a in circ(14 if lord else 11):
            with b.at(r=(0,a,0)):
                h=.731+.123*cos(radians(a*3))+.103*(i%2)
                with b.at(k=(1,1,.79)):
                    column((0,-.192,.716),.217 if lord else .257,h,coal if i%2 else rock,6,(-1)**i*6)
                    if lord:
                        spike((0,.05,.761),(0,.42+.091*(i%3),.931),.127,glass,6)
                        gem((0,.043,.893),(.052,.099,.074),hot,1.34)
                if i%2==0:spike((0,.039,.305),(.048,.287+.043*(i%3),.332),.061,lava,5,1.31)
        if not lord:
            # pockets of solidified ash swept off the lip
            for i in range(5):
                t=i/4
                b.rock((.126*sin(4*t)+.28*t,.231+.367*t,-.061-.449*t),(.215-.062*t,.163-.076*t,.183-.041*t),'paint',[rust,'6b3739',rock,slate,ash][i],1,.36)
            for i in range(8):
                gem((.141+.433*sin(i*2),.271+.0637*i,-.113-.021*i),.031+.012*(i%2),hot if i%3 else rock,1.21 if i%3 else 0)
def volcano_body(lord):
    shell([(1.558,.512,.379),(1.934,.598,.445),(2.341,.647,.462),(2.938,.976,.617),(3.284,.91,.512)],[rust,lava,hot,lava],10,e=1.02,sq=.64)
    basalt([(1.679,.249,.63,.495,0,0),(1.996,.309,.72,.521,0,0),(2.334,.29,.822,.559,0,0),(2.797,.548,1.025,.693,0,0),(3.244,.334,.976,.641,0,0)],10,coal)
    crater(lord)
    for s in signs:
        with mirror(s):
            for j in range(3):
                x=.271+(.288 if lord else .247)*j
                with b.at((x,2.787+j*.122,.625-j*.061),(0,10*j,-20)):
                    column(O,.241,.69-j*.049,glass if lord else rock,6)
                    if lord:
                        collar(.049,.246,.074,coal,gold,6)
                        gem((0,-.144,.221),(.074,.091,.041),hot,1.26)
                        spike((0,.143,.167),(0,.311,.39),.082,slate)
                    else:
                        spike((0,-.185,.213),(.031,.134,.214),.041,lava,4,1.46)
            for j in range(2):
                with b.at((.338+j*.234,2.131+j*.117,.448),(0,13*j,-26)):
                    column(O,.153,.404,rock,5)
            joint((.487,1.411,0),(.174,.209,.165))
            joint((1.232,3,0),(.421,.153,.173))
            if lord:
                chain([(.19+.079*j,2.414+.424*(j/10)**2,.797-.017*j) for j in range(11)],.067,glass)
                chain([(.183+.076*j,2.282+.462*(j/10)**2,.779-.016*j) for j in range(11)],.058,gold)
                chain([(.071+.081*j,2.219+.682*(j/11)**2,-.634-.031*j) for j in range(12)],.069,glass)
    joint((0,3.282,.633),(.158,.18,.281))
    if lord:
        for y,r,d in [(1.59,.581,.473),(1.779,.602,.488),(2.124,.697,.513)]:
            shell([(y-.025,r,d),(y,r*1.059,d*1.079),(y+.036,r,d)],[brass,gold],12,sq=.62,cap=False)
        with b.at((0,2.751,.829)):
            disk(O,.361,.116,coal,12)
            loop((0,0,.071),.311,.041,gold,16)
            disk((0,0,.081),.247,.081,rust,14,1.24)
            for i,a in circ(10):
                with b.at(r=(0,0,a)):
                    spike((0,.229,.141),(0,.153,.19),.065,hot,6,1.42)
                    gem((0,.307,.116),.029,glass)
            gem((0,0,.159),(.124,.174,.073),white,1.48,6)
        for s in signs:
            with mirror(s):
                fault(.081,1.835,.511,.298,.302)
                fault(.261,1.852,-.525,.272,.236,True)
                with b.at((.31,1.693,.492)):
                    disk(O,.081,.053,glass)
                    gem((0,0,.045),.035,hot,1.24)
        scale((0,1.836,.52),.187,.24,glass,gold,.113)
    else:
        scale((0,2.736,.721),.278,.437,coal,slate,.225)
        gem((0,2.77,.846),(.121,.23,.041),hot,1.46)
        for y,z in [(1.874,.522),(2.194,.566),(2.54,.699)]:
            fault(.086,y,z,.244,.321)
            fault(.117,y,-z,.291,.454,True)
def volcano_head(lord):
    with b.at((0,3.276,.795 if lord else .732)):
        if lord:
            shell([(.017,.107,.135,0,.052),(.172,.246,.261),(.502,.284,.261),(.682,.184,.211)],[gold,hot,white],10,e=1.07)
            for s in signs:
                with mirror(s):
                    with b.at((0,0,.292),(0,31,0)):
                        plate([(.012,.297),(.252,.33),(.346,.542),(.039,.487)],.027,.114,coal,slate)
                        plate([(.076,.036),(.236,.141),(.304,.303),(.089,.217)],.02,.103,glass,rock)
                        spike((.066,.268,.039),(.238,.306,.046),.031,white,5,1.64)
                        spike((.204,.128,.091),(.143,-.071,.127),.043,brass)
                    loop((.327,.142,.034),.091,.02,gold,10)
                    gem((.327,.043,.034),(.048,.087,.038),hot,1.25)
            for i,a in circ(9):
                with b.at(r=(0,a,0)):
                    h=1.124 if i==0 else .981-.129*(i%2)
                    curl([(0,.384,.232,.109),(0,.639,.302,.119),(0,h,.422,0)],[glass,coal],7)
                    spike((0,.605,.409),(0,h-.044,.437),.042,gold,5)
                    gem((0,.597,.422),(.044,.066,.037),hot,1.43)
            collar(.543,.416,.071,brass,gold,12)
            flame((0,.536,0),.193,.528)
            spike((0,.49,.387),(0,.192,.415),.064,gold,6)
        else:
            basalt([(.093,.182,.269,.199,0,.164),(.317,.213,.347,.251,0,.12)],8,rock)
            box((0,.198,.322),(.49,.096,.113),hot,.021,P,1.56)
            for s in signs:
                with mirror(s):
                    column((.275,.145,.113),.106,.315,coal,6,-19)
                    spike((.257,.302,.277),(.014,.199,.446),.078,rock)
            gem((0,.186,.406),(.057,.077,.032),white,1.59)
def volcano_leg(lord):
    shell([(.097,.314,.393,0,.077),(.347,.312,.313),(.764,.36,.361),(1.272,.248,.236)],[rust,lava,hot],8,e=.98)
    basalt([(.149,.298,.414,.545,0,.142),(.439,.223,.363,.374,0,0),(.817,.431,.399,.394,0,.043),(1.174,.205,.306,.312,0,0)],8,coal if lord else rock)
    for j in range(3):
        column(((j-1)*.241,.185,.561-.062*abs(j-1)),.153,.349 if j==1 else .283,rock,6,-7*(j-1))
    fault(-.119,.62,.435,.373,.49)
    if lord:
        collar(.408,.402,.119,glass,gold,10)
        collar(1.163,.343,.082,coal,brass,10)
        for s in signs:
            with mirror(s):
                with b.at((.384,.831,.08),(0,90,0)):
                    scale(O,.228,.269,glass,slate,.121)
                    loop((0,.027,.069),.138,.028,brass,10)
                    gem((0,.026,.081),(.067,.109,.052),hot,1.28)
        scale((0,.858,.426),.236,.296,glass,gold,.147)
        gem((0,.89,.513),(.069,.161,.043),lava,1.38)
        for j in range(3):
            gem((.231*(j-1),.186,.695-.071*abs(j-1)),(.042,.081,.037),gold)
        fault(.089,.625,-.357,.332,.274,True)


def maul():
    # The arm is the haft. Basalt striking faces, front and rear.
    with b.at((0,1.032,.164),(0,36,0)):
        with b.at(r=(90,0,0)):
            shell([(-.964,.449,.449),(-.461,.48,.48),(.458,.479,.479),(.96,.458,.458)],lava,8,e=1.03)
            basalt([(-.862,.296,.576,.576,0,0),(-.543,.25,.54,.54,0,0),(0,.752,.526,.526,0,0),(.543,.25,.54,.54,0,0),(.862,.296,.576,.576,0,0)],8,glass,pi/8)
            for s in signs:
                collar(.674*s,.582,.091,brass,gold,8)
                collar(.391*s,.563,.069,glass,brass,8)
        for s in signs:
            with b.at(k=(1,1,s)):
                disk((0,0,1.008),.413,.066,coal,12)
                loop((0,0,1.061),.344,.034,hot,12,4,1.31)
                disk((0,0,1.073),.267,.072,rock,8)
                for j,a in circ(8):
                    with b.at(r=(0,0,a)):
                        gem((0,.434,1.016),(.059,.078,.039),gold)
                        spike((0,.207,1.117),(0,.035,1.119),.034,lava,5,1.24)
        with b.at((.502,0,0),(0,90,0)):
            scale(O,.412,.455,coal,brass,.146)
            gem((0,0,.085),(.221,.274,.064),hot,1.39,6)
def volcano_arm(lord,s):
    shell([(.873,.331,.302),(1.851,.392,.397),(2.544,.294,.293),(3.171,.351,.362)],[lava,hot,lava],8,e=1.19)
    basalt([(1.503,.23,.421,.451,0,0),(1.886,.417,.437,.446,0,0),(2.331,.343,.346,.369,0,0),(2.692,.238,.442,.467,0,0),(3.118,.536,.532,.519,0,0)],8,coal if lord else rock,pi/8)
    for j in range(3):
        x=.286*(j-1)
        column((x,3.374+.132*j+(.107*s if not lord else 0),-.021),.225,.532+.086*j,rock if j!=1 else coal,6,7-13*j)
        gem((x,3.39,.198),(.038,.14,.052),hot,1.23)
    fault(-.118,1.698,.432,.371,.314)
    if not lord:
        for j in range(3):
            with b.at((.341,3.06,.236-j*.238),(0,90,0)):
                curl([(0,-.131,.015,.117),(0,.141,.231,.091),(0,.311+j*.052,.362,0)],[rock,slate],5)
        fault(.018,2.865,.506,.456,.614)
        fault(-.064,2.865,-.506,.456,.584,True)
        gem((.003,3.117,.512),(.102,.144,.037),lava,1.24)
    else:
        for j in range(2):
            with b.at((0,2.329,.354),(0,0,180*j)):
                spike((.12,0,0),(-.068,.122,.027),.052,hot,5,1.28)
    if lord:
        for j,y in enumerate([1.61,2.098,2.668,3.281]):
            collar(y,[.453,.463,.472,.551][j],.102,glass,gold,10)
        for j,a in circ(10):
            with b.at(r=(0,a,0)):
                gem((0,2.679,.487),.038,gold)
                gem((0,1.599,.462),.047,brass)
                if 0<j<6:
                    column((0,3.443+.067*j,.399),.148,.528+.037*j,glass,5)
                    spike((0,3.566,.424),(0,3.69+j*.079,.619),.068,lava,5,1.25)
        for i in range(2):
            chain([(.439*cos(j*pi/8),1.99-.218*sin(j*pi/8)+i*.211,.47*sin(j*pi/8)) for j in range(9)],.093,glass)
        for a in (0,90,180):
            with b.at(r=(0,a,0)):
                disk((0,3.061,.49),.263,.073,glass,10)
                loop((0,3.061,.549),.222,.026,brass,12)
                gem((0,3.061,.558),(.117,.183,.067),hot,1.3)
        fault(-.07,1.723,-.424,.33,.318,True)
    if s<0 and lord:maul()
    else:
        basalt([(1.006,.572,.423,.386,0,.018)],8,coal)
        for j in range(3):
            x=(j-1)*.261
            column((x,.916+.054*abs(j-1),.331),.151,.517,glass if lord else rock,6)
            if lord:
                gem((x,1.043,.479),(.067,.097,.041),gold)
                spike((x,.842,.407),(x,.619,.494),.078,coal,6)
            else:spike((x,.817,.474),(x,1.138,.465),.04,lava,4,1.27)
        column((-.353,1.147,.17),.161,.36,rock,6,-21)
def volcano(lord):
    start('kilnlord' if lord else 'magma')
    k=2.5 if lord else 1
    ax=2.028 if lord else 1.994
    with part('body',(0,1.533*k,0)),b.at(k=k):
        volcano_body(lord)
        with b.far():
            shell([(1.537,.58,.437),(2.101,.691,.526),(2.44,.852,.601),(3.19,1.034,.697),(3.683,.769,.667,0,-.361)],[rock,lava,coal,rock],10 if lord else 6)
            gem((0,2.716,.706),(.281,.317,.161),hot,1.34,6)
            if lord:
                for i,a in circ(10):
                    with b.at((0,3.479,-.529),(0,a,0)):
                        spike((0,-.313,.544),(0,.453,.913),.235,coal)
                for s in signs:
                    with mirror(s):
                        for i in range(3):column((.314+i*.278,2.893+.101*i,.574),.225,.622,glass,4,-21)
                loop((0,2.716,.823),.334,.041,gold,10,3)
            else:
                gem((0,3.73,-.37),(.544,.166,.433),hot,1.19)
                gem((.14,4.021,-.626),(.277,.367,.229),slate)
    with part('head',(0,3.281*k,(.769 if lord else .706)*k)),b.at(k=k):
        volcano_head(lord)
        with b.far():
            shell([(3.28,.192,.237,0,.824),(3.471,.319,.274,0,.779),(3.565,.312,.27,0,.793),(3.817 if lord else 3.687,.319,.259,0,.745)],[coal,hot,rock],8 if lord else 5)
            gem((0,3.51,1.038),(.237,.069,.071),hot,1.33)
            if lord:
                for i,a in circ(7):
                    with b.at((0,3.777,.732),(0,a,0)):
                        spike((0,0,.277),(0,.62-.131*(i%2),.451),.149,coal)
                gem((0,3.94,.756),(.236,.396,.188),hot,1.38)
    for s in signs:
        with part(split_leg(s),(s*k*.493,1.235*k,0)),b.at(k=k),mirror(s),b.at((.493,0,0)):
            volcano_leg(lord)
            with b.far():
                shell([(0,.421,.562,0,.162),(.491,.366,.381),(.601,.374,.387),(1.206,.36,.36)],[coal,lava,rock],8 if lord else 5)
                if lord:
                    for j in range(3):box(((j-1)*.251,.144,.556),(.213,.285,.237),rock)
                    gem((0,.842,.375),(.143,.193,.061),hot,1.18)
        with part(split_arm(s),(s*ax*k,3*k,0)),b.at(k=k),mirror(s),b.at((ax,0,0)):
            volcano_arm(lord,s)
            with b.far():
                shell([(.669,.429,.455,0,.054),(1.916,.471,.448),(2.184,.33,.327),(2.552,.352,.344),(2.754,.522,.493),(3.412,.493,.48)],[rock,lava,coal,lava,rock],7 if lord else 5)
                if lord:
                    for j in range(3):column(((j-1)*.27,3.39+j*.107,0),.232,.704,glass,4,9-16*j)
                    gem((0,3.028,.491),(.133,.217,.068),hot,1.27)
                    if s<0:
                        with b.at((0,1.032,.164),(90,36,0)):
                            shell([(-1,.543,.543),(-.708,.577,.577),(-.553,.513,.513),(.553,.513,.513),(.708,.577,.577),(1,.543,.543)],[glass,gold,coal,gold,glass],8)
                else:spike((.114,3.179,0),(.435,3.98,0),.31,rock,4)
    finish()
def magma():volcano(False)
def kilnlord():volcano(True)

def horizon():
    # Second, static reduction only, for the very last LOD of the assembled mesh.
    with b.far():
        if who in air:
            gem((0,1.63,0),(.71,.69,.259),night if who=='gazer' else glass,0,6)
            gem((0,1.63,.249),(.319,.342,.151),light,1.32,5)
            spike((0,1.321,-.261),(0,.591,-.343),.276,plum if who=='gazer' else blue,4)
            if who=='gazer':
                for s in signs:
                    spike((s*.347,1.578,-.31),(s*.791,2.179,-.411),.257,grape,4)
        elif who=='gnasher':
            gem((0,1.198,.115),(.489,.482,1.307),night)
            gem((0,1.234,1.324),(.47,.516,.61),plum)
            gem((0,1.141,1.765),(.316,.196,.231),acid,1.31)
            for s in signs:
                for z in (.492,-.626):spike((s*.529,1.448,z),(s*.523,0,z+.189),.233,night,3)
            spike((0,1.109,-.784),(.169,1.751,-2),.147,grape,4)
        elif who in ('imp','cinder'):
            impish=who=='imp'
            y=height[who]
            with b.at(k=y):
                gem((0,.487,0),(.144,.182,.108),plum if impish else rock)
                gem((0,.737 if impish else .781,0),(.174 if impish else .083,.134,.13),grape if impish else coal)
                gem((0,.485,.104),(.086,.121,.061),light,1.31)
                for s in signs:
                    with mirror(s):
                        curl([(.198,.662 if not impish else .528,0,.048),(.228,.231 if impish else .321,.061,.044)],night if impish else glass,4)
                        curl([(.061,.386,0,.054),(.085,0,.031,.066)],night if impish else lava,4)
                        if impish:
                            spike((.11,.77,0),(.166,1,0),.061,bone,4)
                            spike((.102,.526,-.145),(.473,.591,-.31),.119,grape,4)
                if not impish:spike((0,.796,0),(.03,1,-.066),.091,hot,4,1.2)
        else:
            demon=who in ('brute','tyrant')
            boss=who in lords
            c=night if demon else rock
            x=pivots[who]['arm_l'][0]/(height[who]/(4 if demon else 4.4))
            with b.at(k=height[who]/(4 if demon else 4.4)):
                curl([(0,1.486,0,.561),(0,3.126,0,1.066)],c,4)
                gem((0,2.434,.723),(.424,.561,.25),light,1.23)
                gem((0,3.391,.451),(.411,.528,.362),plum if demon else coal)
                for s in signs:
                    with mirror(s):
                        curl([(.436,0,.134,.409),(.436,1.31,0,.329)],c,4)
                        curl([(x,.684,0,.409),(x,3.269,0,.564 if demon else .634)],c,4)
                        if demon:spike((.206,3.44,.431),(.522,4,.448),.181,bone,3)
                        if who=='tyrant':spike((.559,3.117,-.763),(2.124,.628,-2.06),.742,grape,5)
                if who=='tyrant':
                    spike((-x,1.434,0),(-2.491,.218,1.94),.298,bone,5)
                    gem((x,1.765,.594),.297,acid,1.34)
                if who=='kilnlord':
                    box((-x,1.074,.106),(1.416,1.228,1.844),glass)
                    spike((0,3.604,.476),(0,4.4,.533),.336,hot,5,1.29)
if __name__=='__main__':main()

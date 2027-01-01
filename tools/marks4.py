"""The four late monuments. Blender -b --factory-startup --python marks4.py
Optional after -- : country names, --quick, --check, --review (render existing),
--round=5/6/7/8 (six views), --motion. Preview and assembly adapted from MARKS3_EXAMPLE.
"""
import os,sys,math,contextlib,runpy
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,mathutils
from kit import B,rot,frame,norm,np,GAME
from math import sin,cos,radians as rad,pi,sqrt,atan2,degrees
from PIL import Image
A=np.array
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out=os.path.join(GAME,'..','pictures')
W='planks'; M='brushed'; P='paint'; G='gold'; F='fabric'; S='flags'
oak='d89963'; dark='583245'; ink='273043'; brass='efad54'; lit='ffad41'; honey='ffe994'
jobs={}
def site(fn):
    jobs[fn.__name__]=fn
    return fn
@contextlib.contextmanager
def piece(key='',p=(0,0,0),axis='y',rate=0,swing=0):
    if key: motions.setdefault(key,[filename(key),1,*p,axis,rate,swing])
    global b
    old=b
    if key not in parts: parts[key]=(B(512+len(parts)),p)
    b=parts[key][0]
    if far:
        with b.far(): yield
    else: yield
    b=old
def at(*a,**kw): return b.at(*a,**kw)
def yaw(d,p=(0,0,0)): return b.at(p,(0,d,0))
def point(d,r,y=0): return (r*sin(rad(d)),y,r*cos(rad(d)))
def box(p,s,c,l=M,v=0,e=0,col=False,t=1):
    b.box(p,s,l,c,0 if far or not v else max(.071,v),emit=e,taper=t)
    if col and not far and b is parts[''][0]: b.colbox(p,s)
def block(p,s):
    if not far:b.colbox(p,s)
def beam(a,z,w,d,c,l=W,v=0,e=0,col=False):
    a=A(a);z=A(z);u=z-a
    with at((a+z)/2,(-degrees(atan2(u[1],math.hypot(u[0],u[2]))),degrees(atan2(u[0],u[2])),0)):
        box((0,0,0),(w,d,np.linalg.norm(u)),c,l,v,e,col)
def count(k):
    return sum(len(d['p']) for ds in k.values() for d in ds)
def card_material(module):
    # Use the same masks as the game's cards atlas in the local Cycles review.
    import textures
    m=module['material']('surface')
    t=m.node_tree
    bs=t.nodes['Principled BSDF']
    img=bpy.data.images.get('marks4 foliage')
    if img is None:
        mask=np.zeros((256,2048,4),dtype='f4')
        for i,k in [(0,'broad'),(2,'fern'),(6,'vine')]:
            mask[:,i*256:i*256+256]=textures.card(k,i+5)[::2,::2]/255.
        img=bpy.data.images.new('marks4 foliage',width=2048,height=256,alpha=True)
        img.pixels.foreach_set(mask[::-1].flatten())
    tex=t.nodes.new('ShaderNodeTexImage')
    tex.image=img
    t.links.new(tex.outputs['Alpha'],bs.inputs['Alpha'])
    bs.inputs['Emission Strength'].links and t.links.remove(bs.inputs['Emission Strength'].links[0])
    bs.inputs['Emission Strength'].default_value=0
    mix=t.nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.72
    t.links.new(tex.outputs['Color'],mix.inputs[2])
    t.links.new(next(n for n in t.nodes if n.type=='VERTEX_COLOR').outputs[0],mix.inputs[1])
    t.links.new(mix.outputs[0],bs.inputs['Base Color'])
    # Approximate transmitted skylight through two-sided leaves.
    t.links.new(mix.outputs[0],bs.inputs['Emission Color'])
    m['foliage']=1
    return m

def study(country,shots):
    # Use the supplied preview shader and Blender glTF importer. Assemble at rest
    # before aiming the camera, and put the preview ground at actual grade.
    argv=sys.argv
    sys.argv=['preview.py','--']
    module=runpy.run_path(os.path.join(os.path.dirname(__file__),'preview.py'))
    sys.argv=argv
    scene=bpy.context.scene
    quick='--quick' in args
    scene.cycles.samples=2 if quick else 7
    scene.cycles.max_bounces=2
    scene.cycles.transparent_max_bounces=32
    scene.render.threads_mode='AUTO'
    scene.render.image_settings.file_format='PNG'
    scene.view_settings.look='AgX - Medium High Contrast'
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    objects=[]
    for key,(obj,p) in parts.items():
        bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models',filename(key)+'.glb'))
        for o in bpy.context.selected_objects:
            if o.type!='MESH':continue
            base=o.name.split('.')[0]
            if base not in ('mesh','far','det'):
                o.hide_render=True
                continue
            o.location=(p[0],-p[2],p[1])
            module['opt'].update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
            for s in o.material_slots:
                glass=s.material.name.split('.')[0]=='g'
                s.material=card_material(module) if s.material.name.split('.')[0]=='l' else module['material']('surface')
                if glass:s.material.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.18
            objects.append((o,base=='far'))
    bpy.ops.mesh.primitive_plane_add(size=5000)
    g=bpy.context.object;mat=bpy.data.materials.new('Ground');mat.use_nodes=True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.102,.12,.12,1);g.data.materials.append(mat)
    world=bpy.data.worlds.new('Sky');scene.world=world;world.use_nodes=True
    sun=bpy.data.lights.new('light','SUN');sun.angle=.095
    ob=bpy.data.objects.new('light',sun);scene.collection.objects.link(ob);ob.rotation_euler=(rad(44),0,rad(-33))
    cam=bpy.data.cameras.new('Camera');co=bpy.data.objects.new('Camera',cam);scene.collection.objects.link(co);scene.camera=co
    for key,(q,offset) in parts.items():
        for p in q.anchor.values():
            x,y,z=A(p)+offset
            L=bpy.data.lights.new('warm','POINT');L.energy=430;L.color=(1,.41,.115);L.shadow_soft_size=.75
            lamp=bpy.data.objects.new('lamp',L);scene.collection.objects.link(lamp);lamp.location=(x,-z,y)
    h,ang,foot=angles[country]
    for v in shots:
        night=v.endswith('night')
        for o,f in objects:o.hide_render=f!=(v.startswith('far'))
        world.node_tree.nodes['Background'].inputs[0].default_value=(.066,.105,.204,1) if night else (.38,.51,.76,1)
        for mat in bpy.data.materials:
            if mat.get('foliage'):
                mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.056 if night else .54
        sun.energy=.73 if night else 3.65
        sun.color=(.5,.68,1) if night else (1,.92,.8)
        w=(352 if quick else 800) if not v.startswith('far') else (192 if quick else 384)
        scene.render.resolution_x=scene.render.resolution_y=w
        d={'back':ang+158,'side':ang+81,'front':0,'night':ang-28}.get(v,ang)
        radius=600 if v.startswith('far') else 80
        altitude=h*(.38,.52,.32,.45)[(stage-1)%4] if radius<600 else 1.7
        if country=='golden' and radius<600:
            altitude=31 if stage==7 else 24
            if stage>=8:d=-9 if night else 8
        if v=='toes':
            co.location=(-29,-78,6);target=(-14,-51,9);cam.lens=24
        elif v=='lap':
            co.location=(11,-49,54);target=(4,-18,32);cam.lens=24
        elif v=='climb':
            co.location=(27,-35,47);target=(20,2,52);cam.lens=22
        elif v=='harbour':
            co.location=(56,-29,8);target=(31,0,19);cam.lens=19
        elif v.startswith('foot'):
            x,z,xx,yy,zz=foot
            co.location=(x,-z,1.70);target=(xx,-zz,yy);cam.lens=20
        else:
            x,y,z=point(d,radius,altitude)
            co.location=(x,-z,y);target=(0,0,h*.49)
            cam.lens=36*radius/(h*(1.65 if v.startswith('far') else framing.get(country,1.48)))
        co.rotation_euler=(mathutils.Vector(target)-co.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=os.path.join(out,'round'+str(stage),filename('')+'_'+v+'.png')
        bpy.ops.render.render(write_still=True)

import json
from math import tau,ceil,hypot
def filename(k):return 'lm_'+country+('_'+k if k else '')
angles={}
framing=dict(golden=2.29,silver=1.61,halcyon=1.79,mother=1.95)
def walk(p):
    if not far :
        trail.append((b.M@np.r_[p,1])[:3])

def check_walk(q):
    if not trail:return
    from mathutils.bvhtree import BVHTree
    V=np.concatenate(q.col).reshape(-1,3)
    tree=BVHTree.FromPolygons(V.tolist(),np.arange(len(V)).reshape(-1,3).tolist(),all_triangles=True)
    issues=[]
    # An entirely enclosed player also needs to fail, even when the first
    # ray to an overhead face would extend beyond the test length.
    boxes=A(q.col)
    normals=norm(np.cross(boxes[:,:,1]-boxes[:,:,0],boxes[:,:,2]-boxes[:,:,0]))
    for p in trail:
        inside=(((p+[0,.11,0]-boxes[:,:,0])*normals).sum(-1)<-1e-5).all(1)
        if inside.any():issues.append((p.round(2).tolist(),'inside %d'%np.argmax(inside)))
        hit=tree.ray_cast(p+[0,.10,0],(0,-1,0),.21)
        head=tree.ray_cast(p+[0,.11,0],(0,1,0),2.49)
        if hit[0] is None or head[0] is not None:
            issues.append((p.round(2).tolist(),'gap' if hit[0] is None else 'box %d'%(head[2]//12)))
    V=np.concatenate([d['p'] for d in q.k['s']]).reshape(-1,3)
    geom=BVHTree.FromPolygons(V.tolist(),np.arange(len(V)).reshape(-1,3).tolist(),all_triangles=True)
    obs=[]
    for p in trail:
        g=geom.ray_cast(p+[0,.13,0],(0,1,0),2.5)
        if g[0] is not None:obs.append([*p.round(1).tolist(),round(g[3],1)])
    print('HEAD',country,len(obs),obs[::max(1,len(obs)//14)],flush=True)
    print('WALK',country,len(trail),len(issues),issues[:6],issues[-3:],flush=True)
def check_motion():
    # Broad contact audit, including intended connections to shafts and pivots.
    from mathutils.bvhtree import BVHTree
    def body(q,p,rotation):
        t=np.concatenate([d['p'] for d in q.k['s']])@rotation.T+p
        return BVHTree.FromPolygons(t.reshape(-1,3).tolist(),np.arange(t.size//3).reshape(-1,3).tolist(),all_triangles=True),t
    base,_=body(parts[''][0],A([0,0,0]),np.eye(3))
    for k,(_,scale,x,y,z,axis,rate,swing) in motions.items():
        nums=[];centres=[]
        for a in (np.linspace(-swing,swing,7) if swing else np.arange(16)*tau/16):
            R=rot(*(degrees(a) if ax==axis else 0 for ax in 'xyz'))
            moving,t=body(parts[k][0],A([x,y,z]),R)
            ids=list(set(i for i,j in moving.overlap(base)))
            nums.append(len(ids))
            if ids:centres.extend(t[ids].mean(1))
        print('MOTION',country,k,nums, np.round([np.min(centres,0),np.max(centres,0)],1).tolist() if centres else [],flush=True)
def build():
    global country,b,parts,motions,far,trail
    shots=next((x.split('=')[1].split(',') for x in args if x.startswith('--shots=')),[])
    if stage:shots=['far','hero','foot','farnight','night','footnight']
    manifest={}
    for country,fn in jobs.items():
        if any(not x.startswith('--') for x in args) and country not in args:continue
        parts={};motions={};b=None;trail=[]
        for far in (False,True):fn()
        for k,(q,p) in parts.items():finish(q,p)
        connectors()
        check_walk(parts[''][0])
        if '--motion' in args:check_motion()
        near=sum(count(q.k)+count(q.detv) for q,p in parts.values())
        low=sum(count(q.farv) for q,p in parts.values())
        lights=sum(len(q.anchor) for q,p in parts.values())
        print('COUNTS',country,near,low,'boxes',sum(len(q.col) for q,p in parts.values()),'lights',lights,flush=True)
        assert lights<=4 and all(len(c)==12 for q,p in parts.values() for c in q.col)
        if '--quick' not in args:assert near<=130000 and low<=1600
        points=[]
        for key,(q,p) in parts.items():
            for mesh in [q.k,q.farv]:
                assert all(np.isfinite(d[k]).all() for d in mesh['s'] for k in ('p','n','uv','u2','c'))
            points.append(np.concatenate([d['p'] for ds in q.k.values() for d in ds]).reshape(-1,3)+p)
            print('PART',filename(key),count(q.k)+count(q.detv),count(q.farv),flush=True)
            if not ('--review' in args or '--check' in args):q.even();q.save(filename(key),0 if '--quick' in args else (6 if key else 10),18,ground=not key)
        lo=np.concatenate(points).min(0);hi=np.concatenate(points).max(0)
        print('BOUNDS',country,lo.round(2),hi.round(2),'SIZE',(hi-lo*[1,0,1]).round(1),flush=True)
        manifest[filename('')]=list(motions.values())
        if shots:
            study(country,shots)
            sheet(country,shots)
    if '--list' in args:
        path=os.path.join(GAME,'..','marks.json')
        if len(manifest)!=4 and os.path.exists(path):
            with open(path) as f:manifest={**json.load(f),**manifest}
        with open(path,'w') as f:
            json.dump(manifest,f,indent=2)
            f.write('\n')


from kit import hexc
stage=next((int(a[-1]) for a in args if a.startswith('--round=')),0)
def sheet(c,shots):
    path=os.path.join(out,'round'+str(stage))
    im=Image.new('RGB',(912,704))
    for i,s in enumerate(shots):
        w=(208,352,352)[i%3]
        with Image.open(os.path.join(path,'lm_'+c+'_'+s+'.png')) as pic:
            im.paste(pic.resize((w,w),Image.Resampling.LANCZOS),((0,208,560)[i%3],352*(i//3)+(352-w)//2))
    im.save(os.path.join(path,c+'.jpg'),quality=94)
    if stage<3 or stage in (5,6):return
    # Direct contact prints of the most recent full-size views.
    for label,views in [('landmarks',('hero','hero')),('approach',('foot','footnight'))]:
        files=[]
        for key in jobs:
            paths=[os.path.join(out,'round'+str(i),'lm_'+key+'_hero.png') for i in (9,8,7,4,3)]
            source=next((f for f in paths if os.path.isfile(f)),None)
            if source:files.append(source)
        if len(files)<4:return
        pages=1 if label=='landmarks' else 2
        printout=Image.new('RGB',(1600*pages,1600))
        for i,source in enumerate(files):
            for side in range(pages):
                shot=source.replace('_hero.png','_'+views[side]+'.png')
                if not os.path.exists(shot):return
                with Image.open(shot) as image:
                    printout.paste(image,(((i%2)*pages+side)*800,(i//2)*800))
        printout.save(os.path.join(out,label+'.jpg'),quality=95)

def finish(q,offset):
    # Chisel marks and runoff. Keep the same pigment at shared positions.
    q.solids.clear() # use the explicit bevels, not a second pass
    # Tiny standalone fittings are only present at close range.
    for kind,ds in q.k.items():
        tiny=[d for d in ds if np.ptp(d['p'].reshape(-1,3),axis=0).max()<.2]
        if tiny:
            ids={id(d) for d in tiny}
            q.k[kind]=[d for d in ds if id(d) not in ids]
            q.detv.setdefault(kind,[]).extend(tiny)
    for k in (q.k,q.detv,q.farv):
        for d in k.get('s',[]):
            x,y,z=(d['p']+offset).transpose(2,0,1)
            a=np.sin(.67*x+.48*z+.15*y+np.sin(.54*z))*.075+np.cos(1.3*z-.91*x+.12*y)*.065
            wash=np.clip((y+1)/8,0,1)
            strength=.85+.13*np.clip(y/72,0,1)+a+.09*d['n'][...,1]
            rgb=np.stack([strength*(.55+.45*wash),strength*(.61+.39*wash),strength*(.48+.52*wash)],-1)
            d['c'][...,:3]*=np.where(d['u2'][...,1:]>0,1,rgb)
def u(a=0,z=1):return b.r.uniform(a,z)
def pick(p):return p[int(b.r.integers(len(p)))]
def hue(c,k):return hexc(c)*k
def mesh(rows,c,l=M,e=0,rev=False,both=False,wrap=False,smooth=True,colors=None):
    # Connected stations. Winding follows tangent across then tangent along.
    V=A(rows,float);m,n,_=V.shape
    i,j=np.indices((m-1,n if wrap else n-1)).reshape(2,-1)
    a=i*n+j;d=i*n+(j+1)%n
    I=np.stack([a,d,d+n,a,d+n,a+n],1).reshape(-1,3)
    if rev:I=I[:,::-1]
    T=V.reshape(-1,3)[I];N=None
    if smooth:
        v=np.zeros((n*m,3));g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
        for j in range(3):np.add.at(v,I[:,j],g)
        N=norm(v)[I]
    tint=c if colors is None else A(colors).reshape(-1,3)[I]
    b.tri(T,N,None,l,tint,emit=e)
    if both:b.tri(T[:,::-1],None if N is None else -N[:,::-1],None,l,tint if colors is None else tint[:,::-1],emit=e)
def curve(rows,k):
    if k==1:return rows
    p=A([rows[0],*rows,rows[-1]],float);o=[]
    for a,h,j,d in zip(p,p[1:],p[2:],p[3:]):
        for t in np.arange(k)/k:o.append(h+.5*t*(j-a+t*(2*a-5*h+4*j-d+t*(3*(h-j)+d-a))))
    return o+[p[-2]]
def tube(rows,c,l=M,n=12,k=1,sq=1,cap=True,e=0):
    R=curve([(*p[:3],p[3],p[-1]) for p in rows],k)
    b.loft([(p[:3],max(.008,p[3]),max(.008,p[-1]),None) for p in R],l,c,n,emit=e,cap=cap,sq=sq,us=max(1,round(rows[0][3]*2)))
    # On strongly bent profiles the total chord can face back toward the first station.
    g=(b.detv if b.det and not far else b.cur)['s'][-1]
    P=g['p'];bad=(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])*g['n'].mean(1)).sum(1)<0
    if bad.any():
        for key,val in g.items():
            val=val.copy();val[bad]=val[bad,::-1];g[key]=val
def line(ps,r,c,l=M,n=6,k=1,e=0,cap=False):tube([(*p,r) for p in ps],c,l,n,k,cap=cap,e=e)
def post(p,r,h,c,l=M,n=12,top=None,e=0):
    x,y,z=p;tube([(x,y,z,r),(x,y+h,z,r if top is None else top)],c,l,n,e=e)
def oval(p,s,c,l=M,n=16,e=0,sq=1):
    x,y,z=p;w,h,d=s
    tube([(x,y+h*sin(a),z,w*cos(a),d*cos(a)) for a in np.linspace(-1.55,1.55,max(4,n//3+1))],c,l,n,sq=sq,cap=False,e=e)
def ring(p,r,w,h,c,l=M,n=48,vertical=False,e=0,lo=0,hi=360,m=5):
    with at(p,(90 if vertical else 0,0,0)):
        mesh([[point(d,r+w*cos(a),h*sin(a)) for a in np.arange(m)*tau/m] for d in np.linspace(lo,hi,n+1)],c,l,e,rev=True,wrap=True)
iron='38403e';bronze='796047';gilt='c59858';timber='ac7951';rope='b4986a';amber='ffab54';chalk='e9dfc2';moss='74733b';rock='lightrock'
def lamp(p,h=2.7):
    with at(p):
        post((0,-1,0),.21,h+.78,timber,W,9,.14);block((0,h/2-.45,0),(.4,h+1,.4))
        post((0,h-.44,0),.42,.17,bronze,M,12,.36)
        post((0,h-.27,0),.29,.66,amber,P,12,.35,.92)
        post((0,h+.39,0),.52,.36,iron,M,12,.13)
        with b.detail():
            for a in range(0,360,60):line([point(a,.3,h-.3),point(a,.36,h+.43)],.034,iron,n=5)
            ring((0,h+.79,0),.14,.033,.033,gilt,n=12,vertical=True,m=4)
        b.mark('warm',(0,h+.14,.55))
def grass(p,size=1,c='ba9847',n=18):
    T=[];C=[]
    for i in range(n):
        a=u(0,tau);x=cos(a);z=sin(a);v=A(p)+size*A([x*u(0,.65),-.13,z*u(0,.65)])
        h=size*u(.52,1.42);d=h*u(.04,.13)*A([-z,0,x])
        q=v+h*A([x*.22,.65,z*.22]);tip=v+h*A([x*.65+.23,1,z*.5])
        T.extend([[v-d,v+d,q+d*.6],[v-d,q+d*.6,q-d*.6],[q-d*.6,q+d*.6,tip]])
        col=hue(c,u(.69,1.24));C.extend([[col*.32,col*.32,col],[col*.32,col,col],[col,col,col*1.4]])
    b.tri(T,None,None,'lightthatch',C);b.tri(A(T)[:,::-1],None,None,'lightthatch',A(C)[:,::-1])
def bank(p,r,c,plant=moss,n=4):
    x,y,z=p
    b.rock(p,(r,.52*r,r*.82),rock,c,2,.48,smooth=True)
    if r>2:block((x,y-.14*r,z),(1.37*r,.82*r,1.08*r))
    for i in range(n):
        a=u(0,tau);t=r*u(.78,1.48);w=r*u(.07,.31)
        pt=x+t*cos(a),y,z+t*.8*sin(a)
        b.rock(pt,(w,.85*w,w*1.18),'crag',hue(c,u(.62,1.25)),1)
        if i%3==0 and plant:grass(pt,min(1.5,w*1.55),plant,6)
def flight(p,a,h,run,c,l=S,w=4,rails=True):
    with yaw(a,p):
        N=ceil(h/.285);t=run/N
        for i in range(N):
            y=h*(i+1)/N;z=-t*(i+.5)
            block((0,y-.23,z),(w,.46,t+.002))
            # rounded, dished nosing
            with at((0,y,z),(0,90,0)):
                v=t*.5
                b.extr([(-v,-.45),(v,-.45),(v,0),(-v+.075,0),(-v,-.09)],w+u(0,.14),l,hue(c,u(.72,1.08)))
                D=b.k['s'][-1];X=(D['p']-b.M[:3,3])@b.M[:3,2];D['p'][...,1]-=.043*np.clip(1-(X*2/w)**2,0,1)
            for x in (-1.5,0,1.5):walk((x,y,z))
        for s in (-1,1):
            x=s*(w*.5+.06)
            beam((x,-.25,0),(x,h-.25,-run),.31,.55,c,l,.08)
            if not rails:continue
            steps=ceil(run/4)
            for j in range(steps+1):
                y=h*j/steps;z=-run*j/steps
                post((x,y-.54,z),.15,1.81,timber,W,5,.115)
                block((x,y+.49,z),(.24,1.4,.24))
                if j:
                    d=run/steps;g=h/steps
                    with b.detail():line([(x,y-g+1,z+d),(x,y-g/2+.81,z+d/2),(x,y+1,z)],.071,rope,'leather',4,1)
                    with at((x,y+.5-g/2,z+d/2),(degrees(atan2(g,d)),0,0)):block((0,0,0),(.13,1,d*1.19))
def deck(p,w,d,c,l=W):
    x,y,z=p;box((x,y-.48,z),(w,.96,d),c,l,.14,col=True)
def hut(p):
    with at(p):
        box((0,1.64,0),(6.9,3.4,4.8),'d2b082','ashlar',.14,col=True)
        b.extr([(-3.4,3.2),(0,5.3),(3.4,3.2)],4.8,W,timber)
        for s in (-1,1):
            with at((s*2,4.04,0),(0,0,-s*31)):
                for i in range(4):box((s*(i-1.5)*1.21,-i*.062,0),(1.44,.47,6.1),pick(['7a4633','884f37','743a29']),'lightthatch',.11)
            box((s*3.22,1.7,2.44),(.25,3.35,.32),timber,W,.08)
        box((-1.68,1.28,2.45),(1.49,2.6,.17),'815237',W)
        box((1.3,1.91,2.46),(2,1.63,.21),iron,W,.09)
        box((1.3,1.91,2.58),(1.62,1.29,.04),amber,P,e=.79)
        with b.detail():
            for x in (.98,1.62):box((x,1.91,2.63),(.086,1.38,.13),timber,W)
        b.mark('warm',(1.3,2,3))
        box((2,4.8,-1.6),(1.02,4,1.13),'8b7962','bricks',.11)
        box((2,6.75,-1.6),(1.31,.38,1.42),bronze,'bricks',.09)


# Reaper's Rest. Half landings either end of a flight share the same
# four-metre square. The cuts are made in world space, after posing.
pilgrim=[(-12,0,60),(-12,20,16),(2,26,16),(2,34,30),(22,44,30),(22,48,11),(22,58,-8)]
def passages():
    for i,(x,y,z) in enumerate(pilgrim):
        if i:
            yield (x,y,z),0,2,2,0
        if i+1==len(pilgrim):break
        X,Y,Z=pilgrim[i+1]
        d=math.hypot(X-x,Z-z)
        dx,dz=(X-x)/d,(Z-z)/d
        start=2 if i else 0
        yield (x+dx*start,y,z+dz*start),degrees(atan2(-dx,-dz)),2,d-start-2,Y-y

def excavate():
    # Clip the carved surfaces to five planes per cut. Return the newly
    # exposed edge to the stair bed so even a deep incision has solid sides.
    def edge(p,q,u,v):return p+(q-p)*(u/(u-v))
    wall=[]
    for pos,a,w,d,h in passages():
        R=rot(0,a); L=d if h else 2
        for obj in b.k['s']:
            P=(obj['p']-pos)@R
            x,y,z=P.transpose(2,0,1)
            D=np.stack([w+x,w-x,-z+(0 if h else 2),L+z,y+z*h/L+.16,9-y-z*h/L],-1)
            test=(D.max(1)>1e-6).all(1)
            if not test.any():continue
            ids=np.where(test & (D.min(1)<0).any(1))[0]
            t=[]
            for idx in ids:
                verts=list(np.hstack((P[idx],obj['n'][idx],obj['c'][idx],D[idx])))
                for plane in range(6):
                    outer=[];inner=[]
                    for k,v in enumerate(verts):
                        prev=verts[k-1]
                        f,g=prev[10+plane],v[10+plane]
                        if (f<0)!=(g<0):
                            p=edge(prev,v,f,g)
                            inner.append(p);outer.append(p)
                        (outer if g<0 else inner).append(v)
                    for j in range(2,len(outer)):t.append([outer[0],outer[j-1],outer[j]])
                    verts=inner
                    if not verts:break
                for k,v in enumerate(verts):
                    p=verts[k-1]
                    if not (np.maximum(abs(p[10:14]),abs(v[10:14]))<1e-5).any():continue
                    X,Y=[q[:3]@R.T+pos for q in (p,v)]
                    U,V=[q-[0,s[14]+.12,0] for q,s in ((X,p),(Y,v))]
                    wall.extend([[X,Y,U],[Y,V,U]])
            keep=~test
            k=int(keep.sum())
            if len(t):
                t=A(t);p=t[:,:,:3]@R.T+pos
                n=norm(t[:,:,3:6])
                alt=dict(p=p,n=n,c=t[:,:,6:10],uv=np.stack([p[...,0]+p[...,2],-p[...,1]],-1)/7)
            for key,val in obj.items():
                obj[key]=np.concatenate([val[keep],alt.get(key,np.broadcast_to(val[0],(len(t),*val.shape[1:])))]) if len(t) else val[keep]
        b.k['s']=[q for q in b.k['s'] if len(q['p'])]
    if wall:
        t=A(wall)
        b.tri(t,None,None,rock,'897e66')


def pilgrim_stair():
    for p,a,w,d,h in passages():
        with yaw(a,p):
            if h==0:
                box((0,-1.55,0),(4.14,3.1,4.14),'baab8c',rock,.09,col=True)
                for x in (-1.5,0,1.5):
                    for z in (-1.5,0,1.5):walk((x,0,z))
                continue
            n=ceil(h/.284);run=d/n
            for i in range(n):
                y=(i+1)*h/n;z=-run*(i+.5)
                block((0,y-.4,z),(4,.8,run+.001))
                with at((0,y,z),(0,90,0)):
                    t=run*.5
                    b.extr([(-t,-.68),(t,-.68),(t,0),(-t+.076,0),(-t,-.09)],4.05,rock,hue('c8b890',u(.81,1.03)))
                for x in (-1.5,0,1.5):walk((x,y,z))
            # Stone left under the cut, widening out into the fold below.
            mesh([[(x,t*h+y,-d*t) for x,y in [(-4.6,-7),(-2.16,-.65),(0,-.44),(2.16,-.65),(4.6,-7)]] for t in np.linspace(0,1,7)],'a79a7e',rock)
            for j in range(3):block((0,h*(j+.5)/3-h/6-3,-d*(j+.5)/3),(4.25,5,d/3))

def spray(p,r,c,n=8):
    for j in range(n):
        a=j*2.4;v=A([sin(a),u(-.76,1),cos(a)])
        up=norm(A([v[0]*.6,u(-1,.76),v[2]*.6]))
        w=r*u(.81,1.55)
        b.card(A(p)+v*r*u(.19,.63)-up*w*.53,up,(v[2],u(-.37,.37),-v[0]),w,w,'broad',hue(c,u(.76,1.28)),nrm=v+[0,.85,0],wind=.38)

def sapling(p,h,white=False):
    with at(p,(0,u(0,360),0),h):
        c='e4dacf' if white else '665943'
        tube([(0,-.18,0,.056),(.031,.38,0,.036),(-.06,.68,.07,.021),(.11,.98,0,.008)],c,'palebark' if white else 'bark',6,2,cap=False)
        for i in range(6):
            a=2.4*i;v=.37-i*.05
            tip=(v*sin(a),.56+i*.083,v*cos(a))
            tube([(0,.29+.081*i,.03,.02),(.7*tip[0],tip[1]-.141,.64*tip[2],.013),(*tip,.005)],c,'bark',4,cap=False)
            spray(tip,.247 if white else .33,pick(['909241','b1a34b','797d3c','c0a94c']),7)

lime='b9a983';light='c8b890';worn='9c8c6c'
def marble(rows,n=40,fold=0,c=lime,axis=1,sq=.84,split=None,k=2):
    # Work across fixed transverse sections. Radial fluting shares the
    # surface normals, and becomes deeper toward the hem of a garment.
    if far:n=6
    elif n>=28:n-=4
    V=[];C=[]
    for j,(x,y,z,w,d) in enumerate(curve(rows,1 if far else k)):
        v=[];colors=[]
        for a in np.arange(n)*tau/n:
            valley=(.5+.5*cos(8*a+.117*y+.091*z+sin(a*3+.12*y)))**2
            r=1+fold*(.45-valley)+.018*sin(a*5+y*.36+z*.2)+.016*sin(a*13-j)
            f=lambda q:math.copysign(abs(q)**sq,q)
            U=w*r*f(sin(a));T=d*r*f(cos(a))
            p=A([x,y,z])+[(0,-U,T),(U,0,T),(U,T,0)][axis]
            if axis==2:p[0]=x-U
            stain=max(0,sin(a*17+.12*y+.04*z))**6
            v.append(p)
            colors.append(hue(c,(1-.24*stain-fold*valley*1.39)*u(.9,1.08) if not far else 1))
        V.append(v);C.append(colors)
    V=A(V);C=A(C)
    if split is not None and not far:
        # Full fracture with a dark recessed return and sheared upper mass.
        i,slip=split
        q=V[i].copy();cent=q.mean(0)
        q[:,axis]+=b.r.uniform(-1.44,1.44,n)
        V[i]=q
        for j in range(i+1,len(V)):V[j]+=slip
        core=.77*q+.23*cent
        V=np.concatenate([V[:i+1],[core,core+slip,q+slip],V[i+1:]])
        C=np.concatenate([C[:i+1],[C[i]*.34,C[i]*.25,C[i]*.81],C[i+1:]])
    mesh(V,c,rock,wrap=True,colors=C)
    for i in (0,-1):
        if far and np.ptp(V[i],axis=0).max()<1:continue
        q=V[i][::-1] if i==0 else V[i]
        b.tri([[q.mean(0),p,r] for p,r in zip(q,np.roll(q,-1,0))],None,None,rock,c)

def reaper():
    # Hillside, pelvis, and torso slumped forward over the extended leg
    marble([(0,-7,-9,22,20),(0,9,-9,25,22),(-2,21,-11,21,19),(-2,34,-12,18,15),(-2,47,-10,21,15),(-2,54,-8,23,14),(-2,58,-6,17,11),(-3,62,-3,8,8)],48,.19,split=(7,(.51,.51,.48)))
    marble([(-12,1,-12,15,19),(-12,4,8,14,18),(-12,4,17,12,16),(-12,3,28,11,12),(-12,1,38,10,9.5),(-12,-.5,46,8,7),(-12,0,49,6,5)],48,.18,axis=2,split=(7,(-.3,-.36,.55)))
    # The ankle is buried. Only two toes and the root of a third survived.
    marble([(-13,-1,44,6,5),(-14,-.8,50,6,5.1),(-16,.1,54,6.2,4.6),(-18,.6,58,6.6,3.9),(-19,1.2,61,6,3.1),(-19,1.3,62,4,2.6)],32,axis=2,split=(5,(-.43,-.23,.44)))
    for j in range(3 if not far else 1):
        x=-15.3-j*3.44;z=67-j*j*1.09;w=2-j*.21
        marble([(x,1.5,59,w,2),(x-.5,2.4,z-1.65,w,1.92),(x-1,2.35,z,w*.77,1.66),(x-1.3,2.31,z+.46,.11,.19)],16,axis=2)
    # Swags spanning the thighs and long folds down from the raised knee
    marble([(-18,5,11,11,13),(-11,6,12,14,15),(-5,8,12,15,14),(3,10,14,17,14),(13,12,13,20,18),(19,11,12,14,12)],48,.19,worn,0)
    marble([(16,-7,14,12,19),(16,4,14,13,19),(15,16,13,13,20),(14,26,15,12,18),(15,33,21,11,11),(16,37,23,9,8),(16,39,23,3,3)],48,.19,split=(5,(.45,.51,-.2)))
    marble([(3,12,12,6,13),(3,13,18,6,14),(4,16,24,6,15),(6,19,29,8,16),(9,14,33,8,14),(10,10,35,5,9)],32,.13,axis=2)
    # The triangular remnants below two bends are part of the same fold.
    if not far:
        marble([(3,19,29,4,5),(4,28,29,5,5),(3,33,29,3.7,3.3),(4,35,29,1,1)],20,.16)
        marble([(20,24,25,6,7),(21,35,26,6,8),(21,41,28,5,5),(22,44,29,2,2)],20,.12)
    # Hand open on the earth, the sleeve pooling between thumb and flank
    marble([(-32,-7,5,10,11),(-31,6,3,11,11),(-29,15,-1,8,10),(-28,25,-4,8,10),(-25,41,-6,9,10),(-21,52,-8,9,11),(-17,57,-9,6,7),(-16,58,-9,.1,.1)],40,.235,split=(7,(-.36,.61,.47)))
    marble([(-31,6,4,6,6),(-32,4,11,6,5),(-31,2,16,7,4),(-30,1,20,6,3)],28,axis=2)
    if not far:
        for j in range(5):
            x=-36+j*2.94;z=27-abs(1.5-j)*2
            marble([(x,2,16,1.8,2.7),(x+j*.8-1,1.88,20,1.76,1.95),(x+j*1.7-2,1,z,1.53,1.52),(x+j*1.8-2,.42,z+1.58,.37,.72)],12,axis=2)
    # Slipped shoulder and elbow, forearm, dangling fingers
    marble([(20,32,-15,7,11),(21,36,-9,9,19),(21,37,-4,9,17.4),(22,36,3,8,15),(22,37,11,8,11),(21,39,16,7,8),(21,39,24,6,6),(20,38,29,5,5),(19,37,32,3,4)],40,.165,axis=2,split=(6,(1.31,-1.12,1.16)))
    marble([(5,34,32,3,3),(9,36,32,4,4),(14,38,30,4.6,5),(19,39,26,5,7),(23,40,23,4,6),(25,40,22,2,4)],28,axis=0)
    if not far:
        for j in range(4):
            x=6+j*2.1
            marble([(x+1,26+j,35,.57,.71),(x,27+j,36,.96,1.13),(x-.6,31+j,36.1,1.15,1.41),(x,35+j,34,1.22,1.71)],12)
        tube([(6,36,31,1.6),(4,34,32,1.5),(3,32,34,.92)],light,rock,14,3)
        for j in range(5):
            tube([(-17,55-j*2,0,2.3),(-11,47-j*1.6,6,2.1),(-3,40-j*2,7-j*.53,1.65),(7,42-j,5,1.4),(15,52-j*1.4,1,.75)],pick([worn,lime,'aea084']),rock,12,4)
    # Cowl swept over a bowed, much eroded face
    with at((-1,65,6),(37,-7,6)):
        marble([(0,-14,-5,10,8),(0,-6,-6,14,10),(0,3,-5,15,14),(0,10,-3,14,13),(0,15,-2,11,10),(-1,17,-1,6,6),(-1,17.6,-1,.1,.1)],48,.115)
        marble([(0,-14,5,2,2),(0,-12,4,6,5),(0,-6,2,9,9),(0,0,1,10.3,10),(0,6,1,10,10),(0,11,0,7,7)],40,0,light,sq=.75)
        if not far:
            for s in (-1,1):
                tube([(.2*s,2.6,10,1.16),(3.2*s,2.5,10,1.38),(6.3*s,2.2,8.91,1.08),(8.1*s,1.68,7.2,.35)],light,rock,14,4,sq=.69)
                tube([(1.56*s,.09,11,.11),(3.65*s,-.64,10.93,.29),(5.5*s,-.56,10.3,.24),(7.69*s,.28,8.56,.07)],'584e3e',rock,9,3)
                tube([(8*s,-9,2,3),(10*s,-3,2,4),(11*s,4,0,4),(10*s,9,-1,3)],worn,rock,16,3)
            marble([(0,-5.32,11,.5,.45),(0,-4.66,11,2.1,2.19),(0,-3.8,11,2.03,2.99),(0,2.63,10,1.18,1.44),(0,3.61,9,.76,.77)],20,0,light,sq=.65)
        brim(False)
    with at((32,1.21,37),(16,24,-13)):brim(True)

def brim(fallen):
    def lip(a,t):
        r=11+t*(13.1+1.1*sin(a*3)+.76*cos(a*7))
        return A([sin(a)*r,9-5.6*t-2.23*sin(a+.7)*t+.47*cos(6*a),cos(a)*r])
    seq=np.linspace(-1.05,.28,5 if far else 18) if fallen else np.linspace(.28,tau-1.05,16 if far else 64)
    rows=[]
    for i,a in enumerate(seq):
        row=[]
        for t,dy in ([(0,0),(1,0),(1,2),(0,3)] if far else [(0,0),(.53,-.27),(.97,0),(1,.46),(1,1.68),(.96,2.26),(.63,2.65),(0,4.5)]):
            j=min(i,len(seq)-1-i)
            offset=0 if far else u(-.027,.027)*(3 if j==0 else 1)
            p=lip(a+offset,t+offset*1.4)
            if fallen:p-=lip(-.4,.66)
            row.append(p+[0,dy,0])
        rows.append(row)
    mesh(rows,light,rock,rev=True,wrap=True)
    for j in (0,-1):
        q=rows[j] if j==0 else rows[j][::-1]
        b.tri([[np.mean(q,0),p,r] for p,r in zip(q,q[1:]+q[:1])],None,None,rock,worn)
    if fallen:block((0,1,0),(19,3,8))

def stooks():
    for i,(x,z,h,r,lean) in enumerate([(-30,-21,39,13,24),(31,-23,39,13,-32),(-13,-30,52,14,-21),(9,-34,55,15,16),(22,-37,33,12,-39),(-28,-34,24,11,49),(39,-9,17,8,-52)]):
        if far and i>=5:continue
        with at((x,0,z),(0,0,lean)):
            marble([(0,-16,0,r*1.38,r*1.38),(0,h*.5,0,.64*r,.64*r),(0,h*.81,0,.83*r,.83*r),(0,h,0,.16*r,.16*r)],32,.28,worn)
            if far:continue
            block((0,h*.33,0),(r*1.21,h*1.16,r*1.21))
            for j in range(7):
                tube([(*point(j*51,r*f,y),r*w) for y,f,w in [(-12,1.14,.23),(h*.50,.62,.14),(h*.82,.79,.18),(u(.95,1.1)*h,.36,.038)]],pick([worn,lime,'aca07d']),rock,6,cap=False)
            ring((0,h*.50,0),r*.721,.85,1.02,'8e8267',rock,24,m=5)

def golden_boxes():
    # Low buried masses with an inset edge at each step of the silhouette
    for x,z,w,d,h in [(0,-10,35,24,52),(-12,9,17,12,18),(-29,-3,12,15,36),(-32,12,10,13,5),(-31,21,12,6,2),(15,12,18,25,32),(16,26,18,11,32),(16,32,13,4,22),(20,-4,11,15,47),(22,13,9,24,41),(2,22,8,13,24),(-18,53,8,13,3),(-18,62,7,6,3)]:
        block((x,h/2-3,z),(w,h+6,d))
    for i in range(8):
        z=18+i*4;h=17-i*2
        block((-12,h/2-3,z),(15,h+6,4))

def erosion():
    # Lay the bed joints on actual triangle/plane intersections. A projected
    # crack splits at a weaker course and tapers to a hairline at both ends.
    from mathutils.bvhtree import BVHTree
    V=np.concatenate([d['p'] for d in b.k['s']])
    N=norm(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]))
    top=V.reshape(-1,3)
    tree=BVHTree.FromPolygons(top.tolist(),np.arange(len(top)).reshape(-1,3).tolist(),all_triangles=True)
    bands=[];cols=[]
    def stripe(p,q,w,t,n,c):
        d=norm(np.cross(q-p,n))
        bands.extend([[p-d*w,p+d*w,q+d*t],[p-d*w,q+d*t,q-d*t]])
        cols.extend([c,c])
    def seam(ax,val,lo,hi):
        D=V[:,:,ax]-val
        test=(D.min(1)<0)&(D.max(1)>0)&(V[:,:,1].max(1)>lo)&(V[:,:,1].min(1)<hi)
        for i in np.where(test)[0]:
            n=N[i]
            if abs(n[ax])>.89 or n[2]<-.22 or n[1]<-.74:continue
            mid=V[i].mean(0)
            if tree.ray_cast(mid+n*.09,n,4)[0] is not None:continue
            if any(abs(mid[0]-x)<3 and abs(mid[2]-z)<4 for x,_,z in pilgrim):continue
            p,q=[V[i,j]+(V[i,j-1]-V[i,j])*(D[i,j]/(D[i,j]-D[i,j-1]))+n*.042 for j in range(3) if (D[i,j]<0)!=(D[i,j-1]<0)]
            if ax==0 and (min(p[1],q[1])<lo or max(p[1],q[1])>hi):continue
            stripe(p,q,.06,.06,n,hue('786f59',u(.83,1.2)))
    for i,y in enumerate([3.13,10.7,17.3,24.4,33.2,41.4,50.3,57.2,65.6,74.1]):
        seam(1,y,0,83)
        for x in range(-32+(i*7)%12,28,14):seam(0,x+.52,y,y+6.9)
    def scar(path,width,c,direction=(0,0,-1)):
        p=None
        for j,(x,y) in enumerate(curve(path,4)):
            hit=tree.ray_cast((x,y,80) if direction[1]==0 else (x,46,y),direction)
            if hit[0] is None:
                p=None
                continue
            n=A(hit[1]);q=A(hit[0])+n*.086
            t=width*(1-j/(len(path)*4))*u(.63,1.56)
            if p is not None and np.linalg.norm(q-p)<3.4:
                stripe(p,q,w,t,n,hexc(c))
            p=q;w=t
    for path in [[(19,44),(18,40),(16,39),(17,37),(14,33),(16,29),(16,26),(12,21),(13,17),(11,14),(12,10),(8,5)],[(16,26),(20,24),(21,24),(23,21),(24,17)], [(-30,45),(-26,40),(-28,37),(-25,34),(-24,31),(-27,26),(-29,25),(-32,21),(-31,15),(-35,12)],[(-9,79),(-7,76),(-8,72),(-6,70),(-7,66),(-6,64),(-9,60),(-8,56)],[(22,55),(20,53),(21,50),(18,49),(16,46)], [(-20,7),(-18,5),(-20,3),(-19,.3)]]:
        scar(path,.45,'453e32')
    scar([(-22,29),(-18,32),(-19,36),(-16,39),(-17,42),(-15,44)],.37,'463d31',(0,-1,0))
    for i in range(42):
        x=u(-34,26);y=u(13,62)
        scar([(x,y),(x+.18,y-3),(x-.1,y-u(6,15))],u(.12,.49),pick(['857e58','8e8267','7f8050']))
    if bands:
        b.tri(bands,None,None,rock,np.repeat(A(cols)[:,None,:],3,1))
    for j in range(48):
        x=u(-33,28);y=pick([3.1,10.4,17.2,32.9,50,65])+u(-1,1)
        p=tree.ray_cast((x,y,79),(0,0,-1))[0]
        if p is None:continue
        b.rock(p,(u(.4,1.5),u(.16,.34),.16),'lightmoss',pick(['9d9653','807f42','8b8c57']),1,.93,smooth=True)
        if j%2:grass(A(p)+[0,.1,.1],u(.3,.7),pick(['a69b41',moss]),6)

def orchard():
    from mathutils.bvhtree import BVHTree
    V=np.concatenate([d['p'] for d in b.k['s']]).reshape(-1,3)
    tree=BVHTree.FromPolygons(V.tolist(),np.arange(len(V)).reshape(-1,3).tolist(),all_triangles=True)
    for x,y,z,r in [(-7,33,11,7),(15,59,12,6),(-13,94,8,5),(10,89,16,6),(-21,16,38,4),(29,8,36,4)]:
        def ground(x,z):
            q=tree.ray_cast((x,y,z),(0,-1,0),32)[0]
            if q is not None:return A(q)
        p=ground(x,z)
        if p is None:continue
        sapling(p,r)
        # a bed of moss that lies on the stone as cloth would, thickest about the roots and ragged at its edge
        R=r*.72;M_=15;ph=u(0,tau);G=[[None]*M_ for _ in range(M_)]
        for a in range(M_):
            for d in range(M_):
                X,Z=(a/(M_-1)*2-1)*R,(d/(M_-1)*2-1)*R*.8;an=atan2(Z,X);e=hypot(X,Z/.8)/(R*(.70+.17*sin(3*an+ph)+.11*sin(7*an-ph)+.05*sin(13*an)))
                if e>1:continue
                v=ground(x+X,z+Z)
                if v is not None and abs(v[1]-p[1])<r*.62:G[a][d]=(v+[0,.03+.30*(1-e*e)*(.75+.25*sin(X*3.1+Z*2.3)),0],e)
        T=[];C=[];E_=[hexc(c) for c in ('8f8b4b','6c7040','55602f')]
        for a in range(M_-1):
            for d in range(M_-1):
                q=[G[a][d],G[a][d+1],G[a+1][d+1],G[a+1][d]]
                for k in ((0,1,2),(0,2,3)):
                    if any(q[m] is None for m in k):continue
                    T.append([q[m][0] for m in k]);C.append([(E_[1]*(1-q[m][1])+E_[0]*q[m][1])*(1+.16*sin(a*2.3+d*1.7)) for m in k])
        if T:b.tri(T,None,None,'lightmoss',C)
        for j in range(16):
            a=u(0,tau);d=R*u(.15,.9);v=ground(x+d*cos(a),z+d*.8*sin(a))
            if v is not None and abs(v[1]-p[1])<r*.62:grass(v,u(.35,1.5)*(1.25-d/R*.6),pick([moss,'c8a554','8f9a48']),8)
    for x,y,z in [(14,52,18),(-6,27,18),(-5,26,19),(-4,26,17),(-17,21,29)]:
        p=ground(x,z)
        if p is None:continue
        for j in range(11):
            a=u(0,tau)
            b.card(p+[u(-1,1),-.29,u(-1,1)],(.52,1,.14),(sin(a),0,cos(a)),u(1,2.1),u(1.64,4.6),'fern',pick(['a69b41','b8ac54',moss]),nrm=(0,1,.34))

angles['golden']=(94,13,(-2,72,-10,16,42))
@site
def golden():
    straw='bd9e50';shade='75694e'
    with piece():
        reaper()
        stooks()
        if far:
            box((22,60.3,-12.7),(7,5,5),timber,W)
            line([(-39,31,18),(-28,26,18)],.9,timber,W,5)
        else:
            erosion()
            golden_boxes()
            excavate()
            pilgrim_stair()
            # A slumped block carries the hut out over the old break.
            tube([(21,44,-11,7.8,7.3),(22,51,-11,7.45,6.7),(22,56.5,-11.4,6.3,5.21),(22,57.45,-11.5,5.1,5)],lime,rock,24,sq=.74)
            deck((22,58,-11),11,10,lime,rock)
            hut((22,58,-12.75))
            orchard()
            lamp((-9.25,0,60));lamp((1,26,12.91))
            for j in range(13):
                x,z=pick([(-21,49),(-25,60),(-13,66),(30,38),(-42,16),(27,18),(-29,29)])
                bank((x+u(-4,4),-.21,z+u(-4,4)),u(1.1,4.13),pick([worn,lime,'857b64']),straw,3)
            # Windblown grass on the sheltered side of the fallen stone.
            for i in range(16):
                x=u(0,25);z=36.4+1.7*sin(.4*x)+u(1,4)
                b.rock((x,0,z),(u(.38,1.75),u(.26,.83),u(.44,1.37)),'crag',pick([lime,worn]),1)
                if i%2:grass((x,.31,z),u(.71,1.66),straw,7)
            for i in range(11):
                grass((u(-7,-3),.05,u(46,57)),u(.68,1.24),pick([moss,straw]),7)
            # handcart, sheaves
            with yaw(-23,(-6.8,0,59)):
                for s in (-1,1):
                    beam((s*.76,1,-2),(s*.76,.12,3.7),.21,.22,timber,W,.08)
                    with at((s*1.11,.98,0),(0,90,0)):
                        ring((0,0,0),.93,.118,.14,timber,W,32,True)
                        line([(0,0,-.35),(0,0,.35)],.21,bronze,n=12,cap=True)
                        with b.detail():
                            for j in range(5):
                                a=j*pi/5;v=A([.93*cos(a),.93*sin(a),0]);line([-v,v],.055,timber,W)
                box((0,1.05,0),(1.91,.43,3.3),timber,W,.081,col=True);lamp((-1,1.2,-1.45),1.5)
                for s in (-1,1):
                    for j in range(3):box((s*.98,1.2+.245*j,0),(.16,.224,3.45),hue(timber,.67+.19*j),W,.08)
                    for z in (-1.42,1.42):post((s,1,z),.12,1.19,bronze,n=8)
                for i in range(5):
                    with at(((i%3-1)*.56,1.59+.52*(i//3),u(-.4,.2)),(86,4*i-9,0)):
                        tube([(0,-1,0,.44),(0,0,0,.23),(0,.94,0,.42),(0,1.44,0,.19)],pick([straw,'daae56']),'lightthatch',12)
                        ring((0,0,0),.241,.043,.11,shade,'thatch',16,m=5)
                        with b.detail():
                            for j in range(7):
                                line([point(j*51,.31,.52),point(j*51,.45,1.22),point(j*51,.42,1.62+u(-.2,.2))],.05,straw,'thatch',4)
        # staff and iron ferrules
        post((-39,-6,18),1.69,95,timber,'bark',7 if far else 32,1.12)
        if not far:
            block((-39,40,18),(3,93,3))
            for y in (2,5,29,32,65,83,87):
                r=1.94-y*.005
                post((-39,y,18),r,1.88,iron,M,24)
                for v in (0,1.82):ring((-39,y+v,18),r,.14,.15,gilt,n=24,m=4)
            line([(-39,31,18),(-32,30,18),(-28,26,18)],.86,timber,'bark',18,4,cap=True)
    with piece('vane',(-39,89,18),'y',.062):
        post((0,-.4,0),1.65,5.3,iron,M,6 if far else 28,1.3)
        def edge(t):return 3+6*t-18*t*t
        rows=[]
        for t in np.linspace(0,1,10 if far else 36):
            x=26*t;y=edge(t);h=6*(1-t)**.69+.05
            rows.append([(x,y,.44),(x,y-h,.055),(x,y,-.44)])
        mesh(rows,'934934',M,wrap=True,smooth=False)
        if not far:
            line([(26*t,edge(t),0) for t in np.linspace(0,1,30)],.51,iron,n=8)
            line([(26*t,edge(t)-6*(1-t)**.69,0) for t in np.linspace(0,1,30)],.15,'d9ba87',n=6)
            for i in range(12):
                t=i/14;line([(26*t,edge(t)-.73,-.48),(26*t,edge(t)-.73,.48)],.21,gilt,n=6,cap=True)
            for y in (0,4.6):ring((0,y,0),1.62,.23,.22,gilt,n=24)
            line([(-6,2,0),(1,2,0)],.59,bronze,n=16,cap=True)
            oval((-6,2,0),(1.7,1.7,1.7),gilt,n=16)


def wedge(a,d,y,h,r,w,c,l='ashlar',v=.17,col=True):
    # Radiating bed joints with a bevel around both exposed arrises
    with yaw(a):
        half=rad(d/2)
        if col:block((0,y+h/2,r),(2*r*sin(half),h,w))
        f=min(v,h*.26,w*.2)
        rows=[]
        for R,Y in ([(r-w/2,y),(r+w/2,y),(r+w/2,y+h),(r-w/2,y+h)] if far else
                    [(r-w/2+f,y),(r+w/2-f,y),(r+w/2,y+f),(r+w/2,y+h-f),(r+w/2-f,y+h),(r-w/2+f,y+h),(r-w/2,y+h-f),(r-w/2,y+f)]):
            rows.append([(-R*math.tan(half),Y,R),(R*math.tan(half),Y,R)])
        n=len(rows);V=sum(rows,[])
        b.poly(V,[[2*j+i for j in range(n)] for i in (0,1)]+[(2*i,2*i+1,(2*i+3)%(n*2),(2*i+2)%(n*2)) for i in range(n)],l,c)
def sundial(p):
    with at(p):
        post((0,-1,0),2.25,1.53,'879284','ashlar',32,2.03)
        ring((0,.47,0),2.06,.14,.12,bronze,n=32)
        ring((0,.18,0),2.18,.09,.091,gilt,n=32)
        post((0,.5,0),1.73,.66,bronze,M,32,1.98);block((0,0,0),(3.64,2.38,3.64))
        ring((0,1.16,0),1.89,.13,.16,gilt,n=40)
        ring((0,1.21,0),1.17,.047,.043,gilt,n=40)
        b.extr([(-.56,1.15),(-.32,2.9),(1.21,1.15)],.18,M,'52817a',bev=.05)
        with b.detail():
            for i in range(18):
                with yaw(20*i):box((0,.86,1.86),(.17,.48,.14),gilt)
            for i in range(36):
                with yaw(10*i):box((0,1.18,1.55),(.054,.068,.51 if i%3==0 else .23),gilt)
def leaves(p,s,c):
    # Three overlapping sprays per branch tip, 21 atlas cards in total.
    for j in range(21):
        a=2.4*j;r=(j/21)**.55
        n=A([sin(a)*r,u(-.64,.69),cos(a)*r])
        side=norm([cos(a),u(-.51,.51),-sin(a)])
        up=norm([sin(a)*u(.22,.94),u(-1,.41),cos(a)*u(.22,.94)])
        centre=A(p)+A(s)*n*.93
        w=s[0]*u(.64,.96)
        b.card(centre-up*w*.48,up,side,w,w*1.01,'broad',hue(c,u(1.1,1.7)),nrm=n+[0,.83,0],wind=.56)
def ivy(a,y,r,length):
    with yaw(a):
        for j in range(4):
            x=u(-1.6,1.6)
            h=length*u(.39,1.11)
            for k in range(ceil(h/1.82)):
                b.card((x+.3*sin(k),y-k*1.8-1.94,r+.29+.2*cos(j)),(.18,1,-.09),(1,0,.11),u(1.6,2.6),2.81,'vine',pick(['849941','a3ad5a','727f37']),nrm=(0,.56,1))
        spray((0,y+.2,r),1.84,'82863e',8)

def silver_stream(state,integer):
    # Restore the approved random stream at each boundary so weathering the
    # wall never moves a stair, stone, root, or lamp elsewhere in this site.
    g=b.r.bit_generator
    q=g.state
    q['state']['state']=state
    q.update(has_uint32=1,uinteger=integer)
    g.state=q

def birch():
    white='f2e8d4';char='494340'
    trunk=[(-10,-7,-6,6.2),(-10,4,-6,5.3),(-9,17,-5,4),(-12,35,-6,3.6),(-13,52,-6,3),(-9,65,-5,2.4),(-4,74,-6,1.6),(1,86,-4,.41)]
    tube(trunk,white,'palebark',6 if far else 28,1 if far else 3,cap=False)
    if not far:
        for i in range(8):
            a=2.4*i
            def root(t,y,r):return (-10+sin(a)*t,y,-6+cos(a)*t,r)
            tube([root(3,8,2),root(5,2,1.74),root(9,.63,1.2),root(12,-.47,.4)],'c9bfa7','paleroot',10,2)
            block(root(6,1,0)[:3],(3,3,3))
        for x,y,z,r in curve(trunk,8):
            if y<0:continue
            block((x,y,z),(1.78*r,3.6,1.76*r))
            for j in range(2):
                a=u(0,360);d=u(9,62);h=u(.12,.54)
                with yaw(a,(x,y,z)):
                    mesh([[point(t,r*1.016,-h*(1-abs(t/d))),point(t,r*1.016,h*.33)] for t in np.linspace(-d,d,5)],char,'bark',both=True)
    for i in range(14):
        a=i*2.4;t=10+14*(1-i/14)
        x,y,z,r=trunk[4 if i<4 else 5 if i<10 else 6]
        if i<4:a=3+i*.68
        X=-4+t*sin(a);Z=-4+t*cos(a);Y=68+i*1.32+2*sin(i*4)
        if far and i%2:
            b.rock((X,Y,Z),(7.7,5.3,8),'lightmoss','aca462',1,smooth=True)
            continue
        Q=(.55*X+.45*x,y+(Y-y)*.3,.45*z+.55*Z)
        tube([(x,y,z,r*.64),(*Q,r*.39),(X,Y-4,Z,.65),(X+1,Y,Z,.19)],white,'palebark',4 if far else 11,1 if far else 3,cap=False)
        c=pick(['afa65c','84834a','aba766','c8b977'])
        if far:
            b.rock((X,Y,Z),(10,7,10),'lightmoss',c,1,smooth=True)
            continue
        leaves((X,Y,Z),(u(5,8),u(3.1,5.5),u(5,8)),c)
        for j in (-1,1):
            pt=X+j*6*cos(a),Y-u(1.5,5),Z-j*6*sin(a)
            tube([(*Q,.57),(X+j*3*cos(a),Y-5,Z-j*3*sin(a),.43),(*pt,.15)],white,'palebark',7,2,cap=False)
            leaves(pt,(4,3,4),hue(c,u(.74,1.19)))
angles['silver']=(90,9,(-1,32,-2,11,11))
@site
def silver():
    pale=['c2c2af','d3cdb5','b2b6a9','a4ada5'];patina='45675d'
    with piece():
        # Fallen outer arcade: tall on the north and fractured down to the gate.
        for i in range(24):
            a=i*15
            if i in (0,1,23):continue
            H=[0,0,12,31,48,53,46,35,39,48,56,57,59,54,47,44,53,49,39,30,17,9,4,0][i]
            if far:
                wedge(a,15,-6,H+6,26,4,pale[i%4])
                continue
            for y,h,w,c in [(-6,7.4,6.9,'827f6c'),(1.4,.85,6.4,'acaa96'),(2.25,.46,5.72,pale[0])]:
                wedge(a,14.97,y,h,26,w,c)
            y=2.71
            j=0
            while y<H-.12:
                h=min(u(2.11,7.45),H-y)
                missing=j>0 and (i*17+3*j)%8 in (2,6)
                if y>29 and i%3==1 and y<42:
                    for side in [-1,1]:wedge(a+5.23*side,4.5,y,h,26,4.2,pick(pale))
                elif missing:
                    side=1 if (i+j)%2 else -1
                    d=u(4.3,9.2)
                    wedge(a+side*(15-d)/2,d-.09,y,h,26,u(3.7,5),pick(pale))
                    gap=a-side*d/2
                    if (i+j)%5==0:
                        sapling(point(gap,27.4,y),u(3.4,6.5),True)
                    ivy(gap,y,28.31,u(3,8))
                    with yaw(gap):
                        b.rock((0,y,26.84),(1.74,.69,1.47),rock,pick(pale),1)
                else:
                    wedge(a,14.93,y,h,26,u(3.72,4.95),pick(pale),v=u(.13,.34))
                j+=1
                y+=h
            if i in (2,3,4,7,12,16,19,20):
                ivy(a,H+.19,23.48,u(4,8))
            if i%3!=1 or i==4:
                ivy(a+u(-4,4),H+.31,28.64,u(7,14))
            if i in (2,6,10,14,20,21):sapling(point(a,26,H+.32),u(5.7,8.2),True)
            for y,w,h in [(7,5,.56),(23,5.35,1.24),(24.26,5.82,.56),(44,5.36,1.1),(H,5.18,.57)]:
                if H>=y and (y not in (7,24.26,44) or (i+int(y))%4==1):wedge(a,15,y,h,26,w,'969681' if y==23 else pale[1])
            with yaw(a+7.5):
                span=H*u(.52,.96)
                box((0,span*.5-2,28.8),(2.56,span+5,4),'969a8e','ashlar',.24,col=True,t=.74)
                for y in (3,24,38):
                    if y<span-.5:box((0,y,28.87),(3.04,.72,4.57),pale[1],rock)
                for j in range(2):
                    b.rock((u(-1,1),H+.26,26),(u(.72,2),u(.61,2.3),1.78),rock,pick(pale),1)
            if i%3==0:
                with yaw(a):
                    bank((1,-.12,31),4,pick(pale))
                    grass((0,24.7 if H>25 else 2.1,28.44),1.33,moss,8)
        if not far:silver_stream(62605569808757368447761686510941918983,2141528770)
        birch()
        if not far:silver_stream(201157694591960638758058212874368598394,3794737439)
        if far:
            oval((5,44,4),(2.7,2.7,2.7),'ffc467',P,8,.64)
            for a in (75,180,240):
                with yaw(a):line([(0,46+23*sin(t),26*cos(t)) for t in np.linspace(0,1.1,6)],.75,patina,n=4)
            for i in range(6):
                beam(point(20*i,19.5,i*1.89),point(20*i+20,19.5,(i+1)*1.89),4.4,.93,pale[0],S)
        # Convex drum floor and the broken remnant of the meridian dome
        post((0,23,0),16.9,2,'ada78f','flags',14 if far else 48)
        for a in range(0,360,45):
            with yaw(a):
                if not far:
                    block((0,24,8),(12.3,2,15.4))
                    block((0,24,15.5),(8,2,2.16))
                if a in (0,45,315):continue
                post((0,-6,13),2.21,29,'9b9b89','ashlar',5 if far else 24,1.66)
                block((0,9,13),(3.61,30,3.61))
                if not far:
                    for y in (.74,22):post((0,y,13),2.52,.88,pale[1],'ashlar',24,2.36)
        if not far:
            block((0,24,0),(15,2,15))
            for a in (75,150,180,210,240):
                with yaw(a):
                    line([(0,46+23*sin(t),26*cos(t)) for t in np.linspace(0,u(.79,1.33),24)],.64,patina,n=12,cap=True)
            for a in (269.75,281.75,293.75):wedge(a,12,23,2,19,6,pale[1])
            N=106;da=265/N
            for i in range(N):
                a=i*da;h=(i+1)*25/N
                wedge(a,da+.015,h-.57,.57,19.5,4.52,pick(pale),'flags',.08,False)
                with yaw(a):
                    # inset on inner turns to keep overlapping steps below a single riser
                    for r in (18.39,20.61):block((0,h-.3,r),(2*(r+1.12)*math.tan(rad(da/2)),.6,2.25))
                    for r in (18,19.5,21):walk((0,h,r))
                if i%5==0:
                    with yaw(a):
                        post((0,h-.78,17.32),.142,1.92,patina,M,8)
                        beam((0,h-3.2,23.9),(0,h-.45,17.52),.56,.62,timber)
            line([point(i*da,17.32,i*25/N+1.14) for i in range(0,N+1,2)],.11,gilt,n=5)
            for r in (17.56,21.52):line([point(i*da,r,i*25/N-.59) for i in range(0,N+1,2)],.31,patina,n=6)
            for r in (15.4,16.51):ring((0,25,0),r,.18,.072,bronze,n=64)
            for a in range(0,360,30):
                with yaw(a):
                    beam((0,22.64,2),(0,22.6,16.62),.91,.68,bronze)
                    box((0,23.74,16.82),(.87,2.01,.64),patina,M,.12)
            for y,r,c in [(22.88,14,bronze),(22.68,6,gilt),(23.2,16.96,patina),(24.58,16.91,gilt)]:
                ring((0,y,0),r,.29,.23,c,n=48,m=4)
            for a in (-28,-13,14,35):
                with yaw(a):bank((0,-.16,12.9),2.3,'979579',moss)
            for a in range(-85,0,14):
                with yaw(a,(-3,0,23)):
                    grass((0,0,2.27),u(.52,1.03),moss,8)
                    b.rock((0,0,2.5),(.47,.36,.5),rock,pale[2],1)
            sundial((-3,0,23));lamp((-5.3,0,23));lamp((3,0,20));lamp((13,25,9))
            for j in range(9):
                with yaw(pick([-1,1])*u(20,40)):bank((0,-.16,u(26,33)),u(1.2,3.4),pick(pale))
        with at((5,25,4)):
            post((0,0,0),4,3,bronze,M,6 if far else 32,1.5)
            block((0,1,0),(4,3,4))
            if not far:
                for y,r in ((.3,4),(1.2,3.3),(2.5,2.25)):ring((0,y,0),r,.28,.18,gilt,n=32)
                oval((0,19,0),(2.7,2.7,2.7),'ffc467',P,24,.64)
                b.mark('warm',(0,19,3))
                post((0,2.45,0),1.83,1.05,iron,n=24,top=1.23)
    for j,(axis,angle,R) in enumerate([('y',(90,0,0),16),('x',(57,38,0),12.6),('z',(21,0,0),9)]):
        with piece(['meridian','ecliptic','horizon'][j],(5,44,4),axis,[.047,-.081,.106][j]):
            with at((0,0,0),angle):
                ring((0,0,0),R,.85 if far else .68,1.21,bronze if j!=1 else patina,n=19 if far else 52,m=3 if far else 6)
                if far:continue
                for s in (-1,1):ring((0,s*.99,0),R,.42,.22,gilt,n=48,m=4)
                for i in range(36):
                    with yaw(i*10):
                        box((0,0,R+.67),(.24,1.9 if i%3==0 else .78,.16),gilt)
                        if i%9==0:
                            oval((0,0,R),(.99,1.52,1),iron,n=9)
                            line([(0,-1.7,R),(0,1.7,R)],.43,gilt,n=12,cap=True)


sea='38756d';verdigris='588f80';coral='d7bb93';shell='f4e4be';deep='285553'
def wave():
    path=[(34,-7,14),(34,7,12),(32,26,11),(29,44,9),(27,60,8.4),(30,74,8.5),(28,82,7),(22,87,6),(15,88,4.8),(9,84,3.6),(8,78,2.6),(11,74,2),(15,75,1.5),(16,78,.56)]
    C=A(curve(path,1 if far else 4));D=norm(np.gradient(C[:,:2],axis=0))
    def pt(i,a,offset=0):
        x,y,r=C[i];dx,dy=D[i];w=(r+offset)*(1+.038*sin(6*a+i*.1))
        return (x+w*sin(a)*dy,y-w*sin(a)*dx,w*cos(a))
    V=[];colors=[]
    for i,(x,y,r) in enumerate(C):
        row=[];color=[]
        for a in np.arange(7 if far else 36)*tau/(7 if far else 36):
            row.append(pt(i,a))
            stain=.5+.5*sin(7*a+i*.083+sin(a*4))
            f=min(1,.81*stain**5+.63*max(0,1-y/22))
            color.append((hexc(verdigris)*f+hexc(shell)*(1-f))*(.84+.14*cos(i*.7+a*2)))
        V.append(row);colors.append(color)
    mesh(V,shell,rock,wrap=True,colors=colors)
    if far:return
    for i in range(1,len(C)-1,2):
        x,y,r=C[i];block((x,y,0),(1.53*r,8 if y<78 else 3,1.56*r))
    # Long carved ribs turn in on the spiral
    for j in range(6):
        rows=[]
        for i,(x,y,r) in enumerate(C):
            a=j*tau/6-.29*sin(i*.109)-.11
            rows.append((*pt(i,a,-r*.018),max(.11,r*(.105 if j%3 else .148))))
        tube(rows,[coral,shell,'b2b494'][j%3],rock,6,cap=False)
    for i in (5,13,20,28,36):
        line([pt(i,a,.13) for a in np.linspace(0,tau,27)],.24 if i<26 else .18,sea if i%3 else coral,rock,5)
    for i in range(19,37,2):
        x,y,r=C[i];dx,dy=D[i];t=1.55+2.57*sin((i-19)/18*pi)
        tube([(*pt(i,1.57,-1),1.86),(*pt(i,1.57,t*.44),1.45),(x+dy*(r+t)+dx*3,y-dx*(r+t)+dy*3,0,.16)],shell,rock,9,2)
    with at((34,0,0)):
        for i in range(12):
            for y,h,r,w in [(-6,8,13,4),(2,1,13,3.7),(3,3.5,12,3.8),(6.5,.61,12,4.45),(7.11,1.6,12,3.33)]:
                wedge(i*30,29.9,y,h,r,w,pick(['b1a989','95ac95','918e74',coral]) if y!=2 else deep,rock,.26)
        for j in range(12):
            a=j*30
            with yaw(a):
                for k in range(3):
                    x=u(-2.6,2.6);y=u(2.5,7.4)
                    b.rock((x,y,13.74),(u(.56,1.5),u(.44,1.26),.94),rock,pick([chalk,coral,sea]),1)
                if j%3==0:bank((0,-.25,15.46),u(1.7,4.2),coral,verdigris)
def boat(p,a,k):
    with at(p,(0,a,0),k):
        def hull(t,h,s):
            return s*(.52+1.16*h)*(1-t*t)**.73, .05+1.53*h+t*t*(.72+.85*h),t*(5.4+h*.71)
        for s in (-1,1):
            for j in range(5):
                mesh([[hull(t,h,s) for h in (j/5,(j+1)/5+.012)] for t in np.linspace(-1,1,19)],(deep if j in (1,4) else pick([timber,'855336','99613e'])),W,both=True)
            line([hull(t,1,s) for t in np.linspace(-1,1,25)],.131,'c99459',W,6)
            for z in (-3,0,3):
                with b.detail():line([(0,.13,z),(.88*s,.78,z),(s*(1.57-.053*z*z),1.88,z)],.088,timber,W)
            line([(0,.19,s*4),(0,.91,s*5.56),(0,3.47,s*6.19),(0,3.88,s*5.73)],.18,timber,W,8,2,cap=True)
        box((0,.14,0),(1.18,.47,8.18),timber,W,.09)
        block((0,.74,0),(2.61,1.65,8.65))
        for z in (-2.55,.25,2.78):box((0,1.34,z),(2.63,.22,.55),timber,W,.08)
        for j in range(3):ring((0,1.48+.13*j,.21),.66,.083,.085,rope,'leather',18,m=4)
        line([(-1.09,1.6,3),(.34,1.57,-3)],.094,timber,W,8,cap=True)
def net(p):
    with at(p):
        for x in (-5,5):
            post((x,-3,0),.23,8.7,timber,'bark',10,.14)
            block((x,2,0),(.38,7,.38))
            for y in (4.8,5.05,5.3):ring((x,y,0),.194,.06,.087,rope,n=12,m=4)
        def sag(t,h):return (10*t-5,5-.83*sin(pi*t)-h*(3.32+.57*sin(5*t)),.42*sin(t*7+h*3)*h)
        line([sag(t,0) for t in np.linspace(0,1,15)],.086,timber,W,6)
        with b.detail():
            for s in (1,-1):
                for j in range(-6,16):
                    pts=[sag((j+i if s==1 else 15-j-i)/15,i/6) for i in range(7) if 0<=j+i<=15]
                    if len(pts)>1:line(pts,.032,rope,'leather',3)
        for j in range(10):oval(sag(j/9,0),(.17,.24,.17),'ae6639',W,8)
def beacon():
    # Logarithmic conch. The expanding section meets the preceding whorl,
    # then the last chamber fans out and turns toward the harbour.
    def whorl(t,a,scale=1):
        theta=-.57-t
        r=10.65*math.exp(.167*t)
        flare=max(0,1+t/1.08)**2
        R=r*(1+.485*cos(a)*scale*(1+.06*flare))
        Z=r*.54*sin(a)*scale*(1+.04*flare)
        return A([-2+R*cos(theta)+Z*.31*flare,-18+R*sin(theta)+Z*.52*flare,Z+2.7*flare])
    steps=33 if far else 80
    sides=6 if far else 20
    rows=[];colors=[]
    for t in np.linspace(-12.84,0,steps+1):
        row=[];c=[]
        for a in np.arange(sides)*tau/sides:
            row.append(whorl(t,a))
            k=.5+.5*sin(3*a+2*t)
            shade=.74+.26*sin(8*t+.9*sin(a))**2
            c.append((hexc('ffe2b4')*k+hexc('90c8b8')*(1-k))*shade)
        rows.append(row);colors.append(c)
    mesh(rows,shell,'marble',wrap=True,colors=colors,e=.115)
    def rim(a):return whorl(0,a)
    q=[rim(a) for a in np.arange(sides)*tau/sides]
    centre=np.mean(q,axis=0)
    throat=centre+[.91,1.6,-2.11]
    inner=[.54*centre+.46*throat+.76*(v-centre) for v in q]
    mesh([q,inner],'e5944b',M,e=.29,wrap=True)
    mesh([inner,[throat+.48*(v-centre) for v in q],[throat+.01*(v-centre) for v in q]],'ffc778',P,e=1.14,wrap=True)
    throat_cap=[throat+.01*(v-centre) for v in q]
    b.tri([[throat,p,r] for p,r in zip(throat_cap,throat_cap[1:]+throat_cap[:1])],None,None,P,'ffc778',emit=1.14)
    line([(0,.85,0),(0,-9.25,0)],.51,bronze,n=4 if far else 16,cap=True)
    if far:
        line([whorl(t,1.96,1.13) for t in np.linspace(-8.4,0,20)],.38,deep,n=3)
        return
    oval((-2,-18,0),(1.04,1.07,.91),gilt,M,10)
    # Cast dividing septa curl back toward the continuous bronze keel.
    for j,t in enumerate(np.arange(-9.7,-.08,.415)):
        w=.245*math.exp(.19*t)
        line([whorl(t-.178*cos(a),a,1.009) for a in np.linspace(0,tau,14)],w,bronze if j%3 else deep,M,4)
    for a in (1.96,-1.96):
        tube([(*whorl(t,a,1.02),.45*math.exp(.167*t)) for t in np.linspace(-12,0,59)],deep,M,5,cap=False)
        tube([(*whorl(t,a,1.097),.125*math.exp(.167*t)) for t in np.linspace(-8,0,43)],gilt,M,4,cap=False)
    for j in range(12):
        a=j*tau/12
        tube([(*whorl(-.42,a,1.01),.13),(*whorl(-.14,a,1.03),.24),(*rim(a),.37),(*(.31*throat+.69*centre+.81*(rim(a)-centre)),.091)],gilt,M,7,2)
    line([rim(t) for t in np.linspace(0,tau,33)],.52,bronze,n=6)
    line([whorl(-.095,t) for t in np.linspace(0,tau,33)],.23,gilt,n=5)
    for j in range(6):
        with at((0,-j*1.5-.84,0),(0,90*(j%2),0),(1,1.5,1)):
            ring((0,0,0),.75,.22,.21,bronze,n=9,vertical=True)
    b.mark('warm',centre+[0,-1,2])

def littoral():
    # Vary the helix radius with the batter and lean of the tower. A flared
    # root and a drip moulding follow the same curve below the treads.
    n=216
    def course(t):
        h=min(60,t*60*n/(n-4))
        x=np.interp(h,[0,7,26,44,60],[34,34,32,29,27])
        r=np.interp(h,[0,8,16,26,44,60],[18.25,17.47,16,15,13.54,12.9])
        return x,h,403-475*t,r
    def loc(t,d,y):
        x,h,a,r=course(t)
        return A(point(a,r+d,h+y))+[x,0,0]
    if far:
        mesh([[loc(t,d,y) for d,y in [(-6,-3),(2.56,-.74),(2.56,.92)]] for t in np.linspace(0,1,34)],shell,rock,wrap=True)
        return
    for i in range(n):
        t=(i+.5)/n;x,h,a,r=course(t)
        H=min(60,(i+1)*60/(n-4))
        with yaw(a,(x,0,0)):
            w=math.tan(rad(475/n/2))
            rows=[]
            for d,y in [(-2.18,-.56),(2.15,-.56),(2.15,-.074),(2.07,0),(-2.18,0)]:
                rows.append([(sg*(w*(r+d)+.034),H+y,r+d) for sg in (-1,1)])
            b.poly(sum(rows,[]),[(j,j+1,(j+3)%10,(j+2)%10) for j in (4,6,8)]+[(1,3,5,7,9)],rock,hue(shell,u(.77,.99)))
            for dr in (-1.02,1.02):block((0,H-.34,r+dr),(2*w*(r+dr+1.05)+.058,.68,2.06))
            for dr in (-1.5,0,1.5):walk((0,H,r+dr))
            if i<n-5:block((0,H+.43,r+2.25),(2*w*(r+2.68)+.08,1.08,.68))
    def profile(points,colour,end=n):
        mesh([[loc(t,d,y) for d,y in points] for t in np.linspace(0,end/n,85)],colour,rock,rev=True,wrap=True)
    profile([(-6,-.19),(2.4,-.19),(2.53,-.49),(2.21,-1.21),(.41,-1.68),(-3.1,-3.25),(-6,-5.7)],'d6c8ab')
    profile([(1.89,-.25),(1.93,.98),(2.09,1.17),(2.52,1.17),(2.69,.97),(2.72,-.43)],shell,n-5)
    for i in range(0,n-5,5):
        t=i/n
        x,h,a,r=course(t)
        with yaw(a,(x,0,0)):
            box((0,h+.46,r+2.31),(.26,1.62,.94),coral,rock)
    line([loc(t,2.43,-.99) for t in np.linspace(0,1,84)],.22,sea,rock,6)
    line([loc(t,2.49,1.14) for t in np.linspace(0,(n-5)/n,84)],.16,coral,rock,6)
    lamp(loc(0,2.85,0))
    lamp((10,60,3.71))

angles['halcyon']=(96,4,(-4,30,-3,14,5))
@site
def halcyon():
    with piece():
        for s in (-1,1):
            with at(k=(s,1,1)):wave()
        deck((0,60,0),55,9.6,coral,'ashlar')
        if not far:
            for i in range(-9,10):
                x=i*2.5;h=3.47+.022*x*x
                box((x,59.11-h/2,0),(2.48,h,8.63),pick([coral,shell,'b4b194']),'ashlar',.18,col=True)
            for s in (-1,1):
                line([(x,55.77-.022*x*x,s*4.14) for x in np.linspace(-23,23,38)],.76,sea,rock,12)
                line([(-22,59,s*4.76),(22,59,s*4.76)],.32,gilt,n=12)
                for i in range(-5,6):
                    if s==1 and i>=3:continue
                    box((i*4,60.61,s*4.37),(3.99,1.33,.84),coral,'ashlar',.13,col=True)
            boat((-13,0,20),59,1.09);boat((9,0,14),-22,.82)
            net((-4,0,15));lamp((-5.4,0,19))
            # wicker creels, spare blades and shingle heaped against the bows
            for x,z in [(-4,20),(-2.3,19),(1.23,16)]:
                with yaw(x*11,(x,0,z)):
                    post((0,-.11,0),.85,1.34,'795236','lightthatch',16,.59)
                    block((0,.56,0),(1.31,1.3,1.31))
                    post((0,1.228,0),.44,.012,iron,n=16)
                    for y in (.12,.7,1.2):ring((0,y,0),.86-.2*y,.063,.074,rope,'leather',16,m=4)
                    with b.detail():
                        for j in range(12):
                            line([point(j*30,.86,.05),point(j*30,.61,1.29)],.038,timber,W,4)
            for x in (-6,-5.2):
                beam((x-1.8,0,24),(x+1,.22,21),.16,.16,timber,W)
                beam((x+.69,.21,21.26),(x+1.56,.34,20.36),.45,.14,coral,W,.08)
            for j in range(22):
                x=u(-12,6);z=u(13,24);r=u(.21,1.34)
                b.rock((x,-.08,z),(r,r*.29,.75*r),'sand',coral,1,.66)
                if j%3==0:grass((x,0,z),.69,'878653',7)
            for s in (-1,1):
                for j in range(6):
                    with yaw(u(-47,47),(34*s,0,0)):
                        for d in range(3):
                            w=u(.12,.31);h=u(.84,3.3)
                            tube([(d*.33,5,14.01,w),(d*.33,6,14.38,w*1.23),(d*.33,6+h,14.26,w*.12)],pick([sea,deep,verdigris]),'lightmoss',6,cap=False)
            with yaw(18,(-23,0,10)):
                for y in range(18):beam((-1,y+.5,0),(1,y+.5,0),.21,.21,timber)
                for x in (-1,1):post((x,-3,0),.15,22,timber,W,9)
            for j in range(7):
                bank((pick([-1,1])*u(12,23),-.29,u(8,23)),u(1.23,3.17),coral,verdigris)
        else:
            box((0,56,0),(50,6,9),shell,rock)
            for s in (-1,1):
                with at(k=(s,1,1)):
                    post((34,-6,0),15,13,verdigris,rock,10,13)
                    for x,y in ((30,83),(26,88),(21,90),(16,91),(11,89)):
                        post((x,y,0),2,6,shell,rock,4,.15)
                    beam((9,54,0),(26,43,0),8,4,coral,rock)
            line([(x,55.77-.022*x*x,4.5) for x in np.linspace(-23,23,11)],1.1,sea,n=5)
            for x in (-13,9):oval((x,1.2,17),(4.51,1.41,2.22),timber,W,6)
        littoral()
    with piece('shell',(0,55,0),'z',.33,.128):beacon()


bark='805537';willow='b68b59';pitch='47322a';wine='983729'
cloth=['836048','a47750','5e4c40','b19165','6b4d43','795545','4a4440']
def pennant(p,d,w,c,phase,small=False):
    # Warp under tension at the root. Loose weft and split hems at the tail.
    # A flat cloth: it twists as one piece, pleats run down its length from the lashing, and the last third is torn into tongues.
    x,y,z=p;dx,dy,dz=d
    N=4 if far else (11 if small else 16);J=2 if far else 10
    dye=pick(['d9b273','b9482f','2f6d6a','e0cfa4','8c3a2b'])
    def at_(r,j):
        q=phase+7*r;th=(.55*sin(q*.55+phase)+.35*sin(phase*2.3))*min(1,r*2.2)
        W_=w*(.74+.34*min(1,r*3)-.30*r)
        v=j*W_*.5
        n=w*(.34*sin(q)+.13*sin(2.1*q+j*1.3))*r+w*(0 if far else .055*(1-.45*r)*sin(j*11+phase+r*2.4)+.035*sin(j*19-phase))
        return (x+dx*r,y+dy*r+v*cos(th)-n*sin(th),z+dz*r+v*sin(th)+n*cos(th))
    def tint(r,j):
        q=phase+7*r
        k=(.66+.34*r)*(1+.13*sin(q+.9)+(0 if far else .15*sin(j*11+phase+r*2.4+1.2)))
        hem=abs(j)>.86
        band=any(abs(r-m)<.033 for m in (.17,.27,.62))
        return hue(dye if (hem or band) and not far else c,k*(.93 if hem else 1))
    js=np.linspace(-1,1,J+1);cut=.66
    rs=np.linspace(0,cut if not far else 1,N)
    mesh([[at_(r,j) for j in js] for r in rs],c,F,both=True,colors=[[tint(r,j) for j in js] for r in rs])
    if far:return
    edges=[-1,-.42,.16,.62,1] if not small else [-1,-.15,1]
    for k in range(len(edges)-1):
        a,e=edges[k],edges[k+1];end=u(.80,1.06);m=(a+e)/2;drift=u(-.12,.12);R=[];C=[]
        for r in np.linspace(cut,end,6):
            s=(r-cut)/(end-cut);f=1-.9*s**2.2;row=[];cc=[]
            for g in (-1,0,1):
                J_=m+(e-a)*.5*f*g+drift*s;v=list(at_(r,J_));v[2]+=w*.10*s*sin(k*2.1+phase+r*9);row.append(v);cc.append(tint(r,m+(e-a)*.5*g))
            R.append(row);C.append(cc)
        mesh(R,c,F,both=True,colors=C)
def windwheel():
    ring((0,0,0),16.9,.66,.5,bronze,n=24 if far else 64,vertical=True,m=3 if far else 6)
    line([(0,0,-2),(0,0,2.6)],2.4,bronze,n=7 if far else 32,cap=True)
    for i in range(12):
        with at(r=(0,0,i*30)):
            rows=[]
            for t in np.linspace(0,1,3 if far else 13):
                r=3+13.64*t
                row=[]
                for s in ([0,1] if far else [0,.5,1]):
                    a=rad(-10*t+(22+5*t)*s)
                    row.append((sin(a)*r,cos(a)*r,(s-.5)*(1+1.6*t)+sin(pi*s)*1.3))
                rows.append(row)
            mesh(rows,[wine,'ad5033','813425'][i%3],F,both=True)
            if not far:
                line([row[0] for row in rows],.23,willow,W,7)
                with b.detail():line([row[-1] for row in rows],.086,gilt,n=5)
                line([(0,1.5,0),(0,5,0),(-2.8,16.7,-.85),(-4.25,19.25,-.7)],.27,bronze,n=7,cap=True)
                oval((-2.91,16.6,.52),(.55,.56,.48),gilt,n=9)
    if not far:
        for r in (3.46,15.72):ring((0,0,.54),r,.22,.32,gilt,n=56,vertical=True,m=4)
        oval((0,0,2.6),(2.29,2.29,1.48),gilt,n=24)
        ring((0,0,3.95),.92,.24,.13,iron,n=28,vertical=True)
def windhand(s):
    z=8*s
    main=[(-10,66,z,5),(-19,61,z,4),(-26,62,z,3.7),(-31,71,z,3),(-35,78,z,2.1)]
    tube(main,bark,'bark',6 if far else 24,1 if far else 3,cap=False)
    if not far:
        for j in range(7):
            a=j*tau/7
            tube([(x+r*.65*cos(a),y+r*.54*cos(a),Z+r*.8*sin(a),r*u(.22,.35)) for x,y,Z,r in main],pick([bark,willow,'9c6e44']),'bark',9,3,cap=False)
        for i in (1,2,3):
            x,y,Z,r=main[i]
            with at((x,y,Z),(0,0,65 if i==1 else -34)):
                for t in (-.69,0,.69):ring((0,t,0),r*1.04,.32,.36,bronze if t else rope,'leather',28)
        oval((-35,78,z),(3.4,3.39,3.66),willow,'bark',18)
        for j in range(4):
            Z=z-2.4+j*1.57
            tube([(-36,78,Z,1.02),(-37.55,81,Z,.89),(-36.82,83.51,Z,.81),(-34.6,84,Z,.73),(-33.39,82.6,Z,.45)],willow,'bark',9,3)
        tube([(-34,77,z+3,1.17),(-32,80,z+2,1.07),(-33,82,z+1,.43)],willow,'bark',10,3)
angles['mother']=(102,12,(38,16,32,8,0))
@site
def mother():
    with piece():
        for s in (-1,1):
            windhand(s)
            with yaw(s*12,(s*2,0,s*8)):
                post((0,-6,0),8,18,'827564','crag',7 if far else 28,5)
                block((0,2,0),(12,17,12))
                if not far:
                    for i in range(9):
                        with yaw(i*40):
                            box((0,2,6.42),(4.64,u(10,16),4.1),pick(['998770','756657','887863']),'ashlar',.41,col=True,t=.48)
                            if i%2:bank((0,-.2,9.1),u(2.25,4.2),'746a56','9b884a')
        # Ash staves bow into the prevailing gale
        for i in range(6 if far else 21):
            a=tau*i/(6 if far else 21);v=sin(a);s=cos(a)
            r=4.4 if far else u(1.41,2.34)
            rows=[(v*4,6,8*(1 if s>0 else -1)+4*s,r*1.46),(-1+v*5,23,10*s,r*1.24),(-3+v*4,42,6*s,r),(-9+v*6,58,9*s,r*.98),(-11+v*6,67,11*s,r*.93),(-13+v*3,75,5*s,r*.41)]
            tube(rows,[bark,'a37548','694739',willow][i%4],'bark',5 if far else 12,1 if far else 3,cap=False)
        if not far:
            for y,x,w,d in [(18,0,10,19),(36,-2,10,13),(53,-7,11,15),(66,-11,12,20)]:block((x,y,0),(w,19,d))
            for y,x,r,d in [(17,0,7.6,12),(39,-2,6.2,8),(43,-3,6.2,8),(59,-9,8,11),(68,-11,7.2,12)]:
                for j in range(3):
                    tube([(x,y+j*.69,z,r,d) for z in [0]]+[(x,y+j*.69+.6,0,r,d)],rope if j!=1 else bronze,'leather',28,cap=False)
            for s in (-1,1):
                for j in range(5):
                    tube([(-12+2.7*j,-2,s*13,1.45),(-6+1.9*j,8,s*11,1.81),(-3+j,23,s*10,1.28),(-4+j,38,s*6,.55)],pick([bark,willow]),'bark',12,3,cap=False)
                for j in range(4):
                    line([(-6,17+j*.62,s*7),(-5,20+j*.62,s*11),(0,24+j*.62,s*12),(5,31+j*.62,s*6)],.35,rope,'leather',7,3)
        # The mask, cut through with shadow
        with at((-14,80,0),(0,-55,12)):
            tube([(0,-9,0,2,4),(0,-6,1,5,6),(0,1,0,7,7),(0,8,-1,6,6),(0,12,-1,2,3)],pitch,'bark',7 if far else 28,1 if far else 3)
            tube([(0,-8,5,1,2),(0,-2,6,4,2),(0,5,5,5,3),(0,10,2,2,2)],'c4ab80',rock,6 if far else 24,1 if far else 3,sq=.73)
            if not far:
                for s in (-1,1):
                    line([(0,1.6,8),(s*2,1.42,7.91),(s*4.61,2.6,6.29)],.48,ink,'bark',8,4)
                    tube([(s*.2,3,7,.93),(s*4,4,7.1,1.11),(s*6,9,2,.91),(s*7,14,-3,.12)],willow,'bark',10,3)
                    for j in range(4):
                        tube([(s*5,-4,1,.72),(s*(6+j*.39),3,4-j,1.2),(s*(5+j),10,1-j,.71),(s*(7+j*2),13+u(0,5),-6-j,.09)],pick([willow,bark]),'bark',9,3)
                tube([(0,4,7,1),(0,-1,9,.91),(0,-2,8,.44)],'c9ad7a',rock,12)
        line([(-35,81,-12),(-35,81,21)],1.54,bronze,n=6 if far else 24,cap=True)
        # A hundred separate sailcloths, hung from the staves and the hair
        rng=np.random.default_rng(77)
        for j in range(100):
            s=(-1)**j;f=rng.uniform
            if j<70:
                y=12+56*j/70;x=np.interp(y,[12,39,67],[1,-2,-9])
                z=s*(8.3+2.1*cos(j*.11))
                d=(f(29,59),f(-14,-1),s*f(6,15))
                w=f(2.56,6.44)
                if s>0 and y>57:d=(d[0],-31,d[2]*.45)
            else:
                y=f(74,90);x=-14;z=s*f(1,4)
                d=(f(31,66),f(-19,5),s*f(2,13));w=f(1,3.9)
            if far and j%4:continue
            pennant((x,y,z),d,w*(2.32 if far else 1),('c5a06e' if j%17==2 else cloth[j%7]),j*1.52,j%3!=0)
        if not far:
            for i in range(5):
                s=(-1)**i
                flight((29 if s==1 else 9,i*12,2*s),90*s,12,20,timber,W)
                deck((7 if s==1 else 31,12*(i+1),0),4,9,timber)
            for x in (7,18,31):
                for z in (-4.5,4.5):
                    h=59 if x==7 else 53 if x==18 else 47
                    post((x,-6,z),.57,h+6,timber,'bark',10,.41)
                    block((x,h*.5-3,z),(.9,h+6,.9))
                    for y in range(11,h+1,12):
                        beam((x,y-7,z),(18 if x!=18 else 7,min(y,53),z),.38,.49,timber)
            deck((7,60,11.25),4,13.5,timber)
            flight((5,60,16),90,18,31,willow,W)
            deck((-30,78,13),8,10,timber)
            for x in (-3,-9,-18,-26):
                beam((x-1,59,5),(x,62-.58*x,16),1.06,1.13,bronze,W,.11)
            for p in ((31,0,5.4),(6,36,4),(32,48,-3),(-31,78,10)):lamp(p)
            # Tokens left on the windward side of the cairns
            line([(33,4,-1),(36,3.44,-1),(39,4,-1)],.07,rope,'leather',6,4)
            with b.detail():
                for j in range(7):
                    x=33.62+j*.79
                    y=3.44+.058*(x-36)**2
                    line([(x,y,-1),(x+.23,y-.72,-.83)],.043,rope,'leather',4)
                    post((x+.23,y-1,-.83),.21,.36,gilt,M,8,.08)
            for i in range(5):
                grass((31+i*.55,0,4.9),.89,'c5954d',9)
            for i in range(7):
                bank((u(28,42),-.24,u(5.9,8.34)),u(.78,1.45),'83674b','b29254',2)
            for x in (33,39):
                post((x,-5,-1),.52,12,bark,'bark',12,.28);block((x,1,-1),(.91,11,.91))
                for j in range(3):
                    for i in range(5):
                        with yaw(i*72,(x,j*.75,-1)):
                            b.rock((0,0,1.5-.4*j),(1.12,.76,1),'crag',pick(['73685b','877e6e','6d675e']),1)
                for j in range(5):pennant((x,4.6+j*.47,-1),(u(3,7),u(-1,.7),u(.2,1.81)),.43,wine if j==2 else rope,j,True)
                for j in range(5):grass((x+u(-2,2),0,u(.1,2)),u(.58,1.23),'a58a48',7)
        else:
            for x in (7,31):box((x,23,0),(1.2,54,1.2),bark,W)
            beam((7,60,16),(-31,78,16),4,1.1,timber)
    with piece('wheel',(-35,81,21),'z',-.31):windwheel()


def connectors():
    def path(y,*xz):
        for a,z in zip(xz,xz[1:]):
            for x,t in np.linspace(a,z,17):trail.append(A([x,y,t]))
    if country=='golden':
        path(58,(22,-6.1),(22,-7),(20,-7))
    if country=='silver':path(25,(-19.44,-2),(-19.6,.5),(-12,.5),(0,9))
    if country=='halcyon':path(60,(14.73,3.8),(14.5,0),(-14,0))
    if country=='mother':
        for i in range(4):
            s=(-1)**i
            path(12*(i+1),(19-s*12,2),(19-s*12,-2))
        path(60,(7,2),(7,16),(5.1,16))
        path(78,(-26.1,16),(-30,16),(-30,12))

if __name__=='__main__':build()

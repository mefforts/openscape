"""Eight horizon landmarks. Run in Blender with optional -- [countries] [--quick] [--shots=hero,foot,far,night,footnight,farnight] [--review]."""
import os,sys,math,contextlib,runpy
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,mathutils
from kit import hexc,B,rot,frame,norm,np,GAME
from math import sin,cos,radians as rad,pi,sqrt,atan2,degrees
from PIL import Image
A=np.array
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out=os.path.join(GAME,'..','pictures')
W='planks'; M='brushed'; P='paint'; G='gold'; F='fabric'; S='flagstone'
oak='ceb08b'; dark='493630'; ink='2c3033'; brass='ad8451'; lit='ffad55'; honey='e9bd77'
iron='46494a'; edge='c4a475'; pat='45665e'; soot='22212a'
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
# The small straight pieces use a single bevel along the length. Keep
# the old collision box independent of the cut corners and wear.
def box(p,s,c,l=M,v=0,e=0,col=False,t=1):
    if col and not far and b is parts[''][0]: b.colbox(p,s)
    with b.detail() if not far and max(s)<.2 else contextlib.nullcontext():
        if far or v>.07 or e or min(s)<.21:
            b.box(p,s,l,c,0 if far else v,emit=e,taper=t)
            return
        i=np.argmax(s);j=(i+1)%3;k=(i+2)%3
        h=A(s)/2;w,d=h[j],h[k];r=min(w*.4,d*.4,v or .095)
        xy=[(-w+r,-d),(w-r,-d),(w,-d+r),(w,d-r),(w-r,d),(-w+r,d),(-w,d-r),(-w,-d+r)]
        V=np.roll([(u,x,z) for u in (-h[i],h[i]) for x,z in xy],i,axis=1)
        V[:,::2]*=np.where(V[:,1:2]>0,t,1.)
        b.poly(V+p,[tuple(range(8)),tuple(range(8,16))]+[(a,(a+1)%8,(a+1)%8+8,a+8) for a in range(8)],l,c)
def block(p,s):
    if not far:b.colbox(p,s)

def weave(rows,c,l=F,e=0,wrap=True,flip=False,both=False,flat=False):
    """Quadrilateral cloth, cliff or surface of revolution with vertex dye."""
    v=A(rows,float);m,n=v.shape[:2]
    ix=np.arange(m*n).reshape(m,n)
    a=ix[:-1];d=np.roll(a,-1,1)
    f=np.stack((a,d,d+n,a,d+n,a+n),-1)
    f=(f if wrap else f[:,:-1]).reshape(-1,3)
    if flip:f=f[:,::-1]
    v=v.reshape(-1,3);p=v[f];N=None
    if not flat:
        q=norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
        z=np.zeros_like(v)
        for i in range(3):np.add.at(z,f[:,i],q)
        N=norm(z)[f]
    dye=A(c).reshape(-1,3)[f] if np.ndim(c)>1 else c
    b.tri(p,N,None,l,dye,emit=e)
    if both:b.tri(p[:,::-1],None if flat else -N[:,::-1],None,l,dye[:,::-1] if np.ndim(dye)>1 else c,emit=e)

def turn(pr,c,l=M,n=32,e=0,colors=None,flat=False):
    # profile runs up the outside, down the bore
    a=np.arange(n)*tau/n
    v=[np.stack([r*np.sin(a),y+0*a,r*np.cos(a)],1) for r,y in pr]
    if colors is not None:c=np.repeat([hexc(q) for q in colors],n,0)
    weave(v,c,l,e,flat=flat)
def rod(a,z,r,c,l=M,t=None,n=8,e=0,cap=True):
    if not far and r>=2:n=max(n,24)
    with b.detail() if 2*r<.2 and not far else contextlib.nullcontext():
        b.loft([(a,r,r),(z,r if t is None else t,r if t is None else t)],l,c,n,True,emit=e,cap=cap,us=1,wts=[{0:1.}]*2)
def spin(p,pr,c,l=M,n=16,e=0,cap=True):
    if not far and max(r for r,y in pr)>=3:n=max(24,n)
    with at(p):
        turn(pr,c,l,n,e)
        if cap:
            for (r,y),sg in [(pr[0],-1),(pr[-1],1)]:
                if r>.0001:
                    v=[point(i*360/n,r,y) for i in range(n)]
                    b.tri([[(0,y,0),v[i],v[(i+sg)%n]] for i in range(n)],None,None,l,c,emit=e)

def spline(ps,steps=3):
    v=A(ps,float);p=np.vstack([v[0],v,v[-1]])
    def arc(a,b,c,d,t):
        return b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a)))
    return [arc(*p[i:i+4],j/steps) for i in range(len(v)-1) for j in range(steps)]+[v[-1]]

def tube(seq,c,l=M,n=10,e=0,cap=True,smooth=True,sq=1):
    if not far and max(p[3] for p in seq)>2.5:n=max(24,n)
    # Keep the parallel-transport frame even when the ends double back.
    rings=[(p[:3],p[3],p[-1]) for p in seq]
    with b.detail() if max(p[3] for p in seq)<.1 and not far else contextlib.nullcontext():
        b.loft(rings,l,c,n,smooth,emit=e,cap=cap,sq=sq,us=max(1,round(seq[0][3]*4)),wts=[{0:1.}]*len(seq))
        data=(b.detv if b.det and not far else b.cur)['s'][-1]
        size=2*n*(len(seq)-1)
        p=data['p'][:size]
        if (np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])*data['n'][:size,0]).sum()<0:
            for k,v in data.items():
                v=v.copy();v[:size]=v[:size,::-1];data[k]=v
def oval(p,s,c,l=M,n=12,e=0,smooth=True):
    x,y,z=p;w,h,d=s
    tube([(x,y+h*sin(a),z,w*cos(a),d*cos(a)) for a in np.linspace(-1.569,1.569,21 if w>3 and not far else 6)],c,l,n,e,False,smooth)
def beam(a,z,w,d,c,l=W,v=0,e=0,col=False):
    a=A(a);z=A(z);u=z-a
    with at((a+z)/2,(-degrees(atan2(u[1],math.hypot(u[0],u[2]))),degrees(atan2(u[0],u[2])),0)):
        box((0,0,0),(w,d,np.linalg.norm(u)),c,l,v,e,col)
def ring(p,r,w,h,c,l=M,n=24,e=0,vertical=False):
    with at(p,(90 if vertical else 0,0,0)):
        if not far and r>=3:n=max(n,24)
        x=r+w/2;y=r-w/2;z=h/2
        if not far and r>=3 and min(w,h)>.43:
            a=min(.19,w*.23,h*.23)
            turn([(x-a,-z),(x,-z+a),(x,z-a),(x-a,z),(y,z),(y,-z),(x-a,-z)],c,l,n,e,
                 [c,hexc(c)*1.28,c,hexc(c)*1.4,c,hexc(c)*.63,c])
        else:
            turn([(x,-z),(x,z),(y,z),(y,-z),(x,-z)],c,l,n,e)
def disc(p,r,d,c,l=M,n=16,e=0):
    x,y,z=p;rod((x,y,z-d/2),(x,y,z+d/2),r,c,l,n=n,e=e)
# Forged stud with a recessed skirt
def boss(p,r,c=brass):
    with at(p,(90,0,0)):
        turn([(r,-.08*r),(.84*r,.39*r),(.02*r,.59*r)],c,n=7)
def scatter(p,w,d,k,c,l='rubble',height=.6):
    # use a different random stream from the layout and collision
    save=b.r;b.r=rng
    for _ in range(k):
        u=rng.uniform(.19,1)**2
        a=A(p)+[rng.uniform(-w,w),0,rng.uniform(-d,d)]
        with at(a,(0,rng.uniform(0,360),0)):
            b.rock((0,0,0),(1.55*u,height*u,u),l,rng.choice(c),1,rough=.56)
    b.r=save
def fronds(p,k=5,r=1,c='868548',down=False):
    save=b.r;b.r=rng
    for i in range(k):
        with yaw(137*i,p):
            b.card((0,0,0),(0,-1 if down else .85,rng.uniform(.15,1)),(1,0,0),r*.9,r*rng.uniform(.58,1.53),'vine' if down else 'fern',c,nrm=(0,.75,1))
    b.r=save
def patinate(q,p):
    for mesh in (q.k,q.detv,q.farv):
        for d in mesh.get('s',[]):
            if d['u2'][0,0,1]>0:continue
            x,y,z=(d['p']+p).transpose(2,0,1)
            dust=np.clip(1-y/9,0,1)
            fade=.92+.17*np.clip(y/77,0,1)+.095*np.sin(x*1.56+z*.97+y*.28)
            d['c'][...,:3]*=fade[...,None]*(1-dust[...,None]*[.4,.46,.54])
def count(k):
    return sum(len(d['p']) for ds in k.values() for d in ds)
def study(country,shots):
    # Use the supplied preview shader and Blender glTF importer. Assemble at rest
    # before aiming the camera, and put the preview ground at actual grade.
    argv=sys.argv
    sys.argv=['preview.py','--']
    module=runpy.run_path(os.path.join(os.path.dirname(__file__),'preview.py'))
    sys.argv=argv
    scene=bpy.context.scene
    quick='--quick' in args
    scene.cycles.samples=2 if quick else 4
    scene.cycles.max_bounces=2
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
                leaf=s.material.name.split('.')[0]=='l'
                glass=s.material.name.split('.')[0]=='g'
                s.material=module['material']('surface')
                if leaf:
                    nt=s.material.node_tree;bs=nt.nodes['Principled BSDF']
                    nt.links.remove(bs.inputs['Emission Strength'].links[0])
                    bs.inputs['Emission Strength'].default_value=0
                if glass:s.material.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.18
            objects.append((o,base=='far'))
        for tag,xyz in obj.anchor.items():
            if tag.startswith('warm'):
                lamp=bpy.data.lights.new(tag,'POINT');lamp.energy=295;lamp.color=(1,.48,.16);lamp.shadow_soft_size=.72
                light=bpy.data.objects.new(tag,lamp);scene.collection.objects.link(light)
                light.location=(xyz[0]+p[0],-xyz[2]-p[2],xyz[1]+p[1])
    bpy.ops.mesh.primitive_plane_add(size=5000)
    g=bpy.context.object;mat=bpy.data.materials.new('Ground');mat.use_nodes=True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.102,.12,.12,1);g.data.materials.append(mat)
    world=bpy.data.worlds.new('Sky');scene.world=world;world.use_nodes=True
    sun=bpy.data.lights.new('light','SUN');sun.angle=.065
    ob=bpy.data.objects.new('light',sun);scene.collection.objects.link(ob);ob.rotation_euler=(rad(44),0,rad(-33))
    cam=bpy.data.cameras.new('Camera');co=bpy.data.objects.new('Camera',cam);scene.collection.objects.link(co);scene.camera=co
    h,ang,foot=angles[country]
    folder=os.path.join(out,next((x[8:] for x in args if x.startswith('--round=')),''))
    os.makedirs(folder,exist_ok=True)
    for v in shots:
        night=v.endswith('night')
        for o,f in objects:o.hide_render=f!=(v.startswith('far'))
        world.node_tree.nodes['Background'].inputs[0].default_value=(.038,.058,.13,1) if night else (.38,.51,.76,1)
        sun.energy=.62 if night else 3.65
        sun.color=(.5,.68,1) if night else (1,.92,.8)
        w=(336 if quick else 600) if not v.startswith('far') else 224
        scene.render.resolution_x=scene.render.resolution_y=w
        d={'back':ang+158,'side':ang+81,'front':0,'night':ang-40 if country=='crown' else ang-28}.get(v,ang)
        radius=600 if v.startswith('far') else 80 if v=='front' else 80
        altitude=h*(.68 if country=='wraith' else .55 if country=='crown' else .65 if v=='back' else .43) if not v.startswith('far') else 1.7
        if v.startswith('foot'):
            x,z,xx,yy,zz=foot
            co.location=(x,-z,1.7);target=(xx,-zz,yy);cam.lens=19
        else:
            x,y,z=point(d,radius,altitude)
            co.location=(x,-z,y);target=(0,0,h*(.42 if country=='titan' and v in ('hero','night','front') else .49))
            if country=='wraith' and not v.startswith('far'):
                target=(0,-13,h*.43)
            cam.lens=36*radius/(h*(1.86 if v.startswith('far') else framing.get(country,1.48)))
        co.rotation_euler=(mathutils.Vector(target)-co.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=os.path.join(folder,filename('')+'_'+v+'.png')
        bpy.ops.render.render(write_still=True)

import json
from math import tau,ceil
def filename(k):return 'lm_'+country+('_'+k if k else '')
angles={}
framing=dict(last=1.65,titan=1.56,saltglass=1.97,dusk=1.69,crown=2.13,bells=2.35,wraith=2.54,glimmer=1.62)
def walk(p):
    if not far and '--walk' in args:
        trail.append((b.M@np.r_[p,1])[:3])

def check_walk(q):
    if not trail:return
    from mathutils.bvhtree import BVHTree
    V=np.concatenate(q.col).reshape(-1,3)
    tree=BVHTree.FromPolygons(V.tolist(),np.arange(len(V)).reshape(-1,3).tolist(),all_triangles=True)
    issues=[]
    for p in trail:
        hit=tree.ray_cast(p+[0,.10,0],(0,-1,0),.21)
        head=tree.ray_cast(p+[0,.11,0],(0,1,0),1.74)
        if hit[0] is None or head[0] is not None:
            issues.append((p.round(2).tolist(),'gap' if hit[0] is None else 'box %d'%(head[2]//12)))
    print('WALK',country,len(trail),len(issues),issues[:6],issues[-3:],flush=True)
    if '--clearance' in args:
        P=np.concatenate([d['p'] for k in (q.k,q.detv) for d in k.get('s',[])]).reshape(-1,3)
        tree=BVHTree.FromPolygons(P.tolist(),np.arange(len(P)).reshape(-1,3).tolist(),all_triangles=True)
        hits=[]
        for i,p in enumerate(trail):
            hit=tree.ray_cast(p+[0,.151,0],(0,1,0),2.448)
            if hit[0] is not None:hits.append((i,p.round(2).tolist(),round(hit[3]+.151,3)))
        print('VISUAL',country,len(hits),hits[:8])
def check_motion():
    # Broad contact audit, including intended connections to shafts and pivots.
    from mathutils.bvhtree import BVHTree
    def body(q,p,rotation):
        t=np.concatenate([d['p'] for d in q.k['s']])@rotation.T+p
        return BVHTree.FromPolygons(t.reshape(-1,3).tolist(),np.arange(t.size//3).reshape(-1,3).tolist(),all_triangles=True),t
    base,_=body(parts[''][0],A([0,0,0]),np.eye(3))
    for k,(_,scale,x,y,z,axis,rate,swing) in motions.items():
        nums=[];centres=[]
        for a in ([-swing,0,swing] if swing else [0,.27,.56,1.17]):
            R=rot(*(degrees(a) if ax==axis else 0 for ax in 'xyz'))
            moving,t=body(parts[k][0],A([x,y,z]),R)
            ids=list(set(i for i,j in moving.overlap(base)))
            if ids and '--contacts' in args and a==0:
                fixed=np.concatenate([d['p'] for d in parts[''][0].k['s']])
                idx=np.unique([j for i,j in moving.overlap(base)])
                print('CONTACT',k,len(idx),fixed[idx].mean(1)[::max(1,len(idx)//8)].round(2).tolist())
            nums.append(len(ids))
            if ids:centres.extend(t[ids].mean(1))
        print('MOTION',country,k,nums, np.round([np.min(centres,0),np.max(centres,0)],1).tolist() if centres else [],flush=True)
def build():
    global country,b,parts,motions,far,trail,rng
    shots=next((x.split('=')[1].split(',') for x in args if x.startswith('--shots=')),[])
    manifest={}
    for country,fn in jobs.items():
        if any(not x.startswith('--') for x in args) and country not in args:continue
        parts={};motions={};b=None;trail=[]
        for far in (False,True):
            rng=np.random.default_rng(810)
            fn()
        for q,p in parts.values():
            # Large bevels were modelled explicitly. Only finish small joinery here.
            q.solids=[s for s in q.solids if s[-1]>0]
            q.crisp()
            patinate(q,p)
        if '--audit' in args:
            import hashlib
            print('COL',filename(''),hashlib.sha256(np.concatenate(parts[''][0].col).round(5).tobytes()).hexdigest())
        check_walk(parts[''][0])
        if '--motion' in args:check_motion()
        near=sum(count(q.k)+count(q.detv) for q,p in parts.values())
        low=sum(count(q.farv) for q,p in parts.values())
        lights=sum(len(q.anchor) for q,p in parts.values())
        print('COUNTS',country,near,low,'boxes',sum(len(q.col) for q,p in parts.values()),'lights',lights,flush=True)
        assert lights<=4 and all(len(c)==12 for q,p in parts.values() for c in q.col)
        if '--quick' not in args:assert near<=110000 and low<=1600,(near,low)
        points=[]
        for key,(q,p) in parts.items():
            for mesh in [q.k,q.farv]:
                assert all(np.isfinite(d[k]).all() for d in mesh['s'] for k in ('p','n','uv','u2','c'))
            points.append(np.concatenate([d['p'] for d in q.k['s']]).reshape(-1,3)+p)
            print('PART',filename(key),count(q.k)+count(q.detv),count(q.farv),flush=True)
            if not ('--review' in args or '--check' in args):q.even();q.save(filename(key),0 if '--quick' in args else (6 if key else 10),18,ground=not key)
        lo=np.concatenate(points).min(0);hi=np.concatenate(points).max(0)
        print('BOUNDS',country,lo.round(2),hi.round(2),'SIZE',(hi-lo*[1,0,1]).round(1),flush=True)
        manifest[filename('')]=list(motions.values())
        if shots:study(country,shots)
    if len(manifest)==8 and '--list' in args:
        with open(os.path.join(GAME,'..','marks.json'),'w') as f:
            json.dump(manifest,f,indent=2)
    if '--sheets' in args:
        folder=os.path.join(out,next((x[8:] for x in args if x.startswith('--round=')),''))
        for view in shots:
            w=224 if view.startswith('far') else 420
            sheet=Image.new('RGB',(w*4,w*2))
            for i,site_name in enumerate(jobs):
                path=os.path.join(folder,'lm_'+site_name+'_'+view+'.png')
                if os.path.exists(path):
                    with Image.open(path) as im:
                        sheet.paste(im.resize((w,w),Image.Resampling.LANCZOS),(i%4*w,i//4*w))
            sheet.save(os.path.join(folder,'all_'+view+'.jpg'),quality=96)

ivory='c2b49a'; sea='476860'; sky='9bc6bd'; red='80332c'; ruby='67262a'; wood='996d51'
def line(ps,r,c,l=M,n=6,e=0):
    tube([(*p,r) for p in ps],c,l,n,e,False)
def pole(p,h,c=lit,warm=False):
    if far:return
    with at(p):
        spin((0,0,0),[(.32,-.4),(.32,.4),(.15,.65),(.12,h),(.35,h+.16)],ink,n=6)
        spin((0,h,0),[(.26,.1),(.38,.68),(.21,.89)],lit if warm else brass,P if warm else M,8,.92 if warm else 0)
        spin((0,h,0),[(.47,.73),(.47,.83),(.1,1.12)],brass,n=6)
        block((0,h/2,0),(.42,h,.42))
        if warm:b.mark('warm',(0,h+.5,0))
def route(p,a,w,h,run,c=oak,l=W,edge=brass,rails=True,glow=lit,solid=False):
    # local -Z, with free standing stringers
    if far:return
    with yaw(a,p):
        N=ceil(h/.285)
        for i in range(N):
            y=h*(i+1)/N;d=y+1 if solid else .44
            if country=='bells':
                step=run/N
                block((0,y-d/2,-run*(i+.5)/N),(w,d,step+.006))
                with at((0,y,-step*(i+.5))):
                    b.extr([(-w/2,-d),(w/2,-d),(w/2,0),(0,-.047),(-w/2,0)],step+.006,l,hexc(c)*rng.uniform(.66,1.06))
            else:box((0,y-d/2,-run*(i+.5)/N),(w,d,run/N+.006),c,l,col=True)
            for u in (-1.36,0,1.36):walk((u,y,-run*(i+.5)/N))
            if i%4==0:
                with b.detail():box((0,y-.058,-run*i/N-.02),(w,.11,.066),edge,M)
        for s in (-1,1):
            x=s*(w/2+.09)
            beam((x,-.22,0),(x,h-.22,-run),.24,.58,edge,M,.04)
            if rails:
                beam((x,1,0),(x,h+1,-run),.16,.16,edge,M,col=True)
                for t in np.linspace(0,1,ceil(run/3)+1):
                    box((x,h*t+.4,-run*t),(.19,1.36,.19),ink,col=True)
                    box((x,h*t+.98,-run*t),(.22,.19,.22),brass,M)
def switch(x,z,y,w,h,run,N,c=oak,l=W,edge=brass,glow=lit):
    # First lane at +z goes right
    for i in range(N):
        s=(-1)**i;u=x+s*(run+w)/2;v=y+h*(i+1)
        if far:
            beam((x-s*run/2,v-h,z),(x+s*run/2,v,z),2*w,1.2,c,l)
            continue
        route((x-s*run/2,v-h,z+s*w/2),-90*s,w,h,run,c,l,edge,True,glow)
        box((u,v-.34,z),(w,.68,2*w+.48),c,l,.08,col=True)
        for t in np.linspace(-1,1,12):walk((u,v,z+t*w*.86))
        for t in (-1,1):
            beam((u-s*w/2,v-2.7,z+t*w*.83),(u+s*w*.46,v-.47,z+t*w*.83),.33,.39,edge)
        beam((u+s*w/2,v+1,z-w),(u+s*w/2,v+1,z+w),.19,.18,edge,M,col=True)
        for t in (-1,1):pole((u+s*w*.46,v,z+t*w*.97),1,glow)
def house(p,a,c,roof,k=1):
    with at(p,(0,a,0),k):
        box((0,1.45,0),(5,3.4,4.8),c,'plaster',.12,col=True)
        if far:return
        b.extr([(-2.5,3),(2.5,3),(0,5.55)],4.77,W,oak)
        for s in (-1,1):
            beam((0,5.65,0),(3.12*s,2.62,0),6.15,.48,roof,'shingle',.09)
            for z in [-2.97,2.97]:
                beam((0,5.57,z),(3.1*s,2.54,z),.33,.36,oak,W,.055)
                box((s*2.31,1.55,z*.802),(.32,3.23,.33),dark,W)
            box((1.55*s,1.62,2.44),(1,1.48,.25),wood,W,.06)
            for j in (-1,1):box((1.55*s+.19*j,1.65,2.59),(.31,1.1,.1),lit,P,e=.84)
            box((s*2.51,1.55,0),(.15,1.33,1.65),wood,W)
            for j in (-1,1):box((s*2.6,1.55,j*.33),(.07,1.08,.54),honey,P,e=.76)
        box((0,1.18,2.47),(1.45,2.5,.21),dark,W,.09)
        box((0,1.11,2.6),(1.14,2.26,.11),roof,W,.04)
        disc((0,4,2.44),.58,.21,dark,n=10)
        disc((0,4,2.57),.39,.09,honey,n=10,e=.85)
        disc((.39,1.06,2.71),.075,.16,brass,n=6)
        box((1.61,4.68,-1),(1,2.9,1),wood,'brick',.07)
        box((1.61,6.1,-1),(1.24,.43,1.24),ivory,'castle',.05)
def crystal(p,h,r,c,tip,angle=(0,0,0),e=.42,solid=False):
    with at(p,angle):
        seq=[((0,t*h,0),r*q,r*q) for t,q in [(0,.8),(.16,1),(.72,.87),(1,.045)]]
        b.loft(seq,P,c,5,False,tints=[ink,c,c,tip],emit=e)
        if solid:block((0,h*.41,0),(r*1.35,h*.82,r*1.35))
def skin(rows,c,l=M,e=0,flip=False,both=False,wrap=False):
    ts=[]
    for a,d in zip(rows,rows[1:]):
        for i in range(0 if wrap else 1,len(a)):
            ts.extend([[a[i-1],a[i],d[i]],[a[i-1],d[i],d[i-1]]])
    if both:ts.extend([t[::-1] for t in ts])
    b.tri(A(ts)[:,::-1] if flip else ts,None,None,l,c,emit=e)
def banner(p,w,h,c,trim=brass,drift=0):
    # Warp threads stay together across the top. Uneven loss at the free end.
    with at(p):
        n=14;phase=rng.uniform(-1,1)
        loss=rng.uniform(0,.09,n+1)**1.17
        loss[rng.integers(1,n-1)]=.24
        rows=[];cols=[]
        for t in (0,.07,.29,.53,.74,.89,1):
            row=[];col=[]
            for i,x in enumerate(np.linspace(-.5,.5,n+1)):
                f=cos(21*x+phase+1.8*sin(t*4+phase))+.46*sin(33*x-t*5)
                row.append((x*w+drift*t+.42*sin(t*6)*t,-h*t*(1-loss[i]*t**6)+w*abs(x)*t*t,
                            w*(.055*f+.117*sin(5*t+phase)*t)))
                col.append(hexc(trim if i in (0,n) else c)*(.72+.2*f+.55*t))
            rows.append(row);cols.append(col)
        weave(rows,cols,wrap=False,both=True,flip=True)
        with b.detail():
            for i in [1,3,4,11,13]:
                x,y,z=rows[-1][i]
                skin([[(x-.07,y,z),(x+.07,y,z)],[(x-.1,y-.82,z+.23),(x-.08,y-.74,z+.22)]],c,F,both=True)
def bell(r,c,trim,glow,n=16,clap=True):
    with at(k=r):
        c='73523a' if c!=pat else '51655a'
        if far:
            spin((0,0,0),[(1,-1.68),(.61,-.93),(.5,-.31),(.16,0)],c,n=8)
            return
        n=36 if r>7 else 26 if r>=3 else 14 if r>1 else 9
        pr=[(.01,-.31),(.34,-.36),(.45,-.65),(.51,-1.05),(.64,-1.43),(.85,-1.68),(.93,-1.73),(1,-1.71),(1,-1.64),(.96,-1.61),(.84,-1.48),(.72,-1.29),(.63,-1.04),(.568,-.71),(.539,-.44),(.51,-.34),(.41,-.23),(.25,-.18),(.12,-.15),(.09,.02),(.01,.03)]
        turn(pr,c,M,n,colors=[soot]*5+[iron,brass,edge,brass,c,'745338',c,c,'614333',pat,c,brass,c,ink,ink,ink])
        if r>=2:
            for y,z,h in [(-1.49,.86,.061),(-1.32,.754,.026),(-.51,.55,.048),(-.418,.54,.018)]:
                turn([(z+.01,y-h),(z+.026,y-h*.44),(z+.014,y+h*.44),(z-.03,y+h)],brass,n=n,colors=[iron,brass,edge,c])
        if r>=3:
            for j in range(12):
                with yaw(j*30):
                    boss((0,-1.17,.685),.046,brass)
                    skin([[(-.022,-.64,.565),(.021,-.64,.565)],[(-.017,-.94,.619),(.01,-.93,.62)],[(0,-1.09,.66),(.006,-1.08,.66)]],pat if j%3==0 else '50392c')
        if clap:
            rod((0,0,0),(0,-1.84,0),.068,ink,n=8)
            spin((0,-1.84,0),[(.09,-.22),(.17,-.12),(.2,.02),(.18,.1),(.1,.21)],iron,n=14)

@site
def titan():
    jade='7bceac'; patina='386153'; hide='704431'; stone='868477'
    with piece():
        with at((-7,0,-9),(0,0,7)):
            staff=[(6,-8),(5.57,6),(5,31),(4.48,51),(4,65),(5.4,99),(5,110)]
            if far:spin((0,0,0),staff,hide,'bark',8)
            else:
                rows=[];cols=[]
                for y in np.linspace(-8,110,31):
                    r=np.interp(y,[p[1] for p in staff],[p[0] for p in staff])
                    rows.append([]);cols.append([])
                    for i in range(48):
                        f=sin(1.96*i+sin(.24*y))+.5*cos(2.47*i+.14*y)
                        rows[-1].append(point(i*7.5+y*.29+3*sin(y*.27+i*.42),r+.32*f,y))
                        cols[-1].append(hexc(hide)*(.96+.35*f))
                weave(rows,cols,'bark')
                for j in range(13):
                    line([r[j*3] for r in rows[:17]],.19,'865c3f','bark',5)
                for j in range(6):
                    with yaw(j*60):
                        tube([(0,-1,7.5,1.46),(0,1,5.83,1.28),(0,8,4.96,.47)],hide,'bark',9)
                        scatter((0,0,6.24),1.85,1.15,9,[stone,'6d674e','655135'])
                        fronds((0,0,6.51),7,1.57,'706e38')
            if not far:
                block((0,49,0),(8.8,114,8.8))
                for y in (4,28,54,92,105):
                    r=5.4 if y in (4,92,105) else 4.95
                    spin((0,y,0),[(r,-2),(r+.57,-1.57),(r+.59,1.5),(r,2)],patina,n=16)
                    for t in (-1,1):
                        ring((0,y+t*1.43,0),r+.61,.45,.54,brass,n=16)
                    for j in range(8):
                        with yaw(j*45):boss((0,y,r+.57),.49,brass)
                # Broad hide strips rubbed thin across the middle
                spin((0,0,0),[(4.8,55),(5,59),(4.52,72),(5.19,87),(5.1,93)],dark,'leather',32)
                rows=[];dye=[]
                for t in np.linspace(0,10,321):
                    y=55.7+t*3.36
                    r=5.11+.004*(y-71)**2
                    wear=max(0,cos(t*tau+.21))*max(0,1-abs(y-73)/14)
                    rows.append([point(360*t,r+dr,y+dy) for dr,dy in [(-.26,0),(.11,.15),(.06,2.91),(-.17,3.54)]])
                    dye.append([hexc(c)*(1+.81*wear) for c in [dark,'a5754e','815038','583427']])
                weave(rows,dye,'leather',wrap=False)
                for sign in (-1,1):
                    for a in (0,180):
                        line([point(a+sign*360*t,5.49+.31*cos(t*6*pi)*sign+.004*(33*t-16)**2,57+33*t) for t in np.linspace(0,1,65)],.34,oak if sign==1 else dark,'leather')
                for j in range(6):
                    with yaw(60*j):
                        line([(0,30,5),(0,42,4.65),(0,53,4.5)],.17,brass)
        crook=[(-20,102,-9,5),(-20,113,-9,5.5),(-16,121,-9,5.2),(-7,125,-9,5),(6,125,-9,4.2),(16,120,-9,3.7),(20,112,-9,3.1),(19,106,-9,2.67),(14,104,-9,2.2),(11,108,-9,1.3)]
        tube(crook if far else spline(crook,4),hide,'bark',6 if far else 32)
        if far:
            for h in (7,53,91):
                rod((-7-.12*h,h,-9),(-7-.12*h,h+2,-9),6.1,patina,M,n=6)
            rod((15,100,-9),(15,106,-9),1.3,brass,n=4)
        if not far:
            for t in (-1,1):
                line([(x,y,z+t*r) for x,y,z,r in spline(crook,4)],.55,brass)
                line([(x,y,z+t*r*1.01) for x,y,z,r in spline(crook[1:-1],4)],.23,patina,M)
            for j in [2,3,4,5,6]:
                p=A(crook[j][:3]);d=norm(A(crook[j+1][:3])-crook[j-1][:3])
                rod(p-d,p+d,crook[j][-1]+.68,brass,n=14)
            ring((15,103,-9),3.8,1.16,1.5,brass,vertical=True)
        # Staggered timber stair and lookout
        switch(-10,1,0,4,6,12,6)
        box((-18,35.35,-8.5),(15,1.3,11),wood,W,.18,col=True)
        house((-21,36,-8),0,ivory,patina,1.59)
        if not far:
            for x in (-18,-2):
                for z in (-2.8,4.8):
                    box((x,14,z),(.56,41,.6),wood,W,col=True)
                for y in (6,18,30):
                    beam((-8-.12*y,y-5,-9),(x,y-.36,1),.87,1.1,wood,W,.08)
            for s in (-1,1):beam((-11,27,-8),(-18,35,-8+4*s),.92,.9,oak,W)
            pole((-1,0,6),2.4,jade,True)
            for s in (-1,1):
                beam((-16+s*1.8,0,6),(-16+s*1.8,4,6),.27,.32,wood,W)
                for i in range(6):
                    x=-16+s*(2.4+i*.6)
                    b.rock((x,.56,6),(1.25,1.41,.86),'grass','79723f',1)
            beam((-18,4,6),(-14,4,6),.31,.27,wood,W)
            for i in range(5):
                a=-17.4+.7*i
                rod((a,4,6),(a,3.4,6),.045,ink,n=4)
                spin((a,3.38,6),[(.29,-.53),(.13,-.12),(.07,.08)],brass,n=10)
            for i in range(5):
                with at((-13+i*1.88,35,-13),(0,0,10)):
                    banner((0,0,0),1.78,6+2*cos(i*2),red,ivory)
            rod((-10,46,-10),(-43,46,-10),.48,brass)
        else:rod((-10,46,-10),(-43,46,-10),.8,brass,n=4)
        # Stone gauntlet. Cuffed wrist, cupped palm, articulated fingers
        with yaw(8,(14,0,2)):
            tube([(0,0,-24,10,8),(0,0,-21,11,8),(0,0,-13,8,6),(0,0,-5,14,8),(0,0,3,14,7),(0,0,7,12,5.8)],stone,'mossrock',6 if far else 14,sq=.66)
            if not far:
                block((0,0,-16),(17,12,14));block((0,-.5,-1),(24,13,14))
                for z,r in [(-22,11.3),(-19,10.7),(-13,8.8)]:
                    tube([(0,0,z-1,r,r*.79),(0,0,z+1,r,r*.79)],brass if z==-19 else patina,n=14,sq=.66)
                disc((0,0,-23.98),6.2,.43,dark)
            for i,(x,end) in enumerate([(-10,22),(-3,26),(4,24),(10,19),(15,7)]):
                u=x*1.52;d=4 if i!=4 else -5
                ps=[(x*.83,1,d,3.65),(x*1.21,2,(end+d)*.5,3.38),(u,1.5,end-3,2.87),(u,1,end,1.66)]
                tube(ps,stone,'mossrock',5 if far else 10,sq=.74)
                if far:
                    if i<4:
                        box((u,6,end-4),(4.8,5,5),ivory,'plaster')
                        with at((u,8,end-4)):b.extr([(-3,0),(3,0),(0,3)],5.5,W,red)
                    continue
                for j in range(3):
                    with at((A(ps[j][:3])+ps[j+1][:3])/2,(0,degrees(atan2(ps[j+1][0]-ps[j][0],ps[j+1][2]-ps[j][2])),0)):
                        block((0,0,0),(5.3,5.4,np.linalg.norm(A(ps[j][:3])-ps[j+1][:3])))
                for j in (.35,.75):
                    p=A(ps[0][:3])*(1-j)+A(ps[-1][:3])*j
                    p[1]=1.8
                    rod(p,p+(.24*x/10,0,.86),3.54 if j<.5 else 3.12,'556b69','mossrock')
                if i<4:
                    k=.87+i%2*.18
                    house((u,4,end-3.8),x*1.7,['b5a386','918268','c1aa89','99836d'][i],[red,patina,'90412e',red][i],k)
                    with yaw(x*1.7,(u,0,end-3.8)):
                        box((0,3.68,0),(6.1,.73,6.58),wood,W,.12)
                        for a in (-1,1):
                            beam((a*2.48,.16,3),(a*2.48,4.47,3),.36,.38,wood,W)
                            beam((a*2.48,1.96,3.19),(a*1.24,3.53,3.19),.27,.34,oak,W)
                            for x1 in (1.15,2.49):
                                box((a*x1,4.41,3.18),(.21,1.46,.24),oak,W)
                                boss((a*x1,3.69,3.34),.21,brass)
                            beam((a*1.06,5.08,3.18),(a*2.79,5.08,3.18),.23,.21,wood,W)
                        for a in (-1,1):
                            # retaining crib on the exposed finger ends
                            for y in (.76,1.54,2.32,3.1):
                                box((a*1.48,y,3.26),(1.87,.73,.42),wood if y<2 else '826345',W)
                            beam((a*2.43,0,3.6),(a*.81,3.48,3.6),.33,.34,oak,W)
                            with b.detail():
                                for y in np.linspace(.4,3.15,8):
                                    box((a*.53,y,3.72),(1.09,.12,.16),oak,W)
                            beam((a*.52,.07,3.7),(a*.52,3.65,3.7),.17,.18,wood)
                        scatter((0,0,3.61),2.64,1.47,13,[stone,'5c5749','817464'])
                        for j in range(4):
                            fronds((j-1.5,3.69,3.24),5,1.61,'686b34',True)
                        for j in range(6):
                            b.rock((rng.uniform(-1.73,1.73),1,3.1),(1.13,1.48,1.35),'mossrock',rng.choice(['60604d',stone,'71685f']),1)
                    pole((u+1.4,4,end-1),1.6,lit,i==1)
            if not far:
                for i,x in enumerate((-10,0,10)):
                    house((x,0,[22,24,21][i]),(-18,6,15)[i],['82775d','a58d74','968369'][i],red if i==1 else patina,.92)
                    with yaw((-18,6,15)[i],(x,0,[22,24,21][i])):
                        for s in (-1,1):
                            box((1.55*s,.49,2.24),(1.62,.96,.33),'856b55','ashlar',.14)
                            box((1.44*s,2.34,2.42),(1.33,.16,.57),oak,W)
                            box((1.44*s,.82,2.42),(1.33,.19,.57),wood,W)
                            box((1.99*s,1.61,2.38),(.37,1.49,.21),dark,W)
                            fronds((1.68*s,.05,2.72),6,.85,'756e37')
                            beam((0,4.94,2.28),(s*1.02,2.86,2.28),.19,.21,wood)
                        box((0,2.62,2.46),(1.65,.22,.77),wood,W)
                        for y in (.21,1.78):box((0,y,2.47),(1.1,.16,.08),iron)
                        for k in range(4):
                            with at(((k-1.5)*.29,1,2.46)):
                                box((0,0,0),(.276,1.91,.08),wood if k%2 else dark,W)
                    pole((x-2.7,0,24),1.75,lit,i!=1)
                for j in range(3):
                    u=(-10,0,10)[j];v=(22,24,21)[j]
                    for s in (-1,1):
                        for k in range(3):
                            p=(u+s*(2+b.r.uniform(0,1.3)),.37,v+3+b.r.uniform(-.5,.87))
                            b.rock(p,(.86,.76,.62),'grass','528343',1)
                            for i in range(3):
                                b.rock(A(p)+[sin(i*3)*.5,.58,cos(i*4)*.44],(.24,.29,.21),F,lit if k%2 else ivory,1)
                    box((u,.08,v+2.61),(2,.16,1),stone,S,.06,col=True)
                for j in range(8):
                    p=(-9.5+2.7*j,7,-7+2*sin(j*26))
                    b.rock(p,(2.42,.94,2.5),'grass','68663f',1)
                for i in range(36):
                    x=b.r.uniform(-17,17);z=b.r.uniform(-7,18)
                    b.rock((x,.31,z),(1.85,1.54,1.52),'grass',b.r.choice(['65653d','90843e','626545']),1)
    with piece('silks',(-28,46,-10),'x',.77,.135):
        for i in range(3):
            if far:
                with at((-2-4*i,0,0),(0,0,-10)):box((0,-11+2*i,0),(3.46,22-4*i,.37),ruby,F)
            else:banner((-2-4*i,0,0),3.7,24-5*i,[ruby,red,'854633'][i],drift=-4)
    with piece('lantern',(15,101,-9),'z',.49,.112):
        rod((0,0,0),(0,-7,0),1,brass,n=5)
        spin((0,0,0),[(2,-34),(11,-26),(12,-14),(7,-10)],jade,P,6 if far else 10,.86)
        spin((0,0,0),[(14,-14),(8,-9),(2,-5)],patina,n=6 if far else 10)
        spin((0,0,0),[(.35,-41),(5,-35),(11.8,-26)],patina,n=6 if far else 10)
        if not far:
            for i in range(10):
                with yaw(36*i+18):
                    line([(0,-36,4),(0,-26,11.6),(0,-14,12.7),(0,-9,8),(0,-5,2)],.59,brass)
                    boss((0,-26,12),.87,patina)
                    rod((0,-14,13),(0,-18-i%2*3,13),.14,brass)
                    spin((0,-18-i%2*3,13),[(.7,-.88),(.45,-.15),(.18,.3)],brass,n=12)
            for y,r in [(-35,5),(-26,11.55),(-14,13.9),(-6,3.6)]:ring((0,y,0),r,1,1.25,brass,n=10)
            spin((0,-41,0),[(.16,-1.4),(1.64,0),(.7,1.6)],brass,n=24)
angles['titan']=(130,-12,(3,37,8,7,22))


def salt(p,size,solid=False):
    if far:
        rod(p,A(p)+[size*.31,size,0],size*.27,'b3b8ab','snow',.02,4,0)
        return
    with at(p):
        for j in range(6):
            with yaw(137*j):
                h=size*(1 if not j else b.r.uniform(.28,.8))
                crystal((0,-.18,size*.08),h,size*b.r.uniform(.105,.21),['a5aca4','c2c0a7','7c9492'][j%3],'f6efd0',(j*9+9,0,0),.045,solid and j<4)
@site
def saltglass():
    oxide='782e21';steel='344047'; ice='c5c6b3'
    crust=[ice,'a4aaa0','e0dbc3','929e9e']
    def brine(y,r,k):
        for _ in range(k):
            with yaw(rng.uniform(0,360)):
                p=A([0,y,r])
                h=rng.uniform(.45,2.42)
                scatter(p,1.3,.36,4,crust,'snow',.57)
                for x in (-.46,.12,.56):
                    tube([(*(p+[x,0,0]),.31),(*(p+[x,-h*.37,.14]),.19),(*(p+[x,-h*rng.uniform(.51,1),.17]),.018)],rng.choice(crust),'snow',5,cap=False)
    def plates(y,z,r,t,k):
        for i in range(k):
            with yaw(i*360/k+y*3):
                a=180/k
                stain=hexc(rng.choice([oxide,'883324','783525','98402b','783525','6b3930']))
                R=r+rng.uniform(.06,.3)
                rows=[[point(u*a,v,h) for u in (-1.01,-.91,0,.91,1.01)] for v,h in [(R-.52,y),(R+.18,y+.23),(R,y+.76),(t+.36,z-.14),(t-.39,z)]]
                weave(rows,np.repeat([stain*q for q in (.47,1.15,.92,.89,.47)],5,0),M,wrap=False)
                for u in (-.78,.72):
                    with yaw(u*a):
                        boss((0,y+.57,R+.17),.29,iron)
                        length=rng.uniform(.16,.6)
                        skin([[(-.31,y+.7,R+.09),(.28,y+.7,R+.09)],[(-.12,y+length,R+.18),(.16,y+length,R+.18)]],'a25832',M,both=True)
                # scale has come away in islands along the plate seam
                with yaw(-a*.85):
                    h=rng.uniform(.71,1.45)
                    skin([[(-.17,z-.22,t+.4),(.23,z-.25,t+.4)], [(-.28,z-h,t+.41+h*(r-t)/(z-y)),(.4,z-h,t+.41+h*(r-t)/(z-y))],[(0,z-2*h,t+.38+2*h*(r-t)/(z-y)),(.12,z-1.6*h,t+.38+1.6*h*(r-t)/(z-y))]],'482f21',M,both=True)
    with piece():
        with at((3,0,0),(0,0,11)):
            n=10 if far else 44
            spin((0,0,0),[(17,-12),(25,1),(26,9),(21,16),(18,21)],oxide,n=n)
            if not far:
                plates(1,5,25,25.61,22)
                plates(7,10,25.91,25.59,22)
                plates(10,16,25.56,21.1,22)
                plates(16,19,21,19.51,22)
                brine(5,26.94,39)
                brine(19.25,19.89,19)
                brine(64.42,13.39,19)
            ring((0,6,0),26,2.1,2.6,steel,n=n)
            spin((0,0,0),[(20,19),(20,22),(16,24)],steel,n=n)
            for i in range(6):
                with yaw(i*60+30):
                    ps=[(0,19,18),(0,55,14),(0,64,11),(0,69,5)]
                    if far:line(ps,1.58,steel,n=4)
                    else:
                        line(ps,1.64,steel,n=9)
                        line([(0,y,z+1.45) for x,y,z in ps],.37,brass)
                        for y in [25,31,56,60]:
                            z=18-(y-19)/9
                            rod((0,y-1,z),(0,y+.7,z),2.13,oxide,n=10)
                        for j in range(3):
                            y=25+j*14+3*sin(i*5)
                            salt((0,y,18-(y-19)/9),[9,3.2,6][j])
                        beam(ps[0],ps[1],3,3,steel,M,col=True)
            ring((0,29,0),17,1.8,2,oxide,n=n)
            ring((0,57,0),14,2.4,2.2,steel,n=n)
            spin((0,0,0),[(13,64),(14,66),(8,71),(3,73)],oxide,n=n)
            if not far:
                for j in range(18):
                    with yaw(j*20):
                        line([(0,64,13.2),(0,66,14.11),(0,71,8.09),(0,73,3)],.18,iron,n=6)
                        boss((0,65.57,13.94),.32,brass)
            ring((0,78,0),6.6,2.68,3.8,steel,n=9 if far else 24,vertical=True)
            rod((1.92,57.4,0),(0,69,0),2.4,brass,n=6)
            if not far:
                block((0,5,0),(34,29,34))
                for j in range(12):
                    with yaw(j*30):
                        block((0,4,20),(12.6,15,11))
                        block((0,15,16),(10,9,11))
                        disc((0,3,25.64),1.75,1.26,brass,n=12)
                        disc((0,3,26.31),1.34,.18,ink,n=12)
                        disc((0,3,26.45),1,.19,lit if j in (0,3,10) else pat,n=16,e=.85 if j in (0,3,10) else 0)
                        if j in (0,3,10):
                            for x in (-.61,0,.61):beam((x,2,26.58),(x,4,26.58),.135,.13,steel,M)
                            ring((0,3,26.51),1.12,.25,.27,iron,n=22,vertical=True)
                            for k in range(8):
                                with at((0,3,26.31),(0,0,45*k)):boss((0,1.46,0),.14,iron)
                        beam((0,15,22.4),(0,20,19),1,1.4,steel,M,.12)
                        boss((0,57,15.27),.73,brass)
                        beam((0,66,14),(0,72,4),1,1,brass,M)
                for y,r in [(5,27),(7,27),(20,20),(29,18),(57,15.25),(66,14)]:
                    ring((0,y,0),r,.33,.37,brass,n=24)
                for j in range(8):
                    with at((0,78,0),(0,0,45*j)):disc((0,6.6,0),.61,4.25,brass,n=8)
        # a rising arc of great salt prisms around the hull
        def step(t):return A(point(12+226*t,31-8*t*t,31*t))+[3-5*t,0,0]
        if far:
            skin([[step(t)+[0,u,0] for u in (-1,1)] for t in np.linspace(0,1,12)],ice,'snow',0,both=True)
        if not far:
            for i in range(112):
                p=step(i/112);q=step((i+1)/112);d=q-p
                with yaw(degrees(atan2(d[0],d[2])),(p+q)*.5):
                    for u in (-1.36,0,1.36):walk((u,.135,0))
                    size=(4.8,.93,np.linalg.norm(d)+.07)
                    block((0,-.33,0),size)
                    b.box((0,-.33,0),size,'snow',rng.choice(crust))
                    for s in (-1,1):
                        size=(.23,1.78,np.linalg.norm(d)+.09)
                        block((2.43*s,.38,0),size)
                        b.box((2.43*s,.38,0),size,M,steel)
                        with b.detail():box((2.43*s,1.23,0),(.26,.19,np.linalg.norm(d)+.09),iron,M)
                    if i%5==0:
                        crystal((0,-.52,0),3+i%7,2.24,rng.choice(crust),ice,(180,0,0),.02)
                        beam((0,-.6,0),(9,-6,0),1.55,1.5,steel,M)
            for i in range(19):
                with at((-17-i*.82,max(.72,6.6-.57*i),12+i*1.22),(70 if i%2==0 else 0,-31,0)):
                    ring((0,0,0),1.2,.46,.5,steel,n=9,vertical=True)
                    if i%4==0:boss((0,-.93,.23),.31,brass)
        p=step(1)
        with yaw(337,p):
            box((0,-.65,2.65),(5.3,1.3,5.32),ice,'snow',.2,0,True)
            box((5.62,-.65,2.65),(6,1.3,5.32),ice,'snow',.2,0,True)
            if not far:
                for t in np.linspace(0,8,23):walk((t,0,2.65))
                for x in (-2.45,8.37):
                    for z in (.32,5):pole((x,0,z),1.37,sky)
                for z in (.32,5):beam((2.65,1,z),(8.37,1,z),.22,.23,steel,M,col=True)
        for j in range(12):
            if j in (0,1,2,3,4,5):continue
            salt(A(point(j*30,26,-1))+[3,0,0],10+7*sin(7*j)**2,True)
        if not far:
            for j in range(18):
                salt(A(point(6+j*6,36,-.56))+[3,0,0],b.r.uniform(1,5),True)
            for a in range(-35,14,3):
                x,y,z=point(a,25.83)
                scatter((3+x,0,z),1.6,1.12,9,crust,'snow',1.2)
            for x in (6.6,13.3):pole((x,0,30),2.1,sky,True)
    with piece('bell',(-6.2,57,0),'x',.68,.093):
        bell(10.5,'d8933c',steel,honey,24,False)
    with piece('clapper',(-6.2,57,0),'x',1.36,.29):
        rod((0,0,0),(0,-19,0),.64,steel,n=5)
        spin((0,-19,0),[(1,-2.2),(2.35,0),(1,2)],brass,n=5 if far else 16)
        if not far:ring((0,-19,0),2.25,.28,.49,brass)
angles['saltglass']=(85,18,(6,38,5,7,25))


def ashlar(y,h,r,count,phase,palette,l='ashlar',deep=.6):
    # A course of wedge-cut blocks. Each has two chamfers and a recessed bed.
    for k in range(count):
        a=phase+360*k/count;d=360/count*.493
        z=r+rng.uniform(-.08,.11)
        u=min(.15,.12*h)
        def arc(t,v,shrink):
            return [point(a+q*d*shrink,t,v) for q in (-1,0,1)]
        rows=[arc(z-deep,y,1),arc(z-u,y,1),arc(z,y+u,.96),arc(z,y+h-u,.96),arc(z-u,y+h,1),arc(z-deep,y+h,1)]
        c=hexc(rng.choice(palette))
        weave(rows,np.repeat([c*f for f in (.6,.7,1,1,1.28,.7)],3,0),l,wrap=False)
        for i in (0,2):
            q=[row[i] for row in rows]
            b.tri([[q[0],q[j],q[j+1]] if i else [q[0],q[j+1],q[j]] for j in range(1,5)],None,None,l,c*.62)

@site
def crown():
    marble='b1a492';rose='81504a';blue='555758'
    colors=['7b7365','877969','b3a490','935d48','887b6e','915645','646262','b4a385','807365']
    with piece():
        for i,c in enumerate(colors):
            with yaw(20+i*40):
                with at((0,0,31)):
                    if far:
                        spin((0,0,0),[(6,-7),(4.4,10),(3.6,61),(6,69)],c,'ashlar',7)
                        continue
                    box((0,-1,0),(12,12,12),hexc(c)*.82,'ashlar',.43,col=True)
                    box((0,5,0),(12.7,1,12.7),marble,'ashlar',.17,col=True)
                    block((0,37,0),(6.7,65,6.7))
                    for a in range(0,360,90):
                        with yaw(a):
                            box((0,1,6),(12.3,1.4,.68),blue,'ashlar',.16)
                            for x in (-4.8,4.8):box((x,2.9,6.02),(1.1,3.7,.58),c,'ashlar')
                            scatter((0,0,6.5),6,.61,5,[blue,c,marble])
                            fronds((3.65,0,6.5),4,1.4)
                    turn([(6.2,5.4),(6.2,5.89),(5.8,6.2),(5.1,6.47),(4.35,9),(4.55,9.25),(4.5,9.88),(3.6,10.4)],c,'ashlar',24)
                    turn([(3.57,59),(4.15,60),(4.4,60.6),(4.37,61.2),(4,61.5),(5.3,65.73),(6.15,66.42),(6.14,67),(5.85,67.3),(6.28,68),(6.25,69),(3,69.3)],c,'ashlar',24)
                    for y,r in [(8.9,4.42),(66.8,6.16)]:
                        turn([(r-.3,y-.4),(r+.09,y-.2),(r+.13,y+.28),(r-.52,y+.48)],brass if i%2 else iron,n=24)
                    if i==0: # battered dolmens and lead cramps
                        for j,(y,h) in enumerate([(9,13),(22,18),(40,8),(48,13)]):
                            with yaw(3*j):
                                box((0,y+h*.5,0),(7.4,h-.08,7.35),hexc(c)*(.78+.16*j),'crag',.54)
                                for a in range(0,360,90):
                                    with yaw(a):box((1,y+.24,3.69),(.76,2,.33),iron)
                    elif i==1: # timber crib
                        box((0,35,0),(6.4,52,6.4),wood,W,.24)
                        for a in range(0,360,90):
                            with yaw(a):
                                for x in (-2.5,0,2.5):box((x,35,3.34),(1.1,52,1.23),oak,W)
                                for j in range(5):
                                    y=10+j*10
                                    box((0,y+1,3.95),(8.26,1.38,.54),iron)
                                    beam((-3,y+1,4),(3,y+11,4),.39,.54,oak)
                                    boss((2.53,y+1,4.19),.34)
                    elif i==2: # limestone flutes
                        turn([(3.69,9),(3.56,34),(3.13,61)],c,'marble',32)
                        for j in range(16):
                            with yaw(j*22.5):rod((0,9,3.77),(0,61,3.3),.62,marble,'marble',.43,10)
                        for y in (17,38,53):turn([(4.12,y),(4.18,y+.36),(3.2,y+.51)],blue,n=24)
                    elif i==3:
                        turn([(3.9,9),(3.8,61)],rose,'brick',24)
                        for j in range(10):ashlar(10+j*5,1.47,4.08,7,j*21,[c,'764d40','aa7459'],'brick')
                    elif i==4: # failed upper shaft in a permanent timber cradle
                        spin((0,0,0),[(4,9),(3.6,32),(2.7,36),(1,38)],c,'cliff',28)
                        with at((.67,48,0),(0,0,3.6)):spin((0,0,0),[(2,-8),(3.31,-6),(3.56,13)],c,'cliff',24)
                        for j in range(5):
                            with yaw(72*j):
                                beam((0,7,5.87),(0,57,3.57),1,1.42,oak)
                                beam((0,30,4.94),(0,42,2),.76,.86,wood)
                        for y,r in [(26,5.8),(29,5.6),(44,4.99),(50,4.76)]:turn([(r,y),(r,y+1.3)],iron,n=24)
                    elif i==5:
                        turn([(3.55,9),(3.2,61)],rose,'brick',24)
                        for a in range(0,360,60):
                            with yaw(a):
                                beam((0,7,4.6),(0,61,3.44),1.67,1.6,c,'brick',.16)
                                for y in (13,35,57):box((0,y,4.87-.021*(y-13)),(2.12,1.2,1.64),blue,'ashlar',.17)
                    elif i==6:
                        for j in range(9):
                            with yaw(j*8):
                                box((0,12+j*5.74,0),(7.3,5.68,7.3),hexc(c)*(.89+.26*sin(j)),'slate',.45)
                                box((0,14.74+j*5.74,0),(7.57,.47,7.57),iron,M,.12)
                    elif i==7:
                        for j in range(3):
                            with at((0,9+17*j,0)):
                                turn([(3.75,0),(4.14,2),(4.94,4),(5,5),(4.75,5.72),(3.88,7.2),(3.33,10),(3.22,13),(3.75,17)],c,'marble',28)
                                turn([(4.89,4),(5.1,4.2),(5.11,5),(4.81,5.5)],pat,n=28)
                    else:
                        turn([(3.59,9),(3.64,61)],blue,'castle',24)
                        y=9.6
                        while y<60:
                            h=min(61-y,rng.uniform(2,6))
                            ashlar(y,h-.06,3.98,5,y*11,[c,blue,'968a79'])
                            y+=h
        # oak rooted in the split seat
        trunk=[(0,-6,-2,5),(0,11,1,4.2),(-3,20,0,3.3),(-1,28,-2,2.52),(3,39,1,1.6)]
        tube(trunk if far else spline(trunk,3),'70513b','bark',6 if far else 28)
        if not far:
            for j in range(14):
                a=137*j
                tube([(*(A(p[:3])+point(a+2*p[1]+8*sin(j+p[1]),p[3]*.89)),r) for p,r in zip(spline(trunk,2),[.9,1.2,.89,.75,.73,.6,.39,.28,.11])],['654637','886049','735441'][j%3],'bark',7)
            for s in (-1,1):
                for k in range(8):
                    fronds((s*(5.74+k*.59),3.17,9.4-k*.53),6,1.13,'767736')
                    fronds((s*(5.74+k*.59),0,11+k*.67),5,1.2,'6e783e')
                for j in range(3):
                    with at((s*(7.3+j),3.18,7.6+j*.48)):
                        spin((0,0,0),[(.51,0),(.47,.24),(.26,.64),(.54,.88),(.56,1)],pat,n=12)
                        spin((0,1,0),[(.14,0),(.24,.33),(.02,.61+j*.21)],lit,P,7,.72)
        for j in range(13):
            a=j*137;y=26+j*1.85;r=17-j*.85
            p=A(point(a,r,y))
            if far:
                if j%2==0:
                    b.rock(p,(11,8,11),'grass','777537',1)
                    rod((-2,16+j,0),p,2,wood,'bark',.8,5)
                continue
            tube(spline([(-2,16+j,0,2.35),(*point(a,r*.47,y-7),1.68),(*point(a+9,r*.81,y-6),1.14),(*p,.46)],2),wood,'bark',12)
            for k in range(4):
                q=p+point(90*k+j*40,4.3,3*sin(k*4+j))
                tube([(*(p-[0,4,0]),.74),(*(q-[0,2,0]),.42),(*q,.12)],wood,'bark',6)
                for t in range(28):
                    u=norm(rng.normal(size=3));v=u*[5.2,3.5,5.2]
                    top=u[1]
                    hue=hexc(rng.choice(['a69748','848043','a0893c','677039']))*(.84+.38*top)
                    b.card(q+v*.74,u+[0,.27,0],norm(np.cross(u,[.2,1,0])),rng.uniform(4,7),rng.uniform(3,5),'broad',hue,nrm=u+[0,.65,0])
        if not far:
            box((0,-2.13,0),(23,10,20),marble,'marble',.21,col=True)
            box((0,2.98,0),(23.54,.4,20.1),brass,M,.08,col=True)
            route((0,0,16),0,10,3.18,6,ivory,'marble',solid=True)
            box((0,5.5,0),(14,4.62,11),ruby,F,.46,col=True)
            box((0,14,-5),(15,22,2.6),ruby,F,.49,col=True)
            for i in range(18):
                with yaw(i*20):
                    for j in range(4):
                        r=19+j*1.24
                        box((0,.025,r),(5.6,.072,1.18),['807669','716456','817665'][j%3],'pavers')
                    for s in [-1,1]:
                        with yaw(6*s):box((0,.08,20.8),(.19,.14,5.04),brass)
                    with at((0,.1,21),(0,45,0)):box((0,0,0),(1.16,.13,1.16),ivory,'marble')
                    if i%2:
                        for j in range(3):
                            p=(j*1.38-1.33,1.27,24.64)
                            b.rock(p,(1.52,1.71,1.35),'grass','96b038',1)
                            fronds(A(p)+[0,.35,1.02],5,1.1)
            for s in (-1,1):
                x=7*s
                box((x,15,-5),(1.8,25,3.2),brass,M,.26,col=True)
                box((x,7,0),(2.3,8,12),rose,'marble',.23,col=True)
                box((x,11,0),(2.74,1,13),brass,M,.31,col=True)
                disc((x,9,6),1.45,1.52,brass)
                boss((x,9,6.76),.93,pat)
                for j in range(3):
                    tube([(0,10,2,1.5),(s*(2+j),7,5,1.08),(s*(3+j*2),3,7+j,1),(s*(8+j),3,8,.15)],wood,'bark')
                for z in [11,16]:pole((s*5.98,0,z),2.4,lit,z==16)
                b.mark('warm',(s*6.59,5.5,7.9))
    with piece('diadem',(0,76,0),'y',.048):
        ring((0,0,0),32,8,4.5,iron,n=22 if far else 64)
        for i in range(18):
            with yaw(i*20):
                h=13 if i%2 else 8
                if far:
                    with at((0,0,35)):b.extr([(-5,1),(0,h),(5,1)],2,M,brass)
                    skin([[(-4,0,36),(4,0,36)],[(-4,-21,38),(4,-21,38)]],ruby,F,both=True)
                else:
                    beam((0,0,30),(0,0,42),1.68,1.53,brass,M,.16)
                    box((0,0,41.5),(9,.6,.67),brass,M,.14)
                    with at((0,0,34)):
                        b.extr([(-5.8,1),(-2.4,6),(0,h),(2.4,6),(5.8,1)],3,M,brass)
                        boss((0,4,1.53),1.85,pat)
                        for s in (-1,1):beam((5.41*s,1,1.52),(0,h,1.52),.51,.4,edge,M)
                        spin((0,h-.25,0),[(.7,0),(.65,.55),(.19,1.72)],edge,n=9)
                    banner((0,0,41.5),8,13+(i%2)*11+3*sin(i*17),ruby if i%3 else red,'ae885a')
        if not far:
            for y in (-2,1.64):ring((0,y,0),36,.67,.59,brass,n=64)
angles['crown']=(90,-4,(1,23,0,8,0))


@site
def dusk():
    pitch='38333b'; plum='593e43'; copper='9e6145'; pearl='f9d38b'; mist='89a699'
    moon=A([20,15,3])
    with piece():
        path=[(-17,-7,-6,10),(-17,10,-6,8),(-21,24,-6,6),(-22,35,-6,6),(-14,48,-6,5),(-9,56,-6,4),(-12,67,-6,3),(-14,74,-6,2.8)]
        tube(path if far else spline(path,4),pitch,'slate',7 if far else 36,sq=.84)
        if not far:
            for k in range(19):
                a=k*360/19
                pts=[A(p[:3])+point(a,p[3]*1.043) for p in spline(path,3)]
                line(pts,.29 if k%4 else .46,'665149' if k%3 else '745444',W,n=6)
            for i in range(13):
                with yaw(27.69*i,(-17,0,-6)):
                    scatter((0,0,10.7),2,1.44,11,['605750','766050','675548'])
                    fronds((0,0,10.3),6,1.57,'605939')
        for i in (1,3,5):
            x,y,z,r=path[i]
            with at((x,y,z),(0,0,[0,-6,0,9,0,-8][i])):
                if far:
                    spin((0,0,0),[(r*1.72,0),(r*1.32,2),(r*.68,9)],plum,'shingle',7)
                    spin((0,0,0),[(r*1.12,-5),(r*1.17,-1)],'ae673c',P,7,.39)
                else:
                    turn([(r*1.08,-5),(r*1.17,-.1),(r*1.74,.04),(r*1.7,.36),(r*1.34,2),(r*1.07,4),(r*.78,7),(r*.68,9)],plum,'shingle',32,colors=[ink,pitch,wood,copper,plum,plum,pitch,plum])
                    for y,q in ((1.93,1.36),(3.84,1.09),(6.74,.82)):
                        turn([(r*q-.51,y-.18),(r*q+.19,y),(r*q-.25,y+.74)],plum,'shingle',32,colors=[soot,'886458',plum])
                    for j in range(12):
                        with yaw(j*30):
                            line([(0,8,.73*r),(0,2,1.38*r),(0,.27,1.77*r)],.28,pitch)
                            box((0,-3,1.14*r),(.74,5,.87),pitch,W)
                            if j%3!=1:
                                with yaw(15):
                                    box((0,-3,r*1.16),(1.87,3.7,.41),wood,W)
                                    box((0,-3,r*1.16+.21),(1.44,3.22,.23),ink)
                                    for u in (-1,1):box((.31*u,-3,r*1.16+.34),(.48,2.8,.11),lit if j%4 else copper,P,e=.81 if j%4 else .12)
                                    box((0,-4.69,r*1.16+.29),(2.35,.32,1.1),oak,W)
                            beam((0,-6,r*.78),(0,0,r*1.43),.48,.58,pitch,W)
                    for v,q in [(0,1.72),(-1,1.27),(-5,1.21)]:ring((0,v,0),r*q,.64,.66,copper,n=12)
        # suspended line, moon net and trap floats
        fishing=[(24,89,-6),(20.8,75,-1),(19,54,2),(20,33,3)]
        line(fishing if far else spline(fishing,6),.55 if far else .21,oak,W,n=6)
        if far:
            for i in range(10):
                with yaw(i*36,moon):line([(-2,-14,5),(0,-9,13),(5,6,14.4),(4,13,9),(0,18,0)],.39,pitch,n=4)
            box((-14,.79,11),(23,1.3,7),wood,W)
            ring((20,21.5,3),14.56,.84,.81,wood,W,14)
        if not far:
            for a,d in zip(path,path[1:]):
                with at((A(a[:3])+d[:3])/2,(0,0,-degrees(atan2(d[0]-a[0],d[1]-a[1])))):
                    block((0,0,0),(1.65*a[3],np.linalg.norm(A(d[:3])-a[:3]),1.65*a[3]))
            for i in range(8):
                with yaw(i*45,path[0][:3]):
                    beam((0,2,15),(0,18,7.3),1.45,1.86,pitch,W,.18,col=True)
                    box((0,3,15),(2,8,2),plum,W,.23,col=True)
            for j in range(3):
                ring((20,33+j*6,3),.63,.29,1.19,copper,n=10)
            # two families of crossing ropes on the lower hemisphere
            for j in range(16):
                for sign in (-1,1):
                    ps=[]
                    for t in np.linspace(0,1,10):
                        a=j*22.5+sign*t*84;phi=-1.4+1.82*t
                        ps.append(moon+point(a,16*cos(phi),16*sin(phi)))
                    line(ps,.137,pitch,W,n=4)
                    if sign==1:
                        q=ps[-1]
                        rod(q,q+[0,1,0],.54,copper,n=6)
                        if j%4==0:oval(q+[0,1,0],(.37,.69,.37),lit,P,8,.64)
            ring((20,21.51,3),14.6,.59,.42,wood,W,32)
            for a in (0,90,180,270):line([moon+point(a,14.61,6.5),moon+point(a,10,14),(20,33,3)],.199,wood,W)
            for j in range(30):
                x,z=point(j*137,18+j%9)[::2];x+=20;z+=3
                if x<5 and z>7:continue
                scatter((x,0,z),1.12,1.15,5,['66584a','464442','887050'],'gravel',.45)
                fronds((x,0,z),6,1.47,'575937')
                for k in range(6):
                    with yaw(k*72+j,(x,0,z)):
                        h=b.r.uniform(2,7)
                        rod((0,-1,0),(0,h,1.22),.29,'565839','grass',.034,4)
                        if k%2:rod((0,h*.78,.93),(0,h,1.22),.29,'977043' if k==1 else copper,'grass',.22,5,0)
            # ribbed tower and belt of floats
            for i in range(8):
                a=45*i
                line([A(p[:3])+A(point(a,p[3]*1.06)) for p in path[1:]],.32,copper if i%2==0 else pitch,W)
            for j in range(9):
                with yaw(j*40,moon):
                    line([(0,6,14.56),(0,3,16.41),(0,-4,15.52)],.086,wood,W,4)
                    oval((0,-3.67,15.61),(.5,1.32,.5),copper,M,8)
            # boat landing
            box((-14,.79,11),(23,1.3,7),wood,W,.08,col=True)
            route((-14,0,18.5),0,5,1.44,4,oak)
            for x in [-25,-19,-9,-3]:
                for z in [8,14]:
                    rod((x,-6,z),(x,2.52,z),.46,pitch,W,n=7)
                    block((x,-2,z),(.84,9,.84))
                    if z==14:pole((x,2.47,z),1.5,lit,True)
            for x in [-24,-19,-9,-3]:
                box((x,.67,14.51),(.72,1.66,.57),wood,W,.1)
                boss((x,.84,14.8),.18,iron)
                scatter((x,0,15.1),1.7,.71,8,['595449','817462','634e41'],'gravel',.5)
                fronds((x,.12,15),4,.88,'5a573d')
                if x in (-19,-9):
                    spin((x,3.51,14.42),[(.33,-.05),(.46,.48),(.34,.82)],lit,P,12,.76)
            for k in range(12):
                x=-24+k*1.91
                box((x,1.43,11),(1.87,.13,7.22),oak if k%2 else 'c3895e',W,.033)
                for z in (8,14):spin((x,1.5,z),[(.11,-.12),(.11,.04)],brass,n=6)
            for x in (-24,-19,-9,-3):
                for z in (8,14):
                    for y in (1.66,1.89,2.11):ring((x,y,z),.49,.16,.18,oak,W,8)
            # Catch baskets at the end of the jetty, a seine drying over the rail
            for x0 in (-25,-9):
                for x in (x0,x0+6):
                    rod((x,1.43,14.19),(x,4.92,14.19),.19,wood,W,n=10)
                    for y in [2.63,4.31,4.58]:ring((x,y,14.19),.22,.09,.11,oak,W,8)
                pts=[(x0+6*t,4.53-.47*sin(pi*t),14.19) for t in np.linspace(0,1,13)]
                line(pts,.12,oak,W)
                with b.detail():
                    for i in range(15):
                        for s in (-1,1):
                            row=[]
                            for d in range(8):
                                t=(i+s*d*.5)/14
                                if 0<=t<=1:row.append((x0+6*t,4.53-.47*sin(pi*t)-d*.31,14.2+.18*sin(2*t+d*.58)))
                            if len(row)>1:line(row,.038,'be946b',W,4)
                for t in [.12,.26,.58,.72,.91]:
                    oval((x0+6*t,4.51-.47*sin(pi*t),14.25),(.18,.36,.19),copper,W,7)
            for j in range(4):
                with yaw(25*j,(-23+j%2*2.66,1.51,9+j//2*2.73)):
                    for y in (.2,1,1.9):ring((0,y,0),1.14,.17,.17,copper,n=9)
                    for i in range(9):
                        with yaw(i*40):box((0,1,1.1),(.17,2,.17),oak,W)
                    block((0,1,0),(1.95,2,1.95))
                    oval((0,1,0),(.49,.74,.49),mist,P,7,.68)
            for j in range(5):
                with yaw(67*j,(-5-j*.83,1.43,9+j*.56)):
                    spin((0,0,0),[(.9,0),(1,1),(.8,2)],oak,W,9)
                    for y in (.3,1.7):ring((0,y,0),.94,.13,.24,pitch,n=9)
                    block((0,1,0),(1.66,2,1.66))
    with piece('moon',(20,15,-32),'x',.53,.021):
        with at((0,0,35)):
            oval((0,0,0),(14.93,14.93,14.93),pearl,F,10 if far else 48,.88,True)
            if not far:
                with b.detail():
                    for i in range(16):
                        with yaw(i*22.5):
                            line([(0,14.95*sin(a),14.95*cos(a)) for a in np.linspace(-1.55,1.55,20)],.071,'ac763e',F,4,.12)
                spin((0,15,0),[(3,-.48),(3,.4),(1.6,.93)],copper)
                ring((0,16,0),1.17,.43,.47,pitch,n=12,vertical=True)
    with piece('boat',(-14,73,-6),'z',.38,.049):
        hull=[(-21,11,0,.66,.44),(-16,5,0,3.4,2.88),(-9,3,0,5.39,3.45),(8,3,0,5.47,3.58),(16,6,0,3.7,3.25),(22,12,0,.6,.49)]
        tube(hull if far else spline(hull,4),wood,W,6 if far else 26,sq=.67)
        boom=[(5,5,0),(14,15,0),(25,20,0),(34,19,0),(38,15,0)]
        line(boom if far else spline(boom,5),.48,oak,W,n=6)
        rod((-5,3,0),(-5,22,0),.55,pitch,W,n=5)
        if not far:
            for s in (-1,1):
                for y,c in [(0,copper),(2.4,brass),(-1.3,pitch)]:
                    line([(x,h+y,s*(w+.09)) for x,h,z,w,r in spline(hull,3)],.42,c,W)
                for j in range(7):
                    x=-12+j*4
                    disc((x,3+.011*x*x,s*(5.63-.009*x*x)),1.02,.6,pitch,n=9)
                    disc((x,3+.011*x*x,s*(5.63-.009*x*x+.34)),.68,.19,lit,n=9,e=.9)
                line([(-18,8,0),(-5,20,0),(18,8,0)],.086,ivory,W,n=4)
                for j in range(5):
                    beam((-8+j*4,6,4*s),(-15+j*4,-3,10*s),.33,.32,oak,W)
                    beam((-13+j*4,-.4,8.26*s),(-16+j*4,-4,10.6*s),1.06,.38,copper,W)
            ring((38,15,0),2.19,.49,.55,copper,n=16,vertical=True)
            for i in range(8):
                with at((38,15,0),(0,0,i*45)):boss((0,2.15,.22),.23,edge)
            house((-8,6,0),0,ivory,plum,1.15)
            with at((-4.5,18.8,0)):
                rows=[[(f*t,(-10+2*t)*v-.67*sin(t*pi),2.89*sin(t*pi)*sin(.42+2.4*v)) for t in np.linspace(0,1,17)] for v in np.linspace(0,1,12) for f in [8+2*sin(v*2)]]
                weave(rows,'99432f',F,both=True,wrap=False)
                for row in rows[::3]+[rows[-1]]:line(row,.11,oak,W,4)
                for j in [0,-1]:line([row[j] for row in rows],.23,wood,W)
            with at((-5,22,0),(0,0,-80)):banner((0,0,0),4,16,red)
        else:
            box((-11,21,0),(13,3,.5),red,F)
            box((-.5,14,0),(9,9,.7),'99432f',F)
            box((-8,7,0),(6,6,6),ivory,'plaster')
angles['dusk']=(95,9,(-13,26,-6,8,9))


def shard(p,d,h,r,c,tip):
    # Five unequal faces and a termination, open where buried in the rind.
    x,z,u=frame(d)
    w=np.arange(5)*tau/5+rng.uniform(0,pi)
    v=(np.outer(np.cos(w),x)+np.outer(np.sin(w),z))*r
    a=p+v*.91-u*.25*h
    m=p+v+np.outer(rng.uniform(.53,.82,5),u)*h
    top=p+h*u+.27*r*x
    faces=[];C=[]
    for i in range(5):
        faces.extend([[a[i-1],a[i],m[i]],[a[i-1],m[i],m[i-1]],[m[i-1],m[i],top]])
        C.extend([[ink,ink,c],[ink,c,c],[c,c,tip]])
    b.tri(faces,None,None,P,[[hexc(q) for q in t] for t in C],emit=.11)

def cog(p,r,w,n,c,light,spokes=False):
    with at(p,(90,0,0)):
        ring((0,0,0),r,w,w,pat,n=12 if far else n*2)
        if far:return
        for t in (-1,1):turn([(r+.15,t*w*.47),(r+.13,t*w*.58),(r-.09,t*w*.58)],brass,n=n*2)
        for j in range(n):
            with yaw(j*360/n):
                box((0,0,r+w*.72),(r*2.9/n,w*.82,w*.91),c,M,.16)
                if spokes and j%3==0:box((0,0,r*.48),(w*.54,w*.61,r),c,M,.08)
                if j%2==0:
                    box((0,0,r),(w*.37,w*1.22,w*.37),ink)
                    rod((0,w*.55,r),(0,w*.71,r),w*.19,edge,n=9)
                if not spokes:
                    beam((-.87,w*.49,r-.64),(1.14,w*.49,r+.71),.36,.46,brass,M)
        if spokes:rod((0,-w,0),(0,w,0),w,c,n=12)

@site
def glimmer():
    am='676293'; lilac='9586a8'; ice='abd3d9'; pink='c35742'; shale='262630'
    hues=[am,'786896','49737f','647397','564878']
    with piece():
        for s in (-1,1):
            with at((s*14,37,0),(0,s*26,-s*7),(s,1,1)):
                # latitude on broken edge, longitude around each cup
                N=10 if far else 32
                def shell(t,a,inside=False):
                    r=sin(t)*(1+.18*cos(t))
                    f=.82 if inside else 1
                    x=26*r*cos(a)*f
                    y=-43*cos(t)*f
                    z=25*r*sin(a)*f
                    jag=sin(t*23+sin(7*a))*cos(a*17+t*6)
                    return A([x,y,z])*(1+(.018 if inside else .049)*jag)+[.83*sin(t*16)*sin(a)**6,0,0]
                if far:
                    skin([[shell(t,a) for a in np.linspace(-pi/2,pi/2,6)] for t in np.linspace(.01,pi-.01,8)],shale,'basalt',both=True)
                    for edge_sign in (-1,1):
                        ts=np.linspace(0,pi,13)
                        skin([[shell(t,edge_sign*pi/2,inner) for inner in (False,True)] for t in ts],am,'ore',.13,both=True)
                        for t in ts[2:-2]:
                            rod(shell(t,edge_sign*pi/2),shell(t,edge_sign*pi/2)+[-3,3,0],1.8,lilac,P,.07,4,.14)
                    continue
                for inside in (True,False):
                    m=22
                    rows=[[shell(t,a,inside) for a in np.linspace(-pi/2,pi/2,N+1)] for t in np.linspace(.001,pi-.001,m+1)]
                    colors=[hexc(rng.choice(['353747','3d4554','494563'] if inside else [shale,'35333c','1f232b'])) for row in rows for _ in row]
                    weave(rows,colors,'ore' if inside else 'basalt',wrap=False,flip=not inside,flat=True)
                for side in (-1,1):
                    ts=np.linspace(.001,pi-.001,23)
                    def lip(t,k):
                        return shell(t,side*pi/2)*(1-k)+shell(t,side*pi/2,True)*k
                    for j,c in enumerate([shale,'585261',am,'526c75']):
                        a=[0,.31,.41,.76,1]
                        skin([[lip(t,k) for k in a[j:j+2]] for t in ts],c,'ore',.09 if j==2 else 0,both=True)
                    for i,t in enumerate(np.linspace(.25,2.88,19)):
                        h=b.r.uniform(3,10);w=b.r.uniform(1.14,2.41)
                        shard(lip(t,.57),[-.27,-cos(t),side*.45],h*.73,w*.89,hues[i%5],ice)
                # Preserve the old seeded rock and mushroom layout.
                for i in range(490):
                    t=rng.uniform(.34,2.97);a=rng.uniform(-1.56,1.56)
                    if i<265:a=rng.choice([-1,1])*rng.uniform(1.31,1.57)
                    p=shell(t,a,True)
                    h=rng.uniform(.9,4.5)*(.77 if i%5 else 1.32)
                    u=norm([-cos(a)-.37,-.84*cos(t),-sin(a)*.71]+rng.normal(0,.28,3))
                    world=(b.M@np.r_[p+h*u,1])[:3]
                    if abs(world[2]-16)<5 and np.linalg.norm(world[:2]-[0,41])<22:
                        p=shell(t,-1.41,True)
                        u=norm([-.49,-cos(t),.25])
                    shard(p,u,h,h*rng.uniform(.13,.34),rng.choice(hues),ice)
                for i in range(31):
                    t=b.r.uniform(.3,2.84);a=b.r.uniform(-1.46,1.46)
                    p=shell(t,a)
                    b.rock(p,(b.r.uniform(2.1,5.2),4.2,3.18),'obsidian',b.r.choice([shale,'353940','28232e']),1)
                for i in range(7):
                    y=-36+i*11;r=sin(math.acos(-y/43))*(1-.18*y/43)
                    for j in range(5):
                        a=-72+j*36
                        with yaw(90-a):
                            block((0,y,23*r),(14*r,11,5*r+1))
        # running gear and the cut jewel
        for y in [10,68]:
            rod((-23,y,-8),(23,y,-8),1.74,brass,n=6)
            if far:
                for s in (-1,1):ring((13*s,y,7),5,1.46,1.55,pat,n=7,vertical=True)
            if not far:
                for j in range(19):
                    x=(j-9)*1.5
                    rod((x,y,-8),(x+.5,y,-8),2.14,pat,n=10)
                for s in (-1,1):
                    rod((13*s,y,-8),(13*s,y,8),1.47,brass,n=10)
                    cog((13*s,y,7),5,1.36,12,brass,ice,True)
                    if y==68:beam((13*s,y,-8),(0,68,1),.95,1.24,brass,M)
        rod((0,68,1),(0,55.87,1),.36,brass,n=5)
        if not far:
            for s in (-1,1):
                for y in (23.5,58.5):
                    rod((s*13.1,y,3),(s*13.1,y,18),.79,brass,n=6)
                    disc((s*13.1,y,16),2.37,3.5,brass,n=8)
                    disc((s*13.1,y,18),1.37,.64,pat,n=12)
            # crystal terraces
            for i in range(5):
                r=17+i%2*2
                for s in (-1,1):
                    y=8+10*i
                    with yaw(s*(64+i*11),(0,y,-1)):
                        spin((0,0,r),[(2,-5),(7,-1),(7.39,.1)],'393643','obsidian',10)
                        ring((0,0,r),7.28,.58,.65,brass,n=10)
                        with at((0,0,r)):turn([(6.77,-1.41),(6.89,-.95)],pat,n=24)
                        block((0,-1,r),(11,2,11))
                        for j in range(5):
                            x,z=point(j*137,3.76)[::2]
                            h=3.2+b.r.uniform(0,5)
                            if z<0:shard(A([x,0,r+z]),[.3,1,-.6],h*.59,.69,hues[j],ice)
            for s in (-1,1):
                for j in range(7):
                    x=s*(9+j*2.1);z=12+6*sin(8*j)
                    scatter((x,0,z),2,2,12,[shale,am,'414254'],'basalt',1.36)
                    for k in range(9):
                        shard(A([x+rng.uniform(-1.74,1.74),.05,z+rng.uniform(-1.1,1.1)]),[s*.36,1,rng.uniform(-.54,.59)],rng.uniform(.61,2.31),rng.uniform(.15,.63),rng.choice(hues),ice)
            # portico beneath the heart
            box((0,-2,0),(21,9,19),shale,'obsidian',.42,col=True)
            route((0,0,14.5),0,9,2.5,5,'857e84','marble',brass,True,ice,True)
            for s in (-1,1):
                for j in range(9):
                    x=s*(9+j*1.6);z=12+6*sin(8*j)
                    h=2.5+j*.58
                    crystal((x,-.7,z),h,1.2+.07*j,am,ice,(14,j*67,-19*s),.16,True)
                for j in range(12):
                    x=s*b.r.uniform(6,22);z=b.r.uniform(14,23)
                    k=b.r.uniform(.49,1.8)
                    with at((x,0,z),k=k):
                        rod((0,-.6,0),(0,1.37,0),.33,lilac,P,.23,6,.29)
                        spin((0,1.3,0),[(1,-.12),(1.12,0),(.75,.66),(.27,.88)],lilac if j%2 else am,P,10,.23)
                        block((0,.77,0),(.8,1.73,.8))
                for j in range(3):
                    with at((s*(6.7+j*1.21),0,14.5+j*.5)):
                        spin((0,0,0),[(.6,-.1),(.63,.56),(.34,.83)],pat,n=14)
                        for k in range(11):
                            h=rng.uniform(.43,2.12)
                            shard(A([0,.69,0]),A(point(k*137,.42,1)),h,.2,rng.choice(hues),ice)
                        ring((0,.6,0),.58,.13,.15,brass,n=12)
                for z in (11,16):pole((s*5.4,0,z),2,ice,True)
    with piece('heart',(0,41,1),'y',-.23):
        turn([(.02,-15),(9,1),(8,7),(3,11),(.02,15)],pink,P,6 if far else 9,.67,['ffbe79',pink,'883234','be4737','ffae69'],True)
        if not far:
            for i in range(9):
                with yaw(40*i):
                    line([(0,-14,.77),(0,1,9.11),(0,7,8.1),(0,11,3),(0,15,.66)],.24,brass,M,5,0)
                    boss((0,1,9.1),.68,pat)
                    crystal((0,-5,8),9,1.39,'ae4634','ffb766',(16,0,0),.85)
            for y,r in [(12,2.67),(14,1.12)]:ring((0,y,0),r,.8,.74,brass,n=16)
            spin((0,14,0),[(1.23,-.2),(1.1,.36),(.49,1.47)],pat,n=16)
    with piece('gear',(0,41,16),'z',.087):
        cog((0,0,0),16,2.67,24,brass,honey)
angles['glimmer']=(80,6,(4,24,-2,12,6))


@site
def wraith():
    bone='b4ac9f';slate='333744';veil='625e69';void='0c0c13';violet='a68b71';ghost='83d1bb'
    with piece():
        for j,(x,z) in enumerate([(0,40)]+[(s*21,d) for d in (18,-6,-30) for s in (-1,1)]):
            y=50+(1 if j==0 else 0)
            s=1 if x>=0 else -1
            with yaw((s*2 if j else 0),(x,0,z)):
                if far:
                    spin((0,0,0),[(12,-6),(8,36),(11,46),(7,50)],slate,F,8)
                    v=[[(w*sin(a)*(1-.26*cos(a)),55+h*cos(a)+2*max(0,cos(a))**6,z+cos(a)) for a in np.arange(8)*tau/8] for w,h,z in [(.1,.1,-9),(9,11,-2),(7,10,9),(5.7,9,9.1),(.1,.1,4)]]
                    weave(v,np.repeat([hexc(c) for c in [veil,bone,bone,void,void]],8,0),flip=True)
                    for a in (-1,1):
                        tube([(a*7,46,0,4),(a*10,35,3,4),(a*9,37,9 if j else 19,3)],veil,F,4)
                    continue
                # Godets fall from the shoulders, pulling sideways towards the train.
                n=49;rows=[];dyes=[]
                tear=rng.uniform(0,1,n+1)**4*2.45
                for y,r,spread in [(-.48,12.1,30),(1,12,30),(2.5,11.8,29),(10,11,26),(17,10.5,24),(23,9.6,21),(30,8.6,17),(36,8,13),(41,9,8),(45,10,4),(49,7,2)]:
                    row=[];col=[]
                    for i in range(n+1):
                        t=i/n
                        a=rad(spread+(360-2*spread)*t)
                        f=sin(71*t+.17*y+j+.69*sin(5*a+y*.24))+.55*cos(107*t+.08*y-j)
                        lift=tear[i]*max(0,1-y*.21)
                        drape=max(0,1-y/28)
                        R=r+f*(.6+drape*.27)+max(0,1-y*.6)*(.6+sin(a*5+j)*.64)
                        row.append((s*drape+R*sin(a),y+lift,R*cos(a)-2.5*drape))
                        c_=hexc('857769' if i in (0,n) else veil if i in (1,n-1) else slate)*(1.04+.48*f+.31*drape)
                        m_=np.clip((3.4+1.5*sin(i*.9+j)+1.1*sin(i*.37)-y)/3.2,0,1)*(.45+.55*max(0,-f+.4)/1.6) # damp and moss, up out of the grass
                        col.append(c_*(1-m_*.8)+hexc('4f5f3c')*m_*.8)
                    rows.append(row);dyes.append(col)
                weave(rows,dyes,wrap=False,both=True)
                for k in (0,-1):line([r[k] for r in rows],.25,bone,F,5)
                # the border: two cords, and a row of small flames worked in between, one for everybody they have walked behind
                G_=A(rows,float);hy=[-.48,1,2.5,10,17,23,30,36,41,45,49]
                def on(u,y,o=.1):
                    k=int(np.clip(np.searchsorted(hy,y)-1,0,9));f=(y-hy[k])/(hy[k+1]-hy[k]);i=int(min(u*n,n-1e-6));w=u*n-i;q=lambda i_,w_:(G_[k][i_]*(1-f)+G_[k+1][i_]*f)*(1-w_)+(G_[k][i_+1]*(1-f)+G_[k+1][i_+1]*f)*w_
                    p=q(i,w);d=q(i,min(1,w+.05))-q(i,max(0,w-.05));nn_=norm(np.cross(d,[0,1.,0]));c_=A([0,p[1],-2.5]);nn_=nn_ if nn_@(p-c_)>0 else -nn_
                    return p+nn_*o
                for y_,w_ in ((3.9,.13),(7.3,.10),(7.75,.07)):line([on(u,y_,.19) for u in np.linspace(.004,.996,2*n-9)],w_,'b79a62',M,4)
                with b.detail():
                    for i in range(60):
                        u=(i+.5)/60;big=i%3==0;o=1/60*(.30 if big else .17);lo,hi=(4.35,6.95) if big else (4.6,5.7)
                        for a_,b_,c_ in ((o,1.,'c8a768'),(o*.45,.62,'efe0b4')):
                            H_=(hi-lo)*b_;L_=[on(u,lo,.12),on(u+a_,lo+H_*.34,.12),on(u+a_*.35,lo+H_*.7,.12),on(u,lo+H_,.12)];R_=[L_[0],on(u-a_,lo+H_*.34,.12),on(u-a_*.35,lo+H_*.7,.12),L_[3]];e_=.02 if a_==o else .05
                            out=on(u,lo,1.)-on(u,lo,0.);skin([[p+out*e_ for p in L_],[p+out*e_ for p in R_]],c_,F,both=True)
                    for q_ in range(5): # where it has been mended
                        u=.12+.17*q_+.03*sin(q_*7+j);y0_=10.5+4.5*abs(sin(q_*3.1+j));w=.016+.006*(q_%2);h=2.2+1.2*abs(sin(q_+j))
                        skin([[on(u-w+2*w*a_,y0_+h*b_+.3*sin(a_*3+q_),.10) for a_ in np.linspace(0,1,7)] for b_ in np.linspace(0,1,4)],['6c5f6b','4a5060','7b6a58'][q_%3],F,both=True)
                        for k_ in range(9):
                            a_=k_/8;line([on(u-w*1.12+2.24*w*a_,y0_-.22,.16),on(u-w*1.12+2.24*w*a_+.0012,y0_+.28,.16)],.045,bone,F,4);line([on(u-w*1.12+2.24*w*a_,y0_+h-.25,.16),on(u-w*1.12+2.24*w*a_-.0012,y0_+h+.25,.16)],.045,bone,F,4)
                with b.detail():
                    for i in range(n):
                        a=A(rows[0][i]);d=A(rows[0][i+1])
                        if max(a[1],d[1])<.15:continue
                        v=(a+d)*.5+[.2,-rng.uniform(.5,2.6),.15]
                        skin([[a,.58*a+.42*d],[v,v+[.08,0,0]]],veil,F,both=True)
                for a in (-1,1):
                    scatter((a*9,0,6),2.6,3,9,['706c68','494453','a49988'],'ash')
                for i in range(13):
                    a=40+i*280/12
                    with yaw(a,(1*s,0,-2.5)):block((0,6,11.25),(4.38,26,2.34))
                # Cowl rolls back under the brim. The throat is a deep closed well.
                with at((0,55,1),(10+j%3*2,(j%3-1)*7 if j else 0,3*sin(j*6.8))):
                    def loop(w,h,z,dy):
                        return [(w*sin(t)*(1-.24*cos(t)+.044*sin(t*7+z*.45)),dy+h*cos(t)+1.48*max(0,cos(t))**12,z-1.7*cos(t)+.2*sin(6*t)) for t in np.arange(36)*tau/36]
                    sh=[loop(*r) for r in [(.03,.1,-10,4),(4,6,-9,4),(7.4,10,-6,3),(8.9,11,-1,2),(8.7,11,3,2),(8.2,10.6,5,1.7),(8,10.7,6,1.7),(7.5,10,8,1.5),(6.6,9.7,9.6,1),(6.3,9.5,9.8,1),(5.9,9.1,9.4,1),(5.7,8.8,8.6,1),(5.2,8.4,7,1),(4.6,7.4,4,1),(.01,.01,-3,1)]]
                    weave(sh,np.repeat([hexc(c) for c in [veil,veil,'938c85',bone,'91897d',veil,bone,'99907f',bone,'c9bfad','524b45',void,void,void,void]],36,0),flip=True)
                # Layered shoulder mantle, with the fastening pulling down the front.
                rows=[]
                for r,y in [(11.2,40),(11.4,40.5),(11.6,42),(11.4,44),(11,46),(9.6,48),(6,50)]:
                    rows.append([point(i*9,r+.48*sin(i*1.4+j+y*.32),y+min(1,(50-y)/9)*(2.7*sin(rad(i*9))**2+sin(i*.83+j))) for i in range(40)])
                weave(rows,np.repeat([hexc(c) for c in [bone,'877967',slate,veil,'827c7b',veil,slate]],40,0))
                boss((0,44,11.3),1.51,brass)
                for a in (-1,1):
                    inward=j and a==-s
                    h=8 if j else 17
                    if inward:
                        seq=[(7*a,46,0,4.2),(9*a,39,4,3.7),(11*a,42,5,3.1),(11*a,47,4,3.6)]
                    else:seq=[(7*a,47,0,4.3),(10*a,36,2,3.7),(10.6*a,34,h-1,3.7),(10*a,36,h+1,3.6)]
                    tube(spline(seq,2),veil,F,24)
                    p=A(seq[-1][:3]);q=norm(p-A(seq[-2][:3]))
                    rod(p-q*1.2,p,seq[-1][3]+.14,slate,F,n=24)
                    rod(p-.43*q,p+.08*q,seq[-1][3]+.21,'938a79',F,n=24)
                    rod(p,p+.14*q,seq[-1][3]-.25,void,F,n=24)
                    # Linen palms and individually curled fingers over the rail
                    u=A([0,1,0]) if inward else q
                    d=A([a,0,0]);v=norm(np.cross(d,u))
                    tube([(*p,1.3),(*(p+1.3*u),1.6),(*(p+2.1*u),1.33)],bone,F,9)
                    for t in (.62,1.14):
                        rod(p+t*u,p+(t+.36)*u+d*.14,1.54 if t<1 else 1.65,'868077',F,n=10)
                    for k in range(4):
                        off=(k-1.5)*.71
                        start=p+1.38*u+v*off
                        seq=[(*start,.43),(*(start+u*1.05+d*.53),.38),(*(start+u*(1.24-.12*abs(off))+d*1.7),.32),(*(start+u*.83+d*2.21),.18)]
                        tube(seq,bone,F,6)
                        rod(start+u*.81+d*.39,start+u*1.1+d*.62,.432,veil,F,n=6)
                    if j:
                        line([(0,44,11.6),(a*3,39,11.3),(a*6,37,10.7),(a*9,38,9)],.13,brass,M,5)
                if j==0:
                    switch(0,-1,0,3.6,4,6.6,4,veil,'slate',bone,ghost)
                    box((-2.25,15.62,-6.37),(8.9,.76,3.55),slate,'slate',.14,col=True)
                    for a in (-1,1):
                        for z in (-4.54,2.55):
                            box((a*6.62,6.4,z),(.46,19,.46),veil,'slate',.045,col=True)
                            for k in range(1,5):
                                y=4*k
                                beam((a*6.62,y-2.63,z),(a*3.37,y-.31,z),.29,.36,veil,M)
                    for a in (-1,1):
                        # A funeral bell on a knee-high stone, below a rack of long tapers
                        with at((a*4.34,0,8.55)):
                            box((0,.38,0),(1.1,.85,1.07),veil,'slate',.13)
                            spin((0,.8,0),[(.5,0),(.32,.28),(.24,.65),(.06,.73)],brass,n=16)
                        for k in range(7):
                            with at((a*rng.uniform(4.4,6.7),0,rng.uniform(9.5,11.2))):
                                h=rng.uniform(.34,1.42)
                                spin((0,0,0),[(.17,-.12),(.15,h)],ivory,F,7)
                                with b.detail():spin((0,h,0),[(.04,0),(.066,.08),(.01,.25)],lit,P,5,.96)
                    for j in range(5):
                        with at((-.2-j*.93,16,-7)):
                            spin((0,0,0),[(.35,0),(.26,1.56+j*.47)],bone,n=6)
                            spin((0,1.56+j*.47,0),[(.11,0),(.16,.19),(.01,.53)],lit,P,6,.8)
                    for a in (-1,1):
                        pole((a*5,0,9),2,ghost,True)
                        pole((a*4,0,-5),2,violet,True)
                        for k in range(5):
                            with at((a*(6.6+.72*k),0,11-k*.53)):
                                h=1+sin(k*5)**2
                                spin((0,0,0),[(.48,-.44),(.38,h)],bone,n=7)
                                spin((0,h,0),[(.09,0),(.14,.23),(.01,.62)],lit,P,6,.85)
                else:
                    for k in range(5):
                        t=point(137*k,5,.5)
                        spin(t,[(.58,-1),(.39,2)],bone,n=6)
                        boss(A(t)+[0,1,.36],.26)
        for s in (-1,1):
            box((s*9.1,51.47,-6),(2.35,3.9,69),slate,M,.35)
        rod((-10.6,38,60),(10.6,38,60),.63,brass,n=12 if not far else 5)
    with piece('hearse',(0,54,-6),'z',.44,.032):
        box((0,1,0),(21,2.5,64),veil,M,.51)
        box((0,16,0),(21,2,64),slate,M,.54)
        if far:
            box((0,8,0),(19,13,60),ink,'glassdark')
        if not far:
            for s in (-1,1):
                for y in [2,15]:
                    box((s*10.1,y,0),(.53,.67,64),bone)
                    box((0,y,s*31.7),(20,.67,.53),bone)
                for z in range(-30,31,6):
                    box((s*9.5,8.5,z),(.64,13,.61),bone,M,.1)
                    if z!=30:
                        box((s*9.4,8.5,z+3),(.24,12.9,5.95),'1b222c','glassdark')
                        for a in (-1,1):
                            beam((s*9.73,10,z+3+a*3),(s*9.73,14.7,z+3),.34,.41,pat,M)
                box((0,8.55,s*30),(19,13,.3),ink,'glassdark')
                for x in [-9,-5,5,9]:
                    box((x,8.5,s*30),(.74,13,.74),pat,M,.12)
                with yaw(90-s*90,(0,7,30.2*s)):
                    ring((0,0,.3),3,.55,.58,brass,n=28,vertical=True)
                    disc((0,0,.21),2.58,.36,ghost,n=24,e=.38)
                    for x in (-1.6,0,1.6):box((x,0,.54),(.26,5.3,.35),iron)
            for y in (0,17):box((0,y,0),(18,.47,60),bone,M,.08)
            for s in (-1,1):
                beam((s*9,17,-30),(s*9,17,30),.6,.38,pat,M)
                for z in (-30,30):
                    spin((s*9,17,z),[(.94,0),(.66,1.7),(.07,3.2)],bone,n=8)
                    boss((s*9,19,-.1+z),.55)
    with piece('lantern',(0,38,60),'z',.73,.13):
        rod((0,0,0),(0,-6,0),.32,bone,n=4)
        spin((0,0,0),[(1,-18),(5,-13),(4,-7),(1,-5)],ghost,P,6 if far else 10,.86)
        if not far:
            for i in range(10):
                with yaw(36*i):
                    line([(0,-19,0),(0,-13,5.45),(0,-7,4.55),(0,-4,0)],.32,slate)
            for y,r in [(-14,5.22),(-7,4.86)]:ring((0,y,0),r,.81,.72,bone,n=10)
angles['wraith']=(73,26,(-6,64,0,13,42))


def lantern(q,k,j):
    # Vary profile and the number of facets, retain a dark cap between rows.
    with at(q,(0,0,(j%5-2)*3),k):
        n=[4,5,4,6,4][j%5]
        c=[lit,'e58646','ffc773','c67441','db9454','f1ab65','bd6740'][j%7]
        alive=j%5 in (0,2) or k<.9
        r=[.85,.97,1,.82,1][j%5]
        prof=[[(.61,-1),(1,1)],[(.86,-1),(.86,1)],[(.2,-1.35),(1,.34),(.74,.82)],[(.4,-1.03),(.92,-.52),(.92,.54),(.41,1.12)],[(1,-1),(.7,1)]][j%5]
        spin((0,0,0),prof,c if alive else ['534433','42514d','6b4b36'][j%3],P if alive else M,n,.63+.08*(j%3) if alive else 0,False)
        for y,d in [(-1,-1),(1,1)]:
            a=prof[0 if y<0 else -1]
            rr=a[0]+.26
            spin((0,0,0),[(rr,a[1]-.08*d),(.17,a[1]+d*(.48 if y>0 else .27))][::d],ink if j%3 else wood,n=n,cap=False)
        if j%3==0 or k<.9:
            with b.detail():
                for i in (-1,1):
                    box((i*.69,0,.45),(.14,2.21,.15),brass)
        if j%10==0:ring((0,1.66,0),.44,.18,.14,brass,n=6,vertical=True)

@site
def last():
    copper='854431'; teal='384747'
    with piece():
        n=10 if far else 40
        spin((0,0,0),[(15,-7),(15,2),(6,82),(6,84)],teal,'brushed',n)
        if far:
            for i in range(7):
                y=5+i*12;r=18-y*.114
                spin((0,y,0),[(r,-.73),(r,.27)],iron,M,9,0,False)
                for a in range(0,360,45):
                    with yaw(a+8*i):box((0,y+2,r-1.45),(2.35,3,1.16),lit if (a+i)%3 else copper,P,e=.58 if (a+i)%3 else 0)
        else:
            for j in range(12):
                with yaw(j*30):
                    block((0,3,10),(7.7,20,9))
                    beam((0,0,15),(0,83,5.93),1.42,1.6,copper,M,.19)
            for j in range(6):
                y=-1+2.61*j
                ashlar(y,2.57,15.44-max(0,y)*.112,18,11*j,['615852','60554c','776555','605550'],'ashlar',.92)
            for j in range(16):
                y=3.1+j*5.02;r=15.36-y*.112
                with at((0,y+2.41,0)):
                    turn([(r-.77,-.49),(r+1.58,-.29),(r+1.88,-.17),(r+1.91,.21),(r-.86,.22)],ink,n=32,colors=[ink,teal,brass if j%4==0 else iron,iron,ink])
                N=int(21-j*.78)
                for i in range(N):
                    with yaw(i*360/N+j*18):
                        k=b.r.uniform(.91,1.54)
                        t=(i*3+j*11)%53
                        # Lamps sit in the depth of their shelves beside the spiral.
                        a=(i*360/N+j*18+15-y/83*1080+180)%360-180
                        if abs(a)<61:k*=.71
                        lantern((0,y-2.32+1.36*k,r+.92),k,t)
                        foot=y-2.32+(.01 if t%5==2 else .33)*k
                        spin((0,y-2.72,r+.92),[(k*.67,0),(k*.59,foot-y+2.87)],iron,n=5,cap=False)
                        if j<3 and t%4==1:
                            beam((0,y-2.43,r+.97),(0,y-2.43,r+1.81),1.81,.33,iron,M)
            for j in range(8):
                with yaw(45*j):
                    if j not in (6,7):beam((0,69,6),(0,82.6,14.5),.89,1.32,brass,M)
        def stair(t):
            return A(point(-15+t*1080,22-9.1*t,83*t))
        N=30 if far else 114
        if far:
            skin([[point(-15+t*1080,22-9.1*t+u,83*t) for u in (-3,3)] for t in np.linspace(0,1,N+1)],copper,both=True)
        else:
            for j in range(N):
                p,q=stair(j/N),stair((j+1)/N)
                a=-15+(j+.5)*1080/N
                d=q-p;run=np.linalg.norm(d[[0,2]])
                # mitred deck facets, box follows the chord
                w=5.4
                def side(t,u):return stair(t)+A(point(-15+t*1080,u))
                verts=[side(t,u)+[0,h,0] for t in [j/N,(j+1)/N] for u in [-w/2,w/2] for h in [-.67,0]]
                b.poly(verts,[(0,1,3,2),(4,6,7,5),(0,4,6,2),(1,3,7,5),(2,3,7,6),(0,1,5,4)],W,hexc(oak)*rng.uniform(.65,.94))
                with b.detail():
                    for t in (j/N,(j+.49)/N):
                        beam(side(t,-2.64)+[0,.012,0],side(t,2.64)+[0,.012,0],.12,.05,iron,M)
                if j%3==0:
                    beam(side(j/N,-2.73)-[0,.78,0],side(j/N,2.73)-[0,.78,0],.58,.36,wood)
                with at((p+q)*.5,(-degrees(atan2(d[1],run)),degrees(atan2(d[0],d[2])),0)):
                    for u in (-1.36,0,1.36):
                        for t in np.linspace(-.5,.5,6):walk((u,0,t*np.linalg.norm(d)))
                    block((0,-.34,0),(5.35,.68,np.linalg.norm(d)+.35))
                for s in (-1,1):
                    a,z=side(j/N,w*s/2),side((j+1)/N,w*s/2)
                    beam(a+[0,1.14,0],z+[0,1.14,0],.19,.21,brass,M,col=True)
                    if j%2==0:box(a+[0,.39,0],(.23,1.79,.23),teal,M,col=True)
                    if s>0:beam(a-[0,.38,0],z-[0,.38,0],.42,.96,copper,M)
                    if s>0 and j%6==0:lantern(a+[0,1.91,0],.57,j//6)
                if j%4==0:beam(p-[0,.6,0],p-A(point(-15+j*1080/N,7,5)),.73,.91,teal,M)
            for i in range(7):
                with yaw(-25-i*5.7):
                    h=1.1+i*.43
                    spin((0,0,16.56),[(1.12,-.51),(.89,.34),(.71,h)],teal,n=6)
                    lantern((0,h+.87,16.56),.78,i+1)
                    # votive name plates, buckled to the old iron piers
                    box((0,h*.5,17.38),(.82,min(1.41,h*.75),.23),brass,M,.09)
                    for u in (-1,1):
                        with at((u*.16,h*.5,17.52),(0,0,u*24)):
                            with b.detail():
                                box((0,0,0),(.085,.51,.075),soot,M)
                                box((0,.18,.01),(.24,.079,.084),soot,M)
                        boss((u*.27,h*.5-.31,17.5),.073,edge)
                    block((0,h*.5,16.56),(1.73,h,1.71))
                    for a in (.25,h):ring((0,a,16.56),.91,.22,.16,brass,n=6)
            for j in range(18):
                with yaw(j*15+14):
                    scatter((0,0,15.69),2.4,.42,6,[iron,'676052','827967'])
                    fronds((0,0,15.8),5,1.18,'6b6b41')
            for j in range(12):
                with yaw(-22-4*j):
                    scatter((0,0,16.92),.86,.18,7,['6c6353','8b7e6b',iron])
                    fronds((0,.12,17.35),5,.72,'596033')
            for j in range(4):
                with yaw(-15-j*7):
                    pole((0,0,18.45 if j%2 else 25.36),2.31,lit,True)
        if far:spin((0,83,0),[(7,-4),(16,-1.12),(16,0)],teal,n=n)
        else:
            spin((0,83,0),[(6,-3),(8,-.8),(8,0)],teal,n=16)
            block((0,82.5,0),(11,1,11))
            for j in range(20):
                a=-15+15*j
                b.prism([point(t,r)[::2] for t,r in [(a,7),(a,16),(a+15,16),(a+15,7)]],82.15,83,teal)
                with yaw(a+7.5):
                    for r,w in [(7,2.26),(10,3.15),(12,3.5),(14.5,4.06)]:
                        block((0,82.55,r),(w,.9,3.1))
                    box((0,83.98,15.85),(4.28,.29,.36),brass,M,col=True)
                    box((0,82.44,15.85),(4.28,.91,.36),copper)
                    if j%2==0:
                        box((0,84,15.74),(.37,2,.37),copper)
                        lantern((0,85.34,15.74),.78,j//2)
        if not far:
            for i in range(12):
                with yaw(i*30):

                    rod((0,83,7),(0,102,7),.62,teal,n=8)
                    block((0,92,7),(1.11,19,1.11))
            for y,r in [(100,8)]:ring((0,y,0),r,.45,.73,brass,n=24)
        spin((0,100,0),[(9,-1),(9,1),(4,2)],copper,n=8)
        for i in range(6):
            with yaw(i*60):
                line([(0,101,3),(0,104,7),(0,110,10)],.88,brass,n=4 if far else 7)
                if not far:spin((0,110,10),[(.86,-.31),(.98,.1),(.42,1.1)],brass,n=12)
    with piece('lenses',(0,93,0),'y',.115):
        if far:ring((0,0,0),10,2,8,'ffe6ad',n=8,e=.78)
        else:
            for y in (-4,4):ring((0,y,0),11,1.24,.85,brass,n=24)
            for j in range(8):
                with yaw(j*45):
                    ring((0,0,11),3.69,.71,1.55,copper,n=12,vertical=True)
                    with at((0,0,11),(90,0,0)):
                        turn([(.01,-1.54),(2.1,-1.22),(3.54,0),(3.29,.75),(2.1,1.21),(.01,1.55)],'ffe7b1',P,26,.9,['876441','e3ad61','dc9853','ebb161','ffdda1','ffebbe'])
    with piece('mirrors',(0,100,0),'y',-.096):
        for s in (-1,1):
            with yaw(90*s):
                beam((0,-1.35,8),(0,3,29),1.86,1.64,brass,M,.24)
                if not far:
                    beam((0,-.76,11),(0,5.52,27),.91,.81,iron,M)
                    for j in (15,19,23):
                        box((0,(j-8)*.28-1.28,j),(2.04,2.24,1.06),brass,M,.16)
                with at((0,3,29),(0,90,-16)):
                    disc((0,0,0),5.73,1.7,'c2ba9f' if far else teal,n=7 if far else 12,e=.31 if far else 0)
                    if not far:
                        disc((0,0,0),4.9,1.92,'c2ba9f',M,n=28,e=.27)
                        ring((0,0,0),5.13,.44,2,brass,n=12,vertical=True)
angles['last']=(110,11,(-18,28,-9,6,13))


@site
def bells():
    chalk='d1c5ac'; strata='a8a492'; turf='69753c'; glaze=pat; bronze='715444'
    beds=[chalk,strata,'bdb7a6','d9d1ba']
    def cliff(r,h):
        with at((0,0,r)):
            rows=[];tints=[]
            for y,w,c in [(-6,4.8,strata),(.5,4,'646565'),(h*.33,3.9,chalk),(h*.35,3.6,strata),(h*.37,3.9,ivory),(h*.74,3.4,chalk),(h*.77,3.48,strata),(h-.32,3.16,chalk),(h,2.75,turf),(h+.79,2.93,turf),(h+1.4,.15,turf)]:
                rows.append([point(j*30,w*(1+.11*sin(j*13+r)+rng.uniform(-.062,.062)),y+.42*sin(j*2)) for j in range(12)])
                tints+= [hexc(c)*rng.uniform(.79,1.1) for _ in range(12)]
            weave(rows,tints,'cliff',flat=True)
            for a in (0,70):
                with yaw(a):
                    fronds((0,h+.62,2.7),6,1.7,'6d703c',True)
                    b.rock((0,h*.35,3.75),(.83,.42,.65),'basalt','646565',1)
    def span(t,r=0):return (39*sin(t),20+32*cos(t),0)
    with piece():
        for s in (-1,1):
            x=39*s
            box((x,7,0),(20,29,19),chalk,'cliff',1.24,col=True)
            if not far:
                for j in range(10):
                    with yaw(j*36,(x,0,0)):
                        r=10.54+1.78*sin(j*8)
                        h=18+7*sin(j*5+s)
                        cliff(r,h)
                        block((0,(h-6)/2,r),(6,h+6,6.39))
                        if s<0 or j not in (0,1,9):
                            scatter((0,0,r+3.6),3.3,1.6,6,beds,'cliff',1.3)
        if far:
            for x in (31,46):
                for z in (16,24):box((x,18,z),(1.4,36,1.4),wood,W)
            for s in (-1,1):
                for a in range(0,360,60):
                    with yaw(a,(39*s,0,0)):spin((0,0,10),[(5,-1),(3,19+4*sin(a))],strata,'cliff',5)
        N=8 if far else 18
        for j in range(N):
            a=-pi*.5+(j+.5)*pi/N
            p=span(a)
            with at(p,(0,0,-degrees(atan2(32*sin(a),39*cos(a))))):
                w=tau*39*.55/N
                box((0,0,0),(w,18,18),chalk,'cliff',.78,col=True,t=1.18)
                if far:
                    box((0,9,0),(w*1.23,2,18),turf,'grass')
                    continue
                box((0,9,0),(w*1.33,2.15,18.54),turf,'grass',.6,col=True)
                for s in (-1,1):
                    with at(k=(1,1,s)):
                        for a,d in zip([-8.9,-5,-4.45,-1.6,2.4,3,7.9],[-5,-4.45,-1.6,2.4,3,7.9,10.1]):
                            z=9.67+rng.uniform(-.32,.86)
                            m=turf if a==7.9 else strata if d-a<1 else rng.choice(beds)
                            rows=[]
                            for v,off in [(a,-1.76),(a+.19,-.24),(a+.31,0),(d-.14,.08),(d,-1.7)]:
                                rows.append([(x*w*(1+v*.025),v+.27*sin((j+x)*1.44),z+off+.26*sin(4*x+6*j)+rng.uniform(-.12,.12)) for x in ((-.62,-.26,.1,.34,.61) if s>0 else (-.62,0,.61))])
                            weave(rows,m,'grass' if a==7.9 else 'cliff',wrap=False,flat=True)
                            if d-a<1.2:b.rock((rng.uniform(-2,2),a+.36,z),(.95,.41,.52),'basalt','646565',1)
                        for k in range(3):
                            b.rock(((k-1)*2.6,9.7,8.9),(2.6,1.42,2.16),'grass',rng.choice([turf,'888745','606737']),1)
                            fronds(((k-1)*2.5,10.4,10.26),5,2.1,'838343',True)
        # two staggered ranks, a third row of votive bells at the front
        for i,(x,z,h,r) in enumerate([(0,0,37,8.74),(-16,0,32,5.7),(16,0,31,5.47),(-24,0,24,2.3),(24,0,23,2.7),(-11.5,8,23,3.17),(11.5,8,22,3.06),(-20,7,18,1.75),(20,7,16,1.36),(-9.7,-7.4,17,1.82),(9.7,-7.4,16,1.22),(-6,11,15,.71),(6,11,14,.29)]):
            top=50-x*x*.014 if i<11 else 40
            if i>=11 and not far:beam((x,40,11),(x,44,5),.52,.52,bronze,M)
            if not far or i<7:
                rod((x,h-.16,z),(x,top,z),min(.44,r*.17),ink,n=4)
                if not far:
                    ring((x,h+.84,z),.79,.28,.55,bronze,n=8,vertical=True)
                    if i<5:rod((x,h+1,z),(x,h+2,z),.59,brass,n=12)
                if i in (0,2):
                    with piece('tenor' if i==0 else 'alto',(x,h,z),'x',.85 if i==0 else 1.14,.2 if i==0 else .27):
                        bell(r,bronze if i==0 else glaze,glaze if i==0 else brass,sky,18 if i==0 else 14)
                else:
                    with at((x,h,z)):bell(r,glaze if i%2 else bronze,brass,honey,9 if i<8 else 6)
        house((-36,.04,14),0,ivory,glaze,1.87)
        if not far:
            house((-43,0,13),-23,ivory,glaze,1.17)
            for x in (-41,-31):
                pole((x,0,19),2,lit,True)
                for i in range(6):
                    b.rock((x+sin(i*9),.13,20+i*1.33),(1.4,.92,1.61),'grass',turf,1)
                    for j in range(3):b.rock((x+sin(i*9)+sin(j*7),.96,20+i*1.28),(.32,.26,.34),F,ivory if j else lit,1)
            for x in (29,48):pole((x,0,25),2.32,lit,True)
            for x in (28.5,49.5):
                scatter((x,0,25),1.9,1.46,17,beds,'cliff',1.03)
                fronds((x,0,25),11,1.58)
            for z in (24.52,15.52):
                for j in range(6):
                    y=j*6
                    beam((30,y-.28,z),(48,y-.32,z),.68,.78,wood,W)
                    for x,sign in [(31,1),(46,-1)]:
                        beam((x,y+.1,z),(x+sign*3,y+3.9,z),.66,.73,oak)
                        box((x,y+.16,z),(.99,1.55,.93),iron)
                        boss((x,y+.36,z+.49),.29)
            for i in range(5):
                with yaw(6*i,(-31-i*2.62,0,27)):
                    box((0,.08,0),(2.42,.19,.86),chalk,S,.032,col=True)
            for s in (-1,1):
                for j in range(5):
                    with yaw(j*27,(39*s,0,-10)):
                        b.rock((0,1,-4),(3.5,3.3,3.11),'cliff',chalk,1)
            for i in range(2):
                x=31+i*15
                for z in (16.5,23.45):
                    box((x,15,z),(.89,42,.91),wood,W,col=True)
                # Seat the high end under the landing, clear of the treads.
                for y in range(6,37,6):beam((x,y-6,8),(x,y-.68,21),.78,1,wood,W)
            box((31,35.53,12.97),(4,.94,6.04),oak,W,.09,col=True)
            for s in (-1,1):
                beam((31+s*1.94,37,16),(31+s*1.94,37,10),.22,.28,bronze,M,col=True)
            # Keeper's repair trestle. A bell with its clapper out, two spare yokes.
            with yaw(-21,(-28,0,19.6)):
                for x in (-1.86,1.86):
                    for s in (-1,1):beam((x,0,1.22*s),(x,3.8,0),.41,.42,oak)
                    beam((x,1,1),(x,1,-1),.32,.36,wood)
                    scatter((x,0,0),.83,1.43,11,beds,'cliff')
                    fronds((x,0,1.25),5,1.3)
                beam((-2.45,3.53,0),(2.45,3.53,0),.58,.55,wood)
                with at((0,3.42,0),(0,0,8)):bell(1.37,bronze,brass,lit,clap=False)
                rod((-.9,.24,1.12),(.96,.17,1.13),.11,iron)
                oval((-.93,.25,1.12),(.38,.31,.31),brass,n=10)
            for s in (-1,1):
                scatter((s*26,0,6),3,6,36,beds,'cliff',1.56)
                for j in range(6):
                    fronds((s*(26+sin(j*4)),0,1+2*j),5,1.38)
        switch(39,20,0,3.92,6,12,6,oak,W,iron,sky)
        spin((0,62,0),[(6,-1),(5,1),(1,3)],glaze,n=8)
    with piece('fins',(0,64,0),'y',.22):
        rod((0,0,0),(0,10,0),.66,bronze,n=5)
        for j in range(4):
            with yaw(90*j+25):
                beam((0,3,0),(0,5,18),.69,.62,brass,M)
                with at((0,0,14),(0,90,0)):
                    b.extr([(-6,4),(-1,2),(5,3),(10,11),(0,9)],.77,M,glaze)
                    if not far:
                        for s in (-1,1):
                            for k in range(4):
                                beam((-4+k*2,4,s*.43),(-.7+3*k,8.74+k*.54,s*.43),.29,.27,brass,M)
                            disc((2,6,s*.57),.76,.44,brass,n=12)
angles['bells']=(75,-7,(-24,28,-29,9,12))

if __name__=='__main__':build()

"""Eight horizon landmarks. Run in Blender with optional -- [countries] [--quick] [--shots=hero,foot,far,night,footnight,farnight] [--review]."""
import os,sys,math,contextlib,runpy
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,mathutils
from kit import B,rot,frame,norm,np,GAME
from math import sin,cos,radians as rad,pi,sqrt,atan2,degrees
from PIL import Image
A=np.array
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out=os.path.join(GAME,'..','pictures')
W='planks'; M='brushed'; P='paint'; G='gold'; F='fabric'; S='flagstone'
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
    b.box(p,s,l,c,0 if far else v,emit=e,taper=t)
    if col and not far and b is parts[''][0]: b.colbox(p,s)
def block(p,s):
    if not far:b.colbox(p,s)
def rod(a,z,r,c,l=M,t=None,n=8,e=0,cap=True):
    b.cyl(a,z,r,t,l,c,n,False,emit=e,cap=cap)
def spin(p,pr,c,l=M,n=16,e=0,cap=True):
    b.lathe(pr,l,c,n,p,False,emit=e,cap=cap)
def tube(seq,c,l=M,n=10,e=0,cap=True,smooth=False,sq=1):
    b.loft([(p[:3],p[3],p[-1]) for p in seq],l,c,n,smooth,emit=e,cap=cap,sq=sq)
    # A coiling path can double back past the starting tangent. Orient
    # its first strip by the local section centre rather than the far cap.
    data=b.cur['s'][-1]
    first=data['p'][:2*n]
    ctr=(b.M @ np.r_[.5*(A(seq[0][:3])+seq[1][:3]),1])[:3]
    area=np.cross(first[:,1]-first[:,0],first[:,2]-first[:,0])
    if (area*(first.mean(1)-ctr)).sum()<0:
        for key,v in data.items():
            if key in ('p','n','uv','u2','c','j','w'):
                v=v.copy()
                rows=2*n*(len(seq)-1)
                v[:rows]=v[:rows,::-1]
                if key=='n' and not smooth:v[:rows]*=-1
                data[key]=v
def oval(p,s,c,l=M,n=12,e=0,smooth=False):
    x,y,z=p;w,h,d=s
    tube([(x,y+h*i,z,w*j,d*j) for i,j in [(-1,.12),(-.78,.63),(-.34,.94),(.23,.98),(.72,.7),(1,.09)]],c,l,n,e,smooth=smooth)
def beam(a,z,w,d,c,l=W,v=0,e=0,col=False):
    a=A(a);z=A(z);u=z-a
    with at((a+z)/2,(-degrees(atan2(u[1],math.hypot(u[0],u[2]))),degrees(atan2(u[0],u[2])),0)):
        box((0,0,0),(w,d,np.linalg.norm(u)),c,l,v,e,col)
def ring(p,r,w,h,c,l=M,n=24,e=0,vertical=False):
    # Rectangular rim with four continuous bands
    with at(p,(90 if vertical else 0,0,0)):
        V=[point(i*360/n,r+a*w/2,d*h/2) for a,d in [(1,-1),(1,1),(-1,1),(-1,-1)] for i in range(n)]
        b.poly(V,[(j*n+i,j*n+(i+1)%n,((j+1)%4)*n+(i+1)%n,((j+1)%4)*n+i) for j in range(4) for i in range(n)],l,c,emit=e,orient=False)
def disc(p,r,d,c,l=M,n=16,e=0):
    x,y,z=p;rod((x,y,z-d/2),(x,y,z+d/2),r,c,l,n=n,e=e)
def gem(p,s,c=lit,e=1,l=P):
    with at(p,(0,0,45)):box((0,0,0),(s,s,s*.36),c,l,e=e)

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
    scene.cycles.samples=3 if quick else 5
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
                glass=s.material.name.split('.')[0]=='g'
                s.material=module['material']('surface')
                if glass:s.material.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.18
            objects.append((o,base=='far'))
    bpy.ops.mesh.primitive_plane_add(size=5000)
    g=bpy.context.object;mat=bpy.data.materials.new('Ground');mat.use_nodes=True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.102,.12,.12,1);g.data.materials.append(mat)
    world=bpy.data.worlds.new('Sky');scene.world=world;world.use_nodes=True
    sun=bpy.data.lights.new('light','SUN');sun.angle=.065
    ob=bpy.data.objects.new('light',sun);scene.collection.objects.link(ob);ob.rotation_euler=(rad(44),0,rad(-33))
    cam=bpy.data.cameras.new('Camera');co=bpy.data.objects.new('Camera',cam);scene.collection.objects.link(co);scene.camera=co
    h,ang,foot=angles[country]
    for v in shots:
        night=v.endswith('night')
        for o,f in objects:o.hide_render=f!=(v.startswith('far'))
        world.node_tree.nodes['Background'].inputs[0].default_value=(.019,.032,.081,1) if night else (.38,.51,.76,1)
        sun.energy=.37 if night else 3.65
        sun.color=(.5,.68,1) if night else (1,.92,.8)
        w=(360 if quick else 640 if v in ("hero","night") else 448) if not v.startswith('far') else 160
        scene.render.resolution_x=scene.render.resolution_y=w
        d={'back':ang+158,'side':ang+81,'front':0,'night':ang-40 if country=='crown' else ang-28}.get(v,ang)
        radius=600 if v.startswith('far') else 80 if v=='front' else 80
        altitude=h*(1.03 if country=='wraith' else .8 if country=='crown' else .65 if v=='back' else .43) if not v.startswith('far') else 1.7
        if v.startswith('foot'):
            x,z,xx,yy,zz=foot
            co.location=(x,-z,1.72);target=(xx,-zz,yy);cam.lens=19
        else:
            x,y,z=point(d,radius,altitude)
            co.location=(x,-z,y);target=(0,0,h*(.42 if country=='titan' and v in ('hero','night','front') else .49))
            cam.lens=36*radius/(h*(4 if v.startswith('far') else framing.get(country,1.48)))
        co.rotation_euler=(mathutils.Vector(target)-co.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=os.path.join(out,filename('')+'_'+v+'.png')
        bpy.ops.render.render(write_still=True)

import json
from math import tau,ceil
def filename(k):return 'lm_'+country+('_'+k if k else '')
angles={}
framing=dict(titan=1.79,saltglass=1.97,dusk=1.69,crown=2.13,bells=2.13,wraith=2.69,glimmer=1.62)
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
            nums.append(len(ids))
            if ids:centres.extend(t[ids].mean(1))
        print('MOTION',country,k,nums, np.round([np.min(centres,0),np.max(centres,0)],1).tolist() if centres else [],flush=True)
def build():
    global country,b,parts,motions,far,trail
    shots=next((x.split('=')[1].split(',') for x in args if x.startswith('--shots=')),[])
    manifest={}
    for country,fn in jobs.items():
        if any(not x.startswith('--') for x in args) and country not in args:continue
        parts={};motions={};b=None;trail=[]
        for far in (False,True):fn()
        check_walk(parts[''][0])
        if '--motion' in args:check_motion()
        near=sum(count(q.k)+count(q.detv) for q,p in parts.values())
        low=sum(count(q.farv) for q,p in parts.values())
        lights=sum(len(q.anchor) for q,p in parts.values())
        print('COUNTS',country,near,low,'boxes',sum(len(q.col) for q,p in parts.values()),'lights',lights,flush=True)
        assert lights<=4 and all(len(c)==12 for q,p in parts.values() for c in q.col)
        if '--quick' not in args:assert near<=32000 and low<=1000
        points=[]
        for key,(q,p) in parts.items():
            for mesh in [q.k,q.farv]:
                assert all(np.isfinite(d[k]).all() for d in mesh['s'] for k in ('p','n','uv','u2','c'))
            points.append(np.concatenate([d['p'] for d in q.k['s']]).reshape(-1,3)+p)
            print('PART',filename(key),count(q.k),count(q.farv),flush=True)
            if not ('--review' in args or '--check' in args):q.save(filename(key),0 if '--quick' in args else (6 if key else 10),18,ground=not key)
        lo=np.concatenate(points).min(0);hi=np.concatenate(points).max(0)
        print('BOUNDS',country,lo.round(2),hi.round(2),'SIZE',(hi-lo*[1,0,1]).round(1),flush=True)
        manifest[filename('')]=list(motions.values())
        if shots:study(country,shots)
    if len(manifest)==8 and '--check' not in args:
        with open(os.path.join(GAME,'..','marks.json'),'w') as f:
            json.dump(manifest,f,indent=2)
    if len(manifest)==8 or '--sheets' in args:
        for view in shots:
            w=160 if view.startswith('far') else 420
            sheet=Image.new('RGB',(w*4,w*2))
            for i,country in enumerate(jobs):
                with Image.open(os.path.join(out,filename('')+'_'+view+'.png')) as im:
                    sheet.paste(im.resize((w,w),Image.Resampling.LANCZOS),(i%4*w,i//4*w))
            sheet.save(os.path.join(out,'all_'+view+'.jpg'),quality=96)

ivory='ffedc7'; sea='188389'; sky='7beaff'; red='b93439'; ruby='8d2238'; wood='904836'
def line(ps,r,c,l=M,n=6,e=0):
    tube([(*p,r) for p in ps],c,l,n,e,False)
def pole(p,h,c=lit,warm=False):
    if far:return
    with at(p):
        spin((0,0,0),[(.32,-.4),(.32,.4),(.15,.65),(.12,h),(.35,h+.16)],ink,n=6)
        spin((0,h,0),[(.26,.1),(.38,.68),(.21,.89)],c,P,6,1)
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
            box((0,y-d/2,-run*(i+.5)/N),(w,d,run/N+.006),c,l,col=True)
            for u in (-1.36,0,1.36):walk((u,y,-run*(i+.5)/N))
            if i%4==0:box((0,y-.058,-run*i/N-.02),(w,.11,.066),edge,M)
        for s in (-1,1):
            x=s*(w/2+.09)
            beam((x,-.22,0),(x,h-.22,-run),.24,.58,edge,M,.04)
            if rails:
                beam((x,1,0),(x,h+1,-run),.16,.16,edge,M,col=True)
                for t in np.linspace(0,1,ceil(run/3)+1):
                    box((x,h*t+.4,-run*t),(.19,1.36,.19),ink,col=True)
                    box((x,h*t+.98,-run*t),(.22,.19,.22),glow,P,e=.8)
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
    with at(p):
        def v(x,t):return (x*w+drift*t,-h*t+w*abs(x)*.85*t*t,w*(.16*sin(9*t+2*x)+.07*cos(x*11))*t)
        rows=[[v(x,t) for x in [-.5,-.38,0,.38,.5]] for t in (0,.27,.54,.79,.91,1)]
        skin(rows,c,F,both=True)
        for i in (0,3):skin([[(x,y,z+.034) for x,y,z in r[i:i+2]] for r in rows],trim,F,.14,both=True)
        for j in [-1,1]:gem((drift*.26,-h*.26+j*w*.23,w*.044),w*.31,honey,.58)
def bell(r,c,trim,glow,n=16,clap=True):
    # local hanger at zero. Hollow bronze shell and dark inner skirt
    with at(k=r):
        if far:
            spin((0,0,0),[(1,-1.68),(.61,-.93),(.5,-.31),(.16,0)],c,n=6,e=.33)
            return
        spin((0,0,0),[(1,-1.7),(1,-1.61),(.83,-1.45),(.66,-1.16),(.55,-.58),(.51,-.36),(.38,-.2),(.15,-.14),(.14,.06)],c,n=n,cap=False)
        skin([[point(i*360/n,r,y) for i in range(n)] for r,y in [(1,-1.7),(.91,-1.7),(.57,-1.14),(.32,-.29),(.001,-.2)]],dark,wrap=True,flip=True)
        for y,q,w,h,m,e in [(-1.68,.969,.09,.08,trim,0),(-1.54,.912,.045,.034,glow,1),(-1.23,.71,.053,.094,trim,0),(-.53,.55,.04,.056,trim,0),(-.31,.48,.04,.032,glow,.8)]:
            ring((0,y,0),q,w,h,m,n=n,e=e)
        for i in range(n//2):
            with yaw(i*720/n):
                beam((0,-.53,.55),(0,-1.22,.69),.045,.045,trim,M)
                gem((0,-1.08,.679),.117,glow,.9)
        if clap:
            rod((0,0,0),(0,-1.84,0),.068,ink,n=6)
            spin((0,-1.84,0),[(.1,-.21),(.18,-.09),(.2,.08),(.1,.21)],trim,n=8)


@site
def titan():
    jade='41ffd0'; patina='247569'; hide='965134'; stone='838f82'
    with piece():
        with at((-7,0,-9),(0,0,7)):
            spin((0,0,0),[(6,-8),(5,31),(4,65),(5.4,99),(5,110)],hide,'bark',7 if far else 16)
            if not far:
                block((0,49,0),(8.8,114,8.8))
                for y in (4,28,54,92,105):
                    r=5.4 if y in (4,92,105) else 4.95
                    spin((0,y,0),[(r,-2),(r+.57,-1.57),(r+.59,1.5),(r,2)],patina,n=16)
                    for t in (-1,1):
                        ring((0,y+t*1.43,0),r+.61,.45,.54,brass,n=16)
                    for j in range(8):
                        with yaw(j*45):gem((0,y,r+.65),.98,jade,.8)
                spin((0,0,0),[(4.8,55),(5.3,59),(4.81,72),(5.44,87),(5.1,93)],'c67d43','leather',16)
                for i in range(6):
                    line([point(i*60+86*sin(t*pi*2),5.5+.43*cos(t*4*pi+i*pi),57+t*33) for t in np.linspace(0,1,29)],.47,brass if i%2 else dark,'leather')
                for j in range(6):
                    with yaw(60*j):
                        line([(0,30,5),(0,42,4.65),(0,53,4.5)],.17,brass)
        crook=[(-20,102,-9,5),(-20,113,-9,5.5),(-16,121,-9,5.2),(-7,125,-9,5),(6,125,-9,4.2),(16,120,-9,3.7),(20,112,-9,3.1),(19,106,-9,2.67),(14,104,-9,2.2),(11,108,-9,1.3)]
        tube(crook,hide,'bark',5 if far else 14)
        if far:
            for h in (7,53,91):
                rod((-7-.12*h,h,-9),(-7-.12*h,h+2,-9),6.1,jade,P,n=6,e=.73)
            rod((15,100,-9),(15,106,-9),1.3,brass,n=4)
        if not far:
            for t in (-1,1):
                line([(x,y,z+t*r) for x,y,z,r in crook],.77,brass)
                line([(x,y,z+t*r*1.01) for x,y,z,r in crook[1:-1]],.26,jade,P,e=.76)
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
                    b.rock((x,.56,6),(1.25,1.41,.86),'grass','82a748',1)
            beam((-18,4,6),(-14,4,6),.31,.27,wood,W)
            for i in range(5):
                a=-17.4+.7*i
                rod((a,4,6),(a,3.4,6),.045,ink,n=4)
                gem((a,3.32,6),.51,jade)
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
                    if i<4:box((u,6,end-4),(4.8,5,5),ivory,'plaster')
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
                    house((u,4,end-3.8),x*1.7,ivory,[red,patina,'ce632b',red][i],k)
                    pole((u+1.4,4,end-1),1.6,lit,i==1)
            if not far:
                for i,x in enumerate((-10,0,10)):
                    house((x,0,[22,24,21][i]),(-18,6,15)[i],ivory,red if i==1 else patina,.92)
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
                    b.rock(p,(2.42,.94,2.5),'grass','86a94a',1)
                for i in range(36):
                    x=b.r.uniform(-17,17);z=b.r.uniform(-7,18)
                    b.rock((x,.31,z),(1.85,1.54,1.52),'grass',b.r.choice(['648538','b1bb49','648552']),1)
    with piece('silks',(-28,46,-10),'x',.77,.135):
        for i in range(3):
            if far:
                if i==1:box((-6,-9,0),(8,18,.4),red,F)
            else:banner((-2-4*i,0,0),3.7,24-5*i,[ruby,red,'e58635'][i],drift=-4)
    with piece('lantern',(15,101,-9),'z',.49,.112):
        rod((0,0,0),(0,-7,0),1,brass,n=5)
        spin((0,0,0),[(2,-34),(11,-26),(12,-14),(7,-10)],jade,P,6 if far else 10,.86)
        spin((0,0,0),[(14,-14),(8,-9),(2,-5)],patina,n=6 if far else 10)
        spin((0,0,0),[(.35,-41),(5,-35),(11.8,-26)],patina,n=6 if far else 10)
        if not far:
            for i in range(10):
                with yaw(36*i+18):
                    line([(0,-36,4),(0,-26,11.6),(0,-14,12.7),(0,-9,8),(0,-5,2)],.59,brass)
                    gem((0,-26,12),2.33,honey,.89)
                    rod((0,-14,13),(0,-18-i%2*3,13),.14,brass)
                    gem((0,-18-i%2*3,13),1,honey)
            for y,r in [(-35,5),(-26,11.55),(-14,13.9),(-6,3.6)]:ring((0,y,0),r,1,1.25,brass,n=10)
            gem((0,-41,0),2.7,jade)
angles['titan']=(130,16,(6,39,14,7,14))


def salt(p,size,solid=False):
    if far:
        rod(p,A(p)+[size*.31,size,0],size*.27,'41c7ff',P,.02,4,.32)
        return
    with at(p):
        for j in range(6):
            with yaw(137*j):
                h=size*(1 if not j else b.r.uniform(.28,.8))
                crystal((0,-.18,size*.08),h,size*b.r.uniform(.105,.21),['2096df','62eaff','3275e6'][j%3],'efffff',(j*9+9,0,0),.34,solid and j<4)
@site
def saltglass():
    oxide='c74328';steel='22445b'; ice='9debff'
    with piece():
        with at((3,0,0),(0,0,11)):
            n=9 if far else 24
            spin((0,0,0),[(17,-12),(25,1),(26,9),(21,16),(18,21)],oxide,n=n)
            spin((0,0,0),[(25.96,10),(22.48,15)],ivory,n=n)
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
            ring((0,29,0),17,1.8,2,oxide,n=n,e=.39 if far else 0)
            ring((0,57,0),14,2.4,2.2,steel,n=n)
            spin((0,0,0),[(13,64),(14,66),(8,71),(3,73)],oxide,n=n)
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
                        disc((0,3,26.45),1,.19,lit,n=10,e=.85)
                        beam((0,15,22.4),(0,20,19),1,1.4,steel,M,.12)
                        gem((0,57,15.5),1.72,ice)
                        beam((0,66,14),(0,72,4),1,1,brass,M)
                for y,r in [(5,27),(7,27),(20,20),(29,18),(57,15.25),(66,14)]:
                    ring((0,y,0),r,.33,.37,brass,n=24)
                for j in range(8):
                    with at((0,78,0),(0,0,45*j)):disc((0,6.6,0),.61,4.25,brass,n=8)
        # a rising arc of great salt prisms around the hull
        def step(t):return A(point(12+226*t,31-8*t*t,31*t))+[3-5*t,0,0]
        if far:
            skin([[step(t)+[0,u,0] for u in (-1,1)] for t in np.linspace(0,1,12)],sky,P,.48,both=True)
        if not far:
            for i in range(112):
                p=step(i/112);q=step((i+1)/112);d=q-p
                with yaw(degrees(atan2(d[0],d[2])),(p+q)*.5):
                    for u in (-1.36,0,1.36):walk((u,.135,0))
                    box((0,-.33,0),(4.8,.93,np.linalg.norm(d)+.07),[ice,'53acdd','d8fbff'][i%3],P,e=.19,col=True)
                    box((0,.03,-np.linalg.norm(d)/2),(4.86,.09,.18),ice,P,e=.8)
                    for s in (-1,1):
                        box((2.43*s,.38,0),(.23,1.78,np.linalg.norm(d)+.09),steel,M,col=True)
                        box((2.43*s,1.23,0),(.26,.19,np.linalg.norm(d)+.09),sky,P,e=.65)
                    if i%5==0:
                        crystal((0,-.52,0),3+i%7,2.24,'228add',sky,(180,0,0))
                        beam((0,-.6,0),(9,-6,0),1.55,1.5,steel,M)
            for i in range(19):
                with at((-17-i*.82,max(.72,6.6-.57*i),12+i*1.22),(70 if i%2==0 else 0,-31,0)):
                    ring((0,0,0),1.2,.46,.5,steel,n=9,vertical=True)
                    if i%4==0:gem((0,-.93,.36),.38,ice)
        p=step(1)
        with yaw(337,p):
            box((0,-.65,2.65),(5.3,1.3,5.32),ice,P,.2,.2,True)
            box((5.62,-.65,2.65),(6,1.3,5.32),ice,P,.2,.2,True)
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
            for x in (6.6,13.3):pole((x,0,30),2.1,sky,True)
    with piece('bell',(-6.2,57,0),'x',.68,.093):
        bell(10.5,'d8933c',steel,honey,24,False)
    with piece('clapper',(-6.2,57,0),'x',1.36,.29):
        rod((0,0,0),(0,-19,0),.64,steel,n=5)
        spin((0,-19,0),[(1,-2.2),(2.35,0),(1,2)],brass,n=5 if far else 16)
        if not far:ring((0,-19,0),2.25,.28,.49,honey,e=1)
angles['saltglass']=(85,11,(2,43,13,6,26))


@site
def crown():
    marble='ffe3ae'; rose='be6747'; blue='265173'
    colors=[rose,blue,ivory,'489989',ruby,'e6ae67','608099',ivory,'7b4245']
    with piece():
        for i,c in enumerate(colors):
            with yaw(20+i*40):
                with at((0,0,31)):
                    if far:
                        spin((0,0,0),[(6,-7),(3.8,10),(3.3,63),(6,69)],c,n=5)
                        continue
                    box((0,-1,0),(12,12,12),marble,'marble',.43,col=True)
                    box((0,5,0),(12.7,1,12.7),brass,M,.17,col=True)
                    n=[8,4,14,6,8,5,8,12,4][i]
                    spin((0,0,0),[(6,5),(5.6,7),(4.25,9),(3.77,14),(3.27,58),(4.41,65),(6.2,67),(6,69)],c,'marble',n)
                    block((0,37,0),(6.7,65,6.7))
                    for y,r in [(9,4.56),(61,4.1),(66.6,6.2),(69.3,6.15)]:
                        spin((0,y,0),[(r-.47,-.75),(r+.31,-.49),(r+.32,.51),(r-.28,.78)],brass,n=n)
                        ring((0,y,0),r+.32,.14,.24,honey,n=n,e=.9)
                    if i==0: # sheaf
                        for j in range(8):
                            with yaw(j*45):
                                line([(0,8,4.2),(0,23,3.4),(0,48,3.1),(0,59,4.7),(0,66,8)],.62,marble,'marble')
                                crystal((0,55,4),14,1.6,brass,honey,(18,0,0))
                    if i==1:
                        for j in range(4):
                            with yaw(j*90):
                                box((0,36,3.52),(1,48,1),brass,M,.13)
                                with yaw(45):banner((0,60,3.24),4,29,blue)
                    if i==2:
                        for j in range(12):
                            with yaw(j*30):rod((0,9,4),(0,62,3.66),.59,marble,'marble',.38,6)
                    if i==3:
                        for j in range(11):spin((0,10+j*4.6,0),[(3.6,0),(4.9,2),(3.3,4.6)],brass if j%3==0 else sea,n=6)
                    if i==4:
                        for j in range(4):line([point(j*90+t*540,3.91,10+t*51) for t in np.linspace(0,1,25)],.87,brass if j%2 else rose,n=6)
                    if i==5:
                        for j in range(5):
                            with yaw(j*72):
                                line([(0,6,3),(0,14,6),(0,54,5),(0,67,3)],1.11,rose,'brick')
                                gem((0,36,6),2.51)
                    if i==6:
                        for j in range(7):
                            with yaw(j*13):
                                box((0,13.4+j*7.27,0),(8,7.2,8),blue if j%2 else c,'slate',.28)
                                box((0,16.9+j*7.27,0),(8.26,.58,8.26),brass)
                    if i==7:
                        for j in range(3):
                            spin((0,11+j*16,0),[(4,0),(5.2,4),(3.7,7),(3.25,12),(4,16)],marble,'marble',12)
                            ring((0,15+j*16,0),5.19,.51,1.16,brass,n=12)
                    if i==8:
                        for j in range(4):
                            with yaw(j*90):
                                beam((0,6,6),(0,59,3),1.75,2,rose,'brick',.15)
                                gem((0,52,4.7),2.7,honey)
                                beam((0,56,4),(0,67,8),2.5,1.5,brass,M,.15)
                    for j in (0,90,180,270):
                        with yaw(j):
                            gem((0,2.47,6.07),3.27,c,0)
                            gem((0,2.47,6.61),1.75,brass,.13)
                            gem((0,2.47,6.94),.94,honey,.91)
                            box((0,1.21,6.19),(5.69,.29,.38),brass)
                            for s in (-1,1):box((s*4,2.5,6.07),(.28,5,.19),c)
        # oak rooted in the split seat
        tube([(0,-6,-2,5),(0,11,1,4.2),(-3,20,0,3.3),(-1,28,-2,2.52),(3,39,1,1.6)],wood,'bark',6 if far else 14)
        for j in range(10):
            a=j*137;y=28+j*1.9;r=17-j*.94
            p=point(a,r,y)
            if far:
                if j%2==0:b.rock(p,(12,8,12),'grass','98a642',1)
                continue
            tube([(-2,17+j,0,2.65),(*point(a,r*.62,y-8),2),(*p,.88)],wood,'bark',8)
            for k in range(4):
                q=A(p)+A(point(90*k+j*40,4.65,3*sin(k*4+j)))
                b.rock(q,(7.87,5.72,7.6),'grass',['8f9c22','bcc12c','628834','e2b12c'][int((k+j)%4)],2)
                line([q,q+[0,-7,0]],.05,brass,n=4)
                gem(q+[0,-7,0],.81,honey)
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
                        box((0,.025,r),(5.6,.072,1.18),['b67644','dcaa63','a54c3b'][j%3],'pavers')
                    for s in [-1,1]:
                        with yaw(6*s):box((0,.08,20.8),(.19,.14,5.04),brass)
                    with at((0,.1,21),(0,45,0)):box((0,0,0),(1.16,.13,1.16),ivory,'marble')
                    if i%2:
                        for j in range(3):
                            p=(j*1.38-1.33,1.27,24.64)
                            b.rock(p,(1.52,1.71,1.35),'grass','96b038',1)
                            gem(A(p)+[0,.55,1.02],.38,honey)
            for s in (-1,1):
                x=7*s
                box((x,15,-5),(1.8,25,3.2),brass,M,.26,col=True)
                box((x,7,0),(2.3,8,12),rose,'marble',.23,col=True)
                box((x,11,0),(2.74,1,13),brass,M,.31,col=True)
                disc((x,9,6),1.45,1.52,brass)
                gem((x,9,6.94),1.35,honey)
                for j in range(3):
                    tube([(0,10,2,1.5),(s*(2+j),7,5,1.08),(s*(3+j*2),3,7+j,1),(s*(8+j),3,8,.15)],wood,'bark')
                for z in [11,16]:pole((s*5.98,0,z),2.4,lit,True)
    with piece('diadem',(0,76,0),'y',.048):
        ring((0,0,0),32,8,4.5,brass,n=18 if far else 54,e=.58 if far else 0)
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
                        gem((0,4,1.68),3,ruby,.25)
                        gem((0,4,2.37),1.6,honey)
                        gem((0,h,0),2.49,honey)
                    banner((0,0,41.5),8,16+10*(i%2),ruby if i%2 else red)
        if not far:
            for r in (28,36):
                for y in (-2,1.5):ring((0,y,0),r,.56,.46,honey,n=54,e=.95)
angles['crown']=(90,0,(1,25,0,10,0))


@site
def dusk():
    pitch='242239'; plum='543453'; copper='c46743'; pearl='fff1ae'; mist='b6fff4'
    moon=A([20,15,3])
    with piece():
        path=[(-17,-7,-6,10),(-17,10,-6,8),(-21,24,-6,6),(-22,35,-6,6),(-14,48,-6,5),(-9,56,-6,4),(-12,67,-6,3),(-14,74,-6,2.8)]
        tube(path,pitch,'slate',6 if far else 12,sq=.72)
        for i in (1,3,5):
            x,y,z,r=path[i]
            with at((x,y,z),(0,0,[0,-6,0,9,0,-8][i])):
                spin((0,0,0),[(r*1.72,0),(r*1.32,2),(r*.68,9)],plum,'shingle',6 if far else 12)
                spin((0,0,0),[(r*1.12,-5),(r*1.17,-1)],'ff883b',P,6 if far else 12,.78)
                if not far:
                    for j in range(12):
                        with yaw(j*30):
                            line([(0,8,.73*r),(0,2,1.38*r),(0,.27,1.77*r)],.28,pitch)
                            box((0,-3,1.14*r),(.74,5,.87),pitch,W)
                            rod((0,0,1.65*r),(0,-3,1.65*r),.073,copper,n=4)
                            gem((0,-3,1.65*r),.71,lit)
                            beam((0,-6,r*.78),(0,0,r*1.43),.48,.58,pitch,W)
                    for v,q in [(0,1.72),(-1,1.27),(-5,1.21)]:ring((0,v,0),r*q,.64,.66,copper,n=12)
        # suspended line, moon net and trap floats
        line([(24,89,-6),(20.8,75,-1),(19,54,2),(20,31,3)],.55 if far else .167,ivory,W,n=4,e=.44)
        if far:
            for i in range(6):
                with yaw(i*60,moon):line([(0,-14,4),(0,-9,12),(0,6,15),(0,18,0)],.46,pitch,n=4)
        if not far:
            for a,d in zip(path,path[1:]):
                with at((A(a[:3])+d[:3])/2,(0,0,-degrees(atan2(d[0]-a[0],d[1]-a[1])))):
                    block((0,0,0),(1.65*a[3],np.linalg.norm(A(d[:3])-a[:3]),1.65*a[3]))
            for i in range(8):
                with yaw(i*45,path[0][:3]):
                    beam((0,2,15),(0,18,7.3),1.45,1.86,pitch,W,.18,col=True)
                    box((0,3,15),(2,8,2),plum,W,.23,col=True)
            for j in range(3):
                ring((20,33+j*6,3),.8,.29,1.4,lit,n=6,e=.84)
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
                        gem(q+[0,1,0],.73,lit)
            ring((20,21.51,3),14.6,.59,.42,wood,W,32)
            for a in (0,90,180,270):line([moon+point(a,14.61,6.5),moon+point(a,10,14),(20,33,3)],.199,wood,W)
            for j in range(30):
                x,z=point(j*137,18+j%9)[::2];x+=20;z+=3
                if x<5 and z>7:continue
                for k in range(6):
                    with yaw(k*72+j,(x,0,z)):
                        h=b.r.uniform(2,7)
                        rod((0,-1,0),(0,h,1.22),.29,'447269','grass',.034,4)
                        if k%2:rod((0,h*.78,.93),(0,h,1.22),.29,lit if k==1 else copper,'grass',.22,5,.56 if k==1 else 0)
            # ribbed tower and belt of floats
            for i in range(8):
                a=45*i
                line([A(p[:3])+A(point(a,p[3]*1.06)) for p in path[1:]],.32,copper if i%2==0 else pitch,W)
            for j in range(9):
                with yaw(j*40,moon):
                    line([(0,6,14.56),(0,3,16.41),(0,-4,15.52)],.086,wood,W,4)
                    oval((0,-3.67,15.61),(.5,1.32,.5),lit,P,6,.85)
            # boat landing
            box((-14,.79,11),(23,1.3,7),wood,W,.08,col=True)
            route((-14,0,18.5),0,5,1.44,4,oak)
            for x in [-25,-19,-9,-3]:
                for z in [8,14]:
                    rod((x,-6,z),(x,2.52,z),.46,pitch,W,n=7)
                    block((x,-2,z),(.84,9,.84))
                    if z==14:pole((x,2.47,z),1.5,lit,True)
            for k in range(12):
                x=-24+k*1.91
                box((x,1.43,11),(1.87,.13,7.22),oak if k%2 else 'c3895e',W,.033)
                for z in (8,14):spin((x,1.5,z),[(.11,-.12),(.11,.04)],brass,n=6)
            for x in (-24,-19,-9,-3):
                for z in (8,14):
                    for y in (1.66,1.89,2.11):ring((x,y,z),.49,.16,.18,oak,W,8)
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
            oval((0,0,0),(15,15,15),pearl,F,9 if far else 32,.93,True)
            if not far:
                for i in range(18):
                    with yaw(i*20):
                        line([(0,y,15*r) for y,r in [(-15,.12),(-11.7,.63),(-5.1,.94),(3.45,.98),(10.8,.7),(15,.09)]],.079,'ffa558',F,4,.52)
                spin((0,15,0),[(3,-.48),(3,.4),(1.6,.93)],copper)
                ring((0,16,0),1.17,.43,.47,pitch,n=12,vertical=True)
    with piece('boat',(-14,73,-6),'z',.38,.049):
        hull=[(-21,11,0,.66,.44),(-16,5,0,3.4,2.88),(-9,3,0,5.39,3.45),(8,3,0,5.47,3.58),(16,6,0,3.7,3.25),(22,12,0,.6,.49)]
        tube(hull,wood,W,6 if far else 12,sq=.67)
        line([(5,5,0),(14,15,0),(25,20,0),(34,19,0),(38,15,0)],.48,oak,W,n=5)
        rod((-5,3,0),(-5,22,0),.55,pitch,W,n=5)
        if not far:
            for s in (-1,1):
                for y,c in [(0,copper),(2.4,brass),(-1.3,pitch)]:
                    line([(x,h+y,s*(w+.09)) for x,h,z,w,r in hull],.42,c,W)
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
                with at((38,15,0),(0,0,i*45)):gem((0,2.15,0),.54,lit)
            house((-8,6,0),0,ivory,plum,1.15)
            for s in (-1,1):
                with at((-4.5,18.8,s*.25)):
                    rows=[[(f*t,(-10+2*t)*v,1.42*sin(t*pi)*v) for t in np.linspace(0,1,6)] for f,v in [(8,0),(10,.3),(10,.76),(9,1)]]
                    skin(rows,'dd7655',F,both=True)
                    for row in rows:line(row,.16,oak,W,4)
            with at((-5,22,0),(0,0,-80)):banner((0,0,0),4,16,red)
        else:box((-11,21,0),(13,3,.5),red,F)
angles['dusk']=(95,12,(-18,25,-10,6,7))


def cog(p,r,w,n,c,light,spokes=False):
    with at(p,(90,0,0)):
        ring((0,0,0),r,w,w,c,n=12 if far else n*2,e=.33 if far else 0)
        if far:return
        for t in (-1,1):ring((0,t*w*.49,0),r,.28,.23,light,n=n*2,e=.76)
        for j in range(n):
            with yaw(j*360/n):
                box((0,0,r+w*.72),(r*2.9/n,w*.82,w*.91),c,M,.16)
                if spokes and j%3==0:box((0,0,r*.48),(w*.54,w*.61,r),c,M,.08)
                if j%2==0:box((0,0,r),(w*.37,w*1.22,w*.37),ink)
        if spokes:rod((0,-w,0),(0,w,0),w,c,n=12)

@site
def glimmer():
    am='9f5aff'; lilac='e7abff'; ice='65fff4'; pink='ff4f88'; shale='282343'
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
                    return (x,y,z)
                if far:
                    skin([[shell(t,a) for a in np.linspace(-pi/2,pi/2,6)] for t in np.linspace(.01,pi-.01,8)],shale,'basalt',both=True)
                    continue
                for inside in (True,False):
                    m=13
                    rows=[[shell(t,a,inside) for a in np.linspace(-pi/2,pi/2,N+1)] for t in np.linspace(.001,pi-.001,m+1)]
                    for j in range(m):
                        skin(rows[j:j+2],[shale,'39375b','3a3153'][j%3] if not inside else '3957a6','basalt',.18 if inside else 0,flip=not inside)
                for edge in (-1,1):
                    ts=np.linspace(0,pi,33)
                    def lip(t,k):
                        p=A(shell(t,edge*pi/2))
                        return p*k+[sin(t*16)*.83-1.4*sin(k*20),0,0]
                    for j,c in enumerate([shale,am,ice,'5067cc']):
                        a=[1,.95,.92,.88,.82]
                        skin([[lip(t,k) for k in a[j:j+2]] for t in ts],c,'ore',.26 if j!=2 else .96,both=True)
                    for i,t in enumerate(np.linspace(.25,2.88,19)):
                        p=lip(t,.89)
                        crystal(p,b.r.uniform(3,10),b.r.uniform(1.14,2.41),[am,'6130bd','3274dd'][i%3],ice,(edge*24,0,72+64*cos(t)),.47)
                for i in range(3):
                    a=.44*i-.52
                    line([A(shell(t,a+.05*sin(t*32)))*1.016 for t in np.linspace(.47+.24*i,2.1+.24*i,12)],.21,am,P,4,.55)
                for i in range(31):
                    t=b.r.uniform(.3,2.84);a=b.r.uniform(-1.46,1.46)
                    p=shell(t,a)
                    b.rock(p,(b.r.uniform(2.1,5.2),4.2,3.18),'obsidian',b.r.choice([shale,'424e78','372d64']),1)
                for i in range(7):
                    y=-36+i*11;r=sin(math.acos(-y/43))*(1-.18*y/43)
                    for j in range(5):
                        a=-72+j*36
                        with yaw(90-a):
                            block((0,y,23*r),(14*r,11,5*r+1))
        # running gear and the cut jewel
        for y in [10,68]:
            rod((-23,y,-8),(23,y,-8),1.74,brass,n=6)
            if not far:
                for j in range(19):
                    x=(j-9)*1.5
                    rod((x,y,-8),(x+.5,y,-8),2.14,wood,n=10)
                for s in (-1,1):
                    rod((13*s,y,-8),(13*s,y,8),1.47,brass,n=10)
                    cog((13*s,y,7),5,1.36,12,brass,ice,True)
                    if y==68:beam((13*s,y,-8),(0,68,1),.95,1.24,brass,M)
        rod((0,68,1),(0,55,1),.36,brass,n=5)
        if not far:
            for s in (-1,1):
                for y in (23.5,58.5):
                    rod((s*13.1,y,3),(s*13.1,y,18),.79,brass,n=6)
                    disc((s*13.1,y,16),2.37,3.5,brass,n=8)
                    disc((s*13.1,y,18),1.37,.64,ice,n=8,e=.62)
            # crystal terraces
            for i in range(5):
                r=17+i%2*2
                for s in (-1,1):
                    y=8+10*i
                    with yaw(s*(64+i*11),(0,y,-1)):
                        spin((0,0,r),[(2,-5),(7,-1),(7.39,.1)],'403381','obsidian',10)
                        ring((0,0,r),7.28,.58,.65,brass,n=10)
                        ring((0,-1,r),6.81,.35,.39,ice,n=10,e=1)
                        block((0,-1,r),(11,2,11))
                        for j in range(5):
                            x,z=point(j*137,3.76)[::2]
                            h=3.2+b.r.uniform(0,5)
                            spin((x,0,r+z),[(1.43,0),(1,h*.77),(.13,h)],['704ec2','a475de','71c9f0'][j%3],P,6,.25)
                            for k in (.53,):ring((x,h*k,r+z),1.25,.25,.42,ice,n=6,e=.92)
            # portico beneath the heart
            box((0,-2,0),(21,9,19),shale,'obsidian',.42,col=True)
            route((0,0,14.5),0,9,2.5,5,'726cb3','marble',brass,True,ice,True)
            for s in (-1,1):
                for j in range(9):
                    x=s*(9+j*1.6);z=12+6*sin(8*j)
                    h=2.5+j*.58
                    crystal((x,-.7,z),h,1.2+.07*j,am,ice,(14,j*67,-19*s),.57,True)
                for j in range(12):
                    x=s*b.r.uniform(6,22);z=b.r.uniform(14,23)
                    k=b.r.uniform(.49,1.8)
                    with at((x,0,z),k=k):
                        rod((0,-.6,0),(0,1.37,0),.33,lilac,P,.23,6,.29)
                        spin((0,1.3,0),[(1,-.12),(1.12,0),(.75,.66),(.27,.88)],ice if j%2 else pink,P,8,.82)
                        block((0,.77,0),(.8,1.73,.8))
                for z in (11,16):pole((s*5.4,0,z),2,ice,True)
    with piece('heart',(0,41,1),'y',-.23):
        spin((0,0,0),[(.08,-15),(9,1),(8,7),(3,11),(.7,15)],pink,P,6 if far else 9,.84)
        if not far:
            for i in range(9):
                with yaw(40*i):
                    line([(0,-14,.77),(0,1,9.11),(0,7,8.1),(0,11,3),(0,15,.66)],.24,honey,P,5,.98)
                    gem((0,1,9.34),1.57,honey,1)
                    crystal((0,-5,8),9,1.39,'cf2058','fff4b1',(16,0,0),.85)
            for y in (12,14):ring((0,y,0),3,.8,.74,brass,n=9)
    with piece('gear',(0,41,16),'z',.087):
        cog((0,0,0),16,2.67,24,brass,honey)
angles['glimmer']=(80,9,(1,25,-4,8,9))


@site
def wraith():
    bone='c9d6e1';slate='40445f';veil='777c99';void='100f24';violet='bf76ff';ghost='85ffe4'
    with piece():
        for j,(x,z) in enumerate([(0,40)]+[(s*21,d) for d in (18,-6,-30) for s in (-1,1)]):
            y=50+(1 if j==0 else 0)
            s=1 if x>=0 else -1
            with yaw((s*2 if j else 0),(x,0,z)):
                if far:
                    spin((0,0,0),[(12,-6),(7,39),(10,50)],slate,'slate',5)
                    spin((0,0,0),[(10,47),(6,63),(1,69)],bone,F,5,.22)
                    disc((0,57,6),4.9,2,void,n=3)
                    for a in (-1,1):beam((a*5,0,10),(a*2,45,8),.84,.9,ghost,P,e=.7)
                    continue
                # knife pleats and a widening parting down the front
                N=26
                def hem(i,y,r,sw):
                    a=sw+(360-2*sw)*i/N
                    x,t,z=point(a,r*(1+.094*(-1)**i),y)
                    return (x+.044*(50-y)*s,y,z-(50-y)*.055)
                pr=[(-7,12,29),(1,12,29),(4,11.8,27),(21,9,20),(38,6,9),(47,10,5),(48.2,7,2)]
                rows=[[hem(i,*p) for i in range(N+1)] for p in pr]
                skin(rows,slate,'slate',both=True)
                for k in (0,-1):
                    line([r[k] for r in rows],.69,bone,F)
                    line([(p[0],p[1],p[2]+.6) for p in [r[k] for r in rows]],.13,ghost,P,4,.9)
                for i in range(13):
                    a=40+i*280/12
                    with yaw(a,(1*s,0,-2.5)):block((0,6,11.25),(4.38,26,2.34))
                # cowl, nested lips around a deep blank recess
                with at((0,55,1),(8,0,0)):
                    def loop(w,h,z,dy):
                        return [(w*sin(t)*(1-.24*cos(t)),dy+h*cos(t)+2.45*max(0,cos(t))**16,z-1.41*cos(t)) for t in np.arange(12)*tau/12]
                    sh=[loop(*r) for r in [(.25,.4,-10,6),(6,8,-7,4),(8.8,11,-2,2),(8,10.6,5,2),(6.3,9,9,1),(5.6,8,8.9,1),(4.4,7,5,1),(.08,.1,2,1)]]
                    skin(sh[:5],bone,F,wrap=True,flip=True)
                    skin(sh[4:6],veil,F,wrap=True,flip=True)
                    skin(sh[5:],void,'obsidian',wrap=True,flip=True)
                    line(sh[5]+[sh[5][0]],.186,ghost,P,4,.53)
                for a in (-1,1):
                    # heavy patterned orphrey over the shoulders
                    line([(a*5,51,8),(a*8,47,8.4),(a*6,42,9),(a*3,39,8.25),(0,38,8)],.37,bone,F)
                    for t in (0,1,2):
                        line([(a*4,42,9.7),(a*6,40-t,9.3),(a*7.5,39-t,8.8)],.136,ghost,P,4,.5)
                    # twin, folded mourning bands and weighted hem
                    line([hem(1 if a>0 else N-1,*p) for p in pr[1:]],.29,veil,F)
                    line([hem(3 if a>0 else N-3,*p) for p in pr[1:]],.18,veil,F)
                    with yaw(a*64):
                        banner((0,44,10.8),3.4,14+j%3*5,veil,bone)
                        for k in range(3):
                            h=1+2.3*k
                            gem((0,h,12.4-.16*h),.81 if k==0 else .6,ghost,.73)
                    with yaw(a*125):
                        line([(0,43,10),(0,36,9),(0,32,7.5)],.31,bone,F)
                # shoulder pall, brooch, sleeves
                spin((0,0,0),[(10.65,43),(11.5,47),(6.35,49.04)],veil,F,10)
                ring((0,43,0),10.6,.67,.77,bone,n=10)
                gem((0,45,10.7),3.48,bone,0)
                gem((0,45,11.5),1.91,ghost,.82)
                for side in (-1,1):
                    a=side
                    if j and a==-s:
                        seq=[(7*a,47,0,4.4),(10*a,39,5,4),(13*a,47,6,3.2),(12*a,51,4,2)]
                    else:
                        h=8 if j else 17
                        seq=[(7*a,47,0,4.3),(11*a,36,2,4),(10*a,34,h,5.3),(9*a,37,h+2,3)]
                    tube(seq,veil,F,8)
                    p=A(seq[-1][:3]);q=norm(p-A(seq[-2][:3]))
                    rod(p-1.25*q,p,3.73,bone,F,n=8)
                    rod(p,p+q*2,2,void,n=8)
                    if j==0:continue
                    line([(-s*4,44,10),(a*6,32,10),(a*10,35,9)],.16,bone,M,4)
                if j==0:
                    switch(0,-1,0,3.6,4,6.6,4,veil,'slate',bone,ghost)
                    box((-2.25,15.62,-6.37),(8.9,.76,3.55),slate,'slate',.14,col=True)
                    for a in (-1,1):
                        for z in (-4.54,2.55):
                            box((a*6.62,6.4,z),(.46,19,.46),veil,'slate',.045,col=True)
                            for k in range(1,5):
                                y=4*k
                                beam((a*6.62,y-2.63,z),(a*3.37,y-.31,z),.29,.36,veil,M)
                    for j in range(5):
                        with at((-.2-j*.93,16,-7)):
                            spin((0,0,0),[(.35,0),(.26,1.56+j*.47)],bone,n=6)
                            gem((0,1.92+j*.47,0),.52,violet)
                    for a in (-1,1):
                        pole((a*5,0,9),2,ghost,True)
                        pole((a*4,0,-5),2,violet,True)
                        for k in range(5):
                            with at((a*(6.6+.72*k),0,11-k*.53)):
                                h=1+sin(k*5)**2
                                spin((0,0,0),[(.48,-.44),(.38,h)],bone,n=7)
                                gem((0,h+.39,0),.53,violet,1)
                else:
                    for k in range(5):
                        t=point(137*k,5,.5)
                        spin(t,[(.58,-1),(.39,2)],bone,n=6)
                        gem(A(t)+[0,2.5,0],.76,violet)
        for s in (-1,1):
            box((s*9.1,51.47,-6),(2.35,3.9,69),slate,M,.35)
        rod((-9,38,60),(9,38,60),.63,bone,n=5)
    with piece('hearse',(0,54,-6),'z',.44,.032):
        box((0,1,0),(21,2.5,64),veil,M,.51)
        box((0,16,0),(21,2,64),slate,M,.54)
        if far:
            box((0,8,0),(15,13,53),violet,P,e=.56)
        if not far:
            for s in (-1,1):
                for y in [2,15]:
                    box((s*10.1,y,0),(.53,.67,64),bone)
                    box((0,y,s*31.7),(20,.67,.53),bone)
                for z in range(-30,31,6):
                    box((s*9.5,8.5,z),(.64,13,.61),bone,M,.1)
                    gem((s*9.5,11,z),1.52,ghost,.56)
                    if z!=30:
                        b.box((s*9.4,8.5,z+3),(.14,12,5.89),'glassdark','928ace',kind='g')
                        beam((s*9.63,2,z),(s*9.63,12,z+6),.27,.23,veil,M)
                for x in [-9,-5,5,9]:
                    box((x,8.5,s*30),(.74,13,.74),bone,M,.12)
                for i in range(6):
                    with yaw(s*90,(s*10.77,7.1,-27+10*i)):banner((0,0,0),3.1,4.6,slate,bone)
            for y in (0,17):box((0,y,0),(18,.47,60),bone,M,.08)
            for s in (-1,1):
                beam((s*9,17,-30),(s*9,17,30),.6,.38,violet,P,e=.86)
                for z in (-30,30):
                    spin((s*9,17,z),[(.94,0),(.66,1.7),(.07,3.2)],bone,n=8)
                    gem((s*9,20,z),.79,violet)
            for j in range(8):
                with yaw(j*45):
                    line([(0,15,.44),(0,12,4),(0,6,6),(0,2,1)],.23,bone,M,5)
        spin((0,8,0),[(1,-6),(6,-2),(4,4),(.7,7)],violet,P,6 if far else 16,1)
    with piece('lantern',(0,38,60),'z',.73,.13):
        rod((0,0,0),(0,-6,0),.32,bone,n=4)
        spin((0,0,0),[(1,-18),(5,-13),(4,-7),(1,-5)],ghost,P,6 if far else 10,.86)
        if not far:
            for i in range(10):
                with yaw(36*i):
                    line([(0,-19,0),(0,-13,5.45),(0,-7,4.55),(0,-4,0)],.32,slate)
            for y,r in [(-14,5.22),(-7,4.86)]:ring((0,y,0),r,.81,.72,bone,n=10)
angles['wraith']=(73,34,(0,58,0,8,41))


def lantern(q,k,j):
    # Vary profile and the number of facets, retain a dark cap between rows.
    with at(q,(0,0,(j%5-2)*3),k):
        n=[4,5,4,6,4][j%5]
        c=[lit,'ff6528','ffe490','ff8943','ffc566','ffcca3','7af8ff'][j%7]
        r=[.85,.97,1,.82,1][j%5]
        prof=[[(.61,-1),(1,1)],[(.86,-1),(.86,1)],[(.2,-1.35),(1,.34),(.74,.82)],[(.4,-1.03),(.92,-.52),(.92,.54),(.41,1.12)],[(1,-1),(.7,1)]][j%5]
        spin((0,0,0),prof,c,P,n,.68+.09*(j%3),False)
        for y,d in [(-1,-1),(1,1)]:
            a=prof[0 if y<0 else -1]
            rr=a[0]+.26
            spin((0,0,0),[(rr,a[1]-.08*d),(.17,a[1]+d*(.48 if y>0 else .27))][::d],ink if j%3 else wood,n=n,cap=False)
        if j%3==0:
            for i in (-1,1):
                box((i*.69,0,.45),(.14,2.21,.15),brass)
        if j%10==0:ring((0,1.66,0),.44,.18,.14,brass,n=6,vertical=True)

@site
def last():
    copper='b14d32'; teal='18405a'
    with piece():
        n=7 if far else 24
        spin((0,0,0),[(15,-7),(15,2),(6,82),(6,84)],teal,'brushed',n)
        if far:
            for i in range(7):
                y=5+i*12;r=18-y*.114
                spin((0,y,0),[(r,-3),(r-.5,3)],lit if i%2 else honey,P,7,.83,False)
        else:
            for j in range(12):
                with yaw(j*30):
                    block((0,3,10),(7.7,20,9))
                    beam((0,0,15),(0,83,5.93),1.42,1.6,copper,M,.19)
            for j in range(16):
                y=3.1+j*5.02;r=15.36-y*.112
                ring((0,y+2.41,0),r+.74,2.38,.45,brass if j%4==0 else ink,n=24)
                N=int(21-j*.78)
                for i in range(N):
                    with yaw(i*360/N+j*18):
                        k=b.r.uniform(.91,1.75)
                        lantern((0,y, r+1.06),k,(i*3+j*11)%53)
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
                b.poly(verts,[(0,1,3,2),(4,6,7,5),(0,4,6,2),(1,3,7,5),(2,3,7,6),(0,1,5,4)],W,oak)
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
                    block((0,h*.5,16.56),(1.73,h,1.71))
                    for a in (.25,h):ring((0,a,16.56),.91,.22,.16,brass,n=6)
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
                if not far:gem((0,110,10),1.57,honey)
    with piece('lenses',(0,93,0),'y',.115):
        if far:ring((0,0,0),10,2,8,sky,n=8,e=.65)
        else:
            for y in (-4,4):ring((0,y,0),11,1.24,.85,brass,n=24)
            for j in range(8):
                with yaw(j*45):
                    ring((0,0,11),3.69,.71,1.55,copper,n=12,vertical=True)
                    oval((0,0,11),(3.51,3.5,1.55),sky,P,10,.82,True)
    with piece('mirrors',(0,100,0),'y',-.096):
        for s in (-1,1):
            with yaw(90*s):
                beam((0,-1.35,8),(0,3,29),1.86,1.64,brass,M,.24)
                with at((0,3,29),(0,90,-16)):
                    disc((0,0,0),5.73,1.7,sky if far else teal,n=5 if far else 12,e=.6 if far else 0)
                    if not far:
                        disc((0,0,0),4.9,1.92,'b6fbff',M,n=12,e=.56)
                        ring((0,0,0),5.13,.44,2,brass,n=12,vertical=True)
angles['last']=(110,18,(-19,28,-6,6,17))


@site
def bells():
    chalk='fff3d6'; strata='b6c6ca'; turf='789840'; glaze='265cb0'; bronze='b87035'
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
                        spin((0,0,r),[(5,-6),(4,h*.55),(2.68,h)],chalk if j%3 else strata,'cliff',6)
                        block((0,(h-6)/2,r),(6,h+6,6.39))
                        spin((0,h,r),[(3,-.7),(2.81,.5),(1.9,1.23)],turf,'grass',6)
        N=8 if far else 18
        for j in range(N):
            a=-pi*.5+(j+.5)*pi/N
            p=span(a)
            with at(p,(0,0,-degrees(atan2(32*sin(a),39*cos(a))))):
                w=tau*39*.55/N
                box((0,0,0),(w,18,18),chalk,'cliff',.78,col=True,t=1.18)
                if far:continue
                box((0,9,0),(w*1.33,2.15,18.54),turf,'grass',.6,col=True)
                box((0,-3,0),(w,1.84,18.75),strata,'cliff')
                box((0,-8,0),(w*.92,2.62,15),bronze,'brushed')
                for s in [-1,1]:
                    box((0,3,s*9),(w*.84,11+3*sin(4*j),2.3),chalk,'cliff',.62)
                    with at((0,7,s*10)):disc((0,0,0),1.15,1.64,glaze,n=8)
                    gem((0,7,s*10.93),.94,honey)
                    for k in range(2):
                        b.rock((w*(k-.5)*.51,9.8,s*6),(2.6,1.6,3.5),'grass','93ac4f',1)
        # two staggered ranks, a third row of votive bells at the front
        for i,(x,z,h,r) in enumerate([(0,0,37,8.74),(-16,0,32,5.7),(16,0,31,5.47),(-24,0,24,2.3),(24,0,23,2.7),(-11.5,8,23,3.17),(11.5,8,22,3.06),(-20,7,18,1.75),(20,7,16,1.36),(-9.7,-7.4,17,1.82),(9.7,-7.4,16,1.22),(-6,11,15,.71),(6,11,14,.29)]):
            top=50-x*x*.014 if i<11 else 40
            if i>=11 and not far:beam((x,40,11),(x,44,5),.52,.52,bronze,M)
            if not far or i<7:
                rod((x,h-.16,z),(x,top,z),min(.44,r*.17),ink,n=4)
                if not far:
                    ring((x,h+.84,z),.79,.28,.55,bronze,n=8,vertical=True)
                    for y in np.arange(h+2,top-4,4):gem((x,y,z),.58,honey)
                if i in (0,2):
                    with piece('tenor' if i==0 else 'alto',(x,h,z),'x',.85 if i==0 else 1.14,.2 if i==0 else .27):
                        bell(r,bronze if i==0 else glaze,glaze if i==0 else brass,sky,18 if i==0 else 14)
                else:
                    with at((x,h,z)):bell(r,glaze if i%2 else bronze,brass,honey,9 if i<8 else 6)
        house((-36,.04,14),0,'fff3c9',glaze,1.87)
        if not far:
            house((-43,0,13),-23,ivory,glaze,1.17)
            for x in (-41,-31):
                pole((x,0,19),2,lit,True)
                for i in range(6):
                    b.rock((x+sin(i*9),.13,20+i*1.33),(1.4,.92,1.61),'grass',turf,1)
                    for j in range(3):b.rock((x+sin(i*9)+sin(j*7),.96,20+i*1.28),(.32,.26,.34),F,ivory if j else lit,1)
            for x in (29,48):pole((x,0,25),2.32,lit,True)
            for i in range(9):
                x=-12+i*3
                y=42-8*sin(pi*i/8)
                rod((x,45,8),(x,y,8),.12,bronze,n=5)
                gem((x,y,8),1.52,glaze,0)
                gem((x,y,8.36),.78,sky,.94)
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
                for y in range(6,37,6):beam((x,y-6,8),(x,y,21),.78,1,wood,W)
            box((31,35.53,12.97),(4,.94,6.04),oak,W,.09,col=True)
            for s in (-1,1):
                beam((31+s*1.94,37,16),(31+s*1.94,37,10),.22,.28,bronze,M,col=True)
        switch(39,20,0,3.92,6,12,6,chalk,S,bronze,sky)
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
                            gem((2,6,s*.57),2,sky,.95)
angles['bells']=(75,9,(-28,31,-34,5,12))

if __name__=='__main__':build()




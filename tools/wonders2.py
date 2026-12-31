"""The second ten. Blender --python wonders2.py [-- [site ...] --shots=hero,foot,night,far --quick --review]"""
import os,sys,math,runpy,contextlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import B,np,GAME,norm,stairs
import bpy,mathutils
from math import sin,cos,tau,pi,radians as rad,degrees as deg,atan2,sqrt,hypot
from PIL import Image,ImageDraw
A=np.array
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out=os.path.join(GAME,'..','pictures')
P='paint'; W='planks'; S='flagstone'; M='brushed'; G='gold'; F='fabric'; R='cliff'
ink='27243d'; plum='562d46'; oak='ca7950'; maple='fcb36a'; gold='ffba52'; cream='ffe6b1'; flame='ffac42'; teal='168b8b'; sea='12435a'; red='ca3941'; jade='62ad68'; moss='296c57'; slate='545675'
sites={}
def site(h,width,az,foot):
    def add(fn): sites[fn.__name__]=(fn,h,width,az,foot);return fn
    return add
def at(*a,**kw):return b.at(*a,**kw)
def yaw(a,p=(0,0,0)):return at(p,(0,a,0))
def pol(a,r,y=0):return A([r*sin(rad(a)),y,r*cos(rad(a))])
@contextlib.contextmanager
def part(id='',p=(0,0,0)):
    global b
    old=b
    if id not in parts:parts[id]=(B(273+len(parts)),p)
    b=parts[id][0]
    with b.far() if far else contextlib.nullcontext(): yield
    b=old
def solid():return b.collide(not far)
def box(p,s,c,l=P,v=0,e=0,col=False,t=1):
    b.box(p,s,l,c,0 if far else v,emit=e,taper=t)
    if col and not far:b.colbox(p,s)
def beam(p,q,w,d,c,l=W,v=0,col=False):
    u=A(q)-p
    with at(A(p)+u*.5,(-deg(atan2(u[1],hypot(u[0],u[2]))),deg(atan2(u[0],u[2])),0)):
        box((0,0,0),(w,d,np.linalg.norm(u)),c,l,v,col=col)
def rod(p,q,r,c,l=M,n=8,t=None,e=0,cap=True):
    b.cyl(p,q,r,t,l,c,n,False,emit=e,cap=cap)
def spin(p,prof,c,l=M,n=20,e=0,cap=True,smooth=False):
    b.lathe(prof,l,c,n,p,smooth,emit=e,cap=cap)
def tube(seq,c,l=M,n=8,e=0,cap=True,smooth=False,sq=1,tints=None):
    b.loft([(p[:3],p[3],p[-1]) for p in seq],l,c,n,smooth,emit=e,cap=cap,sq=sq,tints=tints)
    d=b.cur['s'][-1];p=d['p'][:2*n]
    mid=(b.M@np.r_[.5*(A(seq[0][:3])+seq[1][:3]),1])[:3]
    if (np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])*(p.mean(1)-mid)).sum()<0:
        m=2*n*(len(seq)-1)
        for k,v in d.items():
            d[k]=v.copy();d[k][:m]=v[:m,::-1]
        if not smooth:d['n'][:m]*=-1
def line(ps,r,c,l=M,n=6,e=0):
    tube([(*p,r) for p in ps],c,l,n,e,False)
def oval(p,s,c,l=P,n=10,e=0,smooth=False):
    x,y,z=p;a,h,d=s
    tube([(x,y+h*i,z,a*j,d*j) for i,j in [(-1,.15),(-.73,.7),(-.16,1),(.42,.93),(.84,.6),(1,.14)]],c,l,n,e,smooth=smooth)
def rim(p,r,w,h,c,l=M,n=24,e=0,vert=False):
    with at(p,(90 if vert else 0,0,0)):
        V=[pol(i*360/n,r+a*w/2,d*h/2) for a,d in [(1,-1),(1,1),(-1,1),(-1,-1)] for i in range(n)]
        b.poly(V,[(j*n+i,j*n+(i+1)%n,((j+1)%4)*n+(i+1)%n,((j+1)%4)*n+i) for j in range(4) for i in range(n)],l,c,emit=e,orient=False)
def disk(p,r,h,c,l=M,n=16,e=0):
    x,y,z=p;rod((x,y,z-h/2),(x,y,z+h/2),r,c,l,n,e=e)
def jewel(p,s,c=flame,e=.8):
    with at(p,(0,0,45)):box((0,0,0),(s,s,s*.5),c,P,0,e)
def lamp(p,k=1,mark=True):
    with at(p,k=k):
        spin((0,0,0),[(.28,-.45),(.34,-.31),(.25,-.25),(.25,.26),(.37,.29),(.13,.52),(.06,.59)],ink,M,8)
        rod((0,-.24,0),(0,.25,0),.29,flame,P,8,e=1)
        for i in range(4):
            with yaw(i*90),b.detail():box((0,0,.287),(.053,.58,.05),gold,G)
        if mark:b.mark('warm',(0,0,.35))
def door(p,k=1):
    with at(p,k=k):
        for z,w,c in [(0,1.31,ink),(.15,1.17,gold),(.21,1,sea)]:
            with at((0,0,z)):b.extr([(-w,0),(w,0)]+[(w*cos(i*pi/10),2.06+w*sin(i*pi/10)) for i in range(11)],.28,W if c==sea else M,c)
        for i in range(-3,4):box((i*.26,1,.37),(.235,1.98,.085),teal,W,.02)
        disk((0,2.22,.4),.59, .17,ink);disk((0,2.22,.51),.49,.08,flame,P,e=.88)
        for a in (0,90):
            with at((0,2.22,.57),(0,0,a)):box((0,0,0),(.079,1,.07),gold,G)
        for y in (.4,1.72):box((-.55,y,.44),(.94,.14,.1),ink,M,.025)
        oval((.66,1.1,.53),(.115,.115,.115),gold,G,7)
        b.mark('warm',(0,2.21,1))
def stones(p,k,c=slate,count=8):
    with at(p,k=k),solid():
        for j in range(count):
            a=b.r.uniform(0,6.28);r=b.r.uniform(.25,1)
            b.rock((r*cos(a),0,r*sin(a)),b.r.uniform(.14,.53,3),R,c,1)
def ivy(p,h,n=3):
    x,y,z=p
    for i in range(n):
        u=x+i*.4;d=h*b.r.uniform(.45,1.07)
        tube([(u,y,z,.25),(u+.14,y-d*.4,z+.29,.19),(u-.1,y-d,z+.34,.025)],moss,'mossrock',5)
        for j in range(int(d*.9)):
            with at((u+.09,y-j*1.02,z+.44),(0,0,(-1)**j*31)):
                b.rock((0,0,0),(.27,.49,.15),F,[jade,'96be47',moss][j%3],1)
def footing(p,r,c,l=R):
    x,y,z=p
    with solid():rod((x,-4.1,z),p,r*1.15,c,l,10,r)

@site(21,35,-15,(3,16,-2,5,5))
def teapot():
    blue='137e88'; light='38c8bb'
    with at((1,6,0),(0,0,76)):
        with solid():
            spin((0,0,0),[(5,-7),(6,-5),(8,-1),(7,3),(4.8,6)] if far else [(4.7,-7.4),(5.6,-7.1),(5.7,-6.4),(5.27,-6.1),(6.87,-4.5),(7.86,-2),(8,0),(7.67,2),(6.71,3.8),(4.73,5.48),(4.6,6.22)],blue,P,10 if far else 36,smooth=True)
        for y,r in [(-6.8,5.73),(5.94,4.92)]:
            spin((0,y,0),[(r,-.29),(r+.15,0),(r,.33)],gold,M,8 if far else 36)
        handle=[(5,-4.7,0,1.35),(9,-6.7,0,1.18),(12,-6,0,1),(14,-3.7,0,.95),(14,0,0,.9),(12,3,0,.99),(9,3.5,0,1.1),(6,2,0,1.6)]
        tube(handle,light,P,5 if far else 16,smooth=True)
        # Comma spout, coming to rest nose down
        sp=[(-4,3,0,3.5),(-6.4,5,0,3.1),(-5.8,8,0,2.3),(-2.77,11,0,1.7),(-3.49,13,0,1.49),(-7.8,16,0,1.89),(-8.4,16.5,0,2.14)]
        with solid():tube(sp,blue,P,7 if far else 24,smooth=True)
        if not far:
            tube(sp[-2:]+[(-8.66,16.84,0,2)],gold,M,26,cap=False)
            rod((-8.4,16.54,0),(-8.65,16.83,0),1.85,ink,n=24)
            for y,r in [(-4.46,6.95),(-4.14,7.14),(3.7,6.87),(4.01,6.56),(-.2,8.03)]:
                rim((0,y,0),r,.11,.135,gold,G,40)
            for a in range(0,360,45):
                with yaw(a):
                    for i in range(5):
                        with at((0,0,7.98),(0,0,i*72)):
                            oval((0,.93,-.03),(.45,.78,.17),cream if a%90 else 'ff7961',P,6)
                    disk((0,0,8.13),.42,.2,gold,G,10,e=.28)
            for q in (handle[:2],handle[-2:]):
                tube([(*p[:3],p[3]+.08) for p in q],gold,M,16)
            rim((0,6.36,0),4.34,.31,.25,sea,M,32)
            spin((0,6.18,0),[(4.45,0),(4.42,.14)],ink,P,32)
    footing((1,1.3,0),5,sea,P)
    with at((-4,3.15,6),(28,-32,-23)):
        with solid():spin((0,0,0),[(5,-.45),(5,.19),(3,.98),(.8,1.3)],light,P,9 if far else 32)
        if not far:
            rim((0,0,0),5,.29,.48,gold,M,36)
            spin((0,0,0),[(1,1.22),(.7,1.69),(1.33,2.25),(1.19,2.83),(.48,3)],red,P,24)
            for r,y in [(3.8,.68),(3.55,.79),(1.14,1.35)]:rim((0,y,0),r,.18,.15,cream,P,26)
    tube([(3.7,10,3,.65),(3.7,14.5,3,.63),(4.2,15,3,.61),(5.2,15,3,.6),(5.6,15.6,3,.61),(5.6,18.4,3,.6)],ink,M,5 if far else 14)
    spin((5.6,18,3),[(1.18,.1),(1.15,.4),(.29,1.16)],red,M,8 if far else 16)
    if far:
        rod((-15,1,0),(-8,1,7),1.8,jade,F,6)
        with at((1,6,0),(0,0,76)):spin((0,6.27,0),[(4.28,0),(4.28,.09)],ink,P,10)
        return
    rod((5.6,17.85,3),(5.6,18.11,3),.72,flame,M,14,e=.79)
    for y in (16,17.61):rim((5.6,y,3),.63,.16,.21,gold,G,16)
    box((1.45,2.48,7.15),(4.3,4.72,1.97),plum,W,.34,col=True)
    door((1.45,.78,8.12),1.15)
    stairs(b,(1.45,0,10.1),0,3.5,.78,1.93,4,S,'bf947b')
    for i in (-1,1):
        beam((1.45,5.95,8.57),(1.45+2.58*i,4.3,8.57),1.68,.39,red,'shingle',.09)
    lamp((3.12,3,8.5),.87)
    for i in range(14):
        x=-16+i*.65;z=-1+i*.86
        with solid():b.rock((x,.8,z),(2,1.77,1.9),'mossrock',moss if i%2 else jade,2)
        for j in range(6):
            with at((x+b.r.uniform(-1,1),1.9,z+b.r.uniform(-1,1)),(24,j*61,33)):
                tube([(0,0,0,.08),(0,.76,0,.56,.15),(0,1.68,0,.02)],['93bc49',jade,'36a786'][j%3],F,5)
    with at((4.7,.08,7.4)):
        box((0,.26,0),(1.65,.55,1),maple,W,.09,col=True)
        for x in (-.4,.4):
            spin((x,.56,0),[(.14,0),(.21,.28),(.22,.32)],cream,P,10)
            rim((x+.22,.75,0),.092,.04,.052,gold,G,8,vert=True)
            rod((x,.874,0),(x,.893,0),.18,plum,P,10)


@site(32,37,14,(-4,14,0,10,0))
def mirror():
    indigo='16225a';moon='ffdd87';aqua='59dded'
    with solid():spin((0,0,0),[(2.3,-4.2),(1.62,2),(1.12,6),(3,10)],plum,M,7 if far else 20)
    for y,r in [(1.4,2),(6,1.62),(8.5,3.4)]:
        spin((0,y,0),[(r*.75,-.58),(r,.05),(r*.97,.32),(r*.71,.59)],gold,M,6 if far else 16)
    with at((0,20,0),(0,0,-5),(1,1.22,1)):
        with solid():disk((0,0,0),9.68,1.3,sea,M,12 if far else 48)
        disk((0,0,.68),8.78,.23,indigo,'glassdark',14 if far else 48,.17)
        rim((0,0,0),9.33,1,1.79,gold,M,14 if far else 48,vert=True)
        with at((-2.6,2.52,.93),(0,0,-18),(1,.82,1)):
            # sculpted crescent
            m=5 if far else 18
            for i in range(m):
                def pt(j,r):
                    a=pi*j/m
                    return (1.5-r*sin(a),3.32*cos(a))
                q=[pt(i,4.6),pt(i+1,4.6),pt(i+1,2),pt(i,2)]
                if i==0:q.pop()
                if i==m-1:q.pop(1)
                b.extr(q,.35,P,moon,emit=1.13)
        if far:
            for s in (-1,1):
                # Invert the oval frame so both braces meet the vertical shaft.
                with at(r=(0,0,0),k=(1,1/1.22,1)),at(r=(0,0,5)):
                    line([(s*.59,-16.8,0),(s*5.8,-13.55,0),(s*8.5,-10,0),(s*8,-5,0)],.61,gold,M,6)
            return
        for z in (-1,1):
            for r,d,w,c in [(8.75,1,.22,cream),(9.3,.96,.8,plum),(9.85,.79,.34,gold)]:
                rim((0,0,z*d),r,w,.26,c,M,48,vert=True)
            for i in range(32):
                with at((0,0,0),(0,0,i*11.25)):
                    jewel((0,9.3,z*1.14),.47 if i%4 else .84,aqua if i%4==0 else gold,.48 if i%4==0 else 0)
                    if i%4==0:
                        with at((0,9,z*1.18),(0,0,45)):box((0,0,0),(1.53,1.53,.39),teal,M,.095)
                        jewel((0,9.09,z*1.41),1,gold,.28)
        for i in range(95):
            x,y=b.r.uniform(-8.5,8.5,2)
            if hypot(x,y)>8.3 or hypot(x+3,y-2.52)<3.35:continue
            r=b.r.uniform(.06,.27)
            jewel((x,y,.86),r,cream if i%3 else aqua,1)
            if i%3==0:box((x,y,.86),(.063,r*3,.084),aqua,P,e=.8)
        for i in range(3):
            for j in range(7):
                x=(j-3)*1.8+i*.7-.84
                y=-2-i*1.38+sin(j*2+i)
                if hypot(x,y)>7.9:continue
                with at((x,y,.89+.124*i)):
                    b.extr([(-1.61,-1.35),(.1,1.5),(1.58,-1.35)],.14,P,['4255ae','297aaa','133565'][i],emit=.28)
                    b.extr([(-.53,.53),(.1,1.5),(.58,.55),(.11,.76)],.18,P,aqua,emit=.46)
        for x,y in ((3.2,3.4),(1,-5),(-5,.17)):
            for j in range(3):box((x+j*.56,y+j*.26,1.18),(3-j*.81,.123,.14),aqua,P,.03,.52)
        for path in [[(1.1,.45),(2.23,1.33),(2,2.64),(4.93,4.52),(5.12,5.87),(6.26,6.29)],[(1.1,.45),(-1,.11),(-2,.69),(-4,-.23),(-5,.16),(-8.8,-1.34)],[(1.1,.45),(.43,-2.1),(1.84,-3.68),(1.72,-5.67),(3.4,-8.21)]]:
            line([(x,y,1.42) for x,y in path],.155,ink,P)
            line([(x+.09,y,1.54) for x,y in path],.047,aqua,P,5,.98)
        for a in range(0,360,30):
            with at((0,0,0),(0,0,a)):
                tube([(0,.1,-.7,.15),(0,5,-.83,.92,.21),(0,8.8,-.7,.14)],teal,M)
        disk((0,0,-1),2,.61,gold,G,20)
    for s in (-1,1):
        with at(k=(s,1,1)):
            tube([(1,3,0,.5),(2.8,5,0,.61),(5.8,6.45,0,.66),(8.6,10,0,.49),(8.02,14,0,.28)],gold,M,12)
            for j in range(3):
                with at((3.77+j*1.62,3.78+j*1.05,.11)):
                    rod((0,0,0),(0,[2.42,1.54,2.19][j],0),.082,gold,G,5)
                    jewel((0,0,0),.61,aqua,.88)
            stones((2,.21,0),2.6,slate,13)
            box((1.72,.34,2.62),(2.63,.82,1.76),slate,S,.18,col=True)
            lamp((1.14,1.34,2.66))
            for i in range(8):
                x=1.69+i%4*.32;z=2.34+i//4*.49;h=b.r.uniform(.14,.62)
                rod((x,.73,z),(x,.8+h,z),.118,cream,P)
                oval((x,.94+h,z),(.07,.178,.07),flame,P,5,1.3)
            for j in range(4):
                with yaw(j*38,(1+j*.35,.18,3.9)):
                    box((0,0,0),(.43,.29,.59),red if j%2 else teal,F,.056)
                    box((0,0,0),(.11,.31,.62),gold,F)


def center():
    # Only the stationary mesh changes frame. Child meshes keep their local pivots.
    global delta
    pts=np.concatenate([d['p'].reshape(-1,3)+p for obj,p in parts.values()
                        for g in (obj.k,obj.detv) for ds in g.values() for d in ds])
    delta=-.5*(pts.min(0)+pts.max(0));delta[1]=0
    root=parts[''][0]
    for g in (root.k,root.detv,root.farv):
        for ds in g.values():
            for d in ds:d['p']=d['p']+delta
    root.col=[v+delta for v in root.col]
    root.anchor={k:(v+delta).tolist() for k,v in root.anchor.items()}
    for key,(obj,p) in parts.items():
        if key:
            parts[key]=(obj,p+delta)
            print('Pivot',key,p+delta,flush=True)
def preview(shots,site):
    fn,h,width,ang,foot=sites[site]
    argv=sys.argv;sys.argv=['preview.py','--']
    mod=runpy.run_path(os.path.join(os.path.dirname(__file__),'preview.py'))
    sys.argv=argv
    sc=bpy.context.scene;sc.cycles.samples=2 if quick else 4
    sc.cycles.max_bounces=2;sc.render.threads_mode='AUTO'
    sc.view_settings.look='AgX - Medium High Contrast'
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    objects=[]
    for key,(obj,p) in parts.items():
        bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models',name(key)+'.glb'))
        for o in bpy.context.selected_objects:
            if o.type!='MESH':continue
            base=o.name.split('.')[0]
            if base=='col':o.hide_render=True;continue
            o.location=(p[0],-p[2],p[1])
            mod['opt'].update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
            for slot in o.material_slots:slot.material=mod['material']('s')
            objects.append((o,base=='far'))
    bpy.ops.mesh.primitive_plane_add(size=5000)
    mat=bpy.data.materials.new('field');mat.use_nodes=True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.1,.137,.117,1)
    bpy.context.object.data.materials.append(mat)
    sky=bpy.data.worlds.new('sky');sky.use_nodes=True;sc.world=sky
    sun=bpy.data.lights.new('sun','SUN');sun.angle=.08
    light=bpy.data.objects.new('sun',sun);sc.collection.objects.link(light);light.rotation_euler=(rad(42),0,rad(-33))
    cam=bpy.data.cameras.new('camera');co=bpy.data.objects.new('camera',cam);sc.collection.objects.link(co);sc.camera=co
    for v in shots:
        night='night' in v;lod='far' in v
        for o,f in objects:o.hide_render=f!=lod
        sky.node_tree.nodes['Background'].inputs[0].default_value=(.038,.055,.14,1) if night else (.42,.6,.86,1)
        sun.energy=.43 if night else 3.65;sun.color=(.55,.69,1) if night else (1,.92,.8)
        sc.render.resolution_x=sc.render.resolution_y=320 if quick else 512
        d={'back':ang+158,'side':ang+86,'front':0,'night':ang-23}.get(v,ang)
        if v=='foot':
            x,z,xx,yy,zz=foot;co.location=(x+delta[0],-z-delta[2],1.7);target=(xx+delta[0],-zz-delta[2],yy);cam.lens=20
        else:
            r=200 if v=='200m' else 1000 if lod else 80
            x,y,z=pol(d,r,1.7 if r>80 else h*(.74 if v in ('hero','back') else .42))
            co.location=(x,-z,y);target=(0,0,h*.49);cam.lens=36*r/width*(.89 if v in ('front','side','back') else 1)
            cam.clip_end=3000
        co.rotation_euler=(mathutils.Vector(target)-co.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.join(out,name('')+'_'+v+'.png')
        bpy.ops.render.render(write_still=True)
def sheet(shots,keys):
    for v in shots:
        w=320 if quick else 500
        n=min(len(keys),5 if quick else 5)
        page=Image.new('RGB',(n*w,((len(keys)+n-1)//n)*(w+22)),(20,23,33))
        draw=ImageDraw.Draw(page)
        for i,k in enumerate(keys):
            x=i%n*w;y=i//n*(w+22)
            with Image.open(os.path.join(out,'wo_'+k+'_'+v+'.png')) as im:page.paste(im.resize((w,w)),(x,y))
            draw.text((x+8,y+w+4),'wo_'+k+'   /   '+v,fill='#f5d69b')
        page.save(os.path.join(out,'sheet_'+v+'.png'))
def name(key):return 'wo_'+current+('_'+key if key else '')
quick='--quick' in args
def build():
    global current,b,parts,far
    shots=next((a.split('=')[1].split(',') for a in args if a.startswith('--shots=')),[])
    keys=[k for k in sites if k in args] or list(sites)
    for current in keys:
        parts={};b=None
        for far in (False,True):
            with part():sites[current][0]()
        center()
        pts=[];tot=np.zeros(3,int)
        for key,(obj,p) in parts.items():
            counts=[]
            for group in (obj.k,obj.detv,obj.farv):
                vc=[d for ds in group.values() for d in ds]
                counts.append(sum(len(d['p']) for d in vc))
                for d in vc:
                    assert d['u2'][...,0].min()>0
                    d['c'][...,:3]=np.minimum(d['c'][...,:3],.75)
                    if group is not obj.farv:pts.append(d['p'].reshape(-1,3)+p)
            a,d,f=counts;n=np.array([a+d,f,sum(len(q) for q in obj.col)]);tot+=n
            print('MODEL',name(key),*n,'detail',d,'anchors',obj.anchor,flush=True)
            if '--review' not in args and '--count' not in args:obj.save(name(key),0 if quick else 3.7,16)
        v=np.concatenate(pts);print('TOTAL',current,*tot,v.min(0).round(2),v.max(0).round(2),flush=True)
        assert 9000<=tot[0]<=33000 and tot[1]<2000 and tot[2] and v[:,1].min()<=-4, current
        assert len(parts[''][0].anchor)==2
        if shots and '--sheets' not in args:preview(shots,current)
    if shots:sheet(shots,list(sites) if '--all-sheets' in args else keys)


@site(30,37,16,(8,16,2,12,3))
def mask():
    stone='92b7ab';hi='bfd0af';shadow='41747b'
    with at((0,14,0),(0,0,-9)):
        def slab(x,y,w,h,d,c=stone,z=0):
            with solid():box((x,y,z),(w,h,d),c,'holystone',.79)
        slab(0,-8,16,16,9,stone)
        for s in (-1,1):
            beam((7*s,-5,4.1),(5*s,-14,4.23),1.46,1.14,shadow,'holystone',.28)
            beam((5*s,-9,4.6),(4*s,-14,4.6),.39,.34,gold,M,.07)
        jewel((0,5.96,6.41),1.45,teal,0)
        slab(0,-15,12,12,7,shadow)
        slab(-4.2,2.86,9,6,9,stone)
        slab(8.06,2.86,2.5,6,9,stone)
        slab(.18,9.65,18.85,8.22,10)
        slab(.18,13.4,15.7,3.7,8.9,hi)
        tube([(0,-5,5,.84,1),(0,-3.8,6,2,2.4),(0,-2.8,6,2.36,2.14),(0,5,4.1,1.08,1.2),(0,7,3.8,1,1)],hi,'holystone',6 if far else 12,sq=.55)
        for s in (-1,1):
            with at(k=(s,1,1)):
                beam((.08,5.65,5),(9.22,7.24,5),3.1,2.5,hi,'holystone',.54)
                beam((2,-1,4.51),(8.54,.08,4.32),2,2,stone,'holystone',.45)
                disk((9,-.42,0),2.56,3.4,shadow,'holystone',8 if far else 18)
                rim((9,-3,1.69),2.67,.53,.56,gold,M,9 if far else 22,vert=True)
                if far:continue
                disk((9,0,1.72),1.61,.42,gold,M,18);disk((9,0,2),1.14,.36,teal,M,14)
                jewel((9,0,2.3),1.06,flame)
                beam((1.13,4.68,5.64),(8.51,5.94,5.64),.52,.36,gold,M,.08)
                for i in range(4):
                    beam((3.58+i*1.25,-1.6+i*.22,4.68),(3.2+i*1.19,-3.2+i*.23,4.68),.61,.39,shadow,M)
                for i in range(4):jewel((2.6+i*1.65,10.24,5.03),.94,shadow,0)
                for i in range(6):
                    x=7.44+i*.28;h=b.r.uniform(6,14)
                    ivy((x,8.5+sin(i),4.82),h,1)
                ivy((6.34,0,5.25),10,3)
        line([(-7.97,3.56,4.69),(-6,2.22,4.94),(-4.12,1.96,5),(-2,2.66,5)],.48,ink,R,5 if far else 10)
        line([(-4.4,-6,4.51),(-1,-6.74,4.88),(1,-6.8,4.88),(4.37,-6,4.52)],.37,shadow,R)
        if not far:
            line([(-7.89,4.03,4.67),(-6,2.69,4.93),(-4,2.46,5),(-1.56,3.12,5)],.48,hi,'holystone',12)
            line([(-3.67,-6.6,4.53),(0,-7.6,4.94),(3.54,-6.72,4.53)],.56,hi,'holystone',10)
            for x in (-1.15,1.15):disk((x,-3.91,7.96),.48,.19,shadow,R,9)
            for i in range(9):
                b.rock((-8+i*2,15,1.6),(2.17,1.04,3.6),'mossrock',jade if i%3 else moss,2)
                if i in [0,1,3,6,7]:ivy((-8+i*2,14.9,4.72),5,3)
            for j in (-1,1):
                beam((-8.25,12.8,4.93*j),(8.25,12.8,4.93*j),.29,.48,gold,M)
                jewel((0,11.76,5.16*j),2.36,teal,0)
                jewel((0,11.76,5.53*j),1.23,flame,.85)
            for i in range(10):ivy((-7+i*1.6,13.6,-5.4),7,1)
    box((4,13.62,1.27),(6,.68,10.63),oak,W,.16,col=True)
    if far:return
    # Return stair from the west, on the open back
    for x in (-7,6):
        for z in ((-11,-6) if x<0 else (-9.07,-5.86)):
            beam((x,-4,z),(x,7 if x<0 else 14,z),.54,.58,plum,W,.1,True)
    for x in (-7,6):
        beam((x,1,-6),(x,6.76 if x<0 else 13.64,-11 if x<0 else -9.07),.33,.41,oak,W,.062)
    for x,y,z in [(-7,7,-8.55),(6,13.96,-5.71)]:
        box((x,y-.26,z),(3.13,.52,7.56),oak,W,.11,col=True)
    for j in range(2):
        z=-10+j*3;s=1-2*j
        stairs(b,(s*5.47,j*7,z),90*s,2.64,6.98,10.94,31,W,maple,False)
        for side in (-1,1):
            beam((5.57*s,7*j-.31,z+side*1.16),(-5.6*s,7*j+6.68,z+side*1.16),.26,.44,plum,W,.06)
            beam((5.57*s,7*j+1,z+side*1.26),(-5.6*s,7*j+8,z+side*1.26),.14,.14,gold,M)
            for k in range(6):rod((s*(5.47-k*2.19),j*7+k*1.396-.3,z+side*1.22),(s*(5.47-k*2.19),j*7+k*1.396+1,z+side*1.22),.091,plum,W,6)
    for i in range(11):box((1.25+i*.55,14.42,6.32),(.17,1.31,.21),plum,W,.04)
    box((4,15,6.32),(6.13,.21,.32),maple,W,.065,col=True)
    for x in (1.55,6.41):lamp((x,15.66,6.31),1.24)
    for i in range(6):
        with yaw(i*43,(-3+i,0,5.5)),solid():b.rock((0,.08,0),(.91,.69,.89),R,shadow,1)
    for x in (-7,7):stones((x,0,4.4),3,shadow,17)
    box((4.8,14.16,5.56),(1.42,.46,.61),maple,W,.1,col=True)
    with at((4.8,14.45,5.56),(0,24,0)):box((0,0,0),(.46,.11,.31),red,'leather',.02)


@site(38,45,18,(4,16,1,10,1))
def balloonwood():
    bark='773e42'
    with solid():
        tube([(-15,1,-1,1.8),(-11,1.96,-1,2),(-6,2,0,1.62),(4,2.82,0,1.26),(11,3,1,.94),(16,4.2,.45,.31)],bark,'bark',5 if far else 16)
        for i in range(5):
            with at((-12,1.51,-1),(i*72,0,0)):
                tube([(0,0,0,1.1),(-2,2,0,.76),(-3,4,0,.39),(-5,4.5,0,.14)],bark,'bark',3 if far else 9)
    if not far:
        footing((-12,.99,-1),1.96,bark,'bark')
        for i in range(8):
            x=-9+i*2.41;y=2.1+.062*x;z=x*.08
            with at((x,y,z),(41*sin(i*9),0,0)):
                tube([(0,0,0,.72),(1,2,0,.42),(3,3,0,.28),(4,5,1,.11)],bark,'bark',8)
                for j in range(3):b.rock((4+sin(2*j),4.67+j*.42,1+cos(j*2)),(1.51,1.07,1.58),'mossrock',[jade,moss,'acbd46'][j],1)
        for i in range(13):
            b.rock((-11+i*1.76,3.48+i*.033,-.66+i*.12),(1.51,.78,1.06),'mossrock',moss if i%3 else jade,1)
        for x in (-6,6):
            box((x,.42,3.42),(1.3,.93,1.39),oak,W,.09,col=True)
            for z in (3,3.84):box((x,.42,z),(1.39,.97,.12),plum,M)
            lamp((x,1.36,3.43))
        for j in range(5):
            with yaw(20*j,(6+j*.41,.14,4.6)):rim((0,0,0),.45,.16,.25,maple,F,12)
    with part('bob',(0,2,0)):
        for i in range(7):
            a=i*360/7+14
            x,y,z=pol(a,11,[15,21,27,29,24.6,27.8,17][i])
            r=[3.64,4.52,3.93,5.11,4.07,4.26,3.35][i]
            c=[red,'ee7339',teal,red,'90457b','ff9c35',teal][i]
            alt=[gold,cream,'8cdebd','ffd268','ff9364',red,cream][i]
            p=(x*.82,.065*x,.069*x)
            q=(x,y-r*2.13,z)
            rod(p,q,.11,oak,F,3 if far else 6,t=.066)
            with at((x,y,z),k=r):
                prof=[(.32,-1.32),(.96,-.28),(.94,.46),(.56,1.01),(.13,1.14)] if far else [(.27,-1.36),(.31,-1.11),(.69,-.69),(.94,-.34),(1,.09),(.94,.47),(.72,.83),(.39,1.08),(.108,1.14)]
                n=6 if far else 20
                spin((0,0,0),prof,c,F,n,.23,smooth=True)
                data=b.cur['s'][-1]
                for j in range(len(prof)-1):
                    for m in range(n):
                        if m%4 in (1,2):
                            k=2*(j*n+m)
                            data['c'][k:k+2,:,:3]=[int(alt[q:q+2],16)**2.2/255**2.2 for q in (0,2,4)]
                if far:rod((0,-1.94,0),(0,-1.27,0),.08,plum,F,3,cap=False)
                box((0,-1.99,0),(.51,.38,.49),oak,W,.05,t=1.2)
                if far:continue
                for m in range(10):
                    with yaw(18+36*m):
                        line([(0,h,rr+.009) for rr,h in prof],.013,plum,F,3)
                        jewel((0,.1,1.01),.203,cream,.57)
                rim((0,.09,0),1,.032,.14,plum,F,20)
                rim((0,-1.29,0),.301,.069,.18,gold,M,12)
                rod((0,-1.55,0),(0,-1.35,0),.141,flame,P,8,e=1.23)
                for j in range(4):
                    with yaw(j*90):
                        rod((.245,-1.84,.245),(.199,-1.31,.199),.023,plum,F,4)
                        tube([(0,-2.13,.31,.068),(0,-2.05,.31,.099),(0,-1.87,.31,.064),(0,-1.81,.31,.026)],maple,F,6)
                box((0,-1.84,0),(.63,.081,.62),plum,W,.016)
                if i==0:
                    with at((0,.44,.953),(-21,0,13)):
                        box((0,0,0),(.52,.47,.079),teal,F,.016)
                        for s in (-1,1):
                            for j in range(5):
                                for ax in (0,90):
                                    with at(r=(0,0,ax)):box((.235*s,.09*j-.18,.045),(.083,.027,.015),cream,F)


@site(19,36,14,(1,17,-2,5,6))
def carousel():
    with solid():
        spin((0,0,0),[(7.8,-4.1),(7.9,1),(8.6,1.57),(8.6,1.87)],plum,W,10 if far else 32)
        spin((0,0,0),[(2,1.8),(1.25,4),(1,10.7)],teal,W,6 if far else 16)
    with part('spin'):
        spin((0,0,0),[(8.92,9),(9.03,10.41)],teal,M,12 if far else 36)
        for i in range(18):
            with yaw(i*20):
                c=red if i%2 else cream
                if i not in (1,2,3,10,13):
                    q=[(0,16,0),(3.1,13.09,-.56),(3.1,13.09,.56),(9.51,10.3,-1.69),(9.51,10.3,1.69)]
                    b.poly([(-z,y,x) for x,y,z in q],[(0,1,2),(1,3,4,2),(0,2,1),(1,2,4,3)],F,c,orient=False)
                if far:continue
                beam((0,15.91,0),(0,13.03,3.13),.16,.19,gold,M)
                beam((0,13.03,3.13),(0,10.24,9.5),.18,.21,gold,M)
                jewel((0,9.61,9.03),.89,gold,0)
                jewel((0,9.61,9.57),.46,flame,.87)
                if i in (1,2,3,10,13):
                    for j in (-1,1):
                        b.poly([(0,16,0),(j*1.57,10.34,8.61),(.73*j,8.15+sin(i*j),7.82),(.1*j,12.89,4.2)],[(0,1,2),(0,2,3),(3,2,1),(0,3,1)],F,c)
                else:
                    with at((0,10.24,9.38)):b.extr([(-1.67,0),(1.67,0),(.95,-.88),(0,-1.13),(-.95,-.88)],.21,F,c)
                    oval((0,9.04,9.4),(.17,.25,.17),gold,G,6)
        for i in (0,2,3,6,8):
            p=pol(i*40,4.66,2.06)
            rod(p,p+[0,7,0],.172,gold,M,4 if far else 9)
            if not far:
                for y in (.23,6.37):spin(p+[0,y,0],[(.41,0),(.42,.23),(.17,.61)],red,M,9)
        spin((0,0,0),[(.93,15),(.54,16.31),(.14,18.94)],gold,M,6 if far else 12)
        with at((0,17.7,0)):b.extr([(0,-.76),(3.99,-.1),(0,.88)],.12,F,red)
        if not far:
            for y in (9.04,10.31):rim((0,y,0),9.05,.28,.29,gold,M,36)
            oval((0,16,0),(.91,.88,.91),gold,G)
    for i,(x,y,z,a,c) in enumerate([(-10,.09,6,-44,cream),(8,.1,9,-35,'ff9966'),(-3,1.17,8.54,-18,'65cbca'),(11,.1,-1,55,'c78ac3')]):
        with at((x,y,z),(32 if i==2 else 0,a,0)):
            if far:
                tube([(0,2.35,-1.7,.74),(0,2.34,.65,1),(0,4.53,1.47,.7),(0,4.11,2.51,.41)],c,P,5)
                box((0,3,-.33),(1.75,.65,1.55),plum,W)
                for j in (-1,1):
                    h=(.32 if j<0 else -.6) if i==2 else -.14
                    rod((0,h,j*1.26),(0,2.51,j),.46,c,W,4,.62)
                    rod((j*.34,4.42,1.56),(j*.52,5.59,1.32),.35,c,W,3,.07)
                continue
            with solid():
                tube([(0,2.35,-1.84,.36),(0,2.32,-1.23,.96),(0,2.34,.65,.86),(0,2.61,1.21,.69),(0,3.87,1.38,.49),(0,4.51,1.59,.63),(0,4.03,2.57,.42)],c,P,12,smooth=True)
            tube([(0,2.82,.43,.38),(0,4.45,.74,.37),(0,4.85,1.53,.24)],plum,W)
            tube([(0,2.58,-1.37,.32),(0,2.29,-2.12,.47),(0,1.22,-2.54,.37),(0,1.01,-3,.09)],plum,W)
            for s in (-1,1):
                with at(k=(s,1,1)):
                    rod((.36,4.55,1.54),(.68,5.48+(i==1)*.79,1.41),.26,c,P,7,.036)
                    oval((.55,4.49,1.91),(.124,.151,.14),ink,P,6)
                    for j in (-1,1):
                        h=.31 if i==2 and j==-1 else -.44 if i==2 else 0
                        with solid():tube([(.54,2.45,j,.37),(.62,1.38,j*1.1-.17,.22),(.61,h+.22,j*1.25,.195)],c,P)
                        rod((.61,h-.16,j*1.25),(.61,h+.32,j*1.25),.32,plum,W,7,.22)
                    box((.89,2.36,-.36),(.116,1.05,1.37),red,F,.02)
                    jewel((.96,2.31,-.36),.59,gold,0)
            box((0,3.16,-.36),(1.74,.42,1.5),plum,'leather',.1)
            rod((0,4.03,2.48),(0,4.14,2.25),.52,red,F,10)
            rod((0,3.32,1.31),(0,3.58,1.34),.72,gold,M,10)
    if far:return
    for y in (2.55,4,6,8.14):rim((0,y,0),1.29,.36,.23,gold,M,20)
    for a in (49,117,225,302):
        with yaw(a):ivy((0,8.55,1.26),6,3)
    for y in (.37,1.39,1.8):rim((0,y,0),8 if y<1 else 8.58,.25,.17,gold,M,32)
    for i in range(12):
        with yaw(i*30):
            beam((0,8.79,1),(0,8.79,8.79),.35,.31,maple,W,.065)
            jewel((0,8.46,7.9),.55,flame,.82)
            jewel((0,.85,7.98),.67,teal,0)
            if i in (2,4,7,9,10,11):
                for j in range(6):b.rock((j*.66-2,1.67,8.01),(1.05,.84,.95),'mossrock',jade if j%2 else moss,1)
                ivy((0,1.96,8.46),2.3)
    for x in (.91,4.92):
        box((x,1.24,8.29),(.43,2.74,.44),teal,W,.06,col=True);lamp((x,3.1,8.29))
    stairs(b,(2.97,0,11.32),0,3.38,1.87,4.71,9,W,maple)
    for i in range(3):disk((2+i*.31,1.95,6),.16,.08,gold,G,8)


@site(30,41,-18,(-9,19,-2,11,5))
def nest():
    bark='663844'
    for a in (59,181,299):
        with yaw(a):
            with solid():
                tube([(0,-4.1,7,2.32),(0,1,7,2.14),(-1,6,6,1.34),(0,10,7,1.14),(1,17,9,.76),(1.5,22,10,.32)],bark,'bark',5 if far else 11)
            for j in (-1,1):
                tube([(0,9,6,1),(j*5,14,7,.7),(j*8,17,6,.26)],oak,'bark',4 if far else 8)
                if far:continue
                tube([(1,18,9,.55),(j*2+1,20,10,.37),(j*2+2,23,11,.14)],bark,'bark',7)
                for k in range(3):
                    with yaw(j*(k*53+20),(0,0,7)),solid():tube([(0,3,0,1.49),(0,.7,2,.84),(0,-.65,4,.21)],bark,'bark',7)
    with solid():spin((0,0,0),[(5,9.52),(8.83,12.08),(10.02,15.52)],plum,W,6 if far else 24)
    with at((0,15.59,0),(2,0,-6)):
        prof=[(2,0),(4.33,1.57),(5.24,4.77),(4.56,8.91),(2.8,12.34),(.46,13.7)]
        with solid():spin((0,0,0),prof,'88ddd2',P,10 if far else 32,smooth=True)
        if not far:
            for i in range(81):
                y=b.r.uniform(1.7,13.37);r=np.interp(y,*zip(*[(h,x) for x,h in prof]))
                a=b.r.uniform(0,360)
                if min(a,360-a)<22 and 3<y<7:continue
                with yaw(a),at((0,y,r),(-26 if y>9 else -9 if y>5 else 15,0,a)):
                    disk((0,0,0),b.r.uniform(.09,.42),.167,teal if i%3 else sea,P,7)
        disk((0,5,5.13),1.62,.52,plum,W,9 if far else 24)
        disk((0,5,5.43),1.29,.18,flame,P,9 if far else 24,.87)
        if not far:
            rim((0,5,5.51),1.46,.29,.38,gold,M,28,vert=True)
            for a in (0,90):
                with at((0,5,5.57),(0,0,a)):box((0,0,0),(.16,2.58,.14),plum,W,.034)
            b.mark('warm',(0,5,5.98))
    if far:
        for a in range(0,360,45):
            with yaw(a):beam((-6,13.51,9),(6,16,9),1.41,1.28,oak,W)
        beam((-5,0,13),(-5,16,6),1.04,.3,maple)
        return
    for j in range(7):
        for k in range(11):
            a=k*360/11+j*17
            y=10.34+j*.92;r=6.57+j*.59
            with yaw(a):
                u=b.r.uniform(-1.81,1.81);w=b.r.uniform(3.31,5.91)
                with solid():beam((-w,y+u,r-.15),(w,y-u,r+.14),.78,.74,[oak,maple,bark,'a15141',teal][(k+j*2)%5],W,.13)
    for a in (25,94,161,287):
        with yaw(a,(0,0,0)),at((0,16.34,10),(21,0,14)):
            rim((0,0,0),2.51,.4,.52,oak,W,18,vert=True)
            rim((0,0,0),2.74,.16,.61,ink,M,18,vert=True)
            disk((0,0,0),.62,.97,gold,M,10)
            for j in range(5):
                with at(r=(0,0,36*j)):box((0,0,0),(.21,5,.31),maple,W)
    for a in (-48,128,222):
        with yaw(a),at((0,16,10.41),(12,0,-24)):
            for s in (-1,1):
                rod((2.67*s,-2,0),(2.67*s,2,0),.23,red,M)
                oval((2.67*s,2.17,0),(.36,.4,.36),gold,G,7)
                box((0,s*1.41,0),(5.45,.34,.39),red,M,.07)
            for i in range(-3,4):box((i*.67,0,0),(.14,3,.17),red,M)
    with at((7.19,16.21,7.13),(-6,33,9)):
        for j in range(4):
            y=j*.52
            tube([(-6,y+1,0,.3,.31),(-3,y,.0,.36,1.43+j*.19),(2.9,y,0,.36,1.43+j*.19),(6,y+1,0,.31)],sea if j<2 else red if j==2 else cream,W,10)
        for j in (-1,1):
            beam((j*1.6,2,2),(j*2.33,4.83,-1.42),.26,.22,maple)
            beam((j*2.33,4.83,-1.42),(j*2.63,6.28,-2.42),.81,.24,gold,W,.05)
    for a in (38,148,274):
        with yaw(a):
            for i in range(3):
                rod((i-1,11,6),(i-1,8+sin(i*3+a),6),.08,maple,F,5)
                jewel((i-1,8+sin(i*3+a),6),.53,flame,.6)
    with yaw(-19):
        for j in range(5):box((0,16.69,7.39+j*.57),(3.81,.27,.56),maple if j%2 else oak,W,.051,col=True)
        for j in (-1,1):beam((j*.91,-.5,15.8),(j*.91,17.92,9.8),.26,.24,maple,W,.05,True)
        for j in range(43):
            h=.4*j
            box((0,h,15.63-h*.326),(1.97,.14,.31),oak,W,.025,col=True)
        lamp((1.03,2,15.12),1.28)
        box((-.56,1.62,15.21),(.69,1.12,.24),red,F,.048)


@site(31,50,-3,(-11,21,-6,7.5,2))
def snail():
    skin='91aba0';roof='257b83';shell='b85b46'
    with solid():
        tube([(-11,8,2,1.01),(-10.2,6.24,2,3.21),(-8,2.42,1,3.35),(-2,1.15,0,4.63),(7,1.15,0,3.97),(13,.32,0,.68)],skin,'holystone',5 if far else 16)
        spin((1,0,0),[(5.31,-4.12),(5.57,1.01),(6.95,4),(7.75,7.32),(5.71,11.38),(4.13,15.94),(2.66,19.7)],shell,'brick',10 if far else 26)
    with solid():oval((-10.48,6.21,2),(3.41,3.31,3.53),skin,'holystone',6 if far else 15,smooth=True)
    with at((1,0,0)):
        for i in range(3):
            y=4.35+i*4.52;r=7.9-i*1.77
            spin((0,y,0),[(r,-.48),(r+.17,0),(r-1.45,2.6)],roof,'shingle',9 if far else 26)
            if not far:
                rim((0,y,0),r,.48,.33,gold,M,26)
                for a in range(0,360,45):
                    with yaw(a):box((0,y+3.45,r-1.43),(.49,1.22,.61),flame,P,0,.57)
        spin((0,17.2,0),[(3.62,0),(3.34,1.46),(2.83,1.84),(2.82,4.33)],cream,'castle',8 if far else 16)
        spin((0,21.5,0),[(3.55,0),(2.36,2),(1,6),(.19,9.1)],roof,'slate',8 if far else 16)
        if not far:
            for a in range(0,360,45):
                with yaw(a):
                    box((0,20.26,2.76),(.98,1.92,.34),sea,M,.08)
                    box((0,20.29,2.98),(.49,1.33,.19),flame,P,.03,.72)
                    beam((0,21.61,3.49),(0,27.61,.98),.16,.17,gold,M)
            for y,r in [(17.45,3.58),(18.94,2.94),(21.54,3.49),(28.16,.93)]:rim((0,y,0),r,.26,.24,gold,M,16)
            oval((0,30.52,0),(.65,.66,.65),gold,G)
        seq=[(*pol(i*9,9.19-i*.075,2.1+i*.19),1.28-i*.005) for i in range(88)]
        if far:line([p[:3] for p in seq[::4]],1.09,oak,W,4)
        else:
            with solid():tube(seq,oak,'castle',8)
            line([(x,y+.68,z) for x,y,z,r in seq],.24,cream,S,5)
            for j in range(13):
                i=j*6+2
                with yaw(i*9,(seq[i][:3])),at((0,.87,0),k=1.28-j*.024):
                    box((0,.77,0),(1.94,1.82,1.78),[cream,'ff9d59','ffa564'][j%3],'plaster',.12)
                    for s in (-1,1):
                        beam((1.31*s,1.48,0),(0,2.65,0),2.27,.31,red if j%3 else sea,'shingle',.066)
                        box((s*.55,.93,.89),(.45,.71,.18),plum,W)
                        box((s*.55,.93,.99),(.27,.55,.09),flame,P,e=.87)
                    box((.62,2.12,-.35),(.36,1.5,.47),plum,'brick',.05)
    for i in (-1,1):
        p=(-12.16-i*1.78,14.22+i*1.05,2.42+i*2.74)
        tube([(-9,6,2,1.02),(-10,10,2+i*1.57,.59),(*p,.52)],skin,'holystone',5 if far else 10)
        if far:rod(p,A(p)+[0,1,0],1.22,skin,S,6);continue
        oval(p,(1.53,1.56,1.46),skin,'holystone',12)
        with yaw(-38,p):
            disk((0,0,1.39),.91,.25,sea,M)
            disk((0,0,1.57),.51,.18,gold,M,14,.33)
            disk((.16,.23,1.71),.16,.12,cream,P,9,.7)
        tube([(-10,6,2,1),(-13.79,4.52,2+2*i,.42),(-14.82,5.52,2+3*i,.19)],skin,'holystone',9)
    if far:return
    line([(-13.84,6.07,1.91),(-13.48,5.34,3.35),(-12.34,5.44,4.91),(-11.52,6,5.36)],.148,sea,R)
    for i in range(22):
        a=i*7.7
        with yaw(a-90,(9+10*sin(rad(a)),.06,10*cos(rad(a))-9)):
            for j in (-1,1):
                box((j*.98,.02,0),(1.91,.21,1.26),['91bfd1','68a4a9','bfd1ca'][i%3],M,.05,col=True)
                b.rock((j*2.13,.12,0),(.54,.36,.95),'mossrock',jade if i%3 else moss,1)
            box((0,.135,0),(.112,.063,1.29),'81ece4',P,e=.41)
    stairs(b,(-4.36,0,9.1),-90,2.42,3.24,5.45,15,S,oak,False)
    for z in (8.12,10.06):beam((-4.28,-.1,z),(1,2.91,z),.24,.48,plum,W,.05)
    for x in (-5,4):
        box((x,1,7.68),(.33,2.5,.36),plum,W,.04,col=True)
        lamp((x,2.79,7.68))
        stones((x,0,7.68),1.18)
    for x in (-1,0,1):
        with yaw(x*10,(x,.24,6.39)):box((0,0,0),(.97,.48,.84),oak,W,.06,col=True)
    for x in (0,.69):box((x,.62,6.4),(.41,.32,.58),red,'leather',.06)


@site(22,43,12,(-6,19,-3,5,3))
def typewriter():
    iron='213957';body='176665'; paper='cbbd9f'
    with solid():
        box((0,-1.22,0),(26,5.79,16.2),iron,M,.76)
        box((0,3.38,-6.13),(25,5.1,5),body,M,.58)
    for s in (-1,1):
        x=s*12.35
        beam((x,1.52,7.76),(x,6,-5.19),1.94,2.51,body,M,.33,True)
        rod((x,8,-6.4),(x+s*3,8,-6.4),1.11,gold,M,6 if far else 16)
        if not far:
            beam((x,2.78,7.76),(x,7.28,-5.19),1.97,.21,gold,M,.044)
            rod((x,8,-6.4),(x+s*2.3,8,-6.4),2.39,plum,'leather',20)
            rod((x+3*s,8,-6.4),(x+s*4.21,8,-6.4),1.66,iron,M,16)
            box((x,5.61,-6.61),(2.55,5.38,3.95),body,M,.43,col=True)
            for j in range(7):
                box((x,sin(j)*.22+1.11,-3+j*1.55),(2,.35,.92),gold,M,.06)
    rod((-12.5,8,-6.4),(12.5,8,-6.4),2.52,ink,M,9 if far else 28)
    with solid():rod((.51,8,-6.4),(11.61,8,-6.4),3.46,paper,P,9 if far else 32)
    for j in range(4):
        y=2.29+j*1.36;z=6.05-j*2.82
        if far:
            box((0,y,z),(21,1,2.31),cream,M)
            continue
        for i in range(8):
            x=(i-3.58)*2.81+j%2*.49
            if x>0 and x<10.4:continue
            with at((x,y,z),(0,0,5*sin(i*j*5))):
                rod((0,1.34-y,0),(0,-.3,0),.44,oak,M)
                with solid():spin((0,0,0),[(.86,-.65),(1.19,-.44),(1.28,-.13),(1.22,.09)],gold,M,12)
                spin((0,0,0),[(1.15,.06),(1.12,.23),(.96,.32)],cream if (i+2*j)%9 else red,'marble',12)
    # Pages leave the roller tangent to a ramp, curling out to a thin lip
    for i,((z,y),(zz,yy)) in enumerate(zip([(-6,11.46),(-3,10.61),(10,1.11),(13,.24)],[(-3,10.61),(10,1.11),(13,.24),(16,.06)])):
        beam((5.5,y,z),(5.5,yy,zz),9.32,.35,paper,P,.075,True)
        if not far:
            for x in (1.38,9.62):beam((x,y+.215,z),(x,yy+.215,zz),.11,.1,oak,'marble')
    for i in range(23):
        if far and i%2:continue
        x=(i-11)*.81-1
        h=13+7*(cos(i*2.56)**2)+2*sin(i*5)
        q=(x*1.38,h,-9+sin(3*i)*1.49)
        p=(x,5,-7.9)
        beam(p,q,.34,.51,ink,M,.069)
        with at(q,(9*sin(i*3),i*49,-2*(i-11))):
            box((0,0,0),(1.29,2.43,.97),plum if i%3 else ink,M,.21)
            if not far:
                box((0,0,.52),(.91,1.92,.29),oak if i%5 else gold,M,.064)
                box((0,-1.01,0),(1.39,.36,1.04),gold,M,.07)
                box((0,.91,.58),(.85,.25,.23),flame,P,e=.95)
                rod((0,-1.27,0),(0,-3.43,0),.36,iron,M,8,.29)
    if far:return
    for i in range(10):
        x=-11.14+2.42*i
        box((x,2.04,-8.18),(1.51,2.23,.36),gold if i in (1,8) else sea,M,.083)
        box((x,2.08,-8.39),(.64,1.63,.21),iron,M,.044)
    for x in (.56,1.01,10.89,11.57):
        with at((x,8,-6.4),(0,0,90)):rim((0,0,0),3.46,.11,.13,oak,M,32)
    for x in (-7,-1):
        with at((x,6,-3.95)):
            spin((0,0,0),[(2,.05),(2,.36),(1.55,.41),(1.55,1.45),(2,1.51),(2,1.77)],red,M,20)
            rod((0,1.74,0),(0,2.08,0),.7,gold,M,12)
    beam((-13,8,-6.46),(-17,10,-3),.62,.62,gold,M,.11)
    beam((-17,10,-3),(-17,10.31,4.36),.83,.77,red,M,.15)
    box((-5,1.49,9.16),(10.36,1.1,1.86),gold,M,.23,col=True)
    box((-5,2.09,9.16),(9.91,.41,1.69),red,P,.094,col=True)
    stairs(b,(-5,0,13.14),0,4,2.28,3.23,11,S,slate)
    for x in (-11,11):
        box((x,1.12,8.14),(1.57,2.58,1.88),body,M,.22,col=True)
        lamp((x,3.11,8.21),1.35)
    for j in range(5):
        with at((-11,.26+j*.44,10.48),(0,7*j,0)):
            box((0,0,0),(2,.42,1.56),red if j%2 else teal,'leather',.067,col=True)
            box((0,0,.78),(1.76,.24,.07),cream,'marble')
    for j in range(4):
        with at((-12+j*.62,.14,12.35),(0,60*j,0)):
            spin((0,0,0),[(.2,0),(.21,.32),(.13,.41),(.16,.52)],ink,'glassdark',8)
            tube([(0,.47,0,.06),(.42,1.21,0,.18,.06),(.66,1.65,0,.021)],cream,'feather',6)


@site(35,50,9,(14,14,13,6,6))
def marionette():
    wood='eb9255';coat='208896';hair='723440'
    with solid():
        spin((0,0,-6),[(10,-4.17),(12,2),(10,7),(6,14),(2,19)],'945045',F,6 if far else 21)
        spin((0,0,0),[(4,3),(6,6),(5,13),(6.37,17.41),(3,19)],coat,W,6 if far else 20)
        rod((0,18,0),(0,23,0),2.41,wood,W,8 if far else 16)
    with at((0,25.64,1),(9,-7,9)):
        spin((0,0,0),[(3.6,-5.22),(5.43,-4),(6,.09),(5.67,3.71),(3.46,5)],maple,W,8 if far else 28,smooth=True)
        spin((0,0,0),[(6.04,1.94),(6.45,3.44),(5.41,5.47),(2.81,6.34)],hair,W,6 if far else 24)
        with at((1,5,0),(0,0,-13)):
            spin((0,0,0),[(5,.01),(6,.77),(6.11,1.68),(3.26,3.21),(1.61,3.5)],red,F,6 if far else 20)
            rod((0,3,0),(0,4.11,0),.62,gold,G)
        for s in (-1,1):
            with at(k=(s,1,1)):
                disk((5.94,-.91,0),1.53,1.85,wood,W,4 if far else 14)
                with yaw(22,(2.27,0,5.44)):
                    disk((0,0,0),.78,.41,ink,W,5 if far else 16)
                    if far:continue
                    disk((-.2,.22,.24),.24,.14,cream,P,8,.23)
                    beam((-.92,1.27,0),(.91,1.7,.08),.42,.42,hair,W,.08)
                    disk((1.17,-1.56,-.26),.94,.41,red,P,14)
                for i in range(4):
                    with yaw(i*24+13):
                        oval((0,2.58+i*.05,5.32),(1.61,1.75-i*.142,1.21),hair,W,9)
        line([(-2.97,-2,4.79),(-1.62,-2.81,5.33),(.38,-3,5.51),(2,-2.69,5.19),(3,-1.91,4.89)],.274,plum,W,4 if far else 7)
        rod((0,-.92,5.42),(0,-.79,7.66),.89,wood,W,6 if far else 12,.62)
    for s in (-1,1):
        with at(k=(s,1,1)):
            hip=(3.6,5,1);knee=(6,8.43 if s==1 else 5.91,8.62);foot=(8.84,2.58,14)
            elbow=(10.35,11.83 if s==1 else 11,1);hand=(14.31,13.65 if s==1 else 7.39,4.9)
            for p,q,r,c in [(hip,knee,2.8,sea),(knee,foot,2.05,wood),((5,16,0),elbow,2.33,coat),(elbow,hand,1.69,wood)]:
                with solid():
                    tube([(*p,r*.81),(*(A(p)*.75+A(q)*.25),r),(*(A(q)*.79+A(p)*.21),r*.91),(*q,r*.71)],c,W,4 if far else 14)
            for p,r in [(knee,2.42),(elbow,1.99),(hand,2.08)]:
                if far:continue
                with solid():oval(p,(r,r,r),maple,W,12)
                with at(p,(0,0,-90)):
                    spin((0,0,0),[(r*.55,r*.78),(r*.58,r*.99),(r*.37,r*1.09)],plum,M,12)
                    rod((0,r,0),(0,r*1.17,0),.54,gold,M,9)
            with yaw(s*13,foot),solid():
                tube([(0,-2.73,1,2.49,3.93),(0,-2,1,2.72,4.05),(0,.24,1.32,2.72,3.76),(0,1.51,0,2.23,2.06)],red,'leather',5 if far else 14,sq=.64)
                if not far:
                    tube([(0,-2.75,1,2.69,4.06),(0,-1.87,1,2.84,4.23)],plum,W,14,sq=.64)
                    for j in range(3):box((0,1.32-j*.24,2.76+j*.72),(3.57,.39,.55),cream,F,.072)
                    box((0,-.45,5.09),(3.06,.65,.17),plum,'leather',.06)
                    box((0,-.42,5.24),(1.36,1,.22),gold,M,.05)
                    box((0,-.42,5.36),(.81,.53,.1),plum,W)
            if far:continue
            for j in range(4):
                with at(hand):tube([(j*.76-1,0,1,.51),(j*.76-1,-1,2,.5),(j*.76-1,-2.35,1.71,.4)],wood,W,8)
            with at(hand):rod((-1,0,0),(-2.22,-1.87,1.49),.69,maple,W,9,.51)
            for j in range(3):rim((0,18.71+j*.51,0),3.31+.61*cos(j),1.54,.72,red,F,16) if s==1 else None
    if far:
        for x in (12.83,15.8):rod((x,1.28,6),(14.31,13.65,4.9),.16,maple,F,3,cap=False)
        box((14.31,1.28,6),(3.33,.31,1.11),oak,W)
        return
    for j in range(22):
        y=.33+.78*j;r=12.56-.21*y-.019*y*y
        with at((0,y,-6),(9*sin(j*1.6),j*24,10*cos(j*2))):
            line([pol(i*18,r+.6*sin(i*2+j)) for i in range(21)],.52,[maple,'b96d50','8e4742','e79d54'][j%4],F,6)
    for s in (-1,1):
        beam((s*3.8,17.44,5.02),(s*.54,15.29,5.72),.71,.67,gold,F,.13)
        line([(s*4,17,4.73),(s*2,14.65,5.22),(s*.31,14.27,5.56)],.16,cream,F)
        rod((s*9.31,12.81 if s==1 else 11.91,1),(s*10.06,11.99 if s==1 else 11,1),2.04,red,F,12)
        beam((s*1.32,10,5.26),(s*3.84,10.76,4.39),.35,.37,gold,F,.07)
    for j in range(3):
        disk((0,9+j*3,5.41),.69,.36,gold,M)
        disk((0,9+j*3,5.65),.41,.16,gold,M,8,.5)
    for j in (-1,1):
        x=14.34+j*1.53
        rod((x,1.09,6),(x,13.31,6),.126,maple,F)
        lamp((x,2.42,6))
    box((14.34,1.18,6),(3.91,.39,1.66),oak,W,.09,col=True)
    with at((6,8.31,10.97),(8,0,-18)):
        box((0,0,0),(4.87,1.59,.47),cream,W,.095)
        for x in (-1.68,1.68):
            for y in (-.39,.39):disk((x,y,.31),.18,.18,ink,M,8)
    for j in range(3):
        with at((-2-j*1.5,1,8+j*1.3),(0,j*58,22)):
            spin((0,0,0),[(1,-1.31),(1,-1.06),(.71,-1),(.71,1),(1,1.06),(1,1.31)],maple,W,12)
            rod((0,-.93,0),(0,.93,0),.89,red,F,12)


@site(41,53,-12,(1,10,-.5,6,1))
def cello():
    amber='d56230';edge='743444'
    with at((0,2.1,0),(0,0,10)):
        profile=[(-1,2),(-.12,5.42),(1.46,7.07),(3.79,7.96),(6,7.52),(7.89,6.1),(8.66,5.95),(9.21,4.53),(10.71,4.33),(12.17,4.79),(13.09,5.92),(13.91,5.43),(16.23,6.38),(18.87,6.16),(20.61,4.81),(21.68,2)]
        if far:profile=profile[::2]+profile[-1:]
        with solid():
            tube([(0,y,0,r,2.13) for y,r in profile],edge,W,6 if far else 20,sq=.41)
            tube([(0,20,0,1.89,1.71),(0,23,0,1.12,1.02),(0,33,0,.75,.74),(0,36,-.42,1.36,1.41)],amber,W,4 if far else 14,sq=.56)
        for s in (-1,1):
            tube([(0,y,s*2,r+.17,.59) for y,r in profile],amber,W,6 if far else 22,sq=.6)
            if not far:
                for j in (-1,1):
                    line([(j*r,y,2.18*s) for y,r in profile],.183,gold,M,6)
                    line([(j*(r-.49),y,2.43*s) for y,r in profile],.104,edge,W,5)
            for i in range(2):
                y=31.63+i*2.48+s*.57
                rod((0,y,0),(3.32*s,y,0),.29,ink,W,5 if far else 10)
                if not far:
                    oval((3.21*s,y,0),(.67,1,.63),ink,W)
                    rod((2*s,y,0),(2.54*s,y,0),.4,gold,M)
            with at(k=(s,1,1)):
                line([(2.03,11.91,2.57),(2.57,12.22,2.59),(3,11.72,2.57),(2.99,10.54,2.57),(2.39,8.76,2.59),(2.4,7.34,2.61),(2.93,6.86,2.58),(3.67,7.28,2.54)],.31,ink,W,3 if far else 9)
                if not far:
                    for x,y in [(2.03,11.91),(3.67,7.28)]:disk((x,y,2.55),.59,.17,ink,W,12)
        disk((0,36.51,-.28),2.21,2.54,amber,W,8 if far else 24)
        if not far:
            for s in (-1,1):
                line([(r*cos(r*4),36.51+r*sin(r*4),s*1.39-.24) for r in np.linspace(.13,2,28)],.244,gold,M,8)
        tube([(0,13,2.67,1.61,.38),(0,31.7,1.21,.74,.36)],ink,W,6 if far else 12,sq=.49)
        box((0,8.8,3.16),(4.31,.65,1.79),cream,W,.14)
        for s in (-1,1):
            for j in range(2):
                x=s*(.42+.65*j)
                line([(x*.43,32,1.73),(x,13,3.25),(x,9,4.13),(s*(4.39+2.71*j),-3,7.5+j*1.42)],.119,gold,M,3 if far else 8,.26)
                if not far:
                    with solid():rod((s*(4.39+2.71*j),-5,7.5+j*1.42),(s*(4.39+2.71*j),-1,7.5+j*1.42),.39,ink,M,9)
    for s in (-1,1):
        with at(k=(s,1,1)):
            with solid():
                tube([(5,-4.11,0,5.56,4.19),(5,.79,0,5,4.16),(6,4,0,3.14,2.64),(8,6.31,0,1.52,1.31)],slate,R,5 if far else 11,sq=.62)
            if not far:
                stones((7.64,.59,2.51),4.08,slate,21)
                stones((12,.32,12.71),3.12,'86949b',17)
    with yaw(8,(0,0,12.51)):
        beam((-15,1,0),(15,1,0),2.52,.56,maple,W,.13,True)
        line([(-14,1.42,-1.48),(-11,2.61,-1.48),(0,2.16,-1.48),(13,2.86,-1.48),(14,1.11,-1.48)],.36,edge,W,5 if far else 10)
        if far:
            for s in (-1,1):box((s*13.76,.73,0),(2.64,1.53,2.51),plum,W)
            return
        for s in (-1,1):
            box((s*13.76,1.64,-1.43),(2.58,1.82,.81),ink,W,.17,col=True)
            disk((s*13.76,1.72,-1),.54,.21,gold,M,14)
            stairs(b,(s*17.61,0,0),90*s,2.52,1.26,2.7,6,S,slate)
        for i in range(28):box((i-13.5,1.28,0),(.073,.054,2.48),gold,M)
        for i in range(13):
            for s in (-1,1):
                with solid():b.rock((s*b.r.uniform(3.6,6.59),.03,i-5),b.r.uniform(.43,1.18,3),R,'587d83',1)
            box((0,.02,i-5),(6.81,.108,1.07),'558e93','gravel',.025,col=True)
    box((-.66,2.87,2.44),(4.33,6,1.68),edge,W,.37,col=True)
    door((-.66,1.63,3.33),1.31)
    stairs(b,(-.66,0,7.26),0,3.85,1.63,3.71,8,S,'a88373')
    lamp((1.21,4.08,3.63),1.18)
    for s in (-1,1):
        with at(k=(s,1,1)):
            line([(7.79,6.1,1.24),(6.74,4.37,2.27),(7.21,3.55,2.83),(5.18,1.64,3.97),(5.47,.1,4.25)],.17,ink,R)
            for j in range(4):
                with yaw(j*32,(6+j*.88,.64,4.51)):
                    with solid():b.rock((0,0,0),(.92,1.41,.89),R,slate,2)
    for j in range(5):
        with at((-4.2+j*.31,.21+j*.26,5.21),(0,j*31,0)):
            box((0,0,0),(1.44,.28,1),plum if j%2 else red,'leather',.055,col=True)
            box((0,0,.5),(1.22,.16,.05),cream,P)

if __name__=="__main__":build()






















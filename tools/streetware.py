"""Street furnishings. Run in background Blender. Optional -- proof 1 (or 2, 3) to render the current files."""
import os, sys, json, struct, random
from math import sin,cos,pi,atan2,degrees,radians,sqrt
from contextlib import contextmanager
import bpy, numpy as np
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,H)
from kit import B,hexc,norm,rot
from common import GAME
from PIL import Image
names="tk_waystone tk_waystone_core tk_quest tk_well tk_forge tk_statue tk_loaded tk_cart tk_cart_wheel wy_sign wy_lamp".split()
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def model(n): return os.path.join(GAME,'models',n+'.glb')
def measure(n):
    with open(model(n),'rb') as f:
        f.seek(12)
        size=struct.unpack('<I',f.read(4))[0]
        f.read(4)
        j=json.loads(f.read(size))
    def acc(i):return j['accessors'][i]
    marks={}; counts={}; lo=[]; hi=[]
    for o in j['nodes']:
        if 'mesh' not in o:
            marks[o['name']]=o.get('translation')
            continue
        nm=o['name'];pr=j['meshes'][o['mesh']]['primitives']
        counts[nm]=sum(acc(p['indices'])['count']//3 for p in pr)
        if nm in ('mesh','det'):
            for p in pr:
                a=acc(p['attributes']['POSITION'])
                lo.append(a['min']);hi.append(a['max'])
    print(n,np.round(np.min(lo,0),3),np.round(np.max(hi,0),3),counts,marks,flush=True)
def proof(v):
    # Assembled pairs and individual parts, with the ground at game height.
    S=bpy.context.scene
    S.render.engine='CYCLES';S.cycles.samples=5 if v!='3' else 8
    S.cycles.use_denoising=True; S.cycles.max_bounces=2
    S.view_settings.view_transform='AgX'
    path=os.path.join(H,'..','pictures')
    for n in names:
        if os.path.isfile(model(n)):measure(n)
    for far,night in ([(0,0)] if v=='old' else [(0,0),(0,1),(1,0),(1,1)]):
        w=(248 if far else (360 if v!='3' else 528))
        S.render.resolution_x=S.render.resolution_y=w
        dest=os.path.join(path,v+('far' if far else 'near')+('night' if night else 'day')+'.jpg')
        refresh=args[2:]
        sheet=Image.open(dest).convert('RGB') if refresh else Image.new('RGB',(w*4,w*3))
        for i,n in enumerate(names):
            if refresh and n not in refresh:continue
            if not os.path.isfile(model(n)):continue
            bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
            def put(n,off):
                bpy.ops.import_scene.gltf(filepath=model(n))
                for o in list(bpy.context.selected_objects):
                    if o.type!='MESH':
                        if v=='3' and night and o.name.startswith('at_warm'):
                            light=bpy.data.lights.new('Ember','POINT')
                            light.energy=32;light.color=(1,.433,.151);light.shadow_soft_size=.31
                            lamp=bpy.data.objects.new('practical',light);S.collection.objects.link(lamp)
                            lamp.location=o.location
                        continue
                    if o.name.split('.')[0] not in (['far'] if far else ['mesh','det']):
                        o.hide_render=True;continue
                    o.location+=Vector((off[0],-off[2],off[1]))
                    m=bpy.data.materials.new('stone');m.use_nodes=True
                    tree=m.node_tree;nodes=tree.nodes;link=tree.links.new
                    b=nodes['Principled BSDF'];c=nodes.new('ShaderNodeVertexColor')
                    c.layer_name=o.data.color_attributes[0].name
                    mul=nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.65
                    link(c.outputs[0],mul.inputs[1]);link(c.outputs[1],mul.inputs[2]);link(mul.outputs[0],b.inputs[0])
                    u=nodes.new('ShaderNodeUVMap');u.uv_map=o.data.uv_layers[1].name
                    split=nodes.new('ShaderNodeSeparateXYZ');link(u.outputs[0],split.inputs[0])
                    e=nodes.new('ShaderNodeMath');e.operation='MULTIPLY_ADD';e.inputs[1].default_value=-2.2;e.inputs[2].default_value=2.2
                    link(split.outputs[1],e.inputs[0]);link(e.outputs[0],b.inputs['Emission Strength']);link(c.outputs[0],b.inputs['Emission Color'])
                    b.inputs['Roughness'].default_value=.62
                    for s in o.material_slots:s.material=m
            put(n,(0,2.43 if i==1 else .62 if i==8 else 0,0))
            if i==0:put(names[1],(0,2.43,0))
            if i in (6,7):
                for a in (-.94,.94):put(names[8],(a,.62,-.67))
            bpy.ops.mesh.primitive_plane_add(size=500)
            g=bpy.context.object;gm=bpy.data.materials.new('earth');gm.use_nodes=True
            gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.116,.108,.095,1);g.data.materials.append(gm)
            world=S.world;world.use_nodes=True
            world.node_tree.nodes['Background'].inputs[0].default_value=(.045,.073,.16,1) if night else (.32,.41,.56,1)
            S.view_settings.exposure=1.3 if night else .25
            bpy.ops.object.light_add(type='SUN',rotation=(.91,0,-.74))
            sun=bpy.context.object.data;sun.energy=.55 if night else 4.1;sun.angle=.095;sun.color=(.52,.69,1) if night else (1,.88,.7)
            target=Vector((0,0,[2.14,2.43,1.3,1.47,2.12,2.97,1.04,.86,.62,2,2.22][i]))
            ang=radians(([19,-23,10,30,-22,16,49,54,69,13,28][i] if v!='2' else [-30,53,-19,-35,27,-20,-50,-43,-64,-23,-24][i])+(145 if night and v=='2' else 0))
            if v=='3':ang=radians([11,-32,16,23,14,8,41,-37,67,20,19][i])
            dist=40 if far else 5
            bpy.ops.object.camera_add(location=(sin(ang)*dist,-cos(ang)*dist,1.63))
            cam=S.camera=bpy.context.object;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.data.clip_end=520
            cam.data.lens=36*dist/([6.42,1.55,4,4.54,11.2,9.5,5.4,5.4,1.72,5.34,5.69][i]*(1.24 if far else 1))
            S.render.filepath=os.path.join(path,'sample.png')
            bpy.ops.render.render(write_still=True)
            with Image.open(S.render.filepath) as im:sheet.paste(im,(i%4*w,i//4*w))
            if v=='3' and i==0:
                if far:
                    cam.location=(0,-60,1.63);cam.data.lens=168
                else:
                    cam.location=(-.64,-2.74,1.52);cam.data.lens=28
                    target=Vector((0,-.81,.74))
                cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
                bpy.ops.render.render(write_still=True)
                with Image.open(S.render.filepath) as im:sheet.paste(im,(3*w,2*w))
        sheet.save(dest,quality=96)
if args[:1]==['proof']:proof(args[1])



# Palette. Raw hewn oak, forge scale, pale split fibres and wet shale.
W,M,S,F,P='planks','brushed','lightrock','fabric','paint'
oak='795035'; heart='533627'; split='a87b50'; pitch='372723'
iron='35343a';blade='89827a';russet='80513b';cord='ad8861';ink='32252a'
shale='645f58';moss='656337';wax='dbbc86';fire='ffac52'
sides=(-1,1)
def shade(c,f):return hexc(c)*f
def box(b,p,sz,c=oak,l=W,h=0,t=1):
    k=len(b.solids)
    b.box(p,sz,l,c,h if not b.low else 0,taper=t)
    if h<0 or (h==0 and min(sz)<.08):del b.solids[k:]
def beam(b,a,d,w,h,c=heart,l=W,be=0):
    v=np.subtract(d,a);x,y,z=v
    with b.at(np.add(d,a)*.5,(degrees(atan2(z,np.hypot(x,y))),0,-degrees(atan2(x,y)))) if z==0 else b.at(np.add(d,a)*.5,(degrees(atan2(np.hypot(x,z),y)),degrees(atan2(x,z)),0)):
        box(b,(0,0,0),(w,np.linalg.norm(v),h),c,l,be)
def rod(b,a,d,r,c=iron,l=M,n=8,end=None,e=0):
    b.cyl(a,d,r,end,l,c,n,smooth=False if n<=6 else True,emit=e)
def line(b,ps,r,c=iron,l=M,n=6,e=0):
    b.loft([(p,r,r,1) for p in ps],l,c,n,emit=e)
def lat(b,p,pr,c,l=M,n=16,e=0,cap=True):
    b.loft([((p[0],p[1]+y,p[2]),r,r,1) for y,r in pr],l,c,n,emit=e,cap=cap)
def nail(b,p,r=.027,c=blade):
    x,y,z=p;rod(b,(x,y,z-.018),(x,y,z+.015),r,c,n=6,end=r*.76)
def chip(b,x,y,z,d,c=pitch,vert=False):
    with b.at((x,y,z),(0,0,90 if vert else 0)):
        b.extr([(-d/2,0),(-d*.16,.009),(d/2,.003),(-d*.07,-.011)],.008,P,c)
def tuft(b,p,s):
    x,y,z=p
    for i in range(7):
        dx,dz=b.r.uniform(-s,s,2);h=s*b.r.uniform(.55,1.55)
        rod(b,(x+dx*.3,y,z+dz*.3),(x+dx,y+h,z+dz),.018,shade(moss,b.r.uniform(.7,1.55)),'moss',3,.003)
def growth(b,x,y,z,w,d,num):
    for _ in range(num):
        t=b.r.uniform(.05,.15)
        b.rock((x+w*b.r.uniform(-1,1),y,z+d*b.r.uniform(-1,1)),(t,t*.56,t*.89),'moss',shade(moss,b.r.uniform(.65,1.32)),1)
def foot(b,x,z,w=.42):
    box(b,(x,-.25,z),(w*1.2,1.24,w*1.22),shale,S,.043,.78)
    box(b,(x,.38,z),(w*1.04,.1,w*1.04),shade(shale,1.4),S,.016)
    if not b.low:
        growth(b,x,.035,z+w*.5,w*.44,.06,6)
        tuft(b,(x+w*.52,-.01,z),.14)
def lantern(b,x,y,z,s=1):
    # Suspended from a hook .49 above centre
    with b.at((x,y,z),k=s):
        n=6 if b.low else 12
        lat(b,(0,0,0),[(-.21,.106),(-.135,.165),(.16,.142)],fire,P,n,1.12)
        lat(b,(0,0,0),[(.14,.212),(.195,.202),(.31,.066),(.35,.044)],iron,M,n)
        lat(b,(0,0,0),[(-.32,.034),(-.19,.174),(-.145,.181)],iron,M,n)
        if b.low:
            rod(b,(0,.32,0),(0,.53,0),.025,n=4)
            return
        for i in range(6):
            with b.at(r=(0,i*60,0)):
                rod(b,(0,-.17,.164),(0,.173,.146),.014,n=5)
        for a in [-.18,.18]:lat(b,(0,a,0),[(0,.185 if a<0 else .212),(.024,.185 if a<0 else .212)],russet,M,12)
        line(b,[(-.045,.286,0),(-.085,.43,0),(0,.51,0),(.085,.43,0),(.045,.286,0)],.019)
        lat(b,(0,0,0),[(-.41,.012),(-.344,.06),(-.29,.035)],russet,M,8)
def candle(b,x,y,z,h,r=.043):
    lat(b,(x,y,z),[(0,r*1.38),(.02,r),(h,r),(h+.01,r*.7),(h*.94,.01)],wax,F,12)
    rod(b,(x,y+h*.91,z),(x+.007,y+h+.038,z),.007,pitch,W,4)
    for a in (.3,2.,4.):
        rod(b,(x+sin(a)*r,y+h*b.r.uniform(.2,.8),z+cos(a)*r),(x+sin(a)*r,y+h,z+cos(a)*r),.009,wax,F,5)
def out(b,name):
    b.crisp()
    # Ageing follows world height and ridges, independent of the UV projection.
    for group in [b.k,b.farv]:
        for d in group['s']:
            x,y,z=d['p'].transpose(2,0,1)
            if np.any(d['u2'][...,1]):continue
            var=np.sin(11*x+3*y+4*z)*np.sin(8*z-5*y+2*x)
            if name not in [names[1],names[8]]:
                d['c'][...,:3]*=(.60+.4*np.clip(y*1.87,0,1)+.136*var)[...,None]
            if name==names[5] and np.any(y>1.53):
                verd=(d['c'][...,1]>d['c'][...,0])&(y>1.5)
                t=np.clip(.23+.4*var+.31*d['n'][...,1],0,.83)*verd
                d['c'][...,:3]=d['c'][...,:3]*(1-t[...,None])+hexc('785636')*t[...,None]
            if name==names[4] and y.min()>2.35 and y.max()>4.6:
                d['c'][...,:3]*=(1-.7*np.clip(y-4.23,0,1))[...,None]
    # Small surface marks, pegs, coins and moss share the near AO bake.
    for d in list(b.k['s']):
        if name!=names[1] and np.ptp(d['p'].reshape(-1,3),axis=0).max()<.125 and not d['u2'][0,0,1]:
            b.detv.setdefault('s',[]).append(d)
    ids={id(d) for d in b.detv.get('s',[])}
    b.k['s']=[d for d in b.k['s'] if id(d) not in ids]
    def count(k):return sum(len(d['p']) for ds in k.values() for d in ds)
    near=count(b.k)+count(b.detv);far=count(b.farv)
    print('CHECK',name,near,far,flush=True)
    budget={names[0]:16000,names[4]:16000,names[5]:16000,names[8]:2000}.get(name,8000)
    assert near<=budget and 300<=far<=900,(name,near,far)
    for group in [b.k,b.detv,b.farv]:
        for d in group.get('s',[]):
            assert np.isfinite(d['p']).all() and np.isfinite(d['n']).all()
            e=d['u2'][...,1]
            assert not ((e>=.7)&(e<=.9)).any()
    b.even();b.save(name,.19 if name in (names[1],names[8]) else .56,16,ground=name not in (names[1],names[8]))
def build(i,fn):
    b=B(46+i)
    for b.low in (False,True):
        b.cur=b.farv if b.low else b.k
        fn(b)
    out(b,names[i])

# Stone swept in a single continuous, battered horseshoe. Cross-section
# has a rebated channel on both faces. Interrupted cuts follow the sweep.
def way(b):
    if not b.low:
        b.mark('core',(0,2.43,0))
        b.colbox((0,.24,0),(3.53,1.58,1.24))
        for s in sides:b.colbox((1.58*s,1.97,0),(.87,2.51,1.02))
    def section(a):
        r=radians(a);u=sin(r);v=cos(r)
        R=1.66+.06*sin(3*r+.6)-.055*sin(7*r)
        h=.46+.126*(1-v)+.061*sin(5*r)+.06*cos(9*r)
        if a<42:h*=.46+.54*(a-15)/27
        if a>319:h*=1-.51*(a-319)/34
        return u,v,R,h
    def pt(a,f,z):
        u,v,R,h=section(a)
        return (u*(R+h*f),2.12+v*(R+h*f),z)
    A=list(range(22,348,5 if not b.low else 13))
    A=[18,20]+A+[348,351]
    if b.low:A=[18]+list(range(29,347,14))+[350]
    Q=[(-1,.32),(-.75,.51),(.68,.51),(1,.31)] if b.low else [(-1,.18),(-.96,.34),(-.72,.507),(-.6,.51),(-.52,.475),(-.4,.475),(-.33,.51),(.34,.51),(.42,.489),(.48,.489),(.54,.51),(.7,.51),(.91,.419),(1,.26)]
    profiles=Q+[(f,-z) for f,z in Q[::-1]]
    V=[];C=[]
    for i,a in enumerate(A):
        row=[];colors=[]
        for j,(f,z) in enumerate(profiles):
            edge=abs(f)>.61
            p=np.array(pt(a,f,z))
            if edge and not b.low:
                p+=b.r.uniform(-.036,.036,3)
                if i%13 in (3,4) and f>.67:p[:2]-=np.array(section(a)[:2])*.102
            if i in (0,len(A)-1):
                p[1]+=f*.118
                p[0]+=f*.112+z*.11
                p[2]*=.76
            row.append(p)
            gloss=1.11<p[1]<1.64 and f<-.57
            c='827c75' if gloss else '55545a' if edge else '49484d' if abs(z)>.5 else '292830'
            if p[1]<.65:c='434034'
            colors.append(shade(c,b.r.uniform(.79,1.16)))
        V.append(row);C.append(colors)
    N=len(profiles);T=[];col=[]
    for i in range(len(A)-1):
        for j in range(N):
            k=(j+1)%N
            # tangent cross radial faces forward
            for tri in [[(i,j),(i+1,j),(i+1,k)],[(i,j),(i+1,k),(i,k)]]:
                T.append([V[a][g] for a,g in tri]);col.append([C[a][g] for a,g in tri])
    b.tri(T,None,None,'basalt',np.array(col))
    for i in [0,-1]:
        for j in range(N):
            q=[np.mean(V[i],0),V[i][j],V[i][(j+1)%N]]
            b.tri([q if i==0 else q[::-1]],None,None,S,'68656a')
    box(b,(0,-.265,0),(2.92,1.35,1.41),'484448',S,.07,.87)
    box(b,(0,.46,.74),(2.41,.265,.64),'655e57',S,.061)
    for x in [-1.06,-.46,.193,.95]:
        b.rock((x,.077,.869),(.544,.346,.287),S,shade(shale,.73+x*.084),1 if b.low else 2)
    for s in sides:
        for a in [1.37,1.75]:
            b.rock((a*s,.11,.18),(.64,.67,.78),'mossrock','504e42',1 if b.low else 2)
    if b.low:
        for a in (36,276):
            for s in sides:
                line(b,[pt(a,-.48,.491*s),pt(a+7,-.48,.491*s),pt(a+14,-.48,.491*s)],.026,'8ba7db',P,4,.45)
        return
    for s in sides:
        with b.at(k=(1,1,s)):
            for j,a in enumerate([37,78,111,233,273,309]):
                ps=[pt(a+u,v,.493) for u,v in [(0,-.28),(5,-.24),(12,.211),(17,.24),(21,.09),(20,-.12),(16,-.17),(14,-.044),(16,.061)]]
                line(b,ps,.023,'292832',S,5)
                line(b,[pt(a+u,v,.498) for u,v in [(0,.27),(5,.24),(13,-.23)]],.017,'312e32',S)
                if j in (0,2,4):line(b,ps[1:4],.02,'95b6ed',P,5,.54)
            for a in [39,83,247,298]:
                line(b,[pt(a+t,-.46,.477) for t in range(0,14,2)],.014,'9cb6ea',P,6,.48)
            for a in [27,63,109,246,283,337]:
                line(b,[pt(a+t,f,.504) for t,f in [(0,.68),(1,.37),(.2,.2),(4,-.18),(4.4,-.41),(6,-.72)]],.014,'211f24',S,4)
            for x in [-1.64,1.51]:
                for j in range(8):
                    b.rock((x+b.r.uniform(-.5,.5),.04,b.r.uniform(.36,.8)),(.32,.21,.38),S,shade(shale,b.r.uniform(.6,1.05)),1)
                growth(b,x,.16,.81,.45,.23,20)
                tuft(b,(x,.08,.95),.24)
    for s in sides:
        for j in range(3):
            tuft(b,(s*(1.061+.245*j),.097,1.039),.181)
        growth(b,s*.663,.104,1.095,.379,.071,13)
    for x in [-.87,-.69,-.58,.14,.28,.56,1.02]:
        candle(b,x,.59,b.r.uniform(.73,.94),b.r.uniform(.06,.25),b.r.uniform(.035,.062))
    for j in range(15):
        x=b.r.uniform(-.63,1.14);z=b.r.uniform(.82,1.02)
        lat(b,(x,.592,z),[(0,.032),(.009,.031)],'b58b52','gold',12)
    for x in [-.84,.83]:
        for j in range(2):
            dx=x+.08*j
            b.loft([((dx,.604,.73),.048,.008),((dx,.605,1.07),.047,.009),((dx,.55,1.084),.044,.009),((dx-.09+.13*j,.36,1.09),.042,.01),((dx+.121*j,.19+j*.09,1.143),.034,.009)],F,['675f56','918776'][j],8,sq=.35)
    with b.at((-.235,.594,.866),(0,-71,0)):
        # Fixed horizontal sections keep the ankle upright above the long sole.
        sculpture(b,[(0,.001,.023,.084,.17),(0,.025,.023,.091,.177),(0,.037,.023,.087,.174)],pitch,18,layer='leather')
        sculpture(b,[(0,.029,.023,.087,.171),(0,.074,.026,.088,.169),(0,.099,.019,.077,.134),(0,.124,-.037,.073,.105),(0,.179,-.063,.071,.08),(0,.2,-.063,.082,.083)],'7f472c',18,.09,layer='leather')
        lat(b,(0,.191,-.063),[(0,.084),(.018,.088),(.029,.083)],'a3744a','leather',18)
        lat(b,(0,.218,-.063),[(0,.067),(.004,.067)],'221814','leather',16)
        for y,t in [(.119,.062),(.153,.032),(.175,.019)]:
            line(b,[(-.066,y,t-.057),(0,y+.005,t+.004),(.066,y,t-.057)],.009,cord,F)
        for s in sides:
            line(b,[(s*.069,.056,.089),(s*.081,.069,.052),(s*.074,.128,-.016),(s*.061,.175,-.032)],.006,split,'leather',5)
def core(b):
    # Fracture line is part of the crystal surface, not a cage around it.
    rows=[(-.59,-.105,.009),(-.33,-.046,.122),(-.09,-.023,.19),(.032,.01,.21),(.15,.018,.199),(.294,.05,.129),(.61,.137,.008)]
    n=8
    palette=['223258','50659a','152341','273967','111932','415485','18203b','253968']
    def gem(i,j):
        y,x,r=rows[i];a=2*pi*j/n+.31
        return np.array((x+sin(a)*r,.91*(y+sin(a*3+i)*r*.3),cos(a)*r*.79))
    for j in range(n):
        for i in range(6):
            A,B_,C,D=gem(i,j),gem(i,j+1),gem(i+1,j+1),gem(i+1,j)
            b.tri([[A,B_,C],[A,C,D]],None,None,'obsidian',shade(palette[j],.57+i*.19))
    for j in [0,4]:
        points=[gem(i,j)*[1.027,1,1.032] for i in range(1,6)]
        line(b,points,.014 if not b.low else .022,'accfff',P,6,2.1)
        line(b,[points[2],gem(4,j-1),gem(5,j-1)],.006,'809ddc',P,5,1.2)
    for i in [0,6]:
        q=[gem(i,j) for j in range(n)]
        b.poly(q,[tuple(range(n)) if i==6 else tuple(reversed(range(n)))],M,iron,orient=False)
    for j in (2,6):
        line(b,[gem(i,j) for i in range(1,6)],.006,'667fab',M,5)
        if not b.low:
            line(b,[gem(1,j-1),gem(2,j),gem(3,j),gem(4,j+1)],.006,'718dc2',P,5,.46)
            line(b,[gem(4,j),gem(5,j),gem(6,j)],.004,'859ed1',M,4)



def gable(b,y,w,depth,rise,z0=0,wide=False):
    # Swept eaves, split shingles with staggered laps
    a=degrees(atan2(rise,depth));run=np.hypot(rise,depth)
    for side in sides:
        with b.at((0,y,z0),(0,0 if side==1 else 180,0)):
            with b.at(r=(a,0,0)):
                box(b,(0,0,run*.5),(w,.104,run+.04),'454247','slate',.013)
                if not b.low:
                    for x in (-w*.46,w*.46,0):
                        box(b,(x,-.098,run*.49),(.142,.146,run*1.07),heart)
                    rows=5 if wide else 3
                    for j in range(rows):
                        num=(12 if wide else 9)+j%2
                        for k in range(num):
                            h=run/rows
                            with b.at(((k-(num-1)/2)*w/num,.08,.01+(j+.53)*h+b.r.uniform(-.024,.024)),(4,0,b.r.uniform(-2,2))):
                                box(b,(0,0,0),(w/num-.006,.062,h*1.19),shade('535354',b.r.uniform(.67,1.31)),'slate',.008 if j==rows-1 else 0)
            box(b,(0,-rise-.04,depth),(w+.05,.136,.138),heart,W,.022)
            if not b.low:
                for x in (-w*.39,-w*.19,w*.34):
                    growth(b,x,.11-rise,depth-.03,w*.077,.04,6)
                    growth(b,x,.048-rise,depth+.046,w*.039,.02,3)
    box(b,(0,y+.104,z0),(w+.14,.143,.23),oak,W,.028)
def paper(b,x,y,z,w,h,ang,colour,bill=False):
    with b.at((x,y,z),(0,0,ang)):
        u=w*.5;v=h*.5
        if b.low:
            box(b,(0,0,0),(w,h,.019),colour,F);return
        q=[(-u,v),(-u-.01,-v+.047),(-u*.75,-v),(-.04,-v+.016),(-.023,-v+.071),(-.016,-v+.012),(u*.54,-v-.01),(u,-v+.065),(u,v-.012)]
        for a,d in zip(q,q[1:]+q[:1]):
            b.extr([(0,0),a,d],.014,F,colour)
        nail(b,(0,v-.044,.015),.019,iron)
        for j in range(4 if not bill else 3):
            yy=-v+.087+.035*j
            for k in range(3):
                xx=(k-1)*w*.24
                box(b,(xx,yy,.009),(b.r.uniform(.12,.23)*w,.012,.006),ink,P)
        if bill:
            for s in sides:box(b,(s*.207,0,.009),(.011,.642,.007),ink,P)
            with b.at((0,.053,.011)):
                b.extr([(-.127,-.107),(-.113,-.054),(0,.012),(.12,-.055),(.141,-.107)],.01,P,ink)
                b.extr([(-.092,0),(-.087,.101),(-.033,.158),(.052,.136),(.086,.05),(.044,-.057),(-.038,-.069)],.01,P,ink)
                for s in sides:
                    with b.at((s*.036,.049,.007),(0,0,16*s)):
                        box(b,(0,0,0),(.044,.011,.008),colour,F)
                box(b,(0,.202,0),(.358,.016,.01),ink,P)
                for j in range(6):box(b,((j-2.5)*.056,.246,0),(.037,.05 if j%3 else .034,.009),ink,P)
        if bill or ang<0:
            rod(b,(u-.055,-v+.09,.006),(u-.055,-v+.09,.032),.044,'812e2a',P,9)
            nail(b,(u-.055,-v+.09,.031),.024,'a24935')
def quest(b):
    gable(b,2.55,3.03,.643,.386)
    if not b.low:
        for x in [-1.39,1.39,-.82,.82]:
            box(b,(x,2.116,.646),(.083,.174,.151),iron,M,.01)
            nail(b,(x,2.125,.724),.024)
        for x in [-.66,.58]:chip(b,x,.846,.191,.79)
    for s in sides:
        x=s*1.128
        foot(b,x,0,.384)
        box(b,(x,1.24,0),(.264,2.24,.279),heart,W,.03)
        if not b.low:
            b.colbox((x,.7,0),(.36,2.6,.35))
            beam(b,(x, .46,0),(x*.64,.857,0),.127,.14)
            for y in [.47,1.94]:
                box(b,(x,y,0),(.286,.082,.302),iron,M)
                for dx in [-.071,.071]:nail(b,(x+dx,y,.157))
            chip(b,x,.68,.14,.39,vert=True)
    for y in (.834,2.014):
        box(b,(0,y,.01),(2.82,.156,.356),oak,W,.021)
        if not b.low:
            for x in [-1.12,1.12]:nail(b,(x,y,.191),.046)
    if not b.low:
        b.colbox((0,1.47,0),(2.21,1.23,.2))
        for j in range(9):
            x=.223*(j-4)
            box(b,(x,1.415,.008),(.221,1.088,.119),shade(oak,b.r.uniform(.62,1.2)),W,.011)
            for k in range(3):
                nail(b,(x+b.r.uniform(-.085,.085),b.r.uniform(.94,1.89),.057),.011,pitch)
            chip(b,x,.99,.068,.27,vert=True)
    else:box(b,(0,1.42,.006),(2.1,1.16,.124))
    if not b.low:
        beam(b,(-1.03,.889,-.081),(1.03,1.977,-.081),.139,.112,heart,W,.012)
    for i,(x,y,w,h,a) in enumerate([(-.61,1.61,.52,.57,8),(-.33,1.42,.44,.48,-4),(.38,1.52,.52,.65,-12),(.71,1.27,.418,.47,7),(-.69,1.18,.37,.394,-9),(.677,1.694,.331,.317,-4),(-.065,1.419,.507,.715,4)]):
        paper(b,x,y,.081+.016*i,w,h,a,['b29772','967453','a18a69','ceb690','d3b284','c5ab82','ebcf97'][i],i==6)
    beam(b,(1.09,1.967,.085),(1.09,1.967,.763),.064,.064,iron,M)
    lantern(b,1.08,1.56,.706,.82)
    if not b.low:b.mark('warm',(1.08,1.56,.73))

def arc(b,x,y,z,a,d,section,c,l,n):
    # Section traverses from inside to outside along the top
    T=[];K=len(section)
    def p(i,j):
        t=a+(d-a)*i/n;r,h=section[j%K]
        return [x+r*sin(t),y+h,z+r*cos(t)]
    for i in range(n):
        for j in range(K):
            A,B_,C,D=p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)
            T.extend([[A,D,C],[A,C,B_]])
    if d-a<6.282:
        for i in (0,n):
            for k in range(1,K-1):
                q=[p(i,0),p(i,k),p(i,k+1)]
                T.append(q if i==n else q[::-1])
    b.tri(T,None,None,l,c)
def hoop(b,p,r,w,h,c,l,n=24):
    arc(b,*p,0,2*pi,[(r-w,h),(r,h),(r,-h),(r-w,-h)],c,l,n)
def well(b):
    wet='454346'
    if b.low:
        hoop(b,(0,.577,0),1.186,.352,.337,shale,S,18)
        hoop(b,(0,-.3,0),1.253,.39,.562,wet,S,16)
        hoop(b,(0,1.01,0),1.288,.51,.138,'82776a',S,18)
    else:
        for j in range(4):
            y=[-.856,.25,.548,.846][j];h=[1.096,.289,.292,.278][j]
            m=[11,13,11,14][j]
            for k in range(m):
                a=(k+j*.38)*2*pi/m
                ro=(1.31 if j==3 else 1.202)+b.r.uniform(-.025,.024);ri=.767 if j==3 else .862
                t=b.r.uniform(.027,.056)
                sec=[(ri,.018),(ri,h-t),(ri+t,h),(ro-t,h),(ro,h-t),(ro,.034),(ro-.041,0),(ri+.023,0)]
                arc(b,0,y,0,a,a+2*pi/m-.009,sec,shade([wet,shale,shale,'908374'][j],b.r.uniform(.75,1.12)),S,3)
        for a in [.15,.2,.245,2.76]:
            with b.at(r=(0,degrees(a),0)):
                line(b,[(0,1.061,.773),(0,1.12,.815),(0,1.118,1.26),(0,1.07,1.29)],.012,wet,S,5)
        for j in range(18):
            a=j*.349
            b.rock((1.28*sin(a),.008,1.252*cos(a)),(.266,.115,.239),'basalt',shade(wet,b.r.uniform(.6,1.11)),1)
        for s in sides:
            b.colbox((s*.66,.48,0),(1.23,1.18,1.95))
            growth(b,.94*s,.08,.846,.22,.14,7)
    rod(b,(0,-.14,0),(0,.052,0),.896,'19181d','glassdark',10 if b.low else 24)
    for s in sides:
        x=1.046*s
        box(b,(x,1.981,0),(.224,1.798,.257),heart,W,.026)
        beam(b,(x,2.312,0),(x*.56,2.76,0),.128,.162,oak)
        if not b.low:
            for y in [1.185,2.042,2.72]:
                box(b,(x,y,0),(.249,.112,.274),iron,M,.009)
                nail(b,(x,y,.142))
            chip(b,x,1.563,.13,.538,vert=True)
    box(b,(0,2.785,0),(2.782,.196,.34),oak,W,.03)
    box(b,(0,2.929,0),(2.96,.123,.426),heart,W,.024)
    rod(b,(-1.298,2.042,0),(1.374,2.042,0),.128,oak,W,8 if b.low else 24)
    beam(b,(1.338,2.04,0),(1.338,1.682,.238),.088,.081,iron,M)
    rod(b,(1.30,1.682,.238),(1.623,1.682,.238),.055,oak,W,6)
    if not b.low:
        for x in (-1.216,-.824,.807,1.236):rod(b,(x-.042,2.042,0),(x+.042,2.042,0),.152,iron,M,12)
        growth(b,-.968,2.994,0,.34,.158,11)
        pts=[]
        for j in range(111):
            t=j*pi*2/10
            pts.append((-.44+.005*j,2.042-.155*sin(t),.155*cos(t)))
        line(b,pts,.029,cord,F,6)
    else:rod(b,(-.44,2.042,0),(.113,2.042,0),.18,cord,F,6)
    if not b.low:
        for x in [-1.045,1.045]:
            box(b,(x,2.861,0),(.098,.285,.448),iron,M,.012)
            nail(b,(x,2.806,.229),.039)
            tuft(b,(x,.023,.976),.177)
        for x in [-.65,.63]:
            growth(b,x,.049,1.152,.173,.035,6)
        for a in [.55,-.32,-1.117,2.52]:
            with b.at(r=(0,degrees(a),0)):
                line(b,[(0,1.121,1.12),(-.046,1.125,1.221),(-.025,1.11,1.277),(-.074,.959,1.309),(-.013,.904,1.308)],.011,'39383a',S,5)
    rod(b,(.11,2.05,.153),(.11,1.624,.153),.026,cord,F,6)
    with b.at((.11,1.01,.153),(0,18,0)):
        lat(b,(0,0,0),[(0,.173),(.394,.229),(.394,.2),(.04,.153)],oak,W,7 if b.low else 16)
        line(b,[(-.212,.326,0),(-.211,.471,0),(0,.635,0),(.21,.473,0),(.212,.326,0)],.023,iron,M,5)
        if not b.low:
            for y,r in [(.065,.193),(.33,.232)]:hoop(b,(0,y,0),r,.018,.024,iron,M,16)





def forge(b):
    gable(b,3.852,5.87,2.027,.791,0,True)
    for s in sides:
        for z in [-1.722,1.743]:
            x=s*2.45
            box(b,(x,1.632,z),(.313,3.26,.312),heart,W,.033)
            beam(b,(x,2.09,z),(x*.67,2.998,z),.169,.19)
            if b.low:continue
            foot(b,x,z,.525)
            b.colbox((x,1.28,z),(.406,3.55,.406))
            for y in [.496,2.21,2.924]:
                box(b,(x,y,z),(.348,.136,.34),iron,M,.012)
                nail(b,(x,y,z+.177),.041)
            chip(b,x,1.27,z+.157,1.117,vert=True)
        box(b,(0,2.988,s*1.75),(5.74,.242,.293),oak,W,.028)
        if not b.low:
            box(b,(s*2.455,3.003,0),(.276,.22,4.16),heart)
            beam(b,(s*2.45,2.23,1.74),(s*2.45,3.048,.916),.184,.167)
            beam(b,(s*2.45,2.23,-1.74),(s*2.45,3.048,-.916),.184,.167)
            b.mark('warm',(s*2,2.3,2))
        rod(b,(2*s,2.66,2),(2*s,3.044,2),.021,n=4 if b.low else 8)
        lantern(b,s*2,2.3,2,.914)
    with b.at((-1,0,-.857)):
        box(b,(0,.132,0),(2.035,1.924,1.807),shale,'ashlar',.054)
        box(b,(0,1.115,.061),(2.218,.218,2.05),'565054',S,.035)
        box(b,(0,1.737,-.748),(2.031,1.097,.333),'30292b','bricks')
        box(b,(0,2.681,-.092),(2.183,1.068,1.774),'484048',M,.047,.478)
        box(b,(0,2.168,-.081),(2.254,.198,1.821),iron,M,.027)
        box(b,(0,4.164,-.104),(1.07,2.186,.904),shale,'ashlar',.036)
        box(b,(0,5.241,-.104),(1.241,.208,1.042),'423c3b',S,.026)
        for s in sides:box(b,(s*.894,1.688,-.139),(.337,.96,1.46),'4d4241','bricks')
        if b.low:
            b.box((0,1.328,.221),(1.234,.264,.912),P,'ff762e',emit=1.35)
        else:
            b.colbox((0,1.171,0),(2.112,3.58,1.868))
            b.mark('warm',(0,1.52,1.027))
            for j in range(4):
                for i in range(3+j%2):
                    w=2.065/(3+j%2)
                    box(b,(-1.032+w*(i+.5),.135+.244*j,.904),(w-.011,.231,.143),shade(shale,b.r.uniform(.71,1.23)),S,.017)
            for i in range(10):
                nail(b,(-.993+.221*i,2.173,.836),.037)
            for s in sides:
                beam(b,(s*.938,2.226,.76),(s*.446,3.127,.371),.09,.097,iron,M,.012)
                for j in range(3):
                    box(b,(s*.89,1.37+j*.292,.61),(.351,.273,.18),shade('634f47',1-.26*j),'bricks')
            for j in range(53):
                x=b.r.uniform(-.606,.606);z=b.r.uniform(-.357,.784)
                hot=b.r.random()<.49
                b.rock((x,1.245+.096*(1-abs(x)),z),(.188,.144,.16),P if hot else 'clinker',b.r.choice(['de541b','ff9e3d','e76c21']) if hot else '342a31',1,emit=b.r.uniform(1.18,1.7) if hot else 0.)
            for j in range(7):
                x=b.r.uniform(-.5,.5)
                b.loft([((x,1.31,.33),.145,.115),((x+.046,1.476,.32),.077,.073),((x-.022,1.607+b.r.uniform(0,.285),.33),.008,.01)],P,'ff8b32',5,False,emit=1.31)
            # Side draught bellows, hinge against the tuyere
            rod(b,(.94,1.337,.25),(1.672,1.337,.25),.087)
            box(b,(1.591,.62,.258),(.192,1.32,.165))
            for j in range(6):
                with b.at((1.57,1.202+j*.071,.25),(0,0,j*3-6)):
                    box(b,(0,0,0),(.89-.064*(j%2),.116,.51),pitch if j%2 else heart,'leather' if j in range(1,5) else W,.022)
            beam(b,(1.51,1.59,.25),(2.316,1.728,.25),.083,.099)
    # Stake, hardy hole, steel face and tapered horn
    with b.at((-.654,0,1.543),(0,-13,0)):
        lat(b,(0,0,0),[(-.225,.398),(.119,.37),(.53,.302),(.69,.319)],heart,'bark',7 if b.low else 24)
        box(b,(0,.714,0),(.532,.13,.394),iron,M,.022)
        box(b,(0,.858,0),(.354,.218,.292),iron,M,.026,.72)
        box(b,(.042,1.012,0),(.735,.204,.32),iron,M,.021)
        rod(b,(-.285,1.002,0),(-.784,1.087,0),.158,blade,M,6 if b.low else 16,.017)
        if not b.low:
            b.colbox((0,.51,0),(.724,1.116,.63))
            for y,r in [(.134,.374),(.599,.32)]:hoop(b,(0,y,0),r,.025,.034,iron,M)
            box(b,(.034,1.132,0),(.758,.057,.342),blade,M,.012)
            box(b,(.295,1.16,0),(.074,.005,.074),pitch,M)
            beam(b,(-.05,1.2,.023),(.366,1.206,.249),.057,.058,oak)
            box(b,(-.012,1.253,.03),(.162,.192,.299),iron,M,.021)
    with b.at((1.381,0,1.132),(0,-12,0)):
        box(b,(0,.196,0),(1.389,.41,.827),heart)
        for s in sides:
            box(b,(0,.437,.396*s),(1.461,.475,.104),oak,W,.017)
            box(b,(s*.658,.436,0),(.105,.48,.724),oak,W,.017)
            if not b.low:
                for z in [-.44,.44]:
                    box(b,(s*.531,.373,z),(.103,.648,.051),iron,M,.008)
                    for y in [.14,.581]:nail(b,(s*.531,y,z+.029))
        box(b,(0,.596,0),(1.236,.055,.711),'353f45','glassdark')
        if not b.low:b.colbox((0,.317,0),(1.48,.695,.904))
    # Gate leaf resting on the back sill, one end unfinished
    box(b,(1.348,.133,-1.563),(2.27,.312,.335),heart)
    for y in [.42,1.51]:
        box(b,(1.469,y,-1.455),(1.72,.106,.097),iron,M,.014)
    for j in (range(7) if not b.low else [0,1,3,5,6]):
        x=.7+j*.254;h=1.66+sin(j*pi/6)*.396
        box(b,(x,h*.5+.136,-1.505),(.061,h,.067),iron,M)
        if b.low:continue
        if j<5:rod(b,(x,h+.128,-1.505),(x,h+.321,-1.505),.077,blade,M,4,.005)
        for y in [.42,1.51]:nail(b,(x,y,-1.402))
        if j<4:
            line(b,[(x+.246-t*.032,1.38-.41*t/7+.13*sin(t*pi/5),-1.502) for t in range(9)],.022,iron,M,5)
    if b.low:return
    b.colbox((1.369,1,-1.535),(2.26,2,.284))
    box(b,(2.429,1.874,0),(.14,.166,3.452))
    for j in range(6):
        z=-1.11+j*.385
        rod(b,(2.136,1.92,z),(2.43,1.92,z),.034)
        if j%2:
            for s in sides:
                line(b,[(2.202,2.014,z+s*.052),(2.202,1.862,z-s*.045),(2.202,1.731,z),(2.202,1.068,z+s*.092)],.026,blade,M,5)
        else:
            rod(b,(2.228,1.143,z),(2.228,2.027,z),.038,oak,W)
            box(b,(2.228,1.996,z),(.166,.18,.301),iron,M,.018)
    for j in range(11):
        with b.at((-2.42,.064+j*.009,.453),(0,b.r.uniform(-31,31),0)):
            box(b,(b.r.uniform(-.167,.173),0,0),(.099,.069,b.r.uniform(.514,1.41)),russet if j%3==0 else iron,M,.008)
    # Spare stock and offcuts by the coal bin
    for j in range(5):
        rod(b,(-2.68+j*.072,.003,-1.192),(-2.436+j*.043,.751+.147*j,-1.607),.033,blade if j%3==1 else iron,M,6)
    for j in range(3):
        with b.at((1.971+j*.064,.093+j*.019,.314),(7,13*j,22)):
            hoop(b,(0,0,0),.236,.028,.024,iron,M,18)


green='597261';deep='374940'; high='84927a';bronze='bb8c50'
def sculpture(b,rows,c=green,n=12,fac=0,cloth=0,layer=M):
    # Horizontal sections allow a sweeping hem independent of the line of the spine.
    V=[];K=[]
    for j,(x,y,z,w,d) in enumerate(rows):
        a=np.arange(n)*2*pi/n
        f=1+cloth*(.74*np.cos(9*a+j*.35)+.26*np.cos(15*a-j*.2))
        V.append(np.stack([x+np.sin(a)*w*f,y+cloth*(np.cos(a*3+j*.23)*.68+.32*np.sin(a*7)),z+np.cos(a)*d*f],1))
        K.append(np.array([shade(c,1+fac*sin(5*t+j*.28)+.13*cos(t-.53)) for t in a]))
    T=[];C=[];N=[]
    for j in range(len(rows)-1):
        for k in range(n):
            h=(k+1)%n
            for tr in [[(j,k),(j,h),(j+1,h)],[(j,k),(j+1,h),(j+1,k)]]:
                T.append([V[u][v] for u,v in tr]);C.append([K[u][v] for u,v in tr])
    b.tri(T,None,None,layer,np.array(C))
    for j in [0,-1]:
        b.poly(V[j],[tuple(range(n)) if j else tuple(reversed(range(n)))],layer,c,orient=False)
def limb(b,rows,c=green,n=12):
    b.loft([(p[:3],p[3],p[4] if len(p)>4 else p[3],1) for p in rows],M,c,n)
def statue(b):
    # Split octagonal dais and a worn central pier.
    for j,(y,h,w,d) in enumerate([(-.88,1.091,1.991,1.627),(.204,.234,1.728,1.386),(.423,.192,1.476,1.171),(.601,.727,1.195,.925),(1.318,.17,1.325,1.003)]):
        t=d*.35
        q=[(-w+t,d),(w-t,d),(w,d-t),(w,t-d),(w-t,-d),(t-w,-d),(-w,t-d),(-w,d-t)]
        if not b.low and j<3:
            for k in range(8):
                a=np.array(q[k]);z=np.array(q[(k+1)%8])
                parts=4 if k%4==0 else 2 if k%2==0 else 1
                for f in range(parts):
                    A=a+(z-a)*f/parts;D=A+(z-a)*.994/parts
                    b.prism([A,D,D*.5,A*.5],y,y+h+b.r.uniform(-.009,.009),S,shade('83796a',b.r.uniform(.76,1.14)),bev=.034)
            box(b,(0,y+h*.5,0),(w,h,d),shale,S)
        else:b.prism(q,y,y+h,S if j!=3 else 'basalt','787269' if j!=3 else '514f4a',bev=.04)
    if not b.low:
        for y,w,h,d in [(.118,3.48,.26,3),(.368,3,.22,2.57),(.555,2.694,.184,2.103),(1.02,2.197,.914,1.833),(2.899,1.637,2.968,1.302)]:
            b.colbox((0,y,0),(w,h,d))
        for x in [-1.725,1.565]:
            growth(b,x,.042,1.425,.285,.189,12)
            tuft(b,(x,.006,1.422),.242)
        box(b,(0,.976,.939),(1.36,.47,.057),deep,M,.022)
        for x in [-.592,.592]:
            for y in [.832,1.122]:nail(b,(x,y,.973),.032,high)
        for j in range(14):
            chip(b,b.r.uniform(-.512,.512),b.r.uniform(.861,1.1),.97,b.r.uniform(.041,.145),high)
        for x in [-.925,-.78,.922]:candle(b,x,.611,1.013,b.r.uniform(.073,.151))
        b.mark('warm',(-1.58,3.44,1.26))
    # The ferryman's widow, holding the light out to sea
    robe=[(-.088,1.51,-.142,1.149,.805),(-.06,1.733,-.148,1.113,.71),(.028,2.462,-.106,.876,.61),(.03,3.298,-.075,.683,.478),(.052,3.94,0,.547,.404),(.014,4.571,0,.723,.484),(0,4.857,-.022,.763,.411),(-.072,5.023,-.021,.332,.266)]
    head=[(-.159,5.126,.318,.144,.147),(-.14,5.266,.263,.257,.261),(-.123,5.463,.21,.348,.342),(-.13,5.656,.176,.36,.364),(-.121,5.907,.097,.342,.362),(-.141,6.048,.024,.167,.192)]
    hood=[(-.058,4.641,-.242,.749,.396),(.006,5.017,-.171,.577,.448),(-.085,5.592,-.128,.482,.477),(-.115,5.931,-.009,.462,.524),(-.101,6.143,-.065,.327,.347),(-.137,6.221,-.107,.118,.153)]
    sleeve=[(-.538,4.729,.012,.341),(-.828,4.487,.127,.332),(-1.063,4.052,.331,.272),(-1.319,3.998,.701,.316)]
    other=[(.512,4.721,.049,.322),(.851,4.438,.144,.323),(1.083,4.025,.428,.318),(.918,3.991,.69,.29),(.371,4.124,.699,.194)]
    if b.low:
        sculpture(b,robe[::2]+robe[-1:],green,10)
        sculpture(b,hood,deep,8)
        sculpture(b,head[::2],high,6)
        limb(b,sleeve,green,6);limb(b,other,green,6)
        limb(b,[(-1.21,4,.6,.156),(-1.58,3.954,1.25,.131)],bronze,6)
        lantern(b,-1.58,3.44,1.26,1.09)
        return
    sculpture(b,robe,green,60,.31,.11)
    sculpture(b,hood,deep,32,.28,.026)
    sculpture(b,head,'788c75',24,.13)
    limb(b,[(-.053,4.912,0,.226),(-.124,5.386,.134,.244)])
    for s in sides:
        # Fold of veil framing the cheeks and turning back to the clasp.
        limb(b,[(-.112,6.087,.312,.112),(-.108+.31*s,5.975,.378,.112),(-.109+.441*s,5.657,.323,.087),(-.103+.437*s,5.237,.293,.125),(.58*s,4.947,.298,.178),(.47*s,4.726,.432,.139),(-.127,4.48,.503,.086)],green)
        with b.at((-.14,5.52,.544),(-7,-6,0)):
            limb(b,[(.024*s,.051,.008,.039),(.146*s,.072,-.014,.058),(.269*s,.04,-.093,.019)],green,8)
            limb(b,[(.051*s,-.014,.004,.013),(.128*s,-.033,-.002,.021),(.22*s,-.006,-.053,.008)],deep,8)
            limb(b,[(.041*s,-.053,0,.008),(.152*s,-.059,-.02,.018),(.217*s,-.04,-.068,.005)],high,8)
        # Heavy mantle and pleated lapels over the sleeves
        for j in range(3):
            limb(b,[(-.124,4.413-j*.115,.487,.073),(.487*s,4.607-j*.109,.466,.106),(.789*s,4.774-j*.122,.289,.137),(.74*s,4.94-j*.13,-.016,.14),(.55*s,4.851-j*.114,-.413,.167),(.124*s,4.536-j*.11,-.481,.098)],green if j!=1 else deep)
        for j in range(4):
            limb(b,[(s*(.18+.095*j),4.816,-.346,.119),(s*(.491+.131*j),4.281,-.314,.142),(s*(.575+.095*j),3.587,-.41,.155),(s*(.805+.08*j),2.438,-.48,.159),(s*(.9+.078*j),1.6+.227*j,-.57,.15)],deep if j%2 else green)
    sculpture(b,[(-.182,5.331,.541,.064,.056),(-.17,5.392,.571,.084,.082),(-.153,5.573,.533,.048,.04)],'899579',8)
    limb(b,[(-.251,5.271,.494,.006),(-.17,5.271,.53,.022),(-.085,5.261,.501,.006)],deep,8)
    limb(b,[(-.222,5.238,.492,.011),(-.17,5.236,.518,.019),(-.102,5.237,.496,.007)],high,8)
    for j in range(3):
        limb(b,[(-.507,5.873+.034*j,.318,.032),(-.274,5.81+.04*j,.541,.035),(-.128,5.748+.042*j,.569,.029),(.077,5.822+.047*j,.542,.034),(.239,5.856+.041*j,.313,.032)],high if j==1 else green,8)
    for j in range(4):
        limb(b,[(-.557,4.2-j*.164,.04,.072),(-.382,3.852-j*.158,.379,.074),(.122,3.564-j*.131,.456,.084),(.657,3.374-j*.057,.172,.097)],deep if j==0 else green)
    for j in range(5):
        limb(b,[(.64,3.372,.17,.086),(.585-j*.068,3.002,.257+j*.052,.112),(.21-j*.218,2.523,.452-j*.03,.147),(-.215-j*.189,1.992,.498-j*.081,.153),(-.248-j*.195,1.479,.541-j*.126,.144)],deep if j==4 else green)
    for i in range(3):
        limb(b,[(.697+i*.089,4.606-i*.148,.301,.146),(.719+i*.092,4.347-i*.17,.478,.116),(.832+i*.085,4.308-i*.18,.442,.086),(1.036+i*.095,4.383-i*.139,.211,.125)],green)
    rod(b,(-.124,4.446,.458),(-.124,4.446,.631),.163,high,M,24,.121)
    nail(b,(-.124,4.446,.64),.087,deep)
    limb(b,sleeve,green,20);limb(b,other,green,20)
    limb(b,[(-1.19,4.009,.537,.291),(-1.319,3.998,.701,.342),(-1.358,3.994,.759,.311)],high,20)
    # Open fingers curled around the lamp's bail
    limb(b,[(-1.269,4.014,.682,.154),(-1.428,4.007,.928,.142),(-1.55,3.994,1.122,.183,.112),(-1.572,3.961,1.269,.172,.099)],bronze)
    for i in range(4):
        x=-1.707+i*.088;z=1.316-.024*abs(i-1)
        limb(b,[(x,3.994,1.158,.047),(x,3.981,z,.047),(x+.009,3.899,z+.021,.042),(x+.019,3.839,z-.042,.031)],bronze,9)
        limb(b,[(.425,4.066+i*.057,.766,.041),(.224,4.079+i*.061,.716,.04),(.091+.028*abs(i-1),4.103+i*.059,.623,.029)],high,9)
    limb(b,[(-1.406,4,.996,.086),(-1.338,3.945,1.145,.066),(-1.372,3.887,1.229,.046)],bronze)
    limb(b,[(.561,4.09,.72,.177),(.323,4.162,.688,.133)],green)
    lantern(b,-1.58,3.44,1.26,1.09)
    # Interlocked switch nest, eggs
    lat(b,(.876,4.241,.531),[(0,.119),(.154,.287),(.207,.261),(.078,.104)],heart,W,15)
    for j in range(16):
        a=j*2.4
        line(b,[(.876+(.181+j*.006)*sin(a+i*.384),4.289+j*.009+.036*sin(i*2+j),.531+(.181+j*.006)*cos(a+i*.384)) for i in range(8)],.018,shade(oak,b.r.uniform(.58,1.42)),W,4)
    for i in range(3):
        x=.876+.096*cos(2.094*i);z=.531+.096*sin(2.094*i)
        limb(b,[(x,4.348,z,.041),(x,4.426,z,.071),(x,4.489,z,.047),(x,4.514,z,.009)],'cab99a',8)



def wheel(b):
    with b.at(r=(0,0,90)):
        hoop(b,(0,0,0),.621,.036,.083,iron,M,18 if b.low else 36)
        if b.low:hoop(b,(0,0,0),.59,.091,.067,oak,W,16)
        else:
            for j in range(10):
                arc(b,0,0,0,j*pi/5+.001,(j+1)*pi/5-.001,[(.483,.052),(.497,.074),(.59,.074),(.59,-.074),(.497,-.074),(.483,-.052)],shade(oak,b.r.uniform(.8,1.18)),W,3)
        for j in range(5):
            with b.at(r=(0,36*j,0)):
                box(b,(0,0,0),(.067,.084,1.047),split,W,.013)
                if not b.low:
                    for s in sides:
                        rod(b,(0,-.086,.541*s),(0,.086,.541*s),.024,blade,M,6)
        lat(b,(0,0,0),[(-.17,.101),(-.117,.144),(.117,.144),(.17,.101)],heart,W,8 if b.low else 24)
        if not b.low:
            for s in sides:
                rod(b,(0,s*.11,0),(0,s*.181,0),.141,iron,M,12,.115)
                rod(b,(0,s*.176,0),(0,s*.212,0),.081,blade,M,8,.066)
                rod(b,(-.088,s*.208,0),(.088,s*.208,0),.019,russet,M,6)
                hoop(b,(0,s*.185,0),.106,.019,.014,'62524a',M,12)
def cart(b,loaded):
    if not b.low:
        b.colbox((0,1.058 if loaded else .865,-.67),(1.766,1.712 if loaded else 1.245,2.07))
    if b.low:box(b,(0,.762,-.67),(1.535,.139,2.116),oak)
    else:
        for j in range(7):
            box(b,((j-3)*.215,.762,-.67),(.212,.125,2.116),shade(oak,b.r.uniform(.79,1.29)),W,.011)
    rod(b,(-1.008,.62,-.67),(1.008,.62,-.67),.103,iron,M,6 if b.low else 16)
    for s in sides:
        x=.561*s
        box(b,(x,.591,.031),(.134,.171,3.511),oak,W,.024)
        box(b,(x,.302,.232),(.121,.604,.144),heart,W,.019)
        if not b.low:
            b.mark('wheel',(.94*s,.62,-.67))
            b.colbox((x,.605,1.053),(.154,.189,1.452))
            box(b,(x,.069,.232),(.158,.145,.175),iron,M)
            beam(b,(x,.147,.227),(x,.577,.64),.083,.085)
            for z in [.276,1.379,1.687]:
                box(b,(x,.588,z),(.159,.188,.111),iron,M,.011)
                nail(b,(x,.681,z+.047),.021)
            for j in range(7):
                box(b,(x,.593,1.444+j*.034),(.148,.181,.025),cord,F)
        for j in range(1 if b.low else 3):
            y=1.081 if b.low else .919+.171*j
            h=.524 if b.low else .164
            c=oak if j!=1 else '68472f'
            box(b,(.707*s,y,-.67),(.081,h,2.106),c,W,.012)
            box(b,(0,y,-.67+s*.989),(1.34,h,.091),c,W,.012)
        box(b,(s*.704,1.39,-.67),(.162,.095,2.201),split,W,.021)
        if b.low:
            beam(b,(-.459,.851,-.67+1.062*s),(.452,1.328,-.67+1.062*s),.085,.069,split,W)
            box(b,(0,1.391,-.67+1.043*s),(1.398,.096,.137),heart)
            box(b,(x,.589,1.562),(.152,.189,.331),heart)
            box(b,(x,.069,.232),(.158,.145,.175),iron,M)
            beam(b,(x,.147,.227),(x,.577,.64),.083,.085)
        for z in [-1.613,.275]:
            box(b,(s*.749,1.108,z),(.127,.746,.135),heart,W,.016)
            if b.low:continue
            for y in [.843,1.36]:
                box(b,(.744*s,y,z),(.157,.099,.168),iron,M,.009)
            with b.at((s*.813,0,z),(0,s*90,0)):
                for y in [.843,1.1,1.36]:nail(b,(0,y,0))
        if not b.low:
            z=-.67+s*1.043
            box(b,(0,1.391,z),(1.398,.096,.137),heart,W,.014)
            with b.at((0,0,z),(0,90-90*s,0)):
                for a in sides:
                    box(b,(.494*a,1.098,.017),(.084,.6,.048),iron,M,.008)
                    for y in [.864,1.295]:nail(b,(.494*a,y,.052))
                    chip(b,.386*a,.934,-.005,.36)
            with b.at((s*.749,0,-.66),(0,s*90,0)):
                for j in range(6):chip(b,b.r.uniform(-.63,.63),b.r.uniform(.846,1.294),0,b.r.uniform(.16,.48))
    if not b.low:
        for s in sides:
            for z in [-1.52,.194]:
                box(b,(s*.572,.688,z),(.152,.27,.119),iron,M,.01)
            with b.at((0,0,-.67+s*1.046),(0,90-90*s,0)):
                beam(b,(-.459,.851,.013),(.452,1.328,.013),.085,.069,split,W,.009)
                for u in [-1,1]:nail(b,(u*.351,1.09+u*.181,.056))
    if not b.low:
        for s in sides:
            with b.at((.801*s,.581,.251),(0,s*90,0)):
                # drop-leg pivot and pin
                rod(b,(0,0,-.299),(0,0,-.138),.068,iron,M,12)
                nail(b,(0,0,-.127),.037)
    if not loaded:return
    # A carrier's bundles beneath a tied down oilcloth, with a coopered keg and a rolled bed.
    box(b,(0,1.169,-.28),(1.286,.714,1.052),heart,W,.015)
    box(b,(0,1.412,-1.169),(1.229,1.192,.86),'867560',F,.064)
    if not b.low:
        for x in (-.506,.506):box(b,(x,1.179,.257),(.081,.71,.067),split,W,.01)
        for y in [.925,1.45]:box(b,(0,y,.264),(1.284,.077,.068),oak)
    with b.at((-.249,1.514,-.261),(0,-6,3)):
        lat(b,(0,0,0),[(0,.262),(.337,.321),(.711,.268)],oak,W,7 if b.low else 24)
        if not b.low:
            for y,r in [(.068,.287),(.52,.307),(.671,.284)]:hoop(b,(0,y,0),r,.019,.027,iron,M,20)
            for j in range(12):
                with b.at(r=(0,30*j,0)):
                    line(b,[(0,0,.262),(0,.337,.322),(0,.71,.269)],.006,pitch,W,4)
    lat(b,(.329,1.508,-.311),[(0,.246),(.294,.301),(.513,.246),(.607,.094),(.712,.152)],'b39870',F,7 if b.low else 16)
    if not b.low:
        lat(b,(.329,2.097,-.311),[(0,.125),(.04,.12)],heart,'leather',12)
        for j in range(5):
            with b.at((.329,1.508,-.311),(0,j*72,0)):
                b.loft([((0,.279,.282),.023,.023),((.021,.491,.236),.037,.037),((0,.589,.108),.011,.011)],F,'a78961',6)
    with b.at((0,1.829,-1.176),(-4,0,0)):
        b.loft([((x,y,0),w,d,1) for x,y,w,d in [(0,-.215,.713,.537),(0,.136,.684,.496),(.044,.319,.533,.409)]],F,'723e32',7 if b.low else 20,sq=.36)
    rod(b,(-.734,2.244,-1.185),(.723,2.244,-1.185),.171,'847059',F,7 if b.low else 24)
    if b.low:return
    for s in sides:
        x=.444*s
        line(b,[(x,.794,-1.74),(x,1.385,-1.794),(x,1.868,-1.703),(x,2.089,-1.569),(x,2.171,-1.336),(x,2.293,-1.35),(x,2.424,-1.209),(x,2.388,-1.061),(x,2.26,-1.008),(x,2.124,-.947),(x,1.956,-.61),(x,1.516,-.581)],.023,cord,F)
        line(b,[(.801*s,1.361,-1.48),(.732*s,1.868,-1.166),(.653*s,2.071,-.953),(.434*s,2.131,-.874),(0,2.154,-.938)],.023,cord,F)
        line(b,[(.782*s,1.422,.142),(.819*s,1.271,-.505),(.826*s,1.412,-1.46)],.019,cord,F)
        with b.at((.732*s,2.244,-1.185),(0,s*90,0)):
            line(b,[(cos(j*.61)*j*.007,sin(j*.61)*j*.007,0) for j in range(1,23)],.012,heart,F,4)


def raven(b,x,y,z):
    with b.at((x,y,z),(0,-21,0)):
        for s in sides:
            rod(b,(.04,0,s*.062),(0,.183,s*.058),.019,iron,M,5)
        limb(b,[(-.366,.073,0,.04),(-.128,.202,0,.102),(.04,.247,0,.156),(.159,.389,0,.119),(.172,.459,0,.038)],'23232a',6 if b.low else 16)
        rod(b,(.204,.388,0),(.426,.34,0),.068,iron,M,5,.009)
        if not b.low:
            for s in sides:
                for j in range(4):
                    limb(b,[(-.344+j*.023,.054+j*.029,.06*s,.016),(-.113,.156+j*.037,.106*s,.04),(.032,.244+j*.013,.126*s,.042)],shade('343440',.69+j*.135),6)
                rod(b,(.191,.4,s*.09),(.19,.4,s*.116),.019,cord,M,6)
def post(b,x,h):
    foot(b,x,0,.546)
    box(b,(x,h*.5,0),(.305,h,.323),heart,W,.033,.824)
    box(b,(x,h-.039,0),(.365,.133,.382),iron,M,.022)
    if b.low:return
    b.colbox((x,h*.5-.24,0),(.398,h+.65,.401))
    for y in (.546,1.72,h-.373):
        box(b,(x,y,0),(.333,.111,.35),iron,M,.015)
        for s in sides:nail(b,(x+.091*s,y,.182),.031)
    for a in [-.083,.061]:
        chip(b,x+a,.938,.158,.64,vert=True)
    for j in range(6):
        with b.at((x,1.477+j*.041,0),(0,0,j*1.72-4)):
            box(b,(0,0,0),(.327,.038,.34),shade(cord,.8-.057*j),F,.009)
    for j in range(2):
        limb(b,[(x+.09,1.58,.16,.038,.017),(x+.131+j*.061,1.416,.212,.041,.019),(x+.157+j*.098,1.23,.175,.045,.017),(x+.143+j*.118,.908+j*.13,.212,.037,.012)],'794537' if j==1 else '91806a',8)
def sign(b):
    post(b,0,3.627)
    raven(b,0,3.65,0)
    beam(b,(-1.515,3.246,.312),(.057,3.454,.212),.114,.121,heart)
    rod(b,(-1.29,3.092,.317),(-1.29,3.331,.317),.024)
    lantern(b,-1.29,2.67,.317,.854)
    if not b.low:b.mark('warm',(-1.29,2.67,.37))
    # Direction glyphs, incised and chalked
    glyph=[[(0,.15),(.1,.05),(.079,-.028),(0,-.047),(0,.15)],[(0,0),(.076,.076),(0,.157),(.02,0)],[(0,.143),(.094,.128),(.033,.062),(.092,0)],[(0,0),(.027,.165),(.124,.093),(.022,.057)],[(0,.159),(.111,.079),(0,0),(.024,.079),(.09,.155)]]
    for j,(s,y,ang,a,L) in enumerate([(1,3.127,7,6,1.81),(-1,2.736,3,-39,1.57),(1,2.336,-4,22,1.698),(-1,1.951,5,3,1.86)]):
        with b.at((0,y,.184-j%2*.364),(0,a,ang*s),(s,1,1)):
            q=[(-.218,-.167),(L-.271,-.167),(L,.005),(L-.271,.17),(-.218,.17)]
            b.extr(q,.136,W,[oak,'6c4931','70503b','795337'][j],bev=.021)
            if b.low:continue
            for face in sides:
                with b.at((0,0,0),k=(1,1,face)):
                    nail(b,(0,0,.076),.061)
                    for v in [-.12,.122]:
                        chip(b,.845,v,.069,1.139,pitch)
                    for k in range(5):
                        line(b,[(.252+.201*k+x,t-.077,.076) for x,t in glyph[(k+j*2)%5]],.013,'d2b483',P,5)
                    line(b,[(L-.341,-.094,.074),(L-.216,0,.074),(L-.341,.101,.074)],.018,cord,P,5)
                    nail(b,(L-.43,.099,.08),.02)
                    nail(b,(L-.43,-.099,.08),.02)
                    for k in range(3):
                        chip(b,b.r.uniform(.238,1.27),b.r.uniform(-.143,.129),.069,.161,pitch)
            box(b,(.116,0,0),(.056,.348,.152),iron,M,.009)
            box(b,(L-.43,0,0),(.045,.35,.149),iron,M,.008)
    if not b.low:
        beam(b,(-.577,3.376,.299),(-.067,2.883,.125),.085,.088)
        for j in range(8):
            b.rock((b.r.uniform(-.512,.52),.052,b.r.uniform(-.37,.327)),(.201,.138,.175),S,shale,1)
def lamp(b):
    post(b,-.608,4.186)
    beam(b,(-1.099,3.919,0),(1.12,4.193,0),.199,.249,oak,W,.025)
    beam(b,(-.61,2.732,0),(.427,4.106,0),.153,.166,heart,W,.023)
    lat(b,(-.608,4.194,0),[(0,.213),(.103,.209),(.144,.107),(.398,.016)],iron,M,6 if b.low else 12)
    lantern(b,.7,3.24,0,1.48)
    if not b.low:
        beam(b,(-.616,2.203,0),(-.616,2.696,0),.353,.363,iron,M,.04)
        for a in [2.28,2.62]:nail(b,(-.618,a,.193),.046)
    rod(b,(.7,3.872,0),(.7,4.186,0),.029)
    if b.low:
        line(b,[(-.57,2.852,0),(.117,3.187,0),(.4,3.881,0),(.94,4.145,0)],.045,iron,M,6)
        return
    b.mark('warm',(.7,3.24,.41))
    for x in [-.957,-.595,.677,1.034]:
        with b.at((x,4.056+x*.123,0),(0,0,7)):
            box(b,(0,0,0),(.136,.236,.301),iron,M,.018)
            nail(b,(0,0,.154),.041)
    for s in sides:
        z=s*.123
        line(b,[(-.613,2.787,z),(-.441,3.208,z),(-.114,3.616,z),(.321,3.941,z),(.81,4.031,z)],.038,iron,M,8)
        line(b,[(-.494,3.163,z),(-.252,3.495,z),(-.167,3.774,z),(-.287,3.872,z),(-.405,3.837,z),(-.447,3.722,z),(-.365,3.663,z)],.029,iron,M,8)
        line(b,[(-.76,3.901,z),(-1.021,3.769,z),(-1.138,3.562,z),(-1.044,3.419,z),(-.904,3.439,z),(-.87,3.534,z)],.041,iron,M,8)
        for y in [2.783,3.159,3.922]:
            nail(b,(-.602,y,z+.041),.044)
    for j in range(6):
        with b.at((.7,3.24,0),(0,60*j,0)):
            line(b,[(0,-.248,.243),(.114,.005,.231),(0,.218,.214)],.014,iron,M,6)
    for j in range(3):
        with b.at((.7,3.946+j*.069,0),(90,90*(j%2),0),(.76,1,1.28)):
            hoop(b,(0,0,0),.065,.028,.014,blade,M,12)
    for j in range(9):
        a=j*2*pi/9
        b.rock((-.615+.377*sin(a),.028,.32*cos(a)),(.219,.143,.163),'mossrock',shale,1)
    tuft(b,(-.285,.025,.216),.14)
for i,fn in enumerate((way,core,quest,well,forge,statue,lambda b:cart(b,True),lambda b:cart(b,False),wheel,sign,lamp)):
    if not args or (args[0]!='proof' and names[i] in args):build(i,fn)


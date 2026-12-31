"""Wayside studies. Run in background Blender. Optional arguments after --
country names, 'proof', 'plates', 'sheet', 'measure' or 'audit'. 'view' skips rebuilding.
For example -- view night refreshes just the reverse views. See NOTES.md.
"""
import sys, math, random, json, struct, runpy
from math import sin, cos, pi, tau
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from kit import B, norm, hexc, np, L, rot
from flora import sweep, pod, blade, mix, v, rad, X, Y
from PIL import Image, ImageDraw, ImageFont
import textures
Z=v(0,0,1)
out=H.parent/'pictures'
models=H.parent/'game'/'models'
countries='golden thorn bell salt high frost storm fjord silver violet ochre copper bone lion amber blossom'.split()
locations=['Tawny downs','Black pinewood','Cold coast','Salt pans','Snow roof','Ice country','Storm crags','Wet fjords','Paper-bark wood','Violet steppe','Red mesas','Red canyons','White dunes','Gold savannah','October woods','Blossom valley']
soil='907442 484335 657055 b99285 647283 99adba 4c5157 445539 695336 926652 a85638 b06643 c1aa82 996441 603526 59613c'.split()
U=random.uniform
def C(s):return s.split() if isinstance(s,str) and ' ' in s else s
def line(P,R,col,n=5,mat='paint',**kw):
    sweep(b,P,R,C(col),n,mat=mat,**kw)
def bead(p,r,c,n=6,round=.86,**kw):
    pod(b,p,(r,r,r) if np.isscalar(r) else r,C(c),n,roundness=round,soft=.72,**kw)
def count(k):
    return sum(len(d['p']) for ds in k.values() for d in ds)
def face(V,F,colors,mat='paint',soft=0,kind='s'):
    I=np.array(F);P=np.array(V)[I]
    N=None
    if soft:
        fn=norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))
        nn=np.zeros((len(V),3))
        for j in range(3):np.add.at(nn,I[:,j],fn)
        N=norm(soft*norm(nn)[I]+(1-soft)*fn[:,None])
    b.tri(P,N,None,mat,np.array(colors)[I],kind)
def skin(rings,colors,mat,soft=.24,cap=True,kind='s'):
    # Positive angle goes from x toward z. Rings travel upward or turn in over the lip.
    n=len(rings[0]);F=[]
    for i in range(len(rings)-1):
        for j in range(n):
            a=i*n+j;d=i*n+(j+1)%n
            F.extend([(a,a+n,d),(d,a+n,d+n)])
    if cap:
        t=(len(rings)-1)*n
        for i in range(1,n-1): F.extend([(0,i,i+1),(t,t+i+1,t+i)])
    face(np.vstack(rings),F,np.vstack(colors),mat,soft,kind)
def slab(p,r,c='ffffff',mat='cliff',yaw=0,slope=0,lean=0,rough=.13,n=9,farN=5,top=.88,soft=.21):
    # Cleaved, slightly undercut rim. A common bedding plane ties neighbouring fragments together.
    x,h,z=r
    if far and not farN:return
    if far:n=farN
    a=np.arange(n)*tau/n+.28
    d=np.stack((np.cos(a),a*0,np.sin(a)),1)
    d=np.sign(d)*np.abs(d)**.64
    d*=np.random.default_rng(int(931+abs(p[0])*300+abs(p[1])*97)).uniform(1-rough,1+rough,(n,1))
    S=[];T=[]
    for u,k,shade in ([(-1,1,.54),(1,top,.98)] if far else [(-1,.83,.42),(-.68,1,.66),(.58,top+.095,.90),(.87,top+.062,.97),(1,top,1.12)]):
        R=d*v(x*k,0,z*k)+v(lean*u,h*u)
        R[:,1]+=R[:,0]*slope+np.sin(a*3+u*.6)*min(h*.4,rough*x)*.38
        S.append(R@rot(0,yaw).T+p)
        T.append(hexc(c)*shade*(.94+.1*np.cos(a*4+.2))[:,None])
    skin(S,T,mat,soft)
def stone(p,r,c='ffffff',mat='mossrock',size=2):
    b.rock(p,r,mat,c,size,.36,.78,6)
    d=b.cur['s'][-1];d['n']=norm(d['n']+.46*norm((d['p']-(b.M@[*p,1])[:3])/np.array(r)))
    d['c'][...,:3]*=np.clip(.83+.3*(d['p'][...,1]-p[1])/r[1],.42,1.13)[...,None]
def shards(p,r,num,c='ffffff',mat='rubble',scale=.15):
    for i in range(num):
        a=U(0,tau);s=scale*U(.22,1)
        stone(p+rad(a)*r*U(.24,1),v(s,s*U(.38,1.2),s*U(.5,1.2)),c,mat,1)
def soilbank(x=.72,z=.42,c='b0a488',mat='dirt',p=v(),h=.095):
    line([p-Y*.75,p-Y*.09,p+Y*h],[0,(x,z),(x*.57,z*.61)],c,4 if far else 11,mat,jitter=.13,plane=True,cap=True,soft=.42)
def box(p,w,h,d):
    if not far:b.colbox((p[0],(h-.24)*.5,p[1]),(w,h+.24,d))
def sprig(p,r,h,pal,cell='broad',N=12,keep=2,lean=0,wide=.89,bend=.38):
    if far and not keep:return
    # Offset the roots, bow the blades, bury the inner cards in shade.
    phase=U(0,tau);pal=C(pal)
    for j in range(keep if far else N):
        a=j*2.39996+phase
        t=U(.14,1);d=rad(a)
        o=p+d*r*t*.26
        tip=rad(a,r*t,h*U(.67,1.2)*(1-.35*t))+X*lean
        side=norm(rad(a+pi/2)+Y*U(-.4,.4))
        co=mix(pal[0],pal[1],U(.04,.93))
        if j%5==0:co=hexc(pal[-1])
        l=np.linalg.norm(tip)
        b.card(o,tip,side,l*wide*(1.34 if far else U(.72,1.14)),l*(1.29 if far else 1),cell,co,norm(d*t+Y*.85),.66+.33*t,.21,min(.18,bend*.39) if far else bend,1 if far else 3)
        q=b.cur['l'][-1];g=1-q['uv'][...,1]
        q['c'][...,:3]*=(.36+.76*g)[...,None]
        q['n']=norm(q['n']+d*(g-.4)[...,None]*.47)
def bush(p,r,pal,N=24,keep=5,cell='broad'):
    x,h,z=r
    if not far:bead(p,r*.48,hexc(C(pal)[0])*.44,7)
    for i in range(keep if far else N):
        t=1-1.65*(i+.5)/(keep if far else N);a=2.39996*i+p[0]*11;d=rad(a,(1-t*t)**.5,t)*(.91+.25*sin(i*19.6))
        nn=norm(d+Y*.68);side=rad(a+1.57);up=norm(np.cross(side,nn)+d*.39)
        w=(x+z)*(.839 if far else U(.43,.78))
        o=p+r*d*.8-up*w*.52
        tint=mix(C(pal)[0],C(pal)[1],max(.09,t)*U(.56,1))
        b.card(o,up,side,w,w,cell,tint*1.72,nn,.79+.21*t,.23,.23,1 if far else 2)
def grass(p,r,h,n,col,wind=0,w=.022):
    if far:return
    for i in range(n):
        a=U(0,tau);d=rad(a);s=U(.3,1);k=U(.63,1.26)
        o=p+d*r*s*.33
        q=o+v(wind,k*h*(1-.66*s))+d*r*s
        blade(b,o,q,w*U(.52,1.48),C(col),h*s*.23,a,n=3,t=U(.35,.63))
def ear(p,h,d,c='af7c38 eeba60 ffe494',awns=True):
    q=p+d+Y*h
    if far:return
    line([p,p+Y*h*.61+d*.29,q],[.011,.007,.004],'62442b bf913d',3)
    f=norm(Y+d*2);l=U(.105,.19)
    line([q,q+f*l*.36,q+f*l*.85,q+f*l],[.01,.028,.018,0],c,4,ribs=.19)
    if awns:
        for j in range(5):
            a=rad(j*2.4,.038);t=q+f*l*(j*.15+.09)
            blade(b,t,t+f*.116+a,.008,C(c),.01,n=3)
def wood(P,R,n=6):
    line(P,R,'37211c 69422a 936439',n,'wood',ribs=.125,soft=.56,jitter=.11,twist=.19,cap=True)
def twig(p,q,w=.018):
    d=q-p;m=p+d*.53+rad(U(0,tau),.055,.035)
    wood([p,m,q],[w,w*.63,0],4)
    wood([m,m+d*.27+rad(U(0,tau),.125,.07)],[w*.56,0],3)
def moss(p,s,c='344324 657731 a5a94a',N=6):
    if far:return
    for j in range(N):
        k=U(.32,.68)
        o=p+s*rad(2.4*j,U(.16,.83),U(-.21,.21))
        line([o-Y*s[1]*k,o,o+Y*s[1]*k*.85],[(s[0]*k*.65,s[2]*k*.74),(s[0]*k,s[2]*k),(s[0]*k*.57,s[2]*k*.68)],c,5,'plaster',jitter=.27,twist=.29,soft=.81,cap=True)
def nest(p):
    line([p-Y*.04,p,p+Y*.054,p+Y*.046,p],[.09,.148,.165,.113,.069],'503024 ac783d 47231a',11,jitter=.13,plane=True)
    for i in range(23):
        a=i*2.4;o=p+rad(a,U(.118,.16),U(.004,.058))
        d=rad(a+1.57,U(.055,.119))
        line([o-d,o+rad(a,.014,.01),o+d],[.002,.009,0],random.choice(['b58041','d29e5d','714729']),3)
    for i in range(3):
        bead(p+rad(2.1*i,.041,.044),v(.03,.038,.028),'a39366 e7deb5',6)
def golden():
    soilbank()
    with b.at((-.26,.35,0),(3,-9,13)):
        slab(v(),(.35,.83,.245),'faf0ca','cliff',slope=.16,top=.78,n=10)
        if not far:
            stone(v(-.154,.76,.037),(.154,.123,.157),'ede2bd','cliff',1)
            for j in range(3):
                line([v(-.12+j*.062,.63,.241),v(-.15+j*.065,.52,.247)],[.018,.011],'35322b',4)
    box((-.29,0),.49,1.1,.37)
    P=[v(.18,-.23,-.15),v(.086,.33,-.18),v(.46,.77,-.12),v(.57,1,-.14)]
    wood(P,[.14,.084,.048,.013],3 if far else 8)
    for j,(x,y,z,s) in enumerate([(.42,1.057,-.12,.507),(.84,.774,.04,.344),(-.06,.81,-.29,.34),(.28,.54,.21,.29),(.96,.46,-.12,.23)]):
        o=v(x,y,z)
        if not far:
            wood([P[1],(P[1]+o)*.5-Y*.12,o],[.055,.029,.01])
            for k in range(4):twig(o-Y*.08,o+rad(k*2.4,s*1.23,U(-.146,.407)))
        bush(o,v(s,s*.7,s*.8),'686222 b7b132',16,6)
    sprig(v(-.78,0,.09),.32,.48,'97813c cf9e47','pine',9)
    if far:
        for x,z,h in [(-.8,.16,.72),(.65,.12,.43),(-.31,.32,.28)]:
            sprig(v(x,0,z),.28,h,'886931 d7a244','pine',1,5,wide=.5)
        return
    for x,z,h in [(-.8,.16,.65),(.65,.12,.43),(-.31,.32,.28)]:
        o=v(x,-.044,z)
        grass(o,.35,h,24,'4e4120 9c7e29 e9b64b',.1)
        for i in range(6):ear(o+rad(i*2.4,.14),h*U(.8,1.35),rad(i*3.7,.135)+X*.12)
    shards(v(-.32,0),v(.64,0,.47),8)
    nest(v(.072,.059,.382))
    moss(v(-.53,.19,.18),v(.25,.12,.16))

def build(name):
    global b,far
    b=B(60+countries.index(name))
    for far in (False,True):
        b.lod=far
        random.seed(813+countries.index(name))
        if far:
            with b.far():globals()[name]()
        else:globals()[name]()
    b.crisp()
    for k in (b.k,b.farv):
        for d in k['s']:
            g=np.clip(d['p'][...,1]/.22,0,1)
            d['c'][...,:3]*=(.64+.36*g)[...,None]
    P=np.vstack([d['p'] for ds in b.k.values() for d in ds]).reshape(-1,3)
    print('ASSET',name,count(b.k),count(b.farv),len(b.k.get('l',[])),P.min(0).round(2),P.max(0).round(2),flush=True)
    if 'measure' not in args:
        assert 2400<=count(b.k)<=3600 and 90<=count(b.farv)<=160
        assert 30<=len(b.k['l'])<=90
        b.save('fl_'+name+'_b',.32,16 if 'proof' not in args else 7)

def label(im,pos,s,size=23,color='#e4e3d7',bold=False):
    font=ImageFont.truetype('segoeuib.ttf' if bold else 'segoeui.ttf',size)
    ImageDraw.Draw(im).text(pos,s,font=font,fill=color)
def studio(names):
    import bpy, mathutils
    sys.argv=['preview.py','--']
    cfg=runpy.run_path(str(H/'preview.py'))
    S=cfg['S'];S.render.threads_mode='AUTO'
    S.cycles.samples=3 if 'proof' in args else 6
    S.cycles.transparent_max_bounces=48
    S.cycles.max_bounces=0
    S.render.use_persistent_data=True
    S.render.resolution_percentage=100
    S.render.image_settings.color_mode='RGB'
    S.view_settings.look='AgX - Medium High Contrast'
    S.view_settings.exposure=.27
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    def add(d):
        o=bpy.data.objects.new('stage',d);S.collection.objects.link(o);return o
    cam=add(bpy.data.cameras.new('eye'));S.camera=cam;cam.data.sensor_fit='HORIZONTAL'
    sun=add(bpy.data.lights.new('sun','SUN'));sun.data.angle=.105
    if not S.world.node_tree:S.world.use_nodes=True
    bg=S.world.node_tree.nodes['Background']
    bpy.ops.mesh.primitive_plane_add(size=1400)
    ground=bpy.context.object
    m=bpy.data.materials.new('soil');ground.data.materials.append(m)
    if not m.node_tree:m.use_nodes=True
    g=m.node_tree;bs=g.nodes['Principled BSDF']
    noise=g.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1.9
    g.links.new(g.nodes.new('ShaderNodeTexCoord').outputs['Object'],noise.inputs[0])
    ramp=g.nodes.new('ShaderNodeValToRGB');g.links.new(noise.outputs[0],ramp.inputs[0])
    g.links.new(ramp.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.96
    mats={}
    def material(layer):
        if layer in mats:return mats[layer]
        leaves=layer=='leaves'
        if layer=='glass':
            m=cfg['material']('glass');bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Alpha'].default_value=.29;bs.inputs['Roughness'].default_value=.18;mats[layer]=m;return m
        path=H.parent/'game/textures/cards.png' if leaves else H.parent/'.cache'/(layer+'.png')
        if not path.exists():Image.fromarray(textures.make(layer)[0][:,:,:3]).save(path)
        m=cfg['material'](layer);n=m.node_tree;link=n.links.new
        bs=n.nodes['Principled BSDF']
        tex=n.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(path))
        mul=n.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1
        link(bs.inputs['Base Color'].links[0].from_socket,mul.inputs[1]);link(tex.outputs[0],mul.inputs[2])
        link(mul.outputs[0],bs.inputs['Base Color'])
        link(mul.outputs[0],bs.inputs['Emission Color'])
        for l in list(bs.inputs['Emission Strength'].links):n.links.remove(l)
        bs.inputs['Emission Strength'].default_value=.42 if leaves else .053
        bs.inputs['Roughness'].default_value=.36 if layer in ('paint','marble','obsidian') else .75
        if leaves:
            a=n.nodes.new('ShaderNodeMath');a.operation='GREATER_THAN';a.inputs[1].default_value=.42
            link(tex.outputs[1],a.inputs[0]);link(a.outputs[0],bs.inputs['Alpha'])
            bs.inputs['Specular IOR Level'].default_value=.11
        mats[layer]=m
        return m
    for name in names:
        i=countries.index(name)
        for k,e in enumerate(ramp.color_ramp.elements):e.color=(*hexc(soil[i])*(.42+.78*k),1)
        bpy.ops.import_scene.gltf(filepath=str(models/('fl_'+name+'_b.glb')))
        obs={o.name.split('.')[0]:o for o in bpy.context.selected_objects}
        A=obs['mesh'];F=obs['far'];objects=list(obs.values())
        for o in (A,F):
            data=o.data;uv=data.uv_layers[1]
            cfg['opt'].update(_col=data.color_attributes[0].name,_uv=uv.name)
            keys=['glass' if data.materials[f.material_index].name.split('.')[0]=='g' else 'leaves' if data.materials[f.material_index].name.split('.')[0]=='l' else textures.LAYERS[int(uv.data[f.loop_start].uv.x+.01)] for f in data.polygons]
            data.materials.clear();uniq=list(dict.fromkeys(keys))
            for key in uniq:data.materials.append(material(key))
            for f,key in zip(data.polygons,keys):f.material_index=uniq.index(key)
        def pts(o):return np.array([tuple(o.matrix_world@p.co) for p in o.data.vertices])
        def shot(group,d,angle,w,h,light=0,factor=.88,lens=999):
            for o in objects:o.hide_render=o not in group
            bpy.context.view_layer.update()
            P=np.vstack([pts(o) for o in group]);P=P[P[:,2]>-.01]
            for key,mat in mats.items():
                if key!='glass':
                    fill=.42 if key=='leaves' else .053
                    mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=fill*[1,1,.145][light]
            sun.rotation_euler=[(.75,0,-.81),(1.36,0,1.97),(.96,0,-1)][light]
            sun.data.energy=[4.1,5.2,.55][light];sun.data.color=[(1,.88,.72),(1,.5,.22),(.48,.63,1)][light]
            bg.inputs[0].default_value=[(.49,.62,.81,1),(.68,.573,.538,1),(.085,.13,.27,1)][light]
            bg.inputs[1].default_value=[.81,.72,.55][light]
            cam.location=(sin(angle)*d,-cos(angle)*d,1.7)
            Q=P-np.array(cam.location);x=Q@v(cos(angle),sin(angle))
            depth=Q@v(-sin(angle),cos(angle));z=Q[:,2];sl=np.arctan2(z,depth)
            pitch=(sl.min()+sl.max())*.5
            cam.rotation_euler=(pi/2+pitch,0,angle)
            dep=depth*cos(pitch)+z*sin(pitch)
            xx=x/dep;yy=(z*cos(pitch)-depth*sin(pitch))/dep
            cam.data.lens=min(lens,36*factor/max(np.ptp(xx),np.ptp(yy)*w/h))
            cam.data.shift_x=(xx.max()+xx.min())*.5*cam.data.lens/36
            S.render.resolution_x=w;S.render.resolution_y=h
            if 'proof' not in args:S.cycles.samples=(6 if light==0 else 4) if h>400 else 3
            path=H.parent/'.cache'/'frame.png';S.render.filepath=str(path)
            bpy.ops.render.render(write_still=True)
            return Image.open(path).convert('RGB')
        a={'thorn':.55,'silver':.55,'frost':-.25,'bell':-.25,'storm':.22,'golden':.23,'violet':-.29,'blossom':.34}.get(name,.34)
        if 'night' in args:
            path=out/(name+'_plate.png')
            board=Image.open(path).convert('RGB')
            board.paste(shot([A],3,a+3.48,522,308,2),(1080,670))
            board.save(path)
        elif 'proof' in args:
            mode=next((q for q in args if q in ('back','low','front','pair')),'front')
            if mode=='pair':
                A.location.x=-1.43;F.location.x=1.43
                for o in (A,F):o.rotation_euler.z+=a
                im=shot([A,F],40,0,710,284,0,.946)
            else:im=shot([A],3,a+{'back':2.94,'low':-.86,'front':0}[mode],520,408,int(mode=='low'))
            (out/'review').mkdir(exist_ok=True)
            im.save(out/'review'/(mode+'_'+name+'.png'))
        else:
            board=Image.new('RGB',(1616,1600),'#172122')
            label(board,(22,10),f'{i+1:02}    {name.upper()}',32,bold=True)
            label(board,(1130,16),locations[i].upper()+'    /    1.7 m EYE',21,'#c5bc9e')
            def panel(pic,x,y,title):
                board.paste(pic,(x,y));label(board,(x+5,y+pic.height+2),title,19)
            hero=shot([A],3,a,790,562)
            hero.save(out/(name+'.png'))
            panel(hero,12,66,'3 m    /    Day')
            panel(shot([A],3,a-.75,790,562,1),814,66,'3 m    /    Low sun')
            panel(shot([A],10,a+.34,522,308,0,.73,67),12,670,'10 m    /    Day')
            panel(shot([A],10,a+2.66,522,308,1,.73,67),546,670,'10 m    /    Low sun')
            panel(shot([A],3,a+3.48,522,308,2),1080,670,'Reverse    /    Night')
            w=np.ptp(pts(A)[:,0]);group=[A]
            for x,y,t,s in [(-1.66,.68,1.45,.76),(-.88,-.18,-.94,.91),(.78,.84,2.92,1.24),(1.55,-.23,.75,.83)]:
                o=A.copy();S.collection.objects.link(o);objects.append(o)
                o.matrix_world=mathutils.Matrix.Rotation(t,4,'Z')@A.matrix_world;o.scale=(s,)*3
                o.location=(w*x,w*y,0);group.append(o)
            panel(shot(group,8,0,1592,292,0,.94),12,1018,'Five    /    0.76 – 1.24 ×')
            F.location.x=1.54;A.location.x=-1.54
            panel(shot([A,F],40,0,1592,201,0,.88,103),12,1350,'40 m    /    Near at left, far at right    /    matched crop')
            board.save(out/(name+'_plate.png'))
        print('SHOT',name,flush=True)
        for o in objects:bpy.data.objects.remove(o,do_unlink=True)

def sheet(names,mode=''):
    w=476 if mode else 660;h=int(w*.78 if mode else w*562/790)
    sheet=Image.new('RGB',(4*(w+12)+12,90+math.ceil(len(names)/4)*(h+61)),'#152122')
    label(sheet,(17,14),'WAYSIDE     /     '+(mode.upper() if mode else 'THE FIRST SIXTEEN'),34,bold=True)
    for k,name in enumerate(names):
        im=Image.open((out/'review' if mode else out)/((mode+'_' if mode else '')+name+'.png'))
        x=12+k%4*(w+12);y=80+k//4*(h+61)
        sheet.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        label(sheet,(x+3,y+h+6),f'{countries.index(name)+1:02}   {name.upper()}     /     '+locations[countries.index(name)],22)
    sheet.save(out/((mode or 'Wayside')+'.png'))


def main(options):
    global args
    args=options
    names=[q for q in countries if q in args] or countries
    if not ('sheet' in args or 'view' in args):
        for q in names:build(q)
    if 'audit' in args:audit()
    if any(q in args for q in ('proof','plates','night')):studio(names)
    if 'sheet' in args or ('plates' in args and len(names)==16):sheet(names,next((q for q in args if q in ('front','low','back')),''))



def fungus(p,r,honey=False):
    # Uneven upturned rim, high crown on the buttons, radial gill pleats below.
    with b.at(p,(U(-22,-4),U(-28,28),U(-24,23)),r):
        h=U(.83,1.66)
        line([v(),v(.13,h*.43,.08),v(0,h+.18)],[.23,.148,.206],'91522b f5cb79 f4b550',6,soft=.86)
        n=14;A=np.arange(n)*tau/n
        a=np.array([rad(t,1+.082*sin(3*t)+.05*sin(7*t+.2),.083*sin(5*t)+.093*cos(3*t)) for t in A])
        a[1]*=.81
        k=1.46 if r<.066 else 1
        S=[];T=[]
        for j,(w,y,c) in enumerate([(.19,.16,'9c532b'),(.92,0,'ffbb54'),(1,.092,'ee9130'),(.78,.39,'ae4317'),(.37,.55,'692314')]):
            g=np.arange(n)%2
            S.append(a*v(w,w,w)+Y*(h+y*k)+(-g[:,None]*Y*.066 if j==1 else 0))
            T.append(hexc(c)*(1-.37*g[:,None] if j<2 else (1+.21*np.cos(A*2))[:,None])*(v(1,1.22,.74) if honey else 1))
        skin(S,T,'paint',.56)
        for j in range(4):
            t=j*.5+1.1
            bead(rad(t,.54,h+.49*k+.035*sin(5*t)),(.047,.027,.05),'ffc568',4,0)
def logbody(silver):
    # Hollow, splintered end, one seam of exposed sapwood.
    with b.at((0,.23,0),(0,-12,5)):
        with b.at(r=(0,0,-90)):
            n=8 if far else 19
            a=np.arange(n)*tau/n
            D=np.array([rad(t,.29*(1+.072*cos(7*t)+.06*sin(5*t))) for t in a])
            J=(.117*np.sin(7*a)+.047*np.cos(3*a))[:,None]*Y
            S=[];T=[]
            bark='e5dbc0' if silver else 'd3a287'
            for x,r,c in ([(-1.18,1,bark),(.13,1,bark),(1.1,.81,bark)] if far else [(-1.18,.93,bark),(-.88,1.13,bark),(-.27,.92,bark),(.26,1,bark),(.77,.88,bark),(1.11,.9,bark),(1.13,.74,'bb8454'),(1.08,.51,'77432a'),(.77,.45,'2e1714'),(.6,.24,'170e0b')]):
                S.append(D*r+Y*x+J*(1 if abs(x)>1 or x==.77 else .28)+X*(.06*cos(x*3)))
                T.append(hexc(c)*(.88+.12*np.sin(a*5+.3))[:,None])
            skin(S,T,'plaster' if silver else 'junglebark',.38)
            if not far:
                for j in range(24 if silver else 16):
                    t=U(.77,4.22);x=U(-1.04,.87);l=U(.12,.39)
                    if silver:
                        q=rad(t,.274,x)+X*(.06*cos(x*3))
                        line([q, q+rad(t+1.57,.052),q+rad(t+1.7,l*.45)],[.009,.017,0],'412d2a',4)
                        if j%4==0:
                            line([q,q+rad(t,.073,.119),q+rad(t,.148,.09)],[ (.083,.013),(.063,.009),(.04,.006)],'c0804e f3d8a7 fff6de',5,axis=rad(t+pi/2),soft=.3)
                    else:
                        q=rad(t,.25,x)+X*(.06*cos(x*3))
                        line([q,q+Y*l*.58+rad(t,.039),q+Y*l],[.022,.046,.017],'3c231b 68402c 352221',5,'wood')
        if not far:
            wood([v(-.73,.18,-.1),v(-.83,.42,-.19),v(-1.06,.69,-.22)],[.128,.079,.046])
            twig(v(-.83,.42,-.19),v(-.69,.71,-.26),.039)
def thorn():
    soilbank(.94,.45);logbody(False)
    for i,(p,r) in enumerate([(v(-.64,.62,-.05),.43),(v(-.12,.55,-.16),.36),(v(.53,.29,-.28),.33),(v(-.8,.22,.28),.31)]):
        bush(p,v(r,r*.62,r*.82),'551628 c73c23',14,7)
        if not far:
            P=[p+v(-.26,-.37),p+v(-.21,.12),p+v(.13,.24,.02),p+v(.37,.09,.16),p+v(.46,-.28,.25)]
            wood(P,[.033,.021,.018,.012,0],5)
            for j in range(8):
                q=P[j//2]*.72+P[j//2+1]*.28
                blade(b,q,q+rad(j*2.4,.06,.08),.019,C('722722 df6441'),.006,n=3)
    sprig(v(.84,.01,.36),.4,.41,'38461a 849335','fern',11,3)
    if far:
        for x in (.052,.346,.594):bead(v(x,.547,.218+x*.157),(.129,.089,.113),'c15e1a',4,0)
        return
    moss(v(-.6,.42,.13),v(.49,.13,.23),N=9)
    line([v(-.16,.41,.15),v(.33,.455,.239),v(.76,.46,.315)],[.02,.051,.013],'27100d',6)
    for x,r in [(-.04,.058),(.12,.104),(.28,.079),(.486,.129),(.63,.045)]:
        fungus(v(x,.407+x*.07,.207+.17*x),r)
    grass(v(.36,-.018,.43),.32,.32,23,'292517 59611f c38928')
    shards(v(),v(1.2,0,.71),8)
    for p in [v(-.437,.024,.367),v(-.886,.032,-.29)]:
        sprig(p,.368,.383,'253513 66762e 91992b','vine',8,0,wide=.55)
def silver():
    soilbank(.98,.4);logbody(True)
    for j,(x,z,h) in enumerate([(-.71,-.29,.87),(-.16,-.36,1.04),(.66,-.19,.69),(-.76,.29,.41),(.86,.48,.38)]):
        p=v(x,.002,z)
        sprig(p,.53,h,'853016 d37325 f0a035','fern',13,8,lean=-.121,wide=.43,bend=.88)
        if not far:
            grass(p,.32,h*.67,15,'46221c 9b4f1d e2952e',-.12)
            for i in range(3):
                q=p+rad(i*2.4,.35,h*.8)
                line([p,(q+p)*.5+Y*.18,q],[.016,.01,0],'67311b c7701c',4)
    if far:return
    for x,r in [(-.52,.059),(-.38,.098),(-.24,.068),(-.13,.041),(.017,.089),(.188,.071)]:
        fungus(v(x,.392+x*.096,.186+.208*x),r,True)
    shards(v(),v(1.1,0,.6),6)
def bell():
    soilbank(.95,.46,'eedec5','sand')
    slab(v(-.5,.037,-.08),(.59,.46,.435),'e2e0d0','plaster',-7,-.13,-.05,n=10)
    slab(v(.51,-.026),(.4,.407,.47),'dbe4de','plaster',14,.26,.048)
    slab(v(-.47,.067,.389),(.56,.127,.211),'dedbc7','plaster',6,-.084,farN=4)
    box((-.54,-.07),.84,.48,.64)
    for x,y,z,h in [(-.17,.12,.22,.57),(.067,.17,-.21,.78),(.82,0,.37,.35),(-1,.01,.1,.33)]:
        p=v(x,y,z)
        sprig(p,.33,h,'224552 649596 80b5ad','pine',11,6,wide=.68)
        if not far:
            for j in range(4):
                a=j*2.4
                q=p+rad(a,.196,h*U(.73,1.08))
                line([p,q],[.013,.008],'477573',4)
                bead(q,(.043,.072,.044),'294156 335784 808cc1',6,mat='plaster')
                for k in range(6):blade(b,q-Y*.04,q+rad(k*1.047,.122,U(-.086,-.017)),.03,C('29605d 8bacb6'),.02,n=3)
    for p in [v(-.64,.44,-.17),v(.244,.18,.239),v(-.968,.034,.405)]:
        sprig(p,.23,.31,'a33e5a ff92a9','flower',8,6,wide=1.17)
        grass(p,.21,.26,14,'20372f 477061 849e72')
        if not far:
            for j in range(4):
                q=p+rad(j*2.4,.136,U(.17,.332))
                line([p,q],[.008,.005],'718957',3)
                bead(q,v(.049,.038,.049),'a03257 fd7a95 ffb1ab',6,mat='plaster')
                petals(q+Y*.023,.054,'be3b60 ff8b9e',4)
    if far:return
    shards(v(),v(1.29,0,.68),9,'fcf9ec','plaster')
    # Flakes on the exposed bedding. Leave a gap where the thrift has rooted.
    for x,y,z,w in [(-.824,.312,.254,.22),(-.599,.296,.314,.144),(.733,.151,.351,.17)]:
        slab(v(x,y,z),(w,.049,.069),'c7cbb3','plaster',-9,-.099,n=5)
    P=[v(.49,.423,.01),v(.62,.443,.23),v(.57,.421,.429),v(.478,.226,.546),v(.63,.053,.562),v(.909,.033,.549)]
    for i in range(3):
        T=[]
        for j in range(19):
            x=j*.272;k=int(x);d=P[k+1]-P[k];u=norm(np.cross(d,X+Z*.51))
            a=2.1*i+j*1.42
            T.append(P[k]+d*(x-k)+.017*(u*cos(a)+norm(np.cross(u,d))*sin(a)))
        line(T,[.018]*17+[.014,0],'614226 af8050 805536',4)
    p=v(-.82,.237,.429)
    line([p,p+v(.21,.02,.025),p+v(.38,.011,.097)],[.006,(.049,.009),0],'a19a82 fffbe6 faf9ed',6,'feather',axis=Z)
    line([p-X*.063,p+v(.25,.026,.04)],[.007,.002],'977b54',4)


def splinter(p,h,w,d,tilt,yaw,ice=False,main=False):
    with b.at(p,(0,yaw,tilt)):
        n=4 if far else (7 if ice else 5)
        a=np.arange(n)*tau/n+.72
        V=np.stack([np.cos(a),a*0,np.sin(a)],1)
        V=np.sign(V)*np.abs(V)**.49*v(w,1,d)
        V[:,1]=V[:,0]*.37+V[:,2]*.45
        pal=C('16333c 3e7485 80bdc9 ceeced f3ffff' if ice else '65302c 9b5143 c7796b eba89a ffe4c7')
        if far:
            skin([p0*V+Y*y*h for p0,y in [(1,-.24),(.76 if ice else .48,.93)]],[np.tile(hexc(pal[k]),(n,1)) for k in (0,3)],'paint',0)
            return
        # A mineral core inside a transparent, broken tip.
        rings=[];colors=[]
        for j,(u,k) in enumerate([(-.28,1),(.2,1.08),(.63,.92),(.88,.89 if ice else .751),(1,.722 if ice else .028)]):
            rings.append(V*k+Y*(h*u))
            colors.append(hexc(pal[j])*(.87+.18*np.sin(a*4))[:,None])
        skin(rings[:3],colors[:3],'marble',.07)
        core=[rings[2],rings[3]*v(.72,.98,.58),rings[4]*v(.8,.987,.63)]
        if main and ice and tilt==24:
            core[1]=rings[3]*v(.71,.927,.12)
            core[2]=rings[4]*v(.78,.987,.34)
        skin(core,colors[2:],'marble',.09)
        skin(rings[2:],colors[2:],'paint',.05,True,'g')
        if main and ice and tilt==24:
            o=v(0,.816*h,d*.493)
            line([o-X*.117-Y*.091,o,o+X*.13+Y*.1],[.013,.009,0],'3a2521',4)
            for j in range(7):
                bead(o+rad(j*2.4,.057,j*.022-.042)*v(1.21,1,.142),U(.025,.031),'601831 a52423 e76442',6)
        if main and not ice:
            for j in range(3):
                x=U(-.7,.48)*w;y=U(.18,.56)*h
                line([v(x,y,d*.743),v(x+w*.28,y+h*.07,d*.938),v(x+w*.4,y+h*.16,d*.814)],[.002,.009,0],pal[4],3)
def salt():
    soilbank(.92,.52,'f4c8ac','sand')
    with b.at((-.32,0,-.115),(3,7,11)):
        slab(v(0,.24),(.136,.94,.113),'ecd6c4','junglebark',slope=-.57,n=8,farN=4)
        if not far:
            for j in range(7):
                x=U(-.103,.11)
                line([v(x,.12,.104),v(x,.86,.101),v(x-.017,1.2+U(-.1,.13),.08)],[.007,.014,0],'39241f 69432b d19165',4)
            for y in [.89,.955]:
                line([rad(t,.143,y+.022*sin(2*t)) for t in np.linspace(0,tau,14)],[.012]*14,'573026 974830',4)
            line([v(-.09,.93,.089),v(-.36,.86,.046),v(-.54,.66,.015),v(-.46,.6,.07)],[.014,.012,.01,.005],'76432b',5)
    for j,(x,z,h,w,t) in enumerate([(.18,-.04,1.08,.198,-17),(-.19,.177,.914,.128,7),(.48,.15,.51,.152,-48),(-.56,.07,.51,.144,43),(.036,.31,.36,.112,-24),(.48,-.24,.68,.124,4)]):
        splinter(v(x,0,z),h,w,w*.81,t,j*23,False,j<2)
    if far:
        for i in range(3):splinter(v(-.44+i*.416,.004,.421),.265,.141,.107,-31+i*32,i*68)
    for p in [v(-.86,0,.06),v(.56,0,-.35),v(.49,0,.332)]:
        sprig(p,.27,.26,'693d31 ae6836 c29147','pine',11,2)
        grass(p,.29,.38,14,'624535 ad6b39 e9b675',-.11)
    if far:return
    for j in range(11):
        a=j*2.4
        splinter(rad(a,U(.4,.74))*v(1,1,.67),U(.14,.37),.089,.063,U(-51,47),j*46)
    for j in range(6):
        splinter(v(-.39+j*.113,.015,.362),U(.077,.218),U(.043,.087),.051,U(-32,36),j*28)
    shards(v(),v(1.24,0,.75),14,'e7b399','marble')
def frost():
    soilbank(.98,.54,'657065','mossrock',h=.18)
    for j,(x,z,h,w,t,a) in enumerate([(-.21,.02,1.37,.254,24,-3),(.19,-.22,1.04,.29,-30,18),(.09,.22,.76,.223,-8,-21),(-.55,.12,.53,.136,51,28),(.68,.09,.53,.19,-53,4),(-.59,-.22,.85,.148,2,-34)]):
        splinter(v(x,0,z),h,w,w*.48,t,a,True,j<3)
    if far:
        for x in (-.659,-.158,.359,.804):bead(v(x,.039,.33),(.385,.204,.318),'203a29',4,0)
    for j in range(5):
        p=rad(2.4*j,.74,.036)*v(1,1,.594)
        sprig(p,.31,.26,'162925 3d5338 668047','pine',10,3)
        moss(p,v(.39,.147,.25),'102426 263c2b 61734a')
    if far:return
    for j in range(6):
        a=j*2.4
        splinter(rad(a,.72)*v(1,1,.58),U(.18,.52),.112,.055,U(24,58),j*47,True)
    shards(v(),v(1.32,0,.65),14,'acdae3','snow')
    for j in range(3):
        sprig(rad(1.9*j,.527,.086),.28,.178,'274433 52682f 818244','broad',9,0)
        grass(rad(1.9*j,.44),.24,.35,11,'192923 41553c 739483')
    for x in (-.64,.61):
        sprig(v(x,.078,.368),.21,.126,'18221e 364e31 656b37','pine',6,0,wide=1.46)
def petals(q,w,col,pet=6):
    for i in range(pet):
        d=rad(i*tau/pet,w*U(.72,1.14),U(.12,.49)*w)
        blade(b,q,q+d,w*.285,C(col),-.005,n=3,t=.64)
    bead(q+Y*w*.22,w*.269,'bd701a ffce46',5,0)
def high():
    soilbank(.82,.54,'abc2db','cliff')
    for j,(x,y,z,w,h,d) in enumerate([(-.15,.1,-.09,1,.34,.45),(-.42,.46,-.16,.71,.17,.4),(-.57,.65,-.14,.51,.117,.32),(.53,.11,.29,.66,.16,.26)]):
        slab(v(x,y,z),(w,h,d),'a7bbd6','cliff',-5,-.28,rough=.193,n=12,farN=4)
        if j!=1:slab(v(x+.042,y+h+.016,z-.05),(w*.98,.153,d*.99),'e2efff','snow',-5,-.258,n=13,farN=4,top=.69,soft=.88)
    box((-.29,-.08),1.23,.695,.59)
    for p in [v(-.65,.144,.361),v(.069,.568,.14),v(.82,.219,.303),v(.92,0,-.19)]:
        sprig(p,.265,.28,'36545b 70979a 9eb4b5','pine',11,7,lean=.085)
        moss(p,v(.324,.062,.164),'243d51 396073 6da0ae',5)
        sprig(p+Y*.028,.246,.106,'436b88 589baa 7fb1bc','broad',4,0,wide=1.48,bend=.27)
        if not far:
            for j in range(3):
                q=p+rad(j*2.4,.125,U(.18,.38))
                line([p,q],[.012,.007],'809462',4)
                petals(q,U(.05,.094),'9cabb6 fff9dd',7)
    if far:return
    shards(v(),v(1.27,0,.66),11,'829bb8','cliff')
    for i in range(4):
        p=v(-.49+i*.06,.205,.364)
        sprig(p,.128,.134,'466273 6097aa 98bab2','broad',6,0)
    for j in range(7):
        p=v(U(-1.03,.48),.02,U(.31,.46))
        stone(p,(.24,.124,.21),'d6e6fa','snow')
def storm():
    soilbank(.86,.42,'898492','cliff')
    for i,(x,y,z,w,h,d,s,l) in enumerate([(-.358,.54,-.04,.356,.959,.279,.51,-.105),(.34,.319,-.006,.295,.793,.31,-.47,.12),(-.758,.19,.133,.242,.618,.25,.56,-.13),(.628,.059,-.12,.41,.403,.33,-.42,.26)]):
        slab(v(x,y,z),(w,h,d),'8e8eae','cliff',-2,s,l,.095,9,5)
    box((-.111,0),1.14,1.139,.422)
    if not far:
        rock=frontage()
        path=[(-.367,1.461,.007),(-.312,1.36,.032),(-.241,1.221,.022),(-.329,1.151,.027),(-.368,1.092,.038),(-.277,.969,.034),(-.199,.827,.023),(-.227,.694,.015),(-.099,.46,.009)]
        seam(rock,path,['132433','50918b','182936'],'paint')
        for j in [2,4,6]:
            x,y,w=path[j]
            seam(rock,[(x,y,w*.65),(x-.077,y-.04,.012),(x-.139,y-.148,.001)],['12242c','253236','16212e'],'paint')
        for j in range(4):
            slab(v(-.52+j*.32,.047,-.37),(.21,.41,.19),'9496a4','cliff',15,.491,-.162,n=8)
    for j,p in enumerate([v(-.75,.075,.317),v(.31,.061,.29),v(.789,.01,.144),v(-.076,.133,-.247),v(-.92,.066,-.075)]):
        sprig(p,.52,.69 if j<2 else .47,'17554e 419885 94af66','fern',13,8,wide=.43,bend=.56)
        grass(p,.38,.51,18,'173530 508571 a3924b')
    if far:return
    for j in range(6):
        p=rad(j*2.41,.72)*v(1,1,.68)
        sprig(p,.31,.387,'195541 40896b','fern',4,0,wide=.48,bend=.47)
    for i in range(5):
        stone(rad(i*2.4,.77)*v(1,1,.52),(.32,.297,.251),'9f9ebb','cliff')
    shards(v(),v(1.221,0,.719),14,'aaadbe')
    for i in range(4):moss(rad(i*2.4,.69,.167)*v(1,1,.51),v(.26,.101,.155),'15312e 25594c 608066',4)
def fjord():
    soilbank(.92,.53)
    slab(v(-.219,.216,-.109),(.809,.72,.569),'cdd1be','mossrock',4,-.167,.069,.127,13,7,.706,.42)
    slab(v(.575,.051,-.084),(.49,.439,.444),'aeaeb5','cliff',-8,-.42,farN=5)
    box((-.137,-.096),1.27,.849,.82)
    if not far:
        project=frontage()
        for x,h,w in [(-.417,.924,.133),(-.638,.761,.028),(-.218,.877,.059)]:
            path=[(x+.11*(y-.55)+.017*sin(22*y),y,w*U(.52,1.11)) for y in np.linspace(h,.077,16)]
            seam(project,path,['354031','183131','343931'],'paint')
    for i,p in enumerate([v(-.58,.942,-.172),v(-.22,.922,.07),v(.094,.852,-.192),v(.564,.469,-.192),v(-.774,.12,.29)]):
        moss(p-Y*.048,v(.39,.132,.26),N=5)
        sprig(p,.296,.288,'294319 73922c a0ad43','broad',9,5)
        if far and i<3:bead(p+Y*.245,.096,'d78519',4,0)
        if not far:
            for k in range(2):
                q=p+rad(k*3.2,.122,U(.182,.276))
                line([p,q],[.014,.008],'525a26',4)
                for j in range(7):bead(q+rad(j*2.399,.032,j*.009),.032,'b4440d f68918 ffc336',5,.87)
    for p in [v(-.751,.021,.299),v(.529,.033,.38),v(.868,0,0)]:
        sprig(p,.487,.667,'133c2b 3e782c 739732','fern',13,4,wide=.43,bend=.92)
    if far:return
    for p in [v(-.494,.059,.383),v(.218,.062,.429)]:
        grass(p,.297,.493,15,'183121 325c32 7b913d')
    shards(v(),v(1.2,0,.707),11)




def violet():
    soilbank(.77,.54)
    with b.at((-.24,.282,-.08),(-19,-9,14)):
        # Oak felloes and an iron band with a short torn-out section.
        def wheel(r,w,z,c,n,a0=-.86,end=3.81,mat='paint'):
            P=[v(r*cos(a),r*sin(a),z) for a in np.linspace(a0,end,n+1)]
            line(P,[w]*len(P),c,3 if far else 6,mat,cap=not far,axis=Z,soft=.31)
        if far:wheel(.753,.096,0,'603923',8)
        else:
            for j in range(6):
                a=-.86+j*.783
                wheel(.746,(.064,.083),0,'815433 51321e',5,a,a+.774,'wood')
                wheel(.715,.013,.063,'b07b48',3,a,a+.756)
            wheel(.836,(.071,.019),0,'482f27 75452c 432c25',29,mat='brushed')
            wheel(.825,.008,.069,'89532d',16)
        for j in range(10):
            a=j*tau/10;d=v(cos(a),sin(a))
            if d[1]<-.46:continue
            line([d*.112,d*(.726 if j!=3 else .5)],[.043,.027],'754829 a27140',3 if far else 6,'wood',cap=not far)
            if not far:
                bead(d*.76+Z*.061,.021,'492f24',5)
        line([-Z*.133,Z*.161],[.17,.127],'53321c 8d5834',4 if far else 11,'wood',cap=True)
        if not far:
            line([Z*.11,Z*.144],[.143,.144],'663727',11,'brushed')
            line([Z*.157,Z*.179],[.076,.072],'311f18 583029',9,cap=True)
    for x,z,h in [(.495,.101,.794),(.84,-.14,.591),(.097,.368,.47),(-.836,.112,.46),(-.38,-.274,.64)]:
        p=v(x,0,z)
        sprig(p,.38,h*.72,'35422b 647641 789061','broad',6,2,lean=.1)
        sprig(p,.31,h,'642c70 c37acf c294e4','flower',8,2,lean=.14)
        if far:continue
        for i in range(4):
            d=rad(i*2.4,.261,h*U(.69,1.16))+X*.123
            q=p+d
            line([p,p+d*.61-Y*.021,q],[.014,.009,.006],'495126 6b4365',3)
            u=norm(d)
            length=.83+.29*sin(i*5.1+4*x)
            line([q-u*t*length for t in (.19,.147,.086,.041,-.012)],[.013,.028,.022,.016,0],'41234d 6f327e a456ba d381db',4,jitter=.32,ribs=.27,twist=.8,soft=.46)
            b.card(q-u*.207*length,u,rad(i*2.4+pi/2),.147,.254*length,'bloom','da89ff',norm(Y+rad(i*2.4)),.88,.13)
            blade(b,q-u*.116*length,q-u*.074*length+rad(1.8*i,.063),.024,C('763788 b776cc'),.009,n=3)
        for i in range(2):ear(p+X*.14,h*U(.97,1.28),rad(i*3.7,.212)+X*.19,'764438 a06b46 dbad69',False)
    if not far:shards(v(),v(1.14,0,.58),9)
def ochre():
    soilbank(.93,.422,'efd39d','redrock')
    for j,(y,h,x,w,d,c) in enumerate([(0,.29,-.006,1.01,.419,'ba7a63'),(.298,.117,-.044,.947,.377,'f9c197'),(.54,.177,-.102,.751,.298,'d08a71'),(.696,.083,-.072,.714,.303,'ffdea7'),(.844,.103,-.16,.618,.26,'e4946d'),(1,.086,-.23,.547,.247,'ffc893')]):
        if far and j in (3,):continue
        slab(v(x,y,0),(w,(.279 if j==2 else .115) if far and j in (2,5) else h,d),c,'redrock',5,.19,.049,.157,11,5,top=.937)
    box((-.14,0),1.31,.874,.466)
    for p,r in [(v(.64,.376,.109),.352),(v(.069,1.084,-.047),.281),(v(-.844,.051,.288),.282),(v(.944,.041,.248),.22)]:
        bush(p,v(r,r*.54,r*.79),'653e1d 975f27',15,5,'pine')
        grass(p-Y*.044,r,.31,16,'4b2a1d 90602b d09c44')
        if far:continue
        for j in range(11):
            a=j*2.4;q=p+rad(a,r*U(.77,1.44),U(.05,.292))
            twig(p,q)
    if far:return
    for j in range(4):stone(v(-.6+j*.105,.1,.409),(.132,.122,.095),'e69b72','redrock',2)
    hollow(frontage(),-.45,.118,.119,.63)
    for k in range(2):bead(v(-.493+.065*k,.131,.514),.011,'fac455',5,0)
    shards(v(),v(1.332,0,.69),15,'ffbe94','redrock',.232)
def agave(p,r,N):
    for i in range(N):
        a=2.4*i+.8;s=(i+.45)/N
        d=rad(a);h=U(.91,1.23)*(1-s**1.47);l=(.19+s*.94)*U(.84,1.22);w=U(.069,.127)*r
        q=p+(d*l+Y*h+X*.12)*r
        if far:
            if i%3:continue
            m=(p+q)*.5+Y*r*.19;u=rad(a+pi/2,w*1.13)
            face([p,m-u,m+u,q],[(0,1,2),(2,1,3),(2,1,0),(3,1,2)],list(map(hexc,['213525','41816a','255848','9bbf77'])))
        else:
            P=[p,p+(q-p)*.31+Y*r*.107,p+(q-p)*.68+Y*r*.146,q,q+norm(q-p)*.077-Y*.025]
            line(P,[(w*.59,w*.33),(w,w*.32),(w*.712,w*.177),(.012,.01),0],'202c1b 255f4d 589677 b1ac59 72261c',4,axis=rad(a+pi/2),phase=.09,soft=.1)
            if i%3==0:
                for k in (1,-1):
                    T=[o+rad(a+pi/2,k*w*j) for o,j in zip(P,[.59,1,.712,.1])]
                    line(T,[.004,.009,.006,0],'918338 f6cb4d',3)
def copper():
    soilbank(.888,.51,'f8b695','redrock')
    for i,(x,y,z,w,h,d) in enumerate([(-.57,.046,-.11,.47,.407,.438),(.09,.07,-.266,.264,.461,.351),(.592,-.106,.034,.507,.303,.355),(-.624,-.043,.423,.477,.197,.221)]):
        slab(v(x,y+(.079 if far and i==2 else 0),z),(w,h,d),'edb28d','redrock',6 if i%2 else -17,.43 if i!=2 else -.23,.073,.174,9,4 if i<3 else 0)
    box((-.117,-.24),.43,.51,.427)
    agave(v(-.241,.45,.197),.79,21)
    agave(v(.684,.161,.135),.44,11)
    line([v(-.286,.17,.145),v(-.241,.453,.197),v(-.209,.517,.213)],[.118,.146,.068],'4a321d 3d4320 1f3829',3 if far else 8,'plaster',jitter=.16)
    for i,P in enumerate([[v(-.241,.431,.197),v(-.247,1.21,.097),v(-.426,1.971,.008),v(-.413,2.319,-.016)],[v(-.241,.43,.197),v(.272,.229,.421),v(.861,.087,.586),v(1.304,.062,.552)]]):
        line(P,[.048,.035,.019,.006],'3a4924 906225 e6a830',3 if far else 7)
        if far:
            if not i:line(P[1:],[.034,.082,0],'984124 eb8a19',3)
            continue
        for j in range(12 if not i else 5):
            a=j*2.4;t=j/12*1.27
            o=P[1+int(t)]*(1-t%1)+P[2+int(t)]*(t%1)
            q=o+rad(a,.184-.092*t,.102 if not i else .045)
            line([o,q-Y*.048,q],[.019,.014,.008],'6e4924 d08a2a',4)
            for k in range(3):
                blade(b,q,q+rad(k*2.1,.066,U(.055,.135)),.036,C('ac3014 e47813 ffc337'),.01,n=4)
    for p in [v(.454,.103,-.376),v(-.989,0,.27),v(.697,0,.53)]:
        sprig(p,.26,.333,'644924 a17a2d cba04b','pine',11,1)
    if not far:shards(v(),v(1.34,0,.733),11,'edb17e','redrock')


def bone():
    soilbank(1.08,.633,'fff2d8','sand',v(.071,0,-.126),.236)
    for i,(x,h,l) in enumerate([(-.931,.387,.353),(-.663,.735,.512),(-.246,.981,.605),(.147,1.08,.651),(.571,.842,.56),(.866,.36,.41)]):
        p=v(x,-.19,-.291)
        d=v(.21*x-.112,0,l)
        P=[p,p+d*.065+Y*h*.59,p+d*.34+Y*h,p+d*.78+Y*h*1.12,p+d*1.166+Y*h*.976,p+d*1.38+Y*h*.642]
        if i in [1,5]:P=P[:4]
        if not far:
            P=[P[0]]+[q for j in range(1,len(P)-1) for q in ((P[j-1]+P[j]*3)/4,(P[j+1]+P[j]*3)/4)]+[P[-1]]
        if far:
            line([P[0],P[2],P[3],P[-1] if len(P)>4 else P[3]+d*.167],[.093,.075,.064,.024],'b59569 e5ce9f',3)
        else:
            line(P,[(.098-.007*j,.113-.009*j) for j in range(len(P))],'936b35 cab487 f4e4c4 edd3a8',9,'marble',jitter=.12,ribs=.078,cap=True,soft=.77)
            q=P[-1];t=norm(q-P[-2])
            for k in range(4):
                o=q+X*(k-2)*.012
                line([o-t*.021,o+t*U(.031,.108)],[.019,0],'e3c999',4,'marble')
    for p,h in [(v(-.77,.006,.202),.654),(v(.71,.044,.282),.73),(v(.09,.16,-.36),.985),(v(-.37,.065,.324),.378)]:
        sprig(p,.27,h*.78,'756019 ae923a e2b850','pine',9,4,lean=.16,wide=.41)
        grass(p,.391,h,31,'58481f b08a2e e5c66e',.235,.023)
        if not far:
            for j in range(5):ear(p+rad(j*2.4,.116),h*U(.69,1.07),v(.26+U(0,.14),0,U(-.2,.2)),'967243 dcb672 f4d799',False)
    if not far:
        for i in range(5):stone(v(.4*i-.87,.024,-.38),(.51,.235,.419),'ffefd9','sand')
        shards(v(),v(1.39,0,.746),9,'fff8df','sand')
def lion():
    soilbank(.946,.644,'e0bb95','redrock')
    for j,(x,z,h,w,l) in enumerate([(-.235,-.088,1.859,.417,.123),(.239,.036,1.282,.327,-.16),(-.676,.038,.974,.237,.134),(.58,-.104,.74,.242,-.121),(-.343,.292,.641,.206,.069),(.038,-.433,.931,.241,.19),(-.61,-.215,1.279,.206,.143),(.695,.177,.397,.199,-.113)]):
        p=v(x,-.061,z)
        if far:
            if j<6:line([p,p+v(l*.5,h*.52),p+v(l,h)],[w*1.33,w*.681,w*.29],'81402a c4753a e19c55',3,cap=True)
            continue
        n=10 if j<3 else 8
        D=np.array([rad(a*tau/n,w*U(.76,1.22)) for a in range(n)])
        S=[];T=[]
        for i,(t,k,c) in enumerate([(0,1.36,'954a34'),(.21,1.08,'bf6535'),(.43,.704,'ca743f'),(.72,.584,'c47641'),(.836,.494,'df8743'),(.97,.421,'e19050'),(1,.192,'f2ad60')]):
            R=D*k*np.array([U(.69,1.38) for _ in range(n)])[:,None]
            R+=np.array([Y*U(-.051,.052) for _ in range(n)])
            S.append(R+p+v(l*t+.048*sin(t*6+j),t*h,.057*sin(t*5)))
            T.append(hexc(c)*np.array([U(.68,1.11) for _ in range(n)])[:,None])
        skin(S,T,'plaster',.64)
        for k in range(4):
            d=rad(1.49*k+j,w)
            line([p+d*1.6,p+d*.97+Y*h*.34,p+d*.39+Y*h*.81+X*l],[w*.418,w*.284,.01],'913f27 b9653a d5803d',5,'plaster',jitter=.33,soft=.68)
    if not far:project=frontage()
    for p in [v(-.91,0,-.06),v(.719,0,.279),v(.102,0,.41),v(.29,0,-.49)]:
        sprig(p,.39,.399,'715620 c08129 e9bd58','pine',10,7)
        grass(p,.436,.605,23,'54341c b9801d f3be52',-.12,.024)
    if far:return
    for x,y,z,w in [(-.135,1.344,.087,.063),(-.231,1.092,.206,.043),(.225,.872,.23,.062),(-.667,.575,.215,.071),(-.335,.394,.475,.036),(.54,.349,.114,.053)]:
        hollow(project,x,y,w,1.4)
    for p in [v(-.401,.01,.429),v(-.821,0,.314)]:grass(p,.246,.387,19,'61351e 985522 dd9a2f',-.11)
    shards(v(),v(1.16,0,.69),13,'fbb889','redrock')
def amber():
    soilbank(.957,.637,'985935','forest')
    n=5 if far else 20
    D=np.array([rad(t*tau/n,U(.81,1.15)) for t in range(n)])
    J=np.array([Y*U(-.181,.187) for t in range(n)])
    S=[];T=[]
    for y,r,k,c in ([(-.18,.675,0,'ad764b'),(1.1,.418,.91,'edaf69')] if far else [(-.169,.68,0,'673d2e'),(.204,.533,.25,'9e6436'),(.681,.412,.53,'c7854c'),(1.093,.444,1,'eeaf69'),(1.116,.374,1,'ffd18a'),(1.07,.273,.816,'b67b52'),(.634,.231,.32,'503220'),(.448,.181,0,'261717')]):
        S.append(D*r+J*k+v(-y*.161,y,-.042))
        T.append(hexc(c)*np.array([.73+.261*cos(t*3.14) for t in range(n)])[:,None])
    skin(S,T,'junglebark',.44)
    for j in range(7):
        a=2.4*j
        if not far:
            wood([rad(a,.33,.537)-X*.094,rad(a,.669,.143),rad(a,U(.921,1.239),-.038)],[.146,.118,.021],8)
            wood([rad(a,.321,.407)-X*.112,rad(a,.395,1.001)-X*.141,rad(a,.462,U(1.084,1.411))-X*.192],[.065,.045,.016],6)
        p=rad(a,.67,.051)
        sprig(p,.402,.364 if j%2 else .179,'68181a ba2911 ee6a13','broad',11,4,wide=1.22)
    for j,(a,h,w) in enumerate([(1.73,.926,.218),(1.397,.723,.29),(1.226,.576,.178),(.331,.42,.212),(3.066,.429,.257),(2.77,.657,.132),(-1.844,.643,.28)]):
        with b.at(rad(a,.446,h)+v(-h*.161,0,-.046),(7,-a*180/pi,3)):
            if far:bead(v(),(w,.071,w),'d58644',4,0)
            else:
                line([Y*t*w for t in (-.257,-.098,.04,.087,.22,.316)],[(w*r*.81,w*r) for r in (.512,.902,1,.96,.725,.342)],'96633c ebc88b ffd189 d27019 9a370b 612519',10,'paint',jitter=.186,cap=True,soft=.52)
    if far:return
    for i in range(84):
        a=U(0,tau);o=rad(a,U(.531,1.269),U(-.008,.016))*v(1,1,.726);t=U(0,tau)
        blade(b,o,o+rad(t,U(.09,.21),U(-.008,.043)),U(.037,.073),C(random.choice(['691912 af2511','af2613 e44a0d','7d2010 e67913'])),.029,t,n=4)
    moss(v(-.261,1.079,-.349),v(.347,.128,.166))
def blossom():
    soilbank(.937,.63)
    with b.at((-.141,.023,0),(2,0,8)):
        if far:
            slab(v(0,.163),(.93,.394,.65),'d9d1bb','cliff',farN=7)
        else:
            # A carved rectangular trough. A section of the lip has spalled off.
            n=24;a=np.arange(n)*tau/n+.093
            D=np.stack([np.cos(a),a*0,np.sin(a)],1);D=np.sign(D)*np.abs(D)**.433*v(.913,1,.612)
            S=[];T=[]
            for y,r,c in [(-.18,.87,'969585'),(.117,.859,'c1bca6'),(.33,.949,'c7c2a8'),(.377,1,'eee1b4'),(.414,.994,'ead8a9'),(.441,.971,'eee7c8'),(.46,1.027,'dcd1b8'),(.564,1.034,'e1d8b9'),(.59,.998,'fff0cd'),(.592,.817,'eee7bd'),(.547,.79,'cec2aa'),(.138,.664,'a0997c')]:
                R=D*r+Y*y
                R[5:8,1]-=np.array([.028,.174,.127])*max(0,(y-.12)*2)
                S.append(R);T.append(np.tile(hexc(c),(n,1)))
            skin(S,T,'cliff',.163)
        line([v(0,.184),v(0,.371)],[ (.574,.325),(.641,.45)],'385048',6 if far else 15,cap=True,plane=True)
    box((-.132,0),1.574,.506,.901)
    for j,(p,s) in enumerate([(v(.528,.67,-.211),.519),(v(.843,.471,.247),.377),(v(.195,.791,-.331),.348),(v(-.713,.283,.416),.326),(v(.372,.263,.57),.244)]):
        bush(p,v(s,s*.711,s*.76),'1e3828 507928',11,4)
        bush(p+Y*s*.283,v(s*.88,s*.379,s*.678),'901136 f85276',6,2,'bloom')
        if far:continue
        wood([p-Y*.54,p-Y*.179,p],[.074,.038,.008],5)
        for i in range(5):
            q=p+rad(i*2.4,s*U(.393,.887),s*U(.146,.419))
            line([p,q],[.009,.004],'3a5023',3)
            petals(q,U(.079,.131),'ad183c ff6f89',5)
    if far:return
    for p in [v(-.642,.533,-.365),v(-.978,.347,.12),v(.152,.526,.519),v(-.468,.119,.574),v(.618,.102,.369)]:
        moss(p,v(.327,.126,.214),N=6)
    shards(v(),v(1.21,0,.751),11)


def frontage():
    from mathutils.bvhtree import BVHTree
    T=np.vstack([d['p'] for d in b.k['s']])
    tree=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(T.size//3).reshape(-1,3).tolist(),all_triangles=True)
    def project(x,y,dz=.004):
        hit=tree.ray_cast((x,y,3),(0,0,-1))[0]
        return v(x,y,hit[2]+dz if hit else 0)
    return project
def seam(project,path,pal,mat):
    V=[];F=[];T=[]
    for i,(x,y,w) in enumerate(path):
        for j in range(3):
            V.append(project(x+w*(j-1),y,.005))
            T.append(hexc(pal[j]))
            if j and i:
                k=i*3+j
                F.extend([(k-4,k-1,k),(k-4,k,k-3)])
    face(V,F,T,mat,.6)
def hollow(project,x,y,w,ratio):
    # A slumped clay lip turns back down into the aperture.
    S=[];T=[];n=10
    for k,dep,c in [(1.43,-.017,'a6522b'),(1.12,.017,'ec9854'),(.89,.029,'ac4d26'),(.68,.009,'381509'),(.38,.007,'160b08')]:
        S.append([project(x+w*k*cos(a+.11)*(1+.13*sin(3*a)),y+w*k*ratio*sin(a),dep) for a in np.arange(n)*tau/n])
        T.append(np.tile(hexc(c),(n,1)))
    for i in range(len(S)-1):
        for j in range(n):
            u=(j+1)%n
            face([S[i][j],S[i][u],S[i+1][u],S[i+1][j]],[(0,1,2),(0,2,3)],[T[i][j],T[i][u],T[i+1][u],T[i+1][j]],'plaster')
    face(S[-1],[(0,j,j+1) for j in range(1,n-1)],T[-1],'plaster')



def audit():
    """Measure the indexed GLBs, including both leaf and glass primitives."""
    lines=[]
    def fmt(a):return ' × '.join('%.2f'%n for n in a)
    for i,name in enumerate(countries):
        stem='fl_'+name+'_b'
        raw=(models/(stem+'.glb')).read_bytes()
        assert raw[:4]==b'glTF' and len(raw)==struct.unpack_from('<I',raw,8)[0]
        size=struct.unpack_from('<I',raw,12)[0]
        gl=json.loads(raw[20:20+size])
        def read(idx):
            a=gl['accessors'][idx];buf=gl['bufferViews'][a['bufferView']]
            return np.frombuffer(raw,{5126:'<f',5125:'<I',5121:'B'}[a['componentType']],count=buf['byteLength']//{5126:4,5125:4,5121:1}[a['componentType']],offset=28+size+buf['byteOffset']).reshape(a['count'],-1)
        dims={};tri={};bad=0
        for node in gl['nodes']:
            part=node['name'];P=[];tri[part]=0
            for pr in gl['meshes'][node['mesh']]['primitives']:
                g={a:read(j) for a,j in pr['attributes'].items()}
                assert all(np.isfinite(z).all() for z in g.values())
                T=g['POSITION'][read(pr['indices']).reshape(-1,3)]
                bad+=int((np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)<1e-9).sum())
                tri[part]+=len(T)
                P.append(g['POSITION'])
                if part!='col':
                    assert np.max(np.abs(np.linalg.norm(g['NORMAL'],axis=1)-1))<.001
                    kind=gl['materials'][pr['material']]['name']
                    if kind=='s':assert not g['TEXCOORD_1'][:,1].any()
            P=np.vstack(P)
            dims[part]=np.ptp(P,axis=0)
            if part!='col':
                assert P[:,1].min()<=-.6
                dims[part][1]=P[:,1].max()
            else:assert len(P)==8 and tri[part]==12
        print('INDEX',stem,tri,'degenerate',bad,flush=True)
        assert 2400<=tri['mesh']<=3600 and 90<=tri['far']<=160
        assert 1.2<=max(dims['mesh'][::2])<=3.2 and dims['mesh'][1]<=2.5
        lines.append('| '+' | '.join([stem,locations[i],fmt(dims['mesh']),str(tri['mesh']),str(tri['far']),fmt(dims['col']) if 'col' in dims else '—'])+' |')
    (H.parent/'.cache'/'dimensions.md').write_text('\n'.join(lines),encoding='utf8')



if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])

"""The pits under the cold lamps. Blender -b ... --python deeps.py
Optional inspection passes after -- : block, study, tour, far, close.
"""
import sys,os,math,struct,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import B,hexc,norm,GAME,L,Vector,BVHTree
import numpy as np
from math import pi,sin,cos,tan,sqrt,atan2,degrees
import bpy
from PIL import Image
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'build'
names=['lampworks','rootcellar','kiln']
out=os.path.join(GAME,'..','pictures')
tau=2*pi
sides=(-1,1)
def count(d):return sum(len(a['p']) for v in d.values() for a in v)
def box(p,d,m,c,be=0,e=0,t=1):b.box(p,d,m,c,be,emit=e,taper=t)
def block(p,d,m,c,be=0,e=0):
    box(p,d,m,c,be,e)
    if not far:b.colbox(p,d)
def rod(p,q,r,c,m='brushed',n=8,e=0,r1=None,cap=False):
    b.cyl(p,q,r,r1,m,c,n,emit=e,cap=cap)
def turn(prof,c,m='brushed',n=10,p=(0,0,0),e=0,cap=True,soft=False):
    b.lathe(prof,m,c,n,p,soft,emit=e,cap=cap)
def tube(path,r,c,m='brushed',n=7,e=0,cap=False):
    b.loft([(p,w,w) for p,w in zip(path,r if not np.isscalar(r) else [r]*len(path))],m,c,n,cap=cap,emit=e)
def face(pts,c,m='paint',e=0):
    b.poly(pts,[tuple(range(len(pts)))],m,c,emit=e,orient=False)
def arc(rx,ry,y,z=0,n=16,start=0,end=pi):
    return [(rx*cos(a),y+ry*sin(a),z) for a in np.linspace(start,end,n+1)]
def band(r,w,y,c,m='brushed',e=0,n=48,a=0,stop=tau):
    v=[(k*sin(i),y,k*cos(i)) for i in np.linspace(a,stop,n+1) for k in (r,r+w)]
    b.poly(v,[(i,i+1,i+3,i+2) for i in range(0,n*2,2)],m,c,emit=e,orient=False)
def rim(r,y,w,c,m='brushed',e=0,n=32):
    tube([(r*sin(i),y,r*cos(i)) for i in np.linspace(0,tau,n+1)],w,c,m,6,e)
def disc(x,y,z,r,h,c,m='brushed',n=24,e=0):
    rod((x,y,z-h/2),(x,y,z+h/2),r,c,m,n,e,cap=True)
def palette(idx):
    global t,wall,wc,metal,trim,deep,hot,light,base,skin
    t=idx
    wall,wc,metal,trim,deep,hot,light,base,skin=[
    ('brick','8cd7df','bc6244','ffb967','193645','ffae37','54f7ef','6e989f','brushed'),
    ('junglebark','eeb3bf','9f5462','ffd184','381f40','ffd049','f69853','998c92','bark'),
    ('basalt','7f7993','8b3041','e7b580','211d32','ff5028','fff2b2','726580','brushed')][t]
def plan():
    x=0;z=4
    for j,d in enumerate([12,12,13,13,21]):
        w=[[14,17,15,18,21],[15,14,18,16,21],[14,18,16,15,21]][t][j]
        h=[[15,18,14,19,29],[15,17,20,16,28],[14,20,16,18,26]][t][j]
        dx=[[9,-9,-9,9,0],[-9,-9,9,9,0],[9,9,-9,9,0]][t][j]
        yield j,x,z-d,w,d,h,dx
        z-=2*d+10;x+=dx
def shell(j,w,d,h,dx):
    # Materials meet at the spring line. Ceiling is a single inward facing surface.
    boss=j==4;roundhall=boss and t==2
    foot=9 if not boss else 12
    if t==0 and not far:
        block((0,-.45,0),(21,.9,d*2),'flagstone',base)
        for s in sides:
            u=w-10.5
            block((s*(10.5+u/2),-.97,0),(u,.6,2*d),'flagstone',deep)
            box((s*(10.5+u/2),-.22,0),(u,.16,2*d),'paint','138f9c',e=.63)
            for end in sides:box((s*(10.5+u/2),-.38,end*d),(u,.79,.43),wall,wc)
            block((s*10.4,.54,0),(.18,1.08,2*d),skin,metal) if mode=='block' else None
    else:
        block((0,-.4,0),(2*w,.8,2*d),'flagstone',base)
    for s in sides:
        with b.at((0,0,s*(d+.38)),(0,180 if s>0 else 0,0)):
            span=21*tan(pi/16) if roundhall else w+.4
            if boss and s<0:
                if not roundhall:block((0,h/2,0),(2*span,h,.76),wall,wc)
            else:
                for side in sides:block((side*(span+3)/2,h/2,0),(span-3,h,.76),wall,wc)
                block((0,h/2+3,0),(6,h-6,.76),wall,wc)
                if j==0 and s>0:
                    block((0,3,-.17),(6,6,.25),'paint','ffdf9c',e=1.)
                    tube(arc(3,3,3,.5),.4,trim)
                    for u in sides:
                        with b.at((0,0,.22),k=(u,1,1)):
                            for n in range(5):
                                x0,x1=n*.6,(n+1)*.6
                                b.extr([(x0,6.3),(x1,6.3),(x1,3+sqrt(max(0,9-x1*x1))),(x0,3+sqrt(9-x0*x0))],.34,skin,deep)
                if s<0 and not far:b.mark('gate'+str(j+1),(0,0,.38))
                if mode=='block' or far:
                    for side in sides:box((side*3.5,3,.5),(1,6,1),skin,metal)
                    box((0,6.5,.5),(8,1,1),skin,trim,e=.35)
                else:portal(s,j)
        if not roundhall and (far or mode=='block' or not lake(j,s)):
            block((s*(w+.37),foot/2-.5,0),(.74,foot+1,d*2),wall,wc)
    if roundhall:
        for k in range(1,16):
            with b.at(r=(0,22.5*k,0)):
                block((0,6,21.4),(43*tan(pi/16),12,.8),wall,wc)
        if mode=='block' or far:box((0,13,0),(45,2,45),wall,wc)
        else:dome()
    else:
        n=8 if far else 20
        p=arc(w,h-foot,foot,d,n);q=arc(w,h-foot,foot,-d,n)
        for a in range(n):
            face([p[a+1],q[a+1],q[a],p[a]],wc,wall)
    if not boss:
        # dogleg, 8.48 clear between opposed door reveals
        with b.at((dx/2,0,-d-5)):
            block((0,-.4,0),(16,.8,10),'flagstone',base)
            block((0,7.8,0),(16,1,9),wall,wc)
            for s in sides:
                block((s*8,3.65,0),(.8,7.3,9),wall,wc)
            if not far and mode!='block':elbow(dx)
    if far:return
    if boss:b.mark('boss',(0,0,0))
    else:
        for x,z in [(-5,-3),(4,4),(3,-6),(-4,5),(0,0)][: [3,4,4,5][j]]:
            b.mark('foe'+str(j+1),(x,0,z))
def blockout(j,w,d,h):
    for s in sides:
        for z in [-d+2,0,d-2]:
            box((s*(w-1.9),4,z),(3.8,8,3),skin,metal)
            box((s*(w-2),3,z),(4,.6,3.1),'paint',light,e=.7)
        tube(arc(w-1,h-9,8,4*s),.6,trim,skin)
    if j==4:
        if t!=2:rod((0,0,-14),(0,16,-14),6,metal,skin,10,cap=True)
        else:band(14,2,.03,hot,'paint',1)
def rooms():
    for j,x,z,w,d,h,dx in plan():
        with b.at((x,0,z)):
            shell(j,w,d,h,dx)
            if mode=='block':blockout(j,w,d,h)
            elif not far:fit(j,w,d,h)
            else:distance(j,w,d,h)
        print(names[t],j+1,count(b.cur)+count(b.detv),flush=True)


# Interior contact sheets. Use game coordinates for every camera and lamp.
def setup(W):
    global scene,cam
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=1 if mode=='block' else 4
    scene.cycles.max_bounces=0;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=8
    scene.render.resolution_x=W;scene.render.resolution_y=int(W*.6)
    scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
    scene.view_settings.view_transform='AgX'
    scene.world.color=(.01,.01,.01);scene.world.use_nodes=False
    ca=bpy.data.cameras.new('walk');ca.lens=16
    cam=bpy.data.objects.new('walk',ca);scene.collection.objects.link(cam);scene.camera=cam
def show(ds,offset=(0,0,0)):
    if not ds:return
    get=lambda key:np.concatenate([a[key] for a in ds])
    v=get('p').reshape(-1,3)+offset;n=get('n').reshape(-1,3)
    m=bpy.data.meshes.new('preview');o=bpy.data.objects.new('preview',m);scene.collection.objects.link(o)
    m.vertices.add(len(v));m.vertices.foreach_set('co',v.astype('f').ravel())
    m.loops.add(len(v));m.loops.foreach_set('vertex_index',np.arange(len(v),dtype='i'))
    m.polygons.add(len(v)//3);m.polygons.foreach_set('loop_start',np.arange(0,len(v),3,dtype='i'));m.update()
    col=get('c').reshape(-1,4);mat=get('u2').reshape(-1,2)
    rgb=col[:,:3];emit=np.maximum(mat[:,1:],0)
    amb=np.array([[.34,.48,.62],[.48,.34,.51],[.32,.32,.5]][t])
    shade=(.62+np.maximum(0,n@np.array([-.58,.65,.46]))*.69)[:,None]
    gain=(.17 if mode=='far' else .68) if mode!='block' else 1.3
    for key,val in [('base',rgb*col[:,3:]),('lit',rgb*(emit*2.5+shade*col[:,3:] *amb*gain))]:
        a=m.color_attributes.new(name=key,type='FLOAT_COLOR',domain='POINT')
        a.data.foreach_set('color',np.c_[val,np.ones(len(v))].astype('f').ravel())
    ma=bpy.data.materials.new('interior');ma.use_nodes=True;m.materials.append(ma)
    tree=ma.node_tree;p=tree.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.56
    for key,slot in [('base','Base Color'),('lit','Emission Color')]:
        a=tree.nodes.new('ShaderNodeVertexColor');a.layer_name=key
        tree.links.new(a.outputs[0],p.inputs[slot])
    p.inputs['Emission Strength'].default_value=1
    mix=tree.nodes.new('ShaderNodeMixShader')
    for i,node in enumerate([tree.nodes.new('ShaderNodeNewGeometry').outputs['Backfacing'],p.outputs[0],tree.nodes.new('ShaderNodeBsdfTransparent').outputs[0]]):
        tree.links.new(node,mix.inputs[i])
    if mode not in ('block','study'):tree.links.new(textured(tree,m,ds,v,n,rgb,mat,emit,col,shade),mix.inputs[1])
    tree.links.new(mix.outputs[0],tree.nodes['Material Output'].inputs[0])
def lamp(p,c,W):
    l=bpy.data.lights.new('light','POINT');l.color=hexc(c);l.energy=W;l.shadow_soft_size=1.1
    o=bpy.data.objects.new('light',l);scene.collection.objects.link(o);o.location=p
def sheet(views,ncol,title):
    W,H=scene.render.resolution_x,scene.render.resolution_y
    im=Image.new('RGB',(W*ncol,H*math.ceil(len(views)/ncol)))
    for i,(p,q,f) in enumerate(views):
        import mathutils
        back=(Vector(p)-Vector(q)).normalized();right=Vector((0,1,0)).cross(back).normalized()
        cam.location=p;cam.data.lens=f;cam.rotation_euler=mathutils.Matrix([right,back.cross(right),back]).transposed().to_euler()
        scene.render.filepath=os.path.join(out,title+'_frame.png')
        bpy.ops.render.render(write_still=True)
        im.paste(Image.open(scene.render.filepath),(i%ncol*W,i//ncol*H))
    im.save(os.path.join(out,title+'.jpg'),quality=94,subsampling=0)
    os.remove(scene.render.filepath)
def inspect():
    setup(dict(block=320,study=560,far=400,tour=704).get(mode,512))
    if mode in ('tour','far','close'):readback()
    else:show(b.k['s']+b.detv.get('s',[]))
    views=[]
    for j,x,z,w,d,h,dx in plan():
        views.append(((x,1.75,z+d-(4 if j==0 else 1)),(x,5.8 if j<4 else 12.1 if t==2 else 8,z-6),16))
        if mode=='block' and dx:
            views.append(((x,1.75,z-d+1),(x+dx*.4,2,z-d-5),15))
            views.append(((x,1.75,z-d-5),(x+dx,2,z-d-8),15))
            views.append(((x+dx,1.75,z-d-5),(x+dx,3,z-d-13),15))
        if mode in ('tour','study','close'):
            s=[1,-1,1,-1,1][j]
            if t==0 and j in (1,3):s=-1
            views.append(((x,1.8,z),(x+s*w*.82 if j<4 else x+2,5.2 if j<4 else (26 if t==2 else 7),z-9),16))
        if mode not in ('block','far'):
            lamp((x,9,z),['86dfff','ffbf87','ff9272'][t],2100)
    if mode!='block':
        for key,p in b.anchor.items():
            if key.startswith(('warm','cool')):
                lamp(p,'ffaf57' if key.startswith('warm') else '53dfff',640)
    sheet(views,4 if mode=='block' else 2,mode+'_'+names[t])
def main():
    global b,far
    for i,name in enumerate(names):
        if args[1:] and name not in args[1:]:continue
        palette(i);b=B(i+73);far=False
        if mode not in ('tour','far','close'):rooms()
        if mode=='count':
            validate();far=True
            with b.far():rooms()
        elif mode=='build':finish(name)
        else:inspect()
    if mode=='build' and (not args[1:] or 'door' in args):door()


def sigil(scale=1):
    # Wick, seed and crucible
    if t==0:
        disc(0,0,0,1.26,.28,metal)
        disc(0,0,.19,1,.18,deep)
        v=[(0,1),(-.49,-.03),(-.4,-.49),(0,-.73),(.4,-.49),(.49,-.03)]
    elif t==1:
        v=[(0,1.32),(-.69,.19),(-.57,-.56),(0,-1),(.57,-.56),(.69,.19)]
        for s in sides:tube([(0,-1.25,.14),(s*1,-.4,.16),(s*1.3,.58,.16),(s*.9,1.5,.12)],[.25,.22,.13,.02],trim)
    else:
        v=[(0,1.12),(-.67,.35),(0,-1.12),(.67,.35)]
        for s in sides:
            with b.at((s*1,.17,.05),(0,0,-s*24)):box((0,0,0),(.28,1.95,.43),'marble','59daca',.04)
    with b.at((0,0,.29)):b.extr(v,.25,'paint',hot,emit=1.1)
    with b.at((0,-.14,.45),k=.48):b.extr(v,.24,'brushed',deep)
def portal(s,j):
    with b.at((0,0,.42)):
        for u in sides:
            block((u*3.67,3,.29),(1.34,6,1.26),skin,deep,.09)
            for y in (.57,5.55):
                box((u*3.84,y,.38),(1.68,.88,1.44),skin,metal,.11)
            box((u*3.31,3,.935),(.13,4.3,.1),'paint',hot if s<0 else trim,e=.85 if s<0 else 0)
        box((0,6.46,.28),(9,.92,1.32),skin,metal,.12)
        if s>0:return
        if t==0:
            for r,c in [(4.75,deep),(4.28,trim),(3.88,metal)]:
                tube(arc(r,r*.94,5.57,.34),.33,c)
        if t==1:
            for u in sides:
                tube([(u*5,0,.5),(u*4.6,3,1),(u*4.65,6,.81),(u*3.45,8,.52),(u*.34,9.4,.5),(-u*.75,11,.5)],[.8,.69,.66,.51,.46,.08],'ffd598','junglebark',9)
        if t==2:
            for u in sides:
                for k in range(4):
                    box((u*(1.5+.85*k),8.48-.47*k,.14),(.78,4.55-.98*k,1),skin,metal if k%2 else deep,.09)
        with b.at((0,8.42 if t==1 else 7.84,1),k=1.46):sigil()
def elbow(dx):
    with b.at(r=(0,0,0),k=(1 if dx>0 else -1,1,1)):
        for u in sides:
            with b.at(r=(0,90-90*u,0)):
                box((-3,1,-4.11),(8.8,2,.24),skin,deep)
                box((-3,1.95,-3.95),(8.8,.14,.12),'paint',hot,e=.85)
                box((-7.60,1.95,0),(.12,.14,8.25),'paint',hot,e=.85)
                for k in range(3):
                    for a in sides:
                        with b.at((-5+k,3.94+a*.36,-4.02),(0,0,44*a)):
                            box((0,0,0),(.22,1.23,.26),skin,hot,e=.95)
                for x in [-6.8,-1]:
                    box((x,3.66,-4.22),(.58,7.32,.64),skin,metal,.06)
        for x in [-5,0,5]:box((x,7,0),(.68,.6,8.6),skin,deep)
        for x,z,X,Z in [(-4.5,3, .17,4),(0,0,7,.17),(4.5,-3,.17,4)]:
            box((x,.014,z),(X,.028,Z),'paint',hot,e=.6)
        for u in sides:
            with b.at((-3.5*u,0,1*u),(0,180 if u<0 else 0,0)):
                band(.92,.17,.014,hot,'paint',.6,8,pi,1.5*pi) # outside bend
def floor(j,d):
    r=8.2 if j<4 else 9.4
    if t==0:
        for s in sides:
            for x,w,c in [(8.8,.16,trim),(9.25,.57,deep),(9.89,.17,metal)]:
                box((x*s,.014,0),(w,.028,2*d),skin,c)
    if t==1:
        for i in range(6):
            band(r-.36*i,.16,.018,('79505b','c88d64','b07668')[i%3],'planks',n=40)
    if t==2:
        band(r-.36,.65,.015,deep)
        for a in range(12):
            band(r-.2,.27,.02,metal if a%2 else hot,'brushed',.42 if not a%2 else 0,4,a*pi/6+.03,(a+1)*pi/6-.03)
    if j<4:
        for u in sides:
            box((u*2.56,.024,-(d+7.6)/2),(.19,.048,d-7.6),'paint',hot,e=.62)
            b.mark('warm',(u*3.14,3.37,-d+1.68))
            turn([(.36,-.8),(.56,0),(.26,.81)],hot,'paint',6,(u*3.59,3.37,-d+1.17),.96)
    else:
        with b.at((0,0,-17.7)):
            turn([(1.6,0),(1.5,.25),(.88,.4),(.59,1.25),(1.1,1.53),(1.13,1.79)],metal,skin,10)
            turn([(1.15,1.64),(1.15,1.76)],hot,'paint',10,e=.95)
            b.colbox((0,.9,0),(2.17,1.8,2.17));b.mark('prize',(0,0,0))
def ribs(j,w,d,h):
    y=12 if j==4 else 9
    for z in np.linspace(-d+.7,d-.7,5 if j==4 else 4):
        if t==1:
            path=arc(w-.84,h-y-1,y,z,20)
            for i,(x,a,v) in enumerate(path):
                path[i]=(x,a+.36*sin(i*.9+z),v+.45*sin(i*.72))
            tube(path,[.87+.23*cos(i*1.25) for i in range(21)],'f6c892','junglebark',9)
        elif t==0:
            tube(arc(w-.5,h-y-.58,y,z),.68,deep,'castle',8)
            tube(arc(w-1.1,h-y-1.07,y,z),.19,metal)
        else:
            tube(arc(w-.5,h-y-.73,y,z,10),.83,deep,'hellsteel',6)
            tube(arc(w-1.32,h-y-1.32,y,z,10),.11,hot,'paint',5,.75)
        for s in sides:
            x=s*(w-1.02)
            if t==1:
                tube([(x-s*1.6,-.7,z),(x-s*.5,2,z-.22),(x,6,z+.36),(x,y+.4,z)],[1.8,1,.77,1.1],'fbd19d','junglebark',9)
                b.colbox((x-s*.92,3,z),(3,6,2.4))
            else:block((x,y/2,z),(1.58,y,1.65),wall,wc,.15)
def fit(j,w,d,h):
    floor(j,d)
    if j<4 or t!=2:ribs(j,w,d,h)
    [works,cellar,foundry][t](j,w,d,h)
    if mode!='study':finish_room(j,w,d,h)
def lake(j,s):
    return t==0 and (j==1 and s==-1 or j==3)
def sleeper(d,s):
    # Inside the reveals of the observation tank. Dark leviathan, shut eye, whiskers.
    block((0,4.2,-6),(2*d+9,14,.4),'paint','185475',e=.46)
    b.colbox((0,4,0),(d*2,10,.48))
    for u in sides:
        box((u*d,4,-3),(.6,13,6.5),'paint','164761',e=.3)
        box((0,4.25+u*5,-3),(2*d,.65,6.6),'paint','164761',e=.31)
    for i in range(-2,3):
        box((i*d*.49,4.45,.24),(.45,9.4,.58),'brushed',metal,.05)
    for y in [1,8.45]:box((0,y,0),(d*2,1.8,1.04),'brushed',deep,.13)
    with b.at((1,4.2,-3.44),(0,0,6),k=(1,1,.54)):
        tube([(-17,1,0),(-8,.1,0),(-4,0,0),(2,0,0),(6,-.8,0),(8,-1,0)],[2.3,3.4,4,4.25,3,1.2],'0a1a36','paint',14,cap=True)
        tube(arc(1.62,.51,1,4.3,10,pi,tau),.099,'76caca','paint',6,.8)
        for k in range(5):
            tube([(-4-k*1.44,2,2.3),(-3-k*1.44,1,3.49),(-3.5-k*1.44,-1.2,3.78)],[.24,.15,.02],'3394ad','paint',6,.45)
        for k in range(3):
            tube([(6,-1+k*.36,2),(8,-.65+k*.36,2),(10,1.6+k*.34,1),(13,1.4+k*.61,1)],[.18,.13,.091,.015],'56afc6','paint',6,.42)
def lantern(p,size,dark=False):
    with b.at(p,k=size):
        turn([(.26,0),(.57,.41),(.52,1.14),(.25,1.39)],'317885' if dark else light,'brushed',6,e=0 if dark else .56,cap=False)
        turn([(.27,1.34),(.43,1.4),(.18,1.57)],metal,n=6,cap=False)
        turn([(.24,-.14),(.37,.12)],trim,n=6)
def oven():
    turn([(2.53,0),(2.75,.37),(2.56,3.52),(2.16,4.52),(1.29,5.1),(.95,7.76)],'e4a18c','brick',16)
    for r,y in [(2.75,.5),(2.62,3.42),(1.6,5),(1.13,6.85)]:
        turn([(r,y-.19),(r,y+.19)],metal,n=16,cap=False)
    disc(0,2.16,2.47,1.45,.61,metal)
    disc(0,2.16,2.82,1.22,.19,'0c1626')
    for i in range(-2,3):box((i*.38,2.16,2.96),(.12,2.41-abs(i)*.24,.18),'brushed',deep)
    for s in sides:
        tube([(s*2.52,0,1.3),(s*2.6,4.3,1),(s*2.12,5.2,.62),(s*1.02,5.56,.41)],.32,metal)
def works(j,w,d,h):
    for s in sides:
        with b.at((s*10.4,0,0)):
            b.colbox((0,.61,0),(.29,1.22,d*2))
            for y in [.28,1.17]:box((0,y,0),(.21,.16,d*2),skin,metal)
            for z in np.linspace(-d+.2,d-.2,12):box((0,.61,z),(.22,1.22,.22),skin,deep)
        with b.at((s*w,0,0),(0,-s*90,0)):
            if lake(j,s):sleeper(d,s)
            if j==0 or j==2 or (j==1 and s==1):
                y=[2.2,2.8,4.9][j];f=w-11.7
                box((0,y-.4,f),(2*d,.66,1.86),skin,deep,.09)
                box((0,y-.19,f+.95),(2*d,.22,.16),skin,metal)
                for k in range(-5,6):
                    if k%4!=0:lantern((k*2.18,y,f),1.19,k%3==0)
            if j in (2,3):
                for z in ([-8,8] if j==2 else [s*9]):
                    with b.at((z,0,2.55),k=.88):oven()
            for a in range(2):
                f=2.24+a*1.22
                tube([(-d,-.4,f),(-d+1.4,7.08-a*.86,f),(-d+2.17,8.2-a*.86,f),(d-2,8.2-a*.86,f),(d-1,7.3-a*.86,f),(d-1,-.4,f)],.47-a*.16,metal)
        for z in ([-6] if j<4 else [-10,10]):
            b.mark('cool',(s*9.68,2.88,z));lantern((s*10.4,1.26,z),1.46)
    if j==4:
        # crucible suspended from crown above the offering
        with b.at((0,4.95,-14),k=2.43):oven()
        for s in sides:
            block((s*5,2.6,-14),(2.8,5.2,6),wall,wc,.22)
        for i in range(11):
            a=tau*i/11
            for u in range(9):
                x,z=14*cos(a),14*sin(a);y=5.2+u*1.85+sin(i*7)
                if u==0:rod((x,y,z),(x,29,z),.09,metal,n=4)
                lantern((x,y,z),.94,True)
    if j==2:
        b.mark('spin',(0,9.7,-d+2.6))
        disc(0,9.7,-d+1.32,.48,2.65,metal)


def fungus(p,k):
    with b.at(p,k=k):
        tube([(0,0,0),(-.1,.68,0),(.07,1.57,0),(.2,1.96,0)],[.45,.29,.27,.41],'eac28c','marble',7)
        turn([(.27,1.73),(1.06,1.87),(1.18,2.1)],'ffde85','paint',9,(.2,0,0),.97,False)
        turn([(1.22,2.06),(.92,2.54),(.39,2.74),(.04,2.76)],'ff8151','paint',9,(.2,0,0),.48,False,True)
def jar(p,k,a):
    with b.at(p,k=k):
        c=['438abb','ce6723','aa3377','639d42'][a%4]
        if k>1.02:weather(a)
        turn([(.72,0),(.9,.28),(.9,1.44),(.56,1.97),(.56,2.11)],c,'brushed',8,e=.36,cap=False)
        turn([(.69,2),(.67,2.22),(.49,2.31)],'be7755','planks',8)
        turn([(.77,.03),(.97,.25)],metal,n=8,cap=False)
        # glint
        tube([(-.32,1.18,.8),(-.33,1.5,.8),(-.24,1.81,.64)],[.083,.088,.018],'fff2cb','paint',4,.9)
def cellar(j,w,d,h):
    for s in sides:
        with b.at((s*w,0,0),(0,-90*s,0)):
            if j<4:
                f=w-10.48
                b.colbox((0,4,(w-10)/2),(d*2,8,w-10))
                for a,x in enumerate([-d*.635,0,d*.635]):
                    huge=(j==1 and a==1 or j==2 and s==-1)
                    for row in range(1 if huge else 2):
                        y=.47+row*4.21
                        box((x,y,1.78),(d*.63,.79,4.28),'planks','ffe19b',.13)
                        box((x,y-.16,3.95),(d*.64,.31,.28),skin,metal)
                        if huge:jar((x,.87,2.4 if j==1 else 2.9),2.48 if j==1 else 3.16,a+j)
                        else:
                            for l in [-1,0,1]:
                                jar((x+l*2.19,y+.39,2.45),b.r.uniform(.61,1.25),l+row+j)
                for u in sides:
                    tube([(u*d*.92,-.42,4.38),(u*d*.82,2.91,4.6),(u*d*.51,4.18,4.19),(u*d*.34,5.11,3.95),(u*d*.23,8.5,3.66),(0,12,1.74)],[1.18,.89,.65,.45,.42,.12],'d58365','junglebark',8)
            else:
                for l in range(-2,3):
                    x=l*7.2
                    tube([(x,-1,5),(x+s,3,2),(x-1,9,1),(x,14,2),(x,20,5)],[2.5,1.5,1,1.6,.45],'d79469','junglebark',9)
                    b.colbox((x,3,3),(4.2,6,6.5))
            for u in sides:
                pos=(u*(d-3.3),0,w-(11.1 if j!=4 else 14))
                fungus(pos,1.33)
                if u<0 or j==4:b.mark('warm',(pos[0],2.83,pos[2]+1.75))
        if j<4:
            with b.at((s*7.4,0,-d+1.32)):
                tube([(s*2,-1,0),(s*.24,3,0),(s*.56,6,0),(-s*1.6,10,0),(-s*6,h-1,0)],[2.31,1.46,1.18,1.35,.66],'dea274','junglebark',10)
                b.colbox((s*1,3,0),(4,6,2.86))
                fungus((-s*.79,0,1.47),1.08)
    if j==4:
        b.mark('spin',(0,11.8,-8))
        for s in sides:
            for k in range(4):
                tube([(s*(7+k*2.9),-.5,-12+k),(s*(8.6+k*1.81),5,-9+k),(s*9,11,-7+k),(s*(8-k),16,-6+k),(s*3,21,-7+k),(s,29,-11+k)],[1.9,1.18,1.44,1.18,.97,1.34],'f5b373','junglebark',8)
            b.colbox((s*11.7,3,-10),(12,6,7))
        if mode=='study':
            with b.at((0,11.8,-8)):heart()
def heart():
    turn([(1,-5),(4,-2.4),(5,1),(3.9,3.7),(.5,5)],'ff693a','paint',16,e=.92)
    for k in range(11):
        a=k*tau/11
        path=[]
        for u in np.linspace(-1.2,1.28,16):
            r=6.1*cos(u)+.63*sin(4*u+a*5)
            path.append((1.3*r*cos(a+u),6.6*sin(u),r*sin(a+u)))
        tube(path,[.47+.37*sin(pi*i/15) for i in range(16)],['bc6a49','ffa454','7c4146'][k%3],'junglebark',9,cap=True)
def statue():
    # blanks with mitred shoulders and masks still in the stone
    carver()
    box((0,.46,0),(3.75,.96,3.13),'obsidian','ecd3aa',.16)
    for s in sides:
        box((s*.71,2,0),(1.16,2.6,1.54),'castle','a498b5',.13)
        with b.at((s*1.57,4.16,.18),(0,0,s*11)):
            box((0,0,0),(.94,3.35,1.37),'castle','cebfb6',.19)
    turn([(1.35,2.61),(1.11,3.77),(1.78,5.38),(1.32,5.88),(.76,6.13)],'d4c0aa','castle',8)
    turn([(1.44,5.6),(1.39,5.97),(.91,6.29)],'3dc4c1','brushed',8)
    with b.at((0,6.99,.29),(9,0,0)):
        box((0,0,0),(1.84,2.21,1.8),'marble','e6cdad',.4,t=1.09)
        box((0,.82,0),(2.13,.39,2.04),skin,metal,.08)
def glaze(w,d):
    for y,c,ht in [(1.58,'ff3021',2.8),(3.76,'ff711c',1.66),(5.08,'cf1c30',1.05)]:
        box((0,y,.14),(2*d,ht,.38),'paint',c,e=.85)
    for i in range(32):
        x=b.r.uniform(-d,d);y=b.r.uniform(1,5.45)
        box((x,y,.36),(b.r.uniform(.53,4),b.r.uniform(.07,.44),.14),'paint',b.r.choice(['ffce57','ff5726','b61129']),e=1.21)
    for x in np.linspace(-d,d,9):
        box((x,3.14,.65),(.41,6.32,1.15),skin,deep)
        with b.at((x+.47,3.15,.63),(0,0,-8)):box((0,0,0),(.11,4.64,.11),'paint','ffc79e',e=.78)
    for y in [.59,5.86]:box((0,y,.5),(d*2,1.2,1.71),skin,deep,.14)
def foundry(j,w,d,h):
    for s in sides:
        if j<4:
            with b.at((s*w,0,0),(0,-90*s,0)):
                glaze(w,d)
                for k in [-1,0,1]:
                    x=k*(d-4.36)
                    f=w-11.84
                    if j in [0,2] or j==1 and s<0:
                        with b.at((x,0,f),k=.91 if j==0 else 1.12):statue()
                        b.colbox((x,4,f),(4,8,3.23))
                    else:
                        with b.at((x,.1,f)):
                            bellows()
                            b.colbox((0,3,0),(4.55,6,4.55))
                b.mark('warm',(4,3,w-9.7))
                box((4,1.58,w-10.6),(.72,3.16,.72),skin,metal,.07)
                turn([(.52,2.85),(.74,3.17),(.1,4.53)],light,'paint',6,(4,0,w-10.6),1.18)
                b.colbox((4,1.6,w-10.6),(.8,3.2,.8))
            with b.at((s*7.7,0,-d+1.19)):
                if j in [1,3]:
                    statue();b.colbox((0,4,0),(4,8,3.14))
                else:
                    block((0,4,0),(3,8,2.41),'hellsteel','debbab',.18)
                    box((0,5,1.27),(.45,6,.22),'paint',hot,e=.92)
    if j==1:
        b.mark('spin',(0,10.62,-d+2.46));disc(0,10.62,-d+1.25,.51,2.51,metal)
    if j==4:
        for k in range(16):
            with b.at(r=(0,k*22.5,0)):
                if k:
                    block((3.88,6,20.6),(1.54,12,1.43),'hellsteel','beb2c1',.12)
                    box((0,5.46,20.8),(3,11,.69),skin,metal,.15)
                    box((0,5.56,20.33),(.48,11,.32),'paint',light,e=1.2)
                if k%4==2:b.mark('warm',(0,3,18.6))
                band(14,.92,.028,hot,'paint',.95,5,.034,.359)
                band(14.17,.26,.031,light,'paint',1.61,5,.04,.35)
        for r in [13.72,15]:band(r,.28,.033,metal,n=80)
def bellows():
    box((0,.41,0),(4.6,.92,4.59),'hellsteel','dbcbc7',.14)
    turn([(1.38 if k%2==0 else 2.39,.84+.39*k) for k in range(13)],'c23b43','leather',10)
    turn([(1.9,5.47),(2.31,5.65),(2.25,6.13),(.99,6.42)],metal,n=10)
    rod((0,6,0),(0,12,0),.58,trim)
def dome():
    for k in range(32):
        def p(a,i):
            v=i*pi/16;r=21.6*cos(v)
            return (r*sin(a*tau/32),11.95+14*sin(v),r*cos(a*tau/32))
        for i in range(7):
            face([p(k+1,i),p(k,i),p(k,i+1),p(k+1,i+1)],wc,'obsidian')
        if k%2==0:tube([p(k,i) for i in range(8)],.53,metal)
    rim(4.19,25.56,.46,light,'paint',1)
    box((0,28,0),(33,.28,33),'paint','14265a',e=.41)
    for _ in range(96):
        x,z=b.r.uniform(-8,8,2)
        box((x,27.61,z),(.11,.1,.11),'paint','ddf7ff',e=1.65)


atlas=None
def textured(tree,m,ds,v,n,rgb,mat,emit,col,shade):
    global atlas
    # Generate the same albedo patterns as the game and sample the kit UVs.
    if atlas is None:
        import textures
        atlas=bpy.data.images.new('pigments',width=2048,height=2048,float_buffer=True)
        keys='brick junglebark flagstone basalt brushed castle planks bark marble obsidian hellsteel grass'.split()
        pix=np.ones((2048,2048,4),'f')
        for i,key in enumerate(keys):
            ar=textures.make(key)[0][:,:,:3].astype(float)/255
            u=i%4*512;v0=i//4*512
            pix[v0:v0+512,u:u+512,:3]=np.clip(ar/ar.mean()**.82,.19,1.4)**1.6
        atlas.pixels.foreach_set(pix.ravel());atlas.update()
        atlas['keys']=keys
    lookup={L[key]:i for i,key in enumerate(atlas['keys'])}
    layer=np.array([lookup.get(int(l),15) for l in mat[:,0]])
    for key,val in [('coord',np.concatenate([a['uv'] for a in ds]).reshape(-1,2)),('tile',np.c_[layer%4,layer//4])]:
        a=m.uv_layers.new(name=key)
        a.uv.foreach_set('vector',np.asarray(val,'f').ravel())
    w=tree.nodes.new;link=tree.links.new
    uv=w('ShaderNodeUVMap');uv.uv_map='coord'
    tile=w('ShaderNodeUVMap');tile.uv_map='tile'
    def vec(a,action,d=None):
        x=w('ShaderNodeVectorMath');x.operation=action;link(a,x.inputs[0])
        if d is not None:
            if isinstance(d,float):x.inputs[1].default_value=(d,d,d)
            else:link(d,x.inputs[1])
        return x.outputs[0]
    im=w('ShaderNodeTexImage');im.image=atlas
    link(vec(vec(vec(uv.outputs[0],'FRACTION'),'ADD',tile.outputs[0]),'MULTIPLY',.25),im.inputs[0])
    fill=np.array([[.18,.32,.48],[.36,.23,.38],[.21,.21,.38]][t])*shade
    fill*=.5 if mode=='far' else 1
    for j,x,z,wd,d,h,dx in plan():
        lamps=[((x,h*.54,z),['99efff','ffcc81','ff9779'][t],11,1)]
        if t==2:
            lamps.extend([((x+s*(wd-3),3,z),'ff5122',9,2.2) for s in sides])
        if t==0:lamps.extend([((x+s*11,1,z),'50ffff',8,1.4) for s in sides])
        if j==4 and t==1:lamps.append(((x,10,z-8),'ff7837',9,3))
        for key,p in b.anchor.items():
            if key.startswith(('warm','cool')) and abs(p[2]-z)<d:
                lamps.append((p,'ffad45' if key.startswith('warm') else '4dffff',4,3.7))
        mask=abs(v[:,2]-z)<d+6
        for p,c,r,pow in lamps:
            delta=p-v[mask];dist=np.linalg.norm(delta,axis=1)[:,None]
            nd=np.sum(n[mask]*delta,axis=1)[:,None]/(dist+.1)
            fill[mask]+=hexc(c)*pow*(.22+np.maximum(0,nd))/(1+(dist/r)**3)
    a=m.color_attributes.new(name='ink',type='FLOAT_COLOR',domain='POINT')
    a.data.foreach_set('color',np.c_[rgb*(fill*col[:,3:]**1.25+emit*3.25),np.ones(len(v))].astype('f').ravel())
    ink=w('ShaderNodeVertexColor');ink.layer_name='ink'
    result=w('ShaderNodeEmission');link(vec(ink.outputs[0],'MULTIPLY',im.outputs[0]),result.inputs[0])
    return result.outputs[0]


def inlay(j):
    # Inlaid compass made in three different workshops
    a=[6,5,8][t]+(j%2)*2
    for k in range(a):
        with b.at(r=(0,k*360/a,0)):
            pts=[(0,6),(-1.05,3.66),(-.53,2.73),(0,1.2),(.53,2.73),(1.05,3.66)]
            if t==1:pts=[(0,5.9),(-1.39,4.41),(-1.26,2.87),(0,1),(.85,2.77),(.92,4.48)]
            for i in range(2):
                face([(x*r,.023+i*.004,3.66+(z-3.66)*r) for x,z in pts[::-1] for r in [1-i*.19]],(metal if k%2 else deep) if not i else base,'flagstone')
            if t==2:
                box((0,.03,7),(.34,.06,1.36),skin,metal)
            else:
                face([(-.23,.031,3.68),(0,.031,4.69),(.23,.031,3.68),(0,.031,3.01)],trim,'brushed')
    for r in [1,1.34,6.24]:band(r,.12,.034,metal,n=32)
def finish_room(j,w,d,h):
    inlay(j)
    [mill_detail,growth,forge_detail][t](j,w,d,h)
def galaxy():
    # 9,901 tiny, inward-facing silhouette lanterns in the choir stalls.
    # Each suspension wire carries 25, except the final string.
    tris=[];col=[]
    for k in range(397):
        a=k*tau/397
        r=18.38+.53*sin(37*a)
        x,z=r*sin(a),r*cos(a)
        top=11.8+17*sqrt(1-(x/21)**2)
        bot=(5.1+2.5*cos(6*a)+.83*sin(98*a)) if abs(x)>10 else (9.6+.91*sin(59*a))
        dx,dz=.015*cos(a),-.015*sin(a)
        tris.append([(x-dx,top+.5,z-dz),(x+dx,top+.5,z+dz),(x,bot,z)])
        col.append([hexc('704636')]*3)
        for m in range(25 if k<396 else 1):
            y=bot+(top-bot)*(m+.52)/25
            dx,dz=.142*cos(a),-.142*sin(a)
            p=(x,y+.34,z);q=(x+dx,y+.06,z+dz);u=(x,y-.32,z);v=(x-dx,y+.06,z-dz)
            tris.extend([[p,q,u],[p,u,v]])
            c=hexc(['377383','b46b48','265061','638d84'][int(b.r.integers(4))])
            col.extend([[c*.6,c,c*.32],[c*.6,c*.32,c*1.18]])
    # normals point inward at positive z
    b.tri(tris,None,None,'brushed',np.asarray(col))
def mill_detail(j,w,d,h):
    for s in sides:
        # two pipes burst through the brickwork and bend into the flooded trench
        with b.at((0,0,-d+.61),k=(s,1,1)):
            for k in range(2):
                x=5.46+1.88*k
                tube([(x-1.4,9.8,-.86),(x-1.4,9.7,.31),(x-1,7.7,.41),(x,6.5,.57),(x,2.8,.71),(x+.84,1.74,.78),(10.5,1.74,.87),(11.54,.92,.92),(11.54,-.87,.92)],.51-k*.15,metal if k==0 else '387b77',n=9)
                for y in [3.25,5.63]:
                    turn([(.7-k*.15,y),(.7-k*.15,y+.24)],trim,n=9,p=(x,0,.62))
            b.colbox((7.87,3,.55),(5.51,6,1.41))
            for y in [2.46,7.04]:
                box((7.46,y,.04),(5.7,.47,.49),skin,deep)
        for i in range(68):
            x=b.r.uniform(10.61,w);z=b.r.uniform(-d,d)
            f=min(b.r.uniform(.09,1.52),w-x,x-10.5)
            face([(s*x-f,-.13,z),(s*x,-.13,z+.13),(s*x+f,-.13,z),(s*x,-.13,z-.13)],b.r.choice(['37cdcb','78ede1','126276']),'paint',.68)
        for z in np.linspace(-d+1.1,d-1.1,8):
            box((s*9.25,.052,z),(.48,.06,.25),skin,trim)
            if j<3 and (s>0 or j!=1):
                for y in (2.2 if j==0 else 2.8 if j==1 else 4.9,):
                    rod((s*11.9,y-.56,z),(s*11.9,h,z),.111,metal,n=5)
        for y in [1,6.4]:
            box((s*7.71,y,d-.24),(7.1,.64,.56),skin,metal)
        if j in [0,1]:
            # water pressure gauges
            with b.at((s*(7 if j!=1 else 8.6),5,-d+1.69),k=(1 if j==0 else 1.44)):
                disc(0,0,0,1.42,.56,deep,n=16)
                disc(0,0,.26,1.24,.19,trim,n=16)
                disc(0,0,.38,1.05,.08,'32596d',n=16)
                for k in range(9):
                    with b.at(r=(0,0,120-30*k)):box((0,.85,.45),(.09,.22,.08),'paint',light,e=.67)
                with b.at(r=(0,0,s*54)):box((0,.29,.56),(.115,1.14,.1),skin,hot,e=.99)
    if j==3:
        for s in sides:
            with b.at((s*7.58,0,-d+2.69),k=1.09):
                oven()
                rod((0,7,0),(0,16,0),1.02,deep,'brushed',12)
                for a in range(6):
                    turn([(1.29,8+.79*a),(1.29,8.22+.79*a)],metal,n=10,cap=False)
                b.colbox((0,4,0),(5.2,8,5.6))
    if j==1 or j==3:
        for s in sides:
            if lake(j,s):
                with b.at((s*w,0,0),(0,-90*s,0)):
                    for i in range(60):
                        x,y=b.r.uniform(-d,d),b.r.uniform(1.8,7.7)
                        r=b.r.uniform(.022,.105)
                        face([(x-r,y,-.78),(x,y-r,-.78),(x+r,y,-.78),(x,y+r,-.78)],light,'paint',.72)
    if j==4:
        galaxy()
        for s in sides:
            for i in range(3):
                x=s*(7+i*2.2)
                tube([(x,0,-15),(x,10+i,-15),(x-1.2*s,14+i,-15),(x-3*s,16+i,-15),(s*2,16+i,-15)],.72,metal,n=10)
                for y in [2,7,10]:
                    turn([(.94,y),(.94,y+.41)],trim,n=8,p=(x,0,-15))
            b.colbox((s*8.45,5,-15),(4.31,10,1.71))
            rod((s*4.8,14,-13),(s*4.8,28,-13),.27,deep)
def leaves(p,k,n=7):
    with b.at(p,k=k):
        for i in range(n):
            with b.at(r=(b.r.uniform(-13,23),i*360/n,b.r.uniform(-19,19))):
                u=b.r.uniform(.6,1.7)
                v=[(0,0,0),(-.35,u*.6,.53),(0,u*.64,.35),(.35,u*.6,.53),(0,u,1.31)]
                b.poly(v,[(0,2,1),(0,3,2),(1,2,4),(2,3,4),(1,4,3,0)],'paint',b.r.choice(['69923b','345739','a8b648','529c64']),orient=False)
def weather(a):
    # Low relief scenes carried inside thick cut glass
    c=['9adcf8','ffd047','fa8da8','acdd64'][a%4]
    if a%4==0:
        for i in range(-1,2):
            turn([(.23,1.02),(.26,1.21),(.1,1.46-.1*abs(i))],'d8fbff','paint',6,(i*.24,0,.86),.54)
            with b.at((i*.22,.69,.91),(0,0,-26)):box((0,0,0),(.047,.37,.065),'paint','c8ffff',e=1.15)
    elif a%4==1:
        disc(0,1,.92,.28,.12,'ffec98','paint',10,1.13)
        for k in range(8):
            with b.at((0,1,.92),(0,0,45*k)):box((0,.48,0),(.067,.24,.07),'paint',c,e=.92)
    elif a%4==2:
        disc(.08,1.23,.86,.31,.1,'ffe68b','paint',14,1.15)
        disc(.19,1.32,.92,.25,.09,'b44480','paint',14,.39)
        for i in range(4):box((0,.41+i*.116,.91),(1.1-.19*i,.052,.08),'paint','ffb25f',e=.91)
    else:
        for s in sides:
            with b.at((s*.16,.95,.92),(0,0,-s*36)):
                turn([(.043,-.47),(.15,0),(.03,.46)],c,'paint',5,e=.88,cap=False)
def growth(j,w,d,h):
    for s in sides:
        for u in sides:
            x=s*(10.66 if j<4 else 15.2)
            for i in range(5):
                z=u*(d-1-b.r.uniform(0,5))
                b.rock((x,.19,z),(1.48,1.08,1.65),'mossrock','8dac48',1)
                leaves((x-s*.63,.48,z),b.r.uniform(.7,1.24),5)
            for i in range(3):
                fungus((x-s*.64,0,u*(d-2.2-i*.7)),b.r.uniform(.35,.71))
            b.colbox((x,.57,u*(d-3.4)),(2.23,1.14,6.41))
        for k in range(9):
            x=s*b.r.uniform(3.9,9.5);z=-d+b.r.uniform(.5,3.6)
            top=h-1.5;low=b.r.uniform(6.2,top-2)
            tube([(x,h,z),(x+.6,top-1,z),(x-.62,(top+low)/2,z+.5),(x,low,z)],[.22,.14,.13,.08],'62853c','paint',5)
            leaves((x,low,z),.72,5)
            turn([(.06,-.76),(.31,-.12),(.12,.21)],hot,'paint',6,(x,low,z),.75)
        for z in np.linspace(-d+2,d-2,6):
            leaves((s*(w-1.32),8.54,z),1.41,5)
        tube([(s*(w-1),8.01,-d),(s*(w-1.3),8.48,0),(s*(w-1),8.39,d)],.69,'6d873b','mossrock',6)
        if j==3:
            for k in range(4):
                with b.at((s*(4+k*1.6),0,-1+sin(k)*2)):
                    rod((0,8.1,0),(0,h,0),.057,metal,n=4)
                    turn([(.14,6.78),(.75,7.76),(.46,8.27),(.07,8.69)],'ffbe3d','paint',7,e=.77,cap=False)
        if j==4:
            for i in range(4):
                tube([(s*(9+i),0,-12),(s*7.4,4,-10),(s*5.6,5,-9+i),(s*2.6,6.7,-8+i),(s*1.71,10,-9+i)],[1.3,.88,.76,.66,.52],'ef9460','junglebark',8)
                leaves((s*6.34,4.17,-8+i),1.57)
            for k in range(18):
                x=s*b.r.uniform(3,15);z=b.r.uniform(-11,6)
                turn([(.018,-.15),(.114,0),(.028,.15)],hot,'paint',5,(x,b.r.uniform(1,14),z),1.38,False)
        elif j in [1,3]:
            for i in range(3):
                with b.at((s*(6.6+i*1.46),0,-d+1.68)):
                    leaves((0,2.1,0),1.11)
                    jar((0,0,0),.98,j+i)
        if j==2:
            # giant's salt spoons
            with b.at((s*7,0,-d+2.18),(0,0,-s*11)):
                rod((0,0,0),(0,9,0),.27,trim)
                with b.at((0,9.8,0),k=(1,1.5,.48)):
                    disc(0,0,0,1.47,.7,metal)
                    disc(0,0,.38,1.29,.4,trim)


def carver():
    # Blank faces. Polished edges trace the parts already released by the chisel.
    for s in sides:
        with b.at((s*1.56,4.22,.22),(0,0,s*11)):
            box((0,-1.11,.12),(1.03,.48,1.6),skin,metal,.09)
            box((0,1.25,.01),(1.16,.73,1.83),'marble','dbb289',.14)
            for x in [-.22,.03,.28]:
                box((x,-1.55,.51),(.21,.82,.61),'castle','ddb996',.04)
        box((s*.71,1.22,.27),(1.32,.68,2.09),'marble','99899a',.09)
        with b.at((s*.56,4.97,1.44),(0,0,-s*44)):
            box((0,0,0),(.25,1.96,.3),skin,'50c8bd',.036)
        box((s*.85,7.18,.55),(.42,1.23,1.05),skin,metal,.07)
    turn([(1.4,2.83),(1.4,3.2)],metal,n=9)
    with b.at((0,4.29,1.44),k=.52):sigil()
def forge_detail(j,w,d,h):
    if j==4:
        for k in range(16):
            with b.at(r=(0,k*22.5,0)):
                for r in (12.51,15.72,18.8):
                    band(r,.42,.045,deep,n=6,a=.01,stop=pi/8-.01)
                if k:
                    with b.at((0,6.21,19.76),(0,180,0),1.7):sigil()
                    for s in sides:
                        box((s*2.21,6,20.7),(.42,12,.66),skin,metal,.06)
                        for y in [2.4,9.61]:
                            box((s*2.2,y,20.24),(.81,1.08,.79),skin,trim,.078)
                        for i in range(5):
                            x=s*b.r.uniform(0,3.5)
                            y=b.r.uniform(1,12)
                            turn([(.015,-.31),(.081,0),(.011,.31)],'ffad42','paint',5,(x,y,b.r.uniform(14,19)),1.4,False)
                for i in range(4):
                    with b.at(r=(0,5.625*i,0)):
                        box((0,.022,12.04),(.21,.042,1.56),skin,'62beba' if i==0 else metal)
        for a in [pi/4,pi*3/8]:
            rim(21.6*cos(a)-.24,11.95+14*sin(a)-.31,.29,trim,n=32)
    else:
        for s in sides:
            with b.at((s*w,0,0),(0,-90*s,0)):
                for k in [-1,0,1]:
                    x=k*(d-4.36)
                    f=w-11.84
                    if j in [1,3] and (j==3 or s==1):
                        with b.at((x,0,f)):
                            for u in sides:
                                rod((u*1.98,.9,1.66),(u*1.98,7,1.66),.18,trim)
                                for y in [1.21,5.77,6.83]:
                                    turn([(.31,y),(.31,y+.28)],deep,n=7,p=(u*1.98,0,1.66))
                                tube([(u*1.82,1.68,.83),(u*2.55,1.89,.83),(u*2.97,2.62,.83),(u*2.97,8.92,.83),(u*2.28,9.41,.83),(0,9.41,.83)],.31,metal,n=8)
                            for y in [7.1,8.14,9.62]:
                                turn([(.96,y),(.96,y+.41)],deep)
                            box((0,6.92,1),(4.91,.49,2.36),skin,deep,.08)
                            box((0,11,0),(2,2.1,2),skin,deep,.14)
                            with b.at((0,6.91,2.32),k=.63):sigil()
                    for y in [7.19,10.35]:
                        box((x,y,.32),(7.84,.59,1.33),'hellsteel','cc9c95')
            if j in [0,2]:
                with b.at((s*7.71,0,-d+1.56)):
                    for y in [.71,6.71,7.94]:
                        box((0,y,0),(3.78,.58,3.31),skin,metal,.086)
                    with b.at((0,4.1,1.24),k=1.27):sigil()
            for a in range(3):
                x=s*(4.81+1.83*a)
                box((x,h-4-a,-d+.19),(1.52,h*.46,1.16),'hellsteel','967071',.09)
                box((x,h-4-a,-d+.84),(.31,h*.35,.27),'paint',hot,e=.98)
            for k in range(32):
                x=s*b.r.uniform(9.73,w-1)
                z=b.r.uniform(-d,d)
                turn([(.02,-.17),(.069,0),(.01,.22)],'ff9848','paint',4,(x,b.r.uniform(.5,8),z),1.56,False)
        if j==2:
            with b.at((0,0,-2)):
                turn([(1.11,7.21),(3.4,8.61),(4.37,12.07),(4.1,13.9)],metal,'hellsteel',14)
                for y,r in [(7.88,2.41),(9.42,3.88),(11.62,4.4)]:
                    turn([(r,y),(r,y+.21)],hot,'paint',14,e=1.26,cap=False)
                for x in sides:
                    for z in sides:rod((x*2.8,11,z*2.8),(x*6,16,z*6),.24,deep,n=6)
        for x in [-6,0,6]:
            y=h-.44-abs(x)*.16
            box((x,y,0),(.66,.82,d*2),skin,metal,.09)
            box((x,y-.44,0),(.24,.19,d*2),'paint',light,e=.72)
def distance(j,w,d,h):
    for s in sides:
        for z in [-d*.6,0,d*.6]:
            box((s*(w-2),4,z),(3.6,8,3.81),skin,metal)
            box((s*(w-2),3.71,z),(3.81,1.2,4),'paint',light,e=.52)
        if t==0:box((s*10,.62,0),(.33,1.24,d*2),skin,metal)
    if j==4:
        if t==0:
            box((0,11,-14),(12,14,11),skin,metal)
            for s in sides:box((s*5,2,-14),(3,4,6),skin,deep)
            disc(0,11,-8.45,3.1,.41,deep,n=12)
        if t==2:band(14,1,.04,hot,'paint',1,16)
def validate():
    # Rays against the collision mesh. Also test a cylinder around each spawn.
    c=np.concatenate(b.col).reshape(-1,3)
    tree=BVHTree.FromPolygons(c.tolist(),np.arange(len(c)).reshape(-1,3).tolist(),all_triangles=True)
    seen=[]
    for key,(x,y,z) in b.anchor.items():
        if key.startswith(('foe','boss','gate')):
            for a in np.linspace(0,tau,12,endpoint=False):
                p=(x+.84*sin(a),y+3,z+.84*cos(a))
                hit=tree.ray_cast(p,(0,-1,0),3.2)
                assert hit[0] is not None and abs(hit[0].y-y)<.006 and hit[1].y>.9,(key,p,hit)
            seen.append(key)
    assert len(seen)==21 and sum(k.startswith(('warm','cool')) for k in b.anchor)==20
    print('floor pass',seen,flush=True)
    geo=np.concatenate([ds['p'] for ds in b.k['s']])
    # Clearance in the finished mesh as well as the simple collision.
    for pts in (geo,c.reshape(-1,3,3)):
        lo=pts.min(1);hi=pts.max(1)
        for j,x,z,w,d,h,dx in plan():
            for u in sides:
                if (j==4 and u<0) or (j==0 and u>0):continue
                test=(hi[:,0]>x-2.999)&(lo[:,0]<x+2.999)&(hi[:,2]>z+d*u-1.63)&(lo[:,2]<z+d*u+1.63)&(lo[:,1]<5.999)&(hi[:,1]>.07)
                assert not test.any(),(j,u,pts[test][:3])
    for j,x,z,w,d,h,dx in plan():
        for loc in np.arange(-8,8.01,.5):
            for edge in (-8,0,8):
                for xx,zz in [(loc,edge),(edge,loc)]:
                    hit=tree.ray_cast((x+xx,2,z+zz),(0,-1,0),2.1)
                    assert hit[0] is not None and abs(hit[0].y)<.001,(j,xx,zz)
    print('arena pass',flush=True)
def finish(name):
    global b,far
    validate();far=True
    with b.far():rooms()
    far=False
    save(name)
    b=B();shutter()
    with b.far():box((0,3,0),(6,6,.54),skin,metal)
    save(name+'_gate')
    b=B();spin()
    with b.far():
        if t==1:turn([(1,-5),(6,0),(1,5)],hot,'paint',8,e=.57)
        else:disc(0,0,0,2.9,.6,metal,n=12)
    save(name+'_spin')
def save(name):
    print('saving',name,count(b.k),count(b.detv),count(b.farv),flush=True)
    assert count(b.k)+count(b.detv)<=(10000 if name=='door' else 150000)
    assert count(b.farv)<=(420 if name=='door' else 9000)
    b.save('dp_'+name if name!='door' else 'wo_deep',2.7 if name in names else 1.3,14,ground=False)
def shutter():
    block((0,3,0),(6,6,.45),skin,deep,.12)
    for s in sides:
        with b.at(r=(0,90-90*s,0)):
            for i in range(9):
                x=(i-4)*.655
                box((x,3,.25),(.61,5.91,.22),skin,metal,.054)
                for y in [.5,5.5]:disc(x,y,.53,.135,.22,trim,n=6)
            for y in [.48,5.52]:box((0,y,.39),(5.98,.44,.23),skin,deep,.062)
            for u in sides:
                for y in sides:
                    with b.at((1.44*u,3+y*1.14,.36),(0,0,-y*u*54)):
                        box((0,0,0),(.35,3.41,.28),skin,trim,.05)
            disc(0,3,.52,1.77,.22,deep)
            with b.at((0,3,.71),k=1.16):sigil()
def spin():
    if t==1:
        heart()
        for k in range(8):
            with b.at(r=(0,45*k,0)):
                for s in sides:
                    tube([(0,6*s,1),(-2,4*s,3),(-3,2*s,4),(0,1*s,5.65),(1.42,0,5.26),(3,-2*s,3)],[.51,.38,.25,.33,.24,.08],'ffd28b','bark',7)
                leaves((0,3,5),.9)
    else:
        with b.at(r=(90,0,0)):
            rim(2.71,0,.27,metal,n=48)
            rim(2.34,.06,.09,hot,e=.92,n=36)
            turn([(.64,-.46),(.94,-.1),(.79,.46),(.41,.67)],trim,n=16)
            for k in range(12):
                with b.at(r=(0,30*k,0)):
                    box((0,0,1.52),(.26,.41,2.33),skin,metal,.07)
                    with b.at((0,0,2.94),(0,0,18)):
                        box((0,0,0),(.75,.68,.69),skin,metal,.08)
                        box((0,.34,0),(.58,.12,.39),skin,trim)
                    if t==2:
                        with b.at((.31,.1,1.86),(0,22,0)):box((0,0,0),(.46,.41,1.01),'brushed','4eccc4',.06)
def read(name,part='mesh'):
    data=open(os.path.join(GAME,'models',name+'.glb'),'rb').read()
    length=struct.unpack_from('<I',data,12)[0]
    info=json.loads(data[20:20+length])
    def attr(i):
        a=info['accessors'][i];v=info['bufferViews'][a['bufferView']]
        arr=np.frombuffer(data,{5125:'u4',5126:'f4',5121:'u1'}[a['componentType']],offset=28+length+v['byteOffset'],count=a['count']*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']]).reshape(a['count'],-1)
        return arr/255 if a.get('normalized') else arr
    ds=[]
    for node in info['nodes']:
        if node['name'].startswith('at_'):b.anchor[node['name'][3:]]=node['translation']
        if node['name'] in ([part,'det'] if part=='mesh' else [part]):
            for pr in info['meshes'][node['mesh']]['primitives']:
                inds=attr(pr['indices']).reshape(-1,3)
                ds.append({k:attr(pr['attributes'][a])[inds] for k,a in zip(('p','n','uv','u2','c'),('POSITION','NORMAL','TEXCOORD_0','TEXCOORD_1','COLOR_0'))})
    return ds
def readback():
    name='dp_'+names[t];part='far' if mode=='far' else 'mesh'
    ds=read(name,part)
    for a in read(name+'_spin',part):
        a['p']=a['p']+b.anchor['spin'];ds.append(a)
    show(ds)


def door():
    global b,far
    palette(0);b=B(598);far=False
    sand='ceb999';rock='827887';moss='93af54';copper='c47444'
    # The owl keeps its eyes shut. Arch blocks share radial joints.
    for s in sides:
        with b.at(k=(s,1,1)):
            block((2.26,.92,-.36),(.52,7.88,10.3),'castle',rock)
            # Faceted grassy bank. Carry the slope all the way to the ground.
            cross=[(4.03,-.26),(3.82,1.12),(3.5,3.54),(3.01,5.88),(2.26,7.3),(1.43,8.05),(0,8.38)]
            rr=[]
            for z,k in [(4.37,.96),(3.5,1),(1.73,.99),(-.12,1),(-2,.963),(-4,.94),(-5.64,.921),(-6.41,.81)]:
                rr.append([(x*(1+b.r.uniform(-.025,.015)),y*k+b.r.uniform(-.11,.11),z) for x,y in cross])
            for i,(a,g) in enumerate(zip(rr,rr[1:])):
                for u in range(6):
                    face([a[u],g[u],g[u+1],a[u+1]],b.r.choice(['6e923e','81ab54','97a648','678d4f']),'grass')
            for a,flip in [(rr[0],1),(rr[-1],-1)]:
                for i in range(6):
                    bottom=-.29 if flip<0 or i<4 else 7.06
                    face([a[i],a[i+1],(a[i+1][0],bottom,a[i+1][2]),(a[i][0],bottom,a[i][2])][::flip],moss,'grass')
            for i in range(16):
                z=b.r.uniform(-5.91,4.06)
                y=b.r.uniform(0,5.65)
                x=3.78-y*.134
                b.rock((x,y,z),(.44,.7,1.07),'mossrock' if i%4==0 else 'grass','beb98b' if i%4==0 else moss,1)
            for i in range(5):
                z=3-i*1.94
                b.colbox((3.07,2.12,z),(1.07,4.24,1.96))
            for i in range(5):
                box((2.87, .55+i*1.03,4.49),(1.78,1.04,1.05),'castle',sand,.119)
            for i in range(5):
                a=i*pi/10+.008;u=(i+1)*pi/10-.008
                at=lambda r,a,y:(r*cos(a),4.8+y*sin(a))
                with b.at((0,0,4.49)):
                    b.extr([at(2,a,2),at(3.71,a,3.62),at(3.71,u,3.62),at(2,u,2)],1.08,'castle',sand if i%2 else 'b2a189')
            # inner returns fade into the tunnel
            for i in range(6):
                a,u=i*pi/12,(i+1)*pi/12
                p,q=at(2,a,2),at(2,u,2)
                with b.at((0,0,-.67)):b.extr([p,(p[0],p[1]+.36),(q[0],q[1]+.36),q],9.7,'castle','635c64')
            # mossy banks and turf cap
            for z,y in [(3.52,5.46),(1.46,5.96),(-1,4.91),(-3.7,3.48)]:
                b.rock((2.81,y,z),(.67,1.24,1.94),'grass',moss,1)
            for i in range(7):
                z=3.21-i*1.25;x=b.r.uniform(.81,2.39)
                b.rock((x*.9,7.98-.12*i,z),(1.18,.87,1.71),'grass',moss if i%2 else '6b994f',1)
            # long raked brows, shut lids and mandibles
            with b.at((1.91,6.64,5.21),(0,0,22)):
                box((0,.27,0),(3.18,.73,1.34),'castle','ffe1a6',.15)
                box((.43,.68,.01),(2.21,.33,1),'castle','b89c7b',.07)
            with b.at((2.54,5.84,5.14),(0,0,21)):
                disc(0,0,0,.88,.58,deep,n=10)
                tube(arc(.71,.28,-.02,.35,7,pi,tau),.14,copper,n=6)
                box((0,.19,.31),(1.24,.21,.15),skin,trim,.044)
            tube([(2.21,5.32,5.13),(2.14,4.91,5.21),(1.96,4.12,5.04),(1.77,3.72,4.97)],[.33,.39,.21,.026],'ffe2aa','marble',7,cap=True)
            # extinguished cage
            with b.at((2.97,2.21,5.46)):
                box((0,.07,-.36),(.33,.44,1.26),skin,metal,.06)
                turn([(.51,-.45),(.28,-.13),(.63,.04),(.56,.23)],copper,n=8)
                turn([(.33,.18),(.46,.59),(.39,1.14),(.19,1.31)],'273849','brushed',8)
                turn([(.57,1.16),(.61,1.27),(.24,1.58),(.08,1.89)],copper,n=8)
                for k in range(6):
                    with b.at(r=(0,60*k,0)):rod((0,.13,.51),(0,1.26,.51),.061,trim,n=5)
            for k in range(5):
                leaves((b.r.uniform(2.63,3.38),b.r.uniform(.08,.37),5.19),.6)
            for k in range(3):
                leaves((b.r.uniform(.6,2.34),7.81,4.46),.53)
    block((0,1.81,-5.36),(4.1,9.68,.51),'paint','0c0a19')
    box((0,1.91,-4.97),(4,9.91,.24),'paint','080513')
    with b.at((0,0,5.41)):
        b.extr([(0,5.82),(-.71,7.04),(0,9),(.71,7.04)],.92,'castle','eacf9e')
        with b.at((0,7.36,.51),(0,0,45)):
            box((0,0,0),(.64,.64,.22),skin,copper,.055)
            box((0,0,.12),(.39,.39,.17),skin,deep,.035)
    for s in sides:
        for z in [-4.31,-2.03,.23,1.5,3.34]:
            leaves((3.58*s,.12,z),.71,3)
        for z in [-5.41,-3.61,.8]:
            b.rock((s*1.95,6.72,z),(.74,.72,1.11),'grass',moss,1)
    for k in range(12):
        box((0,-.41-.25*k,4.68-k*.62),(4.05,.32,.66),'flagstone',['dfcfad','b5a69b','988c8b','776c76','544e61','353247'][k//2],.034)
    # 22 degree collision ramp
    block((0,-3.19,-3.96),(4.1,.38,3.14),'flagstone','24213b')
    with b.at((0,-1.645,1.27),(-degrees(atan2(3,7.44)),0,0)):
        b.colbox((0,0,0),(4, .28,8.04))
    box((0,3.2,2.3),(4.3,8.4,.16),'paint','030208') # the ground is not cut open for the stair: it goes down into the dark
    b.mark('down',(0,-3,-3.84))
    with b.far():
        for s in sides:
            box((s*3,2.66,0),(2,5.32,10),'castle',sand)
            with b.at((s*1.98,6.17,0),(0,0,-s*28)):
                box((0,0,0),(4.36,2.81,10),'grass',moss)
            box((s*3,2.9,5.3),(.77,1.6,.67),skin,deep)
            with b.at((s*2,6.68,5),(0,0,s*21)):box((0,0,0),(3.54,.76,.67),'castle',sand)
        box((0,3,-4.95),(4.11,7,.33),'paint',deep)
        with b.at((0,0,5.4)):b.extr([(0,5.82),(-.71,7.04),(0,8.84),(.71,7.04)],.92,'castle',sand)
    # Keep the turf tips within the eight metre terrain socket.
    for d in b.k['s']:
        x=d['p'][:,:,0]
        x[:]=np.sign(x)*(np.abs(x)-np.maximum(0,np.abs(x)-3.68)*.623)
    save('door')


def audit():
    global b
    for filename in sorted(os.listdir(os.path.join(GAME,'models'))):
        if not filename.startswith('dp_') or not filename.endswith('.glb'):continue
        name=filename[:-4];b=B()
        mesh=read(name);lod=read(name,'far')
        v=np.concatenate([a['p'] for a in mesh]).reshape(-1,3)
        assert np.isfinite(v).all()
        print(name,len(v)//3,sum(len(a['p']) for a in lod),'bounds',v.min(0),v.max(0),'size',np.ptp(v,axis=0),flush=True)
        if 'boss' in b.anchor:
            print({k:p for k,p in b.anchor.items() if k.startswith(('spin','gate','boss','prize'))})
            pts=v.reshape(-1,3,3)
            ht=BVHTree.FromPolygons(v.tolist(),np.arange(len(v)).reshape(-1,3).tolist(),all_triangles=True)
            for key,(x,y,z) in b.anchor.items():
                if not key.startswith(('foe','boss','gate')):continue
                for a in np.linspace(0,tau,16,endpoint=False):
                    p=(x+.9*sin(a),3,z+.9*cos(a))
                    hit=ht.ray_cast(p,(0,-1,0),3.2)
                    assert hit[0] and abs(hit[0].y)<.069,(key,p,hit)
            print('visual clearance passed',name,flush=True)
def outside():
    global b
    b=B();palette(0);setup(600)
    ds=read('wo_deep')
    # Ground cut, only for the placement preview.
    for x,z,sx,sz in [(0,16,50,22),(-13.54,-10,22.92,30),(13.54,-10,22.92,30),(0,-15.5,4.16,19)]:
        box((x,-.16,z),(sx,.32,sz),'grass','799947')
    show(ds+b.k['s'])
    sheet([((7.7,4.2,21),(0,4.05,2),34),((0,2.1,7.22),(0,-2.22,-1),18),((0,1.82,17.42),(0,4.08,3),27),((-9,7,12),(0,4.31,.3),25)],2,'doorway')
if __name__=='__main__':
    if mode=='audit':audit()
    elif mode=='outside':outside()
    else:main()

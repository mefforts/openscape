# -*- coding: utf-8 -*-
"""Seven trades. Background Blender, optionally -- down north ... draft review four sheet, or -- read audit."""
import os,sys,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from math import *
import bpy, numpy as np
from mathutils import Vector
import homes as h, homes2 as H2, roomkit as R
from homes import (box,rod,lat,ball,slab,panel,gem,sun,star,line,band,face,art,up,
                   loop,ring,cut,disk,brass,honey,teal,red,oak,nut,ink,dark,sea,blue,
                   wine,iron,light,bone,rust,moss,lilac,P,F,G,M,S,wood,clay,copper,
                   aqua,iris,saff,ice,beam,patch,flat,arc,pairs,tube,hoop,marker,place,
                   item,puff,mus,args,B,pics,root)
from kit import hexc, L
plans={
'down':(5.75,4.95,4.35,6.1,'gable','156d60','932b42'),
'north':(5.95,5,4.6,6.35,'gable','1f5265','cf4831'),
'sand':(5.65,4.98,4.65,6.35,'dome','157485','78273c'),
'steppe':(4.99,4.99,3.7,5.74,'tent','155081','be293a'),
'lamp':(5.95,5,5.48,6.6,'hip','125357','902c3e'),
'glow':(5.55,4.86,4.25,6.12,'dome','36265b','195978'),
'kiln':(5.89,5,4.81,6.1,'hip','792238','1b4f59')}
ways=list(plans)
H2.plans.update({w+'_s':v[:5] for w,v in plans.items()})
h.homes=[w+'_s' for w in ways]
def init(w):
    global b,way,X,D,H,T,field,accent,frame,trim,edge,j,key
    way=w;j=ways.index(w);key=w+'_s'
    X,D,H,T,_,field,accent=plans[w]
    h.init(key);b=H2.b=h.b;b.proxy=[]
    frame,trim,edge=h.frame,h.trim,h.edge
    H2.key=key;H2.way=w;H2.j=j
    H2.X,H2.D,H2.H,H2.T,H2.form=plans[w][:5]
    H2.wall,H2.wl,H2.frame,H2.trim,H2.field,H2.edge,H2.floor=h.pal[w]
    h.field=H2.field=field
    if w=='glow':h.wall=H2.wall='5e5285'
    if w=='north':h.wall=H2.wall='63404a'
    if w=='lamp':H2.floor='26475a'
    if w=='kiln':H2.floor='564855'
def count():
    return sum(len(d['p']) for k in (b.k,b.detv) for d in k.get('s',[]))
def shell(windows):
    H2.shell(windows)
    # Subdivide large panels for baked shade before the stock goes in.
    b.refine({'s':[d for d in b.k['s'] if len(d['p'])<12 and sorted(np.ptp(d['p'],axis=(0,1)))[-2]>1.6]},2.36)
    print(way,'shell',count(),flush=True)
def win(x=0,y=2.66,w=2.36,d=2.58,n=4,lit=True):return (x,y,w,d,n,lit)
def pole(p,q,r,c=brass,l=M,n=6,e=0):
    b.cyl(p,q,r,layer=l,tint=c,n=n,cap=False,emit=e)
def bulb(x,y,z,r,c=light,e=1,n=8):
    lat(x,y,z,[(r*a,r*v) for a,v in [(.27,-1),(.88,-.55),(1,.15),(.72,.74),(.21,1)]],c,n,P,e,True)
def pendant(x,y,z,k=1,c=None,mark=True):
    with place(x,z,y=y):
        pole((0,0,0),(0,T-y,0),.021,frame)
        with b.at(k=k):
            lat(0,0,0,[(.09,-.22),(.18,-.08),(.176,.13),(.077,.22)],c or ('ff9dcd' if way=='glow' else 'ffce74'),8,P,1)
            if way=='glow':
                lat(0,0,0,[(.33,.027),(.284,.157),(.138,.265),(.048,.294)],iris,9,P,.48)
            elif way=='lamp':
                lat(0,0,0,[(.193,-.16),(.253,-.06),(.25,.231),(.139,.306)],'ff7d34',8,F,.835)
                for v in (-.091,.09,.193):disk(0,v,0,.255,.022,wine)
            else:lat(0,0,0,[(.293,.02),(.29,.076),(.15,.21),(.09,.29),(.084,.36)],field,8,M)
            for y0,r in [(.027,.299),(.251,.124),(-.211,.094)]:disk(0,y0,0,r,.034,brass)
            for a in range(0,360,90):
                with place(0,0,a):gem(0,.119,.247,.066,.087,light)
        if mark:b.mark('warm',(0,-.37*k,0))
def emblem(x,y,z,r,c=light):
    with b.at((x,y,z),k=r):
        if way=='down':
            art([(-.59,-.2),(-.45,.54),(.45,.54),(.59,-.2)],0,c)
            band(0,-.26,0,1.78,.18,c);band(0,.023,.01,1.1,.126,accent)
        if way=='north':
            for s in S:
                u=.335*s
                art([(u-.639,-.47),(u,.535+.21*s),(u+.639,-.47)],.006*s,c)
                gem(u,-.288,.016,.505,.69,field)
        if way=='lamp':
            loop(0,0,0,.727,.051,c,24);star(0,0,.01,.99,c)
        if way=='sand':
            art([(-.472,-.38),(0,-.794),(.472,-.38),(.072,.569),(-.072,.569)],0,c);band(0,.585,0,.365,.191,c)
            gem(0,-.2,.01,.51,.723,field)
        if way=='steppe':
            for s in S:art([(0,-.93),(s*.72,.276),(0,.93)],0,c if s==1 else saff)
            gem(0,.22,.01,.677,.739,accent)
        if way=='glow':
            for s in S:
                art([(0,0),(.79*s,.72),(.93*s,.221),(.39*s,-.31)],0,c)
                gem(s*.334,-.389,0,.526,.792,c);sun(s*.546,.23,.01,.14,field)
        if way=='kiln':
            art([(-.654,.658),(.654,.658),(.56,-.185),(0,-.86),(-.56,-.185)],0,c)
            gem(0,.056,.013,.735,1,accent)
def trade(x,z,a,w=3.16,host=0):
    with place(x,z,a):
        marker(host,-1.157,0)
        b.colbox((0,.52,0),(w,1.04,.91))
        slab(0,.51,0,w-.13,.934,.826,frame,.136)
        for y,d,t,c in [(.1,.183,.9,trim),(.204,.062,.925,brass),(.906,.064,.89,brass),(.995,.13,.973,frame),(1.067,.04,.956,honey)]:
            slab(0,y,0,w,d,t,c,.114,M if c==brass else P)
        for i in range(-1,2):
            u=(w-.39)/3
            panel(u*i,.554,.421,u-.059,.612,.055,trim,.09)
            panel(u*i,.554,.452,u-.117,.542,.029,field,.086)
            if i:
                for m in S:gem(u*i+m*u*.196,.55,.469,u*.237,.353,edge)
            else:emblem(0,.55,.477,.318)
        # Trade-specific fronts
        dress(w)
        # Mechanical till with pearl keys, a scalloped crest and a crank
        with place(-w*.298,0,-7,1.088):
            for y,wd,d,c in [(.056,.614,.495,brass),(.143,.548,.464,iron),(.194,.604,.48,brass)]:
                slab(0,y,0,wd,.092,d,c,.045,M)
            panel(0,.342,-.096,.529,.368,.224,field,.068,M)
            rod((-.247,.481,-.098),(.247,.481,-.098),.119,copper,n=10)
            panel(0,.536,-.074,.402,.184,.118,brass,.044,M)
            flat(-.162,.162,.491,.582,-.013,ink)
            for i in range(4):gem((i-1.5)*.072,.536,-.01,.046,.066,light)
            with b.at((0,.274,.125),(26,0,0)):
                box(0,0,0,.51,.061,.232,iron,.018,M)
                with b.detail():
                    for i in range(5):
                        for y in S:disk((i-2)*.093,.03,y*.053,.033,.028,bone if y==1 else saff,6,P)
            rod((.26,.37,-.11),(.361,.37,-.11),.038)
            beam((.352,.37,-.11),(.352,.283,.055),.033,brass,M)
            rod((.336,.283,.055),(.455,.283,.055),.037,nut)
            box(0,.126,.265,.212,.042,.06,dark)
        # A cup, a biscuit plate, ink and the open ledger
        with place(w*.28,-.08,-13,1.089):
            slab(0,.024,0,.581,.046,.382,accent,.037,'leather')
            for s in S:
                box(.134*s,.058,0,.255,.032,.349,bone)
                with up(.134*s,.076,0):
                    for i in range(4):band(0,.071-i*.045,0,.172-i*.017,.009,nut)
            R.mug(-.421,0,-.076,11)
            disk(.053,0,.312,.119,.023,teal)
            for i in range(2):disk(.043+i*.035,.019+i*.032,.067+.247,.077,.034,honey,7,P)
def guest(x,z,a):
    with place(x,z,a):
        b.mark('guest',(0,0,0));b.mark('guestface',(0,0,1))
def stands(*points):
    for i,(x,z) in enumerate(points):
        with place(x,z):
            height=1.09+.069*i
            b.colbox((0,height/2,0),(.995,height,.995))
            n=[12,8,10,8,12,10,8][j]
            lat(0,0,0,[(.53,0),(.55,.09),(.427,.18),(.305,.29),(.283,height-.31),(.463,height-.165),(.5,height-.11)],field,n,M if way=='kiln' else P)
            for y,r in [(.1,.509),(.26,.354),(height-.292,.33),(height-.154,.49)]:
                disk(0,y,0,r,.041,brass,n)
            for a in range(0,360,60):
                with place(0,0,a):gem(0,height*.485,.304 if way in ('down','north') else .294,.176,.314,edge)
            if way=='kiln':shield(0,height-.124,0,.596,accent,True)
            elif way in ('sand','glow','lamp'):
                lat(0,height,0,[(.492,-.157),(.625,-.102),(.624,-.046),(.595,0)],accent,n,M)
                b.lathe([(.629,-.109),(.629,-.075)],P,edge,n,(0,height,0),False,cap=False,emit=.472)
            else:
                slab(0,height-.079,0,1.08,.096,1.08,frame,.143)
                slab(0,height-.027,0,1.033,.054,1.033,accent,.126,F)
                with up(0,height+.001,0):
                    for a in range(0,360,90):
                        with b.at(r=(0,0,a)):band(0,.466,0,.708,.021,edge)
            b.mark('ware'+str(i+1),(0,height,0))
            pendant(0,2.97+.143*(i%2),0,1.18)
def prize(x,z,a):
    # Small collectible on its own illuminated wall bracket
    with place(x,z,a):
        slab(0,1.182,.326,1.03,.13,.575,trim,.106)
        panel(0,1.426,.15,.87,1.094,.109,frame,.183)
        panel(0,1.475,.217,.741,.878,.039,field,.18)
        for s in S:beam((s*.326,.816,.153),(s*.326,1.147,.506),.092,brass,M)
        disk(0,1.245,.441,.176,.066,brass)
        b.mark('find',(0,1.322,.441))
        with place(0,.441,y=1.469):
            rod((0,-.163,0),(0,.118,0),.036,brass)
            rod((0,0,-.033),(0,0,.033),.142,accent,n=10)
            loop(0,0,.035,.139,.016,brass)
            emblem(0,0,.038,.122)
            star(0,.245,-.197,.117,edge)
        b.colbox((0,.629,.319),(1.02,1.257,.564))
def rack(x,z,a,w,ys,depth=.674,back=None):
    with place(x,z,a):
        top=ys[-1]+.099
        box(0,top/2,0,w,top,.117,back or frame)
        for i,y in enumerate(ys):
            slab(0,y-.061,depth*.48,w+.119,.122,depth,trim if i==0 else frame,.053)
            band(0,y-.041,depth*.98+.002,w-.05,.028,brass)
        for s in S:
            box(s*(w-.098)/2,top*.5,depth*.48,.112,top,depth,frame,.022)
            for y in (.246,top-.201):box(s*(w-.098)/2,y,depth*.48,.177,.125,depth+.05,trim)
        b.colbox((0,top*.5,.48*depth),(w,top,depth))
def frieze(x,z,a,w,y,c=None):
    with place(x,z,a,y):
        box(0,0,.145,w,.448,.121,c or field)
        for s in S:box(0,s*.222,.16,w,.042,.137,trim)
        N=round(w/.36)
        for i in range(N):
            u=w*((i+.5)/N-.5)
            gem(u,0,.208,.315,.331,edge if i%2 else accent)
            gem(u,0,.211,.172,.17,trim if i%2 else edge)
def badge():
    with place(0,D-.12,180,3.294):
        rod((0,0,-.07),(0,0,.106),.568,frame,n=16)
        rod((0,0,.096),(0,0,.167),.504,field,n=16)
        loop(0,0,.172,.491,.037,brass,16)
        emblem(0,0,.177,.426)
        for s in S:
            for i in range(3):gem(s*(.703+.195*i),0,.101,.185,.487-.115*i,trim)


def proxy(x,y,z,w,h,d,c,e=0):
    with b.far():
        box(x,y,z,w,h,d,c,e=e)
        b.proxy.append(b.farv['s'].pop())
def save(name,post=False):
    # For distant previews keep the shell and major masses, omit fine fittings.
    if not post:
        b.farv={'s':[dict((k,v.copy()) for k,v in d.items()) for d in b.k['s']
                    if np.linalg.norm(np.ptp(d['p'],axis=(0,1)))>1.18 or
                    (d['u2'][0,0,1]>0 and len(d['p'])<30)]}
        for d in b.proxy:
            b.farv['s'].append(d)
    for mesh in (b.k,b.detv,b.farv):
        for d in mesh.get('s',[]):
            p=d['p'];area=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            rev=(area*d['n'].mean(1)).sum(1)<0
            vtx=np.round(p.astype('f4'),4)
            ok=np.linalg.norm(np.cross(vtx[:,1]-vtx[:,0],vtx[:,2]-vtx[:,0]),axis=1)>1e-8
            for k,v in d.items():
                if rev.any():v=v.copy();v[rev]=v[rev,::-1]
                d[k]=v[ok]
            assert (d['u2'][...,0]>0).all()
            c=d['c'][...,:3];c*=np.minimum(1,.748/np.maximum(c.max(2,keepdims=True),.001))
        if 's' in mesh:mesh['s']=[d for d in mesh['s'] if len(d['p'])]
    print('NEAR',name,count(),'FAR',sum(len(d['p']) for d in b.farv['s']),flush=True)
    if 'count' not in args:b.save(name,0 if 'draft' in args else (.44 if post or name.endswith('spin') else 1.16),12,ground=False)

eyes=[(-1.783,-3.857),(4.904,-3.506),(-4.1,-3.01),(-2.05,-2.683),(4.625,-3.479),(1.978,-3.23),(-1.439,-3.826)]
def proof(w):
    post=w=='post'
    if not post:init(w)
    sc=bpy.context.scene
    for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
    sc.render.engine='CYCLES';sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
    sc.render.resolution_percentage=100
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.world.use_nodes=False;sc.world.color=(0,0,0)
    def add(n,d):
        o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);return o
    cv=lambda p:Vector((p[0],-p[2],p[1]))
    cam=bpy.data.cameras.new('eye');sc.camera=co=add('cam',cam)
    def model(k,pos=(0,0,0)):
        parts,marks=read_asset('shop_post' if k=='post' else 'in_'+k)
        for name,ix,d in parts:
            if name not in (['far'] if 'far' in args else ['mesh','det']):continue
            me=bpy.data.meshes.new(name)
            p=d['POSITION'][:,[0,2,1]];p[:,1]*=-1
            me.from_pydata(p.tolist(),[],ix.tolist());me.update()
            ob=add(name,me);ob.location=cv(pos)
            n=d['NORMAL'][:,[0,2,1]];n[:,1]*=-1
            if not k.endswith('spin'):
                me.shade_smooth();me.normals_split_custom_set_from_vertices(n.tolist())
            c=d['COLOR_0'].astype('f')/255
            l,e=d['TEXCOORD_1'].T
            c[:,:3]*=.28+.72*c[:,3:]
            c[:,3]=np.clip(e/3,0,1)
            if night:c[e==.5]*=.083
            ca=me.color_attributes.new(name='tint',type='FLOAT_COLOR',domain='POINT')
            ca.data.foreach_set('color',c.ravel())
            for metal in (0,1):
                m=bpy.data.materials.new('finish');m.use_nodes=True;nt=m.node_tree
                bs=nt.nodes['Principled BSDF'];bs.inputs['Roughness'].default_value=.55-.23*metal;bs.inputs['Metallic'].default_value=.56*metal
                col=nt.nodes.new('ShaderNodeVertexColor');col.layer_name='tint'
                for target in ['Base Color','Emission Color']:nt.links.new(col.outputs[0],bs.inputs[target])
                mult=nt.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=12
                nt.links.new(col.outputs[1],mult.inputs[0]);nt.links.new(mult.outputs[0],bs.inputs['Emission Strength'])
                if (l==L['glassdark']).all():bs.inputs['Alpha'].default_value=.112
                me.materials.append(m)
            me.polygons.foreach_set('material_index',np.isin(l[ix[:,0]],[L[G],L[M]]).astype('i'))
        return marks
    def lightat(p,color,power,r):
        d=bpy.data.lights.new('lamp','POINT');d.energy=power;d.color=color;d.shadow_soft_size=r
        add('lamp',d).location=cv(p)
    for night in ([False,True] if 'four' in args or 'both' in args else ['night' in args]):
        for ob in list(sc.objects):
            if ob!=co:bpy.data.objects.remove(ob,do_unlink=True)
        marks=model('post' if post else key)
        if 'spin' in marks:model('lamp_s_spin',marks['spin'])
        for n,p in marks.items():
            if n.startswith('warm'):lightat(p,(1,.34,.46) if w=='glow' else (1,.506,.246),98 if post else 255,.31)
            if n.startswith('cool') and (not night or w=='glow'):lightat(p,(.265,.619,1) if w=='glow' else (.47,.749,1),510,.7)
        if post:
            sc.world.color=(.029,.041,.094) if night else (.51,.66,.88)
            bpy.ops.mesh.primitive_plane_add(size=200)
            lightat((-3,6,3),(1,.83,.64),116 if night else 1510,1.4)
        for rev in ([False,True] if 'four' in args else ['reverse' in args]):
            width=next((int(t[2:]) for t in args if t.startswith('w=')),512)
            if night or rev:width=min(576,width)
            sc.render.resolution_x=width;sc.render.resolution_y=int(width*(1.28 if post else .667))
            sc.cycles.samples=(3 if 'draft' in args else (5 if night or rev else 9))
            cam.angle=radians(70)
            if post:
                eye=(6 if not rev else -5,2.91,3.5 if not rev else -3);target=(0,2.31,.55);cam.lens=47 if not rev else 40
            elif rev:
                a,d=eyes[j];eye=(a,1.7,d);target=(1.163 if w=='steppe' else 0,1.834 if w=='steppe' else 1.93,D-1.49)
            else:eye=(0,1.7,D-1.6);target=(0,[2.315,2.29,2.445,2.71,2.249,2.364,2.419][j],-2.69)
            co.location=cv(eye);co.rotation_euler=(cv(target)-co.location).to_track_quat('-Z','Y').to_euler()
            path=w+('_reverse' if rev else '_door')+('_night' if night else '')+('_far' if 'far' in args else '')+'.png'
            sc.render.filepath=os.path.join(pics,path);bpy.ops.render.render(write_still=True)
def sheet(keys,modes,fn='proof',size=382):
    from PIL import Image,ImageDraw,ImageFont
    height=int(size*.667)
    out=Image.new('RGB',((size+4)*len(modes),(height+4)*len(keys)),'#151623')
    for i,k in enumerate(keys):
        for a,m in enumerate(modes):
            im=Image.open(os.path.join(pics,k+'_'+m+'.png'))
            out.paste(im.resize((size,height)),(a*(size+4),i*(height+4)))
    out.save(os.path.join(pics,fn+'.jpg'),quality=93)
def main():
    subset=[w for w in ways+['post'] if w in args] or ways+['post']
    for w in subset:
        if not any(a in args for a in ('read','audit')):
            if w=='post':post()
            else:
                init(w);globals()[w]();badge();save('in_'+key)
                if w=='lamp':init(w);globe();save('in_lamp_s_spin')
        if 'review' in args:proof(w)
    if 'sheet' in args:sheet(subset,['door','reverse','door_night','reverse_night'] if 'four' in args else ['door'])
    if 'audit' in args:audit(subset)
    if 'contact' in args:contact()
    if 'plan' in args:plan_view()

# Millinery
def feather(x,y,z,k,c):
    with b.at((x,y,z),(0,0,-34),k):
        q=[(0,0),(.031,.286),(-.026,.62),(.094,.951)]
        for s in S:
            for i in range(3):
                u,v=q[i];m,n=q[i+1]
                art([(u,v),(u+s*(.16-.033*i),v+.17),(m,n)],0,c,'feather')
                line(u,v,m,n,.006,.022,light)
def hat(x,y,z,k,i,lit=False):
    colors=[field,wine,blue,rust,'53763d','c38749']
    c=colors[i%6];t=[saff,sea,red,blue,wine,teal][i%6]
    with place(x,z,y=y,k=k):
        if not lit:
            proxy(0,.306,0,.23,.536,.23,honey)
            proxy(0,.568,0,.482,.301,.481,c)
            lat(0,0,0,[(.165,0),(.076,.113),(.076,.219),(.151,.25),(.184,.482)],'d48b59',6)
            # Use one room-space bearing even on the return wall.
            yaw=degrees(atan2(b.M[0,2],b.M[2,2]))
            with place(0,0,54-yaw):
                rod((0,.35,.155),(0,.323,.235),.042,oak,.019,n=5,l=P)
                for s in S:sun(.072*s,.384,.174,.023,ink,6)
        with b.at((0,0 if lit else .443,0),(0,0,0 if lit else (-5+i%4*3))):
            n=24 if lit else 7
            wide=.383 if i%3!=1 else .304
            lat(0,0,0,[(wide-.029,-.031),(wide,.002),(wide,.029),(.214,.051)],c,n,F)
            b.lathe([(wide+.002,.002),(wide+.002,.02)],M,brass,n,cap=False,emit=.41 if lit else 0)
            shape=[[(.21,.033),(.201,.211),(.142,.303),(.086,.315)],[(.197,.031),(.212,.354),(.232,.387),(.207,.412)],[(.204,.04),(.185,.191),(.056,.392)]][i%3]
            lat(0,0,0,shape,c,n,F)
            lat(0,0,0,[(.217,.051),(.214,.116)],t,n,F)
            if lit or i%3==1:
                feather(.185,.066,.116, .498 if lit else .468,'df412e')
                ball(.149,.088,.17,.052,.056,.036,brass,5,M)
            if lit:
                lat(0,0,0,[(.133,-.038),(.373,-.031)],light,24,P,.659)
                bulb(0,-.065,0,.117,'ffd476',1,16)
                for a in range(0,360,15):
                    with place(0,0,a):
                        gem(0,.088,.216,.026,.042,bone)
                        pole((0,-.011,.354),(0,-.069,.354),.003,brass)
                        bulb(0,-.072,.354,.011,saff,.78,5)
def boxes(x,z,levels,k=1,y=0):
    with place(x,z,y=y,k=k):
        b.colbox((0,.221*levels,0),(.789,.442*levels,.79))
        for i in range(levels):
            r=.479-i*.019;c=[accent,teal,'cc7439',blue,moss][(i+levels)%5]
            with b.at((.151*sin(i*2)+.028*i,i*.436,0),(0,i*16,5*sin(i*2))):
                lat(0,0,0,[(r-.05,0),(r-.05,.343),(r,.344),(r,.438)],c,10,F)
                for v in (.029,.376):b.lathe([(r-.046 if v<.1 else r+.003,v),(r-.046 if v<.1 else r+.003,v+.03)],P,light,10,cap=False)
                with place(0,0,18):
                    gem(0,.213,r-.041,.246,.21,clay);gem(0,.213,r-.038,.125,.116,red)
def press():
    # Cast swan-neck press, cork former, steam and wood lever
    slab(0,.48,0,1.37,.96,1.28,frame,.114)
    slab(0,.986,0,1.51,.14,1.37,honey,.15)
    b.colbox((0,.908,0),(1.43,1.82,1.31))
    lat(0,1.044,0,[(.616,0),(.573,.14),(.401,.185),(.356,.279),(.268,.398)],iron,16,M)
    tube([(-.493,1.111,0),(-.542,1.874,0),(-.437,2.044,0),(0,2.044,0)],.105,teal,M,8)
    rod((0,1.52,0),(0,2.26,0),.072)
    rod((-.281,2.253,0),(.543,2.253,0),.042,iron)
    ball(.53,2.253,0,.112,.082,.079,red)
    lat(0,1.49,0,[(.539,0),(.539,.094),(.412,.111),(.225,.259),(.117,.278)],copper,14,M)
    for i in range(4):
        with place(.22+i*.104,.15,26*i):
            b.loft([((u,y,.206),r,r) for u,y,r in [(0,1.32,.034),(.096,1.578,.051),(.19,1.802,.03),(.106,1.968,.021),(.116,2.11+.115*i,.002)]],P,ice,5,emit=.453)
def down():
    shell({0:[win(0,2.24,2.61,2.375,8)],1:[win(.176,2.54,2.47,2.31)]})
    for s in S:
        with place(0,D*s,90+90*s):
            for i in range(11):
                x=(i-5)*.926
                v=5.797-abs(x)*.288
                if v>4.39:flat(x-.442,x+.442,4.36,v,.021,'e7b753','thatch')
            box(0,4.347,.089,10.83,.148,.147,frame)
    trade(-.181,-2.617,0,3.018);guest(1.14,-1.37,-148)
    stands((-2.62,-1.36),(2.68,-1.17),(2.68,1.61))
    prize(-X+.11,1.26,90)
    with b.at((-.15,3.116,-2.86),(8,-12,-7)):hat(0,0,0,4.06,0,True)
    pole((0,3.78,-2.93),(0,T,-2.93),.046,brass)
    b.mark('warm',(0,2.53,-2.49))
    for s in S:
        ys=[.39,1.31,2.23,3.15,4.07]
        x=s*3.603
        rack(x,-D+.19,0,3.459,ys,.805,accent)
        for i,y in enumerate(ys[:-1]):
            for m in range(4):hat(x+(m-1.5)*.793,y,-D+.59,.926,(m+i*2+s)%6)
    with place(-3.528,-3.166,14):press()
    for i,(x,z,n) in enumerate([(3.336,-3.342,7),(4.191,-3.108,5),(4.916,-2.401,8),(-4.797,-2.866,5),(-4.817,-1.731,8),(4.567,3.97,8),(-4.561,4.026,7)]):boxes(x,z,n)
    # One hat trying on a second
    with place(3.124,-3.302,0,3.026,k=.404):
        hat(1.28,0,0,1.2,1)
        hat(1.28,1.016,0,.69,4)
    # Sale rail over the door, a last row of Sunday hats
    with place(0,D-.22,180):
        for s in S:
            rack(2.68*s,0,0,2.409,[.336,1.392,2.46,3.53],.679,field)
            for i in range(3):
                for m in range(2):hat(2.68*s+(m-.5)*1.046,.336+i*1.063,.368,1.025,m+i)
    for s in S:
        with place(1.494*s,-D+.29):
            for i in range(4):
                lat(s*(i-.7)*.127,.43,0,[(.111,0),(.082,1.34),(.12,2.82),(.111,3.57)],accent if i%2 else red,6,F)
            box(.13*s,1.824,.094,.559,.115,.125,brass,.018,M)
    H2.rug(0,.19,2.065,accent,12,1.27)


# Summit goods
def goat():
    wool='f6dec1'
    for s in S:
        for t in S:
            x=s*.264;z=t*.476+s*.066
            b.loft([((x+u,y,z+v*t),r,r) for y,u,v,r in [(0,0,.09,.117),(.16,0,.086,.091),(.38,.018,-.04,.087),(.68,0,.063,.148),(.945,0,0,.205)]],'fur',wool,8)
            lat(x,0,z+.103*t,[(.137,0),(.129,.126),(.102,.18)],ink,7,M)
            disk(x,.154,z+.094*t,.114,.055,copper)
    ball(0,.963,0,.421,.461,.862,wool,11,'fur')
    b.loft([((0,y,z),r,r) for y,z,r in [(.831,.411,.328),(1.16,.537,.399),(1.598,.713,.239),(1.78,.782,.266)]],'fur',wool,10)
    rod((0,1.09,-.671),(0,1.38,-1.079),.158,wool,.053,l='fur')
    with place(0,.793,-29,1.716):
        ball(0,0,0,.298,.347,.312,wool,10,'fur')
        ball(0,-.133,.277,.212,.194,.254,clay)
        ball(0,-.138,.482,.125,.074,.071,ink)
        rod((0,-.249,.284),(0,-.618,.201),.128,bone,.014,l='fur')
        for s in S:
            b.loft([((s*x,y,z),r,r) for x,y,z,r in [(.153,.222,0,.111),(.227,.516,-.079,.097),(.287,.728,-.327,.072),(.281,.76,-.622,.052),(.25,.621,-.829,.008)]],M,'734432',9)
            rod((s*.18,.102,-.056),(s*.514,.21,-.144),.109,wood,.013,l='fur')
            # Snow goggles
            rod((s*.147,.068,.225),(s*.147,.068,.348),.154,copper,n=10)
            rod((s*.147,.068,.345),(s*.147,.068,.368),.123,'194764',n=10)
            line(s*.166,.143,s*.099,.058,.37,.027,ice)
        box(0,.051,0,.63,.091,.231,accent,.022,F)
    with b.at((0,1.41,.63),(19,0,0)):
        lat(0,0,0,[(.335,0),(.393,.094),(.327,.187)],accent,10,F)
        rod((0,.016,.319),(0,-.169,.382),.055,brass,.11)
        for i in range(2):beam((-.218,.069,.116),(-.412,-.376-i*.109,-.329+i*.196),.171,accent,F,.07)
    # Panniers, rolled groundsheet and coil
    for s in S:
        with place(.411*s,-.123,90*s,1.058):
            box(0,0,0,.733,.779,.338,field,.089,'leather')
            panel(0,.155,.169,.74,.321,.092,teal,.071)
            for t in S:
                box(.236*t,0,.226,.074,.703,.06,oak)
                box(.236*t,.031,.261,.095,.109,.038,brass,.009,M)
            emblem(0,-.084,.186,.171)
    rod((-.558,1.511,-.311),(.558,1.511,-.311),.204,rust,n=10,l=F)
    for s in S:rod((s*.322,1.511,-.311),(s*.411,1.511,-.311),.222,nut)
    with b.at((-.661,1.127,.104),(0,-90,-26)):
        rod((0,-.467,0),(0,.473,0),.034,honey)
        rod((0,-.499,0),(0,-.245,0),.046,iron)
        panel(0,.469,0,.491,.117,.092,'8394ae',.052,M)
        rod((.186,.47,0),(.382,.313,0),.059,iron,.01)
    with place(-.677,-.307,-90,1.065):
        for i in range(3):hoop(0,0,.052*i,.249,.034,saff,12,F)
def tent():
    b.colbox((0,.512,0),(2.81,1.024,2.632))
    slab(0,.095,0,2.954,.181,2.78,frame,.121)
    for s in S:
        q=[(s*1.51,.184,-1.336),(s*1.51,.184,1.34),(0,2.97,1.34),(0,2.97,-1.336)]
        for p in (q,q[::-1]):face(p,rust,F)
        for z in (-1.339,1.353):
            beam((s*1.51,.195,z),(0,2.97,z),.113,wood)
            if z>0:
                art([(0,2.97),(s*1.514,.184),(s*1.253,1.334)],z+.018,saff,F)
                rod((s*1.292,.184,z),(s*1.292,1.413,z),.127,rust,l=F)
                disk(s*1.292,.823,z,.139,.091,bone)
    art([(-1.49,.18),(1.49,.18),(0,2.961)],-1.335,'dd7b35',F)
    rod((0,2.97,-1.446),(0,2.97,1.589),.063,oak)
    slab(0,.321,0,1.459,.26,2.323,nut)
    puff(0,.526,0,1.558,.222,2.318,bone)
    puff(0,.685,.353,1.57,.249,1.691,field)
    puff(0,.789,-.799,1.217,.346,.598,ice,-7)
    for z in (.678,.782,1.031):box(0,.812,z,1.344,.024,.061,edge)
    pendant(0,2.046,.18,.856)
def sledge(x,z,a):
    with place(x,z,a):
        b.colbox((0,1.35,0),(1.19,2.7,.768))
        for s in S:
            tube([(s*.536,.035,.35),(s*.536,2.456,.35),(s*.536,2.72,.264),(s*.536,2.855,.039),(s*.536,2.793,-.187)],.069,rust,M,7)
            for y in (.46,1.266,2.17):beam((s*.534,y,.336),(s*.385,y,-.101),.092,brass)
        for m in range(5):box((m-2)*.203,1.34,-.083,.179,2.472,.082,honey,.024)
        for y in (.45,1.267,2.17):box(0,y,.025,1.046,.128,.128,field)
        for s in S:beam((0,.461,.126),(s*.481,1.246,.126),.048,light)
def shoe(x,y,z):
    with place(x,z,y=y):
        with b.at(k=(.47,1,1)):hoop(0,0,0,.694,.046,honey,12)
        beam((0,-.47,0),(0,-.94,.074),.067,oak)
        for u in range(-2,3):
            band(0,u*.183,.009,.621-.034*abs(u),.028,bone)
            line(u*.089,-.522,u*.089,.526,.01,.024,bone)
        panel(0,-.061,.046,.241,.333,.106,accent,.056)
        for v in S:box(0,v*.084-.072,.11,.252,.046,.033,brass)
def ropes(w,y,rows):
    colors=[red,rust,saff,moss,sea,'239ad2',iris,'db5280']
    for j0 in range(rows):
        for i in range(w):
            with place((i-(w-1)/2)*.626,.228,y=y+j0*1.224):
                c=colors[(i+j0*2)%len(colors)]
                proxy(0,0,0,.453,.726,.23,c)
                rod((0,.331,-.17),(0,.331,.224),.047)
                with b.at(k=(.661,1,1)):
                    for d in range(2):
                        hoop(0,0,.109*d,.357,.069,c,10,F)
                box(0,-.285,.056,.144,.283,.266,wood)
                gem(0,-.289,.196,.098,.127,red)
                beam((.155,-.218,.148),(.199,-.553,.098),.038,c,F)
def north():
    shell({0:[win(-.338,2.751,3.26,2.97,6)],3:[win(-.216,2.433,2.92,2.564)]})
    trade(2.999,-2.71,0,2.726);guest(1.441,-1.244,143)
    stands((-2.53,-.712),(2.65,-.71),(2.65,1.98))
    prize(-X+.128,1.75,90)
    with place(-3.348,-3.34,4):tent()
    with place(-.314,-3.249,54):
        lat(0,0,0,[(1.301,0),(1.288,.168),(1.142,.244)],field,12)
        for i in range(7):
            with place(0,0,360*i/7):
                b.rock((0,.446,.734),(.602,.411+.206*cos(i*2),.541),'cliff',iron,1)
                b.rock((0,.669+.16*cos(i*2),.741),(.52,.27,.467),'snow',ice,1)
        lat(0,0,0,[(.887,.193),(.953,.707),(.924,.879)],bone,10,'snow')
        b.colbox((0,.719,0),(1.902,1.438,1.945))
        for s in S:
            for t in S:
                x=s*.264*1.24;z=(t*.476+s*.066+.103*t)*1.24
                lat(x,.632,z,[(.301,0),(.244,.208),(.171,.26)],ice,7,'snow')
        with place(0,0,y=.879,k=1.24):goat()
    with place(3.906,-D+.158):ropes(5,.869,3)
    for s in S:
        with b.at((1.535+.23*s,2.756,-D+.264),(0,0,16*s)):shoe(0,0,.087*s)
    for s in S:
        with place(s*2.553,-D+.228):
            art([(-.524,4.467),(.524,4.467),(.524,3.343),(0,2.96),(-.524,3.343)],.123,field,F)
            emblem(0,3.608,.137,.547)
    with place(0,D-.23,180):
        
        for s in S:
            with place(2.84*s,0):
                ropes(4,1.046,2)
                frieze(0,0,0,2.634,3.536)
        for s in S:sledge(4.804*s,.32,0)
    with place(X-.26,.23,-90):
        for i in range(6):shoe((i-2.5)*.832,2.44,.177)
    for s in S:frieze(0,s*D,90+90*s,2*X,4.01)
    with place(-X+.64,2.844,90):sledge(0,0,0)
    with place(-X+.79,-1.923,90):sledge(0,0,0)
    for s in [-1]:
        with b.at((s*1.53-.28,2.343,-D+.486),(0,0,8*s)):
            for t in S:
                with place(t*.137,0):
                    box(0,-.097,0,.164,3.263,.117,honey,.047)
                    box(0,1.447,.018,.176,.323,.183,rust,.031)
                    box(0,-.192,.088,.142,.418,.174,iron,.033,M)
                    for y in (-1.292,.923):box(0,y,.06,.168,.146,.035,field)
    for z in (-1.74,1.64):
        box(0,4.337,z,X*2,.326,.283,frame,.043)
        for s in S:beam((s*X,3.024,z),(s*(X-1.42),4.297,z),.217,honey,v=.032)
    H2.rug(0,.412,1.96,accent,0,1.38)


# Sunset glass
sunset=['4635a1','8444dc','df3886','ff4737','ff8716','ffce44','ffe48c','67cad1']
def flask(x,y,z,k,i,c):
    with place(x,z,y=y,k=k):
        proxy(0,.181,0,.297,.362,.291,c,.312)
        pro=[[(.136,0),(.177,.193),(.147,.294),(.05,.373),(.061,.55)],
             [(.112,0),(.187,.109),(.194,.209),(.048,.337),(.043,.603)],
             [(.143,0),(.124,.34),(.064,.376),(.071,.51)],
             [(.157,0),(.179,.087),(.072,.372),(.054,.622)]][i%4]
        b.lathe(pro,P,c,7,tints=[hexc(c)*f for f in np.linspace(.33,1.15,len(pro))],emit=.312)
        r,t=pro[-1]
        b.lathe([(r+.017,t-.05),(r+.017,t+.005)],M,brass,7,cap=False)
        with b.detail():
            line(-.048,.089,-.061,.175,pro[1][0]+.002,.021,bone)
            gem(.014,.197,pro[1][0]+.001,.044,.063,light)
def bottles(n,rows):
    for i in range(rows):
        y=.26+.713*i
        w=n*.478
        z=max(0,i-5)*.479
        panel(0,y+.289,z-.228,w+.154,.768,.064,'301e44' if i<4 else '5b2343',.028)
        slab(0,y-.053,z,w+.21,.106,.544,frame,.063)
        box(0,y-.047,z+.268,w+.073,.042,.033,brass)
        for a in range(n):
            flask((a-(n-1)/2)*.478,y,z,1.087-.184*((i*13+a)%3),(a+i*3),sunset[i])
    b.colbox((0,1.873,0),(n*.478+.18,3.746,.556))
    for s in S:
        box(s*(n*.239+.046),2.184,0,.113,4.368,.477,field)
def fire(x,y,z,r):
    with place(x,z,y=y,k=r):
        for a in range(9):
            u=(a-4)*.171;t=.531+.49*cos(u*1.96)+.182*sin(a*4)
            b.loft([((u+m,v*t,.164*sin(a*3)),w,w) for m,v,w in [(0,0,.113),(.013,.28,.175),(-.098,.56,.098),(.061,1,.003)]],P,saff,6,tints=[hexc(c) for c in ('fa2b0f','ffae19','ffe777','ff691c')],emit=1.18)
def pipes(x,z):
    with place(x,z):
        lat(0,0,0,[(.381,0),(.316,.181),(.391,.783)],field,9)
        for y in (.072,.716):disk(0,y,0,.39,.058,copper,9)
        b.colbox((0,.92,0),(.713,1.84,.713))
        for i in range(8):
            with place(0,0,i*45):
                a=2.12+.219*(i%4)
                with b.at((0,.409,.154),(9+i%3,0,0)):
                    rod((0,0,0),(0,a,0),.032,iron)
                    disk(0,a-.643,0,.044,.391,oak,6)
                    bulb(0,a,0,.104,sunset[i],.49,6)
def swan(x,y,z,k,c,done):
    with place(x,z,47,y,k):
        lat(0,0,0,[(.214,0),(.269,.154),(.216,.284),(.114,.312)],c,9,P,.34,True)
        b.loft([((0,v,d),r,r) for v,d,r in [(.111,0,.16),(.25,.194,.103),(.48,.239,.067),(.661,.164,.058),(.762,.22,.072),(.751,.313,.086)]],P,c,8,emit=.46)
        if done:
            rod((0,.745,.356),(0,.702,.592),.06,saff,.012)
            for s in S:
                rod((s*.167,.159,0),(s*.193,.471,-.347),.116,aqua,.009)
                ball(s*.067,.779,.316,.027,.027,.027,ink,5)
        else:rod((0,.166,-.114),(0,.179,-1.01),.027,iron)
def sand():
    shell({1:[win(.22,2.488,2.29,2.455,8)],3:[win(-.195,2.478,2.41,2.524,8)]})
    with place(-1.643,-D+.512):bottles(15,8)
    trade(-1.031,-2.236,0,3.518)
    guest(-.756,-1.012,171)
    stands((-3.12,-.977),(2.596,-.686),(-2.663,1.69))
    prize(X-.083,1.911,-90)
    with place(3.318,-3.527,-19):
        b.colbox((0,1.552,0),(2.41,3.104,2.24))
        lat(0,0,0,[(1.389,0),(1.397,.266),(1.204,.373),(1.253,1.688),(1.164,2.161),(.835,2.763),(.436,2.952),(.381,5.39)],clay,16,'plaster')
        for y,r in [(.278,1.306),(2.208,1.15),(2.669,.948),(2.99,.501),(3.38,.46),(4.331,.456)]:
            disk(0,y,0,r,.133,teal,16,'tile');disk(0,y+.098,0,r+.016,.048,brass,16)
        rod((0,1.31,.882),(0,1.31,1.279),.896,frame,n=18,l=P)
        for i in range(18):
            with b.at((0,1.31,1.285),(0,0,20*i)):
                box(0,.786,0,.242,.26,.29,honey if i%2 else clay,.031,'tile')
                gem(0,.786,.147,.167,.193,field)
        for i,c in enumerate(['c62621','ff5612','ffc133']):
            art([(x,y+1.321) for x,y in arc(.682-i*.105,20)],1.282+i*.005,c,P,1.1)
        slab(0,.793,1.301,1.82,.192,.886,frame,.11)
        fire(0,.861,1.434,.78)
        b.mark('warm',(0,1.339,1.939));b.mark('hearth',(0,0,1.897))
    pipes(1.376,-3.392);pipes(-4.589,-3.219)
    for i in range(2):swan(-1.449+i*.587,1.088,-2.123,.899,aqua if i else 'ff6e49',i)
    for s in S:
        with place(3.276*s,D-.476,180):
            bottles(7,5)
            frieze(0,0,0,3.612,3.886)
    with up(0,.015,.29):
        for i in range(16):
            with b.at(r=(0,0,i*22.5)):
                art([(-.306,1.427),(0,2.314),(.306,1.427),(0,.352)],0,field if i%2 else accent,'tile')
                gem(0,1.418,.003,.342,1.049,trim)
        for r in (2.369,2.494,.481):loop(0,0,.004,r,.051,field,48)
        star(0,0,.007,.401,brass)


# Wind shop
def kite(x,y,z,tilt,yaw,roll,k,i):
    c=[red,'147d91','e25124',iris,'204888',teal][i%6]
    d=[saff,saff,teal,sea,rust,red][i%6]
    pole((x,y,z),(x,T,z),.009,frame)
    with b.at((x,y,z),(tilt,yaw,roll),k):
        bird=i%3==0
        a=1.447 if bird else .822
        for s in S:
            with b.at(k=(s,1,1)):
                q=[(0,.941),(a,.61),(.969,-.273),(.464,-.091),(0,-.998)] if bird else [(0,.972),(a,.218),(0,-1.015)]
                center=(.379,.223)
                for u,v in pairs(q):
                    for points in ([center,u,v],[center,v,u]):face([(*p,0) for p in points],c,F)
                    line(*u,*v,.008,.059,light)
                if bird:
                    for t in range(5):
                        u=.523+.153*t
                        art([(u,.521),(u+.116,.523),(u-.029,-.187+.046*abs(t-3))],.012,d if t%2 else bone,F)
                    art([(0,-.133),(.377,-.086),(.19,-.716),(0,-1.186)],.014,d)
                    gem(.21,-.291,.015,.119,.366,bone)
                else:
                    art([(0,-.92),(.735,.216),(0,-.024)],.014,d,F)
                    for m in range(3):
                        u=.1+.139*m
                        line(u,-.568+u*1.41,u+.094,-.439+u*1.41,.028,.073,bone)
                for m,(r,col) in enumerate([(.254,ink),(.204,saff),(.159,bone),(.119,ink),(.039,ice)]):sun(.254+.036*(m==4),.239+.043*(m==4),.017+m*.004,r,col,10)
                if not bird:line(.041,.595,.18,.643,.012,.049,light)
        gem(0,.034,.041,.278,.373,saff)
        beam((0,-1,-.02),(0,.971,-.02),.031,wood)
        beam((-a,.61 if bird else .218,-.02),(a,.61 if bird else .218,-.02),.029,wood)
        for s in (S if bird else [1]):
            with b.at((0,-1,0),(-tilt*.78,0,0)):
                prev=(0,0,0)
                for m in range(1,1 if y>4 else 6 if bird else 8):
                    u=s*(.132*sin(m*1.176)+m*.064)
                    v=-m*.196
                    cur=(u,v,.058*sin(m*2))
                    beam(prev,cur,.036,light,F);prev=cur
                    if m%2:
                        for t in S:
                            p=[cur,(u+.151*t,v-.097,cur[2]),(u+.154*t,v+.072,cur[2])]
                            for poly in (p,p[::-1]):face(poly,d if m%4==1 else c,F)
def dog():
    c='d78a45'
    ball(0,.471,-.106,.301,.44,.369,c,9,'fur')
    ball(0,.49,.135,.243,.329,.186,bone,8,'fur')
    for s in S:
        rod((s*.172,.089,.221),(s*.133,.564,.171),.073,c,.101,l='fur')
        ball(s*.179,.076,.283,.103,.084,.164,bone)
        ball(s*.266,.181,-.169,.173,.187,.266,c)
    with b.at((0,.941,.11),(-12,0,9)):
        ball(0,0,0,.32,.297,.264,c,10,'fur')
        for s in S:
            ball(.115*s,-.059,.229,.123,.101,.142,bone)
            ball(.123*s,.047,.244,.041,.049,.03,ink)
            sun(.123*s-.012,.064,.274,.012,ice)
            rod((.181*s,.064,0),(.291*s,.459,-.087),.15,c,.021,l='fur')
            art([(.177*s,.194),(.288*s,.396),(.301*s,.131)],.066,nut)
        ball(0,-.042,.361,.087,.062,.058,ink)
        ball(0,-.158,.282,.059,.094,.031,'e76568')
    disk(0,.668,.064,.247,.091,red)
    hoop(0,.692,.311,.054,.014,brass,8)
    tube([(0,.691,.31),(-.297,.36,.401),(-.426,.056,.391),(-.58,.029,.64),(-.949,.029,.729),(-1.284,.029,.623),(-1.445,.029,.688)],.023,rust,F)
    hoop(-1.449,.079,.694,.074,.013,brass,8)
    tube([(-.232,.196,-.224),(-.517,.29,-.362),(-.566,.511,-.443),(-.391,.59,-.433),(-.309,.494,-.435)],.096,bone,'fur',7)
    b.colbox((0,.426,0),(.659,.852,.74))
def reels(x,z,a):
    with place(x,z,a):
        rack(0,0,0,2.164,[.347,.985,1.623,2.261,2.899],.416,accent)
        for i in range(4):
            for m in range(4):
                with place((m-1.5)*.48,.224,y=.347+.638*i):
                    c=[teal,saff,red,iris,sea,rust][(m+3*i)%6]
                    proxy(0,.255,0,.371,.511,.371,c)
                    lat(0,0,0,[(.212,0),(.212,.057),(.135,.082),(.135,.413),(.208,.441),(.208,.504)],wood,7)
                    disk(0,.081,0,.181,.321,c,8,F)
                    disk(0,.497,0,.064,.079,frame,6)
def steppe():
    shell({2:[win(0,2.061,1.878,2.125,8)],10:[win(0,2.061,1.878,2.125,8)]})
    for m in range(12):
        with place(0,0,-m*30):
            frieze(0,-D,0,2.674,3.188)
            if m in (2,6,10):continue
            for s in S:
                for i in range(5):
                    x=-1.224+.492*i
                    beam((x,.427,-D+.067),(x+s*.766,1.684,-D+.067),.049,trim)
    trade(-.132,-2.555,0,2.926)
    guest(.88,-1.01,-145)
    stands((-2.523,-1.177),(2.572,-1.214),(-2.55,1.447))
    with place(0,0,90):prize(0,-D+.166,0)
    with place(0,-D+.193):
        panel(0,1.746,0,2.443,2.524,.063,field,.163,F)
        for s in S:
            art([(s*1.183,.586),(-.213*s,.586),(s*.611,2.288)],.038,teal,F)
            art([(s*.311,1.677),(s*.869,1.677),(s*.611,2.288)],.042,bone,F)
            for i in range(4):star(s*(.128+i*.289),2.524+.22*sin(i*3+s),.061,.091,light)
        sun(0,1.734,.05,.368,saff,16)
    for m in (1,5,7,11):
        with place(0,0,m*30):reels(0,-D+.229,0)
    with place(3.167,1.483,-112,k=1.137):dog()
    H2.rug(0,.151,2.258,'de5924',9,1.149)
    # Each sail has a rigid bridle, a patterned face and loose ribbon tails
    kite(.081,3.474,-3.798,6,-7,-8,1.161,0)
    for s in S:
        kite(2.442*s,3.744,-2.363,17,-18*s,16*s,.792,2+s)
        kite(3.244*s,3.531,-.512,35,-56*s,17*s,.758,5+s)
        kite(1.606*s,4.219,.392,51,-19*s,28*s,.873,3+s)
        kite(2.28*s,3.564,2.397,31,151*s,-11*s,.874,2+s)
        kite(.848*s,4.238,2.086,52,168*s,7*s,.682,5+s)
    kite(.15,4.705,-.694,64,0,6,.971,3)
    pendant(-.032,2.652,-4.14,.752)


# Geography of an imaginary sea
isles=[(-.454,.386,.567,.38),(.612,-.362,.431,.571),(.781,.581,.176,.146),(-1.414,-.415,.547,.437),
 (1.623,.352,.462,.594),(2.507,-.392,.443,.362),(-2.562,.24,.632,.521),(-.439,-.616,.211,.18)]
def coast(i,n):
    q=[]
    for a in np.arange(n)*tau/n:
        r=.87+.16*cos(a*3+i*2)+.147*sin(7*a-i)+.063*sin(11*a)
        q.append((r*cos(a),r*sin(a)))
    return q
def globe():
    # Spherical relief, all longitudes meet on the back meridian
    def pt(u,v,r):return (r*sin(u)*cos(v),r*sin(v),r*cos(u)*cos(v))
    lat(0,0,0,[(max(.012,2*cos(a)),2*sin(a)) for a in np.linspace(-pi/2,pi/2,21)],'16798c',36,P,.095,True)
    for v in np.linspace(-pi/3,pi/3,5):
        b.lathe([(2.009*cos(a),2.009*sin(a)) for a in [v-.006,v+.006]],M,light,36,cap=False)
    for a in range(0,360,30):
        with place(0,0,a):
            for u in np.arange(-9,9)*pi/18:patch([pt(t,v,2.009) for t,v in [(-.005,u),(.005,u),(.005,u+pi/18),(-.005,u+pi/18)]],light,M,toward=pt(0,u,1))
    for i,(u,v,w,d) in enumerate(isles):
        q=coast(i,24)
        def p(a,f,r):return pt(u+a[0]*w*f,v+a[1]*d*f,r)
        for a,t in pairs(q):
            for f,g,r,s,c in [(1.04,.948,2.027,2.039,'ffce73'),(.948,.553,2.039,2.079,'dc9241'),(.553,.001,2.079,2.104,'9e6334')]:
                patch([p(a,f,r),p(t,f,r),p(t,g,s),p(a,g,s)],c,P,.16,toward=pt(u,v,1))
        with b.at(r=(0,degrees(u),0)):
            with b.at(r=(-degrees(v),0,0)):
                for s in (-1,0,1):
                    with b.at((s*w*.446,0,2.079),(-90,0,0)):
                        lat(0,0,0,[(d*.327,0),(d*.053,d*(.533-.127*abs(s)))],light,5,M)
    with b.at(r=(0,4,0)):
        with b.at(r=(2,0,0)):
            art([(-.233,-.133),(.218,-.133),(.141,-.226),(-.141,-.226)],2.017,frame)
            line(0,-.143,0,.219,2.021,.024,brass)
            art([(-.024,.169),(-.187,-.098),(-.022,-.098)],2.023,bone,F)
            art([(.019,.112),(.18,-.091),(.019,-.094)],2.023,red,F)
            art([(0,.231),(.111,.187),(0,.152)],2.023,saff)
    for i in range(57):
        u=i*tau/57;v=.092+.129*cos(4*u)
        if not any(((u-t+pi)%tau-pi)**2/w**2+(v-a)**2/d**2<1.23 for t,a,w,d in isles):
            with b.at(r=(0,degrees(u),0)):
                with b.at(r=(-degrees(v),0,0)):gem(0,0,2.018,.083,.059,light)
def sea_chart():
    with up(0,.013,.056):
        for i in range(-6,7):
            band(0,i*.724,0,11.22,.013,sea)
            line(i*.81,-4.751,i*.81,4.751,0,.013,sea)
        for i,(x,y,w,d) in enumerate([(-3,.373,2.337,2.336),(2.619,-2.682,2.016,1.497),(3.551,1.98,1.375,1.866),(-1.53,-3.246,1.427,.748),(1.099,.684,.768,.531)]):
            with b.at((x,y,.003),k=(w,d,1)):
                for a,t in pairs(coast(i,26)):
                    for j0,(f,c) in enumerate([(1.03,light),(.955,honey),(.831,'ae5341')]):
                        art([(0,0),(a[0]*f,a[1]*f),(t[0]*f,t[1]*f)],.002*j0,c,'marble')
                for j0 in range(3):gem(j0*.191-.198,j0*.064,.008,.134,.21,bone)
        with b.at((0,-.981,.016),(0,0,21)):
            for r in (.859,1.218,1.28):loop(0,0,.01,r,.035,brass,48)
            for i in range(16):
                with b.at(r=(0,0,i*22.5)):
                    r=[1.62,.716,1.076,.716][i%4]
                    for s in S:art([(0,0),(.13*s,.321),(0,r)],.013,red if s==1 else light)
            sun(0,0,.016,.18,brass)
        for i in range(30):
            a=tau*i/30;gem(2.266*cos(a),2.149*sin(a),.019,.118,.09,bone)
def drawers(x,z,a,n,rows):
    with place(x,z,a):
        w=n*.793
        rack(0,0,0,w+.238,[.22,rows*.342+.252],.649)
        for i in range(n):
            for m in range(rows):
                u=(i-(n-1)/2)*.793;y=.211+(m+.5)*.342
                proxy(u,y,.363,.762,.321,.512,oak)
                box(u,y,.363,.762,.321,.512,oak if (m+i)%2 else nut)
                panel(u,y,.637,.336,.156,.041,brass,.031,M)
                box(u,y,.684,.187,.046,.071,frame)
def folios(x,z):
    with place(x,z):
        lat(0,0,0,[(.437,0),(.413,.866)],accent,10,'leather')
        for y in (.09,.733):disk(0,y,0,.426,.074,brass)
        for i in range(9):
            with place(0,0,40*i):
                with b.at((0,.661,.237),(11+i%2*4,0,0)):
                    y=.805+i%4*.183
                    disk(0,0,0,.103,y,clay if i%2 else bone,7,P)
                    disk(0,y-.339,0,.108,.093,red if i%2 else teal,7,F)
                    disk(0,y,0,.069,.006,nut,7,P)
        b.colbox((0,.811,0),(.91,1.622,.91))
def lamp():
    shell({0:[win(2.954,3.885,2.481,2.39)],3:[win(.612,2.853,2.393,3.431)]})
    sea_chart()
    trade(3.019,-2.299,0,2.878)
    guest(1.69,-.593,139)
    stands((-2.713,.626),(2.656,.758),(-2.588,2.832))
    prize(X-.16,1.38,-90)
    with place(-.971,-2.597):
        b.mark('spin',(0,2.528,0))
        lat(0,0,0,[(1.911,0),(1.898,.163),(1.437,.239),(.539,.351),(.258,.617)],frame,24)
        disk(0,.159,0,1.923,.048,brass,24)
        # Meridian circle with machined graduation marks
        with place(0,0,24):
            hoop(0,2.528,0,2.302,.102,brass,42)
            for i in range(36):
                with b.at((0,2.528,0),(0,0,i*10)):
                    box(0,2.31,.102,.056,.161 if i%3==0 else .097,.035,frame)
            for s in S:
                rod((s*2.335,.103,0),(s*2.335,2.509,0),.099,brass)
                for y in (.116,2.339):disk(s*2.335,y,0,.207,.178,copper,10)
        disk(0,4.485,0,.109,.493,brass,10)
        ball(0,4.984,0,.173,.182,.173,copper,10,M)
        for y,r in [(.084,2.367),(.146,2.199)]:
            with b.at((0,y,0),(90,0,0)):hoop(0,0,0,r,.042,brass,32)
        for a in range(0,360,45):
            with place(0,0,a):b.colbox((0,1.496,1.564),(1.857,2.992,1.32))
        b.colbox((0,1,0),(2,2,2))
        with place(0,0,-36):
            for s in S:
                beam((s*.388,.077,2.38),(s*.388,3.859,2.166),.094,honey,v=.016)
                rod((s*.34,.166,2.367),(s*.47,.166,2.367),.133,iron,n=9)
                for y in (.546,2.754,3.692):box(s*.388,y,2.38-.056*y,.117,.093,.123,brass)
            for m in range(10):
                y=.355+m*.331;box(0,y,2.38-.056*y,.791,.069,.125,wood,.01)
            b.colbox((0,1.6,2.344),(.814,3.2,.21))
    drawers(3.27,-D+.14,0,5,6)
    for s in S:
        drawers(3.112*s,D-.198,180,4,8)
        folios(4.682*s,3.743)
    drawers(X-.15,2.799,-90,2,11)
    folios(-4.751,-3.822);folios(1.561,-3.733)
    for s in S:
        frieze(0,D*s,90+90*s,2*X,4.854)
        with place(2.984*s,D-.471,180,3.748):
            panel(0,0,0,2.815,1.362,.131,frame,.104)
            flat(-1.34,1.34,-.613,.613,.069,clay)
            for i in range(3):
                with b.at(((i-1)*.794,.121*sin(i*4),.074),k=(.39,.421,1)):
                    for a,t in pairs(coast(i,20)):art([(0,0),a,t],0,teal)
            star(1.075,.312,.086,.21,accent)
            for i in range(9):gem(-.845+.19*i,-.295+.199*sin(i*.551),.081,.041,.041,accent)
            for v in S:rod((-1.468,v*.599,.12),(1.468,v*.599,.12),.049,brass)
    pendant(.871,4.023,-1.592,1.526)
    for s in S:
        for i in range(2):pendant(s*(1.506+.615*i),3.182+.791*i,D-1.078,.976,'ffb465',False)


# Bottled light
def floatling(x,y,z,k,c):
    with place(x,z,y=y,k=k):
        b.lathe([(.632,0),(.592,.172),(.402,.447),(.248,.542),(.078,.59)],P,c,12,tints=[hexc(v) for v in (aqua,c,c,lilac,'d7bbff')],emit=.81)
        for i in range(8):
            with place(0,0,45*i):
                tube([(.107*sin(a*1.266+i),-a*(.22+.064*sin(i*5)),.333+.12*cos(a+i)) for a in range(7)],.031 if i%2 else .049,c,P,5,False,.86)
                bulb(0,-.014,.536,.109,bone,.856,6)
        for s in S:loop(s*.186,.192,.579,.09,.025,ink,7,191,349)
def tank():
    with place(-.448,-D+.259):
        b.colbox((0,2.03,.53),(4.021,4.06,1.065))
        panel(0,2.389,0,4.422,4.103,.313,frame,.77)
        for i in range(9):
            v=2.214-i*.106
            art([(u,v0+2.461) for u,v0 in cut(4.117-i*.245,3.783-i*.219,.665)],.171+.003*i,['28174b','33235e','36256d','332e80','293997','284ab1','1860b3','1c76be','149cd0'][i],P,.17)
        floatling(-.518,2.782,.613,1.207,'d44adc')
        floatling(.973,2.12,.592,.709,aqua)
        floatling(.716,3.38,.495,.479,'ffab5b')
        for i in range(49):
            x,y=b.r.uniform(-1.7,1.7),b.r.uniform(1.012,3.778)
            if i%4==0:loop(x,y,.902,.063,.019,aqua,8)
            else:art([(x+u,y+v) for u,v in arc(b.r.uniform(.012,.048),5)],.86,bone,P,1.26)
        q=[(u,v+2.416,1.011) for u,v in cut(4.022,3.596,.655)]
        # no pane: glass is dark and solid in the game
        for a,t in pairs(q):
            beam(a,t,.155,copper,M,.183,.018)
            beam(a,t,.064,sea,P,.202)
            beam(a,(a[0],a[1],.139),.108,brass)
        for x in (-1.803,-1.578,1.271):
            line(x,1.774,x+.415,2.744,1.019,.049 if x< -1.7 else .103,ice)
        for i in range(2):slab(0,.353+i*.347,.416,4.518-i*.168,.286,1.242,field if i else frame,.213)
        b.mark('cool',(-2.73,3.092,2.031))
def jars(x,z,a,n,rows):
    with place(x,z,a):
        ys=[.353+i*.703 for i in range(rows+1)]
        rack(0,0,0,n*.515+.227,ys,.608,field)
        for m in range(rows):
            for i in range(n):
                with place((i-(n-1)/2)*.511,.331,y=ys[m],k=1-.165*((i+m)%2)):
                    c=[aqua,'db82ff','ff9457','6977fe','ff71b3'][(i+m*2)%5]
                    proxy(0,.217,0,.326,.434,.331,c,.355)
                    lat(0,0,0,[(.151,0),(.199,.084),(.189,.384),(.133,.467)],'325278',8,P,.18)
                    disk(0,.453,0,.169,.082,copper)
                    lat(0,.033,0,[(.172,0),(.202,.063),(.197,.226+.086*sin(i*3+m))],c,8,P,.71)
                    sun(0,.163,.206,.061,bone,6)
                    line(-.076,.212,-.076,.362,.185,.022,ice)
def sleeper(x,y,z,k,c):
    with place(x,z,y=y,k=k):
        puff(0,.119,0,1.299,.246,.875,accent)
        lat(0,.209,0,[(.48,0),(.5,.142),(.382,.34),(.183,.402)],c,10,P,.53)
        for s in S:
            rod((s*.216,.484,.076),(s*.398,.827,-.024),.137,c,.013,l=F)
            loop(s*.15,.401,.476,.092,.027,ink,8,185,355)
            ball(s*.231,.273,.394,.125,.084,.149,ice,6)
        tube([(.044,.609,.089),(.383,.466,.361),(.498,.382,.482),(.521,.142,.494)],.012,brass)
        panel(.521,.099,.512,.209,.248,.022,bone,.036)
        for s in S:gem(.518+s*.041,.102,.527,.063,.117,wine)
def net(x,z,a,k=1):
    with b.at((x,0,z),(0,0,a),k):
        rod((0,0,0),(0,1.827,0),.052,honey)
        hoop(0,2.441,0,.648,.044,brass,16)
        for i in range(12):
            m=i*tau/12
            beam((.644*cos(m),2.441+.644*sin(m),0),(.06*cos(m),2.016,-.439),.017,sea,F)
        for r in (.66,.34):
            with b.at((0,2.016+.425*r,-.439*(1-r))):loop(0,0,0,.647*r,.021,ice,12)
def glow():
    shell({1:[win(0,2.542,2.436,2.667,10)],3:[win(.514,2.646,2.216,2.61,10,False)]})
    tank()
    trade(-.551,-1.832,0,3.276)
    guest(.805,-.853,-141)
    stands((-2.78,-.498),(2.59,-.519),(-2.754,1.811))
    jars(-3.924,-D+.253,0,4,5);jars(3.572,-D+.253,0,6,5)
    prize(X-.151,2.147,-90)
    for s in S:
        jars(3.216*s,D-.225,180,4,4)
        with place(s*3.931,-2.971,-8*s):
            slab(0,.439,0,2.313,.878,.97,field,.224)
            slab(0,.863,0,2.398,.138,1.031,trim,.175)
            b.colbox((0,.479,0),(2.366,.958,1.014))
            for t in S:sleeper(.581*t,.933,0,.847,aqua if t*s==1 else 'f771c4')
        with place(1.681*s,D-1.235,180):
            # Project the net beyond the case so its mesh hangs freely.
            net(.023,0,9*s,.954)
            beam((-.147*s,1.11,-1.198),(-.147*s,1.11,.054),.063,brass,M)
            box(-.147*s,1.11,.064,.194,.112,.071,copper,.011,M)
        mus(s*4.607,0,2.561,1.482,iris)
        mus(s*4.048,0,2.99,.962,aqua)
        b.colbox((s*4.47,.702,2.644),(1.305,1.404,1.262))
        H2.moth(1.573*s,3.631,-2.626,.431)
    with place(3.642,-1.896,0):net(.097,0,-18,1.12)
    pendant(.206,3.531,.288,.991)
    H2.rug(0,.381,1.958,accent,0,1.242)


# Peacetime
def shield(x,y,z,r,c,table=False):
    with place(x,z,y=y,k=(r,1,r)):
        lat(0,0,0,[(.389,-.096),(.993,0),(1,.112),(.903,.121)],c,12,M)
        disk(0,.056,0,1.003,.053,brass,12)
        with up(0,.123,0):
            loop(0,0,0,.914,.051,brass)
            for u,v in arc(.802,12):sun(u,v,.001,.031,light,5)
            if not table:
                star(0,0,.003,.711,brass)
                rod((0,0,0),(0,0,.088),.267,copper,.198,n=10)
                sun(0,0,.091,.169,field,10)
                gem(0,0,.093,.19,.293,light)
def helmet(x,y,z,k,c,plant=False):
    with place(x,z,y=y,k=k):
        proxy(0,.214,0,.538,.417,.523,c)
        lat(0,0,0,[(.321,0),(.314,.253),(.239,.412),(.13,.474)],c,10,M)
        disk(0,.014,0,.345,.059,brass,10)
        panel(0,.219,.292,.494,.174,.074,ink,.055,M)
        for s in S:
            beam((0,.284,.346),(s*.225,.333,.289),.06,brass,M)
            box(s*.185,.081,.289,.137,.194,.077,c,.016,M)
        box(0,.194,.359,.067,.281,.058,copper,.013,M)
        if plant:
            disk(0,.432,0,.193,.074,copper,8)
            for m in range(4):
                with place(0,0,90*m):
                    p=(0,.851+.224*sin(8*m),.299)
                    beam((0,.45,0),p,.031,moss)
                    q=[(0,.542,.11),(.113,.711,.314),(0,.901,.453),(-.064,.731,.293)]
                    for poly in (q,q[::-1]):face(poly,'5fbe76',F)
                    for t in range(5):
                        with b.at(p,(0,0,t*72)):
                            gem(0,.062,.008,.118,.177,red if m%2 else saff)
                    bulb(*p,.054,light,.41,5)
        else:rod((0,.441,0),(0,.633,0),.091,brass,.008)
def dragon():
    charcoal='343145';bronze='a24931'
    b.colbox((0,1.556,.207),(3.056,3.112,2.562))
    lat(0,0,-.311,[(1.352,0),(1.329,2.737),(.744,3.901),(.612,5.33)],charcoal,12,'basalt')
    for y in (3.887,4.26,4.625):disk(0,y,-.31,.772,.151,copper,12)
    lat(0,0,0,[(1.611,0),(1.58,.241),(1.423,.401),(1.331,.909)],iron,12,M)
    for y,r in [(.204,1.604),(.384,1.479),(.793,1.416)]:disk(0,y,0,r,.102,copper,12)
    slab(0,.915,.707,2.689,.216,1.708,bronze,.379,M)
    # Firebox and lower lip
    panel(0,1.471,.941,2.334,1.256,.347,ink,.279,M)
    for i,c in enumerate(['601322','ab1a0c','e1410d']):
        art([(u,v+1.437) for u,v in cut(2.143-i*.29,1.041-i*.152,.213)],1.12+.011*i,c,P,.39)
    fire(0,1.024,1.387,.854)
    ball(0,2.677,.366,1.393,1.079,.951,bronze,12,M)
    slab(0,2.132,1.234,2.166,.546,1.044,charcoal,.222,M)
    slab(0,1.921,1.26,2.267,.162,1.097,copper,.214,M)
    for s in S:
        with b.at(k=(s,1,1)):
            for v in (0,.246):
                b.loft([((x,y-v,z),r,r) for x,y,z,r in [(.861,3.171,.068,.334),(1.25,3.492,.082,.264),(1.551,3.941,-.186,.177),(1.734,4.196,-.102,.098),(1.521,4.592,-.162,.007)]],M,brass if not v else bronze,8)
            for i in range(3):
                with b.at((1.173,2.056+.329*i,.486),(0,0,11+14*i)):
                    b.extr([(-.311,-.487),(.314,-.206),(1.103,.481),(.046,.338)],.452,M,copper)
                    art([(-.211,-.344),(.166,-.113),(.893,.373),(.023,.223)],.23,field)
            # Heavy brow and a luminous slit pupil
            with b.at((.788,2.867,1.309),(0,21,20)):
                panel(0,0,0,1.017,.644,.315,ink,.237,M)
                art(cut(.835,.444,.183),.161,saff,P,1.19)
                gem(0,0,.163,.138,.433,ink)
                sun(-.153,.08,.166,.061,bone)
                box(.021,.259,.178,1.224,.196,.327,copper,.067,M)
                box(.026,.154,.297,.969,.065,.099,brass,.018,M)
            ball(.489,2.466,1.439,.541,.267,.489,bronze,9,M)
            with b.at((.502,2.53,1.861),(-22,0,16)):
                rod((0,0,-.122),(0,0,.091),.213,brass,.183,9)
                sun(0,0,.094,.142,ink,10)
                art([(-.084,-.048),(0,.037),(.081,-.049)],.096,rust,P,1)
            for i in range(4):
                x=.174+.213*i
                rod((x,1.884,1.629),(x-.046,1.62-.231*(i==3),1.71),.097,'d39055',.009,6)
                rod((x,1.015,1.472),(x+.015,1.159+.127*(i==3),1.523),.081,brass,.009,6)
            rod((1.182,.941,.928),(1.182,2.273,.928),.169,copper,n=9)
    for i in range(3):
        with b.at((0,3.049+.303*i,1.316-.142*i),(-14*i,0,0)):
            b.extr([(-.354,.161),(0,-.243),(.354,.161),(0,.412)],.196,M,brass)
            gem(0,.071,.101,.41,.426,field)
    b.mark('warm',(0,1.433,1.977));b.mark('hearth',(0,0,1.941))
def kiln():
    shell({0:[win(-2.839,3.092,2.777,2.363,8)],1:[win(.082,2.934,2.609,2.924,6)]})
    trade(-2.749,-2.485,0,2.77)
    guest(-1.251,-1.191,-137)
    stands((-2.821,-.173),(2.678,-.266),(2.675,2.273))
    prize(-X+.142,1.539,90)
    with place(1.976,-3.48,-14):dragon()
    helmet(-2.881,1.088,-2.488,.92,'6391a0',True)
    for x,z,a,n in [(-4.809,-D+.241,0,2),(4.675,-D+.245,0,2),(-3.18,D-.23,180,3),(3.18,D-.23,180,3)]:
        with place(x,z,a):
            rack(0,0,0,n*.786+.224,[.331,1.169,2.004,3.396],.743,accent)
            for m in range(n):
                for i in range(3):helmet((m-(n-1)/2)*.788,.331+i*.837,.384,1,[iron,copper,'61859a'][m%3],i==2)
            with b.at((0,4.079,.258),(90,0,0)):shield(0,0,0,.615,field)
    for x,z in [(-4.729,-1.136),(4.286,-1.276)]:
        lat(x,0,z,[(.62,0),(.24,.166),(.229,.854),(.581,.984)],iron,8,M)
        shield(x,.948,z,.866,field,True)
        helmet(x,1.073,z,1.303,'8197ae',True)
        b.colbox((x,.542,z),(1.453,1.084,1.456))
    for s in S:
        with place(s*X,0,-90*s):
            frieze(0,0,0,2*D,4.299)
            for x in (-2.764,2.921):
                with b.at((x,2.988,.206),(90,0,0)):shield(0,0,0,.792,accent)
    with up(0,.011,.578):
        for i in range(3):loop(0,0,.002,1.97+i*.141,.05,copper,12)
        for u,v in arc(1.753,12):gem(u,v,.006,.154,.164,brass)
        star(0,0,.004,1.552,field)


def post():
    global b
    b=h.b=R.b=B(34)
    b.colbox((0,1.24,0),(.453,6.48,.453))
    lat(0,0,0,[(.381,-2),(.381,.208),(.316,.322),(.313,.599),(.242,.714)],iron,8,'flagstone')
    lat(0,0,0,[(.234,.51),(.23,.935),(.187,1.063),(.161,3.087),(.229,3.254),(.207,4.334),(.146,4.503)],oak,8,'planks')
    for y,r,d in [(.234,.339,.089),(.604,.314,.103),(.877,.256,.105),(1.06,.209,.064),(3.058,.222,.076),(3.257,.247,.125),(4.237,.264,.125)]:
        disk(0,y,0,r,d,iron)
        disk(0,y+d-.026,0,r+.004,.026,brass)
    lat(0,4.342,0,[(.266,0),(.26,.062),(.144,.147),(.042,.258)],copper,8,M)
    for i in range(8):
        with place(0,0,45*i+22.5):
            face([(-.059,1.331,.172),(0,1.138,.175),(.059,1.331,.172),(.051,2.807,.154),(0,2.967,.152),(-.051,2.807,.154)],nut)
            gem(0,1.475,.176,.094,.439,honey)
            gem(0,2.711,.16,.094,.448,brass)
            gem(0,.462,.295,.168,.195,copper)
            gem(0,3.544,.213,.116,.262,brass)
    box(0,4.281,.671,.204,.161,1.819,iron,.038,M)
    box(0,4.335,.782,.212,.037,1.416,brass)
    for z in (.359,1.248,1.53):box(0,4.274,z,.251,.211,.079,copper,.014,M)
    with place(0,0,-90):
        tube([(.154,3.864,0),(.444,4.098,0),(.848,4.202,0),(1.229,4.239,0)],.061,iron)
        tube([(.239,3.874,0),(.529,4.063,0),(.859,4.166,0),(.996,4.09,0),(.943,3.997,0),(.873,4.043,0)],.024,brass,5)
        for s in S:
            with place(0,0,90*(1-s)):sun(.363*s,4.274,.133,.061,brass)
        with b.detail():
            for i in range(4):
                with place(0,0,90*i):
                    gem(0,4.017,.221,.111,.202,brass)
    # Rain hood at the elbow
    with place(0,.379,y=3.784,k=.831):
        lat(0,0,0,[(.12,-.252),(.191,.103),(.192,.164)],'ffd276',8,P,1)
        lat(0,0,0,[(.247,.13),(.252,.177),(.102,.302),(.066,.32)],teal,8,M)
        for y,r in [(.128,.244),(-.279,.147)]:disk(0,y,0,r,.049,brass)
        for i in range(4):
            with place(0,0,45+90*i):beam((0,-.267,.127),(0,.151,.21),.031,iron)
        lat(0,0,0,[(.036,-.391),(.146,-.277)],iron,8,M)
        b.mark('warm',(0,-.111,.267))
    for i in range(3):
        with b.at((0,4.145-.121*i,1.321),(0,90*i,0),(.75,1,1)):hoop(0,0,0,.094,.023,iron,8)
    with place(0,1.321,-90):
        tube([(0,3.863,0),(-.016,3.814,0),(-.075,3.783,0),(-.086,3.711,0),(-.033,3.661,0),(.044,3.668,0),(.087,3.739,0)],.031,brass)
    b.mark('hang',(0,3.701,1.324))
    with b.far():
        lat(0,0,0,[(.361,-2),(.361,.642),(.209,.716),(.196,4.414),(.073,4.6)],oak,6,'planks')
        box(0,4.283,.663,.22,.174,1.815,iron)
        beam((0,3.724,.131),(0,4.267,1.119),.098,iron)
        lat(0,3.79,.365,[(.104,-.232),(.194,.146)],light,6,P,1)
        lat(0,3.79,.365,[(.194,.146),(.073,.319)],teal,6,M)
        for y,r in [(.612,.335),(3.216,.241),(4.332,.254)]:disk(0,y,0,r,.097,iron,6)
        rod((0,4.261,1.318),(0,3.696,1.318),.032,iron,n=5)
    save('shop_post',True)

def read_asset(name):
    import struct
    with open(os.path.join(h.GAME,'models',name+'.glb'),'rb') as f:raw=f.read()
    n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+n])
    def acc(i):
        d=doc['accessors'][i];v=doc['bufferViews'][d['bufferView']]
        return np.frombuffer(raw,{5126:'<f4',5125:'<u4',5121:'u1'}[d['componentType']],offset=28+n+v['byteOffset'],count=v['byteLength']//(1 if d['componentType']==5121 else 4)).reshape(d['count'],-1)
    data=[];marks={}
    for nd in doc['nodes']:
        if 'mesh' not in nd:marks[nd['name'][3:]]=nd['translation'];continue
        for p in doc['meshes'][nd['mesh']]['primitives']:
            data.append((nd['name'],acc(p['indices']).reshape(-1,3),{v:acc(i) for v,i in p['attributes'].items()}))
    return data,marks


def dress(w):
    if way in ('down','steppe'):
        for i in range(12):
            x=w*((i+.5)/12-.5)
            art([(x-w/24,.949),(x+w/24,.949),(x+w/24,.816),(x,.733),(x-w/24,.816)],.489,accent if i%2 else (red if j==0 else saff),F)
            gem(x,.858,.49,.074,.093,light)
            if way=='steppe':rod((x,.758,.487),(x,.66,.487),.011,brass,.024,5,F)
    if way=='north':
        for s in S:
            x=s*w*.31
            box(x,.565,.488,.089,.777,.083,oak,.015,'leather')
            panel(x,.54,.546,.159,.201,.048,brass,.019,M)
            band(x,.54,.573,.114,.059,nut)
        for s in S:
            with place(s*(w*.5-.089),0):
                box(0,.571,.444,.151,.856,.184,trim,.026)
                for y in (.247,.789):box(0,y,.456,.189,.112,.196,iron)
    if way=='sand':
        for m in range(16):
            x=w*(m-7.5)/16
            box(x,.179,.462,w/16-.006,.212,.044,field if m%2 else sea,0,'tile')
            gem(x,.179,.486,.133,.161,light)
        for s in S:
            with place((w*.5-.134)*s,.457):
                lat(0,.192,0,[(.155,0),(.113,.088),(.081,.582),(.154,.716)],teal,8,'tile')
    if way in ('lamp','kiln'):
        for s in S:
            x=(w*.5-.138)*s
            lat(x,.126,.398,[(.149,0),(.146,.131),(.1,.199),(.105,.623),(.148,.709),(.15,.848)],iron,8,M)
            for y in (.206,.833):disk(x,y,.398,.159,.079,copper)
        for i in range(15):sun(w*(i-7)/16,.993,.491,.019,light,6)
        if way=='lamp':
            with up(.089,1.09,.101,9):
                art(cut(.668,.412,.022),0,clay)
                # Pocket plan of this very room, including the register
                loop(-.061,.083,.002,.094,.012,field,10)
                band(.16,.075,.004,.153,.049,nut)
                sun(.12,.075,.006,.019,red,6)
                for x,y in [(-.157,-.122),(-.157,-.034),(.151,-.023)]:gem(x,y,.008,.037,.039,field)
    if way=='glow':
        for i in range(21):
            x=w*(i-10)/22
            art([(x+u,.948+v) for u,v in arc(.022,6)],.491,aqua,P,.91)


def audit(keys):
    with open(os.path.join(root,'shops.json')) as f:names=json.load(f)
    for w in keys+(['spin'] if 'lamp' in keys else []):
        name='shop_post' if w=='post' else 'in_lamp_s_spin' if w=='spin' else 'in_'+w+'_s'
        data,m=read_asset(name)
        near=[];coll=[];far=0;issues=[]
        for n,ix,a in data:
            p=a['POSITION'][ix]
            if n=='col':coll.append(p);continue
            if n=='far':far+=len(p)
            else:near.append(p)
            assert all(np.isfinite(v).all() for v in a.values())
            assert a['COLOR_0'][:,:3].max()<=191 and a['TEXCOORD_1'][:,0].min()>0
            area=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            if np.min(np.linalg.norm(area,axis=1))<1e-9:issues.append('degenerate')
        p=np.concatenate(near)
        size=np.ptp(p,axis=(0,1))
        print(name,len(p),'far',far,'bounds',np.round(size,3),'col',sum(map(len,coll)),flush=True)
        if w=='spin':
            radius=np.linalg.norm(p,axis=2).max()
            assert radius<2.19 and not m and not coll
            print('radius',radius);continue
        c=np.concatenate(coll)
        if w=='post':
            assert 1500<=len(p)<=2500 and far<250 and len(c)==12 and set(m)=={'hang','warm'}
            assert abs(p[...,1].min()+2)<.005 and abs(p[...,1].max()-4.6)<.005
            continue
        if not 26000<=len(p)<=36000:issues.append('budget')
        assert ('spin' in m)==(w=='lamp') and ('hearth' in m)==(w in ('sand','kiln'))
        assert far>0 and len(c)>24
        assert set(names[name])=={'name','line','find','about'} and len(names[name]['line'])<60
        for n in ('host','face','guest','guestface','door','find'):
            assert n in m and sum(k.split('#')[0]==n for k in m)==1
        assert 1<=m['find'][1]<=1.5 and m['door'][2]>4 and abs(m['door'][0])<.001
        for n,a,d in [('warm',3,4),('cool',1,2)]:assert a<=sum(k.startswith(n) for k in m)<=d
        def bounds(q):return q.min(1),q.max(1)
        clo,chi=bounds(c);lo,hi=bounds(p)
        def test(a,b,label,geo=False):
            l,u=(lo,hi) if geo else (clo,chi)
            hits=(l<b).all(1)&(u>a).all(1)
            if hits.any():issues.append((label,int(hits.sum()),np.round(l[hits][0],2).tolist()))
        z0=.08 if w=='lamp' else -1.09
        test([-2,.06,z0],[2,3.2,z0+4],'floor')
        test([-.72,.07,z0+3],[.72,2.28,4.39],'door')
        for tag,f in [('guest','guestface'),('host','face')]:
            x,y,z=m[tag]
            assert abs(np.linalg.norm(np.subtract(m[tag],m[f]))-1)<.001
            test([x-.29,.1,z-.29],[x+.29,1.84,z+.29],tag)
        wares=[m['ware'+str(i)] for i in (1,2,3)]
        for (x,y,z),other in pairs(wares):
            assert 1.05<=y<=1.3 and hypot(other[0]-x,other[2]-z)>1.6
            test([x-.401,y+.006,z-.401],[x+.401,y+.901,z+.401],'stock',True)
            a,t=sorted((x-np.sign(x)*.56,x-np.sign(x)*2.06))
            test([a,.08,z-.701],[t,2.14,z+.701],'approach')
            assert any(abs(x-p0[0])+abs(z-p0[2])<.05 and p0[1]>y+.9 for n,p0 in m.items() if n.startswith('warm'))
        print('checks',issues or 'pass',flush=True)
        assert not issues
def contact():
    from PIL import Image,ImageDraw,ImageFont
    with open(os.path.join(root,'shops.json')) as f:names=json.load(f)
    W=816;hh=544;gap=20
    cloth=Image.new('RGB',(W*3+gap*4,(hh+64)*3+gap*4),'#13151f')
    g=ImageDraw.Draw(cloth)
    def txt(x,y,t,sz,c='#f3ddbc'):
        g.text((x,y),t,fill=c,font=ImageFont.load_default(size=sz))
    for i,w in enumerate(ways):
        x=gap+(i%3 if i<6 else 1)*(W+gap);y=gap+(i//3)*(hh+gap+64)
        im=Image.open(os.path.join(pics,w+'_door.png')).convert('RGB')
        cloth.paste(im.resize((W,hh),Image.Resampling.LANCZOS),(x,y))
        txt(x+5,y+hh+12,'%02d    /    '%(i+1)+w.upper(),23,'#d89261')
        txt(x+257,y+hh+7,names['in_'+w+'_s']['name'],33)
    for xx,small,big,sub in [(89,'INTERIORS     /     01 THROUGH 07','Seven trades','From the threshold'),(2*(W+gap)+92,'DAYLIGHT     /     70°','At eye level','1.7 m high, 1.6 m inside the door')]:
        sy=y+186
        g.line((xx,sy-26,xx+604,sy-26),fill='#815346',width=2)
        g.line((xx,sy-26,xx+134,sy-26),fill='#f4b05a',width=5)
        txt(xx,sy,small,24,'#d89261');txt(xx,sy+43,big,70);txt(xx,sy+156,sub,29,'#bac0de')
    cloth.save(os.path.join(pics,'seven_shops.jpg'),quality=96)


def plan_view():
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(1520,680),'#12212d');draw=ImageDraw.Draw(im)
    for i,w in enumerate(ways):
        data,m=read_asset('in_'+w+'_s')
        def cv(x,z):return (round(380*(i%4)+190+x*29),round(340*(i//4)+170+z*29))
        draw.rectangle([cv(-2,.08 if w=='lamp' else -1.09),cv(2,4.08 if w=='lamp' else 2.91)],fill='#2f5057')
        for nm,ix,a in data:
            q=a['POSITION'][ix]
            if nm!='col':
                if nm=='mesh':
                    t=q.reshape(-1,3)
                    print(w,t[t[:,1].argmin()],t[t[:,1].argmax()])
                continue
            for tri in q:
                if tri[:,1].max()>.18 and tri[:,1].min()<2.1:draw.polygon([cv(x,z) for x,y,z in tri],fill='#c0764d')
        for n,(x,y,z) in m.items():
            if n in ('host','guest','find','ware1','ware2','ware3','door'):
                draw.ellipse([cv(x-.26,z-.26),cv(x+.26,z+.26)],fill='#c1ec9c' if n.startswith('ware') else '#5ad6f5')
                draw.text(cv(x,z),n)
    im.save(os.path.join(pics,'layout.png'))

if __name__=='__main__':main()


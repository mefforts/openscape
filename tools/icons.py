"""Pictures of the thirteen skills (sk_*.glb) and the eight gifts (kp_*.glb) for the screen; the models are tools/gifts.py's. Output: game/textures/skills/NAME.png and gift_NAME.png, 192 x 192, clear behind.
Run:  blender -b --factory-startup --python-exit-code 1 --python icons.py [-- sk|kp|wr|pt]"""
import bpy,os,sys,math,mathutils
H=os.path.dirname(os.path.abspath(__file__));G=os.path.join(H,'..','game');OUT=os.path.join(G,'textures','skills');os.makedirs(OUT,exist_ok=True)
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=48;S.cycles.use_denoising=True;S.render.threads_mode='FIXED';S.render.threads=6;S.cycles.max_bounces=3;S.render.film_transparent=True;S.render.resolution_x=S.render.resolution_y=192;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.45
def material(k):
    m=bpy.data.materials.new(k);m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];c=n.nodes.new('ShaderNodeVertexColor');c.layer_name=k;u=n.nodes.new('ShaderNodeUVMap');u.uv_map='UVMap.001';sx=n.nodes.new('ShaderNodeSeparateXYZ');mt=lambda op,v:(lambda q:(setattr(q,'operation',op),setattr(q.inputs[1],'default_value',v),q)[2])(n.nodes.new('ShaderNodeMath'))
    n.links.new(c.outputs['Color'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.42;b.inputs['Metallic'].default_value=.12;n.links.new(u.outputs[0],sx.inputs[0]);a=mt('ADD',-1.);d=mt('MULTIPLY',-1.6);n.links.new(sx.outputs[1],a.inputs[0]);n.links.new(a.outputs[0],d.inputs[0]);cl=n.nodes.new('ShaderNodeClamp');cl.inputs[2].default_value=4;n.links.new(d.outputs[0],cl.inputs[0]);n.links.new(c.outputs['Color'],b.inputs['Emission Color']);n.links.new(cl.outputs[0],b.inputs['Emission Strength']);return m
def lamp(kind,e,col,rot=(0,0,0),at=(0,0,0),size=1.):
    l=bpy.data.lights.new('l',kind);l.energy=e;l.color=col
    if kind=='AREA': l.size=size
    o=bpy.data.objects.new('l',l);S.collection.objects.link(o);o.rotation_euler=[math.radians(q) for q in rot];o.location=at
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.30,.34,.52,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
lamp('SUN',4.2,(1,.86,.66),(46,0,-36));lamp('SUN',2.4,(.45,.70,1.),(-62,0,20));cam=bpy.data.cameras.new('c');cam.lens=70;co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co
import re
AT={m[1]:{q[1]:[float(x) for x in q[2].split(',')] for q in re.finditer(r'(\w+) = \[([^\]]*)\]',m[2])} for m in re.finditer(r'^\t(\w+) = \{(body = .*?|leg.*?|wing.*?|arm.*?|head.*?|tail.*?)\}',open(G+'/scripts/pets.gd',encoding='utf8').read()+open(G+'/scripts/stable.gd',encoding='utf8').read(),re.M)}
for f in sorted(os.listdir(G+'/models')):
    pet=f[:3] in('pt_','mt_') and f.endswith('_body.glb');own=f in('horse.glb','griffin.glb')
    if f[:3] not in('sk_','kp_','wr_','we_') and not pet and not own or not f.endswith('.glb') or len(sys.argv)>1 and '--' in sys.argv and ('mt' if own else f[:2]) not in sys.argv: continue
    old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=G+'/models/'+f);
    if pet: # its parts, each where it hangs
        n=f[3:-9]
        for q,at in AT[n].items():
            if q!='body': bpy.ops.import_scene.gltf(filepath='%s/models/%s_%s_%s.glb'%(G,f[:2],n,q))
            for o in list(bpy.data.objects):
                if o not in old and o.parent is None and not o.get('done'): o['done']=1;o.location=(o.location[0]+at[0],o.location[1]-at[2],o.location[2]+at[1])
        bpy.context.view_layer.update()
    new=[o for o in bpy.data.objects if o not in old];keep=[]
    for o in new:
        if o.type=='MESH' and o.name.split('.')[0] in('mesh','det'):
            keep.append(o);cs=o.data.color_attributes;m=material(cs[0].name)
            for s in o.material_slots: s.material=m
        else: o.hide_render=True
    P=[o.matrix_world@v.co for o in keep for v in o.data.vertices]
    if f[:3]=='we_': # a weapon lies across its picture, point up
        r=mathutils.Matrix.Rotation(math.radians(42),4,'Y')@mathutils.Matrix.Rotation(math.radians(-114 if 'clock' in f else 66),4,'Z');tall=max(p[2] for p in P)-min(p[2] for p in P)
        for o in keep: o.matrix_world=r@o.matrix_world
        bpy.context.view_layer.update();P=[o.matrix_world@v.co for o in keep for v in o.data.vertices]
        if tall>1.4: m=max(p[2] for p in P);P=[p for p in P if p[2]>m-(.70 if tall>1.9 else .95)]
    lo,hi=[mathutils.Vector([fn(p[i] for p in P) for i in range(3)]) for fn in(min,max)];c=(lo+hi)/2;d=mathutils.Vector((.25,-.95,.12) if f[:3]=='we_' else (.42,-.86,.36) if f[:5]!='wr_b_' else(.42,.86,.30));ride=f[:3]=='mt_' or own;air=ride and hi[0]-lo[0]>4;d=(mathutils.Vector((.62,-.62,.95) if air else (.62,-.80,.22) if ride else (.40,-.9,.20)) if pet or own else d).normalized();d=mathutils.Vector((-d[0],-d[1],d[2])) if own else d;co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();R=max((p-c).length for p in P);co.location=c+d*R*(3.4 if f[:3]=='we_' else 2.9 if air else 3.7 if ride else 4.4)
    S.render.filepath=os.path.join(OUT,'mount_'+f[:-4]+'.png') if own else os.path.join(OUT,('arm_' if f[:3]=='we_' else 'gift_' if f[0]=='k' else 'wear_' if f[0]=='w' else '')+f[3:-4]+'.png') if not pet else os.path.join(OUT,{'p':'pet_','m':'mount_'}[f[0]]+f[3:-9]+'.png');bpy.ops.render.render(write_still=True);[bpy.data.objects.remove(o) for o in new]
if '--' not in sys.argv or 'be' in sys.argv: # the herds you may ride, in their first coat
    import json,struct,numpy as np
    b=open(G+'/models/beasts.bin','rb').read();n=struct.unpack('<I',b[:4])[0];src=open(G+'/scripts/beasts.gd',encoding='utf8').read();ride=re.findall(r'(\w+) = \[[\d.]+, ',src[src.index('const STEEDS'):src.index('var calm')]);coat=dict(re.findall(r'(\w+) = \["(\w{6})"',src[src.index('const COAT'):src.index('const HOMES')]))
    for h in json.loads(b[4:4+n])[::2]:
        if h[0] not in ride: continue
        v=np.frombuffer(b,'<f4',h[1]*18,4+n+h[3]).reshape(-1,18);ix=np.frombuffer(b,'<u4',h[2],4+n+h[3]+h[1]*72).reshape(-1,3);me=bpy.data.meshes.new(h[0]);me.from_pydata([(q[0],-q[2],q[1]) for q in v[:,:3].tolist()],[],ix[:,::-1].tolist());c=v[:,10:14].copy();own=v[:,17]>.5;k=np.array([(int(coat[h[0]][i:i+2],16)/255)**2.2 for i in(0,2,4)]);c[own,:3]=c[own,:1]*1.25*k;c[:,3]=1
        me.color_attributes.new('Col','FLOAT_COLOR','POINT').data.foreach_set('color',np.minimum(c,1).astype('f4').ravel());uv=me.uv_layers.new(name='UVMap.001');li=np.zeros(len(me.loops),'i4');me.loops.foreach_get('vertex_index',li);uv.data.foreach_set('uv',np.stack([v[li,8],1-v[li,9]],1).astype('f4').ravel());me.materials.append(material('Col'));o=bpy.data.objects.new(h[0],me);S.collection.objects.link(o)
        P=np.array([(q[0],-q[2],q[1]) for q in v[:,:3]]);c=mathutils.Vector((P.min(0)+P.max(0))/2);d=mathutils.Vector((-.62,.80,.22)).normalized();co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();co.location=c+d*float(np.linalg.norm(P-np.array(c),axis=1).max())*3.7;S.render.filepath=os.path.join(OUT,'mount_'+h[0]+'.png');bpy.ops.render.render(write_still=True);bpy.data.objects.remove(o)
print('icons in',OUT)

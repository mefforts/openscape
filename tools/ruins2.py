"""The forty reigns. Metres, Y up. Run in background Blender.
Optional after -- : model names, draft (quick bake), reviewN (proof sheets).
"""
import sys, os, random, math
from math import sin, cos, radians, degrees, pi, sqrt, atan2
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import kit
from kit import B, norm, hexc, np
import bpy

ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
# Control the number of bevel loops ourselves, especially on the curved courses.
kit.CRISP=False
S='lightrock'
D='776f62'
P='c6b898'
L='d3c7aa'
SL='53565a'
IR='423c36'
BR='a27a45'
M='686d40'
STONE='aea690 b8ad96 aea48f a19b8c b3aa97 a89f8a beb096 99968a b4aa91'.split()
SHADOW='827e70 8a8778 747468 878573 918677'.split()
rng=random.Random()
pick=rng.choice
u=rng.uniform
signs=(-1,1)
far=False
economical=False

def stone(low=False):
    return pick(SHADOW if low else STONE)

def block(b,x,a,c,w,d,col=None,z=0,e=0,solid=False,mat=S,taper=1):
    if w<.005 or c-a<.005:return
    p=(x,(a+c)/2,z)
    s=(w,c-a,d)
    b.box(p,s,mat,col or stone(),0 if far else e,taper=taper)
    if solid and not far:b.colbox(p,s)

def rod(b,p,q,r,col=IR,mat='brushed',n=6,end=None,cap=True):
    b.cyl(p,q,r,end,mat,col,n,cap=cap)

def wire(b,path,r,col=P,mat=S,n=6,cap=True):
    b.loft([(p,r,r) for p in path],mat,col,n,cap=cap)

def turn(b,profile,col=P,n=24,mat=S,cap=True):
    b.lathe(profile,mat,col,n,cap=cap)

def cut(b,xy,depth,col,z=0,e=.045,mat=S,back=True):
    """Convex dressed stone. Chamfer both reveals, keep flat faces and
    fade the normals into the lip. Inset follows the actual mitres."""
    if not e or far:
        with b.at((0,0,z)):b.extr(xy,depth,mat,col)
        return
    p=np.asarray(xy,float)
    d=np.roll(p,-1,axis=0)-p
    if (p[:,0]*d[:,1]-p[:,1]*d[:,0]).sum()<0:
        p=p[::-1]; d=np.roll(p,-1,axis=0)-p
    e=min(e,depth*.24,np.linalg.norm(d,axis=1).min()*.21)
    O=norm(d[:,::-1]*[1,-1])
    bis=O+np.roll(O,1,axis=0)
    inset=p-e*bis/np.maximum((bis*O).sum(1)[:,None],.55)
    n=len(p)
    V=[];N=[];C=[]
    def add(a,k,l,x,y=None,t=None,shade=1.):
        V.append([a,k,l]);N.append([x,x if y is None else y,x if t is None else t]);C.append(shade)
    def pts(p,z):return np.column_stack((p,np.full(n,z)))
    f=pts(p,z+depth/2-e);g=pts(p,z-depth/2+(e if back else 0))
    for s,outer in ((1,f),(-1,g)):
        inside=pts(inset,z+s*depth/2) if s>0 or back else g
        Z=np.array([0,0,s])
        for j in range(1,n-1):add(inside[0],inside[j if s>0 else j+1],inside[j+1 if s>0 else j],Z)
        for i in range(n):
            j=(i+1)%n;W=np.r_[O[i],0.]
            if s==1:
                add(g[i],g[j],f[j],W,shade=.92);add(g[i],f[j],f[i],W,shade=.92)
            if s<0 and not back:continue
            a,l=(i,j) if s==1 else (j,i)
            add(outer[a],outer[l],inside[l],W,W,Z,1.12)
            add(outer[a],inside[l],inside[a],W,Z,Z,1.12)
    b.tri(V,N,None,mat,np.repeat(hexc(col)*np.array(C)[:,None,None],3,axis=1))

def run(b,x0,x1,y,h,d,z=0,size=1.35,col=None,rough=False,solid=True):
    """One bonded course. Only its unbroken bed needs collision."""
    length=x1-x0
    if length<.055:return
    if solid and not far:b.colbox(((x0+x1)/2,y+h/2,z),(length,h,d))
    if far:
        block(b,(x0+x1)/2,y,y+h,length,d,col or 'afa590',z);return
    n=max(1,round(length/size+u(-.25,.25)))
    breaks=[x0]+[x0+length*(i+u(-.23,.23))/n for i in range(1,n)]+[x1]
    for i,(a,c) in enumerate(zip(breaks,breaks[1:])):
        t=u(-.028,.028)
        top=y+h-.004
        edge=rough and i in (0,n-1)
        q=min(.126,(c-a)*.18)*u(.25,1) if edge else .004
        xy=[(a,y),(c,y),(c-q,top-u(0,q)),(a+q*.72,top-u(0,q))]
        tint=col or stone(y<.25)
        cut(b,xy,d+t,tint,z+u(-.015,.015),u(.032,.065),'mossrock' if y<.3 else S,not economical)
        if edge and rng.random()<.65:
            b.rock(((a+c)/2,top-.065,z+u(-.2,.2)*d),((c-a)*.41,.18,d*.36),'rubble',stone(True),1)

def courses(b,x0,x1,a,c,d,z=0,size=1.42,h=.65,solid=True):
    if c<=a:return
    if far:
        block(b,(x0+x1)/2,a,c,x1-x0,d,'aaa18d',z);return
    m=max(1,round((c-a)/h));h=(c-a)/m
    for i in range(m):
        run(b,x0,x1,a+h*i,h,d,z,size*(1+.12*(-1)**i),solid=solid)

def stepped(b,rows,y,h,d,z=0):
    for i,(a,c) in enumerate(rows):
        run(b,a,c,y+i*h,h,d,z,rough=True)

def arc(w,h,t,s=1):
    # Two centred lancet, radial beds meet at the ridge.
    a=1.13
    return (s*w*(cos(t*a)-cos(a))/(1-cos(a)),h*sin(t*a)/sin(a))

def arch(b,x,y,w,h,t,d,z=0,ends=(1,1),n=8,trim=True,fill=None,col=None,solid=False):
    for s,end in zip(signs,ends):
        if end<=0:continue
        m=max(1,round((3 if far else n)*end))
        def point(v,r):
            X,Y=arc(w+r,h+r*1.18,v,s)
            return (x+X,y+Y)
        for i in range(m):
            l=end*i/m;r=end*(i+1)/m
            A,B1,C,E=point(l,0),point(r,0),point(r,t),point(l,t)
            if fill is not None:
                cut(b,[E,C,(C[0],fill),(E[0],fill)],d*.76,'a29986' if far else stone(),z,0)
            cut(b,[A,B1,C,E],d if far else d+u(-.025,.025),col or ('bfb295' if far else pick([P,L,'b4a788','bfb399'])),z,min(.045,t*.18))
            if solid and not far:
                Y=fill or max(C[1],E[1])
                with b.at(((A[0]+E[0]+C[0]+B1[0])/4,(Y+A[1])/2,z)):
                    b.colbox((0,0,0),(max(abs(A[0]-C[0]),abs(E[0]-B1[0])),Y-A[1],d))
        if trim and not far and not (economical and t<.3):
            for face in signs:
                path=[(*point(k*end/m,t*.22),z+face*d*.49) for k in range(m+1)]
                wire(b,path,min(.105,t*.21),'d5c6a4',n=7)
            wire(b,[(*point(k*end/m,t*.88),z+d*.5) for k in range(m+1)],min(.07,t*.14),D,n=5)

def wheel(b,x,y,z,r,t,d,n=24,col=P):
    def at(i,R):return (x+R*cos(i*2*pi/n),y+R*sin(i*2*pi/n))
    for i in range(n):cut(b,[at(i,r),at(i+1,r),at(i+1,r+t),at(i,r+t)],d,col,z,0)

def debris(b,x,y,z,rx,rz,count,size=1):
    for i in range(count if not far else min(count//6,3)):
        a=u(0,2*pi);q=u(.2,1);k=size*(1. if far else u(.24,1)**1.4)
        with b.at((x+cos(a)*q*rx,y,z+sin(a)*q*rz),(0,u(0,360),0)):
            if k>.53:
                with b.at((0,k*.24,0),(u(-20,20),0,u(-17,17))):
                    block(b,0,-k*.33,k*.33,k*1.23,k*.86,stone(),e=.076,solid=True)
            else:b.rock((0,k*.15,0),(k*.76,k*.5,k*.57),'mossrock',stone(True),1)

def fern(b,x,y,z,k=1):
    if far:return
    for j in range(8):
        a=j*2.4
        b.card((x,y-.04,z),(.67*cos(a),u(.5,1.6),.67*sin(a)),(-sin(a),0,cos(a)),.47*k,u(.52,1.18)*k,'fern',pick(['838744','aa994d','767f42']),(.3,.8,.3),bend=1.2,seg=3,wind=.18)

def ivy(b,x,y,z,length,w=1):
    if far:return
    for j in range(4):
        path=[]
        for i in range(7):
            p=(x+w*((j-1.5)*.19+.12*sin(i+j)+.04*i),y-i*length/6*[.55,1,.76,.35][j],z+.03*cos(i))
            path.append(p)
            if i==6:continue
            b.card(p,(u(-.28,.28),-1,.05),(1,0,.22*sin(j)),w*u(.5,.9),length*.28,'vine',pick(['818340','716f39','515b34','969052']),(0,.42,1),wind=.09)
        wire(b,path,.022*w,'544431','bark',4)
    b.rock((x,y-.015,z-.135),(.68*w,.155,.34),'mossrock',M,1)

def kneeler(b,x,y,z,k=1,s=1):
    """Procession in profile. Bowed hoods, bent knees and upraised hands."""
    if far:return
    with b.at((x,y,z),k=(s*k,k,k)):
        def relief(p,c,h):cut(b,p,h,c,h*.32,0)
        relief([(-.43,0),(.2,0),(.3,.16),(.07,.32),(-.25,.34)],P,.21)
        relief([(-.34,.12),(.06,.17),(.08,.6),(-.16,.74),(-.3,.53)],'b8aa8c',.27)
        relief([(-.17,.65),(.11,.54),(.22,.75),(.07,.92),(-.12,.86)],L,.34)
        relief([(-.2,.55),(-.11,.31),(.13,.29),(.2,.41),(-.07,.6)],P,.39)
        relief([(.1,.33),(.22,.34),(.36,.61),(.27,.64)],L,.3)

def lamp(b,x,y,z,drop,lit=False):
    if far:return
    with b.at((x,y-drop,z)):
        rod(b,(0,.43,0),(0,drop,0),.029)
        for j in range(max(0,int((drop-.52)/.18))):
            with b.at((0,drop-.1-j*.18,0),(0,90*(j%2),0)):
                wire(b,[(.064*cos(i*pi/4),.112*sin(i*pi/4),0) for i in range(9)],.018,IR,'brushed',4,False)
        turn(b,[(.06,-.53),(.34,-.31),(.34,-.25),(.23,-.2),(.23,.2),(.36,.26),(.36,.31),(.075,.54)],IR,8,'brushed')
        if lit:b.cyl((0,-.2,0),(0,.21,0),.251,layer='paint',tint='ffad48',n=8,emit=.95)
        else:turn(b,[(.249,-.2),(.249,.21)],'70563b',8,'brushed',False)
        for j in range(6):
            a=j*pi/3;X=.26*cos(a);Z=.26*sin(a)
            rod(b,(X,-.26,Z),(X,.28,Z),.034,BR,n=5)

def standard(b):
    """Folded, split cloth with the same pronged diadem as the key below."""
    with b.at((-5.4,9.12,2.27)):
        if far:
            cut(b,[(-.81,0),(.81,0),(.74,-4.38),(-.75,-5.3)],.11,'73362c')
            rod(b,(0,0,-.68),(0,0,.04),.1)
            return
        rod(b,(-1.17,0,0),(1.17,0,0),.074)
        for s in signs:
            rod(b,(s*.91,0,-.7),(s*.91,0,.04),.063)
            rod(b,(s*1.08,0,0),(s*1.31,0,0),.15,BR,end=.012)
        ends=[4.4,4.85,4.65,4.32,5.58,5.29,4.96,4.47,4.69,4.7,3.77,4.17,4.24,4.02,4.28,4.59,4.46]
        def v(i,h,t):
            return [-.84+i*.105-.025*h*h,-h,.083*sin(i*1.77+h*.34)+.04*cos(h*3+i*.28)+.064*h+t]
        for i in range(16):
            strips=lambda j:[0,.19,1.02,1.29+(abs(j-8)%4)*.14,2.04,2.19,2.27,3.59,ends[j]]
            for k,(a,c) in enumerate(zip(strips(i),strips(i)[1:])):
                l,r=strips(i+1)[k:k+2]
                color='b39554' if k==0 or i in(1,14) or (k in(3,5) and 3<=i<13) else pick(['71312a','682829','762e2b'])
                V=[v(j,h,t) for t in (-.019,.019) for j,h in ((i,a),(i+1,l),(i+1,r),(i,c))]
                F=[(0,1,2,3),(4,5,6,7)]
                if k==7:F.append((2,3,7,6))
                if i==0:F.append((0,3,7,4))
                if i==15:F.append((1,2,6,5))
                b.poly(V,F,'fabric',color)

def gate(b):
    for s in signs:
        with b.at((s*5.4,0,0)):
            # Older battered plinth under a later shrine.
            block(b,0,-2,.52,3.45,3.96,D,e=.075,solid=True,taper=.92)
            courses(b,-1.5,1.5,.52,3.28,3.4)
            courses(b,-1.5,1.5,3.58,7,3.35)
            for y in (.58,3.27,6.98):
                block(b,0,y-.14,y+.29,3.57,3.96,P,e=.065,solid=True)
                if not far:
                    block(b,0,y-.29,y-.13,3.25,3.66,D,e=.035)
                    block(b,0,y+.23,y+.43,3.54,3.91,L,e=.035,taper=.91)
            if not far:
                for face in signs:
                    with b.at(r=(0,90-90*face,0)):
                        for j in signs:
                            block(b,j*1.205,.8,3.08,.51,.38,'948975',1.74,.06)
                            block(b,j*1.205,3.58,6.79,.48,.38,'998c76',1.73,.055)
                            rod(b,(j*1.2,.77,1.93),(j*1.2,3.04,1.93),.15,P,S,16)
                            rod(b,(j*1.2,3.6,1.93),(j*1.2,6.76,1.93),.14,P,S,16)
                        for j in (-.44,.44):
                            block(b,j,3.7,5.47,.68,.12,'665e54',1.68)
                            cut(b,[(j-.34,5.45),(j+.34,5.45),(j,6.25)],.14,'615849',1.68)
                            arch(b,j,5.48,.34,.79,.135,.27,1.77,n=4,trim=False)
                            for m in signs:rod(b,(j+m*.406,3.64,1.81),(j+m*.406,5.5,1.81),.08,P,S,8)
                        for j in (-1,0,1):kneeler(b,j*.63,2.37,1.71,.68,-1 if j>0 else 1)
                        block(b,0,2.24,2.39,1.97,.29,P,1.79,.026)
            rows=[(-1.51,1.51),(-1.51,1.51),(-1.51,1.51),(-1.51,1.51),(-1.28,1.5),(-1.48,1.39),(-1.46,.15),(-1.29,-.45)] if s<0 else [(-1.51,1.46),(-1.19,1.52),(.14,1.4)]
            stepped(b,rows,7.27,.595,3.38)
            if not far:
                for m in signs:
                    with b.at(r=(0,90*m,0)):
                        arch(b,0,5.31,.85,1.14,.187,.24,1.56,n=5,trim=False)
                        for q in signs:
                            rod(b,(q*.93,3.55,1.64),(q*.93,5.35,1.64),.123,P,S,12)
                        block(b,0,3.69,5.41,1.66,.128,'827767',1.5)
                        kneeler(b,0,3.95,1.56,1.47,m)
                ivy(b,s*1.29,7.41,2.02,3.65,1.12)
                with b.at(r=(0,180,0)):ivy(b,-s*.68,3.62,1.95,3.12,1.5)
                fern(b,s*1.63,0,2.09,1.2)
        with b.at((s*6.84,0,0),(0,4.25,0),(s,1,1)):
            block(b,4.08,-1.25,.04,8.16,1.55,D,solid=True)
            spans=[8.16,7.51,6.29,5.68,5.17,4.04,3.34,2.13,2.32,1.12,.74] if s<0 else [8.14,7,5.85,4.04,3.44,2.07,1.33,.85]
            stepped(b,[(0,l) for l in spans],.04,.63,1.52)
            if not far:
                run(b,0,spans[4],2.46,.21,1.77,col=P)
                ivy(b,1.44,2.65,.92,2.41)
                fern(b,5.45,.02,.84)
        with b.at((s*4,0,2.37)):
            block(b,0,-.55,.53,1.4,1.47,D,solid=True,e=.06)
            block(b,0,.46,2.47,1.16,1.2,stone(),e=.08,solid=True,taper=.78)
            block(b,0,2.32,2.74,1.22,1.27,P,e=.07,solid=True)
            if not far:
                for j in signs:rod(b,(j*.41,.42,.47),(j*.33,2.4,.41),.125,P,S,12)
                kneeler(b,0,.79,.57,1.18,-s)
    arch(b,0,7.29,3.8,4.32,1.06,2.85,ends=(.81,.105),n=11,solid=True)
    if not far:
        arch(b,0,7.29,3.59,4.07,.25,2.16,ends=(.77,0),trim=False,solid=True)
        lamp(b,-2.77,10.02,.11,2.42)
        ivy(b,-4.58,10.84,1.72,1.97)
    standard(b)
    with b.at((2.39,.64,2.48),(-18,-22,-14)):
        cut(b,[(-1,-.79),(.56,-.79),(.91,-.24),(.58,.22),(.91,1.02),(-1.25,1.02)],1.49,P,e=.095)
        if not far:
            b.colbox((-.15,.08,0),(1.95,1.75,1.48))
            cut(b,[(-.96,-.36),(.56,-.36),(.33,-.14),(-.94,-.14)],.21,D,.8)
            cut(b,[(-.89,-.08),(.37,-.08),(.19,.18),(-.86,.18)],.23,'b38a52',.8)
            for j in (-.76,-.28,.105):
                cut(b,[(j-.1,.14),(j+.11,.14),(j+.15,.49),(j-.06,.76 if j==-.28 else .56)],.23,'c5a369',.8)
    for x,z,k in [(4.96,4.32,1.4),(-10,2.05,1.23),(2.86,3.35,.66)]:
        debris(b,x,0,z,2.16,1.93,21,k)
        fern(b,x-.78,0,z,1.12)
    # Remnants of the projecting hoarding. These pick up the climb where
    # the two wall walks meet the sheer sides of the towers.
    for s,start,n in [(-1,6.97,4),(1,5.08,3)]:
        for j in range(n):
            x=s*[7.33,7.36,6.96,5.69][j];z=[1.22,-.57,-1.79,-1.79][j];y=start+1.09*(j+1)
            block(b,x,y-.47,y,1.27,.79 if j>=2 else 1.07,P,z,.064,True)
            if not far:
                block(b,x-s*.21,y-1.01,y-.46,.74,.74,D,z+.15,.053,taper=1.25)
        if not far:
            # Split runs up a bed, then across a stone and into the joint above.
            with b.at((s*6.84,0,0),(0,4.25,0),(s,1,1)):
                wire(b,[(3.84,.02,.759),(3.53,.67,.766),(3.09,.69,.772),
                        (2.79,1.31,.768),(2.38,1.33,.764),(2.06,1.94,.772)],.031,'50493b','rubble',5)
            for j in range(3):
                with b.at((s*3.9,1.27+j*.65,0),(0,-90*s,0)):
                    block(b,0,0,.19,.87,.13,IR,.04,.018,mat='brushed')
                    rod(b,(-.34,.094,.075),(-.34,.094,.153),.068,BR,n=8)
                    rod(b,(.34,.094,.075),(.34,.094,.153),.068,BR,n=8)
    roots(b,7.83,0,.23,1)
    roots(b,-9.26,0,1,-1)
    out(b,'rn_gate')

def out(b,name):
    global far
    if not far:
        far=True
        with b.far():BUILD[name](b)
        far=False
        count=lambda k:sum(len(d['p']) for ds in k.values() for d in ds)
        p=np.concatenate([d['p'] for ds in b.k.values() for d in ds]).reshape(-1,3)
        print(name,'bounds',p.min(0).round(2),p.max(0).round(2),'near',count(b.k)+count(b.detv),'far',count(b.farv),'collision',len(b.col),flush=True)
        patina(b)
        if 'check' in ARGS:verify(b,name)
        cap={'rn_chapel':45000,'rn_arcade':24000}.get(name,22000)
        assert count(b.k)+count(b.detv)<=cap and 300<=count(b.farv)<=1600,name
        if 'count' not in ARGS:
            b.even();b.save(name,4 if name.startswith('aq') else 2.8,5 if 'draft' in ARGS else 18)

def review(name,iteration):
    """Use preview.py's colour/AO shader and Cycles settings at measured distances.
    Top: context. Middle and bottom: eye and distant LOD by day and moonlight.
    The supplied preview shader treats atlas leaves as opaque, so mask them
    with a simple tapered silhouette for this lighting check."""
    import runpy
    from mathutils import Vector
    argv=sys.argv
    sys.argv=['preview.py','--']
    env=runpy.run_path(str(HERE/'preview.py'))
    sys.argv=argv
    scene=env['S'];opt=env['opt']
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    joined=name=='aq_join'
    instances=[('aq_full',0),('aq_full',18),('aq_stub',36),('aq_pier',54)] if joined else [(name,0)]
    for asset,offset in instances:
        bpy.ops.import_scene.gltf(filepath=str(HERE.parent/'game'/'models'/(asset+'.glb')))
        for obj in bpy.context.selected_objects:obj.location.x+=offset
    meshes=[o for o in bpy.data.objects if o.type=='MESH']
    for o in meshes:
        if o.name.startswith('col'):o.hide_render=True;continue
        opt['_col']=o.data.color_attributes[0].name
        opt['_uv']=o.data.uv_layers[1].name
        for slot in o.material_slots:
            leaf=slot.material.name.split('.')[0]=='l'
            m=env['material']('proof')
            slot.material=m
            if leaf:
                nt=m.node_tree
                bs=nt.nodes['Principled BSDF']
                sep=nt.nodes.new('ShaderNodeSeparateXYZ')
                nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['UV'],sep.inputs[0])
                def calc(op,a,b):
                    v=nt.nodes.new('ShaderNodeMath');v.operation=op
                    for i,val in enumerate([a,b]):
                        if isinstance(val,(float,int)):v.inputs[i].default_value=val
                        else:nt.links.new(val,v.inputs[i])
                    return v.outputs[0]
                du=calc('SUBTRACT',calc('FRACT',calc('MULTIPLY',sep.outputs[0],8),0),.5)
                dv=calc('SUBTRACT',sep.outputs[1],.5)
                alpha=calc('LESS_THAN',calc('ADD',calc('MULTIPLY',du,du),calc('MULTIPLY',dv,dv)),.23)
                nt.links.new(alpha,bs.inputs['Alpha'])
    aq=name.startswith('aq');tower=name=='rn_tower'
    chapel=name=='rn_chapel';arcade=name=='rn_arcade'
    cx={'aq_full':8,'aq_stub':3,'aq_pier':1}.get(name,0)
    cy=13 if aq else 9 if tower else 5.3
    bpy.ops.mesh.primitive_plane_add(size=500,location=(0,0,-.04))
    g=bpy.context.object;gm=bpy.data.materials.new('ground');gm.use_nodes=True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.103,.111,.074,1);g.data.materials.append(gm)
    world=bpy.data.worlds.new('dusk');scene.world=world;world.use_nodes=True
    bg=world.node_tree.nodes['Background']
    def light(kind,p,power,color):
        data=bpy.data.lights.new(kind,kind);data.energy=power;data.color=color
        obj=bpy.data.objects.new(kind,data);scene.collection.objects.link(obj);obj.location=p
        return data,obj
    sun,ob=light('SUN',(0,0,0),4,(1,.88,.69))
    ob.rotation_euler=(.92,0,-.76);sun.angle=.07
    if chapel:
        for p in [(0,10.6,2.42),(0,13.14,2.48)]:light('POINT',p,125,(1,.44,.11))[0].shadow_soft_size=.58
    cam=bpy.data.cameras.new('proof');co=bpy.data.objects.new('proof',cam);scene.collection.objects.link(co);scene.camera=co
    scene.render.threads_mode='AUTO';scene.cycles.samples=4 if iteration<3 else 8
    scene.cycles.max_bounces=2
    W=400 if iteration<3 else 560
    H=int(W*.7)
    sheet=np.zeros((3*H,2*W,4),dtype='f')
    def shot(row,side,eye,aim,lens,night=False,distant=False):
        for o in meshes:o.hide_render=o.name.split('.')[0] not in (['far'] if distant else ['mesh','det'])
        sun.energy=.54 if night else 4.1
        sun.color=(.53,.68,1) if night else (1,.89,.71)
        bg.inputs[0].default_value=(.072,.11,.25,1) if night else (.46,.6,.82,1)
        bg.inputs[1].default_value=.44 if night else .73
        co.location=eye;cam.lens=lens
        co.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        width=W if side>=0 else 2*W
        scene.render.resolution_x=width;scene.render.resolution_y=H;scene.render.resolution_percentage=100
        scene.render.image_settings.file_format='OPEN_EXR'
        tmp=HERE.parent/'pictures'/'proof.exr'
        scene.render.filepath=str(tmp)
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(str(tmp))
        i=max(0,side)*W
        sheet[row*H:(row+1)*H,i:i+width]=np.array(im.pixels[:]).reshape(H,width,4)
        bpy.data.images.remove(im);tmp.unlink()
    aim=(cx,0,cy)
    pos=(9,-32,13)
    lens=23
    if chapel:pos=(26,-32,21);lens=22
    if aq:pos=(cx+22,-49,26);lens=14
    if tower:pos=(-30,28,19);lens=17
    if iteration==2:
        pos=(-pos[0]+2*cx,-pos[1],pos[2]+4)
        if tower:pos=(14,-37,15)
    if iteration==3 and chapel:pos=(1.41,-11.7,4.1);aim=(0,5.5,4.3);lens=18
    if iteration==3 and aq:
        pos=(cx+18,-60,26);aim=(cx,0,15.5);lens=19
        if name=='aq_pier':pos=(16,-30,16);aim=(0,0,9);lens=18
    if iteration==3 and arcade:lens=21
    if iteration==3 and tower:pos=(-27,24,18);aim=(0,0,10.8);lens=16
    if joined:
        pos=(53,-76,33);aim=(25,0,15.3);lens=26;cx=26
    shot(2,-1,pos,aim,lens)
    eye=(0,-8,1.65);focus=(0,0,5.2);near=15
    if tower:eye=(-3.4,7.24,1.65);focus=(0,0,6.6);near=13
    if aq:eye=(cx,-8,1.65);focus=(cx,0,13);near=12
    if aq and iteration==3:eye=(-3.9,-7,1.65);focus=(0,0,7);near=13
    if arcade:eye=(-10,-8,1.75);focus=(-10,0,6.2)
    if chapel:eye=(0,3.2,1.8);focus=(0,11.2,2.6);near=24
    if iteration==2:
        if chapel:eye=(0,-20.5,1.65);focus=(0,-12.5,6);near=15
        elif aq and name!='aq_pier':eye=(1,-8,31.55);focus=(1,0,28.4);near=20
        elif arcade:eye=(9,-8,1.7);focus=(9,0,2)
        elif tower:eye=(0,-8,1.7);focus=(0,0,5)
        else:eye=(cx,8,1.7)
    if joined:eye=(10,-.63,32.98);focus=(18,0,31.4);near=24
    for night in (0,1):
        shot(1,night,eye,focus,near,night)
        shot(0,night,(-55,106.66,1.65) if tower else (cx+33,-115.37,1.65),(cx,0,cy),48 if joined else 61 if aq else 80,night,True)
    im=bpy.data.images.new('proof',2*W,3*H,float_buffer=True)
    im.pixels.foreach_set(sheet.ravel())
    scene.render.image_settings.file_format='PNG'
    im.save_render(str(HERE.parent/'pictures'/f'{name}_round{iteration}.png'),scene=scene)
    bpy.data.images.remove(im)

def column(b,x,z,base,top,r,broken=False):
    with b.at((x,base,z),k=r):
        H=(top-base)/r
        if far:
            rod(b,(0,0,0),(0,H,0),1.16,'b6aa91',S,7)
            if not broken:block(b,0,H-1.1,H,3.38,3.38,P)
            return
        b.colbox((0,H/2,0),(2.29,H,2.29))
        block(b,0,-.12,.57,3.32,3.32,D,e=.11,solid=True)
        block(b,0,.5,.88,3.15,3.15,P,e=.09,taper=.87)
        h=H if broken else H-1.52
        turn(b,[(1.4,.85),(1.35,1.09),(1,1.31),(.94,h)],'a69a84',cap=broken)
        for j in range(6):
            a=pi*j/3
            with b.at((.94*sin(a),0,.94*cos(a))):
                rod(b,(0,1.12,0),(0,h,0),.29,P,S,10,end=.24,cap=broken)
        if broken:
            b.rock((0,H-.11,.22),(1.06,.48,.92),'rubble',D,1);return
        turn(b,[(1.33,h-.21),(1.33,h), (1.16,h+.08),(1.62,H-.39)],'b8a889',16,cap=False)
        for j in range(8):
            with b.at(r=(0,45*j,0)):
                cut(b,[(-.41,H-.43),(0,h+.04),(.41,H-.43),(0,H-.29)],.43,L,1.42,0 if economical else .046)
        block(b,0,H-.45,H,3.54,3.54,L,e=.095,solid=True)

def window(b,length,sill,spring,w,rise,height,d,broken=0):
    # Local X along wall. The heads and spandrels bridge the opening.
    half=length/2
    courses(b,-half,half,.13,sill,d)
    outer=w+.215
    for s in signs:
        a,c=sorted([s*outer,s*half])
        top=height if not broken else (height if s<0 else spring-.26)
        courses(b,a,c,sill,top,d)
        block(b,s*(w+.109),sill,min(spring,top),.235,d+.18,P,e=.04,solid=True)
        if not far:
            for f in signs:rod(b,(s*(w+.045),sill,f*d*.58),(s*(w+.045),min(spring,top),f*d*.58),.08,L,S,8)
    if not far:block(b,0,sill-.21,sill,2*w+.98,d+.49,P,e=.045)
    arch(b,0,spring,w,rise,.215,d+.2,ends=(.44,0) if broken else (1,1),fill=None if broken else height,n=5,solid=True)
    if not broken:
        run(b,-half,half,height,.25,d+.29,col=P)
        if not far and w>.6:
            wheel(b,0,spring+.36,0,.245,.094,.21,14)
            for s in signs:arch(b,s*w*.49,spring-.46,w*.46,.55,.088,.25,n=4,trim=False)

def rose(b):
    with b.at((0,8.8,12.5)):
        R=2.31
        n=12 if far else 32
        for i in range(n):
            def pt(j,outer):
                c=cos(2*pi*j/n);s=sin(2*pi*j/n)
                k=R/max(abs(c),abs(s)) if outer else 1.89
                return c*k,s*k
            cut(b,[pt(i,0),pt(i+1,0),pt(i+1,1),pt(i,1)],1.2,stone(),0,0)
        wheel(b,0,0,0,1.58,.34,1.62,n,L)
        if far:return
        for f in signs:
            wire(b,[(1.79*cos(i*pi/20),1.79*sin(i*pi/20),f*.81) for i in range(41)],.09,P,n=7,cap=False)
        for s in signs:
            b.colbox((s*1.96,0,0),(.71,4.6,1.21))
            b.colbox((0,s*1.96,0),(3.22,.73,1.21))
        wheel(b,0,0,0,.315,.13,.39,20,L)
        for j in range(10):
            with b.at(r=(0,0,j*36)):
                if j in (2,3,4,5):
                    wheel(b,0,1.092,0,.234,.101,.33,14)
                    for s in signs:wire(b,[(s*.08,.36,0),(s*.318,1.03,0),(s*.49,1.56,0)],.077,P,n=7)
                else:rod(b,(0,1.61,0),(0,u(1.24,1.54),0),.086,P,S,8)

def altar(b):
    block(b,0,.15,.44,3.58,1.53,D,-11.2,.055,True)
    block(b,0,.42,1.51,3.12,1.19,SL,-11.2,.075,True)
    block(b,0,1.45,1.74,3.76,1.63,L,-11.2,.046,True)
    block(b,0,.13,.94,1.86,1.91,D,-14,.055,True)
    if far:
        rod(b,(0,.88,-14),(0,4.48,-14),.57,P,S,7);return
    for i in range(-2,3):kneeler(b,.61*i,.54,-10.59,.84,-1 if i>0 else 1)
    for i in range(18):
        x=(i%9-4)*.37+u(-.06,.06);z=-11.12-.48*(i//9)+u(-.11,.14)
        h=u(.12,.39)
        rod(b,(x,1.74,z),(x,1.74+h,z),u(.047,.079),'e5cb95','plaster',9)
        with b.detail():
            b.loft([((x,1.74+h,z),.026,.026),((x,1.78+h,z),.044,.044),((x+.019,1.92+h,z),.002,.002)],'paint','ffae48',6,emit=1)
    # Lantern bearer. A single halo is braced into the folds of the mantle.
    with b.at((0,0,-14)):
        turn(b,[(.98,.93),(.85,1.16),(.74,1.25),(.58,2.38),(.65,3.19),(.37,3.78)],'897f70')
        for j in range(11):
            a=j*2*pi/11
            wire(b,[(r*sin(a),y,r*cos(a)) for r,y in [(.79,1.1),(.55,2.32),(.56,3.18),(.32,3.71)]],.091,P,n=6)
        wheel(b,0,3.84,-.28,.78,.123,.23,30,BR)
        b.loft([((0,3.5,.05),.41,.44),((0,3.92,.19),.43,.43),((0,4.31,.16),.29,.31),((0,4.59,-.11),.015,.015)],S,P,18)
        b.rock((0,3.86,.548),(.271,.387,.137),S,'423c34',2)
        for s in signs:
            wire(b,[(s*.42,3.35,.11),(s*.69,2.91,.37),(s*.3,3.06,.81),(0,3.09,.86)],.177,P,n=12)
        lamp(b,0,3.19,.86,.72,True)
    for key,p in [('lantern',(0,2.47,-13.14)),('warm',(0,2.4,-10.6)),('fire',(0,2.2,-11.0))]:b.mark(key,p)

def chapel(b):
    if far:
        distant_chapel(b)
        return
    block(b,0,-1.35,.15,12.6,26.2,'948f80',solid=True,mat='flags')
    # The polygonal sanctuary needs its own floor behind the original slab.
    for i in range(4):
        block(b,0,-1.33,.15,[11,10,8.8,6.5][i],1.02,'948f80',-13.48-i,solid=True,mat='flags')
    with b.at((0,0,12.5)):
        for s in signs:
            with b.at(k=(s,1,1)):
                courses(b,1.95,5.62,.14,5.01 if s<0 else 2.05,1.2)
                courses(b,1.5,1.95,.15,3.47,1.43)
                if s>0:stepped(b,[(1.95,4.39),(1.95,3.62),(1.95,3.18),(1.95,2.79),(1.95,2.47)],2.05,.592,1.2)
                stepped(b,[(1.95,4.89),(1.95,4.73),(1.95,4.16)] if s<0 else [(1.95,2.66)]*3,5.01,.495,1.2)
                if not far:
                    for k in range(3):
                        rod(b,(1.53+k*.19,.15,.8+k*.12),(1.53+k*.19,3.48,.8+k*.12),.115,P,S,12)
                    block(b,1.81,3.26,3.51,1,2.31,L,e=.04)
                    ivy(b,2.59,5.29,.63,3,1.14)
        arch(b,0,3.46,1.5,1.97,.45,1.58,fill=6.49,solid=True)
        if not far:
            arch(b,0,3.46,1.95,2.51,.19,.46,.92,n=7,trim=False)
        # Leave the circular aperture clear of the west gable.
        courses(b,-3.22,-2.301,6.49,11.11,1.2)
        stepped(b,[(-3.99,-3.22),(-4.13,-3.22),(-3.87,-3.22),(-3.61,-3.22)],6.49,.66,1.2)
        stepped(b,[(-3.08,2.21),(-2.49,1.03),(-1.89,.06),(-1.68,-.84)],11.11,.49,1.2)
    rose(b)
    for s in signs:
        with b.at((5.6*s,0,0),(0,-90,0)):
            for i,Z in enumerate([-8.3,-3.3,1.8,7]):
                with b.at((Z,0,0)):
                    if i==2 and s>0:
                        stepped(b,[(-2.6,2.6),(-2.6,2.6),(-2.6,2.36),(-2.6,-.81)],.14,.59,1)
                    else:
                        window(b,[5,5,5.2,5.2][i],1.7,4.2 if i!=3 or s<0 else 3.6,.75,1.44,6.41 if (s<0 and i>0 or s>0 and i<2) else 5.31,1,i==0 and s<0 or i==3 and s>0)
            courses(b,-12.55,-10.8,.14,2.13,1.)
            stepped(b,[(9.6,12.52)]*6+[(9.6,11.12),(9.6,10.46)],.14,.68,1.)
        for i,z in enumerate([-10.8,-5.8,-.8,4.4,9.6]):
            h=([5.4,6.62,6.94,7.25,7.18] if s<0 else [7.1,6.83,3.08,1.7,4.54])[i]
            with b.at((s*6.41,0,z),(0,90*s,0)):
                block(b,0,-.34,h*.62,1.21,1.43,D,e=.067,solid=True,taper=.85)
                block(b,0,h*.62-.22,h*.62+.22,1.23,1.53,P,e=.07,solid=True,taper=.78)
                block(b,0,h*.62,h,.88,1.02,stone(),-.2,.04,True)
                if not far:
                    block(b,0,h-.21,h+.2,1.04,1.35,L,-.19,.06,taper=.68)
                    if i%2==0:ivy(b,0,h*.62,.72,h*.54)
                    fern(b,.39,0,.61,.61)
    for i in range(7):
        def apse(j):return np.array((5.6*cos(pi*j/7),-12.5-4.48*sin(pi*j/7)))
        a,c=apse(i),apse(i+1);x,z=(a+c)/2
        with b.at((x,0,z),(0,degrees(atan2(a[1]-c[1],c[0]-a[0])),0)):
            length=np.linalg.norm(c-a)+.2
            if 2<=i<=4:window(b,length,2,5.16,.49,1.32,7.37+.54*(i==3),.94)
            else:courses(b,-length/2,length/2,.14,[2.31,4.54,0,0,0,3.68,2.1][i],.96)
    for i,z in enumerate([-8.4,-3.4,1.6,6.8]):
        for s in signs:
            broken=(i,s) in [(2,1),(1,1),(3,-1)]
            column(b,s*2.9,z,.15,2.41 if broken else 6.61,.42,broken)
        arch(b,0,6.59,2.68,3.57,.46,.62,z,[(1,1),(.68,0),(.26,0),(0,.67)][i],n=9,solid=True)
        if not far and i==0:lamp(b,0,10.29,z,2.83)
    altar(b)
    if not far:
        for s in signs:
            for i in range(10):
                block(b,s*1.04,.148,.179,.154,1.93,'b3986b',-8+i*2,mat='flags')
        for i in range(5):
            with b.at(((-1)**i*1.77,.15,-4.5+i*2.3),(0,u(-8,8),0)):
                block(b,0,.44,.56,1.79,.47,'8b6847',e=.03,solid=True,mat='planks')
                block(b,0,.59,.93,1.75,.108,'73533d',.21,.025,True,'planks')
                for s in signs:
                    block(b,s*.76,0,.46,.14,.45,'614735',solid=True,mat='planks')
                    block(b,s*.76,.52,1.02,.13,.13,'584432',.18,mat='planks')
        for s,z in [(1,5.18),(-1,5.84)]:
            with b.at((5.08*s,.44,z),(-90,0,0),(s,1,1)):
                for j in range(6):
                    x,y=arc(2.91,3.85,.86*(j+.5)/6,-1)
                    b.colbox((x,y,0),(.52,.69,.58))
                arch(b,0,0,2.68,3.57,.46,.58,ends=(.86,0),n=7)
        for x,z in [(5.96,2.4),(5.61,14.66),(-3.8,-13.8)]:
            debris(b,x,.15 if z<12 else 0,z,2.44,3.2,21,1.13)
            fern(b,x-1,.15,z)
    roots(b,-3.09,.15,-7.98,-1)
    out(b,'rn_chapel')

def tower(b):
    # Continuous angles measured from +X towards +Z. The missing sector opens
    # onto the avalanche. Cross joints wander a little from course to course.
    da=2*pi/32
    def sector(a,c,y,h,inner,outer,tint,bevel=0,solid=True,mat=S):
        mid=(a+c)/2;A=(c-a)/2
        with b.at(r=(0,90-degrees(mid),0)):
            w=sin(A);r=cos(A)
            if bevel and not far:
                # Radial cross section swept between the two bed lines
                prof=[(inner,y),(outer-bevel,y),(outer,y+bevel),(outer,y+h-bevel),(outer-bevel,y+h),(inner,y+h)]
                V=[(s*w*R,Y,r*R) for s in signs for R,Y in prof]
                b.poly(V,[tuple(range(6)),tuple(range(6,12))]+[(j,(j+1)%6,(j+1)%6+6,j+6) for j in range(6)],mat,tint)
            else:b.prism([(-w*inner,r*inner),(w*inner,r*inner),(w*outer,r*outer),(-w*outer,r*outer)],y,y+h,mat,tint)
            if solid and not far:
                b.colbox((0,y+h*.5,r*(outer+inner)/2),((inner+outer)*w*1.05,h,(outer-inner)*r))
    def ring(y,h,r,first,last,inner=4.02,n=32):
        for i in range(first,last):
            sector(i*da,(i+1)*da,y,h,inner,r,P,.065,False)
    if far:
        for i in range(16):
            a=i*2*da
            sector(a,a+2*da,-2,3.02,3.88,6.12,D)
            if i in (10,11,12):continue
            height=[16,20,20,21,20,18,17,15,11,7,0,0,0,6,11,14][i]
            if i in (3,4):sector(a,a+da*2,3.42,height-3.42,4,5.18,'aea18d')
            else:sector(a,a+2*da,.93,height-.93,4,5.18,'aea18d')
            for level in (4.84,10.26,16.1):
                if height>level:sector(a,a+2*da,level,.42,4,5.56,L)
        for k in range(19):
            a=1.87+k*.98
            sector(a,a+1,.25+k*.952,.52,2.25,4.21,D)
        out(b,'rn_tower');return
    rod(b,(0,-1.9,0),(0,.32,0),4.18,'928b77','flags',32)
    for i in range(6):
        with b.at(r=(0,30*i,0)):b.colbox((0,-.48,0),(8.12,1.6,2.11))
    for i in range(32):
        a=i*da
        sector(a,a+da,-2,2.32,3.86,6.19,stone(True),.105)
        if i not in [7,8]:
            sector(a,a+da,.32,.47,3.99,5.88,P,.135)
            sector(a,a+da,.79,.47,4,5.54,stone(),.092)
    h=.755
    for j in range(27):
        y=1.25+h*j
        left=-5.97+(.21*max(0,j-5))+.42*sin(j*1.75)
        right=20.91-.39*max(0,j-6)+.36*sin(j*1.32)
        if j>20:left+=.84*(j-20);right-=.62*(j-20)
        if j==26:left=4.2;right=7.42
        boundaries=[left]+[i+.48*(j%2) for i in range(-7,22) if left+.53<i+.48*(j%2)<right-.5]+[right]
        for hole in ([8] if j<=2 else [0,16] if j in (5,6,7,13,14,15) else [5] if j in (20,21,22) else []):
            if left<hole-1 and right>hole+1:
                width=1 if hole==8 else .62
                boundaries=[v for v in boundaries if abs(v-hole)>width+.38]+[hole-width,hole+width]
                boundaries.sort()
                boundaries=[v for v in boundaries if v<hole-width+.01 or v>hole+width-.01]
        for i,(a,c) in enumerate(zip(boundaries,boundaries[1:])):
            if j<=2 and a==7 or abs(c-a-1.24)<.001 and (a+c)/2 in (0,5,16):continue
            end=i==0 or i==len(boundaries)-2
            sector(a*da,c*da,y,h,4.03,5.14+u(-.035,.032),stone(j==0),.052 if j<14 or end else 0)
            if end and j%2:
                t=da*(a+.23 if i==0 else c-.23)
                b.rock((4.58*cos(t),y+h,4.58*sin(t)),(.54,.26,.48),'rubble',D,1)
    for y,start,end in [(4.84,-5,20),(10.26,-4,18),(16.1,0,15)]:
        ring(y,.37,5.51,start,end,4.92)
    for i,j in [(0,5),(16,5),(0,13),(16,13),(5,20),(8,0)]:
        with b.at(r=(0,90-degrees(i*da),0)):
            y=1.25+j*h
            arch(b,0,y+1.79,.8 if i==8 else .48,.68,.235,.47,5.13,n=4,trim=False)
            for s in signs:
                block(b,s*(.92 if i==8 else .585),.32 if i==8 else y,y+1.8,.24,.41,P,5.14,.03)
    # Box treads overlap at the centre line. A corbelled inner stringer
    # bridges the three places where the outside wall has sheared off.
    for k in range(56):
        a=1.9+k*.33;y=.32+(k+1)*.32
        sector(a-.17,a+.17,y-.355,.355,2.25,4.34,stone(),.038,False,'flags')
        sector(a-.169,a+.169,y-.68,.34,2.36,2.82,D,0,False)
        with b.at(r=(0,90-degrees(a),0)):
            b.colbox((0,y-.22,3.22),(1.34,.44,2.04))
    for i in range(5):
        a=1.36+.245*i
        sector(a-.128,a+.128,17.67,.57,1.54,4.23,P,.053)
    for j in [0,4,10,15]:
        with b.at(r=(0,90-degrees(j*da),0)):
            ivy(b,.21,5.22,5.53,4.31,1.72)
            fern(b,.1,.37,5.63,.96)
    debris(b,-3.22,0,-7.61,3.7,4.14,44,1.65)
    for j in (4,6,8,10):
        with b.at(r=(0,90-degrees(j*da),0)):
            arch(b,0,8.67,.77,1.12,.173,.44,5.11,n=4,trim=False)
            for s in signs:rod(b,(s*.84,5.16,5.13),(s*.84,8.69,5.13),.129,P,S,10)
    for i in range(5):
        t=1.17+i*.163
        b.rock((4.51*cos(t),21.53 if i<2 else 20.86,4.51*sin(t)),(.55,.34,.59),'rubble',stone(True),1)
    b.mark('fire',(0,.9,0))
    out(b,'rn_tower')

def arcade(b):
    block(b,0,-1.3,.1,31,4.6,D,solid=True,mat='flags')
    for i,x in enumerate(range(-15,16,6)):
        column(b,x,0,.1,[8.39,8.39,8.39,8.39,3.19,1.76][i],.66,i>3)
    for i,x in enumerate([-12,-6,0]):
        with b.at((x,8.38,0)):
            fallen=i==2
            arch(b,0,0,2.58,3.95,.44,1.49,ends=(.71,0) if fallen else (1,1),n=11,fill=None if fallen else 4.48,solid=True)
            if fallen:continue
            block(b,0,4.45,5.28,6,1.34,D,solid=True)
            block(b,0,5.29,5.7,6,1.91,L,e=.073,solid=True)
            if not far:
                run(b,-3,3,4.29,.24,1.79,col=P)
                block(b,0,5.17,5.41,6,1.61,P,e=.035)
                for s in signs:
                    for j in range(7):
                        kneeler(b,-2.55+.85*j,4.52,.678,.74,-1 if j>=4 else 1) if s==1 else None
                    # The pendant carries the twin cusped heads
                    arch(b,s*1.27,.08,1.21,1.95,.17,.61,n=7,trim=False)
                    for f in signs:
                        arch(b,s*1.27+f*.58,.56,.55,.62,.11,.43,n=4,trim=False)
                wheel(b,0,2.57,0,.69,.2,.69,24)
                rod(b,(0,.04,0),(0,1.82,0),.079,P,S,10)
                for j in range(4):
                    t=j*pi/2+.785
                    wheel(b,.402*cos(t),2.57+.402*sin(t),0,.197,.091,.42,12)
                turn(b,[(.04,-.65),(.29,-.32),(.19,-.04),(.112,.16)],P,12)
                if i==0:lamp(b,0,-.51,0,2.06)
                ivy(b,-1.98 if i==0 else 2.91,5.71,.97,3.64,1.24)
    if not far:
        arch(b,0,8.38,2.58,3.95,.44,1.49,ends=(0,.24),n=11,solid=True)
        # Fallen east bay, its paired runs of wedge stones still legible
        # on the ground on either side of the paving.
        for s in signs:
            for j in range(6):
                x,z=arc(2.82,4.16,(j+.5)/6,s)
                b.colbox((6+x,.65,-z-.12),(.73,1.14,.89))
            with b.at((6,.65,-.12),(-90,0,0)):
                arch(b,0,0,2.58,3.95,.48,1.19,ends=(1,0) if s<0 else (0,.94),n=9,trim=False)
        with b.at((9.6,.59,3.52),(0,11,0)):
            for j in range(4):
                rod(b,(1.84*j,0,0),(1.84*j+1.77,0,0),.63,stone(),S,24,end=.59)
                b.colbox((j*1.84+.87,0,0),(1.75,1.15,1.11))
        for x,z in [(-14,1.63),(-3,-1.08),(7.71,-1.66),(13,2.11)]:
            debris(b,x,.1,z,1.55,1.76,14,.99)
            fern(b,x,.11,z)
        for x in (-15,-9,-3):
            roots(b,x,.11,.74,1)
        with b.at((9.6,.59,3.52),(0,11,0)):
            for j in range(4):
                for i in range(6):
                    y,z=.58*cos(i*pi/3),.58*sin(i*pi/3)
                    rod(b,(1.84*j-.02,y,z),(1.84*j+1.79,y,z),.136,P,S,9)
        debris(b,11.22,.07,2.67,2.93,1.02,28,1.12)
        for j in range(-2,3):
            block(b,j*6,.095,.119,5.9,.13,'a68859',-1.67,mat='flags')
        for j in range(6):
            with b.at((3.62+j*.79,.23,-1.57+u(-.32,.32)),(0,j*12,0)):
                cut(b,[(-.32,-.31),(.29,-.23),(.17,.29),(-.22,.36)],.56,P,e=.054)
    else:
        for x in (-12,-6):
            wheel(b,x,10.96,0,.57,.33,.58,8)
            arch(b,x-1.25,8.4,1.24,1.95,.24,.6)
            arch(b,x+1.25,8.4,1.24,1.95,.24,.6)
        block(b,13,.06,1.05,6.98,1.24,P,3.12)
    out(b,'rn_arcade')

def aqueduct(b,kind):
    full=kind==0;stub=kind==1; lone=kind==2
    def shaft(y,Y,w,d,w2,d2):
        if far:
            block(b,0,y,Y,w,d,'a99d87',taper=w2/w);return
        # Ring courses. Leave a squared recess in every fourth lift for
        # the scaffold poles. The back of the socket is in shadow.
        count=round((Y-y)/1.12)
        h=(Y-y)/count
        for j in range(count):
            t=j/count;a=y+h*j
            W=w+(w2-w)*t;D0=d+(d2-d)*t
            block(b,0,a,a+h,W-.35,D0-.32,stone(a<1),e=.06,solid=True)
            for s in signs:
                with b.at(r=(0,90-90*s,0)):
                    if j%4!=1 or a<-3:run(b,-W/2,W/2,a,h,.5,D0*.5-.229,size=1.8,solid=False)
                    else:
                        for f in signs:
                            X=f*W*.28
                            block(b,X,a+.32,a+.7,.41,.065,'443f35',D0/2-.16)
                            run(b,X-.215,X+.215,a,.32,.47,D0/2-.206,solid=False)
                            run(b,X-.215,X+.215,a+.7,h-.7,.47,D0/2-.206,solid=False)
                            l,r=sorted((X+.215*f,W*.5*f))
                            run(b,l,r,a,h,.48,D0/2-.214,solid=False)
                        run(b,-W*.28+.215,W*.28-.215,a,h,.48,D0/2-.214,solid=False)
                with b.at(r=(0,90*s,0)):
                    run(b,-D0/2+.45,D0/2-.45,a,h,.38,W/2-.177,size=2.14,solid=False)
    block(b,0,-26,-4.52,4.5,5.5,D,e=.09,solid=True,mat='ashlar',taper=.97)
    shaft(-4.54,2,4.38,5.42,4.16,5.03)
    shaft(2,12,3.94,4.8,3.62,4.46)
    shaft(12,17 if lone else 22.5,3.56,4.34,3.31,4.03)
    for y,w,d in [(2,5.2,6.2),(12,4.588,5.452),(17 if lone else 22.5,4.084,4.836)]:
        block(b,0,y-.25,y+.25,w,d,P,e=.065,solid=True)
        if not far:
            block(b,0,y-.65,y-.21,w*.81,d*.81,D,e=.044,taper=1.17)
            if y!=22.5:block(b,0,y+.24,y+.44,w*.97,d*.97,L,e=.043,taper=.84)
            for s in signs:
                with b.at(r=(0,90-90*s,0)):
                    for i in range(5):
                        x=(-.28+i*.135)*w
                        cut(b,[(x-.11,y-.58),(x+.14,y-.58),(x+u(-.11,.11),y-u(1.39,3.9))],.117,pick([P,'c4bda5','aea994']),d*.404,.014)
                    ivy(b,-w*.22,y+.2,d*.5,min(3.8,y+1.4),1.74)
                    fern(b,w*.26,y+.27,d*.406,.73)
    if lone:
        if far:
            for x,z in [(2,4),(7,3),(-2,2)]:
                block(b,x,-.55,1,2,2,D,z)
            for y in (3,7,10,13,16):block(b,0,y,y+.21,3.97,4.84,P)
            for s in signs:block(b,1.46*s,2.13,11.61,.58,5.03,D)
        stepped(b,[(-1.76,1.65),(-1.54,.5),(-1.32,-.44)],17.24,.565,3.41)
        debris(b,3.7,-.27,3.29,6.45,5.66,41,2.38)
        for x,z in [(-2.79,3.7),(4.1,9.02),(9.55,2.67)]:
            with b.at((x,.06,z),(12,34,15)):block(b,0,-.85,1.01,2,1.86,stone(),e=.11,solid=True)
    else:
        # Two half spandrels meet on the legacy 3.6 metre section.
        for side in range(2 if full else 1):
            block(b,.39 if side==0 else 17.61,22.5,29.4,.78,3.6,'a39b89',solid=True,mat='ashlar')
        if full:
            for x in (3.17,14.83):
                block(b,x,16.65,20.57,.69,3.04,stone(),solid=True)
        else:
            stepped(b,[(.14,2.84),(.1,2.34),(.06,1.94)],16.4,.79,3.91)
        for y,h,w,t,d in [(12.12,7.19,7.14,1.02,4.23),(22.6,4.89,7.34,.89,3.95)]:
            upper=y>20
            ends=(1,1) if full else ((.84,0) if upper else (.44,0))
            arch(b,9,y,w,h,t,d,n=16,ends=ends,fill=29.4 if upper else None,solid=True)
            if not far:
                for s in signs:
                    with b.at((9,y,s*d*.51),(0,90-90*s,0)):
                        for m in signs:
                            f=ends[0 if s*m<0 else 1]
                            if f:
                                wire(b,[(*arc(w+t*1.02,h+1.19*t,f*i/16,m),0) for i in range(17)],.165,P,n=8)
                        if full:
                            cut(b,[(-.39,h-.11),(.39,h-.11),(.6,h+1.34),(-.6,h+1.34)],.48,P,e=.05)
                            kneeler(b,0,h+.043,.257,1.14)
            if not upper and full:
                block(b,9,20.44,21.07,14.9,3.62,SL,solid=True)
                run(b,1.66,16.34,21.07,.46,4.08,col=P)
        end=18 if full else 8.28
        # Keep the legacy cover and flanks at each join. Along the reach
        # the two coping stones rise above a worn, shallow race.
        block(b,end/2,29.4,29.9,end,3.7,D,solid=True)
        for s in signs:
            block(b,end/2-.1,29.4,31.3,end,.5,'a79e89',1.65*s,.046,True,mat='ashlar')
        block(b,.42,31.25,31.55,.84,4.3,P,solid=True)
        if full:block(b,17.58,31.25,31.55,.84,4.3,P,solid=True)
        length=end-.84*(1+full)
        block(b,.84+length/2,31.05,31.28,length,3.51,SL,solid=True,mat='flags')
        for s in signs:run(b,.84,.84+length,31.25,.3,.81,s*1.745,size=1.84,col=P)
        if not far:
            for x in np.arange(1,end-.55,1.48):
                for s in signs:
                    block(b,x,29.12,29.51,.45,.56,P,s*1.89,.036,taper=1.24)
            for s in signs:
                ivy(b,2.62,31.5,s*2.16,4.23,1.94)
                fern(b,2.21,31.54,s*1.8,1.52)
        if stub:
            stepped(b,[(6.33,9.45),(6.1,9.16),(6.54,8.68)],28.09,.56,3.2)
    if not far:
        for s in signs:
            with b.at(r=(0,90-90*s,0)):
                for j in signs:
                    block(b,1.51*j,2.36,11.7,.51,.54,'958870',2.2,.057,taper=.79)
                    block(b,1.51*j,4.29,4.55,.6,.69,L,2.18,.04)
                    block(b,1.51*j,9.47,9.87,.59,.65,P,2.14,.04)
                arch(b,0,8.81,1.36,2.14,.26,.39,2.31,n=7,trim=False)
                if lone:
                    roots(b,-.83,0,2.27,1)
                    for j in range(3):kneeler(b,(j-1)*.91,15.21,2.16,1.07,s)
                    block(b,0,14.99,15.23,3.38,.55,P,2.13,.041)
    out(b,('aq_full','aq_stub','aq_pier')[kind])

def distant_chapel(b):
    block(b,0,-1.35,.15,12.6,26.2,D,mat='flags')
    block(b,0,-1,.15,8,3.6,D,-14.65)
    with b.at((0,0,12.5)):
        for s in signs:
            block(b,s*2.1,.14,6.5,1.2,1.29,stone())
            block(b,s*3.6,.14,5.63 if s<0 else 2.33,2.97,1.19,stone())
        arch(b,0,3.46,1.5,1.97,.42,1.48,fill=6.53)
        for i in range(16):
            def pt(j,k):
                c=cos(pi*j/8);s=sin(pi*j/8)
                R=1.61 if k else 2.33/max(abs(c),abs(s))
                return c*R,8.8+s*R
            cut(b,[pt(i,0),pt(i+1,0),pt(i+1,1),pt(i,1)],1.34,P)
        block(b,-2.8,6.32,11.1,1,1.18,stone())
        cut(b,[(-3,11.04),(2.2,11.04),(-.9,13),(-2,13)],1.17,stone())
    for s in signs:
        with b.at((s*5.6,0,0),(0,-90,0)):
            block(b,0,.14,1.72,25,1.02,stone())
            for j,z in enumerate([-11.4,-5.8,-.8,4.4,10.5]):
                h=[5.62,6.66,6.8,7.2,6.71][j] if s<0 else [6.94,6.7,3.64,2.24,4.54][j]
                block(b,z,1.7,h,4.52 if j in (0,4) else 3.74,1.07,stone())
                block(b,z,0,h,1.12,2.18,P,-.36*s)
                if j<4 and (s<0 or j<2):block(b,z+2.66,5,6.52,2.55,1.08,P)
    for j in range(7):
        t=(j+.5)*pi/7
        with b.at((5.54*cos(t),0,-12.5-4.4*sin(t)),(0,180-degrees(t)+90,0)):
            block(b,0,.12,[2.3,4.7,7.3,7.95,7.3,3.5,2.1][j],2.65,1,P)
    for s in signs:
        for j,z in enumerate([-8.4,-3.4,1.6,6.8]):
            block(b,2.9*s,.15,2.4 if (s<0 and j==3 or s>0 and j in [1,2]) else 6.61,.98,.98,P,z)
    arch(b,0,6.6,2.66,3.55,.47,.65,-8.4)
    arch(b,0,6.6,2.66,3.55,.47,.65,-3.4,(.68,0))

def verify(b,name):
    """Sample head clearance and foot support on the collision mesh."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    v=np.concatenate(b.col).reshape(-1,3)
    tree=BVHTree.FromPolygons(v.tolist(),np.arange(len(v)).reshape(-1,3).tolist(),all_triangles=True)
    prev=None
    def path(x,y,z):
        nonlocal prev
        hit=tree.ray_cast(Vector((x,y+1.9,z)),Vector((0,-1,0)),2.2)[0]
        assert hit is not None and abs(hit.y-y)<.35,(name,x,y,z,hit)
        if prev is not None:
            assert abs(prev.y-hit.y)<1.4 and (prev-hit).length<3,(name,prev,hit)
        prev=hit
    if name=='rn_gate':
        for s,levels in [(-1,[8.16,7.51,6.29,5.68,5.17,4.04,3.34,2.13,2.32,1.12,.74]),(1,[8.14,7,5.85,4.04,3.44,2.07,1.33,.85])]:
            prev=None
            for j,d in enumerate(levels):
                if j+1<len(levels) and levels[j+1]>=d:continue
                t=(d+(levels[j+1] if j+1<len(levels) else .22))/2
                path(s*(6.84+.997*t),.04+.63*(j+1),-.074*s*t+.21)
            for j in range(4 if s<0 else 3):
                path(s*[7.33,7.36,6.96,5.69][j],.04+len(levels)*.63+1.09*(j+1),[1.22,-.57,-1.79,-1.79][j])
            path(s*6.23,12.03 if s<0 else 9.055,-.69)
    if name=='rn_tower':
        for i in range(56*8):
            a=1.9+i*.33/8
            path(3.17*cos(a),.64+min(55,round(i/8))*.32,3.17*sin(a))
        for a in np.arange(1.55,2.31,.08):path(2.82*cos(a),18.24,2.82*sin(a))
    if name=='rn_chapel':
        for z in np.arange(13,-9.73,-.14):path(0,.15,z)
    if name in ('aq_full','aq_stub'):
        for x in np.arange(.02,18 if name=='aq_full' else 8.24,.08):
            path(x,31.55 if x<=.84 or x>=17.16 else 31.28,0)

def patina(b):
    # Rain shadow, cold north faces, ochre blooms and green damp. Continuous
    # in world metres across the joints and sampled again for the far mesh.
    for group in (b.k,b.detv,b.farv):
        ds=group.get('s',[])
        if not ds:continue
        x,y,z=np.concatenate([d['p'] for d in ds]).transpose(2,0,1)
        nx,ny,nz=np.concatenate([d['n'] for d in ds]).transpose(2,0,1)
        allowed=np.isin(np.concatenate([d['u2'][:,:,0] for d in ds]).astype(int),
                        [kit.L[k] for k in (S,'ashlar','mossrock','flags','rubble')])
        wave=(np.sin(x*2.63+z*1.8+y*.46)+np.sin(1.23*z+x*.81-y*.29))*.25+.5
        damp=np.clip(.98-.47*y,0,.93)*(.4+.6*wave)
        growth=np.clip(1.6*wave-1.02+.32*ny-.35*nz,0,.87)
        rust=np.clip(1.86*(1-wave)-1.08,0,.7)
        mult=1-damp[...,None]*[.44,.36,.38]-growth[...,None]*[.41,.22,.51]-rust[...,None]*[.04,.17,.36]
        mult[~allowed]=1
        j=0
        for d in ds:
            n=len(d['p'])
            d['c'][...,:3]*=mult[j:j+n];j+=n

def roots(b,x,y,z,s):
    if far:return
    with b.at((x,y,z),k=(s,1,1)):
        for i in range(3):
            wire(b,[(0,1.44,0),(.17*i,.87,.06),(.12*i,.39,.16),(.47*i,.08,.45),(.86*i,.015,.91)],.054-.009*i,'68563f','bark',5)
        fern(b,.33,.04,.41,.78)

BUILD={'rn_gate':gate,'rn_chapel':chapel,'rn_tower':tower,'rn_arcade':arcade,'aq_full':lambda b:aqueduct(b,0),'aq_stub':lambda b:aqueduct(b,1),'aq_pier':lambda b:aqueduct(b,2)}
if __name__=='__main__':
    for index,(name,build) in enumerate(BUILD.items()):
        if any(a in BUILD for a in ARGS) and name not in ARGS:continue
        rng.seed(802+index)
        economical=name in ('rn_chapel','aq_full','aq_pier','aq_stub')
        if 'reviewonly' not in ARGS:build(B(203+index))
        for arg in ARGS:
            if arg.startswith('review') and arg!='reviewonly':review(name,int(arg[-1]))
    if 'chain' in ARGS:review('aq_join',3)

"""Kings of the lake road. Blender -b --factory-startup --python monuments.py"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import B,run,hexc,norm,rot,L,np,bpy,GAME,json
from numpy import sin,cos,pi
from visage import visage,skin,fade as f,bell as g

STONE='cliff'
ASH='968e80'
PALE='b4aa96'
DARK='6b675f'
BRONZE='806449'
EDGE='a3875f'
IRON='403c38'
METAL='brushed'
FL='flagstone'
ST='castle'
W=['a39a88','766f62','8a8172','9b9180']
LIMIT={'colossus':(60000,2000,4),'kingtomb':(60000,2000,6),'sleeper':(45000,1500,6),'mourner':(8000,300,1)}
def count(parts):
    return sum(len(d['p']) for group in parts.values() for d in group)

def distant(b,limit,minimum):
    # Keep the principal silhouettes. Weld UV and material splits before
    # quadric collapse, then recover the colours and per-face texture IDs.
    ds=[d for d in b.k['s'] if np.linalg.norm(np.ptp(d['p'],axis=(0,1)))>minimum and (minimum!=6 or d['p'][...,2].mean()<55)]
    if minimum==.37:ds=[d for d in ds if d['p'][...,1].max()>1.22 and d['u2'][0,0,1]==0]
    P=np.concatenate([d['p'] for d in ds])
    V,I,F=np.unique(P.reshape(-1,3).round(5),axis=0,return_index=True,return_inverse=True)
    C=np.concatenate([d['c'] for d in ds]).reshape(-1,4)[I]
    U=np.concatenate([d['u2'][:,0] for d in ds])
    m=bpy.data.meshes.new('lod')
    m.from_pydata(V.tolist(),[],F.reshape(-1,3).tolist())
    m.update()
    m.attributes.new('tint','FLOAT_COLOR','POINT').data.foreach_set('color',C.astype('f').ravel())
    m.attributes.new('layer','INT','FACE').data.foreach_set('value',U[:,0].astype('i'))
    obj=bpy.data.objects.new('lod',m)
    bpy.context.collection.objects.link(obj)
    mod=obj.modifiers.new('silhouette','DECIMATE')
    mod.use_collapse_triangulate=True
    for target in [limit-6,int(limit*.88),int(limit*.74)]:
        mod.ratio=min(1,target/len(P))
        ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh=ev.data
        mesh.calc_loop_triangles()
        if len(mesh.loop_triangles)<=limit:break
    T=np.array([t.vertices[:] for t in mesh.loop_triangles])
    p=np.array([v.co[:] for v in mesh.vertices])[T]
    n=np.array([v.normal[:] for v in mesh.vertices])[T]
    c=np.array([v.color[:] for v in mesh.attributes['tint'].data])[T]
    l=np.array([v.value for v in mesh.attributes['layer'].data])
    fn=norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))[:,None,:]
    with b.far():
        for i in np.unique(l):
            sel=l==i
            b.tri(p[sel],norm((n*.56+fn)[sel]),None,int(i),c[sel,:,:3])
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.meshes.remove(m)

def out(b,name):
    # Frozen from the shipped GLBs before re-sculpting. Includes rotated
    # rubble, the ramp triangles, indoor colliders and all duplicate marks.
    with np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'monuments.npz')) as data:
        b.anchor=json.loads(str(data[name+'_marks']))
        b.col=[data[name]]
    near,far,dist=LIMIT[name]
    b.crisp()
    distant(b,far-(136 if name=='colossus' else 180 if name=='kingtomb' else 40 if name=='mourner' else 0),{'mourner':.37,'colossus':2.2,'kingtomb':6.,'sleeper':3.5}[name])
    if name=='mourner':
        with b.far():
            b.box((0,.25,0),(2.2,.7,2.2),STONE,DARK)
            b.box((0,.85,0),(1.7,.55,1.7),STONE,ASH)
            b.box((0,2.56,.83),(.25,.34,.25),'paint','ffab51',emit=2.38)
    if name=='kingtomb':
        with b.far():
            for s in [-1,1]:
                shaft(b,[(s*28.5,4,9.5,2.34),(s*28.5,9.3,9.6,2.14),(s*28.5,13.4,9.53,2.41),(s*28.5,16.05,9.92,1.45),(s*28.5,17.91,10,.41)],ASH,6)
                b.box((s*27.79,15.82,11.19),(1.39,1.88,.47),STONE,IRON)
    if name=='colossus':
        with b.far():
            b.box((0,1.36,-.4),(17.49,1.57,14.99),STONE,ASH)
            for p in b.leaves:
                b.rock(p,(1.56,.66,1.2),'forest','70613c',1,smooth=True)
    n=count(b.k)+count(b.detv)
    print('BUDGET',name,n,count(b.farv),flush=True)
    assert n<=near and count(b.farv)<=far
    if name=='kingtomb': # hewn out of the red cliff it stands in
        red=hexc('c98a5e');red=red/red.mean()
        for s in (b.k,b.detv,b.farv):
            for d in s.get('s',[]):
                m=np.isin(d['u2'][...,0].astype(int),[L[STONE],L[FL],L[ST]])[...,None];c=d['c'][...,:3];g_=c.mean(-1,keepdims=True)
                d['c']=np.concatenate([np.where(m,g_*(.35*c/np.maximum(g_,1e-6)+.65*red)*1.12,c),d['c'][...,3:]],-1)
    b.even();b.save(name,dist,14)

def shaft(b,rows,t=ASH,n=14,l=STONE,sq=.86,cap=True):
    b.loft([(r[:3],r[3],r[-1]) for r in rows],l,t,n,sq=sq,cap=cap)
def line(b,path,w,t=BRONZE,n=6,l=METAL):
    b.loft([(p,w,w) for p in path],l,t,n,sq=.98)
def bowl(b,p,r):
    with b.at(p,k=r):
        b.lathe([(.08,-.41),(.45,-.34),(.79,-.16),(1,.23),(1.02,.34),(.88,.355),(.77,.09),(.45,-.05),(.02,-.05)],METAL,IRON,24)
        b.lathe([(1,.22),(1.045,.25),(1.044,.31),(1,.34)],METAL,BRONZE,24,cap=False)
def grass(b,p,s,n=8):
    for _ in range(n):
        a=b.r.random()*6.28
        base=np.array(p)+np.array([cos(a),0,sin(a)])*b.r.uniform(.02,.42)*s
        b.card(base,(.48*cos(a),1,.48*sin(a)),(-sin(a),0,cos(a)),.64*s,b.r.uniform(.44,1.26)*s,'fern','7e7747',(0,1,0),.84,.5,.2,2)
def tree(b,p):
    b.leaves=[]
    with b.at(p):
        shaft(b,[(0,-.48,0,.51),(-.18,.8,-.2,.33),(.21,1.56,-.28,.29),(.9,2.13,-.26,.22),(1.29,3.21,-.45,.135),(2.27,4.1,-.24,.04)],'453831',12,'bark')
        for x,y,z,r in [(2.3,4,-.27,1.6),(-.87,2.7,-.55,1.35),(3.63,3.18,-.96,1.21),(.5,3.64,-.69,1.06)]:
            shaft(b,[(.24,1.56,-.25,.16),(.56*x,y-.95,z*.68,.12),(.68*x,y-.48,z,.078),(x,y,z,.043)],'47382c',8,'bark')
            b.leaves.append(np.array(p)+[x,y+.35,z])
            for a in np.arange(24)*2.4:
                q=np.array([cos(a)*.61,.12*cos(3*a),sin(a)*.52])*r
                b.card(q+[x,y,z],(.48*cos(a),1,.48*sin(a)),(-sin(a),0,cos(a)),r,r*.83,'broad',hexc('877142')*(.56+b.r.random()*.54),(.25*cos(a),1,.25*sin(a)))
        for i in range(6):
            x=(i-2.5)*.38
            shaft(b,[(0,.35,0,.16),(x*.6,0,-.26,.12),(x,-.42,-.5,.08),(x+.07,-1.25,-.34,.015)],'493c32',6,'bark')

def mantle(b):
    # Continuous cloth. The heavier fold crosses over the spine and
    # splays over the plinth. Shorter tension folds run into the shoulder.
    u,y=np.meshgrid(np.linspace(-1,1,115),np.linspace(1.92,20.71,59))
    a=abs(u)
    h=(y-2)/18
    drag=f(6,2,y)
    theta=1.59*u+.11*sin(4*h+u*3)+.23*drag*sin(4*u)
    radius=np.interp(y,[2,3.6,8,14,18,19,20,20.71],[7.84,7.09,5.92,4.79,5.43,5.12,3.76,1.83])
    depth=np.interp(y,[2,4,9,13,18,20,20.71],[7.17,6.4,5.52,4.26,3.6,3.4,2.04])
    q=u+.097*sin(4*h+u*2)+.051*sin(8*u-4*h)+.053*drag*sin(8*u)
    v=24*q+.93*sin(11*q)+.71*sin(5*h-4*u)
    crush=sin(4*u+5*h+3*drag)+.42*sin(7*u+10*h)
    fold=(.89+.23*sin(7*u+5*h))*(cos(v)*.69+.21*sin(v*2)-.22*cos(v*.5+3*h))
    fold+=.27*cos(42*u+6*h)*f(.37,.98,h)+drag*.84*crush
    fold+=.47*cos(2.28*y+4*cos(u*3)+u*3)*f(.64,.88,h)
    fold*=f(20.9,18.4,y)
    x=(radius+fold)*sin(theta)-.78*drag+.34*sin(3*h)
    z=-2.73+2.84*h-(depth+fold)*cos(theta)
    y=y+drag*(.32*crush+.09*sin(v*2))+.68*a*a*f(12,18,y)
    # Recessed beds, broken quoins, chisel facets and downwash.
    y-=1.84*f(3.12,1.9,y)*f(-6.62,-8.02,z)
    bed=(y+.023*sin(3*x)) / 1.73
    head=(x+.44*z+1.66*np.floor(bed)+.06*sin(y*3))/3.8
    joint=np.maximum(g(sin(pi*bed),.26),g(sin(pi*head),.24))
    miss=f(.79,.94,sin(np.floor(head)*32+np.floor(bed)*17.1))*f(0,.4,-fold)
    z+=.105*joint+.47*miss
    wash=(.5+.5*sin(x*7+z*.55+.19*sin(y*2)))**5
    value=(.89+.23*fold-.19*joint-.26*miss-.2*wash+.051*sin(9*x+3*y))* (.66+.34*f(1,6,y))
    P=np.stack((x,y,z),-1)
    skin(b,P[:,::-1],STONE,hexc('888174')*value[:,::-1,None])
    for side in [0,-1]:
        edge=P[:,side]
        inside=edge.copy()
        inside[:,0]*=.66
        inside[:,2]+=1.1
        skin(b,np.stack([edge,inside],1)[:,::1 if side==0 else -1],STONE,DARK)
    for i in [0,-1]:
        edge=P[i]
        inner=edge.copy()
        inner[:,2]=-.6
        skin(b,np.stack([inner,edge] if i==0 else [edge,inner]),STONE,DARK)
    for i,j in [(20,37),(42,82),(34,62),(52,48),(16,102),(26,34)]:
        path=P[i,j-3:j+4]+[0,0,-.075]
        line(b,path,.097,IRON,7)
        for p in path[::6]:
            b.box(p,(.31,.46,.36),METAL,'5d5140',.055)
    for i,j in [(15,26),(29,87),(24,63),(7,50),(11,16),(34,109),(49,38)]:
        grass(b,P[i,j],.64)
    tree(b,P[31,101])

def skull(b,k,seed,wear,stain=None,deep=1.15,high=True):
    visage(b,k,seed,STONE,PALE,2 if high else 1,wear,stain,deep)
    with b.at(k=k):
        # Back of the diadem, lapped at the temples.
        A=np.linspace(pi*.49,pi*1.51,65)
        h=(.51+.075*sin(4*A))*(.5+.5*cos(A*10))**1.63
        h=np.where((A>3.22)&(A<4.27),h*.18,h)
        R=[(2.66,1.24),(2.7,1.39),(2.77,1.39),(2.79,1.32),(2.91,1.32),(2.95,1.393),(2.99,1.39),(3+h,1.44),(3+h,1.15),(2.67,1.15)]
        skin(b,np.array([np.stack((r*sin(A),y+0*A,r*cos(A)-.03),-1) for y,r in R]),METAL,BRONZE,flat=True)
        if high:
            a,y=np.meshgrid(np.arange(44)*pi/22,np.linspace(-.22,3.09,19))
        else:
            a,y=np.meshgrid(np.arange(56)*pi/28,np.linspace(-.22,3.09,26))
        rad=np.interp(y,[-.22,.38,1.5,2.56,2.7,3,3.09],[.84,1.19,1.29,1.26,1.24,1.14,.05])
        curls=.076*cos(14*a+sin(y*4)+.47*sin(7*a+y))+.037*sin(26*a-y*3)
        rad+=curls*f(2.8,2.39,y)
        rad-=.097*f(2.36,2.69,y)
        z=np.where(cos(a)>0,.33,1.1-.13*f(2.32,2.69,y))*rad*cos(a)-.175
        V=np.stack([rad*sin(a),y,z],-1)
        skin(b,V,STONE,hexc('80796d')*(.91+curls*2)[...,None],wrap=True)
        for row in [V[-1],V[0,::-1]]:
            b.tri([[row.mean(0),u,v] for u,v in zip(row,np.roll(row,-1,0))],None,None,STONE,DARK)

def kneel(b,high=True):
    for s in [-1,1]:
        with b.at(k=(s,1,1)):
            if s<0:
                shaft(b,[(2.4,6,.1,2.15),(2.7,7.7,2.8,2.14),(3.1,8.5,5.77,1.84),(3.2,7.9,6.61,1.71),(3.17,5.38,6.82,1.44),(3.23,2.5,6.9,1.19)],ASH,24)
                shaft(b,[(3.2,2.09,7.78,1.48,2.34),(3.2,2.53,7.78,1.48,2.34),(3.2,3.01,7.46,1.34,2.08),(3.2,3.67,6.78,1.25,1.37)],DARK,24,sq=.64)
                shaft(b,[(3.2,6.9,7.3,1.4,1.65),(3.2,7.4,7.36,1.83,1.66),(3.2,8.4,7.32,1.95,1.71),(3.18,9.44,7.12,1.66,1.48),(3.17,9.97,6.77,1.28,1.23)],PALE,24)
            else:
                shaft(b,[(2.21,6.3,-.23,2.38),(2.89,5.41,2.57,2.32),(3.54,4.36,4.7,2.07),(3.69,3.67,6,1.96),(3.68,3.55,7.26,1.71),(3.67,3.48,8.13,.85),(3.67,3.46,8.39,.15)],ASH,24)
            # Overlapping pauldrons and a chased central ridge.
            drop=.78 if s>0 else 0
            for i in range(3):
                with b.at((4.81-.27*i,16.21+i*1.04-drop,.14+.26*drop),(0,0,-17)):
                    r=2.39-.082*i
                    shaft(b,[(0,0,0,r),(0,.22,0,r+.1),(0,1,0,r-.14),(0,1.63,0,r-.72),(0,2.06,0,r-1.42),(0,2.19,0,.17)],ASH if i!=1 else '82796a',28)
                    shaft(b,[(0,.04,0,r+.061),(0,.18,0,r+.16),(0,.31,0,r+.114)],BRONZE,28,METAL)
                    if high:
                        for j in range(8):
                            a=2*pi*j/8
                            line(b,[(cos(a)*rr,y,sin(a)*rr) for rr,y in [(r,.31),(r-.04,.75),(r-.27,1.18),(r-.78,1.65)]],.081,PALE,6,STONE)
            level=14.31 if s>0 else 13.34
            shaft(b,[(4.44,18,.24,1.69),(5.25,16.23,1.32,1.55),(5.68,14.52,3.1,1.51),(5.22,level,4.57,1.43),(4.31,level-.26,5.58,1.28),(2.7,level-.12,7.17,1.18),(1.43,level,8.31,.88)],DARK,24)
            for j in range(3):
                x=4.32-.79*j
                z=5.67+.74*j
                shaft(b,[(x,level-.17,z,1.4-j*.12),(x-.17,level-.15,z+.17,1.48-j*.12),(x-.89,level,z+.85,1.14-j*.13)],ASH,20)
            shaft(b,[(1.78,level,8,.87,.84),(1,level+.13,8.55,.91,.96),(.55,level+.04,8.72,.75,.88)],PALE,16)
            for j in range(4):
                x=.91-j*.376
                yy=level+.33+.08*sin(j*1.45)
                shaft(b,[(x+.27,yy,9.13,.241),(x,yy,9.52,.227),(x-.04,yy-.35,9.65,.214),(x-.05,yy-.74,9.46,.195),(x-.06,yy-.85,9.19,.15)],PALE,10)
            shaft(b,[(1.12,level+.44,8.36,.33),(.75,level+.71,8.84,.294),(.23,level+.67,9.13,.22)],ASH,12)
    shaft(b,[(0,1.92,-2.45,6.09,5.23),(0,5.9,-2.11,5.41,4.41),(0,10.42,-1.96,3.86,3.95),(0,13.74,-1.12,3.93,3.41),(0,17.25,-.48,5.14,3.65),(0,18.85,-.16,4.96,3.07),(0,20.46,.22,2.71,2.32),(0,21.7,.61,1.63,1.68)],ASH,32)
    for j in range(4):
        line(b,[(x,15.1+j*.78+.156*x*x,3.14-.088*x*x) for x in np.linspace(-4.3,4.3,24)],.19,BRONZE if j==0 else PALE,9,STONE)
    mantle(b)
    with b.at((-.21,20.34,1.49),(23,-6,5)):
        skull(b,1.66,41,.47,high=high)
    # Belt, hanging plates, pierced knee cops
    for i in range(3):
        shaft(b,[(0,9.32+i*.48,-1.7,4.13,4.18),(0,9.45+i*.48,-1.7,4.28,4.34),(0,9.74+i*.48,-1.7,4.18,4.24)],BRONZE if i!=1 else DARK,28,METAL)
    for j in range(5):
        with b.at(((j-2)*.88,8.91,2.63-.105*(j-2)**2),(10,(j-2)*12,0)):
            shaft(b,[(0,-2.34+.21*abs(j-2),.37,.24,.16),(0,-1.94+.21*abs(j-2),.31,.57,.28),(0,0,0,.48,.29)],ASH,10)
    for s,y0 in [(-1,8.26),(1,3.76)]:
        with b.at((3.46*s,y0,8.19 if s<0 else 7.64),(0,s*12,0)):
            shaft(b,[(0,-1.77,0,.23,.17),(0,-1.21,.12,1.25,.62),(0,-.35,.33,1.91,.88),(0,.47,.29,1.99,.88),(0,1.34,-.06,1.46,.64),(0,1.79,-.46,.17,.15)],DARK,24)
            for q in [-1,1]:
                for t in range(3):
                    line(b,[(q*x,y-t*.38,z-.069*t) for x,y,z in [(0,-.13,1.22),(.65,.22,1.14),(1.45,.75,.72),(1.61,.86,.22)]],.103,BRONZE if not t else ASH,8,STONE)
    # Diamond-section blade with a dark central fuller, swept guard and a seal.
    with b.at((0,0,8.65)):
        b.prism([(-1,0),(-.34,-.31),(.34,-.31),(1,0),(.34,.31),(-.34,.31)],-.24,12.21,METAL,'938d80')
        b.box((0,6.29,.323),(.34,11.55,.12),METAL,IRON,.03)
        for s in [-1,1]:
            shaft(b,[(0,12.07,0,.67),(s*1.29,12.11,0,.53),(s*2.76,11.73,0,.34),(s*3.44,11.24,0,.38),(s*3.64,10.76,0,.08)],BRONZE,16,METAL,.65)
        b.cyl((0,12,0),(0,15.34,0),.41,.38,'leather','403226',24)
        b.lathe([(.36,0),(.74,.33),(.86,.83),(.68,1.35),(.13,1.64)],METAL,BRONZE,24,(0,15,0))
        b.cyl((0,12,.44),(0,12,.84),.76,.6,METAL,EDGE,24)
        b.cyl((0,12,.82),(0,12,.92),.47,.4,METAL,IRON,24)

def masonry(b,course,length,width):
    # Saw beds and staggered perpend joints traced across the finished
    # triangulation. Ribbons sit in the tool cut, just proud of the mesh.
    S=[d for d in b.k['s'] if d['u2'][0,0,0] in (L[STONE],L[ST],L['redrock']) and np.ptp(d['p'][...,1])>1.5 and d['p'][...,1].mean()<20 and len(d['p'])>=100]
    P=np.concatenate([d['p'] for d in S])
    N=norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))
    Q=P[...,1]/course+.23
    segments=[]
    for vert,coord in enumerate([Q,(P[...,0]+.32*P[...,2])/length+.44*np.floor(Q.mean(1,keepdims=True))]):
        for h in range(int(np.floor(coord.min())),int(np.ceil(coord.max()))):
            sel=(coord.min(1)<h)&(coord.max(1)>=h)
            if not sel.any():continue
            s=coord[sel]
            t=np.roll(s,1,1)
            p=P[sel]
            rows,cols=np.where((s<h)!=(t<h))
            a=p[rows,cols]
            v=(p[rows,cols-1]-a)*((h-s[rows,cols])/(t[rows,cols]-s[rows,cols]))[:,None]+a
            u,w=v[0::2],v[1::2]
            n=N[sel]
            d=norm(np.cross(w-u,n))*width*(.72 if vert else 1.)
            o=n*width*.37
            pieces=np.stack([u+o-d,w+o-d,w+o+d,u+o+d],1)
            segments.append(pieces[:,[0,1,2,0,2,3]].reshape(-1,3,3))
    if segments:
        T=np.concatenate(segments)
        with b.detail(): b.tri(T[:,::-1],None,None,STONE,'4c473e')

def colossus():
    b=B(218)
    b.box((0,-2.2,0),(21,6,18),STONE,DARK,.38)
    b.box((0,1.4,-.4),(17.5,1.6,15),STONE,ASH,.25)
    kneel(b,False)
    for s in [-1,1]:
        with b.at(k=(s,1,1)):
            # Riveted leather skirt under the girdle and engraved bracers
            for j in range(4):
                x=1.44+j*.44
                y=9.66-j*.37
                shaft(b,[(x,y-2.09,1.74,.25,.36),(x,y-1.79,1.68,.59,.43),(x-.19,10.24,1.41,.57,.47)],DARK,9)
            for a in np.linspace(.13,1.24,5):
                b.cyl((4.12*sin(a),10.03,-1.74+4.22*cos(a)),(4.36*sin(a),10.03,-1.74+4.39*cos(a)),.14,.11,METAL,EDGE,8,smooth=False)
            for i in range(9):
                with b.at((8.46,.91-i*.018,6.06-1.57*i),(0,90,0)):
                    b.box((0,.31,0),(1.51,1.09,.84),STONE,W[i%4],.091)
            for x,z in [(7.94,5.46),(6.31,6.41),(7.78,2.91)]:
                grass(b,(x,2.13,z),.54)
    for d in b.k['s']:
        if d['u2'][0,0,0]!=L[STONE]:continue
        x,y,z=d['p'].transpose(2,0,1)
        rain=((1+cos(5*x+3*z+.3*sin(y*3)))*.5)**6
        d['c'][...,:3]*=(.96-.17*rain+.055*cos(3.3*y+4*z)-.17*f(6,2,y))[...,None]
    for x,z in [(10,3),(-9,7)]:
        for i in range(20):
            a=b.r.uniform(0,6.28)
            d=b.r.uniform(.65,4.5)
            with b.at((x+d*cos(a),-.24,z+d*sin(a)),b.r.normal(size=3)*36):
                b.box((0,0,0),b.r.uniform(.7,2.54,3),STONE,W[i%4],.145)
        grass(b,(x,.42,z),1.43)
    for i in range(12):
        a=.2+i*.24
        with b.at((cos(a)*6.62,2.18,sin(a)*6.89)):
            b.cyl((0,0,0),(0,.37,0),.046,.039,'plaster','d4c1a1',6)
            b.cyl((0,.37,0),(0,.46,0),.02,.003,'paint','ffad54',5,emit=1.6)
    shaft(b,[(0,-.6,10.4,.91),(0,.6,10.4,.84),(0,1.91,10.4,.43),(0,2.39,10.4,.71)],DARK,24)
    bowl(b,(0,2.62,10.4),1.)
    masonry(b,1.76,3.7,.045)
    out(b,'colossus')

def mourner(b=None,p=(0,-.1,0),yaw=0,k=1.,lantern=True,rk=STONE,st=ST):
    lone=b is None
    if lone:b=B(209)
    with b.at(p,(0,yaw,0),k):
        b.box((0,.35,0),(2.2,.7,2.2),st,DARK,.092)
        b.box((0,.95,0),(1.7,.55,1.7),st,ASH,.075)
        n,m=(52,26) if lone else (18,11)
        a,y=np.meshgrid(np.arange(n)*2*pi/n,np.linspace(1.17,4.24 if lone else 4.43,m))
        z=np.interp(y,[1.17,1.49,2.53,3.29,3.9,4.1,4.43],[.675,.59,.46,.41,.438,.37,.17])
        w=np.interp(y,[1.17,1.43,2.5,3.15,3.84,4.1,4.43],[.714,.69,.49,.51,.61,.53,.24])
        phase=a*10+.84*sin(3*a+y*1.6)+.58*sin(4*y+2*a)
        fold=.096*cos(phase)+.038*sin(phase*2)+.041*sin(a*6+4*y)
        fold+=.062*sin(13*y+5*cos(a)+1.3*sin(a))*f(2.51,3.81,y)
        fold*=1-.34*f(1.3,3,y)
        V=np.stack(((w+fold)*sin(a),y,(z+fold)*cos(a)+.062*f(2,4,y)),-1)
        skin(b,V,rk,hexc('918a7e')*(.91+fold*2.04-.27*f(1.91,1.15,y))[...,None],wrap=True)
        # A turned hem around a deep, empty cowl. Its peak overhangs the chest.
        rows=[(-.32,.05,.066),(-.287,.25,.31),(-.07,.36,.46),(.21,.393,.49),(.48,.37,.48),(.57,.331,.44),(.56,.277,.377),(.487,.256,.35),(.24,.204,.26),(.12,.0001,.0001)]
        a,i=np.meshgrid(np.arange(34 if lone else 14)*2*pi/(34 if lone else 14),np.arange(len(rows)))
        z,w,h=np.array(rows)[i].transpose(2,0,1)
        edge=f(.2,.56,z)
        P=np.stack([sin(a)*w*(1-.16*cos(a)+.057*sin(6*a+i*.54)),4.684+1.16*h*cos(a)-.086*edge+.075*cos(2*a)*edge,z+.14*edge*cos(a)+.03*sin(5*a)*f(0,2,i)],-1)
        P[0,:,2]=-.339
        P[0,:,0:2]=P[0,:,0:2]*[.02,.02]+[0,4.684*.98]
        hood=hexc(PALE)*(.988-.986*f(5,7,i))[...,None]
        skin(b,P[::-1],rk,hood[::-1],wrap=True)
        for s in [-1,1]:
            with b.at(k=(s,1,1)):
                shaft(b,[(.37,4,.04,.2),(.546,3.81,.07,.25),(.61,3.36,.17,.24),(.58,3.11,.253,.29),(.46,2.94,.4,.269),(.283,2.98,.62,.2),(.209,3.04,.68,.156)],ASH,16 if lone else 6,rk)
                shaft(b,[(.235,3.04,.65,.12),(.125,3.048,.75,.125),(.045,3.02,.814,.083)],PALE,10 if lone else 5,rk)
                if lone:
                    for j in range(3):
                        dx=j*.073
                        line(b,[(.48+dx,3.88,.128),(.652+dx,3.36,.17),(.599+dx,3.05,.34),(.37+dx,2.83,.54),(.202+dx,2.92,.671)],.047,ASH,7,rk)
                    line(b,[(.04,3.02,.78),(.39,3.37,.29),(.40,3.88,.236),(.25,4.03,.19),(.09,4.12,.18)],.078,PALE,9,rk)
        if lone:
            # Asymmetric turned shawl spreading from neck to shoulder.
            a,r=np.meshgrid(np.arange(36)*pi/18,np.linspace(0,1,12))
            w=.313+.487*r+.044*cos(7*a+3*r)
            h=4.26-.6*r-.36*cos(a)*r+.085*sin(a+.61)+.042*sin(4*pi*r+1.2*cos(a))+.046*sin(a*5+3*r)
            z=.063+(.33+.31*r+.055*cos(4*pi*r+1.2*cos(a))+.05*sin(6*a+3*r))*cos(a)
            P=np.stack([sin(a)*w,h,z],-1)
            skin(b,P[::-1],rk,hexc('9c9484')*(.91+.16*cos(4*pi*r+1.2*cos(a)))[::-1,:,None],wrap=True)
            edge=P[-1]
            inside=(edge-[0,3.88,0])*[.47,.76,.49]+[0,3.88,0]
            skin(b,np.stack([inside,edge]),rk,DARK,wrap=True)
            for s in [-1,1]:
                for j in range(3):
                    x=s*(.035+j*.054)
                    line(b,[(x,3.1,.819),(x,3.064,.914),(x,2.98,.922),(x,2.935,.877)],.033,PALE,6,rk)
            b.cyl((.32,3.85,.49),(.375,3.85,.634),.123,.11,METAL,BRONZE,20)
            b.cyl((.37,3.85,.626),(.388,3.85,.659),.072,.059,METAL,IRON,14)
            for j in range(2):
                b.box((0,.687+j*.457,0),(1.94,.096,1.94),st,DARK,.039)
            for j in range(4):
                with b.at((0,.91,0),(0,90*j,0)):
                    b.box((0,0,.836),(1.348,.263,.099),METAL,BRONZE,.033)
                    b.box((0,0,.873),(1.25,.19,.042),METAL,IRON,.025)
            grass(b,(-.81,.68,.65),.219,6)
        if lantern:
            with b.at((0,2.66,.832)):
                b.cyl((0,-.158,0),(0,.162,0),.142,.122,'paint','ffab51',12,emit=2.38)
                b.lathe([(.15,-.252),(.198,-.217),(.2,-.174),(.173,-.154)],METAL,BRONZE,24)
                b.lathe([(.174,.149),(.212,.173),(.202,.203),(.086,.269),(.053,.335)],METAL,BRONZE,24)
                for a in np.arange(6)*pi/3:
                    line(b,[(r*cos(a),y,r*sin(a)) for y,r in [(-.19,.154),(-.076,.16),(.183,.142)]],.018,IRON,5)
            b.mark('lantern',(0,2.7,1.))
    if lone:out(b,'mourner')

def candle(b,p,h):
    x,y,z=p
    b.cyl(p,(x,y+h,z),.04,.038,'plaster','cdb994',5,smooth=False)
    b.cyl((x,y+h,z),(x+.014,y+h+.089,z),.024,.002,'paint','ffa849',4,smooth=False,emit=1.86)

class Tomb(B):
    # Flutes have their own stations. Suppress extra automatic end rings on
    # the small lathed grave goods and on the shafts inside the hall.
    def loft(self,rings,layer,tint='ffffff',n=8,smooth=True,**kw):
        if smooth and n in (9,10,12,14) and 'sq' not in kw:
            kw['sq']=.995
            if self.inside:n=min(n,8)
        super().loft(rings,layer,tint,n,smooth,**kw)

def rubble(b,c,R,n,smin=.3,smax=1.1,layer=ST):
    r=b.r
    for i in range(n):
        a=r.random()*6.283;q=R*r.random()**.6;k=smin+(smax-smin)*r.random()**2
        with b.at((c[0]+np.cos(a)*q,c[1]+k*.18,c[2]+np.sin(a)*q),(r.normal()*22,r.random()*360,r.normal()*22)):
            b.box((0,0,0),(k*(1+.6*r.random()),k*.7,k),layer,W[r.integers(4)],k*.08)

def kingtomb():
    """rock-cut tomb at the end of the red road: a sleeping face inside a broken sun, two colossal mourners, and a hall you can walk into. Origin on the facade line, front is +z."""
    b=Tomb(260);r=b.r;RR='cliff';C=PALE;D=ASH;F=1.2;box=lambda x0,x1,y0,y1,z0,z1,l=RR,t=D,bv=0.:b.box(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),l,t,bv)
    def ruinedcol(x,z,y0,h,R,brk=0.,t=C):
        b.box((x,y0+.35,z),(R*2.7,.7,R*2.7),RR,t,.08);b.lathe([(R*1.25,.7),(R*1.3,1.0),(R*1.05,1.35),(R,1.5)],RR,t,14,(x,y0,z));top=h if not brk else h*brk
        for k in range(12): a=k*np.pi/6;b.loft([((x+np.cos(a)*R*.93,y0+1.5,z+np.sin(a)*R*.93),R*.17,R*.17),((x+np.cos(a)*R*.80,y0+top-(1.6 if not brk else r.random()*.8),z+np.sin(a)*R*.80),R*.14,R*.14)],RR,t,4,cap=bool(brk),smooth=False)
        b.lathe([(R*.93,1.5),(R*.80,top-(1.6 if not brk else 0)),(.02,top-(1.6 if not brk else .3))],RR,t,14,(x,y0,z))
        if not brk: b.lathe([(R*.80,h-1.7),(R*.95,h-1.6),(R*.86,h-1.4),(R*1.25,h-.6),(R*1.35,h-.55)],RR,t,14,(x,y0,z));b.box((x,y0+h-.28,z),(R*2.9,.56,R*2.9),RR,t,.08)
    def pillar(x,z,h,w,seed): # raw canyon rock, stacked and leaning, to marry the cut face to the cliff
        q=np.random.default_rng(seed);P=[];y=-7.
        while y<h: P.append(((x+q.normal()*.5,y,z+q.normal()*.5),w*(1.1-.25*max(y,0)/h)*(.88+.24*q.random()),w*(1.0-.2*max(y,0)/h)*(.85+.25*q.random())));y+=2.5+5*q.random()
        P.append(((x,h,z),w*.55,w*.5));b.loft(P,RR,hexc('f0dcc8')*(.86+.2*q.random()),7,smooth=False,phase=q.random()*6)
    with b.collide():
        # the living rock, hollowed
        box(-38,-24,-6,50,-42,-1);box(24,38,-6,50,-42,-1);box(-24,24,43,48,-42,-7);box(-24,-9,-6,43,-42,-8);box(9,24,-6,43,-42,-8);box(-9,9,16,43,-42,-8);box(-9,9,-6,16,-42,-38)
        box(-24,-3.3,-6,43,-8,-6.2,t=C);box(3.3,24,-6,43,-8,-6.2,t=C);box(-3.3,3.3,12.4,43,-8,-6.2,t=C)
        for k,(x,z,h,w) in enumerate(((-26,-2,47,4.2),(-31,1,41,5.),(-36,-4,46,5.5),(-41,-12,38,6),(-40,-26,49,7),(-30,-9,56,6),(-20,-6,55,5),(-9,-8,58,5.5),(3,-7,55,5),(13,-9,59,6),(22,-5,54,5),(31,-10,57,6.5),(26.5,-2,49,4.),(32,1.,38,5.2),(37,-4,48,5.6),(42,-13,40,6.2),(41,-28,47,7),(-15,-24,58,9),(8,-26,60,9),(24,-24,57,8))):
            if h>50 and abs(x)<24: # crown of the cliff only
                q=np.random.default_rng(700+k);P=[((x+q.normal()*.6,y,z+q.normal()*.6),w*s_*(.9+.2*q.random()),w*.8*s_*(.9+.2*q.random())) for y,s_ in((43.5,1.),(47,1.1),(h-4,.95),(h-1,.7),(h,.4))];b.loft(P,RR,hexc('f0dcc8')*(.86+.2*q.random()),7,smooth=False,phase=q.random()*6)
            else: pillar(x,z,h,w,700+k)
        for k in range(9): # the brow of the cliff, left rough where the masons stopped
            q=np.random.default_rng(900+k);x=-25+k*6.2;w=4.4+2.2*q.random();y0=42.0+1.6*q.random();h=4+9*q.random()+2.5*np.sin(k*1.9);b.loft([((x,y0,-4.6),w*.72,2.6),((x+q.normal()*.4,y0+1.5,-3.6),w*1.02,3.7),((x+q.normal()*.5,y0+h*.6,-4.4),w*.95,3.9),((x+q.normal()*.6,y0+h,-6.5),w*.55,2.6)],RR,hexc('f0dcc8')*(.84+.22*q.random()),7,smooth=False,phase=q.random()*6)
        # stylobate and stairs
        box(-24,24,-3,F,-8,1.0,RR,'e8ccb0');[box(-13+.0*k,13,-3,F-.24*(k+1),1.0+.55*k,1.55+.55*k,RR,'f2d8bc') for k in range(4)]
        for s in(-1,1): box(min(s*13,s*15.6),max(s*13,s*15.6),-3,F+1.5,1.0,4.2,RR,C,.12);box(min(s*12.8,s*15.8),max(s*12.8,s*15.8),F+1.5,F+1.9,.8,4.4,RR,C,.06)
        # lower order
        for x in(-20.4,-14.2,-7.6,7.6,14.2,20.4): ruinedcol(x,-2.6,F,18.6,1.3,.42 if x==14.2 else 0.)
        E_=F+18.6
        box(-22.6,12.6,E_,E_+1.5,-6.4,-.9,t=C,bv=.08);box(17.2,22.6,E_,E_+1.5,-6.4,-.9,t=C,bv=.08);box(-22.9,11.2,E_+1.5,E_+2.9,-6.4,-1.2,t=D);box(17.8,22.9,E_+1.5,E_+2.9,-6.4,-1.2,t=D);box(12.2,18.,E_+.3,E_+2.6,-6.4,-4.6,t=D)
        box(-23.6,10.2,E_+2.9,E_+3.6,-6.4,-.3,t=C,bv=.1);box(18.5,23.6,E_+2.9,E_+3.6,-6.4,-.3,t=C,bv=.1)
        for k in range(38): x=-22.4+k*1.21;(x<10 or x>18.8) and box(x-.32,x+.32,E_+2.35,E_+2.9,-1.2,-.62,t=C)
        for z_,sc in((2.2,1.),(5.6,.7)): # the piece that came down
            with b.at((14.6+z_*.4,1.0 if sc==1. else .5,z_+3.2),(18,34+z_*20,12)): b.box((0,0,0),(5.2*sc,1.6*sc,3.2*sc),RR,C,.15)
        with b.at((10.4,1.0,8.2),(0,58,0)): b.cyl((-1.4,0,0),(1.4,0,0),1.15,1.12,RR,C,14);b.cyl((2.3,-.1,.5),(4.6,-.1,.9),1.1,1.06,RR,C,14)
        # the door: four frames, each a hand further in
        for k in range(4):
            w=3.3+.55*(3-k);h=11.2+.62*(3-k);z=-6.2+.42*(k==0)+.0;z1=-5.0-.36*k
            for s in(-1,1): box(min(s*w,s*(w+.6)),max(s*w,s*(w+.6)),F,F+h+.6,-6.4,z1,t=C if k%2 else D,bv=.03)
            box(-w-.6,w+.6,F+h,F+h+.62,-6.4,z1,t=C if k%2 else D,bv=.03)
        # niches with the household dead
        for x in(-17.3,-10.9,10.9,17.3):
            box(x-1.5,x+1.5,F,F+3.0,-6.4,-4.9,t=C,bv=.08);box(x-1.75,x+1.75,F+3.,F+3.35,-6.4,-4.7,t=D,bv=.05);mourner(b,(x,F+3.35,-5.7),0,1.3,lantern=False,rk=RR,st=RR)
            for s in(-1,1): box(min(x+s*1.8,x+s*2.25),max(x+s*1.8,x+s*2.25),F+3.35,F+12.,-6.4,-5.4,t=D)
            b.loft([((x+np.cos(a)*2.02,F+12.+np.sin(a)*2.02,-5.9),.26,.42) for a in np.linspace(0,np.pi,11)],RR,D,4,smooth=False,phase=.785)
        # upper order: the sleeper in the broken sun
        U=E_+3.6;cy=U+9.6
        for s in(-1,1):
            for x in(12.6,19.6): ruinedcol(s*x,-4.0,U,11.,.85,.55 if s>0 and x>15 else 0.)
            if s<0: box(-21.6,-10.6,U+11,U+12.4,-6.4,-2.6,t=C,bv=.08);b.poly([(x,y,z) for z in(-6.3,-2.4) for x,y in((-22.2,U+12.4),(-10.2,U+12.4),(-10.2,U+17.4))],[(0,1,2),(3,4,5),(0,1,4,3),(1,2,5,4),(0,2,5,3)],RR,D)
            else: box(10.6,16.4,U+11,U+12.4,-6.4,-2.6,t=C,bv=.08);b.poly([(x,y,z) for z in(-6.3,-2.4) for x,y in((16.8,U+12.4),(10.2,U+12.4),(10.2,U+17.4),(13.2,U+16.2))],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(0,3,7,4)],RR,D)
            box(min(s*14.4,s*17.8),max(s*14.4,s*17.8),U+1,U+8.6,-6.4,-5.9,'glassdark','241a16');box(min(s*14.,s*18.2),max(s*14.,s*18.2),U+8.6,U+9.2,-6.4,-5.3,t=C)
        with b.at((0,U+3.4,-6.3)): visage(b,3.05,41,RR,'f0d2b4')
        b.box((0,U+1.4,-5.0),(7.2,2.8,3.0),RR,C,.2,taper=.86)
        b.loft([((np.cos(a)*8.7,cy+np.sin(a)*8.7,-5.3),.75,1.1) for a in np.linspace(-1.05,4.05,44)],RR,C,4,smooth=False,phase=.785)
        for a in np.arange(26)*.19-.95: # rays, some fallen
            if r.random()<.14: continue
            L_=[2.0,3.4][int(round((a+.95)/.19))%2]
            with b.at((np.cos(a)*(9.5+L_/2),cy+np.sin(a)*(9.5+L_/2),-5.9),(0,0,np.degrees(a))): b.box((0,0,0),(L_,.55,.7),RR,D,.05,taper=1.)
    b.loft([((np.cos(a)*8.7,cy+np.sin(a)*8.7,-4.5),.16,.12) for a in np.linspace(-1.0,4.0,44)],'gold','e0b060',4,emit=.55)
    for k in range(9): a=-.7+k*.52;b.box((np.cos(a)*7.6,cy+np.sin(a)*7.6,-5.95),(.5,.5,.3),'gold','c89850',.05)
    # colossal mourners: they have been waiting longest
    with b.collide():
        for s in(-1,1): mourner(b,(s*28.5,-.4,9.5),-s*24,3.5,lantern=False,rk=RR,st=RR)
    for s in(-1,1): # the light they hold still burns
        a=np.radians(-s*24);p=np.array([s*28.5+np.sin(a)*.86*3.5,2.62*3.5-.4,9.5+np.cos(a)*.86*3.5]);b.lathe([(.05,-.5),(.8,-.3),(1.05,.15),(.95,.05)],'brushed','4a3c34',12,tuple(p),cap=False);b.flame((p[0],p[1]+.05,p[2]),1.5,2.4);b.mark('fire',(p[0],p[1]+1.4,p[2]+.6))
    for s in(-1,1): # fires under the portico, and one that keeps the sleeper company
        b.lathe([(.05,.0),(.55,.12),(.72,.5),(.62,.42)],'brushed','4a3c34',12,(s*17.3,F,-.2));b.flame((s*17.3,F+.4,-.2),.9,1.5);b.mark('fire',(s*16.6,F+4.2,.6));b.mark('warm',(s*7.6,U+2.2,-1.2))
    # processional way
    with b.collide():
        for k in range(17):
            z=5.6+k*3.1
            for j in range(4):
                if r.random()<.05+.012*k: continue
                with b.at((-4.2+j*2.8+r.normal()*.06,-.02-.05*r.random(),z+r.normal()*.08),(r.normal()*1.1,r.normal()*1.6,r.normal()*1.1)): b.box((0,0,0),(2.68-.2*r.random(),.36,2.96-.2*r.random()),RR,hexc('e8d0b8')*(.72+.3*r.random()),.04)
        for k,z in enumerate((15,27,39,51)):
            for s in(-1,1):
                st_=(k*2+(s>0))
                if st_ in(2,5): ruinedcol(s*8.6,z,-.2,9.,.72,.28+.2*(st_==5));b.cyl((s*8.6+1.6,.45,z+1.),(s*8.6+3.6,.42,z+2.2),.62,.60,RR,C,12)
                else: b.box((s*8.6,.5,z),(1.9,1.6,1.9),RR,C,.12);b.lathe([(.62,1.3),(.45,1.7),(.40,2.6),(.62,2.9),(1.0,3.25),(1.04,3.45),(.8,3.32)],'brushed','5a463a',12,(s*8.6,0,z));b.flame((s*8.6,3.3,z),1.15,1.9);k in(0,2) and b.mark('fire',(s*8.6,4.6,z))
        for s in(-1,1): # needles at the head of the road, one snapped
            h=17. if s<0 else 8.4;b.box((s*10.4,.7,61),(3.4,2.0,3.4),RR,C,.12);b.loft([((s*10.4,1.6,61),1.25,1.25),((s*10.4,h,61),.92 if s<0 else 1.08,.92 if s<0 else 1.05)]+([((s*10.4,h+1.7,61),.02,.02)] if s<0 else []),RR,C,4,smooth=False,phase=.785)
            for q in range(5 if s<0 else 2):
                y=3.6+q*2.4;[b.box((s*10.4+dx,y+dy,61.86+ (0 if 1 else 0)),(w,h_,.1),'gold','a88048') for dx,dy,w,h_ in [((0,0,.7,.12),(0,.5,.12,.8)),((-.2,0,.12,.8),(.2,.2,.12,.5)),((0,.3,.7,.12),(0,-.2,.4,.12)),((0,0,.36,.36),),((.2,0,.12,.8),(-.1,.3,.4,.12))][q]]
        with b.at((13.8,.8,57.5),(4,40,86)): b.loft([((0,0,0),1.05,1.02),((0,7.4,0),.92,.92),((0,9.,0),.02,.02)],RR,C,4,smooth=False,phase=.785)
    # sand the wind has been bringing for a thousand years
    def dune(x,z,rx,rz,h,yaw=0.):
        n=18;V=[(x,h,z)];F=[]
        for q,k in((.45,.78),(.8,.25),(1.12,-.12)): V+=[(x+np.cos(t+yaw)*rx*q*(1+.1*np.sin(t*3+x)),h*k,z+np.sin(t+yaw)*rz*q*(1+.1*np.cos(t*2+z))) for t in np.arange(n)*2*np.pi/n]
        F=[(0,1+(k+1)%n,1+k) for k in range(n)]
        for j in range(2): F+=[(1+j*n+k,1+j*n+(k+1)%n,1+(j+1)*n+(k+1)%n,1+(j+1)*n+k) for k in range(n)]
        b.poly(V,F,'sand','e0a878',orient=False);b.poly(V,[f[::-1] for f in F],'sand','e0a878',orient=False) if 0 else None
    for q in((-20,2.5,7,5,2.6),(21,3.5,6,5,1.9),(-34,16,10,6,1.8),(35,17,9,7,2.0),(-7.5,46,3.5,6,.9),(8.6,33,3,5,.8)): dune(*q[:4],q[4])
    with b.collide(): rubble(b,(17,0,7),7,18,.3,1.1,RR);rubble(b,(-30,0,20),9,14,.3,1.0,RR)
    # ---- the hall
    with b.indoor():
        with b.collide():
            box(-9,9,F-.4,F,-38,-6.2,FL,'f0c8a0')
            for s in(-1,1):
                box(min(s*8.7,s*9.1),max(s*8.7,s*9.1),F,16,-38,-8,t='c8a284')
                for z in(-13.5,-20,-26.5): ruinedcol(s*5.2,z,F,14.2,.95,t='e0c0a0')
            box(-9,9,15.4,16.2,-38,-8,t='8a6450');[box(-9,9,14.7,15.5,z-.7,z+.7,t='b08c70') for z in(-13.5,-20,-26.5,-33)];[box(s*5.2-.6,s*5.2+.6,14.7,15.45,-38,-8,t='b08c70') for s in(-1,1)]
            box(-9,9,F,16,-38.2,-37.6,t='c8a284')
            for k in range(3): box(-6.4+.8*k,6.4-.8*k,F+.32*k,F+.32*(k+1),-37.6,-30.4-1.0*k,FL,'d8b494',.03)
            # the king who would not lie down
            Y=F+.96;box(-2.5,2.5,Y,Y+3.4,-37.4,-33.8,t='d8b494',bv=.12);box(-2.9,2.9,Y,Y+10.4,-37.6,-36.4,t='c09878',bv=.15)
            for s in(-1,1):
                box(min(s*2.0,s*3.1),max(s*2.0,s*3.1),Y,Y+5.0,-37.2,-33.4,t='c8a284',bv=.15)
                b.loft([((s*.95,Y+4.1,-35.4),.85,.80),((s*1.05,Y+3.9,-33.4),.72,.72),((s*1.05,Y+3.0,-33.0),.66,.66),((s*1.05,Y+.5,-32.9),.52,.55),((s*1.05,Y+.0,-32.7),.62,.95)],RR,'e0c0a0',9)
                b.loft([((s*1.75,Y+7.8,-35.6),.62,.62),((s*2.25,Y+6.4,-35.3),.50,.52),((s*2.35,Y+5.3,-34.6),.44,.44),((s*2.0,Y+5.2,-33.5),.36,.34)],RR,'e0c0a0',9)
            b.loft([((0,Y+3.4,-35.6),1.7,1.15),((0,Y+5.6,-35.7),1.45,1.0),((0,Y+7.6,-35.7),2.0,1.05),((0,Y+8.4,-35.7),1.2,.8),((0,Y+8.9,-35.7),.55,.55)],RR,'e0c0a0',12)
            with b.at((0,Y+8.55,-35.5)): visage(b,.78,42,RR,'e8c8a8')
            b.box((0,Y+10.0,-35.9),(1.9,2.6,1.1),RR,'d8b494',.25)
            # the sarcophagus, lid pushed aside from within
            b.box((0,F+.35,-22),(3.6,.7,6.6),RR,'c8a284',.08);b.box((0,F+1.3,-22),(2.9,1.3,5.8),RR,'e0c0a0',.08);b.box((0,F+1.96,-22),(2.3,.06,5.1),'glassdark','1a1210')
            with b.at((1.3,F+2.0,-21.3),(0,9,-16)): b.box((0,0,0),(2.9,.42,5.9),RR,'e8ccb0',.10);b.box((0,.25,0),(1.0,.12,4.4),RR,'d8b494',.05)
        b.loft([((np.cos(a)*1.5,Y+10.2+np.sin(a)*1.5,-36.2),.10,.08) for a in np.linspace(-.9,3.9,26)],'gold','f0c068',5,emit=.43)
        b.box((0,Y+5.0,-33.3),(.42,.14,.1),'gold','c89850');b.box((0,Y+4.6,-32.9),(8.2,.30,.16),'brushed','8a8078',.05,taper=1.);b.box((-1.9,Y+4.6,-32.9),(.22,1.5,.34),'gold','a88048',.04)
        for s in(-1,1):
            for i,z in enumerate((-10.4,-16.8,-23.3,-29.8)): # painted reliefs: the ring rising, breaking, falling, sleeping
                b.box((s*8.62,F+5.2,z),(.14,5.4,4.6),'sand','b07a50',.03);b.box((s*8.5,F+2.3,z),(.3,.3,5.0),RR,'e0c0a0');b.box((s*8.5,F+8.1,z),(.3,.3,5.0),RR,'e0c0a0');yy=F+[3.6,5.4,5.0,3.4][i]
                b.loft([((s*8.5,yy+np.sin(a)*1.25,z+np.cos(a)*1.25),.10,.07) for a in np.linspace([0,0,.5,2.7][i],[3.14,6.2,5.2,5.9][i],20)],'gold','e8b060',4,emit=.55);[b.box((s*8.5,F+3.1+.35*(j%3),z-1.8+.45*j),(.08,.9+.25*(j%2),.26),'paint',['2c5a6a','7a2a1c','2a2220'][j%3]) for j in range(4)];[b.rock((s*8.45,F+3.75+.35*(j%3)+.12*(j%2),z-1.8+.45*j),(.06,.13,.12),'paint','c88a58',1,0,1,0) for j in range(4)]
            b.box((s*4.6,F+.5,-30.6),(1.3,1.0,1.3),RR,'d8b494',.08);b.lathe([(.3,1.0),(.42,1.3),(.85,1.75),(.88,1.95),(.68,1.82)],'brushed','4a3c34',12,(s*4.6,F,-30.6));b.flame((s*4.6,F+1.8,-30.6),1.0,1.7);b.mark('fire',(s*4.6,F+3.0,-30.2))
            for i in range(26): z=-9-28*r.random();x=s*(8.3-r.random()*.9);candle(b,(x,F,z),.12+.4*r.random())
            for i in range(3): z=-12-24*r.random();q=.28+.2*r.random();b.lathe([(q*.5,0),(q,.35*q*3),(q*.9,q*2.4),(q*.45,q*3.0),(q*.6,q*3.3)],['gold','ring',RR][i%3],['c89850','d8ccb0','c88058'][i%3],10,(s*(7.2+.6*r.random()),F,z))
            for i in range(7): a=r.random()*6.28;q=r.random()**.6*1.5;b.rock((s*6.6+np.cos(a)*q,F+.42*(1-q/1.5)+.03,-34.6+np.sin(a)*q*1.3),(.12,.05,.12),'gold','e8b860',1,0,i,0)
        b.lathe([(.9,0),(.85,.12),(.02,.44)],'gold','c89850',10,(6.6,F,-34.6));b.lathe([(.9,0),(.85,.12),(.02,.44)],'gold','c89850',10,(-6.6,F,-34.6))
        dune(-4.5,-10.5,4.2,3.4,F+1.0);b.mark('warm',(0,F+5,-11));b.mark('cool',(0,F+9,-21));b.mark('warm',(0,F+8.5,-31.))

    # Dressed reveals, wedges carrying the broken lintel, then rain damage.
    for s in [-1,1]:
        for j in range(9):
            b.box((s*5.21,F+.72+j*1.45,-5.25),(1.02,1.417,.79+.064*cos(j*4)),STONE,W[j%4],.12)
        for j in range(7):
            a=pi*(j+.52)/14
            with b.at((s*5.39*cos(a),14.51+3.88*sin(a),-5.41),(0,0,s*(90-np.degrees(a)))):
                b.box((0,0,0),(.92,1.21,1.21),STONE,W[j%4],.1,taper=1.23)
        for x in [10.9,17.3]:
            for z in [-4.81,-4.49]:
                candle(b,(s*x+.51,F+3.36,z),.3)
        for i in range(12):
            y=2.06+i*3.29
            x=s*(30+1.18*sin(5*i))
            b.rock((x,y,-.72),(4.64,4.31,4.2),STONE,W[i%4],2,.18,.7)
        for i in range(8):
            grass(b,(s*(3+2.38*i),23.26,-.37),.95,5)
    with b.indoor():
        for s in [-1,1]:
            with b.at((0,Y,-35.6),k=(s,1,1)):
                for j in range(3):
                    shaft(b,[(1.95,.44*j+6.66,0,.86),(1.95,.44*j+6.79,0,.9),(1.89,.44*j+7.35,0,.75),(1.78,.44*j+7.62,0,.3)],W[j],14)
                shaft(b,[(2.03,5.15,1.68,.367),(1.86,5,2.24,.412),(1.72,4.97,2.67,.381),(1.67,4.94,2.95,.279)],PALE,12)
                for j in range(4):
                    x=1.39+.181*j
                    shaft(b,[(x,5.02,2.81,.112),(x,4.91,3.05,.113),(x,4.64,3.08,.105),(x,4.42,2.92,.086)],PALE,6)
                for j in range(4):
                    line(b,[(0,6.22+j*.54,1.21),(1,6.77+j*.48,1),(1.64,7.5+j*.29,.68)],.138,ASH if j!=2 else BRONZE,7,STONE)
                b.box((1.42,1.93,5.19),(.23,1.19,.16),METAL,BRONZE,.043)
                b.box((0,1.87,5.21),(2.91,.14,.17),STONE,ASH,.041)
        b.cyl((0,Y+6.93,-34.46),(0,Y+6.93,-34.15),.46,.41,METAL,EDGE,20)
    with b.indoor():
        for s in [-1,1]:
            for j in range(3):
                b.box((s*1.49,F+.83+.54*j,-22),(.14,.19,5.95),STONE,ASH,.046)
                b.box((s*1.66,F+.96,-19.11),(.26,1.39,.31),STONE,DARK,.055)
            for j in range(8):
                candle(b,(s*(2.13+.43*cos(j*1.53)),F,-20+j*.47),.23+.11*sin(j*4))
        b.cyl((0,Y+6.93,-34.17),(0,Y+6.93,-34.06),.31,.27,METAL,IRON,16)
    for part in [b.k,b.detv]:
        for d in part['s']:
            c=d['c'][...,:3]
            if d['u2'][0,0,1]>0:continue
            if c.mean()>.39:
                c[:]=np.mean(c,axis=2,keepdims=True)*np.array([.64,.555,.46])
            elif d['u2'][0,0,0] in (L['gold'],L['paint']):
                c[:]=hexc(BRONZE)
    for d in b.k['s']:
        if d['u2'][0,0,0]!=L[STONE]:continue
        x,y,z=d['p'].transpose(2,0,1)
        d['c'][...,:3]*=(.94-.23*(.5+.5*sin(2.2*x+z+.2*sin(y)))**5-.19*f(7,0,y))[...,None]
    out(b,'kingtomb')

def halo(b):
    # Radial section, swept through each intact length. The two raised
    # lips protect a wave-shaped cut into the face of the bronze.
    for start,end in [(-58,107),(128,155),(162,238)]:
        t=np.radians(np.linspace(start,end,int((end-start)*.63)+1))
        wave=.51*cos(29*t)
        rr=[(-2.04,-1.26),(-2.04,1.21),(-1.78,1.55),(-1.55,1.56),(-1.4,1.3),(-1,1.34),(wave-.18,1.38),(wave,1.16),(wave+.18,1.38),(1.29,1.33),(1.44,1.6),(1.96,1.61),(2.21,1.26),(2.19,-1.4),(-2.04,-1.26)]
        P=np.array([np.stack([(33+u)*cos(t),26+(33+u)*sin(t),-12+v+0*t],-1) for u,v in rr])
        P[:,0,:]+=b.r.normal(size=P[:,0].shape)*.27
        P[:,-1,:]+=b.r.normal(size=P[:,-1].shape)*.31
        C=hexc('624e3c')*(1+.16*sin(t*17)+.07*cos(t*53))[None,:,None]
        C=np.repeat(C,len(rr),axis=0)
        C[[2,3,10,11]]*=1.85
        C[7]*=.42
        skin(b,P[::-1],METAL,C[::-1],flat=True)
        for end_ in [0,-1]:
            row=P[::1 if end_==0 else -1,end_]
            b.tri([[row.mean(0),u,v] for u,v in zip(row,row[1:])],None,None,METAL,IRON)
        for a in np.arange(start+8,end-4,26):
            with b.at((33*cos(a*pi/180),26+33*sin(a*pi/180),-12),(0,0,a)):
                b.box((0,0,0),(4.61,1.31,3.57),METAL,BRONZE,.22)
                for s in [-1,1]:
                    b.cyl((s*1.47,0,1.65),(s*1.47,0,1.96),.274,.226,METAL,EDGE,8,smooth=False)
    # A broken cartouche caps the joint at the high point of the ring.
    with b.at((0,58.96,-11.71)):
        shaft(b,[(0,-2.74,0,.62,1.84),(0,-1.07,0,2.06,1.88),(0,1.65,0,2.61,1.83),(-.28,4.93,0,1.52,1.34),(-.65,6.88,0,.56,.94)],BRONZE,16,METAL,.67)
        b.cyl((0,.42,1.61),(0,.42,2.14),1.49,1.32,METAL,EDGE,24)
        b.cyl((0,.42,2.02),(0,.42,2.28),1.09,.94,METAL,IRON,24)
    for a in [0,pi/2,pi,pi*.76]:
        shaft(b,[(10*cos(a),26+10*sin(a),-8,1.8),(18*cos(a),26+18*sin(a),-11,.83),(29*cos(a),26+29*sin(a),-12,.84),(32*cos(a),26+32*sin(a),-12,1.68)],IRON,8,METAL,.68)

def hand(b):
    with b.at((-41,0,17),(0,14,0)):
        shaft(b,[(5,-18.68,-5,3.8,3.4),(2.6,-8,-2.4,3.3,3),(.6,0,-.4,2.74,2.4),(0,4.2,0,2.43,1.76)],DARK,24)
        for h in [1.73,3]:
            shaft(b,[(0,h,0,2.69,2.12),(0,h+.13,0,2.85,2.32),(0,h+.68,0,2.85,2.31),(0,h+.78,0,2.65,2.13)],BRONZE,24,METAL)
        a,y=np.meshgrid(np.arange(40)*pi/20,np.linspace(3.38,11.49,23))
        x=.24+sin(a)*np.interp(y,[3.38,5.74,8.03,10.27,11.49],[2.39,3.13,3.81,4.14,3.83])
        relief=.64*g(x-2+.41*(y-6),1.24)*g(y-6,2.23)+.59*g(x+2.16-.33*(y-7),1.31)*g(y-7,3.06)
        crease=.19*g(y-9+.36*x+.12*x*x,.173)+.124*g(y-7+.58*x,.19)
        z=.15+.61*f(6.8,11.45,y)+cos(a)*(1.5+.18*sin(y*1.51)+relief-crease-.33*g(x,1.32)*g(y-8,1.92))
        y+=.21*cos(x*3.19-2.91)*f(10.47,11.49,y)
        palm=np.stack([x,y,z],-1)
        skin(b,palm,STONE,hexc(ASH)*(1-1.28*crease)[...,None],wrap=True)
        row=palm[-1]
        b.tri([[row.mean(0),u,v] for u,v in zip(row,np.roll(row,-1,0))],None,None,STONE,ASH)
        for i,(x,length,curl) in enumerate([(-2.83,5.54,.66),(-.99,7.03,.405),(1.01,7.76,.28),(2.98,5.09,.46)]):
            xyz=np.array([x,10.47,.61])
            theta=.07+.27*curl
            rings=[(x*.74,9.37,.384,.51,.44),(*xyz,.944,.872)]
            for j,ratio in enumerate([.44,.317,.243]):
                d=norm(np.array([.066*x,cos(theta),sin(theta)]))
                xyz+=d*length*ratio
                w=[.945,.822,.705][j]
                for dist,size in [(-.81,.98),(-.36,1.03),(-.14,1.07),(.02,.968),(.19,1.01)]:
                    rings.append((*(xyz+d*dist),w*size,w*size*.921))
                theta+=curl
            for dist,w in [(.39,.586),(.54,.43),(.66,.145)]:
                rings.append((*(xyz+d*dist),w,w*.9))
            shaft(b,rings,ASH,15)
        shaft(b,[(1.61,4.83,.62,1.37,1.14),(3.33,6.21,1.22,1.54,1.23),(4.77,7.91,1.89,1.21,1.13),(5.16,8.57,2.32,1.22,1.03),(5.29,8.78,2.47,1.08,1),(5.49,9.26,2.82,.96,.96),(5.44,10.47,3.36,.89,.85),(5.37,10.89,3.57,.65,.64),(5.22,11.17,3.77,.22,.18)],ASH,20)
        for i in range(3):
            line(b,[(-2.77+i*1.88,10.41,-.56),(-1.91+i*1.43,7.76,-1.31),(-1.61+i*1.28,4.23,-1.36)],.205,ASH,7,STONE)

def lake_profile(P):
    # The central lip, chin and beard follow the shipped collision profile.
    # Stations in metres in the face frame, before lake tilt.
    old_y=np.arange(27)*.495
    old_z=np.array([11.392,11.54,11.766,11.999,12.339,12.758,13.179,13.823,14.08,14.283,14.358,14.358,14.259,14.054,14.021,13.883,13.676,13.994,15.162,16.112,16.111,15.131,14.256,15.334,15.973,15.505,14.681])
    x,y,z=P.transpose(2,0,1)
    weight=g(x,2.81)*f(8,11,z)*f(13.57,12.87,y)
    mid=y.shape[1]//2
    center=y[:,mid]
    indices=[0,14,19,22,24,26,30,35]
    target=np.array([0,7.425,8.91,9.405,10.89,11.88,12.87,center[35]])
    y+=weight*(np.interp(y,center[indices],target)-y)
    z+=weight*(np.interp(y,old_y,old_z)-z)

def sleeper():
    b=B(311)
    def stain(T,col):
        x,y,z=T.mean(1).T
        n=norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))
        water=.956305*y+.292372*z-9.6
        wet=f(4,-.35,water)
        stain=g(abs(x)-4.66-.37*sin(y*.91),.67)*f(23,20,y)*f(11,15,y)
        moss=np.clip(.62*f(.22,.87,n[:,1])+.68*g(water-.87,.78)+.13*(1+cos(x*3+sin(2*y))),0,.85)
        return ((1-moss[:,None])*col+moss[:,None]*hexc('66683f'))*(.97-.61*wet-.29*stain)[:,None]
    stain.fit_surface=lake_profile
    with b.at((0,-9.6,0),(-17,0,0)):
        skull(b,11,3,.8,stain,1.36)
        halo(b)
        for j in range(17):
            a=-1.32+j*.158
            p=(14.54*sin(a),29.66,15.61*cos(a)-.66)
            if j%4:grass(b,p,.95,4)
        for j in range(4):
            with b.at((9.51+j*.33,14.6+1.61*j,6.37),(2*j-3,21+3*j,-2)):
                b.box((0,0,0),(4.27-j*.35,1.53,2.17),STONE,W[j],.17)
                if j<3:b.rock((-1.46,.06,.74),(.78,.63,.51),STONE,DARK,2)
    hand(b)
    for d in b.k['s']:
        x,y,z=d['p'].transpose(2,0,1)
        if d['u2'][0,0,0]!=L[STONE]:continue
        lichen=g(y-1.12-.13*sin(x*4),.66)+.24*g(y-2.05,.35)
        c=d['c'][...,:3]
        c[:]=c*(1-.66*f(2,.19,y)-.16*(.5+.5*sin(2*x+.27*cos(y)))**4)[...,None]+hexc('53562e')*lichen[...,None]
    shaft(b,[(-37,-3.4,34,1.9,1.4),(-32,.1,38.5,1.9,1.4),(-26,.7,41,1.8,1.3),(-20,-2.2,42.5,1.6,1.2)],BRONZE,12,METAL,.61)
    line(b,[(-34,-.35,37.4),(-31,.72,40),(-25.5,1.18,42.19),(-22,-.05,42.71)],.27,EDGE)
    for x,y,z,w,h,d in [(25,-8.6,1,12,10.2,11),(31,-9.2,13,10.8,9.9,10),(15,-9.3,27,6,10.2,6),(-14,-9.3,28,6,10.2,6),(-26,-9.4,-3,12,10.1,11)]:
        b.rock((x,y,z),(w,h,d),'mossrock','686650',2,.13,.6,5)
        b.rock((x,.04,z),(3.08,.873,2.82),'mossrock','646044',2,.13,.53)
        if abs(x)>16:grass(b,(x,.61,z),1.16)
    for s in [-1,1]:
        for j in range(13):
            x=s*(4+.64*j)
            b.card((x,.18,14.48-abs(x)*.7),(.28*cos(j),1,.21),(1,.13,.02),1.1,1.03+.49*sin(j),'fern','5a562c',(0,1,0),.66,.19)
    for p in [(-40,.21,19.05),(-43,.27,17.32),(-32,.04,-8.68),(31,.09,-8.71)]:
        grass(b,p,1.14)
    for q in (-14,15):
        shaft(b,[(q,-1.8,27.5,1.16),(q,.66,27.5,.83),(q,1.44,27.5,.45),(q,1.79,27.5,.72)],ASH,16)
        bowl(b,(q,2.1,27.5),1.52)
    # The ferryman's skiff, clinker-built, with a lantern hanging off the stem.
    with b.at((33.5,.25,20.4),(5,28,-6)):
        shape=[(-2.3,.08,.61),(-1.5,.62,.22),(0,.8,.1),(1.4,.66,.2),(2.4,.082,.7)]
        for s in [-1,1]:
            for j in range(3):
                shaft(b,[(s*w*(.48+.201*j),h*.62+.14+.24*j,z,.097,.172) for z,w,h in shape],'73583e',6,'planks',.55)
            line(b,[(s*w,.85+h*.47,z) for z,w,h in shape],.058,'45372c',6,'planks')
        for z in [-.92,.64]:
            b.box((0,.63,z),(1.21,.08,.26),'planks','826246',.016)
        b.box((0,.21,0),(.83,.1,3.41),'planks','47362c')
        line(b,[(0,.31,2.1),(0,2.02,2.31),(0,2.02,2.59),(0,1.84,2.59)],.046,'534234',6,'planks')
        b.box((0,1.75,2.55),(.19,.26,.2),'paint','ffc078',emit=2.3)
        for y in [1.59,1.91]:b.box((0,y,2.55),(.26,.06,.25),METAL,BRONZE)
    out(b,'sleeper')

if __name__=='__main__': run([colossus,kingtomb,sleeper,mourner])

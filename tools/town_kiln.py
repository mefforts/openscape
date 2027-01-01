"""Kiln ward. Run in Blender in background. Optional -- 01 a c 00 e b d 02 03 gate 04
or -- pictures VIEW [keys...] to photograph exported meshes."""
import os,sys,math,random,contextlib
here=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,here)
import numpy as np
from math import pi,sin,cos,sqrt,atan2,degrees,hypot
import kit
from kit import B,hexc,norm,GAME

stone=['645f5c','77716a','706d69','646467','797572','555860','796b62','646268']
trim=['897d71','93887a','877c74','796e67','797773']
roof=['455364','526071','3e4c5a','464f60','596576','434859','625452']
rust=['804a37','97563d','734236','87503a','9a6046','634644']
timber=['59372b','694333','704934','624132','49322b']
iron='303039'; black='1d1e25'; edge='54535a'; brass='b57b4c'; coal='27242a'
S=(-1,1)
def pick(b,p):
    return b.rng.choice(p) if isinstance(p,list) else p
def u(b,a=0,c=1):return b.rng.uniform(a,c)
def shade(c,v):return np.minimum(1.,hexc(c)*v)
def det(b):return b.detail()
def col(b,p,d):
    if not b.low:b.colbox(p,d)
def box(b,p,d,c,l='brushed',v=0,solid=False,emit=0):
    if solid:col(b,p,d)
    if min(d)<.15 and not b.low and not b.det:
        with det(b):return box(b,p,d,c,l,v,False,emit)
    b.box(p,d,l,pick(b,c),0 if b.low else v,emit=emit)

# Three or four quadrilateral rings with offset shoulders. Each face has its own
# projection, the edge normal rolls to that of the next face across the bevel.
def skin(b,Q,c,l,wear=.0,ends=True):
    Q=np.asarray(Q,float)
    m=len(Q)
    V=Q.reshape(-1,3)
    ids=np.arange(len(V)).reshape(m,-1)
    a=ids[:-1].ravel();d=ids[1:].ravel()
    h=np.roll(ids,-1,1)
    I=np.stack((a,h[:-1].ravel(),h[1:].ravel(),d),1)
    if ends:I=np.concatenate((I,[ids[0,::-1],ids[-1]]))
    T=I[:,[0,1,2,0,2,3]].reshape(-1,3)
    P=V[T]
    N=norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))
    if N[0]@(P[0].mean(0)-V.mean(0))<0:
        P=P[:,::-1];N=-N
    C=np.broadcast_to(hexc(pick(b,c)),P.shape).copy()
    if wear:
        C*=np.where((N[:,1]>.25)[:,None,None],1+wear,1.)
    b.tri(P,None,None,l,np.clip(C,0,1))
def cut(b,p,d,c=stone,l='crag',v=.052,j=.0,solid=False,axis=2,back=True):
    """Worn block, bevel around both ends, optional irregular bedding."""
    if solid:col(b,p,d)
    if b.low:return box(b,p,d,c,l)
    if min(d)<.15 and not b.det:
        with det(b):return cut(b,p,d,c,l,v,j,axis=axis,back=back)
    D=np.roll(np.array(d)*.5,2-axis)
    v=min(v,min(D)*.43)
    A=np.array([[-1,-1,0],[1,-1,0],[1,1,0],[-1,1,0]])
    w=np.array([[u(b,.56,1.65) if j else 1] for i in A])
    k=A*D
    if j:k=k+b.r.uniform(-1,1,(4,3))*np.minimum(D*.12,j)
    t=k-A*w*v
    R=[t-(0,0,D[2]),k-(0,0,D[2]-v),k+(0,0,D[2]-v),t+(0,0,D[2])]
    if not back or b.hall or b.gate:R=R[1:]
    skin(b,np.roll(R,axis-2,2)+p,c,l,.23)
def beam(b,a,z,w,h=None,c=timber,l='boards',solid=False):
    a=np.array(a);z=np.array(z);e=z-a
    with b.at((a+z)/2,(-degrees(atan2(e[1],hypot(e[0],e[2]))),degrees(atan2(e[0],e[2])),0)):
        cut(b,(0,0,0),(w,h or w,np.linalg.norm(e)),c,l,.033,solid=solid,axis=0)
def stud(b,x,y,z,r=.054,c=brass):
    with det(b):b.cyl((x,y,z-.045),(x,y,z+.023),r,r*.72,'brushed',c,5,False)
def arc(b,x,y,z,r,R,n,h,c,l='brushed',a=0,f=2*pi,gap=0,bolts=False):
    for i in range(n):
        t=a+(f-a)*i/n;s=t+(f-a)/n
        def pt(w,k):return [x+w*cos(k),y+w*sin(k),z]
        if gap:t+=gap;s-=gap
        p=np.array([pt(r,t),pt(R,t),pt(R,s),pt(r,s)])
        if gap and not b.low:
            A=p+(p.mean(0)-p)*.16
            skin(b,[p-[0,0,h/2],p+[0,0,h/2-.04],A+[0,0,h/2]],c,l,.25)
        else:skin(b,[p-[0,0,h/2],p+[0,0,h/2]],c,l,ends=True)
        if bolts and not b.low:stud(b,*pt((r+R)/2,(s+t)/2)[:2],z+h/2,.048)
def door(b,x=0,lamp=1):
    with b.at((x,0,0)):
        cut(b,(0,-.68,.26),(2.08,1.65,.99),trim,'flags',.065,.035,True,1)
        cut(b,(-.09,-.75,.89),(1.73,1.62,.56),stone,'flags',.06,.03,True,1)
        if b.low:
            box(b,(0,1.24,-.12),(1.53,2.48,.26),'422c26','boards')
            arc(b,0,1.78,.04,.71,1.08,6,.38,trim,'crag',0,pi)
            if lamp:lantern(b,lamp*1.23,2.12,.54)
            return
        for s in S:
            for i in range(4):
                cut(b,(s*.91,.29+i*.435,.035),(.42,.436,.55),trim,'crag',.045,.019,back=False)
            cut(b,(s*.755,.97,-.034),(.124,1.76,.29),iron)
            cut(b,(s*.92,1.7,.078),(.53,.17,.65),iron)
        arc(b,0,1.76,.02,.72,1.116,9,.58,trim,'crag',0,pi,.005)
        arc(b,0,1.76,-.05,.625,.78,12,.29,iron,'brushed',0,pi,bolts=True)
        with b.at((0,0,.32)): b.extr([(-.11,2.43),(.11,2.43),(.206,2.96),(-.18,2.96)],.18,'brushed',iron,bev=.02)
        stud(b,0,2.74,.41,.09)
        # Rounded leaf, six split oak staves behind a captive wheel lock
        for i in range(6):
            X=(i-2.5)*.237;H=1.76+sqrt(.712**2-X**2)
            cut(b,(X,(.145+H)/2,-.194),(.237,H-.145,.24),['74412c','854932','693524'],'planks',.02)
        for y in (.36,1.05,1.88):
            cut(b,(-.045,y,-.034),(1.34,.153,.115),iron,v=.02)
            for X in (-.59,-.405,.43,.56):stud(b,X,y,.022,.039)
            cut(b,(-.69,y,.038),(.14,.29,.17),edge)
        b.cyl((0,1.33,-.1),(0,1.33,.06),.432,layer='brushed',tint=black,n=18)
        arc(b,0,1.33,.082,.327,.424,16,.107,'95613c')
        with det(b):
            for i in range(8):
                with b.at((0,1.33,.137),(0,0,i*45)):
                    cut(b,(0,.237,0),(.082,.38,.083),edge)
                    stud(b,0,.378,.03,.036)
        b.cyl((0,1.33,.108),(0,1.33,.228),.165,.118,'brushed',brass,8,False)
        if lamp:lantern(b,lamp*1.23,2.12,.54)
def lantern(b,x,y,z):
    with b.at((x,y,z)):
        if b.low:box(b,(0,.164,-.285),(.158,.164,.722),iron)
        if not b.low:
            b.mark('warm',(0,0,0))
            cut(b,(0,.472,-.3),(.154,.161,.91),iron)
            beam(b,(0,.22,-.56),(0,.48,-.09),.07,c=edge,l='brushed')
            with det(b):
                b.cyl((0,.25,0),(0,.48,0),.042,layer='brushed',tint=iron,n=6)
                for i in range(4):
                    with b.at(r=(0,90*i,0)):box(b,(.12,0,.12),(.04,.44,.04),iron)
            b.lathe([(.235,.167),(.236,.22),(.079,.416)],'brushed','74442f',8)
            b.lathe([(.071,-.32),(.204,-.231),(.22,-.17)],'brushed',iron,8)
        b.cyl((0,-.184,0),(0,.185,0),.178,layer='paint',tint='ffa445',n=8 if not b.low else 5,emit=1.6)
def window(b,x,y,w=.83,h=1.32):
    with b.at((x,y,0)):
        if b.low:
            if not b.hall:box(b,(0,0,.001),(w+.22,h+.29,.09),black)
        else:
            for s in S:
                cut(b,(s*(w/2+.079),0,-.117),(.19,h+.08,.56),trim,'crag',.036,.012,back=False)
                cut(b,(0,s*(h/2+.095),.015),(w+(.72 if s<0 else .57),.245,.57),trim,'crag',.046,.022,back=False)
                cut(b,(s*(w/2-.03),0,-.22),(.07,h,.182),iron,v=.012)
                cut(b,(s*(w/2+.096),-h/2-.186,.06),(.165,.367,.36),iron)
                stud(b,s*(w/2+.096),-h/2-.19,.24,.044)
            with det(b):
                for i in range(max(1,round(w/.54)-1)):
                    X=w*((i+1)/max(2,round(w/.54))-.5)
                    box(b,(X,0,-.199),(.059,h,.084),iron,v=.01)
                box(b,(0,h*.14,-.19),(w,.065,.08),iron,v=.01)
                for s in S:beam(b,(s*w/2,h/2-.29,-.12),(s*(w/2-.25),h/2,-.12),.106,c=iron,l='brushed')
        z=.05 if b.low else -.318
        b.poly([(-w/2,-h/2,z),(w/2,-h/2,z),(w/2,h/2,z),(-w/2,h/2,z)],[(0,1,2,3)],'paint','efa052',emit=.80,orient=False)

def wall(b,w,h,ops,base=0,north=False):
    # wall core is 36 cm behind the face
    if b.low:box(b,(0,(base+h)/2,-.205),(w,h-base,.41),'686263','ashlar')
    else:
        n=round((h-base)/.516);dy=(h-base)/n
        for i in range(n):
            y=base+dy*i;left=-w*.5
            for a,r,lo,hi in sorted(ops)+[(w*.5,0,-100,100)]:
                if y>=hi or y+dy<=lo:continue
                start=a-r*.5
                def run(L,R,Y,H):
                    if R-L<.035 or H<.035:return
                    count=max(1,round((R-L)/u(b,1.27,1.94)))
                    prev=L
                    for j in range(count):
                        end=L+(R-L)*(j+1+u(b,-.25,.25))/count if j<count-1 else R
                        deep=u(b,.39,.48)
                        C=pick(b,stone)
                        if Y<.7 and u(b)<(.67 if north else .32):C='525345'
                        cut(b,((prev+end)/2,Y+H/2,-.432+deep/2),(end-prev+.006,H+.002,deep),C,'basalt' if j%3 else 'crag',.047,.024,back=False)
                        prev=end
                run(left,start,y,dy)
                if lo>y:run(start,a+r*.5,y,lo-y)
                if hi<y+dy:run(start,a+r*.5,hi,y+dy-hi)
                left=a+r*.5
def shell(b,w,d,h,ports,doors=(),base=0,quiet=()):
    # windows keyed by compass, centre relative to face
    y0=-1.55 if not base else base
    col(b,(0,(y0+h)/2,0),(w,h-y0,d))
    if not b.low:box(b,(0,(h+y0)/2,0),(w-.72,h-y0,d-.72),'322f32','bricks')
    if not base:
        for i in range(4):
            with b.at(r=(0,90*i,0)):col(b,(0,-.63,[d,w,d,w][i]/2),([w,d,w,d][i],1.84,.166))
    if not base:cut(b,(0,-.63,0),(w+.16,1.84,d+.16),stone,'ashlar',.06,axis=1)
    for i,W in enumerate([w,d,w,d]):
        with b.at(r=(0,i*90,0)),b.at((0,0,[d,w,d,w][i]/2)):
            A=ports.get(i,[])
            holes=[(x,r+.09,y-H/2,y+H/2) for x,y,r,H in A]
            if i==0:holes.extend((x,1.53,0,2.48) for x,lamp in doors)
            if i in quiet:box(b,(0,(base+h)/2,-.217),(W,h-base,.434),'615953','ashlar')
            else:wall(b,W,h,holes,base,i==2)
            for a in A:window(b,*a)
            if not base and i not in quiet and not b.low:
                for j in range(int(W*.95)):
                    x=u(b,-W*.48,W*.48)
                    if i==0 and any(abs(x-X)<1.45 for X,L in doors):continue
                    b.rock((x,.012,.16),(.51,u(b,.19,.42),u(b,.29,.56)),'lightmoss' if i==2 or j%4==0 else 'lightearth','52503f' if i==2 else '504338',1)
            if i==0:
                for x,L in doors:door(b,x,L)
    for X in S:
        for Z in S:
            with b.at((X*(w/2-.14),0,Z*(d/2-.14))):
                if not base:buttress(b,min(h-.15,3.45))
                if h>3.75 or base:
                    Y=base or 3.25
                    cut(b,(0,(h+Y)/2,0),(.51,h-Y+.05,.54),timber,'boards',.051,solid=True,axis=0)
                    if not b.low:
                        for y in (Y+.32,h-.32):cut(b,(0,y,0),(.601,.227,.626),iron)
def buttress(b,h):
    col(b,(0,(h-1.55)/2,0),(.94,h+1.55,.92))
    if b.low:
        if b.hall:return box(b,(0,(h-1.55)/2,0),(.93,h+1.55,.94),stone,'ashlar')
        box(b,(0,.01,0),(1.08,3.12,1.09),stone,'ashlar')
        box(b,(0,(h+1.49)/2,0),(.85,h-1.49,.84),trim,'ashlar')
        return
    cut(b,(0,-.54,0),(1.18,2.02,1.09),stone,'basalt',.07,.05)
    n=round((h-.47)/.53)
    for i in range(n):
        w=u(b,.96,1.15)-i*.52/n
        cut(b,(0,.47+(i+.5)*(h-.47)/n,0),(w+(.11 if i%2 else 0),(h-.47)/n,w+(.12 if not i%2 else 0)),trim,'crag',.078,.068,axis=1)
    cut(b,(0,h-.095,0),(.844,.206,.84),iron,v=.036)


def slope(b,x0,y0,x1,y1,z,d,c=roof,tiles=True,th=.4,spacing=1.04):
    length=hypot(x1-x0,y1-y0)
    with b.at(((x0+x1)/2,(y0+y1)/2,z),(0,0,degrees(atan2(y1-y0,x1-x0)))):
        # +x runs upslope, negative y on the underside
        cut(b,(0,-th*.45,0),(length+.125,th,d),c if b.low else '382f30','slates',.054,solid=True,axis=1)
        if b.low:
            if b.hall:return
            for s in S:box(b,(0,-th*.46,s*d*.5),(length+.265,.37,.31),timber,'boards')
            return
        for s in S:
            cut(b,(0,-th*.56,s*(d/2-.04)),(length+.14,th*.87,.278),timber,'boards')
            if tiles:
                for x in [-.43*length,.075*length,.405*length]:
                    cut(b,(x,-th*.5,s*(d/2-.04)),(.21,th+.1,.34),iron)
                    stud(b,x,-th*.5,s*(d/2+.13),.057)
        if not tiles:return
        rows=max(1,round(length/(spacing*.79)));m=max(2,round(d/spacing))
        for i in range(rows):
            x=(i+.5)*length/rows-length/2
            a=-d*.5-.16
            for j in range(m+(i%2)):
                e=min(d*.5+.16,a+(d+.32)/m*(.5 if j==0 and i%2 else 1))
                if e-a<.08:continue
                with b.at((x+u(b,-.04,.04),.096+u(b,0,.038),(a+e)/2),(u(b,-2,2),u(b,-1,1),-4)):
                    cut(b,(0,0,0),(length/rows+.128,.166,e-a-.005),c if u(b)>.073 else rust,'scales',.032,.015,axis=1,back=False)
                a=e
def gable(b,w,d,y,dy,peak=0,c=roof,over=.66,kink=.18,spacing=1.04,vent=True):
    D=d+over*2
    # one sag at the change of pitch on each half
    for s in S:
        X=s*(w/2+over);t=.46;y0=y-.012
        mid=X+(peak-X)*t;my=y0+dy*t-kink
        with b.at(k=(1 if s<0 else -1,1,1)):
            slope(b,-abs(X),y0,-s*mid,my,0,D,c,spacing=spacing)
            slope(b,-s*mid,my,-s*peak,y0+dy,0,D,c,spacing=spacing)
        b.extr([(X,y-.32),(mid,y-.32),(mid,my-.13),(X,y-.13)],d-.06,'bricks','543f39')
        b.extr([(mid,y-.32),(peak,y-.32),(peak,y+dy-.13),(mid,my-.13)],d-.06,'bricks','543f39')
        cut(b,(s*(w/2+.11),y-.233,0),(.302,.37,D),timber,'boards',axis=0)
    n=1 if b.low else round(D/1.03)
    for j in range(n):
        cut(b,(peak,y+dy+(-.061 if b.low else .051),(j-(n-1)/2)*(D+.42)/n),(.604,.532 if b.low else .365,(D+.42)/n-.008),rust if c==rust else roof,'brushed',.067,.024,axis=1)
    for s in S:
        with b.at(r=(0,0 if s==1 else 180,0)),b.at((0,y,d/2)):
            q=peak*s
            if not b.low and s>0:
                with b.at((q,dy-.197,over+.132),(0,0,45)):
                    cut(b,(0,0,0),(.474,.477,.277),iron,v=.045)
                    stud(b,0,0,.141,.111)
            cut(b,(0,-.176,.058),(w+.67,.381,.37),timber,'boards')
            if b.low:
                if b.hall:continue
                cut(b,(q,dy*.43,.077),(.31,dy+.13,.262),timber)
                if dy>1.94 and vent:b.cyl((q,dy*.397,.13),(q,dy*.397,.44),min(.92,dy*.21),layer='brushed',tint=iron,n=7)
                continue
            cut(b,(q,dy*.43,.077),(.28,dy+.13,.262),timber,'boards')
            for g in S:
                beam(b,(q,.006,.086),(g*w*.292,dy*.34,.086),.22)
                beam(b,(g*(w/2-.57),-.89,.147),(g*(w/2+.389),-.13,.147),.225)
                for X,Y in [(g*(w/2-.57),-.796),(g*w*.29,dy*.34)]:stud(b,X,Y,.262,.073)
            if vent and dy>1.94:
                with b.at((q,dy*.397,.23),k=min(1.4,dy*.31)):
                    b.cyl((0,0,-.06),(0,0,.169),.604,layer='brushed',tint=black,n=16)
                    arc(b,0,0,.16,.5,.721,12,.28,rust,'brushed',gap=.006,bolts=s>0)
                    for j in range(-2,3):
                        cut(b,(0,j*.18,.208),(sqrt(.96-(j*.36)**2),.087,.128),edge)
def stack(b,x,z,y,H,w=1.25,pots=1):
    with b.at((x,y,z)):
        col(b,(0,H*.5,0),(w,H,w))
        if b.low:
            box(b,(0,H*.5,0),(w,H,w),'544542','bricks')
            box(b,(0,H-.32,0),(w+.31,.46,w+.31),iron)
        else:
            n=max(2,round((H-.71)/.412))
            for i in range(n):
                v=(H-.71)/n
                with b.at((.087*i/n,(i+.5)*v,0),(0,90*(i%2),0)):
                    for s in S:cut(b,(0,0,s*w*.247),(w+u(b,0,.047),v+.01,w*.5),shade(pick(b,['735146','644841','65524b','76615a']),1-.63*(i/n)**3),'bricks',.045,.026,axis=1)
            for Y in (H-.82,H-1.77):cut(b,(.07,Y,0),(w+.152,.178,w+.146),iron)
            cut(b,(.06,H-.244,0),(w+.306,.343,w+.302),iron)
            box(b,(.064,H-.56,0),(w*.61,.32,w*.61),'952514','paint',emit=.39)
            for i in range(4):
                with b.at((.06,H-.56,0),(0,90*i,0)):
                    for X in S:box(b,(X*w*.096,0,w*.411),(.081,.42,.099),iron)
            for i in S:
                for j in S:cut(b,(.066+i*w*.39,H-.542,j*w*.39),(.29,.394,.29),coal)
        for i in range(1 if b.low and b.hall else pots):
            r=w*.334/pots**.66;h=u(b,.39,.93)
            with b.at(((i-(pots-1)/2)*w*.46+.062,H-.135,0)):
                if b.low:b.cyl((0,0,0),(0,.71,0),r,layer='brushed',tint=iron,n=6)
                else:vessel(b,[(r*1.2,0),(r,.14),(r,h),(1.18*r,h+.04),(r*1.15,h+.17),(.8*r,h+.17),(.69*r,.23)],'brushed',['744736','6b4538','483532',iron,iron,black,'100f14'])
def out(b,name):
    def count(k):return sum(len(d['p']) for group in k.values() for d in group)
    P=np.concatenate([d['p'] for k in (b.k,b.detv) for d in k['s']]).reshape(-1,3)
    print(name,'near',count(b.k)+count(b.detv),'det',count(b.detv),'far',count(b.farv),'colliders',len(b.col),'bounds',P.min(0).round(2),P.max(0).round(2),flush=True)
    if 'check' not in sys.argv:b.even();b.save(name,0 if 'draft' in sys.argv else 2.1,14)
def build(name,fn):
    # All edge profiles here are explicit. Leave the parent pipeline unchanged.
    original=kit.CRISP
    try:
        kit.CRISP=False
        generate(name,fn)
    finally:
        kit.CRISP=original
def generate(name,fn):
    b=Foundry(171);b.hall=name.endswith('_02');b.gate=name=='tk_gate_kiln'
    for b.low in (False,True):
        b.rng=random.Random(name)
        with b.far() if b.low else contextlib.nullcontext():fn(b)
    out(b,name)



# Inspection cameras. Use the material reader from preview.py on the actual glb.
def photo(keys,view,sz=560):
    import bpy,mathutils,runpy
    from PIL import Image
    sys.argv=['blender','--']
    api=runpy.run_path(os.path.join(here,'preview.py'))
    sc=api['S'];dest=api['OUT'];night='night' in view
    sc.cycles.samples=3 if sz<780 else 9
    sc.cycles.max_bounces=2
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94
    sc.render.resolution_percentage=100
    sc.render.resolution_x=sz;sc.render.resolution_y=sz
    for key in keys:
        if key not in names:continue
        for ob in list(bpy.data.objects):bpy.data.objects.remove(ob)
        name=names[key]
        bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models',name+'.glb'))
        P=[]
        def light(kind,pos,power,color):
            l=bpy.data.lights.new('key',kind);l.energy=power;l.color=color
            o=bpy.data.objects.new('key',l);sc.collection.objects.link(o);o.location=pos
            return o
        for ob in list(bpy.data.objects):
            if ob.type=='MESH':
                ob.hide_render=ob.name.split('.')[0] not in (['far'] if 'far' in view else ['mesh','det'])
                if ob.hide_render:continue
                api['opt'].update(_col=ob.data.color_attributes[0].name,_uv=ob.data.uv_layers[1].name)
                for s in ob.material_slots:s.material=api['material']('s')
                P.extend([ob.matrix_world@mathutils.Vector(q) for q in ob.bound_box])
            elif night and ob.name.startswith(('at_warm','at_fire')):
                light('POINT',ob.location,78 if 'warm' in ob.name else 253,(1,.34,.09)).data.shadow_soft_size=.42
        top=max(p.z for p in P);w=max(p.x for p in P)-min(p.x for p in P);z=-min(p.y for p in P)
        bpy.ops.mesh.primitive_plane_add(size=500,location=(0,0,0))
        mat=bpy.data.materials.new('street');mat.diffuse_color=(.095,.085,.078,1);bpy.context.object.data.materials.append(mat)
        world=bpy.data.worlds.new('sky');sc.world=world;world.use_nodes=True
        sky=world.node_tree.nodes['Background']
        sky.inputs[0].default_value=(.029,.046,.122,1) if night else (.4,.53,.735,1)
        sun=light('SUN',(0,0,20),.46 if night else 3.95,(.48,.61,1) if night else (1,.829,.663))
        sun.rotation_euler=(.88,0,2.47 if view=='back' else -.74);sun.data.angle=.095
        cam=bpy.data.cameras.new('eye');o=bpy.data.objects.new('eye',cam);sc.collection.objects.link(o);sc.camera=o
        dist=80 if 'far' in view else 10
        t=(0,0,top*.446);extent=max(top,w)
        o.location=(dist*.305,-z-dist*.953,1.7)
        cam.lens=36*dist/(extent*1.16)
        if view in ['back','hero']:
            cam.lens=48
            o.location=mathutils.Vector(t)+mathutils.Vector((-.68,.82,.48) if view=='back' else (.65,-.88,.47)).normalized()*extent*2.03
        if view=='close':
            t=(0,-z+1,1.97);o.location=(1.8,-z-4.5,1.7);cam.lens=29
        o.rotation_euler=(mathutils.Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.join(dest,key+'_'+view+'.jpg')
        bpy.ops.render.render(write_still=True)
def floorbeam(b,w,d,y):
    cut(b,(0,y,0),(w,.32,d),'563d32','boards',.058,solid=True,axis=1)
    if not b.low:
        cut(b,(0,y+.096,0),(w+.074,.126,d+.1),iron,v=.019,axis=1)
        for s in S:
            for t in S:
                x=s*(w/2-.69)
                beam(b,(x,y-.927,t*(d/2-.76)),(x,y-.095,t*(d/2+.043)),.257)
                cut(b,(x,y-.278,t*(d/2-.29)),(.341,.291,1.06),timber,'boards')
                stud(b,x,y-.271,t*(d/2+.26),.082)
def loft(b,w,d,y,h,ports,color='916f58',close=()):
    # panelled upper floors, with leaning braces housed into the waist beam
    col(b,(0,y+h/2,0),(w,h,d))
    floorbeam(b,w+.23,d+.23,y)
    for i,W in enumerate([w,d,w,d]):
        with b.at((0,y,0),(0,i*90,0)),b.at((0,0,[d,w,d,w][i]/2)):
            A=ports.get(i,[])
            if b.low and b.hall:box(b,(0,h/2,-.22),(W,h,.44),color,'bricks')
            left=-W/2
            for X,Y,R,H in sorted(A)+[(W/2,0,0,0)]:
                right=X-R*.5
                def panel(a,c,bot,top):
                    if c-a<.04 or top-bot<.04 or (b.low and b.hall):return
                    box(b,((a+c)/2,(top+bot)/2,-.223),(c-a,top-bot,.44),color,'bricks' if color!='916f58' else 'plaster')
                panel(left,right,0,h)
                if i not in close and right-left>1.06:
                    s=1 if left+right<0 else -1
                    n=math.ceil((right-left)/2.2)
                    for j in range(n):
                        a=left+(right-left)*j/n;c=left+(right-left)*(j+1)/n
                        if j and not b.low:cut(b,(a,h/2,.039),(.213,h,.244),timber,'boards')
                        if s<0:a,c=c,a
                        if not b.low:beam(b,(a+s*.14,.137,.058),(c-s*.13,h-.26,.058),.201)
                        s=-s
                if R:
                    panel(right,X+R/2,0,Y-H/2)
                    panel(right,X+R/2,Y+H/2,h)
                    if not b.low:box(b,(X,Y,-.456),(R+.12,H+.16,.222),black)
                    window(b,X,Y,R,H)
                left=X+R/2
            cut(b,(-W/2,h/2,0),(.365,h,.356),timber,'boards')
            if not b.low:
                cut(b,(0,h-.157,.038),(W,.256,.23),timber,'boards')
                for k in S:
                    cut(b,(-W/2,h/2+(h/2-.32)*k,0),(.405,.268,.412),iron)
                    stud(b,-W/2,h/2+(h/2-.32)*k,.217,.074)
def awning(b,x,y,z,w,d,dy=.62,c=rust):
    with b.at((x,y,z),(0,90,0)):
        slope(b,-d,0,.21,dy,0,w,c,th=.268,spacing=.86)
        for s in S:
            with b.at((0,0,s*(w/2-.162))):
                beam(b,(0,-.97,0),(-d+.13,-.16,0),.157)
                cut(b,(-d*.41,-.266,0),(d+.14,.184,.186),timber,'boards')
def bench(b,x,z,w=1.69,h=.83):
    with b.at((x,0,z)):
        col(b,(0,(h-1.55)/2,0),(w,h+1.55,.64))
        cut(b,(0,h-.1,0),(w,.2,.72),timber,'boards',.036,.019)
        for s in S:
            cut(b,(s*(w/2-.229),(h-1.74)/2,0),(.252,h+1.36,.56),timber,'boards')
            if not b.low:
                cut(b,(s*(w/2-.229),h-.132,0),(.138,.269,.78),iron)
                stud(b,s*(w/2-.229),h-.147,.399)
        if not b.low:
            with b.at((-.22,h,.06),(0,-19,0)):
                cut(b,(-.26,.112,0),(.215,.207,.426),edge)
                beam(b,(-.31,.105,0),(.488,.043,0),.076,c='975b3b')
            for i in range(3):cut(b,(w/2-.31,h+.082+(i//2)*.155,-.17+(i%2)*.19+(i//2)*.08),(.43,.15,.181),['766057','574c49'],'brushed')
def shop(b):
    shell(b,6.91,6.03,3.49,{0:[(-1.86,1.7,1.76,1.33),(2.29,1.72,.67,1.29)],1:[(-.92,1.69,.68,1.31)],3:[(-.64,1.68,.68,1.35)]},[(.54,1)])
    with b.at((-.16,0,.1)):
        loft(b,7.46,6.47,3.43,2.79,{0:[(-1.81,1.37,.84,1.52),(-.53,1.37,.84,1.52)],2:[(.63,1.41,1.08,1.32)]})
        gable(b,7.46,6.47,6.22,3.65,-1.06,over=.596,kink=.46,spacing=1.26)
    with b.at((.019,0,-3.513),(0,180,0)):rack(b,0,0,3.093)
    sign(b,1.545,5.77,3.335)
    stack(b,2.32,-.64,5.99,5.53,1.57,2)
    bench(b,-1.92,3.61,2.25,.921)
    awning(b,-1.92,2.714,3.04,2.68,1.41,.57)


def chain(b,x,y,z,length,r=.104):
    if b.low:
        box(b,(x,y-length*.5,z),(r,length+.06,r),iron)
        return
    # forged structural spine keeps the load attached when detail is culled
    if length>.56:b.box((x,y-length*.5,z),(.153,length+.055,.153),'brushed',iron)
    n=round(length/(r*1.69))
    with det(b):
        for i in range(n):
            with b.at((x,y-(i+.5)*length/n,z),(0,71*(i%2)-14,0)):
                # oblong welded links
                A=np.arange(8)*pi/4
                V=np.stack((np.cos(A)*r*.71,np.sin(A)*r*1.12,np.zeros_like(A)),1)
                D=np.stack((np.cos(A),np.sin(A),np.zeros_like(A)),1)*r*.235
                Q=np.stack([V+D,V+[0,0,r*.236],V-D,V-[0,0,r*.236]],1)
                # sides of a closed tube
                skin(b,np.concatenate([Q,Q[:1]]),edge,'brushed',ends=False)
def sign(b,x,y,z):
    with b.at((x,y,z)):
        cut(b,(0,0,.31),(1.86,.173,.179),iron)
        for s in S:
            cut(b,(s*.642,0,.135),(.19,.225,.66),iron)
            chain(b,.52*s,-.045,.324,.67)
        with b.at((0,-1.18,.319),(0,0,-4)):
            cut(b,(0,0,0),(1.56,1.064,.187),'432f29','boards')
            if b.low:return
            for s in S:
                cut(b,(s*.689,0,0),(.117,1.118,.25),iron)
                for j in S:stud(b,s*.689,j*.364,.127)
            with b.at((0,-.043,.118)):
                b.extr([(-.572,.208),(-.189,.025),(.386,.025),(.51,.215),(.55,.321),(-.247,.321),(-.247,.218)],.083,'brushed',brass)
                b.extr([(-.166,.047),(.34,.047),(.247,-.145),(-.088,-.145)],.093,'brushed',brass)
                b.extr([(-.113,-.11),(.267,-.11),(.441,-.269),(-.296,-.269)],.104,'brushed',brass)
def balcony(b,x,y,z,w,d):
    with b.at((x,y,z)):
        cut(b,(0,-.17,d/2),(w,.34,d+.29),timber,'boards',.06,solid=True,axis=1)
        cut(b,(0,.91,d),(w+.19,.167,.18),timber,'boards')
        for s in S:
            X=s*(w/2-.12)
            cut(b,(X,.332,d),(.218,1.49,.23),timber,'boards',solid=True)
            cut(b,(X,.898,d/2),(.17,.172,d),timber,'boards')
            if b.low:continue
            cut(b,(X,1.067,d),(.244,.187,.26),iron)
            beam(b,(X,-1.242,0),(X,-.238,d-.03),.236)
            beam(b,(X,.05,0),(X,.848,d),.155)
            stud(b,X,-.175,d+.132,.071)
            for a in [-.06,.78]:cut(b,(X,a,d),(.261,.112,.28),iron)
        if not b.low:
            n=max(2,round(w/.82))
            for i in range(n):
                X=(i+.5-n/2)*w/n
                beam(b,(X-w/n/2,.06 if i%2 else .81,d),(X+w/n/2,.81 if i%2 else .06,d),.128,c=edge,l='brushed')
                if i:cut(b,(X-w/n/2,.45,d),(.123,.902,.124),timber,'boards')
def narrow(b):
    shell(b,4.78,4.36,3.68,{0:[(1.19,1.68,.57,1.14)],1:[(-.32,1.725,.69,1.41)],3:[(.62,1.72,.63,1.14)]},[(-.51,-1)])
    loft(b,5.21,4.61,3.58,3.23,{0:[(0,1.42,.91,1.92)],2:[(.42,1.74,.78,1.46)]},'665451')
    with b.at((.194,0,-.16)):
        loft(b,5.56,4.85,6.81,2.92,{0:[(.59,1.375,1.29,1.414)],1:[(-.39,1.378,.74,1.35)]})
        gable(b,5.56,4.85,9.73,4.7,.64,rust,.528,.69,1.37)
    crown(b,.834,14.471,2.888)
    with b.at((-2.895,0,.866),(0,-90,0)):rack(b,0,0,1.954)
    balcony(b,0,3.78,2.29,3.51,1.04)
    stack(b,-1.683,-.94,9.45,4.358,1.298)
    bench(b,1.212,2.595,1.18,.54)
def row(b):
    # Two party walls share the same stone base, upper storeys settle inwards
    shell(b,8.72,4.24,3.29,{1:[(.42,1.59,.72,1.23)],3:[(-.27,1.69,.78,1.32)]},[(-1.592,1),(1.632,0)])
    for s in S:
        h=3.19 if s<0 else 2.51
        with b.at((s*2.186,0,s*.092)):
            loft(b,4.364,4.56,3.25,h,{0:[(s*.173,h*.48,1.205,1.25)],2:[(-s*.206,h*.48,.76,1.21)]},'916f58' if s<0 else '785c4d')
            gable(b,4.36,4.56,3.25+h,3.59 if s<0 else 2.47,-s*.51,roof if s<0 else rust,.43,.28,1.48,False)
    stack(b,.01,-1.14,5.57,4.32,1.16)
    bench(b,3.331,2.56,1.233,.62)
def wood(b,x,z,w,h=1.32):
    with b.at((x,0,z)):
        col(b,(0,(h-1.55)/2,0),(w,h+1.55,.923))
        cut(b,(0,-.612,0),(w,1.6,.881),stone,'basalt')
        if b.low:return box(b,(0,h/2,0),(w,h,.94),timber,'boards')
        for s in S:
            cut(b,(s*(w/2-.086),h*.482,0),(.172,h+.19,.65),timber,'boards')
        count=round((w-.32)/.313);r=(w-.32)/(2*count)
        for j in range(round((h-.2)/(1.72*r))):
            for i in range(count-j%2):
                X=r*(2*i+1+j%2-count)
                Y=.173+r+j*1.72*r
                Z=u(b,.39,.59)
                b.cyl((X,Y,-.47),(X,Y,Z),r,r*.98,'bark',pick(b,timber),7,False)
                b.cyl((X,Y,Z-.02),(X,Y,Z+.012),r*.763,layer='boards',tint=pick(b,['975f3e','b08055','af805e']),n=6,smooth=False)
def croft(b):
    shell(b,7.44,6.36,3.63,{0:[(-2.282,1.695,.781,1.31),(1.94,1.608,1.29,1.124)],2:[(.47,1.92,1,1.09)],1:[(-.64,1.79,.827,1.44)],3:[(-1.4,1.88,.74,1.12)]},[(-.367,1)])
    with b.at(r=(0,90,0)):gable(b,6.36,7.44,3.63,2.591,-.713,rust,.764,.292,1.07)
    mend(b)
    with b.at((1.358,0,-3.63),(0,180,0)):rack(b,0,0,2.484)
    col(b,(0,3.38,3.438),(7.88,.312,.52))
    stack(b,-2.208,-.62,3.59,4.4,1.564,2)
    awning(b,.002,2.855,3.16,3.105,1.48,.598,roof)
    bench(b,-2.36,3.606,1.796,.598)
    with b.at((3.72,0,1.73),(0,90,0)):wood(b,0,.549,1.98)


def anvil(b,x,z,f=1):
    with b.at((x,0,z),k=f):
        col(b,(0,(1.17-1.55/f)/2,0),(1.13,1.17+1.55/f,.62))
        b.lathe([(.432,-1.55/f),(.375,.15),(.331,.697)],'bark','503329',8,smooth=False)
        if not b.low:
            with det(b):
                for r,y in [(.39,.13),(.35,.524)]:
                    b.cyl((0,y,0),(0,y+.099,0),r,layer='brushed',tint=iron,n=8,smooth=False)
        cut(b,(0,.738,0),(.692,.14,.528),iron)
        cut(b,(0,.915,0),(.361,.332,.326),iron)
        cut(b,(.051,1.144,0),(.894,.227,.432),edge,v=.043)
        b.cyl((-.34,1.13,0),(-.842,1.222,0),.176,.028,'brushed',edge,8)
        if not b.low:
            for s in S:beam(b,(s*.237,.81,0),(s*.121,1.072,0),.192,.274,iron,'brushed')
def coalpile(b,x,z,w=1.81):
    with b.at((x,0,z)):
        col(b,(0,-.22,0),(w,2.69,1.25))
        cut(b,(0,-.46,0),(w,2.039,1.34),'464043','basalt')
        if not b.low:
            for s in S:
                cut(b,(s*(w/2-.097),.442,0),(.204,1.32,1.47),timber,'boards')
                for i in range(3):
                    cut(b,(0,.144+i*.249,.639*s),(w,.235,.145),timber,'boards')
            for i in range(42):
                X=u(b,-w*.416,w*.416);Z=u(b,-.51,.51)
                b.rock((X,.916+.254*cos(3*X/w)-.543*Z**2,Z),(.25,.212,.245),'obsidian',pick(b,[black,coal,'393542','2f303a']),1)
def yard(b):
    with b.at((-1.167,0,-.26)):
        shell(b,6.48,4.86,3.31,{0:[(-1.36,1.56,1.204,1.219)],1:[(-.54,1.79,.85,1.286)],2:[(-.356,1.683,1.071,1.113)],3:[(.58,1.831,.81,1.21)]},[(.863,1)])
        gable(b,6.48,4.86,3.31,2.016,1.12,roof,.637,.328,1.039)
        stack(b,-2.145,.78,3.201,3.58,1.833)
        bench(b,-1.471,2.958,1.785,.772)
    with b.at((2.063,0,-.789),(0,90,0)):
        awning(b,0,2.31,0,3.681,3.195,.832,rust)
        for s in S:
            cut(b,(s*1.589,.559,2.919),(.286,4.226,.29),timber,'boards',solid=True)
            cut(b,(s*1.589,-.499,2.919),(.497,2.096,.509),stone,'crag')
            beam(b,(s*1.589,1.291,2.915),(s*.746,2.097,2.915),.21)
    with b.at((-4.987,0,.52),(0,-90,0)):rack(b,0,0,2.276)
    anvil(b,3.003,1.785,1.079)
    coalpile(b,3.281,-1.848)
    wood(b,4.984,2.251,1.647)
def furnace(b,x,z,w=2.32):
    with b.at((x,0,z)):
        cut(b,(0,-.366,0),(w,2.397,1.547),stone,'basalt',.08,solid=True)
        cut(b,(0,.882,0),(w+.22,.217,1.65),iron)
        cut(b,(0,1.533,-.582),(w,1.5,.44),coal,'clinker',solid=True)
        for s in S:
            cut(b,(s*(w/2-.186),1.478,-.051),(.435,1.263,1.392),stone,'bricks',solid=True)
        box(b,(0,1.347,-.328),(w-.77,.674,.131),'ad3314','paint',emit=.55)
        if not b.low:
            for i in range(-3,4):
                cut(b,(i*.175,1.414,.036),(.09,1.061,.11),iron)
                b.rock((i*.176,1.034,.381),(.185,.151,.236),'clinker','6b2517',1)
        b.box((0,2.52,-.021),(w+.194,1.371,1.681),'brushed','5c4036',taper=.57)
        col(b,(0,2.52,-.021),(w,1.371,1.48))
        cut(b,(0,1.977,0),(w+.319,.234,1.761),iron)
def forge(b):
    with b.at((-1.79,0,-.251)):
        shell(b,5.04,5.43,3.53,{0:[(-1.12,1.732,.71,1.37)],3:[(.341,1.55,.805,1.19)],2:[(-.54,1.883,.818,1.113)]},[(.512,1)])
        with b.at(r=(0,90,0)):gable(b,5.43,5.04,3.53,3.638,.41,roof,.623,.36,1.223)
        bench(b,-1.185,3.286,1.368,.663)
    # The open shop has a raking roof, an independent hearth and a covered work wall.
    with b.at((.53,0,-.34)):
        with b.at(k=(-1,1,1)):slope(b,-4.443,2.79,.052,4.442,0,5.762,rust,spacing=1.15)
        cut(b,(3.934,2.619,0),(.262,.301,5.933),timber,'boards',solid=True)
        for s in S:
            with b.at((3.916,0,s*2.415)):
                cut(b,(0,.664,0),(.337,4.433,.337),timber,'boards',solid=True)
                buttress(b,1.363)
                beam(b,(0,1.643,0),(-1.203,2.862,0),.24)
                beam(b,(0,1.713,0),(0,2.6,-s*.84),.205)
        furnace(b,2.256,-1.537)
        stack(b,2.251,-1.655,2.77,4.74,1.415,2)
        with b.at((.705,0,.652),(0,90,0)):bench(b,0,0,2.654,.914)
        anvil(b,1.97,2.82,1.18)
    with b.at((-4.855,0,1.025),(0,-90,0)):rack(b,0,0,1.867)
    wood(b,4.179,-3.625,1.995,1.44)


def casting(b):
    # angle of the tear at each level, degrees east of the centreline
    P=[(4.24,3.07,31),(4.54,3.24,30),(4.51,3.51,32),(4.07,3.76,34),
       (3.91,4.191,29),(3.97,4.28,30),(3.88,4.442,31),(3.49,5.19,39),
       (3.312,5.823,36),(3.05,6.722,43),(2.96,7.85,39),(2.81,8.194,40),
       (2.93,8.24,40),(2.9,8.454,40),(2.72,8.54,40),(2.59,8.99,40),
       (2.21,9.478,40),(1.52,9.822,40),(1.296,9.96,40),(1.397,10.141,40),(.71,10.32,40)]
    green='527064'
    if b.low:
        b.lathe([(r,h) for r,h,a in P[::3]],'brushed','70513d',12)
        for a,h,r in [(34,3.62,4.256),(36,4.82,3.756),(39,5.94,3.277),(41,7.166,3.017)]:
            with b.at((0,h,0),(0,a,0)):
                with b.at((0,0,r),(-22 if h<6 else -9,0,0)):
                    box(b,(0,0,0),(.292,1.51,.331),black)
                    box(b,(0,0,.174),(1.41,.212,.174),iron)
        return
    n=48;R=[];N=[]
    for i,(r,h,a) in enumerate(P):
        g=max(0,(8.19-h)*.019+.013) if i<11 else 0
        k=np.linspace(math.radians(a)+g,2*pi+math.radians(a)-g,n+1)
        R.append(np.stack((r*np.sin(k),np.full_like(k,h),r*np.cos(k)),1))
        N.append(np.stack((np.sin(k),np.zeros_like(k),np.cos(k)),1))
    for i in range(len(P)-1):
        A,D=R[i:i+2]
        V=np.stack([A[:-1],A[1:],D[1:],D[:-1]],1)
        T=[0,1,2,0,2,3]
        Y=P[i][0]-P[i+1][0]
        H=P[i+1][1]-P[i][1]
        ns=np.stack([N[i][:-1],N[i][1:],N[i+1][1:],N[i+1][:-1]],1)*H+[0,Y,0]
        c=['895c3e','644031','a97347','794832',green,'8e5d3f','865439','7c523a','714635','634334','5f4338','977050','976840',green,'624338','73503f','8d6448','714e37','564033','523b35'][i]
        tint=np.array([shade(c,.79+.19*cos(j*.734)+u(b,0,.198)) for j in range(n)])
        b.tri(V[:,T].reshape(-1,3,3),ns[:,T].reshape(-1,3,3),None,'brushed',np.repeat(np.repeat(tint,2,0)[:,None,:],3,1))
        if i<11:
            for j in (0,-1):
                edgeA=A[j]-N[i][j]*.467;edgeD=D[j]-N[i+1][j]*.467
                v=[edgeA,A[j],D[j],edgeD]
                if j==0:v=v[::-1]
                b.poly(v,[(0,1,2,3)],'brushed',black,orient=False)
    b.lathe([(r-.389,h) for r,h,a in P],'brushed','211d1c',32,smooth=True)
    for r,h,a in [(3.787,4.758,35),(3.265,6.035,38),(3.003,7.393,41)]:
        with b.at(r=(0,a,0)),b.at((0,h,r)):
            cut(b,(0,0,.019),(1.38,.177,.206),iron)
            for s in S:
                cut(b,(s*.59,0,-.005),(.312,.56,.26),iron)
                stud(b,s*.59,0,.13,.114)
    for j in range(17):
        if j in [1,2]:continue
        with b.at(r=(0,360*j/17,0)),b.at((0,4.02,4.013),(20,0,0)):
            with b.at(r=(0,0,45)):cut(b,(0,0,0),(.294,.294,.125),green,v=.027)
            stud(b,0,0,.084,.068)
def bell(b):
    with b.at((0,0,-.419)):
        for j in range(10):
            with b.at(r=(0,j*36,0)),b.at((0,0,3.46)):
                col(b,(0,.827,-.21),(2.264,4.763,.63))
                cut(b,(0,-.643,-.179),(2.41,1.821,.978),stone,'basalt')
                win=j in (2,4,6,8)
                wall(b,2.29,3.22,[(0,.886,1.072,2.414)] if win else [],north=3<=j<=7)
                if win:window(b,0,1.743,.806,1.342)
                cut(b,(1.104,1.556,-.029),(.312,3.185,.512),iron)
                if not b.low:
                    for y in (.51,1.949,2.769):
                        cut(b,(1.107,y,.147),(.375,.18,.235),edge)
                        stud(b,1.11,y,.271,.067)
                if j%2 and j not in (1,9):
                    with b.at((0,0,.18)):buttress(b,2.97)
        for y,r,H in [(3.46,4.299,.764),(4.267,3.739,.938),(5.46,3.327,1.56),(7.302,2.942,2.23),(8.79,2.56,.81),(9.501,1.821,.85)]:
            for j in range(3):
                with b.at(r=(0,60*j,0)):col(b,(0,y,0),(r*1.03,H,r*1.786))
        casting(b)
        # headstock and broken suspension
        arc(b,0,10.941,0,.726,1.211,14 if b.low else 24,.756,'815039','brushed',gap=.002)
        cut(b,(0,10.87,0),(4.582,.691,.64),timber,'boards',solid=True)
        for s in S:
            cut(b,(s*1.84,10.87,0),(.316,.873,.806),iron)
            if not b.low:
                stud(b,s*1.84,10.87,.416,.103)
                chain(b,s*1.84,10.571,0,1.264,.171)
    with b.at((0,0,3.575)):
        for s in S:cut(b,(s*1.211,1.581,-.186),(.938,3.162,.474),stone,'ashlar')
        cut(b,(0,.842,-.582),(3.426,4.8,.638),stone,'ashlar',solid=True)
        door(b,.04,-1)
        for s in S:
            with b.at((s*1.58,0,.014)):buttress(b,3.095)
        awning(b,0,3.092,0,3.83,1.21,.732)
    anvil(b,2.612,3.226,.91)
    coalpile(b,-2.648,3.174,1.372)


def brazier(b,x,z,h,r):
    with b.at((x,0,z)):
        col(b,(0,(h-1.55)/2,0),(1.66*r,h+1.55,1.66*r))
        b.lathe([(r,-1.55),(r,h*.26),(.814*r,h*.35),(.67*r,.56*h)],'basalt','564c48',8,smooth=False)
        b.lathe([(.61*r,h*.46),(r,h*.84),(r*1.06,h),(.71*r,h+.005)],'brushed',iron,10)
        if not b.low:
            for i in range(10):
                with b.at((0,0,0),(0,36*i,0)):
                    beam(b,(0,h*.541,r*.647),(0,h+.176,r*1.029),.135,c=rust,l='brushed')
                    stud(b,0,h-.048,r*1.118)
            for i in range(13):
                a=2*pi*i/13
                b.rock((r*.52*cos(a),h-.019,r*.52*sin(a)),(.25,.13,.25),'clinker',pick(b,[black,'692816',iron]),1)
def hall(b):
    with b.at((0,0,-.58)):
        shell(b,9.92,10.34,4.65,{0:[(-2.79,2.05,1.11,1.867),(2.79,2.05,1.11,1.867)],2:[(0,2.28,1.12,1.725)]},[(0,0)],quiet=(1,3))
        loft(b,10.35,10.66,4.62,3.991,{0:[(-1.74,2.006,1.04,2.24),(0,2.006,1.04,2.24),(1.74,2.006,1.04,2.24)],2:[(0,2,1.457,1.842)]},'81634e')
        gable(b,10.35,10.66,8.61,6.559,-.293,roof,.912,.777,1.78)
        for s in S:
            with b.at(k=(s,1,1)):
                cut(b,(6.538,1.485,0),(3.218,6.075,8.916),'645854','ashlar',.067,solid=True)
                with b.at(k=(-1,1,1)):slope(b,-8.968,4.08,-4.952,6.87,0,9.666,rust,spacing=1.672)
                b.extr([(5.082,4.28),(8.276,4.28),(5.082,6.671)],8.82,'bricks','584840')
                for j in (-4.21,0,4.21):
                    with b.at((8.123,0,j)):
                        buttress(b,4.164)
                        beam(b,(0,3.42,0),(.637,4.012,0),.24)
                cut(b,(8.249,3.992,0),(.368,.492,9.319),timber,'boards')
                stack(b,6.683,3.41,4.285,7.415 if s==1 else 8.813,1.831,2)
                if not b.low:
                    for z in (-4.451,4.451):
                        cut(b,(6.509,3.071,z),(3.22,.343,.33),timber,'boards')
                        beam(b,(5.302,.437,z),(7.712,2.925,z),.329)
                        beam(b,(7.712,.414,z),(5.35,2.94,z),.328)
                        cut(b,(6.511,1.688,z),(.68,.69,.468),iron)
        balcony(b,0,4.794,5.39,7.218,1.452)
    crown(b,-.293,15.265,5.724)
    for s in S:
        with b.at((s*3.788,0,4.678)):
            buttress(b,3.829)
            cut(b,(0,3.878,0),(.591,1.194,.672),timber,'boards')
            beam(b,(0,2.966,0),(0,4.607,1.489),.361)
        with b.at((s*4.585,0,8.3),(0,-90*s,0)):
            cut(b,(0,-.144,0),(.794,2.831,.811),stone,'crag',solid=True)
            cut(b,(0,2.828,0),(.433,3.331,.439),timber,'boards',solid=True)
            cut(b,(0,4.437,.251),(.478,.338,1.535),iron)
            lantern(b,0,3.9,.785)
            beam(b,(0,3.468,0),(0,4.294,.527),.184)
            if not b.low:
                cut(b,(0,4.708,.017),(.429,.31,.44),rust)
                b.cyl((0,4.839,0),(0,5.284,0),.278,.063,'brushed',iron,6,False)
            if not b.low:
                for y in (1.12,1.46,3.715):cut(b,(0,y,0),(.574,.21,.56),iron)
    brazier(b,-3.8,7.2,1.4,.861)
    bench(b,2.219,5.179,1.858,.535)
    if not b.low:
        b.flame((-3.8,1.4,7.2),1.1,1.3)
        b.mark('fire',(-3.8,2.2,7.6))


def shrine(b):
    # The first forging. A chained hammer above the public coals.
    for i in range(12):
        with b.at(r=(0,30*i,0)):
            col(b,(0,-.601,1.682),(1.021,1.867,1.041))
            cut(b,(0,-.657,1.766),(1.078,1.785,.9),stone,'basalt',.065,.033)
            cut(b,(0,.339,1.48),(.918,.232,.745),trim,'crag',.051,.024)
            if not b.low:
                with b.at((0,.35,1.849),(0,0,45)):
                    cut(b,(0,0,0),(.218,.218,.11),iron)
                    stud(b,0,0,.058)
    brazier(b,0,0,1.6,1.245)
    if not b.low:
        b.flame((0,1.6,0),1.6,1.5);b.mark('fire',(0,3.4,1.6))
    for s in S:
        with b.at(k=(s,1,1)):
            with b.at((1.764,0,0)):
                buttress(b,1.535)
            beam(b,(1.717,1.223,0),(1.99,4.601,0),.681,.648,iron,'brushed',True)
            beam(b,(1.99,4.434,0),(1.172,6.57,0),.636,.625,iron,'brushed',True)
            beam(b,(1.293,6.436,0),(.022,7.112,0),.551,.551,iron,'brushed',True)
            cut(b,(1.984,4.44,0),(.802,.842,.82),rust,v=.069)
            cut(b,(1.213,6.477,0),(.691,.692,.794),rust,v=.058)
            for g in S:
                with b.at(k=(1,1,g)):
                    beam(b,(1.751,1.192,.348),(2.021,4.515,.348),.174,.122,brass,'brushed')
                    beam(b,(1.982,4.528,.347),(1.231,6.539,.347),.169,.117,brass,'brushed')
                    if b.low:continue
                    for x,y in [(1.971,4.46),(1.206,6.471)]:
                        b.cyl((x,y,.387),(x,y,.527),.27,.228,'brushed',iron,10)
                        stud(b,x,y,.578,.146)
                        arc(b,x,y,.507,.206,.291,12,.083,'98603d',gap=.004)
                    for j in range(3):
                        X=1.775+.067*j;Y=1.974+.723*j
                        with b.at((X,Y,.315),(0,0,-5)):
                            b.extr([(-.235,0),(0,.314),(.235,0),(0,-.308)],.21,'brushed',iron,bev=.028)
                            b.extr([(-.102,0),(0,.187),(.102,0),(0,-.187)],.234,'paint','cc4817',emit=.4)
            chain(b,.566,6.859,0,2.256,.165)
    cut(b,(0,7.001,0),(.68,.799,.71),rust)
    with b.at((0,7.391,0)):arc(b,0,.306,0,.201,.352,10,.221,iron)
    cut(b,(0,4.388,0),(1.552,.688,.635),edge,v=.094,solid=True)
    cut(b,(0,4.388,0),(.544,.839,.769),iron)
    for s in S:
        cut(b,(s*.864,4.388,0),(.362,.934,.912),rust)
        if not b.low:
            for j in S:
                cut(b,(s*.847,4.389,j*.453),(.177,.782,.106),brass)
                stud(b,0,4.383,j*.391,.124)
    if not b.low:
        for i in range(3):
            with b.at(r=(0,120*i+25,0)):
                beam(b,(0,.492,1.467),(0,1.087,1.194),.093,c='855537')
                cut(b,(0,1.109,1.243),(.425,.175,.21),edge)


def gate(b):
    # Inside arris at 3.36 m. The curved tunnel starts above the traffic envelope.
    for s in S:
        with b.at((s*4.942,0,0)):
            col(b,(0,3.666,0),(2.978,10.431,3.368))
            cut(b,(0,-.284,0),(3.321,2.532,3.974),stone,'crag',.077,.042,True)
            if b.low:box(b,(0,4.955,0),(2.956,8.017,3.341),'645b59','ashlar')
            else:
                for i in range(12):
                    w=3.019-i*.044;d=3.601-i*.053;y=1.301+i*.646
                    for j in S:
                        if i%2:cut(b,(j*w*.249,y,0),(w*.5,.646,d),stone,'basalt',.071,.038,axis=1)
                        else:cut(b,(0,y,j*d*.25),(w,.646,d/2),stone,'crag',.079,.032,axis=1)
            for j in S:
                with b.at(r=(0,90-90*j,0)):
                    cut(b,(0,2.548,1.724),(.621,4.311,.476),iron,solid=True)
                    if not b.low:
                        cut(b,(0,.589,1.851),(.921,.481,.443),edge)
                        for X in S:stud(b,X*.251,.589,2.074,.093)
                    cut(b,(0,6.984,1.498),(.441,3.645,.473),iron)
                    lantern(b,-s*j*.192,3.381,2.226)
                    if not b.low:
                        for y in (1.16,2.243,4.019,5.693,7.702):stud(b,0,y,1.982 if y<5 else 1.752,.112)
            for y in (1.047,4.882,8.617):
                cut(b,(0,y,0),(3.298,.427,3.853),trim,'crag',.055,.036,True,axis=1)
                if not b.low:cut(b,(0,y+.208,0),(3.166,.156,3.671),iron,axis=1)
            stack(b,0,0,8.881,3.48 if s==1 else 4.627,2.13,2)
    arc(b,0,5.122,0,3.383,4.479,10 if b.low else 17,3.072,trim,'crag',0,pi,.0025)
    for j in S:
        with b.at(r=(0,90-90*j,0)):
            if not b.low:
                arc(b,0,5.122,1.568,3.35,3.707,14,.231,iron,'brushed',0,pi,bolts=True)
                arc(b,0,5.122,1.573,4.169,4.424,14,.245,iron,'brushed',0,pi,bolts=True)
            with b.at((0,8.982,1.764)):
                b.extr([(-.363,-.744),(.363,-.744),(.65,.79),(-.65,.79)],.491,'brushed',iron)
                if not b.low:
                    with b.at((0,0,.275),(0,0,45)):cut(b,(0,0,0),(.697,.697,.149),rust)
                    stud(b,0,0,.37,.195)
    for i in range(10):
        a=(i+.5)*18
        with b.at((0,5.122,0),(0,0,a)):col(b,(3.94,0,0),(1.052,1.256,3.16))
    for s in S:
        with b.at(k=(s,1,1)):
            b.extr([(1.01,9.213),(3.969,6.457),(4.711,9.217)],2.74,'ashlar','5c5451')
            col(b,(3.11,8.251,0),(1.789,2.067,2.731))
    cut(b,(0,9.306,0),(12.631,.556,3.752),timber,'boards',.064,solid=True)
    with b.at(r=(0,90,0)):
        for s in S:
            with b.at(k=(s,1,1)):slope(b,-2.191,9.627,0,10.741,0,12.817,roof,spacing=1.587)
        cut(b,(0,10.771,0),(.51,.37,13.26),iron)
    for s in S:
        with b.at((0,9.24,s*1.951),(0,90-90*s,0)):
            cut(b,(0,.181,0),(1.04,1.43,.384),iron)
            if not b.low:
                arc(b,0,.26,.194,.349,.51,10,.184,rust,'brushed',gap=.007)
                with b.at((0,.26,.241),(0,0,45)):cut(b,(0,0,0),(.361,.361,.138),brass)
                for j in S:beam(b,(j*.474,.201,.04),(j*1.454,.38,.04),.125,c=rust,l='brushed')
def stall(b):
    # Back and both ends are open. Counter tools are fixed in their sockets.
    for s in S:
        for j in S:
            with b.at((.34+s*2.858,0,.284+j*1.047)):
                cut(b,(0,.664,0),(.252,4.462,.269),timber,'boards',axis=0,solid=True)
                cut(b,(0,-.512,0),(.449,2.07,.468),stone,'crag',solid=True)
                beam(b,(0,1.994,0),(-s*.821,2.766,0),.189)
                if not b.low:
                    for h in (.517,2.547):
                        cut(b,(0,h,0),(.302,.185,.333),iron)
                        stud(b,0,h,.182)
            cut(b,(.34,2.731,.284+j*1.047),(6.381,.298,.274),timber,'boards',solid=True)
        cut(b,(.34+s*2.858,2.801,.272),(.28,.26,2.772),timber,'boards')
    with b.at((.34,0,.19),(0,90,0)):
        for s in S:
            with b.at(k=(s,1,1)):slope(b,-1.523,2.854,-s*.173,3.593,0,6.423,rust,spacing=.791,th=.287)
        for i in range(7):
            cut(b,(.173,3.625,i-3),(.374,.278,.99),iron)
    bench(b,-.374,1.134,3.782,.982)
    bench(b,2.117,1.12,1.01,.712)
    anvil(b,3.467,1.041,.839)
    if not b.low:
        b.mark('stall',(0,2.4,1.7))
        for j in range(8):
            cut(b,(-1.986+j*.454,.516,1.351),(.446,.824,.156),timber,'boards')
        for x in (-1.63,.869):
            cut(b,(x,.578,1.422),(.151,.846,.103),iron)
            for y in (.296,.843):stud(b,x,y,1.49)
        # flared moulds, unfinished hammer heads, and a row of hanging tongs
        for j in range(3):
            with b.at((-1.863+j*.326,.992,1.126)):
                vessel(b,[(.117,0),(.167,.334),(.135,.376),(.104,.351),(.07,.07)],'brushed','82604c',8)
        for j in range(4):
            with b.at((-.064+j*.342,2.584,1.158)):
                chain(b,0,0,0,.375,.059)
                for s in S:
                    beam(b,(s*.09,-.318,.063),(-s*.041,-.887,.011),.044,c=edge,l='brushed')
                    beam(b,(-s*.041,-.887,.011),(0,-1,.021),.047,c=edge,l='brushed')
                stud(b,0,-.751,.072,.041)
        for j in range(5):
            cut(b,(1.874+j%2*.324,.819+j//2*.176,1.308),(.254,.17,.278),edge)
    wood(b,2.113,-.288,1.687,1.103)
    for x in (-1.096,.246):
        with b.at((x,.519,1.588),(-9,0,0)):
            col(b,(0,0,0),(.932,.964,.137))
            b.cyl((0,0,-.08),(0,0,.075),.487,layer='boards',tint='644232',n=12,smooth=False)
            b.cyl((0,0,.057),(0,0,.203),.217,.101,'brushed',edge,10)
            if not b.low:
                arc(b,0,0,.046,.393,.492,12,.169,iron,bolts=True)
                for i in S:beam(b,(0,i*.151,.102),(0,i*.419,.102),.087,c=brass,l='brushed')
    cut(b,(-1.728,2.681,1.347),(1.812,.206,.343),iron)
    for j in range(3):
        cut(b,(-2.268+j*.519,2.365,1.384),(.084,.714,.079),timber)
        cut(b,(-2.268+j*.519,2.127,1.384),(.361,.164,.194),edge)
    if b.low:cut(b,(-.369,.508,1.352),(3.692,.856,.186),timber)


def street():
    """Parallel street elevation, both lighting passes from the same 12 m setback."""
    import bpy,mathutils,runpy
    from PIL import Image
    sys.argv=['blender','--']
    api=runpy.run_path(os.path.join(here,'preview.py'));dest=api['OUT']
    sc=api['S']
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    sc.cycles.samples=4;sc.cycles.max_bounces=2
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=95
    sc.render.resolution_percentage=100
    sc.render.resolution_x=3000;sc.render.resolution_y=702
    lamps=[]
    X=0
    def light(kind,pos,color,energy):
        L=bpy.data.lights.new('street',kind);L.energy=energy;L.color=color
        o=bpy.data.objects.new('street',L);sc.collection.objects.link(o);o.location=pos
        return o
    for k in ['e','a','00','02','b','d','c','01']:
        bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models',names[k]+'.glb'))
        objects=list(bpy.context.selected_objects)
        bounds=[o.matrix_world@mathutils.Vector(p) for o in objects if o.type=='MESH' and o.name.split('.')[0] in ('mesh','det') for p in o.bound_box]
        left=min(p.x for p in bounds);right=max(p.x for p in bounds)
        front=-min(p.y for p in bounds)
        for ob in objects:
            ob.location.x+=X-left;ob.location.y+=front
            if ob.type=='MESH':
                ob.hide_render=ob.name.split('.')[0] not in ('mesh','det')
                if ob.hide_render:continue
                api['opt'].update(_col=ob.data.color_attributes[0].name,_uv=ob.data.uv_layers[1].name)
                for s in ob.material_slots:
                    mat=api['material']('s');s.material=mat
                    # provide some raking-light relief for the material-free preview
                    n=mat.node_tree;bs=n.nodes['Principled BSDF']
                    tex=n.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=6
                    tex.inputs['Detail'].default_value=3
                    xyz=n.nodes.new('ShaderNodeTexCoord');n.links.new(xyz.outputs['Object'],tex.inputs[0])
                    bump=n.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.048
                    n.links.new(tex.outputs['Fac'],bump.inputs['Height']);n.links.new(bump.outputs[0],bs.inputs['Normal'])
            elif ob.name.startswith(('at_warm','at_fire')):
                l=light('POINT',ob.location,(1,.308,.063),0);l.data.shadow_soft_size=.53
                lamps.append((l,135 if 'warm' in ob.name else 460))
        X+=right-left+1.6
    X-=1.6
    bpy.ops.mesh.primitive_plane_add(size=800)
    g=bpy.context.object;gm=bpy.data.materials.new('paving');gm.use_nodes=True
    g.data.materials.append(gm)
    n=gm.node_tree;bs=n.nodes['Principled BSDF']
    xy=n.nodes.new('ShaderNodeTexCoord');T=n.nodes.new('ShaderNodeTexBrick')
    T.inputs['Color1'].default_value=(.16,.14,.127,1);T.inputs['Color2'].default_value=(.089,.085,.088,1)
    T.inputs['Mortar'].default_value=(.046,.04,.04,1);T.inputs['Scale'].default_value=.59
    T.inputs['Mortar Size'].default_value=.013;T.inputs['Mortar Smooth'].default_value=.91
    n.links.new(xy.outputs['Object'],T.inputs[0]);n.links.new(T.outputs[0],bs.inputs['Base Color'])
    # Fade the paving towards the backdrop.
    plane=n.nodes.new('ShaderNodeNewGeometry');split=n.nodes.new('ShaderNodeSeparateXYZ')
    n.links.new(plane.outputs[0],split.inputs[0])
    fade=n.nodes.new('ShaderNodeMapRange');fade.inputs['From Min'].default_value=10;fade.inputs['From Max'].default_value=36
    n.links.new(split.outputs[1],fade.inputs[0])
    haze=n.nodes.new('ShaderNodeEmission');mix=n.nodes.new('ShaderNodeMixShader')
    n.links.new(fade.outputs[0],mix.inputs[0]);n.links.new(bs.outputs[0],mix.inputs[1]);n.links.new(haze.outputs[0],mix.inputs[2])
    n.links.new(mix.outputs[0],n.nodes['Material Output'].inputs[0])
    world=bpy.data.worlds.new('sky');world.use_nodes=True;sc.world=world
    sky=world.node_tree.nodes['Background']
    sun=light('SUN',(0,0,20),(1,.783,.56),4.36)
    sun.rotation_euler=(.98,0,-.89);sun.data.angle=.124
    cam=bpy.data.cameras.new('panorama');o=bpy.data.objects.new('walk',cam);sc.collection.objects.link(o);sc.camera=o
    cam.type='ORTHO';cam.ortho_scale=X+3.1
    o.location=(X/2+3.17,-12,9.623)
    sight=mathutils.Vector((X/2,4.1,7.651))-o.location
    o.rotation_euler=sight.to_track_quat('-Z','Y').to_euler()
    # Retract the parallel projection's clip plane along the same rays.
    o.location-=sight*2
    # a sky plane, far beyond the rear walls
    bpy.ops.mesh.primitive_plane_add(size=600,location=(0,37,65),rotation=(pi/2,0,0))
    back=bpy.context.object;back.visible_shadow=False;back.visible_diffuse=False;back.visible_glossy=False
    m=bpy.data.materials.new('haze');m.use_nodes=True;back.data.materials.append(m)
    n=m.node_tree;em=n.nodes.new('ShaderNodeEmission');n.links.new(em.outputs[0],n.nodes['Material Output'].inputs[0])
    coord=n.nodes.new('ShaderNodeNewGeometry');sep=n.nodes.new('ShaderNodeSeparateXYZ')
    n.links.new(coord.outputs[0],sep.inputs[0]);scale=n.nodes.new('ShaderNodeMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=.085
    n.links.new(sep.outputs[2],scale.inputs[0]);ramp=n.nodes.new('ShaderNodeValToRGB')
    n.links.new(scale.outputs[0],ramp.inputs[0]);n.links.new(ramp.outputs[0],em.inputs[0])
    pano=Image.new('RGB',(3000,1412),(22,20,21))
    for i in range(2):
        if i:
            sun.data.energy=.71;sun.data.color=(.51,.667,1)
            for l,E in lamps:l.data.energy=E
        sky.inputs[0].default_value=(.042,.065,.148,1) if i else (.386,.507,.748,1)
        ramp.color_ramp.elements[0].color=(.064,.084,.175,1) if i else (.912,.775,.604,1)
        haze.inputs[0].default_value=ramp.color_ramp.elements[0].color
        ramp.color_ramp.elements[1].color=(.019,.033,.079,1) if i else (.192,.275,.435,1)
        sc.render.filepath=os.path.join(dest,'street_'+('night' if i else 'day')+'.jpg')
        bpy.ops.render.render(write_still=True)
        pano.paste(Image.open(sc.render.filepath),(0,710*i))
    pano.save(os.path.join(dest,'street.jpg'),quality=95)


def crown(b,x,y,z):
    # Votive fork on the ridge with two beaten-out cheeks
    with b.at((x,y,z)):
        cut(b,(0,0,0),(.656,.611,.524),iron)
        for s in S:
            beam(b,(0,.048,0),(s*.568,.593,0),.231,c=rust,l='brushed')
            with b.at((s*.565,.58,0),(0,0,-s*23)):
                b.extr([(-.14,-.1),(.14,-.1),(.056,.562)],.239,'brushed',edge)
        if not b.low:
            arc(b,0,0,.263,.175,.286,10,.14,brass,'brushed')
            stud(b,0,0,.357,.087)
def rack(b,x,z,w=2.58):
    # quench tub, stand and broken lengths of bar
    with b.at((x,0,z)):
        if b.low:
            box(b,(0,.387,0),(w,.774,.774),timber,'boards')
            return
        col(b,(0,-.322,0),(w,2.472,.783))
        with b.at((w/2-.405,0,0)):
            vessel(b,[(.321,-1.55),(.35,.01),(.41,.47),(.36,.844),(.306,.844),(.296,.642)],'boards','744b36',10,False)
            for y,r in [(.127,.38),(.682,.413)]:
                with det(b):b.cyl((0,y,0),(0,y+.077,0),r,r-.008,'brushed',iron,10,False)
            b.cyl((0,.642,0),(0,.671,0),.326,layer='glassdark',tint='373740',n=10)
        for j in range(2):
            cut(b,(-.407,-.635,j*.492-.25),(w-.865,1.561,.167),timber,'boards')
        for i in range(6):
            X=-w/2+.152+i*(w-1.169)/5
            cut(b,(X,.231,0),(.189,.17,.806),edge)
            with b.at((X,.309,0),(u(b,-18,-5),0,u(b,-7,7))):
                h=u(b,.416,1.311)
                cut(b,(0,h*.5,0),(.104,h,.105),pick(b,[iron,'6a4533',edge]))
                cut(b,(0,h,0),(.161,.156,.183),iron)
def mend(b):
    # Laid across two joints on the south pitch, a riveted cold patch
    with b.at((1.499,4.522,2.916),(30,0,0)):
        cut(b,(0,0,0),(1.659,.177,1.054),iron,axis=1)
        for i in S:
            cut(b,(i*.576,.092,0),(.157,.124,1.201),edge)
            for j in S:
                with b.at((i*.576,.164,j*.389),(-90,0,0)):stud(b,0,0,0,.067)


def vessel(b,profile,layer,colors,n=10,round=True):
    """Turn a hollow vessel about a fixed vertical axis, including the lip and interior."""
    a=np.arange(n)*2*pi/n;dirs=np.stack([np.cos(a),np.zeros(n),np.sin(a)],1)
    if isinstance(colors,str):colors=[colors]*len(profile)
    if profile[-1][0]>0:
        profile=profile+[(0,profile[-1][1])]
        colors=colors+[colors[-1]]
    for i,((r,h),(s,y)) in enumerate(zip(profile,profile[1:])):
        x=dirs*r+[0,h,0];z=dirs*s+[0,y,0]
        V=np.stack([x,z,np.roll(z,-1,0),np.roll(x,-1,0)],axis=1)
        N=norm(dirs*(y-h)+[0,r-s,0]);K=np.roll(N,-1,0)
        order=[0,1,3] if s==0 else [0,1,2,0,2,3]
        M=np.stack([N,N,K,K],1)[:,order].reshape(-1,3,3)
        C=np.array([hexc(colors[j]) for j in (i,i+1,i+1,i)])[order]
        b.tri(V[:,order].reshape(-1,3,3),M if round and y!=h else None,None,layer,np.tile(C,(n,1)).reshape(-1,3,3))


class Foundry(B):
    def bake_ao(self,k,rays=14,dist=2.1,ground=True):
        """Same cosine hemisphere and vertex keys as the kit. Batch the frame math
        for the many small bevels before casting against Blender's BVH."""
        from mathutils.bvhtree import BVHTree
        ds=k.get('s',[])
        if not ds:return
        P=np.concatenate([d['p'] for d in ds])
        p=P.reshape(-1,3)
        n=np.concatenate([d['n'] for d in ds]).reshape(-1,3)
        mesh=p.tolist()
        faces=np.arange(len(p)).reshape(-1,3).tolist()
        if ground:
            y=p[:,1].min()-.01
            mesh.extend([(-40,y,-40),(40,y,-40),(40,y,40),(-40,y,40)])
            faces.extend([[len(p)+j for j in t] for t in [(0,1,2),(0,2,3)]])
        ray=BVHTree.FromPolygons(mesh,faces,all_triangles=True).ray_cast
        key=np.column_stack((np.round(p,2),np.round(n,1)))
        _,i,remap=np.unique(key,axis=0,return_index=True,return_inverse=True)
        o=(p[i]*.94+P.mean(1)[i//3]*.06+n[i]*.015).tolist()
        z=norm(n[i]);up=np.zeros_like(z);up[:,1]=1;up[np.abs(z[:,1])>.9]=[1,0,0]
        x=norm(np.cross(up,z));y=np.cross(z,x)
        steps=np.arange(rays);v=(steps+.5)/rays;theta=steps*2.39996
        samples=np.stack([np.sqrt(1-v)*np.cos(theta),np.sqrt(1-v)*np.sin(theta),np.sqrt(v)],1)
        dirs=samples@np.stack([x,y,z],1)
        shade=np.zeros(len(i))
        for j in range(0,len(i),1024):
            for q,hemi in enumerate(dirs[j:j+1024].tolist(),j):
                pt=o[q];weight=0.
                for d in hemi:
                    depth=ray(pt,d,dist)[3]
                    if depth is not None:weight+=1-.7*depth/dist
                shade[q]=max(.18,1-weight/rays*1.05)
        light=shade[remap].reshape(-1,3);a=0
        for d in ds:
            end=a+len(d['p']);d['c'][...,3]*=light[a:end];a=end

jobs={'01':shop,'a':narrow,'c':row,'00':croft,'e':yard,'b':forge,'d':bell,'02':hall,'03':shrine,'gate':gate,'04':stall}
names={k:('tk_gate_kiln' if k=='gate' else ('hm_kiln_' if k.isdigit() else 'hs_kiln_')+k) for k in jobs}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if args==['street']:street()
    elif args and args[0]=='pictures':
        for v in args[1].split(','):photo(args[2:] or list(jobs),v,448 if v in ('back','far') else 560)
    else:
        for k,fn in jobs.items():
            if not args or args==['draft'] or args==['check'] or k in args:build(names[k],fn)


"""Roadside miniatures. Run in background Blender, as described in GUIDE.md.

No flags builds all sixteen GLBs. Country names after -- restrict the set.
Add 'only plates' to photograph the exports, or 'audit' to verify all files.
For development, 'first', 'second', 'third' and 'far' render contact sheets
in .cache, using the front, reverse, low sun and distance rigs respectively.
All the measurements below are in the model kit's Y-up space until model()
maps them to Blender. No converted mesh is written back to the game."""
import sys, json, struct
from pathlib import Path
from math import pi, sin, cos, tau
import bpy
from PIL import Image,ImageDraw,ImageFont
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from kit import B, np, norm, hexc, L
from flora2 import sweep,pod,v,rad,X,Y,Z,pal,ramp,surfaces
from textures import make
ROOT=H.parent
OUT=ROOT/'pictures'
CACHE=ROOT/'.cache'
names='crown titan iron fen jade halcyon dusk ember cinder glimmer wraith mother hollow grey fold last'.split()
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
selected=[s for s in names if s in args] or names
OUT.mkdir(exist_ok=True)

def texture(layer):
    f=CACHE/(layer+'.png')
    if not f.exists():
        pixels=make(layer)[0][:,:,:3]
        print(layer,((pixels/255.)**2.2).mean((0,1)).round(2),flush=True)
        Image.fromarray(pixels).save(f)
    return f
if 'palette' in args:
    for i in ['game_now','game_now_2']:
        im=Image.open(ROOT/(i+'.jpg'))
        im.thumbnail((970,610))
        im.save(CACHE/(i+'.jpg'))
    for layer in 'cliff mossrock rubble planks bark junglebark paint brushed gold fabric leather fur basalt obsidian ash peat moss loam marble sand glassdark'.split():texture(layer)


def col(c):return pal(c) if isinstance(c,str) and ' ' in c else c
def branch(P,R,c,n=6,m='paint',e=0,**kw):
    return sweep(b,P,R,col(c),n,e,m,**kw)

def rod(a,d,w,c,m='paint',n=6,end=None,**kw):
    return branch([a,d],[w,w if end is None else end],c,n,m,**kw)
def bead(p,r,c,n=6,m='paint',e=0,rd=0):
    pod(b,np.array(p),[r]*3 if np.isscalar(r) else r,col(c),n,e,m,rd,soft=.64)
def turn(p,profile,c,m='paint',n=14,**kw):
    return branch([p+Y*h for h,r in profile],[r for h,r in profile],c,n,m,plane=True,soft=.48,**kw)

def root(P,R,c='53402b 957350 b89668',n=10,m='bark',**kw):
    return branch(P,R,c,n,m,ribs=.19,twist=.23,jitter=.13,soft=.51,**kw)
def stone(p,r,c='efe6dd',m='mossrock',sub=2,angle=0):
    with b.at(p,(0,U(-18,18),angle)):
        b.rock((0,0,0),r,m,c,sub,.31,.86,cuts=6)
        d=b.cur['s'][-1]
        # blend the face normals at cut planes, leaving fracture lines visible
        nn=norm((d['p']-b.M[:3,3])@b.M[:3,:3]/np.square(r)@b.M[:3,:3].T)
        d['n']=norm(d['n']*.72+nn*.28)
        d['c'][...,:3]*=np.clip(.86+.3*nn[...,1:2],.46,1)
def block(p,s,c='e2dcd3',ang=(0,0,0),m='cliff',bev=.046):
    with b.at(p,ang):
        x,y,z=np.array(s)/2
        rim=np.array([(-.99,-.71),(-.79,-1),(.94,-1),(1,-.62),(.996,.64),(.67,1),(-.86,.99),(-1,.72)])
        bevel=min(y*.38,bev)
        verts=[v(u*(x-s),a,t*(z-s)) for a,s in [(-y,bevel),(-y+bevel,0),(y-bevel,0),(y,bevel)] for u,t in rim]
        faces=[(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j) for i in range(3) for j in range(8)]
        b.poly(verts,faces+[tuple(range(8)),tuple(range(24,32))],m,c)
        wear=b.k['s'][-1]
        wear['u2']=wear['u2'].copy()
        wear['u2'][np.r_[0:16,32:48],:,0]+=.25

def box(p,w,d,h):
    x,z=p
    b.colbox((x,h/2-.32,z),(w,h+.64,d))
def foot(p,r,m='loam',c='a19184'):
    x,z=p
    branch([(x,-.67,z),(x,-.04,z),(x,.02,z),(x,.097,z)],[np.array(r)*.7,r,np.array(r)*.94,0],c,9,m,plane=True,jitter=.09)
def chips(p,k,w,m='rubble',c='efe4dc',s=.14):
    for i in range(k):
        a=U(0,tau)
        t=s*U(.32,1.16)
        stone(np.array(p)+rad(a,w*U(.36,1),.014),(t,t*U(.36,1),t*.81),c,m,1,U(-21,21))
def proxy(P,R,c,m='paint',n=4,**kw):
    with b.far():branch(P,R,c,n,m,**kw)
def mass(p,r,c,m='cliff',n=5):
    x,y,z=p
    a,h,d=r
    proxy([(x,y-h,z),(x,y+h*.33,z),(x,y+h*.88,z),(x,y+h,z)],[(a*.86,d*.85),(a,d),(a*.77,d*.72),0],c,m,n,plane=True,phase=.48)
def fb(p,s,c,m='cliff',r=(0,0,0)):
    with b.far(),b.at(p,r):b.box((0,0,0),s,m,c)

def sprig(p,d,w,h,c,cell='broad',bend=.32,side=None,seg=2,wind=.24):
    d=norm(d)
    if side is None:side=norm(np.cross(Y,d)+G(.18))
    nn=norm(d*v(.72,.27,.72)+Y*1.23)
    b.card(p,d,side,w,h,cell,np.clip(hexc(c)/.56,0,1),nn,1,wind,bend,seg)
    t=b.cur['l'][-1]
    t['c'][...,:3]*=1.21
    a=t['uv'][...,1:]
    t['c'][...,:3]*=(1-.63*a)
    t['c'][...,3]*=(1-.45*a[...,0])
    t['n']=norm(t['n']+.64*(t['p']-t['p'].mean((0,1)))/w)

def fan(p,k,h,c='274737 59743a 9a9d48',cell='fern',width=.72,lift=.63,wind=0):
    for i in range(k):
        a=i*2.4+U(-.36,.36)
        d=rad(a,U(.25,1),U(.28,1.42)*lift)+X*wind
        t=h*U(.62,1.26)
        sprig(p+rad(a,.046),d,t*width*U(.75,1.23),t,ramp(col(c),U(.14,.97)),cell,U(.34,1.12),rad(a+pi/2)+G(.26),3)

def hedge(p,r,k,c,cell='broad',wind=0):
    p=np.array(p)
    x,y,z=r
    for i in range(k):
        a=i*2.4+U(-.5,.5)
        t=U(-.66,1)
        d=rad(a,(1-t*t)**.5,t)
        l=U(.74,1.17)
        s=(x+y+z)*.425*l
        sprig(p+d*r*.46,norm(d+.47*Y+wind*X+G(.19)),s*1.15,s,ramp(col(c),.36+.47*t+U(-.15,.16)),cell,.43,rad(a+pi/2)+G(.36))
def grass(p,k,h,c='473524 72702e bcb65a',wind=0):
    for i in range(k):
        a=U(0,tau)
        d=rad(a)
        o=p+d*U(.01,.17)
        s=h*U(.42,1.2)
        bend=(d*U(.12,.97)+X*wind)*s
        l=U(.012,.038)
        cc=ramp(col(c),U(.4,1))
        branch([o,o+.52*s*Y+bend*.23,o+.82*s*Y+bend*.68,o+Y*s*U(.55,1.05)+bend],
               [(l*.5,.006),(l,.005),(l*.54,.003),0],[hexc('3a2b1d'),cc*.64,cc,cc*1.27],3,axis=rad(a+1.57))
def flower(p,w,c,tilt=(27,0,0),k=5,heart='efa540',tall=.32):
    with b.at(p,tilt,w):
        bead(v(0,.14),(.31,.24,.31),heart,6)
        for j in range(k):
            a=tau*j/k+U(-.06,.06)
            d=rad(a)
            h=tall*U(.63,1.3)
            branch([v(),d*.52+Y*h*.46,d*.91+Y*h,d*1.04+Y*(h+.09)],
                   [0,(.42,.14),(.34,.096),0],c,4,axis=rad(a+pi/2),soft=.67)

green='14332b 447135 9dba57'
fern='193326 47733c 92a845'
bronze='486457 97683e ca9350'
ironwork='433e42 575256 9c6141'
def crown():
    foot((0,0),(1.08,.42))
    # two rails buckled around the break
    xs=[-1.13,-.83,-.48,-.12,.21,.55,.87,1.12]
    A=[v(x,h,z) for x,h,z in zip(xs,[.89,1.02,1.03,.96,.8,.48,.33,.11],[0,.02,.05,0,-.05,-.14,-.3,-.42])]
    for h in [0,.48]:
        path=np.array(A)-Y*h
        branch(path,[.053]*8,ironwork,6,'brushed',cap=True)
        proxy(path[::2],[.055]*4,'625257','brushed',3)
    def fin(p,ang):
        with b.at(p,ang):
            turn(v(),[(0,.038),(.055,.089),(.099,.088),(.12,.047),(.17,.059),(.245,.079),(.43,0)],'685344 bb8552 6c5042','brushed',8)
            for j in [-1,1]:
                branch([v(0,.12),v(.084*j,.17),v(.145*j,.277)],[.023,.042,0],bronze,5,'brushed')
    for i,p in enumerate(A[1:-1]):
        d=norm(v(.06 if i<3 else .55,1,.06))
        q=p+d*.13
        rod(p-d*(p[1]+.83),q,.039,ironwork,'brushed',6,cap=True)
        if i in [0,1,3]:fin(q,(3,5,-3 if i<3 else -28))
        for h in [0,.48]:bead(p-Y*h+Z*.05,.036,'9c764a',5,'brushed')
        if i in [0,1,2,3,5]:proxy([p-d*(p[1]+.85),q,p+d*(.52 if i in [0,1,3] else .17)],[.05,.073,0],'52474a','brushed',3)
    fin(v(.52,.118,.41),(5,12,-79))
    for p,q,t in [(v(-.66,-.11,.09),v(-.12,1.27,.14),.42),(v(-.27,0,-.26),v(.59,.65,-.12),.38),(v(-.43,0,.12),v(-.97,.56,.22),.36)]:
        branch([p,p+Y*.43,q-X*.25,q],[.046,.032,.023,.009],'392c20 695633',5)
        hedge(q,(t,.32,.29),15,green)
    hedge(v(-.21,.33,.14),(.58,.36,.39),19,green)
    for x,y,z,w in [(-.28,1.48,.26,.112),(.13,1.31,.3,.078),(-.88,.74,.39,.098),(.52,.76,.16,.094),(-.22,.55,.55,.072),(-.07,1.31,-.21,.09)]:
        p=v(x,y,z)
        branch([p-v(.13,.33,.14),p-Y*.2,p],[.016,.012,.008],'384118 62622d',5)
        rod(p-Y*.16,p,.009,'435535',n=4)
        flower(p,w,'922841 e17988 fcd1bd',(U(24,63),U(-48,48),13))
    for dx in [-.82,-.53]:
        path=[v(dx+.13*sin(i*.75)+i*.016,.066*i,.06+.148*cos(i*.75)) for i in range(20)]
        branch(path,np.linspace(.03,.007,20),'462a22 83603b',6)
        for j in range(2,19,2):
            rod(path[j],path[j]+X*.066-Y*.04,.016,'986448',n=4,end=0)
            if j>6:fan(path[j],1,.31,green,'vine')
    for p in [v(-.28,1.48,.26),v(-.88,.74,.39),v(.52,.76,.16)]:
        with b.far():bead(p,.108,'d77981',3)
    fan(v(.32,0,.12),9,.38,fern)
    chips(v(-.58,0,.16),6,.46)

def leaf(p,a,h,l,w,c):
    d=rad(a)
    q=p+d*l*.32+Y*h
    branch([p,p+d*l*.09+Y*h*.56,q],[.032,.026,.014],'413721 517443 94ab5e',5)
    # rippled, cupped elephant ear with a raised rib and forked lobes
    P=[];C=[];F=[]
    for i,(x,r,y) in enumerate([(-.19,.42,-.09),(.04,.91,.04),(.28,1,.112),(.57,.79,.078),(.86,.39,-.128),(1,0.035,-.311)]):
        for j,s in enumerate([-1,-.49,0,.49,1]):
            idx=len(P)
            t=abs(s)
            P.append(q+d*l*(x+(.22*(1-t) if i==0 else 0)+.03*sin(j*5+i)*t)+rad(a+pi/2,w*r*s)+Y*l*(y+(.14*s*sin(a*3+1)+.08*t+.028*sin(i*5+j*4)*t+.023*(1-t)**8)))
            C.append(hexc(c)*([.78,1,1.48,.88,.75][j])*(.62+.12*i))
            if i*j:F.extend([(idx-6,idx-5,idx),(idx-6,idx,idx-1)])
    surfaces(b,P,F,C,soft=.67)
    surfaces(b,P,[f[::-1] for f in F],np.array(C)*.79,soft=.57)
    branch(P[2::5],[.016,.014,.012,.009,.006,0],'93ad68 698e3e',4)
    for i in [1,2,3]:
        for j in [-1,1]:
            t=i*5+2
            rod(P[t],P[t+5+2*j],.005,'91a45b',n=3,end=0)
    proxy([p,q],[.033,.023],'4b6636',n=3)
    with b.far():sprig(q-d*.11,d+Y*.284,w*2.44,l*1.26,hexc(c)*.59,'bigleaf',1.39,rad(a+pi/2,.89,.49*sin(3*a+1)),2)

def titan():
    for x,y,z,w,angle in [(-.72,1.07,-.21,1.25,4),(.68,.61,.06,1.19,-6)]:
        with b.at((x,y,z),(2,angle,angle*.55)):
            block(v(0,-1.09),(w,2.14,1.26))
            block(v(0,-.23),(w+.11,.22,1.34),'e7dfc8')
            block(v(0,-.068),(w+.06,.084,1.31),'fcf0d8')
            fb(v(0,-1),(w,2,1.29),'e5d7c4')
            for i in [-1,0,1]:
                b.box((i*.28,-.72,.636),(.065,.68,.035),'mossrock','9c9684',.013)
    box((0,-.08),2.46,1.19,.73)
    for a,h,l,w,c in [(2.93,1.62,.92,.42,'638a47'),(4.54,1.28,.74,.39,'537b37'),(.38,1.31,.85,.41,'80a348'),(1.53,1.12,.71,.33,'395f34'),(2.22,.82,.67,.32,'527938'),(.88,.68,.7,.26,'77963f'),(3.28,1.73,.74,.23,'90aa59')]:
        leaf(v(-.03,.16,.14),a,h,l,w,c)
    for p in [v(-.06,.5,.41),v(-.1,.2,.74),v(-.18,.5,-.52),v(-1.12,0,.38)]:
        fan(p,11,.5,fern)
    for p in [v(-.48,1.038,.27),v(-.81,1.034,-.38),v(.4,.59,.46),v(.52,.58,-.41)]:
        stone(p,(.31,.078,.26),'9cb375','moss')
        fan(p,6,.36,fern,'vine')
        sprig(p,v(.1,-1,.41),.21,.58,'6e893d','vine',.19,X,4)
    for x in [-1.07,-.99,-.36,.45,.53]:
        stone(v(x,.027,.73),(.19,.22,.17),'e6d6be','cliff')
    chips(v(0,0,.76),7,.51)


def iron():
    foot((0,-.06),(1.09,.74),'peat','f6eacc')
    # hammered shell, with armpits cut back and scalloped neck opening
    rust='673c2c 945131 48525b c27d42'
    rows=[(-.55,.33,.22),(-.45,.31,.225),(-.16,.39,.28),(.13,.48,.32),(.33,.49,.31),(.48,.32,.26),(.66,.425,.21)]
    P=[];C=[];F=[]
    for i,(z,w,h) in enumerate(rows):
        for j in range(15):
            t=j/7-1
            k=i*15+j
            P.append(v(w*sin(t*1.6),.355-h*cos(t*1.59)+.021*sin(i*6+j*3),-z+(.15*(1-abs(t)*2.2) if i==6 and abs(t)<.47 else 0)))
            C.append(ramp(col(rust),U(.08,.85)))
            if i*j:F.extend([(k-16,k-1,k),(k-16,k,k-15)])
    # x across, -z down rows
    for fl in [1,-1]:surfaces(b,P,[t[::fl] for t in F],C,mat='brushed',soft=.55)
    for a in [P[:15],P[-15:],P[::15],P[14::15]]:
        branch(a,[.021]*len(a),'78412a d29357 653d29',6,'brushed')
        for p in a[1::3]:bead(p+Y*.018,.021,'d89246',5,'brushed')
    for z in [.59,.67]:
        branch([v(x,.27-.149*cos(x*4.8),z) for x in np.linspace(-.32,.32,11)],[.05]*11,rust,6,'brushed')
    for j in [-1,1]:
        branch([v(.38*j,.34,-.59),v(.42*j,.38,-.71),v(.49*j,.235,-.82),v(.51*j,.015,-.72)],[ (.078,.031)]*4,rust,7,'leather',cap=True)
    turn(v(),[(.16,0),(.16,(.348,.452))],'786a52','glassdark',22)
    # still water glints
    for j in range(6):
        bead(v(U(-.17,.17),.162,U(-.28,.25)),(U(.014,.068),.002,.009),'59625b',4)
    p=v(-.65,-.7,-.34);q=v(-.19,1.61,-.54)
    rod(p,q,.036,'583523 b38a60','bark',9)
    with b.at(q,(-5,8,-11)):
        turn(v(),[(-.29,.043),(-.24,.057),(-.21,.046),(0,.04),(.034,.085),(.16,.061),(.44,0)],rust,'brushed',8)
        rod(v(0,-.21,.04),v(0,.4),.014,'d3975b','brushed',5,0)
    proxy([p,q,q+v(.08,.43,-.04)],[.047,.071,0],'674733')
    mass(v(0,.065,0),(.51,.305,.73),'784735','brushed')
    for p,r in [(v(-.67,.24,.19),.39),(v(.69,.18,-.12),.4),(v(-.59,.12,-.54),.28),(v(.47,.085,.54),.25)]:
        hedge(p,(r,r*.76,r),13,'302424 55372c 78703e','pine')
        for j in range(8):
            d=rad(2.4*j,.62,1)
            t=p+rad(2.4*j,r*.43,-.17)
            q=t+d*r*U(.81,1.49)
            rod(t,q,.009,'583c35',n=3)
            branch([q-d*.129,q-d*.065,q],[.015,.031,0],'661f40 b95483 e091ad',5)
        fan(p,7,r*.96,'5e2943 af5074 d797a3','bloom',.84,1.7)
        grass(p-Y*.24,8,r*1.33,'453121 73542b b1864b')
    chips(v(-.75,0,.21),5,.45,'peat')

def snag(p,h,r,lean,c,m='bark'):
    q=p+lean
    rings=root([p-Y*.68,p,p+Y*h*.24+lean*.22,q+Y*h*.73,q+Y*h],
               [r*1.42,r*1.6,r*1.23,r*.86,r*.78],c,12,m,cap=True)
    for j,t in enumerate(rings[-1][::2]):
        a=t-q-Y*h
        branch([t-Y*.14-a*.21,t-a*.16,t+a*.15+Y*U(.034,.25)*h],[r*.29,r*.31,0],c,5,m)
    proxy([p-Y*.76,p+Y*.17,q+Y*(h+.06)],[r*1.33,r*1.47,r*.78],c,m,4,cap=True)
def fen():
    c='453536 635449 ac8760'
    P=[v(-.63,-.69),v(-.59,.2),v(-.46,.61,.08),v(-.21,.79,.1),v(.16,.75,.05),v(.42,.46),v(.72,.22,-.13),v(.93,-.18,-.19)]
    root(P,[.35,.34,.26,.19,.16,.19,.22,.13],c,16)
    proxy(P,[.33,.33,.25,.2,.18,.2,.21,.13],c,'bark',3)
    for x,z,h,r in [(-.57,-.09,1.2,.195),(.67,-.11,.73,.15),(-.89,.34,.52,.114)]:
        snag(v(x,0,z),h,r,v(U(-.16,.18),0,-.04),c)
    for i in range(8):
        p=P[1 if i<4 else -2];a=i*2.35
        root([p,p+rad(a,.33,-.036),p+rad(a,.47,-.18),p+rad(a,.68,-.31)],[.113,.095,.056,0],c,6)
    foot((0,0),(1.1,.48),'peat')
    for j in range(7):
        p=v(U(-.29,.23),U(.18,.53),U(-.1,.19))
        bead(p,U(.015,.043),'b8c849',5,e=.85)
        if j<3:
            with b.far():bead(p,.043,'b8c849',3,e=.8)
    for p,h in [(v(-.71,0,.38),.88),(v(.68,0,.23),.66),(v(-.1,0,-.38),1.11),(v(.2,0,.51),.28)]:
        grass(p,19,h)
        fan(p,10,h*.78,'303621 6e762f 98a24c','palm',.47,1.5)
        if h>.6:
            before=b.r.bit_generator.state
            with b.far():sprig(p,v(p[0],.81,.05),.47,h*1.22,'737d38','palm',.45,Z+.68*X,1)
            b.r.bit_generator.state=before
    for p in [P[2]-X*.048,P[3],P[4],P[4]+X*.1]:
        stone(p+Y*.139,(.226,.121,.21),'99b386','moss')
        fan(p+Y*.179,8,.34,fern,'vine')
    for j in range(7):
        a=U(-.35,.32)
        root([v(a,.79,.1),v(a+.032,.606,.185),v(a-.022,U(.29,.52),.22)],[.023,.017,0],c,5)

def jade():
    foot((0,0),(.79,.58),'moss')
    path=[rad(a,.71-.023*a,.16+a*.048) for a in np.linspace(.5,10,24)]
    branch(path,[.224]*24,'a4b494 e7e9c8 b4c0a3',10,'mossrock',cap=True,soft=.67)
    # patterned stone scutes
    for i in range(1,22):
        p=path[i]
        d=norm(path[i+1]-path[i-1])
        branch([p-d*.035,p,p+d*.04],[.221,.242,.217],'b5b57b fff5cd a8a673',9,'cliff',soft=.42)
    with b.at((-.42,.73,.47),(12,-28,-7)):
        stone(v(0,.09),(.306,.191,.415),'f0edd0','cliff')
        jaw_start=len(b.k['s'])
        block(v(0,.025,.23),(.46,.172,.574),'d8d6b3')
        block(v(0,-.082,.24),(.439,.084,.511),'afaf94')
        for j in [-1,1]:
            bead(v(j*.251,.125,.236),(.057,.061,.104),'2a331e',8)
            bead(v(j*.291,.129,.258),(.026,.051,.052),'bc9644',6,'brushed')
            bead(v(j*.118,.106,.471),(.031,.024,.049),'474e3c',5)
            rod(v(j*.28,.145,.024),v(j*.219,.201,.34),.061,'e9ddb5','cliff',7,.033)
        # Taper the carved jaws toward the nose, along the local Z axis.
        for d in b.k['s'][jaw_start:]:
            local=(d['p']-b.M[:3,3])@b.M[:3,:3]
            local[...,0]*=1-.33*np.maximum(0,local[...,2]-.14)/.4
            d['p']=local@b.M[:3,:3].T+b.M[:3,3]
    box((0,0),1.29,1.17,.58)
    mass(v(0,.14),(.93,.54,.85),'c6d2b3','mossrock',7)
    mass(v(-.571,.582,.56),(.372,.4,.494),'dbd9b5')
    for a,h,l,w,c in [(3.64,1.66,.87,.44,'317049'),(5.7,1.38,.83,.49,'729135'),(2.91,1.29,.85,.4,'438443'),(1.02,.97,.69,.34,'597e35'),(4.96,1.55,.59,.31,'459443')]:
        leaf(v(.05,.31,-.04),a,h,l,w,c)
    for p in [v(-.39,.62,-.18),v(.34,.49,.146),v(-.1,.29,.68)]:
        fan(p,9,.42,'1f4531 4f8641 97b74a','vine')
        stone(p,(.237,.105,.181),'85ce91','moss')
    q=v(.24,1.41,.41)
    proxy([v(0,.49),q,q+Y*.32],[.025,.126,0],'59722e ba2519 f86b28',n=4)
    rod(v(0,.32),q,.027,'57763b')
    for i in range(15):
        d=rad(i*2.4)
        p=q+Y*(i*.019-.08)
        w=.087-i*.0034
        branch([p,p+d*w+Y*.05,p+d*w*1.57+Y*.138],[.043,.057,0],'88182a e33022 ff7435',5)
    for p in [v(.61,.34,.29),v(-.63,.18,-.03),v(.08,.31,-.54),v(.13,.03,.7)]:fan(p,11,.47,fern)

    p=v(-.38,.937,.405)
    stone(p,(.191,.066,.134),'a8d78a','moss')
    fan(p,7,.24,fern,'vine')
    fan(v(.298,.51,.384),8,.46,fern,'fern')

def halcyon():
    ivory='76573a bca678 e3d0a1'
    P=[v(-1.27,.27,-.22),v(-.73,.155,-.23),v(-.26,.21),v(.36,.16,.26),v(.94,.28,.26),v(1.29,.41,.36)]
    root(P,[.067,.165,.244,.176,.139,0],ivory,16,'fur')
    proxy(P,[.07,.16,.25,.18,.15,0],ivory,'fur',5)
    for i,(x,y,z) in enumerate([(-.96,.64,-.28),(-1.3,.21,.24),(-.46,.11,.65),(.5,.57,-.28),(.91,.59,.12),(1.2,.07,-.09)]):
        p=P[1+i//2*1+(i>=3)]
        q=v(x,y,z)
        t=p*.53+q*.47-Y*.052
        root([p,t,q,q+v(.04,.09,-.06)],[.117,.091,.049,0],ivory,9,'fur')
        root([t,t+G(.13)+Y*.13,q+G(.14)],[.037,.029,0],ivory,6,'fur')
        if i%3==0:proxy([p,t,q],[.12,.07,0],ivory,'fur',3)
    foot((-.22,-.13),(.84,.42),'sand','e9cfab')
    q=v(.49,.238,.507)
    with b.at(q,(26,4,-34)):
        turn(v(),[(-.223,0),(-.183,.127),(-.084,.21),(0,.226),(.072,.218),(.18,.144),(.224,.07),(.251,.061),(.251,0)],'42392c 498076 b38347','brushed',16)
        for j in range(6):
            a=j*tau/6
            branch([rad(a,r,h) for r,h in [(.05,-.206),(.19,-.136),(.231,0),(.185,.143),(.056,.246)]],[.009]*5,'7b643d b7a167',5,'fur')
        turn(v(),[(-.014,.222),(0,.245),(.022,.222)],'c29857','brushed',16)
        path=[v(.076*cos(a),.292+.074*sin(a)) for a in np.linspace(-pi*.6,pi*1.4,10)]
        branch(path,[.021]*10,'b19255',5,'brushed')
    with b.far():bead(q,.257,'799475',6,'brushed',rd=.89)
    for p in [v(-.56,.6,-.29),v(-.04,.46,-.18),v(-.83,.36,.06)]:
        root([v(-.42,0,-.2),p],[.048,.025])
        hedge(p,(.365,.28,.33),13,'24382a 64783c 98a94b')
        for j in range(6):
            d=rad(2.4*j)
            a=p+d*.16+Y*U(0,.19)
            rod(p,a,.01,'79502e',n=3)
            branch([a,a+d*.085+Y*.047,a+d*.183+Y*.09,a+d*.23+Y*.081],[0,(.111,.023),(.08,.018),0],'35503b 69823d a5ad50',6,axis=rad(2.4*j+pi/2),soft=.65)
    for p in [v(-.52,.09,.35),v(.08,.17,.41),v(.9,.13,.05)]:
        branch([p-X*.24-Y*.13,p,p+v(.065,.19,.126)],[.022,.015,.009],'477533',5)
        fan(p,10,.38,green,'vine')
        flower(p+v(.065,.19,.126),.103,'831356 b5539c f290c1',(32,19,0),6,'fdca9c',.82)
    chips(v(.58,0,.49),8,.51,'sand','dfcca9')


def dusk():
    foot((0,0),(.83,.52),'peat')
    wood='97836c'
    with b.at((0,0,0),(-6,0,13)):
        b.box((0,.535,0),(.285,2.65,.27),'planks',wood,.027)
        fb(v(0,.535),(.3,2.65,.28),wood,'planks')
        for y,r,h in [(1.76,.41,.114),(1.91,.51,.21),(2.04,.295,.068),(.34,.39,.14)]:
            b.box((0,y,0),(r,h,r),'planks','ddc093',.023,taper=1.04 if h<.2 else .67)
        b.box((.245,1.62,0),(1.43,.15,.204),'planks','c6a080',.02)
        fb(v(.245,1.62),(1.45,.17,.214),'b6957a','planks')
        fb(v(0,1.9),(.47,.35,.47),'ceb088','planks')
        rod(v(0,1.04),v(.55,1.58),.076,wood,'planks',6)
        for j in [.73,.79,-.32]:
            b.box((j,1.62,0),(.043,.178,.23),'brushed',bronze.split()[0],.009)
        for i in range(3):
            b.box((0,.87+i*.19,.142),(.119,.112,.034),'brushed','ab844f',.007)
        with b.at((.76,1.58,.02),(6,0,-13)):
            rod(v(),v(0,-.276),.018,'665044','brushed')
            turn(v(),[(-.69,0),(-.62,.05),(-.58,.158),(-.529,.134)],bronze,'brushed',8)
            turn(v(),[(-.55,.099),(-.37,.128),(-.318,.102)],'b34510 fca133 fbc553','paint',10,e=.89)
            turn(v(),[(-.338,.206),(-.301,.195),(-.225,.045),(-.19,0)],bronze,'brushed',8)
            for j in range(4):
                d=rad(j*1.57+.36)
                rod(d*.117-Y*.568,d*.15-Y*.312,.016,'504334','brushed',5)
            proxy([v(),v(0,-.28),v(0,-.33)],[.019,.124,.186],'6f4831',n=4)
            with b.far():bead(v(0,-.44,.03),(.182,.19,.187),'e47c29',4,e=.65)
        for j in range(2):
            path=[rad(i*.67+j*3.14,.201,i*.081) for i in range(22)]
            branch(path,[.032-i*.00085 for i in range(22)],'32231e 694328',5)
            for i in range(1,22):
                fan(path[i],1,.36,'161e26 243939 4c613a','vine')
        for i in range(6):
            x=i*.212-.36
            fan(v(x,1.64,.06),4,.33,'15242c 354d40 596733','broad')
            if i<4:
                sprig(v(x,1.66,.12),v(.21,-1,.18),.25,U(.31,.69),'557647','vine',.3,X,4)
        for x,y,z,w in [(-.18,1.62,.23,.141),(.14,1.68,.21,.091),(.4,1.58,.17,.078),(.17,.63,.21,.124),(-.12,.4,.25,.074),(0,1.2,-.21,.12)]:
            flower(v(x,y,z),w,'3d1b69 8056b6 b590f8',(63 if z>0 else -57,11,23),5,'f6ba77',.54)
    fan(v(.02,.08,.16),13,.61,fern)
    for p in [v(-.41,.021,.015),v(.22,.022,-.25),v(-.216,.03,-.282)]:
        stone(p,(.32,.219,.229),'b8b392')
    for i in range(6):
        t=v(-.64+i*.134,1.52+i*.03,.055)
        branch([t,t+Z*.112,t+v(.05,-U(.18,.58),.21)],[.018,.016,.004],'303927 54622c',5)
    chips(v(0,0,.08),9,.63)

def ember():
    foot((0,0),(1.01,.61),'ash')
    c='53403d a18b87 503f39'
    for i in range(8):
        a=i*.785+.14
        d=rad(a)
        h=[.61,.245,.16,.41,.82,1.07,.91,.71][i]
        q=d*.33+Y*h
        P=[d*U(.77,1.21)-Y*.17,d*.54+Y*.085,d*.326+Y*.16,q-X*.09,q+Y*U(.01,.22)-X*.18]
        for s in [-1,1]:
            g=rad(a+pi/2,.083*s)
            root([P[1]+g,P[2]+g,q+g*.78,q+g*2+Y*U(.017,.19)],[.067,.063,.048,0],'564345 c8aea0 736054',7,'basalt')
        root(P,[.094,.176,.149,.121,0],c,10,'basalt')
        proxy(P[::2],[.163,.193,0],c,'basalt',3)
        if i in (4,5,6,7):
            for j in [-1,1]:
                g=rad(a+.42*j,.116)
                branch([P[2]+g,q*.71+g+Y*.134,P[3]+g,P[4]+g*.62],[.033,.022,.034,0],'70514a b6a8a4 997573',5,'basalt')
        root([P[1],P[0]*.7+P[1]*.3+Z*.18,P[0]+Z*.34],[.09,.078,0],c,6,'basalt')
        for j in range(2):
            p=q+G(.052)
            root([P[2],p,p+Y*.12-X*.076],[.071,.049,0],c,5,'basalt')
    for i in range(23):
        p=rad(i*2.4,U(.05,.29),U(.14,.318))
        bead(p,(.093,.048,.078),'4d1215 ad2a09 e45916',6,e=U(.23,.54))
        if i%3!=0:
            bead(p+v(.024*sin(64*i),.026,.009),(.073,.033,.055),'472423 805049 3b3031',5,'basalt')
    with b.far():bead(v(0,.21),(.24,.097,.21),'a83312',6,e=.61)
    for p,h in [(v(.39,.06,.35),.97),(v(.58,.03,.21),.73),(v(-.55,0,-.14),.58)]:
        q=p+v(.16,h,.06)
        rod(p,q,.016,'4f3326 935038',n=5,end=.006)
        if h>.62:proxy([p,q-Y*.22,q],[.02,.052,.038],'59442e 8f5334 ec6171',n=3)
        for j in range(10):
            t=j*.062+.13
            d=rad(j*2.4,.55,1)
            sprig(p*(1-t)+q*t,d,.089,.24*(1.3-t),'747534','bigleaf',.67,rad(j*2.4+pi/2))
        for j in range(8):
            a=j*2.4
            r=q+(p-q)*(.034*j)+rad(a,.026)
            if j in (2,4,5):
                flower(r,.047,'791736 ce3453 ef7d78',(34,j*67,5),4,'feb461',.44)
            else:
                bead(r,(.031+j*.002,.042,.033),'6c142d dc4561 f59184',5)
    for p in [v(-.56,.02,.3),v(.51,.061,-.36),v(.65,0,.38)]:fan(p,9,.45,'20221a 423e28 75642e','vine')
    chips(v(.05,0,.19),10,.88,'basalt')

def parts(k):return [d for ds in k.values() for d in ds]
def count(k):return sum(len(d['p']) for d in parts(k))
def extent(k):
    p=np.concatenate([d['p'] for d in parts(k)])
    return p.min((0,1)),p.max((0,1))

def finish():
    assert 30<=len(b.k.get('l',[]))<=90
    # Retain large sprays in separate parts of the outline before filling gaps.
    if extent(b.farv)[0][1]>-.61:
        proxy([v(0,-.68),v(0,.02)],[(.47,.29),(.65,.41)],'967c6b','loam',4)
    cards=b.k['l']
    ctr=np.array([t['p'].mean((0,1)) for t in cards])
    size=np.array([np.linalg.norm(np.ptp(t['p'],(0,1))) for t in cards])
    score=size.copy()
    for i in range(min(len(cards),(156-count(b.farv))//2)):
        j=score.argmax()
        if score[j]<=0:break
        d=cards[j]
        u={k:v[[0,-1]].copy() for k,v in d.items()}
        # reconstruct a single quad from base and tip
        for k,t in u.items():
            t[0,2]=d[k][-1,1]
            t[1,0]=d[k][0,0]
        u['p']=ctr[j]+(u['p']-ctr[j])*1.31
        u['c'][...,:3]*=1.14
        b.farv.setdefault('l',[]).append(u)
        score=np.minimum(score,size*(np.linalg.norm(ctr-ctr[j],axis=1)+.12))
        score[j]=0
    b.crisp()
    for k in [b.k,b.farv]:
        for d in k.get('s',[]):
            d['c'][...,3]*=np.clip(.53+1.26*d['p'][...,1],.32,1.)
def build(name):
    global b,U,G
    b=B(100+names.index(name))
    U=b.r.uniform
    G=lambda s:b.r.normal(0,s,3)
    globals()[name]()
    finish()
    assert 2400<=count(b.k)<=3600 and 90<=count(b.farv)<=160, name
    lo,hi=extent(b.k)
    print(name,count(b.k),len(b.k['l']),count(b.farv),lo.round(2),hi.round(2),flush=True)
    assert max(lo[1],extent(b.farv)[0][1])<=-.6
    b.save('fl_'+name+'_b',.31,14)



def read(name):
    """Decode the kit's packed attributes without losing card UVs or emission."""
    data=(ROOT/'game'/'models'/('fl_'+name+'_b.glb')).read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+n])
    def get(i):
        a=doc['accessors'][i]
        o=doc['bufferViews'][a['bufferView']]['byteOffset']
        dt={5126:'<f4',5125:'<u4',5121:'u1'}[a['componentType']]
        x=np.frombuffer(data,dt,count=a['count']*dict(VEC3=3,VEC2=2,VEC4=4,SCALAR=1)[a['type']],offset=28+n+o)
        return x.reshape(a['count'],-1)/(255 if dt=='u1' else 1)
    result={}
    for node in doc['nodes']:
        part=result[node['name']]={}
        for pr in doc['meshes'][node['mesh']]['primitives']:
            k=doc['materials'][pr['material']]['name'] if 'material' in pr else 'col'
            ix=get(pr['indices']).astype(int).reshape(-1,3)
            part[k]={key:get(i)[ix] for key,i in pr['attributes'].items()}
    return result

def studio():
    """Cycles studio. Distances are horizontal and eye height stays fixed."""
    global scene,sun,cam,world,materials,soil
    materials={}
    scene=bpy.context.scene
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    scene.render.engine='CYCLES'
    scene.cycles.samples=4
    scene.cycles.max_bounces=0
    scene.render.threads_mode='FIXED'
    scene.render.threads=7
    scene.cycles.transparent_max_bounces=15
    scene.cycles.use_denoising=True
    scene.render.use_persistent_data=True
    scene.render.resolution_percentage=100
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    def add(d):
        o=bpy.data.objects.new('rig',d);scene.collection.objects.link(o);return o
    cam=add(bpy.data.cameras.new('player'))
    scene.camera=cam
    cam.data.sensor_fit='HORIZONTAL'
    sun=add(bpy.data.lights.new('sun','SUN'))
    sun.data.angle=.102
    scene.world.use_nodes=True
    world=scene.world.node_tree.nodes['Background']
    bpy.ops.mesh.primitive_plane_add(size=650)
    g=bpy.context.object
    soil=bpy.data.materials.new('earth')
    soil.use_nodes=True
    g.data.materials.append(soil)
    tree=soil.node_tree
    noise=tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=4.6
    tree.links.new(tree.nodes.new('ShaderNodeTexCoord').outputs['Object'],noise.inputs[0])
    colors=tree.nodes.new('ShaderNodeValToRGB')
    tree.links.new(noise.outputs[0],colors.inputs[0])
    tree.links.new(colors.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
    tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1
    return colors.color_ramp

def material(layer):
    if layer in materials:return materials[layer]
    m=materials[layer]=bpy.data.materials.new(layer)
    m.use_nodes=True
    nt=m.node_tree;new=nt.nodes.new;link=nt.links.new
    bs=nt.nodes['Principled BSDF']
    tex=new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(ROOT/'game/textures/cards.png' if layer=='leaves' else texture(layer)),check_existing=True)
    tint=new('ShaderNodeVertexColor')
    tint.layer_name='tint'
    mult=new('ShaderNodeMixRGB')
    mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1
    link(tex.outputs[0],mult.inputs[1]);link(tint.outputs[0],mult.inputs[2])
    link(mult.outputs[0],bs.inputs['Base Color'])
    link(mult.outputs[0],bs.inputs['Emission Color'])
    link(tint.outputs[1],bs.inputs['Emission Strength'])
    bs.inputs['Roughness'].default_value=.77
    if layer in ('glassdark','obsidian','brushed','gold'):
        bs.inputs['Roughness'].default_value=.31 if layer!='glassdark' else .1
        bs.inputs['Metallic'].default_value=.44
    if layer=='leaves':
        cut=new('ShaderNodeMath');cut.operation='GREATER_THAN';cut.inputs[1].default_value=.39
        link(tex.outputs[1],cut.inputs[0]);link(cut.outputs[0],bs.inputs['Alpha'])
    return m

def model(data):
    """Use the same triangles as the game, including double-sided cutouts."""
    P=[];N=[];T=[];C=[];M=[]
    for k,d in data.items():
        P.append(d['POSITION'])
        N.append(d['NORMAL'])
        T.append(d['TEXCOORD_0'])
        uv=d['TEXCOORD_1']
        c=d['COLOR_0'].copy()
        c[...,:3]*=(.2+.8*c[...,3:])
        c[...,3]=.072+(0 if k=='l' else uv[...,1]*2.2)
        C.append(c)
        M.extend([int(x) if k=='s' else -1 for x in uv[:,0,0]])
    def coords(P):return [(x,-z,y) for x,y,z in np.concatenate(P).reshape(-1,3)]
    mesh=bpy.data.meshes.new('assembly')
    mesh.from_pydata(coords(P),[],np.arange(3*len(M)).reshape(-1,3).tolist())
    layers=sorted(set(M))
    for i in layers:mesh.materials.append(material(list(L)[i] if i>=0 else 'leaves'))
    mesh.polygons.foreach_set('material_index',np.searchsorted(layers,M).astype('i'))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(M),bool))
    mesh.normals_split_custom_set_from_vertices(coords(N))
    uv=np.concatenate(T).reshape(-1,2)
    uv[:,1]=1-uv[:,1]
    mesh.uv_layers.new().data.foreach_set('uv',uv.astype('f').ravel())
    mesh.color_attributes.new(name='tint',type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',np.concatenate(C).astype('f').ravel())
    obj=bpy.data.objects.new('model',mesh)
    scene.collection.objects.link(obj)
    return obj

def shoot(obs,distance,width,az,aim,w,h,light='day'):
    import mathutils
    for o in scene.objects:
        if o.name.startswith('model'):o.hide_render=o not in obs
    sun.rotation_euler=(.83,0,-.74)
    sun.data.energy=4.15
    sun.data.color=(1,.88,.73)
    world.inputs[0].default_value=(.51,.65,.82,1)
    world.inputs[1].default_value=.83
    if light=='low':
        sun.rotation_euler=(1.326,0,1.21)
        sun.data.energy=5.45
        sun.data.color=(1,.53,.21)
        world.inputs[0].default_value=(.4,.46,.61,1)
        world.inputs[1].default_value=.56
    if light=='night':
        sun.data.energy=.38
        sun.data.color=(.53,.68,1)
        world.inputs[1].default_value=.135
    cam.location=(distance*sin(az),-distance*cos(az),1.7)
    cam.rotation_euler=(mathutils.Vector((0,0,aim))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=36*(distance**2+(1.7-aim)**2)**.5/width
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.filepath=str(CACHE/'frame.png')
    bpy.ops.render.render(write_still=True)
    return Image.open(CACHE/'frame.png').convert('RGB')

def review(which):
    soil_ramp=studio()
    for name in selected:
        data=read(name)
        near=model(data['mesh'])
        far=model(data['far'])
        y=max(d['POSITION'][:,:,1].max() for d in data['mesh'].values())
        c=hexc(dict(halcyon='beac86',iron='524039',ember='493b36',fen='354033',jade='34402b',dusk='34303c',glimmer='364944',cinder='645956',grey='48453d',wraith='736d5c').get(name,'626243'))
        for el,t in zip(soil_ramp.elements,[.51,1.53]):el.color=(*c*t,1)
        if which!='plates':
            scene.cycles.samples=3
            image=shoot([near] if which!='far' else [far],3 if which!='far' else 40,max(3.68,y*1.88),{'first':.29,'second':-1.96,'third':-.41,'far':.29}[which],y*.445,490,350,'low' if which=='third' else 'day')
            image.save(CACHE/(which+name+'.png'))
        else:plate(name,near,far,y)
        for o in list(scene.objects):
            if o.name.startswith('model'):bpy.data.objects.remove(o,do_unlink=True)
        print('photographed',name,flush=True)
    if which!='plates':sheet(which,selected)
def sheet(which,group):
    out=Image.new('RGB',(1960,350*((len(group)+3)//4)))
    for i,name in enumerate(group):
        out.paste(Image.open(CACHE/(which+name+'.png')),(490*(i%4),350*(i//4)))
    out.save(CACHE/(which+'.jpg'),quality=94)



def cinder():
    foot((0,0),(1.17,.73),'ash','d8cecb')
    # broken columnar basalt, parted down a cooling fault
    for i,(x,z,h,r,tilt) in enumerate([(-.46,-.16,1.11,.43,5),(.34,-.24,.8,.38,-5),(-.348,.32,.66,.31,4),(.274,.28,.38,.33,-6),(.82,-.1,.46,.244,-19),(-.81,.19,.34,.25,16)]):
        p=v(x,0,z)
        with b.at(p,(U(-9,9),U(-38,38),tilt)):
            # Offset fractures across adjoining faces. The dark edge folds into
            # the shaft and back out again instead of lying on top of the stone.
            verts=[];colors=[];faces=[]
            for k in range(9):
                for j in range(7):
                    a=tau*j/7+.38
                    cut=h*(.57+.196*sin(2.21*j+1.3*i))
                    top=h+.09*r*sin(4.81*j+i)
                    y=[-.84,.03,cut-.044,cut-.009,cut,cut+.029,top-.081,top-.036,top][k]
                    w=[1.21,1.12,1.057,1.046,.891,1.033,1.004,1,.867][k]
                    p=rad(a,r*w*(1+.054*cos(4*j+i)),y)
                    verts.append(p)
                    colors.append(hexc('f2e4fa')*[.42,.68,.84,.76,.17,.78,.94,.91,1][k])
                    if k:
                        u=k*7+j
                        s=k*7+(j+1)%7
                        faces.extend([(u-7,u,s),(s,s-7,u-7)])
            for j in range(1,6):faces.append((56,57+j,56+j))
            surfaces(b,verts,faces,colors,mat='basalt',soft=.39)
            if i<4:
                a1=verts[56];a2=verts[60]
                center=(a1+a2)*.5+Y*.018
                branch([a1,center,center+rad(i+.3,.072),a2],[.011,.017,.009,0],'17151b 252326',3)
            for j in range(2):
                t=h*(1-.27*j)
                block(v(.013,t-.091),(1.26*r,.134,1.54*r),'dad6dc',(4,34,9),'basalt',.021)
            if i<5:proxy([v(0,-.81),v(0,h*.92),v(0,h)],[r*1.17,r,0],'ede2fd','basalt',4,plane=True)
    box((-.14,-.07),1.24,.84,.71)
    for p in [v(-.55,.023,-.49),v(.461,.034,-.51)]:
        chips(p,6,.48,'ash','ded9d6',.24)
        grass(p,7,.431,'211c1c 473637 6d4c39')
    branch([v(-.123,.64,-.17),v(-.098,.51,.05),v(-.032,.351,.26),v(-.062,.28,.433),v(.04,.127,.54),v(.029,.03,.64)],
           [.008,.038,.031,.022,.031,0],'63120b cf3e0e 9d2311',7,e=.56)
    stone(v(.58,.022,.37),(.69,.234,.6),'e1d1ca','ash')
    stone(v(-.59,.021,.49),(.64,.177,.44),'ecded3','ash')
    for p in [v(-.74,0,.52),v(.73,.11,.49),v(.67,.04,-.51),v(-.37,.06,-.61)]:
        chips(p,7,.53,'basalt','eee3dd',.19)
        fan(p+Y*.106,11,.43,'261e22 53332c 87654b','pine')
        grass(p,6,.43,'291f1d 493636 956c4d')

def glimmer():
    foot((0,0),(.95,.64),'obsidian')
    for i,(x,z,h,k) in enumerate([(-.42,-.21,1.84,8),(.28,.06,1.16,6),(-.83,.12,.63,4),(.68,-.23,.78,5),(-.34,.43,.58,5)]):
        p=v(x,0,z)
        stone(p,(.46,.32,.46),'d3efe1','obsidian')
        for j in range(k):
            a=j*2.4+i
            t=p+rad(a,U(.035,.18))
            h1=h*U(.48,1.21)
            d=rad(a,U(.07,.36)*h1,h1)
            w=U(.029,.062)
            c='0c363c 18a796 255152 263648 485c69 232939 70838c'
            branch([t-Y*.046,t+d*.12,t+d*.26,t+d*.47,t+d*.92,t+d,t+d+rad(a,w,w*1.34)],
                   [w*1.22,w*1.1,w,w*.68,w*.77,w*.68,0],c,5,'brushed',twist=.068)
            if j%2==0:rod(t+d*.102,t+d*.218,w*1.2,'1c8177',n=5,end=w*1.12,e=.43)
            if j<3 or (k==8 and j in (3,5,7)):
                proxy([t,t+d+Y*w],[.069,.034],'16564d 162032',n=3)
        fan(p+Y*.14,10,h*.36,'0e2024 173c39 27675d','pine')
        for j in range(9):
            t=p+rad(2.4*j,.29,U(.01,.173))
            bead(t,(.123,U(.06,.17),.111),'8ba8ad',5,'obsidian',rd=.89)
    with b.far():
        for x in [-.5,.39]:bead(v(x,.116),(.69,.263,.581),'eacfef',5,'obsidian')
    chips(v(.31,0,.45),9,.46,'obsidian','cceacc')

def wraith():
    foot((0,0),(.75,.5),'ash')
    for i,(x,y,w,d,h) in enumerate([(0,.03,.78,.58,.32),(-.07,.38,.62,.42,.22),(.08,.611,.49,.39,.149),(.114,.84,.37,.33,.15),(.047,1.049,.31,.25,.135),(.111,1.21,.22,.18,.091)]):
        stone(v(x,y),(w,h,d),'fdefe1','cliff',2,U(-8,10))
        mass(v(x,y-h*.35),(w,h*1.32,d),'e2dbd7','cliff',3)
    box((0,0),.79,.59,.85)
    bone='443938 9f9684 cac2a9'
    for i in range(3):
        path=[rad(i*2.42+j*.43+.33*sin(j),.797-.041*j+.054*sin(2.1*j),.067*j+.07*cos(j*.6+i))+v(.04,0,0) for j in range(19)]
        root(path,np.linspace(.052,.011,19),bone,7,'fur')
        for j in range(1,18,2):
            p=path[j];d=norm(p*v(1,0,1))
            q=p+d*U(.094,.26)+Y*U(.05,.26)
            t=(p+q)*.5+G(.056)
            branch([p,t,q,q+X*.064+Y*.082],[.023,.018,.009,0],bone,4,'fur')
            rod(t,t+d*.06-Y*.09,.017,'d3ba93','fur',4,0)
            if j%4==1:sprig(t,q-t,.12,.22,'877f63','vine')
    for p in [v(.41,.092,.33),v(.063,.1,-.53),v(-.447,.36,.038)]:
        fan(p,7,.406,'433f33 8a896a b3aa8e','pine')
    p=v(.133,1.38,.13)
    rod(v(.218,1.18),p,.017,'746744')
    proxy([p-Y*.21,p,p+Y*.083],[.015,.138,0],'837455 e1d6c8 fff8f6',n=4)
    flower(p,.148,'b9a48b fffef2 fffaf5',(25,20,6),7,'dea54f',.41)
    for p in [v(-.69,0,.27),v(.69,0,-.19),v(.24,0,.44)]:
        fan(p,9,.42,'39352c 746748 a1946a','fern')
        chips(p,5,.54,'ash','ded9cd')

def mother():
    foot((0,0),(.92,.56))
    for i in range(5):
        p=v(.19-i*.11,.11+i*.157,.056*sin(7*i))
        w=[.96,.8,.72,.88,1.07][i]
        stone(p,(w,.263,.56),'fff2dc','cliff',2,-8)
        if i in [0,2,4]:mass(p,(w,.25,.54),'fcebd4','cliff',5)
    box((0,0),1.38,.87,.72)
    c='302621 765033 c49760'
    P=[v(-.71,-.22,.44),v(-.84,.32,.32),v(-.87,.69,.23),v(-.69,1.01,.091),v(-.24,1.14,.061),v(.64,1.2,-.16),v(1.11,1.34,-.18)]
    root(P,[.124,.108,.156,.137,.108,.058,0],c,12,'fur')
    proxy(P,[.11,.14,.13,.12,.1,.064,0],c,'fur',3)
    for j,(x,y,z,w) in enumerate([(-.61,1.31,.06,.58),(-.26,1.11,-.26,.65),(.16,1.19,.24,.54),(.58,1.32,-.16,.59),(.73,.92,.18,.44),(-1.04,.81,.34,.36)]):
        p=v(x,y,z)
        q=P[[3,3,4,5,4,2][j]]
        root([q,p-X*.18,p,p+X*w],[.061,.053,.036,0],c,8,'fur')
        hedge(p,(w,.183,.344),14,'162e28 395740 789356','pine',1.82)
        for i in range(7):
            t=p+G(.11)
            branch([p-X*.24,t,t+X*U(.16,.46)+Y*.07],[.021,.012,0],c,4,'fur')
            if j in (0,2,4):bead(t,.035,'363656 656787',5)
    for j in range(5):
        p=P[2]+G(.042)
        q=v(-.32+j*.219,.08,.45)
        root([p,P[1]+G(.066),q,q+v(.32,-.16,.14)],[.07,.075,.051,0],c,7,'fur')
    for p in [v(-.26,.083,.49),v(.507,.116,.368),v(.9,.115,-.196)]:
        stone(p,(.28,.172,.227),'bfc69a','moss')
    chips(v(.6,0,.34),11,.79)
    grass(v(.68,0,.37),14,.47,wind=1.16)

def mushroom(p,ang,s):
    with b.at(p,ang,s):
        branch([v(0,-.11),v(.011,.045),v(-.012,.169),v(.016,.278)],[.059,.053,.036,.04],'725238 bb9569 806045',8,'fur',soft=.66)
        # uneven lamellae under a curled lip
        n=18
        edges=[rad(i*tau/n,U(.164,.198),.261+U(-.021,.016)) for i in range(n)]
        rings=[[v(.02,.239)]*n,[p*.87+Y*.013 for p in edges],edges,
               [p*.94+Y*.042 for p in edges],[p*.65+Y*.166+X*.027 for p in edges],[v(.036,.379)]*n]
        for i,(A,D) in enumerate(zip(rings,rings[1:])):
            for j in range(n):
                a,d,t,q=A[j-1],A[j],D[j-1],D[j]
                k=['946339','be8953','ae6938','773319','502217'][i]
                surfaces(b,[a,d,t,q],([(0,2,1)] if i else [])+([(1,2,3)] if i<4 else []),[hexc(k)]*4,mat='leather')
                if i==0:rod(a-Y*.006,t,.007,'d7ad75','fur',3,0)
def hollow():
    foot((0,0),(.95,.64),'moss')
    for p,r in [(v(-.11,.23,-.09),(.99,.86,.76)),(v(.54,.12,-.04),(.64,.62,.6)),(v(-.64,.21),(.54,.56,.49))]:
        stone(p,r,'6e7850','moss',3 if r[0]>.9 else 2)
    mass(v(0,.13,-.06),(1.16,.91,.78),'6a744c','moss',7)
    wood='2c2018 5e4a34 947a56'
    P=[v(-.66,0,.58),v(-.47,.23,.64),v(-.35,.66,.55),v(-.21,.82,.52),v(.04,.905,.46),v(.35,.81,.5),v(.48,.49,.614),v(.56,.23,.59),v(.79,-.12,.44)]
    root(P,[.145,.162,.096,.125,.126,.106,.136,.111,.163],wood,10)
    proxy(P[::2],[.13]*5,'91643c','bark',4)
    for i in [1,3,5,7]:
        p=P[i]
        root([p,p+v(.14,.041,-.13),p+v(.4,.095,-.48)],[.076,.047,0],wood,7)
    q=v(.034,.372,.694)
    rod(q-Z*.24,q,.39,'24170f',n=18,cap=True)
    with b.far():rod(q-Z*.26,q+Z*.105,.382,'3e2e20',n=9,cap=True)
    with b.at(q-X*.343,(0,-17,0)):
        p=X*.343
        rod(p,p+Z*.037,.339,'7c6448','planks',20,cap=True)
        for x in [-.19,-.075,.045,.168,.258]:
            h=(.328**2-x*x)**.5
            rod(p+v(x,-h,.038),p+v(x,h,.038),.006,'332113',n=3)
        for y in [-.143,.143]:
            rod(p+v(-.311,y,.05),p+v(.044,y,.05),.024,'533f31','brushed',5,.012)
        bead(p+v(.21,0,.084),.042,'8c7448',7,'gold',.0,.91)
    for p in [v(-.66,.23,.28),v(-.59,.69,.21),v(.42,.663,.15),v(.72,.173,.18),v(-.04,.89,-.15),v(.19,.33,-.59)]:
        fan(p,11,.53,fern)
    mushroom(v(.756,0,.736),(6,0,-12),1.08)
    mushroom(v(.989,0,.83),(-9,19,6),.64)
    for p in [v(-.466,.26,.601),v(.619,.223,.56),v(-.229,.796,.432),v(.194,.799,.361)]:
        stone(p,(.163,.105,.144),'647048','moss')
        fan(p,5,.3,fern,'vine')
    for j in range(3):
        p=P[j+2]
        root([p-X*.139,p+v(.054,.061,.089),P[j+3]+Z*.085,P[j+4]],[.037,.043,.032,0],wood,7)
    chips(v(.04,0,.94),6,.48)


def grey():
    foot((0,0),(.84,.51),'peat')
    snag(v(-.43,0,-.086),1.26,.182,v(.127,0,.029),'53443a b7956f f6ddad','planks')
    snag(v(.63,0,-.26),.49,.133,v(.04,0,.05),'483c2e ad9673 c6ae84','planks')
    rope='8c7651'
    for i in range(4):
        path=[v(-.331,.919+.046*i,-.059)+rad(t,.193,.036*cos(t+i)) for t in np.linspace(0,tau,14)]
        branch(path,[.023]*14,rope,5,'fur')
    def knot(t,u):
        return v(-.33+1.04*t-.16*u,1.03-.606*t-.22*sin(pi*t)-u*(.58-.36*t),.144-.203*t+.13*sin(t*pi)+.046*sin(9*t+u))
    for j in range(4):
        pts=[knot(i/8,j/3) for i in range(9)]
        branch(pts,[.018 if j==0 else .009]*9,rope,4,'fur')
        if not j:proxy(pts[::2],[.024]*5,rope,'fur',3)
    for i in range(9):
        pts=[knot(i/8+.045*sin(j*pi/2),j/6) for j in range(7)]
        branch(pts,[.011]*7,rope,4,'fur')
        if i%2==0:bead(pts[-1],(.041,.063,.044),'635a4a',5)
    for p,h in [(v(-.76,0,.19),1.19),(v(.61,0,.11),.91),(v(-.16,0,-.33),1.46),(v(.05,0,.37),.37)]:
        grass(p,15,h,'383725 626730 b79a4a',.22)
        fan(p,10,h*.69,'373622 818342 baa55c','palm',.28,1.62)
        if h<.5:continue
        for j in range(3):
            q=p+v(U(-.24,.25),h*U(.82,1.29),U(-.19,.19))
            d=norm(q-p)
            rod(p,q,.013,'61522d 908343',n=4)
            branch([q,q+d*.035,q+d*.207,q+d*.24,q+d*.33],[.019,.042,.037,.012,0],'432312 773e1f 955128 bc9553',6,'fur')
            if j==0 or j==1 and h>1.3:proxy([p,q,q+d*.24],[.022,.054,.039],'74502a',n=3)

def fold():
    foot((-.13,0),(1.21,.56))
    # terracotta body and open lip, dark hollow
    with b.at((.457,.302,.222),(71,29,-22)):
        clay='76452a c6895a f2c892'
        turn(v(),[(-.65,0),(-.65,.218),(-.55,.226),(-.51,.134),(-.41,.131),(-.35,.219),(-.19,.363),(.013,.425),(.117,.415),(.228,.323),(.33,.246),(.412,.267),(.451,.342),(.516,.354),(.53,.291),(.418,.219),(.293,.19),(.126,.18),(.062,0)],clay,'leather',18,jitter=.032)
        turn(v(),[(.16,.115),(.165,.209),(.17,0)],'331d16','fur',12)
        for y,r in [(.12,.421),(.333,.262),(-.356,.226)]:
            turn(v(),[(y-.023,r-.012),(y,r+.021),(y+.026,r-.014)],'b08359','brushed',16)
        for a in [0,pi]:
            P=[rad(a,r,h) for h,r in [(.346,.243),(.383,.382),(.325,.472),(.21,.494),(.137,.417)]]
            branch(P,[.04,.055,.045,.043,.063],clay,8,'leather')
        proxy([v(0,-.63),v(),v(0,.465),v(0,.462)],[.24,.47,.343,0],'b8815a','leather',7,plane=True)
    for x,y,z,w,d,k in [(-.72,.62,-.12,.45,.43,26),(-.14,.55,-.21,.46,.48,23),(.44,.37,-.34,.41,.31,17),(-.62,.27,.4,.52,.33,15)]:
        p=v(x,y,z)
        root([v(x,-.13,z),p,p+X*.28],[.099,.06,0],n=7)
        with b.at(p,(0,U(-12,12),U(-6,6))):
            b.box(v(),(w*1.56,y*1.42,d*1.44),'moss','72a160',.088)
            fb(v(),(w*1.91,y*1.79,d*1.85),'91ae7a','moss')
        hedge(p,(w,y*.69,d),k,'10271d 34542c 69923b')
        for j in range(4):
            q=p+G(.12)+Y*y*.63
            branch([p,q,q+v(.19,.209,.042)],[.031,.019,0],'563d25 807335',5)
    for p in [v(-.23,.13,.63),v(.99,.041,.08)]:
        fan(p,4,.37,green,'vine')
        chips(p,7,.44)
    for i in range(9):
        p=v(-1.042+i*.094,.67,.261)
        q=p+G(.119)+Y*.34
        branch([p,q,q+G(.162)],[.035,.022,0],'67412b 79813c',5)
        for j in range(3):
            a=j*2.4
            branch([q,q+rad(a,.086,.038),q+rad(a,.176,.076)],[0,(.068,.021),0],'264425 537b32 7d962c',5)
    grass(v(-.91,0,.31),11,.41)

def last():
    foot((0,0),(1.09,.48))
    for i,(x,y,z,w,h,tilt) in enumerate([(-.84,.09,.02,.72,.54,-8),(-.21,.16,.04,.633,.59,2),(.478,.17,-.06,.816,.62,3),(1,.076,-.12,.343,.44,11),(-.61,.53,-.02,.747,.336,6),(.102,.636,-.03,.657,.315,4),(.654,.611,-.1,.464,.283,-8),(-.31,.911,-.051,.67,.304,5),(.273,.902,-.09,.419,.221,-5),(-.383,1.18,-.048,.38,.224,-9)]):
        with b.at(v(x,y,z),(U(-6,6),U(-7,7),tilt)):
            block(v(),(w,h,.68),'f3dfbf' if i%3 else 'f4c199',m='cliff')
            if i in (0,1,2,3,4,5,6,7,9):fb(v(),(w,h,.663),'efd4ae')
            if i in [1,4,5,7]:
                for j in [-1,1]:
                    pts=[v(0,.107*j,.345),v(-.094,.021*j,.345),v(0,-.052*j,.345),v(.094,.021*j,.345),v(0,.107*j,.345)]
                    branch(pts,[.011]*5,'b38b58',4,'brushed')
    box((-.119,-.05),1.72,.61,.813)
    P=[v(-.49,1.23,-.33),v(-.5,1.317,-.12),v(-.41,1.325,.218),v(-.355,1.253,.344),v(-.301,1.023,.354),v(-.18,.906,.378),v(-.143,.724,.44)]
    for s in [1,-1]:
        path=P+[v(s*.16*(i/6)**2,.06*s*i/6,0) for i in range(7)]
        branch(path,[(.053,.008)]*7,'94362e d46b43 f2a265',6,'fabric',axis=X,twist=.136)
    with b.far():rod(P[3],P[-1],.067,'ce724e',n=3)
    for p in [v(-.87,.03,.39),v(.31,.03,.364),v(.994,0,.251),v(.447,.567,.206),v(-.58,.37,-.32)]:
        fan(p,11,.32,green,'bigleaf',.26,1.39)
        grass(p,7,.31)
        for j in range(2):
            q=p+v(U(-.12,.12),U(.135,.256),U(.04,.13))
            rod(p,q,.011,'6d7636',n=3)
            flower(q,U(.062,.093),'662066 9b59b0 dea9da',(U(5,31),14,9),5,'ff9421',1.17)
            rod(q,q+Y*.107,.013,'ff8112',n=4)
    for p in [v(-.713,.36,.244),v(.35,.447,-.271),v(.71,.056,.266)]:
        stone(p,(.188,.083,.133),'dfe38a','moss')
        fan(p,7,.278,fern,'vine')
    chips(v(-.5,0,.277),11,.51,'cliff')


places=['Royal road','Giant steps','Wet heather','Black water','Cliff jungle','Southern beach','Lantern marsh','Scorched roots','Ash barrens','Teal ground','Dead woods','Windy plateau','Door hills','Lake margin','Old hedge','Sunrise road']
def audit(strict=True):
    rows=[]
    for name,place in zip(names,places):
        data=read(name)
        cnt={}
        issues=[]
        for key,part in data.items():
            size=0
            for kind,d in part.items():
                p=d['POSITION']
                size+=len(p)
                area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
                if area.min()<1e-9:issues.append((key,kind,'degenerate',sum(area<1e-9)))
                if key=='col':continue
                if not all(np.isfinite(q).all() for q in d.values()):issues.append('nan')
                if np.min(np.linalg.norm(d['NORMAL'],axis=-1))<.9:issues.append('normals')
                if kind=='s' and d['TEXCOORD_1'][...,1].max()>0 and name not in ['fen','dusk','ember','cinder','glimmer']:issues.append('light')
            cnt[key]=size
            pos=np.concatenate([d['POSITION'] for d in part.values()])
            lo=pos.min((0,1));hi=pos.max((0,1))
            if lo[1]>-.599:issues.append((key,'depth',lo[1]))
            if key=='mesh':
                dims=' × '.join('%.2f'%t for t in [hi[0]-lo[0],hi[1],hi[2]-lo[2]])
                if not 1.2<=max((hi-lo)[[0,2]])<=3.2 or hi[1]>2.5:issues.append(dims)
            if key=='col':
                assert len(np.unique(pos.reshape(-1,3),axis=0))==8 and size==12 and all(len(np.unique(pos[...,i]))==2 for i in range(3))
                collision=' × '.join('%.2f'%t for t in hi-lo)
        if not (2400<=cnt['mesh']<=3600 and 90<=cnt['far']<=160):issues.append('count')
        if ('col' in data)!=(name in 'titan jade cinder wraith mother last'.split()):issues.append('collision')
        print(name,dims,cnt,issues,flush=True)
        if strict:assert not issues
        rows.append(f"| [fl_{name}_b](game/models/fl_{name}_b.glb) | [{place}](pictures/{name}.jpg) | {dims} | {cnt['mesh']} / {cnt['far']} | {collision if 'col' in data else '—'} |")
    return '\n'.join(rows)


def label(im,x,y,text,size=16,em=False):
    f='segoeuib.ttf' if em else 'segoeui.ttf'
    try:font=ImageFont.truetype('C:/Windows/Fonts/'+f,size)
    except OSError:font=ImageFont.load_default(size=size)
    ImageDraw.Draw(im).text((x,y),text,font=font,fill='#f5d59c' if em else '#d0d7da',anchor='lm')

def plate(name,near,far,y):
    paper='#151d22'
    page=Image.new('RGB',(1446,1354),paper)
    idx=names.index(name)
    label(page,18,26,f'{idx+1:02d}    {name.upper()}',23,True)
    label(page,328,27,places[idx],19)
    label(page,1087,26,'ROADSIDE     /     1.7 m eye height',17)
    angle=dict(crown=-.29,iron=-.14,fen=.19,titan=.39,jade=-.55,halcyon=.38,dusk=.32,ember=.14,cinder=.11,glimmer=.37,wraith=.47,mother=.32,hollow=.215,grey=.31,fold=.21,last=.26).get(name,.21)
    def put(im,x,y,caption):
        page.paste(im,(x,y))
        label(page,x+12,y+im.height+15,caption)
    scene.cycles.samples=5
    width=max(3.54,1.89*y)
    aim=y*.465-.031
    if name in ('titan','iron','jade','glimmer','dusk','grey'):aim=y*.469
    if name in ('hollow','crown','mother','titan','fold','grey'):width+=.18
    if name=='titan':width,aim=4.71,.822
    if name=='fen':width,aim=4.07,.635
    if name=='glimmer':width,aim=4.57,.888
    if name=='jade':width,aim=4.32,.928
    hero=shoot([near],3,width,angle,aim,720,534)
    hero.save(CACHE/(name+'hero.png'))
    put(hero,0,52,'3 m    /    Daylight')
    put(shoot([near],3,width,-.61 if angle>0 else .49,aim,720,534,'low'),726,52,'3 m    /    Low sun')
    scene.cycles.samples=3
    for i,light in enumerate(['day','low','night']):
        put(shoot([near],10,5.84,[angle,-.77,.18][i],y*.478,478,273,light),484*i,620,'10 m    /    '+['Daylight','Low sun','Night'][i])
    near.location.x=-1.71
    far.location.x=1.71
    put(shoot([near,far],40,7.08,0,y*.46,660,390),786,930,'40 m    /    Near mesh on left, far mesh on right')
    near.location.x=0
    group=[near]
    for x,z,r,s in [(-3.8,-.28,-1.25,.72),(-2.23,-1.78,2.52,.94),(2.38,-.86,-.68,1.21),(4.27,-2.19,1.06,.77)]:
        o=near.copy()
        scene.collection.objects.link(o)
        o.location=(x,-z,0)
        o.rotation_euler.z=r
        o.scale=(s,s,s)
        group.append(o)
    near.rotation_euler.z=-angle
    put(shoot(group,8,10.64,0,.88,780,390),0,930,'Five placements    /    0.72 to 1.21 scale')
    page.save(OUT/(name+'.jpg'),quality=95,subsampling=0)

def gallery():
    board=Image.new('RGB',(2440,2024),'#141d21')
    label(board,22,41,'ROADSIDE     /     UNDERGROWTH     II',30,True)
    label(board,1956,41,'16 regions     /     3 m     /     Daylight',22)
    for i,name in enumerate(names):
        image=Image.open(CACHE/(name+'hero.png')).resize((600,445),Image.Resampling.LANCZOS)
        x=8+608*(i%4)
        y=80+485*(i//4)
        board.paste(image,(x,y))
        label(board,x+11,y+463,f'{i+1:02d}    {name.upper()}',18,True)
        label(board,x+278,y+463,places[i],17)
    board.save(OUT/'All.jpg',quality=95,subsampling=0)


def notes():
    table=audit()
    for name in names+['All']:
        with Image.open(OUT/(name+'.jpg')) as pic:
            assert pic.size==((2440,2024) if name=='All' else (1446,1354))
            pic.verify()
    page="""# Roadside undergrowth II

[All sixteen at 3 m](pictures/All.jpg) · [Blender generator](tools/under2.py)

Select a place for its picture sheet. Each sheet shows daylight and low sun at 3 m and 10 m, night at 10 m, five turned and scaled copies, and the near and far meshes together at 40 m. The eye is 1.7 m above grade. Distances are horizontal, with tighter lenses for detail at a distance.

Sizes in metres give width × height above grade × depth, including the leaf cards. Box height includes the buried part. Triangle counts include foliage and exclude collision.

| GLB | Placement and pictures | Size | Near / far | Box |
|---|---|---:|---:|---:|
"""
    end="""

**Placement.** Use Y = 0 at the soil, with +Z facing the road for the main detail. Both meshes reach at least 0.60 m below grade. Rotate and scale within 0.7–1.4. Leave space on the front of Hollow for its door and on the high side of Titan for its blocks. Each marked stone assembly has one plain collision box.

**Motion and light.** All parts are fixed, including the ajar door and ribbon. Only foliage has wind weights. Fen, Dusk, Ember, Cinder and Glimmer use small emissive surfaces. There are no independent lights or animated parts.

**Review.** The distance meshes simplify the net, thorns and leaf edges. The change is easiest to see on the thin reeds and the large tropical leaves. The pictures use the exported geometry, kit albedo, leaf atlas and baked shade in Blender Cycles. Godot wind, lighting and moving transitions remain untested.

**Rebuild.** Run `tools/under2.py` in background Blender as in GUIDE.md. Use `-- only plates` to photograph existing GLBs and `-- audit` to check them. Use `-- notes` to verify the picture set and refresh this table.
"""
    (ROOT/'NOTES.md').write_text(page+table+end,encoding='utf8')

if __name__=='__main__' and 'palette' not in args:
    if 'notes' in args:notes()
    elif 'audit' in args:print(audit('soft' not in args))
    else:
        if 'only' not in args:
            for name in selected:build(name)
        for mode in ['first','second','third','far','plates']:
            if mode in args:review(mode)
        if 'check' in args:audit(False)
        if 'plates' in args and all((CACHE/(n+'hero.png')).exists() for n in names):gallery()
        if 'verify' in args:notes()

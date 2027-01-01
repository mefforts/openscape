"""Vantage City • street shops. Local coordinates are metres, Y up, Z to the street."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import B, hexc
import numpy as np
from math import sin, cos, pi, radians
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

ink='192336'
coal='0c1424'
steel='576783'
silver='bacfdb'
ivory='fff1cc'
sun='ffb343'
peach='ff7c50'
red='f34239'
aqua='49f7fc'
mint='65ffb7'
pink='ff427e'
violet='9e68ff'
brass='d99c54'
M='brushed'
P='paint'
F='fabric'
sides=(-1,1)

def box(x,y,z,w,h,d,c,e=0,r=0,m=P):
    b.box((x,y,z),(w,h,d),m,c,r,emit=e)

def face(pts,z,c,e=0,m=P,concave=False):
    v=[(x,y,z) for x,y in pts]
    if sum(x*Y-y*X for (x,y),(X,Y) in zip(pts,pts[1:]+pts[:1]))<0:
        v.reverse()
    fs=tessellate_polygon([[Vector(p) for p in v]]) if concave else [range(len(v))]
    b.poly(v,fs,m,c,emit=e,orient=False)

def panel(x,y,z,w,h,c,e=0,m=P):
    face([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],z,c,e,m)

def rr(x,y,w,h,r,n=2):
    r=min(w*.499,h*.499,r)
    return [(x+sx*(w/2-r)+r*cos(t),y+sy*(h/2-r)+r*sin(t))
            for i,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])
            for t in [(i+j/n)*pi/2 for j in range(n+1)]]

def oval(x,y,a,h=None,n=20,t=0):
    u=radians(t)
    return [(x+a*cos(k)*cos(u)-(h or a)*sin(k)*sin(u),y+a*cos(k)*sin(u)+(h or a)*sin(k)*cos(u))
            for k in [2*pi*i/n for i in range(n)]]

def dot(x,y,z,r,c,e=0,h=None,n=16,t=0):
    face(oval(x,y,r,h,n,t),z,c,e)

def strip(A,B,z,c,e=0,z2=None,m=P):
    # outer and inner contours run counterclockwise
    N=len(A)
    b.poly([(x,y,z) for x,y in A]+[(x,y,z if z2 is None else z2) for x,y in B],
           [(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)],m,c,emit=e,orient=False)

def rim(x,y,z,w,h,r,width,c,e=0,n=2):
    strip(rr(x,y,w,h,r,n),rr(x,y,w-2*width,h-2*width,max(.005,r-width),n),z,c,e)

def plate(x,y,z,w,h,d,r,c,e=0,n=2,m=P):
    # z is the front surface. Rear lies against another panel.
    a=rr(x,y,w,h,r,n)
    strip(a,a,z-d,c,e,z,m)
    face(a,z,c,e,m)

def ring(x,y,z,r,w,c,e=0,n=24):
    strip(oval(x,y,r,n=n),oval(x,y,r-w,n=n),z,c,e)

def stroke(path,z,w,c,e=0):
    a=np.array(path,float)
    u=np.diff(a,axis=0)
    u/=np.linalg.norm(u,axis=1)[:,None]
    n=np.stack([-u[:,1],u[:,0]],1)
    m=np.vstack([n[0],n])+np.vstack([n,n[-1]])
    m*=w/(m*m).sum(1)[:,None]
    N=len(a)
    b.poly([(x,y,z) for x,y in np.vstack([a-m,a+m])],
           [(i,i+1,i+1+N,i+N) for i in range(N-1)],P,c,emit=e,orient=False)

def ray(x,y,z,sz,c,e=1):
    face([(x+cos(t)*r,y+sin(t)*r) for i in range(8) for t,r in [(i*pi/4,sz*(.34 if i%2 else 1))]],z,c,e,concave=True)

def gradient(x,y,z,w,h,lo,hi,e=.4):
    p=[(x+sx*w/2,y+sy*h/2,z) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    k=np.array([[0,1,2],[0,2,3]])
    b.tri(np.array(p)[k],None,None,P,np.array([hexc(a) for a in [lo,lo,hi,hi]])[k],emit=e)

def pole(a,d,r,c,m=M,e=0,n=7,r2=None):
    b.cyl(a,d,r,r2,m,c,n=n,emit=e)

# Three by four city lettering, with ligatures and cropped terminals.
script=[
 [[(0,3),(2,3),(2,1),(0,1),(0,2)],[(1,1),(1,0)]],
 [[(0,3),(0,1),(2,1),(2,3)],[(1,3),(1,0)]],
 [[(0,2),(2,2),(2,0),(1,0)],[(1,3),(1,1),(0,0)]],
 [[(0,0),(0,3),(2,3),(2,2),(1,2),(1,0),(2,0)]],
 [[(0,3),(1,3),(1,0)],[(0,1),(2,1),(2,2)]],
 [[(0,2),(0,3),(2,3),(2,0)],[(0,0),(1,1),(1,2)]],
 [[(1,3),(0,2),(0,1),(2,1),(2,2)],[(1,2),(1,0)]],
 [[(0,3),(0,0),(2,0),(2,2),(0,2)],[(1,2),(2,3)]],
 [[(0,3),(2,3),(2,2),(0,2),(0,0),(1,0)],[(1,2),(1,1),(2,1)]]]

def letters(x,y,z,seq,h,c,e=1.5,bold=.135,slant=0):
    for i,k in enumerate(seq):
        for line in script[int(k)]:
            stroke([(x+h*((i-(len(seq)-1)*.5)*1.04+(u-1)*.33+(v-1.5)*slant),y+h*(v-1.5)/3) for u,v in line],z,h*bold,c,e)

def shell(c,edge,neon,wall1,wall2,door=0,H=3.25):
    # Recessed lightbox, deep reveals, pilasters and a two-part top cap.
    b.colbox((0,2.65,.44),(8,5.3,.88))
    box(0,2.65,.045,8,5.3,.09,ink)
    gradient(0,H/2,.093,7.42,H,wall1,wall2,.42)
    box(0,.045,.48,7.6,.09,.8,steel,0,0,M)
    box(0,(5.26+H)/2,.421,7.95,5.26-H,.66,c,0,0,M)
    box(0,5.31,.48,8,.16,.96,ink,0,.035,M)
    box(0,5.24,.935,7.83,.042,.06,edge,.18)
    for s in sides:
        x=s*3.795
        box(x,2.625,.468,.41,5.25,.765,ink,0,0,M)
        for y,h in [(.36,.66),((H+.72)/2,H-.76),((H+5.2)/2,5.17-H)]:
            plate(x,y,.927,.36,h,.086,.065,c,0,1,M)
        plate(x,1.93,.941,.14,1.85,.02,.068,ink)
        panel(x,2.12,.944,.052,1.32,neon,1.75)
        panel(x,.338,.94,.187,.066,neon,.78)
        with b.detail():
            for j in range(3): panel(x,1.17+.09*j,.946,.07,.04,edge,.45)
            for y in [.17,.56,H+.15,5.02]: dot(x,y,.94,.031,steel,0,n=6)
        box(s*3.565,H/2,.45,.055,H,.71,edge,.1)
    box(0,H,.55,7.35,.15,.92,ink,0,.03,M)
    box(0,H-.085,.52,6.99,.034,.21,'ffda94',1.25)
    if door:
        with b.at((door*2.63,0,0)): entry(edge,neon)
    for x in [-2,2]: b.mark('warm',(x,H-.22,.89))

def entry(c,neon):
    box(0,1.6,.356,1.85,3.2,.48,ink)
    plate(0,1.55,.685,1.7,3.06,.11,.17,c,0,3,M)
    plate(0,1.62,.701,1.48,2.68,.025,.14,coal)
    gradient(0,1.61,.705,1.36,2.48,'20334c','bf7752',.38)
    for y in [.58,2.56]: panel(0,y,.71,1.41,.058,ink)
    cool=neon in (pink,aqua)
    if cool:
        gradient(0,1.61,.708,1.36,2.48,'1a2143','365878',.48)
        for j in range(5):
            panel(.37,1.582+j*.135,.711,.318,.047,neon,.67)
        for s in sides: panel(.66*s,1.593,.713,.032,1.96,neon,1.25)
    else:
        for x in [-.4,-.16,.39]: panel(x,1.58,.711,.035,1.93,'ffc881',.25)
    panel(0,.24,.71,1.13,.049,neon,.84)
    face([(-.68,1.72),(-.08,2.52),(.23,2.52),(-.68,1.31)],.716,'6c899e' if cool else '9e9190',.23)
    if cool: face([(-.68,1.217),(.297,2.52),(.354,2.52),(-.68,1.133)],.718,'a8eaff',.36)
    box(0,1.26,.747,1.51,.115,.1,ink)
    box(-.53,1.26,.81,.067,.63,.1,silver,.25,.014,M)
    plate(.05,2.18,.76,.73,.35,.04,.06,ink)
    letters(.05,2.18,.77,{sun:'28',aqua:'04' if c==silver else '73',mint:'23',pink:'71'}.get(neon,'36'),.21,neon)
    for s in sides: box(.915*s,1.58,.515,.09,3.16,.73,ink)
    box(0,.047,.91,1.87,.092,.23,c,0,0,M)

def sill(x,w,h,c,trim):
    box(x,h/2,.505,w,h,.81,c,0,.04,M)
    box(x,h,.57,w+.04,.094,.87,trim,.09,.018,M)
    panel(x,.086,.914,w-.1,.09,ink)
    panel(x,.121,.918,w-.315,.037,trim,.87)
    for u in np.linspace(-.5,.5,5)[1:-1]: panel(x+w*u,h*.52,.916,.024,h-.1,ink)

def visor(y,c,neon,w=7.6,d=1.44):
    box(0,y,(d+.47)/2,w,.185,d-.47,c,0,.041,M)
    box(0,y-.097,(d+.58)/2,w-.3,.065,d-.63,ink)
    box(0,y-.009,d,w-.19,.046,.02,neon,1.55)

def badge(x,y,z,r,c,neon):
    pole((x,y,.743),(x,y,z),r,c,n=32)
    ring(x,y,z+.007,r*.95,.038,neon,1.8,32)
    dot(x,y,z+.009,r*.853,ink,.04,n=32)

def far(c,edge,neon,wall,door=0,h=3.25,canopy=1.42):
    box(0,2.69,.39,8,5.38,.78,c)
    panel(0,h/2,.79,7.25,h,wall,.42)
    for s in sides:
        box(3.77*s,2.6,.83,.43,5.2,.14,edge)
        panel(3.77*s,2.12,.91,.07,1.3,neon,1.6)
    if door:
        panel(door*2.63,1.55,.814,1.85,3.1,ink)
        panel(door*2.63,1.63,.82,1.48,2.62,'995f48',.4)
        panel(door*2.63,1.26,.83,1.49,.12,ink)
    if canopy:
        box(0,h+.13,(.73+canopy)/2,7.56,.21,canopy-.73,edge)
        panel(0,h+.136,canopy+.006,7.36,.055,neon,1.4)
    panel(0,h-.09,.814,7.08,.058,'ffde9b',1.3)
    panel(0,5.27,.8,7.94,.14,ink)

def save(name):
    def check(*groups):
        triangles=np.concatenate([d['p'] for group in groups for ds in group.values() for d in ds])
        points=triangles.reshape(-1,3)
        lo,hi=points.min(0),points.max(0)
        assert np.allclose(lo,[-4,0,0]) and np.isclose(hi[0],4)
        assert hi[1]<=5.600001 and hi[2]<=1.800001
        # Check whole triangles against the envelope, including sloping edges.
        low=triangles[triangles[:,:,1].min(1)<2.799999]
        assert low[:,:,2].max()<=1.100001
        area=np.linalg.norm(np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0]),axis=1)
        if (area<1e-9).any(): print(name,'degenerate',triangles[area<1e-9][:2])
        return len(triangles),hi
    near,hi=check(b.k,b.detv)
    distance,_=check(b.farv)
    assert near+distance<=11000 and distance<750
    assert len(b.col)==1 and len(b.col[0])==12 and len(b.anchor)<=4
    detail=sum(len(d['p']) for ds in b.detv.values() for d in ds)
    print(f'{name:10} {near-detail:4} + {detail:3} detail, {distance:3} far, 8 x {hi[1]:.4f} x {hi[2]:.4f} m',flush=True)
    if '--check' not in sys.argv:
        b.save('fr_'+name,.85,16)


def steam(x,y,z,s,c,e):
    for i in range(3):
        stroke([(x+s*((i-1)*.225+.05*sin(j*.83)),y+s*(j*.057-(i%2)*.1)) for j in range(10)],z,.056*s,c,e)

def fr_ramen():
    claret='8b2632'
    wood='bb5934'
    shell(claret,wood,peach,'742a25','ffad51')
    visor(3.41,ink,sun)
    # Fluted enamel with a sun and a steaming bowl
    for i in range(29): box(-3.36+.24*i,4.36,.79,.157,1.66,.08,'501d2e')
    plate(.69,4.36,1.01,4.87,1.29,.2,.23,wood)
    rim(.69,4.36,1.022,4.76,1.19,.17,.065,sun,1.6)
    face(rr(.69,4.36,4.56,1,.09),1.025,claret)
    letters(.88,4.36,1.04,'03261',.74,ivory,1.35)
    badge(-2.17,4.46,1.26,1.015,claret,peach)
    with b.at((-2.17,4.46,1.28)):
        face([(-.69,.01),(-.58,-.25),(-.28,-.48),(.28,-.48),(.58,-.25),(.69,.01)],.01,red,1)
        panel(0,.02,.02,1.4,.09,ivory,1.7)
        panel(0,-.55,.02,.58,.08,sun,1.5)
        steam(-.16,.18,.04,.9,ivory,1.4)
        for i in range(2): stroke([(.13+.1*i,.08),(.4+.13*i,.62-.08*i)],.05,.05,sun,1.7)
    # Tiled kitchen, menu tabs, crockery
    for y in [1.29,1.52,1.75,1.98,2.21]: panel(0,y,.1,7,.018,'a65431')
    for j in range(15): panel((j-7)*.45,1.72,.101,.013,1.13,'a65431')
    box(0,1.71,.183,6.85,.075,.18,'672939')
    for i in range(11):
        x=(i-5)*.46
        panel(x,2.22,.115,.38,.77,'ffcf83',.42)
        for j in range(2): letters(x,2.09+.26*j,.12,str((i+j)%9),.18,claret,.14)
    for x in [-2.45,-1.7,-.9,.75,1.6,2.35]:
        for j in range(3):
            face([(x-.121,1.82+j*.074),(x+.121,1.82+j*.074),(x+.077,1.757+j*.074),(x-.077,1.757+j*.074)],.245,ivory,.28)
    box(0,.51,.323,7.14,1,.433,'692c28')
    for i in range(26): box((i-12.5)*.268,.52,.55,.232,.9,.048,wood,.193)
    box(0,.95,.54,7.13,.045,.064,sun,1.75)
    box(0,1.04,.391,7.13,.15,.596,'ed9655',.13,.032)
    pole((-3.47,.27,.655),(3.47,.27,.655),.033,brass)
    for i,x in enumerate([-2.65,-1.59,-.53,.53,1.59,2.65]):
        b.lathe([(.204,0),(.2,.046),(.057,.092),(.048,.61),(.186,.649)],M,steel,8,(x,0,.877),emit=.22)
        pole((x,.583,.877),(x,.622,.877),.079,brass,P,.65,8)
        b.lathe([(.173,.645),(.203,.68),(.182,.765)],'leather',red,10,(x,0,.877),emit=.1)
        if i in (0,2,3,5):
            b.lathe([(.074,0),(.08,.034),(.157,.139),(.16,.165)],P,ivory,9,(x,1.115,.482),emit=.22)
            with b.detail():
                for j in [0,.04]: pole((x+j,1.265,.48),(x+.17+j,1.487,.45),.009,ink,n=4)
            for j in range(1+i%3):
                t=.31+.14*cos(i*5+j*2)
                stroke([(x-.06+.064*j+.037*sin(k*.89+j+i),1.303+t*k/10) for k in range(11)],.55,.023,'ffe8bc',.7)
    for s in sides:
        for x in [1.02,1.18]:
            pole((s*x,1.115,.48),(s*x,1.325,.48),.057,claret if x>1.1 else red,n=6,r2=.04)
        x=s*3.05
        pole((x,2.05,.78),(x,3.2,.78),.036,ink,n=5)
        b.lathe([(.14,0),(.24,.12),(.26,.56),(.14,.71)],P,'ff5328',12,(x,2.11,.78),emit=1.1)
        for y in [2.1,2.825]: pole((x,y-.04,.78),(x,y+.04,.78),.155,ink,n=10)
        letters(x,2.46,1.048,'2',.3,ink,0)
    pole((-2.78,3.146,.861),(2.78,3.146,.861),.044,brass,n=8)
    for i in range(6):
        x=(i-2.5)*.903
        with b.at((x,3.14,.88),(-7,0,(i%3-1)*2)):
            box(0,-.34,0,.867,.75,.04,claret,.11,0,F)
            panel(0,-.64,.024,.864,.036,peach,.5)
            with b.detail():
                for s in sides: panel(s*.381,-.318,.024,.019,.569,'a53334',.21)
            letters(0,-.32,.026,'543165'[i],.34,ivory,.43)
    with b.far():
        far(claret,ink,sun,'e48444')
        panel(0,2.8,.9,5.36,.75,claret)
        box(0,.53,.816,7.14,1.06,.13,wood)
        panel(0,1,.89,7.12,.11,sun,1)
        for x in [-3,3]: dot(x,2.46,.94,.24,peach,1,.4)
        dot(-2.17,4.46,1,1,ink)
        ring(-2.17,4.46,1.012,.948,.071,peach,1.75,16)
        face([(-2.863,4.46),(-1.478,4.46),(-1.894,3.962),(-2.454,3.962)],1.023,red,1.34)
        for i in range(3): panel(-2.517+i*.206,4.823,1.037,.076,.426,ivory,1.54)
        for i in range(6):
            panel((i-2.5)*.903,2.799,.913,.21,.34,ivory,.44)
            panel((i-2.5)*1.06,.364,.966,.071,.682,steel)
        panel(0,1.706,.85,6.84,.081,'672939')
        letters(.88,4.36,.96,'03261',.74,ivory)
        for i in range(6): panel((i-2.5)*1.06,.705,.966,.41,.135,red,.12)
    save('ramen')

def arc(x,y,z,r,a,d,w,c,e=1,n=15):
    stroke([(x+r*cos(t),y+r*sin(t)) for t in np.linspace(radians(a),radians(d),n)],z,w,c,e)

def fr_records():
    teal='117087'
    coral='ff604e'
    shell('243453',teal,aqua,'682d53','ff9263',1)
    visor(3.38,teal,aqua,7.58,1.18)
    # Spectrogram and offset vinyl
    for j in range(42):
        x=-3.4+.166*j
        panel(x,4.32,.758,.11,.958+.73*abs(sin(j*.54)*cos(j*.16)),teal,.26)
    plate(-1.14,4.32,.922,4.6,1.25,.19,.32,ink)
    letters(-1.15,4.35,.937,'71843',.715,aqua,1.8,.124,.052)
    panel(-1.16,3.84,.94,3.83,.045,coral,1.6)
    with b.at((2.05,4.21,0)):
        pole((0,0,.735),(0,0,1.4),1.305,ink,n=44)
        ring(0,0,1.408,1.287,.065,coral,1.8,40)
        dot(0,0,1.415,1.17,coal,n=40)
        for i in range(5):
            for a in [24,204]: arc(0,0,1.425,.58+.118*i,a-i*5,a+65-i*4,.041,'698baf',.42,9)
        dot(0,0,1.43,.47,sun,.82,n=24)
        dot(0,0,1.432,.335,coral,.74)
        dot(0,0,1.44,.083,ink)
        stroke([(.98,.73),(.65,.04),(.38,-.27)],1.45,.077,ivory,1)
        stroke([(.52,-.16),(.31,-.36)],1.455,.155,aqua,1.7)
        for s in sides: arc(0,0,1.46,1.34,91*s,91*s+46,.05,aqua,1.9)
    sill(-.93,5.3,.52,teal,silver)
    palette=[coral,'5e3894',sun,'218fac','ffb9ca',ink,'fff0a3','146864']
    for row in range(5):
        y=.84+row*.465
        box(-.94,y-.228,.284,5.25,.057,.363,ink)
        for j in range(11):
            x=-3.27+j*.462
            i=int(b.r.integers(8))
            c,d,f=[palette[(i+k)%8] for k in (0,3,6)]
            box(x,y,.243,.431,.425,.164,c,.41)
            with b.at((x,y,.33)):
                style=(j+3*row+i)%5
                if style==0:
                    dot(-.03,.01,.002,.158,d,.53,n=10)
                    dot(.015,.05,.004,.098,c,.46,n=8)
                if style==1:
                    for k in range(4): stroke([(-.19+.06*k,-.17),(-.02+.06*k,.17)],.002,.039,d if k%2 else f,.55)
                if style==2:
                    dot(.07,.045,.002,.106,f,.53,n=9)
                    face([(-.21,-.18),(-.09,.086),(.18,-.18)],.005,d,.37)
                if style==3:
                    for k in range(3): panel(.105*(k-1),.02,.002,.09,.25-.055*k,d if k!=1 else f,.4)
                if style==4: ray(0,0,.002,.196,d,.5)
                with b.detail(): panel(-.094,.175,.01,.175,.025,f,.6)
    for x in [-2.16,.17]: box(x,1.82,.58,.057,2.53,.15,ink)
    for j in range(4):
        x=-2.88+j*1.29
        box(x,.76,.677,1.22,.35,.547,'80444a',.15,.03)
        for k in range(2):
            panel(x,.664+k*.036,.958,1.083,.016,coral,.74)
        for i in range(3):
            for k in range(4):
                panel(x+(i-1)*.373,.971-k*.04,.58+k*.087,.333,.32,palette[(i+2*k+j)%8],.29)
            dot(x+(i-1)*.373,.952,.854,.11,ink,.19,n=10)
        panel(x,.788,.957,.49,.087,ivory,.67)
        with b.detail(): letters(x,.786,.965,str(j)+'31',.056,ink,.17)
        for k in range(11):
            v=.054+.157*abs(cos(k*.712+j))
            panel(x+(k-5)*.088,.207+.5*v,.919,.057,v,coral if k>7 else aqua,.91)
    with b.far():
        far('243453',teal,aqua,'9e5659',1,canopy=1.18)
        panel(-.94,.5,.855,5.3,1,teal)
        for j in range(10):
            for i in range(4): panel(-3.23+j*.51,1.255+i*.495,.87,.45,.418,palette[(i*3+j)%8],.4)
        dot(2.05,4.21,1.39,1.31,ink,n=24)
        ring(2.05,4.21,1.4,1.29,.095,coral,1.65)
        dot(2.05,4.21,1.41,.48,sun,.85)
        stroke([(3.03,4.94),(2.7,4.25),(2.43,3.94)],1.42,.1,ivory,1)
        for i in range(4): panel(-2.88+i*1.29,.83,.933,1.19,.412,'80444a')
        letters(-1.15,4.35,.9,'71843',.715,aqua)
    save('records')

def fr_arcade():
    plum='402367'
    grape='712d99'
    shell(plum,grape,pink,'23113c','cf368e',-1)
    visor(3.38,ink,pink,7.7,1.36)
    for s in sides:
        for k,c in enumerate([aqua,violet,pink]):
            stroke([(s*3.51,4.96-k*.18),(s*2.78,4.12-k*.18),(s*.16,4.12-k*.18)],.766,.097,c,1.35)
    plate(1.18,4.42,.94,4.35,1.17,.21,.26,ink)
    rim(1.18,4.42,.948,4.28,1.09,.24,.05,violet,1.5)
    letters(1.14,4.43,.961,'2540',.749,pink,1.72,.17,.069)
    letters(1.18,4.46,.967,'2540',.749,'ffe99e',1.72,.1,.069)
    badge(-2,4.31,1.17,1.064,grape,aqua)
    # Three dimensional ball stick and switch deck
    with b.at((-2,4.28,1.19)):
        plate(0,-.49,.26,1.67,.44,.29,.14,grape,.2)
        rim(0,-.49,.265,1.65,.42,.138,.061,pink,1.8)
        for x in [.23,.51]: box(x,-.21,.116,.217,.139,.2,sun,1.1,.029)
        pole((-.11,-.27,.1),(-.397,.559,.1),.091,ivory,e=.91)
        b.lathe([(.116,-.379),(.293,-.28),(.4,0),(.32,.245),(.125,.383)],P,pink,14,(-.4,.6,.147),emit=.83)
        dot(-.53,.75,.493,.09,ivory,1.8)
        for x,y in [(.47,.33),(.16,.72),(-.78,-.03)]: ray(x,y,.01,.14,aqua)
    for i in range(5):
        x=-1.17+1.042*i
        c=[pink,aqua,sun,violet,mint][i]
        d=[grape,'19689b','b8413c',grape,'1d6079'][i]
        with b.at((x,.09,.14)):
            box(0,.45,.345,.945,.9,.65,d,.25,.055)
            panel(0,.085,.681,.72,.04,c,.96)
            panel(0,.43,.675,.698,.703,ink)
            if i%2:
                for s in sides:
                    stroke([(.196*s,.26),(.31*s,.367),(.31*s,.693)],.686,.027,c,1.13)
            with b.detail():
                for j in range(3):
                    panel(.216,.511+j*.04,.68,.137-.03*j,.019,c,.86)
            plate(0,.55,.719,.343,.3,.05,.038,steel)
            for s in sides: panel(.083*s,.573,.725,.047,.12,c,1)
            for j in range(3): panel(0,.19+j*.062,.68,.36,.027,steel)
            box(0,1.48,.2,.973,1.33,.4,ink,0,.044)
            for s in sides:
                box(s*.446,1.46,.393,.08,1.15,.09,d,.27)
                panel(s*.446,1.475,.445,.035,1.06,c,1.9)
            with b.at((0,1.439,.46),(-10,0,0)):
                gradient(0,0,.029,.795,.686,'372789',c,.91)
                if i%2:
                    for j in range(6):
                        u=(j-2.5)*.108
                        a=.165+.133*sin(i+j*2)
                        panel(u,a*.5-.114,.04,.098,a,'282448',.48)
                        panel(u,a-.114,.042,.098,.027,ivory,1.23)
                    ray(.07,.19,.043,.093,'fffa93',1.21)
                else:
                    dot(.105-.055*i,.09,.038,.185,'fff69f',1.1,n=12)
                for j in range(5):
                    panel(0,-.318+j*.049,.048,.79,.014,pink,1.3)
                    stroke([(j*.175-.35,-.334),((j-2)*.036,-.119)],.047,.011,aqua,1.6)
                face([(-.394,-.129),(-.394,.057),(-.271,.01),(-.15,.135),(.014,-.129)],.05,ink,.02,concave=True)
                face([(.046,-.129),(.297,.04),(.394,.007),(.394,-.129)],.05,ink)
            box(0,1.979,.401,.987,.357,.52,d,.13,.045)
            panel(0,1.978,.667,.86,.25,c,1.09)
            letters(0,1.979,.673,str(i)+'6'+str(7-i),.174,ink,0)
            box(0,.941,.576,1,.165,.547,ink,0,.03)
            panel(0,.927,.855,.878,.052,c,1.54)
            pole((-.23,1,.71),(-.23,1.18,.71),.024,silver,n=5)
            b.rock((-.23,1.18,.71),(.075,)*3,P,red,1,0,2,0,emit=.5)
            for j in range(3): pole((.04+.113*j,1.015,.711),(.04+.113*j,1.068,.711),.043,[pink,sun,aqua][j],P,1,6)
            for j in range(i%3+2): panel(0,2.33+j*.172,.016,.37,.1,c,1.3)
    with b.far():
        far(plum,ink,pink,'93297e',-1)
        dot(-2,4.31,1.19,1.14,ink)
        ring(-2,4.31,1.2,1.13,.09,aqua,1.67)
        dot(-2.4,4.88,1.26,.39,pink,1.35)
        stroke([(-2.4,4.88),(-2.14,4)],1.24,.14,ivory,1)
        panel(-2,3.79,1.25,1.6,.41,pink,1)
        letters(1.18,4.46,.96,'2540',.749,sun)
        for i,c in enumerate([pink,aqua,sun,violet,mint]):
            x=-1.17+i*1.042
            panel(x,1.19,.85,.978,2.22,ink)
            panel(x,1.53,.86,.76,.68,c,.93)
            panel(x,2.08,.86,.88,.24,c,.92)
            panel(x,1,.86,.9,.06,c,1.5)
            dot(x,1.67,.87,.161,ivory,1.01,n=8)
            for j in range(i%3+2): panel(x,2.42+j*.172,.852,.37,.107,c,1.3)
    save('arcade')


def build(names):
    global b
    for name in names:
        b=B(732)
        globals()['fr_'+name]()

def leaf(x,y,z,w,h,dx,dz,c,e=.18):
    # folded lance with separate lit planes
    u=x+dx*.58
    v=y+h*.58
    b.poly([(x,y,z),(u+w,v-.4*w*dx/h,z+dz*.52),(x+dx,y+h,z+dz),
            (u-w,v+.4*w*dx/h,z+dz*.52),(u,v,z+dz*.52+.063)],
           [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],P,c,emit=e,orient=False)

greens=['307962','49ae65','95d755','0b584e','abd954']
def plant(x,y,z,h,n,spread,depth):
    for i in range(n):
        a=i*2.4
        t=(i+1)/n
        leaf(x,y,z,h*(.044+.05*t),h*(1-.59*t),cos(a)*spread*t,sin(a)*depth*t,greens[i%5])

def blossom(x,y,z,r,c,e=.42,petals=7):
    pts=[(x+cos(t)*q,y+sin(t)*q) for i in range(petals*2)
         for t,q in [(i*pi/petals,r*(.61 if i%2 else 1))]]
    face(pts,z,c,e,concave=True)
    dot(x,y,z+.006,r*.395,sun,.75,n=6)

def fr_flowers():
    pine='12544f'
    jade='32a98a'
    petal='ff80b5'
    shell(pine,jade,mint,'f0aa63','ffdfa6',1)
    # Alternating canvas and a row of scallops
    for i in range(13):
        x=(i-6)*.571
        c=jade if i%2==0 else 'ffedb9'
        with b.at((x,3.51,1.143),(27,0,0)):
            box(0,0,0,.57,.105,1.053,c,.16,0,F)
        plate(x,3.144,1.638,.57,.337,.104,.159,c,.19,2,F)
    box(0,3.693,.839,7.55,.115,.32,ink)
    plate(0,4.44,.92,6.78,1.367,.2,.59,jade,.06,4)
    face(rr(0,4.44,6.6,1.211,.54,4),.931,pine)
    letters(-.86,4.47,.96,'1068',.685,mint,1.41,.106)
    for i in range(6):
        t=i*pi/3
        dot(1.874+.438*cos(t),4.536+.438*sin(t),1.037,.397,petal,1.16,.22,12,i*60)
    dot(1.874,4.536,1.048,.249,sun,1.13)
    for x,y in [(-2.91,4.7),(-2.63,4.14),(2.799,4.965),(2.941,4.24)]: ray(x,y,1.04,.134,ivory,1.32)
    box(-.93,.28,.296,5.24,.56,.394,pine)
    box(-.93,.571,.335,5.24,.115,.488,jade,.13,.023)
    for i in range(6): panel(-3.141+i*.871,.271,.496,.06,.48,jade)
    for x in [-3.36,-1.71,-.086,1.37]: panel(x,1.875,.102,.026,2.53,'d98757',.28)
    for x in [-2.47,-.86,.68]:
        box(x,1.84,.143,.068,2.5,.091,pine)
        pole((x,2.135,.443),(x,3.18,.443),.017,ink,n=4)
        pole((x,2.015,.454),(x,2.317,.454),.111,peach,n=8,r2=.218)
        for j in range(7):
            f=(j-3)*.084
            for k in range(2+(j+int(4*x))%4):
                dot(x+f+.033*sin(k*3),2.41-.12*k,.711,.071,greens[(k+j)%5],.25,.113,6,20*(-1)**k)
        plant(x,2.28,.535,.577,10,.49,.16)
    for i in range(10):
        x=-3.144+(i%5)*1.003+.176*(i//5)
        y,z=(0,.837) if i<5 else (.628,.35)
        c=[pink,'ff7844','fffadb','ce6aea',sun][(i*3+i//5)%5]
        b.lathe([(.149,0),(.23,.456),(.244,.51)],M,[jade,'e59354',ivory][i%3],8,(x,y,z),emit=.24)
        pole((x,y+.44,z),(x,y+.5,z),.249,brass,e=.56,n=8)
        plant(x,y+.43,z,.727 if i<5 else .996,13,.51,.176)
        for j in range(7):
            dx=(j-3)*.119
            v=y+.927+.119*sin(4*j+i)-abs(dx)*.373+(.215 if i>=5 else 0)
            stroke([(x+.21*dx,y+.5),(x+dx,v)],z+.125,.025,'408358',.23)
            blossom(x+dx,v,z+.14+.013*j,.13 if j%2 else .101,c,petals=6)
    with b.far():
        far(pine,jade,mint,'e4b171',1,canopy=1.628)
        panel(0,3.298,1.638,7.428,.481,jade,.16)
        for x in [-2.47,-.86,.68]:
            panel(x,2.73,.824,.068,.86,pine)
            dot(x,2.234,.851,.308,'4b9d4f',.21,.397,n=8)
        for i in range(6): panel((i-2.5)*1.142,3.296,1.644,.57,.48,ivory,.16)
        panel(-.96,.57,.84,5.24,1.11,'278154',.23)
        for i in range(5):
            x=i-3.11
            panel(x,.236,.88,.444,.466,jade)
            for j in range(2): dot(x+j*.22,.8+j*.6,.89,.28,[petal,ivory,sun][(i+j)%3],.52,n=6)
        letters(-.86,4.47,.96,'1068',.685,mint)
        blossom(1.874,4.536,1,.847,petal,1)
    save('flowers')

def coat(x,y,style,c,lining):
    # Raised collar, crossed lapels, asymmetric sleeves on a poseable form
    with b.at((x,y,.514),(0,(1-style)*-24,0)):
        pole((0,0,0),(0,.09,0),.338,brass,n=12,r2=.296)
        for s in sides:
            b.loft([((.148*s,.084,.021*s),.069,.106),((.145*s,.18,.021*s),.054,.057),
                    ((.13*s,.53,0),.077,.074),((.087*s,.961,0),.102,.09)],M,'d8bf9e',7,emit=.23)
        pole((0,1.52,0),(0,1.79,0),.078,brass)
        b.loft([((0,1.704,.03),.071,.079),((0,1.84,.017),.121,.143),
                ((0,1.976,0),.11,.108),((0,2.021,0),.068,.072)],P,ivory,9,emit=.31)
        low=[.56,.31,.759][style]
        hem=[.377,.506,.275][style]
        b.loft([((0,low,0),hem,.224),((0,low+.06,0),hem*.97,.22),((0,1.047,0),.164,.127),
                ((0,1.367,0),.237,.173),((0,1.514,0),.281,.136),((0,1.61,0),.106,.093)],
               F,c,12,emit=.226,tints=[lining,lining,c,c,c,c])
        b.lathe([(.153,1.55),(.18,1.695)],F,lining,10,emit=.3)
        for s in sides:
            q=[.14 if s==-1 else .363,.311,.398 if s==-1 else .128][style]
            b.loft([((.217*s,1.495,0),.119,.115),((.377*s,1.237,.047),.087,.083),
                    ((q*s,1.016,.168),.075,.079),((q*s,.944,.185),.085,.083)],F,c,8,emit=.18,tints=[c,c,lining,lining])
            pole((q*s,.95,.19),((q-.03)*s,.826,.208),.055,ivory,n=7,r2=.035)
            b.poly([(s*.199,1.563,.12),(s*.084,1.66,.147),(-s*.041,1.195,.182),
                    (s*.16,1.415,.171)],[(0,1,2,3) if s>0 else (3,2,1,0)],F,lining,emit=.37,orient=False)
        b.loft([((0,1.02,0),.184,.151),((0,1.105,0),.182,.147)],'leather',ink,10)
        box(.023,1.062,.157,.103,.074,.029,sun,.37)
        for j in range(4): dot(-.07,1.15+.067*j,.185,.018,brass,.58,n=6)
        if style==2:
            with b.at((0,1.989,0),(0,0,-14)):
                pole((0,0,0),(0,.024,0),.263,c,n=12)
                pole((0,0,0),(0,.122,0),.147,c,n=12,r2=.116)

def fr_tailor():
    wine='572342'
    silk='ffa77d'
    shell(wine,brass,silk,'51203d','e79379',-1)
    visor(3.39,brass,silk,7.5,1.32)
    # Pin stripes and a looping thread through a needle
    for i in range(35): panel((i-17)*.201,4.351,.76,.032,1.68,'ab6059',.15)
    plate(0,4.347,.99,6.534,1.487,.263,.41,ink)
    rim(0,4.347,1,6.394,1.34,.342,.036,brass,.95,4)
    letters(.825,4.371,1.024,'38246',.693,'ffd391',1.11,.077,.077)
    with b.at((-2.016,4.358,1.022)):
        with b.at(r=(0,0,-34)):
            face([(-.055,.227),(0,-.902),(.055,.227)],.015,ivory,1.4)
            strip(oval(0,.332,.123,.256),oval(0,.332,.065,.187),.02,ivory,1.4)
        stroke([(t,.25*sin(t*5)+.056) for t in np.linspace(-.766,.769,32)],.029,.051,pink,1.54)
        ray(-.55,.321,.033,.15,sun)
    sill(.925,5.28,.433,wine,brass)
    for i,c in enumerate(['ec2d49','14aab9','ffab26']):
        x=-.819+1.736*i
        plate(x,1.745,.135,1.632,2.666,.05,.68,'762945',.26,4)
        rim(x,1.745,.143,1.572,2.62,.62,.043,silk,1.27,4)
        dot(x,2.15,.151,.631,'ed9878',.53,h=.824,n=24)
        pole((x,2.92,.507),(x,3.177,.507),.107,brass,n=10,r2=.078)
        pole((x,2.89,.507),(x,2.924,.507),.094,ivory,P,1.16,n=9)
        coat(x,.479,i,c,[ink,'223356',wine][i])
        plate(x,.267,.929,.68,.177,.023,.035,brass,.44)
        letters(x,.269,.94,'37'+str(i),.105,wine,.1)
        # A prismatic sheen at one edge of each display window
        stroke([(x+.362,2.712),(x+.565,2.924)],.811,.036,'ffdda9',.65)
        stroke([(x+.41,2.638),(x+.621,2.861)],.812,.018,'ffdda9',.6)
    for x in [.047,1.784]: box(x,1.814,.825,.054,2.72,.08,brass,.23)
    with b.far():
        far(wine,brass,silk,'c27b6b',-1,canopy=1.32)
        panel(.92,.218,.83,5.27,.435,wine)
        for i,c in enumerate([red,'15afba',sun]):
            x=-.819+1.736*i
            face(rr(x,1.773,1.61,2.639,.627),.833,'903e47',.44)
            rim(x,1.773,.844,1.601,2.61,.611,.071,silk,1.27,1)
            dot(x,2.33,.86,.145,ivory,.43)
            for s in sides:
                panel(x+s*.133,.808,.867,.14,.754,brass,.38)
                stroke([(x+s*.187,1.956),(x+s*.353,1.533)],.87,.17,c,.3)
            face([(x-.361,.99),(x+.361,.99),(x+.261,2.034),(x-.261,2.034)],.863,c,.41)
        letters(.825,4.371,1.024,'38246',.693,'ffd391',1.11,.077,.077)
        ray(-2,4.36,1,.59,silk)
    save('tailor')


def loaf(x,y,z,a,h,d,c):
    b.loft([((x,y,z),a*.77,d*.87),((x,y+.37*h,z),a,d),
            ((x,y+.855*h,z),a*.83,d*.83),((x,y+h,z),a*.42,d*.56)],
           'leather',c,8,emit=.26,tints=['b86430',c,c,'ffdc86'])
    with b.detail():
        for j in [-1,0,1]:
            dot(x+j*a*.424,y+h*.727,z+d*(.94-.062*abs(j)),.047*a/.26,'ffe49a',.42,.201*h,6,-28)

def fr_bakery():
    cream='ffe2a1'
    bun='ed9237'
    cacao='823735'
    shell(cacao,bun,sun,'b65735','ffb64b',-1)
    visor(3.327,cacao,sun,7.6,1.22)
    for j in range(8):
        x=(j-3.5)*.881
        plate(x,4.362,.806,.85,1.683,.08,.09,'bc6032',.08)
    plate(0,4.342,1.034,4.951,1.412,.262,.682,cream,.63,5)
    rim(0,4.342,1.043,4.785,1.268,.629,.041,cacao,.2,6)
    letters(0,4.35,1.058,'7286',.817,cacao,.22,.14)
    # Twin ears of grain
    for s in sides:
        with b.at((s*2.853,4.26,.832),(0,0,s*-25)):
            stroke([(0,-.74),(0,.56)],.005,.051,cream,1.55)
            for i in range(4):
                for side in sides: dot(side*.148,i*.262-.282,.01,.218,sun,1.63,.085,10,44*side)
            dot(0,.805,.01,.102,cream,1.44,.225,10)
        x=.926+1.695*s
        pole((x,2.72,.72),(x,3.2,.72),.024,ink,n=5)
        b.lathe([(.302,0),(.216,.125),(.105,.201),(.067,.257)],M,cacao,10,(x,2.59,.72))
        pole((x,2.539,.72),(x,2.59,.72),.187,cream,P,1.39,n=9)
    sill(.917,5.226,.593,cacao,cream)
    for i in range(3):
        x=-.786+1.699*i
        plate(x,1.79,.18,1.575,2.491,.113,.7,'6e3131',.15,4)
        rim(x,1.79,.188,1.526,2.427,.664,.057,sun,1.31,4)
        for j in range(2):
            y=1.437+.481*j
            box(x,y,.364,1.504,.079,.446,'ed9e53',.2)
            panel(x,y-.043,.555,1.39,.038,sun,1.07)
            for k in range(3):
                loaf(x+.46*(k-1),y+.04,.396,.207,.239 if j!=i else .32,.151,[bun,'c47634','ffb947'][(i+k+j)%3])
        box(x,.724,.562,1.56,.132,.713,'ad623a',.12,.025)
        if i==1:
            for k in range(5):
                with b.at((x+.198*(k-2),.752,.536),(0,0,(2-k)*8)):
                    pole((0,0,0),(0,.73+.052*(k%2),0),.102,bun,P,.29,7,.083)
                    for j in range(3): dot(0,.607-.132*j,.093,.075,cream,.48,.024,7,39)
            b.loft([((x,.788,.559),.521,.23),((x,1.147,.559),.68,.31)],'planks','ffae5c',10,False,emit=.22)
            box(x,1.12,.87,1.266,.05,.049,cacao)
            for k in range(7): panel(x+(k-3)*.146,.951,.864,.043,.228,bun,.53)
        elif i==0:
            for j in [-1,1]: loaf(x+.352*j,.79,.607,.326,.331,.226,'fcad42')
        else:
            for j in range(4):
                u=x+(j-1.5)*.355
                pole((u,.79,.68),(u,.965,.68),.104,cacao,n=8,r2=.141)
                b.lathe([(.144,0),(.115,.089),(.023,.195)],P,pink if j%2 else ivory,7,(u,.96,.68),emit=.41)
                b.rock((u,1.153,.68),(.046,)*3,P,red,1,0,2,0,emit=.24)
        panel(x,.713,.925,.509,.105,cream,.53)
        letters(x,.715,.932,str(i)+'16',.077,cacao,.15)
    for x in [-.007,1.757]: box(x,1.885,.901,.063,2.566,.078,brass,.22)
    with b.far():
        far(cacao,bun,sun,'ce7736',-1,canopy=1.22)
        face(rr(0,4.342,4.951,1.41,.68),1.034,cream,.63)
        for s in sides: dot(s*2.854,4.426,1.048,.241,sun,1.34,.745,7,-25*s)
        for i in range(3): face(rr(-.786+1.699*i,1.79,1.575,2.491,.7),.833,cacao,.23)
        letters(0,4.35,1.058,'7286',.817,cacao,.22,.14)
        panel(.92,.373,.88,5.22,.746,cacao)
        for j in range(3):
            panel(.92,.774+.586*j,.89,5.17,.064,cream,.81)
            for k in range(9): dot(-1.28+k*.545,.964+.586*j,.899,.226,bun,.42,.143,n=6)
    save('bakery')

def fr_robots():
    blue='1b5591'
    orange='ff6533'
    shell(blue,silver,aqua,'162f50','677fb1',1)
    visor(3.38,ivory,aqua,7.57,1.29)
    # Stepped enamel housing and mascot
    plate(-1.12,4.282,1.02,4.655,1.31,.29,.22,ivory,.37)
    letters(-1.138,4.315,1.043,'6035',.81,blue,.14,.159)
    for i in range(11): panel(-2.846+i*.334,3.779,1.049,.21,.055,orange,.83)
    with b.at((2.05,4.287,1.108),(0,0,-9)):
        for s in sides: plate(.927*s,0,.071,.421,.746,.353,.139,orange,.48)
        pole((0,.49,0),(0,1.035,0),.057,silver)
        b.rock((0,1.055,0),(.193,)*3,P,orange,2,0,2,0,emit=1.21)
        plate(0,0,.201,1.892,1.45,.57,.418,ivory,.47,4)
        plate(0,-.048,.226,1.602,1.015,.047,.38,ink,0,4)
        for s in sides:
            dot(s*.385,.013,.231,.132,aqua,1.97,.259)
            for j in range(2): panel(.52*s+j*.116,-.268,.234,.074,.058,peach,1)
    sill(-.925,5.257,.482,blue,silver)
    for i in range(16): panel(-3.36+i*.325,1.842,.098,.032,2.553,'314565')
    for side in sides:
        x=-.954+side*2.116
        box(x,1.698,.203,.88,2.274,.218,ink,0,.054)
        panel(x,.605,.39,.724,.028,aqua,1.03)
        for j in range(5):
            y=.833+.424*j
            plate(x,y,.385,.755,.352,.095,.046,steel,.19)
            panel(x-.13,y,.39,.331,.057,coal)
            for i in range(2): dot(x+.174+i*.093,y,.397,.031,[orange,mint][(j+i)%2],1.24,n=6)
        box(x,2.906,.275,.656,.037,.285,aqua,1.31)
    with b.at((-.952,.538,.493)):
        # Bench clamp, exposed waist, suspended head and one unfinished arm
        pole((0,0,0),(0,.15,0),.431,steel,n=12,r2=.35)
        pole((0,.14,0),(0,.529,0),.203,coal,n=12)
        for j in range(4): pole((0,.185+j*.077,0),(0,.221+j*.077,0),.227,silver,n=10)
        for s in sides:
            b.loft([((.128*s,.138,.12),.036,.036),((.39*s,.175,.114),.036,.036),
                    ((.45*s,.513,.1),.036,.036)],P,orange,6)
        b.loft([((0,.492,0),.344,.21),((0,.967,0),.632,.337),((0,1.16,0),.59,.299),
                ((0,1.24,0),.341,.243)],P,'f1f5e8',12,False,sq=.56)
        plate(0,.947,.374,.747,.428,.12,.116,blue)
        ring(0,.952,.384,.155,.037,aqua,1.9,16)
        dot(0,.952,.391,.073,aqua,1.64)
        for s in sides:
            x=s*.728
            pole((s*.47,1,0),(s*.96,1,0),.217,ink,n=10)
            plate(x,1.103,.24,.336,.426,.499,.122,orange,.22)
            pole((x,.958,0),(s*.936,.541,.057),.121,steel,n=8)
            pole((s*.936,.54,-.118),(s*.936,.54,.24),.163,ink,n=10)
            dot(s*.936,.54,.245,.089,sun,1.16)
        pole((.94,.54,.047),(1.269,1.049,.048),.088,silver,n=8)
        for s in sides:
            stroke([(1.248,1.027),(1.262+s*.17,1.209),(1.26+s*.104,1.39)],.134,.091,orange,.5)
            pole((1.248,1.027,.087),(1.262+s*.17,1.209,.087),.054,orange,P,.4,6)
            pole((1.262+s*.17,1.209,.087),(1.26+s*.104,1.39,.087),.051,orange,P,.36,6)
        pole((-.956,.541,.04),(-1.222,.174,.177),.178,blue,n=9,r2=.119)
        pole((0,1.206,0),(0,1.55,0),.201,ink,n=10)
        with b.at((0,1.798,0),(0,0,6)):
            for s in sides:
                pole((s*.44,0,0),(s*.671,0,0),.19,orange,n=10)
            plate(0,0,.277,1.121,.815,.568,.235,'f1f5e8',0,4)
            plate(0,.023,.327,.979,.547,.078,.221,coal,0,4)
            for s in sides: dot(s*.227,.048,.335,.073,aqua,2.1,.153)
            pole((-.294,.376,0),(-.368,.609,0),.023,ink,n=5)
            b.rock((-.368,.609,0),(.086,)*3,P,red,1,0,2,0,emit=1.6)
    # Orange impact driver, short hex bits, and the fine wire on the unfinished wrist
    plate(.39,.644,.679,.485,.129,.239,.046,ink)
    for j in range(4):
        pole((.241+j*.095,.703,.564),(.241+j*.095,.824+.043*(j%2),.564),.025,silver,n=6)
    with b.at((-2.303,.541,.68),(0,0,0)):
        box(0,.065,0,.305,.126,.193,orange,0,.025)
        box(0,.212,0,.124,.209,.134,ink)
        box(0,.385,0,.346,.186,.176,orange,.24,.026)
        pole((.17,.385,0),(.306,.385,0),.083,steel,n=7,r2=.045)
        pole((.301,.385,0),(.432,.385,0),.026,silver,n=6)
    for j,c in enumerate([orange,aqua]):
        b.loft([((x,y,.645+j*.042),.018,.018) for x,y in [(-1.362,1.24),(-1.607,.793),(-1.69,.77),(-1.93,1.073)]],P,c,5,emit=.52)
    for s in sides:
        x=-.944+s*1.519
        box(x,2.372,.14,.31,1.457,.086,steel)
        panel(x,2.45,.19,.139,1.071,aqua,1.18)
        with b.detail():
            for j in range(8): panel(x,2.015+j*.122,.2,.148,.021,ink)
    with b.far():
        far(blue,silver,aqua,'52608a',1,canopy=1.29)
        panel(-1.12,4.282,1,4.655,1.31,ivory,.37)
        letters(-1.138,4.315,1.043,'6035',.81,blue,.14,.159)
        panel(-.925,.25,.84,5.257,.5,blue)
        for x,y,r in [(2.05,4.287,1),(-.952,2.336,.59)]:
            with b.at((x,y,1.064),k=r):
                face(rr(0,0,1.88,1.45,.41),0,ivory,.47)
                face(rr(0,0,1.6,1,.38),.02,ink)
                for s in sides: dot(s*.385,.013,.03,.132,aqua,1.97,.259,n=8)
        panel(-.952,1.36,.952,1.146,.76,ivory)
        for s in sides:
            panel(-.954+s*2.116,1.698,.832,.897,2.28,ink)
            panel(-.944+s*1.334,2.45,.84,.144,1.076,aqua,1.18)
            panel(-.952+s*.736,1.604,.929,.374,.43,orange,.42)
            stroke([(-.952+s*.736,1.5),(-.952+s*.947,1.077)],.913,.244,steel,.31)
            for j in range(5): panel(-.954+s*2.116,.833+j*.424,.85,.731,.284,steel)
        ring(-.952,1.49,.955,.155,.043,aqua,1.9,9)
    save('robots')

def fr_lobby():
    green='113e48'
    sand='ecc58a'
    glow='ffda85'
    b.colbox((0,2.69,.477),(8,5.38,.954))
    box(0,2.69,.055,8,5.38,.11,green)
    gradient(0,2.66,.116,7.66,5.26,'326681','102641',.44)
    box(0,.057,.517,7.55,.114,.87,ink,0,.02,M)
    box(0,5.245,.515,8,.357,1.007,green,0,.055,M)
    box(0,5.052,.51,7.44,.061,.98,brass,.19)
    panel(0,5.304,1.027,7.827,.059,sand,.64)
    # Fluted stone columns frame a tall glazed atrium. Warm elevator bank beyond
    for s in sides:
        x=3.648*s
        box(x,2.586,.492,.7,5.166,.804,'ced6cb',0,.049,'marble')
        for j in range(5):
            box(x+.113*(j-2),2.683,.919,.047,4.54,.075,brass,.15,0,M)
        for y,h in [(.226,.452),(4.872,.414)]:
            box(x,y,.59,.704,h,.849,green,0,.053,M)
            box(x,y,.997,.681,.066,.056,glow,.9)
        box(s*3.236,2.62,.521,.136,4.973,.69,brass,.24)
        panel(s*3.236,2.598,.874,.056,4.821,glow,1.4)
        for j in range(6):
            u=s*(1.456+.311*j)
            gradient(u,2.57,.133,.217,4.859,'883e31','ffd476',.58)
        for j in range(3):
            x=s*(1.664+.574*j)
            box(x,2.561,.203,.127,4.98,.135,'573743',.26)
        gradient(s*.674,1.51,.16,1.311,2.827,'142538','b07657',.48)
        panel(s*.702,1.431,.164,.043,2.71,brass,.47)
        for j in range(3):
            x=s*(1.27+j*.639)
            box(x,2.564,.717,.068,4.94,.139,green,0,0,M)
            panel(x,2.589,.802,.025,4.861,sand,.36)
        for j in range(4):
            x=s*(.981+.312*j)
            y=3.539+j*.205
            pole((x,y,.405),(x,5.056,.405),.016,brass,n=5)
            b.lathe([(.02,-.27),(.108,.016),(.038,.334)],P,glow,7,(x,y+.114,.405),emit=1.14)
        for y in [1.096,2.765,4.401]:
            box(2.224*s,y,.652,1.938,.063,.177,green)
        # Inclined, broken specular streaks on the outer glass
        for j in [0,.31]:
            face([(s*1.32,1.803+j),(s*3.151,3.553+j),(s*3.151,3.697+j),(s*1.32,1.947+j)],.59,'91b6b7',.49)
        # Framed double doors with long pulls
        x=s*.626
        box(x,.237,.774,1.228,.232,.117,green,0,.025,M)
        box(x,2.639,.745,1.224,.138,.127,green)
        box(.043*s,1.352,.764,.077,2.551,.122,brass,.29)
        box(x,1.169,.749,1.205,.089,.098,brass,.26)
        panel(x,1.43,.639,.986,.054,sand,.51)
        for y in [.836,1.691]: pole((s*.244,y,.656),(s*.244,y,.967),.033,brass)
        box(.244*s,1.26,.691,.097,1.348,.108,green,.18)
        box(x,2.169,.731,.802,.037,.075,brass,.69)
        pole((s*.244,.725,.966),(s*.244,1.827,.966),.047,sand,e=.27,n=10)
        # Porcelain troughs
        x=s*2.376
        box(x,.163,.637,1.431,.306,.673,ink,0,.041,M)
        box(x,.436,.637,1.607,.457,.81,'f0e8cf',0,.073,'marble')
        box(x,.66,.637,1.491,.054,.709,green)
        panel(x,.266,1.046,1.414,.041,brass,.52)
        for j in range(3): plant(x+.386*(j-1),.679,.798,1.143+.389*(j%2),17,.516,.231)
        b.mark('warm',(s*1.44,2.695,1.29))
    # Swept canopy, repeated inset downlights and an ascending sunburst
    for y,w,d,h,c in [(2.88,5.697,1.622,.129,ink),(3.014,6.035,1.776,.188,brass),(3.168,6.234,1.715,.139,green)]:
        b.prism([(-w*.5,.579),(w*.5,.579),(w*.5,d-.262),(w*.5-.294,d),(-w*.5+.294,d),(-w*.5,d-.262)],y-h/2,y+h/2,M,c)
    panel(0,3.013,1.778,5.424,.087,glow,1.39)
    for j in range(7):
        pole(((j-3)*.742,2.802,1.319),((j-3)*.742,2.831,1.319),.116,glow,P,1.45,9)
    box(0,4.614,.612,.082,.913,.166,brass)
    pole((0,4.11,.571),(0,4.11,.915),.784,green,n=32)
    with b.at((0,4.11,.922)):
        for s in sides:
            for i in range(3):
                x=s*(.09+i*.137)
                h=.672-.164*i
                face([(x,.69*h),(x+s*.099,h),(x+s*.099,-h*.53),(x,-h*.72)],.024,glow,1.07)
        ray(0,-.352,.04,.284,ivory,1.54)
        ring(0,0,.008,.767,.036,brass,1.2,32)
    with b.far():
        box(0,2.69,.401,8,5.38,.802,green)
        panel(0,2.574,.812,6.537,4.941,'556577',.47)
        for s in sides:
            panel(s*3.65,2.654,.927,.587,4.722,sand,.29)
            for j in range(6): panel(s*(1.456+.311*j),2.57,.834,.177,4.86,'e9994b',.74)
            panel(.619*s,1.392,.863,1.189,2.659,'775049',.36)
            panel(.244*s,1.274,.877,.082,1.11,sand,.35)
            panel(2.38*s,.385,1,1.574,.596,ivory)
            dot(2.38*s,1.176,.99,.689,'58a653',.26,.713,n=9)
        box(0,3.014,1.29,6.069,.373,.962,brass)
        panel(0,3.013,1.774,5.424,.087,glow,1.39)
        ring(0,4.11,.923,.767,.046,brass,1.21,16)
        ray(0,4.11,.94,.646,glow,1.5)
        for s in sides:
            for j in range(4):
                dot(s*(.981+.312*j),3.65+j*.205,.932,.122,glow,1.14,.315,6)
            for j in range(3): panel(s*(1.27+.639*j),2.56,.974,.07,4.927,green)
    save('lobby')


def bike():
    # Twin induction hubs in deep cowls. Angular cladding, saddle and visor.
    tangerine='ff5421'
    for s in sides:
        x=s*1.19
        pole((x,.574,.313),(x,.574,.729),.434,coal,n=20)
        pole((x,.574,.721),(x,.574,.783),.361,steel,n=20,r2=.334)
        dot(x,.574,.787,.311,ink,.16,n=20)
        ring(x,.574,.798,.276,.054,aqua,2.1,24)
        dot(x,.574,.803,.149,'235480',.45)
        dot(x,.574,.81,.077,aqua,1.8)
        for j in range(6):
            t=pi*j/3
            dot(x+.184*cos(t),.574+.184*sin(t),.802,.024,silver,.67,n=5)
        pole((x-.154,.149,.512),(x+.154,.149,.512),.035,aqua,P,1.95,n=6)
        arc(x,.574,.796,.452,221,319,.032,aqua,1.72,14)
        arc(x,.574,.791,.447,29,139,.087,tangerine,.45,12)
        pole((s*.344,.576,.55),(x,.583,.542),.089,steel)
    def fair(path,z,d,c,e=0):
        with b.at((0,0,z-d/2)): b.extr(path,d,P,c,emit=e)
    fair([(-.63,.642),(-.341,.364),(.355,.369),(.821,.925),(.328,1.121),(-.513,.961)],.724,.404,ink)
    fair([(-1.611,1.362),(-.473,1.08),(-.231,.827),(-1.263,1.008)],.753,.434,tangerine,.33)
    fair([(-1.022,1.299),(-.343,1.143),(-.127,1.159),(-.124,1.021),(-.723,1.101)],.669,.346,coal)
    fair([(-.493,.588),(.087,1.264),(.49,1.426),(1.077,1.224),(.467,.587)],.855,.57,tangerine,.33)
    fair([(.244,1.018),(.592,1.557),(1.487,1.363),(1.196,1.104),(.727,.923)],.728,.41,'ff8c33',.4)
    fair([(.534,1.497),(.708,1.777),(1.25,1.443)],.622,.267,'276485',.5)
    stroke([(.734,1.723),(1.164,1.466)],.626,.046,aqua,1.38)
    stroke([(1.166,1.345),(1.44,1.313)],.746,.069,ivory,1.7)
    stroke([(-1.538,1.293),(-1.229,1.208)],.775,.061,red,1.59)
    fair([(-.544,.626),(.43,.618),(.257,.418),(-.311,.427)],.874,.62,silver)
    for j in range(4):
        stroke([(-.313+j*.154,.583),(-.356+j*.154,.466)],.878,.067,ink)
    for j in range(3):
        stroke([(.059+j*.141,.917),(.224+j*.141,1.169)],.863,.073,ivory,.45)
    stroke([(.622,1.237),(.839,1.216),(.974,1.159)],.869,.042,ink,.33)
    for j in range(3):
        stroke([(-1.258+.116*j,1.127),(-1.204+.116*j,1.196)],.772,.036,sun,.92)
    pole((.345,1.289,.537),(.18,1.57,.734),.041,ink)
    pole((.177,1.572,.699),(.076,1.571,.863),.046,coal,n=8)
    pole((-.293,.775,.743),(-.687,.53,.835),.053,steel)
    pole((-.702,.529,.83),(-.47,.529,.834),.042,silver)

def fr_garage():
    iron='384857'
    honey='ffa72c'
    shell(iron,honey,sun,'33364b','ec7c38',H=3.856)
    visor(4.006,iron,honey,7.772,1.236)
    for s in sides:
        x=s*2.71
        box(x,.504,.239,1.535,.83,.311,'be4230',.28,.033,M)
        panel(x,.147,.444,1.36,.032,sun,.81)
        for j in range(4):
            plate(x,.227+j*.185,.426,1.394,.157,.052,.032,ink)
            panel(x,.26+j*.185,.437,.576,.038,silver)
        box(x,.961,.328,1.618,.085,.467,silver)
        box(x,1.548,.151,1.515,1.061,.103,iron)
        for j in range(6):
            u=x+(j-2.5)*.215
            h=.345+.345*(j%3)/2
            box(u,1.819-h/2,.243,.054,h,.057,silver)
            if j<3:
                pole((u,1.807,.259),(u,1.894,.259),.082,steel,n=6)
                box(u,1.626-h*.72,.249,.092,.226,.084,honey)
            else:
                stroke([(u-.079,1.9),(u-.079,1.814),(u,1.764),(u+.079,1.814),(u+.079,1.9)],.272,.046,silver,.47)
                dot(u,1.819-h,.276,.061,silver,.49,n=8)
                dot(u,1.819-h,.279,.033,iron,n=6)
        for j in range(4):
            box(3.433*s,1.175,.19+j*.155,.038,2.163,.064,steel)
        box(s*1.811,1.041,.234,.052,1.819,.063,aqua,1.68)
        b.mark('warm',(s*1.664,1.89,.831))
    for i in range(8):
        y=2.215+i*.201
        box(0,y,.654,7.13,.193,.134,'7b8d9a',0,.023,M)
        panel(0,y+.057,.723,7.087,.017,silver,.19)
    box(0,2.104,.69,7.193,.183,.199,ink,0,.032,M)
    for i in range(16):
        x=(i-7.5)*.429
        face([(x-.135,2.028),(x+.051,2.028),(x+.153,2.18),(x-.039,2.18)],.796,honey,.46)
    box(0,1.968,.64,4.374,.092,.156,'ffdcac',1.51)
    for s in sides:
        for j in range(3):
            x=s*(1.728+.571*j)
            stroke([(x-.201*s,2.467),(x+.103*s,2.926),(x-.201*s,3.373)],.733,.189,iron,.14)
    # Flying spanner crest and speed stripes
    for s in sides:
        for j in range(3): panel(s*(2.65+j*.1),4.886-j*.193,.761,1.414-.196*j,.102,honey,.93)
    letters(0,4.671,.795,'82135',.593,ivory,1.48,.145,.08)
    badge(0,2.99,.882,.673,iron,sun)
    with b.at((0,2.99,.913),(0,0,-39)):
        stroke([(0,-.32),(0,.263)],.008,.142,ivory,1.13)
        stroke([(-.212,.445),(-.212,.242),(0,.105),(.212,.242),(.212,.445)],.012,.097,ivory,1.16)
        ring(0,-.325,.012,.161,.082,ivory,1.28,8)
    with b.at((0,.118,0),k=(1,.961,1)): bike()
    with b.far():
        far(iron,honey,sun,'aa5639',h=3.856,canopy=1.246)
        panel(0,2.969,.881,7.2,1.748,'8694a2')
        panel(0,2.111,.899,7.19,.128,sun,.65)
        dot(0,2.99,.932,.672,ink)
        stroke([(-.256,2.716),(.278,3.281)],.949,.164,ivory,1.11)
        for s in sides:
            for j in range(3):
                x=s*(1.728+.571*j)
                stroke([(x-.201*s,2.467),(x+.103*s,2.926),(x-.201*s,3.373)],.91,.189,iron,.14)
                panel(s*(2.65+j*.1),4.886-j*.193,.84,1.414-.196*j,.102,honey,.93)
            panel(s*1.81,1.035,.93,.073,1.828,aqua,1.43)
        ring(0,2.99,.938,.652,.078,sun,1.58,16)
        letters(0,4.671,.844,'82135',.593,ivory,1.48,.145,.08)
        for s in sides:
            panel(s*2.72,.512,.89,1.55,.861,'ae3727')
            dot(s*1.19,.574,.92,.432,ink)
            ring(s*1.19,.574,.94,.265,.069,aqua,1.94,12)
        face([(-1.55,1.33),(-.324,.456),(.371,.456),(1.491,1.43),(.654,1.56),(-.546,1.123)],.969,'ff6023',.48,concave=True)
    save('garage')

def fox(lod=False):
    navy='14243d'
    fur='ff7333'
    ice='44cfd5'
    snow='ffe9aa'
    ember='d63a34'
    def cut(c,p,z):
        face(p,z*.002,c,.23,concave=True)
    dot(.27,2.68,0,1.935,'18858f',.23,n=20 if lod else 52)
    if not lod:
        ring(.27,2.68,.002,1.844,.038,ice,.37,48)
        for x,y,a in [(-1.814,3.73,.135),(1.74,4.353,.212),(2.074,3.724,.105),(-2.062,3.236,.09),(2.108,1.625,.165),(-1.102,.672,.111)]:
            ray(x,y,.005,a,snow,.58)
        for i in range(4):
            panel(-1.12,1.955+i*.276,.006,2.397-.221*i,.065,'56c1b6',.37)
        # Loose ends of the red flight scarf
        cut(navy,[(-.428,1.624),(-1.469,2.164),(-2.414,2.022),(-2.087,1.865),(-2.326,1.621),(-1.446,1.718),(-.511,1.282)],4)
        cut(ember,[(-.428,1.55),(-1.469,2.087),(-2.154,1.998),(-1.959,1.878),(-2.125,1.711),(-1.442,1.788),(-.527,1.359)],5)
        cut(navy,[(-.512,1.59),(-1.663,1.29),(-2.065,.779),(-1.621,.925),(-1.65,.713),(-1.28,1.089),(-.382,1.368)],6)
        cut(ember,[(-.512,1.52),(-1.613,1.23),(-1.876,.913),(-1.538,1.019),(-1.546,.897),(-1.337,1.137),(-.442,1.416)],7)
    # Far ear, muzzle and swept cheek silhouette
    cut(navy,[(-.135,3.258),(.558,4.691),(.774,4.225),(.803,3.001)],7)
    cut(fur,[(.015,3.239),(.534,4.394),(.655,4.128),(.696,3.084)],8)
    cut(navy,[(-1.417,4.641),(-.614,4.39),(.036,3.829),(.696,3.707),(1.329,3.062),
              (1.53,2.844),(2.278,2.859),(2.071,2.399),(1.465,1.961),(.892,1.789),(.618,1.17),
              (.671,.684),(-.498,.8),(-.836,1.914),(-1.592,2.353),(-1.038,2.51),(-1.526,2.896),
              (-1.153,2.942),(-1.346,3.365),(-1.026,3.266),(-1.316,3.933)],9)
    cut(fur,[(-1.271,4.485),(-.647,4.255),(-.02,3.708),(.618,3.59),(1.415,2.725),
             (2.114,2.762),(1.94,2.434),(1.344,2.053),(.761,1.824),(.351,1.174),(-.676,1.918),
             (-1.314,2.327),(-.816,2.454),(-1.246,2.821),(-.964,2.767),(-1.132,3.164),(-.844,3.049)],10)
    cut(navy,[(-1.129,4.282),(-.644,3.962),(-.338,3.648),(-.722,3.126)],11)
    cut(snow,[(-1.302,2.321),(-.681,2.45),(-.779,2.672),(.503,2.269),(1.016,2.613),
              (2.114,2.762),(1.938,2.433),(1.348,2.049),(.789,1.883),(.466,1.333),(-.57,1.859)],12)
    cut(navy,[(1.844,2.838),(2.242,2.844),(2.105,2.586),(1.937,2.57)],13)
    cut(navy,[(1.027,2.28),(1.417,2.26),(1.989,2.476),(1.542,2.178),(1.24,2.134)],14)
    cut(navy,[(-1.023,2.976),(.462,3.311),(.497,2.736),(-1.013,2.614)],15)
    cut(navy,[(-.875,2.06),(-.248,1.741),(.788,1.528),(.715,1.056),(.919,.814),(-.736,.638),(-.587,1.217)],16)
    cut(ember,[(-.738,1.861),(-.22,1.634),(.681,1.446),(.584,1.033),(.748,.887),(-.558,.738),(-.464,1.215)],17)
    if not lod:
        cut('ff8455',[(-.689,1.805),(.644,1.42),(.616,1.31),(-.609,1.624)],18)
        cut('982a44',[(-.627,1.53),(.442,1.158),(-.492,1.245)],19)
        stroke([(-.824,2.838),(-.04,2.935)],.043,.074,ice,.46)
        for i in range(3): dot(1.432+.111*i,2.45+.038*(i%2),.04,.025,ember,.15,n=6)
        for x in [-.565,-.431,-.297]: stroke([(x,2.565),(x-.091,2.362)],.043,.055,ember,.3)
    for x,y,r in [(1.106,3.223,.528),(.393,3.081,.726)]:
        with b.at((x,y,.05 if x>1 else .079),(0,0,11),(.78 if x>1 else 1,1,1)):
            n=10 if lod else 32
            dot(0,0,0,r,navy,.21,n=n)
            dot(0,0,.003,.855*r,sun,.4,n=n)
            dot(0,0,.006,.717*r,'134966',.48,n=n)
            dot(0,0,.009,.556*r,ice,.61,n=n)
            if not lod:
                arc(0,0,.011,r*.637,-143,-39,.064,aqua,.84)
                dot(-.199*r,.263*r,.013,r*.275,ivory,.83,r*.134,12,23)
                dot(.243*r,.315*r,.013,r*.072,ivory,.86,n=8)

def fr_blank():
    blue='314760'
    shell(blue,steel,aqua,ink,ink,H=4.66)
    b.anchor.clear()
    box(0,2.494,.364,7.24,4.891,.556,ink)
    for i in range(5):
        for y,h in [(2.68,4.225),(.303,.468)]:
            plate((i-2)*1.417,y,.711,1.393,h,.079,.058,blue if i%2 else '3a5269',0,1,M)
    with b.at((.057,0,.718),k=(1,1,.41)): fox()
    for s in sides:
        # A pair of feeds with swaged collars
        for j in range(2):
            x=s*(3.289-.315*j)
            u=x-s*.248
            y=4.15+.371*(1-j)
            b.loft([((x,.176,.875),.112,.112),((x,y-.16,.875),.112,.112),
                    (((x+u)/2,y,.875),.112,.112),((u,y+.156,.875),.112,.112),
                    ((u,5.15,.875),.112,.112)],M,silver if j else '728796',10)
            for v in [.32,1.049,3.621,4.934]:
                q=u if v>4.7 else x
                pole((q,v-.099,.875),(q,v+.099,.875),.139,ink,n=9)
                pole((q,v-.039,.875),(q,v+.039,.875),.145,brass,n=9)
        box(s*3.071,.153,.778,.843,.306,.53,steel,0,.049,M)
        for j in range(4):
            panel(s*3.071+(j-1.5)*.142,.155,1.048,.072,.061,brass,.17)
        plate(s*2.993,5.104,1.053,1.194,.384,.326,.086,ink)
        panel(s*2.993,5.085,1.062,.83,.086,aqua,.91)
        for y in [.321,4.91]:
            for i in range(6):
                with b.detail(): dot(s*(.38+i*.356),y,.799,.032,silver,.16,n=6)
    plate(-3.012,2.635,1.047,1.091,1.673,.339,.147,steel)
    plate(-3.012,2.635,1.065,.957,1.5,.031,.093,ink)
    for j in range(9):
        box(-3.012,2.061+j*.143,1.068,.86,.063,.054,'8595a2',.176,0,M)
        panel(-3.012,2.081+j*.143,1.099,.747,.013,'bac5c9',.48)
    plate(3.04,1.674,1.037,.938,.878,.354,.083,steel)
    rim(3.04,1.674,1.043,.808,.756,.066,.042,ink)
    letters(3.04,1.749,1.065,'52',.239,ivory,.38)
    for j in range(3): panel(2.84+j*.201,1.45,1.059,.112,.052,[mint,mint,sun][j],1.09)
    with b.far():
        box(0,2.69,.356,8,5.38,.712,blue)
        with b.at((.057,0,.724)): fox(True)
        for s in sides:
            panel(s*3.101,2.64,.886,.467,4.976,steel)
            panel(s*3.781,2.108,.899,.062,1.389,aqua,1.3)
        panel(-3,2.639,.918,1,1.55,ink)
        for i in range(7): panel(-3,2.052+i*.187,.941,.892,.093,steel)
        panel(3,1.67,.918,.912,.89,steel)
        for s in sides: panel(s*3,5.085,.919,.83,.086,aqua,.91)
    save('blank')

shops='ramen records flowers tailor arcade bakery robots blank lobby garage'.split()
if __name__=='__main__':
    build(shops)

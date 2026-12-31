"""The Unlit. Blender -b ... --python foes.py [-- proofs]
All authoring coordinates are in the standing pose. Subtract pivots once at export.
The first reduction doubles as the rigid parts' far meshes and the assembled mesh.
"""
import sys,os,math,json,runpy
from math import sin,cos,pi
import numpy as np
H=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,H)
from kit import B, GAME, hexc, norm
from contextlib import contextmanager

O=(0,0,0)
I='202139'; J='384568'; K='647997'; brass='c7773e'; gold='ffc067'; pat='268589'
bone='ffe6b7'; red='c33134'; wine='692039'; mint='bdff55'; hot='ff8925'
M='brushed'; F='fabric'; P='paint'; S='marble'; D='leather'
registry={}; totals={}; sizes={}
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def count(k):return sum(len(d['p']) for ds in k.values() for d in ds)
def save(model,name,ao,ground=False):
    near=count(model.k)+count(model.detv)
    far=count(model.farv)
    totals[name]=(near,far)
    v=np.concatenate([d['p'] for k in (model.k,model.detv) for ds in k.values() for d in ds]).reshape(-1,3)
    sizes[name]=np.ptp(v,axis=0)
    print(name,near,far,'bounds',v.min(0).round(3),v.max(0).round(3),flush=True)
    model.save(name,ao,16,ground=ground)
def begin(kind):
    global who,whole
    who=kind;whole=B();registry[kind]={}
@contextmanager
def part(tag,pivot):
    global b
    b=B();registry[who][tag]=pivot
    with b.at(-np.array(pivot)):yield
    for kind,ds in b.farv.items():
        whole.k.setdefault(kind,[]).extend(dict(d,p=d['p']+pivot) for d in ds)
    save(b,'fo_'+who+'_'+tag,.65 if who=='lamplighter' else .17,tag.startswith('leg'))
def finish():
    save(whole,'fo_'+who+'_all',.22 if who!='lamplighter' else 1,True)
    print('TOTAL',who,sum(totals['fo_'+who+'_'+k][0] for k in registry[who]),flush=True)
def mirror(s):return b.at(k=(s,1,1))
def box(p,w,c,v=0,l=M,e=0,t=1):b.box(p,w,l,c,v,emit=e,taper=t)
def rod(a,d,r,c,r2=None,n=6,l=M,e=0,cap=True):
    b.cyl(a,d,r,r2,l,c,n,False,emit=e,cap=cap)
def path(ps,c,n=6,l=M,e=0,cap=True):
    b.loft([(q[:3],q[3],q[-1]) for q in ps],l,c,n,False,emit=e,cap=cap)
def turn(prof,c,n=8,l=M,e=0,cap=True):
    b.lathe(prof,l,c,n,smooth=False,emit=e,cap=cap)
def band(y,r,h,c,n=8,e=0,l=M):
    rod((0,y-h/2,0),(0,y+h/2,0),r,c,n=n,e=e,l=l)
def gem(p,w,c,e=0,n=4,l=M):
    x,y,z=p
    if np.isscalar(w):w=(w,w,w)
    V=[(x+w[0]*cos(i*2*pi/n),y,z+w[2]*sin(i*2*pi/n)) for i in range(n)]+[(x,y+w[1],z),(x,y-w[1],z)]
    b.poly(V,[(i,(i+1)%n,k) for k in (n,n+1) for i in range(n)],l,c,emit=e)
def joint(p,w):gem(p,w,mint,1.42,6,P)
def loop(p,r,w,c,N=12,n=4,e=0):
    with b.at(p):
        V=[((r+w*cos(a))*sin(t),(r+w*cos(a))*cos(t),w*sin(a)) for t in np.arange(N)*2*pi/N for a in np.arange(n)*2*pi/n]
        faces=[]
        for i in range(N):
            for j in range(n):
                f=lambda u,v: (i+u)%N*n+(j+v)%n
                faces.append([f(0,0),f(0,1),f(1,1),f(1,0)])
        b.poly(V,faces,M,c,orient=False,emit=e)
# Fixed horizontal sections, optional lateral drift. Each course can have a distinct finish.
def shell(rows,colors,n=8,l=M,sq=1,phase=0,cap=True,e=0):
    a=(np.arange(n)*2*pi/n+phase)
    unit=lambda v: np.sign(v)*abs(v)**sq
    rings=[]
    for y,xr,zr,*off in rows:
        x,z=(off+[0,0])[:2]
        rings.append(np.array([x+unit(np.sin(a))*xr,np.full(n,y),z+unit(np.cos(a))*zr]).T)
    for i,(v,u) in enumerate(zip(rings,rings[1:])):
        c=colors if isinstance(colors,str) else colors[i]
        T=[]
        for k in range(n):
            j=(k+1)%n;T.extend([[v[k],v[j],u[j]],[v[k],u[j],u[k]]])
        if cap and i==0:T.extend([v[[0,j+1,j]] for j in range(1,n-1)])
        if cap and i==len(rings)-2:T.extend([u[[0,j,j+1]] for j in range(1,n-1)])
        b.tri(T,None,None,l,c,emit=e)
def twig(ps,c,n=5,l=D):path(ps,c,n,l)
def kite(p,w,h,c,e=0,depth=.015):
    gem(p,(w,h,depth),c,e,l=P if e else M)
def split_arm(s):return 'arm_l' if s==1 else 'arm_r'
def split_leg(s):return 'leg_l' if s==1 else 'leg_r'
# A pointed strip with an arris down its centre and different blade faces.
def blade(rows,colors,l=M,e=0):
    for a,d in zip(rows,rows[1:]):
        def row(r):
            y,x,w,z,t=r
            return np.array([(x-w,y,z),(x,y,z+t),(x+w,y,z),(x,y,z-t)])
        for j,c in enumerate(colors):
            u,v=row(a),row(d);k=(j+1)%4
            b.tri([[u[j],u[k],v[k]],[u[j],v[k],v[j]]],None,None,l,c,emit=e)
# Torn coat panels. Narrowing ridges, dipped points, contrasting inset borders.
def rag(prof,c,trim=None):
    for i,(v,u) in enumerate(zip(prof,prof[1:])):
        def row(q):
            x,y,z,w,t=q
            return np.array([(x-w,y,z),(x,y-.18*w,z+t),(x+w,y+.08*w,z)])
        a,d=row(v),row(u)
        for j in (0,1):
            T=np.array([[a[j],a[j+1],d[j]],[d[j],a[j+1],d[j+1]]])
            b.tri(np.concatenate((T,T[:,::-1])),None,None,F,trim if trim and i==1 else c)

def lamplighter():
    global b
    begin('lamplighter')
    plum='462044';blood='8e213f';scarlet='dc4133';navy='17213b';storm='313757';jade='167278'
    def dead(x,y,z,r,drop):
        # Cap, four smoked facets, bottom finial and triangular suspension
        with b.at((x,y,z),k=r):
            shell([(-1.58,.92,.92),(.11,.82,.82)],'3a6572',4,cap=False)
            for y,r,h,c in [(.11,.84,.77,brass),(-1.58,.94,-.71,I)]:
                V=[(r*sin(i*pi/2),y,r*cos(i*pi/2)) for i in range(4)]+[(0,y+h,0)]
                b.poly(V,[(i,(i+1)%4,4) for i in range(4)],M,c)
            # Thread cords back through the flared layers to the coat, even at the waist.
            inset=.73 if 5<y<8 else (.61 if y<5 else .18)
            rod((0,.58,0),(0,drop/r,-inset/r),.167,brass,n=3,cap=False)
    def festoon(N,y,r,depth,size,phase=0):
        for i in range(N):
            a=i*2*pi/N+phase
            drop=depth*(.56+.29*sin(i*2.4)+.13*cos(i*11))+.17
            with b.at(r=(0,math.degrees(a),0)):
                dead(0,y-drop,r,size*(1+.16*cos(i*4)),drop)
    with part('coat',(0,7.19,0)):
        shell([(.99,3.57,3.57),(1.28,3.77,3.77),(2.08,3.45,3.45),(4.05,2.64,2.64),(6.92,1.49,1.49)],[brass,navy,storm,plum],24,F)
        for layer in range(2):
            for i in range(24):
                with b.at(r=(0,15*i+layer*7.5,0)):
                    y=1.49+layer*1.47+.22*sin(i*3.5)
                    z=4.05-layer*.57
                    w=.53-.071*layer
                    rag([(.17,y-.67,z+.11,.013,.01),(.037,y-.135,z,w*.89,.148),(.02,y,z,w,.157),(0,y+.54,z-.2,w*.98,.169),(-.18,6.98,1.46,.22,.1)],([navy,storm][i%2] if layer==0 else [blood,plum][i%2]),brass if layer else jade)
                    if layer:
                        kite((.024,y+.258,z+.099),.105,.343,gold,depth=.071)
        festoon(72,1.473,4.116,.744,.132)
        festoon(48,2.913,3.827,1.083,.17,.14)
        # The underside is visible when he passes over the player
        turn([(.312,.486),(1.221,.696),(2.56,.887),(3.593,1.075)],navy,20)
        for y,r,c in [(.717,1.35,brass),(.899,2.54,jade),(.952,3.274,brass)]:
            band(y,r,.093,c,20)
        for i in range(16):
            with b.at(r=(0,i*22.5,0)):
                rod((0,.563,.792),(0,.977,3.425),.053,brass,.132,4,cap=False)
        gem((0,.541,0),(.51,.204,.51),mint,1.21,n=10)
        joint((0,6.956,0),(.915,.446,.915))
        with b.far():
            turn([(4,.574),(3.743,2.018),(3.44,2.886),(1.41,6.995)],plum,8)
            rod((0,1.032,0),(0,2.114,0),4.123,navy,3.955,8,cap=False)
    with part('body',(0,7.19,0)):
        shell([(7.26,1.36,1.29),(7.51,1.56,1.29),(8.139,1.615,1.34),(9.44,2.668,1.49),(10.28,2.45,1.419),(10.73,1.27,1.091)],[brass,navy,storm,plum,blood],16,F)
        for j in range(2):
            with b.at((0,9.812+.603*j,0),(-13,0,-7+12*j),k=(1,.77,.624)):
                turn([(1.93,-.72),(2.934,-.115),(2.966,.016),(2.82,.214),(1.226,.818)],blood if j==0 else scarlet,16,F)
                band(.017,2.993,.079,brass,16)
        for s in (-1,1):
            with mirror(s):
                joint((3.057,10.122,0),(.76,.202,.245))
                path([(.029,7.91,1.37,.101),(.931,8.889,1.444,.174),(1.966,9.883,1.184,.221)],gold)
                for j in range(3):
                    path([(.058,8.118+j*.314,1.425,.043),(.773,8.165+j*.367,1.336,.054),(1.702,8.679+j*.396,.9,.052)],brass,5)
                for a in (0,180):
                    with b.at(r=(0,a,0)):
                        rag([(.733,3.392,3.544,.009,.002),(.642,4.762,2.938,.572,.189),(.611,4.94,2.853,.571,.19),(.399,7.63,1.337,.338,.126),(.58,8.075,1.261,.343,.091)],scarlet if a==0 else blood,gold)
        for i in range(14):
            with b.at(r=(0,i*360/14,0),k=(1,1,1-.14*cos(i*2*pi/14)**2)):
                rag([(.13,4.361+.49*sin(i*3),3,.017,.01),(0,5.103,2.779,.589,.208),(0,5.224,2.731,.579,.2),(-.11,7.559,1.451,.352,.128)],storm if i%2 else navy,brass)
        festoon(42,5.16,3.029,1.164,.163)
        festoon(32,7.454,2.065,.807,.125)
        for z in (1.736,-1.736):
            loop((0,9.643,z),.589,.112,gold,12)
            gem((0,9.643,z),(.506,.648,.283),I,n=8)
            kite((0,9.614,z*1.153),.203,.429,mint,1.48,.084)
        joint((0,10.964,.416),(.469,.586,.462))
        with b.far():
            shell([(4.687,2.991,2.91),(7.515,1.514,1.398),(10.004,3.013,1.73),(10.946,1.341,1.151)],[navy,storm,red],8,F)
            for s in (-1,1):
                gem((s*3.11,10.119,0),(.827,.342,.295),mint,1.35)
            gem((0,9.648,1.7),(.425,.63,.185),mint,1.3)
    with part('head',(0,11.123,.399)),b.at((0,11.19,.403),(7,0,4)):
        shell([(0,.297,.374),(.377,.768,.691),(1.342,1.084,.896),(1.606,.883,.773)],[brass,I,navy],12)
        for s in (-1,1):
            with mirror(s):
                with b.at((.414,.907,.774),(0,21,-14)):
                    gem(O,(.38,.084,.103),mint,1.57,n=6)
                    gem((.016,-.274,.041),(.046,.303,.048),mint,1.06)
                blade([(-.107,.262,.02,.415,.05),(.479,.468,.271,.614,.167),(1.264,.764,.196,.51,.172)],[J,K,navy,navy])
                loop((.939,.586,0),.222,.05,brass,9)
                dead(.944,.134,0,.172,.277)
        kite((0,.675,.896),.115,.572,brass,depth=.22)
        turn([(1.082,1.182),(1.927,1.284),(1.978,1.383),(1.823,1.469),(1.067,1.513),(.944,1.914),(1.049,2.549)],navy,18)
        band(1.364,1.987,.073,gold,18)
        turn([(1.106,1.482),(1.041,1.875)],blood,16,F)
        for i in range(12):
            with b.at(r=(0,30*i,0)):
                h=2.802+.758*(.5+.5*cos(i*2.33))
                blade([(1.805,0,.244,.991,.078),(2.286,.016,.254,1.028,.124),(2.546,.043,.257,1.081,.106),(h,.18,.024,1.371,.045)],[J,I,K,navy])
                kite((0,2.128,1.137),.096,.282,brass,depth=.061)
        loop((0,1.716,1.119),.238,.058,brass,10)
        kite((0,1.737,1.135),.086,.168,mint,1.36)
        with b.far():
            rod(O,(0,1.353,0),.596,navy,1.111,6)
            rod((0,1.286,0),(0,1.474,0),1.94,brass,n=8)
            rod((0,1.411,0),(0,3.355,0),.881,I,1.235,6)
            box((0,.827,.809),(1.267,.146,.082),mint,e=1.36)
    with part('halo',(0,11.891,-1.863)),b.at((0,11.891,-1.863)):
        loop(O,2.605,.091,brass,32)
        loop(O,2.337,.039,mint,32,3,1.18)
        for i in range(24):
            with b.at(r=(0,0,15*i)):
                gem((0,2.627,0),(.234,.42,.238),I)
                gem((0,2.625,.162),(.161,.329,.143),hot if i%3 else mint,1.25)
                gem((0,2.939,0),(.267,.17,.274),gold)
        joint((0,0,.825),(.131,.131,.922))
        for i in range(8):
            with b.at(r=(0,0,i*45)):
                rod((0,0,.047),(0,2.644,0),.022,brass,n=4)
                gem((0,1.976,0),(.072,.286,.057),gold)
        with b.far():loop(O,2.622,.238,gold,12,3,1.08)
    for s in (-1,1):
        with part(split_arm(s),(3.596*s,10.122,0)),mirror(s),b.at((4.164,0,0)):
            turn([(.424,7.635),(.542,8.683),(.458,9.738),(.679,10.039)],navy,10)
            for j in range(3):
                y=8.416+.429*j
                turn([(.695,y),(.746,y+.098),(.631,y+.38)],storm,9)
                band(y+.071,.756,.069,brass,9)
            turn([(1.035,9.568),(1.109,9.801),(.95,10.446),(.52,10.748),(.21,10.809)],blood,12,F)
            band(9.764,1.141,.134,gold,12)
            for i in range(9):
                with b.at(r=(0,i*40,0)):
                    blade([(9.406,0,.003,1.15,.03),(9.993,0,.347,1.093,.128),(10.476,0,.293,.849,.131),(10.712,0,.021,.412,.03)],[J,navy,navy,I])
                    kite((0,9.998,1.225),.103,.216,brass,depth=.055)
            festoon(9,9.739,1.12,.736,.159)
            joint((0,7.428,0),(.29,.59,.29))
            with b.far():
                rod((0,7.558,0),(0,10.704,0),.441,navy,1.011,5)
                gem((0,7.428,0),(.288,.52,.29),mint,1.32)
        with part('fore_l' if s==1 else 'fore_r',(4.164*s,7.428,0)),mirror(s),b.at((4.164,0,0)):
            shell([(4.737,.562,.592,0,.552),(5.121,.773,.743,0,.281),(6.824,.449,.489),(7.165,.458,.457)],[blood,J,navy],10)
            for j in range(3):
                with b.at((0,4.98+j*.266,.304-.04*j)):
                    band(0,.831-.062*j,.121,gold if j!=1 else I,10)
            for i in range(6):
                with b.at(r=(0,i*60,0)):
                    kite((0,6.124,.602),.14,.671,brass,depth=.09)
            box((0,4.353,.969),(.876,1.073,.663),I,.127,t=.798)
            for j in range(4):
                x=(j-1.5)*.225;dy=.078*abs(j-1.5)
                if s>0:
                    path([(x,4.228,.981,.159),(x*1.15,3.613+dy,1.013,.14),(x*1.2,3.167+dy,1.147,.089),(x,2.956+dy,1.37,.006)],K,6)
                else:
                    path([(x,4.213,1.12,.144),(x,3.877,1.413,.133),(x,3.943,1.734,.116),(x,4.295,1.815,.065)],K,6)
            path([(-.321,4.622,.944,.184),(-.549,4.311,1.45,.154),(-.238,4.072,1.711,.036)],brass)
            with b.far():rod((0,3.344 if s>0 else 3.844,.838),(0,7.233,0),.571,J,.421,5)
    with part('staff',(-4.164,4.225,1.542)),b.at((-4.164,0,1.542)):
        band(4.222,.224,.237,mint,8,1.16)
        rod((0,.121,0),(0,14.228,0),.18,brass,.211,10)
        for y in (.743,3.51,4.889,8.736,12.926,13.641):
            with b.at((0,y,0)):
                turn([(.201,-.242),(.327,-.081),(.327,.077),(.22,.249)],I)
                band(0,.339,.065,gold)
        gem((0,.524,0),(.361,.471,.362),J,n=8)
        turn([(.303,13.492),(.579,14.061),(1.074,14.38),(1.171,14.559),(.816,14.735)],J,12)
        band(14.547,1.188,.095,brass,12)
        turn([(.682,14.604),(.886,15.317),(.563,16.146)],hot,12,P,1.37)
        for i in range(8):
            with b.at(r=(0,45*i,0)):
                path([(0,14.591,.902,.121),(0,15.344,1.048,.101),(0,16.136,.748,.114)],I,5)
                blade([(14.151,0,.005,.864,.026),(14.669,0,.273,1.096,.117),(15.049,0,.013,1.192,.026)],[gold,brass,I,I])
                kite((0,15.368,1.118),.125,.293,'ffdc59',1.39,.06)
        turn([(.759,16.011),(1.059,16.125),(.971,16.281),(.413,16.562),(.255,16.914),(.037,17.053)],navy,12)
        band(16.176,1.076,.082,gold,12)
        with b.far():
            rod((0,.053,0),(0,14.487,0),.228,brass,n=4)
            gem((0,15.453,0),(1.258,1.605,1.246),hot,1.34,6)
    b=whole
    with b.far():
        rod((0,.621,0),(0,7.534,0),4.094,plum,1.358,5,cap=False)
        rod((0,7.235,0),(0,10.787,0),1.367,storm,3.031,4,cap=False)
        rod((0,11.142,.364),(0,14.897,.364),.842,I,1.274,4)
        for s in (-1,1):rod((s*4.164,3.46,.662),(s*4.164,10.668,0),.541,J,.896,3,cap=False)
        rod((-4.164,.053,1.542),(-4.164,14.604,1.542),.254,brass,n=3)
        gem((-4.164,15.458,1.542),(1.297,1.595,1.269),hot,1.32)
        with b.at((0,11.891,-1.86),(90,0,0)):
            def arc(t,r):return (r*cos(t*pi/4),0,r*sin(t*pi/4))
            for i in range(8):
                strip=np.array([[arc(i,2.39),arc(i,2.91),arc(i+1,2.39)],[arc(i+1,2.39),arc(i,2.91),arc(i+1,2.91)]])
                b.tri(np.concatenate([strip,strip[:,::-1]]),None,None,M,gold,emit=1.19)
        rod((0,12.457,.327),(0,12.758,.327),1.974,brass,n=4)
    finish()

def weapons():
    global b
    light='ffcf56';ice='68dbff';edge='fff7da';steel='8cb2c7'
    def handle(y0,y1,r,steps):
        rod((0,y0,0),(0,y1,0),r,wine,n=8,l=D)
        for j in range(steps):
            with b.at((0,y0+(j+.5)*(y1-y0)/steps,0),(0,0,14)):
                band(0,r+.0018,.009,red if j%3 else brass,7,l=D)
        for y in (y0,y1):band(y,r+.006,.017,gold)
    b=B()
    with b.at(r=(0,-90,0)):
        handle(-.138,.078,.018,7)
        turn([(.014,-.225),(.045,-.188),(.041,-.163),(.021,-.143)],brass)
        loop((0,-.18,0),.036,.009,gold,10)
        for s in (-1,1):
            kite((0,-.18,s*.04),.013,.022,light,1.1,.007)
        blade([(.088,0,.041,0,.014),(.194,0,.063,0,.018),(.273,0,.046,0,.016),(.782,0,.037,0,.013),(.925,0,.0006,0,.0007)],[steel,edge,steel,edge])
        for s in (-1,1):
            with mirror(s):
                blade([(.044,.182,.002,0,.002),(.099,.114,.061,0,.032),(.127,.073,.07,0,.023),(.17,.053,.019,0,.012),(.264,.061,.001,0,.002)],[gold,brass,I,brass])
                gem((.073,.1,0),(.052,.047,.038),J)
                with b.at(k=(1,1,s)):
                    blade([(.163,0,.002,.016,.003),(.214,0,.014,.017,.003),(.74,0,.008,.013,.003),(.783,0,.006,.013,.002),(.854,0,.0007,.007,.001)],[light]*4,P,1.38)
                    kite((0,.106,.038),.031,.05,light,1.27,.008)
        loop((0,.117,0),.063,.016,gold,12)
        for s in (-1,1):
            with mirror(s):
                with b.detail():
                    gem((.106,.104,0),(.014,.023,.035),gold)
                blade([(.071,.149,.003,0,.02),(.104,.103,.033,0,.031),(.134,.06,.011,0,.036)],[brass,gold,brass,gold])
        gem((0,.112,0),(.056,.066,.037),I,n=6)
        with b.far():
            rod((0,-.225,0),(0,.121,0),.023,wine,n=5)
            gem((0,.116,0),(.192,.056,.028),brass)
            blade([(.124,0,.051,0,.017),(.757,0,.036,0,.014),(.925,0,.001,0,.001)],[steel,edge,steel,edge])
            for s in (-1,1):gem((0,.46,.016*s),(.016,.328,.007),light,1.28)
    save(b,'we_dawn',.082)
    b=B()
    with b.at(r=(0,-90,0)):
        rod((0,-.765,0),(0,.913,0),.022,J,n=9)
        handle(-.159,.158,.025,8)
        handle(.401,.627,.024,5)
        for y in (-.67,-.56,.221,.345,.719,.801):
            band(y,.032,.026,brass)
        gem((0,-.738,0),(.059,.092,.049),steel,n=6)
        band(-.734,.055,.013,ice,8,1.16)
        turn([(.034,.747),(.075,.845),(.068,.966),(.019,1.162)],brass)
        # Crescent swept past the socket. The arris follows the arc of the grind.
        arc=[(.602,.343,.001,0,.002),(.719,.235,.043,0,.014),(.886,.145,.086,0,.031),(1.011,.116,.101,0,.033),(1.148,.138,.087,0,.028),(1.281,.231,.046,0,.018),(1.37,.384,.001,0,.001)]
        blade(arc,[J,steel,J,steel])
        blade([(y,x+w*.8,w*.224+.0003,0,t*.42) for y,x,w,z,t in arc],[ice]*4,P,1.21)
        loop((.047,.992,0),.105,.021,gold,12)
        for s in (-1,1):
            kite((.048,.992,.038*s),.031,.083,ice,1.28,.022)
            with b.at(k=(1,1,s)):
                path([(.001,.821,0,.027),(.09,.856,.033,.019),(.166,1.009,.044,.018),(.155,1.115,.033,.007)],gold,5)
        blade([(.842,-.064,.016,0,.011),(.956,-.119,.049,0,.021),(1.183,-.189,.002,0,.002)],[steel,brass,I,gold])
        with b.far():
            rod((0,-.83,0),(0,.982,0),.024,J,n=5)
            blade(arc,[ice,steel,ice,steel])
            gem((0,.954,0),(.128,.184,.062),gold)
    save(b,'we_moon',.08)
    b=B()
    handle(-.172,.215,.026,9)
    rod((0,.21,0),(0,1.217,0),.031,I,.04,9)
    turn([(.019,-.24),(.054,-.206),(.051,-.169)],brass)
    for y in (.32,.701,.79):band(y,.048,.031,gold)
    with b.at((0,.798,0)):
        gem(O,(.128,.183,.128),brass,n=8)
        band(.022,.12,.036,light,8,1.22)
    copper='ba602c'
    # Deliberate hollow lip, closing at the crown.
    with b.at(r=(0,0,0)):
        shell([(.837,.267,.267),(.86,.292,.292),(.902,.293,.293),(.934,.247,.247),(1.041,.199,.199),(1.139,.178,.178),(1.191,.13,.13),(1.202,.061,.061)],[gold,brass,copper,copper,copper,brass,gold],14,cap=False)
        shell([(.836,.219,.219),(.837,.267,.267)],brass,14,cap=False)
        with b.at((0,1.678,0),(180,0,0)):
            turn([(.153,.578),(.219,.84)],wine,14,cap=False)
        band(1.19,.084,.048,J,10)
        loop((0,1.188,0),.054,.018,gold,10)
        for y,r,h,c in [(.899,.296,.021,gold),(.945,.251,.021,I),(1.112,.19,.021,gold),(1.146,.182,.014,I)]:band(y,r,h,c,14)
        for i in range(7):
            with b.at(r=(0,(i*2+1)*360/14,0)):
                if i in (1,5):
                    path([(0,.837,.262,.011),(.036,.884,.289,.013),(.018,.909,.291,.014),(-.03,.94,.248,.012),(.022,1.04,.198,.012),(-.034,1.103,.182,.012),(-.034,1.143,.183,.009),(-.018,1.169,.152,.003)],hot,4,P,1.36)
                else:
                    with b.at((0,1.032,.199),(-22,0,0)):
                        kite(O,.059,.084,brass,depth=.018)
                        kite((0,0,.019),.024,.048,light,1.1,.007)
    with b.far():
        rod((0,-.24,0),(0,.88,0),.038,I,n=5)
        turn([(.285,.837),(.29,.91),(.174,1.175),(.051,1.26)],brass,8)
    save(b,'we_bell',.123)

def lamp():
    global b
    basalt='34334b';stone='535977';wash='919098'
    b=B()
    for y,w,h,c in [(.107,4.32,.214,stone),(.325,3.64,.222,wash),(.552,2.97,.232,stone),(.783,2.25,.23,basalt)]:
        box((0,y,0),(w,h,w),c,.048,S)
        b.colbox((0,y,0),(w,h,w))
    b.colbox((0,2.598,0),(1.23,3.4,1.23))
    b.colbox((0,5.251,0),(1.864,1.93,1.864))
    shell([(.89,.865,.865),(1.051,.822,.822),(1.189,.656,.656),(1.422,.581,.581),(3.362,.462,.462),(3.721,.671,.671),(4.173,.984,.984),(4.295,.935,.935)],[stone,basalt,wash,stone,basalt,stone,basalt],8,S,.57,pi/8)
    for y,r,h,c in [(1.074,.936,.106,brass),(1.351,.721,.132,pat),(1.487,.676,.052,gold),(3.342,.549,.094,brass),(3.646,.741,.106,pat),(4.222,1.141,.141,brass),(4.352,1.059,.134,I)]:
        with b.at(r=(0,22.5,0)):band(y,r,h,c)
    for i in range(4):
        with b.at(r=(0,i*90,0)):
            for s in (-1,1):
                with mirror(s):
                    kite((.942,.781,1.126),.102,.109,brass,depth=.042)
                    kite((.462,.781,1.126),.081,.09,pat,depth=.043)
            box((0,.781,1.118),(.619,.106,.052),brass)
            blade([(1.382,0,.019,.571,.035),(1.932,0,.097,.548,.064),(2.93,0,.091,.491,.058),(3.533,0,.027,.569,.039)],[brass,I,I,I])
            for s in (-1,1):
                with mirror(s):
                    path([(.322,1.392,.501,.07),(.289,2.975,.441,.049),(.349,3.561,.483,.064),(.626,4.211,.789,.133)],brass,5)
            loop((0,3.873,.832),.224,.047,brass,8)
            kite((0,3.873,.841),.133,.225,pat,depth=.081)
    for i in range(8):
        with b.at(r=(0,i*45+22.5,0)):
            path([(0,4.394,.9,.092),(0,5.727,1.01,.064),(0,6.009,1.104,.136)],brass,6)
            gem((0,4.503,.922),(.114,.239,.122),pat)
            gem((0,5.866,1.114),(.116,.41,.098),gold)
    # Blue glass carried by eight separate mullions
    b.loft([((0,4.389,0),.897,.897),((0,5.922,0),1.029,1.029)],'glassdark','79c1db',8,False,False,kind='g',phase=pi/8)
    turn([(.516,4.381),(.442,4.534),(.311,4.598)],brass)
    turn([(1.09,5.893),(1.282,5.992),(1.325,6.086),(1.083,6.184),(.497,6.527),(.296,6.556),(.202,6.728),(.083,6.783)],I,12)
    for y,r,h in [(6.047,1.346,.083),(6.188,1.092,.04),(6.556,.374,.091)]:band(y,r,h,brass,12)
    gem((0,6.819,0),(.151,.181,.154),gold,n=8)
    for i in range(8):
        with b.at(r=(0,i*45+22.5,0)):
            path([(0,6.034,1.334,.06),(0,6.226,1.037,.047),(0,6.548,.35,.034)],pat,4)
    candles=[(-.848,.898,.807,.275),(-.674,.898,.973,.193),(-1.27,.668,.626,.234),(.442,.668,1.277,.248),(.652,.668,1.186,.159),(.723,.898,.9,.307),(1.289,.668,-.617,.201),(-.082,.668,-1.241,.238)]
    for x,y,z,h in candles:
        rod((x,y,z),(x,y+h,z),.067,bone,.056,6,P)
    for x,y,z in [(-.638,.668,1.298),(1.286,.668,.671),(-1.291,.668,-.52)]:
        with b.at((x,y,z)):
            turn([(.084,0),(.144,.094),(.101,.172),(.064,.192),(.079,.261)],pat,6,S)
            band(.242,.087,.042,gold,6)
            for i in range(4):
                with b.at(r=(0,i*90,0)):
                    gem((0,.343,.041),(.054,.121,.046),red if i%2 else hot)
    b.mark('warm',(0,5.138,0))
    with b.far():
        box((0,.211,0),(4.26,.422,4.26),stone,t=.83)
        box((0,.66,0),(2.974,.481,2.974),basalt,t=.786)
        turn([(.935,.896),(.583,1.429),(.507,3.462),(1.097,4.364)],stone,8)
        b.loft([((0,4.367,0),.9,.9),((0,6,0),1.04,1.04)],'glassdark','79c1db',8,False,False,kind='g',phase=pi/8)
        for i in range(4):
            with b.at(r=(0,90*i+22.5,0)):rod((0,4.357,.878),(0,5.966,1.011),.1,brass,n=3)
        turn([(1.306,5.914),(1.327,6.128),(.092,6.988)],I,7)
    save(b,'fo_lamp',.58,True)
    b=B()
    for i in range(8):
        with b.at(r=(0,45*i,0)):
            # panes leave an open lancet around the central flame
            for s in (-1,1):
                with mirror(s):
                    blade([(4.423,.139,.137,.842,.009),(4.746,.271,.045,.864,.013),(5.492,.311,.037,.927,.015),(5.896,.167,.159,.954,.008)],[hot]*4,P,.91)
            if i%2==0:
                path([(0,1.415,.601,.019),(0,1.931,.611,.026),(0,2.928,.553,.025),(0,3.363,.543,.013)],'ffae2f',5,P,1.32)
                kite((0,.781,1.148),.226,.034,hot,.97,.019)
                kite((0,3.871,.92),.083,.167,'ffbb38',1.24,.029)
    for i in range(5):
        with b.at(r=(0,72*i,0)):
            shell([(4.546,.211,.201),(4.863,.216,.182,.051,.224),(5.127,.143,.123,.113,.215),(5.539+.189*cos(i*3),.003,.003,-.066,.154)],hot,7,P,e=1.18)
    shell([(4.544,.119,.119),(4.942,.323,.352),(5.45,.164,.153,-.145,0),(5.841,.005,.005,.112,.059)],'fff589',9,P,e=1.39)
    for x,y,z,h in candles:gem((x,y+h+.065,z),(.036,.092,.036),'ffbc3d',1.36,6)
    with b.far():
        gem((0,5.133,0),(.671,.844,.657),'ffb736',1.36,8)
        for i in range(4):
            with b.at(r=(0,90*i,0)):
                rod((0,1.41,.606),(0,3.381,.543),.046,hot,n=3,e=1.11)
                gem((0,5.149,.887),(.322,.766,.024),hot,.96)
    save(b,'fo_light',.16)

# Contact sheets made directly from the delivery GLBs, using preview.py's material.
def proofs():
    import bpy,mathutils
    from mathutils import Vector
    old=sys.argv;sys.argv=['preview.py','--']
    env=runpy.run_path(os.path.join(H,'preview.py'))
    sys.argv=old
    sc=env['S'];out=env['OUT']
    sc.render.threads=12;sc.cycles.samples=3;sc.cycles.max_bounces=2
    sc.render.image_settings.file_format='PNG'
    sc.view_settings.look='AgX - Medium High Contrast'
    objects={};materials={}
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    def get(name,lod):
        if (name,lod) not in objects:
            bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models',name+'.glb'))
            for o in bpy.context.selected_objects:
                o.hide_render=True
                tag=o.name.split('.')[0]
                if tag not in ('mesh','det','far'):continue
                mesh=o.data
                key=mesh.color_attributes[0].name,mesh.uv_layers[1].name
                if key not in materials:
                    env['opt']['_col'],env['opt']['_uv']=key
                    materials[key]=env['material']('s')
                for sl in o.material_slots:
                    if sl.material.name.split('.')[0]=='g':
                        glass=bpy.data.materials.new('pane');glass.use_nodes=True
                        tree=glass.node_tree;mix=tree.nodes.new('ShaderNodeMixShader')
                        mix.inputs[0].default_value=.23
                        tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.079,.37,.52,1)
                        tree.links.new(tree.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
                        tree.links.new(tree.nodes['Principled BSDF'].outputs[0],mix.inputs[2])
                        tree.links.new(mix.outputs[0],tree.nodes['Material Output'].inputs[0])
                        sl.material=glass
                    else:sl.material=materials[key]
                objects[name,tag]=o
        return objects[name,lod]
    def obj(data):
        o=bpy.data.objects.new('stage',data);sc.collection.objects.link(o);return o
    cam=obj(bpy.data.cameras.new('cam'));sc.camera=cam
    w=bpy.data.worlds.new('studio');sc.world=w;w.use_nodes=True
    bg=w.node_tree.nodes['Background']
    sun=obj(bpy.data.lights.new('key','SUN'));sun.rotation_euler=(.86,0,-.69);sun.data.angle=.16
    rim=obj(bpy.data.lights.new('rim','SUN'));rim.rotation_euler=(-1.22,0,-.78);rim.data.color=(.68,.86,1);rim.data.angle=.19
    bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,-.003))
    g=bpy.context.object;gm=bpy.data.materials.new('floor');gm.use_nodes=True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.112,.148,.202,1);g.data.materials.append(gm)
    def studio(dark):
        bg.inputs[0].default_value=(.033,.063,.157,1) if dark else (.48,.61,.91,1)
        bg.inputs[1].default_value=.29 if dark else .75
        sun.data.energy=.31 if dark else 3.45;sun.data.color=(.59,.71,1) if dark else (1,.9,.75)
        rim.data.energy=.63 if dark else 2.65
    def add(name,x,y,scale,angle,mode='full'):
        lod='mesh'
        if name in registry:
            if mode in ('all','far'):
                entries={'fo_'+name+'_all':O}
                if mode=='far':lod='far'
            else:entries={'fo_'+name+'_'+tag:p for tag,p in registry[name].items()}
        else:
            entries={name:O} if name!='lit' else {'fo_lamp':O,'fo_light':O}
            if mode=='far':lod='far'
        for nm,p in entries.items():
            item=get(nm,lod)
            for o in [item]+([objects[nm,'det']] if lod=='mesh' and (nm,'det') in objects else []):
                dup=o.copy();sc.collection.objects.link(dup);dup.hide_render=False
                dup.name='show';dup.scale=(scale,)*3;dup.rotation_mode='XYZ';dup.rotation_euler.z=angle
                dup.location=Vector((x,0,y))+dup.rotation_euler.to_matrix()@Vector((p[0],-p[2],p[1]))*scale
    def snap(name,width,height,w,h,center,eye,ortho=True):
        sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=72 if 'quick' in args else 100
        cam.data.type='ORTHO' if ortho else 'PERSP'
        cam.data.ortho_scale=width;cam.data.lens=36*(Vector(center)-Vector(eye)).length/width
        cam.location=eye;cam.rotation_euler=(Vector(center)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.join(out,name+'.png')
        bpy.ops.render.render(write_still=True)
        for o in list(sc.objects):
            if o.name.startswith('show'):bpy.data.objects.remove(o,do_unlink=True)
    def lineup(name,items,width,h,mode='full',px=1300):
        for nm,x,k,ang in items:add(nm,x,0,k,ang,mode)
        snap(name,width,h,px,round(px*h/width),(0,0,h*.46),(0,-29,h*.46+3.2))
    def small(angle):
        return [(nm,x,k,angle) for nm,x,k in [('husk',-5.854 if angle>2 else -5.371,1.44),('mason',-2.294,.91),('reed',.778 if angle>2 else .392,1.23),('hound',3.21,1.39 if abs(angle)>1 else 1.56),('glare',5.79,1.19)]]
    def big(angle):
        return [('lamplighter',-2.593,.22,angle),('fo_lamp',.059 if angle==-.46 else .516,.46,angle),('lit',3.007 if angle==-.46 else 2.9,.46,angle)]
    def steel(angle):
        return [(nm,x,k,angle) for nm,x,k in [('we_dawn',-1.4,2.48),('we_moon',0,1.33),('we_bell',1.45,1.91)]]
    for side,ang in [('hero',-.46),('front',0),('side',-pi/2),('back',pi+.21),('night',.37),('all',-.21),('far',-.21)]:
        retouch='retouch' in args
        if side not in args and 'review' not in args and not (retouch and side in ('hero','back')):continue
        studio(side=='night');mode=side if side in ('all','far') else 'full'
        if not retouch or side=='back':lineup('unlit_'+side,small(ang),14.38,3.88,mode,1750)
        if not retouch or side=='hero':lineup('rounds_'+side,big(ang),9,4.15,mode,1430)
        if not retouch:
            for nm,x,k,a in steel(ang):add(nm,x,{'we_dawn':.225,'we_moon':.83,'we_bell':.24}[nm]*k,k,a+pi/2,mode)
            snap('arms_'+side,4.4,3.42,830,645,(0,0,1.55),(0,-22,3))

    if 'low' in args or 'review' in args:
        studio(False)
        for kind,(target,z,width) in {'husk':(1.09,3,2.74),'mason':(1.66,3,6.44),'reed':(1.22,3,3.345),'hound':(.855,3,3.48),'glare':(1.46,3,2.575),'lamplighter':(5.74,7.27,19.46)}.items():
            add(kind,0,0,1,-.49 if kind!='hound' else -.97)
            snap(kind+'_low',width,width,668,765,(0,0,target),(0,-z,.235),False)
    if 'scale' in args or 'review' in args:
        studio(False)
        bpy.ops.mesh.primitive_cube_add(size=1,location=(1.44,0,.9))
        post=bpy.context.object;post.scale=(.19,.19,1.8);post.name='show_post'
        for nm,x,a in [('lamplighter',-4.908,-.032),('mason',4.15,.21),('husk',7.34,.264),('reed',9.19,.265),('hound',11.51,.958),('glare',13.84,.124),('fo_lamp',-12.863,-.118)]:
            add(nm,x,0,1,a)
        sc.cycles.samples=4
        snap('scale',31.5,18.8,2320,1385,(0,0,8.371),(0,-42,10.49))

    if 'distance' in args or 'review' in args:
        # A 40 m silhouette test. Flat black overrides every shader, even the light.
        g.hide_render=True
        matte=bpy.data.materials.new('silhouette')
        matte.use_nodes=True
        matte.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1)
        matte.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
        bpy.context.view_layer.material_override=matte
        bg.inputs[0].default_value=(1,1,1,1);bg.inputs[1].default_value=2
        sc.cycles.samples=2
        for nm,x,a in [('lamplighter',-8.38,-.11),('mason',-.45,.07),('husk',3.45,.15),('reed',6.07,.16),('hound',9.58,1.033),('glare',13.29,.19)]:
            add(nm,x,0,1,a)
        snap('outline_40m',35.5,20,1710,963,(0,0,8.1),(0,-40,1.58),False)

def audit():
    """Verify serialized counts and delivery contract. No Godot import needed."""
    import struct
    limits=dict(lamplighter=16000)
    for kind,parts in registry.items():
        main,far=totals['fo_'+kind+'_all']
        combined=np.sum([totals['fo_'+kind+'_'+p] for p in parts],axis=0)
        assert combined[0]<=limits[kind]*2.2 and combined[1]==main<=1200 and far<=260,(kind,combined)
    assert totals['fo_lamp'][0]<=7000 and totals['fo_lamp'][1]<=420
    for name,t in totals.items():
        if name.startswith('we_'):assert 700<=t[0]<=3000
        with open(os.path.join(GAME,'models',name+'.glb'),'rb') as f:
            data=f.read()
        jlen=struct.unpack_from('<I',data,12)[0]
        js=json.loads(data[20:20+jlen])
        nodes={o['name']:o for o in js['nodes']}
        assert 'skins' not in js and 'far' in nodes and ('col' in nodes)==(name=='fo_lamp')
        if name=='fo_lamp':assert nodes['at_warm']['translation']==[0,5.138,0]
        def values(idx):
            a=js['accessors'][idx];v=js['bufferViews'][a['bufferView']]
            return np.frombuffer(data,'f4' if a['componentType']==5126 else 'u4',v['byteLength']//4,28+jlen+v['byteOffset']).reshape(a['count'],-1)
        measured=[0,0]
        for key,node in nodes.items():
            if key not in ('mesh','det','far'):continue
            for prim in js['meshes'][node['mesh']]['primitives']:
                att=prim['attributes'];idx=values(prim['indices']).reshape(-1,3)
                pos=values(att['POSITION']);uv=values(att['TEXCOORD_1']);normals=values(att['NORMAL'])
                assert np.isfinite(pos).all() and np.isfinite(normals).all()
                assert np.linalg.norm(normals,axis=-1).min()>.98,name
                assert idx.max()<len(pos)
                if name=='fo_lamp':assert not uv[:,1].any()
                if name=='fo_light':assert uv[:,1].min()>=.8 and uv[:,1].max()<=1.4
                measured[int(key=='far')]+=len(idx)
        assert measured[0]>0,name
    print('CHECKED',len(totals),'GLBs',flush=True)

if __name__=='__main__':
    # husk, mason, reed, hound, glare: foes2.py
    lamplighter()
    weapons()
    lamp()
    audit()
    if args:proofs()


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

def husk():
    begin('husk')
    with part('body',(0,1,0)):
        shell([(.86,.21,.14),(1.04,.17,.13),(1.34,.15,.13,0,-.075),(1.57,.265,.18,0,-.04),(1.68,.23,.16,0,.02),(1.74,.08,.08,0,.09)],[I,brass,J,I,K])
        for i in range(9):
            with b.at(r=(0,40*i,0)):
                h=[.69,.84,.55,.32,.51,.24,.64,.76,.72][i]
                rag([(.055,h,.29,.004,0),(0,h+.13,.26,.076,.02),(0,h+.16,.25,.079,.024),(0,1.04,.14,.07,.021)],wine if i%2 else red,brass)
        shell([(.97,.198,.164),(1.05,.2,.16),(1.075,.18,.145)],[I,gold])
        kite((0,1.025,.168),.071,.085,gold,depth=.035)
        for i in range(3):
            with b.at((0,1.512+i*.052,.012*i),(-10,0,(-1)**i*12)):
                shell([(-.065,.25,.183),(.025,.33,.22),(.085,.26,.21)],[wine,red],10,F)
        for s in (-1,1):
            with mirror(s):
                joint((.349,1.53,0),(.107,.033,.037))
                rod((.1,1.1,.09),(.19,1.45,.075),.016,brass,n=4)
        for i in range(2):
            rag([(-.46+i*.196,.867+i*.193,-.47,.003,0),(-.33+i*.206,1.165,-.413,.056,.034),(-.305+i*.197,1.2,-.405,.063,.022),(-.103+i*.13,1.412,-.311,.091,.038),(.07+i*.085,1.654,-.121,.09,.028)],red if i else wine,gold)
        with b.detail():
            for j in range(3):
                for s in (-1,1):gem((.063*s,1.124+j*.079,.093-.015*j),.014,gold)
        loop((0,1.425,.167),.068,.019,gold,8)
        kite((0,1.418,.174),.032,.064,mint,1.3)
        joint((0,1.73,.21),(.061,.124,.096))
        with b.far():
            shell([(.73,.28,.21),(1.18,.145,.11),(1.56,.31,.2),(1.7,.21,.18,0,.059)],[wine,I,red],6)
            joint((0,1.73,.212),.104)
            for s in (-1,1):
                gem((s*.342,1.53,0),(.124,.052,.051),mint,1.32)
                gem((s*.137,.857,0),(.058,.122,.057),mint,1.2)
            gem((0,1.393,.172),(.048,.11,.024),mint,1.3)
            rag([(-.446,.913,-.473,.007,0),(-.23,1.212,-.382,.103,.042),(.05,1.651,-.174,.12,.028)],red)
            band(1.031,.203,.084,brass,6)
    with part('head',(0,1.719,.222)):
        with b.at((0,1.755,.294),(12,0,8)):
            turn([(.095,0),(.167,.038),(.178,.063),(.146,.078)],brass)
            shell([(.068,.14,.14),(.273,.183,.183)],mint,6,P,phase=pi/6,e=1.3)
            for i in range(6):
                with b.at(r=(0,30+60*i,0)):
                    rod((0,.055,.14),(0,.28,.183),.017,I,.021,5)
            for s in (-1,1):
                with mirror(s),b.at((.076,.226,.153),(0,0,-14)):
                    box(O,(.144,.057,.026),I,.01)
            path([(-.094,.07,.126,.011),(-.041,.12,.135,.014),(-.065,.155,.143,.01),(.028,.198,.15,.006)],I,4)
            turn([(.204,.26),(.223,.281),(.18,.301),(.088,.352),(.075,.385),(.036,.397)],I,10)
            band(.285,.224,.014,gold,10)
            loop((0,.398,0),.048,.013,brass,8)
            with b.far():
                rod(O,(0,.27,0),.125,mint,.18,6,P,1.3)
                rod((0,.26,0),(0,.41,0),.218,I,.039)
                for s in (-1,1):rod((.078*s,0,.121),(.101*s,.293,.159),.024,I,n=3)
                band(.02,.159,.047,brass,5)
    for s in (-1,1):
        with part(split_arm(s),(s*.42,1.53,0)),mirror(s),b.at((.471,0,0)):
            turn([(.054,.63),(.069,.82),(.045,.91),(.041,1.24),(.081,1.39),(.068,1.48)],I)
            turn([(.13,1.22),(.104,1.43),(.12,1.45),(.084,1.53),(.04,1.558)],J,7)
            for y,r in [(.77,.079),(.935,.059),(1.06,.056),(1.24,.13),(1.429,.116)]:
                band(y,r,.033,brass,6)
            joint((0,1.085,0),.071)
            kite((0,1.36,.114),.047,.105,gold)
            with b.detail():
                for a in range(4):
                    with b.at(r=(0,a*90,0)):gem((0,1.27,.116),.023,gold)
            box((0,.673,.045),(.145,.16,.13),J,.023)
            for i in range(3):
                z=i*.049
                twig([(.04,.695,z,.026),(.053,.579,z+.03,.02),(.01,.533,z+.03,.009)],brass,4,M)
            if s<0:
                with b.at((0,.68,.132),(-14,0,-9)):
                    rod((0,-.61,0),(0,1.15,0),.026,brass,.033,7)
                    for y in (-.592,.84,1.06):band(y,.047,.057,I,6)
                    path([(0,1.06,0,.05),(.03,1.286,0,.046),(.177,1.38,0,.049),(.31,1.313,0,.043),(.345,1.17,0,.031),(.287,1.079,0,.002)],gold,6)
                    kite((.058,1.236,.029),.03,.064,mint,1.3)
            with b.far():
                rod((0,.55,0),(0,1.5,0),.062,J,.099,5)
                gem((0,1.39,0),(.15,.17,.15),I)
                band(.797,.082,.055,brass,4)
                if s<0:
                    with b.at((0,.68,.132),(-14,0,-9)):
                        path([(0,-.61,0,.03),(0,1.26,0,.04),(.16,1.37,0,.046),(.33,1.29,0,.036),(.3,1.08,0,.008)],gold,4)
        with part(split_leg(s),(.137*s,.94,0)),mirror(s),b.at((.137,0,0)):
            joint((0,.865,0),(.05,.126,.054))
            turn([(.1,.112),(.056,.24),(.075,.415),(.054,.54),(.084,.75),(.067,.81)],I,7)
            kite((0,.471,.121),.029,.056,brass)
            gem((0,.47,.037),(.093,.113,.086),J,n=6)
            for y,r in [(.16,.098),(.39,.083),(.53,.072),(.764,.09)]:band(y,r,.036,brass,6)
            shell([(0,.114,.18,.014,.063),(.036,.121,.188,.014,.063),(.115,.106,.17,.008,.053),(.18,.087,.083)],[I,J,K],8,M,.68)
            with b.far():
                rod((0,.075,0),(0,.832,0),.08,I,.06,5)
                box((0,.078,.062),(.21,.156,.34),J)
    smallman(.14,.82,1.57,.471,.56,.29,.17,1.946,.23,.23,.174,red,mint)
    with whole.far():
        rod((-.31,.08,0),(-.62,1.98,.44),.038,gold,n=3)
        gem((-.75,1.96,.44),(.206,.084,.05),gold)
    finish()

def smallman(hip,y,sh,x,hand,w,d,head,h,r,z,c,g):
    with whole.far():
        global b
        b=whole
        for s in (-1,1):
            with mirror(s):
                rod((hip,0,0),(hip,y,0),hip*.77,J,hip*.76,3)
                rod((x,hand,0),(x,sh+.07,0),x*.215,I,x*.28,3)
        rod((0,y,0),(0,sh+.1,0),w*.6,c,w,5)
        gem((0,head,z),(r,h,r),g,1.2,5)

def mason():
    begin('mason')
    ash='7c889e'; limestone='dfcaa0'; dusk='555671'
    with part('body',(0,1.39,0)):
        box((0,1.445,0),(1.08,.45,.81),dusk,.085,S,t=.78)
        shell([(1.65,.377,.34),(1.97,.515,.388),(2.79,.8,.46)],mint,8,P,.55,e=1.2)
        for i,(y,w,h) in enumerate([(1.809,1.025,.26),(2.12,1.195,.302),(2.48,1.435,.37),(2.837,1.52,.303)]):
            box((0,y,0),(w,h,.84+i*.065),[ash,dusk,ash,limestone][i],.046,S,t=1.085)
        for s in (-1,1):
            with mirror(s):
                joint((.935,2.88,0),(.263,.17,.182))
                with b.at((.655,2.848,0),(0,0,-10)):
                    box(O,(.29,.634,1),dusk,.048,S)
                    box((0,.283,0),(.388,.145,1.085),brass,.028)
                for j in range(3):
                    with b.at((.312+.124*j,2.463+.145*j,.528),(0,0,-39)):
                        box(O,(.146,.524-.08*j,.12),limestone,.024,S)
                for j in range(2):
                    box((.37,2.341+j*.312,-.52),(.57,.221,.114),dusk,.025,S)
                rag([(.23,.665,.52,.018,0),(.216,.916,.502,.173,.043),(.216,.978,.496,.174,.04),(.216,1.556,.419,.178,.053)],pat,gold)
        for z in (-.558,.569):
            loop((0,2.367,z),.291,.074,brass,8)
            gem((0,2.367,z),(.237,.288,.087),I)
            kite((0,2.367,z*1.12),.108,.226,mint,1.32,.034)
        box((0,1.534,.412),(1.067,.132,.084),brass,.019)
        joint((0,3.033,.29),(.174,.165,.18))
        with b.far():
            shell([(1.2,.48,.39),(2,.52,.42),(2.98,.84,.533)],[dusk,ash],6,S,.56)
            for s in (-1,1):
                gem((s*.908,2.883,0),(.313,.167,.183),mint,1.3)
                gem((s*.36,1.167,0),(.17,.215,.171),mint,1.31)
                gem((s*.219,1.13,.454),(.214,.467,.071),pat)
            gem((0,3.052,.32),(.164,.161,.206),mint,1.3)
            box((0,2.84,0),(1.642,.247,1.092),limestone)
            box((0,2.077,0),(1.196,.054,.995),mint,e=1.24)
            loop((0,2.393,.572),.252,.071,brass,7,3)
            gem((0,2.39,.56),(.15,.289,.05),mint,1.3)
    with part('head',(0,3.017,.29)):
        with b.at((0,3.336,.36),(8,0,0)):
            box(O,(.424,.4,.44),dusk,.056,S)
            box((0,.162,0),(.531,.14,.55),limestone,.031,S)
            box((0,.005,.231),(.35,.057,.047),mint,e=1.43)
            for s in (-1,1):
                with mirror(s):
                    box((.13,-.098,.222),(.097,.207,.145),ash,.022,S)
                    with b.at((.124,.066,.231),(0,0,13)):
                        box(O,(.285,.114,.133),limestone,.02,S)
            kite((0,-.051,.286),.061,.17,brass,depth=.049)
        with b.far():
            box((0,3.346,.375),(.46,.423,.49),limestone)
            box((0,3.33,.631),(.342,.059,.03),mint,e=1.4)
    for s in (-1,1):
        with part(split_arm(s),(1.174*s,2.93,0)),mirror(s),b.at((1.407,0,0)):
            box((0,2.3,0),(.417,1.07,.55),dusk,.058,S)
            for y,h,r,c in [(2.053,.079,.327,mint),(2.314,.223,.369,ash),(2.49,.115,.35,brass)]:
                band(y,r,h,c,8,1.21 if c==mint else 0)
            with b.at((0,2.982,0),(0,0,-s*7)):
                box(O,(.745,.821,1.056),ash,.089,S,t=1.1)
                box((0,.328,0),(.884,.135,1.164),limestone,.028,S)
                box((0,.165,0),(.801,.05,1.11),brass)
                path([(-.286,.186,-.524,.009),(-.066,.092,-.539,.018),(-.105,-.013,-.531,.019),(.142,-.373,-.532,.009)],I,4)
                path([(-.07,.097,-.531,.012),(.034,.049,-.532,.013),(.109,.118,-.532,.003)],dusk,4)
                for i in (-1,0,1):
                    box((.217*i,-.088,.533),(.112,.326,.093),dusk,.022,S)
                with b.at((.404,-.07,0),(0,90,0)):
                    loop(O,.214,.045,brass,8)
                    kite((0,0,.023),.118,.195,pat,depth=.055)
            with b.at((0,1.451,.083),(7,0,0)):
                box(O,(.848,.977,.953),ash,.076,S,t=.82)
                box((0,.356,0),(.941,.205,1.07),limestone,.036,S)
                box((0,.207,0),(.885,.062,1.019),brass)
                for i in range(3):
                    box((.23*(i-1),-.247,.435),(.211,.542,.237),limestone,.039,S)
                # Salvaged votive faces, worn back almost to the plane of the fist
                for q in (-1,1):
                    with b.at((.177*q,-.043,-.48),(0,0,17*q)):
                        box(O,(.275,.084,.079),dusk,.014,S)
                        kite((0,-.078,-.006),.098,.052,pat,depth=.026)
                gem((0,-.141,-.478),(.108,.205,.09),limestone)
                box((-.387,-.072,.195),(.239,.385,.439),dusk,.05,S)
                for i in (-1,1):
                    with b.at((.408,-.074,.122*i),(i*31,0,0)):
                        box(O,(.041,.414,.052),mint,e=1.14)
            with b.far():
                box((0,2.249,0),(.456,.92,.55),dusk)
                box((0,3.005,0),(.831,.83,1.089),ash,t=1.12)
                box((0,1.451,.085),(.881,.98,1.01),ash,t=.79)
                box((0,1.777,.085),(.963,.185,1.08),limestone)
                box((0,3.303,0),(.928,.165,1.175),limestone)
                box((0,2.069,0),(.564,.153,.604),mint,e=1.23)
                for j in (-1,0,1):
                    box((j*.226,1.21,.52),(.197,.503,.26),limestone)
        with part(split_leg(s),(.336*s,1.308,0)),mirror(s),b.at((.36,0,0)):
            joint((0,1.177,0),(.167,.165,.18))
            box((0,.874,0),(.469,.46,.531),dusk,.061,S)
            box((0,.44,0),(.543,.435,.595),ash,.053,S,t=.84)
            box((0,.636,.228),(.42,.354,.296),limestone,.048,S)
            box((0,.391,0),(.564,.085,.61),brass)
            box((.022,.15,.083),(.649,.3,.908),dusk,.055,S,t=.87)
            kite((0,.659,.373),.113,.155,brass,depth=.031)
            kite((0,.658,.402),.046,.073,pat,depth=.017)
            box((.022,.157,.367),(.598,.209,.32),ash,.037,S)
            with b.far():
                box((0,.542,0),(.523,1.084,.675),dusk)
                box((0,.147,.085),(.63,.294,.86),ash)
    smallman(.354,1.27,2.99,1.25,.916,.94,.53,3.24,.31,.296,.36,ash,mint)
    with whole.far():
        for s in (-1,1):
            box((1.26*s,1.398,.055),(.88,.992,.98),limestone)
            gem((1.26*s,3.023,0),(.586,.535,.72),ash)
    finish()

def reed():
    begin('reed')
    willow='a35d34'; reedgold='ecab52'; silk='198a7f'
    with part('body',(0,1.27,0)):
        twig([(0,1.17,0,.124),(0,1.47,-.02,.059),(0,1.824,.025,.102),(0,2,-.03,.143)],willow,7)
        for s in (-1,1):
            with mirror(s):
                twig([(.022,1.463,.026,.037),(.148,1.707,.037,.028),(.16,1.976,0,.052),(.277,2.02,0,.024)],reedgold)
                for i in range(3):
                    y=1.69+.095*i
                    twig([(.011,y-.07,.118,.012),(.147+i*.026,y,.073,.034),(.122+i*.022,y+.047,-.072,.024),(.027,y-.029,-.121,.012)],bone,4,S)
                joint((.292,2,0),(.077,.036,.037))
                rag([(.295,.651+s*.146,-.213,.004,0),(.179,.94,-.136,.077,.02),(.154,1.005,-.118,.078,.021),(.073,1.348,.074,.081,.03)],silk,gold)
        kite((0,1.82,.124),.05,.151,mint,1.36,.037)
        turn([(.164,1.212),(.179,1.263),(.135,1.356),(.091,1.372)],pat,7,F)
        for i in range(3):
            with b.at((0,1.947+i*.043,0),(9,0,(-1)**i*13)):
                band(0,.203-i*.014,.068,[silk,'42b590',silk][i],7,l=F)
        for i in range(3):
            with b.at((0,1.891,-.09),(0,0,21*i-20)):
                rag([(.027,-.57-.149*i,-.173,.003,0),(.008,-.396,-.192,.043,.02),(0,-.35,-.188,.044,.031),(0,.102,-.087,.059,.041)],pat if i!=1 else '4ac79d',gold)
        joint((0,2.069,0),(.052,.12,.05))
        with b.far():
            shell([(1.069,.179,.108),(1.51,.061,.06),(2.043,.259,.117)],[pat,willow],5)
            for s in (-1,1):
                gem((s*.301,1.989,0),(.116,.047,.051),mint,1.36)
                gem((s*.112,1.152,0),(.046,.094,.045),mint,1.31)
                gem((s*.177,.974,-.089),(.112,.397,.09),pat)
                for j in range(2):
                    rod((s*.014,1.643+.15*j,.127),(s*.208,1.781+.15*j,.081),.021,bone,n=3)
            band(1.975,.211,.119,pat,5)
            gem((0,2.106,0),(.065,.104,.067),mint,1.3)
            gem((0,1.82,.127),(.057,.191,.036),mint,1.3)
    with part('head',(0,2.071,0)):
        with b.at((0,2.232,.036),(11,0,-8)):
            shell([(-.171,.024,.044,0,.069),(-.038,.109,.112),(.103,.145,.124),(.145,.07,.092)],bone,8,S)
            for s in (-1,1):
                with mirror(s):
                    with b.at((.058,.009,.108),(0,22,27)):
                        gem(O,(.064,.036,.027),I)
                        kite((0,0,.021),.029,.023,mint,1.52)
                    twig([(.092,.051,-.023,.044),(.184,.124,-.069,.034),(.248,.236,-.13,.016),(.257,.313,-.15,.002)],willow)
                    twig([(.174,.12,-.065,.021),(.177,.245,-.153,.003)],reedgold,4)
            with b.detail():
                for j in range(3):kite((0,-.054-.03*j,.114),.008,.013,I)
            for s in (-1,1):
                with mirror(s):
                    twig([(.15,.092,-.059,.021),(.244,.13,-.076,.013),(.316,.197,-.108,.002)],gold,4)
                    loop((.121,-.032,-.007),.043,.009,brass,6)
                    gem((.122,-.119,-.009),(.015,.059,.015),pat)
            kite((0,.096,.125),.028,.079,brass)
        with b.far():
            gem((0,2.245,.04),(.164,.186,.137),bone,n=6)
            for s in (-1,1):gem((s*.176,2.427,-.06),(.052,.171,.055),willow)
    for s in (-1,1):
        with part(split_leg(s),(s*.107,1.235,0)),mirror(s),b.at((.112,0,0)):
            joint((0,1.166,0),(.039,.103,.036))
            twig([(0,.041,.038,.032),(.02,.336,-.043,.035),(0,.613,.03,.059),(0,.778,0,.03),(0,1.098,0,.062)],willow,6)
            twig([(0,.201,.014,.022),(0,.588,.077,.039),(0,.707,.016,.011)],bone,5,S)
            gem((0,.633,.068),(.041,.082,.035),pat)
            for y in (.22,.54,.731,1.018,1.067):band(y,.059,.029,brass,5)
            shell([(0,.066,.142,0,.068),(.074,.059,.122,0,.066),(.163,.044,.053)],I,6)
            rod((.036,.213,.021),(.054,.913,.032),.006,gold,n=3)
            with b.far():
                rod((0,.012,0),(0,1.113,0),.045,willow,.059,4)
                gem((0,.062,.079),(.065,.062,.139),I)
        with part(split_arm(s),(.361*s,2,0)),mirror(s),b.at((.396,0,0)):
            twig([(0,1.065,.047,.046),(.021,1.295,.05,.042),(0,1.557,-.014,.031),(0,1.947,0,.053)],willow)
            twig([(.006,1.167,.083,.024),(.021,1.445,.06,.051),(0,1.533,0,.008)],bone,5,S)
            for j in (0,1):
                twig([(.011,1.858,.021,.022),(.098,1.906+j*.041,-.074,.046),(.149+j*.045,1.963+j*.101,-.133,.002)],pat if j else bone,4)
            gem((0,1.913,0),(.088,.116,.087),pat,n=6)
            rod((.043,1.17,.034),(.064,1.89,.025),.006,gold,n=4)
            for y in (1.187,1.25,1.576,1.837):band(y,.063,.031,brass,5)
            for i in range(3):
                twig([((i-1)*.036,1.122,.047,.023),((i-1)*.043,1.02,.092,.016),((i-1)*.032,.943,.044,.005)],bone,4,S)
            if s==1:
                # Recurved stave runs outside the left hand. Bowstring pulled toward the elbow.
                for f in (-1,1):
                    with b.at((0,1.18,.063),k=(1,f,1)):
                        twig([(0,0,0,.059),(.193,.206,.059,.069),(.356,.467,.091,.06),(.4,.708,.085,.046),(.304,.961,.041,.027),(.354,1.121,0,.004)],willow,6)
                        twig([(.103,.168,.102,.023),(.332,.485,.139,.032),(.389,.697,.12,.021),(.314,.933,.065,.006)],bone,5,S)
                        twig([(.319,.411,.061,.042),(.514,.651,.027,.034),(.561,.825,-.036,.003)],reedgold)
                        rod((.032,0,-.031),(.31,1.029,.032),.006,mint,n=3,e=1.09)
                        kite((.332,.47,.153),.026,.084,mint,1.22)
            with b.far():
                rod((0,1,.052),(0,1.987,0),.044,willow,.064,4)
                gem((0,1.357,.059),(.061,.217,.059),bone)
                gem((0,1.919,0),(.107,.129,.11),pat)
                if s==1:
                    rod((.338,.105,.083),(.337,2.277,.083),.008,mint,n=3,e=1.14)
                    path([(.34,.07,.068,.01),(.405,.52,.126,.057),(0,1.18,.063,.056),(.405,1.84,.126,.057),(.34,2.295,.068,.01)],reedgold,4)
    with part('arrow',(-.396,1.056,.072)),b.at((-.396,1.056,.072),(90,0,0)):
        joint(O,(.028,.067,.029))
        rod((0,-.513,0),(0,.405,0),.012,reedgold,n=6)
        gem((0,.393,0),(.069,.12,.036),mint,1.43)
        for i in range(3):
            with b.at(r=(0,i*120,0)):
                gem((.017,-.405,0),(.038,.108,.009),pat)
        with b.far():rod((0,-.513,0),(0,.513,0),.018,gold,n=4)
    smallman(.115,1.24,1.96,.36,1,.219,.14,2.243,.196,.147,.042,pat,bone)
    with whole.far():
        path([(.71,.07,.07,.012),(.747,.55,.1,.06),(.36,1.18,.064,.064),(.747,1.8,.1,.06),(.71,2.29,.07,.01)],gold,3)
        for s in (-1,1):gem((s*.177,2.422,-.07),(.045,.17,.048),willow,n=3)
    finish()

def hound():
    global b
    begin('hound')
    root='713a30'; clay='dd6a36'; glaze='ffddab'
    with part('body',(0,.961,0)):
        with b.at((0,.957,0),(90,0,0)):
            shell([(-.711,.186,.175),(-.498,.252,.254),(-.196,.115,.142),(.14,.196,.26),(.432,.213,.324),(.624,.146,.229)],[root,root,I,I,root],8,D)
            shell([(-.291,.183,.189),(.119,.278,.335),(.423,.249,.321)],mint,8,P,e=1.28)
        for s in (-1,1):
            with mirror(s):
                for i in range(4):
                    z=.316-.171*i;r=.298-.023*max(i-1,0)
                    twig([(.038,1.206,z-.13,.066),(r,1.124,z,.069),(r+.014,.906,z+.032,.045),(.133,.676+.043*i,z-.024,.021)],glaze if i!=2 else pat,5,S)
                joint((.316,1.081,.465),(.132,.059,.061))
                joint((.282,.957,-.514),(.136,.069,.058))
                twig([(.136,1.17,.554,.105),(.187,1.32,.266,.092),(.148,1.386,.016,.006)],clay)
                twig([(.197,1.021,-.248,.039),(.214,1.189,-.544,.068),(.169,1.268,-.809,.003)],pat)
        twig([(0,1.065,.62,.118),(0,1.302,.329,.133),(0,1.368,-.043,.003)],pat,7)
        # Splinters over the open cage and root tendons below it
        for j in range(4):
            z=.141-j*.166
            gem((0,1.237-.033*j,z),(.143,.092,.157),clay if j%2 else root)
        for s in (-1,1):
            with mirror(s):
                twig([(.118,.77,-.556,.039),(.13,.706,-.193,.055),(.128,.615,.184,.042),(.106,.665,.393,.015)],root)
                twig([(.037,1.063,-.661,.068),(.115,1.217,-.786,.036),(.139,1.242,-.921,.003)],clay)
        joint((0,1.054,.674),(.103,.11,.146))
        joint((0,1.011,-.732),.105)
        with b.far():
            for s in (-1,1):
                for i in range(3):
                    rod((s*.196,1.248-i*.056,.224-i*.163),(s*.247,.764,.29-i*.167),.054,bone,n=3)
                gem((.306*s,1.042,.46),(.131,.094,.103),mint,1.3)
                gem((.288*s,.977,-.505),(.117,.101,.058),mint,1.3)
            gem((0,1.053,.678),(.147,.119,.146),mint,1.39)
            gem((0,1,-.758),.103,mint,1.37)
            rod((0,.967,-.193),(0,.967,.302),.221,mint,.311,6,e=1.23)
        with b.far(),b.at((0,.969,0),(90,0,0)):
            shell([(-.711,.206,.211),(-.184,.19,.183),(.217,.292,.39),(.604,.199,.257)],[root,mint,pat],6)
    with part('head',(0,1.035,.696)):
        with b.at((0,1.015,.911),(17,0,0)):
            shell([(-.226,.096,.104,0,.16),(-.118,.137,.228,0,.113),(.067,.232,.198),(.195,.162,.144)],[I,root,clay],8,D,.74)
            shell([(-.183,.116,.111,0,.23),(-.089,.146,.205,0,.214),(.147,.086,.145,0,.066)],[pat,glaze],6,S)
            gem((0,-.105,.394),(.11,.069,.065),I)
            for s in (-1,1):
                with mirror(s):
                    with b.at((.165,.032,.146),(0,38,25)):
                        gem(O,(.105,.056,.041),I)
                        kite((0,0,.036),.076,.027,mint,1.47)
                        gem((0,.079,0),(.167,.066,.074),glaze)
                    twig([(.167,.076,-.027,.083),(.311,.167,-.196,.049),(.363,.275,-.354,.002)],pat)
                    twig([(.102,.152,-.04,.051),(.206,.309,-.123,.046),(.294,.435,-.346,.028),(.281,.601,-.513,.002)],bone,6,S)
                    for i in range(2):
                        twig([(.189+.082*i,.283+.131*i,-.124-.193*i,.034),(.289+.09*i,.477+.116*i,-.089-.168*i,.019),(.295+.106*i,.568+.11*i,-.154-.18*i,.002)],bone,4,S)
                    twig([(.087,-.103,.324,.035),(.096,-.281,.324,.002)],bone,5,S)
            for s in (-1,1):
                with mirror(s):
                    twig([(.096,.188,-.009,.039),(.112,.24,-.055,.045),(.14,.273,-.084,.035)],brass,5,M)
                    path([(.018,-.014,.299,.009),(.056,-.044,.332,.012),(.03,-.08,.366,.006)],root,4)
            kite((0,.11,.211),.058,.106,brass)
        with b.far():
            rod((0,1.106,.765),(0,.815,1.26),.219,glaze,.128,6)
            gem((0,.805,1.25),(.111,.076,.093),I)
            for s in (-1,1):gem((.135*s,1.009,1.053),(.074,.041,.081),mint,1.55)
            for s in (-1,1):path([(.12*s,1.11,.88,.063),(.27*s,1.493,.761,.04),(.38*s,1.78,.628,.005)],bone,4)
    for s in (-1,1):
        for front,z,x in [(True,.48,.436),(False,-.51,.382)]:
            with part('leg_'+('f' if front else 'b')+('l' if s==1 else 'r'),(s*x,1.07 if front else .969,z)),mirror(s),b.at((x,0,z)):
                a=-.119 if front else -.191;u=-.095 if front else .138
                twig([(0,.086,0,.068),(0,.306,a,.055),(0,.616,u,.084),(0,.979 if front else .901,0,.118)],root,6)
                twig([(.026,.496,u,.048),(.018,.84,u*.42,.129),(0,1.114 if front else 1.032,-.052,.107),(0,1.298 if front else 1.166,-.156,.005)],clay if front else glaze,6,S)
                twig([(.051,.137,.063,.024),(.083,.308,a,.029),(.085,.586,u,.021),(.096,.758,u*.611,.011)],brass,4)
                twig([(-.056,.178,.036,.031),(-.09,.296,a,.023),(-.064,.586,u,.029),(-.061,.755,u*.558,.008)],root)
                with b.at((.157,.909,0),(0,90,0)):
                    loop(O,.089,.014,brass,7)
                    kite((0,0,.021),.048,.094,glaze,depth=.023)
                gem((.119,.91,0),(.054,.187,.125),pat)
                for j in (-1,0,1):
                    gem((j*.065,.076,.083),(.059,.076,.167-.022*abs(j)),I)
                    gem((j*.065,.046,.205-.021*abs(j)),(.029,.046,.072),bone)
                twig([(.041,.15,.043,.037),(.069,.301,a,.041),(.118,.397,a-.093,.002)],glaze)
                with b.far():
                    path([(0,.081,.085,.083),(0,.346,a,.058),(0,.672,u,.091),(0,1.138,0,.122)],root,4)
                    gem((0,.086,.11),(.133,.086,.163),I)
                    gem((0,.917,0),(.133,.327,.166),clay if front else glaze)
    with part('tail',(0,1.008,-.769)):
        twig([(0,1.02,-.808,.062),(.02,1.129,-.96,.062),(.045,1.343,-1.052,.048),(.01,1.515,-1.032,.009)],root,6)
        for s in (-1,1):
            twig([(.026,1.186,-.991,.039),(.104*s,1.329,-1.042,.051),(.159*s,1.505,-1.077,.003)],pat)
        with b.far():rod((0,1.019,-.781),(0,1.481,-1.062),.089,pat,.044,4)
    b=whole
    with b.far():
        rod((0,.968,-.702),(0,1,.618),.227,root,.351,5)
        rod((0,1.096,.769),(0,.826,1.283),.216,bone,.113,4)
        for s in (-1,1):
            gem((s*.239,1.434,.791),(.059,.378,.082),bone)
            for z in (-.504,.411):rod((.331*s,0,z),(.331*s,1.165,z),.069,root,.125,3)
        rod((0,1.011,-.786),(0,1.482,-1.11),.083,pat,.031,3)
    finish()

def glare():
    global b
    begin('glare')
    ice='9adff5';blue='467eae'
    with part('eye',(0,1.72,0)),b.at((0,1.72,0)):
        with b.at(r=(90,0,0)):
            turn([(.041,-.247),(.208,-.141),(.264,-.015),(.239,.084),(.176,.148)],J,12)
            turn([(.186,.129),(.23,.152),(.179,.185),(.072,.239)],mint,14,P,1.38)
        loop((0,0,-.158),.174,.027,brass,12)
        loop((0,0,-.216),.09,.014,pat,10)
        kite((0,0,-.241),.038,.079,mint,1.24,.019)
        loop((0,0,.118),.231,.037,gold,14)
        gem((0,0,.236),(.061,.171,.025),I,0,6)
        kite((-.047,.073,.249),.025,.04,'fffdd1',1.45)
        for i in range(4):
            with b.at(r=(0,0,i*90)):joint((0,.279,0),(.025,.064,.026))
        with b.far():
            gem(O,(.269,.272,.184),mint,1.3,8)
            kite((0,0,.178),.069,.177,I)
            loop((0,0,.09),.248,.033,gold,10,3)
    with part('ring',(0,1.72,0)),b.at((0,1.72,0)):
        loop(O,.411,.06,I,18)
        loop((0,0,.044),.371,.016,brass,18,3)
        for i in range(12):
            with b.at(r=(0,0,i*30)):
                h=[.8,.635,.714][i%3]
                blade([(.338,0,.013,.068,.012),(.481,-.028,.122,.073,.062),(h-.063,-.108,.058,.008,.046),(h,-.043,.002,-.034,.002)],[ice if i%2==0 else blue,'e0feff',J,pat])
                blade([(.329,0,.002,.088,.003),(.459,-.029,.065,.145,.021),(.553,-.064,.002,.119,.002)],[gold,brass,I,I])
                kite((-.026,.459,.164),.021,.039,mint,1.21)
                kite((-.052,.498,-.008),.046,.099,gold,depth=.029)
                if i%2==0:gem((.116,.591,-.014),(.039,.115,.04),blue)
        with b.far():
            loop(O,.39,.055,brass,12,3)
            for i in range(12):
                with b.at(r=(0,0,i*30)):
                    gem((-.056,.536,.062),(.121,.255 if i%3==0 else .172,.083),ice if i%2 else blue)
    with part('veil',(0,1.359,-.176)),b.at((0,1.359,-.176)):
        joint((0,0,.038),(.066,.067,.095))
        for i in range(-3,4):
            x=i*.087;h=.93-abs(i)*.152
            with b.at((x,abs(x)*.4,0),(9,0,i*6)):
                rag([(.105,-h,-.106,.002,0),(.013,-h+.169,-.075,.043,.026),(0,-h+.219,-.069,.055,.032),(-.04,-.348,-.03,.073,.041),(0,.008,0,.04,.026)],pat if i%2 else J,gold)
                kite((.013,-h+.17,-.043),.018,.055,mint,1.3)
                with b.far():gem((0,-h*.5,-.05),(.082,h*.5,.05),pat)
    b=whole
    with b.far(),b.at((0,1.72,0)):
        gem(O,(.269,.272,.222),mint,1.4,6)
        for i in range(10):
            with b.at(r=(0,0,i*36)):gem((0,.526,0),(.179,.264,.084),ice if i%2 else blue)
        for s in (-1,1):gem((.129*s,-.811,-.242),(.188,.469,.07),pat)
    finish()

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
    limits=dict(husk=3200,mason=4200,reed=3000,hound=3000,glare=2200,lamplighter=16000)
    for kind,parts in registry.items():
        main,far=totals['fo_'+kind+'_all']
        combined=np.sum([totals['fo_'+kind+'_'+p] for p in parts],axis=0)
        assert combined[0]<=limits[kind] and combined[1]==main<=500 and far<=120,(kind,combined)
    assert totals['fo_lamp'][0]<=3000 and totals['fo_lamp'][1]<=200
    for name,t in totals.items():
        if name.startswith('we_'):assert 700<=t[0]<=1400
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
        assert tuple(measured)==t,name
    print('CHECKED',len(totals),'GLBs',flush=True)

if __name__=='__main__':
    husk()
    mason()
    reed()
    hound()
    glare()
    lamplighter()
    weapons()
    lamp()
    audit()
    if args:proofs()


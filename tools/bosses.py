"""The three masters. Run from tools, optionally append -- review for the camera sheets.
Author in metres in the assembled frame. Rigid links are exported in joint space.
"""
import os,sys,runpy,json,struct,itertools
from math import sqrt as math_sqrt,pi,sin,cos,radians
from contextlib import contextmanager
import numpy as np
H=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,H)
sys.dont_write_bytecode=True
from kit import B,GAME,rot,norm
import foes as f
from foes import box,rod,path,turn,band,gem,joint,loop,shell,mirror,split_arm,split_leg,count
O=(0,0,0)
M='brushed'; P='paint'; C='marble'
wine='7f2933';ink='182038';iron='2d4057';steel='57748a';copper='db693e';rust='843936';brass='ffb754'
milk='ffe9ad';sea='118288';blue='124259';red='dd3529';lime='caff50';aqua='45f9d8'
signs=(-1,1)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
solid={}; pivots={}; meshes={}; sizes={}; totals={}
def start(name):
    global who,whole
    who=name
    whole=B()
    pivots[name]={}
def export(model,tag,pivot=O):
    name='fo_'+who+'_'+tag
    totals[name]=tuple(count(k) for k in (model.k,model.detv,model.farv))
    def points(k):
        return np.concatenate([d['p'] for ds in k.values() for d in ds]) if k else np.empty((0,3,3))
    meshes[who,tag]=np.concatenate([points(model.k),points(model.detv)])
    solid[who,tag]=np.concatenate([d['p'][d['u2'][:,0,1]<1.] for k in (model.k,model.detv) for ds in k.values() for d in ds])
    v=meshes[who,tag].reshape(-1,3)+pivot
    sizes[name]=np.ptp(v,axis=0)
    print(name,totals[name],np.round(v.min(0),3),np.round(v.max(0),3),flush=True)
    if 'reuse' not in args:model.save(name,.76,8 if 'quick' in args else 16,ground=tag.startswith('leg') or tag=='all')
@contextmanager
def part(tag,pivot):
    global b
    b=f.b=B(77)
    pivots[who][tag]=pivot
    with b.at(-np.array(pivot)):yield
    for kind,ds in b.farv.items():
        whole.k.setdefault(kind,[]).extend(dict(d,p=d['p']+pivot,c=d['c'].copy()) for d in ds)
    export(b,tag,pivot)
def finish():
    global b
    b=f.b=whole
    dims=np.concatenate([meshes[who,k]+p for k,p in pivots[who].items()]).reshape(-1,3)
    print('TOTAL',who,np.sum([totals['fo_'+who+'_'+k] for k in pivots[who]],axis=0),'size',np.round(np.ptp(dims,axis=0),3),flush=True)
def disk(p,r,h,c,n=12,e=0,l=M):
    x,y,z=p
    rod((x,y,z-h/2),(x,y,z+h/2),r,c,n=n,e=e,l=l)
def stud(p,r,c=brass):
    with b.detail():disk(p,r,.045,c,6)
def trim(y,r,h,c,n=12):
    turn([(r-.055,y-h*.5),(r,y-h*.33),(r,y+h*.33),(r-.055,y+h*.5)],c,n,cap=False)
def bead(p,w,c,e=0,n=10,l=P):
    x,y,z=p
    if np.isscalar(w):w=(w,w,w)
    shell([(y+w[1]*a,w[0]*k,w[2]*k,x,z) for a,k in [(-1,.27),(-.67,.77),(0,1),(.67,.77),(1,.27)]],c,n,l,e=e)
def circle(r,N):
    for i in range(N):
        a=2*pi*i/N
        yield (r*sin(a),r*cos(a),i*360/N)
def wheel(p,r):
    with b.at(p,k=r):
        disk(O,.27,.35,ink)
        loop(O,.89,.113,red,16,6)
        for a in range(0,360,60):
            with b.at(r=(0,0,a)):
                box((0,.53,0),(.12,.67,.14),red)
                box((0,.92,0),(.21,.22,.25),red,.04)
        disk((0,0,.19),.17,.12,brass,6)
def chimney(x,y,z,r):
    with b.at((x,y,z),k=(r,1,r)):
        turn([(.86,-2.42),(.9,-.58),(1.19,-.32),(1.22,-.11),(1.09,-.05)],blue,12,cap=False)
        for h in (-1.3,-1.13,-.58,-.3):trim(h,.97 if h<-.5 else 1.26,.093,copper)
        turn([(1.18,-.13),(1.23,-.04),(1.16,0),(.88,0),(.84,-.23)],brass,12,cap=False)
        band(-.24,.91,.04,ink,12)
        band(-.207,.59,.02,lime,12,.84)
        for i in range(6):
            with b.at(r=(0,i*60,0)):
                box((0,-.84,.89),(.18,.32,.08),steel)
def medal(p,k):
    with b.at(p,k=k):
        loop((0,0,0),.1,.028,brass,8)
        turn([(.15,-.33),(.185,-.27),(.12,-.21),(.075,-.08)],brass)
        turn([(.03,-.82),(.135,-.72),(.17,-.5),(.145,-.32)],'53dedd',8,P,.52)
        turn([(.025,-.9),(.085,-.79),(.12,-.71)],copper,8)
        for i in range(4):
            with b.at(r=(0,i*90,0)):
                path([(0,-.73,.105,.018),(0,-.53,.175,.02),(0,-.29,.142,.022)],milk,4)
        with b.detail():gem((.058,-.434,.155),(.031,.096,.016),'ffffff',.94)
def foreman():
    start('foreman')
    with part('body',(0,2.05,0)):
        shell([(2.103,.82,.55),(2.32,.96,.77),(3.03,1.08,.89),(3.57,1.37,1.03,0,-.1),(4.83,1.55,1.19,0,-.25),(5.32,1.46,1.1,0,-.32),(5.81,1.06,.86,0,-.44),(5.92,.64,.62,0,-.41)],
              [iron,blue,sea,blue,sea,copper,rust],16)
        for y,w,d,z,h,c in [(2.42,1.09,.91,0,.31,ink),(2.64,1.09,.91,0,.1,brass),(3.17,1.29,1.,0,.18,copper),(3.36,1.375,1.05,-.05,.12,brass),(5.12,1.55,1.2,-.26,.16,brass),(5.36,1.5,1.15,-.32,.24,iron)]:
            with b.at((0,y,z),k=(w,1,d)):trim(0,1,h,c,16)
        chimney(-.78,7,-.88,.35)
        chimney(.68,6.54,-.94,.29)
        for s in signs:
            with mirror(s):
                joint((1.71,5.08,0),(.57,.3,.31))
                path([(1.18,3.48,-.34,.18),(1.46,3.89,-.37,.19),(1.46,4.64,-.49,.19),(1.09,5.37,-.63,.18)],copper,9)
                path([(.45,3,-.75,.145),(.94,3.47,-1,.14),(.94,4.72,-1.13,.14),(.67,5.46,-1.15,.14)],copper,8)
                for y in (3.76,4.32,4.64):
                    rod((.94,y,-1.12),(.94,y+.092,-1.12),.18,brass,n=9)
                path([(.87,3.31,.65,.105),(1.18,3.8,.63,.11),(1.23,4.67,.58,.11),(.91,5.2,.64,.11)],copper,8)
                for y in (3.58,4.13,4.68):
                    stud((1.015,y,.698),.066)
        with b.at((0,4.14,.912),(7,0,0),.89):
            disk((0,0,-.105),.977,.59,rust,20)
            disk((0,0,.155),.897,.18,ink,20)
            loop((0,0,.224),.903,.089,copper,20,6)
            disk((0,0,.246),.791,.026,'118899',20,.35)
            for i in range(-3,4):
                x=i*.194
                h=[.49,.706,.61,.78,.66,.689,.52][i+3]*math_sqrt(1-(x/.79)**2)
                gem((x,-.115,.283),(.219,h*.94,.065),aqua,1.18)
                gem((x+.041,-.24,.306),(.146,h*.58,.07),lime,1.3)
                with b.detail():
                    gem((x+.059,h+.056,.299),(.039,.083,.033),lime,1.24)
            for i in range(-3,4):
                x=i*.236
                h=math_sqrt(.835**2-x*x)
                box((x,0,.361),(.109,h*2,.103),iron,.026)
            for x,y,a in circle(.9,12):stud((x,y,.317),.05,milk)
            loop((0,0,.354),.818,.047,brass,20)
        with b.at((0,4.21,-1.43),(0,180,0)):
            disk(O,.69,.25,iron,14)
            disk((0,0,.15),.55,.14,brass,14)
            wheel((0,0,.33),.67)
        # A sagging rank of blown blanks, each stopped at a different stage.
        path([(i*.36,3.24+.025*i*i,1.147-.044*i*i,.047) for i in range(-3,4)],brass)
        for i in range(-3,4):
            medal((i*.36,3.16+.025*i*i,1.158-.044*i*i),[.74,.89,.72,1,.85,.72,.83][i+3])
        rod((-1.046,3.483,.485),(-1.046,3.483,1.192),.073,rust,n=8)
        disk((-1.046,3.483,1.198),.125,.065,brass,8)
        stud((-1.046,3.483,1.244),.062,blue)
        with b.at((-.952,2.568,1.092),(8,-27,-13)):
            for i in range(7):
                with b.at((-.25+.07*i,.89-i*.131,0),(0,52*(i%2),-20)):
                    loop(O,.085,.026,brass,7,4)
            rod((.17,.105,0),(.166,-.068,.126),.034,brass,n=7)
            box((0,-.39,0),(.59,.84,.14),wine,.046,'leather')
            box((0,-.39,.081),(.50,.76,.04),milk,.015,P)
            box((0,-.07,.126),(.62,.1,.11),brass,.02)
            for j in range(4):
                for i in range(3):
                    if (i+2*j)%5:box((i*.13-.13,-.23-j*.127,.106),(.064,.082,.02),rust)
        joint((0,5.66,.912),(.33,.284,.617))
        with b.far():
            shell([(2.07,.8,.64),(3.38,1.32,1),(5.25,1.58,1.27,0,-.25),(5.98,.84,.71,0,-.48)],[iron,blue,copper],9)
            for x,y in [(-.78,7),(.68,6.54)]:rod((x,5,-.91),(x,y,-.91),.3,blue,.41)
            disk((0,4.15,.873),.958,.56,copper,10)
            disk((0,4.15,1.16),.76,.09,aqua,9,1.1)
            for i in range(-2,3):
                box((i*.3,4.15,1.237),(.134,1.62-.1*i*i,.08),ink)
                gem((i*.393,2.864+.05*i*i,1.12-.057*i*i),(.16,.429,.17),aqua,.48)
            box((-.86,2.19,.86),(.62,.82,.16),wine)
            disk((0,4.31,-1.55),.65,.31,red,8)
            for s in signs:joint((s*1.68,5.08,0),(.51,.28,.27))
    with part('head',(0,5.71,1.134)):
        with b.at((0,5.928,1.455),(15,-5,-9)):
            disk((0,0,-.196),.599,.59,iron,20)
            disk((0,0,.027),.737,.27,copper,24)
            disk((0,0,.174),.663,.054,ink,24)
            loop((0,0,.196),.687,.055,brass,24,6)
            loop((0,0,.201),.463,.014,sea,24)
            for i in range(-10,11):
                with b.at(r=(0,0,i*14)):
                    box((0,.563,.217),(.055 if i%3==0 else .028,.144 if i%3==0 else .075,.027),red if i< -6 else milk,e=.46)
            for a,h,t,c in [(57,.509,.046,lime),(-66,.419,.058,milk)]:
                with b.at(r=(0,0,a)):
                    gem((0,h*.36,.258),(t,h*.69,.033),c,1.25)
            disk((0,0,.272),.151,.09,brass,12)
            disk((0,0,.326),.104,.043,lime,10,1.36)
            gem((0,-.329,.263),(.085,.159,.034),aqua,1.14)
            # Winding key, thick swept rain hood
            rod((0,.687,0),(0,.838,0),.094,brass)
            loop((0,.926,0),.15,.043,brass,12,5)
            for i in range(-5,6):
                with b.at(r=(0,0,i*11)):
                    box((0,.719,.26),(.164,.088,.59-.009*i*i),blue,.02)
                    box((0,.713,.55-.0045*i*i),(.162,.061,.056),brass)
            with b.detail():
                for i in range(-5,6):
                    with b.at(r=(0,0,i*29)):
                        stud((0,.695,.261),.021,milk)
            with b.far():
                disk(O,.74,.52,brass,12)
                disk((0,0,.27),.623,.064,ink,12)
                gem((0,0,.318),(.17,.162,.068),lime,1.4)
                for a in (57,-66):
                    with b.at(r=(0,0,a)):gem((0,.263,.34),(.075,.26,.04),milk,1)
    for s in signs:
        with part(split_leg(s),(.66*s,1.96,0)),mirror(s),b.at((.66,0,0),(0,9,0)):
            shell([(0,.51,.82,0,.18),(.13,.545,.87,0,.18),(.45,.52,.82,0,.18),(.61,.44,.52,0,-.02),(.72,.37,.42)],[ink,blue,sea,iron],12,sq=.5)
            shell([(.13,.566,.408,0,.662),(.23,.581,.446,0,.661),(.474,.54,.434,0,.646),(.526,.505,.379,0,.62)],[iron,copper,brass],12,sq=.39)
            for i in (-1,0,1):stud((i*.265,.35,1.102-.016*abs(i)),.058)
            turn([(.414,.57),(.442,.72),(.374,1.03),(.268,1.24),(.345,1.64),(.331,1.804)],copper,12)
            for y,r,c in [(.674,.457,brass),(.79,.46,iron),(1.08,.419,blue),(1.26,.354,brass),(1.68,.412,iron),(1.78,.391,brass)]:trim(y,r,.118,c)
            for x,z,a in circle(.339,8):
                rod((x,.82,z),(x,1.66,z),.049,steel)
            disk((0,1.14,.372),.249,.215,blue,10)
            disk((0,1.14,.493),.163,.076,brass,6)
            joint((0,1.958,0),(.261,.289,.26))
            with b.far():
                shell([(0,.553,.862,0,.185),(.48,.53,.857,0,.185),(.72,.38,.4),(1.79,.345,.37)],[blue,iron,copper],7,sq=.54)
                joint((0,1.958,0),(.26,.32,.26))
                box((0,.3,.856),(.78,.37,.48),brass)
        with part(split_arm(s),(s*2.285,5.08,0)),mirror(s),b.at((2.285,5.08,0)):
            # An armature of return pipes, with a pressure wheel on the outside.
            bead(O,(.46,.46,.47),iron,n=12,l=M)
            shell([(-.37,.51,.58),(-.235,.61,.66),(.246,.576,.62),(.506,.417,.47),(.561,.306,.36)],[brass,sea,blue,copper],12)
            for i in range(-2,3):
                with b.at(r=(0,i*25,0)):
                    box((0,-.14,.665),(.084,.17,.045),brass,.013)
            with b.at((.551,0,0),(0,90,0)):
                disk(O,.403,.29,copper)
                wheel((0,0,.227),.459)
            for x,z,a in circle(.282,5):
                path([(x,-.29,z,.117),(x,-.74,z-.044,.12),(x+.042,-1.282,z-.105,.12),(x+.108,-1.59,z-.062,.11)],copper,8)
                for y in (-.604,-1.209):rod((x+.018,y,z-.07),(x+.018,y+.078,z-.07),.133,brass,n=8)
            bead((.1,-1.673,-.02),(.401,.403,.414),ink)
            disk((.108,-1.681,.297),.276,.156,brass,10)
            disk((.108,-1.681,.396),.182,.086,blue,8)
            gem((.108,-1.681,.451),(.104,.145,.04),lime,1.19)
            with b.at((.114,-1.716,.032),(-12,0,0)):
                turn([(.401,-1.19),(.47,-1.04),(.474,-.537),(.374,-.248)],copper,12)
                for y,r,h,c in [(-.34,.448,.13,iron),(-.522,.511,.13,brass),(-.911,.5,.21,blue),(-1.09,.512,.116,brass),(-1.256,.415,.19,ink)]:trim(y,r,h,c)
                for i in range(8):
                    with b.at(r=(0,i*45,0)):
                        box((0,-.756,.481),(.094,.438,.056),rust,.012)
                        stud((0,-.905,.513),.041)
                if s<0:
                    for t in signs:
                        with mirror(t):
                            path([(.251,-1.24,0,.134),(.263,-1.49,0,.122),(-.109,-1.935,0,.129),(-.468,-2.199,0,.119),(-.602,-2.573,0,.115),(-.542,-2.938,0,.107),(-.346,-3.28,0,.057)],iron,8)
                            path([(-.589,-2.566,.097,.041),(-.534,-2.942,.088,.045),(-.341,-3.277,.05,.025)],brass,6)
                    disk((0,-1.825,0),.237,.401,copper)
                    disk((0,-1.825,.21),.142,.072,brass,6)
                    shell([(-3.28,.044,.044),(-3.051,.31,.31),(-2.726,.399,.399),(-2.54,.349,.349),(-2.244,.138,.138),(-2.148,.056,.056)],['ff7824','ff972e','ffcd39',milk,lime],10,P,e=.87)
                    loop((0,-2.728,0),.443,.036,brass,14)
                else:
                    box((.011,-1.582,0),(.81,.653,.58),blue,.128)
                    box((0,-1.668,.262),(.734,.369,.113),copper,.044)
                    for i in range(4):
                        x=i*.208-.298
                        y=-2.395+abs(i-1)*.103
                        path([(x,-1.802,.137,.116),(x*1.079,-2.079,.185,.104),(x,y,.038,.096),(x*.91,y-.021,-.151,.079)],brass,7)
                        disk((x,-1.846,.238),.109,.104,iron,8)
                        disk((x,-1.846,.302),.066,.044,copper,6)
                    path([(-.314,-1.433,.066,.154),(-.492,-1.681,.137,.145),(-.55,-1.961,.012,.117),(-.484,-2.032,-.184,.067)],copper,8)
            with b.far():
                shell([(-.33,.606,.65),(.361,.58,.608),(.551,.387,.39)],sea,7)
                disk((0,-1.633,0),.41,.61,iron,7)
                rod(O,(.1,-1.65,0),.379,copper)
                rod((.1,-1.732,0),(.112,-2.975,.33),.485,copper,.421,n=7)
                if s<0:
                    for t in signs:
                        with mirror(t):
                            path([(.22,-2.9,.27,.18),(-.012,-3.497,.43,.178),(-.55,-4.137,.56,.142),(-.377,-4.88,.722,.069)],iron,5)
                    gem((0,-4.342,.63),(.421,.55,.421),'ffb737',1,6)
                else:box((0,-3.46,.461),(.844,1.11,.599),brass,.078)
    finish()
    with b.far():
        rod((0,2,0),(0,5.76,-.21),1,blue,1.56)
        disk((0,4.16,1.09),.821,.23,aqua,7,1)
        disk((0,5.772,1.24),.738,.556,brass,8)
        disk((0,5.772,1.56),.583,.085,ink,7)
        gem((0,5.772,1.654),(.186,.22,.075),lime,1.23)
        for i in range(-1,2):
            gem((.53*i,2.857,1.046),(.192,.388,.171),aqua,.64)
            box((.398*i,4.16,1.241),(.181,1.43,.072),ink)
        rod((-.741,5,-.89),(-.741,7,-.89),.4,blue)
        for s in signs:
            box((.66*s,.3,.179),(1,.6,1.65),blue)
            rod((.66*s,.51,0),(.66*s,2.3,0),.4,copper)
            rod((2.28*s,5.51,0),(2.38*s,1.19 if s>0 else 1.61,.5),.53,copper,.38)
            joint((1.562*s,5.075,0),(.411,.274,.259))
            box((2.28*s,5.122,0),(1.142,.789,1.02),sea)
            rod((-2.38,1.676,.492),(-2.38+s*.412,.284,.71),.143,iron,.076,4)
        gem((-2.38,.777,.693),(.411,.616,.395),'ffae21',1.01)
    export(b,'all')

# Old Digger. The spades and the drooping ears share a pointed leaf profile.
wood='a45132';root='602e31';cut='e98b48';sap='ffd180';moss='35704a';fern='729627';tip='b9cf38';jade='15534b'
def sprig(p,ang,k):
    with b.at(p,ang,k):
        for a,c,h in [(-42,fern,.65),(0,tip,.98),(48,moss,.77)]:
            with b.at(r=(0,0,a)):
                path([(0,0,0,.025),(0,h*.59,.12,.154,.072),(0,h,.22,.009)],c,4,P)
def cap(p,k,lean):
    with b.at(p,(6,0,lean),k):
        path([(0,-.2,0,.195),(.02,.32,0,.133),(.102,.66,0,.101)],milk,7,P)
        with b.at((.1,.62,0),(0,0,lean*.43)):
            shell([(-.15,.19,.2),(-.049,.609,.59),(.044,.61,.599),(.267,.401,.395),(.35,.19,.2),(.358,.114,.115)],[milk,'ffab55','f45622','fe8434','ffc257'],10,P,e=.116)
            with b.detail():
                for a in range(0,360,72):
                    with b.at(r=(0,a,0)):
                        gem((0,.214,.45),(.074,.053,.06),milk,.24)
def spade(front,s):
    z=1.26 if front else -1.32
    x=1.593 if front else 1.47
    y=3.906 if front else 3.724
    with part('leg_'+('f' if front else 'b')+('l' if s>0 else 'r'),(x*s,y,z)),mirror(s),b.at((x,0,z),k=(.92 if front else .84,y/3.906,1 if front else .91)):
        joint((-.623,3.906,0),(.53,.31,.359))
        knee=-.26 if front else .39
        hock=-.19 if front else -.563
        shell([(1.742,.28,.29,.066,hock),(2.56,.362,.414,.064,knee),(3.292,.482,.544,.041,knee*.65),(3.91,.476,.586),(4.34,.31,.401),(4.469,.129,.201)],[root,wood,cut,wood,cut],10,sq=.77)
        shell([(.444,.421,.527,.09,.098),(.964,.306,.283,.08,hock*.51),(1.48,.227,.253,.067,hock*.82),(1.796,.332,.34,.06,hock),(1.98,.259,.312,.061,hock*.75)],[wood,cut,wood,root],8)
        for i in range(3):
            a=i*1.29-.52
            dx,dz=cos(a),sin(a)
            path([(.09+.34*dx,.47,.12+.385*dz,.123),(.063+.249*dx,1.04,hock*.49+.26*dz,.091),(.066+.278*dx,1.716,hock+.25*dz,.091),(.056+.328*dx,2.56,knee+.321*dz,.037)],(cut,root,sap)[i],5,P)
        # Tendons follow the two bends of the hock. The outside carries a shelf garden.
        for i in range(6):
            a=pi*i/3+.2
            dx,dz=cos(a),sin(a)
            path([(.075+.303*dx,1.713,hock+.311*dz,.059),(.059+.358*dx,2.563,knee+.419*dz,.092),(.036+.464*dx,3.248,knee*.64+.523*dz,.088),(.465*dx,3.899,.594*dz,.026)],(root,cut,wood)[i%3],6,P)
        for i in range(5):
            a=i*1.21-.2
            dx,dz=cos(a),sin(a)
            path([(.13*dx,4.501,.237*dz,.124),(.352*dx,4.371,.43*dz,.216),(.43*dx,4.202,.55*dz,.178),(.553*dx,3.838-.27*(i%2),.653*dz,.024)],[fern,tip,fern,jade,moss][i],6,P)
        for i in (-1,1):
            z0=i*.44
            path([(.169,4.39,z0*.8,.075),(.344,4.058,z0,.068),(.422,3.81,z0+.08*i,.064),(.38,3.33,z0,.051),(.341,3.027,knee*.77+z0*.83,.032)],fern,6,P)
            for j in range(3):
                with b.at((.39,3.714-j*.31,z0+knee*.242*j),(5,0,23*i)):
                    gem(O,(.091,.213,.112),[tip,fern,moss][j],n=6,l=P)
        with b.at((.436,3.696,0),(0,90,0)):
            for r,d,c in [(.51,0,root),(.439,.086,cut),(.332,.12,sap),(.29,.134,wood),(.166,.146,root)]:disk((0,0,d),r,.059,c,9,l=P)
            gem((0,0,.203),(.094,.22,.058),lime,1.3)
        for i in range(5):
            a=i*1.21-.75
            dx,dz=cos(a),sin(a)
            path([(.197*dx,4.476,.24*dz,.12),(.309*dx,4.302,.44*dz,.215),(.411*dx,4.081,.54*dz,.178),(.525*dx,3.66-.32*(i%2),.602*dz,.014)],[moss,jade,fern,moss,jade][i],6,P)
        with b.at((.056,0,.117),(0,8,0),(1.23,1.17,1.07)):
            shell([(.048,.54,.61,0,.14),(.311,.694,.711,0,.122),(.578,.51,.617,0,.092),(.768,.361,.348,0,-.037)],[root,wood,cut],10,sq=.69)
            for i in (-1,0,1):
                with b.at((i*.399,0,.526-.138*abs(i)),(0,i*14,0)):
                    shell([(0,.192,.349,0,.12),(.164,.24,.42,0,.125),(.415,.224,.323),(.518,.129,.258,0,-.062)],[ink,root,wood],8,sq=.66)
                    path([(0,.256,.307,.169,.119),(0,.206,.574,.19,.123),(0,.129,.773,.131,.079),(0,.022,.921,.024,.021)],sap,6,C)
                    with b.detail():gem((0,.363,.45),(.046,.038,.162),milk)
            path([(.471,.609,.041,.155),(.611,.435,.283,.124),(.752,.311,.481,.024)],cut,6,P)
        for i in (-1,1):
            with b.at((0,1.409,hock*.77),(3,126*i,11)):
                path([(-.217,.233,.096,.029),(-.197,.136,.209,.055),(.144,-.137,.253,.049),(.243,-.22,.151,.033)],wood,6,P)
        with b.far():
            shell([(.24,.438,.437),(.92,.3,.311,0,hock*.45),(1.774,.306,.309,0,hock),(2.556,.38,.41,0,knee),(3.89,.545,.583),(4.45,.266,.317)],[wood,cut,root,wood,moss],6)
            shell([(0,.623,.95,0,.509),(.29,.71,.866,0,.4),(.67,.407,.625,0,.22)],[root,wood],6)
            for i in (-1,0,1):gem((.436*i,.193,1.197-.12*abs(i)),(.22,.19,.41),sap)
            joint((-.623,3.906,0),(.53,.31,.359))
def jar():
    with b.at((0,2.227,2.561),(-6,0,5),1.087):
        path([(0,.41,0,.08),(0,.673,-.04,.073),(0,.756,-.469,.091)],brass,8)
        loop((0,.487,0),.207,.057,brass,10)
        # A pot shattered round a tiny thunderhead. Open front with a sawtooth lip.
        turn([(.289,-.673),(.421,-.623),(.45,-.502)],blue,12)
        trim(-.596,.442,.066,brass)
        for i in range(14):
            with b.at(r=(0,360*i/14,0)):
                hi=[-.36,-.216,-.321,.044,.314,.167,.258,.362,.236,.188,.331,.214,-.219,-.107][i]
                with b.at((0,(-.534+hi)/2,.413)):
                    box(O,(.204,hi+.534,.087),['175676','23789a','388c9e'][i%3],.017,P)
                    box((0,(hi+.534)/2,0),(.208,.052,.094),milk)
        turn([(.414,.205),(.441,.268),(.313,.368),(.331,.414)],sea,12)
        trim(.398,.39,.106,brass)
        for x,y,r in [(-.22,.106,.135),(.151,.136,.159),(-.064,.155,.213)]:
            bead((x,y,.169),(r,r*.71,r),aqua,.84,7)
        for i in (-1,0,1):
            gem((i*.211,-.201,.247),(.027,.118,.032),'6feaff',1.26)
        with b.at((.016,-.123,.457),(0,0,-29)):
            gem((-.056,.062,0),(.053,.171,.023),milk,1.49)
            gem((.035,-.125,0),(.053,.171,.023),lime,1.49)
            box((0,0,0),(.128,.057,.045),milk,e=1.32)
def digger():
    start('digger')
    with part('body',(0,3.506,0)),b.at(k=(.878,1,1)):
        path([(0,3.697,-2.235,.434,.505),(0,3.621,-1.74,.819,.921),(0,3.518,-1.171,.828,.97),(0,3.544,-.512,.719,.815),(0,3.501,.351,.843,1.041),(0,3.632,1.19,.968,1.337),(0,3.754,1.714,.862,1.099),(0,3.826,2.152,.705,.832)],root,14,'junglebark')
        path([(0,4.212,-2.101,.483,.264),(0,4.174,-1.586,.794,.526),(0,4.073,-.501,.692,.501),(0,4.269,.409,.945,.645),(0,4.353,1.221,1.044,.647),(0,4.463,1.922,.672,.421)],moss,12,P)
        for s in signs:
            with mirror(s):
                for i in range(4):
                    z=-.98+i*.47
                    path([(.585,4.22,z,.173),(.786,3.812,z+.216,.152),(.769,3.163,z+.149,.129),(.446,2.809-.124*i,z-.146,.072),(.169,2.659-.096*i,z-.24,.017)],cut if i%2 else wood,7,P)
                    gem((.762,3.401,z+.381),(.1,.511,.173),lime,1.11)
                for i in range(10):
                    z=-1.99+i*.392
                    y=4.248+.131*z
                    x=.704+.063*abs(z)
                    path([(x*.432,y+.317,z,.159),(x*.889,y+.142,z,.312),(x,y-.157,z-.114,.257),(x+.041,y-.48-.39*(i%3==1),z-.323,.02)],[jade,fern,moss][i%3],6,P)
        for x,y,z,k,t in [(-.463,4.62,1.322,1.24,16),(.412,4.86,.792,.64,-16),(.17,4.526,-.262,.79,-18),(-.384,4.51,-.89,.57,31),(.016,4.389,-1.708,.6,9)]:
            cap((x,y,z),k,t)
            sprig((x+.123,y-.054,z+.294),(20,12,t),k*.68)
        with b.at((0,3.751,1.951),(83,0,0),(.94,1,1.127)):
            band(.016,.94,.36,wine,14,l='leather')
            for y in (-.149,.201):trim(y,.967,.076,brass,14)
            for i in range(12):
                with b.at(r=(0,i*30,0)):gem((0,.015,.947),(.103,.112,.057),brass)
        joint((0,3.778,2.226),(.51,.547,.529))
        jar()
        with b.far():
            path([(0,3.6,-2.273,.542,.584),(0,3.581,-1.471,.91,1.094),(0,3.59,-.49,.759,.947),(0,3.61,1.192,1.015,1.354),(0,3.788,2.151,.821,.988)],wood,8,P)
            path([(0,4.131,-2.2,.536,.379),(0,4.125,-.521,.809,.534),(0,4.346,1.258,1.087,.662),(0,4.411,1.961,.65,.402)],moss,7,P)
            for z,y in [(1.291,5.248),(-.33,5.024),(-1.59,4.883)]:
                rod((0,y-.755,z),(0,y,z),.141,milk,n=4)
                gem((0,y,z),(.603,.325,.62),'ff642b',n=6)
            gem((0,2.227,2.561),(.52,.74,.55),sea,n=7)
            gem((0,2.227,3.02),(.24,.3,.136),aqua,1.1)
            joint((0,3.778,2.226),(.51,.547,.529))
    for side in signs:
        spade(True,side)
        spade(False,side)
    with part('tail',(0,3.738,-2.286)),b.at((0,0,-.173),k=(1,1,.926)):
        joint((0,3.738,-2.338),(.249,.311,.358))
        path([(0,3.738,-2.483,.315),(0,3.712,-2.949,.338),(.163,3.988,-3.586,.314),(.379,4.586,-3.931,.273),(.477,5.236,-3.887,.174),(.277,5.747,-3.548,.048)],wood,9,P)
        for i in range(6):
            x=.3*sin(pi*i/3)
            path([(x*.59,3.783,-2.629,.146),(x,3.801+.247*cos(i),-3.228,.156),(x+.2,4.084+.25*cos(i),-3.616,.124),(x+.389,4.697,-3.97+.22*cos(i),.072),(.468,5.192,-3.887,.022)],[cut,root,sap][i%3],6,P)
        path([(.32,4.471,-3.879,.143),(.043,4.959,-4.091,.098),(-.461,5.243,-4.17,.026)],cut,6,P)
        sprig((-.204,5.071,-4.133),(20,24,38),.605)
        sprig((.356,5.534,-3.656),(37,0,3),.76)
        gem((-.435,4.979,-4.167),(.129,.254,.117),lime,1.2)
        with b.far():
            path([(0,3.759,-2.254,.312),(.03,3.783,-3.258,.439),(.357,4.489,-3.984,.32),(.345,5.637,-3.796,.128)],cut,6)
            gem((.315,5.815,-3.586),(.39,.489,.36),tip)
    with part('head',(0,3.778,2.369)),b.at((0,0,.061)):
        shell([(3.099,.407,.429,0,3.071),(3.409,.76,.669,0,2.99),(3.906,.924,.766,0,3.056),(4.327,.873,.75,0,3.052),(4.73,.637,.61,0,3.047),(4.893,.317,.387,0,2.93)],[root,wood,cut,wood,cut],14,P,.82)
        path([(0,3.388,3.225,.662,.48),(0,3.33,3.781,.595,.326),(0,3.216,4.347,.445,.29),(0,3.211,4.603,.274,.161)],ink,10,P)
        path([(0,3.157,3.264,.474,.245),(0,2.995,3.859,.539,.214),(0,2.968,4.269,.393,.147),(0,3.035,4.502,.233,.126)],cut,10,P)
        path([(0,4.411,3.571,.241,.14),(0,3.894,3.728,.191,.173),(0,3.491,3.998,.232,.147),(0,3.443,4.529,.164,.101)],sap,7,P)
        for s in signs:
            with mirror(s):
                # Split muzzle, hanging jowls and a hollow under each brow
                path([(.44,3.508,3.351,.309,.344),(.297,3.513,3.849,.345,.325),(.222,3.373,4.278,.323,.286),(.152,3.298,4.568,.221,.199)],sap,9,P)
                rod((.454,3.24,4.038),(.391,2.924,4.109),.11,milk,.022,7,C)
                for j in range(3):
                    path([(.641,4.091-j*.224,3.177,.243),(.764,3.739-j*.216,3.231,.236),(.906-j*.085,3.31-j*.257,3.002,.036)],[cut,sap,wood][j],6,P)
                with b.at((.522,3.98,3.675),(12,25,-18)):
                    bead(O,(.366,.306,.161),root)
                    bead((-.014,-.038,.061),(.303,.246,.153),ink)
                    bead((-.056,-.067,.147),(.18,.181,.096),lime,1.18)
                    bead((-.096,-.064,.226),(.094,.147,.04),ink,0,8)
                    gem((-.144,-.022,.267),(.042,.054,.025),milk,1.54)
                    path([(-.33,.183,.063,.065),(-.139,.256,.134,.119),(.18,.211,.129,.089),(.408,.052,.031,.017)],sap,7,P)
                    path([(-.224,-.188,.113,.041),(-.049,-.26,.143,.046),(.171,-.237,.13,.028),(.274,-.129,.108,.015)],cut,6,P)
                # The ears are loose curls of dark bark with the pale sapwood showing.
                with b.at((.715,4.433,2.927),(-6,12,3 if s>0 else -11)):
                    shell([(-1.519,.082,.1,.547,-.212),(-1.23,.199,.342,.63,-.113),(-.744,.255,.463,.629,.041),(-.171,.259,.478,.454,.043),(.173,.312,.394,.278,0),(.277,.159,.228,.117,0)],[cut,root,root,wood,cut],9,P)
                    path([(.118,.179,.148,.092),(.396,.019,.438,.143),(.567,-.586,.485,.114),(.632,-1.116,.283,.072),(.56,-1.495,-.079,.022)],cut,6,P)
                    path([(.29,.176,.04,.121),(.591,-.08,.119,.116),(.793,-.62,.117,.081),(.785,-1.117,.118,.029)],wood,6,P)
                for j in range(3):
                    with b.detail():
                        bead((.391+.081*j,3.395+.074*(j%2),4.454-.168*j),.038,root,n=6)
                path([(.212,4.842,2.861,.171),(.503,4.687,3.218,.227),(.721,4.409,3.514,.041)],moss,7,P)
        shell([(3.293,.112,.106,0,4.672),(3.443,.366,.182,0,4.628),(3.618,.381,.206,0,4.589),(3.702,.244,.135,0,4.555)],[ink,'282038',iron],10,P,.7)
        for s in signs:
            with mirror(s):
                bead((.198,3.55,4.779),(.101,.061,.046),'0e0c1a',n=7)
                path([(.262,4.809,3.337,.073),(.159,4.511,3.644,.116),(.082,4.211,3.754,.094),(0,3.834,3.888,.053)],milk,7,P)
                path([(.601,3.724,3.756,.038),(.578,3.639,3.799,.033),(.572,3.529,3.856,.02)],lime,6,P,1.03)
                gem((.572,3.48,3.866),(.056,.101,.054),lime,1.15)
                for j in range(3):
                    path([(.453,4.666-j*.063,3.45,.05),(.813,4.459-j*.113,3.229,.081),(.831,4.152-j*.23,3.13,.039)],(cut,root,wood)[j],6,P)
                with b.at((1.209,4.432,3.143),(7,35,-11)):
                    for i in (-1,0,1):
                        path([(.02*i,.037,.026,.093),(.17*i,-.203,.167,.138),(.245*i,-.479-.161*i,.21,.016)],[jade,fern,moss][i],6,P)
                with b.at((.48,3.837,3.813),(14,19,-25)):
                    path([(-.195,.296,.019,.027),(-.074,.258,.114,.039),(.121,.218,.121,.034),(.291,.18,.045,.018)],root,6,P)
        sprig((-.437,4.714,2.937),(0,0,43),.563)
        with b.far():
            shell([(3.129,.592,.548,0,3.077),(3.772,.961,.835,0,3.041),(4.563,.832,.691,0,3.061),(4.89,.423,.429,0,3.061)],wood,9)
            path([(0,3.478,3.276,.683,.591),(0,3.287,4.231,.537,.386),(0,3.279,4.648,.332,.278)],sap,8)
            gem((0,3.51,4.62),(.454,.228,.233),ink,n=6)
            for s in signs:
                with mirror(s):
                    gem((.526,3.98,3.764),(.317,.278,.197),ink,n=6)
                    gem((.469,3.941,3.925),(.176,.179,.094),lime,1.35)
                    path([(.75,4.651,2.921,.31), (1.242,4.114,2.849,.345,.501),(1.298,2.988,2.712,.109)],root,6)
    finish()
    with b.far():
        path([(0,3.718,-2.287,.637,.738),(0,3.533,.072,.966,1.133),(0,3.76,2.083,.88,1.146)],moss,7)
        gem((0,3.96,3.056),(1.201,1.09,1.063),wood,n=7)
        rod((0,3.629,3.223),(0,3.137,4.769),.69,sap,.341)
        for s in signs:
            for z in (-1.32,1.26):
                rod((s*1.52,.25,z),(s*1.52,4.326,z),.393,wood,.51)
                box((s*1.52,.281,z+.39),(1.19,.562,1.761),root)
            gem((s*1.104,3.889,2.852),(.471,.875,.456),root)
            gem((s*.523,3.981,3.878),(.156,.173,.132),lime,1.4)
        for z in (-1.24,.11,1.28):
            gem((0,4.941,z),(.671,.431,.598),'ff7633')
            rod((0,4.206,z),(0,4.864,z),.122,milk,n=4)
        gem((0,2.212,2.498),(.533,.841,.528),sea)
        gem((0,2.21,2.986),(.24,.292,.127),aqua,1.08)
        gem((0,3.429,4.682),(.41,.256,.228),ink)
        path([(0,3.731,-2,.32),(0,4.052,-3.921,.41),(.263,5.83,-3.78,.18)],cut,5)
    export(b,'all')

# The first firing. A fracture follows the actual triangles of the thrown vessel.
clay='d9603e';fire='b33b2a';oxide='832839';brick='862535';slip='ffbb77';cream='ffe0a4'
pool='11b4aa';deep='134358';honey='ffae19'
def vessel(rows,colors,seed,veins=4,n=12,sq=.71,width=.041):
    shell(rows,colors,n,C,sq)
    rng=np.random.default_rng(seed)
    def surface(a,y):
        i=max(0,min(len(rows)-2,np.searchsorted([q[0] for q in rows],y)-1))
        t=(y-rows[i][0])/(rows[i+1][0]-rows[i][0])
        j=int(np.floor(a));u=a-j
        def at(k,m):
            _,w,d,*rest=rows[k]
            x,z=(rest+[0,0])[:2]
            turn=m*2*pi/n
            fn=lambda v:np.sign(v)*abs(v)**sq
            return np.array([x+w*fn(sin(turn)),rows[k][0],z+d*fn(cos(turn))])
        if u>t:return at(i,j)*(1-u)+at(i,j+1)*(u-t)+at(i+1,j+1)*t
        return at(i,j)*(1-t)+at(i+1,j)*(t-u)+at(i+1,j+1)*u
    # Split at course boundaries and facet edges. Thin dark shoulders border a glazed seam.
    def line(points,color,r):
        A=[]
        for (a,y),(aa,yy) in zip(points,points[1:]):
            ts=[0.]
            if abs(yy-y)>.0001:ts.extend((p[0]-y)/(yy-y) for p in rows if min(y,yy)<p[0]<max(y,yy))
            if abs(aa-a)>.0001:ts.extend((v-a)/(aa-a) for v in range(int(np.floor(min(a,aa)))+1,int(np.ceil(max(a,aa)))))
            for t in sorted(ts):
                p=surface(a+t*(aa-a),y+t*(yy-y))
                if not A or np.linalg.norm(A[-1]-p)>.053:A.append(p)
        last=surface(*points[-1])
        if np.linalg.norm(A[-1]-last)>.036:A.append(last)
        if len(A)<2:return
        scale=np.linspace(1,.52,len(A))
        scale[-1]=.15
        # Fold a ridge with two dark flanks into the clay instead of burying closed tubes.
        sections=[]
        for p,k,tangent in zip(A,scale,norm(np.gradient(A,axis=0))):
            outward=norm([p[0],0,p[2]])
            side=norm(np.cross(tangent,outward))
            up=norm(np.cross(side,tangent))
            sections.append([p+r*k*(up*y+side*x) for x,y in
                             [(-1.24,-.69),(-.72,.62),(0,1.08),(.72,.62),(1.24,-.69)]])
        for j in range(4):
            triangles=[]
            for left,right in zip(sections,sections[1:]):
                triangles.extend([(left[j],left[j+1],right[j+1]),(left[j],right[j+1],right[j])])
            lit=j in (1,2)
            b.tri(triangles,None,None,P,color if lit else oxide,emit=.52 if lit else 0.)
    top=rows[-1][0];height=top-rows[0][0]-(.022 if rows[0][0]==0 else 0)
    for j in range(veins):
        a=n*j/veins+rng.uniform(-.6,.6)
        t=[0,.23,.34,.519,.698,.781,1.]
        if j%2:t=t[:-1]
        samples=[(a+v,top-height*k) for k,v in zip(t,np.cumsum(rng.uniform(-.86,.86,len(t))))]
        color=honey if j%2 else aqua
        line(samples,color,width)
        a,y=samples[2];d=.97 if samples[3][0]<a else -.97
        line([(a,y),(a+d,y-.059*height),(a+d*1.16,y-.183*height),(a+d*1.77,y-.223*height)],aqua if j%2 else honey,width*.61)
def whorl(p,w,h,turn,shade,shine):
    with b.at(p,(0,0,turn),(w,h,.086)):
        # Sunken pad, then a spiral ridge winding out from the thumb centre.
        with b.at(r=(90,0,0)):
            shell([(-.69,.94,.98),(.22,1,1),(.58,.899,.91),(.44,.781,.8),(.15,.654,.7),(.018,.29,.38)],[clay,slip,shade,shade,shade],20,P)
        if w<.32:
            # Fingerprint loops open towards the heel of the thumb.
            for j in range(5):
                rad=.115+.146*j
                spine=[]
                for a in np.linspace(-2.16,2.11,19):
                    x=rad*sin(a)+.107*cos(a)
                    y=rad*.94*cos(a)+.091
                    spine.append([x,y,.212+.51*rad])
                spine.insert(0,[spine[0][0]+.21,-.651+.023*j,.609])
                spine.append([spine[-1][0]+.201,-.684+.033*j,.608])
                for p0,p1 in zip(np.array(spine),np.array(spine[1:])):
                    d=norm(np.cross(p1-p0,[0,0,1]))*.046
                    b.poly([p0-d,p0+[0,0,.126],p0+d,p1-d,p1+[0,0,.126],p1+d],
                           [(0,1,4,3),(1,2,5,4)],P,shine,emit=.24,orient=False)
            return
        def arc(t):
            a=2*pi*t
            r=.064+.201*t
            return np.array([r*sin(a),r*cos(a)-.054,.29+.47*r])
        pts=np.linspace(0,3.63,83)
        for i,t in enumerate(pts[:-1]):
            p0,p1=arc(t),arc(pts[i+1])
            d=norm(np.cross(p1-p0,[0,0,1]))*.041
            v=[p0-d,p0+[0,0,.19],p0+d,p1-d,p1+[0,0,.19],p1+d]
            b.poly(v,[(0,1,4,3),(1,2,5,4)],P,shine,emit=.56,orient=False)
def seal(p,scale):
    with b.at(p,k=scale):
        for s in signs:
            with mirror(s):
                path([(0,-.874,0,.105),(.518,.111,0,.119),(0,.724,0,.094)],brass,5,P)
        gem((0,0,-.157),(.479,.738,.314),deep,n=6)
        gem((0,-.007,.098),(.23,.466,.191),lime,1.26)
def sculpt():
    # The last three fingers are curling into the palm, the index is reaching for the clay.
    wrist=[(-.89,.416,.247,.043,.01),(-.673,.489,.26,.046,.029),(-.28,.427,.249,.025,0),(-.026,.308,.268),(0,.269,.263)]
    vessel(wrist,[slip,cream,slip,clay],61,2,10,width=.022)
    for i in range(4):
        x=(i-1.5)*.227+.045
        h=(1.078,1.104,.969,.784)[i]
        curl=[.06,.287,.424,.484][i]
        dx=(i-1.5)*.101
        with b.at((x,-.741+.048*max(i-1,0),.042),k=(1,h,1)):
            path([(0,0,0,.125),(dx*.32,-.207,.026,.115),(dx*.74,-.46,.061,.102),(dx*.83,-.494,.071,.111),(dx,-.701+.33*curl,curl*.53+.06,.092),(dx,-.744+.33*curl,curl*.65+.07,.098),(dx*1.07,-.955+.566*curl,curl+.084,.079),(dx,-.997+.566*curl,curl+.126,.048)],cream,8,C)
            bead((dx*.81,-.471,.054),.108,slip,n=8)
            with b.at((dx,-.895+curl*.52,curl+.014),(19+curl*55,0,0)):
                bead(O,(.063,.09,.022),slip,n=7)
            with b.detail():
                rod((dx*.51,-.358,.135),(dx*.87,-.354,.135),.014,honey,n=5,e=.44)
    path([(-.241,-.146,.063,.162),(-.439,-.316,.131,.143),(-.601,-.527,.269,.133),(-.652,-.666,.412,.11),(-.598,-.757,.56,.088),(-.54,-.768,.594,.041)],cream,9,C)
    bead((-.591,-.556,.277),.131,slip,n=8)
    path([(-.366,-.303,.138,.124),(-.253,-.482,.191,.119),(-.142,-.688,.211,.039)],slip,7,C)
    path([(-.29,-.759,.221,.026),(-.071,-.686,.262,.021),(.264,-.562,.237,.024),(.439,-.413,.12,.009)],clay,5,C)
def pound():
    vessel([(-1.578,.681,.475,.004,-.101),(-1.307,.898,.57,0,-.114),(-.761,.917,.647,0,-.097),(-.174,.671,.551),(.069,.584,.49)],[oxide,clay,fire,clay],4,5,width=.055)
    for i in range(4):
        x=(i-1.5)*.467
        with b.at((x,-.599+.092*abs(i-1.19),.389),(8,0,(i-1.5)*2.7)):
            shell([(-1.109,.134,.259,0,-.203),(-1.019,.215,.389,0,-.171),(-.82,.231,.434,0,-.133),(-.259,.226,.318,0,.043),(-.12,.171,.219,0,.037)],[fire,clay,slip,clay],8,C,.42)
            box((0,-.64,.379-.017*i),(.361,.447,.134),clay,.064,C)
            path([(-.196,-.41,.378,.031),(.074,-.493,.453,.039),(.19,-.621,.417,.013)],aqua if i%2 else honey,5,P,.65)
    path([(-.493,-.168,.16,.315),(-.812,-.389,.36,.309),(-.789,-.651,.69,.273),(-.548,-.787,.879,.257),(-.077,-.826,.932,.221),(.036,-.82,.911,.166)],clay,9,C)
    box((-.129,-.819,1.123),(.336,.287,.09),slip,.043,C)
    with b.at((0,-.86,-.703),(0,180,0)):
        whorl(O,.439,.448,-27,oxide,honey)
def first():
    start('first')
    with part('body',(0,2.606,0)):
        vessel([(2.72,.938,.62),(3.052,1.22,.804),(3.664,1.026,.706),(4.18,1.164,.787),(5.188,1.801,1.126),(5.766,1.914,1.148),(6.001,1.721,.959),(6.174,.951,.626)],[fire,clay,fire,clay,clay,slip,clay],17,9,16,width=.068)
        shell([(3.276,1.257,.857),(3.361,1.321,.898),(3.634,1.309,.894),(3.744,1.216,.843)],[brass,brick,slip],14,C,.65)
        for i in range(14):
            with b.at(r=(0,i*360/14,0)):
                with b.detail():
                    gem((0,3.488,1.18 if i%7 in (2,5) else .907),(.068,.108,.05),brass)
        # Broad collar, with the broken diamond carried by the statues in the kiln.
        shell([(5.744,1.944,1.164),(5.849,1.98,1.194),(6.019,1.807,1.065),(6.214,1.201,.809)],[deep,pool,sea],16,C,.69)
        for s in signs:
            with mirror(s):
                joint((2.244,5.645,0),(.666,.375,.364))
                path([(.235,4.111,.809,.135),(.91,5.037,1.013,.164),(1.232,5.862,.953,.199),(1.26,6.037,.856,.157)],sea,7,C)
                path([(.302,4.145,.956,.046),(.926,5.021,1.18,.06),(1.299,5.863,1.107,.055)],aqua,6,P,.41)
                path([(.079,4.126,-.813,.091),(1.245,5.413,-.869,.126),(1.356,5.893,-.873,.16)],deep,7,C)
        for s in signs:
            with mirror(s):
                path([(.508,5.073,.934,.123),(.584,5.17,1.152,.132),(.588,5.178,1.218,.12)],deep,6,C)
        with b.at((0,5.022,.986)):
            b.extr([(-.483,.15),(0,-.802),(.483,.15),(0,.696)],.372,C,deep)
        seal((0,5.022,1.196),1.131)
        with b.at((0,5.128,-1.206),(0,180,0)):
            disk((0,0,-.121),.58,.252,brick,14)
            whorl(O,.535,.628,-19,fire,honey)
        joint((0,6.296,.194),(.431,.354,.407))
        with b.far():
            shell([(2.779,.938,.66),(3.584,1.185,.856),(4.015,1.093,.796),(5.647,1.967,1.17),(6.201,1.314,.886)],[fire,clay,clay,sea],10,C,.699)
            shell([(3.269,1.344,.956),(3.711,1.361,.961)],brick,9)
            for s in signs:
                joint((2.244*s,5.645,0),(.666,.39,.369))
                rod((.167*s,4.104,.875),(1.28*s,5.941,1.043),.149,pool,n=5)
            gem((0,5.011,1.189),(.45,.808,.226),deep)
            gem((0,5.011,1.423),(.227,.511,.165),lime,1.32)
            joint((0,6.296,.194),(.431,.354,.407))
    with part('head',(0,6.293,.227)):
        with b.at((0,6.3,.288),(9,0,6),(1,.949,1)):
            vessel([(.096,.31,.343,0,.083),(.193,.529,.491,0,.081),(.787,.741,.6), (1.264,.726,.614),(1.364,.592,.511)],[clay,slip,slip,clay],9,3,12,.62,.035)
            # Broad blank oval, the abandoned clay rising in the two thumb marks.
            with b.at((0,.755,.553),(90,0,0)):
                shell([(-.308,.476,.556),(-.147,.624,.687),(.029,.612,.661),(.114,.532,.57)],[slip,cream,cream],18,C,.83)
            path([(-.467,1.126,.674,.034),(-.446,.876,.696,.023),(-.493,.714,.673,.028),(-.479,.39,.617,.012)],pool,6,P,.37)
            bead((-.48,.379,.625),(.036,.064,.04),aqua,.51,7)
            whorl((-.144,.826,.669),.235,.429,-21,clay,slip)
            whorl((.233,.529,.669),.133,.226,-29,slip,cream)
            with b.at((0,1.224,0),(-7,0,-6)):
                band(.045,.837,.186,deep,14)
                trim(.14,.864,.081,honey,14)
                for i in range(12):
                    h=[.413,.226,.319,.233,.332,.189,.287,.305,.179,.344,.199,.273][i]
                    with b.at(r=(0,30*i,0)):
                        with b.at((0,.153+h/2,.697),(11 if i!=4 else 28,0,5*(i%3-1))):
                            box(O,(.369,h,.343),[fire,brick,clay][i%3],.043,C,t=1.043)
                            box((0,h*.5-.03,0),(.375,.073,.37),slip,.022,C)
                            gem((0,-.012,.18),(.056,h*.346,.017),honey,.56)
        with b.far():
            shell([(6.389,.364,.413,0,.419),(7.313,.75,.785,0,.507),(7.643,.686,.723,0,.403)],cream,8,C,.72)
            for x,y in [(-.193,7.073),(.206,6.901)]:gem((x,y,1.166),(.17,.291,.084),clay)
            for i in range(9):
                with b.at((0,7.69,.503),(0,40*i,0)):
                    box((0,0,.645),(.442,.426+.16*(i%2),.345),fire)
    for s in signs:
        with part(split_leg(s),(s*.804,2.525,0)),mirror(s),b.at((.804,0,0),(0,9,0)):
            vessel([(0,.645,.996,0,.214),(.138,.682,1.047,0,.202),(.525,.672,.991,0,.199),(.697,.553,.704,0,.027),(.792,.493,.628)],[brick,fire,clay,slip],s+11,5,12,.5)
            vessel([(.693,.584,.603),(.83,.644,.677),(1.299,.559,.583),(1.699,.471,.513),(2.139,.563,.561),(2.282,.511,.527)],[clay,clay,fire,clay,slip],3+s,5,width=.049)
            for i in (-1,0,1):
                box((i*.395,.298,1.088-.103*abs(i)),(.388,.456,.474),slip,.083,C,t=.89)
            for y,w,h,c in [(.761,.706,.144,brick),(.867,.688,.087,brass),(1.854,.581,.133,sea),(2.194,.603,.129,brick)]:
                trim(y,w,h,c)
            with b.at((0,1.533,.551),(0,0,45)):
                box(O,(.63,.63,.21),deep,.072,C)
                box((0,0,.119),(.446,.446,.139),pool,.061,C)
                box((0,0,.193),(.214,.214,.073),brass,.033,C)
            joint((0,2.501,0),(.419,.396,.432))
            with b.far():
                shell([(0,.686,1.112,0,.257),(.615,.692,1.096,0,.238),(.816,.586,.64),(2.304,.554,.563)],[fire,brick,clay],8,C,.53)
                joint((0,2.501,0),(.42,.411,.42))
                gem((0,1.523,.518),(.425,.454,.116),pool)
        with part(split_arm(s),(s*2.926,5.645,0)),mirror(s),b.at((2.926,5.645,0),k=(1,.864 if s>0 else 1,1)):
            vessel([(-1.763,.389,.421),(-1.524,.471,.526),(-.881,.482,.573),(-.439,.613,.685),(.194,.631,.709),(.492,.476,.527),(.583,.302,.339)],[fire,clay,clay,fire,clay,slip],27+s,5)
            shell([(-.36,.671,.735),(-.239,.723,.814),(.24,.706,.789),(.393,.609,.725)],[brass,brick,clay],12,C,.73)
            with b.at((.674,0,0),(0,90,0)):
                disk(O,.436,.117,sea,10)
                gem((0,0,.086),(.227,.37,.118),honey,.68)
            for i in range(9):
                with b.at(r=(0,i*40,0)):
                    z=.819 if i==0 else .778
                    h=[.436,.248,.594,.373,.282,.453,.166,.334,.217][i]
                    path([(0,-.274,z-.07,.046),(.052,-.338,z-.009,.05),(.05,-.291-h*.799,z-.021,.024)],pool,6,P,.24)
                    bead((.05,-.291-h*.799,z-.021),(.047,.072,.041),aqua,.48,6)
            trim(-1.314,.622,.176,sea)
            trim(-1.591,.563,.106,brick)
            joint((0,-1.794,.03),(.357,.292,.371))
            with b.at((0,-1.862,.031),(-11,0,0),1 if s<0 else .729):
                vessel([(-1.992,.562,.529,.229),(-1.816,.667,.66,.208),(-1.117,.779,.72,.157),(-.46,.699,.659,.064),(-.149,.46,.452)],[clay,fire,clay,slip],44+s,5,width=.052)
                for y,r,h,c in [(-1.818,.73,.331,brick),(-1.647,.749,.109,brass),(-1.982,.684,.107,sea)]:
                    with b.at((.218,0,0)):trim(y,r,h,c)
                with b.at((.242,-1.997,0),(0,23 if s>0 else 0,0),k=1 if s<0 else 1.35):
                    if s<0:pound()
                    else:sculpt()
            with b.far():
                shell([(-1.713,.427,.413),(-.371,.708,.789),(.453,.641,.664)],[clay,brick],8,C,.729)
                joint((0,-1.794,.03),(.357,.292,.371))
                h=3.821 if s<0 else 3.255
                rod((.19,-h,.379),(0,-1.921,0),.735,clay,.518,7)
                if s<0:
                    box((.237,-4.524,.565),(1.883,1.623,1.37),fire,.171,C)
                    for i in range(4):box((-.46+.459*i,-4.913,1.195),(.386,.743,.457),slip)
                else:
                    box((.232,-3.733,.464),(1.027,1.09,.603),cream)
                    for i in range(4):rod((i*.263-.187,-4.13,.494),(i*.327-.29,-4.903+i*.191,.744),.134,cream,.088,5)
                    rod((-.146,-3.52,.531),(-.457,-3.969,1.055),.184,cream,.11,5)
    finish()
    with b.far():
        rod((0,2.584,0),(0,6.096,0),1.051,clay,1.946,8)
        gem((0,5.091,1.786),(.424,.796,.294),lime,1.24)
        for s in signs:
            rod((.21*s,4.234,1.343),(s*1.382,5.884,1.334),.167,sea,n=4)
            gem((2.167*s,5.615,0),(.451,.351,.355),lime,1.27)
            box((2.926*s,5.632,0),(1.438,.782,1.376),brick)
            box((s*.804,.34,1.063),(1.079,.487,.516),slip)
        box((0,6.976,.384),(1.39,1.344,1.351),cream)
        box((0,7.706,.384),(1.769,.526,1.617),fire)
        for s in signs:
            box((.804*s,.388,.209),(1.363,.776,2.154),fire)
            rod((.804*s,.45,0),(.804*s,2.998,0),.554,clay)
            rod((2.926*s,6.09,0),(3.11*s,1.7 if s>0 else 1.29,.423),.636,clay)
            box((3.126*s,1.92 if s>0 else 1.229,.479),((1.966 if s<0 else 1.014),1.687,1.508),fire if s<0 else cream)
    export(b,'all')

def pose(name,which,u=1.):
    dog=name=='digger'
    piv=pivots[name]
    hip=np.array(piv['body'])
    move=np.zeros(3)
    tilt=0
    if which=='strike':tilt=30*u
    if which=='sweep':tilt=6*u
    if which=='leap':tilt=-13*u;move[1]=1.82*u
    if which=='crouch':tilt=9*u;move[1]=-.58*u
    R=rot(tilt)
    out={}
    for k,p in piv.items():
        mat=R
        q=hip+move+R@(p-hip)
        s=1 if k.endswith('_l') or k.endswith('l') else -1
        if k.startswith('leg'):
            if dog:
                front=k.startswith('leg_f')
                a=0
                if which=='leap':a=(-61+s*6 if front else 48+s*7)*u
                if which=='crouch':a=(-41 if front else 41)*u
                mat=rot(a)
                if which=='crouch':q[1]=-np.min(meshes[name,k]@mat[1])
            else:q=p;mat=np.eye(3)
        if k=='tail':mat=R@rot(-22*u if which=='leap' else 0)
        if k=='head':mat=R@rot(0 if dog else -tilt*.47)
        if k.startswith('arm'):
            if which=='raised':mat=R@rot(-164*u,0,s*7*u)
            if which=='sweep':mat=R@rot(-96*u,( -s*26 if s<0 else 58)*u)
            if which=='strike':mat=R@rot((-43 if name=='foreman' else -46)*u)
        out[k]=(np.array(q),mat)
    return out

def check(name):
    from mathutils.bvhtree import BVHTree
    for mode in (['rest','crouch','leap'] if name=='digger' else ['rest','raised','sweep','strike']):
        for u in ([1.] if mode=='rest' else (np.linspace(.1,1,10) if 'motion' in args else [.5,1.])):
            trees={};bottom={}
            for k,(q,R) in pose(name,mode,u).items():
                v=meshes[name,k].reshape(-1,3)@R.T+q
                bottom[k]=round(float(v[:,1].min()),3)
                v=solid[name,k].reshape(-1,3)@R.T+q
                trees[k]=BVHTree.FromPolygons(v.tolist(),np.arange(len(v)).reshape(-1,3).tolist(),all_triangles=True)
            hits={}
            for a,c in itertools.combinations(trees,2):
                d=trees[a].overlap(trees[c])
                if d:
                    hits[a,c]=len(d)
                    q,m=pose(name,mode,u)[c]
                    pts=solid[name,c][[j for i,j in d]]@m.T+q
                    print('contact',a,c,pts.mean((0,1)).round(2))
            if u==1 or hits:print('pose',mode,u,bottom,hits,flush=True)

def audit():
    """Inspect actual GLB buffers, including the separate detail and distance nodes."""
    for name,parts in pivots.items():
        near,details,distant=np.sum([totals['fo_'+name+'_'+tag] for tag in parts],axis=0)
        proxy=totals['fo_'+name+'_all']
        assert 16000<=near<=near+details<=24000
        assert proxy[0]==distant and sum(proxy)<=1500
    for filename,expect in totals.items():
        with open(os.path.join(GAME,'models',filename+'.glb'),'rb') as file:
            buf=file.read()
        assert struct.unpack_from('<4sII',buf)==(b'glTF',2,len(buf))
        h=struct.unpack_from('<I',buf,12)[0]
        gltf=json.loads(buf[20:20+h])
        def read(idx):
            a=gltf['accessors'][idx]
            v=gltf['bufferViews'][a['bufferView']]
            dt={5126:'<f4',5125:'<u4',5121:'u1'}[a['componentType']]
            offset=28+h+v['byteOffset']
            length=v['byteLength']
            return np.frombuffer(buf[offset:offset+length],dt).reshape(a['count'],-1)
        measured=dict(mesh=0,det=0,far=0)
        for obj in gltf['nodes']:
            assert set(obj)=={'name','mesh'} and 'skins' not in gltf
            for prim in gltf['meshes'][obj['mesh']]['primitives']:
                idx=read(prim['indices']).reshape(-1,3)
                att={k:read(j) for k,j in prim['attributes'].items()}
                assert all(np.isfinite(a).all() for a in att.values())
                assert np.linalg.norm(att['NORMAL'],axis=1).min()>.98,filename
                assert att['TEXCOORD_1'][:,1].max()<=2.4
                xyz=att['POSITION'][idx]
                area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)
                assert area.min()>1.e-9,(filename,area.min())
                measured[obj['name']]+=len(idx)
        assert tuple(measured.values())==expect and measured['far']>0
    print('CHECKED',len(totals),'rigid models',flush=True)

def review():
    import bpy
    from mathutils import Vector,Matrix
    old=sys.argv;sys.argv=['preview.py','--']
    env=runpy.run_path(os.path.join(H,'preview.py'))
    sys.argv=old
    sc=env['S'];out=env['OUT']
    sc.render.use_persistent_data=True;sc.render.threads=10;sc.cycles.samples=2;sc.cycles.max_bounces=2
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
                for sl in o.material_slots:sl.material=materials[key]
                objects[name,tag]=o
        return objects[name,lod]
    def obj(data):
        o=bpy.data.objects.new('studio',data);sc.collection.objects.link(o);return o
    cam=obj(bpy.data.cameras.new('cam'));sc.camera=cam
    sc.world=bpy.data.worlds.new('studio');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes['Background']
    key=obj(bpy.data.lights.new('key','SUN'));key.rotation_euler=(.91,0,-.72);key.data.angle=.16
    rim=obj(bpy.data.lights.new('rim','SUN'));rim.rotation_euler=(-1.26,0,-.76);rim.data.color=(.65,.88,1);rim.data.angle=.21
    bpy.ops.mesh.primitive_plane_add(size=440,location=(0,0,-.006))
    g=bpy.context.object;gm=bpy.data.materials.new('floor');gm.use_nodes=True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.092,.133,.19,1);g.data.materials.append(gm)
    T=np.array([[1,0,0],[0,0,-1],[0,1,0]])
    def place(name,x,ang,mode='rest',lod='full'):
        U=rot(0,ang)
        parts=pose(name,mode) if lod=='full' else {'all':(np.zeros(3),np.eye(3))}
        for k,(p,R) in parts.items():
            nm='fo_'+name+'_'+k
            mesh=get(nm,'far' if lod=='far' else 'mesh')
            for o in [mesh]+([objects[nm,'det']] if (nm,'det') in objects else []):
                cp=o.copy();sc.collection.objects.link(cp)
                cp.hide_render=False;cp.name='actor'
                cp.matrix_world=Matrix.Translation(Vector(T@(U@p+[x,0,0])))@Matrix(T@U@R@T.T).to_4x4()
    def post(x):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,0,.9))
        p=bpy.context.object;p.scale=(.18,.18,1.8);p.name='actor'
    def snap(file,eye,target,width,w,h,ortho=False,night=False):
        bg.inputs[0].default_value=(.034,.062,.155,1) if night else (.45,.59,.88,1)
        bg.inputs[1].default_value=.32 if night else .71
        key.data.energy=.34 if night else 3.6;key.data.color=(.59,.71,1) if night else (1,.885,.71)
        rim.data.energy=.78 if night else 2.65
        sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=65 if 'quick' in args else 100
        cam.data.type='ORTHO' if ortho else 'PERSP'
        cam.data.ortho_scale=width;cam.data.lens=36*(Vector(target)-Vector(eye)).length/width
        cam.location=eye;cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.join(out,file+'.png')
        bpy.ops.render.render(write_still=True)
        for o in list(sc.objects):
            if o.name.startswith('actor'):bpy.data.objects.remove(o,do_unlink=True)
    for name in pivots:
        dog=name=='digger'
        if 'turn' in args or 'review' in args or ('retouch' in args and not dog):
            for i,(a,c) in enumerate([(0,-48 if dog else -32),(-92,156)]):
                d=10 if dog else 9.14
                place(name,-d*.5,a);place(name,d*.5,c)
                snap(name+('_reverse' if i else '_study'),(0,-31,6.1),(0,0,3.16 if dog else (4 if name=='first' else 3.57)),d*2,1700,round(1700*9/(2*d)),True)
        if 'play' in args or 'review' in args or 'retouch' in args:
            modes=['rest','crouch','leap'] if dog else ['rest','raised','sweep','strike']
            for mode in modes:
                if dog and 'retouch' in args and mode!='crouch':continue
                for dist in (5,10,25):
                    angle=(-35 if dog else -16) if mode=='rest' else (-64 if dog else (-23 if mode=='sweep' else -14 if mode=='raised' else -42))
                    place(name,0,angle,mode)
                    post((5.8 if mode=='crouch' else -4.9) if dog else (4.75 if mode=='strike' or (name=='first' and mode=='rest') else -4.34))
                    mid=5.43 if mode=='raised' else 3.73
                    if dog:mid={'rest':3,'crouch':2.8,'leap':4.3}[mode]
                    # Camera distance to the nearest plane of the boss, to avoid
                    # putting the camera inside a paw during the leap.
                    pts=np.concatenate([(meshes[name,k].reshape(-1,3)@R.T+p)@rot(0,angle).T
                                        for k,(p,R) in pose(name,mode).items()])
                    depth=dist+float(pts[:,2].max())
                    eye=(0,-depth,1.8)
                    target=(0,0,mid)
                    theta=np.arctan2(mid-1.8,depth)
                    Z=depth-pts[:,2]
                    Y=pts[:,1]-1.8
                    D=Z*cos(theta)+Y*sin(theta)
                    proj=max(np.max(abs(pts[:,0])/D),np.max(abs(Y*cos(theta)-Z*sin(theta))/D)*560/480,(6.29 if mode=='crouch' else 5.16)/depth if dog else 5.08/depth)
                    width=max(1.085*dist,proj*2.14*np.hypot(depth,mid-1.8))
                    snap('%s_%s_%02dm'%(name,mode,dist),eye,target,width,560,480)
    for mode in ('hero','night','all','far'):
        if mode in args or 'review' in args:
            for name,x,a in [('foreman',-8.53,22),('digger',-.53,-54),('first',8.42,-21)]:
                if name in pivots:place(name,x,a,lod=mode if mode in ('all','far') else 'full')
            post(-5.01)
            sc.cycles.samples=6 if mode=='hero' else 2
            snap('masters_'+mode,(0,-42,8),(0,0,3.86),26.6,2500 if mode=='hero' else 1690,909 if mode=='hero' else 622,True,mode=='night')

if __name__=='__main__':
    for build in (foreman,digger,first):
        if not set(args)&{'foreman','first','digger'} or build.__name__ in args:
            build()
            check(who)
    audit()
    if set(args)&{'night','hero','all','far','turn','play','review','retouch'}:review()

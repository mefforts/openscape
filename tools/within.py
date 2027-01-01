"""The vigil of the ash kings. Overlay at castle_hall's local origin, Y up."""
import os
import sys
from math import sin, cos, pi, atan2, degrees, hypot
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import B, coarse, hexc, norm
from castlefront import (slab, strip, sweep, arch, hoop, block, pick, beam,
                         wedges, king, finial, course, stain, chain)
from visage import skin

S = (-1,1)
CUT, ROCK, MET, WOOD = 'flagstone','castle','brushed','planks'
LIGHT, FACE, DUST, SHADE = 'c6b9a2','ae9e89','82776b','504943'
BRASS, GOLD, IRON, OAK = 'a07a51','c7a36e','373337','603f30'
SLATE, EDGE, BLACK = '393942','59565a','23232b'


def relief(b, points, z, peak, c, layer=CUT):
    """A shallow chisel cut with a ridgeline, set into a backing."""
    p=np.array(points)
    if np.cross(np.r_[p[1]-p[0],0],np.r_[p[2]-p[1],0])[2]<0:
        p=p[::-1]
    a=np.column_stack((p,np.full(len(p),z)))
    b.tri([[u,v,peak] for u,v in zip(a,np.roll(a,-1,axis=0))],None,None,layer,c)


def leaf(b,x,y,dx,dy,w,z,d,c,layer=CUT):
    a=np.array([x,y])
    u=np.array([dx,dy])
    v=norm(u[::-1]*[-1,1])*w
    relief(b,[a,a+.48*u-v,a+u,a+.48*u+v],z,(*(a+.43*u),d),c,layer)


def rings(b,rows,c,n=12,layer=CUT,smooth=False,cap=True):
    """Level sections for sculpted parts whose centrelines lean or turn."""
    a=np.arange(n)*2*pi/n
    v=np.array([np.stack((x+rx*np.sin(a),0*a+y,z+rz*np.cos(a)),1)
                for y,x,z,rx,rz in rows])
    skin(b,v,layer,c,wrap=True,flat=not smooth)
    if cap:
        b.tri([[q[0],q[i],q[i+1]] for q in (v[0,::-1],v[-1])
               for i in range(1,n-1)],None,None,layer,c)


def mask(b,i):
    # The origin is level with the brow. Long split beards, hollow eyes.
    c=pick(b,('918172','776961','887972','a08c77'))
    rings(b,[(-.113,0,.028,.065,.064),(-.031,0,.03,.119,.095),
             (.068,0,.018,.133,.106),(.109,0,0,.121,.103)],c,8)
    block(b,0,.015,.197,.044,.139,BLACK,.088,0)
    for s in S:
        leaf(b,s*.006,.034,s*.122,.027,.027,.077,.164,LIGHT)
        leaf(b,s*.013,-.047,s*.059,-.127-(i%3)*.016,.049,.042,.153,DUST)
        leaf(b,s*.003,-.034,s*.099,-.05,.027,.067,.157,c)
    relief(b,[(-.031,-.036),(.031,-.036),(.018,.056),(-.018,.056)],
           .109,(0,-.028,.192),LIGHT)
    # Three peaks and a turned lower lip.
    rings(b,[(.058,0,.022,.14,.13),(.102,0,.022,.153,.14)],BRASS,8,MET)
    for k in (-1,0,1):
        with b.at((0,0,.022),(0,50*k,0)):
            slab(b,[(-.057,.086),(.056,.086),(0,.21-.046*abs(k)+.007*(i%4))],
                 .058,.145,GOLD,MET,bevel=.012)


def shroud(b):
    # A broad stole falling over the arm, then pooling on the dais.
    rows=[(.92,.04,.36),(.96,.32,.45),(1.22,.401,.72),(1.52,.32,.55),
          (1.62,.29,.59),(1.601,.19,.61),(1.614,-.09,.55),(1.612,-.38,.55),
          (1.55,-.44,.76),(1.37,-.463,.81),(1.09,-.49,.92),(.7,-.548,1.013),
          (.34,-.59,.75),(.205,-.63,.8),(.15,-.66,.81),(.107,-.685,.82),
          (.055,-.7,.83),(.047,-.77,.86),(.03,-.91,.9)]
    first=len(b.k['s'])
    v=[]
    for j,(y,x,w) in enumerate(rows):
        t=j/(len(rows)-1)
        q=[]
        for u in np.linspace(-1,1,35):
            f=.061*sin(u*11+2*t)+.022*cos(19*u-t*6)+.009*sin(29*u+4*t)
            q.append((1.02-x-f*min(1,abs(j-6)/3),y+f*(max(0,1-abs(j-6)/4)+.24)
                      +.053*u*sin(pi*t),.26+.15*t+u*w*.76+.023*sin(9*t+u)))
        v.append(q)
    v=np.array(v)
    v[-2:,:,1]=np.maximum(.025,v[-2:,:,1])
    # Width crossed into the drop gives the outside normal.

    # The lining follows the broad turn of the arm. Offsetting by each
    # wrinkle's own normal would pinch the lining through the outer cloth.
    spine=v.mean(axis=1)
    lining=norm(np.cross([0.,0.,1.],np.gradient(spine,axis=0)))
    other=v-.031*lining[:,None]
    for i in range(len(v)-1):
        skin(b,v[i:i+2],'fabric',('b08a5e' if i in (12,15) else '792d32'))
    skin(b,other[:,::-1],'fabric','53232c')
    for a,d in ((v,other),(v[::-1,::-1],other[::-1,::-1]),
                (v.transpose(1,0,2)[::-1],other.transpose(1,0,2)[::-1]),
                (v.transpose(1,0,2)[:,::-1],other.transpose(1,0,2)[:,::-1])):
        skin(b,np.array([d[0],a[0]]),'fabric','9b7048',flat=True)
    for piece in b.k['s'][first:]:
        p=piece['p']
        normal=norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
        bad=(normal[:,None]*piece['n']).sum(2).min(1)<.13
        piece['n'][bad]=normal[bad,None]


def ash_leaf(b,x,y,s,j):
    with b.at((x,y,0),(0,0,(-16+3*j)*s,),(s,1,1)):
        p=[(-.014,-.025),(.076,.121),(.079,.201),(.044,.311),
           (.047,.422),(-.067,.294),(-.089,.176),(-.07,.08)]
        relief(b,p,-.315,(.012,.174,-.172),pick(b,(BRASS,'ad875c','926b49')),MET)


def throne(b):
    b.box((0,.42,-.013),(2.73,.89,1.96),CUT,SLATE,.11)
    b.box((0,.104,-.016),(2.94,.23,2.11),CUT,EDGE,.082)
    b.box((0,.827,.017),(2.8,.226,2.03),CUT,'49474d',.081)
    b.colbox((0,.45,0),(2.73,.90,1.96))
    # Jagged crown of a single block, hollowed for the sitter.
    slab(b,[(-1.51,.18),(1.51,.18),(1.51,4.74),(.84,5.73),
            (0,6.43),(-.84,5.73),(-1.51,4.74)],-1.045,-.336,SLATE,bevel=.104)
    b.colbox((0,2.98,-.70),(2.9,5.7,.73))
    p=arch(.814,4.12,1.58,7,.87,.88)
    slab(b,p,-.42,-.303,BLACK)
    strip(b,p,.125,-.39,-.173,EDGE,.042)
    strip(b,arch(.702,4.12,1.376,7,.87,.88),.041,-.35,-.255,BRASS,.01,MET)
    # Cast shadow of a bare ash tree on the back rest.
    strip(b,[(0,.92),(-.065,1.88),(.024,2.85),(0,4.77)],.094,-.324,-.234,EDGE,.029)
    leaf(b,0,4.29,0,.902,.102,-.307,-.136,GOLD,MET)
    for s in S:
        for j in range(5):
            y=1.61+.55*j
            strip(b,[(0,y),(s*.38,y+.31),(s*.56,y+.8)],.046,-.32,-.245,BRASS,.014,MET)
            ash_leaf(b,s*.213,y+.149,s,j)
            leaf(b,s*.422,y+.405,s*.222,.146,.064,-.311,-.201,BRASS,MET)
        for k in range(2):
            x=s*(1.01+.332*k)
            h=5.34-.51*k
            block(b,x,h/2,.359,h,-.151,'49474d',-.49,.047)
            for j in range(10):
                with b.at((x,1.55-k*.205+j*(h-1.65+.205*k)/9,-.164),
                          (0,s*(k*8-4),0),(.965,.935-.067*k,1)):
                    mask(b,10*k+j)
            slab(b,[(x-.175,h-.032),(x+.175,h-.032),(x,h+.57)],-.49,-.117,EDGE,bevel=.039)
        strip(b,[(0,6.32),(s*.747,5.69),(s*1.47,4.67)],.155,-.53,-.243,EDGE,.037)
        # Curved arm rails end in polished animal heads.
        with b.at((s*1.067,0,0),(0,0,0),(s,1,1)):
            b.colbox((0,1.21,.263),(.61,.71,1.48))
            b.box((0,1.13,.17),(.694,.82,1.51),CUT,SLATE,.093)
            b.box((0,1.449,.232),(.678,.274,1.634),CUT,EDGE,.102)
            rings(b,[(.65,0,.901,.145,.14),(1.17,0,.971,.267,.18),
                     (1.39,0,.952,.353,.27),(1.54,0,.968,.31,.218),
                     (1.588,0,.95,.217,.149)],'696261',12,smooth=True)
            for a in S:
                leaf(b,a*.02,1.303,a*.294,.15,.105,1.058,1.294,'897a69')
                leaf(b,a*.081,1.188,a*.121,-.396,.099,.98,1.201,EDGE)
                leaf(b,a*.06,1.263,a*.195,.026,.041,1.102,1.249,BLACK)
            rings(b,[(.943,0,1.262,.018,.019),(1.167,0,1.258,.113,.146),
                     (1.364,0,1.11,.121,.189)],'938271',8)
    for i in range(-3,4):
        with b.at((i*.24,.41,.94),k=.57):
            strip(b,arch(.19,.054,.272,4,-.28),.069,-.05,.081,EDGE,.015)
    block(b,0,.692,2.534,.055,1.017,BRASS,.913,.012,MET)
    shroud(b)
    b.mark('warm',(-1.83,2.953,1.994))


def knight(b,side):
    # In the old effigy's own coordinates. A pleated funerary cope surrounds
    # the feet and trains up behind the two tiers of shoulder armour.
    b.box((0,.344,0),(2.26,.763,2.26),ROCK,SHADE,.091)
    b.box((0,.667,0),(2.32,.161,2.32),CUT,FACE,.05)
    b.box((0,.962,0),(1.86,.536,1.86),CUT,DUST,.082)
    b.box((0,1.185,0),(1.988,.135,1.988),CUT,LIGHT,.034)
    def mantle(y,r,d,amp,t):
        a=np.arange(84)*pi/42
        f=np.sin(a*12+1.35*np.sin(a*3+t)+2.8*t)+.38*np.sin(a*24+5*t)
        v=1+amp*f
        return np.stack((r*v*np.sin(a), y+.058*np.cos(a*6+t*4)+
                         .055*t*np.cos(a*2),d*v*np.cos(a)+.02),axis=1)
    v=np.array([mantle(*row) for row in [
        (1.175,.91,.844,.102,0),(1.265,.926,.842,.103,.05),
        (1.365,.897,.827,.107,.08),(1.55,.835,.792,.112,.15),
        (2.16,.739,.686,.113,.34),(2.75,.67,.627,.095,.52),
        (3.24,.615,.568,.082,.61),(3.73,.745,.55,.091,.84),
        (4.116,.69,.53,.05,.96),(4.29,.401,.401,.01,1.)]])
    skin(b,v[:2],CUT,'766959',wrap=True)
    skin(b,v[1:3],CUT,FACE,wrap=True)
    skin(b,v[2:],CUT,'635e5e',wrap=True)
    rings(b,[(3.04,0,.17,.53,.499),(3.39,0,.203,.574,.508),
             (3.887,0,.183,.721,.573),(4.116,0,.148,.613,.498),
             (4.25,0,.104,.452,.421)],DUST,16)
    for s in S:
        with b.at(k=(s,1,1)):
            # Plate, bevel and lip on each overlapping lame.
            for j in range(3):
                x=.51+.074*j
                y=4.013-j*.188
                rings(b,[(y-.124,x+.09,.117,.357,.453),
                         (y-.077,x+.08,.116,.37,.451),
                         (y+.109,x,.082,.346,.413),
                         (y+.297,x-.11,.058,.216,.30)],
                         ('aba08c','918473','776c62')[j],12)
                rings(b,[(y-.151,x+.098,.117,.36,.446),
                         (y-.101,x+.088,.117,.379,.47),
                         (y-.08,x+.08,.117,.377,.458)],LIGHT,12,cap=False)
            b.loft([((.66,3.686,.21),.265,.289),((.68,3.257,.35),.247,.247),
                    ((.451,3.078,.672),.222,.211),((.185,3.154,.903),.155,.177)],
                    CUT,DUST,10,False)
            for j in range(3):
                x=.438-.111*j
                b.loft([((x+.136,3.106,.651+.091*j),.239,.227),
                        ((x,3.111,.787+.091*j),.21,.214),
                        ((x-.046,3.119,.822+.091*j),.185,.19)],
                        CUT,(FACE,'938571','796e62')[j],10,False)
            rings(b,[(2.928,.127,1.025,.154,.143),(3.116,.125,1.01,.183,.175),
                     (3.216,.147,.978,.14,.164)],FACE,9)
            for i in range(4):
                x=.042+.066*i
                b.loft([((x,3.182,1.058),.047,.065),((x,3.142,1.185-.015*i),.046,.049),
                        ((x-.013,2.991+.023*i,1.168-.015*i),.039,.041)],CUT,LIGHT,6,False)
            # Stole dipping in folds from the large ring clasps.
            for j in range(3):
                strip(b,[(.01,3.442+j*.126),(.281,3.581+j*.081),(.56,3.986)],
                      .088,.371,.803-.033*j,FACE,.034)
            hoop(b,.521,3.91,.138,.048,.425,.669,BRASS,MET,f=.01)
    # A ridged sword, point down, with down-curved quillons.
    with b.at((0,0,.945)):
        slab(b,[(-.161,2.844),(-.093,1.579),(0,1.207),(.093,1.579),(.161,2.844)],
             -.19,.093,FACE,bevel=.026)
        leaf(b,0,1.255,0,1.562,.105,.082,.171,LIGHT)
        block(b,0,3.09,.136,.878,.135,SHADE,-.032)
        strip(b,[(-.677,2.647),(-.542,2.813),(0,2.903),(.542,2.813),(.677,2.647)],
              .109,-.171,.205,BRASS,.031,MET)
        hoop(b,0,3.476,.127,.061,-.016,.163,BRASS,MET,f=.015)
    # A bowed, closed helm. The old hood is contained in its swept-back crest.
    with b.at((0,4.61,.149),(21,-side*6,0)):
        rings(b,[(-.521,0,.097,.328,.42),(-.32,0,.018,.421,.526),
                 (.29,0,-.012,.427,.51),(.55,0,-.018,.329,.421),
                 (.708,0,-.024,.114,.173)],'6f6861',16)
        rings(b,[(-.353,0,.158,.28,.436),(-.065,0,.102,.456,.556),
                 (.021,0,.083,.455,.549)],FACE,12)
        rings(b,[(.015,0,.066,.426,.519),(.144,0,.056,.443,.53)],BLACK,16)
        rings(b,[(.116,0,.035,.47,.594),(.182,0,.025,.482,.591),
                 (.271,0,-.016,.455,.521)],LIGHT,16)
        strip(b,[(0,-.365),(0,.214),(0,.65)],.076,.366,.668,FACE,.026)
        with b.at(r=(0,90,0)):
            strip(b,[(-.613,.202),(-.48,.493),(-.16,.75),(.226,.771),
                     (.467,.563),(.509,.202)],.096,-.056,.056,FACE,.016)
        for s in S:
            for j in range(3):
                x=.099+.073*j
                block(b,s*x,-.099,.029,.154,.666-.053*j,SHADE,.44,.005)
            with b.at((s*.359,0,-.014),(0,s*90,0)):
                hoop(b,0,0,.186,.079,-.057,.146,BRASS,MET,f=.014)
                for i in range(3):
                    leaf(b,-.13,.017,-.59+.124*i,.363+.197*i,.134,-.063,.125,FACE)


def taper(b,x,y,z,h,r=.052,wax=False):
    rings(b,[(y-.02,x,z,r*1.11,r*1.11),(y+h-.025,x,z,r,r),
             (y+h,x+.006,z,r*.765,r*.765)],pick(b,('ded0af','e7d4a7','bcab8d')),8,'plaster')
    b.loft([((x,y+h-.011,z),r*.33,r*.33),((x,y+h+.042,z),r*.68,r*.68),
            ((x+.028,y+h+.164,z),.002,.002)],'paint','ffb359',6,False,emit=2.35)
    if wax:
        for j in range(3):
            with b.at((x,y,z),(0,j*120+7,0)):
                f=h*b.r.uniform(.18,.86)
                rings(b,[(f,0,r,.014,.016),(f+.026,0,r,.026,.022),
                         (h-.034,0,r*.91,.018,.017)],'dac49c',5,'plaster')


def altar(b):
    # The wall plane is z=0 here. Keep the ancient ring and its broken sector open.
    with b.at((0,11.4,.0)):
        for r,w,z,d,c in [(3.21,.136,.105,.558,BRASS),(3.56,.231,.069,.477,SHADE),
                           (3.736,.102,.097,.535,FACE)]:
            hoop(b,0,0,r,w,z,d,c,MET if c==BRASS else CUT,48,.031)
        for i in range(32):
            with b.at(r=(0,0,i*11.25)):
                leaf(b,0,3.18,0,1.61 if i%4==0 else 1.04 if i%2==0 else .545,
                     .221,.091,.721,GOLD if i%4==0 else BRASS,MET)
                if i%2==0:
                    leaf(b,0,3.36,0,-.95,.144,.084,.463,BRASS,MET)
        # A dark boss with an eight-point compass recessed behind the old light.
        a=np.arange(48)*pi/24
        slab(b,list(zip(2.61*np.sin(a),2.61*np.cos(a))),.041,.183,'292830','basalt')
        hoop(b,0,0,2.261,.055,.152,.226,BRASS,MET,48,.014)
        hoop(b,0,0,.534,.122,.142,.305,GOLD,MET,32,.024)
        for j in range(24):
            with b.at(r=(0,0,j*15)):
                leaf(b,0,.53,0,(1.698 if j%6==0 else 1.142) if j%3==0 else .452,
                     .131 if j%3==0 else .056,.169,.338,BRASS,MET)
                if j%3:
                    leaf(b,0,2.253,0,-.368,.041,.17,.249,DUST,MET)
        # Pierced cusps hang above the disc.
        for s in S:
            with b.at(k=(s,1,1)):
                strip(b,[(0,7.71),(.62,6.37),(1.81,5.15),(2.177,4.37),
                         (2.17,3.71),(1.89,3.08)],.19,.078,.76,FACE,.041)
                hoop(b,.829,4.627,.729,.113,.097,.658,DUST,f=.023)
        strip(b,arch(5.63,1.48,8.24,10,-8.245,.56),.454,-.045,.639,DUST,.071)
        strip(b,arch(5.33,1.48,7.955,10,-8.245,.56),.161,.013,.826,LIGHT,.049)
    for s in S:
        # Two banks of niches climbing the wall like an organ case.
        for j,(x,base,n) in enumerate(((3.394,3.208,1),(5.018,3.204,3),(6.571,11.53,1))):
            for k in range(n):
                y=base+k*4.492
                with b.at((s*x,y,0)):
                    p=arch(.788,3.032,1.405,5,0,.89)
                    slab(b,p,-.058,.807+.02*j,'453e3b',ROCK)
                    strip(b,p,.213,.371,1.181+.032*j,FACE,.049)
                    strip(b,arch(.666,3.029,1.143,5,.01,.92),.081,.703,1.036,BRASS,.023,MET)
                    with b.at((0,.134,.863),k=(.963,1.095,.61)):
                        king(b,j+k+int(s>0))
                    course(b,0,.01+.017*j,1.78,1.456+.029*j,.75)
                    for i in range(4):
                        taper(b,-.54+i*.364,.202,1.233,b.r.uniform(.105,.427))
                    for a in S:
                        block(b,a*.772,2.977,.324,.216,1.247+.04*j,LIGHT,.621)
                    if k==n-1:
                        finial(b,0,3.996,.89,.222,1.811)
            if j==2:
                with b.at((s*x,base,0),(0,90,0)):
                    slab(b,[(-1.338,0),(-.866,-.637),(.07,-1.578),(.07,0)],
                         -.571,.571,DUST,bevel=.072)
            if j!=2:
                b.colbox((s*x,base+2.22*n,.629),(1.56,4.44*n,1.26))
                block(b,s*x,2.679,1.691,1.118,1.14,DUST)
        b.mark('warm',(s*3.7,5.024,2.116))
        b.mark('cool',(s*6.18,11.78,5.776))



def mould(b,prof,c,layer=CUT,n=24,smooth=True):
    # A fixed axis keeps the return lips of cups and the inner wheel open.
    rings(b,[(y,0,0,r,r) for r,y in prof],c,n,layer,smooth,False)


def pillar(b):
    # Local +Z points inwards towards the torch bracket.
    mould(b,[(.86,-.025),(1.108,.018),(1.108,.274),(1.026,.36),
             (1.027,.425),(.951,.506),(.909,.542),(.884,.803),
             (.842,.848),(.716,.98),(.665,1.152)],DUST)
    mould(b,[(.838,.551),(.958,.572),(.967,.682),(.902,.719)],FACE)
    mould(b,[(.798,.84),(.915,.898),(.916,1.001),(.828,1.085),(.611,1.146)],LIGHT)
    for k in range(8):
        with b.at(r=(0,k*45,0)):
            if k:
                r=.205 if k%2 else .244
                z=.593
                rings(b,[(.918,0,z,r*1.18,r*1.18),(1.22,0,z,r,r),(4.812,0,z,r*.962,r*.962),
                         (8.87,0,z,r*.9,r*.9)],pick(b,(FACE,'a79581','978877')),14,smooth=True,cap=False)
                rings(b,[(8.259,0,z,r*.83,r*.83),(8.347,0,z,r*1.18,r*1.18),
                         (8.523,0,z,r*1.23,r*1.23)],LIGHT,10,cap=False)
            # Leaves curl up and hook over the bell.
            with b.at(r=(0,22.5,0)):
                strip(b,[(0,8.688),(.056,9.184),(.01,9.645)],.172,.607,1.104,FACE,.051)
                for s in S:
                    leaf(b,.026,8.81,s*.319,.594,.142,.661,1.163,LIGHT)
                    leaf(b,0,9.134,s*.407,.451,.108,.79,1.261,FACE)
                rings(b,[(9.282,0,1.118,.112,.097),(9.483,0,1.184,.227,.21),
                         (9.679,0,1.072,.233,.232),(9.757,0,.952,.101,.128)],LIGHT,8)
    mould(b,[(.548,8.281),(.886,8.491),(.901,8.65),(.821,8.701),
             (1.098,9.526),(1.108,9.662),(1.281,9.774),(1.293,9.945),
             (1.135,10.057),(.989,10.082)],DUST)
    b.box((0,10.071,0),(2.486,.261,2.486),CUT,FACE,.096)
    # Wind-blown soot licks up behind the iron sconce.
    slab(b,[(-.157,3.013),(.157,3.013),(.213,3.586),(.139,3.897),(-.22,3.699)],
         .465,.672,IRON,MET,bevel=.038)
    for i in range(6):
        x=b.r.uniform(-.17,.17)
        leaf(b,x,3.557,.084,b.r.uniform(.428,1.266),.086,.545,.686,
             pick(b,('393336','514440','60514a')),'ash')


def vault(b):
    for s in S:
        for z in (-5,-14,-23,-32):
            with b.at((s*8.6,2,z),(0,-90*s,0)):
                pillar(b)
        for z in (-9.5,-18.5,-27.5):
            with b.at((s*8.6,12.038,z),(0,-90*s,0)):
                for r,h,w,d,c in ((4.44,6.56,.623,.33,DUST),
                                  (4.141,6.064,.196,.456,FACE),
                                  (4.69,7.19,.169,.404,FACE)):
                    strip(b,arch(r,.681,h,9,-.06,.716),w,-d,d,c,.055)
                slab(b,[(-.41,7.786),(-.21,6.331),(.0,6.11),(.21,6.331),(.41,7.786)],
                     -.53,.53,LIGHT,bevel=.06)
                # Ribs of the small transverse cells return to the wall.
                for k in S:
                    p=[(k*x,y) for x,y in ((4.47,.08),(4.14,1.28),(3.38,2.841),
                       (1.869,4.489),(0,5.59))]
                    with b.at((0,0,-3.688),(0,-k*39,0)):
                        strip(b,[(x*1.29,y) for x,y in p],.292,-.214,.214,DUST,.064)


def rafters(b):
    for z in (-5,-14,-23,-32):
        with b.at((0,0,z)):
            for s in S:
                with b.at(k=(s,1,1)):
                    block(b,8.61,18.97,.721,13.32,.363,OAK,-.363,.06,WOOD)
                    block(b,9.168,12.574,6.639,.646,.449,'704b37',-.449,.055,WOOD)
                    beam(b,(.001,33.838,0),(13.28,21.318,0),.664,.702,OAK)
                    beam(b,(8.652,16.239,0),(3.326,21.611,0),.474,.486,OAK)
                    strip(b,[(8.6,12.42),(8.34,13.596),(7.72,14.597),
                             (6.608,15.616),(4.777,16.778),(2.554,18.513),
                             (1.233,20.03),(.04,21.571)],.491,-.289,.289,'855a3f',.067,WOOD)
                    beam(b,(6.551,12.55,0),(6.551,15.93,0),.428,.428,'855a3f')
                    beam(b,(8.56,12.62,0),(6.46,14.949,0),.384,.381,OAK)
                    for x,y in ((6.55,12.55),(8.61,12.55),(8.61,16.299),(8.61,24.78)):
                        block(b,x,y,.915,.798,.483,IRON,-.483,.044,MET)
                        for a in S:
                            for d in S:
                                with b.at((x+a*.277,y,0),k=(1,1,d)):
                                    leaf(b,0,-.134,0,.268,.102,.463,.568,BRASS,MET)
                    # Open-mouthed beasts carved into the cantilevered ends.
                    with b.at((5.903,12.514,0),(0,-90,0),.717):
                        from castlefront import hound
                        hound(b,0,0)
            block(b,0,21.646,11.547,.661,.387,OAK,-.387,.061,WOOD)
            block(b,0,27.391,.701,12.994,.349,OAK,-.349,.049,WOOD)
            for s in S:
                beam(b,(0,22,0),(s*5.921,28.239,0),.424,.464,'704936')
    # The plain hanging rods terminate in a continuous longitudinal carrier.
    b.box((0,21.69,-22.49),(.478,.564,45.65),WOOD,OAK,.06)


def lancet(b):
    # Outward glass is part of castle_front. Set this inner pane 24cm in
    # front of it, with the leadwork facing into the nave.
    p=arch(1.215,5.106,1.526,5,-.06,.047)
    slab(b,p,-.647,-.577,pick(b,('92613d','875434','96683e')),'paint',.80)
    strip(b,p,.279,-.635,.161,DUST,.053)
    strip(b,arch(1.452,5.106,1.743,5,-.086,.08),.297,-.041,.338,FACE,.047)
    strip(b,arch(1.633,5.106,1.884,5,shift=.08),.109,-.052,.42,LIGHT)
    block(b,0,2.247,.137,4.601,-.192,SHADE,-.616)
    for s in S:
        with b.at((s*.534,0,0)):
            strip(b,arch(.528,4.471,.863,4),.123,-.608,-.176,SHADE)
        block(b,1.416*s,5.104,.537,.268,.411,LIGHT)
        for i in range(1,5):
            block(b,1.425*s,1.012*i,.331,.097,.369,DUST)
    hoop(b,0,5.683,.467,.127,-.616,-.147,DUST)
    for i in range(1,5):
        block(b,0,1.005*i,2.264,.058,-.416,IRON,-.612,0,MET)
    with b.at(r=(0,90,0)):
        slab(b,[(-.49,-.32),(-.49,-.17),(.68,.112),(.68,-.32)],-1.68,1.68,FACE,bevel=.033)


def shield(b,i):
    strip(b,[(0,.91),(0,1.112)],.104,.074,.383,IRON,.016,MET)
    hoop(b,0,.788,.194,.061,.192,.268,BRASS,MET)
    p=[(-.575,.604),(0,.747),(.575,.604),(.547,.04),(.388,-.411),
       (0,-.862),(-.388,-.411),(-.547,.04)]
    slab(b,p,.195,.303,IRON,MET,bevel=.028)
    strip(b,p,.067,.264,.369,'87705b',.016,MET,True)
    slab(b,np.array(p)*.926,.278,.343,('4c3738','3f454e','4c4742')[i%3],'leather')
    for s in S:
        for j in range(3):
            leaf(b,0,.144-.158*j,s*(.48-j*.077),.341,.086,.331,.396,FACE,MET)
    leaf(b,0,-.671,0,1.291,.069,.336,.409,GOLD,MET)
    with b.at((0,0,.31),(90,0,0)):
        mould(b,[(.183,0),(.214,.047),(.163,.102),(.107,.179),(.001,.201)],BRASS,MET)
    for x,y in p:
        leaf(b,x*.898,y*.889-.031,0,.078,.04,.326,.405,LIGHT,MET)


def arcade(b,w,n,i):
    r=w/(2*n)
    for j in range(n):
        with b.at(((2*j+1-n)*r,0,0)):
            p=arch(r-.067,2.141,1.216,5,.09)
            slab(b,p,-.043,.061,pick(b,('6f665e','756b60','7c7065')),ROCK)
            strip(b,p,.204,.024,.262,FACE,.042)
            strip(b,arch(r-.193,2.139,1.061,4,.317),.078,.017,.188,DUST)
            block(b,0,.211,2*r-.008,.404,.308,'6f665e')
            block(b,0,.456,2*r-.012,.167,.491,pick(b),-.054,.042)
            block(b,0,3.407,.29,.376,.333,LIGHT)
            if (j+i)%3!=1:
                # Blind twin lights, picked out in dark weathered stone.
                for a in S:
                    with b.at((a*(r-.218)*.487,0,0)):
                        strip(b,arch((r-.218)*.491,2.041,.571,4,.491),
                              .084,.023,.134,'8d8070')
            if (j+i)%3==1:
                with b.at((0,1.844,.014),(0,0,b.r.uniform(-13,13))):
                    shield(b,j+i)
    for j in range(n+1):
        x=(j*2-n)*r
        block(b,x,1.292,.219,1.777,.316,DUST)
        block(b,x,2.14,.416,.235,.378,LIGHT)
        block(b,x,.624,.347,.294,.36,FACE)


def arras(b):
    """The white stag at bay. Bend the embroidery with the torn hanging."""
    b.cyl((-2.378,0,.22),(2.378,0,.22),.068,layer=MET,tint=BRASS,n=12)
    for s in S:
        block(b,2.225*s,0,.138,.322,.31,IRON,-.032,.027,MET)
    begin=len(b.k['s'])
    # Deeply notched hem, turned under on all four sides.
    v=[]
    for i in range(10):
        t=i/9
        q=[]
        for j in range(33):
            u=j/32
            hem=.282*b.r.random()+.31*cos(8*u)+(.897 if j in (3,21,22,29) else 0)
            q.append(((u-.5)*(4.128-.097*t),-3.744*t+(hem if i==9 else 0),.21))
        v.append(q)
    v=np.array(v)[:,::-1]
    h=v-[0,0,.051]
    skin(b,v,'fabric','473b43')
    skin(b,h[:,::-1],'fabric','392e32')
    for a in (v,v[::-1,::-1],v.transpose(1,0,2)[:,::-1],v.transpose(1,0,2)[::-1]):
        skin(b,np.stack([a[0]-[0,0,.051],a[0]]),'fabric','947556')
    for x in (-1.91,-1.26,-.63,0,.63,1.26,1.91):
        block(b,x,-.051,.147,.32,.304,'715546',.135,.023,'fabric')
    # Gilt rising moon and pine sprays behind the stag.
    hoop(b,-.494,-1.611,1.102,.087,.191,.244,'997453','fabric',32)
    for s in S:
        x=s*1.66
        strip(b,[(x,-2.92),(x,-.346)],.078,.19,.26,'8a704e',layer='fabric')
        for i in range(6):
            for k in S:
                leaf(b,x,-.476-i*.429,k*.283,-.456,.078,.189,.287,'ae9166','fabric')
    c='d1b991'
    def embroider(p):
        slab(b,p,.176,.289,c,'fabric')
    embroider([(-.899,-1.928),(-.41,-1.716),(.671,-1.813),(.927,-2.097),(.68,-2.286),(-.607,-2.213)])
    embroider([(-.757,-2.098),(-.939,-1.247),(-.68,-1.188),(-.26,-1.963)])
    embroider([(-1.327,-1.499),(-1.047,-1.193),(-.693,-1.19),(-.878,-1.418),(-1.267,-1.627)])
    for x,y,u,t,a in [(-.576,-2.084,-1.117,-2.218,-.316),(-.56,-2.124,-.993,-2.596,.183),
                       (.536,-2.126,.696,-2.561,.566),(.676,-2.159,1.04,-2.341,.316)]:
        strip(b,[(x,y),(u,t),(u+a,t-.394)],.094,.191,.282,c,layer='fabric')
    for i in range(2):
        strip(b,[(-.871,-1.26),(-.895+i*.435,-.924),(-.614+i*.571,-.714),
                 (-.418+i*.605,-.271)],.067,.191,.271,c,layer='fabric')
        for j in range(2):
            leaf(b,-.818+j*.236+i*.548,-.86+j*.242,-.147,.339,.05,.192,.301,c,'fabric')
    # Split long stitches before deforming the hanging in local space.
    # Bent ears, split hoof, eye and a running stitch under the antlers.
    embroider([(-.943,-1.234),(-1.185,-1.069),(-1.03,-1.282)])
    embroider([(-.795,-1.254),(-.536,-1.056),(-.605,-1.249)])
    slab(b,[(-1.093,-1.317),(-1.035,-1.282),(-.979,-1.31),(-1.04,-1.35)],
         .205,.326,'31292a','fabric')
    for xx,yy in ((-1.424,-2.598),(-.81,-2.973),(1.251,-2.935),(1.351,-2.719)):
        strip(b,[(xx,yy),(xx+.142,yy-.042)],.076,.187,.303,BRASS,layer='fabric')
    b.refine({'s':b.k['s'][begin:]},.53)
    for d in b.k['s'][begin:]:
        v=(d['p']-b.M[:3,3])@b.M[:3,:3]
        x,y,z=v.transpose(2,0,1)
        f=6.27*x+.291*y
        z+=.067*np.sin(f)+.026*np.sin(10*x-y)
        y-=.13*np.cos(.74*x)
        d['p']=v@b.M[:3,:3].T+b.M[:3,3]
        p=d['p']
        d['n']=np.broadcast_to(norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))[:,None],p.shape).copy()


def walls(b):
    for s in S:
        for z in (-3.5,-13,-19.5,-26,-36):
            with b.at((12.25*s,11.3,z),(0,-90*s,0)):
                lancet(b)
        for i,(a,d,n) in enumerate(((-6.22,-.046,3),(-17.987,-9.784,4),
                                    (-28.193,-23.003,2),(-44.82,-31.76,6))):
            with b.at((12.25*s,2,(a+d)/2),(0,-90*s,0)):
                arcade(b,d-a,n,i)
        for z in (-8,-30):
            with b.at((12.25*s,2,z),(0,-90*s,0)):
                strip(b,arch(1.436,2.106,1.713,6,-.03,.04),.311,-.04,.302,
                      DUST,.049)
                wedges(b,arch(1.683,2.106,1.962,6,shift=.04),.238,-.052,.391)
        with b.at((12.25*s,2,-22.5),(0,-s*90,0)):
            xs=np.linspace(-22.76,22.76,11)
            for y,prof,c in [
                (3.921,[(-.21,-.05),(-.21,.327),(.21,.327),(.21,-.05)],DUST),
                (4.206,[(-.18,-.05),(-.18,.409),(-.107,.466),(-.04,.466),
                        (.024,.352),(.163,.219),(.163,-.05)],FACE),
                (8.59,[(-.18,-.05),(-.18,.483),(-.051,.48),(.172,.229),(.172,-.05)],FACE)]:
                sweep(b,[(x,y) for x in xs],prof,c)
            for j in range(14):
                with b.at(((j-6.5)*3.24,3.846,0)):
                    p=[(x,.124*sin(x*3.879)) for x in np.linspace(-1.62,1.62,17)]
                    strip(b,p,.051,.284,.387,FACE)
                    for k in range(8):
                        leaf(b,-1.62+.405*k,0,.272,.187*(-1)**k,.129,.317,.476,LIGHT)
        with b.at((12.25*s,2,-20.5),(0,-s*90,0)):
            slab(b,[(-2.306,3.706),(2.306,3.706),(1.241,6.252),(-1.241,6.252)],
                 -.062,.503,'75665a',ROCK,bevel=.084)
            stain(b,0,5.817,.505,1.019,'3e3632',8)
            for x in S:
                chain(b,x*1.731,0,2.831,.719,.952,5)
            block(b,0,3.013,4.49,.39,1.054,DUST)
            for i in range(8):
                x=(i-3.5)*.542
                block(b,x,2.977,.53,.468,1.082,pick(b),.941)
        if s==1:
            with b.at((12.25,10.211,-11.697),(0,-90,0)):
                arras(b)


def wheel(b):
    # The outer two of the three existing fixtures carry new forged wheels.
    mould(b,[(2.005,.162),(2.249,.162),(2.311,.106),(2.31,-.246),
             (2.233,-.318),(2.004,-.318),(1.968,-.21),(2.005,.162)][::-1],IRON,MET,36,False)
    for y in (-.254,.096):
        mould(b,[(2.281,y-.048),(2.352,y-.039),(2.345,y+.028),(2.271,y+.047)],
              BRASS,MET,36)
    mould(b,[(.024,-.951),(.294,-.482),(.327,-.225),(.138,.273),
             (.074,1.01),(.238,1.439),(.076,2.653)],IRON,MET)
    for i in range(12):
        with b.at(r=(0,30*i,0)):
            p=[(-.202,-.051),(0,-.615 if i%3 else -1.109),(.202,-.051),(0,.139)]
            slab(b,p,2.188,2.36,IRON,MET,bevel=.027)
            leaf(b,0,.043,0,-.453,.115,2.329,2.448,GOLD,MET)
            if i%3==0:
                # Forge-welded oblong links on four stays.
                with b.at((0,.078,2.176),(-43,0,0)):
                    for j in range(12):
                        with b.at((0,j*.271,0),(0,j*90,0)):
                            strip(b,[(-.081,-.119),(0,-.176),(.081,-.119),(.081,.119),
                                     (0,.176),(-.081,.119)],.043,-.025,.025,
                                  IRON if j%2 else DUST,layer=MET,loop=True)
                beam(b,(0,-.31,0),(0,-.118,2.084),.106,.133,IRON,MET)
            else:
                with b.at((0,.131,2.151)):
                    rings(b,[(0,0,0,.112,.112),(.067,0,0,.195,.195),
                             (.105,0,0,.207,.207)],BRASS,10,MET)
                    taper(b,0,.086,0,b.r.uniform(.315,.706),.111)
    with b.at((0,2.549,0)):
        mould(b,[(.056,-.231),(.28,.06),(.242,.189),(.071,.317),(.027,.479)],BRASS,MET)


def candlestick(b):
    mould(b,[(.16,-.01),(.194,.023),(.172,.051),(.087,.081),(.049,.239),
             (.093,.321),(.057,.388),(.052,.489),(.172,.536),(.193,.586),
             (.172,.61),(.082,.589)],BRASS,MET,16)
    taper(b,0,.567,0,b.r.uniform(.234,.472),.081,True)
    for i in range(4):
        with b.at(r=(0,i*90+13,0)):
            h=b.r.uniform(.138,.449)
            rings(b,[(h,0,.198,.013,.012),(h+.039,0,.197,.027,.027),
                     (.603,0,.174,.037,.04),(.617,0,.116,.052,.05)],'cbbb99',6,'plaster')


def pavement(b):
    for s in S:
        # Flush, chipped borders with occasional sun-wheel inlays.
        with b.at((s*1.738,2.01,-.284),(-90,0,0)):
            for i in range(37):
                y=.921*i+.46
                c=pick(b,('625b57','665c52','554f4c','6b6052'))
                k=.117 if i%7==3 else .026
                slab(b,[(-.366,y-.456),(.37,y-.456),(.37,y+.455-k),
                        (.366-k,y+.455),(-.366,y+.455)],-.061,.012,c,bevel=.012)
                if i%4==0:
                    hoop(b,0,y,.239,.056,-.017,.017,'ad9370',CUT,24)
                    for j in range(4):
                        with b.at((0,y,0),(0,0,j*90)):
                            leaf(b,0,0,0,.196,.053,.009,.022,FACE)
            for j in range(73):
                with b.detail():
                    x=-s*b.r.uniform(.293,.442)
                    y=b.r.uniform(.09,33.62)
                    slab(b,[(x,y),(x-s*.194,y+.025),(x-s*.188,y+.042),
                            (x,y+.021)],-.013,.029,pick(b,('6d3831','945842','613334')),'fabric')
        for x in (3.555,5.645):
            for z in (-26.4,-17,-7.6):
                # Lion paws each side of the trestle.
                for k in S:
                    with b.at((s*x,2,z),(0,90*k,0)):
                        rings(b,[(.019,0,.149,.159,.14),(.155,0,.137,.14,.104),
                                 (.346,0,.097,.089,.091),(.43,0,.114,.132,.084)],OAK,8,WOOD)
                        for j in (-1,0,1):
                            u=j*.088
                            rings(b,[(.009,u,.255,.056,.088),(.065,u,.263,.058,.083),
                                     (.124,u,.214,.044,.051),(.125,u,.213,.001,.001)],'946947',5,WOOD,cap=False)
        for i in range(3):
            with b.at((s*4.6,2.85,-8.76-7.2*i)):
                candlestick(b)
    # A cup tipped on its side, with spilled coins in the shadow of a bench.
    with b.at((-3.062,2.087,-11.26),(0,19,83)):
        mould(b,[(.077,0),(.078,.014),(.018,.062),(.018,.151),
                 (.081,.186),(.098,.312),(.082,.312),(.065,.216),(.006,.19)],BRASS,MET)
    for i in range(8):
        with b.at((-3.689+b.r.random(),2.009,-11.424+b.r.uniform(-.543,.26))):
            rings(b,[(0,0,0,.042,.042),(.014,0,0,.04,.04)],BRASS,10,MET)


def out(b,name):
    b.farv=coarse(b,0.6)
    # castle_hall omits its indoor mesh at distance. Keep low-cost plinths,
    # ring and carriers here so their new fittings are supported in that LOD.
    with b.far():
        for j in range(3):
            b.box((0,2.169+j*.399,-40.5-.58*j),(16-1.46*j,.477,10-1.17*j),CUT,FACE)
        b.box((0,2.025,-17.3),(2.636,.058,34.58),'fabric','5a2024')
        for s in S:
            b.box((s*4.6,2.814,-17),(1.244,.176,20),WOOD,'906445')
            for x in (3.555,5.645):
                b.box((s*x,2.46,-17),(.417,.126,19.802),WOOD,'805739')
            for z in (-26.41,-21.6,-17,-12.4,-7.6):
                b.box((s*4.6,2.411,z),(.75,.862,.231),WOOD,OAK)
                b.box((s*4.6,2.183,z),(2.326,.43,.17),WOOD,OAK)
            for z in (-5,-14,-23,-32):
                b.cyl((s*8.6,2,z),(s*8.6,11.83,z),.704,layer=ROCK,tint=FACE,n=12)
        for z in (-9.5,-27.5):
            b.cyl((0,12.781,z),(0,21.69,z),.067,layer=MET,tint=IRON,n=6)
        with b.at((0,11.4,-44.96)):
            p=[(2.71*cos(a),2.71*sin(a)) for a in np.linspace(-1.694,3.49,32)]
            strip(b,p,.374,-.147,.287,BRASS,layer=MET)
            strip(b,p,.092,.231,.297,'ffe1a7',layer='paint')

    b.even();b.save(name,2.,14,split=5.)
    near=sum(len(d['p']) for group in (b.k,b.detv) for d in group['s'])
    print('Near including detail:',near,'Far:',sum(len(d['p']) for d in b.farv['s']))
    assert near<=160000


def count(b,label):
    print(label,sum(len(d['p']) for g in (b.k,b.detv) for d in g.get('s',[])),flush=True)


def castle_within():
    b=B(403)
    with b.at((0,3.2,-42.5)):
        throne(b)
    count(b,'seat')
    with b.at((0,0,-45.25)):
        altar(b)
    count(b,'wall of kings')
    for s in S:
        with b.at((7.2*s,2.2,-43),(0,-18*s,0),1.72):
            knight(b,s)
    count(b,'knights')
    vault(b)
    count(b,'shafts and vault')
    rafters(b)
    count(b,'beams')
    walls(b)
    count(b,'walls')
    for z in (-9.5,-27.5):
        with b.at((0,10.5,z)):
            wheel(b)
    count(b,'wheels')
    pavement(b)
    count(b,'floor and tables')
    out(b,'castle_within')


if __name__=='__main__':
    castle_within()

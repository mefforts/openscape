"""Old road. Run in background Blender. Optional -- shrine inn ..."""
import os, sys
from math import atan2, degrees, hypot, pi, sin, cos, sqrt
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE)
from kit import B, np, hexc, norm, L
W,S,M,F,P,R='boards','flags','brushed','fabric','paint','crag'
oak,heart,tar,split='6c4935','49332a','302627','a37b54'
iron,edge,brass='333235','797269','a77946'
shale,wet,ash,bone='595856','39393a','868174','bcb29a'
moss,mire='696c3e','414431'
slate='393e47'
honey='ffae52'
wax='e2c795'
D=(-1,1)
O=(0,0,0)
A=np.array
def tint(c,g):
    return hexc(c)*g
def angles(n):
    return np.arange(n)*2*pi/n

class Road(B):
    @property
    def low(b): return b.cur is b.farv
    def u(b,a=-1,h=1): return b.r.uniform(a,h)
    def pick(b,c): return c[b.r.integers(len(c))]
    def vary(b,c,s=.22): return tint(c,b.u(1-s,1+s))
    def block(b,p,d,c=oak,l=W,v=0,k=1,e=0):
        # Reserve kit's automatic rounding for exposed timbers.
        n=len(b.solids)
        b.box(p,d,l,c,0 if b.low else v,emit=e,taper=k)
        if not v: del b.solids[n:]
    def beam(b,a,z,w,c=oak,l=W,d=None,v=0):
        x,y,t=np.subtract(z,a)
        with b.at(np.add(z,a)/2,(0,degrees(atan2(-t,x)),degrees(atan2(y,hypot(x,t))))):
            b.block(O,(hypot(x,y,t)+.005,w,d or w),c,l,v)
    def rod(b,a,z,r,c=iron,l=M,n=6,end=None,smooth=False,cap=True,e=0):
        b.cyl(a,z,r,end,l,c,n,smooth,cap=cap,emit=e)
    def rope(b,path,r,c='8c6f50',l='leather',n=5):
        b.loft([(p,r,r) for p in path],l,c,n,False)
    def lat(b,p,profile,c=iron,l=M,n=24,e=0,smooth=True):
        # Profile winds from bottom to top, optionally back down the inner surface.
        a=angles(n); radial=np.stack([np.cos(a),a*0,np.sin(a)],1)
        V=A([radial*r+A(p)+[0,y,0] for r,y in profile]); T=[];N=[]
        for i,((r,y),(s,h)) in enumerate(zip(profile,profile[1:])):
            ns=norm(radial*(h-y)+[0,r-s,0])
            for j in range(n):
                k=(j+1)%n
                if r: T.append([V[i,j],V[i+1,k],V[i,k]]);N.append([ns[j],ns[k],ns[k]])
                if s: T.append([V[i,j],V[i+1,j],V[i+1,k]]);N.append([ns[j],ns[j],ns[k]])
        b.tri(T,N if smooth else None,None,l,c,emit=e)
    def disk(b,p,r,d,c=iron,l=M,n=24,e=0):
        with b.at(p,(90,0,0)):
            b.lat(O,[(0,-d/2),(r,-d/2),(r,d/2),(0,d/2)],c,l,n,e)
    def cut(b,points,z,d,c=heart,l=W,v=0):
        n=len(b.solids)
        with b.at((0,0,z)): b.extr(points,d,l,c,bev=v)
        if not v: del b.solids[n:]
    def lump(b,p,size,c=ash,l=R,n=10,sq=.62,rough=.13,lean=0,profile=None,grade=None):
        # Fractured, offset beds with a shared fracture direction through the stone.
        if b.low: n=min(n,6); profile=[(-.9,.72),(.2,1),(.91,.66)]
        if profile is None: profile=[(-1,.62),(-.68,.94),(.27,1),(.76,.87),(1,.57)]
        a=angles(n)+b.u(-.22,.22)
        x,z=[np.sign(f)*abs(f)**sq for f in (np.cos(a),np.sin(a))]
        q=b.r.uniform(-rough,rough,n)
        V=[];C=[]
        for i,(y,r) in enumerate(profile):
            g=r*(1+q+b.r.uniform(-rough*.48,rough*.48,n))
            h=y+b.r.uniform(-rough,rough,n)*.52+lean*x
            V.extend(A(p)+A(size)*np.stack([g*x+h*rough*.46,h,g*z],1))
            C.extend([hexc(grade[i] if grade else c)*b.u(.83,1.13) for _ in a])
        faces=[]
        for i in range(len(profile)-1):
            for j in range(n):
                u=i*n+j; v=i*n+(j+1)%n
                faces.extend([(u,u+n,v),(v,u+n,v+n)])
        m=len(V)-n
        for i in range(1,n-1):faces.extend([(0,i,i+1),(m,m+i+1,m+i)])
        b.tri(A(V)[A(faces)],None,None,l,A(C)[A(faces)])
    def stone(b,p,d,c=shale,rough=.075):
        if b.low: b.block(p,d,c,S);return
        profile=[(-1,.91),(.32,1),(1,.87)] if getattr(b,'tower',False) else [(-1,.84),(-.69,1),(.72,.99),(1,.87)]
        b.lump(p,A(d)*.5,b.vary(c),S,8,.28,rough,b.u()*.054,profile)
    def row(b,x0,x1,y,h,z,d,count,c=shale):
        if b.low: b.block(((x0+x1)/2,y,z),(x1-x0,h,d),c,S);return
        steps=np.linspace(x0,x1,count+1);steps[1:-1]+=b.r.uniform(-.18,.18,count-1)*(x1-x0)/count
        for a,t in zip(steps,steps[1:]):
            b.stone(((a+t)/2,y,z+b.u()*.019),(t-a+.016,h+.014,d),b.pick([c,c,c,ash,'706760']))
    def peg(b,p,r=.036,c=edge):
        with b.detail(): b.rod(np.subtract(p,(0,0,.04)),np.add(p,(0,0,.018)),r,c,M,7,r*.78)
    def glass(b,p,w,h,farframe=True):
        with b.at(p):
            if not b.low or farframe:b.block((0,0,-.04),(w+.26,h+.26,.13),tar)
            # The room shader must only receive the outward upright pane.
            b.block((0,0,.035),(w,h,.042),honey,P,e=.80)
            pane=b.cur['s'][-1]
            sides=(pane['n'][:,0]@norm(b.M[:3,2]))<.99
            pane['u2']=pane['u2'].copy()
            pane['u2'][sides,:,1]=0
            pane['c'][sides,:,:3]=hexc(tar)
            if b.low:return
            for s in D:
                b.block((s*(w+.13)/2,0,.08),(.14,h+.12,.25),heart,W,.018)
                b.block((0,s*(h+.15)/2,.09),(w+.4,.15,.34),oak,W,.019)
            b.block((0,0,.086),(.057,h,.065),heart)
            b.block((0,h*.16,.09),(w,.045,.065),heart)
    def lamp(b,p,s=1):
        with b.at(p,k=s):
            b.block(O,(.182,.278,.182),'ff993e',P,e=1.45)
            if b.low:return
            for i in D:
                b.block((0,i*.16,0),(.26,.064,.26),iron,M,.012)
                for j in D:b.block((i*.092,0,j*.092),(.025,.28,.025),brass,M)
            b.block((0,.244,0),(.3,.115,.30),iron,M,.014,.34)
            b.rod((0,.28,0),(0,.42,0),.025)
    def weeds(b,p,s=1):
        if b.low:return
        for i in range(8):
            a=b.u()*pi
            b.card(p,(cos(a)*.8,b.u(.5,1.6),sin(a)*.8),(-sin(a),0,cos(a)),s*b.u(.16,.34),s*b.u(.24,.49),'fern',b.pick([moss,'908355',mire]),(0,1,.15),wind=.15)
    def stain(b,x,y,z,h,w,c=tar,l=W):
        with b.detail():
            b.cut([(x-w,y),(x+w,y),(x+w*b.u(),y-h)],z,.009,c,l)

marks={
'shrine':{'f8x16e':[(-.82,.9,.43),(-.59,.78,.45),(-1.07,.52,.67),(.9,.84,.43),(.75,.72,.44),(.49,.98,.38)],'warm':[(-.75,.97,.58),(.74,.97,.58)]},
'inn':{'warm':[(-2.41,2.07,3.05),(2.41,2.07,3.05),(-1.87,2.33,-.05),(.02,4.56,.66)]},
'tower':{'warm':[(0,10.4,1.82),(1.78,10.4,0),(-2.15,8.03,2.55),(2.15,8.03,2.55)],'f240x204e':[(0,13.56,0)]},
'wagon':{'warm':[(.98,2.1,-1.5),(.98,2.1,1.1),(-2.78,2.1,-1.09),(-2.78,2.1,1.09)]},
'balloon':{'warm':[(0,4.46,.5)]}}
def count(k):return sum(len(d['p']) for ds in k.values() for d in ds)
def out(b,name):
    for tag,points in marks.get(name,{}).items():
        for p in points:b.mark(tag,p)
    b.crisp()
    V=np.concatenate([d['p'] for k in (b.k,b.detv) for ds in k.values() for d in ds]).reshape(-1,3)
    lo,hi=V.min(0),V.max(0)
    print(name,count(b.k)+count(b.detv),count(b.farv),'det',count(b.detv),'bounds',lo.round(3),hi.round(3),flush=True)
    # Dirt collecting in the lower edges, lighter wood under a worn arris.
    for k in (b.k,b.detv,b.farv):
        for d in k.get('s',[]):
            y=d['p'][...,1];u=d['u2'][...,0]
            factor=1-.31*np.clip(1-y/.54,0,1)+.29*(u%1>.1)
            d['c'][...,:3]*=factor[...,None]
    limit=18000 if name in ('inn','tower','troll','balloon') else 12000 if name in ('shrine','wagon') else 4000
    assert count(b.k)+count(b.detv)<=limit and (300<=count(b.farv)<=1200 or name in("davit","ladder"))
    assert b.col or name=='ladder'
    b.even();b.save('wy_'+name,min(1.65,max(.32,max(hi-lo)*.143)),18)
def make(fn,seed=1):
    b=Road(seed)
    fn(b)
    b.r=np.random.default_rng(seed)
    with b.far():fn(b)
    out(b,fn.__name__)

def gable(b,w,h,y,z,length,c=heart,l=W):
    with b.at((0,y,z)):b.cut([(-w,0),(w,0),(0,h)],0,length,c,l)
def tiles(b,x,y,z,w,length,angle,nx,ny,c=slate):
    # Roof plane begins at high end. Lapped courses with split exposed tails.
    with b.at((x,y,z),(angle,0,0)):
        b.block((0,-.085,length/2),(w,.17,length),heart if not b.low else c,W if not b.low else 'slates',.02)
        if b.low:return
        h=length/ny
        for j in range(ny):
            n=nx+j%2
            for i in range(n):
                X=w*((i+.5)/n-.5);d=h+b.u(.04,.095)
                with b.at((X,.041+(ny-j)*.007,h*(j+.49)),(b.u(-4,-1),b.u(-1.6,1.6),b.u(-1,1))):
                    b.block(O,(w/n-.005,.066,d),b.vary(c,.32),'slates',.009 if j==ny-1 or i in (0,n-1) else 0)
def ridge(b,y,z,length,n):
    if b.low:return
    for i in range(n):
        with b.at((length*((i+.5)/n-.5),y+b.u()*.017,z),(b.u()*3,90,0)):
            b.cut([(-.18,-.066),(-.07,.073),(.07,.073),(.18,-.066),(0,-.106)],0,length/n+.012,b.vary('585858'),'slates',.016)


def shrine(b):
    lo=b.low
    b.block((0,-.48,-.08),(2.37,1.25,1.61),wet,S,.04)
    b.row(-1.32,1.32,.12,.32,-.04,1.82,3)
    b.row(-1.19,1.19,.397,.28,-.19,1.51,4,'646158')
    b.stone((0,.57,-.15),(2.31,.16,1.48),ash)
    b.block((0,1.42,-.663),(2.09,1.93,.28),tar,W,.03)
    if not lo:
        for i in range(8):
            b.block(((i-3.5)*.237,1.44,-.672),(.226,1.85,.344),b.vary(heart),W,.016)
        for y in (.98,1.91):
            b.block((0,y,-.87),(2.14,.144,.124),oak,W,.015)
        b.disk((0,1.676,-.424),.695,.13,'706046',M,40)
        b.disk((0,1.676,-.353),.621,.068,'413835',S,40)
        for i in range(-5,6):
            with b.at((0,1.676,-.3),(0,0,i*24)):
                b.block((0,.56,0),(.026,.111,.05),'927246',M)
    for s in D:
        for z in (-.61,.316):
            with b.at((s*1.039,0,z),(0,0,s*1.45)):
                b.block((0,1.376,0),(.212,1.864,.247),heart,W,.028)
                if lo:continue
                b.stone((0,.77,0),(.301,.34,.328),wet)
                for y in (.99,1.94,2.12):
                    b.block((0,y,0),(.23,.083,.27),iron,M,.009)
                    b.peg((0,y,.139),.022)
                b.beam((0,1.81,0),(-s*.493,2.233,0),.13,oak,W,v=.015)
                if z>0:b.beam((0,1.76,0),(0,2.175,.555),.115,oak,W,v=.016)
        b.block((s*.986,2.143 if lo else 2.208,.005),(.205,.119 if lo else .197,1.96),oak,W,.029)
        with b.at(r=(0,90*s,0)):
            tiles(b,0,3.004,0,2.09,1.659,30,8,4)
            if not lo:
                for z in (-.89,.855):
                    with b.at((z,2.928,0),(30,0,0)):
                        b.block((0,0,.79),(.154,.182,1.684),heart,W,.021)
        if not lo:
            for z in (-.953,.948):
                b.beam((0,2.97,z),(s*1.48,2.102,z),.153,oak,W,v=.021)
                b.peg((s*.992,2.385,z+.078))
            b.beam((0,2.3,.78),(s*.714,2.507,.78),.089,heart,W,v=.013)
    b.block((0,2.94,0),(.21,.145 if lo else .191,2.112),heart,W,.016)
    with b.at(r=(0,90,0)):ridge(b,3.105,0,2.27,7)
    for z in (-.62,.57):
        b.block((0,2.31,z),(1.918 if lo else 2.37,.174,.193),heart,W,.021)
    if not lo:
        b.block((0,2.59,.83),(.156,.668,.165),oak,W,.02)
        b.block((0,2.84,.83),(.18,.17,.198),iron,M,.01)
        b.peg((0,2.836,.935))
    # Re-used grave idol. Old bronze ring frames the downturned head.
    b.lump((0,.745,-.083),(.553,.192,.463),'6a695d',R,14)
    b.lump((0,1.254,-.109),(.413,.618,.359),'898779',R,16,.74,.052,profile=[(-1,.85),(-.65,.74),(.33,1),(.76,.93),(1,.53)])
    for s in D:
        with b.at(k=(s,1,1)):
            b.lump((.374,1.318,-.039),(.205,.483,.343),'77776c',R,11,.7,.051)
            if not lo:
                for i in range(5):
                    a=i*.067
                    b.cut([(.095+a,.833+i*.037),(.195+a,1.344+i*.023),(.443+a*.4,1.614),(.45+a*.39,1.318),(.264+a,1.004+i*.037)],.282-a*.44,.132,b.vary('999687',.14),R,.019)
                b.lump((.36,1.517,.135),(.207,.254,.203),'989789',R,10,.8,.07)
                for i in range(3):
                    b.lump((.133+i*.071,.896,.236),(.044,.065,.112),ash,R,6)
    with b.at((-.014,1.937,.09),(15,-23,-6)):
        b.lump((0,.005,0),(.343,.359,.355),'a7a597',R,16,.79,.049)
        b.lump((0,-.071,.353),(.133,.129,.284),'736f62',R,12,.82,.035)
        if not lo:
            b.lump((0,-.189,.566),(.093,.196,.111),'747063',R,9,.71,.04,profile=[(-1,.07),(.18,.88),(.63,1),(1,.33)])
            for s in D:
                with b.at(k=(s,1,1)):
                    b.lump((.202,.014,.276),(.119,.087,.06),'272629',R,10,.88,.05)
                    b.lump((.194,.002,.319),(.054,.047,.034),'665c48',S,9)
                    b.beam((.065,.045,.357),(.32,.129,.173),.1,'b8b49e',R,.115,.022)
                    b.lump((.26,-.117,.147),(.074,.171,.123),'999686',R,8)
    for x,y,z in marks['shrine']['f8x16e']:
        h=.266 if x<-1 else .625
        b.rod((x,h-.037,z),(x,y,z),.059,wax,P,6 if lo else 24,.046,True)
        if lo:continue
        b.lump((x,h,z),(.129,.039,.123),wax,P,10)
        with b.detail():
            for i in range(5):
                a=b.u()*pi
                b.rod((x+.049*cos(a),b.u(h,y-.02),z+.05*sin(a)),(x+.044*cos(a),y+.004,z+.044*sin(a)),.014,'f4dfb2',P,6,.01)
            b.rod((x,y-.01,z),(x,y+.03,z),.007,tar)
            for i in range(b.r.integers(2,4)):
                q=x+b.u()*.076
                b.rope([(q,h+.014,z),(q,h+.014,.583 if h>.4 else .847),(q,h-b.u(.035,.205),.6 if h>.4 else .869)],b.u(.011,.026),wax,P)
    if lo:return
    b.lat((.02,.608,.475),[(0,0),(.117,0),(.213,.121),(.208,.142),(.184,.14),(.133,.056),(0,.056)],brass)
    for i in range(7):
        b.lump((b.u()*.126,.739+b.u()*.029,.47+b.u()*.077),(.052,.048,.05),b.pick(['733928','9d5636','ca9a55']),P,7)
    for i in range(20):
        x=b.u()*1.236
        b.lump((x,.273,.75+b.u()*.048),(b.u(.056,.139),b.u(.019,.047),.089),b.pick([mire,moss]),'moss',6)
    for x in (-1.29,1.28,.88):b.weeds((x,.02,.694),.68)
    b.colbox((0,-.249,-.066),(2.53,1.76,1.658))
    b.colbox((0,1.448,-.183),(2.18,1.7,1.15))
    for s in D:
        with b.at((s*.705,2.637,0),(0,0,-30*s)):b.colbox(O,(1.72,.29,2.1))


def cask(b,p,s=1):
    with b.at(p,k=s):
        b.lat(O,[(0,0),(.334,0),(.39,.48),(.332,.95),(0,.95)],oak,W,8 if b.low else 24)
        if b.low:return
        for y,r in ((.08,.351),(.33,.38),(.72,.37),(.88,.35)):
            b.lat(O,[(r,y-.035),(r+.012,y-.03),(r+.012,y+.03),(r,y+.035)],iron,M,16)
def inn(b):
    lo=b.low
    b.block((.51,-.427,-.995),(4.76,1.3,3.967),wet,S)
    b.block((.51,1.88,-1),(4.663,3.544,3.88),'857661','plaster',.033)
    b.block((.24,-.398,1.972),(5.674,1.349,2.268),wet,S)
    b.row(-2.684,3.165,.113,.32,3.045,.321,8)
    b.row(-1.09,1.09,.107,.215,3.334,.401,3,'7d7461')
    for i in range(1 if lo else 11):
        b.block((.24,.302,1.98 if lo else .89+i*.217),(5.851,.112,2.4 if lo else .208),b.vary(oak),W,.012)
    for x,z,a,w in ((.51,.961,0,4.768),(.51,-2.962,180,4.768),(2.855,-1,90,3.97),(-1.835,-1,-90,3.97)):
        with b.at((x,0,z),(0,a,0)):
            for j in range(1 if lo else 3):
                b.row(-w/2,w/2,.589 if lo else .19+j*.378,1.159 if lo else .381,0,.25,5 if j%2 else 4,'696358')
            for y in (1.193,3.48):
                b.block((0,y,.079),(w+.131,.179,.202),heart,W,.023)
            if a:
                b.glass((.91 if a==-90 else .046,2.184,.02),.928,1.187)
                if not lo:
                    for s in D:
                        b.block((s*(w/2-.1),2.242,.07),(.192,2.47,.19),heart,W,.028)
                        if a!=-90:b.beam((s*(w/2-.102),1.287,.061),(s*.63,3.452,.061),.155,oak,W,v=.014)
            else:
                for xw in (-1.674,1.167):b.glass((xw,2.119,.013),.801,1.14)
                for x0 in (-2.29,-1.048,.026,.866,2.28):
                    if -.9<x0<.81:continue
                    b.block((x0,2.28,.085),(.177,2.604,.199),heart,W,.024)
    for z in (-2.935,.941):

        with b.at((.51,0,z),(0,180 if z<0 else 0,0)):
            gable(b,2.577,2.09,3.5,0,.196,'776754','plaster')
            b.glass((-.38,4.36,.096),.953,1.173)
            if not lo:
                for s in D:
                    b.beam((s*2.36,3.591,.148),(0,5.519,.148),.205,heart,W,v=.018)
                    b.block((-.38+s*.659,4.238,.139),(.159,1.498,.17),oak,W,.018)
                    b.beam((s*1.931,3.556,.166),(s*.733,4.715,.166),.148,heart,W,v=.014)
                b.block((0,3.659,.148),(5.04,.168,.257),oak,W,.021)
                for x0 in (-1.068,.252):
                    b.block((x0,3.662,.156),(.216,.326,.279),iron,M,.014)
                    b.peg((x0,3.662,.302),.049)
    # Windward door, tall arch of wedge-shaped stones.
    with b.at((.078,.351,1.116)):
        b.block((0,1,0),(1.423,2.081,.265),tar,W,.026)
        if not lo:
            for i in range(7):
                x=(i-3)*.167;h=1.486+sqrt(.362-x*x)
                b.block((x,h/2,.142),(.16,h,.105),b.vary(oak),W,.009)
            for s in D:
                for j in range(4):b.stone((.709*s,.188+j*.37,.096),(.234,.374,.374),ash)
            for i in range(11):
                with b.at((0,1.484,.121),(0,0,(i-5)*180/11)):
                    b.block((0,.706,0),(.178,.32 if i==5 else .244,.37),b.vary(ash),S,.023,1.225)
            for y in (.291,1.462):
                b.block((-.236,y,.218),(.827,.09,.042),iron,M,.012)
                for x in (-.551,-.326,.113):b.peg((x,y,.248),.022)
            b.disk((.391,.926,.219),.104,.065,brass,M,16)
    for s in D:
        x=.51+s*2.783
        with b.at((.51,0,-.963),(0,s*90,0)):
            tiles(b,0,5.818,0,5.101,3.799,38,11,7)
        b.block((x,3.45,-.941),(.229,.26,5.085),heart,W,.028)
        if not lo:
            for z in (-3.451,1.521):
                b.beam((.51,5.841,z),(.51+s*3.047,3.427,z),.23,oak,W,v=.034)
                b.beam((.51,5.651,z-.017),(.51+s*2.814,3.387,z-.017),.101,tar,W,v=.012)
            for z in np.linspace(-3.21,1.29,7):
                b.beam((x-s*.516,2.931,z),(x,3.516,z),.134,oak,W,v=.013)
    with b.at((.51,0,-.973),(0,90,0)):ridge(b,5.943,0,5.32,12)
    # Lean-to spans the open stall on the left.
    with b.at((-1.725,0,-1.029),(0,-90,0)):
        tiles(b,0,3.216,0,4.391,2.033,24,9,4,'474744')
        b.block((0,2.281,1.636),(4.34,.215,.214),heart,W,.02)
        for x in (-1.894,0,1.896):
            b.block((x,1.031,1.636),(.185,2.795,.19),oak,W,.02)
            if not lo:
                b.stone((x,-.266,1.636),(.32,1.686,.32))
                b.beam((x,1.763,1.636),(x,2.881,.411),.133,heart,W,v=.014)
        if not lo:
            for y in (.55,.992):b.block((0,y,1.641),(3.994,.117,.122),oak,W,.014)
            for i in range(7):b.block((-1.796,1.08-i*.14,.837),(.116,.125,1.64),b.vary(oak))
            b.block((.881,.53,1.371),(1.371,.372,.481),'815e41',W,.023,.86)
            for j in range(6):b.lump((.384+j*.181,.72,1.382),(.22,.14,.21),'a38751','thatch',6)
    # Deep street veranda.
    tiles(b,.235,3.602,.87,6.081,2.656,18,14,5,'424448')
    b.block((.235,2.58,2.898),(6.122,.227,.239),heart,W,.025)
    for s in D:
        x=2.427*s
        b.block((x,1.493,2.875),(.213,2.317,.246),oak,W,.023)
        b.lamp((x,2.07,3.062 if lo else 3.104))
        if lo:continue
        b.stone((x,.574,2.875),(.376,.446,.382))
        b.beam((x,1.915,2.88),(x-s*.771,2.58,2.88),.139,heart,W,v=.013)
        for y in (.837,2.341):b.block((x,y,2.87),(.245,.132,.27),iron,M,.01)
        x=s*1.718
        b.block((x,.881,1.667),(1.477,.136,.475),oak,W,.025)
        b.colbox((x,.632,1.667),(1.467,.632,.475))
        for i in D:b.block((x+i*.532,.612,1.667),(.138,.51,.436),heart,W,.019)
    if not lo:
        for x in np.linspace(-2.544,2.976,8):
            b.beam((x,3.39,1.031),(x,2.62,3.469),.14,oak,W,v=.018)
        cask(b,(2.69,.351,2.186),.849)
        b.lamp((-2.049,2.337,-.045),.774)
        b.beam((-1.831,2.649,-.045),(-2.051,2.649,-.045),.052,iron,M)
        # Hanging hammered tankard silhouette
        with b.at((1.764,1.982,3.184)):
            for s in D:b.rod((s*.276,.253,0),(s*.276,.779,-.165),.024)
            b.cut([(-.459,-.25),(-.462,.356),(.446,.356),(.461,-.25),(0,-.473)],0,.103,oak,W,.021)
            b.disk((0,0,.049),.329,.043,tar,M)
            b.disk((.097,.028,.093),.13,.046,brass,M)
            b.disk((.097,.028,.122),.084,.023,tar,M)
            b.block((-.038,0,.13),(.224,.313,.044),'cca56b',M,.009)
            b.block((-.038,.159,.134),(.278,.054,.061),brass,M,.009)
    with b.at((1.898,4.227,-1.834),(0,0,-2)):
        b.block((0,1.064,0),(.737,2.522,.739),wet,S,.035)
        if not lo:
            for i in range(6):
                b.row(-.433,.433,.361+i*.324,.33,0,.836,1+i%2,shale if i<4 else wet)
        b.block((0,2.34,0),(1.043,.241,1.057),wet,S,.042)
        b.block((0,2.534,0),(.809,.169,.815),'252528',S,.03)
    if lo:return
    for x in (-2.69,-2.43,2.956,3.11):
        b.weeds((x,.02,3.129),.92)
    for x in (-2.421,2.426):
        for j in range(4):
            b.stain(x+b.u()*.081,2.277,3.001,b.u(.21,.91),b.u(.006,.019))
    b.colbox((.51,1.34,-.981),(4.933,4.96,4.174))
    b.colbox((.22,-.367,2.071),(5.841,1.454,2.274))
    b.colbox((0,-.382,3.334),(2.158,1.188,.43))
    for s in D:
        b.colbox((s*2.427,1.385,2.882),(.25,2.716,.272))
        with b.at((.51+s*1.467,4.623,-.947),(0,0,-38*s)):b.colbox(O,(3.84,.31,5.116))
    with b.at((.241,3.134,2.196),(18,0,0)):b.colbox(O,(6.073,.312,2.776))
    with b.at((-2.648,2.792,-1.03),(0,0,24)):b.colbox(O,(2.062,.244,4.381))
    b.colbox((-3.361,1,-1.029),(.224,2.489,3.941))
    b.colbox((1.971,5.568,-1.836),(.906,2.454,.915))




def tower(b):
    lo=b.low
    b.tower=True
    b.block((0,1.463,0),(3.608,5.244,3.608),wet,'ashlar',.04,.78)
    for i in range(4):
        with b.at(r=(0,i*90,0)):
            if not lo:
                for j in range(8):
                    t=1.799-j*.047
                    b.row(-t-.063,t+.063,.239+j*.486,.489,t-.093,.359,3+j%2,b.pick(['696561','625f59',shale]))
                b.block((0,2.331,1.715),(.174,1.09,.23),tar,S,.02)
                b.block((0,1.761,1.767),(.483,.129,.211),ash,S,.015)
                b.block((0,2.9,1.681),(.496,.152,.216),ash,S,.018)
                b.weeds((1.318,0,1.916),1.35)
            b.block((0,4.012,1.462),(3.272,.272,.414),'7c776b',S,.034)
            b.block((1.287,6.476,1.287),(.352,5.106,.352),heart,W,.041)
            b.beam((-1.337,4.418,1.291),(1.338,8.539,1.291),.247,oak,W,v=.03)
            b.beam((1.339,4.42,1.136),(-1.338,8.648,1.136),.207,heart,W,v=.022)
            b.beam((-1.294,6.565,1.324),(-1.917,8.882,2.303),.283,oak,W,v=.028)
            if not lo:
                b.beam((1.291,6.76,1.301),(1.918,8.896,2.261),.235,heart,W,v=.024)
                for y in (4.349,8.581):
                    b.block((0,y,1.318),(3.116,.243,.287),oak,W,.029)
                for y in (4.56,6.48,8.24):
                    b.block((1.287,y,1.287),(.391,.211,.394),iron,M,.016)
                    b.peg((1.287,y,1.496),.061)
                b.disk((0,6.482,1.431),.134,.064,iron,M,12)
                b.peg((0,6.482,1.476),.056)
            b.block((0,8.854,2.308),(5.031,.349,.269),heart,W,.029)
            # Front and side of the lantern room
            b.glass((0,10.417,1.513),1.556,1.28)
            if not lo:
                for s in D:
                    b.block((s*1.357,10.439,1.512),(.223,2.523,.231),heart,W,.021)
                    b.block((s*.449,10.391,1.609),(.062,1.267,.088),oak)
                    b.beam((s*1.32,10.9,1.551),(s*1.343,11.661,2.326),.141,oak,W,v=.015)
                b.block((0,11.349,1.541),(3.12,.164,.198),heart,W,.028)
            # Gap in the rear corner of the east parapet at the bridge.
            start=-2.45
            end=1.358 if i==1 else 2.45
            b.block(((start+end)/2,9.988,2.423),(end-start,.139,.193),oak,W,.019)
            if lo:
                b.block(((start+end)/2,9.491,2.413),(end-start,.98,.152),heart)
            if not lo:
                for x in np.linspace(start+.11,end-.11,4):
                    b.block((x,9.478,2.418),(.172,1.253,.186),heart,W,.017)
                    b.block((x,10.021,2.418),(.192,.151,.22),iron,M,.011)
                for j in range(9):
                    x=start+(end-start)*(j+.5)/9
                    with b.at((x,9.331+b.u()*.052,2.391),(0,0,b.u()*3)):
                        b.block(O,((end-start)/9-.025,b.u(.678,1.04),.11),b.vary(oak),W,.008 if j%3==0 else 0)
                        if j%2:b.peg((0,-.224,.067))
    b.block((0,9.085,0),(5.062,.267,5.058),oak,W,.023)
    b.block((0,10.44,0),(2.984,2.479,2.984),'665043',W,.036)
    b.block((0,11.602,0),(5.173,.208,5.162),heart,W,.024)
    b.block((0,12.224,0),(5.378,1.089,5.378),slate,'slates',.025,.519)
    if not lo:
        for i in range(4):
            with b.at(r=(0,i*90,0)):
                b.beam((1.374,12.797,1.374),(2.693,11.695,2.693),.136,edge,M,v=.014)
                for j in range(4):
                    t=2.675-j*.324
                    n=12-j
                    for k in range(n):
                        with b.at(((2*k+1-n)*(t-.079)/n,11.869+j*.271,t-.104),(39.8,0,0)):
                            b.block(O,(2*(t-.099)/n-.009,.078,.487),b.vary('47484b'),'slates')
    b.block((0,12.828,0),(2.853,.233,2.851),iron,M,.033)
    b.lat((0,12.917,0),[(0,0),(.746,0),(.857,.242),(1.303,.528),(1.305,.646),(1.13,.671),(1.063,.554),(0,.554)],iron,M,10 if lo else 32)
    if not lo:
        b.lat((0,12.919,0),[(1.188,.432),(1.259,.435),(1.277,.504),(1.213,.513)],brass,M)
        for a in angles(12):
            with b.at((0,13.52,0),(0,degrees(a),0)):
                b.beam((0,-.111,1.181),(0,.518,1.462),.129,iron,M,v=.017)
                b.lump((0,.02,.766),(.331,.164,.337),'2f2927','cinders',8)
    for s in D:
        b.rod((s*2.15,8.178,2.55),(s*2.15,8.841,2.391),.054)
        b.lamp((s*2.15,8.03,2.55),1.42)
    # Three flights. Each has ten treads, .307 m rise and .32 m going.
    rise=3.073
    for i in range(3):
        x=2.481+1.19*i
        with b.at((x,rise*i,0),(0,180*i,0)):
            if lo:b.beam((0,-.042,1.6),(0,rise-.082,-1.6),.244,oak,W,1.13)
            else:
                for j in range(10):
                    y=(j+1)*rise/10
                    b.block((0,y-.082,1.44-.32*j),(1.138,.164,.352),b.vary(oak),W,.014)
                    b.colbox((0,y-.109,1.44-.32*j),(1.131,.218,.322))
                for s in D:
                    b.beam((s*.436,-.089,1.615),(s*.436,rise-.1,-1.603),.248,heart,W,.163,.014)
                if i==2:
                    for j in range(4):
                        b.block((.546,j*rise/3+.31,1.6-j*3.2/3),(.116,1.25,.118),oak,W,.011)
                    b.beam((.546,.901,1.603),(.546,rise+.901,-1.606),.11,oak,W,v=.015)
    for x,y,z,w in ((3.076,rise,-2.147,2.351),(4.267,rise*2,2.192,2.351),(3.944,rise*3,-2.155,3.038)):
        b.block((x,y-.127,z),(w,.254,1.132),oak,W,.028)
        b.block((x,y+.797,z*1.207),(w,.124,.148),oak,W,.017)
        for s in D:
            t=x+s*(w/2-.099)
            if lo:b.block((t,y+.373,z*1.207),(.14,.91,.15),heart)
            if not lo:
                b.block((t,y-.179,z),(.184,.209,1.201),heart)
                b.block((t,y+.343,z*1.207),(.142,1.043,.149),heart,W,.016)
                b.beam((t,y-1.27,z),(t-s*.817,y-.194,z),.158,oak,W,v=.019)
            if y==rise*2 or s>0:
                b.block((t,y/2-.588,z),(.207,y+1.036,.207),heart,W,.019)
                if not lo:
                    b.stone((t,.051,z),(.362,.692,.356))
                    b.colbox((t,y/2-.588,z),(.207,y+1.036,.207))
        if not lo:b.colbox((x,y-.127,z),(w,.254,1.132))
    b.beam((4.169,.293,-2.147),(5.326,5.201,-2.147),.167,heart,W,v=.012)
    b.beam((3.192,1.009,2.192),(5.343,5.81,2.192),.17,oak,W,v=.012)
    b.beam((1.43,1.389,-1.523),(2.338,2.931,-2.128),.232,heart,W,v=.017)
    b.beam((5.355,.212,-2.147),(4.132,2.918,-2.147),.168,oak,W,v=.014)
    b.beam((5.339,2.36,2.192),(3.197,5.64,2.192),.147,heart,W,v=.013)
    if lo:return
    b.colbox((0,1.56,0),(3.437,5.304,3.437))
    b.colbox((0,6.404,0),(2.984,4.894,2.984))
    b.colbox((0,8.994,0),(5.037,.45,5.056))
    b.colbox((0,10.421,0),(3.203,2.411,3.201))
    b.colbox((0,11.684,0),(5.3,.266,5.3))
    b.colbox((0,12.314,0),(3.793,1.062,3.779))
    b.colbox((0,13.13,0),(2.388,.84,2.398))



def troll(b):
    lo=b.low
    def bed(p,d,c='777267',angle=0,grade=None,n=17,sq=.67):
        prof=[(-1,.59),(-.83,.81),(-.47,.97),(-.13,1),(.02,.967),(.09,1),(.64,.92),(.89,.77),(1,.51)]
        colors=[tint(c,f) for f in (.46,.72,.84,1,.67,.92,1.08,1.14,.98)]
        if grade:colors[-2:]=[grade,moss]
        with b.at(p,(0,0,angle)):
            b.lump(O,d,c,R,n,sq,.104,.065,prof,colors if not lo else None)
    bed((0,1.54,-.681),(2.199,1.891,1.731),'68655c',-4,mire,24)
    bed((-.201,1.454,.433),(1.566,1.433,1.245),'7e776b',7,None,19,.8)
    bed((-.158,2.723,-.484),(2.328,.888,1.583),'706f66',3,mire)
    for s in D:
        with b.at(k=(s,1,1)):
            bed((1.488,.854,.457),(1.128,1.034,1.379),'77736a',-12,None,15)
            bed((1.922,1.122+s*.178,1.351),(.857,1.335+s*.15,.915),'8a8275',-16,'666338',18)
            bed((2.347,.518,2.096),(.767,.621,1.001),'67655b',-8,None,14)
            if not lo:
                for i in range(4):
                    bed((1.851+i*.342,.453-i*.045,2.917-.081*i),(.264-i*.019,.419-i*.036,.43-i*.03),'847c6b',-4,None,8)
                for j in range(8):
                    x=b.u(1.137,2.964);z=b.u(-2.151,-.658)
                    b.lump((x,.218,z),(.57,.55,.529),b.vary(shale),R,10,.54,.26,.184)
                    b.weeds((x,.404,z),1.24)
                b.weeds((2.652,.052,1.456),1.04)
    bed((1.933,2.77,-.216),(.884,1.048,1.096),'6f6d62',-19,moss)
    bed((2.46,2.01,.236),(.689,.884,.895),'807971',14)
    with b.at((1.568,1.961,1.061),(0,39,0)):
        bed(O,(1.251,.505,.565),'726f65',4)
    bed((.618,1.702,1.883),(.677,.431,.578),'827d6e',10)
    bed((-2.028,2.224,-.09),(.86,1.198,.982),'716b62',-9,mire)
    bed((-2.121,2.46,.927),(.646,1.061,.714),'7e776c',-22)
    bed((-1.751,2.827,1.491),(.622,.488,.577),'777263',-12)
    # The last mouthful, half a cap still in the fingers.
    with b.at((-1.364,2.939,1.778),(17,0,-34)):
        b.rod((0,-.199,0),(0,.423,0),.11,'b2a389',R,6 if lo else 12,.089)
        b.lump((0,.362,0),(.329,.158,.331),'996245',R,14,.8,.092,profile=[(-1,.88),(-.52,1),(.576,.78),(1,.37)])
    with b.at((-.075,1.933,1.967),(8,0,3)):
        b.lat(O,[(0,-.32),(.438,-.319),(.798,.013),(.84,.184),(.756,.197),(.454,-.154),(0,-.154)],'5a4536',W,7 if lo else 32)
        if not lo:
            b.lat(O,[(.79,.041),(.823,.038),(.836,.098),(.809,.091)],'97714c',M)
            for j in range(8):
                b.lump((b.u()*.478,.085,b.u()*.445),(.199,.203,.177),b.pick(['7a6954','905644',ash]),R,9)
    if not lo:
        for j in range(4):
            bed((.252+j*.044,1.423+j*.147,2.373+j*.081),(.507-j*.028,.113,.164),'928773',-8,None,9)
            bed((-1.372-j*.217,2.776+j*.049,1.989-j*.026),(.14,.293-.015*j,.156),'8a8274',-22,None,9)
        bed((.648,2.091,2.159),(.142,.351,.211),'8a8274',-33,None,9)
    # Head sunk deep into shoulders, planes of the jaw lead up to deeply set eyes.
    with b.at((-.326,3.689,.358),(10,-13,-7)):
        bed((0,.009,0),(1.381,1.247,1.196),'827e73',2,moss,23)
        bed((0,-.618,.738),(.971,.668,.761),'80796b',-4,None,18)
        bed((0,-.718,1.261),(.746,.251,.361),'746f63',0,None,15)
        for s in D:
            with b.at(k=(s,1,1)):
                bed((.82,-.138,.834),(.497,.444,.467),'888174',18,None,12)
                bed((.589,.375,.94),(.743,.277,.483),'908774',9,mire,13)
                if not lo:
                    bed((.57,.078,1.178),(.353,.18,.156),'3b3833',8,None,11)
                    bed((.577,.027,1.293),(.303,.074,.074),'827966',8,None,9)
                    bed((1.31,.107,0),(.405,.266,.279),'837d70',34,None,9)
                    b.loft([((.619,-.718,1.506),.142,.155),((.664,-.543,1.541),.109,.104),((.693,-.301,1.457),.031,.035)],'lightrock','b1a58c',10,False)
        bed((0,.022,1.288),(.324,.573,.39),'877e6d',2,None,14)
        bed((0,-.207,1.508),(.474,.302,.361),'958977',3,None,16)
        if not lo:
            for s in D:b.lump((s*.244,-.351,1.768),(.116,.058,.059),'473e35',R,9)
            b.rope([(-.585,-.56,1.483),(-.319,-.543,1.559),(.21,-.578,1.562),(.682,-.524,1.433)],.039,'35312d',R)
    # A birch rooted in a split in the right scapula.
    trunk=[(1.529,3.048,-.483),(1.843,3.881,-.453),(2.279,4.351,-.573),(2.202,5.064,-.488),(2.611,5.724,-.559)]
    b.loft([(p,r,r) for p,r in zip(trunk,[.248,.153,.115,.074,.027])],'palebark','c6bba6',5 if lo else 11,False)
    for j,(x,y,z) in enumerate([(2.677,5.13,-.37),(1.568,5.319,-.734),(2.511,5.741,-.646),(2.523,4.868,.26)]):
        a=trunk[2+j%2];p=(x,y,z)
        b.rod(a,p,.068,'afa18a','palebark',5,.019)
        if lo:b.lump(p,(.736,.453,.731),moss,'forest',6)
        else:
            for k in range(5):
                q=(x+b.u()*.435,y+b.u()*.24,z+b.u()*.594)
                b.rod(p,q,.027,heart,W,5,.012)
                for i in range(11):
                    t=b.u()*pi
                    b.card(q,(cos(t),b.u(-.44,.84),sin(t)),(-sin(t),.19,cos(t)),b.u(.352,.678),b.u(.412,.644),'broad',b.pick(['878342','ada451','625f32',moss]),(cos(t),1,sin(t)),wind=.41)
    if lo:return
    for j in range(3):
        for f in (.23,.49,.81):
            p=A(trunk[j])*(1-f)+A(trunk[j+1])*f
            b.lump(p,(.192-j*.04,.021,.158-j*.035),wet,'bark',7)
    for i in range(8):
        p=(1.754,3.651,-.45);a=i*.785
        b.rope([p,(1.947+.43*cos(a),3.673,-.36+.473*sin(a)),(1.86+.801*cos(a),3.145,-.376+.897*sin(a))],.064,'8d8067','palebark',6)
    # Trace real bedding planes across the sculpt, even where two masses meet.
    for d in b.k['s']:
        if d['u2'][0,0,0]!=L[R]:continue
        x,y,z=d['p'].transpose(2,0,1)
        q=y+.142*x-.085*z+.045*np.sin(x*4+z*2)
        d['c'][...,:3]*=(.963+.118*np.sin(q*14)-.39*(np.sin(q*7)>.916))[...,None]
        up=d['n'][...,1];pat=np.sin(x*5+y*4)+np.sin(z*8-x*3)+.33*np.sin(x*18+y*29)
        d['c'][...,:3]=np.where(((up>.42)&(pat>.59))[...,None],hexc(moss)*(.71+pat[...,None]*.22),d['c'][...,:3])
    # Follow the exposed surface with broken, tapering seams.
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    v=np.concatenate([d['p'] for d in b.k['s'] if d['u2'][0,0,0]==L[R]]).reshape(-1,3)
    tree=BVHTree.FromPolygons(v.tolist(),np.arange(len(v)).reshape(-1,3).tolist(),all_triangles=True)
    for line in [[(2.14,2.39),(2.201,1.984),(2.05,1.89),(2.23,1.514),(2.163,1.297)],
                 [(-2.088,1.934),(-1.961,1.739),(-2.132,1.559),(-2.023,1.09)],
                 [(.067,4.689),(.153,4.471),(.045,4.317),(.231,4.044)],
                 [(2.05,1.89),(1.754,1.923),(1.558,1.805)],[(.02,1.44),(-.041,1.215),(.084,.882)]]:
        last=None
        with b.detail():
            for i,(a,t) in enumerate(zip(line,line[1:])):
                for x,y in np.linspace(a,t,6,endpoint=False):
                    point=tree.ray_cast(Vector((x,y,4)),Vector((0,0,-1)))[0]
                    if point is not None:
                        if last is not None and (point-last).length<.19:
                            b.rod(last,point,.024-i*.004,'312f2b',R,4,.013)
                        last=point
    for p,d in [((0,1.62,-.44),(4.765,3.445,3.291)),((-.28,3.747,.386),(2.398,2.292,2.286)),((0,1.44,1.603),(2.131,1.318,1.809))]:
        b.colbox(p,d)
    for s in D:
        b.colbox((s*2.017,1.056,1.267),(1.525,2.275,1.746))
        b.colbox((s*2.275,.386,2.47),(1.467,.815,1.374))



def wheel(b,p,r,cheap=False,broken=False):
    lo=b.low
    with b.at(p,k=r):
        n=12 if lo else 24
        with b.at(r=(90,0,0)):
            if broken and not lo:
                for i in range(18):
                    a=i*pi/12
                    with b.at(r=(0,degrees(a),0)):
                        b.block((0,0,.881),(.239,.184,.156),b.vary(oak))
                        b.block((0,0,.977),(.273,.191,.049),iron,M)
            else:
                if not lo and not cheap:
                    b.lat(O,[(.813,-.103),(.966,-.103),(.966,.103),(.813,.103),(.813,-.103)],oak,W,n)
                    b.lat(O,[(.946,-.115),(.983,-.115),(1,-.096),(1,.096),(.983,.115),(.946,.115)],iron,M,n)
                else:b.lat(O,[(.807,-.095),(1,-.095),(1,.095),(.807,.095),(.807,-.095)],iron,M,n)
            if not lo:
                b.lat(O,[(0,-.183),(.193,-.183),(.209,.168),(.152,.201),(0,.201)],heart,W,12 if cheap else 16)
                b.lat(O,[(.161,.165),(.196,.168),(.196,.229),(0,.229)],iron,M,12)
                b.rod((0,.204,0),(0,.26,0),.084,brass,M,8)
        for j in range(3 if lo else 5):
            with b.at(r=(0,0,j*(60 if lo else 36)+6)):
                b.block(O,(1.698,.102,.095),b.vary(oak),W,0 if cheap or lo else .011)
                if not lo and not cheap:
                    for s in D:
                        with b.detail():b.rod((.888*s,0,.082),(.888*s,0,.124),.039,brass,M,4)
def wagon(b):
    lo=b.low;pine='3f514d';cloth='826248'
    b.block((-.014,1.028,0),(5.391,.239,2.563),heart,W,.033)
    for x in (-1.739,1.69):
        b.block((x,.79,0),(.232,.288,3.133),heart,W,.018)
        for s in D:
            with b.at((x,.759,s*1.422),(0,180 if s<0 else 0,0)):wheel(b,O,.761)
    b.block((.204,1.999,0),(4.214,1.771,2.263),pine,W,.018)
    for s in D:
        with b.at((.207,0,s*1.154),(0,180 if s<0 else 0,0)):
            b.glass((.771*s,2.159,.054),.842,.885)
            if lo:
                b.block((-.769*s,1.661,.174),(.818,.586,.449),'725341','leather')
                b.beam((-1.951*s,1.296,.079),(-.179*s,2.741,.079),.121,oak,W)
            if not lo:
                for i in range(9):
                    y=1.27+i*.183
                    b.block((0,y,0),(4.26,.176,.092),b.vary(pine,.32),W,.009 if i%2 else 0)
                    for j in range(3):
                        x=b.u(-1.94,1.811);dx=b.u(.057,.364)
                        with b.detail():b.cut([(x,y-.088),(x+dx,y-.083),(x+dx*.239,y-.057)],.049,.009,b.pick([split,oak,'786144']))
                for x in (-2.047,-.089*s,2.044):
                    b.block((x,2.001,.058),(.132,1.8,.118),heart,W,.014)
                    for y in (1.412,2.684):
                        b.block((x,y,.067),(.171,.221,.147),iron,M,.009)
                        b.peg((x,y,.152))
                b.block((0,1.223,.072),(4.363,.13,.173),oak,W,.017)
                b.beam((-1.951*s,1.296,.079),(-.179*s,2.741,.079),.121,oak,W,v=.015)
        b.block((-.016,2.914,s*1.26),(5.317,.164,.172),heart,W,.02)
        b.lamp((-2.691,2.129,s*1.119),.934)
        b.beam((-2.58,2.641,s*1.082),(-2.736,2.441,s*1.113),.068,iron,M)
        b.block((-2.563,2.014,s*1.088),(.135,1.884,.138),oak,W,.021)
        if not lo:
            b.block((-2.243,1.611,s*1.093),(.669,.092,.09),heart,W,.013)
            b.block((-2.241,1.288,s*1.088),(.702,.236,.114),oak,W,.014)

    # Arched roof of tarred laths, bent iron hoops and a patched cloth cover.
    with b.at((.183,2.798,0),(0,90,0)):
        n=8 if lo else 20
        b.cut([(1.182*cos(a),.883*sin(a)) for a in np.linspace(0,pi,n+1)],0,4.237,pine)
        for i in range(n):
            a,h=i*pi/n,(i+1)*pi/n
            def arc(r):return [(1.389*r*cos(t),1.031*r*sin(t)) for t in (a,h)]
            with b.at((0,0,-.246)):
                b.cut(arc(1)+arc(.884)[::-1],0,5.412,b.vary('514641',.16),W)
                if not lo:
                    for z in (-2.646,-1.799,.034,2.637):
                        b.cut(arc(1.043)+arc(.916)[::-1],z,.109,iron,M)
        b.glass((0,-.627,2.141),.878,.881)
        if not lo:
            b.block((0,-.742,-2.166),(1.211,1.893,.124),tar,W,.024)
            for j in range(6):
                b.block(((j-2.5)*.161,-.736,-2.235),(.152,1.823,.085),b.vary(oak),W,.012)
            for y in (-.347,-1.424):b.block((0,y,-2.312),(1.071,.071,.075),iron,M)
            b.disk((0,-.426,-2.326),.282,.064,brass,M)
            b.disk((0,-.426,-2.367),.213,.043,'302c2a',M)
            b.disk((.365,-.898,-2.316),.075,.097,brass)
            for i in range(11):
                b.stain(b.u(-1.11,1.11),-1.339,2.106,b.u(.06,.314),.015,oak)
            b.block((0,-1.372,2.249),(1.933,.426,.441),heart,W,.03)
            b.block((0,-1.148,2.249),(2.015,.094,.506),oak,W,.012)
            for s in D:b.block((.689*s,-1.382,2.465),(.114,.484,.063),iron,M,.008)
    for j in range(3):
        b.block((-2.771+j*.203,.294+j*.294,0),(.291,.113,1.061),oak,W,.015)
    for s in D:b.beam((-2.933,.1,.458*s),(-2.124,1.101,.458*s),.125,heart,W,v=.016)
    if not lo:
        for s in D:
            for x in (-1.688,-.451,.364,1.623):
                with b.at((x,2.841,1.208*s),(0,180 if s<0 else 0,0)):
                    for i in range(3):b.stain(b.u()*.082,0,0,b.u(.11,.519),.011,'343a32')
    # Rolled bedding, two panniers, a copper kettle, smoke jack.
    with b.at((-.628,3.926,-.082),(0,0,90)):
        b.rod((0,-.923,0),(0,.91,0),.305,cloth,F,7 if lo else 24,smooth=not lo)
        if not lo:
            for y in (-.68,.579):b.lat(O,[(.299,y),(.325,y),(.325,y+.076),(.302,y+.076)],tar,'leather')
    b.rod((1.539,3.231,-.571),(1.539,4.338,-.571),.144,iron,M,6 if lo else 24,smooth=not lo)
    b.rod((1.539,4.278,-.571),(1.539,4.393,-.571),.241,edge,M,6 if lo else 24,.097)
    if lo:return
    for s in D:
        with b.at((-.769,1.661,1.433*s),(0,180 if s<0 else 0,0)):
            b.lump(O,(.422,.337,.247),'725341','leather',10,.4,.071)
            b.block((0,.114,.19),(.804,.224,.104),'927151','leather',.025)
            for i in D:
                b.block((i*.24,0,.248),(.067,.537,.061),heart,'leather',.009)
                b.block((i*.24,.026,.281),(.113,.094,.046),brass,M,.013)
                b.beam((i*.24,.214,.249),(i*.24,.29,-.278),.068,heart,'leather')
    for x,r in ((.108,.213),(-.274,.147)):
        with b.at((x,1.713,1.507),k=r):
            b.lat(O,[(0,-1),(.71,-1),(1,-.68),(.96,.054),(.773,.38),(.84,.488),(.68,.538),(.609,.317),(0,.276)],'996040',M)
            b.rope([(-.879,.145,0),(-.79,.953,0),(0,1.49,-.293),(.79,.953,0),(.879,.145,0)],.071,iron,M)
            b.rod((0,1.49,-.25),(0,1.49,-1.798),.099)
    b.colbox((.132,2.225,0),(4.449,2.462,2.452))
    b.colbox((-.05,3.466,0),(5.359,.586,1.519))
    b.colbox((-.027,1.03,0),(5.37,.247,2.618))
    for s in D:
        for x in (-1.739,1.69):b.colbox((x,.712,1.419*s),(1.302,1.426,.233))
    for j in range(3):b.colbox((-2.771+j*.203,.294+j*.294,0),(.301,.113,1.061))




def balloon(b):
    lo=b.low
    # Twelve sewn gores. Narrow valleys follow the load tapes.
    prof=[(4.843,1.132),(5.152,1.233),(5.496,1.484),(5.937,1.848),(6.46,2.306),(7.102,2.821),
          (7.811,3.396),(8.678,4.016),(9.586,4.531),(10.532,4.893),(11.576,5.006),(12.674,4.948),
          (13.703,4.707),(14.733,4.283),(15.716,3.654),(16.581,2.811),(17.245,1.797),(17.593,.87),(17.644,.497)]
    n=16 if lo else 48
    ids=[0,3,6,8,10,12,14,16,18] if lo else list(range(len(prof)))
    V=[]
    for j in ids:
        y,r=prof[j]
        a=angles(n)
        fold=0 if lo else (.035+.039*max(0,(9-y)/5))*np.cos(a*12)+.008*np.cos(a*24)
        rad=r*(1-fold)
        V.append(np.stack((rad*np.cos(a),y+.025*np.cos(a*12),rad*np.sin(a)),1))
    V=A(V);N=norm(np.cross(np.gradient(V,axis=0),np.roll(V,-1,axis=1)-np.roll(V,1,axis=1)))
    T=[];Ns=[];C=[];U=[]
    golds=['ad733b','b47c40','b68245','ab753b','a97037','b1783c','a9713a','af793e','b37a40','b37b42','ad753a','b58143']
    for j,k in enumerate(ids[:-1]):
        for i in range(n):
            g=int(i*12/n)
            c=golds[g]
            if k<4 or k>=15:c='696660'
            if k<2 or k>=17:c='413d37'
            if (g in (1,2,7) and 4<=k<10) or (g in (5,10,11) and k>=12):c='989082'
            if (g,k) in ((3,9),(4,6),(8,12),(0,11),(2,13),(6,10),(10,9)):c='77503a'
            q=b.vary(c,.062)
            for f in (((0,0),(1,0),(1,1)),((0,0),(1,1),(0,1))):
                t=[(j+h,(i+a)%n) for h,a in f]
                T.append([V[p] for p in t]);Ns.append([N[p] for p in t])
                U.append([((i+a)*24/n,-prof[ids[j+h]][0]) for h,a in f])
                C.append([q*(.72 if not lo and p[1]%4==0 else 1) for p in t])
    b.tri(T,Ns,U,F,A(C))
    b.lat((0,17.572,0),[(.81,0),(.671,.17),(0,.17)],iron,M,12 if lo else 32)
    b.lat((0,4.81,0),[(1.129,.091),(1.142,-.016),(.984,-.016),(.901,.43),(.698,.743),(0,.743)][::-1],tar,M,12 if lo else 32)
    if not lo:
        for i in range(0,48,4):
            b.rope([v[i]*[1.008,1,1.008] for v in V],.035,'503e2d','leather',6)
        for j in (1,4,15):
            b.rope([V[j,i%48]*[1.004,1,1.004] for i in range(49)],.041,'524436','leather',5)
        for i in range(0,48,4):
            b.rope([V[8,(i+k)%48]*[1.006,1,1.006]+[0,-.244*sin(pi*k/4),0] for k in range(5)],.038,'836443','leather',5)
        # Cloth repairs follow the actual silk; whip stitches across the joins.
        for g,j in ((3,9),(4,6),(8,12),(0,11),(2,13),(6,10),(10,9)):
            for u in (j,j+1):
                for i in range(4*g,4*g+4):
                    for t in (.25,.75):
                        p=V[u,i]*(1-t)+V[u,i+1]*t
                        d=norm(V[u+1,i]-V[u-1,i])*.069
                        b.rod(p-d,p+d,.016,'bea17a',F,4)
        for i in range(0,48,4):
            p=V[8,i]*[1.007,1,1.007]
            b.rod(p-[0,.106,0],p+[0,.106,0],.075,brass,M,9)
    # Suspended burner, copper shield and spar.
    b.lat((0,3.824,0),[(0,0),(.422,0),(.55,.186),(.567,.435),(.42,.5),(0,.5)],'805034',M,8 if lo else 32)
    b.rod((0,4.272,0),(0,4.706,0),.329,'ff9039',P,8 if lo else 24,.461,not lo,e=1.35)
    if not lo:
        for j in range(3):
            y=4.312+j*.164
            b.lat(O,[(.453,y),(.552,y),(.552,y+.052),(.453,y+.052)],iron,M)
        for a in angles(8):
            b.rod((.43*cos(a),4.12,.43*sin(a)),(.636*cos(a),4.836,.636*sin(a)),.043)
    for i,a in enumerate(angles(4)+pi/4):
        def point(r,y):return (r*cos(a),y,r*sin(a))
        b.rod(point(1.128,1.259),point(1.193,4.926),.071,heart,W,5 if lo else 9)
        b.rod(point(1.169,3.899),point(.286,3.991),.047,iron,M)
        b.rope([point(1.115,1.333),point(4.879,.15)],.047,'967653','leather',4 if lo else 7)
        b.rod(point(4.94,-1.034),point(4.86,.369),.103,oak,W,6)
        if not lo:
            for k in (-1,1):
                t=a+k*pi/12
                b.rod(point(1.127,1.309),(1.111*cos(t),4.93,1.111*sin(t)),.029,'a38454','leather')
            b.rod(point(4.878,.092),point(4.867,.217),.13,iron,M,9)
            b.rod(point(1.158,1.51),point(1.16,1.816),.091,brass,M,10)
    b.block((0,.137,0),(1.964,.265,1.964),heart,W,.034)
    for i in range(4):
        with b.at(r=(0,90*i,0)):
            b.block((0,.814,.906),(1.922,1.234,.137),'885933',W,.023)
            if not lo:
                for j in range(12):
                    b.block((0,.293+.094*j,.952),(1.905,.081,.12),b.vary('a47a4d'),W,.013)
                for j in range(9):
                    b.block(((j-4)*.229,.798,1.014),(.056,1.167,.047),heart,'leather')
                b.block((0,1.427,.935),(2.139,.147,.197),oak,W,.019)
            for s in D:
                with b.at((s*.586,.841,1.127 if lo else 1.158),(0,0,s*8)):
                    if lo:b.block(O,(.464,.747,.366),'ab9471',F)
                    else:
                        b.loft([((0,y,0),r,r*.78) for y,r in [(-.401,.157),(-.322,.244),(.064,.212),(.284,.092),(.333,.073),(.461,.142)]],F,b.vary('b39c77'),12,True,sq=.79)
                        b.rod((0,.267,0),(0,.351,0),.112,heart,'leather',9)
                        b.rope([(0,.316,0),(0,.656,-.103),(0,.62,-.393)],.026)
    if lo:return
    # Brass telescope and inclinometer over the forward rim.
    b.rod((0,1.422,.92),(0,1.953,.956),.066,brass,M,16)
    with b.at((0,1.921,.932),(68,28,0)):
        b.lat(O,[(0,-.568),(.087,-.568),(.087,-.243),(.122,-.243),(.14,.463),(.171,.464),(.171,.581),(.13,.604),(0,.604)],brass,M)
        b.rod((0,.592,0),(0,.612,0),.132,'26252b',M,24)
        for y in (-.25,.322):b.rod((0,y,0),(0,y+.077,0),.156,iron,M,24)
    b.rod((0,1.629,.924),(0,1.629,1.081),.072,iron,M,12)
    b.disk((0,1.629,1.073),.178,.051,brass)
    b.disk((0,1.629,1.106),.139,.042,bone,P)
    b.beam((-.032,1.594,1.137),(.087,1.711,1.137),.023,tar,M)
    for s in D:
        with b.at((s*1.198,0,.042)):
            b.lump((0,1.186,0),(.171,.227,.276),heart,'leather',9)
            b.beam((0,1.296,0),(-s*.252,1.48,0),.084,oak,W,v=.014)
    b.colbox((0,.724,0),(2.127,1.447,2.088))
    b.colbox((0,4.372,0),(2.203,1.051,2.21))
    b.colbox((0,7.454,0),(4.544,5.214,4.536))
    b.colbox((0,12.293,0),(7.814,6.811,7.814))
    b.colbox((0,16.161,0),(4.214,2.474,4.215))


def bench(b):
    lo=b.low
    for s in D:
        x=s*1.162
        b.stone((x,.17,0),(.469,.564,.813),shale)
        b.block((x,.479,0),(.238,.147,.922),heart,W,.019)
        with b.at((x,.38,-.276),(-12,0,0)):
            b.block((0,.482,0),(.168,1.226,.158),oak,W,.02)
            b.block((0,1.043,0),(.191,.115,.183),iron,M,.012)
            if not lo:
                b.beam((0,.11,.451),(0,.609,.016),.108,heart,W,v=.011)

        if not lo:
            b.weeds((x+.15*s,.021,.226),.822)
            for i in range(7):
                b.lump((x+.26*s,.057,b.u()*.375),(.121,.113,.144),b.pick([mire,'726a4b']),R,7)
    for j in range(3):
        with b.at((0,.591,-.169+j*.221),(0,b.u(),b.u()*.45)):
            b.block(O,(3.298+j*.054,.122,.209),b.vary('815a40'),W,.014)
            if not lo:
                for s in D:b.rod((s*1.165,.055,0),(s*1.165,.069,0),.027,edge,M,8)
    with b.at((.013,1.052,-.301),(-12,0,-1.17)):
        for s in D:
            b.block((0,s*.149,0),(3.355-.092*s,.273,.126),b.vary(oak),W,.021)
            if not lo:
                for t in D:
                    x=t*1.11
                    b.peg((x,s*.149,.072))
                    b.cut([(1.621*t,s*.142),(1.633*t,s*.182),(.937*t,s*.131)],.063,.007,tar)
                for j in range(6):
                    x=b.u()*1.539
                    b.cut([(x,s*.149-.125),(x+.237,s*.149-.123),(x+.039,s*.149-.093)],.062,.01,split)
        b.block((-.741,0,.085),(.109,.603,.051),iron,M,.011)
        if not lo:
            for y in (-.219,.206):b.peg((-.741,y,.115),.023,brass)
    for s in D:
        b.block((s*1.165,.447,0),(.131,.154,.939),iron,M,.014)
        b.beam((s*1.152,.315,0),(s*.684,.557,0),.114,oak,W,v=.012)
    b.block((0,.316,0),(2.736,.158,.159),heart,W,.019)
    with b.at((1.528,.004,.646),(-21,0,7)):
        # An abandoned staff with a ferrule and wrap, resting on the back.
        b.rod(O,(0,1.924,0),.044,heart,'bark',7,.051)
        b.rod((0,1.909,0),(.149,2.198,-.019),.062,oak,'bark',7,.081)
        b.rod((.149,2.198,-.019),(.105,2.296,0),.083,oak,'bark',7,.047)
        if not lo:
            b.rod((0,1.47,0),(0,1.864,0),.067,'86664a','leather',12)
            for y in (1.462,1.827):
                b.rod((0,y,0),(0,y+.044,0),.073,brass,M,16)
            b.rod(O,(0,.164,0),.054,iron,M,12)
    if lo:return
    b.rope([(1.335,1.566,.04),(1.202,1.36,.145),(1.239,1.212,.197),(1.38,1.198,.22),(1.335,1.566,.04)],.015,heart,'leather',6)
    b.colbox((0,.491,0),(3.369,.321,.69))
    b.colbox((0,1.004,-.337),(3.314,.731,.163))
    for s in D:b.colbox((s*1.162,.218,0),(.45,.46,.786))

def broken(b):
    lo=b.low
    # Axle sheared on the road side, opposite wheel still captive.
    with b.at((-.476,.44,0),(21,0,-3)):
        b.block((0,0,0),(2.416,.147,1.511),heart,W,.017)
        b.block((0,-.139,-.239),(.168,.181,1.613),heart,W,.015)
        wheel(b,(0,-.138,-.974),.687,True)
        for s in D:
            z=s*.66
            b.beam((-.933,-.056,z),(2.641,-.039,z),.131,oak,W,v=.012)
            for x in (-1.076,.966):
                b.block((x,.408,z),(.133,.956,.138),heart,W,.013)
                if not lo:b.block((x,.767,z),(.15,.083,.161),iron,M,.008)
            for i in range(3):
                y=.214+i*.222
                if s==1 and i>0:
                    if lo:continue
                    for t in D:
                        a=t*(.236+i*.143)
                        b.cut([(t*1.168,y-.099),(a,y-.099),(a+t*.169,y+.042),(a+t*.061,y+.098),(t*1.169,y+.096)],z,.088,b.vary(oak),W,.012)
                        b.cut([(a,y-.092),(a+t*.191,y+.036),(a-t*.144,y-.059)],z,.068,split)
                else:b.block((0,y,z),(2.334,.207,.093),b.vary(oak),W,.013)
                if s==-1:b.block((-1.129,y,0),(.096,.206,1.347),b.vary(oak),W,.016)
        if not lo:
            for x in (-.755,.229):
                b.lump((x,.298,-.09),(.401,.313,.491),'927557',F,14,.66,.063,.04)
            b.colbox((0,.052,0),(2.359,.221,1.588))
            b.colbox((0,.451,-.666),(2.267,.88,.132))
            for s in D:b.colbox((1.697,-.052,s*.66),(1.733,.167,.139))
        for x in (-1.068,.96):
            b.block((x,.002,0),(.171,.212,1.533),iron,M,.013)
            if not lo:
                for y in (.201,.651):
                    b.block((x,y,.663),(.151,.097,.157),iron,M,.011)
                    b.peg((x,y,.754),.032)
        if not lo:
            for s in D:
                b.rod((2.387,-.033,.66*s),(2.519,-.033,.66*s),.103,iron,M,8)
                b.block((-1.227,.216,.417*s),(.043,.621,.101),iron,M,.012)
                b.beam((-.822,.386,-.583),(.879,.511,-.583),.069,heart)
            for x in (-.755,.229):
                b.rod((x,.441,-.08),(x,.669,-.152),.102,'967652',F,9,.133)
                b.rod((x,.554,-.114),(x,.621,-.142),.122,heart,'leather',12)
                b.rope([(x-.312,.37,.287),(x-.255,.513,.175),(x,.577,-.137),(x+.251,.516,.17),(x+.309,.376,.279)],.019,heart,'leather',6)
    b.stone((-1.379,.117,.564),(.372,.337,.402),wet)
    with b.at((-.558,.225,1.122),(-76,17,-9)):wheel(b,O,.683,True,True)
    b.block((.543,.046,1.045),(1.43,.097,.154),oak,W,.013)
    if lo:return
    b.colbox((-.566,.202,1.124),(1.159,.322,1.104))
    b.colbox((-.443,.697,-.948),(1.28,1.413,.359))
    for i in range(9):
        with b.at((b.u(.509,1.755),.039,b.u(-.486,.704)),(0,b.u()*75,0)):
            b.cut([(-.316,-.04),(.231,-.042),(.317,.042),(-.203,.021)],0,.09,b.pick([split,oak,heart]))
    for x in (-1.559,-1.82,1.562):b.weeds((x,.02,.716),.858)

def cairn(b):
    lo=b.low
    base=[(.019,.101,.759,.336),(-.036,.447,.616,.174),(-.122,.687,.491,.142),(.024,.927,.423,.144),
          (.013,1.164,.341,.154),(-.041,1.393,.267,.114),(.025,1.572,.236,.11),(-.026,1.807,.142,.191)]
    for j,(x,y,w,h) in enumerate(base):
        with b.at((x,y,.037),(b.u()*6,b.u()*17,b.u()*8)):
            b.lump(O,(w,h,w*.718),[shale,'746c5f','88816c',shale,'756957','a5997e','655f55','aca18a'][j],R,13,.71,.158,-.066)
    for x,y,z,r in [(.601,.207,.193,.281),(.733,.443,.242,.163),(.684,.599,.24,.092),(-.489,.204,.378,.166)]:
        b.lump((x,y,z),(r,r*.814,r*.84),ash,R,10)
    if lo:return
    for x,y,z,r in [(-.361,.582,.25,.113),(-.239,.613,.277,.081),(.256,.824,.243,.093),(.137,1.253,.104,.067)]:
        b.lump((x,y,z),(r,r*.396,r*.656),'887f66',R,8)
    for d in b.k['s']:
        x,y,z=d['p'].transpose(2,0,1)
        green=(np.sin(x*17+y*13)+np.sin(z*19-y*7)>.86)&(d['n'][...,1]>.21)
        d['c'][...,:3]=np.where(green[...,None],hexc('737344'),d['c'][...,:3])
    for j in range(14):
        x=b.u(-.56,.734);r=b.u(.044,.129)
        b.lump((x,.048,b.u(.356,.574)),(r,.081,r*.784),b.pick([mire,shale,moss]),R,7)
    for x in (-.578,.307):b.weeds((x,0,.315),.72)
    b.colbox((0,.363,.039),(1.227,.786,.814))
    b.colbox((0,1.049,.037),(.718,.65,.561))
    b.colbox((0,1.607,.037),(.372,.496,.331))

def mile(b):
    lo=b.low
    b.lump((-.019,.011,.06),(.474,.219,.345),wet,R,12)
    with b.at((0,0,.049),(-6,-8,-10)):
        b.block((0,-.441,0),(.574,1.432,.399),shale,S,.041)
        outline=[(-.328,.122),(-.302,1.039),(-.169,1.207),(.164,1.184),(.281,1.018),(.315,.088)]
        b.cut(outline,0,.329,'756f61',R)
        for sign in D:
            with b.at(r=(0,90-90*sign,0)):
                panel(b,outline)
        b.stone((0,.303,0),(.705,.14,.502),'665f51',.053)
        if not lo:b.colbox((0,.044,0),(.596,2.184,.444))
    if lo:return
    for d in b.k['s']:
        x,y,z=d['p'].transpose(2,0,1)
        d['c'][...,:3]*=(.92+.12*np.sin(16*x+12*y)+.11*np.cos(y*8+z*15))[...,None]
    for i in range(13):
        x=b.u()*.394
        b.lump((x,.072,b.u(.181,.349)),(.101,.086,.082),b.pick([mire,moss,'696156']),R,7)
    for x in (-.335,.332):b.weeds((x,.039,.224),.519)




def panel(b,outline):
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    # A battered outer lip, a recessed field, then cut straight into that field.
    frame=A(outline,float)
    inner=A([(-.236,.393),(-.216,.976),(-.117,1.108),(.103,1.104),(.203,.973),(.223,.393)])
    loops=[(frame,.163,shale),(frame*[.873,.928]+[0,.042],.208,'aba088'),(inner,.209,'89806a'),(inner*.936+[0,.043],.184,'5b574a')]
    def ring(a,y,t,z,c):
        for j in range(len(a)):
            b.poly([(*a[j],y),(*a[j-1],y),(*t[j-1],z),(*t[j],z)],[(0,1,2,3)],R,c,orient=False)
    for (a,y,_),(t,z,c) in zip(loops,loops[1:]):ring(a,y,t,z,c)
    # The fork of the old road above three tally cuts.
    fork=[(-.023,.643),(.021,.637),(.021,.798),(.151,.923),(.119,.955),(.021,.866),(.015,1.014),(-.027,1.007),(-.023,.822),(-.127,.912),(-.151,.874),(-.023,.753)]
    holes=[A(fork)]+[A([(x-.042,.489),(x+.002,.487),(x+.054,.592),(x+.011,.602)]) for x in (-.112,-.013,.09)]
    field=loops[-1][0]
    pol=[field]+holes
    def face(pol,z,c):
        points=[[Vector((x,y,z)) for x,y in a] for a in pol]
        tri=tessellate_polygon(points)
        pts=A([tuple(p) for row in points for p in row])
        q=pts[A(tri)];rev=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])[:,2]<0
        q[rev]=q[rev,::-1]
        b.tri(q,None,None,R,c)
    face(pol,.184,'9e9179')
    for h in holes:
        floor=h*.931+h.mean(0)*.069
        ring(h,.184,floor,.167,'615848')
        face([floor],.167,'332f2b')




def cradle(b):
    """What a moored skyship lets down: a slatted floor on four ropes, open to both sides. The floor is y=0, the ring it hangs by 5.2 above"""
    lo=b.low
    for s in D:
        b.block((0,-.20,s*1.52),(3.62,.20,.24),heart,W,.03);b.block((s*.95,-.20,0),(.20,.16,3.1),heart,W,.02)
        for t in D:
            x,z=s*1.66,t*1.52
            b.block((x,.52,z),(.17,1.28,.17),oak,W,.025);b.block((x,1.19,z),(.23,.09,.23),iron,M,.012);b.block((x,-.06,z),(.24,.13,.24),iron,M,.012)
            b.rope([(x,1.2,z),(x*.80,2.3,z*.79),(x*.42,3.8,z*.41),(0,5.18,0)],.034,'8c6f50',n=5 if lo else 8)
    n=6 if lo else 13
    for i in range(n):
        w=3.56/n
        b.block((-1.78+w*(i+.5),-.055,b.u()*.03),(w*.93,.11,3.34+b.u()*.05),b.vary('8a5f3c'),W,.012)
        if not lo:
            for s in D:b.rod((-1.78+w*(i+.5),-.01,s*1.50),(-1.78+w*(i+.5),.012,s*1.50),.022,edge,M,8)
    for t in D:
        for y,r in((1.04,.040),(.56,.030)):b.rope([(-1.66,y,t*1.52),(-.8,y-.07,t*1.54),(0,y-.09,t*1.55),(.8,y-.07,t*1.54),(1.66,y,t*1.52)],r,n=5 if lo else 8)
        if not lo:
            for x in(-1.05,-.35,.35,1.05):b.rope([(x,-.02,t*1.53),(x,.95,t*1.55)],.020,'a5875f',n=6)
    b.lat((0,5.08,0),[(.05,0),(.17,.04),(.17,.18),(.05,.22)],iron,M,8 if lo else 20)
    b.rod((0,5.28,0),(0,5.62,0),.045,brass,M,6 if lo else 10)
    b.block((1.66,1.36,-1.52),(.16,.26,.16),honey,P,.02,e=2.2);b.block((1.66,1.52,-1.52),(.23,.06,.23),iron,M,.01)
    if not lo:
        b.mark('warm',(1.66,1.4,-1.52))
        b.block((-1.15,.24,-.98),(.72,.48,.62),b.vary('7c5636'),W,.03);b.lump((-1.1,.60,-.95),(.34,.16,.27),'b49a6c','fabric',14)
        b.colbox((0,-.15,0),(3.6,.30,3.4))
        for t in D:b.colbox((0,.55,t*1.56),(3.6,1.1,.08))
        b.colbox((-1.15,.24,-.98),(.72,.48,.62))
def davit(b):
    """The arm it hangs from: foot on the deck at y=0, the rope runs off the end of the arm 2.75 out and 6.9 up"""
    lo=b.low
    b.block((0,.14,0),(.72,.28,.72),heart,W,.03);b.beam((0,.1,0),(0,6.5,0),.30,oak,W,v=.035);b.beam((-.55,6.72,0),(2.95,6.92,0),.25,oak,W,v=.03);b.beam((0,4.4,0),(1.75,6.72,0),.17,heart,W,v=.02)
    for y in(.55,2.6,5.9):b.block((0,y,0),(.35,.12,.35),iron,M,.012)
    b.disk((2.75,6.84,0),.27,.13,brass,M,10 if lo else 26);b.disk((0,1.15,.24),.30,.34,heart,W,10 if lo else 22)
    b.rope([(2.75,7.12,0),(1.2,7.03,0),(.05,6.98,.02),(.06,4.,.19),(.05,1.45,.24)],.030,n=5 if lo else 8)
    if not lo:
        b.beam((0,1.15,.42),(.34,1.44,.42),.055,iron,M);b.colbox((0,3.2,0),(.34,6.4,.34))
def ladder(b):
    """A rope ladder over the side of a ship: the rail is y=0, it hangs seven metres, its rungs look along x"""
    lo=b.low
    for s in D:b.rope([(s*.24,.06,-.10),(s*.24,.10,.03),(s*.245,-.5,.09),(s*.25,-3.5,.13),(s*.25,-7.,.10)],.022,n=4 if lo else 7)
    for i in range(20 if not lo else 10):
        k=1 if not lo else 2;y=-.30-i*.34*k;b.rod((-.31,y+b.u()*.012,.10),(.31,y+b.u()*.012,.10),.024,b.vary('9a7448'),W,5 if lo else 9)

if __name__=='__main__':
    selected={s.removeprefix('wy_') for s in sys.argv[sys.argv.index('--')+1:]} if '--' in sys.argv else set()
    for model in (shrine,inn,tower,troll,wagon,balloon,bench,broken,cairn,mile,cradle,davit,ladder):
        if not selected or model.__name__ in selected:make(model)



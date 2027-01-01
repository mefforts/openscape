"""The cider country. Run in background Blender, optionally -- barn mill ..."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from math import pi, sin, cos, atan2, degrees, hypot, sqrt
from kit import B, np, norm, hexc

W,P,M,F,G,S,H='planks','paint','brushed','fabric','gold','flagstone','thatch'
oak,wood,dark='f7c184','c48155','8f5141'
ink,iron,brass='442f37','394055','ffbd50'
cream,red,rust,teal,blue='ffecbf','c54431','942f29','299c93','21536a'
hay,straw,light='ffbd42','ffe17e','ffae43'
stone,ash='d8c6a7','948c87'
sides=(-1,1)
jobs={}

def asset(name,budget,ao):
    def assign(fn):
        jobs[name]=(fn,budget,ao)
        return fn
    return assign

class Farm(B):
    def boxy(b,x,y,z,w,h,d,t,l=W,k=1,v=0,e=0):
        b.box((x,y,z),(w,h,d),l,t,v,emit=e,taper=k)
    def beam(b,a,c,w,d,t=wood,z=0,l=W,ext=.008):
        x,y=a
        u,v=c
        with b.at(((x+u)/2,(y+v)/2,z),(0,0,degrees(atan2(v-y,u-x)))):
            b.boxy(0,0,0,hypot(u-x,v-y)+ext,w,d,t,l)
    def rod(b,a,c,r,t,l=W,n=5,end=None,cap=True):
        b.cyl(a,c,r,end,l,t,n,False,cap=cap)
    def turn(b,p,prof,t,l=M,n=8,cap=True,phase=0,e=0):
        # Bottom to top, optionally returning down the inside of a hollow part.
        v=[(p[0]+r*cos(a),p[1]+h,p[2]+r*sin(a)) for r,h in prof
           for a in np.arange(n)*(2*pi/n)+phase]
        f=[(i+j,i+n+j,i+n+(j+1)%n,i+(j+1)%n)
           for i in range(0,len(v)-n,n) for j in range(n)]
        if cap:f.extend([tuple(range(n)),tuple(range(len(v)-1,len(v)-n-1,-1))])
        b.poly(v,f,l,t,orient=False,emit=e)
    def disc(b,x,y,z,r,d,t,l=M,n=8,e=0):
        with b.at((x,y,z),(90,0,0)):
            b.turn((0,0,0),[(r,-d/2),(r,d/2)],t,l,n,e=e)
    def cut(b,q,z,d,t,l=W,e=0):
        with b.at((0,0,z)):b.extr(q,d,l,t,emit=e)
    def face(b,q,t,l=P,e=0,two=False):
        f=tuple(range(len(q)))
        b.poly(q,[f],l,t,orient=False,emit=e)
        if two:b.poly(np.array(q)-.002*norm(np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]))),[f[::-1]],l,t,orient=False,emit=e)
    def patch(b,x,y,z,w,h,t,l=P,e=0):
        b.face([(x+w*u/2,y+h*v/2,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],t,l,e)
    def lamp(b,x,y,z,r=.19):
        with b.at((x,y,z),k=r):
            b.turn((0,0,0),[(.65,-1.24),(1,.25),(.89,.9)],light,P,6,e=.88)
            b.turn((0,0,0),[(1.3,.9),(.45,1.66)],iron,M,6)
            b.turn((0,0,0),[(.42,-1.68),(.93,-1.1)],brass,G,6)
            b.mark('warm',(0,0,1.4))

def mirror(b):
    for s in sides:
        with b.at(k=(s,1,1)):yield s

def build():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for name,(fn,budget,ao) in jobs.items():
        if args and name not in args:continue
        b=Farm(117)
        fn(b)
        groups=(b.k,b.detv,b.farv)
        counts=[sum(len(d['p']) for ds in g.values() for d in ds) for g in groups]
        p=np.vstack([d['p'].reshape(-1,3) for g in groups[:2] for ds in g.values() for d in ds])
        print(name,counts,'bounds',p.min(0).round(3),p.max(0).round(3),'left',budget-sum(counts),flush=True)
        assert counts[2] and sum(counts)<=budget and np.isfinite(p).all(),name
        if name in plots:
            assert counts[2]<=60 and bool(b.col)==(name=='pumpkin')
            assert abs(p[:,0]).max()<=6.00001 and abs(p[:,2]).max()<=2.00001
        if name=='mill_sails':
            assert not b.col and p[:,2].min()+HUB[2]>3.65
        if name in ('wall','fence','gate','vines'):
            assert np.allclose(p[:,0].min(),-p[:,0].max())
        for g in groups:
            for ds in g.values():
                for part in ds:
                    assert all(np.isfinite(part[k]).all() for k in ('p','n','uv','u2','c'))
        b.save('fa_'+name,ao,24,ground=name!='mill_sails')

def sheaf(b,x,y,z,w=1.8,h=1.04,d=1.17,t=hay):
    with b.at((x,y,z)):
        b.extr([(-w/2,.11),(.14-w/2,0),(w/2-.11,0),(w/2,.1),(w/2,h-.18),(w/2-.17,h),(.18-w/2,h),(-w/2,h-.16)],d,H,t)
        for s in sides:
            x=s*w*.29
            for a,c in (((0,d/2+.012),(h+.011,d/2+.012)),((h+.011,d/2+.012),(h+.011,-d/2-.012)),((h+.011,-d/2-.012),(0,-d/2-.012))):
                b.face([(x-.05,*a),(x+.05,*a),(x+.05,*c),(x-.05,*c)],'a96330',F)






HUB=(0,9.44,4.08)
def arch(b,w,h,d,z,t,l,e=0):
    r=w/2
    b.cut([(-r,0),(r,0)]+[(r*cos(i*pi/6),h-r+r*sin(i*pi/6)) for i in range(7)],z,d,t,l,e)
def pennant(b,p,s=1):
    with b.at(p,k=s):
        b.rod((0,-.32,0),(0,1.16,0),.067,brass,G)
        b.turn((0,1.13,0),[(.07,0),(.14,.09),(.03,.24)],brass,G,6)
        for x,X,y,Y,z,Z,t in ((0,.23,.9,.94,0,-.04,hay),(.23,.85,.94,.75,-.04,.23,red),(.85,1.38,.75,.83,.23,.18,'df5330')):
            b.face([(x,y-.46,z),(X,Y-.46,Z),(X,Y,Z),(x,y,z)],t,F,two=True)
        for a in (0,.31):
            b.face([(1.38,.37+a,.18),(2.06-a,.13+a*1.44,-.1),(1.38,.59+a*.78,.18)],red,F,two=True)


def ridge(b,z,profile,t,l='dirt',n=1,wave=0):
    # Ordered from +Z to -Z, with periodic end heights for adjacent plots
    def row(i):
        return [(-6+12*i/n,y+wave*sin(2*pi*i*5/n+z)*min(1,y/.4),z+r) for r,y in profile]
    for i in range(n):
        a,c=row(i),row(i+1)
        for j in range(len(a)-1):
            b.face([a[j],c[j],c[j+1],a[j+1]],t[j] if isinstance(t,list) else t,l)

def spike(b,x,y,z,dx,h,dz,r,t,n=4,l=P):
    # A folded spear with a bright tip
    v=[(x,y,z),(x+dx,y+h,z+dz)]+[(x+.64*dx+r*cos(i*2*pi/n),y+.64*h,z+.64*dz+r*sin(i*2*pi/n)) for i in range(n)]
    b.poly(v,[(j,2+i,2+(i+1)%n) for i in range(n) for j in (0,1)],l,t)

def leaf(b,x,y,z,w,h,r,a,t):
    c,s=cos(a),sin(a)
    v=[(x,y,z),(x+c*r*.55-s*w,y+h,z+s*r*.55+c*w),(x+c*r,y+h*.72,z+s*r),(x+c*r*.55+s*w,y+h,z+s*r*.55-c*w)]
    b.face(v,t,P,two=True)

plots={'wheat':(4,15,1.03,'efb33c'),'lavender':(4,13,.64,'966abc'),
       'corn':(4,10,1.47,'92b538'),'cabbage':(4,9,.49,'7bbe58'),
       'pumpkin':(3,6,.54,'f48325')}
def plot(b,name):
    rows,n,height,t=plots[name]
    u=2/rows
    rng=b.r.uniform
    for j in range(rows):
        z=-2+u*(1+2*j)
        ridge(b,z,[(u,.012),(.66*u,.132),(-.66*u,.132),(-u,.012)],['995532','af6740','874729'])
        with b.far():
            ridge(b,z,[(u,.012),(0,.12),(-u,.012)],'995533')
            width={'corn':.39,'pumpkin':.35,'cabbage':.45}.get(name,.56)
            cross=[(u*width*1.36,.06),(u*width,height),(-u*width,height),(-u*width*1.36,.06)]
            ridge(b,z,cross,t)
            for s in sides:
                b.face([(6*s,y,z+r) for r,y in cross[::-s]],t)
        if name in ('wheat','lavender'):
            wheat=name=='wheat'
            ridge(b,z,[(.26,.09),(0,.84 if wheat else .43),(-.26,.09)],
                  ['db9823','cb8b1e'] if wheat else ['785598','8665ba'],P,7,.115)
            for s in sides:
                b.face([(6*s,.09,z+s*.26),(6*s,.09,z-s*.26),(6*s,(.84 if wheat else .43)+.115*sin(z),z)],t)
        for i in range(n):
            x=-6+(i+.5)*12/n
            if name in ('wheat','lavender'):
                # Open-rooted tapered blades with a painted gradient from foot to ear
                for k in range(4 if wheat else 6):
                    side=(-1)**k
                    X=x+rng(-.18,.17)
                    Z=z+rng(.025,.23)*side
                    R=rng(.122,.162) if wheat else rng(.09,.146)
                    Y=rng(.87,1.39) if wheat else rng(.62,1.04)
                    a=rng(-pi,pi)
                    tip=(X+rng(-.04,.15),Y,Z+side*rng(.08,.25))
                    foot=[(X+R*1.35*cos(a+m*2*pi/3),.106,Z+R*sin(a+m*2*pi/3)) for m in range(3)]
                    V=[[foot[m],tip,foot[(m+1)%3]] for m in range(3)]
                    base=hexc('cf8114' if wheat else '745294')
                    flower=hexc(b.r.choice([straw,'ffd035','ffbb23','ffe076'] if wheat else ['e397ff','9d59ed','c873ff','b463ff']))
                    b.tri(V,None,None,P,np.array([[base,flower,base]]*3))
                    if wheat and k==0:
                        spike(b,tip[0]-.026,Y-.12,min(1.924,tip[2]),.09,.37,.016,.075,'ffe06c',3)
                for side in ((1,) if wheat else sides):
                    a=x+rng(-.108,.108)
                    Z=z+.24*side
                    y=rng(.66,1.03) if wheat else rng(.43,.63)
                    b.face([(a-.19,.118,Z),(a+.19,.118,Z),(a+.08,y,Z+side*.185)],hay if wheat else '548861',P,two=True)
            elif name=='cabbage':
                with b.at((x+rng(-.08,.08),.1,z+rng(-.04,.04)),(0,rng(0,360),0),rng(.93,1.04)):
                    b.turn((0,0,0),[(.18,0),(.327,.255),(.212,.452)],b.r.choice(['afe45b','90d763','b8e86b']),P,5,False)
                    b.face([(.212*cos(k*2*pi/5),.452,.212*sin(k*2*pi/5)) for k in reversed(range(5))],'ceef82')
                    for k in range(3):leaf(b,0,.024,0,.305,.27+.038*k,.47,k*2.094,'489755' if k else '77bf48')
            elif name=='corn':
                with b.at((x+rng(-.093,.093),.1,z),(0,rng(0,360),0),rng(.85,1.01)):
                    b.rod((0,0,0),(0,1.74,0),.084,'93b72f',P,3,.031,False)
                    for k in range(4):
                        leaf(b,0,.24+.31*k,0,.185,.42,.51,k*2.39,['539334','72ab27','9bcf3f','b0db49'][k])
                    spike(b,.055,.84,0,.18,.51,0,.119,'ffc327',3)
                    b.face([(-.08,1.58,0),(.13,1.76,0),(.04,2,0)],straw,P,two=True)
            else:
                with b.at((x+rng(-.22,.22),.113,z+rng(-.033,.033)),(0,rng(0,360),0),rng(.73,1.03)):
                    # Ribbed squash with alternating facets
                    for k in range(10):
                        def arc(i,r,h):
                            a=i*pi/5
                            r*=1 if i%2 else .86
                            return (cos(a)*r,h,sin(a)*r)
                        v=[(0,0,0),arc(k,.53,.214),arc(k+1,.53,.214),arc(k,.4,.583),arc(k+1,.4,.583),(0,.572,0)]
                        b.poly(v,[(0,1,2),(1,3,4,2),(3,5,4)],P,'ff9123' if k%2 else 'f56611',orient=False)
                    b.rod((0,.51,0),(.084,.84,.05),.098,'61732a',W,4,.06)
                    for k in range(2):leaf(b,0,.022,0,.31,.21,.6,k*pi,'56943d' if k%2 else '7bb438')
                    b.colbox((0,.28,0),(.74,.56,.74))
                for side in sides:
                    leaf(b,x,.15,z,.36,.27,.925,pi/2+side*1.02,'679333')

for crop in plots:
    asset(crop,1400,.47)(lambda b,crop=crop:plot(b,crop))
def ladder(b,p,angle,h,count,w=.7):
    with b.at(p,(angle,0,0)):
        for s in sides:b.boxy(s*w/2,h/2,0,.094,h,.14,oak)
        for j in range(count):
            b.boxy(0,(j+.74)*h/(count+.5),0,w+.128,.074,.105,wood)
        b.colbox((0,h/2,0),(w+.08,h,.13))


def blob(b,p,size,t,n=7,l=P):
    # Irregular dodecahedral cushions, each with its own highlight
    x,y,z=p
    w,h,d=size
    v=[(x,y-h,z),(x,y+h,z)]
    for j in sides:
        for i in range(n):
            a=pi*(2*i+.45*j)/n
            k=b.r.uniform(.81,1.08)
            v.append((x+w*k*cos(a),y+j*h*b.r.uniform(.28,.57),z+d*k*sin(a)))
    f=[]
    for i in range(n):
        a,c=2+i,2+(i+1)%n
        f.extend([(0,a,c),(a,c,a+n),(a+n,c,c+n),(1,a+n,c+n)])
    b.poly(v,f,l,t)

def apple(b,p,r,t,stem=False):
    b.turn(p,[(r*.54,-.87*r),(r,.17*r),(r*.69,.87*r)],t,P,5)
    if stem:
        x,y,z=p
        with b.detail():b.rod((x,y+.68*r,z),(x+.046,y+1.4*r,z),.022,dark,W,3,cap=False)

@asset('orchard',2500,.85)
def orchard(b):
    bark='bc7350'
    def limb(q,n=6):
        b.loft([(p[:3],p[3],p[3]) for p in q],'bark',bark,n,False)
    limb([(0,-.046,0,.47),(0,.14,0,.382),(-.18,.51,0,.29),(-.11,1.39,.08,.251),(.18,2.14,.03,.23),(.05,3.23,-.23,.149),(-.23,4.11,-.2,.09)],8)
    b.colbox((-.06,1.42,0),(.51,2.85,.51))
    for i in range(6):
        with b.at(r=(0,i*60,0)):b.rod((0,.39,0),(0,.03,b.r.uniform(.57,.89)),.21,bark,'bark',5,.046)
    for a,y,r in ((-73,1.39,1.56),(94,1.88,1.37),(21,2.12,1.11),(213,2.13,1.33),(144,2.54,1.21)):
        with b.at(r=(0,a,0)):
            limb([(0,y,0,.182),(-.14,y+.48,r*.69,.135),(0,3.22,r,.071)])
            b.rod((-.14,y+.49,r*.68),(.65,3.39,r*.71),.094,bark,'bark',5,.047)
    # Branches carry sprays of apples just under the outside of the crown.
    greens=['629f35','82b638','91c544','508b36','a4ce45']
    clumps=[(-.22,4.29,-.14,1.08,.78,4),(.81,3.95,.36,1,.75,2),(-1,3.73,.29,1.04,.86,1)]
    for i in range(9):
        a=i*2*pi/9+.19
        r=1.38+.16*sin(5*a)
        clumps.append((r*cos(a),3.18+.31*sin(3*a),r*sin(a),.94+.12*cos(a*4),.82,i%4))
    for i,(x,y,z,r,h,c) in enumerate(clumps):
        blob(b,(x,y,z),(r,h,r*.89),greens[c],6)
        a=atan2(z,x)
        for k in sides:
            t=a+.61*k
            X=x+.91*r*cos(t)
            Z=z+.81*r*sin(t)
            Y=y+h*(.24*k-.13)
            if i>2 and k<0:
                blob(b,(X-.23*cos(t),Y-.17,Z-.23*sin(t)),(.46,.39,.46),greens[(c+1)%4],5)
            apple(b,(X,Y+.035,Z),b.r.uniform(.154,.183),b.r.choice(['ff3825','d92221','ff6631']),True)
    with b.at((.57,0,0),(0,-11,0)):
        ladder(b,(0,.017,2.28),-23,3.36,9,.69)
    with b.at((-.96,0,1.23)):
        b.turn((0,0,0),[(.32,.02),(.45,.49),(.39,.49),(.31,.15)],oak,W,10)
        for y,r in ((.09,.35),(.42,.45)):b.turn((0,0,0),[(r,y),(r+.021,y+.07)],dark,W,10,False)
        for i in range(6):
            a=i*pi/3
            apple(b,(.27*cos(a),.5,.26*sin(a)),.138,red if i%2 else 'ffa225')
        apple(b,(0,.59,0),.15,'ea2522')
        b.loft([((.43*cos(i*pi/6),.46+.52*sin(i*pi/6),0),.033,.033) for i in range(7)],W,wood,4,False)
        b.colbox((0,.25,0),(.67,.5,.67))
    apple(b,(-.43,.12,1.66),.13,'e93b24')
    with b.far():
        b.rod((0,0,0),(0,3.42,0),.36,bark,'bark',5,.14)
        for x,y,z,r,h,c in clumps[::2]:blob(b,(x,y,z),(r*1.38,h*1.21,r*1.22),greens[c],5)
        for s in sides:b.rod((.17+.35*s,0,2.26),(.4+.35*s,3.09,1),.07,oak,W,4)



@asset('vines',1200,.48)
def vines(b):
    for i in range(5):
        x=(i-2)*2.9
        b.boxy(x,.966,0,.194,1.974,.19,oak,k=.85)
        b.boxy(x,1.81,0,.192,.096,.2,iron,M)
    for y in (.72,1.41,1.71):
        b.rod((-6,y,.11),(6,y,.11),.023,iron,M,4)
    b.colbox((0,.84,0),(11.87,1.68,.33))
    for j in range(8):
        x=-5.25+1.5*j
        b.loft([((x,0,0),.108,.103),((x-.21,.72,.11),.092,.093),((x+.13,1.44,0),.067,.071)],'bark',wood,4,False)
        for k in sides:
            blob(b,(x+.25*k,1.47+.09*k+.115*cos(j*3+k),0),(.65 if 0<j<7 else .46,.54,.49),b.r.choice(['71ab39','4e9237','92bc36']),6)
            for s in sides:
                X=x+.31*k+.118*s
                y=1.27+.164*sin(x*3+k)
                spike(b,X,y-.303,.319*s,.01,.482,-.095*s,.2,'773589' if k==1 else '493676',5)
    with b.far():
        for i in range(5):b.boxy((i-2)*2.9,.956,0,.18,1.92,.18,wood)
        b.boxy(0,1.456,0,12,.86,.741,'71ab38',P)




if __name__=='__main__':build()

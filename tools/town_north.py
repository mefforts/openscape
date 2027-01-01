"""Stone tide. The north coast kit. Run from Blender with optional short names after --."""
import sys, os, math, random
from math import sin, cos, pi, atan2, degrees, ceil, hypot
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import B, np, norm, hexc


W='boards'
R='lightrock'
I='brushed'
P='paint'
tar='332c2b'
pitch='241f21'
oak='705443'
cut='98785a'
salt='9c8c74'
rust='79382e'
ore='46454a'
steel='84817a'
frost='cdd6d6'
peat='514839'
lichen='74734b'
amber='ffac54'
timber='493731 594436 625043 544137 504139 514237 675342'.split()
slate='47454a 565151 504b47 595652 625950 504b48 575356'.split()
granite='676364 827c72 736d65 696566 605e60 77726c'.split()
sg=(-1,1)


# Section rings run clockwise seen from above (+x to +z), in ascending y.
# Preserve broad planar faces, rolling the normals only across the arrises.
def sweep(b,rings,c,m=W,soft=False,fade=None,cap=True,emit=0):
    v=np.array(rings,float)
    h,n=v.shape[:2]
    ids=np.arange(h*n).reshape(h,n)
    a=ids[:-1].ravel()
    e=np.roll(ids[:-1],-1,axis=1).ravel()
    t=np.array([[a,a+n,e+n],[a,e+n,e]]).transpose(0,2,1).reshape(-1,3)
    if cap:
        q=np.arange(1,n-1)
        f=np.stack([q*0,q,q+1],1)
        t=np.vstack([t,f,f[:,::-1]+n*(h-1)])
    pos=v.reshape(-1,3)[t]
    ns=None
    if soft:
        nn=norm(np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]))
        ns=np.repeat(nn[:,None],3,1)
        side=2*(h-1)*n
        mid=(nn[:side].reshape(2,h-1,n,3)).mean(0)
        if soft=='edge':
            # even segments are the broad faces
            for k in (0,1):
                u=ns[k*side//2:(k+1)*side//2].reshape(h-1,n,3,3)
                u[:,1::2,0]=mid[:,::2]
                u[:,1::2,1]=mid[:,::2] if not k else np.roll(mid[:,::2],-1,1)
                u[:,1::2,2]=np.roll(mid[:,::2],-1,1)
        else:
            sm=norm(mid+np.roll(mid,1,1))
            sm=np.concatenate([sm[:1],sm[:-1]+sm[1:],sm[-1:]])
            ns[:side]=sm.reshape(-1,3)[t[:side]]
    colors=c if fade is None else hexc(c)*np.asarray(fade).repeat(n)[t][...,None]
    b.tri(pos,ns,None,m,colors,emit=emit)

class Coast(B):
    large=False
    def start(b,far,seed):
        b.low=far
        b.dice=random.Random(seed)
        b.u=b.dice.uniform
        b.pick=b.dice.choice
    def hit(b,p,s):
        if not b.low: b.colbox(p,s)
    def block(b,p,d,c=tar,m=W,bev=0,solid=False,taper=1,emit=0):
        if solid: b.hit(p,d)
        if emit==.8:
            x,y,z=p
            a,h,f=np.array(d)*.5
            q=np.array([(x+u*a,y+v*h,z+f) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]])
            b.tri(q[[(0,1,2),(0,2,3)]],None,None,P,c,emit=.80)
            return
        if b.low or not bev or min(d)<(.32 if b.large else .153):
            if not b.low and max(d)<.15:
                with b.detail(): b.box(p,d,m,c,emit=emit,taper=taper)
            else: b.box(p,d,m,c,emit=emit,taper=taper)
            return
        x,y,z=p
        w,h,l=np.array(d)*.5
        k=min(w*.65,l*.65,bev)
        rim=[(-w+k,-l),(w-k,-l),(w,-l+k),(w,l-k),(w-k,l),(-w+k,l),(-w,l-k),(-w,-l+k)]
        sweep(b,[[(x+a*f,y+t*h,z+j*f) for a,j in rim] for t,f in [(-1,1),(1,taper)]],c,m,'edge',[.72,1.06],emit=emit)
    def bar(b,a,e,w,d,c=oak,m=W,solid=False,fine=True):
        a=np.array(a)
        e=np.array(e)
        x,y,z=e-a
        with b.at((a+e)*.5,(0,degrees(atan2(-z,x)),degrees(atan2(y,hypot(x,z)))-90)):
            # vertical poles have x by z section
            b.block((0,0,0),(w,np.linalg.norm(e-a),d),c,m,min(w,d)*.17 if fine else 0,solid)
    def turn(b,p,prof,c,m=I,n=10,emit=0,soft=True,cap=True):
        x,y,z=p
        if not b.low and 9<=n<20 and max(r for h,r in prof)>.07: n=24
        a=np.arange(n)*2*pi/n
        sweep(b,[np.stack([x+r*np.cos(a),np.full(n,y+h),z+r*np.sin(a)],1) for h,r in prof],c,m,soft,cap=cap,emit=emit)
    def disk(b,p,r,d,c,m=I,n=10):
        with b.at(p,(90,0,0)): b.turn((0,0,0),[(-d/2,r),(d/2,r)],c,m,n)
    def pin(b,x,y,z,r=.049):
        with b.detail(): b.disk((x,y,z),r,.077,steel,I,5)
    def stone(b,p,d,c=None,m=R):
        x,y,z=p
        w,h,l=np.array(d)*.5
        if c is None: c=b.pick(granite)
        u=b.u
        if b.large and y<.9 and abs(x)<9 and m==R and d[1]<.5:
            b.block(p,d,c,m,taper=u(.84,1.07))
            return
        rim=[(-.99,-.86),(.86,-.94),(1,u(.17,.76)),(u(.33,.9),1),(-.78,.98),(-1,u(.11,.65))]
        rim=[(a*u(.91,1.08),j*u(.93,1.07)) for a,j in rim]
        f=u(-.205,.205)
        sweep(b,[[(x+w*(a*k+f*t*.39),y+h*(t+u(-.14,.14)+f*a),z+l*j*k) for a,j in rim]
                 for t,k in [(-1,.9),(u(.03,.61),1.04),(.99,u(.68,.91))]],c,m,False,[.52,1,1.16])
    def plank(b,x,y,z,w,h,d,c=None,m=W):
        # Six-sided split stave, two brighter worn lips.
        u=b.u
        if b.large:
            b.block((x,y+h*.5,z-.5*d),(w,h,d),c or b.pick(timber),m,taper=u(.96,1.021))
            return
        k=min(.043,w*.14)
        rim=[(-w/2,-d),(w/2,-d),(w/2,-k),(w/2-k,0),(k-w/2,0),(-w/2,-k)]
        dx=u(-.022,.022)
        sweep(b,[[(x+a+t*dx,y+h*t,z+j) for a,j in rim] for t in (0,1)],c or b.pick(timber),m,False,[u(.52,.83),u(.92,1.28)])
    def sheet(b,xy,z,d,c,m=W):
        with b.at((0,0,z)): b.extr(xy,d,m,c)
    def curve(b,points,r,c,m=W,n=6):
        b.loft([(p[:3],p[3] if len(p)>3 else r,p[3] if len(p)>3 else r) for p in points],m,c,n,True)
    def both(b):
        for s in sg:
            with b.at(k=(s,1,1)): yield s

def lamp(b,x,y,z):
    with b.at((x,y,z)):
        b.block((0,.02,0),(.31,.46,.31),'ffb65b',P,emit=1.55)
        if b.low: return
        b.mark('warm',(0,0,0))
        b.bar((0,.65,-.75),(0,.58,.12),.12,.13,tar)
        b.turn((0,0,0),[(.22,.31),(.29,.32),(.44,.12),(.46,.065)],ore,I,8,soft=False)
        b.turn((0,0,0),[(-.37,.055),(-.25,.28),(-.19,.28)],ore,I,8,soft=False)
        with b.detail():
            b.bar((0,.4,0),(0,.64,0),.06,.06,steel,I,fine=False)
            for i in sg:
                for j in sg: b.block((i*.157,0,j*.157),(.045,.48,.045),ore,I)
            b.block((0,-.055,0),(.352,.046,.352),ore,I)

def shield(b,x,y,z,r,c=rust,simple=False):
    with b.at((x,y,z),(90,0,0),r):
        b.turn((0,0,0),[(-.11,1),(.045,1),(.095,.92),(.135,.90)],c,W,12,soft=False)
        if b.low: return
        b.turn((0,0,0),[(.12,.34),(.17,.31),(.38,.19),(.41,.09)],steel,I,10)
        if simple: return
        with b.detail():
            b.turn((0,0,0),[(-.1,1.02),(.09,1.02),(.15,.90),(.11,.85)],ore,I,16,cap=False)
            for i in range(8):
                a=i*pi/4
                b.turn((.78*cos(a),.13,.78*sin(a)),[(0,.046),(.055,.033)],salt,I,5)
            for i in range(4):
                with b.at(r=(0,90*i,0)):
                    b.prism([(.27,0),(.71,.16),(.55,.03),(.77,-.18)],.128,.151,cut if c==rust else oak)

def window(b,x,y,w=.77,h=1.12):
    with b.at((x,y,0)):
        if b.low:
            b.block((0,0,.01),(w+.21,h+.2,.08),tar)
            b.block((0,0,.062),(w,h,.04),amber,P,emit=.8)
            return
        b.block((0,0,-.335),(w+.045,h+.06,.05),amber,P,emit=.8)
        for i in sg:
            b.block((i*(w/2+.085),0,-.093),(.18,h+.28,.53),b.pick(timber),W,.039)
            b.block((0,i*(h/2+.09),-.06),(w+.55,.19,.66),cut if i<0 else oak,W,.036)
            b.pin(i*(w/2+.09),h/2+.09,.284)
        with b.detail():
            b.block((0,0,-.252),(.058,h,.072),tar)
            b.block((0,-.11,-.26),(w,.058,.08),tar)
            for i in sg:
                b.sheet([(i*w*.5,h/2-.18),(i*(w*.5-.16),h/2),(i*w*.5,h/2)],.02,.25,oak)

def door(b,x,z,style=0):
    with b.at((x,0,z)):
        b.block((0,-.736,-.18),(1.67,1.528,.74),'554f4d','lightcobble')
        b.block((0,1.27,-.12),(1.48,2.54,.26),tar)
        if b.low:
            b.block((0,1.23,.053),(1.34,2.337,.09),oak)
            b.block((0,2.57,.124),(2.34,.28,.436),tar)
            return
        for i in range(6): b.plank((i-2.5)*.226,.13,.072,.222,2.25,.15,b.pick([oak,'846044','73513b']))
        for s in b.both():
            b.block((.87,1.38,.13),(.36,2.75,.5),oak,W,.065,taper=.83)
            b.stone((.88,.22,.12),(.53,.55,.68))
            b.sheet([(.32,2.45),(.76,1.96),(.76,2.49)],.19,.3,tar)
            for y in (.54,2.22):
                b.block((.87,y,.13),(.39,.142,.53),ore,I,.024)
                b.pin(.87,y,.41)
        b.bar((-1.23,2.54,.135),(1.22,2.59,.135),.34,.55,oak)
        b.bar((-1.31,2.753,.13),(1.31,2.823,.13),.176,.69,tar)
        b.stone((0,.045,.31),(1.72,.25,1.0),'898076')
        b.stone((.08,-.045,1.02),(1.45,.2,.66),'736e65')
        b.hit((0,.02,.41),(1.65,.25,.98))
        with b.detail():
            for y in (.44,1.91):
                b.sheet([(-.699,y-.105),(.24,y-.045),(.38,y),(.24,y+.045),(-.699,y+.105)],.099,.072,ore,I)
                for t in (-.57,-.25,.14): b.pin(t,y,.141,.037)
            b.disk((.4,1.19,.095),.13,.08,ore)
            with b.at((.4,1.09,.177),(90,0,0)):
                b.turn((0,0,0),[(-.03,.119),(0,.15),(.031,.12),(0,.083),(-.03,.119)],steel,I,10,cap=False)
            for j in range(-3,4,1 if style<2 else 2):
                with b.at((j*.27,2.565+j*.005,.417),(0,0,45 if style!=1 else 12*j)):
                    b.block((0,0,0),(.171,.171,.04),ore if style==1 else cut if style!=2 else oak)
            for s in sg: b.pin(1.025*s,2.58,.418,.066)

def stack(b,x,y,z,h):
    with b.at((x,y,z),(0,0,2)):
        b.block((0,h/2,0),(.92,h,.9),'524f4f',R,solid=True,taper=.83)
        b.block((0,h-.09,0),(1.24,.23,1.22),'3a3537',R,.055)
        if b.low: return
        n=ceil((h-.19)/.36)
        dy=(h-.19)/n
        for j in range(n):
            with b.at((0,dy*(j+.5),0),(0,j*90+b.u(-4,4),0),1-j*.16/n):
                for s in sg: b.stone((s*.29,0,0),(.64,dy*1.08,1.18),b.pick(granite) if j<n-2 else '514a47')
        b.block((0,h+.022,0),(.68,.05,.68),'211e21','cinders')
        for s in sg: b.stone((s*.483,h+.036,0),(.31,.15,1.19),'605651')


def beast(b,p,scale=1):
    """Hook-jawed ridge beast cut from the continuation of the ridge tree."""
    with b.at(p,(0,-90,0),scale):
        b.sheet([(-.91,-.3),(-.27,-.29),(.24,.67),(.08,1.03),(-.37,.84)],0,.29,oak)
        b.sheet([(-.35,.76),(-.18,1.19),(.18,1.31),(.74,1.04),(.68,.79),(.23,.89)],0,.34,cut)
        if b.low: return
        b.sheet([(-.26,.86),(.45,.55),(.59,.65),(.06,.86)],0,.22,oak)
        b.sheet([(-.02,1.02),(-.71,1.63),(-.32,1.03)],0,.22,oak)
        b.sheet([(.5,.97),(.59,.73),(.66,.98)],0,.13,salt)
        b.sheet([(-.49,.43),(-.91,.85),(-.37,.69)],0,.18,oak)
        for s in sg:
            with b.at(k=(1,1,s)):
                b.disk((.042,1.107,.176),.107,.069,tar)
                b.pin(.06,1.11,.21,.057)
                b.pin(.603,.994,.18,.04)
                with b.detail():
                    b.curve([(-.66,-.14,.151,.036),(-.36,.28,.155,.075),(-.11,.8,.157,.064),(.32,.96,.18,.022)],.05,rust)
                    b.bar((-.25,1.23,.18),(.16,1.2,.18),.062,.067,oak,fine=False)

def roof(b,w,l,y,r,lean=0,sag=.28,bow=.33,turf=False,fin=1,coarse=False,zig=True):
    """Half extents, underside at eaves, rise. The keel sags longitudinally.
    Every shake sinks into the bed at its head and lifts at the butt."""
    col=lichen if turf else '514d4c'
    for s in b.both():
        run=w-s*lean
        def g(t,z,off=0):
            return (lean*s+run*t,y+r*(1-t)-bow*4*t*(1-t)+sag*((z/l)**2-1)+off,z)
        nt,nz=(2,2) if b.low else (4,6)
        for j in range(nt):
            t=j/nt
            v=(j+1)/nt
            a,e=g(t,0,.14),g(v,0,.14)
            if not b.low:
                with b.at((np.array(a)+e)*.5,(0,0,degrees(atan2(e[1]-a[1],e[0]-a[0])))):
                    b.hit((0,sag*.35,0),(hypot(e[0]-a[0],e[1]-a[1])+.04,.41,2*l))
            for k in range(nz):
                z=l*(k*2/nz-1)
                q=z+2*l/nz
                V=[g(u,i,h) for h in (0,.39) for u,i in [(t,z),(t,q),(v,q),(v,z)]]
                F=[(0,3,2),(0,2,1),(4,5,6),(4,6,7)]
                for i,on in enumerate([not j, k==nz-1,j==nt-1,not k]):
                    if on:
                        m=(i+1)%4
                        F.extend([(i,m,m+4),(i,m+4,i+4)])
                b.tri(np.array(V)[F],None,None,'lightmoss' if turf else 'lightshingle',col)
        if b.low: continue
        # Individual shakes. Hidden undersides bed into the continuous deck.
        rows=max(3,round(hypot(run,r)/(1.42 if b.large else .93 if coarse else .684)))
        batch=[]
        colors=[]
        for j in range(rows):
            count=max(4,round(2*l/(1.22 if b.large else .91 if coarse and turf else .77 if coarse else .56)))
            splits=[-l]+[-l+2*l*(k+b.u(-.19,.19)+.19*(j%2))/count for k in range(1,count)]+[l]
            for k,(a,e) in enumerate(zip(splits,splits[1:])):
                if not turf and 0<j<rows-1 and b.u(0,1)<.03: continue
                t=(j+1+b.u(-.073,.09))/rows
                h=b.u(.49,.57) if not turf else b.u(.57,.77)
                u=(j-.18)/rows if j else 0
                c=b.pick(slate) if not turf else b.pick(['73734c','646444','7a7652','666746'])
                if not turf and j==rows-1 and b.u(0,1)<.12: c=lichen
                if b.u(0,1)<.032: c='806b58' if not turf else peat
                def tile(z,d):
                    return [g(u,z,.387),g(t+d-.037/rows,z,h),g(t+d,z,h-.032),g(t+d,z,.34)]
                Q=np.array(tile(a,0)+tile(e-.009,b.u(-.04,.04)/rows))
                T=[(0,4,5),(0,5,1),(1,5,6),(1,6,2),(2,6,7),(2,7,3),(0,1,3),(4,7,5)]
                batch.append(Q[T])
                colors.append(hexc(c)*np.array([.52,1.06,.93,.59]*2)[T][...,None])
                if turf and b.u(0,1)<.66:
                    # Little wedges of dry sedge with their roots below the sod.
                    for stem in range(3):
                        x0,y0,z0=g(t-.112/rows,(a+e)*.5,h-.139)
                        z0+=(stem-1)*.113
                        tip=(x0+b.u(-.14,.21),y0+b.u(.319,.684),z0+b.u(-.17,.17))
                        roots=[(x0-.063,y0,z0-.07),(x0+.094,y0,z0),(x0-.052,y0,z0+.098)]
                        b.tri([[roots[m],tip,roots[(m+1)%3]] for m in range(3)],None,None,'lightthatch',b.pick([lichen,'8d8054','aca16d']))
        b.tri(np.concatenate(batch),None,None,'lightmoss' if turf else W,np.concatenate(colors))
        for k in range(4):
            b.bar(g(1,(k/2-1)*l,.1),g(1,(k/2-.5)*l,.1),.24,.32,tar)
        for end in sg:
            z=l*end
            for j in range(4):
                a,e=g(j/4,z,.17),g((j+1)/4,z,.17)
                b.bar(a,e,.51,.37,oak if end>0 else tar)
                if end<0: continue
                with b.detail():
                    b.pin(a[0],a[1],z+.2,.07)
                    if zig:
                        for d in sg:
                            pts=[]
                            for k in range(7):
                                f=k/6
                                o=.134*d*sin(2*pi*f)
                                pts.append((a[0]*(1-f)+e[0]*f+o*(a[1]-e[1])/hypot(e[0]-a[0],a[1]-e[1]),
                                            a[1]*(1-f)+e[1]*f+o*(e[0]-a[0])/hypot(e[0]-a[0],a[1]-e[1]),
                                            z+.186+.034*d*cos(2*pi*f)))
                            b.curve(pts,.047,cut if d>0 else rust,n=4)
        if turf:
            for j in range(int(2*l)):
                z=b.u(-l+.3,l-.3)
                b.stone(g(1,z,.37),(.41,.38,b.u(.49,1.37)),peat,'lightearth')
    for j in range(2 if b.low else 6):
        n=2 if b.low else 6
        a,e=[(2*k/n-1)*l for k in (j,j+1)]
        b.bar(g(0,a,.45),g(0,e,.45),.4,.48,tar)
        if not b.low:
            b.bar(g(0,a,.66),g(0,e,.66),.19,.36,b.pick([oak,tar,oak]))
    if not b.low:
        b.disk((lean,y+r+.209,l+.19),.241,.21,tar,W,8)
        b.pin(lean,y+r+.22,l+.301,.105)
    if fin:
        for s in sg:
            with b.at(k=(1,1,s)): beast(b,(lean,y+r+.49,l-.12),fin*(1 if s>0 else .78))

def footing(b,w,doorx=None):
    # A rubble core backs the individual courses.
    for a,e in ([(-w,w)] if doorx==None else [(-w,doorx-.75),(doorx+.75,w)]):
        if e>a: b.block(((a+e)*.5,-.43,-.2),(e-a,2.14,.55),'504b48','lightcobble')
    if b.low: return
    lengths=[(-w,w)] if doorx is None else [(-w,doorx-.84),(doorx+.84,w)]
    for a,e in lengths:
        if e-a<.22: continue
        for j in range(2):
            n=max(1,round((e-a)/1.23)+j%2)
            xs=[a]+[a+(e-a)*(k+b.u(-.23,.23))/n for k in range(1,n)]+[e]
            for u,v in zip(xs,xs[1:]):
                b.stone(((u+v)/2,.046+.398*j,-.047),(v-u+.067,.46,b.u(.55,.75)))
                if j==1 and b.u(0,1)<.33: b.stone((u+.13,.661,.196),(b.u(.37,1.09),.118,b.u(.27,.39)),frost,'snow')
        for _ in range(max(1,int((e-a)*.66))):
            x=b.u(a,e)
            b.stone((x,-.06,.245),(b.u(.39,1.28),b.u(.21,.49),.51),b.pick([peat,lichen,'544d40']),'mossrock')

def face(b,w,h,openings=(),doorx=None,bays=(),plain=False):
    # local wall at z=0 facing +z, solid backing behind the lights
    footing(b,w,doorx)
    b.block((0,(h+.49)/2,-.484),(2*w,h-.48,.226),tar)
    if b.low:
        b.block((0,(h+.6)/2,-.19),(2*w,h-.6,.36),'574338')
        for x,y in openings: window(b,x,y)
        for x in (-w+.1,w-.1): b.block((x,h*.5,.06),(.36,h,.29),tar)
        if doorx!=None: door(b,doorx,0,b.style)
        b.block((0,h-.127,.091),(2*w,.31,.234),tar)
        if w<8:
            for s in sg: b.bar((s*(w-.15),h-1.19,.158),(s*(w-1.14),h-.15,.158),.228,.19,oak)
        return
    holes=[(x-.435,x+.435,y-.623,y+.63) for x,y in openings]
    if doorx!=None: holes.append((doorx-.76,doorx+.76,0,2.59))
    marks=sorted(set([-w,w]+[v for q in holes for v in q[:2]]))
    for a,e in zip(marks,marks[1:]):
        if e<=a+.001: continue
        bottom=.55
        for x1,x2,lo,hi in sorted(holes+[(a,e,h,h)],key=lambda p:p[2]):
            if not x1<=(a+e)*.5<=x2: continue
            if lo>bottom+.014:
                n=max(1,round((e-a)/(.86 if b.large else .69 if plain else .46)))
                for j in range(n):
                    b.plank(a+(j+.5)*(e-a)/n,bottom,b.u(-.027,.034),(e-a)/n-.004,lo-bottom,.417)
            bottom=hi
    for x,y in openings: window(b,x,y)
    for y in [.726,h-.15]:
        if y<1 and doorx!=None:
            for a,e in [(-w,doorx-.8),(doorx+.8,w)]:
                if e>a: b.bar((a,y,.049),(e,y,.049),.22,.31,tar)
        else: b.bar((-w,y,.059),(w,y+.022,.059),.3,.32,tar)
    for x in [-w+.14,*bays,w-.14]:
        b.block((x,h*.5+.24,.087),(.36,h-.38,.42),tar,W,.052,taper=.86)
        for y in (.88,h-.37):
            b.block((x,y,.088),(.41,.148,.47),b.pick([oak,ore]),I if y<1 else W,.027)
            b.pin(x,y,.331)
    if doorx!=None: door(b,doorx,0,b.style)

def gable(b,w,h,r,l,lean=0,plain=False,deck=None):
    # Extra shoulder under the flare of the eaves. The return inside
    # the eaves closes the gap above the last full-height stave.
    rw,rl,rh,rise,sag,bow=deck
    def top(x):
        t=abs(x-lean)/(rw-lean if x>lean else rw+lean)
        return rh+rise*(1-t)-4*bow*t*(1-t)+sag*((l*.5/rl)**2-1)+.09
    if b.low:
        b.extr([(-w,h-.19),(w,h-.19),(w,max(h,top(w)-.14)),(lean,top(lean)-sag*.6),(-w,max(h,top(-w)-.14))],l,W,'514036')
        b.bar((lean,h,l/2+.03),(lean,h+r,l/2+.03),.33,.32,tar)
        for s in sg: b.bar((lean,h+.67*r,l/2+.04),(s*w*.736,h,l/2+.04),.253,.23,oak)
    else:
        for s in sg:
            for a,e in [(-w,lean),(lean,w)]:
                m=(a+e)/2
                for p,q in [(a,m),(m,e)]:
                    b.sheet([(p,h-.371),(q,h-.371),(q,max(h-.3,top(q))),(p,max(h-.3,top(p)))],s*(l*.5-.14),.28,'514036')
    if b.low: return
    for s in sg:
        with b.at(k=(1,1,s)):
            n=round(2*w/(.76 if plain else .437))
            for j in range(n):
                x=w*((j+.5)*2/n-1)
                y=max(.04,top(x)-h-.122)
                b.plank(x,h-.11,l/2+.075,2*w/n-.01,y+.07,.137)
            b.bar((lean,h-.13,l/2+.11),(lean,h+r,l/2+.11),.326,.36,tar)
            for t in sg:
                b.bar((lean,h+r*.68,l/2+.106),(t*w*.69,h,l/2+.106),.23,.27,oak)
                b.pin(t*w*.666,h+.14,l/2+.258,.07)

def out(b,name):
    b.solids.clear() # kit parts have their own cut bevels
    b.even();b.save(name,1.5,16)
    pp=np.concatenate([d['p'] for k in (b.k,b.detv) for a in k.values() for d in a]).reshape(-1,3)
    count=lambda k: sum(len(d['p']) for a in k.values() for d in a)
    print('CHECK',name,count(b.k)+count(b.detv),count(b.farv),len(b.col),pp.min(0).round(2),pp.max(0).round(2),flush=True)

def build(name,fn,seed):
    b=Coast(seed)
    b.style=seed%4
    b.start(False,seed)
    fn(b)
    with b.far():
        b.start(True,seed)
        fn(b)
    out(b,name)



def lean(b,x,y,z,w,d,drop,posts=True,snow=False):
    # awning anchored by rear ledger, struts and outer posts
    with b.at((x,y,z)):
        a=degrees(atan2(drop,d))
        length=hypot(d,drop)
        with b.at((0,-drop*.5,d*.5),(a,0,0)):
            b.block((0,0,0),(w,.22,length),tar,W,.04,True)
            if not b.low:
                n=round(w/.42)
                for j in range(n):
                    b.block(((j-(n-1)/2)*w/n,.138,0),(w/n-.009,.123,length+b.u(.04,.23)),b.pick(slate),W,.024)
                if snow:
                    for j in range(4):
                        if d>3:
                            with b.at((w*(j/7-.316),.201,-.688+b.u(-.29,.29)),(0,b.u(-22,22),0)):
                                b.stone((0,0,0),(b.u(1.15,2.04),b.u(.15,.245),b.u(.98,1.64)),frost,'snow')
                                b.stone((.28,.016,.597),(.694,.135,.771),frost,'snow')
                        else:
                            b.stone((w*(j/6-.36),.207,-.066+b.u(-.16,.14)),(w*b.u(.19,.37),b.u(.11,.24),length*b.u(.31,.67)),frost,'snow')
        for s in sg:
            xx=s*(w*.5-(.035 if not posts and w>4 and s>0 else .23))
            if posts:
                b.block((xx,-(y+drop+.33)*.5,d-.32),(.255,y-drop+.42,.26),oak,W,.047,True)
            if not b.low:
                if posts: b.stone((xx,.205-y,d-.32),(.52,.58,.5))
                b.bar((xx,-drop-.9,.08),(xx,-drop-.04,d-.22),.158,.16,oak)
                b.bar((s*(w*.5-.07),0,-.07),(s*(w*.5-.07),-drop,d+.13),.28,.19,oak)
        b.block((0,-drop-.045,d-.16),(w,.22,.26),oak,W,.03)

def wood(b,x,z,w=1.88,h=1.22):
    with b.at((x,0,z)):
        if b.low:
            b.block((0,h/2,0),(w,h,.85),oak)
            return
        b.hit((0,h*.45,0),(w,h*1.04,.86))
        for i in sg: b.block((i*w*.48,h*.5,0),(.13,h*1.21,.29),tar)
        for j in range(4):
            n=round(w/.35)-j//3
            for k in range(n):
                with b.at(((k-(n-1)*.5)*.331,(.5+j)*h/4,b.u(-.076,.076)),(90,b.u(-3,3),0)):
                    r=b.u(.159,.2)
                    b.turn((0,0,0),[(-.45,r),(.43,r*.96)],b.pick(timber),'bark',6,soft=False)
                    b.turn((0,0,0),[(.425,r*.89),(.443,r*.83)],b.pick([cut,oak,salt]),W,6)
def bench(b,x,z,w=1.85,goods=0,y=.57):
    b.block((x,y-.09,z),(w,.2,.743),oak,W,.044)
    if b.low:return
    b.hit((x,y*.43,z),(w,y*1.1,.74))
    for s in sg:
        b.block((x+s*(w*.5-.23),y*.4-.04,z),(.24,y*.93,.59),tar,W,.036)
    span=w*.38 if w<2.8 else w*.5-.221
    b.bar((x-span,.195,z),(x+span,.21,z),.14,.14,tar)
    if goods:
        for j in range(goods):
            with b.at((x-w*.31+j*.37,y,z+b.u(-.12,.12)),k=b.u(.72,1.23)):
                b.turn((0,0,0),[(0,.13),(.09,.18),(.29,.17),(.36,.096),(.42,.081),(.46,.115)],b.pick([oak,'8b6551','595255']), 'leather',8)
                b.turn((0,0,0),[(.452,.073),(.463,.074)],pitch,I,7)

def rack(b,x,y,z,w=1.7,num=5,hide=False):
    b.bar((x-w/2,y,z),(x+w/2,y+.057,z),.14,.19,cut)
    for t in sg:
        b.block((x+t*w*.434,y-.063,z-.19),(.13,.22,.51),tar)
    if b.low:return
    if hide:
        with b.at((x,y,z)):
            sweep(b,[[(a*f+dx,h,t*.065+.079*sin(a*7+dx)+.113) for a,t in [(-1,-1),(1,-1),(1,1),(.17,1),(-.58,1),(-1,1)]]
                     for h,f,dx in [(-1.64,.54,.08),(-1.33,.43,.02),(-1.07,.61,0),(-.62,.53,.03),(-.29,.76,0),(.07,.56,0)]],'957459','fur',False,[.48,.72,.87,1,1.19,1.28])
            for s in sg: b.bar((s*.615,-.3,.139),(s*w*.44,.06,.089),.044,.04,cut,fine=False)
        return
    for j in range(num):
        with b.at((x+(j-(num-1)*.5)*(w-.3)/num,y+.025,z+.04),(0,b.u(-40,45),b.u(-9,9)),b.u(.68,1.12)):
            b.curve([(0,-.26,0,.032),(.025,-.49,0,.12),(0,-.74,.01,.147),(-.04,-1.04,0,.027)],.13,b.pick(['978675','847a77','928d83']),'scales',6)
            b.sheet([(-.14,-.16),(.14,-.16),(0,-.357)],0,.055,oak)
            with b.detail():
                b.block((0,-.11,0),(.032,.31,.032),salt)
                b.disk((.012,-.875,.082),.023,.048,tar,n=6)

def balcony(b,x,y,z,w,d=1.18):
    with b.at((x,y,z)):
        b.block((0,0,d*.5),(w,.23,d+.12),oak,W,.043,True)
        b.block((0,.98,d),(w,.151,.18),oak,W,.03)
        for i in sg:
            u=i*(w/2-.11)
            b.block((u,.5,d),(.21,1.38,.21),tar,W,.035)
            b.block((u,.96,d*.5),(.15,.15,d),oak)
            b.bar((u,-1,0),(u,-.083,d-.11),.236,.22,tar)
        if b.low:return
        for j in range(round(w/.26)-1):
            u=w*((j+1)/round(w/.26)-.5)
            b.block((u,.493,d),(.13,.89,.135),b.pick(timber),W,taper=.65)
        b.block((0,.23,d),(w,.137,.16),tar)

def body(b,w,l,h,front,sides,back=(),doorx=0,bays=(),plain=False,prop=True):
    b.hit((0,(h-1.5)/2,0),(2*w,h+1.5,2*l))
    for end in sg:
        with b.at((0,0,end*l),(0,0 if end>0 else 180,0)):
            face(b,w,h,front if end>0 else back,doorx if end>0 else None,bays if end>0 else (),plain=plain or end<0)
            if end<0 and not b.low and h>3.7:
                for t in sg:
                    x=t*(w-.37)
                    b.bar((x,h-.23,.115),(t*(w*.46),max(2.64,h*.51),.115),.21,.231,oak)
                    if h>4.7:
                        b.bar((x,.84,.109),(t*w*.49,h*.53,.109),.236,.246,tar)
                if h>4.7:
                    b.bar((-w,h*.53,.091),(w,h*.53+.042,.091),.228,.261,tar)
            if not b.low and w>2.1:
                for s in sg:
                    b.bar((s*(w-.16),h-1.35,.147),(s*(w-1.31),h-.16,.147),.207,.214,oak)
    for s in sg:
        with b.at((s*w,0,0),(0,s*90,0)):
            windows=sides[0 if s<0 else 1]
            n=max(2,round(l*.68))
            div=[l*(j*2/n-1) for j in range(1,n) if all(abs(l*(j*2/n-1)-a)>.72 for a,_ in windows)]
            face(b,l,h,windows,bays=div,plain=plain)
            if b.low: continue
            for i,x in enumerate([-l+.18,*div,l-.18]):
                b.hit((x,h*.48,.131),(.38,h,.43))
                b.bar((x,h-1.1,.11),(x,h-.407,.72),.226,.235,oak)
                b.bar((x,h-.18,-.14),(x,h-.433,.79),.237,.29,tar)
                if prop and i%2==0 and i and x<l-.2:
                    b.bar((x,.2,.83),(x,h*.72,.16),.32,.33,oak)
                    b.stone((x,.116,.74),(.71,.49,.61))
            if h>4.9:
                b.bar((-l,3.16,.105),(l,3.18,.105),.26,.35,tar)
    if not b.low:
        for s in sg:
            for t in sg:
                b.hit((s*(w-.08),h*.5,t*l),(.49,h,.56))
                b.stone((s*w,.215,t*l),(.86,.71,.89))

def shop(b):
    body(b,3.61,4.94,5.94,[(-2.23,1.74),(1.86,1.84),(-1.03,4.48),(1.06,4.48)],
         ([(-1.62,1.88)],[(1.41,4.46),(-1.73,1.79)]),doorx=.18,bays=(-1.31,))
    gable(b,3.61,5.83,5.09,9.88,-.53,deck=(4.55,6.08,5.44,6.35,.44,.43))
    roof(b,4.55,6.08,5.44,6.35,-.53,.44,.43,fin=1.17,coarse=True)
    stack(b,1.72,8.12,-2.49,3.72)
    lean(b,-1.45,3.39,4.98,4.86,1.4,.58,False,True)
    bench(b,-2.19,5.63,2.21,4,.957)
    lamp(b,1.37,2.26,5.55)
    if b.low: b.disk((-.534,7.12,5.27),.69,.182,rust,W,8)
    if not b.low:
        antlers(b,(-.534,6.95,5.296), .698)
        shield(b,-.53,7.12,5.27,.679)
        with b.at((3.61,0,.03),(0,90,0)): rack(b,-.31,2.85,.54)
        b.bar((-3.64,3.28,5.04),(3.62,3.25,5.04),.316,.39,tar)
    with b.at((-4.1,0,-2.77),(0,-90,0)): wood(b,0,0)

def needle(b):
    body(b,2.62,2.09,6.78,[(.49,4.64)],([(.82,2.03)], [(-.87,4.77)]),[(0,1.92)],doorx=-.32)
    gable(b,2.62,6.74,5.48,4.18,.45,deck=(3.38,2.95,5.97,6.66,.25,.54))
    roof(b,3.38,2.95,5.97,6.66,.45,.25,.54,fin=.94)
    stack(b,-1.49,8.6,-1.08,3.21)
    balcony(b,.16,3.16,2.09,4.56,1.1)
    lamp(b,.94,2.24,2.77)
    bench(b,-1.81,2.69,1.38,1)
    with b.at((2.62,0,0),(0,90,0)):
        wood(b,-.79,.56,1.92,1.35)
        lean(b,1.02,2.95,.06,2.09,.94,.41,False)
    if b.low:return
    for s in b.both():
        b.bar((2.51,3.27,2.27),(1.03,5.98,2.27),.25,.27,oak)
        b.bar((2.47,6.24,2.21),(2.34,8.043,2.22),.32,.33,tar)
        b.bar((2.39,7.08,2.32),(.46,9.43,2.3),.264,.31,oak)
        with b.at((0,0,0),(0,90,0)):
            b.bar((-2.14,6.24,2.69),(2.14,6.21,2.69),.361,.49,oak)
    shield(b,.45,8.03,2.48,.67)
    rack(b,-1.14,5.68,2.55,1.5,hide=True)
    with b.at((-2.62,0,0),(0,-90,0)): rack(b,-.77,3.02,.47)
    shield(b,-1.11,3.77,3.33,.53,'5c5141')
    shield(b,.14,3.71,3.33,.46,'64594a')

def row(b):
    # shared party walls and sill, three different ridge lines
    body(b,4.65,1.96,3.55,[(-2.96,1.76),(3.22,1.81)],([(0,1.86)],[(0,1.72)]),
         [(-2.4,1.91),(1.65,1.81)],bays=(-1.61,1.68),plain=True,prop=False)
    for j,(x,h,r,leanx) in enumerate([(-3.33,3.36,3.83,.25),(0,3.59,5.16,-.18),(3.33,3.26,3.4,.17)]):
        with b.at((x,0,[0,.15,-.1][j])):
            gable(b,1.64,3.48,r-.22,4.19,leanx,True,(1.84,2.76+j*.094,h,r,.18,.128))
            roof(b,1.84,2.76+j*.094,h,r,leanx,.18,.128,fin=.71 if j==1 else 0,coarse=True,zig=j==1)
            if not b.low and j!=1:
                b.bar((-.76,4.38,2.25),(.73,4.43,2.25),.181,.214,cut)
    lamp(b,1.08,2.27,2.584)
    if not b.low: rack(b,-1.66,2.85,2.48,1.34,4)
    bench(b,3.07,2.53,2.18,2)
    stack(b,-1.98,4.49,-1.21,2.43)
    if b.low: b.disk((-.18,5.03,2.57),.61,.21,rust,W,8)
    if not b.low: shield(b,-.18,5.03,2.57,.61)


def birch(b,p,k):
    with b.at(p,k=k):
        if b.low:
            b.bar((0,-.21,0),(.46,2.11,.11),.13,.14,salt)
            b.turn((.38,1.67,0),[(-.43,.47),(.18,.78),(.71,.28)],lichen,'lightmoss',5,soft=False)
            return
        b.curve([(0,-.24,0,.112),(-.11,.49,0,.088),(.21,1.13,.02,.071),(.28,1.67,0,.054),(.73,2.31,.07,.023)],.089,'bdb09a','palebark',7)
        for i,(x,y,z) in enumerate([(-.52,1.44,.12),(.82,1.53,-.04),(.03,1.86,-.48),(.22,2.27,.31),(.98,2.4,-.07)]):
            b.curve([(.16,1.04,0,.054),(x*.56,y-.22,z*.5,.041),(x,y,z,.021)],.046,salt,'palebark',5)
            for _ in range(12):
                b.card((x+b.u(-.16,.16),y-.13,z+b.u(-.21,.21)),(b.u(-1,1),b.u(.1,.79),b.u(-1,1)),(1,.11,b.u(-1,1)),.42,.391,'broad',b.pick(['a49153','888252','7b7746']),nrm=(.12,1,0))

def turfhouse(b):
    body(b,3.46,4.84,3.56,[(-2.11,1.71),(2.36,1.78)],([(-2.01,1.82),(2,1.74)],[(1.61,1.78)]),[(0,1.71)])
    gable(b,3.46,3.47,3.53,9.68,.77,deck=(4.33,5.53,3.03,4.42,.34,.47))
    roof(b,4.33,5.53,3.03,4.42,.77,.34,.47,True,0,True,False)
    birch(b,(-.31,6.36,-.91),1.16)
    with b.at((0,0,5.49)):
        roof(b,1.72,1.16,2.89,1.67,-.19,.1,.086,fin=.61,coarse=True,zig=False)
        for s in sg:
            b.block((s*1.36,1.51,.84),(.28,3.41,.31),tar,W,.05,True)
            if not b.low:
                b.stone((s*1.36,.15,.84),(.55,.67,.55))
                b.bar((s*1.36,2.38,.842),(s*.47,3.85,.85),.21,.22,oak)
    lamp(b,-1.02,2.24,5.49)
    bench(b,2.37,5.49,1.61,1)
    with b.at((3.46,0,0),(0,90,0)): wood(b,-2.18,.555,2.27,1.34)
    stack(b,-2.24,4.21,-2.75,2.97)
    if not b.low:
        rack(b,-2.32,2.8,5.32,1.55,4)
        b.bar((.19,5.524,5.012),(1.49,5.54,5.012),.22,.26,oak)
        antlers(b,(.77,5.53,5.08),.481)

def fence(b,w):
    n=ceil(w/1.73)
    b.hit((0,.51,0),(w,1.21,.21))
    for j in range(n+1):
        x=w*(j/n-.5)
        b.block((x,.42,0),(.22,1.93,.24),tar,W,.036,taper=.76)
        if not b.low:
            b.stone((x,.083,0),(.51,.44,.45))
            b.block((x,1.16,0),(.231,.092,.26),ore,I)
    for y in (.42,1.019): b.bar((-w/2,y,.12),(w/2,y+.07,.12),.181,.17,oak)
    if not b.low:
        for j in range(n):
            b.bar((w*(j/n-.5),.4,-.023),(w*((j+1)/n-.5),1.081,-.023),.133,.108,cut)

def croft(b):
    with b.at((-1.48,0,-.05)):
        body(b,3.23,2.14,3.23,[(-1.84,1.81)],([(-.3,1.69)],[(.84,1.72)]),[(-.83,1.82)],doorx=.79)
        gable(b,3.23,3.17,2.36,4.28,-.63,deck=(4.11,3.17,2.88,3.04,.17,.32))
        roof(b,4.11,3.17,2.88,3.04,-.63,.17,.32,True,0)
        stack(b,1.69,3.83,-.96,2.37)
        birch(b,(-1.18,5.71,-.51),.85)
        lamp(b,1.89,2.21,2.77)
        bench(b,-1.76,2.739,2.19,3)
        if not b.low:
            rack(b,-.647,4.77,2.59,1.87)
            shield(b,-2.44,3.59,2.47,.49)
    with b.at((5.49,0,-.22),(0,90,0)): fence(b,5.72)
    with b.at((3.51,0,-3.07)): fence(b,3.94)
    with b.at((4.64,0,2.65)): fence(b,1.7)
    wood(b,3.77,-2.47,2.67,1.24)
    for s in sg: b.block((3.68+s*1.263,1.11,-.55),(.21,3.01,.23),tar,W,.035,True)
    rack(b,3.68,2.37,-.55,2.79,8)

def furrier(b):
    with b.at((-1.59,0,-.27)):
        body(b,2.71,2.57,4.16,[(-1.32,1.87)],([(1.23,1.72)],[(.71,1.85)]),[(-.46,1.77)],doorx=.98)
        gable(b,2.71,4.07,4.48,5.14,-.65,deck=(3.47,3.37,3.82,5.53,.32,.29))
        roof(b,3.47,3.37,3.82,5.53,-.65,.32,.29,fin=1.2)
        stack(b,1.22,6.07,-1.87,2.92)
        lamp(b,2.09,2.27,3.19)
        bench(b,-1.29,3.21,1.97,1)
        if not b.low:
            rack(b,-.661,6.63,2.95,1.72,hide=True)
            shield(b,.67,4.17,2.92,.66)
            with b.at((-2.71,0,0),(0,-90,0)): rack(b,-.97,2.86,.46,hide=True)
    with b.at((1.07,0,-.297),(0,90,0)):
        lean(b,0,4.03,0,6.16,3.96,1.23,True,True)
        bench(b,-.53,.689,3.52,4,.95)
        b.block((0,-.14,1.91),(5.78,.39,3.89),'52453b',W,.04,True)
        if not b.low:
            for j in range(15):
                b.block(((j-7)*.383,.064,1.89),(.373,.09,3.79+.093*sin(j)),b.pick(timber),W,.021)
            for j in range(4):
                b.stone((-2.83+.03*j,.081,j*.837+.576),(.421,.273,.896))
        for s in sg:
            b.bar((s*2.84,1.84,3.62),(s*2.83,3.19,2.34),.221,.247,oak)
            b.bar((s*2.83,2.67,3.57),(s*1.86,2.67,3.67),.18,.21,tar)
        rack(b,1.54,2.69,3.43,1.84,hide=True)
        if not b.low:
            b.bar((-2.79,2.77,3.072),(-2.78,3.66,.11),.2,.21,tar)
            with b.at((-2.79,0,1.94),(0,-90,0)): rack(b,0,2.94,.23,1.93,hide=True)
            wood(b,1.41,1.85,1.89,1.09)


def keelhouse(b):
    body(b,3.91,2.33,4.23,[(-2.52,1.78),(2.39,1.77)], ([(.68,1.85)], [(-.41,1.78)]), [(1.19,1.72)],doorx=-.17,bays=(-1.54,1.496))
    lamp(b,1.026,2.29,2.95)
    bench(b,-2.63,2.99,1.95,2)
    if not b.low: rack(b,2.61,2.93,2.79,1.78,5)
    # Inverted boat. Sweep a series of overlapping strakes between
    # transverse frames, pinching the beam towards the stems.
    def hull(t,v,ex=0):
        a=1.43*v
        breadth=3.41-.62*t**4
        return (t*4.62,3.98+1.16*t**4+sin(a)*(3.44-.56*t*t)+ex*sin(a),breadth*(cos(a)-v*.14)+ex*cos(a))
    for s in sg:
        with b.at(k=(1,1,s)):
            n=6 if b.low else 14
            rows=5 if b.low else 11
            for j in range(rows):
                v=j/rows
                u=(j+1)/rows
                c=b.pick(['513934','63493a','755645','634839','594539'])
                for i in range(n):
                    a,e=[-1+2*q/n for q in (i,i+1)]
                    # face and clinker lip, closed by inner hull
                    Q=np.array([hull(x,f,k) for x in (a,e) for f,k in [(v,.112),(u,.112 if b.low else .017),(u,-.27),(v,-.27)]])
                    t=[(0,4,5),(0,5,1)]
                    if b.low:
                        if j==0: t.extend([(0,3,7),(0,7,4)])
                    else:
                        t.extend([(1,5,6),(1,6,2),(3,2,6),(3,6,7),(0,3,7),(0,7,4)])
                    b.tri(Q[t],None,None,W,c)
                    if not i:
                        for side in b.both():
                            b.tri(Q[[(0,1,2),(0,2,3)]],None,None,W,cut)
            for j in range(4):
                a,e=hull(0,j/4,-.12),hull(0,(j+1)/4,-.12)
                with b.at((np.array(a)+e)*.5,(degrees(atan2(a[2]-e[2],e[1]-a[1])),0,0)):
                    b.hit((0,0,0),(8.61,hypot(a[1]-e[1],a[2]-e[2])+.12,.43))
            for x in (-.91,-.54,0,.54,.91):
                if b.low and abs(x)!=.91: continue
                sections=3 if b.low else 8
                for j in range(sections):
                    b.bar(hull(x,j/sections,.113),hull(x,(j+1)/sections,.113),.21,.24,tar)
            for j in range(6):
                a,e=hull(j/3-1,0,.104),hull((j+1)/3-1,0,.104)
                b.bar(a,e,.35,.25,tar)
            if b.low:
                for i in range(-3,4):
                    x,y,z=hull(i*.223,0,.221)
                    b.disk((x,y-.028,z),.469,.14,rust if not i and s>0 else oak,W,5)
            else:
                for i in range(-3,4):
                    x,y,z=hull(i*.223,0,.22)
                    shield(b,x,y-.028,z,.46 if i%2 else .488,rust if not i and s>0 else b.pick([tar,oak,'635d53']),i!=0 or s<0)
    for j in range(8):
        a,e=hull(j/4-1,1,.15),hull((j+1)/4-1,1,.15)
        b.bar(a,e,.45,.46,tar)
    for s in b.both():
        # end frames, stepped and caulked
        with b.at((4.22,0,0),(0,90,0)):
            b.sheet([(-2.91,3.99),(2.91,3.99),(2.61,5.72),(1.48,7.21),(0,7.98),(-1.48,7.21),(-2.61,5.72)],-.392,.76,tar)
            if not b.low:
                for j in range(-6,7):
                    b.plank(j*.419,4.15,.079,.41,3.66-2.51*(abs(j)/6)**2,.247)
                b.bar((-2.95,4.24,.119),(2.95,4.24,.119),.32,.28,oak)
                for t in sg:
                    b.bar((t*2.8,4.12,.18),(0,7.79,.18),.293,.354,oak)
                    b.bar((t*2.37,1.05,-.24),(t*2.49,4.31,.21),.349,.34,tar)
                rack(b,0,6.17,.426,1.83,hide=True)
            b.bar((0,4.01,.21),(0,8.46,.339),.52,.5,oak,solid=True)
            beast(b,(0,7.94,.349),1.18)
    if not b.low:
        for s in sg:
            for i in sg: b.bar((i*3.66,1.21,s*2.45),(i*4.11,4.79,s*2.99),.29,.32,oak)


def brazier(b,x):
    with b.at((x,0,11.4)):
        b.block((0,.024,0),(1.19,3.048,1.22),tar,R,.06,True,taper=.75)
        b.block((0,2.11,0),(.47,1.92,.49),oak,W,.07,True)
        b.turn((0,3.4,0),[(-.55,.24),(-.16,.695),(0,.721)],ore,I,6 if b.low else 12,soft=False)
        if b.low:return
        for j in range(4): b.stone((0,.18+.388*j,0),(1.43-.109*j,.446,1.32-.09*j))
        for y in (1.69,2.69):
            b.block((0,y,0),(.61,.171,.594),ore,I,.035)
            b.pin(0,y,.31,.066)
        for s in sg: b.bar((s*.174,2.24,0),(s*.625,3.32,0),.155,.172,tar)
        b.turn((0,3.39,0),[(-.15,.73),(-.039,.76),(0,.73),(-.01,.62)],steel,I,12,cap=False)
        b.flame((0,3.4,0),.8,1.5)
        b.mark('fire',(0,3.9,.2))

def hall(b):
    b.large=True
    body(b,5.37,9.94,5.52,[(-3.38,2.18),(3.38,2.18),(0,4.26)],
         ([(-4.67,2.06),(4.91,2.05)], [(-4.91,2.02),(4.72,2.16)]),doorx=0,bays=(-2.31,2.31),plain=True)
    gable(b,5.37,5.41,7.77,19.88,.16,True,(6.36,10.92,4.88,8.87,.71,.61))
    roof(b,6.36,10.92,4.88,8.87,.16,.71,.61,fin=1.94,coarse=True)
    with b.at((0,0,-1.28)):
        b.block((0,13.1,0),(4.01,5.68,7.42),tar,W,solid=True)
        gable(b,2.005,15.11,3.57,7.43,-.18,True,(2.91,4.58,14.74,4.54,.35,.33))
        roof(b,2.91,4.58,14.74,4.54,-.18,.35,.33,fin=1.19,coarse=True,zig=False)
        for s in b.both():
            b.block((2.009,12.108,0),(.438,.42,7.47),oak)
            for j in (-1,1):
                b.bar((1.961,12.29,j*3.371),(1.961,14.77,j*.319),.26,.32,oak)
                b.block((1.83,13.379,j*3.661),(.45,3.55,.442),oak,W,.056)
        if not b.low:
            for s in b.both():
                for j in range(-3,4): b.block((1.98,13.74,j*1.126),(.318,3.05,.28),oak)
                b.block((2.02,14.69,0),(.48,.23,7.67),cut)
    with b.at((0,0,10.59)):
        roof(b,2.87,1.27,3.69,3.52,0,.12,.21,fin=1.03,coarse=True,zig=False)
    for s in sg:
        b.block((s*2.27,1.43,11.51),(.46,5.47,.48),oak,W,.06,True)
        b.bar((s*2.25,2.95,11.52),(0,6.21,11.52),.31,.35,tar)
        brazier(b,4.2*s)
        lamp(b,s*1.31,2.38,10.64)
        if not b.low:
            b.stone((s*2.27,.24,11.51),(.86,.79,.83))
            b.bar((s*2.28,3.99,11.52),(s*2.28,3.97,9.84),.44,.51,tar)
            b.bar((s*4.87,5.59,10.1),(0,10.6,10.1),.43,.47,oak)
            b.bar((s*3.74,5.2,10.26),(s*.94,9.39,10.26),.33,.38,tar)
    if b.low: b.disk((.16,9.79,10.44),1.124,.254,rust,W,8)
    if not b.low:
        shield(b,.16,9.79,10.469,1.124)
        bench(b,-3.91,10.52,2.36,3)
        with b.at((5.37,0,-.78),(0,90,0)): rack(b,0,3.56,.61,3.44,8)


def antlers(b,p,k):
    with b.at(p,k=k):
        for s in b.both():
            b.curve([(.48,0,0,.245),(1.64,.66,.03,.181),(2.28,1.54,.31,.123),(2.57,2.43,.72,.012)],.161,salt,'palebark',5 if b.low else 9)
            if b.low: continue
            for x,y,z,h in [(1.15,.39,.043,1.36),(1.67,.71,.06,1.32),(2.08,1.29,.24,.83)]:
                b.curve([(x,y,z,.135),(x-.104,y+h*.59,z-.11,.094),(x+.072,y+h,z-.05,.012)],.1,cut,'palebark',5)
            b.curve([(1.21,.406,.033,.122),(1.26,.739,.733,.081),(.92,1.21,1.03,.013)],.089,salt,'palebark',7)
            b.curve([(2.235,1.51,.329,.123),(2.77,2.07,.33,.091),(2.93,2.65,.11,.017)],.1,salt,'palebark',7)

def warden(b):
    # The old watchman. Slab shoulders, two fists on the haft of a stone axe.
    with b.at((0,0,-.83)):
        ash='85817a'
        grey='635f5d'
        b.block((0,.11,0),(4.18,3.22,2.84),grey,'crag',.16,True,taper=.87)
        b.block((0,3.03,0),(3.38,3.57,2.27),grey,'crag',.26,True,taper=.68)
        b.block((0,5.97,-.13),(2.54,2.71,2.09),ash,'crag',.27,True,taper=.83)
        b.bar((-2.36,4.28,.34),(2.36,4.24,.34),1.41,1.79,ash,R,solid=True)
        antlers(b,(0,6.77,-.2),1.14)
        for s in b.both():
            b.bar((1.93,4.51,.646),(1.32,2.72,1.19),1.112,1.18,grey,R,solid=True)
            b.bar((1.52,2.91,1.24),(.67,3.17,1.53),.94,.92,ash,R,solid=True)
            b.bar((.068,6.18,1.13),(1.126,6.54,.84),.405,.53,'989284',R)
            b.sheet([(.21,5.57),(.82,4.38),(1.19,5.99)],1.017,.54,ash,R)
            b.sheet([(.11,6.09),(.89,6.24),(.77,5.9),(.36,5.807)],1.134,.27,'322e31',R)
            b.sheet([(.01,5.46),(1.08,4.73),(.81,4.28),(.01,4.95)],1.47,.53,ash,R)
            b.bar((1.14,6.61,.15),(1.41,4.77,.35),.71,1.23,grey,R)
            if b.low: continue
            b.bar((.38,5.97,1.28),(.71,6.046,1.24),.116,.122,salt,R)
            for i in range(4):
                b.stone((.405+i*.201,3.216-i*.031,1.977),(.241,.703,.31),'948e84')
                b.bar((.33+i*.19,2.77,.97),(.28+i*.24,1.36,1.116),.19,.39,ash,R)
            b.stone((1.78,4.96,.27),(1.426,.23,1.491),frost,'snow')
            b.stone((1.13,3.61,1.41),(.84,.155,.59),frost,'snow')
            for j in range(4):
                x=.173+j*.508
                b.stone((x,.162,-1.466),(.68,.45,.56),lichen,'mossrock')
            for j in range(3):
                with b.at((1.463,4.1-j*.24,-1.263),(0,0,38)):
                    b.block((0,0,0),(.292,.34,.12),oak,R,.047)
            for i in range(10):
                with b.at((.942-.031*i,5.06-i*.224,1.443-.04*i),(0,0,(-1)**i*34)):
                    b.block((0,0,0),(.296,.641,.36),b.pick(granite),R,.072)
            for j in range(4):
                b.stone((1.95,.193+j*.42,0),(.73,.53,2.71))
                b.stone((1.16,.19+j*.42,1.214),(1.26,.52,.583))
                b.stone((.468,.193+j*.42,-1.271),(1.06,.55,.586))
            b.bar((1.15,6.6,-1.11),(1.55,1.62,-1.225),.324,.48,grey,R)
            b.bar((1.69,4.2,-1.07),(.12,2.14,-1.23),.351,.37,ash,R)
        b.sheet([(-.23,6.2),(.23,6.2),(.372,5.4),(0,5.262),(-.372,5.4)],1.44,.72,'989182',R)
        b.block((0,6.812,-.08),(2.91,.497,2.62),grey,R,.139,taper=1.12)
        b.block((0,7.481,-.08),(2.87,1.01,2.41),ash,R,.205,taper=.52)
        b.block((0,7.978,-.12),(1.581,.237,1.45),frost,'snow',.095)
        b.block((0,4.16,1.301),(1.297,1.956,.71),grey,R,.14,taper=1.42)
        b.bar((0,1.11,1.778),(0,3.95,1.778),.355,.399,oak,W,solid=True)
        if not b.low:
            for y in (1.307,2.55,3.726):
                b.block((0,y,1.778),(.424,.207,.476),ore,I,.038)
                b.pin(0,y,2.017,.082)
            for j in range(9):
                a=2*pi*j/9
                b.stone((.22*cos(a),3.979+.072*sin(a),1.786+.229*sin(a)),(.235,.214,.234),'79726b')
        for s in b.both():
            b.sheet([(.1,2.51),(.92,2.32),(1.36,1.19),(.28,1.58)],1.785,.34,ore,I)
            if not b.low:
                b.sheet([(.846,2.35),(1.168,2.47),(1.717,1.11),(1.19,1.26)],1.79,.376,steel,I)
                for j in range(4):
                    b.bar((.161+j*.117,4.81,1.661),(.044+j*.088,3.61,1.618),.125,.204,b.pick(granite),R)
        if not b.low:
            shield(b,0,6.912,1.331,.404,rust)
            with b.at(r=(0,180,0)): shield(b,0,4.29,1.297,.94,tar)
            for s in sg:
                with b.at((s*2.345,4.23,.27),(0,s*90,0)): shield(b,0,0,0,.746,oak)
    b.turn((0,0,1.5),[(-1.5,1.115),(.21,1.25),(.36,1.04)],tar,'cinders',9 if b.low else 18)
    if b.low:
        for s in b.both():
            b.bar((1.18,6.56,-1.11),(1.51,1.62,-1.219),.314,.475,grey,R)
            b.bar((.94,5.1,1.46),(.69,3.03,1.31),.33,.34,grey,R)
            b.block((s*.569,3.236,1.846),(.71,.73,.52),ash,R)
            b.disk((1.19,4.23,1.278),.449,.23,tar,W,7)
        b.disk((0,6.912,1.331),.404,.21,rust,W,8)
        b.disk((0,4.29,-1.297),.94,.191,tar,W,8)
        b.block((0,6.58,-1.147),(2.43,.22,.343),grey,R)
        b.block((0,3.33,-1.147),(2.43,.22,.343),grey,R)
        b.bar((0,1.29,-1.15),(0,5.67,-1.15),.27,.33,ash,R)
        b.turn((0,0,1.5),[(.1,1.27),(.44,1.213),(.45,.826)],ash,R,10)
        return
    b.flame((0,.4,1.5),1.5,2.4)
    b.mark('fire',(0,1.6,1.5))
    for i in range(13):
        with b.at((0,0,1.5),(0,360*i/13,0)):
            b.stone((0,.18,1.06),(.63,.521,.51),b.pick(granite))
            b.hit((0,.101,1.05),(.62,.56,.48))
    b.hit((0,.09,1.5),(1.79,.57,1.72))
    for j in range(5):
        with b.at((0,.39,1.5),(0,j*61,0)): b.bar((-.739,.018,0),(.65,.151,0),.138,.165,tar,'cinders')
    for i in range(32):
        x=b.u(-2.16,2.16)
        z=b.pick([-2.21,.422])
        b.stone((x,.076,z),(.577,.341,.493),b.pick([peat,grey,lichen]),'mossrock')


def gate(b):
    # The bridge rests on paired bents outside the road easement.
    for s in b.both():
        b.block((4.73,.39,0),(2.55,3.78,3.38),'585453','lightcobble',.101,True,.83)
        b.block((4.73,5.685,0),(1.74,7.55,2.65),tar,W,.14,True,.78)
        if not b.low:
            for j in range(5):
                b.stone((4.73,.218+j*.467,0),(2.64-j*.068,.546,3.55-j*.055))
            for j in range(6): b.block((5.57,5.67,j*.468-1.18),(.22,7.38,.438),b.pick(timber),W,.037)
        for t in sg:
            with b.at(k=(1,1,t)):
                b.bar((3.84,1.77,1.42),(4.16,9.48,1.18),.688,.686,oak,solid=True)
                b.bar((5.61,1.87,1.42),(5.28,9.13,1.18),.598,.624,oak,solid=True)
                b.bar((3.62,5.472,1.54),(1.12,7.91,1.54),.556,.611,tar,solid=True)
                lamp(b,4.2,4.6,2.36)
                if not b.low:
                    b.bar((3.67,5.251,1.72),(1.08,7.73,1.72),.202,.431,cut)
                    for j in range(4): b.plank(4.09+j*.41,2.32,1.467,.399,5.58,.25,b.pick(timber))
                    b.bar((3.49,5.52,1.577),(5.961,5.56,1.577),.353,.556,tar)
                    b.bar((3.76,2.279,1.477),(5.76,2.33,1.477),.319,.606,tar)
                    b.pin(3.92,5.55,1.882,.149)
                    b.pin(5.48,5.55,1.882,.149)
        b.block((4.696,7.61,0),(2.917,.532,4.04),oak,W,.054,True)
    b.block((0,8.676,0),(11.16,2.776,2.55),tar,W,.098,True)
    with b.at(r=(0,90,0)):
        gable(b,1.44,9.57,2.07,11.12,.035,True,(2.274,5.886,9.22,3.03,.428,.282))
        roof(b,2.274,5.886,9.22,3.03,.035,.428,.282,fin=1.06,coarse=True,zig=False)
    for s in sg:
        with b.at(k=(1,1,s)):
            b.block((0,7.638,1.46),(12.068,.644,.62),oak,W,.07)
            b.block((0,9.491,1.42),(11.82,.406,.609),oak,W,.065)
            shield(b,0,7.941,2.152,.969)
            if not b.low:
                for j in range(-5,6):
                    x=j*1.007
                    b.bar((x-.508,7.88 if j%2 else 9.32,1.327),(x+.508,9.32 if j%2 else 7.88,1.327),.219,.29,cut)
                for i in sg:
                    shield(b,i*4.71,6.61,1.798,.667,tar,True)
                    b.block((i*3.047,7.62,1.449),(.303,.73,.71),ore,I,.037)
                    b.pin(i*3.047,7.64,1.831,.089)

def stall(b):
    # Salt fish, tallow and hides. Keeper behind the counter.
    for t in sg:
        z=-1.56 if t<0 else 1.16
        h=3.34 if t<0 else 2.88
        for s in sg:
            b.block((s*2.657,h*.5-.74,z),(.242,h+1.52,.251),oak,W,.041,True)
            if not b.low:
                b.stone((s*2.657,.108,z),(.455,.454,.468))
                b.bar((s*2.657,h-.875,z),(s*1.86,h-.15,z),.168,.171,tar)
                b.pin(s*2.657,h-.251,z+.161,.059)
        b.bar((-3.036,h-.193,z),(3.036,h-.17,z),.24,.26,tar,solid=True)
    for s in sg:
        b.bar((s*2.679,3.25,-1.844),(s*2.679,2.756,1.573),.182,.227,oak,solid=True)
    for j in range(2 if b.low else 8):
        n=2 if b.low else 8
        a,e=[-3.028+6.056*k/n for k in (j,j+1)]
        def canvas(x,z):
            return (x,3.088-.153*z-.284*(1-(x/3)**2)+.061*cos(x*4),z)
        with b.at((0,0,0),(8.68,0,0)):
            b.bar(canvas(a,-.46),canvas(e,-.46),.136,3.51,'625549','fabric',fine=False)
        if not b.low:
            for t in range(4):
                u,v=[a+(e-a)*(t+i)/4 for i in (0,1)]
                y=canvas((u+v)/2,1.48)[1]
                b.sheet([(u,y+.28),(v,y+.28),(v,y-.178),((u+v)/2,y-b.u(.239,.33)),(u,y-.157)],1.663,.109,'66584b','fabric')
    b.block((0,.323,.723),(5.49,1.21,1.022),tar,W,.047,True)
    b.block((0,.987,.723),(5.761,.166,1.17),cut,W,.038,True)
    b.block((0,.38,-1.57),(5.24,1.56,.18),tar,W,.031,True)
    b.bar((-2.74,1.16,-1.571),(2.74,1.14,-1.571),.167,.262,oak)
    b.bar((-2.76,.183,-1.571),(2.76,.16,-1.571),.176,.272,oak)
    for i in range(11):
        if not b.low: b.block(((i-5)*.474,.532,-1.623),(.464,1.07,.184),b.pick(timber),W,.026)
    b.bar((-2.72,2.34,1.32),(-.58,2.385,1.32),.153,.16,tar)
    b.bar((-.69,2.39,1.319),(-.67,2.771,1.201),.083,.089,oak)
    rack(b,-1.59,2.35,1.32,1.932,6)
    rack(b,1.61,2.87,-1.49,1.972,hide=True)
    for j in range(3):
        b.hit(((j-1)*1.761,1.224,.682),(1.638,.31,.882))
    for i in range(6):
        with b.at((-2.49+i,.01,0)):
            b.hit((0,2.948+.041*(i-2.5)**2,-.02),(.992,.22,3.33))
    if b.low:
        for i in range(3):
            b.block(((i-1)*1.77,1.213,.701),(1.611,.307,.86),oak)
            for j in range(4):
                b.block(((i-1)*1.77+(j-1.5)*.352,1.387,.7),(.321,.241,.51),cut if i else steel)
        for j in range(5): b.block((-2.213+j*.318,1.971,1.37),(.216,.752,.194),salt)
        b.block((1.61,2.06,-1.41),(1.302,1.632,.134),cut)
        for s in sg:
            b.bar((s*2.657,2.011,1.16),(s*1.86,2.72,1.16),.161,.175,tar)
            for k in range(6):
                b.block((s*(k+.5)*.495,2.473+.009*k*k,1.666),(.491,.309,.151),'66584b','fabric')
        b.disk((2.391,.631,1.408),.435,.11,rust,W,8)
        return
    b.mark('stall',(-1.6,1.4,-1.2))
    for j in range(16): b.plank((j-7.5)*.339,.041,1.312,.332,.865,.144)
    for s in sg:
        with b.at((s*2.709,0,0)):
            for y in (.247,1.513):
                b.block((0,y,-1.56),(.282,.133,.287),ore,I,.023)
            with b.detail():
                for y in (2.29,2.36,2.43): b.block((0,y,1.167),(.311,.057,.301),cut,'fabric')
    b.bar((-2.811,.171,1.359),(2.77,.174,1.359),.193,.135,oak)
    for j in range(3):
        with b.at(((j-1)*1.77,1.059,.664),(0,b.u(-3,3),0)):
            b.block((0,.051,0),(1.644,.112,.92),tar)
            for s in sg:
                b.block((s*.771,.161,0),(.106,.29,.907),oak)
                b.block((0,.167,s*.404),(1.582,.208,.091),cut)
            if not j:
                for i in range(7):
                    with b.at(((i-3)*.187,.256,0),(88,b.u(-5,5),0)):
                        b.turn((0,0,0),[(-.441,.036),(-.27,.104),(.15,.095),(.317,.035),(.441,.097)],'968e80','scales',7)
            elif j==1:
                for i in range(4):
                    b.turn(((i-1.5)*.342,.119,.038),[(0,.115),(.22,.183),(.37,.109),(.418,.063),(.474,.076)],b.pick([oak,cut,'705144']),'leather',8)
            else:
                for i in range(4):
                    b.block((0,.184+.136*i,.002*i),(1.33-i*.087,.15,.741),b.pick(timber),'fur',.048)
    shield(b,2.391,.631,1.408,.435)
    # The catch is counted in knots on a wooden reckoning stick.
    b.bar((-1.117,.653,1.351),(1.04,.56,1.351),.241,.134,tar)
    with b.detail():
        for j in range(14):
            x=(j-7)*.125
            b.bar((x,.516-x*.04,1.426),(x+.046,.684-x*.04,1.426),.032,.042,cut,fine=False)
    for s in sg:
        with b.at((2.276*s,0,-.544)):
            b.turn((0,0,0),[(-.09,.319),(.146,.378),(.496,.403),(.874,.334)],oak,W,11,soft=False)
            b.hit((0,.419,0),(.701,.88,.694))
            for y,r in [(.15,.391),(.712,.38)]: b.turn((0,0,0),[(y,r),(y+.073,r)],ore,I,11)
            b.turn((0,.871,0),[(0,.343),(.048,.331)],cut,W,11)

# BUILD
jobs=[('01',shop),('a',needle),('c',row),('00',turfhouse),('e',croft),('b',furrier),('d',keelhouse),('02',hall),('03',warden),('g',gate),('04',stall)]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for seed,(key,fn) in enumerate(jobs):
    if not [a for a in args if not a.startswith('--')] or key in args:
        build('tk_gate_north' if key=='g' else ('hm_north_' if key.isdigit() else 'hs_north_')+key,fn,seed+64)

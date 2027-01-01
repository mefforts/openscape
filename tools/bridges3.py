# The ferrymen's road. Coordinates are metres, Y up.
import os,sys,random
from math import pi,sin,cos,atan2,degrees,hypot
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import B,hexc,np,norm,SC,L
# Explicit edge profiles, including the edges left open for the next piece.
kit.CRISP=False
W,M,F,S,P='planks','brushed','fabric','flags','paint'
iron='494548'
black='272329'
bronze='ac8050'
snow='c3c8c5'
signs=(-1,1)
styles={
# wall, face, cornice, timber, hand-worn wood, paving, paving layer, cutwater width
'down':('rubble','72685a','998875','433633','79543a','837765','lightcobble',5.44),
'north':('crag','57575a','85827b','362e2c','714d38','796356','boards',4.62),
'lamp':('ashlar','696864','8e887a','452c26','88513a','886953','boards',4.43),
'sand':('lightearth','aa6946','cd9765','644334','b7895a','b58c68','pavers',5.54),
'glow':('mossrock','54544a','82806b','3e3429','716047','6d6251','slates',5.77),
'kiln':('bricks','534947','77645a','343439','884d34','706362','clinker',6.08),
'steppe':('lightrock','756555','94846c','48352b','8a5f3e','906e54','boards',5.48),
'end':('ashlar','70665d','a1957d','413531','80583a','837765','flags',5.59)}
def tone(t,s):return hexc(t)*s
def flip(b,axis=0):
    for i in signs:
        k=[1]*3;k[axis]=i
        with b.at(k=k): yield i
def facets(b,v,faces,l,t,e=0):
    # convex solids
    a=np.asarray(v,float)
    q=a[[[f[0],f[i],f[i+1]] for f in faces for i in range(1,len(f)-1)]]
    n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
    rev=((q[:,0]-a.mean(0))*n).sum(1)<0
    q[rev]=q[rev,::-1]
    b.tri(q,None,None,l,t,emit=e)
def rings(b,A,B,l,t,cap=True,e=0):
    n=len(A)
    facets(b,A+B,([(list(range(n))),list(range(n,2*n))] if cap else [])+
           [(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)],l,t,e)
def rect(w,h,c):
    x,y=w/2,h/2
    if not c:return [(-x,-y),(x,-y),(x,y),(-x,y)]
    c=min(c,x*.65,y*.65)
    return [(-x+c,-y),(x-c,-y),(x,-y+c),(x,y-c),(x-c,y),(-x+c,y),(-x,y-c),(-x,-y+c)]
def box(b,x,y,z,w,h,d,t,l=W,c=0,r=1,e=0):
    p=rect(w,d,0 if b.f or min(w,d,h)<.24 else c)
    rings(b,*[[(x+i*scale,y+j*h/2,z+k*scale) for i,k in p] for j,scale in ((-1,1),(1,r))],l,t,e=e)
def beam(b,A,C,w,t,l=W,h=None,c=0,cap=True):
    a=np.array(A);v=np.array(C)-a
    with b.at(a+v/2,(-degrees(atan2(v[1],hypot(v[0],v[2]))),degrees(atan2(v[0],v[2])),0)):
        p=rect(w,h or w,0 if b.f else c)
        rings(b,*[[(x,y,s*np.linalg.norm(v)/2) for x,y in p] for s in signs],l,t,cap)
def tube(b,pts,t,l='bark',n=8,cap=True):
    b.loft([(p[:3],p[3],p[4] if len(p)>4 else p[3]) for p in pts],l,t,n if not b.f else 5,cap=cap)
def side(b,q,x,X,t,l=S,e=0):
    rings(b,*[[(a,y,z) for z,y in q] for a in (x,X)],l,t,e=e)
def peg(b,x,y,z,R=.055,t=bronze):
    with b.detail(): box(b,x,y,z,.076,R*2,R*2,t,M)
def slab(b,x,y,z,w,h,d,t,l):
    # hewn coping with chamfered crown
    if b.f:return box(b,x,y,z,w,h,d,t,l)
    p=rect(w,d,.068)
    for u,v,s,k in [(-.5,.24,1,1),(.24,.5,1,1-.09/w)]:
        rings(b,*[[(x+a*f,y+i*h,z+j*(1-(1-f)*w/d)) for a,j in p] for i,f in ((u,s),(v,k))],l,t,False)
    facets(b,[(x+a*.8,y,z+j*.8) for a,j in p]+[(x+a*(1-.09/w),y+.5*h,z+j*(1-.09/d)) for a,j in p],[list(range(8,16))],l,tone(t,1.15))
    facets(b,[(x+a,y-h*.5,z+j) for a,j in p]+[(x,y,z)],[list(range(8))],l,t)
def deck(b):
    a=3 if b.id=='end' else 16
    y=.05 if a==3 else 0
    h=.54 if a==3 else .53
    plank=b.floor=='boards'
    if not b.f:
        b.colbox((0,-.22 if a==3 else -.19,0),((8 if a==3 else {'north':8.2,'lamp':8.06,'glow':7.92,'down':8.18,'sand':8.18,'kiln':8.5,'steppe':7.72}[b.id]),.54 if a==3 else .38,2*a))
    # one continuous sewn top; colour breaks on transverse board/flag joints
    v=[(x,y+u,z) for z in (-a,a) for x,u in [(-4,0),(-4,-h),(4,-h),(4,0)]]
    facets(b,v,[(0,1,5,4),(1,2,6,5),(2,3,7,6)]+([(3,0,4,7)] if b.f else [])+([(0,1,2,3),(4,5,6,7)] if a==3 else []),b.floor,b.road)
    if b.f:return
    n=(44 if plank else 35) if a==16 else 9
    last=None
    for i in range(n+1):
        z=-a+2*a*i/n+(rnd(-.11,.11) if 0<i<n else 0)
        shift=.11*sin(z*pi/a)+.037*sin(z*4*pi/a)
        row=[(0,1)]
        for s in signs:
            row.extend([(s*x+(shift if x<2 else 0),k) for x,k in
                ((.61,.94),(.82,.68),(.95,1.37),(1.08,1.23),(1.29,.82),(2.72+rnd(-.27,.27)*(0<i<n),.93),(3.47,.47),(4,.41))])
        row.sort()
        if last:
            repair=i in (int(n*.59),int(n*.59)+1)
            t=hexc('9a7954' if repair else b.road)*rnd(.84,1.12)
            for j in range(len(row)-1):
                q=[(x,y,u) for r,u,k in ((last,prev,j),(row,z,j),(row,z,j+1),(last,prev,j+1)) for x,_ in [r[k]]]
                c=np.array([last[j][1],row[j][1],row[j+1][1],last[j+1][1]])[:,None]*t
                idx=[[0,1,2],[0,2,3]]
                b.tri(np.array(q)[idx],None,None,'boards' if repair else b.floor,c[idx])

        last=row;prev=z
def rail(b):
    wood=b.id in ('lamp','steppe','north','glow')
    metal=b.id=='kiln'
    t=b.wood if wood or metal else b.base
    l=W if wood else b.wall
    for s in flip(b):
        if not b.f:
            b.colbox((3.76,.56,0),(.52,1.22,32))
            # account for the stone or timber fabric above the rail
            width,high,depth={'down':(2,3.83,2.14),'lamp':(1.13,3.22,2.26),'north':(1.16,5.39,4.12),'sand':(2.16,4.93,3.44),'glow':(1.62,3.05,2.07),'kiln':(2.45,5.71,5.28),'steppe':(1.21,3.58,2.13)}[b.id]
            for u in ([0] if b.id=='north' else b.centres):
                H=2.73 if b.id=='sand' and u>0 else high
                b.colbox((3.51+width/2,H*.5,u),(width,H,depth))
        def line(y,w,h,t,l,c=0):
            beam(b,(3.5+w/2+(.047 if y==.615 else 0),y,-16),(3.5+w/2+(.047 if y==.615 else 0),y,16),w,t,l,h,c,False)
        line(.14,.6,.28,t,l,.042)
        line(-.61,.77,.33,b.wood if wood else b.trim,l,.05)
        if wood:
            if not b.f:line(.57,.23,.18,b.warm,W,.025)
            else:line(.589,.247,.664,b.wood,W,.025)
        else:line(.615,.48,.72,t,l)
        if wood or metal or b.f:line(1.044,.45 if wood else .62,.252,b.warm if wood else (iron if metal else b.trim),M if metal else l,.045)
        if b.f:continue
        if not wood:
            for j in range(2):
                cut=[-16]+[i+(j-.5)*.68+rnd(-.15,.15) for i in range(-14,16,2)]+[16]
                for i,(z,u) in enumerate(zip(cut,cut[1:])):
                    patch=4<z<7 and s<0
                    box(b,3.806,.428+j*.35,(z+u)/2,.61,.34,u-z-.013,tone('805844' if patch else b.base,rnd(.78,1.21)),'bricks' if patch else l,.065)
            if not metal:
                for i in range(23):
                    slab(b,3.85,1.045,-16+(i+.5)*32/23,.7,.25,32/23-.008,tone(b.trim,rnd(.82,1.13)),S)
        for z in (-14,-11,-8,-5,-2,1,4,8,11,14):
            box(b,3.782,.56,z,.511,1.34,.44,b.wood if wood else (iron if metal else b.trim),W if wood else (M if metal else S),.05)
            if wood or metal:
                for y in (.31,1.03):
                    box(b,3.778,y,z,.55,.154,.49,iron if b.id!='steppe' else '947451',M if b.id!='steppe' else 'leather',.028)
                    peg(b,3.54,y,z)
            if b.id=='north':
                box(b,3.757,1.216,z,.49,.115,rnd(1.3,2.98),snow,'snow',.1,.92)
            if wood and z in (-14,-5,1,11):
                beam(b,(3.8,.24,z),(3.8,1,z+1.06),.169,b.wood)
        if wood:
            for z in (4.9,6.13):
                with b.at((3.72,.68,z),(rnd(-7,7),0,0)):
                    box(b,0,0,0,.37,1.12,1.19,tone(b.warm,rnd(1.1,1.34)),W,.042)
                    for yy in (-.37,.37):peg(b,-.175,yy,.32)
def weeds(b,x,y,z,n=6):
    for j in range(n):
        dz=rnd(-1,1)
        b.card((x-.41,y,z+rnd(-.19,.19)),(rnd(.10,.32),rnd(.16,.98),dz),(-dz,.06,.64),rnd(.26,.73),rnd(.46,.88),'fern',pick(['70733f','596137','8a8349']),bend=.53,seg=3)
def pier(b,z):
    # pointed upstream and downstream faces with stepped battered foot
    a=b.ext
    trestle=b.id in ('north','steppe','lamp')
    d=3.05 if b.single else 1.89
    top=-15 if trestle else -.39
    def course(y,Y,s,S_,t,l,cap=False):
        p=[(i*x,k*d*v) for i,k in ((1,1),(-1,1),(-1,-1),(1,-1)) for x,v in
           ([(a,.29),(a-1.39,1)] if i*k>0 else [(a-1.39,1),(a,.29)])]
        rings(b,*[[(x*f,h,z+u*f) for x,u in p] for h,f in ((y,s),(Y,S_))],l,t,cap)
    if not b.f:
        b.colbox((0,(top-34)/2,z),((a-1.15)*2,34+top,1.82*d))
        b.colbox((0,(top-34)/2,z),((a-.23)*2,34+top,.78*d))
    course(-34,-29,1,.96,'45413b','mossrock',True)
    course(-29,top,.946,.84,b.base,b.wall,True)
    course(-30,-28.4,1.012,.986,tone(b.trim,.61),'crag',True)
    course(top-1.32,top,.97,.97,b.trim,S,True)
    if not b.f:
        for y in [-27,-23,-19,-15,-11,-7,-4]:
            if y>top-1:continue
            f=.946-.106*(y+29)/(top+29)
            course(y,y+.41,f+.03,f+.03,tone(b.base,.82),S,True)
        for sg in flip(b):
            # pronounced broken courses at the prow
            for i in range(int((top+28)/1.78)):
                y=-28+1.78*i
                f=.946-.106*(y+29)/(top+29)
                w=rnd(1.32,1.77)
                box(b,a*f-.34,y+.6,z+rnd(-.065,.065),1.06,1.758,w,tone(b.base,rnd(.71,1.18)),S,.23,.95)
            for i in range(7):
                y=rnd(-33,-29.65)
                b.rock((a-.22,y,z+rnd(-.62,.62)),(rnd(.23,.53),rnd(.18,.71),rnd(.37,1.04)),'moss',pick(['444938','565641','4a493c']),sub=1)
            weeds(b,a-.21,-29.6,z)
            for k in signs:
                for j in range(3):
                    yy=rnd(-28,top-2)
                    u=rnd(.33,.91)*d
                    # rain washes from the joints in the string courses
                    # face drain stains along the flat flank instead
                    with b.at((0,0,z),(0,90*k,0)):
                        f=.946-.106*(yy+29)/(top+29)
                        side(b,[(u,yy),(u+.29,yy),(u+.09,yy-rnd(1.8,4.6))],-d*f-.046,-d*f+.15,tone(b.base,.51),b.wall)
    if trestle:
        if b.f and (b.single or b.id=='north'):
            for i in signs:
                beam(b,(3.26,-14,z+i*d*.65),(-3.62,-6,z+i*d*.65),.45,b.warm)
                beam(b,(i*3.36,-14,z-d*.65),(i*3.59,-6,z+d*.65),.45,b.warm)
        for sg in flip(b):
            for k in signs:
                u=z+k*d*.65
                beam(b,(3.23,-15.6,u),(3.71,-.39,u),.84,b.wood,W,c=.09)
                if not b.f:b.colbox((3.48,-7.75,u),(.88,14.6,.87))
                if not b.f:
                    beam(b,(3.27,-13.92,u),(-3.55,-6.22,u),.39,b.warm,W,c=.05)
                    beam(b,(3.53,-6.3,u),(3.81,-.57,z+k*7.69),.56,b.warm,W,c=.06)
            for y in (-14,-9,-5,-1.3):
                if b.f and y not in (-9,-1.3):continue
                box(b,3.54,y,z,1.28,.58,d*1.75+.4,b.warm,W)
                if not b.f:
                    for k in signs:
                        box(b,3.56,y,z+k*.64*d,1.36,.75,.42,iron,M)
                        peg(b,4.225,y,z+k*.64*d,.124)
            if not b.f:
                for j in range(3):
                    for k in signs:beam(b,(3.37+j*.12,-14+j*4.46,z+k*.65*d),(3.49+j*.12,-9.54+j*4.46,z-k*.65*d),.335,b.wood)
        for y in (-14,-5,-1.24):
            box(b,0,y,z,8.26,.7,d*1.66,b.wood,W)
    for sg in flip(b):
        for j in range(1 if b.f else 3):
            box(b,3.64+j*.134,-1.94+j*.52,z,2*(min(a,4.73+j*.41)-3.64-j*.134),.85,d*1.57+j*.32,b.warm if trestle else b.trim,W if trestle else S,.13)
def arch(b,z,sign):
    # z is the crown. Each half terminates inside the supporting pier.
    timber=b.id in ('north','lamp','steppe','glow')
    r=13.52 if b.single else 6.52
    rise={'sand':9.7,'kiln':14,'steppe':11,'glow':10,'lamp':6}.get(b.id,7.7)
    def path(i,h):
        a=i/N*pi*.5
        return (z+sign*(r+h)*sin(a),-2-rise+(rise+h)*cos(a)*(1-(.333*i/N if b.id in ('sand','glow') else 0)))
    N=(5 if b.single else 4) if b.f else (16 if b.single else 10)
    for i in range(N):
        q=[path(i,0),path(i+1,0),path(i+1,1.15),path(i,1.15)]
        if not timber:
            p=[path(i,.18),path(i+1,.18)]
            side(b,p+[(u,-.45) for u,y in reversed(p)],-3.69,3.69,b.base,b.wall)
        if b.f:
            side(b,q,-3.93,3.93,b.warm if timber else b.trim,W if timber else S)
            continue
        if not timber:side(b,q,-3.7,3.7,tone(b.base,rnd(.74,.99)),S)
        for sg in flip(b):
            l=W if timber else S
            t=b.warm if timber else b.trim
            # slightly recessed mortar and an independently cut face on each wedge
            if not timber:
                R=[path(i+.009,-.035),path(i+1-.009,-.035),path(i+1-.009,1.24),path(i+.009,1.24)]
                if not i:R[0],R[-1]=path(i,-.17),path(i,1.4)
                A=np.array(R);C=A.mean(0)
                x=4.15 if not i else rnd(3.91,4.07)
                ext=[(x,y,u) for u,y in C+(A-C)*.908]
                base=[(x-.069,y,u) for u,y in R]
                t=tone(t,rnd(.74,1.19))
                rings(b,[(3.57,y,u) for u,y in R],base,S,t,False)
                rings(b,base,ext,S,t,False)
                facets(b,ext+[(3.6,*C[::-1])],[(0,1,2,3)],S,t)
            else:
                side(b,q,2.93,3.97,tone(t,rnd(.81,1.11)),W)
                if i%3==1:
                    u,y=path(i,.6)
                    box(b,3.52,(y-.51)/2,u,.61,-.51-y,.48,b.wood,W,.06)
                    box(b,0,y,u,8.39,.49,.56,b.wood,W)
            if i%3==1:
                u,y=path(i,.65)
                box(b,4.012,y,u,.19,.24,.24,iron if timber else b.base,M if timber else S,.032)
    if timber and not b.f:
        for x in (-2.1,0,2.1):
            beam(b,(x,-.74,z),(x,-.74,z+sign*(16 if b.single else 8)),.57,b.wood,W,.66)
def foundation(b):
    deck(b)
    rail(b)
    for z in b.centres:pier(b,z)
    for i in signs:
        arch(b,0 if not b.single else -i*16,i)
        if not b.single:arch(b,-i*16,i)


def gable(b,x,y,z,depth,w,h,t,l,n=6,ice=False):
    # visible gable ends and separate overlapping lip tiles
    for k in flip(b,2):
        a=z*k
        beam(b,(x-depth/2,y+h,a),(x+depth/2,y+h,a),.19,b.wood,W,.23) if k>0 else None
        q=[(a,y+h),(a+w,y),(a+w,y-.19),(a,y+h-.23)]
        side(b,q,x-depth/2,x+depth/2,snow if ice and b.f else t,l)
        if b.f:continue
        for j in range(n):
            D=depth/n
            u=x-depth/2+D*j
            fall=rnd(.035,.127)
            side(b,[(a+w*.68,y+h*.32+.035),(a+w+fall,y-fall*h/w),(a+w+fall,y-fall*h/w-.138),(a+w*.68,y+h*.32-.078)],u,u+D-.011,tone(t,rnd(.74,1.21)),l)
        for xx in [x-depth/2,x+depth/2]:
            for j in range(1,5):
                u=(j-1)*.24;v=u+.27
                side(b,[(a+w*f,y+h*(1-f)+o) for f,o in [(u,.048),(v,.082),(v,-.13),(u,-.13)]],max(3.5,xx-.068) if x>0 else xx-.068,xx+.068,tone(t,rnd(.83,1.18)),l)
        if ice:
            side(b,[(u,v+.137) for u,v in q],x-depth/2+.062,x+depth/2-.062,snow,'snow')
def shrine(b,z,end=False):
    x=4.54
    w=2.03 if end else 1.76
    top=3.58 if end else 3.29
    base=1.34 if end else 1.17
    box(b,x,.52,z,1.93,base*2-.82,w+.57,b.base,b.wall,.19)
    slab(b,x,base,z,2.066,.31,w+.79,b.trim,S)
    box(b,x,(base+top)/2,z,1.33,top-base,w,'a39880','plaster',.06)
    gable(b,x,top+.06,z,2.04,1.55 if end else 1.4,1.21 if end else 1.12,'474850','slates')
    if b.f:
        side(b,[(z-1.19,top-.15),(z+1.19,top-.15),(z,top+1.056)],x-.76,x+.76,b.warm,W)
        if not end and z<0:box(b,5.102,3.819,z+.73,.567,1.7,.491,'6c5445','bricks')
    if not b.f:
        side(b,[(z-w/2,top-.1),(z+w/2,top-.1),(z,top+.89)],x-.76,x+.76,b.warm,W)
        for k in signs:
            box(b,x,top-.14,z+k*(w*.5+.056),1.97,.22,.21,b.wood,W,.037)
            for i in signs:
                box(b,x+i*.74,(top+base)*.5,z+k*(w/2-.057),.244,top-base,.25,b.wood,W,.031)
            beam(b,(x-.61,base+.17,z+k*w*.5),(x+.61,top-.11,z+k*w*.5),.17,b.wood)
        if not end and z<0:
            box(b,5.103,3.82,z+.73,.51,1.63,.47,'6c5445','bricks',.045)
            box(b,5.103,4.59,z+.73,.62,.17,.61,'393332',S,.04)
    for i in signs:
        # chamber with deep mullioned toll window and oak sill
        y=top-.775
        X=x+i*.69
        box(b,X,y,z,.119,1.24,1.15,black,W)
        box(b,X+i*.067,y,z,.029,1.012,.801,'ffb159',P,e=.8)
        if b.f:continue
        for k in signs:
            box(b,X+i*.107,y,z+k*.493,.23,1.2,.162,b.wood,W,.023)
            box(b,X+i*.137,y+k*.58,z,.312,.156,1.42,b.warm,W,.024)
            beam(b,(X,y+.54,z+k*1.034),(X,top+.63,z),.135,b.wood)
            peg(b,X+i*.24,y+.57,z+.51*k)
            beam(b,(X+i*.07,y-.589,z+k*.529),(X+i*.073,y-.976,z+k*.286),.133,b.wood)
            box(b,X+i*.116,y+.684,z+k*.682,.208,.328,.136,iron,M)
            peg(b,X+i*.209,y+.715,z+k*.682,.042)
        box(b,X+i*.087,y,z,.082,1.09,.089,iron,M)
        box(b,X+i*.09,y+.16,z,.09,.09,1.04,iron,M)
        if end:
            for k in signs:
                box(b,X+i*.137,y-.48,z+k*.61,.24,.181,.36,bronze,M)
def down(b):
    for i in flip(b):
        for z in b.centres:
            shrine(b,z)
            if not b.f:
                b.mark('warm',(3.31,3.4,z))
                weeds(b,5.31,-.57,z)
                # iron dogs binding a patched shutter, soot above the hearth
                for k in signs:
                    for j in range(3):
                        box(b,4.54,1.64+j*.387,z+k*.903,1.14,.375,.094,tone(b.warm,.76+j*.12),'boards')
                    box(b,4.54,1.84,z+k*.964,1.46,.12,.128,iron,M)
                    box(b,4.109,1.844,z+k*1.031,.127,.136,.082,bronze,M)
                for j in range(4):
                    box(b,3.654,1.591,z+(j-1.5)*.339,.173,.285,.329,tone(b.wood,.91+.16*j),W)
                for k in signs:
                    beam(b,(4.83,-3.86,z),(5.32,-.46,z+k*1.006),.32,b.wood,W,c=.04)
def north(b):
    # the snow saddle: a gate with an open keel, beast prows above the cross-ties
    z=0
    gable(b,0,5.36,z,9.31,2.52,1.56,'453a34','lightshingle',21,True)
    box(b,0,5.296,0,9.34,.417,.57,b.wood,W,.07)
    for s in flip(b):
        box(b,4.09,2.64,z,1.11,5.41,3.96,b.wood,W,.19)
        if not b.f:
            for k in signs:
                box(b,3.77,2.524+k*.698,0,.517,.178,1.472,b.warm,W,.052)
                box(b,3.659,1.36,k*.729,.262,.44,.267,iron,M,.026)
                peg(b,3.542,1.39,k*.724,.084)
                for j in range(3):
                    box(b,4.14,1.213+j*.082,k*(2.739+j*.211),1.039,.114,.761,snow,'snow',.045)
            box(b,4.664,2.481,0,.097,1.512,.704,'d78e40',P,e=.8)
            for k in signs:
                box(b,4.739,2.481,k*.22,.114,1.511,.092,b.wood,W)
                box(b,4.694,2.481+k*.786,0,.21,.149,1.503,b.warm,W)
        else:box(b,4.664,2.481,0,.097,1.512,.704,'d78e40',P,e=.8)
        box(b,3.566,2.52,z,.102,1.25,.71,'eda457',P,e=.8)
        for k in signs:
            box(b,4.126,2.48,k*1.99,.87,5.12,.73,b.warm,'bark',.169)
            if b.f:
                beam(b,(4.12,4.76,k*2.16),(4.12,6.718,k*4.26),.563,b.warm)
                beam(b,(4.12,6.516,k*3.63),(4.12,6.372,k*5.111),.512,b.warm)
                beam(b,(4.12,1.22,k*2.076),(4.12,5.18,k*3.607),.38,b.wood)
                box(b,4.07,1.202,k*8,.59,.148,10,snow,'snow')
            if b.f:continue
            for y in (.49,1.21,4.47,4.94):box(b,4.128,y,k*1.99,1.028,.23,.83,iron,M,.055)
            beam(b,(4.13,1.48,k*2.08),(4.13,5.24,k*3.49),.345,b.warm,W,c=.065)
            beam(b,(4.09,5.19,k*3.63),(4.09,5.19,0),.46,b.wood,W,c=.047)
            for j in range(4):
                box(b,3.7+j*.251,2.6,k*2.39,.205,3.39,.117,b.wood,'boards',.037)
            for xx in (3.615,4.546):
                box(b,xx,2.56,k*.574,.217,4.96,.287,b.warm,W,.042)
                beam(b,(xx+.014,3.7,k*.59),(xx+.014,4.94,k*1.81),.25,b.warm)
                box(b,xx,2.562+k*.69,0,.22,.17,1.45,iron,M)
                box(b,xx-.044 if xx<4 else xx,2.53,k*.162,.116,1.27,.067,b.wood,W)
            # upturned carved long-muzzled guardian at the ends of each purlin
            q=[(2.22,5.09),(3.71,5.07),(4.26,6.46),(3.78,6.74)]
            side(b,[(u*k,y) for u,y in q],3.823,4.42,b.warm)
            tube(b,[(4.12,5.8,k*3.74,.41),(4.12,6.36,k*4.04,.427),(4.12,6.48,k*4.57,.314),(4.12,6.36,k*5.11,.216)],b.warm,W,12)
            tube(b,[(4.12,6.45,k*4.14,.295),(4.12,6.87,k*3.74,.18),(4.12,7.18,k*3.21,.032)],b.wood,W)
            box(b,4.12,6.029,k*4.57,.36,.137,.83,b.wood,W,.051)
            for a in signs:box(b,4.12+a*.379,6.491,k*4.19,.098,.151,.163,bronze,M,.035)
        if not b.f:
            for k in signs:
                for j in range(4):
                    box(b,3.78,1.676+j*.474,k*2.163,.418,.443,.721,tone(b.warm,.65+.16*j),W,.043)
                box(b,3.685,3.688,k*1.655,.323,.253,1.419,b.wood,W,.04)
                for j in range(3):
                    box(b,3.621,3.65+j*.208,k*1.929,.192,.09,.572,iron,M)
                    peg(b,3.542,3.65+j*.208,k*1.929)
            side(b,[(-2.43,5.28),(2.43,5.28),(0,6.86)],3.71,4.44,b.wood,'boards')
            for k in signs:
                beam(b,(4.487,5.317,k*1.25),(4.487,6.37,0),.226,b.warm)
                beam(b,(4.12,1.52,k*2.23),(4.12,.04,k*5.1),.37,b.warm,W,c=.05)
def lamp(b):
    for s in flip(b):
        for z in b.centres:
            paper=s*z>0
            box(b,4.106,.747,z,1.056,1.582,2.44,b.wood,W,.096)
            if not b.f and not paper:box(b,4.223,2.159,z,.693,1.24,1.44,'4e3226',W)
            if b.f or not paper:box(b,3.808,2.105,z,.16,.92,.588,'f8b465',P,e=.8)
            for j in range(2):
                y=2.82+.696*j
                w=2.085-.692*j
                for k in signs:
                    side(b,[(z,y+.49),(z+k*w*.7,y+.058),(z+k*w*.7,y-.147),(z,y+.23)],3.53,4.72,'454447','rooftile')
                    side(b,[(z+k*w*.67,y+.067),(z+k*w,y+.16),(z+k*w,y-.052),(z+k*w*.67,y-.17)],3.51,4.74,'514f52','slates')
                    if b.f:continue
                    for i in range(7):
                        u=z+k*w*(i+.5)/7
                        v=y+(.515-.628*(i+.5)/7 if i<5 else .117)
                        box(b,4.124,v,u,1.188,.117,w/7-.013,tone('656260',rnd(.8,1.15)),'rooftile',.022)
                    box(b,4.12,y-.228,z+k*w*.529,1.09,.161,.578,b.warm,W,.035)
                box(b,4.11,y-.045,z,.956,.497,1.142,b.wood,W)
            if b.f:continue
            b.mark('warm',(3.15,2,z))
            for k in signs:
                box(b,4.084,1.62,z+k*.816,.544,2.31,.264,b.warm,W,.039)
                for j in range(3):
                    box(b,4.105,2.25+j*.154,z+k*(.918+j*.219),1.12,.148,.45+j*.129,b.warm if j!=1 else b.wood,W,.028)
                if not paper:box(b,3.83,2.09+k*.47,z,.29,.153,1.73,b.warm,W)
            for j in range(3):
                box(b,4.118,.395+j*.374,z,1.166,.343,2.551-j*.096,tone('64605a',.8+.13*j),'ashlar',.082)
            if paper:
                tube(b,[(3.93,1.566,z,.143),(3.93,1.809,z,.362),(3.93,2.288,z,.362),(3.93,2.53,z,.157)],'df8442',F,24)
                b.k['s'][-1]['u2']=b.k['s'][-1]['u2'].copy()
                b.k['s'][-1]['u2'][...,1]=1.06
                for y in (1.584,2.527):box(b,3.93,y,z,.464,.133,.491,iron,M,.056)
            else:
                for k in (-1,0,1):box(b,3.734,2.075,z+k*.271,.115,.876,.057,b.wood,W)
            weeds(b,4.25,-.48,z,4)
            for k in signs:
                box(b,4.086,1.554,z+k*.908,1.122,.138,.696,b.warm,W)
                box(b,4.055,1.788,z+k*.843,1.004,.256,.375,b.wood,W,.053)
                for m in (-1,1):
                    peg(b,3.551,1.779,z+k*.843+m*.109,.053)
                beam(b,(4.053,1.689,z+k*.927),(4.053,2.521,z+k*1.728),.246,b.warm,W,c=.032)
            if paper:
                for v in (1.825,2.268):
                    b.cyl((3.93,v-.024,z),(3.93,v+.024,z),.371,layer=W,tint=b.wood,n=24,cap=False)

def sand(b):
    z=-8
    for s in flip(b):
        for u in b.centres:
            big=u<0
            y=4.88 if big else 2.66
            box(b,4.65,y/2-.183,u,2.28,y+.4,3.71,b.base,b.wall,.145,.761)
            box(b,4.65,y-.344,u,2.019,.252,3.16,b.trim,'bricks',.086)
            if big and b.f:
                for k in signs:box(b,4.54,4.986,u+k*1.48,.332,1.783,.343,b.wood,W)
            for i in signs:
                x=4.65+i*1.033
                box(b,x,y-1.45,u,.09,1.677,1.68,'3c2b28',W)
                if b.f:continue
                for k in signs:
                    for j in range(-2,3):
                        z0=j*.277
                        beam(b,(x+i*.048,y-1.45+k*.819,u+z0),(x+i*.048,y-1.45,u+z0+k*.526),.083,'c89d69')
                    for j in (-1,0,1):
                        beam(b,(x+i*.065,y-1.45+k*.818,u+j*.356),(x+i*.065,y-1.45,u+j*.356-k*.461),.058,'ab784f')
                    box(b,x+i*.03,y-1.465,u+k*.812,.142,1.881,.132,b.wood,W)
                    box(b,x+i*.03,y-1.465+k*.832,u,.15,.122,1.91,b.warm,W)
                    box(b,x-.025*i,y-1.43,u+k*.976,.193,1.92,.334,b.trim,b.wall)
                box(b,x+i*.058,y-1.452,u,.095,.139,1.859,b.warm,W)
                box(b,x-i*.02,y-.52,u,.196,.215,2.276,b.warm,W)
                for j in (-1,0,1):
                    box(b,x+i*.06,y-.536,u+j*.234,.064,.175,.19,'414461','tile')
            if b.f:continue
            for k in signs:
                box(b,4.65,y-.016,u+k*1.22,1.848,.616,.56,b.base,'bricks',.083,.86)
                for j in (-1,0,1):
                    box(b,4.64+j*.6,y-.63,u+1.49*k,.225,.214,1.054,b.wood,W,.037)
                    box(b,4.64+j*.6,y-.625,u+2.015*k,.183,.174,.023,b.warm,W)
                box(b,4.611,y-1.76,u+k*1.608,1.26,.42,.202,'965839','bricks',.075)
            if big:
                for j in range(3):
                    for m in range(4):
                        box(b,3.627,1.113+.247*j,u+(m-1.5)*.607+j*.151,.113,.242,.59,tone('8a5237',rnd(.71,1.19)),'bricks',.021)
                for k in signs:
                    box(b,4.54,4.986,u+k*1.48,.332,1.783,.343,b.wood,W,.035)
        # sail stretching over the customs gate
        for k in signs:
            beam(b,(0,5.268,z+k*1.489),(4.73,5.654,z+k*1.489),.164,b.warm)
        for j in range(1 if b.f else 4):
            x=j*1.11 if not b.f else 0
            X=x+1.11 if not b.f else 4.44
            def hem(x):return [(x,5.162+.022*x*x+v,z+w) for v,w in ((0,-1.65),(.19,-1.72),(.19,1.72),(0,1.65))]
            rings(b,hem(x),hem(X),F,tone('c1996a',rnd(.82,1.05)))
        if not b.f:
            with b.at((2.111,5.437,z+.621),(0,-7,5)):
                box(b,0,0,0,1.091,.044,.746,'876448',F)
def glow(b):
    for s in flip(b):
        for z in b.centres:
            # split bole, luminous resin under the bark
            box(b,4.244,1.45,z,1.261,1.88,1.075,'8fc78a',P,.31,.75,1.03)
            for k in signs:
                tube(b,[(4.85,-2,z+k*.75,.849),(4.3,.231,z+k*.805,.764),(4.153,1.467,z+k*.971,.479),(4.46,2.705,z+k*.436,.676),(4.914,3.52,z-k*.22,.433),(5.68,4.239,z-k*.733,.082)],b.wood,'paleroot',10)
                if b.f:
                    tube(b,[(5.18,-12,z,.66),(4.89,-4.86,z+k*1.27,.513),(4.039,-.62,z+k*7.06,.218)],b.warm,'paleroot',cap=False)
                    continue
                tube(b,[(4.03,.28,z+k*.622,.33),(3.778,1.141,z+k*.339,.169),(3.779,2.198,z-k*.02,.099),(4.304,2.75,z-k*.39,.244)],b.warm,'bark',8)
                for j in range(2):
                    q=[(5.22,-16,z,.276),(5.16,-10,z+k*.19,.768),(4.91,-5,z+k*1.42,.551),(4.49,-2.69,z+k*3.87,.399),(4.043,-.7,z+k*7.24,.194)]
                    tube(b,[(x-j*.29,y+j*1.26,u+k*j*.478,r*(1-.29*j)) for x,y,u,r in q],b.wood if not j else b.warm,'paleroot',8)
                tube(b,[(4.207,.38,z,.48),(3.994,1.34,z+k*2.14,.205),(3.86,1.18,z+k*4.27,.119),(3.84,1.206,z+k*6.96,.062)],'51462e','bark')
            if b.f:continue
            for j in range(11):
                y=rnd(-1.2,3.35)
                x=5.033 if y>1.87 else 5.02
                r=rnd(.25,.657)
                u=z+rnd(-.54,.54)
                if j%3==1:
                    group=(j-1)//3
                    x=3.962
                    r=[.337,.229,.401,.237][group]
                    u=z+[.993,.758,.844,-.775][group]
                    y=[1.873,2.063,2.519,1.669][group]+.13*sin(z)
                b.loft([((x,y-.13,u),r*.39,r*.618),((x,y,u),r,r*1.36),((x,y+.059,u),r,r*1.35),((x,y+.172,u),r*.513,r*.81)],'crag','94603b',10,tints=['b49366','ead1a0','855132','603623'])
            tube(b,[(4.154,2.146,z-.986,.167),(3.987,2.529,z-.48,.196),(4.291,2.99,z+.537,.228),(4.74,3.782,z+.906,.079)],'66653a','lightmoss')
            tube(b,[(4.106,.366,z+.776,.284),(3.842,1.073,z+.702,.192),(3.825,1.609,z+.589,.061)],'5c582e','moss')
            for y,x in ((-6,5.094),(.05,5.21),(2.7,4.65)):
                weeds(b,x,y,z,9)
            for u in (-5,-2,3):
                weeds(b,4.32,.156,z+u,5)
                for j in range(3):
                    b.card((4.081,-.53,z+u+j*.39),(.22,-1,.13),(0,0,1),.84,rnd(1.41,3.21),'vine','687338',bend=.1,seg=2)
def kiln(b):
    for s in flip(b):
        box(b,4.92,2.383,0,2.018,6.233,5.38,b.base,'basalt',.241,.851)
        box(b,4.81,5.43,0,2.552,.57,5.419,iron,M,.114)
        for k in signs:
            if b.f:
                beam(b,(4.132,.073,k*12.864),(4.132,4.712,k*2.18),.469,b.warm,M)
                for j in range(3):box(b,4.132,1.414+j*.55,k*(9.34-j*2.32),.39,1.37+j*.89,.44,iron,M)
            box(b,4.906,6.368,k*1.27,1.698,1.934,1.791,'573934','bricks',.23,.721)
            box(b,4.906,7.191,k*1.27,1.537,.46,1.654,black,M,.185)
            if not b.f:
                for j in range(3):
                    box(b,4.803,1.371+j*1.486,k*(2.683-j*.089),2.16,.333,.31,b.warm,M,.054)
                    for xx in (3.994,4.74,5.45):
                        box(b,xx,1.375+j*1.486,k*(2.843-j*.089),.159,.164,.093,'a58769',M)
                beam(b,(4.866,.345,k*2.685),(5.043,3.904,k*2.356),.759,iron,M,c=.134)
                beam(b,(4.132,.073,k*12.864),(4.132,4.712,k*2.18),.469,b.warm,M,c=.077)
                for j in range(4):
                    box(b,4.132,1.414+j*.493,k*(9.34-j*2.05),.39,1.37+j*.82,.44,iron,M,.052)
                # forged oblong links hung between the flue and the girder
                for j in range(17):
                    u=j/16
                    with b.at((4.152,5.36-4.213*u-1.07*sin(u*pi),k*(2.47+u*10.46)),(k*degrees(atan2(4.213+pi*1.07*cos(u*pi),10.46)),0,90*(j%2))):
                        for m in signs:
                            box(b,0,m*.171,0,.141,.132,.787,iron,M)
                            box(b,0,0,m*.388,.148,.341,.149,iron,M)
        for i in signs:
            x=4.872+i*(1.032 if i<0 else 1.113)
            box(b,x,2.745,0,.197,3.68,3.47,black,M,.03)
            for j in range(-2,3):
                box(b,x+i*.113,2.589,j*.555,.058,2.71-abs(j)*.41,.221,'bb3216',P,e=1.55)
                if not b.f:
                    box(b,x+i*.16,2.749,j*.555+.263,.279,3.17,.201,'42414a',M,.043)
                    for k in signs:peg(b,x+i*.271,2.759+k*1.45,j*.555+.264,.085)
            if not b.f:
                for k in signs:
                    box(b,x+i*.144,2.67+k*1.799,0,.326,.33,4.201,b.warm,M,.059)
                    box(b,x+i*.141,2.689,k*1.897,.313,3.75,.412,iron,M,.072)
        if not b.f:
            for k in signs:
                for j in range(5):
                    box(b,4.931,6.168+j*.223,k*1.986,1.512-j*.074,.212,.211,tone('773f30',.71+.092*j),'bricks')
                    box(b,4.132,6.118+j*.235,k*1.29,.186,.214,1.49-j*.061,tone('653f36',.69+.11*j),'clinker')
                for j in range(3):
                    box(b,4.914,7.411,k*(.858+j*.411),1.329,.053,.184,iron,M)
                    box(b,4.93,5.19,k*(.598+j*.816),2.581,.311,.184,'555461',M)
                    peg(b,3.63,5.201,k*(.598+j*.816),.085)
            for y in (-6,-12,-17,-22):
                box(b,5.508,y,0,.694,.694,3.591,iron,M,.102)
                for j in (-1,0,1):
                    box(b,5.39+(-6-y)*.024,y-1.1,j*.694,.214,1.661,.314,'922511',P,e=1.3)
def steppe(b):
    for s in flip(b):
        x=4.182
        if b.f:
            side(b,[(-1.726,1.644),(0,4.91),(1.726,1.644)],x-.548,x+.55,'9e825e',F)
            box(b,x-.596,2.316,0,.075,1.013,.62,'eba358',P,e=.8)
        else:
            for k in signs:
                for j in range(3):
                    z=k*(3.61+3.17*j)
                    box(b,3.926,.651,z,.661,1.514,.48,b.warm,W,.062)
                    for y in (.35,1.09):
                        for m in range(3):box(b,3.923,y+.088*m,z,.749,.076,.58,'af8c5c','leather')
                    beam(b,(3.84,1.293,z),(3.84,.23,z+k*1.242),.181,b.wood,W,c=.044)
                for j in range(6):
                    h=9.62-.194*j
                    box(b,x,h,k*.355,.711,.142,.363,b.warm,'leather',.066)
            for j in range(4):
                tube(b,[(4.281,.438,j*.476-1,.051),(4.916,1.021,j*.476-.987,.051),(4.43,1.941,j*.476-.68,.041)],'b89662','leather')
        tube(b,[(x,-1,0,.546),(x,5.4,0,.426),(x,10.214,0,.231)],b.wood,'bark',24)
        box(b,x,1.02,0,1.241,2.14,3.64,b.warm,'leather',.12,.95)
        for k in signs:
            beam(b,(x,.19,k*3.144),(x,6.235,0),.376,b.warm,W,c=.065)
            N=4 if b.f else 12
            def cable(u):return (x-.364*u**4,1.066+7.321*(1-u)**1.85,k*(.054+u*14.06),.093)
            tube(b,[cable(j/N) for j in range(N+1)],'503b2c','leather')
            if b.f:continue
            box(b,3.811,1.022,k*14.06,.537,.45,.466,b.warm,W,.067)
            for j in range(3):
                box(b,3.814,1.019+j*.091,k*14.06,.594,.072,.493,'a2845e','leather')
            for j in range(1,10):
                X,y,u,_=cable(j/11)
                beam(b,(3.88,1.04,u),(X,y,u),.074,b.wood,'leather')
                if j<6:
                    v=rnd(.47,1.317)
                    colour=pick(['976049','a28a61','67402f'])
                    side(b,[(u-.126,y+.042),(u+.086,y+.042),(u+.266,y-v),(u+.079,y-v*.82)],X-.059,X+.059,colour,F)
                    side(b,[(u+.075,y-v*.819),(u+.252,y-v*.922),(u+.304,y-v*1.182)],X-.051,X+.051,colour,F)
            for j in range(3):
                u=k*(1.56+j*.455)
                h=cable((abs(u)-.054)/14.06)[1]
                beam(b,(4.148,h,u),(4.148,1.029,u),.089,black,'leather')
                b.rock((4.148,1.38,u),(.25,.35,.21),'crag','aca08b',sub=1)
            for j in range(3):
                beam(b,(3.62,1.621,k*(1.56-j*.172)),(3.62,4.52-j*.341,0),.13,b.wood)
        beam(b,(x,9.622,-1.463),(x,9.622,1.463),.257,b.warm)
        for j in range(-2,3):
            z=.526*j
            if b.f and j%2:continue
            tube(b,[(x,9.642,z,.092),(x,9.12,z,.259),(x+.087,8.381,z+.091,.203),(x+.21,7.689+abs(j)*.23,z+.36,.067)],'352a23' if j else 'baa483','fur')
        for j in range(3):
            y=10.587-j*.401
            q=[(0,y),(.91,y+.32),(2.89,y+.36),(2.264,y-.063),(.93,y-.146),(0,y-.426)]
            for i in range(2):
                if i==0:side(b,[q[n] for n in (0,1,4,5)],4.13,4.25,'85452f',F)
                else:side(b,[q[n] for n in (1,2,3,4)],4.13,4.25,'85452f',F)
        if not b.f:
            for y in (2.62,5.76,7.94,9.32):
                for j in range(4):
                    box(b,x,y+j*.105,0,1.09,.093,1.02,'ab8554','leather',.22)
            for i in signs:
                if i==1:side(b,[(-1.726,1.644),(0,4.91),(1.726,1.644)],x-.548,x+.55,'9e825e',F)
                box(b,x+i*.528,2.383,0,.153,1.411,1.046,b.wood,W,.067)
                for k in signs:
                    box(b,x+i*.563,2.348+k*.612,0,.201,.148,1.277,b.warm,W)
                    box(b,x+i*.584,2.34,k*.611,.166,1.31,.237,'6b4c31','leather')
                    for j in range(4):box(b,x+i*.647,1.957+j*.229,k*.611,.058,.082,.174,'ad9167',F)
                box(b,x+i*.626,2.335,0,.084,.974,.09,b.wood,W)
                box(b,x+i*.59,2.316,0,.075,1.013,.62,'eba358',P,e=.8)
                for j in signs:
                    box(b,x+i*.615,2.321,j*.373,.101,1.143,.132,b.warm,W)
                    beam(b,(x+i*.561,1.517,j*1.863),(x+i*.561,5.014,0),.174,b.warm)
def end(b):
    deck(b)
    for s in flip(b):
        shrine(b,0,True)
        if b.f:
            box(b,4.54,1.895,0,1.88,.154,2.232,b.warm,W)
            for k in signs:
                box(b,4.54,2.382,k*1.052,1.522,2.52,.298,b.wood,W)
                for i in signs:
                    box(b,4.54+i*.796,2.535,k*.853,.256,2.439,.246,b.wood,W)
                    box(b,4.54+i*.766,2.749+k*.616,0,.273,.225,1.51,b.warm,W)
                    box(b,4.54+i*.807,2.768,k*.456,.18,1.27,.124,b.wood,W)
        if not b.f:
            box(b,4.54,.022,0,2.037,1.021,2.582,b.base,b.wall,.115)
            b.colbox((4.541,2.216,0),(2.08,5.42,2.27))
            b.colbox((3.83,.463,0),(.658,.96,6))
        for k in signs:
            box(b,3.882,.336,k*2.099,.751,1.352,1.801,b.base,b.wall,.113)
            slab(b,3.911,1.026,k*2.114,.821,.266,1.772,b.trim,S)
            if b.f:continue
            for j in range(3):
                for i in range(2):
                    box(b,4.596,(-.142 if j==0 else .001+j*.339),k*(1.653+i*.859),1.596-.28*j,.636 if j==0 else .337,.842,tone(b.base,rnd(.7,1.21)),S,.072)
            for j in range(4):
                box(b,4.531,1.704+j*.513,k*1.026,1.157,.483,.234,tone(b.warm,rnd(.69,1.13)),W,.053)
            for i in signs:
                beam(b,(4.54,3.172,k*1.16),(4.54+i*.691,2.482,k*1.16),.147,iron,M)
                box(b,4.54+i*.613,2.489,k*1.183,.183,.197,.121,bronze,M)
                box(b,4.54+i*.752,2.313,k*1.074,.239,2.473,.272,b.wood,W,.032)
            weeds(b,5.16,.04,k*1.531)
            # old iron fixing, with a bronze ring on the gate post
            box(b,4.54,2.375,k*1.211,.347,.663,.139,iron,M,.038)
            box(b,4.54,2.542,k*1.296,.24,.24,.223,bronze,M,.041)
            with b.at((4.54,2.221,k*1.352),(90,0,0)):
                tube(b,[(.286*cos(i*pi/12),0,.286*sin(i*pi/12),.066) for i in range(1,24)],bronze,M,5,False)
def count(st):return sum(len(d['p']) for parts in st.values() for d in parts)
def out(b,name):
    for st in (b.k,b.detv,b.farv):
        if not st:continue
        p=np.concatenate([d['p'] for ds in st.values() for d in ds]).reshape(-1,3)
        bad=p[(p[:,1]>(.051 if b.id=='end' else .0001))&(p[:,1]<5)&(abs(p[:,0])<3.49999)]
        assert not len(bad), (name,bad[:3])
        assert np.isfinite(p).all() and np.max(abs(p[:,2]))<= (3.000001 if b.id=='end' else 16.000001)
        if st!=b.detv and b.id!='end':
            section=lambda z:set(map(tuple,p[np.isclose(p[:,2],z),:2].round(5)))
            assert section(16)==section(-16)
            assert np.isclose(p[:,1].min(),-34.)
            # Preserve continuous UVs on repeats, including the underside.
            for d in st['s']:
                scale=SC.get(kit.LAYERS[int(d['u2'][0,0,0])],2.)
                z=d['p'][:,:,2]
                for a in (0,1):
                    aligned=np.isclose(d['uv'][:,:,a]*scale,z).all(axis=1)
                    if aligned.any():
                        d['uv']=d['uv'].copy()
                        d['uv'][aligned,:,a]*=round(32/scale)*scale/32
        print(count(st),p.min(0).round(3),p.max(0).round(3))
    print(name,count(b.k)+count(b.detv),count(b.farv),b.anchor,flush=True)
    assert (14000 if b.id!='end' else 0)<=count(b.k)+count(b.detv)<=(6000 if b.id=='end' else 18000)
    assert 700<=count(b.farv)<=1400
    if 'check' in args:return
    b.even();b.save(name,3.6,16,ground=False)
def build(name):
    b=B(183)
    b.id=name
    b.wall,b.base,b.trim,b.wood,b.warm,b.road,b.floor,b.ext=styles[name]
    b.single=name in ('steppe','kiln')
    b.centres=[0] if b.single else [-8,8]
    def model():
        rng=random.Random(452)
        global rnd,pick
        rnd,pick=rng.uniform,rng.choice
        if name!='end':foundation(b)
        print(name,'structure',count(b.farv if b.f else b.k),flush=True)
        globals()[name](b)
    b.f=False
    model()
    with b.far():
        b.f=True
        model()
    out(b,'br_'+name)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for name in styles:
        if not set(styles).intersection(args) or name in args:build(name)









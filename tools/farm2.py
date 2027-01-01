"""Rime country. Run in background Blender. Optional arguments after -- are
short names, e.g. mill mill_sails. --review=1 also renders inspection sheets.
"""
import os, sys
from math import sin,cos,pi,atan2,hypot,degrees,radians,sqrt
HOME=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HOME)
from kit import B,np,norm,hexc,GAME,L
from contextlib import contextmanager
W,S,M,H,F,T='boards','lightrock','brushed','lightthatch','fabric','lightshingle'
oak,tar,end,silver='71503b','392d2a','956e4e','897d6a'
iron,edge,brass='373638','706960','b4834d'
straw,rope,rag='bd914f','ac895e','b5a182'
stone='8c8271'
stones=['897f74','a39781','726f67','817566','948b76','736962']
slates=['494445','584943','514847','675346','433c39']
sides=(-1,1)
jobs={}
def job(fn):
    jobs[fn.__name__]=fn
    return fn

def pick(b,colors):
    return colors[b.r.integers(len(colors))]
def shade(b,c,s=.22):
    return hexc(c)*b.r.uniform(1-s,1+s)
def mirror(b):
    for i in sides:
        with b.at(k=(i,1,1)):
            yield i
def box(b,p,size,c=oak,l=W,v=0,e=0):
    # Negative bevel reserves a low-cost square cut for buried and secondary parts
    n=len(b.solids)
    b.box(p,size,l,c,max(v,0),emit=e)
    if v<0 and len(b.solids)>n: b.solids.pop()
def flat(b,p,size,c=oak,l=W,e=0):
    box(b,p,size,c,l,-1,e)
def beam(b,p,q,w,d=None,c=oak,l=W,v=0):
    x,y,z=np.subtract(q,p)
    with b.at(np.add(p,q)*.5,(-degrees(atan2(y,hypot(x,z))),degrees(atan2(x,z)),0)):
        box(b,(0,0,0),(w,d or w,np.linalg.norm([x,y,z])),c,l,v)
def line(b,p,q,r,c=rope,l='leather',n=6,r2=None):
    b.cyl(p,q,r,r2,l,c,n,smooth=False)
def poly(b,V,faces,c,l):
    n=len(b.solids)
    b.poly(V,faces,l,c)
    if len(b.solids)>n:b.solids.pop()
def shell(b,A,D,c,l):
    n=len(A)
    poly(b,A+D,[tuple(range(n)),tuple(range(n,2*n))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)],c,l)
def slab(b,Q,z,d,c,l=W):
    shell(b,[(x,y,z-d/2) for x,y in Q],[(x,y,z+d/2) for x,y in Q],c,l)
def peg(b,x,y,z,r=.047,c=edge):
    with b.detail(): line(b,(x,y,z-.04),(x,y,z+.025),r,c,M,6,r*.8)
def rock(b,x,y,z,w,h,d,c=stone,rough=.14,bed=False):
    # fractured split block with hand-trimmed arrises
    u=b.r.uniform
    a=w/2;t=h/2
    def chip():return u(.08,.38)*min(w,h)
    Q=[(-a+chip(),-t),(a-chip(),-t),(a,-t+chip()),(a,t-chip()),(a-chip(),t),(-a+chip(),t),(-a,t-chip()),(-a,-t+chip())]
    ring=[(x+X+u(-1,1)*h*rough*.37,y+Y+u(-1,1)*h*rough*.39) for X,Y in Q]
    A=[(X,Y,z-d*.5+u(0,.05)*d) for X,Y in ring]
    C=[(X,Y,z+d*.31+u(-.05,.08)*d) for X,Y in ring]
    D=[(x+(X-x)*.91,y+(Y-y)*.83,z+d*.5+u(-.06,.04)*d) for X,Y in ring]
    if bed:
        # Inner bed against a closed core. Step the eight corners down to four.
        E=[A[i] for i in (0,2,4,6)]
        poly(b,E+C+D,[(0,1,2,3),tuple(range(12,20))]+[(i,4+2*i,5+2*i,(i+1)%4) for i in range(4)]+[(5+2*i,(6+2*i-4)%8+4,(i+1)%4) for i in range(4)]+[(4+i,4+(i+1)%8,12+(i+1)%8,12+i) for i in range(8)],c,S)
        return
    poly(b,A+C+D,[tuple(range(8)),tuple(range(16,24))]+[(i+k,(i+1)%8+k,(i+1)%8+8+k,i+8+k) for i in range(8) for k in (0,8)],c,S)
def lamp(b,p,far=False):
    with b.at(p):
        flat(b,(0,0,0),(.243,.35,.24),'ffaf4c','paint',1.38)
        if far:return
        b.mark('warm',(0,0,0))
        box(b,(0,-.207,0),(.32,.09,.32),iron,M)
        b.box((0,.246,0),(.43,.16,.43),M,iron,taper=.35)
        for s in sides:
            for t in sides:flat(b,(s*.121,0,t*.12),(.032,.38,.032),iron,M)
        flat(b,(0,.45,0),(.06,.29,.06),iron,M)
        box(b,(0,.57,-.31),(.13,.125,.9),oak)
def pane(b,w,h,far=False):
    # deep timber reveal around upright glass
    flat(b,(0,0,.021),(w,h,.035),'ffb361','paint',.80)
    if far:return
    for i in sides:
        flat(b,(i*(w/2+.067),0,.08),(.14,h+.1,.27),tar)
        box(b,(0,i*(h/2+.08),.09),(w+.52,.17,.41),stone,S,.035)
    flat(b,(0,0,.091),(.066,h,.08),iron,M)
    flat(b,(0,.08,.092),(w,.067,.08),iron,M)

def out(b,name):
    b.crisp()
    def count(k):return sum(len(d['p']) for v in k.values() for d in v)
    n=count(b.k)+count(b.detv)
    V=np.concatenate([d['p'] for k in (b.k,b.detv) for d in k.get('s',[])]).reshape(-1,3)
    print('CHECK',name,n,count(b.farv),'col',len(b.col),V.min(0).round(3),V.max(0).round(3),flush=True)
    limit=dict(mill=18000,mill_sails=5000,barn=18000,silo=10000,wall=2500,fence=2500).get(name,5000)
    assert n<=limit and 40<=count(b.farv)<=900, name
    assert b.col or name=='mill_sails'
    b.even();b.save('fa_'+name,dict(mill=1.24,mill_sails=.46,barn=2,silo=.92).get(name,.45),16,ground=name!='mill_sails')

def millroof(b,far):
    # A flared weather skirt below a steep, slightly crooked cap.
    b.lathe([(2.77,10.29),(3.1,10.5),(2.01,10.93),(1.39,11.71),(.43,12.67),(.12,13.22)],T,'493e38',10 if far else 32)
    if not far:
        for j,(n,r,y,R,Y) in enumerate([(29,3.16,10.44,2,11.04),(23,2.32,10.93,1.35,11.89),(18,1.61,11.68,.37,12.76)]):
            for i in range(n):
                with b.at(r=(0,(i+j*.42)*360/n,0)):
                    a=r*np.tan(pi/n);d=R*np.tan(pi/n)
                    q=b.r.uniform(-.084,.05)
                    Q=[(-a,y+q,r),(a,y+q+.034,r),(d,Y,R),(-d,Y,R)]
                    shell(b,Q,[(x,h-.115,z-.06) for x,h,z in Q],pick(b,slates),T)
        b.lathe([(.48,12.6),(.46,12.73),(.21,12.94),(.07,13.4)],M,'695445',24)
        for i in range(14):
            with b.at(r=(0,360*i/14,0)):
                beam(b,(0,9.72,2.26),(0,10.43,2.95),.16,.19,tar,v=-1)
    
@job
def mill(b):
    def R(y):return 3.26-.148*y
    b.lathe([(3.32,-1.15),(3.26,0),(R(8.18),8.18)],'rubble','595248',32,smooth=False)
    # collar and the millhead
    b.lathe([(2.23,7.83),(2.59,8.24),(2.59,8.53),(2.39,8.56),(2.39,10.47)],W,tar,16,smooth=False)
    for y,h in [(.69,3.58),(3.72,2.5),(6.54,3.14),(9.26,2.4)]:
        for a in (0,45):
            with b.at((0,y,0),(0,a,0)):
                d=(R(y)+.082)*1.938 if y<8 else 4.71;b.colbox((0,0,0),(d,h,d*.45));b.colbox((0,0,0),(d*.45,h,d))
    b.colbox((0,1.341,3.213),(2.151,2.96,.608))
    b.colbox((0,11,0),(3.6,1.47,3.6))
    # coursed fieldstone, interlock corners behind the mortar
    U=b.r.uniform
    heights=[-.21,.5,1.03,1.56,2.12,2.81,3.32,3.81,4.52,5.14,5.79,6.43,6.98,7.49,8.08]
    for j,(y,Y) in enumerate(zip(heights,heights[1:])):
        mid=(y+Y)*.5
        n=int(4.46*R(mid))+1
        A=(np.arange(n)+b.r.uniform(-.14,.14,n)+j*.48)*360/n
        for a,d in zip(A,np.diff(np.r_[A,A[0]+360])):
            ang=a+d*.5
            if abs((ang+180)%360-180)<13 and mid<2.64:continue
            c=pick(b,stones if j>1 else ['665f51','5e604a','766d59','5e5649'])
            with b.at((0,mid,0),(0,ang,0)):
                with b.at((0,U(-.02,.02),R(mid)-.098),(-8.4,0,U(-2,2))):
                    rock(b,0,0,0,2*R(mid)*np.tan(radians(d/2))+.025,Y-y+.025,U(.43,.63),c,bed=True)
    # standing piers
    for a in (41,-41,133,-133):
        with b.at(r=(0,a,0)):
            for j in range(5):
                box(b,(0,.37+j*.81,3.18-j*.19),(.94-j*.05,.84,.94-j*.055),pick(b,stones),S,.056)
            box(b,(0,4.07,2.42),(.85,.23,.88),stone,S,.04)
    for a,y in [(0,5.84),(88,5.12),(-88,5.12),(180,5.84),(86,1.87),(-86,1.87),(180,1.87)]:
        with b.at(r=(0,a,0)):
            with b.at((0,y,R(y)+.24)):
                flat(b,(0,0,-.24),(1.07,1.65,.47),tar)
                pane(b,.61,1.14)
                for i in mirror(b):
                    beam(b,(0,.99,.12),(.69,.7,.12),.145,.19,tar,v=-1)
    # heavy, slightly pointed portal and split oak leaves
    flat(b,(0,1.1,3.155),(1.89,2.49,.26),tar)
    for i in range(8):
        x=(i-3.5)*.214
        h=1.72+sqrt(.88**2-x*x)
        box(b,(x,h/2,3.335),(.21,h,.16),shade(b,oak,.35))
    for i in mirror(b):
        for j in range(4):
            rock(b,1.048,.21+j*.44,3.244,.43,.46,.73,pick(b,stones))
        for j in range(5):
            a=j*pi/10;d=a+pi/10-.014
            slab(b,[(r*sin(q),1.75+r*cos(q)) for q,r in [(a,.86),(a,1.31),(d,1.31),(d,.86)]],3.23,.72,pick(b,stones),S)
        for y in (.44,1.55):
            flat(b,(.579,y,3.438),(.78,.124,.065),iron,M)
            for x in (.28,.74):peg(b,x,y,3.481,.033)
        lamp(b,(1.55,1.99,3.72))
        beam(b,(1.55,2.12,2.7),(1.55,2.57,3.51),.114,.12,tar,v=-1)
    box(b,(0,.035,3.57),(2.58,.19,.91),stone,S,.055)
    box(b,(.18,1,3.464),(.22,.32,.09),iron,M)
    peg(b,.18,1,3.546,.093,brass)
    # small voussoir key and bronze ring pull
    slab(b,[(-.105,2.533),(.105,2.533),(.162,3.145),(-.162,3.145)],3.268,.797,'ab9577',S)
    for j in range(12):
        def ring(i):return (.18+.108*sin(i*pi/6),.91+.115*cos(i*pi/6),3.57)
        line(b,ring(j),ring(j+1),.022,brass,M,5)
    for a in (24,34,-17,-26,-58,87,144,-160):
        with b.at(r=(0,a,0)):
            for x,r in [(.02,.211),(.28,.149)]:
                b.rock((x,.084,3.412),(r,r*.857,r*.84),'lightmoss','656040',sub=1)
    for i in range(16):
        with b.at(r=(0,i*22.5,0)):
            flat(b,(0,9.46,2.35),(.991,1.88,.13),shade(b,"845e43",.32))
            flat(b,(-.46,9.42,2.43),(.17,2,.2),tar)
            beam(b,(-.45,8.58,2.44),(.46,9.72,2.44),.14,.14,end,v=-1)
            flat(b,(0,8.44,2.535),(1.04,.24,.16),oak)
            flat(b,(0,10.26,2.53),(1.04,.26,.18),tar)
    millroof(b,False)
    b.cyl((0,9.44,2.21),(0,9.44,4.14),.36,layer=W,tint=tar,n=24)
    for z in (2.63,3.59):
        b.cyl((0,9.44,z-.13),(0,9.44,z+.1),.49 if z<3 else .413,layer=M,tint=iron,n=24)
    b.mark('hub',(0,9.44,4.08))
    with b.far():
        b.lathe([(3.39,-1.14),(3.39,0),(2.17,8.05)],S,stone,12)
        b.lathe([(2.3,7.85),(2.69,8.35),(2.54,8.6),(2.54,10.36)],W,oak,12,smooth=False,cap=False)
        millroof(b,True)
        slab(b,[(-.91,0),(.91,0),(.91,1.94),(.48,2.52),(0,2.69),(-.48,2.52),(-.91,1.94)],3.31,.38,tar)
        flat(b,(0,9.44,3.15),(.73,.73,2),iron,M)
        for a in (41,-41,133,-133):
            with b.at(r=(0,a,0)):beam(b,(0,0,3.26),(0,4.07,2.4),.85,.93,'706958')
        for i in sides:lamp(b,(i*1.55,1.99,3.72),True)
        for a in (0,90,180,270):
            with b.at(r=(0,a,0)):
                for y in ([5.65] if not a else [1.87,5.65]):
                    with b.at((0,y,R(y)+.29)):
                        flat(b,(0,0,-.22),(1,1.58,.43),tar)
                        pane(b,.61,1.14,True)

@job
def mill_sails(b):
    for far in (False,True):
        with (b.far() if far else b.at()):
            for j in range(4):
                with b.at(r=(0,0,j*90)):
                    slab(b,[(-.19,0),(.19,0),(.044,6.32),(-.112,6.32)],0,.24,oak)
                    for x in ([1.25] if far else [.42,.836,1.25]):
                        beam(b,(x*.8,1.42,-.07),(x,6.25,-.035),.075,.062,tar,v=-1)
                    for k in ((0,2,4,6,12) if j==1 else (0,12)) if far else range(13):
                        y=1.48+k*.395
                        flat(b,(.48+k*.012,y,.008),(1.35+k*.022,.068,.078),end)
                    if not far:
                        for y in (.68,.96,1.47,3.05,5.83):
                            flat(b,(0 if y<3 else -.034,y,0),(.41-y*.033,.111,.296),iron,M)
                            peg(b,0,y,.15,.036,brass)
                        for y in (2.25,4.22,5.38):
                            line(b,(-.15,y,.134),(.17,y+.127,.134),.026)
                    # cloth balloons between ties, several panels have been resewn
                    for k in ((3,) if j==1 else (0,)) if far else range(6):
                        if j==1 and k<3:continue
                        y=1.48+k*.79
                        h=.79*((3 if j==1 else 6) if far else 1)
                        c='c7b490' if far else shade(b,'cbb796',.12)
                        if not far and (j,k) in [(3,4),(0,1),(2,3)]:c='94785a'
                        def pt(u,v,off=0):
                            t=(y+h*v-1.48)/4.74
                            return (.105+u*(.91+.225*t),y+h*v,.084+.145*sin(pi*u)+.025*sin(pi*v)+off)
                        if far:
                            shell(b,[pt(0,0),pt(1,0),pt(1,1),pt(0,1)],[pt(0,0,-.055),pt(1,0,-.055),pt(1,1,-.055),pt(0,1,-.055)],c,F)
                        else:
                            V=[pt(i*.25,v,t) for t in (0,-.033) for v in (0,1) for i in range(5)]
                            b.poly(V,[(i,i+1,i+6,i+5) for i in range(4)]+[(i+5,i+6,i+1,i) for i in range(10,14)]+[(i,i+10,i+11,i+1) for i in range(4)]+[(i,i+1,i+11,i+10) for i in range(5,9)]+[(0,5,15,10),(4,14,19,9)],F,c,orient=False)
                            if (j+k)%4==1:
                                for a in (1,2):
                                    Q=[pt(a/4,.12,.015),pt((a+1)/4,.15,.015),pt((a+1)/4,.68,.015),pt(a/4,.59,.015)]
                                    shell(b,Q,[(x,Y,z-.028) for x,Y,z in Q],'8a6046',F)
                            with b.detail():flat(b,(1.034+.037*k,y+h/2,.085),(.046,h,.057),rope,F)
            with b.at(r=(90,0,0)):
                b.lathe([(.49,-.21),(.57,.18),(.44,.32),(.3,.42)],M,iron,10 if far else 24)
                if not far:
                    b.lathe([(.34,.35),(.32,.46),(.24,.54)],M,'98724a',24)
                    for k in range(8):
                        with b.at(r=(0,k*45,0)):
                            flat(b,(0,.313,.413),(.088,.092,.086),edge,M)

def bundle(b,x,y,z,w,h,d,cheap=False):
    with b.at((x,y,z),(0,b.r.uniform(-4,4),b.r.uniform(-2,2))):
        b.loft([((0,t*h,0),w*a,d*a) for t,a in [(0,.42),(.13,.5),(.78,.51),(1,.43)]],H,shade(b,straw),8 if cheap else 12,False,sq=.37)
        for s in sides:
            with b.at((s*w*.25,0,0)):
                flat(b,(0,h/2,0),(.054,h+.037,d*.9),'65432a','leather')
                for t in sides:flat(b,(0,h*.46,t*d*.494),(.051,h*.7,.062),'65432a','leather')

def barnroof(b,far):
    profile=[(0,12.28),(1.46,10.82),(4.46,6.03),(6.55,4.59),(8.57,3.95)]
    def at(x):
        return float(np.interp(x,*zip(*profile)))
    def droop(z):
        return -.24*(1-(z/6.33)**2)-.215*abs(sin((z+6.33)*pi/4.22))
    def patch(x,X,z,Z,off,d,c,chip=0):
        Q=[(u,at(u)+droop(t)+off,t) for u,t in ((x,z),(X+chip,z),(X,Z),(x,Z))]
        shell(b,Q,[(u,y-d,t) for u,y,t in Q],c,T)
    for s in mirror(b):
        for (x,y),(X,Y) in zip(profile,profile[1:]):
            for i in range(3 if far else 6):
                z=-6.33+i*(4.22 if far else 2.11)
                patch(x,X,z,z+(4.22 if far else 2.11),0,.35,'524038' if far else tar)
            if not far:
                for z in (-6.24,-2.12,2.12,6.24):
                    beam(b,(x,y+droop(z)-.39,z),(X,Y+droop(z)-.39,z),.33,.38,oak)
                    if abs(z)>6:
                        beam(b,(x,y-.13,z*1.032),(X,Y-.13,z*1.032),.29,.39,end)
                with b.at(((x+X)/2,(y+Y)/2-.47,0),(0,0,degrees(atan2(Y-y,X-x)))):
                    b.colbox((0,0,0),(hypot(X-x,Y-y),.54,12.78))
        if far:continue
        # split shakes, thicker at the exposed toe and staggered along the eaves
        cuts=[0,.74,1.46,2.08,2.7,3.31,3.92,4.46,5.44,6.55,7.55,8.57]
        for j,(x,X) in enumerate(zip(cuts,cuts[1:])):
            n=15+(j%2)
            Z=np.linspace(-6.42,6.42,n+1)
            Z[1:-1]+=b.r.uniform(-.123,.123,n-1)
            for z,t in zip(Z,Z[1:]):
                patch(x,X+.045,z-.008,t+.008,b.r.uniform(.11,.19),.221,pick(b,slates),b.r.uniform(-.07,.09))
        for z in (-6.05,-2.12,2.12,6.05):
            beam(b,(7.96,2.21,z*.91),(8.42,3.39,z),.245,.21,tar)
    if far:flat(b,(0,12.04,0),(.57,.52,13.1),tar)
    else:
        for i in range(9):
            a=-6.6+i*1.465
            beam(b,(0,12.48+droop(a),a),(0,12.48+droop(a+1.49),a+1.49),.54,.46,oak)
        for z in (-6.54,6.54):
            for s in mirror(b):beam(b,(-.56,13.05,z),(.93,11.44,z),.2,.2,oak)
            box(b,(0,12.52,z),(.48,.37,.4),iron,M)

@job
def barn(b):
    barnroof(b,False)
    # rear gable, aisle walls, returned wings around a recessed threshing bay
    for s in mirror(b):
        with b.at((7.77,0,0),(0,90,0)):
            with b.collide():
                flat(b,(0,.01,0),(11.7,2.23,.58),'625950','rubble')
                flat(b,(0,2.42,0),(11.7,2.64,.26),tar)
            for i in range(17):
                flat(b,((i-8)*.68,2.43,.16),(.665,2.51,.115),shade(b,'70503e',.4))
            for j in range(2):
                for i in range(9):
                    rock(b,(i-4)*1.3,.22+.61*j,.253,1.3,.62,.43,pick(b,stones),bed=True)
            for i in range(5):
                x=(i-2)*2.85
                flat(b,(x,2.32,.28),(.29,3.18,.34),tar)
                if i<4:
                    with b.at((x+1.425,2.36,.239)):
                        pane(b,1.56,1.1)
                        flat(b,(0,0,-.38),(1.56,1.1,.036),"ffb361","paint",.8)
                        for t in sides:flat(b,(t*.41,0,.1),(.064,1.2,.11),tar)
            box(b,(0,1.18,.28),(11.95,.21,.44),oak)
        with b.collide():
            flat(b,(5.58,.01,5.62),(4.53,2.22,.53),stone,'rubble')
            flat(b,(5.58,2.43,5.62),(4.53,2.69,.32),oak)
            flat(b,(3.4,2.32,4.62),(.26,5.35,2.14),oak)
            flat(b,(2.66,2.49,3.48),(1.41,5.74,.34),tar)
        with b.at((0,0,5.62)):
            slab(b,[(3.27,3.65),(3.27,7.4),(4.46,5.68),(6.55,4.26),(7.87,3.65)],0,.32,oak)
            for j in range(10):
                x=3.52+j*.451
                h=np.interp(x,[3.3,4.46,6.55,7.83],[7.45,5.65,4.14,3.65])
                flat(b,(x,(h+1.08)/2,.202),(.439,h-1.08,.114),shade(b,'77533c',.38))
            for i in range(5):
                rock(b,3.8+i*.909,.46,.209,.92,1.17,.44,pick(b,stones[2:]),bed=True)
            for x,y in [(3.44,1.16),(3.44,3.54),(6.17,3.54),(7.74,1.16)]:
                flat(b,(x,y,.49),(.31,.31,.065),iron,M)
                peg(b,x,y,.54,.061,edge)
            for x in (3.95,4.71,5.53,6.46):
                with b.detail():
                    slab(b,[(x,1.28),(x+.038,1.31),(x+.104,2.27)],.266,.026,tar)
            for x,h in [(3.38,7.02),(6.16,4.32),(7.78,3.7)]:
                box(b,(x,h/2,.28),(.36,h,.35),tar)
            for y in (1.16,3.54):box(b,(5.56,y,.28),(4.81,.24,.39),tar)
            beam(b,(3.39,1.24,.29),(5.95,3.54,.29),.218,.24,oak)
            beam(b,(3.4,3.47,.29),(5.32,5.06,.29),.218,.24,tar)
            for j in range(3):flat(b,(4.72,4.11+.272*j,.286),(1.1-j*.24,.138,.167),tar)
        lamp(b,(6.78,2.7,6.31))
        lamp(b,(1.86,3.36,3.87))
        # open door on long cranked hinges
        box(b,(1.95,2.53,3.52),(.45,5.34,.55),oak)
        with b.at((1.97,0,3.79),(0,-62 if s==1 else -75,0)):
            b.colbox((.98,2.21,0),(2,4.36,.24))
            for j in range(6):
                flat(b,((j+.5)*.322,2.21,0),(.315,4.26,.169),shade(b,'815537',.35),W)
            for y in (.42,2.12,4.01):
                flat(b,(.96,y,.112),(2,.22,.148),tar)
                flat(b,(.534,y,.205),(1.12,.125,.056),iron,M)
                for x in (.19,.93):peg(b,x,y,.235)
            beam(b,(.09,.49,.134),(1.84,3.99,.134),.162,.17,oak)
            box(b,(1.85,2.22,.12),(.173,4.36,.145),tar)
        for z in (-5.67,-2.12,2.12,5.67):
            x=3.45
            with b.collide():flat(b,(x,3.34,z),(.45,7.72,.45),oak)
            beam(b,(x,3.15,z),(x-1.7,5.03,z),.24,.29,oak,v=-1)
            beam(b,(x,3.1,z),(5.82,4.42,z),.23,.28,tar,v=-1)
            flat(b,(x,.27,z),(.72,1.08,.74),stone,S)
        box(b,(3.54,5.07,0),(.43,.52,11.97),tar)
        for j in range(3):
            bundle(b,5.34,.02,-4+j*2.39,2.51,1.32,2.19,True)
        bundle(b,5.3,1.31,-3.14,2.46,1.43,2.31,True)
    # Stacked away from the centre line, so a player can still pass through
    bundle(b,-1.97,.008,2.193,1.659,1.153,1.71,True)
    b.colbox((-1.97,.554,2.193),(1.638,1.132,1.682))
    for s in sides:
        b.colbox((s*5.34,.679,-1.57),(2.51,1.359,7.245))
        b.colbox((s*5.33,1.974,-3.14),(2.433,1.365,2.251))
    for s in sides:b.colbox((s*2.372,.602,-4.201),(1.58,1.23,1.703))
    b.colbox((0,5.525,4.9),(2.941,.99,1.561))
    b.colbox((-.27,6.49,4.97),(1.513,.96,1.534))
    for j in range(28):
        x=b.r.uniform(-1.39,1.39)
        y=b.r.uniform(5.116,5.457)
        wisps(b,(x,y,5.596),(x+.134,y-.12,5.893),.056,shade(b,straw,.54))
    # loft
    with b.collide():
        flat(b,(0,4.86,-.08),(7.35,.38,11.65),tar)
        for s in sides:flat(b,(s*4.946,1.14,-5.62),(5.558,4.38,.36),oak)
    for z in (5.82,-5.64):
        side=1 if z>0 else -1
        with b.at((0,0,z),k=(1,1,side)):
            slab(b,[(-2.95,8.06),(2.95,8.06),(0,12.1)],0,.3,tar)
            for i in range(-8,9):
                x=i*.417
                y=5 if abs(i)>=4 or z<0 else 8.14
                Y=11.83-abs(x)*1.28
                flat(b,(x,(Y+y)/2,.112),(.403,Y-y,.217),shade(b,'785135',.38))
            for s in mirror(b):
                box(b,(1.56,6.68,.27),(.32,3.82,.38),tar)
                beam(b,(1.55,5.02,.28),(3.46,6.92,.28),.244,.23,oak)
                beam(b,(0,8.2,.28),(1.55,10.16,.28),.21,.22,tar)
            for y,w in [(4.86,7.42),(8.19,5.68)]:box(b,(0,y,.24),(w,.36,.49),oak)
            box(b,(0,10,.29),(.29,3.7,.31),tar)
            if z<0:
                for x in (-7.5,-5,-2.21,2.21,5,7.5):
                    flat(b,(x,1.92,.21),(.32,3.93,.37),tar)
                slab(b,[(-7.77,3.27),(-3.33,6.8),(3.33,6.8),(7.77,3.27)],0,.28,oak)
                box(b,(0,3.48,.21),(15.7,.35,.41),tar)
                for s in mirror(b):
                    flat(b,(3.26,1.69,.32),(2.076,3.269,.171),shade(b,'65432f'))
                    for y in (.34,2.989):flat(b,(3.22,y,.426),(2.28,.171,.112),tar)
                    beam(b,(2.23,.38,.428),(4.26,2.97,.428),.153,.148,tar,v=-1)
                    beam(b,(2.23,2.44,.09),(1.33,3.45,.09),.219,.186,oak,v=-1)
    box(b,(0,4.58,3.51),(4.49,.4,.53),oak)
    for i in sides:
        bundle(b,i*.76,5.02,4.9,1.42,.99,1.61,True)
        bundle(b,i*2.372,.013,-4.19,1.58,1.2,1.72,True)
    bundle(b,-.27,5.99,4.97,1.53,.98,1.52,True)
    # projecting tackle
    box(b,(0,8.56,6.63),(.31,.33,3.96),oak)
    beam(b,(0,10.25,6.15),(0,8.62,8.04),.166,.172,tar)
    for z in (6.38,8.27):box(b,(0,8.55,z),(.355,.4,.144),iron,M)
    line(b,(0,8.47,8.3),(0,6.51,8.3),.048)
    b.cyl((-.132,6.53,8.3),(.132,6.53,8.3),.232,layer=M,tint=iron,n=24)
    for p,q in zip([(0,6.42),(.02,6.11),(-.16,6.01)],[ (.02,6.11),(-.16,6.01),(-.27,6.22)]):
        line(b,(*p,8.3),(*q,8.3),.046,edge,M)
    with b.far():
        barnroof(b,True)
        for s in sides:flat(b,(s*4.946,1.16,-5.63),(5.558,4.46,.27),oak)
        flat(b,(0,3.58,-5.63),(12,.56,.28),tar)
        for s in mirror(b):
            flat(b,(5,2.03,0),(5.62,4.06,11.66),oak)
            flat(b,(2.94,1.34,-5.7),(1.72,2.8,.26),tar)
            flat(b,(1.9,2.04,4.55),(.36,4.36,2.16),tar)
            flat(b,(5,.17,0),(5.79,1.92,11.91),stone,S)
            lamp(b,(6.78,2.7,6.31),True);lamp(b,(1.86,3.36,3.87),True)
            for z in (-4.27,-1.42,1.42,4.27):
                with b.at((7.81,2.36,z),(0,90,0)):pane(b,1.56,1.12,True)
            for z in (5.61,-5.55):
                slab(b,[(2.86,3.76),(2.86,7.67),(4.47,5.65),(7.41,3.76)],z,.317,oak)
            flat(b,(3.42,3.58,5.87),(.41,7.24,.4),tar)
            flat(b,(5.65,3.54,5.87),(4.76,.33,.36),tar)
        slab(b,[(-5.83,3.79),(5.83,3.79),(0,11.71)],0,11.6,oak)
        flat(b,(0,6.41,5.82),(3.05,3.19,.25),tar)
        flat(b,(0,5.89,6),(2.68,1.67,.35),straw,H)
        flat(b,(0,4.83,5.96),(7.9,.43,.37),tar)
        for s in mirror(b):
            beam(b,(3.5,1.18,5.85),(6.02,3.54,5.85),.24,.26,tar)
            beam(b,(1.56,5.02,5.87),(3.36,6.89,5.87),.25,.28,tar)
            beam(b,(.58,11.57,6.32),(-.55,13.08,6.32),.26,.25,oak)
            flat(b,(1.55,6.7,5.86),(.29,3.2,.34),tar)
        flat(b,(0,8.43,6.5),(.35,.43,4),tar)

@job
def silo(b):
    # square corn house, wide mushroom caps keep rats below the sill
    for x in (-1.52,0,1.52):
        for z in (-1.52,0,1.52):
            if not x and not z:continue
            with b.at((x,0,z),(0,b.r.uniform(-12,12),0)):
                b.box((0,-.11,0),(.59,1.84,.61),S,pick(b,stones),.051,taper=.59)
                b.loft([((0,y,0),r,r) for y,r in [(.68,.47),(.799,.48),(1.039,.326)]],S,pick(b,stones),9,False,sq=.63)
                b.colbox((0,-.071,0),(.61,2.03,.61))
    with b.collide():flat(b,(0,2.735,0),(3.77,2.91,3.77),tar)
    with b.collide():flat(b,(0,1.19,0),(4.14,.42,4.14),oak)
    for a in range(4):
        with b.at(r=(0,a*90,0)):
            box(b,(0,1.184,1.929),(4.32,.39,.379),tar)
            for i in range(12):
                x=(i-5.5)*.319
                h=b.r.uniform(2.48,2.65)
                box(b,(x,2.6,1.91),(.313,h,.155),shade(b,pick(b,['887967','857967','928776','a29076']),.27),W,.013)
                if (a or abs(x)>.82) and b.r.random()<.65:
                    with b.detail():
                        y=b.r.uniform(1.5,1.91)
                        slab(b,[(x,y),(x+.052,y+.13),(x-.041,y+b.r.uniform(.49,1.37))],1.99,.019,'554a40')
            box(b,(0,3.98,1.91),(4.49,.286,.35),tar)
            box(b,(0,1.53,2.015),(4.17,.192,.208),oak)
            box(b,(1.925,2.671,1.921),(.31,2.97,.317),oak)
            for y in (1.53,3.77):
                flat(b,(1.92,y,1.92),(.357,.233,.365),iron,M)
                peg(b,1.91,y,2.126,.066)
            for i in (-1,0,1):
                beam(b,(1.62*i,3.31,1.99),(1.62*i,3.96,2.38),.154,.18,tar)
            if a:
                for s in mirror(b):
                    beam(b,(1.87,1.54,2.01),(.46,2.88,2.01),.201,.214,oak)
                    peg(b,1.54,1.87,2.127)
                flat(b,(0,3.04,2.026),(1.38,.97,.16),'241d1b')
                for i in range(4):
                    with b.at((0,2.736+.213*i,2.182),(-21,0,0)):
                        box(b,(0,0,0),(1.32,.116,.216),shade(b,silver))
                for s in sides:box(b,(s*.74,3.03,2.112),(.138,1.17,.249),tar)
                box(b,(0,3.617,2.123),(1.86,.169,.348),oak)
            # hewn hips and graduated courses of shingle
            for j in range(5):
                z=2.53-j*.435
                y=4.139+j*.295
                n=10-j
                for i in range(n):
                    t=i*2/n-1;u=(i+1)*2/n-1
                    Z=z-.493
                    Y=y+.349
                    dy=b.r.uniform(-.035,.036)
                    Q=[(t*z,y+dy,z),(u*z,y+dy,z),(u*Z,Y,Z),(t*Z,Y,Z)]
                    shell(b,Q,[(x,h-.129,d) for x,h,d in Q],pick(b,slates),T)
            beam(b,(2.539,4.139,2.539),(.29,5.681,.29),.156,.18,'665445')
            box(b,(0,4,2.339),(4.93,.176,.215),oak)
    b.box((0,4.72,0),(4.87,1.523,4.87),T,tar,taper=.146)
    b.colbox((0,4.33,0),(4.39,.76,4.39));b.colbox((0,5,0),(2.28,.71,2.28))
    box(b,(0,5.565,0),(.94,.16,.94),iron,M)
    box(b,(0,5.787,0),(.58,.387,.58),tar)
    b.box((0,6.042,0),(.91,.319,.94),M,'54453b',taper=.24)
    for s in mirror(b):
        box(b,(.795,2.59,2.055),(.209,2.362,.322),tar)
        beam(b,(1.79,1.66,2.05),(.86,2.56,2.05),.151,.152,oak)
    flat(b,(0,2.58,2.016),(1.45,2.166,.07),tar)
    for i in range(6):
        box(b,((i-2.5)*.22,2.585,2.092),(.214,2.077,.112),shade(b,'75513e',.38))
    box(b,(0,3.687,2.101),(2.17,.19,.319),oak)
    beam(b,(-.575,1.82,2.174),(.58,3.32,2.174),.141,.102,end)
    for y in (1.807,3.337):
        box(b,(0,y,2.187),(1.36,.163,.129),oak)
        box(b,(-.415,y,2.264),(.929,.094,.05),iron,M)
        for x in (-.71,-.479,-.12):peg(b,x,y,2.295,.033)
    box(b,(.594,2.464,2.199),(.523,.149,.131),iron,M)
    peg(b,.506,2.46,2.311,.078,brass)
    # narrow treads and cantilevered loading shelf
    for s in mirror(b):
        beam(b,(.849,.02,3.187),(.849,1.401,2.37),.154,.222,tar)
        beam(b,(1.172,1,1.53),(1.172,1.306,2.574),.144,.22,tar)
    box(b,(0,1.39,2.24),(2.657,.177,.76),oak)
    b.colbox((0,1.39,2.24),(2.65,.18,.76))
    for j in range(5):
        with b.collide():box(b,(0,.176+j*.26,3.11-j*.158),(1.841,.134,.32),shade(b,'91806a'))
    # One crooked handrail. Broken end on the opposite stringer.
    for x,y,z in [(-1,2.29,2.509),(-1,1.04,3.13),(.99,1.85,2.52)]:
        box(b,(x,(y+y-.98)/2,z),(.155,.98,.171),oak)
        for j in range(3):
            line(b,(x,y-.22+.045*j,z), (x,y-.185+.045*j,z),.123,rope,F,9)
    beam(b,(-1,.85,3.267),(-1,2.33,2.389),.147,.136,silver)
    for x in (-1,1):
        beam(b,(x,.114,3.151),(x,1.44,2.431),.164,.165,oak)
    for j in range(5):
        for x in (-.817,.817):peg(b,x,.187+j*.26,3.27-j*.158,.031,iron)
    with b.far():
        for x in (-1.52,0,1.52):
            for z in (-1.52,0,1.52):
                if x or z:
                    flat(b,(x,-.094,z),(.55,1.86,.55),stone,S)
                    flat(b,(x,.789,z),(.86,.47,.86),stone,S)
        flat(b,(0,2.62,0),(3.94,2.82,3.94),silver)
        for y in (1.22,3.92):flat(b,(0,y,0),(4.27,.406,4.27),tar)
        b.box((0,4.87,0),(5.123,1.64,5.123),T,'51463d',taper=.131)
        b.box((0,5.935,0),(.98,.56,.98),M,iron,taper=.33)
        for i in range(4):
            with b.at(r=(0,i*90,0)):
                flat(b,(1.91,2.51,1.91),(.33,2.76,.33),oak)
                if i:flat(b,(0,3,2),(1.42,1,.15),tar)
        flat(b,(0,2.56,2.077),(1.58,2.19,.224),oak)
        flat(b,(0,1.396,2.33),(2.6,.178,.69),oak)
        for j in range(5):flat(b,(0,.176+j*.26,3.11-j*.158),(1.84,.153,.324),silver)
        for y in (1.81,3.34):flat(b,(0,y,2.22),(1.43,.17,.113),tar)
        for x in (-.79,.79):flat(b,(x,2.55,2.136),(.216,2.26,.213),tar)
        beam(b,(-.56,1.81,2.21),(.56,3.33,2.21),.153,.11,end)
        beam(b,(-1,.84,3.21),(-1,2.22,2.43),.16,.16,silver)
        for x in (-1,1):beam(b,(x,0,3.15),(x,1.47,2.4),.18,.23,oak)
        for y,z in [(1,3.13),(2.23,2.48)]:flat(b,(-1,y-.47,z),(.16,.97,.16),oak)

@job
def wall(b):
    with b.collide():flat(b,(0,-.05,0),(6,2.11,.478),'514c40','rubble')
    for s in sides:
        with b.at(r=(0,90*(s+1),0)):
            for j,n in enumerate((7,6,7)):
                X=np.linspace(-3,3,n+1)
                X[1:-1]+=b.r.uniform(-.203,.203,n-1)
                for x,X1 in zip(X,X[1:]):
                    y=[.12,.513,.886][j]
                    c=pick(b,stones if j else ['646147','696050','635e4a'])
                    rock(b,(x+X1)/2,y+b.r.uniform(-.023,.023),.21-.022*j,X1-x+.014,.519 if not j else .376,b.r.uniform(.337,.464),c,.215,True)
    for j in range(11):
        with b.at(((j-5)*.546,1.14,0),(b.r.uniform(-5,5),0,b.r.uniform(-12,12))):
            rock(b,0,0,0,.56,b.r.uniform(.206,.34),.733,pick(b,stones),.2)
    for j in range(10):
        x=b.r.uniform(-2.81,2.81)
        b.rock((x,.067,.393),(b.r.uniform(.17,.34),b.r.uniform(.08,.21),.125),'lightmoss','686139',sub=1)
    for d in b.k['s']:
        x=d['p'][:,:,0]
        if x.min()<-3:x[:]+=(-3-x.min())
        elif x.max()>3:x[:]-=x.max()-3
    with b.far():
        flat(b,(0,-.029,0),(6,2.15,.59),'554f47',S)
        for i in range(3):
            n=5+i%2
            for j in range(n):
                flat(b,((j+.5)*6/n-3,.13+i*.382,0),(6/n-.018,.36,b.r.uniform(.662,.789)),pick(b,stones) if i else '69604e',S)
        for j in range(6):flat(b,(j-2.5,1.156,0),(1,b.r.uniform(.19,.311),.72),pick(b,stones),S)

def post(b,x,h,lean,w=.23):
    with b.at((x,0,0),(0,0,lean)):
        slab(b,[(-w/2,-1.081),(w/2,-1.081),(w*.47,h-.078),(-w*.38,h)],0,w,tar)
        box(b,(0,h*.543,.002),(w+.021,h*.823,w+.008),shade(b,oak))
        slab(b,[(-w*.53,h-.15),(w*.534,h-.144),(w*.5,h-.078),(-w*.406,h+.01)],0,w+.018,end)
        for t in (-1,1):
            with b.detail():
                slab(b,[(-w*.29,h-.06),(-w*.097,h-.073),(-w*.17,h-.479)],t*(w/2+.005),.014,tar)
        box(b,(0,.061,0),(w+.052,.39,w+.043),'544837')
@job
def fence(b):
    b.colbox((0,.081,.072),(6,2.255,.23))
    for x,h,r in [(-2.809,1.436,1.48),(-.98,1.34,4.52),(.985,1.516,-3.14),(2.799,1.42,1.13)]:
        post(b,x,h,r)
        for y in (.56,1.071):
            u=x-y*sin(radians(r))
            for i in range(3):
                beam(b,(u-.154,y-.061+i*.043,.244),(u+.149,y-.05+i*.043,.244),.037,.034,rope,F,-1)
                beam(b,(u-.146,y-.053+i*.04,-.116),(u+.11,y-.046+i*.044,.231),.034,.031,rope,F,-1)
                beam(b,(u+.126,y-.056+i*.041,-.115),(u-.12,y-.071+i*.041,.235),.033,.031,rope,F,-1)
    for j,y in enumerate((.528,1.091)):
        for i,(x,X,a,d) in enumerate([(-3,-1.026,0,-.082),(-1.026,1.06,-.082,.066),(1.06,3,.066,0)]):
            Q=[(x,y+a-.068),(X,y+d-.092),(X,y+d+.087),((x+X)*.5,y+.064),(x,y+a+.078)]
            slab(b,Q,.169,.108,shade(b,silver,.32))
            beam(b,(x+.073,y+a+.051,.216),(X-.081,y+d+.07,.216),.029,.031,end,v=-1)
            for k in range(2):
                with b.detail():
                    slab(b,[(x+.08,y+a-.016+k*.049),(x+.14,y+a-.047+k*.055),(x+.83,y+a*.54-.016+k*.065)],.224,.011,oak)
    beam(b,(-.97,.27,-.111),(.978,1.122,-.111),.094,.125,oak)
    with b.far():
        for x in (-2.82,-1,1,2.82):flat(b,(x,.19,0),(.23,2.46,.217),oak)
        for y in (.53,1.09):
            for x,X,a,d in [(-3,-1,0,-.08),(-1,1,-.08,.06),(1,3,.06,0)]:
                slab(b,[(x,y+a-.08),(X,y+d-.08),(X,y+d+.08),(x,y+a+.08)],.16,.13,silver)
        beam(b,(-1,.27,-.11),(1,1.12,-.11),.113,.136,oak)

@job
def gate(b):
    for s in sides:
        post(b,s*1.344,1.623,-s*.92,.307)
        for y in (1.36,.25):box(b,(s*1.348,y,0),(.371,.142,.359),iron,M)
        for y in (1.36,.25):peg(b,s*1.348,y,.19,.044,brass)
    b.colbox((0,.141,0),(3,2.41,.365))
    for i in range(8):
        x=(i-3.5)*.275
        h=1.337-.126*cos(i*.849)
        box(b,(x,(h+.22)/2,0),(.242,h-.22,.12),shade(b,'826349',.39))
        with b.detail():
            slab(b,[(x-.069,h),(x-.021,h),(x+.026,h-.248)],.062,.013,tar)
    for y in (.335,1.098):
        box(b,(0,y,.1),(2.317,.169,.111),tar)
        for x in (-.974,.976):peg(b,x,y,.159)
        box(b,(-.797,y,.174),(1.021,.113,.066),iron,M)
        line(b,(-1.188,y-.135,.179),(-1.188,y+.125,.179),.074,iron,M,12)
        for x in (-.39,-.736,-1.07):peg(b,x,y,.217,.038)
    for x in (-1.067,1.067):box(b,(x,.797,-.062),(.145,1.223,.144),tar)
    beam(b,(-1.067,.38,-.124),(1.067,1.072,-.124),.12,.123,tar)
    beam(b,(-1.049,.394,.107),(1.023,1.031,.107),.104,.128,end)
    beam(b,(.664,.922,.201),(1.361,.731,.207),.105,.116,iron,M)
    peg(b,.742,.914,.28,.071,brass)
    box(b,(1.311,.703,.24),(.087,.215,.121),iron,M)
    with b.far():
        for s in sides:flat(b,(1.34*s,.22,0),(.322,2.74,.335),tar)
        for i in range(8):
            h=1.337-.126*cos(i*.849)
            flat(b,((i-3.5)*.275,(h+.22)/2,0),(.257,h-.22,.125),oak)
        for y in (.335,1.098):flat(b,(0,y,.115),(2.5,.151,.13),tar)
        beam(b,(-1.049,.394,.116),(1.023,1.031,.116),.117,.13,end)

def wisps(b,p,q,r,c):
    # flattened broken bunches of stems
    x,y,z=np.subtract(q,p)
    with b.at(np.add(p,q)/2,(-degrees(atan2(y,hypot(x,z))),degrees(atan2(x,z)),0)):
        poly(b,[(-r,0,0),(0,-r*.54,0),(r,0,0),(0,r*.54,0),(0,0,-np.linalg.norm([x,y,z])*.66),(0,0,np.linalg.norm([x,y,z])*.53)],[(i,(i+1)%4,j) for i in range(4) for j in (4,5)],c,H)

@job
def hay(b):
    u=b.r.uniform
    prof=[(1.217,.016),(1.376,.481),(1.31,1.32),(1.09,1.959),(.7,2.469),(.34,2.693),(.05,2.74)]
    b.lathe(prof,H,'aa783e',32,tints=['775430','ac8045','c29452','b08247','b99051','ad8246','735335'])
    b.colbox((0,.978,0),(2.26,1.94,2.26));b.colbox((0,2.16,0),(1.44,.61,1.44))
    for j in range(3):
        r,y=prof[j];R,Y=prof[j+1]
        for i in range(28):
            with b.at(r=(0,(i+j*.44)*360/28,0)):
                a=u(-.168,.088)
                z=r+u(.022,.135)
                Q=[(-.177,max(.01,y+a),z),(.018,max(.005,y+a-.134),z+.06),(.173,max(.017,y+a+.026),z),(.126,Y+.12,R-.11),(-.149,Y+.12,R-.11)]
                shell(b,Q,[(x,h,d-.174) for x,h,d in Q],shade(b,'b88a47',.34),H)
                with b.detail():
                    for k in range(2):
                        d=u(-.144,.144)
                        wisps(b,(d,y+.23,z-.027),(d+u(-.177,.177),max(.01,y-u(.14,.32)),z+.136),.026,shade(b,'cd9d50',.45))
    def hood(n):
        # oilcloth weighted with odd stones, ragged lower hem
        for i in range(n):
            def path(j):
                a=j*2*pi/n
                t=.12*sin(5*a)+.14*sin(3*a+.85)
                return [(r*sin(a),y,r*cos(a)) for r,y in [(.071,2.824),(.561,2.692),(1.043,2.346),(1.423-t*.43,1.833+t)]]
            A=path(i);D=path(i+1)
            for j in range(3):
                Q=[A[j],D[j],D[j+1],A[j+1]]
                shell(b,Q,[(x,y-.069,z) for x,y,z in Q],shade(b,'674239',.124),F)
            if n>12 and not i%6:
                line(b,A[2],A[3],.021,'b28956')
                p=np.array(A[3])
                line(b,p,p-[0,.14,0],.018)
                b.rock(p-[0,.17,0],(.105,.114,.096),S,'635749',sub=1)
    hood(24)
    line(b,(0,1.77,0),(0,3.245,0),.109,oak,W,10,.074)
    for j in range(4):line(b,(0,2.823+j*.042,0),(0,2.868+j*.042,0),.112,rope,F,10)
    with b.far():
        b.lathe([(1.45,0),(1.55,.55),(1.45,.79),(1.47,1.38),(1.15,2.016),(.78,2.49)],H,'ac8044',12,smooth=False)
        for i in range(8):
            with b.at(r=(0,45*i,0)):
                slab(b,[(-.43,1.35),(.24,1.06),(.39,1.43),(0,1.69)],1.265,.311,shade(b,straw),H)
        hood(8)
        flat(b,(0,2.83,0),(.16,.821,.16),oak)
@job
def bales(b):
    for i,(x,y,z,a) in enumerate([(-.668,.019,.04,-4),(.721,.023,-.055,3),(-.006,.837,.03,8),(.187,1.656,.038,-11)]):
        with b.at((x,y,z),(0,a,0)):
            bundle(b,0,0,0,1.353,.861,1.393)
            b.colbox((0,.428,0),(1.337,.85,1.33))
            for s in sides:
                for j in range(4):
                    with b.at(r=(0,90*j,0)):
                        for k in range(8):
                            u=b.r.uniform(-.545,.545)
                            t=b.r.uniform(.182,.677)
                            wisps(b,(u,t,.597),(u+.185,t+b.r.uniform(-.171,.165),.751),.035,shade(b,straw,.59))
                for t in sides:
                    line(b,(s*.339,.2,t*.697),(s*.339,.652,t*.697),.03,rope,F)
                    wisps(b,(s*.333,.45,t*.707),(s*.44,.282,t*.74),.031,rope)
            for j in range(4):
                with b.at(r=(0,j*90,0)):
                    for k in range(4):
                        t=.147+.165*k
                        for x in (-.446,.134):
                            wisps(b,(x,t,.624),(x+.36,t+b.r.uniform(-.07,.07),.688),.037,shade(b,'9d7139',.46))
            with b.far():
                b.box((0,.424,0),(1.35,.84,1.39),H,shade(b,straw),.107)
                for s in sides:flat(b,(s*.344,.43,0),(.066,.876,1.415),tar,F)

@job
def trough(b):
    # split trunk on saddles with pegged end grain and iron dogs
    for x in (-1,.887):
        rock(b,x,.071,0,.49,.371,1.049,'696452')
        b.colbox((x,.011,0),(.43,.428,.973))
    b.colbox((-.111,.48,0),(2.834,.599,1.06))
    box(b,(-.12,.287,0),(2.79,.213,.864),tar)
    for s in sides:
        with b.at((-.12,.538,s*.459),(s*12,0,0)):
            box(b,(0,0,0),(2.897,.583,.166),shade(b,oak),W,.038)
            for x in (-1.108,1.037):
                box(b,(x,0,0),(.123,.627,.214),iron,M)
                peg(b,x,.133,.124*s,.046,edge)
            with b.detail():
                for i in range(6):
                    u=b.r.uniform(-1.378,.343)
                    y=b.r.uniform(-.228,.217)
                    slab(b,[(u,y),(u+.173,y-.029),(u+b.r.uniform(.24,1.017),y+.017)],s*.082,.012,tar)
        box(b,(-.12+s*1.325,.508,0),(.156,.598,.934),end)
    flat(b,(-.12,.568,0),(2.526,.139,.83),'475354','glassdark')
    for r in (.114,.218,.297):
        with b.detail():
            for j in range(7):
                def pt(t):return (-1.002+sin(t)*r,.643,cos(t)*r)
                line(b,pt(j*.49+r*7),pt((j+1)*.49+r*7),.008,'849186','paint',4)
    # wooden pump with bent handle
    with b.at((-2.017,0,0)):
        b.colbox((0,.411,0),(.53,2.932,.532))
        b.lathe([(.38,-1.067),(.38,.23),(.284,.334),(.266,1.696),(.196,1.831)],W,oak,24)
        for y,r in [(.31,.317),(1.112,.293),(1.671,.293)]:
            b.lathe([(r,y-.067),(r,y+.067)],M,iron,24)
        b.cyl((0,1.291,0),(.938,1.254,0),.128,.097,M,'876044',24)
        b.cyl((.932,1.271,0),(1.016,1.059,0),.111,.092,M,'775339',24)
        line(b,(1.018,1.073,0),(1.018,.611,0),.022,'9aa8a2','glassdark',8,.013)
        beam(b,(-.571,.862,.203),(-.283,1.851,.203),.11,.12,iron,M)
        beam(b,(-.303,1.811,.201),(.027,1.936,.17),.11,.12,iron,M)
        beam(b,(-.63,.677,.2),(-.51,1.064,.203),.156,.166,end)
        box(b,(0,1.859,.095),(.149,.277,.144),iron,M)
        box(b,(-.224,1.677,.199),(.314,.179,.147),iron,M)
        peg(b,-.259,1.675,.289,.077,brass)
    with b.far():
        flat(b,(-.107,.464,0),(2.799,.51,.91),oak)
        for t in sides:
            flat(b,(-.123,.719,t*.476),(2.89,.22,.18),end)
            flat(b,(-.123+t*1.29,.707,0),(.168,.22,.921),oak)
            flat(b,(t-.08,.343,0),(.237,.71,1.009),tar)
        flat(b,(-.12,.68,0),(2.481,.104,.804),'475354','glassdark')
        b.lathe([(.37,-1.066),(.325,.244),(.262,.326),(.266,1.836)],W,oak,10,(-2,0,0))
        flat(b,(-1,1.16,0),(.18,.29,.18),iron,M)
        for y in (.284,1.123,1.709):line(b,(-2,y,0),(-2,y+.101,0),.33,iron,M,9)
        flat(b,(-1.52,1.24,0),(1.12,.221,.211),iron,M)
        beam(b,(-2.63,.677,.2),(-2.3,1.867,.203),.134,.131,iron,M)

@job
def hives(b):
    with b.collide():
        flat(b,(0,-.327,0),(3.053,1.482,.742),'61594d','rubble')
        flat(b,(0,.992,-.332),(2.96,1.286,.236),stone,'rubble')
        flat(b,(0,1.622,.033),(3.086,.217,1.007),tar)
    for j in range(5):rock(b,(j-2)*.612,.146,.136,.642,.593,.682,pick(b,stones))
    for s in mirror(b):
        for j in range(3):
            rock(b,1.361,.611+.363*j,.077,.388,.382,.78,pick(b,stones))
        b.colbox((1.346,1,0),(.348,1.217,.789))
    for j in range(3):
        for x in (-.78,.005,.78):
            rock(b,x,.67+j*.352,-.362,.782,.371,.298,pick(b,stones),bed=True)
    box(b,(0,.481,.058),(3.128,.147,1.011),oak)
    for j in range(6):
        with b.at(((j-2.5)*.539,1.743,.049),(6,0,0)):
            rock(b,0,0,0,.568,.227,1.11,pick(b,stones))
    for i in range(3):
        with b.at(((i-1)*.779,.563,.131),k=(1,[.91,1.046,.867][i],1)):
            prof=[(.316,0)]
            for j,r in enumerate([.361,.36,.358,.351,.332,.301,.268,.216,.132]):
                prof.extend([(r,.095*j+.046),(r-.021,.095*j+.096)])
            prof.append((.047,.891))
            b.lathe(prof,H,straw,24,tints=[('956731' if j%2==0 else 'c2914e') for j in range(len(prof))])
            box(b,(0,.139,.349),(.179,.107,.046),'201814',W)
            box(b,(0,.074,.413),(.241,.033,.154),end)
            for j in (-1,1):
                line(b,(j*.079,.826,0),(j*.054,.93,0),.023)
            line(b,(-.054,.93,0),(.054,.93,0),.023)
    with b.far():
        flat(b,(0,-.301,0),(3.046,1.568,.91),stone,S)
        flat(b,(0,1,-.33),(3,1.21,.214),tar)
        for s in sides:flat(b,(s*1.371,1,0),(.357,1.2,.778),stone,S)
        flat(b,(0,1.689,.05),(3.24,.294,1.072),'746858',S)
        flat(b,(0,.462,.09),(3.1,.154,1.023),oak)
        for j in range(3):
            b.lathe([(.36,0),(.34,.543),(.174,.787),(.078,.877)],H,straw,10,((j-1)*.785,.48,.138))
            flat(b,((j-1)*.785,.681,.495),(.2,.124,.063),tar)

@job
def scare(b):
    coal='302929';coat='524640';scarf='7e382a';sack='c5aa79'
    beam(b,(-.15,-1.1,0),(.065,2.24,0),.123,.146,oak)
    b.colbox((0,.575,0),(.273,3.211,.227))
    beam(b,(-1.082,1.544,0),(1.158,1.792,0),.108,.119,tar)
    # old coat flared over crossed sticks
    b.loft([((x,y,z),w,d) for x,y,z,w,d in [(-.101,.713,-.048,.386,.253),(-.028,1.169,0,.192,.161),(0,1.498,0,.343,.224),(.028,1.696,0,.357,.211),(.048,1.844,0,.168,.151)]],F,coat,24)
    for i in range(16):
        with b.at((-.074,0,-.043),(0,i*22.5,0)):
            h=b.r.uniform(.303,.749)
            z=.263+.103*abs(sin(i*pi/8))
            Q=[(-.08,.94,z*.74),(.081,.937,z*.74),(.122,h+.066,z+.056),(-.051,h-.04,z+.063)]
            shell(b,Q,[(x,y,d-.047) for x,y,d in Q],shade(b,coat,.43),F)
            wisps(b,(0,.763,z*.77),(.05,h-.088,z+.072),.032,straw)
    for s in mirror(b):
        y=1.636+s*.071
        b.loft([((.21,1.613,0),.18,.211),((.53,y,0),.161,.137),((.855,y+s*.041,0),.186,.15)],F,coat,16)
        for i in range(14):
            a=i*pi/7
            wisps(b,(.759,y+.094*cos(a),.094*sin(a)),(b.r.uniform(.949,1.201),y+s*.065+.148*cos(a),.187*sin(a)),.033,shade(b,straw,.47))
        line(b,(.693,y+s*.011,0),(.763,y+s*.024,0),.166,rope,F,12)
        for j in range(3):
            x=.47+.147*j
            slab(b,[(x-.15,y-.056),(x+.088,y-.052),(x+.153,y-b.r.uniform(.273,.556))],.047,.102,shade(b,coat),F)
    for i in range(3):line(b,(-.03,1.09+i*.046,0),(-.03,1.134+i*.046,0),.233,rope,F,13)
    with b.at((.058,1.835,.073),(-7,-8,-14)):
        b.loft([((0,y,0),r,r*.9) for y,r in [(0,.118),(.077,.19),(.299,.245),(.44,.198),(.522,.091)]],F,sack,24)
        for s in sides:
            with b.at((s*.093,.254,.193),(0,22*s,s*18)):
                b.loft([((0,y,0),r,r*.54) for r,y in [(.029,-.051),(.081,.006),(.055,.062)]],F,'211b1a',12,False)
        for i in range(5):
            x=(i-2)*.037
            line(b,(x-.016,.108+x*x*3,.171),(x+.008,.172+x*x*3,.188),.009,coal,F,5)
        line(b,(-.1,.151,.166),(.099,.151,.166),.012,tar,F)
        # wind-beaten drover's hat
        with b.at((0,.391,0)):
            # Shear above a continuously rising brim to keep ring normals outward.
            b.M[:3,1]-=.39*b.M[:3,0]
            b.loft([((0,y,0),r,r*.89) for y,r in [(-.058,.202),(-.046,.461),(.006,.493),(.05,.266),(.233,.203),(.345,.092),(.364,.034)]],F,coal,24)
        b.lathe([(.28,.422),(.246,.499)],'leather','744b32',24)
        box(b,(.054,.461,.223),(.104,.083,.046),brass,M)
    b.lathe([(.215,1.747),(.246,1.816),(.201,1.909)],F,scarf,24,(.064,0,.04))
    for p,q in [((.145,1.861,.136),(.48,1.936,-.08)),((.48,1.936,-.08),(.716,1.81,-.17)),((.716,1.81,-.17),(1.021,1.91,-.25))]:
        beam(b,p,q,.053,.126,scarf,F)
    # A jackdaw has taken up residence on the crosspiece.
    for far in (False,True):
        with (b.far() if far else b.at()):
            with b.at((.955,1.816,.012),(0,-27,0)):
                for x in (-.046,.046):
                    line(b,(x-.043,0,.025),(x,.149,0),.019,iron,M,5)
                n=7 if far else 16
                b.loft([((.058,.087,0),.094,.081),((0,.199,0),.181,.109),((-.096,.291,0),.112,.083)],F,'211f23',n,not far)
                b.loft([((-.103,.256,0),.079,.076),((-.134,.347,0),.098,.091),((-.141,.419,0),.053,.052)],F,'282426',n,not far)
                line(b,(-.196,.337,0),(-.343,.305,0),.042,edge,M,6,.006)
                beam(b,(.119,.181,0),(.344,.078,0),.09,.051,iron,F,-1)
                if not far:
                    for s in sides:
                        slab(b,[(-.083,.251),(-.021,.133),(.232,.128),(.087,.253)],s*.088,.038,'373538',F)
                        peg(b,-.167,.363,.081*s,.017,brass)
    with b.far():
        for i in range(9):
            with b.at(r=(0,40*i,0)):
                slab(b,[(-.144,.734),(.02,.415+.142*sin(4*i)),(.12,.725)],.32,.11,coat,F)
        for i in sides:
            line(b,(.793*i,1.652+.083*i,0),(1.103*i,1.658+.113*i,0),.086,straw,H,6,.127)
            slab(b,[(.417*i,1.616+.103*i),(.754*i,1.258+.1*i),(.843*i,1.652+.097*i)],.049,.112,coat,F)
        flat(b,(0,.51,0),(.14,3.17,.142),oak)
        b.lathe([(.413,.527),(.19,1.133),(.36,1.692),(.167,1.831)],F,coat,9)
        beam(b,(-.846,1.553,0),(.849,1.747,0),.209,.235,coat,F)
        with b.at((.065,1.835,.073),(-7,-8,-14)):
            b.lathe([(.133,0),(.24,.21),(.221,.432)],F,sack,10)
            b.lathe([(.461,.341),(.495,.398),(.24,.44),(.142,.73)],F,coal,10)
            for x in (-.095,.095):flat(b,(x,.267,.191),(.114,.091,.068),coal,F)
        flat(b,(.056,1.802,.037),(.45,.157,.427),scarf,F)

def review(group,tag):
    import runpy,bpy,mathutils
    from PIL import Image
    sys.argv=['preview.py','--']
    cfg=runpy.run_path(os.path.join(HOME,'preview.py'))
    S=cfg['S']
    S.render.threads_mode='FIXED';S.render.threads=6
    S.cycles.samples=3
    S.cycles.max_bounces=2
    S.render.image_settings.file_format='PNG'
    folder=cfg['OUT']
    if tag=='yard':group=['yard']
    for name in group:
        if name=='mill_sails':continue
        for o in list(bpy.data.objects):bpy.data.objects.remove(o)
        models=[];lights=[]
        def add(n,dx=0,dy=0,turn=0):
            bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models','fa_'+n+'.glb'))
            for o in bpy.context.selected_objects:
                if n=='mill_sails':
                    o.matrix_world=mathutils.Matrix.Translation((0,-4.08,9.44))@mathutils.Matrix.Rotation(radians(34),4,'Y')@o.matrix_world
                m=mathutils.Matrix.Rotation(radians(turn),4,'Z')
                o.matrix_world=mathutils.Matrix.Translation((dx,dy,0))@m@o.matrix_world
                if o.name.startswith('at_warm'):lights.append(o.location.copy())
                if o.type!='MESH':continue
                models.append(o)
                if o.name.startswith('col'):continue
                cfg['opt']['_col']=o.data.color_attributes[0].name
                cfg['opt']['_uv']=o.data.uv_layers[1].name
                for slot in o.material_slots:slot.material=cfg['material']('s')
        if name=='yard':
            add('mill',-11.9,4.1,12);add('mill_sails',-11.9,4.1,12)
            add('barn',6.8,0,-24)
            add('silo',-4.88,-5.1,24)
            add('trough',1.37,-10.3,12)
            add('bales',8.27,-9,-17)
            add('hay',-10,-9,26)
            add('hives',-2.93,-11.37,8)
            add('wall',10.37,-12.1,-13)
            add('wall',16.216,-13.45,-13)
            add('scare',-6.42,-15,12)
            add('gate',1.45,-14)
            for x in (-9.05,-3.05,5.95):add('fence',x,-14)
        else:
            add(name)
            if name=='mill':add('mill_sails')
        big=name in ('mill','barn','silo')
        w,h=(490,448) if big else (340,229)
        S.render.resolution_x=w;S.render.resolution_y=h
        sheet=Image.new('RGB',(w*3,h*2))
        bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,-.01))
        g=bpy.context.object;gm=bpy.data.materials.new('floor');gm.use_nodes=True
        gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.115,.123,.085,1)
        g.data.materials.append(gm)
        world=bpy.data.worlds.new('sky');S.world=world;world.use_nodes=True
        sky=world.node_tree.nodes['Background']
        def light(kind,loc):
            data=bpy.data.lights.new('light',kind)
            obj=bpy.data.objects.new('light',data);S.collection.objects.link(obj);obj.location=loc
            return obj
        sun=light('SUN',(0,0,20));sun.data.angle=.09
        sun.rotation_euler=(.86,0,-.72)
        for loc in lights:
            p=light('POINT',loc+mathutils.Vector((0,-.18,-.17)))
            p.data.energy=63;p.data.color=(1,.42,.12);p.data.shadow_soft_size=.27
        cam=bpy.data.cameras.new('lens');cam.clip_end=600
        co=bpy.data.objects.new('camera',cam);S.collection.objects.link(co);S.camera=co
        if name=='yard':
            for o in models:o.hide_render=o.name.split('.')[0] not in ('mesh','det')
            S.render.resolution_x=1536;S.render.resolution_y=900
            S.cycles.samples=7
            co.location=(-1,-35.81,9.36)
            co.rotation_euler=(mathutils.Vector((.23,0,5.27))-co.location).to_track_quat('-Z','Y').to_euler()
            cam.lens=31
            sun.rotation_euler=(1.13,0,-.86)
            sun.data.energy=3.72;sun.data.color=(1,.701,.441)
            sky.inputs[0].default_value=(.393,.529,.822,1)
            sky.inputs[1].default_value=.68
            S.render.filepath=os.path.join(folder,'farmyard.png')
            bpy.ops.render.render(write_still=True)
            continue
        height,width,front=dict(mill=(15,21,4),barn=(13,26,6),silo=(6.2,9.65,3),wall=(1.3,7.4,0),fence=(1.4,7.4,0),trough=(2,5.6,.4),scare=(2.6,5.15,0),hay=(3.2,6.3,1.4),bales=(2.6,5.64,.9)).get(name,(1.9,4.4,.5))
        x=-.65 if name=='trough' else 0
        for j in range(7 if name=="barn" and tag=="3" else 6):
            night=3<=j<=5;far=j%3==2
            for o in models:o.hide_render=o.name.split('.')[0] not in (['far'] if far else ['mesh','det'])
            sun.data.energy=.56 if night else 4
            sun.data.color=(.62,.75,1) if night else (1,.91,.78)
            sky.inputs[0].default_value=(.123,.178,.314,1) if night else (.52,.66,.83,1)
            sky.inputs[1].default_value=.44 if night else .7
            angle=radians(([12,37,22,-13,151,-27] if tag=="1" else [-21,-47,-12,29,124,34] if tag=="2" else [6,31,18,-9,-155,-18])[j%6])
            dist=80 if far else width*1.57 if j%3==1 else 6+front
            co.location=(x+sin(angle)*dist,-cos(angle)*dist,1.65 if j%3!=1 else height*(1.28 if not big else .89))
            target=mathutils.Vector((x,0,height*.47))
            if j==6:
                co.location=(.85,-3.44,1.65)
                target=mathutils.Vector((-1.31,1.29,1.99))
            co.rotation_euler=(target-co.location).to_track_quat('-Z','Y').to_euler()
            cam.lens=36*(target-co.location).length/(width*(1.19 if far else 1 if j%3 else (1.59 if name=="barn" else 1.25)))
            if j==6:cam.lens=20
            S.render.filepath=os.path.join(folder,'study.png')
            bpy.ops.render.render(write_still=True)
            if j==6:Image.open(S.render.filepath).convert("RGB").save(os.path.join(folder,'barn_inside.jpg'),quality=95);continue
            sheet.paste(Image.open(S.render.filepath),(w*(j%3),h*(j//3)))
        sheet.save(os.path.join(folder,name+tag+'.jpg'),quality=94)
        print('SHEET',name,flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    names=[n for n in args if n in jobs] or list(jobs)
    if '--only-review' not in args:
        for name in names:
            b=B(217+list(jobs).index(name))
            jobs[name](b)
            out(b,name)
    for arg in args:
        if arg.startswith('--review='):review(names,arg.split('=')[1])

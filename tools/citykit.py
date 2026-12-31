"""Lantern Quay. Y up, +Z out of the shop or nose."""
import os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from math import pi,sin,cos
from kit import B, norm

P,M,F,W='paint','brushed','fabric','planks'
ink,coal,iron,steel='141728','26273e','465470','9ab2bc'
cream,ivory,brass='ffe8bb','fff4df','edaa52'
ice,sea,blue,teal='64fff0','25cdcc','294375','11646e'
peach,sun,red,rose,pink='ffa452','ffda64','be263f','ff4258','ff488e'
both=(-1,1)

def box(b,c,d,t,v=0,e=0,m=P):
    b.box(c,d,m,t,v,emit=e)

def rod(b,a,c,r,t,e=0,n=8,m=M,cap=True,r2=None):
    b.cyl(a,c,r,r2,m,t,n,emit=e,cap=cap)

def sweep(b,pts,r,t,e=0,n=6,m=P,cap=True):
    b.loft([(p,w,w) for p,w in zip(pts,[r]*len(pts) if np.isscalar(r) else r)],m,t,n,emit=e,cap=cap)
    # A path that doubles back can confuse the kit's end-to-end winding test.
    d=(b.detv if b.det and b.cur is b.k else b.cur)['s'][-1]
    p=d['p']
    cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    flip=(cross*d['n'].mean(axis=1)).sum(axis=1)<0
    if flip.any():
        for key,attr in d.items():
            d[key]=np.where(flip[:,None,None],attr[:,::-1],attr)

def turn(b,c,prof,t,n=12,e=0,m=P,cap=True):
    # Section in (radius,height). Support overhangs and hollow profiles.
    a=np.arange(n)*2*pi/n
    V=[(c[0]+r*cos(q),c[1]+h,c[2]+r*sin(q)) for r,h in prof for q in a]
    nn=[]
    for i,((r,h),(s,y)) in enumerate(zip(prof,prof[1:])):
        dy=y-h
        nn.extend([norm(np.array((dy*cos(q),r-s,dy*sin(q)))) for q in a])
    T=[];N=[]
    for i in range(len(prof)-1):
        for k in range(n):
            j=i*n+k;l=i*n+(k+1)%n
            T.extend([(V[j],V[j+n],V[l+n]),(V[j],V[l+n],V[l])])
            N.extend([(nn[j],nn[j],nn[l]),(nn[j],nn[l],nn[l])])
    b.tri(T,N,None,m,t,emit=e)
    if cap:
        b.poly(V,[tuple(range(n)),tuple(reversed(range(len(V)-n,len(V))))],m,t,emit=e,orient=False)

def arc(x,y,rx,ry=None,start=0,end=360,n=12):
    return [(x+rx*cos(a),y+(ry or rx)*sin(a)) for a in np.linspace(start*pi/180,end*pi/180,n+1)]

def rr(w,h,r,n=2):
    return sum([arc(x*(w/2-r),y*(h/2-r),r,r,i*90,i*90+90,n) for i,(x,y) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))],[])

def plate(b,c,w,h,d,r,t,e=0,n=2,m=P):
    with b.at(c): b.extr(rr(w,h,r,n),d,m,t,emit=e)

def patch(b,q,t,e=0,m=P,reverse=False):
    b.poly(q,[tuple(reversed(range(len(q)))) if reverse else tuple(range(len(q)))],m,t,emit=e,orient=False)

def face(b,x,y,z,w,h,t,e=0,r=0):
    patch(b,[(x+u,y+v,z) for u,v in (rr(w,h,r,1) if r else [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)])],t,e)

def line(b,q,z,r,t,e=1.8,flat=False,loop=False,rounding=False):
    # Mitered sign tubing. A raised prismatic ridge on a continuous footprint.
    p=np.array(q,float)
    if np.linalg.norm(p[0]-p[-1])<.0001: loop=True;p=p[:-1]
    d=norm(np.roll(p,-1,axis=0)-p)
    if not loop:d[-1]=d[-2]
    f=np.roll(d,1,axis=0)
    if not loop:f[0]=d[0]
    u=norm(d+f);u=np.stack([-u[:,1],u[:,0]],1)*r/np.maximum(.55,np.sum(u*d,axis=1))[:,None]
    V=[]
    if rounding and not flat:
        seg=5
        for a,v in zip(p,u):
            for j in range(seg):
                q=j*2*pi/seg
                V.append((*(a+v*cos(q)),z+r*(.37+sin(q))))
        fs=[]
        for i in range(len(p)-1+int(loop)):
            for j in range(seg):
                a=i*seg+j;c=i*seg+(j+1)%seg
                fs.append((a,(a+seg)%len(V),(c+seg)%len(V),c))
        if not loop:fs.extend([tuple(range(seg)),tuple(reversed(range(len(V)-seg,len(V))))])
        b.poly(V,[q[::-1] for q in fs],P,t,emit=e,orient=False)
        return
    for a,v in zip(p,u):
        V.extend([(*(a-v),z),(*(a+v),z)])
        if not flat:V.append((*a,z+r*.95))
    k=2 if flat else 3;fs=[]
    for i in range(len(p)-1+int(loop)):
        a=i*k;c=(a+k)%len(V)
        if flat:fs.append((a,c,c+1,a+1))
        else:fs.extend([(a,c,c+2,a+2),(a+2,c+2,c+1,a+1),(a+1,c+1,c,a)])
    b.poly(V,fs,P,t,emit=e,orient=False)

# Quayside script written on a 2-by-2 grid
script=[
 [[(-1,.6),(0,1),(1,.6),(0,0),(-1,.6)],[(0,0),(0,-1),(.8,-.7)]],
 [[(-.8,1),(-.8,-.8),(.8,0),(.8,.9)],[(0,.6),(0,-.1)]],
 [[(-1,.4),(.7,1),(.7,-.5),(0,-1),(-.8,-.4),(.2,0)]],
 [[(-.9,1),(.9,.6),(-.9,-.6),(.9,-1)],[(0,1),(0,-1)]],
 [[(-.9,-1),(-.9,.5),(0,1),(.9,.5),(.9,-1)],[(-.9,-.3),(.9,.2)]]]
def glyph(b,i,x,y,z,s,t,e=0):
    for q in script[i%5]:line(b,[(x+s*a*.8,y+s*f) for a,f in q],z,s*.125,t,e,True)

def oval(b,p,r,t,e=0,n=12,m=P):
    b.loft([((p[0],p[1]+r[1]*sin(a),p[2]),r[0]*cos(a),r[2]*cos(a)) for a in np.linspace(-1.46,1.46,6)],m,t,n,emit=e)

def finish(b,name,ao):
    print(name,{q:sum(len(d['p']) for ds in getattr(b,q).values() for d in ds) for q in ('k','detv','farv')},flush=True)
    b.save('ck_'+name,ao,20)

def mascot(b,far):
    # Frilled salamander, mouth and paws ahead of the broth
    if far:
        plate(b,(0,.8,0),1.67,1.18,.64,.48,rose,.28,1)
    else:
        oval(b,(0,.82,0),(.87,.68,.6),red,.14,12)
        oval(b,(0,.91,.19),(.84,.61,.53),'fb5469',.33,12)
        oval(b,(0,.76,.48),(.64,.355,.29),'ffaf77',.24)
    for s in both:
        with b.at(k=(s,1,1)):
            for i in range(3):
                a=(i-1)*.62
                q=[(.53,.88,.03),(.86,.88+a*.33,.06),(1.12-.23*abs(a),.89+a*.75,.09),(1.33-.39*abs(a),.99+.91*a,.14)]
                sweep(b,q,[.08,.165,.125,.016],pink,.74,3 if far else 6)
                if not far:sweep(b,[(x,y,z+.11) for x,y,z in q[1:]],.026,'ffa8bf',2.2,5)
            if far:
                rod(b,(.34,1,.29),(.34,1,.37),.15,ink)
                line(b,arc(.34,1,.146,n=8),.38,.028,ice,2,True)
                rod(b,(.03*s,.42,.89),(1.26*s,1.28+.14*s,.72),.042,sun,1.1,4,P)
                if s>0:line(b,[(0,.75),(.05,.55),(.02,.32)],.77,.075,sun,1.4,True)
            else:
                oval(b,(.365,1,.64),(.17,.215,.105),ink,n=9)
                line(b,arc(.365,1,.146,.188),.7,.027,ice,2.3)
                face(b,.329,1.065,.748,.076,.091,ivory,1.7,.026)
                for j in range(3):
                    x=.46+j*.061
                    line(b,[(x,.775),(x+.035,.85)],.689-j*.046,.017,rose,1.6)
                sweep(b,[(0,.69,.758),(.079,.648,.77),(.16,.724,.747)],.021,ink)
    if not far:
        for x in [-.05,.014,.078]:
            sweep(b,[(x,.68,.762),(x-.04,.58,.84),(x+.05,.41,.85),(x+.04,.324,.77)],.021,sun,2,n=5,cap=False)
        for j in range(2):
            rod(b,(.04,.44+j*.05,.9),(1.36,1.15+j*.3,.76),.032,brass,.48,6,P,r2=.052)
    turn(b,(0,0,.55),[(.35,-.18),(.52,-.08),(.73,.19),(.74,.33)],teal,10 if far else 18,.17)
    turn(b,(0,0,.55),[(.75,.24),(.76,.322)],ice,10 if far else 18,1.8,cap=False)
    if not far:
        turn(b,(0,0,.55),[(.49,-.102),(.525,-.074)],sun,18,1.8,cap=False)
        for s in both:
            oval(b,(.72*s,.37,.78),(.205,.148,.19),'ff8b66',.62,8)
        for i in range(7):
            a=(i-3)*.32
            with b.at((.662*sin(a),.083,.55+.662*cos(a)),(34,a*180/pi,0)):glyph(b,i,0,0,.012,.097,sun,1.8)
        for x in [-.235,0,.235]:
            sweep(b,[(x,1.455,.18),(x-.07,1.63,.23),(x+.047,1.8,.17),(x+.023,1.94,.2)],[.028,.045,.03,.006],cream,1.65)

def noodle():
    b=B(8)
    for far in (False,True):
        with b.far() if far else b.at():
            box(b,(0,.083,-.3),(4.07,.166,2.06),coal,0 if far else .052)
            box(b,(0,1.36,-1.2),(3.93,2.44,.15),teal,m=W)
            box(b,(0,.534,.4),(3.98,.94,.56),red,0 if far else .042)
            box(b,(0,1.043,.504),(4.12,.127,.85),'ffbe79',0 if far else .038,m=W)
            box(b,(0,.956,.907),(3.94,.041,.047),peach,e=1)
            for s in both:
                for z in [.64,-1.18]:
                    box(b,(1.92*s,1.31,z),(.158,2.62,.159),coal,0,m=M)
                box(b,(1.92*s,.52,-.48),(.14,.91,1.37),teal)
            # roof with kicked-up corners
            for ya,yb,w,d,t,e in [(2.5,2.71,2.23,1.39,red,0),(2.707,2.764,2.25,1.41,peach,1.12),(2.763,3,2.23,1.39,coal,0)]:
                X=[-1,-.72,0,.72,1]
                V=[(x*w*(1-.072*j*(ya>2.75)),y+.205*x**4,z*(d-.1*j*(ya>2.75))-.07) for x in X for j,y in enumerate([ya,yb]) for z in both]
                fs=[]
                for i in range(0,16,4):
                    for u,v in [(0,1),(1,3),(3,2),(2,0)]:fs.append((i+u,i+4+u,i+4+v,i+v))
                b.poly(V,fs+[(0,1,3,2),(16,18,19,17)],P,t,emit=e,orient=False)
            box(b,(0,3.065,-.234),(1.21,.18,1.21),ink)
            with b.at((0,3.19,-.29)):mascot(b,far)
            for i in range(5):
                x=(i-2)*.54;y=2.48+.04*abs(i-2)
                with b.at((x,y,.995),(-7-i%3*4,0,(i-2)*1.4)):
                    box(b,(0,-.241,0),(.525,.51,.034),blue,m=F)
                    if not far:glyph(b,i,0,-.25,.022,.158,cream,.36)
                    if not far:face(b,0,-.45,.019,.523,.02,sea,.3)
            for s in both:
                for j in range(2):
                    x=s*(1.607+.394*j);y=2.06+.205*j
                    with b.at((x,y,1.074),k=1-.21*j):
                        rod(b,(0,.29,0),(0,.71,0),.024,ink,n=4,cap=False)
                        turn(b,(0,0,0),[(.126,-.316),(.212,-.19),(.216,.172),(.128,.32)],'ff542e' if not j else sun,5 if far else 10,.94)
                        if not far:
                            for h in both:
                                rod(b,(0,h*.295,0),(0,h*.36,0),.147,ink,n=8,cap=False)
                                for dy,r in [(.182,.217),(.244,.179)]:turn(b,(0,h*dy,0),[(r,-.011),(r,.011)],red,10,.24,cap=False)
                            glyph(b,2,0,0,.221,.137,ink)
                            b.mark('warm',(0,-.25,.06))
            for x in [-1.39,-.47,.47,1.39]:
                c=(x,0,1.319)
                if far:
                    rod(b,c,(x,.69,c[2]),.088,iron,n=5,cap=False)
                    rod(b,(x,.64,c[2]),(x,.775,c[2]),.24,red,n=6)
                    continue
                turn(b,c,[(.224,0),(.22,.052),(.072,.14),(.064,.61),(.209,.65)],iron,8,m=M,cap=False)
                turn(b,c,[(.22,.64),(.246,.682),(.235,.756),(.201,.775)],red,10,m='leather')
                if not far:
                    turn(b,c,[(.221,.635),(.23,.66)],ice,10,1.42,cap=False)
                    turn(b,c,[(.075,.177),(.076,.268)],brass,8,m=M,cap=False)
                    b.colbox((x,.38,c[2]),(.4,.76,.4))
    b.colbox((0,.536,.446),(4,1.072,.767))
    b.colbox((0,1.27,-1.2),(4,2.54,.16))
    b.colbox((0,2.78,0),(4.4,.54,2.7))
    for s in both:
        b.colbox((1.92*s,.5,-.46),(.17,1,1.45))
        b.colbox((1.92*s,1.74,.64),(.17,1.55,.17))
        for z in [.64,-1.18]:
            for y in [.18,.89,2.31]:box(b,(1.92*s,y,z),(.185,.15,.19),brass,0,m=M)
        with b.at((s*2.012,.58,-.505),(0,90*s,0)):
            for i in range(7):face(b,(i-3)*.185,0,0,.157,.62,blue)
        rod(b,(1.93*s,2.41,-1.1),(1.93*s,2.41,.64),.05,brass)
        for j in range(3):
            with b.at((1.93*s,2.12,.341-.395*j),(0,90*s,0)):
                box(b,(0,0,0),(.365,.598,.036),red,m=F)
                glyph(b,j,0,0,.02,.125,cream,.27)
        sweep(b,[(s*1.95,.22,.72),(s*1.95,.22,1),(s*1.84,.22,1),(0,.22,1)],.035,brass,m=M,cap=False)
    for i in range(15):
        x=(i-7)*.237
        box(b,(x,.534,.695),(.215,.688,.036),'d65134' if i%2 else 'a72635',m=W)
        if not i%2: glyph(b,i,x,.69,.718,.08,sun,.3)
    # Neon side returns and steel cradle for the bowl
    turn(b,(0,2.995,.245),[(.49,0),(.46,.072),(.39,.109)],brass,14,m=M)
    for s in both:
        with b.at((s*2.247,2.649,-.07),(0,s*90,0)):
            line(b,[(-1.18,0),(-.59,0),(-.44,.086),(-.29,0),(-.145,.086),(0,0),(.15,.086),(.29,0),(.44,.086),(.59,0),(1.18,0)],.008,.029,ice)
        for x in [1.92*s]:
            box(b,(x,1.515,.722),(.048,.81,.02),peach,e=1)
        for i in range(4):
            box(b,(s*(1.45+i*.154),3.048+.043*i,-.24),(.091,.142,1.83),iron,m=M)
    # Preparation wall and lit ceramic tiles
    box(b,(0,.64,-.857),(3.7,.948,.5),iron,.025,m=M)
    box(b,(0,1.538,-1.11),(3.68,.83,.05),'53c9af',e=.17,m='tile')
    box(b,(0,1.94,-.919),(3.73,.074,.418),brass,m=W)
    box(b,(0,1.878,-.78),(3.6,.038,.041),cream,e=1.1)
    box(b,(0,2.47,.372),(3.72,.07,.167),sun,e=1.1)
    for j in range(9):
        x=(j-4)*.383
        with b.at((x,1.115,-.82),k=.68+b.r.random()*.51):
            turn(b,(0,0,0),[(.091,0),(.091,.218),(.043,.26),(.043,.335)],[red,cream,teal,peach][j%4],6)
            face(b,0,.15,.093,.099,.107,ivory)
    for s in both:
        rod(b,(1.487*s,2.396,.168),(1.487*s,2.679,.168),.033,brass,n=6)
    rod(b,(-1.54,2.416,.168),(1.54,2.416,.168),.027,brass)
    for i in range(5):
        x=(i-2)*.592
        rod(b,(x,2.42,.168),(x,1.89,.168),.014,steel,n=4,cap=False)
        turn(b,(x,1.816,.168),[(.18,-.084),(.187,-.046),(.116,.081),(.08,.091)],ivory,8,.23)
        turn(b,(x,1.816,.168),[(.19,-.085),(.19,-.059)],blue,8,cap=False)
    for j in range(2):
        with b.at((-.91+j*.62,1.109,.357),k=1-j*.23):
            turn(b,(0,0,0),[(.23,0),(.26,.04),(.267,.295),(.28,.312)],steel,14,m=M,cap=False)
            turn(b,(0,0,0),[(.284,.296),(.284,.335)],ink,14,cap=False)
            rod(b,(0,.28,0),(0,.314,0),.266,peach,.42,14,P)
            for s in both:
                box(b,(s*.308,.23,0),(.115,.057,.127),coal)
                with b.detail():
                    sweep(b,[(s*.11,.318,0),(s*.054,.445,0),(s*.14,.57,.02),(s*.064,.726,0),(s*.091,.832,0)],[.022,.035,.027,.019,.004],'ffefd7',.53,4,cap=False)
    for j,x in enumerate([-1.54,.416,.971,1.52]):
        turn(b,(x,1.107,.685),[(.082,0),(.139,.09),(.149,.149)],cream,10)
        turn(b,(x,1.107,.685),[(.15,.123),(.154,.15)],blue,10,cap=False)
        rod(b,(x,1.24,.685),(x,1.261,.685),.129,peach,.17,10,P)
        with b.detail():
            for i in range(2):rod(b,(x-.04,1.249,.7+i*.038),(x+.167,1.378,.696+i*.038),.01,red,n=4)
    # service side
    with b.at((0,0,-1.283),(0,180,0)):
        box(b,(0,1.31,.039),(3.667,2.28,.067),blue,m='corrugated')
        plate(b,(-.863,1.52,.12),1.485,1.366,.12,.145,coal)
        for i in range(8):box(b,(-.863,1.1+i*.126,.2),(1.288,.04,.115),iron)
        with b.detail():
            for i in range(4):
                face(b,.444+.172*i,.621,.21,.083,.093,ice if i!=2 else rose,1.1)
        for i in range(4):glyph(b,i,.339+.38*i,1.858,.084,.151,ice,.74)
        for i in range(2):box(b,(.964,.623+.38*i,.129),(1.36,.314,.15),teal,.0)
    finish(b,'noodle',.62)





def hull(b,rings,t,r=.34,n=3,e=0,m=P):
    # horizontal decks, with individually fitted radii for the corners
    assert all(min(q[1:3])>=2*r for q in rings)
    V=[];fs=[];k=(n+1)*4
    for i,(y,w,d,*other) in enumerate(rings):
        V.extend((x,y,z) for x,z in rr(w,d,other[0] if other else r,n))
        if i:
            for j in range(k):
                a=(i-1)*k+j;c=(i-1)*k+(j+1)%k
                fs.append((a,a+k,c+k,c))
    b.poly(V,fs+[tuple(range(k)),tuple(reversed(range(len(V)-k,len(V))))],m,t,emit=e,orient=False)

def tram():
    b=B()
    jade='16888b';mint='92e5ce'
    for far in (True,False):
        with b.far() if far else b.at():
            hull(b,[(0,2.37,12.29),(.32,2.73,12.81)],ink,.77,1 if far else 4)
            hull(b,[(.296,2.69,12.78),(.49,2.91,13)],jade,.92,1 if far else 5)
            hull(b,[(2.69,2.92,12.88),(2.99,2.83,12.68),(3.19,2.48,12.24)],cream,.91,1 if far else 4)
            hull(b,[(3.184,2.448,12.19),(3.25,2.21,11.9)],jade,.75,1 if far else 3)
            if far:
                hull(b,[(.49,2.88,12.9),(1.19,2.91,13)],jade,.9,2)
                hull(b,[(1.19,2.84,12.86),(2.69,2.78,12.74)],'eda66a',.9,2,.71)
            for s in both:
                with b.at((0,0,0),(0,90*s,0)):
                    for x,w in [(0,5.2),(-4.9,1.4),(4.9,1.4)]:
                        if not far:
                            box(b,(x,.846,1.389),(w,.716,.13),jade)
                            box(b,(x,1.118,1.396),(w,.168,.144),cream)
                            box(b,(x,1.241,1.37),(w,.089,.159),ink)
                            b.colbox((x,1.578,1.38),(w,2.22,.148))
                        box(b,(x,.639,1.461),(w,.048,.02),ice,e=1.34)
                    for x in [-4.18,-2.62,-1.01,1.01,2.62,4.18]:
                        box(b,(x,1.59,1.394),(.143,2.223,.144),ink)
                    for x in (-3.4,3.4):
                        if s<0 or far:
                            if s<0 and not far:b.colbox((x,1.59,1.34),(1.556,2.222,.135))
                            box(b,(x,1.59,1.39),(1.43,2.208,.123),ink)
                            for j in both:
                                plate(b,(x+j*.343,1.602,1.457),.653,2.135,.028,.079,peach,n=1)
                                face(b,x+j*.343,1.888,1.475,.489,1.26,coal if far else teal,.29,.09)
                        else:
                            box(b,(x,2.597,1.392),(1.46,.204,.142),coal)
                            for j in both:
                                line(b,[(x+.239*j,2.523),(x+.373*j,2.589),(x+.239*j,2.655)],1.473,.028,ice)
                            box(b,(x,.438,1.568),(1.48,.038,.028),ice,e=1.23)
                            box(b,(x,.462,1.45),(1.53,.073,.237),brass)
                            for j in both:
                                box(b,(x+j*.771,1.59,1.472),(.101,2.222,.089),peach,.02)
                                box(b,(x+j*.767,1.64,1.523),(.042,1.47,.023),sun,e=1.12)
                            b.mark('warm',(x,2.47,1.058))
                    box(b,(0,2.772,1.457),(10.97,.063,.027),sun,e=1.05)
            if far:
                for j in both:
                    with b.at(r=(0,90-90*j,0)):
                        plate(b,(0,.817,6.494),1.723,.422,.076,.143,coal,n=1)
                        for x in [-.596,.596]:face(b,x,.824,6.539,.362,.205,ice if j>0 else rose,1.4)
                continue
            for s in both:
                with b.at(r=(0,90*s,0)):
                    # Gaskets in the upper window corners
                    for x,w in [(-4.9,1.29),(-1.815,1.485),(0,1.898),(1.815,1.485),(4.9,1.29)]:
                        for j in both:
                            with b.at((x+j*w/2,1.982,1.388),k=(-j,1,1)):
                                for h in both:
                                    with b.at(k=(1,h,1)):
                                        b.extr([(-.048,.396),(.043,.581),(.29,.709),(-.048,.709)],.126,P,ink)
                        box(b,(x,2.621,1.384),(w,.151,.146),ink)
                        box(b,(x,2.407,1.369),(w,.252,.052),'67b9c6',e=.42)
                        box(b,(x,2.278,1.367),(w,.057,.089),ink)
                        box(b,(x,2.254,1.378),(w,.029,.104),cream,e=.96)
                        with b.detail():
                            for i in range(2):line(b,[(x+.121*i-.19,2.306),(x+.121*i+.004,2.519)],1.398,.022 if i else .053,ice,.6,True)
                    # Livery, louvers, route display
                    for x in [-4.91,4.91]:
                        for i in range(6):face(b,x-.425+i*.176,.841,1.458,.101,.237,coal)
                    plate(b,(0,2.893,1.462),2.08,.391,.091,.13,ink)
                    for i in range(5):glyph(b,i,(-2+i)*.304,2.877,1.516,.137,sun,1.76)
                    for j in both:
                        line(b,[(j*.13,.78),(j*.33,.932),(j*.64,.932),(j*.815,.78),(j*2.52,.78)],1.46,.037,mint,.33,True)
                with b.at(r=(0,0 if s>0 else 180,0)):
                    # Rounded end caps and curved panoramic windscreen
                    for y0,y1,t,w,d in [(.49,1.048,jade,2.92,1.966),(1.048,1.201,cream,2.925,1.97),(1.201,1.279,ink,2.89,1.937),(2.521,2.695,ink,2.88,1.78)]:
                        with b.at((0,0,5.516)):
                            hull(b,[(y0,w,d),(y1,w,d)],t,.874,4)
                    plate(b,(0,.828,6.494),1.802,.472,.08,.211,ink,n=3)
                    for j in both:
                        plate(b,(j*.603,.821,6.54),.418,.211,.035,.095,ice if s>0 else rose,1.55)
                        box(b,(j*1.356,1.913,5.625),(.176,1.298,.19),ink,.031)
                        with b.at((j*.998,1.925,6.293),(-4,j*31,0)):
                            box(b,(0,0,0),(.136,1.343,.142),jade,.024)
                        box(b,(j*1.088,1.59,5.537),(.524,2.217,.13),teal)
                    glyph(b,0,0,.811,6.54,.175,sun,1)
                    plate(b,(0,2.694,6.413),1.55,.397,.096,.15,ink)
                    for j in range(4):glyph(b,j,(j-1.5)*.307,2.69,6.469,.139,ice,1.63)
                    plate(b,(0,2.427,6.348),1.986,.234,.104,.064,'5da6bd',.42,1)
                    box(b,(0,2.285,6.35),(1.99,.062,.096),ink)
                    box(b,(0,2.274,6.353),(1.922,.038,.112),cream,e=.93)
                    box(b,(0,.277,6.391),(1.368,.129,.153),coal,.046)
                    for j in both:
                        box(b,(j*.454,.314,6.478),(.373,.038,.029),peach,e=1.11)
                        with b.at((j*.397,1.393,5.823),(-21,0,0)):
                            plate(b,(0,0,0),.648,.277,.109,.063,coal)
                            face(b,0,0,.056,.531,.183,teal,.76)
                            for i in range(4):face(b,-.19+.075*i,.02,.057,.045,.097-i*.016,ice,1.54)
                    box(b,(0,1.244,5.89),(1.768,.189,.62),iron,.059)
                    b.colbox((0,1.48,5.96),(2.55,2.43,1.002))
            box(b,(0,.444,0),(2.65,.096,11.29),iron)
            for s in both:
                box(b,(s*.467,.495,0),(.043,.008,10.952),peach,e=.39)
                box(b,(s*.692,2.679,0),(.188,.06,10.869),cream,e=.97)
                rod(b,(s*.703,2.438,-5.36),(s*.703,2.438,5.36),.036,brass)
                for z in [-5.224,-2.44,0,2.44,5.224]:
                    rod(b,(s*.703,.489,z),(s*.703,2.7,z),.036,peach,.219)
                for z in [-4.862,0,4.862]:
                    w=4.49 if not z else 1.11
                    b.colbox((s*1.08,.735,z),(.54,.494,w))
                    box(b,(s*1.08,.694,z),(.546,.421,w),coal)
                    box(b,(s*.802,.654,z),(.026,.05,w),ice,e=.73)
                    for j in range(8 if not z else 2):
                        with b.at((s*1.087,.915,z-w/2+.282+.56*j),k=(s,1,1)):
                            b.prism([(-.307,-.212),(-.245,-.267),(.226,-.267),(.226,.267),(-.245,.267),(-.307,.212)],-.045,.068,'leather',red)
                            with b.at((.165,.254,0),(0,90,-7)):
                                plate(b,(0,0,0),.524,.494,.119,.116,rose,.088,1,'leather')
                                face(b,0,.147,-.064,.372,.056,peach,.35)
                with b.detail():
                    for z in [-3.94,-3.46,-2.94,-1.4,1.4,2.94,3.46,3.94]:
                        sweep(b,[(s*.7,2.44,z),(s*.7,2.166,z-.095),(s*.7,2.166,z+.095),(s*.7,2.44,z)],.022,peach,.16,4,cap=False)
            for z in [-3.67,3.67]:
                box(b,(0,3.367,z),(1.59,.272,2.834),iron,.127,m=M)
                for j in range(9):
                    box(b,(0,3.509,z+(j-4)*.241),(1.311,.053,.111),coal)
            for s in both:
                rod(b,(s*.507,3.293,-2.29),(s*.507,3.293,2.29),.066,brass)
    b.colbox((0,.243,0),(2.863,.49,11.14))
    b.colbox((0,2.952,0),(2.844,.54,12.827))
    finish(b,'tram',1.17)



def courier():
    b=B()
    mango='ff9d22'
    # Keel, pitch forks and a two-segment saddle
    for far in (True,False):
        with b.far() if far else b.at():
            with b.at(r=(0,90,0)):
                b.extr([(-.96,.387),(-.77,.262),(.48,.233),(.927,.477),(.836,.648),(-.397,.72)],.324,M,coal)
                b.extr([(-1.118,.612),(-.911,.519),(-.266, .647),(-.107,.832),(-.393,1.042),(-.806,.939)],.414,P,mango)
                b.extr([(-.193,.743),(.083,.609),(.812,.607),(.992,.798),(.324,.851),(-.13,.836)],.389,P,teal)
            box(b,(0,.844,-.174),(.354,.108,.559),ink,0 if far else .048,m='leather')
            box(b,(0,1.058,-.776),(.767,.529,.686),mango,0 if far else .047)
            if far:
                box(b,(0,1.409,-.76),(.429,.192,.466),cream)
                box(b,(0,1.033,.27),(.861,.056,.067),iron)
                box(b,(0,.974,.27),(.13,.146,.131),coal)
            box(b,(0,1.263,-.776),(.796,.073,.712),coal)
            if not far:
                plate(b,(0,.69,1.041),.392,.193,.124,.082,ink)
                with b.detail():
                    for j in range(3):face(b,0,.684+j*.022,1.145,.286,.009,teal,.34)
            plate(b,(0,.706,1.099),.326,.12,.085,.057,ice,1.7,1)
            for end in both:
                c=(0,0,end*.766)
                turn(b,c,[(.252,.132),(.359,.204),(.363,.286),(.277,.377)],iron,7 if far else 14,m=M)
                turn(b,c,[(.319,.166),(.367,.214)],ice,7 if far else 14,1.82,cap=False)
                if not far:
                    turn(b,c,[(.232,.124),(.206,.117),(.154,.167),(.153,.213)],ice,14,1.55,cap=False)
                    turn(b,c,[(.375,.225),(.386,.32),(.344,.393),(.241,.412)],teal,14)
                    for s in both:
                        with b.at((s*.334,.353,end*.741),(0,s*90,0)):
                            b.extr([(-.262,-.08),(.211,-.08),(.272,-.016),(.223,.047),(-.201,.114),(-.262,.059)],.121,P,cream)
                            line(b,[(-.214,.047),(.024,.022),(.212,.022)],.064,.018,peach)
            if far:continue
            for s in both:
                with b.at((.209*s,0,0),(0,90*s,0)):
                    with b.at(k=(s,1,1)):
                        b.extr([(-1.09,.69),(-.94,.52),(-.425,.426),(-.22,.554),(-.473,.922),(-.843,.878)],.089,P,cream)
                        line(b,[(-1.019,.677),(-.9,.589),(-.47,.507),(-.365,.549)],.049,.022,rose,.78,True)
                        for i in range(3):line(b,[(-.77+i*.094,.761),(-.718+i*.094,.656)],.049,.022,ink,0,True)
                        plate(b,(.373,.558,.048),.661,.223,.104,.092,ink)
                        for i in range(4):face(b,.193+i*.118,.559,.104,.077,.118,ice if i<3 else iron,1.1 if i<3 else 0)
                        box(b,(.061,.386,.04),(.345,.047,.189),iron,.02)
                rod(b,(.114*s,.534,-.23),(.25*s,.769,-.773),.042,brass)
                rod(b,(s*.21,.68,-1.006),(s*.21,.685,-1.109),.064,rose,1.6)
                sweep(b,[(0,.962,.35),(s*.191,1.074,.328),(s*.295,1.077,.255),(s*.443,1.077,.255)],.029,steel,m=M)
                rod(b,(s*.291,1.077,.255),(s*.466,1.077,.255),.044,coal)
                sweep(b,[(s*.259,1.082,.283),(s*.314,1.208,.366),(s*.391,1.237,.351)],.016,iron,n=5,m=M)
                with b.at((s*.398,1.239,.356),(0,-s*23,-s*11)):
                    plate(b,(0,0,0),.171,.101,.062,.047,mango)
                    with b.at(r=(0,180,0)):face(b,0,0,.033,.139,.081,steel,.2,.039)
                with b.detail():
                    for z in [-.091,-.18,-.269,-.358]:
                        box(b,(s*.114,.896,z),(.108,.009,.016),iron)
                    for j in both:
                        rod(b,(s*.383,.331,j*.769),(s*.412,.331,j*.769),.042,iron,n=6)
                box(b,(s*.249,1.069,-.78),(.068,.573,.722),teal,e=.17)
                box(b,(s*.249,1.095,-1.147),(.086,.125,.026),steel)
                with b.at((s*.386,1.055,-.786),(0,s*90,0)):
                    face(b,0,0,0,.459,.248,teal,0,.054)
                    for j in both:
                        line(b,[(j*.155,.072),(j*.234,0),(j*.155,-.072)],.006,.021,ice,1,True)
                    glyph(b,0,0,0,.006,.096,cream,.46)
            with b.at((0,1.053,.636),(-38,0,0)):
                plate(b,(0,0,0),.369,.272,.069,.093,blue,.088)
                face(b,0,0,.036,.241,.021,ice,1.2)
            with b.at((0,1.064,.32),(46,0,0)):
                plate(b,(0,0,0),.227,.123,.08,.05,ink)
                face(b,0,0,- .044,.172,.068,ice,1)
            box(b,(0,.766,-.789),(.777,.083,.649),iron,.029)
            with b.at((0,1.424,-.761),(0,-5,0)):
                box(b,(0,0,0),(.406,.191,.471),cream,.024)
                box(b,(0,0,0),(.087,.197,.478),red)
                box(b,(0,-.03,0),(.429,.261,.055),teal)
            face(b,0,.752,1.146,.134,.03,ivory,1.6)
            with b.at((0,1.069,-1.122),(0,180,0)):
                face(b,0,0,0,.347,.194,cream)
                for i in range(9):face(b,-.131+i*.031,0,.004,.007+i%3*.006,.142,ink)
    b.colbox((0,.597,0),(.569,.816,2.032))
    b.colbox((0,1.122,-.771),(.763,.54,.655))
    finish(b,'courier',.33)



def sweeper(assembled=False):
    b=B()
    # Barrel of the dust collector and sprung bumper
    with b.at((0,0,-.116)):
        hull(b,[(0,.88,.923),(.116,1.044,1.06),(.413,1.052,1.113)],ink,.324)
        hull(b,[(.239,1.158,1.281),(.326,1.22,1.298),(.404,1.172,1.253)],teal,.39)
        hull(b,[(.397,1.068,1.187),(.703,1.065,1.151),(.926,.86,1.013)],cream,.349)
        hull(b,[(.921,.864,1.028),(.974,.84,.994)],rose,.349,e=.42)
        rod(b,(0,.951,0),(0,1.13,0),.28,iron,n=10)
        hull(b,[(1,.833,.828),(1.126,1.023,1.042),(1.382,1.003,1.012),(1.506,.803,.814),(1.54,.632,.686)],'ff7039',.312,3)
    for s in both:
        sweep(b,[(s*.292,.375,.231),(s*.416,.287,.454),(s*.416,.138,.552)],.073,steel,n=8,m=M)
        b.mark('brush',(s*.416,.116,.552))
        with b.at((s*.475,1.242,-.121),(0,s*90,0)):
            rod(b,(0,0,0),(0,0,.088),.171,ink,n=10)
            rod(b,(0,0,.088),(0,0,.104),.129,ice,.82,10)
            rod(b,(0,0,.104),(0,0,.118),.091,teal,n=8)
        for j in range(3):
            with b.at((s*.523,.585,-.287+j*.126),(0,s*90,0)):
                line(b,[(-.048,-.09),(.025,.085)],.012,.027,ink,0,True)
        rod(b,(s*.42,.317,-.638),(s*.42,.317,-.735),.057,rose,1)
    # Monocular lamp and visor
    with b.at((0,1.249,.323),(-7,0,0)):
        plate(b,(0,0,0),.819,.494,.206,.21,coal,n=4)
        rod(b,(0,0,.077),(0,0,.163),.225,teal,n=16)
        rod(b,(0,0,.155),(0,0,.186),.191,ice,1.47,16,P)
        rod(b,(.011,.007,.18),(.011,.007,.196),.128,blue,n=14)
        rod(b,(-.018,.035,.192),(-.018,.035,.202),.081,ink,n=12)
        rod(b,(-.056,.061,.197),(-.056,.061,.211),.04,ivory,1.2)
        for s in both:
            for j in range(2):line(b,[(s*(.265+j*.049),-.088),(s*(.286+j*.049),-.024)],.105,.013,pink)
        with b.at((0,.227,.096),(6,0,0)):box(b,(0,0,0),(.842,.078,.344),cream,.037)
    plate(b,(0,.655,.443),.56,.243,.063,.107,teal)
    line(b,[(-.179,.68),(-.126,.625),(-.056,.604),(.056,.604),(.126,.625),(.179,.68)],.479,.019,ice)
    with b.at((0,.612,-.694),(0,180,0)):
        plate(b,(0,0,0),.634,.327,.105,.047,teal)
        for i in range(3):face(b,0,i*.07-.069,.056,.46,.037,ink)
    rod(b,(0,1.527,-.287),(0,1.606,-.287),.118,sun,1)
    with b.at((0,1.253,-.63),(0,180,0)):
        plate(b,(0,0,0),.553,.178,.043,.073,coal)
        for i in range(5):face(b,(i-2)*.086,0,.023,.056,.096,ice if i<4 else iron,1 if i<4 else 0)
    for s in both:
        rod(b,(s*.416,.161,.552),(s*.416,.231,.552),.11,brass,n=10)
        with b.at((s*.528,.635,.127),(0,s*90,0)):
            glyph(b,0,0,0,.009,.069,teal)
        if assembled:
            with b.at((s*.416,.116,.552)):brush(b)
    with b.at((0,0,-.116)):
        hull(b,[(.308,1.218,1.305),(.343,1.224,1.309)],sea,.389,3,.57)
    with b.detail():
        for s in both:
            for j in range(2):
                rod(b,(s*.389,.551+j*.191,-.475),(s*.389,.551+j*.191,-.532),.027,brass,n=6)
    b.colbox((0,.74,-.089),(1.054,1.48,1.14))
    finish(b,'pair' if assembled else 'sweeper',.221)

def pair():sweeper(True)

def brush(parent=None):
    b=parent or B()
    turn(b,(0,0,0),[(.316,-.112),(.244,-.014),(.209,.038)],blue,14,.11)
    turn(b,(0,0,0),[(.248,-.011),(.253,.036),(.186,.074),(.087,.085)],teal,12)
    for i in range(10):
        with b.at(r=(0,36*i,0)):
            patch(b,[(-.009,-.115,.333),(.095,-.115,.327),(.033,-.006,.262),(-.05,-.006,.255)],sea)
            patch(b,[(-.026,.04,.255),(.039,.04,.253),(.034,.076,.187),(-.028,.076,.191)],sun,.74)
    if not parent:finish(b,'brush',.046)




def kiosk():
    b=B(406)
    plum='602452';leaf='45b881'
    for far in (False,True):
        with b.far() if far else b.at():
            n=12 if far else 24
            turn(b,(0,0,0),[(1.19,0),(1.214,.163),(1.116,.234),(1.105,.954)],teal,n)
            turn(b,(0,0,0),[(1.21,.904),(1.234,1.003),(1.186,1.052)],cream,n)
            turn(b,(0,0,0),[(1.433,2.286),(1.493,2.441),(1.456,2.51),(.675,2.809),(.58,2.883)],plum,n)
            turn(b,(0,0,0),[(1.492,2.392),(1.505,2.472)],pink,n,1.4,cap=False)
            turn(b,(0,0,0),[(.592,2.778),(.561,2.951),(.385,3.047)],sun,n,1.1)
            for i in range(5):
                with b.at(r=(0,72*i+36,0)):
                    box(b,(0,1.66,.971),(.103,1.318,.119),brass,m=M)
                    if not far:box(b,(0,1.676,.902),(.044,1.237,.028),cream,e=.93)
            if far:
                for s in both:
                    rod(b,(s*.881,.076,.873),(s*.881,1.047,.873),.198,rose,.23,5,P,r2=.332)
                for i in range(6):
                    with b.at(r=(0,60*i,0)):
                        b.loft([((0,2.936,.456),.184,.119),((0,3.368,.593),.032,.031)],P,pink,4,emit=.93)
                continue
            for i in range(12):
                with b.at(r=(0,i*30,0)):
                    w=pi/12
                    # Gores and scalloped marquee
                    patch(b,[(s*r*sin(w),y,r*cos(w)) for s,y,r in [(-1,2.51,1.535),(1,2.51,1.535),(1,2.825,.706),(-1,2.825,.706)]],rose if i%2 else 'df89aa',.18,F)

                    with b.at((0,2.362,1.429)):
                        b.extr([(-.373,.018),(-.341,-.116),(-.159,-.23),(.159,-.23),(.341,-.116),(.373,.018)],.087,F,red if i%2 else plum)
                        glyph(b,i,0,-.104,.047,.093,cream,1.22)
                    if i%2==0:
                        b.loft([((0,2.85,.337),.089,.096),((0,3.164,.513),.183,.095),((0,3.299,.58),.098,.057),((0,3.39,.603),.009,.009)],P,pink,6,emit=.93)
                    face(b,0,.51,1.111,.487,.553,coal,0,.065)
                    face(b,0,.51,1.115,.408,.479,teal,0,.061)
            turn(b,(0,0,0),[(1.187,.857),(1.188,.91)],ice,24,1.18,cap=False)
            for y in [1.24,1.61,1.979]:
                box(b,(0,y,-.67),(1.271,.06,.373),brass)
                for i in range(5):
                    with b.at((.226*(i-2),y+.175,-.657),(-11,0,0)):
                        box(b,(0,0,0),(.207,.281,.093),[sun,teal,pink,cream,blue][(i+int(y*10))%5])
                        face(b,0,-.029,.05,.151,.128,rose if i%2 else sea)
                        with b.detail():face(b,0,.088,.053,.176,.033,ink)
            box(b,(0,1.652,-.814),(1.17,1.211,.069),teal)
            with b.at((.217,1.169,.747),(-18,-14,0)):
                box(b,(0,0,0),(.323,.269,.205),coal,.039)
                face(b,0,.012,.106,.257,.162,sea,1,.039)
                glyph(b,2,0,.012,.11,.069,ivory,1.45)
            for i in range(3):
                box(b,(-.357,1.079+i*.051,.681),(.441,.048,.437),[peach,ivory,pink][i])
            box(b,(0,2.274,0),(1.316,.062,.615),cream,e=.95)
            for a in [0,120,-120,180]:
                with b.at(r=(0,a,0)):
                    with b.at((0,.499,1.145),(-15,0,0)):
                        box(b,(0,0,-.036),(.83,.71,.105),coal)
                        for j in both:
                            for i in range(3):
                                x=(i-1)*.255
                                box(b,(x,.165*j,.062),(.243,.319,.074),ivory)
                                with b.detail():
                                    face(b,x,.165*j+.116,.101,.215,.048,red)
                                    face(b,x-.041,.165*j,.101,.118,.141,[teal,peach,blue][(i+j)%3])
                                    glyph(b,i,x-.041,.165*j,.104,.052,cream,.34)
                                    for u in range(2):face(b,x+.066,.165*j+.039-.064*u,.102,.063,.022,ink)
                            box(b,(0,.165*j-.133,.107),(.852,.035,.041),brass)
            for a in [-80,-47,47,80,149,-149]:
                with b.at((0,0,0),(0,a,0)):
                    box(b,(0,.112,1.174),(.379,.099,.399),coal)
                    # Bouquets fan out from enamel pails
                    turn(b,(0,0,1.233),[(.149,.09),(.212,.629),(.237,.654),(.237,.7)],rose if a>0 else brass,8)
                    turn(b,(0,0,1.233),[(.219,.587),(.226,.626)],cream,8,.48,cap=False)
                    for j in range(5):
                        u=j*pi*2/5
                        x=.186*cos(u);z=1.323+.107*sin(u);h=.879+.172*b.r.random()
                        patch(b,[(0,.663,1.223),(x-.067,h,z),(x+.082,h,z)],leaf,.12,reverse=True)
                        with b.at((x,h,z),(46+27*sin(u),0,-34*cos(u))):
                            turn(b,(0,0,0),[(.046,-.12),(.134,.007),(.064,.044)],[rose,sun,'ff9bef',cream][(j+int(a))%4],5,.37,cap=False)
                            patch(b,[(.064*cos(k*2*pi/5),.044,.064*sin(k*2*pi/5)) for k in range(5)],sun,.86,reverse=True)
                        patch(b,[(x,.705,z),(x-.071,h-.066,z+.042),(x+.02,h+.092,z+.019),(x+.051,h-.042,z)],leaf,.17,reverse=True)
            for a in [0,180]:
                with b.at(r=(0,a,0)):b.mark('warm',(0,2.114,.678))
    for a in [0,60,120]:
        with b.at(r=(0,a,0)):b.colbox((0,.512,0),(1.16,1.024,2.342))
    b.colbox((0,2.492,0),(2.25,.483,2.25))
    finish(b,'kiosk',.41)

def phone():
    b=B()
    violet='6739a2'
    for far in (True,False):
        with b.far() if far else b.at():
            n=1 if far else 3
            hull(b,[(0,1.128,1.126),(.128,1.054,1.061)],coal,.21,n)
            hull(b,[(2.113,1.214,1.245),(2.348,1.189,1.22),(2.489,.906,.951)],violet,.32,n)
            hull(b,[(2.174,1.226,1.254),(2.241,1.228,1.259)],pink,.34,n,1.3)
            box(b,(0,1.102,-.444),(.91,2.104,.172),violet)
            for s in both:
                with b.at((s*.462,0,0),(0,90*s,0)):
                    with b.at(k=(s,1,1)):
                        b.extr([(-.401,.129),(.444,.129),(.456,1.309),(-.262,1.309)],.117,P,violet)
                        b.extr([(-.262,1.309),(.456,1.309),(.464,2.147),(-.518,2.147),(-.518,1.896)],.117,P,violet)
                        line(b,[(-.349,.176),(-.209,1.319),(-.458,1.91),(-.458,2.14)],.061,.03,ice,1.48,far)
                        if not far:
                            line(b,arc(.064,1.717,.222,n=14),.062,.034,pink)
                            glyph(b,0,.064,1.717,.064,.136,cream,1.58)
                            for j in range(3):
                                line(b,[(-.138,.369+j*.135),(.251,.567+j*.135)],.061,.031,'c593ed',.42,True)
            box(b,(0,1.407,-.309),(.78,1.102,.164),coal,0 if far else .044)
            face(b,.112,1.657,-.22,.423,.294,teal,.79,.042)
            if far:continue
            plate(b,(0,2.273,.632),.877,.317,.094,.148,coal)
            for i in range(3):glyph(b,i,(i-1)*.208,2.267,.686,.104,sun,1.55)
            box(b,(0,2.119,.071),(.687,.037,.69),cream,e=.87)
            box(b,(0,.978,-.182),(.863,.09,.516),pink,.033)
            # Twin ceramic receiver bells, braided cord and dial
            sweep(b,[(-.244,1.239,-.157),(-.264,1.357,-.066),(-.264,1.61,-.066),(-.244,1.727,-.157)],[.066,.049,.049,.066],peach,.17,8)
            for j in both:
                rod(b,(-.248,1.485+j*.244,-.228),(-.248,1.485+j*.244,-.114),.092,sun,.3,10,P,r2=.072)
            sweep(b,[(-.247,1.234,-.115),(-.292,1.129,.178),(-.272,.843,.224),(-.153,.733,.178),(-.081,.812,.159),(-.072,1.184,.143),(-.058,1.226,-.224)],.018,iron,n=6)
            with b.detail():
                for y in [1.353,1.385,1.417,1.449,1.481,1.513,1.545,1.577,1.609]:
                    rod(b,(-.264,y,-.066),(-.264,y+.013,-.066),.052,red,n=7,cap=False)
                for s in both:
                    box(b,(s*.394,1.523,-.219),(.021,.827,.035),peach,e=.82)
                for i in range(12):
                    face(b,.032+i%3*.079,1.401-i//3*.079,-.219,.058,.046,cream,.66,.011)
                for i in range(7):
                    h=.041+.156*sin(i*1.891)**2
                    face(b,.112+(i-3)*.049,1.657,-.211,.023,h,ice,1.63)
            rod(b,(.276,1.337,-.226),(.276,1.337,-.197),.051,rose,1.1)
            box(b,(.119,1.086,-.211),(.334,.065,.047),steel)
            with b.at((0,0,-.539),(0,180,0)):
                plate(b,(0,1.359,0),.774,1.178,.059,.151,coal)
                face(b,0,1.36,.033,.648,1.042,teal,.37,.109)
                for j in range(3):glyph(b,j,0,1.661-.264*j,.036,.113,cream,1.06)
                for s in both:line(b,[(s*.192,1.087),(s*.25,1.247),(s*.25,1.428),(s*.192,1.627)],.037,.018,ice,1.35,True)
                for j in range(4):face(b,0,.327+.074*j,.004,.541,.042,iron)
            for s in both:box(b,(s*.39,.14,.039),(.029,.035,.694),pink,e=.95)
            b.mark('warm',(0,2.015,0))
    b.colbox((0,1.069,-.336),(1,2.138,.409))
    for s in both:b.colbox((s*.46,1.12,0),(.116,2.103,.836))
    b.colbox((0,2.269,0),(1.21,.319,1.21))
    finish(b,'phone',.357)




class Marquee:
    """Cut sheet returns, wall standoffs and bent tube drawings."""
    def __init__(self,b,far,index):
        self.b=b;self.far=far
        if not far:
            for x,y,w in dict(a=[(0,1.51,1.51),(0,4,1.714)],b=[(0,1.89,2.412),(0,4.15,2.17)],c=[(-.38,1.924,1.55),(.34,3.82,1.25)],d=[(-.19,1.47,1.26),(-1.315,3.58,.418)])[index]:
                box(b,(x,y,.107),(w,.174,.214),coal,m=M)
                for s in both:box(b,(x+s*w*.38,y,.142),(.135,.283,.284),iron,m=M)
    def mount(self,x,y,r,z=.51):
        if not self.far:rod(self.b,(x,y,0),(x,y,z-.018),r,coal,n=10)
    def panel(self,q,t,z=.48,edge=ink):
        from mathutils import Vector
        from mathutils.geometry import tessellate_polygon
        if np.linalg.norm(np.subtract(q[0],q[-1]))<.001:q=q[:-1]
        if sum(a[0]*c[1]-c[0]*a[1] for a,c in zip(q,q[1:]+q[:1]))<0:q=q[::-1]
        n=len(q)
        f=tessellate_polygon([[Vector((x,y,0)) for x,y in q]])
        tris=[]
        for a,c,d in f:
            x,y=q[a];u,v=q[c];g,h=q[d]
            tris.append((a,c,d) if (u-x)*(h-y)>(g-x)*(v-y) else (a,d,c))
        b=self.b
        V=[(x,y,z) for x,y in q]
        b.poly(V,tris,P,t,emit=.082,orient=False)
        if not self.far:
            b.poly(V+[(x,y,.16+z*.062) for x,y in q],[(a+n,d+n,c+n) for a,c,d in tris]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],M,edge,orient=False)
    def lit(self,q,t,r=.059,z=.51,minor=False):
        if not (minor and self.far):line(self.b,q,z,r,t,1.84,self.far,rounding=True)
    def spark(self,x,y,r,t,z=.54):
        self.lit([(x,y+r),(x+.19*r,y+.22*r),(x+.77*r,y),(x+.19*r,y-.22*r),(x,y-r),(x-.19*r,y-.22*r),(x-.77*r,y),(x-.19*r,y+.22*r),(x,y+r)],t,.04,z)

def moth(a):
    b=a.b
    for s in both:
        with b.at(k=(s,1,1)):
            wing=[(.04,3.65),(.67,4.61),(1.47,5.17),(1.93,5.31),(2.056,4.57),(2,3.93),(1.72,3.35),(1.44,3.08),(1.873,2.48),(1.78,1.803),(1.246,.88),(1.128,.09),(.758,.466),(.491,1.285),(.04,1.84),(-.011,2.339)]
            a.panel(wing,'352456')
            a.lit([(.226,3.527),(.794,4.511),(1.469,4.987),(1.79,5.069),(1.899,4.537),(1.829,3.96),(1.534,3.403),(1.245,3.147),(.416,2.949)],pink)
            a.lit([(1.225,3.148),(1.673,2.462),(1.608,1.876),(1.076,.944),(1.025,.497),(.663,1.433),(.313,1.892),(.251,2.46)],ice)
            a.lit([(.45,3.309),(1.259,3.627),(1.584,4.121),(1.508,4.57),(.998,4.256),(.45,3.309)],'bf75ff',.039)
            a.spark(1.068,3.908,.205,sun)
            a.lit(arc(1.027,2.226,.345,.479,n=10),peach,.049)
            a.lit(arc(1.027,2.226,.099,.235,n=8),sun,.053,minor=True)
            a.lit([(.598,2.692),(.939,2.934),(1.301,2.871)],pink,.043,minor=True)
            a.panel([(.134,4.297),(.133,4.684),(.537,5.348),(.92,5.809),(1.003,5.63),(.721,5.153),(.366,4.588),(.203,4.123)],'3b2141',.48)
            a.lit([(.12,3.92),(.252,4.64),(.636,5.24),(.92,5.631),(.836,5.834),(.628,5.79),(.637,5.602)],sun,.05)
    a.panel([(0,4.49),(.434,4.061),(.442,3.13),(.241,1.64),(0,1.227),(-.241,1.64),(-.442,3.13),(-.434,4.061)],teal,.62)
    a.lit([(0,4.257),(.292,3.985),(.24,3.174),(0,1.692),(-.24,3.174),(-.292,3.985),(0,4.257)],sun,.071,.65)
    a.lit([(-.207,3.516),(0,3.338),(.207,3.516)],ice,.044,.74)

def jelly(a):
    for s in both:
        with a.b.at(k=(s,1,1)):
            for i in range(2):
                x=.37+i*.776
                q=[(x,3.46),(x+.203,2.85),(x+.307,2.34),(x-.121,1.7),(x-.192,1.064+i*.27),(x+.189,.51+i*.403),(x+.151,.231+i*.486)]
                border=[(x+.185,y) for x,y in q]+[(x-.185,y) for x,y in q[::-1]]
                a.panel(border,'222849',.398)
                a.lit(q,pink if i else ice,.077,.428)
            a.mount(1.73,1.821,.248)
            a.lit(arc(1.73,1.821,.179,n=9),sun,.045)
    cap=arc(0,3.396,1.965,1.962,0,180,14)+[(-1.878,2.956),(-1.62,2.805),(-1.083,3.046),(-.642,2.729),(0,3.028),(.642,2.729),(1.083,3.046),(1.62,2.805),(1.878,2.956)]
    a.panel(cap,'372566',.562)
    a.lit(arc(0,3.41,1.798,1.783,0,180,14)+[(-1.734,3.032),(-1.602,2.995),(-1.064,3.244),(-.642,2.943),(0,3.224),(.642,2.943),(1.064,3.244),(1.602,2.995),(1.734,3.032),(1.798,3.41)],ice,.073,.59)
    a.panel([(-.807,5.047),(-.914,5.881),(-.31,5.654),(0,6.054),(.31,5.654),(.914,5.881),(.807,5.047)],'63245d',.537)
    a.lit([(-.754,5.035),(-.854,5.763),(-.307,5.543),(0,5.956),(.307,5.543),(.854,5.763),(.754,5.035)],sun,.058,.62)
    for s in both:
        with a.b.at(k=(s,1,1)):
            a.lit(arc(.694,3.903,.266,.29,6,174,7),sun,.077,.62)
            for i in range(2):a.lit([(1.055+i*.185,3.463),(1.152+i*.185,3.687)],pink,.052,.59)
            a.lit(arc(0,3.43,1.527,1.482,21,59,5),'ae78ff',.058,.59,True)
    a.spark(0,4.728,.256,pink,.625)
    a.lit([(-.274,3.816),(-.195,3.573),(0,3.49),(.195,3.573),(.274,3.816),(-.274,3.816)],pink,.055,.617)

def rocket(a):
    # A citrus soda bottle with swept tail fins and an exhaust flame
    with a.b.at((0,3,0),(0,0,-16)):
        a.panel([(-.628,-1.383),(-1.563,-1.983),(-1.667,-1.206),(-1.272,-.343),(0,.416),(1.272,-.343),(1.667,-1.206),(1.563,-1.983),(.628,-1.383),(0,-1.528)],'602445',.412)
        for s in both:
            with a.b.at(k=(s,1,1)):
                a.lit([(.756,-1.273),(1.442,-1.728),(1.491,-1.271),(1.204,-.548),(.765,-.229)],pink,.074,.431)
        a.panel([(-.814,-1.425),(-.951,-1.181),(-.946,.828),(-.451,1.669),(-.445,2.399),(.445,2.399),(.451,1.669),(.946,.828),(.951,-1.181),(.814,-1.425)],'1f354b',.58)
        a.lit([(-.7,-1.252),(-.81,-1.129),(-.801,.781),(-.311,1.64),(-.311,2.239),(.311,2.239),(.311,1.64),(.801,.781),(.81,-1.129),(.7,-1.252),(-.7,-1.252)],ice,.07,.61)
        a.lit([(-.897,-.832),(-.461,-1.013),(.409,-.996),(.852,-.76)],pink,.057,.713)
        a.lit([(-.832,.735),(-.215,.952),(.291,.946),(.807,.768)],pink,.057,.713)
        a.lit(arc(0,-.035,.583,n=16),sun,.064,.61)
        for i in range(6):
            with a.b.at((0,-.035,0),(0,0,i*60)):
                a.lit([(.038,.067),(.227,.395)],peach,.04,.62)
        for j in range(-2,3):
            x=j*.147
            a.lit([(x,2.138),(x,2.358)],ice,.028,.746,True)
        a.lit([(-.46,2.106),(-.46,2.396),(.46,2.396),(.46,2.106),(-.46,2.106)],rose,.083,.719)
        a.lit([(-.531,-1.404),(-.637,-1.843),(-.434,-2.394),(-.27,-2.198),(0,-3.051),(.27,-2.198),(.434,-2.394),(.637,-1.843),(.531,-1.404)],peach,.072,.643)
        a.lit([(-.285,-1.502),(0,-2.109),(.285,-1.502)],sun,.06,.643)
        for x,y,r in [(-1.63,1.404,.411),(1.583,.68,.343),(-.433,2.807,.241),(-1.003,2.281,.316),(1.282,1.875,.23)]:a.mount(x,y,r,.54)
        a.panel([(-.61,-1.379),(-.759,-1.844),(-.469,-2.512),(-.293,-2.39),(.01,-3.179),(.334,-2.39),(.469,-2.512),(.759,-1.844),(.61,-1.379)],'6e2436',.48)
        a.spark(-1.63,1.404,.443,pink)
        a.spark(1.583,.68,.33,sun)
        a.lit(arc(-.433,2.807,.156,n=8),ice,.05)
        a.lit(arc(-1.003,2.281,.233,n=9),sun,.051)
        a.lit(arc(1.282,1.875,.157,n=8),pink,.045)

def nap(a):
    # A sleeping tide imp on a lunar swing
    a.panel([(1.23,5.876),(.342,5.753),(-.57,5.339),(-1.381,4.684),(-1.889,3.613),(-1.966,2.751),(-1.69,1.875),(-1.034,1.185),(-.283,.827),(.52,.736),(1.363,1.057),(1.893,1.894),(2.032,2.876),(1.118,2.158),(.17,2.197),(-.57,2.829),(-.73,3.815),(-.373,4.674)],'58324c')
    a.lit([(.841,5.655),(.31,5.577),(-.521,5.193),(-1.242,4.546),(-1.72,3.557),(-1.787,2.793),(-1.529,1.955),(-.936,1.347),(-.237,1.009),(.51,.921),(1.247,1.245),(1.722,1.961),(1.827,2.56),(1.123,1.969),(.136,2.012),(-.728,2.768),(-.921,3.819),(-.492,4.775),(.841,5.655)],sun,.077)
    with a.b.at((.342,2.936,0),(0,0,-9)):
        a.panel([(-1.237,.058),(-1.122,1.316),(-.447,.731),(.334,.747),(1.064,1.403),(1.178,.085),(.998,-.451),(.386,-.806),(-.337,-.852),(-.947,-.533)],'273459',.676)
        a.lit([(-1.063,.071),(-.991,.982),(-.529,.572),(.403,.583),(.933,1.052),(1.002,.101),(.864,-.312),(.319,-.637),(-.32,-.683),(-.811,-.419),(-1.063,.071)],ice,.064,.7)
        for s in both:
            with a.b.at(k=(s,1,1)):
                a.lit([(.576,.514),(.82,.735),(.793,.419)],pink,.042,.705,True)
                a.lit(arc(.53,.133,.246,.168,187,353,6),pink,.061,.741)
                for j in both:a.lit([(.849,-.161),(1.408,-.155+j*.184)],ice,.037,.78)
                a.lit([(0,-.146),(.147,-.289),(.297,-.213)],sun,.043,.749)
    a.mount(.691,4.944,.392,.54)
    a.mount(1.66,4.652,.239,.54)
    a.lit([(-1.31,2.559),(-1.136,2.157),(-.766,1.873)],peach,.045)
    a.lit(arc(-.52,1.658,.089,n=7),pink,.041)
    a.spark(.691,4.944,.417,pink)
    a.spark(1.66,4.652,.234,ice)
    for s in both:
        x=.55*s;y=.258 if s<0 else .493
        a.lit([(x,1.157),(x,y+.168)],ice,.036,.502)
        a.spark(x,y,.219,pink,.505)

def marquee(index,art):
    b=B()
    art(Marquee(b,False,index))
    with b.far():art(Marquee(b,True,index))
    # Bottom centre of cutout on the wall plane, identical datum at distance.
    v=np.concatenate([d['p'] for d in b.k['s']]).reshape(-1,3)
    base=np.array([.5*(v[:,0].min()+v[:,0].max()),v[:,1].min(),0])
    for group in (b.k,b.farv):
        for d in group['s']:d['p']-=base
    finish(b,'sign_'+index,.32)
def sign_a():marquee('a',moth)
def sign_b():marquee('b',jelly)
def sign_c():marquee('c',rocket)
def sign_d():marquee('d',nap)





def riverfish(b,far,body,fin):
    # Radial cross sections around the moon. The leading shoulder is widest.
    def pt(a,r=1.806,z=0):
        t=a*pi/180
        return (r*cos(t),r*sin(t),z)
    rings=[(-52,.106),(-39,.184),(-20,.353),(1,.512),(23,.587),(38,.519),(51,.417),(63,.226),(67,.064)]
    n=5 if far else 10
    V=[pt(a,1.806+r*cos(t),r*.832*sin(t)) for a,r in rings for t in np.arange(n)*2*pi/n]
    for i in range(len(rings)-1):
        fs=[]
        for j in range(n):
            u=i*n+j;v=i*n+(j+1)%n
            fs.append((u,u+n,v+n,v))
        tri=np.array([(a,c,d) for a,c,d,g in fs]+[(a,d,g) for a,c,d,g in fs])
        pos=np.array(V)
        nn=np.array([norm(pos[k]-pt(rings[k//n][0])) for k in range(len(pos))])
        b.tri(pos[tri],nn[tri],None,M,body if i not in (2,5) else fin,emit=.32)
    b.poly(V,[tuple(range(n)),tuple(range(len(V)-1,len(V)-n-1,-1))],M,brass,orient=False)
    for s in both:
        # forked caudal fin
        sweep(b,[pt(-46),pt(-60,1.806+s*.137),pt(-74,1.806+s*.325),pt(-91,1.843+s*.572)],[.096,.186,.163,.009],fin,.35,3 if far else 6)
        # paired swept pectoral fins
        b.loft([(pt(32,1.79,s*.35),.156,.112),(pt(15,1.77,s*.608),.24,.116),(pt(0,1.641,s*.9),.151,.086),(pt(-14,1.342,s*1.096),.014,.01)],P,fin,3 if far else 6,emit=.25)
        if not far:
            rod(b,pt(49,1.877,s*.286),pt(49,1.877,s*.391),.161,ink,n=9)
            rod(b,pt(49,1.877,s*.389),pt(49,1.877,s*.418),.099,sun,1.77,8)
            sweep(b,[pt(62,1.69,s*.11),pt(68,1.497,s*.186),pt(76,1.442,s*.314),pt(84,1.585,s*.54)],[.042,.041,.032,.012],peach,1.15,4,cap=False)
            sweep(b,[pt(38,1.416,s*.294),pt(33,1.686,s*.466),pt(31,1.986,s*.451),pt(34,2.191,s*.322)],.039,cream,1.12,4,cap=False)
    sweep(b,[pt(34,2.248),pt(20,2.493),pt(1,2.607),pt(-22,2.53),pt(-39,2.342)],[.07,.184,.257,.167,.013],fin,.27,3 if far else 6)
    if not far:
        sweep(b,[pt(34,2.302),pt(20,2.659),pt(1,2.841),pt(-22,2.677),pt(-39,2.345)],.037,sun,1.39,4,cap=False)

def fountain():
    b=B()
    pool='3ae5fc';stone='c8c7cf'
    for far in (False,True):
        with b.far() if far else b.at():
            n=12 if far else 32
            turn(b,(0,0,0),[(5.488,0),(5.498,.132),(5.184,.227),(5.046,.23)],iron,n,m='marble')
            turn(b,(0,0,0),[(5.045,.216),(4.863,.399),(4.92,.737)],teal,n,m=M,cap=False)
            turn(b,(0,0,0),[(4.947,.632),(5.007,.709)],ice,n,1.12,cap=False)
            turn(b,(0,0,0),[(5.05,.709),(5.094,.796),(5.004,.919),(4.531,.919),(4.439,.791),(4.419,.46)],stone,n,m='marble',cap=False)
            # Two still, tinted glass water planes
            for y,r in [(.727,4.491),(2.064,2.071)]:
                patch(b,[(r*cos(t),y,-r*sin(t)) for t in np.arange(n)*2*pi/n],pool,.29,'glassdark')
                turn(b,(0,0,0),[(r-.066,y-.093),(r-.068,y+.034)],ice,n,1.37,cap=False)
            turn(b,(0,0,0),[(1.586,.648),(1.341,1.047),(1.151,1.339),(1.441,1.626),(2.283,1.94),(2.312,2.121),(2.03,2.121),(2.01,1.87)],teal,n if far else 24,m=M,cap=False)
            turn(b,(0,0,0),[(2.29,1.941),(2.343,2.002)],sun,n if far else 24,1.25,cap=False)
            turn(b,(0,0,0),[(1.079,2.014),(.863,2.352),(.396,2.649),(.265,3.532)],brass,8 if far else 14,m=M)
            with b.at((0,5.129,0),(-11,0,0)):
                for s in both:
                    with b.at(r=(0,0,12 if s==1 else 192)):
                        riverfish(b,far,'ff9051' if s==1 else '37cfd4',red if s==1 else blue)
                line(b,arc(0,0,1.806,n=16 if far else 32),-.031,.059,brass,.29,far)
                rod(b,(0,.533,0),(0,1.836,0),.031,brass,n=5,cap=False)
                turn(b,(0,.525,0),[(.319,0),(.254,.132),(.116,.189)],brass,7)
                oval(b,(0,0,0),(.603,.636,.603),cream,1.19,5 if far else 12)
            if far:
                for i in range(4):
                    with b.at(r=(0,90*i,0)):
                        sweep(b,[(0,.784+t*1.224+6.234*t*(1-t),3.96-2.427*t) for t in np.linspace(0,1,6)],.063,pool,1.13,3,cap=False)
                continue
            for i in range(8):
                with b.at(r=(0,45*i,0)):
                    turn(b,(0,.692,3.96),[(.28,0),(.217,.147),(.109,.236)],brass,7,m=M,cap=False)
                    sweep(b,[(0,.901+t*1.101+6.234*t*(1-t),3.96-2.427*t) for t in np.linspace(0,1,10)],.053,pool,1.13,4,cap=False)
                    with b.at((0,.509,4.92)):
                        for s in both:
                            line(b,[(0,-.118),(.191*s,0),(.414*s,.069),(.674*s,.058)],0,.026,sun,.91)
                    with b.at(r=(0,22.5,0)):
                        for j in range(2):
                            r=.189+j*.183
                            turn(b,(0,.738,2.816),[(r+.026,0),(r,.013),(r-.024,0)],ice,11,1.01,cap=False)
                        with b.detail():
                            sweep(b,[(-.05,.731,2.807),(-.106,.886,2.835),(-.176,.938,2.911)],[.071,.036,.008],ice,.91,4,cap=False)
                        sweep(b,[(0,2.041,1.91),(0,2.174,2.259),(0,2.11,2.452),(0,1.721,2.637),(0,.703,2.817)],[.093,.091,.082,.061,.057],ice,.82,4,cap=False)
            for i in range(5):
                with b.at(r=(0,72*i,0)):
                    b.loft([((0,2.04,.753),.35,.184),((0,2.446,.992),.478,.185),((0,2.818,1.218),.258,.132),((0,3.197,1.371),.009,.01)],M,brass,6)
    with b.collide():
        cur=b.cur;b.cur={}
        turn(b,(0,0,0),[(5.369,0),(4.988,.859)],stone,24)
        turn(b,(0,0,0),[(1.55,.78),(2.294,2.124)],stone,14)
        b.cur=cur
    b.colbox((0,4.717,0),(3.863,5.231,1.358))
    finish(b,'fountain',1.08)






if __name__ == '__main__':
    noodle()
    tram()
    courier()
    sweeper()
    brush()
    kiosk()
    phone()
    sign_a()
    sign_b()
    sign_c()
    sign_d()
    fountain()





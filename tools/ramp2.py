"""The salt road. Game coordinates throughout, +Z seawards."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import B,hexc,norm,np
from visage import visage,skin
from math import pi, sin,cos,atan2,degrees,sqrt
from contextlib import nullcontext

ST='ashlar'; RK='crag'; ME='brushed'; WD='planks'; SN='snow'
STONE=['918875','968e7d','898478','857e71','a09784','8b887a','a09889']
LIME='b5aa94'; DARK='43413c'; IRON='493e38'; BR='a98451'; OAK='795338'
SIDES=(-1,1)
def count(k):return sum(len(d['p']) for group in k.values() for d in group)
def out(b,name):
    b.crisp()
    # At a tight fold a smoothed corner normal can cross the tangent plane.
    # Retain the topology and give just these facets their geometric normal.
    for mesh in (b.k,b.detv,b.farv):
        for d in mesh.get('s',[]):
            p=d['p'];c=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            sharp=(c*d['n'].mean(1)).sum(1)<0
            if sharp.any():
                d['n']=d['n'].copy()
                d['n'][sharp]=norm(c[sharp])[:,None]
    n=count(b.k)+count(b.detv); f=count(b.farv)
    p=np.concatenate([d['p'] for k in (b.k,b.detv) for ds in k.values() for d in ds]).reshape(-1,3)
    print('AUDIT',name,n,f,p.min(0).round(3),p.max(0).round(3),len(b.col),flush=True)
    limit=10000 if name.startswith('rampart') else 22000 if name.startswith('watch') else 40000 if name=='seagate' else 16000 if name.startswith('bluff') else 14000
    assert n<=limit and 250<=f<=1500 and b.col, (name,n,f)
    b.even();b.save(name,1.1 if name.startswith('watch') or name=='waking' else 3.8,14)
def pick(b,ls=STONE):return ls[b.r.integers(len(ls))]
def box(b,c,size,t,mat=ST,bev=0,col=False):
    if col:b.colbox(c,size)
    # Keep square cuts where the ends of timber or stone disappear into a joint.
    start=len(b.solids)
    b.box(c,size,mat,t,.071 if bev and b.cur is b.k else 0)
    if len(b.solids)>start:del b.solids[start:]
def rod(b,P,r,t,mat=ME,n=6,smooth=True):
    rs=[r]*len(P) if np.isscalar(r) else r
    b.loft([(p,a,a,None) for p,a in zip(P,rs)],mat,t,n,smooth,us=1)
    # A curved rod can turn back past the plane of its first ring.
    d=(b.detv if b.det and b.cur is b.k else b.cur)['s'][-1]
    if len(P)>2 and smooth:
        p=d['p'];cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        flip=(cross*d['n'].mean(1)).sum(1)<0
        for key in ('p','n','uv','u2','c','j','w'):
            v=d[key].copy();v[flip]=v[flip,::-1];d[key]=v
def beam(b,a,c,w,t=OAK,mat=WD,d=None,col=False,bev=0):
    a=np.array(a);c=np.array(c);x,y,z=c-a
    with b.at((a+c)/2,(-degrees(atan2(y,np.hypot(x,z))),degrees(atan2(x,z)),0)):
        box(b,(0,0,0),(w,d or w,np.linalg.norm(c-a)),t,mat,bev,col)
def chip(b,c,scale,t,mat=RK,sub=1):
    b.rock(c,scale,mat,t,sub,.48,.65,4)
def rings(b,R,t,mat=ST,n=24,c=(0,0,0),sq=1,smooth=True):
    b.loft([((c[0],c[1]+y,c[2]),r,r,None) for r,y in R],mat,t,n,smooth,sq=sq,us=max(1,round(R[0][0]*2)))
def block(b,x,y,w,h,z,depth,t,mat=ST,edge=.065,slope=0):
    """Faced stone. Independent arrises wear down to different depths."""
    a=min(edge,h*.2,w*.2,depth*.33);u=b.r.uniform(.55,1.55,4)*a
    xyz=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])
    R=[]
    for i in range(3):
        X,Y=(xyz*([w*.5,h*.5]-(u[:,None] if i==2 else np.zeros((4,1))))).T
        R.extend(zip(x+X,y+Y,z+slope*Y+np.zeros(4)-[depth,u,0][i]))
    F=[(3,2,1,0),(8,9,10,11)]+[(j,j-j%4+(j+1)%4,j-j%4+(j+1)%4+4,j+4) for j in range(8)]
    P=np.asarray(R)[F][:,[[0,1,2],[0,2,3]]].reshape(-1,3,3)
    b.tri(P,None,None,mat,t)
    d=b.cur['s'][-1];d['c'][12:,:,:3]*=1.14
def rockpile(b,x,y,z,k):
    chip(b,(x,y,z),(k,.55*k,.7*k),pick(b))
def ivy(b,x,y,z,l,n=4,lean=.075):
    """A woody root with branching petioles and folded heart-shaped blades."""
    r=b.r
    for j in range(n):
        m=int(l*r.uniform(.53,1.08)/.401)+1
        a=r.uniform(-.22,.22);p=np.array([x+j*.22,y,z-.08]);pts=[p]
        for i in range(1,m+1):
            p=np.array([np.clip(x+j*.22+.401*i*a+.1*sin(i*1.23+j),-4.62,4.62),y-.401*i,z+.12+.401*i*lean+.06*sin(i*.7)])
            pts.append(p)
            for s in SIDES:
                t=pick(b,['41472a','687037','77753a','515d32','52552b','777043'])
                with b.at(p,(r.uniform(-33,12),r.uniform(-32,32),s*r.uniform(15,77)),r.uniform(.6,1.2)*min(1,(m-i+3)*.15)):
                    V=[(0,0,0),(-.19,.025,0),(-.15,-.17,.025),(0,-.33,.05),(.17,-.15,0),(.19,.01,0),(0,-.115,.09)]
                    V.append((0,-.115,-.032))
                    b.poly(V,[(k,(k+1)%6,6) for k in range(6)]+[((k+1)%6,k,7) for k in range(6)],'moss',t,orient=False)
        rod(b,pts,np.linspace(.046,.008,m+1),'56512e','bark',3,False)
def arch(b,y,r,rise,base,z,far=False,drain=False):
    # Lay radial stones to the same ellipse as the bed of the mouldings.
    n=8 if far else 15
    with b.at((0,0,z)):
        p=[(r*cos(a),y+rise*sin(a)) for a in np.linspace(0,pi,n+1)]
        start=len(b.solids)
        b.extr([(-r,base),(r,base)]+p,.16,'rubble','1d1d1a' if drain else '514d45')
        del b.solids[start:]
    for i in range(n):
        a=i*pi/n;c=(i+1)*pi/n
        key=i==n//2
        with b.at((0,y,z+.15+.08*key)):
            b.extr([((r+d)*cos(q),(rise+d)*sin(q)) for q,d in [(a,0),(a,.61),(c,.61),(c,0)]],.79+.14*key,ST,LIME if key else pick(b),bev=.05)
            if not far:b.solids.pop()
    for s in SIDES:
        box(b,(s*(r+.3),(y+base)/2,z+.11),(.61,y-base,.75),pick(b))
        for yy in (base,y):box(b,(s*(r+.3),yy,z+.16),(.98,.32,.94),LIME,ST,.055)
    if not far:
        for d,w,t in [(-.07,.105,'9b927a'),(.65,.12,LIME),(.42,.052,'645947')]:
            pts=[(s*(r+d),base,z+.53) for s in (1,)]
            pts.extend(((r+d)*cos(a),y+(rise+d)*sin(a),z+.53) for a in np.linspace(0,pi,17))
            pts.append((-r-d,base,z+.53))
            rod(b,pts,w,t,ST,6)
def turret(b,far):
    n=8 if far else 32
    rings(b,[(3.06,-34),(2.52,-11),(2.36,-3.5),(2.95,-1.83),(2.95,0)],'928979',ST,n,(0,0,.4))
    for y,r in [(-22,2.8),(-11,2.52),(-3.48,2.36),(-1.64,2.94),(-.26,2.94)]:
        if far and y in (-11,-1.64):continue
        rings(b,[(r,y-.38),(r+.16,y-.17),(r+.16,y),(r,y+.07)],LIME,ST,n,(0,0,.4))
    for i in range(7):
        with b.at((0,0,.4),(0,(i-3)*27,0)):
            box(b,(0,.23,2.61),(1.39,.46,.65),pick(b),ST,.05,not far)
            if i%2==0 or i==3:box(b,(0,.91,2.61),(.94,.98,.67),LIME,ST,.07,not far)
            if not far:
                box(b,(0,-2.44,2.45),(.55,1.65,.66),pick(b),ST,.065)
                if i in (2,3,4):
                    for y,z in [(-5.51,2.407),(-13.2,2.586)]:
                        box(b,(0,y,z),(.23,1.44,.17),'262223')
                        for s in SIDES:box(b,(s*.25,y,z),(.24,1.5,.24),LIME,ST,.04)
                        box(b,(0,y+.8,z),(.82,.22,.36),LIME)
            elif i in (2,3,4):
                for y,z in [(-5.51,2.407),(-13.2,2.586)]:box(b,(0,y,z),(.29,1.54,.22),'292824')
    rings(b,[(.53,0),(.53,.5),(.38,.64),(.27,1.78),(.38,2.04)],'81725e',ST,n,(0,0,1))
    rings(b,[(.29,1.96),(.59,2.26),(.61,2.45),(.53,2.5)],'513d32',ME,n,(0,0,1))
    if not far:
        b.flame((0,2.5,1),.6,1.1);b.mark('warm',(0,3,1))
        b.colbox((0,1.22,1),(.85,2.44,.85))
        for y,h,r in [(-22.5,23,2.78),(-7.25,7.5,2.42),(-1.75,3.5,2.83)]:
            for a in (0,45,90,135):
                with b.at((0,y,.4),(0,a,0)):b.colbox((0,0,0),(r*1.92,h,r*.78))
def gallery(b,far):
    box(b,(0,-.18,1),(9.88,.36,2.1),'846346',WD,.04,not far)
    for x in [-4.58,-2.35,0,2.35,4.58]:
        for z,h in [(.4,2.38),(-1.24,2.83)]:box(b,(x,h/2,z),(.23,h,.25),OAK,WD,.025,not far)
        beam(b,(x,-3.72,.25),(x,-.28,1.88),.32,col=not far)
        beam(b,(x,-.46,-.25),(x,-.46,2.21),.34)
        if not far:
            for s in SIDES:
                if abs(x+s)<5:beam(b,(x,1.39,.4),(x+s*.94,2.32,.4),.18)
            for y,z in [(-.46,1.88),(2.31,.4),(.19,.4)]:box(b,(x,y,z),(.37,.2,.4),IRON,ME)
            beam(b,(x,2.08,1.65),(x,2.83,-1.68),.18)
    for y in (.21,1.03,2.3):box(b,(0,y,.57),(9.95,.18,.22),'65422f',WD,.03)
    if not far:
        for i in range(32):
            x=(i-15.5)*.31;h=b.r.uniform(.82,1.04)
            box(b,(x,h/2,.39),(.302,h,.12),pick(b,['815433','986744','735032']),WD)
    else:box(b,(0,.5,.4),(9.94,1,.12),OAK,WD)
    with b.at((0,2.62,-.07),(12,0,0)):
        box(b,(0,0,0),(9.94,.18,3.41),'4a4843','slates',.04,not far)
        if not far:
            for j in range(4):
                for i in range(10):box(b,((i-4.5)*.993,.099,.99-.8*j),(.984,.12,.95),pick(b,['494849','65554a','594f4a']),'shingle')


def causeway(K):
    b=B(220+ord(K));r=b.r
    for far in (False,True):
        with b.far() if far else nullcontext():
            for j,(a,c,z0,z1,m) in enumerate([(-34,-22,2.2,.8,10),(-22,-11,1.5,.4,10),(-11,-.56,1,.2,12)]):
                h=(c-a)/m;slope=(z1-z0)/(c-a)
                front=lambda y:z0+slope*(y-a)
                # continuous inclining bed, registered returns on the bay boundaries
                inset=.07 if far else .25
                V=[(x,y,z) for x in (-5,5) for y,z in ((a,-6.06),(a,z0-inset),(c,z1-inset),(c,-6.06))]
                b.poly(V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'rubble','89816e' if far else '62594b')
                
                if not far:
                    b.solids.pop()
                    for i in range(5):
                        y=a+(i+.5)*(c-a)/5;z=front(y)
                        b.colbox((0,y,(z-6.06)/2),(10,(c-a)/5,6.06+z))
                    for i in range(m):
                        y=a+(i+.5)*h;z=front(y)
                        nc=5+(i%2)+(j==2)
                        div=np.linspace(-5,5,nc+1);div[1:-1]+=r.uniform(-.39,.39,nc-1)
                        for l,u in zip(div,div[1:]):
                            x=(l+u)/2;w=u-l
                            if K=='f' and max(abs(u),abs(l))<2.25:continue
                            if K=='a' and max(abs(u),abs(l))<1:continue
                            wet=K=='c' and y< -7.4 and abs(x)<1.45+.3*sin(y)
                            lost=(abs(x-2.45*sin(j*3+ord(K)))<1.3+.7*sin(y*2) and abs(i-4)<2) or (K=='e' and y>-4.45 and abs(x)<3.55+y*.6)
                            t=hexc(pick(b))*(.79+.12*j)
                            if wet:t=hexc(pick(b,['626458','5a5748','666953']))
                            if lost and l>-5 and u<5:
                                for q in SIDES:chip(b,(x,y+q*h*.21,z-.235),(r.uniform(.41,.56)*w,h*r.uniform(.28,.53),r.uniform(.12,.23)),hexc(pick(b))*.69,'rubble')
                            else:
                                shift=r.uniform(-.04,.06) if l>-5 and u<5 else 0
                                block(b,x,y,w-.009,h-.015,z+shift,.43,t,ST,.057,slope)
                                if K=='c' and -23<y<-7.34:
                                    # Streaks turn over the edge of each course, broken by the mortar.
                                    for sx in (-.81,-.28,.157,.59):
                                        stain_x=sx+.065*sin(y+sx*1.6)
                                        if l+.046<stain_x<l+w-.053:
                                            width=min(.154+.077*cos(1.42*y+sx*9),1.7*(stain_x-l),1.7*(l+w-stain_x))
                                            box(b,(stain_x,y,z+shift-.054),(width,h-.067,.124),'454738','mossrock')
                if far:
                    # Keep the long tide stain and the tonal fall toward the foot.
                    for i in range(3):
                        y=a+(i+.5)*(c-a)/3
                        block(b,0,y,10,(c-a)/3,front(y),.21,hexc('918875')*(.66+.14*j+.04*i),ST,.012,slope)
                        if K=='c' and y<-7:
                            block(b,0,y,2.26+.23*sin(y),(c-a)/3,front(y)+.053,.22,'4f5340',ST,.01,slope)
                # projecting string tables and shadow groove
                for dy,th,off,t in [(-.38,.25,.14,'706956'),(-.09,.37,.34,LIME),(.17,.14,.28,'837965')]:
                    if far and dy!=-.09:continue
                    box(b,(0,c+dy,z1+off-.44),(10,th,.88),t,ST,0,not far)
            box(b,(0,-.28,-2.82),(10,.56,6.48),'938973','flags',0,not far)
            if not far:
                for i in range(7):
                    x=(i-3)*1.405
                    if K=='e' and abs(x)<2.6:continue
                    for yy,w,d in [(-1.36,.45,.63),(-1.01,.64,.87),(-.71,.76,1.06)]:
                        block(b,x,yy,w,.36,.26+d/2,d,pick(b))
            for i in range(10):
                x=i-4.5
                if abs(x)<({'d':4,'e':3.1,'f':3}.get(K,0)):continue
                box(b,(x,.21,.14),(1,.42,.72),pick(b),ST,.045,not far)
            for i,x in enumerate((-4.46,-2.25,0,2.25,4.46)):
                if abs(x)<({'d':4,'e':3.1,'f':3}.get(K,0)):continue
                h=.67 if K=='b' and i==3 else .89-(.092*(1+sin(ord(K)*3+i*4)) if i in (1,2,3) else 0)
                box(b,(x,.41+h/2,.14),(1.07,h,.65),pick(b),ST,.07,not far)
                box(b,(x,.49+h,.14),(1.08,.19,.81),LIME,ST,.055,not far)
            if K=='a':
                if not far:
                    for s in SIDES:
                        beam(b,(s*.84,-3,1.82),(s*.59,-1.18,.78),.391,LIME,ST,bev=.063)
                    for y in (-8,-18,-26,-32):
                        z=4.6-(y+34)*.087
                        block(b,0,y,2.211,.32,z+.121,.313,'736c59')
                for i in range(4 if far else 24):
                    h=30.6/(4 if far else 24);y=-34+h*(i+.5);z=4.6-(y+34)*.087
                    w=2.53-(y+34)*.019
                    if far:box(b,(0,y,z*.5),(w,h,z),STONE[1])
                    else:
                        block(b,0,y,w,h-.01,z,z+.1,pick(b),ST,.105,-.087)
                        b.colbox((0,y,z*.5),(w,h,z))
                for y in (-29,-22,-11,-3.31):
                    z=4.65-(y+34)*.087;w=2.98-(y+34)*.017
                    box(b,(0,y,z*.5),(w,.55,z+.32),LIME,ST,.063,not far)
                    box(b,(0,y+.43,z*.46),(w-.25,.32,z+.25),'a09681',ST,.04)
                box(b,(0,-2,.75),(1.85,1.87,1.84),STONE[0],ST,.06,not far)
            elif K=='b':
                arch(b,-15.64,2.12,3.04,-20.76,1.32,far)
                box(b,(0,-20.96,1.34),(6.46,.54,1.53),LIME,ST,.065,not far)
                if not far:
                    for s in SIDES:b.colbox((s*2.42,-17,1.28),(.8,7,1.19))
                    for i in range(10):
                        yy=-20.45+i*.71
                        block(b,0,yy,4.2 if i<8 else 3.3,.68,1.44,.18,'5d584e')
                        if i<8:box(b,((.71 if i%2 else -.58),yy,1.44),(.049,.69,.02),'353330')
            elif K=='c':
                arch(b,-5.36,1.47,1.68,-7.24,.85,far,True)
                box(b,(0,-7.53,1.11),(4.72,.49,1.91),LIME,ST,.06,not far)
                for i in range(-3,4):
                    h=2+1.72*sqrt(1-(i*.269)**2)
                    box(b,(i*.4,-7.35+h/2,1.09),(.109,h,.13),IRON,ME)
                for y in (-6.86,-5.21):box(b,(0,y,1.17),(3.25,.14,.11),'694734',ME)
                for s in SIDES:box(b,(s*1.92,-7.07,1.38),(.47,.56,1.68),'696659',ST,.06)
                if not far:
                    b.colbox((0,-5.53,.91),(4,3.72,.59))
                    for s in SIDES:
                        beam(b,(s*1.45,-8.56,.51),(s*1.45,-7.72,1.58),.387,'66634e',ST)
            elif K=='d':gallery(b,far)
            elif K=='e':
                for x in (-3.2,.67,3.23):box(b,(x,.45,.36),(.23,1.44,.24),OAK,WD,.04,not far)
                for y in (.42,1):beam(b,(-3.66,y,.48),(3.56,y-.14,.45),.17,col=not far)
                if not far:
                    for i in range(8):
                        x=r.uniform(-2.75,2.75);l=r.uniform(3,9)
                        P=[(x,-.35,.12)]+[(x+.27*sin(k+i),-.43-k*l/7,.55+k*.12+.16*cos(k)) for k in range(1,8)]
                        rod(b,P,np.geomspace(.19,.014,8),'60452d','bark',6)
                        for k in (2,4):rod(b,[P[k],np.add(P[k],(.32,-.66,.23)),np.add(P[k],(.16,-1.3,.42))],[.068,.039,.006],'694932','bark',4)
            else:turret(b,far)
            if far and K=='e':
                for i in range(6):
                    x=-2.36+i*.866
                    rod(b,[(x,-.34,.19),(x+.127,-1.08,.65),(x-.21,-3.81,.97),(x+.23,-5.51+1.92*sin(i),1.42)],[.185,.151,.078,.013],'543b29','bark',4)
            if far:
                for x,y,z in [(-3.86+.23*sin(ord(K)*3),-.54,.5),(2.73+.46*sin(ord(K)*2),-11,.55),(-3.16+.61*cos(ord(K)),-22,.96)]:
                    for j in range(3):
                        u=x+.295*j-.3;length=2.15+1.97*sin(2.7*j+ord(K)+x)**2
                        # Four overlapping sprays retain the broken leaf silhouette in the distance.
                        for k in range(4):
                            v=k/4;w=.348-.049*k
                            cy=y-(v+.101)*length
                            cx=u+.17*sin(4*k+j+y)+.18*(j-1)*v
                            cz=z+.09+(y-cy)*.1
                            h=length*.178
                            V=[(cx,cy+h,cz-.07),(cx-w,cy,cz),(cx+.07,cy-h,cz+.053),(cx+w,cy+.09,cz),(cx,cy,cz+.212),(cx,cy,cz-.17)]
                            b.poly(V,[(q,(q+1)%4,i) for q in range(4) for i in (4,5)],'moss',['53592d','696a36','464f28'][(k+j)%3])
            if not far:
                ivy(b,-3.94+.23*sin(ord(K)*3),-.53,.43,5.15+.86*cos(ord(K)),3)
                ivy(b,2.69+.46*sin(ord(K)*2),-11,.55,4.2,2,.105)
                ivy(b,-3.2+.61*cos(ord(K)),-22,1,3.15,2,.118)
                for i in range(9):
                    x=r.uniform(-4.35,4.35)
                    chip(b,(x,-10.91,.6),(.44,.18,.26),pick(b,['636136','696643','797045']),'moss')
    # Mineral wash below the scuppers and moss under the string courses.
    for mesh in (b.k,b.farv):
        for piece in mesh['s']:
            x,y,z=piece['p'].transpose(2,0,1)
            wet=np.maximum(0,np.cos(x*2.46+.86*np.sin(y*.66)+ord(K)))**3
            pool=np.maximum.reduce([np.exp(-((y-l)/1.87)**2) for l in (-.87,-11.4,-22.4,-33.9)])
            factor=(.29*wet+.36*pool)*np.clip(z+.66,0,1)
            piece['c'][...,:3]*=1-factor[...,None]*[.93,.67,1.]
    out(b,'rampart'+('' if K=='a' else '_'+K))
def rampart():causeway('a')
def rampart_b():causeway('b')
def rampart_c():causeway('c')
def rampart_d():causeway('d')
def rampart_e():causeway('e')
def rampart_f():causeway('f')


# The Frozen Vigil
BLUE='35455b'; STEEL='758699'; EDGE='b0bbc0'; MAIL='303543'
FROST='ccdde2'; ICE='54869e'; GILT='b59b68'
def plate(b,p,prof,t=STEEL,n=16,ribs=0,point=0,mat=ME):
    """Raised ribs converge towards the waist, visor or ankle. Last value shifts the centre in Z."""
    far=b.cur is b.farv
    if far:n=6;ribs=0;prof=[prof[0],prof[len(prof)//2],prof[-1]] if len(prof)>3 else prof
    a=np.arange(n)*(2*pi/n)
    P=[];C=[]
    for i,(y,x,z,*bias) in enumerate(prof):
        f=1+(ribs*(np.cos(a*n/2)+.1)*(.3+.7*sin(i*pi/(len(prof)-1))))
        nose=point*np.maximum(cos(0)*np.cos(a),0)**6
        P.append(p+np.stack([x*f*np.sin(a),y-nose,z*f*np.cos(a)+(bias or [0])[0]],1))
        stain=(1+.13*np.cos(a*4)+ribs*2*np.cos(a*n/2))
        C.append(hexc(t)*stain[:,None])
    P=np.array(P);skin(b,P,mat,np.array(C),wrap=True)
    for q in [P[0,::-1],P[-1]]:
        b.tri([[q.mean(0),u,v] for u,v in zip(q,np.roll(q,-1,0))],None,None,mat,t)
def icicles(b,p,length,num=4):
    x,y,z=p
    for i in range(num):
        l=length*b.r.uniform(.32,1);u=x+.063*i
        rod(b,[(u,y,z),(u-.008,y-l*.29,z+.012),(u+.009,y-l,z+.013)],[.045,.028,.002],pick(b,[FROST,'a2c9db','8caec2']),'glassdark',5)
def glaze(b,x,z,w,h,d,drift=0):
    """Cobalt ice lenses, compressed blue at the root with trapped air at the fracture."""
    far=b.cur is b.farv;n=7 if far else 22
    A=np.arange(n)*2*pi/n
    P=[];C=[]
    for i,v in enumerate([0,.48,1] if far else [0,.12,.25,.39,.52,.71,.85,.96,1]):
        f=(1-.64*v**1.35+.085*sin(13*v))*(1+.11*np.sin(3*A+v*6)+.065*np.sin(8*A-v*4))
        y=.22+v*h*(1+.07*np.sin(A*3+4*v)+.045*np.sin(A*6+2))
        P.append(np.stack([x+w*f*np.sin(A)+drift*v,y,z+d*f*np.cos(A)-.07*v],1))
        c=hexc('214662')*(1-v)+hexc('83bdce')*v**1.8
        C.append(c*(.89+.2*np.cos(3*A+v*5)+.14*np.sin(9*A))[:,None])
    skin(b,np.array(P),'glassdark',np.array(C),wrap=True)
    for q,t in [(P[0][::-1],BLUE),(P[-1],FROST)]:
        b.tri([[q.mean(0),u,v] for u,v in zip(q,np.roll(q,-1,0))],None,None,SN,t)
    if far:return
    for a in [0,6,15]:
        pts=[P[k][(a+k//2+k%2)%n] for k in range(1,9)]
        rod(b,pts,np.linspace(.004,.016,8),'acd1dc','glassdark',3)
        for k in range(3,8):
            chip(b,P[k][(a+4)%n],(.014,.019,.012),'a6c9d7',SN)
def cloak(b,kn,far,t):
    # Fabric with a double hem, stretched across the shoulder blades
    N=7 if far else 27
    U=np.linspace(-1,1,N)
    R=[];C=[]
    for v in np.linspace(0,1,4 if far else 11):
        hem=(np.sin(31*U)+.65*np.sin(9*U)+.72*np.cos(4*U))*.16*v**5
        x=U*(.63+.59*v)+.41*v*v
        y=(2.19 if kn else 3.26)-(1.44 if kn else 2.46)*v+hem
        z=-.19-.98*v+.21*U**2+.107*np.sin(16*U+v*2)+.03*np.sin(U*29-v)
        R.append(np.stack([x,y,z],1));C.append(hexc(t)*(1+.26*np.sin(16*U+v*2))[:,None])
    R=np.array(R);C=np.array(C)
    skin(b,R,'fabric',C)
    if not far:
        Q=R+[0,0,.045]
        skin(b,Q[:,::-1],'fabric',C[:,::-1])
        for row in [R[0],R[-1,::-1],R[:,0][::-1],R[:,-1]]:
            skin(b,np.stack([row,row+[0,0,.045]]),'fabric',t)
        for i in (1,N-2):rod(b,R[:,i]-[0,0,.012],.018,'968360','fabric',4)
def helm(b,far):
    plate(b,(0,0,0),[(-.14,.22,.2),(.12,.28,.285),(.32,.272,.28),(.42,.244,.25),(.515,.145,.16),(.55,.045,.06)],'526276',24,.023)
    plate(b,(0,0,0),[(.09,.282,.285),(.18,.288,.312),(.255,.28,.308)],'101927',24)
    if far:
        plate(b,(0,0,0),[(-.105,.18,.228,.06),(.116,.282,.35,.063)],STEEL)
        return
    plate(b,(0,0,0),[(-.125,.176,.23,.065),(-.055,.231,.273,.067),(.117,.283,.353,.064),(.15,.291,.339,.052)],STEEL,24,.022,.029)
    plate(b,(0,0,0),[(.236,.301,.354,.023),(.267,.307,.356,.018),(.375,.27,.282)],'8394a3',24,.018,.013)
    # Raised comb, gilded pivots, narrow inward-looking sight and pierced breaths
    rod(b,[(0,.265,.374),(0,.421,.243),(0,.568,.081),(0,.61,-.11),(0,.43,-.25),(0,.17,-.28)],[.022,.039,.053,.066,.04,.016],EDGE,ME,8)
    for s in SIDES:
        rod(b,[(s*.258,.216,0),(s*.313,.216,0)],.069,BR,ME,12)
        rod(b,[(s*.041,.178,.332),(s*.10,.183,.319),(s*.166,.189,.283)],[.014,.027,.009],'93ddee','paint',6)
        for i in range(5):
            a=s*(i+1)*.199
            rod(b,[(.234*sin(a),-.033,.071+.28*cos(a)),(.275*sin(a),.065,.068+.348*cos(a))],.012,'202833',ME,5)
    rod(b,[(0,-.12,.30),(0,.077,.42),(0,.255,.37)],[.021,.029,.016],GILT,ME,7)
    chip(b,(-.095,.468,-.058),(.16,.087,.23),FROST,SN,2)
def harness(b,kn,far,k):
    lift=-1.03 if kn else 0
    with b.at((0,lift,0)):
        plate(b,(0,0,0),[(1.86,.465,.323),(2.28,.395,.327),(2.95,.49,.33),(3.42,.24,.23)],MAIL,12,mat='scales')
        plate(b,(0,0,0),[(2.34,.395,.34),(2.63,.456,.367),(2.93,.578,.431,.032),(3.116,.544,.39,.03),(3.27,.335,.29)],STEEL,28,.057,.07)
        plate(b,(0,0,0),[(2.18,.482,.37),(2.34,.39,.34),(2.61,.466,.426)],'566477',20,.045,.105)
        plate(b,(0,0,0),[(2.194,.479,.392),(2.32,.445,.376)],'553930',16,mat='leather')
        plate(b,(0,0,0),[(3.16,.44,.37),(3.31,.33,.30),(3.43,.299,.26)],BLUE,20,.02,.10)
        if not far:
            for y,w,d in [(3.34,.331,.302),(2.54,.46,.42),(2.19,.485,.39)]:
                plate(b,(0,0,0),[(y,w,d),(y+.034,w+.008,d+.009)],GILT,24,0,.094)
            box(b,(0,2.248,.395),(.23,.14,.037),GILT,ME,.012)
            for s in SIDES:
                for i in range(6):
                    a=s*(.27+.195*i)
                    chip(b,(.46*sin(a),2.248,.387*cos(a)),(.027,.027,.028),GILT,ME)
                # small rows of interlocked mail at the gorget
                for i in range(11):
                    a=s*i*.136
                    rod(b,[(.309*sin(a),3.32,.29*cos(a)),(.305*sin(a),3.39,.277*cos(a))],.019,STEEL,ME,4)
        with b.at((0,3.50,.07),(22 if kn else 8,-8 if k=='b' else 0,0)):helm(b,far)
        for s in SIDES:
            with b.at((s*.251,0,.262),(0,s*18,s*10)):
                for i in range(1 if far else 4):
                    y=1.81+i*.099
                    plate(b,(0,0,0),[(y,.243,.156),(y+.08,.243,.152),(2.22 if far else y+.162,.202,.14,-.046)],BLUE if i%2 else STEEL,12,.054,.059)
            for i in range(1 if far else 3):
                with b.at((s*(.611+.058*i),3.13-.151*i,0),(0,0,-s*16)):
                    plate(b,(0,0,0),[(-.20,.331-i*.035,.38-i*.019),(-.116,.34-i*.036,.39-i*.019),(.085,.286,.317),(.2,.16,.17)],'667c90' if i%2 else '8596a6',18,.048,.058)
                    if not far:plate(b,(0,0,0),[(-.20,.338-i*.035,.39-i*.019),(-.17,.342-i*.035,.399-i*.019)],GILT,16,0,.058)
            if not far:
                # pinned cloak and the folded, scalloped edge on the leading lame
                rod(b,[(s*.488,3.131,.267),(s*.49,3.145,.357)],.108,BR,ME,16)
                rod(b,[(s*.488,3.131,.338),(s*.49,3.15,.386)],.069,BLUE,ME,14)
                for j in range(4):
                    a=j*.67-.87
                    chip(b,(s*.766+.23*sin(a),2.609,.336*cos(a)),(.026,.026,.021),GILT,ME)
            if not far and s<0:
                for i in range(5):chip(b,(-.745+i*.062,3.285,.1*i-.19),(.16,.088,.136),FROST,SN,2)
                icicles(b,(-.938,2.89,.165),.5,5)
            E=np.array((s*.771,2.416,.26 if not kn else .42))
            H=np.array((s*.09,2.46+s*.088,1.14 if kn else .805))
            if k=='b':H=np.array((.984,2.68,.79) if s>0 else (-.734,2.02,.585))
            if kn:E[1]+=.12
            A=np.array((s*.67,2.97,0))
            rod(b,[A,E],[.209,.165],BLUE,ME,6 if far else 14)
            plate(b,E,[(-.206,.139,.15),(-.052,.236,.216),(.11,.185,.18),(.19,.11,.09)],STEEL,12,.05)
            rod(b,[E,E*.74+H*.26,E*.27+H*.73,H],[.161,.187,.117,.141],STEEL,ME,6 if far else 16)
            plate(b,H,[(-.137,.13,.102),(.011,.167,.158),(.151,.128,.105)],BLUE,12)
            if not far:
                for f in (.26,.71,.81):
                    rod(b,[E*(1-u)+H*u for u in [f,f+.057]],.19 if f==.26 else .145,BR if f==.81 else BLUE,ME,14)
                for i in range(4):
                    x,y,z=H+[(i-1.5)*.062,.04,.072]
                    rod(b,[(x,y+.044,z),(x,y,z+.068),(x,y-.10,z+.057),(x,y-.146,z-.016)],[.043,.041,.036,.029],EDGE if i==0 else STEEL,ME,7)
        # Weight carried through the grip
    if k!='b':
        y=2.09+lift;z=1.14 if kn else .805
        plate(b,(0,0,z),[(.53,.034,.015),(.68,.119,.043),(y,.154,.056)],EDGE,4)
        rod(b,[(0,y,z),(0,y+.69,z)],.064,'503732','leather',8)
        rod(b,[(-.556,y-.12,z),(-.425,y,z),(0,y+.018,z),(.425,y,z),(.556,y-.12,z)],[.039,.067,.084,.067,.039],GILT,ME,8)
        plate(b,(0,y+.714,z),[(-.11,.052,.056),(0,.126,.09),(.15,.027,.036)],GILT,10,.12)
        if not far:
            rod(b,[(0,.74,z+.042),(0,y,z+.058)],.014,BLUE)
            icicles(b,(-.445,y,z),.381,3)
    else:
        rod(b,[(.984,.49,.79),(.984,4.69,.79)],[.062,.048],OAK,WD,8)
        plate(b,(.984,0,.79),[(4.51,.064,.063),(4.73,.078,.076),(4.88,.17,.069),(5.5,.004,.003)],EDGE,6,.059)
        with b.at((-.731,.556,.86),(0,-15,-4)):
            prof=[(-.4,.09),(0,0),(.43,.128),(.562,1.71),(.45,2.19),(0,2.49),(-.49,2.17),(-.57,1.72)]
            b.extr(prof,.174,ME,'304453',bev=.034)
            if far:
                rod(b,[(x,y,.091) for x,y in prof+prof[:1]],.049,GILT,ME,4)
            if not far:
                for i,(x,y) in enumerate(prof):
                    u,v=prof[i-1]
                    rod(b,[(x,y,.107),(u,v,.107)],.045,GILT,ME,7)
                    for t in (.16,.53,.87):chip(b,(x*(1-t)+u*t,y*(1-t)+v*t,.14),(.03,.03,.022),EDGE,ME)
                rod(b,[(.314*cos(a),1.48+.341*sin(a),.151) for a in np.linspace(.47,5.83,25)],.039,GILT,ME,8)
                plate(b,(0,0,.12),[(.216,.012,.02),(1.45,.117,.088),(2.32,.01,.01)],STEEL,6)
                icicles(b,(-.38,2.243,.155),.51,5)
                b.colbox((0,1.2,0),(1,2.2,.18))



def vigil(k):
    b=B(ord(k)+299);kn=k=='c';gone=k=='d'
    for far in (False,True):
        with b.far() if far else nullcontext():
            n=10 if far else 40
            rings(b,[(1.73,-2.6),(1.58,-.17),(1.65,.09),(1.64,.18),(1.39,.23),(1.405,.51),(1.35,.54)],'78818a','flags',n)
            if not far:
                for a in range(0,180,30):
                    with b.at(r=(0,a,0)):
                        b.colbox((0,-1.21,0),(3.16,2.78,.85))
                        b.colbox((0,.36,0),(2.69,.36,.75))
                for y,r,t in [(-1.93,1.709,'626873'),(-.22,1.626,BLUE),(.12,1.65,EDGE),(.47,1.411,FROST)]:
                    rings(b,[(r,y-.068),(r+.034,y-.03),(r,y+.028)],t,ST,32)
                for i in range(22):
                    with b.at(r=(0,i*360/22,0)):
                        block(b,0,.325,.39,.22,1.429,.101,'a9b7bd')
                        chip(b,(0,.185,1.51),(.27,.078,.153),FROST,SN)
            if not gone:
                if not far:
                    # wind-packed snow on the outside of the mail and sabatons
                    for s in SIDES:
                        glaze(b,s*.462,.76 if kn and s<0 else .16,.327,.586 if s>0 else .491,.379,-.075)
                    if k=='b':glaze(b,.984,.83,.262,.458,.21)
                cloak(b,kn,far,{'a':'39455c','b':'63363a','c':'424659'}[k])
                harness(b,kn,far,k)
                for s in SIDES:
                    hip=np.array([s*.291,1.98-1.03*kn,0])
                    knee=np.array([s*.345,1.5,.072])
                    foot=np.array([s*.379,.59,-.037])
                    if kn:
                        knee=np.array([s*.40,1.356,.667] if s<0 else [.398,.714,.19])
                        foot=np.array([-.495,.58,.844] if s<0 else [.42,.612,-.765])
                    rod(b,[hip,knee],[.251,.193],BLUE,ME,6 if far else 16)
                    rod(b,[foot,foot*.36+knee*.64,knee],[.134,.204,.15],STEEL,ME,6 if far else 16)
                    plate(b,knee,[(-.188,.156,.156),(-.056,.211,.212,.06),(.112,.192,.172,.038),(.204,.145,.124)],STEEL,14,.073,.062)
                    plate(b,foot,[(-.05,.177,.293,.077),(.079,.188,.337,.089),(.212,.162,.182)],BLUE,14,.032)
                    if not far:
                        for u in (.245,.71,.93):
                            rod(b,[foot*(1-v)+knee*v for v in (u,u+.065)],.181 if u<.5 else .207,IRON if u<.8 else GILT,ME,14)
                        b.colbox((s*.35,1.014,.15),(.482,.97,1 if kn else .46))
                if not far:b.colbox((0,2.77-.71*kn,.017),(1.37,2.39-.62*kn,.83))
            else:
                for s in SIDES:
                    with b.at((s*.29,.546,.02),(0,s*11,0)):
                        plate(b,(0,0,0),[(-.023,.163,.375),(.007,.183,.39),(.017,.144,.354)],'243039',16,mat='cliff')
                        if not far:
                            for i in range(5):box(b,(0,.018,-.26+i*.112),(.218,.009,.03),'435264')
                rod(b,[(.85,.621,.15),(1.975,.11,1.649)],.054,OAK,WD,8)
                rod(b,[(1.876,.154,1.51),(2.01,.101,1.73),(2.25,-.069,1.98)],[.069,.12,.005],STEEL,ME,6,False)
            for i,(x,z,w,h,d) in enumerate([(-1.04,-.38,.60,2.19 if gone else 1.25,.68),(-1.05 if gone else -.642,.34,.317 if gone else .55,.63 if kn else .76,.56),(1.05 if gone else .82,-.29,.46 if gone else .65,.76 if kn else .974,.63),(.95,.619,.35,.521,.44)]):
                if far and i%2:continue
                glaze(b,x,z,w,h,d,(-.89 if gone else .153) if i==0 else -.15)
                if not far:b.colbox((x,.26+h*.47,z),(w*1.17,h*.93,d*1.2))
            if not far:
                if k in ('b','c'):
                    # Frozen overflow from the outer edge of the plinth
                    glaze(b,-.47 if kn else .55,1.424,.367,.366,.507,.085)
                for i in range(11):
                    a=i*2.4
                    chip(b,(1.19*cos(a),.51,1.19*sin(a)),(.29,.102,.27),FROST,SN,2)
                icicles(b,(-.43,.18,1.59),.51,8)
    out(b,'watch_'+k)
def watch_a():vigil('a')
def watch_b():vigil('b')
def watch_c():vigil('c')
def watch_d():vigil('d')



# Gate of drowned kings
def surf(b,x,y,z,wide,n=6):
    # calcified lips, black centres, little clutches in sheltered mortar
    for i in range(n):
        s=b.r.uniform(.064,.193)
        with b.at((x+b.r.uniform(-wide,wide),y+b.r.normal()*.139,z-.032),(90,0,0),s):
            rings(b,[(1,0),(.85,.88),(.57,1.12)],pick(b,['c3b394','aa987c','978369']),RK,6,smooth=False)
            rings(b,[(.37,1.08),(.316,1.137)],DARK,RK,6)
def gatewing(b,s,far):
    # Running bond laid from the tower. The outer ends retreat by individual courses.
    high=14 if s<0 else 10
    with b.at((11*s,0,0),(0,7,0),(s,1,1)):
        for j in range(high+2):
            y=-1.5+j+.5
            length=min(16.25,16.27*(1-max(0,(y-1)/high)**1.17)+.77*sin(j*4.7))
            if length<.61:continue
            cut=3.9<=y<=8
            if far:
                if j%2:continue
                for a,c in ([(0,4),(6,length)] if 4<=y<=7 else [(0,length)]):
                    if c>a:box(b,((a+c)/2,y+.5,0),(c-a,2,1.78),'747367' if y<3 else '938874')
            else:
                for l,u in ([(0,4),(6,length)] if cut else [(0,length)]):
                    if u<=l:continue
                    div=np.linspace(l,u,max(2,1+round((u-l)/(1.65+.25*(j%2)))))
                    div[1:-1]+=b.r.uniform(-.33,.33,len(div)-2)
                    for a,c in zip(div,div[1:]):
                        t=hexc(pick(b))*([.42,.56,.5,.72,1][min(j,4)])
                        block(b,(a+c)/2,y,c-a-.013,.995,.937+b.r.uniform(-.065,.08),1.863,t,edge=.061)
                    b.colbox(((l+u)/2,y,0),(u-l,1,1.8))
        if not far:
            for i in range(4):
                x=16.2+i*.29;y=.37-.32*i
                rockpile(b,x-.66,y,.86,.85)
            ivy(b,1.62,5.5,1.06,3.6,3,.022)
def pier(b,s,far):
    with b.at((8.6*s,0,0)):
        for j,(a,c,w) in enumerate([(-2,1.6,7.2),(1.6,2.4,6.4),(2.4,9.6,5),(9.6,10.4,5.8),(10.4,17.2,4.3),(17.2,18,5)]):
            box(b,(0,(a+c)/2,0),(w,c-a,w*.92),['4f574d','797860','827c70','aca289','898271','b7a48a'][j],ST,.061,not far)
            if not far:
                if j in (2,4):
                    for az in (0,180):
                        with b.at(r=(0,az,0)):
                            for i in range(7):
                                y=a+(c-a)*(i+.5)/7
                                for q in SIDES:
                                    block(b,q*w*.233,y,w*.46,(c-a)/7,w*.486+b.r.uniform(.02,.11),.36,pick(b))
                else:
                    box(b,(0,c-.13,0),(w+.25,.29,w*.92+.25),LIME,ST,.052)
        for q in SIDES:
            rod(b,[(2.91*q,-1,2.89),(2.65*q,7.4,2.62),(2.355*q,9.41,2.23)],[.91,.714,.104],'716d59',ST,5,False)
            if not far:
                b.colbox((2.8*q,3.4,2.69),(1.24,8.56,1.23))
                for y in (1.15,2.14,6.27,7.24):
                    box(b,(q*(2.84-.031*y),y,2.74), (1.55,.32,1.62),LIME if y>3 else '63644e',ST,.053)
                for z in SIDES:
                    x=q*1.89
                    rod(b,[(x,10.24,z*1.83),(x,16.96,z*1.83)],.369,LIME,ST,12)
                    for y in (10.62,16.91):rings(b,[(.47,y-.179),(.47,y),(.33,y+.19)],'776d5d',ST,9,(x,0,z*1.83))
                surf(b,q*1.21,1.26,3.338,.97)
                surf(b,q*1.21,2.09,3.01,1.06)
        if far:
            plate(b,(0,3.5,2.51),[(0,1.21,1.27),(1.86,1.72,1.84),(4.43,1.54,1.27)],'aca58f',mat=ST)
            box(b,(0,7.54,3),(3.68,.39,2.14),'877452')
        else:
            with b.at((0,3.6,2.5)):visage(b,1.35,20+s,'mossrock','b4af94',wear=.73)
            b.colbox((0,5.77,3.13),(3.27,4.69,1.52))
            for y,w in [(3.23,3.98),(3.51,4.41),(8.73,4.77),(9,5.21)]:
                box(b,(0,y,2.81),(w,.24,1.73),LIME,ST,.06)
            for i in range(5):
                with b.at(((i-2)*.71,9.284,2.48),(0,0,45)):
                    box(b,(0,0,0),(.39,.39,.36),BR,ME,.04)
        top=27 if s<0 else 21.4
        rings(b,[(2.27,18),(2.22,19.28),(1.37,20.043),(.132 if s<0 else .82,top)],'666355','slates',8,smooth=False)
        if not far:
            for y,w in [(18.21,2.37),(19.32,2.35),(19.6,2.03),(20.06,1.59)]:
                rings(b,[(w-.12,y-.154),(w,y),(w,y+.139)],LIME,ST,16)
            for i in range(8):
                with b.at(r=(0,i*45,0)):
                    rod(b,[(0,19.71,1.64),(0,20.06,1.46),(0,top,.126 if s<0 else .82)],[.154,.147,.071],'a0937b',ST,7)
            b.colbox((0,19,0),(3.94,2,3.94))
            b.colbox((0,(20+top)/2,0),(1.85,top-20,1.85))
def gothic(b,s,far):
    # The two arcs meet on the centreline, including the higher outer orders.
    def archpoint(t,d):
        return (s*(6.0+d)*(1-t**2.1),8.38+(9.12+d)*(.31*t+.69*sin(t*pi*.5)))
    m=5 if far else 13
    for i in range(m):
        a=i/m;c=(i+1)/m
        for d,e,z,th in ([(0,1.57,0,3.51)] if far else [(0,1.79,0,2.98),(.43,1.02,1.57,1.03),(.43,1.02,-1.57,1.03),(1.46,1.96,0,3.76)]):
            with b.at((0,0,z)):
                b.extr([archpoint(t,r) for t,r in [(a,d),(a,e),(c,e),(c,d)]],th,ST,LIME if d==.43 else pick(b),bev=.058)
                if not far:b.solids.pop()
        if not far:
            p=np.array(archpoint(a,.88));q=np.array(archpoint(c,.88))
            with b.at((*(.5*(p+q)),0),(0,0,degrees(atan2(*(q-p)[::-1])))):
                b.colbox((0,0,0),(np.linalg.norm(q-p),1.62,3.17))
    if not far:
        for z in SIDES:
            for d,w in [(.086,.152),(.39,.129),(1.19,.231),(1.82,.124)]:
                rod(b,[(*archpoint(t,d),z*(2 if d<1.21 else 1.88)) for t in np.linspace(0,1,20)],w,LIME,ST,6)
def seagate():
    b=B(331)
    for far in (False,True):
        with b.far() if far else nullcontext():
            for s in SIDES:
                gatewing(b,s,far);pier(b,s,far);gothic(b,s,far)
            box(b,(0,18.48,0),(1.52,2.45,4.64),LIME,ST,.062,not far)
            box(b,(0,.1,0),(12.6,.7,6.4),'66695b','flags',.045,not far)
            box(b,(0,-.2,4.6),(14.6,.6,3.4),'57594b','flags',.045,not far)
            for p,ro in [((-6.2,.5,-.6),(0,68,0)),((3.4,.9,9.6),(-84,24,3))]:
                with b.at(p,ro):
                    box(b,(2.9,4.6,0),(5.8,9.2,.42),'36554e',ME,.059,not far)
                    for x in (.34,5.46):
                        box(b,(x,4.6,.244),(.49,9.14,.17),'86734d',ME,.034)
                    if not far:
                        for y in (.59,3.28,5.98,8.65):
                            box(b,(2.9,y,.27),(5.74,.34,.23),'728172',ME,.04)
                            for i in range(3):chip(b,(.49+2.34*i,y,.39),(.079,.079,.06),BR,ME)
                        for y in (1.96,4.64,7.34):
                            for x in (1.61,4.19):
                                with b.at((x,y,.18),(90,0,0)):
                                    rings(b,[(.89,0),(.91,.19),(.69,.32),(.39,.35),(.18,.52)],'648173',ME,12)
            for s in SIDES:
                with b.at((s*1.51,10.44,0),(0,0,-s*14)):
                    if far:rod(b,[(0,0,0),(0,5.97,0)],.128,IRON,ME,4)
                    else:
                        for i in range(14):
                            with b.at((0,.455*i,0),(0,15+(i%2)*70,0)):
                                rod(b,[(.19*cos(a),.328*sin(a),0) for a in np.linspace(0,2*pi,10)],.069,IRON,ME,4)
            with b.at((0,8.4,0),(0,0,16)):
                for r,w,t in ([(2.7,.401,BR)] if far else [(2.7,.364,BR),(2.414,.095,'ccaa69'),(2.979,.073,'675133')]):
                    rod(b,[(r*cos(a),r*sin(a),0) for a in np.linspace(.5,5.9,17 if far else 45)],w,t,'ring',5 if far else 10)
            if not far:
                for s in SIDES:
                    for i in range(16):
                        x=s*b.r.uniform(7.82,15.6);z=b.r.uniform(3.7,11.9);k=b.r.uniform(.36,1.51)
                        with b.at((x,k*.21,z),b.r.uniform([-16,-70,-21],[16,70,21])):
                            box(b,(0,0,0),(k*1.3,k*.74,k),pick(b),RK,.069,True)
    # Salt bloom above a dark, scalloped high-water mark on both faces.
    for mesh in (b.k,b.farv):
        for piece in mesh['s']:
            x,y,z=piece['p'].transpose(2,0,1)
            tide=y+.18*np.sin(4*x+z)+.23*np.cos(x*1.75)
            fade=np.clip((3.24-tide)*.48,0,1)
            piece['c'][...,:3]*=1-fade[...,None]*[.57,.34,.24]
            piece['c'][...,:3]*=1+.27*np.exp(-((tide-3.29)/.41)**2)[...,None]
    b.mark('deep',(0,8.4,3.2));b.mark('deep',(0,7.4,-4))
    out(b,'seagate')



# The pilgrim barque
def timber(b,P,w,d,t,mat=WD):
    b.loft([(p,w*.712,d*.712,None) for p in P],mat,t,4,False,phase=pi/4)
def wreck():
    b=B(332)
    def hull(z,h,s):
        t=abs(z/15)
        w=3.7*max(.0,1-t**2.6)**.62+.10
        keel=6.6*max(0,t-.45)**2
        deck=4.3+1.7*t*t+.5*(z<-9)
        return np.array([s*w*sin(h*pi/2)**.75,keel+(deck-keel)*(1-cos(h*pi/2)),z])
    def mast(y):return np.array([.014*y,y,1.37+.054*y])
    def yard(x):return np.array([x,16.3+x*.132,2.22+x*.085])
    for far in (False,True):
        with b.far() if far else nullcontext():
            for stern,pos,rot in [(False,(0,.2,0),(0,0,-24)),(True,(1.6,.1,-1.6),(5,13,16))]:
                with b.at(pos,rot):
                    zs=np.linspace(-15,-5.56,4 if far else 8) if stern else np.linspace(-4.53,15,7 if far else 16)
                    timber(b,[hull(z,0,1) for z in zs],.49,.48,'47362a')
                    for s in SIDES:
                        for i,z in enumerate(zs):
                            end=1 if abs(z)>10 or stern else [.92,.71,.49,1.04,.79,.65][(s+i)%6]
                            P=[hull(z,h,s) for h in np.linspace(0,end,4 if far else 8)]
                            if not far or i%2==0 or (not stern and 1<=i<=3):timber(b,P,.315,.296,pick(b,['665141','513d2e','584434']))
                            if not far:
                                for k in (0,2,4):
                                    a=P[k];c=P[k+2]
                                    with b.at((a+c)/2,(0,0,degrees(atan2(*(c-a)[1::-1])))):
                                        b.colbox((0,0,0),(np.linalg.norm(c-a),.287,.304))
                                if abs(z)<10:
                                    for j in (-1,1):
                                        rod(b,[P[-2]+(0,0,j*.081),P[-1]+(0,.37*b.r.random(),j*.096)],[.088,.008],'9b764f',WD,4,False)
                        rows=3 if far else 10
                        for j in range(rows):
                            u=(j+.5)/rows
                            def plank(i):
                                f=i/(len(zs)-1)
                                return stern or f>.77 or u<.21 or (f<.21 and u<.57) or (s<0 and u<.49+.24*sin(i*.55) and (i not in (4,9) or u<.28))
                            i=0
                            while i<len(zs)-1:
                                if not plank(i):i+=1;continue
                                a=i;i+=1
                                while i<len(zs)-1 and plank(i) and (far or i-a<4):i+=1
                                P=[hull(z,u,s)+np.array([s*.147,-.061,0]) for z in zs[a:i+1]]
                                if not far and i<len(zs)-1 and not plank(i):P[-1][2]+=.91*b.r.random()
                                # Fixed orientation for the strakes, including the turn of the bilge.
                                V=[]
                                for p,z in zip(P,zs[a:i+1]):
                                    e=.50*(hull(z,(j+1)/rows,s)-hull(z,j/rows,s))
                                    d=norm(np.cross(e,[0,0,1]))*.069
                                    V.extend([p+e+d,p-e+d,p-e-d,p+e-d])
                                F=[(0,1,2,3),(-1,-2,-3,-4)]
                                for k in range(len(V)-4):
                                    v=k//4*4+(k+1)%4;F.append((k,v,v+4,k+4))
                                b.poly(V,F,WD,pick(b,['856648','856849','715543','93734d','685441']))
                                if len(F)<=14 and not far:b.solids.pop()
                        if not far:
                            for u in (.27,.82,1.005):
                                P=[hull(z,u,s) for z in zs if stern or abs(z)>=9 or u<.3]
                                timber(b,P,.247,.211,'47352c' if u<1 else '90613b')
                            for z in zs[1:-1]:
                                if not stern and z<10:continue
                                p=hull(z,.765,s)+[s*.201,0,0]
                                rod(b,[p,p+[s*.107,0,0]],.093,IRON,ME,6)
                                if not stern:
                                    rod(b,[p+[0,.27,0],p+[s*.105,.26,0],p+[s*.093,-.91,.12]],[.091,.078,.009],'535a37','moss',5)
                    if not far:
                        for i,z in enumerate(zs[:-1]):
                            if not stern and -2<z<8:continue
                            w,y,_=hull(z,.938,1)
                            beam(b,(-w,y,z),(w,y,z),.306,col=True)
                            if i%2==0 and w>.4:box(b,(0,y+.182,z+.51),(1.84*w,.145,1.24),'755237',WD,0,True)
                    if stern:
                        box(b,(0,5.9,-12.6),(3.66,.21,3.6),'755639',WD,0,not far)
                        if not far:
                            for s in SIDES:
                                beam(b,(s*1.71,6.74,-14.24),(s*1.71,6.74,-10.95),.147)
                                for z in np.linspace(-14.2,-11,6):beam(b,(s*1.71,5.76,z),(s*1.71,6.75,z),.12)
                    else:
                        rod(b,[mast(.07),mast(10),mast(21.5)],[.44,.35,.212],'795437',WD,6 if far else 24)
                        rod(b,[yard(-5.2),yard(5.4)],[.181,.126],'644229',WD,6 if far else 16)
                        rod(b,[(0,5.69,14.6),(0,8.6,19.2)],[.257,.139],OAK,WD,6 if far else 14)
                        if far:
                            for s in SIDES:rod(b,[mast(18),hull(zs[-2],.926,s)],.066,'4b3928',WD,4)
                        if not far:
                            for s in SIDES:
                                beam(b,(0,4.44,1.64),hull(zs[5],.51,s),.274,col=True)
                            b.colbox((.13,10.84,1.98),(.62,21.4,.64))
                            for y in [4.14,4.42,8.5,12.38,15.98,16.49,20.35]:
                                rod(b,[mast(y),mast(y+.165)],.48-.01*y,IRON,ME,16)
                            for p,q in [(mast(20.45),[0,8.6,19.18]),(mast(20.39),yard(-5)),(mast(20.39),yard(5)),(yard(-5),hull(11,.968,-1))]+[(mast(16),hull(zs[i],[.92,.71,.49,1.04,.79,.65][(s+i)%6] if i<11 else .98,s)) for s in SIDES for i in (3,9,13)]:
                                rod(b,[p,(p+q)*.5-[0,.37,0],q],.044,'584431',WD,5)
                            rod(b,[(0,5.38,14.9),(0,6.13,15.78),(0,7.44,16.06),(0,7.97,16.66)],[.528,.398,.37,.053],'886649',WD,10)
                            with b.at((0,6.93,16.15),(18,0,0)):
                                plate(b,(0,0,0),[(.016,.113,.311),(.38,.302,.413),(.691,.248,.332),(.823,.109,.114)],'a58159',16,.064,mat=WD)
                                for s in SIDES:
                                    rod(b,[(s*.027,.51,.416),(s*.21,.53,.268)],.031,BR,ME)
                                    rod(b,[(s*.17,.4,.324),(s*.252,.163,.253),(s*.073,-.264,.16)],[.095,.108,.04],OAK,WD,9)
                        # Cloth hangs in curling tongues from the split yard.
                        widths=np.linspace(-4.87,4.88,8)
                        for j,l in enumerate([4.82,5.86,2.99,1.92,6.84,5.49,2.39]):
                            if far and j==3:continue
                            R=[]
                            for v in np.linspace(0,1,2 if far else 7):
                                R.append([yard(widths[j]+1.395*f-v*v*(f-.51)*.59)+[v*.96,-l*v+.61*sin(16*f+j)*v**4,.036+v*(.36+.39*sin(5*f+v*4))] for f in np.linspace(0,1,2 if far else 5)])
                            R=np.array(R);t=pick(b,['a08e70','958260','8a795d','734537'])
                            skin(b,R,'fabric',t)
                            if not far:
                                skin(b,R[:,::-1]+[0,0,.042],'fabric',t)
                                for q in [R[:,0],R[::-1,-1],R[-1],R[0,::-1]]:skin(b,np.stack([q,q+[0,0,.042]]),'fabric',t)
            if not far:
                for x,z,k,a in [(5.69,3.17,1.07,18),(6.9,4.2,.75,50),(4.9,5.6,.85,-12),(7.7,.2,.65,5),(-5.,-7,.85,35)]:
                    with b.at((x,k*.42,z),(0,a,0),k):
                        box(b,(0,0,0),(1.25,1,1),'88623d',WD,.035,True)
                        for s in SIDES:box(b,(s*.44,0,0),(.096,1.046,1.063),IRON,ME)
                        beam(b,(-.52,-.39,.507),(.52,.39,.507),.104)
                for i in range(7):
                    with b.at((6.3+b.r.normal()*1.29,.25,-1.6+b.r.normal()*1.55),(0,i*77,84)):
                        rings(b,[(.17,-.44),(.307,-.19),(.31,.11),(.12,.32),(.149,.46)],'925635','plaster',10)
            with b.at((5.8,1.6,3.2)):
                rings(b,[(.23,-.56),(.198,-.377),(.12,-.264)],IRON,ME,8)
                rings(b,[(.21,.213),(.23,.30),(.084,.39)],IRON,ME,8)
                b.cyl((0,-.32,0),(0,.23,0),.15,.144,'paint','ec9e47',8,emit=.93)
                for s in SIDES:box(b,(s*.163,-.036,0),(.052,.586,.053),IRON,ME)
    b.mark('lantern',(5.8,1.6,3.2));out(b,'wreck')


def sector(b,lo,hi,a,c,y,t,mat='flags',bevel=.024,n=5,damage=0):
    """A paving stone. Tessellate the curved face across the bed, never fan a concave polygon."""
    A=np.linspace(a,c,n)
    e=min(bevel,(hi-lo)*.19)
    P=[]
    for r,h,f in [(lo,-.13,0),(lo,y-e,0),(lo+e,y,e),(hi-e,y,e),(hi,y-e,0),(hi,-.13,0),(lo,-.13,0)]:
        u=A+np.linspace(f,-f,n)/max(.3,r)
        R=r+b.r.uniform(-damage,damage,n)
        P.append(np.stack([R*np.cos(u),u*0+h,R*np.sin(u)],1))
    P=np.array(P)
    skin(b,P,mat,t,flat=True)
    for q in [P[:,0],P[::-1,-1]]:
        b.tri([[q.mean(0),v,u] for u,v in zip(q,q[1:])],None,None,mat,t)
def waking():
    b=B(251);r=b.r
    # The original 20-sided walk surface with its very shallow centre rise
    V=[(cos(a)*q,y,sin(a)*q) for q,y in [(4.05,-.30),(3.7,.03)] for a in np.arange(20)*pi/10]+[(0,.05,0)]
    with b.collide():
        b.poly(V,[(i,(i+1)%20,(i+1)%20+20,i+20) for i in range(20)]+[(i+20,(i+1)%20+20,40) for i in range(20)],'dirt','675545')
    candles=[(cos(.44)*3.2,sin(.44)*3.2),(cos(4.1)*3.3,sin(4.1)*3.3)]
    for far in (False,True):
        with b.far() if far else nullcontext():
            if far:rings(b,[(4.05,-.3),(3.72,.034),(3.65,.098)],'817465','flags',20)
            rings(b,[(.78,-.1),(.78,.13),(.74,.15),(.009,.155)],'918979','flags',16 if far else 40)
            if not far:
                for i,(lo,hi,num) in enumerate([(.80,1.721,7),(1.735,2.02,18),(2.04,3,13),(3.02,3.72,19)]):
                    phase=r.random()
                    for j in range(num):
                        a=(j+phase)*2*pi/num;c=a+2*pi/num
                        if i==3 and j in (3,4,12,14,17):continue
                        y=.12-.041*(i==3)*r.random()+r.uniform(-.006,.009)
                        t=pick(b,['938875','958d7e','897e6e','827b70','a69a83']) if i!=1 else '4d4640'
                        sector(b,lo,hi,a+.003,c-.003,y,t,n=6,damage=.014)
                        if i!=1 and j%3!=1:
                            R=np.linspace(lo+.02,hi-.03,7)
                            pts=[(q*cos(u),y,q*sin(u)) for q,u in zip(R,np.linspace(a+.08,c-.17,7)+r.normal(0,.017,7))]
                            rod(b,pts,[.013,.021,.018,.012,.02,.013,.005],'4c4336','crack',4,False)
                        if i==2:
                            with b.at(r=(0,-degrees((a+c)/2),0)):
                                for s in SIDES:
                                    beam(b,(2.167,y,.0),(2.42,y,s*.164),.041,'796443','gold')
                                    beam(b,(2.42,y,s*.164),(2.855,y,0),.043,'746043','gold')
                                chip(b,(2.432,y,.0),(.078,.023,.049),BR,ME)
                for i in range(5):
                    with b.at(r=(0,72*i,0)):
                        beam(b,(.077,.153,0),(.46,.153,.097),.024,'806c44','gold')
                        beam(b,(.46,.153,.097),(.34,.153,.176),.023,'806c44','gold')
                for rad in (.588,.672,1.653,2.12,2.929):
                    y=.15 if rad<1 else .124
                    rod(b,[(rad*cos(a),y,rad*sin(a)) for a in np.linspace(.4,5.62,45)],.018,'685538','gold',5)
            for i in range(30):
                a=.4+i*pi/18
                if far:sector(b,1.808,1.956,a,a+pi/18,.148,'bc9555','gold',.005,2)
                else:
                    thickness=.06*r.uniform(.37,1.19)
                    sector(b,1.883-thickness,1.883+thickness,a+.003,a+.167,.146,pick(b,['b89857','b7904f','ac8447','c6a661']),'gold',.009,4,.012)
            if not far:
                for i in range(24):
                    a=r.uniform(0,6.28);radius=r.uniform(3.48,3.857)
                    chip(b,(radius*cos(a),.003,radius*sin(a)),(.156,.082,.117),pick(b))
                for x,z in candles:
                    for i in range(5):
                        chip(b,(x+.25*cos(i),.109,z+.169*sin(i)),(.138,.041,.091),'bfa882','plaster')
            for i,(x,z) in enumerate(candles):
                if not far:b.mark('candle',(x,.5,z))
                for j,(dx,dz,h) in enumerate([(0,0,.32),(.217,-.021,.174),(-.086,.199,.224),(-.19,.026,.116)]):
                    if far and j:continue
                    with b.at((x+dx,0,z+dz)):
                        wax='d9c296'
                        rings(b,[(.132,.035),(.125,.129),(.081,.161),(.075,h+.102),(.047,h+.089)],wax,'plaster',7 if far else 15)
                        if not far:
                            for a in (0,.96,2.43,4.623):
                                u=.076*cos(a);v=.076*sin(a)
                                rod(b,[(u,h+.091,v),(u,h*r.uniform(.49,.85)+.1,v)],[.019,.012],wax,'plaster',6)
                            rod(b,[(0,h+.084,0),(0,h+.166,0)],.009,DARK,WD,5)
                        if j==0:b.loft([((0,.119+h,0),.012,.012),((0,.167+h,0),.029,.031),((.016,.224+h,0),.002,.002)],'paint','f6a544',7,emit=1)
    out(b,'waking')




# Sea beds and desert escarpments
BLUFFS=[('bluff_a',-16,11.3,-9,9.3,10.3,10),('bluff_b',-22.7,18,-13.9,14.5,16.7,14),('bluff_c',-8.4,7,-6,6.2,5.6,7),('bluff_red',-24.3,17,-10.4,16.4,22.5,18),('bluff_red_b',-17.1,9.8,-10.5,11.1,13.1,12)]
def scarp(index):
    name,x0,x1,z0,z1,H,beds=BLUFFS[index]
    b=B(701+index);r=b.r
    arid=index>2
    mat='redrock' if arid else 'crag'
    palette=['8f5540','a66346','b97752','ae6a45','92593e','bb825f'] if arid else ['797468','918975','8e887b','797569','978d7b','827c70']
    top='be8962' if arid else '7c794f'
    W=(x1-x0)*.394;D=(z1-z0)*.39
    m=4*(13 if beds>14 else 17)
    # Joint families survive through many beds. Slightly twisted planes split the face.
    t=r.uniform(.66,1.33,m//4)
    starts=np.r_[0,np.cumsum(t)/sum(t)*2*pi]
    A=np.array([a+(c-a)*u for a,c in zip(starts,starts[1:]) for u in (0,.14,.63,.88)])
    phase=r.uniform(0,6.28,6)
    radial=1+.098*np.cos(3*A+phase[0])+.123*np.sin(2*A+phase[1])+.082*np.cos(5*A+phase[2])
    radial+=np.repeat(r.normal(0,.083,m//4),4)
    seam=np.tile([.88,.986,1.02,.992],m//4)
    g=r.uniform(.42,1.61,beds)
    levels=np.r_[0,np.cumsum(g)*H/sum(g)]
    Y=[];X=[];Z=[];C=[]
    # Irregular beds thin and drop away into secondary summits.
    crown=.74+.18*np.cos(A+phase[4])+.073*np.cos(3*A+phase[3])+.064*np.sin(6*A+phase[2])
    crown=.32+.68*np.clip(crown,.49,1.)
    def profile(k,y,f,lum,t,soft=0):
        v=max(0,y/H)
        tilt=H*(.034*np.sin(A+phase[3])+.019*np.sin(5*A+phase[4])+.009*np.sin(7*A+v*6))
        angle=A+.017*sin(k*.73)+.12*v
        x=W*(np.sin(angle)*f-.38*v**1.19)
        z=D*(np.cos(angle)*f+.13*v)
        if y>0:
            y=y*(crown*(1-soft)+(crown.mean()+.05+.035*np.sin(2*A+phase[1])+.025*np.sin(3*A+phase[5]))*soft)+(tilt+r.normal(0,.018,m))*min(y*.7,1.)*(1-soft)
        X.append(x);Y.append(y+0*A);Z.append(z)
        C.append(hexc(t)*(lum*r.uniform(.89,1.07,m)*seam**(4*(1-soft)))[:,None])
    R=radial*seam
    profile(-1,-4,R*1.13,.44,palette[0])
    profile(0,0,R*1.032,.7,palette[0])
    roll=np.zeros(m)
    for k,(y,hi) in enumerate(zip(levels,levels[1:])):
        v=k/beds;t=palette[(index+k//2)%6]
        delta=hi-y
        slope=(.5+.5*np.sin(A+phase[1]+1.5))**2
        lip=(1-.18*v-.22*v**3-.46*(1-(1-v)**3)*slope)
        roll=roll*.68+np.repeat(r.uniform(-.056,.056,m//4),4)
        f=R*lip+roll+.033*np.sin(4*A+.64*k)
        f=np.maximum(f,.235)
        fault=np.clip(.33+.44*np.sin(A*3+k*.89)+.23*np.cos(A*7-k*2.1),.06,1.05)
        for u,w,l in [(0,-.035,.71),(.14,-.006,.92),(.65,.018,1),(.86,.017,1.04),(1,-.018,1.04)]:
            h=y+delta*u
            Q=f+w*fault+r.normal(0,.012,m)-(.10*u*u if k==beds-1 else 0)
            profile(k,h,Q,1+(l-1)*fault,top if u==1 and k==beds-1 else t)
    # Break the summit into successively softer lobes.
    # Turf runs over the joints: each ring inward forgets a little more of the pleats in the face below.
    calm=lambda a,n:sum(np.roll(a,i) for i in range(-n,n+1))/(2*n+1)
    for v,l,n,s in [(.86,1.0,3,.45),(.62,1.05,7,.85),(.34,1.08,10,1.)]:
        profile(beds-1,H,(calm(f,n)-.05)*v,l,top,s)
    P=np.stack([X,Y,Z],-1);C=np.array(C)
    P[:,:,1]=np.minimum(H,np.maximum.accumulate(P[:,:,1],axis=0))
    # Keep the crest soft and break up the longer exposed planes.
    for j in range(-3,0):
        P[j,:,1]-=r.uniform(.005,.028,m)*H
    def shell(p,c):
        skin(b,p,mat,c,wrap=True,flat=True)
        for row,t in [(p[0,::-1],palette[0]),(p[-1],top)]:
            b.tri([[row.mean(0),u,v] for u,v in zip(row,np.roll(row,-1,0))],None,None,mat,t)
    shell(P,C)
    for i in range(42):
        k=r.integers(1,beds);j=r.integers(m)
        p=P[4+k*5,j]
        q=r.uniform(.11,.55)
        chip(b,p,(1.3*q,.65*q,1.2*q),pick(b,palette),mat)
    # Closed boxes follow each shelf, remaining entirely independent of the render tessellation.
    for k in range(beds):
        row=P[6+5*k];center=row.mean(0)
        for i in range(0,m,4):
            tip=row[i:i+4].mean(0)
            v=tip-center;l=np.hypot(v[0],v[2])
            width=max(.45,np.linalg.norm(row[i-1]-row[i+3])*.86)
            bottom=-4 if not k else min(tip[1]-.28,P[1+5*k,i:i+4,1].mean()-.18)
            with b.at(((center[0]+tip[0])*.5,(bottom+tip[1])*.5,(center[2]+tip[2])*.5),(0,degrees(atan2(v[0],v[2])),0)):
                b.colbox((0,0,0),(width,tip[1]-bottom,l))
    for mult,y in [(.47,H*.889),(.31,H*.941),(.16,H*.991)]:
        b.colbox((-.38*W,y*.5,.13*D),(W*mult,y,D*mult))
    # Accessible toes and overlapping fallen shelves on the front quarter.
    shelves=[]
    for i in range(int(np.ceil(H/1.18))):
        v=(i+1)/np.ceil(H/1.18)
        y=v*H
        a=.88-.96*v
        j=int(np.argmin(abs((A-a+pi)%(2*pi)-pi)))
        q=P[:,j]
        x,z=[np.interp(y,q[:,1],q[:,ax]) for ax in (0,2)]
        if shelves:
            dx,dz=x-shelves[-1][0],z-shelves[-1][2]
            lim=min(1,2.13/(np.hypot(dx,dz)+.0001))
            x=shelves[-1][0]+lim*dx;z=shelves[-1][2]+lim*dz
        w=1.37+.044*W;d=1.39+.052*D
        shelves.append((x,y,z))
        # A broken cap with its tail let into the bed. Keep a level spot for the landing.
        t=pick(b,palette);u=np.arange(9)*2*pi/9
        radial=r.uniform(.74,1.14,9)
        R=[]
        for h,f in [(-1.59,.94),(-.81,1.01),(-.48,.964),(-.27,1.036),(-.165,1.02),(0,.82)]:
            faults=radial*f+r.uniform(-.052,.052,9)
            tilt=(.08+.1*abs(h))*np.sin(u+2*i)
            dx=w*(1.19+.22*sin(i*1.9))*faults*np.sin(u+.16*i)+.23*h
            dz=d*faults*np.cos(u+.16*i)-.47+.19*h
            R.append(np.stack([x+dx,y+h+r.uniform(-.051,.021,9)+tilt,z+dz],1))
        col=hexc(t)*np.array([.64,.91,.65,.94,1.05,1.15])[:,None,None]
        skin(b,np.array(R),mat,np.broadcast_to(col,(6,9,3)),wrap=True,flat=True)
        for row in [R[0][::-1],R[-1]]:
            b.tri([[row.mean(0),p,q] for p,q in zip(row,np.roll(row,-1,0))],None,None,mat,t)
        b.colbox((x,y-.79,z-.36),(w*1.25,1.59,d*1.26))
    talus=[]
    for i in range(62):
        j=r.integers(m)
        x,y,z=P[1,j]
        a=A[j]
        q=r.uniform(.42,1.48)*D*.135
        x+=q*.65*sin(a);z+=q*.65*cos(a)
        talus.append((x,z,q))
        t=pick(b,palette)
        chip(b,(x,.17*q,z),(q*1.25,q*.85,q*.986),t,mat,2 if i<10 else 1)
        if q>.63:b.colbox((x,.17*q,z),(1.63*q,1.07*q,1.46*q))
    with b.far():
        # Sample both the projecting lip and the setback, even on the smallest knoll.
        take=[0,1]+[j for k in range(beds) for j in (3+5*k,5+5*k)]+[-3,-2]
        sub=3 if beds<12 else 4
        shell(P[take,::sub],C[take,::sub])
        for x,y,z in shelves[::3]:chip(b,(x,y-.7,z-.49),(1.8,.94,1.48),palette[2],mat)
        for x,z,q in talus[:10]:
            chip(b,(x,.17*q,z),(q*1.25,q*.85,q*.986),palette[1],mat)
    # Match the hand-placed extents after scattering, including the colliders.
    V=np.concatenate([d['p'] for d in b.k['s']]).reshape(-1,3)
    lo=V.min(0);hi=V.max(0)
    scale=np.array([x1-x0,H+4,z1-z0])/(hi-lo)
    shift=np.array([x0,-4,z0])-lo*scale
    for d in b.k['s']+b.farv['s']:
        d['p']=d['p']*scale+shift
        d['n']=norm(d['n']/scale)
    b.col=[v*scale+shift for v in b.col]
    out(b,name)
def bluff_a():scarp(0)
def bluff_b():scarp(1)
def bluff_c():scarp(2)
def bluff_red():scarp(3)
def bluff_red_b():scarp(4)

JOBS=(rampart,rampart_b,rampart_c,rampart_d,rampart_e,rampart_f,watch_a,watch_b,watch_c,watch_d,seagate,wreck,waking,bluff_a,bluff_b,bluff_c,bluff_red,bluff_red_b)
if __name__=='__main__':
    for make in JOBS:make()











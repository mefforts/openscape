"""Hollowcrown Keep. Local units: ground y=0, gate toward +z. Every room is enterable; shelf contents are real meshes."""
from kit import *
from visage import visage
ST='castle';FL='flagstone';WD='planks';TR='d8d0c4'
BK=['7a2830','2c4a6a','3c5c3a','8a6a34','4a3058','24424a','903c28','c0a878','2e2e38','6a4426']
BRK='brick'
def torch(b,p,yaw=0,warm=True):
    with b.at(p,(0,yaw,0)): b.box((0,-.1,.06),(.12,.3,.12),'brushed','2c2a2e',.02);b.cyl((0,-.12,.16),(0,.22,.26),.03,.045,WD,'6a4428',6);b.cyl((0,.18,.25),(0,.27,.27),.075,.085,'brushed','3a363a',7);b.rock((0,.27,.27),(.05,.03,.05),'paint','ff7a28',1,0,3,2,emit=2.);b.flame((0,.24,.27),.22,.52);b.mark('fire',(0,.45,.35))
def candle(b,p,h=.16): b.cyl(p,(p[0],p[1]+h,p[2]),.02,.018,'plaster','f8ecd0',5);b.loft([((p[0],p[1]+h,p[2]),.008,.008),((p[0],p[1]+h+.03,p[2]),.014,.014),((p[0],p[1]+h+.075,p[2]),.002,.002)],'paint','ffb04a',5,emit=3.)
def chandelier(b,p,R=1.5,drop=4):
    with b.at(p):
        b.cyl((0,0,0),(0,drop,0),.025,.025,'brushed','3a363a',4);n=12
        for i in range(n):
            a,c=i/n*6.283,(i+1)/n*6.283;b.cyl((np.cos(a)*R,0,np.sin(a)*R),(np.cos(c)*R,0,np.sin(c)*R),.06,.06,'brushed','4a443c',5)
            if i%2==0: candle(b,(np.cos(a)*R,.05,np.sin(a)*R),.2)
            if i%3==0: b.cyl((np.cos(a)*R,0,np.sin(a)*R),(0,1.4,0),.02,.02,'brushed','3a363a',4)
        b.mark('warm',(0,-.5,0))
MUTE={'8a2c34':'5e2226','8a2430':'561c22','2c4a6a':'28384a'}
def ringmark(b,p,R,t,c='b89858',layer='gold',gap=(200,262),n=26,emit=0.):
    """the broken ring: heraldry of the keep, struck in one line with a piece missing"""
    A=[a for a in np.linspace(gap[1],gap[0]+360,n)];b.loft([((p[0]+np.cos(np.radians(a))*R,p[1]+np.sin(np.radians(a))*R,p[2]),t*(.35+.65*np.sin(np.pi*min(i,n-1-i)/(n-1))**.5),t*.5) for i,a in enumerate(A)],layer,c,5,emit=emit)
def banner(b,p,yaw,w,h,c1,c2):
    """heavy cloth in folds, a trim, and a hem that has been through a war"""
    c1=MUTE.get(c1,c1);r=np.random.default_rng(int(abs(p[0]*7+p[1]*3+p[2]*11)))
    with b.at(p,(0,yaw,0)):
        b.cyl((-w/2-.15,0,.12),(w/2+.15,0,.12),.04,.04,'gold','a08858',6);nx,ny=8,7;V=[];ph=r.random()*6
        for i in range(ny+1):
            for j in range(nx+1):
                u=j/nx-.5;v=i/ny;y=-h*v
                if i==ny: y-=w*(.42-abs(u)*.8)+r.random()*.28*w-(.55*w if r.random()<.22 else 0)
                V.append((u*w*(1-.05*np.sin(v*3)),y,.14+.055*np.sin(u*15+ph+v*1.5)*(.25+.75*v)+.03*np.sin(v*5+ph)))
        F=[(i*(nx+1)+j,(i+1)*(nx+1)+j,(i+1)*(nx+1)+j+1,i*(nx+1)+j+1) for i in range(ny) for j in range(nx)];b.poly(V,F,'fabric',c1,orient=False);b.poly(V,[f[::-1] for f in F],'fabric',c1,orient=False)
        for s in(-1,1): b.poly([(s*(w/2-q*w),-h*k,.215) for q in(.03,.075) for k in(.01,.92)],[(0,1,3,2),(2,3,1,0)],'gold','8a7448',orient=False)
        ringmark(b,(0,-h*.40,.23),w*.29,w*.035,'b09458');b.box((0,-h*.40-w*.06,.23),(w*.035,w*.62,.02),'gold','b09458')
def book(b,p,h,d,t,c,lean=0,layer='leather'):
    """spine, boards and page block: only the faces a reader can see"""
    with b.at(p,(0,0,lean)):
        z=d/2;V=[(0,0,z),(t,0,z),(t,h,z),(0,h,z),(0,0,-z),(t,0,-z),(t,h,-z),(0,h,-z)];b.poly(V,[(0,1,2,3),(1,5,6,2),(4,0,3,7)],layer,c)
        V=[(t*.14,h-.008,z-.008),(t*.86,h-.008,z-.008),(t*.86,h-.008,-z),(t*.14,h-.008,-z)];b.poly(V,[(3,2,1,0)],'plaster','f0e4c4',orient=False)
        if b.r.random()<.45: y=h*.72;b.poly([(-.001,y,z+.002),(t+.001,y,z+.002),(t+.001,y+h*.05,z+.002),(-.001,y+h*.05,z+.002)],[(0,1,2,3)],'gold','ffffff',orient=False)
def spines(b,bk):
    """a row of books as spine, top and sides only; the spine's normals are splayed so a flat quad shades round"""
    if not bk: return
    a=np.array([q[:6] for q in bk],float);col=np.array([hexc(q[6]) if isinstance(q[6],str) else q[6] for q in bk],float);x,y,z,t,h,le=a.T
    def quad(P,N,c,layer): # P (4,n,3)
        P=np.array(P);n=P.shape[1];N=np.array(N,float);N=np.broadcast_to(N[:,None],(4,n,3));T=np.concatenate([P[[0,1,2]],P[[0,2,3]]],1).transpose(1,0,2);M=np.concatenate([N[[0,1,2]],N[[0,2,3]]],1).transpose(1,0,2);b.tri(T,M,None,layer,np.repeat(np.concatenate([c,c])[:,None],3,1))
    v=lambda X,Y,Z:np.stack([X,Y,Z],-1);x1=x+t;y1=y+h
    quad([v(x+le*0,y,z),v(x1,y,z),v(x1+le,y1,z),v(x+le,y1,z)],[(-.62,0,.78),(.62,0,.78),(.62,0,.78),(-.62,0,.78)],col,'leather')
    quad([v(x+le,y1,z),v(x1+le,y1,z),v(x1+le,y1,z-.24),v(x+le,y1,z-.24)],[(0,1,0)]*4,np.tile(hexc('d8c8a4'),(len(x),1)),'plaster')
    for X,s_ in((x,-1),(x1,1)):
        P=[v(X,y+h*.45,z),v(X+le,y1,z),v(X+le,y1,z-.24),v(X,y+h*.45,z-.24)];quad(P if s_<0 else P[::-1],[(s_,0,0)]*4,col*.8,'leather')
    k=np.random.default_rng(len(bk)).random(len(x))<.45
    if k.any():
        for u in(.18,.80): yy=(y+h*u)[k];e=.012;w=le[k]*u;quad([v(x[k]+w,yy,z[k]+.003),v(x1[k]+w,yy,z[k]+.003),v(x1[k]+w,yy+e,z[k]+.003),v(x[k]+w,yy+e,z[k]+.003)],[(-.62,0,.78),(.62,0,.78),(.62,0,.78),(-.62,0,.78)],np.tile(hexc('d8b068'),(k.sum(),1)),'gold')
def shelf(b,p,yaw,w=2.4,h=3.2,seed=0):
    r=np.random.default_rng(seed)
    with b.at(p,(0,yaw,0)):
        b.colbox((0,h/2,0),(w,h,.42));o=b.solid;b.solid=False
        for x in(-w/2,w/2): b.box((x,h/2,0),(.07,h,.42),WD,'8a5c3c')
        b.box((0,h/2,-.19),(w,h,.03),WD,'5c3c28');b.box((0,h+.05,.02),(w+.2,.12,.5),WD,'9a6a44',.03);b.box((0,.06,.01),(w,.12,.44),WD,'7a5034',.01);n=int(h/.42);BKS=[]
        for i in range(n):
            y=.14+i*(h-.2)/n;b.box((0,y,0),(w-.06,.035,.38),WD,'9a6a44');x=-w/2+.06;top=(h-.2)/n-.07
            while x<w/2-.12:
                if r.random()<.05: # curios between the books
                    k=r.integers(3);c=(x+.1,y+.02,.03)
                    if k==0: b.lathe([(.05,0),(.07,.05),(.03,.12),(.035,.16)],'paint',['3a5a62','6a3a30','8a7040'][int(r.integers(3))],7,c)
                    elif k==1: b.rock((c[0],c[1]+.06,c[2]),(.06,.07,.06),'gold','c8a058',1,0,3,3)
                    else: b.box((c[0],c[1]+.05,c[2]),(.13,.1,.12),WD,'c08850',.01)
                    x+=.24;continue
                t=.03+.045*r.random();hh=top*(.62+.36*r.random());BKS.append((x,y+.018,.145+.05*r.random(),t,hh,.05 if r.random()<.05 else 0.,hexc(BK[r.integers(len(BK))])*(.75+.4*r.random())));x+=t+.003
        spines(b,BKS);b.solid=o;b.mark('read',(0,1.4,.6))
def table(b,p,yaw,L_,w=1.1,h=.82,feast=False,bench=True):
    with b.at(p,(0,yaw,0)):
        b.colbox((0,h/2,0),(w,h,L_));o=b.solid;b.solid=False
        for i in range(4): b.box((-w/2+w*(i+.5)/4,h,0),(w/4-.012,.08,L_),WD,hexc('b08050')*(.85+.3*b.r.random()),.012)
        for z in np.linspace(-L_/2+.4,L_/2-.4,max(2,int(L_/2.4))): b.box((0,h/2,z),(w*.7,.1,.12),WD,'7a5236',.02);[b.box((x*w*.32,h/2,z),(.12,h,.14),WD,'7a5236',.02) for x in(-1,1)]
        if bench:
            for x in(-1,1): b.box((x*(w/2+.42),.46,0),(.36,.07,L_-.3),WD,'9a6c44',.015);[b.box((x*(w/2+.42),.22,z),(.28,.44,.09),WD,'7a5236') for z in(-L_/2+.6,0,L_/2-.6)]
        if feast:
            for i,z in enumerate(np.arange(-L_/2+.5,L_/2-.3,.72)):
                for x in(-1,1): c=(x*w*.3,h+.04,z);b.lathe([(.05,0),(.13,.02),(.12,.022)],'brushed','d8d4cc',9,c);b.lathe([(.035,0),(.012,.03),(.012,.09),(.04,.12),(.042,.19),(.034,.19)],'gold','ffffff',7,(x*w*.17,h+.04,z+.2));b.r.random()<.6 and b.rock((c[0],h+.09,z),(.07,.045,.05),'leather',['c88a4c','8a3a2c','d0a868'][b.r.integers(3)],1,.2,2,2)
                k=i%4;c=(0,h+.04,z+.1)
                if k==0: b.lathe([(.06,0),(.17,.07),(.19,.10)],WD,'8a5a38',9,c);[b.rock((np.cos(a)*.07,h+.13,z+.1+np.sin(a)*.07),(.045,.045,.045),'paint',['c83a30','d8a030','6a9a3a'][j%3],1,0,3,0) for j,a in enumerate(np.linspace(0,5.3,6))]
                elif k==1: b.lathe([(.05,0),(.07,.012),(.015,.03),(.015,.2),(.04,.22)],'gold','ffffff',7,c);candle(b,(0,h+.25,z+.1))
                elif k==2: b.rock((0,h+.12,z+.1),(.15,.10,.24),'leather','d0924c',2,.15,3,4)
                else: b.lathe([(.07,0),(.10,.08),(.09,.2),(.05,.26),(.06,.3)],'leather','a87858',8,c)
        b.solid=o
def chair(b,p,yaw,c='8a5c3c',k=1.):
    with b.at(p,(0,yaw,0),k): b.box((0,.46,0),(.48,.06,.48),WD,c,.01);[b.box((x*.2,.23,z*.2),(.055,.46,.055),WD,c) for x in(-1,1) for z in(-1,1)];b.box((0,.85,-.21),(.44,.5,.05),WD,c,.015);[b.box((x*.21,.8,-.21),(.055,.75,.055),WD,c,.01) for x in(-1,1)];b.box((0,.505,.0),(.42,.05,.42),'fabric','8a2c34',.02)
def crenel(b,p0,p1,y,th=.6,side=0,tint='ffffff'):
    p0=np.array(p0,float);p1=np.array(p1,float);d=p1-p0;L_=np.hypot(*d);n=max(2,int(L_/2.1))
    with b.at((p0[0],y,p0[1]),(0,np.degrees(np.arctan2(-d[1],d[0])),0)):
        b.box((L_/2,.4,side),(L_,.8,th),ST,tint);
        for i in range(n): x=L_*(i+.5)/n;b.box((x,1.25,side),(L_/n*.56,.95,th),ST,tint);b.box((x,1.77,side),(L_/n*.62,.12,th+.14),ST,'d8d4d0')
        for i in range(int(L_/2.1)): b.box(((i+.5)*L_/int(L_/2.1),-.3,side+np.sign(side)*.32),(.34,.55,.5),ST,'c8c0b4')
def cone(b,c,y,R,H,n=12,tint='ffffff'):
    b.loft([((c[0],y,c[1]),R*1.18,R*1.18),((c[0],y+H*.12,c[1]),R*.94,R*.94),((c[0],y+H*.5,c[1]),R*.50,R*.50),((c[0],y+H,c[1]),.05,.05)],'slate',tint,n,smooth=False);b.lathe([(.10,0),(.22,.3),(.06,.6),(.02,1.9)],'gold','ffffff',7,(c[0],y+H-.2,c[1]))
def flag(b,p,c,h=3.4):
    b.cyl(p,(p[0],p[1]+h,p[2]),.05,.035,WD,'8a6844',5);V=[];n=6
    for i in range(n+1): x=.05+i*.42;V+=[(p[0]+x,p[1]+h-.1-.03*i,p[2]+.16*np.sin(i*1.1)),(p[0]+x,p[1]+h-1.2+.08*i,p[2]+.16*np.sin(i*1.1+.3))]
    F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)];b.poly(V,F+[f[::-1] for f in F],'fabric',c,orient=False)
def towertop(b,c,y,R,style,n=14):
    """what a tower wears: cone | bell | dormer | hoard (a timber fighting gallery) | ruin (roofless, half mended). Returns the height of its tip"""
    x,z=c;TM='6a4630'
    if style=='bell':
        b.lathe([(R+1.9,0),(R+1.2,.7),(R*.95,1.7),(R*.86,3.0),(R*.80,R*.72),(R*.55,R*1.02),(R*.30,R*1.22),(R*.26,R*1.42),(R*.40,R*1.50)],'slate','9ab4a8',n,(x,y,z));[b.box((x+np.cos(a)*R*.27,y+R*1.62,z+np.sin(a)*R*.27),(.22,R*.36,.22),ST,'e8e0d4',.02) for a in np.arange(6)*np.pi/3];b.lathe([(R*.42,R*1.78),(R*.36,R*1.92),(R*.16,R*2.1),(.05,R*2.6)],'slate','9ab4a8',9,(x,y,z));b.lathe([(.10,0),(.26,.35),(.06,.7),(.02,2.)],'gold','ffffff',7,(x,y+R*2.55,z));return y+R*2.5
    if style=='hoard':
        b.lathe([(R+1.7,-1.6),(R+1.75,1.1)],WD,'8a6446',n,(x,y,z),smooth=False,cap=False);b.lathe([(R+1.9,-1.75),(R+1.9,-1.5)],WD,TM,n,(x,y,z),smooth=False);b.lathe([(R+1.85,1.1),(R+1.85,1.35)],WD,TM,n,(x,y,z),smooth=False,cap=False)
        for i in range(n): a=(i)/n*2*np.pi;c_,s_=np.cos(a),np.sin(a);b.box((x+c_*(R+1.62),y+1.2,z+s_*(R+1.62)),(.22,2.5,.22),WD,TM);b.loft([((x+c_*(R+.4),y-3.4,z+s_*(R+.4)),.13,.13),((x+c_*(R+1.6),y-1.7,z+s_*(R+1.6)),.13,.13)],WD,TM,4,smooth=False)
        b.loft([((x,y+2.3,z),R+2.7,R+2.7),((x,y+2.5+R*.55,z),R*.62,R*.62),((x,y+2.6+R*1.25,z),.1,.1)],'shingle','b0a08c',n,smooth=False);b.lathe([(.10,0),(.22,.3),(.06,.6),(.02,1.5)],'brushed','4a464c',7,(x,y+2.4+R*1.25,z));return y+2.6+R*1.25
    if style=='ruin':
        for i in range(n):
            a0,a1=i/n*2*np.pi,(i+1)/n*2*np.pi;q=lambda a,k=.75:(x+np.cos(a)*(R+k),z+np.sin(a)*(R+k));h=[2.6,2.1,1.3,.7,.35,.2,.5,.9,1.6,2.7,3.6,4.3,4.0,3.3][i%14];wall(b,q(a0),q(a1),y,y+h,.75,'rubble' if 3<=i<=7 else ST,'d8ccbc' if 3<=i<=7 else 'e8e0d4');m=(a0+a1)/2;b.box((x+np.cos(m)*(R+.75),y+h+.12,z+np.sin(m)*(R+.75)),(.9,.34,.8),ST,'d0c8bc',.06)
        for q0 in(-.5,.4): b.loft([((x-R*.9,y+1.2,z+q0*R),.16,.16),((x+R*.75,y+2.6,z+q0*R*1.1),.14,.14)],WD,'5a4638',4,smooth=False) # the beams that are left
        [b.box((x+np.cos(a)*(R+1.9),y-.4,z+np.sin(a)*(R+1.9)),(.14,5.4,.14),WD,'a88860') for a in(1.6,2.1,2.6,3.1,3.6)];[b.loft([((x+np.cos(a)*(R+1.7),y+h_,z+np.sin(a)*(R+1.7)),.6,.05) for a in(1.55,2.1,2.6,3.1,3.65)],WD,'a88860',4,smooth=False,phase=.785) for h_ in(-1.6,.7)];return y+1.
    cone(b,c,y+.05,R+1.0,R*2.5,n)
    if style=='dormer':
        for a in(.4,2.5,4.6):
            with b.at((x,y,z),(0,np.degrees(-a)+90,0)): zf=R*.98;b.box((0,2.3,zf-1.),(1.6,2.3,2.6),ST,'e8e0d4',.04);b.box((0,2.3,zf+.32),(.8,1.4,.05),'paint','ffc87c',emit=.9);b.poly([(sx*1.1,3.4,z_) for sx in(-1,1) for z_ in(zf+.55,zf-3.)]+[(0,4.9,z_) for z_ in(zf+.55,zf-3.)],[(0,4,5,1),(2,3,5,4),(0,2,4)],'slate','ffffff')
    return y+R*2.5
def rtower(b,c,R,H,door=None,roof=True,n=14,floor_at=None,win=True,style='cone'):
    """round hollow tower; door=(angle deg, y, w, h) list"""
    cx,cz=c;th=.9;doors=door or []
    for i in range(n):
        a0,a1=i/n*2*np.pi,(i+1)/n*2*np.pi;am=(a0+a1)/2;p0=(cx+np.cos(a0)*R,cz+np.sin(a0)*R);p1=(cx+np.cos(a1)*R,cz+np.sin(a1)*R);W=np.hypot(p1[0]-p0[0],p1[1]-p0[1]);ops=[]
        for (da,y,w,h) in doors:
            if abs((np.degrees(am)-da+180)%360-180)<180/n: ops.append((W/2,min(w,W*.9),y,h,'a'))
        if not ops and win and i%3==1: ops=[(W/2,.5,H*.55,1.9,'a')]
        wall(b,p0,p1,-3 if not doors else -.0,H,th,ops=[(u,w,y+(0 if doors else 3),h,t) for u,w,y,h,t in ops])
    if doors: b.lathe([(R+.5,-4),(R+.45,0.0)],ST,'d0c8bc',n,(cx,0,cz),smooth=False)
    for y in(H*.33,H*.8): b.lathe([(R+.46,0),(R+.62,.12),(R+.62,.35),(R+.46,.5)],ST,'e8e0d4',n,(cx,y,cz),smooth=False,cap=False)
    b.lathe([(R+.45,0),(R+1.05,.9),(R+1.05,1.3)],ST,'e0d8cc',n,(cx,H-1.2,cz),smooth=False,cap=False)
    for i in range(n):
        a0,a1=i/n*2*np.pi,(i+1)/n*2*np.pi;q=lambda a:(cx+np.cos(a)*(R+.75),cz+np.sin(a)*(R+.75));w=.62
        if not roof: wall(b,q(a0),q(a1),H,H+.8,.5);m=(a0+a1)/2;b.box((cx+np.cos(m)*(R+.75),H+1.2,cz+np.sin(m)*(R+.75)),(.95,.95,.95),ST,'ffffff',.05)
    if roof: return towertop(b,c,H,R,style,n)
def disc(b,c,y,R,layer,tint='ffffff',n=14,th=.35,hole=None):
    """floor disc, optionally with a pie-slice stairwell between angles hole=(a0,a1,r_inner)"""
    for i in range(n*2):
        a0,a1=i/(n*2)*2*np.pi,(i+1)/(n*2)*2*np.pi;am=np.degrees((a0+a1)/2);r=R
        if hole and (am-hole[0])%360<(hole[1]-hole[0]): r=hole[2]
        b.prism([(c[0],c[1]),(c[0]+np.cos(a0)*r,c[1]+np.sin(a0)*r),(c[0]+np.cos(a1)*r,c[1]+np.sin(a1)*r)],y-th,y,layer,tint)
def castle_walls():
    b=B(1);X,Z=106,104;H=11
    with b.collide():
        for (p0,p1,ins) in(((-X,-Z),(X,-Z),(0,1)),((X,-Z),(X,Z),(-1,0)),((-X,Z),(-X,-Z),(1,0)),((-X,Z),(-11,Z),(0,-1)),((11,Z),(X,Z),(0,-1))):
            wall(b,p0,p1,-6,H,3.6,ops=[(104,6.4,6.,7.6,'a')] if ins==(1,0) else ());d=norm(np.array(p1,float)-p0);n=np.array(ins,float);o=[(p[0]-n[0]*1.55,p[1]-n[1]*1.55) for p in(p0,p1)];crenel(b,o[0],o[1],H,.55,0);q=[(p[0]+n[0]*1.65,p[1]+n[1]*1.65) for p in(p0,p1)];wall(b,q[0],q[1],H,H+.45,.3);L_=np.hypot(p1[0]-p0[0],p1[1]-p0[1]);k=int(L_/14)
            for i in range(k): u=(i+.5)/k;c=np.array(p0)*(1-u)+np.array(p1)*u-n*2.3;b.box((c[0],1.5,c[1]),(1.9 if n[1] else 1.7,15,1.7 if n[1] else 1.9),ST,'e8e0d8',.12,taper=.72)
        for sx in(-1,1):
            for z in(-55,30): stairs(b,(sx*(X-3.1),0,z+15),0,2.4,H,15,34);b.box((sx*(X-3.1),H/2-.2,z-1.4),(2.4,H+.4,2.6),ST)
        for c,R,Hh,sty in(((-X,-Z),7,25,'bell'),((X,-Z),7,27,'cone'),((-X,Z),7,22,'hoard'),((X,Z),7.4,24,'dormer'),((-X,-10),5.5,20,'ruin'),((X,-10),5.5,22,'hoard'),((0,-Z),6,24,'bell')):
            ds=[]
            sgx,sgz=-np.sign(c[0]),-np.sign(c[1]) if abs(c[1])>20 else 0
            if sgx: ds.append((0 if sgx>0 else 180,H+.0,1.7,2.9))
            if sgz: ds.append((90 if sgz>0 else 270,H+.0,1.7,2.9))
            if not sgx: ds=[(0,H,1.7,2.9),(180,H,1.7,2.9)]
            if abs(c[1])==10: ds=[(90,H,1.7,2.9),(270,H,1.7,2.9)]
            tip=rtower(b,c,R,Hh,ds,style=sty)
            with b.indoor(): disc(b,c,H+.02,R-.3,WD,'c0a080');[torch(b,(c[0]+np.cos(a)*(R-.6),H+2.2,c[1]+np.sin(a)*(R-.6)),np.degrees(-a)-90) for a in(.8,)];b.box((c[0]+1.2,H+.4,c[1]+1.2),(.9,.8,.7),WD,'a07048',.04);b.lathe([(.3,0),(.38,.4),(.3,.85)],WD,'8a5c3c',9,(c[0]-1.5,H,c[1]+1.4))
            b.mark('warm',(c[0],H+3,c[1]));sty!='ruin' and flag(b,(c[0],tip+.9,c[1]),{'cone':'a83c2c','bell':'2c4a7a','hoard':'c8983c','dormer':'a83c2c'}[sty])
        # gatehouse
        for sx in(-1,1): rtower(b,(sx*11,Z),6.2,24,[((180 if sx>0 else 0)+(45*sx),12.,1.6,2.8),(90 if 0 else (0 if sx>0 else 180),11.,1.6,2.8)],style='dormer');torch(b,(sx*4.6,4.2,Z+4.7));banner(b,(sx*11,18,Z+6.8),0,3.0,8,'8a2c34','ffffff')
        wall(b,(-6,Z+3.6),(6,Z+3.6),0,17,1.6,ops=[(6,6.4,0,8.6,'a')]);wall(b,(-6,Z-3.6),(6,Z-3.6),0,17,1.6,ops=[(6,6.4,0,8.6,'a')]);b.box((0,10.6,Z),(12.5,.9,8),ST);crenel(b,(-6,Z+4.2),(6,Z+4.2),17,.6,0);b.box((0,16.8,Z),(12.5,.5,8.4),FL)
        for sx in(-1,1): b.box((sx*4.0,5,Z),(1.2,10,6.4),ST)
        for i in range(7): b.box((-2.7+i*.9,8.3,Z+2.2),(.14,3.2,.14),'brushed','4a464c');i<3 and b.box((0,7.1+i*.9,Z+2.2),(6.2,.12,.12),'brushed','4a464c')
        for sx in(-1,1):
            with b.at((sx*3.1,0,Z-4.6),(0,sx*78,0)): b.box((-sx*1.5,3.4,0),(3,6.8,.24),WD,'8a5c3c',.03);[b.box((-sx*1.5,y,.0),(3.05,.28,.32),'brushed','4a4448',.03) for y in(1,3.4,5.8)]
        # causeway to the road
        b.box((0,-1.05,Z+17),(9,2,29),FL,'e8e4dc',.05);[wall(b,(s_*4.4,Z+4),(s_*4.4,Z+31),-.1,1.0,.5) for s_ in(-1,1)];[b.box((s_*4.4,1,Z+z),(.95,2.4,.95),ST,'ffffff',.08) or torch(b,(s_*4.4,2.6,Z+z)) for s_ in(-1,1) for z in(8,19,30)]
    # the Pilgrims' Door: cut later, in the pale stone of the bridge it opens on
    with b.at((-X,0,0),(0,-90,0)):
        with b.collide():
            for q in(-1,1): b.box((q*4.05,4.2,0),(1.5,8.8,4.7),'plaster','f0e6d4',.10);b.box((q*4.05,8.85,0),(1.9,.6,5.1),'gold','e8c070',.06)
            b.box((0,-.55,0),(6.6,1.2,5.4),'plaster','ece0cc',.05)
        for z in(-2.0,2.0):
            for sg in(-1,1):
                q=[(sg*np.sin(i/7*np.pi/2)*3.3,8.6+(np.cos(i/7*np.pi/2)**.8)*2.9) for i in range(8)]
                for (x0,y0_),(x1,y1_) in zip(q[:-1],q[1:]): b.box(((x0+x1)/2,(y0_+y1_)/2-1.1,z),(np.hypot(x1-x0,y1_-y0_)+.25,.8,.75),'plaster','f4ead8',.05,rot=(0,0,np.degrees(np.arctan2(y1_-y0_,x1-x0)))) if 'rot' in b.box.__code__.co_varnames else None
            b.loft([((0,9.2,z*1.25),.02,.02),((0,10.6,z*1.25),.62,.40),((0,12.4,z*1.25),.02,.02)],'paint','fff0c8',4,smooth=False,emit=1.8)
        b.mark('warm',(0,5.2,-3.6))
        for q in(-1,1): [torch(b,(q*4.05,4.6,z),0 if z>0 else 180) for z in(2.6,-2.6)]
        for q in(-1,1):
            with b.at((q*3.1,0,-2.4),(0,q*80,0)): b.box((-q*1.5,3.4,0),(3,6.8,.24),WD,'a07a50',.03);[b.box((-q*1.5,y,.0),(3.05,.28,.32),'gold','d8b060',.03) for y in(1,3.4,5.8)]
    # what four hundred years of different masons have done to it. Outside faces; each stretch in its own frame, +z out, x along the wall
    r=b.r
    def side(px,pz,yaw): return b.at((px,0,pz),(0,yaw,0))
    def loops(xs):
        for x in xs: b.box((x,6.2,1.83),(.34,1.9,.10),'glassdark','201c20');b.box((x,6.2,1.84),(1.0,.30,.10),'glassdark','201c20');b.box((x,7.35,1.9),(1.5,.24,.3),ST,'e8e0d4',.03);b.box((x,5.0,1.9),(1.1,.20,.3),ST,'e8e0d4',.03)
    def hoarding(x0,x1): # timber gallery hung outside the battlements
        TM='6a4630';L_=x1-x0;m=(x0+x1)/2;b.box((m,10.5,2.75),(L_,.18,2.0),WD,'8a6446');b.box((m,11.4,3.7),(L_,1.7,.12),WD,'8a6446');b.box((m,12.9,3.7),(L_,.2,.2),WD,TM)
        for i in range(int(L_/2)+1): x=x0+L_*i/int(L_/2);b.box((x,11.8,3.68),(.2,2.8,.2),WD,TM);b.loft([((x,8.0,1.8),.13,.13),((x,10.3,3.55),.13,.13)],WD,TM,4,smooth=False)
        b.poly([(x0-.3,12.9,4.2),(x1+.3,12.9,4.2),(x1+.3,14.6,1.4),(x0-.3,14.6,1.4),(x0-.3,13.1,4.2),(x1+.3,13.1,4.2),(x1+.3,14.8,1.4),(x0-.3,14.8,1.4)],[(4,5,6,7),(0,1,2,3),(0,1,5,4),(1,2,6,5),(3,0,4,7)],'shingle','b0a08c')
    def patch(x,w,y0,y1,m,c): # a breach, long since filled with whatever came to hand
        n=int((y1-y0)/.8)
        for i in range(n): u=i/n;ww=w*(1-.45*abs(2*u-1.1))*(.9+.2*r.random());b.box((x+r.normal()*.2,y0+(i+.5)*.8,1.72),(ww,.82,.34),m,c)
    def bartizan(x):
        b.lathe([(.2,5.0),(.8,6.4),(1.7,8.6),(1.7,13.2),(2.0,13.6),(2.0,14.2)],ST,'ece4d8',10,(x,0,1.9),smooth=False);cone(b,(x,1.9),14.1,1.9,6.5,10);b.box((x,11.2,3.62),(.34,1.5,.12),'glassdark','201c20')
    def ivy(x0,x1,h): # old stems fan out from a few roots, and the leaf hangs on them in layers, thickest where they are oldest
        L=x1-x0
        for q in range(max(2,int(L/5))):
            tip=[(x0+L*(q+.25+.5*r.random())/max(2,int(L/5)),-.4,r.normal()*.25,1.,.16)]
            while tip:
                x,y,a,k,w_=tip.pop();p=[((x,y,1.72),w_,w_*.8)];top_=h*(1-.45*abs(2*(x-x0)/L-1))*(.75+.4*r.random())
                while y<top_ and w_>.02 and len(p)<16:
                    a=np.clip(a+r.normal()*.22,-1.1,1.1);s_=.8;x=float(np.clip(x+np.sin(a)*s_,x0-1,x1+1));y+=np.cos(a)*s_;w_*=.89;p.append(((x,y,1.74),w_,w_*.8))
                    for c_ in range(5 if w_>.035 else 4):
                        u=.72+.5*r.random();d_=hexc(['3c4a2a','465532','525c34','3a4630','5e5a34'][min(4,int(r.random()*4.3))])*(.7+.55*r.random())
                        b.card((x+r.normal()*.55,y+.25+r.normal()*.42,1.80+.16*r.random()),(.35*r.normal(),-1,.10+.12*r.random()),(1,.2*r.normal(),.25*r.normal()),u,u*1.05,'broad' if c_%3 else 'vine',d_,(.25*r.normal(),.35,1),.62+.35*r.random(),.10)
                    if r.random()<.34*k and len(tip)<14: tip.append((x,y,a+(.8 if r.random()<.5 else -.8),k*.72,w_*.75))
                if len(p)>2: b.loft(p,'bark','4c4034',5)
    with b.collide(False):
        with side(0,Z,0): loops((-84,-70,-56,-30,34,60,74,88));hoarding(-52,-34);patch(48,7,-1,7,'rubble','d0c4b0');bartizan(-24);bartizan(24);ivy(-98,-76,9);ivy(28,44,6);ivy(78,97,8)
        with side(X,0,90): loops((-88,-72,-40,-24,24,56,72));hoarding(30,50);patch(-56,9,1,9,BRK,'c8a898');ivy(-34,-18,10);ivy(64,92,7);bartizan(-30)
        with side(-X,0,-90): loops((-88,-64,-44,-26,26,44,82));patch(66,10,0,10,'rubble','d0c4b0');bartizan(34);ivy(-80,-52,9);ivy(18,30,7);ivy(72,96,8)
        with side(0,-Z,180): loops((-84,-68,-52,-20,22,40,84));hoarding(48,76);ivy(-60,-16,8);patch(-34,6,-1,6,BRK,'c8a898')
    b.mark('warm',(0,6,Z));b.farv=coarse(b,0.8);b.save('castle_walls',4,12,split=9.)
HX,HZ=13,-46
def castle_hall():
    b=B(2);F=2.
    with b.collide():
        b.box((0,-1.1,-23),(84,6.2,50),FL,'d8d4cc');b.box((0,F-.05,-23),(26.5,.12,47),FL,'ffffff')
        for i in range(8): b.box((0,F*(8-i)/8/2-.0,3+i*.62),(15,F*(8-i)/8,.64),FL,'f0ece4',.03)
        stairs(b,(0,0,7.6),0,15,F,4.96,1)if 0 else None
        for sx in(-1,1): b.box((sx*8.6,1.1,5),(1.6,2.6,7),ST,'e8e4dc',.12);b.lathe([(.6,0),(.35,.3),(.3,1.1),(.75,1.6),(.8,1.9),(.5,1.95)],'plaster','d8d0c0',9,(sx*8.6,2.4,7));b.rock((sx*8.6,4.28,7),(.62,.14,.62),'paint','ff6a20',1,.3,3,3,emit=1.4);b.flame((sx*8.6,4.2,7),1.15,2.3);b.mark('fire',(sx*8.6,5,7))
        # hall shell
        win=[(z,2.2,5.5,8.5,'a') for z in(5,13,21,29,37)];lw=[(8,2.4,0,3.6,'a'),(30,2.4,0,3.6,'a')]
        wall(b,(-HX,1),(HX,1),F,21,1.5,ops=[(13,4.4,0,7,'a')]);wall(b,(-HX,HZ),(HX,HZ),F,21,1.5,ops=[(13,2.2,1.2,3.4,'a')])
        for sx in(-1,1): wall(b,(sx*HX,1),(sx*HX,HZ),F,19.5,1.5,ops=[(9,2.4,0,3.6,'a'),(31,2.4,0,3.6,'a')]+[(z,2.4,9.3,6.6,'a') for z in(4.5,14.,20.5,27.,37.)])
        for z0,w in((1,1),(HZ,1)): b.poly([(-HX-.7,21,z0-.75),(HX+.7,21,z0-.75),(0,34,z0-.75),(-HX-.7,21,z0+.75),(HX+.7,21,z0+.75),(0,34,z0+.75)],[(0,1,2),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],ST)
        ang=np.degrees(np.arctan2(13.6,HX+1.4));sl=np.hypot(13.6,HX+1.4)+.6
        for sx in(-1,1):
            with b.at((sx*(HX+1.4)/2,27.6,(1+HZ)/2),(0,0,-sx*ang)): b.box((0,0,0),(sl,.35,49.5),'slate','ffffff')
        for i in range(24): b.box((0,34.7,1.5-i*2.05),(.5,.9,.9),'gold','c8a060',.08)
        # rose window over the door
        for i in range(12):
            a=i*np.pi/6
            for r,k in((1.0,.45),(2.1,.55)): b.box((np.cos(a)*r,17.0+np.sin(a)*r,1.82),(k,k,.10),'paint',['ff5a3a','ffc04a','4a9aff','a05aff'][i%4],.02,emit=.9)
        b.lathe([(2.6,0),(2.9,.12),(3.1,.12),(3.1,-.1)],ST,'f0e8d8',16,(0,0,0),cap=False) if 0 else None
        for i in range(16): a=i*np.pi/8;b.box((np.cos(a)*2.95,17+np.sin(a)*2.95,1.8),(1.0,1.0,.4),ST,'f8f0e4',.1)
        for sx in(-1,1):
            for z in(-2,-11,-20,-29,-38,-46):
                b.box((sx*(HX+1.6),9,z),(2.0,18,1.8),ST,'e8e0d8',.12,taper=.6);b.loft([((sx*(HX+1.5),18,z),.8,.8),((sx*(HX+1.5),21.5,z),.03,.03)],'slate','ffffff',4,smooth=False)
        with b.indoor():
            for z in(-5,-14,-23,-32): # pillars and hammerbeam trusses
                for sx in(-1,1):
                    c=(sx*8.6,F,z);b.colbox((c[0],F+5,z),(1.5,10,1.5));o=b.solid;b.solid=False;b.lathe([(1.0,0),(1.0,.4),(.75,.7),(.62,1.0),(.58,8.6),(.8,9.1),(1.05,9.6),(1.05,10.1)],ST,'f0e8dc',10,c)
                    for k in range(4): a=k*np.pi/2+.78;b.cyl((c[0]+np.cos(a)*.62,F+.9,z+np.sin(a)*.62),(c[0]+np.cos(a)*.62,F+8.8,z+np.sin(a)*.62),.13,.13,ST,'e8e0d4',6)
                    b.box((sx*10.8,F+10.4,z),(5.4,.55,.55),WD,'7a5034',.05);b.box((sx*8.6,F+14.6,z),(.5,8.5,.5),WD,'7a5034',.05)
                    for k in range(5): t0,t1=k/5*1.57,(k+1)/5*1.57;b.cyl((sx*(8.5-7.8*np.sin(t0)*.98),F+12+7*(1-np.cos(t0)) ,z),(sx*(8.5-7.8*np.sin(t1)*.98),F+12+7*(1-np.cos(t1)),z),.24,.24,WD,'8a5c3c',5)
                    b.solid=o;torch(b,(sx*8.6-sx*.62,F+3.2,z),-90*sx);banner(b,(sx*7.95,F+9.3,z),-90*sx,1.5,4.6,'8a2c34' if z%2 else '2c4a6a','ffffff')
                b.box((0,F+19.6,z),(11,.45,.45),WD,'7a5034',.05)
            for z in(-9.5,-18.5,-27.5): chandelier(b,(0,F+8.5,z),2.1,11)
            for sx in(-1,1): table(b,(sx*4.6,F,-17),0,20,1.25,feast=True)
            r_=b.r;[b.box(((r_.random()-.5)*.06,F+.02+.002*(i%2),-.6-i*1.55),(2.6-(.25*r_.random() if i%4==1 else 0),.03,1.56),'fabric',hexc('5a1e22')*(.82+.36*r_.random())) for i in range(22)]
            for x in(-1.16,1.16): b.box((x,F+.035,-17),(.09,.03,33.6),'gold','7a6640')
            for i in range(4): b.box((0,F+.15+.3*i,-40.5-i*.5),(16-i*1.2,.3,10-i),FL,'f4f0e8',.03)
            # throne: a shard of the ring, claimed as a seat
            with b.at((0,F+1.2,-42.5)):
                b.colbox((0,.8,0),(2,1.6,1.4));b.box((0,.35,0),(2.1,.7,1.5),'ring','ffffff',.08);b.box((0,.75,.1),(1.5,.14,1.2),'fabric','8a2430',.05)
                for i in range(9): x=-1.2+i*.3;h=3.0+2.6*np.cos((i-4)*.33)+.3*(-1)**i;b.box((x,h/2+.2,-.72+.03*abs(i-4)),(.27,h,.22),'ring','f4ecdc',.05,taper=.55);i%2==0 and b.box((x,h*.6,-.60),(.05,h*.6,.04),'paint','70e8ff',emit=1.8)
                for x in(-1,1): b.box((x*.95,1.05,.1),(.26,.24,1.35),'ring','f4ecdc',.05);b.rock((x*.95,1.25,.7),(.17,.17,.17),'gold','ffffff',1,0,3,3)
            # behind the throne: three receding arches, the ring itself in relief, and two who never stopped kneeling
            from ruins import archtrim,mourner
            for k,(w_,h_,t_,z_) in enumerate(((10.6,17.5,.62,1.1),(9.0,15.8,.46,.95),(7.6,14.2,.34,.8))): archtrim(b,(0,F+1.2,HZ+z_),w_,h_,t_,ST,['cfc6b6','b8b0a2','a49c90'][k])
            b.box((0,F+8.4,HZ+.82),(7.2,14.5,.10),ST,'6a645c');ringmark(b,(0,F+9.4,HZ+1.1),2.7,.34,'c8aa6a');ringmark(b,(0,F+9.4,HZ+1.22),2.7,.07,'ffe0a0','paint',n=30,emit=1.5)
            for i in range(22):
                a=np.radians(-70+i*320/21);q=3.35+.5*(i%2);b.cyl((np.cos(a)*q,F+9.4+np.sin(a)*q,HZ+.95),(np.cos(a)*(q+.55+.5*(i%3)),F+9.4+np.sin(a)*(q+.55+.5*(i%3)),HZ+.95),.07,.015,'gold','a08a58',4)
            for s in(-1,1): mourner(b,(s*7.2,F+.2,HZ+3.0),-s*18,1.72,False);b.colbox((s*7.2,F+3,HZ+3.0),(3.6,6,3.6))
            q_=np.random.default_rng(5)
            for s in(-1,1):
                for i in range(46): # banked candles, all burned to different heights
                    a=q_.random();x=s*(1.9+q_.random()*3.6);st=int(q_.integers(0,4));zc=-40.5-st*.5+(5-st*.5)-.25-.35*q_.random();candle(b,(x,F+.30*(st+1),zc),.10+.42*q_.random()**2)
                b.mark('warm',(s*3.8,F+2.2,-35.2))
            for sx in(-1,1): # string courses and pilasters break up the long walls
                b.box((sx*(HX-.95),F+8.7,-22.5),(.45,.42,46),ST,'c4baa8',.06);b.box((sx*(HX-.95),F+.45,-22.5),(.4,.9,46),ST,'a89e90',.05) if 0 else None
                for z in(-4,-14,-26,-36): b.box((sx*(HX-.98),F+4.3,z),(.42,8.4,.62),ST,'b8ae9e',.08)
                for z in(-8.2,-16.2,-22.8,-31,-41): b.box((sx*(HX-.98),F+13.2,z),(.42,8.6,.5),ST,'b8ae9e',.08)
            b.mark('cool',(0,F+4,-41));banner(b,(-9.4,F+15,HZ+1.),0,3,9.5,'8a2c34','ffffff');banner(b,(9.4,F+15,HZ+1.),0,3,9.5,'8a2c34','ffffff')
            for sx in(-1,1): # hearths
                for z in(-20.5,):
                    with b.at((sx*(HX-1.1),F,z),(0,-90*sx,0)): b.box((-1.7,1.4,0),(.7,2.8,1.1),ST,'d8d0c4',.06);b.box((1.7,1.4,0),(.7,2.8,1.1),ST,'d8d0c4',.06);b.box((0,3.1,0),(4.4,.7,1.3),ST,'e8e0d4',.08);b.box((0,1.4,-.4),(2.8,2.8,.1),ST,'3a3432');[b.cyl((-.8+.3*i,.18+.1*(i%2),-.1),(.6-.2*i,.3,.25),.1,.09,'bark','ffffff',6) for i in range(4)];[b.rock((x,.24,.1+.1*(x>0)),(.14,.07,.12),'paint','ff6a20',1,.3,3,3,emit=1.5) for x in(-.6,-.3,0,.3,.6)];b.flame((0,.20,.12),1.5,1.5);b.mark('fire',(0,1.2,1.0));[candle(b,(-1.6+.4*i,3.46,.2),.12+.05*(i%3)) for i in range(9)]
    b.farv=coarse(b,0.8);b.save('castle_hall',4,16,split=5.)
def castle_library():
    b=B(3);F=2.;x0,x1,z0,z1=14,41,-42,-3;M=F+5.2;H=F+13
    with b.collide():
        wall(b,(x0,z1),(x1,z1),F,H,1.3,ops=[(7,2,6.5,4.4,'a'),(14,2,1.4,9.5,'a'),(21,2,6.5,4.4,'a')]);wall(b,(x0,z0),(x1,z0),F,H,1.3,ops=[(14,2.4,1.4,9.5,'a')]);wall(b,(x1,z1),(x1,z0),F,H,1.3,ops=[(z,1.9,6.4,4.6,'a') for z in(7,15.5,24,32)]);b.box(((x0+x1)/2,H+.3,(z0+z1)/2),(x1-x0+1.6,.7,z1-z0+1.6),FL)
        for p,q in(((x0+1,z1+.4),(x1+.4,z1+.4)),((x1+.4,z1+.4),(x1+.4,z0-.4)),((x1+.4,z0-.4),(x0+1,z0-.4))): crenel(b,p,q,H+.6,.5)
        with b.indoor():
            W,D=x1-x0-1.4,z1-z0-1.4;cx,cz=(x0+x1)/2+.2,(z0+z1)/2;b.box((cx,F+.03,cz),(W,.1,D),WD,'c89868')
            g=3.4 # gallery ring
            for c,s in(((cx,M-.15,z1-.7-g/2),(W,.3,g)),((x1-.7-g/2,M-.15,cz),(g,.3,D-2*g)),((x0+1+g/2,M-.15,(z0+10.4+z1-.7-g)/2),(g,.3,z1-.7-g-z0-10.4))): b.box(c,s,WD,'a87850',.02)
            b.box((cx+3.2,M-.15,z0+.7+g/2),(W-6.4,.3,g),WD,'a87850',.02);stairs(b,(x0+2.6,F,z0+1.0+8.6),0,2.3,M-F-.02,6.3,17,WD,'b88858');b.box((x0+2.6,M-.15,z0+1.7),(3.4,.3,2.1),WD,'a87850',.02)
            def rail(p,q):
                p=np.array(p,float);q=np.array(q,float);L_=np.linalg.norm(q-p);n=int(L_/.45);b.cyl(p+[0,1.0,0],q+[0,1.0,0],.05,.05,WD,'8a5a3a',6);[b.cyl(p*(1-i/n)+q*i/n,p*(1-i/n)+q*i/n+[0,1,0],.022,.022,WD,'9a6a44',4) for i in range(n+1)];m=(p+q)/2;d=np.abs(q-p);b.colbox((m[0],m[1]+.5,m[2]),(max(d[0],.1),1,max(d[2],.1)))
            a0,a1,c0,c1=x0+1+g,x1-.7-g,z0+.7+g,z1-.7-g;o=b.solid;b.solid=False;rail((a0,M,c1),(a1,M,c1));rail((a1,M,c1),(a1,M,c0));rail((a0+1.5,M,c0),(a1,M,c0));rail((a0,M,z0+10.5),(a0,M,c1));rail((x0+1,M,z0+10.5),(a0,M,z0+10.5));b.solid=o
            for x in(a0,a1):
                for z in np.linspace(c0,c1,5): 
                    if x==a0 and z<c0+6: continue
                    b.box((x,F+(M-F)/2,z),(.32,M-F,.32),WD,'8a5a3a',.04)
            sd=0
            for lv,y in((0,F+.05),(1,M)):
                for z in np.arange(z1-3.4,z0+3,-2.62):
                    sd+=1;zz=z-z1+0
                    if not(lv==1 and any(abs(z-(z1-u))<1.9 for u in(7,15.5,24,32))): shelf(b,(x1-.95,y,z),-90,2.4,3.6 if lv==0 else 3.1,sd)
                    if not any(abs((1-z)-u)<2.4 for u in(9,31)) and not(z<z0+10.5): shelf(b,(x0+1.05,y,z),90,2.4,3.6 if lv==0 else 3.1,sd+50)
                    elif lv==1 and z>z0+10.5: shelf(b,(x0+1.05,y,z),90,2.4,3.1,sd+50)
                for x in np.arange(x0+3.5,x1-2.6,2.62):
                    sd+=1
                    if abs(x-28)<2.3 or (lv==1 and min(abs(x-21),abs(x-35))<1.9): continue
                    shelf(b,(x,y,z1-.95),180,2.4,3.6 if lv==0 else 3.1,sd+100)
                    if x>x0+6: shelf(b,(x,y,z0+.95),0,2.4,3.6 if lv==0 else 3.1,sd+150)
            # the nave: tall stacks set crosswise make reading bays either side, and a timber arch joins each pair overhead
            r=b.r;bay=(-12.6,-17.6,-22.6,-27.6,-33.6);NX=3.5;SW=4.3;SH=4.35
            for i,z in enumerate(bay):
                for sg in(-1,1):
                    mx=cx+sg*(NX+SW/2);[shelf(b,(mx,F+.05,z+q*.24),0 if q>0 else 180,SW,SH,200+i*4+(sg>0)*2+(q>0)) for q in(-1,1)];ex=cx+sg*(NX-.12);S=lambda o,y,dz,sz,l=WD,t='6a4228',bv=.03:b.box((ex-sg*o,F+y,z+dz),sz,l,t,bv)
                    b.colbox((ex,F+2.3,z),(.5,4.6,1.2));S(0,2.3,0,(.34,4.5,1.12));S(.05,.28,0,(.5,.56,1.3),WD,'5a3622');S(.05,4.62,0,(.56,.24,1.4),WD,'7a5034');S(.10,4.46,0,(.42,.12,1.24),'gold','b8925a',.01);[S(.18,2.35,q*.44,(.10,3.6,.13),WD,'8a5c3c') for q in(-1,1)]
                    S(.17,1.55,0,(.04,1.7,.66),WD,'4c3020',.01);S(.19,3.35,0,(.03,.46,.46),'gold','c8a058',.01);b.lathe([(.0,0),(.16,.02),(.05,.05),(.0,.10)],'gold','e8c888',10,(ex-sg*.2,F+3.3,z)) if 0 else None
                    # a lamp on an iron arm
                    b.cyl((ex-sg*.2,F+2.75,z),(ex-sg*.62,F+2.85,z),.022,.018,'brushed','3a363a',5);b.cyl((ex-sg*.2,F+2.45,z),(ex-sg*.5,F+2.82,z),.014,.014,'brushed','3a363a',4);b.lathe([(.03,0),(.11,.03),(.13,.20),(.10,.30)],'paint','ffc070',8,(ex-sg*.62,F+2.38,z),emit=2.6);b.lathe([(.15,0),(.04,.10),(.01,.2)],'brushed','4a443c',8,(ex-sg*.62,F+2.68,z))
                    [b.box((mx+q*1.1,F+4.35+.25,z),(.42,.36,.34),'leather',BK[(i*3+q)%10],.02) if (i+q)%2 else b.loft([((mx+q*1.1-.25,F+4.53,z),.06,.06),((mx+q*1.1+.4,F+4.53,z+.1),.06,.06)],'plaster','e8dcb8',7) for q in(-1,0,1)]
                A_=[(np.cos(a)*(NX-.25)*(1-.0*np.sin(a)),4.7+np.sin(a)**.85*3.0) for a in np.linspace(0,np.pi,13)] # arch
                b.loft([((cx-p[0],F+p[1],z),.13,.17) for p in A_],WD,'6a4228',6,smooth=False);b.loft([((cx-p[0]*.94,F+p[1]-.16,z),.035,.05) for p in A_],'gold','b8925a',5);b.box((cx,F+7.75,z),(.34,.62,.34),WD,'7a5034',.05);b.box((cx,F+(8.0+H-F-.3)/2,z),(.2,H-F-8.3,.2),WD,'5a3c28',.02)
            for i in range(len(bay)-1):
                for sg in(-1,1): b.box((cx+sg*(NX-.12),F+4.80,(bay[i]+bay[i+1])/2),(.20,.22,bay[i]-bay[i+1]-1.2),WD,'6a4228',.03)
            def bookpile(x,y,z,n,s_=1.): [b.box((x+r.uniform(-.03,.03),y+.028+.056*k,z+r.uniform(-.03,.03)),(.34*s_-.012*k,.054,.25*s_),'leather',BK[(k*3+int(x*7+z*3))%10],.006) for k in range(n)]
            def lamp(x,y,z): b.lathe([(.09,0),(.07,.02),(.018,.05),(.018,.34)],'gold','c8a058',8,(x,y,z));b.lathe([(.17,0),(.13,.10),(.06,.13)],'paint','3aa070',9,(x,y+.32,z),emit=1.1);b.rock((x,y+.34,z),(.045,.045,.045),'paint','ffe0a0',1,0,3,2,emit=4.)
            for z in(-15.1,-20.1,-25.1): # long tables down the nave
                table(b,(cx,F+.05,z),0,3.9,1.35,bench=False);[(chair(b,(cx-1.05,F+.05,z+q),90+r.uniform(-14,14)),chair(b,(cx+1.05,F+.05,z+q),-90+r.uniform(-14,14))) for q in(-1.3,0,1.3)];lamp(cx,F+.91,z-.75);lamp(cx,F+.91,z+.75)
                for q in(-1.3,0,1.3):
                    for sg in(-1,1): b.box((cx+sg*.36,F+.93,z+q),(.32,.03,.46),'plaster','f0e4c4',.004);b.box((cx+sg*.36,F+.915,z+q),(.36,.02,.50),'leather',BK[int(q*3+sg)%10]);r.random()<.6 and bookpile(cx+sg*.45,F+.90,z+q+.42,int(r.integers(2,6)),.8)
            for z in(-20.1,-25.1,-15.1): # side bays: lecterns, desks and what the scholars left out
                for sg in(-1,1):
                    x=cx+sg*6.4;b.box((x,F+.09,z),(3.6,.03,2.9),'fabric',['2c4a5a','5a2430'][sg>0]);table(b,(x+sg*.6,F+.05,z),0,1.9,.95,bench=False);chair(b,(x-sg*.35,F+.05,z+.1),90*sg*-1+180+r.uniform(-20,20));lamp(x+sg*.75,F+.91,z-.6);b.box((x+sg*.45,F+.93,z+.1),(.34,.03,.48),'plaster','f0e4c4',.004);bookpile(x+sg*.8,F+.90,z+.55,5,.85);bookpile(x-sg*1.3,F+.06,z+1.0,7);bookpile(x-sg*.9,F+.06,z+1.1,4)
            for z,sg in((-19.,-1),(-24.,1),(-14.,1),(-29.,-1)): # ladders on the tall stacks
                with b.at((cx+sg*6.3,F,z+(.95 if 1 else 0)),(-12,0,0)): [b.box((q*.24,2.25,0),(.05,4.5,.07),WD,'a87850') for q in(-1,1)];[b.box((0,.35+.36*k,0),(.46,.045,.05),WD,'a87850') for k in range(12)]
            # the great book at the head of the nave, under its own window
            z=-36.;b.box((cx,F+.13,z),(4.4,.26,2.8),ST,'e8dccc',.05);b.box((cx,F+.34,z),(3.4,.18,2.0),ST,'e8dccc',.05);b.lathe([(.5,.4),(.42,.5),(.16,.62),(.14,1.2),(.3,1.34)],ST,'d8ccbc',8,(cx,F,z),smooth=False);b.colbox((cx,F+.9,z),(1.2,1.4,.9))
            with b.at((cx,F+1.52,z),(24,0,0)):
                b.box((0,0,0),(1.5,.09,.95),WD,'5a3622',.02);b.box((0,.06,0),(1.36,.03,.86),'leather','5a2430',.01)
                for sg in(-1,1): b.loft([((sg*.02,.13,-.40),.02,.02)]*0+[((sg*(.02+.62*u),.10+.09*np.sin(np.pi*min(1,u*1.2+.1)),0),.035,.40) for u in np.linspace(0,1,7)],'plaster','f2e6c6',4,phase=.785,sq=.6);[b.box((sg*(.15+.17*(k%3)),.215-.02*(k%3),-.28+.13*(k//3)),(.13,.004,.018),'leather','4a3426') for k in range(15)]
            [(b.lathe([(.16,0),(.12,.04),(.035,.10),(.03,1.3),(.12,1.36)],'gold','b8925a',8,(cx+sg*1.75,F+.26,z+.6)),[candle(b,(cx+sg*1.75+np.cos(a)*.08,F+1.62,z+.6+np.sin(a)*.08),.16+.08*np.sin(a*3)) for a in(0,2.1,4.2)]) for sg in(-1,1)]
            # the orrery: the world, its ring as it was, and what goes round them
            oc=np.array([cx,F+9.1,-20.1]);b.cyl(oc,(cx,H-.4,-20.1),.035,.035,'brushed','4a443c',6);b.rock(oc,(.42,.42,.42),'paint','ffd080',2,0,4,2,emit=2.4);b.mark('warm',tuple(oc-[0,.9,0]))
            for k,(R,tx,ty,c,sz) in enumerate(((.85,18,20,'c87848',.11),(1.3,-26,70,'4a8ab0',.17),(1.85,12,140,'c8a058',.13),(2.5,-14,230,'8ab0a0',.24),(3.0,22,300,'a86a8a',.15))):
                with b.at(oc,(tx,ty,0)):
                    b.loft([((np.cos(a)*R,0,np.sin(a)*R),.024,.024) for a in np.linspace(0,6.2832,33)],'gold','d8b878',5,cap=False);b.rock((R,0,0),(sz,sz,sz),'paint',c,2,0,4,2);b.cyl((-R,0,0),(-.3,0,0),.012,.012,'gold','d8b878',4)
                    if k==3: b.loft([((R+np.cos(a)*.42,np.sin(a)*.12,np.sin(a)*.42),.03,.012) for a in np.linspace(.3,5.6,18)],'gold','ffe0a0',4,emit=1.)
            # between the windows, stone shafts climb from the gallery to the roof, with hangings
            for z in(-10.7,-18.9,-27.3,-35.4): b.box((x1-.78,(M+H)/2,z),(.36,H-M,.8),ST,'d8ccbc',.05);b.box((x1-.95,H-.9,z),(.8,.5,1.0),ST,'e8dccc',.06);b.box((x0+.9,(M+H)/2,z),(.36,H-M,.8),ST,'d8ccbc',.05) if z<-12 or z>-3 else None
            [banner(b,(x0+1.02,H-1.4,z),90,2.0,4.6,c,'e8c888') for z,c in((-14.9,'23364e'),(-23.1,'4a1c28'),(-31.4,'23364e'))]
            [b.mark('warm',(cx,F+3.4,z)) for z in(-10.4,-15.1,-25.1,-33.)];[b.mark('warm',(cx+q*7.,F+3.,z)) for q,z in((-1,-20),(1,-20),(1,-30),(-1,-30))]
            [bookpile(cx+x,F+.06,z,n) for x,z,n in((-3.0,-10.9,8),(3.1,-10.7,5),(2.6,-10.6,3),(-2.7,-34.9,6),(3.,-35.2,9),(8.1,-9.4,6))]
            # globe
            c=(cx-5.4,F+.05,-9.6);b.lathe([(.5,0),(.45,.1),(.08,.2),(.08,.7)],WD,'7a4e30',9,c);b.rock((c[0],F+1.35,c[2]),(.62,.62,.62),'paint','4a8ab0',2,0,3,0);[b.rock((c[0]+d[0]*.60,F+1.35+d[1]*.60,c[2]+d[2]*.60),(.16,.12,.16),'grass','c8d898',1,.4,3,2) for d in norm(np.random.default_rng(3).normal(size=(9,3)))];b.loft([((c[0]+np.cos(a)*.74,F+1.35+np.sin(a)*.74,c[2]),.03,.03) for a in np.linspace(-1.6,1.6,10)],'gold','ffffff',5)
            b.box((cx,H-.12,cz),(W,.12,D),'plaster','24344e')
            st_=np.random.default_rng(5)
            for x in np.arange(x0+4.1,x1-2,3.05):
                for z in np.arange(z0+3.9,z1-2,3.0): [b.poly([(x+u+np.cos(a)*q,H-.19,z+v+np.sin(a)*q) for a,q in zip(np.arange(8)*.7854,[.13*k,.04*k]*4)],[tuple(range(8))],'gold','f0d090',emit=.5) for u,v,k in((st_.uniform(-.8,.8),st_.uniform(-.8,.8),st_.uniform(.5,1.4)) for _ in range(3))]
            for x in np.arange(x0+2.6,x1-1,3.05): b.box((x,H-.34,cz),(.30,.42,D),WD,'5a3c28',.04)
            for z in np.arange(z0+2.4,z1-1,3.0): b.box((cx,H-.30,z),(W,.32,.24),WD,'5a3c28',.03)
            for x in(x0+1+8.6,x0+1+17.2): b.box((x,H-.62,cz),(.55,.75,D),WD,'4c3222',.06)
            for z in(-10.2,-31.): chandelier(b,(cx,F+8.8,z),1.7,3.8)
            b.box((cx,F+.10,-22.),(3.4,.02,25),'fabric','23364e');[b.box((cx+q*1.6,F+.105,-22.),(.10,.02,25),'gold','b8925a') for q in(-1,1)]
            with b.at((x1-1.9,F,-14),(0,0,9)): [b.box((0,1.9,s*.24),(.06,3.8,.06),WD,'b88858') for s in(-1,1)];[b.box((0,.4+.4*i,0),(.05,.05,.46),WD,'b88858') for i in range(9)]
    b.save('castle_library',2.5,10,split=5.)
def bed(b,p,yaw,c):
    with b.at(p,(0,yaw,0)):
        b.colbox((0,.4,0),(2.2,.8,2.7));[b.lathe([(.12,0),(.12,.5),(.07,.56),(.06,1.2),(.09,1.4),(.055,1.6),(.055,2.5),(.10,2.62)],WD,'5a3622',8,(x,0,z)) for x in(-1.1,1.1) for z in(-1.3,1.3)];b.box((0,.34,0),(2.2,.34,2.7),WD,'5a3622',.04);b.box((0,.62,0),(2.0,.26,2.5),'fabric','d8ccb4',.10);b.box((0,.74,.35),(2.12,.24,1.9),'fabric',c,.10);b.box((0,.88,-.42),(2.10,.06,.40),'fabric','e0d4bc',.02);[b.box((x*.5,.88,-.98),(.78,.20,.44),'fabric','e4dac4',.09) for x in(-1,1)]
        b.box((0,1.45,-1.36),(2.2,1.9,.10),WD,'6a4228',.04);b.poly([(-.9,2.4,-1.30),(.9,2.4,-1.30),(0,2.95,-1.30),(-.9,2.4,-1.40),(.9,2.4,-1.40),(0,2.95,-1.40)],[(0,1,2),(3,4,5),(0,2,5,3),(1,2,5,4)],WD,'6a4228');b.box((0,2.70,0),(2.5,.18,2.95),WD,'5a3622',.05);b.box((0,2.52,1.42),(2.4,.26,.05),'fabric',c);[b.box((x*1.2,2.52,0),(.05,.26,2.8),'fabric',c) for x in(-1,1)]
        for x in(-1,1):
            for z,n in((-1.05,5),(1.1,3)): [b.loft([((x*1.14,.25,z+k*.11-.2),.05,.07),((x*1.14,1.6,z+(k*.11-.2)*.8),.045,.06),((x*1.14,2.55,z+k*.12-.2),.05,.07)],'fabric',c,5) for k in range(n)]
def armchair(b,p,yaw,c):
    with b.at(p,(0,yaw,0)):
        b.colbox((0,.4,0),(.9,.8,.9));[b.lathe([(.05,0),(.035,.2)],WD,'4c3020',6,(x*.36,0,z*.34)) for x in(-1,1) for z in(-1,1)];b.box((0,.32,0),(.86,.22,.82),WD,'5a3622',.03);b.box((0,.48,.03),(.68,.16,.70),'fabric',c,.07);b.box((0,.95,-.36),(.72,.86,.16),'fabric',c,.07)
        b.box((0,1.42,-.38),(.84,.14,.14),WD,'5a3622',.04);[b.box((x*.40,.92,-.38),(.09,1.1,.13),WD,'5a3622',.03) for x in(-1,1)];[b.box((x*.40,.70,.0),(.12,.08,.80),WD,'6a4228',.03) for x in(-1,1)];[b.box((x*.40,.54,.34),(.08,.30,.08),WD,'6a4228',.02) for x in(-1,1)];[b.rock((x*.40,1.54,-.38),(.06,.07,.06),'gold','b8925a',1,0,3,1) for x in(-1,1)]
def castle_west():
    b=B(4);F=2.;x0,x1,z0,z1=-41,-14,-42,-3;M=F+6.;H=F+12
    with b.collide():
        wn=[(z,1.7,1.4,2.9,'a') for z in(6,14,27,34)];wall(b,(x0,z1),(x0,z0),F,M,1.3,ops=wn);wall(b,(x0,z1),(x0,z0),M,H,1.3,ops=[(z,1.7,1.4,2.9,'a') for z in(6,14,27,34)])
        for z in(z1,z0): wall(b,(x0,z),(x1,z),F,M,1.3,ops=[(8,1.7,1.4,2.9,'a'),(18,1.7,1.4,2.9,'a')]);wall(b,(x0,z),(x1,z),M,H,1.3,ops=[(8,1.7,1.4,2.9,'a'),(18,1.7,1.4,2.9,'a')])
        b.box(((x0+x1)/2,H+.3,(z0+z1)/2),(x1-x0+1.6,.7,z1-z0+1.6),FL)
        for p,q in(((x1-1,z1+.4),(x0-.4,z1+.4)),((x0-.4,z1+.4),(x0-.4,z0-.4)),((x0-.4,z0-.4),(x1-1,z0-.4))): crenel(b,p,q,H+.6,.5)
        with b.indoor():
            b.box((-27.5,F+.02,-22.5),(26,.1,38),FL,'f0ece4');wall(b,(x0,-20),(x1,-20),F,M,.7,ops=[(16,1.8,0,3.1,'a')])
            # upper floor with a stairwell along the hall side
            b.box((-30.4,M-.17,-22.5),(20.2,.35,38.2),WD,'c09468');b.box((-17.4,M-.17,-10.2),(5.8,.35,13.5),WD,'c09468');b.box((-17.4,M-.17,-37),(5.8,.35,9.2),WD,'c09468');stairs(b,(-16.4,F,-20.8),0,2.6,M-F,10.6,20,WD,'b88858')
            [b.box((-20.2,M+.5,z),(.09,1,.09),WD,'8a5a3a') for z in np.arange(-32.2,-17,.9)];b.box((-20.2,M+1,-24.6),(.12,.09,15.4),WD,'8a5a3a');b.colbox((-20.2,M+.5,-24.6),(.12,1,15.4))
            for z in(-16,-29): wall(b,(x0,z),(-21,z),M,H,.5,'plaster','f4ead8',ops=[(17,1.5,0,2.9,'a')])
            wall(b,(-22.4,z1),(-22.4,z0),M,H,.5,'plaster','f4ead8',ops=[(7,1.5,0,2.9,'a'),(19.5,1.5,0,2.9,'a'),(32,1.5,0,2.9,'a')])
            for i,(z,c) in enumerate(((-9.5,'8a2c34'),(-22.5,'2c4a6a'),(-35.5,'3c5c3a'))):
                bed(b,(-38.4,M,z),90,['6a2028','243c54','34482e'][i]);b.box((-31.6,M+.03,z),(6.4,.03,4.6),'fabric',['4a1a22','1e3040','2a3a26'][i]);[b.box((-31.6,M+.04,z+q*2.1),(6.2,.03,.12),'gold','a08050') for q in(-1,1)];[b.box((-31.6+q*3.0,M+.04,z),(.12,.03,4.2),'gold','a08050') for q in(-1,1)];table(b,(-25,M,z+3.6),90,1.7,.8,bench=False);chair(b,(-25,M,z+2.8),0);candle(b,(-25.4,M+.88,z+3.6));shelf(b,(-27.6,M,z+(5.4 if i!=1 else 5.8)-(.0 if i else .0)),180,2.0,2.4,300+i);b.box((-34,M+.4,z-4.4),(1.4,.8,.75),WD,'9a6a44',.06);b.box((-34,M+.55,z-4.4),(1.44,.08,.79),'brushed','8a7a5a',.02);b.lathe([(.18,0),(.24,.2),(.12,.45),(.16,.5)],'paint','4a7a8a',9,(-26.6,M,z-4.5));b.mark('warm',(-31,M+3.2,z));torch(b,(-22.8,M+2.3,z+2.2),-90);bx=(-33.6,M,z+3.3);b.lathe([(.36,0),(.10,.08),(.07,.62),(.30,.78),(.42,.98),(.36,.96)],'brushed','4a4238',10,bx);b.rock((bx[0],bx[1]+.93,bx[2]),(.30,.09,.30),'paint','ff6a20',1,.3,3,3,emit=1.4);b.flame((bx[0],bx[1]+.88,bx[2]),.55,.85);b.mark('fire',(bx[0],bx[1]+1.5,bx[2]));b.colbox((bx[0],bx[1]+.5,bx[2]),(.8,1,.8))
            # kitchen
            # the great hearth: a hood you could roast an ox under, a spit, and a bread oven to each side
            with b.at((-28,F+.05,-4.6)):
                for sg in(-1,1):
                    b.box((sg*2.5,1.25,-.2),(.9,2.5,2.3),ST,'d8c8b8',.07);b.box((sg*2.5,2.62,-.3),(1.15,.34,2.6),ST,'e8dccc',.06);b.lathe([(.20,0),(.16,.1),(.16,.9),(.22,1.0)],ST,'e8dccc',8,(sg*2.5,1.5,-1.42)) if 0 else None
                    b.box((sg*4.5,1.55,0),(3.1,3.1,1.9),ST,'d0c0b0',.08);b.box((sg*4.5,3.2,-.05),(3.3,.24,2.1),ST,'e8dccc',.05);P=[(sg*4.5-.62,.95),(sg*4.5+.62,.95),(sg*4.5+.62,1.55)]+[(sg*4.5+np.cos(q)*.62,1.55+np.sin(q)*.58) for q in np.linspace(.3,2.84,6)]+[(sg*4.5-.62,1.55)]
                    b.poly([(x,y,-.97) for x,y in P],[tuple(range(len(P)))[::-1]],'soil','201410',orient=False);b.poly([(x,y,-.97) for x,y in P],[tuple(range(len(P)))],'soil','201410',orient=False);[b.box((sg*4.5+np.cos(q)*.80,1.55+np.sin(q)*.76,-.98),(.26,.30,.16),ST,'c8a088',.04) for q in np.linspace(0,np.pi,9)];b.box((sg*4.5,.88,-1.06),(1.7,.12,.4),ST,'e8dccc',.03);[b.rock((sg*4.5-.4+.2*j,1.02,-.96),(.12,.07,.06),'paint','ff7020',1,.2,3,2,emit=1.6) for j in range(5)];b.box((sg*4.5,.36,-.98),(1.2,.5,.10),WD,'5a3a26',.02)
                b.box((0,3.02,-.5),(6.4,.5,2.7),ST,'e8dccc',.10);b.poly([(-3.1,3.27,-1.8),(3.1,3.27,-1.8),(3.1,3.27,.9),(-3.1,3.27,.9),(-1.5,5.95,-.6),(1.5,5.95,-.6),(1.5,5.95,.9),(-1.5,5.95,.9)],[(0,1,5,4),(1,2,6,5),(3,0,4,7)],ST,'d8c8b8');b.box((0,.10,-.3),(4.2,.24,2.2),ST,'a89888',.05);b.box((0,1.4,.62),(4.2,2.9,.2),ST,'5a4c44')
                for sg in(-1,1): b.box((sg*1.75,.85,-.55),(.09,1.5,.09),'brushed','3a363a');b.lathe([(.07,0),(.07,.08)],'brushed','3a363a',6,(sg*1.75,1.58,-.55))
                b.cyl((-2.0,1.60,-.55),(2.0,1.60,-.55),.035,.035,'brushed','4a464c',6);b.loft([((-.95,1.6,-.55),.05,.05),((-.75,1.6,-.55),.22,.22),((-.2,1.62,-.55),.34,.34),((.4,1.6,-.55),.30,.32),((.85,1.6,-.55),.12,.12),((1.0,1.6,-.55),.04,.04)],'leather','a05a34',10);b.cyl((2.0,1.6,-.55),(2.0,1.25,-.55),.03,.03,'brushed','4a464c',5)
                for k in range(7): b.cyl((-1.1+k*.32,.30,-.9+.2*(k%2)),(-.8+k*.32,.36+.1*(k%3),.1),.10,.08,'bark','5a4030',6)
                [b.rock((-1.2+k*.3,.32,-.4+.24*(k%2)),(.16,.08,.14),'paint','ff6a20',1,.3,3,3,emit=1.5) for k in range(9)];b.flame((0,.26,-.4),2.9,1.35);b.flame((.2,.26,-.7),2.0,.95)
                b.mark('fire',(0,1.3,-1.7));b.mark('fire',(-4.5,1.4,-1.7));[b.lathe([(.05,0),(.16,.05),(.19,.24),(.13,.32),(.15,.36)],'brushed',['b87848','6a6468','c88a50'][q%3],9,(-2.2+q*.9,3.27,-1.55)) for q in range(6)]
                for k in range(7): x=-6.9-.0+k*0;0
                for k in range(8):
                    x=(-5.75+k*.52) if k<5 else (3.4+(k-5)*.72);b.box((x,4.75,.78),(.05,.05,.12),'brushed','3a363a');b.box((x,4.45,.80),(.05,.5,.03),'brushed','6a6468');b.cyl((x,4.05,.82),(x,4.05,.74),.21+.03*(k%3),.21+.03*(k%3),'brushed',['c87848','b8683c','8a8a90'][k%3],18)
            b.cyl((-32.8,F+.35,-6.7),(-32.8,F+.36,-6.7),.01,.01,WD)
            for k in range(26): # firewood, stacked
                q=k%7;rw=k//7;b.cyl((-22.0+q*.21+.10*(rw%2),F+.17+rw*.19,-6.95),(-22.0+q*.21+.10*(rw%2),F+.17+rw*.19,-6.2),.10,.10,'bark',['8a6a50','7a5c44'][k%2],7)
            for px,pz in((-34.8,-13.2),(-20.6,-14.2)): b.colbox((px,F+3,pz),(1.1,6,1.1));b.box((px,F+.25,pz),(1.3,.5,1.3),ST,'e8dccc',.05);b.lathe([(.48,.5),(.44,.8),(.42,4.6),(.62,5.2),(.62,5.4)],ST,'e8dccc',10,(px,F,pz));b.box((px,F+5.55,pz),(1.5,.35,1.5),ST,'e8dccc',.05);torch(b,(px,F+2.5,pz+.42),0)
            # a dresser for the good plates, and barrels racked against the cold wall
            for dx in(-31.6,-20.6):
                b.colbox((dx,F+1.7,-19.2),(3.2,3.4,.9));b.box((dx,F+.5,-19.2),(3.2,.95,.85),WD,'6a4630',.03);b.box((dx,F+1.02,-19.2),(3.35,.09,.95),WD,'8a5c3c',.02);b.box((dx,F+2.2,-19.52),(3.1,2.3,.05),WD,'4c3222');[b.box((dx+q*1.55,F+2.2,-19.35),(.08,2.3,.42),WD,'6a4630') for q in(-1,1)];b.box((dx,F+3.42,-19.32),(3.4,.16,.55),WD,'7a5034',.04);[b.box((dx+q*.78,F+.5,-18.76),(1.4,.72,.04),WD,'8a5c3c',.02) for q in(-1,1)]
                for lv in range(3): y=F+1.55+.62*lv;b.box((dx,y,-19.36),(3.0,.05,.40),WD,'7a5034');[b.cyl((dx-1.25+.42*k,y+.23,-19.46),(dx-1.25+.42*k,y+.24,-19.42),.19,.19,'paint',['e8e0d0','5a7a94','c8b08a'][(k+lv)%3],18) if (k+lv)%4 else b.lathe([(.07,0),(.11,.1),(.06,.22),(.08,.26)],'paint','b0583a',8,(dx-1.25+.42*k,y+.02,-19.34)) for k in range(7)]
                [b.lathe([(.06,0),(.13,.08),(.13,.2),(.05,.28),(.05,.36)],'paint',['4a3a2a','6a7a5a'][k%2],8,(dx-1.1+k*.55,F+1.07,-19.1)) for k in range(5)]
            def cask(x,y,z,R=.52,ln=1.25): b.loft([((x,y,z-ln/2),R*.80,R*.80),((x,y,z-ln*.25),R*.97,R*.97),((x,y,z),R,R),((x,y,z+ln*.25),R*.97,R*.97),((x,y,z+ln/2),R*.80,R*.80)],WD,'8a5c3c',14);[b.loft([((x,y,z+q*ln-.03),R*k,R*k),((x,y,z+q*ln+.03),R*k,R*k)],'brushed','4a464c',14) for q,k in((-.40,.90),(-.18,1.01),(.18,1.01),(.40,.90))];b.cyl((x,y-.1,z+ln/2),(x,y-.1,z+ln/2+.12),.03,.03,WD,'5a3a26',5)
            with b.at((-40.0,F+.05,-15.6),(0,90,0)): [cask(x,.62,0) for x in(-1.15,0,1.15)];[cask(x,1.50,0) for x in(-.58,.58)];cask(0,2.38,0);b.colbox((0,1.3,0),(3.5,2.6,1.3));[b.box((0,.08,z),(3.6,.16,.16),WD,'5a3a26',.02) for z in(-.4,.4)]
            def basket(x,z,c,n=14,R=.42):
                b.lathe([(R*.75,0),(R,.32),(R*1.04,.38),(R*.9,.36)],'thatch','c89a5a',11,(x,F+.06,z));q=np.random.default_rng(int(abs(x*7+z*3)));[b.rock((x+np.cos(k*2.4)*R*.7*np.sqrt(k/n),F+.44+.10*(1-k/n)+.02*q.random(),z+np.sin(k*2.4)*R*.7*np.sqrt(k/n)),(.10,.09,.10),'paint' if c!='d8a058' else 'leather',hexc(c)*(.8+.35*q.random()),1,.1,3,0) for k in range(n)]
            for x,z,c in((-35.3,-10.6,'b8402c'),(-36.3,-11.3,'c8a040'),(-35.5,-11.8,'6a8a3c'),(-23.2,-12.9,'d8a058'),(-24.3,-13.0,'c87838'),(-19.6,-11.8,'7a9a48')): basket(x,z,c)
            for x,z,h_ in((-37.7,-8.0,.75),(-36.5,-8.2,.7),(-37.2,-8.9,.65)): b.box((x,F+h_/2+.05,z),(1.1,h_,.9),WD,'9a6a44',.03);[b.box((x,F+.05+h_*q,z),(1.14,.10,.94),WD,'7a5034',.01) for q in(.18,.82)]
            for k in range(4): b.lathe([(.36,0),(.40,.05),(.40,.20),(.36,.25)],'paint',['d8a848','e0c070'][k%2],14,(-23.6+.04*(k%2),F+.97+.25*k-0,-9.2)) if k<3 else None
            b.lathe([(.26,0),(.20,.7),(.17,.74)],WD,'9a6a44',10,(-25.0,F+.06,-17.6));b.cyl((-25.0,F+.7,-17.6),(-25.0,F+1.5,-17.6),.025,.025,WD,'7a5034',5)
            for k in range(6): # strings of garlic and onions down the pillars, hams on the beam
                [b.rock((-34.8+.46*np.cos(k*1.05),F+4.2-j*.13,-13.2+.46*np.sin(k*1.05)),(.07,.07,.07),'paint',['f0e8d8','c87838'][k%2],1,.1,3,0) for j in range(9)] if k%2==0 else None
            for k in range(6): x=-35.6+k*.62;b.cyl((x,F+5.4,-15),(x,F+4.8,-15),.012,.012,'thatch','ffffff',3);b.loft([((x,F+4.85,-15),.04,.04),((x,F+4.6,-15),.08,.07),((x+.02,F+4.3,-15),.20,.16),((x+.02,F+4.05,-15),.13,.11),((x,F+3.95,-15),.03,.03)],'leather',['8a3c2c','a05040'][k%2],9)
            table(b,(-28,F+.05,-11.5),90,7,1.6,bench=False);r=b.r
            for i in range(26): p=(-31.2+r.random()*6.4,F+.98,-12.1+r.random()*1.2);k=i%5;[lambda:b.rock(p,(.07,.07,.07),'paint',['c8402c','e8a030','78a040'][i%3],1,.1,3,0),lambda:b.rock(p,(.16,.09,.1),'leather','d8a058',1,.1,3,2),lambda:b.lathe([(.05,0),(.09,.08),(.05,.18),(.06,.2)],'paint',['4a7a8a','c8a060'][i%2],7,(p[0],F+.92,p[2])),lambda:b.box((p[0],F+.95,p[2]),(.38,.03,.24),WD,'e0b880',.01),lambda:b.cyl((p[0]-.09,p[1],p[2]),(p[0]+.12,p[1],p[2]),.035,.012,'paint','f08030',6)][k]()
            for i in range(7): z=-7+(-i*1.7);b.lathe([(.36,0),(.46,.5),(.36,1.0)],WD,'9a6a44',10,(-39.4,F+.05,z));[b.lathe([(.375+.05*(j==1),0),(.375+.05*(j==1),.06)],'brushed','4a464c',10,(-39.4,F+.1+.42*j,z)) for j in range(3)];b.colbox((-39.4,F+.5,z),(.9,1,.9))
            for i in range(9): x=-32+i;b.cyl((x,F+5.3,-11.5),(x,F+4.2,-11.5),.015,.015,'brushed','4a464c',3);k=i%3;(b.lathe([(.2,0),(.2,.1),(.03,.12),(.03,.4)],'brushed',['c87848','8a8a90'][i%2],9,(x,F+3.75,-11.5)) if k else b.rock((x,F+3.95,-11.5),(.13,.3,.13),'leather','a8503c',1,.1,3,1))
            # armoury
            for i in range(9):
                z=-23+(-i*1.95);b.box((-40.1,F+1.6,z),(.12,.12,1.6),WD,'7a5034')
                for j in range(4): zz=z-.6+.4*j;b.cyl((-39.9,F+.05,zz),(-39.9,F+2.5,zz),.025,.025,WD,'a87850',5);b.loft([((-39.9,F+2.45,zz),.03,.02),((-39.9,F+2.6,zz),.06,.02),((-39.9,F+3.0,zz),.003,.003)],'brushed','d8dce4',4,smooth=False)
            for i in range(5):
                x=-36.5+i*4.2;b.box((x,F+.2,-31),(.9,.4,.9),WD,'7a5034',.04)
                b.loft([((x,F+1.25,-31),.24,.17),((x,F+1.55,-31),.22,.17),((x,F+1.95,-31),.33,.22),((x,F+2.15,-31),.18,.13)],'brushed',['b8bcc4','d8b070','8890a0','b8bcc4','6a7484'][i],10);b.cyl((x,F+.4,-31),(x,F+1.3,-31),.05,.05,WD,'8a5c3c',5);b.lathe([(.13,0),(.17,.14),(.15,.3),(.03,.42)],'brushed','c8ccd4',9,(x,F+2.2,-31));b.box((x,F+2.38,-30.83),(.2,.035,.04),'glassdark','101010');[b.rock((x+s*.36,F+2.0,-31),(.17,.13,.2),'brushed','c0c4cc',1,0,3,2) for s in(-1,1)];b.loft([((x,F+2.58,-30.98),.02,.05),((x,F+2.8,-31.05),.03,.13),((x,F+2.65,-31.3),.02,.05)],'feather',['a83c2c','2c4a6a'][i%2],6);b.colbox((x,F+1.2,-31),(.9,2.4,.9))
                with b.at((x,F+2.6,z0+.8)): b.loft([((0,-.75,.05),.04,.03),((0,-.3,.06),.34,.05),((0,.35,.06),.46,.06),((0,.5,.05),.42,.04)],'paint',['a83c2c','2c5a7a','3c6a3a','c8a040','5a3a6a'][i],8,smooth=False);b.rock((0,.05,.13),(.12,.12,.08),'gold','ffffff',1,0,3,1)
            # kitchen counters, stores and a scullery
            for i in range(4):
                x=-37+i*2.1;b.box((x,F+.5,-3.95),(2.0,.95,.95),WD,'8a5c3c',.03);b.box((x,F+1.0,-3.95),(2.08,.08,1.05),ST,'e8dccc',.02);[b.box((x+q*.48,F+.5,-4.44),(.88,.75,.04),WD,'a87850',.02) for q in(-1,1)]
                for j in range(4): c=['c8402c','e8a030','78a040','f0e0c0'][(i+j)%4];(b.lathe([(.10,0),(.15,.12),(.09,.26),(.11,.30)],'paint',['b8583a','4a7a8a','d8b060'][j%3],8,(x-.7+j*.45,F+1.04,-3.9)) if (i+j)%2 else [b.rock((x-.7+j*.45+(m-1)*.12,F+1.12,-3.9+(m%2)*.12),(.08,.08,.08),'paint',c,1,.05,3,0) for m in range(3)])
            table(b,(-22,F+.05,-9.5),0,3.4,1.2,bench=False);b.box((-22,F+.95,-10.2),(.8,.06,.5),WD,'e0b880',.02);b.rock((-22,F+1.05,-10.2),(.24,.12,.16),'leather','c87858',1,.1,3,1);b.box((-21.6,F+.98,-9.6),(.05,.02,.4),'brushed','d0d4dc');[b.lathe([(.12,0),(.22,.10),(.23,.13)],'paint',['e8e0d0','5a8aa8','c8a060'][j],10,(-22.2+.3*(j%2),F+.92,-8.9+.4*j)) for j in range(3)]
            for i,(x,z,n) in enumerate(((-38.8,-18.2,4),(-19,-18.5,3),(-34.5,-18.6,3),(-18.6,-5.2,3))):
                for j in range(n): a=j*2.2;p=(x+.55*np.cos(a),F+.05,z+.35*np.sin(a));b.loft([((p[0],p[1],p[2]),.30,.28),((p[0],p[1]+.32,p[2]),.38,.33),((p[0],p[1]+.66,p[2]),.24,.22),((p[0],p[1]+.76,p[2]),.08,.08),((p[0],p[1]+.88,p[2]),.15,.13)],'fabric',hexc('d8c49a')*(.85+.25*r.random()),9)
            [b.cyl((-33+i*.9,F+5.4,-7),(-33+i*.9,F+4.6,-7),.012,.012,'thatch','ffffff',3) or b.loft([((-33+i*.9,F+4.7,-7),.05,.05),((-33+i*.9,F+4.35,-7),.17,.14),((-33+i*.9,F+4.1,-7),.05,.05)],'junglebark',['68a044','8a9a4a','a87aa8'][i%3],7) for i in range(7)]
            # armoury: pillars, muster table, racks, training kit
            for px in(-34.5,-21.5):
                for pz in(-26,-36): b.box((px,F+.25,pz),(1.3,.5,1.3),ST,'e8dccc',.05);b.lathe([(.48,.5),(.44,.8),(.42,4.6),(.62,5.2),(.62,5.4)],ST,'e8dccc',10,(px,F,pz));b.box((px,F+5.55,pz),(1.5,.35,1.5),ST,'e8dccc',.05)
            [b.box((-27.5,F+5.62,z),(25.5,.34,.42),WD,'7a5034') for z in(-23.5,-26,-31,-36,-39.5)];[b.box((-27.5,F+5.62,z),(25.5,.34,.42),WD,'7a5034') for z in(-6,-9,-12,-15,-18)]
            b.box((-28,F+.09,-36.3),(9,.03,3.4),'fabric','7a2830');table(b,(-28,F+.05,-36.3),90,6,1.4,bench=True)
            for i in range(7): b.box((-30.4+i*.8,F+.93,-36.3+.12*(i%2)),(.08,.025,1.0),'brushed','c8ccd4',.005);b.box((-30.4+i*.8,F+.94,-35.85+.12*(i%2)),(.26,.04,.05),'gold','c8a058')
            for i,(rx,rz,ry) in enumerate(((-17.2,-33.5,-90),(-17.2,-38.4,-90),(-24,-41,0),(-31.5,-41,0))):
                with b.at((rx,F+.05,rz),(0,ry,0)):
                    b.box((0,1.0,0),(3.0,.10,.14),WD,'7a5034');b.box((0,.35,0),(3.0,.10,.5),WD,'7a5034');[b.box((q*1.5,.65,0),(.12,1.3,.55),WD,'7a5034',.02) for q in(-1,1)]
                    for j in range(8): x=-1.25+j*.36;(b.box((x,.85,.12),(.07,1.05,.03),'brushed','d0d4dc',.01),b.box((x,1.42,.12),(.24,.05,.05),'gold','c8a058'),b.cyl((x,1.44,.12),(x,1.64,.12),.022,.022,'leather','4a3020',5)) if i%2 else (b.cyl((x,.4,.10),(x,1.9,.10),.022,.022,WD,'a87850',5),b.box((x+.10,1.72,.10),(.26,.34,.03),'brushed','b8bcc4',.01))
            for i,(x,z) in enumerate(((-39,-38.5),(-37.6,-40.4),(-15.8,-25),(-36.5,-23),(-16.2,-41))): b.box((x,F+.4,z),(1.1,.75,.8),WD,'9a6a44',.05);b.box((x,F+.80,z),(1.14,.08,.84),'brushed','8a7a5a',.02);[b.rock((x-.3+.2*j,F+.93,z),(.13,.09,.11),'brushed','a8acb8',1,0,3,0) for j in range(4)]
            [banner(b,(x,F+5.0,-20.45),180,1.5,2.9,c,'ffffff') for x,c in((-36,'2c4a6a'),(-31,'8a2c34'),(-19,'3c5c3a'))]
            # bedchambers: ceiling beams, wardrobe, fireside chairs, tapestry, writing things
            b.box((-31.7,H-.08,-22.5),(18.6,.06,37.6),WD,'8a5c3c')
            for z in np.arange(-40,-3,3.7): b.box((-31.7,H-.26,z),(18.4,.36,.34),WD,'5a3622')
            [b.box((x,H-.22,-22.5),(.24,.24,37.4),WD,'5a3622') for x in(-37,-31.7,-26.4)]
            for za,zb in((-3.7,-15.7),(-16.3,-28.7),(-29.3,-41.3)):
                for z,q in((za,-1),(zb,1)): b.box((-31.6,M+.75,z+q*.05),(18.0,1.5,.08),WD,'6a4630');b.box((-31.6,M+1.54,z+q*.08),(18.0,.12,.16),WD,'5a3622',.02);[b.box((x,M+.75,z+q*.10),(.10,1.4,.06),WD,'5a3622') for x in np.arange(-40,-23,1.45)]
            for i,(z,c) in enumerate(((-9.5,'8a2c34'),(-22.5,'2c4a6a'),(-35.5,'3c5c3a'))):
                b.box((-33,M+1.45,z-5.75),(2.3,2.8,.9),WD,'8a5c3c',.05);[b.box((-33+q*.55,M+1.45,z-5.28),(.98,2.4,.06),WD,'a87850',.02) for q in(-1,1)];b.box((-33,M+2.92,z-5.75),(2.5,.16,1.1),WD,'6a4228',.03);[b.rock((-33+q*.1,M+1.4,z-5.22),(.04,.04,.04),'gold','ffffff',1,0,2,0) for q in(-1,1)]
                banner(b,(-27,M+4.4,z-6.2),0,1.7,2.4,c,'ffffff');b.box((-28.2,M+.05,z+.6),(3.4,.03,2.6),'fabric','c8a878')
                for q,yw in((-.9,60),(1.1,-40)):
                    armchair(b,(-28.2+q,M+.02,z+.5),yw,['5a2028','22384e','32462c'][i])
                b.lathe([(.05,0),(.06,.5),(.42,.55),(.42,.6)],WD,'9a6a44',10,(-28.1,M+.02,z+1.4));b.lathe([(.05,0),(.09,.10),(.05,.24),(.06,.27)],'paint','5a8aa8',8,(-28.0,M+.63,z+1.4));candle(b,(-28.3,M+.62,z+1.5))
                b.box((-39.8,M+.4,z+2.0),(.8,.75,.7),WD,'9a6a44',.03);candle(b,(-39.8,M+.78,z+2.0));[b.box((-25.6+.35*j,M+.92+.05*(j%2),z+3.5),(.26,.05+.03*j,.34),'leather',BK[(i*3+j)%10],.01) for j in range(3)];[b.box((-41.0+.75,M+2.6,z+q*1.0+(-.3 if i else 0)),(.1,3.0,.55),'fabric',c,.03) for q in(-1,1)]
            for i,z in enumerate((-9.5,-22.5,-35.5)): b.box((-24.8,M+1.2,z-3.6),(1.6,2.4,.08),'gold','c8a058',.03);b.box((-24.8,M+1.2,z-3.55),(1.4,2.2,.04),'glassdark','a8c0d0')
            # corridor upstairs
            for z in(-7,-14,-38): b.box((-21.6,M+.45,z),(.5,.9,1.3),WD,'8a5c3c',.03);b.lathe([(.12,0),(.20,.2),(.10,.42),(.13,.48)],'paint',['4a7a8a','b8583a','d8b060'][int(-z)%3],9,(-21.6,M+.9,z));[b.rock((-21.6+.12*np.cos(a),M+1.55+.08*(int(a*2)%2),z+.12*np.sin(a)),(.10,.10,.10),'paint',['e8506a','f4c040','f0f0f8'][int(a*3)%3],1,0,3,0) for a in np.arange(0,6,1.)]
            for p in((-27,F+4.6,-12),(-28,F+4.4,-31)): chandelier(b,p,1.2,1.2)
            for z in(-8,-26,-38): torch(b,(-14.9,F+2.4,z),-90)
    b.farv=coarse(b,0.8);b.save('castle_west',2.5,14,split=5.)
def castle_tower():
    b=B(5);C=(0,-58);R=9.5;H=66;F=2.;n=16;turn=13.
    with b.collide():
        b.lathe([(R+2.4,-6),(R+1.6,.5),(R+.9,2.02)],ST,'d8d0c4',n,(C[0],0,C[1]),smooth=False);rtower(b,C,R,H,[(90,3.2,2.4,3.6),(90+45,H*.45,1.6,3),(270,H*.3,1.6,3),(0,H*.6,1.6,3),(200,H*.72,1.6,3)],roof=False,n=n)
        b.box((0,2.3,HZ-1.6),(5,2.1,3.6),FL,'ffffff',.03)
        with b.indoor():
            disc(b,C,3.35,R-.3,FL,n=n)
            tot=H-3.35;steps=int(tot/.24);revs=tot/turn;ri,ro=R-3.0,R-.55;ang=lambda y:np.pi/2+.75+(y-3.35)/turn*2*np.pi;o=b.solid
            for i in range(steps):
                y0=3.35+tot*i/steps;y1=y0+tot/steps;a0,a1=ang(y0),ang(y1)+.012;P=[(C[0]+np.cos(a)*r,C[1]+np.sin(a)*r) for a,r in((a0,ri),(a0,ro),(a1,ro),(a1,ri))];b.solid=False;b.prism(P,y1-.42,y1,FL,'ece6dc')
                if i%2==0 and i+2<=steps:
                    yb=y0;yc=3.35+tot*(i+2)/steps;c0,c1=ang(yb),ang(yc);V=[(C[0]+np.cos(a)*r,y,C[1]+np.sin(a)*r) for a,y in((c0,yb),(c1,yc)) for r in(ri,ro)];V+=[(x,y-.4,z) for x,y,z in V];k=b.cur;b.cur={};b.solid=True;b.poly(V,[(0,1,3,2),(4,5,7,6),(0,2,6,4),(1,3,7,5),(0,1,5,4),(2,3,7,6)],0);V=[(C[0]+np.cos(a)*(ri+dr),y+h,C[1]+np.sin(a)*(ri+dr)) for a,y in((c0,yb),(c1,yc)) for h in(0,1.) for dr in(0,.08)];b.poly(V,[(0,1,3,2),(4,5,7,6),(0,2,6,4),(1,3,7,5),(2,3,7,6)],0);b.cur=k;b.solid=False
                if i%4==0: a=ang(y1);p=np.array([C[0]+np.cos(a)*(ri+.06),y1,C[1]+np.sin(a)*(ri+.06)]);a2=ang(y1+tot/steps*4);q=np.array([C[0]+np.cos(a2)*(ri+.06),y1+tot/steps*4,C[1]+np.sin(a2)*(ri+.06)]);b.cyl(p,p+[0,1,0],.03,.03,'brushed','4a464c',4);b.cyl(p+[0,1,0],q+[0,1,0],.045,.045,WD,'8a5a3a',5,cap=False)
                if i%18==9: a=ang(y1);torch(b,(C[0]+np.cos(a)*(ro-.02),y1+2.1,C[1]+np.sin(a)*(ro-.02)),np.degrees(-a)-90)
            b.solid=o
            for lv in(1,2,3): # landings reached from the stair, floor spans the core
                y=3.35+turn*lv+3.0;disc(b,C,y,ri+.05,WD,'c09468',n);aa=ang(y);bz=np.degrees(-aa);r=ri-1.
                b.mark('warm',(C[0],y+3,C[1]))
                for k in range(5):
                    a=aa+np.pi*.55+k*.55
                    if lv==1: shelf(b,(C[0]+np.cos(a)*(ri-.5),y,C[1]+np.sin(a)*(ri-.5)),np.degrees(-a)-90,1.9,2.6,400+k)
                    if lv==2: # alchemist
                        q=(C[0]+np.cos(a)*(ri-.9),y,C[1]+np.sin(a)*(ri-.9));table(b,q,np.degrees(-a),1.8,.8,bench=False);[b.lathe([(.05,0),(.10,.06),(.09,.12),(.03,.18),(.035,.28)],'paint',['50f0a0','ff60a0','60b0ff','ffd040'][(j+k)%4],8,(q[0]+(j-1)*.35*np.sin(a),y+.88,q[2]-(j-1)*.35*np.cos(a)),emit=.9) for j in range(3)]
                    if lv==3: b.box((C[0]+np.cos(a)*(ri-.6),y+.35,C[1]+np.sin(a)*(ri-.6)),(1,.7,.7),WD,'a07048',.05);b.lathe([(.3,0),(.38,.4),(.3,.85)],WD,'8a5c3c',9,(C[0]+np.cos(a+.27)*(ri-.6),y,C[1]+np.sin(a+.27)*(ri-.6)))
            # open observatory on the summit
            disc(b,C,H,R+.4,FL,'ffffff',n,hole=(np.degrees(ang(H)-2.0)%360,np.degrees(ang(H)-2.0)%360+114,ri))
        b.lathe([(1.4,0),(1.2,.3),(.4,.6),(.3,1.6)],ST,'e8e0d4',10,(C[0],H,C[1]));c=np.array([C[0],H+3.6,C[1]])
        b.solid=False
        for k,(rr,tilt) in enumerate(((2.2,20),(2.7,65),(3.2,-35))):
            with b.at(c,(tilt,k*50,0)): b.loft([((np.cos(a)*rr,0,np.sin(a)*rr),.07,.07) for a in np.linspace(0,6.283,25)],'gold','ffffff',5,cap=False);b.rock((rr,0,0),(.26,.26,.26),'paint',['60c8ff','ff8a50','b080ff'][k],2,0,3,0,emit=.8)
        b.rock(c,(.75,.75,.75),'paint','ffd890',2,0,4,2,emit=2.);b.mark('warm',tuple(c+[0,.5,0]));[flag(b,(C[0]+np.cos(a)*(R+.7),H+.8,C[1]+np.sin(a)*(R+.7)),'2c4a6a',5) for a in(.8,2.35,3.9,5.5)]
    b.farv=coarse(b,0.8);b.save('castle_tower',4,14,split=5.)
def castle_court():
    b=B(6)
    with b.collide():
        # chapel
        cx,cz=62,44
        with b.at((cx,0,cz)):
            wall(b,(-7,14),(7,14),0,11,1.,ops=[(7,2.8,0,5,'a')]);wall(b,(-7,-14),(7,-14),0,11,1.,ops=[(7,3.4,3.,7,'a')]);[wall(b,(s*7,14),(s*7,-14),0,11,1.,ops=[(z,1.6,2.8,6,'a') for z in(4,10,18,24)]) for s in(-1,1)]
            for z in(14,-14): b.poly([(-7.5,11,z-.5),(7.5,11,z-.5),(0,19,z-.5),(-7.5,11,z+.5),(7.5,11,z+.5),(0,19,z+.5)],[(0,1,2),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],ST)
            for s in(-1,1):
                with b.at((s*4,15,0),(0,0,-s*46)): b.box((0,0,0),(12,.3,30),'slate','c8d0e0')
                for i,z in enumerate((10,4,-4,-10)):
                    for y in range(6):
                        for k in(-1,1): b.box((s*7,3.3+y*.92,z+k*.38),(.08,.84,.68),'paint',['ff5a3a','ffc04a','4a9aff','a05aff','50d090'][(i*2+y*3+k)%5],emit=1.0)
            for y in range(7):
                for k in range(4): b.box((-1.2+k*.8,3.4+y*.92,-14),(.7,.84,.08),'paint',['ffc04a','4a9aff','ff5a3a','a05aff'][(y*3+k)%4],emit=1.2)
            with b.indoor():
                b.box((0,.05,0),(13.4,.12,27.4),FL,'f4f0e8');[[b.box((s*3.4,.45,z),(4.2,.08,.5),WD,'8a5c3c',.02),b.box((s*3.4,.85,z+.26),(4.2,.7,.07),WD,'8a5c3c',.02),b.box((s*3.4,.25,z),(4.0,.4,.35),WD,'6a4228')] for s in(-1,1) for z in range(-6,11,2)];b.box((0,.6,-11),(3.2,1.1,1.3),'ring','ffffff',.08);[candle(b,(-1.3+.32*i,1.15,-11),.15+.1*(i%3)) for i in range(9)];b.mark('warm',(0,3,-10));b.mark('cool',(0,6,3));[chandelier(b,(0,6.5,z),1.1,6) for z in(6,-3)]
            b.lathe([(1.6,0),(1.5,4)],ST,'ffffff',8,(0,17,13));cone(b,(0,13),21,1.7,7,8)
        # fountain
        from ruins import mourner # the drowned kings: four hooded figures pour the lake back under a broken ring
        o8=lambda R,y0,y1,l=ST,t='c8c0b2',R1=None:b.loft([((0,y0,48),R,R),((0,y1,48),R1 or R,R1 or R)],l,t,8,smooth=False,phase=np.pi/8)
        for k,R in enumerate((7.6,7.0,6.4)): o8(R,-.1 if k==0 else .16*k-.02,.16*(k+1),FL,['a8a294','b4ae9e','c0b8a8'][k])
        for k in range(8):
            a0,a1=(k+.5)*np.pi/4,(k+1.5)*np.pi/4;p,q=[np.array([np.cos(a)*5.75,0,48+np.sin(a)*5.75]) for a in(a0,a1)];m=(p+q)/2;L_=np.hypot(*(q-p)[[0,2]]);yw=np.degrees(np.arctan2(-(q-p)[2],(q-p)[0]))
            with b.at((m[0],.46,m[2]),(0,yw,0)):
                b.box((0,.45,0),(L_,.95,.62),ST,'b8b0a0',.03);b.box((0,.10,0),(L_+.1,.22,.86),ST,'a09888',.05);b.box((0,1.0,0),(L_+.2,.20,.92),ST,'d4ccbc',.06);[b.box((u*L_*.31,.52,q_*.33),(L_*.25,.42,.05),ST,'a49c8c',.02) for u in(-1,0,1) for q_ in(-1,1)]
            c=np.array([np.cos(a0)*5.95,.46,48+np.sin(a0)*5.95])
            with b.at(tuple(c),(0,-np.degrees(a0),0)): b.box((0,.62,0),(1.1,1.35,1.1),ST,'c0b8a8',.07);b.box((0,1.34,0),(1.3,.18,1.3),ST,'d4ccbc',.05);b.lathe([(.34,1.43),(.16,1.55),(.34,1.78),(.36,1.98),(.18,2.2),(.03,2.42)],ST,'c8c0b0',8,(0,0,0),smooth=False) if k%2 else (b.lathe([(.22,1.42),(.16,1.6),(.40,1.86),(.44,1.98),(.34,1.96)],'brushed','4a4238',10),b.rock((0,1.93,0),(.3,.09,.3),'paint','ff6a20',1,.3,3,3,emit=1.4),b.flame((0,1.88,0),.62,1.05),b.mark('fire',(0,2.5,0)))
        o8(5.6,.40,.50,'mossrock','6a7468');o8(2.5,.4,1.5,ST,'a8a090',2.3);o8(2.6,1.46,1.72,ST,'c8c0b0');o8(1.9,1.7,2.5,ST,'b4ac9c',1.7);o8(2.0,2.46,2.66,ST,'d0c8b8')
        for k in range(4):
            a=k*np.pi/2+np.pi/4;d=np.array([np.cos(a),0,np.sin(a)]);mourner(b,(d[0]*1.42,2.3,48+d[2]*1.42),np.degrees(np.arctan2(d[0],d[2])),.74,lantern=False);h=np.array([0,0,48])+d*(1.42+.92*.74+.05);b.lathe([(.05,0),(.20,.07),(.30,.17),(.32,.24),(.27,.22)],'gold','a88a58',10,(h[0],4.42,h[2]));b.mark('pour',(h[0]+d[0]*.26,4.60,h[2]+d[2]*.26))
        b.lathe([(.55,2.6),(.36,3.2),(.30,5.4),(.42,5.7),(.5,5.9)],ST,'c0b8a8',8,(0,0,48),smooth=False);b.loft([((np.cos(a)*1.55,7.55+np.sin(a)*1.55,48),.15,.26) for a in np.linspace(-1.57+.0,3.55,23)],ST,'d8d0c0',4,smooth=False,phase=.785);b.loft([((np.cos(a)*1.55,7.55+np.sin(a)*1.55,48.20),.05,.03) for a in np.linspace(-1.5,3.5,23)],'gold','e0b868',4,emit=.35);b.loft([((np.cos(a)*1.55,7.55+np.sin(a)*1.55,47.80),.05,.03) for a in np.linspace(-1.5,3.5,23)],'gold','e0b868',4,emit=.35)
        b.mark('pool',(0,1.22,48));b.mark('cool',(0,2.0,48))
        # smithy
        with b.at((-64,0,46),(0,90,0)):
            wall(b,(-7,-4),(7,-4),0,4.6,.6);wall(b,(-7,-4),(-7,4),0,4.6,.6);[b.box((x,2.3,4),(.35,4.6,.35),WD,'7a5034',.04) for x in(-6.8,0,6.8)]
            with b.at((0,5.7,0),(-19,0,0)): b.box((0,0,0),(15.6,.25,10),'rooftile','988680');[b.box((x,-.24,0),(.18,.26,9.8),WD,'5a4232') for x in np.arange(-7.2,7.3,1.6)];b.box((0,.1,-4.9),(15.8,.2,.3),WD,'5a4232')
            for x in(-7.0,-2.4,2.4,7.0): b.box((x,1.6,-4.55),(.9,3.2,.7),ST,'a89c8a',.08);b.box((x,3.35,-4.42),(.9,.5,.4),ST,'b4a894',.12)
            for x in(-4.7,0.,4.7): b.box((x,2.9,-4.33),(1.3,.9,.08),'paint','ff9a50',emit=.6);[b.box((x+q*.33,2.9,-4.38),(.07,.95,.07),'brushed','2c2a2c') for q in(-1,0,1)];b.box((x,3.45,-4.40),(1.8,.22,.26),ST,'b4a894',.03);b.box((x,2.38,-4.42),(1.7,.14,.3),ST,'b4a894',.03)
            for q in range(9):
                for e in range(4-(q in(0,8))): b.cyl((-6.2+q*.43+.2*(e%2),.22+e*.37,-5.7),(-6.2+q*.43+.2*(e%2),.22+e*.37,-4.75),.19,.18,'bark',hexc('a08870')*(.8+.4*b.r.random()),6)
            for q in range(5): b.rock((3.2+b.r.random()*2,.18,-5.2-b.r.random()*.8),(.45,.28,.4),'rock','3c3a3c',1,.2,2,0)
            [b.lathe([(.30,1.1),(.42,1.18),(.42,1.26),(.30,1.34)],'brushed','4a4648',12,(-7.42,.6+q*.0,z)) for q,z in enumerate((-1.4,1.0))];b.box((-7.38,2.2,-.2),(.12,.12,4.6),WD,'5a4232')
            b.box((-4,.8,-2.6),(3,1.6,2),ST,'c8c0b8',.08);b.box((-4,1.65,-2.5),(2.2,.12,1.3),'paint','ff6a20',.03,emit=2.6);b.box((-4,4.2,-3),(1.8,6,1.3),ST,'c8c0b8',.08,taper=.6);b.mark('fire',(-4,2.4,-1.4));b.flame((-4,1.62,-2.4),1.7,.9)
            b.box((0,.35,-.5),(.7,.7,.6),'bark','ffffff',.05);b.box((0,.85,-.5),(.45,.28,1.0),'brushed','5a5c66',.05,taper=1.2);b.loft([((0,.92,.0),.18,.10),((0,.95,.45),.01,.01)],'brushed','5a5c66',6)
            table(b,(4,0,-2.6),90,4,1,bench=False);[b.box((3+i*.5,.95,-2.6),(.07,.03,.8),'brushed','c8ccd4') for i in range(5)];[b.lathe([(.36,0),(.45,.5),(.36,1)],WD,'8a5c3c',10,(5.8,0,z)) for z in(.4,1.5)]
        # stable
        with b.at((-66,0,8),(0,90,0)):
            wall(b,(-10,-3.5),(10,-3.5),0,4,.4,WD,'a07048');[wall(b,(x,-3.5),(x,3.5),0,2 if abs(x)<9 else 4,.25,WD,'9a6a44') for x in(-10,-5,0,5,10)];[b.box((x,2,3.5),(.3,4,.3),WD,'7a5034',.04) for x in(-10,-5,0,5,10)]
            for s in(-1,1):
                with b.at((0,5.0,s*2.3),(s*26,0,0)): b.box((0,0,0),(21.5,.3,5.6),'thatch','b4a680',.05)
            for i in range(7): b.cyl((-9+i*2.9,.45,-2.4),(-7.9+i*2.9,.45,-2.4),.5,.5,'thatch','ffffff',10)
            # the yard side: framing, half doors, tack, a hay loft and a trough
            for x in np.arange(-10,10.1,2.5): b.box((x,2,-3.76),(.24,4.05,.16),WD,'6a4830',.02)
            for y in(.35,2.1,3.85): b.box((0,y,-3.75),(20.3,.18,.12),WD,'6a4830',.02)
            for i in range(8):
                x=-8.75+2.5*i;b.box((x,1.2,-3.73),(.10,2.2,.06),WD,'5e402a') if 0 else None
                if i in(1,4,6): b.box((x,2.95,-3.74),(1.3,1.0,.08),'paint','1c1614');[b.box((x+q*1.05,2.95,-3.86),(.74,1.06,.06),WD,'8a3a2c',.01) for q in(-1,1)];b.box((x,2.40,-3.86),(1.5,.10,.20),WD,'7a5034',.01)
                elif i in(0,3): [b.lathe([(.16,0),(.19,.02),(.16,.04)],'brushed','6a6668',14,(x-.5+.5*q,0,0)) for q in()];[b.loft([((x-.6+.6*q+.17*np.cos(a),1.35+.24*np.sin(a),-3.86),.022,.030) for a in np.linspace(-.9,4.0,11)],'brushed','70696a',5) for q in range(3)]
                else: b.box((x,1.5,-3.80),(1.5,.08,.08),WD,'8a5c3c');[b.cyl((x-.55+.36*q,1.5,-3.82),(x-.55+.36*q,1.46,-3.98),.018,.018,'brushed','4a4648',5) for q in range(4)];[b.loft([((x-.55+.72*q+.13*np.cos(a),1.18+.26*np.sin(a),-3.92),.016,.020) for a in np.linspace(1.6,7.8,13)],'leather','5a3420',5) for q in(0,1)]
            b.box((5.2,.42,-4.55),(2.6,.55,.8),WD,'7a5034',.03);b.box((5.2,.62,-4.55),(2.36,.12,.56),'paint','3a5a64',.02);[b.box((5.2+q*1.0,.16,-4.55),(.16,.32,.9),WD,'5e402a') for q in(-1,1)];b.colbox((5.2,.4,-4.55),(2.6,.8,.8))
            for i in range(5): b.cyl((-6.6+1.12*(i%3)+.55*(i//3),.50+.86*(i//3),-4.95),(-6.6+1.12*(i%3)+.55*(i//3),.50+.86*(i//3),-4.05),.50,.50,'thatch','e8d8a0',14)
            for x in(-9.95,9.95): [b.box((x+np.sign(x)*.16,1.95,z),(.10,3.9,.18),WD,'6a4830') for z in(-3.3,0,3.3)];b.loft([((x+np.sign(x)*.18,.4,-3.1),.05,.07),((x+np.sign(x)*.18,3.5,-.2),.05,.07)],WD,'6a4830',4,smooth=False)
        for i in range(10): a=i*2.4;b.box((40+np.cos(a)*3,.5,16+np.sin(a)*3),(1,1,1),WD,hexc('b88858')*(.8+.4*b.r.random()),.05)
        for x in(-11.6,11.6):
            for z in(22,34,60,72,84): b.box((x,1.7,z),(.22,3.4,.22),'brushed','3a383e',.03);b.box((x,.2,z),(.6,.4,.6),ST,'ffffff',.05);b.box((x,3.6,z),(.36,.5,.36),'paint','ffc060',.05,emit=2.4);b.lathe([(.32,0),(.04,.3)],'brushed','3a383e',6,(x,3.85,z));b.mark('warm',(x,3.4,z))
    b.farv=coarse(b,0.8);b.save('castle_court',3,14,split=5.)
def stallframe(b,c1,c2,seed,back=False):
    """a trestle under a striped awning that sags between its poles. The buyer stands at +z"""
    r=np.random.default_rng(seed);W=1.95
    for sx in(-1,1):
        b.cyl((sx*W,0,1.05),(sx*W+.02*sx,2.35,1.10),.055,.045,'bark',hexc('a88860'),7);b.cyl((sx*W,0,-1.15),(sx*W,2.95,-1.15),.06,.05,'bark',hexc('a88860'),7);b.cyl((sx*W,2.32,1.12),(sx*W,2.90,-1.2),.035,.035,'bark',hexc('a88860'),6)
        b.box((sx*1.55,.42,.42),(.07,.86,.07),WD,'8a5c3c');b.box((sx*1.55,.42,-.38),(.07,.86,.07),WD,'8a5c3c');b.box((sx*1.55,.30,0),(.06,.07,.9),WD,'7a5034')
    for q in(1.10,-1.15): b.cyl((-W-.15,2.36 if q>0 else 2.96,q),(W+.15,2.36 if q>0 else 2.96,q),.04,.04,'bark',hexc('a88860'),6)
    [b.box((0,.87,-.42+.21*k),(3.7,.05,.20),WD,hexc('c09460')*(.85+.3*r.random()),.008) for k in range(5)];b.colbox((0,.46,0),(3.7,.92,1.1))
    n,m=10,5;Q=lambda u,v:(-2.12+4.24*u,2.98-.62*v**.9-.10*np.sin(np.pi*v)*(1-.55*abs(np.cos(np.pi*u*2)))-.02*np.cos(u*31),-1.22+2.62*v)
    for k in range(n):
        V=[Q((k+a)/n,g/m) for g in range(m+1) for a in(0,1)];h=V[-2:];mid=[(h[0][0]*(1-t)+h[1][0]*t,h[0][1]-.20-.10*np.sin(np.pi*t),h[0][2]+.05) for t in(0,.25,.5,.75,1)];F=[(2*g,2*g+1,2*g+3,2*g+2) for g in range(m)];c=c1 if k%2 else c2
        b.poly(V,F,'fabric',c,orient=False);b.poly(V,[f[::-1] for f in F],'fabric',hexc(c)*.62,orient=False);o=len(V)-2;b.poly([h[0],h[1],*mid],[(0,2,3,4,5,6,1)],'fabric',c,orient=False);b.poly([h[0],h[1],*mid],[(0,2,3,4,5,6,1)[::-1]],'fabric',hexc(c)*.7,orient=False)
    if back: b.poly([(-1.9,2.8,-1.2),(1.9,2.8,-1.2),(1.9,1.0,-1.24),(-1.9,1.0,-1.24)],[(3,2,1,0)],'fabric',c1,orient=False);b.poly([(-1.9,2.8,-1.22),(1.9,2.8,-1.22),(1.9,1.0,-1.26),(-1.9,1.0,-1.26)],[(0,1,2,3)],'fabric',hexc(c1)*.8,orient=False)
def basket(b,p,R=.24,h=.16,c='c09050'): b.lathe([(R*.8,0),(R,h),(R*1.06,h+.02),(R*.96,h+.02),(R*.9,h*.55),(.01,h*.5)],'thatch',c,11,p)
def wares(b,k,seed):
    """0 fruit 1 bread 2 cloth 3 pots 4 fish 5 arms 6 cheese 7 flowers 8 lanterns 9 spice"""
    r=np.random.default_rng(seed);T=.90
    def tray(x,z=.12,w=.70,d=.9):
        with b.at((x,T+.10,z),(16,0,0)): b.box((0,0,0),(w,.03,d),WD,'b88858');[b.box((q*w/2,.05,0),(.03,.13,d),WD,'9a6a44') for q in(-1,1)];[b.box((0,.05,q*d/2),(w,.13,.03),WD,'9a6a44') for q in(-1,1)]
    top=lambda z:T+.13-(z-.12)*.287
    if k==0:
        from city import fruit
        for i in range(5):
            x=-1.48+.74*i;tray(x);f=[0,1,5,3,4,7,2][(i+seed)%7]
            for u in range(3 if f==5 else 4):
                for v in range(4 if f==5 else 5): z=-.22+.68*v/(3 if f==5 else 4);fruit(b,f,(x-.24+.48*u/(2 if f==5 else 3),top(z),z),r)
        for i in range(3): basket(b,(-1.2+1.2*i,.0,.95),.30,.26);[fruit(b,6,(-1.2+1.2*i+.17*np.cos(a),.16,.95+.17*np.sin(a)),r) for a in np.arange(6)*1.05]
    elif k==1:
        for i in range(6):
            x=-1.5+.6*i;basket(b,(x,T,.22+.08*(i%2)),.27,.15)
            for q in range(6): a=q*1.05+i;R=.15 if q else 0;b.rock((x+R*np.cos(a),T+.17+.03*(q%2),.22+.08*(i%2)+R*np.sin(a)),(.095,.065,.085) if i%2 else (.08,.06,.12),'paint',hexc(['b87838','c89048','96602c'][q%3]),1,.06,2,2,smooth=True)
        for i in range(9): x=-1.5+.37*i;b.loft([((x-.02,T+.05,-.42),.02,.02),((x,T+.07,-.34),.055,.05),((x,T+.075,-.12),.062,.055),((x+.02,T+.06,.02),.02,.02)],'paint','b07434',8);[b.box((x,T+.122,-.33+.07*q),(.07,.012,.012),'paint','e8cc98') for q in range(3)]
        for i in range(4): b.lathe([(.14,0),(.20,.05),(.19,.10),(.06,.13),(.01,.13)],'paint','a86a30',12,(-1.3+.87*i,1.72,-.95))
        b.box((0,1.69,-.95),(3.6,.04,.36),WD,'9a6a44');[b.box((sx*1.7,1.3,-1.05),(.05,.8,.05),WD,'8a5c3c') for sx in(-1,1)]
    elif k==2:
        P_=['8a2c34','c89a3a','34586a','5a7a4a','6a3a6a','d8c8a8','b8643a','2c3a5a','88a4a0'];n=0
        for lay in range(3):
            for i in range(7-lay): c=P_[(n*5+seed)%9];n+=1;x=-1.45+.48*i+.24*lay;b.cyl((x,T+.10+.17*lay,-.42),(x,T+.10+.17*lay,.44),.098,.098,'fabric',c,12);b.cyl((x,T+.10+.17*lay,-.46),(x,T+.10+.17*lay,.48),.024,.024,WD,'c8a070',6)
        for i in range(6): # lengths hung from the front pole
            x=-1.62+.65*i;c=P_[(i*2+seed+1)%9];L_=.75+.35*((i*3)%4)/3;V=[(x-.24+.48*u/6,2.33-L_*v/3,1.11+.035*np.sin(u*2.1+i+v*.6)*(.3+v/3)) for v in range(4) for u in range(7)];F=[(v*7+u,v*7+u+1,v*7+u+8,v*7+u+7) for v in range(3) for u in range(6)]
            if i in(1,2,3,4): continue
            b.poly(V,F,'fabric',c,orient=False);b.poly(V,[f[::-1] for f in F],'fabric',hexc(c)*.8,orient=False)
    elif k==3:
        for i in range(13):
            x=-1.6+.267*i;z=.30-.32*(i%3);s_=.75+.45*r.random();c=['b86a44','a8583a','4a7a8a','d8ccb0','6a5a4a'][int(r.integers(5))];f=[[(.07,0),(.13,.08),(.15,.18),(.10,.28),(.055,.33),(.08,.38),(.065,.38),(.04,.32)],[(.08,0),(.17,.07),(.19,.13),(.175,.13),(.06,.03)],[(.06,0),(.10,.10),(.085,.24),(.10,.27),(.085,.27),(.05,.05)]][i%3];b.lathe([(a*s_,h*s_) for a,h in f],'paint',c,12,(x,T,z))
        for i in range(5): b.lathe([(.18,0),(.30,.22),(.34,.45),(.24,.66),(.15,.74),(.19,.80),(.16,.80),(.12,.72)],'paint',['b06040','9a5236','c07850'][i%3],13,(-1.7+.85*i,0,.98+.1*(i%2)))
        for i in range(6): b.lathe([(.05,0),(.10,.07),(.11,.16),(.06,.24),(.07,.27),(.05,.27)],'paint',['4a7a8a','d8ccb0','b86a44'][i%3],10,(-1.5+.6*i,1.71,-.95))
        b.box((0,1.69,-.95),(3.6,.04,.36),WD,'9a6a44');[b.box((sx*1.7,1.3,-1.05),(.05,.8,.05),WD,'8a5c3c') for sx in(-1,1)]
    elif k==4:
        b.box((0,T+.03,.04),(3.5,.05,.92),'slate','8a98a4',.02)
        for i in range(16):
            x=-1.55+.207*i;z=.10+.10*(i%2);L_=.30+.14*r.random();c=hexc(['8a9aa8','a8b0b4','c87a5a','6a8088'][int(r.integers(4))]);b.loft([((x,T+.085,z-L_*.5),.030,.006),((x,T+.085,z-L_*.36),.014,.010),((x,T+.09,z-.05),.045,.030),((x,T+.09,z+L_*.25),.042,.030),((x,T+.085,z+L_*.42),.008,.008)],'paint',c,8);b.box((x+.03,T+.105,z+L_*.33),(.012,.008,.012),'paint','101010')
        for i in range(11): x=-1.6+.32*i;b.cyl((x,2.40,-.9),(x,2.30,-.9),.006,.006,'bark','c8a878',3);b.loft([((x,2.30,-.9),.008,.008),((x,2.24,-.9),.035,.025),((x,2.02,-.9),.05,.032),((x,1.90,-.9),.012,.012),((x,1.84,-.9),.045,.008)],'paint',['b0a08c','a86a50'][i%2],7)
        b.cyl((-1.9,2.40,-.9),(1.9,2.40,-.9),.022,.022,'bark','a88860',5)
    elif k==5:
        def sword(p,yaw,L_=.85):
            with b.at(p,(0,yaw,0)): b.loft([((0,0,-.02),.030,.007),((0,0,L_*.8),.024,.006),((0,0,L_),.003,.003)],'brushed','d0d6e0',4,smooth=False);b.box((0,0,-.03),(.20,.022,.03),'gold','c8a050',.005);b.cyl((0,0,-.04),(0,0,-.17),.014,.014,'leather','5a3424',6);b.rock((0,0,-.185),(.022,.022,.022),'gold','c8a050',1,0,2,0)
        [sword((-1.5+.36*i,T+.03,-.34),r.normal()*4,.62+.2*r.random()) for i in range(6)]
        for i in range(4): x=.95+.24*i;b.cyl((x,T+.02,-.35),(x,T+.02,.38),.013,.013,WD,'8a5c3c',6);b.poly([(x-.02,T+.035,.30),(x+.02,T+.035,.30),(x+.10,T+.035,.40),(x-.10,T+.035,.40),(x-.02,T+.0,.30),(x+.02,T+.0,.30),(x+.10,T+.02,.40),(x-.10,T+.02,.40)],[(3,2,1,0),(4,5,6,7),(2,3,7,6),(0,1,5,4)],'brushed','b8bec8')
        for i in range(4):
            x=-1.35+.9*i;c=['8a2c34','2c4a6a','3c5c3a','c89a3a'][i]
            with b.at((x,1.85,-1.02),(12,0,0)): b.cyl((0,0,0),(0,0,.05),.33,.33,'planks',c,18);b.loft([((.335*np.cos(a),.335*np.sin(a),.03),.022,.022) for a in np.linspace(0,6.283,19)],'brushed','9aa0a8',5);b.lathe([(.11,0),(.09,.05),(.02,.09)],'brushed','b0b6c0',12,(0,0,0)) if 0 else b.rock((0,0,.06),(.10,.10,.06),'brushed','b0b6c0',1,0,3,0)
        for i in range(3): b.lathe([(.13,0),(.145,.06),(.14,.15),(.09,.23),(.02,.27)],'brushed','a8b0bc',12,(-.2+.42*i,T+.02,.30));b.box((-.2+.42*i,T+.10,.445),(.022,.13,.02),'gold','c8a050')
    elif k==6:
        for i in range(8):
            x=-1.5+.43*i;R=.17+.04*(i%2);n=1+int(r.integers(3))
            for q in range(n): b.cyl((x,T+.01+.125*q,.12-.25*(i%2)),(x,T+.125+.125*q,.12-.25*(i%2)),R,R,'paint',['e8c060','d89a40','f0e0b0','c8502e'][(i+q)%4],16)
        for i in range(4): a=.55;x=-1.3+.87*i;V=[(x,T,.30),(x+.26*np.sin(a),T,.30+.26*np.cos(a)-.1),(x-.26*np.sin(a),T,.30+.26*np.cos(a)-.1)];b.poly(V+[(p[0],T+.12,p[2]) for p in V],[(3,5,4),(0,1,4,3),(1,2,5,4),(2,0,3,5)],'paint','f0d070')
        for i in range(9): x=-1.5+.37*i;b.cyl((x,2.40,-.9),(x,2.2,-.9),.006,.006,'bark','c8a878',3);b.lathe([(.015,.30),(.06,.24),(.09,.12),(.06,.02),(.01,0)],'leather',['b05a40','c88a50'][i%2],9,(x,1.92,-.9))
        b.cyl((-1.9,2.40,-.9),(1.9,2.40,-.9),.022,.022,'bark','a88860',5)
    elif k==7:
        for i in range(14):
            row=i%2;x=-1.6+.247*i;y,z=(T,.10-.0*row) if row else (0,.98);R=.15 if row else .20;b.lathe([(R*.7,0),(R,R*1.5),(R*.9,R*1.5),(R*.8,R*1.2),(.01,R*1.2)],'paint' if i%3 else 'thatch',['b06040','8a9aa0','c09050'][i%3],10,(x,y,z));c=['e85a6a','f0c040','f4f0f0','8a6ad8','f08a40'][int(r.integers(5))]
            for q in range(5): a=q*1.257+i;b.card((x+.05*np.cos(a),y+R*1.1,z+.05*np.sin(a)),(np.cos(a)*.5,1,np.sin(a)*.5),(-np.sin(a),0,np.cos(a)),.34,.42,'bloom' if q%2 else 'flower',c)
        for i in range(9): x=-1.6+.4*i;[b.card((x,2.36,-.9),(np.cos(a)*.2,-1,np.sin(a)*.2),(-np.sin(a),0,np.cos(a)),.2,.42,'fern',hexc(['7a8a4a','9a8a5a','8a6a9a'][i%3])) for a in(0,1.57)]
        b.cyl((-1.9,2.40,-.9),(1.9,2.40,-.9),.022,.022,'bark','a88860',5)
    elif k==8:
        def lan(p,s_,c,hang=0):
            x,y,z=p;b.lathe([(.09*s_,0),(.10*s_,.03*s_)],'brushed','4a4238',6,p);b.lathe([(.075*s_,.03*s_),(.085*s_,.12*s_),(.075*s_,.22*s_)],'paint',c,6,p,emit=1.2,cap=False);b.lathe([(.11*s_,.22*s_),(.05*s_,.30*s_),(.012*s_,.34*s_)],'brushed','4a4238',6,p);hang and b.cyl((x,y+.33*s_,z),(x,hang,z),.005,.005,'brushed','3a3630',3)
        C_=['ffb04a','ff8a4a','ffd070','8ad0ff','ff9a7a'];[lan((-1.55+.345*i,T,.25-.3*(i%2)),.9+.5*r.random(),C_[i%5]) for i in range(10)];[lan((-1.6+.4*i,1.86-.12*(i%3),.95),.9,C_[(i*2+1)%5],2.36) for i in range(9) if i not in(3,4,5)];[lan((-1.6+.4*i,1.90-.12*(i%2),-.85),1.1,C_[(i*3)%5],2.55) for i in range(9)]
        b.cyl((-1.9,2.55,-.85),(1.9,2.55,-.85),.022,.022,'bark','a88860',5);b.mark('warm',(0,1.9,.3))
    else:
        for i in range(12):
            x=-1.55+.565*(i%6);z=.30-.46*(i//6);c=['d8782a','c83a24','e8c040','6a8a3a','8a4a2a','e8dcc0','7a3a5a','b8902a'][(i+seed)%8];basket(b,(x,T,z),.23,.10,'a87a48');b.lathe([(.205,.09),(.15,.17),(.07,.25),(.01,.29)],'paint',c,12,(x,T,z),cap=False)
        for i in range(14): x=-1.6+.246*i;b.lathe([(.05,0),(.055,.12),(.03,.15),(.03,.19)],'paint',['4a8a7a','a84a5a','d8a83a','5a5a9a','8ab04a'][i%5],8,(x,1.71,-.95),emit=.25)
        b.box((0,1.69,-.95),(3.6,.04,.36),WD,'9a6a44');[b.box((sx*1.7,1.3,-1.05),(.05,.8,.05),WD,'8a5c3c') for sx in(-1,1)]
MARKET=[(-24,62,90,2,'8a2c34'),(-24,74,90,3,'34586a'),(-24,86,90,6,'c89a3a'),(24,62,-90,0,'5a7a3a'),(24,74,-90,1,'b8643a'),(24,86,-90,5,'6a3a3a'), # x z yaw wares awning
 (-16.2,65.6,90,9,'c8782e'),(-16.2,78,90,7,'5a7a4a'),(16.2,65.6,-90,8,'5a3a6a'),(16.2,78,-90,2,'2c4a6a'),(-16.2,90,90,0,'a03a2c'),(16.2,90,-90,4,'34707a')]
def castle_market():
    """the market between the gate and the fountain: twelve stalls in two rows, their stock behind them, and pennants over the way"""
    b=B(71);r=b.r
    with b.collide():
        for i,(x,z,yw,k,c) in enumerate(MARKET):
            with b.at((x,0,z),(0,yw,0)):
                stallframe(b,c,'f0e4cc',i,k in(2,5));b.solid=False
                with b.detail(): wares(b,k,i*7+1)
                b.solid=True
        for i,(x,z) in enumerate(((-20.6,69.6),(20.8,70.4),(-20.4,84),(20.6,83.6),(-27.5,68),(27.6,80.6))): clutter(b,x,z,4,40+i)
        b.solid=False
        for z in(60,72,84): # pennants from lamp to lamp
            Q=[np.array([-11.6+23.2*u,3.75-1.0*4*u*(1-u),z]) for u in np.linspace(0,1,25)];b.loft([(tuple(q),.012,.012) for q in Q],'bark','8a7a60',4)
            for k,(p,q) in enumerate(zip(Q,Q[1:])): c=['8a2c34','e0c070','34586a','e8dcc0','5a7a4a'][k%5];m=(p+q)/2;V=[tuple(p*.9+q*.1),tuple(p*.1+q*.9),(m[0],m[1]-.62,m[2]+.10*np.sin(k*2.3))];b.poly(V,[(0,1,2)],'fabric',c,orient=False);b.poly(V,[(2,1,0)],'fabric',c,orient=False)
        for x,z,w,d,c in((-13.1,71.8,1.9,2.9,'8a2c34'),(13.2,84,1.9,2.9,'34586a')): # rugs laid out for sale
            b.box((x,.03,z),(w,.03,d),'fabric',c);[b.box((x,.036+.008*k_,z),(w*q,.034,d-(1-q)*w),'fabric',cc) for k_,(q,cc) in enumerate(((.84,'c8a868'),(.77,c),(.40,'c8a868'),(.31,'3a3040')))]
        b.solid=True
    b.farv=coarse(b,0.8);b.save('castle_market',2.0,14,split=5.)
def bridge():
    b=B(7);L_=100
    with b.collide():
        n=20;pr=lambda x:8.0+1.8*(1-(x/(L_/2))**2)
        for i in range(n):
            x0,x1=-L_/2+i*L_/n,-L_/2+(i+1)*L_/n;b.poly([(x0,pr(x0)-1.0,-4),(x1,pr(x1)-1.0,-4),(x1,pr(x1)-1.,4),(x0,pr(x0)-1.,4),(x0,pr(x0),-4),(x1,pr(x1),-4),(x1,pr(x1),4),(x0,pr(x0),4)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(3,2,6,7),(0,3,7,4),(1,2,6,5)],FL)
            for s in(-1,1): b.poly([(x0,pr(x0)-.2,s*3.7),(x1,pr(x1)-.2,s*3.7),(x1,pr(x1)-.2,s*4.3),(x0,pr(x0)-.2,s*4.3),(x0,pr(x0)+.95,s*3.7),(x1,pr(x1)+.95,s*3.7),(x1,pr(x1)+.95,s*4.3),(x0,pr(x0)+.95,s*4.3)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(3,2,6,7),(0,3,7,4),(1,2,6,5)],ST)
        for x in(-34,-12,12,34): b.box((x,-1,0),(4.4,18,8.4),ST,'e8e4dc',.2);[b.loft([((x,-9,s*4.2),2.2,2.0),((x,3.5,s*4.4),2.0,1.8),((x,6.2,s*4.2),.3,.3)],ST,'e0dcd4',4,smooth=False,phase=.785) for s in(-1,1)];[torch(b,(x,pr(x)+2.4,s*4.0),0 if s<0 else 180) or b.box((x,pr(x)+1.3,s*4),(.8,2.3,.8),ST,'ffffff',.06) for s in(-1,1)]
        for x0,x1 in((-32,-14),(-10,10),(14,32),(-50,-36),(36,50)):
            c=(x0+x1)/2;r=(x1-x0)/2
            for k in range(10):
                t0,t1=k/10*np.pi,(k+1)/10*np.pi;xa,xb=c-np.cos(t0)*r,c-np.cos(t1)*r;ya,yb=[min(1.+np.sin(t)*6.4,pr(c)-1.4) for t in(t0,t1)];b.poly([(xa,ya,-3.8),(xb,yb,-3.8),(xb,pr(xb)-.9,-3.8),(xa,pr(xa)-.9,-3.8),(xa,ya,3.8),(xb,yb,3.8),(xb,pr(xb)-.9,3.8),(xa,pr(xa)-.9,3.8)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(2,3,7,6),(0,3,7,4),(1,2,6,5)],ST,'e8e4dc')
    b.save('bridge',4,14,split=6.)
def ruins():
    b=B(8)
    with b.collide():
        for i in range(9):
            a=i*.698;h=[6.2,6.2,3.1,6.2,1.4,6.2,6.2,2.2,4.4][i];c=(np.cos(a)*8,0,np.sin(a)*8);b.box((c[0],.1,c[2]),(1.9,1.2,1.9),ST,'e8e4d8',.1);b.lathe([(.72,.7),(.62,1.1),(.58,h),(.5,h+.12)],ST,'f0ece0',10,c)
            if h>6: b.box((c[0],h+.35,c[2]),(1.7,.6,1.7),ST,'e8e4d8',.08)
            if i in(0,5): m=a+.349;b.poly([(np.cos(q)*r,h+.65+dy,np.sin(q)*r) for q in(a-.05,a+.75) for r in(7.3,8.7) for dy in(0,1.0)],[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],ST,'e0dcd0')
        b.lathe([(10,-.6),(10,.1),(9.2,.12),(9.2,.38),(4.4,.40),(4.4,.62),(.01,.64)],FL,'e4e0d4',18,smooth=False)
        for i in range(8):
            with b.at((5+i*1.3*(-1)**i,.4,9+i*.6),(b.r.random()*90,b.r.random()*360,20)): b.cyl((0,0,0),(0,1.2,0),.58,.58,ST,'e0dcd0',10)
    with b.at((0,.6,0)): b.lathe([(.9,0),(.7,.3),(.35,.6),(.3,1.1),(.9,1.5),(.95,1.7)],'ring','ffffff',10);b.rock((0,2.9,0),(.45,.8,.45),'paint','70e8ff',1,0,3,5,emit=2.2);[b.loft([((np.cos(a)*1.3,2.9+np.sin(a)*.4,np.sin(a)*1.3),.05,.05) for a in np.linspace(0,5,14)],'gold','ffffff',5)]
    b.mark('cool',(0,2.9,0));b.save('ruin_ring',2.5,14,split=4.)
    b=B(9)
    with b.collide(): wall(b,(-6,0),(3,0),-1,5.2,1.1,ops=[(4.4,2.6,1,4,'a')]);b.box((4,.8,0),(2,3,1.1),ST);b.box((5.4,.1,.2),(1.4,1.6,1.0),ST);wall(b,(-6,0),(-6,5),-1,3.4,1.1);b.box((-6,.6,6),(1.1,2,1.6),ST);[b.box((b.r.random()*9-4,.1,2+b.r.random()*3),(.8,.6,.7),ST,'e8e4dc',.08) for _ in range(6)]
    b.save('ruin_wall',2.5,14,split=3.)
def camp():
    b=B(10)
    for i in range(9): a=i*.698;b.rock((np.cos(a)*.75,.08,np.sin(a)*.75),(.2,.16,.2),'cliff','e0dcd8',1)
    for i in range(5): a=i*1.26;b.cyl((np.cos(a)*.5,.05,np.sin(a)*.5),(np.cos(a)*-.05,.55,np.sin(a)*-.05),.07,.06,'bark','8a7060',6)
    [b.rock((.2*np.cos(q),.12,.2*np.sin(q)),(.14,.08,.14),'paint','ff6a20',1,.3,3,3,emit=1.6) for q in range(6)];b.flame((0,.08,0),1.0,1.5);b.mark('fire',(0,.8,0))
    with b.at((3.6,0,-1.6),(0,-50,0)):
        # canvas: it hangs from a ridge pole that gives a little, is pulled out to its pegs, and sags between them
        lerp=lambda q,r,k:q+(r-q)*k;ridge=lambda z:2.12-.13*(1-(z/1.95)**2)
        def side(s):
            def at(u,v): z=(u*2-1)*(1.95+.10*v);peg=abs(np.cos(u*np.pi*3));foot=1.56+.16*peg;x=s*(.02+foot*v)*(1-.10*np.sin(v*np.pi)*(1+.35*np.sin(u*np.pi*6)**2));y=lerp(ridge(z),.05+.13*(1-peg),v)-.15*np.sin(np.pi*v)*(1-.45*peg);return np.array([x,max(y,.03),z])
            return at
        def end(z,out): # the back wall: laced shut, hanging in folds
            def at(u,v): x=(u*2-1)*(.03+1.5*v)*(1-.09*np.sin(v*np.pi));return np.array([x,lerp(ridge(z)-.02,.04,v)-.10*np.sin(np.pi*v)*abs(u*2-1),z+out*(.05*np.sin(u*np.pi*7)*v+.03)])
            return at
        def flap(s): # the front: each half tied back to its pole
            def at(u,v): w=(.03+1.5*v)*(1-.09*np.sin(v*np.pi));k=.30+.62*abs(v-.52)**.8;x=s*(w-(w*k)*u);return np.array([x,lerp(ridge(1.9)-.03,.05,v)-.09*np.sin(np.pi*v)*(1-u),1.90+.11*np.sin(u*np.pi*3.2)*min(1,v*2.5)+.10*u*v])
            return at
        def canvas(f,nu,nv,tint,dark,hem=0):
            G=np.array([[f(i/nu,j/nv) for j in range(nv+1)] for i in range(nu+1)]);du=np.gradient(G,axis=0);dv=np.gradient(G,axis=1);N=np.cross(du,dv);N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-6)
            for sg,tc in((1,tint),(-1,dark)):
                for band in(False,True):
                    T=[];M=[]
                    for i in range(nu):
                        for j in range(nv):
                            if (hem and (j==nv-1 or i in(0,nu-1)))!=band: continue
                            for q in(((i,j),(i+1,j),(i+1,j+1)),((i,j),(i+1,j+1),(i,j+1))): q=q if sg>0 else q[::-1];T.append([G[c]+N[c]*sg*.006 for c in q]);M.append([N[c]*sg for c in q])
                    if T: b.tri(np.array(T),np.array(M),None,'fabric',('a8743c' if sg>0 else '7a5228') if band else tc)
        [canvas(side(s),24,9,'dcc090','8a6c48',1) if s>0 else canvas(lambda u,v,g=side(s):g(1-u,v),24,9,'d4b684','8a6c48',1) for s in(-1,1)]
        canvas(end(-1.9,-1),18,7,'8a6c48','ccac78');canvas(lambda u,v:flap(1)(1-u,v),8,9,'d8ba88','8a6c48');canvas(flap(-1),8,9,'d8ba88','8a6c48')
        b.cyl((0,2.05,-2.2),(0,2.05,2.3),.035,.03,WD,'7a5238',7)
        for s in(-1,1):
            for k,z in enumerate((-1.95,-.65,.65,1.95)):
                b.cyl((s*1.66,.10,z),(s*2.25,.02,z*1.12),.012,.012,'fabric','e8dcc0',4);b.cyl((s*2.20,-.06,z*1.11),(s*2.32,.16,z*1.13),.022,.03,WD,'6a4630',5)
            b.cyl((0,2.08,s*2.15),(0,.02,s*3.1),.013,.013,'fabric','e8dcc0',4);b.cyl((0,-.06,s*3.05),(0,.17,s*3.17),.024,.032,WD,'6a4630',5)
        b.box((0,.12,.2),(.9,.2,2.4),'fabric','8a3a34',.08);b.box((0,.27,-.8),(.6,.16,.4),'fabric','f0e8d8',.07);[b.cyl((s*.08,1.95,z),(-s*.1,2.4,z),.03,.03,WD,'8a5c3c',4) for s in(-1,1) for z in(-1.8,1.8)];b.colbox((0,1,0),(1.6,2,3.4))
    b.box((-2.4,.32,1.2),(1.1,.64,.7),WD,'a87850',.04);b.lathe([(.05,.64),(.12,.7),(.1,.8),(.09,.82)],'brushed','c0c4c8',8,(-2.4,0,1.2));[b.cyl((np.cos(a)*1.1,0,np.sin(a)*1.1),(0,2.0,0),.035,.03,WD,'8a6a4c',5) for a in(.3,2.4,4.5)];b.cyl((0,2,0),(0,1.35,0),.01,.01,'brushed','404040',3);b.lathe([(.05,1.0),(.2,1.05),(.23,1.25),(.19,1.38)],'brushed','4a464c',10);[b.cyl((x,.28,2.3),(x+1.6,.28,2.5),.24,.22,'bark','ffffff',8) for x in(-1.4,)]
    b.save('camp',1.2,16)
def spire(b,c,w,h0,h1,h2,sb,ban=None,face=1):
    """gothic spire: buttressed square base to h0, open octagonal belfry to h1, slate needle to h2"""
    x,z=c;b.box((x,h0/2-1,z),(w,h0+2,w),ST,'ece4d8',.10)
    for sx in(-1,1):
        for sz in(-1,1):
            q=(x+sx*w*.5,z+sz*w*.5)
            for k,(y0,y1,s) in enumerate(((0,h0*.45,1.7),(h0*.45,h0*.8,1.3),(h0*.8,h0+1.5,.95))): b.box((q[0],(y0+y1)/2,q[1]),(s,y1-y0,s),ST,'f4ecdf',.08);b.box((q[0],y1+.1,q[1]),(s+.3,.25,s+.3),ST,'ffffff',.05)
            b.loft([((q[0],h0+1.6,q[1]),.72,.72),((q[0],h0+2.1,q[1]),.5,.5),((q[0],h0+6.5,q[1]),.03,.03)],'slate','b8c8ec',4,smooth=False,phase=np.pi/4)
    for y in(h0*.3,h0*.62,h0): b.box((x,y,z),(w+.7,.5,w+.7),ST,'fff8ea',.08)
    r=w*.44;n=8
    for sy in(h0*.42,h0*.74): # blind lancets
        for a in range(4):
            with b.at((x,0,z),(0,a*90,0)):
                for k in(-1,1): b.box((k*w*.19,sy,w/2+.01),(w*.16,h0*.20,.12),'glassdark','ffd890',0,emit=.35);b.loft([((k*w*.19,sy+h0*.10,w/2+.02),w*.08,.06),((k*w*.19,sy+h0*.10+w*.16,w/2+.02),.01,.01)],'glassdark','ffd890',4,emit=.35)
    for i in range(n):
        a=(i+.5)/n*2*np.pi;p=(x+np.cos(a)*r,z+np.sin(a)*r);b.box((p[0],(h0+h1)/2,p[1]),(.75,h1-h0,.75),ST,'f4ecdf',.08)
        b.loft([((p[0],h1+.9,p[1]),.42,.42),((p[0],h1+4.,p[1]),.02,.02)],'slate','b8c8ec',4,smooth=False)
        a2=(i+1)/n*2*np.pi;m=(x+np.cos(a2)*r*.94,z+np.sin(a2)*r*.94);b.box((m[0],h0+1.0,m[1]),(1.0,2.0,1.0),ST,'ffffff',.05)
    b.lathe([(r+.5,0),(r+.8,.5),(r+.8,1.0),(r+.2,1.1)],ST,'fff8ea',8,(x,h1-.2,z),smooth=False)
    b.lathe([(r*.5,h0),(r*.5,h1)],'glassdark','ffc070',8,(x,0,z),emit=1.3)
    b.loft([((x,h1+.8,z),r*1.06,r*1.06),((x,h1+1.8,z),r*.86,r*.86),((x,h1+(h2-h1)*.45,z),r*.42,r*.42),((x,h2,z),.05,.05)],'slate','a8bcec',8,smooth=False)
    for k in range(1,6): y=h1+1.8+(h2-h1-3)*k/6.5;rr=r*.86*(1-k/6.6);[b.rock((x+np.cos(a)*rr,y,z+np.sin(a)*rr),(.16,.28,.16),'gold','ffffff',1,0,3,0) for a in(.39,1.96,3.53,5.1)]
    b.lathe([(.10,0),(.34,.5),(.08,1.),(.03,3.2)],'gold','ffffff',7,(x,h2-.3,z))
    if ban: banner(b,(x,h0*.92,z+face*(w/2+.12)),0 if face>0 else 180,w*.52,h0*.5,ban,'e8c070')
def flyer(b,p0,p1,y0,y1,t=.8):
    """flying buttress arch from pier p0 (low) to wall p1 (high)"""
    n=8;pr=None
    for i in range(n+1):
        u=i/n;q=np.array([p0[0]+(p1[0]-p0[0])*u,y0+(y1-y0)*np.sin(u*np.pi/2),p0[1]+(p1[1]-p0[1])*u])
        if pr is not None: b.loft([(tuple(pr),t*.6,t*.6),(tuple(q),t*.6,t*.6)],ST,'f4ecdf',4,smooth=False,phase=np.pi/4)
        pr=q
def castle_spires():
    b=B(31)
    with b.collide():
        for s in(-1,1):
            spire(b,(s*17.6,2.4),5.6,36,52,92,1,'8c2430');spire(b,(s*17.2,-49.5),5.0,42,56,96,1,'2c4a7a',-1)
            spire(b,(s*42.5,-3.5),3.6,23,32,54,1,'8c2430');spire(b,(s*42.5,-43.5),3.6,25,35,58,1)
            for z in(-13,-23,-33): # piers over the wings carry the hall roof
                b.box((s*22,18.55,z),(1.5,7,1.5),ST,'ece4d8',.08);b.loft([((s*22,22,z),1.05,1.05),((s*22,22.8,z),.7,.7),((s*22,28,z),.03,.03)],'slate','a8bcec',4,smooth=False,phase=np.pi/4);b.solid=False;flyer(b,(s*21.6,z),(s*13.7,z),17.5,21.2);b.solid=True
        # ridge fleche
        b.box((0,35,-23),(3.2,4,3.2),ST,'f4ecdf',.08);[b.box((sx*1.2,39,-23+sz*1.2),(.4,5,.4),ST,'fff8ea',.04) for sx in(-1,1) for sz in(-1,1)];b.box((0,41.6,-23),(3.4,.5,3.4),ST,'ffffff',.05);b.loft([((0,41.8,-23),2.2,2.2),((0,42.8,-23),1.6,1.6),((0,62,-23),.04,.04)],'slate','a8bcec',8,smooth=False);b.lathe([(.1,0),(.3,.4),(.06,.9),(.02,2.6)],'gold','ffffff',7,(0,61.7,-23));b.lathe([(.5,0),(.8,.5),(.9,1.4),(.2,1.9)],'gold','ffffff',10,(0,38.2,-23))
        # an open crown of ribs carries the needle over the observatory
        for k in range(8):
            a=k*np.pi/4+.2;P=[(10.2,66),(10.3,72),(9.2,78),(6.4,84),(3.0,89),(1.6,92)];b.loft([((np.cos(a)*r_,y,-58+np.sin(a)*r_),.62-.03*i,.62-.03*i) for i,(r_,y) in enumerate(P)],ST,'fff4e4',5,smooth=False)
            b.loft([((np.cos(a)*10.6,72,-58+np.sin(a)*10.6),.8,.8),((np.cos(a)*10.8,73,-58+np.sin(a)*10.8),.5,.5),((np.cos(a)*11,81,-58+np.sin(a)*11),.03,.03)],'slate','a8bcec',4,smooth=False)
            a2=a+np.pi/4;b.cyl((np.cos(a)*10.3,72,-58+np.sin(a)*10.3),(np.cos(a2)*10.3,72,-58+np.sin(a2)*10.3),.35,.35,ST,'fff4e4',5)
        b.lathe([(2.0,91),(2.6,92),(2.5,93.5),(1.8,94)],ST,'fff4e4',8,(0,0,-58),smooth=False);b.loft([((0,94,-58),2.3,2.3),((0,96,-58),1.7,1.7),((0,112,-58),.8,.8),((0,132,-58),.05,.05)],'slate','a8bcec',8,smooth=False);b.lathe([(.12,0),(.5,.8),(.1,1.6),(.04,5)],'gold','ffffff',8,(0,131.5,-58));b.rock((0,92.6,-58),(1.1,1.1,1.1),'paint','ffd890',1,0,4,0,emit=2.)
        # bartizans crown the great tower
        for k in range(5):
            a=.35+k*2*np.pi/5;q=(np.cos(a)*11.6,-58+np.sin(a)*11.6);b.lathe([(.2,46),(1.0,48.5),(2.1,51),(2.1,58),(2.5,58.6),(2.5,59.6)],ST,'ece4d8',9,(q[0],0,q[1]),smooth=False);cone(b,q,59.4,2.4,13+2*(k%2),9,'a8bcec');b.box((q[0]+np.cos(a)*2.05,54.5,q[1]+np.sin(a)*2.05),(.5,2.2,.5),'glassdark','ffc070',emit=1.4)
    b.farv=coarse(b,0.8);b.save('castle_spires',4,14,split=5.)
def castle_garden():
    """formal garden filling the ward between gate and hall"""
    b=B(32);r=b.r
    with b.collide():
        for s in(-1,1):
            # long pools on either side of the processional way
            b.box((s*17,.25,36),(7.4,.5,.5),ST,'f0e8dc',.05);b.box((s*17,.25,14),(7.4,.5,.5),ST,'f0e8dc',.05);[b.box((s*17+k*3.6,.25,25),(.5,.5,22),ST,'f0e8dc',.05) for k in(-1,1)];b.box((s*17,.16,25),(6.8,.08,21.6),'glassdark','5a9ab0')
            for bx,bz,w,d in((29,24,11,18),(29,42,11,12),(44,31,12,18)): # clipped beds
                x=s*bx;b.box((x,.2,bz),(w,.4,d),ST,'d8d0c4',.05);b.box((x,.42,bz),(w-.6,.08,d-.6),'grass','c8e0a0')
                # box hedge: a dark core with leaf standing off it; yews at the corners; briar roses let go to seed inside
                from nature import clump
                for ex in(-1,1): b.box((x+ex*(w/2-.7),.78,bz),(.56,.78,d-1),'junglebark','2c3a1c',.12);b.box((x,.78,bz+ex*(d/2-.7)),(w-3.4,.78,.56),'junglebark','2c3a1c',.12)
                L_=[(x+ex*(w/2-.7),bz+t) for ex in(-1,1) for t in np.arange(-d/2+1.6,d/2-1.5,.62)]+[(x+t,bz+ex*(d/2-.7)) for ex in(-1,1) for t in np.arange(-w/2+1.9,w/2-1.8,.62)]
                for q in L_: b.card((q[0],1.12,q[1]),(.2*r.normal(),1,.2*r.normal()),(1,0,r.normal()*.8),.95,.62,'bloom',hexc('55642f')*(.75+.5*r.random()),(0,1,0),.85,.12,0,1);b.card((q[0]+.1*r.normal(),.78,q[1]),(0,1,0),(0,0,1) if abs(abs(q[0]-x)-(w/2-.7))<.01 else (1,0,0),.85,.85,'bloom',hexc('475628')*(.75+.5*r.random()),(np.sign(q[0]-x)*.8,.5,np.sign(q[1]-bz)*.8),.6,.10,0,2)
                for cx in(-1,1):
                    for cz in(-1,1):
                        q=np.array((x+cx*(w/2-.7),0,bz+cz*(d/2-.7)));H=4.6+1.6*r.random();b.cyl(q,q+[0,H*.8,0],.20,.06,'bark','8a7a68',6)
                        for lv in range(11): u=lv/10;clump(b,q+[0,.7+(H-.7)*u,0],.66*(1-.80*u**1.5)+.10,9,'bloom','45532a',.80-.3*u,q+[0,.9+(H-.9)*u-.2,0],1.1,.10)
                for k in range(int(w*d/6)):
                    q=(x+(r.random()-.5)*(w-3),bz+(r.random()-.5)*(d-3));rs=.42+.3*r.random();cl=['7a1c24','8c2a2a','d8ccc0','6a1822'][k%4];clump(b,(q[0],.55+rs*.6,q[1]),rs,7,'bloom','5a6430',.66,np.array((q[0],.4,q[1])),.9)
                    for j in range(4): a_=r.random()*6.3;b.card((q[0]+np.cos(a_)*rs*.9,.75+rs*(.6+.8*r.random()),q[1]+np.sin(a_)*rs*.9),(np.cos(a_)*.6,1,np.sin(a_)*.6),(-np.sin(a_),0,np.cos(a_)),.34,.34,'flower',cl,(0,1,0),1.,.2,0,1)
    b.farv=coarse(b,0.8);b.save('castle_garden',2.,14,split=4.)
def castle_terrace():
    """bastion lifting the keep over the ward: battered walls, processional stair, statues. y=0 is the terrace floor."""
    b=B(33);D=12.4;X=52;Z0,Z1=11.,-76.
    with b.collide():
        b.box((0,-D/2-.05,(Z0+Z1)/2),(X*2,D,Z0-Z1),ST,'e4dccf');b.box((0,-.04,(Z0+Z1)/2),(X*2-.2,.12,Z0-Z1-.2),FL,'f0eae0')
        def side(p0,p1):
            p0,p1=np.array(p0,float),np.array(p1,float);L=np.hypot(*(p1-p0));d=(p1-p0)/L;nn=np.array([-d[1],d[0]]);k=int(L//8.5);yaw=np.degrees(np.arctan2(-d[1],d[0]))
            for i in range(k+1):
                q=p0+d*L*i/k;b.box((q[0]+nn[0]*.8,-D/2-.3,q[1]+nn[1]*.8),(2.0,D-.6,2.0),ST,'f4ecdf',.10,taper=.62);b.box((q[0],.75,q[1]),(1.3,1.6,1.3),ST,'fff8ea',.08);b.rock((q[0],1.95,q[1]),(.48,.48,.48),ST,'fff8ea',2,0,4,0)
                if i<k:
                    with b.at((*(lambda m:(m[0],0,m[1]))(q+d*L/k/2),),(0,yaw,0)):
                        w=L/k-1.2;b.box((0,.12,0),(w,.24,.7),ST,'ffffff');b.box((0,1.12,0),(w,.22,.62),ST,'fff8ea',.04);n=int(w/.8);[b.lathe([(.16,.2),(.09,.35),(.17,.62),(.08,.9),(.15,1.05)],ST,'fff8ea',6,(-w/2+(j+.5)*w/n,0,0)) for j in range(n)];b.box((0,-1.1,.12),(w+1.2,.5,.8),ST,'fff8ea',.06)
                        b.box((0,-6.6,.02),(w*.62,7.2,.5),ST,'b8b0a4',.05);b.loft([((0,-3.0,.05),w*.31,.24),((0,-1.8,.05),.05,.24)],ST,'b8b0a4',4,smooth=False)
        side((-X,Z0),(-9.6,Z0));side((9.6,Z0),(X,Z0));side((X,Z0),(X,Z1));side((X,Z1),(-X,Z1));side((-X,Z1),(-X,Z0))
        for i in range(150):
            f=b.r.integers(4);u=b.r.random()**.7*(1 if b.r.random()<.5 else -1);px,pz,nn=[(u*X,Z0+.55,(0,0,1)),(X+.55,Z0+(Z1-Z0)*b.r.random(),(1,0,0)),(-X-.55,Z0+(Z1-Z0)*b.r.random(),(-1,0,0)),(u*X,Z0+.55,(0,0,1))][f]
            if abs(px)<11: continue
            l_=2.5+5.5*b.r.random();s_=b.r.random();b.card((px,-.9-s_*3-l_*.5,pz),(0,-1,0),(nn[2],0,nn[0]),1.7,l_,'vine',hexc('4e5a2e')*(.7+.5*b.r.random()),(nn[0],.3,nn[2]),.85,.18,0,3)
        n=48;run=26.;h=D-.4
        for i in range(n): y=-h*i/n;b.box((0,(y-D)/2-.13,Z0+run*(i+.5)/n),(15.4,max(y+D-.25,.1),run/n+.02),FL,'f4eee4')
        for s in(-1,1):
            for i in range(4): z=Z0+run*(i+.5)/4;y=-h*(i+.0)/4;b.box((s*8.7,(y-D)/2+.55,z),(2.2,y+D+1.1,run/4),ST,'ece4d8',.06);b.box((s*8.7,y+1.2,z),(2.5,.3,run/4+.2),ST,'fff8ea',.05)
            for i in range(4):
                x,z,y0=s*8.7,Z0+run*(i+.5)/4,-h*i/4+1.3
                __import__('ruins').mourner(b,(x,y0-.45,z),-s*90,.82,i%2==0)
            b.lathe([(.7,0),(.5,.3),(.45,1.6),(.95,2.2),(1.0,2.6)],ST,'fff8ea',9,(s*8.7,-D+.1,Z0+run+1.2));b.rock((s*8.7,-D+2.68,Z0+run+1.2),(.78,.16,.78),'paint','ff6a20',1,.3,3,3,emit=1.4);b.flame((s*8.7,-D+2.6,Z0+run+1.2),1.4,2.7);b.mark('fire',(s*8.7,-D+3.8,Z0+run+1.2))
        b.colbox((0,-h/2-.1,Z0+run/2),(1,1,1)) if 0 else None
    b.farv=coarse(b,0.8);b.save('castle_terrace',4.,14,split=5.)
def cottage(b,p,yaw,w,d,seed,st=2):
    """half-timbered town house: stone foot, jettied plaster storeys, steep roof. Front faces local +z."""
    r=np.random.default_rng(seed);TM='523a2a';PL=['cfc4ac','c4b498','beaa9c','b8bab0','c8b48c'][seed%5];RF=['rooftile','slate','rooftile','thatch'][seed%4];RC={'rooftile':['a88878','b09a88','94807a'][seed%3],'slate':'98a0a8','thatch':'b8aa84'}[RF]
    def win(x,y,z,ww=.95,hh=1.15,box=True):
        b.box((x,y,z),(ww,hh,.05),'paint','ffc87c',emit=.80);[b.box((x+q*(ww/2+.04),y,z+.04),(.10,hh+.18,.12),WD,TM) for q in(-1,1)];[b.box((x,y+q*(hh/2+.04),z+.04),(ww+.2,.10,.14),WD,TM) for q in(-1,1)];b.box((x,y,z+.04),(.05,hh,.05),WD,TM);b.box((x,y+.1,z+.04),(ww,.05,.05),WD,TM)
        for q in(-1,1): b.box((x+q*(ww/2+.36),y,z+.04),(.50,hh+.1,.06),WD,['4a6a5a','7a3a34','3c567a','8a6a34'][seed%4],.01)
        if box and r.random()<.6:
            b.box((x,y-hh/2-.18,z+.2),(ww+.1,.2,.28),WD,'8a5c3c',.02);[b.rock((x+(j-3)*.15,y-hh/2+.0+.05*(j%2),z+.2),(.10,.10,.10),'paint' if j%2 else 'junglebark',['e8506a','f4c040','f0f0f8','68a044'][(j+seed)%4],1,.1,3,0) for j in range(7)]
    with b.at(p,(0,yaw,0)):
        b.colbox((0,3,0),(w+.2,6,d+.2));g=2.9;b.box((0,g/2,0),(w,g,d),ST,'e8dccc',.05);dx=(-1 if seed%2 else 1)*w*.24
        b.box((dx,1.1,d/2+.02),(1.15,2.2,.12),WD,['8a5a34','4a6a5a','7a3a34'][seed%3],.02);[b.box((dx+q*.66,1.15,d/2+.06),(.16,2.4,.22),ST,'d0c4b4',.03) for q in(-1,1)];b.box((dx,2.42,d/2+.08),(1.6,.22,.3),ST,'d0c4b4',.03);b.rock((dx+.4,1.1,d/2+.12),(.05,.05,.05),'gold','ffffff',1,0,2,0);b.box((dx,.08,d/2+.55),(1.7,.16,.9),ST,'d8ccbc',.03);win(-dx,1.55,d/2+.02)
        b.box((0,.22,0),(w+.34,.46,d+.34),ST,'a89c8a',.06)
        for sx in(-1,1):
            for sz in(-1,1): [b.box((sx*(w/2-.12+.10*(k%2)),.62+k*.46,sz*(d/2-.12+.10*((k+1)%2))),(.62,.42,.62),ST,hexc('b8ac98')*(.88+.2*r.random()),.05) for k in range(5)]
            with b.at((0,0,0),(0,sx*90,0)): b.box((d*.16*sx,1.75,w/2+.02),(.55,.62,.08),'paint','ffb868',emit=.8);b.box((d*.16*sx,1.75,w/2+.06),(.06,.62,.06),'brushed','3a363a');[b.box((d*.16*sx,1.75+q*.40,w/2+.05),(.85,.16,.16),ST,'b0a490',.03) for q in(-1,1)]
        with b.at((0,0,0),(0,180,0)):
            b.box((dx,1.0,d/2+.03),(.95,2.0,.10),WD,'5a4232',.02);b.box((dx,2.12,d/2+.08),(1.4,.2,.26),ST,'a89c8a',.03)
            if seed%2: # a woodstore against the back wall
                lx=-dx*.9;[b.box((lx+q*1.35,1.0,d/2+1.05),(.12,2.0,.12),WD,TM) for q in(-1,1)]
                with b.at((lx,2.2,d/2+.62),(17,0,0)): b.box((0,0,0),(3.1,.10,1.6),RF,RC)
                for q in range(6):
                    for e in range(4): b.cyl((lx-1.1+q*.42+.2*(e%2),.22+e*.36,d/2+.1),(lx-1.1+q*.42+.2*(e%2),.22+e*.36,d/2+.95),.18,.17,'bark',hexc('a89078')*(.8+.4*r.random()),6)
            else: b.lathe([(.36,0),(.46,.5),(.36,1.05)],WD,'6a4e38',10,(-dx,0,d/2+.6));b.lathe([(.44,.9),(0,.91)],'glassdark','4a6068',10,(-dx,0,d/2+.6))
        if seed%3!=2: # creeper climbs one corner
            for k in range(26):
                q=r.random();yy=.1+4.6*q*(.5+.5*r.random());side=k%2;off=(1.9-1.2*q)*r.random();jt=.0 if yy<g else .35
                p_=np.array([w/2+.07+jt,yy,-d/2+off]) if side else np.array([w/2-off,yy,-d/2-.07-jt]);n_=(1,.2,0) if side else (0,.2,-1)
                b.card(p_,(0,1,.15*r.normal()),(0,0,1) if side else (1,0,0),.95,1.0,'broad',hexc(['55683a','5c6636','6e5a34'][seed%3])*(.7+.5*r.random()),n_,.85,.15,0,1)
        if seed%3!=1: b.box((dx,2.75,d/2+.75),(2.0,.08,1.5),RF,RC);[b.box((dx+q*.85,2.45,d/2+.5),(.09,.09,1.0),WD,TM) for q in(-1,1)]
        y=g
        for f in range(st):
            j=.35*(f+1);W=w+j*2;D=d+j*2;h=2.6;b.box((0,y+h/2,0),(W,h,D),'plaster',PL)
            for q in(.08,h-.08): b.box((0,y+q,0),(W+.12,.18,D+.12),WD,TM)
            for sz in(-1,1):
                n=max(3,int(W/1.5));X=[-W/2+.09+(W-.18)*i/n for i in range(n+1)]
                for i,x in enumerate(X): b.box((x,y+h/2,sz*(D/2+.02)),(.16,h,.10),WD,TM)
                for i in(0,n-1):
                    with b.at(((X[i]+X[i+1])/2,y+h/2,sz*(D/2+.025)),(0,0,(1 if i==0 else -1)*np.degrees(np.arctan2(X[1]-X[0],h-.3)))): b.box((0,0,0),(.13,np.hypot(X[1]-X[0],h-.3),.08),WD,TM)
                with b.at((0,0,0),(0,0 if sz>0 else 180,0)): [win((X[i]+X[i+1])/2,y+1.35,D/2+.03,min(.9,X[1]-X[0]-.35),1.15,sz>0) for i in range(1,n-1) if (i+f+(sz<0)*seed)%(2 if sz>0 else 3)==1 or n<4 and sz>0]
            for sx in(-1,1):
                n=max(3,int(D/1.6))
                for i in range(n+1): b.box((sx*(W/2+.02),y+h/2,-D/2+.09+(D-.18)*i/n),(.10,h,.16),WD,TM)
                b.box((sx*(W/2+.02),y+h*.42,0),(.09,.13,D-.2),WD,TM)
                with b.at((0,0,0),(0,sx*90,0)):
                    win(-D/2+.09+(D-.18)*(n//2+.5)/n,y+1.45,W/2+.04,.78,1.0,False)
                    for i in(0,n-1): # corner braces
                        x_=-D/2+.09+(D-.18)*(i+.5)/n;sp=(D-.18)/n
                        with b.at((x_,y+h/2,W/2+.03),(0,0,(1 if i==0 else -1)*np.degrees(np.arctan2(sp,h-.3)))): b.box((0,0,0),(.13,np.hypot(sp,h-.3),.08),WD,TM)
            [b.box((x,y-.12,sz*(D/2-.2)),(.14,.2,.6),WD,TM) for x in np.arange(-w/2+.2,w/2,.9) for sz in(-1,1)];y+=h
        W=w+.7*st;D=d+.7*st;rise=(D/2+.5)*(1.05+.25*r.random())
        for sx in(-1,1):
            x=sx*(W/2-.02);b.poly([(x-.05,y,-D/2),(x-.05,y,D/2),(x-.05,y+rise*D/(D+1),0),(x+.05,y,-D/2),(x+.05,y,D/2),(x+.05,y+rise*D/(D+1),0)],[(0,1,2),(3,4,5)],'plaster',PL);b.box((x+sx*.05,y+rise*.42,0),(.1,rise*.8,.16),WD,TM);b.box((x+sx*.05,y+rise*.36,0),(.1,.16,D*.62),WD,TM);b.box((x+sx*.06,y+rise*.18,0),(.06,.7,.6),'paint','ffc87c',emit=.8)
        an=np.degrees(np.arctan2(rise,D/2+.5));sl=np.hypot(rise,D/2+.5)
        for sz in(-1,1):
            with b.at((0,y+rise/2-.02,sz*(D/2+.5)/2),(sz*an,0,0)): b.box((0,.06,0),(W+1.0,.20,sl+.15),RF,RC);[b.box((q*(W/2+.5),.0,0),(.10,.34,sl+.2),WD,TM) for q in(-1,1)]
        b.box((0,y+rise+.08,0),(W+1.05,.22,.34),RF,RC,.05);cx=w*.28*(1 if seed%2 else -1);b.box((cx,y+rise*.8,-D*.16),(.85,rise*1.1,.85),ST,'d8c8b8',.05);b.box((cx,y+rise*1.36,-D*.16),(1.05,.16,1.05),ST,'c8b8a8',.03);[b.cyl((cx+q*.2,y+rise*1.36,-D*.16),(cx+q*.2,y+rise*1.36+.45,-D*.16),.13,.10,'rooftile','d88a68',7) for q in(-1,1)]
        if seed%4==0:
            b.box((-dx,g+.9,d/2+1.3),(.08,.08,1.7),'brushed','3a363a');b.box((-dx,g+.35,d/2+1.55),(.06,.85,.85),WD,'8a5c3c',.02);b.rock((-dx,g+.35,d/2+1.55),(.10,.22,.22),'gold','ffffff',1,0,3,0)
        b.box((dx+.95,2.0,d/2+.2),(.2,.3,.2),'paint','ffc060',.03,emit=2.2);b.box((dx+.95,2.2,d/2+.2),(.28,.06,.28),'brushed','3a363a')
        if seed%2==0: b.mark('warm',(dx+.95,2.0,d/2+.5))
def stonehouse(b,p,yaw,w,d,seed):
    """a merchant's tower house: rubble walls, brick quoins, a stair turret and a slate roof between stepped gables"""
    r=np.random.default_rng(seed);M=['rubble',BRK,'rubble'][seed%3];T=['e0d4c0','d8b8a4','c8c4bc'][seed%3];h=8.4+.8*(seed%2);TM='523a2a'
    with b.at(p,(0,yaw,0)):
        b.colbox((0,h/2,0),(w,h,d));b.box((0,h/2,0),(w,h,d),M,T);b.box((0,.3,0),(w+.3,.6,d+.3),ST,'a89c8a',.05);[b.box((sx*(w/2-.1),.45+.6*k,sz*(d/2-.1)),(.62+.2*(k%2),.56,.62+.2*((k+1)%2)),ST,'d8d0c0',.04) for sx in(-1,1) for sz in(-1,1) for k in range(int(h/.6))]
        dx=-w*.22;b.box((dx,1.2,d/2+.03),(1.2,2.4,.12),WD,['3c567a','6a2c28','4a5a3a'][seed%3],.02);b.loft([((dx+np.cos(a)*.78,1.7+np.sin(a)*.95,d/2+.08),.14,.12) for a in np.linspace(0,np.pi,8)],ST,'e0d8c8',4,smooth=False,phase=.785);[b.box((dx+q*.78,.85,d/2+.08),(.28,1.7,.24),ST,'e0d8c8',.03) for q in(-1,1)]
        for x,y,ww,hh in((w*.2,1.7,1.3,1.2),(-w*.22,4.4,.9,1.5),(w*.2,4.4,.9,1.5),(0,7.0,.9,1.2)):
            for sz in(-1,1):
                z=sz*(d/2+.02);b.box((x,y,z),(ww,hh,.05),'paint','ffc87c',emit=.80);b.box((x,y,z+sz*.03),(.08,hh,.06),ST,'e0d8c8');b.box((x,y+hh/2+.12,z),(ww+.5,.24,.24),ST,'e0d8c8',.03);b.box((x,y-hh/2-.08,z),(ww+.4,.16,.3),ST,'e0d8c8',.03)
        rise=d*.62
        for sx in(-1,1):
            for i in range(5): q=1-i/5;b.box((sx*(w/2-.2),h+rise*(i+.5)/5,0),(.45,rise/5+.02,(d+.5)*q),M,T);b.box((sx*(w/2-.2),h+rise*(i+1)/5+.04,0),(.62,.12,(d+.7)*q),ST,'d8d0c0',.02)
        an=np.degrees(np.arctan2(rise,d/2));sl=np.hypot(rise,d/2)
        for sz in(-1,1):
            with b.at((0,h+rise/2-.1,sz*d/4),(sz*an,0,0)): b.box((0,.05,0),(w-.7,.2,sl+.5),'slate','98a0a8')
        tx=w/2+.2;b.lathe([(1.35,0),(1.35,h+1.6),(1.6,h+1.8),(1.6,h+2.1)],M,T,9,(tx,0,-d/2+.5),smooth=False);b.loft([((tx,h+2.1,-d/2+.5),1.9,1.9),((tx,h+3.,-d/2+.5),1.2,1.2),((tx,h+6.4,-d/2+.5),.05,.05)],'slate','98a0a8',9,smooth=False);[b.box((tx+1.33,2.+2.3*k,-d/2+.5),(.1,.8,.3),'paint','ffb868',emit=.7) for k in range(3)]
        b.box((-w*.3,h+rise*.95,-d*.1),(.9,2.2,.9),BRK,'c89880',.04);b.box((dx+1.1,2.1,d/2+.25),(.24,.34,.24),'paint','ffc060',.03,emit=2.2);b.mark('warm',(dx+1.1,2.1,d/2+.6))
def barnhouse(b,p,yaw,w,d,seed):
    """stable below, hay above: boarded walls on a rubble foot, a hoist beam over the loft door"""
    r=np.random.default_rng(seed);TM='523a2a';h=5.;c=['8a5a40','7a6650','6a3a30'][seed%3]
    with b.at(p,(0,yaw,0)):
        b.colbox((0,h/2,0),(w,h,d));b.box((0,.6,0),(w+.2,1.2,d+.2),'rubble','d0c4b0');b.box((0,1.2+(h-1.2)/2,0),(w,h-1.2,d),WD,c);[b.box((sx*w/2,h/2+.6,sz*d/2),(.26,h-1.2,.26),WD,TM) for sx in(-1,1) for sz in(-1,1)]
        for q in(-1,1):
            with b.at((q*w*.17,1.5,d/2+.05),(0,0,0)): b.box((0,0,0),(w*.32,2.9,.12),WD,'a07048');b.box((0,1.1,.08),(w*.32,.18,.06),WD,TM);b.box((0,-1.1,.08),(w*.32,.18,.06),WD,TM);b.loft([((-w*.14,-1.1,.09),.09,.04),((w*.14,1.1,.09),.09,.04)],WD,TM,4,smooth=False,phase=.785)
        rise=d*.72;zf=d/2+.5;V=[(sx*(w/2+.5),y,z) for sx in(-1,1) for y,z in((h-.1,-zf),(h+rise*.62,-zf*.55),(h+rise,0),(h+rise*.62,zf*.55),(h-.1,zf))]
        for i in range(4): a,b_=i,i+1;b.poly([V[a],V[b_],V[b_+5],V[a+5]],[(0,1,2,3)],'thatch' if seed%2 else 'shingle','c8b890' if seed%2 else 'b0a08c',orient=False) if 0 else b.poly([V[a],V[b_],V[b_+5],V[a+5]]+[tuple(np.array(v)+[0,.26,0]) for v in(V[a],V[b_],V[b_+5],V[a+5])],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'thatch' if seed%2 else 'shingle','c8b890' if seed%2 else 'b0a08c')
        for sx in(-1,1): b.poly([(sx*w/2,y,z) for y,z in((h-.1,-d/2),(h+rise*.60,-d*.27),(h+rise*.95,0),(h+rise*.60,d*.27),(h-.1,d/2))],[tuple(range(5)),tuple(range(5))[::-1]],WD,c,orient=False);b.box((sx*(w/2+.04),h+rise*.42,0),(.1,1.8,1.4),WD,'a07048');b.box((sx*(w/2+.9),h+rise*.78,0),(2.4,.2,.2),WD,TM)
        b.cyl((w/2+1.9,h+rise*.76,0),(w/2+1.9,2.4,0),.025,.025,'thatch','ffffff',4);b.loft([((w/2+1.9,2.4,0),.3,.3),((w/2+1.9,1.8,0),.42,.42),((w/2+1.9,1.3,0),.3,.3)],'fabric','d8c49a',7)
        for i in range(7): b.cyl((-w/2-.7+.1*r.random(),.45+.8*(i//4),-d/2+.6+(i%4)*1.1+.5*(i//4)),(-w/2-.7-.9,.45+.8*(i//4),-d/2+.6+(i%4)*1.1+.5*(i//4)),.46,.46,'thatch','ffffff',9)
def cart(b,p,yaw,seed):
    with b.at(p,(0,yaw,0)):
        b.box((0,.95,0),(1.5,.10,2.6),WD,'a87850');[b.box((q*.75,1.2,0),(.07,.5,2.6),WD,'9a6a44') for q in(-1,1)];[b.box((q*.45,.85,2.1),(.08,.08,2.0),WD,'8a5c3c') for q in(-1,1)]
        for q in(-1,1):
            for i in range(12): a=i*np.pi/6;a2=a+np.pi/6;b.cyl((q*.92,.62+np.sin(a)*.58,np.cos(a)*.58),(q*.92,.62+np.sin(a2)*.58,np.cos(a2)*.58),.05,.05,WD,'7a5034',4);i%2 or b.cyl((q*.92,.62,0),(q*.92,.62+np.sin(a)*.56,np.cos(a)*.56),.03,.03,WD,'8a5c3c',4)
        r=np.random.default_rng(seed)
        for i in range(9): (b.cyl((-.5+.5*(i%3),1.2+.32*(i//5),-.9+.6*(i//3)),(-.1+.5*(i%3),1.2+.32*(i//5),-.9+.6*(i//3)),.22,.22,'thatch','ffffff',8) if seed%2 else b.rock((-.5+.5*(i%3),1.18+.1*(i%2),-.8+.7*(i//3)),(.26,.22,.26),'leather',hexc('c8a878')*(.8+.4*r.random()),1,.1,3,1))
        b.colbox((0,.8,0),(1.8,1.6,2.7))
def clutter(b,x,z,n,seed):
    r=np.random.default_rng(seed)
    for i in range(n):
        a=r.random()*6.28;q=1.5*r.random()**.5;p=(x+np.cos(a)*q,0,z+np.sin(a)*q);k=r.integers(3)
        if k==0:
            b.lathe([(.32,0),(.42,.45),(.32,.95)],WD,'9a6a44',10,p);[b.lathe([(.36,y),(.36,y+.06)],'brushed','4a464c',10,p) for y in(.12,.78)];b.colbox((p[0],.48,p[2]),(.8,.96,.8))
        elif k==1:
            s_=.6+.4*r.random()
            with b.at(p,(0,r.random()*90,0)): b.box((0,s_/2,0),(s_,s_,s_),WD,hexc('b88858')*(.8+.4*r.random()),.03);[b.box((q_*s_*.42,s_/2,s_/2+.01),(.08,s_,.03),WD,'8a5c3c') for q_ in(-1,1)];b.colbox((0,s_/2,0),(s_,s_,s_))
        else: b.loft([((p[0],0,p[2]),.26,.24),((p[0],.25,p[2]),.32,.28),((p[0],.52,p[2]),.20,.18),((p[0],.62,p[2]),.07,.07),((p[0],.72,p[2]),.12,.11)],'fabric','d8c49a',8)
def castle_village():
    """the lived-in ward: two lanes of houses, training yard, green with a well, churchyard"""
    b=B(33);r=b.r
    H=[(-88,60,90),(-88,71,90),(-88,82.5,90),(-88,24,90),(-88,-24,90),(-88,-36,90),(-75,91,180),(-63.5,91.5,180),(-52,91,180),(-40,91.5,180),(-69,69,-90),(40,91.5,180),(51.5,91,180),(63,91.5,180),(75,91,180),(88,82,-90),(88,71,-90),(88,-24,-90),(88,-36,-90),(88,-48,-90),(70,73,90)]
    for i,(x,z,yw) in enumerate(H): w_,d_=7.6+1.8*r.random(),6.2+1.0*r.random();stonehouse(b,(x,0,z),yw,w_-.6,d_,i) if i in(1,8,12,17,20) else barnhouse(b,(x,0,z),yw,w_,d_,i) if i in(3,14,18) else cottage(b,(x,0,z),yw,w_,d_,i,1+(i*7%5!=0))
    with b.collide():
        b.solid=False
        for i,(x,z,yw) in enumerate(H):
            c_,s__=np.cos(np.radians(yw)),np.sin(np.radians(yw))
            for k in range(16):
                t=r.random()*6.28;lx,lz=[(r.random()*9-4.5,-4.3-r.random()),(4.7+r.random()*.8,r.random()*6-4),(-4.7-r.random()*.8,r.random()*6-4)][k%3];b.card((x+lx*c_+lz*s__,.0,z-lx*s__+lz*c_),(np.cos(t)*.35,1,np.sin(t)*.35),(-np.sin(t),0,np.cos(t)),.55,.55+.5*r.random(),'fern',hexc('66743e')*(.75+.5*r.random()),(0,1,0),.9,.3,.5,2)
        b.solid=True
        # training yard
        x0,z0=-46,68;b.box((x0,.03,z0),(19,.10,15),'dirt','b8a88e')
        for sx in(-1,1): [b.box((x0+sx*9.6,.6,z0+q),(.18,1.2,.18),WD,'8a5c3c') for q in np.arange(-7.5,7.6,2.5)];[b.box((x0+sx*9.6,y,z0),(.09,.13,15),WD,'a07048') for y in(.55,1.0)]
        for q in np.arange(-9.6,9.7,2.4): b.box((x0+q,.6,z0-7.6),(.18,1.2,.18),WD,'8a5c3c')
        [b.box((x0,y,z0-7.6),(19.2,.13,.09),WD,'a07048') for y in(.55,1.0)]
        for i in range(4):
            x=x0-6+i*4;b.box((x,.9,z0-4),(.16,1.8,.16),WD,'7a5034');b.loft([((x,.95,z0-4),.20,.18),((x,1.3,z0-4),.30,.24),((x,1.62,z0-4),.22,.18)],'thatch','f0e0b0',9);b.rock((x,1.9,z0-4),(.17,.2,.17),'fabric','d8c49a',1,.1,3,1);b.box((x,1.45,z0-4),(1.5,.1,.1),WD,'8a5c3c');b.rock((x-.7,1.4,z0-3.85),(.34,.34,.06),'paint',['a83c2c','2c5a7a','3c6a3a','c8a040'][i],1,0,3,0)
        for i in range(3):
            z=z0-1+i*3.4;x=x0+8.2
            with b.at((x,1.25,z),(0,-90,-0)):
                for k,(R,c) in enumerate(((.75,'f4ead4'),(.58,'2c4a6a'),(.40,'a83c2c'),(.20,'e8c040'))): b.cyl((0,0,.08*0+.02*k),(0,0,.14+.02*k),R,R,'fabric' if k else 'thatch',c,14)
                [b.cyl((.15*np.cos(j*2.3+i),.2*np.sin(j*2.3+i),.2),(.15*np.cos(j*2.3+i)+.03,.2*np.sin(j*2.3+i)+.05,.85),.012,.012,WD,'d8c090',4) for j in range(4)];[b.box((q*.5,-.6,-.1),(.09,1.3,.09),WD,'7a5034') for q in(-1,1)]
        with b.at((x0-8.3,0,z0+3),(0,90,0)):
            b.box((0,.95,0),(3.4,.1,.12),WD,'7a5034');[b.box((q*1.6,.55,0),(.12,1.1,.5),WD,'7a5034') for q in(-1,1)]
            for j in range(9): x=-1.4+j*.35;b.box((x,.8,.10),(.06,1.2,.03),'brushed','c8ccd4',.01);b.box((x,1.42,.10),(.2,.05,.05),'gold','c8a058');b.cyl((x,1.44,.10),(x,1.62,.10),.022,.022,'leather','4a3020',5)
        # the green, with its well
        gx,gz=46,68;disc_=[(np.cos(a)*(9.5+.5*np.sin(a*3)),np.sin(a)*(8.2+.5*np.cos(a*2))) for a in np.linspace(0,2*np.pi,25)[:-1]];b.poly([(gx,.16,gz)]+[(gx+x,.12,gz+z) for x,z in disc_],[(0,1+(k+1)%24,1+k) for k in range(24)],'grass','d0e8a8');[b.rock((gx+x*1.02,.08,gz+z*1.02),(.55,.22,.4),ST,hexc('e0d8c8')*(.85+.3*r.random()),1,.2,3,2) for x,z in disc_]
        b.lathe([(1.25,0),(1.25,.95),(1.35,1.0),(1.35,1.12),(.95,1.12),(.95,.3)],ST,'e8dccc',12,(gx,.1,gz),smooth=False,cap=False);b.lathe([(.96,.42),(0,.43)],'glassdark','5a9ab0',12,(gx,.1,gz));[b.box((gx+q*1.15,1.9,gz),(.16,2.4,.16),WD,'7a5034') for q in(-1,1)];b.cyl((gx-1.2,2.5,gz),(gx+1.2,2.5,gz),.10,.10,WD,'8a5c3c',8);b.cyl((gx,2.5,gz),(gx,1.6,gz),.02,.02,'thatch','ffffff',4);b.lathe([(.14,0),(.19,.32)],WD,'9a6a44',9,(gx,1.3,gz))
        for q in(-1,1):
            with b.at((gx,3.35,gz+q*.62),(q*42,0,0)): b.box((0,0,0),(3.2,.10,1.75),'rooftile','e8c8b8')
        for a in(.6,2.6,4.4):
            with b.at((gx+np.cos(a)*5.4,.1,gz+np.sin(a)*4.8),(0,np.degrees(np.arctan2(-np.cos(a),-np.sin(a))),0)): b.box((0,.46,0),(1.9,.08,.45),WD,'a07048',.02);b.box((0,.85,-.22),(1.9,.4,.06),WD,'a07048',.02);[b.box((s_*.8,.22,0),(.1,.45,.4),ST,'d8ccbc') for s_ in(-1,1)]
        for k in range(60): a=r.random()*6.28;q=8*r.random()**.5;x,z=gx+np.cos(a)*q,gz+np.sin(a)*q*.85;c=['f0f0f8','f4c040','e8708a'][k%3];b.cyl((x,.12,z),(x,.38,z),.012,.01,'junglebark','78a848',3);b.rock((x,.40,z),(.06,.04,.06),'paint',c,1,0,2,0)
        # churchyard behind the chapel
        b.box((84,.05,38),(20,.12,34),'grass','a8c088')
        for s_ in(-1,1): b.box((84,.5,38+s_*17.2),(20.6,1.1,.5),ST,'d0c8bc',.06)
        b.box((94.2,.5,38),(.5,1.1,34.8),ST,'d0c8bc',.06)
        for i in range(24):
            x=77+(i%4)*4.6+r.normal()*.25;z=24.5+(i//4)*5.2+r.normal()*.25;k=r.integers(4)
            with b.at((x,.08,z),(r.normal()*4,-90+r.normal()*8,r.normal()*4)):
                c=hexc('d8dcd8')*(.75+.35*r.random())
                if k==0: b.box((0,.7,0),(.18,1.5,.16),'concrete',c,.03);b.box((0,1.0,0),(.8,.18,.16),'concrete',c,.03)
                elif k==1: b.loft([((0,0,0),.42,.09),((0,.8,0),.42,.09),((0,1.05,0),.30,.09),((0,1.15,0),.10,.08)],'concrete',c,8,sq=.5)
                elif k==2: b.box((0,.5,0),(.75,1.0,.18),'concrete',c,.05);b.box((0,1.04,0),(.9,.12,.26),'concrete',c,.03)
                else: b.box((0,.35,0),(1.0,.7,1.0),'concrete',c,.05);b.box((0,1.3,0),(.5,1.3,.5),'concrete',c,.04,taper=.5);b.rock((0,2.1,0),(.2,.2,.2),'concrete',c,1,0,3,0)
                b.box((0,.10,1.15),(.85,.16,1.7),'dirt','d8d0b8',.06);r.random()<.4 and [b.rock(((j-1)*.14,.28,.7),(.07,.07,.07),'paint',['e8506a','f0f0f8','8a5ad8'][j],1,0,2,0) for j in range(3)]
        cart(b,(-79,0,66),12,1);cart(b,(-34,0,82),70,2);cart(b,(58,0,84),-60,3);cart(b,(-60,0,28),0,1);cart(b,(33,0,58),100,4)
        for i,(x,z) in enumerate(((-83.6,65.5),(-83.4,77),(-69,85.6),(-58,86.2),(-46,86),(-20,96),(20,96),(46,86.3),(57.5,86),(69,86),(83.4,76.5),(-56,54),(-57,38),(-83,30),(66,66),(82,-30),(-82,-30),(-60,20),(27,70),(-27,79))): clutter(b,x,z,4+i%3,500+i)
        # washing lines over the west lane
        for z in(64.8,76.5):
            b.cyl((-83.4,5.3,z),(-73.2,5.3,z),.015,.015,'thatch','ffffff',3)
            for k in range(6): x=-82.2+k*1.5;b.box((x,4.75,z),(1.0,1.05,.02),'fabric',['f4ead4','8aa8c8','d8a0a0','f4ead4','a8c0a0','e8d08a'][k])
    b.farv=coarse(b,0.8);b.save('castle_village',2.5,14,split=5.)
def temple():
    """overgrown stepped temple: climb it, or walk in at the side to the sunken chamber"""
    b=B(40);r=b.r;W='c4ccac';T='a8b490';GL='50f0c0';HV=[24.,19.6,15.2,10.8,7.2];TH=4.2
    def slab(x0,x1,z0,z1,y0,y1): b.box(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),ST,W,.10)
    with b.collide():
        slab(-24,-7.5,-24,24,-3,4.2);slab(-7.5,7.5,7.5,24,-3,4.2);slab(-7.5,7.5,-24,-7.5,-3,4.2);slab(7.5,24,2.2,24,-3,4.2);slab(7.5,24,-24,-2.2,-3,4.2)
        h=HV[1];slab(-h,-7.5,-h,h,4.2,8.4);slab(-7.5,7.5,7.5,h,4.2,8.4);slab(-7.5,7.5,-h,-7.5,4.2,8.4);slab(7.5,h,-h,h,4.2,8.4)
        for i in(2,3,4): h=HV[i];slab(-h,h,-h,h,TH*i,TH*(i+1))
        for i,h in enumerate(HV): # cornices and plinths
            y=TH*(i+1)
            for s in(-1,1):
                if i or s<0: b.box((s*h,y-.35,0),(.9,.5,2*h+.9),'mossrock',T,.06)
                else: [b.box((h,y-.35,q*(h/2+1.4)),(.9,.5,h-2),'mossrock',T,.06) for q in(-1,1)]
                [b.box((q*(h/2+2.2),y-.35,s*h),(h-4.2,.5,.9),'mossrock',T,.06) for q in(-1,1)] if s>0 else b.box((0,y-.35,-h),(2*h+.9,.5,.9),'mossrock',T,.06)
        # processional stair with flanking walls
        n=60;rn=26.;H=21.;
        stairs(b,(0,0,33.),0,8.2,H,rn,n,ST,'d0d4bc')
        for k in range(0): y=H*(k+1)/n;z=7.0+rn*(1-(k+.5)/n);b.box((0,y/2-1.5,z),(8.2,y+3,rn/n+.02),ST,hexc('d0d4bc')*(.9+.12*(k%2)))
        for s in(-1,1):
            for k in range(10): y0=H*(k+1)/10;z=7.0+rn*(1-(k+.5)/10);b.box((s*4.75,(y0+.9)/2-1.5,z),(1.3,y0+3.9,rn/10+.02),ST,W,.05)
            # guardian heads
            with b.at((s*8.9,0,31.2),(0,s*-6,0)): # half-sunk faces keep the foot of the stair
                b.box((0,-.2,-.3),(5.4,1.6,4.6),'mossrock',T,.12)
                with b.at((0,.35,.55),(-5,0,s*2.)): visage(b,1.5,3+s)
                b.box((0,2.9,-1.0),(4.0,5.2,2.9),ST,W,.35,taper=.9);b.box((0,5.75,-.45),(4.5,.55,3.6),'mossrock',T,.10);b.box((0,6.35,-.6),(3.6,.75,2.9),ST,W,.12);b.box((0,7.0,-.7),(2.6,.65,2.1),'mossrock',T,.12);b.lathe([(.8,7.2),(.95,7.55),(.55,8.0),(.12,8.7)],ST,W,8,(0,0,-.7),smooth=False)
                for q in range(9): t=q*2.4;b.card((1.6*np.cos(t),5.95+.35*(q%2),-.5+1.2*np.sin(t)),(np.cos(t)*.7,1,np.sin(t)*.7),(-np.sin(t),0,np.cos(t)),.5,1.1,'fern',hexc('4e7e3c')*(.8+.4*r.random()),(0,1,0),.9,.3,.7,2)
                for q in range(5): b.card((-1.9+q*.9,6.0,1.35),(0,-1,.03),(1,0,0),.8,1.2+2.4*r.random(),'vine',hexc('48703a')*(.8+.4*r.random()),(0,.4,1),.9,.3,0,3) if q!=2 else None
        # summit shrine
        y=21.
        for x in(-5.2,5.2):
            for z in(-5.2,5.2): b.box((x,y+.4,z),(1.7,.8,1.7),'mossrock',T,.08);b.lathe([(.62,.8),(.55,1.3),(.52,4.6),(.72,5.0),(.72,5.3)],ST,W,9,(x,y,z))
        for s in(-1,1): b.box((s*5.2,y+5.7,0),(1.6,.9,12.4),ST,W,.1);b.box((0,y+5.7,s*5.2),(9.0,.9,1.6),ST,W,.1)
        b.box((0,y+6.5,0),(13.4,.8,13.4),'mossrock',T,.15);b.box((0,y+7.4,0),(10.6,1.1,10.6),ST,W,.15);b.box((0,y+10.6,0),(6.4,5.6,6.4),ST,W,.4,taper=.92)
        for f in range(4):
            with b.at((0,y+7.9,0),(0,f*90,0)):
                with b.at((0,0,2.5)): visage(b,1.55,20+f,tint='ccd2b6')
            with b.at((0,y+7.9,0),(0,f*90+45,0)): b.lathe([(1.0,0),(.85,.5),(.72,4.6),(.95,5.1),(.95,5.5)],ST,W,8,(0,0,4.75),smooth=False)
        for q,(rr_,yy,hh) in enumerate(((4.5,13.5,.9),(3.9,14.4,1.0),(3.1,15.4,1.1),(2.2,16.5,1.2),(1.3,17.7,1.2))): # lotus tiers, thinning to a spire
            b.lathe([(rr_*.92,0),(rr_*1.06,hh*.35),(rr_*.98,hh*.75),(rr_*.8,hh+.05)],'mossrock' if q%2 else ST,T if q%2 else W,16,(0,y+yy-.0,0),smooth=False);n_=[14,12,10,8,6][q];[b.box((np.cos(t)*rr_*1.02,y+yy+hh*.75,np.sin(t)*rr_*1.02),(rr_*.30,hh*.95,rr_*.30),ST,W,.06,taper=.35) for t in np.arange(n_)*2*np.pi/n_]
        b.lathe([(.7,0),(.85,.5),(.35,1.1),(.28,2.4),(.05,4.4)],'mossrock',T,8,(0,y+18.9,0),smooth=False)
        with b.collide(False): # strangler figs: a crown on the shoulder of the pyramid, its roots poured down over every tier
            for sx,sz,top in((-1,1,3),(1,-1,2)):
                hx=HV[top]-1.8;c0=np.array([sx*hx,TH*(top+1),sz*hx]);P,_,_=__import__('nature').limb(b,c0-[0,.4,0],(sx*.12,1,sz*.12),8.5,1.05,9,6,'junglebark','c8c0a4',wig=.07,flare=1.7);from nature import clump,limb
                tips=[P[-1]]
                for q in range(6): t=q*1.05+.3;p_,_,_=limb(b,P[4+q%2],(np.cos(t),.55,np.sin(t)),5.2,.36,6,4,'junglebark','b8b094',wig=.15);tips+=[p_[-1],p_[2]]
                for t in tips: clump(b,t,2.3,11,'broad','506e3a',3.0,np.array([P[-1][0],P[-1][1]-2,P[-1][2]]),.55)
                for q in range(17): # each root wanders outward, then drops at the lip of every step
                    ax=q%2;t=(q-8)*.42;x,z=c0[0]+np.cos(q*2.4)*.9,c0[2]+np.sin(q*2.4)*.9;d=np.array([sx,0.]) if ax else np.array([0.,sz]);sd=np.array([d[1],d[0]]);pos=np.array([x,z]);pts=[np.array([x,c0[1]+.9,z])];y0=c0[1];drift=(r.random()-.4)*.35
                    for lv in range(top,-1,-1):
                        h=HV[lv];reach=(h+.62)-abs(pos@np.abs(d));n_=max(2,int(reach/1.0))
                        for e in range(1,n_+1): pos=pos+d*(reach/n_)-sd*np.sign(sd@pos+1e-6)*-drift*.35+sd*r.normal()*.16;pts.append(np.array([pos[0],y0+.13+.10*r.random(),pos[1]]))
                        y0-=TH
                        for e in(.35,.75): pts.append(np.array([pos[0]+d[0]*.12,y0+TH*(1-e),pos[1]+d[1]*.12])+np.array([sd[0],0,sd[1]])*r.normal()*.22)
                        if r.random()<.22: break
                    pts.append(pts[-1]+np.array([d[0]*.5,-.9,d[1]*.5]));w0=.42*(.55+.75*r.random());b.loft([(p,w0*(1-.6*i_/len(pts)),w0*(1-.6*i_/len(pts))) for i_,p in enumerate(pts)],'junglebark',hexc('c0b89c')*(.85+.25*r.random()),6)
        b.lathe([(2.4,0),(2.4,.35),(1.7,.4),(1.5,1.0),(1.9,1.2),(1.9,1.35)],'mossrock',T,12,(0,y,0),smooth=False)
        # chamber: walls, coffers, altar, pool of light, offerings
        with b.indoor():
            b.box((8,-.02,0),(33,.1,16),FL,'c8d0b8')
            for s in(-1,1):
                for i in range(5):
                    x=-6+i*3;b.box((x,3.6,s*7.3),(.9,7.2,.7),'mossrock',T,.06);i<4 and (b.box((x+1.5,4.2,s*7.42),(1.5,3.4,.16),ST,'e0e4cc',.05),[b.box((x+1.5+gx*.36,3.1+gy*.55,s*7.3),(.24,.34 if (gx+gy+i)%2 else .12,.08),'paint',GL,emit=1.5) for gx in(-1,0,1) for gy in range(5) if (gx*3+gy*5+i*7+s)%4])
                b.box((15.5,4.05,s*0),(17,.3,4.4),ST,W) if s>0 else None
                for k in range(3): torch(b,(9.8+k*5,2.3,s*2.12),0 if s<0 else 180)
            b.box((0,8.25,0),(15,.3,15),ST,'b0b898');[b.box((0,7.9,-6+3*i),(15,.45,.6),'mossrock',T) for i in range(5)]
            b.lathe([(3.2,0),(3.2,.45),(2.7,.5),(2.6,.2)],'mossrock',T,14,(0,0,0),smooth=False,cap=False);b.lathe([(2.65,.3),(0,.31)],'paint','38d0b0',16,(0,0,0),emit=.55)
            b.loft([((np.cos(a)*1.25,2.6+np.sin(a)*1.25,0),.20,.26) for a in np.linspace(-.9,3.9,17)],'ring','f0e4d0',7);b.rock((0,2.6,0),(.36,.62,.36),'paint',GL,1,0,3,5,emit=2.6)
            b.box((-6.1,.55,0),(1.6,1.1,5),'mossrock',T,.1);b.box((-6.1,1.15,0),(1.9,.16,5.4),ST,W,.04);[b.lathe([(.10,0),(.17,.16),(.09,.34),(.13,.42)],['gold','paint','ring'][j%3],['ffd890','3a8a9a','f0e4d0'][j%3],9,(-6.1+.25*(j%2),1.23,-2.1+j*.7)) for j in range(7)]
            for i in range(26): a=r.random()*6.28;b.rock((-6.2+1.6*np.cos(a)*r.random(),.10,4.6+1.4*np.sin(a)*r.random()),(.09,.03,.09),'gold','ffe0a0',1,0,2,0)
            for s in(-1,1): b.box((5.9,.5,s*5.8),(1.2,1.0,.8),WD,'8a6a44',.05);b.box((5.9,1.02,s*5.8),(1.24,.1,.84),'gold','e0b060',.02)
        # side portal
        for s in(-1,1): b.box((24.6,2.2,s*3.0),(2.4,4.8,1.5),'mossrock',T,.12);b.lathe([(.5,0),(.42,.5),(.75,1.0),(.8,1.2)],ST,W,9,(28.4,0,s*3.4));b.rock((28.4,1.2,s*3.4),(.6,.13,.6),'paint','ff6a20',1,.3,3,3,emit=1.4);b.flame((28.4,1.12,s*3.4),1.1,2.0)
        b.box((24.7,4.95,0),(2.8,1.1,8.4),ST,W,.14);b.box((25.9,5.0,0),(.12,.5,1.8),'paint',GL,.03,emit=1.4)
        # forecourt and fallen stones
        b.box((0,-.1,34),(30,.3,14),FL,'c0c8b0',.05)
        for i in range(8):
            s=-1 if i%2 else 1;z=30.5+(i//2)*3.2;hh=[4.6,1.6,4.6,4.6,2.4,4.6,.9,3.4][i];b.box((s*13.4,.3,z),(1.3,.8,1.3),'mossrock',T,.06);b.lathe([(.48,.6),(.44,hh),(.44,hh+.02)],ST,W,9,(s*13.4,0,z));hh>4 and b.box((s*13.4,hh+.25,z),(1.3,.5,1.3),ST,W,.06)
        for i in range(22):
            a=r.random()*6.28;q=27+r.random()*9;x,z=np.cos(a)*q,np.sin(a)*q
            if abs(x)<6 and z>0 or x>20 and abs(z)<5: continue
            with b.at((x,.2,z),(r.random()*40,r.random()*360,r.random()*30)): b.box((0,0,0),(1.0+r.random()*1.4,.8+r.random()*.7,.9+r.random()),ST,W,.12)
    with b.collide():
        for i,(qx,qz) in enumerate(((1,1),(-1,-1),(1,-1),(-1,1))):
            for k in range(16):
                h=HV[i%2]+.3;a_=(qx*(h+r.random()*3.2-.4),qz*(h+r.random()*3.2-.4))
                with b.at((a_[0],TH*(i%2)+.35+max(0,1.3-.09*k)*r.random(),a_[1]),(r.random()*50,r.random()*360,r.random()*40)): b.box((0,0,0),(.8+r.random()*1.3,.7+r.random()*.6,.8+r.random()*.9),ST if k%3 else 'mossrock',W,.12)
    # glyph bands, and the jungle taking it back
    for i,h in enumerate(HV[:4]):
        for f in range(4):
            yw=f*90;n=int(2*h/2.4)
            for k in range(n):
                x=-h+1.3+k*(2*h-2.6)/(n-1)
                if f==0 and abs(x)<6 or f==1 and i==0 and abs(x)<5: continue
                with b.at((0,TH*i,0),(0,yw,0)):
                    b.box((x,1.75,h+.05),(1.5,1.6,.22),'mossrock',T,.05);kk=(k*7+f*3+i*5)%6;c=(GL,.35) if (k*5+f+i*3)%11==0 else ('98a484',0.)
                    for g in [[(0,.35,.8,.14),(0,-.35,.8,.14),(-.33,0,.14,.6)],[(0,0,.7,.14),(0,0,.14,.9)],[(0,.4,.3,.2),(-.2,0,.14,.5),(.2,0,.14,.5)],[(0,.3,.9,.12),(0,0,.6,.12),(0,-.3,.9,.12)],[(-.3,.2,.2,.5),(.3,-.2,.2,.5),(0,0,.5,.12)],[(0,0,.36,.36),(0,.45,.9,.12)]][kk]: b.box((x+g[0],1.75+g[1],h+.2),(g[2],g[3],.12),'paint' if c[1] else ST,c[0],.0,emit=c[1])
        for k in range(int(9*(5-i))):
            f=r.integers(4);x=(r.random()*2-1)*h
            if f==0 and abs(x)<6.5: continue
            a=np.radians(f*90);p=np.array([x*np.cos(a)+h*np.sin(a),TH*(i+1),-x*np.sin(a)+h*np.cos(a)]);o=np.array([np.sin(a),0,np.cos(a)]);sd=np.array([np.cos(a),0,-np.sin(a)])
            if k%3: b.card(p+o*.55,-np.array([0,1,0])+o*.05,sd,.9+.8*r.random(),1.6+2.6*r.random(),'vine',hexc('5a8a3a')*(.8+.5*r.random()),o+[0,.4,0],.9,.35,0,3)
            else:
                q=p-o*(.6+1.8*r.random())
                for m in range(6): t=m*2.4;b.card(q,(np.cos(t),1.1,np.sin(t)),(-np.sin(t),0,np.cos(t)),.55,1.1+.6*r.random(),'fern' if k%2 else 'bigleaf',hexc('4e8e44')*(.8+.5*r.random()),(np.cos(t)*.5,1,np.sin(t)*.5),.9,.35,.8,3)
    b.mark('cool',(0,3.4,0));b.mark('fire',(28.4,2.4,3.4));b.mark('fire',(28.4,2.4,-3.4));b.mark('cool',(0,24.4,0));b.rock((0,24.2,0),(.8,1.4,.8),'paint',GL,1,0,3,6,emit=2.4);[b.loft([((np.cos(a+o)*2.2,24.2+np.sin(a)*.8*q,np.sin(a+o)*2.2),.07,.07) for a in np.linspace(0,5.2,18)],'gold','ffffff',5) for o,q in((0,1),(1.6,-1))]
    b.farv=coarse(b,0.7);b.save('temple',3.,14,split=4.)
def ice():
    """frozen shrine and wind-cut ice for the high snowfields"""
    IC=['a8dcf4','c4ecff','8cc8ec']
    def spike(b,p,d,L_,w,c,e=.10): p=np.array(p,float);d=norm(np.array(d,float));b.loft([(p-d*L_*.15,w*.9,w*.8),(p+d*L_*.35,w,w*.9),(p+d*L_*.72,w*.66,w*.6),(p+d*L_,.01,.01)],'glassdark',np.r_[hexc(c)[:2]*.8,1.],6,smooth=False,emit=e,phase=b.r.random())
    # ice_a and ice_b: outcrops.py
    b=B(52);r=b.r
    with b.collide():
        b.lathe([(11.5,-14),(10.6,-.8),(10.6,0),(9.4,.02),(9.4,.42),(6.2,.44),(6.2,.86),(.01,.88)],FL,'dce4f0',16,smooth=False)
        for i in range(8):
            a=i*np.pi/4+.39;c=np.array([np.cos(a)*8.3,.4,np.sin(a)*8.3]);H=[8.5,8.5,4.,8.5,8.5,2.6,8.5,6.][i];b.box(c+[0,.4,0],(1.9,.9,1.9),ST,'d8e0f0',.1);b.lathe([(.74,.8),(.60,1.3),(.55,H),(.78,H+.3),(.78,H+.5)],ST,'dce4f4',9,c)
            for j in range(3): t=j*2.1+i;spike(b,c+[np.cos(t)*.7,.3,np.sin(t)*.7],(np.cos(t)*.4,1,np.sin(t)*.4),1.4+1.5*r.random(),.26,IC[j])
        for i,(p,q) in enumerate(((0,1),(3,4))):
            a0,a1=[k*np.pi/4+.39 for k in(p,q)];b.loft([((np.cos(a)*8.3,9.6,np.sin(a)*8.3),.62,.5) for a in np.linspace(a0,a1,5)],ST,'dce4f4',4,smooth=False,phase=.785)
            for t in np.linspace(a0+.08,a1-.08,9): L_=.7+1.5*r.random();b.loft([((np.cos(t)*8.3,9.2,np.sin(t)*8.3),.10,.10),((np.cos(t)*8.3,9.2-L_,np.sin(t)*8.3),.005,.005)],'glassdark',np.r_[hexc(IC[1])[:2]*.8,1.],5,emit=.12)
        # a colossus frozen mid-reach: ring shard in a block of ice
        for i in range(9): a=i*2.4;q=.9*i**.5;spike(b,(np.cos(a)*q,.6,np.sin(a)*q),(np.cos(a)*.22,1,np.sin(a)*.22),6.4-.45*i,.95-.05*i,IC[i%3],.16)
        with b.at((0,5.4,0),(18,30,24)): b.loft([((np.cos(a)*3.1,np.sin(a)*3.1,0),.42,.62) for a in np.linspace(-.5,3.6,15)],'ring','f0e4d0',7);[b.box((np.cos(a)*3.1,np.sin(a)*3.1,.62),(.5,.5,.1),'paint','70e8ff',.02,emit=2.2) for a in np.linspace(0,3.2,6)]
        for i in range(4): a=i*np.pi/2;p=(np.cos(a)*5.1,.86,np.sin(a)*5.1);b.lathe([(.34,0),(.26,.5),(.5,.95),(.52,1.1)],ST,'d8e0f0',9,p);[b.loft([((p[0]+q*.12,p[1]+1.0,p[2]),.18,.18),((p[0]+q*.09,p[1]+1.5,p[2]),.16,.16),((p[0],p[1]+2.0,p[2]),.01,.01)],'paint','60c8ff',6,emit=2.4) for q in(-1,1)]
        for i in range(3): b.box((0,-.12-.42*i,10.7+.8*i),(4.6,.42,1.0),ST,'dce4f4',.04)
    b.mark('cool',(0,5,0));b.mark('cool',(4,3,4));b.save('ice_shrine',3.,14,split=4.)
if __name__=='__main__': run([ruins,camp,castle_library,castle_west,castle_hall,castle_tower,castle_walls,castle_court,castle_spires,castle_garden,castle_terrace,temple,ice,bridge])

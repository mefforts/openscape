"""Landmarks of the wide world: one of its own for a zone, big enough to steer by. Placed by the `mark` column in zones.py; parts that turn (sails, brass rings, the beam) are models of their own."""
from ruins import *
GO='brushed' # broad sheets of it: the gold leaf layer is for small things
S=lambda a:np.sin(a);C_=lambda a:np.cos(a);PI=np.pi
def ringof(b,R,w,h,layer,tint,n=48,y=0,emit=0.,axis='y',**k):
    """a hoop of square section: n flat pieces"""
    for i in range(n):
        a0,a1=2*PI*i/n,2*PI*(i+1)/n;p=lambda a,r,v:{'y':(r*C_(a),y+v,r*S(a)),'z':(r*C_(a),y+r*S(a),v),'x':(v,y+r*S(a),r*C_(a))}[axis]
        V=[p(a,r,v) for a in(a0,a1) for r in(R-w/2,R+w/2) for v in(-h/2,h/2)];b.poly(V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)][0:4] if n>8 else [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6)],layer,tint,emit=emit,**k)
def mill():
    b=B(901);r=b.r
    with b.collide():
        b.lathe([(15,-6),(14,1.2),(13,2.4)],ST,'cfc7b8',20,smooth=False);b.lathe([(9.5,2.4),(8.4,14),(7.2,30),(6.4,44)],'plaster','e8dcc0',18,smooth=False)
        for y,R in((2.6,9.9),(14,8.9),(30,7.6),(43.6,7.4)): b.lathe([(R,y),(R,y+1.1),(R-.6,y+1.4)],ST,'b8ae9c',18,smooth=False)
        stairs(b,(0,0,18.),0,4.2,2.6,5.4,9)
        b.lathe([(11.6,22.),(11.8,22.6),(11.8,23.)],'planks','8a6a48',18,smooth=False,cap=True) # the gallery
    for i in range(18): a=2*PI*i/18;b.cyl((11.3*C_(a),23,11.3*S(a)),(11.3*C_(a),24.3,11.3*S(a)),.12,layer='planks',tint='7a5a3c',n=5);b.cyl((8.2*C_(a),18.4,8.2*S(a)),(11.2*C_(a),22,11.2*S(a)),.22,layer='planks',tint='6a4e36',n=5)
    ringof(b,11.3,.16,.16,'planks','8a6a48',36,24.3)
    b.lathe([(8.3,45),(8.0,47),(6.6,51),(4.2,55),(1.6,58),(.05,61)],'shingle','b0563c',16,smooth=True);b.lathe([(.5,60),(.9,61.6),(.5,62.8),(.05,65)],GO,'f0c868',8)
    b.cyl((0,49.5,-5),(0,49.5,-13.5),1.3,1.1,'planks','6a4e36',10);b.cyl((0,49.5,-12.6),(0,49.5,-13.8),2.1,1.6,GO,'d8b060',10)
    for a,y in((0.,9),(2.1,17),(4.0,27),(0.4,36),(3.1,38),(5.2,11)):
        R=9.3-y*.063
        with b.at((R*C_(a),y,R*S(a)),(0,90-np.degrees(a),0)): b.box((0,0,0),(1.9,3.,.5),ST,'b8ae9c',.1);b.box((0,0,.2),(1.2,2.2,.3),'paint','ffcf86',emit=1.3)
    b.box((0,5.4,9.1),(3.6,5.6,.7),ST,'b8ae9c',.1);b.box((0,5.1,9.4),(2.6,4.8,.3),'planks','6a4630',.03);b.mark('warm',(0,8.6,11.5))
    for i,(x,z,s) in enumerate(((-13,6,1.7),(-15,2,1.2),(14,-4,1.5),(12.6,-8,1.1))): b.lathe([(s*.8,1.8),(s,2.6),(s*.96,4),(s*.5,4.8),(s*.2,5.1)],'fabric',['d8c8a0','c8b088'][i%2],8,(x,0,z))
    b.save('wd_mill',4.,14)
def sails(): # turns about z; the hub is at the origin
    b=B(902)
    b.cyl((0,0,.6),(0,0,-1.2),2.2,1.4,GO,'d8b060',12)
    for i in range(6):
        with b.at((0,0,0),(0,0,i*60)):
            b.loft([((0,1,0),.5,.5),((0,16,0),.42,.42),((0,33,0),.22,.22)],'planks','6a4e36',6)
            V=[];n=7
            for k in range(n+1): y=6+k/n*26;w=6.2*(1-.28*k/n);z=lambda u:-.9*np.sin(u*PI)*1.2+.5*u;V.append([(u*w+.3,y,z(u)) for u in(0,.33,.66,1.)])
            for k in range(n):
                for u in range(3):
                    q=[V[k][u],V[k][u+1],V[k+1][u+1],V[k+1][u]];t=['f0e4c4','d8563c'][k%3==1];b.tri([[q[0],q[1],q[2]],[q[0],q[2],q[3]]],None,None,'fabric',t);b.tri([[q[0],q[2],q[1]],[q[0],q[3],q[2]]],None,None,'fabric',t)
            for k in(0,3,7): b.cyl(V[k][0],V[k][3],.13,layer='planks',tint='7a5a3c',n=4)
    b.save('wd_sails',0)
def beacon():
    b=B(903)
    with b.collide():
        for i,(x,z,k) in enumerate(((0,0,19),(13,6,11),(-12,9,10),(4,-14,12),(-9,-12,9))): b.rock((x,-1.5,z),(k,8.5-(i>0)*2.5,k),'cliff','a89c8c',3,.16,.6,12)
        b.lathe([(11,3),(10.4,7),(10,8)],ST,'d4cabc',12,smooth=False);b.lathe([(7.4,8),(5.8,30),(4.9,52),(4.5,66)],'plaster','f0e8d8',12,smooth=False)
    for i,(y0,y1) in enumerate(((14,20),(28,34),(42,48),(56,62))): f=lambda y:7.4-(y-8)*.0505 if y<66 else 4.5;b.lathe([(f(y0)+.12,y0),(f(y1)+.12,y1)],'plaster','c8543c',12,smooth=False,cap=False)
    b.lathe([(4.6,65),(7.2,68),(7.4,69.4)],ST,'d4cabc',12,smooth=False);b.lathe([(3.7,69.4),(3.7,75.4)],'paint','fff0c8',10,smooth=False,emit=2.6)
    for i in range(10): a=2*PI*i/10;b.cyl((4.2*C_(a),69,4.2*S(a)),(4.2*C_(a),76,4.2*S(a)),.24,layer=GO,tint='c89a48',n=5);b.cyl((7*C_(a),69.4,7*S(a)),(7*C_(a),71,7*S(a)),.1,layer=GO,tint='a88040',n=4)
    ringof(b,7.,.14,.14,GO,'c89a48',30,71);b.lathe([(5.4,75.4),(5.1,76.4),(3.2,79.4),(1.,81.4),(.4,84),(.05,88)],GO,'e0b058',12)
    for i in range(7): y=12+i*8;a=i*1.1;R=7.6-(y-8)*.0505;b.box((R*C_(a),y,R*S(a)),(1.1,2.2,1.1),'paint','ffcf86',.1,emit=1.1)
    b.mark('beacon',(0,72,0));b.mark('warm',(0,10,12));b.save('wd_beacon',4.,14)
def beam(): # two cones of light, turning (beam.gdshader)
    b=B(904)
    for s in(-1,1): b.loft([((s*x,0,0),.9+x*.085,.9+x*.085) for x in(2,20,60,105,150)],'paint','ffffff',20,cap=False)
    b.save('wd_beam',0)
def bell():
    b=B(905);r=b.r
    with b.collide():
        for s in(-1,1): b.loft([((s*21,-6,0),6.2,6.6),((s*20,12,0),5.0,5.6),((s*18.6,30,0),4.4,5.),((s*17.6,44,0),4.8,5.4)],'cliff','b8b0a0',8,smooth=False);b.rock((s*25,0,6),(7,4.5,6),'mossrock','b0a890',2)
        b.box((0,47.6,0),(47,7.4,11),'cliff','c4bcac',1.6)
    for x in(-14,-5,5,14): b.box((x,47.6,5.6),(4.2,4.6,.5),GO,'a07c40',.2)
    b.cyl((0,44,0),(0,39,0),.9,layer=GO,tint='8a6a38',n=8);ringof(b,2.4,.9,.9,GO,'a88448',14,39,axis='z')
    P=[(.4,38),(3.6,37.4),(5.6,35.4),(6.8,31.6),(7.6,26),(8.8,20),(10.8,15.6),(12.4,13.6),(12.6,12.4)]
    b.lathe(P,GO,'6a9a88',26,cap=False);b.lathe([(R-.8,y+.05) for R,y in P[1:]][::-1],GO,'3a5048',26,cap=False)
    for y,R,t in((34.6,6.25,.4),(24.4,8.05,.35),(15.2,11.2,.5),(12.9,12.75,.6)): ringof(b,R,t,.7,GO,'c8a05a',40,y)
    for i in range(12): a=2*PI*i/12;R=8.55;b.box((R*C_(a),21.2,R*S(a)),(.9,3.4,.9),GO,'d8b468',.2)
    b.cyl((0,36,0),(0,14,0),.5,.7,'hellsteel','8a8478',8);b.lathe([(.4,8),(2.1,9.6),(2.4,11.2),(1.3,13.4),(.6,14.4)],'hellsteel','a09888',12)
    b.mark('deep',(0,18,0));b.save('wd_bell',4.,14)
def orrery(): # the plinth; its rings are wd_ring_0..2, and turn
    b=B(906)
    with b.collide():
        b.lathe([(26,-4),(26,1.),(24,1.),(24,2.2),(22,2.2),(22,3.4),(20,3.4)],'marble','e8e0d0',24,smooth=False,cap=True)
        for i in range(8):
            a=2*PI*(i+.5)/8
            with b.at((21*C_(a),3.,21*S(a)),(0,90-np.degrees(a),0)): b.box((0,2.2,0),(3.,4.4,3.),'marble','d8cfbc',.2);b.loft([((0,4.4,0),1.,1.),((0,13,0),.7,.7),((0,21,-2.6),.55,.55),((0,26,-6.4),.35,.35)],GO,'f4cc7c',8);b.lathe([(.05,-1.4),(1.2,-.4),(1.2,.4),(.05,1.4)],'paint','bfe8ff',8,(0,27.4,-7.2),emit=1.6)
    b.lathe([(6,3.4),(4.2,5),(2.2,9),(1.6,16),(2.4,19),(1.2,20)],GO,'f4cc7c',14)
    b.lathe([(R,30+y) for R,y in [(8*np.sin(t),-8*np.cos(t)) for t in np.linspace(.02,PI-.02,14)]],GO,'fff0b8',22,emit=.0);ringof(b,8.5,.5,1.2,GO,'fff0c0',40,30)
    for i in range(24): a=2*PI*i/24;b.box((23*C_(a),2.35,23*S(a)),(1.,.3,1.),'paint','ffd890',.05,emit=1.2)
    b.mark('beacon',(0,18,0));b.save('wd_orrery',4.,12)
@family('wd_ring',3)
def hoops(i):
    b=B(910+i);R=[13.,18.,23.5][i];ringof(b,R,1.1,1.9-.2*i,GO,['ffd888','e4e8f0','f0a870'][i],72,axis='z')
    for k in range(24): a=2*PI*k/24;b.box((R*C_(a),R*S(a),0),(.5,.5,2.3),GO,'ffe8a8',.05)
    a=.7+i*2.1;c=(R*C_(a),R*S(a),0);k=[1.5,2.4,1.9][i];b.lathe([(k*np.sin(t),-k*np.cos(t)) for t in np.linspace(.05,PI-.05,9)],['paint','marble','paint'][i],['7ad0ff','f0c8a0','ff9a6a'][i],14,c,emit=[1.6,0.,1.4][i])
    if i==1: b.lathe([(k*1.35,-.05),(k*2.1,0),(k*1.35,.05)],GO,'e8d0a0',24,c)
    b.save(f'wd_ring_{i:02d}',0)
def crown():
    b=B(907);r=b.r;n=14;R=30.
    with b.collide():
        with b.at((0,-5,0),(9,0,-7)):
            for i in range(n*2):
                a0,a1=PI*i/n,PI*(i+1)/n;p=lambda a,q,y:(q*C_(a),y,q*S(a))
                for q0,q1,y0,y1,t in((R-1.4,R+1.4,-4,13,'f0c468'),(R-1.9,R+1.9,-4,-1,'ffd888'),(R-1.9,R+1.9,11.4,14,'ffd888')): V=[p(a,q,y) for a in(a0,a1) for q in(q0,q1) for y in(y0,y1)];b.poly(V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],GO,t)
            for i in range(n):
                a=2*PI*(i+.5)/n;big=i%2==0;H=34 if big else 24
                if i in(3,): H=17
                with b.at((R*C_(a),13.6,R*S(a)),(0,90-np.degrees(a),0)):
                    b.loft([((0,0,0),4.6,1.1),((0,H*.35,.3),3.0,1.),((0,H*.62,.9),3.6,.9),((0,H*.86,1.6),1.3,.6),((0,H,2.),.12,.12)][:3 if i==3 else 5],GO,['ffd070','f0bc58'][i%2],10)
                    if big and i!=3: b.lathe([(1.9*np.sin(t),-1.9*np.cos(t)) for t in np.linspace(.05,PI-.05,7)],'marble','f4ecdc',12,(0,H+1.6,2.))
                    b.rock((0,-7.6,1.7),(2.3,3.1,1.3),'paint',['d83848','3888e0','38b868'][i%3],2,.05,1.,9,emit=.5)
    for i in range(16): a=2*PI*i/16+.1;b.rock((34.5*C_(a),-.8,34.5*S(a)),(4+3*r.random(),1.6+1.6*r.random(),4+3*r.random()),'mossrock','9ca080',2)
    b.mark('holy',(0,6,0));b.save('wd_crown',5.,14)
def hulk():
    b=B(908);r=b.r;L_=62.;prof=lambda u:(1-abs(u)**2.6)
    with b.collide():
        b.loft([((0,-1.5+5*max(0,abs(u)-.6)**2*20,u*L_),1.3,1.5) for u in np.linspace(-1,1,13)],'planks','6c5a48',6)
        for i in range(-14,15):
            u=i/15.;w=14.5*prof(u)+.8;h=21*(1-.25*(1-abs(u)))+6*abs(u)**2
            for s in(-1,1):
                brk=(s>0 and i in(-5,-4,2,3,8)) or (s<0 and i in(-9,1,10,11));k=.45+.2*r.random() if brk else 1.;P=[(0,-.6),(.5,.6),(.86,4.4),(1.,10),(.93,16),(.84,21)]
                q=[(s*w*x,y/21*h,u*L_) for x,y in P];n=max(3,int(6*k)) if brk else 6;b.loft([(q[j],.62-.05*j,.8-.05*j) for j in range(n)],'planks',['8a7660','7a6854','9a866c'][i%3],5,smooth=False)
        for s in(-1,1): # what planking is left
            for y0,x0,x1 in((3.2,-13,-1),(5.2,-13,3),(7.2,-12,1),(9.2,-12,-3),(3.2,5,12),(5.2,6,12),(16.5,-13,-6),(18.5,-13,-4)):
                if s<0 and y0>8: x0,x1=x0+15,x1+16
                for i in range(int(x0),int(x1)):
                    f=lambda j:(lambda u:(s*(14.5*prof(u)+1.3)*np.interp(y0,[0,.6,4.4,10,16,21],[0,.5,.86,1.,.93,.84]),y0*(1-.25*(1-abs(u)))+6*abs(u)**2*y0/21,u*L_))(j/15.)
                    if abs(i)<14: b.loft([(f(i),.95,.28),(f(i+1),.95,.28)],'planks',['a08a70','8c765c','b09a7c'][(i+int(y0))%3],4,smooth=False,phase=.785)
    b.cyl((0,-1,-10),(2,44,-8),1.3,.7,'planks','7a6650',8);b.cyl((-12,33,-9),(14,36,-8),.5,layer='planks',tint='7a6650',n=6)
    for i in range(9):
        x0,x1=-10+i*2.4,-7.6+i*2.4;y=33.4+i*.3;h0,h1=8+4*np.sin(i*1.7),8+4*np.sin(i*1.7+1.7)
        for f in((0,1,2),(0,2,3)): V=[(x0,y,-8.6),(x1,y+.3,-8.6),(x1,y-h1,-7+1.2*np.sin(i+1)),(x0,y-h0,-7+1.2*np.sin(i))];T=[V[k] for k in f];b.tri([T,T[::-1]],None,None,'fabric','c8b898')
    b.loft([((0,18,-58),1.6,1.4),((0,25,-66),1.4,1.2),((0,31,-68.5),1.6,1.5),((0,34.5,-72),1.9,1.6),((0,34,-77),.9,.6)],'planks','8a7258',8)
    for s in(-1,1): b.loft([((s*1.,35.6,-71),.4,.4),((s*3.2,39.,-68),.3,.3),((s*3.,42,-64.5),.06,.06)],'marble','e4d8c0',6)
    b.mark('lantern',(0,5,20));b.save('wd_hulk',4.,12)
def hand():
    b=B(909);r=b.r;T='c8beac'
    with b.collide():
        b.loft([((0,-10,6),11,9),((0,4,4),9.4,7.4),((0,14,2),10.5,6.6),((0,24,0),15,6.4),((0,33,-1),16.4,5.8),((0,38,-1.5),15.6,5.)],'cliff',T,14)
        for i,(x,h,k,cu) in enumerate(((-12.2,17,.80,.42),(-4.2,22,1.,.26),(4.2,23.5,1.02,.22),(12.2,20,.92,.34))):
            P=[(x,36,-1.6)];a=.10
            for s,l in enumerate((.42,.33,.25)): a+=cu*(.35+.8*s)*.8;p=P[-1];P.append((p[0]+x*.018*l*h,p[1]+C_(a)*l*h,p[2]+S(a)*l*h))
            R=3.9*k;b.loft([(P[0],R,R*.95),(tuple(np.array(P[0])*.35+np.array(P[1])*.65),R*.88,R*.86),(P[1],R*.96,R*.94),(tuple(np.array(P[1])*.4+np.array(P[2])*.6),R*.78,R*.76),(P[2],R*.86,R*.82),(P[3],R*.62,R*.56),(tuple(np.array(P[3])+np.array([0,S(a+.3)*-.2+1.0,1.2])),R*.2,R*.2)],'cliff',T,10)
        b.loft([((14,19,2),5.2,4.6),((21,25,6),4.4,4.),((25,31,11),4.0,3.6),((25.4,38,14.6),3.3,2.9),((24.6,41.6,16),1.2,1.1)],'cliff',T,10)
        for i in range(12): a=2*PI*i/12;b.rock((15*C_(a),-1,4+13*S(a)),(4.5+3*r.random(),2.5+2.5*r.random(),4.5+3*r.random()),'mossrock','a0a488',2)
    b.lathe([(4.8,27),(5.6,27.4),(5.8,28.)],GO,'f4cc7c',16,(0,0,6.6));b.lathe([(4.4,28),(3.2,29),(1.4,34),(.3,38)],'paint','ffd070',12,(0,0,6.6),emit=2.2);b.flame((0,28,6.6),5.,9.)
    ringof(b,10.4,1.4,3.4,GO,'b08a48',30,9);b.mark('beacon',(0,31,12));b.save('wd_hand',5.,14)
def lanterns():
    b=B(911);r=b.r;Q=[]
    for i in range(46):
        a=r.random()*6.28;R=5+44*r.random()**.7;y=7+30*r.random()*(1-R/80);k=.8+1.5*r.random()**2;Q.append((R*C_(a),y,R*S(a),k))
    for x,y,z,k in Q:
        t=['ffb060','ff9060','ffd890','d0a0ff'][int(r.random()*4)];b.lathe([(.5*k,-1.5*k),(1.1*k,-1.1*k),(1.35*k,0),(1.1*k,1.1*k),(.5*k,1.5*k)],'paint',t,8,(x,y,z),emit=.62);b.lathe([(.6*k,1.45*k),(.7*k,1.6*k),(.2*k,1.9*k)],GO,'8a6a38',8,(x,y,z));b.lathe([(.5*k,-1.7*k),(.6*k,-1.5*k)],GO,'8a6a38',8,(x,y,z));b.cyl((x,y-1.6*k,z),(x,y-3.2*k,z),.05*k,.12*k,'fabric','c84838',4);b.cyl((x,y-3,z),(x+.8,-.5,z+.5),.035,layer='planks',tint='4a4038',n=3)
    with b.collide():
        b.lathe([(9,-2),(9,.6),(7.4,.6),(7.4,1.5)],ST,'8c8498',12,smooth=False)
        for i in range(6): a=2*PI*i/6;b.loft([((6*C_(a),1,6*S(a)),.5,.5),((6*C_(a),9,6*S(a)),.4,.4),((3.4*C_(a),12.4,3.4*S(a)),.3,.3),((0,14,0),.2,.2)],'planks','4c3c44',6)
    b.lathe([(8,9.4),(7.4,10),(3.6,12.6),(1.4,15.4),(.1,17)],'shingle','5a4470',6,smooth=False);b.mark('fire',(0,4,0));b.mark('stall',(16,6,4));b.mark('stall',(-12,6,-9));b.flame((0,1.5,0),1.6,2.6);b.save('wd_lanterns',3.,10)
def geode():
    b=B(912);r=b.r;n=22;m=8;R=26.
    V=lambda i,j,q:(lambda a,e:(q*C_(a)*C_(e),q*S(e)*1.05,q*S(a)*C_(e)))(2*PI*i/n,-.28+j/m*1.86)
    J=r.random((n,m+1))
    with b.collide():
        for i in range(n):
            for j in range(m):
                if (6<=i<=12 and j>1+abs(i-9)*.5) or (j>=5 and r.random()<.25): continue
                o=[V(a,c,R*(1+.10*J[a%n,c])) for a,c in((i,j),(i+1,j),(i+1,j+1),(i,j+1))];q=[V(a,c,R*.86) for a,c in((i,j),(i+1,j),(i+1,j+1),(i,j+1))];b.poly(o+q,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'cliff',['7c8488','6c767c','88908e'][(i+j)%3])
    for i in range(90):
        a=r.random()*6.28;e=-.1+1.4*r.random();ii=int(a/(2*PI)*n)
        if 5<=ii<=13 and e>.12: continue
        d=np.array([C_(a)*C_(e),S(e)*1.05,S(a)*C_(e)]);l=(4+9*r.random()**2);p=d*R*.86;q=p-(d+r.normal(size=3)*.22)*l;w=.5+l*.11;b.loft([(p,w*.8,w*.8),(p*.25+q*.75,w,w),(q,.05,.05)],'paint',['58e8d8','7ad0ff','a890ff','48c8a8'][i%4],6,smooth=False,emit=.55+.7*r.random())
    for i in range(12): a=.6+2.6*r.random()+.9;b.rock((R*1.1*C_(a)+r.normal()*3,.3,R*1.1*S(a)+r.normal()*3),(2+3*r.random(),1.5+2*r.random(),2+3*r.random()),'cliff','7c8488',2)
    b.mark('cool',(0,6,8));b.mark('cool',(6,8,-6));b.save('wd_geode',4.,12)
def pale():
    b=B(913);r=b.r;T='e4ded2'
    def limb(p,d,l,w,k):
        P=[np.array(p,float)];d=norm(np.array(d,float));n=4
        for i in range(n): d=norm(d+r.normal(size=3)*.16+np.array([0,.10,0]));P.append(P[-1]+d*l/n)
        with b.collide(k<2): b.loft([(P[i],w*(1-.42*i/n),w*(1-.42*i/n)) for i in range(n+1)],'bark',T,[14,9,6,5,4][k])
        if k<4:
            for j in range([5,4,3,3][k]):
                a=r.random()*6.28 if k else 2*PI*j/5+r.normal()*.2;u=norm(np.cross(d,[C_(a),.3,S(a)]));q=P[-1] if k==0 or j<2 else P[2+j%2];limb(q,d*.55+u*.95+np.array([0,.15,0]),l*(.62+.16*r.random()),w*(.50 if k else .46),k+1)
        elif r.random()<.30: e=P[-1];b.lathe([(.05,-.9),(.5,-.5),(.5,.2),(.1,.5)],'paint','ffd890',6,tuple(e-np.array([0,1.6,0])),emit=1.8);b.cyl(tuple(e),tuple(e-np.array([0,1.2,0])),.04,layer='planks',tint='6a5a48',n=3)
    limb((0,-2,0),(0.05,1,0),30,5.4,0)
    with b.collide():
        for i in range(9): a=2*PI*i/9+r.normal()*.15;l=13+8*r.random();b.loft([((2.5*C_(a),5.5,2.5*S(a)),2.4,2.2),((7*C_(a),2.6,7*S(a)),1.7,1.6),((l*C_(a+.15),.4,l*S(a+.15)),1.,.9),(((l+7)*C_(a+.3),-1.6,(l+7)*S(a+.3)),.3,.3)],'bark',T,8)
    b.mark('lantern',(0,6,9));b.mark('warm',(8,5,-4));b.save('wd_pale',4.,10)
@family('wd_shard',3)
def shards(i):
    b=B(920+i);r=b.r;n=[5,8,3][i];K=[3.2,6.,1.7][i]
    for k in range(n):
        a=2*PI*k/n+r.normal()*.3;l=K*(.55+.6*r.random())*(1.25 if k==0 else 1);d=norm(np.array([C_(a)*.42*(k>0),1.,S(a)*.42*(k>0)]));p=np.array([C_(a),-.12,S(a)])*K*.16*(k>0);w=l*.15
        with b.collide(): b.loft([(p-d*.3,w*.8,w*.8),(p+d*l*.72,w,w),(p+d*l,.03,.03)],'paint',['58e8d8','7ad0ff','9890ff'][(k+i)%3],6,smooth=False,emit=.34+.3*r.random())
    for k in range(4): a=r.random()*6.28;b.rock((C_(a)*K*.34,0,S(a)*K*.34),(K*.12,K*.08,K*.12),'cliff','7c8488',1)
    b.mark('cool',(0,K*.5,K*.4));b.save(f'wd_shard_{i:02d}',0)
if __name__=='__main__': run([mill,sails,beacon,beam,bell,orrery,crown,hulk,hand,lanterns,geode,pale])

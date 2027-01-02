"""What lies under the great ruins: a kit of halls, stairs, shafts and chasms that fit one another, door to door, in the stone of tools/great3.py. Laid out by tools/tombs.py, a different way under each.
blender -b --factory-startup --python tombkit.py -- [names]      Output: uc_*.glb and tools/tombkit.json (doors, size, the way through)
Every piece is entered at 0,0,0 going towards +z; a door is 6.4 wide and 8.2 high."""
import os,sys,json
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
exec(open(os.path.join(HERE,'great3.py'),encoding='utf8').read().split('\ndef build():')[0].replace("H=os.path.dirname(os.path.abspath(__file__))","H=HERE"))
from effigy import effigy
ONLY=[a for a in args if not a.startswith('--')]
DW,DS,DH=3.2,4.6,3.6 # half a door, where its arch springs, how much higher it goes
import contextlib
@contextlib.contextmanager
def falling(z0,k): # everything in it goes down (k<0) as it goes in, and still stands upright
    o=b.M;b.M=o@A([[1,0,0,0],[0,1,k,-k*z0],[0,0,1,0],[0,0,0,1.]]);yield;b.M=o
def prof(w,s,h,m): return [(w*cos(pi/2*i/m)**.8,s+h*sin(pi/2*i/m)**.95) for i in range(m+1)]
def vault(z0,z1,w=DW,s=DS,h=DH,t=.8,m=5,c=stone,l=S):
    P=prof(w,s,h,m);Q=prof(w+t,s,h+t,m)
    for i in range(m):
        for u in pm: poly([(u*P[i][0],P[i][1]),(u*Q[i][0],Q[i][1]),(u*Q[i+1][0],Q[i+1][1]),(u*P[i+1][0],P[i+1][1])],(z0+z1)/2,z1-z0,vary(c,.93,1.03),l)
def rib(z,w=DW,s=DS,h=DH,d=.8,c=pale,foot=0.):
    P=prof(w-.02,s,h,6);Q=prof(w-.42,s,h-.42,6)
    for i in range(6):
        for u in pm: poly([(u*P[i][0],P[i][1]),(u*Q[i][0],Q[i][1]),(u*Q[i+1][0],Q[i+1][1]),(u*P[i+1][0],P[i+1][1])],z,d,c,L)
    for u in pm: slab(u*(w-.21),foot,z,.44,s-foot,d,c,L);slab(u*(w-.3),foot,z,.7,.7,d+.3,ash,L);slab(u*(w-.28),s-.35,z,.66,.4,d+.24,ash,L)
def holed(W_,H_,z,t=1.6,w=DW,s=DS,h=DH,c=stone,H2=None): # a wall with a door in it. H2: how high it is at its two ends
    for u in pm: slab(u*(w+(W_-w)/2),-1,z,W_-w,1+min(H_,999),t,c,S,True)
    P=prof(w,s,h,6)
    for i in range(6):
        for u in pm: poly([(u*P[i][0],P[i][1]),(u*P[i][0],H_),(u*P[i+1][0],H_),(u*P[i+1][0],P[i+1][1])],z,t,c,S)
    col((0,(s+h*.8+H_)/2+h*.2,z),(2*w,max(H_-s-h,.5),t));rib(z,w+.1,s,h+.1,t+.5)
def floor_(x0,x1,z0,z1,y=0.,n=0,c=pale):
    slab((x0+x1)/2,y-1.4,(z0+z1)/2,x1-x0,1.4,z1-z0,c,L,True)
def stairs(z0,y0,z1,y1,w=DW,c=pale): # steps one sees, a slope one walks on
    n=int(abs(y1-y0)/.34);d=(z1-z0)/n;e=(y1-y0)/n
    for i in range(n): y=y0+e*(i+(1 if e<0 else 1));slab(0,y-1.2,z0+d*(i+.5),2*w,1.2,abs(d)+.06,vary(c,.9,1.05),L)
    with falling(z0,(y1-y0)/(z1-z0)): col((0,y0-.62,(z0+z1)/2),(2*w+.6,1.,z1-z0+.3))
def sconce(x,y,z,s): # on a wall at x, on the side of it that s points to
    beam((x,y-.7,z),(x+s*.62,y,z),.16,.16,iron,M);rod((x+s*.62,y-.12,z),(x+s*.62,y+.3,z),.2,bronze,M,.42,8);b.mark('warm',(x+s*.9,y+.9,z));b.mark('f70x110e',(x+s*.62,y+.22,z))
def chest_(x,z,a,y=0.): # a stone coffin and its lid, pushed a little aside
    with at((x,y,z),(0,a,0)):
        slab(0,0,0,1.9,.3,3.5,dust,L,True);slab(0,.3,0,1.5,1.,3.1,stone,S,True);slab(rng.choice((0,0,.35)),1.3,rng.choice((0,0,.3)),1.75,.26,3.35,pale,L,True,.94)
        slab(0,1.56,-.2,.6,.16,1.9,ash,L)
def shelf(x,z,s,y=0.): # a place in the wall for somebody
    for k in range(3):
        yy=y+.7+k*1.5;slab(x-s*.5,yy-.16,z,1.3,.16,2.5,ash,L);slab(x-s*.5,yy,z,1.2,1.15,2.3,soot,K)
        if rng.random()<.7: rod((x-s*.05,yy+.2,z-.9),(x-s*.05,yy+.2,z+.8),.2,bone,F,.13,6);rod((x-s*.02,yy+.26,z-1.05),(x-s*.02,yy+.26,z-.85),.16,bone,R,.13,6)
def rubble(x,z,r,n,s,y=0.,c=stone):
    for _ in range(n):
        a=rng.uniform(0,tau);d=r*sqrt(rng.random());q=s*rng.uniform(.3,1)
        with at((x+d*sin(a),y+q*.22,z+d*cos(a)),(rng.uniform(-25,25),rng.uniform(0,360),rng.uniform(-25,25))): box((0,0,0),(1.5*q,q,1.2*q),vary(c,.7,1.1),S if q>s*.6 else R,q>1.)
def pillar(x,z,h,r=1.5,c=stone,cap=True):
    slab(x,0,z,r*2.7,1.,r*2.7,slate,L,True);slab(x,1,z,r*2.3,.5,r*2.3,ash,L)
    sculpt([(x,1.5,z,r*1.15),(x,2.2,z,r),(x,h-2.,z,r*.94),(x,h-1.6,z,r*1.12)],c,S,8,phase=pi/8);col((x,h/2,z),(r*1.9,h,r*1.9))
    if cap: sculpt([(x,h-1.6,z,r*1.1),(x,h,z,r*1.9)],ash,L,8,phase=pi/8)
def sleeper(x,y,z,k,a,n): # one of the kings
    with at((x,y,z),(0,a,0),(k,k,k)):
        slab(0,0,0,16,2.4,15,ash,L,True,.94);slab(0,2.4,0,14.4,.9,13.6,ore,M);slab(0,3.3,0,14.8,2.3,14,pale,L,True,.95)
        with at((0,5.6,-.4)): effigy(b,('crown','hood','helm')[n%3],n,2 if k>.5 else 1)
# ---------------------------------------------------------------- the pieces. Each gives its doors [x, y, z, which way one goes out of it], its room [x0 x1 y0 y1 z0 z1] and ways through it
def core_(w=3.2): # what every house has: stone about the way down
    for u in pm: slab(u*(3.9+w/2),-6,8.5,w,15.,19,stone,S,True)
    slab(0,8.6,8.5,7.8+2*w,1.6,19,stone,S,True);slab(0,-6 if False else 2.,18.6,7.8+2*w,8.2,2.2,stone,S,True)
def shell_(t):
    if t in 'ae':
        for k in range(5):
            hw=17-2.4*k;y=2.3+2.35*k;z0=-1.+1.5*k;z1=33-2.3*k
            for u in pm: slab(u*(3.9+(hw-3.9)/2),-6,(z0+z1)/2,hw-3.9,y+6,z1-z0,[slate,dust,stone,stone,ash][k],S,k<4)
            slab(0,-6 if k<1 else 2.3+2.35*(k-1)-.1,(max(z0,17.5)+z1)/2,7.9,2.4 if k else 8.3,z1-max(z0,17.5),stone,S,True)
            for u in pm: slab(u*(3.9+(hw-3.9)/2),y,(z0+z1)/2,hw-3.9+.5,.35,z1-z0+.5,pale,L)
        slab(0,8.6,9,7.9,4.,17,stone,S,True) # over the way in
        if t=='e':
            with at((0,7.,25.5),(0,180,0),(.92,.92,.92)): effigy(b,'crown',5,2)
            col((0,20,25.5),(11,27,8));slab(0,6.2,25.5,15,1.2,11,ash,L,True,.95)
        return
    core_()
    if t=='b':
        R_=(21.,20.);hh=lambda x,z: 13.4*max(0.,1-(x/R_[0])**2-((z-14)/R_[1])**2)**.5+.35*sin(x*.9+z*.4)+.3*sin(z*1.1-x*.3)
        n=30;V_={}
        for i in range(n+1):
            for j in range(n+1):
                x=-R_[0]+2*R_[0]*i/n;z=.9+(33.4-.9)*j/n;V_[i,j]=(x,hh(x,z)-1.2,z)
        T=[t_ for i in range(n) for j in range(n) for t_ in ([V_[i,j],V_[i,j+1],V_[i+1,j+1]],[V_[i,j],V_[i+1,j+1],V_[i+1,j]])];b.tri(T,None,None,'lightmoss',hexc('8a9468'))
        for k in range(4): # the hill, and room left in it for the stair
            w,d=(36,32,26,17)[k],(30,27,23,16)[k]
            if k<3: [col((u*(3.8+(w/2-3.8)/2),1.2+k*2.6,15.5),(w/2-3.8,2.7,d)) for u in pm]
            else: col((0,9.9,15.5),(w,2.4,d))
        x=-19.
        while x<19.: # the face of it: great stones on end
            w=rng.uniform(1.9,2.9)
            if abs(x+w/2)>7.6: h=max(hh(x+w/2,1.2)+rng.uniform(-.2,1.4),1.6);b.rock((x+w/2,h*.42,.4),(w*.56,h*.66,1.25),R,hexc([stone,dust,ash][int(x*7)%3])*.95,2,rough=.18);col((x+w/2,h/2,.3),(w,h,2.2))
            x+=w*.94
        for u in pm: b.rock((u*5.9,4.,-1.1),(1.75,6.2,1.7),R,hexc(ash),2,rough=.14);col((u*5.9,4,-1.1),(3,11,3))
        b.rock((0,11.2,-1.1),(9.6,1.9,2.5),R,hexc(stone)*.98,2,rough=.12);col((0,11,-1),(18,3,4.4))
        for k in range(11): # and the ring about it
            a_=.62+(2*pi-1.24)*(k+.5)/11+pi;x,z=25*sin(a_),13+25*cos(a_);h=rng.uniform(5.,9.5);
            with at((x,0,z),(rng.uniform(-7,7),deg(a_)+rng.uniform(-12,12),rng.uniform(-6,6))): b.rock((0,h*.42,0),(rng.uniform(1.2,1.9),h*.6,.95),R,hexc([ash,dust,stone][k%3])*.95,2,rough=.16);b.colbox((0,h*.45,0),(2.6,h,1.5))
    if t=='c':
        n=28
        for i in range(n):
            a_=360*i/n
            with at((0,0,14),(0,a_,0)):
                if min(a_%360,360-a_%360)>180-15 : slab(0,8.9,15.,3.5,3.2,1.5,stone,S,True);continue
                slab(0,-3,15.,3.5,15.1,1.5,[stone,dust][i%2],S,True);slab(0,-3,15.3,3.7,4.4,1.9,slate,L)
                if i%2==0: slab(0,1.4,15.9,1.1,9.4,.8,pale,L);slab(0,10.8,15.95,1.6,.7,1.1,pale,L)
                else: lancet(0,5.4,15.85,1.,2.,.28,.4,pale,m=5);slab(0,3.2,15.6,2.,3.,.5,soot,L)
        sculpt([(0,11.9,14,16.9),(0,12.5,14,17.5),(0,13.2,14,17.5),(0,13.2,14,15.2),(0,15.4,14,15.),(0,15.9,14,15.6),(0,16.3,14,15.6)],pale,S,28);col((0,13.9,14),(26,4.6,26))
        sculpt([(0,16.3+13.5*sin(u),14,14.4*cos(u)**.9+.05) for u in np.linspace(0,1.5,9)],green,M,28,flute=.03);col((0,21,14),(18,9,18))
        for i in range(14): a_=2*pi*i/14;b.cyl((14.5*sin(a_),16.4,14+14.5*cos(a_)),(1.2*sin(a_),29.6,14+1.2*cos(a_)),.01,.01,M,gold,4,False) if False else None
        sculpt([(0,29.4,14,1.9),(0,30.4,14,1.1),(0,31.6,14,1.6),(0,32.8,14,.9),(0,36,14,.06)],gold,G,12)
    if t=='d':
        for k,(w,y0,y1,c_) in enumerate(((16.6,-4,3.2,slate),(15.6,3.2,10.4,stone))): slab(0,y0,10.5,w,y1-y0,21,c_,S) if y0>8 else [slab(u*(3.9+(w/2-3.9)/2),y0,10.,w/2-3.9,y1-y0,20,c_,S,True) for u in pm]
        poly([(-8.8,10.2),(8.8,10.2),(0,24.5)],9.5,20.6,slate,SH if 'SH' in globals() else L);col((0,13,9.5),(12,5.6,20));col((0,18,9.5),(5,5,20))
        for j in range(4):
            for u in pm:
                z=2.5+j*5.4;slab(u*9.3,-3,z,2.,12.,1.7,stone,S,True);slab(u*9.3,9,z,2.5,.6,2.2,pale,L);pin(u*9.3,9.6,z,.95,7.5,ash);beam((u*9.,8.4,z),(u*5.6,14.6,z),.7,.9,pale,L)
                lancet(u*8.,5.4,z+2.7,.01,.01,.01,.01,pale) if False else None
        rod((0,24.2,-.8),(0,25.,19.6),.35,pale,L,None,6);[pin(0,24.6,z,.5,2.6,pale) for z in np.arange(1.5,19,2.9)]
def front_(t):
    if t in 'ae':
        rib(-1.6,DW+.1,DS,DH+.1,1.6);rib(-2.2,DW+.9,DS+.3,DH+1.,1.,ash)
        poly([(-7.4,9.4),(7.4,9.4),(0,15.6)],-.6,2.6,dust,S);beam((-8,9.4,-1.6),(0,16.2,-1.6),1.,1.2,pale,L);beam((8,9.4,-1.6),(0,16.2,-1.6),1.,1.2,pale,L);slab(0,8.7,-1.,16,.9,3.4,pale,L);slab(0,6.4,.5,7.4,2.4,.6,stone,S) if False else None
        loop(0,11.8,-2.1,1.5,1.5,.45,.5,gold,G,16);rod((0,11.8,-2.),(0,11.8,-1.7),.8,ore,M,.8,12)
        return
    rib(-1.6,DW+.1,DS,DH+.1,1.6)
    if t=='b': return
    rib(-2.2,DW+.9,DS+.3,DH+1.,1.,ash)
    if t=='c':
        poly([(-8.4,10.),(8.4,10.),(0,14.6)],-3.6,4.6,dust,S);beam((-9,10.,-6.1),(0,15.,-6.1),.9,1.,pale,L);beam((9,10.,-6.1),(0,15.,-6.1),.9,1.,pale,L);slab(0,9.1,-3.6,17.6,1.,5.2,pale,L,True);loop(0,11.6,-6.3,1.1,1.1,.3,.4,gold,G,14)
        for u in pm: pillar(u*7.4,-5.2,9.1,.95,pale)
    if t=='d':
        poly([(-8.4,8.9),(8.4,8.9),(0,27.)],-.9,2.4,stone,S);beam((-9.2,9.,-1.9),(0,28.,-1.9),1.,1.3,pale,L);beam((9.2,9.,-1.9),(0,28.,-1.9),1.,1.3,pale,L);slab(0,8.7,-1.2,17.4,.8,3.,pale,L)
        loop(0,15.2,-2.3,3.,3.,.5,.6,pale,L,20);b.cyl((0,15.2,-2.05),(0,15.2,-1.9),2.7,2.7,'paint',hexc('9fd8ff'),20,True,emit=.62)
        for k in range(6): a_=pi*k/6;beam((-2.8*cos(a_),15.2-2.8*sin(a_),-2.3),(2.8*cos(a_),15.2+2.8*sin(a_),-2.3),.22,.3,pale,L)
        pin(0,27.6,-1.7,1.1,6.5,ash)
        for u in pm: slab(u*9.4,-2,-1.6,3.2,16,3.4,stone,S,True,.94);slab(u*9.4,14,-1.6,3.5,.7,3.7,pale,L);pin(u*9.4,14.7,-1.6,1.7,11,ash);[pin(u*9.4+e*1.35,14.7,-1.6+f*1.35,.45,4.,ash) for e in pm for f in pm]
def mouth(style='a'): # the house over the stair. a: steps and a gable, b: a barrow among standing stones, c: round, under a dome, d: a tall front with pinnacles, e: as a, and the king himself behind it
    shell_(style)
    with falling(2,-.6),at((0,0,2)):
        ln=30;vault(-1.4,ln+.05,m=6)
        for u in pm: slab(u*(DW+.5),-1.5,ln/2-.5,1.,DS+1.5,ln+1.,stone,S,True)
        for k in range(6): rib(1+k*5.4)
        col((0,DS+DH+.4,ln/2+1),(2*DW,.8,ln-2))
    stairs(2,0,32,-18);floor_(-DW-.4,DW+.4,31.8,36.4,-18)
    with at((0,-18,0)):
        vault(31.2,36.2);[slab(u*(DW+.5),-1,33.8,1.,DS+1,5.2,stone,S,True) for u in pm]
    for k,(w,y) in enumerate(((11,.10),(9.5,-.15),(8,.10))[:1]): slab(0,-3,-3.6,14,3.1,11.6,pale,L,True)
    for k in range(3): slab(0,-3-.34*k,-10-.55*k,14+1.2*k,3.1-.0*k-.0,1.2,ash,L,k==0)
    front_(style)
    for u in pm:
        slab(u*6.,-1,-1.4,2.4,10,2.4,stone,S,True);slab(u*6,-.1,-1.5,3.,1.2,3.,slate,L);slab(u*6.,8.1,-1.4,3.1,.9,3.1,pale,L)
        with at((u*9.6,0,-3.)):
            slab(0,-2,0,5,4.6,5,dust,S,True,.9);slab(0,2.6,0,4.8,.5,4.8,pale,L)
        sleeper(u*9.6,3.1,-3.,.235,180,3 if u>0 else 5);col((u*9.6,7,-3),(2.6,9,2))
        rod((u*4.7,0,-6.6),(u*4.7,1.9,-6.6),.28,iron,M,.24,8);rod((u*4.7,1.8,-6.6),(u*4.7,2.6,-6.6),.4,bronze,M,.9,10);b.mark('warm',(u*4.7,3.4,-6.6));b.mark('f130x210e',(u*4.7,2.45,-6.6))
    sconce(-DW,-3.2,13,1);sconce(DW,-12.,27,-1);rubble(13,-7,4,9,1.2);rubble(-14,-5,3,7,1.);rubble(0,30,2,5,.6,-18)
    return [[0,-18,36.2,0]],[-4.5,4.5,-20,-3,8,36.2],[[[0,.1,-9],[0,.1,0],[0,-.1,2.2],[0,-18,32.2],[0,-18,36]]]
def pass_():
    floor_(-DW-.4,DW+.4,0,16);vault(0,16)
    for u in pm:
        for z0,z1 in((0,3.3),(6.7,9.3),(12.7,16)): slab(u*(DW+.5),-1,(z0+z1)/2,1.,DS+1,z1-z0,stone,S)
        for z in(5,11): slab(u*(DW+1.7),-1,z,.6,DS+1,3.6,dust,S);slab(u*(DW+.8),4.9-.3,z,1.8,.4,3.6,ash,L);shelf(u*(DW+1.35),z,u);[slab(u*(DW+1.1),-1,z+e*1.6,1.3,DS+.8,.25,stone,S) for e in pm]
        col((u*(DW+.5),DS/2,8),(1.,DS+2,16))
    for z in(.5,8,15.5): rib(z)
    sconce(-DW,3.,8.9,1);sconce(DW,3.,1.6,-1);rubble(1,10,2.4,7,.55);chips(0,8,2.6,7,16,.3)
    col((0,DS+DH+.5,8),(2*DW,1,16));return [[0,0,16,0]],[-6,6,-2,9.5,0,16],[[[0,0,0],[0,0,16]]]
def steps_():
    floor_(-DW-.4,DW+.4,0,3.1);stairs(3,0,21,-10);floor_(-DW-.4,DW+.4,20.9,24,-10)
    for z0,z1,y in((0,3.2,0),(20.6,24,-10)):
        with at((0,y,0)): vault(z0,z1);[slab(u*(DW+.5),-1,(z0+z1)/2,1.,DS+1,z1-z0,stone,S,True) for u in pm]
    with falling(3,-10/18),at((0,0,3)):
        ln=18;vault(-.05,ln+.05);[slab(u*(DW+.5),-1.3,ln/2,1.,DS+1.3,ln+.1,stone,S,True) for u in pm];[rib(2+k*5.4) for k in range(4)];col((0,DS+DH+.5,ln/2),(2*DW,1,ln+1))
    rib(.5)
    with at((0,-10,0)): rib(23.5)
    sconce(DW,-1.6,10,-1);sconce(-DW,-6.9,19.6,1);rubble(-1,22,2,6,.5,-10)
    return [[0,-10,24,0]],[-5,5,-12,9.5,0,24],[[[0,0,0],[0,0,3],[0,-10,21.2],[0,-10,24]]]
def cross_(): # a room with four doors
    R_=8.;floor_(-R_,R_,0,2*R_)
    for d in range(4):
        with at((0,0,R_),(0,90*d,0)):
            holed(R_,12,-R_+.8,1.6,c=stone)
            for u in pm: pass
            P=prof(R_-.2,8.5,5.,5)
            for i in range(5): poly_=None
    for d in(45,135): # the ribs over it, from corner to corner
        with at((0,0,R_),(0,d,0)): lancet(0,6.5,0,9.4,6.6,.7,.8,pale,m=8)
    for sx in pm:
        for sz in pm: slab(sx*6.3,0,R_+sz*6.3,1.5,6.6,1.5,pale,L,True);slab(sx*6.3,6.4,R_+sz*6.3,2.,.5,2.,ash,L);sconce(sx*5.5,3.,R_+sz*6.3,-sx) if sx==sz else None
    for k in range(4): h=12+.55*k;w=R_-2*k;[slab(u*(w-1),h-.3,R_,2.2,.9,2*w,stone,S) for u in pm];[slab(0,h-.3,R_+u*(w-1),2*w,.9,2.2,stone,S) for u in pm]
    col((0,13,R_),(16,1,16));slab(0,.0,R_,6.4,.07,6.4,ash,L);slab(0,.07,R_,4.6,.05,4.6,dust,L);loop_=None
    with at((0,.13,R_),(90,0,0)): loop(0,0,0,2.2,2.2,.28,.1,ore,M,18);loop(0,0,0,1.2,1.2,.2,.1,gold,G,14)
    chips(0,R_,6,6,18,.35)
    return [[-R_,0,R_,-90],[0,0,2*R_,0],[R_,0,R_,90]],[-R_,R_,-2,15,0,2*R_],[[[0,0,0],[0,0,2*R_]],[[0,0,1],[0,0,R_],[-R_,0,R_]],[[0,0,1],[0,0,R_],[R_,0,R_]]]
def nave():
    W_=16.;LN=68.;H1=15.;H2=27.;floor_(-W_,W_,0,LN)
    for z,ny in((.8,0),(LN-.8,1)): holed(W_,H1+2,z);slab(0,H1+1.5,z,18.5,H2-H1,1.6,stone,S);loop(0,H1+6,z+(1.1 if ny==0 else -1.1),3.4,3.4,.6,.7,pale,L,16);[slab(0,H1+2.9,z,.0+.3,6.2,2.,ash,L) for _ in(0,)]
    for u in pm:
        with at((0,0,LN/2),(0,90*u,0)): # the long walls, and a door in the middle of each
            with at((0,0,0)): holed(LN/2,H1,-W_+.8)
            for k in range(-4,5):
                if k: x=k*7.5;slab(x,-.5,-W_+2.0,1.3,H1+.5,1.2,pale,L);(abs(k)>0) and [slab(x+3.7*1,1.2,-W_+1.7,3.,6.5,.3,soot,K) if abs(x+3.7)>5 and abs(x+3.7)<33 else None,lancet(x+3.7,7.5,-W_+1.8,1.7,2.4,.4,.5,ash,m=5) if abs(x+3.7)>5 and abs(x+3.7)<33 else None]
        for k in range(8): z=6.5+k*7.86;pillar(u*8.6,z,H1,1.35)
        for k in range(7):
            with at((u*8.6,H1,10.4+k*7.86),(0,90,0)): lancet(0,0,0,2.7,3.2,.9,1.7,pale,m=5)
        slab(u*8.6,H1+3.9,LN/2,1.9,6.3,LN,stone,S);slab(u*8.6,H1+4.3,LN/2,2.5,.5,LN,ash,L)
        slab(u*12.4,H1,LN/2,7.8,1.,LN,dust,S,True) # aisle roof
    with at((0,0,0)): vault(0,LN,8.,21.,6.6,.9,7)
    for k in range(9): rib(3.+k*7.86,8.05,21.,6.6,.9,pale,H1+3.9)
    col((0,28,LN/2),(18,1,LN))
    for u in pm: [sconce(u*(W_-1.9),4,17+34*k,-u) for k in(0,1)];chest_(u*12.3,24,0);chest_(u*12.3,44,180);chest_(u*12.3,11,0)
    slab(0,0,54,7,.5,7,ash,L,True);slab(0,.5,54,5.4,.5,5.4,pale,L,True);chest_(0,54,0,1.)
    with at((0,0,0)): rod((-3.4,0,49),(-3.4,1.6,49),.2,iron,M,.2);rod((3.4,0,49),(3.4,1.6,49),.2,iron,M,.2)
    for u in pm: rod((u*3.4,1.5,49),(u*3.4,2.1,49),.3,bronze,M,.62,8);b.mark('f90x140e',(u*3.4,2.,49))
    b.mark('fire',(0,3.4,49));slab(0,.0,30,5.2,.05,58,red,F);rubble(6,38,5,14,1.3);chips(0,LN/2,13,30,60,.45)
    for k in range(3): slab(u*0+[-5,5.3,-5][k],15.5,[18,33.5,50][k],.14,9,2.6,red,F)
    return [[-W_,0,LN/2,-90],[0,0,LN,0],[W_,0,LN/2,90]],[-W_,W_,-2,29,0,LN],[[[0,0,0],[0,0,46],[5,0,50],[5,0,58],[0,0,62],[0,0,LN]],[[0,0,2],[0,0,LN/2],[-W_,0,LN/2]],[[0,0,2],[0,0,LN/2],[W_,0,LN/2]]]
def well(): # down, round the wall of it
    R_=14.;D_=30.;n=20
    for i in range(n):
        a=360/n*i;u=180+a
        with at((0,0,R_),(0,u,0)):
            w=2*R_*math.tan(pi/n)+.3
            if i==0: holed(w*1.6,10,R_+.6);slab(0,-D_-1,R_+.6,w+.1,D_+.9,1.4,stone,S,True)
            elif i==n//2:
                with at((0,-D_,0)): holed(w*1.6,10,R_+.6)
                slab(0,-D_+9.9,R_+.6,w+.1,D_+.2,1.4,stone,S,True)
            elif i in(1,n-1): slab(0,-D_-1,R_+.6,w,D_+1,1.4,stone,S,True);slab((-1 if i==1 else 1)*-.9,0,R_+.6,w-1.2,10,1.4,stone,S,True)
            elif i in(n//2-1,n//2+1): slab((1 if i==n//2-1 else -1)*.9*-1,-D_-1,R_+.6,w-1.2,11,1.4,stone,S,True);slab(0,-D_+9.9,R_+.6,w,D_+.2,1.4,stone,S,True)
            else: slab(0,-D_-1,R_+.6,w,D_+11,1.4,vary(stone,.9,1.05),S,True)
            if i%2: slab(0,-D_,R_-.2,1.,D_+10,.7,pale,L)
            for y in(-20,-10): slab(0,y,R_-.05,w,.6,.5,ash,L)
    m=72 # one turn of stairs
    for i in range(m):
        a=180+14+332/m*(i+.5);y=-D_*(i+1)/m
        with at((0,0,R_),(0,a,0)): slab(0,y-1.2,R_-2.3,1.23*1.0,1.3,4.6,vary(pale,.9,1.05),L);(i%6==3) and slab(0,y,R_-4.4,.5,1.5,.5,ash,L,True)
    q=24
    for i in range(q):
        a0,a1=[rad(180+14+332/q*(i+e)) for e in(0,1)];r=R_-2.3;p0=(r*sin(a0),-D_*(i)/q,R_+r*cos(a0));p1=(r*sin(a1),-D_*(i+1)/q,R_+r*cos(a1));v=A(p1)-A(p0)
        with at((A(p0)+A(p1))/2,(-deg(math.atan2(v[1],math.hypot(v[0],v[2]))),deg(math.atan2(v[0],v[2])),0)): col((0,-.6,0),(4.9,1.2,float(np.linalg.norm(v))+.9))
    with at((0,0,R_),(0,180,0)): slab(0,-1.4,R_-2.3,7.6,1.4,5.2,pale,L,True);slab(0,0,R_-4.8,1.,1.2,.4,ash,L) if False else None
    floor_(-R_-.5,R_+.5,-.5,2*R_+.5,-D_)
    for k in range(4): sculpt([(0,10+k*1.5,R_,R_+.8-k*3.4),(0,11.5+k*1.5,R_,R_+.8-k*3.4-.2)],stone,S,20)
    col((0,16,R_),(30,1,30))
    with at((0,-D_,0)):
        loop_=0;slab(0,0,R_,7,.5,7,ash,L,True,.95);sculpt([(0,.5,R_,2.6),(0,1.3,R_,2.4),(0,1.3,R_,2.)],stone,S,10);rubble(3,R_-5,4,12,1.);sleeper(0,.8,R_,.30,0,2);col((0,6,R_),(3,12,3));[sconce(u*(R_-.3),3.6,R_+3,-u) for u in pm]
        for u in pm: sconce(u*3.9,4.2,2*R_+.2,0) if False else None
    sconce(-R_+.4,-9,R_-2,1);sconce(R_-.4,-20,R_+2,-1);b.mark('cool',(0,-4,R_));chips(0,R_,9,9,20,.4) if False else None
    w=[[0,0,0],[0,0,2.4]]+[[(R_-2.3)*sin(rad(180+14+332*i/16)),-D_*i/16,R_+(R_-2.3)*cos(rad(180+14+332*i/16))] for i in range(17)]+[[6,-D_,R_-3],[6.5,-D_,R_+4],[0,-D_,2*R_-3],[0,-D_,2*R_]]
    return [[0,-D_,2*R_,0]],[-R_-1.5,R_+1.5,-D_-2,17,0,2*R_],[w]
def boulder(x,y,z,w,h,d,c): # one bed of it: split off along flat faces, no two sides alike, the upper edge broken
    n=rng.randrange(6,9);o=rng.uniform(0,tau);f=[rng.uniform(.84,1.16) for _ in range(n)];T=[];C=[];lev=((-.5,.80),(-.34,1.),(.22,.97),(.5,.70));sh=[(rng.uniform(-.07,.07)*w,rng.uniform(-.07,.07)*d) for _ in lev];Q=[]
    for (t,k),(sx,sz) in zip(lev,sh): Q.append([A([x+sx+.5*w*k*f[i]*1.16*sin(o+tau*i/n),y+h*(t+(rng.uniform(-.07,.07) if abs(t)>.4 else 0)),z+sz+.5*d*k*f[i]*1.16*cos(o+tau*i/n)]) for i in range(n)])
    for j in range(3):
        for i in range(n): k=(i+1)%n;T+=[[Q[j][i],Q[j][k],Q[j+1][k]],[Q[j][i],Q[j+1][k],Q[j+1][i]]];e=c*rng.uniform(.82,1.12);C+=[[e]*3]*2
    for q,s in((0,-1),(3,1)):
        m=sum(Q[q])/n
        for i in range(n): k=(i+1)%n;T.append([m,Q[q][k],Q[q][i]] if s<0 else [m,Q[q][i],Q[q][k]]);C.append([c*(1.1 if s>0 else .7)]*3)
    b.tri(T,None,None,R,A(C))
def rock(x0,x1,y0,y1,z,face,n,m,d=6.,c=dust): # a wall nobody built: beds of it, each standing out as it likes. At z; the open side is where face points
    for j in range(m):
        h=(y1-y0)/m;off=rng.uniform(-1,1)
        for i in range(n):
            w=(x1-x0)/n;e=off+rng.uniform(-2.2,2.2)+1.4*sin(i*1.3+j*.9)
            boulder(x0+w*(i+.5+rng.uniform(-.2,.2)),y0+h*(j+.5),z-face*(d/2-e*.8),w*1.42,h*1.25,d*1.5,vary([dust,slate,dust,stone][j%4],.72,1.02))
def gulf(): # where the builders broke through into something older
    W_=27.;LN=78.;D_=24.;H_=24.
    for z,f in((0,1),(LN,-1)):
        holed(7.5,12,z+f*.8);col((0,-D_/2-.7,z+f*.8),(2*W_,D_-1.,1.6));slab(0,-D_-1,z+f*.8,15.4,D_,2.2,stone,S);col((0,-.5,z+f*.9),(7.,1.,2.4))
        for u in pm: col((u*(7.5+10),0,z+f*.8),(20,2*H_+6,1.6))
        rock(-W_-3,-7.,-D_-2,H_,z+f*2,f,3,6);rock(7.,W_+3,-D_-2,H_,z+f*2,f,3,6);rock(-8.5,8.5,11.5,H_,z+f*1.5,f,2,2)
        slab(0,-D_-1,z+f*5,15,D_+1,8,stone,S,True,1.);slab(0,-.05,z+f*5,15.6,.07,8.2,pale,L)
    for u in pm:
        with at((0,0,LN/2),(0,90*u,0)): rock(-LN/2,LN/2,-D_-2,H_,-W_,1,9,6);col((0,0,-W_-.4),(LN,2*H_+6,2.))
    for i in range(6):
        for k in range(9):
            with at((-22.5+9*i,H_+rng.uniform(-1,2.5)+3*abs(i-2.5)*-.5+2,4.3+8.7*k),(0,0,0)): boulder(0,rng.uniform(-.8,.8),0,13.5,rng.uniform(5,9),13,vary(dust,.6,.9))
    for _ in range(26): x,z=rng.uniform(-24,24),rng.uniform(5,LN-5);h=rng.uniform(2,9);sculpt([(x,H_+2,z,rng.uniform(.8,1.9)),(x+.2,H_-h*.5,z,.6),(x+.3,H_-h,z,.05)],dust,R,6)
    floor_(-W_-1,W_+1,-1,LN+1,-D_,0,dust)
    for u in(0,1,2): # the causeway stands on three piers
        z=22+17*u;sculpt([(0,-D_-1,z,4.2,3.2),(0,-D_+2,z,3.4,2.6),(0,-5.5,z,2.9,2.2),(0,-4.6,z,3.5,2.8)],stone,S,8,sq=.4,phase=pi/8);col((0,-D_/2-2,z),(5.6,D_-4,4.2))
    for u in range(4):
        with at((0,0,13.5+17*u),(0,90,0)): lancet(0,-8.2,0,7.2,5.4,1.5,4.6,ash,m=7)
    for k in range(23): # what is left of its road
        z=10+2.63*k;wl=3.3-max(0,sin(k*1.1+1))*1.3*rng.random();wr=3.3-max(0,sin(k*.8+4))*1.4*rng.random();slab((wr-wl)/2,-1.5,z,wl+wr,1.5,2.6,vary(pale,.86,1.04),L)
        for u,w in((-1,wl),(1,wr)):
            if w>3.1 and rng.random()<.8: slab(u*3.1,0,z,.6,rng.uniform(.5,1.15),2.5,ash,S,True)
    col((0,-.75,LN/2),(4.9,1.5,62))
    # out of the deep again: a stair along the wall, back to where one came in
    for u,z0,z1 in((-1,8.,44.),):
        n=70
        for i in range(n): slab(u*12.,-D_-1,z1-(z1-z0)*(i+.5)/n,5.,1+D_*(i+1)/n,(z1-z0)/n+.05,vary(stone,.85,1.02),L)
        with falling(z0,-D_/(z1-z0)): col((u*12,-.6,(z0+z1)/2),(5.,1.2,z1-z0+.4))
        slab(u*10.9,-D_-1,4.9,7.4,D_+1,6.2,stone,S,True);slab(u*11,-.05,4.9,7.2,.07,6.2,pale,L)
    # and across it, for whoever likes to jump: old piers to a ledge with a lamp on it
    for k in range(7):
        x=5.6+2.75*k;z=39+5.2*sin(k*.75);h=.2+.72*k;sculpt([(x,-D_-1,z,2.5),(x,-D_*.4,z,1.7),(x,h-.5,z,1.45),(x,h,z,1.35)],dust,R,7,phase=k);col((x,(h-D_)/2,z),(2.2,D_+h,2.2))
    slab(W_-2,4.4,39+5.2*sin(5.6),8,1.2,8,dust,R,True);b.mark('cool',(W_-3,7.,37.));
    for _ in range(9): x,z=rng.uniform(-22,22),rng.uniform(12,LN-12);rubble(x,z,5,5,2.6,-D_,dust)
    for u in pm: rod((u*5,0,8.4),(u*5,1.9,8.4),.28,iron,M,.24,8);rod((u*5,1.8,8.4),(u*5,2.6,8.4),.4,bronze,M,.9,10);b.mark('warm',(u*5,3.4,8.4));b.mark('f130x210e',(u*5,2.45,8.4))
    b.mark('glow',(-8,-D_+4,30));b.mark('glow',(10,-D_+4,56));b.mark('fire',(0,3,LN-9));rod((3.6,0,LN-8),(3.6,2,LN-8),.24,iron,M);rod((3.6,1.9,LN-8),(3.6,2.6,LN-8),.34,bronze,M,.8,8);b.mark('f110x180e',(3.6,2.5,LN-8))
    return [[0,0,LN,0]],[-W_-5,W_+5,-D_-2,H_+6,0,LN],[[[0,0,0],[0,0,LN/2],[0,0,LN]],[[-4,-D_,48.5],[-12,-D_,46.5],[-12,0,7.5],[-10,0,5],[0,0,4.5]]]
def dome(): # the one it was all for
    R_=30.;n=24;H_=20.
    for i in range(n):
        a=360/n*i;w=2*R_*math.tan(pi/n)+.3
        with at((0,0,R_),(0,180+a,0)):
            if i%6==0: holed(w/2+.1,H_,R_-.1 if False else R_-.8,1.6)
            else:
                slab(0,-1,R_-.1,w,H_+1,1.6,vary(stone,.94,1.03),S,True)
                lancet(0,8.5,R_-1.,2.5,3.3,.5,.6,pale,m=6)
                if i%2: slab(0,1.6,R_-1.,4.,6.9,.3,soot,K)
            with at((0,0,0),(0,180/n,0)): slab(0,0,R_-1.1,1.5,H_,1.5,pale,L);slab(0,0,R_-1.3,2.2,1.4,2.2,ash,L)
            slab(0,H_-.4,R_-1.,w+.3,1.2,2.6,ash,L);slab(0,H_*.62,R_-.9,w+.1,.5,1.2,ash,L)
    for j in range(7): # the shell, and the eye in the top of it
        a0,a1=rad(j*11.),rad((j+1)*11.);p=lambda a:(R_*cos(a)**.9,H_+.6+24*sin(a))
        (r0,y0),(r1,y1)=p(a0),p(a1)
        for i in range(n):
            q=[tau*(i+e)/n+pi/n for e in(0,1)];V=[A([r*sin(t),y,R_+r*cos(t)]) for r,y in((r0,y0),(r1,y1)) for t in q];c=hexc(stone)*rng.uniform(.86,1.)
            b.tri(A([[V[0],V[1],V[3]],[V[0],V[3],V[2]],[V[3],V[1],V[0]],[V[2],V[3],V[0]]]),None,None,S,A([[c]*3]*4))
            if i%2==0 and j<7: beam(V[0]*[1,1,1]-A([0,.3,0]),V[2]-A([0,.3,0]),1.,.9,pale,L)
    with at((0,H_+.4+24*sin(rad(77)),R_),(90,0,0)): loop(0,0,0,8.6,8.6,1.3,1.6,ash,L,24)
    rod((0,H_+27.5,R_),(0,H_+28,R_),9.6,'dfe9ff','paint',9.6,16,1.6) # daylight, or what does for it
    floor_(-R_-.5,R_+.5,-.5,2*R_+.5)
    for k,(r,c) in enumerate(((22,ash),(21.2,dust),(15,pale),(14.2,ash))): rod((0,-.02,R_),(0,.03+.03*k,R_),r,c,L,r,32)
    for k in range(3): rod((0,.0,R_),(0,.6*(k+1),R_),9.6-1.5*k,[slate,stone,pale][k],L,9.4-1.5*k,16);col((0,.3*(k+1),R_),(13.4-2.1*k,.6*(k+1),13.4-2.1*k))
    sleeper(0,1.8,R_,.82,180,6);col((0,15,R_),(7,28,6))
    for i in range(8):
        a=22.5+45*i;p=pt(a,18.4);x,z=p[0],p[2]+R_
        with at((x,0,z),(0,a+180,0)): slab(0,0,0,3.4,1.5,3.4,dust,S,True,.94);slab(0,1.5,0,3.6,.3,3.6,pale,L)
        sleeper(x,1.8,z,.20,a+180,i);col((x,5,z),(2.2,7,2.2))
        if i%2==0: q=pt(a,24);rod((q[0],0,q[2]+R_),(q[0],1.9,q[2]+R_),.28,iron,M,.24,8);rod((q[0],1.8,q[2]+R_),(q[0],2.6,q[2]+R_),.4,bronze,M,.9,10);b.mark('warm',(q[0],3.6,q[2]+R_));b.mark('f130x210e',(q[0],2.45,q[2]+R_))
    for k in range(18): # a way up, for whoever sees it: stones that stand out from the wall, to the ledge under the shell
        a=199+k*7.2;y=1.1+k*1.08;h=1.
        with at((0,0,R_),(0,a,0)): slab(0,y-h,R_-2.4,2.3,h,2.9,ash,S,True)
    for i in range(n):
        with at((0,0,R_),(0,180+360/n*i,0)): col((0,H_+.3,R_-1.5),(8.2,1.,2.8))
    b.mark('cool',(0,24,R_-6));b.mark('beacon',(0,9,R_-9));rubble(21.5,19.5,3,9,1.2);chips(0,R_,24,24,50,.5)
    return [[-R_,0,R_,-90],[0,0,2*R_,0],[R_,0,R_,90]],[-R_-1,R_+1,-2,H_+29,0,2*R_],[[[0,0,0],[0,0,15.6],[9.9,0,20.1],[13.8,0,30],[9.9,0,39.9],[0,0,44.4],[0,0,2*R_]]]
def ossuary(): # a dead end, and the dead in it
    W_=13.;LN=24.;H_=8.6;floor_(-W_,W_,0,LN);holed(W_,H_+1,.8)
    slab(0,-1,LN-.1,2*W_,H_+2,1.4,stone,S,True)
    for u in pm: slab(u*(W_-.1),-1,LN/2,1.4,H_+2,LN,stone,S,True);[shelf(u*(W_-.2),z,u) or slab(u*(W_-1),5.,z,1.,.3,2.9,pale,L) for z in(4.4,8.,11.6,15.2,18.8,22.2)]
    for x in(-4.4,4.4):
        for z in(6.,12.,18.): pillar(x,z,6.4,.8,stone)
        with at((x,0,0)): slab(0,6.2,LN/2,1.5,1.,LN,pale,L)
    for z in(6,12,18): slab(0,6.2,z,2*W_,.9,1.2,pale,L)
    slab(0,7.,LN/2,2*W_,1.4,LN,dust,S,True)
    for x in(-8.4,0,8.4):
        for z in(9.,15.,21.):
            if rng.random()<.86: chest_(x,z,rng.uniform(-3,3))
    [sconce(u*(W_-1.9),3.2,13.4,-u) if False else None for u in pm];sconce(-4.4+.8,3.,12,1);sconce(4.4-.8,3.,18,-1);rubble(6,5,3,10,.7);chips(0,13,11,10,24,.3)
    return [],[-W_-1,W_+1,-2,9,0,LN],[[[0,0,0],[0,0,5.5]]]
def shrine(): # a small round room, and one thing in it
    R_=9.;n=12;floor_(-R_-.5,R_+.5,-.3,2*R_+.5)
    for i in range(n):
        w=2*R_*math.tan(pi/n)+.25
        with at((0,0,R_),(0,180+30*i,0)):
            if i==0: holed(w/2+1.9,9,R_-.8)
            elif i in(1,n-1): slab((1 if i==1 else -1)*1.1,-1,R_,w-1.,10,1.4,stone,S,True)
            else: slab(0,-1,R_,w,10,1.4,stone,S,True);lancet(0,4.4,R_-.8,1.5,2.,.35,.4,pale,m=5);slab(0,.9,R_-.75,2.4,3.6,.15,soot,K)
            with at((0,0,0),(0,15,0)): slab(0,0,R_-.7,.7,9,.8,pale,L)
    for k in range(5): sculpt([(0,8.8+1.3*k,R_,R_+.6-k*1.9),(0,10.2+1.3*k,R_,R_+.5-k*1.9)],stone,S,12,phase=pi/12)
    for k in range(3): rod((0,0,R_),(0,.35*(k+1),R_),4.4-1.*k,[dust,ash,pale][k],L,4.3-1.*k,12);col((0,.17*(k+1),R_),(6.2-1.4*k,.35*(k+1),6.2-1.4*k))
    b.mark('cool',(0,4.6,R_));chips(0,R_,6,6,14,.3);return [],[-R_-1,R_+1,-2,16,0,2*R_],[[[0,0,0],[0,0,3.6]]]
def plug(): # a door that was walled up, and somebody set before it
    slab(0,-.6,.9,2*DW+.6,DS+DH+.8,1.2,dust,S,True);lancet(0,DS-.6,.2,DW-.9,DH-.4,.4,.5,pale,m=6);slab(0,0,-.1,2.6,1.1,1.8,ash,L,True)
    sleeper(0,1.1,-.1,.15,180,4);return [],[-3,3,-1,9,0,1.5],[]
KIT=dict(mouth=mouth,**{'mouth_'+t:(lambda t=t: mouth(t)) for t in 'bcde'},**{'pass':pass_},steps=steps_,cross=cross_,nave=nave,well=well,gulf=gulf,dome=dome,ossuary=ossuary,shrine=shrine,plug=plug)
site='choir';walk=[];cameras={};F_=os.path.join(HERE,'.tombkit')
os.makedirs(F_,exist_ok=True)
for i,(n_,fn) in enumerate(KIT.items()):
    if ONLY and n_ not in ONLY: continue
    b=B(911+i+(200 if '_' in n_ else -4 if i>4 else 0));far=False;rng=random.Random(i+70-(4 if i>4 else 0));o,r,w=fn();b.crisp()
    for d in b.k['s']: d['c'][...,:3]=d['c'][...,:3]*.86+.05
    V=np.concatenate([d['p'] for d in b.k['s']]).reshape(-1,3);print('OUT',n_,count(b.k),len(b.col),V.min(0).round(1),V.max(0).round(1),len(b.anchor),flush=True);json.dump(dict(doors=o,room=r,ways=w),open(f'{F_}/{n_}.json','w'));b.save('uc_'+n_,2.6,14,ground=False)

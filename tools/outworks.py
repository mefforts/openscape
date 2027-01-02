"""What lay about the thirty-two great ruins when they were still whole: the kings along the way, the curtain walls, halls, gates, chains and engines of the siege, in the same stone and by the same hand (tools/great3.py).
blender -b --factory-startup --python outworks.py -- [names]      Output: ow_*.glb. Where they stand: tools/precincts.py"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
exec(open(os.path.join(HERE,'great3.py'),encoding='utf8').read().split('\ndef build():')[0].replace("H=os.path.dirname(os.path.abspath(__file__))","H=HERE"))
from effigy import effigy,headpiece
ONLY=[a for a in args if not a.startswith('--')]
def rough(x,y,z,w,h,d,c=stone,l=S,C=False,j=.05): # one dressed block, a little out of true
    with at((x,y+h/2,z),(rng.uniform(-1,1)*j*12,rng.uniform(-1,1)*j*12,rng.uniform(-1,1)*j*12)): box((0,0,0),(w*.985,h*.985,d*.985),vary(c),l,C)
def masonry(x0,x1,z,top,ch=2.6,bl=5.2,d=3.4,c=stone,face=1,batter=0.): # a wall of courses whose top is broken: top(x) says how high it stands there
    n=max(int(round((x1-x0)/bl)),1);w=(x1-x0)/n;k=0
    while k*ch<60:
        any_=False
        for i in range(-1,n+1):
            a=x0+(i+(.5 if k%2 else 0))*w;e=a+w;a=max(a,x0);e=min(e,x1)
            if e-a<.4: continue
            h=top((a+e)/2)
            if k*ch+ch*.45>h: continue
            any_=True;loose=h-k*ch<ch*1.6
            rough((a+e)/2,k*ch,z-face*batter*k,e-a,ch,d*rng.uniform(.92,1.1),ash if k%5==4 else c,S,False,.16 if loose else .025)
        if not any_ and k: break
        k+=1
def crumble(seed,lo,hi,f=.11): # a broken skyline
    r=random.Random(seed);q=[r.uniform(0,6.28) for _ in range(4)]
    return lambda x: lo+(hi-lo)*max(0.,min(1.,.5+.55*sin(x*f+q[0])+.28*sin(x*f*2.7+q[1])+.12*sin(x*f*7.1+q[2])))
def colwall(x0,x1,z,d,top,n=6):
    w=(x1-x0)/n
    for i in range(n):
        x=x0+(i+.5)*w;h=min(top(x-w*.4),top(x),top(x+w*.4))
        if h>1: col((x,h/2-3,z),(w,h+6,d))
def heap(x,z,w,d,n,s,c=stone): # what has come down
    for _ in range(n):
        a=rng.gauss(0,.42)*w+x;u=rng.gauss(0,.42)*d+z;r=s*rng.uniform(.35,1);e=max(0,1-math.hypot((a-x)/w,(u-z)/d))
        with at((a,r*.18+e*s*.55,u),(rng.uniform(-28,28),rng.uniform(0,360),rng.uniform(-28,28))): box((0,0,0),(1.7*r,r,1.25*r),vary(c,.6,1.12),S if r>s*.6 else R,r>s*.55)
def mound(x,z,r,h,c=dust,n=10):
    sculpt([(x,-6,z,r*1.06),(x,0,z,r*.98),(x,h*.55,z,r*.68),(x,h*.9,z,r*.34),(x,h,z,r*.12)],c,R,n,hues=[dust,dust,'8d8269','968a70','9c9076'])
head_='crown'
def crowned(h):
    global head_
    head_=h;king_();head_='crown'
def king_():
    slab(0,-5,0,17,8,17,slate,S,True);slab(0,3,0,15,5.5,15,dust,S,True,.94);slab(0,8.5,0,16,1.5,16,pale,L,True)
    if not far:
        for d in range(4):
            with yaw(90*d):
                lancet(0,3.6,7.4,2.6,3.6,.5,.6,pale);slab(0,3.5,7.2,4.6,4.2,.5,soot,K)
                for u in pm: pin(7.3*u,10,7.3,.9,3.2,ash)
        heap(0,11,9,3,16,1.4)
    with at((0,10,0),k=(1.18,1.18,1.18)): slab(0,0,0,13.4,2.6,13,dust,S,not far,.94);slab(0,2.6,0,12.2,1.,11.8,ore,M)
    with at((0,14.2,-.4),k=(1.24,1.24,1.24)): effigy(b,head_,3,0 if far else 1)
    if far:
        for u in pm: pin(7.3*u,10,7.3,.9,3.2,ash)
    col((0,26,0),(11,32,8))
def fallen(): # one of them, face down across the way in three pieces
    with at((-13,4.6,0),(84,8,90),(1.24,1.24,1.24)): 
        with at((0,-17,0)): effigy(b,'none',5,0 if far else 1)
    with at((13,3.4,5),(-52,38,14),(1.9,1.9,1.9)):
        with at((0,-26,0)): headpiece(b,'crown',5,0 if far else 1)
    slab(18,-3,-6,13,6.5,13,slate,S,True);slab(18,3.5,-6,14,1.2,14,pale,L,True)
    for u in pm: rod((18+2.6*u,4.6,-6),(18+2.4*u,8+2*u,-6.3),1.9,ash,R,1.7)
    col((-6,2.2,0),(26,5,9));col((13,3,4),(7,6,7))
    if not far: heap(2,0,18,9,34,2.1);chips(0,0,22,11,40,1.2)
def helm_(): # a great helm, on its side, grown into the hill
    with at((0,4.5,0),(-17,24,23)):
        sculpt([(0,-8,0,7.4,8.2),(0,-4,0,7.9,8.8),(0,1,0,8.,9.),(0,5,0,7.4,8.3),(0,8.4,0,5,5.8),(0,10.2,0,1.6,2.)],steel,M,16,hues=[rust,iron,steel,steel,steel,iron])
        for s in pm: slab(s*2.5,.5,7.9,3.9,1.,2.,soot,K)
        slab(0,-7,8.7,1.5,15,1.3,bronze,M);slab(0,1.7,7.9,9.6,.8,2.1,bronze,M);slab(0,-.5,7.9,9.6,.7,2.1,bronze,M)
        if not far:
            for s in pm:
                for k in range(5):
                    for j in range(2): slab(s*(1.8+1.3*j),-6.4+k*1.1,8.45-.35*j,.4,.7,.5,soot,K)
                for k in range(8): rod((s*(.9+k*.75),2.4,8.9-.09*k*k),(s*(.9+k*.75),2.4,9.3-.09*k*k),.17,ore,M,.1)
            for k in range(7): a=rad(-60+k*30);slab(0,8+2.2*cos(a),7*sin(a)*.8,1.,2.8,2.2,bronze,M)
        for s in pm: pipe([(s*6.5,4,0,1.5),(s*11,6,-.5,1.3),(s*13.4,10.5,-1,.85),(s*13,15,-1.2,.15)],bone if not far else pale,R,8)
    col((0,4,0),(15,11,15));mound(-5,-7,11,4.6)
    if not far: heap(3,6,13,6,22,1.6);chips(0,4,14,10,30,.8)
def pier(x,z,h,c=stone,broken=True):
    rows=[(x,-5,z,2.6),(x,.6,z,2.6),(x,1.2,z,2.05),(x,h*.62,z,1.9),(x,h*.63,z,2.3),(x,h*.655,z,1.9),(x,h,z,1.85)];sculpt(rows,c,S,8,phase=pi/8,rift=.9 if broken else 0)
    if not far:
        for d in range(45,405,90): p=(x+2.1*sin(rad(d)),z+2.1*cos(rad(d)));rod((p[0],0,p[1]),(p[0],h-.4,p[1]),.62,ash,L,.55,6)
    col((x,h/2-2,z),(4.2,h+4,4.2))
def hall(): # a nave without a roof
    L_=[30,31,31,12,30,31,7];R_=[31,30,8,17,31,31,31];N=7;P=12.
    for s,hs_ in((-1,L_),(1,R_)):
        for k in range(N): pier(s*10,-36+k*P,hs_[k],stone,hs_[k]<29)
        for k in range(N-1):
            if min(hs_[k],hs_[k+1])>25:
                with at((s*10,20,-30+k*P),(0,90,0)): lancet(0,0,0,4.9,7.,1.5,2.4,ash,m=3 if far else 6)
                slab(s*10,28.4,-30+k*P,3.,3.,P,dust,S)
                if not far: lancet_=[slab(s*10,31.4,-34.5+k*P+3*j,1.5,rng.uniform(.6,2.4),1.6,vary(pale),L) for j in range(4)]
        t=crumble(5 if s>0 else 9,3,18,.13)
        with at((s*19,0,-3),(0,90,0)):
            if far: [slab(-36+12*i,-3,0,12,t(-36+12*i)+3,2.6,dust) for i in range(7)]
            else: masonry(-42,42,0,t,2.4,4.6,2.6,dust);colwall(-42,42,0,2.6,t,9)
        for k in range(0,N):
            h=t((-36+k*P+3)*-1)+2;slab(s*21.2,-4,-36+k*P,2.6,h+4,3.,ash,L,True,.72)
    # the far wall, and the eye in it
    t=lambda x: 42-abs(x)*.62-(6 if x>9 else 0)
    if far: poly([(-20,-3),(20,-3),(20,17),(9,30),(0,42),(-20,29)],-44,2.4,stone,S)
    else:
        for s in pm: masonry(s*14-6,s*14+6,-44,lambda x:min(t(x),60),2.5,4,3,stone)
        masonry(-8,8,-44,lambda x:13.,2.5,4,3,stone)
    loop(0,24,-44,8.8,8.8,2.6,3.4,ash,S,12 if far else 20)
    for d in range(0,180,30):
        with at((0,24,-44),(0,0,d)): slab(0,-8,0,.75,16,1.,pale,L)
    loop(0,24,-44,3.2,3.2,.9,1.3,ore,M,10)
    for s in pm: col((s*14,14,-44),(13,32,3.4))
    col((0,5,-44),(16,16,3.4))
    slab(0,-.9,-4,19,1.05,84,slate,L,True);slab(0,.1,-36,15,.9,12,ash,L,True);slab(0,1,-38,7,1.5,3.4,pale,L,True)
    if not far:
        for k in range(34): slab(rng.uniform(-8.4,8.4),.06,rng.uniform(-28,36),rng.uniform(2.4,4.6),.16,rng.uniform(2.2,4),vary(ash,.72,1.1),L)
        heap(-9,2,6,8,26,2.1);heap(11,-14,6,7,24,2.1);heap(0,38,16,4,20,1.6);chips(0,0,18,38,60,1.1)
        b.mark('warm',(0,3.6,-38));b.mark('f130x200e',(0,3.1,-38))
        rod((0,2.5,-38),(0,3.3,-38),.55,bronze,M,.8,10)
def keep(): # a tower, with the half of it that looked at the enemy gone
    R_=10.5;H_=[44,45,43,40,31,19,11,9,14,24,36,42]
    for i in range(12):
        with yaw(30*i):
            h=H_[i]
            if far: slab(0,-5,R_,5.9,h+5,3.4,stone);continue
            k=0
            while k*2.5<h-.8:
                n=2 if k%2 else 1
                for j in range(n): rough((j-(n-1)/2)*5.7/n,k*2.5,R_,5.7/n,2.5,3.5*rng.uniform(.93,1.08),ash if k%6==5 else stone,S,False,.14 if h-k*2.5<4 else .02)
                k+=1
            col((0,h/2-3,R_),(5.8,h+6,3.5))
            if h>39 and i%2==0: slab(0,h-.3,R_+.6,3.2,2.6,2.4,pale,S)
            if h>34: slab(0,h-5,R_+1.,6.1,1.,4.6,dust,L)
            if h>30 and i%3==0: slab(0,20,R_+1.5,1.,5,.9,soot,K)
    for y,keepf in((14,range(10)),(28,(0,1,2,3,11,10))): # what is left of the floors
        for i in keepf:
            with yaw(30*i): slab(0,y,R_-4.1,4.6,.8,5.6,dust,W if y>20 else L,True)
    for k in range(56): # the stair goes up the inside
        a=rad(k*9.5+150);rr=7.9;y=k*.5
        if y<27.9:
            with at((rr*sin(a),y-.5,rr*cos(a)),(0,k*9.5+150,0)): box((0,.25,0),(1.9,.62,2.5),vary(ash),L,True)
    if not far: heap(4,-13,10,7,42,2.5);heap(0,0,6,6,12,1.5);chips(0,-10,16,12,40,1.1)
    else: mound(4,-13,9,4,stone,8)
    b.mark('cool',(0,29.6,6))
def wall_(kind=0):
    t=crumble(3+kind*4,9 if not kind else 1.,19 if not kind else 9.5,.075);X=30
    if kind: g=t;t=lambda x: g(x)*(.25 if abs(x-4)<9 else 1)
    if far:
        for i in range(10): x=-27+6*i;slab(x,-6,0,6,t(x)+6,6.6,stone)
    else:
        for s in pm: masonry(-X,X,s*2.1,t,2.6,5.2,2.6,stone,s,.04)
        for i in range(20): x=-28.5+3*i;slab(x,-4,0,3,max(t(x)-2.2,1)+4,2.4,slate,R)
        for i in range(20):
            x=-28.5+3*i;h=t(x)
            if h>15.5: slab(x,h-.3,0,3.05,.7,5.6,ash,L);rng.random()<.8 and slab(x,h+.4,2.5,1.7,1.9,1.3,pale,S)
        for x in(-22,-7,8,23):
            h=min(t(x),t(x-2),t(x+2));slab(x,-5,4.6,3.6,h*.86+5,3.6,dust,L,True,.66);slab(x,h*.5,4.9,4,.8,3.9,ash,L)
        heap(4,-2 if kind else 6,13,8,46 if kind else 18,2.3);chips(0,3,28,8,46,1.)
        colwall(-X,X,0,7,t,15)
def gatehouse():
    for s in pm:
        with at((s*16.5,0,0)):
            H=[42,30][s>0]
            if far: slab(0,-5,0,15,H+5,17,stone);slab(0,H-4,0,17,3,19,ash)
            else:
                t=crumble(7+s,H-7,H+1,.5)
                for d in range(4):
                    with yaw(90*d): masonry(-7.5,7.5,7 if d%2==0 else 6.4,lambda x:t(x+d*9),2.6,3.8,2.4,stone,1,.03)
                slab(0,-4,0,11,H*.8+4,11,slate,R);col((0,H/2-3,0),(15.5,H+4,16.5))
                for d in range(4):
                    with yaw(90*d): slab(0,H*.62,8.6,2.,6,.7,soot,K);lancet(0,H*.62+3,8.9,1.6,3.2,.7,.9,pale,m=4)
                for k in range(9): a=-6.4+1.6*k;slab(a,t(a)-1.,8.1,1.15,2.,1.6,pale,S)
    slab(0,24,0,19,8,11,stone,S,True);slab(0,31.8,0,21,1.3,13,ash,L,True)
    lancet(0,11,0,9.4,13.6,2.6,11.6,ash,m=4 if far else 8);lancet(0,11,5.6,10.4,14.4,1.2,1.6,pale,m=4 if far else 8)
    for s in pm: slab(s*8.9,-4,0,2.6,15.4,11.6,ash,L)
    if not far:
        for k in range(8): slab(-8.6+2.45*k,33,5.4,1.5,2.2+(k*7%3)*.5,1.5,vary(pale),S)
        for k in range(5): rod((-6+3*k,15.5+abs(k-2)*-1.2+3,0),(-6+3*k,9.4+2.4*((k*5)%3),0),.34,iron,M,.2,6) # teeth
        for k in range(4): slab(0,17+k*2.2,0,12.5-k*2.6,.5,.5,iron,M)
        heap(18,12,9,5,26,2.1);chips(0,8,24,8,40,1.);slab(0,-.7,0,14,.9,22,slate,L,True)
        for s in pm: slab(s*12.2,18,8.9,3.6,12,.24,red,F);beam((s*10.2,30,9),(s*14.2,30,9),.4,.4,bronze,M);b.mark('warm',(s*9,8,8.6));b.mark('f100x160e',(s*9,7.2,8.2));rod((s*9,6,8.2),(s*9,7.4,8.2),.3,iron,M,.7,8)
def links(): # three of a chain, where they came down
    with at((-15,4.5,0),(76,20,0),1.25): loop(0,0,0,10,10,5,5,rust,R,10 if far else 20,7.5)
    with at((8,7.5,3),(12,-58,14),1.25): loop(0,0,0,10,10,5,5,ore,R,10 if far else 20,7.5)
    with at((31,1.5,-3),(81,64,0),1.25): loop(0,0,0,10,10,5,5,rust,R,10 if far else 20,7.5)
    for p,s in(((-25,4,4),(8,9,26)),((-5,4,-4),(8,9,26)),((8,24,3),(14,10,12)),((31,2,6),(28,7,8)),((31,2,-13),(28,7,8))): col(p,s)
    mound(6,1,12,5)
    if not far: heap(0,2,26,10,44,1.9,dust);chips(0,0,34,14,50,.9)
def pylon(): # a splinter of the thing that is held down
    with at((0,-3,0),(6,20,9)):
        sculpt([(0,0,0,5.4),(0,9,0,6.4),(0,31,0,4.3),(0,43,0,.35)],dark,K,5,phase=.4)
        if not far:
            for d in range(5):
                with yaw(d*72+54): [poly([(u*.5-.9,y),(u*.5+.9,y+.5),(u*.5+.2,y+1.7),(u*.5-1.1,y+1.2)],4.5-abs(y-12)*.045,.5,ore,'paint',1.5) for y,u in[(7+4*k,(k*7)%5-2) for k in range(6)]]
    for k in range(9 if not far else 5):
        a=k*40+10;h=rng.uniform(5,14)
        with at(pt(a,rng.uniform(8,12),-2),(rng.uniform(-8,8),a,rng.uniform(0,1))):
            with at((0,0,0),(28,0,0)): sculpt([(0,0,0,1.9),(0,h*.3,0,2.3),(0,h,0,.15)],dark,K,5)
    col((0,16,0),(8,38,8));b.mark('fel' if False else 'cool',(0,7,8))
    if not far: heap(0,0,15,15,36,1.6,slate);chips(0,0,17,17,40,.9,slate)
def columns():
    H_=[26,26,9,26,15,26];J_=[26,17,26,26,4,26]
    for s,hs_ in((-1,H_),(1,J_)):
        for k,h in enumerate(hs_):
            x=-35+14*k;z=s*11;slab(x,-4,z,6,5,6,slate,L,True);slab(x,1,z,5,.8,5,ash,L)
            sculpt([(x,1.6,z,2.25),(x,2.5,z,1.95),(x,h*.5+1,z,1.9),(x,h,z,1.7)],pale if k%3 else stone,S,8 if far else 16,flute=.09,rift=.8 if h<25 else 0);col((x,h/2,z),(3.8,h,3.8))
            if h>25: sculpt([(x,h,z,1.8),(x,h+1.6,z,3.1)],ash,L,8,phase=pi/8);slab(x,h+1.6,z,6.2,1.1,6.2,pale,L)
        for k in range(5):
            if min(hs_[k],hs_[k+1])>25:
                x=-28+14*k;slab(x,28.7,s*11,14,3.1,4.4,stone,S);slab(x,31.8,s*11,14.2,1.,5.4,ash,L)
                if not far: [slab(x-5.5+2.75*j,29.4,s*13.3,1.1,1.8,.4,ore if j%2 else dust,M if j%2 else L) for j in range(5)]
    for k in range(5): # one that fell, in its drums
        with at((-8+5.4*k,1.7,1.5*sin(k*2)),(90+rng.uniform(-9,9),78+rng.uniform(-9,9),0)): sculpt([(0,-2.3,0,1.9),(0,2.3,0,1.85)],pale,S,8 if far else 16,flute=.09)
        col((-8+5.4*k,1.6,1.5*sin(k*2)),(4.6,3.2,3.8))
    slab(0,-3,0,82,3.5,30,slate,L,True);slab(0,-3,0,88,2.9,36,dust,L,True);slab(0,-3.4,0,94,2.5,42,slate,L,True)
    if not far:
        for k in range(70): slab(rng.uniform(-38,38),.42,rng.uniform(-13,13),rng.uniform(3,5),.2,rng.uniform(3,5),vary(ash,.74,1.1),L)
        heap(14,-9,8,6,24,1.8);heap(-28,9,8,6,20,1.8);chips(0,0,42,18,70,.9)
def crypt(): # somebody of consequence. The door is down in it
    for k in range(5): slab(0,-5,0,40-5.4*k,6+2.1*k,34-4.6*k,[slate,dust,stone,stone,ash][k],S,True,.985)
    slab(0,11.2,-2,15,10,13,stone,S,True);slab(0,21,-2,17.4,1.5,15.4,ash,L)
    poly([(-9,22.4),(9,22.4),(0,29)],-2,14,dust,S);beam((-9.5,22.4,5.6),(0,29.6,5.6),1.3,1.6,pale,L);beam((9.5,22.4,5.6),(0,29.6,5.6),1.3,1.6,pale,L)
    for s in pm:
        for z in(6.6,): sculpt([(s*6.2,11,z,1.3),(s*6.2,12,z,1.),(s*6.2,20,z,.9),(s*6.2,21,z,1.5)],pale,S,8 if far else 12,flute=.08)
        slab(s*12,-4,13.5,5,11,8,dust,S,True);pin(s*12,7,15,1.9,5.5,ash);slab(s*12,6.6,15,4.4,.7,4.4,pale,L)
    slab(0,0,14.6,10,8.2,7,ash,S);slab(0,-.2,17.6,6.2,7.4,1.5,soot,K);lancet(0,4.4,18.5,3.6,5.2,1.1,1.2,pale,m=4 if far else 7)
    for s in pm: slab(s*3.9,-3,18.3,1.3,8.4,1.4,pale,L);col((s*3.6,3,17),(3,9,6))
    if not far:
        for k in range(7): slab(0,-.2-.0*k,19.6+k*1.15,8.4+k*.5,.36+(.5 if k==0 else 0),1.15,vary(ash),L)
        for s in pm:
            for k in range(3): slab(s*(1.1+.0*k),.4+2*k,18.5,1.9,1.8,.25,green,M)
            b.mark('warm',(s*5.9,3.7,20.6));b.mark('f90x150e',(s*5.9,3.3,20.4));rod((s*5.9,0,20.4),(s*5.9,2.8,20.4),.24,iron,M,.24,8);rod((s*5.9,2.7,20.4),(s*5.9,3.4,20.4),.34,bronze,M,.7,8)
        loop(0,25.2,5.3,1.5,1.5,.5,.5,gold,G,12);heap(-15,17,6,5,20,1.3);chips(0,18,18,8,40,.7)
def arches(): # a bridge that was let go
    for k,(x,h) in enumerate(((-42,37),(-14,38),(14,37),(42,22))):
        rows=[(x,-8,0,4.8,7),(x,3,0,4.3,6.4),(x,4,0,3.7,5.8),(x,h*.68,0,3.5,5.5),(x,h*.69,0,4.1,6.1),(x,h*.72,0,3.5,5.5),(x,h,0,3.4,5.4)];sculpt(rows,stone,S,8,sq=.35,phase=pi/8,hues=[slate,dust,stone,stone,ash,stone,stone],rift=1. if k==3 else 0);col((x,h/2-3,0),(7.4,h+6,11.4))
    for k in range(2):
        x=-28+28*k
        for z in((-4,4) if not far else (0,)):
            with at((0,0,z)): lancet(x,26,0,10.8,9.6,1.9,2.6 if not far else 10,ash,m=4 if far else 8)
        for u in pm: slab(x+u*8.2,32.5,0,9,6,8.4,stone,S,False)
        slab(x,37.4,0,28.4,2.2,12,dust,S,True);slab(x,39.6,0,28.4,.6,13,ash,L,True)
    lancet(28,26,0,10.8,9.6,1.9,9.6,ash,m=4 if far else 8,cut=.56);slab(20,37.4,0,11,2.2,12,dust,S,True)
    if not far:
        for k in range(38): x=-56+2.4*k+27*.0;(x<24 and rng.random()<.78) and [slab(x,40.2,s*5.9,1.5,1.7,1.1,vary(pale),S) for s in pm]
        for k in range(8): slab(25.4+rng.uniform(-1,1)*1.,36+rng.uniform(-.6,2.6),-5+k*1.4,rng.uniform(1.5,5),1.6,1.3,vary(stone),S)
        heap(29,0,11,10,44,3.);heap(44,2,8,8,18,2.);chips(0,0,50,12,50,1.1)
def trebuchet():
    for s in pm:
        beam((s*3.4,.8,-10),(s*3.4,.8,10),1.,1.3,dust,W,True)
        for u in pm: beam((s*3.4,1,8*u),(s*2.1,15,0),.95,1.1,dust,W);loop(s*4.6,0,7*u,.01,.01,.01,.01,iron,W,4) if False else None
        with yaw(90,(s*4.6,2.1,0)):
            for u in pm:
                loop(u*7,0,0,2.1,2.1,.5,.8,iron,W,8 if far else 14)
                if not far:
                    for d in range(0,180,45):
                        with at((u*7,0,0),(0,0,d)): slab(0,-2.2,0,.24,4.4,.36,dust,W)
        if not far: beam((s*2.9,6.5,-4.4),(s*2.9,6.5,4.4),.6,.7,dust,W);beam((s*3.2,1.4,9),(s*-3.2,1.4,9),.7,.8,dust,W)
    for z in(-8,0,8): beam((-3.6,1,z),(3.6,1,z),.8,.9,dust,W)
    rod((-3.2,15,0),(3.2,15,0),.8,iron,M,n=8)
    beam((0,10.4,-5.5),(0,27.5,15),1.2,1.5,dust,W);slab(0,4.6,-6,5.2,5.4,4.6,iron,W,True);beam((0,10.5,-5.5),(0,9.8,-6),1.,1.,iron,M)
    if not far:
        for k in range(5): a=k/4;y=10.4+17.1*a*.96;slab(0,y-.2,-5.5+20.5*a*.96,1.6,.35,1.9,iron,M)
        beam((0,27.4,15),(0,14,18.6),.14,.14,dust,F);beam((0,27.4,15),(0,14,20),.14,.14,dust,F);rod((0,12.4,19.2),(0,14.2,19.2),1.3,stone,R,.8,8);heap(8,5,4,4,14,1.3);chips(0,0,9,11,20,.5)
    col((0,8,0),(5,14,6))
def palisade(): # the line they held
    for k in range(22):
        x=-21+2*k;h=rng.uniform(3.4,5.4);z=1.6*sin(k*.5)
        if k in(9,10): continue
        beam((x,-1.5,z-.4),(x+rng.uniform(-.3,.3),h,z+rng.uniform(.6,1.4)),.72,.72,vary(dust,.6,1.) if not far else dust,W);
        if not far: pin(x+.1,h-.2,z+1.1,.42,1.1,dust,W)
    for k in range(4): x=-16+10.6*k;beam((x-5,2.1,1.6*sin((x+21)/2*.5)+.6),(x+5,2.2,1.6*sin((x+27)/2*.5)+.6),.4,.6,iron,W)
    col((-12,2,0),(19,5,2.6));col((11.5,2,0),(21,5,2.6))
    if not far:
        for x in(-15,-4,8,18):
            with yaw(rng.uniform(-20,20),(x,0,9)):
                for s in pm: beam((s*2.2,0,-1.4),(-s*1.8,3.2,1),.3,.3,dust,W)
                for d in range(3): beam((-3+d*2.4,.4,-2),(-2.2+d*2.4,3,1.8),.22,.22,iron,M)
        for x,z,a in((-9,7,12),(13,5,-8)):
            with yaw(a,(x,0,z)): beam((0,-.5,0),(0,7.6,.5),.28,.28,dust,W);slab(1.5,3.4,.4,2.7,3.9,.12,red,F,t=.8)
        heap(0,-4,18,2.6,26,1.,dust);chips(0,4,22,7,36,.5)
def shield_(): # as tall as a church, dropped edge first
    with at((0,10,0),(-24,12,8)):
        pr=[(0,-20),(-8,-9),(-11,4),(-10.4,14),(0,18),(10.4,14),(11,4),(8,-9)];poly(pr,0,1.5,iron,M);poly([(x*.86,y*.87) for x,y in pr],.9,.7,green,M);poly([(x*.3,y*.8) for x,y in pr],1.4,.5,red,F)
        sculpt_=[(0,0,0,0)];rod((0,2,1),(0,2,4.2),3.4,bronze,M,1.1,8 if far else 16)
        if not far:
            for k in range(28): a=k/28*len(pr);i=int(a)%8;f=a-int(a);x=pr[i][0]*(1-f)+pr[(i+1)%8][0]*f;y=pr[i][1]*(1-f)+pr[(i+1)%8][1]*f;rod((x*.94,y*.94,.7),(x*.94,y*.94,1.4),.34,ore,M,.2)
            for s in pm: beam((s*.8,-15,1.5),(s*.8,15,1.5),.35,.5,bronze,M);beam((s*1.,2,1.5),(s*9.6,2+2,1.3),.6,.5,bronze,M)
    for y,s in((6,(17,16,4)),(18,(18,10,4))): col((0,y,-y*.42+4),s)
    mound(0,-2,11,4.4)
    if not far: heap(0,3,13,6,26,1.7,dust);chips(0,3,14,8,30,.8)
def roots(): # of something that is gone
    for k in range(6):
        a=[10,62,97,171,214,301][k];c=pt(a,rng.uniform(2,6));e=pt(a+[20,-31,14,-18,26,-12][k],[52,24,44,30,58,21][k]);h=[7,19,26,5,15,9][k];r=[3.4,2.2,3.,2.,3.6,1.8][k]
        pts=[]
        for j in range(8): t=j/7;pts.append((c[0]+(e[0]-c[0])*t+2.4*sin(j*1.9+k),h*max(sin(pi*min(t*1.08+.06,1.)),0.)**.8-4*t*t+1.5*(1-t),c[2]+(e[2]-c[2])*t+2.4*cos(j*1.5+k),r*(1.25-t*.95)))
        pipe(pts,slate if k%2 else soot,K,6 if far else 8)
        for j in range(7): p,q=pts[j],pts[j+1];col(((p[0]+q[0])/2,(p[1]+q[1])/2,(p[2]+q[2])/2),(abs(p[0]-q[0])+p[3],abs(p[1]-q[1])+p[3]*1.6,abs(p[2]-q[2])+p[3]))
        if not far:
            for j in((3,) if k%2 else (2,5)): p=pts[j];g=pt(a+rng.choice((-70,70)),rng.uniform(4,8));pipe([(p[0],p[1],p[2],p[3]*.5),(p[0]+g[0]*.5,p[1]*.6,p[2]+g[2]*.5,p[3]*.34),(p[0]+g[0],-1,p[2]+g[2],.16)],soot,K,6)
    sculpt([(0,-5,0,9),(0,1,0,7.4),(0,9,0,5.2),(0,15,0,4.4)],soot,K,7 if far else 11,flute=.16,rift=2.4);col((0,5,0),(11,18,11))
    if not far: heap(0,0,18,18,20,1.3,slate)
def ribs(): # the vault of something, and nothing under it
    for k in range(6):
        h=[27,31,32,30,22,12][k];z=-30+12*k
        for s in pm:
            cut_=[1,1,1,.84,.62,.34][k] if s>0 else [1,1,1,1,.5,.4][k];last=None;m=5 if far else 9
            for j in range(m+1):
                f=j/m
                if f>cut_: break
                q=(s*17*(1-f*f),h*(1.45*f-.45*f*f)-2,z+f*1.2)
                if j: beam(last,q,2.3-f*.8,3.-f,ash if k%2 else stone,S);(not far) and beam((last[0]*1.06,last[1]+1.1,last[2]),(q[0]*1.06,q[1]+1.1,q[2]),1.,1.1,pale,L);j<4 and col(((last[0]+q[0])/2,(last[1]+q[1])/2,z),(abs(last[0]-q[0])+2,abs(last[1]-q[1])+1.5,3))
                last=q
            slab(s*17.6,-5,z,5,8.5,5,dust,S,True,.8)
    slab(0,29.6,-18,1.9,1.9,27,ash,S);pin(0,31,-30,1.5,7,green,M)
    if not far:
        for s in pm:
            t=crumble(11+s,1.5,8,.16)
            with at((s*17.5,0,0),(0,90,0)): masonry(-32,32,0,t,2.2,4.2,2.2,dust)
        heap(6,20,9,9,40,2.2);chips(0,0,20,34,50,1.);slab(0,-.8,-8,26,.95,46,slate,L,True)
def brazier():
    for k in range(3):
        with yaw(120*k): beam((0,-.6,4.2),(0,8.6,1.2),.7,.9,iron,M);slab(0,-.5,4.3,2.,1.6,2.,dust,S,True)
    sculpt([(0,7.6,0,1.1),(0,8.6,0,2.6),(0,10.8,0,3.9),(0,11.4,0,3.9)],bronze,M,8 if far else 14);loop(0,11.5,0,.01,.01,.01,.01,ore,M,4) if False else None
    with at((0,11.5,0),(90,0,0)): loop(0,0,0,3.9,3.9,.5,.7,ore,M,8 if far else 14)
    sculpt([(0,10.9,0,3.5),(0,11.9,0,2.),(0,12.4,0,.6)],'2a211d',R,7)
    b.mark('beacon',(0,12.8,0));b.mark('f400x620e',(0,11.2,0));col((0,5,0),(4.5,11,4.5))
    if not far: [rod((2.2*cos(i*2.4),11.3,2.2*sin(i*2.4)),(1.1*cos(i*2.4+1),12.5,1.1*sin(i*2.4+1)),.3,rust,W,.2,6) for i in range(7)];chips(0,0,5,5,14,.6)
def paving(): # fifteen metres across, and grass in every joint
    for k in range(5 if far else 11):
        n=3 if far else 6
        for j in range(n):
            w=15/n;d=24/(5 if far else 11);x=-7.5+w*(j+.5)+(0 if far else (.5 if k%2 else -.5)*w*.5);z=-12+d*(k+.5)
            if not far and rng.random()<.06+.5*max(0,abs(x)/7.5-.72): continue
            with at((x,-.16 if far else -.2+rng.uniform(-.05,.05),z),(rng.uniform(-.8,.8),rng.uniform(-3,3),rng.uniform(-.8,.8))): box((0,0,0),(w*(1 if far else rng.uniform(.86,.97)),.5,d*(1 if far else rng.uniform(.86,.97))),vary(pale if (k*3+j)%7 else ash,.84,1.08),L)
    if not far:
        for s in pm:
            for k in range(4):
                if rng.random()<.8: slab(s*8.3,-.5,-9+6*k,1.1,rng.uniform(.9,1.5),5.4,vary(stone),S)
        chips(0,0,10,12,16,.5)
KIT=dict(paving=(paving,3),king=(king_,42),king_b=(lambda:crowned('hood'),42),king_c=(lambda:crowned('helm'),42),fallen=(fallen,14),helm=(helm_,20),hall=(hall,44),keep=(keep,46),wall=(lambda:wall_(0),20),wall_b=(lambda:wall_(1),12),gatehouse=(gatehouse,44),links=(links,30),pylon=(pylon,42),columns=(columns,34),crypt=(crypt,30),arches=(arches,42),trebuchet=(trebuchet,28),palisade=(palisade,7),shield=(shield_,32),roots=(roots,22),ribs=(ribs,34),brazier=(brazier,13))
site='breach';walk=[];cameras={}
for i,(n_,(fn,h)) in enumerate(KIT.items()):
    if ONLY and n_ not in ONLY: continue
    b=B(811+i);far=True;rng=random.Random(i+40)
    with b.far(): fn()
    far=False;b.anchor.clear();rng=random.Random(i+7);fn();b.crisp();n_=='paving' or (weather(b.k),weather(b.farv));bleach(b.k);bleach(b.farv)
    V=np.concatenate([d['p'] for d in b.k['s']]).reshape(-1,3);print('OUT',n_,count(b.k),count(b.farv),len(b.col),V.min(0).round(1),V.max(0).round(1),sorted(b.anchor),flush=True);b.save('ow_'+n_,h*.16,12,ground=n_!='paving')
